"""잘된 미국주식 쇼츠 찾기(12/13 발행인: '참고 영상은 네가 잘된 미국주식 쇼츠를 찾아 분석해')
YouTube Data API(search·videos·channels, 읽기 권한)만 쓴다 — 영상 파일은 내려받지 않는다.

python3 scripts/video/yt_refs.py [일수=14]
→ data/ref_shorts.json  {"made", "days", "videos": [{id,url,title,channel,subs,views,likes,comments,sec,published_kst,hour,weekday,
                          views_per_day, breakout(=조회수/구독자), score, title_feats}], "patterns": {...}}
score = 하루 조회수 × 구독자 대비 터짐 정도(작은 채널이 크게 터진 영상이 위로 — 채널 덩치 효과 빼기)
"""
import datetime as dt, json, math, os, re, sys
import requests
sys.path.insert(0, os.path.dirname(__file__))
from yt_stats import token, API

ROOT = os.path.join(os.path.dirname(__file__), '..', '..'); OUT = os.path.join(ROOT, 'data', 'ref_shorts.json')
Q = ['미국주식', '미장', '나스닥', '미국주식 쇼츠', '엔비디아 주가', '테슬라 주가', '반도체 주식', '샌디스크', '마이크론 주가', '메모리 반도체']
KST = dt.timezone(dt.timedelta(hours=9))
FIN = r'주식|주가|미장(?!재)|미국장|나스닥|엔비디아|테슬라|반도체|하이닉스|삼성전자|마이크론|샌디스크|증시|ETF|S&P|금리|연준|브로드컴|팔란티어|실적|코스피|수혜주|메모리 ?(?:값|가격|회사|업체|주|반도체|슈퍼)'

def iso_sec(d):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d or '')
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
def feats(t):
    return dict(has_number=bool(re.search(r'\d', t)), has_pct=('%' in t), question=('?' in t), exclaim=('!' in t),
                ticker=bool(re.search(r'\b[A-Z]{2,5}\b', t)), len=len(t), hashtags=len(re.findall(r'#\S+', t)),
                date=bool(re.search(r'\d{1,2}/\d{1,2}|\d+월', t)))

def main(days=14):
    tok, _ = token(); H = {'Authorization': f'Bearer {tok}'}
    since = (dt.datetime.utcnow() - dt.timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%SZ')
    ids = {}
    for q in Q:
        r = requests.get(f'{API}/search', headers=H, params=dict(part='id', q=q + ' #shorts', type='video', videoDuration='short', order='viewCount',
                         publishedAfter=since, regionCode='KR', relevanceLanguage='ko', maxResults=25), timeout=60)
        if r.status_code != 200: print('검색 실패', q, r.status_code, r.text[:150]); continue
        for it in r.json().get('items', []): ids.setdefault(it['id']['videoId'], q)
    vids = []
    L = list(ids)
    for i in range(0, len(L), 50):
        j = requests.get(f'{API}/videos', headers=H, params=dict(part='snippet,statistics,contentDetails', id=','.join(L[i:i + 50])), timeout=60).json()
        vids += j.get('items', [])
    ch = {}
    cids = list({v['snippet']['channelId'] for v in vids})
    for i in range(0, len(cids), 50):
        j = requests.get(f'{API}/channels', headers=H, params=dict(part='statistics', id=','.join(cids[i:i + 50])), timeout=60).json()
        for c in j.get('items', []): ch[c['id']] = int(c['statistics'].get('subscriberCount', 0) or 0)
    now = dt.datetime.now(dt.timezone.utc); rows = []
    for v in vids:
        sn, st = v['snippet'], v.get('statistics', {}); sec = iso_sec(v['contentDetails'].get('duration'))
        if sec == 0 or sec > 180: continue
        if not re.search('[가-힣]', sn['title']): continue                                   # 한국어 영상만
        if not re.search(FIN, sn['title'] + ' ' + sn.get('description', '')[:300], re.I): continue  # 주식·반도체 이야기만
        if int(st.get('viewCount', 0)) < 5000: continue
        pub = dt.datetime.fromisoformat(sn['publishedAt'].replace('Z', '+00:00')); age = max(0.5, (now - pub).total_seconds() / 86400)
        views = int(st.get('viewCount', 0)); subs = ch.get(sn['channelId'], 0); vpd = views / age; br = views / max(subs, 300)
        rows.append(dict(id=v['id'], url=f"https://www.youtube.com/shorts/{v['id']}", title=sn['title'], channel=sn['channelTitle'], subs=subs,
                         views=views, likes=int(st.get('likeCount', 0)), comments=int(st.get('commentCount', 0)), sec=sec,
                         published_kst=pub.astimezone(KST).strftime('%Y-%m-%d %H:%M'), hour=pub.astimezone(KST).hour, weekday='월화수목금토일'[pub.astimezone(KST).weekday()],
                         views_per_day=round(vpd), breakout=round(br, 2), score=round(math.log10(vpd + 1) * (1 + 0.5 * math.log10(br + 1)), 3),
                         query=ids[v['id']], title_feats=feats(sn['title'])))
    rows.sort(key=lambda r: -r['score']); top = rows[:40]
    def share(k, rs): return round(sum(1 for r in rs if r['title_feats'][k]) / max(1, len(rs)), 2)
    pat = {'n_candidates': len(rows), 'top20_avg_sec': round(sum(r['sec'] for r in top[:20]) / max(1, len(top[:20])), 1),
           'top20_hours_kst': sorted([r['hour'] for r in top[:20]]),
           'title_with_number': [share('has_number', top[:20]), share('has_number', rows[-20:])],
           'title_question': [share('question', top[:20]), share('question', rows[-20:])],
           'title_ticker': [share('ticker', top[:20]), share('ticker', rows[-20:])],
           'note': '[위 20개 비율, 아래 20개 비율] — 잘된 쪽에서 더 많이 쓰는 제목 요소'}
    json.dump(dict(made=now.astimezone(KST).strftime('%Y-%m-%d %H:%M'), days=days, videos=top, patterns=pat), open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('후보', len(rows), '· 상위 10:')
    for r in top[:10]: print(f"  점수 {r['score']:.2f} · 조회 {r['views']:,} · 구독 {r['subs']:,} · {r['sec']}초 · {r['published_kst']} | {r['title'][:50]}")
    # 상위 12개 썸네일(=첫인상) 시트 — 영상 파일은 받지 않고 API 가 주는 썸네일만
    try:
        from PIL import Image, ImageDraw; import io
        ims = []
        for r in top[:12]:
            b = requests.get(f"https://i.ytimg.com/vi/{r['id']}/hq720.jpg", timeout=30)
            if b.status_code != 200: b = requests.get(f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg", timeout=30)
            im = Image.open(io.BytesIO(b.content)).convert('RGB'); im.thumbnail((360, 360)); c = Image.new('RGB', (360, 400), 'white'); c.paste(im, (0, 0))
            ImageDraw.Draw(c).text((4, 365), f"{r['views']:,} / sub {r['subs']:,} / {r['sec']}s", fill='black'); ims.append(c)
        g = Image.new('RGB', (360 * 4, 400 * 3), 'white')
        for i, im in enumerate(ims): g.paste(im, (360 * (i % 4), 400 * (i // 4)))
        g.save(os.path.join(ROOT, 'data', 'ref_thumbs.jpg'), quality=80); print('썸네일 시트 data/ref_thumbs.jpg')
    except Exception as e: print('썸네일 시트 실패', e)
    print(json.dumps(pat, ensure_ascii=False))

if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
