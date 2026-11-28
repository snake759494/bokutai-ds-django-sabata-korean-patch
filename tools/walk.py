import sys,os
args=sys.argv[1:]; sys.argv=['x','../Bokura no Taiyou - Django & Sabata (Korean).nds']
sys.path.insert(0,os.path.dirname(__file__))
from emu import *
src,dst,prefix=args[0],args[1],args[2]
load(src); run(3)
k=0
for a in args[3:]:
    if a[0] in 'UDLR':
        key={'U':'UP','D':'DOWN','L':'LEFT','R':'RIGHT'}[a[0]]; n=int(a[1:])
        emu.input.keypad_add_key(KM[key]); run(n); emu.input.keypad_rm_key(KM[key]); run(5)
    elif a.startswith('A'):
        for i in range(int(a[1:] or 1)): press('A',after=40)
    elif a.startswith('B'):
        press('B',after=40)
    elif a=='S':
        shot(f'{prefix}{k}.png'); k+=1
save(dst)
