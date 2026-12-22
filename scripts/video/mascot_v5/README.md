# 마스코트 v5 (2026-12-22, 캐릭터 바이블 6면도 기준)
- 켜기: 이 폴더에 `ON` 파일을 만들고 push. 끄기(되돌리기): `ON` 삭제. 끈 상태에선 기존 v4 그대로.
- 켜지면 `daily.sh setup` 이 /home/claude/mascot3d_v5 를 만들고(v4 usb_mascot.py → usb_base.py, 이 폴더 파일을 덮음), `daily.sh top3d` 가 그걸 쓴다. 썸네일 마스코트(ev/host_A.png)도 바뀐다. SOXL 칩 마스코트는 v4 뼈대를 계속 쓰므로 영향 없음.
- 손 모양: `SHAPE`(relax open up fist point thumb in back shh), 동작별 연결은 gestures.py `HAND`. 새 동작 `thumb`(엄지+윙크).
- 규칙: 고리 구멍은 아래, 외곽선 없음, 눈은 A안(무광·반사점 1개), 가슴은 체커 무늬. LIGHT 값은 무시하고 v5 스튜디오 조명(V5_GAIN 으로 밝기).
- 속도: 450px·8spp 장당 약 3초(같은 환경의 v4 약 8초).
