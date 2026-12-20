# 레이아웃 고정 텍스트: 번역 폭이 창 폭을 넘는지 검사
import sys,os,json;sys.path.insert(0,'scripts');import sarc,flyt,bffnt
from arc import lz11_dec
F={n:bffnt.parse(open('out_romfs/'+n,'rb').read()) for n in('font.bffnt','font_small.bffnt')}
F['font_large.bffnt']=bffnt.parse(open('romfs/font_large.bffnt','rb').read())
L=json.load(open('tr/layout.json',encoding='utf8'))
def w(f,s,fs):
    f=F.get(f) or F['font.bffnt'];return sum((f['widths'][f['cmap'][ord(c)]][2] if ord(c) in f['cmap'] else 99) for c in s)*fs/f['width']
if __name__=='__main__':
    seen=set()
    for p,_,tx,_ in json.load(open('dump/layouts.json',encoding='utf8')):
        for n,nm,fo,t,sz,fs,mx in tx:
            if t in L:
                for s,o in zip(L[t].split('\n'),t.split('\n')):
                    v=w(fo,s,fs[0])
                    if v>sz[0]: print(p[-40:],n[-25:],nm,fo,repr(s),round(v),sz,fs)
for k,f in F.items(): print(k,f['width'],f['height'],f['widths'][f['cmap'][0x41]])
