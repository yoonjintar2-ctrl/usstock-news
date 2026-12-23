"""하루치 영상 대본 뼈대: 장부(ledger.json)의 숫자로 화면·내레이션 숫자를 채운다. 이유 문장은 결정 파일의 say 를 쓴다.
python3 fund_spec.py D  → video/soxl/D-a.json   (D = 한국 공개일)
결정 파일 video/soxl/fund/decisions/D.json: {target, stance, reason[], wrong_if, sources[], say:{why_result, why_result_cards[[제목,내용]…], why_change, why_change_cards[…], outro}}"""
import json, sys, os, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import fund as F, ko_read as K
R = F.R; D = sys.argv[1]; s = F.load(); c = json.load(open(f'{R}/video/soxl/fund/decisions/{D}.json', encoding='utf-8')); say = c['say']
LET = dict(AMD='에이엠디', TSMC='티에스엠씨', JP모건='제이피모건'); rd = lambda n: ' '.join({'ETF': '이티에프', 'S&P500': '에스앤피 오백', '3배': '세 배', '1배': '한 배', **LET}.get(w, w) for w in n.replace('나스닥100', '나스닥 백').split())
def pct(v, d=1): return ('+' if v > 0 else '-' if v < 0 else '') + f'{abs(v):.{d}f}%'
def spct(v, d=1):
    a = f'{abs(v):.{d}f}'.rstrip('0').rstrip('.') or '0'; return ('플러스 ' if v > 0 else '마이너스 ' if v < 0 else '') + K.num(a).strip() + ' 퍼센트'
def won(v): return f'{v:,}원'
def swon(v):                                        # 만 원 아래는 천 원까지만 읽는다(화면에는 정확한 금액)
    m, r = divmod(round(v / 1000), 10); return (K.sino(m) + '만' if m else '') + (f' {"" if r == 1 else K.sino(r)}천' if r else '') + ' 원'
L = s['days'][-1] if s['days'] else None; n = L['n'] if L else 0; val = L['value'] if L else F.START; ret = L['ret'] if L else 0.0; b = L['bench_ret'] if L else 0.0
old = {t: h['weight'] for t, h in (L['hold'] if L else {}).items()}; new = {t: round(w * 100) for t, w in c['target'].items()}; nm = F.UNI
day = f'{n}일차' if n else '시작'
sc = []
head = dict(value=val, **{'from': F.START}, label=f'AI 모의투자 · {day} 잔고', retText=(pct(ret) if n else '오늘 시작'), up=ret >= 0)
line0 = [f'AI 모의투자 {day}\n{{{pct(ret)}}}', f'백만 원으로 시작한 에이아이 모의투자, {K.sino(n)}일차 수익률은 {spct(ret)}예요.'] if n else ['AI 모의투자 시작\n{100만 원}', '에이아이한테 백만 원을 맡기는 모의투자, 오늘 시작해요.']
sc.append(dict(type='stage', big='100만 원으로 시작', small='100만 원으로 시작한 AI 모의투자', score=head, gest=['cheer' if ret > 0 else 'wave' if ret == 0 else 'sad'], lines=[line0]))
if n:
    rows = [[h['name'], f"{h['weight']:.0f}%", f"{won(h['krw'])} · 간밤 {pct(h['day'])}"] for t, h in sorted(L['hold'].items(), key=lambda x: -x[1]['krw'])] + ([['현금', f"{L['cash'] / val * 100:.0f}%", won(L['cash']), 'cash']] if L['cash'] > val * .005 else [])
    H = sorted(L['hold'].values(), key=lambda h: -h['day']); g = lambda w: '이' if (ord(w[-1]) - 0xAC00) % 28 else '가'
    hs = '전부 현금이라 그대로였고' if not H else f"간밤엔 {rd(H[0]['name'])}{g(rd(H[0]['name']))} {spct(H[0]['day'])}" + (f", {rd(H[-1]['name'])}{g(rd(H[-1]['name']))} {spct(H[-1]['day'])}" if len(H) > 1 else '')
    sc.append(dict(type='react', mode='hold', small=f"{int(L['date'][5:7])}/{int(L['date'][8:])} 미국장 마감 기준", big='지금 보유 종목', cards=rows[:4], lines=[[f"하루 {pct(L['day_ret'])}", f"{hs}. 지금 잔고는 {swon(val)}이에요."]]))
    if say.get('why_result'): sc.append(dict(type='react', small='간밤 성적의 이유', big=say.get('why_result_big', '왜 이렇게 됐나'), cards=say['why_result_cards'][:3], lines=[[say.get('why_result_key', '{이유}'), say['why_result']]]))
mv = []
for t in sorted(set(old) | set(new), key=lambda t: -new.get(t, 0)):
    a, z = old.get(t, 0), new.get(t, 0)
    if abs(z - a) < 2 and a: continue
    mv.append([nm[t], f'{a:.0f}%', f'{z:.0f}%', 'up' if z > a else 'down', '새로 매수' if not a else '전부 매도' if not z else '늘림' if z > a else '줄임'])
co, cn = (L['cash'] / val * 100 if L else 100), 100 - sum(new.values())
if len(mv) < 4 and abs(cn - co) >= 2: mv.append(['현금', f'{co:.0f}%', f'{cn:.0f}%', 'up' if cn > co else 'down', '늘림' if cn > co else '줄임'])
sc.append(dict(type='react', mode='move', small='오늘 밤 미국장 시작 때 바꾼다', big=f"포지션 {c['stance']}", cards=mv[:4], lines=[[say.get('move_key', '{포지션 변경}'), say['move']]]))
sc.append(dict(type='react', small='AI가 바꾼 이유', big=say.get('why_change_big', '이렇게 판단했다'), cards=say['why_change_cards'][:3], lines=[[say.get('why_change_key', '{이유}'), say['why_change']]]))
if n >= 2 and n % 2 == 0: sc.append(dict(type='compare', stack=[6, 5] if b > ret else [5, 6], small='가만히 있었다면?', big='AI vs 가만히', a=['S&P500에 가만히', pct(b)], b=['AI가 매일 매매', pct(ret)], lines=[[f'가만히 {pct(b)}\nAI {{{pct(ret)}}}', f'같은 백만 원을 에스앤피 오백에 넣고 가만히 있었다면 {spct(b)}, 에이아이는 {spct(ret)}예요.']]))
sc.append(dict(type='stage', big='내일 결과 공개', small=say.get('outro_small', '이 선택, 맞을까요?'), gest=['ask'], note='가상 계좌 · 투자 권유 아님', lines=[[say.get('outro_key', '맞았는지\n{내일 공개}'), say['outro']]]))
tn = say.get('title') or f"100만 원 AI 모의투자 {n}일차 {pct(ret)}, {say['title_tail']}"
desc = [f'AI에게 가상의 100만 원을 맡기고 매일 포지션을 바꾸는 모의투자 기록입니다. 실제 돈이나 실제 주문은 없습니다.', '', f'■ {day} 성적(미국장 {L["date"]} 마감)' if L else '■ 시작', f'· 잔고 {won(val)} ({pct(ret, 2)}), 하루 {pct(L["day_ret"], 2)}' if L else '· 잔고 1,000,000원']
if L: desc += [f'· 비교: 같은 날 S&P500 ETF(SPY)를 사서 가만히 둔 100만 원 = {won(L["bench"])} ({pct(b, 2)})'] + [f"· 보유 {h['name']}({t}) {h['weight']}% · {won(h['krw'])}" for t, h in L['hold'].items()] + [f'· 현금 {won(L["cash"])}']
desc += ['', f"■ 오늘 밤 미국장 시초가에 바꿀 포지션({c['stance']})"] + [f'· {nm[t]}({t}) {w}%' for t, w in new.items()] + [f'· 현금 {cn}%', '', '■ 이유'] + ['· ' + x for x in c['reason']] + [f"· 이 판단이 틀리는 경우: {c['wrong_if']}", '', '■ 계산 규칙', '· 결정은 미국장이 열리기 전에 기록하고 시초가에 체결한 것으로 계산. 수수료·환전 비용 0.15% 반영, 양도세 제외, 환율은 그날 종가.', '· 최대 3종목, 한 종목 최대 60%, 3배 상품 합계 최대 50%.', '', '참고: ' + ' '.join(c.get('sources', [])[:4]), '시세: Yahoo Finance', '', '※ 가상 계좌의 실험 기록이며 투자 권유나 자문이 아닙니다. 따라 사지 마세요. 투자 판단과 책임은 본인에게 있습니다. AI 음성·그래픽으로 만든 영상입니다.', '', '#AI모의투자 #미국주식 #AI투자 #100만원']
o = dict(date=D, kind='soxl', vid='fund' + D[5:7] + D[8:] + 'a', no='', badge=f'AI 모의투자 · {day}' + (f' · {pct(ret)}' if n else ' · 100만 원'), title=tn + ' #AI모의투자 #미국주식 #AI투자 #shorts', description='\n'.join(desc),
    tags=['AI 모의투자', 'AI 주식', 'AI 투자', '모의투자', '100만원 투자', '미국주식', '포트폴리오', '주식 자동매매', 'AI 매매'] + [nm[t] for t in new], thumb_label='AI 모의투자', thumb=dict(style='abc'[n % 3], top=f'100만 원, {n}일차' if n else 'AI한테 맡긴', big=pct(ret) if n else '100만 원', small=say['thumb_small']), scenes=sc)
json.dump(o, open(f'{R}/video/soxl/{D}-a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
t = ' '.join(l[1] for x in sc for l in x['lines']); print(o['title']); print('내레이션', len(t), '자'); [print('-', l[1]) for x in sc for l in x['lines']]
