"""12/4(금) 호 그림: top(암호 경고 날 보안·양자주 vs 코인주 하루 등락 좌우 막대 + 비트코인 박스), top2(SNDK 최근 종가 세로 막대 + 6월 고점 대비 박스).
등락·종가는 data/tm_daily.json·data/summary.txt·quotes(CNBC 일봉), 가격 흐름은 data/tickers_mini.json(근사), 비트코인 값은 Euronews 보도 시점 값."""
import json, base64
from PIL import Image, ImageDraw, ImageFont
BL='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; BO='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=lambda p,s: ImageFont.truetype(p,s)
D='2026-12-04'; P=(236,234,228); K=(20,20,20); G=(130,130,130)
T=json.load(open('data/tickers_mini.json')); A=json.load(open(f'drafts/{D}.json'))
CH={q['t']:q['ch'] for q in A['quotes']['list']}; CL={q['t']:q['c'] for q in A['quotes']['list']}
TD=json.load(open('data/tm_daily.json'))
ch=lambda t: CH.get(t, TD.get(t,[0]*6)[5])
def closes(s):
    lo,hi,b=T[s][:3]; v=[lo+(x/255)*(hi-lo) for x in base64.b64decode(b)]
    return [v[i+3] for i in range(0,len(v),4)]
# top: 좌우 막대
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'BTC',font=F(BL,180),fill=K); d.text((60,225),'암호 경고 하루 · 보안주 ▲ / 코인주 ▼',font=F(BO,32),fill=K)
rows=[('PANW',ch('PANW')),('CRWD',ch('CRWD')),('FTNT',ch('FTNT')),('IONQ',ch('IONQ')),('COIN',ch('COIN')),('IBIT',ch('IBIT')),('MSTR',ch('MSTR'))]
cx=600; sc=20
for i,(t,v) in enumerate(rows):
    y=300+i*58
    w=int(abs(v)*sc)
    if v>=0:
        d.rectangle((cx,y,cx+w,y+42),fill=K); d.text((cx+w+12,y+2),f'▲{v:.1f}%',font=F(BL,30),fill=K); d.text((cx-150,y+2),t,font=F(BL,32),fill=K)
    else:
        d.rectangle((cx-w,y,cx,y+42),fill=P,outline=K,width=4); d.text((cx-w-150,y+2),f'▼{abs(v):.1f}%',font=F(BL,30),fill=K); d.text((cx+16,y+2),t,font=F(BL,32),fill=K)
d.line((cx,290,cx,300+len(rows)*58),fill=K,width=3)
d.text((60,712),'12/3 미국 종가 기준 하루 등락(CNBC 일봉)',font=F(BO,22),fill=G)
d.rectangle((790,30,1160,215),fill=K); d.text((810,42),'비트코인 하루',font=F(BO,28),fill=P); d.text((810,86),'약 -12%',font=F(BL,58),fill=P); d.text((810,166),'2년여 만의 최저',font=F(BO,26),fill=P)
im.save(f'img/{D}-top.jpg',quality=88)
# top2: 세로 막대
im=Image.new('RGB',(1200,750),P); d=ImageDraw.Draw(im)
d.text((50,10),'SNDK',font=F(BL,170),fill=K); d.text((60,220),'샌디스크 · 골드만 메모리 전망에 반등',font=F(BO,32),fill=K)
cs=closes('SNDK')[-14:]; cs[-1]=CL['SNDK']
x0,x1,y0,y1=70,1130,320,650; lo=min(cs)*0.85; hi=max(cs)*1.03
bw=(x1-x0)/len(cs)
d.text((x0,y0-38),f'최근 {len(cs)}거래일 종가(달러, 근사)',font=F(BO,22),fill=G)
for i,v in enumerate(cs):
    x=x0+i*bw+6; top=y1-(v-lo)/(hi-lo)*(y1-y0)
    last=i==len(cs)-1
    d.rectangle((x,top,x+bw-12,y1),fill=K if last else P,outline=K,width=3)
d.text((x0+(len(cs)-1)*bw-120,y1-(cs[-1]-lo)/(hi-lo)*(y1-y0)-48),f'12/3 {cs[-1]:.2f}',font=F(BL,30),fill=K)
d.line((x0,y1+3,x1,y1+3),fill=K,width=3)
hi52=294.30
d.text((60,675),f'6월 고점 {hi52:.0f}달러보다 약 {abs(cs[-1]/hi52-1)*100:.0f}% 낮은 자리',font=F(BO,28),fill=K)
d.rectangle((800,30,1160,200),outline=K,width=5)
d.text((820,42),'SNDK 하루',font=F(BO,28),fill=K); d.text((820,84),f"{CH['SNDK']:+.2f}%",font=F(BL,60),fill=K)
im.save(f'img/{D}-top2.jpg',quality=88)
print('ok')
