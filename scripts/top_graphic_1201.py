"""12/1(화) 호 그림: top(PANW 최근 22거래일 종가 선 + 보안주 등락 막대 + 숫자 박스), top2(GOOGL 일봉 막대 + 52주 범위 띠 + 숫자 박스).
가격 흐름은 data/tickers_mini.json(CNBC 일봉 OHLC, 근사) · 마지막 두 종가와 등락은 build_issue10.py 출처(CNBC 일봉·Company Chronicle·Motley Fool)와 같다."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-01'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json'))
def ohlc(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i:i+4] for i in range(0,len(v),4)]
# top
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,15),'PANW',font=F(BL,190),fill=K); d.text((60,240),'팔로알토 · 보안주 하루 급등 · 암호 해독 소문(미확인)',font=F(BO,28),fill=K)
cs=[c[3] for c in ohlc('PANW')]; x0,x1,y0,y1=70,560,330,560; lo,hi=min(cs)-5,max(cs)+5
sx=lambda i: x0+i*(x1-x0)/(len(cs)-1); sy=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
d.text((x0,y0-40),'최근 22거래일 종가(달러, 근사)',font=F(BO,22),fill=G)
d.line([(sx(i),sy(v)) for i,v in enumerate(cs)],fill=K,width=5)
d.ellipse((sx(len(cs)-1)-9,sy(cs[-1])-9,sx(len(cs)-1)+9,sy(cs[-1])+9),fill=K); d.text((sx(len(cs)-1)-110,sy(cs[-1])-50),'403.96',font=F(BL,30),fill=K)
d.text((x0,y1+10),f'{min(cs):.0f}~{max(cs):.0f}달러 범위',font=F(BO,22),fill=G)
bars=[('NET',11.8),('PANW',10.1),('ZS',8.8),('CRWD',8.3),('OKTA',4.2)]
d.text((600,330),'11/30 보안주 등락(%)',font=F(BO,22),fill=G)
for i,(n,v) in enumerate(bars):
    yy=370+i*62; w=int(v/12*150); d.text((600,yy),n,font=F(BL,30),fill=K); d.rectangle((700,yy+8,700+w,yy+40),fill=K if n=='PANW' else G); d.text((710+w,yy+2),f'+{v}',font=F(BL,30),fill=K)
d.text((60,640),'RSA 해독 소문은 어느 연구소도 확인하지 않음',font=F(BO,26),fill=K)
d.rectangle((900,40,1160,250),outline=K,width=5); d.text((920,55),'PANW 하루',font=F(BO,28),fill=K); d.text((912,110),'+10.1%',font=F(BL,58),fill=K)
d.rectangle((900,560,1160,710),fill=K); d.text((920,575),'나스닥 11/30',font=F(BO,26),fill=P); d.text((920,615),'+1.45%',font=F(BL,58),fill=P)
im.save(f'img/{D}-top.jpg',quality=88)
# top2
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,15),'GOOGL',font=F(BL,180),fill=K); d.text((60,230),'알파벳 하루 +7.35% · AI 대형주로 돈이 돌아옴',font=F(BO,30),fill=K)
cs=ohlc('GOOGL')[-10:]; x0,y0,y1=70,330,600; lo,hi=255,310
sy=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
d.text((x0,y0-40),'최근 10거래일 일봉(달러, 근사)',font=F(BO,22),fill=G)
for i,(o,h,l,c) in enumerate(cs):
    x=x0+20+i*52; d.line((x,sy(h),x,sy(l)),fill=K,width=3)
    t,b=sorted([sy(o),sy(c)]); d.rectangle((x-16,t,x+16,max(b,t+3)),fill=K if c>=o else P,outline=K,width=3)
d.line((x0,sy(262.73),x0+540,sy(262.73)),fill=G,width=2); d.text((x0+400,sy(262.73)+4),'52주 저점 262.73',font=F(BO,20),fill=G)
d.text((60,650),'11/25 52주 저점 → 11/30 295.16달러',font=F(BO,26),fill=K)
d.rectangle((860,40,1160,250),outline=K,width=5); d.text((880,55),'GOOGL 종가',font=F(BO,28),fill=K); d.text((875,105),'$295.16',font=F(BL,62),fill=K)
d.rectangle((860,300,1160,480),outline=K,width=3); d.text((880,315),'거래량',font=F(BO,26),fill=K); d.text((880,355),'평소 2배+',font=F(BL,52),fill=K)
d.rectangle((860,530,1160,710),fill=K); d.text((880,545),'앤트로픽 종가',font=F(BO,26),fill=P); d.text((880,590),'+15.9%',font=F(BL,62),fill=P)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
