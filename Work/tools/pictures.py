"""pictures.py: English versions of the pictures with Japanese words. Same size, same palette; only texels change.
arc(get) -> {DATA.ARC name: bytes}; files(read) -> {path on disc: bytes}. Run alone to write a preview, pics/en.png. NOSIGNS=1 leaves out the English signs and logo (v0.6.0)."""
import struct,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
def words(t,h,wide=1.3,bold=0.0):
    """coverage 0..255; h = cap height, wide = sideways stretch, bold = extra stroke in px"""
    k=8;f=ImageFont.load_default(100);b=f.getbbox('H',anchor='ls');f=ImageFont.load_default(100*h*k/-b[1]);s=round(bold*k)
    im=Image.new('L',(int(f.getlength(t))+4*k+2*s,int(h*k*1.5)+2*s),0);ImageDraw.Draw(im).text((2*k+s,h*k+k+s),t,font=f,fill=255,anchor='ls',stroke_width=s,stroke_fill=255)
    im=im.resize((int(im.width*wide/k),im.height//k),Image.LANCZOS);return im.crop(im.point(lambda v:255*(v>40)).getbbox())
class Tim:
    """one TIM inside b at offset p"""
    def __init__(s,b,p=0):
        s.b=b;m,f=struct.unpack_from('<II',b,p);assert m==16 and f&8 and f&7<2;s.m=f&7;q=p+8
        L,_,_,w,h=struct.unpack_from('<IHHHH',b,q);s.pal=struct.unpack_from('<%dH'%min(w*h,16 if s.m==0 else 256),b,q+12);q+=L
        L,_,_,w,s.h=struct.unpack_from('<IHHHH',b,q);assert L==12+w*s.h*2;s.o=q+12;s.st=w*2;s.w=w*(4 if s.m==0 else 2);s.end=q+L
        s.rgb=[((v&31)*8,(v>>5&31)*8,(v>>10&31)*8) for v in s.pal];s.c={}
    def get(s,x,y):
        if s.m: return s.b[s.o+y*s.st+x]
        v=s.b[s.o+y*s.st+x//2];return v>>4 if x&1 else v&15
    def set(s,x,y,i):
        if s.m: s.b[s.o+y*s.st+x]=i;return
        a=s.o+y*s.st+x//2;s.b[a]=s.b[a]&15|i<<4 if x&1 else s.b[a]&240|i
    def near(s,c):
        c=tuple(int(v) for v in c)
        if c not in s.c: s.c[c]=min((i for i in range(len(s.pal)) if s.pal[i]),key=lambda i:sum((a-b)**2 for a,b in zip(s.rgb[i],c)))
        return s.c[c]
    def image(s):
        im=Image.new('RGB',(s.w,s.h));im.putdata([s.rgb[s.get(x,y)] for y in range(s.h) for x in range(s.w)]);return im
def tims(b):
    p=0;o=[]
    while (p:=b.find(b'\x10\0\0\0',p))>=0:
        try: t=Tim(b,p);o.append(t);p=t.end
        except(AssertionError,struct.error): p+=4
    return o
def mix(a,b,k): return [a[i]+(b[i]-a[i])*k for i in range(3)]
def title(b,t):
    """title menu word: 16 shades, 0 = letter, 15 = paper"""
    b=bytearray(b);T=Tim(b);m=words(t,11,1.75,.4);assert m.height<=16 and m.width<=200,(t,m.size)
    ox=(T.w-m.width)//2;oy=0 if m.height>14 else 1
    for y in range(T.h):
        for x in range(T.w):
            v=m.getpixel((x-ox,y-oy)) if 0<=x-ox<m.width and 0<=y-oy<m.height else 0;T.set(x,y,15-round(v/17))
    return bytes(b)
def button(T,x0,y0,x1,y1,t,fg):
    """replace the word inside a flat button"""
    bg=T.get(x0,y0);assert all(T.get(x,y)==bg for x in(x0,x1-1) for y in range(y0,y1)),(x0,y0)
    for y in range(y0,y1):
        for x in range(x0,x1): T.set(x,y,bg)
    m=words(t,11,1.25,.35);ox=(x0+x1-m.width)//2;oy=(y0+y1-11)//2;assert ox>=x0 and m.height+oy<=y1+1,(t,m.size)
    for y in range(m.height):
        for x in range(m.width):
            a=m.getpixel((x,y))/255
            if a>.12: T.set(ox+x,oy+y,T.near(mix(T.rgb[bg],fg,min(1,a*1.15))))
def blob(T,ok,seeds):
    """pixels joined to the seeds through pixels where ok(x,y)"""
    S={p for p in seeds if ok(*p)};Q=list(S)
    while Q:
        x,y=Q.pop()
        for d in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            p=(x+d[0],y+d[1])
            if p not in S and 0<=p[0]<T.w and 0<=p[1]<T.h and ok(*p): S.add(p);Q.append(p)
    return S
def logo(T,t,cx,y0,h,wide,top,low,edge,slope=0,bold=.5):
    """lettering with a colour run from top to bottom, a thin edge and a shadow to the lower right"""
    m=words(t,h,wide,bold);L=Image.new('L',(T.w,T.h),0)
    for x in range(m.width): L.paste(m.crop((x,0,x+1,m.height)),(cx-m.width//2+x,y0-round((x-m.width/2)*slope)))
    e=L.filter(ImageFilter.MaxFilter(3));e=ImageChops.lighter(e,ImageChops.offset(e,1,1));e=ImageChops.lighter(e,ImageChops.offset(e,1,1))
    for y in range(T.h):
        for x in range(T.w):
            a=e.getpixel((x,y))/255;v=L.getpixel((x,y))/255
            if a<.35: continue
            yy=y-(y0-(x-cx)*slope);T.set(x,y,T.near(mix(edge,mix(top,low,max(0,min(1,yy/h))),v)))
def arc(get):
    o={}
    for n,t in(('ZHAJIME','New Game'),('ZTUDUKI','Continue'),('ZOPTION','Options'),('ZOMAKE','Extras')): o[n+'.TIM']=title(get(n+'.TIM'),t)
    W=(248,248,248)
    b=bytearray(get('ZNAME1.TIM'));button(Tim(b),39,205,88,221,'Del',W);o['ZNAME1.TIM']=bytes(b)
    b=bytearray(get('ZNAME2.TIM'));T=Tim(b);button(T,167,205,216,221,'OK',W)
    for y in range(95,238):                                  # the list no longer scrolls: take the two arrows away
        for x in range(205,226):
            if y<196: T.set(x,y,T.get(190,y))
    o['ZNAME2.TIM']=bytes(b)
    b=bytearray(get('ZSYS002.TIM'));T=Tim(b);D=(40,40,40);button(T,174,60,226,75,'Back',D);button(T,174,92,226,107,'OK',D);o['ZSYS002.TIM']=bytes(b)
    D=H+'/../pics/out/'                                      # signs, logo and thumbnails, drawn by signs.py, logo.py and thumbs.py
    if not os.environ.get('NOSIGNS'):
        for n in sorted(os.listdir(D)):
            if n.endswith(('.TIM','.TML')): o[n]=open(D+n,'rb').read()
    return o
BOL,REF='RES/BOL/TIM/BOL_BOL.TIS','RES/REF/BIL/REF_REF.TIS'
def files(read):
    b=bytearray(read(BOL));L=tims(b);T=L[3]
    for y in range(T.h):
        for x in range(T.w): T.set(x,y,0)
    for t,y0 in(('Versus',2),('High Score',21)):
        m=words(t,11,1.15 if t[0]=='V' else .92,.1);assert m.width<=T.w,(t,m.width)
        for y in range(m.height):
            for x in range(m.width):
                a=m.getpixel((x,y))/255
                if a>.15: T.set(x,y0+y,T.near([248*min(1,a*1.1)]*3))
    T=L[4];zero=T.get(0,0);ink=lambda x,y:T.get(x,y)!=zero
    top=blob(T,ink,[(x,y) for x in range(52,120) for y in range(3,18)]);low=blob(T,ink,[(x,y) for x in range(88,146) for y in range(88,96)])
    bb=lambda s:(min(x for x,_ in s),min(y for _,y in s),max(x for x,_ in s),max(y for _,y in s));print('bowling words at',bb(top),bb(low))
    for x,y in top|low: T.set(x,y,zero)
    logo(T,'Hibikino',84,7,13,1.2,(176,224,248),(248,248,248),(88,88,120),.13)
    o={BOL:bytes(b)}
    b=bytearray(read(REF));T=tims(b)[33];wood=lambda c:c[0]>190 and 140<c[1]<205 and c[2]<136
    for x0,y0,x1,y1 in((71,11,155,33),(80,68,148,86)):       # wood grain from the same row beside the words
        keep=[]
        for y in (range(y0,y1) if y0>50 else reversed(range(y0,y1))):
            r=[x for x in range(24,208) if wood(T.rgb[T.get(x,y)])];src=[T.get(x,y) for x in r if not (64 if y0>50 else x0)<=x<(164 if y0>50 else x1)]
            if len(src)<12: src=keep
            keep=src;assert src,(y,'no wood')
            for x in range(max(x0,r[0]),min(x1,r[-1]+1)): T.set(x,y,src[(x-x0)%len(src)])
    logo(T,'Hibikino',113,14,13,1.2,(176,216,224),(248,248,248),(72,56,40));logo(T,'Billiards',114,71,9,1.15,(120,136,200),(104,120,184),(56,48,40),bold=.35)
    o[REF]=bytes(b);return o
if __name__=='__main__':
    import arcx
    A=arc(arcx.get);F=files(lambda p:open(H+'/../x1/'+p,'rb').read())
    ims=[Tim(bytearray(v)).image() for k,v in A.items() if k in('ZHAJIME.TIM','ZTUDUKI.TIM','ZOPTION.TIM','ZOMAKE.TIM','ZNAME1.TIM','ZNAME2.TIM','ZSYS002.TIM')]+[tims(bytearray(F[BOL]))[i].image() for i in(3,4)]+[tims(bytearray(F[REF]))[33].image()]
    S=Image.new('RGB',(1600,1560),(120,0,120));x=y=r=0
    for im in ims:
        im=im.resize((im.width*2,im.height*2),0)
        if x+im.width>1600: x=0;y+=r+8;r=0
        S.paste(im,(x,y));x+=im.width+8;r=max(r,im.height)
    S.crop((0,0,1600,y+r)).save(H+'/../pics/en.png')
