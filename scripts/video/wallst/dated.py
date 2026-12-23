"""제목 맨 앞에 공개 날짜가 있는지 보고, 없으면 붙인다(발행인 2026-12-23: 오늘자 뉴스라는 걸 제목·썸네일에)
python3 dated.py 대본.json  → 제목 'M/D 오늘 월가｜…'(머리말은 day.py 가 요일·휴장에 맞춰 고름), badge 'M월 D일 월가 늬우스'. 100자를 넘으면 뒤쪽 해시태그부터 뺀다(#shorts 는 남김)"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from day import info
p = sys.argv[1]; s = json.load(open(p, encoding='utf-8')); key = os.path.basename(p)[:-5]; _, m, d = key[:10].split('-'); m, d = int(m), int(d)
if s['date'][:10] != key[:10]: sys.exit(f"!! 대본 date({s['date']})가 파일 날짜({key[:10]})와 다름")
t = s['title'].strip(); g = re.match(r'(\d{1,2})/(\d{1,2}) ', t)
if g and (int(g[1]), int(g[2])) != (m, d): sys.exit(f'!! 제목 날짜({g[0].strip()})가 공개 날짜({m}/{d})와 다름')
if not g: t = f"{m}/{d} {info(key[:10])['b' if key.endswith('-b') else 'a'][0]}｜{t}"
while len(t) > 100:
    tags = [x for x in re.findall(r' #\S+', t) if x.strip().lower() != '#shorts']
    if not tags: sys.exit(f'!! 제목이 {len(t)}자 — 100자 이하로 줄일 것')
    i = t.rindex(tags[-1]); t = t[:i] + t[i + len(tags[-1]):]
s['title'] = t; s['badge'] = f'{m}월 {d}일 월가 늬우스'
json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('제목', t, '·', len(t), '자')
