import os,sys,json,re;sys.path.insert(0,'scripts');import hndb
from arc import lz11_dec
jp=re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
out={}; stat={}
def do(path,bi,blk):
    h=hndb.H(blk); 
    for i,k,s in h.strings():
        if jp.search(s): out[f'{path}|{bi}|{i}|{k}']=s; stat[path]=stat.get(path,0)+1
for r,d,fs in os.walk('romfs'):
  if 'sound' in r or 'graphic' in r or 'layout' in r: continue
  for f in fs:
    p=os.path.join(r,f).replace('\\','/'); b=open(p,'rb').read()
    if b[:1]==b'\x11':
        try: b=lz11_dec(b)
        except: continue
    if b[:4]==b'HNDB': do(p,-1,b)
    elif b[:4]==b'\x15\x00\x06\x00':
        n,o,bl=hndb.fbc_parse(b)
        for i,x in enumerate(bl):
            if x[:4]==b'HNDB': do(p,i,x)
json.dump(out,open('dump/jp_all.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
for k,v in sorted(stat.items()): print(v,k)
print(len(out),sum(len(v) for v in out.values()), len(set(out.values())))
