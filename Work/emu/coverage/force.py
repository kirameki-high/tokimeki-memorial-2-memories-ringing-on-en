"""force.py DIR,DIR.. OUT [SCENE...]: for every block of lines not yet seen in its own scene, which conditional branches must go which way to get there.
Writes OUT/jobs.txt (scene, force file, first line's code address, number of unseen lines in reach) and the force files ("address new old", hex) and the lines wanted (.t) for FORCE= in psx.m.
A branch is forced only when one side can still reach the block and the other cannot, so waits and menus keep working."""
import struct,glob,collections,sys,os
W=os.path.dirname(os.path.abspath(__file__))+'/../..';B=0x800d4000
dirs=sys.argv[1].split(',');out=sys.argv[2];only=[x.upper() for x in sys.argv[3:]];os.makedirs(out,exist_ok=True)
norm=lambda t:(t[1:] if t and t[0] in '１２３４５６７８９' else t).rstrip()
name={os.path.basename(p)[:-4].upper():None for p in glob.glob(W+'/x1/BIN*/S*.BIN')}
name.update({s.upper():s for s in open(W+'/emu/scenes.txt').read().split()})
per=collections.defaultdict(set)
for d in dirs:
    for p in glob.glob(f'{W}/emu/{d}/*.txt'):
        per[os.path.basename(p).split('_')[0].upper()]|={norm(l.decode('cp932','replace')) for l in open(p,'rb').read().split(b'\n')}
rows=collections.defaultdict(list)
for l in open(W+'/../translations/script_en.tsv',encoding='utf8').read().split('\n')[1:]:
    if l: f,o,k,e,j=l.split('\t');rows[f[:-4]].append((int(o,16),k,norm(e)))
jobs=[];T=0
for nm in sorted(rows):
    if (only and nm not in only) or not name.get(nm): continue
    b=open(glob.glob(f'{W}/x1/BIN*/{nm}.BIN')[0],'rb').read();n=len(b)//4;w=struct.unpack('<%dI'%n,b[:n*4])
    succ={};pred=collections.defaultdict(set);cond={}
    for i in range(n):                      # nodes are words; a jump's delay slot belongs to the jump
        x=w[i];o=x>>26;s,t=x>>21&31,x>>16&31;im=((x&0xffff)^0x8000)-0x8000;q=[]
        if o in(2,3):
            q=[((x&0x3ffffff)*4+0x80000000-B)//4]
            if o==3: q.append(i+2)
        elif o in(1,4,5,6,7):
            q=[i+1+im] if o==4 and s==t else [i+1+im,i+2]
            if len(q)==2: cond[i]=q
        elif o==0 and x&63==8: q=[]
        else: q=[i+1]
        succ[i]=[z for z in q if 0<=z<n]
        for z in succ[i]: pred[z].add(i)
    # jump tables: jr through a table of code addresses -> edge from the jr to every table entry
    tab=[(x-B)//4 for x in w if B<=x<B+n*4 and x%4==0]
    jr=[i for i in range(n) if w[i]>>26==0 and w[i]&63==8 and (w[i]>>21&31)!=31]
    for i in jr:
        for z in tab: pred[z].add(i);succ[i].append(z)
    un=[r for r in rows[nm] if r[2] not in per[nm]];T+=len(un);left=[r[0]//4 for r in un];k=0;blocks=[]
    def quit(i):                            # 'leave the scene' tests after every line: 8008f2d5 (gp-3371) and a line call that returned 2
        q=w[max(0,i-3):i];return any(y&0xffff==0xf2d5 and y>>26 in(32,36) for y in q) or (any(y==0x8fc20010 for y in q) and any(y==0x24030002 for y in q))
    def back(r):
        R={r};todo=[r]
        while todo:
            for p in pred[todo.pop()]:
                if p not in R: R.add(p);todo.append(p)
        return R
    while left:
        r=left[0];R=back(r);F=[]
        for i,(a,c) in cond.items():
            if i in R and not quit(i) and (a in R)!=(c in R): F.append((i,(0x10000000|w[i]&0xffff) if a in R else 0,w[i]))
        # what can follow r in a straight line counts as covered by this run
        D={r};todo=[r]
        while todo:
            i=todo.pop()
            for z in succ[i]:
                if z not in D and i not in jr: D.add(z);todo.append(z)
        got=[x for x in left if x in D and x-r<4000//4*2];left=[x for x in left if x not in got];k+=1
        blocks.append((r,got,F))
    # join blocks one play can show: no branch held both ways, and each block still reachable from the one before
    def fwd(r,H):
        D={r};todo=[r]
        while todo:
            i=todo.pop()
            for z in ([cond[i][0] if H[i] else cond[i][1]] if i in H else succ[i]):
                if z not in D and 0<=z<n: D.add(z);todo.append(z)
        return D
    G=[]
    for r,got,F in sorted(blocks,key=lambda q:q[0]):
        for g in G:
            H=dict(g['h']);ok=all(H.setdefault(i,v)==v for i,v,_ in F)
            if ok and r in fwd(g['r'][-1],H) and all(y in fwd(x,H) for x,y in zip(g['r'],g['r'][1:])): g['h']=H;g['r'].append(r);g['got']+=got;break
        else: G.append({'h':{i:v for i,v,_ in F},'r':[r],'got':list(got)})
    for k,g in enumerate(G,1):
        fn=f'{out}/{nm}_{k:03}.';open(fn+'f','w').write(''.join('%x %x %x\n'%(B+i*4,v,w[i]) for i,v in sorted(g['h'].items())))
        open(fn+'t','wb').write(b''.join(q.encode('cp932')+b'\n' for q in dict.fromkeys(e for o,_,e in un if o//4 in g['got'])))
        jobs.append((name[nm],f'{k:03}',len(g['got']),len(g['h']),len(g['r'])))
open(out+'/jobs.txt','w').write(''.join('%s %s %d %d %d\n'%j for j in jobs));print(len(jobs),'jobs for',T,'unseen lines')
