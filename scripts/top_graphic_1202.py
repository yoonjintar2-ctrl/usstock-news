"""12/2(수) 호 그림: top(NVDA 최근 22거래일 종가 세로 막대 + 반도체 등락 표 + 숫자 박스), top2(MRVL 가격 계단: 6월 고점→11/30→12/1 종가→시간외 + 실적 숫자 박스).
가격 흐름은 data/tickers_mini.json(CNBC 일봉, 근사), 등락은 data/tm_daily.json · 마벨 숫자는 build_issue11.py 출처(Finexus·TipRanks·Startup Fortune)."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-02'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); TD=json.load(open('data/tm_daily.json'))
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
# top
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,15),'NVDA',font=F(BL,190),fill=K); d.text((60,240),'엔비디아 · 황 CEO 하원 비공개 증언 날 상승',font=F(BO,30),fill=K)
cs=closes('NVDA')[-22:]; cs[-1]=TD['NVDA'][4]; x0,y0,y1=60,330,600; lo,hi=min(cs)*0.97,max(cs)*1.01
sy=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0); bw=21
d.text((x0,y0-40),'최근 22거래일 종가(달러, 근사)',font=F(BO,22),fill=G)
for i,v in enumerate(cs):
    x=x0+i*(bw+3); d.rectangle((x,sy(v),x+bw,y1),fill=K if i==len(cs)-1 else G)
d.text((x0+len(cs)*(bw+3)-120,y0-42),f'{cs[-1]:.2f}',font=F(BL,32),fill=K)
d.line((x0,y1,x0+len(cs)*(bw+3),y1),fill=K,width=3)
rows=[('SOX',TD.get('SOXX',[0]*6)[5] if 'SOXX' in TD else 4.71),('AMD',TD['AMD'][5]),('MU',TD['MU'][5]),('AVGO',TD['AVGO'][5]),('NVDA',TD['NVDA'][5])]
rows[0]=('SOX 지수',4.71)
d.text((650,330),'12/1 반도체 등락(%)',font=F(BO,22),fill=G)
for i,(n,v) in enumerate(rows):
    yy=370+i*58; d.text((650,yy),n,font=F(BL,30),fill=K); d.text((960,yy),f'{v:+.2f}',font=F(BL,30),fill=K)
    d.line((650,yy+50,1150,yy+50),fill=G,width=1)
d.text((60,650),'12/3(목) 공개 청문회 예정 · 세레브라스와 협력 발표',font=F(BO,26),fill=K)
d.rectangle((880,40,1160,250),fill=K); d.text((900,55),'NVDA 하루',font=F(BO,28),fill=P); d.text((900,110),f"{TD['NVDA'][5]:+.2f}%",font=F(BL,58),fill=P)
im.save(f'img/{D}-top.jpg',quality=88)
# top2
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,15),'MRVL',font=F(BL,190),fill=K); d.text((60,240),'마벨 · 매출 사상 최대, 시간외 숨 고르기',font=F(BO,30),fill=K)
st=[('6/4 최고',316.43),('11/30',144.93),('12/1 종가',153.67),('시간외',147.96)]
x0,y1=70,600
d.text((260,300),'가격 계단(달러)',font=F(BO,22),fill=G)
for i,(n,v) in enumerate(st):
    x=x0+i*140; h=int(v/330*270); d.rectangle((x,y1-h,x+100,y1),outline=K,width=4,fill=K if i==2 else P)
    d.text((x,y1-h-40),f'{v:.0f}',font=F(BL,30),fill=K); d.text((x,y1+8),n,font=F(BO,22),fill=K)
d.text((60,660),'고점의 절반 아래 · 콜 내용은 업데이트 예정',font=F(BO,26),fill=K)
d.rectangle((700,40,1160,200),outline=K,width=5); d.text((720,52),'3분기 매출(사상 최대)',font=F(BO,26),fill=K); d.text((720,95),'31.55억$ +52%',font=F(BL,54),fill=K)
d.rectangle((700,230,1160,390),outline=K,width=3); d.text((720,242),'4분기 매출 전망',font=F(BO,26),fill=K); d.text((720,285),'39억$ ±5%',font=F(BL,54),fill=K)
d.rectangle((700,420,1160,580),fill=K); d.text((720,432),'데이터센터 매출',font=F(BO,26),fill=P); d.text((720,475),'+75%',font=F(BL,60),fill=P)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
