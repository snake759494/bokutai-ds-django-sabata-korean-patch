import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import labels as L
from layout import parse
import numpy as np
from PIL import Image, ImageDraw
PALC=[(0,0,0)]+[(255-i*15,255-i*15,255-i*15) for i in range(1,16)]
def view(f,elems,out,scale=2,cellsel=None):
    b=bytes(L.layout(f)); el,ro=parse(b)
    tiles=[]
    for ei in elems:
        e=el[ei]; cells=e['cells'] if cellsel is None else [e['cells'][k] for k in cellsel]
        if not cells: continue
        img,(X0,Y0,X1,Y1)=L.compose(b,ro,cells)
        a=np.zeros(img.shape+(3,),np.uint8)
        for i in range(16): a[img==i]=PALC[i] if i else (60,0,60)
        im=Image.fromarray(a).resize((img.shape[1]*scale,img.shape[0]*scale),Image.NEAREST)
        d=ImageDraw.Draw(im)
        for k,c in enumerate(cells):
            w,h=L.cell_wh(c); x=(c['x']-X0)*scale; y=(c['y']-Y0)*scale
            d.rectangle((x,y,x+w*scale-1,y+h*scale-1),outline=(255,0,0)); d.text((x+1,y+1),str(e['cells'].index(c)),fill=(255,255,0))
        tiles.append((ei,im,(X0,Y0)))
    W=1000; y=0; x=0; rh=0
    page=Image.new('RGB',(W,8000),(30,30,30)); d=ImageDraw.Draw(page)
    for ei,im,o in tiles:
        if im.size[0]>W: im=im.crop((0,0,W,im.size[1]))
        if x+im.size[0]>W: x=0; y+=rh+16; rh=0
        d.text((x,y),f'E{ei} @{o}',fill=(0,255,0)); page.paste(im,(x,y+12)); x+=im.size[0]+8; rh=max(rh,im.size[1]+12)
    page.crop((0,0,W,y+rh+16)).save(out)
if __name__=='__main__':
    f=sys.argv[1]; a,bb=int(sys.argv[2]),int(sys.argv[3])
    view(f,range(a,bb),sys.argv[4])
