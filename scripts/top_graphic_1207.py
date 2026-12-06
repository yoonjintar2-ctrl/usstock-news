"""12/7(월) 주말 요약 호 그림: top(BTC 주말 보도 시세 계단 막대 + 청산 박스), top2(23/5 거래 하루 시간표 — 한국 시간 24칸 띠).
숫자는 data/build_issue15.py 출처(CoinReporter·Wisevoter·Kiplinger) 확인값만."""
from PIL import Image, ImageDraw, ImageFont
BL = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F = lambda p, s: ImageFont.truetype(p, s)
D = '2026-12-07'; P = (236, 234, 228); K = (20, 20, 20); G = (130, 130, 130)
FX = 1318.2

# top: 보도된 시점별 비트코인 값(세로 막대) — 0선 아님에 주의(축 표기)
im = Image.new('RGB', (1200, 750), P); d = ImageDraw.Draw(im)
d.text((50, 10), 'BTC', font=F(BL, 170), fill=K)
d.text((60, 220), '주말 보안 우려 · 2024년 2월 이후 최저', font=F(BO, 32), fill=K)
pts = [('목 급락', 50700), ('금 밤 저점', 41666), ('토 저점', 40833), ('토 16시', 44913), ('일 13시 반', 44330)]
x0, y0, y1 = 70, 330, 640; lo, hi = 38000, 52000; bw = 118
d.text((x0, y0 - 40), '보도된 시점별 값(달러 · 한국 시간) · 세로축 3만 8천부터', font=F(BO, 22), fill=G)
for i, (lab, v) in enumerate(pts):
    x = x0 + i * 140; top = y1 - (v - lo) / (hi - lo) * (y1 - y0)
    solid = lab.endswith('저점')
    d.rectangle((x, top, x + bw, y1), fill=K if solid else P, outline=K, width=4)
    d.text((x, top - 40), f'{v/1000:.1f}k', font=F(BL, 30), fill=K)
    d.text((x, y1 + 10), lab, font=F(BO, 22), fill=K)
d.line((x0 - 10, y1, x0 + 5 * 140, y1), fill=K, width=3)
d.rectangle((800, 30, 1160, 200), fill=K)
d.text((820, 42), '하루 청산(빚투 정리)', font=F(BO, 26), fill=P)
d.text((820, 80), '36.2억 달러', font=F(BL, 54), fill=P)
d.text((820, 152), f'약 {36.2e8*FX/1e12:.1f}조 원', font=F(BO, 30), fill=P)
d.rectangle((820, 300, 1160, 470), outline=K, width=5)
d.text((840, 312), '24시간 변동', font=F(BO, 26), fill=K)
d.text((840, 350), '-12.3%', font=F(BL, 64), fill=K)
d.text((840, 430), '토 16시 기준', font=F(BO, 22), fill=G)
d.rectangle((820, 500, 1160, 640), outline=K, width=3)
d.text((840, 512), 'ETH', font=F(BL, 40), fill=K); d.text((840, 566), '1,390달러 안팎', font=F(BO, 30), fill=K)
d.text((60, 700), '출처: CoinReporter(CoinGecko·Bitstamp)·Wisevoter · 2026-12-04~06', font=F(BO, 22), fill=G)
im.save(f'img/{D}-top.jpg', quality=88)

# top2: 한국 시간 하루 시간표 띠
im = Image.new('RGB', (1200, 750), P); d = ImageDraw.Draw(im)
d.text((50, 18), '23/5', font=F(BL, 150), fill=K)
d.text((60, 220), '나스닥·NYSE 아카 · 하루 23시간 거래 시작', font=F(BO, 32), fill=K)
d.rectangle((800, 30, 1160, 200), fill=K)
d.text((820, 42), '첫 밤 거래(한국 시간)', font=F(BO, 26), fill=P)
d.text((820, 80), '월 11:00', font=F(BL, 64), fill=P)
d.text((820, 160), '뉴욕 일 21:00', font=F(BO, 26), fill=P)
# 띠: 한국 시간 10시부터 다음날 10시
X0, X1, Y0, Y1 = 60, 1140, 360, 470; hw = (X1 - X0) / 24
seg = [(10, 11, '멈춤', 'pause'), (11, 18, '밤 거래', 'night'), (18, 23.5, '장 전', 'pre'), (23.5, 30, '정규장', 'reg'), (30, 34, '장 후', 'post')]
for a, b, lab, k in seg:
    xa, xb = X0 + (a - 10) * hw, X0 + (b - 10) * hw
    if k == 'reg': d.rectangle((xa, Y0, xb, Y1), fill=K)
    elif k == 'pause': d.rectangle((xa, Y0, xb, Y1), fill=P, outline=G, width=2)
    elif k == 'night':
        d.rectangle((xa, Y0, xb, Y1), fill=P, outline=K, width=4)
        for xx in range(int(xa) + 6, int(xb), 14): d.line((xx, Y0 + 4, xx, Y1 - 4), fill=K, width=3)
    else: d.rectangle((xa, Y0, xb, Y1), fill=P, outline=K, width=4)
    tc = P if k == 'reg' else K
    fnt = F(BL, 26 if k != 'pause' else 20)
    tw = fnt.getbbox(lab)[2]
    if k == 'night':
        d.rectangle(((xa + xb) / 2 - tw / 2 - 8, Y0 + 32, (xa + xb) / 2 + tw / 2 + 8, Y0 + 74), fill=P)
    d.text(((xa + xb) / 2 - tw / 2, Y0 + 36), lab, font=fnt, fill=tc)
for h, lab in [(11, '11시'), (18, '18시'), (23.5, '23:30'), (30, '06시'), (34, '10시')]:
    x = X0 + (h - 10) * hw; d.line((x, Y1, x, Y1 + 16), fill=K, width=3)
    fw = F(BO, 22).getbbox(lab)[2]; d.text((min(max(x - fw / 2, X0), X1 - fw), Y1 + 20), lab, font=F(BO, 22), fill=K)
d.text((X0, Y0 - 44), '한국 시간 하루 시간표(평일)', font=F(BO, 24), fill=G)
d.text((60, 560), '· 밤 거래: 뉴욕 21:00~04:00 = 한국 11:00~18:00', font=F(BO, 28), fill=K)
d.text((60, 605), '· 밤 거래는 지정가만 · 종목은 증권사마다 다름', font=F(BO, 28), fill=K)
d.text((60, 700), '출처: Kiplinger · CNBC · 겨울(서머타임 아님) 기준', font=F(BO, 22), fill=G)
im.save(f'img/{D}-top2.jpg', quality=88)
print('ok')
