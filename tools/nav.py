import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from emu import *
def to_menu():
    run(900); press('START',after=200); run(100)
    touch(128,100,after=200); run(100)
    for i in range(40):
        if emu.screenshot().getpixel((128,192+38))[0]>200: break
        press('A',after=60)
    run(60)
def to_wireless():
    to_menu()
    press('DOWN',hold=12,after=120); press('DOWN',hold=12,after=120)
    press('A',hold=6,after=250)   # 통신 대전 menu
