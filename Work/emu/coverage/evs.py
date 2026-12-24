"""evs.py: for each scene, the voice-name numbers (byte 80013000) its %e lines ask for -> emu/coverage/evs.txt"""
import struct,glob,os,collections
W=os.path.dirname(os.path.abspath(__file__))+'/../..';B=0x800d4000
rows=collections.defaultdict(list)
for l in open(W+'/../translations/script_en.tsv',encoding='utf8').read().split('\n')[1:]:
    if l and '%e' in l.split('\t')[3]: f,o,k,e,j=l.split('\t');rows[f[:-4]].append((int(o,16),e))
out=open(W+'/emu/coverage/evs.txt','w')
for nm,r in sorted(rows.items()):
    b=open(glob.glob(f'{W}/x1/BIN*/{nm}.BIN')[0],'rb').read();w=struct.unpack('<%dI'%(len(b)//4),b[:len(b)//4*4]);S=collections.Counter()
    for o,e in r:
        i=o//4;v=None
        for q in range(i,i-14,-1):
            if w[q]>>26==5 and w[q-1]>>16==0x2402: v=w[q-1]&0xffff;break
        S[v]+=1
        print(nm,'%x'%o,v,e)
    print(nm,*[k for k in S if k is not None],file=out)
