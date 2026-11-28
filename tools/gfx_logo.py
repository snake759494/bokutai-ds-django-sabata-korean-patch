import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from xtsd import *
from PIL import ImageDraw, ImageFont, ImageFilter, ImageChops
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HEAVY=os.path.join(ROOT,'NanumSquareNeo-eHv.ttf')
def logo(text,w,h,shear=0.25,grad=((255,240,90),(255,140,20),(220,30,20)),inner=(255,255,255),outer=(40,0,0),sw=2):
    S=4; W,H=w*S,h*S
    # fit font
    size=int(H*0.75)
    while True:
        f=ImageFont.truetype(HEAVY,size)
        bb=ImageDraw.Draw(Image.new('L',(1,1))).textbbox((0,0),text,font=f)
        if bb[2]-bb[0]+H*shear<=W-6*S*sw and bb[3]-bb[1]<=H-6*S*sw or size<8: break
        size-=2
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    tx=(W-(bb[2]-bb[0]))//2-bb[0]-int(H*shear/2); ty=(H-(bb[3]-bb[1]))//2-bb[1]
    d.text((tx,ty),text,font=f,fill=255)
    m=m.transform(m.size,Image.AFFINE,(1,shear,-shear*H/2,0,1,0),Image.BICUBIC)
    o1=m.filter(ImageFilter.MaxFilter(2*sw*S//2*2+1))
    o2=o1.filter(ImageFilter.MaxFilter(2*S+1))
    # gradient
    g=np.zeros((H,W,3),np.float32)
    ys=np.linspace(0,1,H)[:,None]
    c0,c1,c2=[np.array(c,np.float32) for c in grad]
    top=ys<0.5
    g[:]=np.where(top[...,None], c0+(c1-c0)*(ys*2)[...,None], c1+(c2-c1)*((ys-0.5)*2)[...,None])
    out=np.zeros((H,W,4),np.float32)
    A2=np.asarray(o2,np.float32)[...,None]/255; A1=np.asarray(o1,np.float32)[...,None]/255; A0=np.asarray(m,np.float32)[...,None]/255
    col=np.array(outer,np.float32)*np.ones((H,W,3))
    col=col*(1-A1)+np.array(inner,np.float32)*A1
    col=col*(1-A0)+g*A0
    out[...,:3]=col; out[...,3]=A2[...,0]*255
    im=Image.fromarray(out.astype(np.uint8),'RGBA').resize((w,h),Image.LANCZOS)
    return im
def paste_logo(fid,text,box,bgfill=None,erase=None,**kw):
    b=open(f'fd/{fid:04d}.bin','rb').read(); im,e,_=decode(b)
    im=im.copy()
    if erase:
        x0,y0,x1,y1=erase; d=ImageDraw.Draw(im)
        d.rectangle((x0,y0,x1-1,y1-1),fill=bgfill)
        a=np.asarray(im).copy()
        reg=a[y0:y1+6,x1:x1+30]
        r,g,bb=reg[...,0].astype(int),reg[...,1].astype(int),reg[...,2].astype(int)
        warm=(r>150)&(g>90)&(bb<120)
        wx=np.arange(reg.shape[1])[None,:]<10
        warm|=wx&(r>170)&(g>170)
        reg[warm]=bgfill
        a[y0:y1+6,x1:x1+30]=reg
        im=Image.fromarray(a,'RGBA')
    x0,y0,x1,y1=box
    lg=logo(text,x1-x0,y1-y0,**kw)
    im.alpha_composite(lg,(x0,y0))
    nb=encode_into(b,im)
    open(f'gfx/{fid:04d}.bin','wb').write(nb)
    return decode(nb)[0]
def promo(fid,text,lines=None,**kw):
    b=open(f'fd/{fid:04d}.bin','rb').read(); im,e,_=decode(b)
    im=Image.new('RGBA',im.size,(0,0,0,0))
    W,H=e['w'],e['h']
    ls=lines or [text]; lh=H//len(ls)
    for i,l in enumerate(ls):
        lg=logo(l,W,lh,**kw); im.alpha_composite(lg,(0,i*lh))
    nb=encode_into(b,im); open(f'gfx/{fid:04d}.bin','wb').write(nb); return decode(nb)[0]
def erase_ruby(fid,rects,fill):
    b=open(f'gfx/{fid:04d}.bin','rb').read() if os.path.exists(f'gfx/{fid:04d}.bin') else open(f'fd/{fid:04d}.bin','rb').read()
    im,e,_=decode(b); d=ImageDraw.Draw(im)
    for r in rects: d.rectangle(r,fill=fill)
    nb=encode_into(b,im); open(f'gfx/{fid:04d}.bin','wb').write(nb); return decode(nb)[0]
def fill_ruby(fid,rects):
    b=open(f'fd/{fid:04d}.bin','rb').read(); im,e,_=decode(b)
    a=np.asarray(im).copy(); op=a[a[...,3]>200][:,:3]
    from collections import Counter
    c=Counter(map(tuple,op)).most_common(1)[0][0]
    for x0,y0,x1,y1 in rects:
        reg=a[y0:y1,x0:x1]; m=reg[...,3]>100; reg[m,:3]=c; a[y0:y1,x0:x1]=reg
    nb=encode_into(b,Image.fromarray(a,'RGBA')); open(f'gfx/{fid:04d}.bin','wb').write(nb); return decode(nb)[0]
def run_all():
    res=[]
    res.append(paste_logo(1692,'우리들의 태양',(0,0,228,51),bgfill=(0,0,0,0),erase=(0,0,256,64)))
    res.append(paste_logo(1693,'우리들의 태양',(0,0,228,51),bgfill=(0,0,0,0),erase=(0,0,256,64)))
    res.append(paste_logo(1688,'우리들의 태양',(2,40,178,98),bgfill=(0,0,0,255),erase=(2,38,160,101)))
    res.append(erase_ruby(1688,[(66,113,86,119),(130,113,150,119)],(0,0,0,255)))
    for f in (1930,1931): res.append(fill_ruby(f,[(13,13,31,17),(80,13,96,17)]))
    for f in (1928,1929):
        res.append(paste_logo(f,'우리들의 태양',(0,6,172,66),bgfill=(255,255,255,255),erase=(0,0,158,72)))
    blue=dict(grad=((255,255,255),(255,255,255),(255,255,255)),inner=(30,40,160),outer=(255,255,255),shear=0)
    yel=dict(grad=((255,250,120),(255,220,0),(240,160,0)),inner=(20,30,140),outer=(255,255,255),shear=0)
    red=dict(grad=((255,230,80),(250,120,20),(200,20,10)),inner=(90,20,0),outer=(255,240,200),shear=0)
    res.append(promo(1485,'코로코로 코믹에서',**blue))
    res.append(promo(1486,'',lines=['인기 게임','베스트 1에'],**yel))
    res.append(promo(1811,'',lines=['FLASH 광고를','실을 수 있습니다!'],**yel))
    res.append(promo(1817,'게임계 최초의 시도는',**dict(yel,shear=0.15)))
    res.append(promo(1818,'화제성도 충분!!',**dict(yel,shear=0.15)))
    res.append(promo(1822,'',lines=['우리들의 태양','DS'],**red))
    res.append(promo(1823,'',lines=['2006년 7월','발매 예정!!'],**red))
    res.append(promo(1826,'우리들의 태양',**dict(red,shear=0.25)))
    for f in (1696,1697,1698): res.append(behind(f))
    return res
if __name__=='__main__':
    res=run_all()
    W=Image.new('RGBA',(512,1200),(60,60,60,255)); x=y=0
    for im in res:
        c=im.getbbox() or (0,0,1,1); im=im.crop((0,0,c[2],c[3]))
        if y+im.size[1]>1200: x+=256;y=0
        W.alpha_composite(im,(x,y)); y+=im.size[1]+2
    W.save('shots/logo_all.png')

def behind(fid,dx=15,dy=65):
    L=np.asarray(decode(open('fd/1692.bin','rb').read())[0]).astype(int)[:51,:228]
    b=open(f'fd/{fid:04d}.bin','rb').read(); im,e,_=decode(b)
    C=np.asarray(im).astype(int).copy()
    bg=C[2,253].copy()
    ys,xs=np.nonzero(L[...,3]>100); Y=ys+dy; X=xs+dx
    d=np.abs(C[Y,X,:3]-L[ys,xs,:3]).sum(1)
    Lc=L[ys,xs,:3]; white=(Lc.sum(1)>600)|(Lc.sum(1)<200)|((Lc.max(1)-Lc.min(1))<60)
    m1=(d<70)&~white
    E=np.zeros(C.shape[:2],bool); E[Y[m1],X[m1]]=True
    from scipy.ndimage import binary_dilation
    near=binary_dilation(E,iterations=2)
    m2=(d<70)&white&near[Y,X]
    m=m1|m2
    C[Y[m],X[m]]=bg
    K=np.asarray(logo('우리들의 태양',228,51)).astype(float)
    reg=C[dy:dy+51,dx:dx+228].astype(float)
    t=(np.abs(reg-bg).sum(2)<8)
    a=K[...,3:4]/255
    blend=K[...,:3]*a+reg[...,:3]*(1-a)
    reg[t,:3]=blend[t]
    C[dy:dy+51,dx:dx+228]=reg.astype(int)
    nb=encode_into(b,Image.fromarray(C.astype(np.uint8),'RGBA')); open(f'gfx/{fid:04d}.bin','wb').write(nb); return decode(nb)[0]
