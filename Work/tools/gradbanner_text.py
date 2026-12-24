"""gradbanner_text.py OUT: the lettering for the graduation banner in OPEN.STR (320x371, the whole stretch the camera passes), 8-bit raw. PIL only; gradbanner.py puts it in the movie."""
import sys
from PIL import Image,ImageDraw,ImageFont
W,H=320,371;S=4;F='/System/Library/Fonts/Supplemental/Georgia Bold.ttf';o=Image.new('L',(W*S,H*S),0)
def down(t,x0,x1,y0,y1):             # turned clockwise, reads downwards, between x0-x1 and y0-y1
    f=ImageFont.truetype(F,300);b=f.getbbox(t,anchor='ls');c=f.getbbox('H',anchor='ls');im=Image.new('L',(b[2]-b[0],-c[1]+8),0);ImageDraw.Draw(im).text((-b[0],-c[1]+4),t,font=f,fill=255,anchor='ls')
    im=im.rotate(-90,expand=True).resize(((x1-x0)*S,(y1-y0)*S),Image.LANCZOS);o.paste(im,(int(x0*S),int(y0*S)),im)
down('GRADUATION',92,129,4,362);down('CEREMONY',46,80,20,346);down('SCHOOL',138,158,-76,82)
open(sys.argv[1],'wb').write(o.resize((W,H),Image.BOX).tobytes())
