"""tmlsheets.py: contact sheets of every TML in DATA.ARC -> pics/tml_NN.png"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
import arcx,tmlr,timsheets
from multiprocessing import Pool
def f(k):
    try:
        im=tmlr.render(arcx.get(k),size=(320,240)).convert('RGB');return k[:-4],im
    except Exception as e:print(k,repr(e));return None
if __name__=='__main__':
    with Pool(6) as p:L=[x for x in p.map(f,[k for k in arcx.E if k.endswith('.TML')],8) if x]
    print(len(L));timsheets.sheet(L,'pics/tml',20,100,78)
