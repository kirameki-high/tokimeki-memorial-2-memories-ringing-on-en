"""calls.py: which MAIN.EXE functions the scene files call, how often, and the strings they are given."""
import struct,collections,os;from multiprocessing import Pool
import cfg
def one(f):
    b=open(f,'rb').read();n=len(b)//4;w=struct.unpack('<%dI'%n,b[:n*4]);T=[]
    for i,x in enumerate(w):
        if x>>26!=3: continue
        t=0x80000000|(x&0x3ffffff)<<2;hi={};arg={}
        if not cfg.EB<=t<0x80090000: continue
        for y in list(w[max(0,i-8):i])+[w[min(i+1,n-1)]]:
            if y>>26==15: hi[y>>16&31]=(y&0xffff)<<16
            elif y>>26==9 and (y>>21&31) in hi:
                v=(hi[y>>21&31]+((y&0xffff)^0x8000)-0x8000)-cfg.OB
                if 0<=v<len(b): arg[y>>16&31]=b[v:v+60].split(b'\0')[0]
        T.append((t,[arg.get(r) for r in(4,5,6,7)]))
    return os.path.basename(f)[:-4],T
if __name__=='__main__':
    C=collections.Counter();S=collections.defaultdict(list)
    with Pool(6) as p:
        for n,T in p.imap(one,cfg.overlays()):
            for t,a in T:
                C[t]+=1
                for k,s in enumerate(a):
                    if s: S[t,k].append(s)
    for t,c in C.most_common(45):
        print(hex(t),c,*(f"a{k}:{len(S[t,k])}/{len(set(S[t,k]))} {[s.decode('cp932','replace')[:22] for s in S[t,k][3::max(1,len(S[t,k])//3)][:3]]}" for k in range(4) if S[t,k]))
