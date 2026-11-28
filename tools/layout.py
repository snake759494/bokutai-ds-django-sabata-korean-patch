import struct,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from arc2d import entries
SH={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
_A={}
def archive(an):
    if an not in _A:
        b=open(f'fd/{an}.bin','rb').read(); _A[an]=(b,entries(b))
    return _A[an]
def part_data(ref):
    chunk=((ref>>16)&0x3fff)+1; pi=ref&0xffff
    an='0002' if ref&0x40000000 else '0001'
    b,E=archive(an)
    c,s,off=E[chunk]
    n,nt,fo,to=struct.unpack_from('<4I',b,off)
    cnt,po=struct.unpack_from('<HH',b,off+fo+pi*4)
    return b[off+to+po:off+to+po+cnt*32], (an,chunk,pi,off+to+po,cnt)
def parse(b):
    ne=struct.unpack_from('<H',b,2)[0]
    eo,co,ro=struct.unpack_from('<3I',b,0x0c)
    elems=[]
    offs=[struct.unpack_from('<I',b,eo+i*16+12)[0] for i in range(ne)]
    for i in range(ne):
        h=struct.unpack_from('<I',b,eo+i*16)[0]
        st=offs[i]; en=offs[i+1] if i+1<ne else ro-co
        cells=[]
        for c in range(st,en,12):
            a,x,y,n,r=struct.unpack_from('<HhhHI',b,co+c)
            cells.append(dict(pos=co+c,attr=a,x=x,y=y,n=n,ref=r))
        elems.append(dict(i=i,hash=h,cells=cells))
    return elems,ro
def render(b,elem,ro):
    tiles=[]
    xs=[];ys=[]
    for c in elem['cells']:
        code=(c['attr']>>4)&15
        w,h=SH.get((code&3,code>>2),(8,8)); c['w'],c['h']=w,h
        xs+=[c['x'],c['x']+w]; ys+=[c['y'],c['y']+h]
    if not xs: return None
    X0,Y0=min(xs),min(ys); W=max(xs)-X0; H=max(ys)-Y0
    if W>512 or H>512 or W<=0: return None
    img=np.zeros((H,W),np.uint8)
    for c in reversed(elem['cells']):
        data=b''
        for k in range(c['n']):
            ref=struct.unpack_from('<I',b,ro+c['ref']+4*k)[0]
            try: d,_=part_data(ref)
            except Exception: d=b''
            data+=d
        tw=c['w']//8
        for t in range(min(len(data)//32,(c['w']//8)*(c['h']//8))):
            a=np.frombuffer(data[t*32:t*32+32],np.uint8); px=np.stack([a&15,a>>4],1).reshape(8,8)
            X=c['x']-X0+(t%tw)*8; Y=c['y']-Y0+(t//tw)*8
            reg=img[Y:Y+8,X:X+8]; reg[px>0]=px[px>0]
    return img,(X0,Y0)
