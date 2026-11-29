"""제9호(2026-11-30 월, 주말 요약 · 지난 금요일 11/27 종가 기준) — build_issue8.py 틀을 돌린 뒤 1면·뉴스·일정만 주말·이번 주 것으로 바꾼다."""
import json, re
src = open('data/build_issue8.py', encoding='utf-8').read()
REP = [("D = '2026-11-28'", "D = '2026-11-30'"), ("(\"D = '2026-11-19'\", \"D = '2026-11-30'\")", "(\"D = '2026-11-19'\", \"D = '2026-11-30'\")"),
       ("\"'no': 8, 'weekday': '토'\"", "\"'no': 9, 'weekday': '월'\""),
       ("\"'2026-11-27(금) 뉴욕장 · 블랙프라이데이 조기 폐장'\"", "\"'주말 요약 · 지난 금요일 종가 기준'\""),
       ("LIVE = '2026-11-28 06:30 KST 시세'", "LIVE = '2026-11-30 06:00 KST 시세'"),
       ("다음 주 의회 일정이 남아 있습니다", "이번 주 의회 일정(12/1 하원 비공개 · 12/3 상원 청문회)이 있습니다")]
src = src.replace('("D = \'2026-11-19\'", "D = \'2026-11-28\'")', '("D = \'2026-11-19\'", "D = \'2026-11-30\'")')
for a, b in REP[2:]:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("D = '2026-11-28'\n", "D = '2026-11-30'\n")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue8.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']
D = '2026-11-30'
assert issue['date'] == D, issue['date']
eokw = lambda usd_e8: f"약 {usd_e8 * 1e8 * FX / 1e12:,.1f}조 원"

# ── 출처 (주말 11/28~29) ─────────────────────────────
INV_BTC = 'https://www.investing.com/news/cryptocurrency-news/bitcoin-price-today-falls-below-60k-as-whales-buy-dip-etf-outflows-mount-5054180'
BG_BTC = 'https://finance.biggo.com/news/be654266-4a0d-40a0-af0c-4258bda840b6'
CN_BTC = 'https://crypto.news/crypto-market-watch-bitcoin-wlfi-rain-bitway/'
GH_BTC = 'https://github.com/elixirevo/agentic-blog/releases/tag/post-2026-11-29-crypto-briefing'
ARK = 'https://www.unlock-bc.com/en/bitcoin-below-59000-ark-invest-etf-outflows'
INV_AN = 'https://www.investing.com/analysis/bitcoin-below-59000-why-etf-outflows-may-not-tell-the-whole-story-200692289'
PALMA = 'https://palmafutures.substack.com/p/sunday-post-recap-and-week-ahead-895'
E8 = 'https://blog.e8markets.com/article/nasdaq-futures-rally-as-bitcoin-reclaims-the-61000-spotlight'
MB_BTC = 'https://www.marketbeat.com/instant-alerts/list-bitcoin-stocks-to-watch-today-november-29th-2026-11-29/'
NAT = 'https://www.thenationalnews.com/business/energy/2026/11/29/opec-set-to-hold-output-steady-as-capacity-audit-row-delays-2027-quotas/'
INV_OP = 'https://www.investing.com/news/economy-news/opec-agrees-in-principle-to-keep-oil-quotas-unchanged-in-q1-2027--bloomberg-5054498'
BS_OP = 'https://www.business-standard.com/world-news/opec-to-keep-oil-production-quotas-unchanged-in-early-2027-say-delegates-126112900386_1.html'
CNBC_OP = 'https://www.cnbc.com/2026/11/29/opec-oil-output-iran-war.html'
PART_OP = 'https://particle.news/story/opec-delays-2027-quota-decision-after-capacity-audit-dispute'
GLB_OP = 'https://globetv.app/news/opec-holds-q1-2027-oil-targets-steady-as-iran-war-and-capacity-disputes-stall-new-quotas-6b0c5267ec065'
NM_OP = 'https://www.newsminimalist.com/articles/opec-agrees-to-keep-oil-output-quotas-unchanged-for-early-2027-b0ac7ad9'
CAT = 'https://mciuzelis.substack.com/p/catalyst-week-ahead-nov-30dec-6'
AMS = 'https://asianmarketsense.substack.com/p/fridays-closing-numbers-and-data'
SIX = 'https://sixsigmaresearch.com/p/preview-of-the-week-ahead-wc-november-6ef'
TKP = 'https://www.tokenpost.com/news/investing/63851'
BN_HK = 'https://asiadaily.org/news/21654/'
FORBES_HU, TECHT, MRVL_IR, CRM_IR, EW, CONT, BLS, NYSE = (ns[k] for k in ['FORBES_HU', 'TECHT', 'MRVL_IR', 'CRM_IR', 'EW', 'CONT', 'BLS', 'NYSE'])
WTI, BRENT = f('CL=F', 'close'), 95.44

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '주말 가장 큰 뉴스 · 비트코인',
 'title': "비트코인 주말 6만 달러(약 8,000만 원) 아래…11월 ETF 유출 '사상 최대'",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"비트코인은 토요일(미 동부 12:35) 59,507.7달러({won(59507.7)})로, 한 주 고점 64,516달러보다 약 7.8% 낮았습니다.", 'src': INV_BTC},
  {'t': f"일요일엔 58,500달러({won(58500)}) 부근까지 더 밀렸고, 전체 암호화폐 시가총액은 약 2.01조 달러였습니다.", 'src': CN_BTC},
  {'t': f"미국 비트코인 현물 ETF에서 11월에만 57.8억 달러({eokw(57.8)})가 빠져 월간 기준 사상 최대였습니다(종전 6월 45.1억 달러). 금요일까지 8거래일 연속 유출이었습니다.", 'src': INV_BTC},
  {'t': '비트코인은 11월 들어 약 22% 내렸고, 코인마켓캡 공포·탐욕 지수는 10 안팎(극단적 공포)까지 떨어졌다고 보도됐습니다.', 'src': BG_BTC},
  {'t': "10월 근원 PCE가 3.3%로 높게 나온 뒤 12월 연준 금리 인상이 사실상 확정처럼 가격에 반영된 것이 부담으로 꼽혔습니다.", 'src': BG_BTC},
 ],
 'risks': [
  {'t': '1,000~10,000개를 가진 큰손 지갑은 9/30~11/21 사이 비트코인 약 12.1만 개를 사 모았다는 크립토퀀트 집계도 있어, 파는 쪽만 있는 건 아닙니다.', 'src': INV_BTC},
  {'t': '주말 코인 시장은 거래가 얇아 월요일 미국장에서 코인 관련주(코인베이스·스트래티지 등)가 같은 방향으로 움직인다고 단정할 수 없습니다.', 'src': CN_BTC},
 ],
 'why': '비트코인은 위험 자산 심리를 가장 먼저 보여 주는 온도계로 읽힙니다. 금요일 미국 증시는 크게 올랐지만 주말 코인은 반등을 이어 가지 못했습니다. 금리 인상 우려가 코인에서 먼저 나타난 것인지, 이번 주 고용보고서 전까지 봐야 합니다.',
 'watch': [f"비트코인이 20일선(약 64,500달러, {won(64500)})을 되찾는지", '비트코인 현물 ETF 유출이 9거래일째로 이어지는지', '12/4(금) 22:30 11월 고용보고서'],
 'src': [{'t': 'Investing.com(11/28)', 'u': INV_BTC}, {'t': 'crypto.news(11/29)', 'u': CN_BTC}, {'t': 'BigGo Finance', 'u': BG_BTC}],
 'react': [
  {'p': '분석', 't': '큰손은 오히려 저가 매수 중인데 ETF 자금은 계속 빠진다는 엇갈린 신호', 'u': INV_BTC},
  {'p': '분석', 't': 'ETF 이탈이 비트코인 매수 기반을 약하게 만든다는 해석', 'u': BG_BTC},
  {'p': '분석', 't': '반감기 주기상 4분기에 바닥이 올 수 있다는 기대도 일부', 'u': BG_BTC},
  {'p': '분석', 't': 'ETF 유출만으로 전체 흐름을 판단하긴 이르다는 시각', 'u': INV_AN},
  {'p': '시장', 't': '아크 인베스트가 자기 비트코인 ETF 지분까지 팔았다는 소식에 주목', 'u': ARK},
  {'p': '시장', 't': f'주말 내내 6만 달러({won(60000)}) 아래에 갇혀 극단적 공포라는 분위기', 'u': GH_BTC},
  {'p': '회사', 't': '바이낸스는 시장 거래 내역을 들여다보고 있다고 공지', 'u': CN_BTC},
  {'p': '시장', 't': '월드리버티(WLFI) 토큰 일주일 65% 급락에 투자자 불만이 쏟아짐', 'u': CN_BTC},
  {'p': '분석', 't': '금요일 종가 뒤에도 주말 사이 더 밀렸다는 주간 정리', 'u': PALMA},
  {'p': '시장', 't': '코인 관련주를 따로 묶어 지켜보는 목록이 다시 나옴', 'u': MB_BTC},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 유가',
 'title': f"OPEC+, 내년 1분기 생산 목표 그대로…11월 유가 약 20% 하락 속 '동결'",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': 'OPEC+는 일요일(11/29) 화상 회의를 앞두고 내년 1분기 생산 목표를 바꾸지 않기로 원칙적으로 합의했다고 블룸버그가 대표단을 인용해 보도했습니다.', 'src': BS_OP},
  {'t': '2027년 할당량을 정할 생산 능력 점검은 3월 말까지 늘어나 결과가 6월 회의로 넘어갔습니다. 이라크는 자국 능력 평가를 받아들이지 않았습니다.', 'src': NAT},
  {'t': '10월 OPEC+ 산유량은 하루 4,123만 배럴로 전쟁 전인 2월(4,272만 배럴)의 약 97%까지 회복했습니다.', 'src': NAT},
  {'t': f"유가 선물은 이달 들어 20% 가까이 내렸습니다. 금요일 WTI는 {WTI:.2f}달러({won(WTI)}), 브렌트는 {BRENT}달러({won(BRENT)})였습니다.", 'src': INV_OP},
 ],
 'risks': [
  {'t': '회원국 대부분이 이미 최대치 가까이 생산하고 있어, 동결이 실제 공급을 크게 바꾸진 않을 것이라는 분석입니다.', 'src': INV_OP},
  {'t': '사우디 등 7개국은 에너지 시설 공격과 해상 수송 차질을 우려했고, 수송·보험비가 화물 가치의 3분의 1을 넘는다고 밝혔습니다.', 'src': NAT},
 ],
 'why': '유가는 물가와 금리, 에너지주를 한꺼번에 흔듭니다. 동결 자체는 예상된 결과라 큰 놀라움은 없지만, 내년 공급 과잉 전망 속에서 산유국끼리 할당량을 두고 다투고 있다는 점이 월요일 에너지주의 관전 포인트입니다.',
 'watch': [f"WTI가 80달러({won(80)}) 위를 지키는지", '엑슨모빌·셰브론 등 에너지주 월요일 반응', '호르무즈 해협 수송 상황'],
 'src': [{'t': 'The National', 'u': NAT}, {'t': 'Investing.com(블룸버그 인용)', 'u': INV_OP}, {'t': 'Business Standard(블룸버그)', 'u': BS_OP}, {'t': 'CNBC', 'u': CNBC_OP}],
 'react': [
  {'p': '분석', 't': '동결은 실제 공급량엔 큰 변화가 없을 것이라는 평가', 'u': INV_OP},
  {'p': '분석', 't': '내년 공급 과잉이 가격을 누르고 동맹의 결속을 시험할 것이라는 시각', 'u': BS_OP},
  {'p': '회사', 't': '7개 핵심 회원국은 에너지 시설 공격을 우려하는 성명만 내고 생산은 그대로', 'u': NAT},
  {'p': '분석', 't': '이라크·카자흐스탄이 생산 능력 평가에 반발해 할당량 결정이 미뤄졌다는 해석', 'u': PART_OP},
  {'p': '시장', 't': '이란 전쟁과 생산 능력 갈등이 겹쳐 동결 말고는 선택지가 없었다는 분위기', 'u': CNBC_OP},
  {'p': '분석', 't': '1분기 목표 유지는 새 할당량 논의가 멈춘 결과라는 정리', 'u': GLB_OP},
  {'p': '시장', 't': '중동 수출이 전쟁 전 수준으로 돌아왔다는 점이 함께 주목받음', 'u': INV_OP},
  {'p': '분석', 't': "공식 성명은 '시장 안정'을 다시 강조했다는 주간 전망", 'u': CAT},
  {'p': '시장', 't': '이번 주 석유주는 OPEC+ 결과에 따라 움직일 것이라는 예고', 'u': TKP},
 ],
}

issue['market']['note'] = (f"지난 금요일(11/27) 짧은 장 종가 기준입니다. 반도체 지수가 {f('^SOX','chg'):+.2f}%로 가장 강했습니다. "
                           "주말 사이 미국 증시는 열리지 않았고, 선물은 한국 시간 월요일 08:00에 거래를 다시 시작합니다.")
issue['market']['src'] = ns['STL']

# ── 주말 뉴스 (1면 두 건 제외) ────────────────────────
issue['news'] = [
 {'tag': '엔비디아', 'img': f'img/{D}-nvda.jpg', 'title': '황 엔비디아 CEO, 이번 주 하원 비공개 면담·상원 공개 청문회',
  'line': '12/1(화) 하원 비공개 면담, 12/3(목) 오전 10시(미 동부, 한국 12/4 00:00) 상원 은행위 공개 청문회가 잡혀 있습니다. 워런 의원은 황의 복귀를 비판했고, S&P는 11/25 엔비디아 신용등급(AA)을 하향 검토 대상에 올렸다고 정리됐습니다.',
  'src': [{'t': 'Catalyst Week Ahead', 'u': CAT}, {'t': 'Asian Market Sense', 'u': AMS}, {'t': 'Forbes', 'u': FORBES_HU}]},
 {'tag': '연준', 'img': f'img/{D}-fed.jpg', 'title': '연준 침묵 기간 시작…12월 0.25%p 인상 확률 약 99%',
  'line': '연준 인사들은 11/28부터 12월 회의 결정까지 공개 발언을 멈췄습니다. 선물 시장은 12/9(미 동부) 0.25%p 인상 가능성을 약 99%로 반영하고 있다고 전해졌습니다. 10년 국채 금리는 금요일 4.93%였습니다.',
  'src': [{'t': 'Catalyst Week Ahead', 'u': CAT}, {'t': 'PalmaFutures 주간 정리', 'u': PALMA}]},
 {'tag': 'AI', 'img': f'img/{D}-ant.jpg', 'title': '앤트로픽, 오늘(11/30) 장 마감 기준 MSCI 지수 편입',
  'line': '공모가 위로 돌아온 앤트로픽이 월요일 장 마감 기준으로 MSCI 지수에 들어갑니다. 지수 추종 자금이 마감 무렵 몰릴 수 있습니다. 나스닥100 편입 가능성도 거론되지만 확정되지 않았습니다.',
  'src': [{'t': 'Catalyst Week Ahead', 'u': CAT}]},
 {'tag': '메모리', 'img': f'img/{D}-memory.jpg', 'title': '인텔·샌디스크, 이번 주 UBS 기술 컨퍼런스 발표',
  'line': '엔비디아(12/1 오전), 인텔·클라나(12/1 오후), 샌디스크(12/2 낮, 미 동부)가 UBS 컨퍼런스에 나섭니다. 인텔 재무책임자는 PC 둔화가 최소 내년 상반기까지 간다고 본다고 정리됐습니다.',
  'src': [{'t': 'Catalyst Week Ahead', 'u': CAT}]},
 {'tag': '코인·증권', 'img': f'img/{D}-binance.jpg', 'title': '바이낸스, 12/1부터 홍콩 주식·ETF 1,000여 종 토큰 거래',
  'line': f"바이낸스가 홍콩 상장 주식·ETF 1,000여 종을 USDC로 24시간 사고팔게 하겠다고 밝혔습니다. 최소 5달러({won(5)})부터이며, 수탁 기관·수수료는 아직 공개되지 않았습니다.",
  'src': [{'t': 'Asia Daily', 'u': BN_HK}]},
 {'tag': '아시아', 'img': f'img/{D}-asia.jpg', 'title': '금요일 아시아: 코스피 +4.34%, 코스닥 +8.13%, 닛케이 +2.11%',
  'line': '미국 반도체 반등에 앞서 금요일 아시아 증시도 크게 올랐습니다. 코스피는 4,915.68, 상하이종합은 +3.73%였습니다. 월요일 아시아 장은 주말 비트코인 약세와 유가 흐름을 먼저 반영하게 됩니다.',
  'src': [{'t': 'Asian Market Sense', 'u': AMS}]},
]
issue['news'] = [n for n in issue['news'] if n['img']] + [{k: v for k, v in n.items() if k != 'img'} for n in issue['news'] if not n['img']]
for n in issue['news']:
    n['body'] = n['line']

# ── 이번 주 일정 (한국 시간 = 미 동부 + 14시간) ─────────
issue['schedule'] = [
 {'kst': '11/30(월) 23:45', 'type': '지표', 'name': '시카고 PMI · 사이버먼데이', 'star': 2, 'why': '연말 소비 열기를 가늠합니다.', 'src': CAT},
 {'kst': '12/1(화) 06:00', 'type': '지수', 'name': '앤트로픽 MSCI 편입(11/30 장 마감)', 'star': 2, 'why': '마감 무렵 지수 자금이 움직입니다.', 'src': CAT},
 {'kst': '12/2(수) 00:00', 'type': '지표', 'name': '11월 ISM 제조업 · 10월 JOLTS 구인', 'star': 3, 'why': '예상: ISM 55.0, 구인 745만 건.', 'src': CAT},
 {'kst': '12/1(화)~12/2(수)', 'type': '의회', 'name': '황 엔비디아 CEO 하원 비공개 면담', 'star': 4, 'why': '복귀 뒤 첫 의회 일정입니다.', 'src': FORBES_HU},
 {'kst': '12/2(수) 06:30', 'type': '실적', 'name': '마벨 · 옥타 실적 (장 후)', 'star': 3, 'why': 'AI 맞춤 칩·광통신 주문을 봅니다.', 'src': MRVL_IR},
 {'kst': '12/2(수) 22:15', 'type': '지표', 'name': 'ADP 민간 고용', 'star': 2, 'why': '예상 약 8만 명.', 'src': CAT},
 {'kst': '12/3(목) 02:15', 'type': '행사', 'name': '샌디스크 UBS 컨퍼런스', 'star': 2, 'why': '낸드 값 전망을 어떻게 말하는지.', 'src': CAT},
 {'kst': '12/3(목) 07:00', 'type': '실적', 'name': '세일즈포스 · 스노우플레이크 실적 (장 후)', 'star': 3, 'why': 'AI가 소프트웨어 매출을 키우는지 가늠합니다.', 'src': CRM_IR},
 {'kst': '12/4(금) 00:00', 'type': '의회', 'name': '황 CEO 상원 은행위 공개 청문회 · ISM 서비스업', 'star': 4, 'why': '수출 통제와 복귀 경위가 쟁점입니다.', 'src': CAT},
 {'kst': '12/4(금) 22:30', 'type': '지표', 'name': '11월 고용보고서', 'star': 5, 'why': '예상: 일자리 +9만 개, 실업률 4.1%.', 'src': CAT},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': '12월 FOMC 결정 · 점도표', 'star': 5, 'why': '0.25%p 인상 확률 약 99%가 반영돼 있습니다.', 'src': CAT},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다. 예상치는 Catalyst Week Ahead 정리 기준입니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-11-27', 'ev': [{'k': '급등', 't': f"반도체 {f('^SOX','chg'):+.1f}% · 샌디스크 {g('SNDK'):+.0f}%"}, {'k': '단축', 't': '조기 폐장'}]},
  {'d': '2026-11-29', 'ev': [{'k': '유가', 't': 'OPEC+ 1분기 동결', 'hl': True}, {'k': '코인', 't': '비트코인 약세'}]},
  {'d': '2026-11-30', 'ev': [{'k': '소비', 't': '사이버먼데이'}, {'k': '지수', 't': '앤트로픽 MSCI 편입'}]},
  {'d': '2026-12-01', 'ev': [{'k': '의회', 't': '황 하원 비공개 면담', 'hl': True}, {'k': '지표', 't': 'ISM 제조업·JOLTS'}, {'k': '실적', 't': '마벨', 'when': '장 후'}]},
  {'d': '2026-12-02', 'ev': [{'k': '지표', 't': 'ADP'}, {'k': '실적', 't': '세일즈포스·스노우플레이크', 'when': '장 후'}]},
  {'d': '2026-12-03', 'ev': [{'k': '의회', 't': '황 상원 공개 청문회', 'hl': True}, {'k': '지표', 't': 'ISM 서비스업'}]},
  {'d': '2026-12-04', 'ev': [{'k': '지표', 't': '11월 고용보고서', 'hl': True}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}]},
 ],
 'src': [{'t': 'Catalyst Week Ahead', 'u': CAT}, {'t': 'BLS 12월 일정', 'u': BLS}, {'t': 'Forbes(황 의회)', 'u': FORBES_HU}, {'t': 'Earnings Whispers', 'u': EW}]}
issue['earnings'] = [
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '마벨', 'ticker': 'MRVL', 'done': False},
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '옥타', 'ticker': 'OKTA', 'done': False},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '세일즈포스', 'ticker': 'CRM', 'done': False},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '스노우플레이크', 'ticker': 'SNOW', 'done': False},
 {'date': '12/3(목)', 'time': '장 시작 전', 'company': '달러제너럴', 'ticker': 'DG', 'done': False},
]

# ── 차트: 금요일 종가 그대로, 제목·앞으로는 이번 주 관점 ──────────
def ch3(s, nm, unit=''):
    W = (lambda v: f'({won(v)})') if unit else (lambda v: '')
    return [
     ('지난 금요일', f"{nm}는 {m(s,'open'):,.2f}{unit}{W(m(s,'open'))}에서 시작해 {f(s,'close'):,.2f}{unit}{W(f(s,'close'))}({f(s,'chg'):+.2f}%)로 끝났습니다. 조기 폐장이라 거래량은 평소보다 적었습니다."),
     ('최근 대비', f"1주 {f(s,'w1'):+.1f}%, 1달 {f(s,'m1'):+.1f}%, 52주 고점 대비 {pct(f(s,'close'), f(s,'hi52')):.1f}%입니다."),
     ('이번 주', f"20일선 {m(s,'ma20'):,.2f}{unit}{W(m(s,'ma20'))}{'은' if not unit else '는'} {pct(m(s,'ma20'), f(s,'close')):+.1f}% 위, 200일선 {m(s,'ma200'):,.2f}{unit}{W(m(s,'ma200'))}{'은' if not unit else '는'} {pct(m(s,'ma200'), f(s,'close')):+.1f}% 위입니다. 정규 거래량이 돌아오는 이번 주에 20일선을 되찾는지가 첫 관문입니다.")]
CH = {'^IXIC': (f"이번 주 관문: 20일선 회복 · 금요일 {f('^IXIC','chg'):+.2f}%", ch3('^IXIC', '나스닥')),
      '^GSPC': (f"이번 주 관문: 200일선 지키기 · 금요일 {f('^GSPC','chg'):+.2f}%", ch3('^GSPC', 'S&P 500')),
      'SOXX': (f"이번 주 관문: 마벨 실적·황 청문회 · 금요일 {f('SOXX','chg'):+.2f}%", ch3('SOXX', '반도체 ETF', '달러'))}
for c in issue['charts']:
    if c['sym'] in CH: c['headline'], c['an'] = CH[c['sym']]
issue['chart_summary'] = f"지난 금요일 종가 기준 세 지수 모두 아직 **20·50일선 아래**입니다. 이번 주엔 S&P 500이 200일선({m('^GSPC','ma200'):,.0f}, 현재 **{pct(f('^GSPC','close'), m('^GSPC','ma200')):+.1f}%**)을 지키는지, 고용보고서 전까지 반등이 이어지는지가 관건입니다."

# 롱숏·증권사 의견: 주말에 확인된 월가·연준 발언 없음(연준은 침묵 기간) → 칸 숨김
issue.pop('street', None)
issue['quotes']['default'] = ['SNDK']
issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(11/27 금 조기 폐장 종가) 기준이며, 비트코인·유가 등 주말 숫자와 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 11/27 환율(1달러 약 1,333원) 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
