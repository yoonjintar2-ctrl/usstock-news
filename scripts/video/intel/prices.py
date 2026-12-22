"""인텔 올인 계산용 시세: 인텔·경쟁사·반도체 ETF 일봉(종가 + 배당 반영 종가)과 원/달러 → data/intel/*.csv"""
import os, yfinance as yf
O = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'intel'); os.makedirs(O, exist_ok=True)
for t in ['INTC', 'AMD', 'NVDA', 'TSM', 'SOXX', 'KRW=X']:
    d = yf.Ticker(t).history(period='max', auto_adjust=False)
    if len(d) < 200: print('!!', t, len(d)); continue
    d.index = d.index.strftime('%Y-%m-%d')
    d[['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']].round(5).to_csv(os.path.join(O, t.replace('=X', '') + '.csv'), index_label='Date')
    print(t, d.index[0], '~', d.index[-1], len(d), round(float(d['Close'].iloc[-1]), 2))
