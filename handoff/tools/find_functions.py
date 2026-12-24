"""find_functions.py DSV_GAME_FOLDER EXTRACTED_DIR OVERLAY_BASE_HEX
Finds this game's copies of the known Dancing Summer Vacation text functions in MAIN.EXE by comparing code shape,
then lists which functions the scene files hand strings to. EXTRACTED_DIR comes from extract.py. Matches under about 25/48 are noise."""
import struct,sys,glob,re,collections,os
H=sys.argv[1];XD=sys.argv[2].rstrip('/')+'/'
def words(b): n=len(b)//4;return struct.unpack('<%dI'%n,b[:n*4])
def norm(x):
    o=x>>26
    if o in(2,3): return o<<26
    if o==15 or o==9: return x&0xffff0000
    if o in(32,33,35,36,37,40,41,43): return x&0xffff0000
    return x
D=words(open(H+'/Work/x1/SLPM_865.49','rb').read()[0x800:]);DB=0x80010000
for g,base in((os.path.basename(XD[:-1]),int(sys.argv[3],16)),):
    R=XD;T=collections.defaultdict(list)
    e=open(R+'MAIN.EXE','rb').read();EB=struct.unpack_from('<I',e,0x18)[0];E=words(e[0x800:]);EN=[norm(x) for x in E]
    print('=====',g,'main base',hex(EB))
    for nm,a in dict(addline=0x8001c5dc,choice=0x8001c894,choice_last=0x8001c928,wait=0x80016748,voice=0x80017fd4,drawline=0x800160a0,glyph=0x80015e48,krom=0x8005bc08,title=0x80019700,title2=0x800198b4,phone=0x8001ac58,grid=0x80019a34).items():
        i=(a-DB)//4;pat=[norm(x) for x in D[i:i+48]];best=[]
        for j in range(len(EN)-48):
            if EN[j]==pat[0] or EN[j+1]==pat[1]:
                s=sum(p==q for p,q in zip(pat,EN[j:j+48]));best.append((s,j))
        best.sort(reverse=True);print(' ',nm,[(hex(EB+j*4),f'{s}/48') for s,j in best[:2]])
    ov=sorted(x for d in glob.glob(R+'BIN*') for x in glob.glob(d+'/*.BIN'));slack=[]
    for f in ov:
        b=open(f,'rb').read();w=words(b);n=len(w);slack.append(-len(b)%2048)
        for i,x in enumerate(w):
            if x>>26==3:
                t=0x80000000|(x&0x3ffffff)<<2;hi={};arg={}
                for y in list(w[max(0,i-8):i])+[w[min(i+1,n-1)]]:
                    if y>>26==15: hi[y>>16&31]=(y&0xffff)<<16
                    elif y>>26==9 and (y>>21&31) in hi:
                        v=(hi[y>>21&31]+((y&0xffff)^0x8000)-0x8000)&0xffffffff
                        if base<=v<base+len(b): arg[y>>16&31]=b[v-base:].split(b'\0')[0]
                for r in(4,5,6,7):
                    if r in arg: T[t,r-4].append((os.path.basename(f),arg[r]))
    for k,v in sorted(T.items(),key=lambda kv:-len(kv[1]))[:14]:
        print(' ',hex(k[0]),'a%d'%k[1],len(v),len({x[1] for x in v}),[x[1].decode('cp932','replace')[:30] for x in v[5:200:50]])
    print('  slack median',sorted(slack)[len(slack)//2],'largest overlay',max((os.path.getsize(f),f) for f in ov))
