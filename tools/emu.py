import sys,os
from desmume.emulator import DeSmuME
ROM=sys.argv[1] if len(sys.argv)>1 else '../Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds'
emu=DeSmuME(); emu.open(ROM)
emu.volume_set(0)
def run(n):
    for _ in range(n): emu.cycle(with_joystick=False)
def shot(name):
    emu.screenshot().save(name)
from desmume.controls import Keys, keymask
KM={k:keymask(getattr(Keys,'KEY_'+k)) for k in ['A','B','X','Y','L','R','START','SELECT','UP','DOWN','LEFT','RIGHT']}
def press(k,hold=6,after=20):
    emu.input.keypad_add_key(KM[k]); run(hold); emu.input.keypad_rm_key(KM[k]); run(after)
def touch(x,y,hold=6,after=20):
    emu.input.touch_set_pos(x,y); run(hold); emu.input.touch_release(); run(after)
def save(n): emu.savestate.save_file(n)
def load(n): emu.savestate.load_file(n)
