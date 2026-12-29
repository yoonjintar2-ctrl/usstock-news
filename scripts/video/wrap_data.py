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
json.dump(out, open(f'{R}/data/wrap.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
