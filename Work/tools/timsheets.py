"""timsheets.py: contact sheets of every TIM and TML in DATA.ARC and the disc's own picture files -> pics/"""
import sys,struct,re;sys.path.insert(0,__file__.rsplit('/',1)[0])
import arcx,cfg
from PIL import Image,ImageDraw
def tims(b):
    """every TIM in a block of bytes, as RGB pictures"""
    p=0;o=[];c5=lambda v:((v&31)*8,(v>>5&31)*8,(v>>10&31)*8)
    while (p:=b.find(b'\x10\0\0\0',p))>=0:
        try:
            f=struct.unpack_from('<I',b,p+4)[0]
            if f&~15 or f&7>2: p+=4;continue
            q=p+8;pal=None
            if f&8:
                L,x,y,w,h=struct.unpack_from('<IHHHH',b,q)
                if L!=12+w*h*2:p+=4;continue
                pal=[k for v in struct.unpack_from('<%dH'%min(256,w*h),b,q+12) for k in c5(v)];q+=L
            L,x,y,w,h=struct.unpack_from('<IHHHH',b,q)
            if L!=12+w*h*2 or not w or not h or q+L>len(b): p+=4;continue
            r=b[q+12:q+L];m=f&7
            if m==2:
                im=Image.frombytes('RGB',(w,h),r,'raw','BGR;15');R,G,B=im.split();im=Image.merge('RGB',(B,G,R))
            else:
                if m==0:r=bytes(k for v in r for k in(v&15,v>>4))
                im=Image.frombytes('P',(w*(4 if m==0 else 2),h),r)
                im.putpalette(pal or [k*(17 if m==0 else 1) for k in range(16 if m==0 else 256) for _ in range(3)]);im=im.convert('RGB')
            o.append(im);p=q+L
        except struct.error:p+=4
    return o
def sheet(L,out,cols,tw,th):
    for k in range(0,len(L),cols*(per:=9)):
        g=L[k:k+cols*per];S=Image.new('RGB',(cols*tw,-(-len(g)//cols)*(th+10)),(70,0,70));D=ImageDraw.Draw(S)
        for i,(n,im) in enumerate(g):
            im=im.copy();im.thumbnail((tw-4,th));x,y=i%cols*tw,i//cols*(th+10);S.paste(im,(x,y+10));D.text((x,y-1),n,fill=(255,255,0))
        S.save(f'{out}_{k//(cols*per):02d}.png')
if __name__=='__main__':
    L=[]
    if sys.argv[1]=='tim':
        for k in arcx.E:
            if k.endswith('.TIM'):L+=[(k[:-4]+(f'#{i}' if i else ''),im) for i,im in enumerate(tims(arcx.get(k)))]
        print(len(L));sheet(L,'pics/tim',14,144,108)
    elif sys.argv[1]=='tis':
        for f in sys.argv[2:]:
            b=open(f,'rb').read();L+=[(f.split('/')[-1][:8]+f'#{i}',im) for i,im in enumerate(tims(b))]
        print(len(L),[(n,i.size) for n,i in L]);sheet(L,'pics/tis',6,320,260)
