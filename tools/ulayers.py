import numpy as np,struct
def bgl(D,eng,i):
    c=D[eng]['bgcnt'][i]; cb=((c>>2)&15)*0x4000; sb=((c>>8)&31)*0x800; c8=(c>>7)&1
    v=D[eng]['bg']; img=np.zeros((192,256),np.int32); pal=np.zeros((192,256),np.int32); ents=np.zeros((24,32),np.int32)
    for ty in range(24):
        for tx in range(32):
            e=v[sb+(ty*32+tx)*2]|v[sb+(ty*32+tx)*2+1]<<8; ents[ty,tx]=e; t=e&0x3ff
            if c8: a=np.frombuffer(v[cb+t*64:cb+t*64+64],np.uint8).reshape(8,8).astype(np.int32)
            else:
                a=np.frombuffer(v[cb+t*32:cb+t*32+32],np.uint8); a=np.stack([a&15,a>>4],-1).reshape(8,8).astype(np.int32)
            if e&0x400: a=a[:,::-1]
            if e&0x800: a=a[::-1]
            img[ty*8:ty*8+8,tx*8:tx*8+8]=a; pal[ty*8:ty*8+8,tx*8:tx*8+8]=e>>12
    return img,pal,ents,cb,sb
SH={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def sprites(D,eng):
    o=D[eng]['oam']; out=[]
    bnd=32<<((D[eng]['disp']>>20)&3)
    for k in range(128):
        a0,a1,a2=struct.unpack_from('<3H',o,k*8)
        if (a0>>8)&3==2: continue
        y=a0&0xff; x=a1&0x1ff
        if x>=256: x-=512
        if y>=192: y-=256
        w,h=SH[(a0>>14,a1>>14)]
        out.append(dict(k=k,x=x,y=y,w=w,h=h,tile=a2&0x3ff,pal=a2>>12,hf=bool(a1&0x1000),vf=bool(a1&0x2000),rot=bool(a0&0x100),prio=(a2>>10)&3,c8=bool(a0&0x2000),ncgidx=(a2&0x3ff)*bnd//32))
    return out
def render_obj(D,eng):
    img=np.zeros((192,256),np.int32)-1; v=D[eng]['obj']
    for s in reversed(sprites(D,eng)):
        if s['rot']: continue
        tw=s['w']//8
        for t in range(tw*(s['h']//8)):
            idx=s['ncgidx']+t
            a=np.frombuffer(v[idx*32:idx*32+32],np.uint8); a=np.stack([a&15,a>>4],-1).reshape(8,8)
            tx=(t%tw)*8; ty=(t//tw)*8
            if s['hf']: tx=s['w']-8-tx; a=a[:,::-1]
            if s['vf']: ty=s['h']-8-ty; a=a[::-1]
            X=s['x']+tx; Y=s['y']+ty
            for yy in range(8):
                for xx in range(8):
                    if a[yy,xx] and 0<=Y+yy<192 and 0<=X+xx<256: img[Y+yy,X+xx]=a[yy,xx]
    return img
