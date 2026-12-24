"""gradbanner.py FRAMES.f32 TEXT.raw OUT.f32 [PREVIEW.rgb]: English lettering on the graduation banner that pans past in OPEN.STR (mvpatch dump 176 50: 0-based frames 184-221). Needs numpy.
The frames are lined up into one tall picture of the banner; the Japanese ink is taken out of it and the English put in; the difference goes back into each frame, except where the girl's hair covers it."""
import sys,numpy as np
W,H,F0=320,192,176
A=np.fromfile(sys.argv[1],'f4').reshape(-1,W*H*3//2);T=np.fromfile(sys.argv[2],'u1').reshape(371,W)/255.
step=[.25,1,1.75,2.25,3,3.5,4,4.5,5,5.25,5.75,6,6.25,6.5,6.75,6.75,7,7,7,7,7,7,6.75,6.75,6.5,6.25,6,5.75,5.25,5,4.5,4,3.5,3,2.25,1.75,1]
off=np.concatenate([[0],np.cumsum(step)]);fr=range(184,222)
P=lambda a:(a[:W*H].reshape(H,W),a[W*H:W*H*5//4].reshape(H//2,W//2),a[W*H*5//4:].reshape(H//2,W//2))
def put(a,d,n):                      # rows of a moved down by d (parts of a pixel too) into n rows; nan outside
    y=np.arange(n)-d;i=np.floor(y).astype(int);f=(y-i)[:,None];ok=(i>=0)&(i<len(a)-1);i=np.clip(i,0,len(a)-2);r=a[i]*(1-f)+a[i+1]*f;r[~ok]=np.nan;return r
def shift(p,s): q=np.pad(p,1,mode='edge');return q[1+s[0]:1+s[0]+p.shape[0],1+s[1]:1+s[1]+p.shape[1]]
def blur(a,n):
    for _ in range(n): a=(a*2+shift(a,(1,0))+shift(a,(-1,0))+shift(a,(0,1))+shift(a,(0,-1)))/6
    return a
import warnings;warnings.simplefilter('ignore')
tall=[]
for c,(k,n) in enumerate(((1,371),(2,186),(2,186))):
    st=np.array([put(P(A[t-F0])[c],off[j]/k,n) for j,t in enumerate(fr)]);med=np.nanpercentile(st,72,axis=0) if c==0 else np.nanmedian(st,0);tall.append(np.where(np.isnan(med),np.nanmedian(med),med))
Y,Cb,Cr=tall;xx=np.arange(W)[None,:];area=(xx>33)&(xx<172)
def grow(m,n):
    for _ in range(n): m=m|shift(m,(1,0))|shift(m,(-1,0))|shift(m,(0,1))|shift(m,(0,-1))
    return m
big=np.array([np.percentile(Y[max(0,y-20):y+21,34:172],80) for y in range(371)])[:,None]
flower=np.repeat(np.repeat(Cr>137,2,0),2,1)[:371];flower=grow(flower,3)&((xx<39)|(xx>158))
ink=grow((Y<big-13)&area&~flower&~((xx>136)&(np.arange(371)[:,None]>205)),4)&area&~grow(flower,0)
def heal(a,m):
    a=a.copy();good=~m;w=good*1.;v=np.where(good,a,0)
    lev=[(v,w)]
    v2,w2=v,w
    for r in range(60):               # spread the paper inwards
        s=sum(shift(v2*w2,d) for d in((1,0),(-1,0),(0,1),(0,-1)));q=sum(shift(w2,d) for d in((1,0),(-1,0),(0,1),(0,-1)));n=(w2==0)&(q>0);v2=np.where(n,s/np.maximum(q,1),v2);w2=np.where(n,1,w2)
    for _ in range(300): v2=np.where(m,(shift(v2,(1,0))+shift(v2,(-1,0))+shift(v2,(0,1))+shift(v2,(0,-1)))/4,v2)
    return v2
half=lambda m:m[:370].reshape(185,2,W//2,2).max((1,3))
paper=heal(Y,ink);ih=np.vstack([half(ink),half(ink)[-1:]]);pb,pr=heal(Cb,ih),heal(Cr,ih)
t=T*(paper>0);keep=1-np.clip(blur(flower*1.,1),0,1);t=t*keep;new=paper*(1-t)+18*t
th=np.vstack([t[:370].reshape(185,2,W//2,2).mean((1,3)),np.zeros((1,W//2))]);nb,nr=pb*(1-th)+128*th,pr*(1-th)+128*th
ink2=blur(grow(ink|(t>.02),2)*1.,2);O=A.copy();lim=((xx>33)&(xx<172))*1.
for j,f in enumerate(fr):
    a=A[f-F0];y,b,r=P(a);o=off[j]
    back=lambda z,d,n:put(z,-d,n)
    oy,ny=back(Y,o,H),back(new,o,H);ob,nb_=back(Cb,o/2,H//2),back(nb,o/2,H//2);or_,nr_=back(Cr,o/2,H//2),back(nr,o/2,H//2)
    # hair: where the frame is not the banner. Compared after a blur, so that small errors at stroke edges do not count
    dif=blur(np.abs(blur(y,3)-blur(np.nan_to_num(oy),3))+2*np.repeat(np.repeat(np.abs(blur(r,2)-blur(np.nan_to_num(or_),2)),2,0),2,1),4);hair=np.clip((dif-14)/26,0,1)
    row=np.arange(H)[:,None];hair[:,:165]=np.minimum.accumulate(np.hstack([blur(hair,6),hair[:,:0]])[:,:165][:,::-1],1)[:,::-1];hair=np.where(xx<60,0,hair);k=(1-hair)*lim;kh=k.reshape(H//2,2,W//2,2).mean((1,3))
    m=np.nan_to_num(back(ink2,o,H));e=grow(np.nan_to_num(back(grow(ink,2)*1.,o,H))>.02,0)
    def light(u,old,n,mask,hr):           # slow changes of light, taken from the pixels beside the ink
        w=(1-mask)*(1-hr)+1e-4;return blur((u-np.nan_to_num(old))*w,n)/blur(w,n)
    mh,eh,hh=(z.reshape(H//2,2,W//2,2).mean((1,3)) for z in(m*k,e*1.,hair))
    ly=light(y,oy,40,e*1.,hair);y2=y*(1-m*k)+m*k*(np.nan_to_num(ny)+ly)
    b2=b*(1-mh)+mh*(np.nan_to_num(nb_)+light(b,ob,20,eh,hh));r2=r*(1-mh)+mh*(np.nan_to_num(nr_)+light(r,or_,20,eh,hh))
    O[f-F0]=np.clip(np.concatenate([y2.ravel(),b2.ravel(),r2.ravel()]),0,255)
O.astype('f4').tofile(sys.argv[3])
if len(sys.argv)>4:
    out=[]
    for a in O:
        y,b,r=P(a);b=b.repeat(2,0).repeat(2,1)-128;r=r.repeat(2,0).repeat(2,1)-128;out.append(np.clip(np.stack([y+1.402*r,y-.344136*b-.714136*r,y+1.772*b],2),0,255).astype('u1'))
    np.array(out).tofile(sys.argv[4])
