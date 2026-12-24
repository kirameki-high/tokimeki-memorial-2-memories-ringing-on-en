"""build_test2.py ORIG_D1 ORIG_D2 OUT_D1 OUT_D2: narrow font in the program on both discs, plus the first scene's opening lines in English
stored at the end of SMY816.BIN. OUT files are existing copies of the originals; only changed sectors are rewritten."""
import sys,os,struct
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'../../handoff/tools')]
from iso import Disc
from xasector import fix
import textpatch
from makefont import glyphs
BASE=0x80098000
LINES={0xaa0:'Monday, August 16, 1999',0xb80:'主役: Oh, the phone.',0xbb0:'    ...I wonder who it could be?',0xc58:'主役: Hello, this is 主役.',
0xcec:"???: Oh, you're home! I'm so, so glad!!",0xd68:'主役: That voice... Kotobuki-san!?',0xdfc:"Miyuki: Yep, it's me, Miyuki!",
0xe2c:'    Listen, listen, I know this is sudden, but...',0xea8:'主役: Y-yeah.',0xed8:'    ...So, what is it all of a sudden?',
0xf6c:'Miyuki: Well, you see...',0xf9c:'    I was thinking what lovely weather it is today,',0xfcc:'    and just sort of spacing out, and then...',
0x1048:'主役: You were spacing out, and then?',0x10dc:'Miyuki: I suddenly really wanted to go to the arcade!',
0x1158:'主役: Th-the arcade!?',0x11d4:'(H-how did we get from there to here?)'}
G=glyphs()
def width(t): t=t.replace('主役','健健健');return sum(G[c][0] if ord(c)<128 else 16 for c in t)
def overlay(b):
    b=bytearray(b);b+=bytes(-len(b)%4);tail=bytearray();start=len(b)
    for off,t in LINES.items():
        assert width(t)<=448,(t,width(t))
        a=BASE+start+len(tail);s=t.encode('cp932')+b'\0';tail+=s+bytes(-len(s)%4)
        w=lambda o:struct.unpack_from('<I',b,o)[0]
        assert w(off)==3<<26|(0x8001c5dc>>2&0x3ffffff),hex(off)
        lo=next(o for o in(off+4,off-4,off-8) if w(o)>>16==0x2484);hi=next(o for o in range(lo-4,lo-24,-4) if w(o)>>16==0x3c04)
        struct.pack_into('<I',b,hi,0x3c040000|(a+0x8000)>>16);struct.pack_into('<I',b,lo,0x24840000|a&0xffff)
    return bytes(b+tail)
def put(d,f,lba,data,log):
    for i in range(0,len(data),2048):
        s=lba+i//2048;raw=bytearray(d.raw(s));c=data[i:i+2048].ljust(2048,b'\0')
        if raw[24:2072]!=c: raw[24:2072]=c;f.seek(s*2352);f.write(fix(raw));log.append(s)
def main(src,dst):
    assert not os.path.samefile(src,dst)
    d=Disc(src);fs={p:(l,s) for p,l,s,_ in d.walk()};log=[]
    exe=next(p for p in fs if p.startswith('SLPM'))
    with open(dst,'r+b') as f:
        l,s=fs[exe];put(d,f,l,textpatch.patch(d.read(l,s))[0],log)
        l,s=fs['BIN/SMY816.BIN'];new=overlay(d.read(l,s));room=(s+2047)//2048*2048
        print('overlay',s,'->',len(new),'room',room);assert len(new)<=room
        put(d,f,l,new,log)
        key=struct.pack('<I',l)+struct.pack('>I',l)+struct.pack('<I',s)+struct.pack('>I',s)   # directory entry: new size
        hit=[x for x in range(16,12000) if key in d.sec(x)];assert len(hit)==1,hit
        put(d,f,hit[0],d.sec(hit[0]).replace(key,key[:8]+struct.pack('<I',len(new))+struct.pack('>I',len(new))),log)
    a,b=open(src,'rb'),open(dst,'rb');bad=[];n=0          # nothing else may differ
    while x:=a.read(2352*4096):
        y=b.read(2352*4096)
        if x!=y: bad+=[n+i for i in range(len(x)//2352) if x[i*2352:i*2352+2352]!=y[i*2352:i*2352+2352]]
        n+=4096
    assert bad==sorted(log),(bad,log);e=Disc(dst)
    assert all(fix(e.raw(s))==e.raw(s) for s in log)
    fs=dict((p,(l,s)) for p,l,s,_ in e.walk());assert e.read(*fs['BIN/SMY816.BIN'])==new
    print(os.path.basename(dst),'ok, changed sectors:',bad)
if __name__=='__main__': main(sys.argv[1],sys.argv[3]);main(sys.argv[2],sys.argv[4])
