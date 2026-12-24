"""checktr.py: line every translations/<OVERLAY>.txt up with script_jp.tsv, check it, and write translations/script_en.tsv."""
import os,re,sys,glob
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from makefont import glyphs
R=os.path.join(H,'../..');G=glyphs();NAME=78 # px kept free for the player's name: six wide letters, such as Newman (66) or McCown (68)
def width(t):
    n=t.count('主人公')*NAME;t=t.replace('主人公','').replace('%e','健'*6);return n+sum(G[c][0] if ord(c)<128 else 16 for c in t)
rows=[l.rstrip('\n').split('\t') for l in open(R+'/handoff/script_jp.tsv',encoding='utf8')][1:]
bad=0;out=[]
for p in sorted(glob.glob(R+'/translations/*.txt')):
    f=os.path.basename(p)[:-4]+'.BIN';J=[r for r in rows if r[0]==f];E=open(p,encoding='utf8').read().rstrip('\n').split('\n')
    if len(J)!=len(E): 
        print(f,'LINE COUNT',len(E),'should be',len(J));bad+=1
        import difflib
        kj=['c' if j[2]!='line' else 's' if re.match('(主人公|[^（\u3000「]{1,9})\u3000*「',j[7]) else 't' if j[7][:1]=='（' else '-' for j in J]
        ke=['c' if e[:1] in '１２３４５６７８９ａｂｃｄｅⅠⅡⅢⅣ' else 's' if re.match(r'(主人公|\?\?\?|[A-Z][\w .&\x27-]*): ',e) else 't' if e[:1]=='(' else '-' for e in E]
        for t,a,b,c,d in difflib.SequenceMatcher(None,kj,ke,False).get_opcodes():
            if t!='equal': print('  ',t,[j[7] for j in J[a:b]],E[max(0,c-1):d+1])
        continue
    for j,e in zip(J,E):
        m=[]
        if width(e)>448:m.append('too wide %d'%width(e))
        if re.search('[^\x20-\x7a１-９ａ-ｚⅠ-Ⅹ●△◎×□○※主人公]',e):m.append('odd character')
        if re.search('%(?!e)',e):m.append('bare %')
        if (j[2]!='line')!=(e[:1] in '１２３４５６７８９ａｂｃｄｅⅠⅡⅢⅣ' and e!=''):m.append('choice/line mix')
        if j[2]!='line' and e[:1]!=j[7][:1]:m.append('choice number')
        if j[7].count('%e')!=e.count('%e'):m.append('nickname')
        sp=re.match('(主人公|[^（\u3000「]{1,9})\u3000*「',j[7])
        if j[2]=='line' and bool(sp)!=bool(re.match(r'(主人公|\?\?\?|[A-Z][\w .&\x27-]*): ',e)):m.append('speaker label')
        if j[7].startswith('（')!=e.startswith('('):m.append('thought bracket')
        if m: bad+=1;print(f,j[1],m,'|',j[7],'|',e)
        out.append([f,j[1],j[2],e,j[7]])
    print(f,len(E),'lines, widest',max(map(width,E)))
open(R+'/translations/script_en.tsv','w',encoding='utf8').write('file\tcode_off\tkind\tenglish\tjapanese\n'+''.join('\t'.join(o)+'\n' for o in out))
print('problems:',bad,'| translated',len(out),'of',len(rows));sys.exit(bad>0)
