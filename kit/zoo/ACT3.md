# 온몸 새 동작 48개 (`act3.py`, 2026-12-29)
샷 JSON 의 `a` 에 이름만 쓰면 된다. 의자·문·이불 같은 딸린 물건은 저절로 나온다. 웃는 눈은 `act.base` 의 `clear_eyes` 를 그대로 거친다.

| 이름 | 동작 | 이런 이야기에 |
|---|---|---|
| chairtalk / chairsigh | 의자에 앉아 말하기 / 한숨 | 상담·사연 도입 / 돈 걱정, 자식 걱정 |
| floortalk | 양반다리로 말하기 | 안방 수다, 옛날이야기 |
| flop | 털썩 주저앉기 | 충격 소식, 다리 풀림 |
| fallback | 뒤로 벌러덩 | 반전, 첫 3초 |
| floorlaugh / kneeslap | 바닥 치며 / 손뼉 치고 무릎 치며 웃기 | 웃긴 결말 |
| wail | 땅 치며 울기 | 억울한 사연 |
| pressure / pill / pant / wipe | 혈압 재기 / 약 먹기 / 헐떡이기 / 식은땀 닦기 | 건강 |
| sleep / bedphone | 코 골며 자기 / 이불 속 휴대폰 | 수면 / 새벽 문자, 몰래 연락 |
| sebae | 큰절 | 설, 사과, 부탁 |
| mopping / vacuum / serve | 걸레질 / 청소기 / 밥상 내밀기 | 집안일 다툼, 시댁, 황혼 |
| stepscold / akimbo / crosshuff | 삿대질 / 허리손 째려보기 / 팔짱 끼고 홱 | 부부 싸움 |
| peek / eavesdrop | 문 뒤 엿보기 / 엿듣기 | 비밀, 바람, 자식 통화 |
| stroll / hike / stairs | 뒷짐 어슬렁 / 지팡이 등산 / 계단 오르기 | 은퇴, 산악회, 무릎·숨 |
| backcry | 등 돌리고 울기 | 이별, 서운함 |
| count | 손으로 세기 | '첫째, 둘째', 순위 |
| eyepoint browpoint lippoint nosepoint earpoint | 눈꼬리·이마·입술·콧방울·귓불 짚기 | 관상 부위 설명 |
| mirror / lens | 거울 보며 얼굴 만지기 / 돋보기 | 관상 도입 / 자세히 보기 |
| photo / trot / busdance | 사진 찍기 / 트로트 / 관광버스 춤 | 여행, 모임 |

## 둘이 하는 동작 (`이름_a` 하는 쪽, `이름_b` 받는 쪽)
같은 샷 `cast` 에 둘을 넣으면 손이 상대 몸·가운데 자리를 찾아간다. **a 가 화면 왼쪽.** 본보기 `act3_pairs.json`.
- massage 어깨 주무르기: a 를 b **바로 뒤**에 (`x` 차이 .2, a `y` .34). a 가 b 보다 커야 보인다
- hug 어깨동무, comfort 등 두드리기: `x` 차이 .54
- tug 리모컨 다툼 `x` 차이 .6, give 봉투 건네기 `x` 차이 .54 (봉투는 1.12초에 손이 바뀐다. 둘의 시작을 맞춰야 하니 `skip` 은 같게)
- 키가 비슷한 둘로. 곰+토끼 tug 는 곰 손이 토끼 얼굴 앞에 온다. 까치는 상대에게 손을 못 뻗으므로 짝 동작은 **받는 쪽(massage_b, hug_b)** 만

## 까치
앉기·눕기·절·넘어지기는 `mag` 값으로 따로 만든 자세다. 얼굴 짚기는 날개로 가리는 정도라 lippoint·nosepoint·count·mirror 대신 eyepoint·earpoint·lens 를 쓴다. pressure 는 커프가 안 나온다.

## 새 키 (grip.py)
- `post=(이름,세기,{덮어쓰기})` stand chair floor cross kneel crawl lie back. 길이는 다리 길이 배수라 체형이 달라도 같다
- `at=((손,기준,자리,손바닥쪽,손끝쪽,세기[,손끝으로]),…)` 기준: h 얼굴부위 · s 어깨에서 · k 무릎 · g 바닥 · b 배 · arm 팔짱 · bk 등 뒤 · hip 허리 · z 무대 · m 둘 사이 · p 상대
- `ex=((물건,…),…)` stool desk monitor mat pillow blanket bubble cuff pill door step · `mag` 까치 전용(`drop` 배가 닿는 높이, `tip` 앞뒤로 눕히기)
- 손 물건 추가: lens mirror mic remote envelope towel water rag stick vacuum table
- 이어 돌리는 동작은 `LOOP3` (film.py 의 LOOP 에 더해야 되감기지 않는다)

점검: `physcheck.py 이름 동작` 에서 stairs 의 '발뜸', wipe 의 '쥠' 은 일부러 그런 것(계단 디딤, 손등에 얹은 수건).

## 촬영 때 조심
- film.py 는 동작의 76% 를 넘으면 36% 로 되감는다. give_a/b(봉투가 되돌아감)·flop·fallback·sebae 는 샷 길이를 동작 길이의 76% 안으로(give 1.9초, flop 1.9초, fallback 2.1초, sebae 2.5초), stairs·hike 등 `LOOP3` 는 LOOP 에 더한 뒤에 쓴다
- 양 akimbo·lens·wipe·stepscold·hug_a 는 허리손이 털에 묻힌다(zoo-check 손몸 .4). 클로즈업은 피한다
