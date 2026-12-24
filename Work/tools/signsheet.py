"""signsheet.py OUT [NAME...]   the redrawn pictures side by side"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import arcx
from bgsheet import pic
from PIL import Image,ImageDraw
o,*n=sys.argv[1:];D=H+'/../pics/out/';F={f[:-4]:f for f in sorted(os.listdir(D))};n=n or list(F);C=3;s=Image.new('RGB',(1920,490*-(-len(n)//C)))
arcx.get=lambda f:open(D+f,'rb').read()
for i,k in enumerate(n):
    m=pic(F[k]).resize((636,470),Image.LANCZOS);x,y=i%C*640,i//C*490;s.paste(m,(x,y+18));ImageDraw.Draw(s).text((x+4,y+3),k,fill=(255,255,0))
s.save(o)
