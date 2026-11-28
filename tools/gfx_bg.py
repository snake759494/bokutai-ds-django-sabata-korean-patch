# -*- coding: utf-8 -*-
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import bgedit
def ex(r,m=1): return (r[0]-m,r[1]-m,r[2]+m,r[3]+m)
P=('Galmuri7.ttf',8)
def run():
    bg=bgedit.BG('fd/1099_c.bin')
    for s in (0,2,3): bgedit.edit(bg,s,(70,5,186,22),'결과',align='c')
    for r,t in (((15,42,59,54),'난이도'),((17,66,91,78),'플레이 시간'),((18,92,121,102),'컨티뉴'),((15,114,74,126),'획득 솔'),((15,138,74,150),'차용 솔')):
        bgedit.edit(bg,0,ex(r),t)
    for r,t in (((13,90,121,102),'선호 암흑검'),((13,114,123,126),'선호 태양총'),((13,138,122,150),'선호 성령수'),((13,162,108,174),'선호 기후')):
        bgedit.edit(bg,1,ex(r),t)
    for r,t in (((14,35,73,45),'스테이지'),((14,61,56,69),'스코어'),((15,83,120,93),'타임 보너스'),((13,106,88,118),'합계 스코어'),((15,171,56,181),'랭크')):
        bgedit.edit(bg,2,ex(r),t)
    for r,t in (((24,79,48,87),'몸'),((24,88,48,95),'마음'),((24,96,48,103),'스킬')):
        bgedit.edit(bg,3,r,t,kind='p',size=P)
    for r,t in (((9,112,120,127),'플레이어'),((9,136,120,151),'난이도'),((9,160,120,175),'보스 적')):
        bgedit.edit(bg,3,r,t)
    bgedit.edit(bg,4,(9,104,120,119),'클리어 타임'); bgedit.edit(bg,4,(9,166,80,183),'랭크')
    for y0,t in zip((6,27,48,69,90,111),('라이머','포 남매','스토커','뒤마','폴리도리','합계 타임')):
        bgedit.edit(bg,5,(9,y0+2,120,y0+16),t)
    bgedit.edit(bg,5,(9,172,80,186),'랭크')
    bg.save('gfx/1099.bin'); print('1099 tiles',len(bg.tiles),'metas',len(bg.metas))
    bg=bgedit.BG('fd/1108_c.bin')
    bgedit.edit(bg,0,ex((19,131,77,141)),'라운드'); bgedit.edit(bg,0,ex((19,155,76,165)),'아이템')
    bgedit.edit(bg,2,(53,2,200,16),'대전 상대 모집 중',align='c')
    bgedit.edit(bg,3,(69,2,185,16),'룰 선택',align='c')
    bgedit.edit(bg,3,ex((17,34,45,46)),'시간'); bgedit.edit(bg,3,ex((19,59,77,69)),'라운드'); bgedit.edit(bg,3,ex((18,83,77,93)),'스테이지')
    bgedit.edit(bg,4,ex((17,10,77,22)),'조작 설명')
    for r,t in (((33,31,125,41),'이동'),((137,31,240,41),'아이템 사용'),((33,47,125,57),'공격'),((165,47,240,57),'아이템 선택'),
                ((33,63,125,73),'방어'),((138,63,240,73),'록온'),((49,79,125,89),'둘러보기'),((33,95,125,105),'차지')):
        bgedit.edit(bg,4,r,t,kind='p',size=P,pad=1)
    bgedit.edit(bg,5,(46,2,209,16),'캐릭터 선택',align='c')
    bgedit.edit(bg,5,ex((130,27,219,38)),'캐릭터',align='c'); bgedit.edit(bg,5,ex((161,66,189,78)),'무기',align='c'); bgedit.edit(bg,5,ex((147,107,204,117)),'아이템',align='c')
    bgedit.edit(bg,7,(80,3,174,16),'결과',align='c')
    bgedit.edit(bg,8,(61,2,194,16),'대전 그룹',align='c')
    bg.save('gfx/1108.bin'); print('1108 tiles',len(bg.tiles),'metas',len(bg.metas))
if __name__=='__main__': run()
