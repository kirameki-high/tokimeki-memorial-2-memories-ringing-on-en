"""putmov.py DISC.bin: write only the English movies into a copy of a build (emulator checks)"""
import sys,os;sys.path.insert(0,'tools')
from iso import Disc
from xasector import fix
p=sys.argv[1];assert 'movtest' in p;d=Disc(p);fs={a:(l,s) for a,l,s,_ in d.walk()};n=0
with open(p,'r+b') as f:
    for k in('OPEN.STR','A_PART.STR','B_PART.STR'):
        l,s=fs['MOV/'+k];r=open('mov/out/'+k,'rb').read()
        for i in range(s//2048):
            o=bytearray(d.raw(l+i));c=r[i*2352+24:i*2352+2072]
            if o[24:2072]!=c: assert not o[18]&32;o[24:2072]=c;f.seek((l+i)*2352);f.write(fix(o));n+=1
print(p,n,'sectors')
