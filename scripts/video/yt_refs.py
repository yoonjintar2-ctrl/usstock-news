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
        pub = dt.datetime.fromisoformat(sn['publishedAt'].replace('Z', '+00:00')); age = max(0.5, (now - pub).total_seconds() / 86400)
        views = int(st.get('viewCount', 0)); subs = ch.get(sn['channelId'], 0); vpd = views / age; br = views / max(subs, 300)
        rows.append(dict(id=v['id'], url=f"https://www.youtube.com/shorts/{v['id']}", title=sn['title'], channel=sn['channelTitle'], subs=subs,
                         views=views, likes=int(st.get('likeCount', 0)), comments=int(st.get('commentCount', 0)), sec=sec,
                         published_kst=pub.astimezone(KST).strftime('%Y-%m-%d %H:%M'), hour=pub.astimezone(KST).hour, weekday='월화수목금토일'[pub.astimezone(KST).weekday()],
                         views_per_day=round(vpd), breakout=round(br, 2), score=round(math.log10(vpd + 1) * math.log10(br * 10 + 1), 3),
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
    for r in top[:10]: print(f"  {r['score']:.2f} {r['views']:>8,}회 구독 {r['subs']:>7,} {r['sec']:>3}초 {r['published_kst']} | {r['title'][:50]}")
    print(json.dumps(pat, ensure_ascii=False))

if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
