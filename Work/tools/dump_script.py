"""dump_script.py > script_jp.tsv : every text call in the scene overlays. voice = clips started by 800440d8 (a0) since the last button wait 80042c2c."""
import struct,os,cfg
from multiprocessing import Pool
FN={cfg.LINE:'line',cfg.CHOICE:'choice',cfg.CHOICE_LAST:'choice_last'}
def arg(w,i,r=4,back=8):
    hi=v=None
    for y in list(w[max(0,i-back):i])+[w[min(i+1,len(w)-1)]]:
        if y>>26==15 and y>>16&31==r:hi=(y&0xffff)<<16
        elif y>>26==9 and y>>16&31==r and y>>21&31==r and hi is not None:v=hi+((y&0xffff)^0x8000)-0x8000
        elif y==(r<<11|0x21):v=0
    return v
def one(f):
    b=open(f,'rb').read();n=len(b)//4;w=struct.unpack('<%dI'%n,b[:n*4]);voice='';spk='';o=[];nm=os.path.basename(f)
    for i,x in enumerate(w):
        if x>>26!=3:continue
        t=0x80000000|(x&0x3ffffff)<<2
        if t==cfg.WAIT:voice=spk=''
        if t==cfg.VOICE:
            q=arg(w,i)
            if q and 0<=q-cfg.OB<len(b):voice=b[q-cfg.OB:].split(b'\0')[0].decode('cp932','replace')
        k=FN.get(t)
        if not k:continue
        if k=='choice_last':continue                       # here it takes no text
        v=arg(w,i)
        if v is None:o.append((nm,f'{i*4:x}',k,'UNRESOLVED','','','',''));continue
        if v==0:continue
        if 0<=v-cfg.OB<len(b):
            s=b[v-cfg.OB:].split(b'\0')[0];j=s.decode('cp932','replace')
            if k=='line' and '「' in j[:9]:spk=j.split('「')[0].strip('\u3000')
            elif k=='line' and j[:1]=='（':spk='(narration)'
            o.append((nm,f'{i*4:x}',k,f'{v-cfg.OB:x}',str(len(s)),voice,spk if k=='line' else '',j))
        else:o.append((nm,f'{i*4:x}',k,'UNRESOLVED','','','',hex(v)))
    return o
if __name__=='__main__':
    print('file\tcode_off\tkind\tstr_off\tbytes\tvoice\tspeaker\tjp')
    with Pool(6) as p:
        for o in p.imap(one,cfg.overlays()):
            for r in o:print('\t'.join(r))
