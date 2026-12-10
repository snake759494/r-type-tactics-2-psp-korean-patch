# 빌드 방법

필요한 것: Python 3, Pillow, NumPy, pycdlib. 동영상 자막에는 PyAV와 x264, 에뮬레이터 확인용으로 websocket-client.

1. 저장소 루트에 원본 ISO `R-Type Tactics II - Operation Bitter Chocolate (Japan) (v1.05).iso` 를 둡니다.
2. ISO를 풀고 아카이브를 해제합니다. `python tools/extract_iso.py` → `work/iso`, `python tools/extract_cmn.py` → `work/cmn`, `python tools/dump_gim.py` → `work/gim`
3. 복호화한 실행 파일을 `work/eboot_plain.bin` 에 둡니다.
4. `python tools/extract_text.py` 로 원문 배치를 만들고, 번역문을 `translation/batches/*_ko.json`(`{"id": "번역문"}`)으로 둡니다. 그림 글자 사양은 `translation/tex/<텍스처ID>.txt`(`키|한글|옵션`), 동영상 자막은 `translation/movie/*.json`, 실행 파일 기본 이름 사전은 `translation/ebnames.json` 입니다. (대본·사양은 저장소에 포함하지 않습니다.)
5. 저장소 루트에 `NanumSquareNeo-cBd.ttf`·`NanumSquareNeo-dEb.ttf`·`NanumSquareNeo-eHv.ttf` 를, `fonts/` 에 `Galmuri7.ttf`·`Galmuri9.ttf`·`Galmuri11-Bold.ttf`·`Galmuri11-Condensed.ttf` 를 둡니다.
6. 빌드합니다. `python tools/build.py` → `R-Type Tactics II - Operation Bitter Chocolate (Korean).iso`
7. `python tools/check.py translation/batches/bNN.json` 으로 번역문을 검사하고, xdelta를 만듭니다.
   `xdelta3 -e -0 -S none -s "원본.iso" "Korean.iso" RTypeTactics2_KR.xdelta`

`tools/emu.py`·`tools/ppsspp_rpc.py` 는 PPSSPP 디버거(WebSocket)로 에뮬레이터를 조작하고 화면을 캡처하는 도구이며, `tools/ram.py`·`tools/units.py` 는 확인 작업용 메모리 덤프·유닛 상태 표시 도구입니다.
