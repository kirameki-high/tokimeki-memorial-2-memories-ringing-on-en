"""Tiny MIPS R3000 disassembler: da.py FILE BASE_HEX SKIP_HEX ADDR_HEX COUNT"""
import sys,struct
R='zr at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
def dis(x,pc):
    o=x>>26;s,t,d,h=x>>21&31,x>>16&31,x>>11&31,x>>6&31;i=x&0xffff;si=(i^0x8000)-0x8000
    if x==0:return 'nop'
    if o==0:
        f=x&63
        if f in(0,2,3):return f"{ {0:'sll',2:'srl',3:'sra'}[f]} {R[d]},{R[t]},{h}"
        n={4:'sllv',6:'srlv',7:'srav',33:'addu',32:'add',35:'subu',36:'and',37:'or',38:'xor',39:'nor',42:'slt',43:'sltu'}
        if f in n:return f'{n[f]} {R[d]},{R[s]},{R[t]}'
        if f==8:return 'jr '+R[s]
        if f==9:return 'jalr '+R[s]
        if f in(16,18):return ('mfhi ' if f==16 else 'mflo ')+R[d]
        return {24:'mult',25:'multu',26:'div',27:'divu'}.get(f,f'sp{f}')+f' {R[s]},{R[t]}'
    if o in(2,3):return ('j ' if o==2 else 'jal ')+hex(0x80000000|(x&0x3ffffff)<<2)
    b=hex(pc+4+si*4)
    if o==1:return ('bltz ' if t&1==0 else 'bgez ')+R[s]+','+b
    if o in(4,5):return ('beq ' if o==4 else 'bne ')+f'{R[s]},{R[t]},{b}'
    if o in(6,7):return ('blez ' if o==6 else 'bgtz ')+R[s]+','+b
    if o==15:return f'lui {R[t]},{hex(i)}'
    n={8:'addi',9:'addiu',10:'slti',11:'sltiu',12:'andi',13:'ori',14:'xori'}
    if o in n:return f'{n[o]} {R[t]},{R[s]},{hex(i) if o>11 else si}'
    n={32:'lb',33:'lh',34:'lwl',35:'lw',36:'lbu',37:'lhu',38:'lwr',40:'sb',41:'sh',42:'swl',43:'sw',46:'swr'}
    return f"{n.get(o,'op%d'%o)} {R[t]},{si}({R[s]})"
if __name__=='__main__':
    f,B,S,A,n=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4],16),int(sys.argv[5])
    b=open(f,'rb').read()[S:]
    for k in range(n):
        a=A+k*4;print(hex(a)[2:],dis(struct.unpack_from('<I',b,a-B)[0],a))
