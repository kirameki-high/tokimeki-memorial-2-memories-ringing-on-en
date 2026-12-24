"""tm.py DIR NAME... then tm.py -w DIR NAME...: reuse finished lines for a new overlay.
An utterance is a line that does not start with a space plus its continuation lines. One whose Japanese is already translated somewhere
(best: with the same neighbours) is copied. The first form prints the rest as `line number|Japanese` and remembers it in DIR/NAME.miss; reused
English shows as `line number=`, with `=?` and the Japanese when no neighbour matches (check those: short replies depend on context).
Then DIR/NAME holds English for exactly the missing utterances, in order; one starting `@LINE ` replaces a reused utterance instead.
-w merges both and writes translations/NAME.txt."""
import sys,os,glob,collections
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
J=collections.defaultdict(list)
for l in open(R+'/handoff/script_jp.tsv',encoding='utf8').read().split('\n')[1:]:
    if l: c=l.split('\t');J[c[0].split('.')[0]].append(c[7])
def utt(L,sp):
    o=[]
    for i,x in enumerate(L):
        if x[:1] not in sp or not o: o.append((i,[x]))
        else: o[-1][1].append(x)
    return o
def memory(skip):
    M=collections.defaultdict(list)
    for p in sorted(glob.glob(R+'/translations/*.txt')):
        n=os.path.basename(p)[:-4]
        if n in skip or n not in J: continue
        e=open(p,encoding='utf8').read().rstrip('\n').split('\n')
        if len(e)!=len(J[n]): continue
        u=[None]+[tuple(x[1]) for x in utt(J[n],'　')]+[None];s=[x[0] for x in utt(J[n],'　')]
        for i in range(1,len(u)-1): M[u[i]].append((u[i-1],u[i+1],e[s[i-1]:s[i-1]+len(u[i])],n))
    return M
a=sys.argv[1:];fill=a[0]=='-w';a=a[fill:];D=a[0];a=a[1:]
for n in a:
    M=memory({n});U=utt(J[n],'　');k=[None]+[tuple(x[1]) for x in U]+[None]
    best={}
    for i,(s,j) in enumerate(U):
        c=M.get(tuple(j))
        if c: g=lambda m:(m[0]==k[i])+(m[1]==k[i+2]);m=max(c,key=g);best[s+1]=(m[2],g(m))
    if not fill:
        miss=[s+1 for s,_ in U if s+1 not in best];open(f'{D}/{n}.miss','w').write(' '.join(map(str,miss)));print('==',n,len(J[n]))
        for s,j in U:
            if s+1 in best: print(f"   {s+1}={'' if best[s+1][1] else '?'} {j[0] if not best[s+1][1] else ''} {' / '.join(best[s+1][0])}")
            else: print('\n'.join(f'{s+1+q}|{x.replace("　　　　","　")}' for q,x in enumerate(j)))
        continue
    miss=list(map(int,open(f'{D}/{n}.miss').read().split()));F=[];O={}
    for _,e in utt(open(f'{D}/{n}',encoding='utf8').read().rstrip('\n').split('\n'),' '):
        if e[0][0]=='@': q,t=e[0][1:].split(' ',1);O[int(q)]=[t]+e[1:]
        else: F.append(e)
    out=[];bad=[]
    for s,j in U:
        if s+1 in O: e=O.pop(s+1)
        elif s+1 in miss: e=F.pop(0) if F else ['(fill ran out)']
        else: e=best[s+1][0]
        if len(e)!=len(j): bad.append((s+1,j,e))
        out+=e
    if bad or F or O: print(n,'NOT WRITTEN; wrong line counts (the first is where it slips):',*bad[:3],'left over:',len(F),O,sep='\n  ');continue
    open(f'{R}/translations/{n}.txt','w',encoding='utf8').write('\n'.join(out)+'\n');print(n,len(out),'lines,',len(miss),'new utterances')
