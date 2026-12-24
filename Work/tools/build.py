"""build.py ORIGINAL COPY (one disc; or no arguments: only check that every translated overlay fits).
Puts translations/script_en.tsv and the narrow font on copies of both discs. New strings go into the freed Japanese slots first, then after the overlay's end."""
import sys,os,struct,collections
H=os.path.dirname(os.path.abspath(__file__));R=os.path.join(H,'../..');sys.path.insert(0,H)
from iso import Disc,dirsecs
from xasector import fix
import textpatch,menutext,nameentry,pictures
BASE=0x800d4000
FN={'line':0x80042bd0,'choice':0x80044bdc}
def load():
    jp={(r[0],r[1]):r for r in (l.rstrip('\n').split('\t') for l in open(R+'/handoff/script_jp.tsv',encoding='utf8'))}
    T=collections.defaultdict(list)
    for l in open(R+'/translations/script_en.tsv',encoding='utf8').read().split('\n')[1:]:
        if l: f,o,k,e,j=l.split('\t');T[f].append((int(o,16),k,e,int(jp[f,o][3],16)))
    return T
def pairs(w):
    """every lui/addiu address in the overlay -> {offset of addiu: (offset of lui, address)}"""
    hi={};out={}
    for i,x in enumerate(w):
        o=x>>26;s,t=x>>21&31,x>>16&31
        if o==15: hi[t]=(i*4,(x&0xffff)<<16)
        elif o==9 and s in hi: out[i*4]=(hi[s][0],hi[s][1]+((x&0xffff)^0x8000)-0x8000)
    return out
def titles():
    return dict(l.split('\t') for l in open(R+'/Work/menus/titles_en.tsv',encoding='utf8').read().split('\n') if l)
def title(name,b):
    """album title at offset 4 of the scene file: stays in its slot"""
    t=titles().get(name[:-4])
    if not t: return b
    e=b.index(b'\0',4);end=(e//4+1)*4;d=t.encode();assert len(d)<end-4 and len(d)<28 and not any(b[e:end]),(name,t,end-5)
    return b[:4]+d.ljust(end-4,b'\0')+b[end:]
def overlay(b,L):
    """strings sit on 4-byte boundaries as in the original; if that does not fit the file's sectors they are packed end to end
    (safe: the only reader is the BIOS strcpy, A0:19h, which copies byte by byte; checked in scph5500)"""
    r=pack(b,L,4);return r if len(r[0])<=-(-len(b)//2048)*2048 else pack(b,L,1)
def pack(b,L,al):
    src=bytes(b);b=bytearray(b)+bytes(-len(b)%4);n=len(b)//4;w=struct.unpack('<%dI'%n,b)
    P=pairs(w);uses=collections.Counter(a-BASE for _,a in P.values());sites=[];mine=collections.Counter()
    for off,k,e,so in L:
        assert w[off//4]==3<<26|(FN[k]>>2&0x3ffffff),hex(off)
        lo=next(o for o in [off+4]+list(range(off-4,off-28,-4)) if o in P and w[o//4]>>16==0x2484 and P[o][1]-BASE==so)
        sites.append((P[lo][0],lo,e));mine[so]+=1
    own=collections.defaultdict(set)                      # one lui/addiu pair may serve both choice calls, with one text
    for h,l,e in sites: own[h].add((l,e))
    assert all(len(v)==1 for v in own.values()),'shared lui'
    sites=sorted(set(sites));mine=collections.Counter(P[l][1]-BASE for h,l,e in sites)
    free=[]
    for so,c in mine.items():
        if uses[so]==c:                                   # nothing else uses this string
            e=src.index(b'\0',so);free.append([so,(e//4+1)*4-so]);b[so:e]=bytes(e-so)
    free.sort();m=[]                                      # join neighbouring slots
    for s,l in free:
        if m and m[-1][0]+m[-1][1]==s: m[-1][1]+=l
        else: m.append([s,l])
    place={};tail=bytearray()
    for e in sorted({s[2] for s in sites},key=lambda e:(-len(e),e)):
        d=e.encode('cp932')+b'\0';d+=bytes(-len(d)%al)
        g=min((x for x in m if x[1]>=len(d)),key=lambda x:x[1],default=None)
        if g: b[g[0]:g[0]+len(d)]=d;place[e]=g[0];g[0]+=len(d);g[1]-=len(d)
        else: place[e]=len(b)+len(tail);tail+=d
    tail+=bytes(-len(tail)%4)
    for h,l,e in sites:
        a=BASE+place[e];struct.pack_into('<I',b,h,0x3c040000|(a+0x8000)>>16);struct.pack_into('<I',b,l,0x24840000|a&0xffff)
    out=bytes(b+tail) if tail else bytes(b[:len(src)])
    # read every line back out of the finished code
    q=pairs(struct.unpack('<%dI'%(len(out)//4),out[:len(out)//4*4]))
    for h,l,e in sites: a=q[l][1]-BASE;assert out[a:out.index(b'\0',a)]==e.encode('cp932')
    return out,sum(x[1] for x in m),len(tail)
def put(d,f,lba,data,log):
    for i in range(0,len(data),2048):
        s=lba+i//2048;raw=bytearray(d.raw(s));c=data[i:i+2048].ljust(2048,b'\0')
        if raw[24:2072]!=c: raw[24:2072]=c;f.seek(s*2352);f.write(fix(raw));log.append(s)
def main(src,dst,T):
    assert not os.path.samefile(src,dst)
    d=Disc(src);fs={p:(l,s) for p,l,s,_ in d.walk()};log=[];new={};DS=dirsecs(d)
    exe='MAIN.EXE'
    with open(dst,'r+b') as f:
        l,s=fs[exe];m,ok=menutext.patch(*textpatch.patch(d.read(l,s)));assert ok;put(d,f,l,nameentry.patch(m),log);dirs={}
        for name,L in T.items():
            p=next(p for p in fs if p.endswith('/'+name));l,s=fs[p];new[p]=overlay(title(name,d.read(l,s)),L)[0]
            assert len(new[p])<=-(-s//2048)*2048,name;put(d,f,l,new[p],log)
            if len(new[p])!=s:
                k=struct.pack('<I',l)+struct.pack('>I',l);old=k+struct.pack('<I',s)+struct.pack('>I',s)
                x=next(x for x in DS if old in (dirs.get(x) or d.sec(x)))
                dirs[x]=(dirs.get(x) or d.sec(x)).replace(old,k+struct.pack('<I',len(new[p]))+struct.pack('>I',len(new[p])))
        l,s=fs['DATA.ARC'];n=struct.unpack('<I',d.read(l,4))[0];t=d.read(l,4+n*24)
        A={t[4+i*24:20+i*24].split(b'\0')[0].decode('ascii','replace'):struct.unpack('<II',t[20+i*24:28+i*24]) for i in range(n)}
        for k,v in pictures.arc(lambda k:d.read(l+A[k][1]//2048,A[k][0])).items():
            assert len(v)==A[k][0] and A[k][1]%2048==0;o=l+A[k][1]//2048;put(d,f,o,v+d.read(o,-(-len(v)//2048)*2048)[len(v):],log)
        for k,v in pictures.files(lambda p:d.read(*fs[p])).items(): assert len(v)==fs[k][1];put(d,f,fs[k][0],v,log);new[k]=v
        for x,c in dirs.items(): put(d,f,x,c,log)
        for name in ('OPEN.STR','A_PART.STR','B_PART.STR'):     # movies with English titles (mov/out, made by movies.sh): only picture sectors that changed
            p=R+'/Work/mov/out/'+name
            if os.environ.get('NOMOVIES') or not os.path.exists(p): continue
            l,s=fs['MOV/'+name];r=open(p,'rb').read();assert len(r)==s//2048*2352
            for i in range(s//2048):
                c=r[i*2352+24:i*2352+2072];o=d.raw(l+i)
                if c!=o[24:2072]: assert not o[18]&0x20;put(d,f,l+i,c,log)
    a,b=open(src,'rb'),open(dst,'rb');bad=[];n=0
    while x:=a.read(2352*4096):
        y=b.read(2352*4096)
        if x!=y: bad+=[n+i for i in range(len(x)//2352) if x[i*2352:i*2352+2352]!=y[i*2352:i*2352+2352]]
        n+=4096
    e=Disc(dst);assert bad==sorted(log) and all(fix(e.raw(s))==e.raw(s) for s in log)
    g={p:(l,s) for p,l,s,_ in e.walk()};assert all(e.read(*g[p])==c for p,c in new.items())
    print(os.path.basename(dst),'ok,',len(log),'sectors changed')
if __name__=='__main__':
    T=load()
    if len(sys.argv)==3: main(sys.argv[1],sys.argv[2],T);sys.exit()
    for name,L in T.items():
        p=next(os.path.join(r,name) for r,_,F in os.walk(R+'/Work/x1') if name in F);b=title(name,open(p,'rb').read())
        o,fr,t=overlay(b,L);room=-(-len(b)//2048)*2048
        print(name,len(b),'->',len(o),'of',room,'| still free inside',fr,'| added at end',t,'' if len(o)<=room else 'TOO BIG')
