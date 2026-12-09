"""제18호(2026-12-10 목, 미국 12/9 수 정규장) — build_issue17.py 틀을 돌린 뒤 1면·뉴스·일정·차트 문구·트리맵·내 종목을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉 12/9 종가)와 아래 출처의 확인값만. 브로드컴·어도비는 06:20 발행 시점 보도자료 숫자만(콜 내용은 업데이트 예정)."""
import json
src = open('data/build_issue17.py', encoding='utf-8').read()
REP = [('("FX = 1318.20", "FX = 1318.61")', '("FX = 1318.20", "FX = 1318.41")'),
       ('("2026-12-04 16:00 ET 종가", "2026-12-08 16:00 ET 종가")', '("2026-12-04 16:00 ET 종가", "2026-12-09 16:00 ET 종가")'),
       ("(\"'no': 14, 'weekday': '토'\", \"'no': 17, 'weekday': '수'\")", "(\"'no': 14, 'weekday': '토'\", \"'no': 18, 'weekday': '목'\")"),
       ("(\"'2026-12-04(금) 뉴욕장'\", \"'2026-12-08(화) 뉴욕장'\")", "(\"'2026-12-04(금) 뉴욕장'\", \"'2026-12-09(수) 뉴욕장'\")"),
       ('src = src.replace("2026-12-05", "2026-12-09")', 'src = src.replace("2026-12-05", "2026-12-10")'),
       ("D = '2026-12-09'\nassert issue['date'] == D and issue['no'] == 17 and issue['weekday'] == '수'",
        "D = '2026-12-10'\nassert issue['date'] == D and issue['no'] == 18 and issue['weekday'] == '목'")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue17.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']; mv = ns['mv']
D = '2026-12-10'
assert issue['date'] == D and issue['no'] == 18 and issue['weekday'] == '목', (issue['date'], issue['no'], issue['weekday'])

# ── 출처 (12/9 수) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-wednesday-december-9-dow-sp-500-nasdaq-091741216.html'
EBN = 'https://eurasiabusinessnews.com/2026/12/09/stock-market-today-december-9-2026-fed-raises-rates-to-4-00-4-25-and-stocks-slip-as-warsh-speaks/'
FED_IV = 'https://finance.yahoo.com/economy/policy/articles/instant-view-fed-unanimously-raises-191427709.html'
FED_KIT = 'https://www.kitco.com/news/off-the-wire/2026-12-09/fed-unanimously-raises-rates-treasury-yields-pull-back'
FED_CNBC = 'https://www.cnbc.com/2026/12/09/fed-rate-decision-december-2026-live-updates.html'
FED_KIP = 'https://www.kiplinger.com/investing/live/december-fed-meeting-2026-updates-and-commentary'
FED_BBG = 'https://www.bloomberg.com/news/articles/2026-12-09/us-stock-futures-fall-ahead-of-fed-meeting-broadcom-earnings'
FED_WHBL = 'https://whbl.com/2026/12/09/instant-view-fed-unanimously-raises-rates-by-a-quarter-point/'
FED_XTB = 'https://xtb.com/cy/market-analysis/news-and-research/fed-chair-warsh-speaks-live'
MU_Y = 'https://finance.yahoo.com/markets/article/micron-stock-surges-8-as-lockup-for-stock-repurchases-expires-160651211.html'
MU_TR = 'https://www.tipranks.com/news/micron-stock-mu-jumps-nearly-10-as-chips-act-buyback-limits-expire-ahead-of-earnings'
MU_GF = 'https://www.gurufocus.com/news/9247988/micron-stock-soars-as-major-buyback-restriction-expires-ahead-of-earnings'
MU_SA = 'https://seekingalpha.com/news/4680818-ai-chip-stocks-gain-micron-jumps-on-buyback-freedom'
MU_INV = 'https://in.investing.com/news/stock-market-news/micron-jumps-10-as-35-billion-buyback-authorization-becomes-available-5749267'
MU_FLY = 'https://www.tipranks.com/news/the-fly/micron-shares-rise-as-buyback-restrictions-expire-thefly-news'
MU_TECHI = 'https://www.techi.com/micron-stock-jumps-buyback-window-opens-rbc-dram/'
MU_ST130 = 'https://stocktwits.com/news-articles/markets/equity/micron-s-130-b-buyback-opportunity-why-this-one-analyst-reportedly-sees-a-massive-shareholder-return-ahead/cN5jFsuR9vt'
MU_STALL = 'https://stocktwits.com/news-articles/markets/equity/micron-should-buy-back-entire-company-investor-says-traders-eye-fresh-repurchases-with-chips-act-restrictions-expiring/cN50k2SR9u6'
MU_STBN = 'https://stocktwits.com/news-articles/markets/equity/bernstein-slashes-micron-rating-sees-limited-upside-from-new-buybacks-price-increases/cN5WfFMR9tU'
MU_RBC = 'https://finance.yahoo.com/markets/stocks/articles/micron-faces-limited-memory-oversupply-143828592.html'
SN_FOOL = 'https://www.fool.com/investing/2026/12/09/why-did-sandisk-stock-pop-today/'
AVGO_PR = 'https://www.prnewswire.com/news-releases/broadcom-inc-announces-fourth-quarter-and-fiscal-year-2026-financial-results-and-quarterly-dividend-302962491.html'
AVGO_ST = 'https://www.stocktitan.net/news/AVGO/broadcom-inc-announces-fourth-quarter-and-fiscal-year-2026-financial-lwpc49w5bb65.html'
AVGO_247 = 'https://247wallst.com/investing/2026/12/09/live-forget-beating-estimates-will-broadcoms-q4-earnings-tonight-show-it-can-overcome-ais-headwinds/'
ADBE_AP = 'https://finance.yahoo.com/markets/stocks/articles/adobe-fiscal-q4-earnings-snapshot-211318411.html'
ADBE_PR = 'https://www.sec.gov/Archives/edgar/data/796343/000079634326000177/adbeex991q426.htm'
MS_GF = 'https://www.gurufocus.com/news/9248447/why-is-microsoft-msft-stock-down-today-analyst-warnings-software-selloff'
FOOL_MID = 'https://fool.com/coverage/stock-market-today/2026/12/09/stock-market-midday-dec-9-investors-await-fed-rate-decision-and-chewy-soars-almost-30'
MS_INV = 'https://www.investing.com/news/stock-market-news/why-is-microsoft-stock-sliding-today-93CH-5076846'
RIVN_UW = 'https://unusualwhales.com/news/rivian-stock-falls-autonomy-ai-day-driverless-uber-2026-12-09'
RIVN_MC = 'https://moneycheck.com/rivian-rivn-unveils-d2-robotaxi-and-unlocks-250-million-from-uber/'
APP_247 = 'https://247wallst.com/investing/2026/12/09/wall-street-shrugs-off-short-seller-report-on-applovin-as-stock-surges-11/'
NV_10Q = 'https://www.fool.com/investing/2026/12/08/nvidia-is-supposed-to-submit-its-10-q-filing-by-dec-9-here-s-what-would-happen-if-it-misses-the-deadline/'
HYNIX = 'https://en.sedaily.com/market/2026/12/09/sk-hynix-falls-over-3-percent-why-4-am-tomorrow-matters'
ROW_WK = 'https://www.regardsofwallstreet.com/news/stock-market-week-ahead-december-7-2026'
UW_MU = 'https://unusualwhales.com/news/micron-stock-falls-bernstein-downgrade-memory-price-peak-2026-12-07'

SOX = f('^SOX', 'chg')
MU = cl('MU'); SN = cl('SNDK'); WD = cl('WDC'); ST = cl('STX')
KN_ADD = {'MU': '마이크론', 'SNDK': '샌디스크', 'WDC': '웨스턴디지털', 'STX': '씨게이트', 'PLTR': '팔란티어', 'MRVL': '마벨', 'CRM': '세일즈포스',
          'ACN': '액센츄어', 'PANW': '팔로알토', 'AMAT': '어플라이드', 'GE': 'GE에어로', 'TXN': '텍사스인스트루먼트', 'CSCO': '시스코', 'FTNT': '포티넷'}

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '가장 큰 뉴스 · 마이크론 · 메모리',
 'title': f"마이크론 {g('MU'):+.1f}%…2년 묶였던 자사주 매입 풀리자 메모리주 일제히 반등",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"마이크론은 {MU:.2f}달러({won(MU)})로 {g('MU'):+.2f}% 올랐습니다. 미국 반도체 지원법(칩스법) 보조금을 받으며 2년간 걸려 있던 자사주 매입 제한이 12/9로 끝난 것이 이유로 보도됐습니다.", 'src': MU_Y},
  {'t': f"이사회가 10월에 늘려 둔 자사주 매입 한도는 약 351억 6천만 달러({jo(351.6)})이고, 12/9부터 쓸 수 있습니다. 다만 실제로 언제 사들이기 시작할지는 회사가 아직 밝히지 않았습니다.", 'src': MU_TR},
  {'t': f"메모리주가 함께 올랐습니다. 샌디스크 {g('SNDK'):+.1f}%({SN:.2f}달러, {won(SN)}), 웨스턴디지털 {g('WDC'):+.1f}%, 씨게이트 {g('STX'):+.1f}%, 필라델피아 반도체 지수 {SOX:+.2f}%였습니다.", 'src': Y('SNDK')},
  {'t': '샌디스크는 장 초반 사흘째 하락으로 가다가 돌아섰고, 마이크론처럼 자사주 매입에 나설 수 있다는 기대가 거론됐습니다.', 'src': SN_FOOL},
  {'t': 'RBC는 디램 값 강세가 앞으로 4~5분기 더 갈 수 있다고 봤습니다. 마이크론 실적은 미국 12/17(한국 12/18 아침)입니다.', 'src': MU_TR},
 ],
 'risks': [
  {'t': '번스타인은 이번 주 마이크론 의견을 낮추며 메모리 값이 6~12개월 안에 정점을 찍을 수 있다고 봤습니다. 자사주 매입이 이 걱정까지 풀어 주는 것은 아닙니다.', 'src': MU_STBN},
  {'t': f"마이크론은 6월 가장 높았던 때(1,255달러, {won(1255)})보다 아직 약 40% 낮습니다. 하루 반등이 추세 전환인지는 실적에서 확인해야 합니다.", 'src': MU_TR},
  {'t': '연준이 금리를 올리고 내년 추가 인상을 예고해, 값비싼 성장주에는 부담이 남아 있습니다.', 'src': FED_IV},
 ],
 'why': '이번 주 내내 "메모리 값 정점" 걱정에 밀리던 메모리주가, 회사가 직접 주식을 사들일 수 있는 길이 열리며 하루 만에 반등했습니다. 샌디스크 투자자에겐 같은 업종 전체의 분위기를 바꾼 하루입니다.',
 'watch': ['마이크론이 실제 매입을 언제 시작하는지', '12/17 마이크론 실적과 디램·낸드 값 전망', '샌디스크도 자사주 매입을 늘리는지'],
 'src': [{'t': '야후 파이낸스(마이크론)', 'u': MU_Y}, {'t': 'TipRanks(칩스법·자사주)', 'u': MU_TR}, {'t': '모틀리풀(샌디스크)', 'u': SN_FOOL}, {'t': 'GuruFocus', 'u': MU_GF}],
 'react': [
  {'p': '시장', 't': '자사주 매입 족쇄가 풀리자 마이크론이 10% 넘게 뛰었다는 정리', 'u': MU_Y},
  {'p': '분석', 't': '매입 규모가 1년에 시가총액의 15%까지 될 수 있다는 증권사 추정이 소개됨', 'u': MU_TR},
  {'p': '스톡트윗', 't': '매입 여력이 최대 1,300억 달러(약 171조 원)까지 갈 수 있다는 분석에 기대가 커졌다는 분위기', 'u': MU_ST130},
  {'p': '스톡트윗', 't': '"회사를 통째로 사들여도 된다"는 투자자 의견까지 나올 만큼 들뜬 반응', 'u': MU_STALL},
  {'p': '전문가', 't': '번스타인은 자사주 매입·가격 인상의 효과가 크지 않다며 의견을 낮췄다는 반대 시각', 'u': MU_STBN},
  {'p': '분석', 't': 'RBC는 메모리 공급 과잉 위험이 제한적이라고 봤다는 전달', 'u': MU_RBC},
  {'p': '시장', 't': '칩·AI 주식이 함께 오르며 마이크론이 앞장섰다는 장중 기사', 'u': MU_SA},
  {'p': '시장', 't': '351억 달러(약 46조 원) 매입 한도를 쓸 수 있게 된 날이라는 속보', 'u': MU_INV},
  {'p': '분석', 't': '샌디스크도 매입에 나설 수 있다며 같이 오른 이유를 짚은 글', 'u': SN_FOOL},
  {'p': '시장', 't': '실적을 일주일 앞두고 나온 호재라는 해석', 'u': MU_GF},
 ],
}
TN10 = f('^TNX', 'close'); VX = f('^VIX', 'close')
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 연준',
 'title': '연준 0.25%p 인상, 4.00~4.25%…내년에도 두 번 더 올릴 수 있다는 점도표',
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': '연준은 기준금리를 0.25%p 올려 4.00~4.25%로 정했습니다. 투표권자 12명 모두 찬성했고, 9월에 이은 이번 국면 두 번째 인상입니다.', 'src': EBN},
  {'t': '새 점도표는 2027년에 최소 0.5%p 더 올리는 그림이었고, 18명 중 8명은 세 번 인상을 그렸습니다. 9월 점도표에는 2027년 인상이 없었습니다.', 'src': FED_IV},
  {'t': f"발표 뒤 미국 10년 국채 금리는 {TN10:.2f}%로 내렸고(2년물은 4.79%로 보도), 두 금리 차가 2년 만에 가장 좁아졌습니다. 공포 지수(VIX)는 {VX:.2f}로 {f('^VIX','chg'):+.1f}%였습니다.", 'src': FED_IV},
  {'t': f"워시 의장 회견 중 지수가 0.5% 안팎 밀렸지만, 마감은 S&P 500 {f('^GSPC','chg'):+.2f}%, 나스닥 {f('^IXIC','chg'):+.2f}%, 다우 {f('^DJI','chg'):+.2f}%로 거의 제자리였습니다.", 'src': Y('^GSPC')},
  {'t': '선물 시장은 1/27 회의에서 한 번 더 올릴 확률을 약 3분의 2로 반영했다고 전해졌습니다.', 'src': EBN},
 ],
 'risks': [
  {'t': '긴축이 이어지면 오래 기다려야 돈을 버는 기술·AI주가 압박받을 수 있다는 시각이 나왔습니다.', 'src': FED_IV},
  {'t': '반대로 연준이 물가를 확실히 잡겠다는 신호라 장기 금리는 오히려 내려갔다는 점은 주식에 나쁘지 않을 수 있습니다.', 'src': FED_KIT},
  {'t': '오늘 밤 11월 소비자물가가 예상보다 높으면 1월 인상 확률이 더 올라갈 수 있습니다.', 'src': ROW_WK},
 ],
 'why': '금리 인상 자체는 다 알려져 있었지만, 내년에도 더 올린다는 그림이 새로 나왔습니다. 금리가 계속 오르면 성장주의 값어치 계산이 불리해져 이번 겨울 기술주 흐름을 정할 변수입니다.',
 'watch': ['오늘 밤 11월 소비자물가', '1/27 회의 추가 인상 확률', '2년·10년 금리 차가 더 좁아지는지'],
 'src': [{'t': '야후 파이낸스(로이터 즉석 반응)', 'u': FED_IV}, {'t': 'Eurasia Business News', 'u': EBN}, {'t': '키트코(로이터)', 'u': FED_KIT}, {'t': 'CNBC 라이브', 'u': FED_CNBC}],
 'react': [
  {'p': '전문가', 't': '인상은 예상대로였고 만장일치와 점도표가 더 중요하다는 평가', 'u': FED_IV},
  {'p': '전문가', 't': '9월엔 없던 2027년 두 번 인상이 진짜 놀라움이라는 시각', 'u': FED_IV},
  {'p': '전문가', 't': '쉬운 돈의 시대가 끝났고 시장의 진짜 반응은 하루 이틀 뒤에 나온다는 의견', 'u': FED_IV},
  {'p': '전문가', 't': '긴축이 이어지면 AI·기술주보다 방어주가 유리할 수 있다는 전망', 'u': FED_IV},
  {'p': '전문가', 't': '다음 인상 속도는 소비자물가부터 데이터에 달렸다는 골드만삭스 자산운용 시각', 'u': FED_IV},
  {'p': '분석', 't': '세 번 인상을 그린 8명이 "정책 실수"가 될 수 있다는 우려', 'u': EBN},
  {'p': '시장', 't': '발표 뒤 국채 금리가 내려갔다는 정리', 'u': FED_KIT},
  {'p': '시장', 't': '트레이더들이 연준 결정을 소화하며 워시 의장 발언에 대비했다는 기사', 'u': FED_BBG},
  {'p': '시장', 't': '연준이 대통령의 인하 요구를 받아들이지 않았다는 보도', 'u': FED_WHBL},
  {'p': 'TV', 't': '회견 내내 시장이 출렁였다는 실시간 중계', 'u': FED_CNBC},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"연준 인상에 장중 밀렸다가 거의 제자리로 마감했습니다. 반도체 지수는 마이크론이 끌어 {SOX:+.2f}%, 소프트웨어주는 약했습니다.",
 'src': Y('^GSPC'),
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 ──────────────────────────────────────
GOLD = f('GC=F', 'close'); WTI = f('CL=F', 'close')
AV = cl('AVGO'); AD = cl('ADBE'); MS = cl('MSFT')
issue['news'] = [
 {'tag': '실적', 'img': f'img/{D}-nvda.jpg', 'title': '브로드컴 매출 97% 증가…AI 칩 매출 245% 늘고 다음 분기도 더 큰 전망',
  'line': f"브로드컴은 장 마감 뒤 4분기 매출 354억 달러(약 46조 7천억 원, 1년 전보다 97% 증가), AI 반도체 매출 223억 달러(약 29조 4천억 원, 245% 증가)를 발표했습니다. 조정 주당순이익은 3.91달러({won(3.91)})로 예상(3.83달러 안팎)을 넘었습니다. 다음 분기 매출은 약 387억 달러(약 51조 원), AI 반도체 매출은 260억 달러(약 34조 3천억 원)로 내다봤고 배당은 0.72달러({won(0.72)})로 11% 늘렸습니다. 정규장 종가는 {AV:.2f}달러({won(AV)}, {g('AVGO'):+.1f}%)이고, 발표 직후 시간외에서는 약 +1~3% 올랐습니다(콜 이후 시간외 마감가는 확인되지 않음). 실적 콜에서 혹 탄 CEO는 내년(2027 회계연도) AI 매출 전망 약 1,150억 달러({jo(1150)})를 다시 설명하며 \"수요가 이 전망보다 실제로 더 크다\"고 말했습니다. 맞춤 AI 칩(XPU) 고객은 6곳이라고 했고, 첨단 반도체·기판·고대역폭메모리(HBM) 공급이 병목이라고 짚었습니다. 다음 분기 매출총이익률은 약 73%로 직전(78%)보다 낮아질 것으로 안내됐다고 전해졌습니다. 콜 내용 반영(08:22).",
  'src': [{'t': '브로드컴 보도자료', 'u': AVGO_PR}, {'t': 'StockTitan', 'u': AVGO_ST}, {'t': '24/7 월스트리트(콜 라이브)', 'u': AVGO_247}, {'t': '야후 파이낸스(시간외)', 'u': 'https://finance.yahoo.com/technology/ai/articles/broadcom-surges-ai-chip-growth-215220244.html'}, {'t': '서울경제(시간외)', 'u': 'https://en.sedaily.com/world/2026/12/10/broadcom-ai-chip-revenue-jumps-245-percent-offers-upbeat'}]},
 {'tag': '소프트웨어', 'img': f'img/{D}-ledger.jpg', 'title': f"마이크로소프트 {g('MSFT'):+.1f}%·어도비 {g('ADBE'):+.1f}%…소프트웨어주 하루 만에 다시 약세",
  'line': f"전날 반등을 이끈 마이크로소프트가 {MS:.2f}달러({won(MS)})로 {g('MSFT'):+.1f}% 밀렸습니다. 클리블랜드 리서치의 코파일럿 우려와 유럽의 애저 규제 점검이 이유로 거론됐습니다. 세일즈포스 {g('CRM'):+.1f}%, 포티넷 {g('FTNT'):+.1f}%도 약했습니다. 어도비는 장 마감 뒤 4분기 매출 68억 7천만 달러(약 9조 600억 원), 조정 주당순이익 6.38달러로 예상을 조금 넘었고, 내년 매출 전망은 279억~281억 달러입니다. 시간외 반응은 업데이트 예정입니다.",
  'src': [{'t': 'GuruFocus(MSFT)', 'u': MS_GF}, {'t': '모틀리풀(한낮 정리)', 'u': FOOL_MID}, {'t': 'AP(어도비 실적)', 'u': ADBE_AP}]},
 {'tag': '코인', 'img': f'img/{D}-gold_oil.jpg', 'title': f"비트코인 다시 5만 달러(약 6,590만 원)…스트래티지 {g('MSTR'):+.1f}%·코인베이스 {g('COIN'):+.1f}%",
  'line': f"비트코인이 약 일주일 만에 5만 달러(약 6,590만 원)를 다시 넘자 관련주가 뛰었습니다. 스트래티지 {g('MSTR'):+.1f}%, 코인베이스 {g('COIN'):+.1f}%, 로빈후드 {g('HOOD'):+.1f}%. 금은 {GOLD:,.0f}달러({won(GOLD)})로 {f('GC=F','chg'):+.1f}%, WTI는 {WTI:.2f}달러({won(WTI)})로 거의 그대로였습니다.",
  'src': [{'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}, {'t': 'Eurasia Business News', 'u': EBN}]},
 {'tag': '전기차', 'img': f'img/{D}-cyber.jpg', 'title': f"리비안 {g('RIVN'):+.1f}%…AI 데이에 우버용 로보택시 공개했지만 실망",
  'line': f"리비안은 자율주행·AI 행사에서 우버용 로보택시를 공개했지만 주가는 {cl('RIVN'):.2f}달러({won(cl('RIVN'))})로 {g('RIVN'):+.1f}% 내렸습니다. 우버로부터 2억 5천만 달러(약 3,300억 원)를 받는 조건이 풀렸다는 보도도 나왔습니다. 반면 팔란티어는 {g('PLTR'):+.1f}% 올랐습니다.",
  'src': [{'t': 'Unusual Whales(리비안)', 'u': RIVN_UW}, {'t': 'MoneyCheck(리비안)', 'u': RIVN_MC}]},
]
for n in issue['news']:
    n['body'] = n['line']

issue['movers'] = [mv('MU', '마이크론', '자사주 매입 제한 종료'), mv('STX', '씨게이트', '메모리주 동반 상승'), mv('WDC', '웨스턴디지털', '메모리주 동반 상승'),
                   mv('MSTR', '스트래티지', '비트코인 반등'), mv('RIVN', '리비안', 'AI 데이 실망'), mv('MSFT', '마이크로소프트', '코파일럿 우려·소프트웨어 약세')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/10(목) 22:30', 'type': '지표', 'name': '11월 소비자물가(CPI)', 'star': 5, 'why': '금리 인상 직후 첫 물가 숫자, 1월 추가 인상 확률을 바꿈.', 'src': ROW_WK},
 {'kst': '12/10(목) 아침', 'type': '실적', 'name': '브로드컴 콜 내용 반영(08:22)·어도비 시간외 반응', 'star': 4, 'why': 'AI 칩 주문과 내년 마진.', 'src': AVGO_PR},
 {'kst': '12/11(금) 아침', 'type': '실적', 'name': '코스트코(미국 12/10 장 마감 후)', 'star': 3, 'why': '미국 소비 체력.', 'src': ROW_WK},
 {'kst': '12/18(금) 아침', 'type': '실적', 'name': '마이크론 실적(미국 12/17)', 'star': 5, 'why': '메모리 값 전망과 자사주 매입 시점.', 'src': MU_TR},
 {'kst': '1/28(목) 새벽', 'type': '연준', 'name': '다음 FOMC(미국 1/27)', 'star': 4, 'why': '추가 인상 확률 약 3분의 2로 보도.', 'src': EBN},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': '0.25%p 인상', 'hl': True}, {'k': '급등', 't': '마이크론 +11%', 'hl': True}, {'k': '실적', 't': '브로드컴·어도비', 'when': '장 후'}]},
  {'d': '2026-12-10', 'ev': [{'k': '지표', 't': '11월 CPI', 'hl': True}, {'k': '실적', 't': '코스트코', 'when': '장 후'}]},
  {'d': '2026-12-17', 'ev': [{'k': '실적', 't': '마이크론', 'hl': True}]},
 ],
 'src': [{'t': 'Regards of Wall Street(이번 주)', 'u': ROW_WK}, {'t': 'TipRanks(마이크론 실적일)', 'u': MU_TR}, {'t': 'Eurasia Business News', 'u': EBN}]}
issue['earnings'] = [
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '브로드컴', 'ticker': 'AVGO', 'done': True},
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '어도비', 'ticker': 'ADBE', 'done': True},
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
KN = {'TSLA': '테슬라', 'CRWD': '크라우드스트라이크', 'GEV': 'GE버노바', 'DELL': '델', 'NVDA': '엔비디아', 'AMD': 'AMD', 'INTC': '인텔',
      'META': '메타', 'MSFT': '마이크로소프트', 'AAPL': '애플', 'GOOGL': '알파벳', 'ORCL': '오라클', 'AMZN': '아마존', 'AVGO': '브로드컴'}
KN.update(KN_ADD)
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 마이크론·반도체 강세, 소프트웨어·보안 약세",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:5]) + f"가 약했습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(장중 라이브)', 'u': YLIVE}]}
issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '반도체 반등', 'MU': '자사주 매입 제한 종료', 'SNDK': '마이크론 따라 메모리 반등', 'SNXX': '샌디스크 상승을 2배로',
       'SOXL': '반도체 지수 상승을 3배로', 'SOXX': '반도체 강세', 'AMD': '반도체 강세', 'QQQ': '연준 인상 뒤 보합', 'TQQQ': '나스닥100 움직임을 3배로',
       'STX': '메모리주 동반 상승', 'WDC': '메모리주 동반 상승', 'INTC': '반도체 강세', 'IBIT': '비트코인 반등', 'MSTR': '비트코인 반등',
       'COIN': '비트코인 반등', 'TSLA': '약세', 'CRWD': '보안주 약세', 'FTNT': '보안주 약세', 'META': '보합',
       'MSFT': '코파일럿 우려·소프트웨어 약세', 'AVGO': '실적 발표(시간외 약 +1~3%)', 'ORCL': '소폭 상승', 'ARM': '반도체 강세', 'TSM': '반도체 강세',
       'PANW': '보안주 약세', 'PLTR': '강세', 'NOW': '소프트웨어 약세', 'SNOW': '소프트웨어 약세'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 장 초반 약세에서 돌아서 마이크론 자사주 매입 소식에 메모리주와 함께 올랐습니다.",
          'MU': f"{g('MU'):+.1f}%. 칩스법에 따른 2년 자사주 매입 제한이 12/9로 끝났습니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 반도체 반등에 함께 올랐습니다.",
          'MSFT': f"{g('MSFT'):+.2f}%. 코파일럿 우려와 소프트웨어 약세가 겹쳤습니다."}
TN = {'SNDK': {'y': [('샌디스크가 오른 이유(모틀리풀)', SN_FOOL)], 't': []},
      'MU': {'y': [('자사주 매입 제한 종료(야후)', MU_Y)], 't': [('칩스법 조건(TipRanks)', MU_TR)]},
      'NVDA': {'y': [('장중 라이브(야후)', YLIVE)], 't': []},
      'MSFT': {'y': [('MSFT 하락 이유(GuruFocus)', MS_GF)], 't': []}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['ns']['ns']['auto_ai'](q)
    q['h'] = ns['ns']['ns']['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판(이번 호는 새 카드를 못 받아 이전 판)"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/9 종가) 기준입니다. 브로드컴은 08:22 실적 콜 내용을 반영했고, 어도비는 06:20 발표 자료 기준입니다. 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,318원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
