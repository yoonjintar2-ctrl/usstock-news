"""12/10(목) 호 그림: top(MU 큰 티커 + 최근 20거래일 종가 계단선 + 하루 등락 큰 숫자 + 메모리 4종목 세로 막대),
top2(FOMC 4.00~4.25% 큰 숫자 + 미 10년 금리 최근 30거래일 막대 + 점도표 요약 박스). 등락·종가는 data(CNBC 일봉), 흐름은 tickers_mini(근사)·raw_series."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-10'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); TD=json.load(open('data/tm_daily.json'))
MV={l.split(',')[0]:(float(l.split(',')[2]),float(l.split(',')[3])) for l in open('data/movers_raw.txt') if l.count(',')>5}
SM={l.split('|')[0]:l.split('|')[1].split(',') for l in open('data/summary.txt') if '|' in l and not l.startswith('sym')}
def cc(t):
    if t in MV: return MV[t]
    return TD[t][4], TD[t][5]
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
# top — 왼쪽 큰 숫자 박스, 오른쪽 계단선, 아래 메모리 세로 막대
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
c,ch=cc('MU')
d.rectangle((40,30,470,330),fill=K)
d.text((70,40),'MU',font=F(BL,150),fill=P); d.text((72,220),f'▲{ch:.2f}%',font=F(BL,72),fill=P)
d.text((520,40),'마이크론, 자사주 매입 족쇄 풀린 날',font=F(BO,34),fill=K)
cs=closes('MU')[-20:]; cs[-1]=c
x0,x1,y0,y1=520,1160,120,320; lo=min(cs)*0.98; hi=max(cs)*1.02; sx=(x1-x0)/len(cs)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[]
for i,v in enumerate(cs): pts+= [(x0+i*sx,Yv(v)),(x0+(i+1)*sx,Yv(v))]
d.line(pts,fill=K,width=4); d.line((x0,y1+4,x1,y1+4),fill=G,width=2)
d.text((x0,y1+12),'최근 20거래일 종가(근사, 계단선)',font=F(BO,20),fill=G); d.text((x1-230,y1+12),f'12/9 {c:.2f}달러',font=F(BL,24),fill=K)
d.text((60,385),'같은 날 메모리 종목 하루 등락',font=F(BO,28),fill=K)
L=[('MU','마이크론'),('WDC','웨스턴디지털'),('STX','씨게이트'),('SNDK','샌디스크')]
mx=max(cc(t)[1] for t,_ in L); base=680
for j,(t,n) in enumerate(L):
    x=120+j*260; v=cc(t)[1]; h=int(220*v/mx)
    d.rectangle((x,base-h,x+120,base),fill=K if j==0 else (90,90,90))
    d.text((x,base-h-44),f'▲{v:.1f}%',font=F(BL,32),fill=K); d.text((x,base+6),n,font=F(BO,22),fill=K)
d.text((880,720),'12/9 미국 종가(CNBC 일봉)',font=F(BO,18),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
# top2 — 위 큰 금리 범위, 아래 나스닥 막대, 오른쪽 점도표 박스
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,20),'FOMC',font=F(BL,110),fill=K); d.text((420,30),'4.00~4.25%',font=F(BL,110),fill=K)
d.text((56,160),'0.25%p 인상 · 12명 만장일치 · 이번 국면 두 번째',font=F(BO,32),fill=K)
d.line((50,215,1150,215),fill=K,width=4)
rs={l.split('|')[0]:[float(x) for x in l.split('|')[1].split()] for l in open('data/raw_series.txt') if l.startswith('^IXIC|')}
cs=rs['^IXIC'][-30:]; tn=float(SM['^IXIC'][1]); sc=tn/cs[-1]; cs=[v*sc for v in cs]
x0,x1,y0,y1=60,720,300,650; lo=min(cs)*0.985; hi=max(cs)*1.005; bw=(x1-x0)/len(cs)
for i,v in enumerate(cs):
    yy=y1-(v-lo)/(hi-lo)*(y1-y0); d.rectangle((x0+i*bw+2,yy,x0+(i+1)*bw-3,y1),fill=K if i==len(cs)-1 else (150,150,150))
d.text((x0,y0-50),'나스닥 종합, 최근 30거래일 종가',font=F(BO,24),fill=G); d.text((x1-170,y0-50),f'12/9 {tn:,.0f}',font=F(BL,28),fill=K)
for j,(a,b,cap) in enumerate([('2027년 점도표','+0.5%p','최소 두 번 인상'),('세 번 인상 그린 위원','8 / 18','명'),('1월 추가 인상','약 2/3','선물 시장 확률')]):
    yy=250+j*160; d.rectangle((780,yy,1160,yy+145),outline=K,width=4)
    d.text((800,yy+8),a,font=F(BO,26),fill=K); d.text((800,yy+44),b,font=F(BL,58),fill=K); d.text((1000,yy+108),cap,font=F(BO,20),fill=G)
d.text((60,700),'12/9 미국 종가 기준 · 점도표·확률은 로이터 등 보도 기준',font=F(BO,20),fill=G)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
