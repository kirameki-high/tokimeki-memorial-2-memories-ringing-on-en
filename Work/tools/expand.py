"""expand.py DRAFT_DIR NAME...: write translations/NAME.txt from a draft. '@OTHER a b n' copies lines a to b of OTHER.txt to line n on, only if the Japanese is identical."""
import sys,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
rows=[l.rstrip('\n').split('\t') for l in open(R+'/handoff/script_jp.tsv',encoding='utf8')]
jp=lambda f:[r[7] for r in rows if r[0]==f+'.BIN']
for f in sys.argv[2:]:
    o=[];J=jp(f)
    for l in open(sys.argv[1]+'/'+f,encoding='utf8').read().rstrip('\n').split('\n'):
        if l[:1]!='@': o.append(l);continue
        g,a,b,n=l[1:].split();a,b,n=int(a),int(b),int(n)
        assert len(o)==n-1,(f,l,'at line',len(o)+1)
        for i,(x,y) in enumerate(zip(jp(g)[a-1:b],J[n-1:n+b-a])): assert x==y,(f,n+i,x,y)
        o+=(o if g==f else open(R+'/translations/'+g+'.txt',encoding='utf8').read().split('\n'))[a-1:b]
    open(R+'/translations/'+f+'.txt','w',encoding='utf8').write('\n'.join(o)+'\n')
