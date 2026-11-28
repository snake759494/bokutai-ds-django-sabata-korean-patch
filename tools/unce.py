import struct,numpy as np
SH={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def cells(b):
    first_off=struct.unpack_from('<I',b,4)[0]
    n=first_off//8
    out=[]
    for i in range(n):
        cnt,fl,off=struct.unpack_from('<HHI',b,i*8)
        objs=[]
        for k in range(cnt):
            a0,a1,a2=struct.unpack_from('<3H',b,off+k*6)
            y=a0&0xff; y=y-256 if y>=128 else y
            x=a1&0x1ff; x=x-512 if x>=256 else x
            w,h=SH[(a0>>14,a1>>14)]
            objs.append(dict(x=x,y=y,w=w,h=h,tile=a2&0x3ff,pal=a2>>12,hf=bool(a1&0x1000),vf=bool(a1&0x2000),pos=off+k*6))
        out.append(objs)
    return out
def ncgtiles(b):
    a=np.frombuffer(b[:len(b)//32*32],np.uint8).reshape(-1,32); return np.stack([a&15,a>>4],-1).reshape(-1,8,8).astype(np.int32)
def render(objs,t,mul=4):
    xs=[o['x'] for o in objs]+[o['x']+o['w'] for o in objs]; ys=[o['y'] for o in objs]+[o['y']+o['h'] for o in objs]
    X0,Y0=min(xs),min(ys); img=np.zeros((max(ys)-Y0,max(xs)-X0),np.int32)
    for o in reversed(objs):
        tw=o['w']//8; base=o['tile']*mul
        for k in range(tw*(o['h']//8)):
            idx=base+k
            if idx>=len(t): continue
            a=t[idx]; tx=(k%tw)*8; ty=(k//tw)*8
            if o['hf']: a=a[:,::-1]; tx=o['w']-8-tx
            if o['vf']: a=a[::-1]; ty=o['h']-8-ty
            reg=img[o['y']-Y0+ty:o['y']-Y0+ty+8,o['x']-X0+tx:o['x']-X0+tx+8]; reg[a>0]=a[a>0]
    return img,(X0,Y0)
