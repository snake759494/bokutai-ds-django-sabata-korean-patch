import struct,numpy as np
def sections(b):
    o=struct.unpack_from('<H',b,12)[0]; n=struct.unpack_from('<H',b,14)[0]; out={}
    for i in range(n):
        mg=b[o:o+4]; sz=struct.unpack_from('<I',b,o+4)[0]; out[mg]=(o,sz); o+=sz
    return out
def ncgr(b):
    s=sections(b); o,sz=s[b'RAHC']
    th,tw,bpp,mp,tiled,dsz,doff=struct.unpack_from('<HHIIIII',b,o+8)
    data=b[o+8+doff:o+8+doff+dsz]
    return dict(th=th,tw=tw,bpp=bpp,data=data,off=o+8+doff,mapping=mp)
def nclr(b):
    s=sections(b); o,sz=s[b'TTLP']
    bpp,_,dsz,doff=struct.unpack_from('<IIII',b,o+8)
    d=b[o+8+doff:o+8+doff+dsz]
    return [((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8) for v in struct.unpack_from('<%dH'%(len(d)//2),d)]
def nscr(b):
    s=sections(b); o,sz=s[b'NRCS']
    w,h,_,dsz=struct.unpack_from('<HHII',b,o+8)
    return w,h,list(struct.unpack_from('<%dH'%(dsz//2),b,o+20)),o+20
def tiles(g):
    d=g['data']
    if g['bpp']==3:
        a=np.frombuffer(d,np.uint8).reshape(-1,32); return np.stack([a&15,a>>4],-1).reshape(-1,8,8)
    return np.frombuffer(d,np.uint8).reshape(-1,8,8)
