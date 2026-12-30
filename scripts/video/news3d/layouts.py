#!/usr/bin/env python3
"""아침 총정리 화면 시안 3종 — python3 layouts.py <그림폴더> <출력폴더>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts')
F = lambda w, s: ImageFont.truetype(f'{FD}/Pretendard-{w}.otf', s); W, H = 1080, 1920
S = dict(heist=dict(tag='큰일 ①', head='구글, AI 코드 도난', big='제미나이 2종', rows=[('언제', '12월 24~25일'), ('구글 설명', '고객 정보 유출 흔적 없음'), ('주가', '알파벳 ▼1.6%')], sub='제미나이 AI 두 종의'),
         cross=dict(tag='큰일 ②', head='S&P 500 데드크로스', big='7,394 < 7,399', rows=[('50일 평균', '7,394'), ('200일 평균', '7,399'), ('주의', '뒤늦게 뜨는 신호')], sub='요즘 흐름이 약해졌단 뜻'),
         hearing=dict(tag='정책·세계', head='AI 대표 5명, 의회로', big='2월 9일', rows=[('어디서', '미국 하원 청문회'), ('주제', 'AI 안전'), ('누가', '오픈AI·앤트로픽·구글·메타·스페이스X')], sub='AI 회사 대표 다섯 명이'))
def fit(d, t, w, s, mx):
    while d.textlength(t, font=F(w, s)) > mx: s -= 2
    return F(w, s)
def sub(d, t, y, dark=False):
    f = F('ExtraBold', 62); w = d.textlength(t, font=f)
    d.rounded_rectangle((W / 2 - w / 2 - 28, y, W / 2 + w / 2 + 28, y + 90), 16, fill=(255, 255, 255), outline=(17, 17, 17), width=3); d.text((W / 2, y + 45), t, font=f, fill=(17, 17, 17), anchor='mm')
def A(k, s):                                            # 신문 지면 + 3D 사진칸
    im = Image.new('RGB', (W, H), (236, 236, 236)); d = ImageDraw.Draw(im); K = (17, 17, 17)
    d.text((90, 150), '미국주식 늬우스', font=F('Bold', 40), fill=(110,) * 3); d.text((90, 196), '12월 30일', font=F('Black', 110), fill=K); d.text((90 + d.textlength('12월 30일', font=F('Black', 110)) + 20, 252), '(수) 마감 총정리', font=F('ExtraBold', 48), fill=K); d.line((90, 336, 990, 336), fill=K, width=5)
    f = F('ExtraBold', 38); tw = d.textlength(s['tag'], font=f); d.rectangle((90, 366, 118 + tw, 420), fill=K); d.text((104, 371), s['tag'], font=f, fill=(236,) * 3); d.text((90, 432), s['head'], font=fit(d, s['head'], 'Black', 84, 900), fill=K)
    p = Image.open(f'{D}/{k}_studio.png').convert('RGB').resize((900, 700)).crop((0, 60, 900, 600)); im.paste(p, (90, 552)); d.rectangle((90, 552, 990, 1092), outline=K, width=4)
    y = 1112
    for a, b in s['rows'][:3]:
        d.text((90, y + 5), a, font=F('SemiBold', 34), fill=(105,) * 3); d.text((990, y), b, font=fit(d, b, 'ExtraBold', 44, 680), fill=K, anchor='ra'); y += 62; d.line((90, y - 3, 990, y - 3), fill=(200,) * 3, width=2)
    sub(d, s['sub'], 1312); d.text((90, 1840), '※ 투자 판단과 책임은 본인에게 있습니다', font=F('SemiBold', 28), fill=(110,) * 3); return im
def B(k, s):                                            # 화면 가득 시네마틱
    p = Image.open(f'{D}/{k}_dark.png').convert('RGB'); im = Image.new('RGB', (W, H)); im.paste(p, (0, 170)); top = p.crop((0, 0, W, 8)).resize((W, 170)); im.paste(top, (0, 0))
    g = Image.new('L', (1, H), 0)
    for y in range(H): g.putpixel((0, y), int(max(0, 1 - y / 640) ** .8 * 170 + max(0, (y - 1080) / 500) * 235) if (y < 640 or y > 1080) else 0)
    im.paste(Image.new('RGB', (W, H), (4, 8, 16)), (0, 0), g.resize((W, H)).point(lambda v: min(v, 235))); d = ImageDraw.Draw(im)
    d.text((90, 170), '12.30 (수) 마감 총정리', font=F('Bold', 40), fill=(150, 175, 205)); d.rectangle((90, 232, 102, 232 + 58), fill=(255, 90, 60)); d.text((120, 234), s['tag'], font=F('ExtraBold', 44), fill=(255, 120, 95))
    d.text((90, 300), s['head'], font=fit(d, s['head'], 'Black', 100, 900), fill=(255, 255, 255))
    sub(d, s['sub'], 1232); y = 1350
    for a, b in s['rows'][:2]: d.text((90, y + 4), a, font=F('SemiBold', 34), fill=(140, 165, 195)); d.text((860, y), b, font=fit(d, b, 'ExtraBold', 44, 560), fill=(240, 245, 255), anchor='ra'); y += 62
    d.text((90, 1840), '※ 투자 판단과 책임은 본인에게 있습니다', font=F('SemiBold', 28), fill=(110, 125, 150)); return im
def C(k, s):                                            # 마스코트 미니어처 + 둥근 카드
    p = Image.open(f'{D}/{k}_diorama.png').convert('RGB'); im = Image.new('RGB', (W, H)); im.paste(p.crop((0, 0, W, 10)).resize((W, 330)), (0, 0)); im.paste(p, (0, 300))
    b = p.crop((0, 1070, W, 1080)).resize((W, H - 1380)); im.paste(b, (0, 1380)); m = Image.new('L', (W, 40)); [m.paste(int(255 * i / 40), (0, i, W, i + 1)) for i in range(40)]; im.paste(p.crop((0, 0, W, 40)), (0, 300), m)
    d = ImageDraw.Draw(im); K = (16, 42, 67); d.rounded_rectangle((90, 160, 90 + d.textlength(s['tag'], font=F('ExtraBold', 40)) + 48, 222), 31, fill=(240, 106, 91)); d.text((114, 166), s['tag'], font=F('ExtraBold', 40), fill=(255,) * 3); d.text((990, 170), '12.30 마감 총정리', font=F('Bold', 38), fill=(120, 110, 95), anchor='ra')
    d.text((90, 238), s['head'], font=fit(d, s['head'], 'Black', 96, 900), fill=K)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((90, 1196, 990, 1404), 34, fill=(60, 40, 10, 70)); im.paste(Image.new('RGB', (W, H), (110, 85, 50)), (0, 8), sh.filter(ImageFilter.GaussianBlur(16)).split()[3]); d = ImageDraw.Draw(im); d.rounded_rectangle((90, 1190, 990, 1398), 34, fill=(255, 255, 255)); y = 1208
    for a, b in s['rows'][:3]: d.text((126, y + 5), a, font=F('SemiBold', 34), fill=(125, 135, 150)); d.text((954, y), b, font=fit(d, b, 'ExtraBold', 42, 640), fill=K, anchor='ra'); y += 60
    sub(d, s['sub'], 1424); d.text((90, 1840), '※ 투자 판단과 책임은 본인에게 있습니다', font=F('SemiBold', 28), fill=(140, 125, 105)); return im
for n, fn in (('A', A), ('B', B), ('C', C)):
    im = [fn(k, S[k]) for k in ('heist', 'cross', 'hearing')]; sh = Image.new('RGB', (3 * 720 + 80, 1280 + 40), (70, 74, 80))
    for i, x in enumerate(im): x.save(f'{O}/{n}{i + 1}.png'); sh.paste(x.resize((720, 1280), Image.LANCZOS), (20 + i * 740, 20))
    sh.save(f'{O}/design-{n}.png')
print('ok')
