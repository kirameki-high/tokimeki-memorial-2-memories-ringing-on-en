"""deadcode.py: functions in the main program that nothing refers to (calls, jumps, branches, pointers, lui/addiu, lui/ori) in the program or any overlay."""
import struct,glob,cfg
B=cfg.EB
b=open(cfg.X+'/MAIN.EXE','rb').read()[2048:];w=struct.unpack('<%dI'%(len(b)//4),b)
ref=set()
def scan(w,base):
    hi={}
    for i,x in enumerate(w):
        pc=base+i*4;o=x>>26;im=((x&0xffff)^0x8000)-0x8000;rs=x>>21&31
        if o in(2,3): ref.add(0x80000000|(x&0x3ffffff)<<2)
        if o in(1,4,5,6,7): ref.add(pc+4+im*4)
        ref.add(x)
        if o==15: hi.setdefault(x>>16&31,[]).append((x&0xffff)<<16)
        if o in(9,13) :
            for h in hi.get(rs,[])[-4:]: ref.add((h+im)&0xffffffff);ref.add(h|x&0xffff)
scan(w,B)
for f in cfg.overlays():
    d=open(f,'rb').read();n=len(d)//4;scan(struct.unpack('<%dI'%n,d[:n*4]),cfg.OB)
start=[B+i*4 for i in range(2,len(w)) if w[i-2]==0x03e00008 and w[i]>>16==0x27bd and w[i]&0x8000]
allret=[B+i*4+8 for i in range(len(w)) if w[i]==0x03e00008]
for a in start:
    if a in ref or a>0x80088000: continue
    # extend over following unreferenced code
    e=min(x for x in allret if x>a)
    while not any(r in ref for r in range(e,e+4,4)) and w[(e-B)//4]!=0 and e in allret:
        n=[x for x in allret if x>e]
        if not n: break
        e=n[0]
    inner=[hex(r) for r in range(a,e,4) if r in ref]
    if e-a>=300: print(hex(a),hex(e),e-a,'inner refs',len(inner))
