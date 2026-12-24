"""filmtitle_masks.py OUT: letter shapes for the Godriller title (movie A_PART), 4x size, 1152x832, as raw bytes: top row, bottom row, VS (VS is centred in a 256x256 square). PIL only; filmtitle.py puts them in the movie."""
import sys
from PIL import Image,ImageDraw,ImageFont
F='/System/Library/Fonts/Supplemental/Impact.ttf'
def row(t,xl,xr,yt,yb,gap=10):
    f=ImageFont.truetype(F,300);cap=f.getbbox('H',anchor='ls');h=-cap[1];x=0;L=[]
    for c in t:
        if c==' ': x+=60;continue
        b=f.getbbox(c,anchor='ls');L.append((c,x-b[0]));x+=b[2]-b[0]+gap*3
    w=x-gap*3;im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for c,p in L: d.text((p,h),c,font=f,fill=255,anchor='ls')
    # envelope: columns of the flat text to curved top and bottom edges and slanted ends
    W,H=1152,832;px=im.load();o=Image.new('L',(W,H),0);q=o.load()
    for Y in range(H):
        for X in range(W):
            u=(X/4-xl(.5))/(xr(.5)-xl(.5))
            for _ in range(3):
                a,b=yt(u),yb(u);v=(Y/4-a)/(b-a);v_=min(1,max(0,v));u=(X/4-xl(v_))/(xr(v_)-xl(v_))
            if 0<=u<1 and 0<=v<1: q[X,Y]=px[int(u*w),int(v*h)]
    return o
top=row('GODRILLER',lambda v:51+4*v,lambda v:246+1*v,lambda u:55-15*(2*u-1)**2,lambda u:93.5+0*u)
bot=row('THREE EMPIRES',lambda v:53-15*v,lambda v:247+3*v,lambda u:99.5+0*u,lambda u:146+18*(2*u-1)**2)
vs=Image.new('L',(256,256),0);ImageDraw.Draw(vs).text((128,130),'VS',font=ImageFont.truetype(F,62),fill=255,anchor='mm');vs=vs.rotate(8,Image.BICUBIC)
open(sys.argv[1],'wb').write(top.tobytes()+bot.tobytes()+vs.tobytes())
