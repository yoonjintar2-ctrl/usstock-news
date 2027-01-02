"""팔자수첩 쇼츠 엔진 — 그림(art) + 큰 제목 + 큰 자막 + 소품 움직임. 장면마다 style(sign 옛날 간판 | signdark 밝은 바탕 간판 | ink 민화 수첩 | photo 3D 디오라마)을 섞는다
python3 palja.py 대본.json 음성폴더 결과.mp4 [still 초,초,...]   → 결과.mp4, 결과.mp4.sheet.jpg, 결과-thumb.jpg
대본 줄 = [화면 자막 조각 '|', 읽는 말 조각 '|'](조각 수가 같아야 함). 자막은 실제 목소리의 말하는 구간에 맞춰 넘어간다."""
import sys, os, json, math, random, subprocess, hashlib, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly
H0 = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H0, '..', '..', '..'); KIT = os.environ.get('PIXEL_KIT', '/home/claude/pixel_kit'); sys.path.insert(0, KIT)
import narr_prep, bgm_kit
sys.path.insert(0, H0); import memo, chat                                      # 수첩 종이 마무리(발행인 2027-01-02)
SPEC, VO, OUT = sys.argv[1:4]; SP = json.load(open(SPEC, encoding='utf-8')); ART = os.path.join(R, 'video', 'palja', 'art')
W, H, FPS, SR, CX = 1080, 1920, 30, 48000, 535
cv2.setNumThreads(2); rng = random.Random(int(hashlib.md5(SP['vid'].encode()).hexdigest()[:8], 16))
PF = lambda w, s: ImageFont.truetype(os.path.join(R, 'assets', 'fonts', f'Pretendard-{w}.otf'), int(s))
def _serif(): 
    p = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
    for i in range(12):
        try: f = ImageFont.truetype(p, 20, index=i)
        except OSError: break
        if f.getname()[0].endswith('KR'): return p, i
    return None
SER = _serif() if os.path.exists('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc') else None
SF = lambda s: ImageFont.truetype(SER[0], int(s), index=SER[1]) if SER else PF('Bold', s)
C = dict(cream=(250, 240, 215), must=(252, 200, 62), ink=(43, 32, 24), red=(178, 42, 32), navy=(16, 26, 52), white=(255, 255, 255), green=(18, 74, 66), teal=(20, 60, 66))
eo = lambda u: 1 - (1 - min(1, max(0, u))) ** 3
def back(u): u = min(1, max(0, u)); c = 1.9; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
seg = lambda t, a, b: min(1, max(0, (t - a) / (b - a)))

# ---------------- 소리
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768
    return (x.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else x), w.getframerate()
def syl(s): return max(1, sum('가' <= c <= '힣' for c in s))
def chunks(x, disp, say):
    """조각 경계: 말하는 구간만 모은 시간에 글자 수로 나누고, 가까운 쉼이 있으면 그 쉼에 맞춘다"""
    h = int(.02 * SR); e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x), h)]); v = e > max(.012, e.max() * .07)
    gaps = []; i = 0
    while i < len(v):
        if not v[i]:
            j = i
            while j < len(v) and not v[j]: j += 1
            if j - i >= 5 and i > 0 and j < len(v): gaps.append(((i * .02), (j * .02)))
            i = j
        else: i += 1
    cv = np.cumsum(v) / max(1, v.sum()); n = [syl(s) for s in say]; tot = sum(n); acc = 0; b = [0.]
    for k in range(len(n) - 1):
        acc += n[k]; t = float(np.searchsorted(cv, acc / tot)) * .02; g = [q for q in gaps if abs((q[0] + q[1]) / 2 - t) < (.45 if say[k][-1] in ',.!?' else .22) and q[0] > b[-1] + .15]
        b.append(min(g, key=lambda q: abs((q[0] + q[1]) / 2 - t))[1] - .03 if g else max(t, b[-1] + .2))
    b.append(len(x) / SR); return [(b[i], b[i + 1], disp[i]) for i in range(len(disp))]
for q in SP['scenes']:
    if q.get('chat'): q.update(style='photo', small='', big='', parts=[], img='next')
    if q.get('ask'): q.update(style='ink', small='', big='', parts=[])
S = []; t = .12; voice = []
for i, sc in enumerate(SP['scenes']):
    st = 0. if i == 0 else t; ls = []
    if i: t += .20
    for j, (d, s) in enumerate(sc['lines']):
        x, sr = rd(f'{VO}/s{i:02d}_{j}_c1.wav'); x = narr_prep.clean(x, sr, s); x = np.asarray(x[0] if isinstance(x, tuple) else x, float); x = resample_poly(x, SR, sr)
        if j in sc.get('tel', []): from scipy.signal import butter, sosfilt; r0 = np.sqrt(np.mean(x ** 2)); x = sosfilt(butter(4, (420, 3000), 'band', fs=SR, output='sos'), x); x = np.tanh(x / max(1e-6, r0) * .9); x *= r0 / max(1e-6, np.sqrt(np.mean(x ** 2)))      # 전화기 속 목소리: "tel":[줄 번호]
        ls.append([(t + a, t + b, c) for a, b, c in chunks(x, d.split('|'), s.split('|'))]); voice.append((t, x)); t += len(x) / SR + sc.get('gap', .22)
    t += .10; S.append(dict(sc, t0=st, t1=t, ls=ls))
TOT = t + SP.get('tail', .25); S[-1]['t1'] = TOT + 1      # 마지막 말 뒤 0.35초에 뚝 끊는다(2026-12-27 발행인 참고 영상)
for s in S:                                                              # 짧은 틈에는 앞 자막을 유지
    f = [c for l in s['ls'] for c in l]; wh = [s.get('who', {}).get(str(i)) for i, l in enumerate(s['ls']) for c in l]      # 말하는 이가 바뀌는 데서는 자막을 합치지 않는다
    for a in range(len(f) - 1):
        if f[a + 1][0] - f[a][1] < .45: f[a] = (f[a][0], f[a + 1][0], f[a][2])
    a = 0                                                                 # 0.75초도 안 뜨는 조각은 옆 조각에 붙인다(어르신 읽기)
    while len(f) > 1 and a < len(f):
        if f[a][1] - f[a][0] < .75:
            c = [k for k in (a - 1, a) if 0 <= k < len(f) - 1 and wh[k] == wh[k + 1] and f[k + 1][0] - f[k][1] < .3 and len(f[k][2] + f[k + 1][2]) <= 13 and f[k][2][-1] not in '.?!']
            if c: k = min(c, key=lambda k: len(f[k][2] + f[k + 1][2])); f[k:k + 2] = [(f[k][0], f[k + 1][1], f[k][2] + ' ' + f[k + 1][2])]; wh[k:k + 2] = [wh[k]]; a = max(0, k); continue
        a += 1
    f[-1] = (f[-1][0], max(f[-1][1], s['t1']), f[-1][2]); s['cap'] = f
if SP.get('film'):
    n = 0
    for s in S: s['fi'] = n; n += len(s.get('shots', []))
    if 'shots' in sys.argv:                                              # 촬영 목록: palja.py 대본 음성 결과 shots → video/palja/film/KEY.json
        o = []
        for s in S:
            tb = [s['t0'] if i == 0 else s['ls'][p['line']][0][0] - .10 for i, p in enumerate(s.get('shots', []))] + [min(s['t1'], TOT)]
            for i, p in enumerate(s.get('shots', [])): o.append(dict({k: v for k, v in p.items() if k in ('set', 'frame', 'focus', 'zoom', 'cx', 'head', 'cast', 'objs', 'mood', 'door', 'doorstay')}, dur=round(tb[i + 1] - tb[i] + .4, 2)))
        os.makedirs(R + '/video/palja/film', exist_ok=True); json.dump(o, open(f"{R}/video/palja/film/{os.path.basename(SPEC)}", 'w'), ensure_ascii=False, indent=1); print('샷', len(o), '프레임', sum(round(x['dur'] * 15) + 1 for x in o)); sys.exit()
print('길이', round(TOT, 1), '초 · 장면', len(S)); 
if TOT > 59.5: sys.exit('!! 59초 초과')
def tone(f, d, dec, v): n = int(d * SR); q = np.arange(n) / SR; return v * np.sin(2 * np.pi * f * q * (1 - .15 * q / d)) * np.exp(-q / dec)
def whoosh(d=.38, v=.10): n = int(d * SR); z = np.random.default_rng(3).normal(0, 1, n); z = np.convolve(z, np.ones(14) / 14, 'same'); return v * z * np.sin(np.pi * np.arange(n) / n) ** 2 * 2.2
def sfx(k):                                                               # 샷 효과음 snd: door 문 벌컥 · sting 깜짝 · spark 반짝 · fail 허탈 · knock 똑똑 · tip 살금살금
    n = lambda d: np.arange(int(d * SR)) / SR; z = np.random.default_rng(8)
    if k == 'door': q = n(.5); b = np.convolve(z.normal(0, 1, len(q)), np.ones(30) / 30, 'same'); return 1.5 * b * np.exp(-q / .05) + .5 * np.sin(2 * np.pi * 75 * q * (1 - .3 * q)) * np.exp(-q / .11)
    if k == 'sting': q = n(.8); return sum(.10 * np.sin(2 * np.pi * f * q) * np.exp(-q / .28) * (1 + .3 * np.sin(2 * np.pi * 6 * q)) for f in (311, 440, 622, 932))
    if k == 'creak':                                                       # 문이 스르륵(끼이익) 열린다
        q = n(1.15); f = 210 + 120 * q + 22 * np.sin(2 * np.pi * 3.1 * q); g = np.sin(2 * np.pi * np.cumsum(f) / SR); g = np.tanh(4 * g) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(34 + 26 * q) / SR))); b = np.convolve(z.normal(0, 1, len(q)), np.ones(9) / 9, 'same'); return (.075 * np.convolve(g, np.ones(7) / 7, 'same') + .05 * b) * np.minimum(1, q / .15) * np.minimum(1, (1.15 - q) / .35)
    if k == 'spark':
        o = np.zeros(int(.9 * SR))
        for i, f in enumerate((1047, 1319, 1568, 2093, 2637)): x = tone(f, .5, .13, .09); a = int(i * .07 * SR); o[a:a + len(x)] += x
        return o
    if k == 'fail':
        o = np.zeros(int(1.5 * SR))
        for i, f in enumerate((392, 370, 349, 294)): d = .20 if i < 3 else .7; q = n(d); w = np.sin(2 * np.pi * f * q + (0 if i < 3 else 2.5 * np.sin(2 * np.pi * 6 * q))); x = .13 * (w + .4 * np.sin(4 * np.pi * f * q) + .2 * np.sin(6 * np.pi * f * q)) * np.minimum(1, q / .02) * np.minimum(1, (d - q) / .06); a = int(i * .23 * SR); o[a:a + len(x)] += x
        return o
    if k == 'poot':
        q = n(.55); f = 150 - 70 * q / .55 + 14 * np.sin(2 * np.pi * 9 * q); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(3 * np.sin(ph)) * (.65 + .35 * np.sin(2 * np.pi * 31 * q)); return .34 * np.convolve(x, np.ones(24) / 24, 'same') * np.minimum(1, q / .015) * np.exp(-q / .30)
    if k in ('knock', 'tip'):
        o = np.zeros(int(1.6 * SR))
        for i in range(2 if k == 'knock' else 4): x = tone(190 if k == 'knock' else 330 + 60 * (i % 2), .12, .03, .5 if k == 'knock' else .16); a = int(i * (.17 if k == 'knock' else .36) * SR); o[a:a + len(x)] += x
        return o
    return np.zeros(10)
def mix(path):
    N = int((TOT + .2) * SR); vo = np.zeros(N); fx = np.zeros(N)
    def put(a, tt, x): i = max(0, int(tt * SR)); q = x[:N - i]; a[i:i + len(q)] += q
    for tt, x in voice: put(vo, tt, x)
    vo *= .12 / max(1e-6, np.sqrt(np.mean(vo[np.abs(vo) > .01] ** 2)))
    for k, s in enumerate(S):
        if k: put(fx, s['t0'] - .16, whoosh())
        put(fx, s['t0'] + .12, tone(520, .16, .05, .10) + 0)
        if s.get('move') == 'beat': [put(fx, b, tone(62, .22, .07, .32)) or put(fx, b + .17, tone(55, .2, .06, .22)) for b in np.arange(s['t0'] + .5, s['t1'] - .3, .86)]
        for i, p in enumerate(s.get('shots', [])):
            if p.get('snd'): put(fx, (s['t0'] if i == 0 else s['ls'][p['line']][0][0] - .10) + p.get('sat', .02), sfx(p['snd']))
        if s.get('chat'): [put(fx, l[0][0] - .10, tone(880 if s['who'].get(str(j)) == s['chat']['me'] else 620, .16, .05, .16)) for j, l in enumerate(s['ls'])]; [put(fx, s['ls'][int(j)][0][0] - .10, sfx(v)) for j, v in s.get('snds', {}).items()]
        for (tx, ty, w_, li) in s.get('tags', []): put(fx, s['ls'][li][0][0], tone(740, .2, .06, .14))
    q = bgm_kit.bgm(SP.get('bgm', 'kalimba'), TOT); q = q[0] if isinstance(q, tuple) and np.ndim(q[0]) > 1 else q; q = np.asarray(q, float); q = q.T if q.ndim == 2 and q.shape[0] < 5 else q; q = q.mean(1) if q.ndim == 2 else q
    sr0 = bgm_kit.SR; q = resample_poly(q, SR // math.gcd(SR, sr0), sr0 // math.gcd(SR, sr0)) if sr0 != SR else q; q = np.pad(q, (0, max(0, N - len(q))))[:N]; q *= .026 / max(1e-6, np.sqrt(np.mean(q ** 2)))
    env = np.convolve(np.abs(vo), np.ones(SR // 5) / (SR // 5), 'same'); q *= 1 - .45 * np.clip(env / .05, 0, 1); q *= np.clip((TOT - np.arange(N) / SR) / .12, 0, 1)
    y = np.clip(vo + q + fx * .7, -1, 1); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype('<i2').tobytes()); w.close()

# ---------------- 글자 층(RGBA, 캐시)
def layer(t, f, c, sw=0, sc=None, sh=None, lead=1.16):
    rows = t.split('\n'); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); w = int(max(d0.textlength(r, font=f) for r in rows)) + 2 * sw + 40; lh = f.size * lead; h = int(lh * len(rows)) + 2 * sw + 50
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for dy, col, s_ in ([(sh[0], sh[1], sw)] if sh else []) + [(0, c, sw)]:
        for i, r in enumerate(rows): d.text((w / 2, sw + 20 + lh * (i + .5) + dy), r, font=f, fill=col, anchor='mm', stroke_width=s_, stroke_fill=(sh[1] if dy else sc) if s_ else None)
    a = np.array(im)
    if sw and sc:                                                        # ㅇ·ㅁ 안쪽에 남는 바늘구멍을 외곽선 색으로 메움
        m = (a[..., 3] < 250).astype('uint8'); n, lb, stt, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        for i in range(1, n):
            if stt[i][4] < f.size * f.size * .05 and stt[i][0] > 1 and stt[i][1] > 1: q = lb == i; al = a[q][:, 3:4] / 255; a[q] = np.concatenate([a[q][:, :3] * al + np.array(sc) * (1 - al), np.full((q.sum(), 1), 255)], 1)
    return a
def fit(t, fn, size, mw):
    d = ImageDraw.Draw(Image.new('L', (4, 4)))
    while max(d.textlength(r, font=fn(size)) for r in t.split('\n')) > mw: size -= 3
    return fn(size)
def paste(fr, a, x, y, s=1., al=1., rot=0.):
    if al <= .01 or s <= .02: return
    if rot:
        h, w = a.shape[:2]; m = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s); D = int(math.hypot(w, h) * max(s, 1)) + 4; m[0, 2] += D / 2 - w / 2; m[1, 2] += D / 2 - h / 2; a = cv2.warpAffine(a, m, (D, D), flags=cv2.INTER_LINEAR)
    elif abs(s - 1) > .004: a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    h, w = a.shape[:2]; x0 = int(round(x - w / 2)); y0 = int(round(y - h / 2)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    p = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; k = cv2.cvtColor(cv2.convertScaleAbs(p[..., 3], alpha=al), cv2.COLOR_GRAY2BGR); q = fr[Y0:Y1, X0:X1]
    fr[Y0:Y1, X0:X1] = cv2.add(cv2.multiply(p[..., :3], k, scale=1 / 255), cv2.multiply(q, 255 - k, scale=1 / 255))
STY = dict(
 sign=dict(small=lambda t: layer(t, fit(t, lambda s: PF('ExtraBold', s), 74, 800), C['cream']), big=lambda t: layer(t, fit(t, lambda s: PF('Black', s), 150, 860), C['must'], sh=(9, C['teal'])), badge=(C['cream'], C['red'])),
 signdark=dict(small=lambda t: layer(t, fit(t, lambda s: PF('ExtraBold', s), 74, 800), C['green']), big=lambda t: layer(t, fit(t, lambda s: PF('Black', s), 150, 860), C['red'], sh=(8, C['cream'])), badge=(C['green'], C['cream'])),
 ink=dict(small=lambda t: layer(t, fit(t, SF, 72, 760), C['red']), big=lambda t: layer(t, fit(t, SF, 128, 800), C['ink']), badge=(C['red'], C['cream'])),
 pop=dict(small=lambda t: layer(t, fit(t, lambda s: PF('ExtraBold', s), 76, 800), C['white'], 9, C['navy']), big=lambda t: layer(t, fit(t, lambda s: PF('Black', s), 150, 860), C['must'], 13, C['navy']), badge=((214, 44, 44), C['white'])),
 photo=dict(small=lambda t: layer(t, fit(t, lambda s: PF('ExtraBold', s), 76, 800), C['white'], 9, C['ink']), big=lambda t: layer(t, fit(t, lambda s: PF('Black', s), 136, 850), C['must'], 12, C['ink']), badge=((214, 72, 40), C['white'])))
_c = {}
def cached(k, fn): 
    if k not in _c: _c[k] = fn()
    return _c[k]
def badge(st):
    return memo.tag()
    bg, fg = STY[st]['badge']; f = PF('ExtraBold', 42); im = Image.new('RGBA', (250, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 6, 242, 78), 36, fill=bg); d.text((125, 41), '소곤수첩', font=f, fill=fg, anchor='mm'); return np.asarray(im)
def caption(t):
    return layer(t, fit(t, lambda s: PF('Black', s), 136, 760), C['white'], 15, C['navy'])
def cardtag(t, serif=True):
    t = t.replace('|', '\n'); f = fit(t, SF, 92, 420); return layer(t, f, C['red'], lead=1.12)
# 소품 조각
def spr(kind, col, z=72):
    k = 4; im = Image.new('RGBA', (z * k, z * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = z * k; c = q / 2
    if kind == 'heart': d.polygon([(c + q * .029 * 16 * math.sin(a) ** 3, c - q * .029 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 90)], fill=col)
    elif kind == 'coin': d.ellipse((q * .08, q * .08, q * .92, q * .92), fill=(166, 112, 20)); d.ellipse((q * .13, q * .10, q * .90, q * .87), fill=col); d.rectangle((q * .40, q * .38, q * .62, q * .60), fill=(120, 80, 14))
    elif kind == 'leaf':
        P = []
        for a, r in ((90, .47), (68, .24), (50, .40), (30, .20), (8, .44), (-14, .18), (-48, .30), (-84, .10), (-96, .10), (-132, .30), (-166, .18), (172, .44), (150, .20), (130, .40), (112, .24)): P.append((c + q * r * math.cos(math.radians(a)), c - q * r * math.sin(math.radians(a))))
        d.polygon(P, fill=col); d.line((c, c, c, q * .95), fill=col, width=int(q * .03))
    elif kind == 'petal': d.ellipse((q * .3, q * .12, q * .7, q * .88), fill=col)
    return np.asarray(im.resize((z, z), Image.LANCZOS))
def parts(s, k):
    st = s['style']; r = random.Random(k * 7 + 1)
    if s.get('ask') or s.get('props') or s.get('rows') or s.get('cast') or s.get('shots'): return []
    kd = 'heart' if s['img'] in ('heart', 'hand', 'summit') else dict(sign='coin', signdark='petal', ink='petal', photo='leaf')[st]
    if s['img'] == 'next' or s['img'] == 'advice': return []
    cl = dict(heart=[(232, 62, 74), (244, 120, 130)], coin=[(246, 190, 52)], leaf=[(214, 84, 36), (232, 140, 44), (190, 48, 34)], petal=[(236, 150, 140), (250, 236, 214)])[kd]
    return [dict(a=spr(kd, r.choice(cl), r.choice((48, 64, 84))), x=r.choice((r.uniform(20, 120), r.uniform(960, 1060))), ph=r.uniform(0, 1), sp=r.uniform(.10, .17), sw=r.uniform(10, 34), rv=r.uniform(-60, 60), up=kd == 'heart') for _ in range(8 if kd != 'coin' else 7)]
# ---------------- 그림
IMG = {}
def art(n):
    if n not in IMG: IMG[n] = cv2.cvtColor(cv2.imread(f'{ART}/{n}.jpg'), cv2.COLOR_BGR2RGB)
    return IMG[n]
# 소품 장면(props): 무료 3D 소품(video/palja/props, MIT)을 단색 바탕 위에 크게. {"e":"1f9b5","x":.5,"y":.5,"s":560,"m":"shake","line":0}
BGS = dict(night=((16, 22, 48), (44, 30, 78)), danger=((70, 10, 20), (168, 32, 38)), teal=((10, 62, 74), (28, 124, 128)), must=((206, 138, 24), (246, 190, 66)), cream=((240, 224, 192), (252, 244, 226)), plum=((58, 18, 66), (142, 50, 110)), forest=((14, 56, 40), (52, 120, 74)), rose=((176, 60, 84), (238, 140, 140)))
def backdrop(n):
    if ('bg', n) not in IMG:
        a, b = (np.array(c, 'float32') for c in BGS[n]); yy, xx = np.mgrid[0:H, 0:W].astype('float32'); g = np.clip(1 - np.hypot((xx - CX) / 900, (yy - 960) / 1050), 0, 1)[..., None]
        z = (a + (b - a) * g) + np.random.default_rng(2).normal(0, 1.2, (H, W, 1)).astype('float32'); IMG[('bg', n)] = np.clip(z, 0, 255).astype('uint8')
    return IMG[('bg', n)]
def prop(e, z):
    k = ('pr', e, z)
    if k not in IMG:
        im = Image.open(f'{ART}/../{e}.webp' if e.startswith('cut/') else f'{ART}/../props/{e}.webp').convert('RGBA'); a = np.array(im, 'float32'); a[..., :3] *= a[..., 3:] / 255; a = cv2.resize(a, (z, z), interpolation=cv2.INTER_CUBIC); al = np.clip(a[..., 3:], 0, 255); rgb = a[..., :3] / np.maximum(al, 1) * 255
        rgb = rgb * 1.3 - cv2.GaussianBlur(rgb, (0, 0), z / 150) * .3; q = np.concatenate([np.clip(rgb, 0, 255), np.clip((al - 90) * 3.2 + 90, 0, 255)], 2).astype('uint8'); pad = z // 8; q = cv2.copyMakeBorder(q, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        sh = cv2.GaussianBlur(q[..., 3], (0, 0), z / 22).astype('float32') * .42; sh = np.roll(sh, z // 20, 0); A = q[..., 3:].astype('float32') / 255; o = np.zeros_like(q); o[..., 3] = np.clip(A[..., 0] * 255 + sh * (1 - A[..., 0]), 0, 255); o[..., :3] = (q[..., :3] * A * 255 / np.maximum(o[..., 3:], 1)).clip(0, 255); IMG[k] = o
    return IMG[k]
EX3 = f'{ART}/../props/ex3d'
def exframe(nm, u, z):
    """설명용 3D(kit/zoo/EXPLAIN3D.md): 정상→문제로 한 번 움직이고 끝 모습에 멈춘다. props 에 {"e":"ex3d/vessel","wait":1.0,"spd":1.0}"""
    k = ('ex', nm)
    if k not in IMG:
        for q in [q for q in IMG if q[0] in ('ex', 'exf')]: IMG.pop(q)
        b = subprocess.check_output(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', f'{EX3}/{nm}.webm', '-pix_fmt', 'rgba', '-f', 'rawvideo', '-']); IMG[k] = np.frombuffer(b, 'uint8').reshape(-1, 1080, 1080, 4)
    i = int(np.clip(u * 15, 0, len(IMG[k]) - 1)); f = ('exf', nm, z, i)
    if f not in IMG: IMG[f] = cv2.resize(IMG[k][i], (z, z), interpolation=cv2.INTER_AREA)
    return IMG[f]
def rowcard(s, T, fr):
    """정리표: rows=[[왼쪽,오른쪽],…]. 처음부터 다 보이고(멈춰 놓고 읽게) 읽는 줄(rl=[줄 번호…])만 노랗게"""
    R_ = s['rows']; n = len(R_); y0, y1 = 520, 1330; h = min(150, (y1 - y0 - 40) / n); top = (y0 + y1) / 2 - h * n / 2; k = ('rc', str(R_)); x0, x1 = 76, 994
    if k not in IMG:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((x0, top - 24, x1, top + h * n + 24), 34, fill=(255, 253, 246, 255))
        lw = 360 if any(len(r) > 1 and r[1] for r in R_) else 880; fl = min((fit(r[0], lambda z: PF('Black', z), int(h * .52), lw) for r in R_), key=lambda f: f.size); fr2 = [r[1] for r in R_ if len(r) > 1 and r[1]]; fg = min((fit(r, lambda z: PF('ExtraBold', z), int(h * .46), 455) for r in fr2), key=lambda f: f.size) if fr2 else None
        for i, r in enumerate(R_):
            y = top + h * (i + .5)
            if i: d.line((x0 + 30, top + h * i, x1 - 30, top + h * i), fill=(222, 212, 190, 255), width=3)
            if len(r) > 1 and r[1]: d.text((x0 + 36, y), r[0], font=fl, fill=C['ink'], anchor='lm'); d.text((x1 - 36, y), r[1], font=fg, fill=C['red'], anchor='rm')
            else: d.text((CX, y), r[0], font=fl, fill=C['ink'], anchor='mm')
        IMG[k] = np.asarray(im)
    paste(fr, IMG[k], W / 2, H / 2)
    for i, li in enumerate(s.get('rl', [])):
        a = s['ls'][li][0][0]; b = s['ls'][s['rl'][i + 1]][0][0] if i + 1 < len(s['rl']) else 1e9
        if a <= T < b: ya, yb = int(top + h * i) + 4, int(top + h * (i + 1)) - 4; q = fr[ya:yb, x0 + 14:x1 - 14]; fr[ya:yb, x0 + 14:x1 - 14] = cv2.multiply(q, np.full_like(q, (255, 226, 120)), scale=1 / 255)
    return fr
# 3D 동물 클립(cast): video/palja/clips/캐릭터_동작.webm (투명, 15fps, releases/zoo-clips). {"c":"tiger","a":"laugh","x":.5,"y":.72,"h":900,"line":0,"flip":0,"loop":1}  y = 발바닥 위치
CLIPS = os.path.join(R, 'video', 'palja', 'clips')
def clip(c, a, h):
    """원본 크기로 최근 4개만 들고 있다가(메모리), 쓸 때 한 장씩 키운다"""
    k = ('clip', c, a)
    if k not in IMG:
        f = f'{CLIPS}/{c}_{a}.webm'
        if not os.path.exists(f): sys.exit('!! 클립 없음: ' + f)
        w0, h0 = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f]).decode().strip().split(',')[:2])
        old = [q for q in IMG if q[0] == 'clip']; [IMG.pop(q) for q in old[:max(0, len(old) - 3)]]
        b = subprocess.check_output(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', f, '-pix_fmt', 'rgba', '-f', 'rawvideo', '-']); IMG[k] = np.frombuffer(b, 'uint8').reshape(-1, h0, w0, 4)
    return IMG[k]
def upsize(im, h):
    h0, w0 = im.shape[:2]; s = h / h0; o = cv2.resize(im, (int(w0 * s), h), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    if s > 1.15: rgb = o[..., :3]; o[..., :3] = cv2.addWeighted(rgb, 1.35, cv2.GaussianBlur(rgb, (0, 0), 1.6), -.35, 0)      # 키운 만큼 또렷하게
    return o
LOOP = ('walk', 'run', 'sneak', 'idle', 'dance', 'doze')
def clipframe(q, a, u):
    """감정이 풀려 멍하게 서는 구간 없이: 시작 동작 뒤에는 가운데 구간을 오가며 유지. 걷기류는 그대로 반복"""
    L = len(q); n = int(u * 15)
    if a in LOOP: return q[n % L]
    e0, e1 = int(L * .34), int(L * .78)
    if n < e1: return q[n]
    m = (n - e1) % (2 * (e1 - e0)); return q[e1 - m if m <= e1 - e0 else e0 + m - (e1 - e0)]
def castdraw(fr, s, T, items=None, tb=None):
    for i, p in enumerate(items if items is not None else s.get('cast', [])):
        b = (s['ls'][p['line']][0][0] - .1 if 'line' in p else s['t0']) if tb is None else tb + p.get('at', 0)
        if T < b: continue
        u = T - b; h = int(p.get('h', 1000) * 1.25); q = clip(p['c'], p['a'], h); im = upsize(clipframe(q, p['a'], u + p.get('skip', 0)), h); im = im[:, ::-1] if p.get('flip') else im; x, y = (p['x'] + p.get('dx', 0) * u) * W, p['y'] * H
        if p.get('tint'): im = im.copy(); im[..., :3] = cv2.transform(im[..., :3], np.diag(p['tint']).astype('float32'))
        sw = int(h * .20); y0, y1, x0, x1 = int(max(0, y - 60)), int(min(H, y + 60)), int(max(0, x - sw * 1.3)), int(min(W, x + sw * 1.3))      # 바닥 그림자
        if y1 > y0 and x1 > x0: yy, xx = np.mgrid[y0:y1, x0:x1].astype('float32'); g = np.clip(1 - np.hypot((xx - x) / (sw * 1.2), (yy - y) / 44), 0, 1) ** 1.3 * (.62 if items is not None else .45); fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - g[..., None])).astype('uint8')
        paste(fr, im, x, y - h * .5 + h * .105, s=max(.05, back(u / .3)) if 'line' in p and tb is None else 1.)
    return fr
# 무대 연출(shots): 장면 안에서 줄마다 무대·인물·카메라를 바꾼다. {"line":0,"set":"hall","cast":[…],"z":[1,1.06],"c":[.5,.45],"shake":0,"ov":[소품]}  무대 그림은 releases/zoo-sets
SETS = os.path.join(R, 'video', 'palja', 'sets'); TINT = dict(hall=(.80, .80, .98), room=(1.0, .90, .80), living=(1.03, 1.0, .95))
def setimg(n, blur):
    k = ('set', n, blur)
    if k not in IMG:
        g = cv2.imread(f'{SETS}/{n}.jpg')
        if g is None: sys.exit('!! 무대 없음: ' + n)
        g = cv2.cvtColor(cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB); IMG[k] = cv2.GaussianBlur(g, (0, 0), blur) if blur else g
    return IMG[k]
FILM = os.path.join(R, 'video', 'palja', 'filmed'); FKEY = os.path.basename(SPEC)[:-5]
SETOF = {n: (p.get('set'), p.get('mood')) for n, p in enumerate([p for s in SP['scenes'] for p in s.get('shots', [])])} if SP.get('film') else {}; GR = {}
def grade(i):
    k = SETOF[i]
    if k not in GR: import grade as _g; GR[k] = _g.Grade(k[0], k[1])
    return GR[k]
def film(i, u, need=0):
    """무대 안에서 직접 촬영한 샷(kit/zoo/film.py, releases/zoo-film). 최근 2개만 들고 있는다"""
    k = ('film', i)
    if k not in IMG:
        f = f'{FILM}/{FKEY}_s{i:02d}.mp4'
        if not os.path.exists(f): sys.exit('!! 촬영본 없음: ' + f)
        old = [q for q in IMG if q[0] == 'film']; [IMG.pop(q) for q in old[:max(0, len(old) - 1)]]
        c = cv2.VideoCapture(f); a = []
        while True:
            ok, x = c.read()
            if not ok: break
            x = cv2.resize(x[4:-4, 3:-3], (W, H), interpolation=cv2.INTER_CUBIC); a.append(cv2.imencode('.jpg', x, [1, 97])[1])     # 합성 가장자리 몇 줄 버림
        IMG[k] = a
    a = IMG[k]; u *= min(1, len(a) / 15 / need) if need else 1          # 목소리가 촬영본보다 길면 그만큼 천천히
    return cv2.cvtColor(cv2.imdecode(a[min(len(a) - 1, max(0, int(u * 15)))], 1), cv2.COLOR_BGR2RGB) if SETOF.get(i) is None else cv2.cvtColor(grade(i)(cv2.imdecode(a[min(len(a) - 1, max(0, int(u * 15)))], 1), int(u * 15)), cv2.COLOR_BGR2RGB)
def shottimes(s):
    L = s['shots']; tb = [s['t0'] if i == 0 else s['ls'][p['line']][0][0] - .10 for i, p in enumerate(L)]; return tb + [min(s['t1'], TOT)]
def shotdraw(s, T):
    if s.get('fi') is not None:
        L = s['shots']; tb = shottimes(s); i = max(k for k in range(len(L)) if tb[k] <= T + 1e-6 or k == 0); p = L[i]; u = seg(T, tb[i], tb[i + 1]); fr = film(s['fi'] + i, T - tb[i], tb[i + 1] - tb[i]); z0, z1 = p.get('z', (1, 1.04)); z = z0 + (z1 - z0) * (u * u * (3 - 2 * u)); a = T - tb[i]; sh = 14 * math.exp(-a * 5) if p.get('shake') else 0; cx, cy = p.get('ct', (.5, .45))
        return cv2.warpAffine(fr, np.float32([[z, 0, cx * W * (1 - z) + sh * math.sin(a * 70)], [0, z, cy * H * (1 - z) + sh * math.cos(a * 61)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    L = s['shots']; tb = [s['t0'] if i == 0 else s['ls'][p['line']][0][0] - .10 for i, p in enumerate(L)]; i = max(k for k in range(len(L)) if tb[k] <= T + 1e-6 or k == 0); p = L[i]; b = tb[i]; e = tb[i + 1] if i + 1 < len(L) else min(s['t1'], TOT); u = seg(T, b, e); big = max([c['h'] for c in p.get('cast', [])] or [1000])
    fr = setimg(p['set'], round(max(0, (big - 1150) / 110), 1)).copy(); bz = 1 + max(0, big - 1100) / 1100 * .55                                                     # 가까이 잡을수록 배경도 커지고 흐려진다
    if bz > 1.01: M = np.float32([[bz, 0, W * .5 * (1 - bz)], [0, bz, H * .52 * (1 - bz)]]); fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    for o in p.get('ov0', []): paste(fr, prop(o['e'], int(o['s'])), o['x'] * W, o['y'] * H)
    fr = castdraw(fr, s, T, [dict(c, tint=c.get('tint', TINT.get(p['set'], (1, 1, 1)))) for c in p.get('cast', [])], b)
    for k, o in enumerate(p.get('ov', [])): w = T - b - o.get('at', .12); paste(fr, prop(o['e'], int(o['s'])), o['x'] * W, o['y'] * H + 10 * math.sin(T * 2.2 + k), s=max(.02, back(w / .3)) if w > 0 else 0, rot=o.get('r', 0) + 3 * math.sin(T * 2 + k))
    z0, z1 = p.get('z', (1, 1.05)); z = z0 + (z1 - z0) * (u * u * (3 - 2 * u)); cx, cy = p.get('c', (.5, .42)); a = T - b; sh = 14 * math.exp(-a * 5) if p.get('shake') else 0
    M = np.float32([[z, 0, cx * W * (1 - z) + sh * math.sin(a * 70)], [0, z, cy * H * (1 - z) + sh * math.cos(a * 61)]]); return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def propscene(s, T):
    fr = backdrop(s.get('bg', 'night')).copy(); dk = s.get('bg') not in ('cream', 'must'); t0 = s['t0']
    if s.get('disc', 1): r = int(400 + 14 * math.sin(T * 1.6)); o = fr.copy(); cv2.circle(o, (CX, 960), r, (255, 255, 255) if dk else (214, 150, 60), -1, cv2.LINE_AA); fr = cv2.addWeighted(o, .10 if dk else .22, fr, .90 if dk else .78, 0)
    if s.get('rows'): fr = rowcard(s, T, fr)
    for i, p in enumerate(s['props']):
        b = s['ls'][p['line']][0][0] - .05 if 'line' in p else t0 + .06 * i - (1.5 if s is S[0] else 0)
        if T < b: continue
        u = T - b; k = back(u / .36); x, y, ro = p['x'] * W, p['y'] * H, p.get('r', 0); m = p.get('m', 'float'); z = 1.
        if m == 'float': y += 12 * math.sin(T * 2 + i); ro += 2 * math.sin(T * 1.6 + i)
        elif m == 'shake': g = 1 if (u % 1.5) < .55 else 0; x += g * 9 * math.sin(T * 52); ro += g * 2.2 * math.sin(T * 47)
        elif m == 'beat': q = u % .86; z = 1 + .09 * (math.exp(-q * 9) + .7 * math.exp(-max(0, q - .17) * 9) * (q > .17))
        elif m == 'rock': ro += 9 * math.sin(T * 2.6 + i)
        elif m == 'walk': x += (u * p.get('v', 40)); y -= abs(16 * math.sin(T * 5)); ro += 4 * math.sin(T * 5)
        elif m == 'grow': z = 1 + .10 * min(1, u / 3)
        if p['e'].startswith('ex3d/') and os.path.exists(f"{ART}/../props/{p['e']}.webm"): paste(fr, exframe(p['e'][5:], (u - p.get('wait', .9)) * p.get('spd', 1.), int(p.get('s', 860))), x, y, s=max(.03, k * z), rot=0 if m == 'float' else ro); continue
        paste(fr, prop(p['e'], int(p.get('s', 520))), x, y, s=max(.03, k * z), rot=ro)
    return fr
def cam(s, T): return shotdraw(s, T) if s.get('shots') else castdraw(cam0(s, T).copy(), s, T) if s.get('cast') else cam0(s, T)
def cam0(s, T):
    if s.get('props') or s.get('rows') or (s.get('cast') and not s.get('img')): return propscene(dict(s, props=s.get('props', []), disc=0) if s.get('rows') else dict(s, props=s.get('props', [])), T)
    g = art(s['img']); L = min(s['t1'], TOT) - s['t0']; u = seg(T, s['t0'], s['t0'] + L); tt = T - s['t0']; m = s.get('move', 'in'); z, dx, dy, ro = 1.04, 0, 0, 0
    if m == 'in': z = 1.03 + .07 * u
    elif m == 'out': z = 1.12 - .09 * u
    elif m == 'pop': z = 1.03 + .05 * u + .06 * (1 - eo(tt / .5))
    elif m == 'up': z = 1.09; dy = 34 - 68 * u
    elif m == 'pan': z = 1.13; dx = 62 - 124 * u
    elif m == 'sway': z = 1.12; ro = 1.7 * math.sin(tt * 2.3); dx = 16 * math.sin(tt * 2.3 + .6)
    elif m == 'beat': p = (tt - .5) % .86; z = 1.05 + .022 * (math.exp(-p * 9) + .7 * math.exp(-max(0, p - .17) * 9) * (p > .17)) + .03 * u
    elif m == 'gossip': z = 1.30 + .05 * u; dy = -150; dx = 26 * math.sin(tt * 1.5); ro = .6 * math.sin(tt * 3)
    elif m == 'still': z = 1.015 + .015 * u
    dy += s.get('dy', 0); z *= W / g.shape[1]; M = cv2.getRotationMatrix2D((g.shape[1] / 2, g.shape[0] / 2), ro, z); M[0, 2] += W / 2 - g.shape[1] / 2 + dx; M[1, 2] += H / 2 - g.shape[0] / 2 + dy
    return cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
SHADE = {}
def shade(fr, st):
    if st not in ('photo',): return fr
    if 'p' not in SHADE:
        y = np.arange(H); a = np.clip(1 - np.abs(y - 270) / 330, 0, 1) ** .8 * .50 + np.clip(1 - np.abs(y - 1370) / 230, 0, 1) * .22; SHADE['p'] = np.repeat(np.repeat(((1 - a) * 255).astype('uint8')[:, None], W, 1)[..., None], 3, 2)
    return cv2.multiply(fr, SHADE['p'], scale=1 / 255)
PT = [parts(s, k) for k, s in enumerate(S)]
def scene(k, T):
    s = S[k]; st = s['style']
    if s.get('ask'):
        fr = memo.page(W, H, s['ask'], T - s['t0'], .35)
        for a0, b0, c in s['cap']:
            if a0 <= T < b0: paste(fr, cached(('c', c), lambda: caption(c)), CX, 1360); break
        if SP.get('note') and T > TOT - 2.4: paste(fr, cached(('n', 'ink'), lambda: layer(SP['note'], PF('Bold', 42), C['ink'])), CX, 1480, al=.85)
        return fr
    if s.get('chat'):
        fr = chat.page(s, T, k == 0, lambda e, z: prop(e, z)); paste(fr, cached('b', lambda: badge(st)), 160, 190, s=.82)
        if SP.get('note') and T > TOT - 2.4: paste(fr, cached(('n', 'ink'), lambda: layer(SP['note'], PF('Bold', 42), C['ink'])), CX, 1480, al=.85)
        return fr
    fr = shade(cam(s, T), st); tt = T - s['t0'] + (1.5 if k == 0 else 0); E = STY[st]
    for p in PT[k]:
        v = (p['ph'] + (T) * p['sp']) % 1; y = (H + 80 - v * (H + 160)) if p['up'] else (-80 + v * (H + 160)); x = p['x'] + p['sw'] * math.sin(T * 1.3 + p['ph'] * 9)
        paste(fr, p['a'], x, y, al=.9, rot=(p['rv'] * T) % 360 if not p['up'] else 10 * math.sin(T * 2 + p['ph'] * 6))
    paste(fr, cached('b' + st, lambda: badge(st)), CX, 186)
    a = cached(('s', st, s['small']), lambda: E['small'](s['small'])); u = eo(tt / .28); paste(fr, a, CX, 270 + (1 - u) * 24, al=u)
    a = cached(('g', st, s['big']), lambda: E['big'](s['big'])); u = back((tt - .10) / .34) if tt > .10 else 0; paste(fr, a, CX, 398, s=max(.02, u))
    if s.get('years'):
        a = cached(('y', st, s['years']), lambda: layer(s['years'], fit(s['years'], lambda z: PF('Black', z), 146, 880), C['white'] if st == 'sign' else C['ink'])); u = back((tt - .30) / .34) if tt > .30 else 0; paste(fr, a, CX, 610, s=max(.02, u))
        a = cached('yy' + st, lambda: layer('년생', PF('ExtraBold', 72), C['cream'] if st == 'sign' else C['ink'])); paste(fr, a, CX, 742, al=eo((tt - .5) / .3))
    for tx, ty, w, li in s.get('tags', []):
        t0 = s['ls'][li][0][0]
        if T >= t0 - .05: paste(fr, cached(('t', w), lambda: cardtag(w)), tx * W, ty * H + s.get('dy', 0), s=max(.02, back((T - t0 + .05) / .3)))
    if SP.get('note') and T > TOT - 2.4: paste(      # 하단 문구는 끝에 한 번만(2026-12-27 발행인)
        fr, cached(('n', st), lambda: layer(SP['note'], PF('Bold', 42), C['white'] if st in ('sign', 'photo', 'pop') else C['ink'], 4 if st in ('sign', 'photo', 'pop') else 0, C['ink'])), CX, s.get('capy', 1350) + 106, al=.85 * min(1, (T - TOT + 2.4) / .4))
    for li, nm in s.get('who', {}).items():                                 # 대사 이름표: who={"줄 번호":"남편"}
        q = s['ls'][int(li)]
        if q[0][0] - .02 <= T < q[-1][1] + .1:
            def chip(): f = PF('ExtraBold', 50); w = int(f.getlength(nm)) + 64; im = Image.new('RGBA', (w, 86), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w - 3, 83), 38, fill=C['must'], outline=C['navy'], width=5); d.text((w / 2, 43), nm, font=f, fill=C['navy'], anchor='mm'); return np.asarray(im)
            paste(fr, cached(('w', nm), chip), CX, s.get('capy', 1350) - 134, s=max(.02, back((T - q[0][0] + .02) / .25)))
    for a0, b0, c in s['cap']:
        if a0 <= T < b0: u = seg(T, a0, a0 + .13); paste(fr, cached(('c', c), lambda: caption(c)), CX, s.get('capy', 1350), s=.86 + .14 * back(u)); break
    return fr
TRN = ['flip', 'slide', 'ink', 'zoom']; tr = [None]; [tr.append(rng.choice([x for x in (['flip', 'ink'] if S[k]['style'] == 'ink' else TRN) if x != tr[-1]])) for k in range(1, len(S))]
_n = cv2.resize(np.random.default_rng(5).random((24, 14), dtype='float32'), (W, H), interpolation=cv2.INTER_CUBIC); NOI = ((_n * .45 + np.linspace(0, 1, H, dtype='float32')[:, None] * .55))
NOI = (NOI - NOI.min()) / (NOI.max() - NOI.min()); D = .34
def frame(T):
    k = max(i for i, s in enumerate(S) if s['t0'] <= T + 1e-6 or i == 0); s = S[k]
    if k == 0 or T - s['t0'] >= D: return scene(k, T)
    u = (T - s['t0']) / D; e = u * u * (3 - 2 * u); b = scene(k, T); o = scene(k - 1, s['t0'] - 1e-3); m = tr[k]
    if m == 'flip':
        w = max(2, int(W * (1 - e))); q = cv2.resize(o, (w, H), interpolation=cv2.INTER_LINEAR); q = cv2.convertScaleAbs(q, alpha=1 - .35 * e); b[:, :w] = q; x1 = min(W, w + 46); 
        if x1 > w: g = np.linspace(.55, 1, x1 - w, dtype='float32')[None, :, None]; b[:, w:x1] = (b[:, w:x1] * g).astype('uint8')
        return b
    if m == 'slide': y = int(H * (1 - e)); f = np.empty_like(b); f[:y] = o[H - y:] if y else f[:0]; f[y:] = b[:H - y]; return f
    if m == 'ink': a = np.clip((e * 1.25 - NOI) / .12, 0, 1); a = cv2.merge([(a * 255).astype('uint8')] * 3); return cv2.add(cv2.multiply(b, a, scale=1 / 255), cv2.multiply(o, 255 - a, scale=1 / 255))
    z = 1 + .5 * e; M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); return cv2.addWeighted(cv2.warpAffine(o, M, (W, H)), 1 - e, b, e, 0)
def thumb(p):
    q = SP['thumb']; st = q['style']; fr = propscene(dict(q, t0=-9, ls=[], disc=1), 0.) if q.get('props') else shade(film(q['film'], q.get('at', 1.)), st) if q.get('film') is not None else shade(shotdraw(dict(q, t0=0, t1=3, ls=[], shots=[q]), 1.1), st) if q.get('set') else shade(cv2.resize(art(q['img']), (W, H), interpolation=cv2.INTER_AREA), st); f = lambda t, z, c, n, b: layer(t, fit(t, lambda s: PF('Black', s), z, 960), c, n, b)
    dk = C['ink'] if st == 'photo' else C['navy'] if st == 'pop' else C['teal']; paste(fr, f(q['top'], 130, C['white'], 14, dk), 540, 250); paste(fr, f(q['big'], 190, C['must'], 18, dk), 540, 440); paste(fr, f(q['small'], 150, C['white'], 18, C['red']), 540, 1560 if st in ('photo', 'pop') else 1655)
    Image.fromarray(fr).save(p, quality=92)
if __name__ == '__main__':
    base = OUT[:-4]
    if len(sys.argv) > 5 and sys.argv[4] == 'still':
        fs = [cv2.resize(frame(float(x)), (360, 640), interpolation=cv2.INTER_AREA) for x in sys.argv[5].split(',')]; thumb(base + '-thumb.jpg'); fs.append(cv2.resize(cv2.cvtColor(cv2.imread(base + '-thumb.jpg'), cv2.COLOR_BGR2RGB), (360, 640)))
        while len(fs) % 5: fs.append(np.full_like(fs[0], 255))
        Image.fromarray(np.vstack([np.hstack(fs[i:i + 5]) for i in range(0, len(fs), 5)])).save(base + '-still.png'); print([(round(s['t0'], 2), s.get('img') or ('shots' if s.get('shots') else 0) or ('rows' if s.get('rows') else 'props')) for s in S]); sys.exit()
    mix(base + '.wav'); n = int(TOT * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', base + '.wav', '-af', 'loudnorm=I=-17:TP=-1.5:LRA=9', '-ar', '48000', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '18', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '176k', '-t', f'{n / FPS:.3f}', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    sh = []; pick = set(int(x) for x in np.linspace(0, n - 1, 15))
    for i in range(n):
        f = frame(i / FPS); p.stdin.write(f.tobytes()); 
        if i in pick: sh.append(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA))
    p.stdin.close(); p.wait(); Image.fromarray(np.vstack([np.hstack(sh[j:j + 5]) for j in (0, 5, 10)])).save(OUT + '.sheet.jpg', quality=88); thumb(base + '-thumb.jpg'); print('완성', OUT, p.returncode)
