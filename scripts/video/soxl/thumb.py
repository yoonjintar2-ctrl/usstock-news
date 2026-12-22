"""썸네일(1080×1920): python3 thumb.py 대본.json OUT폴더(마스코트 프레임) 결과.jpg — spec.thumb {style a|b|c, top, big, small}. 매번 다른 틀(a 하늘·b 짙은 남색·c 흰 영수증)"""
import sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont
S = json.load(open(sys.argv[1], encoding='utf-8')); O, out = sys.argv[2:4]; T = S['thumb']; W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts', 'Pretendard-ExtraBold.otf')
st = T.get('style', 'a'); P = dict(a=((234, 243, 251), (20, 32, 46), (30, 91, 208)), b=((20, 32, 46), (255, 255, 255), (255, 200, 70)), c=((255, 255, 255), (20, 32, 46), (30, 91, 208)))[st]
im = Image.new('RGB', (W, H), P[0]); d = ImageDraw.Draw(im)
def line(y, t, size, c, maxw=880):
    f = ImageFont.truetype(FD, size)
    while d.textlength(t, font=f) > maxw: size -= 4; f = ImageFont.truetype(FD, size)
    d.text((W / 2, y), t, font=f, fill=c, anchor='mm')
if st == 'c':
    d.rounded_rectangle((70, 330, W - 70, 1010), 40, fill=(234, 243, 251)); [d.line((110 + i * 30, 560, 125 + i * 30, 560), fill=(150, 165, 180), width=5) for i in range(29)]
line(450, T['top'], 120, P[1]); line(690, T['big'], 250, P[2]); line(890, T['small'], 100, P[1])
fs = sorted(glob.glob(O + '/m3d/m00/*.png')) or sorted(glob.glob(O + '/m3d/*/*.png')); m = Image.open(fs[int(len(fs) * .45)]).convert('RGBA'); m = m.crop(m.getbbox())
k = 860 / m.width; m = m.resize((860, int(m.height * k)), Image.LANCZOS); im.paste(m, ((W - 860) // 2, 1000), m)
im.save(out, quality=92)
