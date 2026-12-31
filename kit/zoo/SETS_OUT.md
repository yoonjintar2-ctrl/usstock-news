# 바깥·특수 무대(`sets_out.py`)와 소품 창고(`objects.py`)
한눈에 보기: `docs/palja/sets_out.jpg`, `docs/palja/objects.jpg`

## 무대: 샷의 `"set"` 에 이름을 쓴다(`film.py` 가 찾아 쓴다)
| 이름 | 무대 | 어울리는 편(1월) | 쓸 때 |
|---|---|---|---|
| taxi | 밤 택시, 앞에서 본 안쪽 | A47 A26 | `frame:"mid"`. 손님 x -.38 y .05, 기사 x .34 y -.82, 둘이면 `"cx":0.06` |
| taxi_view | 뒷자리에서 앞을 봄 | A47 A26 | `frame:"mid"`,`"cx":0`. 기사 x -.32 y .55 turn 180. **백미러에 기사 얼굴이 진짜로 비친다**(백구는 얼굴이 보이고, 여우처럼 작으면 이마만 보인다) |
| dream | 꿈속 복도, 금빛 문 하나 | A23 | 금빛 문은 화면 오른쪽 |
| funeral | 장례식장 빈소 | A49 B35 | 둘일 때 사이로 영정(얼굴 없음)이 보인다 |
| wedding | 예식장 입구 | A42 | 오른쪽 접수대에 축의금 상자 |
| entry | 아파트 현관 | A34 | 낯선 구두는 화면 오른쪽 아래(x .60 y .98). 구두가 주인공이면 배우를 왼쪽(x -.3)에 |
| busin | 낮 버스 안 |  | 통로에 선다 |
| trail | 등산로 쉼터(평상·김밥) | 등산 모임 | |
| summit | 산 정상, 글자 없는 표지석 | 등산 모임 | 돌은 화면 오른쪽 |
| yard | 시골 마당, 장독대, 감나무 | 옛날이야기 | |
| market | 재래시장 골목 | 돈·이웃 | |
| park_fall · park_spring | 단풍 공원 · 벚꽃 공원 | 황혼 연애 | 벤치는 오른쪽 뒤 |
| playground | 밤 놀이터와 가로등 | 비밀 이야기 | |
| sunrise | 새해 해맞이 바닷가 | 새해 | 해는 둥근 원과 부드러운 번짐뿐(줄무늬 없음), 화면 오른쪽 |

- 배우는 x·y 0 근처, 둘은 x ±.33. 자리 계산은 `SETS_IN.md` 와 같다. 조명은 이 파일의 `LOOK`.
- 점검: `lab.sh 가지 꼬리표 "py:sets_out.py:taxi+dream,540,0+1"` (0 한 마리, 1 두 마리, 2 mid. 다섯째 인자로 동물을 통일)
- 렌더 시간(여우 full 540폭, 같은 기계에서 hall 대비): dream 1.11, wedding 1.11, entry 1.12, busin 1.10, funeral 1.03, taxi 1.07, 바깥 무대 0.75~1.0배.
- 새 바깥 무대는 `far(그림)` 먼 배경, `ground`, `tree`, `rock`, `leafcloud`, `mums`, `daylight()` 를 이어 쓰면 된다.

## 소품 68개
- **아침 편 그림**: `video/palja/props/obj3d/이름.webp`(900px 투명). 대본 `props` 에 `"e":"obj3d/이름"` 으로 쓴다.
- **3D 무대 안**: `import objects; objects.put('phone',(x,y,z),(0,0,회전),1.)` (실물 크기, 단위 m)
- **다시 뽑기**: `python3 objshot.py 이름 출력.webp`. 각도는 각 함수 위 `@obj(이름, 좌우각, 위아래각)`.
- 글자를 바꿔 뽑을 수 있는 것: `phone(kind)`, `money_envelope(word)`, `bp_monitor(hi,lo,pulse)`, `glucose_meter(val)`, `thermometer(val)`, `atm(msg)`, `front_door(num)`.
- 지폐·화투는 새로 그린 무늬다. 실제 도안·상표로 바꾸지 않는다.

| 이름 | 물건 | 1월 편 |
|---|---|---|
| `phone` | 휴대폰(말풍선 대화) | 모르는 전화·문자 |
| `phone_call` | 휴대폰(모르는 전화) | B47 B04 |
| `phone_lock` | 휴대폰(잠금 화면 알림) |  |
| `cash` | 만 원권 느낌 지폐 다발 | A23 |
| `money_envelope` | 돈 봉투(지폐가 삐져나온 흰 봉투) | A49 |
| `gift_envelope` | 축의금 봉투 | A42 |
| `bankbook` | 통장 | B35 |
| `receipt` | 영수증 |  |
| `seal` | 도장과 인주 |  |
| `will` | 유언장 봉투와 도장 |  |
| `invitation` | 청첩장 | A42 |
| `piggybank` | 돼지 저금통 |  |
| `pill_bag` | 약봉지 |  |
| `pill_bottle` | 알약통 |  |
| `eye_drops` | 안약과 무좀약(똑같이 생긴 작은 병 다섯) | B24 |
| `foot_drop` | 무좀약 한 병 | B24 |
| `cold_medicine` | 감기약 상자와 알약 판 | B19 |
| `bp_monitor` | 혈압계(위 138 아래 86) |  |
| `glucose_meter` | 혈당기(108) |  |
| `massager` | 안마기(두드리는 방망이) |  |
| `thermometer` | 체온계(38.2도) |  |
| `scale` | 저울(체중계) |  |
| `clinic_chair` | 병원 진료 의자 |  |
| `remote3` | 리모컨 |  |
| `magnifier` | 돋보기 |  |
| `glasses` | 안경(돋보기 안경) |  |
| `hand_mirror` | 손거울 |  |
| `key` | 열쇠 꾸러미 |  |
| `doorlock` | 도어락 | A34 |
| `front_door` | 아파트 현관문 |  |
| `fridge` | 냉장고 | B20 |
| `bedding` | 개어 놓은 이불과 베개 |  |
| `dress_shoes` | 남자 구두 한 켤레(낯선 구두) | A34 |
| `album` | 졸업 앨범(한 자리만 비었다) | A55 |
| `gift_box` | 축의금 상자 | A42 |
| `gavel` | 판사봉 | A34 |
| `atm` | 현금 인출기(거래할 수 없습니다) | B35 |
| `wood_face` | 나무로 깎은 얼굴(코만 금빛) | A06 |
| `nail_clipper` | 손톱깎이와 손톱 | A17 |
| `backpack` | 등산 배낭 |  |
| `trekking_poles` | 등산 지팡이 한 쌍 |  |
| `cane` | 나무 지팡이 |  |
| `hiking_boots` | 등산화 한 켤레 |  |
| `kimbap_box` | 김밥 도시락 |  |
| `thermos` | 보온병 |  |
| `mix_coffee` | 믹스커피 |  |
| `tteokguk` | 떡국 한 그릇 |  |
| `cake` | 생일 케이크 |  |
| `hwatu` | 화투 느낌 패(새로 그린 무늬) |  |
| `lucky_bag` | 복주머니 |  |
| `yeopjeon_string` | 엽전 꾸러미 |  |
| `almanac` | 사주 책력 | A02 |
| `fan` | 부채(삼태극 둥근 부채) |  |
| `bouquet` | 꽃다발 |  |
| `ring_box` | 반지함 |  |
| `zodiac_rat` | 쥐띠 나무 조각 |  |
| `zodiac_ox` | 소띠 나무 조각 |  |
| `zodiac_tiger` | 호랑이띠 나무 조각 |  |
| `zodiac_rabbit` | 토끼띠 나무 조각 |  |
| `zodiac_dragon` | 용띠 나무 조각 |  |
| `zodiac_snake` | 뱀띠 나무 조각 |  |
| `zodiac_horse` | 말띠 나무 조각 |  |
| `zodiac_sheep` | 양띠 나무 조각 |  |
| `zodiac_monkey` | 원숭이띠 나무 조각 |  |
| `zodiac_rooster` | 닭띠 나무 조각 |  |
| `zodiac_dog` | 개띠 나무 조각 |  |
| `zodiac_pig` | 돼지띠 나무 조각 |  |
| `zodiac_all` | 열두 띠 나무 조각 한 벌 |  |

## 택시 편에서 정한 구도 (2026-12-31, `2027-01-03-b`)
- `taxi` 는 `"frame":"mid","focus":1`(기사 기준). 'close' 는 카메라가 계기판 속에 들어가 까맣게 나온다. 손님 강조 `cx -.25, zoom 1.12, head 330` · 기사 강조 `cx .25` · 둘 다 `cx .05~.10, head 450~470`(자막이 손님 얼굴을 안 가림).
- 백미러 확대 `taxi_view, mid, cx .10, zoom 1.6, head 1050`. 기사 몸은 화면 밖이라 점검기가 잘림·가림을 띄운다(그림 보고 FORCE=1).
- 옷 `driver`(모자)·`driver_off`(모자 벗음), 자리는 그대로 두고 몸만 돌리기 `"sturn":-35`. 동작 gossip drivetense mirrorpeek capoff deadpan caughtphone.
