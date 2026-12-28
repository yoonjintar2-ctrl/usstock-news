"""12/29(화) 영상 그림: 칩 수출 규제 법안이 서명 없이 법이 된다는 날(12/28 미국장) — 샌디스크 장중 -5.3% → 종가 +0.3%, 반도체 지수 +0.8%(CNBC 일봉 12/28)."""
import json
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-29'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
S={}
for ln in open('data/summary.txt'):
    p=ln.strip().split('|')
    if len(p)==2 and p[0] in ('MU','SNDK','^GSPC','^SOX','^IXIC'):
        v=p[1].split(','); S[p[0]]=dict(c=float(v[1]),pv=float(v[2]),chg=float(v[3]),o=float(v[4]),h=float(v[5]),l=float(v[6]))
s=S['SNDK']; low=(s['l']/s['pv']-1)*100
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.rectangle((40,30,620,470),fill=K)
d.text((62,40),'SNDK',font=F(BL,112),fill=P)
d.text((64,186),f'{s["c"]:.2f}달러',font=F(BL,54),fill=P)
d.text((64,258),f'장중 ▼{abs(low):.1f}%',font=F(BL,58),fill=P)
d.text((64,330),f'→ 종가 ▲{s["chg"]:.1f}%',font=F(BL,58),fill=P)
d.line((66,412,595,412),fill=P,width=3)
d.text((64,424),'12/28 미국 종가 · 전날 87.46 → 장중 82.79 → 87.70',font=F(BO,22),fill=P)
# 오른쪽: 하루 가격 흐름(전날 종가 → 시가 → 장중 최저 → 종가)
d.text((660,34),'샌디스크 하루 흐름',font=F(BO,30),fill=K)
pts=[('전날',s['pv']),('시가',s['o']),('최저',s['l']),('종가',s['c'])]
lo,hi=min(v for _,v in pts)-1,max(v for _,v in pts)+1
xy=[(690+i*150,300-(v-lo)/(hi-lo)*200) for i,(_,v) in enumerate(pts)]
d.line((680,300,1160,300),fill=G,width=2)
d.line(xy,fill=K,width=8)
for i,((x,y),(n,v)) in enumerate(zip(xy,pts)):
    d.ellipse((x-12,y-12,x+12,y+12),fill=K)
    d.text((x,312),n,font=F(BO,26),fill=K,anchor='ma'); d.text((x+(0 if i in (0,3) else 18),y-22),f'{v:.2f}',font=F(BL,26),fill=K,anchor='ms' if i in (0,3) else 'ls')
d.text((660,370),f'반도체 지수 ▲{S["^SOX"]["chg"]:.1f}%',font=F(BL,40),fill=K)
d.text((660,420),f'S&P 500 ▼{abs(S["^GSPC"]["chg"]):.2f}% · 마이크론 ▼{abs(S["MU"]["chg"]):.1f}%',font=F(BO,28),fill=K)
# 아래: 법안 박스
d.rectangle((40,500,1160,700),outline=K,width=5)
d.text((70,516),'칩 수출 규제 법안',font=F(BO,34),fill=K)
d.text((70,566),'서명 없이 법으로',font=F(BL,64),fill=K)
d.text((640,530),'트럼프, 서명은 안 하고',font=F(BO,30),fill=K)
d.text((640,574),'법이 되게 두기로 (CNBC 12/27)',font=F(BO,30),fill=K)
d.text((640,626),'AI 칩 중국 판매 제한',font=F(BL,34),fill=K)
d.text((40,718),'CNBC 일봉(12/28 미국 종가) · 1달러 약 1,339원 · 투자 권유 아님',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',S['SNDK'],low)
