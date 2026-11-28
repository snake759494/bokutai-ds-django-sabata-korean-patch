import struct
import numpy as np
from PIL import Image
def parse(b):
    hs,ds,tot,ps,n=struct.unpack_from('<5I',b,4)
    ents=[]
    for k in range(n):
        h,w,hh,z,p=struct.unpack_from('<IHHII',b,0x18+k*16)
        # entry is 16 bytes: hash,w,h,zero? param
        ents.append(dict(hash=h,w=w,h=hh,param=p))
    return dict(hs=hs,ds=ds,tot=tot,ps=ps,n=n,ents=ents)
def bgr(c): return ((c&31)*255//31,((c>>5)&31)*255//31,((c>>10)&31)*255//31)
def decode(b,k=0):
    H=parse(b); e=H['ents'][k]; p=e['param']
    S=8<<((p>>20)&7); T=8<<((p>>23)&7); fmt=(p>>26)&7
    off=H['hs']+((p&0xffff)<<3)
    pal=b[H['tot']:H['tot']+H['ps']]
    pals=[struct.unpack_from('<H',pal,i)[0] for i in range(0,len(pal)-1,2)]
    bpp={1:8,2:2,3:4,4:8,6:8,7:16}.get(fmt)
    if bpp is None: return None
    n=S*T; raw=b[off:off+n*bpp//8]
    a=np.frombuffer(raw,np.uint8)
    if bpp==2: idx=np.stack([(a>>s)&3 for s in (0,2,4,6)],1).ravel()
    elif bpp==4: idx=np.stack([a&15,a>>4],1).ravel()
    else: idx=a.astype(np.int32)
    img=np.zeros((n,4),np.uint8)
    for i,c in enumerate(pals[:256]):
        m=None
        if fmt in (1,6):
            m=(idx&(31 if fmt==1 else 7))==i
        else: m=idx==i
        img[m,:3]=bgr(c); img[m,3]=255
    if fmt==1: img[:,3]=((idx>>5)*255//7)
    if fmt==6: img[:,3]=((idx>>3)*255//31)
    if fmt in (2,3,4): img[idx==0,3]=0
    if len(img)<n: return None
    return Image.fromarray(img[:S*T].reshape(T,S,4),'RGBA'), e, (S,T,fmt)

def palette(b):
    H=parse(b); pal=b[H['tot']:H['tot']+H['ps']]
    return np.array([bgr(struct.unpack_from('<H',pal,i)[0]) for i in range(0,len(pal)-1,2)],np.int32)

def encode_into(b, img, k=0):
    """img: RGBA PIL image of full texture size S x T. fmt 3/4 (palette), fmt 1 (A3I5). returns new bytes"""
    b=bytearray(b); H=parse(b); e=H['ents'][k]; p=e['param']
    S=8<<((p>>20)&7); T=8<<((p>>23)&7); fmt=(p>>26)&7; c0=(p>>29)&1
    off=H['hs']+((p&0xffff)<<3)
    pal=palette(bytes(b))
    a=np.asarray(img.convert('RGBA'),np.int32).reshape(-1,4)
    rgb=a[:,:3]; al=a[:,3]
    if fmt==1:
        cand=pal[:32]
    else:
        cand=pal[:16] if fmt==3 else pal[:256]
    start=1 if (c0 and fmt in (3,4)) else 0
    d=((rgb[:,None,:]-cand[None,start:,:])**2).sum(2)
    idx=d.argmin(1)+start
    if fmt in (3,4) and c0:
        idx[al<128]=0
    if fmt==1:
        aa=np.clip((al*7+127)//255,0,7)
        val=(aa<<5)|idx
        raw=val.astype(np.uint8).tobytes()
    elif fmt==4:
        raw=idx.astype(np.uint8).tobytes()
    elif fmt==3:
        q=idx.astype(np.uint8).reshape(-1,2); raw=(q[:,0]|(q[:,1]<<4)).astype(np.uint8).tobytes()
    b[off:off+len(raw)]=raw
    return bytes(b)
