"""filmtitle.py FRAMES.f32 MASKS.raw OUT.f32 [PREVIEW.rgb]: put the English Godriller title into frames 0-94 of A_PART.STR (mvpatch dump 0 95). Needs numpy.
0-based frames: 6-32 the letters fly in, 33 flash, 34-46 the yellow ball lands, 47 flash, 48-55 red burst, 56-87 on green, 88 next shot."""
import sys,numpy as np
W,H=288,208
A=np.fromfile(sys.argv[1],'f4').reshape(-1,W*H*3//2)
def rgb(p):
    Y=p[:W*H].reshape(H,W);b=p[W*H:W*H*5//4].reshape(H//2,W//2).repeat(2,0).repeat(2,1)-128;r=p[W*H*5//4:].reshape(H//2,W//2).repeat(2,0).repeat(2,1)-128
    return np.stack([Y+1.402*r,Y-.344136*b-.714136*r,Y+1.772*b],2)
def yuv(c):
    R,G,B=c[...,0],c[...,1],c[...,2];Y=.299*R+.587*G+.114*B;f=lambda x:x.reshape(H//2,2,W//2,2).mean((1,3))
    return np.concatenate([Y.ravel(),f((B-Y)/1.772+128).ravel(),f((R-Y)/1.402+128).ravel()]).astype('f4')
C=np.array([rgb(a) for a in A]);N=C.copy()
m=np.fromfile(sys.argv[2],'u1').astype('f4')/255;S=4;n=W*S*H*S;T,B,VS=m[:n].reshape(H*S,W*S),m[n:2*n].reshape(H*S,W*S),m[2*n:].reshape(256,256)
def disk(a,r):
    o=a.copy();k=int(r)
    for dy in range(-k,k+1):
        w=int((r*r-dy*dy)**.5)
        s=np.roll(a,dy,0)
        c=s.copy()
        for dx in range(1,w+1): c=np.maximum(c,np.maximum(np.roll(s,dx,1),np.roll(s,-dx,1)))
        o=np.maximum(o,c)
    return o
Tl,Bl=disk(T,4),disk(B,4);ST=disk(np.maximum(T,B),18)              # white line 1 px, black border 4.5 px
gy,gx=np.mgrid[0:H*S,0:W*S];gy=gy/S;gx=gx/S
def lerp(a,b,t): t=np.clip(t,0,1)[...,None];return np.array(a)*(1-t)+np.array(b)*t
def over(d,m,c): return d*(1-m[...,None])+np.asarray(c,dtype='f4')*m[...,None]
def flat(lit,line=(225,225,235)):
    """letters on their own: colour and cover"""
    t=lerp((38,48,112),(58,118,150),(gy-42)/52) if lit else np.array((24,26,140.));b=lerp((246,48,8),(238,150,52),(gy-99)/58) if lit else np.array((168,84,14.))
    c=np.zeros((H*S,W*S,3),'f4');c=over(c,Tl,line);c=over(c,T,t);c=over(c,Bl*(1-Tl),line);c=over(c,B,b);return c,np.maximum(Tl,Bl)
def down(a): return a.reshape(H,S,W,S,-1).mean((1,3))
def warp(a,s,ty=0,cx=144,cy=104,Q=2):
    """picture a (4x) scaled by s round the middle, at Q samples a pixel"""
    ys,xs=(np.arange(H*Q)+.5)/Q,(np.arange(W*Q)+.5)/Q;v=((ys-cy-ty)/s+cy)*S;u=((xs-cx)/s+cx)*S
    i=np.clip(v.astype(int),0,H*S-1);j=np.clip(u.astype(int),0,W*S-1);r=a[i][:,j];ok=((v>=0)&(v<H*S))[:,None]&((u>=0)&(u<W*S))[None]
    return r*(ok[...,None] if a.ndim==3 else ok)
def half(a,Q=2): return a.reshape(H,Q,W,Q,-1).mean((1,3))
BG=16.
dark,darkm=flat(False,(200,200,210));lit,litm=flat(True)
# flying in: size and height measured from the Japanese letters, smoothed
fit={t:(t,0,s,0,y) for t,s,y in [[32, 1.011, 0], [31, 1.017, 0], [30, 1.037, 0], [29, 1.053, 0], [28, 1.052, 0], [27, 1.077, 0], [26, 1.109, 2], [25, 1.115, 2], [24, 1.118, 2], [23, 1.151, 2], [22, 1.154, 2], [21, 1.173, 2], [20, 1.196, 2], [19, 1.198, 2], [18, 1.23, 2], [17, 1.259, 2], [16, 1.296, 4], [15, 1.423, 4], [14, 1.481, 4], [13, 1.542, 4], [12, 1.605, 4], [11, 1.672, 4], [10, 1.693, 4], [9, 1.811, 4], [8, 1.987, 4], [7, 2.236, 4]]}
t_=np.arange(7,33);sz=np.log([fit[t][2]/.992 for t in t_]);hy=np.array([fit[t][4]*2 for t in t_]);co=np.polyfit(t_,sz,5);ch=np.polyfit(t_,hy,2)
size=lambda t:float(np.exp(np.polyval(co,t)) if t>=7 else np.exp(np.polyval(co,7)+.17*(7-t)));high=lambda t:float(np.polyval(ch,max(t,7)))
def fly(t):
    acc=np.zeros((H,W,3));K=9 if t<14 else 5 if t<20 else 3
    for d in np.linspace(-.4,.4,K):
        s=size(t+d);ty=high(t+d);e=1+max(0,s-1)*.8;o=np.full((H*2,W*2,3),BG,'f4');a=np.zeros((H*2,W*2));b=a.copy()
        for z in np.linspace(s,s*e,max(2,int((e-1)*60))): a=np.maximum(a,warp(Tl,z,ty));b=np.maximum(b,warp(Bl,z,ty))
        o=over(o,a,(30,24,62));o=over(o,b*(1-warp(Tl,s,ty)),(98,24,26))
        k=warp(darkm,s,ty);o=over(o,k,warp(dark,s,ty));acc+=half(o)
    return acc/K
for t in range(6,33): N[t]=fly(t)
# yellow ball: how much of it covers each pixel, worked out against the Japanese letters
def still(col,cov,s): return half(over(np.full((H*2,W*2,3),BG,'f4'),warp(cov,s),warp(col,s)))
new=still(dark,darkm,.992);yy,xx=np.mgrid[0:H,0:W]
stack=np.array([C[t] for t in range(39,47)]);near=np.hypot(xx-184,yy-95.5);old=np.where((near<34)[...,None],np.take_along_axis(stack,stack.sum(3).argmin(0)[None,...,None],0)[0],np.median(stack[4:],0));oy=np.minimum(old[...,0],old[...,1])-old[...,2]>45   # oy: never seen without the ball
def cover(c,o,col): d=np.array(col)-o;return np.clip(((c-o)*d).sum(2)/np.maximum((d*d).sum(2),1),0,1)
def box(a,r): p=np.pad(a,r,mode='edge');return sum(p[r+j:r+j+H,r+i:r+i+W] for j in range(-r,r+1) for i in range(-r,r+1))/(2*r+1)**2
def level(a,t): w=(a>t)*1.;return np.where(a>t,box(a*w,4)/np.maximum(box(w,4),.01),a)      # even cover inside the effect, so no old strokes show through
def smooth(a): p=np.pad(a,1,mode='edge');return sum(p[1+j:1+j+H,1+i:1+i+W] for j in(-1,0,1) for i in(-1,0,1))/9
oldink=(np.abs(old-BG).sum(2)>25)*1.
for _ in range(3): oldink=np.maximum.reduce([oldink]+[np.roll(oldink,j,i) for j in(-1,1) for i in(0,1)])
for t in range(34,47):
    a=cover(C[t],old,(222,242,72));a=np.where(oy&(near<20),1,a);a=smooth(np.where(a<.06,0,a));a=np.where((a>.82)|(box((a>.8)*1.,6)>.8),1,a);d=np.median(np.stack([np.roll(np.roll(a,j,0),i,1) for j in range(-4,5,2) for i in range(-4,5,2)]),0);d=np.where(d>.7,1,np.where(d<.05,0,d));z=smooth(smooth(oldink))[...,None]
    z=z*((d<.7)*np.clip((near-(46 if t>39 else 0))/8,0,1))[...,None];q=d[...,None]*np.array((222,242,72))+(1-d)[...,None]*new;r=C[t]+(1-a)[...,None]*(new-old);N[t]=r*(1-z)+q*z
# red burst and the sun
X0,Y0=184,95.5;rad=np.hypot(xx+.5-X0,yy+.5-Y0)
g=C[62:87].mean(0);sun=np.clip((np.minimum(g[...,0],g[...,1])-g[...,2]-45)/70,0,1)*(rad<27)*(g[...,1]>120);sun=np.where(rad<11.5,1,sun)
vsm=np.zeros((H,W));i0,j0=int(Y0)-32+0,X0-32;vsm[i0:i0+64,j0:j0+64]=VS.reshape(64,4,64,4).mean((1,3))
ol=C[55];nl=still(lit,litm,1)
def face(c):
    d=c[rad<10];l=d.sum(1);q=np.sort(l);y=np.median(d[l>=q[int(len(q)*.7)]],0);k=np.median(d[l<=q[int(len(q)*.08)]],0);return y,k
def putsun(o,c):
    y,k=face(c);r=over(o,np.clip(11.8-rad,0,1),y);return over(r,vsm,k)
for t in range(48,56):
    a=cover(C[t],ol,(228,34,34)) if t<55 else np.zeros((H,W));a=smooth(np.where(a<.1,0,a));ring=np.clip(smooth(sun)*1.3,0,1);f=level(a,.5);m=a>.5
    q=np.where(m[...,None],f[...,None]*np.array((228,34,34))+(1-f)[...,None]*nl,C[t]+(1-a)[...,None]*(nl-ol));N[t]=q+ring[...,None]*(C[t]-q);N[t]=putsun(N[t],C[t])
# on green: background fitted from the pixels round the title
lm=down(np.maximum(ST,litm)[...,None])[...,0];ls=down(over(np.full((H*S,W*S,3),14,'f4'),litm,lit))
b=np.ones((H,W),bool);b[28:180,24:264]=False;b[:,:3]=False;b[:,-3:]=False;u,v=(xx-144)/144,(yy-104)/104;Q=np.stack([np.ones_like(u),u,v,u*u,v*v,u*v,u*u*v*v,u**4,v**4],2)
out=down(disk(np.maximum(T,B),18)[...,None])[...,0]
for t in range(56,88):
    k=np.linalg.lstsq(Q[b],C[t][b],rcond=None)[0];bg=Q@k;r=np.where(b[...,None],C[t],bg);r=over(r,out,(14,14,14));cv=down(litm[...,None])[...,0];r=r*(1-cv[...,None])+down(lit*litm[...,None])
    r=over(r,sun,face(g)[0]) ;N[t]=putsun(r,g)
O=A.copy()
for t in list(range(6,33))+list(range(34,47))+list(range(48,88)): O[t]=yuv(np.clip(N[t],0,255))
O.tofile(sys.argv[3])
if len(sys.argv)>4: np.array([np.clip(rgb(o),0,255) for o in O]).astype('u1').tofile(sys.argv[4])
