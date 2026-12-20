import struct
def is_hndb(b): return b[:4]==b'HNDB'
def starts_of(pool):
    s=[];i=0;n=len(pool)
    while i+1<n:
        s.append(i)
        j=i
        while j+1<n and pool[j:j+2]!=b'\0\0': j+=2
        j+=2
        while j%4: j+=2
        i=j
    return s
def getstr(pool,o):
    j=o
    while j+1<len(pool) and pool[j:j+2]!=b'\0\0': j+=2
    return pool[o:j].decode('utf-16le',errors='replace')
class H:
    def __init__(s,b):
        s.b=bytes(b); s.n,=struct.unpack_from('<H',b,0xc); s.rec=struct.unpack_from('<I',b,0x14)[0]
        s.po,s.end,s.rs=struct.unpack_from('<III',b,0x1c)
        s.pool=b[s.po:s.end]; s.cols=[]
        if s.n==0 or s.end<=s.po or s.rs%4: return
        st=set(starts_of(s.pool))
        if not st: return
        for k in range(0,s.rs,4):
            v=[struct.unpack_from('<I',b,s.rec+i*s.rs+k)[0] for i in range(s.n)]
            if all(x in st for x in v) and (len(set(v))>1 or s.n==1 or len(st)==1):
                # must look like text start (not inside data)
                s.cols.append(k)
    def strings(s):
        out=[]
        for i in range(s.n):
            for k in s.cols:
                o=struct.unpack_from('<I',s.b,s.rec+i*s.rs+k)[0]; out.append((i,k,getstr(s.pool,o)))
        return out
    def rebuild(s,rep):
        """rep: dict (i,k)->new str"""
        if not any(rep.get((i,k)) is not None for i in range(s.n) for k in s.cols): return s.b
        extra = s.end < len(s.b)
        b=bytearray(s.b if extra else s.b[:s.po])
        while len(b)%4: b.append(0)
        base=len(b)-s.po
        pool=bytearray(); cache={}
        for i in range(s.n):
            for k in s.cols:
                o=struct.unpack_from('<I',s.b,s.rec+i*s.rs+k)[0]
                t=rep.get((i,k))
                if t is None: t=getstr(s.pool,o)
                if t not in cache:
                    cache[t]=len(pool); pool+=t.encode('utf-16le')+b'\0\0'
                    while len(pool)%4: pool+=b'\0'
                struct.pack_into('<I',b,s.rec+i*s.rs+k,base+cache[t])
        b+=pool
        if not extra: struct.pack_into('<I',b,0x20,len(b))
        return bytes(b)
def fbc_parse(b):
    n,=struct.unpack_from('<H',b,6); t1,t2,t3=struct.unpack_from('<III',b,8)
    offs=[struct.unpack_from('<I',b,t1+4*i)[0] for i in range(n)]
    ta=t2+struct.unpack_from('<I',b,t2)[0]
    sizes=[struct.unpack_from('<I',b,ta+4*i)[0] for i in range(n)]
    return n,offs,[b[0x40+o:0x40+o+z] for o,z in zip(offs,sizes)]
def fbc_rebuild(b,newblocks):
    n,offs,blocks=fbc_parse(b); t1,t2,t3=struct.unpack_from('<III',b,8)
    ta=t2+struct.unpack_from('<I',b,t2)[0]
    out=bytearray(b[:0x40+offs[0]]); newoffs=[]
    al=4 if all(o%4==0 for o in offs) and ta%4==0 else 1
    for i,nb in enumerate(newblocks):
        # keep original inter-block padding rule (align 4)
        while len(out)%al: out.append(0)
        newoffs.append(len(out)-0x40); out+=nb
    while len(out)%al: out.append(0)
    d=len(out)-ta
    out+=b[ta:]
    for i in range(n):
        struct.pack_into('<I',out,t1+4*i,newoffs[i])
        struct.pack_into('<I',out,ta+d+4*i,len(newblocks[i]))
        for t in (t2,t3):
            v,=struct.unpack_from('<I',b,t+4*i); struct.pack_into('<I',out,t+4*i,v+d)
    for f in (0x18,0x1c):
        v,=struct.unpack_from('<I',b,f); struct.pack_into('<I',out,f,v+d)
    return bytes(out)
