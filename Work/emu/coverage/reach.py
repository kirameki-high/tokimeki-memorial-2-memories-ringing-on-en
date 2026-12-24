"""reach.py DIR,DIR.. [-g] [SCENE...]: unseen lines split into dead code (the game can never reach it) and reachable ones; -g lists the story conditions before each reachable block"""
import struct,glob,collections,sys,os,re
W=os.path.dirname(os.path.abspath(__file__))+'/../..';B=0x800d4000;GP=0x8008f2a4
a=[x for x in sys.argv[1:] if x!='-g'];G='-g' in sys.argv;dirs=a[0].split(',');only=[x.upper() for x in a[1:]]
def norm(t): return (t[1:] if t and t[0] in '１２３４５６７８９' else t).rstrip()
seen=set();per=collections.defaultdict(set)
for d in dirs:
    for p in glob.glob(f'{W}/emu/{d}/*.txt'):
        s={norm(l.decode('cp932','replace')) for l in open(p,'rb').read().split(b'\n')};seen|=s;per[os.path.basename(p).split('_')[0].upper()]|=s
rows=collections.defaultdict(list)
for l in open(W+'/../translations/script_en.tsv',encoding='utf8').read().split('\n')[1:]:
    if l: f,o,k,e,j=l.split('\t');rows[f[:-4]].append((int(o,16),k,norm(e)))
allv=set();live=[];dead=[];wrong=0;gates=collections.Counter()
for p in sorted(glob.glob(W+'/x1/BIN*/S*.BIN')):
    nm=os.path.basename(p)[:-4]
    if nm not in rows: continue
    b=open(p,'rb').read();n=len(b)//4;w=struct.unpack('<%dI'%n,b[:n*4]);mn=min(r[0] for r in rows[nm])//4
    pro=[i for i,x in enumerate(w) if x>>16==0x27bd and x&0x8000];st=min([i for i in pro if i>max([0]+[j for j in range(mn) if 0]) and any(w[i+k]>>16==0xafbf for k in range(1,9) if i+k<n)] or [mn])
    todo=pro+[(x-B)//4 for x in w if B+st*4<=x<B+n*4 and x%4==0];S=set()
    while todo:
        i=todo.pop()
        while 0<=i<n and i not in S:
            S.add(i);x=w[i];o=x>>26;s,t=x>>21&31,x>>16&31;im=((x&0xffff)^0x8000)-0x8000
            if o==2: S.add(i+1);i=((x&0x3ffffff)*4+0x80000000-B)//4;continue
            if o in(1,4,5,6,7):
                todo.append(i+1+im)
                if o==4 and s==t: S.add(i+1);break
            if o==0 and x&63==8: S.add(i+1);break
            i+=1
    # conditions
    C=[];hi={};pend={};con={}
    for i,x in enumerate(w):
        o=x>>26;s,t,d=x>>21&31,x>>16&31,x>>11&31;im=((x&0xffff)^0x8000)-0x8000
        if x==0: continue
        if o==15: hi[t]=(x&0xffff)<<16;pend.pop(t,None);con.pop(t,None)
        elif o in(32,33,35,36,37): 
            q=GP+im if s==28 else hi.get(s,0)+im;pend.pop(t,None);con.pop(t,None);hi.pop(t,None);pend[t]=(q,s,im)
        elif o in(8,9) and s==0: con[t]=im;pend.pop(t,None)
        elif o in(10,11) and s in pend: pend[t]=('<%d'%im,)+pend[s]
        elif o in(4,5) and (s in pend or t in pend):
            u,v=(s,t) if s in pend else (t,s);q=pend[u];C.append((i*4,('%s'%(' '.join('%x'%z if isinstance(z,int) and z>99999 else str(z) for z in q)))+(' == ' if o==4 else ' != ')+str(con.get(v,0) if v else 0)))
    prev=False
    for o,k,t in rows[nm]:
        allv.add(t);ok=o//4 in S
        if not ok and t in per[nm]: wrong+=1
        if t in seen: prev=False;continue
        if ok:
            live.append((nm,t));g=[c for q,c in C if q<o][-3:]
            if not prev and (not only or nm in only): gates[g[-1] if g else '-']+=1;G and only and print(nm,'%x'%o,t[:60],'|',' ; '.join(g))
        else: dead.append((nm,t))
        prev=ok
L={t for _,t in live};D={t for _,t in dead}-L
print('different lines',len(allv),'| seen',len(allv&seen),'(%.1f%%)'%(100*len(allv&seen)/len(allv)),'| reachable, not seen',len(L),'| can never be shown',len(D),'| called dead but seen',wrong)
if not G: print(collections.Counter(nm for nm,_ in live).most_common())
elif not only: print(gates.most_common(60))
