import sys,os
sys.argv_saved=sys.argv[:]
args=sys.argv[1:]; sys.argv=['x','../Bokura no Taiyou - Django & Sabata (Korean).nds']
sys.path.insert(0,os.path.dirname(__file__))
from emu import *
from desmume.controls import keymask
src,dst,shotname=args[0],args[1],args[2]
if src!='-': load(src); run(2)
for a in args[3:]:
    if a.startswith('w'): run(int(a[1:]))
    elif a.startswith('t'):
        x,y=a[1:].split(','); touch(int(x),int(y),after=30)
    elif a.startswith('h'):
        k,n=a[1:].split(':'); emu.input.keypad_add_key(KM[k]); run(int(n)); emu.input.keypad_rm_key(KM[k]); run(10)
    elif a.startswith('s'):
        shot(a[1:]+'.png')
    else: press(a,after=30)
save(dst); shot(shotname)
