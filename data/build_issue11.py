"""제11호(2026-12-02 수, 미국 12/1 화 정규장) — build_issue8.py 틀을 돌린 뒤 1면·뉴스·일정·차트·트리맵을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉)와 아래 출처의 확인값만. 마벨 콜 내용은 08:20 작업에서 보강."""
import json
src = open('data/build_issue8.py', encoding='utf-8').read()
src = src.replace('("D = \'2026-11-19\'", "D = \'2026-11-28\'")', '("D = \'2026-11-19\'", "D = \'2026-12-02\'")')
REP = [("\"FX = 1333.09\"", "\"FX = 1326.85\""),
       ("\"CLOSE = '2026-11-27 13:00 ET 종가(조기 폐장)'\"", "\"CLOSE = '2026-12-01 16:00 ET 종가'\""),
       ("\"LIVE = '2026-11-28 06:30 KST 시세'\"", "\"LIVE = '2026-12-02 06:30 KST 시세'\""),
       ("\"'no': 8, 'weekday': '토'\"", "\"'no': 11, 'weekday': '수'\""),
       ("\"'2026-11-27(금) 뉴욕장 · 블랙프라이데이 조기 폐장'\"", "\"'2026-12-01(화) 뉴욕장'\"")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("D = '2026-11-28'\n", "D = '2026-12-02'\n")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue8.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']
D = '2026-12-02'
assert issue['date'] == D, issue['date']

# ── 출처 (12/1 화) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-tuesday-december-1-dow-sp-500-nasdaq-nvidia-jensen-huang-151344304.html'
YLAW = 'https://finance.yahoo.com/technology/article/lawmakers-say-they-want-more-detail-from-huang-as-his-washington-hearing-gets-underway-165433066.html'
YKNIFE = 'https://www.yahoo.com/news/politics/articles/nvidia-under-knife-jensen-huang-174427471.html'
PBS = 'https://www.pbs.org/newshour/politics/nvidias-jensen-huang-appears-for-questioning-on-capitol-hill'
CRYP = 'https://www.cryptopolitan.com/house-panels-question-nvidia-huang-oath/'
MIL = 'https://www.military.com/ndaa-focus-on-china-chip-exports-under-congressional-microscope-after-nvidia-huang-scandal'
FOOLMID = 'https://www.fool.com/coverage/stock-market-today/2026/12/01/stock-market-midday-dec-1-markets-edge-higher-as-stocks-attempt-recovery-from-worst-november-since-2008/'
STL = 'https://www.stl.news/stock-market-update-december-1-2026-230-pm-et/'
CNBC_CB = 'https://cnbc.com/2026/12/01/cerebras-stock-nvidia-partnership.html'
BZ_CLOSE = 'https://www.benzinga.com/markets/equities/26/12/63760491/stock-market-today-nvidia-bloom-energy-spacex-oil-yields'
ADVFN = 'https://uk.advfn.com/market-news/article/27173/wall-street-futures-rise-as-investors-await-nvidia-regulatory-meetings-marvell-results-and-us-economic-data-dow-jones-sp-nasdaq'
MRVL_FX = 'https://api.finexus.net/api/news/earnings/131122/html'
MRVL_TIP = 'https://www.tipranks.com/news/marvell-stock-slips-after-topping-q3-estimates-and-guidance'
MRVL_SF = 'https://startupfortune.com/marvell-reports-tonight-with-its-stock-at-less-than-half-its-june-peak/'
MRVL_PR = 'https://markets.financialcontent.com/wral/article/bizwire-2026-12-1-marvell-technology-inc-reports-third-quarter-of-fiscal-year-2027-financial-results-and-provides-update-on-lumentum-transaction'
MRVL_UW = 'https://unusualwhales.com/news/marvell-425-filing-record-revenue-lumentum-deal-update-2026-12-01'
MRVL_SCX = 'https://scanx.trade/stock-market-news/companies/marvell-technology-q3fy27-results-revenue-seen-3-16-bn-lumentum-deal/57606547'
MRVL_MA = 'https://marketanalysis.com/marvell-falls-8-on-lumentum-takeover-talks-because-the-deal-can-only-be-paid-in-stock/'
MRVL_FUTU = 'https://news.futunn.com/en/post/1005955752/marvell-technology-released-its-q3-earnings-report-after-hours-can'
MRVL_OPT = 'https://www.tipranks.com/news/marvell-last-minute-q3-options-alert-traders-expect-a-10-72-move-in-mrvl-stock'
MRVL_CALL = 'https://ng.investing.com/news/stock-market-news/earnings-call-transcript-marvell-beats-q3-2026-estimates-but-shares-fall-after-hours-93CH-2837105'
MRVL_SAN = 'https://seekingalpha.com/news/4678119-marvell-slides-amid-in-line-q3-results-guidance-updates-lumentum-deal'
MRVL_PRE = 'https://www.tipranks.com/news/marvell-q3-earnings-preview-heres-what-analysts-and-options-traders-expect'
FORBES_HU = 'https://www.forbes.com/sites/saradorn/2026/11/17/huang-agrees-to-testify-before-congress-on-dec-1/'
CRM_IR = 'https://investor.salesforce.com/news/news-details/2026/Salesforce-Announces-Date-of-Third-Quarter-Fiscal-2027-Earnings-Release-and-Webcast/default.aspx'
BLS = 'https://www.bls.gov/schedule/2026/12_sched_list.htm'
CONT = 'https://continuumeconomics.com/a/13d43c4f/preview-due-december-4-us-november-employment-non-farm-payrolls-slower-but-far-from-weak'
EW = 'https://www.earningswhispers.com/calweek/20261130'
NYSE = 'https://www.nyse.com/markets/hours-calendars'

SOX = f('^SOX', 'chg')
NV = cl('NVDA'); MV = cl('MRVL'); AH = 147.96; AHP = round((AH / MV - 1) * 100, 1)

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '지금 가장 중요한 뉴스 · 엔비디아 · 의회',
 'title': f"엔비디아 {g('NVDA'):+.1f}%…황 CEO 하원 비공개 증언 날, 반도체 지수 {SOX:+.1f}%",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"엔비디아는 {NV}달러({won(NV)})로 {g('NVDA'):+.2f}% 올랐습니다. 황 CEO가 하원에 나온 날이었습니다.", 'src': Y('NVDA')},
  {'t': '황 CEO는 하원 외교위 비공개 증언에서 중국으로 빼돌릴 걸 알면서 칩을 판 적은 없고, 앨리스 황을 중국 스파이로 보지 않는다고 말했습니다.', 'src': YLAW},
  {'t': '같은 날 엔비디아는 세레브라스와 AI 추론 작업을 나눠 처리하는 여러 해짜리 협력을 발표했습니다. 세레브라스는 장중 20% 넘게 올랐다가 아마존의 새 AI 칩 묶음 발표 뒤 상승 폭을 줄였습니다.', 'src': YLIVE},
  {'t': f"반도체 지수는 {SOX:+.2f}%였습니다. AMD {g('AMD'):+.1f}%, 마이크론 {g('MU'):+.1f}%, 브로드컴 {g('AVGO'):+.1f}%가 함께 올랐습니다.", 'src': Y('^SOX')},
 ],
 'risks': [
  {'t': "여야 의원 모두 설명이 부족하다고 했습니다. 마스트 외교위원장은 '전방위 피해 평가'가 필요하다고 말했습니다.", 'src': YLAW},
  {'t': '같은 날 뉴욕타임스는 엔비디아가 칩이 중국으로 흘러갈 수 있다는 경고 신호를 놓쳤다고 보도했습니다.', 'src': YLAW},
  {'t': f"오른 날이었지만 엔비디아는 최근 한 달 {f('NVDA','m1') if 'NVDA' in ns['summ'] else -23.4:+.1f}%입니다.", 'src': Y('NVDA')},
 ],
 'why': '엔비디아는 시가총액 상위 종목이라 지수 전체를 움직입니다. 의회가 중국 수출 문제를 어디까지 문제 삼는지에 따라 CEO 거취와 수출 규제가 달라질 수 있어, 목요일 공개 청문회가 다음 고비입니다.',
 'watch': ['12/3(목) 밤 황 CEO 상원 공개 청문회', '세레브라스 협력이 실제 매출로 이어지는지', f"엔비디아가 160달러({won(160)})를 되찾는지"],
 'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(의회)', 'u': YLAW}, {'t': 'STL News', 'u': STL}, {'t': 'Motley Fool(장중)', 'u': FOOLMID}, {'t': '야후 파이낸스(시세)', 'u': Y('NVDA')}],
 'react': [
  {'p': '시장', 't': '황 CEO가 의회에 나온 뒤 엔비디아가 오르며 AI 거래 반등을 이끌었다는 마감 정리', 'u': YLIVE},
  {'p': '전문가', 't': '마스트 위원장: 칩과 정보가 어디까지 넘어갔는지 전부 따져 봐야 한다는 입장', 'u': YLAW},
  {'p': '전문가', 't': '칸나 의원: 블랙웰 칩이 중국 데이터센터로 갔는지가 핵심이라는 지적', 'u': YLAW},
  {'p': '분석', 't': '여야 모두 첫 진술만으로는 부족하다고 본 분위기', 'u': YLAW},
  {'p': 'TV', 't': '황 CEO가 의사당에서 질문을 받는 장면을 전한 보도', 'u': PBS},
  {'p': '분석', 't': '하원 여러 위원회가 선서 아래 비공개로 캐물었다는 전달', 'u': CRYP},
  {'p': '분석', 't': '이번 일로 국방수권법 협상에서 중국 칩 수출 통제가 더 커졌다는 시각', 'u': MIL},
  {'p': '분석', 't': '엔비디아가 워싱턴에서 긴 시험대에 올랐다는 평가', 'u': YKNIFE},
  {'p': '시장', 't': '세레브라스가 엔비디아 협력 소식에 장중 급등했다는 속보', 'u': FOOLMID},
  {'p': '시장', 't': '아마존의 새 AI 칩 묶음 발표 뒤 세레브라스 상승 폭이 줄었다는 장중 흐름', 'u': YLIVE},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 마벨 실적',
 'title': f"마벨 정규장 {g('MRVL'):+.1f}% → 실적 뒤 시간외 약 {AHP:+.1f}%…매출 사상 최대에도 숨 고르기",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"마벨은 정규장에서 {MV}달러({won(MV)})로 {g('MRVL'):+.2f}% 오른 뒤, 실적 발표 후 시간외에서 {AH}달러({won(AH)}) 안팎으로 약 {AHP:+.1f}%였습니다.", 'src': MRVL_FX},
  {'t': f"3분기 매출은 31억 5,500만 달러({jo(31.55)})로 1년 전보다 52% 늘어 사상 최대였습니다. 시장 예상과는 거의 같았습니다.", 'src': MRVL_FX},
  {'t': f'조정 주당순이익은 1.11달러({won(1.11)})로 예상(1.10달러)을 조금 넘었고, 데이터센터 매출은 75% 늘었습니다.', 'src': MRVL_TIP},
  {'t': f"4분기 매출 전망은 39억 달러(±5%, {jo(39)})로 시장 예상 37억 3천만 달러보다 높게 제시했습니다.", 'src': MRVL_TIP},
  {'t': '전액 주식으로 하는 루멘텀 인수 진행 상황도 함께 밝혔습니다. 콜 내용 반영(08:23).', 'src': MRVL_PR},
  {'t': f"콜에서 머피 CEO는 다음 회계연도(2028) 매출을 220억 달러({jo(220)}) 넘게, 1년 새 80% 넘는 성장으로 내다봤습니다. 지난 투자자의 날 목표보다 또 올렸습니다.", 'src': MRVL_CALL},
  {'t': f"맞춤 칩 사업은 2028 회계연도에 두 배 넘게 늘고, 조정 주당순이익은 9달러({won(9)})에 가까워질 것이라고 했습니다. 4분기 조정 총이익률 전망은 59~60%입니다.", 'src': MRVL_CALL},
  {'t': '루멘텀 인수는 2027년 말까지 마무리하겠다며 예전 목표(2028년 상반기)보다 앞당겼습니다. 콜 뒤 시간외 낙폭은 보도마다 약 -4%에서 -6% 사이였습니다.', 'src': MRVL_SAN},
 ],
 'risks': [
  {'t': f"마벨 주가는 6월 4일 316.43달러({won(316.43)})가 가장 높았던 때로, 지금은 그 절반 아래입니다. 11월에만 약 26% 빠졌습니다.", 'src': MRVL_SF},
  {'t': '루멘텀 주가가 인수 제시 가치보다 약 16% 낮게 거래돼, 시장이 인수 완료를 확신하지 않는다는 해석이 있습니다.', 'src': MRVL_SF},
 ],
 'why': 'AI 맞춤 칩을 만드는 마벨은 구글·아마존 같은 큰손의 투자 속도를 보여 주는 종목입니다. 콜에서 내년 목표를 크게 올렸지만 이번 분기 숫자가 예상 수준이라 주가는 식었습니다. 머피 CEO가 말한 "연결이 AI 성능의 다음 열쇠"라는 광학·네트워크 성장과 맞춤 칩 두 배 성장이 실제로 나오는지가 다음 숙제입니다.',
 'watch': ['내년 매출 목표를 실제로 달성하는지', '맞춤 칩 매출이 다음 해 두 배 넘게 늘지', '루멘텀 인수 심사 진행'],
 'src': [{'t': 'Finexus(실적)', 'u': MRVL_FX}, {'t': 'TipRanks', 'u': MRVL_TIP}, {'t': 'Startup Fortune', 'u': MRVL_SF}, {'t': '마벨 보도자료', 'u': MRVL_PR}, {'t': 'Investing.com(콜 녹취)', 'u': MRVL_CALL}, {'t': 'Seeking Alpha', 'u': MRVL_SAN}, {'t': '야후 파이낸스', 'u': Y('MRVL')}],
 'react': [
  {'p': '분석', 't': '예상과 전망을 모두 넘겼는데도 주가가 미끄러졌다는 정리', 'u': MRVL_TIP},
  {'p': '분석', 't': '사상 최대 매출이 소폭 미달과 주가 하락에 가렸고 루멘텀 인수가 중심에 섰다는 평가', 'u': MRVL_FX},
  {'p': '분석', 't': '주가가 6월 고점의 절반 아래라 기대보다 의심이 큰 상태라는 사전 진단', 'u': MRVL_SF},
  {'p': '분석', 't': '좋은 실적과 무너진 주가 사이 간극을 메울 수 있을지 묻는 시각', 'u': MRVL_FUTU},
  {'p': '시장', 't': '옵션 시장은 실적 뒤 10% 안팎 움직임을 예상했다는 분석', 'u': MRVL_OPT},
  {'p': '분석', 't': '루멘텀 인수가 주식으로만 치러져 주가에 부담이라는 지적', 'u': MRVL_MA},
  {'p': '회사', 't': '사상 최대 매출과 함께 인수 진행 상황을 공시했다는 요약', 'u': MRVL_UW},
  {'p': '분석', 't': '이번 실적의 관심은 루멘텀 인수에 쏠렸다는 미리 보기', 'u': MRVL_SCX},
  {'p': '분석', 't': '모건스탠리는 생산 능력 제약을 이유로 눈높이를 낮췄다는 전달', 'u': MRVL_SF},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"세 지수가 사흘째 올랐습니다. 반도체 지수가 {SOX:+.2f}%로 가장 강했고, 10년 금리는 다시 5%를 넘었습니다.",
 'src': YLIVE,
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 (1면 두 건 제외) ────────────────────────
WTI = f('CL=F', 'close')
issue['news'] = [
 {'tag': '금리', 'img': f'img/{D}-rate.jpg', 'title': f"10년 금리 {f('^TNX','close'):.2f}%로 다시 5% 위…ISM 55.4, 구인 770만 건",
  'line': f"11월 ISM 제조업 지수가 55.4, 10월 구인 건수가 약 770만 건으로 경기가 탄탄하게 나왔습니다. 10년 국채 금리는 {TNX_CH:+.2f}%p 올라 약 2주 만에 5%를 넘었고, 시장은 다음 주 금리 인상 가능성을 높게 봅니다.",
  'src': [{'t': '야후 파이낸스(마감)', 'u': YLIVE}, {'t': 'STL News(JOLTS)', 'u': STL}, {'t': '야후 파이낸스(10년물)', 'u': Y('%5ETNX')}]},
 {'tag': '유가', 'img': f'img/{D}-oil.jpg', 'title': f"WTI {WTI:.2f}달러({won(WTI)}), 하루 {f('CL=F','chg'):+.1f}%…호르무즈 긴장",
  'line': f"미국과 이란 갈등이 다시 커질 수 있다는 걱정에 유가가 크게 올랐습니다. WTI는 배럴당 {WTI:.2f}달러, 브렌트는 약 91달러({won(91)})였습니다.",
  'src': [{'t': '야후 파이낸스(마감)', 'u': YLIVE}, {'t': '야후 파이낸스(WTI)', 'u': Y('CL=F')}]},
 {'tag': '메모리', 'img': f'img/{D}-memory.jpg', 'title': f"마이크론 {g('MU'):+.1f}%, 씨게이트 {g('STX'):+.1f}%, 샌디스크 {g('SNDK'):+.1f}%",
  'line': f"메모리·저장장치주가 반도체 반등에 올라탔습니다. 웨스턴디지털도 {g('WDC'):+.1f}%였고, 한국의 SK하이닉스도 함께 올랐다고 전해졌습니다.",
  'src': [{'t': '야후 파이낸스(마감)', 'u': YLIVE}, {'t': '야후 파이낸스(MU)', 'u': Y('MU')}]},
 {'tag': '보안·코인', 'img': f'img/{D}-cyber.jpg', 'title': f"앤트로픽 '암호 연구, 당장 위협 아냐'…팔로알토 {g('PANW'):+.1f}%",
  'line': f"앤트로픽이 자사 암호 연구가 지금 쓰는 암호에 당장 위협이 되지 않는다고 밝히자 비트코인이 반등했습니다. 전날 급등한 보안주는 팔로알토 {g('PANW'):+.1f}%, 크라우드스트라이크 {g('CRWD'):+.1f}%로 쉬어 갔습니다.",
  'src': [{'t': '야후 파이낸스(마감)', 'u': YLIVE}, {'t': '야후 파이낸스(PANW)', 'u': Y('PANW')}]},
]
for n in issue['news']:
    n['body'] = n['line']

def mv(t, nm, why):
    return {'ticker': t, 'name': nm, 'close': N(cl(t), Y(t), CLOSE), 'chg_pct': N(g(t), Y(t), CLOSE), 'won': won(cl(t)), 'why': why}
issue['movers'] = [mv('AMD', 'AMD', '반도체 반등 선두'), mv('DELL', '델', 'AI 서버주 반등'), mv('ANET', '아리스타', 'AI 네트워크 반등'),
                   mv('PLTR', '팔란티어', 'AI 소프트웨어 반등'), mv('MRVL', '마벨', '실적 앞두고 상승'), mv('ACN', '액센츄어', '상위 100개 중 최대 하락')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/3(목) 06:00~', 'type': '실적', 'name': '세일즈포스 · 스노우플레이크 · 지스케일러 실적 (장 후)', 'star': 3, 'why': 'AI가 소프트웨어 매출을 키우는지 가늠합니다.', 'src': CRM_IR},
 {'kst': '12/3(목) 밤~', 'type': '의회', 'name': '황 엔비디아 CEO 공개 청문회', 'star': 4, 'why': '중국 수출 문제가 쟁점입니다.', 'src': YLIVE},
 {'kst': '12/4(금) 22:30', 'type': '지표', 'name': '11월 고용보고서', 'star': 5, 'why': '예상: 일자리 +9.5만 개, 실업률 4.1%(컨티뉴엄 이코노믹스).', 'src': CONT},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': '12월 FOMC 결정 · 점도표', 'star': 5, 'why': '시장은 0.25%p 인상을 유력하게 봅니다.', 'src': YLIVE},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-11-27', 'ev': [{'k': '급등', 't': '반도체 · 샌디스크 급등'}, {'k': '단축', 't': '조기 폐장'}]},
  {'d': '2026-11-30', 'ev': [{'k': '급등', 't': '보안주 · 알파벳 급등'}]},
  {'d': '2026-12-01', 'ev': [{'k': '의회', 't': '황 하원 비공개 증언', 'hl': True}, {'k': '급등', 't': f"반도체 지수 {SOX:+.1f}%"}, {'k': '실적', 't': '마벨', 'when': '장 후'}]},
  {'d': '2026-12-02', 'ev': [{'k': '실적', 't': '세일즈포스·스노우플레이크·지스케일러', 'when': '장 후'}]},
  {'d': '2026-12-03', 'ev': [{'k': '의회', 't': '황 공개 청문회', 'hl': True}]},
  {'d': '2026-12-04', 'ev': [{'k': '지표', 't': '11월 고용보고서', 'hl': True}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}]},
 ],
 'src': [{'t': 'NYSE 휴장일', 'u': NYSE}, {'t': 'BLS 12월 일정', 'u': BLS}, {'t': '야후 파이낸스(황 일정)', 'u': YLIVE}, {'t': 'Earnings Whispers', 'u': EW}]}
issue['earnings'] = [
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '마벨', 'ticker': 'MRVL', 'done': True},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '세일즈포스', 'ticker': 'CRM', 'done': False},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '스노우플레이크', 'ticker': 'SNOW', 'done': False},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '지스케일러', 'ticker': 'ZS', 'done': False},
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
      'SOXX': (f"{f('SOXX','chg'):+.2f}%, 사흘째 반등", ch3('SOXX', '반도체 ETF', '달러'))}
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
gt = lambda t: next(i for i in tmi if i['t'] == t)['ch']
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 반도체·AI 인프라가 끌어올린 날",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 AMD({gt('AMD'):+}%)·델({gt('DELL'):+}%)·아리스타({gt('ANET'):+}%)·팔란티어({gt('PLTR'):+}%)·이튼({gt('ETN'):+}%)이었습니다. "
       f"반대로 액센츄어({gt('ACN'):+}%)·스트라이커({gt('SYK'):+}%)·마이크로소프트({gt('MSFT'):+}%)가 약했습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}]}

# 롱숏·증권사 의견: 이번 호는 1면 반응에 실제 발언(의원·분석)을 담고 칸은 숨긴다
issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '황 CEO 의회 증언 날 상승', 'MU': '메모리 반등', 'SNDK': '저장장치·메모리 동반 상승', 'SNXX': '샌디스크 상승을 2배로',
       'SOXL': '반도체 지수 상승을 3배로', 'SOXX': '반도체 사흘째 반등', 'AMD': '반도체 반등 선두', 'QQQ': '나스닥100 상승', 'TQQQ': '나스닥100 상승을 3배로',
       'TSLA': '대형 기술주 동반 상승', 'STX': '저장장치 상승', 'WDC': '저장장치 상승', 'INTC': '반도체 반등', 'ARM': '반도체 반등'}
REASON = {'SNDK': f"반도체 지수가 {SOX:+.1f}% 오른 날 {g('SNDK'):+.1f}% 함께 올랐습니다. 마이크론·SK하이닉스 등 메모리주가 같이 강했습니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 황 CEO가 하원 비공개 증언을 했고, 세레브라스와 협력을 발표했습니다. 12/3(목) 공개 청문회가 남았습니다."}
TN = {'SNDK': {'y': [('메모리·저장장치 동반 상승(야후 마감)', YLIVE)], 't': []},
      'NVDA': {'y': [('황 CEO 하원 비공개 증언(야후)', YLAW)], 't': [('12/3 공개 청문회', YLIVE)]}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['auto_ai'](q)
    q['h'] = ns['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"2026-12-01 장 종료 가격 · 카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/1 종가) 기준이며, 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 마벨 시간외 가격은 보도 시점 값이며 콜 내용 반영(08:23). 원화는 1달러 약 1,327원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
