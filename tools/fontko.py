# build Korean font.bffnt / font_small.bffnt
import sys,os,io,json,re;sys.path.insert(0,'scripts');import bffnt,numpy as np,freetype
TTF=os.path.abspath('../NanumSquareNeo-cBd.ttf')
def hangul_set(extra=''):
    s=set()
    for c in range(0xac00,0xd7a4):
        try:
            if len(chr(c).encode('euc-kr'))==2: s.add(c)
        except: pass
    for ch in extra:
        if 0xac00<=ord(ch)<=0xd7a3 or 0x3131<=ord(ch)<=0x318e: s.add(ord(ch))
    return s
def lvl1(c):
    try: b=chr(c).encode('shift_jis')
    except: return False
    return len(b)==2 and 0x88<=b[0]<=0x98
def render(face,ch,cw,chh,top,ink_h,ss=4):
    # render big then downsample
    face.set_pixel_sizes(0,ink_h*ss*100//78)
    face.load_char(ch,freetype.FT_LOAD_RENDER|freetype.FT_LOAD_TARGET_NORMAL)
    bm=face.glyph.bitmap; a=np.array(bm.buffer,np.uint8).reshape(bm.rows,bm.width) if bm.rows else np.zeros((1,1),np.uint8)
    return a,face.glyph.bitmap_left,face.glyph.bitmap_top,face.glyph.advance.x/64
def make_glyph(face,ch,cw,chh,base,size,ss=4,adv=None):
    face.set_pixel_sizes(0,size*ss)
    face.load_char(ch,freetype.FT_LOAD_RENDER)
    bm=face.glyph.bitmap
    a=np.array(bm.buffer,np.uint8).reshape(bm.rows,bm.width).astype(np.float32)
    big=np.zeros((chh*ss,cw*ss),np.float32)
    x0=1*ss+face.glyph.bitmap_left; y0=base*ss-face.glyph.bitmap_top
    h,w=a.shape; xs=max(0,x0); ys=max(0,y0)
    big[ys:min(chh*ss,y0+h),xs:min(cw*ss,x0+w)]=a[ys-y0:min(chh*ss,y0+h)-y0, xs-x0:min(cw*ss,x0+w)-x0]
    sm=big.reshape(chh,ss,cw,ss).mean((1,3))
    sm=np.clip(sm*1.15,0,255).astype(np.uint8)
    img=np.zeros((chh,cw,4),np.uint8); img[...,:3]=255; img[...,3]=sm
    cols=np.where(sm.max(0)>40)[0]; xmax=int(cols.max()) if len(cols) else 1
    return img,(1,max(1,xmax),adv)
def build(src,dst,size,base_shift,adv,text_chars):
    f=bffnt.parse(open(src,'rb').read()); g=bffnt.glyph_images(f)
    keep=[]
    for c,i in f['cmap'].items():
        if 0x4e00<=c<=0x9fff and not (lvl1(c) or chr(c) in text_chars): continue
        keep.append(c)
    cap=f['cols']*f['rows']*f['nsheets']
    nh=len(hangul_set(text_chars)); room=cap-len(keep)-nh-8
    extra=[c for c in sorted(f['cmap'],key=lambda c:chr(c).encode('shift_jis','replace')) if 0x4e00<=c<=0x9fff and c not in keep]
    keep+=extra[:max(0,room)]
    keep.sort()
    glyphs=[];widths=[];cmap={}
    for c in keep:
        i=f['cmap'][c]; cmap[c]=len(glyphs); glyphs.append(g[i]); widths.append(f['widths'][i])
    face=freetype.Face(io.BytesIO(open(TTF,"rb").read()))
    hs=sorted(hangul_set(text_chars))
    for c in hs:
        if c in cmap: continue
        im,w=make_glyph(face,chr(c),f['cellw'],f['cellh'],f['baseline']+base_shift,size,adv=adv)
        cmap[c]=len(glyphs); glyphs.append(im); widths.append(w)
    cap=f['cols']*f['rows']*f['nsheets']
    print(dst,'glyphs',len(glyphs),'cap',cap,'kanji kept',sum(1 for c in keep if 0x4e00<=c<=0x9fff))
    assert len(glyphs)<=cap
    open(dst,'wb').write(bffnt.build(f,glyphs,widths,cmap))
if __name__=='__main__':
    tc=''
    if os.path.exists('tr/all_ko.txt'): tc=open('tr/all_ko.txt',encoding='utf8').read()
    os.makedirs('out_romfs',exist_ok=True)
    build('romfs/font.bffnt','out_romfs/font.bffnt',15,0,16,tc)
    build('romfs/font_small.bffnt','out_romfs/font_small.bffnt',13,0,14,tc)
