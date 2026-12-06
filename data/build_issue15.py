"""제15호(2026-12-07 월, 주말 요약 · 지난 금요일 12/4 종가 기준) — build_issue14.py(12/4 종가 판)를 그대로 돌린 뒤
1면 두 건·간밤(주말) 뉴스·이번 주 일정만 주말·이번 주 것으로 바꾼다. 차트·트리맵·내 종목은 금요일 종가 그대로."""
import json
src = open('data/build_issue14.py', encoding='utf-8').read()
BS = chr(92) + chr(34)  # \" (build_issue14 소스 안의 이스케이프된 따옴표)
REP = [(BS + "'no': 14, 'weekday': '토'" + BS, BS + "'no': 15, 'weekday': '월'" + BS),
       (BS + "'2026-12-04(금) 뉴욕장'" + BS, BS + "'주말 요약 · 지난 금요일 종가 기준'" + BS),
       (BS + "LIVE = '2026-12-05 06:30 KST 시세'" + BS, BS + "LIVE = '2026-12-07 05:30 KST 시세'" + BS)]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("2026-12-05", "2026-12-07")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue14.py', 'exec'), ns)
issue, f, won, jo, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
D = '2026-12-07'
assert issue['date'] == D and issue['no'] == 15 and issue['weekday'] == '월', (issue['date'], issue['no'])
jo1 = lambda e8: f"약 {e8 * 1e8 * FX / 1e12:,.1f}조 원"

# ── 출처 (주말 12/5~6 · 이번 주) ─────────────────────────
CR_BTC = 'https://www.coinreporter.io/2026/12/bitcoin-plunges-41666-lowest-since-february-2024-3-6-billion-liquidated/'
WV_BTC = 'https://wisevoter.com/world/2026/12/06/bitcoin-falls-below-45000-encryption-fears'
JN_BTC = 'https://www.jordannews.jo/Section-112/Economy/Bitcoin-Falls-Below-45-000-Amid-Security-Concerns-59743'
TP_45 = 'https://www.tokenpost.com/news/investing/69743'
TP_46 = 'https://www.tokenpost.com/news/investing/69969'
CX_BTC = 'https://coinxsight.com/blog/analysis/why-bitcoin-fell-to-45000-and-where-it-ends-2026'
BW_RP = 'https://bitcoinworld.co.in/bitcoin-realized-price-breach-2026/'
CNN_REC = 'https://cryptonews.net/news/bitcoin/33858315/'
DOXA = 'https://doxa.pro/events/bitcoin-price-on-dec-6-2026-at-5pm-est'
Y_WEEK = 'https://finance.yahoo.com/markets/article/a-higher-stakes-fed-meeting-chip-earnings-and-more-nvidia-fallout-what-to-watch-this-week-110800588.html'
CS_BTC = 'https://coinstats.app/news/4f2ea209abfae4c45e0951577bd201959a6fbce6a596dc7d7e174e2eabebb500_Bitcoin-falls-27-to-59586-as-eightweek-losing-streak-bites/'

KIP = 'https://www.kiplinger.com/investing/23-5-trading-what-to-know'
CNBC_235 = 'https://www.cnbc.com/2026/12/06/nasdaq-nyse-arca-23-5-trading.html'
SID = 'https://www.sidley.com/en/insights/newsupdates/2026/12/235-trading-begins-december-6-a-reminder-for-nasdaq-and-new-york-stock-exchangelisted-companies'
MAS = 'https://massive.com/blog/us-equities-move-to-23-5-trading'
TM_235 = 'https://talkmarkets.com/article/the-23-hour-market-is-coming-what-actually-changes-on-6-december-and-who-it-favo'
KAR = 'https://www.karmactive.com/nasdaq-nyse-arca-23-5-overnight-stock-trading-dec-6-2026'
BOS = 'https://thebostonreport.com/2026/12/05/23-5-stock-trading-nasdaq-nyse-arca-starts-dec-6'
BAY = 'https://thebayareabrief.com/articles/nasdaq-nyse-arca-23-hour-five-day-trading-starts-dec-6-2026'
TLDR = 'https://tldrdailynews.com/news/top-news/business/us-stock-exchanges-launch-23-hour-trading-sessions-c07ymsr0p6'
NEWSY = 'https://www.newsy-today.com/u-s-stock-exchanges-launch-23-hour-trading-starting-sunday-night/'
ANNA = 'https://www.annacoulling.com/stock-trader-tips/__trashed/'

ROW_WK = 'https://www.regardsofwallstreet.com/news/stock-market-week-ahead-december-7-2026'
FM_SUN = 'https://www.financialmarkets.com/article/financial-market-news-sunday-outlook-7c6d'
CNBC_WK = 'https://www.cnbc.com/2026/12/04/stock-market-next-week-outlook-for-dec-7-11-2026.html'
FOOL_MEM = 'https://www.fool.com/investing/2026/12/06/market-sell-off-2-ai-memory-stocks-to-buy-hand-over-fist/'
KC_MU = 'https://www.kucoin.com/news/flash/micron-exits-mobile-nand-market-shifts-focus-to-data-center-ssds'

BTC_SAT = 44913; BTC_LO = 40833; BTC_FRI = 41666; BTC_SUN = 44330; LIQ = 36.2  # 억 달러
ETH = 1390

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '주말 가장 큰 뉴스 · 비트코인 · 코인',
 'title': f"비트코인 주말 4만 833달러({won(BTC_LO)})까지…'보안 우려'에 2024년 2월 이후 최저",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"금요일 밤(뉴욕 시간) 비트코인이 4만 1,666달러({won(BTC_FRI)})까지 떨어져 2024년 2월 이후 가장 낮았습니다. 하루 사이 청산된 빚투 포지션이 36억 2천만 달러({jo1(LIQ)})였습니다.", 'src': CR_BTC},
  {'t': f"토요일에는 4만 833달러({won(BTC_LO)})까지 더 밀렸다가, 토요일 오후 4시(한국 시간) 무렵 4만 4,913달러({won(BTC_SAT)})로 24시간 전보다 12.3% 낮았습니다.", 'src': CR_BTC},
  {'t': f"일요일 오후 1시 반(한국 시간) 무렵에도 4만 4,330달러({won(BTC_SUN)})로 4만 5천 달러 아래였습니다.", 'src': WV_BTC},
  {'t': '지난주 미국 보안 기관들이 AI 발전에 따른 암호 체계 교체를 서두르라고 권고한 뒤, 비트코인 보안이 뚫릴 수 있다는 걱정이 매도로 이어졌다고 보도됐습니다. 실제로 비트코인 네트워크가 뚫렸다는 보도는 없습니다.', 'src': WV_BTC},
  {'t': f"이더리움도 1,390달러({won(ETH)}) 안팎까지 내려갔습니다. 금요일 미국장에서 스트래티지는 {g('MSTR'):+.1f}%, 코인베이스는 {g('COIN'):+.1f}%였습니다.", 'src': CR_BTC},
 ],
 'risks': [
  {'t': '이번 하락은 일주일 내내 쌓인 빚투 포지션이 한꺼번에 정리된 영향이 컸다는 분석입니다. 청산이 끝나면 매도 압력이 줄 수 있습니다.', 'src': CR_BTC},
  {'t': '비트코인은 주말 동안 4만 5천 달러 근처를 되찾으려 했다는 보도도 있습니다.', 'src': CNN_REC},
  {'t': '반대로 평균 매수 단가(실현 가격) 아래로 내려간 것은 2023년 이후 처음이라, 손실 구간 매도가 더 나올 수 있다는 시각도 있습니다.', 'src': BW_RP},
 ],
 'why': '비트코인은 주말에도 쉬지 않아, 월요일 미국장이 열리기 전 위험 자산 분위기를 먼저 보여 줍니다. 스트래티지·코인베이스·비트코인 ETF 같은 미국 상장 종목이 월요일에 이 하락을 반영하게 됩니다.',
 'watch': ['월요일 미국장 스트래티지·코인베이스·IBIT 출발', '비트코인이 4만 5천 달러를 되찾는지', '보안 기관·개발자들의 양자 내성 대응 발표'],
 'src': [{'t': 'CoinReporter(저점·청산)', 'u': CR_BTC}, {'t': 'Wisevoter(일요일 시세)', 'u': WV_BTC}, {'t': 'BitcoinWorld(실현 가격)', 'u': BW_RP}, {'t': '야후 파이낸스(이번 주 볼 것)', 'u': Y_WEEK}],
 'react': [
  {'p': '시장', 't': f'금요일 밤 4만 1,666달러, 하루 청산 36억 달러({jo1(LIQ)})라는 집계', 'u': CR_BTC},
  {'p': '시장', 't': '일요일에도 보안 우려로 4만 5천 달러 아래였다는 전달', 'u': WV_BTC},
  {'p': '시장', 't': '보안 걱정이 하락 이유로 꼽혔다는 해외 보도', 'u': JN_BTC},
  {'p': '시장', 't': '4만 5천 달러가 깨졌다는 실시간 속보', 'u': TP_45},
  {'p': '시장', 't': '4만 6천 달러 아래로 내려왔다는 속보', 'u': TP_46},
  {'p': '분석', 't': '왜 4만 5천 달러까지 왔고 연말엔 어디서 끝날지 따져 본 글', 'u': CX_BTC},
  {'p': '분석', 't': '평균 매수 단가 아래로 처음 내려갔다는 온체인 분석', 'u': BW_RP},
  {'p': '분석', 't': '양자 공포 매도 뒤 4만 5천 달러 회복을 시도한다는 시각', 'u': CNN_REC},
  {'p': '시장', 't': '예측 시장은 일요일 저녁 4만 5천 달러 안팎을 점쳤다는 전달', 'u': DOXA},
  {'p': '분석', 't': '1년 새 거의 절반이 빠졌고 양자 걱정이 겹쳤다는 정리', 'u': Y_WEEK},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 23시간 거래 시작',
 'title': '미국 주식 하루 23시간 거래 시작…한국 시간 월요일 오전 11시부터',
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': '나스닥과 NYSE 아카가 일요일 밤 9시(뉴욕 시간)부터 주 5일·하루 23시간 거래를 시작했습니다. 한국 시간으로는 월요일 오전 11시입니다.', 'src': KIP},
  {'t': '밤 거래는 뉴욕 시간 밤 9시~새벽 4시(한국 시간 오전 11시~오후 6시)이고, 이어 장 전 거래·정규장·장 후 거래가 붙습니다.', 'src': KIP},
  {'t': '매일 뉴욕 시간 밤 8~9시(한국 시간 오전 10~11시) 한 시간만 거래가 멈춥니다.', 'src': KIP},
  {'t': '모든 종목·ETF가 바로 되는 것은 아니며, 어떤 종목이 되는지는 증권사마다 다릅니다.', 'src': KIP},
 ],
 'risks': [
  {'t': '밤 거래는 사는 사람·파는 사람이 적어 값이 크게 튀고, 사고팔 값 차이(호가 차)가 넓을 수 있습니다.', 'src': KIP},
  {'t': '밤 거래에선 시장가 주문을 받지 않아 지정가로만 주문할 수 있습니다.', 'src': KIP},
  {'t': '상장사들은 실적·공시 시각을 다시 점검해야 한다는 법률 자문 글도 나왔습니다.', 'src': SID},
 ],
 'why': '한국 투자자에겐 낮 시간에 미국 거래소 자체에서 미국 주식이 거래된다는 뜻입니다. 대신 밤 거래 값은 거래가 적어 정규장과 다르게 움직일 수 있습니다.',
 'watch': ['오늘 낮(한국 시간) 첫 밤 거래 거래량', '내 증권사가 어떤 종목을 지원하는지', '밤 시간 실적 발표 때 값이 얼마나 튀는지'],
 'src': [{'t': '키플링거(시간표·주의점)', 'u': KIP}, {'t': 'CNBC', 'u': CNBC_235}, {'t': '시들리(상장사 안내)', 'u': SID}],
 'react': [
  {'p': 'TV', 't': 'CNBC: 쉬지 않는 주식시장에 한 걸음 더 다가갔다는 평가', 'u': CNBC_235},
  {'p': '분석', 't': '밤 거래는 유동성이 얇아 지정가만 쓰라는 안내', 'u': KIP},
  {'p': '전문가', 't': '상장사는 공시 시각을 다시 봐야 한다는 법률 자문', 'u': SID},
  {'p': '분석', 't': '시세 데이터 회사가 정리한 23/5 전환의 의미', 'u': MAS},
  {'p': '분석', 't': '무엇이 바뀌고 누가 유리한지 짚은 글', 'u': TM_235},
  {'p': '분석', 't': '트레이더 관점에서 본 23시간 거래 시작 안내', 'u': ANNA},
  {'p': '시장', 't': '오늘 밤 9시 시작이라는 속보', 'u': KAR},
  {'p': '시장', 't': '일요일부터 시작된다는 지역 매체 보도', 'u': BOS},
  {'p': '시장', 't': '나스닥·NYSE 아카 일정을 정리한 기사', 'u': BAY},
  {'p': '시장', 't': '미국 거래소들이 23시간 세션을 연다는 요약 뉴스', 'u': TLDR},
 ],
}

# ── 주말 뉴스 (1면 두 건 제외) ────────────────────────
issue['news'] = [
 {'tag': '연준', 'img': f'img/{D}-fed.jpg', 'title': '이번 주 연준, 금리 인상 확률 약 95%',
  'line': '연준은 한국 시간 12/10(목) 새벽 4시에 금리를 발표하고, 4시 반에 워시 의장이 회견합니다. 금요일 기준 선물 시장은 0.25%p 인상 가능성을 약 95%로 봤습니다. 인상되면 기준금리는 4.00~4.25%가 됩니다.',
  'src': [{'t': '야후 파이낸스', 'u': Y_WEEK}, {'t': 'Regards of Wall Street', 'u': ROW_WK}]},
 {'tag': 'AI 칩', 'img': f'img/{D}-nvda.jpg', 'title': '브로드컴 실적이 AI주 시험대…엔비디아 분기 보고서도 주목',
  'line': f"브로드컴은 12/9(수) 장 마감 뒤 실적을 냅니다. 시장 예상 매출은 348억 9천만 달러({jo(348.9)})입니다. 엔비디아는 금요일까지 내야 할 분기 보고서 제출을 늦출 경우 기한이 12/9까지 늘어난다고 보도됐습니다.",
  'src': [{'t': 'Regards of Wall Street', 'u': ROW_WK}, {'t': 'Financial Markets(일요 전망)', 'u': FM_SUN}]},
 {'tag': '메모리', 'img': f'img/{D}-memory.jpg', 'title': '주말 분석 "메모리주, 이익 대비 아직 싸다"',
  'line': '모틀리풀은 주말 글에서 마이크론이 2027 회계연도 예상 이익의 약 4.2배, 샌디스크가 약 3.3배에 거래된다고 짚었습니다. 샌디스크는 6월 고점보다 약 68% 낮지만 올해 들어선 약 216% 올라 있습니다. 마이크론은 앞서 모바일 낸드에서 사실상 손을 뗐다고 밝혔습니다.',
  'src': [{'t': '모틀리풀', 'u': FOOL_MEM}, {'t': 'KuCoin(마이크론 모바일 낸드)', 'u': KC_MU}]},
 {'tag': '예산', 'img': f'img/{D}-ledger.jpg', 'title': '미 정부 예산 12/11 만료…셧다운 가능성 약 16%',
  'line': '미국 정부 예산은 12/11(금) 끝납니다. 상원은 3월까지 이어 가는 임시 예산을 논의 중이고, 예측 시장은 셧다운 가능성을 약 16%로 봤습니다. 민주당은 이란 상대 무력 사용 예산을 막는 조항을 요구하고 있습니다.',
  'src': [{'t': 'Regards of Wall Street', 'u': ROW_WK}, {'t': 'Financial Markets(일요 전망)', 'u': FM_SUN}]},
 {'tag': '공모주', 'img': f'img/{D}-ipo.jpg', 'title': '스페이스X 마지막 보호예수 12/8 풀린다',
  'line': '스페이스X의 마지막 보호예수가 12/8(화) 끝나 약 7억 9,760만 주를 팔 수 있게 됩니다. 물량이 시장에 얼마나 나오는지 볼 대목입니다.',
  'src': [{'t': 'Regards of Wall Street', 'u': ROW_WK}]},
]
for n in issue['news']:
    n['body'] = n['line']

# ── 이번 주 일정 (한국 시간) ─────────────────────────────
issue['schedule'] = [
 {'kst': '12/7(월) 11:00', 'type': '시장', 'name': '미국 주식 23시간 거래 첫 밤 세션', 'star': 4, 'why': '한국 낮 시간에 미국 거래소 거래가 시작됩니다.', 'src': KIP},
 {'kst': '12/8(화) 아침', 'type': '실적', 'name': '톨브라더스(미국 12/7 장 마감 후)', 'star': 2, 'why': '금리 인상 앞둔 주택 경기 확인.', 'src': ROW_WK},
 {'kst': '12/9(수) 아침', 'type': '실적', 'name': '룰루레몬·시놉시스(미국 12/8 장 마감 후)', 'star': 3, 'why': '소비·반도체 설계 소프트웨어 수요.', 'src': ROW_WK},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': 'FOMC 금리 결정 · 점도표 (04:30 워시 의장 회견)', 'star': 5, 'why': '0.25%p 인상 가능성 약 95%. 내년 인상 횟수가 관건.', 'src': Y_WEEK},
 {'kst': '12/10(목) 아침', 'type': '실적', 'name': '브로드컴·어도비(미국 12/9 장 마감 후)', 'star': 5, 'why': 'AI 칩 주문이 오픈AI 걱정을 덜어 줄지.', 'src': ROW_WK},
 {'kst': '12/10(목) 22:30', 'type': '지표', 'name': '11월 소비자물가(CPI)', 'star': 5, 'why': '근원 물가 전월 대비 0.2% 예상.', 'src': FM_SUN},
 {'kst': '12/11(금) 아침', 'type': '실적', 'name': '코스트코·시에나(미국 12/10)', 'star': 3, 'why': '소비 경기와 AI 광통신 수요.', 'src': ROW_WK},
 {'kst': '12/12(토) 14:00', 'type': '정책', 'name': '미 정부 예산 만료(미국 12/11 자정)', 'star': 3, 'why': '임시 예산 통과 여부.', 'src': ROW_WK},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다. 오늘(월) 밤 미국 정규장은 23:30에 열립니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-07', 'ev': [{'k': '시장', 't': '23시간 거래 시작', 'hl': True}, {'k': '실적', 't': '톨브라더스', 'when': '장 후'}]},
  {'d': '2026-12-08', 'ev': [{'k': '실적', 't': '룰루레몬·시놉시스', 'when': '장 후'}, {'k': '이벤트', 't': '스페이스X 보호예수 해제'}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}, {'k': '실적', 't': '브로드컴·어도비', 'when': '장 후', 'hl': True}]},
  {'d': '2026-12-10', 'ev': [{'k': '지표', 't': '11월 CPI', 'hl': True}, {'k': '실적', 't': '코스트코', 'when': '장 후'}]},
  {'d': '2026-12-11', 'ev': [{'k': '정책', 't': '정부 예산 만료'}]},
 ],
 'src': [{'t': 'Regards of Wall Street(이번 주)', 'u': ROW_WK}, {'t': '야후 파이낸스(이번 주)', 'u': Y_WEEK}, {'t': 'CNBC(이번 주 전망)', 'u': CNBC_WK}]}
issue['earnings'] = [
 {'date': '12/7(월)', 'time': '장 마감 후', 'company': '톨브라더스', 'ticker': 'TOL', 'done': False},
 {'date': '12/8(화)', 'time': '장 마감 후', 'company': '룰루레몬', 'ticker': 'LULU', 'done': False},
 {'date': '12/8(화)', 'time': '장 마감 후', 'company': '시놉시스', 'ticker': 'SNPS', 'done': False},
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '브로드컴', 'ticker': 'AVGO', 'done': False},
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '어도비', 'ticker': 'ADBE', 'done': False},
 {'date': '12/10(목)', 'time': '장 마감 후', 'company': '코스트코', 'ticker': 'COST', 'done': False},
]

issue['site_v'] = 11
issue['disclaimer'] = ('투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/4 금 종가) 기준이며, 비트코인 등 주말 숫자와 그 밖의 내용은 보도된 내용을 옮긴 것입니다. '
                       '원화는 12/4 환율(1달러 약 1,318원) 기준 대략값입니다.')
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
