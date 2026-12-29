# 설명용 3D (explain3d.py) 쓰는 법
"어디가 어떠면 어떤지"를 소리와 함께 한눈에 보여 주는 그림. 완성품은 `video/palja/props/ex3d/`.
- `이름.webm` 투명 배경 1080×1080, 15fps, 28장(약 1.9초). 앞쪽이 정상, 뒤쪽이 문제 상태다. 끝나면 마지막 장을 `이름_1.webp` 로 붙들어 둔다.
- `이름_0.webp` 정상, `이름_1.webp` 문제(투명 900px). 나란히 놓으면 전·후 비교가 된다.
- 한눈에 보는 모음판: `_board.jpg`(왼쪽 정상, 오른쪽 문제). 완성품은 29벌이고 face_tour 만 36장이다.
- 글자는 그림에 없다. 이름표·화살표는 편집에서 붙인다. 짙은 단색 바탕(예: #28344A)에서 가장 또렷하다.

## 장면과 뜻
| 이름 | p 0 → 1 | 선택 |
|---|---|---|
| heart | 뛰는 심장 → 심장 겉 혈관이 막혀 끝이 거무스름, 박동 약해짐 | |
| vessel | 깨끗한 혈관 → 기름때 → 피떡으로 막힘 | clot=0 이면 피떡 없음, tia=1 이면 기름때는 그대로인 채 피떡만 생겼다 풀림(파일 vessel_tia) |
| brain | 정상 → 쪼그라들고 고랑이 넓어짐 | glow=front·top·back·side·small(소뇌)·memory |
| ear | 소리 신호가 지나감 → 달팽이관이 꺼져 신호가 끊김 | |
| prostate | 소변이 시원히 나감 → 커진 전립선이 길을 조여 소변이 남음 | |
| eye | 빛이 망막에 모임 → 렌즈가 뿌예져 빛이 흩어짐(백내장) | |
| airway | 자는 옆얼굴, 숨길 트임 → 혀뿌리·목젖이 처져 좁아짐 | |
| knee spine kidney liver stomach colon polyp vein leg pancreas tooth | 연골 닳음 / 디스크가 신경 누름 / 작아지고 거칠어짐 / 지방간(p .5)→굳은 간(p 1) / 궤양 / 용종 / 용종 확대 / 판막 고장·역류 / 하지정맥류 / 인슐린 줄어듦 / 잇몸 내려앉음 | |
| face | 점토 흉상 | sex=m·f, on=빛낼 곳(-로 여럿), mole=점 자리, tour=1 여덟 곳 차례로, chg=바꿀 생김새(a→b) |
| zodiac | 원판이 돌아 고른 띠가 맨 위로 | sel=토끼(또는 rabbit) |
| calendar | 한 장 넘어감 | frm=12 to=1 (숫자·영문만) |
| palm | 생명선→두뇌선→감정선→운명선 차례로 빛남 | on=한 줄만 |
| coins | 동전 쌓임 | frm=26 to=3 이면 줄어듦 |
| bankbook | 잔고 막대 | frm=.9-.7-.5-.3-.1 to=… |

face 자리: forehead brow between eye eyetail undereye nose nostril philtrum lips cheek jaw chin ear earlobe (한글 이마·눈썹·미간…도 됨)
face 생김새(-1~1): eyetail eyesize nose nosebridge lips mouth jaw chin forehead browtilt browthick philtrum ear lobe
공통: `w=숫자`(작을수록 확대), `rev=1`(문제→정상), `back=1`(갔다가 돌아옴)

## 1월 편과 짝
| 날 | 편 | 쓸 것 |
|---|---|---|
| 1/6 | 코 하나 보고 시집간 아내 | face_nose_glow, face_nose_wide, face_tour |
| 1/7 | 젓가락 놓친 남편 | vessel_tia(기름때는 남아 있다 = 다시 막힐 수 있다), brain_0(정상 뇌) |
| 1/10 | 왼쪽 귀에서 사라진 목소리 | ear |
| 1/11 | 감기약 먹고 화장실에서 못 나온 남편 | prostate |
eye 는 백내장 설명이라 1/3 무좀약(눈에 약이 잘못 들어간 이야기)에는 맞지 않는다. eye_0 만 '눈' 그림으로 쓴다.
brain 의 쪼그라든 모습은 뇌졸중이 아니라 오래 걸린 뇌 위축이다. 잠깐 온 마비 편에 쓰지 않는다.

## 새로 뽑기 (한 벌에 Actions 약 5~15분)
```
/home/claude/lab.sh <가지> <꼬리표> "py:explain3d.py:clip,face_m+on=lips+lips=.8 py:explain3d.py:clip,zodiac+sel=sheep"
python3 kit/zoo/explain3d.py video/palja/props/ex3d unpack,받은.jpg,새이름        # webm + webp 2장. 36장짜리는 ,N=36
python3 kit/zoo/explain3d.py /tmp/a.jpg quick,brain,ear                          # 렌더 없이 모양만(몇 초)
```
꼬리표 일감에는 영문 이름을 쓴다(한글은 파일 이름에서 _ 로 바뀐다).

## 지킬 것
- 병의 **대표 모습을 단순하게** 보여 주는 그림이다. "이렇게 되면 이 병"이라는 진단처럼 쓰지 않는다.
- 급한 신호(가슴 통증, 한쪽 마비, 소변이 한 방울도 안 나옴, 갑자기 한쪽 귀가 안 들림)에는 119·바로 병원 글자를 크게 함께 쓴다.
- 앞에서 본 장기는 병원 그림처럼 **그 사람의 오른쪽이 화면 왼쪽**이다. 뒤집지 않는다(간·맹장·쓸개는 화면 왼쪽, 위·심장 끝은 오른쪽).
- 단순하게 한 점: 콩팥은 핏줄을 한쪽에 하나씩만 그렸다. 붉은피톨·기름 알갱이는 실제보다 훨씬 크다. 지방간의 기름방울은 실제로는 세포 속에 있다.
- 부챗살로 퍼지는 줄무늬 금지. 흩어지는 빛도 안개로 그렸다.

## 모양·위치를 확인한 곳
심장 서울아산병원 인체정보 40·41, Texas Heart / 혈관 NHLBI(관상동맥질환·심근경색 원인), 정책브리핑 / 뇌 서울아산 20, Johns Hopkins, 알츠하이머협회 / 무릎 질병관리청 6876, MSD / 허리 질병관리청 3348, MSD / 콩팥 서울아산 39, NIDDK, MSD / 간 서울아산 1, MSD(간·간경변증) / 위 서울아산 44, NCBI NBK279304, MSD 소화성 궤양 / 대장 서울아산 21, MSD / 용종 서울아산 31776 / 전립선 CDC, MedlinePlus / 눈 Mayo Clinic, 질병관리청 6689 / 귀 NIDCD, Johns Hopkins / 기도 서울아산 31880, 질병관리청(수면무호흡) / 정맥 질병관리청 5687, MSD / 췌장 서울아산 58, Johns Hopkins / 치아 NIDCR, MSD
