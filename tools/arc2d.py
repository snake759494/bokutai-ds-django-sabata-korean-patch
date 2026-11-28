import struct
import numpy as np
from PIL import Image
def entries(b):
    n=struct.unpack_from('<H',b,2)[0]
    return [struct.unpack_from('<3I',b,4+e*12) for e in range(n)]
def parts(e):
    n,nt,fo,to=struct.unpack_from('<4I',e,0)
    out=[]
    for k in range(n):
        c,off=struct.unpack_from('<HH',e,fo+k*4)
        out.append((c,off))
    return n,nt,fo,to,out
def tile(e,to,t):
    d=e[to+t*32:to+t*32+32]
    a=np.frombuffer(d,np.uint8)
    return np.stack([a&15,a>>4],1).reshape(8,8)
GRAY=[0,40,80,120,160,200,230,255]*2
def render_part(e,to,c,off,w):
    # off in units of 0x20 bytes? off is byte offset>>?  use off*?  determine
    t0=off//0x20 if off%0x20==0 else off
    h=max(1,c//w)
    img=np.zeros((h*8,w*8),np.uint8)
    for i in range(c):
        img[(i//w)*8:(i//w)*8+8,(i%w)*8:(i%w)*8+8]=tile(e,to,t0+i)
    return img
