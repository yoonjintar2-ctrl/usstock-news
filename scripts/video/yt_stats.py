"""유튜브 채널 '샌디스크 올인' 영상별 성적 + 어제 요약 댓글 요지 재료 (12/3 발행인 D안).

필요 권한(리프레시 토큰을 만들 때 함께 승인): youtube.upload + youtube.readonly + yt-analytics.readonly
시크릿: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (yt-upload 와 같은 것)

python3 scripts/video/yt_stats.py [일수=14]
→ data/yt_stats.json  {"made": ..., "range": [시작, 끝], "videos": [{id,title,published,kind,views,avg_pct,avg_sec,subs,likes,comments}], "comments": {id: [댓글 원문…]}}
   (댓글 원문은 Actions 안에서만 쓰고, 사이트에 내보내지 않는다 — comment_pick 은 뜻만 한 줄로 남긴다)
권한이 없으면 무엇이 빠졌는지 한 줄로 말하고 exit 2.
"""
import datetime as dt
import json
import os
import sys

import requests

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
OUT = os.path.join(ROOT, 'data', 'yt_stats.json')
API = 'https://www.googleapis.com/youtube/v3'
YTA = 'https://youtubeanalytics.googleapis.com/v2/reports'


def token():
    r = requests.post('https://oauth2.googleapis.com/token', data={
        'client_id': os.environ['YT_CLIENT_ID'], 'client_secret': os.environ['YT_CLIENT_SECRET'],
        'refresh_token': os.environ['YT_REFRESH_TOKEN'].strip(), 'grant_type': 'refresh_token'}, timeout=30)
    if r.status_code != 200:
        print('토큰 교환 실패:', r.status_code, r.json().get('error'), '-', r.json().get('error_description'))
        sys.exit(2)
    j = r.json()
    return j['access_token'], j.get('scope', '')


def get(url, H, **p):
    r = requests.get(url, headers=H, params=p, timeout=60)
    if r.status_code in (401, 403):
        msg = r.json().get('error', {}).get('message', r.text[:200])
        print('권한 부족:', r.status_code, msg, '·', url.split('/')[-1])
        sys.exit(2)
    r.raise_for_status()
    return r.json()


def kind_of(title):
    if '출근길 미장' in title: return 'summary'
    if '미장 이슈' in title or '미장 달력' in title: return 'issue'
    if '주간' in title: return 'week'
    return 'concept'


def main(days=14):
    tok, scope = token()
    print('토큰 권한:', ' '.join(x.split('/')[-1] for x in scope.split()))
    need = ['youtube.readonly', 'yt-analytics.readonly']
    miss = [n for n in need if n not in scope]
    if miss:
        print('리프레시 토큰에 권한이 없음:', ', '.join(miss), '→ OAuth Playground 에서 세 권한으로 다시 승인해 YT_REFRESH_TOKEN 교체')
        sys.exit(2)
    H = {'Authorization': f'Bearer {tok}'}
    ch = get(f'{API}/channels', H, part='id,contentDetails', mine='true')['items'][0]
    up = ch['contentDetails']['relatedPlaylists']['uploads']
    since = (dt.datetime.utcnow() - dt.timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%SZ')
    vids, page = [], None
    while True:
        j = get(f'{API}/playlistItems', H, part='contentDetails,snippet', playlistId=up, maxResults=50, **({'pageToken': page} if page else {}))
        for it in j['items']:
            pub = it['contentDetails'].get('videoPublishedAt') or it['snippet']['publishedAt']
            if pub >= since:
                vids.append({'id': it['contentDetails']['videoId'], 'title': it['snippet']['title'], 'published': pub})
        page = j.get('nextPageToken')
        if not page or (j['items'] and j['items'][-1]['snippet']['publishedAt'] < since):
            break
    # 공개 상태(비공개 제외)
    by = {}
    for i in range(0, len(vids), 50):
        j = get(f'{API}/videos', H, part='status,statistics', id=','.join(v['id'] for v in vids[i:i + 50]))
        for it in j['items']:
            by[it['id']] = it
    vids = [v for v in vids if by.get(v['id'], {}).get('status', {}).get('privacyStatus') == 'public']
    start = since[:10]; end = dt.date.today().isoformat()
    rep = get(YTA, H, ids='channel==MINE', startDate=start, endDate=end, dimensions='video',
              metrics='views,averageViewPercentage,averageViewDuration,subscribersGained,likes,comments',
              filters='video==' + ','.join(v['id'] for v in vids[:200]), maxResults=200, sort='-views') if vids else {'rows': []}
    rows = {r[0]: r[1:] for r in rep.get('rows', [])}
    out = []
    for v in vids:
        r = rows.get(v['id'], [0, 0, 0, 0, 0, 0])
        out.append({**v, 'kind': kind_of(v['title']), 'views': int(r[0]), 'avg_pct': round(float(r[1]), 1),
                    'avg_sec': round(float(r[2]), 1), 'subs': int(r[3]), 'likes': int(r[4]), 'comments': int(r[5])})
    # 12/12 발행인 '데일리 분석으로 간 잡기': 실시간 숫자(Data API) + 유입 경로 + 시청 곡선(최근 영상)
    for o in out:
        st = by.get(o['id'], {}).get('statistics', {})
        o['views_now'] = int(st.get('viewCount', 0)); o['likes_now'] = int(st.get('likeCount', 0)); o['comments_now'] = int(st.get('commentCount', 0))
    for o in out:
        try:
            r = get(YTA, H, ids='channel==MINE', startDate=start, endDate=end, dimensions='insightTrafficSourceType',
                    metrics='views', filters='video==' + o['id'])
            o['sources'] = {k: int(v) for k, v in r.get('rows', [])}
        except SystemExit:
            raise
        except Exception as e:
            o['sources'] = {'오류': str(e)[:60]}
    for o in sorted(out, key=lambda x: x['published'], reverse=True)[:8]:
        try:
            r = get(YTA, H, ids='channel==MINE', startDate=start, endDate=end, dimensions='elapsedVideoTimeRatio',
                    metrics='audienceWatchRatio', filters='video==' + o['id'])
            rows = r.get('rows', [])
            o['curve'] = [[round(float(a), 2), round(float(b), 2)] for a, b in rows][::5]   # 0.00~1.00 중 5칸마다
        except SystemExit:
            raise
        except Exception:
            pass
    out.sort(key=lambda x: x['published'], reverse=True)
    # 최근 요약 영상 댓글(comment_pick 재료)
    com = {}
    for v in [x for x in out if x['kind'] == 'summary'][:2]:
        r = requests.get(f'{API}/commentThreads', headers=H, params=dict(part='snippet', videoId=v['id'], maxResults=50, textFormat='plainText'), timeout=60)
        if r.status_code == 200:
            com[v['id']] = [it['snippet']['topLevelComment']['snippet']['textDisplay'][:200] for it in r.json().get('items', [])]
        else:   # 댓글 읽기는 youtube.force-ssl 권한이 필요할 수 있음 — 성적 수집은 계속
            print('댓글 읽기 건너뜀:', r.status_code)
            break
    json.dump({'made': dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), 'range': [start, end], 'videos': out},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(com, open('/tmp/yt_comments.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # 한눈 요약
    for k in ('summary', 'issue', 'concept', 'week'):
        xs = [x for x in out if x['kind'] == k]
        if xs:
            print(f"{k}: {len(xs)}편 · 평균 조회 {sum(x['views'] for x in xs) / len(xs):.0f} · 평균 시청 비율 {sum(x['avg_pct'] for x in xs) / len(xs):.0f}%")
    for x in sorted(out, key=lambda x: -x['views'])[:3]:
        print(f"TOP {x['views']}회 {x['avg_pct']}% · {x['title'][:40]}")


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
