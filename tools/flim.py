import struct,sys,os,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
import bclim
from tex import decode as tdec, encode as tenc
CL2TEX=bclim.CL2TEX
p2=lambda v: max(8,1<<(v-1).bit_length())
def info(d):
    w,h,al,fmt,fl=struct.unpack_from('<HHHBB',d,len(d)-0xc)
    return w,h,CL2TEX[fmt]
def flags(d): return d[len(d)-0x5]
def _raw_dec(d,W,H,fmt):
    if fmt in (12,13): return bclim._etc_decode(d,W,H,fmt==13)
    return tdec(d,W,H,fmt)
def geom(d):
    w,h,fmt=info(d); fl=flags(d)
    if fl in (4,8): return w,h,fmt,fl,p2(h),p2(w)   # stored dims (W,H) swapped
    return w,h,fmt,fl,p2(w),p2(h)
def _to_view(raw,fl):
    if fl==8: return raw.transpose(1,0,2)
    if fl==4: return np.rot90(raw,1)
    return raw
def _from_view(img,fl):
    if fl==8: return img.transpose(1,0,2)
    if fl==4: return np.rot90(img,-1)
    return img
def decode_full(d):
    w,h,fmt,fl,W,H=geom(d); return _to_view(_raw_dec(d,W,H,fmt),fl)
def decode(d):
    w,h,*_=geom(d); return np.ascontiguousarray(decode_full(d)[:h,:w])
def encode(orig,img):
    w,h,fmt,fl,W,H=geom(orig)
    full=decode_full(orig).copy(); full[:h,:w]=img
    raw=np.ascontiguousarray(_from_view(full,fl))
    oraw=_raw_dec(orig,W,H,fmt)
    data=bclim._etc_encode(raw,fmt==13,orig,oraw) if fmt in (12,13) else tenc(raw,fmt)
    body=len(orig)-0x28; assert len(data)==body,(len(data),body)
    return data+orig[body:]
