import struct,pickle,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from arc2d import entries, parts
SH={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
_B=None; _IDX=None
def index():
    global _B,_IDX
    if _IDX is None:
        _IDX={}
        for an in ('0000','0001','0002'):
          _B=open(f'fd/{an}.bin','rb').read()
          for ci,(c,s,off) in enumerate(entries(_B)):
            e=_B[off:off+s]
            if len(e)<16: continue
            n,nt,fo,to=struct.unpack_from('<4I',e,0)
            if not(0<n<600 and fo==0x10 and to+nt*32<=len(e)): continue
            for pi in range(n):
                cnt,po=struct.unpack_from('<HH',e,fo+pi*4)
                seq=e[to+po:to+po+cnt*32]
                _IDX.setdefault(seq,[]).append((an,ci,off+to+po,cnt))
    return _IDX
def capture(emu,name,engine='B'):
    m=emu.memory.unsigned
    oam=bytes(m[0x07000400:0x07000800]) if engine=='B' else bytes(m[0x07000000:0x07000400])
    vram=bytes(m[0x06600000:0x06620000]) if engine=='B' else bytes(m[0x06400000:0x06440000])
    pal=bytes(m[0x05000600:0x05000800]) if engine=='B' else bytes(m[0x05000200:0x05000400])
    idx=index(); sprites=[]
    for k in range(128):
        a0,a1,a2=struct.unpack_from('<3H',oam,k*8)
        if (a0>>8)&3==2 or (a0>>10)&3==3: continue
        y=a0&0xff; x=a1&0x1ff
        if x>=256: x-=512
        if y>=192: continue
        w,h=SH[(a0>>14,a1>>14)]; tile=a2&0x3ff; nt=w*h//64
        seq=vram[tile*32:(tile+nt)*32]
        src=idx.get(seq)
        sprites.append(dict(k=k,x=x,y=y,w=w,h=h,tile=tile,pal=a2>>12,hf=bool(a1&0x1000) and not (a0&0x100),vf=bool(a1&0x2000) and not (a0&0x100),rot=bool(a0&0x100),seq=seq,src=src))
    emu.screenshot().save(f'caps/{name}.png')
    pickle.dump(dict(sprites=sprites,pal=pal),open(f'caps/{name}.pkl','wb'))
    return sprites
