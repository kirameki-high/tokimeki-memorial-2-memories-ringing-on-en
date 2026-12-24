"""sheetn.py OUT COLUMNS WIDTH IMAGES...   contact sheet at 4:3 with file names"""
import sys,os
from PIL import Image,ImageDraw
o,c,w,*f=sys.argv[1:];c=int(c);w=int(w);h=w*3//4;s=Image.new('RGB',(w*c,(h+11)*-(-len(f)//c)));d=ImageDraw.Draw(s)
for i,x in enumerate(f):
    X,Y=w*(i%c),(h+11)*(i//c);s.paste(Image.open(x).convert('RGB').resize((w,h),Image.LANCZOS),(X,Y+11));d.text((X+2,Y),os.path.basename(x)[:-4],fill=(255,255,0))
s.save(o)
