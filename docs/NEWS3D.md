# 아침 신문 3D 사진 (A안) — 12/30 발행인 선택

발행인: "A안으로 하자. 글이 가장 잘 읽히고 빠르게 매일 할 수 있어서. 대신 퀄리티는 매일매일 새롭게 3D로 렌더링하면서 정말 좋은 퀄리티를 유지해." → **그날 소식에 맞춰 매일 새 장면을 짠다. 어제 그림 파일을 다시 쓰지 않는다.**

## 화면
- 대본에 `"layout": "photo"`, 장면마다 `"pic": "이름"`(줄마다 바꾸려면 `["a","b"]`), 표지는 `thumb.pic`(기본 `cover`). 숫자판(board) 장면은 그림 없음.
- 제목 한 줄(18자 안팎) → 3D 사진 → 표 2~4줄([왼쪽 작은 글씨, 오른쪽 큰 글씨]) → 자막. 표의 음수는 `-1.6%` 로 쓰면 ▼ 로 바뀐다.
- 사진 한 장이지만 깊이 그림(`_z.png`)으로 앞뒤가 따로 움직여 카메라가 도는 것처럼 보인다.

## 하는 법 (본보기 video/scene3d/2026-12-30/, 완성 그림 img/n3/2026-12-30/)
1. `video/scene3d/D/<이름>.py` 를 장면 수만큼(표지 포함 8~11개) 쓴다. 첫 줄 `from kit import *`, 끝 줄 `shoot(cam, tgt, lens)`.
2. `python3 scripts/video/news3d/n3.py D --draft` (한 장 3~20초) → `/tmp/n3d/sheet.jpg` 를 Read 로 보고 고친다. **잘림, 떠 있는 물건, 무슨 그림인지 한눈에 안 들어오는 것**을 고칠 때까지 최대 3번.
3. `python3 scripts/video/news3d/n3.py D` (한 장 1~3분, 백그라운드 timeout 3600000) → `img/n3/D/*.jpg·_z.png` 를 commit·push.
4. 실패한 그림이 있어도 영상은 나간다(그 장면만 글자 화면). bpy 가 없으면 `pip install -q bpy==5.2.3 opencv-python-headless --break-system-packages`.

## 소품 (scripts/video/news3d/kit.py)
- 시장: `cross('^GSPC')`(50일·200일선 실제 값) `bars(x,y,실제숫자목록)` `ribbon` `arrow` `gauge(x,y,z,0~1)` `text3d('5%')` `siren` `coins` `goldbar` `barrel`
- 기술: `rack`(서버, openslot·alert) `chip` `ram` `thief` `lock(opened=)`
- 정책·월가: `capitol` `bank`(연준·거래소) `podium` `gavel` `chair` `mic` `paper` `calendar` `clock(h,mi)`
- 세상: `ship` `plane` `house`
- 기본: `box cyl ball lathe tube` + `grp(new(함수), x,y,z,rz,s)` 로 묶기. 없는 물건은 장면 파일 안에서 직접 만들고, 잘 된 것은 kit.py 에 옮겨 소품을 늘린다(한 주에 두세 개).

## 품질 기준
- 이야기 하나 = 물건 두세 개. 빨강(`acc`)은 **주인공 한 곳**에만. 상승·하락을 빨강·초록으로 나누지 않는다.
- 같은 소품이라도 이틀 연속 같은 구도로 쓰지 않는다. 표지는 그날 킥을 가까이, 크게.
- 흰 건물이 많은 장면은 `key=.85`(하얗게 날아감 방지). 카메라가 움직일 여백으로 물건을 화면 끝에서 8% 안쪽에 둔다.
- 실존 인물 얼굴·회사 로고·깃발·캐릭터는 만들지 않는다. 막대·선은 실제 숫자만. 글자는 숫자·기호만.
- 전쟁·사고 소식은 피해 장면이 아니라 영향을 받은 물건(배, 비행기, 기름통)으로 그린다.
- 장면 파일을 고치면 그 그림만 다시 그려진다. 12/30 실측: 1200×720 한 장 약 1분 반(샘플 112), 이후 기본 80 으로 더 빠름.
