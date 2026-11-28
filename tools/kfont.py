import numpy as np
from PIL import Image, ImageDraw, ImageFont
def render(ch, fontpath, size, yoff=0, xoff=0, thr=(0.18,0.45,0.75), boldx=False):
    S=4
    f=ImageFont.truetype(fontpath,size*S)
    im=Image.new('L',(16*S,16*S),0); d=ImageDraw.Draw(im)
    bb=d.textbbox((0,0),ch,font=f)
    w=bb[2]-bb[0]; h=bb[3]-bb[1]
    x=(16*S-w)//2-bb[0]+xoff*S
    asc,desc=f.getmetrics()
    y=(16*S - size*S)//2 - int(size*S*0.0) + yoff*S
    d.text((x,y),ch,font=f,fill=255)
    a=np.asarray(im,dtype=np.float32).reshape(16,S,16,S).mean(axis=(1,3))/255
    out=np.full((16,16),4,np.uint8)
    out[a>thr[0]]=3; out[a>thr[1]]=2; out[a>thr[2]]=1
    return out
def to_tiles(g):
    b=bytearray()
    for ty in (0,8):
        for tx in (0,8):
            for y in range(8):
                for x in range(0,8,2):
                    b.append(g[ty+y,tx+x] | g[ty+y,tx+x+1]<<4)
    return bytes(b)
