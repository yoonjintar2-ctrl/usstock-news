"""내레이션 → 꿀꿀개미 v2 말하기 프레임(투명 배경 30fps). talk_render2.py 와 부르는 법이 같다.
python3 talk_pig.py 목소리.wav OUT 시작초 길이초 [가로=510] [샘플=8] [--resume]   · CUES=<json>[{t(전체 시각), kind(pigact 동작 이름), side}] · PIG_Q 털 밀도
지정 동작 사이에는 말에 맞춘 작은 손짓을 넣는다. 입은 늘 목소리를 따른다"""
import os, sys, json, math, wave
import numpy as np
os.environ.setdefault('ACT_LENS', '84'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pigact as A, pigfilm as F
wav, out = sys.argv[1], os.path.abspath(sys.argv[2]); t0, dur = float(sys.argv[3]), float(sys.argv[4]); g = lambda i, d: type(d)(sys.argv[i]) if len(sys.argv) > i and sys.argv[i][0] != '-' else d; W, SPP = g(5, 510), g(6, 8); os.makedirs(out, exist_ok=True)
w = wave.open(wav); sr, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype('f4').reshape(-1, ch).mean(1) / 32768; hop = sr // 30; n = len(x) // hop; env = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
ref = np.percentile(env[env > 1e-3], 92); op = np.clip((env / ref - .10) / .78, 0, 1) ** .8; sm = np.zeros(n); v = 0
for i, o in enumerate(op): v += (o - v) * (.72 if o > v else .42); sm[i] = v
talk = np.convolve(sm, np.ones(21) / 21, 'same'); pk = np.convolve(np.clip(sm - np.convolve(sm, np.ones(31) / 31, 'same'), 0, 1), np.ones(7) / 7, 'same'); at = lambda a, t: float(a[min(n - 1, max(0, int((t + t0) * 30)))])
cues = sorted([(max(0, c['t'] - t0), c['kind'], c.get('side', 1) < 0) for c in (json.load(open(os.environ['CUES'])) if os.environ.get('CUES') else []) if c['kind'] in A.ACT]); TR = []; SMALL = ['explain', 'beat', 'open', 'side', 'yes', 'point', 'side_l', 'shrug']; end = 0.; k = int(t0 * 7) % 8; r = np.random.default_rng(int(t0 * 100) + 3)
def fill(a, b):                                               # 빈 시간: 말하고 있으면 작은 손짓, 아니면 그냥 숨쉬기
    global k
    t = a + .15
    while b - t > 1.5:
        if at(talk, t + .3) > .10: s = SMALL[k % 8]; k += 1; TR.append((t, s, bool(r.integers(2)), .72)); t += min(A.ACT[s]['T'], 2.3) + r.uniform(.1, .5)
        else: t += .4
for t, s, m in cues: fill(end, t); TR.append((t, s, m, 1.)); end = t + A.ACT[s]['T']
fill(end, dur); print('동작', [(round(a, 2), b) for a, b, *_ in TR], flush=True)
extra = lambda t: dict(nod=-2.4 * at(talk, t) * (.5 + .5 * math.sin(t * 4.4)), lean=1.5 * at(talk, t) * math.sin(t * 2.3), brow=1.3 * at(pk, t), sq=.016 * at(sm, t), z=.010 * at(talk, t) * abs(math.sin(t * 3.1)))
fr = A.seq(dur, TR, seed=int(t0 * 10) + 1, loop=False, extra=extra); N = int(dur * 30); fr += [fr[-1]] * max(0, N - len(fr)); F.init(W, SPP, float(os.environ.get('PIG_Q', '.6')))
for i in range(N):
    t = i / 30; d = dict(fr[i]); o = at(sm, t); sp = at(talk, t) > .06; d['open'] = min(1, max(o * .95, d['open'] * (.25 if sp else 1))); d['smile'] = d['smile'] - .25 * o; cur = None
    for a, s, m, w_ in TR:
        if a <= t: cur = (s, t - a, m, w_)
    p = f'{out}/{i:05d}.png'; done = '--resume' in sys.argv and os.path.exists(p) and os.path.getsize(p) > 1000; F.Q.pose(d, dt=1 / 30)
    if cur and cur[3] == 1. and cur[1] < A.ACT[cur[0]]['T']: F.props(cur[0], cur[1])
    else: F.props('idle', 0)
    if not done: F.Q.shot(p)
    if i % 15 == 0: print(i, '/', N, flush=True)
print('done', N)
