import sys,os,pickle,struct
args=sys.argv[1:]; sys.argv=['x','../Bokura no Taiyou - Django & Sabata (Korean).nds']
sys.path.insert(0,os.path.dirname(__file__))
from emu import *
for st in args:
    load(st+'.dst'); run(10)
    m=emu.memory.unsigned
    r16=lambda a:m[a]|m[a+1]<<8
    r32=lambda a:r16(a)|r16(a+2)<<16
    D={}
    for eng,io,oam,bg,obj,pal,opal in (('A',0x04000000,0x07000000,0x06000000,0x06400000,0x05000000,0x05000200),('B',0x04001000,0x07000400,0x06200000,0x06600000,0x05000400,0x05000600)):
        D[eng]=dict(disp=r32(io),bgcnt=[r16(io+8+2*i) for i in range(4)],
            oam=bytes(m[oam:oam+0x400]),bg=bytes(m[bg:bg+(0x80000 if eng=='A' else 0x20000)]),
            obj=bytes(m[obj:obj+(0x40000 if eng=='A' else 0x20000)]),pal=bytes(m[pal:pal+0x200]),opal=bytes(m[opal:opal+0x200]))
    D['pow']=r32(0x04000304)
    pickle.dump(D,open(f'ucap_{st}.pkl','wb'))
