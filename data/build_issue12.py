"""제12호(2026-12-03 목, 미국 12/2 수 정규장) — build_issue8.py 틀을 돌린 뒤 1면·뉴스·일정·차트·트리맵을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉)와 아래 출처의 확인값만. 세일즈포스 콜 내용 반영(08:22 KST)."""
import json
src = open('data/build_issue8.py', encoding='utf-8').read()
src = src.replace('("D = \'2026-11-19\'", "D = \'2026-11-28\'")', '("D = \'2026-11-19\'", "D = \'2026-12-03\'")')
REP = [("\"FX = 1333.09\"", "\"FX = 1326.85\""),
       ("\"CLOSE = '2026-11-27 13:00 ET 종가(조기 폐장)'\"", "\"CLOSE = '2026-12-02 16:00 ET 종가'\""),
       ("\"LIVE = '2026-11-28 06:30 KST 시세'\"", "\"LIVE = '2026-12-03 06:25 KST 시세'\""),
       ("\"'no': 8, 'weekday': '토'\"", "\"'no': 12, 'weekday': '목'\""),
       ("\"'2026-11-27(금) 뉴욕장 · 블랙프라이데이 조기 폐장'\"", "\"'2026-12-02(수) 뉴욕장'\"")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("D = '2026-11-28'\n", "D = '2026-12-03'\n")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue8.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']
D = '2026-12-03'
assert issue['date'] == D, issue['date']

# ── 출처 (12/2 수) ─────────────────────────────────
YLIVE = 'https://finance.yahoo.com/markets/live/stock-market-today-dow-sp-500-rise-nasdaq-falls-as-nvidia-shares-sink-185835779.html'
YDOJ = 'https://finance.yahoo.com/technology/articles/nvidia-shares-fall-report-doj-111557195.html'
FOOL_CL = 'https://www.fool.com/coverage/stock-market-today/2026/12/02/stock-market-today-dec-2-dow-surges-while-nasdaq-slides-as-investors-flee-tech-stocks/'
GV = 'https://gvwire.com/2026/12/02/nasdaq-falls-as-ai-recovery-pauses-healthcare-supports-broader-market/'
STT = 'https://www.stocktitan.net/articles/stock-market-today-live-december-2-2026'
W247_NV = 'https://247wallst.com/investing/2026/12/02/nvidia-falls-3-as-doj-subpoenas-it-in-china-chip-smuggling-probes-intel-slips-3-despite-topping-a-5b-custom-chip-run-rate-amd-dips/'
ST_NV = 'https://stocktwits.com/news-articles/markets/equity/nvda-amd-mu-smci-retail-doj-subpoena-nvidia-china-chip-smuggling-probes/cN5T9y4R9Y6'
FWM_NV = 'https://fourweekmba.com/ai-traders-lift-huang-exit-odds-to-5-75-on-nvidia-subpoena-day/'
WED_NV = 'https://www.investing.com/news/analyst-ratings/wedbush-reiterates-nvidia-stock-outperform-amid-jensen-huang-testimony-93CH-5062260'
INV_NV = 'https://www.investing.com/news/stock-market-news/huang-testimony-the-start-of-robust-investigation-into-nvidia-lawmaker-says-5060295'
FOOL_NV = 'https://www.fool.com/investing/2026/12/02/why-nvidia-stock-is-down-today/'
GOK_NV = 'https://gokhshtein.com/news/2026-12-02-nvidia-stock-falls-on-doj-china-sales-investigation-export'
YFUT = 'https://finance.yahoo.com/markets/stocks/articles/u-stock-futures-steady-wall-014028920.html'
BC_NV = 'https://www.barchart.com/story/news/966002/senators-push-to-freeze-nvidia-export-licenses-after-doj-charges-in-ai-chip-smuggling-case'
CNBC_HU = 'https://www.cnbc.com/2026/12/02/jensen-huang-nvidia-chips-china-testimony.html'
PBS = 'https://www.pbs.org/newshour/politics/watch-live-nvidias-jensen-huang-expected-to-testify-in-senate-hearing-after-alleged-spy-affair'
CRM_CNBC = 'https://www.cnbc.com/2026/12/02/salesforce-crm-q3-earnings-report-2027.html'
CRM_MA = 'https://news.apps.myallies.com/article/635865/salesforce-shares-drop-10-following-weak-revenue-guidance'
CRM_FX = 'https://api.finexus.net/api/news/earnings/132026/html'
CRM_TA = 'https://tradersagency.com/blog/salesforce-shares-fall-10percent-as-fourth-quarter-revenue-guidance-trails-wall-street-estimates'
CRM_RA = 'https://rallies.ai/news/salesforce-q3-adjusted-eps-414-vs-ibes-estimate-344-2e1b728af0b3f314'
CRM_FW = 'https://fourweekmba.com/ai-salesforce-tops-its-guide-with-11-63b-then-falls-10-late/'
CRM_INV = 'https://in.investing.com/news/earnings/salesforce-shares-drop-as-q4-outlook-misses-estimates-q3-beats-5736148'
CRM_TIKR = 'https://www.tikr.com/blog/salesforce-earnings-preview-jim-cramer-way-too-low?tlnk=yf-261202-fpfrrcrm'
CRM_UW = 'https://unusualwhales.com/news/salesforce-earnings-preview-implied-move-2026-12-02'
CRM_247 = 'https://247wallst.com/investing/2026/12/02/crm-stock-3-big-reasons-salesforce-could-be-ready-for-its-next-bull-run/'
CRM_FV = 'https://finance.yahoo.com/markets/stocks/articles/salesforce-crm-stock-fair-value-131200804.html'
CRM_26 = 'https://finance.yahoo.com/markets/stocks/articles/down-26-time-buy-salesforce-125754004.html'
CRM_OPT = 'https://cnbc.com/2026/12/01/salesforce-options-are-doing-something-unusual-ahead-of-earnings.html'
BRK_BW = 'https://www.businesswire.com/news/home/20261201817704/en/Berkshire-Hathaway-Announces-the-Passing-of-Warren-E.-Buffett-its-Chairman-Emeritus'
BRK_CNBC = 'https://www.cnbc.com/2026/12/02/warren-buffetts-death-berkshire-stock.html'
SN_247 = 'https://247wallst.com/investing/2026/12/02/sandisk-falls-5-micron-dips-2-as-dojs-nvidia-subpoena-in-china-smuggling-probes-hits-ai-chip-stocks-seagate-slides-3/'
SN_PAR = 'https://parameter.io/sandisk-sndk-stock-drops-5-as-nvidia-probe-and-nand-price-outlook-weigh/'
SN_MB = 'https://www.marketbeat.com/instant-alerts/price-sandisk-nasdaq-sndk-shares-gap-down-following-analyst-downgrade-2026-12-02/'
BLS = 'https://www.bls.gov/schedule/2026/12_sched_list.htm'
NYSE = 'https://www.nyse.com/markets/hours-calendars'

SOX = f('^SOX', 'chg')
NV = cl('NVDA'); CRM = cl('CRM')

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '지금 가장 중요한 뉴스 · 엔비디아 · 법무부',
 'title': f"엔비디아 {g('NVDA'):+.1f}%…법무부 소환장, 반도체 지수 {SOX:+.1f}%",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"엔비디아는 {NV}달러({won(NV)})로 {g('NVDA'):+.2f}% 내렸습니다. 사흘 반등이 끊겼습니다.", 'src': Y('NVDA')},
  {'t': '블룸버그 보도에 따르면 미 법무부가 칩이 중국으로 빼돌려졌다는 수사와 관련해 엔비디아에 소환장을 보냈습니다. 엔비디아는 주된 수사 대상이 아니라 증인으로 다뤄진다고 전해졌습니다.', 'src': YDOJ},
  {'t': '수사에는 싱가포르 회사 메가스피드 건이 들어 있습니다. 엔비디아는 정부 요청에 협조한다는 입장입니다.', 'src': YLIVE},
  {'t': "황 CEO는 전날 12시간 가까이 비공개 증언을 했습니다. 마스트 하원 외교위원장은 안보 위험에 '고의로 눈감았다'고 비판했습니다.", 'src': YLIVE},
  {'t': f"반도체 지수는 {SOX:+.2f}%였습니다. 인텔 {g('INTC'):+.1f}%, AMD {g('AMD'):+.1f}%, 마이크론 {g('MU'):+.1f}%가 함께 밀렸습니다.", 'src': W247_NV},
 ],
 'risks': [
  {'t': '증인 신분이라는 보도라, 엔비디아가 직접 기소 대상이 된 것은 아닙니다. 웨드부시는 긍정 의견을 유지했습니다.', 'src': WED_NV},
  {'t': '미크스 의원은 이번 증언이 강도 높은 조사의 시작일 뿐이라며, 1월 3일 민주당이 양원 다수당이 되면 조사가 커진다고 했습니다.', 'src': YDOJ},
  {'t': f"엔비디아는 11월 20일 저점에서 시가총액이 약 7,500억 달러({jo(7500)}) 늘었지만, 10월 고점보다는 여전히 약 2조 달러 낮습니다.", 'src': YLIVE},
 ],
 'why': '엔비디아는 시가총액 상위 종목이라 나스닥 전체를 흔듭니다. 의회 조사에 법무부 수사까지 겹치면서 중국 수출 규제와 경영진 문제로 번질지가 관건입니다. 목요일 상원 공개 청문회가 다음 고비입니다.',
 'watch': ['12/3(목, 미국) 황 CEO 상원 공개 청문회', '법무부 수사가 엔비디아로 넓어지는지', f"엔비디아가 150달러({won(150)})를 지키는지"],
 'src': [{'t': '야후 파이낸스(마감 라이브)', 'u': YLIVE}, {'t': '야후 파이낸스(법무부 소환장)', 'u': YDOJ}, {'t': '24/7 Wall St.', 'u': W247_NV}, {'t': 'Motley Fool', 'u': FOOL_NV}, {'t': '야후 파이낸스(시세)', 'u': Y('NVDA')}],
 'react': [
  {'p': '스톡트윗', 't': '개인 투자자들이 소환장 소식을 저울질하며 엔비디아·AMD·마이크론이 밤새 밀렸다는 전달', 'u': ST_NV},
  {'p': '시장', 't': '예측 시장에서 황 CEO 퇴진 확률이 5.75%로 올랐다는 소식', 'u': FWM_NV},
  {'p': '전문가', 't': '웨드부시는 증언 와중에도 긍정 의견을 유지', 'u': WED_NV},
  {'p': '전문가', 't': '미크스 의원: 이번 증언은 강도 높은 조사의 시작이라는 입장', 'u': INV_NV},
  {'p': '분석', 't': '수출 규제 위험은 부풀려졌다는 반대 시각', 'u': GOK_NV},
  {'p': '분석', 't': '엔비디아가 오늘 왜 빠졌는지 정리한 해설', 'u': FOOL_NV},
  {'p': '시장', 't': '황 CEO 의회 출석 뒤 나스닥 선물이 먼저 밀렸다는 전달', 'u': YFUT},
  {'p': '분석', 't': '상원의원들이 엔비디아 수출 허가를 멈추자고 압박한다는 보도', 'u': BC_NV},
  {'p': 'TV', 't': '의원들이 황 CEO가 칩의 중국 유입을 인정했다고 전했다는 보도', 'u': CNBC_HU},
  {'p': '시장', 't': '인텔·AMD까지 반도체주가 같이 밀렸다는 장중 정리', 'u': W247_NV},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · 세일즈포스 실적',
 'title': f"세일즈포스 실적 뒤 시간외 약 -10%…4분기 전망이 예상 아래",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"세일즈포스는 정규장에서 {CRM}달러({won(CRM)})로 {g('CRM'):+.2f}%였고, 실적 발표 뒤 시간외에서 약 -10.1%까지 내렸습니다(보도 시점 값). 콜 내용 반영(08:22).", 'src': CRM_FX},
  {'t': f"3분기 매출은 116억 3천만 달러({jo(116.3)})로 1년 전보다 13% 늘었습니다.", 'src': CRM_RA},
  {'t': f"조정 주당순이익은 4.14달러({won(4.14)})로 시장 예상(3.44달러)을 넘었습니다.", 'src': CRM_RA},
  {'t': f"그런데 4분기 매출 전망은 121억 4천만~122억 9천만 달러로, 시장 예상 123억 4천만 달러({jo(123.4)})에 못 미쳤습니다.", 'src': CRM_MA},
  {'t': f"분기 잉여현금흐름도 14억 7천만 달러({jo(14.7)})로 예상(19억 4천만 달러)보다 적었습니다.", 'src': CRM_MA},
  {'t': f"4분기 조정 주당순이익 전망도 3.39~3.41달러({won(3.4)})로 예상(3.55달러)보다 낮았고, 다음 분기 계약 잔고(cRPO) 증가율은 9%로 예상(약 11%)에 못 미쳤습니다. 3분기에는 14% 늘었습니다.", 'src': CRM_TA},
  {'t': '콜에서 워싱턴 CFO는 약속했던 자체 성장 재가속이 숫자로 보이기 시작했다고 했습니다. 환율로 4분기 매출이 약 5천만 달러 깎인다고도 밝혔습니다.', 'src': CRM_TA},
 ],
 'risks': [
  {'t': f'연간 매출 전망은 462억 5천만~464억 달러({jo(462.5)} 안팎)로 올렸습니다. 회사 숫자 자체가 나빠진 것은 아닙니다.', 'src': CRM_RA},
  {'t': '주가가 올해 약 27% 빠진 상태라, 실적 전에는 너무 싸다는 의견도 있었습니다.', 'src': CRM_MA},
 ],
 'why': '세일즈포스는 AI가 소프트웨어 회사 매출을 실제로 키우는지 보여 주는 대표 종목입니다. 이번 분기는 넘었지만 다음 분기 매출·이익·계약 잔고 전망이 모두 눈높이를 못 맞춰, AI 소프트웨어주 전반의 기대가 다시 꺾일 수 있습니다.',
 'watch': ['오늘 밤 정규장에서 시간외 낙폭이 이어지는지', '콜에서 나온 AI 에이전트 매출 설명', '다른 소프트웨어주로 번지는지'],
 'src': [{'t': 'CNBC', 'u': CRM_CNBC}, {'t': 'MyAllies', 'u': CRM_MA}, {'t': 'Rallies', 'u': CRM_RA}, {'t': 'Finexus', 'u': CRM_FX}, {'t': 'TradersAgency', 'u': CRM_TA}, {'t': 'Investing.com', 'u': CRM_INV}, {'t': '야후 파이낸스(시세)', 'u': Y('CRM')}],
 'react': [
  {'p': '시장', 't': '약한 실적·매출 전망에 시간외 10% 급락했다는 속보', 'u': CRM_CNBC},
  {'p': '분석', 't': '자기 가이던스는 넘겼지만 늦게 10% 빠졌다는 정리', 'u': CRM_FW},
  {'p': '분석', 't': '3분기는 넘었지만 4분기 전망이 예상에 못 미쳤다는 요약', 'u': CRM_INV},
  {'p': '분석', 't': '전망이 기대보다 느린 성장을 뜻한다는 해석', 'u': CRM_MA},
  {'p': '전문가', 't': '실적 전 크레이머는 주가가 너무 낮다고 봤지만 가이던스가 증명해야 한다는 시각', 'u': CRM_TIKR},
  {'p': '시장', 't': '옵션 시장은 실적 뒤 위아래 8% 안팎 움직임을 예상', 'u': CRM_UW},
  {'p': '시장', 't': '실적 전 옵션 거래가 평소와 다르게 움직였다는 관찰', 'u': CRM_OPT},
  {'p': '분석', 't': '실적 전 다음 상승장 준비가 됐을 수 있다는 낙관론', 'u': CRM_247},
  {'p': '분석', 't': 'AI 성과와 브레이즈 인수를 두고 애널리스트 의견이 갈렸다는 평가', 'u': CRM_FV},
  {'p': '분석', 't': '올해 26% 빠진 주가를 실적 전에 사야 하나 고민한 글', 'u': CRM_26},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"다우는 오르고 나스닥은 내린 엇갈린 날이었습니다. 반도체 지수가 {SOX:+.2f}%로 약했고, 헬스케어가 가장 강했습니다.",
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
 {'tag': '별세', 'img': f'img/{D}-buffett.jpg', 'title': f"워런 버핏 96세로 별세…버크셔 B주 {g('BRK-B'):+.2f}%",
  'line': f"버크셔 해서웨이가 워런 버핏 명예회장의 별세를 알렸습니다. 주가는 크게 흔들리지 않았습니다. 버핏이 회사를 맡을 때 넣은 1만 달러({won(10000)})는 약 7억 달러({jo(7)})로 불었다고 야후 파이낸스가 계산했습니다.",
  'src': [{'t': '버크셔 해서웨이 발표', 'u': BRK_BW}, {'t': 'CNBC', 'u': BRK_CNBC}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}]},
 {'tag': '헬스케어', 'img': f'img/{D}-health.jpg', 'title': f"헬스케어 가장 강해…암젠 {g('AMGN'):+.1f}%, 일라이 릴리 {g('LLY'):+.1f}%",
  'line': f"기술주에서 빠진 돈이 헬스케어로 옮겨 갔습니다. 암젠은 웰스파고의 투자의견 상향에 {g('AMGN'):+.2f}% 올랐고, 유나이티드헬스 {g('UNH'):+.1f}%였습니다. 다우가 {f('^DJI','chg'):+.2f}%로 지수 중 가장 강했습니다.",
  'src': [{'t': 'Stock Titan(장중)', 'u': STT}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}, {'t': 'GV Wire', 'u': GV}]},
 {'tag': '메모리', 'img': f'img/{D}-memory.jpg', 'title': f"샌디스크 {g('SNDK'):+.1f}%, 마이크론 {g('MU'):+.1f}%…반등 쉬어 가",
  'line': f"엔비디아 소환장 소식과 낸드 가격 전망 걱정에 메모리주가 밀렸습니다. 샌디스크는 한 달 새 {f('SNDK','m1'):+.1f}%이고, 이날 애널리스트 의견 하향도 있었다고 전해졌습니다.",
  'src': [{'t': '24/7 Wall St.', 'u': SN_247}, {'t': 'Parameter', 'u': SN_PAR}, {'t': 'MarketBeat', 'u': SN_MB}]},
 {'tag': '금리', 'img': f'img/{D}-rate.jpg', 'title': f"10년 금리 {f('^TNX','close'):.2f}%…다음 주 금리 인상 확률 약 90%",
  'line': f"11월 ADP 민간 고용은 7만 6천 명으로 예상(8만 명)보다 적었지만, 시장은 다음 주 0.25%p 인상 가능성을 약 90%로 봤습니다. 금은 {GOLD:,.0f}달러({won(GOLD)})로 {f('GC=F','chg'):+.1f}%, WTI는 {WTI:.2f}달러로 {f('CL=F','chg'):+.1f}%였습니다.",
  'src': [{'t': '야후 파이낸스(마감)', 'u': YLIVE}, {'t': '야후 파이낸스(10년물)', 'u': Y('%5ETNX')}]},
]
for n in issue['news']:
    n['body'] = n['line']

def mv(t, nm, why):
    return {'ticker': t, 'name': nm, 'close': N(cl(t), Y(t), CLOSE), 'chg_pct': N(g(t), Y(t), CLOSE), 'won': won(cl(t)), 'why': why}
issue['movers'] = [mv('AMGN', '암젠', '웰스파고 의견 상향'), mv('UNH', '유나이티드헬스', '헬스케어 강세'), mv('LLY', '일라이 릴리', '헬스케어 강세'),
                   mv('NVDA', '엔비디아', '법무부 소환장'), mv('INTC', '인텔', '반도체 동반 하락'), mv('GOOGL', '알파벳', '기술주 차익 실현')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/3(목) 밤~', 'type': '의회', 'name': '황 엔비디아 CEO 상원 공개 청문회(미국 3일)', 'star': 5, 'why': '법무부 소환장 직후라 발언 하나하나가 주가에 영향을 줄 수 있습니다.', 'src': YLIVE},
 {'kst': '12/4(금) 개장 전', 'type': '지수', 'name': '로켓 컴퍼니즈 S&P 500 편입(바이오테크니 대체)', 'star': 2, 'why': '지수 편입 종목은 펀드 매수가 몰립니다.', 'src': YLIVE},
 {'kst': '12/4(금) 22:30', 'type': '지표', 'name': '11월 고용보고서', 'star': 5, 'why': '예상: 일자리 약 9만 3천 개(야후 파이낸스 인용).', 'src': YLIVE},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': '12월 FOMC 결정 · 점도표', 'star': 5, 'why': '시장은 0.25%p 인상 확률을 약 90%로 봅니다(CME FedWatch).', 'src': YLIVE},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-12-01', 'ev': [{'k': '의회', 't': '황 하원 비공개 증언'}, {'k': '별세', 't': '워런 버핏 별세', 'hl': True}]},
  {'d': '2026-12-02', 'ev': [{'k': '급락', 't': f"엔비디아 소환장 {g('NVDA'):+.1f}%", 'hl': True}, {'k': '실적', 't': '세일즈포스·스노우플레이크', 'when': '장 후'}]},
  {'d': '2026-12-03', 'ev': [{'k': '의회', 't': '황 상원 공개 청문회', 'hl': True}]},
  {'d': '2026-12-04', 'ev': [{'k': '지표', 't': '11월 고용보고서', 'hl': True}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}]},
 ],
 'src': [{'t': 'NYSE 휴장일', 'u': NYSE}, {'t': 'BLS 12월 일정', 'u': BLS}, {'t': '야후 파이낸스(일정)', 'u': YLIVE}]}
issue['earnings'] = [
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '마벨', 'ticker': 'MRVL', 'done': True},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '세일즈포스', 'ticker': 'CRM', 'done': True},
 {'date': '12/2(수)', 'time': '장 마감 후', 'company': '스노우플레이크', 'ticker': 'SNOW', 'done': True},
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
      'SOXX': (f"{f('SOXX','chg'):+.2f}%, 사흘 반등 뒤 하락", ch3('SOXX', '반도체 ETF', '달러'))}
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
KN = {'ADI': '아날로그디바이스', 'WDC': '웨스턴디지털', 'AMAT': '어플라이드머티리얼즈', 'PM': '필립모리스', 'AMGN': '암젠', 'ACN': '액센츄어', 'TMO': '써모피셔', 'VRTX': '버텍스', 'LRCX': '램리서치', 'NVDA': '엔비디아', 'MU': '마이크론'}
NM = lambda i: KN.get(i['t'], i['t'])
issue['treemap']['asof'] = CLOSE
SWTXT = ' · '.join(f"{k} {v:+}%" for k, v in sorted(sw.items(), key=lambda x: x[1]))
issue['treemap']['comment'] = {
 'h': f"100개 중 {ups}개 상승 — 헬스케어로 돈이 옮겨 간 날",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[::-1][:5]) + "였습니다. "
       f"반대로 " + '·'.join(f"{NM(i)}({i['ch']:+}%)" for i in srt[:3]) + f"가 약했습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': '야후 파이낸스(마감)', 'u': YLIVE}]}

issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '법무부 소환장', 'MU': '메모리 약세', 'SNDK': '엔비디아 소환장·낸드 전망 걱정', 'SNXX': '샌디스크 하락을 2배로',
       'SOXL': '반도체 지수 하락을 3배로', 'SOXX': '반도체 하락', 'AMD': '반도체 동반 하락', 'QQQ': '나스닥100 약세', 'TQQQ': '나스닥100 하락을 3배로',
       'TSLA': '보합', 'STX': '저장장치 약세', 'WDC': '저장장치 약세', 'INTC': '반도체 동반 하락', 'ARM': '반도체 동반 하락'}
REASON = {'SNDK': f"{g('SNDK'):+.1f}%. 엔비디아 소환장 소식과 낸드 가격 전망 걱정, 애널리스트 의견 하향이 겹쳤다고 전해졌습니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 법무부가 중국 칩 밀반출 수사와 관련해 소환장을 보냈다는 보도(증인 신분)가 나왔습니다. 목요일 상원 공개 청문회가 남았습니다."}
TN = {'SNDK': {'y': [('엔비디아 소환장·낸드 전망(24/7)', SN_247)], 't': []},
      'NVDA': {'y': [('법무부 소환장(야후)', YDOJ)], 't': [('12/3 상원 공개 청문회', YLIVE)]}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['auto_ai'](q)
    q['h'] = ns['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"2026-12-02 장 종료 가격 · 카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(12/2 종가) 기준이며, 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 세일즈포스 시간외 낙폭은 보도 시점 값이며 콜 내용 반영(08:22). 원화는 1달러 약 1,326원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
