import sys,os,pickle,struct; sys.path.insert(0,os.path.dirname(__file__))
import layout
from arc2d import entries
def patch_archive():
    b=bytearray(open('fd/0002.bin','rb').read()); E=entries(bytes(b))
    ch=pickle.load(open('gfx_chunks.pkl','rb'))
    for ci,data in ch.items():
        c,s,o=E[ci]; b[o:o+s]=data
    layout._A['0002']=(bytes(b),E)
if __name__=='__main__':
    patch_archive()
    import labels as L
    for f in sys.argv[1].split(','):
        L.LAYOUTS[f]=bytearray(open(f'gfx/{f}.bin','rb').read())
    from elview import view
    f=sys.argv[1].split(',')[0]
    view(f,[int(x) for x in sys.argv[2].split(',')],sys.argv[3],scale=2)
