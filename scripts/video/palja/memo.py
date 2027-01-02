"""소곤수첩 시그니처 마무리(발행인 2027-01-02): 수첩 종이 한 장 + 양자택일 질문. 쇼츠(palja.py)와 가로(long.py)가 같이 쓴다.
대본 마지막 장면: {"ask":{"q":"돈 떼먹은 친구가 웃으며 왔다면","a":"그 자리에서 말한다","b":"그냥 넘어간다"}, "lines":[시그니처, 질문, 댓글 말]}"""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); PF = lambda w, s: ImageFont.truetype(f'{R}/assets/fonts/Pretendard-{w}.otf', int(s))
NP = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def SF(s):
    if os.path.exists(NP):
        for i in range(12):
            try: f = ImageFont.truetype(NP, int(s), index=i)
            except OSError: break
            if f.getname()[0].endswith('KR'): return f
    return PF('Black', s)
INK, RED, BLUE, PAPER = (44, 36, 30), (186, 48, 38), (34, 84, 150), (250, 243, 224)
SIGN = '오늘 소곤수첩에 적힌 이야기입니다.'
def wrap(t, f, mw):
    o = ['']
    for w in t.split():
        if o[-1] and f.getlength(o[-1] + ' ' + w) > mw: o.append(w)
        else: o[-1] = (o[-1] + ' ' + w).strip()
    return o
def fit(t, F, s, mw, rows):
    while len(wrap(t, F(s), mw)) > rows or max(F(s).getlength(x) for x in wrap(t, F(s), mw)) > mw: s -= 4
    return F(s), wrap(t, F(s), mw)
_c = {}
def paper(W, H):
    """수첩 종이: 줄, 빨간 세로줄, 위쪽 스프링, 종이 결"""
    k = ('p', W, H)
    if k in _c: return _c[k]
    g = np.random.default_rng(4); n = cv2.GaussianBlur(g.normal(0, 1, (H, W)).astype('f'), (0, 0), 1.2) * 7 + cv2.resize(g.normal(0, 1, (H // 60, W // 60)).astype('f'), (W, H), interpolation=cv2.INTER_CUBIC) * 2.2
    a = np.clip(np.array(PAPER, 'f') + n[..., None], 0, 255); y, x = np.mgrid[0:H, 0:W]; v = ((x / W - .5) ** 2 + (y / H - .5) ** 2) * .34; im = Image.fromarray((a * (1 - v)[..., None]).astype('uint8')); d = ImageDraw.Draw(im)
    top = int(H * .07) + 40; gap = int(min(W, H) * .078)
    for yy in range(top + gap, H, gap): d.line((0, yy, W, yy), fill=(206, 212, 214), width=3)
    d.line((int(W * .075), 0, int(W * .075), H), fill=(226, 150, 140), width=4); n_ = 11 if W < H else 19
    for i in range(n_):
        cx = W * (i + .5) / n_; cy = H * .034 + 14; d.ellipse((cx - 19, cy - 2, cx + 19, cy + 36), fill=(70, 58, 50)); d.rounded_rectangle((cx - 8, -20, cx + 8, cy + 20), 8, fill=(176, 180, 186), outline=(110, 112, 118), width=2); d.line((cx - 3, 0, cx - 3, cy + 12), fill=(236, 238, 242), width=3)
    _c[k] = np.asarray(im); return _c[k]
def tag(w=268, h=88):
    """모든 장면 위에 붙는 이름표: 수첩에서 뜯은 종이쪽"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = np.random.default_rng(2); e = [(6 + i * (w - 12) / 22, h - 10 + g.uniform(-5, 4)) for i in range(23)][::-1]
    d.polygon([(9, 9), (w - 3, 9)] + [(x + 3, y + 4) for x, y in e], fill=(0, 0, 0, 80)); d.polygon([(6, 5), (w - 6, 5)] + e, fill=PAPER + (255,)); d.line((8, h * .74, w - 8, h * .74), fill=(206, 212, 214, 255), width=2); d.line((26, 6, 26, h - 14), fill=(226, 150, 140, 255), width=3); d.text((w / 2 + 10, h * .46), '소곤수첩', font=SF(44), fill=INK, anchor='mm'); return np.asarray(im)
def put(fr, a, cx, cy, s=1., al=1.):
    if s <= .03 or al <= .01: return
    if abs(s - 1) > .004: a = cv2.resize(a, None, fx=s, fy=s)
    h, w = a.shape[:2]; H, W = fr.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    p = a[y0 - y:y1 - y, x0 - x:x1 - x].astype('f'); k = p[..., 3:] / 255 * al; fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - k) + p[..., :3] * k).astype('uint8')
def choice(t, n, col, w, h):
    k = ('c', t, n, w, h)
    if k not in _c:
        im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 12, w + 10, h + 14), 30, fill=(0, 0, 0, 60)); d.rounded_rectangle((4, 4, w + 4, h + 4), 30, fill=(255, 253, 246, 255), outline=col + (255,), width=8); r = int(h * .27); cx = 44 + r; d.ellipse((cx - r, h / 2 + 4 - r, cx + r, h / 2 + 4 + r), fill=col + (255,)); d.text((cx, h / 2 + 3), str(n), font=PF('Black', r * 1.25), fill=(255, 255, 255), anchor='mm')
        mw = w - 2 * r - 110; f, rw = fit(t, lambda s: PF('Black', s), int(h * .40), mw, 1)
        if f.size < h * .30: f, rw = fit(t, lambda s: PF('Black', s), int(h * .34), mw, 2)
        lh = f.size * 1.16
        for i, q in enumerate(rw): d.text((cx + r + 30, h / 2 + 4 + (i - (len(rw) - 1) / 2) * lh), q, font=f, fill=INK, anchor='lm')
        _c[k] = np.asarray(im)
    return _c[k]
def words(t, F, s, col, mw, rows, key):
    k = ('w', t, key, mw)
    if k not in _c:
        f, rw = fit(t, F, s, mw, rows); lh = f.size * 1.24; im = Image.new('RGBA', (int(mw) + 20, int(lh * len(rw)) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.text((im.width / 2, 12 + lh * (i + .5)), q, font=f, fill=col, anchor='mm') for i, q in enumerate(rw)]; _c[k] = np.asarray(im)
    return _c[k]
def back(u): u = min(1, max(0, u)); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2
def page(W, H, ask, t, tq):
    """t 장면이 시작한 뒤 초, tq 질문이 시작하는 초"""
    fr = paper(W, H).copy(); tall = W < H; cx = W * .5 if not tall else 535; u = min(1, t / .25)
    if tall: y = dict(head=300, q=560, a=850, b=1085); w, h, mw = 800, 190, 800
    else: y = dict(head=190, q=390, a=690, b=690); w, h, mw = 780, 210, 1560
    put(fr, words('오늘 소곤수첩에 적힌 이야기', SF, 66 if tall else 64, RED, mw, 1, 'h'), cx, y['head'], al=u); L = int((620 if tall else 700) * min(1, max(0, (t - .2) / .4)))
    if L > 4: yy = y['head'] + 52; pts = np.array([[cx - 310 + i * L / 40, yy + 4 * math.sin(i * .5)] for i in range(41)], np.int32); cv2.polylines(fr, [pts], False, RED, 6, cv2.LINE_AA)
    v = t - tq; put(fr, words(ask['q'], lambda s: PF('Black', s), 96 if tall else 100, INK, mw, 2, 'q'), cx, y['q'], s=.9 + .1 * back(v / .3), al=min(1, max(0, v / .15)))
    for i, (k, c) in enumerate((('a', BLUE), ('b', RED))): z = v - .35 - .25 * i; put(fr, choice(ask[k], i + 1, c, w, h), cx if tall else W * (.275 + .45 * i), y[k], s=back(z / .32) if z > 0 else 0)
    return fr
if __name__ == '__main__':
    A = dict(q='돈 떼먹은 친구가 웃으며 왔다면', a='그 자리에서 말한다', b='그냥 넘어간다'); Image.fromarray(page(1080, 1920, A, 3, 1)).resize((540, 960)).save('/tmp/m1.jpg'); Image.fromarray(page(1920, 1080, A, 3, 1)).resize((960, 540)).save('/tmp/m2.jpg'); b = Image.new('RGB', (300, 110), (40, 60, 90)); t = Image.fromarray(tag()); b.paste(t, (16, 10), t); b.save('/tmp/m3.png')
