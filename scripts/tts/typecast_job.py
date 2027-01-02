"""타입캐스트 API로 TTS 작업 파일(tts/typecast/*.json, 예전 맥 qtts 형식 그대로)을 음성으로 만든다. 맥 필요 없음.

python3 scripts/tts/typecast_job.py voices                 → tts/typecast_voices.json (목소리 목록)
python3 scripts/tts/typecast_job.py run <job.json> [...]   → out/<name>/<id>.wav + out/<name>.zip

환경 변수: TYPECAST_API_KEY(깃허브 시크릿), TC_VOICE(기본: 목록에서 이름이 '한영'인 목소리), TC_MODEL(기본 ssfm-v30)
작업 파일의 "tc" 칸으로 목소리·감정·속도를 바꿀 수 있다: {"voice": "...", "emotion": "normal", "tempo": 1.0}
"""
import io, json, os, re, sys, time, wave, zipfile
import requests

API = 'https://api.typecast.ai'
H = {'X-API-KEY': os.environ.get('TYPECAST_API_KEY', '')}
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
VOICES = os.path.join(ROOT, 'tts', 'typecast_voices.json')
NAME = os.environ.get('TC_VOICE_NAME', '한영')


def voices():
    for ver in ('v3', 'v2', 'v1'):
        r = requests.get(API + f'/{ver}/voices', headers=H, timeout=60)
        print(ver, r.status_code)
        if r.status_code == 200: break
    r.raise_for_status()
    data = r.json()
    if isinstance(data, dict):
        data = data.get('voices') or data.get('result') or data.get('data') or data
    json.dump(data, open(VOICES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    hits = [v for v in data if NAME in json.dumps(v, ensure_ascii=False)]
    print(f'목소리 {len(data)}개, "{NAME}" 일치 {len(hits)}개')
    for v in hits[:5]:
        print(json.dumps(v, ensure_ascii=False)[:400])
    return data


def pick_voice():
    if os.environ.get('TC_VOICE'):
        return os.environ['TC_VOICE'], None
    data = json.load(open(VOICES, encoding='utf-8')) if os.path.exists(VOICES) else voices()
    for v in data:
        nm = v.get('voice_name') or v.get('name') or ''
        if isinstance(nm, dict): nm = nm.get('kor') or nm.get('eng') or ''
        if nm == NAME or nm.startswith(NAME):
            models = [m.get('version') or m.get('name') or m for m in v.get('models', [])] if isinstance(v.get('models'), list) else []
            return v.get('voice_id') or v.get('id'), models
    sys.exit(f'목소리 "{NAME}"를 찾지 못함 — tts/typecast_voices.json 확인')


# 11/28: 'S&P' 를 'SLP'처럼 읽음 → 영문 약어는 한글 발음으로 바꿔서 보낸다
_WORDS = {'S&P': '에스앤피', 'VIX': '빅스', 'NASDAQ': '나스닥', 'NYSE': '뉴욕증권거래소', 'IPO': '아이피오'}
_LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',
    ['에이','비','씨','디','이','에프','지','에이치','아이','제이','케이','엘','엠','엔','오','피','큐','알','에스','티','유','브이','더블유','엑스','와이','지']))
_HOUR = ['영', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉', '열', '열한', '열두', '열세', '열네', '열다섯', '열여섯', '열일곱', '열여덟', '열아홉', '스무', '스물한', '스물두', '스물세', '스물네']
_SINO = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구']
def _sino(n):
    t, o = divmod(n, 10)
    return ((_SINO[t] if t > 1 else '') + ('십' if t else '') + _SINO[o]) or '영'
def say_time(t):
    """12/4 발행인: '10시 반'을 '십 시 반'으로 읽음 → 시각의 '시'는 고유어(열 시), 분은 한자어."""
    def hm(m):
        h, mi = int(m.group(1)), int(m.group(2))
        if h > 24: return m.group(0)
        pre = m.string[max(0, m.start() - 6):m.start()]
        if 13 <= h <= 23:   # 24시간제 → '오후 여섯 시'(앞에 이미 오후·밤·저녁이 있으면 그대로)
            h -= 12
            if not re.search(r'(오후|밤|저녁|낮)\s*$', pre): return f"오후 {_HOUR[h]} 시" + ('' if mi == 0 else ' 반' if mi == 30 else f" {_sino(mi)} 분")
        return f"{_HOUR[h]} 시" + ('' if mi == 0 else ' 반' if mi == 30 else f" {_sino(mi)} 분")
    t = re.sub(r'(?<![\d.])(\d{1,2}):(\d{2})(?!\d)', hm, t)           # 10:30
    t = re.sub(r'(?<![\d.])(\d{1,2})\s*시\s*(\d{1,2})\s*분', hm, t)   # 15시 05분
    t = re.sub(r'(?<![\d.])(\d{1,2})\s*시(?!간|즌|장|가|총|리즈)', lambda m: hm(re.match(r'(\d+)()', m.group(1) + '') and type('M', (), {'group': lambda self, i: [m.group(0), m.group(1), '00'][i], 'string': m.string, 'start': lambda self: m.start()})()) if int(m.group(1)) <= 24 else m.group(0), t)   # 10시 / 18시 → 오후 여섯 시
    return t

_SD = {'일': 1, '이': 2, '삼': 3, '사': 4, '오': 5, '육': 6, '칠': 7, '팔': 8, '구': 9}
def _sino_val(w):
    """'십일' → 11, '이십삼' → 23, '육' → 6. 시각(1~24)이 아니면 None."""
    m = re.fullmatch(r'(?:([이])?(십))?([일이삼사오육칠팔구])?', w)
    if not m or not w: return None
    v = (2 if m.group(1) else 1) * 10 * (1 if m.group(2) else 0) + (_SD[m.group(3)] if m.group(3) else 0)
    return v if 1 <= v <= 24 else None

def say_hangul_time(t):
    """12/7 발행인: 대본이 이미 '오후 육시'·'오전 십일시'처럼 한자어로 써 온 시각도 고유어로(여섯 시·열한 시).
    '일시적'·'동시'·'시장' 같은 말을 건드리지 않게, 앞에 시간대 말(오전·오후·밤·새벽·아침·저녁·낮·한국 시간·미국 시간·동부 시간)이 있거나
    뒤에 반·정각·부터·까지·쯤·경·N분 이 붙은 경우만 바꾼다."""
    NUM = r'((?:이)?십(?:[일이삼사])?|[일이삼사오육칠팔구])'
    ctx = r'(오전|오후|밤|새벽|아침|저녁|낮|시간|정오)'
    def rep(m):
        v = _sino_val(m.group(2))
        return m.group(0) if v is None else f"{m.group(1)}{_HOUR[v]} 시"
    t = re.sub(ctx + r'\s*' + NUM + r'\s*시(?![간장즌작작점])', lambda m: m.group(1) + ' ' + rep(re.match(r'()(.*)', m.group(2))).strip() if _sino_val(m.group(2)) else m.group(0), t)
    t = re.sub(r'(^|[\s(])' + NUM + r'\s*시(?=\s*(반|정각|부터|까지|쯤|경|에|\s*[일이삼사오육칠팔구십]+\s*분))', rep, t)
    # 시간 길이도 고유어: '이십삼시간'·'23시간' → '스물세 시간'
    t = re.sub(r'(^|[\s(])' + NUM + r'\s*시간', lambda m: (m.group(1) + _HOUR[_sino_val(m.group(2))] + ' 시간') if _sino_val(m.group(2)) else m.group(0), t)
    t = re.sub(r'(?<![\d.])(\d{1,2})\s*시간', lambda m: (_HOUR[int(m.group(1))] + ' 시간') if 1 <= int(m.group(1)) <= 24 else m.group(0), t)
    return t

# 12/11 발행인: '새 공장 사곳'처럼 고유어로 세야 할 단위를 한자어로 읽음 → 네 곳
_COUNTER = r'(곳|군데|가지|명|마리|개(?!월|국|년|사|발|선|인|장|정|편|최|막|표|혁|방)|번째|차례)'
def say_counter(t):
    NUM = r'((?:이)?십(?:[일이삼사오육칠팔구])?|[일이삼사오육칠팔구])'
    t = re.sub(r'(^|[\s(])' + NUM + r'\s*' + _COUNTER, lambda m: (m.group(1) + _HOUR[_sino_val(m.group(2))] + ' ' + m.group(3)) if _sino_val(m.group(2)) else m.group(0), t)
    t = re.sub(r'(?<![\d.,])(\d{1,2})\s*' + _COUNTER, lambda m: (_HOUR[int(m.group(1))] + ' ' + m.group(2)) if 1 <= int(m.group(1)) <= 24 else m.group(0), t)
    return t.replace('한 번째', '첫 번째')

def say_en(t):
    t = say_time(t)
    t = say_hangul_time(t)
    t = say_counter(t)
    for k, v in _WORDS.items(): t = t.replace(k, v)
    t = t.replace('&', ' 앤 ')
    t = re.sub(r'\s*\([A-Z]{1,5}\)', '', t)   # '엔비디아(NVDA)' 괄호 티커는 읽지 않음
    # 남은 대문자 약어(2~5자, 예 FOMC·CPI·AI·ETF)는 한 글자씩 읽는다
    return re.sub(r'(?<![A-Za-z])[A-Z]{2,5}(?![A-Za-z])', lambda m: ''.join(_LET[c] for c in m.group(0)), t)

def clean(t):
    t = re.sub(r'\s*,\s*$', '', t.strip())   # 예전 맥 TTS용 ' ,' 꼬리 제거
    return say_en(t)


def tts(text, vid, model, emo='normal', tempo=1.0, fmt='wav', prev=None, nxt=None, seed=None, inten=1.0):
    body = {'voice_id': vid, 'text': text, 'model': model, 'language': 'kor',
            'prompt': dict(emotion_type='smart', **({'previous_text': prev[-1500:]} if prev else {}), **({'next_text': nxt[:1500]} if nxt else {})) if emo == 'smart' else {'emotion_type': 'preset', 'emotion_preset': emo, 'emotion_intensity': inten},
            'output': {'volume': 100, 'audio_pitch': 0, 'audio_tempo': tempo, 'audio_format': fmt}}
    if seed is not None: body['seed'] = int(seed)
    for k in range(5):
        r = requests.post(API + '/v1/text-to-speech', headers={**H, 'Content-Type': 'application/json'}, json=body, timeout=120)
        if r.status_code == 200 and len(r.content) > 2000:
            return r.content
        if r.status_code in (400, 401, 402, 403):
            sys.exit(f'타입캐스트 오류 {r.status_code}: {r.text[:300]}')
        time.sleep(3 * (k + 1))
    sys.exit(f'타입캐스트 실패 {r.status_code}: {r.text[:300]}')


def to24k(data):
    """타입캐스트 wav(44.1kHz)를 예전 맥 TTS와 같은 24kHz 모노 16비트로 바꾼다.
    11/27 사고: 영상 파이프라인(narr_prep·prep_sum)이 24kHz 를 가정해 44.1kHz 를 그대로 넣자 1.84배 느리고 낮은 '괴물 목소리'가 됐다."""
    import numpy as np
    from scipy.signal import resample_poly
    w = wave.open(io.BytesIO(data)); sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
    x = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[sw]).astype(np.float32)
    x = x / (32768.0 if sw == 2 else 2147483648.0)
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    if sr != 24000:
        from math import gcd
        g = gcd(24000, sr); x = resample_poly(x, 24000 // g, sr // g)
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    b = io.BytesIO(); o = wave.open(b, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(24000); o.writeframes(y.tobytes()); o.close()
    return b.getvalue()


def run(job):
    J = json.load(open(job, encoding='utf-8'))
    name = J['name']; tc = J.get('tc', {})
    vid, models = pick_voice()
    vid = tc.get('voice', vid)
    model = os.environ.get('TC_MODEL') or tc.get('model') or ('ssfm-v31' if 'ssfm-v31' in (models or []) else 'ssfm-v30')
    od = os.path.join(ROOT, 'out', name); os.makedirs(od, exist_ok=True)
    chars = 0
    for it in J['items']:
        t = clean(it['text']); chars += len(t)
        p = os.path.join(od, it['id'] + '.wav')
        if not os.path.exists(p):
            q = {**tc, **it.get('tc', {})}; open(p, 'wb').write(to24k(tts(t, it.get('tc', {}).get('voice', vid), model, q.get('emotion', 'normal'), q.get('tempo', 1.0), prev=it.get('prev'), nxt=it.get('next'), seed=q.get('seed'), inten=q.get('intensity', 1.0))))
        print(f'{name}/{it["id"]} ok', flush=True)
    open(os.path.join(od, 'DONE'), 'w').write(time.strftime('%H:%M:%S'))
    zp = os.path.join(ROOT, 'out', name + '.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(od)):
            if f.endswith('.wav'): z.write(os.path.join(od, f), f)
    print(f'완료 {name}: {len(J["items"])}줄, {chars}자, 목소리 {vid}, 모델 {model}')


if __name__ == '__main__':
    if sys.argv[1] == 'voices':
        voices()
    else:
        for j in sys.argv[2:]:
            run(j)
