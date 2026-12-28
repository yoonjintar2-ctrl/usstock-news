# 마스코트 v5.2 (2026-12-29, 발행인: 질감·동작 자연스러움·동작 다양화)
- 켜져 있음(`ON`). 되돌리기 = `ON` 삭제 → 옛 v4. `daily.sh setup` 이 /home/claude/mascot3d_v5 를 만들고 `top3d.py mascot` 이 talk_render3.py 를 쓴다.
- **motions.py** 동작 98가지(열쇠 자세로 적음) + RULES(말뜻 → 어울리는 동작 후보) + 날짜마다 순서가 도는 deck. 한 영상 안에서는 같은 동작을 다시 쓰지 않는다(USED).
- **talk_render3.py** 스프링(몸 느리게·손 빠르게·눈 먼저), 예비동작, 착지 눌림, 숨·무게중심, 한글 홀소리 입 모양(ㅗㅜ 오므림, ㅣㅡ 옆으로, ㅁㅂㅍ 다묾). `DRY=1` 이면 고른 동작만 찍어 본다. `PLAN=json` 으로 직접 지정.
- **usb_mascot.py** 발은 바닥에 고정, 무릎·골반·팔꿈치·어깨가 움직임. pose 새 값: sway sink twist spin foot_l/r round wide.
- 새 동작 추가: `m('이름', 길이, A=[(초, 바깥, 앞(-), 위)…], …)` 한 줄 → RULES 에 이름을 넣는다. 손은 x 0.17 넘게 벌리면 잘림 방지로 막힌다.
- 규칙: 고리 구멍은 아래, 외곽선 없음, 눈 A안(무광·반사점 1개), 가슴 체커. 색으로 오름·내림을 나타내지 않고 몸짓(rise·climb·rocket / fall·slide_down·slip)으로.
