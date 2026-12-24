import sys,os,glob,struct
sys.path.insert(0,'handoff/tools')
from gfx import tim
out='Work/menus/x/tmlpng';os.makedirs(out,exist_ok=True)
for f in sorted(glob.glob('Work/menus/x/tml/'+sys.argv[1])):
    b=open(f,'rb').read();n=0;i=0;inf=[]
    while (i:=b.find(b'\x10\0\0\0',i))>=0:
        if i+8<len(b) and b[i+4:i+8] in(b'\x08\0\0\0',b'\x09\0\0\0',b'\x02\0\0\0'):
            try:
                im,q=tim(b[i:]);assert im.width*im.height>16
                im.save('%s/%s_%d.png'%(out,os.path.basename(f)[:-4],n));n+=1;inf.append((hex(i),)+q[:5])
            except Exception as e:pass
        i+=4
    print(os.path.basename(f),n,inf[:12])
