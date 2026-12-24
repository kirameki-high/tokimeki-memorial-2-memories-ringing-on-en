"""tmlr.py: render TML layers. TML0,size,npages,nlayers,?,..; page offsets at 32; layer = nameoff,count,dataoff; sprite = page,flag,u,v,w,h,x16,y16,?16 until ffff"""
import sys,struct,os
sys.path.insert(0,'handoff/tools')
from PIL import Image
def parse(b):
    assert b[:4]==b'TML0'
    np,nl,first,lt=struct.unpack_from('<4I',b,8)
    pg=struct.unpack_from('<%dI'%np,b,32);ls=struct.unpack_from('<%dI'%nl,b,lt)
    pal=None;P=[]
    for o in pg:
        m,f=struct.unpack_from('<II',b,o);p=o+8
        assert m==16 and f&7==1,(m,f)
        if f&8:
            L=struct.unpack_from('<I',b,p)[0];pal=struct.unpack_from('<256H',b,p+12);p+=L
        L,x,y,w,h=struct.unpack_from('<IHHHH',b,p)
        P.append((p+12,w*2,h))
    out=[]
    for o in ls:
        n,c,d=struct.unpack_from('<3I',b,o);nm=b[n:b.index(b'\0',n)].decode();S=[]
        while b[d:d+2]!=b'\xff\xff':
            S.append(struct.unpack_from('<6BhhH',b,d)+(d,));d+=12
        out.append((nm,c,S))
    return pal,P,out
def col(v):return ((v&31)*8,(v>>5&31)*8,(v>>10&31)*8,0 if v==0 else 255)
def render(b,layers=None,size=(512,240)):
    pal,P,L=parse(b);im=Image.new('RGBA',size,(255,0,255,255));px=im.load()
    for nm,c,S in L:
        if layers and nm not in layers: continue
        for fl,pg,u,v,w,h,x,y,z,_ in S:
            o,W,H=P[pg]
            for j in range(h):
                for i in range(w):
                    q=col(pal[b[o+(v+j)*W+u+i]])
                    if q[3] and 0<=x+i<size[0] and 0<=y+j<size[1]:px[x+i,y+j]=q
    return im
if __name__=='__main__':
    for f in sys.argv[2:]:
        b=open(f,'rb').read();pal,P,L=parse(b)
        print(f,len(P),[(n,c,len(S)) for n,c,S in L])
        ims=[render(b,[n]) for n,_,_ in L]
        W=Image.new('RGB',(1030,244*((len(ims)+1)//2)),(90,0,90))
        for i,m in enumerate(ims):W.paste(m,((i%2)*516,(i//2)*244))
        W.save(sys.argv[1]+os.path.basename(f)[:-4]+'.png')
