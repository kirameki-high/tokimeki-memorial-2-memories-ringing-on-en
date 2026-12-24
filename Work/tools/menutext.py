"""menutext.py: English text and narrow drawing for everything MAIN.EXE writes itself (run after textpatch.patch).
Every menu goes through two functions: 80042700 draws a string at (x,y) in VRAM, 80052a34 says how many 16 px cells it is wide.
Both now jump to proportional versions at 80081fb4 (unused code). Text: menus/exe_en.tsv, menus/credits_en.tsv. patch(exe,labels) -> bytes, same size."""
import struct,sys,os,re,collections
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);W=H+'/..'
from mips import asm
from makefont import glyphs
import textpatch
B=0x80038000;GP=0x8008f2a4;CODE,CEND=0x80081fb4,0x80082f70;TBL,NCRED=0x8008849c,357
POOL=[(0x80046234,3352)]                               # unused code within reach of lui 0x8004
ASM='''
; nstr(a0 = x, a1 = y, a2 = string): the frame of the dialogue line function, then into its loop
nstr: addiu sp,sp,-256
 sw ra,244(sp)
 sw s0,216(sp)
 sw s1,220(sp)
 sw s2,224(sp)
 sw s3,228(sp)
 sw s4,232(sp)
 sw s5,236(sp)
 sw s6,240(sp)
 li v0,0x1c00
 sw v0,252(sp)
 move s0,a2
 addiu s4,a0,-640
 srl s4,s4,2
 sh a1,18(sp)
 li v0,4
 sh v0,20(sp)
 li v0,16
 sh v0,22(sp)
 addiu s6,sp,24
 move s2,zr
 move s3,zr
 j l0
 move t6,s6
; nlen(a0 = string) -> v0 = width in 16 px cells, rounded up
nlen: lui t1,hi(WIDTHS)
 addiu t1,t1,lo(WIDTHS)
 move v1,zr
n1: lbu v0,0(a0)
 nop
 beq v0,zr,n9
 slti t0,v0,128
 beq t0,zr,n2
 addiu v0,v0,-32
 sltiu t0,v0,91
 bne t0,zr,n3
 addiu a0,a0,1
 move v0,zr
n3: addu t2,t1,v0
 lbu v0,0(t2)
 nop
 andi v0,v0,127
 j n1
 addu v1,v1,v0
n2: addiu a0,a0,2
 j n1
 addiu v1,v1,16
n9: addiu v0,v1,15
 jr ra
 srl v0,v0,4
'''
G=glyphs()
def width(t): return sum(G[c][0] if c in G else 16 for c in t)
def pad(t,px):                                         # trailing spaces until at least px wide
    while width(t)<px: t+=' '
    return t
def centre(t,px):
    n=0
    while width(' '*(n+1)+t)<=(px+width(t))/2: n+=1
    return pad(' '*n+t,px)
def strings():
    L=[l.split('\t') for l in open(W+'/menus/exe_en.tsv',encoding='utf8').read().split('\n') if l and l[0]!='#']
    L=[[int(a,16),m,t] for a,m,t in L];out=[]
    for i,(a,m,t) in enumerate(L):
        if m[0]=='c':                                  # box: at least as wide as every line that can follow it
            j=i+1;px=width(t);n=0
            while j<len(L) and (L[j][1]=='-' and n<3): px=max(px,width(L[j][2]));j+=1;n+=1
            t=pad(t,min(px,448))
        if m=='t': t=centre(t,368)
        out.append((a,'p' if m=='p' else '-',t))
    return out
def refs(b,targets):
    n=len(b)//4;w=struct.unpack('<%dI'%n,b[:n*4]);T=collections.defaultdict(list);hi={}
    for i,x in enumerate(w):
        if x in targets: T[x].append(('ptr',i*4))
        if B+i*4>=0x80088000: continue
        o,s,t=x>>26,x>>21&31,x>>16&31
        if o==15: hi[t]=(i,(x&0xffff)<<16)
        elif o==9:
            im=((x&0xffff)^0x8000)-0x8000
            if s in hi and i-hi[s][0]<300 and hi[s][1]+im in targets: T[hi[s][1]+im].append(('lo',i*4))
    return T
def patch(exe,lab):
    src=exe[0x800:];b=bytearray(src);bad=[]
    wd=textpatch.HELP+len(asm(textpatch.FRONT,textpatch.HELP)[0])
    code,l=asm(ASM,CODE,{**lab,'WIDTHS':wd});assert len(code)<=CEND-CODE;b[CODE-B:CODE-B+len(code)]=code
    for a,t in ((0x80042700,'nstr'),(0x80052a34,'nlen')): struct.pack_into('<2I',b,a-B,2<<26|(l[t]>>2&0x3ffffff),0)
    rd=lambda a:src[a-B:src.index(b'\0',a-B)]
    S=strings();cred=dict(l.split('\t') for l in open(W+'/menus/credits_en.tsv',encoding='utf8').read().split('\n') if l)
    C={}                                               # credits: slot address -> English
    for i in range(NCRED):
        a=struct.unpack_from('<I',src,TBL-B+i*4)[0]
        if a and len(rd(a).strip())and rd(a).decode('cp932').strip('　'): C[a]=cred[rd(a).decode('cp932')]
    for a,t in C.items():
        if width(t)>440: bad.append((hex(a),t,'credit too wide'))
    T=refs(src,{a for a,_,_ in S}|set(C));free=[list(p) for p in POOL];todo=[]
    for a,m,t in S+[(a,'c',t) for a,t in C.items()]:
        if t[0] in '１２３４' and m!='p':                     # choice boxes are 8 px a letter wide: pad the wide ones
            while 8*(len(t)-1)<width(t[1:])+2: t+=' '
        o=a-B;n=len(rd(a));end=(o+n)//4*4+4;assert not any(src[o+n:end]),hex(a);d=t.encode('cp932')+b'\0'
        if width(t)>448: bad.append((hex(a),t,'too wide',width(t)))
        if m=='p':
            if len(d)>end-o or len(d)>n+1 and a<0x8008f000: bad.append((hex(a),t,'does not fit its slot',len(d),n+1));continue
            b[o:end]=d.ljust(end-o,b'\0');continue
        if not T[a]: bad.append((hex(a),t,'no reference'));continue
        b[o:end]=bytes(end-o);todo.append((a,d))
        if a<0x80040000: free.append([a,end-o])
    b[POOL[0][0]-B:POOL[0][0]-B+POOL[0][1]]=bytes(POOL[0][1])
    free.sort();F=[]
    for s,n in free:
        if F and sum(F[-1])==s: F[-1][1]+=n
        else: F.append([s,n])
    at={}
    for d in sorted({d for _,d in todo},key=lambda d:(-len(d),d)):
        g=min((x for x in F if x[1]>=len(d)),key=lambda x:(x[1],x[0]),default=None);assert g,d
        at[d]=g[0];b[g[0]-B:g[0]-B+len(d)]=d;k=(len(d)+3)//4*4;g[0]+=k;g[1]-=k
    for a,d in todo:
        for k,o in T[a]:
            if k=='ptr': struct.pack_into('<I',b,o,at[d])
            else: assert a>>16==0x8003;struct.pack_into('<H',b,o,at[d]&0xffff)
    for a in (0x8004f540,0x80056c9c): struct.pack_into('<H',b,a-B,(0x8008fec0-0x80090000)&0xffff)   # 君 -> the くん string
    if __name__=='__main__': print(len(todo),'strings moved,',sum(x[1] for x in F),'bytes left')
    for x in bad: print('MENU CHECK',*x)
    return exe[:0x800]+bytes(b),not bad
if __name__=='__main__':
    e=open(W+'/x1/MAIN.EXE','rb').read();p,lab=textpatch.patch(e);o,ok=patch(p,lab);print('ok' if ok else 'PROBLEMS',len(o)==len(e))
