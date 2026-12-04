"""12/5(토) 호 그림: top(NVDA 최근 종가 꺾은선 + 하루 등락 박스 + AI주 하락 표), top2(메모리주 하루 등락 점 그래프 — 0선 위아래, SNDK 강조 + 1주 박스).
등락·종가는 data/tm_daily.json·data/summary.txt·data/movers_raw.txt(CNBC 일봉), 가격 흐름은 data/tickers_mini.json(근사)."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-05'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); A=json.load(open(f'drafts/{D}.json'))
CH={q['t']:q['ch'] for q in A['quotes']['list']}; CL={q['t']:q['c'] for q in A['quotes']['list']}
MV={l.split(',')[0]:float(l.split(',')[3]) for l in open('data/movers_raw.txt') if l.count(',')>5}
TD=json.load(open('data/tm_daily.json'))
ch=lambda t: CH.get(t, MV.get(t, TD.get(t,[0]*6)[5]))
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
SUM={l.split('|')[0]:l.split('|')[1].split(',') for l in open('data/summary.txt') if '|' in l}
# top: NVDA 꺾은선
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'NVDA',font=F(BL,170),fill=K); d.text((60,220),"'오픈AI 매출 목표 미달' 보도 · AI주 급락",font=F(BO,32),fill=K)
cs=closes('NVDA')[-30:]; cs[-1]=float(SUM['NVDA'][1])
x0,x1,y0,y1=70,760,320,640; lo=min(cs)*0.97; hi=max(cs)*1.02
pts=[(x0+i*(x1-x0)/(len(cs)-1), y1-(v-lo)/(hi-lo)*(y1-y0)) for i,v in enumerate(cs)]
d.text((x0,y0-38),'최근 30거래일 종가(달러, 근사)',font=F(BO,22),fill=G)
d.line(pts,fill=K,width=6); d.ellipse((pts[-1][0]-11,pts[-1][1]-11,pts[-1][0]+11,pts[-1][1]+11),fill=K)
d.text((pts[-1][0]-150,pts[-1][1]+16),f'12/4 {cs[-1]:.2f}',font=F(BL,30),fill=K)
d.line((x0,y1+4,x1,y1+4),fill=K,width=3)
d.rectangle((800,30,1160,200),fill=K); d.text((820,42),'NVDA 하루',font=F(BO,28),fill=P); d.text((820,84),f"{ch('NVDA'):+.2f}%",font=F(BL,62),fill=P)
y=300
d.text((810,y-10),'같은 날',font=F(BO,26),fill=G)
for t in ['ORCL','AMD','AVGO','ARM']:
    y+=62; d.text((810,y),t,font=F(BL,36),fill=K); d.text((990,y),f'▼{abs(ch(t)):.1f}%',font=F(BL,36),fill=K); d.line((810,y+52,1160,y+52),fill=G,width=2)
d.text((60,700),'12/4 미국 종가 기준(CNBC 일봉) · 꺾은선은 근사값',font=F(BO,22),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
# top2: 점 그래프
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'SNDK',font=F(BL,170),fill=K); d.text((60,220),'반도체 급락 속 홀로 상승 · 메모리주 하루 등락',font=F(BO,32),fill=K)
rows=[('SNDK',ch('SNDK')),('MU',ch('MU')),('WDC',ch('WDC')),('STX',ch('STX')),('SOX',float(SUM['^SOX'][3]))]
cx=620; sc=40; d.line((cx,300,cx,300+len(rows)*72),fill=K,width=3); d.text((cx-10,300+len(rows)*72+6),'0',font=F(BO,24),fill=G)
for i,(t,v) in enumerate(rows):
    yy=320+i*72; d.line((180,yy+20,1000,yy+20),fill=G,width=1)
    d.text((60,yy),t,font=F(BL,32),fill=K)
    x=cx+v*sc; d.line((cx,yy+20,x,yy+20),fill=K,width=8)
    r=18 if t=='SNDK' else 13
    d.ellipse((x-r,yy+20-r,x+r,yy+20+r),fill=K if t=='SNDK' else P,outline=K,width=4)
    lab=f'{"▲" if v>=0 else "▼"}{abs(v):.1f}%'
    d.text((x+28 if v>=0 else x-140,yy),lab,font=F(BL,30),fill=K)
d.rectangle((800,30,1160,200),outline=K,width=5)
d.text((820,42),'SNDK 이번 주',font=F(BO,28),fill=K); d.text((820,84),f"{float(SUM['SNDK'][-3]):+.1f}%",font=F(BL,60),fill=K)
d.text((60,700),f"12/4 종가 {CL.get('SNDK',float(SUM['SNDK'][1])):.2f}달러 · CNBC 일봉 기준",font=F(BO,22),fill=G)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
