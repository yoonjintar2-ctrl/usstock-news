"""12/23(수) 영상 그림: 샌디스크 -6.0%(하원 AI 칩 수출 규제 법안 통과 → 반도체 일제 하락) 60일 흐름 + 반도체 하루 등락."""
import json
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-23'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
rows=json.load(open('data/sndk_daily.json'))[-60:]
cs=[r[4] for r in rows]; last=rows[-1]; prev=rows[-2][4]; chg=(last[4]/prev-1)*100
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
x0,x1,y0,y1=50,760,90,470; lo=min(cs)*0.75; hi=max(cs)*1.05; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4); d.line((x0,y1,x1,y1),fill=K,width=3)
ex,ey=pts[-1]; d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
d.text((ex-14,ey-40),f'종가 {last[4]:.2f}',font=F(BL,30),fill=K,anchor='rs')
d.text((x0+4,pts[0][1]-44),f'{rows[0][0][5:].replace("-","/")} {cs[0]:.0f}',font=F(BO,24),fill=K)
d.text((x0,30),'샌디스크, 최근 60거래일 종가 흐름 (달러)',font=F(BO,28),fill=K)
d.rectangle((800,30,1170,470),fill=K)
d.text((820,40),'SNDK',font=F(BL,96),fill=P); d.text((822,170),('▲' if chg>=0 else '▼')+f'{abs(chg):.2f}%',font=F(BL,64),fill=P)
d.line((825,270,1145,270),fill=P,width=3)
d.text((822,290),'AI 칩 수출 규제',font=F(BL,38),fill=P); d.text((822,345),'법안 하원 통과',font=F(BL,38),fill=P)
d.text((824,412),'12/22 미국 종가 · 서명만 남아',font=F(BO,22),fill=P)
d.text((50,500),'12/22 하루 등락 — 반도체 줄줄이 하락',font=F(BO,28),fill=K)
MV={l.split(",")[0]:float(l.split(",")[3]) for l in open("data/movers_raw.txt") if l.count(",")>5}
bars=[('반도체 3배(SOXL)','SOXL'),('샌디스크','SNDK'),('엔비디아','NVDA'),('웨스턴디지털','WDC'),('씨게이트','STX'),('마이크론','MU')]
vals=[(n,MV[t]) for n,t in bars]; mx=max(abs(v) for _,v in vals)
for j,(n,v) in enumerate(vals):
    col=j%2; row=j//2; x=50+col*570; y=548+row*56; w=int(170*abs(v)/mx)
    d.text((x,y+2),n,font=F(BO,24),fill=K); d.rectangle((x+215,y+6,x+215+w,y+42),fill=K if j<2 else M)
    d.text((x+225+w,y+2),('▲' if v>=0 else '▼')+f'{abs(v):.2f}%',font=F(BL,28),fill=K)
d.text((50,722),'12/22 미국 종가(CNBC 일봉) · 하루 등락은 12/21 종가 대비',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',round(chg,2),vals)
