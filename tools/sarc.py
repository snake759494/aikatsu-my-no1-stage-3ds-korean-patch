import struct
def hashname(n,key=0x65):
    h=0
    for c in n.encode(): h=(h*key+c)&0xffffffff
    return h
def read(d):
    assert d[:4]==b'SARC'
    hl,bom,size,doff=struct.unpack_from('<HHII',d,4)
    sf=hl; n,=struct.unpack_from('<H',d,sf+6); key,=struct.unpack_from('<I',d,sf+8)
    nt=sf+0xc+n*0x10; ntl,=struct.unpack_from('<H',d,nt+4); names=nt+8
    files=[]
    for i in range(n):
        h,attr,s,e=struct.unpack_from('<IIII',d,sf+0xc+i*0x10)
        name=None
        if attr>>24:
            o=names+(attr&0xffffff)*4; name=d[o:d.index(b'\0',o)].decode()
        files.append([name,h,attr,d[doff+s:doff+e]])
    return dict(key=key,files=files,doff=doff,raw=d)
def write(a,align=0x80):
    d=a['raw']; hl=0x14; sf=hl; n=len(a['files'])
    nt=sf+0xc+n*0x10; ntl,=struct.unpack_from('<H',d,nt+4)
    names_end=a['doff']  # keep header region verbatim
    hdr=bytearray(d[:a['doff']])
    data=bytearray(); 
    for i,(name,h,attr,b) in enumerate(a['files']):
        al=align
        if b[:4] in (b'CLYT',b'CLAN',b'FLYT',b'FLAN'): al=4
        while len(data)%al: data.append(0)
        s=len(data); data+=b; e=len(data)
        struct.pack_into('<II',hdr,sf+0xc+i*0x10+8,s,e)
    out=hdr+data
    struct.pack_into('<I',out,8,len(out))
    return bytes(out)
