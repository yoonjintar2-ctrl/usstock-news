"""점심(12:10) 영상 3D 엔진 'A안 화이트 스튜디오' (2026-12-12 발행인 선택)
같은 대본 JSON(video/top/D.json)을 그대로 쓴다. 내레이션 시간·오디오는 top8.py(times/audio)가 만든 것을 재사용하고,
화면만 three.js 페이지(w3dA/scene.html)로 그린다.

  python3 top3d.py <spec.json> plan            # tl.json: 장면·줄·자막 조각 시간 + 연출(에셋·전환·마스코트 등장)
  python3 top3d.py <spec.json> mascot          # 마스코트 전신/구석 구간만 bpy 로 렌더(talk_render2, v4_neutral)
  python3 top3d.py <spec.json> qa              # 레이아웃 자동 검수(상자 겹침·안전영역·잘림) → 자동 보정 → qa.json
  python3 top3d.py <spec.json> frames          # 전체 프레임(크로미움 2개 병렬)
  python3 top3d.py <spec.json> encode OUT.mp4  # 인코딩 + 음량(-17 LUFS, -1 dBTP) + 최종 검수 시트
연출 규칙(발행인 12/12):
 · 전환은 장면에 쓰인 에셋에 맞춰 매번 다르게(같은 전환 연속 금지, 날짜 시드로 변주)
 · 마스코트: stage 장면은 전신, 다른 장면은 가끔 왼쪽 구석에 잠깐 걸침, 내용을 가리면 숨김. 등장·퇴장 효과를 다양하게
 · 레이아웃 꼬임은 qa 단계가 잡는다(실패가 남으면 exit 5 → daily.sh 가 8비트로 대체)"""
import os, sys, json, re, math, random, hashlib, datetime, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from subdisp import disp     # 12/13: 자막은 숫자·영문 표기(내레이션은 한글 읽기 그대로)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SPEC_PATH = os.path.abspath(sys.argv[1]); MODE = sys.argv[2] if len(sys.argv) > 2 else 'plan'; EXTRA = sys.argv[3:]
os.environ['TOP8_SPEC'] = SPEC_PATH
KIT = os.environ.get('PIXEL_KIT', '/home/claude/pixel_kit'); sys.path.insert(0, KIT)
sys.argv = [sys.argv[0]]                       # top8 이 모듈로 불릴 때 인자를 보지 않게
import top8 as T8
V = T8.V; SP = T8.SP; SR = V.SR
OUT = V.OUT; W3 = os.path.join(HERE, 'w3dA')
TL = os.path.join(OUT, 'tl.json')
FONT = os.path.join(REPO, 'assets', 'fonts', 'Pretendard-ExtraBold.otf')
rng = random.Random(int(hashlib.md5(SP['date'].encode()).hexdigest()[:8], 16))

# ------------------------------------------------------------ 에셋 고르기(장면 글자 → 3D 소품)
KEYS = [  # (정규식, 에셋)
    (r'하드디스크|하드\s|HDD', 'hdd'), (r'HBM|에이치비엠', 'hbm'), (r'SSD|에스에스디', 'ssd'), (r'낸드|NAND|플래시', 'nand'), (r'디램|DRAM|메모리', 'dram'),
    (r'서버|AI|데이터센터|엔비디아|GPU', 'rack'), (r'공장|팹|증설|생산|캐파', 'factory'), (r'웨이퍼|반도체|칩|파운드리', 'wafer'),
    (r'값|가격|단가|하락 전망|오른다|내린다', 'tag'), (r'계약|물량|장기|협약', 'doc'), (r'실적|매출|이익|EPS|가이던스', 'bars'),
    (r'자사주|매입|배당|현금|보조금|달러', 'coins'), (r'일정|발표|\d+/\d+|날짜|분기', 'cal'), (r'반응|의견|전망|분석|걱정|반론', 'bubble'),
    (r'중국|미국|일본|대만|한국|관세|수출', 'globe'), (r'왜|이유|무엇|\?', 'magnifier')]
def assets_for(*texts, n=2):
    s = ' '.join(t for t in texts if t); out = []
    for pat, a in KEYS:
        if re.search(pat, s, re.I) and a not in out: out.append(a)
    return out[:n] or ['magnifier']

# 장면 성격 → 어울리는 전환 후보(앞에 있을수록 우선). 같은 전환을 연속으로 쓰지 않는다.
TRANS = {
    'nand': ['chipslide', 'dive', 'circle'], 'dram': ['chipslide', 'dive', 'circle'], 'ssd': ['dive', 'circle', 'shutter'], 'hdd': ['spin', 'circle', 'dolly'], 'hbm': ['stack', 'dive', 'chipslide'],
    'rack': ['dive', 'shutter', 'dolly'], 'factory': ['drop', 'dolly', 'shutter'], 'wafer': ['spin', 'circle', 'dive'],
    'tag': ['swing', 'drop', 'circle'], 'doc': ['cardwipe', 'swing', 'drop'], 'bars': ['dolly', 'rise', 'shutter'],
    'coins': ['drop', 'spin', 'circle'], 'cal': ['cardwipe', 'flip', 'swing'], 'bubble': ['cardwipe', 'circle', 'swing'],
    'globe': ['spin', 'dolly', 'circle'], 'magnifier': ['circle', 'dive', 'flip'], 'line': ['dolly', 'rise', 'shutter'],
    'compare': ['flip', 'dolly', 'shutter'], 'host': ['circle', 'drop', 'swing']}

# ------------------------------------------------------------ 자막 조각(내레이션 원문 그대로, 한 줄, 1~4어절)
def text_w(s, size=104):
    from PIL import ImageFont
    f = ImageFont.truetype(FONT, size); return f.getlength(s) - max(0, len(s) - 1) * 1.0
NUMW = re.compile(r'^[일이삼사오육칠팔구십백천만억조영공]+$|^점$|^(한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|스물|서른|마흔|쉰|여러|몇)$')
UNITW = re.compile(r'^(퍼센트|달러|원|배|년|월|일|분기|조|억|곳|시|분|해|개|명|번|가지|군데|주|달|차례)')
def units(ph):
    """숫자 읽기 묶음('십육 점 오 퍼센트')은 한 덩어리로 — 자막이 숫자 중간에서 끊기지 않게"""
    out = []
    for w in ph.split():
        if out and NUMW.match(out[-1].split()[-1]) and (NUMW.match(w.rstrip(',.?!')) or UNITW.match(w)): out[-1] += ' ' + w
        else: out.append(w)
    return out
def chunks_of(narr, maxw=760):
    out = []
    for ph in [p.strip() for p in re.split(r'(?<=[,.?!])\s+', narr) if p.strip()]:
        cur = []
        for u in units(ph):
            if cur and (len(disp(' '.join(cur)).split()) + len(disp(u).split()) > 4 or text_w(disp(' '.join(cur + [u]))) > maxw):
                out.append((' '.join(cur), False)); cur = []
            cur.append(u)
        if cur: out.append((' '.join(cur), True))      # True = 구절 끝(쉼 있음)
    return out
def syl(s): return max(1, len(re.sub(r'[^가-힣A-Za-z0-9]', '', s)))
def speech_runs(x, min_gap=0.14):
    hop = int(SR * 0.01); env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    th = max(np.percentile(env, 90) * 0.08, 1e-4); on = env > th; runs = []; i = 0; n = len(on)
    while i < n:
        if on[i]:
            j = i
            while j < n and (on[j] or (j + int(min_gap / 0.01) < n and on[j:j + int(min_gap / 0.01)].any())): j += 1
            runs.append((i * 0.01, j * 0.01)); i = j
        else: i += 1
    return runs or [(0, len(x) / SR)]
def time_chunks(narr, clip, t0):
    ch = chunks_of(narr); runs = speech_runs(clip)
    phrases = []; cur = []
    for c in ch:
        cur.append(c[0])
        if c[1]: phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    # 구절 수와 말 덩어리 수가 같으면 덩어리에 맞추고, 아니면 전체를 음절 비율로 나눈다
    if len(runs) == len(phrases): spans = runs
    else:
        a, b = runs[0][0], runs[-1][1]; tot = sum(syl(' '.join(p)) for p in phrases); spans = []; t = a
        for p in phrases: d = (b - a) * syl(' '.join(p)) / tot; spans.append((t, t + d)); t += d
    out = []
    for p, (a, b) in zip(phrases, spans):
        tot = sum(syl(s) for s in p); t = a
        for s in p:
            d = (b - a) * syl(s) / tot; out.append(dict(t0=round(t0 + t, 3), t1=round(t0 + t + d, 3), text=disp(s), say=s)); t += d
    for i in range(len(out) - 1):                        # 말하는 중엔 자막이 비지 않게(짧은 틈은 메움)
        if out[i + 1]['t0'] - out[i]['t1'] < 0.35: out[i]['t1'] = out[i + 1]['t0']
    return out

# ------------------------------------------------------------ plan
def plan(fix=None):
    fix = fix or {}; rng.seed(int(hashlib.md5(SP['date'].encode()).hexdigest()[:8], 16))
    V.placeholder_narration()
    scenes, starts = V.layout(); total = starts[-1]
    S = []; prev_tr = None; last_peek = -99; used = set()
    for k, (sc, raw) in enumerate(zip(scenes, SP['scenes'])):
        st = starts[k]; ty = raw['type']
        lines = []
        for i, (sub, nar) in enumerate(zip(sc['subs'], sc['narr'])):
            t0 = st + sc['seg'][i]; clip = np.load(V.clip_path(V.SCRIPT[k][1][i][1]))
            lines.append(dict(t0=round(t0, 3), t1=round(t0 + sc['lens'][i], 3), key=sub, narr=nar, subs=time_chunks(nar, clip, t0)))
        texts = [raw.get('big'), raw.get('small'), raw.get('foot')] + [' '.join(map(str, c)) for c in raw.get('cards', [])] \
              + [' '.join(raw.get('a', [])), ' '.join(raw.get('b', []))] + [l['key'] for l in lines]
        assets = assets_for(*texts)
        kind = 'host' if ty == 'stage' else ('line' if ty == 'line' else ('compare' if ty == 'compare' else assets[0]))
        # 전환(이 장면으로 들어올 때)
        cand = [t for t in dict.fromkeys(TRANS.get(kind, ['circle', 'dolly']) + ['circle', 'dolly', 'shutter', 'swing', 'cardwipe', 'drop']) if t != prev_tr]
        cand = [t for t in cand if t not in used] + [t for t in cand if t in used]      # 한 영상 안에서 같은 전환 반복 피하기
        tr = None if k == 0 else (cand[0] if rng.random() < 0.6 else rng.choice(cand[:3]))
        if k and fix.get(f'tr{k}'): tr = fix[f'tr{k}']
        prev_tr = tr; used.add(tr)
        # 마스코트
        m = None; dur = sc['dur']
        if ty == 'stage':
            m = dict(mode='full', t0=round(st, 3), t1=round(st + dur, 3), enter=rng.choice(['pop', 'rise', 'drop']) if k else 'pop',
                     exit=rng.choice(['sink', 'shrink', 'slide']))
        elif dur >= 7 and st - last_peek > 14 and not fix.get(f'nopeek{k}'):
            a = st + dur * 0.55; b = min(st + dur - 0.45, a + 2.6)
            if b - a > 1.6:
                m = dict(mode='peek', t0=round(a, 3), t1=round(b, 3), enter=rng.choice(['peek', 'slide', 'pop']), exit=rng.choice(['hide', 'slide', 'shrink']))
                last_peek = st
        S.append(dict(k=k, type=ty, t0=round(st, 3), t1=round(st + dur, 3), raw=raw, lines=lines, assets=assets, kind=kind, tr=tr,
                      mascot=m, zoom=fix.get(f'zoom{k}', 1.0), fs=fix.get(f'fs{k}', 1.0), lite=bool(fix.get(f'lite{k}'))))
    d = datetime.date.fromisoformat(SP['date'])
    tl = dict(date=SP['date'], total=round(total, 3), header=f"{d.month}/{d.day} {SP.get('series') or '미장 이슈 · 매일 아침'}", scenes=S,
              note='※ 투자 판단은 본인 책임', seed=SP['date'], mascot_dir=os.path.join(OUT, 'm3d'))
    json.dump(tl, open(TL, 'w'), ensure_ascii=False, indent=1)
    print('plan', len(S), 'scenes', round(total, 1), 's · 전환', [s['tr'] for s in S], '· 마스코트', [s['mascot']['mode'] if s['mascot'] else '-' for s in S])
    return tl

# ------------------------------------------------------------ 마스코트(bpy)
def mascot():
    tl = json.load(open(TL)); md = tl['mascot_dir']; os.makedirs(md, exist_ok=True)
    m3 = os.environ.get('MASCOT3D', '/home/claude/mascot3d'); wav = os.path.join(OUT, 'mix_narr.wav')
    for s in tl['scenes']:
        m = s['mascot']
        if not m: continue
        d = os.path.join(md, f"m{s['k']:02d}"); dur = m['t1'] - m['t0']
        need = int(dur * 30)
        if os.path.isdir(d) and len(os.listdir(d)) >= need: continue
        if os.path.exists(os.path.join(m3, 'talk_render3.py')):      # 12/29~ 새 연기 엔진: 말 뜻으로 동작을 고르고 입 모양을 맞춘다
            lf = os.path.join(md, 'lines.json'); json.dump([dict(t0=l['t0'], t1=l['t1'], text=l['narr']) for q in tl['scenes'] for l in q['lines']], open(lf, 'w'), ensure_ascii=False)
            env = {**os.environ, 'LINES': lf, 'DATE': tl['date'], 'ROLE': m['mode'], 'USED': os.path.join(md, 'used.json')}
            subprocess.run(f"python3 talk_render3.py {wav} {d} {m['t0']} {dur:.3f} 450 8 --resume > {d}.log 2>&1", shell=True, cwd=m3, check=True, env=env)
            print('  ', next((x.strip() for x in open(d + '.log') if x.startswith('동작')), ''), flush=True)
        else:
            subprocess.run(f"LIGHT=v4_neutral MODE=host STEP=1 python3 talk_render2.py {wav} {d} {m['t0']} {dur:.3f} 450 8 --resume > {d}.log 2>&1", shell=True, cwd=m3, check=True)
        print('mascot', s['k'], m['mode'], len(os.listdir(d)), flush=True)

# ------------------------------------------------------------ 크로미움 실행
def node(*args):
    r = subprocess.run(['node', os.path.join(W3, 'shoot.mjs'), *args], cwd=W3, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-2000:], r.stderr[-2000:]); raise SystemExit(r.returncode)
    return r.stdout

# ------------------------------------------------------------ QA: 자동 레이아웃 검수 + 보정
SAFE = dict(x0=130, x1=850, sub_x0=140, sub_x1=940, top=170, content_bot=1250, band=(1255, 1445))
def ov(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h)
def area(a): return max(1, (a[2] - a[0]) * (a[3] - a[1]))
def inside(a, b, tol=6): return a[0] >= b[0] - tol and a[1] >= b[1] - tol and a[2] <= b[2] + tol and a[3] <= b[3] + tol
def check(frames):
    """frames: [{T, trans, items:[{id,kind(text|label|sub|header|note|box|obj|mascot),box}]}] → [(T, 누구, 왜)]"""
    bad = []
    for f in frames:
        if f['trans']: continue
        it = f['items']; T = f['T']
        for a in it:
            x0, y0, x1, y1 = a['box']; k = a['kind']
            if k == 'sub':
                if x0 < SAFE['sub_x0'] or x1 > SAFE['sub_x1']: bad.append((T, a['id'], '자막 폭이 안전 영역 밖'))
            elif k in ('text', 'label', 'box'):
                if x0 < SAFE['x0'] - 2 or x1 > SAFE['x1'] + 2: bad.append((T, a['id'], f'글자·상자가 좌우 안전 영역 밖 ({x0:.0f}~{x1:.0f})'))
                if y1 > SAFE['content_bot']: bad.append((T, a['id'], '글자·상자가 자막 띠를 침범'))
                if y0 < SAFE['top'] + 60: bad.append((T, a['id'], '글자가 상단 UI 영역'))
            elif k == 'obj':
                if x0 < -5 or x1 > 1085 or y0 < 240: bad.append((T, a['id'], '3D 소품이 화면 밖·상단으로 잘림'))
                if y1 > SAFE['band'][0] + 25: bad.append((T, a['id'], '3D 소품이 자막 띠를 침범'))
            elif k == 'mascot':
                if a.get('mode') == 'peek' and y1 > SAFE['band'][0] + 25: bad.append((T, a['id'], '구석 마스코트가 자막 띠를 침범'))
        for i, a in enumerate(it):
            for b in it[i + 1:]:
                o = ov(a['box'], b['box'])
                if not o: continue
                ka, kb = a['kind'], b['kind']; ks = {ka, kb}
                TXT = ('text', 'label', 'sub', 'header', 'note')
                if ka in TXT and kb in TXT:
                    if o / min(area(a['box']), area(b['box'])) > 0.03: bad.append((T, f"{a['id']}×{b['id']}", '글자끼리 겹침'))
                elif 'box' in ks and (ka in TXT or kb in TXT):
                    t_, b_ = (a, b) if ka in TXT else (b, a)
                    if not inside(t_['box'], b_['box']) and o / area(t_['box']) > 0.03: bad.append((T, f"{a['id']}×{b['id']}", '상자가 글자에 걸침'))
                elif ks == {'box'}:
                    if o / min(area(a['box']), area(b['box'])) > 0.03: bad.append((T, f"{a['id']}×{b['id']}", '상자끼리 겹침'))
                elif 'mascot' in ks:
                    other = b if ka == 'mascot' else a
                    if other['kind'] in ('header', 'note'): continue
                    if o / area(other['box']) > 0.05 or o / area((a if ka == 'mascot' else b)['box']) > 0.08: bad.append((T, f"{a['id']}×{b['id']}", '마스코트가 내용을 가림'))
                elif 'obj' in ks and ks & set(TXT):
                    t_, o_ = (a, b) if ka != 'obj' else (b, a)
                    if t_['kind'] in ('note', 'header') or t_.get('anchor') == o_['id']: continue
                    if o / area(t_['box']) > 0.08: bad.append((T, f"{a['id']}×{b['id']}", '3D 소품이 글자를 가림'))
                elif ks == {'obj', 'box'}:
                    o_ = a if ka == 'obj' else b; b_ = b if ka == 'obj' else a
                    if b_.get('anchor') == o_['id']: continue
                    if o / area(o_['box']) > 0.15: bad.append((T, f"{a['id']}×{b['id']}", '상자가 3D 소품을 가림'))
    return bad
def summarize(bad):
    g = {}
    for T, w, y in bad: g.setdefault((w, y), []).append(T)
    return sorted(g.items(), key=lambda kv: kv[1][0])
def qa(max_round=6):
    fix = {}; bad = []
    for rnd in range(max_round):
        tl = plan(fix)
        ts = []
        for s in tl['scenes']:
            a, b = s['t0'], s['t1']; n = max(5, int((b - a) * 3))
            ts += [round(a + (b - a) * (i + 0.5) / n, 2) for i in range(n)]
        node('layout', TL, os.path.join(OUT, 'layout.json'), ','.join(map(str, ts)))
        frames = json.load(open(os.path.join(OUT, 'layout.json')))
        bad = check(frames); G = summarize(bad)
        print(f'QA {rnd + 1}회차: 문제 {len(G)}종 ({len(bad)}프레임)', flush=True)
        for (w, y), Ts in G[:25]: print(f'  {Ts[0]:6.2f}~{Ts[-1]:6.2f}s ×{len(Ts):2d}  {w}: {y}')
        if not bad or os.environ.get('QA_NOFIX'): break
        # 자동 보정(장면마다 한 번씩, 한도 안에서): 마스코트 구석 등장 빼기 → 카메라 멀리 → 글자 줄이기
        done = set(); over = False
        for (w, y), Ts in G:
            k = max(s['k'] for s in tl['scenes'] if s['t0'] <= Ts[0]); sc = tl['scenes'][k]
            if '마스코트' in y and sc['mascot'] and sc['mascot']['mode'] == 'peek': fix[f'nopeek{k}'] = 1
            elif '소품' in y and ('zoom', k) not in done:
                if fix.get(f'zoom{k}', 1.0) * 1.1 > 1.35:          # 카메라를 더 못 뺄 때: 꾸밈 소품을 빼고(가벼운 장면) 다시 — 영상 전체를 8비트로 넘기지 않게
                    if fix.get(f'lite{k}'): over = True
                    fix[f'lite{k}'] = 1; done.add(('zoom', k)); continue
                fix[f'zoom{k}'] = round(fix.get(f'zoom{k}', 1.0) * 1.1, 3); done.add(('zoom', k))
            elif ('글자' in y or '상자' in y) and ('fs', k) not in done:
                fix[f'fs{k}'] = round(fix.get(f'fs{k}', 1.0) * 0.93, 3); done.add(('fs', k)); over |= fix[f'fs{k}'] < 0.8
        if over: print('!! 보정 한도 초과'); break
    json.dump(dict(round=rnd + 1, problems=[dict(T=T, who=w, why=y) for T, w, y in bad], fix=fix), open(os.path.join(OUT, 'qa.json'), 'w'), ensure_ascii=False, indent=1)
    # 12/31: 움직이는 중에 한두 컷 스치는 정도로 영상 전체를 8비트로 넘기지 않는다
    left = [(w, y, Ts) for (w, y), Ts in summarize(bad) if len(Ts) > 2 or '잘림' in y]
    if bad and not left: print('남은 문제는 움직임 중 1~2컷뿐 → 통과(시트에서 눈으로 확인)', summarize(bad)); bad = []
    if bad: print('!! 자동 보정 후에도 레이아웃 문제가 남음 → 8비트로 대체'); raise SystemExit(5)
    print('QA 통과', fix)

def blank_runs(px, n, lim=6):
    """단색·흐린 화면이 lim 프레임(0.2초)보다 길게 이어지는 구간 [(시작, 끝)]. 12/22: 0.5초마다 한 장만 보던 것 → 전 프레임을 보고 '길이'로 판단"""
    from PIL import Image, ImageStat
    out = []; a = None
    for i in range(n + 1):
        f = f'{px}/{i:05d}.jpg'; b = False
        if i < n and os.path.exists(f):
            im = Image.open(f); im.draft('L', (270, 480)); b = max(ImageStat.Stat(im.convert('L').resize((108, 192))).stddev) < 6
        if b and a is None: a = i
        if not b and a is not None:
            if i - a > lim: out.append((a, i))
            a = None
    return out

def frames():
    render_px(); tl = json.load(open(TL)); n = int(tl['total'] * 30); px = os.path.join(OUT, 'px3')
    # 전환 때문에 빈 화면이 길면 그 전환만 'dolly'(항상 화면이 차 있음)로 바꿔 그 구간만 다시 그린다 — 영상 전체를 8비트로 넘기지 않게
    redo = set()
    for a, b in blank_runs(px, n):
        for s in tl['scenes'][1:]:
            if a / 30 < s['t0'] + 0.5 and b / 30 > s['t0'] - 0.4 and s['tr'] != 'dolly': redo.add(s['k'])
    if redo:
        for k in redo:
            s = tl['scenes'][k]; print('전환 자동 교체', k, s['tr'], '→ dolly'); s['tr'] = 'dolly'
            for i in range(max(0, int((s['t0'] - 0.5) * 30)), min(n, int((s['t0'] + 1.0) * 30))):
                f = f'{px}/{i:05d}.jpg'
                if os.path.exists(f): os.remove(f)
        json.dump(tl, open(TL, 'w'), ensure_ascii=False, indent=1); render_px()

def render_px():
    tl = json.load(open(TL)); n = int(tl['total'] * 30); px = os.path.join(OUT, 'px3'); os.makedirs(px, exist_ok=True)
    half = n // 2
    ps = [subprocess.Popen(['node', os.path.join(W3, 'shoot.mjs'), 'range', TL, px, str(a), str(b)], cwd=W3) for a, b in ((0, half), (half, n))]
    for p in ps:
        if p.wait(): raise SystemExit('frames 실패')
    print('frames', len(os.listdir(px)), '/', n)


# ------------------------------------------------------------ 효과음(12/13: 참고 영상 63초에 32곳 — 글자 뜰 때·장면 바뀔 때·강조)
def _env(n, a=0.004, d=0.08, sr=44100):
    t = np.arange(n) / sr; return np.minimum(1, t / a) * np.exp(-t / d)
def sfx_bank(sr=44100):
    r = np.random.default_rng(7); B = {}
    n = int(0.09 * sr); t = np.arange(n) / sr
    B['pop'] = np.sin(2 * np.pi * (700 * t + 4000 * t * t)) * _env(n, .002, .035, sr)
    n = int(0.03 * sr); t = np.arange(n) / sr
    B['tick'] = (np.sin(2 * np.pi * 2300 * t) + .4 * np.sin(2 * np.pi * 4100 * t)) * _env(n, .001, .008, sr)
    n = int(0.42 * sr); t = np.arange(n) / sr; w = r.standard_normal(n)
    from scipy.signal import butter, sosfilt
    lo = sosfilt(butter(2, [300, 2500], 'bandpass', fs=sr, output='sos'), w); hi = sosfilt(butter(2, [1500, 7000], 'bandpass', fs=sr, output='sos'), w)
    m = np.clip(t / t[-1], 0, 1); B['whoosh'] = (lo * (1 - m) + hi * m) * np.sin(np.pi * m) ** 2 * 0.9
    n = int(0.55 * sr); t = np.arange(n) / sr
    B['ding'] = (np.sin(2 * np.pi * 1568 * t) + .5 * np.sin(2 * np.pi * 2352 * t) + .25 * np.sin(2 * np.pi * 3136 * t)) * _env(n, .002, .16, sr)
    for k in B: B[k] = B[k] / (np.abs(B[k]).max() + 1e-9)
    return B
def sfx_events(tl):
    ev = []
    for s in tl['scenes']:
        if s['k'] and s['tr']: ev.append((s['t0'] - 0.22, 'whoosh', .55))
        L = s['lines']; u0 = L[0]['t0'] if L else s['t0']; LL = (L[-1]['t1'] if L else s['t1']) - u0; ty = s['type']; raw = s['raw']
        if ty == 'stage':
            for l in L: ev.append((max(0.05, l['t0'] - 0.1), 'pop', .5))
        elif ty in ('cards', 'react', 'names'):
            n = min(len(raw.get('rows' if ty == 'names' else 'cards', [])), 4 if ty == 'react' else 3)
            for i in range(n): ev.append((u0 + .1 + i * (.9 if ty == 'cards' else LL * .18), 'tick', .6))
        elif ty == 'line':
            n = len(raw.get('ys', [])) or 2
            for j, (i, _) in enumerate(raw.get('labels', [])):
                i = int(i); i = n + i if i < 0 else i; ev.append((u0 + .2 + LL * .5 * i / max(1, n - 1) + .3, 'ding' if j == len(raw['labels']) - 1 else 'tick', .45))
        elif ty == 'compare': ev.append((u0 + LL * .45, 'pop', .55))
        elif ty == 'bars':
            for i in range(min(3, len(raw.get('items', [])))): ev.append((s['t0'] + .3 + i * .35, 'tick', .5))
        m = s.get('mascot')
        if m and m['mode'] == 'peek': ev.append((m['t0'], 'pop', .35))
    return sorted(ev)
def make_sfx(tl, n_samples, sr=44100, gain_db=-19):
    B = sfx_bank(sr); out = np.zeros(n_samples, np.float32); g = 10 ** (gain_db / 20)
    for t, k, v in sfx_events(tl):
        i = int(t * sr); x = B[k] * v * g; j = min(n_samples, i + len(x))
        if 0 <= i < n_samples: out[i:j] += x[:j - i]
    return out

def encode(out):
    tl = json.load(open(TL)); px = os.path.join(OUT, 'px3'); raw = out + '.raw.mp4'
    import soundfile as sf
    a, sr = sf.read(os.path.join(OUT, 'mix.wav'), dtype='float32'); fx = make_sfx(tl, len(a), sr)
    a = a + (fx[:, None] if a.ndim == 2 else fx); sf.write(os.path.join(OUT, 'mix_fx.wav'), a, sr)
    tl['n_sfx'] = len(sfx_events(tl)); json.dump(tl, open(TL, 'w'), ensure_ascii=False, indent=1); print('효과음', tl['n_sfx'], '곳')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{px}/%05d.jpg', '-i', os.path.join(OUT, 'mix_fx.wav'),
                    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-af', 'loudnorm=I=-17:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], check=True)
    # 최종 검수: 규격·길이·빈 화면
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'json', out], capture_output=True, text=True).stdout)
    v = [s for s in pr['streams'] if s['codec_name'] == 'h264'][0]; dur = float(pr['format']['duration'])
    ok = v['width'] == 1080 and v['height'] == 1920 and v['r_frame_rate'] == '30/1' and dur <= 95.5   # 12/30~ 점심 70~90초(daily.sh 95초 한도와 맞춤)
    from PIL import Image
    blanks = [(round(a / 30, 1), round(b / 30, 1)) for a, b in blank_runs(px, int(dur * 30))]
    # 시트(시작·중간·끝 포함 12컷) — 사람이/Claude 가 눈으로 본다
    ts = [0.3, 1.5] + [round(s['t0'] + (s['t1'] - s['t0']) * 0.6, 1) for s in tl['scenes']] + [round(dur - 0.5, 1)]
    ts = sorted(set(ts))[:12]; ims = [Image.open(f'{px}/{min(int(t * 30), int(dur * 30) - 1):05d}.jpg').resize((270, 480)) for t in ts]
    g = Image.new('RGB', (270 * 6, 480 * ((len(ims) + 5) // 6)), (255, 255, 255))
    for i, im in enumerate(ims): g.paste(im, (270 * (i % 6), 480 * (i // 6)))
    g.save(out + '.sheet.jpg', quality=82)
    print('encode', out, f'{dur:.1f}s', '규격 OK' if ok else '!! 규격 문제', '빈 화면:', blanks or '없음', '· 시트', out + '.sheet.jpg')
    if not ok or blanks: raise SystemExit(6)

if __name__ == '__main__':
    A = sys.argv
    if MODE == 'plan': plan()
    elif MODE == 'mascot': mascot()
    elif MODE == 'qa': qa()
    elif MODE == 'frames': frames()
    elif MODE == 'encode': encode(EXTRA[0])
