"""간밤 '주가에 얼마나 영향을 줬나' 순위표 — 월가 늬우스 주제 고르기용
python3 rank.py [week] → 지수·자산 등락 + 종목별 영향력(S&P500 비중 x 등락률 = 지수를 몇 %p 움직였나, 시총 증감 추정)과 급등락 목록
비중은 data/sp500_top100.txt(티커,비중%,등락%,이름), 나머지는 data/tm_daily.json·summary.txt·market_meta.json"""
import datetime as dt, json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data')
R = lambda f: open(os.path.join(D, f), encoding='utf-8').read()
meta = json.loads(R('market_meta.json')); print('기준 거래일', meta['last_session'], '· 수집', meta['fetched_utc'], 'UTC')
print('\n[지수·자산]')
for l in R('summary.txt').splitlines()[1:]:
    if '|' not in l: continue
    k, q = l.split('|', 1); q = q.split(',')
    if len(q) > 4 and q[0][:1] == '2': print(f'  {k:8s} {q[0]} 종가 {q[1]} ({q[3]}%)')
rows = []
for x in R('sp500_top100.txt').replace('\n', '').split(';'):
    q = x.split(',', 3)
    if len(q) == 4: rows.append((float(q[1]) * float(q[2]) / 100, q[0], float(q[1]), float(q[2]), q[3]))
rows.sort(key=lambda r: -abs(r[0]))
print('\n[지수를 많이 움직인 종목] 영향력 = 비중 x 등락률')
for c, t, w, g, n in rows[:12]: print(f'  {t:6s} {g:+6.2f}%  비중 {w:.2f}%  지수 {c:+.3f}%p  {n[:34]}')
td = json.loads(R('tm_daily.json')); mv = sorted(((v[5], k, v[4], v[0]) for k, v in td.items() if v[5] is not None and v[0] == meta['last_session']), key=lambda r: -abs(r[0]))
print('\n[하루 등락 큰 종목]')
for g, t, c, d in mv[:15]: print(f'  {t:6s} {g:+6.2f}%  종가 {c}')

if 'week' in sys.argv:
    # 한 주 결산용: 최근 5거래일 등락률(w1) x 비중
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from day import opened
    L = dt.date.fromisoformat(meta['last_session']); n = sum(opened(L - dt.timedelta(i)) for i in range(L.weekday() + 1)); W = {t: w for _, t, w, _, _ in rows}
    wk = sorted(((W[k] * v[8] / 100, k, v[8], W[k]) for k, v in td.items() if k in W and v[8] is not None), key=lambda r: -abs(r[0]))
    print(f'\n[최근 5거래일 영향력] 비중 x 5거래일 등락률 (이번 주 거래일은 {n}일)')
    if n != 5: print('  !! 5거래일과 이번 주가 다름 — 순위 후보로만 쓰고, 화면·대본의 주간 등락률은 지난주 마지막 종가 대비로 웹에서 두 곳 확인')
    for c, t, g, w in wk[:12]: print(f'  {t:6s} {g:+6.1f}%  비중 {w:.2f}%  지수 {c:+.3f}%p')
