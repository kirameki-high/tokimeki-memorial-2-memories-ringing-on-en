"""bgsheet.py: dump DATA.ARC pictures to pics/src and make contact sheets in pics/sheets. bgsheet.py REGEX COLUMNS WIDTH OUTPREFIX [PERSHEET]"""
import sys,re,os,struct
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import arcx;from tmlr import render
from PIL import Image,ImageDraw
def tim(b):
    f=struct.unpack('<I',b[4:8])[0];assert b[0]==16 and f&8,f;n,cx,cy,cw,ch=struct.unpack('<IHHHH',b[8:20]);pal=struct.unpack('<%dH'%(cw*ch),b[20:20+cw*ch*2]);p=8+n
    n,x,y,w,h=struct.unpack('<IHHHH',b[p:p+12]);d=b[p+12:];k=2 if f&7==1 else 4;W=w*k
    if k==4: d=bytes(v for q in d[:w*2*h] for v in(q&15,q>>4))
    im=Image.frombytes('P',(W,h),d[:W*h]);im.putpalette([v for c in pal[:256] for v in((c&31)*255//31,(c>>5&31)*255//31,(c>>10&31)*255//31)]);return im
def pic(n):
    b=arcx.get(n)
    if n.endswith('TIM'): return tim(b).convert('RGB')
    from tmlr import parse
    L=parse(b)[2];r=render(b,[l[0] for l in L if l[0]=='base'] or [L[0][0]]);return r.convert('RGB')
if __name__=='__main__':
    R,c,w,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];per=int(sys.argv[5]) if len(sys.argv)>5 else 40;N=sorted(k for k in arcx.E if re.match(R,k));print(len(N))
    os.makedirs(H+'/../pics/sheets',exist_ok=True)
    for s in range(0,len(N),per):
        G=N[s:s+per];h=w*3//4;S=Image.new('RGB',(c*w,(len(G)+c-1)//c*(h+12)));d=ImageDraw.Draw(S)
        for i,n in enumerate(G):
            try: im=pic(n)
            except Exception as e: print(n,repr(e)[:80]);continue
            S.paste(im.resize((w,h),Image.LANCZOS),(i%c*w,i//c*(h+12)+12));d.text((i%c*w+2,i//c*(h+12)),n+' %dx%d'%im.size,fill=(255,255,0))
        S.save(f'{H}/../pics/sheets/{o}{s//per}.png')
