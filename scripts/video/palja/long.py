"""소곤수첩 가로 영상(1920x1080) — 3D 그림(cut.py 투명 그림) + 큰 글자 + 자막. 안내 docs/RUNBOOK_PALJA_LONG.md
python3 long.py 대본.json 음성폴더 그림폴더 결과.mp4 [info | still 초,초… | thumb]
장면 t: host(주인공+큰 글) group(띠 셋) zod(띠 소개+요점) talk(주인공+흰 말풍선) four(네 줄) table(표) sum(한 장 정리)
줄 안의 숫자는 {화면|읽는 말}. pts=[[줄 번호, 글]] 은 그 줄을 읽을 때 나타난다."""
import sys, os, json, math, re, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly
H0 = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H0 + '/../../..'); sys.path.insert(0, os.environ.get('PIXEL_KIT', '/home/claude/pixel_kit'))
sys.path.insert(0, H0); import narr_prep, bgm_kit, memo as MEMO
SPEC, VO, CUT, OUT = sys.argv[1:5]; MODE = sys.argv[5:] or ['make']; SP = json.load(open(SPEC, encoding='utf-8'))
W, H, FPS, SR = 1920, 1080, 30, 48000; cv2.setNumThreads(1)
PF = lambda w, s: ImageFont.truetype(f'{R}/assets/fonts/Pretendard-{w}.otf', int(s))
BG = dict(navy=((26, 42, 84), (12, 20, 44)), forest=((30, 92, 78), (12, 46, 42)), plum=((98, 48, 96), (48, 20, 54)), teal=((18, 104, 116), (8, 50, 62)), rose=((172, 74, 88), (92, 30, 48)), brick=((166, 66, 40), (84, 28, 18)), ink=((62, 56, 92), (24, 20, 42)))
MUST, WHITE, NAVY, CREAM, RED = (255, 206, 70), (255, 255, 255), (14, 22, 46), (255, 250, 236), (214, 50, 44)
eo = lambda u: 1 - (1 - min(1, max(0, u))) ** 3
def back(u): u = min(1, max(0, u)); c = 1.5; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
disp = lambda s: re.sub(r'\{([^|}]*)\|([^}]*)\}', r'\1', s); say = lambda s: re.sub(r'\{([^|}]*)\|([^}]*)\}', r'\2', s)
# ---------- 소리·시간
def rd(p): w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768; return x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
def split(l, mx=25):
    """자막 조각: 문장부호에서 먼저 끊고 한 줄 25자 안쪽"""
    o = []; cur = []; n = 0
    for t in l.split():
        d = disp(t)
        if cur and n + 1 + len(d) > mx: o.append(cur); cur = []; n = 0
        cur.append(t); n += len(d) + (1 if n else 0)
        if d[-1] in '.?!' or (d[-1] == ',' and n >= 13): o.append(cur); cur = []; n = 0
    if cur: o.append(cur)
    i = 0
    while i < len(o):                                     # 너무 짧은 조각은 옆에 붙인다
        L = len(disp(' '.join(o[i])))
        if L < 6 and len(o) > 1:
            j = i - 1 if i else 0; m = o[j] + o[j + 1]
            if len(disp(' '.join(m))) <= mx + 5: o[j:j + 2] = [m]; i = max(0, j); continue
        i += 1
    for i in range(len(o) - 1):                           # 마지막에 한 어절만 남으면 앞에서 하나 가져온다
        if len(o[i + 1]) == 1 and len(o[i]) > 2 and disp(o[i][-1])[-1] not in '.?!,': o[i + 1].insert(0, o[i].pop())
    return [' '.join(x) for x in o]
syl = lambda s: max(1, sum('가' <= c <= '힣' for c in s))
def chunks(x, ps):
    h = int(.02 * SR); e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x), h)]); v = e > max(.012, e.max() * .07); g = []; i = 0
    while i < len(v):
        if not v[i]:
            j = i
            while j < len(v) and not v[j]: j += 1
            if j - i >= 5 and i and j < len(v): g.append((i * .02, j * .02))
            i = j
        else: i += 1
    cv = np.cumsum(v) / max(1, v.sum()); n = [syl(say(p)) for p in ps]; a = 0; b = [0.]
    for k in range(len(n) - 1):
        a += n[k]; t = float(np.searchsorted(cv, a / sum(n))) * .02; q = [z for z in g if abs(sum(z) / 2 - t) < (.5 if disp(ps[k])[-1] in ',.!?' else .2) and z[0] > b[-1] + .15]
        b.append(min(q, key=lambda z: abs(sum(z) / 2 - t))[1] - .03 if q else max(t, b[-1] + .2))
    b.append(len(x) / SR); return [(b[i], b[i + 1], disp(ps[i])) for i in range(len(ps))]
S = SP['scenes']; t = .15; VOX = []
for i, s in enumerate(S):
    s['t0'] = 0. if i == 0 else t; t += .28 if i else 0
    if s.get('t') in ('group',): t += .35
    s['lt'] = []; s['cap'] = []
    for j, l in enumerate(s['lines']):
        x, sr = rd(f'{VO}/s{i:02d}_{j}_c1.wav'); x = narr_prep.clean(x, sr, say(l)); x = np.asarray(x[0] if isinstance(x, tuple) else x, float); x = resample_poly(x, SR, sr)
        s['lt'].append(t); s['cap'] += [[t + a, t + b, c, j] for a, b, c in chunks(x, split(l))]; VOX.append((t, x)); t += len(x) / SR + .34
    for a in range(len(s['cap']) - 1):
        if s['cap'][a + 1][0] - s['cap'][a][1] < .6: s['cap'][a][1] = s['cap'][a + 1][0]
    t += .12 + s.get('hold', 0); s['t1'] = t
TOT = t - .12 + .1; S[-1]['t1'] = TOT + 1
CH = [(s['t0'], s['ch']) for s in S if s.get('ch')]
def chap(): return '\n'.join(f'{int(a) // 60:02d}:{int(a) % 60:02d} {c}' for a, c in CH)
def mix(p):
    N = int(TOT * SR); vo = np.zeros(N); fx = np.zeros(N)
    def put(a, tt, x): i = max(0, int(tt * SR)); q = x[:max(0, N - i)]; a[i:i + len(q)] += q
    for a, x in VOX: put(vo, a, x)
    vo *= .12 / np.sqrt(np.mean(vo[np.abs(vo) > .01] ** 2)); z = np.random.default_rng(3).normal(0, 1, int(.4 * SR)); z = np.convolve(z, np.ones(14) / 14, 'same'); wh = .2 * z * np.sin(np.pi * np.arange(len(z)) / len(z)) ** 2
    def tone(f, d, k, v): q = np.arange(int(d * SR)) / SR; return v * np.sin(2 * np.pi * f * q) * np.exp(-q / k)
    for i, s in enumerate(S):
        if i: put(fx, s['t0'] - .12, wh * (1 if s.get('t') in ('group', 'zod') else .5))
        if s.get('t') == 'group': [put(fx, s['t0'] + .15 + .12 * k, tone(f, .6, .16, .09)) for k, f in enumerate((523, 659, 784))]
        for q in s.get('pts', []): put(fx, s['lt'][q[0]], tone(880, .2, .05, .07))
    sg = np.asarray(bgm_kit.bgm(SP.get('bgm', 'kalimba'), 200), float); sg = sg.mean(1) if sg.ndim == 2 else sg; r0 = bgm_kit.SR; g = math.gcd(SR, r0); sg = resample_poly(sg, SR // g, r0 // g) if r0 != SR else sg; sg = sg[:198 * SR]
    f = 3 * SR; rp = np.linspace(0, 1, f); sg[:f] *= rp; sg[-f:] *= rp[::-1]; q = np.zeros(N); k = 0
    while k < N: m = min(len(sg), N - k); q[k:k + m] += sg[:m]; k += len(sg) - f
    q *= .022 / np.sqrt(np.mean(q ** 2)); env = np.convolve(np.abs(vo), np.ones(SR // 5) / (SR // 5), 'same') if N < 5e6 else cv2.blur(np.abs(vo).astype('f').reshape(1, -1), (SR // 5, 1)).ravel(); q *= 1 - .45 * np.clip(env / .05, 0, 1)
    y = np.clip(vo + q + fx * .7, -1, 1); y[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR)); w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype('<i2').tobytes()); w.close()
# ---------- 그림 조각(RGBA, 미리 곱한 알파)
C = {}
def memo(f):
    def g(*a):
        k = (f.__name__, a)
        if k not in C: C[k] = f(*a)
        return C[k]
    return g
def pre(im): a = np.asarray(im, 'f'); al = a[..., 3:] / 255; return (a[..., :3] * al).astype('f'), al.astype('f')
def wid(t, f): return max(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(r, font=f) for r in t.split('\n'))
def fitf(t, w, size, mw):
    while wid(t, PF(w, size)) > mw: size -= 2
    return PF(w, size)
def wrap(t, w, size, mw, rows):
    """어절 단위로 rows 줄까지 고르게 나눈다"""
    if '\n' in t: return t
    k = t.split(); best = t
    for n in range(1, rows + 1):
        if n > len(k): break
        def rec(i, n):
            if n == 1: return [[' '.join(k[i:])]]
            return [[' '.join(k[i:j])] + r for j in range(i + 1, len(k) - n + 2) for r in rec(j, n - 1)]
        best = '\n'.join(min(rec(0, n), key=lambda r: max(len(x) for x in r) + sum(0 if x[-1] in ',.?!' else 2 + 5 * (len(x.split()[-1]) == 1) for x in r[:-1])))
        if wid(best, PF(w, size)) <= mw: break
    return best
@memo
def text(t, w, size, mw, col, sw, sc, al):
    f = fitf(t, w, size, mw); rows = t.split('\n'); lh = f.size * 1.2; X = int(wid(t, f)) + 2 * sw + 24; im = Image.new('RGBA', (X, int(lh * len(rows)) + 2 * sw + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, r in enumerate(rows): d.text((X / 2 if al == 'm' else sw + 12, sw + 12 + lh * (i + .5)), r, font=f, fill=col, anchor=al + 'm', stroke_width=sw, stroke_fill=sc)
    return pre(im)
def card(t, w, size, mw, fg, bg, px=34, py=20, r=24, al='l'):
    k = ('card', t, w, size, mw, fg, bg, px, py, al)
    if k not in C:
        f = fitf(t, w, size, mw); rows = t.split('\n'); lh = f.size * 1.28; X = int(wid(t, f)) + 2 * px; Y = int(lh * len(rows)) + 2 * py; im = Image.new('RGBA', (X + 20, Y + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 16, X + 9, Y + 15), r, fill=(0, 0, 0, 70)); d.rounded_rectangle((10, 8, X + 9, Y + 7), r, fill=bg)
        for i, q in enumerate(rows): d.text((10 + (px if al == 'l' else X / 2), 8 + py + lh * (i + .5)), q, font=f, fill=fg, anchor=al + 'm')
        C[k] = pre(im)
    return C[k]
@memo
def pic(nm, h):
    im = Image.open(f'{CUT}/{nm}.webp').convert('RGBA'); im = im.crop(im.getbbox()); s = h / im.height; im = im.resize((int(im.width * s), h), Image.LANCZOS)
    if im.width > 900: s = 900 / im.width; im = im.resize((900, int(im.height * s)), Image.LANCZOS)
    return pre(im)
@memo
def medal(e, z):
    """띠 그림 동그라미"""
    Z = z * 2; im = Image.new('RGBA', (z + 30, z + 40), (0, 0, 0, 0)); d = Image.new('RGBA', (Z + 60, Z + 80), (0, 0, 0, 0)); q = ImageDraw.Draw(d); q.ellipse((30, 54, Z + 30, Z + 54), fill=(0, 0, 0, 70)); q.ellipse((30, 30, Z + 30, Z + 30), fill=(255, 206, 70, 255)); m = Z // 26; q.ellipse((30 + m, 30 + m, Z + 30 - m, Z + 30 - m), fill=(255, 250, 236, 255)); im = d.resize((z + 30, z + 40), Image.LANCZOS)
    a = np.asarray(Image.open(f'{R}/video/palja/props/{e}.webp').convert('RGBA').resize((int(z * .70),) * 2, Image.LANCZOS)).copy(); rgb = a[..., :3].copy(); a[..., :3] = cv2.addWeighted(rgb, 1.5, cv2.GaussianBlur(rgb, (0, 0), 2.), -.5, 0); g = Image.fromarray(a); o = int(z * .15) + 15; im.alpha_composite(g, (o, o)); return pre(im)
@memo
def bgimg(k):
    a, b = (np.array(c, 'f') for c in BG[k]); y, x = np.mgrid[0:H, 0:W].astype('f'); r = np.sqrt(((x - 560) / 1400) ** 2 + ((y - 430) / 900) ** 2); u = np.clip(r, 0, 1)[..., None]; im = a * (1 - u) + b * u; n = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (H, W)).astype('f'), (0, 0), 1.1)[..., None]; im = im + n * 5
    fl = np.clip((y - 800) / 30, 0, 1)[..., None]; im = im * (1 - fl * .16); im[905:] *= .42; im[903:906] = im[903:906] * .6 + np.array(MUST, 'f') * .4
    return np.clip(im, 0, 255).astype('uint8')
def put(fr, p, x, y, al=1., s=1., an='m'):
    """x,y = 가운데(an='l' 이면 왼쪽 가운데)"""
    if al <= .01: return
    c, a = p
    if abs(s - 1) > .004: z = (max(2, int(c.shape[1] * s)), max(2, int(c.shape[0] * s))); c = cv2.resize(c, z, interpolation=cv2.INTER_LINEAR); a = cv2.resize(a, z, interpolation=cv2.INTER_LINEAR)[..., None]
    h, w = c.shape[:2]; fx = x - w / 2 if an == 'm' else x; fy = y - h / 2; x0, y0 = int(math.floor(fx)), int(math.floor(fy)); dx, dy = fx - x0, fy - y0
    if dx > .02 or dy > .02: M = np.float32([[1, 0, dx], [0, 1, dy]]); c = cv2.warpAffine(c, M, (w + 1, h + 1)); a = cv2.warpAffine(a, M, (w + 1, h + 1))[..., None]; h += 1; w += 1
    a0, b0 = max(0, -x0), max(0, -y0); a1, b1 = min(w, W - x0), min(h, H - y0)
    if a1 <= a0 or b1 <= b0: return
    r = fr[y0 + b0:y0 + b1, x0 + a0:x0 + a1]; r[:] = (r * (1 - a[b0:b1, a0:a1] * al) + c[b0:b1, a0:a1] * al).astype('uint8')
@memo
def shadow(w): im = np.zeros((90, w + 60, 4), 'f'); cv2.ellipse(im, (w // 2 + 30, 45), (w // 2, 17), 0, 0, 360, (0, 0, 0, 120), -1); im = cv2.GaussianBlur(im, (0, 0), 11); return im[..., :3] * 0, im[..., 3:] / 255
def actor(fr, nm, u, T, cx=480, h=770):
    p = pic(nm, h); k = back(u / .5); hh, ww = p[0].shape[:2]; put(fr, shadow(int(ww * .7)), cx, 872, min(1, u / .3)); s = .94 + .06 * k; s *= 1 + .006 * math.sin(T * 2.2); put(fr, p, cx, 872 - hh * s / 2, min(1, u / .18), s)
ZN = {}
for s in S:
    if s.get('t') == 'zod': ZN[s['z']] = len(ZN) + 1
def body(s, T, fr):
    u = T - s['t0']; lt = s['lt']; k = s['t']; X = 1010; rise = lambda d: 26 * (1 - eo((u - d) / .4)); fa = lambda d: min(1, max(0, (u - d) / .25))
    if k in ('host', 'talk'): actor(fr, s['pic'], u, T)
    if k == 'host':
        lat = next((c[0] for c in s['cap'] if s.get('late') and s['late'] in c[2]), 0)
        big = wrap(s['big'], 'Black', 120, 850, 3); n = len(big.split('\n')); np_ = len(s['pts']); y = 400 - 60 * np_ / 2 - (n - 1) * 30
        put(fr, card(s['chip'], 'ExtraBold', 50, 700, NAVY, MUST), X, y - 150 - (n - 1) * 40 + rise(.1), fa(.1), 1, 'l'); put(fr, text(big, 'Black', 120, 850, WHITE, 0, None, 'l'), X + (230 if s.get('em') else 0), y + rise(.2), fa(.2) * (T >= lat), 1, 'l')
        if s.get('em') and T >= lat: put(fr, medal(s['em'], 190), X + 95, y, 1, .6 + .4 * back((T - lat) / .4))
        for i, (j, t_) in enumerate(s['pts']): v = T - lt[j]; put(fr, card(t_, 'ExtraBold', 58, 800, NAVY, CREAM), X, y + 190 + (n - 1) * 50 + 120 * i, min(1, max(0, v / .2)), .9 + .1 * back(v / .35), 'l')
    elif k == 'talk':
        c = [c for c in s['cap'] if c[0] - .05 <= T] or [s['cap'][0]]; j = c[-1][3]; t_ = wrap(disp(s['lines'][j]), 'ExtraBold', 76, 780, 4); v = T - lt[j]; p = card(t_, 'ExtraBold', 76, 790, NAVY, WHITE, 52, 44, 44, 'm'); put(fr, p, 1400, 270 + p[0].shape[0] / 2 if p[0].shape[0] > 420 else 490, min(1, max(0, (v + .1) / .2)), .9 + .1 * back((v + .1) / .35)); put(fr, medal(s['em'], 150), 1010, 160, fa(0)); put(fr, text(s['z'] + '띠', 'Black', 84, 500, MUST, 0, None, 'l'), 1100, 160, fa(0), 1, 'l')
    elif k == 'zod':
        z = medal(s['em'], 600); put(fr, z, 480, 440 + 8 * math.sin(T * 1.6), min(1, u / .15), .7 + .3 * back(u / .55)); put(fr, card(f"{ZN[s['z']]} / 12", 'ExtraBold', 44, 300, WHITE, (0, 0, 0, 110), 28, 12), 480, 815, fa(.3))
        nm = text(s['z'] + '띠', 'Black', 170, 700, MUST, 0, None, 'l'); put(fr, nm, X - 12, 165 + rise(.1), fa(.1), 1, 'l'); put(fr, text(s['yr'], 'Bold', 58, 840, WHITE, 0, None, 'l'), X - 12, 290 + rise(.18), fa(.18), 1, 'l')
        put(fr, card(s['word'], 'Black', 76, 820, WHITE, RED, 36, 20), X - 10, 408 + rise(.26), fa(.26), 1, 'l')
        for i, (j, t_) in enumerate(s['pts']): v = T - lt[j]; put(fr, card(t_, 'ExtraBold', 60, 800, NAVY, CREAM, 34, 18), X - 10, 560 + 122 * i, min(1, max(0, v / .2)), .9 + .1 * back(v / .35), 'l')
    elif k == 'group':
        put(fr, card(s['chip'], 'ExtraBold', 56, 700, NAVY, MUST), W / 2, 110 + rise(.05), fa(.05)); put(fr, text(s['big'], 'Black', 130, 1500, WHITE, 0, None, 'm'), W / 2, 245 + rise(.15), fa(.15))
        for i, e in enumerate(s['em']): d = .3 + .16 * i; x = W / 2 + (i - 1) * 470; put(fr, medal(e, 360), x, 545 + 7 * math.sin(T * 1.7 + i), min(1, max(0, (u - d) / .15)), .6 + .4 * back((u - d) / .5)); put(fr, text(s['nm'][i] + '띠', 'Black', 88, 400, MUST, 0, None, 'm'), x, 810, fa(d + .15))
    elif k == 'four':
        put(fr, text(s['chip'], 'Black', 110, 1600, MUST, 0, None, 'm'), W / 2, 150 + rise(.05), fa(.05)); cc = [(38, 138, 148), (196, 84, 100), (190, 82, 46), (98, 88, 148)]
        for i, (j, t_) in enumerate(s['pts']): v = T - lt[j]; put(fr, card(t_, 'Black', 74, 760, WHITE, cc[i], 50, 62, 34, 'm'), W / 2 + (i % 2 * 2 - 1) * 430, 400 + 260 * (i // 2), min(1, max(0, v / .2)), .85 + .15 * back(v / .4))
    elif k == 'table':
        put(fr, text(s['chip'], 'Black', 100, 1600, MUST, 0, None, 'm'), W / 2, 140 + rise(.05), fa(.05))
        for i, r in enumerate(s['rows']):
            v = T - lt[s['rl'][i]] + .1; al = min(1, max(0, v / .25)); y = 340 + 190 * i; put(fr, bar(1500, 156, CREAM), W / 2, y, al); put(fr, text(r[0], 'ExtraBold', 72, 560, NAVY, 0, None, 'l'), 260, y, al, 1, 'l')
            if r[2]: put(fr, text(r[1], 'Bold', 64, 340, (150, 140, 130), 0, None, 'l'), 920, y, al, 1, 'l'); put(fr, text('→  ' + r[2], 'Black', 84, 520, RED, 0, None, 'l'), 1240, y, al, 1, 'l')
            else: put(fr, text(r[1], 'Black', 84, 700, RED, 0, None, 'l'), 920, y, al, 1, 'l')
    elif k == 'sum':
        put(fr, text(s['chip'], 'Black', 92, 1600, MUST, 0, None, 'm'), W / 2, 90 + rise(.05), fa(.05)); cc = [(38, 138, 148), (196, 84, 100), (190, 82, 46), (98, 88, 148)]; on = max([-1] + [i for i, j in enumerate(s['rl']) if T >= lt[j]]); end = T > lt[-1]
        for i, r in enumerate(s['rows']):
            y = 245 + 172 * i; a = .55 if (on >= 0 and i != on and not end) else 1; a *= fa(.1 + .06 * i); put(fr, bar(1700, 152, cc[i]), W / 2, y, a); put(fr, text(r[0], 'Black', 70, 560, WHITE, 0, None, 'l'), 160, y, a, 1, 'l')
            for m, z in enumerate(r[1]): x = 735 + 385 * m; put(fr, medal(E_[z], 118), x, y + 2, a); put(fr, text(z + '띠', 'Black', 62, 270, WHITE, 0, None, 'l'), x + 68, y, a, 1, 'l')
E_ = {s['z']: s['em'] for s in S if s.get('t') == 'zod'}
@memo
def bar(w, h, col): im = Image.new('RGBA', (w + 20, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 16, w + 9, h + 15), 28, fill=(0, 0, 0, 60)); d.rounded_rectangle((10, 8, w + 9, h + 7), 28, fill=col); return pre(im)
def frame(T, s):
    if s.get('ask'):                                       # 수첩 종이 마무리
        fr = MEMO.page(W, H, s['ask'], T - s['t0'], .35)
        for a, b, c, j in s['cap']:
            if a <= T < b: put(fr, text(c, 'Black', 78, 1700, WHITE, 9, NAVY, 'm'), W / 2, 935)
        if T > TOT - 3: put(fr, text(SP['note'], 'SemiBold', 32, 1200, MEMO.INK, 0, None, 'm'), W / 2, 1035, .8)
        return fr
    fr = bgimg(s['bg']).copy(); body(s, T, fr)
    put(fr, C.setdefault('tag', pre(Image.fromarray(MEMO.tag(230, 78)))), 135, 48)          # 수첩에서 뜯은 이름표
    if s.get('note') and T > s['lt'][0]: put(fr, text(SP['note'], 'SemiBold', 30, 900, WHITE, 0, None, 'm'), W / 2, 882, .75)
    if not (s['t'] == 'talk'):
        for a, b, c, j in s['cap']:
            if a <= T < b: put(fr, text(c, 'Black', 78, 1760, WHITE, 7, NAVY, 'm'), W / 2, 985)
    else: put(fr, text(SP.get('foot', '열두 띠 올해 이야기'), 'ExtraBold', 46, 900, (255, 255, 255), 0, None, 'm'), W / 2, 985, .55)
    return fr
def at(T): return max((s for s in S if s['t0'] <= T), key=lambda s: s['t0'])
def thumb(p):
    q = SP['thumb']; fr = bgimg('brick').copy(); fr[780:] = cv2.GaussianBlur(fr[779:780], (0, 0), 60); P = pic(q['pic'], 960); put(fr, P, 1530, 600, 1, 1.05)
    put(fr, text(q['top'], 'Black', 150, 1100, WHITE, 14, NAVY, 'l'), 50, 160, 1, 1, 'l'); put(fr, text(q['big'], 'Black', 250, 1180, MUST, 20, NAVY, 'l'), 40, 400, 1, 1, 'l'); put(fr, card(q['small'], 'Black', 130, 1050, WHITE, RED, 44, 24), 50, 640, 1, 1, 'l')
    for i, e in enumerate(q.get('em', [])): put(fr, medal(e, 230), 190 + 270 * i, 900)
    Image.fromarray(fr).resize((1280, 720), Image.LANCZOS).save(p, quality=90)
print('길이 %d분 %02d초' % (TOT // 60, TOT % 60), '장면', len(S)); print(chap())
if TOT > 890: sys.exit('!! 15분에 너무 가까움')
if MODE[0] == 'info': sys.exit()
if MODE[0] == 'thumb': thumb(OUT[:-4] + '-thumb.jpg'); sys.exit()
if MODE[0] == 'still':
    for i, x in enumerate(MODE[1].split(',')): x = float(x); Image.fromarray(frame(x, at(x))).resize((960, 540), Image.LANCZOS).save(f'{OUT[:-4]}-still{i:02d}.jpg', quality=88)
    sys.exit()
if MODE[0] == 'part':                                     # 반씩 나눠 그린다
    a, b = int(MODE[1]), int(MODE[2]); f = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-g', '60', '-pix_fmt', 'yuv420p', MODE[3]], stdin=subprocess.PIPE)
    for n in range(a, b): T = n / FPS; f.stdin.write(frame(T, at(T)).tobytes())
    f.stdin.close(); sys.exit(f.wait())
N = int(TOT * FPS); m = N // 2; P = [subprocess.Popen([sys.executable, __file__, SPEC, VO, CUT, OUT, 'part', str(a), str(b), f'{OUT}.p{i}.mp4']) for i, (a, b) in enumerate([(0, m), (m, N)])]
mix(OUT[:-4] + '.wav'); assert all(p.wait() == 0 for p in P); open(OUT + '.txt', 'w').write(''.join(f"file '{OUT}.p{i}.mp4'\n" for i in range(2)))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', OUT + '.txt', '-i', OUT[:-4] + '.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-2.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], check=True)
thumb(OUT[:-4] + '-thumb.jpg'); print('완성', OUT, os.path.getsize(OUT) >> 20, 'MB')
