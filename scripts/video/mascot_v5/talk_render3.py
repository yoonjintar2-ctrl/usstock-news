"""내레이션 → 마스코트 연기 프레임(RGBA) · v3 (2026-12-29)
python3 talk_render3.py <narr.wav> <out_dir> <start> <dur> [res] [samples] [--resume]
환경변수: LINES=<json [{t0,t1,text}]> 말 내용(동작 고르기 + 입 모양) · DATE=YYYY-MM-DD(날마다 다른 순서) · ROLE=full|peek · USED=<json 파일>(한 영상 안에서 같은 동작 반복 금지) · PLAN=<json [[초, 이름, 방향]]> 직접 지정 · DRY=1 계획만
자연스러움: 모든 움직임이 스프링을 거쳐 살짝 넘쳤다 돌아오고(몸 느리게, 손 빠르게, 눈 가장 먼저), 큰 움직임 앞에 반대로 살짝 당기는 예비동작, 착지·출발 때 눌림, 숨·무게중심 이동은 겹치지 않는 느린 흔들림."""
import sys, os, math, wave, time, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, usb_mascot as M, motions as G
FPS = 30
wav, out = sys.argv[1], sys.argv[2]; t0 = float(sys.argv[3]); dur = float(sys.argv[4])
pos = [a for a in sys.argv[5:] if not a.startswith('--')]; res = int(pos[0]) if pos else 450; spp = int(pos[1]) if len(pos) > 1 else 8
os.makedirs(out, exist_ok=True); DATE = os.environ.get('DATE', '2026-01-01'); ROLE = os.environ.get('ROLE', 'full')
w = wave.open(wav); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768; w.close()
N_all = int(len(x) / sr * FPS) + 1; hop = sr // FPS
env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) if (i + 1) * hop <= len(x) else 1e-6 for i in range(N_all)])
ref = np.percentile(env[env > 1e-3], 92) if (env > 1e-3).any() else 1
lev = np.clip((env / ref - .08) / .72, 0, 1) ** .75
talk = np.convolve(lev, np.ones(17) / 17, 'same')
LINES = json.load(open(os.environ['LINES'])) if os.environ.get('LINES') else []
# ---------------------------------------------------------------- 입 모양: 한글 홀소리 → (벌림, 오므림, 옆으로)
JV = {0: (1, 0, .1), 1: (.75, 0, .5), 2: (.95, 0, .2), 3: (.75, 0, .5), 4: (.8, .1, 0), 5: (.65, 0, .5), 6: (.75, .1, .2), 7: (.6, 0, .5), 8: (.6, .85, 0), 9: (.85, .5, 0), 10: (.7, .5, .2), 11: (.6, .6, .2), 12: (.6, .8, 0),
      13: (.42, 1, 0), 14: (.65, .6, 0), 15: (.6, .5, .3), 16: (.45, .7, .4), 17: (.42, 1, 0), 18: (.38, 0, .5), 19: (.4, 0, .8), 20: (.38, 0, 1)}
LIP = {6, 7, 8, 17}                                          # ㅁㅂㅃㅍ: 입술이 붙는다
vis = np.zeros((N_all, 3)); vis[:, 0] = .8; close = np.ones(N_all)
for L in LINES:
    syl = [ord(c) - 0xAC00 for c in L['text'] if '가' <= c <= '힣']
    a, b = int(L['t0'] * FPS), min(N_all, int(L['t1'] * FPS) + 1)
    if not syl or b - a < 2: continue
    cum = np.cumsum(np.where(lev[a:b] > .05, 1., 0.)); cum = cum / max(1, cum[-1]) * len(syl)
    for f in range(a, b):
        k = min(len(syl) - 1, int(cum[f - a])); s = syl[k]; u = cum[f - a] - k; vis[f] = JV[(s % 588) // 28]
        if (s // 588) in LIP and u < .34 or (s % 28) in (16, 17) and u > .72: close[f] = .12
ker = np.array([.2, .6, .2]); vis = np.stack([np.convolve(vis[:, i], ker, 'same') for i in range(3)], 1); close = np.convolve(np.pad(close, 1, mode='edge'), [.2, .6, .2], 'valid')
mouth = lev * vis[:, 0] * close
sm = np.zeros(N_all); v = 0.
for i in range(N_all): v += (mouth[i] - v) * (.8 if mouth[i] > v else .55); sm[i] = v
peak = np.convolve(np.clip(talk - np.convolve(talk, np.ones(41) / 41, 'same'), 0, 1), np.ones(9) / 9, 'same')
# ---------------------------------------------------------------- 동작 계획: 말의 뜻으로 고르고, 겹치지 않게 이어 붙인다
end = t0 + dur; rng = random.Random(DATE + str(round(t0, 1))); UF = os.environ.get('USED'); used = set(json.load(open(UF))) if UF and os.path.exists(UF) else set()
PEEK = ['wave', 'side_point', 'wow', 'giggle', 'point_up', 'ask', 'nod_yes', 'hide', 'idea', 'secret', 'double_take', 'thumb', 'look_back', 'ask_ear', 'jaw_drop', 'lean_in']
def choose(text, mt):
    if ROLE == 'peek':
        L = G.deck(DATE, text)(PEEK); m = next((p for pat, R in G.RULES if G.re.search(pat, text) for p in R if p in PEEK and p not in used), None)
        return m or next((p for p in L if p not in used), L[0])
    return G.pick(text, used, DATE, mt)
plan = []
if os.environ.get('PLAN'): plan = [tuple(p) + ((1,) if len(p) < 3 else ()) + (1.,) for p in json.load(open(os.environ['PLAN']))]
else:
    segs = []                                                # 말 덩어리(쉼표·마침표 단위) → 동작 자리
    for L in LINES or [dict(t0=t0, t1=end, text='')]:
        if L['t1'] <= t0 + .2 or L['t0'] >= end - .4: continue
        ph = [p for p in G.re.split(r'(?<=[,.?!])\s+', L['text']) if p] or ['']; tot = sum(len(p) for p in ph) or 1; t = max(L['t0'], t0)
        span = min(L['t1'], end) - t; cur = ''; a = t
        for k, p in enumerate(ph):
            cur = (cur + ' ' + p).strip(); t += span * len(p) / tot
            if t - a >= 1.35 or k == len(ph) - 1: segs.append([a, t, cur]); a = t; cur = ''
    for a, b, tx in segs:
        t = a - .06; first = True
        while b - t > (1.0 if first else 1.5):
            room = (b - t) + .45; n = choose(tx, max(2.6, room * 1.25)); T = G.MO[n]['T']; sp = min(1.18, max(.86, T / max(room, .1))) if T > room else (T / min(T * 1.12, room))
            used.add(n); plan.append((round(t, 2), n, rng.choice([1, 1, -1]) if ROLE != 'peek' else 1, round(sp, 2))); t += T / sp + rng.uniform(.0, .22); first = False
    # 동작 사이 빈틈: 0.35초 넘게 서 있게 되면 앞 동작을 조금 늦추고, 그래도 1.1초 넘게 비면 작은 동작을 하나 넣는다
    out_ = []
    for j, (a, n, s, sp) in enumerate(plan):
        nx = plan[j + 1][0] if j + 1 < len(plan) else end - .15; T = G.MO[n]['T']
        if nx - (a + T / sp) > .35: sp = round(max(.74, T / max(.1, nx - a - .1)), 2)
        out_.append((a, n, s, sp)); g0 = a + T / sp
        if nx - g0 > 1.1 and ROLE != 'peek':
            f = next((x for x in G.deck(DATE, '')(['nod_yes', 'explain', 'hips', 'point_up', 'lean_in', 'open', 'rest_shrug', 'side_point']) if x not in used), 'explain'); used.add(f)
            out_.append((round(g0 - .05, 2), f, -s, round(max(.8, min(1.25, G.MO[f]['T'] / (nx - g0))), 2)))
    plan = out_
    # 마지막 말이 끝난 뒤 멈춰 서 있지 않게 자연스럽게 쉬는 구간은 숨·무게중심 이동이 채운다
PF = out.rstrip('/') + '.plan.json'                             # 렌더가 끊겨 이어 돌릴 때 동작이 바뀌지 않게 처음 계획을 다시 쓴다
if '--resume' in sys.argv and os.path.exists(PF): plan = [tuple(p) for p in json.load(open(PF))]
else:
    if not os.environ.get('DRY'): json.dump(plan, open(PF, 'w'))
    if UF: json.dump(sorted(used), open(UF, 'w'))
print('동작:', [(a, n, s) for a, n, s, _ in plan], flush=True)
if os.environ.get('DRY'): sys.exit()
# ---------------------------------------------------------------- 스프링
CH = ['lean', 'nod', 'yaw', 'twist', 'sway', 'sink', 'hop', 'squash', 'spin', 'look', 'looky', 'smile', 'mouth', 'brow', 'brow_tilt', 'lid', 'squint', 'widen', 'blush', 'wink']
#            진동수(Hz), 감쇠
SPR = dict(lean=(2.5, .52), nod=(2.9, .55), yaw=(2.7, .58), twist=(2.6, .55), sway=(2.6, .60), sink=(4.0, .60), hop=(11, 1), squash=(5.0, .45), spin=(6, 1), look=(8, .9), looky=(8, .9), smile=(4, .9), mouth=(9, 1), brow=(5, .6), brow_tilt=(4, .8), lid=(7, 1), squint=(5, 1), widen=(6, .6), blush=(3, 1), wink=(11, 1))
LEAD = {c: .8 / (2 * math.pi * f) * 2 * z for c, (f, z) in SPR.items()}                         # 스프링이 늦는 만큼 미리 목표를 준다
ANT = {'lean', 'nod', 'yaw', 'twist', 'sway'}
KEYS = ['L', 'R', 'foot_l', 'foot_r']; HSPR = (3.1, .56); FSPR = (7, .9); HLEAD = .115; FLEAD = .035
REL = np.array(M.SHAPE['relax'], float)
def layer(t):
    """겹치는 동작은 뒤 동작으로 부드럽게 넘긴다"""
    C = {c: 0. for c in CH}; H = {k: np.zeros(4) for k in KEYS}; S = [REL.copy(), REL.copy()]
    for j, (st, n, side, sp) in enumerate(plan):
        d = G.sample(n, (t - st) * sp, side)
        if d is None: continue
        wgt = 1.
        if j + 1 < len(plan): u = min(1, max(0, (t - plan[j + 1][0] + .10) / .34)); wgt = 1 - u * u * (3 - 2 * u)
        for c, v in d['ch'].items(): C[c] += v * wgt
        for k in KEYS: H[k] += np.array(d[k], float)[:4] * wgt
        for i, k in enumerate(('hl', 'hr')):
            nm, w = d[k]
            if nm: S[i] = S[i] + (np.array(M.SHAPE[nm], float) - S[i]) * w * wgt
    return C, H, S
def noise(t, s): return (math.sin(t * .83 + s) + .6 * math.sin(t * 1.37 + 2.1 * s) + .4 * math.sin(t * 2.21 + 3.7 * s)) / 2
class Sp:
    def __init__(s, x): s.x = np.array(x, float); s.v = np.zeros_like(s.x)
    def go(s, tgt, f, z, dt=1 / FPS, n=4):
        w = 2 * math.pi * f; h = dt / n
        for _ in range(n): s.v += (w * w * (np.asarray(tgt) - s.x) - 2 * z * w * s.v) * h; s.x = s.x + s.v * h
        return s.x
brng = np.random.default_rng(int(t0 * 10) + 7); blinks = []; b = t0 + brng.uniform(.8, 1.6)
while b < end: blinks.append(b); b += brng.uniform(1.9, 4.3) if brng.random() > .15 else .28          # 가끔 두 번 깜빡
for st, n, *_ in plan:
    if G.MO[n]['k'].get('yaw') or G.MO[n]['k'].get('twist') or G.MO[n]['k'].get('spin'): blinks.append(st + .16)     # 고개를 돌릴 때 눈을 깜빡인다
blinks = [q for q in sorted(blinks)]
def blink_v(t):
    v = 0.
    for bt in blinks:
        d = t - bt
        if 0 <= d < .06: v = max(v, d / .06)
        elif .06 <= d < .10: v = max(v, 1.)
        elif .10 <= d < .26: u = (d - .10) / .16; v = max(v, (1 - u) ** 1.6)
    return v
sac = []; g = t0 + .7                                          # 짧고 빠른 눈 움직임
while g < end: sac.append((g, brng.uniform(.35, .9), (brng.uniform(-.45, .45), brng.uniform(-.18, .22)))); g += brng.uniform(1.3, 3.0)
def sac_v(t): return next((np.array(p) for a, d, p in sac if a <= t < a + d), np.zeros(2))

M.build(); M.setup_render('host', res, spp)
f0 = int(round(t0 * FPS)); N = int(dur * FPS); SPc = {c: Sp(0.) for c in CH}; SPh = {k: Sp(np.zeros(4)) for k in KEYS}; SPs = [Sp(REL), Sp(REL)]; vz = Sp(0.); prevz = 0.; pvz = 0.; tm = time.time()
WARM = 12
for f in range(f0 - WARM, f0 + N):
    t = f / FPS; i = min(max(f, 0), N_all - 1); tk = float(talk[i]); val = {}; cache = {}
    def lay(tt):
        k = round(tt * 120); 
        if k not in cache: cache[k] = layer(k / 120)
        return cache[k]
    for c in CH:
        q = lay(t + LEAD[c])[0][c]
        if c in ANT: q = q - .16 * (lay(t + LEAD[c] + .15)[0][c] - q)
        if c in ('hop', 'spin'): val[c] = lay(t)[0][c]; continue
        val[c] = float(SPc[c].go(q, *SPR[c]))
    hv = {}
    for k in ('L', 'R'):
        q = lay(t + HLEAD)[1][k]; q = q - .13 * (lay(t + HLEAD + .13)[1][k] - q); beat = tk * .022 * math.sin(t * 7.1 + (0 if k == 'L' else 1.3))
        br = .010 * math.sin(2 * math.pi * t / 3.4); q = q + np.array([.012 * noise(t, 4 if k == 'L' else 9), 0, beat + br, 6 * noise(t, 2 if k == 'L' else 5)])
        hv[k] = SPh[k].go(q, *HSPR)
    for k in ('foot_l', 'foot_r'): hv[k] = SPh[k].go(lay(t + FLEAD)[1][k], *FSPR); hv[k][2] = max(0, hv[k][2])
    S = lay(t + .06)[2]; hs = [SPs[j].go(S[j], 5.0, .75) for j in (0, 1)]
    # 위아래 속도 변화 → 눌림·늘어남(착지 때 납작, 뛸 때 길쭉)
    z = val['hop'] - val['sink']; vel = (z - prevz) * FPS; acc = (vel - pvz) * FPS; prevz, pvz = z, vel; sq2 = float(vz.go(max(-.05, min(.06, acc * .0022)), 6, .5))
    brth = math.sin(2 * math.pi * t / 3.4); s2 = sac_v(t)
    lk = (max(-1, min(1, val['look'] + s2[0] * (1 - min(1, abs(val['look']) * 1.5)))), max(-1, min(1, val['looky'] + s2[1] * (1 - min(1, abs(val['looky']) * 1.5)))))
    bl = blink_v(t); o = float(sm[i]); op = min(1, max(o, val['mouth'] * (.55 + .45 * o) if tk > .1 else val['mouth'])); wk = max(bl, min(1, max(0, val['wink'])))
    if f < f0: continue
    fp = os.path.join(out, f'{f - f0:05d}.png')
    if os.path.exists(fp) and os.path.getsize(fp) > 1000 and '--resume' in sys.argv: continue
    kw = dict(open=op, round=float(vis[i, 1]) * min(1, o * 2.5), wide=float(vis[i, 2]) * min(1, o * 2.5), blink=(bl, wk), look=lk, brow=.15 + 1.3 * float(peak[i]) + .12 * tk + val['brow'],
           smile=max(-1.3, 1 + val['smile'] - .22 * o), lean=val['lean'] + 1.3 * noise(t, 1) + .8 * tk * math.sin(t * 3.3), nod=val['nod'] - 2.2 * tk * (.5 + .5 * math.sin(t * 5.2 + math.sin(t * 1.1))) + .5 * noise(t, 7),
           yaw=val['yaw'] + 2.6 * noise(t, 3), twist=val['twist'], sway=val['sway'] + .012 * noise(t * .7, 6), sink=max(0, val['sink'] + .006 + .006 * brth), hop=max(0, val['hop']), spin=val['spin'],
           squash=val['squash'] + sq2 - .007 * brth + .010 * o, bob=0., arm_l=tuple(hv['L']), arm_r=tuple(hv['R']), foot_l=tuple(hv['foot_l']), foot_r=tuple(hv['foot_r']), hand_l=hs[0], hand_r=hs[1],
           widen=max(0, val['widen']), brow_tilt=val['brow_tilt'], lid=max(0, val['lid'] + max(0, -lk[1]) * .16), squint=max(0, val['squint']), blush=val['blush'])
    M.pose(**{k: (tuple(float(q) for q in np.atleast_1d(v)) if isinstance(v, (tuple, list, np.ndarray)) else float(v)) for k, v in kw.items()})      # bpy 는 numpy 숫자를 못 받는 곳이 있다
    M.render(fp)
    if (f - f0) % 15 == 0: print(f - f0, '/', N, round(time.time() - tm), 's', flush=True)
print('done', N)
