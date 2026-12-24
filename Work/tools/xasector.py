"""Rebuild EDC/ECC for PS1 MODE2/2352 sectors. fix(raw2352)->raw2352. Self-test: xasector.py IMAGE (read-only)."""
import struct,sys
T=[]
for i in range(256):
    e=i
    for _ in range(8): e=e>>1^(0xD8018001 if e&1 else 0)
    T.append(e)
F=[(i<<1)^(0x11D if i&0x80 else 0) for i in range(256)];B=[0]*256
for i in range(256):B[i^F[i]]=i
def edc(b):
    e=0
    for x in b:e=e>>8^T[(e^x)&255]
    return struct.pack('<I',e)
def ecc(b,mj,mn,mult,inc):
    n=mj*mn;o=bytearray(mj*2)
    for m in range(mj):
        i=(m>>1)*mult+(m&1);a=c=0
        for _ in range(mn):
            t=b[i];i+=inc
            if i>=n:i-=n
            a=F[a^t];c^=t
        a=B[F[a]^c];o[m]=a;o[m+mj]=a^c
    return o
def fix(r):
    r=bytearray(r)
    if r[18]&0x20:                       # Form 2 (XA audio etc.): EDC only, 0 is allowed
        r[2348:2352]=edc(r[16:2348]);return bytes(r)
    r[2072:2076]=edc(r[16:2072]);h=bytes(r[12:16]);r[12:16]=b'\0'*4   # ECC is computed with a zeroed header
    r[2076:2248]=ecc(r[12:2076],86,24,2,86);r[2248:2352]=ecc(r[12:2248],52,43,86,88)
    r[12:16]=h;return bytes(r)
if __name__=='__main__':
    f=open(sys.argv[1],'rb');f.seek(0,2);n=f.tell()//2352;ok=bad=f2=z=0
    for l in range(16,n,max(1,n//400)):
        f.seek(l*2352);r=f.read(2352);g=fix(r)
        if r[18]&0x20:
            f2+=g==r;z+=g!=r and r[2348:]==b'\0'*4
        elif g==r:ok+=1
        else:bad+=1
    print('form1 match',ok,'form1 mismatch',bad,'form2 match',f2,'form2 zero-EDC',z)
