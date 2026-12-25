# 소곤수첩 등장인물 3D 프리셋

**사용 보류(2026-12-25 발행인 지시)**: 발행인이 예시 영상을 확인하고 승인하기 전에는 올리는 영상에 쓰지 않는다. 승인 뒤에도 당분간은 이 캐릭터가 나오는 영상마다 발행인이 확인한 다음 올린다.

직접 짠 코드(Blender Cycles, `kit/zoo`)로 만든다. Canva·유료 서비스는 쓰지 않는다.

- 캐릭터 8: `tiger` 호랑이 아저씨 · `magpie` 까치 아주머니 · `bear` 곰 아저씨 · `deer` 고라니 언니 · `rabbit` 토끼 할머니(시어머니) · `fox` 여우 여사(친구·첫사랑) · `raccoon` 너구리 아저씨(돈 빌리는 친구) · `dog` 백구 아들·사위. 다른 인물은 반드시 다른 동물. 이름 뒤 `_home` = 집 안 차림(호랑이 모자 벗음, 까치 헤어롤).
- 동작 56개: `kit/zoo/act.py` + `act2.py`(말하기 talk happy scold gossip phone phonelaugh shytalk, 물건 text money eat drink 포함).
- **무대와 샷 연출(본보기 `video/palja/sample-1.json`)**: 장면에 `"shots":[{"line":0,"set":"hall","cast":[{"c":"magpie_home","a":"gasp","x":0.5,"y":0.97,"h":1180}],"z":[1,1.05],"snd":"sting"}]`. 줄마다 무대·동작·카메라가 바뀐다. 무대 `hall` 밤 복도 · `room` 밤 안방 · `living` 아침 거실(`kit/zoo/sets.py`, Actions `zoo-set`). h 1100~1250 전신, 1400~1650 얼굴 가까이. 둘이 설 때 x .27/.73, h 1080. snd: door sting spark fail knock tip.
- 완성 클립: 릴리스 `zoo-clips`의 `캐릭터_동작.webm`(투명, 720×1080, 15fps)과 확인용 `.jpg`. `palja.sh setup`이 `video/palja/clips/`로 받는다. 받은 목록에 없는 클립은 쓰지 않는다.
- 다시 렌더: Actions `zoo-render`(chars, acts). 클립 하나 약 20분, 한꺼번에 15개씩.
- 장면에 넣기: `"cast":[{"c":"tiger","a":"laugh","x":0.32,"y":0.70,"h":780,"line":0,"flip":0}]`. x·y는 발 위치(화면 비율), h는 키(px), line은 그 줄이 시작될 때 등장. `img`와 함께 쓰면 그림 위에, 없으면 단색 장면 위에 선다. 배경 그림에 이미 동물이 있으면 겹치지 않게 한다. 처음 쓸 때는 `still`로 자막과 겹치는지 꼭 본다.
- 자막이 화면 75% 높이에 있으니 한 명은 y 0.70·h 780, 두 명은 x 0.30·0.72, y 0.70·h 620 정도가 알맞다. 어두운 바탕보다 밝은 bg(cream, teal)가 잘 보인다.
- 실사풍 사람(`kit/zoo/human`)은 비교용 시제품. 사용자가 쓰자고 하기 전에는 영상에 넣지 않는다.
