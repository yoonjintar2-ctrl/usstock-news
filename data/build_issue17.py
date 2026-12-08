"""제17호(2026-12-09 수, 미국 12/8 화 정규장) — build_issue14.py(평일 틀)를 돌린 뒤 1면·뉴스·일정·차트 문구·트리맵·내 종목을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉 12/8 종가)와 아래 출처의 확인값만."""
import json
src = open('data/build_issue14.py', encoding='utf-8').read()
REP = [("FX = 1318.20", "FX = 1318.61"),
       ("2026-12-04 16:00 ET 종가", "2026-12-08 16:00 ET 종가"),
       ("'no': 14, 'weekday': '토'", "'no': 17, 'weekday': '수'"),
       ("'2026-12-04(금) 뉴욕장'", "'2026-12-08(화) 뉴욕장'")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("2026-12-05", "2026-12-09")
src = src.replace("src = src[:src.rindex('json.dump(')]", "src = src[:src.rindex('json.dump(')].replace(\"gt = lambda t: next(i for i in tmi if i['t'] == t)['ch']\", \"gt = lambda t: next((i for i in tmi if i['t'] == t), {'ch': 0})['ch']\")", 1)
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue14.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']; mv = ns['mv']
D = '2026-12-09'
assert issue['date'] == D and issue['no'] == 17 and issue['weekday'] == '수', (issue['date'], issue['no'], issue['weekday'])

# ── 출처 (12/8 화) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-tuesday-dec-8-dow-sp-500-nasdaq-091431911.html'
GV = 'https://gvwire.com/2026/12/08/wall-street-indexes-gain-as-tech-rebounds-investors-await-fed-decision/'
MS_GF = 'https://www.gurufocus.com/news/9245527/why-microsoft-msft-stock-is-up-today-ai-safety-push-price-target-raise'
MS_INV = 'https://invezz.com/news/2026/12/08/why-microsoft-stock-is-up-in-premarket-trading-on-tuesday/'
MS_BZ = 'https://www.benzinga.com/trading-ideas/movers/26/12/63961342/microsoft-stock-jumps-whats-happening'
MS_FX = 'https://api.finexus.net/api/news/earnings/135000/html'
IBM_GF = 'https://www.gurufocus.com/news/9245247/why-ibm-ibm-stock-is-up-today-rbc-raises-target-encryption-boost'
MID = 'https://thelibraryestate.com/united-states-markets-midday-update-software-and-cybersecurity-extend-the-rebound-at-midday-dec-8-2026/'
BLM = 'https://en.bloomingbit.io/feed/news/126189'
CY_ST = 'https://stocktwits.com/news-articles/markets/equity/encryption-migration-points-to-multi-year-security-upgrade-cycle-says-td-cowen-says-net-ftnt-have-strong-product-fit/cN55vjuR9Ag'
CY_FV = 'https://finviz.com/news/430287/cybersecurity-stocks-surge-whats-driving-the-positivity'
CY_JA = 'https://journalarta.com/en/2026/12/05/cybersecurity-rally-could-extend-after-a-100-billion-plus-gain/'
APP_GF = 'https://www.gurufocus.com/news/9245625/why-applovin-app-stock-is-up-today-stifel-starts-at-buy'
APP_BZ = 'https://www.benzinga.com/trading-ideas/movers/26/12/63973529/applovin-stock-climbs-despite-short-report-alleging-shell-and-scam-storefronts'
APP_Y = 'https://finance.yahoo.com/markets/stocks/articles/applovin-shares-volatile-culper-research-190739927.html'
FOOL_MID = 'https://www.fool.com/coverage/stock-market-today/2026/12/08/stock-market-midday-dec-8-tesla-extends-10-rout-as-nasdaq-struggles-ahead-of-fed-decision/'
TIP = 'https://www.tipranks.com/news/stock-market-today-dec-8-markets-focus-on-feds-interest-rate-decision'
SCHWAB = 'https://www.schwab.com/learn/story/stock-market-update-open'
FF_SN = 'https://financefeeds.com/sandisk-sndk-stock-92-tuesday-after-11-percent-drop-on-bernstein-memory-call-bull-102-bear-85/'
BZ_SN = 'https://www.benzinga.com/markets/tech/26/12/63959732/sandisk-stock-moving-today-mondays-memory-chip-selloff'
W247_SN = 'https://247wallst.com/investing/2026/12/08/sandisk-stock-is-down-69-from-its-high-and-trades-at-6-times-earnings-bargain-or-trap/'
LULU_PR = 'https://financialcontent.com/article/bizwire-2026-12-8-lululemon-athletica-inc-reports-third-quarter-fiscal-2026-results-announces-plan-to-exit-footwear-category'
LULU_ST = 'https://www.stocktitan.net/news/LULU/lululemon-athletica-inc-reports-third-quarter-fiscal-2026-results-ih4doqkj6ecp.html'
LULU_CALL = 'https://za.investing.com/news/stock-market-news/earnings-call-transcript-lululemon-posts-q3-eps-beat-shares-fall-on-weak-sales-93CH-4618211'
LULU_AH = 'https://www.investing.com/news/earnings/lululemon-shares-fall-on-q3-results-and-outlook-cut-5074662'
LULU_BB = 'https://www.bloomberg.com/news/articles/2026-12-08/lululemon-to-phase-out-footwear-in-new-ceo-s-first-major-shift'
NV_BC = 'https://baltimorechronicle.com/economy/nvidia-stock-falls-5-7-as-ai-selloff-hits-wall-street-ahead-of-fed-rate-decision/'
TEK = 'https://www.tekedia.com/wall-street-slides-as-nvidia-tesla-selloffs-deepen-ai-market-concerns-ahead-of-fed-decision/'
ROW_WK = 'https://www.regardsofwallstreet.com/news/stock-market-week-ahead-december-7-2026'
UW_MU = 'https://unusualwhales.com/news/micron-stock-falls-bernstein-downgrade-memory-price-peak-2026-12-07'

SOX = f('^SOX', 'chg')
MS = cl('MSFT')
KN_ADD=({'MSFT': '마이크로소프트', 'APP': '앱러빈', 'IBM': 'IBM', 'CSCO': '시스코', 'PANW': '팔로알토', 'CRWD': '크라우드스트라이크'})

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '가장 큰 뉴스 · 마이크로소프트 · 소프트웨어',
 'title': f"마이크로소프트 {g('MSFT'):+.1f}%…소프트웨어·보안주가 기술주 반등 이끌어",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"마이크로소프트는 {MS:.2f}달러({won(MS)})로 {g('MSFT'):+.2f}% 올라 S&P 500을 가장 많이 끌어올린 종목이 됐습니다.", 'src': GV},
  {'t': "브래드 스미스 사장이 AI의 가장 위험한 쓰임새를 법으로 막자는 다섯 가지 제안을 내놨고, 정부가 위험한 AI 모델을 출시 전에 막을 수 있게 하자는 내용도 보도됐습니다.", 'src': YLIVE},
  {'t': f"티그리스 파이낸셜은 1년 뒤 주가 전망치를 690달러에서 710달러({won(710)})로 올렸습니다. 다만 이것이 상승의 직접 이유인지는 확인되지 않았습니다.", 'src': MS_GF},
  {'t': f"보안·소프트웨어주가 함께 올랐습니다. 포티넷 {g('FTNT'):+.1f}%, IBM {g('IBM'):+.1f}%, 시스코 {g('CSCO'):+.1f}%, 크라우드스트라이크 {g('CRWD'):+.1f}%였습니다.", 'src': MID},
  {'t': f'IBM은 RBC가 전망치를 300달러({won(300)})로 올리고, 웨드부시가 암호화 교체 수요를 짚은 것이 함께 거론됐습니다.', 'src': IBM_GF},
 ],
 'risks': [
  {'t': f"반도체는 반대로 빠졌습니다. 반도체 지수 {SOX:+.2f}%, 엔비디아 {g('NVDA'):+.2f}%로, 기술주 안에서도 흐름이 갈렸습니다.", 'src': YLIVE},
  {'t': f"마이크로소프트는 1달 새 {-10.1:+.1f}%였던 터라, 하루 반등이 추세 전환인지는 더 봐야 합니다.", 'src': Y('MSFT')},
  {'t': '연준 결정을 하루 앞두고 나온 반등이라, 금리 결과에 따라 흐름이 다시 바뀔 수 있습니다.', 'src': GV},
 ],
 'why': '엔비디아·메모리주가 흔들리는 사이 돈이 소프트웨어·보안 쪽으로 옮겨 가는 모습입니다. AI 규제와 암호화 교체 같은 새 이야기가 보안주의 이유로 붙고 있습니다.',
 'watch': ['연준 결정 뒤에도 소프트웨어 반등이 이어지는지', '브로드컴·어도비 실적(오늘 밤 장 마감 뒤)', '마이크로소프트 AI 규제 제안에 대한 정부 반응'],
 'src': [{'t': 'GV Wire(로이터 마감 전)', 'u': GV}, {'t': 'GuruFocus(MSFT)', 'u': MS_GF}, {'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}, {'t': 'GuruFocus(IBM)', 'u': IBM_GF}],
 'react': [
  {'p': '시장', 't': '마이크로소프트가 S&P 500 상승을 가장 크게 끌었다는 정리', 'u': GV},
  {'p': '분석', 't': 'AI 안전 제안과 전망치 상향이 겹쳤지만 직접 원인은 불분명하다는 글', 'u': MS_GF},
  {'p': '시장', 't': '장 전부터 마이크로소프트가 오른 이유를 짚은 기사', 'u': MS_INV},
  {'p': '시장', 't': '마이크로소프트 주가가 뛴 배경을 묻는 속보', 'u': MS_BZ},
  {'p': '분석', 't': 'AI 규제 제안과 기술주 반등이 맞물렸다는 해석', 'u': MS_FX},
  {'p': '시장', 't': '소프트웨어·보안주가 한낮까지 반등을 넓혔다는 중간 정리', 'u': MID},
  {'p': '분석', 't': '암호화 교체가 여러 해짜리 보안 투자 주기가 될 수 있다는 증권사 시각', 'u': CY_ST},
  {'p': '분석', 't': '보안주 상승세가 이어질 수 있다는 글', 'u': CY_JA},
  {'p': '시장', 't': '소프트웨어 강세에 다우도 반등했다는 장중 기사', 'u': BLM},
  {'p': '전문가', 't': 'RBC·웨드부시가 IBM에 긍정적인 이유를 짚었다는 전달', 'u': IBM_GF},
 ],
}
TN10 = f('^TNX', 'close'); VX = f('^VIX', 'close')
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 연준',
 'title': f"내일 새벽 4시 금리 결정…인상은 거의 확실, 공포 지수 {f('^VIX','chg'):+.1f}%",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': '연준은 이틀짜리 회의를 미국 12/9(수)에 마치고 금리를 발표합니다. 한국 시간으로 12/10(목) 새벽 4시, 워시 의장 회견은 4시 반입니다.', 'src': GV},
  {'t': '시카고상품거래소 페드워치 기준으로 0.25%p 인상이 널리 예상된다고 보도됐습니다. 물가가 계속 높고 고용이 버티는 것이 이유로 꼽힙니다.', 'src': YLIVE},
  {'t': f"미국 10년 국채 금리는 {TN10:.2f}%로 그대로였고, 공포 지수(VIX)는 {VX:.2f}로 {f('^VIX','chg'):+.1f}% 내렸습니다.", 'src': Y('^VIX')},
  {'t': '시장은 금리 결정 자체보다 점도표(위원들의 앞으로 금리 예상)와 의장 발언을 더 본다고 전해졌습니다.', 'src': GV},
  {'t': '10월 무역적자는 1,203억 달러(약 158조 원)로 19개월 만에 가장 컸고, AI 데이터센터 장비 수입이 한 원인으로 꼽혔습니다.', 'src': YLIVE},
 ],
 'risks': [
  {'t': '인상 폭이 예상보다 크거나 점도표가 내년 인상을 더 많이 그리면 기술주에 부담이 될 수 있습니다.', 'src': SCHWAB},
  {'t': '반대로 인상이 마지막이라는 신호가 나오면 반등 재료가 될 수 있다는 시각도 있습니다.', 'src': TIP},
  {'t': '같은 주에 11월 소비자물가(12/10 밤 10시 반, 한국 시간)가 나와 결정 뒤에도 흔들릴 수 있습니다.', 'src': ROW_WK},
 ],
 'why': '금리가 오르면 앞으로 벌 돈의 현재 가치가 줄어 성장주·기술주가 가장 먼저 흔들립니다. 오늘 새벽 결정은 이번 주 모든 종목의 방향을 정하는 이벤트입니다.',
 'watch': ['인상 폭(0.25%p인지)', '점도표의 2027년 금리 예상', '워시 의장 회견의 말투'],
 'src': [{'t': 'GV Wire(로이터)', 'u': GV}, {'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}, {'t': '슈왑', 'u': SCHWAB}, {'t': 'TipRanks', 'u': TIP}],
 'react': [
  {'p': '시장', 't': '0.25%p 인상은 거의 굳어졌다는 트레이더 시각', 'u': YLIVE},
  {'p': '시장', 't': '점도표 변화와 의장 회견을 지켜본다는 정리', 'u': GV},
  {'p': '분석', 't': '인상 가능성이 큰 회의를 앞두고 기술주가 반등을 시도했다는 글', 'u': SCHWAB},
  {'p': '시장', 't': '시장 초점은 금리 결정에 맞춰져 있다는 장 시작 정리', 'u': TIP},
  {'p': '시장', 't': '연준 결정을 앞두고 나스닥이 힘겨웠다는 한낮 정리', 'u': FOOL_MID},
  {'p': '분석', 't': '엔비디아 공시 기한과 연준 결정이 겹친 하루라는 해석', 'u': 'https://finance.biggo.com/news/d5ceaa3e-9f9d-4687-9c57-faf0aa19c14c'},
  {'p': '시장', 't': '회의 시작과 함께 주가가 오름세로 출발했다는 기사', 'u': 'https://jbiznews.com/stocks-open-higher-as-fed-meeting-gets-underway/'},
  {'p': '분석', 't': '두 번의 기술주 매도 뒤 선물이 올랐다는 장 전 정리', 'u': 'https://eurasiabusinessnews.com/2026/12/08/stock-market-today-december-8-2026-futures-rise-before-the-fed-meeting-after-two-tech-sell-offs'},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"마이크로소프트와 소프트웨어·보안주가 끌어 세 지수가 함께 올랐습니다. 반도체 지수는 {SOX:+.2f}%로 약했습니다.",
 'src': GV,
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 ──────────────────────────────────────
GOLD = f('GC=F', 'close'); WTI = f('CL=F', 'close')
NV = cl('NVDA'); SN = cl('SNDK'); MU = cl('MU'); AP = cl('APP')
issue['news'] = [
 {'tag': '메모리', 'img': f'img/{D}-memory.jpg', 'title': f"샌디스크 {g('SNDK'):+.1f}%·마이크론 {g('MU'):+.1f}%…메모리주 이틀째 약세",
  'line': f"전날 번스타인의 '메모리 값 정점' 경고에 크게 빠진 메모리주가 하루 더 밀렸습니다. 샌디스크 {SN:.2f}달러({won(SN)}), 마이크론 {MU:.2f}달러({won(MU)}). 스티펠은 마이크론 1년 뒤 주가 전망치를 1,500달러에서 1,000달러({won(1000)})로 낮췄지만 매수 의견은 유지했습니다. 반면 SK하이닉스는 약 2% 올랐다고 전해졌습니다.",
  'src': [{'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}, {'t': 'FinanceFeeds(샌디스크)', 'u': FF_SN}, {'t': '벤징가', 'u': BZ_SN}]},
 {'tag': 'AI 칩', 'img': f'img/{D}-nvda.jpg', 'title': f"엔비디아 {g('NVDA'):+.1f}%…오늘 분기 보고서 기한, 내일 의회 출석",
  'line': f"엔비디아는 {NV:.2f}달러({won(NV)})로 5거래일째 밀렸습니다(1주 {f('NVDA','w1'):+.1f}%). 늦춘 분기 보고서 제출 기한이 미국 12/9이고, 젠슨 황은 12/10 하원 정보위원회에 출석할 예정이라고 보도됐습니다.",
  'src': [{'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}, {'t': 'Tekedia', 'u': TEK}]},
 {'tag': '광고 기술', 'img': f'img/{D}-cyber.jpg', 'title': f"앱러빈 {g('APP'):+.1f}%…공매도 보고서에도 '매수' 첫 평가",
  'line': f"공매도 업체 컬퍼 리서치가 앱러빈 광고 상점 일부가 가짜라고 주장하는 보고서를 냈지만, 스티펠이 '매수'로 분석을 시작하면서 주가는 {AP:.2f}달러({won(AP)})로 {g('APP'):+.1f}% 올랐습니다.",
  'src': [{'t': 'GuruFocus(스티펠)', 'u': APP_GF}, {'t': '벤징가(컬퍼 보고서)', 'u': APP_BZ}, {'t': '야후 파이낸스', 'u': APP_Y}]},
 {'tag': '실적', 'img': f'img/{D}-ledger.jpg', 'title': '룰루레몬 매출 9% 감소…신발 사업 접는다',
  'line': f"룰루레몬은 3분기 매출이 23억 4천만 달러(약 3조 857억 원)로 9% 줄고, 미주 매출이 16% 줄었다고 밝혔습니다. 4분기 매출 전망은 14~17% 감소이고, 2027년 상반기에 신발 판매를 그만둘 계획입니다. 조정 주당순이익은 1.74달러({won(1.74)})로 예상을 넘었지만 약 0.56달러는 관세 환급 효과였습니다. 하이디 오닐 CEO는 콜에서 가장 큰 문제는 '제품'이고 상품 가짓수가 너무 많아졌다고 했으며, 2027년은 '재정비의 해'로 3월에 3년 계획을 내놓겠다고 했습니다. 주가는 시간외에서 90.48달러({won(90.48)})로 5.9% 내렸습니다. 콜 내용 반영(08:21)",
  'src': [{'t': '룰루레몬 보도자료', 'u': LULU_PR}, {'t': 'StockTitan', 'u': LULU_ST}, {'t': '블룸버그', 'u': LULU_BB}, {'t': '인베스팅닷컴(콜 녹취)', 'u': LULU_CALL}, {'t': '인베스팅닷컴(시간외)', 'u': LULU_AH}]},
 {'tag': '유가·금', 'img': f'img/{D}-gold_oil.jpg', 'title': f"WTI {WTI:.2f}달러({won(WTI)})…호르무즈 위험에도 공급 과잉이 앞서",
  'line': f"WTI는 {WTI:.2f}달러({won(WTI)})로 마감했습니다. 장중엔 11월 말 이후 가장 낮은 수준까지 내려갔고, 호르무즈 해협 유조선 피해 보도보다 공급 과잉 신호가 더 크게 작용했다고 전해졌습니다. 금은 {GOLD:,.0f}달러({won(GOLD)})로 거의 그대로였습니다.",
  'src': [{'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(WTI)', 'u': Y('CL=F')}]},
]
for n in issue['news']:
    n['body'] = n['line']

issue['movers'] = [mv('MSFT', '마이크로소프트', 'AI 규제 제안·소프트웨어 반등'), mv('APP', '앱러빈', '스티펠 매수 첫 평가'), mv('FTNT', '포티넷', '보안주 강세'),
                   mv('IBM', 'IBM', 'RBC 전망치 상향'), mv('MU', '마이크론', '메모리주 이틀째 약세'), mv('NVDA', '엔비디아', '5거래일째 하락')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': 'FOMC 금리 결정 · 점도표 (04:30 워시 의장 회견)', 'star': 5, 'why': '0.25%p 인상이 널리 예상, 내년 인상 횟수가 관건.', 'src': GV},
 {'kst': '12/10(목) 아침', 'type': '실적', 'name': '브로드컴·어도비(미국 12/9 장 마감 후)', 'star': 5, 'why': 'AI 칩 주문과 소프트웨어 수요.', 'src': ROW_WK},
 {'kst': '12/10(목) 아침', 'type': '공시', 'name': '엔비디아 분기 보고서 제출 기한(미국 12/9)', 'star': 4, 'why': '내부 통제 약점이 어떻게 정리되는지.', 'src': TEK},
 {'kst': '12/10(목) 22:30', 'type': '지표', 'name': '11월 소비자물가(CPI)', 'star': 5, 'why': '금리 결정 직후 나오는 물가 숫자.', 'src': ROW_WK},
 {'kst': '12/11(금) 아침', 'type': '실적', 'name': '코스트코(미국 12/10 장 마감 후)', 'star': 3, 'why': '미국 소비 체력.', 'src': ROW_WK},
 {'kst': '12/18(금) 아침', 'type': '실적', 'name': '마이크론 실적(미국 12/17)', 'star': 5, 'why': '"메모리 값 정점" 논쟁을 확인할 자리.', 'src': UW_MU},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-08', 'ev': [{'k': '반등', 't': '소프트웨어·보안주', 'hl': True}, {'k': '실적', 't': '룰루레몬', 'when': '장 후'}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}, {'k': '실적', 't': '브로드컴·어도비', 'when': '장 후', 'hl': True}, {'k': '공시', 't': '엔비디아 10-Q 기한'}]},
  {'d': '2026-12-10', 'ev': [{'k': '지표', 't': '11월 CPI', 'hl': True}, {'k': '실적', 't': '코스트코', 'when': '장 후'}]},
  {'d': '2026-12-17', 'ev': [{'k': '실적', 't': '마이크론', 'hl': True}]},
 ],
 'src': [{'t': 'Regards of Wall Street(이번 주)', 'u': ROW_WK}, {'t': 'GV Wire', 'u': GV}, {'t': 'Unusual Whales(마이크론 실적일)', 'u': UW_MU}]}
issue['earnings'] = [
 {'date': '12/8(화)', 'time': '장 마감 후', 'company': '룰루레몬', 'ticker': 'LULU', 'done': True},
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
KN.update(KN_ADD)
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 소프트웨어·보안주 반등, 반도체는 약세",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:5]) + f"가 약했습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}]}
issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '5거래일째 하락·공시 기한 앞둬', 'MU': '메모리주 이틀째 약세', 'SNDK': '메모리 값 정점 걱정 이어져', 'SNXX': '샌디스크 하락을 2배로',
       'SOXL': '반도체 지수 하락을 3배로', 'SOXX': '반도체 약세', 'AMD': '반도체 약세', 'QQQ': '나스닥100 반등', 'TQQQ': '나스닥100 상승을 3배로',
       'STX': '메모리주 속 소폭 상승', 'WDC': '보합', 'INTC': '반도체 약세', 'IBIT': '비트코인 약세', 'MSTR': '비트코인 약세',
       'COIN': '보합', 'TSLA': 'BNP 투자의견 하향', 'CRWD': '보안주 강세', 'FTNT': '보안주 강세', 'META': '기술주 반등',
       'MSFT': 'AI 규제 제안·소프트웨어 반등', 'AVGO': '실적 앞두고 소폭 상승', 'ORCL': '소프트웨어 반등', 'ARM': '반도체 약세', 'TSM': '반도체 약세',
       'PANW': '보안주 강세', 'PLTR': '소프트웨어 반등', 'NOW': '소프트웨어 반등', 'SNOW': '소프트웨어 반등'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 전날 번스타인의 메모리 값 정점 경고로 11% 넘게 빠진 뒤 하루 더 밀렸습니다.",
          'MU': f"{g('MU'):+.1f}%. 스티펠이 1년 뒤 주가 전망치를 1,500달러에서 1,000달러로 낮췄습니다(매수 유지).",
          'NVDA': f"{g('NVDA'):+.2f}%. 미국 12/9가 분기 보고서 제출 기한입니다.",
          'MSFT': f"{g('MSFT'):+.2f}%. AI 규제 제안과 소프트웨어 반등이 겹쳤습니다."}
TN = {'SNDK': {'y': [('화요일 흐름(FinanceFeeds)', FF_SN)], 't': [('메모리 매도 정리(벤징가)', BZ_SN)]},
      'MU': {'y': [('장중 라이브(야후)', YLIVE)], 't': []},
      'NVDA': {'y': [('엔비디아 일정(Tekedia)', TEK)], 't': []},
      'MSFT': {'y': [('MSFT 상승 이유(GuruFocus)', MS_GF)], 't': []}}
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
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/8 종가) 기준입니다. 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,319원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
