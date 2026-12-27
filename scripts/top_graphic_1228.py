"""12/28(월) 영상 그림: 크리스마스 주간 — S&P 500 은 올랐는데 메모리주는 하락(최근 5거래일, summary w1), DDR5 현물값 12월 초 대비 -16%(트렌드포스 12/23)."""
import json
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-28'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
W={}
for ln in open('data/summary.txt'):
    p=ln.strip().split('|')
    if len(p)==2 and p[0] in ('MU','SNDK','^GSPC','^SOX'):
        v=p[1].split(','); W[p[0]]=(float(v[1]),float(v[-3]))
rows=json.load(open('data/sndk_daily.json'))[-60:]; cs=[r[4] for r in rows]
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.rectangle((40,30,620,470),fill=K)
d.text((62,40),'MU',font=F(BL,120),fill=P)
d.text((64,190),f'{W["MU"][0]:.2f}달러',font=F(BL,54),fill=P)
d.text((64,262),f'1주 ▼{abs(W["MU"][1]):.1f}%',font=F(BL,72),fill=P)
d.line((66,372,595,372),fill=P,width=3)
d.text((64,388),f'샌디스크 {W["SNDK"][0]:.2f}달러 · 1주 ▼{abs(W["SNDK"][1]):.1f}%',font=F(BO,30),fill=P)
d.text((64,430),'12/24 미국 종가 · 최근 5거래일',font=F(BO,22),fill=P)
# 오른쪽: 같은 기간 비교 막대
d.text((660,34),'같은 5거래일, 누가 올랐나',font=F(BO,30),fill=K)
items=[('S&P 500',W['^GSPC'][1]),('반도체 지수',W['^SOX'][1]),('샌디스크',W['SNDK'][1]),('마이크론',W['MU'][1])]
z=1010
for j,(n,v) in enumerate(items):
    y=100+j*88; w=int(abs(v)*11)
    d.text((660,y),n,font=F(BO,28),fill=K)
    if v>=0: d.rectangle((z,y+44,z+w,y+78),fill=M); d.text((z+w+8,y+40),f'▲{v:.1f}%',font=F(BL,30),fill=K)
    else: d.rectangle((z-w,y+44,z,y+78),fill=K); d.text((z-w-8,y+40),f'▼{abs(v):.1f}%',font=F(BL,30),fill=K,anchor='ra')
d.line((z,96,z,460),fill=G,width=2)
# 아래: 메모리 현물값 박스
d.rectangle((40,500,1160,700),outline=K,width=5)
d.text((70,516),'메모리 현물값',font=F(BO,34),fill=K)
d.text((70,566),'DDR5 ▼16%',font=F(BL,72),fill=K)
d.text((620,530),'12월 초 대비 (트렌드포스 12/23)',font=F(BO,28),fill=K)
d.text((620,580),'큰 고객과 맺는 고정거래가는',font=F(BO,30),fill=K)
d.text((620,626),'아직 오름세라는 보도',font=F(BL,34),fill=K)
d.text((40,718),'CNBC 일봉(12/24 미국 종가, 12/25 휴장) · 1주 = 12/17→12/24 · 1달러 약 1,333원',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',W)
