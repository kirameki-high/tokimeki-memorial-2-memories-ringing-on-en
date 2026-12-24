import struct,sys
class Disc:
    def __init__(s,p):
        s.f=open(p,'rb');s.f.seek(0,2);s.n=s.f.tell()//2352
    def raw(s,l): s.f.seek(l*2352);return s.f.read(2352)
    def sec(s,l): return s.raw(l)[24:24+2048]
    def read(s,l,n): return b''.join(s.sec(l+i) for i in range((n+2047)//2048))[:n]
    def walk(s,l=None,n=None,p=''):
        if l is None:
            r=s.sec(16)[156:190];l,n=struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]
        d=s.read(l,n);i=0
        while i<len(d):
            k=d[i]
            if k==0: i=(i//2048+1)*2048;continue
            r=d[i:i+k];i+=k
            nm=r[33:33+r[32]]
            if nm in(b'\0',b'\1'):continue
            a,b=struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]
            nm=nm.decode('ascii','replace').split(';')[0]
            xa=r[33+r[32]+(1-r[32]%2):]
            if r[25]&2: yield from s.walk(a,b,p+nm+'/')
            else: yield p+nm,a,b,xa[4:6].hex()
def dirsecs(d,l=None,n=None):
    """every sector that holds directory entries"""
    if l is None: r=d.sec(16)[156:190];l,n=struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]
    o=list(range(l,l+(n+2047)//2048));b=d.read(l,n);i=0
    while i<len(b):
        k=b[i]
        if k==0:i=(i//2048+1)*2048;continue
        r=b[i:i+k];i+=k
        if r[25]&2 and r[33:33+r[32]] not in(b'\0',b'\1'): o+=dirsecs(d,struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0])
    return o
if __name__=='__main__':
    d=Disc(sys.argv[1]);print(d.n,'sectors');v=d.sec(16);print(v[8:72],v[813:830])
    for x in d.walk(): print(*x)
