"""fix.py NAME < 'N english' lines: replace those utterances in draft/NAME, then rewrite the scene."""
import sys,re,os,subprocess
n=sys.argv[1];p='draft/'+n;L=open(p,encoding='utf8').read().split('\n');F={}
for l in sys.stdin.read().split('\n'):
    if m:=re.match(r'(\d+) ',l):F[m[1]]=l
o=[];
for l in L:
    k=l.split(' ')[0];o.append(F.pop(k,l) if l else l)
o=[x for x in o if x]+list(F.values());open(p,'w',encoding='utf8').write('\n'.join(o)+'\n')
os.system(f'python3 tools/dr.py -w {n}')
