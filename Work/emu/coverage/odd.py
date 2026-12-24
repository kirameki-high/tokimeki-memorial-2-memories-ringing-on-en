"""odd.py DIR...: logged on-screen text that is not in the script, menus or known box text (a garbled line would show up here)"""
import sys,glob,re,os,collections
W=os.path.dirname(os.path.abspath(__file__))+'/../..';E=set()
n=lambda t:re.sub('^[１-９]','',t).rstrip()
for l in open(W+'/../translations/script_en.tsv',encoding='utf8').read().split('\n')[1:]:
    if l: E.add(n(l.split('\t')[3]))
for f in glob.glob(W+'/menus/*.tsv'):
    for l in open(f,encoding='utf8'): E.add(n(l.rstrip('\n').split('\t')[-1]))
C=collections.defaultdict(set)
for d in sys.argv[1:]:
    for p in glob.glob(f'{W}/emu/{d}/*.txt'):
        for l in open(p,'rb').read().split(b'\n'):
            t=n(l.decode('cp932','replace'))
            if t and t not in E and t[0]!='[': C[t].add(os.path.basename(p))
print(len(C),'texts not in the script')
for t,s in C.items(): print(sorted(s)[0],len(s),repr(t))
