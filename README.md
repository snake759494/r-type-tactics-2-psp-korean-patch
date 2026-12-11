# R-TYPE TACTICS II -Operation BITTER CHOCOLATE- (PSP) 비공식 한글패치

<p align="center"><img src="docs/images/01_title.png" width="480" alt="타이틀"></p>

PSP 일본판 **R-TYPE TACTICS II -Operation BITTER CHOCOLATE- (アールタイプ タクティクスII オペレーション ビターチョコレート, NPJH-50119, v1.05)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

## 적용 방법

1. 아래 해시와 일치하는 **원본 `.iso`** 를 준비합니다. (CSO·CHD 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\R-Type Tactics II - Operation Bitter Chocolate (Japan) (v1.05).iso'`
2. xdeltaUI 같은 도구로 원본 `.iso` 에 `RTypeTactics2_KR_v1.4.xdelta` 를 적용합니다. (Patch = xdelta, Source File = 원본 ISO, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "R-Type Tactics II - Operation Bitter Chocolate (Japan) (v1.05).iso" RTypeTactics2_KR_v1.4.xdelta "R-Type Tactics II - Operation Bitter Chocolate (Korean).iso"`
3. 만들어진 ISO를 PPSSPP 또는 커스텀 펌웨어(PSP·PS Vita Adrenaline 등)에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ISO 크기 | 1,699,577,856 바이트 |
| 원본 ISO MD5 | `e8efc1e88f6a4aeb78c603fb5207db3a` |
| 원본 ISO SHA-256 | `d1c45a83489e926a2715e4e94ff095a9e30da161248b084970f1dd6ec1499048` |
| xdelta SHA-256 | `7c868371f7e9cb009e85da54cc1b89c9a65e55abf7a22a39bf84062decc996e6` |
| 결과 ISO 크기 | 1,699,577,856 바이트 |
| 결과 ISO MD5 | `37fe80369c7091546202f4357456bd71` |
| 결과 ISO SHA-256 | `a81bba86275d7209a7865069dde6ccff11ebe37edd46b37caf6a4604939daa61` |

## 주의
- 일본판 v1.05(NPJH-50119) 원본 전용입니다.
- ISO 크기는 원본과 같습니다. 실행 파일(EBOOT.BIN)은 복호화한 평문 실행 파일로 바뀝니다.
- PSP 시스템 화면(세이브/로드 목록, 무선 LAN 안내, 이름 입력 키보드)은 한글을 표시할 수 없어 해당 문구를 영문으로 바꿨습니다. 세이브 목록의 사령관·부대 이름은 한자처럼 보이지만 게임 안에서는 정상입니다.
- 원본이나 다른 버전 패치로 만든 세이브를 불러오면 저장된 이름(사령관·부대명)이 다른 글자로 보일 수 있습니다. 새 게임을 권장합니다.
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요.
- xdelta는 2차 압축을 쓰지 않은 형식입니다(약 28.5MB).

## 한글화 내용
- 항해일지·전투 대사·메뉴·유닛/무기 이름과 설명·룰 설명·자료 열람·시스템 메시지 등 **문자열 약 6,800개(약 23만 자) 전체 직접 번역** (기계 번역 사용하지 않음)
- 실행 파일 안의 메뉴·시스템 문자열, 함장 이름·부대명 등 기본 이름 번역
- 게임 글꼴(PGF)과 UI 글꼴에 한글 1,041자 추가 (나눔스퀘어네오)
- 오프닝·스토리 동영상 **한글 자막** (세로 자막 포함), 타이틀 로고 아래에 원본을 가리지 않는 작은 한글 부제
- 그림 글자 약 70장 한글화 (원본 위치·크기 측정 맞춤)
  - 메인 메뉴·인터미션 메뉴·함대 편성·유닛 개발·자료 열람 메뉴 이름, 진영 이름
  - 결과 화면(결정타·미션 완료 턴·격추한 유닛·생존율 등), 종합 정보·프로필, 전황·배치 페이즈 표시
  - 아주 작은 글자는 갈무리7·9·11로

## 그대로 둔 것
- 원본 타이틀 로고 그림(한글 부제는 아래에 따로 넣음), 회사 로고
- 일본어 음성
- mainmenu·unit data·weapon·Earth Side처럼 원판부터 영어인 장식 표기, 기체 형식 번호(Rwf-9A 등)

## 검증 범위
PPSSPP에서 타이틀·오프닝/스토리 동영상 자막·새 게임·사령관 설정·진영 선택·메인 메뉴·옵션·룰 설명·인스톨·다운로드·통신 플레이 흐름·인터미션(함대 편성·유닛 개발·자료 열람 전체·종합 정보·프로필·라이브러리)·지구연합군 미션 1(배치·전황·부대 리스트·유닛 상세·무기 선택·교전 연출·패배와 승리·결과 화면·갤러리 추가 알림·항해일지)을 실제로 확인했습니다. 텍스처는 디스크 안 모든 그림을 꺼내 일본어가 있는 것을 전수 확인했습니다. 미션 2 이후 중후반 시나리오, 그란젤라 혁명군·바이도 캠페인 진행, 실제 통신 대전, 실기 PSP는 직접 확인하지 못했습니다. 문제를 발견하면 Issues로 알려 주세요.

## 스크린샷
<p>
<img src="docs/images/02_opening.png" width="400"> <img src="docs/images/03_player_edit.png" width="400">
<img src="docs/images/04_faction.png" width="400"> <img src="docs/images/05_main_menu.png" width="400">
<img src="docs/images/06_movie_subtitle.png" width="400"> <img src="docs/images/07_movie_caption.png" width="400">
<img src="docs/images/08_logbook.png" width="400"> <img src="docs/images/09_choice.png" width="400">
<img src="docs/images/10_intermission.png" width="400"> <img src="docs/images/11_mission_detail.png" width="400">
<img src="docs/images/12_dialogue.png" width="400"> <img src="docs/images/13_deploy.png" width="400">
<img src="docs/images/14_map.png" width="400"> <img src="docs/images/15_situation.png" width="400">
<img src="docs/images/16_battle_dialogue.png" width="400"> <img src="docs/images/17_unit_data.png" width="400">
</p>

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/TRANSLATION_GUIDE.md](docs/TRANSLATION_GUIDE.md) — 번역 지침
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
