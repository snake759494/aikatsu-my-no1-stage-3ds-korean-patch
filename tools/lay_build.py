# patch layout SARCs: bflyt static texts (tr/layout.json) + bflim images (scripts/imgspec specs) -> out_romfs
import os,sys,json,hashlib;sys.path.insert(0,'scripts')
import numpy as np,sarc,flyt,flim,imgprev
from arc import lz11_dec,lz11_enc
from concurrent.futures import ProcessPoolExecutor
LAY=json.load(open('tr/layout.json',encoding='utf8'))
def specs_by_md5():
    S=imgprev.load_specs(); U=imgprev.U; G=json.load(open('dump/cand_groups.json'))
    f2h={}
    for h,fs in G.items():
        for f in fs: f2h[f]=h
    return {f2h[U[i]]:i for i in S}, S
_T=dict(mode='keep',font='H',fill=(236,64,150),outline=(255,255,255),t=2.5,outline2=(250,170,210),t2=1,ink=17,cx=444)
# 타이틀 화면은 로고 아래가 인물에 가려지므로 로고 오른쪽 빈 곳에 세 줄
TITLE=[dict(_T,text=s,box=[386,y-11,504,y+11],cy=y) for s,y in (('아이카츠!',116),('마이 넘버원',140),('스테이지!',164))]
H2I,SP=None,None
def work(p):
    global H2I,SP
    if H2I is None: H2I,SP=specs_by_md5()
    raw=open(p,'rb').read(); z=raw[:1]==b'\x11'; b=lz11_dec(raw) if z else raw
    if b[:4]!=b'SARC': return None
    a=sarc.read(b); ch=0; log=[]
    for e in a['files']:
        n,h,at,f=e
        if f[:4]==b'FLYT':
            nf=flyt.patch(f,LAY)
            if nf!=f: e[3]=nf; ch+=1; log.append(n)
        elif n and n.endswith('.bflim'):
            im=flim.decode(f); md=hashlib.md5(np.ascontiguousarray(im).tobytes()).hexdigest()
            if md in H2I:
                i=H2I[md]; out=imgprev.apply(TITLE if i==532 and p.endswith('title_u.arc') else SP[i],im)
                if not np.array_equal(out,im):
                    e[3]=flim.encode(f,out); ch+=1; log.append(f'{n}<u{i}')
    if not ch: return None
    nb=sarc.write(a)
    q='out_romfs/'+p[len('romfs/'):]; hh=hashlib.md5(nb).hexdigest(); cf='dump/laycache/'+p.replace('/','__')
    if os.path.exists(q) and os.path.exists(cf) and open(cf).read()==hh: return p,log
    if z: nb=lz11_enc(nb)
    os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(nb)
    os.makedirs('dump/laycache',exist_ok=True); open(cf,'w').write(hh)
    return p,log
if __name__=='__main__':
    ps=[os.path.join(r,f).replace('\\','/') for r,d,fs in os.walk('romfs') for f in fs if f.endswith('.arc') or f.endswith('.press')]
    with ProcessPoolExecutor(8) as ex: res=[r for r in ex.map(work,ps,chunksize=4) if r]
    print('arcs patched',len(res),'items',sum(len(r[1]) for r in res))
