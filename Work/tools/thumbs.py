"""thumbs.py   album thumbnails (S_*.TIM, 160x75) of the event pictures signs.py changed, -> pics/out. Run after signs.py and logo.py.
Also ZNOWPRINT.TIM: the faded logo, from the title screen before and after logo.py."""
import os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from PIL import Image,ImageChops,ImageStat
import arcx
from pictures import Tim
from signs import OUT,write,names
src=lambda f:Tim(bytearray(arcx.get(f)));new=lambda f:Tim(bytearray(open(OUT+f,'rb').read()))
def save(f,pic):
    T=src(f);write(T,T.image(),pic);open(OUT+f,'wb').write(T.b)
def blend(old,a,b,t=10):      # old picture, with b where the big pictures differ
    d=ImageChops.difference(a,b).convert('L').point(lambda v:255 if v>t else 0);o=old.copy();o.paste(b,(0,0),d);return o
if __name__=='__main__':
    for n in [n for n in names() if n[:2]=='L_']:
        s='S_'+n[2:]+'.TIM';old=src(s).image();a=src(n+'.TIM').image().resize(old.size,Image.LANCZOS);b=new(n+'.TIM').image().resize(old.size,Image.LANCZOS)
        print(s,[round(v,1) for v in ImageStat.Stat(ImageChops.difference(old,a)).mean]);save(s,blend(old,a,b))
    p=src('ZNOWPRINT.TIM').image();t=src('ZTITLE.TIM').image();u=new('ZTITLE.TIM').image();box=(20,15,480,135);t=t.crop(box);u=u.crop(box)
    g=lambda i:ImageChops.invert(i.convert('L')).point(lambda v:255 if v>16 else 0)
    P=g(p).crop((6,6,152,68)).getbbox();T=g(t).getbbox();P=tuple(v+6 for v in P);w,h=P[2]-P[0],P[3]-P[1];print('faded logo at',P,'title logo',T)
    A=t.crop(T).resize((w,h),Image.LANCZOS);B=u.crop(T).resize((w,h),Image.LANCZOS);o=p.crop(P);bg=Image.new('RGB',A.size,p.getpixel(P[:2]))
    f=min((sum(ImageStat.Stat(ImageChops.difference(Image.blend(bg,A,k/40),o)).sum),k/40) for k in range(41))[1];print('strength',f)
    q=p.copy();q.paste(blend(o,Image.blend(bg,A,f),Image.blend(bg,B,f),3),P[:2]);save('ZNOWPRINT.TIM',q)
