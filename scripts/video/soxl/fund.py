"""AI 100만원 굴리기 — 가상 계좌 (2026-12-23 시작, 원금 100만 원)  — 실제 돈·실제 주문 없음
  python3 fund.py prices                    후보 종목 일봉 받기(Actions 에서만, yfinance) → data/fund/T.csv
  python3 fund.py decide 결정.json           다음 미국 정규장 시초가에 체결할 목표 비중을 기록(장 열리기 전에만)
  python3 fund.py settle                    기록된 결정을 시초가로 체결하고 종가로 평가 → ledger.json, 화면용 요약 출력
  python3 fund.py show                      현재 상태
규칙: 매수만(하락 베팅은 인버스 ETF), 최대 3종목, 한 종목 최대 60%, 3배 상품 합계 최대 50%, 빌린 돈 없음, 소수점 매수 가능.
비용: 사고팔 때마다 거래액의 0.15%(수수료·환전·미끄러짐). 배당은 세금 15% 떼고 현금. 양도세는 빼고 계산. 환율은 그날 KRW 종가.
비교: 같은 날 같은 시초가에 100만 원으로 SPY 를 사서 가만히 둔 계좌."""
import json, os, sys, csv, datetime as dt
from zoneinfo import ZoneInfo
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); D = os.path.join(R, 'data', 'fund'); L = os.environ.get('FUND_LEDGER') or os.path.join(R, 'video', 'soxl', 'fund', 'ledger.json')
START, FEE, NY = 1_000_000, 0.0015, ZoneInfo('America/New_York')
LEV3 = {'SOXL', 'SOXS', 'TQQQ', 'SQQQ', 'UPRO', 'SPXU'}
UNI = dict(SPY='S&P500 ETF', QQQ='나스닥100 ETF', SOXX='반도체 ETF', TQQQ='나스닥 3배', SQQQ='나스닥 하락 3배', SOXL='반도체 3배', SOXS='반도체 하락 3배', UPRO='S&P500 3배', SPXU='S&P500 하락 3배',
    PSQ='나스닥 하락 1배', SH='S&P500 하락 1배', NVDA='엔비디아', AMD='AMD', AVGO='브로드컴', MU='마이크론', SNDK='샌디스크', INTC='인텔', TSM='TSMC', AAPL='애플', MSFT='마이크로소프트', GOOGL='구글', AMZN='아마존',
    META='메타', TSLA='테슬라', PLTR='팔란티어', NFLX='넷플릭스', COIN='코인베이스', LLY='일라이릴리', COST='코스트코', JPM='JP모건', XOM='엑손모빌', GLD='금 ETF', TLT='미국 장기채 ETF')
def load(): return json.load(open(L, encoding='utf-8')) if os.path.exists(L) else dict(start=START, cash=float(START), hold={}, bench=None, pending=None, days=[], decisions=[])
def save(s): os.makedirs(os.path.dirname(L), exist_ok=True); json.dump(s, open(L, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def px(t): return {r['Date']: {k: float(r[k] or 0) for k in ('Open', 'High', 'Low', 'Close', 'Dividends', 'Splits')} for r in csv.DictReader(open(f'{D}/{t}.csv'))}
def fx(d):
    k = px('KRW'); return k[max(x for x in k if x <= d)]['Close']
def check(w):
    bad = [t for t in w if t not in UNI]
    if bad: sys.exit(f'후보에 없는 종목 {bad}')
    if any(v <= 0 for v in w.values()) or sum(w.values()) > 1.0001: sys.exit('비중 합계는 0~100%')
    if len(w) > 3: sys.exit('최대 3종목')
    if max(w.values(), default=0) > .6001: sys.exit('한 종목 최대 60%')
    if sum(v for t, v in w.items() if t in LEV3) > .5001: sys.exit('3배 상품 합계 최대 50%')
def decide(f):
    s = load(); c = json.load(open(f, encoding='utf-8')); w = {k: float(v) for k, v in c['target'].items()}; check(w); now = dt.datetime.now(NY); d = now.date()
    if s['pending']: sys.exit('이미 체결을 기다리는 결정이 있음 — settle 먼저')
    if now.time() >= dt.time(9, 25): d += dt.timedelta(1)                # 장이 열렸으면(또는 직전이면) 다음 거래일 시초가
    s['pending'] = dict(target=w, stance=c['stance'], reason=c['reason'], decided=dt.datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds'), earliest=str(d)); save(s); print('기록', s['pending'])
def value(s, d, k='Close'):
    r = fx(d); return s['cash'] + sum(q * px(t)[d][k] * r for t, q in s['hold'].items())
def settle():
    s = load(); cal = sorted(px('SPY')); last = s['days'][-1]['date'] if s['days'] else None; done = 0
    for d in cal:
        p = s['pending']
        if last and d <= last: continue
        if not s['days'] and (not p or d < p['earliest']): continue
        need = set(s['hold']) | (set(p['target']) if p and d >= p['earliest'] else set())
        miss = [t for t in need if d not in px(t)]
        if miss: sys.exit(f'{d} 시세 없음 {miss} — prices 를 다시 받아야 함')
        r = fx(d); prev = s['days'][-1]['value'] if s['days'] else START; before = {t: round(q * px(t)[d]['Open'] * r) for t, q in s['hold'].items()}
        for t in list(s['hold']):
            a = px(t)[d]
            if a['Splits']: s['hold'][t] *= a['Splits']
            if a['Dividends']: s['cash'] += s['hold'][t] * a['Dividends'] * .85 * r
        trades = []; cost = 0
        if p and d >= p['earliest']:
            V = value(s, d, 'Open'); w = p['target']; cur = {t: q * px(t)[d]['Open'] * r for t, q in s['hold'].items()}
            for _ in range(20): cost = FEE * sum(abs((V - cost) * w.get(t, 0) - cur.get(t, 0)) for t in set(w) | set(cur))    # 비용을 낸 뒤 비중이 맞게
            for t in sorted(set(w) | set(cur)):
                diff = (V - cost) * w.get(t, 0) - cur.get(t, 0)
                if abs(diff) < 1: continue
                trades.append(dict(t=t, side='매수' if diff > 0 else '매도', krw=round(abs(diff)), usd=px(t)[d]['Open']))
            s['hold'] = {t: (V - cost) * x / (px(t)[d]['Open'] * r) for t, x in w.items()}; s['cash'] = (V - cost) * (1 - sum(w.values()))
            s['decisions'].append({**p, 'filled': d}); s['pending'] = None
        if not s['bench']: s['bench'] = START * (1 - FEE) / (px('SPY')[d]['Open'] * r)
        v = value(s, d); a = px('SPY')[d]
        if a['Dividends'] and s['days']: s['bench'] *= 1 + a['Dividends'] * .85 / a['Close']
        b = s['bench'] * a['Close'] * r; h = {}
        for t, q in s['hold'].items():
            o = [x for x in cal if x < d]; pc = px(t)[o[-1]]['Close'] if o and o[-1] in px(t) else px(t)[d]['Open']
            h[t] = dict(name=UNI[t], krw=round(q * px(t)[d]['Close'] * r), weight=round(q * px(t)[d]['Close'] * r / v * 100, 1), day=round((px(t)[d]['Close'] / pc - 1) * 100, 1), from_open=round((px(t)[d]['Close'] / px(t)[d]['Open'] - 1) * 100, 1), usd=px(t)[d]['Close'])
        s['days'].append(dict(n=len(s['days']) + 1, date=d, value=round(v), ret=round((v / START - 1) * 100, 2), day_ret=round((v / prev - 1) * 100, 2), bench=round(b), bench_ret=round((b / START - 1) * 100, 2), cash=round(s['cash']), hold=h, trades=trades, cost=round(cost), fx=r)); done += 1
    save(s); print('정산', done, '일'); show(s)
def show(s=None):
    s = s or load(); print(json.dumps(dict(last=s['days'][-1] if s['days'] else None, pending=s['pending'], 최고=max((x['value'] for x in s['days']), default=START), 최저=min((x['value'] for x in s['days']), default=START)), ensure_ascii=False, indent=1))
def prices():
    import yfinance as yf, pandas as pd
    os.makedirs(D, exist_ok=True)
    for t in ['KRW'] + list(UNI):
        T = yf.Ticker('KRW=X' if t == 'KRW' else t); h = T.history(period='7mo', auto_adjust=False)
        if len(h) < 20: print('!! 부족', t, len(h)); continue
        h.index = h.index.strftime('%Y-%m-%d'); h = h.rename(columns={'Stock Splits': 'Splits'})
        now = dt.datetime.now(NY)
        if t != 'KRW' and now.time() < dt.time(16, 5) and str(now.date()) in h.index: h = h.drop(str(now.date()))     # 장중 미완성 봉은 버린다
        if t != 'KRW' and len(h) and h['Close'].isna().iloc[-1]:                       # 장 시작 전엔 야후가 어제 종가를 비워 준다 → 정규장 마지막 가격으로 채움
            m = T.history_metadata; q = m['regularMarketTime']; ts = q.to_pydatetime().astimezone(NY) if hasattr(q, 'to_pydatetime') else dt.datetime.fromtimestamp(q, NY)
            if str(ts.date()) == h.index[-1] and ts.time() >= dt.time(12, 59): h.loc[h.index[-1], 'Close'] = m['regularMarketPrice']
        for c in ('Dividends', 'Splits'):
            if c not in h: h[c] = 0
        h = h[['Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Splits']].dropna(subset=['Close']).round(6); f = f'{D}/{t}.csv'
        if os.path.exists(f):                                                          # 야후가 가운데 하루를 빼먹고 줄 때가 있다(2026-12-22) → 전에 받아 둔 날은 살린다(그 뒤 주식분할이 있으면 제외)
            o = pd.read_csv(f, index_col='Date'); o = o[(o.index > h.index[0]) & (o.index < h.index[-1]) & ~o.index.isin(h.index)]; sp = h.index[h['Splits'] != 0]
            o = o[[not any(x > d for x in sp) for d in o.index]] if len(o) else o
            if len(o): print('빠진 날 되살림', t, list(o.index)); h = pd.concat([h, o]).sort_index()
        h.to_csv(f, index_label='Date'); print(t, h.index[-1], round(h['Close'].iloc[-1], 2))
if __name__ == '__main__': dict(prices=prices, settle=settle, show=show).get(sys.argv[1], lambda: decide(sys.argv[2]))()
