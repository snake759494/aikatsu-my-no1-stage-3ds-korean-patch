# 제어 코드(색·이름·숫자) 원문 대조. 요미가나 \x01R? 는 제거가 정상
import sys,json,re,collections;sys.path.insert(0,'scripts');import build
jp=json.load(open('dump/jp_all.json',encoding='utf8'));tr=build.load_tr()
f=lambda s:collections.Counter(re.findall(r'\x02..|\x0b.\d~|%\d*[sd]|[\x00\x03-\x09\x0c-\x1f]',re.sub('\x01R.','',s)))
bad={}
for k,v in jp.items():
    if f(v)!=f(tr.get(k,'')) or '\x01' in tr.get(k,''):bad[(v,tr.get(k))]=k
print(len(jp),'불일치',len(bad))
for a,b in bad:print(repr(re.sub('\x01RR.*?\x01RE|\x01RS','',a)),'|',repr(b))
