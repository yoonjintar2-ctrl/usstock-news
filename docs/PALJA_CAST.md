# 소곤수첩 등장인물 3D (새 체형판)

**사용 보류(2026-12-25 발행인 지시)**: 발행인이 예시 영상을 확인하고 승인하기 전에는 올리는 영상에 쓰지 않는다. 승인 뒤에도 당분간은 이 캐릭터가 나오는 영상마다 발행인이 확인한 다음 올린다.

직접 짠 코드(Blender Cycles, `kit/zoo`)만 쓴다. Canva·유료 서비스는 쓰지 않는다. 옛 투명 클립(`zoo-clips`)과 `cast` 방식은 옛 디자인이라 쓰지 않는다.

- 캐릭터 8: tiger bear deer dog fox raccoon rabbit magpie. 몸은 `nature.py`의 `BP` 표(동물마다 다른 뼈대·살·크기), 머리는 각 `tiger.py` 등.
- 옷은 상황에 맞을 때만(`wear`). 기본은 옷 없음. 지금 있는 옷: 네발짐승 `pajama`, 까치 `vest` `rollers` `sun`(+로 겹침). 실내에서 패딩 금지, 가발·기본 머리 모양 금지. 새 옷은 `wardrobe.py`에 몸 껍질 방식으로 만든다.
- 동작 56개: `act.py`+`act2.py`. `act2.py`를 고친 뒤 `python3 w_pa.py`.
- **물리 규칙(`grip.py`)**: 물건은 손바닥에 붙여 쥔다(통화 `call`, 문자 `phone`, `money` `cup` `kimbap`), 손목 꺾임 한계, 손 순간이동 금지, 두 손·팔·몸통 겹침 금지, 발은 바닥에. 새 물건은 `hold()`에 쥐는 법을 먼저 정한다.
- **점검 필수(`physcheck.py`)**: 동작·옷·체형을 바꾸면 Actions `zoo-check`(무료, 동물 7종 × 전체 동작)를 돌려 로그의 `CK` 줄에 남은 문제를 고친 다음 촬영한다. 까치는 구조가 달라 대상이 아니므로 `ntest.py`로 눈으로 본다. 촬영 뒤에도 장면마다 손·물건·발·옷깃을 확대해서 본다.
- 촬영: `palja.py SPEC VOICE OUT shots`가 `video/palja/film/KEY.json`을 만든다 → Actions `zoo-film`(key, only, test=1 은 장면당 한 장) → 릴리스 `zoo-film` → `palja.sh film KEY`로 받기 → `"film":1` 대본으로 합치기. 본보기 `video/palja/sample-1.json`. 무대와 캐릭터를 한 장면으로 계산해 그림자가 진짜로 생긴다.
- 실사풍 사람(`kit/zoo/human`)은 비교용 시제품이며 쓰지 않는다.
