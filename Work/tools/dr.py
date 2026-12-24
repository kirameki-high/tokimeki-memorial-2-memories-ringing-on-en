"""dr.py: draft tool. One utterance = a dumped line that does not start with a space, plus its continuation lines.
dr.py -p NAME...  print the Japanese still to do, one utterance a line, as `N speaker「line /line`, N = its first row in the overlay.
                  `(N reused)`: N utterances taken from this or another overlay because a neighbour matches too.
                  `N? japanese ~ english`: same Japanese, different neighbours; reused unless the draft gives N.
dr.py -w NAME...  read draft/NAME (`N english` per line), add labels, brackets, choice numbers and indents, wrap to the same number of lines, write translations/NAME.txt.
                  A `|` in the draft forces a line break. Everything is keyed by N, so nothing can slip."""
import sys,os,re,glob,collections,io,contextlib
H=os.path.dirname(os.path.abspath(__file__));R=os.path.join(H,'../..');sys.path.insert(0,H)
from makefont import glyphs
G=glyphs()
def width(t):
    n=t.count('主人公')*78;t=t.replace('主人公','').replace('%e','健'*6);return n+sum(G[c][0] if ord(c)<128 else 16 for c in t)
SP=dict(l.split('\t') for l in open(H+'/speakers.tsv',encoding='utf8').read().split('\n') if '\t' in l)
rows=collections.defaultdict(list)
for l in open(R+'/handoff/script_jp.tsv',encoding='utf8').read().split('\n')[1:]:
    if l: c=l.split('\t');rows[c[0][:-4]].append((c[2],c[7]))
LAB=re.compile('(主人公|[^（\u3000「]{1,9})\u3000*「')
def utt(n):
    o=[]
    for i,(k,x) in enumerate(rows[n]):
        if k!='line' or x[:1] not in ('\u3000','') or not o or o[-1][1]!='line': o.append((i+1,k,[x]))
        else: o[-1][2].append(x)
    return o
def norm(e): # english lines of one utterance -> plain
    return tuple(e)
def memory(skip):
    M=collections.defaultdict(list)
    for p in sorted(glob.glob(R+'/translations/*.txt')):
        n=os.path.basename(p)[:-4]
        if n==skip or n not in rows: continue
        e=open(p,encoding='utf8').read().rstrip('\n').split('\n')
        if len(e)!=len(rows[n]): continue
        U=utt(n);K=[None]+[tuple(u[2]) for u in U]+[None]
        for i,(s,k,j) in enumerate(U): M[tuple(j)].append((K[i],K[i+2],e[s-1:s-1+len(j)]))
    return M
def plan(n):
    U=utt(n);K=[None]+[tuple(u[2]) for u in U]+[None];M=memory(n);seen=collections.defaultdict(list);P=[]
    for i,(s,k,j) in enumerate(U):
        t=tuple(j);r=None
        if k=='choice_last' and i and U[i-1][1]!='line' and U[i-1][2]==j: r=('own',U[i-1][0])
        else:
            for a,b,s2 in seen[t]:
                if a==K[i] or b==K[i+2]: r=('own',s2);break
            if not r and M[t]:
                g=lambda m:(m[0]==K[i])+(m[1]==K[i+2]);m=max(M[t],key=g);r=('mem' if g(m) else 'loose',m[2])
        seen[t].append((K[i],K[i+2],s));P.append((s,k,j,r))
    return P
def wrap(text,n,ind):
    if '|' in text:
        L=[x.strip() for x in text.split('|')]
        if len(L)==n: return [L[0]]+[ind+x for x in L[1:]]
        text=' '.join(L)
    W=text.split(' ');N=len(W)
    if n==1: return [text] if width(text)<=448 else None
    if N<n: return [text]+[ind]*(n-1)
    INF=10**9;tot=width(text);avg=tot/n
    D=[[INF]*(N+1) for _ in range(n+1)];B=[[0]*(N+1) for _ in range(n+1)];D[0][0]=0
    for r in range(1,n+1):
        for e in range(r,N+1):
            for s in range(e-1,r-2,-1):
                if D[r-1][s]>=INF: continue
                w=width((ind if r>1 else '')+' '.join(W[s:e]))
                if w>448: break
                c=((w-avg)/40)**2
                if e<N:
                    q=W[e-1].rstrip('")')[-1:];c+=0 if q in '.!?' else 14 if q in ',;:' else 40
                    if W[e-1].lower() in('a','the','of','to','and','my','your','i','in','is','for','with','this','that'): c+=25
                if e==1 and W[0][-1:]==':': c+=1000 # never leave a speaker label alone on its line
                if D[r-1][s]+c<D[r][e]: D[r][e]=D[r-1][s]+c;B[r][e]=s
    if D[n][N]>=INF: return None
    o=[];e=N
    for r in range(n,0,-1): s=B[r][e];o.append(' '.join(W[s:e]));e=s
    o.reverse();return [o[0]]+[ind+x for x in o[1:]]
if __name__=='__main__':
    for n in sys.argv[2:]:
        P=plan(n)
        if sys.argv[1]=='-p':
            print('==',n,len(rows[n]));skip=0
            for s,k,j,r in P:
                t='/'.join(x.strip('\u3000 ') for x in j)
                if r and r[0] in('own','mem'): skip+=1;continue
                if skip: print(f'({skip} reused)');skip=0
                if not r: print(s,t.replace('主人公「','P「'))
                else: print(f"{s}? {t} ~ {' '.join(x.strip() for x in r[1])}")
            continue
        F={};err=[];keep=[]
        for l in open(f'{R}/Work/draft/{n}',encoding='utf8').read().split('\n'):
            m=re.match(r'(\d+) (.*)$',l)
            if m: F[int(m[1])]=m[2].strip()
            elif l.strip(): err.append('bad draft line: '+l)
        out={};O=[]
        for s,k,j,r in P:
            if s in F:
                t=F.pop(s).replace('PLAYER','主人公');m=LAB.match(j[0]) if k=='line' else None;ind='    '
                if k!='line': t=j[0][0]+t
                elif m:
                    if m[1] not in SP: err.append(f'{s}: speaker {m[1]} not in speakers.tsv');continue
                    t=SP[m[1]]+': '+t
                elif j[0][0]=='（':
                    ind=' ';t='('+t.strip('()') + (')' if ''.join(j).rstrip('\u3000 ')[-1:]=='）' else '')
                else: ind=''
                e=wrap(t,len(j),ind)
                if e is None: err.append(f'{s}: too long for {len(j)} lines ({width(t)} px): {t}');e=['']*len(j)
            elif r:
                e=out[r[1]] if r[0]=='own' else r[1]
                if r[0]=='loose': m=LAB.match(j[0]);x=' '.join(y.strip() for y in e).strip();x=x[len(SP[m[1]])+2:] if m and k=='line' else x[1:] if k!='line' else x;keep.append(f"{s} {x.strip('()').replace('主人公','PLAYER')}")
            else: err.append(f"{s}: missing: {'/'.join(j)}");e=['']*len(j)
            out[s]=e;O+=e
        for s in F: err.append(f'{s}: no utterance starts here: {F[s]}')
        open(f'{R}/translations/{n}.txt' if not err else f'{R}/Work/draft/{n}.bad','w',encoding='utf8').write('\n'.join(O)+'\n')
        if not err and keep: open(f'{R}/Work/draft/{n}','a',encoding='utf8').write('\n'+'\n'.join(keep)+'\n') # freeze loose matches, so a later rewrite cannot change them
        print(n,len(O),'OK' if not err else 'NOT WRITTEN');print(*err,sep='\n')
