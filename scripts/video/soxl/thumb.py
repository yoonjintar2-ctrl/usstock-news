"""썸네일(1080×1920): python3 thumb.py 대본.json OUT폴더(마스코트 프레임) 결과.jpg — spec.thumb {style a|b|c, top, big, small}. 매번 다른 틀(a 분홍·b 짙은 보라·c 흰 영수증)"""
import sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import datestamp
S = json.load(open(sys.argv[1], encoding='utf-8')); O, out = sys.argv[2:4]; T = S['thumb']; W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts', 'Pretendard-ExtraBold.otf')
st = T.get('style', 'a'); P = dict(a=((255, 143, 176), (36, 22, 58), (255, 255, 255)), b=((36, 22, 58), (255, 255, 255), (255, 143, 176)), c=((255, 240, 245), (36, 22, 58), (208, 31, 91)))[st]
im = Image.new('RGB', (W, H), P[0]); d = ImageDraw.Draw(im)
def line(y, t, size, c, maxw=880):
    f = ImageFont.truetype(FD, size)
    while d.textlength(t, font=f) > maxw: size -= 4; f = ImageFont.truetype(FD, size)
    d.text((W / 2, y), t, font=f, fill=c, anchor='mm')
if st == 'c':
    d.rounded_rectangle((70, 330, W - 70, 1010), 40, fill=(255, 255, 255)); [d.line((110 + i * 30, 482, 125 + i * 30, 482), fill=(230, 190, 206), width=5) for i in range(29)]
datestamp.pill(d, S, S.get('thumb_label') or 'AI 투자기록', FD, P[1], P[0])      # 날짜표: 오늘 소식임을 한눈에
line(400, T['top'], 118, P[1])
big = T['big']; f = 420                                           # 숫자를 화면 폭 꽉 차게(안전 폭 940)
bb = lambda: d.textbbox((0, 0), big, font=ImageFont.truetype(FD, f), anchor='ls')
while d.textlength(big, font=ImageFont.truetype(FD, f)) > 940 or bb()[3] - bb()[1] > 285: f -= 4      # 폭뿐 아니라 높이도(한글은 키가 커서 위아래 줄과 겹침)
b_ = bb(); d.text((W / 2, 630 - (b_[1] + b_[3]) / 2), big, font=ImageFont.truetype(FD, f), fill=P[2], anchor='ms'); line(850, T['small'], 104, P[1])
fs = sorted(glob.glob(O + '/m3d/m00/*.png')) or sorted(glob.glob(O + '/m3d/*/*.png')); lib = f"{os.environ.get('PIG_ACTIONS', '/home/claude/pig_actions')}/stills/{T.get('act')}.png"; m = Image.open(os.environ.get('THUMB_MASCOT') or (lib if os.path.exists(lib) else fs[int(len(fs) * .45)]))      # thumb.act = 미리 렌더한 동작 이름(없으면 영상 첫 장면)
m = m.convert('RGBA'); m = m.crop(m.getbbox())
w = 1000; h = int(m.height * w / m.width); top = max(925, min(990, 1920 - int(h * .93))); m = m.resize((w, h), Image.LANCZOS); im.paste(m, ((W - w) // 2, top), m)   # 크게 잘라 넣어 얼굴이 먼저 보이게
im.save(out, quality=93)
