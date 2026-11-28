import numpy as np,struct,os
CH='util/char/'
def ncg(name):
    b=open(CH+name+'.ncg','rb').read(); a=np.frombuffer(b[:len(b)//32*32],np.uint8).reshape(-1,32)
    return np.stack([a&15,a>>4],-1).reshape(-1,8,8)
def nsc(name):
    b=open(CH+name+'.nsc','rb').read(); return list(struct.unpack_from('<%dH'%(len(b)//2),b))
PAIR={'Hl':'jbBgHl','2':'jbBgStep1','3':'jbBgStep2','4':'jbBgStep3','5':'jbBgOption','t':'jtBgMain'}
def pair(n):
    if n.startswith('jt'): return 'jtBgMain'
    if 'Hl' in n: return 'jbBgHl'
    if n=='jb3ListBack': return 'jbBgStep21'
    return {'2':'jbBgStep1','3':'jbBgStep2','4':'jbBgStep3','5':'jbBgOption'}[n[2]]
def render(n,g=None,off=0):
    t=ncg(g or pair(n)); m=nsc(n); W=32; H=len(m)//32
    img=np.zeros((H*8,256),np.int32)
    for i,e in enumerate(m):
        ti=(e&0x3ff)-off
        a=t[ti] if 0<=ti<len(t) else np.zeros((8,8),np.uint8)
        if e&0x400: a=a[:,::-1]
        if e&0x800: a=a[::-1]
        img[(i//32)*8:(i//32)*8+8,(i%32)*8:(i%32)*8+8]=a
    return img
