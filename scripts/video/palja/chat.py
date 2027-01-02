"""말풍선 대화 장면(2027-01-02). 메신저 상표를 본뜨지 않은 우리 수첩 모양. palja.py 가 부른다
대본: {"chat":{"me":"엄마","top":"일흔 넘은 엄마가|남자를 데려왔다","face":{"엄마":"cut/06a1","아들":"cut/06a3"},"f":{"줄 번호":"cut/그림"},"st":{"줄 번호":"cut/큰 그림"},"red":["각서"]},
      "who":{"0":"아들", …모든 줄}, "emo":{"0":"angry"}, "snds":{"3":"sting"}, "lines":[[화면,읽는 말],…]}   한 줄 = 말풍선 하나"""
import math, numpy as np, cv2
from PIL import Image, ImageDraw
import memo
PF = memo.PF; W, H = 1080, 1920; TOP, BOT = 520, 1400; L, RR = 44, 936         # 아래·오른쪽은 쇼츠 버튼 자리라 비운다
INK = (44, 36, 30); MINE = (255, 214, 92); OTH = (255, 255, 255)
_c = {}
def face(e, prop):
    k = ('f', e)
    if k not in _c:
        a = prop(e, 900); al = a[..., 3] > 200; y = np.where(al.any(1))[0][0]; h = al.shape[0]; z = int(h * .40); hd = al[y:y + z]; xs = np.where(hd.any(0))[0]; cx = int(xs.mean()); x = max(0, cx - z // 2); q = a[max(0, y - 10):y - 10 + z, x:x + z]
        b = np.zeros((z, z, 3), 'f') + (228, 214, 190); q = cv2.copyMakeBorder(q, 0, z - q.shape[0], 0, z - q.shape[1], cv2.BORDER_CONSTANT, value=0).astype('f'); k1 = q[..., 3:] / 255; b = q[..., :3] + b * (1 - k1); s = 132
        b = cv2.resize(np.clip(b, 0, 255).astype('uint8'), (s * 2, s * 2), interpolation=cv2.INTER_AREA); m = Image.new('L', (s * 2, s * 2)); ImageDraw.Draw(m).ellipse((4, 4, s * 2 - 4, s * 2 - 4), fill=255); im = Image.fromarray(np.dstack([b, np.asarray(m)])); ImageDraw.Draw(im).ellipse((4, 4, s * 2 - 5, s * 2 - 5), outline=INK, width=7); _c[k] = np.asarray(im.resize((s, s), Image.LANCZOS))
    return _c[k]
def bubble(t, mine, red):
    k = ('b', t, mine)
    if k not in _c:
        f = PF('Black', 76); mw = 640; rows = []
        for p in t.split('|'): rows += memo.wrap(p, f, mw)
        # 한 글자짜리 줄이 남지 않게 다시 나눈다
        full = ' '.join(t.replace('|', ' ').split()); r2 = memo.wrap(full, f, mw); rows = r2 if len(r2) <= len(rows) and len(r2[-1]) > 2 else rows
        w = int(max(f.getlength(r) for r in rows)) + 76; h = int(98 * len(rows)) + 46; im = Image.new('RGBA', (w + 40, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 8 if mine else 30
        d.rounded_rectangle((x + 3, 10, x + w + 1, h + 12), 40, fill=(0, 0, 0, 46)); col = MINE if mine else OTH
        d.polygon([(x + w - 30, 26), (x + w + 26, 20), (x + w - 14, 72)] if mine else [(x + 30, 26), (x - 26, 20), (x + 14, 72)], fill=col); d.rounded_rectangle((x, 4, x + w - 2, h + 4), 40, fill=col)
        for i, r in enumerate(rows):
            X = x + 37
            for wd in r.split(' '): hit = any(q in wd for q in red); d.text((X, 4 + 23 + 98 * i + 49), wd, font=f, fill=(200, 40, 34) if hit else INK, anchor='lm'); X += f.getlength(wd + ' ')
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
    c = s['chat']; who = [s['who'][str(j)] for j in range(len(s['ls']))]; st = [l[0][0] - .12 for l in s['ls']]
    if first: st[0] = -1.
    it = []; y = 0                                                          # 쌓인 높이
    for j, l in enumerate(s['lines']):
        if T < st[j]: break
        mine = who[j] == c['me']; b = bubble(l[0], mine, c.get('red', [])); g = 0 if j and who[j - 1] == who[j] else 1; it.append([j, 'b', b, mine, y + (26 if g else 4), g]); y = it[-1][4] + b.shape[0]
        e = c.get('st', {}).get(str(j))
        if e: it.append([j, 's', e, mine, y + 6, 0]); y += 396
    fr = memo.paper(W, H).copy(); fr[TOP - 20:] = (fr[TOP - 20:].astype('f') * .5 + np.array((196, 212, 216), 'f') * .5).astype('uint8'); cv2.line(fr, (0, TOP - 20), (W, TOP - 20), (150, 140, 120), 4)
    lay = fr.copy(); vis = BOT - TOP; j = len([1 for a in st if a <= T]) - 1; prev = [i for i in it if i[0] < j]; y0 = prev[-1][4] + (prev[-1][2].shape[0] if prev[-1][1] == 'b' else 390) if prev else 0
    u = min(1, max(0, (T - st[j]) / .22)) if j >= 0 else 1; e = 1 - (1 - u) ** 3; off = max(0, y0 - vis) * (1 - e) + max(0, y - vis) * e; nxt = next((a for a in st if a > T), None)
    for q in it:
        v = T - st[q[0]] - (.25 if q[1] == 's' else 0); z = 1. if first and q[0] == 0 else max(.03, memo.back(v / .26)) if v > 0 else 0; yy = TOP + q[4] - off
        if yy < TOP - 900: continue
        if q[1] == 'b':
            h, w = q[2].shape[:2]; x = RR - w if q[3] else L + 150
            if q[0] == j and v < .5: x += 7 * math.sin(v * 70) * math.exp(-v * 9) * (3 if s.get('emo', {}).get(str(j)) == 'angry' else 1)
            memo.put(lay, q[2], x + w / 2, yy + h / 2, z)
            if q[5] and not q[3]: memo.put(lay, face(c.get('f', {}).get(str(q[0])) or c['face'][who[q[0]]], prop), L + 70, yy + 68, min(1, z))
        else:
            a = prop(q[2], 400); memo.put(lay, a, (RR - 200) if q[3] else (L + 350), yy + 190 + 5 * math.sin(T * 3), z * .80)
    fr[TOP - 16:] = lay[TOP - 16:]
    if nxt and nxt - T < .32 and who[j + 1] != c['me']:                      # 상대가 쓰는 중 …
        for i in range(3): cv2.circle(fr, (L + 190 + i * 34, int(min(BOT - 10, TOP + y - off + 50) + 7 * math.sin(T * 14 + i))), 10, (110, 104, 96), -1, cv2.LINE_AA)
    memo.put(fr, head(c['top']), 535, 380, 1.); return fr
