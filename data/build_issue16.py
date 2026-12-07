"""제16호(2026-12-08 화, 미국 12/7 월 정규장) — build_issue14.py(평일 틀)를 돌린 뒤 1면·뉴스·일정·차트 문구·트리맵·내 종목을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉 12/7 종가)와 아래 출처의 확인값만."""
import json
src = open('data/build_issue14.py', encoding='utf-8').read()
REP = [("FX = 1318.20", "FX = 1312.55"),
       ("2026-12-04 16:00 ET 종가", "2026-12-07 16:00 ET 종가"),
       ("'no': 14, 'weekday': '토'", "'no': 16, 'weekday': '화'"),
       ("'2026-12-04(금) 뉴욕장'", "'2026-12-07(월) 뉴욕장'")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("2026-12-05", "2026-12-08")
src = src.replace("src = src[:src.rindex('json.dump(')]", "src = src[:src.rindex('json.dump(')].replace(\"gt = lambda t: next(i for i in tmi if i['t'] == t)['ch']\", \"gt = lambda t: next((i for i in tmi if i['t'] == t), {'ch': 0})['ch']\")", 1)
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue14.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']; mv = ns['mv']
D = '2026-12-08'
assert issue['date'] == D and issue['no'] == 16 and issue['weekday'] == '화', (issue['date'], issue['no'], issue['weekday'])

# ── 출처 (12/7 월) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-monday-december-7-dow-sp-500-nasdaq-092820982.html'
FOOL_D = 'https://www.fool.com/coverage/stock-market-today/2026/12/07/stock-market-today-dec-7-nasdaq-slides-as-nvidia-s-troubles-deepen-and-tesla-plunges-10-on-spacex-merger-fallout/'
WT_D = 'https://www.washingtontimes.com/news/2026/dec/7/market-turmoil-hitting-tech-nasdaq-slides-17-tesla-tumbles-10/'
Y_WK = 'https://finance.yahoo.com/markets/stocks/articles/p-dow-futures-drift-investors-110354057.html'
# 메모리
UW_MU = 'https://unusualwhales.com/news/micron-stock-falls-bernstein-downgrade-memory-price-peak-2026-12-07'
CB_MU = 'https://cryptobriefing.com/bernstein-downgrades-micron-price-target-760/'
CB_MU2 = 'https://cryptobriefing.com/micron-bernstein-downgrade-goldman-upgrade'
TR_CHIP = 'https://www.tipranks.com/news/why-chip-stocks-nvidia-micron-sandisk-and-amd-are-falling-in-pre-market-today-december-7'
AIS_MU = 'https://aistockwire.com/blog/micron-mu-bernstein-downgrade-memory-price-peak-december-2026'
FIN_MU = 'https://api.finexus.net/api/news/earnings/134691/html'
IBT_MU = 'https://www.ibtimes.com.au/micron-shares-fall-bernstein-downgrade-memory-demand-1879988'
BIGGO = 'https://finance.biggo.com/news/4da0c576-20f8-4784-93d3-73ca8f3b338e'
IBT_SN = 'https://www.ibtimes.com.au/sandisk-shares-fall-memory-price-chinese-competition-1879984'
TV_SN = 'https://www.tradingview.com/news/gurufocus:2bd84840c094b:0-sandisk-stocks-fall-11-87-as-goldman-cuts-target-on-nand-pricing-worries/'
INV_SN = 'https://www.investing.com/news/stock-market-news/why-is-sandisk-stock-sliding-today-93CH-5071311'
Y_SN = 'https://finance.yahoo.com/markets/stocks/articles/why-sandisk-stock-just-dropped-191416230.html'
TP_SN = 'https://www.tokenpost.com/news/investing/70598'
W247_SN = 'https://247wallst.com/cards/the-downside-is-doing-all-the-work-at-the-open-sandisk-is-o-mu-session-movers-01m98ftgjnck813v66xyepyv47'
FIN_SN = 'https://api.finexus.net/api/news/earnings/133644/html'
# 테슬라·스페이스X
WP_T = 'https://www.washingtonpost.com/business/2026/12/07/tesla-spacex-end-merger-talks-after-failing-agree-valuation-terms/'
ABC_T = 'https://abcnews.com/Business/spacex-tesla-end-merger-discussions-sec-filing/story?id=138718160'
FOX_T = 'https://www.foxbusiness.com/markets/tesla-spacex-end-talks-combine-companies-over-core-disagreement'
HILL_T = 'https://thehill.com/policy/technology/6262976-tesla-spacex-merger-talks-end/'
TC_T = 'https://techcrunch.com/2026/12/07/tesla-spacex-call-off-merger-over-disagreements-on-valuation/'
SEC_T = 'https://www.sec.gov/Archives/edgar/data/0001318605/000162828026077532/tsla-20261207.htm'
KSBY_T = 'https://www.ksby.com/news/local-news/tesla-and-spacex-call-off-merger-talks-after-failing-to-agree-to-terms'
ST_IVES = 'https://stocktwits.com/news-articles/markets/equity/wall-street-split-ives-calls-potential-tsla-spcx-merger-positive-for-both-names-gerber-says-it-will-be-a-wash/cNR4HLPR98W'
AOL_GB = 'https://www.aol.com/articles/gary-black-thinks-tesla-spacex-213107835.html'
ST_750 = 'https://stocktwits.com/news-articles/markets/equity/tesla-stock-slips-premarket-analyst-warns-spacex-merger-could-erase-750b-value/cZ3md5xRI0G'
W247_DEN = 'https://247wallst.com/investing/2026/12/04/teslas-chair-just-threw-cold-water-on-a-tesla-spacex-merger-by-christmas/'
# 그 밖
SA_NV = 'https://stockanalysis.com/news/nvidia-delays-10-q-material-weaknesses'
ST_NV = 'https://stocktwits.com/news-articles/markets/equity/nvda-stock-drops-on-another-10-q-delay-no-explanation-will-make-it-look-good-says-futurum-chief-analyst/cN5I2dlR9sX'
GF_CRWD = 'https://www.gurufocus.com/news/9242613/crowdstrike-crwd-stock-is-down-76-today-as-tech-selloff-hits-software'
BZ_CRWD = 'https://www.benzinga.com/trading-ideas/movers/26/12/63930759/why-is-crowdstrike-stock-falling-on-monday'
ST_MOD = 'https://stocktwits.com/news-articles/markets/equity/mod-stock-soars-after-hours-on-15-b-samsung-buyout-report/cN5IOIqR9sZ'
ROW_WK = 'https://www.regardsofwallstreet.com/news/stock-market-week-ahead-december-7-2026'
VB_WK = 'https://vanderbiltreport.com/stock-market-outlook-fed-hike-nvidia-23-hour-trading-december-7-2026/'

SOX = f('^SOX', 'chg')
SN = cl('SNDK'); MU = cl('MU')
MU_PT0, MU_PT1 = 1300, 760
SN_PT0, SN_PT1 = 250, 180

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '가장 큰 뉴스 · 메모리 · 샌디스크',
 'title': f"샌디스크 {g('SNDK'):+.1f}%·마이크론 {g('MU'):+.1f}%…번스타인 '메모리 값 정점' 경고에 메모리주 급락",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"샌디스크는 {SN:.2f}달러({won(SN)})로 {g('SNDK'):+.2f}% 빠졌습니다. 마이크론 {g('MU'):+.2f}%, 웨스턴디지털 {g('WDC'):+.2f}%, 씨게이트 {g('STX'):+.2f}%, 반도체 지수 {SOX:+.2f}%였습니다.", 'src': Y('SNDK')},
  {'t': f"번스타인 마크 리 애널리스트가 마이크론 투자의견을 '시장 수익률'로 한 단계 내리고 1년 뒤 주가 전망치를 {MU_PT0:,}달러({won(MU_PT0)})에서 {MU_PT1}달러({won(MU_PT1)})로 낮췄습니다. 메모리 값이 정점을 찍고 정상화될 것이라는 이유입니다.", 'src': UW_MU},
  {'t': '번스타인은 낸드 값이 약 6개월 뒤 정점, 디램 값은 약 12개월 뒤 하락, 2028년엔 정상화된다고 봤다고 전해졌습니다.', 'src': CB_MU},
  {'t': f"골드만삭스는 샌디스크 1년 뒤 주가 전망치를 {SN_PT0}달러({won(SN_PT0)})에서 {SN_PT1}달러({won(SN_PT1)})로 낮췄지만 '매수' 의견은 유지했습니다.", 'src': IBT_SN},
  {'t': '카운터포인트 자료로는 중국 YMTC의 3분기 낸드 출하량(비트 기준)이 1년 전보다 약 50% 늘었습니다. 중국 경쟁 걱정도 함께 나왔습니다.', 'src': TR_CHIP},
 ],
 'risks': [
  {'t': '골드만삭스는 12/3 마이크론을 매수로 올리며 디램 수급이 2027년까지 빡빡할 것이라고 봤습니다. 같은 종목을 두고 의견이 갈립니다.', 'src': CB_MU2},
  {'t': '번스타인의 하향은 월가 다수 의견(매수)과 반대라는 점도 함께 보도됐습니다.', 'src': UW_MU},
  {'t': '샌디스크는 지난 12개월 이익의 약 6.6배에 거래된다는 계산도 나왔습니다.', 'src': IBT_SN},
 ],
 'why': '메모리 값이 언제 꺾이느냐가 올해 메모리주 상승의 핵심 질문입니다. 큰 증권사가 처음으로 "정점"을 숫자로 내놓자 샌디스크·마이크론이 함께 흔들렸고, 오늘 한국장의 SK하이닉스·삼성전자에도 같은 질문이 던져집니다.',
 'watch': ['오늘 한국장 SK하이닉스·삼성전자 출발', '마이크론 실적(미국 12/17)에서 나올 디램·낸드 값 전망', '다른 증권사가 번스타인 쪽으로 돌아서는지'],
 'src': [{'t': 'Unusual Whales(번스타인 하향)', 'u': UW_MU}, {'t': 'Crypto Briefing(낸드·디램 정점 시점)', 'u': CB_MU}, {'t': 'IBTimes(샌디스크·골드만)', 'u': IBT_SN}, {'t': 'TipRanks(YMTC)', 'u': TR_CHIP}],
 'react': [
  {'p': '시장', 't': '마이크론이 번스타인 하향에 9% 가까이 밀렸다는 속보', 'u': UW_MU},
  {'p': '분석', 't': '번스타인과 골드만이 정반대로 갈렸다는 정리', 'u': CB_MU2},
  {'p': '분석', 't': '자사주 매입·디램 호재는 이미 주가에 들어 있다는 번스타인 논리 소개', 'u': BIGGO},
  {'p': '시장', 't': '샌디스크, 골드만 전망치 하향에 12% 가까이 빠졌다는 전달', 'u': TV_SN},
  {'p': '분석', 't': '낸드 값 꺾임·중국 경쟁·전망치 하향이 겹쳤다는 해석', 'u': IBT_SN},
  {'p': '분석', 't': '낸드 값 전환과 엔비디아 공시 지연이 같이 눌렀다는 시각', 'u': FIN_SN},
  {'p': '시장', 't': '장 초반 하락을 샌디스크가 이끌었다는 개장 정리', 'u': W247_SN},
  {'p': '시장', 't': "메모리 '정점' 경고에 샌디스크 12% 하락이라는 속보", 'u': TP_SN},
  {'p': '분석', 't': '왜 샌디스크가 또 빠졌는지 짚은 글', 'u': Y_SN},
  {'p': '분석', 't': '메모리 매도가 깊어진다는 기사', 'u': IBT_MU},
 ],
}
TS = cl('TSLA')
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 테슬라 · 스페이스X',
 'title': f"테슬라 {g('TSLA'):+.1f}%…스페이스X와 합병 협상 끝내 결렬",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"테슬라는 {TS:.2f}달러({won(TS)})로 {g('TSLA'):+.2f}% 빠졌습니다.", 'src': Y('TSLA')},
  {'t': "테슬라와 스페이스X는 월요일 아침 공시에서 각 특별위원회가 기업 가치 등 조건에 합의하지 못해 합병 협상을 끝냈다고 밝혔습니다.", 'src': SEC_T},
  {'t': '두 회사는 특별위원회를 해산했습니다. 성사됐다면 역사상 가장 큰 기업 합병이 될 수 있었다고 보도됐습니다.', 'src': YLIVE},
  {'t': '특별위원회는 10월에 꾸려졌고, 테슬라 이사회 의장은 지난주 주총에서 합병이 보장된 것은 아니라고 말했습니다.', 'src': TC_T},
  {'t': '스페이스X 주가는 장 전 올랐다가 장 초반 상승분을 내줬다고 전해졌습니다.', 'src': YLIVE},
 ],
 'risks': [
  {'t': '합병이 테슬라 주주 지분을 크게 희석할 수 있다는 걱정도 있었습니다. 결렬로 그 걱정은 덜어진 셈입니다.', 'src': AOL_GB},
  {'t': '합병이 테슬라 가치를 깎을 수 있다고 본 분석가도 있었습니다.', 'src': ST_750},
  {'t': '하루 낙폭에는 성장주 전반의 후퇴도 겹쳤다는 분석이 나왔습니다.', 'src': FOOL_D},
 ],
 'why': '테슬라 주가에는 로봇·AI·우주까지 묶는 "머스크 제국" 기대가 들어 있었습니다. 그 그림이 일단 접히면서, 테슬라를 자동차·자율주행·로봇 회사 자체로 다시 따져 보는 흐름이 생깁니다.',
 'watch': ['머스크의 추가 발언', '테슬라가 하루 급락 뒤 반등하는지', '스페이스X 마지막 보호예수 해제(미국 12/8) 물량'],
 'src': [{'t': '테슬라 8-K 공시', 'u': SEC_T}, {'t': '워싱턴포스트', 'u': WP_T}, {'t': '테크크런치', 'u': TC_T}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}],
 'react': [
  {'p': '회사', 't': '공시: 기업 가치 등 조건에 합의하지 못했다', 'u': SEC_T},
  {'p': '시장', 't': '역대 최대가 될 뻔한 합병이 무산됐다는 정리', 'u': YLIVE},
  {'p': 'TV', 't': 'ABC: 공시로 협상 종료가 확인됐다는 보도', 'u': ABC_T},
  {'p': 'TV', 't': '폭스비즈니스: 핵심 쟁점은 기업 가치였다는 전달', 'u': FOX_T},
  {'p': '시장', 't': '워싱턴포스트: 가치 평가 이견으로 끝났다는 보도', 'u': WP_T},
  {'p': '시장', 't': '더힐: 머스크의 두 회사 합병이 멈췄다는 기사', 'u': HILL_T},
  {'p': '시장', 't': '나스닥 1.7% 하락 속 테슬라 10% 급락이라는 보도', 'u': WT_D},
  {'p': '전문가', 't': '(결렬 전) 아이브스는 두 회사 모두에 좋다고, 다른 쪽은 득실 없다고 봤다', 'u': ST_IVES},
  {'p': '전문가', 't': '(결렬 전) 개리 블랙은 테슬라 주주에겐 맞지 않는 거래라고 봤다', 'u': AOL_GB},
  {'p': '분석', 't': '(결렬 전) 이사회 의장 발언에 연내 합병 기대가 식었다는 글', 'u': W247_DEN},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"엔비디아 공시 지연·메모리주 급락에 반도체 지수가 {SOX:+.2f}%로 가장 크게 빠졌습니다. 테슬라는 스페이스X 합병 결렬로 10% 넘게 밀렸습니다.",
 'src': YLIVE,
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 (1면 두 건 제외) ────────────────────────
GOLD = f('GC=F', 'close'); WTI = f('CL=F', 'close')
NV = cl('NVDA')
issue['news'] = [
 {'tag': 'AI 칩', 'img': f'img/{D}-nvda.jpg', 'title': f"엔비디아 {g('NVDA'):+.1f}%…분기 보고서 늦추고 '내부 통제 약점' 공개",
  'line': f"엔비디아가 3분기 분기 보고서(10-Q) 제출을 늦추고, 이사회 독립 조사에서 재무 보고 내부 통제의 중대한 약점이 발견됐다고 밝혔습니다. 제출 기한은 미국 12/9입니다. 씨티는 1년 뒤 주가 전망치를 240달러에서 190달러({won(190)})로 낮췄지만 매수 의견은 유지했습니다. 엔비디아는 {NV:.2f}달러({won(NV)})로 1달 새 {f('NVDA','m1'):+.1f}%입니다.",
  'src': [{'t': 'StockAnalysis', 'u': SA_NV}, {'t': 'TipRanks(씨티)', 'u': TR_CHIP}, {'t': 'Stocktwits', 'u': ST_NV}]},
 {'tag': '소프트웨어', 'img': f'img/{D}-cyber.jpg', 'title': f"크라우드스트라이크 {g('CRWD'):+.1f}%…기술주 매도가 소프트웨어로",
  'line': f"기술주 매도가 소프트웨어주로 번지며 크라우드스트라이크가 {g('CRWD'):+.2f}%, 포티넷이 {g('FTNT'):+.2f}% 빠졌습니다. 회사 자체의 새 악재보다는 업종 전반의 약세라는 보도입니다.",
  'src': [{'t': 'GuruFocus', 'u': GF_CRWD}, {'t': '벤징가', 'u': BZ_CRWD}]},
 {'tag': '인수', 'img': f'img/{D}-ledger.jpg', 'title': '삼성전자, 데이터센터 냉각 회사 모딘 인수 임박 보도',
  'line': f"삼성전자가 데이터센터 냉각 장비 회사 모딘(MOD)을 150억 달러({jo(150)})에 사는 협상이 막바지라는 보도에, 모딘 주가가 장중 30% 넘게 뛰었습니다. 메모리 회사가 AI 데이터센터 설비 쪽으로 넓히려는 움직임입니다.",
  'src': [{'t': '모틀리풀(장중)', 'u': FOOL_D}, {'t': 'Stocktwits(150억 달러 보도)', 'u': ST_MOD}]},
 {'tag': '연준', 'img': f'img/{D}-fed.jpg', 'title': '모레 새벽 금리 결정…인상은 거의 확실, 관건은 내년',
  'line': f"연준은 한국 시간 12/10(목) 새벽 4시에 금리를 발표합니다. 0.25%p 이상 인상이 널리 예상되고, 시장은 2027년까지 얼마나 더 올릴지에 더 주목한다는 보도입니다. 10년 금리는 {f('^TNX','close'):.2f}%, 공포 지수(VIX)는 {f('^VIX','close'):.2f}({f('^VIX','chg'):+.1f}%)였습니다. 11월 소비자물가는 12/10 밤 10시 반(한국 시간)에 나옵니다.",
  'src': [{'t': '모틀리풀', 'u': FOOL_D}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}]},
 {'tag': '유가·코인', 'img': f'img/{D}-gold_oil.jpg', 'title': f"WTI {f('CL=F','chg'):+.1f}%·비트코인 반등에 코인베이스 {g('COIN'):+.1f}%",
  'line': f"WTI는 {WTI:.2f}달러({won(WTI)})로 내렸고, 미국 전략비축유는 2억 6,710만 배럴로 사상 가장 적은 수준이 됐습니다. 금은 {GOLD:,.0f}달러({won(GOLD)})로 올랐습니다. 비트코인이 4만 7천 달러대({won(47000)})로 돌아오며 코인베이스는 {g('COIN'):+.2f}% 올랐습니다.",
  'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(COIN)', 'u': Y('COIN')}]},
]
for n in issue['news']:
    n['body'] = n['line']

issue['movers'] = [mv('SNDK', '샌디스크', '골드만 전망치 하향·낸드 값 걱정'), mv('TSLA', '테슬라', '스페이스X 합병 결렬'), mv('CRWD', '크라우드스트라이크', '소프트웨어주 약세'),
                   mv('MU', '마이크론', '번스타인 투자의견 하향'), mv('NVDA', '엔비디아', '분기 보고서 지연'), mv('COIN', '코인베이스', '비트코인 반등')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/8(화) 23:30', 'type': '시장', 'name': '미국 정규장 · 스페이스X 마지막 보호예수 해제', 'star': 3, 'why': '약 7억 9,760만 주가 팔 수 있는 물량이 됩니다.', 'src': ROW_WK},
 {'kst': '12/9(수) 아침', 'type': '실적', 'name': '룰루레몬·시놉시스(미국 12/8 장 마감 후)', 'star': 3, 'why': '소비 경기와 반도체 설계 소프트웨어 수요.', 'src': ROW_WK},
 {'kst': '12/10(목) 아침', 'type': '공시', 'name': '엔비디아 분기 보고서 제출 기한(미국 12/9)', 'star': 4, 'why': '내부 통제 약점이 어떻게 정리되는지.', 'src': TR_CHIP},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': 'FOMC 금리 결정 · 점도표 (04:30 워시 의장 회견)', 'star': 5, 'why': '인상은 거의 확실, 내년 인상 횟수가 관건.', 'src': YLIVE},
 {'kst': '12/10(목) 아침', 'type': '실적', 'name': '브로드컴·어도비(미국 12/9 장 마감 후)', 'star': 5, 'why': 'AI 칩 주문이 이어지는지.', 'src': ROW_WK},
 {'kst': '12/10(목) 22:30', 'type': '지표', 'name': '11월 소비자물가(CPI)', 'star': 5, 'why': '금리 인상 속도를 가늠할 숫자.', 'src': YLIVE},
 {'kst': '12/18(금) 아침', 'type': '실적', 'name': '마이크론 실적(미국 12/17)', 'star': 5, 'why': '번스타인의 "메모리 값 정점" 주장을 확인할 자리.', 'src': UW_MU},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-07', 'ev': [{'k': '급락', 't': '메모리주 · 번스타인', 'hl': True}, {'k': '급락', 't': '테슬라 합병 결렬'}]},
  {'d': '2026-12-08', 'ev': [{'k': '실적', 't': '룰루레몬·시놉시스', 'when': '장 후'}, {'k': '이벤트', 't': '스페이스X 보호예수 해제'}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}, {'k': '실적', 't': '브로드컴·어도비', 'when': '장 후', 'hl': True}, {'k': '공시', 't': '엔비디아 10-Q 기한'}]},
  {'d': '2026-12-10', 'ev': [{'k': '지표', 't': '11월 CPI', 'hl': True}, {'k': '실적', 't': '코스트코', 'when': '장 후'}]},
  {'d': '2026-12-17', 'ev': [{'k': '실적', 't': '마이크론', 'hl': True}]},
 ],
 'src': [{'t': 'Regards of Wall Street(이번 주)', 'u': ROW_WK}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': 'Unusual Whales(마이크론 실적일)', 'u': UW_MU}]}
issue['earnings'] = [
 {'date': '12/8(화)', 'time': '장 마감 후', 'company': '룰루레몬', 'ticker': 'LULU', 'done': False},
 {'date': '12/8(화)', 'time': '장 마감 후', 'company': '시놉시스', 'ticker': 'SNPS', 'done': False},
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '브로드컴', 'ticker': 'AVGO', 'done': False},
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '어도비', 'ticker': 'ADBE', 'done': False},
 {'date': '12/10(목)', 'time': '장 마감 후', 'company': '코스트코', 'ticker': 'COST', 'done': False},
 {'date': '12/17(목)', 'time': '장 마감 후', 'company': '마이크론', 'ticker': 'MU', 'done': False},
]

# ── 차트 머리말 ───────────────────────────────────────
HD = {'^IXIC': f"{f('^IXIC','chg'):+.2f}%, 20일선 {pct(f('^IXIC','close'), m('^IXIC','ma20')):+.1f}%",
      '^GSPC': f"{f('^GSPC','chg'):+.2f}%, 200일선 대비 {pct(f('^GSPC','close'), m('^GSPC','ma200')):+.1f}%",
      'SOXX': f"{f('SOXX','chg'):+.2f}%, 고점 대비 {pct(f('SOXX','close'), f('SOXX','hi52')):.1f}%"}
for c in issue['charts']:
    if c['sym'] in HD: c['headline'] = HD[c['sym']]

# ── 트리맵 ──────────────────────────────────────────
tmi = issue['treemap']['items']; ups = sum(1 for i in tmi if i['ch'] > 0)
secw = {}
for i in tmi:
    a = secw.setdefault(i['s'], [0, 0]); a[0] += i['w']; a[1] += i['w'] * i['ch']
sw = {k: round(b / a, 1) for k, (a, b) in secw.items()}
srt = sorted(tmi, key=lambda i: i['ch'])
KN = {'TSLA': '테슬라', 'CRWD': '크라우드스트라이크', 'GEV': 'GE버노바', 'MU': '마이크론', 'DELL': '델', 'NVDA': '엔비디아', 'FTNT': '포티넷', 'AMD': 'AMD',
      'META': '메타', 'DIS': '디즈니', 'MSFT': '마이크로소프트', 'NFLX': '넷플릭스', 'AAPL': '애플', 'GOOGL': '알파벳', 'INTC': '인텔', 'ORCL': '오라클',
      'MA': '마스터카드', 'GOOG': '알파벳C', 'AMZN': '아마존', 'LLY': '일라이릴리', 'KO': '코카콜라', 'ASML': 'ASML', 'TXN': '텍사스인스트루먼트'}
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 테슬라·반도체 급락, 메타는 강세",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:5]) + f"가 크게 빠졌습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}]}
issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '분기 보고서 지연·내부 통제 약점', 'MU': '번스타인 투자의견 하향', 'SNDK': '골드만 전망치 하향·낸드 값 걱정', 'SNXX': '샌디스크 하락을 2배로',
       'SOXL': '반도체 지수 하락을 3배로', 'SOXX': '반도체 급락', 'AMD': '반도체 동반 약세', 'QQQ': '나스닥100 하락', 'TQQQ': '나스닥100 하락을 3배로',
       'STX': '메모리·저장장치 약세', 'WDC': '메모리·저장장치 약세', 'INTC': '반도체 동반 약세', 'IBIT': '비트코인 4만 7천 달러대', 'MSTR': '비트코인 반등',
       'COIN': '비트코인 반등', 'TSLA': '스페이스X 합병 결렬', 'CRWD': '소프트웨어주 약세', 'FTNT': '소프트웨어주 약세', 'META': '기술주 약세 속 상승',
       'AVGO': '실적 앞두고 약세', 'ORCL': 'AI 인프라 약세', 'ARM': 'AI 칩주 약세', 'TSM': '반도체 동반 약세'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 골드만삭스가 1년 뒤 주가 전망치를 250달러에서 180달러로 낮췄고, 번스타인이 메모리 값 정점을 경고했습니다. 중국 YMTC 출하 증가 소식도 겹쳤습니다.",
          'MU': f"{g('MU'):+.1f}%. 번스타인이 투자의견을 한 단계 내리고 1년 뒤 주가 전망치를 1,300달러에서 760달러로 낮췄습니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 분기 보고서 제출을 늦추고 내부 통제 약점을 공개했습니다.",
          'TSLA': f"{g('TSLA'):+.2f}%. 스페이스X와 합병 협상이 기업 가치 이견으로 끝났습니다."}
TN = {'SNDK': {'y': [('골드만 전망치 하향(IBTimes)', IBT_SN)], 't': [('메모리 정점 경고(TokenPost)', TP_SN)]},
      'MU': {'y': [('번스타인 하향(Unusual Whales)', UW_MU)], 't': []},
      'NVDA': {'y': [('10-Q 지연(StockAnalysis)', SA_NV)], 't': []},
      'TSLA': {'y': [('합병 결렬(테크크런치)', TC_T)], 't': []}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['ns']['auto_ai'](q)
    q['h'] = ns['ns']['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판(이번 호는 새 카드를 못 받아 이전 판)"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/7 종가) 기준입니다. 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,313원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
