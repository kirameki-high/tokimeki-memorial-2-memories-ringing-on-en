"""subtitles.py MOVIE FRAMES.f32 FIRST OUT.f32: draw the lines of subs.tsv for MOVIE into decoded frames (288x208, 15 a second). White, black edge, 1 or 2 lines at the bottom. Letter shapes from subs_text.py. Needs numpy."""
import sys,json,numpy as np
W,H=288,208;mv,src,first,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
A=np.fromfile(src,'f4').reshape(-1,W*H*3//2);J=json.load(open(sys.argv[5]+'.json'));M=np.fromfile(sys.argv[5]+'.raw','u1').reshape(-1,2,H,W)/255.
for k,(m,a,b) in enumerate(J):
    if m!=mv: continue
    fill,edge=M[k];h=lambda z:z.reshape(H//2,2,W//2,2).mean((1,3)).ravel()
    for t in range(max(int(round(a*15)),first),min(int(round(b*15)),first+len(A))):
        f=A[t-first];f[:W*H]=f[:W*H]*(1-edge.ravel())+14*edge.ravel();f[:W*H]=f[:W*H]*(1-fill.ravel())+235*fill.ravel()
        for c in(W*H,W*H*5//4): f[c:c+W*H//4]=f[c:c+W*H//4]*(1-h(edge))+128*h(edge)
A.tofile(out)
