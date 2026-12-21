"""12/22(화) 영상 그림: top=샌디스크 장중 -5% → 마감 -0.5% (60일 흐름 + 12/21 장중 범위), 메모리 네 종목 하루 등락."""
import json
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-22'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
SM={l.split('|')[0]:l.split('|')[1].split(',') for l in open('data/summary.txt') if '|' in l and not l.startswith('sym')}
rows=json.load(open('data/sndk_daily.json'))[-60:]
cs=[r[4] for r in rows]; last=rows[-1]; prev=rows[-2][4]
lowpct=(last[3]/prev-1)*100; chg=(last[4]/prev-1)*100
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
x0,x1,y0,y1=50,760,90,470; lo=min(cs+[last[3]])*0.75; hi=max(cs)*1.05; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4); d.line((x0,y1,x1,y1),fill=K,width=3)
ex,ey=pts[-1]
d.line((ex,Yv(last[2]),ex,Yv(last[3])),fill=K,width=8)  # 12/21 장중 범위
d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
d.text((ex-14,Yv(last[3])+6),f'장중 {last[3]:.2f} ({lowpct:+.1f}%)',font=F(BO,24),fill=K,anchor='rt')
d.text((ex-14,ey-40),f'종가 {last[4]:.2f}',font=F(BL,30),fill=K,anchor='rs')
d.text((x0,30),'샌디스크, 최근 60거래일 종가 흐름 (달러)',font=F(BO,28),fill=K)
d.rectangle((800,30,1170,470),fill=K)
d.text((820,40),'SNDK',font=F(BL,96),fill=P); d.text((822,170),('▲' if chg>=0 else '▼')+f'{abs(chg):.2f}%',font=F(BL,64),fill=P)
d.line((825,270,1145,270),fill=P,width=3)
d.text((822,290),'장중엔',font=F(BL,44),fill=P); d.text((822,350),f'▼{abs(lowpct):.1f}%',font=F(BL,44),fill=P)
d.text((824,412),'12/21 미국 종가 · 거의 회복',font=F(BO,22),fill=P)
d.text((50,500),'12/21 하루 등락 — 메모리주는 대부분 1% 안쪽',font=F(BO,28),fill=K)
bars=[('샌디스크','SNDK'),('마이크론','MU'),('웨스턴디지털','WDC'),('씨게이트','STX')]
MV={l.split(",")[0]:float(l.split(",")[3]) for l in open("data/movers_raw.txt") if l.count(",")>5}
vals=[(n,float(SM[t][3]) if t in SM else MV[t]) for n,t in bars]; mx=max(abs(v) for _,v in vals)
for j,(n,v) in enumerate(vals):
    col=j%2; row=j//2; x=50+col*570; y=555+row*80; w=int(240*abs(v)/mx)
    d.text((x,y+4),n,font=F(BO,26),fill=K); d.rectangle((x+175,y+4,x+175+w,y+48),fill=K if j==0 else M)
    d.text((x+185+w,y+4),('▲' if v>=0 else '▼')+f'{abs(v):.2f}%',font=F(BL,30),fill=K)
d.text((50,718),'12/21 미국 종가·장중 저가(CNBC 일봉) · 하루 등락은 12/18 종가 대비',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',round(lowpct,2),round(chg,2),vals)
