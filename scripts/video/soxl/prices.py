"""SOXL 올인 계산용 시세: SOXL·SOXX·SOXS·TQQQ·QQQ 전체 일봉(분할 반영, 배당 미반영 종가 + 배당 반영 종가)과 원/달러 → data/soxl/*.csv"""
import os, yfinance as yf
O = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'soxl'); os.makedirs(O, exist_ok=True)
for t in ['SOXL', 'SOXX', 'SOXS', 'TQQQ', 'QQQ', 'KRW=X']:
    d = yf.Ticker(t).history(period='max', auto_adjust=False)
    if len(d) < 200: print('!!', t, len(d)); continue
    d.index = d.index.strftime('%Y-%m-%d')
    d[['Open', 'High', 'Low', 'Close', 'Adj Close']].round(5).to_csv(os.path.join(O, t.replace('=X', '') + '.csv'), index_label='Date')
    print(t, d.index[0], '~', d.index[-1], len(d), round(float(d['Close'].iloc[-1]), 2))
