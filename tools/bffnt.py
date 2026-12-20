# BFFNT v4 (3DS) parse / glyph extract / rebuild
import struct,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from tex import decode,encode,BPP
def parse(d):
    assert d[:4]==b'FFNT'
    f={'ver':struct.unpack_from('<I',d,8)[0]}
    fi=0x14
    (f['ftype'],f['height'],f['width'],f['ascent'],f['linefeed'],f['altidx'],f['dleft'],f['dglyph'],f['dchar'],f['enc'],
     tglp,cwdh,cmap)=struct.unpack_from('<BBBBHHbBBBIII',d,fi+8)
    t=tglp-8
    (cw,ch,ns,mw,ssz,bl,fmt,cols,rows,sw,sh,sdo)=struct.unpack_from('<BBBBIHHHHHHI',d,t+8)
    f.update(cellw=cw,cellh=ch,nsheets=ns,maxw=mw,sheetsize=ssz,baseline=bl,fmt=fmt,cols=cols,rows=rows,sw=sw,sh=sh,sdo=sdo)
    f['sheets']=[d[sdo+i*ssz:sdo+(i+1)*ssz] for i in range(ns)]
    cm={}; o=cmap
    while o:
        b=o-8
        cs,ce,meth,_,nxt=struct.unpack_from('<HHHHI',d,b+8); p=b+0x14
        if meth==0:
            off,=struct.unpack_from('<H',d,p)
            for c in range(cs,ce+1): cm[c]=off+c-cs
        elif meth==1:
            for c in range(cs,ce+1):
                g,=struct.unpack_from('<H',d,p+2*(c-cs))
                if g!=0xffff: cm[c]=g
        else:
            n,=struct.unpack_from('<H',d,p)
            for i in range(n):
                c,g=struct.unpack_from('<HH',d,p+2+4*i); cm[c]=g
        o=nxt
    f['cmap']=cm
    wd={}; o=cwdh
    while o:
        b=o-8
        s,e,nxt=struct.unpack_from('<HHI',d,b+8)
        for i in range(s,e+1): wd[i]=struct.unpack_from('<bBB',d,b+0x10+3*(i-s))
        o=nxt
    f['widths']=wd
    return f
def glyph_images(f):
    cw,ch=f['cellw'],f['cellh']; cols,rows=f['cols'],f['rows']; out=[]
    for s in f['sheets']:
        im=decode(s,f['sw'],f['sh'],f['fmt'])
        for r in range(rows):
            for c in range(cols):
                x=c*(cw+1); y=r*(ch+1); out.append(im[y:y+ch,x:x+cw].copy())
    return out[:max(f['widths'])+1]
def build(f,glyphs,widths,cmap,maxw=None):
    """keeps cell/sheet geometry of f; glyphs list of RGBA arrays (ch,cw,4)"""
    fmt=f['fmt']; cw,ch=f['cellw'],f['cellh']; cols,rows=f['cols'],f['rows']; sw,sh=f['sw'],f['sh']
    per=cols*rows; n=len(glyphs); ns=-(-n//per); ssz=sw*sh*BPP[fmt]//8
    sheets=[]
    for s in range(ns):
        im=np.zeros((sh,sw,4),np.uint8); im[...,:3]=255
        for k in range(per):
            gi=s*per+k
            if gi>=n: break
            g=glyphs[gi]; r,c=divmod(k,cols); x=c*(cw+1); y=r*(ch+1)
            im[y:y+min(g.shape[0],ch),x:x+min(g.shape[1],cw)]=g[:ch,:cw]
        sheets.append(encode(im,fmt))
    out=bytearray(b'FFNT'+struct.pack('<HHIII',0xFEFF,0x14,f['ver'],0,0))
    fi=len(out); out+=b'FINF'+struct.pack('<I',0x20)+bytes(0x18)
    tg=len(out); out+=b'TGLP'+bytes(4+0x1c)
    while len(out)%0x2000: out.append(0)
    sdo=len(out)
    for s in sheets: out+=s
    struct.pack_into('<I',out,tg+4,len(out)-tg)
    struct.pack_into('<BBBBIHHHHHHI',out,tg+8,cw,ch,ns,maxw or f['maxw'],ssz,f['baseline'],fmt,cols,rows,sw,sh,sdo)
    cwdh=len(out)
    out+=b'CWDH'+struct.pack('<I',0)+struct.pack('<HHI',0,n-1,0)+b''.join(struct.pack('<bBB',*w) for w in widths)
    while len(out)%4: out.append(0)
    struct.pack_into('<I',out,cwdh+4,len(out)-cwdh)
    cmp=len(out); codes=sorted(cmap)
    out+=b'CMAP'+struct.pack('<I',0)+struct.pack('<HHHHI',0,0xffff,2,0,0)+struct.pack('<H',len(codes))+b''.join(struct.pack('<HH',c,cmap[c]) for c in codes)
    while len(out)%4: out.append(0)
    struct.pack_into('<I',out,cmp+4,len(out)-cmp)
    struct.pack_into('<BBBBHHbBBBIII',out,fi+8,f['ftype'],f['height'],f['width'],f['ascent'],f['linefeed'],f['altidx'],f['dleft'],f['dglyph'],f['dchar'],f['enc'],tg+8,cwdh+8,cmp+8)
    struct.pack_into('<I',out,0xc,len(out)); struct.pack_into('<H',out,0x10,4)
    return bytes(out)
