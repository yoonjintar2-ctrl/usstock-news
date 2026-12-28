"""샌디스크 올인 조회수 시간 기록 (12/29, 소곤수첩 stats.py 방식) — 공개 뒤 '같은 시간'끼리 비교하려고 세 시간마다 쌓는다.
python3 yt_log.py        → 모으기(Actions 에서만, 읽기 전용) → data/yt_log.json
python3 yt_log.py show   → 표(3·12·24·48시간, ⚠ 날 표시, 종류별 중앙값)"""
import json, os, sys, statistics as st, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); OUT = os.path.join(R, 'data', 'yt_log.json')
now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0); iso = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00')); KST = dt.timezone(dt.timedelta(hours=9))

def collect():
    import yt_stats as Y, requests
    tok, _ = Y.token(); H = {'Authorization': f'Bearer {tok}'}; D = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else dict(channel=[], videos={})
    ch = Y.get(f'{Y.API}/channels', H, part='contentDetails,statistics', mine='true')['items'][0]
    D['channel'] = (D['channel'] + [[now.isoformat(), int(ch['statistics'].get('subscriberCount', 0))]])[-400:]
    it = Y.get(f'{Y.API}/playlistItems', H, part='contentDetails', playlistId=ch['contentDetails']['relatedPlaylists']['uploads'], maxResults=40)['items']
    for v in Y.get(f'{Y.API}/videos', H, part='snippet,status,statistics,contentDetails', id=','.join(x['contentDetails']['videoId'] for x in it))['items']:
        if v['status']['privacyStatus'] != 'public': continue
        s = v['statistics']; e = D['videos'].setdefault(v['id'], dict(log=[])); e.update(title=v['snippet']['title'], published=v['snippet']['publishedAt'], kind=Y.kind_of(v['snippet']['title']), duration=v['contentDetails']['duration'])
        if (now - iso(e['published'])).days <= 10: e['log'] = (e['log'] + [[now.isoformat(), int(s.get('viewCount', 0)), int(s.get('likeCount', 0)), int(s.get('commentCount', 0))]])[-90:]
    r = requests.get(Y.YTA, headers=H, params=dict(ids='channel==MINE', startDate=(now - dt.timedelta(days=21)).strftime('%F'), endDate=now.strftime('%F'), metrics='views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained', dimensions='video', sort='-views', maxResults=60), timeout=30)
    if r.ok:
        for a in r.json().get('rows') or []:
            if a[0] in D['videos']: D['videos'][a[0]]['late'] = dict(views=a[1], engaged=a[2], avg_sec=a[3], avg_pct=a[4], subs=a[5])
    else: print('분석 실패', r.status_code, r.text[:160])
    D['made'] = now.isoformat(); json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def at(e, h):
    """공개 h시간 때 조회수. 앞뒤 기록을 이어 어림하고, 기록이 너무 멀면 없음(None)"""
    p = iso(e['published']); L = [(0., 0)] + [((iso(x[0]) - p).total_seconds() / 3600, x[1]) for x in e['log']]
    a = [x for x in L if x[0] <= h]; b = [x for x in L if x[0] >= h]
    if not b or not a: return None
    a, b = a[-1], b[0]
    if b[0] - a[0] > max(5, h * .35): return None
    return b[1] if b[0] == a[0] else round(a[1] + (b[1] - a[1]) * (h - a[0]) / (b[0] - a[0]))

def show():
    D = json.load(open(OUT, encoding='utf-8')); print('기록', D['made'], '구독', D['channel'][-1][1]); print('공개(한국) | 종류 | 3h | 12h | 24h | 48h | 지금 | 유효% | 본 비율% | 구독 | 제목')
    by = {}
    for i, e in sorted(D['videos'].items(), key=lambda x: x[1]['published'], reverse=True):
        if not e['log']: continue
        l = e['late'] if 'late' in e else {}; V = [at(e, h) for h in (3, 12, 24, 48)]
        for h, v in zip((3, 12, 24, 48), V):
            if v is not None: by.setdefault((e['kind'], h), []).append(v)
        print(iso(e['published']).astimezone(KST).strftime('%m/%d %H:%M'), e['kind'], *['-' if v is None else v for v in V], e['log'][-1][1], round(100 * l['engaged'] / l['views']) if l.get('views') else '-', round(l['avg_pct']) if l.get('views') else '-', l.get('subs', '-'), e['title'][:36], sep=' | ')
    for (k, h), v in sorted(by.items()): print(f'중앙값 {k} {h}h: {st.median(v):.0f}회 ({len(v)}편)')
if __name__ == '__main__': show() if sys.argv[1:] == ['show'] else (collect(), show())
