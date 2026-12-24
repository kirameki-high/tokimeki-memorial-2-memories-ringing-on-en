"""build_test1.py ORIGINAL_TRACK1 COPY_TRACK1: one same-length English line in SSTART.BIN of the COPY, then compare the two."""
import sys,os
from iso import Disc
from xasector import fix
src,dst=sys.argv[1:3];assert not os.path.samefile(src,dst)
d=Disc(src);lba,size=[(l,s) for p,l,s,_ in d.walk() if p=='BIN/SSTART.BIN'][0];ov=d.read(lba,size)
old='（…ちょっと、早かったかな？）'.encode('cp932');new=b'(Am I a bit too early?)'
assert len(new)<=len(old) and ov.count(old+b'\0')==1
o=ov.index(old+b'\0');s=lba+o//2048;p=24+o%2048;assert p+len(old)<=2072
raw=bytearray(d.raw(s));assert fix(raw)==bytes(raw);raw[p:p+len(old)]=new.ljust(len(old),b'\0')
with open(dst,'r+b') as f:f.seek(s*2352);f.write(fix(raw))
a=open(src,'rb');b=open(dst,'rb');bad=[];n=0
while x:=a.read(2352*4096):
    y=b.read(2352*4096)
    if x!=y:bad+=[n+i for i in range(len(x)//2352) if x[i*2352:i*2352+2352]!=y[i*2352:i*2352+2352]]
    n+=4096
print('sectors that differ',bad,'expected',[s]);assert bad==[s]
print('reads back:',Disc(dst).read(lba,size)[o:].split(b'\0')[0])
