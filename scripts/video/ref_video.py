"""발행인이 준 참고 영상 한 편의 제목·설명·작성자 댓글을 공식 API 로 읽는다(읽기 전용, Actions 에서만).
REF_ID=… python3 ref_video.py → /tmp/ref/ref.json, thumb.jpg. 저장소에 남기지 않고 1일짜리 첨부로만 받는다(남의 글)."""
import json, os, re, sys, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yt_stats as Y
i = os.environ['REF_ID']; assert re.fullmatch(r'[\w-]{11}', i); H = {'Authorization': f'Bearer {Y.token()[0]}'}; os.makedirs('/tmp/ref', exist_ok=True)
v = requests.get(f'{Y.API}/videos', headers=H, params=dict(part='snippet,contentDetails,statistics', id=i), timeout=30).json()
c = requests.get(f'{Y.API}/commentThreads', headers=H, params=dict(part='snippet', videoId=i, order='relevance', maxResults=30, textFormat='plainText'), timeout=30).json()
s = v['items'][0]['snippet']; A = s['channelId']; C = [x['snippet']['topLevelComment']['snippet'] for x in c.get('items', [])]
json.dump(dict(video=v['items'][0], author=[x['textDisplay'] for x in C if x.get('authorChannelId', {}).get('value') == A], n=len(C), err=c.get('error', {}).get('message')), open('/tmp/ref/ref.json', 'w'), ensure_ascii=False, indent=1)
t = s['thumbnails']; open('/tmp/ref/thumb.jpg', 'wb').write(requests.get(t.get('maxres', t.get('high'))['url'], timeout=30).content)
