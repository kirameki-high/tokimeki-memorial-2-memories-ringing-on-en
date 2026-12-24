"""makefont.py: rasterise Aileron (CC0, bundled with Pillow) into a proportional 1-bit font for the 512x240 screen.
Screen pixels are narrow (about 0.63:1), so letters are stretched sideways. ROWS rows starting at cell row TOP."""
from PIL import Image,ImageDraw,ImageFont
TOP,ROWS=2,13
S=16;CAP=10;STRETCH=1.22;TH=0.42
CH=[chr(c) for c in range(0x20,0x7b)]
def glyphs():
    f=ImageFont.load_default(200);b=f.getbbox('H',anchor='ls');size=200*CAP*S/(-b[1]);f=ImageFont.load_default(size)
    out={}
    for c in CH:
        adv=f.getlength(c)/S*STRETCH
        W=40*S;im=Image.new('L',(W,20*S),0);ImageDraw.Draw(im).text((4*S,14*S),c,font=f,fill=255,anchor='ls')
        im=im.resize((int(W*STRETCH),20*S),Image.LANCZOS).resize((int(W*STRETCH)//S,20),Image.BOX)
        px=im.load();rows=[[px[x,y]>=TH*255 for x in range(im.width)] for y in range(4,4+ROWS)]
        xs=[x for r in rows for x,v in enumerate(r) if v]
        if not xs: out[c]=(5,[0]*ROWS);continue
        x0,x1=min(xs),max(xs);w=x1-x0+1
        out[c]=(w+(2 if w<8 else 1)+(0),[sum(r[x0+i]<<(15-i) for i in range(w)) for r in rows])
    w,r=out['f'];out['f']=(7,[0b00111<<11]+r[1:])        # its hook sits above the cap line; draw it back in
    for c,(w,r) in list(out.items()): out[c]=(min(w,16),r)   # the renderer allows 16 at most
    return out
if __name__=='__main__':
    import sys
    g=glyphs();print(sum(1 for w,r in g.values() if any(x&255 for x in r)),'wide')
    L=['Hello! Sorry, did I keep you waiting?','Miyuki "Yeah, it\'s me, Miyuki! 0123456789','(I wonder who\'s calling...) MWmw@&%#/','ABCDEFGHIJKLMNOPQRSTUVWXYZ;:','abcdefghijklmnopqrstuvwxyz,.-+=<>[]']
    im=Image.new('L',(460,len(L)*20+4),0);
    for j,t in enumerate(L):
        x=4
        for c in t:
            w,r=g[c]
            for y,v in enumerate(r):
                for i in range(16):
                    if v>>(15-i)&1: im.putpixel((x+i,j*20+4+y),255)
            x+=w
        print(x-4,len(t))
    im.resize((int(460*1.9),(len(L)*20+4)*3),Image.NEAREST).save(sys.argv[1])
