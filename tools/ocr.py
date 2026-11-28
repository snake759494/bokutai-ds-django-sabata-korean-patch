import numpy as np
from PIL import Image, ImageDraw, ImageFont
b=open('fd/2165_0e76df84.bin','rb').read()
base=0x260c; nf=(len(b)-base)//0x80
def glyph(i):
    g=np.zeros((16,16))
    o=base+i*0x80
    for t,(ox,oy) in enumerate(((0,0),(8,0),(0,8),(8,8))):
        for y in range(8):
            for x in range(8):
                p=(b[o+t*32+y*4+x//2]>>((x&1)*4))&15
                g[oy+y,ox+x]= (4-p)/3.0 if p and p<4 else 0
    return g
def norm(a,S=20):
    ys,xs=np.nonzero(a>0.3)
    if len(ys)==0: return None
    c=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    h,w=c.shape
    im=Image.fromarray((c*255).astype(np.uint8))
    # keep aspect: pad to square
    m=max(h,w); sq=Image.new('L',(m,m)); sq.paste(im,((m-w)//2,(m-h)//2))
    v=np.asarray(sq.resize((S,S),Image.BILINEAR),dtype=np.float32)/255
    v=v-v.mean(); n=np.linalg.norm(v); return v/n if n else None, (h,w)
# candidates
cands=[]
for code in range(0x8140,0x9ffd):
    try: c=bytes([code>>8,code&0xff]).decode('cp932')
    except: continue
    cands.append(c)
for code in range(0xe040,0xeaa5):
    try: c=bytes([code>>8,code&0xff]).decode('cp932')
    except: continue
    cands.append(c)
cands=[c for c in dict.fromkeys(cands) if len(c)==1]
font=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',48)
cv=[];cc=[]
for c in cands:
    im=Image.new('L',(64,64)); ImageDraw.Draw(im).text((8,0),c,font=font,fill=255)
    a=np.asarray(im,dtype=np.float32)/255
    r=norm(a)
    if r and r[0] is not None: cv.append(r[0].ravel()); cc.append((c,r[1]))
CV=np.array(cv)
res=[]
for i in range(nf):
    r=norm(glyph(i))
    if not r or r[0] is None: res.append(('',0,'')); continue
    v,(h,w)=r
    s=CV@v.ravel()
    # aspect penalty
    asp=np.array([ (min(h,w)/max(h,w)) - (min(a,b2)/max(a,b2)) for _,(a,b2) in cc])
    s=s-0.3*np.abs(asp)
    top=np.argsort(-s)[:3]
    res.append((cc[top[0]][0],float(s[top[0]]),''.join(cc[k][0] for k in top)))
import json
json.dump(res,open('ocr.json','w',encoding='utf-8'),ensure_ascii=False)
print(''.join(r[0] or '□' for r in res[:400]))
