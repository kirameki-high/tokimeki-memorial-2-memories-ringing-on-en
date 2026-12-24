"""mips.py: tiny two-pass R3000 assembler. asm(text, base) -> bytes. Delay slots are written by hand."""
import struct,re
R={n:i for i,n in enumerate('zr at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
RR={'sllv':4,'srlv':6,'addu':33,'subu':35,'and':36,'or':37,'xor':38,'slt':42,'sltu':43}
SH={'sll':0,'srl':2,'sra':3}
IM={'addiu':9,'slti':10,'sltiu':11,'andi':12,'ori':13,'xori':14}
MEM={'lb':32,'lh':33,'lw':35,'lbu':36,'lhu':37,'sb':40,'sh':41,'sw':43}
def asm(src,base,sym={}):
    lab=dict(sym);out=[];pc=base;L=[]
    for l in src.splitlines():
        l=l.split(';')[0].strip()
        while ':' in l: n,l=l.split(':',1);lab[n.strip()]=pc;l=l.strip()
        if l: L.append((pc,l));pc+=4
    def v(x):
        x=x.strip()
        m=re.match(r'(hi|lo)\((.+)\)$',x)
        if m:
            a=v(m[2]);return (a+0x8000)>>16 if m[1]=='hi' else ((a&0xffff)^0x8000)-0x8000
        return lab[x] if x in lab else int(x,0)
    for pc,l in L:
        o,_,a=l.partition(' ');a=[x.strip() for x in a.split(',')] if a else []
        if o=='nop': w=0
        elif o=='move': w=R[a[1]]<<21|R[a[0]]<<11|33
        elif o in RR:
            if o in('sllv','srlv'): w=R[a[2]]<<21|R[a[1]]<<16|R[a[0]]<<11|RR[o]
            else: w=R[a[1]]<<21|R[a[2]]<<16|R[a[0]]<<11|RR[o]
        elif o in SH: w=R[a[1]]<<16|R[a[0]]<<11|int(a[2])<<6|SH[o]
        elif o in IM:
            i=v(a[2]);assert -32768<=i<65536,l;w=IM[o]<<26|R[a[1]]<<21|R[a[0]]<<16|i&0xffff
        elif o=='li': i=v(a[1]);assert -32768<=i<32768;w=9<<26|R[a[0]]<<16|i&0xffff
        elif o=='lui': w=15<<26|R[a[0]]<<16|v(a[1])&0xffff
        elif o in MEM:
            m=re.match(r'(.*)\((\w+)\)$',a[1]);i=v(m[1] or '0');assert -32768<=i<32768,l;w=MEM[o]<<26|R[m[2]]<<21|R[a[0]]<<16|i&0xffff
        elif o in('j','jal'): w=(2 if o=='j' else 3)<<26|(v(a[0])>>2&0x3ffffff)
        elif o=='jr': w=R[a[0]]<<21|8
        elif o in('beq','bne'): w=(4 if o=='beq' else 5)<<26|R[a[0]]<<21|R[a[1]]<<16|((v(a[2])-pc-4)>>2)&0xffff
        elif o in('bltz','bgez'): w=1<<26|R[a[0]]<<21|(o=='bgez')<<16|((v(a[1])-pc-4)>>2)&0xffff
        else: raise ValueError(l)
        if o in('beq','bne','bltz','bgez'): assert -32768<=(v(a[-1])-pc-4)>>2<32768,('branch too far',l)
        out.append(w)
    return struct.pack('<%dI'%len(out),*out),lab
