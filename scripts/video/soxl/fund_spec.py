"""하루치 영상 대본 뼈대: 장부(ledger.json)의 숫자로 화면·내레이션·제목 숫자를 채운다. 결과가 나온 뒤에만 만든다(settle 다음).
python3 fund_spec.py D  → video/soxl/D-a.json   (D = 한국 공개일)
흐름: 얼마가 됐나(수익 인증) → 지금 보유 → 간밤에 바꾼 것과 이유(이미 체결된 것만) → 가만히의 승부 한마디에서 뚝 끊기(인사·'내일 공개' 없음)
say/D.json: {hook(선택), why, why_key, why_big, why_cards[[제목,내용]…3], why_result(선택), why_result_key, why_result_cards, last(마지막 한마디, 날마다 새로), last_key, last_big, last_act·first_act(pigact 동작 이름, 선택), title_q(제목 뒤 궁금증 한 구절), thumb_small, sources[]}
**say 에 오늘 밤 바꿀 종목을 쓰지 않는다.**"""
import json, sys, os, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..')]
import fund as F, ko_read as K
R = F.R; D = sys.argv[1]; s = F.load(); say = json.load(open(f'{R}/video/soxl/fund/say/{D}.json', encoding='utf-8'))
LET = dict(AMD='에이엠디', TSMC='티에스엠씨', JP모건='제이피모건'); rd = lambda n: ' '.join({'ETF': '이티에프', 'S&P500': '에스앤피 오백', '3배': '세 배', '1배': '한 배', **LET}.get(w, w) for w in n.replace('나스닥100', '나스닥 백').split())
def pct(v, d=1): return ('+' if v > 0 else '-' if v < 0 else '') + f'{abs(v):.{d}f}%'
def spct(v, d=1):
    a = f'{abs(v):.{d}f}'.rstrip('0').rstrip('.') or '0'; return ('플러스 ' if v > 0 else '마이너스 ' if v < 0 else '') + K.num(a).strip() + ' 퍼센트'
def mvw(v): return spct(v) if abs(v) >= .05 else '제자리'                # 0.0%는 '영 퍼센트' 대신
def won(v): return f'{v:,}원'
def swon(v):                                        # 만 원 아래는 천 원까지만 읽는다(화면에는 정확한 금액)
    m, r = divmod(round(v / 1000), 10); return (K.sino(m) + '만' if m else '') + (f' {"" if r == 1 else K.sino(r)}천' if r else '') + ' 원'
if not s['days']: sys.exit('아직 체결된 날이 없음 — settle 먼저')
L = s['days'][-1]; P = s['days'][-2] if len(s['days']) > 1 else None; n = L['n']; val = L['value']; ret = (val / F.START - 1) * 100; b = (L['bench'] / F.START - 1) * 100; nm = F.UNI; dret = (val / (P['value'] if P else F.START) - 1) * 100   # 금액에서 바로 계산(두 번 반올림하면 -0.153%가 -0.1%로 보인다)
c = s['decisions'][-1] if s['decisions'] and s['decisions'][-1]['filled'] == L['date'] else None                      # 간밤에 체결된 결정(없으면 그대로 들고 간 날)
old = {t: h['weight'] for t, h in (P['hold'] if P else {}).items()}; new = {t: round(w * 100) for t, w in c['target'].items()} if c else {}
day = f'{n}일차'; diff = val - F.START; dw = ('+' if diff > 0 else '-' if diff < 0 else '') + won(abs(diff)); sc = []
eul = lambda w: '을' if (ord(w[-1]) - 0xAC00) % 28 else '를'
head = dict(value=val, **{'from': F.START}, label=f'{day} 수익 인증 · 가상 계좌', retText=pct(ret), up=ret >= 0)
sc.append(dict(type='stage', big='100만 원, 지금 얼마?', small='꿀꿀개미가 100만 원을 굴렸더니', score=head, gest=[say.get('first_act') or (['cheer', 'coinrain', 'jump', 'moneyfan', 'pump', 'party', 'spinjump'] if dret > 0 else ['sad', 'sweat', 'phoneshock', 'rain', 'panic', 'deflate', 'empty'])[n * 3 % 7]],
    lines=[[f'100만 원 {day}\n{{지금 {won(val)}}}', say.get('hook') or f'꿀꿀개미가 백만 원을 굴리면 얼마가 될까요? {K.sino(n)}일차, 지금 {swon(val)}. {spct(ret)}예요.']]))
rows = [[h['name'], f"{h['weight']:.0f}%", f"{won(h['krw'])} · 간밤 {pct(h['day'])}"] for t, h in sorted(L['hold'].items(), key=lambda x: -x[1]['krw'])] + ([['현금', f"{L['cash'] / val * 100:.0f}%", won(L['cash']), 'cash']] if L['cash'] > val * .005 else [])
H = sorted(L['hold'].values(), key=lambda h: -h['day']); g = lambda w: '이' if (ord(w[-1]) - 0xAC00) % 28 else '가'
hs = '전부 현금이라 그대로예요' if not H else f"간밤엔 {rd(H[0]['name'])}{g(rd(H[0]['name']))} {mvw(H[0]['day'])}" + (f", {rd(H[-1]['name'])}{g(rd(H[-1]['name']))} {mvw(H[-1]['day'])}" if len(H) > 1 else '')
sc.append(dict(type='react', mode='hold', small=f"{int(L['date'][5:7])}/{int(L['date'][8:])} 미국장 마감 기준", big='꿀꿀개미가 지금 가진 것', cards=rows[:4], lines=[[f"하루 {pct(dret)}", f"{hs}{'' if not H else '였어요'}."]]))
if say.get('why_result'): sc.append(dict(type='react', small='간밤 성적의 이유', big=say.get('why_result_big', '왜 이렇게 됐나'), cards=say['why_result_cards'][:3], lines=[[say.get('why_result_key', '{이유}'), say['why_result']]]))
if c:
    mv = []
    for t in sorted(set(old) | set(new), key=lambda t: -new.get(t, 0)):
        a, z = old.get(t, 0), new.get(t, 0)
        if abs(z - a) < 2 and a: continue
        mv.append([nm[t], f'{a:.0f}%', f'{z:.0f}%', 'up' if z > a else 'down', '새로 매수' if not a else '전부 매도' if not z else '늘림' if z > a else '줄임'])
    co, cn = (P['cash'] / P['value'] * 100 if P else 100), 100 - sum(new.values()); say_mv = list(mv)
    if len(mv) < 4 and abs(cn - co) >= 2: mv.append(['현금', f'{co:.0f}%', f'{cn:.0f}%', 'up' if cn > co else 'down', '늘림' if cn > co else '줄임'])
    if say_mv:
        do = lambda m: f"{rd(m[0])}{eul(rd(m[0]))} " + ('전부 팔고' if m[4] == '전부 매도' else f"{K.sino(int(m[2][:-1]))} 퍼센트{'까지 줄이고' if m[4] == '줄임' else '까지 늘리고' if m[4] == '늘림' else ' 사고'}")
        ORD = sorted(say_mv[:3], key=lambda m: m[4] != '전부 매도'); txt = ', '.join(do(m) for m in ORD); txt = re.sub('팔고$', '팔았어요', re.sub('사고$', '샀어요', re.sub('줄이고$', '줄였어요', re.sub('늘리고$', '늘렸어요', txt))))
        sc.append(dict(type='react', mode='move', small='간밤 미국장 시작 때', big='꿀꿀개미가 바꾼 것', cards=mv[:4], lines=[[say.get('move_key', '간밤에\n{이렇게 바꿨다}'), say.get('move') or f'간밤에 꿀꿀개미는 {txt}.']]))
sc.append(dict(type='react', small='꿀꿀개미의 생각', big=say.get('why_big', '왜 이렇게 골랐나'), cards=say['why_cards'][:3], lines=[[say.get('why_key', '{이유}'), say['why']]]))
# 끝: 인사·예고 없이 제일 센 한마디에서 뚝 끊는다(12/26 편에서 '내일 공개' 말이 나오자 남은 사람이 55%→29%로 빠졌다). 기본은 가만히 둔 100만 원과의 승부, say.last 로 날마다 새로 쓴다
gap = val - L['bench']; win = gap > 0; sg = re.sub('^일만', '만', swon(abs(gap))); near = abs(gap) < 1000
pick = lambda pool, k=0: pool[(n * 3 + k) % len(pool)]                       # 날마다 다른 동작(3칸씩 건너뛰어 전날과 겹치지 않게)
G_WIN, G_LOSE = ['proud', 'pump2', 'flex', 'wink', 'trophy', 'dance3', 'laugh'], ['facepalm', 'headbang', 'wail', 'shrug', 'empty', 'kneel', 'sweat']
sc.append(dict(type='stage', big=say.get('last_big', '비겼다' if near else '꿀꿀개미 승' if win else '가만히가 이겼다'), small=say.get('last_small', f"가만히 둔 100만 원 {won(L['bench'])}"), gest=[say.get('last_act') or pick(G_WIN if win else G_LOSE)], note='AI가 굴리는 가상 계좌 · 투자 권유 아님',
    lines=[[say.get('last_key', '가만히 둔 것과\n{거의 똑같다}' if near else f"가만히 둔 것보다\n{{{won(abs(gap))} {'더 벌었다' if win else '적다'}}}"), say.get('last') or ('에스앤피 오백에 넣고 가만히 둔 것과, 거의 똑같아요.' if near else f"에스앤피 오백에 넣고 가만히 뒀다면, {sg} {'덜 벌었어요' if win else '더 많았어요'}.")]]))
HIDE = n % 2 == 1                                                          # 홀수 날은 제목·썸네일에서 금액을 숨기고(지금 얼마?), 짝수 날은 보여 준다 → 어느 쪽이 잘 되는지 비교
tn = say.get('title') or (f"꿀꿀개미가 100만 원 굴렸더니 {day}, 지금 얼마? {say['title_q']}" if HIDE else f"꿀꿀개미가 100만 원 굴렸더니 {day} {won(val)}, {say['title_q']}")
ACT = (lambda q: q[n // 2 * 3 % 8])(['peek', 'shh', 'think', 'hide', 'whisper', 'doubt', 'ask', 'wow'] if HIDE else ['cheer', 'coinrain', 'dance', 'moneyfan', 'jump', 'party', 'proud', 'hugcoin'] if ret > 0 else ['cry', 'panic', 'rain', 'facepalm', 'empty', 'wail', 'sweat', 'deflate'])      # 썸네일 동작(pigact.py 이름)
desc = ['꿀꿀개미가 100만 원을 매일 굴리면 얼마가 되는지 기록합니다. 꿀꿀개미는 AI가 종목을 고르는 캐릭터이고, 가상 계좌라서 실제 돈이나 실제 주문은 없습니다.', '', f'■ {day} 수익 인증(가상 계좌, 미국장 {L["date"]} 마감)', f'· 잔고 {won(val)} ({dw}, {pct(ret, 2)}), 하루 {pct(dret, 2)}',
    f'· 비교: 같은 날 S&P500 ETF(SPY)를 사서 가만히 둔 100만 원 = {won(L["bench"])} ({pct(b, 2)})'] + [f"· 보유 {h['name']}({t}) {h['weight']}% · {won(h['krw'])}" for t, h in L['hold'].items()] + [f'· 현금 {won(L["cash"])}']
if c: desc += ['', '■ 간밤에 바꾼 것(미국장 시초가 기준)' if say_mv else '■ 간밤 목표 비중(바꾼 종목 없음)'] + [f'· {nm[t]}({t}) {w}%' for t, w in new.items()] + [f'· 현금 {cn}%', '', '■ 결정할 때 적어 둔 이유'] + ['· ' + x for x in c['reason']]
desc += ['', '■ 계산 규칙', '· 결정은 미국장이 열리기 전에 기록하고 시초가에 체결한 것으로 계산. 수수료·환전 비용 0.15% 반영, 양도세 제외, 환율은 그날 종가.', '· 최대 3종목, 한 종목 최대 60%, 3배 상품 합계 최대 50%.', '', '참고: ' + ' '.join(say.get('sources', [])[:4]), '시세: Yahoo Finance', '', '※ 가상 계좌의 실험 기록이며 투자 권유나 자문이 아닙니다. 따라 사지 마세요. 투자 판단과 책임은 본인에게 있습니다. 운영자가 영상에 나온 종목을 보유하고 있을 수 있습니다. AI 음성·그래픽으로 만든 영상입니다.', '', '#꿀꿀개미 #미국주식 #AI투자 #100만원']
o = dict(date=D, kind='soxl', vid='fund' + D[5:7] + D[8:] + 'a', no='', badge=f'100만 원으로 시작 · {day} {pct(ret)}', title=tn + ' #꿀꿀개미 #미국주식 #AI투자 #shorts', description='\n'.join(desc),
    tags=['꿀꿀개미', 'AI 투자기록', 'AI 주식', 'AI 투자', '100만원 투자', '100만원 굴리기', '미국주식', '포트폴리오', '수익률 공개', 'AI 매매'] + [h['name'] for h in L['hold'].values()], thumb_label=f'{day} · 가상 계좌', thumb=dict(style='abc'[n % 3], act=say.get('act') or ACT, top='꿀꿀개미의 100만 원', big='얼마?' if HIDE else pct(ret), small=f'{day} 결과 공개' if HIDE else say['thumb_small']), scenes=sc)
json.dump(o, open(f'{R}/video/soxl/{D}-a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
t = ' '.join(l[1] for x in sc for l in x['lines']); print(o['title']); print('내레이션', len(t), '자'); [print('-', l[1]) for x in sc for l in x['lines']]
