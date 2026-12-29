"""12/30(수) 영상 그림: 12/29 미국장 마이크론 -4.54%, 반도체 지수 -1.94%, 미국 10년 금리 5.07%(CNBC 일봉 12/29)."""
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-30'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
S={}
for ln in open('data/summary.txt'):
    p=ln.strip().split('|')
    if len(p)==2 and p[0] in ('MU','SNDK','^GSPC','^SOX','^IXIC','^TNX','KRW=X'):
        v=p[1].split(','); S[p[0]]=dict(c=float(v[1]),pv=float(v[2]),chg=float(v[3]),o=float(v[4]),h=float(v[5]),l=float(v[6]))
s=S['MU']; fx=S['KRW=X']['c']
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.rectangle((40,30,620,470),fill=K)
d.text((62,40),'MU',font=F(BL,120),fill=P)
d.text((64,196),f'{s["c"]:.2f}달러',font=F(BL,58),fill=P)
d.text((64,272),f'▼{abs(s["chg"]):.1f}% 하루',font=F(BL,62),fill=P)
d.text((64,350),'▼11.0% 일주일',font=F(BL,50),fill=P)
d.line((66,420,595,420),fill=P,width=3)
d.text((64,430),f'12/29 미국 종가 · 약 {s["c"]*fx/10000:.1f}만 원',font=F(BO,24),fill=P)
d.text((660,34),'마이크론 하루 흐름',font=F(BO,30),fill=K)
pts=[('전날',s['pv']),('시가',s['o']),('최저',s['l']),('종가',s['c'])]
lo,hi=min(v for _,v in pts)-3,max(v for _,v in pts)+3
xy=[(690+i*150,300-(v-lo)/(hi-lo)*160) for i,(_,v) in enumerate(pts)]
d.line((680,300,1160,300),fill=G,width=2); d.line(xy,fill=K,width=8)
for i,((x,y),(n,v)) in enumerate(zip(xy,pts)):
    d.ellipse((x-12,y-12,x+12,y+12),fill=K)
    d.text((x,312),n,font=F(BO,26),fill=K,anchor='ma')
    d.text((x,y-22),f'{v:.0f}',font=F(BL,26),fill=K,anchor='ms')
d.text((660,370),f'반도체 지수 ▼{abs(S["^SOX"]["chg"]):.1f}%',font=F(BL,40),fill=K)
d.text((660,420),f'샌디스크 ▼{abs(S["SNDK"]["chg"]):.1f}% · 나스닥 ▼{abs(S["^IXIC"]["chg"]):.1f}%',font=F(BO,28),fill=K)
d.rectangle((40,500,1160,700),outline=K,width=5)
d.text((70,516),'같은 날 미국 10년 국채 금리',font=F(BO,34),fill=K)
d.text((70,566),f'{S["^TNX"]["c"]:.2f}%',font=F(BL,84),fill=K)
d.text((640,530),'실적 발표 뒤로',font=F(BO,32),fill=K)
d.text((640,578),'하루도 못 올랐다는 보도',font=F(BL,40),fill=K)
d.text((640,636),'(247월스트리트 12/29)',font=F(BO,26),fill=K)
d.text((40,718),f'CNBC 일봉(12/29 미국 종가) · 1달러 약 {fx:,.0f}원 · 투자 권유 아님',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88); print('ok',s,fx)
