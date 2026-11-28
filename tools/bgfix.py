import sys,os,collections
sys.path.insert(0,os.path.dirname(__file__))
def find_file(vram,cb,sb,tx0,ty0,tx1,ty1):
    blks=set()
    for ty in range(ty0,ty1):
        for tx in range(tx0,tx1):
            e=vram[sb+(ty*32+tx)*2]|vram[sb+(ty*32+tx)*2+1]<<8; t=e&0x3ff
            b=vram[cb+t*32:cb+t*32+32]
            if len(set(b))>3: blks.add(b)
    hits=collections.Counter()
    for f in os.listdir('fd'):
        if not f.endswith('.bin'): continue
        d=open('fd/'+f,'rb').read()
        for b in blks:
            if b in d: hits[f]+=1
    return hits.most_common(3),len(blks)
