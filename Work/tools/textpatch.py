"""textpatch.py: proportional line renderer for MAIN.EXE (from Dancing Summer Vacation's).
glyph (80042318) and line (800427b8) keep their addresses, so no caller changes. The helpers, letter widths and font go in 8006fb10-80070bfc,
library code nothing reaches (deadrange.py). BIOS kanji stay 16 px wide; ASCII 20-7A uses our own font. VRAM layout is unchanged (28 cells of 16x16 a row, from x 640).
Inserts (name 主人公, %e nickname, %x) end at their real length. %e still starts the EVS voice when a1 is 1."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mips import asm
from makefont import glyphs,TOP,ROWS,CH
GLYPH,GEND,LINE,LEND,HELP,HEND=0x80042318,0x80042570,0x800427b8,0x80042bd0,0x8006fb10,0x80070bfc
FRONT='''
; a0 = letter ptr -> v0 = BIOS picture ptr or -1
krom: lbu v0,0(a0)
 lbu a0,1(a0)
 sll v0,v0,8
 j 0x800830b8
 or a0,a0,v0
; v1 = 16 pixels (bit 15 = left) -> 8 bytes at a1, a1 += 8. Uses t0-t3
expand: li t3,2
e1: li t2,1
 move t1,zr
e2: andi t0,v1,0x8000
 beq t0,zr,e3
 sll v1,v1,1
 or t1,t1,t2
e3: sll t2,t2,4
 bne t2,zr,e2
 nop
 sw t1,0(a1)
 addiu t3,t3,-1
 bne t3,zr,e1
 addiu a1,a1,4
 jr ra
 nop
; frame: 16 rect, 24 pixel rows (64), 88 VRAM cell (128, ends at 216), 216-248 saved registers, 252 a1 (byte), 253 cells a line (byte), 254 start the nickname voice at the end (byte; it waits, so the line must be on screen first)
; send the finished 16 px cell (column s4) to VRAM and slide the next one into place
flush: sw ra,248(sp)
 addiu a1,sp,88
 move t6,s6
 li t5,16
f1: lw v1,0(t6)
 addiu t5,t5,-1
 sll v0,v1,16
 sw v0,0(t6)
 srl v1,v1,16
 jal expand
 addiu t6,t6,4
 bne t5,zr,f1
 sll v0,s4,2
 addiu v0,v0,640
 sh v0,16(sp)
 jal 0x8007a8a4
 move a0,zr
 addiu a0,sp,16
 jal 0x8007ab50
 addiu a1,sp,88
 jal 0x8007a8a4
 move a0,zr
 lw ra,248(sp)
 addiu s4,s4,1
 jr ra
 nop
; end of a line: send what is left, blank the rest
finish: jal flush
 nop
 lbu v0,253(sp)
 nop
 slt v0,s4,v0
 bne v0,zr,finish
 nop
done: lbu v0,254(sp)
 nop
 beq v0,zr,d2
 nop
 jal 0x80048680
 nop
d2: lw ra,244(sp)
 lw s0,216(sp)
 lw s1,220(sp)
 lw s2,224(sp)
 lw s3,228(sp)
 lw s4,232(sp)
 lw s5,236(sp)
 lw s6,240(sp)
 jr ra
 addiu sp,sp,256
'''
MAIN='''
; glyph(a0 = letter ptr, a1 = 128 bytes out): same job as before, for the menus that call it directly
glyph: lb v0,0(a0)
 addiu sp,sp,-32
 bgez v0,gret
 sw ra,28(sp)
 jal krom
 sw a1,24(sp)
 lw a1,24(sp)
 li t4,15
 li t0,-1
 bne v0,t0,g1
 li t5,16
 move t4,zr
g1: move t6,v0
g2: beq t4,zr,g3
 move v1,zr
 lbu v1,0(t6)
 lbu t0,1(t6)
 sll v1,v1,8
 or v1,v1,t0
 addiu t6,t6,2
 addiu t4,t4,-1
g3: jal expand
 addiu t5,t5,-1
 bne t5,zr,g2
 nop
gret: lw ra,28(sp)
 li v0,1
 jr ra
 addiu sp,sp,32
; line(a0 = row). s0 text, s1 where to go back to after an insert, s2 insert letters left + 1, s3 pen in cell, s4 cell, s5 width, s6 pixel rows
line: addiu sp,sp,-256
 sw ra,244(sp)
 sw s0,216(sp)
 sw s1,220(sp)
 sw s2,224(sp)
 sw s3,228(sp)
 sw s4,232(sp)
 sw s5,236(sp)
 sw s6,240(sp)
 andi a1,a1,255
 sb a1,252(sp)
 sb zr,254(sp)
 lh v0,104(gp)
 nop
 sb v0,253(sp)
 sll s0,a0,8
 lui v0,hi(0x80092640)
 addiu v0,v0,lo(0x80092640)
 addu s0,s0,v0
 sll v0,a0,4
 sh v0,18(sp)
 li v0,4
 sh v0,20(sp)
 li v0,16
 sh v0,22(sp)
 addiu s6,sp,24
 move s2,zr
 move s3,zr
 move s4,zr
 move t6,s6
l0: sw zr,0(t6)
 addiu v0,v0,-1
 bne v0,zr,l0
 addiu t6,t6,4
next: lbu v0,253(sp)
 lbu s5,0(s0)
 slt v0,s4,v0
 beq v0,zr,todone
 nop
 beq s2,zr,text
 addiu s2,s2,-1
 beq s2,zr,pop
 nop
 bne s5,zr,draw
 nop
pop: move s0,s1
 j next
 move s2,zr
text: beq s5,zr,tofin
 move s2,zr
 lui a0,hi(0x8008f350)
 addiu a0,a0,lo(0x8008f350)
 move a1,s0
 jal 0x80080d08
 li a2,6
 bne v0,zr,notname
 li v0,37
 lui v0,hi(0x8008ff0c)
 lw v0,lo(0x8008ff0c)(v0)
 addiu s1,s0,6
 addiu s0,v0,4220
 j next
 li s2,7
notname: bne s5,v0,draw
 li v1,101
 lbu v0,1(s0)
 addiu s1,s0,2
 beq v0,zr,tofin
 nop
 bne v0,v1,notnick
 li v1,120
 lw v0,3220(gp)
 lw s0,3272(gp)
 lbu v1,0(v0)
 lui v0,hi(0x8008f2b0)
 beq v1,zr,novoice
 lw v0,lo(0x8008f2b0)(v0)
 lbu t0,252(sp)
 lw v0,0(v0)
 li v1,1
 andi v0,v0,1
 bne v0,zr,novoice
 nop
 bne t0,v1,novoice
 nop
 sb v1,254(sp)
novoice: j next
 li s2,13
notnick: bne v0,v1,next
 move s0,s1
 addiu s0,gp,160
 j next
 li s2,7
draw: sltiu v0,s5,128
 beq v0,zr,sjis
 addiu t0,s5,-32
 sltiu v0,t0,91
 bne v0,zr,a1
 addiu s0,s0,1
 move t0,zr
a1: lui t1,hi(WIDTHS)
 addiu t1,t1,lo(WIDTHS)
 lui t2,hi(FONT)
 addiu t2,t2,lo(FONT)
a2: lbu s5,0(t1)
 addiu t1,t1,1
 beq t0,zr,a3
 srl v0,s5,7
 beq v0,zr,a4
 addiu t2,t2,ROWS
 addiu t2,t2,ROWS
a4: j a2
 addiu t0,t0,-1
a3: andi s5,s5,127
 subu t3,zr,v0
 li t7,ROWS
 li t5,1
 li t4,ROWS
 j blit
 addiu t6,s6,TOP4
sjis: jal krom
 move a0,s0
 addiu s0,s0,2
 li t3,-1
 beq v0,t3,adv
 li s5,16
 move t2,v0
 li t7,1
 li t5,2
 li t4,15
 move t6,s6
blit: addu t0,t2,t7
 lbu t0,0(t0)
 lbu v1,0(t2)
 and t0,t0,t3
 sll v1,v1,8
 or v1,v1,t0
 sll v1,v1,16
 srlv v1,v1,s3
 lw t0,0(t6)
 addu t2,t2,t5
 or t0,t0,v1
 sw t0,0(t6)
 addiu t4,t4,-1
 bne t4,zr,blit
 addiu t6,t6,4
adv: addu s3,s3,s5
 sltiu v0,s3,16
 bne v0,zr,next
 nop
 jal flush
 addiu s3,s3,-16
 j next
 nop
tofin: j finish
 nop
todone: j done
 nop
'''
def build():
    """-> {address: bytes}, labels"""
    g=glyphs();w=bytearray();f=bytearray()
    for c in CH:
        adv,rows=g[c];wide=any(r&255 for r in rows)
        w.append(adv|wide<<7);f+=bytes(r>>8 for r in rows)
        if wide:f+=bytes(r&255 for r in rows)
    a,lab=asm(FRONT,HELP);wid=HELP+len(a);font=wid+len(w);help_=a+bytes(w+f)
    sym={**lab,'WIDTHS':wid,'FONT':font,'ROWS':ROWS,'TOP4':TOP*4}
    G,L=MAIN.split('; line(a0')
    gl,l1=asm(G,GLYPH,sym);li,l2=asm('; line(a0'+L,LINE,sym)
    print('glyph',len(gl),'of',GEND-GLYPH,'| line',len(li),'of',LEND-LINE,'| helpers+font',len(help_),'of',HEND-HELP)
    assert l1['glyph']==GLYPH and l2['line']==LINE and len(gl)<=GEND-GLYPH and len(li)<=LEND-LINE and len(help_)<=HEND-HELP
    return {GLYPH:gl,LINE:li,HELP:help_},{**l1,**l2}
def patch(exe):
    """exe = whole MAIN.EXE -> patched copy, same size"""
    e=bytearray(exe);P,lab=build()
    for a,d in P.items(): o=a-0x80038000+0x800;e[o:o+len(d)]=d
    assert len(e)==len(exe);return bytes(e),lab
if __name__=='__main__': build()
