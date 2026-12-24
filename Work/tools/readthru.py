"""readthru.py: writes Work/read/ (not in the repo): the English script for reading, each utterance once.
all.txt: `SCENE` headers, then `row text` with / for line breaks; repeats of an utterance already printed are left out (... marks the gap).
ja.tsv: scene, row, English, Japanese of every utterance, for looking lines up."""
import os,re,collections
H=os.path.dirname(os.path.abspath(__file__));W=H+'/..';rows=collections.OrderedDict()
for l in open(W+'/../translations/script_en.tsv',encoding='utf8').read().split('\n')[1:]:
    if l: c=l.split('\t');rows.setdefault(c[0][:-4],[]).append(c[2:5])
seen=set();o=open(W+'/read/all.txt','w',encoding='utf8');ja=open(W+'/read/ja.tsv','w',encoding='utf8');n=0
order=sorted(rows,key=lambda s:(s in('SAK','SHM','SKR','SME','SMI','SMY','STEST'),not s.startswith(('SMY816','SSTART')),s))
for s in order:
    U=[]
    for i,(k,e,j) in enumerate(rows[s],1):
        if k!='line' or j[:1] not in('\u3000','') or not U or U[-1][1]!='line': U.append([i,k,[e],[j]])
        else: U[-1][2].append(e);U[-1][3].append(j)
    o.write('## '+s+'\n');gap=False
    for i,k,e,j in U:
        t=' / '.join(x.strip() for x in e);ja.write(f"{s}\t{i}\t{t}\t{' / '.join(x.strip() for x in j)}\n")
        if t in seen:
            if not gap: o.write('...\n')
            gap=True;continue
        seen.add(t);gap=False;o.write(f'{i} {t}\n');n+=1
print(n,'utterances')
