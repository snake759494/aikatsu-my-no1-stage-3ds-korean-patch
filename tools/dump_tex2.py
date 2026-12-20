import sys,os,json,struct,hashlib,numpy as np;sys.path.insert(0,'scripts')
import bch,flim;from arc import lz11_dec;from PIL import Image
from concurrent.futures import ProcessPoolExecutor
SZ={0:32,1:24,2:16,3:16,4:16,5:16,6:16,7:8,8:8,9:8,10:4,11:4,12:4,13:8}
def raw(p):
    d=open(p,'rb').read()
    if d[:1]==b'\x11' and len(d)>8:
        try:d=lz11_dec(d)
        except Exception:pass
    return d
def list_tex(d):
    if d[:4]==b'BCH\0': return bch.textures(d)
    if d[:4]==b'CTPK':
        n,off=struct.unpack_from('<HI',d,6); R=[]
        for i in range(n):
            q,ts,to,f,w,h=struct.unpack_from('<IIIIHH',d,0x20+i*0x20); R.append((str(i),off+to,w,h,f))
        return R
    return []
def dec(d,t):
    n,o,w,h,f=t; return flim._raw_dec(d[o:o+w*h*SZ[f]//8],w,h,f)
def work(p):
    R=[]
    try:
        d=raw(p)
        for k,t in enumerate(list_tex(d)):
            im=np.ascontiguousarray(dec(d,t)); h=hashlib.md5(im.tobytes()).hexdigest()
            fn=f'dump/tex2/{h}.png'
            if not os.path.exists(fn): Image.fromarray(im).save(fn)
            R.append((p,k,t[0],t[2],t[3],t[4],h))
    except Exception as e: return [(p,'ERR',repr(e))]
    return R
if __name__=='__main__':
    os.makedirs('dump/tex2',exist_ok=True)
    ps=[os.path.join(r,f).replace('\\','/') for r,_,fs in os.walk('romfs') for f in fs if not f.endswith(('.bcstm','.arc','.ptcl','.fbc','.3jk','.3jp','.bffnt'))and '/motion' not in r.replace('\\','/') and '/chara' not in r.replace('\\','/')]
    with ProcessPoolExecutor(10) as ex: res=[x for r in ex.map(work,ps,chunksize=4) for x in r]
    json.dump(res,open('dump/tex2.json','w'))
    e=[x for x in res if x[1]=='ERR']; print(len(ps),len(res),'err',len(e),e[:8]); print(len({x[6] for x in res if x[1]!='ERR'}))
