"""꿀꿀개미 동작 클립 미리 렌더(투명 배경, 30fps). 장마다 독립 계산이라 여러 대에 나눠도 이어진다.
python3 actions.py render NAME OUT_DIR [가로=1080] [샘플=48] [시작장 끝장]   → OUT_DIR/00000.png …
python3 actions.py still NAME t OUT.png [가로] [샘플]   |   python3 actions.py list"""
import os, sys, math
os.environ.setdefault('LIGHT', 'v4_neutral'); os.environ['HOST_LENS'] = os.environ.get('ACT_LENS', '84'); os.environ['HOST_TZ'] = os.environ.get('ACT_TZ', '1.40')
sys.path.insert(0, os.environ.get('MASCOT3D', '/home/claude/mascot3d_cute'))
import gestures as G
FONT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'fonts', 'Pretendard-ExtraBold.otf'))
FPS = 30; LEAD, TAIL = .20, .35
NEW = dict(coin_in=2.6, coin_out=2.8, roll=2.4, idle=3.6)
# 이름: (한글 이름, 쓰임)
A = dict(idle=('가만히 숨쉬기', '기본·반복'), wave=('손 흔들기', '인사'), bow=('꾸벅 인사', '인사'), cheer=('만세', '수익'), jump=('폴짝', '수익'), clap=('박수', '수익'), pump=('좋았어', '수익'), dance=('흔들흔들 춤', '수익'), laugh=('깔깔 웃기', '수익'), proud=('뿌듯', '수익'), rise=('올랐다', '수익'), coin_in=('동전 쏙', '매수·수익'), roll=('데굴 구르기', '굴리기·전환'),
    fall=('떨어졌다', '손실'), sad=('시무룩', '손실'), cry=('엉엉', '손실'), panic=('허둥지둥', '손실'), shiver=('덜덜', '손실'), facepalm=('이마 짚기', '손실'), dizzy=('어질어질', '손실'), coin_out=('동전 튀어나감', '매도·손실'),
    think=('생각 중', '고민'), ask=('갸웃', '질문'), weigh=('저울질', '비교'), around=('두리번', '고민'), peek=('빼꼼', '궁금증'), shh=('쉿 비밀', '내일 공개'), wow=('깜짝', '놀람'), no=('절레절레', '부정'), yes=('끄덕', '긍정'),
    present=('짜잔', '소개'), side=('옆 가리키기', '소개'), point=('콕 짚기', '설명'), open=('두 손 펼치기', '설명'), explain=('설명하기', '설명'), count=('하나 둘 셋', '설명'), salute=('경례', '시작'), stretch=('기지개', '아침'), doze=('꾸벅꾸벅', '휴장'))
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def dur(k): return NEW[k] if k in NEW else LEAD + G.DUR[k] + TAIL
def nframes(k): return round(dur(k) * FPS)
def raw(k, t):
    """(L, R, ex, coin(dz, 회전), roll 각도)"""
    Z = [0, 0, 0, 0]; coin = (0, 0); rl = 0
    if k == 'idle': return Z, Z, {}, coin, rl
    if k == 'coin_in':                                   # 위에서 동전이 떨어져 쏙 → 통통하게 눌렸다 활짝
        land = .95; h = 1.15 * (1 - ease(.02 + t / land) ** 1.6) if t < land else 0
        up = ease(t / .3) * (1 - ease((t - land) / .25)); joy = ease((t - land - .05) / .22) * (1 - ease((t - 2.0) / .5)); d = max(0, t - land); sq = .10 * math.exp(-5 * d) * math.cos(17 * d) if t >= land else 0
        a = [.10 * joy + .06 * up, -.06 * (joy + up), .30 * up + .80 * joy, 12 * joy]
        return a, list(a), dict(look=(0, .9 * up), brow=.8 * up + .8 * joy, widen=.6 * up, mouth=.35 * up + .75 * joy, smile=1 + .5 * joy, squint=.6 * joy, blush=joy, squash=sq - .03 * joy, nod=-5 * up, hop=.10 * abs(math.sin(d * 7)) * joy), (h, 360 * (1 - min(1, t / land))), rl
    if k == 'coin_out':                                  # 움찔 → 동전이 퐁 튀어나가 버림 → 시무룩, 끝에 새 동전이 돌아옴
        pop = .45; d = t - pop; pre = ease(t / pop) * (d < 0); gone = 0 <= d < 1.75; h = 3.4 * d if gone else (0 if d < 0 else .5 * (1 - ease((d - 1.75) / .4)))
        shock = ease(d / .1) * (1 - ease((d - .55) / .3)); sad = ease((d - .6) / .3) * (1 - ease((d - 1.7) / .4))
        a = [.10 * shock - .06 * sad, -.05 * shock, .50 * shock - .05 * sad, 18 * shock]
        return a, list(a), dict(squash=.09 * pre - .05 * shock + .03 * sad, widen=shock, brow=1.1 * shock - .2 * sad, mouth=.6 * shock, look=(0, .9 * shock - .6 * sad), nod=6 * sad - 4 * shock, lid=.4 * sad, brow_tilt=sad, smile=1 - 1.9 * sad, squint=.4 * pre), (h, 420 * max(0, min(d, 1))), rl
    if k == 'roll':                                      # 제자리에서 데굴 한 바퀴
        go = ease((t - .35) / 1.15); rl = 360 * go; c = ease(t / .3) * (1 - ease((t - 1.45) / .3)); j = ease((t - 1.5) / .2) * (1 - ease((t - 1.95) / .4)); d = max(0, t - 1.5)
        a = [-.12 * c + .1 * j, -.10 * c, .10 * c + .8 * j, 10 * j]
        return a, list(a), dict(squint=.7 * c, smile=1.4, mouth=.45 * c + .6 * j, squash=.03 * c + .06 * math.exp(-6 * d) * math.cos(18 * d) * (t > 1.5), blush=j, brow=.5 * j, hop=.12 * math.sin(math.pi * min(1, max(0, (t - .35) / 1.15)))), coin, rl
    l, r, ex = G.gest(k, t - LEAD, 1); return l, r, ex, coin, rl
# 소품: 이름 → [(모양, 색, 크기, f(t, T) → (x, z, 배율, 기울기°[, y]) )]  배율 0 이면 안 보임
def pop(t, a, b): return ease((t - a) / .14) * (1 + .25 * math.sin(math.pi * min(1, max(0, (t - a - .08) / .22)))) * (1 - ease((t - b) / .18))
def fly(x0, z0, dx, dz, a, L, s=1): return lambda t, T: (x0 + dx * ((t - a) / L), z0 + dz * ((t - a) / L), s * math.sin(math.pi * min(1, max(0, (t - a) / L))) ** .5 if 0 < t - a < L else 0, 10 * math.sin(5 * t + a * 9))
def tear(sx, a): return lambda t, T: (sx * (.31 + .27 * ((t - a) % .55) / .55), -.02 + .09 * math.sin(math.pi * min(1, ((t - a) % .55) / .55 * 1.0)) - .40 * (((t - a) % .55) / .55) ** 2, pop(t, .45, T - .75) * (1 - ease((((t - a) % .55) / .55 - .75) / .25)), -sx * 25, -.66)
def weep(sx, a): return lambda t, T: (sx * (.235 + .05 * ((t - a) % .6) / .6), -.05 - .34 * (((t - a) % .6) / .6) ** 1.6, pop(t, .45, T - .75) * ease((((t - a) % .6) / .6) / .2) * (1 - ease((((t - a) % .6) / .6 - .8) / .2)), 0, -.90)      # 눈 밑에서 주르륵(팔보다 앞)
def orb(i, n): return lambda t, T: (.44 * math.cos(3.6 * t + 6.283 * i / n), .90 + .05 * math.sin(3.6 * t + 6.283 * i / n), pop(t, .3, T - .5) * (.9 - .25 * math.sin(3.6 * t + 6.283 * i / n)), 60 * t, -.10 - .40 * math.sin(3.6 * t + 6.283 * i / n) * -1)
stay = lambda x, z, a=.35, b=.55, r=8: (lambda t, T: (x, z + .025 * math.sin(4 * t), pop(t, a, T - b), r + 5 * math.sin(3 * t)))
PR = dict(ask=[('?', 'pink', .50, stay(.58, .88, .3))], think=[('?', 'plum', .46, stay(-.58, .88, .55, .5, -10))], wow=[('!', 'pink', .52, stay(.58, .88, .25, .6))], peek=[('?', 'pink', .44, stay(-.56, .88, .5, .5, -12))],
    proud=[('star', 'gold', .11, stay(-.60, .62, .4)), ('star', 'gold', .08, stay(.62, .74, .6))], present=[('star', 'gold', .11, stay(-.56, .74, .35)), ('star', 'gold', .09, stay(.62, .66, .5)), ('star', 'gold', .06, stay(.44, .88, .65))],
    cheer=[('star', 'gold', .09, fly(-.45, .55, -.25, .42, .35, 1.1)), ('star', 'gold', .11, fly(.45, .60, .22, .36, .55, 1.1)), ('heart', 'pink', .09, fly(-.30, .75, -.18, .30, .8, 1.0))], clap=[('heart', 'pink', .09, fly(-.45, .45, -.18, .50, .4, 1.2)), ('heart', 'pink', .11, fly(.45, .45, .18, .52, .7, 1.2))],
    dance=[('♪', 'plum', .46, fly(-.50, .50, -.16, .45, .3, 1.2)), ('♫', 'pink', .44, fly(.50, .50, .16, .45, .9, 1.2)), ('♪', 'pink', .40, fly(-.45, .55, -.18, .38, 1.5, 1.1))], laugh=[('drop', 'blue', .05, tear(-1, 0)), ('drop', 'blue', .05, tear(1, .25))],
    cry=[('drop', 'blue', .065, weep(-1, 0)), ('drop', 'blue', .065, weep(1, .1)), ('drop', 'blue', .05, weep(-1, .30)), ('drop', 'blue', .05, weep(1, .40))], panic=[('drop', 'blue', .06, fly(-.45, .52, -.24, .20, .35, .6)), ('drop', 'blue', .06, fly(.45, .52, .24, .20, .5, .6)), ('drop', 'blue', .06, fly(-.45, .52, -.24, .20, 1.0, .6)), ('drop', 'blue', .06, fly(.45, .52, .24, .20, 1.15, .6))],
    facepalm=[('drop', 'blue', .07, lambda t, T: (-.40, .42 - .12 * ease((t - .5) / 1.2), pop(t, .5, T - .6), 0, -.44))], shiver=[('drop', 'blue', .06, lambda t, T: (.40, .40 - .10 * ease((t - .5) / 1.2), pop(t, .45, T - .6), 0, -.44))],
    dizzy=[('star', 'gold', .085, orb(0, 3)), ('star', 'gold', .085, orb(1, 3)), ('star', 'gold', .085, orb(2, 3))], doze=[('Z', 'plum', .26, fly(.42, .60, .12, .32, .3, 1.0)), ('Z', 'plum', .36, fly(.52, .62, .26, .30, .85, 1.1)), ('Z', 'plum', .30, fly(.46, .60, .08, .34, 1.5, .8))],
    rise=[('up', 'pink', .17, lambda t, T: (-.62, .35 + .42 * ease((t - .4) / .5), pop(t, .3, T - .5), 0))], fall=[('down', 'plum', .17, lambda t, T: (-.62, .85 - .42 * ease((t - .5) / .4), pop(t, .3, T - .5), 0))],
    pump=[('star', 'gold', .10, fly(.55, .55, .12, .32, .35, .9)), ('star', 'gold', .08, fly(-.50, .60, -.14, .28, .45, .9))], coin_in=[('star', 'gold', .10, fly(-.35, .62, -.32, .30, .95, .8)), ('star', 'gold', .10, fly(.35, .62, .32, .30, .95, .8)), ('heart', 'pink', .10, fly(.50, .60, .10, .40, 1.25, 1.0))],
    shh=[('...', 'plum', .46, stay(-.58, .84, .5, .5, 0))], yes=[('ok', 'pink', .20, stay(.56, .72, .35, .5))], no=[('x', 'plum', .13, stay(.58, .76, .35, .5, 0))], count=[('1', 'pink', .46, lambda t, T: (-.60, .86, pop(t, .2, .62), 0)), ('2', 'pink', .46, lambda t, T: (-.60, .86, pop(t, .76, 1.17), 0)), ('3', 'pink', .46, lambda t, T: (-.60, .86, pop(t, 1.31, 2.0), 0))],
    salute=[('star', 'gold', .10, stay(-.56, .74, .45, .5))], jump=[('star', 'gold', .08, fly(-.62, .05, -.20, .40, .5, .8)), ('star', 'gold', .08, fly(.62, .05, .20, .40, .5, .8))], roll=[('star', 'gold', .10, fly(-.40, .60, -.28, .32, 1.5, .8)), ('star', 'gold', .10, fly(.40, .60, .28, .32, 1.5, .8))])
def shape(n):
    if n == 'star': return [((1 if i % 2 == 0 else .50) * math.sin(math.pi * i / 5), (1 if i % 2 == 0 else .50) * math.cos(math.pi * i / 5)) for i in range(10)]
    if n == 'heart': return [(16 * math.sin(a) ** 3 / 16, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [2 * math.pi * i / 44 for i in range(44)]]
    if n in ('up', 'down'): s = 1 if n == 'up' else -1; return [(x, s * z) for x, z in ((0, 1), (.85, .08), (.36, .08), (.36, -.9), (-.36, -.9), (-.36, .08), (-.85, .08))]
    if n == 'x': c = .30; return [(0, c * 1.4), (1 - c * .7, 1), (1, 1 - c * .7), (c * 1.4, 0), (1, -1 + c * .7), (1 - c * .7, -1), (0, -c * 1.4), (-1 + c * .7, -1), (-1, -1 + c * .7), (-c * 1.4, 0), (-1, 1 - c * .7), (-1 + c * .7, 1)]
    return [(-1.0, .05), (-.62, .45), (-.22, .02), (.68, .88), (1.05, .48), (-.22, -.78)]          # 체크
def props(k):
    import bmesh; from mathutils import Matrix; B = M.B if hasattr(M, 'B') else M; out = []; C = dict(pink='#F0467F', plum='#7A5AD0', gold='#FFC933', blue='#63BDF7'); rgb = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)); mt = {}
    for i, (n, c, s, fn) in enumerate(PR.get(k, [])):
        m = mt.setdefault(c, M.mat('PR_' + c, rgb(C[c]), rough=.30, coat=.4)); e = bpy.data.objects.new(f'pr{i}', None); bpy.context.scene.collection.objects.link(e); e.parent = M.P['root']
        if n == 'drop':
            me = bpy.data.meshes.new('drop'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1)
            for v in bm.verts:
                if v.co.z > 0: q = 1 - .85 * v.co.z ** 1.6; v.co.x *= q; v.co.y *= q; v.co.z *= 1.55
            bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('drop', me)
        elif len(n) == 1 and n != 'x' or n == '...':
            cu = bpy.data.curves.new('tx', 'FONT'); cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if n in '♪♫' else FONT, check_existing=True); cu.body = n; cu.size = 1; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .09; cu.bevel_depth = .018; cu.bevel_resolution = 5; o = bpy.data.objects.new('tx', cu); o.rotation_euler = (math.radians(90), 0, 0)
        else:
            P2 = shape(n); bm = bmesh.new(); f = [bm.verts.new((x, -.24, z)) for x, z in P2]; b = [bm.verts.new((x, .24, z)) for x, z in P2]; q = len(P2)
            for j in range(q): bm.faces.new((f[j], f[(j + 1) % q], b[(j + 1) % q], b[j]))
            bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); v = o.modifiers.new('b', 'BEVEL'); v.width = .16; v.segments = 6; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(25)
        if hasattr(o.data, 'polygons'):
            for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(m); bpy.context.scene.collection.objects.link(o); o.parent = e; out.append((e, o, s, fn))
    return out
PO = {}
def place(k, t):
    for q, L in PO.items():
        for e, o, s, fn in L:
            if q != k: o.hide_render = True; continue
            r = fn(t, dur(k)); z = max(0, r[2]); o.hide_render = z < .03; e.location = (r[0], r[4] if len(r) > 4 else -.35, r[1]); e.scale = (s * z,) * 3; e.rotation_euler = (0, math.radians(r[3]), 0)
def state(k, t):
    """앞 몇 장을 평균내 부드럽게(장마다 독립)"""
    w = [(0, .5), (1 / 60, .3), (2 / 60, .2)] if k not in ('shiver', 'panic') else [(0, 1)]
    L = [0] * 4; R = [0] * 4
    for d, q in w:
        l, r, *_ = raw(k, max(0, t - d)); L = [a + q * b for a, b in zip(L, l)]; R = [a + q * b for a, b in zip(R, r)]
    _, _, ex, coin, rl = raw(k, t); return L, R, ex, coin, rl
def setup(w, spp):
    global M, bpy, C0
    import bpy, usb_mascot as M
    M.build(); M.setup_render('host', w, spp); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .03; sc.cycles.denoising_quality = 'HIGH' if spp > 16 else 'FAST'; sc.cycles.max_bounces = 6; sc.render.image_settings.color_depth = '8'
    C0 = tuple(M.P['coin'].location), tuple(M.P['coin'].rotation_euler)
def pose(k, t):
    L, R, ex, (cz, cr), rl = state(k, t); T = dur(k); b = math.sin(2 * math.pi * t / T * max(1, round(T / 3.2)))          # 숨쉬기 주기를 클립 길이에 맞춰 처음=끝
    bt = T - .30 if k in ('idle',) else -1; bl = max(0, 1 - abs(t - bt) / .09) if bt > 0 else 0
    if k == 'idle': bl = max(bl, max(0, 1 - abs(t - 1.3) / .09))
    L = [L[0], L[1], L[2] + .012 * b, L[3]]; R = [R[0], R[1], R[2] + .012 * b, R[3]]; g = lambda n, z=0: ex.get(n, z)
    big = 1.0 if k in ('cry', 'facepalm', 'salute', 'around', 'dizzy', 'clap', 'shiver', 'shh', 'laugh', 'coin_in', 'coin_out', 'roll', 'idle') else 1.35     # 팔이 짧아 동작을 키움(얼굴에 손을 대는 동작은 그대로)
    L[2] *= big; R[2] *= big; L[0] *= min(big, 1.2); R[0] *= min(big, 1.2); mv = 1.5 if k in ('yes', 'no', 'ask', 'think', 'weigh', 'explain', 'open', 'point', 'wave') else 1.0
    M.pose(open=min(1, g('mouth')), blink=bl, look=g('look', (0, 0)), brow=.15 + g('brow'), smile=g('smile', 1.), lean=mv * g('lean') + (1.2 * b if k == 'idle' else 0), nod=mv * g('nod'), bob=.010 * b + g('bob'), squash=.010 * b + g('squash'), yaw=mv * g('yaw'),
           arm_l=tuple(L), arm_r=tuple(R), widen=g('widen'), brow_tilt=g('brow_tilt'), lid=g('lid'), squint=g('squint'), blush=g('blush'), hop=g('hop'))
    if k not in PO: PO[k] = props(k)
    place(k, t); c = M.P['coin']; c.location = (C0[0][0], C0[0][1], C0[0][2] + cz); c.rotation_euler = (C0[1][0], C0[1][1], C0[1][2] + math.radians(cr))
    r = M.P['root']
    if 'z0' not in r: r['z0'] = r.location.z
    a = math.radians(rl); zc = .02                                                   # 몸 가운데를 축으로 회전
    r.rotation_euler = (0, a, 0); r.location = (-zc * math.sin(a), 0, r['z0'] + zc * (1 - math.cos(a)))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'shard':                                     # shard i/n → 이 대가 맡을 '이름 부분/전체' 줄들(장 수를 고르게)
        i, n = map(int, sys.argv[2].split('/')); al = [(k, f) for k in A for f in range(nframes(k))]; s = al[len(al) * (i - 1) // n:len(al) * i // n]; d = {}
        for k, f in s: d.setdefault(k, []).append(f)
        for k, v in d.items(): print(k, v[0], v[-1] + 1)
        sys.exit()
    if m == 'list': print(' '.join(A)); print(sum(nframes(k) for k in A), 'frames'); sys.exit()
    k = sys.argv[2]
    if m == 'still':
        setup(int(sys.argv[5]) if len(sys.argv) > 5 else 360, int(sys.argv[6]) if len(sys.argv) > 6 else 8)
        for a in sys.argv[2].split(','):
            for t in sys.argv[3].split(','): tt = float(t) if float(t) >= 0 else dur(a) * .42; pose(a, tt); M.render(os.path.abspath(sys.argv[4]) + f'/{a}_{t}.png')
    else:
        o = os.path.abspath(sys.argv[3]); os.makedirs(o, exist_ok=True); F0, F1 = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, nframes(k)); setup(int(sys.argv[4]) if len(sys.argv) > 4 else 1080, int(sys.argv[5]) if len(sys.argv) > 5 else 48)
        N = nframes(k); import time; t0 = time.time()
        for f in range(F0, F1):
            p = f'{o}/{f:05d}.png'
            if os.path.exists(p) and os.path.getsize(p) > 1000: continue
            pose(k, f / FPS); M.render(p)
            if f % 10 == 0: print(k, f, '/', N, round(time.time() - t0), 's', flush=True)
