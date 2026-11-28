import sys
from PIL import Image
b=open(sys.argv[1],'rb').read()
nh=0x98; base=0x260c
nf=(len(b)-base)//0x80
cols=32
def tile(off,img,ox,oy):
    for y in range(8):
        for x in range(8):
            p=(b[off+y*4+x//2]>>((x&1)*4))&15
            img.putpixel((ox+x,oy+y),255-p*0 if p==4 else (p*60))
rows=(nf+cols-1)//cols
img=Image.new('L',(cols*18,rows*18),255)
for i in range(nf):
    o=base+i*0x80; ox=(i%cols)*18; oy=(i//cols)*18
    tile(o,img,ox,oy); tile(o+0x20,img,ox+8,oy); tile(o+0x40,img,ox,oy+8); tile(o+0x60,img,ox+8,oy+8)
img.save(sys.argv[2])
img2=Image.new('L',(cols*10,(nh//cols+1)*18),255)
for i in range(nh):
    o=0xc+i*0x40; ox=(i%cols)*10; oy=(i//cols)*18
    tile(o,img2,ox,oy); tile(o+0x20,img2,ox,oy+8)
img2.save(sys.argv[3])
print(nf)
