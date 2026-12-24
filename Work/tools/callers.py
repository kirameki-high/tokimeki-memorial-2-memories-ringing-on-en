import struct,sys,cfg
b=open(cfg.X+'/MAIN.EXE','rb').read()[2048:];w=struct.unpack('<%dI'%(len(b)//4),b)
for t in sys.argv[1:]:
    t=int(t,16);r=[]
    for i,x in enumerate(w):
        if x>>26==3 and 0x80000000|(x&0x3ffffff)<<2==t:
            j=i
            while j and not(w[j]>>16==0x27bd and w[j]&0x8000): j-=1
            r.append(hex(cfg.EB+i*4)+' in '+hex(cfg.EB+j*4))
    print(hex(t),len(r),r[:14])
