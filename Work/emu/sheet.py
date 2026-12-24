import sys
from PIL import Image
o,c,*f=sys.argv[1:];c=int(c);im=[Image.open(x).convert('RGB').resize((640,480),0) for x in f]
s=Image.new('RGB',(640*c,480*-(-len(im)//c)))
for i,m in enumerate(im): s.paste(m,(640*(i%c),480*(i//c)))
s.save(o)
