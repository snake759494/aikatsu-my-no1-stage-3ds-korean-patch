import struct,sys,numpy as np;sys.path.insert(0,'scripts')
import flim,bclim,ti;from arc import lz11_enc,lz11_dec;from PIL import Image
def make():
    b=open('exefs/banner.bnr','rb').read(); co=struct.unpack_from('<I',b,8)[0]; wo=struct.unpack_from('<I',b,0x84)[0]
    c=bytearray(lz11_dec(b[co:wo])); o=0x36700; L=256*128
    im=np.ascontiguousarray(flim._raw_dec(bytes(c[o:o+L]),256,128,13))
    i2=im.copy(); i2[115:128,78:167,3]=0
    r=ti.process(i2,[dict(text='아이카츠! 마이 넘버원 스테이지!',box=[60,115,190,127],mode='keep',font='EB',ink=8.6,maxw=150,fill=(232,50,140),outline=(255,255,255),t=1.2,cx=124,cy=121.5)])
    c[o:o+L]=bclim._etc_encode(r,True,bytes(c[o:o+L]),im)
    z=lz11_enc(bytes(c)); n=bytearray(b[:co])+z
    while len(n)%0x20: n.append(0)
    struct.pack_into('<I',n,0x84,len(n)); return bytes(n)+b[wo:],r
if __name__=='__main__':
    n,r=make(); import struct as s
    w=s.unpack_from('<I',n,0x84)[0]; print(n[w:w+4],len(n)); i=Image.fromarray(r); q=Image.new('RGBA',i.size,(60,60,90,255)); q.alpha_composite(i); q.resize((1024,512),0).save('_view/bz.png')
