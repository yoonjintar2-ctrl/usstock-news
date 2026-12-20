"""12/21(월) 영상 그림: top=샌디스크 한 주 +7.9%·메모리 네 종목 주간, top2=옴디아 내년 디램 가격 전망 32%→41%."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-21'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
T=json.load(open('data/tickers_mini.json')); TD=json.load(open('data/tm_daily.json'))
MV={l.split(',')[0]:(float(l.split(',')[2]),float(l.split(',')[3])) for l in open('data/movers_raw.txt') if l.count(',')>5}
SM={l.split('|')[0]:l.split('|')[1].split(',') for l in open('data/summary.txt') if '|' in l and not l.startswith('sym')}
def cc(t):
    if t in SM: return float(SM[t][1]), float(SM[t][3])
    if t in MV: return MV[t]
    return TD[t][4], TD[t][5]
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]

W1={l.split(',')[0]:float(l.split(',')[4]) for l in open('data/movers_raw.txt') if l.count(',')>5}
def panel(t,name,big2,sub1,sub2,bars,bartitle,fn,note):
    im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
    c,ch=cc(t); cs=([r[4] for r in json.load(open('data/sndk_daily.json'))] if t=='SNDK' else closes(t))[-60:]; cs[-1]=c
    x0,x1,y0,y1=50,760,90,470; lo=min(cs)*0.9; hi=max(cs)*1.05; sx=(x1-x0)/(len(cs)-1)
    Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
    pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
    d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4); d.line((x0,y1,x1,y1),fill=K,width=3)
    ex,ey=pts[-1]; d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
    d.text((x0,30),f'{name}, 최근 {len(cs)}거래일 종가 흐름',font=F(BO,28),fill=K)
    d.text((x1-10,y1-20) if t=='MU' else (x1,Yv(max(cs[-9:]))-14),f'{c:,.2f}달러',font=F(BL,30),fill=K,anchor='rs')
    d.rectangle((800,30,1170,470),fill=K)
    d.text((820,40),t,font=F(BL,96 if len(t)<=4 else 80),fill=P); d.text((822,170),('▲' if ch>=0 else '▼')+f'{abs(ch):.2f}%',font=F(BL,64),fill=P)
    d.line((825,270,1145,270),fill=P,width=3)
    d.text((822,290),sub1,font=F(BL,44),fill=P); d.text((822,350),sub2,font=F(BL,44),fill=P); d.text((824,412),big2,font=F(BO,22),fill=P)
    d.text((50,500),bartitle,font=F(BO,28),fill=K)
    mx=max(abs(v) for _,v in bars)
    for j,(n,v) in enumerate(bars):
        col=j%2; row=j//2; x=50+col*570; y=555+row*80; w=int(240*abs(v)/mx)
        d.text((x,y+4),n,font=F(BO,26),fill=K); d.rectangle((x+175,y+4,x+175+w,y+48),fill=K if j==0 else M)
        d.text((x+185+w,y+4),('▲' if v>=0 else '▼')+f'{abs(v):.1f}%',font=F(BL,30),fill=K)
    d.text((50,718),note,font=F(BO,18),fill=G)
    im.save(fn,quality=88)
W=lambda t: (float(SM[t][25]) if t in SM else TD[t][8])
panel('SNDK','샌디스크','12/18 미국 종가 · ▼는 금요일 하루','한 주로 보면',f'+{W("SNDK"):.1f}%',
      [('샌디스크',W('SNDK')),('마이크론',W('MU')),('웨스턴디지털',W('WDC')),('씨게이트',W('STX'))],
      '12/11→12/18 한 주 등락 — 금요일엔 빠졌지만 한 주로는 모두 올랐다',f'img/{D}-top.jpg','12/18 미국 종가(CNBC 일봉) · 주간 등락은 12/11 종가 대비')
# top2: 핵심 숫자 판
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,30),'내년(2027년) 디램 가격 상승률 전망 — 옴디아(12/20 보도)',font=F(BO,30),fill=K)
d.rectangle((50,90,560,430),fill=(190,188,182)); d.text((305,120),'이전 전망',font=F(BO,34),fill=K,anchor='mt'); d.text((305,200),'+32%',font=F(BL,140),fill=K,anchor='mt')
d.text((600,260),'→',font=F(BL,90),fill=K,anchor='mm')
d.rectangle((640,90,1150,430),fill=K); d.text((895,120),'새 전망',font=F(BO,34),fill=P,anchor='mt'); d.text((895,200),'+41%',font=F(BL,140),fill=P,anchor='mt')
d.text((50,460),'내년 디램 시장: 사상 첫 1조 달러(약 1,344조 원) 돌파 전망',font=F(BL,36),fill=K)
d.line((50,525,1150,525),fill=K,width=3)
for j,(t,n) in enumerate([('SNDK','샌디스크'),('MU','마이크론')]):
    c,ch=cc(t); x=50+j*570
    d.text((x,545),t,font=F(BL,64),fill=K); d.text((x+(200 if len(t)>2 else 110),560),f'{c:,.2f}달러',font=F(BL,40),fill=K)
    d.text((x+(200 if len(t)>2 else 110),615),f'{n} · 12/18 ▼{abs(ch):.2f}%',font=F(BO,26),fill=M)
d.text((50,718),'전망: 옴디아(서울경제·연합뉴스 등 12/20 보도) · 주가: 12/18 미국 종가(CNBC 일봉) · 원화 1달러≈1,344원 · 전망은 확정이 아님',font=F(BO,18),fill=G)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
