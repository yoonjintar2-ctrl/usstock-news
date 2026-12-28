"""소곤수첩 매일 분석 재료. palja-stats.yml 이 세 시간마다 돌린다(공개 뒤 3·12·24·48시간 조회수를 맞춰 비교하려고).
조회수·좋아요는 실시간(Data API), 끝까지 본 비율·유입은 이틀쯤 늦다(Analytics API). 결과 data/palja_stats.json
python3 stats.py          → 모으기(Actions 에서만)
python3 stats.py show     → 표로 보기(어디서나)"""
import json, os, sys, datetime as dt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); OUT = os.path.join(R, 'data', 'palja_stats.json')
iso = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00')); now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)

def collect():
    import requests; sys.path.insert(0, os.path.join(R, 'scripts', 'video', 'wallst')); import yt_wallst as Y
    H, c = Y.auth(); D = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else dict(channel=[], videos={})
    ids = {x['id']: x['key'] for x in json.load(open(Y.LOG, encoding='utf-8')) if x['key'].startswith('palja')}; L = list(ids)[:50]
    for v in requests.get(Y.API + '/videos', headers=H, params=dict(part='snippet,status,statistics,contentDetails', id=','.join(L)), timeout=30).json()['items']:
        if v['status']['privacyStatus'] != 'public' and v['id'] not in D['videos']: continue
        s, cd = v['statistics'], v['contentDetails']; e = D['videos'].setdefault(v['id'], dict(key=ids[v['id']], log=[]))
        e.update(title=v['snippet']['title'], published=v['snippet']['publishedAt'], privacy=v['status']['privacyStatus'], duration=cd['duration'], limits=dict(rating=cd.get('contentRating'), region=cd.get('regionRestriction'), license=cd.get('licensedContent')))
        if e['privacy'] == 'public': e['log'].append([now.isoformat(), int(s.get('viewCount', 0)), int(s.get('likeCount', 0)), int(s.get('commentCount', 0))]); e['log'] = e['log'][-120:]
    D['channel'] = (D['channel'] + [[now.isoformat(), int(c['subs'] or 0)]])[-400:]; D['made'] = now.isoformat()
    A = 'https://youtubeanalytics.googleapis.com/v2/reports'; b = dict(ids='channel==MINE', startDate='2026-12-24', endDate=now.strftime('%F'))
    def q(**p):
        r = requests.get(A, headers=H, params={**b, **p}, timeout=30)
        if not r.ok: print('분석 실패', r.status_code, r.text[:160].replace('\n', ' ')); return []
        return r.json().get('rows') or []
    for r in q(metrics='views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained', dimensions='video', sort='-views', maxResults=50):
        if r[0] in D['videos']: D['videos'][r[0]]['late'] = dict(views=r[1], engaged=r[2], avg_sec=r[3], avg_pct=r[4], subs=r[5])
    for i, e in D['videos'].items():
        if e['log'] and e['log'][-1][1] >= 20 and (now - iso(e['published'])).days <= 14:
            e['source'] = q(metrics='views', dimensions='insightTrafficSourceType', filters=f'video=={i}', sort='-views')
            t = q(metrics='audienceWatchRatio', dimensions='elapsedVideoTimeRatio', filters=f'video=={i}')
            if t: e['curve'] = [round(x[1], 2) for x in t][::5]
    json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def at(e, h):                                               # 공개 h시간 때 조회수. 앞뒤 기록을 이어 어림하고, 기록이 멀면 없음(깃허브 예약이 몇 시간씩 늦는다)
    p = iso(e['published']); L = [(0., 0)] + [((iso(x[0]) - p).total_seconds() / 3600, x[1]) for x in e['log']]
    a = [x for x in L if x[0] <= h]; b = [x for x in L if x[0] >= h]; m = max(1.5, h * .15)
    if b and b[0][0] - h <= m / 3: return b[0][1]
    if not b: return a[-1][1] if h - a[-1][0] <= m / 3 else None
    if h - a[-1][0] > m and b[0][0] - h > m: return a[-1][1] if a[-1][0] and a[-1][1] == b[0][1] else None
    return round(a[-1][1] + (b[0][1] - a[-1][1]) * (h - a[-1][0]) / (b[0][0] - a[-1][0]))

def show():
    D = json.load(open(OUT, encoding='utf-8')); print('기록', D['made'], '구독', D['channel'][-1][1]); print('공개(한국) | 3h | 12h | 24h | 48h | 지금 | 좋아요 | 본 비율% | 쇼츠 피드 | 제목')
    for i, e in sorted(D['videos'].items(), key=lambda x: x[1]['published'], reverse=True):
        l = e['log'][-1] if e['log'] else [0, 0, 0, 0]; s = dict(e.get('source') or [])
        print(iso(e['published']).astimezone(dt.timezone(dt.timedelta(hours=9))).strftime('%m/%d %H:%M'), *['-' if at(e, h) is None else at(e, h) for h in (3, 12, 24, 48)], l[1], l[2], round(e.get('late', {}).get('avg_pct', 0)) or '-', s.get('SHORTS', '-'), e['title'][:34] + ('' if e['privacy'] == 'public' else ' (비공개)'), sep=' | ')
        if e.get('curve'): print('     남아 있는 비율(처음→끝):', e['curve'])
        if any(e['limits'].get(k) for k in ('rating', 'region')): print('     제한:', e['limits'])
show() if sys.argv[1:] == ['show'] else (collect(), show())
