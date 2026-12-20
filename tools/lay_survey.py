import os,sys,re,json;sys.path.insert(0,'scripts');import sarc,flyt
from arc import lz11_dec
from concurrent.futures import ProcessPoolExecutor
jp=re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def work(p):
    b=open(p,'rb').read()
    if b[:1]==b'\x11': b=lz11_dec(b)
    if b[:4]!=b'SARC': return p,None,[],0
    a=sarc.read(b); txt=[];nimg=0
    for name,h,attr,f in a['files']:
        if f[:4]==b'FLYT':
            for t in flyt.texts(f):
                if jp.search(t['text']): txt.append((name,t['name'],t['font'],t['text'],t['size'],t['fsize'],t['max']))
        if name and name.endswith('.bflim'): nimg+=1
    return p,[n for n,*_ in a['files']],txt,nimg
if __name__=='__main__':
    ps=[os.path.join(r,f).replace('\\','/') for r,d,fs in os.walk('romfs') for f in fs if f.endswith('.arc') or f.endswith('.arc.press')]
    with ProcessPoolExecutor(12) as ex: res=list(ex.map(work,ps,chunksize=8))
    json.dump(res,open('dump/layouts.json','w',encoding='utf8'),ensure_ascii=False)
    nt=sum(len(r[2]) for r in res); print('arcs',len(res),'jp texts',nt,'imgs',sum(r[3] for r in res))
    for r in res:
        if r[2]: print(r[0],len(r[2]),r[2][:2])
