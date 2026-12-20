# image text replacement for this game
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
R='D:/3ds/아이카츠_마이넘버원스테이지/'
FONTS={'H':R+'NanumSquareNeo-eHv.ttf','EB':R+'NanumSquareNeo-dEb.ttf','B':R+'NanumSquareNeo-cBd.ttf','R':R+'NanumSquareNeo-bRg.ttf',
       'G':R+'_work/tools/galmuri/Galmuri11-Bold.ttf','G11':R+'_work/tools/galmuri/Galmuri11.ttf','G9':R+'_work/tools/galmuri/Galmuri9.ttf','G7':R+'_work/tools/galmuri/Galmuri7.ttf'}
_F={}
def F(k,s):
    if (k,s) not in _F: _F[(k,s)]=ImageFont.truetype(FONTS.get(k,k),s)
    return _F[(k,s)]
def lum(c): return c[...,0]*0.299+c[...,1]*0.587+c[...,2]*0.114
def inpaint_box(img,box,mask=None):
    """fill RGB inside box (or given mask) from surrounding opaque pixels; alpha unchanged"""
    x0,y0,x1,y1=box; m=np.zeros(img.shape[:2],bool)
    if mask is None: m[y0:y1+1,x0:x1+1]=True
    else: m=mask
    src=(~m)&(img[...,3]>0.6)
    if not src.any(): return img.copy()
    out=img.copy()
    idx=ndi.distance_transform_edt(~src,return_distances=False,return_indices=True)
    fillm=m
    out[fillm,:3]=img[idx[0],idx[1]][fillm][:,:3]
    for _ in range(30):
        sm=np.stack([ndi.uniform_filter(out[...,c],3,mode='nearest') for c in range(3)],-1)
        out[fillm,:3]=sm[fillm]
    return out
def colors(orig,base,box,thr=0.12):
    x0,y0,x1,y1=box; o=orig[y0:y1+1,x0:x1+1]; b=base[y0:y1+1,x0:x1+1]
    d=np.abs(o-b).max(-1); m=d>thr
    if m.sum()<4: return None
    D=ndi.distance_transform_edt(m); cols=o[m]; ds=D[m]
    inner=cols[ds>=max(1.5,np.percentile(ds,80))]; edge=cols[ds<=1.0]
    fill=np.median(inner if len(inner) else cols,0); ol=np.median(edge,0)
    has=np.abs(fill[:3]-ol[:3]).max()>0.2
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    return dict(fill=fill,outline=ol if has else None,bbox=(x0+xs[0],y0+ys[0],x0+xs[-1],y0+ys[-1]),tmax=float(ds.max()))
GSZ={'G':12,'G11':12,'G9':10,'G7':8}
def render_text(text,font,ink,maxw,t,S=4,lh=None,align='c',spacing=0,t2=0):
    lines=text.split('\n')
    if font in GSZ:
        S=1; f=F(font,GSZ[font]); gb=f.getbbox('한')
    else:
        f=F(font,int(ink*S*1.0)); gb=f.getbbox('한')
        sz=int(ink*S*ink*S/max(1,gb[3]-gb[1])); f=F(font,max(4,sz)); gb=f.getbbox('한')
    gh=gb[3]-gb[1]; lh=(lh or ink+1)*S
    pad=int((t+2)*S)
    imgs=[]
    for l in lines:
        b=f.getbbox(l or ' '); w=max(1,b[2]-b[0]+int(spacing*S*max(0,len(l)-1)))
        im=Image.new('L',(w+2*pad,int(gh+2*pad)),0); d=ImageDraw.Draw(im)
        if spacing:
            x=pad-b[0]
            for ch in l: d.text((x,pad-gb[1]),ch,font=f,fill=255); x+=f.getlength(ch)+spacing*S
        else: d.text((pad-b[0],pad-gb[1]),l,font=f,fill=255)
        mw=(maxw-2*t)*S
        if w>mw: im=im.resize((int(mw)+2*pad,im.size[1]),Image.LANCZOS if S>1 else Image.BILINEAR)
        imgs.append(im)
    W=max(i.size[0] for i in imgs); H=int(lh*(len(lines)-1)+imgs[0].size[1])
    canvas=Image.new('L',(W,H),0)
    for k,im in enumerate(imgs):
        x=(W-im.size[0])//2 if align=='c' else (0 if align=='l' else W-im.size[0])
        canvas.paste(im,(x,int(k*lh)),im)
    hi=np.asarray(canvas,np.float32)/255
    def down(z):
        h,w=z.shape; h2=-(-h//S)*S; w2=-(-w//S)*S; zz=np.zeros((h2,w2),np.float32); zz[:h,:w]=z
        return zz.reshape(h2//S,S,w2//S,S).mean((1,3))
    M=down(hi)
    if t2>0:
        if S==1:
            hb=hi>0.5; A1=ndi.binary_dilation(hb,iterations=max(1,int(round(t)))).astype(np.float32)
            A=ndi.binary_dilation(hb,iterations=max(1,int(round(t+t2)))).astype(np.float32); M=hb.astype(np.float32)
        else:
            Dd=ndi.distance_transform_edt(hi<0.5)/S
            A1=np.maximum(down(np.clip(t+0.5-Dd,0,1)),M); A=np.maximum(down(np.clip(t+t2+0.5-Dd,0,1)),A1)
        return M,(A1,A),pad/S
    if t>0:
        if S==1:
            hb=hi>0.5; A=np.maximum(ndi.binary_dilation(hb,structure=np.ones((3,3)) if t>=1.25 else None,iterations=max(1,int(round(t)))).astype(np.float32),M)
            M=hb.astype(np.float32)
        else:
            Dd=ndi.distance_transform_edt(hi<0.5)/S; A=np.maximum(down(np.clip(t+0.5-Dd,0,1)),M)
    else: A=M
    return M,A,pad/S
def draw(img,op):
    """img float RGBA. op: text, box, mode(inpaint/clear/keep), font, ink, fill, outline, t, align, cx, cy, lh"""
    H,W=img.shape[:2]; box=op['box']; x0,y0,x1,y1=box
    mode=op.get('mode','inpaint')
    if mode=='clear':
        base=img.copy(); base[y0:y1+1,x0:x1+1]=0
    elif mode=='keep': base=img.copy()
    else:
        cm=None
        ec=[op[k] for k in ('efill','eoutline') if k in op] or [op[k] for k in ('fill','outline') if op.get(k) not in (None,'auto')]
        if ec and op.get('emask','color')=='color':
            reg=img[y0:y1+1,x0:x1+1,:3]; tol=op.get('tol',0.22)
            mm=np.zeros(reg.shape[:2],bool)
            for c in ec: mm|=np.abs(reg-np.array(c,np.float32)/255).max(-1)<tol
            mm=ndi.binary_dilation(mm,iterations=op.get('dil',1))
            cm=np.zeros(img.shape[:2],bool); cm[y0:y1+1,x0:x1+1]=mm
        base=inpaint_box(img,box,cm)
    c=colors(img,base,box,op.get('thr',0.12)) if mode!='keep' else None
    if mode=='clear':
        reg=img[y0:y1+1,x0:x1+1]; m=reg[...,3]>0.5
        D=ndi.distance_transform_edt(m); cols=reg[m]; ds=D[m]
        fill=np.median(cols[ds>=max(1.5,np.percentile(ds,80))],0) if m.any() else np.array([1,1,1,1.]); ol=np.median(cols[ds<=1],0) if m.any() else None
        ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
        c=dict(fill=fill,outline=ol if (ol is not None and np.abs(fill[:3]-ol[:3]).max()>0.2) else None,bbox=(x0+xs[0],y0+ys[0],x0+xs[-1],y0+ys[-1]) if m.any() else box)
    fill=np.array(op['fill'],np.float32)/255 if 'fill' in op else c['fill'][:3]
    ol=op.get('outline','auto')
    if ol=='auto': ol=c['outline'][:3] if c and c['outline'] is not None else None
    elif ol is not None: ol=np.array(ol,np.float32)/255
    t=op.get('t',1.0 if ol is not None else 0)
    if ol is None: t=0
    bb=c['bbox'] if c else box
    nl=op['text'].count('\n')+1
    ink=op.get('ink') or max(5,((bb[3]-bb[1]+1)-2*t-(nl-1)*1)/nl*0.82)
    maxw=op.get('maxw',x1-x0+1)
    t2=op.get('t2',0); o2=np.array(op['outline2'],np.float32)/255 if 'outline2' in op else None
    M,A,pad=render_text(op['text'],op.get('font','EB'),ink,maxw,t,lh=op.get('lh'),align=op.get('align','c'),spacing=op.get('sp',0),t2=t2 if o2 is not None else 0)
    A1=None
    if isinstance(A,tuple): A1,A=A
    rows=np.where(A.max(1)>0.02)[0]; cols_=np.where(A.max(0)>0.02)[0]
    if len(rows):
        A=A[rows[0]:rows[-1]+1,cols_[0]:cols_[-1]+1]; M=M[rows[0]:rows[-1]+1,cols_[0]:cols_[-1]+1]
        if A1 is not None: A1=A1[rows[0]:rows[-1]+1,cols_[0]:cols_[-1]+1]
        pad=0
    hh,ww=A.shape
    cx=op.get('cx',(x0+x1)/2+0.5); cy=op.get('cy',(y0+y1)/2+0.5)
    if op.get('align')=='l': ox=int(round(op.get('x',bb[0])-pad))
    else: ox=int(round(cx-ww/2))
    oy=int(round(cy-hh/2))
    col=np.zeros((hh,ww,3),np.float32)+fill
    if t>0: col=col*M[...,None]+ol[None,None,:]*(1-M[...,None])
    if A1 is not None:
        w1=np.clip(A1/np.maximum(A,1e-6),0,1)[...,None]; col=col*w1+o2[None,None,:]*(1-w1)
    out=base
    for r in range(hh):
        Y=oy+r
        if not 0<=Y<H: continue
        a0=max(0,ox); a1=min(W,ox+ww)
        if a1<=a0: continue
        a=A[r,a0-ox:a1-ox][:,None]; dst=out[Y,a0:a1]
        na=a[:,0]+dst[:,3]*(1-a[:,0])
        rgb=(col[r,a0-ox:a1-ox]*a+dst[:,:3]*dst[:,3:4]*(1-a))/np.maximum(na[:,None],1e-6)
        out[Y,a0:a1,:3]=rgb; out[Y,a0:a1,3]=na
    return out
def process(img8,ops):
    img=img8.astype(np.float32)/255
    for op in ops: img=draw(img,op)
    return np.clip(img*255+0.5,0,255).astype(np.uint8)
