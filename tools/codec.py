import os
HERE=os.path.dirname(os.path.abspath(__file__))
J={}
for line in open(os.path.join(HERE,'jtable.txt'),encoding='utf-8'):
    n,s=line.rstrip('\n').split(' ',1); n=int(n)
    for k,c in enumerate(s): J[n+k]=c
def decode(b):
    out=[];i=0
    while i<len(b):
        c=b[i]
        if c>=0x80:
            g=((c&0x7f)<<8)|b[i+1]; i+=2
            ch=J.get(g,'⊠')
            out.append(ch if ch!='⊠' else '{%03X}'%g)
        else:
            out.append(chr(c) if c!=0x0a else '\n'); i+=1
    return ''.join(out)
