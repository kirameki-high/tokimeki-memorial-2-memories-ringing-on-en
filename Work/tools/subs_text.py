"""subs_text.py OUT: subtitle pictures from subs.tsv -> OUT.raw (white part, black edge) and OUT.json. PIL only."""
import sys,os,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=288,208;S=4;f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',13*S);J=[];o=open(sys.argv[1]+'.raw','wb')
for l in open(os.path.dirname(os.path.abspath(__file__))+'/subs.tsv',encoding='utf8'):
    if l[0]=='#' or not l.strip(): continue
    m,a,b,t=l.rstrip('\n').split('\t')[:4];L=t.split('|');im=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(im)
    for i,x in enumerate(L):
        w=d.textlength(x,font=f);assert w<=(W-24)*S,(x,w/S);d.text((W*S/2,(H-14-15*(len(L)-1-i))*S),x,font=f,fill=255,anchor='ms')
    e=im.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2));J.append((m,float(a),float(b)));o.write(im.resize((W,H),Image.BOX).tobytes()+e.resize((W,H),Image.BOX).tobytes())
json.dump(J,open(sys.argv[1]+'.json','w'))
