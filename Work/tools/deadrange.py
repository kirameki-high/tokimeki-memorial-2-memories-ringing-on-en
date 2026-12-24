"""deadrange.py: stretches of MAIN.EXE code (function granularity) that nothing reachable refers to.
Reachability: start from the program entry, every address found in data words or in the scene overlays, then follow calls, jumps and lui/addiu from reached functions only."""
import struct,cfg,sys
from multiprocessing import Pool
B=cfg.EB;b=open(cfg.X+'/MAIN.EXE','rb').read();entry=struct.unpack_from('<I',b,16)[0];b=b[2048:];N=len(b)//4;w=struct.unpack('<%dI'%N,b)
def refs(w,base,lo,hi):
    r=set();h={}
    for i in range(lo,hi):
        x=w[i];o=x>>26;im=((x&0xffff)^0x8000)-0x8000;s=x>>21&31
        if o in(2,3):r.add(0x80000000|(x&0x3ffffff)<<2)
        elif o==1 or 4<=o<=7:r.add(base+i*4+4+im*4)
        elif o==15:h[x>>16&31]=(x&0xffff)<<16
        elif o in(8,9,13) or o>=32:
            if s in h:r.add((h[s]+im)&0xffffffff)
        if B<=x<B+N*4:r.add(x)
    return r
def ov(f):
    d=open(f,'rb').read();n=len(d)//4;return refs(struct.unpack('<%dI'%n,d[:n*4]),cfg.OB,0,n)
if __name__=='__main__':
    # code area: between first and last jr ra; functions split at jr ra + 8
    ends=[i+2 for i in range(N) if w[i]==0x03e00008];cs=0x80040b90
    lo=(0x800400-0)and min(i for i in range(N) if w[i]>>16==0x27bd);F=[lo]+[e for e in ends if e>lo];last=ends[-1]
    F=[f for f in F if f<=last];fn=list(zip(F,F[1:]))
    import bisect
    R=set(refs(w,B,0,lo))|{x for x in w[last:]}|refs(w,B,last,N)|{entry}
    with Pool(6) as p:
        for r in p.imap_unordered(ov,cfg.overlays()):R|=r
    seen=set();st=[]
    def add(rs):
        for a in rs:
            i=(a-B)//4
            if lo<=i<last:
                k=bisect.bisect_right(F,i)-1
                if k<len(fn) and k not in seen:seen.add(k);st.append(k)
    add(R)
    while st:
        k=st.pop();add(refs(w,B,*fn[k]))
        # fallthrough when a function has several returns is covered by branches
    run=None;out=[]
    for k,(a,e) in enumerate(fn+[(last,last)]):
        if k<len(fn) and k not in seen:run=run or a;end=e
        elif run:out.append((end*4-run*4,hex(B+run*4),hex(B+end*4)));run=None
    print('code',hex(B+lo*4),hex(B+last*4),'functions',len(fn),'unreached',len(fn)-len(seen))
    for x in sorted(out,reverse=True)[:14]:print(*x)
