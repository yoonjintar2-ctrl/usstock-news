#!/usr/bin/env python3
"""마감 숫자판 재료 + 빠뜨리면 안 되는 신호. python3 scripts/video/wrap_data.py → data/wrap.json (12/30)"""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
L = open(f'{R}/data/summary.txt').read().strip().split('\n'); H = L[0].split('|')[1].split(',')
D = {}
for l in L[1:]:
    k, v = l.split('|'); D[k] = dict(zip(H, v.split(',')))
f = lambda k, c: float(D[k][c]) if k in D and D[k].get(c) else None
last = D['^GSPC']['date']; out = dict(session=last, index=[], macro=[], signals=[], missing=[])
def row(name, k, kind):
    if k not in D or D[k]['date'] < last: out['missing'].append(name); return None
    c, p = f(k, 'close'), f(k, 'prev')
    if f(k, 'high') == f(k, 'low'): out['missing'].append(name + '(기사로 확인)'); return None   # 월물이 바뀐 날 등 봉이 깨진 값
    if kind == 'bp':
        g = f(k, 'chg') / 100; return [name, f'{c:.2f}%', f'{(c - c / (1 + g)) * 100:+.1f}bp']   # 변화율에서 되계산(소수 둘째 자리 반올림 오차 피함)
    return [name, f'{c:,.2f}', f'{(c / p - 1) * 100:+.2f}%']
for n, k in (('S&P 500', '^GSPC'), ('다우', '^DJI'), ('나스닥', '^IXIC'), ('나스닥 100', '^NDX'), ('러셀 2000', '^RUT'), ('반도체 지수', '^SOX')):
    r = row(n, k, 'pct'); out['index'] += [r] if r else []
for n, k, t in (('미국 2년 금리', 'US2Y', 'bp'), ('미국 10년 금리', '^TNX', 'bp'), ('달러 지수', 'DX-Y.NYB', 'pct'), ('금', 'GC=F', 'pct'), ('WTI 유가', 'CL=F', 'pct'), ('천연가스', 'NG=F', 'pct')):
    r = row(n, k, t); out['macro'] += [r] if r else []
for n, k in (('S&P 500', '^GSPC'), ('다우', '^DJI'), ('나스닥', '^IXIC'), ('반도체 지수', '^SOX')):
    a, b, pa, pb, c, p = (f(k, x) for x in ('ma50', 'ma200', 'ma50p', 'ma200p', 'close', 'prev'))
    if None in (a, b, pa, pb): continue
    if a < b and pa >= pb: out['signals'].append(dict(key='데드크로스', name=n, text=f'{n} 데드크로스 — 50일선 {a:,.0f} 이 200일선 {b:,.0f} 아래로'))
    if a > b and pa <= pb: out['signals'].append(dict(key='골든크로스', name=n, text=f'{n} 골든크로스 — 50일선이 200일선 위로'))
    if (c < b) != (p < pb): out['signals'].append(dict(key='200일', name=n, text=f"{n} 200일선 {'아래로 내려감' if c < b else '위로 올라섬'}"))
    if c >= f(k, 'hi52') * .9995: out['signals'].append(dict(key='1년', name=n, text=f'{n} 1년 새 가장 높음'))
# 1/1: 기간 기록 — 며칠째·이번 주·이번 달(몇 달째)·올해. 연말 결산을 장중 기사 숫자로 쓴 사고 뒤 우리 종가로 직접 계산한다
BASE = {'2026': {'^GSPC': 6845.50, '^DJI': 48063.29, '^IXIC': 23241.99}, '2027': {'^GSPC': 7265.61, '^DJI': 49520.78, '^IXIC': 24493.17, '^RUT': 2621.44, '^SOX': 9339.92, '^NDX': 27264.36}}   # 전해 마지막 종가. 해가 바뀌면 추가
RS = {l.split('|')[0]: l.split('|') for l in open(f'{R}/data/raw_series.txt').read().strip().split('\n')}; MD = RS['D'][1].split(); out['period'] = []
for n, k in (('S&P 500', '^GSPC'), ('다우', '^DJI'), ('나스닥', '^IXIC'), ('러셀 2000', '^RUT'), ('반도체 지수', '^SOX'), ('미국 10년 금리', '^TNX'), ('마이크론', 'MU'), ('샌디스크', 'SNDK'), ('엔비디아', 'NVDA'), ('금', 'GC=F'), ('WTI 유가', 'CL=F')):
    if k not in RS or k not in D or D[k]['date'] < last: continue
    try: C = [float(x) for x in RS[k][1].split()]
    except ValueError: continue
    if len(C) != len(MD) or MD[-1] != last[5:7] + last[8:10]: continue
    z = round(C[-1] / f(k, 'close')); z = z if z in (10, 100) else 1; C = [x / z for x in C]   # 지수에 따라 10배·100배로 저장돼 있음
    C[-1] = f(k, 'close'); sg = lambda a, b: (a > b) - (a < b); s = sg(C[-1], C[-2]); i = len(C) - 1; d = 0
    while i > 0 and s and sg(C[i], C[i - 1]) == s: d += 1; i -= 1
    E = [j for j in range(len(C)) if j == len(C) - 1 or MD[j][:2] != MD[j + 1][:2]]; M = [C[j] for j in E]; ms = sg(M[-1], M[-2]); q = len(M) - 1; m = 0
    while q > 0 and ms and sg(M[q], M[q - 1]) == ms: m += 1; q -= 1
    y = BASE.get(last[:4], {}).get(k); pc = lambda a, b: f'{(a / b - 1) * 100:+.1f}%'
    o = dict(name=n, 연속=f"{d}거래일째 {'오름' if s > 0 else '내림'}", 이번달=f"{pc(M[-1], M[-2])} ({m}달째 {'오름' if ms > 0 else '내림'})" if k != '^TNX' else f"{m}달째 {'오름' if ms > 0 else '내림'}")
    if y: o['올해'] = pc(C[-1], y)
    out['period'].append(o)
json.dump(out, open(f'{R}/data/wrap.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
