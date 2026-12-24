"""seen.py OUTDIR SCENE...: share of each scene's English rows that came up in the explore logs, plus rows on screen that match nothing (garble)."""
import sys,os,glob,collections
W=os.path.dirname(os.path.abspath(__file__))+'/..';d=W+'/emu/'+sys.argv[1]
for s in sys.argv[2:]:
    S=set()
    for p in glob.glob(f'{d}/{s}_*.txt'):
        for l in open(p,'rb').read().split(b'\n'):
            S.add(l.decode('cp932','replace').rstrip())
    E=[l.rstrip() for l in open(f'{W}/../translations/{s.upper()}.txt',encoding='utf8').read().split('\n') if l.strip()]
    ok=sum(e in S for e in E);A=set(E);odd=[x for x in S if x and x[0]!='[' and x not in A]
    print(s,f'{ok}/{len(E)}',f'{100*ok//len(E)}%','| not in this scene:',len(odd),odd[:4])
