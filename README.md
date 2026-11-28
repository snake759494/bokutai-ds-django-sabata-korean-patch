# 우리들의 태양 DS 장고 & 사바타 (NDS) 비공식 한글패치

NDS 일본판 **ボクらの太陽 Django & Sabata (우리들의 태양 DS 장고 & 사바타, NTR-ALKJ-JPN, Rev 1)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『우리들의 태양 DS 장고 & 사바타』는 코나미가 2006년에 발매한 액션 RPG로, 태양 센서로 유명한 GBA 「우리들의 태양」 시리즈의 DS 작품입니다. 태양 소년 장고와 그의 형인 암흑 소년 사바타가 주인공이며, 플레이어는 사바타를 조작해 암흑검으로 언데드와 싸우고 던전의 퍼즐을 풀어 나갑니다. 낮과 밤의 흐름, 태양·달의 힘을 이용하는 시스템이 특징입니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 ROM** `Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds` 를 준비합니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds'`
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 ROM, Output File = 새 파일명)
   - 명령줄:
     ```
     xdelta3 -d -s "Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds" Bokutai_DS_KO_v1.0.xdelta "Bokura no Taiyou - Django & Sabata (Korean).nds"
     ```
3. 만들어진 ROM을 melonDS·DeSmuME 등 NDS 에뮬레이터나 플래시 카트에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ROM 크기 | 134,217,728 바이트 |
| 원본 ROM MD5 | `8c26d36e44cf1a8186c5f110739d0511` |
| 원본 ROM SHA-1 | `0774a7195cef2815002449f991a1f2b67c633d03` |
| xdelta 크기 | 2,882,904 바이트 |
| xdelta SHA-256 | `970bcbad49caef528af04ca32259ac0907ad86d29fc8c9010907aec71af3b37c` |
| 결과 ROM 크기 | 111,401,640 바이트 |
| 결과 ROM MD5 | `b72556d928217052f58319b50278843c` |
| 결과 ROM SHA-256 | `e7c7b7576db72296cf5fcce67a1967f0ae58a3b9694b182214eaca1ea82c2f9e` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 글꼴이 달라 글자가 깨집니다. 게임 세이브(.sav)는 그대로 쓸 수 있습니다.
- 결과 ROM은 원본보다 작습니다(뒤쪽 빈 영역 정리). 정상입니다.
- xdelta는 압축하지 않은 형식입니다.

## 한글화 내용
- 대사·이벤트·메뉴·아이템·도움말·시스템 메시지 등 게임 문자열 **6,737개 전체** 직접 번역 (외부 기계 번역 미사용)
- 게임 글꼴: 원본 글리프 자리에 한글 음절을 배치 (나눔스퀘어네오)
- 그림 글자: 타이틀 로고 「우리들의 태양」, 장 제목, 지역 이름 카드, 월드 맵, 메뉴 버튼·라벨, 스테이터스·아이템 화면, 세이브 화면, 전투·던전 안내, 스태프롤 등 그림 파일 218개 수정
- 닌텐도 Wi-Fi 커넥션 설정 유틸리티의 메시지 74개와 화면 그림 글자 한글화
- 글꼴: 대사·제목 나눔스퀘어네오, 지역 카드 서울한강체, 작은 글씨 갈무리7·9·11

## 그대로 둔 것
- 영어 로고(Django & Sabata, NEW GAME/LOAD 등 메뉴 장식 글자)와 저작권 문구
- 음성, 동영상 속 장식 문자

## 검증 범위
DeSmuME(헤드리스)에서 오프닝·프롤로그, 타이틀, 새 게임·세이브·로드, 1장 마을 대화·월드 맵, 일시정지 메뉴(스테이터스·아이템·액세서리·설정·세이브·맵), 1장 첫 던전과 전투·힌트 표지판, 게임 오버 이어하기, Wi-Fi 설정 유틸리티를 확인했습니다. 번역 파일 전체에서 일본어가 남은 문장이 없음을 검사했습니다. **1장 첫 던전 이후 구간과 실기 검증은 하지 않았습니다.** 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![오프닝](docs/images/02_opening.png) | ![프롤로그](docs/images/03_prologue.png) |
| ![장 제목](docs/images/04_chapter.png) | ![월드 맵](docs/images/05_worldmap.png) |
| ![마을](docs/images/06_town.png) | ![대화](docs/images/07_dialog.png) |
| ![지역 카드](docs/images/08_area.png) | ![던전](docs/images/09_dungeon.png) |
| ![던전 대화](docs/images/10_battle_hint.png) | ![메뉴](docs/images/11_menu.png) |
| ![세이브](docs/images/12_save.png) | |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
