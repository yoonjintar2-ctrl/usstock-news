"""12/11(금) 호 그림: top(위 띠에 'DOW -1,587' 큰 숫자 + 왼쪽 지수 5개 가로 막대(하락폭) + 오른쪽 S&P 500 40거래일 꺾은선·점),
top2(왼쪽 SNDK 60거래일 면적 차트 + 오른쪽 세로 큰 티커·등락 + 아래 메모리 4종목 가로 막대). 등락·종가는 data(CNBC 일봉), 흐름은 raw_series·tickers_mini(근사)."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-11'; P=(236,234,228); K=(20,20,20); G=(130,130,130); M=(95,95,95)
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
# ── top ──
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
dj,djc=cc('^DJI'); djp=float(SM['^DJI'][2])-dj
d.rectangle((0,0,1200,190),fill=K)
d.text((40,8),'DOW',font=F(BL,140),fill=P); d.text((420,8),f'−{djp:,.0f}',font=F(BL,140),fill=P)
d.text((920,40),f'▼{abs(djc):.2f}%',font=F(BL,60),fill=P); d.text((925,118),'12/10 하루',font=F(BO,28),fill=P)
d.text((40,215),'지수별 하루 하락폭',font=F(BO,30),fill=K)
L=[('^DJI','다우'),('^IXIC','나스닥'),('^RUT','러셀 2000'),('^GSPC','S&P 500'),('^SOX','반도체')]
mx=max(abs(cc(s)[1]) for s,_ in L)
for j,(s,n) in enumerate(L):
    y=275+j*88; v=abs(cc(s)[1]); w=int(330*v/mx)
    d.text((40,y+8),n,font=F(BO,28),fill=K); d.rectangle((200,y+4,200+w,y+52),fill=K if s=='^SOX' else M)
    d.text((210+w,y+6),f'▼{v:.2f}%',font=F(BL,34),fill=K)
rs={l.split('|')[0]:[float(x) for x in l.split('|')[1].split()] for l in open('data/raw_series.txt') if l.startswith('^GSPC|')}
cs=rs['^GSPC'][-40:]; sp=cc('^GSPC')[0]; cs=[v*sp/cs[-1] for v in cs]
x0,x1,y0,y1=700,1160,290,640; lo=min(cs)*0.995; hi=max(cs)*1.005; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.rectangle((x0-10,y0-10,x1+10,y1+10),outline=K,width=3)
d.line(pts,fill=K,width=4); ex,ey=pts[-1]; d.ellipse((ex-10,ey-10,ex+10,ey+10),fill=K)
d.text((x0,y0-50),'S&P 500, 최근 40거래일',font=F(BO,26),fill=K); d.text((x1-150,ey-60),f'{sp:,.0f}',font=F(BL,36),fill=K)
d.text((40,708),'12/10 미국 종가(CNBC 일봉) · S&P 꺾은선은 종가 흐름 근사',font=F(BO,20),fill=G)
im.save(f'img/{D}-top.jpg',quality=88)
# ── top2 ──
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
sc,sch=cc('SNDK')
cs=closes('SNDK')[-60:]; cs[-1]=sc
x0,x1,y0,y1=50,760,90,470; lo=min(cs)*0.9; hi=max(cs)*1.05; sx=(x1-x0)/(len(cs)-1)
Yv=lambda v: y1-(v-lo)/(hi-lo)*(y1-y0)
pts=[(x0+i*sx,Yv(v)) for i,v in enumerate(cs)]
d.polygon(pts+[(x1,y1),(x0,y1)],fill=(190,188,182)); d.line(pts,fill=K,width=4)
d.line((x0,y1,x1,y1),fill=K,width=3)
d.text((x0,30),'샌디스크, 최근 종가 흐름(근사)',font=F(BO,28),fill=K)
mxv=max(cs); mi=cs.index(mxv); d.text((x0+mi*sx-40,Yv(mxv)-40),f'{mxv:.0f}',font=F(BL,28),fill=K)
d.text((x1-150,Yv(sc)+8),f'{sc:.2f}',font=F(BL,30),fill=K)
d.rectangle((800,30,1170,470),fill=K)
d.text((820,40),'SNDK',font=F(BL,96),fill=P); d.text((822,170),f'▼{abs(sch):.2f}%',font=F(BL,64),fill=P)
d.line((825,270,1145,270),fill=P,width=3)
d.text((822,290),'중국 YMTC',font=F(BL,44),fill=P); d.text((822,350),'새 공장 4곳',font=F(BL,44),fill=P); d.text((824,412),'지지통신 보도(미확인)',font=F(BO,22),fill=P)
d.text((50,500),'메모리 4종목 하루 등락',font=F(BO,28),fill=K)
L=[('SNDK','샌디스크'),('STX','씨게이트'),('WDC','웨스턴디지털'),('MU','마이크론')]
mx=max(abs(cc(t)[1]) for t,_ in L)
for j,(t,n) in enumerate(L):
    col=j%2; row=j//2; x=50+col*570; y=555+row*80; v=abs(cc(t)[1]); w=int(260*v/mx)
    d.text((x,y+4),n,font=F(BO,26),fill=K); d.rectangle((x+175,y+4,x+175+w,y+48),fill=K if t=='SNDK' else M)
    d.text((x+185+w,y+4),f'▼{v:.1f}%',font=F(BL,30),fill=K)
d.text((50,718),'12/10 미국 종가(CNBC 일봉)',font=F(BO,18),fill=G)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
