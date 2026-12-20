# 다시 빌드하기

공개된 파일만으로는 배포판을 그대로 다시 만들 수 없습니다. 일본어 원문이 들어 있는 대조 코드(`codepatch.py`), 번역 대본(`tr/`), 그림별 명세(`imgspec/`)를 넣지 않았기 때문입니다. 아래는 제작 순서와 각 도구의 쓰임입니다. 스크립트는 작업 폴더의 `scripts/`에 있다고 보고 만들었고, 셸 스크립트에는 제작 당시의 폴더 경로가 들어 있으니 고쳐 쓰세요.

## 준비물
- Python 3.11 이상, `pip install pillow numpy scipy freetype-py keystone-engine unicorn`
- 3dstool, 복호화된 일본판 `.3ds`(README 표의 MD5와 일치)
- 글꼴(`docs/FONT_CREDITS.md`)

## 순서
1. 3dstool로 롬의 romfs·exefs와 헤더를 풀고, `code.bin`은 압축을 풀어 둡니다.
2. `dump_text.py` — 문자열을 꺼냅니다. `dump_flim.py`·`dump_tex2.py` — 그림을 PNG로 꺼냅니다.
3. `build.py` — 번역을 게임 데이터(HNDB·FBC)에 넣습니다.
4. `fontko.py` — 게임 글꼴(BFFNT)에 한글을 그려 넣습니다.
5. `codepatch.py`(비공개) — 실행 파일 문구와 `josa.py`의 조사 선택 루틴, `banner.py`의 배너를 넣습니다.
6. `lay_build.py`·`tex_build.py` — 레이아웃 문구와 그림 글자를 바꿉니다.
7. `make_rom.sh` — 바뀐 파일만 모아(`sync_rb.py`) 롬을 다시 묶습니다.

## 검사
- `widchk.py` — 글자가 칸 폭을 넘는지, `ctrlchk.py` — 제어 코드가 원문과 같은지 검사합니다.
- `josatest.py` — 조사 선택 루틴을 에뮬레이션으로 검사합니다.

## 배포 파일

    xdelta3 -e -0 -f -s "원본.3ds" "한글판.3ds" AikatsuMyNo1Stage_3DS_KO_v1.0.xdelta

## 화면 확인 도구
`launch.sh`, `emu.py`, `rpc.py`, `go.py`, `auto.py`, `join.py`는 Azahar를 백그라운드로 띄워 버튼을 넣고 화면을 저장하는 검증용 도구입니다.
