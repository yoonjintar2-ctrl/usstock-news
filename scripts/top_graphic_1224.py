"""12/24(목) 영상 그림: 엔비디아 +4.36%(수출 규제 법안 충격 하루 만에 반등, 뜨거운 PCE 에도) 60일 흐름 + 반도체·메모리 하루 등락."""
import csv
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-24'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
rows=[r for r in list(csv.reader(open('data/fund/NVDA.csv')))[1:] if r[4]][-60:]
cs=[float(r[4]) for r in rows]; chg=(cs[-1]/cs[-2]-1)*100
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
x0,x1,y0,y1=50,760,90,470; lo=min(cs)*0.85; hi=max(cs)*1.05; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4); d.line((x0,y1,x1,y1),fill=K,width=3)
ex,ey=pts[-1]; d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
px,py=pts[-2]; d.ellipse((px-7,py-7,px+7,py+7),outline=K,width=3)
d.text((ex-14,ey-40),f'종가 {cs[-1]:.2f}',font=F(BL,30),fill=K,anchor='rs')
d.text((x0+4,pts[0][1]+16),f'{rows[0][0][5:].replace("-","/")} {cs[0]:.0f}',font=F(BO,24),fill=K)
d.text((x0,30),'엔비디아, 최근 60거래일 종가 흐름 (달러)',font=F(BO,28),fill=K)
d.rectangle((800,30,1170,470),fill=K)
d.text((820,40),'NVDA',font=F(BL,96),fill=P); d.text((822,170),('▲' if chg>=0 else '▼')+f'{abs(chg):.2f}%',font=F(BL,64),fill=P)
d.line((825,270,1145,270),fill=P,width=3)
d.text((822,290),'법안 충격',font=F(BL,38),fill=P); d.text((822,345),'하루 만에 반등',font=F(BL,38),fill=P)
d.text((824,412),'12/23 미국 종가 · PCE 뜨거웠는데도',font=F(BO,22),fill=P)
d.text((50,500),'12/23 하루 등락 — 반도체·메모리',font=F(BO,28),fill=K)
MV={l.split(",")[0]:float(l.split(",")[3]) for l in open("data/movers_raw.txt") if l.count(",")>5}
bars=[('반도체 3배(SOXL)','SOXL'),('엔비디아','NVDA'),('웨스턴디지털','WDC'),('씨게이트','STX'),('샌디스크','SNDK'),('마이크론','MU')]
vals=[(n,MV[t]) for n,t in bars]; mx=max(abs(v) for _,v in vals)
for j,(n,v) in enumerate(vals):
    col=j%2; row=j//2; x=50+col*570; y=548+row*56; w=max(4,int(170*abs(v)/mx))
    d.text((x,y+2),n,font=F(BO,24),fill=K); d.rectangle((x+215,y+6,x+215+w,y+42),fill=K if j<2 else M)
    d.text((x+225+w,y+2),('▲' if v>=0 else '▼')+f'{abs(v):.2f}%',font=F(BL,28),fill=K)
d.text((50,722),'12/23 미국 종가(CNBC 일봉) · 하루 등락은 12/22 종가 대비',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',round(chg,2),vals)
