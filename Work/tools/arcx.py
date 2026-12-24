"""arcx.py: DATA.ARC reader. entries() -> [(name,size,offset)], get(name) -> bytes (Disc 1; pictures are the same on both discs)."""
import struct,cfg
from iso import Disc
d=Disc(cfg.W+'/d1.bin');n=struct.unpack('<I',d.read(218,4))[0];t=d.read(218,4+n*24)
E={t[4+i*24:20+i*24].split(b'\0')[0].decode('ascii','replace'):struct.unpack('<II',t[20+i*24:28+i*24]) for i in range(n)}
def get(k): s,o=E[k];return d.read(218+o//2048,s)
