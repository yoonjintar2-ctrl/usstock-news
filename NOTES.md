# lab/explain 이어받기 (2026-12-29)
1. 한 것: 의학 근거 웹 확인 끝(서울아산병원 인체정보, 질병관리청, MSD, NIDDK, CDC, NHLBI, Hopkins 등). kit/zoo/explain3d.py 에 몸속 장면 18개(heart vessel brain knee spine kidney liver stomach colon polyp prostate eye ear airway vein leg pancreas tooth) 초안. 아직 한 번도 그려 보지 않음.
2. 다음: 같은 파일에 face(관상 흉상)·zodiac·calendar·palm·coins·bankbook 과 찍기 부분(main: sheet/clip/unpack/quick) 추가.
3. 그다음: `/home/claude/lab.sh lab/explain ex1 "py:explain3d.py:sheet,heart,vessel,…"` 로 점검표를 보고 고친다. clip 은 색+투명도 아틀라스 jpg 한 장 → 여기서 unpack 으로 webm(투명)+webp.
4. 결과는 video/palja/props/ex3d/ (전체 12MB 이하), 설명서 kit/zoo/EXPLAIN3D.md.
5. 규칙: 방사형 줄무늬 금지, 징그럽지 않게, 로컬 렌더 금지.
