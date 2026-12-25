"""12/26(토) 영상 그림: 휴장 중 트럼프 '반도체 수출 규제 법안 서명하겠다'(AP 12/24) — 샌디스크 12/24 장중 +4.8% → 종가 +0.17%, 60일 흐름 + 12/24 하루 막대."""
import json
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-26'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
rows=json.load(open('data/sndk_daily.json'))[-60:]
cs=[r[4] for r in rows]; last=rows[-1]; prev=rows[-2][4]
chg=(last[4]/prev-1)*100; hi_chg=(last[2]/prev-1)*100
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
x0,x1,y0,y1=50,760,90,470; lo=min(cs)*0.75; hi=max(max(cs),last[2])*1.05; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4); d.line((x0,y1,x1,y1),fill=K,width=3)
ex,ey=pts[-1]; d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
d.text((ex-14,ey+44),f'종가 {last[4]:.2f}',font=F(BL,30),fill=K,anchor='rs')
d.text((x0+4,pts[0][1]-44),f'{rows[0][0][5:].replace("-","/")} {cs[0]:.0f}',font=F(BO,24),fill=K)
d.text((x0,30),'샌디스크, 최근 60거래일 종가 흐름 (달러)',font=F(BO,28),fill=K)
d.rectangle((800,30,1170,470),fill=K)
d.text((820,40),'SNDK',font=F(BL,96),fill=P)
d.text((822,168),f'장중 ▲{hi_chg:.1f}%',font=F(BL,50),fill=P)
d.text((822,232),f'종가 ▲{chg:.2f}%',font=F(BL,50),fill=P)
d.line((825,310,1145,310),fill=P,width=3)
d.text((822,325),'트럼프 "칩 수출',font=F(BL,36),fill=P); d.text((822,375),'규제 서명하겠다"',font=F(BL,36),fill=P)
d.text((824,432),'12/24 보도 · 하원 331 대 0',font=F(BO,22),fill=P)
# 12/24 하루 막대(전날 종가·장중 최고·종가)
d.text((50,500),'12/24(조기 폐장) 샌디스크 하루 — 올랐다가 제자리',font=F(BO,28),fill=K)
items=[('12/23 종가',prev),('12/24 장중 최고',last[2]),('12/24 종가',last[4])]
mn=80; mx=max(v for _,v in items)
for j,(n,v) in enumerate(items):
    y=548+j*56; w=int(560*(v-mn)/(mx-mn))+40
    d.text((50,y+2),n,font=F(BO,26),fill=K); d.rectangle((300,y+6,300+w,y+44),fill=K if j==1 else M)
    d.text((312+w,y+2),f'{v:.2f}',font=F(BL,30),fill=K)
d.text((50,722),'CNBC 일봉(12/24 미국 종가, 12/25 크리스마스 휴장) · 막대는 80달러부터',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
print('ok',round(chg,2),round(hi_chg,2))
