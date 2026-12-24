"""flags2.py: which save-block bytes (pointer at 8008ff0c, block at 80010000) and program variables each scene compares, and with what -> flags/SCENE.txt
(lines "address size value value ..." for the explorer) and flags2.json"""
import os,struct,glob,collections,json,sys
W=os.path.dirname(os.path.abspath(__file__))+'/../..';GP=0x8008f2a4;SZ={32:1,33:2,35:4,36:1,37:2};allc=collections.Counter();D={}
for p in sorted(glob.glob(W+'/x1/BIN*/*.BIN')):
    b=open(p,'rb').read();n=len(b)//4;w=struct.unpack('<%dI'%n,b[:n*4]);kind={};F=collections.defaultdict(collections.Counter)   # kind[reg]=('hi',v)|('con',v)|('ptr',base)|('val',addr,size)
    for i,x in enumerate(w):
        if not x: continue
        o=x>>26;s,t,d=x>>21&31,x>>16&31,x>>11&31;im=(x&0xffff^0x8000)-0x8000;ks=kind.get(s)
        if o==15: kind[t]=('hi',(x&0xffff)<<16)
        elif o in SZ:
            a=GP+im if s==28 else ks[1]+im if ks and ks[0] in('hi','ptr') else None
            if a is None: kind.pop(t,None)
            elif a==0x8008ff0c and o==35: kind[t]=('ptr',0x80010000)
            else: kind[t]=('val',a,SZ[o])
        elif o==9:
            if s==0: kind[t]=('con',im)
            elif ks and ks[0] in('hi','ptr'): kind[t]=('ptr',ks[1]+im)
            else: kind.pop(t,None)
        elif o in(10,11):
            if ks and ks[0]=='val': F[ks[1:]][im]+=1;F[ks[1:]][im-1]+=1
            kind.pop(t,None)
        elif o in(4,5):
            for u,v in((s,t),(t,s)):
                k=kind.get(u)
                if k and k[0]=='val':
                    if v==0: F[k[1:]][0]+=1;F[k[1:]][1]+=1
                    elif kind.get(v,('',))[0]=='con': F[k[1:]][kind[v][1]]+=1
        elif o==12 and ks and ks[0]=='val': kind[t]=ks
        elif o==0 and (x&63) in(0,2,3): kind[d]=kind.get(t) or ('',)
        elif o==0 and (x&63) in(32,33,37) and t==0: kind[d]=ks or ('',)
        elif o==0: kind.pop(d,None)
        elif o in(8,13,14): kind.pop(t,None)
        elif o==3:
            for r in list(range(1,16))+[24,25,31]: kind.pop(r,None)
    nm=os.path.basename(p)[:-4];D[nm]={'%x:%d'%k:dict(v) for k,v in F.items()}
    keep=[(k,sorted(x for x in v if 0<=x<(1<<8*k[1]))[:16]) for k,v in sorted(F.items()) if 0x80010000<=k[0]<0x80012000]
    open(W+'/emu/coverage/flags/%s.txt'%nm.upper(),'w').write(''.join('%x %d %s\n'%(k[0],k[1],' '.join(map(str,v))) for k,v in keep if v))
    for k,v in F.items(): allc[k]+=sum(v.values())
json.dump(D,open(W+'/emu/coverage/flags2.json','w'))
for k,c in sorted(allc.items()):
    q='%x:%d'%k;vs=set().union(*[set(d.get(q,{})) for d in D.values()]);print('%x'%k[0],k[1],c,sorted(vs)[:20],'scenes',sum(q in d for d in D.values()))
