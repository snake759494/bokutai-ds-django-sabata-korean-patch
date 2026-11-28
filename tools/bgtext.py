import sys,os,collections
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def redraw(vram,cb,sb,tx0,ty0,tx1,ty1,fdfile,text,size=12,fontfile='NanumSquareNeo-dEb.ttf',idx=None,fill=None,outfile=None):
    W=(tx1-tx0)*8; H=(ty1-ty0)*8
    img=np.zeros((H,W),np.int32); ents={}
    for ty in range(ty0,ty1):
        for tx in range(tx0,tx1):
            e=vram[sb+(ty*32+tx)*2]|vram[sb+(ty*32+tx)*2+1]<<8; t=e&0x3ff
            ents[(tx,ty)]=e
            blk=vram[cb+t*32:cb+t*32+32]; a=np.frombuffer(blk,np.uint8)
            px=np.stack([a&15,a>>4],1).reshape(8,8)
            if e&0x400: px=px[:,::-1]
            if e&0x800: px=px[::-1]
            img[(ty-ty0)*8:(ty-ty0)*8+8,(tx-tx0)*8:(tx-tx0)*8+8]=px
    cnt=collections.Counter(img.ravel().tolist()).most_common()
    bg=fill if fill is not None else cnt[0][0]
    txt=idx if idx is not None else [c for c,_ in cnt[1:4]]
    new=img.copy(); new[np.isin(new,txt)]=bg
    S=4; f=ImageFont.truetype(os.path.join(ROOT,fontfile),size*S)
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    tw=d.textlength(text,font=f); bb=d.textbbox((0,0),text,font=f)
    d.text(((W*S-tw)/2,(H*S-(bb[3]-bb[1]))/2-bb[1]),text,font=f,fill=255)
    m=np.asarray(im.resize((W,H),Image.BOX),np.float32)/255
    new[m>0.15]=txt[-1]; new[m>0.4]=txt[1] if len(txt)>1 else txt[0]; new[m>0.66]=txt[0]
    data=bytearray(open(fdfile,'rb').read()); miss=0
    for (tx,ty),e in ents.items():
        t=e&0x3ff; old=vram[cb+t*32:cb+t*32+32]
        px=new[(ty-ty0)*8:(ty-ty0)*8+8,(tx-tx0)*8:(tx-tx0)*8+8].copy()
        if e&0x400: px=px[:,::-1]
        if e&0x800: px=px[::-1]
        p8=px.astype(np.uint8); nb=bytes((p8[:,0::2]|(p8[:,1::2]<<4)).ravel())
        if nb==old: continue
        c=data.count(old)
        if c!=1: miss+=1; continue
        i=data.find(old); data[i:i+32]=nb
    open(outfile or fdfile,'wb').write(bytes(data))
    return miss,cnt[:5]

def redraw_place(vram,cb,sb,tx0,ty0,tx1,ty1,data,parts,size=12,fontfile='NanumSquareNeo-dEb.ttf',idx=(1,2,3),bg=4):
    """parts: list of (text, x_px relative to region). data: bytearray of file (modified in place). orig tiles from vram."""
    W=(tx1-tx0)*8; H=(ty1-ty0)*8
    img=np.zeros((H,W),np.int32); ents={}
    for ty in range(ty0,ty1):
        for tx in range(tx0,tx1):
            e=vram[sb+(ty*32+tx)*2]|vram[sb+(ty*32+tx)*2+1]<<8; t=e&0x3ff
            ents[(tx,ty)]=e
            a=np.frombuffer(vram[cb+t*32:cb+t*32+32],np.uint8); px=np.stack([a&15,a>>4],1).reshape(8,8)
            if e&0x400: px=px[:,::-1]
            if e&0x800: px=px[::-1]
            img[(ty-ty0)*8:(ty-ty0)*8+8,(tx-tx0)*8:(tx-tx0)*8+8]=px
    new=img.copy(); new[np.isin(new,list(idx))]=bg
    S=4; f=ImageFont.truetype(os.path.join(ROOT,fontfile),size*S)
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    for text,x in parts:
        bb=d.textbbox((0,0),'가',font=f)
        d.text((x*S,(H*S-(bb[3]-bb[1]))/2-bb[1]),text,font=f,fill=255)
    m=np.asarray(im.resize((W,H),Image.BOX),np.float32)/255
    new[m>0.15]=idx[2]; new[m>0.4]=idx[1]; new[m>0.66]=idx[0]
    res=[]
    for (tx,ty),e in ents.items():
        t=e&0x3ff; old=vram[cb+t*32:cb+t*32+32]
        px=new[(ty-ty0)*8:(ty-ty0)*8+8,(tx-tx0)*8:(tx-tx0)*8+8].copy()
        if e&0x400: px=px[:,::-1]
        if e&0x800: px=px[::-1]
        p8=px.astype(np.uint8); nb=bytes((p8[:,0::2]|(p8[:,1::2]<<4)).ravel())
        res.append((old,nb))
    return res
def apply_edits(data,edits):
    """edits: list of (old,new) per tile; old must be unique in ORIGINAL data."""
    orig=bytes(data); done={}; conflict=0; miss=0
    for old,nb in edits:
        if old==nb: continue
        if orig.count(old)!=1: miss+=1; continue
        i=orig.find(old)
        if i in done and done[i]!=nb: conflict+=1
        done[i]=nb; data[i:i+32]=nb
    return miss,conflict
