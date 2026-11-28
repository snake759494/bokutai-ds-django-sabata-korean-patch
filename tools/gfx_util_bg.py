# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import ubgedit as E
HL = {'jb2HlAp': 'Wi-Fi 접속처 선택', 'jb2HlWiFi': 'Wi-Fi 커넥션 설정',
      'jb3HlList1': '「접속처 1」의 설정 내용', 'jb3HlList2': '「접속처 2」의 설정 내용', 'jb3HlList3': '「접속처 3」의 설정 내용',
      'jb4HlDns0': '기본 DNS 입력', 'jb4HlDns1': '보조 DNS 입력', 'jb4HlGateway': '기본 게이트웨이 입력',
      'jb4HlIp': 'IP 주소 입력', 'jb4HlMask': '서브넷 마스크 입력',
      'jb4HlSet1': '「접속처 1」의 설정', 'jb4HlSet2': '「접속처 2」의 설정', 'jb4HlSet3': '「접속처 3」의 설정',
      'jb4HlSsid': 'SSID 입력', 'jb4HlUsb': '닌텐도 Wi-Fi 커넥터로 접속', 'jb4HlWep': 'WEP 키 입력',
      'jb5HlErase': 'Wi-Fi 유저 정보 삭제', 'jb5HlInfo': '본체 정보', 'jb5HlMove': 'Wi-Fi 유저 정보 이동', 'jb5HlOption': '옵션'}
def run():
    S = E.Store()
    for n, t in HL.items():
        E.edit(S, n, (4, 3, 252, 21), t)
    for n in ('jtNull', 'jtOption', 'jtStep1', 'jtStep2', 'jtStep3', 'jtTop'):
        try: E.edit(S, n, (36, 8, 220, 23), 'Wi-Fi 커넥션 설정')
        except Exception as ex: print('skip', n, ex)
    # jb2Ap
    for x0, d in ((14, '1'), (96, '2'), (178, '3')):
        E.edit(S, 'jb2Ap', (x0, 36, x0 + 64, 48), '접속처 ' + d, size=11, gradient=True)
    for x0 in (20, 102, 182):
        E.edit(S, 'jb2Ap', (x0, 92, x0 + 58, 103), '설정 삭제', size=10, gradient=True)
    E.edit(S, 'jb2Ap', (16, 126, 240, 154), '닌텐도 Wi-Fi USB 커넥터로\n접속하기', size=11, gradient=True)
    # jb2Menu
    E.edit(S, 'jb2Menu', (16, 86, 164, 104), 'Wi-Fi 접속처 설정', gradient=True)
    E.edit(S, 'jb2Menu', (182, 86, 244, 104), '옵션', gradient=True)
    # jb3List
    E.edit(S, 'jb3List', (134, 29, 250, 42), '접속 테스트', size=11)
    E.edit(S, 'jb3List', (7, 174, 124, 187), '취소', size=11)
    E.edit(S, 'jb3List', (134, 174, 251, 187), '설정 저장', size=11)
    # jb3ListBack rows
    labels = [None, 'WEP 키', 'IP 주소 자동 취득', 'IP 주소', '서브넷 마스크', '게이트웨이', 'DNS 자동 취득', '기본 DNS', '보조 DNS']
    for k, t in enumerate(labels):
        y0 = 1 + 29 * k
        if t: E.edit(S, 'jb3ListBack', (2, y0 + 3, 142, y0 + 21), t, align='l', x=2)
        if k in (2, 6):
            E.edit(S, 'jb3ListBack', (146, y0 + 5, 186, y0 + 21), '안 함', size=11)
            E.edit(S, 'jb3ListBack', (194, y0 + 5, 236, y0 + 21), '함', size=11)
        else:
            E.edit(S, 'jb3ListBack', (206, y0 + 5, 236, y0 + 21), '편집', size=11)
    # jb3Way
    E.edit(S, 'jb3Way', (14, 52, 242, 70), '액세스 포인트 검색', gradient=True)
    E.edit(S, 'jb3Way', (206, 122, 242, 136), '수동', gradient=True)
    E.edit(S, 'jb3Way', (108, 144, 192, 156), '간편 무선 스타트', size=9)
    # misc
    E.edit(S, 'jb4ApList', (134, 29, 250, 42), '재검색', size=11)
    E.edit(S, 'jb4Error', (8, 34, 124, 48), '에러 코드:', align='l', x=2)
    E.edit(S, 'jb4Usb', (8, 36, 122, 47), '유저 네임:', align='l', x=2)
    E.edit(S, 'jb5Info', (14, 46, 240, 61), 'MAC 주소', gradient=True)
    E.edit(S, 'jb5Info', (14, 103, 240, 118), 'Wi-Fi 커넥션 ID', gradient=True)
    E.edit(S, 'jb5Move', (14, 36, 240, 51), '이동처 DS 유저 네임', gradient=True)
    E.edit(S, 'jb5OptMenu', (14, 45, 240, 61), '본체 정보', gradient=True)
    E.edit(S, 'jb5OptMenu', (14, 88, 240, 104), 'Wi-Fi 유저 정보 삭제', gradient=True)
    E.edit(S, 'jb5OptMenu', (14, 131, 240, 147), 'Wi-Fi 유저 정보 이동', gradient=True)
    out = os.path.join(E.WORK, 'util_mod'); os.makedirs(out, exist_ok=True)
    S.save(out)
    print({g: len(t) for g, t in S.ncg.items()})
if __name__ == '__main__': run()
