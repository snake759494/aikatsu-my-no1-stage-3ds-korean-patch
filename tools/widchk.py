# 전체 문장: 번역 줄 폭·줄 수를 같은 파일·열의 일본어 최대치와 비교
import sys,os,json,re,collections;sys.path.insert(0,'scripts');import bffnt,build
J={'font':bffnt.parse(open('romfs/font.bffnt','rb').read())};K=bffnt.parse(open('out_romfs/font.bffnt','rb').read());Jf=J['font']
def clean(s): return re.sub(r'\x02(RD|BC)|\x0b\}\d~|\x03|[\x00-\x09\x0b-\x1f]','',s)
def w(f,s): return sum(f['widths'][f['cmap'][ord(c)]][2] if ord(c) in f['cmap'] else 17 for c in s)
jp=json.load(open('dump/jp_all.json',encoding='utf8'));tr=build.load_tr()
G=collections.defaultdict(list)
for k,v in jp.items():
    p,b,i,c=k.split('|');d=os.path.dirname(p) if 'event_text' in p else p+'|'+b
    G[(d,c)].append((k,v,tr.get(k)))
miss=collections.Counter();tot=0
for g,L in sorted(G.items()):
    mj=max(w(Jf,l) for _,v,_ in L for l in clean(v).split('\n'));nl=max(clean(v).count('\n') for _,v,_ in L)
    bad=[]
    for k,v,t in L:
        if t is None: miss[g]+=1;continue
        for c in clean(t):
            if c not in '\n ' and ord(c) not in K['cmap']: miss[('글자없음',c)]+=1
        m=max(w(K,l) for l in clean(t).split('\n'));n=clean(t).count('\n')
        jw=max(w(Jf,l) for l in clean(v).split('\n'))
        if m>mj or n>nl: bad.append((m-mj,m,jw,n-nl,t.replace('\n','/'),v.replace('\n','/')))
    if bad:
        bad.sort(reverse=True);tot+=len(bad);print('##',g,'최대',mj,nl,'개수',len(L),'초과',len(bad))
        for b in bad[:6]: print('   ',b)
print(tot,miss)
