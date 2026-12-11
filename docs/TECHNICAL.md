# 기술 문서

## 디스크 구조
- 게임 데이터는 `PSP_GAME/USRDIR/` 의 `CMN.DAT`(데이터)와 `CMN.FAT`(목차) 아카이브에 들어 있습니다(`tools/fat.py`, `tools/extract_cmn.py`). 일부 엔트리는 다시 내부 `FAT ` 아카이브(필요 시 gzip)이며 텍스처·메시지를 묶고 있습니다(`tools/ifat.py`).
- 바뀐 엔트리는 아카이브 안에서 다시 배치하고, ISO는 원본과 같은 크기로 제자리에서 다시 씁니다(`tools/isobuild.py`).

## 텍스트
- 문자열은 CP932(시프트 JIS)이며 `$c3`(색), `$e0`(이름 치환), `$n` 같은 제어 코드를 씁니다.
- 한글은 게임에서 쓰지 않는 한자 코드 자리에 빌드할 때마다 차례로 배정합니다. 그래서 내부 버전 간에는 세이브에 저장된 이름이 다르게 보일 수 있습니다.
- 실행 파일(EBOOT)의 문자열은 포인터를 다시 걸어 데이터 영역 빈 곳으로 옮기고(`tools/eb.py`, `tools/ebstr.py`), 코드가 주소를 직접 참조하는 함장 이름·부대명 등은 같은 바이트 길이 안에서 제자리 치환합니다(`tools/ebnames.py`). EBOOT는 복호화한 평문 ELF로 교체합니다.
- PSP 시스템 대화상자(세이브·무선 LAN 안내)와 세이브 데이터 정보는 시스템이 SJIS를 UTF-8로 바꿔 표시하므로 한글 코드가 한자로 보입니다. 이 부분의 고정 문구는 영문으로 바꿨습니다.

## 글꼴
- 대사·메뉴 글꼴은 `DFHMGW7.PGF`(PSP libfont)입니다. 한자 슬롯에 나눔스퀘어네오로 그린 한글을 덮어쓰고 표는 그대로 둡니다(`tools/pgf.py`, `tools/mkpgf.py`, `tools/hfont.py`).
- 일부 UI 문자열은 `UIMG` 글리프 아틀라스(4bpp, PSP 스위즐)를 쓰며, 같은 방식으로 한글을 추가했습니다(`tools/uim.py`, `tools/uimg.py`).

## 그림 글자
- 텍스처는 GIM(index4/index8/RGBA, 스위즐)입니다(`tools/gim.py`). 디스크 안 GIM 3,669장을 모두 꺼내 글자가 있는 텍스처를 자동 검출하고(`tools/textdetect.py`, `tools/texseg.py`, `tools/texocr.py`) 하나씩 확인했습니다.
- 텍스처마다 원래 글자 상자의 위치·높이·색·외곽선을 측정해 지우고, 같은 높이로 한글을 다시 그립니다(`tools/texdraw.py`, `tools/texapply.py`). 흰 탭 위 검은 글씨(`inv`), 글로우, 선택 상태 등의 옵션이 있습니다. 아주 작은 글자는 갈무리 비트맵 글꼴을 원래 크기로 씁니다.

## 동영상
- PMF(H.264) 동영상의 일본어 자막 영역을 지우고 한글을 합성한 뒤, 해당 GOP만 x264로 다시 인코딩해 원래 바이트 위치에 넣습니다. 크기가 넘치면 양자화 값을 올려 다시 시도합니다(`tools/pmf.py`, `tools/mvsub.py`).
- PSP 하드웨어 디코더와 맞추기 위해 재인코딩 구간도 원본 AUD·SPS·PPS·SEI를 바이트 그대로 둡니다. x264 슬라이스는 그 시점의 원본 PPS(id 0)에 맞춰 frame_num 비트 수·pps_id·slice_qp_delta·가중 예측 표를 다시 쓰고, 남는 공간은 cabac_zero_word로 채웁니다(`tools/pmf.py`의 `reslice0`). 그래서 슬라이스 데이터 말고는 원본 스트림과 구조가 같습니다.
- 타이틀 동영상은 로고를 가리지 않도록 아래에 작은 한글 부제를 넣었습니다.
