"""미국주식 늬우스 '간밤 미장 요약' 세로 영상 렌더러.

python3 scripts/video/render.py video/2026-11-21.json out/          (TTS: supertonic, 깃허브 러너에서)
python3 scripts/video/render.py video/2026-11-21.json out/ --dry    (목소리 없이 길이만 추정 — 화면 점검용)

입력 JSON(video/D.json):
{ "date": "2026-11-21", "wd": "토", "title": "...", "description": "...", "tags": [...],
  "thumb": {"head": "엔비디아 -14%", "sub": "S&P 7일 연속 하락"},
  "scenes": [ {"kind": "intro|story|market|news|schedule|outro", "tag": "1면", "head": "제목", "img": "img/...jpg",
               "rows": [["S&P 500", "6,910.39", "-3.70%"], ...], "lines": ["나레이션 한 문장", ...]} ] }
자막 = 나레이션 원문(토씨까지 동일). 읽기는 ko_read.read() 로 숫자·약어를 바꿔 TTS 에 넣는다.
"""
import json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from ko_read import read

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FD = os.path.join(ROOT, 'assets', 'fonts')
F = lambda w, s: ImageFont.truetype(os.path.join(FD, f'Pretendard-{w}.otf'), s)
W, H, FPS = 1080, 1920, 30
PAPER, INK, MUTE, UP, DN = (237, 237, 237), (17, 17, 17), (110, 110, 110), (22, 140, 70), (200, 40, 40)
SR = 44100
X0, X1 = 90, 990          # 좌우 안전 여백(쇼츠 UI)
SUB_Y = 1330              # 자막 기준선(하단 UI 위)
VOICE = os.getenv('VOICE', 'F1'); PITCH = float(os.getenv('PITCH_ST', '2')); SPEED = float(os.getenv('SPEED', '1.0'))


# ── 음성 ───────────────────────────────────────────────
class Voice:
    def __init__(self, dry):
        self.dry = dry
        self.vdir = os.getenv('VOICE_DIR')        # 맥 Qwen 마스코트 목소리(미리 다듬은 44.1kHz wav, 파일명 = 장면_줄.wav)
        if not dry and not self.vdir:
            from supertonic import TTS
            self.tts = TTS()
            self.style = self.tts.get_voice_style(VOICE)

    def say(self, text, path):
        spoken = read(text)
        if self.vdir and not self.dry:
            return load_wav(os.path.join(self.vdir, os.path.basename(path))), spoken
        if self.dry:
            dur = max(1.2, len(spoken) * 0.115)
            a = np.zeros(int(dur * SR), np.float32)
        else:
            wav, _ = self.tts.synthesize(spoken, voice_style=self.style, lang='ko', speed=SPEED)
            raw = path + '.raw.wav'
            self.tts.save_audio(wav, raw)
            # 피치 +2음(rubberband: 길이 유지, 포먼트 보존)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af',
                            f'rubberband=pitch={2 ** (PITCH / 12):.5f}:formant=preserved,aresample={SR}', '-ac', '1', path], check=True)
            a = load_wav(path)
        return a, spoken


def load_wav(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
    return x


def _piano(f, dur, vel=1.0):
    """간단한 합성 피아노 한 음(해머 어택 + 배음별 감쇠 + 약간의 디튠)."""
    n = int(dur * SR); tt = np.arange(n) / SR
    out = np.zeros(n)
    for k, (a, dec) in enumerate([(1.0, 1.6), (0.45, 2.4), (0.22, 3.4), (0.12, 4.6), (0.06, 6.0), (0.03, 8.0)], 1):
        fk = f * k * (1 + 0.0004 * k * k)
        out += a * np.exp(-tt * dec * (0.6 + f / 900)) * (np.sin(2 * np.pi * fk * tt) + 0.3 * np.sin(2 * np.pi * fk * 1.0015 * tt))
    att = np.minimum(1, tt / 0.004)
    rel = np.clip((dur - tt) / 0.25, 0, 1)
    return out * att * rel * vel


def bgm(sec):
    """11/24 발행인: 신디 패드 대신 잔잔한 피아노 연주 한 곡을 쭉 (왼손 화음 + 오른손 아르페지오, 76BPM)."""
    N = int(sec * SR); out = np.zeros(N + SR * 3)
    prog = [(48, (60, 64, 67, 72)), (45, (57, 60, 64, 69)), (41, (57, 60, 65, 69)), (43, (55, 59, 62, 67)),
            (48, (55, 60, 64, 67)), (40, (55, 59, 64, 67)), (41, (57, 60, 65, 69)), (43, (55, 59, 62, 65))]   # C Am F G | C Em F G7
    beat = 60 / 76; bar = beat * 4
    rng = np.random.default_rng(7)
    def note(m, t0, dur, vel):
        s = int(t0 * SR); x = _piano(440 * 2 ** ((m - 69) / 12), dur, vel)
        if s >= len(out): return
        e = min(len(out), s + len(x)); out[s:e] += x[:e - s]
    i = 0
    while i * bar < sec:
        root, ch = prog[i % len(prog)]; t0 = i * bar
        note(root, t0, bar * 1.2, 0.55); note(root + 12, t0 + beat * 2, bar * 0.7, 0.35)
        pat = [0, 1, 2, 3, 2, 1, 0, 2]
        for k, j in enumerate(pat):
            note(ch[j] + (12 if k == 3 else 0), t0 + k * beat / 2 + rng.uniform(0, 0.012), beat * 1.6, 0.30 + 0.06 * (k % 2 == 0))
        i += 1
    # 은은한 울림(짧은 피드백 딜레이 2개)
    for d_, g in ((0.11, 0.28), (0.23, 0.18)):
        k = int(d_ * SR); out[k:] += g * out[:-k].copy()
    out = out[:N]; out /= (np.abs(out).max() + 1e-9); out *= 0.16
    t = np.arange(N) / SR
    fade = np.minimum(1, np.minimum(t / 1.5, (sec - t) / 2.5))
    return out * np.clip(fade, 0, 1)


# ── 그리기 도우미 ──────────────────────────────────────
def wrap(d, text, font, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w_
    if cur: lines.append(cur)
    return lines


def sub_chunks(text, maxw=None):
    maxw = maxw or ((XR - X0 - 30) if PHOTO[0] else X1 - X0 - 40)
    """자막 한 줄씩(1~4어절, 폭 넘으면 끊기). 원문 그대로."""
    d = ImageDraw.Draw(Image.new('L', (10, 10)))
    f = F('ExtraBold', 62)
    out, cur = [], ''
    for w_ in text.split(' '):
        t = (cur + ' ' + w_).strip()
        if cur and (d.textlength(t, font=f) > maxw or len(cur.split(' ')) >= 4 or cur.endswith((',', '.', '?'))):
            out.append(cur); cur = w_
        else:
            cur = t
    if cur: out.append(cur)
    return out


def chg_col(s):
    return DN if s.strip().startswith(('-', '−', '▼')) else UP if s.strip().startswith(('+', '▲')) else INK


LABEL = ['간밤 미장']  # 대본 'label' 로 바꿈(예: 월요일 '주말 미장')


def header(d, date, wd):
    m, dd = int(date[5:7]), int(date[8:10])
    d.text((X0, 150), '미국주식 늬우스', font=F('Bold', 40), fill=MUTE)
    d.text((X0, 200), f'{m}월 {dd}일', font=F('Black', 120), fill=INK)
    d.text((X0 + d.textlength(f'{m}월 {dd}일', font=F('Black', 120)) + 22, 262), f"({wd}) {LABEL[0]}", font=F('ExtraBold', 52), fill=INK)
    d.line((X0, 350, X1, 350), fill=INK, width=5)


def load_chart_series(date):
    """11/26 발행인: '차트 3개' 장면은 말·글만이 아니라 실제 차트를 보여 줄 것.
    data/charts.json(나스닥·S&P 500·SOXX 종가 120일 + 20/50/200일선)을 쓴다. 영상 날짜보다 1~5일 전 장이어야 쓴다."""
    import datetime as _dt
    try:
        C = json.load(open(os.path.join(ROOT, 'data', 'charts.json')))
        last = C[0]['series']['dates'][-1]
        gap = (_dt.date.fromisoformat(date) - _dt.date.fromisoformat(last)).days
        return C if 1 <= gap <= 5 else None
    except Exception:
        return None


def draw_mini_chart(d, c, box):
    x0, y0, x1, y1 = box
    s = c['series']; cl = s['close']; n = len(cl)
    step, off = c.get('ma_step', 3), c.get('ma_offset', 2)
    mas = {k: s.get(k) or [] for k in ('ma20', 'ma50', 'ma200')}
    vals = list(cl) + [v for k in mas for v in mas[k] if v]
    lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.08 or 1; lo -= pad; hi += pad
    X = lambda i: x0 + (x1 - x0) * i / (n - 1)
    Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)
    d.rectangle(box, outline=(205, 205, 205), width=2)
    for k, col, w in (('ma200', (200, 40, 40), 4), ('ma50', (150, 150, 150), 3), ('ma20', (190, 190, 190), 3)):
        m = mas[k]
        pts = [(X(min(n - 1, off + i * step)), Y(v)) for i, v in enumerate(m) if v]
        if len(pts) > 1: d.line(pts, fill=col, width=w)
    d.line([(X(i), Y(v)) for i, v in enumerate(cl)], fill=INK, width=4)
    lx, ly = X(n - 1), Y(cl[-1]); d.ellipse((lx - 9, ly - 9, lx + 9, ly + 9), fill=INK)


# ── 12/30 A안 '신문 사진칸'(발행인 선택): 장면마다 3D 사진 한 장 + 짧은 표 ─────────────────
PHOTO = [False]
XR = 880          # 12/31 휴대폰 실측: y 1040 아래는 오른쪽 버튼(좋아요·공유)이 x 905 부터 덮는다. 위쪽 y 375 까지는 상단 메뉴가 덮는다
PICS = {}         # 영상에 실제로 들어간 그림의 지문(업로드 직전 최신 그림과 대조)
def pic_path(V, n):
    p = os.path.join(ROOT, 'img', 'n3', V['date'], n + '.jpg'); return p if os.path.exists(p) else None


class Pic3D:
    """깊이 그림(_z.png)으로 앞뒤 물건을 다르게 밀어, 사진 한 장이 카메라가 도는 영상처럼 보이게 한다"""
    def __init__(self, path, w, h, k=0):
        import cv2
        self.cv = cv2; self.w, self.h = w, h; im = np.asarray(Image.open(path).convert('RGB')); self.im = im; H0, W0 = im.shape[:2]; self.s = max(1, 0) * W0 / w; self.H0, self.W0 = H0, W0
        PICS[os.path.relpath(path, ROOT)] = __import__('hashlib').md5(open(path, 'rb').read()).hexdigest(); zp = path[:-4] + '_z.png'; z = np.asarray(Image.open(zp).convert('L').resize((W0, H0)), np.float32) / 255 if os.path.exists(zp) else np.full((H0, W0), .5, np.float32)
        z = cv2.GaussianBlur(cv2.dilate(z, np.ones((13, 13), np.uint8)), (0, 0), 5)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); self.x = xx - w / 2; self.y = yy - h / 2; self.k = k
        self.z = cv2.remap(z, self.x * self.s / 1.09 + W0 / 2, self.y * self.s / 1.09 + H0 / 2, cv2.INTER_LINEAR) - .5

    def at(self, p):                                  # p: 0→1 (장면 진행)
        d = 1 if self.k % 2 == 0 else -1; zm = 1.05 + .07 * (p if self.k % 3 != 1 else 1 - p); a = (p - .5) * 2 * d
        mx = self.x * self.s / zm + self.W0 / 2 - a * 12 * self.z; my = self.y * self.s / zm + self.H0 / 2 + (p - .5) * 6 * self.z
        return Image.fromarray(self.cv.remap(self.im, mx, my, self.cv.INTER_LINEAR, borderMode=self.cv.BORDER_REPLICATE))


def scene_photo(sc, V, si):
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im); m, dd = int(V['date'][5:7]), int(V['date'][8:10])
    fit = lambda t, w_, s_, mx: next((F(w_, k) for k in range(s_, 20, -2) if d.textlength(t, font=F(w_, k)) <= mx), F(w_, 20))
    f = F('Black', 110); d.text((X0, 150), '미국주식 늬우스', font=F('Bold', 40), fill=MUTE); d.text((X0, 196), f'{m}월 {dd}일', font=f, fill=INK)
    d.text((X0 + d.textlength(f'{m}월 {dd}일', font=f) + 20, 252), f"({V['wd']}) {LABEL[0]}", font=F('ExtraBold', 48), fill=INK); d.line((X0, 336, X1, 336), fill=INK, width=5)
    f = F('ExtraBold', 38); tw = d.textlength(sc.get('tag', ''), font=f); d.rectangle((X0, 366, X0 + 28 + tw, 420), fill=INK); d.text((X0 + 14, 371), sc.get('tag', ''), font=f, fill=PAPER)
    d.text((X0, 432), sc['head'], font=fit(sc['head'], 'Black', 84, X1 - X0), fill=INK); boxes = []; pics = None; it = sc.get('items', [])
    names = sc.get('pic') or []; names = [names] if isinstance(names, str) else names; ok = [pic_path(V, n) for n in names]
    y = 556
    if sc.get('treemap'):
        from treemap import Tree
        fo = sc.get('focus') or [[]]; pics = ([Tree(XR - X0, 690, f_) for f_ in fo], (X0, 552, XR - X0, 690)); it = []; P = 0; big = 44
        d.text(((X0 + XR) // 2, 1272), '칸이 클수록 큰 회사   ·   녹색 ▲ 오름   ·   빨강 ▼ 내림', font=F('SemiBold', 31), fill=(95,) * 3, anchor='mm')
    elif ok and all(ok):
        ph = 540 if len(it) <= 3 else 490; u = {}
        pics = ([u.setdefault(q, Pic3D(q, X1 - X0, ph, si + i)) for i, q in enumerate(ok)], (X0, y, X1 - X0, ph)); y += ph + 20; P = {0: 62, 1: 92, 2: 88, 3: 62, 4: 58}[min(4, len(it))]; big = 50 if P > 80 else 44
    else: P = 150 if it else 0; big = 64
    if sc.get('board'):
        n = len(sc['board'][:6]); P = 676 // n; y = 580
        for a, v, c in sc['board'][:6]:
            d.text((X0, y + 14), a, font=F('Bold', 54), fill=INK); d.text((XR - 262, y + 20), v, font=F('SemiBold', 46), fill=MUTE, anchor='ra'); d.text((XR, y + 10), c.replace('+', '▲').replace('-', '▼'), font=F('ExtraBold', 58), fill=INK, anchor='ra')
            boxes.append((y + 4, y + P - 14)); y += P; d.line((X0, y - 6, XR, y - 6), fill=(200,) * 3, width=2)
    else:
        for a, b in it[:4]:
            a, b = (re.sub(r'(?<![\d~])-(?=\d)', '▼', q) for q in (a, b)); fa = F('SemiBold', 34 if big < 60 else 42); o = (P - 62) // 2
            d.text((X0, y + o + 6), a, font=fa, fill=(95,) * 3); d.text((XR, y + o), b, font=fit(b, 'ExtraBold', big, XR - X0 - d.textlength(a, font=fa) - 30), fill=INK, anchor='ra')
            boxes.append((y + 2, y + P - 8)); y += P; d.line((X0, y - 3, XR, y - 3), fill=(200,) * 3, width=2)
    sc['_boxes'] = boxes; d.text((X0, 1406), '※ 투자 판단과 책임은 본인에게 있습니다', font=F('SemiBold', 24), fill=MUTE); return im, pics


def cover_photo(V, out, sub=True):
    """표지·썸네일. sub=True = 영상 첫 장면(휴대폰 상단 메뉴·오른쪽 버튼·자막 자리를 비움), False = 썸네일(메뉴가 없는 목록 화면)"""
    T = V.get('thumb', {}); im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im); m, dd = int(V['date'][5:7]), int(V['date'][8:10])
    band, yd, zd = (540, 455, 150) if sub else (520, 340, 220); ph = 560 if sub else 620; fd = F('Black', zd); k = 40 if sub else 56
    d.rectangle((0, 0, W, band), fill=INK); d.text((X0, yd), f'{m}.{dd}', font=fd, fill=PAPER, anchor='lm'); x = X0 + d.textlength(f'{m}.{dd}', font=fd) + 30
    d.text((x, yd - k * .72), f"{V['wd']}요일", font=F('ExtraBold', k), fill=PAPER, anchor='lm'); d.text((x, yd + k * .72), T.get('kicker', '미장 총정리'), font=F('ExtraBold', k), fill=PAPER, anchor='lm')
    y = band + ph; box_ = (0, band, W, ph); R_ = XR if sub else X1; cx = (X0 + R_) // 2; z = 150
    while z > 70 and d.textlength(T.get('head', ''), font=F('Black', z)) > R_ - X0: z -= 2
    if sub: d.text((cx, (y + 1306) // 2), T.get('head', ''), font=F('Black', z), fill=INK, anchor='mm')
    else:
        d.text((cx, y + 135), T.get('head', ''), font=F('Black', z), fill=INK, anchor='mm'); d.text((cx, y + 255), T.get('sub', ''), font=F('ExtraBold', 60), fill=(200, 40, 30), anchor='mm'); d.text((W // 2, 1690), '미국주식 늬우스', font=F('Bold', 48), fill=MUTE, anchor='mm')
    p = pic_path(V, T.get('pic', 'cover')); P = Pic3D(p, W, ph, 0) if p else None
    if P: im.paste(P.at(.5), (0, band))
    im.save(out, quality=92); return im, P, box_


def scene_base(sc, V):
    """장면 바탕(움직이지 않는 부분)과 줌할 그림을 만든다."""
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    header(d, V['date'], V['wd'])
    y = 390
    if sc.get('tag'):
        f = F('ExtraBold', 40); tw = d.textlength(sc['tag'], font=f)
        d.rectangle((X0, y, X0 + tw + 28, y + 58), fill=INK); d.text((X0 + 14, y + 6), sc['tag'], font=f, fill=PAPER); y += 80
    if sc.get('head'):
        f = F('Black', 80 if len(sc['head']) < 18 else 68)
        for ln in wrap(d, sc['head'], f, X1 - X0)[:3]:
            d.text((X0, y), ln, font=f, fill=INK); y += int(f.size * 1.22)
        y += 18
    pic = None
    if sc.get('img'):
        p = Image.open(os.path.join(ROOT, sc['img'])).convert('RGB')
        pw = X1 - X0; ph = int(p.height * pw / p.width); ph = min(ph, SUB_Y - 80 - y)
        pic = (p, (X0, y, pw, ph)); y += ph + 20
    if sc.get('rows'):
        f1, f2 = F('Bold', 62), F('ExtraBold', 68)
        for name, v, c in sc['rows']:          # 11/22 발행인: 지수 값(포인트)은 빼고 등락률(%)만
            d.text((X0, y), name, font=f1, fill=INK)
            d.text((X1, y), c, font=f2, fill=chg_col(c), anchor='ra')
            y += 96; d.line((X0, y - 12, X1, y - 12), fill=(200, 200, 200), width=2)
    if sc.get('board'):                         # 12/30: 마감 숫자판 — 이름 · 값 · 변화(최대 6줄)
        f1, f2, f3 = F('Bold', 50), F('SemiBold', 44), F('ExtraBold', 54); boxes = []
        for name, v, c in sc['board'][:6]:
            d.text((X0 + 24, y + 4), name, font=f1, fill=INK)
            d.text((X1 - 250, y + 9), v, font=f2, fill=MUTE, anchor='ra')
            d.text((X1, y + 1), c.replace('+', '▲').replace('-', '▼'), font=f3, fill=INK, anchor='ra')   # 발행인 10/23: 빨강·초록으로 나누지 않는다
            boxes.append((y - 6, y + 70)); y += 100; d.line((X0, y - 16, X1, y - 16), fill=(205, 205, 205), width=2)
        sc['_boxes'] = boxes
    CH = load_chart_series(V['date']) if (sc.get('charts') or sc.get('tag') == '차트 3개') and sc.get('items') else None
    if CH:
        boxes = []; f1, f2 = F('ExtraBold', 40), F('SemiBold', 34)
        ph = (SUB_Y - 130 - y) // len(sc['items'])
        for (a, b), c in zip(sc['items'], CH):
            y0 = y
            d.text((X0 + 24, y), a, font=f2, fill=MUTE)
            lx = X0 + 34 + d.textlength(a, font=f2); fl = F('Bold', 26)
            if lx + d.textlength('— 200일선', font=fl) + 24 < X1 - d.textlength(b, font=f1):
                d.text((lx, y + 4), '— 200일선', font=fl, fill=(200, 40, 40))
            d.text((X1, y - 4), b, font=f1, fill=INK, anchor='ra')
            draw_mini_chart(d, c, (X0 + 24, y + 48, X1, y + ph - 18))
            boxes.append((y0 - 8, y + ph - 12)); y += ph
        sc['_boxes'] = boxes
    elif sc.get('items') and sc['kind'] != 'quotes':
        big = bool(sc.get('part')) and not sc.get('img') and len(sc['items']) <= 4     # 12/30 총정리: 그림 없는 장면은 글씨를 키워 채운다
        k_ = {1: 1.5, 2: 1.4, 3: 1.3, 4: 1.12}[len(sc['items'])] if big else 1
        f1, f2 = F('ExtraBold', int(52 * k_)), F('SemiBold', int(38 * k_))
        boxes = []
        if big:
            for a, b in sc['items']:
                y0 = y; d.text((X0 + 28, y), a, font=f2, fill=MUTE); y += int(46 * k_)
                f_ = f1
                while d.textlength(b, font=f_) > X1 - X0 - 28 and f_.size > 44: f_ = F('ExtraBold', f_.size - 3)
                d.text((X0 + 28, y), b, font=f_, fill=INK); y += int(62 * k_)
                boxes.append((y0 - 6, y + 4)); y += int({1: 0, 2: 60, 3: 40, 4: 24}[len(sc['items'])])
        for a, b in ([] if big else sc['items']):
            y0 = y
            d.text((X0 + 24, y), a, font=f2, fill=MUTE); y += 46
            for ln in wrap(d, b, f1, X1 - X0 - 24)[:1 if len(sc['items']) > 3 else 2]:
                d.text((X0 + 24, y), ln, font=f1, fill=INK); y += 62
            boxes.append((y0 - 8, y + 4)); y += 20
        sc['_boxes'] = boxes
    if sc.get('quotes') or sc['kind'] == 'quotes':
        q_ = 1.25 if sc.get('part') and len(sc['items']) <= 3 else 1
        f1, f2 = F('SemiBold', int(34 * q_)), F('ExtraBold', int(46 * q_))
        boxes = []
        for a, b in sc['items_q'] if sc.get('items_q') else sc['items']:
            y0 = y
            d.text((X0 + 24, y), a, font=f1, fill=MUTE); y += int(44 * q_)
            for ln in wrap(d, '“' + b + '”', f2, X1 - X0 - 24)[:2]:
                d.text((X0 + 24, y), ln, font=f2, fill=INK); y += int(58 * q_)
            boxes.append((y0 - 8, y + 4)); y += int(18 * q_ * q_ * q_)
        sc['_boxes'] = boxes
    if sc['kind'] == 'outro':
        d.text((W // 2, 760), '구독하고', font=F('Black', 96), fill=INK, anchor='mm')
        d.text((W // 2, 870), '매일 아침 미국주식 소식', font=F('Black', 70), fill=INK, anchor='mm')
        d.text((W // 2, 960), '미국주식 늬우스 · 샌디스크 올인', font=F('Bold', 44), fill=MUTE, anchor='mm')
    d.text((X0, 1840), '※ 투자 판단과 책임은 본인에게 있습니다', font=F('SemiBold', 28), fill=MUTE)
    return im, pic


def draw_sub(im, text):
    d = ImageDraw.Draw(im)
    f = F('ExtraBold', 62)
    tw = d.textlength(text, font=f)
    if PHOTO[0]:
        k = 62
        while tw > XR - X0 - 30 and k > 40: k -= 2; f = F('ExtraBold', k); tw = d.textlength(text, font=f)
    x = (X0 + XR - tw) / 2 if PHOTO[0] else (W - tw) / 2
    y_ = 1382 if PHOTO[0] else SUB_Y
    d.rounded_rectangle((x - 26, y_ - 70, x + tw + 26, y_ + 18), 14, fill=(255, 255, 255), outline=INK, width=3)
    d.text((x, y_ - 62), text, font=f, fill=INK)


def thumbnail(V, out, cover=False):
    # 12/7 발행인: 날짜가 크게 박힌 썸네일이 구독 전환이 좋음 → 큰 날짜(옛 틀) + 종목·숫자(12/3 A안)를 함께
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    m, dd = int(V['date'][5:7]), int(V['date'][8:10])
    BH = 600 if cover else 700          # 표지 장면은 자막(1260~1350) 자리를 비워 두려고 전체를 위로
    d.rectangle((0, 0, W, BH), fill=INK)
    d.text((W // 2, BH * 290 // 700), f'{m}.{dd}', font=F('Black', 300 if cover else 320), fill=PAPER, anchor='mm')
    d.text((W // 2, BH - 140), f"({V['wd']}) 출근길 미장뉴스", font=F('ExtraBold', 78), fill=PAPER, anchor='mm')
    T = V.get('thumb', {})
    head = T.get('head', '')
    sz = 170
    while sz > 100 and max([d.textlength(l, font=F('Black', sz)) for l in wrap(d, head, F('Black', sz), X1 - X0)[:2]] or [0]) > X1 - X0:
        sz -= 10
    lines = wrap(d, head, F('Black', sz), X1 - X0)[:2]
    y = (790 if cover else 900) if len(lines) == 1 else (740 if cover else 850)
    for ln in lines:
        d.text((W // 2, y), ln, font=F('Black', sz), fill=INK, anchor='mm'); y += int(sz * 1.15)
    y += 30
    for ln in wrap(d, T.get('sub', ''), F('ExtraBold', 62), X1 - X0)[:2]:
        d.text((W // 2, y), ln, font=F('ExtraBold', 62), fill=DN, anchor='mm'); y += 82
    d.text((W // 2, 1700), '미국주식 늬우스', font=F('Bold', 48), fill=MUTE, anchor='mm')
    im.save(out, quality=90)
    return im


def main(spec, outdir, dry=False):
    V = json.load(open(spec, encoding='utf-8'))
    LABEL[0] = V.get('label', '간밤 미장'); PHOTO[0] = V.get('layout') == 'photo'
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, 'tmp'); os.makedirs(tmp, exist_ok=True)
    voice = Voice(dry)
    GAP, SCENE_GAP = 0.32, 0.55
    audio, timeline, t = [], [], 0.6      # timeline: (start, end, scene_idx, sub_text)
    audio.append(np.zeros(int(0.6 * SR), np.float32))
    scenes = []
    for si, sc in enumerate(V['scenes']):
        s0 = t
        for li, line in enumerate(sc.get('lines', [])):
            a, spoken = voice.say(line, os.path.join(tmp, f'{si:02d}_{li:02d}.wav'))
            dur = len(a) / SR
            chunks = sub_chunks(line); tot = sum(len(c) for c in chunks)
            ct = t
            for c in chunks:
                cd = dur * len(c) / tot
                timeline.append((ct, ct + cd, si, c, li)); ct += cd
            audio.append(a); audio.append(np.zeros(int(GAP * SR), np.float32)); t += dur + GAP
        audio.append(np.zeros(int(SCENE_GAP * SR), np.float32)); t += SCENE_GAP
        scenes.append((s0, t))
    # 12/27 발행인 참고 영상 '끝을 정리하지 말고 뚝 끊어라': 마무리(outro) 장면이 없으면 마지막 말 0.35초 뒤 음악째 끊는다
    hard = V.get('hard_end', not any(sc.get('kind') == 'outro' for sc in V['scenes']))
    if hard:
        total = timeline[-1][1] + 0.35
        voice_track = np.concatenate(audio)[:int(total * SR)]; scenes[-1] = (scenes[-1][0], total)
    else:
        total = t + 0.8
        voice_track = np.concatenate(audio + [np.zeros(int(0.8 * SR), np.float32)])
    _b = bgm(len(voice_track) / SR + (3 if hard else 0)); _b = np.pad(_b, (0, max(0, len(voice_track) - len(_b))))[:len(voice_track)]
    mix = voice_track * 0.95 + _b * (0.6 if not dry else 1)
    mix = np.clip(mix, -1, 1)
    wav_p = os.path.join(tmp, 'mix.wav')
    with wave.open(wav_p, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

    bases = [scene_photo(sc, V, k) if PHOTO[0] else scene_base(sc, V) for k, sc in enumerate(V['scenes'])]
    # 12/12 발행인 '퀄리티 개선': 첫 문장이 읽히는 동안은 '큰 날짜 + 종목·숫자' 표지 장면(썸네일과 같은 그림)을 진짜 첫 장면으로 —
    # 피드 첫 화면·채널 목록 대표 화면이 되고(11/21~26 큰 날짜 요약이 구독을 데려옴), 0.4초 번쩍 표지(12/4 폐지)와 달리 내레이션과 함께 간다.
    cover, cover_end = None, 0
    if V['scenes'] and V['scenes'][0].get('kind') == 'intro' and V.get('thumb', {}).get('head'):
        cp = os.path.join(outdir, f"{V['date']}-cover.jpg"); cpic = None
        if PHOTO[0]: cover, cpic, cbox = cover_photo(V, cp); cover_end = scenes[0][1]
        else:
            cover = thumbnail(V, cp, cover=True)
            cover_end = max([e for (a, e, si_, c, li) in timeline if si_ == 0 and li == 0] or [0])
    n = int(total * FPS)
    mp4 = os.path.join(outdir, f"{V['date']}-summary.mp4")
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', wav_p, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
                           '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', mp4], stdin=subprocess.PIPE)
    ti = 0; sheet = []
    marks = {int(n * k / 9) for k in range(1, 9)}
    for fi in range(n):
        tt = fi / FPS
        # 12/5: 첫 무음 0.6초엔 첫 장면(전엔 기본값이 마지막 장면이라 구독 안내가 0초에 먼저 스쳤음)
        si = next((k for k, (a, b) in enumerate(scenes) if a <= tt < b), 0 if tt < scenes[0][0] else len(scenes) - 1)
        base, pic = bases[si]
        if cover is not None and tt < cover_end:
            base, pic = cover, None
        fr = base.copy()
        if PHOTO[0]:
            a, b = scenes[si]
            if base is cover:
                if cpic: fr.paste(cpic.at(min(1, tt / cover_end)), cbox[:2])
            elif pic:
                P_, (x, y, pw, ph) = pic; ls = [q for q in timeline if q[2] == si]; li = max([q[4] for q in ls if q[0] <= tt] or [0]); g = [min(k, len(P_) - 1) for k in range(20)]
                cur_ = P_[g[li]]; mine = [q for q in ls if P_[g[q[4]]] is cur_]; t0 = a if mine[0][4] == 0 else mine[0][0]; t1 = b if mine[-1][4] == ls[-1][4] else mine[-1][1] + GAP
                img_ = cur_.at(min(1, max(0, (tt - t0) / max(.1, t1 - t0)))); e = 1 - (1 - min(1, max(0, (tt - t0) / .4))) ** 3
                if e < 1 and t0 > a and hasattr(cur_, 'date'): img_ = Image.blend(P_[g[li - 1]].at(1.), img_, e)
                elif e < 1 and t0 > a: old = P_[g[li - 1]].at(1.); old.paste(img_, (int(pw * (1 - e)), 0)); img_ = old
                if e < 1 and t0 == a: fr.paste(img_.crop((0, 0, max(1, int(pw * e)), ph)), (x, y))
                else: fr.paste(img_, (x, y))
                ImageDraw.Draw(fr).rectangle((x, y, x + (pw if t0 > a else max(1, int(pw * e))) - 1, y + ph - 1), outline=INK, width=4)
        elif pic:
            p, (x, y, pw, ph) = pic
            a, b = scenes[si]; prog = min(1, max(0, (tt - a) / max(0.1, b - a)))
            z = 1.0 + 0.05 * prog
            big = p.resize((int(pw * z), int(p.height * pw / p.width * z)))
            ox = (big.width - pw) // 2; oy = int((big.height - ph) * 0.5)
            fr.paste(big.crop((ox, oy, ox + pw, oy + ph)), (x, y))
            ImageDraw.Draw(fr).rectangle((x - 2, y - 2, x + pw + 1, y + ph + 1), outline=INK, width=3)
        while ti < len(timeline) and timeline[ti][1] <= tt: ti += 1
        cur = timeline[ti] if ti < len(timeline) and timeline[ti][0] <= tt else None
        bx = V['scenes'][si].get('_boxes') if not (cover is not None and tt < cover_end) else None
        if bx and cur and cur[2] == si:
            hl = V['scenes'][si].get('hl')
            k = (hl[cur[4]] if cur[4] < len(hl) else -1) if hl else cur[4] - (len(V['scenes'][si]['lines']) - len(bx))
            if 0 <= k < len(bx):
                y0, y1 = bx[k]; dr = ImageDraw.Draw(fr)
                dr.rectangle((X0 - 22, y0, X0 - 12, y1) if PHOTO[0] else (X0, y0, X0 + 10, y1), fill=DN)
        # 장면 전환: 앞 0.25초 페이드
        a = scenes[si][0]
        if si and tt - a < 0.25:
            prev = last if PHOTO[0] else bases[si - 1][0]
            fr = Image.blend(prev, fr, (tt - a) / 0.25)
        else: last = fr
        if cur: fr = fr.copy() if fr is last else fr; draw_sub(fr, cur[3])
        ff.stdin.write(fr.tobytes())
        if fi in marks: sheet.append(fr.resize((270, 480)))
    ff.stdin.close(); ff.wait()
    cs = Image.new('RGB', (270 * 4, 480 * 2), 'white')
    for k, s in enumerate(sheet[:8]): cs.paste(s, ((k % 4) * 270, (k // 4) * 480))
    cs.save(os.path.join(outdir, f"{V['date']}-sheet.jpg"), quality=80)
    (cover_photo(V, os.path.join(outdir, f"{V['date']}-thumb.jpg"), False) if PHOTO[0] else thumbnail(V, os.path.join(outdir, f"{V['date']}-thumb.jpg")))
    json.dump({'mp4': mp4, 'sec': round(total, 1), 'subs': [x[3] for x in timeline]}, open(os.path.join(outdir, f"{V['date']}-render.json"), 'w', encoding='utf-8'), ensure_ascii=False)
    if PHOTO[0]: json.dump(dict(pics=PICS, scenes=[[round(a, 2), round(b, 2)] for a, b in scenes], heads=[q['head'] for q in V['scenes']]), open(mp4 + '.pics.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', mp4, round(total, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], '--dry' in sys.argv)
