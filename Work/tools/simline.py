"""simline.py: run the patched line function in a small R3000 interpreter (with load-delay checks) and draw what it uploads.
usage: simline.py BIOS EXE OUT.png"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import textpatch
M=0xffffffff
def sx(v,b): return (v^1<<b-1)-(1<<b-1)
class CPU:
    def __init__(s,exe,bios):
        s.m=bytearray(0x200000);d=exe[0x800:];s.m[0x38000:0x38000+len(d)]=d
        s.bios=bios;s.r=[0]*32;s.r[28]=0x8008f2a4;s.r[29]=0x801fff00;s.v=Image.new('L',(1024*4,512));s.up=0;s.n=0
    def rd(s,a,n):
        if a>=0xbfc00000: a-=0xbfc00000;return int.from_bytes(s.bios[a:a+n],'little')
        assert 0x80010000<=a<0x80200000 and a%n==0,hex(a);a&=0x1fffff;return int.from_bytes(s.m[a:a+n],'little')
    def wr(s,a,n,v):
        assert 0x80010000<=a<0x80012000 or 0x8008f000<=a<0x80200000 and a%n==0,hex(a);a&=0x1fffff;s.m[a:a+n]=(v&(1<<8*n)-1).to_bytes(n,'little')
    def hook(s,pc):
        r=s.r
        if pc==0x8007a8a4: return True
        if pc==0x8007ab50:
            x,y,w,h=[s.rd(r[4]+i,2) for i in(0,2,4,6)];s.up+=1
            for j in range(h):
                for i in range(w*4):
                    b=s.rd(r[5]+j*w*2+i//2,1);s.v.putpixel((x*4+i,y+j),(b>>4*(i&1)&15)*255)
        elif pc==0x80080d08:
            def z(a): 
                o=b''
                while len(o)<r[6]:
                    c=s.rd(a+len(o),1);o+=bytes([c])
                    if not c:break
                return o
            r[2]=int(z(r[4])!=z(r[5]))
        elif pc==0x800830b8: r[2]=s.krom(r[4])
        elif pc==0x80048680: s.voice=getattr(s,'voice',0)+1
        else: return False
        for i in list(range(5,16))+[24,25]: r[i]=0xdeadbeef   # callee may clobber these
        if pc!=0x800830b8 and pc!=0x80080d08: r[2]=0xdeadbeef
        return True
    def krom(s,c):
        # non-kanji and level 1 kanji pictures, 30 bytes each, by row offset
        hi,lo=c>>8,c&255
        if not(0x81<=hi<=0x9f and 0x40<=lo<=0xfc and lo!=0x7f): return M
        lin=(hi-0x81)*188+lo-0x40-(lo>0x7f);ku,ten=lin//94+1,lin%94+1
        t=KU.get(ku)
        if t is None:
            if 16<=ku<=47: return 0xbfc69d68+30*((ku-16)*94+ten-1)
            return M
        for a,b,o in t:
            if a<=ten<=b: return 0xbfc66000+30*(o+ten-a)
        return M
    def call(s,pc,a0=0,a1=0):
        r=s.r;r[4],r[5],r[31]=a0,a1,0x1000;keep=r[16:24]+r[28:31];npc=pc+4;pend=None
        while pc!=0x1000:
            if s.hook(pc): pc=r[31];npc=pc+4;pend=None;continue
            x=s.rd(pc,4);o=x>>26;S,T,D,h=x>>21&31,x>>16&31,x>>11&31,x>>6&31;i=x&0xffff;I=sx(i,16);nn=npc+4;ld=None;s.n+=1
            use={S,T} if o==0 or o in(4,5) or o>=40 else {S}
            if o in(2,3,15): use=set()
            assert pend is None or pend not in use or x==0,('load delay',hex(pc))
            if o==0:
                f=x&63
                if f==0:r[D]=r[T]<<h&M
                elif f==2:r[D]=r[T]>>h
                elif f==4:r[D]=r[T]<<(r[S]&31)&M
                elif f==6:r[D]=r[T]>>(r[S]&31)
                elif f==8:nn=r[S]
                elif f==33:r[D]=r[S]+r[T]&M
                elif f==35:r[D]=r[S]-r[T]&M
                elif f==36:r[D]=r[S]&r[T]
                elif f==37:r[D]=r[S]|r[T]
                elif f==42:r[D]=int(sx(r[S],32)<sx(r[T],32))
                else:raise Exception((hex(pc),f))
            elif o in(2,3):
                nn=0x80000000|(x&0x3ffffff)<<2
                if o==3:r[31]=pc+8
            elif o==1: nn=npc+I*4 if (r[S]>>31==0)==bool(T) else nn
            elif o==4: nn=npc+I*4 if r[S]==r[T] else nn
            elif o==5: nn=npc+I*4 if r[S]!=r[T] else nn
            elif o==6: nn=npc+I*4 if sx(r[S],32)<=0 else nn
            elif o==7: nn=npc+I*4 if sx(r[S],32)>0 else nn
            elif o==9:r[T]=r[S]+I&M
            elif o==10:r[T]=int(sx(r[S],32)<I)
            elif o==11:r[T]=int(r[S]<I&M)
            elif o==12:r[T]=r[S]&i
            elif o==13:r[T]=r[S]|i
            elif o==15:r[T]=i<<16
            elif o in(32,33,35,36,37):
                n={32:1,33:2,35:4,36:1,37:2}[o];v=s.rd(r[S]+I&M,n);r[T]=sx(v,8*n)&M if o<35 else v;ld=T
            elif o in(40,41,43):s.wr(r[S]+I&M,{40:1,41:2,43:4}[o],r[T])
            else:raise Exception((hex(pc),o))
            r[0]=0;pend=ld;pc,npc=npc,nn
        assert keep==r[16:24]+r[28:31],'saved registers lost'
    def put(s,a,b): s.m[a&0x1fffff:(a&0x1fffff)+len(b)]=b
KU={1:[(1,94,0)],2:[(1,14,94),(26,33,108),(42,48,116),(60,74,123),(82,89,138),(94,94,146)],3:[(16,25,147),(33,58,157),(65,90,183)],4:[(1,83,209)],5:[(1,86,292)],6:[(1,24,378),(33,56,402)],7:[(1,33,426),(49,81,459)],8:[(1,32,492)]}
def run(bios,exe,line,rows,name='健二',nick='けんちゃん',cols=28):
    c=CPU(exe,bios);g=0x8008f2a4;c.wr(g+104,2,cols);c.wr(0x8008ff0c,4,0x80010000);c.put(0x80010000+4220,name.encode('cp932')+b'\0');c.wr(g+3220,4,0x80011000);c.wr(g+3272,4,0x80011001);c.put(0x80011000,b'\5'+nick.encode('cp932')+b'\0');c.wr(0x8008f2b0,4,0x80011100);c.wr(0x80011100,4,0);c.put(g+160,'赤い鳥'.encode('cp932')+b'\0')
    for k,t in enumerate(rows):
        c.put(0x80092640+256*k,t.encode('cp932')+b'\0');c.call(line,k,1)
    return c
if __name__=='__main__':
    bios=open(sys.argv[1],'rb').read();exe,lab=textpatch.patch(open(sys.argv[2],'rb').read())
    T=['主人公「Oh, the phone.','　　　…誰からだろう？ Who could it be?','(I wonder who that is calling me at this hour...?)',
       '%e, wait! ０１２ 100% abc {|}~ zZ','','The quick brown fox jumps over the lazy dog, and then it keeps going on',
       '主人公','x %x y','WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW']
    c=run(bios,exe,lab['line'],T);print('voice',c.voice,'uploads',c.up,'instructions',c.n)
    assert c.up==28*len(T)
    c.v.crop((2560,0,2560+448,16*len(T))).resize((448*2,16*len(T)*3),Image.NEAREST).save(sys.argv[3])
    # the glyph function must match the original exactly
    o=open(sys.argv[2],'rb').read();A=CPU(o,bios);B=CPU(exe,bios);n=0
    for ch in 'あア亜一寿美幸０１Ａ「…？　※鐡纊':
        q=ch.encode('cp932')
        for z in(A,B):z.put(0x80190000,q+b'\0');z.put(0x80191000,b'\x55'*128);z.call(0x80042318,0x80190000,0x80191000)
        assert A.m[0x191000:0x191080]==B.m[0x191000:0x191080],ch;n+=1
    print('glyph function identical for',n)
