"""relabel.py: one-off repair. In finished scenes, freeze loose matches into the draft, and re-wrap utterances whose first line is only a speaker label."""
import re,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dr
for n in sys.argv[1:]:
    p=f'{dr.R}/translations/{n}.txt';E=open(p,encoding='utf8').read().rstrip('\n').split('\n');P=dr.plan(n);assert len(E)==len(dr.rows[n])
    F={int(m[1]) for m in re.finditer(r'(?m)^(\d+) ',open(f'{dr.R}/Work/draft/{n}',encoding='utf8').read())};keep=[];c=0
    for s,k,j,r in P:
        e=E[s-1:s-1+len(j)];m=dr.LAB.match(j[0]) if k=='line' else None
        if r and r[0]=='loose' and s not in F:
            x=' '.join(y.strip() for y in e).strip();x=x[len(dr.SP[m[1]])+2:] if m else x[1:] if k!='line' else x;keep.append(f"{s} {x.strip('()').replace('主人公','PLAYER')}")
        if m and e[0].strip()==dr.SP[m[1]]+':' and any(y.strip() for y in e[1:]):
            w=dr.wrap(' '.join(y.strip() for y in e if y.strip()),len(j),'    ');assert w;E[s-1:s-1+len(j)]=w;c+=1
    open(p,'w',encoding='utf8').write('\n'.join(E)+'\n')
    if keep: open(f'{dr.R}/Work/draft/{n}','a',encoding='utf8').write('\n'+'\n'.join(keep)+'\n')
    print(n,'rewrapped',c,'frozen',len(keep))
