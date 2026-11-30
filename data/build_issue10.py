"""제10호(2026-12-01 화, 미국 11/30 월 정규장) — build_issue8.py 틀을 돌린 뒤 1면·뉴스·일정·차트·트리맵을 그날 것으로 바꾼다.
숫자는 data/*(CNBC 일봉)와 아래 출처의 확인값만."""
import json
src = open('data/build_issue8.py', encoding='utf-8').read()
src = src.replace('("D = \'2026-11-19\'", "D = \'2026-11-28\'")', '("D = \'2026-11-19\'", "D = \'2026-12-01\'")')
REP = [("\"FX = 1333.09\"", "\"FX = 1324.84\""),
       ("\"CLOSE = '2026-11-27 13:00 ET 종가(조기 폐장)'\"", "\"CLOSE = '2026-11-30 16:00 ET 종가'\""),
       ("\"LIVE = '2026-11-28 06:30 KST 시세'\"", "\"LIVE = '2026-12-01 08:45 KST 시세'\""),
       ("\"'no': 8, 'weekday': '토'\"", "\"'no': 10, 'weekday': '화'\""),
       ("\"'2026-11-27(금) 뉴욕장 · 블랙프라이데이 조기 폐장'\"", "\"'2026-11-30(월) 뉴욕장'\"")]
for a, b in REP:
    assert a in src, a
    src = src.replace(a, b)
src = src.replace("D = '2026-11-28'\n", "D = '2026-12-01'\n")
src = src[:src.rindex('json.dump(')]
ns = {}
exec(compile(src, 'build_issue8.py', 'exec'), ns)
issue, f, won, jo, eok, FX, Y, g, cl, CLOSE = (ns[k] for k in ['issue', 'f', 'won', 'jo', 'eok', 'FX', 'Y', 'g', 'cl', 'CLOSE'])
pct = ns['pct']; m = ns['m']; N = ns['N']; row = ns['row']
D = '2026-12-01'
assert issue['date'] == D, issue['date']

# ── 출처 (11/30 월) ─────────────────────────────────
NBC = 'https://www.nbcpalmsprings.com/business-finance-and-tech/2026/11/30/wall-street-closes-higher-as-nasdaq-leads-monday-market-gains'
VIS = 'https://vistapglobal.com/stocks-rally-into-month-end-november-30-2026-nasdaq-jumps-1-45-as-ai-trade-rebounds-summit-therapeutics-soars-and-cybersecurity-climbs-on-way-to-jobs-data-ant-eprx-googl-modd-mu-nflx-n/'
FX1 = 'https://api.finexus.net/api/news/earnings/130705/html'
FX2 = 'https://api.finexus.net/api/news/earnings/130692/html'
TIP = 'https://www.tipranks.com/news/u-s-market-closes-higher-as-tech-stocks-rally'
STL = 'https://www.stl.news/stock-market-today-november-30-2026-330-pm-et/'
JA = 'https://journalarta.com/en/2026/12/01/nasdaq-composite-leads-wall-street-higher-as-technology-shares-rebound/'
TCC = 'https://thecompanychronicle.com/story/encryption-rsa-2048-rumor-anthropic-post-quantum-cybersecurity-stocks-cloudflare-palo-alto-november-30-2026'
INF = 'https://theinference.org/article/palo-alto-networks-jumped-10-on-an-encryption-rumor-no-lab-has-claimed'
SUF = 'https://startupfortune.com/palo-alto-and-cloudflare-jump-11-while-an-rsa-rumor-remains-unproven/'
LB = 'https://longbridge.com/en/news/307260116'
TP = 'https://www.tokenpost.com/news/investing/65332'
MS_ = 'https://marketspeaker.com/cybersecurity-stocks-rally-ai-encryption-fears/'
VIS_CY = 'https://vistapglobal.com/cybersecurity-gets-its-moment-palo-alto-networks-and-crowdstrike-climb-as-ai-encryption-chatter-and-washington-drama-collide-acn-ant-crwd-nbis-nvda-okta-panw-wday-xyz/'
CNBC_CY = 'https://www.cnbc.com/investingclub/2026/11/30/whats-behind-the-surge-in-cybersecurity-stocks-plus-chip-names-extend-their-rebound.html'
CRZS = 'https://www.cnbc.com/2026/11/23/crowdstrike-zscaler-aquisition-ai-cyberattacks.html'
FOOL_C = 'https://www.fool.com/coverage/stock-market-today/2026/11/30/stock-market-today-nov-30-alphabet-jumps-7-35-as-investors-rotate-back-into-ai-linked-mega-caps/'
FOOL_M = 'https://www.fool.com/investing/2026/11/30/why-alphabet-stock-popped-today-and-why-it-could-win-out-in-an-ai-related-shakeout/'
QQ = 'https://www.quiverquant.com/news/Why+Alphabet+(GOOGL)+Stock+Is+Up+Today'
MYA = 'https://news.apps.myallies.com/article/630896/alphabet-shares-surge-7-35-amid-investor-rotation-into-ai-mega-caps'
TKG = 'https://www.tradingkey.com/news/market-movers/262327960-market-movers-goog-20261130'
APR = 'https://aroundprague.cz/en/news/us/why-is-google-stock-up-today-alphabet-jumps-5-4-as-musk-says-google-wants-more'
BZ_G = 'https://www.benzinga.com/trading-ideas/movers/26/11/63718102/alphabet-stock-rallies-6-whats-driving-the-gains'
FORBES_HU = 'https://www.forbes.com/sites/saradorn/2026/11/17/huang-agrees-to-testify-before-congress-on-dec-1/'
TECHT = 'https://www.techtimes.com/articles/331408/20261124/nvidias-jensen-huang-face-lawmakers-public-hearings-following-his-reinstatement-ceo.htm'
MRVL_IR = 'https://investor.marvell.com/news-events/press-releases/detail/1041/marvell-technology-inc-announces-conference-call-to-review-third-quarter-of-fiscal-year-2027-financial-results'
CRM_IR = 'https://investor.salesforce.com/news/news-details/2026/Salesforce-Announces-Date-of-Third-Quarter-Fiscal-2027-Earnings-Release-and-Webcast/default.aspx'
BLS = 'https://www.bls.gov/schedule/2026/12_sched_list.htm'
CONT = 'https://continuumeconomics.com/a/13d43c4f/preview-due-december-4-us-november-employment-non-farm-payrolls-slower-but-far-from-weak'
BLACKOUT = 'https://propdatalab.com/fomc-blackout-period-calendar-fed-speeches/'
EW = 'https://www.earningswhispers.com/calweek/20261130'
NYSE = 'https://www.nyse.com/markets/hours-calendars'

SOX = f('^SOX', 'chg')

# ── 1면 ───────────────────────────────────────────────
issue['top'] = {
 'kicker': '지금 가장 중요한 뉴스 · 보안주 급등',
 'title': f"팔로알토 {g('PANW'):+.1f}%, 크라우드스트라이크 {g('CRWD'):+.1f}%…'AI가 암호를 깼다' 소문에 보안주 급등",
 'img': f'img/{D}-top.jpg',
 'points': [
  {'t': f"팔로알토네트웍스는 {cl('PANW')}달러({won(cl('PANW'))})로 {g('PANW'):+.2f}%, 크라우드스트라이크는 {cl('CRWD')}달러({won(cl('CRWD'))})로 {g('CRWD'):+.2f}% 올랐습니다.", 'src': Y('PANW')},
  {'t': '클라우드플레어 +11.8%, 지스케일러 +8.8%, 옥타 +4.2%, 포티넷 +3.5%로 보안주가 한꺼번에 뛰었습니다.', 'src': TCC},
  {'t': "계기는 'AI가 널리 쓰이는 RSA-2048 암호를 풀었다'는 소문이었습니다. 일론 머스크가 주말에 X에서 '몇 사람한테 들었다'고 답하며 퍼졌습니다.", 'src': SUF},
  {'t': '로이터는 앤트로픽이 양자 이후 암호의 안전성에 관해 무언가를 발표할 예정이며, RSA-2048과는 관계없다고 전했습니다.', 'src': TCC},
  {'t': '스티븐스의 토드 웰러는 기존 암호에 약점이 있다면 파장이 크겠지만, 보도는 점점 양자 이후 암호 쪽을 가리킨다고 봤습니다.', 'src': LB},
 ],
 'risks': [
  {'t': '어느 연구소도 RSA 암호를 풀었다고 밝히지 않았습니다. 확인되지 않은 소문에 값이 먼저 움직였다는 지적이 많습니다.', 'src': INF},
  {'t': "컴퓨터과학자 스콧 애런슨은 '암호 해독 분야의 큰 진전이지만 지금 암호에 당장 위험은 아니다'라는 취지로 말했습니다.", 'src': SUF},
 ],
 'why': '보안 회사들은 AI가 공격을 더 쉽게 만들수록 일이 늘어난다는 기대를 받습니다. 다만 이날 급등은 확인되지 않은 소문이 불씨였으니, 앤트로픽의 실제 발표 내용과 이번 주 보안주 실적이 기대를 받쳐 주는지 봐야 합니다.',
 'watch': ['앤트로픽의 암호 관련 발표 내용', '12/1(화) 옥타 · 12/2(수) 지스케일러 실적(장 후)', f"팔로알토가 400달러({won(400)}) 위를 지키는지"],
 'src': [{'t': 'The Company Chronicle', 'u': TCC}, {'t': 'Startup Fortune', 'u': SUF}, {'t': 'The Inference', 'u': INF}, {'t': 'MarketWatch(Longbridge)', 'u': LB}, {'t': '야후 파이낸스', 'u': Y('PANW')}],
 'react': [
  {'p': '분석', 't': '확인된 것과 소문을 나눠 보면, 확인된 건 주가 움직임뿐이라는 정리', 'u': TCC},
  {'p': '분석', 't': '아무 연구소도 주장하지 않은 소문에 업종 전체가 값을 매겼다는 회의론', 'u': INF},
  {'p': '분석', 't': '소문은 비싼 값을 치를 근거로는 얇다는 경계', 'u': SUF},
  {'p': '전문가', 't': '스티븐스: 사실이면 파장이 크지만 보도는 양자 이후 암호 쪽이라 단기 영향은 작을 수 있다는 시각', 'u': LB},
  {'p': '전문가', 't': '웨드부시: 앤트로픽의 새 모델 출시 보류가 보안주에 힘을 줬다는 해석', 'u': LB},
  {'p': '전문가', 't': '암호학자 코비시: 결과는 의미 있지만 RSA와는 무관하고 비트코인에 영향은 없다는 의견', 'u': TCC},
  {'p': '회사', 't': '클라우드플레어 CTO: 업계가 AI로 빨라진 공격에 대비해 움직일 때라는 글', 'u': MS_},
  {'p': '시장', 't': '보안 지출이 늘 것이라는 기대에 보안 ETF도 4% 넘게 올랐다는 장중 분위기', 'u': MS_},
  {'p': '시장', 't': '팔로알토·크라우드스트라이크가 월요일 보안주 랠리를 이끌었다는 속보', 'u': TP},
  {'p': '분석', 't': 'AI·암호 소문과 워싱턴 이슈가 겹치며 보안주가 주목받았다는 정리', 'u': VIS_CY},
 ],
}
issue['top2'] = {
 'kicker': '두 번째 큰 뉴스 · AI 대형주 복귀',
 'title': f"알파벳 {g('GOOGL'):+.2f}%, 앤트로픽 +15.9%…나스닥 {f('^IXIC','chg'):+.2f}%로 11월 마지막 날 반등",
 'img': f'img/{D}-top2.jpg',
 'points': [
  {'t': f"알파벳(GOOGL)은 {cl('GOOGL')}달러({won(cl('GOOGL'))})로 {g('GOOGL'):+.2f}% 올랐습니다. 거래량은 3개월 평균의 두 배를 넘었습니다.", 'src': FOOL_C},
  {'t': '모틀리풀은 투자자들이 AI 관련 대형주로 다시 돌아온 흐름으로 설명했습니다. 회사의 새 발표나 공시는 따로 없었다는 정리도 있었습니다.', 'src': QQ},
  {'t': f"앤트로픽은 106.45달러({won(106.45)})로 약 15.9% 올라 상장 뒤 처음으로 100달러 위에서 마쳤습니다.", 'src': FOOL_C},
  {'t': f"나스닥 {f('^IXIC','chg'):+.2f}%, S&P 500 {f('^GSPC','chg'):+.2f}%, 다우 {f('^DJI','chg'):+.2f}%로 세 지수 모두 올랐습니다.", 'src': NBC},
 ],
 'risks': [
  {'t': '그래도 11월 한 달로는 나스닥 약 4%, S&P 500 약 3% 내렸고, 나스닥은 7개월 연속 상승이 끊겼습니다.', 'src': TIP},
  {'t': f'알파벳은 불과 닷새 전(11/25) 52주 저점 262.73달러({won(262.73)})를 찍었습니다. 투자 지출 부담과 현금흐름 걱정은 그대로라는 지적입니다.', 'src': FOOL_M},
 ],
 'why': 'AI 신용 걱정으로 크게 빠졌던 대형 기술주에 다시 돈이 들어온 날입니다. 이번 주 고용보고서와 다음 주 FOMC 전까지 이 반등이 버티는지가 연말 흐름을 가를 수 있습니다.',
 'watch': ['12/4(금) 11월 고용보고서', '12/10(목) FOMC 결정', f"알파벳이 300달러({won(300)})를 넘어서는지"],
 'src': [{'t': 'Motley Fool(마감)', 'u': FOOL_C}, {'t': 'Motley Fool(장중)', 'u': FOOL_M}, {'t': 'QuiverQuant', 'u': QQ}, {'t': 'NBC Palm Springs', 'u': NBC}, {'t': 'TipRanks', 'u': TIP}],
 'react': [
  {'p': '분석', 't': 'AI 관련 대형주로 다시 돈이 돈다는 해석', 'u': FOOL_C},
  {'p': '분석', 't': 'AI 판이 흔들려 약한 업체가 밀려나면 알파벳이 이길 수 있다는 낙관', 'u': FOOL_M},
  {'p': '분석', 't': '회사 발표 없이 AI·대형 기술주 전반 반등에 올라탔다는 정리', 'u': QQ},
  {'p': '시장', 't': '머스크가 구글이 스페이스X 컴퓨팅을 더 원한다고 말했다는 보도(미확인)', 'u': APR},
  {'p': '시장', 't': '알파벳 6% 급등의 이유를 묻는 기사가 잇따름', 'u': BZ_G},
  {'p': '분석', 't': '대형주 회전 매수로 7%대 급등했다는 속보', 'u': MYA},
  {'p': '시장', 't': f'앤트로픽이 100달러({won(100)}) 위로 올라서며 AI 거래가 되살아났다는 분위기', 'u': VIS},
  {'p': '분석', 't': '세 지수 모두 올랐지만 11월은 조정 속에 마쳤다는 신중론', 'u': TIP},
  {'p': '분석', 't': '모건스탠리 윌슨팀: 연준이 시장 걱정만큼 조이지 않을 것, 알파벳·브로드컴 같은 AI주를 담을 만하다는 시각', 'u': VIS},
 ],
}

issue['market'] = {
 'rows': [row('S&P 500', '^GSPC'), row('나스닥 종합', '^IXIC'), row('다우', '^DJI'), row('필라델피아 반도체', '^SOX'), row('러셀 2000', '^RUT')],
 'note': f"11월 마지막 거래일. 기술주가 이끌어 나스닥이 {f('^IXIC','chg'):+.2f}%로 가장 많이 올랐고, 반도체 지수도 {SOX:+.2f}%였습니다. 소비재·필수소비재는 약했습니다.",
 'src': NBC,
}
TNX_CH = round(f('^TNX', 'close') - f('^TNX', 'prev'), 2)
for x in issue['indicators']:
    if x['name'] == '미 국채 10년': x['chg'] = TNX_CH
for x in issue['gauges']:
    x['note'] = f"하루 {f('^VIX','chg'):+.1f}% · 1주 {f('^VIX','w1'):+.1f}%"

# ── 간밤 뉴스 (1면 두 건 제외) ────────────────────────
issue['news'] = [
 {'tag': '저장장치', 'img': f'img/{D}-memory.jpg', 'title': f"씨게이트 {g('STX'):+.1f}%, 웨스턴디지털 {g('WDC'):+.1f}%, 샌디스크 {g('SNDK'):+.1f}%",
  'line': f"저장장치·메모리주가 지난 금요일에 이어 또 크게 올랐습니다. 마이크론도 {g('MU'):+.1f}%였습니다. AI 데이터 저장 수요가 과소평가됐다는 증권가 분석이 이유로 꼽혔습니다.",
  'src': [{'t': 'Finexus(마감)', 'u': FX1}, {'t': '야후 파이낸스', 'u': Y('STX')}]},
 {'tag': 'AI', 'img': f'img/{D}-ant.jpg', 'title': f"앤트로픽 +15.9%, 106달러({won(106.45)})…상장 뒤 처음 100달러 위 마감",
  'line': f"공모가 83달러({won(83)})로 상장한 앤트로픽이 이틀 연속 크게 올랐습니다. 다리오 아모데이 CEO는 AI 법안에 대한 다섯 가지 원칙을 담은 글을 냈고, 다음 모델 사전 학습은 1월로 미뤄진다고 밝혔다고 전해졌습니다.",
  'src': [{'t': 'Motley Fool', 'u': FOOL_C}, {'t': 'Vista Partners', 'u': VIS}]},
 {'tag': '바이오', 'img': f'img/{D}-bio.jpg', 'title': '서밋 테라퓨틱스 약 +80%…폐암 3상에서 키트루다 조합보다 나은 결과',
  'line': '서밋의 이보네시맙+항암화학요법이 폐암 3상에서 키트루다+항암화학요법보다 병이 나빠지지 않은 기간을 4개월 늘렸다고 공시했습니다. 전체 생존 기간은 좋은 흐름만 확인된 단계입니다.',
  'src': [{'t': 'Vista Partners', 'u': VIS}]},
 {'tag': '지표', 'img': f'img/{D}-macro.jpg', 'title': f"시카고 PMI 57.4로 강세, 10년 금리 {f('^TNX','close'):.2f}%",
  'line': f"시카고 구매관리자지수가 57.4로 예상(54.2)보다 높았습니다. 10년 국채 금리는 {f('^TNX','close'):.2f}%로 {TNX_CH:+.2f}%p였습니다. 반면 룰루레몬 -6.4%, 배스앤드바디웍스 -8.7% 등 소비재는 약했습니다.",
  'src': [{'t': 'STL News', 'u': STL}, {'t': 'Finexus(마감)', 'u': FX1}, {'t': '야후 파이낸스(10년물)', 'u': Y('%5ETNX')}]},
]
for n in issue['news']:
    n['body'] = n['line']

def mv(t, nm, why):
    return {'ticker': t, 'name': nm, 'close': N(cl(t), Y(t), CLOSE), 'chg_pct': N(g(t), Y(t), CLOSE), 'won': won(cl(t)), 'why': why}
issue['movers'] = [mv('STX', '씨게이트', '저장장치 이틀째 급등'), mv('WDC', '웨스턴디지털', '저장장치 급등'), mv('PANW', '팔로알토', '암호 해독 소문에 보안주 급등'),
                   mv('CRWD', '크라우드스트라이크', '보안주 급등'), mv('GOOGL', '알파벳', 'AI 대형주로 회전'), mv('QCOM', '퀄컴', '상위 100개 중 최대 하락')]

# ── 일정 ────────────────────────────────────────────
issue['schedule'] = [
 {'kst': '12/2(수) 00:00', 'type': '지표', 'name': '11월 ISM 제조업 · 10월 JOLTS 구인', 'star': 3, 'why': '연준이 말을 아끼는 기간이라 지표 하나하나가 더 크게 읽힙니다.', 'src': STL},
 {'kst': '12/1(화)~12/2(수)', 'type': '의회', 'name': '황 엔비디아 CEO 하원 비공개 면담', 'star': 4, 'why': '복귀 뒤 첫 의회 일정입니다.', 'src': FORBES_HU},
 {'kst': '12/2(수) 06:00~', 'type': '실적', 'name': '마벨 · 옥타 · 몽고DB 실적 (장 후)', 'star': 3, 'why': 'AI 맞춤 칩 주문과 보안 수요를 봅니다.', 'src': MRVL_IR},
 {'kst': '12/3(목) 06:00~', 'type': '실적', 'name': '세일즈포스 · 스노우플레이크 · 지스케일러 실적 (장 후)', 'star': 3, 'why': 'AI가 소프트웨어 매출을 키우는지 가늠합니다.', 'src': CRM_IR},
 {'kst': '12/3(목) 밤~', 'type': '의회', 'name': '황 CEO 상원 은행위 공개 청문회', 'star': 4, 'why': '수출 통제가 쟁점입니다.', 'src': TECHT},
 {'kst': '12/4(금) 22:30', 'type': '지표', 'name': '11월 고용보고서', 'star': 5, 'why': '예상: 일자리 +9.5만 개, 실업률 4.1%(컨티뉴엄 이코노믹스).', 'src': CONT},
 {'kst': '12/10(목) 04:00', 'type': '연준', 'name': '12월 FOMC 결정 · 점도표', 'star': 5, 'why': '0.25%p 인상 여부와 내년 경로가 관건입니다.', 'src': BLACKOUT},
]
issue['schedule_note'] = '시각은 한국 시간이며 발표 기관·회사 일정에 따라 바뀔 수 있습니다.'
issue['calendar'] = {
 'today': D,
 'days': [
  {'d': '2026-11-25', 'ev': [{'k': '급락', 't': '장중 반도체 -8% → -0.7%'}]},
  {'d': '2026-11-26', 'ev': [{'k': '휴장', 't': '추수감사절 휴장'}]},
  {'d': '2026-11-27', 'ev': [{'k': '급등', 't': '반도체 · 샌디스크 급등'}, {'k': '단축', 't': '조기 폐장'}]},
  {'d': '2026-11-30', 'ev': [{'k': '급등', 't': f"보안주 · 팔로알토 {g('PANW'):+.0f}%", 'hl': True}, {'k': '급등', 't': f"알파벳 {g('GOOGL'):+.1f}%"}]},
  {'d': '2026-12-01', 'ev': [{'k': '의회', 't': '황 하원 비공개 면담', 'hl': True}, {'k': '지표', 't': 'ISM 제조업·JOLTS'}, {'k': '실적', 't': '마벨·옥타', 'when': '장 후'}]},
  {'d': '2026-12-02', 'ev': [{'k': '실적', 't': '세일즈포스·스노우플레이크·지스케일러', 'when': '장 후'}]},
  {'d': '2026-12-03', 'ev': [{'k': '의회', 't': '황 상원 공개 청문회', 'hl': True}]},
  {'d': '2026-12-04', 'ev': [{'k': '지표', 't': '11월 고용보고서', 'hl': True}]},
  {'d': '2026-12-09', 'ev': [{'k': '연준', 't': 'FOMC 결정', 'hl': True}]},
 ],
 'src': [{'t': 'NYSE 휴장일', 'u': NYSE}, {'t': 'BLS 12월 일정', 'u': BLS}, {'t': 'Forbes(황 의회)', 'u': FORBES_HU}, {'t': 'Earnings Whispers', 'u': EW}, {'t': 'JournalArta(이번 주 실적)', 'u': JA}]}
issue['earnings'] = [
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '마벨', 'ticker': 'MRVL', 'done': False},
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '옥타', 'ticker': 'OKTA', 'done': False},
 {'date': '12/1(화)', 'time': '장 마감 후', 'company': '몽고DB', 'ticker': 'MDB', 'done': False},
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
CH = {'^IXIC': (f"{f('^IXIC','chg'):+.2f}%, 20일선 바로 아래까지", ch3('^IXIC', '나스닥')),
      '^GSPC': (f"{f('^GSPC','chg'):+.2f}%, 200일선 근처 공방", ch3('^GSPC', 'S&P 500')),
      'SOXX': (f"{f('SOXX','chg'):+.2f}%, 이틀째 반등", ch3('SOXX', '반도체 ETF', '달러'))}
for c in issue['charts']:
    if c['sym'] in CH: c['headline'], c['an'] = CH[c['sym']]
issue['chart_summary'] = (f"나스닥은 20일선({m('^IXIC','ma20'):,.0f})을 **{pct(f('^IXIC','close'), m('^IXIC','ma20')):+.1f}%** 차이로 바짝 따라붙었습니다. "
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
 'h': f"100개 중 {ups}개 상승 — 보안·저장장치·알파벳이 끌어올린 날",
 't': (f"상위 100개 중 {ups}개가 올랐습니다. 가장 크게 오른 곳은 씨게이트({gt('STX'):+}%)·팔로알토({gt('PANW'):+}%)·웨스턴디지털({gt('WDC'):+}%)·크라우드스트라이크({gt('CRWD'):+}%)·알파벳({gt('GOOGL'):+}%)였습니다. "
       f"반대로 퀄컴({gt('QCOM'):+}%)·TJX({gt('TJX'):+}%)가 가장 크게 내렸습니다. 업종 가중 평균: {SWTXT}."),
 'src': [{'t': 'slickcharts', 'u': 'https://www.slickcharts.com/sp500'}, {'t': 'Finexus', 'u': FX1}]}

# 롱숏·증권사 의견: 이번 호는 1면 반응에 실제 발언(스티븐스·웨드부시·모건스탠리)을 담고 칸은 숨긴다
issue.pop('street', None)

# ── 내 종목 ─────────────────────────────────────────
WHY = {'NVDA': '반도체 반등 속 소폭 상승', 'MU': '메모리 이틀째 반등', 'SNDK': '저장장치·메모리 동반 상승', 'SNXX': '샌디스크 상승을 2배로',
       'SOXL': '반도체 지수 상승을 3배로', 'SOXX': '반도체 이틀째 반등', 'AMD': '반도체 소폭 상승', 'QQQ': '나스닥100 반등', 'TQQQ': '나스닥100 상승을 3배로',
       'TSLA': '스페이스X 합병 임박 보도', 'STX': '저장장치 급등', 'WDC': '저장장치 급등', 'INTC': '반도체 반등', 'ARM': '보합권'}
REASON = {'SNDK': f"씨게이트·웨스턴디지털이 10% 넘게 오른 날 {g('SNDK'):+.1f}% 함께 올랐습니다. 저장장치 수요 기대가 이어졌습니다.",
          'NVDA': f"{g('NVDA'):+.2f}%. 황 CEO의 워싱턴 일정(12/1 하원 비공개 · 12/3 상원 청문회)을 앞두고 있습니다.",
          'TSLA': f"{g('TSLA'):+.2f}%. 스페이스X와의 합병이 연말 전 마무리될 수 있다는 월스트리트저널 보도가 있었습니다."}
TN = {'SNDK': {'y': [('저장장치 이틀째 급등(Finexus)', FX1)], 't': []},
      'NVDA': {'y': [], 't': [('12/1 하원 비공개 면담 · 12/3 상원 공개 청문회', FORBES_HU)]},
      'TSLA': {'y': [('스페이스X 합병 임박 보도(TipRanks)', TIP)], 't': []}}
for q in issue['quotes']['list']:
    t = q['t']
    q['why'] = WHY.get(t, '')
    n = TN.get(t, {'y': [], 't': []}); q['news'] = {'y': [{'t': a, 'u': b} for a, b in n['y']], 't': [{'t': a, 'u': b} for a, b in n['t']]}
    q['ai'] = (REASON[t] + ' ' if t in REASON else '') + ns['ns']['auto_ai'](q)
    q['h'] = ns['ns']['auto_h'](q)
issue['quotes']['asof'] = CLOSE
issue['quotes']['default'] = ['SNDK']
issue['jintari']['asof'] = f"2026-11-30 장 종료 가격 · 카드 내용은 {json.load(open('data/jintari_latest.json', encoding='utf-8'))['time']} KST 판"

issue['site_v'] = 11
issue['disclaimer'] = '투자 권유가 아니며, 투자 판단과 책임은 본인에게 있습니다. 시세는 CNBC 일봉(11/30 종가) 기준이며, 그 밖의 내용은 보도된 내용을 옮긴 것입니다. 원화는 1달러 약 1,325원 기준 대략값입니다.'
issue.pop('lead', None); issue['lead'] = ''
json.dump(issue, open(f"drafts/{issue['date']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', issue['date'], issue['no'], issue.get('session'))
