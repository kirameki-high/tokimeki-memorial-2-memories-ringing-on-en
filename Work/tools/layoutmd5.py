"""layoutmd5.py GAME.m3u: the disc-layout id Mednafen puts in memory card file names (NAME.ID.0.mcr)."""
import sys,os,re,hashlib,struct
def toc(cue):
    d=os.path.dirname(cue);pos=0;T=[];f=None
    for l in open(cue):
        l=l.strip()
        if l.startswith('FILE'):
            if f:pos+=f
            f=os.path.getsize(os.path.join(d,l.split('"')[1]))//2352
        elif l.startswith('TRACK'):aud='AUDIO' in l
        elif l.startswith('INDEX 01'):
            m,s,r=map(int,l.split()[2].split(':'));T.append((pos+(m*60+s)*75+r,0 if aud else 4))
    return T,pos+f
def ident(m3u):
    h=hashlib.md5()
    for c in open(m3u).read().split('\n'):
        if c.strip():
            T,end=toc(os.path.join(os.path.dirname(m3u),c.strip()));u=lambda v:h.update(struct.pack('<I',v))
            u(1);u(len(T));u(end)
            for a,k in T:u(a);u(k)
    return h.hexdigest()
if __name__=='__main__':print(ident(sys.argv[1]))
