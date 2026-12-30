#!/usr/bin/env python3
"""휴대폰 화면 검수 — 12/31 발행인 "검수 안함…? 이미지 잘리잖아"(표지 그림이 잘린 채 공개된 사고) 뒤에 만듦.
1) python3 scripts/video/phone_check.py show <mp4>         → <mp4>.phone1.jpg, phone2.jpg … (Read 로 **전부** 본다)
   장면마다 시작·끝(가장 확대된 순간) 컷을 실제 휴대폰처럼 좌우를 자르고 상단 메뉴·오른쪽 버튼·아래 설명 자리를 얹어 보여 준다.
2) python3 scripts/video/phone_check.py ok <mp4> "0:…" "1:…" …  → 장면마다 '무엇이 보이고 잘림·가림이 없는지' 한 줄씩. 모든 장면이 있어야 통과 도장(<mp4>.qa.json).
3) yt_queue.sh 가 `gate` 를 부른다: 도장이 없거나, 도장 뒤에 영상이 바뀌었거나, 그 사이 그림이 새로 올라왔으면 업로드를 막는다."""
import hashlib, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
mode, mp4 = sys.argv[1:3]; meta = mp4 + '.pics.json'


def phone(im):                                        # 1080×1920 → 휴대폰에서 보이는 모습(좌우 50px 잘림)
    im = im.convert('RGBA'); o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); c = (255, 0, 160, 70); f = ImageFont.truetype(f'{R}/assets/fonts/Pretendard-Bold.otf', 30)
    d.rectangle((0, 160, 1080, 235), fill=c); d.rectangle((90, 276, 855, 376), fill=c); d.rectangle((905, 1040, 1080, 1900), fill=c); d.rectangle((50, 1440, 905, 1900), fill=c)
    for x, y, t in ((100, 178, '상단 메뉴'), (100, 305, '구독·라이브·트렌드'), (915, 1060, '좋아요'), (60, 1460, '채널명·제목')): d.text((x, y), t, font=f, fill=(255, 255, 255, 230))
    return Image.alpha_composite(im, o).convert('RGB').crop((50, 0, 1030, 1920))


if mode == 'show':
    M = json.load(open(meta)); C = []
    for i, (a, b) in enumerate(M['scenes']):
        for t in ([.05, a + .8] if i == 0 else [a + .5]) + ([(a + b) / 2] if b - a > 9 else []) + [b - .1]: C.append((i, t))
    F = []
    for i, t in C:
        p = f'/tmp/ph_{os.getpid()}.png'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', p], check=True); im = phone(Image.open(p)).resize((490, 960)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, 40), fill='black'); d.text((8, 6), f'{i}번 {t:.1f}초', font=ImageFont.truetype(f'{R}/assets/fonts/Pretendard-Bold.otf', 26), fill='white'); F.append(im)
    n = 8; out = []
    for k in range(0, len(F), n):
        g = Image.new('RGB', (4 * 500, 2 * 970), 'white')
        for j, im in enumerate(F[k:k + n]): g.paste(im, (j % 4 * 500, j // 4 * 970))
        q = f'{mp4}.phone{k // n + 1}.jpg'; g.save(q, quality=86); out.append(q)
    json.dump(dict(video=md5(mp4), sheets=out), open(mp4 + '.shown.json', 'w')); print('모두 Read 로 볼 것:', *out, sep='\n')
elif mode == 'ok':
    M = json.load(open(meta)); S = json.load(open(mp4 + '.shown.json')); N = {int(x.split(':', 1)[0]): x.split(':', 1)[1].strip() for x in sys.argv[3:]}
    miss = [i for i in range(len(M['scenes'])) if len(N.get(i, '')) < 8]
    if S['video'] != md5(mp4): sys.exit('!! 본 뒤에 영상이 바뀌었다 — show 부터 다시')
    if miss: sys.exit(f'!! 검수 기록이 없는 장면 {miss} — 장면마다 무엇이 보이는지, 잘림·가림이 없는지 적는다')
    json.dump(dict(video=md5(mp4), notes=N), open(mp4 + '.qa.json', 'w'), ensure_ascii=False, indent=1); print('검수 도장 완료')
elif mode == 'gate':
    if not os.path.exists(meta): sys.exit(0)          # 3D 신문이 아닌 영상
    if not os.path.exists(mp4 + '.qa.json') or json.load(open(mp4 + '.qa.json'))['video'] != md5(mp4): sys.exit('!! 업로드 막음: 휴대폰 화면 검수(phone_check.py show → ok)를 하지 않은 영상')
    subprocess.run(['git', '-C', R, 'pull', '-q', '--rebase', '--autostash'])
    old = [p for p, h in json.load(open(meta))['pics'].items() if not os.path.exists(f'{R}/{p}') or md5(f'{R}/{p}') != h]
    if old: sys.exit(f'!! 업로드 막음: 영상을 만든 뒤 그림이 바뀌었다 {old} — 새 그림으로 다시 렌더')
    print('검수 확인 OK')
