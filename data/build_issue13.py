"""제13호(2026-12-04 금, 미국 12/3 목 정규장) — build_issue8.py 틀을 돌린 뒤 1면·뉴스·일정·차트·트리맵을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉)와 아래 출처의 확인값만. """
import json
src = open('data/build_issue8.py', encoding='utf-8').read()
src = src.replace('("D = \'2026-11-19\'", "D = \'2026-11-28\'")', '("D = \'2026-11-19\'", "D = \'2026-12-04\'")')
REP = [("\"FX = 1333.09\"", "\"FX = 1318.20\""),
       ("\"CLOSE = '2026-11-27 13:00 ET 종가(조기 폐장)'\"", "\"CLOSE = '2026-12-03 16:00 ET 종가'\""),
       ("\"LIVE = '2026-11-28 06:30 KST 시세'\"", "\"LIVE = '2026-12-04 06:25 KST 시세'\""),
       ("\"'no': 8, 'weekday': '토'\"", "\"'no': 13, 'weekday': '금'\""),
       ("\"'2026-11-27(금) 뉴욕장 · 블랙프라이데이 조기 폐장'\"", "\"'2026-12-03(목) 뉴욕장'\"")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("D = '2026-11-28'\n", "D = '2026-12-04'\n")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue8.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']
D = '2026-12-04'
assert issue['date'] == D, issue['date']


# ── 출처 (12/3 목) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-thursday-december-3-dow-sp-500-nasdaq-crypto-encryption-nvidia-ceo-jensen-huang-173424234.html'
YLIVE_PREV = 'https://finance.yahoo.com/markets/live/stock-market-today-dow-sp-500-rise-nasdaq-falls-as-nvidia-shares-sink-185835779.html'
YQ = 'https://finance.yahoo.com/technology/ai/articles/quantum-security-stocks-rally-crypto-120347180.html'
EURO = 'https://www.euronews.com/2026/12/03/bitcoin-plunges-to-two-year-low-after-nsa-warns-ai-discoveries-threaten-cryptography'
CDK = 'https://www.coindesk.com/business/2026/12/03/bitcoin-slid-on-a-cryptography-warning-that-never-said-which-systems-were-at-risk'
BBG = 'https://www.bloomberg.com/news/articles/2026-12-03/cyber-stocks-soar-as-encryption-fears-sink-crypto-bank-shares'
CNBC_CY = 'https://www.cnbc.com/investingclub/2026/12/03/cyber-stocks-soar-on-new-ai-fears-how-we-view-crowdstrike-palo-alto.html'
CB = 'https://cryptobriefing.com/crypto-market-loses-190b-encryption-warning/'
FORBES = 'https://www.forbes.com/sites/siladityaray/2026/12/03/bitcoin-plummets-more-than-10-as-tech-giants-and-nsa-issue-encryption-warnings/'
INVZ = 'https://invezz.com/news/2026/12/03/why-are-cloudflare-crowdstrike-and-other-cybersecurity-stocks-rallying/'
CITY = 'https://www.cityam.com/bitcoin-tumbles-to-two-year-low-after-encryption-bombshell/'
GAGA = 'https://gagadget.com/en/736967-bitcoin-falls-to-two-year-low-after-nsa-urges-post-quantum-security-shift/'
BZ_SN = 'https://www.tradingview.com/news/benzinga:c01c3022e094b:0-sandisk-stock-surges-over-12-as-ai-storage-demand-tight-chip-supply-spark-rebound/'
TR_CEO = 'https://www.tipranks.com/news/sandisk-stock-sndk-rises-as-ceo-dismisses-concerns-over-falling-nand-spot-prices'
TR_FC = 'https://www.tipranks.com/news/sandisk-stock-sndk-surges-over-12-as-freedom-capital-strategist-eyes-a-25-bounce-on-oversold-chart-signals'
TR_NV = 'https://www.tipranks.com/news/why-nvidia-stock-is-falling-today-while-micron-and-sandisk-climb-and-what-wall-street-sees-next'
Y_SN9 = 'https://finance.yahoo.com/markets/stocks/articles/sandisk-soars-9-goldman-sachs-151817558.html'
Y_SN100 = 'https://finance.yahoo.com/markets/stocks/articles/sandisk-rallies-9-100-sight-155856917.html'
PAR_SN = 'https://parameter.io/sandisk-sndk-stock-climbs-11-on-micron-upgrade-and-94b-in-contracts/'
W247_CR = 'https://247wallst.com/investing/2026/12/03/jim-cramer-picks-micron-over-sk-hynix-as-both-rise-5-sandisk-surges-11/'
CAPD = 'https://capitaldigest.com/sandisk-jumps-9-after-goldman-sachs-ranks-it-ahead-of-upgraded-micron/'
FX_MU = 'https://api.finexus.net/api/news/earnings/132528/html'
Y_NVH = 'https://finance.yahoo.com/markets/article/nvidia-stock-falls-ahead-of-jensen-huangs-testimony-before-congress-143542251.html'
TV_NQ = 'https://tradingview.com/news/reuters.com,2026:newsml_L4N47E1FC:0-chips-lift-nasdaq-in-choppy-trade-nvidia-ceo-huang-s-testimony-in-focus'
KT = 'https://www.koreatimes.co.kr/world/20261204/bitcoin-falls-sharply-while-us-stocks-swing-in-the-wake-of-nvidias-moves'
BLS = 'https://www.bls.gov/schedule/2026/12_sched_list.htm'
NYSE = 'https://www.nyse.com/markets/hours-calendars'
ROW = 'https://www.regardsofwallstreet.com/news/november-jobs-report-2026-december-4-date-forecast'

SOX = f('^SOX', 'chg')
SN = cl('SNDK'); SNH = f('SNDK', 'hi52')

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '지금 가장 중요한 뉴스 · 암호 경고 · 비트코인',
 'title': f"'AI가 암호 약점 찾았다' 경고에 비트코인 2년 만의 최저…스트래티지 {g('MSTR'):+.1f}%, 보안주 급등",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': '미 국가안보국(NSA)과 사이버보안청(CISA)이 정부·기업에 암호 체계를 서둘러 바꾸라고 권고했습니다. AI 회사들이 지금 쓰는 일부 암호에 영향을 주는 발견을 알려 왔다는 이유였습니다.', 'src': YQ},
  {'t': '앤트로픽·애플·아마존·구글·마이크로소프트·오픈AI·오라클 등이 이 권고를 지지했습니다. 다만 어떤 암호가 문제인지는 밝히지 않았습니다.', 'src': YQ},
  {'t': f"비트코인은 하루 약 12% 빠져 약 5만 1,600달러({won(51600)})까지 내려갔습니다. 2년여 만에 가장 낮은 값입니다. 이더리움도 약 7% 내렸습니다.", 'src': EURO},
  {'t': f"코인 관련주가 급락했습니다. 스트래티지 {g('MSTR'):+.1f}%, 코인베이스 {g('COIN'):+.1f}%, 비트코인 ETF(IBIT) {g('IBIT'):+.1f}%였습니다.", 'src': Y('MSTR')},
  {'t': f"반대로 보안·양자컴퓨터주는 급등했습니다. 팔로알토 {g('PANW'):+.1f}%, 크라우드스트라이크 {g('CRWD'):+.1f}%, 포티넷 {g('FTNT'):+.1f}%, 아이온큐 {g('IONQ'):+.1f}%, IBM {g('IBM'):+.1f}%였습니다.", 'src': Y('PANW')},
 ],
 'risks': [
  {'t': '정부 공동 성명은 이번 발견이 당장 넓게 퍼진 위협은 아니라고 했습니다.', 'src': EURO},
  {'t': '코인셰어즈 등은 비트코인을 깨는 공격이 증명된 적은 없다며, 장기 과제를 당장의 위협처럼 팔았다고 봤습니다. 하락의 상당 부분은 10억 달러(약 1조 3천억 원)가 넘는 레버리지 청산 때문이라는 분석도 있습니다.', 'src': CDK},
 ],
 'why': '코인은 암호 기술 위에 서 있어, 암호가 흔들린다는 말 한마디에 가격이 크게 반응했습니다. 돈은 보안·양자 관련주로 옮겨 갔습니다. 정부나 AI 회사가 구체적인 내용을 내놓는지에 따라 하락이 이어질지, 과민 반응으로 끝날지가 갈립니다.',
 'watch': ['어떤 암호가 문제인지 추가 공개가 나오는지', f"비트코인이 5만 달러({won(50000)})를 지키는지", '보안주 급등이 이어지는지'],
 'src': [{'t': '야후 파이낸스(보안·양자주)', 'u': YQ}, {'t': 'Euronews', 'u': EURO}, {'t': 'CoinDesk', 'u': CDK}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '블룸버그', 'u': BBG}],
 'react': [
  {'p': '시장', 't': '암호 우려가 코인·은행주를 누르고 보안주를 끌어올렸다는 보도', 'u': BBG},
  {'p': '시장', 't': '비트코인이 2년 만의 최저로 굴러떨어졌다는 속보', 'u': CITY},
  {'p': '시장', 't': f'경고 뒤 코인 시장 전체에서 약 1,900억 달러({jo(1900)})가 줄었다는 집계', 'u': CB},
  {'p': '분석', 't': '빅테크와 NSA가 함께 경고하자 비트코인이 10% 넘게 빠졌다는 정리', 'u': FORBES},
  {'p': '전문가', 't': '비트코인을 깨는 공격은 증명된 적 없다, 과민 반응이라는 반대 시각', 'u': CDK},
  {'p': '분석', 't': '4시간 만에 10억 달러(약 1조 3천억 원) 넘는 레버리지 매수가 강제 청산됐다는 설명', 'u': EURO},
  {'p': '회사', 't': '클라우드플레어 CEO: 브리핑을 받았고 큰일이지만 자세히는 못 말한다는 입장', 'u': YQ},
  {'p': 'TV', 't': '보안주 급등을 어떻게 볼지 정리한 CNBC 투자클럽 견해', 'u': CNBC_CY},
  {'p': '분석', 't': '클라우드플레어·크라우드스트라이크가 왜 오르는지 짚은 해설', 'u': INVZ},
  {'p': '분석', 't': 'NSA가 양자 내성 암호로 서둘러 옮기라고 한 내용 정리', 'u': GAGA},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 샌디스크 · 메모리',
 'title': f"샌디스크 {g('SNDK'):+.1f}%·마이크론 {g('MU'):+.1f}%…골드만 상향에 메모리주 반등",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"샌디스크는 {SN}달러({won(SN)})로 {g('SNDK'):+.2f}% 올랐습니다. 마이크론 {g('MU'):+.2f}%, 웨스턴디지털 {g('WDC'):+.1f}%, 씨게이트 {g('STX'):+.1f}%였습니다.", 'src': Y('SNDK')},
  {'t': f"골드만삭스가 마이크론 의견을 '매수'로 올렸습니다. 메모리 공급이 2027년까지 빠듯하다는 이유입니다. 다만 1년 뒤 주가 전망치는 낮췄습니다.", 'src': BZ_SN},
  {'t': f"골드만은 샌디스크도 '매수'를 유지하며 메모리·저장장치에서 특히 매력적인 기회라고 했습니다. 이쪽도 1년 뒤 주가 전망치는 낮췄습니다.", 'src': BZ_SN},
  {'t': f"샌디스크는 고객 8곳과 2028 회계연도 낸드 물량의 약 3분의 2를 계약했고, 최소 매출 약속이 939억 달러({jo(939)})라고 전해졌습니다.", 'src': BZ_SN},
  {'t': '샌디스크 CEO는 전날 UBS 행사에서 낸드 현물 가격에 너무 신경 쓸 필요 없다며, 데이터센터 비중이 약 50%에서 1~2년 안에 60%까지 갈 수 있다고 했습니다.', 'src': TR_CEO},
 ],
 'risks': [
  {'t': f"그래도 샌디스크는 6월 고점({SNH:.0f}달러, {won(SNH)})보다 {abs(pct(SN, SNH)):.0f}% 낮습니다. 50일선·200일선도 한참 위에 있습니다.", 'src': Y('SNDK')},
  {'t': '트렌드포스는 낸드 계약 가격이 2027년 4분기까지 지금보다 20~25% 내릴 수 있다고 봤습니다.', 'src': TR_CEO},
  {'t': '골드만도 두 종목의 1년 뒤 주가 전망치는 낮췄습니다. 싼 이익 배수가 느린 장기 성장을 가릴 수 있다는 지적도 나왔습니다.', 'src': BZ_SN},
 ],
 'why': '메모리주는 AI 투자 분위기에 가장 크게 흔들리는 종목입니다. 대형 증권사가 공급 부족이 이어진다고 다시 확인해 준 날이라, 6월 이후 70% 가까이 빠진 하락이 바닥을 다지는지 볼 계기가 됐습니다.',
 'watch': [f"샌디스크가 100달러({won(100)}) 위에서 버티는지", '낸드 가격 흐름(현물·계약)', '다음 주 연준 결정 뒤 기술주 분위기'],
 'src': [{'t': 'Benzinga(트레이딩뷰)', 'u': BZ_SN}, {'t': 'TipRanks(CEO 발언)', 'u': TR_CEO}, {'t': '24/7 Wall St.', 'u': W247_CR}, {'t': '야후 파이낸스', 'u': Y_SN9}, {'t': '야후 파이낸스(시세)', 'u': Y('SNDK')}],
 'react': [
  {'p': '시장', 't': 'AI 저장 수요·공급 부족에 12% 넘게 뛰었다는 속보', 'u': BZ_SN},
  {'p': '전문가', 't': '골드만이 막 올린 마이크론보다 샌디스크를 앞에 뒀다는 전달', 'u': Y_SN9},
  {'p': '회사', 't': 'CEO가 낸드 현물가 하락 걱정을 일축했다는 소식', 'u': TR_CEO},
  {'p': '전문가', 't': '과매도 신호로 25% 반등 여지를 본 전략가 의견', 'u': TR_FC},
  {'p': '분석', 't': f'마이크론 상향과 940억 달러({jo(940)}) 계약이 상승을 이끌었다는 정리', 'u': PAR_SN},
  {'p': 'TV', 't': '크레이머가 SK하이닉스보다 마이크론을 고른 날 둘 다 5% 안팎 올랐다는 보도', 'u': W247_CR},
  {'p': '분석', 't': f'100달러({won(100)})를 앞두고 지금 기술주 중 가장 싼 종목인지 묻는 글', 'u': Y_SN100},
  {'p': '분석', 't': '엔비디아는 빠지는데 마이크론·샌디스크는 오른 이유를 짚은 해설', 'u': TR_NV},
  {'p': '시장', 't': '골드만 순위 발표에 장 초반 9% 뛰었다는 전달', 'u': CAPD},
  {'p': '분석', 't': '빠듯한 메모리 전망에 AI 칩 관심이 다시 커졌다는 요약', 'u': FX_MU},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"지수는 거의 제자리였지만 속은 크게 갈렸습니다. 반도체 지수가 {SOX:+.2f}%로 강했고, 코인 관련주와 소프트웨어주가 약했습니다.",
 'src': YLIVE,
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 (1면 두 건 제외) ────────────────────────
GOLD = f('GC=F', 'close'); WTI = f('CL=F', 'close')
issue['news'] = [
 {'tag': '의회', 'img': f'img/{D}-nvda.jpg', 'title': f"황 CEO 상원 청문회 '칩 밀반출' 처음 인정…엔비디아 {g('NVDA'):+.2f}%",
  'line': f"황 CEO는 엔비디아 칩이 든 컴퓨터가 밀반출되고 있다고 처음 인정했고, 더 조심했어야 했다고 말했습니다. 알고 판 적은 없다고 했습니다. 주가는 장중 약 3% 빠졌다가 낙폭을 줄였고, AMD {g('AMD'):+.1f}%, 인텔 {g('INTC'):+.1f}% 등 다른 반도체주는 올랐습니다.",
  'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(엔비디아)', 'u': Y_NVH}, {'t': '로이터(트레이딩뷰)', 'u': TV_NQ}]},
 {'tag': '소프트웨어', 'img': f'img/{D}-ledger.jpg', 'title': f"세일즈포스 {g('CRM'):+.1f}%…실적 다음 날도 약세",
  'line': f"4분기 전망이 시장 예상에 못 미친 세일즈포스가 정규장에서 {g('CRM'):+.2f}% 내렸습니다. 스노우플레이크 {g('SNOW'):+.1f}%, 앱러빈 {g('APP'):+.1f}%, 서비스나우 {g('NOW'):+.1f}% 등 소프트웨어주도 약했습니다.",
  'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(시세)', 'u': Y('CRM')}]},
 {'tag': '원자재', 'img': f'img/{D}-gold_oil.jpg', 'title': f"금 {f('GC=F','chg'):+.1f}%, 유가 {f('CL=F','chg'):+.1f}%",
  'line': f"금은 {GOLD:,.0f}달러({won(GOLD)})로 올랐고, WTI는 {WTI:.2f}달러({won(WTI)})로 내렸습니다. 이란이 호르무즈 해협에서 다시 공격에 나섰다는 소식에도 유가는 밀렸습니다.",
  'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(금)', 'u': Y('GC%3DF')}]},
 {'tag': '고용', 'img': f'img/{D}-fed.jpg', 'title': '오늘 밤 11월 고용보고서…다음 주 연준 결정 앞둬',
  'line': f"미국 11월 고용보고서가 한국 시간 오늘 밤 10시 30분에 나옵니다. 11월 기업 감원 발표는 7만 5천 건을 넘어 1년 전보다 6% 많았습니다. 10년 금리는 {f('^TNX','close'):.2f}%입니다.",
  'src': [{'t': 'BLS 12월 일정', 'u': BLS}, {'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}]},
]
for n in issue['news']:
    n['body'] = n['line']

def mv(t, nm, why):
    return {'ticker': t, 'name': nm, 'close': N(cl(t), Y(t), CLOSE), 'chg_pct': N(g(t), Y(t), CLOSE), 'won': won(cl(t)), 'why': why}
issue['movers'] = [mv('IONQ', '아이온큐', '양자·보안주 급등'), mv('PANW', '팔로알토', '암호 경고에 보안주 급등'), mv('SNDK', '샌디스크', '골드만 메모리 전망'),
                   mv('MSTR', '스트래티지', '비트코인 급락'), mv('COIN', '코인베이스', '비트코인 급락'), mv('CRM', '세일즈포스', '약한 4분기 전망')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/4(금) 22:30', 'type': '지표', 'name': '11월 고용보고서', 'star': 5, 'why': '예상: 일자리 약 9만 3천 개(야후 파이낸스 인용). 연준 결정 전 마지막 큰 고용 숫자입니다.', 'src': YLIVE_PREV},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': '12월 FOMC 결정 · 점도표', 'star': 5, 'why': '시장은 0.25%p 인상 가능성을 크게 봅니다(CME FedWatch).', 'src': ROW},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-02', 'ev': [{'k': '급락', 't': '엔비디아 소환장'}, {'k': '실적', 't': '세일즈포스', 'when': '장 후'}]},
  {'d': '2026-12-03', 'ev': [{'k': '급락', 't': '비트코인 2년 최저', 'hl': True}, {'k': '의회', 't': '황 상원 청문회'}]},
  {'d': '2026-12-04', 'ev': [{'k': '지표', 't': '11월 고용보고서', 'hl': True}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}]},
 ],
 'src': [{'t': 'NYSE 휴장일', 'u': NYSE}, {'t': 'BLS 12월 일정', 'u': BLS}, {'t': '야후 파이낸스(일정)', 'u': YLIVE}]}
issue['earnings'] = [
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '세일즈포스', 'ticker': 'CRM', 'done': True},
 {'date': '12/3(목)', 'time': '장 전', 'company': '크로거', 'ticker': 'KR', 'done': True},
 {'date': '12/3(목)', 'time': '장 전', 'company': '달러제너럴', 'ticker': 'DG', 'done': True},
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
      'SOXX': (f"{f('SOXX','chg'):+.2f}%, 하루 만에 다시 반등", ch3('SOXX', '반도체 ETF', '달러'))}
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
KN = {'PANW': '팔로알토', 'CRWD': '크라우드스트라이크', 'FTNT': '포티넷', 'IBM': 'IBM', 'CSCO': '시스코', 'AMD': 'AMD', 'ACN': '액센츄어', 'LRCX': '램리서치',
      'MU': '마이크론', 'DELL': '델', 'CRM': '세일즈포스', 'APP': '앱러빈', 'META': '메타', 'BAC': '뱅크오브아메리카', 'MSFT': '마이크로소프트', 'NVDA': '엔비디아', 'NOW': '서비스나우'}
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 보안·반도체는 급등, 소프트웨어는 약세",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:3]) + f"가 약했습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}]}

issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '황 CEO 상원 청문회', 'MU': '골드만 매수 상향', 'SNDK': '골드만 매수 유지·메모리 반등', 'SNXX': '샌디스크 상승을 2배로',
       'SOXL': '반도체 지수 상승을 3배로', 'SOXX': '반도체 반등', 'AMD': '반도체 반등', 'QQQ': '나스닥100 소폭 상승', 'TQQQ': '나스닥100 상승을 3배로',
       'STX': '저장장치 소폭 상승', 'WDC': '저장장치 상승', 'INTC': '반도체 반등', 'IBIT': '비트코인 급락', 'MSTR': '비트코인 급락', 'COIN': '비트코인 급락',
       'HOOD': '코인 관련주 약세', 'CRWD': '암호 경고에 보안주 급등', 'PANW': '암호 경고에 보안주 급등', 'IONQ': '양자주 급등', 'CRM': '약한 4분기 전망'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 골드만삭스가 마이크론을 매수로 올리고 샌디스크 매수를 유지하며 메모리 공급 부족이 2027년까지 간다고 본 날입니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 황 CEO가 상원 청문회에서 칩 밀반출을 처음 인정했습니다. 장중 약 3% 빠졌다가 낙폭을 줄였습니다.",
          'IBIT': f"{g('IBIT'):+.1f}%. NSA의 암호 경고 뒤 비트코인이 2년여 만의 최저로 내려갔습니다."}
TN = {'SNDK': {'y': [('골드만 상향·메모리 반등(벤징가)', BZ_SN)], 't': []},
      'NVDA': {'y': [('황 CEO 상원 청문회(야후)', YLIVE)], 't': []},
      'IBIT': {'y': [('암호 경고에 비트코인 급락(유로뉴스)', EURO)], 't': []}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['auto_ai'](q)
    q['h'] = ns['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"2026-12-03 장 종료 가격 · 카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/3 종가) 기준이며, 비트코인 값은 보도 시점 값입니다. 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,318원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
