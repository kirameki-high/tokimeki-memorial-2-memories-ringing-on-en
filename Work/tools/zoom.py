"""zoom.py OUT SCALE NAME:x0,y0,x1,y1 ...   crops with a ruler every 10 pixels. +NAME takes the redrawn picture from pics/out"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from PIL import Image,ImageDraw
from bgsheet import pic,tim
import arcx
def find(n):
    f=next(n+e for e in('.TIM','.TML') if n+e in arcx.E);return f
o,k,*J=sys.argv[1:];k=int(k);T=[]
for j in J:
    n,b=j.split(':');b=list(map(int,b.split(',')));f=find(n.lstrip('+'))
    if n[0]=='+':
        d=open(H+'/../pics/out/'+f,'rb').read();old=arcx.get;arcx.get=lambda _:d;im=pic(f);arcx.get=old
    else: im=pic(f)
    im=im.crop(b);w,h=im.size
    t=Image.new('RGB',(w*k+30,h*k+26),(60,60,60));t.paste(im.resize((w*k,h*k),0),(30,14));d=ImageDraw.Draw(t);d.text((2,1),n,fill=(255,255,0))
    for x in range((b[0]+9)//10*10,b[2],10): X=30+(x-b[0])*k;d.line((X,h*k+14,X,h*k+20),fill=(0,255,255));d.text((X-8,h*k+15),str(x),fill=(255,255,255))
    for y in range((b[1]+9)//10*10,b[3],10): Y=14+(y-b[1])*k;d.line((24,Y,30,Y),fill=(0,255,255));d.text((2,Y-5),str(y),fill=(255,255,255))
    T.append(t)
rows=[];r=[];w=0
for t in T:
    if w+t.width>1900 and r: rows.append(r);r=[];w=0
    r.append(t);w+=t.width+6
rows.append(r);h=sum(max(t.height for t in r)+6 for r in rows);s=Image.new('RGB',(max(sum(t.width+6 for t in r) for r in rows),h));y=0
for r in rows:
    x=0
    for t in r: s.paste(t,(x,y));x+=t.width+6
    y+=max(t.height for t in r)+6
s.save(o);print(s.size)
