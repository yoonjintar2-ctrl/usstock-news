"""잘된 쇼츠 해부(12/13 발행인 참고 영상 '잘된 릴스 통째로 해부'에서 착안)
  python3 scripts/video/dissect.py <ref.mp4> [out_dir]
→ 컷 시각(화면 전환), 평균 컷 길이, 자막 띠가 바뀌는 시각(=자막 갈아끼우는 템포), 소리 '튀는' 지점(효과음·박자 후보),
  1.5초 간격 콘택트 시트 2장. 결과는 out_dir/dissect.json + sheet*.jpg — Claude 가 시트를 눈으로 읽어
  '컷마다 무엇을 보여 줬나·자막 문구·효과음 위치'를 표로 정리하고 우리 영상 템포 목표(docs/ANALYSIS.md '참고 영상')에 반영한다.
  * 음성 받아쓰기(위스퍼) 모델은 이 환경에서 내려받기가 막혀 있어 쓰지 않는다 — 자막은 시트로 읽는다."""
import os, sys, json, subprocess, re, glob
import numpy as np
from PIL import Image, ImageDraw

NOSHEET = '--nosheet' in sys.argv; sys.argv = [a for a in sys.argv if a != '--nosheet']
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/dissect'; os.makedirs(out, exist_ok=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
# 1) 컷
r = subprocess.run(['ffmpeg', '-i', src, '-vf', "scale=144:256,select='gt(scene,0.12)',metadata=print", '-f', 'null', '-'], capture_output=True, text=True)
cuts = [round(float(x), 2) for x in re.findall(r'pts_time:([0-9.]+)', r.stderr)]
cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.25]
# 2) 프레임(10fps 작은 크기)로 자막 띠 변화 — 화면 가운데·아래 띠의 차이가 크게 튀는 시각
fr = os.path.join(out, 'f'); os.makedirs(fr, exist_ok=True)
for f in glob.glob(fr + '/*.png'): os.remove(f)
subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=10,scale=90:160,format=gray', f'{fr}/%05d.png'], check=True)
fs = sorted(glob.glob(fr + '/*.png')); A = np.stack([np.asarray(Image.open(f), np.float32) for f in fs])
def band_changes(y0, y1, th=14):
    d = np.abs(np.diff(A[:, y0:y1], axis=0)).mean(axis=(1, 2)); t = []
    for i, v in enumerate(d):
        if v > th and (not t or (i + 1) / 10 - t[-1] > 0.3): t.append(round((i + 1) / 10, 1))
    return t
B = {f'{a:.2f}-{b:.2f}': band_changes(int(160 * a), int(160 * b)) for a, b in ((.55, .62), (.62, .70), (.66, .72), (.70, .78), (.78, .88))}
best = max(B, key=lambda k: len(B[k])); subs_mid = B[best]; subs_low = []
# 3) 소리 튀는 지점(효과음·박자 후보): 고역 대역 온셋
try:
    import librosa
    wav = os.path.join(out, 'a.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '22050', wav], check=True)
    y, sr = librosa.load(wav, sr=22050, mono=True)
    hp = librosa.effects.hpss(y)[1]
    on = librosa.onset.onset_detect(y=hp, sr=sr, units='time', backtrack=False, delta=0.25)
    onsets = [round(float(x), 2) for x in on]
    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0])
except Exception as e:
    print('소리 분석 실패:', e); onsets, tempo = [], None
# 4) 시트
step = 1.5; ts = [] if NOSHEET else np.arange(0, dur, step); ims = []
for t in ts:
    p = os.path.join(out, 'c.jpg'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', src, '-vframes', '1', '-vf', 'scale=216:384', p])
    im = Image.open(p).convert('RGB'); ImageDraw.Draw(im).text((4, 4), f'{t:.1f}s', fill='red'); ims.append(im)
for k in range(0, len(ims), 24):
    g = Image.new('RGB', (216 * 8, 384 * 3), 'white')
    for i, im in enumerate(ims[k:k + 24]): g.paste(im, (216 * (i % 8), 384 * (i // 8)))
    g.save(os.path.join(out, f'sheet{k // 24}.jpg'), quality=86)
res = dict(src=os.path.basename(src), dur=round(dur, 2), cuts=cuts, n_cuts=len(cuts), avg_shot=round(dur / (len(cuts) + 1), 2),
           sub_band=best, sub_changes=subs_mid, sub_tempo=round(dur / max(1, len(subs_mid)), 2),
           sound_hits=onsets, n_sound_hits=len(onsets), bgm_bpm=tempo)
# 우리 3D 영상이면 연출표(tl.json)에서 효과음 수·전환 종류도 같이 남긴다
try:
    import glob as _g
    tlp = sorted(_g.glob('/home/claude/pixel_kit/top_*/out/tl.json'), key=os.path.getmtime)[-1]
    tl = json.load(open(tlp)); here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, 'shorts'))
    if abs(tl['total'] - dur) < 1.5 and not re.search(r'summary', os.path.basename(src)):
        res['engine'] = '3d'; res['transitions'] = [s_['tr'] for s_ in tl['scenes'] if s_['tr']]
        res['n_sfx'] = tl.get('n_sfx')
except Exception: pass
json.dump(res, open(os.path.join(out, 'dissect.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if not isinstance(v, list)}, ensure_ascii=False), '\n시트:', sorted(glob.glob(out + '/sheet*.jpg')))
