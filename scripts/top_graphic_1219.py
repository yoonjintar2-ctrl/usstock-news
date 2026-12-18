"""12/19(토) 영상 그림: top=마이크론 실적 다음 날 -6.2%, top2=샌디스크 vs 나스닥."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-19'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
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
HI={l.split(',')[0]:float(l.split(',')[6]) for l in open('data/movers_raw.txt') if l.count(',')>5}
CH=lambda t: cc(t)[1]
panel('MU','마이크론','12/18 미국 종가 · 하루 등락','장중 -11%','종가 -6.2%',
      [('마이크론',CH('MU')),('샌디스크',CH('SNDK')),('웨스턴디지털',CH('WDC')),('씨게이트',CH('STX'))],
      '12/18 하루 등락 — 실적 다음 날 메모리 네 종목 모두 하락',f'img/{D}-top.jpg','12/18 미국 종가(CNBC 일봉) · 장중 -11%는 장중 저가 764.38달러를 전날 종가 859.81달러와 비교한 직접 계산')
panel('SNDK','샌디스크','12/18 미국 종가 · 하루 등락','나스닥은','+1.9%',
      [('샌디스크',CH('SNDK')),('나스닥',CH('^IXIC')),('S&P 500',CH('^GSPC')),('테슬라',CH('TSLA'))],
      '12/18 하루 등락 — 시장은 올랐는데 메모리만 빠졌다',f'img/{D}-top2.jpg','12/18 미국 종가(CNBC 일봉)')
print('ok')
