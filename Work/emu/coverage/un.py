"""un.py DIR[,DIR...] [SCENE...]: for each scene the share of lines seen in any of the runs; with v first, also the unseen lines (row number, English).
Totals at the end. Lines that also appear in another place count as seen there too."""
import sys,os,glob
W=os.path.dirname(os.path.abspath(__file__))+'/../..';a=sys.argv[1:];v=a[0]=='v';a=a[v:];dirs=a[0].split(',');sc=a[1:] or open(W+'/emu/scenes.txt').read().split()
T=N=0
for s in sc:
    S=set()
    for d in dirs:
        for p in glob.glob(f'{W}/emu/{d}/{s}_*.txt'):
            S|={l.decode('cp932','replace').rstrip() for l in open(p,'rb').read().split(b'\n')}
    E=[l.rstrip() for l in open(f'{W}/../translations/{s.upper()}.txt',encoding='utf8').read().split('\n') if l.strip()]
    E=[e[1:] if e[0] in '１２３４５６７８９' else e for e in E];S|={x[1:] for x in S if x and x[0] in '１２３４５６７８９'}
    k=sum(e in S for e in E);T+=k;N+=len(E);print(f'{s:10} {k:5}/{len(E):5} {100*k//len(E):3}%')
    if v:
        for i,e in enumerate(E,1):
            if e not in S: print('   ',i,e)
print('all',T,'of',N,f'{100*T/N:.1f}%')
