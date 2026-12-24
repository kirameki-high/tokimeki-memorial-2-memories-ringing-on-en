"""KCET LZ + TIM viewer. gfx.py OUT.png FILE.TPM|TPX ...   Container: u32 count, u32 offsets[count]; items are raw or LZ-packed TIMs."""
import sys,struct
from PIL import Image
def unlz(b,p=0):
    o=bytearray()
    while 1:
        fl=b[p];p+=1
        for k in range(8):
            if not fl>>k&1: o.append(b[p]);p+=1;continue
            c=b[p];p+=1
            if c==0xff:return bytes(o),p
            if c>=0xc0: n=c-0xb8;o+=b[p:p+n];p+=n;continue
            if c>=0x80: d=(c&15)+1;n=(c>>4)-6
            else: d=(c&3)<<8|b[p];n=(c>>2)+3;p+=1
            if d<1 or d>len(o):raise ValueError('bad offset')
            for _ in range(n):o.append(o[-d])
def lz(o):
    """Greedy packer; output unpacks with unlz (the game's own unpacker is not yet tested with it)."""
    out=bytearray();p=0;tk=[];last={}
    N=len(o)
    while p<N:
        best=0;bd=0
        for q in reversed(last.get(bytes(o[p:p+2]),[])):
            d=p-q
            if d>1023:break
            n=2
            while n<34 and p+n<N and o[q+n]==o[p+n]:n+=1
            if n>best and (n>=3 or d<=16):best,bd=n,d
            if n==34:break
        if best>=2 and bd<=16 and best<=5:tk.append(bytes([0x80|(best-2)<<4|bd-1]))
        elif best>=3:tk.append(bytes([(best-3)<<2|bd>>8,bd&255]))
        else:best=1;tk.append(o[p])
        for k in range(p,p+best):last.setdefault(bytes(o[k:k+2]),[]).append(k)
        p+=best
    tk.append(b'\xff')
    for i in range(0,len(tk),8):
        g=tk[i:i+8];out.append(sum(1<<k for k,t in enumerate(g) if isinstance(t,bytes)))
        for t in g:out+=t if isinstance(t,bytes) else bytes([t])
    return bytes(out)
def items(b):
    n=struct.unpack_from('<I',b)[0];return struct.unpack_from('<%dI'%n,b,4)
def tim(b):
    m,f=struct.unpack_from('<II',b);assert m==0x10,hex(m)
    p=8;pal=None
    if f&8:
        L,x,y,w,h=struct.unpack_from('<IHHHH',b,p);pal=struct.unpack_from('<%dH'%(w*h),b,p+12);p+=L
    L,x,y,w,h=struct.unpack_from('<IHHHH',b,p);d=b[p+12:p+L];mode=f&7
    c=lambda v:((v&31)*8,(v>>5&31)*8,(v>>10&31)*8)
    if mode==0: px=[q for v in d for q in(v&15,v>>4)];W=w*4
    elif mode==1: px=list(d);W=w*2
    else: px=struct.unpack('<%dH'%(len(d)//2),d);W=w
    im=Image.new('RGB',(W,h));im.putdata([c(pal[v]) if mode<2 else c(v) for v in px[:W*h]]);return im,(mode,W,h,x,y,L-12==w*h*2, p+L,len(b))
if __name__=='__main__':
    ims=[]
    for f in sys.argv[2:]:
        b=open(f,'rb').read()
        for o in items(b):
            try:
                t=b[o:] if b[o:o+4]==b'\x10\0\0\0' else unlz(b,o)[0]
                im,i=tim(t);ims.append(im);print(f.split('/')[-1],hex(o),i)
            except Exception as e:print(f,hex(o),'ERR',repr(e))
    x=y=r=0;W=1100;pos=[]
    for im in ims:
        if x+im.width>W:x=0;y+=r+4;r=0
        pos.append((x,y));x+=im.width+4;r=max(r,im.height)
    S=Image.new('RGB',(W,y+r),(90,0,90))
    for im,p in zip(ims,pos):S.paste(im,p)
    S.save(sys.argv[1])
