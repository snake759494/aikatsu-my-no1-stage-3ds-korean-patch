# 자동 진행: auto.py 초 시트 — 대사·선택은 넘기고 리듬 화면은 연타, 리듬 아닌 화면만 기록
import sys,time,os;sys.path.insert(0,'scripts');from rpc import R
from PIL import Image;import numpy as np
r=R();T=float(sys.argv[1]);nm=sys.argv[2];t0=time.time();L=[];tmp=os.path.abspath('_view/_a.png');prev=None;rh=False;k=0
def s(**q):
    try:r.set_input(**q)
    except Exception:pass
while time.time()-t0<T:
    try:r.save_screenshot(tmp);im=Image.open(tmp).convert('RGB');im.load()
    except Exception: time.sleep(.2);continue
    p=im.getpixel((60,470));q=im.getpixel((340,470));rh=p[1]>130 and p[0]<90 and q[0]>200 and q[2]<60
    if rh and os.environ.get('MISS'): time.sleep(1)
    elif rh:
        for _ in range(14):
            s(buttons=('a','x','y'));time.sleep(.035);s();time.sleep(.03)
    else:
        g=np.asarray(im.convert('L').resize((200,240))).astype(int)
        z=prev is None or (abs(g[:,:]-prev)>40).mean()>.02
        if z: L.append(im)
        st=0 if z else globals().get('st',0)+1
        if st>14: break
        prev=g;k+=1
        s(**(dict(touch=(110,166)) if k%3==0 else dict(buttons=('a',))));time.sleep(.08);s();time.sleep(.45)
s();L=L[:30];c=10;W=Image.new('RGB',(min(c,max(1,len(L)))*404,max(1,-(-len(L)//c))*484))
for i,im in enumerate(L): W.paste(im,(i%c*404,i//c*484))
W.thumbnail((2500,2500));W.save(f'_view/{nm}.png');print(len(L),'리듬중' if rh else '')
