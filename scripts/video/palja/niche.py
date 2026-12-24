"""비슷한 채널 모으기(공개 목록만, 읽기 전용). Actions 의 niche-scan 이 돌린다. 검색 1회 = 100단위라 QUERIES 를 늘리지 말 것.
→ data/niche/videos.json(swipe.py 입력 형식 + 길이·시각), channels.json, thumbs.jpg(배수 상위 40)"""
import datetime as dt, io, json, os, re, statistics, sys, requests
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', 'niche'); os.makedirs(R, exist_ok=True)
A = 'https://www.googleapis.com/youtube/v3/'
QUERIES = ['시니어 건강 신호 쇼츠', '절대 무시하면 안되는 증상', '노년 부부 사연', '황혼 이혼 사연', '시어머니 며느리 사연', '관상 바람둥이',
           '2027년 띠별 운세', '꿈해몽 돌아가신', '산악회 불륜 사연', '5060 인생 조언', '노후 자식 상속 후회', '치매 초기 증상', '뇌졸중 전조증상', '중년 부부 각방']
t = requests.post('https://oauth2.googleapis.com/token', timeout=30, data=dict(client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'],
    refresh_token=os.environ['YT_REFRESH_TOKEN_INTEL'].strip(), grant_type='refresh_token')).json()
H = {'Authorization': 'Bearer ' + t['access_token']}
def get(p, **k):
    r = requests.get(A + p, headers=H, params=k, timeout=60)
    if r.status_code != 200: print('오류', p, r.status_code, r.text[:200]); return {'items': []}
    return r.json()
def sec(s):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or ''); d, h, mi, x = [int(v or 0) for v in m.groups()]; return d * 86400 + h * 3600 + mi * 60 + x
since = (dt.datetime.utcnow() - dt.timedelta(days=75)).strftime('%Y-%m-%dT00:00:00Z')
hit = {}
for q in QUERIES:
    for it in get('search', part='snippet', q=q, type='video', videoDuration='short', order='viewCount', regionCode='KR', relevanceLanguage='ko', publishedAfter=since, maxResults=50)['items']:
        s = it['snippet']
        if re.search('[가-힣]', s['title']): hit.setdefault(s['channelId'], []).append(q)
print('채널 후보', len(hit))
ids = list(hit); info = []
for i in range(0, len(ids), 50): info += get('channels', part='snippet,statistics,contentDetails', id=','.join(ids[i:i + 50]))['items']
# 방송·언론 등 큰 채널은 빼고(구독 100만 초과) 총조회/영상 수가 큰 순으로 90개
info = [c for c in info if int(c['statistics'].get('subscriberCount', 0)) < 1_000_000 and int(c['statistics'].get('videoCount', 0)) >= 8]
info.sort(key=lambda c: (-len(hit[c['id']]), -int(c['statistics'].get('viewCount', 0)) / max(1, int(c['statistics']['videoCount'])))); info = info[:90]
V, C = [], []
for c in info:
    pl = get('playlistItems', part='contentDetails', playlistId=c['contentDetails']['relatedPlaylists']['uploads'], maxResults=50)['items']
    vs = get('videos', part='snippet,statistics,contentDetails', id=','.join(x['contentDetails']['videoId'] for x in pl))['items'] if pl else []
    rows = []
    for v in vs:
        s, st = v['snippet'], v['statistics']; d = sec(v['contentDetails'].get('duration'))
        if d == 0 or d > 180: continue
        rows.append(dict(channel=c['snippet']['title'], cid=c['id'], title=s['title'], views=int(st.get('viewCount', 0)), likes=int(st.get('likeCount', 0)), comments=int(st.get('commentCount', 0)),
                         url='https://www.youtube.com/shorts/' + v['id'], id=v['id'], duration=d, published=s['publishedAt'], desc=s.get('description', '')[:160]))
    if len(rows) < 8: continue
    V += rows
    C.append(dict(channel=c['snippet']['title'], id=c['id'], handle=c['snippet'].get('customUrl'), about=c['snippet'].get('description', '')[:200], made=c['snippet']['publishedAt'][:10], subs=int(c['statistics'].get('subscriberCount', 0)),
                  total=int(c['statistics'].get('viewCount', 0)), videos=int(c['statistics']['videoCount']), median=int(statistics.median(r['views'] for r in rows)), n=len(rows), q=sorted(set(hit[c['id']]))))
json.dump(V, open(R + '/videos.json', 'w'), ensure_ascii=False); json.dump(sorted(C, key=lambda c: -c['median']), open(R + '/channels.json', 'w'), ensure_ascii=False, indent=0)
print('채널', len(C), '쇼츠', len(V))
