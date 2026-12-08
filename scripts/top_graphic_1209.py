"""12/9(수) 호 그림: top(MSFT 최근 30거래일 종가 면적선 + 하루 등락 박스 + 소프트웨어·보안주 가로 막대),
top2(FOMC 결정 시각 큰 글자 + S&P 500 최근 30거래일 점선 + 10년 금리·VIX 숫자 박스). 등락·종가는 data(CNBC 일봉), 흐름은 tickers_mini(근사)·raw_series."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-09'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); TD=json.load(open('data/tm_daily.json'))
MV={l.split(',')[0]:(float(l.split(',')[2]),float(l.split(',')[3])) for l in open('data/movers_raw.txt') if l.count(',')>5}
SM={l.split('|')[0]:l.split('|')[1].split(',') for l in open('data/summary.txt') if '|' in l and not l.startswith('sym')}
def cc(t):
    if t in MV: return MV[t]
    return TD[t][4], TD[t][5]
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
# top
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'MSFT',font=F(BL,170),fill=K); d.text((60,222),'소프트웨어·보안주가 기술주 반등을 이끌다',font=F(BO,32),fill=K)
c,ch=cc('MSFT'); cs=closes('MSFT')[-30:]; cs[-1]=c
x0,x1,y0,y1=70,680,330,640; lo=min(cs)*0.97; hi=max(cs)*1.02; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(200,198,190)); d.line(pts,fill=K,width=5)
d.ellipse((pts[-1][0]-10,pts[-1][1]-10,pts[-1][0]+10,pts[-1][1]+10),fill=K)
d.text((x0,y0-40),'최근 30거래일 종가(달러, 근사)',font=F(BO,22),fill=G); d.text((x1-200,y0-40),f'12/8 {c:.2f}',font=F(BL,28),fill=K)
d.line((x0,y1+2,x1,y1+2),fill=K,width=3)
d.rectangle((790,30,1160,200),fill=K); d.text((810,42),'MSFT 하루',font=F(BO,28),fill=P); d.text((810,84),f"{ch:+.2f}%",font=F(BL,62),fill=P)
d.text((740,290),'같은 날 소프트웨어·보안주',font=F(BO,26),fill=G)
L=[('APP','앱러빈'),('FTNT','포티넷'),('IBM','IBM'),('CSCO','시스코'),('CRWD','크라우드')]
mx=max(cc(t)[1] for t,_ in L)
for j,(t,n) in enumerate(L):
    yy=335+j*62; v=cc(t)[1]; d.text((740,yy),n,font=F(BO,26),fill=K)
    w=int(170*v/mx); d.rectangle((880,yy+6,880+w,yy+36),fill=K); d.text((890+w,yy),f'▲{v:.1f}%',font=F(BL,26),fill=K)
d.text((60,700),'12/8 미국 종가 기준(CNBC 일봉) · 선은 근사값',font=F(BO,22),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
# top2
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'FOMC',font=F(BL,170),fill=K); d.text((60,222),'한국 시간 12/10(목) 새벽 4시 금리 결정',font=F(BO,32),fill=K)
rs={l.split('|')[0]:[float(x) for x in l.split('|')[1].split()] for l in open('data/raw_series.txt') if l.startswith('^GSPC|')}
cs=rs['^GSPC'][-30:]; sc=float(SM['^GSPC'][1])/cs[-1]; cs=[v*sc for v in cs]
x0,x1,y0,y1=70,700,340,620; lo=min(cs)*0.995; hi=max(cs)*1.005; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
for i,v in enumerate(cs):
    x=x0+i*sx; r=7 if i<len(cs)-1 else 13; d.ellipse((x-r,Yv(v)-r,x+r,Yv(v)+r),fill=K)
d.text((x0,y0-44),'S&P 500 최근 30거래일 종가',font=F(BO,22),fill=G); d.text((x1-210,Yv(cs[-1])+16),f'12/8 {cs[-1]:,.0f}',font=F(BL,28),fill=K)
d.line((x0,y1+14,x1,y1+14),fill=K,width=3)
tn=SM['^TNX']; vx=SM['^VIX']
for j,(a,b,cap) in enumerate([('미 10년 금리',f'{float(tn[1]):.2f}%','하루 변화 없음'),('공포 지수 VIX',f'{float(vx[1]):.2f}',f'하루 {float(vx[3]):+.1f}%'),('시장 예상','+0.25%p','인상(페드워치)')]):
    yy=40+j*215; d.rectangle((790,yy,1160,yy+190),outline=K,width=5)
    d.text((810,yy+12),a,font=F(BO,28),fill=K); d.text((810,yy+52),b,font=F(BL,64),fill=K); d.text((810,yy+142),cap,font=F(BO,24),fill=G)
d.text((60,700),'12/8 미국 종가 기준(CNBC 일봉) · 예상은 보도 기준',font=F(BO,22),fill=G)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
