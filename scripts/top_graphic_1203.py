"""12/3(목) 호 그림: top(NVDA 최근 60거래일 종가 선 + 10월 고점·오늘 표시 + 숫자 박스), top2(CRM 4분기 매출 전망 vs 시장 예상 가로 막대 + 종가→시간외 표시).
가격 흐름은 data/tickers_mini.json(CNBC 일봉, 근사), 등락은 data/tm_daily.json · 세일즈포스 숫자는 build_issue12.py 출처(MyAllies·Rallies)."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-03'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); TD=json.load(open('data/tm_daily.json'))
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
# top: 선 그래프
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'NVDA',font=F(BL,180),fill=K); d.text((60,225),'엔비디아 · 법무부 소환장 받은 날',font=F(BO,32),fill=K)
cs=closes('NVDA')[-60:]; cs[-1]=TD['NVDA'][4]
x0,x1,y0,y1=70,1130,330,620; lo,hi=min(cs)*0.97,max(cs)*1.02
sx=lambda i: x0+i*(x1-x0)/(len(cs)-1); sy=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
d.text((x0,y0-45),f'최근 {len(cs)}개 종가(달러, 근사)',font=F(BO,22),fill=G)
d.line([(sx(i),sy(v)) for i,v in enumerate(cs)],fill=K,width=5)
im_=cs.index(max(cs)); d.ellipse((sx(im_)-9,sy(cs[im_])-9,sx(im_)+9,sy(cs[im_])+9),fill=K)
d.text((sx(im_)+24,sy(cs[im_])-12),f'구간 최고 {max(cs):.0f}',font=F(BO,24),fill=K)
d.ellipse((sx(len(cs)-1)-11,sy(cs[-1])-11,sx(len(cs)-1)+11,sy(cs[-1])+11),outline=K,width=4,fill=P)
d.text((sx(len(cs)-1)-170,sy(cs[-1])+16),f'12/2 {cs[-1]:.2f}',font=F(BL,30),fill=K)
d.line((x0,y1+4,x1,y1+4),fill=K,width=3)
d.text((60,665),'목요일 밤 황 CEO 상원 공개 청문회',font=F(BO,28),fill=K)
d.rectangle((830,30,1160,215),fill=K); d.text((850,42),'NVDA 하루',font=F(BO,28),fill=P); d.text((850,90),f"{TD['NVDA'][5]:+.2f}%",font=F(BL,64),fill=P)
im.save(f'img/{D}-top.jpg',quality=88)
# top2: 가로 막대 비교
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'CRM',font=F(BL,180),fill=K); d.text((60,225),'세일즈포스 · 4분기 전망이 예상 아래',font=F(BO,32),fill=K)
d.text((60,300),'4분기 매출(억 달러)',font=F(BO,24),fill=G)
bars=[('회사 전망 하단',121.4,False),('회사 전망 상단',122.9,False),('시장 예상',123.4,True)]
for i,(n,v,hl) in enumerate(bars):
    y=350+i*95; w=int((v-115)/(125-115)*560)
    d.text((60,y+12),n,font=F(BO,28),fill=K)
    d.rectangle((300,y,300+w,y+64),fill=K if hl else P,outline=K,width=4)
    d.text((300+w+14,y+10),f'{v:.1f}',font=F(BL,36),fill=K)
d.text((300,640),'막대는 115억 달러부터 그림',font=F(BO,20),fill=G)
d.text((60,680),'콜 내용은 업데이트 예정',font=F(BO,26),fill=K)
d.rectangle((760,30,1160,250),outline=K,width=5)
d.text((780,42),'12/2 종가',font=F(BO,26),fill=K); d.text((780,80),f"{TD['CRM'][4]:.2f}$",font=F(BL,46),fill=K)
d.text((780,150),'시간외',font=F(BO,26),fill=K); d.text((780,185),'약 -10%',font=F(BL,46),fill=K)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
