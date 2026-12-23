"""썸네일(1080×1920): python3 thumb.py 대본.json OUT폴더(마스코트 프레임) 결과.jpg — spec.thumb {style a|b|c, top, big, small}. 매번 다른 틀(a 하늘·b 짙은 남색·c 노랑)
맨 위 날짜 띠는 spec.date 로 자동(발행인 2026-12-23: 오늘자 뉴스라는 걸 썸네일·제목에)"""
import datetime, sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont
S = json.load(open(sys.argv[1], encoding='utf-8')); O, out = sys.argv[2:4]; T = S['thumb']; W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts', 'Pretendard-ExtraBold.otf')
st = T.get('style', 'a'); P = dict(a=((190, 226, 255), (11, 21, 48), (6, 80, 230)), b=((11, 21, 48), (255, 255, 255), (255, 201, 60)), c=((255, 201, 60), (11, 21, 48), (6, 60, 190)))[st]
im = Image.new('RGB', (W, H), P[0]); d = ImageDraw.Draw(im)
def line(y, t, size, c, maxw=880):
    f = ImageFont.truetype(FD, size)
    while d.textlength(t, font=f) > maxw: size -= 4; f = ImageFont.truetype(FD, size)
    d.text((W / 2, y), t, font=f, fill=c, anchor='mm')
if st == 'c':
    d.rounded_rectangle((70, 330, W - 70, 1010), 40, fill=(255, 255, 255))
D = datetime.date.fromisoformat(S['date'][:10]); f = ImageFont.truetype(FD, 84); t = f"{D.month}월 {D.day}일 {'월화수목금토일'[D.weekday()]}요일 뉴스"; w = d.textlength(t, font=f) / 2 + 52
pc = (232, 64, 47); d.rounded_rectangle((W / 2 - w, 172, W / 2 + w, 300), 64, fill=pc); d.text((W / 2, 236), t, font=f, fill=(255, 255, 255), anchor='mm')
line(450, T['top'], 120, P[1]); line(690, T['big'], 250, P[2]); line(890, T['small'], 100, P[1])
fs = sorted(glob.glob(O + '/m3d/m00/*.png')) or sorted(glob.glob(O + '/m3d/*/*.png')); m = Image.open(fs[int(len(fs) * .45)]).convert('RGBA'); m = m.crop(m.getbbox())
k = 860 / m.width; m = m.resize((860, int(m.height * k)), Image.LANCZOS); im.paste(m, ((W - 860) // 2, 1000), m)
im.save(out, quality=92)
