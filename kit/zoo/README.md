# 소곤수첩 3D 동물 (Blender bpy, Cycles CPU)
- `zoo.py` 공용 엔진: SDF 조각(mesh_sdf, ell, smin/smax), 재질 mat(), 털 Fur(스프링·바람), 관 tube/bez/lathe, 무대 stage(), 렌더 shot(). **모두가 함께 쓰니 고치지 말 것**(필요하면 자기 파일 안에서 상속·덮어쓰기).
- `tiger.py` 기준 캐릭터. 새 캐릭터는 이 파일을 복사한 `<이름>.py` 하나로 만든다. 클래스 이름 `Char`, 생성 `Char(q)`(q=털 양 배율), `pose(q,T,dt)` 는 호랑이와 같은 키(x z sq lean twist yaw pitch roll hx hz jaw smile brow tilt puff lu ll cu gx gz pup ear tail breath wind hands hrot leg fx)를 받아야 `act.py` 의 29개 동작이 그대로 돈다. 없는 부위(까치 귀 등)는 비슷한 뜻으로 바꿔 쓴다. 손 좌표는 옛 좌표계라 hmap() 으로 자기 몸에 맞게 옮긴다.
- 확인: `nice python3 pvc.py <이름> <폭px> [동작,동작]` → `pv_<이름>/동작.png`, `pv_<이름>.jpg`(왼쪽 위가 기준 그림). CPU 가 2개뿐이라 폭 240~360, 8표본으로만. 큰 렌더 금지.
- 겪은 함정: 털 법선은 바깥이어야 함(mesh_sdf 결과 그대로). 털색은 여러 번 튕기며 밝아지니 G·B 를 실제보다 낮게. 눈꺼풀은 lidv 공식. 색은 선형값.
