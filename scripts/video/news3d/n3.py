#!/usr/bin/env python3
"""아침 신문 3D 사진 렌더 — python3 scripts/video/news3d/n3.py D [--draft] [이름 …]
video/scene3d/D/*.py → img/n3/D/<이름>.jpg + <이름>_z.png(깊이). --draft = /tmp/n3d/<이름>.png 작은 미리보기 + 시트 /tmp/n3d/sheet.jpg
이미 있고 장면 파일 내용이 그대로면 건너뛴다(img/n3/D/src.json). 실패한 그림은 알려 주고 나머지는 계속(영상은 그림 없이도 글자 화면으로 나간다)."""
import glob, hashlib, json, os, subprocess, sys, time
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); a = [x for x in sys.argv[1:] if x != '--draft']; draft = '--draft' in sys.argv
D, only = a[0], a[1:]; O = '/tmp/n3d' if draft else f'{R}/img/n3/{D}'; os.makedirs(O, exist_ok=True); bad = []; S = []; HP = f'{O}/src.json'; HS = json.load(open(HP)) if os.path.exists(HP) else {}
for f in sorted(glob.glob(f'{R}/video/scene3d/{D}/*.py')):
    n = os.path.basename(f)[:-3]
    if only and n not in only: continue
    png = f'{O}/{n}.png'; jpg = f'{O}/{n}.jpg'; h5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
    if not draft and os.path.exists(jpg) and HS.get(n) == h5: print('있음', n); S.append(n); continue
    t = time.time(); r = subprocess.run([sys.executable, f], env=dict(os.environ, PYTHONPATH=H, N3_OUT=png, N3_DRAFT='1' if draft else '0', PYTHONDONTWRITEBYTECODE='1'), capture_output=True, text=True, timeout=900)
    if not os.path.exists(png) or os.path.getmtime(png) < t: bad.append(n); print('✗', n, (r.stderr or r.stdout)[-700:]); continue
    if not draft: Image.open(png).convert('RGB').save(jpg, quality=93); os.remove(png); HS[n] = h5; json.dump(HS, open(HP, 'w'), indent=1)
    S.append(n); print('ok', n, round(time.time() - t), '초', flush=True)
if S:
    k = 3; w, h = 600, 360; g = Image.new('RGB', (k * w, -(-len(S) // k) * h), 'white'); d = ImageDraw.Draw(g)
    for i, n in enumerate(S): p = f'{O}/{n}.png' if draft else f'{O}/{n}.jpg'; g.paste(Image.open(p).convert('RGB').resize((w, h)), (i % k * w, i // k * h)); d.text((i % k * w + 8, i // k * h + 6), n, fill=(200, 0, 0))
    q = '/tmp/n3d/sheet.jpg'; os.makedirs('/tmp/n3d', exist_ok=True); g.save(q, quality=88); print('시트', q)
sys.exit(1 if bad else 0)
