# -*- coding: utf-8 -*-
WM=dict(kind='f',size=12,band='auto',pad=10)
TAG=dict(kind='p',pfont=('Galmuri9.ttf',10),band='auto',inplace=True,minband=60)
SPECS=[]
names={8:'변경 마을 아쿠나',9:'셰리던의 저택',10:'쿨리아칸 구시가지',11:'길드 아지트',12:'수렵저택 · 앞뜰',13:'수렵저택 · 저택 안',
 14:'구시가지 · 13번가',15:'구시가지 · 지하수로',16:'산타 세실리아 역',17:'무장열차 어빙',18:'속박의 문',19:'신시가지',
 20:'암흑성 오귀스트',21:'별삼킴 파일론',22:'실험탑 반베리'}
LAB={8:[0,1,2,3],9:[0,1,2,3],10:[0,1,2,3],11:[0,1,2],12:[0,1,2,3],13:[0,1,2,3],14:[0,1,2,3],15:[0,1,2,3],16:[0,1,2,5,6,7],17:[0,1,2,3,4],18:[0,1,2],19:[0,1],20:[0,1,2,3,4],21:[0,1,2,3],22:[0,1,2,3,4]}
TAGC={8:([4,5],'타운'),11:([3,4],'타운'),12:([4,5],'던전'),18:([3,4],'던전')}
for e,t in names.items():
    SPECS.append(dict(file='0487',elem=e,cells=LAB[e],text=t,style=WM))
for e,(c,t) in TAGC.items():
    SPECS.append(dict(file='0487',elem=e,cells=c,text=t,style=TAG,shared_ok=True))
# ---- 0439 main menu ----
T16=dict(kind='f',size=13,idx=[1,2,3])
def title(file,elem,text,cells=None,rect=(0,0,256,18),style=T16):
    d=dict(file=file,elem=elem,text=text,style=style)
    if cells is not None: d['cells']=cells
    else: d['rect']=rect
    SPECS.append(d)
for e,t in {55:'스테이터스',58:'아이템',61:'귀중품',64:'태양총',67:'암흑검',70:'액세서리',73:'성령수',76:'설정',79:'세이브',82:'맵'}.items():
    title('0439',e,t,cells=None,rect=(0,0,256,256))
for e,t in {105:'아이템',106:'귀중품',107:'태양총',108:'암흑검',112:'액세서리',113:'성령수',114:'스테이터스',124:'설정',127:'세이브',99:'맵',
            151:'도구점 [아이템]',152:'도구점 [액세서리]',153:'도구점 [정크]',
            180:'창고 [아이템1]',181:'창고 [아이템2]',182:'창고 [아이템3]',183:'창고 [아이템4]',184:'창고 [액세서리1]',185:'창고 [액세서리2]',186:'창고 [액세서리3]',
            187:'보관 [아이템1]',188:'보관 [아이템2]',189:'보관 [아이템3]',190:'보관 [아이템4]',191:'보관 [액세서리1]',192:'보관 [액세서리2]',193:'보관 [액세서리3]'}.items():
    title('0439',e,t)
SPECS.append(dict(file='0439',elem=128,cells=[11,12,13,14],text='총 플레이 시간',style=T16))
SPECS.append(dict(file='0439',elem=129,cells=[2,3,4],text='클리어 횟수',style=T16))
BTN=lambda txt,x0=8: dict(kind='p',pfont=('Galmuri9.ttf',10),overlay=True,erase=[1,2,3],fill=4,ink=1,region=(x0,0,1000,8))
for e,t in {138:'뒤로',139:'사용',140:'교체',141:'정리',142:'버리기',143:'장비',144:'해제',145:'결정',146:'구입',147:'판매',148:'꺼내기',149:'분배',150:'결정'}.items():
    SPECS.append(dict(file='0439',elem=e,text=t,style=BTN(t)))
SPECS.append(dict(file='0439',elem=99,cells=[3,4],text='뒤로',style=BTN('뒤로')))
SPECS.append(dict(file='0439',elem=100,cells=[0,1],text='맵 전환',style=dict(kind='p',pfont=('Galmuri9.ttf',10),overlay=True,erase=[1,3],fill=4,ink=1,region=(5,3,62,13))))
YN=lambda: dict(kind='f',size=12,overlay=True,erase=[1,2,3],fill=4,ink=1,region=(4,2,60,14))
for e in (194,195):
    SPECS.append(dict(file='0439',elem=e,cells=[0,1],text='예',style=YN()))
    SPECS.append(dict(file='0439',elem=e,cells=[2,3],text='아니오',style=YN()))
SPECS.append(dict(file='0439',elem=137,cells=[8,9,10],text='로드',style=T16))
# ---- 0444 name/password ----
SPECS.append(dict(file='0444',elem=7,cells=[0,1,2,3],text='이름 입력',style=T16))
SPECS.append(dict(file='0444',elem=17,cells=[0,1,2,3],text='패스워드 입력',style=T16))
PB=lambda x0,x1: dict(kind='p',pfont=('Galmuri9.ttf',10),overlay=True,erase=[1,2,3],fill=4,ink=1,region=(x0,3,x1,13))
for e in (7,14,15,16,17):
    for (rx0,rx1,t,a,bx) in ((12,84,'결정',22,70),(84,156,'뒤로',22,70),(156,244,'종료',45,86)):
        SPECS.append(dict(file='0444',elem=e,rect=(rx0,160,rx1,192),text=t,style=PB(a,bx)))
# ---- 0458 solar sensor ----
HB=dict(kind='f',size=12,overlay=True,erase=[1,2,3],fill=4,idx=[1,2,3],ink=1,region=(20,1,236,16))
SPECS.append(dict(file='0458',elem=0,rect=(0,0,256,17),text='태양 센서 설정',style=HB))
SPECS.append(dict(file='0458',elem=2,rect=(0,0,256,17),text='태양 차지',style=HB))
# ---- yes/no buttons ----
YN2=lambda: dict(kind='f',size=12,overlay=True,erase=[1,2,3],fill=4,idx=[1,2,3],ink=1,region=(6,6,58,26))
for f,e,a,bb in (('0476',90,[0,1],[2,3,4,5]),('0476',91,[0,1,4,5],[2,3]),('0341',12,[0,1],[2,3]),('0341',13,[2,3],[0,1]),('0424',9,[0,1],[2,3]),('0424',10,[2,3],[0,1])):
    SPECS.append(dict(file=f,elem=e,cells=a,text='예',style=YN2()))
    SPECS.append(dict(file=f,elem=e,cells=bb,text='아니오',style=YN2()))
# ---- 0466 lab ----
for e,t in {25:'기지타이 변경',37:'무기 강화',38:'슈팅',50:'보스 배틀'}.items(): title('0466',e,t)
for e,t in {27:'온난습윤기후',29:'사막기후',31:'열대우림기후',33:'아한대습윤기후',35:'빙설기후',40:'강습! 백전기',42:'대결! 중장개',44:'결전! 기갑개',
            46:'이모탈',48:'불타는 우주',53:'골드',55:'플래티나',58:'라이머',60:'포 남매',62:'스토커',64:'뒤마',66:'폴리도리'}.items():
    SPECS.append(dict(file='0466',elem=e,text=t,style=T16))
# ---- 0464 ----
from_ = lambda e,t,**k: SPECS.append(dict(file='0464',elem=e,text=t,style=T16,**k))
from_(7,'헌트 리스트',cells=[1,2,3])
for e,t in {9:'· 잡몹',10:'· 출현 적',11:'· 순회 적',12:'· 고정 적',13:'· 중간 보스',14:'· 보스 적',29:'솔',30:'다크',31:'플레임',32:'프로스트',33:'클라우드',34:'어스',35:'무',
            36:'퀘스트 리스트',37:'· 수렵저택 · 앞뜰',38:'· 수렵저택 · 저택 안',39:'· 구시가지 · 13번가',40:'· 구시가지 · 지하수로',41:'· 산타 세실리아 역',42:'· 무장열차 어빙',43:'· 신시가지',
            44:'플레이 데이터 1',45:'플레이 데이터 2',46:'플레이 데이터 3',47:'칭호 리스트 1',48:'칭호 리스트 2',49:'칭호 리스트 3',72:'액세서리 리스트'}.items():
    from_(e,t)
for e,t in {50:'숙박',61:'주크박스'}.items(): title('0464',e,t)
from_(26,'속성',cells=[0,1])
from_(28,'특징',cells=[14,15])
from_(27,'아이템',cells=[12,13,14,15])
for e,t in {73:'· 머리',74:'· 몸통',75:'· 다리',76:'· 방패'}.items():
    title('0464',e,'액세서리 리스트')
    SPECS.append(dict(file='0464',elem=e,rect=(0,18,190,44),text=t,style=T16))
# ---- 0452 small names ----
SMALL=dict(kind='p',pfont=('Galmuri7.ttf',8),overlay=True,auto='transparent',erase=[],fill=0,ink=1)
for e,t in {49:'다마스커스강',50:'흑금',51:'호룰룬액',52:'액셀 기어',53:'비스트 레더',54:'렌즈 조각',55:'아다만타이트',56:'미스릴 은',57:'마법석',58:'화약',
            59:'컨버터',60:'별의 조각',61:'오리하르콘',62:'용의 이빨',63:'제너레이터',84:'바나르간드',85:'요르문간드',86:'헬'}.items():
    SPECS.append(dict(file='0452',elem=e,text=t,style=SMALL))
SPECS.append(dict(file='0487',elem=7,rect=(0,0,256,17),text='월드 맵',style=dict(kind='f',size=12,idx=[1,2,3])))
# ---- round 2 ----
NM={0:'???',1:'다마스커스강',2:'흑금',3:'호룰룬액',4:'액셀 기어',5:'비스트 레더',6:'렌즈 조각',7:'아다만타이트',8:'미스릴 은',9:'마법석',10:'화약',
    11:'컨버터',12:'별의 조각',13:'오리하르콘',14:'용의 이빨',15:'제너레이터'}
for base in (0,16,32):
    for k,t in NM.items():
        if t!='???': SPECS.append(dict(file='0452',elem=base+k,text=t,style=SMALL))
for e,t in {87:'나이트',88:'위치',89:'닌자',90:'드라구너',91:'보머'}.items():
    SPECS.append(dict(file='0452',elem=e,text=t,style=SMALL))
# 0421
SPECS.append(dict(file='0421',elem=20,text='선물',style=T16))
SPECS.append(dict(file='0421',elem=16,text='터치!',style=dict(kind='p',pfont=('Galmuri9.ttf',10),overlay=True,erase=[1,3],fill=4,ink=1,region=(5,3,51,14))))
for e,t in {31:'뒤로',32:'장착',33:'되돌리기',34:'결정'}.items():
    SPECS.append(dict(file='0421',elem=e,text=t,style=BTN(t)))
for e in (39,40): SPECS.append(dict(file='0421',elem=e,text='뒤로',style=PB(22,62)))
for e in (41,42): SPECS.append(dict(file='0421',elem=e,text='종료',style=PB(45,86)))
# 0476 touch logo
SPECS.append(dict(file='0476',elem=95,text='터치!',style=dict(kind='f',size=12,idx=[15,15,15],outline=1)))
# 0477 multiplayer
MB=dict(kind='f',size=12,overlay=True,erase=[1,2,3],fill=4,idx=[1,2,3],ink=1,region=(2,1,1000,15))
for e in (14,15): SPECS.append(dict(file='0477',elem=e,text='취소',style=MB))
for e in (16,17): SPECS.append(dict(file='0477',elem=e,text='결정',style=MB))
for k in range(12): SPECS.append(dict(file='0477',elem=22+k,text=f'{k%6}승',style=MB))
for e in (48,49): SPECS.append(dict(file='0477',elem=e,text='그룹 만들기',style=MB))
# ---- round 3: menu selected/disabled variants ----
MENU={56:('스테이터스',None),57:('스테이터스',[4,5,6]),59:('아이템',None),60:('아이템',[4,5]),62:('귀중품',None),63:('귀중품',[4,5,6]),
      65:('태양총',None),66:('태양총',[4,5,6]),68:('암흑검',None),69:('암흑검',[4,5]),71:('액세서리',None),72:('액세서리',[4,5,6]),
      74:('성령수',None),75:('성령수',[4,5,6]),77:('설정',None),78:('설정',[4,5,6]),80:('세이브',None),81:('세이브',[4,5,6]),83:('맵',None),84:('맵',[4,5])}
def _menu():
    import struct
    from layout import parse
    import labels as LL
    b=open('fd/0439.bin','rb').read(); el,ro=parse(b)
    for e,(t,cs) in MENU.items():
        if cs is None:
            cs=[k for k,c in enumerate(el[e]['cells']) if (c['attr']>>8)==3]
        SPECS.append(dict(file='0439',elem=e,cells=cs,text=t,style=T16))
_menu()
# ---- status small labels ----
SP=lambda: dict(kind='p',pfont=('Galmuri7.ttf',8),overlay=True,erase=[1,2,3],fill=4,ink=1,lh=8)
for e in (105,106,107,108,112,113):
    SPECS.append(dict(file='0439',elem=e,rect=(16,64,40,80),text='몸\n마음',style=SP()))
    SPECS.append(dict(file='0439',elem=e,rect=(16,80,40,88),text='스킬',style=SP()))
    SPECS.append(dict(file='0439',elem=e,rect=(16,120,40,128),text='뱅크',style=SP()))
SPECS.append(dict(file='0439',elem=114,rect=(16,128,40,144),text='몸\n마음',style=SP()))
SPECS.append(dict(file='0439',elem=114,rect=(16,144,40,152),text='스킬',style=SP()))
SPECS.append(dict(file='0439',elem=114,rect=(136,32,168,48),text='경험치\n다음',style=SP()))
SPECS.append(dict(file='0439',elem=114,rect=(136,56,168,72),text='뱅크\n스탠드',style=SP()))
