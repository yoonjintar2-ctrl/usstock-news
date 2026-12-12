"""채널 성적 '허수' 거르기용 시장 맥락(12/12 발행인: 시장 전체 이슈로 트래픽이 늘었을 뿐인데 우리 영상이 잘된 줄 알면 안 된다).

data/yt_ctx.json = {"made":…, "px": {날짜: {티커: 등락%}}, "trends": {날짜: {검색어: 0~100}}, "notes": [실패 사유]}
- px: 나스닥·S&P·반도체 ETF·VIX·샌디스크·마이크론 일간 등락률(야후, 미국 날짜)
- trends: 구글 트렌드 한국 일별 관심도(미국주식·나스닥·샌디스크·엔비디아) — 시장 전체 관심의 대리 지표
실패해도 다른 쪽은 남긴다.
"""
import datetime as dt, json, os, sys
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'yt_ctx.json')
res = {'made': dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), 'px': {}, 'trends': {}, 'notes': []}
try:
    import yfinance as yf
    T = {'^IXIC': '나스닥', 'QQQ': '나스닥100', '^GSPC': 'S&P500', 'SOXX': '반도체', '^VIX': 'VIX', 'SNDK': '샌디스크', 'MU': '마이크론'}
    df = yf.download(list(T), period='45d', interval='1d', progress=False, auto_adjust=False)['Close']
    ch = df.pct_change() * 100
    for idx, row in ch.dropna(how='all').iterrows():
        d = idx.strftime('%Y-%m-%d')
        res['px'][d] = {T[k]: round(float(v), 2) for k, v in row.items() if v == v}
        res['px'][d]['VIX값'] = round(float(df.loc[idx, '^VIX']), 1) if df.loc[idx, '^VIX'] == df.loc[idx, '^VIX'] else None
except Exception as e:
    res['notes'].append(f'시세 실패: {e}'[:200])
try:
    from pytrends.request import TrendReq
    tr = TrendReq(hl='ko-KR', tz=-540, timeout=(10, 30))
    import time
    for k in ['미국주식', '나스닥', '샌디스크', '마이크론', '엔비디아']:   # 검색어마다 따로 — 각자 최고치 100 기준이라 날짜별 '튐'이 잘 보임
        try:
            tr.build_payload([k], timeframe='today 1-m', geo='KR')
            for idx, row in tr.interest_over_time().iterrows():
                res['trends'].setdefault(idx.strftime('%Y-%m-%d'), {})[k] = int(row[k])
        except Exception as e:
            res['notes'].append(f'트렌드 {k} 실패: {e}'[:120])
        time.sleep(2)
except Exception as e:
    res['notes'].append(f'구글 트렌드 실패: {e}'[:200])
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('맥락:', len(res['px']), '일 시세 ·', len(res['trends']), '일 트렌드', res['notes'])
