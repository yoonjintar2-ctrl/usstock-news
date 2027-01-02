"""성우 발음 점검: python3 voicecheck.py 작업.json 음성폴더 [--pick 결과폴더]   (처음 한 번 `voicecheck.py setup`)
한국어 음성 인식기로 받아 적어 대본과 '소리'로 비교한다. id 가 X__1, X__2 … 이면 여러 번 읽은 것이라 가장 또렷한 것을 고른다.
오류 0.00 완벽 · 0.10 이하 통과 · 그 이상은 문장을 고쳐 쓴다(목소리 설정을 바꾸는 것보다 효과가 크다, 2026-12-25 실험: 0.26 → 0.08)."""
import sys, os, re, json, glob, wave, subprocess, shutil
D = '/home/claude/asr/'; M = 'sherpa-onnx-zipformer-korean-2024-06-24'
def setup():
    subprocess.run('pip install -q sherpa-onnx scipy numpy --break-system-packages', shell=True); os.makedirs(D, exist_ok=True)
    if not os.path.exists(D + M): subprocess.run(f'curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{M}.tar.bz2 | tar xj -C {D}', shell=True, check=True)
if sys.argv[1:] == ['setup']: setup(); print('인식기', os.path.exists(D + M)); sys.exit()
import numpy as np
from scipy.signal import resample_poly
_R = None
def rec():
    global _R
    if _R is None:
        import sherpa_onnx; p = D + M + '/'
        _R = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=p + 'encoder-epoch-99-avg-1.int8.onnx', decoder=p + 'decoder-epoch-99-avg-1.onnx', joiner=p + 'joiner-epoch-99-avg-1.int8.onnx', tokens=p + 'tokens.txt', num_threads=1)
    return _R
def load(f):
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype('f') / 32768, w.getframerate()
def hear(f):
    x, sr = load(f); x = resample_poly(x, 16000, sr).astype('f'); s = rec().create_stream(); s.accept_waveform(16000, np.r_[np.zeros(4000, 'f'), x, np.zeros(6000, 'f')]); rec().decode_stream(s); return s.result.text
SI = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구']
def sino(n):
    o = ''
    for u, k in ((10000, '만'), (1000, '천'), (100, '백'), (10, '십'), (1, '')):
        d, n = divmod(n, u)
        if d: o += ('' if d == 1 and k else sino(d) if d > 9 else SI[d]) + k
    return o or '영'
CH = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JO = ['', *'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ']; JU = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
LAX = dict(zip('ㄲㄸㅃㅆㅉ', 'ㄱㄷㅂㅅㅈ')); VE = {'ㅐ': 'ㅔ', 'ㅒ': 'ㅔ', 'ㅖ': 'ㅔ', 'ㅙ': 'ㅔ', 'ㅚ': 'ㅔ', 'ㅞ': 'ㅔ', 'ㅢ': 'ㅣ'}; DB = {'ㄳ': 'ㄱㅅ', 'ㄵ': 'ㄴㅈ', 'ㄶ': 'ㄴㅎ', 'ㄺ': 'ㄹㄱ', 'ㄻ': 'ㄹㅁ', 'ㄼ': 'ㄹㅂ', 'ㄽ': 'ㄹㅅ', 'ㄾ': 'ㄹㅌ', 'ㄿ': 'ㄹㅍ', 'ㅀ': 'ㄹㅎ', 'ㅄ': 'ㅂㅅ'}
END = {**{c: 'ㄱ' for c in 'ㄱㄲㅋ'}, **{c: 'ㄷ' for c in 'ㄷㅌㅅㅆㅈㅊㅎ'}, **{c: 'ㅂ' for c in 'ㅂㅍ'}}
def sound(s):
    """글자 → 대강의 소리(연음, 받침 대표음, 비음화, 거센소리). 된소리/예사소리 표기 차이와 ㅐ/ㅔ 는 같은 것으로 본다"""
    s = re.sub(r'(\d)\s*(시|명|개|살|번|마리|가지)(?!간|월)', lambda m: ['영', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉'][int(m[1])] + m[2], s); s = re.sub(r'\d+', lambda m: ''.join(SI[int(c)] for c in m[0]) if m[0] in ('119', '112') else sino(int(m[0])), s); s = re.sub('[^가-힣]', '', s); L = []
    for c in s: k = ord(c) - 44032; L.append([CH[k // 588], JU[k % 588 // 28], JO[k % 28]])
    for i, a in enumerate(L):
        j = a[2]; b = L[i + 1] if i + 1 < len(L) else None; j = DB.get(j, j)
        if b and b[0] == 'ㅇ' and j and j[-1] != 'ㅇ': b[0] = '' if j[-1] == 'ㅎ' else j[-1]; j = j[:-1]; b[0] = b[0] or 'ㅇ'
        elif b and b[0] == 'ㅎ' and j and j[-1] in 'ㄱㄷㅂㅈㅅ': b[0] = {'ㄱ': 'ㅋ', 'ㄷ': 'ㅌ', 'ㅂ': 'ㅍ', 'ㅈ': 'ㅊ', 'ㅅ': 'ㅌ'}[j[-1]]; j = j[:-1]
        elif b and j and j[-1] == 'ㅎ' and b[0] in 'ㄱㄷㅈ': b[0] = {'ㄱ': 'ㅋ', 'ㄷ': 'ㅌ', 'ㅈ': 'ㅊ'}[b[0]]; j = j[:-1]
        j = j[:1]; j = END.get(j, j)
        if b and b[0] in 'ㄴㅁ' and j in ('ㄱ', 'ㄷ', 'ㅂ'): j = {'ㄱ': 'ㅇ', 'ㄷ': 'ㄴ', 'ㅂ': 'ㅁ'}[j]
        a[2] = j
    return ''.join(LAX.get(a[0], a[0]).replace('ㅇ', '') + VE.get(a[1], a[1]) + a[2] for a in L)
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
def pitch(f):
    """(가운데 높이, 끝 0.25초 높이 비율)"""
    x, sr = load(f); P = []
    for k in range(0, len(x) - 1024, 480):
        s = x[k:k + 1024]
        if np.sqrt((s * s).mean()) < .03: continue
        s = s - s.mean(); a = np.correlate(s, s, 'full')[1023:]; lo, hi = int(sr / 600), int(sr / 120); p = lo + int(np.argmax(a[lo:hi]))
        if a[p] > .45 * a[0]: P.append(sr / p)
    return (float(np.median(P)), float(np.median(P[-10:]) / np.median(P))) if len(P) > 12 else (0., 1.)
def main():
    J = json.load(open(sys.argv[1], encoding='utf-8')); V = sys.argv[2]; pick = sys.argv[sys.argv.index('--pick') + 1] if '--pick' in sys.argv else None; G = {}
    for it in J['items']:
        f = f"{V}/{it['id']}.wav"; t = hear(f); a, b = sound(it['text']), sound(t); m, e = pitch(f); G.setdefault(it['id'].split('__')[0], []).append((lev(a, b) / max(1, len(a)), t, it, f, m, e))
    V0 = lambda it: it.get('tc', {}).get('voice'); MD = {v: float(np.median([g[4] for l in G.values() for g in l if g[4] and V0(g[2]) == v] or [200])) for v in {V0(it) for it in J['items']}}; med = MD.get(None) or list(MD.values())[0]; bad = 0; tot = []
    if pick: os.makedirs(pick, exist_ok=True)
    for k, l in G.items():
        med = MD[V0(l[0][2])]
        q = lambda g: g[0] + .25 * abs(np.log((g[4] or med) / med)) + (.05 if g[5] > 1.12 and '?' not in g[2]['text'] else 0); l.sort(key=q); e, t, it, f, m, en = l[0]; tot.append(e); no = e > .10; bad += no
        if pick: shutil.copy(f, f'{pick}/{k}.wav')
        w = ([f'높이 {m / med:.2f}배'] if m and abs(np.log(m / med)) > .28 else []) + (['끝이 올라감'] if en > 1.12 and '?' not in it['text'] else [])
        if no or w: print('✗' if no else '△', k, f'{e:.2f}', it['text'].rstrip(' ,'), '⇒', t, ' '.join(w))
    print(f'줄 {len(G)} · 평균 {np.mean(tot):.3f} · 고쳐야 할 줄 {bad} · 가운데 높이 {med:.0f}Hz')
if __name__ == '__main__': main()
