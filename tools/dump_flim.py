import os,sys,json;sys.path.insert(0,'scripts');import sarc,flim
from arc import lz11_dec
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
OUT='dump/flim'
def work(p):
    b=open(p,'rb').read()
    if b[:1]==b'\x11': b=lz11_dec(b)
    if b[:4]!=b'SARC': return []
    res=[]; tag=p.replace('romfs/','').replace('/','__')
    for n,h,at,f in sarc.read(b)['files']:
        if not n or not n.endswith('.bflim'): continue
        try:
            im=flim.decode(f); w,hh,fmt=flim.info(f)
            q=f'{OUT}/{tag}__{os.path.basename(n)}.png'; Image.fromarray(im).save(q)
            res.append((p,n,w,hh,fmt,flim.flags(f)))
        except Exception as e: res.append((p,n,'ERR',str(e)))
    return res
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    ps=[os.path.join(r,f).replace('\\','/') for r,d,fs in os.walk('romfs') for f in fs if f.endswith('.arc') or f.endswith('.press')]
    with ProcessPoolExecutor(14) as ex: res=[x for r in ex.map(work,ps,chunksize=4) for x in r]
    json.dump(res,open('dump/flim_index.json','w'),ensure_ascii=False)
    print(len(res),sum(1 for r in res if r[2]=='ERR'))
