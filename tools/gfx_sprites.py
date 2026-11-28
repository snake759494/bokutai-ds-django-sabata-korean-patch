# -*- coding: utf-8 -*-
import os,sys,struct,pickle,json
sys.path.insert(0,os.path.dirname(__file__))
import labels as L
from arc2d import entries
HERE=os.path.dirname(os.path.abspath(__file__)); WORK=os.path.dirname(HERE)
def run(specs):
    for s in specs:
        try: L.apply(s)
        except Exception as ex: print('FAIL',s.get('file'),s.get('elem'),s.get('text'),ex)
    chunks=L.link()
    for f,data in L.LAYOUTS.items():
        open(os.path.join(WORK,'gfx',f+'.bin'),'wb').write(bytes(data))
    pickle.dump(chunks,open(os.path.join(WORK,'gfx_chunks.pkl'),'wb'))
    print('labels',len(specs),'parts',len(L.NEWPARTS),'chunks',len(chunks))
if __name__=='__main__':
    sys.path.insert(0,HERE)
    from sprite_specs import SPECS
    run(SPECS)
