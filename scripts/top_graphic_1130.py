"""11/30(월) 주말 요약 호 그림: top(BTC 주간 가격 범위 띠 + 숫자 박스), top2(OPEC+ 산유량 2월 vs 10월 막대 + 유가 박스). 숫자는 build_issue9.py 출처와 같다."""
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-11-30'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
# top: 비트코인 (Investing.com 11/28: 주간 저점 55,326.3 · 고점 64,516.2 · 토 12:35 EST 59,507.7 / crypto.news 11/29: 일요일 58,500 부근)
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,20),'BTC',font=F(BL,210),fill=K); d.text((60,265),'비트코인 · 주말 6만 달러 아래 · ETF 유출 최대',font=F(BO,30),fill=K)
lo,hi,now,sun=55326.3,64516.2,59507.7,58500
x0,x1,y=80,760,500; sx=lambda v: x0+(v-54000)/(66000-54000)*(x1-x0)
d.text((x0,330),'지난 한 주 가격 범위(달러)',font=F(BO,26),fill=G)
d.rectangle((sx(lo),y-26,sx(hi),y+26),fill=G)
for v,lab,yy in [(lo,'저점 55,326\n(11/21)',y+45),(hi,'고점 64,516\n(11/23)',y+45)]:
    d.line((sx(v),y-40,sx(v),y+40),fill=K,width=4); d.multiline_text((sx(v)-70,yy),lab,font=F(BO,24),fill=K,align='center')
d.polygon([(sx(now)-16,y-62),(sx(now)+16,y-62),(sx(now),y-30)],fill=K); d.text((sx(now)-70,y-110),'토 59,508',font=F(BL,30),fill=K)
d.text((x0,640),'일요일엔 58,500달러 부근까지 밀림(crypto.news)',font=F(BO,26),fill=K)
d.rectangle((820,40,1150,280),outline=K,width=5); d.text((845,60),'11월 등락',font=F(BO,30),fill=K); d.text((840,115),'약 -22%',font=F(BL,72),fill=K)
d.rectangle((820,320,1150,500),outline=K,width=3); d.text((845,335),'토요일 가격',font=F(BO,28),fill=K); d.text((845,380),'$59,508',font=F(BL,62),fill=K)
d.rectangle((820,540,1150,700),fill=K); d.text((845,555),'11월 현물 ETF 유출',font=F(BO,26),fill=P); d.text((845,600),'$5.78B',font=F(BL,66),fill=P)
im.save(f'img/{D}-top.jpg',quality=88)
# top2: OPEC+ (The National 11/29: 10월 산유량 4,123만 배럴/일, 2월 4,272만 / 유가 이달 약 20% 하락(Bloomberg) / WTI 83.08 · 브렌트 95.44 (11/27))
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,20),'OPEC+',font=F(BL,180),fill=K); d.text((60,240),'내년 1분기 생산 목표 그대로 · 11/29(일) 회의',font=F(BO,32),fill=K)
d.text((60,320),'OPEC+ 하루 산유량(만 배럴)',font=F(BO,26),fill=G)
for i,(n,v) in enumerate([('2월(전쟁 전)',4272),('10월',4123)]):
    yy=380+i*130; w=int(v/4400*520)
    d.text((60,yy+10),n,font=F(BL,34),fill=K); d.rectangle((60,yy+60,60+w,yy+110),fill=G if i==0 else K); d.text((75+w,yy+58),f'{v:,}',font=F(BL,44),fill=K)
d.text((60,660),'중동 수송 회복 중 · 회원 대부분 이미 최대치 가까이 생산',font=F(BO,24),fill=K)
d.rectangle((820,40,1150,280),outline=K,width=5); d.text((845,60),'11월 유가',font=F(BO,30),fill=K); d.text((840,115),'약 -20%',font=F(BL,76),fill=K)
d.rectangle((820,320,1150,500),outline=K,width=3); d.text((845,335),'WTI 11/27',font=F(BO,28),fill=K); d.text((845,380),'$83.08',font=F(BL,66),fill=K)
d.rectangle((820,540,1150,700),fill=K); d.text((845,560),'브렌트 11/27',font=F(BO,28),fill=P); d.text((845,605),'$95.44',font=F(BL,66),fill=P)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
