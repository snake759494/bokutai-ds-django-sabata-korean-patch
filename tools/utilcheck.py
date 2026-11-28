import sys,json,struct,re,os; sys.path.insert(0,os.path.dirname(__file__))
import utilpatch as U, ndspy.lz10
nb=open('gfx_util.bin','rb').read(); names,files,fat=U.unpack(nb)
f=ndspy.lz10.decompress(files[names['msg/lc_m.NFTR.l']])
codes=U.nftr_codes(f); secs=dict(U.nftr_parse(f)); hd=secs[b'HDWC']
def adv(c):
    i=codes.get(ord(c)); return hd[16+i*3+2] if i is not None else 12
def w(line): return sum(adv(c) for c in line)
b=open('util.bin','rb').read(); names0,files0,_=U.unpack(b)
jb=ndspy.lz10.decompress(files0[names0['msg/jap.bmg.l']])
jp=[U.units_text(u) for u in U.bmg_read(jb)[4]]
ko=json.load(open('tr/util_ko.json',encoding='utf-8'))
bad=0
for i,(j,k) in enumerate(zip(jp,ko)):
    jl=re.sub(r'\{[0-9a-f]+\}','',j).split('\n'); kl=k.split('\n')
    jm=max(w(l) for l in jl); lim=min(max(jm,150)+4,200)
    for l in kl:
        if w(l)>lim: print(i,lim,w(l),repr(l)); bad+=1
    if len(kl)>max(len(jl),1)+0 and len(kl)>4: print(i,'lines',len(jl),len(kl))
print('bad',bad)
