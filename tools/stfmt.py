import struct
def find_block(d):
    for P in range(0,min(len(d)-16,0x8000),4):
        a,b,c,e=struct.unpack_from('<4I',d,P)
        if b==0x14 and P+c<=len(d) and c>0x14 and (c-0x14)%4==0 and a==e+4:
            tab=struct.unpack_from('<%dI'%((c-0x14)//4),d,P+0x14)
            if sum(1 for t in tab if t>>24==0x80)>10 and all((t&0xffffff)<e for t in tab):
                return P
    return None
def parse(d,P):
    a,b,c,e=struct.unpack_from('<4I',d,P)
    tab=list(struct.unpack_from('<%dI'%((c-0x14)//4),d,P+0x14))
    return P+0x14,tab,P+c,e
def strings(d,P):
    ts,tab,base,size=parse(d,P)
    res={}
    for t in tab:
        if t>>24==0x80:
            o=t&0xffffff
            if o not in res:
                end=d.index(b'\0',base+o); res[o]=d[base+o:end]
    return res
