import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from layout import *
from PIL import Image, ImageDraw
def gallery(f,out,maxh=1400,scale=1):
    b=open(f'fd/{f}.bin','rb').read(); el,ro=parse(b)
    ims=[]
    for e in el:
        try: r=render(b,e,ro)
        except Exception: r=None
        if r: ims.append((e['i'],r[0]))
    Wd=640; y=0; x=0; rowh=0
    page=Image.new('L',(Wd,6000),70); d=ImageDraw.Draw(page)
    for i,a in ims:
        im=Image.fromarray(np.where(a>0,255-a.astype(np.uint8)*15,40).astype(np.uint8)).convert('L')
        if scale!=1: im=im.resize((im.size[0]*scale,im.size[1]*scale),Image.NEAREST)
        if im.size[0]>Wd: im=im.crop((0,0,Wd,im.size[1]))
        if x+im.size[0]+4>Wd: x=0; y+=rowh+12; rowh=0
        d.text((x,y),str(i),fill=255); page.paste(im,(x,y+10)); x+=im.size[0]+6; rowh=max(rowh,im.size[1])
    page=page.crop((0,0,Wd,min(6000,y+rowh+14)))
    page.save(out); return page.size
if __name__=='__main__':
    for f in sys.argv[1:]: print(f,gallery(f,f'lay/{f}.png'))
