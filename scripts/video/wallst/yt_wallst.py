"""월가 늬우스 유튜브 업로드·연결 확인 (YouTube Data API v3)
시크릿: YT_CLIENT_ID, YT_CLIENT_SECRET(샌디스크 올인과 같은 앱) + YT_REFRESH_TOKEN_INTEL(월가 늬우스 채널로 승인한 것)

python3 yt_wallst.py check                       → 연결된 채널 이름·권한 확인, video/wallst/channel.json 기록(업로드 없음)
python3 yt_wallst.py upload <폴더>                → 폴더의 video.mp4·thumb.jpg·spec.json·job.json 업로드
안전장치: 연결된 채널이 샌디스크 올인이면 무조건 멈춘다. 처음 확인한 채널 id 와 달라져도 멈춘다."""
import json, os, sys, time, requests
SANDISK, SOXL = 'UCo6ElL75cjvYJwELcYpaFyg', 'UCj3jTJCDoApsD4K8JC0BDQg'
OURS = 'UCxzQEP6YbNCJ1XladblIJmA'      # 월가 늬우스 (2026-12-23 스튜디오에서 확인, 처음 이름은 INTEL올인이라 시크릿 이름이 _INTEL)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'video', 'wallst')
LOG, CH = os.path.join(R, 'uploaded.json'), os.path.join(R, 'channel.json')
API = 'https://www.googleapis.com/youtube/v3'; UP = 'https://www.googleapis.com/upload/youtube/v3'

def auth():
    rt = os.environ.get('YT_REFRESH_TOKEN_INTEL', '').strip()
    if not rt: sys.exit('시크릿 YT_REFRESH_TOKEN_INTEL 이 아직 없음')
    r = requests.post('https://oauth2.googleapis.com/token', timeout=30, data=dict(client_id=os.environ['YT_CLIENT_ID'],
        client_secret=os.environ['YT_CLIENT_SECRET'], refresh_token=rt, grant_type='refresh_token'))
    if r.status_code != 200: sys.exit(f"토큰 교환 실패 {r.status_code}: {r.json().get('error')} {r.json().get('error_description')}")
    j = r.json(); H = {'Authorization': 'Bearer ' + j['access_token']}; scope = j.get('scope', '')
    miss = [s for s in ('youtube.upload', 'youtube.readonly', 'yt-analytics.readonly') if s not in scope]
    if 'youtube.upload' in miss or 'youtube.readonly' in miss: sys.exit('권한 빠짐: ' + ', '.join(miss))
    q = requests.get(API + '/channels', headers=H, params=dict(part='snippet,statistics', mine='true'), timeout=30); q.raise_for_status()
    it = q.json().get('items') or sys.exit('연결된 계정에 채널이 없음')
    c = dict(id=it[0]['id'], title=it[0]['snippet']['title'], handle=it[0]['snippet'].get('customUrl'), subs=it[0]['statistics'].get('subscriberCount'), missing=miss)
    print('연결된 채널:', c['title'], c['handle'], c['id'], '· 빠진 권한:', miss or '없음')
    if c['id'] != OURS: sys.exit(f"!! 다른 채널({c['title']})로 승인된 토큰 — 승인할 때 월가 늬우스 채널을 골라야 함")
    if os.path.exists(CH):
        old = json.load(open(CH, encoding='utf-8'))
        if old['id'] != c['id']: sys.exit(f"!! 처음 연결한 채널({old['title']})과 다름 — 멈춤")
    return H, c

def upload(d):
    H, c = auth()
    if not os.path.exists(CH): sys.exit('먼저 check 로 채널을 확정해야 함')
    J = json.load(open(d + '/job.json')); V = json.load(open(d + '/spec.json', encoding='utf-8')); key, pa = J['key'], J.get('publish_at') or None
    log = json.load(open(LOG, encoding='utf-8')) if os.path.exists(LOG) else []
    if any(x['key'] == key for x in log): return print('이미 올림 — 건너뜀', key)
    st = dict(privacyStatus='private' if pa else 'public', selfDeclaredMadeForKids=False, containsSyntheticMedia=True)
    if pa: st['publishAt'] = pa
    meta = dict(snippet=dict(title=V['title'][:100], description=V['description'][:4900], tags=V.get('tags', [])[:15], categoryId=str(V.get('category', 24 if str(V.get('vid','')).startswith('palja') else 27)),
                             defaultLanguage='ko', defaultAudioLanguage='ko'), status=st)
    mp4 = d + '/video.mp4'
    r = requests.post(UP + '/videos?uploadType=resumable&part=snippet,status', headers={**H, 'Content-Type': 'application/json; charset=UTF-8',
        'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(os.path.getsize(mp4))}, data=json.dumps(meta), timeout=60)
    if r.status_code != 200: sys.exit(f'업로드 시작 실패 {r.status_code}: {r.text[:400]}')
    with open(mp4, 'rb') as f: r = requests.put(r.headers['Location'], headers={**H, 'Content-Type': 'video/mp4'}, data=f, timeout=900)
    if r.status_code not in (200, 201): sys.exit(f'업로드 실패 {r.status_code}: {r.text[:400]}')     # 중복 방지: 자동 재시도하지 않는다
    vid = r.json()['id']; print('업로드', vid, V['title'])
    log.insert(0, dict(key=key, id=vid, title=V['title'], at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), publishAt=pa))
    json.dump(log[:800], open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    set_thumb(H, vid, d + '/thumb.jpg')                      # 올릴 때 한 번만. 실패해도 나중에 다시 넣지 않는다(발행인 2026-12-23: 한번 올린 건 수정하지 않는다)

def set_thumb(H, vid, path):
    t = requests.post(UP + f'/thumbnails/set?videoId={vid}', headers={**H, 'Content-Type': 'image/jpeg'}, data=open(path, 'rb').read(), timeout=120)
    print('썸네일', vid, t.status_code, '' if t.status_code == 200 else t.text[:200].replace('\n', ' ') + ' (전화번호 인증이 필요할 수 있음)')
    return t.status_code == 200
def status(H):
    ids = [x['id'] for x in (json.load(open(LOG, encoding='utf-8')) if os.path.exists(LOG) else [])[:10]]
    if not ids: return
    for v in requests.get(API + '/videos', headers=H, params=dict(part='status,processingDetails,statistics', id=','.join(ids)), timeout=30).json().get('items', []):
        a = v['status']; print('영상', v['id'], a.get('uploadStatus'), a.get('privacyStatus'), a.get('publishAt') or '예약 없음', a.get('rejectionReason') or a.get('failureReason') or '', v.get('processingDetails', {}).get('processingStatus'), '조회', v.get('statistics', {}).get('viewCount'), '공개예약', a.get('publishAt') or '없음')

def stats(H):                                               # 유입 경로·시청 지속(집계는 이틀쯤 늦다)
    A = 'https://youtubeanalytics.googleapis.com/v2/reports'; b = dict(ids='channel==MINE', startDate='2026-12-20', endDate=time.strftime('%F'))
    for nm, q in (('유입 경로', dict(metrics='views', dimensions='insightTrafficSourceType', sort='-views')), ('날짜별', dict(metrics='views,estimatedMinutesWatched,averageViewPercentage', dimensions='day')),
                  ('영상별', dict(metrics='views,averageViewDuration,averageViewPercentage,likes,comments,subscribersGained', dimensions='video', sort='-views', maxResults=30)), ('나이', dict(metrics='viewerPercentage', dimensions='ageGroup,gender'))):
        r = requests.get(A, headers=H, params={**b, **q}, timeout=30); print(nm, r.status_code, json.dumps(r.json().get('rows') if r.ok else r.text[:200], ensure_ascii=False))

if __name__ == '__main__':
    os.makedirs(R, exist_ok=True)
    if sys.argv[1] == 'check':
        H, c = auth(); print('구독', c['subs']); status(H); stats(H); json.dump({**c, 'checked': time.strftime('%F')}, open(CH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    elif sys.argv[1] == 'hold':                              # 예약해 둔 영상의 예약을 풀고 비공개로 둔다(교체할 때). 이미 공개된 영상은 건드리지 않는다
        H, c = auth(); v = requests.get(API + '/videos', headers=H, params=dict(part='status', id=sys.argv[2]), timeout=30).json()['items'][0]['status']
        if v['privacyStatus'] == 'public': sys.exit('이미 공개된 영상이라 그대로 둔다')
        r = requests.put(API + '/videos', headers=H, params=dict(part='status'), json=dict(id=sys.argv[2], status=dict(privacyStatus='private', selfDeclaredMadeForKids=False, containsSyntheticMedia=True)), timeout=30); print('예약 해제', sys.argv[2], r.status_code, json.dumps(r.json().get('status', r.text[:200]), ensure_ascii=False)); r.raise_for_status()
    elif sys.argv[1] == 'move':                              # move ID=2027-01-03T07:00:00+09:00 — 아직 공개 전인 예약 영상의 공개 시각만 바꾼다(영상·제목은 그대로)
        i, pa = sys.argv[2].split('='); H, c = auth(); v = requests.get(API + '/videos', headers=H, params=dict(part='status', id=i), timeout=30).json()['items'][0]['status']
        if v['privacyStatus'] == 'public': sys.exit('이미 공개된 영상이라 그대로 둔다')
        r = requests.put(API + '/videos', headers=H, params=dict(part='status'), json=dict(id=i, status=dict(privacyStatus='private', publishAt=pa, selfDeclaredMadeForKids=False, containsSyntheticMedia=True)), timeout=30); print('예약 이동', i, r.status_code, json.dumps(r.json().get('status', r.text[:200]), ensure_ascii=False)); r.raise_for_status()
        L = json.load(open(LOG, encoding='utf-8')); [x.update(publishAt=pa) for x in L if x['id'] == i]; json.dump(L, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    else: upload(sys.argv[2].rstrip('/'))
