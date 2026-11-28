import os
def index():
    idx={}
    for f in os.listdir('fd'):
        b=open('fd/'+f,'rb').read()
        if len(b)<256: continue
        # pick a distinctive 32-byte chunk
        for off in range(0,min(len(b)-32,4096),16):
            c=b[off:off+32]
            if len(set(c))>12: idx[f]=(off,c); break
    return idx
def resident(ram,idx):
    return {f for f,(o,c) in idx.items() if c in ram}
