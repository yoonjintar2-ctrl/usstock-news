"""제14호(2026-12-05 토, 미국 12/4 금 정규장) — build_issue8.py 틀을 돌린 뒤 1면·뉴스·일정·차트·트리맵을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉)와 아래 출처의 확인값만. """
import json
src = open('data/build_issue8.py', encoding='utf-8').read()
src = src.replace('("D = \'2026-11-19\'", "D = \'2026-11-28\'")', '("D = \'2026-11-19\'", "D = \'2026-12-05\'")')
REP = [("\"FX = 1333.09\"", "\"FX = 1318.20\""),
       ("\"CLOSE = '2026-11-27 13:00 ET 종가(조기 폐장)'\"", "\"CLOSE = '2026-12-04 16:00 ET 종가'\""),
       ("\"LIVE = '2026-11-28 06:30 KST 시세'\"", "\"LIVE = '2026-12-05 06:30 KST 시세'\""),
       ("\"'no': 8, 'weekday': '토'\"", "\"'no': 14, 'weekday': '토'\""),
       ("\"'2026-11-27(금) 뉴욕장 · 블랙프라이데이 조기 폐장'\"", "\"'2026-12-04(금) 뉴욕장'\"")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("D = '2026-11-28'\n", "D = '2026-12-05'\n")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue8.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']
D = '2026-12-05'
assert issue['date'] == D, issue['date']


# ── 출처 (12/4 금) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-friday-december-4-dow-sp-500-nasdaq-openai-november-jobs-report-140951828.html'
AP_IDX = 'https://www.seattletimes.com/business/how-major-us-stock-indexes-fared-friday-12-4-2026/'
CNBC_OAI = 'https://www.cnbc.com/2026/12/04/openai-revenue-target-wsj.html'
SA_OAI = 'https://stockanalysis.com/news/openai-trails-q4-revenue-targets/'
Y_OAI20 = 'https://finance.yahoo.com/technology/ai/articles/openai-trails-revenue-target-nearly-132734335.html'
BBG_OAI = 'https://www.bloomberg.com/news/articles/2026-12-04/openai-is-falling-behind-internal-revenue-target-wsj-says'
Y_GLOBAL = 'https://finance.yahoo.com/technology/ai/articles/global-ai-chip-stocks-fall-104210466.html'
Y_NEO = 'https://finance.yahoo.com/markets/article/openai-revenue-worries-rattles-ai-trade-chips-and-neocloud-stocks-tumble-132809991.html'
W247_NV = 'https://247wallst.com/investing/2026/12/04/why-nvidia-stock-is-down-today-and-broadcom-oracle-and-amd-are-falling-with-it-after-a-report-that-openais-revenue-stalled-at-50-billion/'
FXL_AI = 'https://www.fxleaders.com/news/2026/12/04/nvidia-amd-broadcom-slide-as-openai-revenue-report-revives-payoff-fears/'
CNBC_IC = 'https://www.cnbc.com/investingclub/2026/12/04/ai-stocks-slide-on-openai-growth-jitters-plus-the-latest-on-salesforce-.html'
MLQ_ORCL = 'https://mlq.ai/news/oracle-falls-7-to-its-lowest-since-may-2023-after-openai-revenue-report/'
KAL_AVGO = 'https://kalkine.com/news/technology/broadcom-nasdaqavgo-stock-slides-7-in-ai-selloff-ahead-of-december-9-earnings'
W247_IREN = 'https://247wallst.com/investing/2026/12/04/iren-just-plunged-10-as-openais-revenue-report-hits-ai-cloud-stocks-heres-what-it-means-for-a-66-year-old-with-100000-in-iren/'
CB_AI = 'https://cryptobriefing.com/nvidia-amd-lead-nasdaq-ai-selloff/'
BMA = 'https://businessmodelanalyst.com/openai-revenue-target-miss-2027-starting-line/'
NAC = 'https://www.nacionale.com/en/articles/is-openai-in-trouble-revenue-stall-50-billion-run-rate-20-percent-below-target-wsj'
FINX_SN = 'https://api.finexus.net/api/news/earnings/133127/html'
WV_SKH = 'https://wisevoter.com/world/us/2026/12/04/sandisk-stock-swings-sk-hynix-cancels-new-york-plant'
SED_SKH = 'https://en.sedaily.com/world/2026/12/04/sk-hynix-scraps-45-billion-nand-plant-plan-in-new-york'
INV_SOL = 'https://investing.com/news/stock-market-news/sk-hynixs-solidigm-drops-45b-new-york-chip-factory-plan-5067349'
KD_SKH = 'https://en.koreadaily.com/sk-hynix-new-york-nand-plant-cancellation/'
TR_KIOX = 'https://www.tipranks.com/news/memory-stocks-micron-sandisk-and-sk-hynix-are-falling-in-pre-market-as-kioxia-eyes-u-s-listing-december-4'
INV_KIOX = 'https://www.investing.com/news/stock-market-news/kioxia-files-draft-registration-to-list-shares-in-us-5066338'
W247_MU = 'https://247wallst.com/investing/2026/12/04/goldman-sachs-says-microns-pullback-creates-a-tactical-entry-point-today-the-stock-is-down-6-as-openais-revenue-report-hits-memory-stocks/'
INVZ_MU = 'https://invezz.com/en-ae/news/2026/12/04/why-micron-stock-is-falling-even-as-memory-shortage-threatens-to-get-worse/'
W247_3 = 'https://247wallst.com/investing/2026/12/04/3-semiconductor-stocks-3-different-opportunities-micron-sandisk-and-intel/'
TR_MVS = 'https://www.tipranks.com/news/article/micron-vs-sandisk-one-ai-memory-stock-is-good-the-other-is-better-says-top-investor'
FXL_DALIO = 'https://www.fxleaders.com/news/2026/12/03/sandisk-outlook-sndk-stock-reclaims-100-as-ray-dalio-boosts-his-stake-despite-nand-oversupply-risks/'
CNBC_JOBS = 'https://www.cnbc.com/2026/12/04/jobs-report-november-2026-.html'
BLS_ES = 'https://www.bls.gov/news.release/archives/empsit_12042026.htm'
UW_JOBS = 'https://unusualwhales.com/news/november-jobs-report-payrolls-fall-below-forecast-2026-12-04'
BB_FED = 'https://en.bloomingbit.io/feed/news/125915'
TR_FTNT = 'https://www.tipranks.com/news/fortinet-stock-gains-as-scotiabank-raises-its-price-target-by-71-heres-why'
SA_FTNT = 'https://seekingalpha.com/news/4679670-fortinet-receives-upgrade-due-to-post-quantum-cryptography-development-scotiabank?feed_item_type=news'
FOOL_MID = 'https://www.fool.com/coverage/stock-market-today/2026/12/04/stock-market-midday-dec-4-nasdaq-plunges-nearly-2-as-nvidia-and-amd-lead-ai-sell-off/'
ROW = 'https://www.regardsofwallstreet.com/news/november-jobs-report-2026-december-4-date-forecast'
NYSE = 'https://www.nyse.com/markets/hours-calendars'

SOX = f('^SOX', 'chg')
SN = cl('SNDK'); SNH = f('SNDK', 'hi52')

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '지금 가장 중요한 뉴스 · 오픈AI · AI주',
 'title': f"'오픈AI 매출 목표 미달' 보도에 AI주 급락…엔비디아 {g('NVDA'):+.1f}%, 오라클 {g('ORCL'):+.1f}%",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"월스트리트저널이 오픈AI의 연 환산 매출이 약 500억 달러({jo(500)})에서 멈춰, 4분기 내부 목표보다 20% 가까이 낮다고 보도했습니다.", 'src': CNBC_OAI},
  {'t': '같은 보도는 앤트로픽이 앞서 나가고 있다는 내용도 전했습니다. 오픈AI에 큰돈을 걸어 온 칩·클라우드 회사들이 바로 흔들렸습니다.', 'src': Y_OAI20},
  {'t': f"엔비디아 {g('NVDA'):+.2f}%, AMD {g('AMD'):+.2f}%, 브로드컴 {g('AVGO'):+.2f}%, 오라클 {g('ORCL'):+.2f}%였습니다. 오라클은 2023년 5월 이후 가장 낮은 값까지 내려갔습니다.", 'src': MLQ_ORCL},
  {'t': f"필라델피아 반도체 지수는 {SOX:+.2f}%, 나스닥은 {f('^IXIC','chg'):+.2f}%, S&P 500은 {f('^GSPC','chg'):+.2f}%로 마감했습니다.", 'src': AP_IDX},
  {'t': f"위험 자산 회피가 겹치며 비트코인도 5만 달러({won(50000)}) 아래로 내려갔습니다.", 'src': YLIVE},
 ],
 'risks': [
  {'t': f"보도 내용은 '목표에 못 미쳤다'는 것이지 매출이 줄었다는 뜻은 아닙니다. 연 500억 달러({jo(500)}) 수준 자체는 여전히 큰 규모입니다.", 'src': SA_OAI},
  {'t': '골드만삭스는 같은 날 마이크론 하락을 단기적으로 들어갈 자리로 볼 수 있다고 했습니다. AI 수요 자체가 꺾였다는 증거는 아직 없다는 시각입니다.', 'src': W247_MU},
  {'t': f"엔비디아는 이미 RSI {f('NVDA','rsi'):.0f}로 많이 빠진 자리라, 다음 주 브로드컴 실적(12/9)에서 AI 주문 숫자가 나오면 분위기가 바뀔 수 있습니다.", 'src': KAL_AVGO},
 ],
 'why': 'AI 칩·데이터센터 투자는 결국 오픈AI 같은 회사가 돈을 벌어 갚아야 이어집니다. 가장 큰 고객의 매출이 목표에 못 미쳤다는 보도는 그 투자 속도가 느려질 수 있다는 걱정을 키웠습니다.',
 'watch': ['오픈AI가 매출·투자 계획을 직접 설명하는지', '12/9 브로드컴 실적의 AI 매출 숫자', f"엔비디아가 11월 저점 {f('NVDA','lo52'):.0f}달러({won(f('NVDA','lo52'))})를 지키는지"],
 'src': [{'t': 'CNBC(WSJ 보도 인용)', 'u': CNBC_OAI}, {'t': '야후 파이낸스(목표 20% 미달)', 'u': Y_OAI20}, {'t': '블룸버그', 'u': BBG_OAI}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': 'AP(지수 마감)', 'u': AP_IDX}],
 'react': [
  {'p': '시장', 't': '오픈AI 매출 둔화 보도가 세계 AI주 매도로 번졌다는 보도', 'u': BBG_OAI},
  {'p': '시장', 't': '미국 밖 AI 칩주도 함께 밀렸다는 전달', 'u': Y_GLOBAL},
  {'p': '분석', 't': '엔비디아와 함께 브로드컴·오라클·AMD가 왜 같이 빠졌는지 짚은 해설', 'u': W247_NV},
  {'p': '분석', 't': 'AI 투자가 언제 돈이 되느냐는 걱정이 되살아났다는 정리', 'u': FXL_AI},
  {'p': 'TV', 't': 'CNBC 투자클럽: 오픈AI 성장 불안에 AI주가 미끄러졌다는 진단', 'u': CNBC_IC},
  {'p': '시장', 't': '칩주에 이어 AI 클라우드(네오클라우드) 종목이 크게 빠졌다는 보도', 'u': Y_NEO},
  {'p': '분석', 't': 'AI 클라우드 아이렌이 10% 급락했다는 전달', 'u': W247_IREN},
  {'p': '분석', 't': 'AI 수익성 의심이 다시 고개를 들었다는 시각', 'u': CB_AI},
  {'p': '분석', 't': '진짜 타격은 2027년 계획에서 나타날 수 있다는 글', 'u': BMA},
  {'p': '분석', 't': '오픈AI가 정말 위기인지, 무엇을 뜻하는지 묻는 해설', 'u': NAC},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 샌디스크 · 메모리',
 'title': f"반도체 {SOX:+.1f}% 속 샌디스크 {g('SNDK'):+.1f}% 버텨…마이크론 {g('MU'):+.1f}%, 씨게이트 {g('STX'):+.1f}%",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"샌디스크는 {SN:.2f}달러({won(SN)})로 {g('SNDK'):+.2f}% 올랐습니다. 장중 {f('SNDK','high'):.2f}달러({won(f('SNDK','high'))})까지 갔고, 이번 주에만 {f('SNDK','w1'):+.1f}%입니다.", 'src': Y('SNDK')},
  {'t': f"다른 메모리·저장장치주는 빠졌습니다. 마이크론 {g('MU'):+.2f}%, 웨스턴디지털 {g('WDC'):+.2f}%, 씨게이트 {g('STX'):+.2f}%였습니다.", 'src': Y('MU')},
  {'t': f"SK하이닉스 자회사 솔리다임이 뉴욕주에 지으려던 450억 달러({jo(450)}) 규모 낸드 공장 계획을 접었다고 전해졌습니다. 낸드 공급이 덜 늘어난다는 뜻이라 샌디스크에는 좋은 소식으로 읽혔습니다.", 'src': SED_SKH},
  {'t': '일본 낸드 회사 키옥시아가 미국 상장 서류 초안을 냈다는 소식에 메모리주는 장 전부터 약했습니다.', 'src': TR_KIOX},
  {'t': '골드만삭스는 마이크론 조정이 단기적으로 들어갈 자리를 만든다고 봤습니다.', 'src': W247_MU},
 ],
 'risks': [
  {'t': f"샌디스크는 6월 고점({SNH:.0f}달러, {won(SNH)})보다 {abs(pct(SN, SNH)):.0f}% 낮고, 50일선({m('SNDK','ma50'):.0f}달러) 아래에 있습니다.", 'src': Y('SNDK')},
  {'t': '키옥시아가 미국에 상장하면 비슷한 낸드 종목을 고를 길이 하나 더 생깁니다.', 'src': INV_KIOX},
  {'t': '오픈AI 보도처럼 AI 투자 둔화 걱정이 커지면 메모리 수요 전망도 함께 흔들릴 수 있습니다.', 'src': W247_MU},
 ],
 'why': 'AI주가 크게 빠진 날 샌디스크가 오른 건, 낸드 공급이 덜 늘 거라는 소식이 AI 걱정보다 크게 작용했다는 뜻입니다. 6월 이후 크게 빠진 종목이 이번 주 20% 오르며 바닥을 다지는지 보는 자리입니다.',
 'watch': [f"샌디스크가 100달러({won(100)}) 위에서 버티는지", '키옥시아 상장 일정과 규모', '12/9 브로드컴 실적 뒤 반도체 분위기'],
 'src': [{'t': '서울경제(솔리다임 공장 철회)', 'u': SED_SKH}, {'t': 'Investing.com(솔리다임)', 'u': INV_SOL}, {'t': 'TipRanks(키옥시아)', 'u': TR_KIOX}, {'t': '24/7 Wall St.(골드만)', 'u': W247_MU}, {'t': '야후 파이낸스(시세)', 'u': Y('SNDK')}],
 'react': [
  {'p': '시장', 't': f'기술주 매도 속에서도 100달러({won(100)}) 위를 지켰다는 보도', 'u': FINX_SN},
  {'p': '시장', 't': '하이닉스 뉴욕 공장 취소 소식에 샌디스크가 출렁였다는 전달', 'u': WV_SKH},
  {'p': '시장', 't': '키옥시아 미국 상장 추진에 메모리주가 장 전 약했다는 속보', 'u': TR_KIOX},
  {'p': '전문가', 't': '골드만: 마이크론 조정은 단기 진입 기회라는 의견', 'u': W247_MU},
  {'p': '분석', 't': '공급 부족이 심해지는데 마이크론은 왜 빠지느냐는 해설', 'u': INVZ_MU},
  {'p': '분석', 't': '마이크론·샌디스크·인텔을 서로 다른 기회로 본 글', 'u': W247_3},
  {'p': '전문가', 't': '두 메모리주 중 하나가 더 낫다고 본 투자자 의견 전달', 'u': TR_MVS},
  {'p': '분석', 't': '레이 달리오가 지분을 늘렸다는 소식과 낸드 과잉 위험을 함께 짚은 글', 'u': FXL_DALIO},
  {'p': '시장', 't': f'하이닉스가 450억 달러({jo(450)}) 낸드 공장 계획을 철회했다는 국내 보도', 'u': SED_SKH},
  {'p': '분석', 't': '미중 긴장 속 공장 취소라는 배경을 짚은 기사', 'u': KD_SKH},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"오픈AI 보도에 반도체 지수가 {SOX:+.2f}%로 가장 크게 빠졌습니다. 헬스케어·필수소비재 일부는 올랐습니다.",
 'src': AP_IDX,
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 (1면 두 건 제외) ────────────────────────
GOLD = f('GC=F', 'close'); WTI = f('CL=F', 'close')
issue['news'] = [
 {'tag': '고용', 'img': f'img/{D}-fed.jpg', 'title': '11월 일자리 6천 개 감소…실업률 4.0%',
  'line': f"11월 비농업 일자리는 6천 개 줄어 예상(8만 개 증가)에 크게 못 미쳤습니다. 실업률은 4.0%였습니다. 그래도 다음 주 연준 금리 인상 기대는 크게 흔들리지 않았고, 10년 금리는 {f('^TNX','close'):.2f}%로 조금 내렸습니다.",
  'src': [{'t': 'CNBC', 'u': CNBC_JOBS}, {'t': 'BLS 고용 보고서', 'u': BLS_ES}, {'t': 'Unusual Whales(예상치)', 'u': UW_JOBS}, {'t': '블루밍비트(금리 기대)', 'u': BB_FED}]},
 {'tag': '보안', 'img': f'img/{D}-cyber.jpg', 'title': f"포티넷 {g('FTNT'):+.1f}%…양자 내성 암호 수혜 기대에 상향",
  'line': f"스코샤뱅크가 포티넷 투자의견을 한 단계 올렸습니다. 전날 미 정부의 암호 교체 권고로 보안 장비 교체 수요가 생긴다는 이유입니다. 포티넷은 {cl('FTNT'):.2f}달러({won(cl('FTNT'))})로 상위 100 종목 중 가장 많이 올랐습니다.",
  'src': [{'t': 'TipRanks', 'u': TR_FTNT}, {'t': 'Seeking Alpha', 'u': SA_FTNT}]},
 {'tag': '코인', 'img': f'img/{D}-ledger.jpg', 'title': f"비트코인 5만 달러({won(50000)}) 아래로…스트래티지 {g('MSTR'):+.1f}%",
  'line': f"이틀 연속 비트코인이 밀리며 5만 달러({won(50000)}) 아래로 내려갔습니다. 스트래티지 {g('MSTR'):+.2f}%, 코인베이스 {g('COIN'):+.2f}%, 비트코인 ETF(IBIT) {g('IBIT'):+.2f}%였습니다.",
  'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(MSTR)', 'u': Y('MSTR')}]},
 {'tag': '원자재', 'img': f'img/{D}-gold_oil.jpg', 'title': f"금 {f('GC=F','chg'):+.1f}%, 유가 {f('CL=F','chg'):+.1f}%",
  'line': f"금은 {GOLD:,.0f}달러({won(GOLD)})로 이틀째 올랐고, WTI는 {WTI:.2f}달러({won(WTI)})로 내렸습니다. 달러 인덱스는 {f('DX-Y.NYB','close'):.2f}입니다.",
  'src': [{'t': '야후 파이낸스(금)', 'u': Y('GC%3DF')}, {'t': '야후 파이낸스(WTI)', 'u': Y('CL%3DF')}]},
]
for n in issue['news']:
    n['body'] = n['line']

def mv(t, nm, why):
    return {'ticker': t, 'name': nm, 'close': N(cl(t), Y(t), CLOSE), 'chg_pct': N(g(t), Y(t), CLOSE), 'won': won(cl(t)), 'why': why}
issue['movers'] = [mv('ORCL', '오라클', '오픈AI 매출 목표 미달 보도'), mv('AMD', 'AMD', 'AI주 동반 급락'), mv('NVDA', '엔비디아', 'AI주 동반 급락'),
                   mv('ARM', 'ARM', 'AI 칩주 약세'), mv('FTNT', '포티넷', '스코샤뱅크 상향'), mv('SNDK', '샌디스크', '낸드 공장 철회 소식')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/10(목) 아침', 'type': '실적', 'name': '브로드컴 실적(미국 12/9 장 마감 후)', 'star': 5, 'why': 'AI 칩 주문이 오픈AI 걱정을 덜어 줄지 보는 자리입니다.', 'src': KAL_AVGO},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': '12월 FOMC 결정 · 점도표', 'star': 5, 'why': '약한 고용에도 시장은 금리 인상 가능성을 크게 봅니다.', 'src': BB_FED},
]
issue['schedule_note'] = '오늘(토)은 미국 장이 열리지 않습니다. 시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-03', 'ev': [{'k': '급락', 't': '비트코인 2년 최저'}, {'k': '급등', 't': '샌디스크 +12%'}]},
  {'d': '2026-12-04', 'ev': [{'k': '급락', 't': 'AI주 · 오픈AI 보도', 'hl': True}, {'k': '지표', 't': '고용 -6천'}]},
  {'d': '2026-12-09', 'ev': [{'k': '실적', 't': '브로드컴', 'when': '장 후', 'hl': True}, {'k': '연준', 't': 'FOMC 결정', 'hl': True}]},
 ],
 'src': [{'t': 'NYSE 휴장일', 'u': NYSE}, {'t': '브로드컴 실적일', 'u': KAL_AVGO}, {'t': '금리 기대', 'u': BB_FED}]}
issue['earnings'] = [
 {'date': '12/9(수)', 'time': '장 마감 후', 'company': '브로드컴', 'ticker': 'AVGO', 'done': False},
]

# ── 차트 분석 ────────────────────────────────────────
def ch3(s, nm, unit=''):
    W = (lambda v: f'({won(v)})') if unit else (lambda v: '')
    return [
     ('어제', f"{nm}는 {m(s,'open'):,.2f}{unit}{W(m(s,'open'))}에서 시작해 {f(s,'close'):,.2f}{unit}{W(f(s,'close'))}({f(s,'chg'):+.2f}%)로 끝났습니다."),
     ('최근 대비', f"1주 {f(s,'w1'):+.1f}%, 1달 {f(s,'m1'):+.1f}%, 52주 고점 대비 {pct(f(s,'close'), f(s,'hi52')):.1f}%입니다."),
     ('앞으로', f"20일선 {m(s,'ma20'):,.2f}{unit}{W(m(s,'ma20'))}{'은' if not unit else '는'} {pct(m(s,'ma20'), f(s,'close')):+.1f}% 위치, 200일선 {m(s,'ma200'):,.2f}{unit}{W(m(s,'ma200'))}{'은' if not unit else '는'} {pct(m(s,'ma200'), f(s,'close')):+.1f}% 위치입니다. RSI는 {f(s,'rsi'):.0f}입니다.")]
CH = {'^IXIC': (f"{f('^IXIC','chg'):+.2f}%, 20일선 {pct(f('^IXIC','close'), m('^IXIC','ma20')):+.1f}%", ch3('^IXIC', '나스닥')),
      '^GSPC': (f"{f('^GSPC','chg'):+.2f}%, 200일선 대비 {pct(f('^GSPC','close'), m('^GSPC','ma200')):+.1f}%", ch3('^GSPC', 'S&P 500')),
      'SOXX': (f"{f('SOXX','chg'):+.2f}%, 하루 만에 급락", ch3('SOXX', '반도체 ETF', '달러'))}
for c in issue['charts']:
    if c['sym'] in CH: c['headline'], c['an'] = CH[c['sym']]
issue['chart_summary'] = (f"나스닥은 20일선({m('^IXIC','ma20'):,.0f}) 대비 **{pct(f('^IXIC','close'), m('^IXIC','ma20')):+.1f}%**입니다. "
                          f"S&P 500은 200일선({m('^GSPC','ma200'):,.0f}) 대비 **{pct(f('^GSPC','close'), m('^GSPC','ma200')):+.1f}%**, 반도체 ETF는 **고점 대비 {pct(f('SOXX','close'), f('SOXX','hi52')):.1f}%**입니다.")

# ── 트리맵 ──────────────────────────────────────────
tmi = issue['treemap']['items']; ups = sum(1 for i in tmi if i['ch'] > 0)
secw = {}
for i in tmi:
    a = secw.setdefault(i['s'], [0, 0]); a[0] += i['w']; a[1] += i['w'] * i['ch']
sw = {k: round(b / a, 1) for k, (a, b) in secw.items()}
srt = sorted(tmi, key=lambda i: i['ch'])
KN = {'ORCL': '오라클', 'AMD': 'AMD', 'AVGO': '브로드컴', 'NVDA': '엔비디아', 'INTC': '인텔', 'LRCX': '램리서치', 'GEV': 'GE버노바', 'STX': '씨게이트',
      'FTNT': '포티넷', 'MO': '알트리아', 'ACN': '액센츄어', 'BMY': 'BMS', 'VRTX': '버텍스', 'LLY': '일라이릴리', 'AMAT': '어플라이드', 'MU': '마이크론'}
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 반도체 급락, 헬스케어는 강세",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:5]) + f"가 크게 빠졌습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}]}

issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '오픈AI 매출 보도에 급락', 'MU': '메모리주 동반 약세', 'SNDK': '낸드 공장 철회 소식에 버팀', 'SNXX': '샌디스크 상승을 2배로',
       'SOXL': '반도체 지수 급락을 3배로', 'SOXX': '반도체 급락', 'AMD': '오픈AI 매출 보도에 급락', 'QQQ': '나스닥100 하락', 'TQQQ': '나스닥100 하락을 3배로',
       'STX': '저장장치 약세', 'WDC': '저장장치 약세', 'INTC': '반도체 급락', 'IBIT': '비트코인 약 6,600만 원 아래', 'MSTR': '비트코인 약세', 'COIN': '비트코인 약세',
       'HOOD': '코인 관련주 약세', 'FTNT': '스코샤뱅크 상향', 'ORCL': '오픈AI 매출 보도', 'AVGO': '오픈AI 매출 보도', 'IONQ': '양자주 되돌림', 'ARM': 'AI 칩주 약세'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 반도체 지수가 {SOX:+.1f}% 빠진 날 홀로 올랐습니다. SK하이닉스 자회사가 뉴욕 낸드 공장 계획을 접었다는 소식이 나왔습니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 오픈AI 매출이 내부 목표보다 20% 가까이 낮다는 월스트리트저널 보도에 AI주가 함께 빠졌습니다.",
          'IBIT': f"{g('IBIT'):+.1f}%. 비트코인이 5만 달러 아래로 내려갔습니다."}
TN = {'SNDK': {'y': [('하이닉스 뉴욕 공장 취소(서울경제)', SED_SKH)], 't': []},
      'NVDA': {'y': [('오픈AI 매출 목표 미달(CNBC)', CNBC_OAI)], 't': []},
      'IBIT': {'y': [('비트코인 약 6,600만 원 아래(야후)', YLIVE)], 't': []}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['auto_ai'](q)
    q['h'] = ns['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"2026-12-03 장 종료 가격 · 카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판(이번 호는 새 카드를 못 받아 전날 판)"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/4 종가) 기준입니다. 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,317원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
