"""말풍선 대화 장면(2027-01-02). 메신저 상표를 본뜨지 않은 우리 수첩 모양. palja.py 가 부른다
대본: {"chat":{"me":"엄마","top":"일흔 넘은 엄마가|남자를 데려왔다","face":{"엄마":"cut/06a1","아들":"cut/06a3"},"f":{"아들":{"4":"cut/06a4"}}(그 줄부터 바뀌는 표정),"doc":{"title":"각서","rows":["첫 줄","더 적은 줄"],"at":[[1,0],[7,1]]}(몇 번째 줄에서 종이 몇 줄까지),"red":["각서"]},
      "who":{"0":"아들", …모든 줄}, "emo":{"0":"angry"}, "snds":{"3":"sting"}, "lines":[[화면,읽는 말],…]}   한 줄 = 말풍선 하나"""
import math, numpy as np, cv2
from PIL import Image, ImageDraw
import memo
PF = memo.PF; W, H = 1080, 1920; TOP, MID, TB = 510, 1060, 1640; L, RR = 44, 936         # 아래·오른쪽은 쇼츠 버튼 자리라 비운다
INK = (44, 36, 30); MINE = (255, 214, 92); OTH = (255, 255, 255)
_c = {}
def bust(e, prop):
    """가슴 위만 크게. 아래 무대에 세운다"""
    k = ('bu', e)
    if k not in _c: a = prop(e, 1240); al = a[..., 3] > 160; y = np.where(al.any(1))[0][0]; x = np.where(al.any(0))[0]; b = a[max(0, y - 6):y + 640, max(0, x[0] - 10):x[-1] + 10].copy(); al = b[..., 3].astype('f'); b[..., 3] = np.clip((al - 120) * 255 / 110, 0, 255).astype('uint8'); _c[k] = b      # 소품 그림자(옅은 네모 자국) 지우기
    return _c[k]
def stage():
    if 'st' not in _c:
        yy, xx = np.mgrid[0:H - MID, 0:W].astype('f'); g = np.clip(1 - np.hypot((xx - 535) / 760, (yy - 240) / 560), 0, 1)[..., None]; a = np.array((34, 58, 74), 'f') + g * np.array((62, 76, 74), 'f'); _c['st'] = np.clip(a + np.random.default_rng(3).normal(0, 1.1, a.shape[:2] + (1,)), 0, 255).astype('uint8')
    return _c['st']
def table(doc):
    """앞쪽 밥상(몸이 잘린 자리를 가린다). doc=[[줄 번호, 글], …] 은 상 위 종이에 차례로 적힌다"""
    k = ('tb',)
    if k not in _c:
        g = np.random.default_rng(6); h = H - TB; yy, xx = np.mgrid[0:h, 0:W].astype('f'); n = cv2.resize(g.normal(0, 1, (h // 5, 10)).astype('f'), (W, h), interpolation=cv2.INTER_CUBIC); a = np.array((150, 92, 50), 'f') + (n * 7 + 16 * np.clip(1 - yy / 200, 0, 1))[..., None]; a[:16] = (196, 134, 84); a[16:24] = (96, 56, 30); _c[k] = np.clip(a, 0, 255).astype('uint8')
    return _c[k]
def paperdoc(title, rows):
    k = ('pd', title, tuple(rows))
    if k not in _c:
        w, h = 560, 150 + 92 * max(2, len(rows)); im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle((12, 14, w + 12, h + 14), fill=(0, 0, 0, 80)); d.rectangle((4, 4, w + 4, h + 4), fill=(255, 254, 248, 255), outline=(120, 110, 96), width=3); d.text((w / 2, 66), title, font=memo.SF(76), fill=INK, anchor='mm')
        for i, r in enumerate(rows): f, rw = memo.fit(r, lambda z: PF('Black', z), 72, w - 50, 1); d.text((w / 2, 166 + 92 * i), r, font=f, fill=INK if i == 0 else (200, 40, 34), anchor='mm'); d.line((34, 206 + 92 * i, w - 30, 206 + 92 * i), fill=(200, 190, 170), width=3)
        _c[k] = np.asarray(im)
    return _c[k]
def name(t, mine):
    k = ('n', t)
    if k not in _c: f = PF('ExtraBold', 50); w = int(f.getlength(t)) + 60; im = Image.new('RGBA', (w, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w - 3, 80), 36, fill=MINE if mine else OTH, outline=INK, width=5); d.text((w / 2, 41), t, font=f, fill=INK, anchor='mm'); _c[k] = np.asarray(im)
    return _c[k]
def bubble(t, mine, red):
    k = ('b', t, mine)
    if k not in _c:
        f = PF('Black', 84); mw = 800; rows = []
        for p in t.split('|'): rows += memo.wrap(p, f, mw)
        w = int(max(f.getlength(r) for r in rows)) + 76; h = int(106 * len(rows)) + 46; im = Image.new('RGBA', (w + 40, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 8 if mine else 30
        d.rounded_rectangle((x + 3, 10, x + w + 1, h + 12), 40, fill=(0, 0, 0, 46)); col = MINE if mine else OTH
        d.polygon([(x + w - 30, 26), (x + w + 26, 20), (x + w - 14, 72)] if mine else [(x + 30, 26), (x - 26, 20), (x + 14, 72)], fill=col); d.rounded_rectangle((x, 4, x + w - 2, h + 4), 40, fill=col)
        for i, r in enumerate(rows):
            X = x + 37
            for wd in r.split(' '): hit = any(q in wd for q in red); d.text((X, 4 + 23 + 106 * i + 53), wd, font=f, fill=(200, 40, 34) if hit else INK, anchor='lm'); X += f.getlength(wd + ' ')
        _c[k] = np.asarray(im)
    return _c[k]
def head(top):
    k = ('h', top)
    if k not in _c:
        rows = top.split('|'); im = Image.new('RGBA', (1000, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = 100
        while max(PF('Black', s).getlength(r) for r in rows) > 900: s -= 3
        f = PF('Black', s)
        for i, r in enumerate(rows): d.text((500, 62 + i * 118), r, font=f, fill=INK if i == 0 else (200, 40, 34), anchor='mm')
        _c[k] = np.asarray(im)
    return _c[k]
def page(s, T, first, prop):
    c = s['chat']; n = len(s['ls']); who = [s['who'][str(j)] for j in range(n)]; st = [l[0][0] - .12 for l in s['ls']]
    if first: st[0] = -1.
    it = []; y = 0
    for j, l in enumerate(s['lines']):
        if T < st[j]: break
        mine = who[j] == c['me']; b = bubble(l[0], mine, c.get('red', [])); it.append((j, b, mine, y + 14)); y = it[-1][3] + b.shape[0]
    j = len(it) - 1; fr = memo.paper(W, H).copy(); v = T - st[j] if j >= 0 else 9; u = min(1, max(0, v / .2)); e = 1 - (1 - u) ** 3; vis = MID - TOP - 10; py = it[-2][3] + it[-2][1].shape[0] if j > 0 else 0
    off = (py - vis) * (1 - e) + (y - vis) * e if j else y - vis                # 새 말은 늘 아래(인물 바로 위)에서 올라온다
    for q in it:
        w0 = T - st[q[0]]; z = 1. if first and q[0] == 0 else max(.03, memo.back(w0 / .24)); yy = TOP + q[3] - off; h, w = q[1].shape[:2]
        if yy + h < TOP - 40: continue
        x = RR - w if q[2] else L; x += 8 * math.sin(w0 * 70) * math.exp(-w0 * 8) * (3 if s.get('emo', {}).get(str(q[0])) == 'angry' else .6); memo.put(fr, q[1], x + w / 2, yy + h / 2, z, 1. if q[0] == j else .62)
    fr[:TOP - 16] = memo.paper(W, H)[:TOP - 16]; cv2.line(fr, (0, TOP - 16), (W, TOP - 16), (150, 140, 120), 4); fr[MID:] = stage(); cv2.line(fr, (0, MID), (W, MID), INK, 7)
    sp = who[j]; names = list(dict.fromkeys(who)); oth = [x for x in names if x != c['me']][0]
    for nm in ([oth, c['me']] if sp == c['me'] else [c['me'], oth]):          # 말하는 쪽을 나중에(앞에) 그린다
        mine = nm == c['me']; on = nm == sp; im = None
        for a in range(j, -1, -1):
            if str(a) in c.get('f', {}).get(nm, {}): im = c['f'][nm][str(a)]; break
        b = bust(im or c['face'][nm], prop); ang = on and s.get('emo', {}).get(str(j)) == 'angry'; z = (.90 + .20 * memo.back(v / .22)) if on else 1.10 - .22 * e; z = min(z, 1.16); z *= 1 + (.012 * math.sin(T * 9) if on else .004 * math.sin(T * 2))
        x = (725 if mine else 300) + (10 * math.sin(T * 60) * math.exp(-v * 4) if ang else 0) + (-26 if mine else 26) * (e if on else 0); h = int(b.shape[0] * z); d = b if on else np.dstack([(b[..., :3] * .62).astype('uint8'), b[..., 3]])
        memo.put(fr, d, x, 1760 - h / 2 + 5 * math.sin(T * 7) * on, z)
    fr[TB:] = table(None); [memo.put(fr, name(nm, nm == c['me']), 800 if nm == c['me'] else 220, TB - 24) for nm in names]
    dc = c.get('doc')                                                          # 각서처럼 이야기의 물건: 말이 나온 줄에서 화면 가운데로 튀어나온다
    for q in (dc or {}).get('at', []):
        if j == q[0] and v > .25: memo.put(fr, paperdoc(dc['title'], [r for i, r in enumerate(dc['rows']) if i <= q[1]]), 222 if who[j] == c['me'] else 850, 1440, .74 * memo.back((v - .25) / .22))
    memo.put(fr, head(c['top']), 535, 372, 1.); return fr
