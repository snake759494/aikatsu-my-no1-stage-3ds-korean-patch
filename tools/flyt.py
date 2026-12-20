import struct
def sections(d):
    hs,=struct.unpack_from('<H',d,6); n,=struct.unpack_from('<H',d,0x10)
    p=hs; out=[]
    for i in range(n):
        m=d[p:p+4]; sz,=struct.unpack_from('<I',d,p+4); out.append((m,p,sz)); p+=sz
    return out
def fonts(d):
    for m,p,sz in sections(d):
        if m==b'fnl1':
            n,=struct.unpack_from('<H',d,p+8); r=[]
            for i in range(n):
                o,=struct.unpack_from('<I',d,p+12+4*i); s=p+12+o; r.append(d[s:d.index(b'\0',s)].decode())
            return r
    return []
def texts(d):
    fl=fonts(d); out=[]
    for m,p,sz in sections(d):
        if m==b'txt1':
            name=d[p+0xc:p+0x24].split(b'\0')[0].decode('ascii','replace')
            mx,ln,mat,fi=struct.unpack_from('<HHHH',d,p+0x54)
            to,=struct.unpack_from('<I',d,p+0x64)
            t=d[p+to:p+to+ln].decode('utf-16le','replace').rstrip('\0') if ln else ''
            sx,sy=struct.unpack_from('<ff',d,p+0x4c)
            fsx,fsy=struct.unpack_from('<ff',d,p+0x70)
            out.append(dict(name=name,max=mx,text=t,font=fl[fi] if fi<len(fl) else fi,size=(round(sx),round(sy)),fsize=(round(fsx,1),round(fsy,1)),p=p))
    return out
def patch(d,mapping):
    """mapping: pane name or text -> new text"""
    hs,=struct.unpack_from('<H',d,6); out=bytearray(d[:hs]); ch=False
    for m,p,sz in sections(d):
        seg=bytearray(d[p:p+sz])
        if m==b'txt1':
            name=d[p+0xc:p+0x24].split(b'\0')[0].decode('ascii','replace')
            mx,ln,mat,fi=struct.unpack_from('<HHHH',seg,0x54)
            to,=struct.unpack_from('<I',seg,0x64)
            t=bytes(seg[to:to+ln]).decode('utf-16le','replace').rstrip('\0')
            k=mapping.get(t)
            if k is not None and k!=t:
                tb=k.encode('utf-16le')+b'\0\0'; nm=max(mx,len(tb))
                tail=bytes(seg[to+((mx+3)&~3):]) if False else b''
                # text is followed by optional per-pane extras located by offsets > to: keep layout simple only if no extras
                endtxt=to+mx
                rest=bytes(seg[(endtxt+3)&~3:])
                body=bytes(seg[:to])+tb+b'\0'*(nm-len(tb))
                while len(body)%4: body+=b'\0'
                delta=len(body)-((endtxt+3)&~3)
                seg=bytearray(body+rest)
                # fix offsets after text (e.g. text id/perchar) at 0x68.. fields
                for fo in (0x68,0x88,0x8c):
                    if fo+4<=to:
                        v,=struct.unpack_from('<I',seg,fo)
                        if v>to: struct.pack_into('<I',seg,fo,v+delta)
                wd={'title_condition':72.0,'txt_ranking_01':56.0}.get(name)  # 줄바꿈 방지로 창 폭 확대
                if wd: struct.pack_into('<f',seg,0x4c,wd)
                struct.pack_into('<HH',seg,0x54,nm,len(tb)); struct.pack_into('<I',seg,4,len(seg)); ch=True
        if m==b'pic1' and d[p+0xc:p+0x24].split(b'\0')[0]==b'musictitle_s' and struct.unpack_from('<f',seg,0x30)[0]==-97.0:
            struct.pack_into('<f',seg,0x30,-85.0); ch=True   # 채점 화면: 한글 자막이 화면 밖으로 잘림
        out+=seg
    struct.pack_into('<I',out,0xc,len(out))
    return bytes(out) if ch else d
