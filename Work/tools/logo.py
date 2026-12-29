"""logo.py: the title screen logo in English letters, drawn as rounded tubes like the original -> pics/out/ZTITLE.TIM. From Leaping School Festival."""
import sys,os,math
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import arcx
from pictures import Tim,words
from signs import write,OUT
from PIL import Image,ImageDraw,ImageChops,ImageFilter
K=10;UW,UH=330,132                   # big canvas: K pixels a unit; unit = 1 line high, 1.6 title-screen pixels wide
def arc(cx,cy,rx,ry,a,b,n=40): return [(cx+rx*math.cos(math.radians(a+(b-a)*i/n)),cy+ry*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def caps(h):                         # centre lines; y up from the base line
    r=h/4
    return {'M':(23,[[(0,0),(1.5,h),(11.5,h*.32),(21.5,h),(23,0)]]),
     'E':(13.5,[[(13,h),(3,h)]+arc(3,h-3,3,3,90,180)+arc(3,3,3,3,180,270)+[(13.5,0)],[(1,h*.52),(11.5,h*.52)]]),
     'O':(20,[arc(10,h/2,10,h/2,0,360,80)]),
     'R':(15.5,[[(0,0),(0,h),(8,h)]+arc(8,h*.75,7,h*.25,90,-90)+[(0,h*.5)],[(7,h*.5),(15.5,0)]]),
     'I':(0,[[(0,0),(0,h)]]),'A':(20,[[(0,0),(10,h),(20,0)],[(4,h*.33),(16,h*.33)]]),'L':(11.5,[[(0,h),(0,3)]+arc(3,3,3,3,180,270)+[(11.5,0)]])}
def small(h):
    x=h*.62;r=5.2
    m=[[(0,0),(0,x)],[(0,x*.55)]+arc(4,x-4,4,4,180,0)+[(8,0)],[(8,x*.55)]+arc(12,x-4,4,4,180,0)+[(16,0)]]
    return {'T':(15,[[(0,h),(15,h)],[(7.5,h),(7.5,0)]]),'o':(10.4,[arc(r,x/2,r,x/2,0,360,60)]),'k':(8.4,[[(0,0),(0,h)],[(8,x),(0,x*.4)],[(2.8,x*.6),(8.4,0)]]),
     'i':(0,[[(0,0),(0,x)],[(0,h-.6),(0,h-.5)]]),'m':(16,m),'e':(10.4,[[(.2,x*.5),(10.2,x*.5)]+arc(r,x/2,r,x/2,0,300,60)])}
def layout(t,G,u,base,gap,shear,kern={},sq=1):
    S=[]
    for i,c in enumerate(t):
        w,st=G[c]
        S+=[[(u+x*sq+shear*y,base-y) for x,y in s] for s in st];u+=w*sq+gap+kern.get(t[i:i+2],0)
    return S,u-gap
def tube(S,w):
    im=Image.new('L',(UW*K,UH*K),0);d=ImageDraw.Draw(im);r=w*K/2
    for s in S:
        P=[(x*K,y*K) for x,y in s];d.line(P,fill=255,width=round(w*K),joint='curve')
        for x,y in P: d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return im
SW=[(77,61.8,62.3),(95,59,61.3),(118,54.5,59.3),(140,51,57.4),(164,49.2,56.2),(190,49,56),(215,50,57),(242,51.6,58.6),(266,54.4,61.4),(290,57,63.7),(320,59,65.3),(350,59.6,65.8),(385,57.5,63),(410,55,59.8),(432,52,54),(456,47.6,48.4)]
SC=[(77,(40,176,176)),(128,(48,184,170)),(190,(84,188,180)),(242,(122,192,184)),(300,(150,202,188)),(360,(168,208,192)),(410,(184,216,200)),(456,(208,228,220))]
def lerp(T,x):
    for a,b in zip(T,T[1:]):
        if x<=b[0]: f=max(0,(x-a[0])/(b[0]-a[0]));return tuple(p+(q-p)*f for p,q in zip(a[1],b[1]))
    return T[-1][1]
def layers():
    """list of (mask, colour function of title x,y) from back to front"""
    sw=Image.new('L',(UW*K,UH*K),0);d=ImageDraw.Draw(sw)
    def cr(j):
        P=[(a[0],a[j]) for a in SW];o=[]
        for i in range(len(P)-1):
            p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for k in range(8):
                t=k/8;o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(p0,p1,p2,p3)))
        return o+[P[-1]]
    d.polygon([(x/1.6*K,y*K) for x,y in cr(1)+cr(2)[::-1]],fill=255)
    blue=lambda x,y:(96,112,176)
    a,e=layout('Tokimeki',small(24),59.5,53.6,6.5,.2,{'To':-4,'ki':-.5,'im':.3},.86);b,e2=layout('MEMORIAL',caps(33),51,101.5,10.3,.2,{'RI':.3,'IA':-1.8,'AL':-1.2,'ME':.3},.875)
    b.append([(51,101.5)]+[(51-21*t,101.5+7.5*math.sin(t*math.pi*.62)-2.5*t) for t in [i/20 for i in range(1,21)]])   # tail of the first letter, as in the original
    print('Tokimeki ends at',(e+5)*1.6,'MEMORIAL at',e2*1.6)
    T=[(27,(140,190,242)),(36,(178,210,238)),(45,(200,220,236)),(57,(224,236,244))];M=[(66,(232,136,176)),(75,(238,150,183)),(86,(238,172,192)),(98,(239,192,208)),(110,(242,214,220))]
    return [(sw,lambda x,y:lerp(SC,x)),(tube(a,7.6),blue),(tube(a,3.9),lambda x,y:lerp(T,y)),(tube(b,10.4),blue),(tube(b,5.8),lambda x,y:lerp(M,y))]
LAY=layers()
def draw(size,ax,bx,ay,by,bg):
    """logo on picture bg; picture x = ax*title_x+bx, y = ay*title_y+by. Returns picture and coverage."""
    W,Ht=size;S=4;out=bg.convert('RGB');cov=Image.new('L',size,0)
    for m,c in LAY:
        q=m.filter(ImageFilter.BoxBlur(K/ay/S/2)).transform((W*S,Ht*S),Image.AFFINE,(K/1.6/ax/S,0,(.5/S-bx)/ax/1.6*K,0,K/ay/S,(.5/S-by)/ay*K),Image.BILINEAR).resize(size,Image.BOX)
        col=Image.new('RGB',size);p=col.load()
        for y in range(Ht):
            for x in range(W): p[x,y]=tuple(int(v+.5) for v in c((x+.5-bx)/ax,(y+.5-by)/ay))
        out.paste(col,(0,0),q);cov=ImageChops.lighter(cov,q)
    return out,cov
def zone(x,y):   # title-screen pixels that held the Japanese letters (not Substories, the 2, the (R), Dancing Summer Vacation)
    if 381<=x<394 and (100 if x>384 else 103)<=y<111: return False
    if x<279: return 20<=y<62 or 62<=y<(116 if x<88 else 109)
    return x<(398 if y<68 else 401) and 53<=y<92 or x<394 and 92<=y<109
K1,O1,O2=.9955,.5,-.5                              # Leaping School Festival's fit to Dancing Summer Vacation's logo, moved to this title screen
AX,BX,AY,BY=1.05058*K1,-14.4574*K1+O1,1.04156,-3.3734+O2
def stamp(n,bg):
    """version number from ../VERSION, right of the copyright line and in its colour"""
    m=words('v'+open(os.path.join(H,'../../VERSION')).read().strip(),7,1.15,.15);w,h=m.size;q=m.load();x0,y0=455,213
    assert x0+w<=500 and all(n[x,y]==bg for x in range(x0-4,x0+w+2) for y in range(y0-1,y0+h+1)),'no room for the version number'
    for y in range(h):
        for x in range(w): n[x0+x,y0+y]=tuple(round(b*(255-q[x,y])/255) for b in bg)
def title():
    T=Tim(bytearray(arcx.get('ZTITLE.TIM')));old=T.image();w,h=old.size;o=old.load();bg=o[5,5]
    im,cov=draw((w,h),AX,BX,AY,BY,Image.new('RGB',(w,h),bg));p=im.load();q=cov.load();new=old.copy();n=new.load();miss=0
    for y in range(h):
        for x in range(w):
            z=zone((x+.5-BX)/AX,(y+.5-BY)/AY) and not (x>=269 and y<58)
            if not z: miss+=q[x,y]>90 and o[x,y]==bg;continue
            n[x,y]=p[x,y]
    stamp(n,bg)
    write(T,old,new);print('pixels of the new logo outside the old one:',miss);os.makedirs(OUT,exist_ok=True);open(OUT+'ZTITLE.TIM','wb').write(T.b)
if __name__=='__main__': title()
