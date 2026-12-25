"""대본 → 타입캐스트 작업 파일. python3 job.py 대본.json OUT.json"""
import json, os, sys
s = json.load(open(sys.argv[1], encoding='utf-8')); it = []
for i, c in enumerate(s['scenes']):
    for j, (d, n) in enumerate(c['lines']):
        if d.count('|') != n.count('|'): sys.exit(f'!! 조각 수가 다름: {d} / {n}')
        it.append(dict(id=f's{i:02d}_{j}_c1', text=n.replace('|', ' ').replace("'", '') + ' ,', gen={}))
json.dump(dict(name=os.path.basename(sys.argv[2])[:-5], mode='clone', tc=s.get('voice') or dict(tempo=.95), items=it), open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(it), '줄', sum(len(x['text']) for x in it), '자')
