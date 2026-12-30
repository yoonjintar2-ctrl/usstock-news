"""시장 지도(트리맵) — 12/30 발행인 "트리맵도 적절한 부분에 표시해줘".
칸 크기 = S&P 500 비중(data/sp500_top100.txt), 등락 = 직전 거래일 종가(data/tm_daily.json). 상위 약 90개.
12/30 발행인: 트리맵만은 미국식 — 오름 = 녹색 ▲, 내림 = 붉은색 ▼. 강조하지 않는 칸은 같은 색 계열에서 채도만 낮춘다.
대본: {"part": "지도", "kind": "news", "treemap": true, "focus": [["반도체", "GOOGL"], ["에너지"]], ...} — focus 는 줄마다 강조할 묶음 이름이나 티커.
미리보기: python3 scripts/video/treemap.py /tmp/t.png"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
F = lambda w, s: ImageFont.truetype(f'{R}/assets/fonts/Pretendard-{w}.otf', s)
G = {'반도체': 'NVDA AVGO MU AMD INTC TXN AMAT LRCX KLAC QCOM ADI MRVL ARM SNDK TER', '기술·보안': 'AAPL MSFT CSCO PLTR PANW ORCL ANET CRWD IBM DELL APH FTNT STX WDC ACN ADP CRM APP NOW ADBE INTU SNPS CDNS HPE',
     '인터넷·소비': 'AMZN GOOGL META TSLA WMT COST KO PG HD PM NFLX DIS MCD PEP TJX MO LOW SBUX UBER VZ TMUS T BKNG CMCSA NKE',
     '금융': 'BRK.B V JPM MA BAC MS WFC GS AXP C BLK SCHW CB SPGI PGR CME COF BX ICE', '헬스케어': 'LLY JNJ ABBV MRK UNH TMO AMGN GILD ABT DHR PFE ISRG VRTX MCK SYK BSX MDT BMY',
     '산업·부동산': 'GE RTX CAT LIN GEV WELL UNP DE LMT ETN BA PLD PH HON EQIX AMT', '에너지·전력': 'XOM CVX COP NEE CEG SO DUK WMB VLO PSX MPC'}
KO = dict(AAPL='애플', MSFT='마이크로소프트', NVDA='엔비디아', AMZN='아마존', AVGO='브로드컴', META='메타', GOOGL='구글', TSLA='테슬라', LLY='일라이릴리', WMT='월마트', V='비자', JPM='JP모건', MU='마이크론', AMD='AMD', XOM='엑손모빌', JNJ='존슨앤존슨', MA='마스터카드', CSCO='시스코', PLTR='팔란티어', COST='코스트코', CVX='셰브론', PANW='팔로알토', KO='코카콜라', PG='P&G', ORCL='오라클', NFLX='넷플릭스', HD='홈디포', DIS='디즈니', INTC='인텔', CRWD='크라우드스트라이크', FTNT='포티넷', GE='GE', CAT='캐터필러', BAC='BofA', UNH='유나이티드헬스', COP='코노코필립스', UBER='우버', NEE='넥스트에라', ABBV='애브비', MCD='맥도날드', SNDK='샌디스크', WDC='웨스턴디지털', STX='씨게이트', LRCX='램리서치', AMAT='AMAT', IBM='IBM', BA='보잉')
KO['BRK.B'] = '버크셔'


def load():
    T = json.load(open(f'{R}/data/tm_daily.json')); W = {}
    for x in open(f'{R}/data/sp500_top100.txt').read().strip().split(';'):
        p = x.split(',')
        if len(p) > 2: W[p[0]] = float(p[1])
    if 'GOOG' in W: W['GOOGL'] = W.get('GOOGL', 0) + W.pop('GOOG')
    out = {}; miss = []
    for g, s in G.items():
        L = []
        for t in s.split():
            k = t.replace('.', '-')
            if t in W and k in T: L.append((t, W[t], T[k][5]))
        out[g] = L
    miss = [t for t in W if not any(t in s.split() for s in G.values())]
    return {g: v for g, v in out.items() if v}, miss, max(v[0] for v in T.values())


def squarify(it, x, y, w, h):
    """[(key, 크기)] 큰 것부터 → {key: (x, y, w, h)}"""
    it = sorted(it, key=lambda a: -a[1]); tot = sum(a[1] for a in it); it = [(k, v * w * h / tot) for k, v in it]; out = {}
    def worst(r, s): S = sum(v for _, v in r); return max(max(s * s * v / S ** 2, S ** 2 / (s * s * v)) for _, v in r)
    while it:
        s = min(w, h); r = [it[0]]; i = 1
        while i < len(it) and worst(r + [it[i]], s) <= worst(r, s): r.append(it[i]); i += 1
        S = sum(v for _, v in r); it = it[i:]; q = S / s; p = 0
        for k, v in r:
            L = v / q; out[k] = (x, y + p, q, L) if w >= h else (x + p, y, L, q); p += L
        if w >= h: x += q; w -= q
        else: y += q; h -= q
    return out


def color(c):
    t = min(1, abs(c) / 3) ** .55; a, b = ((150, 186, 160), (14, 138, 62)) if c >= .05 else ((206, 160, 156), (196, 28, 32)) if c <= -.05 else ((150, 152, 156),) * 2
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Tree:
    """render.py 의 Pic3D 와 같은 자리. at(p) → 그림"""
    def __init__(self, w, h, focus):
        D, _, self.date = load(); S = 2; W, H = w * S, h * S; full = Image.new('RGB', (W, H), (237, 237, 237)); foc = None; cells = []
        gs = squarify([(g, sum(a[1] for a in v)) for g, v in D.items()], 0, 0, W, H)
        for g, (x, y, gw, gh) in gs.items():
            hd = 40 * S // 2 + 14
            for t, (cx, cy, cw, ch) in squarify([(a[0], a[1]) for a in D[g]], x + 5, y + hd, gw - 10, gh - hd - 5).items(): cells.append((g, t, cx, cy, cw, ch, next(a[2] for a in D[g] if a[0] == t)))
        def paint(only):
            im = Image.new('RGB', (W, H), (237, 237, 237)); d = ImageDraw.Draw(im)
            for g, (x, y, gw, gh) in gs.items(): d.rectangle((x + 3, y + 3, x + gw - 3, y + gh - 3), fill=(30, 30, 30)); d.text((x + 14, y + 8), g, font=F('Bold', 34), fill=(235,) * 3)
            for g, t, x, y, cw, ch, c in cells:
                on = only is None or g in only or t in only; col = color(c); lum = sum(col) / 3; ink = (255,) * 3
                if not on: m = sum(col) / 3; col = tuple(int((v * .34 + m * .66) * .45 + 212 * .55) for v in col); ink = (118,) * 3
                d.rectangle((x + 2, y + 2, x + cw - 2, y + ch - 2), fill=col)
                a = KO.get(t, t); b = f"{'▲' if c >= .05 else '▼' if c <= -.05 else ''}{abs(c):.1f}%"; s = int(min(88, ch * .32))
                while s > 17 and max(d.textlength(a, font=F('ExtraBold', s)), d.textlength(b, font=F('Bold', int(s * .82)))) > cw - 16: s -= 1
                if s <= 25 and a != t: a = t; s = int(min(40, ch * .32)); 
                while s > 17 and max(d.textlength(a, font=F('ExtraBold', s)), d.textlength(b, font=F('Bold', int(s * .82)))) > cw - 12: s -= 1
                if s >= 24: d.text((x + cw / 2, y + ch / 2 - s * .5), a, font=F('ExtraBold', s), fill=ink, anchor='mm'); d.text((x + cw / 2, y + ch / 2 + s * .56), b, font=F('Bold', int(s * .82)), fill=ink, anchor='mm')
            return im.resize((w, h), Image.LANCZOS)
        self.a = paint(None); self.b = paint(set(focus)) if focus else self.a

    def at(self, p):
        t = min(1, max(0, (p - .28) / .1)); return Image.blend(self.a, self.b, t) if 0 < t < 1 else (self.b if t else self.a).copy()


if __name__ == '__main__':
    a = Tree(900, 690, ['반도체', 'GOOGL']); b = Tree(900, 690, ['에너지·전력', 'FTNT', 'PANW', 'CRWD', 'CSCO']); g = Image.new('RGB', (2720, 690), 'white')
    for i, m in enumerate((a.a, a.b, b.b)): g.paste(m, (i * 910, 0))
    g.save(sys.argv[1]); print(a.date, '묶음에 없는 종목:', load()[1])
