"""Redraw Japanese sprite labels captured at runtime.
spec: list of dict(cap=name, rect=(x0,y0,x1,y1), text=..., size=.., font=..)"""
import struct,pickle,sys,os,collections
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARCH={}
def arch(an):
    if an not in ARCH: ARCH[an]=bytearray(open(f'fd/{an}.bin','rb').read())
    return ARCH[an]
# tile locator over chunk tile areas
_T=None
def tindex():
    global _T
    if _T is None:
        from arc2d import entries
        _T=collections.defaultdict(list)
        for an in ('0000','0001','0002'):
            b=arch(an)
            for ci,(c,s,off) in enumerate(entries(bytes(b[:4+12*struct.unpack_from('<H',b,2)[0]]))):
                if s<16 or off+16>len(b): continue
                n,nt,fo,to=struct.unpack_from('<4I',b,off)
                if not(0<n<600 and fo==0x10 and to+nt*32<=s): continue
                for t in range(nt):
                    p=off+to+t*32; _T[bytes(b[p:p+32])].append((an,p))
    return _T
def tile_px(d):
    a=np.frombuffer(d,np.uint8); return np.stack([a&15,a>>4],1).reshape(8,8)
def px_tile(p):
    p=p.astype(np.uint8).reshape(8,4,2); return (p[...,0]|(p[...,1]<<4)).tobytes()
def compose(cap,rect,only_src=True):
    D=pickle.load(open(f'caps/{cap}.pkl','rb'))
    x0,y0,x1,y1=rect
    canvas=np.zeros((y1-y0,x1-x0),np.int32)-1
    owners=[]  # (sprite, tile index t, screen x,y of tile)
    for s in reversed(D['sprites']):
        if s['rot']: continue
        if only_src and not s['src']:
            T=tindex(); ok=0
            for t in range(len(s['seq'])//32):
                blk=s['seq'][t*32:t*32+32]
                if len(set(blk))>2 and 0<len(T.get(blk,[]))<=4: ok+=1
            if ok==0: continue
        if not(s['x']>=x0 and s['y']>=y0 and s['x']+s['w']<=x1 and s['y']+s['h']<=y1): continue
        tw=s['w']//8
        for t in range(len(s['seq'])//32):
            tx=(t%tw)*8; ty=(t//tw)*8
            if s['hf']: tx=s['w']-8-tx
            if s['vf']: ty=s['h']-8-ty
            px=tile_px(s['seq'][t*32:t*32+32])
            if s['hf']: px=px[:,::-1]
            if s['vf']: px=px[::-1]
            X=s['x']+tx-x0; Y=s['y']+ty-y0
            reg=canvas[Y:Y+8,X:X+8]; m=px>0; reg[m]=px[m]; reg[(reg<0)]=0
            owners.append((s,t,X,Y))
    canvas[canvas<0]=0
    return canvas,owners,D['pal'],D['sprites']
def palrgb(pal,p):
    return [((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8) for v in struct.unpack_from('<16H',pal,p*32)]
def redraw(spec):
    T=tindex()
    canvas,owners,pal,_=compose(spec['cap'],spec['rect'])
    H,W=canvas.shape
    cnt=collections.Counter(canvas[canvas>0].ravel().tolist())
    if not cnt: return None
    # text main color = most common nonzero; outline = second
    order=[c for c,_ in cnt.most_common()]
    main=spec.get('main',order[0]); outl=spec.get('outline',order[1] if len(order)>1 else None)
    new=np.zeros_like(canvas)
    if spec.get('keep'):
        new=canvas.copy(); new[np.isin(canvas,spec['erase'])]=0
    if spec.get('keep_bg'):
        new=canvas.copy(); new[np.isin(canvas,spec['erase'])]=spec.get('bgidx',0)
    S=1 if spec.get('pixel') else 4
    fp=spec.get('font','NanumSquareNeo-dEb.ttf'); fp=os.path.join(ROOT,'work','fonts',fp) if fp.startswith('Galmuri') else os.path.join(ROOT,fp)
    font=ImageFont.truetype(fp,spec.get('size',12)*S)
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    tw=d.textlength(spec['text'],font=font); bb=d.textbbox((0,0),spec['text'],font=font)
    al=spec.get('align','c')
    x=(W*S-tw)/2 if al=='c' else (2*S if al=='l' else W*S-tw-2*S)
    x+=spec.get('dx',0)*S
    y=(H*S-(bb[3]-bb[1]))/2-bb[1]+spec.get('dy',0)*S
    d.text((x,y),spec['text'],font=font,fill=255)
    m=np.asarray(im.resize((W,H),Image.BOX),np.float32)/255
    if 'levels' in spec:
        for th,ix in sorted(spec['levels']):
            new[m>th]=ix
    else:
        body=m>spec.get('thr',0.45)
        if outl is not None and spec.get('outline_on',True):
            from scipy.ndimage import binary_dilation
            ring=binary_dilation(body,iterations=1)&~body
            new[ring]=outl
        new[body]=main
    # write back tiles
    changed=0; missing=0
    for s,t,X,Y in owners:
        px=new[Y:Y+8,X:X+8].copy()
        if s['hf']: px=px[:,::-1]
        if s['vf']: px=px[::-1]
        old=s['seq'][t*32:t*32+32]; nd=px_tile(px)
        if nd==old: continue
        locs=T.get(old,[])
        if not locs or len(locs)>spec.get('maxdup',4):
            missing+=1; continue
        for an,p in locs: arch(an)[p:p+32]=nd
        changed+=1
    return changed,missing,new
def save():
    for an,b in ARCH.items():
        open(f'gfx2_{an}.bin','wb').write(b)
