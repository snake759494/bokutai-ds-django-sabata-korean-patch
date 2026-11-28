# -*- coding: utf-8 -*-
import os,sys,collections; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np, unce, ubgedit as E
WORK=E.WORK
def run(src='util/char',dst='util_mod'):
    nce=open(os.path.join(WORK,src,'jbMain.nce'),'rb').read()
    p=os.path.join(WORK,dst,'jbObjMain.ncg')
    p=os.path.join(WORK,src,'jbObjMain.ncg')
    raw=bytearray(open(p,'rb').read())
    C=unce.cells(nce)
    T={17:'설정 삭제',19:'설정됨',25:'예',26:'예',27:'아니오',28:'아니오',29:'예',30:'예',31:'결정',32:'결정',33:'다음',34:'다음',
       35:'아니오',36:'아니오',37:'취소',38:'취소',39:'뒤로',40:'뒤로',41:'편집',42:'함',43:'안 함',44:'편집',48:'함',50:'설정 삭제',
       60:'취소',61:'결정',82:'함',83:'함',84:'안 함',85:'안 함',86:'미설정',87:'예',88:'예',89:'예',90:'예'}
    for i,text in T.items():
        t=unce.ncgtiles(bytes(raw)); img,o=unce.render(C[i],t); H,W=img.shape
        rows=[y for y in range(H) if (img[y]>0).sum()>W*0.5]; y0,y1=rows[0],rows[-1]+1
        ref=[collections.Counter(img[y,8:14].tolist()).most_common(1)[0][0] for y in range(H)]
        m=np.zeros((H,W),bool)
        for y in range(y0+2,y1-2): m[y]=(img[y]!=ref[y])&(img[y]>0)
        m[:,:6]=False; m[:,-6:]=False
        cols=np.nonzero(m.any(0))[0]; cl=[]
        for c in cols:
            if cl and c-cl[-1][1]<=3: cl[-1][1]=c
            else: cl.append([c,c])
        cl=[c for c in cl if c[1]-c[0]>3]
        icon = H==16
        if icon:
            if len(cl)>=2 and cl[0][1]-cl[0][0]<=15: ix1=cl[0][1]; tx1=cl[1][1]
            else: ix1=cl[0][0]+13; tx1=cl[0][1]
            rx0,rx1=ix1+2,max(tx1+2,ix1+40)
            ry0,ry1=y0+2,y1-2
            align='l'
        else:
            rx0,rx1=cl[0][0]-1,cl[-1][1]+2
            ry0,ry1=y0+3,y1-3
            align='c'
        if not icon:
            ref=list(ref)
            for y in range(ry0,ry1):
                row=img[y]; nz=np.nonzero(row>0)[0]
                lo,hi=nz.min()+3,nz.max()-3
                cand=[row[x] for x in range(lo,hi+1) if not (rx0-1<=x<=rx1+1)]
                if cand: ref[y]=collections.Counter(cand).most_common(1)[0][0]
        reg=img[ry0:ry1,rx0:rx1].copy()
        bgrow=np.array([ref[y] for y in range(ry0,ry1)])
        bgmap=np.repeat(bgrow[:,None],reg.shape[1],1)
        mask=(reg!=bgmap)
        vals=reg[mask]; bgv=int(np.median(bgrow))
        ink=int(max(set(vals.tolist()),key=lambda v:(abs(v-bgv),(vals==v).sum()))) if len(vals) else 1
        new=np.where(mask,bgmap,reg)
        mm=E.mask_text(rx1-rx0,ry1-ry0,text,size=11 if icon else (10 if (rx1-rx0)<30 else 11),align=align,x=1)
        val=np.rint(bgmap+(ink-bgmap)*mm).astype(np.int32)
        new=np.where(mm>0.08,val,new)
        img[ry0:ry1,rx0:rx1]=new
        # write back
        X0,Y0=o
        for ob in C[i]:
            tw=ob['w']//8; base=ob['tile']*4
            for k in range(tw*(ob['h']//8)):
                tx=(k%tw)*8; ty=(k//tw)*8
                px=img[ob['y']-Y0+ty:ob['y']-Y0+ty+8, ob['x']-X0+tx:ob['x']-X0+tx+8].copy()
                if px.shape!=(8,8): continue
                if ob['hf']: px=px[:,::-1]
                if ob['vf']: px=px[::-1]
                old=t[base+k]
                # keep transparent pixels where original was transparent
                px=np.where(old==0,0,px) if True else px
                raw[(base+k)*32:(base+k)*32+32]=E.pxt(px)
    os.makedirs(os.path.join(WORK,dst),exist_ok=True)
    open(os.path.join(WORK,dst,'jbObjMain.ncg'),'wb').write(bytes(raw))
if __name__=='__main__': run()
