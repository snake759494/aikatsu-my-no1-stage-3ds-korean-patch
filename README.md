# 아이카츠! My No.1 Stage! (3DS) 비공식 한글패치

<p align="center"><img src="docs/images/01_title.png" width="400" alt="타이틀"></p>

닌텐도 3DS 일본판 **アイカツ！ My No.1 Stage！ (반다이 남코 엔터테인먼트, 2015)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

[패치 다운로드](https://github.com/snake759494/aikatsu-my-no1-stage-3ds-korean-patch/releases/latest) · [기술 메모](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

## 게임 소개
2015년 11월 26일 일본에서 발매된 리듬 게임입니다. TV 애니메이션 「아이카츠!」의 아이돌이 되어 말판을 돌며 일거리와 대회에 나가고, 카드로 코디를 맞춰 팬을 늘리면서 톱 아이돌을 목표로 합니다. 곡을 골라 즐기는 프리 플레이와 노래방 모드 아이카라도 있습니다.

## 적용 방법

1. 아래 해시와 일치하는 **복호화된 원본 `.3ds`** 를 준비합니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\원본.3ds'`
2. xdeltaUI 같은 도구로 원본에 `AikatsuMyNo1Stage_3DS_KO_v1.0.xdelta` 를 적용합니다. (Patch = xdelta, Source File = 원본 .3ds, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "원본.3ds" AikatsuMyNo1Stage_3DS_KO_v1.0.xdelta "한글판.3ds"`
3. 만들어진 `.3ds`를 Azahar 등 3DS 에뮬레이터에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 타이틀 ID | 0004000000169D00 (CTR-P-AK4J) |
| 원본 크기 | 536,870,912 바이트 |
| 원본 MD5 | `06bab47002d45e71f9694d7a3ae83027` |
| 원본 SHA-256 | `69c4485cfc2ff798d9d6e70363085c3e80dc86390b418ceb552a5db9a2c119a6` |
| xdelta 크기 | 21,855,012 바이트 |
| xdelta SHA-256 | `a29f13bfd0c4c6154c86a3526413ff9d00c51359892023f080743ebb31ba840e` |
| 결과 크기 | 536,870,912 바이트 |
| 결과 MD5 | `a606cacfb5d3efa91d88e1eb3d051440` |
| 결과 SHA-256 | `1572f48d44d032ff2506ce120a9eb6eca8ebd64a82935949fbe6d921990fdfed` |

## 주의
- 일본판 원본 전용입니다. 암호화된 덤프는 먼저 복호화해야 해시가 맞습니다.
- 결과 파일은 암호화하지 않은 상태입니다. 실기에서는 확인하지 못했습니다.
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요.
- xdelta는 압축 없이 만들었습니다.

## 한글화 내용
- 메뉴·대사·이벤트·카드와 코디 이름·튜토리얼 등 문자열 약 9,500개 전체 직접 번역 (기계 번역 사용하지 않음)
- 캐릭터 이야기와 일거리 대사의 말투 구분, 직접 지은 이름 뒤 **조사(이/가, 은/는, 을/를 등) 자동 선택**
- 게임 글꼴에 한글 추가 (나눔스퀘어네오), 이름·한마디 한글 입력
- 버튼·화면 제목·판정·결과·칭호 등 그림 글자 한글화 (원본 위치·크기 측정 맞춤, 아주 작은 글자는 갈무리)
- 곡 제목 로고와 타이틀 로고는 원본을 가리지 않고 작은 한글 부제 추가, 홈 메뉴 배너 한글화
- 아이카라(노래방) 조작 화면 한글화

## 그대로 둔 것
- 노래방 화면의 곡 제목·작사/작곡 표기·가사 (암호화된 노래 데이터)
- 타이틀·곡 제목 로고 원본, 브랜드 로고, 의상 카드의 작은 썸네일 글자, 일부 배경의 작은 글자
- 제작진 개인 이름, 3DS 홈 메뉴의 프로그램 이름
- 음성과 음악

## 검증 범위
Azahar에서 톱 아이돌 로드의 네 에리어(큐트·쿨·섹시·팝), 칸 종류별 진행, 대회 우승과 실패, 레벨업·카드 획득, 튜토리얼, 프리 플레이, 메모리즈, 아이카츠폰, 카드 가챠, 아이카라 화면을 확인했습니다. 일부는 확인용 치트로 열었으며 배포 파일에는 치트가 없습니다.

모든 칸과 이벤트를 하나하나 플레이하지는 않았고, 실기 3DS, 추가 콘텐츠 구입·번호 입력 이후 화면(서버 필요)은 확인하지 못했습니다. 아이카라에서 곡을 고르면 게임이 스스로 다시 실행되는데, Azahar에서는 이 동작이 되지 않아 타이틀로 돌아갑니다. 노래방 화면은 확인용으로 직접 열어 보았습니다. 문제를 발견하면 Issues로 알려 주세요.

## 스크린샷
<p>
<img src="docs/images/02_menu.png" width="400"> <img src="docs/images/03_board.png" width="400">
<img src="docs/images/04_square.png" width="400"> <img src="docs/images/05_story.png" width="400">
<img src="docs/images/06_stage.png" width="400"> <img src="docs/images/07_result.png" width="400">
<img src="docs/images/08_setup.png" width="400"> <img src="docs/images/09_songs.png" width="400">
<img src="docs/images/10_memories.png" width="400"> <img src="docs/images/11_phone.png" width="400">
</p>

## 문서
- [다시 빌드하기](docs/BUILD.md) · [기술 메모](docs/TECHNICAL.md) · [번역 지침](docs/TRANSLATION_GUIDE.md) · [글꼴](docs/FONT_CREDITS.md) · [권리](RIGHTS.md) · [변경 기록](CHANGELOG.md)
