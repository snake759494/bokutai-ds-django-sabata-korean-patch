import struct,numpy as np
def load(path):
    b=bytearray(open(path,'rb').read())
    H=list(struct.unpack_from('<12I',b,0))
    return b,H
def tile(b,H,t):
    st=H[7]; a=np.frombuffer(bytes(b[st+t*32:st+t*32+32]),np.uint8)
    return np.stack([a&15,a>>4],-1).reshape(8,8)
def meta(b,H,m):
    mp=H[8]; out=np.zeros((16,16),np.int32)
    for k,(ox,oy) in enumerate(((0,0),(8,0),(0,8),(8,8))):
        e=struct.unpack_from('<H',b,mp+(m*4+k)*2)[0]; t=e&0x3ff
        px=tile(b,H,t) if t<H[3] else np.zeros((8,8),np.int32)
        if e&0x400: px=px[:,::-1]
        if e&0x800: px=px[::-1]
        out[oy:oy+8,ox:ox+8]=px
    return out

def screens(b,H):
    n=H[2]; out=[]
    for s in range(n):
        w,h,_,off,chk=struct.unpack_from('<5I',b,0x2c+s*20)
        out.append((w,h,H[9]+off))
    return out
def render_screen(b,H,s):
    w,h,off=screens(b,H)[s]
    img=np.zeros((h*16,w*16),np.int32)
    for my in range(h):
        for mx in range(w):
            m=struct.unpack_from('<H',b,off+(my*w+mx)*2)[0]
            img[my*16:my*16+16,mx*16:mx*16+16]=meta(b,H,m)
    return img
