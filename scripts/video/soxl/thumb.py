"""썸네일(1080×1920): python3 thumb.py 대본.json OUT폴더(마스코트 프레임) 결과.jpg — spec.thumb {style a|b|c, top, big, small}. 매번 다른 틀(a 머스타드·b 짙은 갈색·c 흰 영수증)"""
import sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import datestamp
S = json.load(open(sys.argv[1], encoding='utf-8')); O, out = sys.argv[2:4]; T = S['thumb']; W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts', 'Pretendard-ExtraBold.otf')
st = T.get('style', 'a'); P = dict(a=((233, 161, 64), (35, 26, 18), (255, 250, 238)), b=((35, 26, 18), (255, 255, 255), (244, 176, 72)), c=((255, 247, 232), (35, 26, 18), (190, 104, 6)))[st]
im = Image.new('RGB', (W, H), P[0]); d = ImageDraw.Draw(im)
def line(y, t, size, c, maxw=880):
    f = ImageFont.truetype(FD, size)
    while d.textlength(t, font=f) > maxw: size -= 4; f = ImageFont.truetype(FD, size)
    d.text((W / 2, y), t, font=f, fill=c, anchor='mm')
if st == 'c':
    d.rounded_rectangle((70, 330, W - 70, 1010), 40, fill=(255, 247, 232)); [d.line((110 + i * 30, 482, 125 + i * 30, 482), fill=(206, 178, 132), width=5) for i in range(29)]
datestamp.pill(d, S, '오늘의 속슬' if datestamp.is_news(S, S.get('vid', ''), True) else '속슬 계산', FD, P[1], P[0])      # 날짜표: 오늘 소식임을 한눈에
line(400, T['top'], 118, P[1])
big = T['big']; f = 420                                           # 숫자를 화면 폭 꽉 차게(안전 폭 940)
while d.textlength(big, font=ImageFont.truetype(FD, f)) > 940: f -= 4
line(640, big, f, P[2], 940); line(850, T['small'], 104, P[1])
fs = sorted(glob.glob(O + '/m3d/m00/*.png')) or sorted(glob.glob(O + '/m3d/*/*.png')); m = Image.open(os.environ.get('THUMB_MASCOT') or fs[int(len(fs) * .45)]).convert('RGBA'); m = m.crop(m.getbbox())
w = 1000; m = m.resize((w, int(m.height * w / m.width)), Image.LANCZOS); im.paste(m, ((W - w) // 2, 990), m)   # 크게 잘라 넣어 얼굴이 먼저 보이게
im.save(out, quality=93)
