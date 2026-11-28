import sys,struct; sys.path.insert(0,'tools')
from arc2d import *
from PIL import ImageDraw
def chunk_img(e,scale=2):
    n,nt,fo,to,ps=parts(e)
    rows=[]
    H=0;W=0
    tiles_img=[]
    for k,(c,off) in enumerate(ps):
        t0=off>>5
        w=c if c<=8 else 8
        h=(c+w-1)//w
        a=np.zeros((h*8,w*8),np.uint8)
        for i in range(c):
            a[(i//w)*8:(i//w)*8+8,(i%w)*8:(i%w)*8+8]=tile(e,to,t0+i)
        tiles_img.append(a)
    # layout in grid
    cols=8; cw=72; ch=24
    img=Image.new('L',(cols*cw,((len(tiles_img)+cols-1)//cols)*ch),128)
    d=ImageDraw.Draw(img)
    for k,a in enumerate(tiles_img):
        x=(k%cols)*cw; y=(k//cols)*ch
        im=Image.fromarray(255-(a*17).astype(np.uint8))
        img.paste(im,(x,y+6)); d.text((x,y-1),str(k),fill=0)
    return img.resize((img.size[0]*scale,img.size[1]*scale),Image.NEAREST)
if __name__=='__main__':
    b=open('fd/0002.bin','rb').read(); E=entries(b)
    for i in map(int,sys.argv[1:]):
        c,s,o=E[i]; chunk_img(b[o:o+s]).save(f'shots/ch{i}.png')
