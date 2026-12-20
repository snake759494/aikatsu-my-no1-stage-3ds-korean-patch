# 이름 변수 뒤 조사 자동 선택 루틴: apply(code 바이트열)
import struct
from keystone import *
BASE=0x408b00; MARK=0x4bcff0
T=[('가',1,'이'),('는',1,'은'),('를',1,'을'),('와',1,'과'),('랑',0,'이'),('라',0,'이'),('구',0,'이'),('야',0,'이'),('예',1,'이에'),('로',0,'으')]
def words():
    o=[]
    for a,skip,s in T:
        s=[ord(c) for c in s]; o+=[ord(a),skip,len(s)]+(s+[0])[:2]+[0]
    return o
ASM=f'''
h1: push {{r0,r1,r4,lr}}
 bl o1
 pop {{r2,r3,r4,lr}}
 cmp r3,#0
 beq h1e
 ldrh r3,[r3]
 cmp r3,#0
 beq h1e
 add ip,r2,#0x200
 ldrh r3,[ip]
 add r2,r2,r3,lsl #1
 ldr r3,h1m
 str r2,[r3]
h1e: bx lr
h1m: .word {MARK}
o1: push {{r4,r5,r6,r7,r8,sb,sl,lr}}
 b #0x28b4b4
o2: push {{r4,r5,r6,lr}}
 b #0x28b5a0
h2: push {{r4,r5,r6,r7,r8,lr}}
 mov r4,r0
 mov r5,r1
 mov r6,r2
 ldr ip,h2m
 ldr r3,[ip]
 mov r7,#0
 str r7,[ip]
 add r7,r4,#0x200
 ldrh r7,[r7]
 cmp r7,#0
 beq plain
 add r7,r4,r7,lsl #1
 cmp r6,#0
 beq plain
 add ip,r4,#0x200
 ldrh ip,[ip]
 cmp ip,#4
 blo nt
 ldrh ip,[r7,#-6]
 cmp ip,#2
 bne nt
 ldrh r3,[r7,#-8]
 b chk
nt: cmp r7,r3
 bne plain
 ldrh r3,[r7,#-2]
chk:
 subs r3,r3,#0xac00
 blo plain
 ldr r8,h2n
 cmp r3,r8
 bhs plain
md: cmp r3,#28
 subhs r3,r3,#28
 bhs md
 cmp r3,#0
 beq plain
 ldrh r0,[r5]
 ldr r8,h2t
 mov r1,#{len(T)}
lp: ldrh r2,[r8]
 cmp r2,r0
 beq hit
 add r8,r8,#12
 subs r1,r1,#1
 bne lp
 b plain
hit: ldr r2,h2r
 cmp r0,r2
 bne go
 cmp r3,#8
 beq plain
go: ldrh r3,[r8,#2]
 add r5,r5,r3,lsl #1
 sub r6,r6,r3
 ldrh r2,[r8,#4]
 add r1,r8,#6
 mov r0,r4
 bl o2
 cmp r0,#0
 beq out
 cmp r6,#0
 beq out
plain: mov r0,r4
 mov r1,r5
 mov r2,r6
 bl o2
out: pop {{r4,r5,r6,r7,r8,pc}}
h2m: .word {MARK}
h2n: .word 11172
h2t: .word TABLE
h2r: .word {ord('로')}
'''
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def blob():
    n=len(bytes(ks.asm(ASM.replace('TABLE','0'),BASE)[0]))
    c=bytes(ks.asm(ASM.replace('TABLE',str(BASE+n)),BASE)[0]); assert len(c)==n
    w=words(); return c+struct.pack(f'<{len(w)}H',*w)
def patches():
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
    b=blob(); L=list(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(b,BASE)); p=[i.address for i in L if i.mnemonic=='push']
    h1,h2=p[0],p[3]
    j=lambda a,t:bytes(ks.asm(f'b #{t}',a)[0])
    return [(BASE,b),(0x28b4b0,j(0x28b4b0,h1)),(0x28b59c,j(0x28b59c,h2))]
def apply(c):
    assert c[0x28b4b0-0x100000:][:4].hex()=='f0472de9',c[0x28b4b0-0x100000:][:4].hex()
    assert c[0x28b59c-0x100000:][:4].hex()=='70402de9'
    for a,d in patches():
        o=a-0x100000
        if a==BASE: assert not any(c[o:o+len(d)]) and a+len(d)<=0x409000
        c[o:o+len(d)]=d
if __name__=='__main__':
    for a,d in patches(): print(hex(a),len(d),d[:16].hex())
    from capstone import *
    for i in Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(patches()[0][1],BASE): print(hex(i.address),i.mnemonic,i.op_str)
