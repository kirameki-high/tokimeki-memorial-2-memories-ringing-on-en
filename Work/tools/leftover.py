"""leftover.py BUILD_TRACK1.bin: Japanese strings still in a build's MAIN.EXE, with the code that uses them"""
import sys,os,re,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iso import Disc
d=Disc(sys.argv[1]);l,s=next((l,s) for p,l,s,_ in d.walk() if p=='MAIN.EXE');b=d.read(l,s)[0x800:];B=0x80038000;GP=0x8008f2a4
w=struct.unpack('<%dI'%(len(b)//4),b[:len(b)//4*4]);R={};hi={}
for i,x in enumerate(w):
    a=B+i*4;o,s_,t=x>>26,x>>21&31,x>>16&31;im=((x&0xffff)^0x8000)-0x8000
    if B<=x<B+len(b): R.setdefault(x,[]).append('ptr%x'%a)
    if o==15: hi[t]=(x&0xffff)<<16
    elif o==9 and s_==28: R.setdefault(GP+im,[]).append('gp%x'%a)
    elif o==9 and s_ in hi: R.setdefault(hi[s_]+im,[]).append('%x'%a)
for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\xfc]|[\x20-\x7e\n]){2,}\0',b):
    a=m.start()+B
    if 0x80040000<=a<0x80088000: continue
    try: t=m.group()[:-1].decode('cp932')
    except: continue
    if re.search('[ぁ-んァ-ヶ一-龥]',t): print('%x'%a,len(m.group())-1,t.replace('\n','\\n'),'|',' '.join(R.get(a,[])[:4]))
