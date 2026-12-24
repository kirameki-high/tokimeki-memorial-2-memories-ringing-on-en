"""nameentry.py: English name entry (run after menutext.patch). The whole Japanese name screen (8004d3b8-8004eca4: kana grid, kanji lists)
is replaced by a new loop with the same screen layout and cursor: capitals on the left, small letters on the right.
Names are plain ASCII, up to 6 letters, in the same 8-byte fields (surname save+4220, given save+4212). The two "reading" screens are skipped;
a finished English name is copied to its reading field too (a2 = distance), because nicknames are built from it. An imported Japanese name can be kept."""
import struct,sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from mips import asm
B=0x80038000;F0,F1=0x8004d3b8,0x8004eca4
G=["ABCDE FGHIJabcde fghij","KLMNO PQRSTklmno pqrst","UVWXY Z-'. uvwxy z-'. ","01234 56789           "," "*22]
PROMPT={0x8003cf18:"Your surname?",0x8003cf48:"Your first name?"}
def wide(s): return ''.join('　' if c==' ' else {'-':'－',"'":'’','.':'．'}.get(c,chr(ord(c)+0xfee0)) for c in s)
CODE='''
; ename(a0 = prompt, a1 = name, a2 = distance to its reading). s0 column, s1 row, s2 name, s3 reading, s4 frames, s5 pad, s6 prompt
ename: addiu sp,sp,-64
 sw ra,56(sp)
 sw s0,24(sp)
 sw s1,28(sp)
 sw s2,32(sp)
 sw s3,36(sp)
 sw s4,40(sp)
 sw s5,44(sp)
 sw s6,48(sp)
 move s6,a0
 move s2,a1
 addu s3,a1,a2
 li t0,6
 sh t0,3376(gp)
 sw zr,3308(gp)
 sw zr,3312(gp)
 sw zr,3316(gp)
 move s0,zr
 move s1,zr
 move s4,zr
; panels: left halves first, because drawing a string clears the rest of its row
 move s5,zr
d1: li a0,640
 jal rowadr
 move a2,zr
 jal 0x80042700
 nop
 li a0,704
 jal rowadr
 li a2,24
 jal 0x80042700
 nop
 addiu s5,s5,1
 slti t0,s5,5
 bne t0,zr,d1
 nop
 li a0,640
 li a1,80
 jal 0x80042700
 move a2,s6
 li a0,640
 li a1,112
 lui a2,hi(T1)
 jal 0x80042700
 addiu a2,a2,lo(T1)
 li a0,660
 li a1,112
 lui a2,hi(T3)
 jal 0x80042700
 addiu a2,a2,lo(T3)
 li a0,668
 li a1,112
 lui a2,hi(T2)
 jal 0x80042700
 addiu a2,a2,lo(T2)
show: jal draw
 nop
loop: sh s0,3364(gp)
 jal 0x8004f5cc
 sh s1,3366(gp)
 lui v0,0x8009
 lbu v0,-3371(v0)
 addiu s4,s4,1
 bne v0,zr,out
 slti t0,s4,20
 bne t0,zr,loop
 nop
 lui v0,0x8009
 lw v0,-3400(v0)
 nop
 lw s5,0(v0)
 nop
 andi t0,s5,0xf000
 bne t0,zr,move1
 andi t0,s5,0x20
 bne t0,zr,ok
 andi t0,s5,0x40
 bne t0,zr,del
 andi t0,s5,0x800
 bne t0,zr,fin
 nop
 j loop
 nop
; circle
ok: li t0,5
 bne s1,t0,letter
 nop
 beq s0,zr,del
 nop
fin: lbu t0,0(s2)
 nop
 beq t0,zr,err
 slti t1,t0,128
 beq t1,zr,fin2
 nop
 move a0,s3
 jal 0x80080d18
 move a1,s2
fin2: jal 0x8004706c
 nop
out: lw ra,56(sp)
 lw s0,24(sp)
 lw s1,28(sp)
 lw s2,32(sp)
 lw s3,36(sp)
 lw s4,40(sp)
 lw s5,44(sp)
 lw s6,48(sp)
 li v0,1
 jr ra
 addiu sp,sp,64
letter: jal 0x80080d38
 move a0,s2
 slti t0,v0,6
 beq t0,zr,err
 addu t2,s2,v0
 move t3,v0
 jal cell
 nop
 sb v0,0(t2)
 sb zr,1(t2)
 bne t3,zr,l2
 slti t0,s0,11
 beq t0,zr,l2
 nop
 addiu s0,s0,11
 jal cell
 li t0,32
 bne v0,t0,l2
 nop
 addiu s0,s0,-11
l2: jal 0x8004706c
 nop
 j show
 nop
err: jal 0x800470d4
 nop
 j loop
 nop
; cross: take off the last letter (one or two bytes)
del: lbu t0,0(s2)
 move t1,s2
 beq t0,zr,err
 nop
e1: move t2,t1
 slti t3,t0,128
 bne t3,zr,e2
 addiu t1,t1,1
 addiu t1,t1,1
e2: lbu t0,0(t1)
 nop
 bne t0,zr,e1
 nop
 jal 0x80047004
 sb zr,0(t2)
 j show
 nop
; directions: up 1000 right 2000 down 4000 left 8000
move1: jal 0x80046f9c
 nop
 li t0,5
 andi t1,s5,0x5000
 bne t1,zr,vert
 andi t1,s5,0x2000
 bne s1,t0,h0
 nop
 j loop
 xori s0,s0,1
h0: li t2,-1
 beq t1,zr,h1
 nop
 li t2,1
h1: addu s0,s0,t2
 bgez s0,h2
 slti t0,s0,22
 li s0,21
h2: bgez s0,h3
 nop
h3: slti t0,s0,22
 bne t0,zr,h4
 nop
 move s0,zr
h4: jal cell
 li t0,32
 beq v0,t0,h1
 nop
 j loop
 nop
vert: li t2,-1
 andi t1,s5,0x4000
 beq t1,zr,v1a
 nop
 li t2,1
v1a: bne s1,t0,v2
 nop
 beq s0,zr,v1b
 nop
 li s0,11
v1b: bltz t2,v2
 nop
 li s1,-1
v2: addu s1,s1,t2
 bltz s1,v5
 li t0,5
 beq s1,t0,v5
 nop
 jal cell
 li t0,32
 beq v0,t0,v2
 nop
 j loop
 nop
v5: slti s0,s0,11
 xori s0,s0,1
 j loop
 li s1,5
; letter under the cursor -> v0 (uses t4, t5)
cell: sll t4,s1,1
 addu t4,t4,s1
 sll t4,t4,1
 addu t4,t4,s1
 sll t4,t4,1
 subu t4,t4,s1
 subu t4,t4,s1
 subu t4,t4,s1
 sll t4,t4,1
 addu t4,t4,s0
 lui t5,hi(GRID)
 addiu t5,t5,lo(GRID)
 addu t5,t5,t4
 lbu v0,0(t5)
 jr ra
 nop
; row s5: a1 = y, a2 = its string (a2 in = 0 left, 24 right)
rowadr: sll t0,s5,1
 addu t0,t0,s5
 sll t0,t0,4
 addu a2,a2,t0
 lui t0,hi(ROWS2)
 addiu t0,t0,lo(ROWS2)
 addu a2,a2,t0
 jr ra
 sll a1,s5,4
; name line: the letters so far, then dashes up to six
draw: addiu sp,sp,-40
 sw ra,36(sp)
 addiu a0,sp,16
 jal 0x80080d18
 move a1,s2
 jal 0x80080d38
 addiu a0,sp,16
 addiu t0,sp,16
 addu t0,t0,v0
 li t1,95
w1: slti t2,v0,6
 beq t2,zr,w2
 addiu v0,v0,1
 sb t1,0(t0)
 j w1
 addiu t0,t0,1
w2: sb zr,0(t0)
 li a0,640
 li a1,96
 jal 0x80042700
 addiu a2,sp,16
 lw ra,36(sp)
 nop
 jr ra
 addiu sp,sp,40
skip: jr ra
 li v0,1
'''
def patch(exe):
    b=bytearray(exe[0x800:]);src=exe[0x800:]
    D=bytearray();S={}
    def put(k,d):
        D.extend(bytes(-len(D)%4));S[k]=len(D);D.extend(d)
    put('GRID',''.join(G).encode())
    put('ROWS2',b''.join(wide(r[i:i+11]).encode('cp932')+b'\0\0' for r in G for i in (0,11)))
    put('T1',b'Name\0');put('T2',b'OK\0');put('T3',b'Del\0')
    assert all(len(r)==22 for r in G)
    n=len(asm(CODE,F0,{k:F0 for k in S})[0]);code,L=asm(CODE,F0,{k:F0+n+v for k,v in S.items()});assert len(code)==n
    new=code+bytes(D);assert len(new)<=F1-F0
    b[F0-B:F1-B]=new.ljust(F1-F0,b'\0')
    w=lambda a:struct.unpack_from('<I',src,a-B)[0];call=3<<26|(F0>>2&0x3ffffff)
    for a in(0x8004f11c,0x8004f178,0x8004f254,0x8004f2b0): assert w(a)==call
    for a in(0x8004f11c,0x8004f254): struct.pack_into('<I',b,a-B,3<<26|(L['skip']>>2&0x3ffffff))
    for a,d in((0x8004f174,34),(0x8004f2ac,16)): assert w(a)==0x24060006;struct.pack_into('<I',b,a-B,0x24060000|d)
    # label sprite 64 px wide instead of 32; the OK sprite reads from u=112 instead of 48
    for a,x,y in((0x8004b728,0xafb20014,0xafb70014),(0x8004b7ac,0x24020030,0x24020070)): assert w(a)==x;struct.pack_into('<I',b,a-B,y)
    for a,t in PROMPT.items():
        o=a-B;e=src.index(b'\0',o);end=(e//4+1)*4;d=t.encode()+b'\0';print(hex(a),src[o:e].decode('cp932'),end-o,len(d)) if __name__=='__main__' else 0
        assert len(d)<=end-o;b[o:end]=d.ljust(end-o,b'\0')
    if __name__=='__main__': print('name entry',len(new),'of',F1-F0)
    return exe[:0x800]+bytes(b)
if __name__=='__main__': patch(open(H+'/../x1/MAIN.EXE','rb').read())
