# PTCE 약 이름 플래시카드

에빙하우스 망각곡선 기반 간격 반복(SM-2)으로 PTCE 상위 처방약 200개의
성분명(generic)·상품명(brand)·계열·용도를 외우는 웹앱.

- 라이브: https://jeonck.github.io/ptce-drug-flashcards/
- 카드 200개, 12개 카테고리 (심혈관·당뇨·항생제·정신신경 등)
- 채점(몰라/어려워/알아/쉬워)에 따라 복습 간격 자동 조정: 10분 → 1일 → 6일 → 난이도 계수만큼 증가
- 하루 새 카드 개수 설정 (기본 25개), 카테고리 필터, 방향 전환(성분명↔상품명)
- 발음 듣기 (`audio/`의 음성 파일 또는 기기 음성, 아이폰은 음성 파일이 기본), 키보드 단축키 (Space, 1–4)
- 암기 노하우: 카드마다 이름 고리 한 줄, 단계별 힌트, 끝말 표(답 가리기), 끝말 함정, 헷갈리는 쌍
- 진행 상황은 브라우저 localStorage에 저장, JSON 내보내기/가져오기 지원

## 빌드

약 데이터 원본은 `../medical-prep/drug-flashcards.csv`, 암기 노하우 내용은 `tips.json`(카드를 추가하면 `hooks`에도 한 줄 추가). 수정 후:

```bash
python3 build.py   # index.html 재생성
python3 make_audio.py   # 새 카드의 발음 파일 생성 (pico2wave, ffmpeg 필요)
```
