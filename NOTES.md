# lab/motion 진행 (동작 자연스러움) — 2026-12-29 04:25 멈춤
- 한 것: life.py 공통 몸짓 층(동물별 성격), nature.py 발 붙이기 두 줄, film.py 왕복 재생 없앰, act·act2 손질, 물리 점검·그림 확인(labout/mot1, mot2)
- 남은 것: 마지막 두 커밋 뒤 전체 zoo-check 는 안 돌림(tiger·sheep·dog 의 dizzy·cry 만 확인). 개·양 text 0.27초 한 장 손 겹침(.18)
- 남은 것: 곰·거북이 긴 샷의 bow·shrug·oops·idle 에 1~1.7초 거의 멈춘 구간, 까치는 다리가 덜 움직임
- 다음: 실제 이어진 영상(여러 장)으로 속도감 확인. 정지 그림과 그래프로만 봤다
- 도구: `python3 life.py graph bear,rabbit all 5` = 5초 샷 기준 전/뒤 점수
