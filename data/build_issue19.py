"""제19호(2026-12-11 금, 미국 12/10 목 정규장) — build_issue18.py 틀을 돌린 뒤 1면·뉴스·일정·차트 문구·트리맵·내 종목을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉 12/10 종가)와 아래 출처의 확인값만. 코스트코는 06:20 시점 반응 미확인(업데이트 예정)."""
import json
src = open('data/build_issue18.py', encoding='utf-8').read()
REP = [('("FX = 1318.20", "FX = 1318.41")', '("FX = 1318.20", "FX = 1328.48")'),
       ('("2026-12-04 16:00 ET 종가", "2026-12-09 16:00 ET 종가")', '("2026-12-04 16:00 ET 종가", "2026-12-10 16:00 ET 종가")'),
       (r"""\"'no': 18, 'weekday': '목'\"""", r"""\"'no': 19, 'weekday': '금'\""""),
       (r"""\"'2026-12-09(수) 뉴욕장'\"""", r"""\"'2026-12-10(목) 뉴욕장'\""""),
       (r"""D = '2026-12-10'\nassert issue['date'] == D and issue['no'] == 18 and issue['weekday'] == '목'""", r"""D = '2026-12-11'\nassert issue['date'] == D and issue['no'] == 19 and issue['weekday'] == '금'"""),
       ('src = src.replace("2026-12-05", "2026-12-10")', 'src = src.replace("2026-12-05", "2026-12-11")'),
       ("D = '2026-12-10'\nassert issue['date'] == D and issue['no'] == 18 and issue['weekday'] == '목'",
        "D = '2026-12-11'\nassert issue['date'] == D and issue['no'] == 19 and issue['weekday'] == '금'")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue18.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']; mv = ns['mv']
D = '2026-12-11'
assert issue['date'] == D and issue['no'] == 19 and issue['weekday'] == '금', (issue['date'], issue['no'], issue['weekday'])

# ── 출처 (12/10 목) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-cpi-report-weighs-on-dow-nasdaq-sinks-with-jensen-huangs-congressional-hearing-in-focus-161819073.html'
YDOW = 'https://finance.yahoo.com/markets/stocks/articles/dow-plummets-1-100-points-172815623.html'
QZ = 'https://qz.com/dow-drops-1324-points-ai-buildout-inflation-121026'
FOX = 'https://www.foxbusiness.com/markets/stocks-12-10-2026'
MLQ = 'https://mlq.ai/news/dow-drops-1060-points-as-ai-buildout-and-rate-worries-deepen-sell-off/'
FINX = 'https://api.finexus.net/api/news/earnings/135918/html'
UW_CPI = 'https://unusualwhales.com/news/cpi-report-live-updates-november-2026'
BBG_WS = 'https://www.bloomberg.com/news/articles/2026-12-10/us-stocks-slide-amid-ai-rate-hike-worries-wall-street-reacts'
TE = 'https://tradingeconomics.com/united-states/stock-market/news/523098'
SN_UW = 'https://unusualwhales.com/news/sandisk-stock-falls-ymtc-factories-nand-supply-fears-2026-12-10'
SN_TIKR = 'https://finance.yahoo.com/markets/stocks/articles/sandisk-sinks-5-ymtc-expansion-165228891.html'
SN_247 = 'https://247wallst.com/investing/2026/12/10/sandisk-slides-5-as-a-report-says-chinas-ymtc-plans-4-new-factories-adding-to-fears-that-a-wave-of-new-memory-supply-could-cool-prices/'
SN_INV = 'https://invezz.com/en-ae/news/2026/12/10/why-sandisk-stock-is-falling-5percent-today/'
SN_TKR = 'https://tickeron.com/blogs/sandisk-sndk-slides-7-on-ymtc-nand-supply-fears-pure-play-flash-or-diversified-memory-with-micron-mu-60474/'
SN_NM = 'https://www.newsminimalist.com/articles/sandisk-stock-drops-5percent-as-chinese-rivals-gain-nand-market-share-2ee812cc'
SN_LB = 'https://longbridge.com/en/news/308205368'
AVGO_UW = 'https://unusualwhales.com/news/why-is-broadcom-stock-up-ai-chip-sales-guidance-2026-12-10'
AVGO_SA = 'https://seekingalpha.com/news/4681256-broadcom-rallies-8-amid-fiscal-q4-results-and-higher-ai-outlook'
AVGO_GF = 'https://www.gurufocus.com/news/9250313/why-is-broadcom-avgo-stock-up-today-strong-q4-and-ai-outlook'
NV_SA = 'https://stockanalysis.com/news/nvidia-10-q-grand-jury-subpoena-export-fines/'
NV_TNW = 'https://thenextweb.com/news/nvidia-probes-sec-doj-commerce-10-q-taiwan-fines-grand-jury'
NV_BBG = 'https://bloomberg.com/news/articles/2026-12-09/nvidia-files-latest-quarterly-report-before-final-sec-deadline'
MU_TR = 'https://www.tipranks.com/news/micron-stock-mu-jumps-nearly-10-as-chips-act-buyback-limits-expire-ahead-of-earnings'

SOX = f('^SOX', 'chg'); DJ = f('^DJI', 'close'); DJP = round(f('^DJI', 'prev') - DJ)
VX = f('^VIX', 'close'); TN10 = f('^TNX', 'close')
SN = cl('SNDK'); MU = cl('MU'); NV = cl('NVDA'); AV = cl('AVGO')
KN_ADD = {'AMAT': '어플라이드', 'CAT': '캐터필러', 'LRCX': '램리서치', 'DELL': '델', 'GEV': 'GE버노바', 'APH': '암페놀', 'KLAC': 'KLA',
          'ADI': '아날로그디바이스', 'MCK': '매케슨', 'T': 'AT&T', 'ABBV': '애브비', 'MCD': '맥도날드', 'APP': '앱러빈', 'QCOM': '퀄컴', 'MRVL': '마벨', 'TXN': '텍사스인스트루먼트'}

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '가장 큰 뉴스 · 시장 급락',
 'title': f"다우 {DJP:,}포인트({f('^DJI','chg'):+.1f}%) 급락…AI 데이터센터 자금난·금리 인상 걱정이 겹쳤다",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"다우는 {DJ:,.0f}로 {DJP:,}포인트({f('^DJI','chg'):+.2f}%) 내렸습니다. S&P 500 {f('^GSPC','chg'):+.2f}%, 나스닥 {f('^IXIC','chg'):+.2f}%, 러셀 2000 {f('^RUT','chg'):+.2f}%로 S&P 500 11개 업종이 모두 내렸습니다.", 'src': Y('^DJI')},
  {'t': '엔비디아가 투자한 데이터센터 회사 네스케일이 앤트로픽용 웨스트버지니아 데이터센터 공사를 자금 조달 문제로 멈췄다는 소식이 AI 투자 걱정을 키웠습니다.', 'src': QZ},
  {'t': f"그 데이터센터에 전력 장비를 대기로 한 캐터필러가 {g('CAT'):+.1f}%로 다우에서 가장 많이 빠졌고, 엔비디아 {g('NVDA'):+.1f}%, 인텔 {g('INTC'):+.1f}%, AMD {g('AMD'):+.1f}%, 필라델피아 반도체 지수 {SOX:+.2f}%였습니다.", 'src': MLQ},
  {'t': '11월 소비자물가는 1년 전보다 3.7%, 전달보다 0.1% 내려 예상과 같았습니다. 근원 물가는 전달보다 0.2%로 예상(0.3%)보다 조금 낮았습니다.', 'src': UW_CPI},
  {'t': f"전날 연준 인상과 내년 추가 인상 예고에 대한 걱정도 이어졌습니다. 공포 지수(VIX)는 {VX:.2f}로 {f('^VIX','chg'):+.1f}% 뛰었고, 10년 국채 금리는 {TN10:.2f}%로 거의 그대로였습니다.", 'src': FOX},
 ],
 'risks': [
  {'t': '물가 숫자 자체는 예상과 같았고 근원 물가는 오히려 조금 낮았습니다. 급락이 경제 지표 때문만은 아니라는 뜻입니다.', 'src': UW_CPI},
  {'t': '네스케일 한 곳의 문제로 끝나면 바닥을 찾을 수 있지만, 자금난이 이어지면 기술주 조정이 길어질 수 있다는 시각이 나왔습니다.', 'src': FINX},
  {'t': f"브로드컴은 좋은 실적에 {g('AVGO'):+.1f}% 올라 상위 100 종목 중 가장 강했습니다. AI 수요 자체가 꺾였다는 신호는 아직 없습니다.", 'src': AVGO_UW},
 ],
 'why': '이번 급락은 "AI에 쓸 돈을 빌리기가 어려워지고 있다"는 첫 실제 사례가 나온 날입니다. 금리가 오르는 가운데 데이터센터 공사가 멈추면 반도체·전력 장비 주문 전체로 걱정이 번질 수 있습니다.',
 'watch': ['다른 데이터센터 회사도 자금 문제로 공사를 미루는지', '1/27 연준 회의 추가 인상 확률', '엔비디아 관련 조사·벌금 소식'],
 'src': [{'t': '쿼츠', 'u': QZ}, {'t': 'MLQ.ai', 'u': MLQ}, {'t': '폭스 비즈니스', 'u': FOX}, {'t': '야후 파이낸스(라이브)', 'u': YLIVE}, {'t': 'Unusual Whales(CPI)', 'u': UW_CPI}],
 'react': [
  {'p': '전문가', 't': '시장이 "연준이 더 올려야 할지 모른다"는 걱정으로 옮겨 가고 있다는 포토맥 펀드의 시각', 'u': MLQ},
  {'p': '전문가', 't': '네스케일의 공사 중단은 사실상 돈을 못 구했다는 고백이라는 인터랙티브 브로커스의 평가', 'u': MLQ},
  {'p': '전문가', 't': '추가 긴축이 결국 지나친 것으로 드러날 위험이 커진다는 피프스서드 자산운용의 경고', 'u': YDOW},
  {'p': '분석', 't': '높은 금리가 돈이 많이 드는 AI 투자를 막기 시작했다는 "자금의 벽" 해석', 'u': FINX},
  {'p': '분석', 't': '네스케일 건이 한 번으로 끝나면 바닥, 여러 건이면 긴 조정이라는 갈림길 분석', 'u': FINX},
  {'p': '시장', 't': '하루에 S&P 500 시가총액 1조 달러(약 1,330조 원) 넘게 줄었다는 정리', 'u': YLIVE},
  {'p': '시장', 't': '애플·알파벳·엔비디아가 각각 1,000억 달러(약 133조 원) 넘게 줄었다는 기사', 'u': YLIVE},
  {'p': '시장', 't': '11개 업종이 모두 내리고 은행주도 고점보다 21% 낮아졌다는 장중 정리', 'u': QZ},
  {'p': '시장', 't': '모건스탠리·바클레이스가 내년 최소 두 번 인상을 예상한다는 전달', 'u': FOX},
  {'p': '시장', 't': '폴리마켓의 1월 인상 확률이 일주일 전 61%에서 69%로 올랐다는 집계', 'u': UW_CPI},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 샌디스크 · 메모리',
 'title': f"샌디스크 {g('SNDK'):+.1f}%…중국 YMTC 새 공장 4곳 보도에 낸드 공급 과잉 걱정",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"샌디스크는 {SN:.2f}달러({won(SN)})로 {g('SNDK'):+.2f}% 내렸습니다. 일본 지지통신이 중국 최대 낸드 회사 YMTC가 우한에 새 공장 4곳을 짓고 일부는 내년부터 돌린다고 보도한 것이 이유로 꼽혔습니다.", 'src': SN_UW},
  {'t': '보도는 익명 소식통을 인용한 것으로, 공장별 생산 규모는 나오지 않았고 YMTC가 확인하지도 않았습니다.', 'src': SN_UW},
  {'t': f"메모리주가 함께 밀렸습니다. 씨게이트 {g('STX'):+.1f}%, 웨스턴디지털 {g('WDC'):+.1f}%, 마이크론 {g('MU'):+.1f}%({MU:.2f}달러, {won(MU)})였습니다. 마이크론은 장중 한때 올랐다가 시장 급락에 밀렸습니다.", 'src': Y('SNDK')},
  {'t': 'YMTC의 3분기 낸드 매출 점유율은 13%로 1년 전(10%)보다 올라 샌디스크(11%)를 앞질렀다고 카운터포인트가 집계했습니다.', 'src': SN_INV},
  {'t': '반도체 분석 회사 세미애널리시스는 낸드 값이 디램보다 먼저 정점을 찍을 것이라고 봤습니다.', 'src': SN_TIKR},
 ],
 'risks': [
  {'t': '샌디스크는 여러 해 계약으로 2028 회계연도 물량의 약 3분의 2를 묶어 두었고, 그 바닥값에서도 매출총이익률이 약 80%라고 회사가 밝혔습니다.', 'src': SN_TIKR},
  {'t': '샌디스크 CEO는 12/2에 "지난 1년간 새 낸드 공장 발표가 없었다"며 신규 진입이 어렵다고 말했습니다. 이번 보도가 사실이면 이 전제가 흔들립니다.', 'src': SN_TIKR},
  {'t': 'RBC는 AI 수요 덕분에 메모리 공급 과잉 위험이 제한적이라고 봤습니다.', 'src': SN_INV},
 ],
 'why': '샌디스크는 디램 없이 낸드만 만드는 회사여서 중국 공급이 늘어난다는 소식에 마이크론보다 더 크게 흔들립니다. 이번 주 내내 "메모리 값 정점" 걱정과 반등이 번갈아 나온 끝에 다시 공급 쪽 걱정이 나온 하루입니다.',
 'watch': ['YMTC나 중국 정부가 공장 계획을 확인하는지', '12/17 마이크론 실적의 낸드 값 전망', '샌디스크 1월 말 실적(매출 안내 122억~126억 달러, 약 16조~17조 원)'],
 'src': [{'t': 'Unusual Whales', 'u': SN_UW}, {'t': '야후 파이낸스(TIKR)', 'u': SN_TIKR}, {'t': '24/7 월스트리트', 'u': SN_247}, {'t': 'Invezz', 'u': SN_INV}],
 'react': [
  {'p': '시장', 't': '지지통신의 YMTC 새 공장 보도가 낸드 공급 걱정을 되살렸다는 정리', 'u': SN_UW},
  {'p': '분석', 't': '낸드 값이 디램보다 먼저 꺾인다는 세미애널리시스 시각이 함께 거론됨', 'u': SN_TIKR},
  {'p': '분석', 't': '샌디스크는 디램·HBM이 없어 낸드 값 하락을 받쳐 줄 쿠션이 없다는 지적', 'u': SN_TKR},
  {'p': '분석', 't': '예상 이익의 3배라는 낮은 몸값에 이미 하락이 반영돼 있다는 반론', 'u': SN_TIKR},
  {'p': '분석', 't': '중국 업체가 낸드 점유율을 늘리고 있다는 카운터포인트 집계 소개', 'u': SN_NM},
  {'p': '전문가', 't': '번스타인은 메모리 값이 6~12개월 안에 정점을 찍을 수 있다고 본다는 전달', 'u': SN_INV},
  {'p': '전문가', 't': 'JP모건은 주가 전망치를 낮췄지만 긍정적 의견은 유지했다는 전달', 'u': SN_INV},
  {'p': '전문가', 't': 'RBC는 AI 수요로 공급 과잉 위험이 크지 않다고 본다는 반대 시각', 'u': SN_UW},
  {'p': '시장', 't': '새 메모리 공급 물결이 값을 식힐 수 있다는 걱정이 커졌다는 기사', 'u': SN_247},
  {'p': '시장', 't': 'YMTC 공장 일부가 디램을 만들 수 있다는 로이터 보도로 마이크론도 영향권이라는 해석', 'u': SN_TIKR},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"AI 데이터센터 자금난 소식과 금리 걱정에 세 지수가 모두 3% 안팎 빠졌습니다. 반도체 지수는 {SOX:+.2f}%였습니다.",
 'src': Y('^GSPC'),
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 ──────────────────────────────────────
GOLD = f('GC=F', 'close'); WTI = f('CL=F', 'close')
issue['news'] = [
 {'tag': '실적', 'img': f'img/{D}-nvda.jpg', 'title': f"브로드컴 {g('AVGO'):+.1f}%…폭락장 속 상위 100 종목 중 가장 강했다",
  'line': f"브로드컴은 {AV:.2f}달러({won(AV)})로 {g('AVGO'):+.2f}% 올랐습니다. 장 초반 8% 넘게 뛰었다가 시장 급락에 오름폭이 줄었습니다. 4분기 매출은 354억 달러({jo(354)})로 97% 늘었고, AI 반도체 매출은 223억 달러({jo(223)})로 245% 늘었습니다. 혹 탄 CEO는 콜에서 2027 회계연도 AI 매출 전망을 1,250억 달러({jo(1250)})로 올렸다고 전해졌고, 2027년 말까지 200억 달러({jo(200)}) 자사주 매입도 승인했습니다.",
  'src': [{'t': 'Unusual Whales', 'u': AVGO_UW}, {'t': 'Seeking Alpha', 'u': AVGO_SA}, {'t': 'GuruFocus', 'u': AVGO_GF}]},
 {'tag': '반도체', 'img': f'img/{D}-ledger.jpg', 'title': f"엔비디아 {g('NVDA'):+.1f}%…늦게 낸 분기 보고서에 '벌금 가능성'",
  'line': f"엔비디아는 {NV:.2f}달러({won(NV)})로 {g('NVDA'):+.2f}% 내렸습니다. 12/9 늦게 제출한 분기 보고서에서 대만으로 간 수출 통제 제품 일부를 점검 중이며 벌금이 '상당할 수 있다'고 밝혔고, 증권거래위원회·법무부·상무부 조사와 주주 소송 8건도 적었습니다. 젠슨 황 CEO는 12/10 하원 정보위원회 비공개 청문회에 나갔습니다.",
  'src': [{'t': 'StockAnalysis(10-Q 정리)', 'u': NV_SA}, {'t': 'The Next Web', 'u': NV_TNW}, {'t': '야후 파이낸스(라이브)', 'u': YLIVE}]},
 {'tag': '물가', 'img': f'img/{D}-fed.jpg', 'title': '11월 소비자물가 3.7%…예상과 같았지만 1월 인상 확률은 올라',
  'line': '11월 소비자물가는 전달보다 0.1% 내리고 1년 전보다 3.7% 올라 예상과 같았습니다. 휘발유 값이 내린 덕이고, 근원 물가는 전달보다 0.2%, 1년 전보다 2.9%였습니다. 다만 서비스 물가는 여전히 높았고, 폴리마켓의 1월 0.25%p 인상 확률은 69%로 올랐습니다.',
  'src': [{'t': 'Unusual Whales(CPI)', 'u': UW_CPI}, {'t': 'Finexus', 'u': FINX}]},
 {'tag': '코인·원자재', 'img': f'img/{D}-gold_oil.jpg', 'title': f"비트코인 다시 4만 달러대(약 6,300만 원)…스트래티지 {g('MSTR'):+.1f}%, 금 {f('GC=F','chg'):+.1f}%",
  'line': f"비트코인은 장중 4만 7천 달러대({won(47265)})로 약 6% 밀렸습니다. 스트래티지 {g('MSTR'):+.1f}%, 코인베이스 {g('COIN'):+.1f}%, 로빈후드 {g('HOOD'):+.1f}%. 금은 {GOLD:,.0f}달러({won(GOLD)})로 {f('GC=F','chg'):+.1f}%, WTI는 {WTI:.2f}달러({won(WTI)})로 {f('CL=F','chg'):+.1f}%였고, 달러 인덱스는 {f('DX-Y.NYB','close'):.2f}로 올랐습니다.",
  'src': [{'t': '야후 파이낸스(라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(금)', 'u': Y('GC%3DF')}]},
]
for n in issue['news']:
    n['body'] = n['line']

issue['movers'] = [mv('AMAT', '어플라이드', '반도체 장비주 급락'), mv('SNDK', '샌디스크', 'YMTC 새 공장 보도'), mv('CAT', '캐터필러', '네스케일 데이터센터 중단'),
                   mv('INTC', '인텔', '반도체 급락'), mv('NVDA', '엔비디아', '분기 보고서 벌금 가능성'), mv('AVGO', '브로드컴', '실적·AI 전망 상향')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/11(금) 아침', 'type': '실적', 'name': '코스트코(미국 12/10 장 마감 후) 반응 — 업데이트 예정', 'star': 3, 'why': '미국 소비 체력.', 'src': 'https://stocktwits.com/news-articles/markets/equity/what-to-expect-markets-this-week-dec-6-2026/cN5fQw7R9tE'},
 {'kst': '12/18(금) 아침', 'type': '실적', 'name': '마이크론 실적(미국 12/17)', 'star': 5, 'why': '디램·낸드 값 전망과 자사주 매입 시점.', 'src': MU_TR},
 {'kst': '1/28(목) 새벽', 'type': '연준', 'name': '다음 FOMC(미국 1/27)', 'star': 4, 'why': '폴리마켓 인상 확률 69%.', 'src': UW_CPI},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-10', 'ev': [{'k': '지표', 't': '11월 CPI 3.7%', 'hl': True}, {'k': '급락', 't': '다우 -3.1%', 'hl': True}, {'k': '실적', 't': '코스트코', 'when': '장 후'}]},
  {'d': '2026-12-17', 'ev': [{'k': '실적', 't': '마이크론', 'hl': True}]},
 ],
 'src': [{'t': 'Stocktwits(이번 주 일정)', 'u': 'https://stocktwits.com/news-articles/markets/equity/what-to-expect-markets-this-week-dec-6-2026/cN5fQw7R9tE'}, {'t': 'TipRanks(마이크론 실적일)', 'u': MU_TR}, {'t': 'Unusual Whales(CPI)', 'u': UW_CPI}]}
issue['earnings'] = [
 {'date': '12/10(목)', 'time': '장 마감 후', 'company': '코스트코', 'ticker': 'COST', 'done': True},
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
KN = {'TSLA': '테슬라', 'CRWD': '크라우드스트라이크', 'NVDA': '엔비디아', 'AMD': 'AMD', 'INTC': '인텔',
      'META': '메타', 'MSFT': '마이크로소프트', 'AAPL': '애플', 'GOOGL': '알파벳', 'ORCL': '오라클', 'AMZN': '아마존', 'AVGO': '브로드컴',
      'MU': '마이크론', 'STX': '씨게이트', 'PLTR': '팔란티어'}
KN.update(KN_ADD)
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 반도체·장비·전력 장비 급락, 브로드컴만 버텼다",
 't': (f"상위 100개 중 {ups}개만 올랐습니다. 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:5]) + f"가 가장 약했습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '쿼츠(장중 정리)', 'u': QZ}]}
issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '분기 보고서 벌금 가능성·급락장', 'MU': '시장 급락·메모리 약세', 'SNDK': 'YMTC 새 공장 보도', 'SNXX': '샌디스크 하락을 2배로',
       'SOXL': '반도체 지수 하락을 3배로', 'SOXX': '반도체 급락', 'AMD': '반도체 급락', 'QQQ': 'AI 자금난·금리 걱정', 'TQQQ': '나스닥100 움직임을 3배로',
       'STX': '메모리주 동반 하락', 'WDC': '메모리주 동반 하락', 'INTC': '반도체 급락', 'IBIT': '비트코인 하락', 'MSTR': '비트코인 하락',
       'COIN': '비트코인 하락', 'TSLA': '시장 급락', 'CRWD': '시장 급락', 'FTNT': '시장 급락', 'META': '시장 급락',
       'MSFT': '시장 급락', 'AVGO': '실적·AI 전망 상향', 'ORCL': '부채 부담 우려', 'ARM': '반도체 급락', 'TSM': '반도체 급락',
       'PANW': '시장 급락', 'PLTR': '시장 급락', 'NOW': '시장 급락', 'SNOW': '시장 급락'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 중국 YMTC가 새 공장 4곳을 짓는다는 보도에 낸드 공급 과잉 걱정이 커졌습니다.",
          'MU': f"{g('MU'):+.1f}%. 장중 오르다 시장 급락에 밀렸습니다. 실적은 미국 12/17입니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 분기 보고서의 벌금 가능성과 AI 데이터센터 자금난 소식이 겹쳤습니다.",
          'AVGO': f"{g('AVGO'):+.2f}%. 4분기 실적과 AI 매출 전망 상향으로 급락장에서도 올랐습니다."}
TN = {'SNDK': {'y': [('샌디스크 하락 이유(Unusual Whales)', SN_UW)], 't': [('YMTC·세미애널리시스(야후)', SN_TIKR)]},
      'MU': {'y': [('실적일·자사주(TipRanks)', MU_TR)], 't': []},
      'NVDA': {'y': [('10-Q 정리(StockAnalysis)', NV_SA)], 't': []},
      'AVGO': {'y': [('브로드컴 상승 이유(Unusual Whales)', AVGO_UW)], 't': []}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['ns']['ns']['ns']['auto_ai'](q)
    q['h'] = ns['ns']['ns']['ns']['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판(이번 호는 새 카드를 못 받아 이전 판)"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/10 종가) 기준입니다. 코스트코 실적 반응은 업데이트 예정입니다. 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,328원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
