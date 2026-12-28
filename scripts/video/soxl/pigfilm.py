"""꿀꿀개미 v2 동작 렌더(투명 배경 30fps)
python3 pigfilm.py render 이름 OUT [가로=1080] [샘플=32] [시작장 끝장]  → OUT/00000.png …
python3 pigfilm.py still 이름,이름 초,초(음수면 비율) OUT [가로] [샘플] [털 밀도]   |   shard i/n → 이 대가 맡을 '이름 시작 끝'"""
import os, sys, math
os.environ.setdefault('LIGHT', 'v4_neutral'); os.environ['HOST_LENS'] = os.environ.get('ACT_LENS', '80'); os.environ['HOST_TZ'] = os.environ.get('ACT_TZ', '1.36'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pigact as A
def shards(i, n): al = [(k, f) for k in A.ACT for f in range(round(A.ACT[k]['T'] * A.FPS))]; s = al[len(al) * (i - 1) // n:len(al) * i // n]; d = {}; [d.setdefault(k, []).append(f) for k, f in s]; return [(k, v[0], v[-1] + 1) for k, v in d.items()]
PR = {}; FR = {}
def init(w, spp, q=1.):
    global Q, R, np, Matrix, base
    import numpy as np, pig2 as Q, pigprops as R; from mathutils import Matrix
    Q.build(q); Q.setup('host', w, spp); base = Q.B.empty('base', (0, 0, .69)); Q.P.pop('base', None)
def props(a, t):
    """소품 자리잡기: 'r' 은 바닥 기준(몸이 돌아도 그대로), 'b' 는 몸에 붙음, 'L'·'R' 은 손에 쥠"""
    T = A.ACT[a]['T']
    if a not in PR:
        PR[a] = []
        for n, s, w, f in A.ACT[a]['props']: e = R.make(n); e.parent = Q.P['body'] if w == 'b' else base; PR[a].append((e, s, w, f))
    for k, L in PR.items():
        for e, s, w, f in L:
            v = f(t, T) if k == a else (0,) * 7; x, y, z, m, ry, rx, rz = v; on = m > .02
            if w in 'LR':
                h = Q.S['hand'][w.lower()][0]; W = np.array(Q.P['root'].matrix_basis) @ Q.S['Mb'] @ np.array([*h, 1]); x, y, z = W[0] + x, W[1] + y, W[2] - .69 + z
            e.location = (x, y, z); e.scale = (max(1e-4, s * m),) * 3; e.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
            for c in e.children_recursive: c.hide_render = not on
def pose(a, i, dt=None):
    if a not in FR: FR[a] = A.solve(a)
    Q.pose(FR[a][min(i, len(FR[a]) - 1)], dt=dt); props(a, i / A.FPS)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'shard': [print(*x) for x in shards(*map(int, sys.argv[2].split('/')))]
    elif m == 'still':
        os.environ['PIG_NOBLINK'] = '1'                       # 대표 그림은 눈을 깜빡이는 순간을 피한다
        o = os.path.abspath(sys.argv[4]); os.makedirs(o, exist_ok=True); g = lambda i, d: type(d)(sys.argv[i]) if len(sys.argv) > i else d; init(g(5, 360), g(6, 8), g(7, .4))
        for a in (list(A.ACT) if sys.argv[2] == 'all' else sys.argv[2].split(',')):
            for s in sys.argv[3].split(','):
                f = float(s); i = round((-f * A.ACT[a]['T'] if f < 0 else f) * A.FPS); pose(a, max(0, i - 1), 1 / A.FPS); pose(a, i, 1 / A.FPS); Q.shot(f'{o}/{a}_{s}.png')
    else:
        import time; a, o = sys.argv[2], os.path.abspath(sys.argv[3]); os.makedirs(o, exist_ok=True); init(int(sys.argv[4]) if len(sys.argv) > 4 else 1080, int(sys.argv[5]) if len(sys.argv) > 5 else 32); N = round(A.ACT[a]['T'] * A.FPS); f0, f1 = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, N); t0 = time.time()
        for i in range(max(0, f0 - 5), f1):                   # 앞 다섯 장은 솜털 흐름만 잡는다
            pose(a, i, 1 / A.FPS)
            if i >= f0: Q.shot(f'{o}/{i:05d}.png')
            if i % 10 == 0: print(a, i, '/', N, round(time.time() - t0), '초', flush=True)
