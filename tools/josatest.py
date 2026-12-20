import sys;sys.path.insert(0,'scripts');import josa
from unicorn import *
from unicorn.arm_const import *
c=bytearray(open('exefs/code.bin','rb').read());josa.apply(c)
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x100000,0x400000);u.mem_write(0x100000,bytes(c));u.mem_map(0x8000000,0x10000)
def call(f,*a):
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),a): u.reg_write(r,v)
    u.reg_write(UC_ARM_REG_SP,0x800f000);u.reg_write(UC_ARM_REG_LR,0x8008000)
    u.emu_start(f,0x8008000,timeout=2000000)
    if u.reg_read(UC_ARM_REG_PC)!=0x8008000: print('멈춤',hex(u.reg_read(UC_ARM_REG_PC)),hex(u.reg_read(UC_ARM_REG_LR)));raise SystemExit
B,S=0x8000000,0x8001000
# 글자 길이 함수/복사 함수는 실제 코드를 그대로 사용
for nm in('아카리','란','별','ABC'):
    o=[]
    for tl in('가 왔어','는','를','와','랑 같이','라면','구나','예요!','로 결정','도','의'):
        u.mem_write(B,bytes(0x210));u.mem_write(S,(nm+'\0').encode('utf-16le'));call(0x28b4b0,B,S,1,1)
        u.mem_write(S,tl.encode('utf-16le'));call(0x28b59c,B,S,len(tl))
        n=int.from_bytes(u.mem_read(B+0x200,2),'little');o.append(bytes(u.mem_read(B,n*2)).decode('utf-16le'))
    print(o,flush=True)
for nm in('아카리','김별','란'):
    u.mem_write(B,bytes(0x210));s=('\x02i\uf3ff'+nm).encode('utf-16le');u.mem_write(S,s);call(0x28b59c,B,S,len(s)//2);s='\x02BC'.encode('utf-16le');u.mem_write(S,s);call(0x28b59c,B,S,3);s='는 좋아'.encode('utf-16le');u.mem_write(S,s);call(0x28b59c,B,S,4)
    n=int.from_bytes(u.mem_read(B+0x200,2),'little');print(repr(bytes(u.mem_read(B,n*2)).decode('utf-16le')))
