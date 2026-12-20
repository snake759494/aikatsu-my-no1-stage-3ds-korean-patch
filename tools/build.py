# apply tr/*.json (key->ko) to HNDB/FBC -> out_romfs
import sys,os,json,glob,collections;sys.path.insert(0,'scripts');import hndb
from arc import lz11_dec,lz11_enc
import re
def dec(v):
    v=v.replace('{RD}','\x02RD').replace('{BC}','\x02BC')
    return re.sub(r'\{N(\d)\}',lambda m:'\x0b}'+m.group(1)+'~',v)
def load_tr():
    byid={}
    for f in sorted(glob.glob('tr/ko_c*.json')): byid.update(json.load(open(f,encoding='utf8')))
    m=json.load(open('dump/uniq_map.json',encoding='utf8'))['keys']
    return {k:dec(byid[str(i)]) for k,i in m.items() if str(i) in byid}
def main(test=False):
    jp=json.load(open('dump/jp_all.json',encoding='utf8'))
    tr=load_tr()
    if test: tr={k:'테스트 '+str(i%100) for i,k in enumerate(jp)}
    by=collections.defaultdict(dict)
    for k,v in tr.items():
        if k not in jp: continue
        p,bi,i,c=k.split('|'); by[p][(int(bi),int(i),int(c))]=v
    allko=''.join(tr.values())
    open('tr/all_ko.txt','w',encoding='utf8').write(allko)
    for p,rep in by.items():
        raw=open(p,'rb').read(); z=raw[:1]==b'\x11'; b=lz11_dec(raw) if z else raw
        def rp(bi,blk):
            r={(i,c):v for (B,i,c),v in rep.items() if B==bi}
            return hndb.H(blk).rebuild(r) if r else blk
        if b[:4]==b'HNDB': nb=rp(-1,b)
        else:
            n,o,bl=hndb.fbc_parse(b); nb=hndb.fbc_rebuild(b,[rp(i,x) for i,x in enumerate(bl)])
        if z: nb=lz11_enc(nb)
        q='out_romfs/'+p[len('romfs/'):]; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(nb)
    print('files',len(by),'strings',sum(len(v) for v in by.values()),'of',len(jp))
if __name__=='__main__': main('--test' in sys.argv)
