# area title cards (256x192 textures)
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from xtsd import *
from PIL import ImageDraw, ImageFont
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIF=os.path.join(ROOT,'SeoulHangangM.ttf')
CARDS={  # file: (lines, subtitle)
 1451:(['수렵저택 · 앞뜰'],'HUNTING MANSION : FORECOURT'),
 1452:(['수렵저택 · 저택 안'],'HUNTING MANSION : INTERIOR'),
 1453:(['구시가지 · 13번가'],'OLD TOWN : 13TH STREET'),
 1454:(['구시가지 · 지하수로'],'OLD TOWN : SEWERS'),
 1455:(['산타 세실리아 역'],'SANTA CECILIA STATION'),
 1456:(['무장열차','어빙'],'ARMORED TRAIN IRVING'),
 1457:(['신시가지'],'NEW TOWN'),
 1458:(['암흑성','오귀스트'],'DARK CASTLE AUGUSTE'),
 1459:(['별삼킴 파일론'],'PLANET EATER PYLON'),
 1470:(['실험탑 반베리'],'VAMBERY LAB TOWER'),
 1669:(['속박의 문'],'GATE OF BINDING'),
}
for k in list(CARDS):
    if 1451<=k<=1459: CARDS[k+60]=CARDS[k]
CARDS[1530]=CARDS[1470]; CARDS[1422]=CARDS[1669]

def band_rows(a):
    # rows where text band: detect text pixels = bright pixels in central columns
    lum=a[...,:3].mean(2)
    return lum
def make(fid,b):
    im,e,(S,T,fmt)=decode(b)
    a=np.asarray(im.convert('RGBA')).astype(np.int32).copy()
    lum=a[:192,250,:3].mean(1)
    light=[y for y in range(192) if lum[y]>110]
    # group
    groups=[];
    for y in light:
        if groups and y-groups[-1][-1]<=2: groups[-1].append(y)
        else: groups.append([y])
    groups=[g for g in groups if len(g)>=2]
    top=groups[0][-1]+1; bot=groups[-1][0]
    y0,y1=top,bot
    seg=a[y0:y1,1:255,:3]; L=seg.mean(2)
    br=seg[L>=np.percentile(L,99)].mean(0)
    for y in range(y0,y1):
        l=a[y,0,:3]; r=a[y,255,:3]
        for x in range(1,255):
            t=x/255; a[y,x,:3]=(l*(1-t)+r*t).astype(int)
    img=Image.fromarray(a.astype(np.uint8),'RGBA')
    d=ImageDraw.Draw(img)
    lines,sub=CARDS[fid]
    big=22 if len(lines)==1 else 19
    f=ImageFont.truetype(SERIF,big); fs=ImageFont.truetype(SERIF,8)
    lh=big+3
    total=lh*len(lines)+11
    yc=(y0+y1)//2 - total//2 - 2
    col=tuple(int(x) for x in br)
    for i,l in enumerate(lines):
        w=d.textlength(l,font=f)
        d.text(((256-w)/2,yc+i*lh),l,font=f,fill=col+(255,))
    s='- '+sub+' -'; w=d.textlength(s,font=fs)
    d.text(((256-w)/2,yc+lh*len(lines)+2),s,font=fs,fill=col+(255,))
    return img
if __name__=='__main__':
    for fid in CARDS:
        b=open(f'fd/{fid:04d}.bin','rb').read()
        img=make(fid,b)
        nb=encode_into(b,img)
        open(f'gfx/{fid:04d}.bin','wb').write(nb)
        im2,_,_=decode(nb); im2.crop((0,0,256,192)).save(f'shots/k{fid}.png')
    print('ok')
