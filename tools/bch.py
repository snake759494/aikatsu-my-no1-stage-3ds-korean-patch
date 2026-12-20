import struct,sys,os;sys.path.insert(0,'scripts')
def u(d,o): return struct.unpack_from('<I',d,o)[0]
def textures(d):
    """[(name,data_off,w,h,fmt)]"""
    bc=d[4]; main,st,gpu,dat=struct.unpack_from('<4I',d,8)
    tbl,cnt=struct.unpack_from('<II',d,main+3*12)
    if cnt>400: return []
    R=[]
    for i in range(cnt):
        e=main+u(d,main+tbl+i*4)
        co,cn=struct.unpack_from('<II',d,e); fmt=d[e+0x18]; no=st+u(d,e+0x1c)
        nm=d[no:d.index(b'\0',no)].decode('cp932','replace')
        p=gpu+co; reg={}; end=p+cn*4
        while p<end:
            v,c=struct.unpack_from('<II',d,p); r=c&0xffff; n=(c>>20)&0x7ff; seq=c>>31; reg[r]=v; p+=8
            for k in range(n): reg[r+(k+1 if seq else 0)]=u(d,p); p+=4
            if n&1: p+=4
        sz=reg.get(0x82); ad=reg.get(0x85)
        if sz is None: continue
        R.append((nm,dat+ad,sz>>16,sz&0xffff,fmt))
    return R
