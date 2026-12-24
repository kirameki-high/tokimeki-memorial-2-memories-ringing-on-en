"""signs.py [NAME...]: redraw Japanese signs in the DATA.ARC pictures (-> pics/out). Same size, same palette. From Leaping School Festival.
Each job: files, then steps (clean polygon, ink 'dark'/'light'/'both'/'red', threshold, [(text, quad TL TR BR BL, options)]).
The old lettering is found as pixels that stand out from the sign, filled in from the sign around it, and the new text is warped into the quad
in the colour the old lettering had. KEEP = shapes in front of a sign (people) that are never touched."""
import sys,os,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import arcx
from tmlr import parse,render,col
from pictures import Tim
F='/System/Library/Fonts/Supplemental/'
FONT=dict(b=F+'Arial Bold.ttf',n=F+'Arial Narrow Bold.ttf',r=F+'Arial Rounded Bold.ttf',s=F+'Georgia Bold.ttf',h=F+'Comic Sans MS Bold.ttf',d=F+'DIN Alternate Bold.ttf',k=F+'Arial Black.ttf',t=F+'Trebuchet MS Bold.ttf',br=F+'Bradley Hand Bold.ttf')
def R(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def V(x0,y0,x1,y1): return [(x1,y0),(x1,y1),(x0,y1),(x0,y0)]      # text turned clockwise, reads downwards
from signjobs import JOBS,KEEP
def solve(A,b):
    n=len(b);M=[r[:]+[v] for r,v in zip(A,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda k:abs(M[k][i]));M[i],M[p]=M[p],M[i]
        for k in range(n):
            if k!=i:
                f=M[k][i]/M[i][i];M[k]=[a-f*c for a,c in zip(M[k],M[i])]
    return [M[i][n]/M[i][i] for i in range(n)]
def textmask(size,t,quad,font='b',stack=False,bold=0):
    S=4;f=ImageFont.truetype(FONT.get(font,font),160)
    if stack:
        gl=[]
        for c in t:
            b=f.getbbox(c,anchor='ls');g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),c,font=f,fill=255,anchor='ls');gl.append(g)
        w=120;h=130;im=Image.new('L',(w,h*len(gl)-14),0)
        for i,g in enumerate(gl):
            gw=max(g.width,30) if g.width>50 else g.width
            q=g.resize((w if g.width>50 else g.width,116));im.paste(q,((w-q.width)//2,i*h))
    else:
        b=f.getbbox(t,anchor='ls');cap=f.getbbox('H',anchor='ls');low=any(c.islower() for c in t);top=min(b[1],cap[1]);bot=b[3] if low else 0
        im=Image.new('L',(b[2]-b[0],bot-top),0);ImageDraw.Draw(im).text((-b[0],-top),t,font=f,fill=255,anchor='ls')
    if bold: im=im.filter(ImageFilter.MaxFilter(bold))
    A=[];B=[];w,h=im.size
    for (x,y),(u,v) in zip(quad,((0,0),(w,0),(w,h),(0,h))):
        x*=S;y*=S;A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    k=max(1,int(h/(abs(quad[3][1]-quad[0][1])+abs(quad[3][0]-quad[0][0]))/S/2));im=im.filter(ImageFilter.BoxBlur(k/2)) if k>1 else im
    return im.transform((size[0]*S,size[1]*S),Image.PERSPECTIVE,solve(A,B),Image.BILINEAR).resize(size,Image.BOX)
def poly(size,p):
    S=4;m=Image.new('L',(size[0]*S,size[1]*S),0);ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in p],fill=255);return m.resize(size,Image.BOX).point(lambda v:255 if v>=128 else 0)
def lum(c): return .3*c[0]+.59*c[1]+.11*c[2]
def ink(rgb,area,mode,t,win):
    L=rgb.convert('L');n=win*win;m=Image.new('L',rgb.size,0);q=m.load();l=L.load();a=area.load();c=rgb.load();bb=area.getbbox()
    # rank inside the area only, so that things outside the sign do not count
    W,H=rgb.size;r=win//2;pts={}
    for y in range(bb[1],bb[3]):
        for x in range(bb[0],bb[2]):
            if not a[x,y]: continue
            v=[l[i,j] for j in range(max(bb[1],y-r),min(bb[3],y+r+1)) for i in range(max(bb[0],x-r),min(bb[2],x+r+1),2) if a[i,j]];v.sort()
            if mode=='red':
                if c[x,y][0]-c[x,y][1]>t: q[x,y]=255
                continue
            if mode=='white':
                if min(c[x,y])>t: q[x,y]=255
                continue
            hi=v[int(len(v)*.8)];lo=v[int(len(v)*.2)];md=v[len(v)//2]
            if mode=='dark' and l[x,y]<hi-t or mode=='light' and l[x,y]>lo+t or mode=='both' and abs(l[x,y]-md)>t: q[x,y]=255
    return m
def heal(rgb,mask,area):
    """fill the mask from the pixels round it (only from inside the area), then give it the grain of the sign"""
    p=rgb.load();m=mask.load();a=area.load();bb=mask.getbbox()
    if not bb: return
    X=[(x,y) for y in range(bb[1],bb[3]) for x in range(bb[0],bb[2]) if m[x,y]];todo=set(X);v={}
    good=lambda x,y:0<=x<rgb.width and 0<=y<rgb.height and a[x,y] and not m[x,y]
    while todo:
        new={}
        for x,y in todo:
            n=[(v.get((i,j)) or (p[i,j] if good(i,j) else None)) for i,j in((x-1,y),(x+1,y),(x,y-1),(x,y+1),(x-1,y-1),(x+1,y+1),(x-1,y+1),(x+1,y-1))];n=[c for c in n if c]
            if n: new[x,y]=tuple(sum(c[k] for c in n)/len(n) for k in range(3))
        if not new: break
        v.update(new);todo-=new.keys()
    for _ in range(60):
        for x,y in v:
            n=[v.get(q) or (p[q] if good(*q) else None) for q in((x-1,y),(x+1,y),(x,y-1),(x,y+1))];n=[c for c in n if c];v[x,y]=tuple(sum(c[k] for c in n)/len(n) for k in range(3))
    rnd=random.Random(1)
    for q,c in v.items():
        g=rnd.uniform(-3,3);p[q]=tuple(max(0,min(255,round(k+g))) for k in c)
def paint(im,m,col):
    im.paste(tuple(int(c) for c in col),(0,0),m)
PX={'C':'###,#..,#..,#..,###','O':'###,#.#,#.#,#.#,###','U':'#.#,#.#,#.#,#.#,###','N':'#.#,###,###,#.#,#.#','I':'#,#,#,#,#','L':'#..,#..,#..,#..,###'}
def pixels(im,t,a,b,col):
    """tiny 5-pixel letters along the line a-b (tops), for places too small for a font"""
    x=a[0]
    for c in t:
        g=PX[c].split(',');y=round(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]))
        for j,r in enumerate(g):
            for i,k in enumerate(r):
                if k=='#': im.putpixel((x+i,y+j),tuple(int(v) for v in col))
        x+=len(g[0])+1
def keepmask(size,k):
    m=Image.new('L',size,0)
    for p in (k if isinstance(k[0],list) else [k]): m=ImageChops.lighter(m,poly(size,p))
    return m
def redraw(rgb,steps,keep=None):
    src=rgb.copy();size=rgb.size;K=keepmask(size,keep) if keep else None;out=rgb.copy();todo=[];cl=[]
    for s in steps:                                  # find all the old lettering first, then clean, then write
        area,mode,t,texts=s[:4];o=s[4] if len(s)>4 else {};A=poly(size,area)
        if K: A=ImageChops.subtract(A,K)
        P=[src.getpixel((x,y)) for y in range(size[1]) for x in range(size[0]) if A.getpixel((x,y))]
        if mode=='fill':
            P.sort(key=lum);n=len(P)*2//5;c=o['col'] if 'col' in o else src.getpixel(o['at']) if 'at' in o else [sum(q[k] for q in P[:n])/n for k in range(3)]
            cl.append((A,c));col=o.get('ink',(20,20,24))
            if col=='light': col=[sum(q[k] for q in P[-len(P)//8:])/len(P[-len(P)//8:]) for k in range(3)]
        else:
            m=ink(src,A,mode,t,o.get('win',21));pts=[src.getpixel((x,y)) for y in range(size[1]) for x in range(size[0]) if m.getpixel((x,y))] if m.getbbox() else [(0,0,0)]
            pts.sort(key=lum,reverse=mode in('light','white'));n=max(1,len(pts)//3);col=[sum(c[k] for c in pts[:n])/n for k in range(3)]
            g=o.get('grow',3);cl.append((ImageChops.multiply(m.filter(ImageFilter.MaxFilter(g)),A) if g>1 else m,A))
        todo.append((col,texts))
    for m,A in cl:
        if isinstance(A,Image.Image): heal(out,m,A);continue
        im=out.load();a=m.load();rnd=random.Random(2)
        for y in range(size[1]):
            for x in range(size[0]):
                if a[x,y]: g=rnd.uniform(-3,3);im[x,y]=tuple(max(0,min(255,round(k+g))) for k in A)
    for col,texts in todo:
        for tx in texts:
            if tx[0][:3]=='px:': pixels(out,tx[0][3:],*tx[1],tx[2]);continue
            t_,quad=tx[:2];q=dict(tx[2]) if len(tx)>2 else {};c=q.pop('col',col);sh=q.pop('shadow',None);a=q.pop('alpha',1);bl=q.pop('blur',0);ex=q.pop('extrude',None)
            M=textmask(size,t_,quad,**q)
            if bl: M=M.filter(ImageFilter.GaussianBlur(bl))
            M=M.point(lambda v:min(255,int(v*1.25*a)))
            if K: M=ImageChops.subtract(M,K)
            if sh: paint(out,ImageChops.subtract(ImageChops.offset(M,sh[0],sh[1]),K) if K else ImageChops.offset(M,sh[0],sh[1]),sh[2])
            if ex:
                for d in range(ex[0],0,-1 if ex[0]>0 else 1): paint(out,ImageChops.offset(M,d,0),ex[1])
            paint(out,M,c)
    return out
def build(n):
    """TIM: only changed pixels are written back, as the nearest colour the picture already uses"""
    b=bytearray(arcx.get(n+'.TIM'));z=len(b);T=Tim(b);old=T.image();new=redraw(old,JOBS[n],KEEP.get(n));write(T,old,new);assert len(b)==z;return bytes(b)
def write(T,old,new):
    o=old.load();q=new.load();ids=sorted({T.get(x,y) for y in range(T.h) for x in range(T.w)});ids=[i for i in ids if T.pal[i]];C={}
    for y in range(T.h):
        for x in range(T.w):
            c=q[x,y]
            if c!=o[x,y]:
                if c not in C: C[c]=near(T.rgb,ids,c)
                T.set(x,y,C[c])
def near(rgb,ids,c): return min(ids,key=lambda i:3*(rgb[i][0]-c[0])**2+6*(rgb[i][1]-c[1])**2+2*(rgb[i][2]-c[2])**2)
def build_tml(n):
    # event pictures: the base layer is a mosaic of sprites, so changed pixels go back through a position -> byte table
    b=bytearray(arcx.get(n+'.TML'));pal,P,L=parse(bytes(b));old=render(bytes(b),['base']).convert('RGB');new=redraw(old,JOBS[n],KEEP.get(n)).load();o=old.load();at={};cnt={}
    for s in next(l[2] for l in L if l[0]=='base'):
        off,W,_=P[s[1]]
        for j in range(s[5]):
            for i in range(s[4]):
                k=off+(s[3]+j)*W+s[2]+i
                if pal[b[k]]: at[s[6]+i,s[7]+j]=k;cnt[k]=cnt.get(k,0)+1
    rgb=[col(c)[:3] for c in pal];used={b[k] for k in at.values()};ids=[i for i in used if pal[i]];C={}
    for y in range(240):
        for x in range(512):
            c=new[x,y]
            if c!=o[x,y]:
                assert cnt[at[x,y]]==1
                if c not in C: C[c]=near(rgb,ids,c)
                b[at[x,y]]=C[c]
    return bytes(b)
def names():
    """every picture with a job: the job's own name, plus the event (E_) version of each album picture (L_)"""
    for n in list(JOBS):
        e='E_'+n[2:]
        if n[:2]=='L_' and (e+'.TIM' in arcx.E or e+'.TML' in arcx.E): JOBS[e]=JOBS[n];KEEP[e]=KEEP.get(n)
    return list(JOBS)
OUT=H+'/../pics/out/'
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);A=names()
    for n in [n for n in A if not sys.argv[1:] or n in sys.argv[1:] or n[2:] in [a[2:] for a in sys.argv[1:] if a[:2]=='L_']]:
        t=n+'.TML' in arcx.E;open(OUT+n+('.TML' if t else '.TIM'),'wb').write((build_tml if t else build)(n));print(n,end=' ',flush=True)
