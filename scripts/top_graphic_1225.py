"""12/25(금) 영상 그림: 미중 무역 휴전 연장 보도에 다우 +0.86%(50,539)·S&P 500 6주 만 최고 종가, 반도체는 거꾸로 하락."""
import csv
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-25'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
rows=[r for r in list(csv.reader(open('data/fund/SPY.csv')))[1:] if r[4]][-60:]
cs=[float(r[4]) for r in rows]
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
x0,x1,y0,y1=50,760,90,470; lo=min(cs)*0.97; hi=max(cs)*1.01; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4); d.line((x0,y1,x1,y1),fill=K,width=3)
ex,ey=pts[-1]; d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
d.text((ex-14,ey-26),f'종가 {cs[-1]:.2f}',font=F(BL,30),fill=K,anchor='rs')
d.text((x0+4,y1-40),f'{rows[0][0][5:].replace("-","/")} 시작',font=F(BO,22),fill=K)
d.text((x0,30),'S&P 500 추종 ETF(SPY), 최근 60거래일 종가 (달러)',font=F(BO,28),fill=K)
d.rectangle((800,30,1170,470),fill=K)
d.text((820,40),'DOW',font=F(BL,96),fill=P); d.text((822,170),'▲0.86%',font=F(BL,64),fill=P)
d.line((825,270,1145,270),fill=P,width=3)
d.text((822,290),'50,539',font=F(BL,44),fill=P); d.text((822,350),'미중 휴전 연장',font=F(BL,36),fill=P)
d.text((824,412),'12/24 조기 폐장 종가 · S&P 6주 만 최고',font=F(BO,20),fill=P)
d.text((50,500),'12/24 하루 등락 — 지수는 오르고 반도체는 내렸다',font=F(BO,28),fill=K)
S={l.split('|')[0]:float(l.split(',')[3]) for l in open('data/summary.txt') if '|' in l and not l.startswith('sym')}
MV={l.split(",")[0]:float(l.split(",")[3]) for l in open("data/movers_raw.txt") if l.count(",")>5}
vals=[('다우',S['^DJI']),('S&P 500',S['^GSPC']),('나스닥',S['^IXIC']),('반도체지수',S['^SOX']),('반도체 3배(SOXL)',MV['SOXL']),('마이크론',S['MU'])]
mx=max(abs(v) for _,v in vals)
for j,(n,v) in enumerate(vals):
    col=j%2; row=j//2; x=50+col*570; y=548+row*56; w=max(4,int(170*abs(v)/mx))
    d.text((x,y+2),n,font=F(BO,24),fill=K); d.rectangle((x+215,y+6,x+215+w,y+42),fill=K if v>=0 else M)
    d.text((x+225+w,y+2),('▲' if v>=0 else '▼')+f'{abs(v):.2f}%',font=F(BL,28),fill=K)
d.text((50,722),'12/24 미국 종가(CNBC 일봉, 오후 1시 조기 폐장) · 하루 등락은 12/23 종가 대비',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',vals)
