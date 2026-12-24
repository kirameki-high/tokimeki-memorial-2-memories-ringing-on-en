"""applyfixes.py [-w]: put the read-through's fixes (Work/read/fixes.tsv) into translations/, in every
scene where the same Japanese has the same English. Without -w it only shows what would change."""
import sys,re
W='-w' in sys.argv
R=[l.rstrip('\n').split('\t') for l in open('Work/read/ja.tsv',encoding='utf8')]
K={(r[0],int(r[1])):r for r in R};T={};n=0;bad=0
def load(s):
    if s not in T:T[s]=open(f'translations/{s}.txt',encoding='utf8').read().split('\n')
    return T[s]
for l in open('Work/read/fixes.tsv',encoding='utf8'):
    if not l.strip():continue
    s,row,new=l.rstrip('\n').split('\t');src=K[s,int(row)]
    lab=re.match(r'[^\s(:"][^:(]{0,20}: ',src[2]);lab=lab[0] if lab else ''
    old=src[2].split(' / ');nw=(lab+new).split(' / ')
    if len(old)!=len(nw):print('LINES',s,row,len(old),len(nw));bad+=1;continue
    for r in R:
        if r[2]!=src[2] or r[3]!=src[3]:continue
        L=load(r[0]);a=int(r[1])-1
        cur=L[a:a+len(old)]
        if [c.strip() for c in cur]!=[o.strip() for o in old]:print('MISMATCH',r[0],r[1],cur,old);bad+=1;continue
        for i,x in enumerate(nw):
            ind=re.match(r' *',cur[i])[0];L[a+i]=ind+x.strip()
        n+=1;print(r[0],r[1],'|',src[2],'->',' / '.join(nw))
print('changed',n,'problems',bad)
if W and not bad:
    for s,L in T.items():open(f'translations/{s}.txt','w',encoding='utf8').write('\n'.join(L))
