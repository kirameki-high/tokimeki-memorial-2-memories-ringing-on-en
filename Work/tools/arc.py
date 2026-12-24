import struct,collections
from iso import Disc
def load(img='d1.bin',base=10311):
    d=Disc(img)
    n=struct.unpack('<I',d.read(base,4))[0]; t=d.read(base,4+n*24)
    return d,base,[(t[4+i*24:20+i*24].split(b'\0')[0].decode('ascii','replace'),)+struct.unpack('<II',t[20+i*24:28+i*24]) for i in range(n)]
def get(d,base,e,n=None): return d.read(base+e[2]//2048,min(e[1],n or e[1]))
if __name__=='__main__':
    d,base,E=load(); print(len(E),E[0],E[-1],max(e[2]+e[1] for e in E),'misaligned',sum(e[2]%2048>0 for e in E))
    c=collections.defaultdict(list)
    for e in E:c[e[0].split('.')[-1]].append(e)
    for k,v in c.items(): print(k,len(v),sum(x[1] for x in v),v[0],v[len(v)//2],v[-1],get(d,base,v[0],24).hex())
    print(collections.Counter(e[0].split('_')[0][:2] for e in c['BMP']).most_common(40))
    print([e for e in E if e[0].startswith('S_')])
