# lab/explain 이어받기 (2026-12-29 오전)
1. 한 것: kit/zoo/explain3d.py 장면 24개(몸속 18 + face zodiac calendar palm coins bankbook) 모두 그려 보고 고침. 점검표 /home/claude/labout/exB·exC.
2. 하는 중: Actions 로 clip(1080, 28장)을 꼬리표 exd1·exd2 로 그림 → `lab.sh lab/explain exd1 wait` 로 받는다.
3. 다음: 받은 jpg 를 `python3 explain3d.py video/palja/props/ex3d unpack,받은.jpg,이름` 으로 webm(투명)+webp. 전체 12MB 이하(crf 로 조절).
4. 그다음: 눈으로 확인, kit/zoo/EXPLAIN3D.md 쓰기, 보고.
5. 규칙: 방사형 줄무늬 금지(눈 장면의 흩어진 빛도 안개로 바꿈), 로컬 렌더 금지, 시세 봇이 이 가지에 커밋하니 push 전에 fetch·merge.
