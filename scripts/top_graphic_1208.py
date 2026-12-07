"""12/8(화) 호 그림: top(SNDK 최근 30거래일 종가 막대 + 하루 등락 박스 + 증권사 전망치 변경 표 + 메모리주 등락 줄),
top2(TSLA 최근 30거래일 종가 계단선 + 하루 등락 박스 + 합병 협상 타임라인). 등락·종가는 drafts/data(CNBC 일봉), 흐름은 data/tickers_mini.json(근사)."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-08'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); A=json.load(open(f'drafts/{D}.json'))
MV={l.split(',')[0]:(float(l.split(',')[2]),float(l.split(',')[3])) for l in open('data/movers_raw.txt') if l.count(',')>5}
TD=json.load(open('data/tm_daily.json'))
def cc(t):
    if t in MV: return MV[t]
    return TD[t][4], TD[t][5]
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
# top: SNDK 막대
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'SNDK',font=F(BL,170),fill=K); d.text((60,222),"번스타인 '메모리 값 정점' 경고 · 메모리주 급락",font=F(BO,32),fill=K)
c,ch=cc('SNDK'); cs=closes('SNDK')[-30:]; cs[-1]=c
x0,x1,y0,y1=70,700,330,640; lo=min(cs)*0.9; hi=max(cs)*1.03; bw=(x1-x0)/len(cs)
d.text((x0,y0-40),'최근 30거래일 종가(달러, 근사)',font=F(BO,22),fill=G)
for i,v in enumerate(cs):
    x=x0+i*bw; y=y1-(v-lo)/(hi-lo)*(y1-y0)
    if i==len(cs)-1: d.rectangle((x+2,y,x+bw-2,y1),fill=K)
    else: d.rectangle((x+2,y,x+bw-2,y1),outline=K,width=2)
d.text((x1-190,y0-44),f'12/7 {c:.2f} ▼',font=F(BL,30),fill=K)
d.line((x0,y1+2,x1,y1+2),fill=K,width=3)
d.rectangle((790,30,1160,200),fill=K); d.text((810,42),'SNDK 하루',font=F(BO,28),fill=P); d.text((810,84),f"{ch:+.2f}%",font=F(BL,62),fill=P)
d.text((740,300),'1년 뒤 주가 전망치 변경',font=F(BO,26),fill=G)
for j,(who,a,b) in enumerate([('번스타인 · MU','1,300','760'),('골드만 · SNDK','250','180')]):
    yy=345+j*90; d.text((740,yy),who,font=F(BO,26),fill=K); d.text((740,yy+34),f'{a} → {b}달러',font=F(BL,36),fill=K); d.line((740,yy+82,1160,yy+82),fill=G,width=2)
yy=545; d.text((740,yy),'같은 날',font=F(BO,24),fill=G)
for j,t in enumerate(['MU','WDC','STX']):
    d.text((740+j*140,yy+34),t,font=F(BL,28),fill=K); d.text((740+j*140,yy+70),f'▼{abs(cc(t)[1]):.1f}%',font=F(BL,28),fill=K)
d.text((60,700),'12/7 미국 종가 기준(CNBC 일봉) · 막대는 근사값',font=F(BO,22),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
# top2: TSLA 계단선 + 타임라인
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'TSLA',font=F(BL,170),fill=K); d.text((60,222),'스페이스X 합병 협상 결렬 · 하루 10% 급락',font=F(BO,32),fill=K)
c,ch=cc('TSLA'); cs=closes('TSLA')[-30:]; cs[-1]=c
x0,x1,y0,y1=70,1140,335,490; lo=min(cs)*0.98; hi=max(cs)*1.01; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[]
for i,v in enumerate(cs):
    if i: pts.append((x0+i*sx, Yv(cs[i-1])))
    pts.append((x0+i*sx, Yv(v)))
d.line(pts,fill=K,width=5); d.text((x0,y0-36),'최근 30거래일 종가(달러, 근사)',font=F(BO,22),fill=G)
d.text((x1-200,Yv(c)+10),f'12/7 {c:.2f}',font=F(BL,28),fill=K)
d.rectangle((800,30,1160,200),outline=K,width=5); d.text((820,42),'TSLA 하루',font=F(BO,28),fill=K); d.text((820,84),f"{ch:+.2f}%",font=F(BL,62),fill=K)
ty=590; d.line((90,ty,1110,ty),fill=K,width=4)
for j,(when,what) in enumerate([('10월','특별위원회 구성'),('지난주','의장 "보장 못 해"'),('12/7','협상 종료 공시')]):
    x=90+j*510; r=14 if j<2 else 20
    d.ellipse((x-r,ty-r,x+r,ty+r),fill=K if j==2 else P,outline=K,width=4)
    d.text((x-10 if j<2 else x-150,ty-70),when,font=F(BL,30),fill=K); d.text((x-10 if j<2 else x-250,ty+24),what,font=F(BO,26),fill=K)
d.text((60,700),'12/7 미국 종가 기준(CNBC 일봉) · 테슬라 공시·보도 정리',font=F(BO,22),fill=G)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
