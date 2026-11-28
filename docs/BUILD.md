# 직접 빌드하기

## 준비물
- 원본 ROM `Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds` (README의 해시와 일치), 저장소 루트에
- Python 3.12 이상, `pip install ndspy pillow numpy` (검수용 `py-desmume`)
- 글꼴: `docs/FONT_CREDITS.md` 참고
- 번역 대본 `work/tr/ko_*.json`, `work/tr/util_ko.json` (저장소 미포함)

## 순서
1. 파일 추출: `python tools/unpack.py` (ROM과 `data/filedata.dat` 안의 묶음 파일 해제)
2. 그림 글자 생성: `python tools/gfx_bg.py`, `gfx_cards.py`, `gfx_credits.py`, `gfx_logo.py`, `gfx_sprites.py`, `gfx_util_bg.py`, `gfx_util_obj.py`
3. 빌드: `python tools/build.py`
   - 스테이지 대사 블록 재작성, 게임 글꼴(파일 2165·2166) 한글 글리프 배치, 그림 파일·Wi-Fi 유틸리티(파일 79) 교체 후 `Bokura no Taiyou - Django & Sabata (Korean).nds` 를 만듭니다.
4. 검증: `python tools/validate.py`
5. xdelta: `xdelta3 -e -0 -S none -s "...(Japan) (Rev 1).nds" "...(Korean).nds" Bokutai_DS_KO_v1.0.xdelta`

## 검수 도구
- `tools/emu.py`, `tools/nav.py`, `tools/play.py`, `tools/walk.py` — py-desmume 헤드리스 조작(버튼·터치·스크린샷·상태저장)
- `tools/preview.py`, `tools/ocr.py` — 그림 글자 미리보기와 잔여 일본어 확인
