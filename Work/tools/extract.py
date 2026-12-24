"""extract.py IMAGE OUTDIR: copy files under 600 KB out of a Track 1 image (skips sound)."""
import sys,os
from iso import Disc
d=Disc(sys.argv[1])
for p,l,s,_ in d.walk():
    if s<600000 and 'SOUND_D' not in p and '..' not in p:
        q=os.path.join(sys.argv[2],p);os.makedirs(os.path.dirname(q),exist_ok=True)
        open(q,'wb').write(d.read(l,s))
