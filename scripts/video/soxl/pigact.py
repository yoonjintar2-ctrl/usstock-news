"""꿀꿀개미 동작 엔진 v2 (2026-12-29). 동작 = '언제 어떤 자세를 노린다'(keys)만 적고, 실제 움직임은 2차 스프링이 만든다(힘 모으기·넘쳤다 돌아오기·귀와 동전이 늦게 따라오기).
osc = 흔들기·뛰기처럼 식으로 주는 것(앞뒤가 부드럽게 붙는다). 모든 동작은 같은 자세로 시작하고 끝난다. 그림 없이 숫자만 계산하므로 빠르다(solve)
python3 pigact.py list | check"""
import math, sys, os
import numpy as np
FPS = 30; SUB = 4; pi = math.pi
N0 = dict(x=0, y=0, z=0, lean=0, nod=0, yaw=0, spin=0, roll=0, flip=0, sq=0, hlx=.765, hly=-.17, hlz=-.355, hrx=.765, hry=-.17, hrz=-.355, flx=0, fly=0, flz=0, flp=0, frx=0, fry=0, frz=0, frp=0, el=0, er=0, ea=0, open=0, smile=1, mw=1, lx=0, ly=0, brow=0, tilt=0, wide=0, happy=0, sleepy=0, bl=0, br=0, cz=0, cr=0, cy=0, tail=0)
CH = list(N0); IX = {k: i for i, k in enumerate(CH)}
# 채널별 스프링 (빠르기 Hz, 감쇠, 앞당김: 음수면 먼저 반대로 움찔한다)
DYN = {**{k: (2.55 if k[1] == 'l' else 2.75, .60, 0) for k in CH if k[0] == 'h' and len(k) == 3}, **{k: (4.5, .70, 0) for k in CH if k[0] == 'f' and len(k) == 3}, **dict(x=(2.6, .75, 0), y=(2.6, .8, 0), z=(3.2, .7, 0), lean=(2.3, .52, -.45), nod=(2.6, .55, -.35), yaw=(2.6, .60, -.30), spin=(1.7, .80, -.1), roll=(1.7, .85, 0), flip=(2.4, .62, 0), sq=(3.0, .36, 0), el=(3.0, .26, 0), er=(3.2, .26, 0), ea=(2.8, .24, 0),
     open=(7, .9, .3), smile=(6, .9, 0), mw=(7, .9, 0), lx=(8, .95, .2), ly=(8, .95, .2), brow=(5, .55, .2), tilt=(5, .7, 0), wide=(7, .6, .3), happy=(8, .95, 0), sleepy=(5, .95, 0), bl=(20, 1, 0), br=(20, 1, 0), cz=(3, .7, 0), cr=(3, .7, 0), cy=(4.2, .16, 0), tail=(4, .2, 0))}
F, ZT, RR = (np.array([DYN[k][i] for k in CH], float) for i in range(3)); K1 = ZT / (pi * F); K2 = 1 / (2 * pi * F) ** 2; K3 = RR * ZT / (2 * pi * F)
def ss(a, b, x): u = min(1, max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
H = dict(rest=(.765, -.17, -.355), low=(.70, -.12, -.46), out=(.98, -.14, -.10), wide=(1.02, -.10, .05), hi=(.92, -.14, .14), up=(.80, -.14, .34), top=(.66, -.14, .44), cheek=(.47, -.55, -.08), eye=(.33, -.62, .02), mouth=(.17, -.66, -.23), chin=(.24, -.62, -.33), belly=(.30, -.60, -.38), belly2=(.17, -.64, -.36), chest=(.36, -.64, -.22), fwd=(.55, -.66, -.10), fwdup=(.60, -.62, .08), side=(1.06, -.18, -.08), head=(.58, -.20, .38), brow=(.40, -.52, .17), ear=(.62, -.24, .28), clap=(.14, -.70, -.22), clapo=(.44, -.66, -.16), hip=(.60, -.20, -.44), back=(.62, .24, -.34), hold=(.44, -.64, -.12), holdc=(.22, -.68, -.20), floor=(.62, -.36, -.56), push=(.66, -.52, .02))
def h(L=None, R=None):
    o = {}
    for v, s in ((L, 'l'), (R, 'r')):
        if v is not None: v = H[v] if isinstance(v, str) else v; o.update({f'h{s}x': v[0], f'h{s}y': v[1], f'h{s}z': v[2]})
    return o
def hh(a): return h(a, a)
S_ = lambda f, a, p=0: (lambda t: a * math.sin(2 * pi * f * t + p)); AB = lambda f, a, p=0: (lambda t: a * abs(math.sin(pi * f * t + p)))
def hops(per, height, n):                                    # 포물선 뜀 n번 + 착지마다 눌림은 sq 로 따로
    return lambda t: 4 * height * ((t % per) / per) * (1 - (t % per) / per) if 0 <= t < per * n else 0
def land(per, amt, n): return lambda t: sum(amt * math.exp(-9 * (t - per * i)) * math.cos(20 * (t - per * i)) * (1 if i else .8) for i in range(n + 1) if t >= per * i and t < per * i + .5) - (.05 if 0 < t < per * n and .25 < (t % per) / per < .75 else 0)
def hop(t0, per, height, n=1, amt=.13): return [('z', t0, t0 + per * n, hops(per, height, n), 0), ('sq', t0, t0 + per * n + .5, land(per, amt, n), 0)]
def step(f, a=.10, r=16):                                     # 제자리걸음 발
    q = lambda t: math.sin(2 * pi * f * t)
    return [('flz', None, None, lambda t: a * max(0, q(t))), ('frz', None, None, lambda t: a * max(0, -q(t))), ('flp', None, None, lambda t: r * max(0, q(t))), ('frp', None, None, lambda t: r * max(0, -q(t))), ('lean', None, None, lambda t: 3.2 * -q(t)), ('z', None, None, lambda t: .022 * abs(q(t)))]
N = 'N'; JOY = dict(happy=1, open=.75, smile=1.5, brow=.7); GLAD = dict(open=.35, smile=1.4, brow=.6); WOW = dict(wide=1, open=.55, mw=.62, smile=.5, brow=1.3, ea=.5); SADF = dict(tilt=1, smile=-.7, brow=-.1, ly=-.6, el=.8, er=.8, ea=-.3); CRY = dict(sleepy=1, tilt=1.2, smile=-1, open=.55, mw=1.1, el=.9, er=.9); UP = lambda **k: dict(sq=-.05, **k); ANT = dict(sq=.10, nod=3)
ACT = {}
def A(n, ko, use, T, keys, osc=(), props=()): ACT[n] = dict(ko=ko, use=use, T=T, keys=keys, osc=[o for x in osc for o in (x if isinstance(x, list) else [x])], props=list(props))
# ------------------------------------------------------------ 소품이 움직이는 법: f(t, T, c) → (x, y, z, 배율, 도는각 y, 고개 x, 옆 z) · 자리 'r' 바닥 기준, 'L'·'R' 손, 'b' 몸
def pop(t, a, b): return max(0, ss(a, a + .14, t) * (1 + .28 * math.sin(pi * min(1, max(0, (t - a - .07) / .24)))) * (1 - ss(b, b + .16, t)))
def mark(x, z, a=.3, e=.55, tl=8): return lambda t, T: (x, -.40, z + .025 * math.sin(4 * t), pop(t, a, T - e), tl + 6 * math.sin(3 * t), 0, 0)
def fly(x, z, dx, dz, a, L, sp=0, y=-.45, dy=0): return lambda t, T: (x + dx * (t - a) / L, y + dy * (t - a) / L, z + dz * (t - a) / L, max(0, math.sin(pi * min(1, max(0, (t - a) / L)))) ** .45 if 0 < t - a < L else 0, 12 * math.sin(5 * t + a * 9) + sp * (t - a), 0, 0)
def burst(x, z, vx, vz, a, L, sp=200, g=2.6, y=-.5, tum=0.): return lambda t, T: (x + vx * (t - a), y, z + vz * (t - a) - g * (t - a) ** 2 / 2, ss(0, .06, t - a) * (1 - ss(L - .18, L, t - a)) if 0 < t - a < L else 0, sp * (t - a), sp * tum * (t - a), 0)
def held(a, e, dx=0, dy=-.13, dz=.10, ry=0, rx=0, rz=0, w=0): return lambda t, T: (dx, dy, dz, pop(t, a, T - e), ry + w * math.sin(6 * t), rx, rz)
def tear(sx, a, L=.6): return lambda t, T: ((lambda u: (sx * (.255 + .045 * u), -.63 - .05 * u, -.02 - .34 * u ** 1.6, pop(t, .4, T - .75) * ss(0, .2, u) * (1 - ss(.8, 1, u)), 0, 0, 0))(((t - a) % L) / L))
def orb(i, n, s=1): return lambda t, T: (.42 * math.cos(3.6 * t + 6.283 * i / n), -.05 - .30 * math.sin(3.6 * t + 6.283 * i / n), .90, pop(t, .25, T - .5) * s, 60 * t, 0, 0)
def rain(x, a, L=.5): return lambda t, T: ((lambda u: (x, -.45, 1.0 - 1.45 * u, pop(t, .45, T - .7) * (1 - ss(.85, 1, u)), 0, 0, 0))(((t - a) % L) / L))
star = lambda s, f: ('s:gold:star', s, 'r', f); hrt = lambda s, f: ('s:pink:heart', s, 'r', f); tx = lambda c, k, s, f: (f't:{c}:{k}', s, 'r', f)
STARS = lambda a: [star(.10, burst(-.45, .45, -.55, 1.5, a, .9)), star(.09, burst(.45, .45, .55, 1.5, a, .9)), star(.07, burst(-.2, .6, -.25, 1.8, a + .06, .85)), star(.07, burst(.2, .6, .25, 1.8, a + .06, .85))]
BITS = lambda a, n=12: [(f"bit:{['#F0467F', '#FFC933', '#7A5AD0', '#63BDF7', '#7ED9B4'][i % 5]}", .075, 'r', burst(.12 * math.sin(i * 2.4), .45, 1.0 * math.sin(i * 2.4), 1.5 + .5 * math.cos(i * 1.7), a + .012 * i, 1.35, 260 + 40 * i, 2.7, -.5, .7)) for i in range(n)]
# ============================================================ 기본·인사
A('idle', '가만히 숨쉬기', '기본', 4.0, [(0, {}), (1.2, dict(lx=.5, ly=.1)), (2.0, dict(lx=-.4, ly=0)), (2.8, N)])
A('idle2', '두리번 숨쉬기', '기본', 4.0, [(0, {}), (.9, dict(lean=3, lx=.7, el=.4)), (2.1, dict(lean=-3, lx=-.6, er=.4, el=0)), (3.1, N)])
A('idle3', '발끝 까딱', '기본', 3.6, [(0, {}), (.5, dict(**h('hip', 'hip'), lx=.4, ly=.5)), (2.9, N)], [('frp', .6, 2.7, AB(2.2, 26)), ('lean', .6, 2.7, S_(1.1, 1.6))])
A('wave', '손 흔들기', '인사', 2.3, [(0, ANT), (.18, dict(**h(None, 'hi'), lean=-4, **GLAD)), (1.75, N)], [('hrx', .3, 1.75, S_(2.6, .13)), ('hrz', .3, 1.75, S_(2.6, .04, 1.2)), ('lean', .3, 1.7, S_(1.3, 1.5))])
A('wave2', '두 손 흔들기', '인사', 2.4, [(0, ANT), (.18, dict(**hh('hi'), **JOY)), (1.85, N)], [('hlx', .3, 1.85, S_(2.8, .12)), ('hrx', .3, 1.85, S_(2.8, .12)), ('lean', .3, 1.85, S_(1.4, 3.5))] + hop(.2, .3, .07, 2, .08))
A('bow', '꾸벅 인사', '인사', 2.1, [(0, dict(**hh('hip'))), (.3, dict(**hh('belly'), nod=22, sleepy=1, smile=1.2, y=-.05, ea=.6)), (1.2, dict(nod=-3, **GLAD)), (1.6, N)])
A('salute', '경례', '시작', 2.0, [(0, ANT), (.16, dict(**h('hip', 'brow'), sq=-.05, nod=-3, brow=.5, smile=1.2)), (1.35, dict(**h('hip', 'wide'), sq=0)), (1.5, N)], [], [star(.10, mark(-.60, .62, .35))])
A('newyear', '세배', '새해', 3.0, [(0, dict(**hh('chest'))), (.45, dict(**hh('floor'), nod=29, sq=.12, z=-.02, y=.05, sleepy=1, smile=1.2, ea=.8)), (1.6, dict(nod=0, sq=-.04, z=0, y=0, **hh('hi'), **JOY)), (2.5, N)], [], BITS(1.75, 12) + [('pouch', .20, 'r', mark(.62, .72, 1.7, .6, 6))])
A('hello', '빼꼼 등장', '등장', 2.4, [(0, dict(x=0)), (.12, dict(x=-.42, lean=-16, sq=.05, lx=.8, **h('low', 'cheek'))), (.95, dict(x=.06, lean=5, **h(None, 'hi'), **GLAD)), (1.85, N)], [('hrx', 1.05, 1.8, S_(3, .10))])
# ============================================================ 수익
A('cheer', '만세', '수익', 2.4, [(0, dict(sq=.13, **hh('low'))), (.2, dict(**hh('up'), **JOY, sq=-.06)), (1.85, N)], hop(.22, .36, .17, 4, .12) + [('hlx', .3, 1.8, S_(2.8, .06)), ('hrx', .3, 1.8, S_(2.8, .06, pi))], STARS(.3))
A('jump', '폴짝', '수익', 1.9, [(0, dict(sq=.17, **hh('back'))), (.3, dict(sq=-.10, **hh('hi'), **JOY, flp=-20, frp=-20)), (.95, dict(sq=.02, flp=0, frp=0, **hh('out'))), (1.4, N)], hop(.3, .58, .42, 1, .20), STARS(.42))
A('spinjump', '빙글 점프', '수익', 2.2, [(0, dict(sq=.17, spin=-18, **hh('back'))), (.32, dict(spin=360, sq=-.08, **hh('hi'), **JOY)), (1.65, dict(spin=360, **{k: v for k, v in N0.items() if k != 'spin'}))], hop(.32, .66, .40, 1, .20), STARS(.5))
A('clap', '박수', '수익', 2.3, [(0, dict(**hh('chest'))), (.2, dict(**hh('clapo'), happy=1, open=.4, smile=1.4)), (1.8, N)], [('hlx', .25, 1.8, AB(4.4, -.24)), ('hrx', .25, 1.8, AB(4.4, -.24)), ('sq', .25, 1.8, S_(4.4, .012)), ('nod', .25, 1.8, S_(2.2, 2))], [hrt(.09, fly(-.45, .40, -.2, .5, .4, 1.1)), hrt(.11, fly(.45, .40, .2, .5, .7, 1.1)), hrt(.07, fly(0, .75, .05, .4, 1.0, .9))])
A('pump', '좋았어', '수익', 1.9, [(0, dict(sq=.12, **h('hip', 'low'))), (.2, dict(**h('hip', 'top'), sq=-.07, lean=-5, **JOY)), (.62, dict(**h('hip', 'chest'), sq=.08, happy=1, open=.3)), (1.35, N)], hop(.2, .3, .10, 1), STARS(.28)[:2])
A('pump2', '두 번 불끈', '수익', 2.3, [(0, dict(sq=.10)), (.18, dict(**hh('chest'), brow=-.4, smile=.8, sq=.06)), (.5, dict(**hh('up'), sq=-.08, **JOY)), (.85, dict(**hh('chest'), sq=.08, open=.2)), (1.15, dict(**hh('up'), sq=-.08, open=.8)), (1.75, N)], hop(.5, .3, .10, 1) + hop(1.15, .34, .14, 1), STARS(1.2))
A('dance', '흔들흔들 춤', '수익', 3.2, [(0, dict(**hh('out'))), (.2, dict(happy=1, open=.4, smile=1.5)), (2.7, N)], [('lean', .2, 2.7, S_(1.6, 9)), ('x', .2, 2.7, S_(1.6, .07)), ('hlz', .2, 2.7, S_(1.6, .20)), ('hrz', .2, 2.7, S_(1.6, -.20)), ('sq', .2, 2.7, S_(3.2, .035)), ('flz', .2, 2.7, lambda t: .06 * max(0, math.sin(2 * pi * 1.6 * t))), ('frz', .2, 2.7, lambda t: .06 * max(0, -math.sin(2 * pi * 1.6 * t)))], [tx('plum', '♪', .44, fly(-.58, .45, -.12, .45, .3, 1.2)), tx('pink', '♫', .42, fly(.58, .45, .12, .45, .9, 1.2)), tx('pink', '♪', .38, fly(-.52, .5, -.14, .4, 1.6, 1.1))])
A('dance2', '엉덩이 씰룩', '수익', 3.0, [(0, dict(spin=0)), (.15, dict(spin=165, **hh('hip'))), (2.0, dict(spin=360, **hh('hi'), **JOY)), (2.55, dict(spin=360, **{k: v for k, v in N0.items() if k != 'spin'}))], [('lean', .5, 1.95, S_(2.4, 9)), ('x', .5, 1.95, S_(2.4, .05)), ('tail', .5, 1.95, S_(4.8, 30))], [tx('plum', '♪', .44, fly(-.62, .45, -.1, .45, .5, 1.1)), tx('pink', '♫', .42, fly(.62, .45, .1, .45, 1.0, 1.1))])
A('dance3', '손 하나씩 찌르기 춤', '수익', 3.0, [(0, {}), (.2, dict(**h('hip', 'up'), lean=-7, happy=1, open=.4)), (.65, dict(**h('up', 'hip'), lean=7)), (1.1, dict(**h('hip', 'up'), lean=-7)), (1.55, dict(**h('up', 'hip'), lean=7)), (2.0, dict(**hh('up'), lean=0, **JOY)), (2.5, N)], [('sq', .2, 2.4, S_(2.22, .04)), ('z', .2, 2.4, AB(2.22, .05))], [tx('plum', '♪', .44, fly(-.58, .5, -.12, .4, .4, 1.1)), tx('pink', '♪', .42, fly(.6, .5, .12, .4, 1.3, 1.1))])
A('twirl', '한 바퀴 빙그르', '수익', 2.4, [(0, dict(spin=-20, sq=.06, **hh('low'))), (.3, dict(spin=360, **hh('wide'), **JOY, sq=-.03)), (1.85, dict(spin=360, **{k: v for k, v in N0.items() if k != 'spin'}))], [('z', .35, 1.2, AB(1.18, .05))], STARS(1.1))
A('laugh', '깔깔 웃기', '수익', 2.8, [(0, ANT), (.2, dict(**hh('belly'), nod=-10, **JOY)), (1.2, dict(nod=9, open=.6)), (1.75, dict(nod=-6, open=.8)), (2.3, N)], [('sq', .25, 2.3, S_(5.5, .022)), ('z', .25, 2.3, AB(5.5, .012)), ('hlz', .25, 2.3, S_(5.5, .02)), ('hrz', .25, 2.3, S_(5.5, .02))], [tx('pink', 'ㅋ', .36, fly(-.62, .35, -.12, .4, .4, .9)), tx('pink', 'ㅋ', .42, fly(.62, .35, .12, .45, .8, .9)), tx('pink', 'ㅋ', .34, fly(-.58, .45, -.14, .4, 1.3, .9))])
A('laughroll', '배꼽 잡고 뒹굴', '수익', 3.2, [(0, ANT), (.2, dict(**hh('belly'), nod=-8, **JOY)), (.75, dict(flip=-62, z=-.08, flz=.10, frz=.10, flp=30, frp=30)), (2.35, dict(flip=0, z=0, flz=0, frz=0, flp=0, frp=0)), (2.75, N)], [('sq', .3, 2.4, S_(5.5, .02)), ('roll', .95, 2.3, S_(1.5, 9)), ('flz', 1.0, 2.3, S_(3, .06)), ('frz', 1.0, 2.3, S_(3, .06, pi))], [tx('pink', 'ㅋ', .40, fly(-.66, .3, -.1, .45, .9, 1)), tx('pink', 'ㅋ', .44, fly(.66, .3, .1, .45, 1.4, 1))])
A('proud', '뿌듯', '수익', 2.5, [(0, dict(sq=.05)), (.2, dict(**hh('hip'), nod=-9, sq=-.05, happy=1, smile=1.4, brow=.8)), (1.95, N)], [('sq', .4, 1.95, S_(1.3, .015))], [star(.11, mark(-.60, .58, .4)), star(.08, mark(.62, .70, .6)), star(.06, mark(.50, .86, .75))])
A('strut', '으스대며 걷기', '수익', 3.0, [(0, dict(**hh('hip'))), (.2, dict(nod=-8, happy=1, smile=1.4, brow=.8)), (2.5, N)], [(c, .2, 2.5, f) for c, _, _, f in step(1.7, .09, 24)] + [('yaw', .2, 2.5, S_(1.7, 7))], [('shades', .30, 'b', lambda t, T: (0, -.67, .05, pop(t, .25, T - .6), 0, 0, 0))])
A('rise', '올랐다', '수익', 2.6, [(0, dict(sq=.12, nod=6, **hh('low'))), (.3, dict(sq=-.07, nod=-9, ly=1, **h('hip', 'up'), **{**JOY, 'happy': 0, 'wide': .5})), (2.05, N)], hop(.4, .34, .09, 3, .08), [('s:pink:up', .17, 'r', lambda t, T: (-.66, -.4, .15 + .62 * ss(.35, 1.0, t), pop(t, .28, T - .5), 0, 0, 0))])
A('coin_in', '동전 쏙', '매수', 2.9, [(0, dict(cz=1.25, ly=1, wide=.6, open=.3, nod=-5, **hh('out'))), (.80, dict(cz=0)), (.98, dict(sq=.13, **hh('low'), wide=1, ly=0)), (1.18, dict(sq=-.05, **hh('hi'), wide=0, nod=0, **JOY)), (2.35, N)], hop(1.22, .32, .10, 2, .10), STARS(1.0) + [hrt(.10, fly(.52, .55, .1, .4, 1.3, 1.0))])
A('coinrain', '동전 비', '수익', 3.2, [(0, dict(ly=1, wide=.7, open=.4, **hh('out'))), (.4, dict(**hh('up'), ly=1, **{**JOY, 'happy': 0})), (1.4, dict(happy=1)), (2.6, N)], [('x', .4, 2.5, S_(1.2, .08)), ('lean', .4, 2.5, S_(1.2, 5))], [('coin', .085, 'r', (lambda i: lambda t, T: ((lambda u: (.95 * math.sin(i * 2.4), -.5 + .5 * (i % 3), 1.15 - 1.75 * u * u - .1 * u, (1 if 0 < u < 1 else 0) * (1 - ss(.9, 1, u)), 300 * u + 40 * i, 0, 60 * i))((t - .15 - .13 * i) / .85)))(i)) for i in range(15)])
A('moneyfan', '지폐 부채질', '수익', 2.9, [(0, ANT), (.2, dict(**h('hip', 'hi'), lean=-4, nod=-5, happy=1, smile=1.4, brow=.8)), (2.4, N)], [('hrx', .4, 2.4, S_(2.4, .09)), ('hrz', .4, 2.4, S_(2.4, .03, 1))], [('fan', .155, 'R', held(.25, .55, .02, -.10, .16, 0, 0, 0, 16))])
A('moneycount', '지폐 세기', '수익', 3.0, [(0, dict(**hh('chest'))), (.2, dict(**h('holdc', 'holdc'), nod=9, ly=-.9, smile=1.3, brow=.4)), (2.4, dict(**hh('hi'), **JOY)), (2.7, N)], [('hrx', .4, 2.3, AB(4.5, .20)), ('hrz', .4, 2.3, AB(4.5, .06))], [('bill', .19, 'r', lambda t, T: (0, -.93, -.36, pop(t, .25, T - .72), 0, -12, 0))] + [('bill', .17, 'r', (lambda i: lambda t, T: ((lambda u: (.08 + .55 * u, -.95, -.33 + .22 * math.sin(pi * u) - .3 * u * u, 1 if 0 < u < 1 else 0, 50 * u, 0, 40 * u))((t - .45 - .24 * i) / .5)))(i)) for i in range(7)])
A('hugcoin', '동전 꼭 껴안기', '수익', 2.8, [(0, dict(**hh('out'), wide=.4)), (.25, dict(**h('chest', 'chest'), happy=1, smile=1.4, lean=-6)), (2.3, N)], [('lean', .5, 2.25, S_(1.0, 5)), ('sq', .5, 2.25, S_(1.0, .015))], [('coin', .24, 'r', lambda t, T: (0, -.80, -.24, pop(t, .12, T - .55), 6 * math.sin(3 * t), 0, 0)), hrt(.09, fly(-.5, .5, -.1, .4, .6, 1.1)), hrt(.08, fly(.5, .5, .1, .4, 1.2, 1.1))])
A('heart', '하트 날리기', '감사', 2.4, [(0, dict(**h('hip', 'mouth'), sleepy=0)), (.25, dict(mw=.5, open=.12, happy=1, nod=4)), (.7, dict(**h('hip', 'fwd'), mw=1, nod=-4, **JOY)), (1.9, N)], [], [hrt(.05, lambda t, T: (.25 + .25 * ss(.7, 1.7, t), -.75 - 1.4 * ss(.7, 1.7, t), -.15 + .45 * ss(.7, 1.7, t), pop(t, .62, 1.75) * (1 + 3.2 * ss(.7, 1.7, t)), 8 * math.sin(6 * t), 0, 0))])
A('crown', '왕관 쓰기', '최고기록', 2.7, [(0, dict(ly=1, wide=.5, **hh('low'))), (.55, dict(sq=.09)), (.7, dict(**hh('hip'), nod=-7, sq=-.04, happy=1, smile=1.5, brow=.8)), (2.2, N)], [], [('crown', .26, 'b', lambda t, T: (0, -.03, .70 + .75 * (1 - ss(.05, .55, t)) ** 2, pop(t, .03, T - .45), 0, -4, 0))] + STARS(.7))
A('trophy', '트로피 번쩍', '최고기록', 2.6, [(0, dict(sq=.12, **hh('belly2'))), (.3, dict(**hh('top'), sq=-.07, **JOY)), (2.05, N)], hop(.35, .34, .12, 3, .10), [('trophy', .24, 'r', lambda t, T: ((lambda k: (0, -.66 + .40 * k, -.18 + 1.05 * k, pop(t, .05, T - .5), 5 * math.sin(6 * t), 0, 0))(ss(.25, .6, t))))] + STARS(.6))
A('party', '폭죽 팡', '축하', 2.6, [(0, dict(**h('hip', 'chest'))), (.3, dict(**h('cheek', 'fwdup'), sq=.05, wide=.5, brow=.7)), (.72, dict(**h('up', 'hi'), sq=-.07, lean=-4, **JOY)), (2.05, N)], hop(.8, .34, .12, 2, .10), [('popper', .20, 'R', held(.15, .55, .02, -.10, .10, 18, 0, 0))] + BITS(.72, 14))
A('flex', '알통 자랑', '수익', 2.4, [(0, dict(sq=.08)), (.2, dict(**hh('hi'), sq=-.05, brow=-.5, smile=1.2)), (.8, dict(**hh('ear'), lean=6, happy=1)), (1.3, dict(lean=-6)), (1.9, N)], [('hlz', .4, 1.9, S_(3, .03)), ('hrz', .4, 1.9, S_(3, .03))], [star(.10, mark(-.86, .52, .5, .6)), star(.10, mark(.86, .52, .7, .6))])
A('bounce', '통통 튀기', '전환', 2.2, [(0, dict(sq=.12, **hh('out'))), (.2, dict(happy=1, open=.4, smile=1.4)), (1.75, N)], hop(.2, .38, .22, 4, .16) + [('hlz', .2, 1.75, AB(2.63, .16)), ('hrz', .2, 1.75, AB(2.63, .16))])
A('roll', '데굴 구르기', '전환', 2.4, [(0, dict(sq=.08, lean=-8, **hh('chest'))), (.28, dict(roll=360, x=0, happy=1, open=.4, flz=.06, frz=.06, lean=0)), (1.65, dict(roll=360, **{k: v for k, v in {**N0, **hh('hi'), **JOY}.items() if k != 'roll'})), (2.0, dict(roll=360, **{k: v for k, v in N0.items() if k != 'roll'}))], [('z', .3, 1.2, AB(1.1, .12)), ('x', .3, 1.3, lambda t: .22 * math.sin(2 * pi * t))], STARS(1.35)[:2])
# ============================================================ 손실
A('fall', '떨어졌다', '손실', 2.7, [(0, dict(ly=.9, wide=.6, **h(None, 'hi'))), (.45, dict(**hh('cheek'), wide=1, open=.5, mw=.6, smile=0, brow=1)), (.95, dict(**hh('low'), sq=.10, nod=9, **SADF)), (2.2, N)], [], [('s:plum:down', .17, 'r', lambda t, T: (-.66, -.4, .85 - .66 * ss(.3, .85, t), pop(t, .15, T - .5), 0, 0, 0))])
A('sad', '시무룩', '손실', 2.9, [(0, {}), (.2, dict(**hh('low'), nod=11, sq=.07, **SADF)), (1.2, dict(lean=5, lx=-.6)), (2.4, N)], [('frp', .9, 2.2, AB(1.5, 22)), ('sq', .3, 2.3, S_(.6, .02))])
A('cry', '훌쩍훌쩍', '손실', 2.9, [(0, {}), (.2, dict(**hh('eye'), nod=7, sq=.05, **CRY)), (2.4, N)], [('hlx', .4, 2.3, S_(3, .03)), ('hrx', .4, 2.3, S_(3, -.03)), ('sq', .4, 2.3, S_(3, .018))], [('drop', .05, 'b', tear(-1, 0)), ('drop', .05, 'b', tear(1, .1)), ('drop', .04, 'b', tear(-1, .3)), ('drop', .04, 'b', tear(1, .4))])
A('wail', '으앙 대성통곡', '손실', 2.8, [(0, dict(sq=.08)), (.2, dict(**hh('out'), nod=-10, **{**CRY, 'open': 1.}, sq=-.03)), (2.3, N)], [('hlz', .3, 2.25, S_(4, .10)), ('hrz', .3, 2.25, S_(4, .10, pi)), ('open', .3, 2.25, S_(4, .12)), ('flz', .3, 2.25, lambda t: .08 * max(0, math.sin(2 * pi * 4 * t))), ('frz', .3, 2.25, lambda t: .08 * max(0, -math.sin(2 * pi * 4 * t)))], [('drop', .06, 'r', (lambda i: lambda t, T: ((lambda u: ((1 if i % 2 else -1) * (.30 + .75 * u), -.62, .10 + .75 * u - 1.35 * u * u, pop(t, .35, T - .7) * ss(0, .15, u) * (1 - ss(.85, 1, u)), (1 if i % 2 else -1) * (-50 + 130 * u), 0, 0))(((t - .1 * i) % .55) / .55)))(i)) for i in range(8)])
A('panic', '허둥지둥', '손실', 2.4, [(0, dict(sq=.08)), (.15, dict(**hh('head'), **WOW, tilt=.8)), (1.9, N)], [('x', .2, 1.9, S_(2.2, .13)), ('lean', .2, 1.9, S_(2.2, 7)), ('yaw', .2, 1.9, S_(4.4, 6)), ('hlz', .2, 1.9, S_(6, .04)), ('hrz', .2, 1.9, S_(6, .04, pi))] + [(c, .2, 1.9, f) for c, _, _, f in step(4.4, .09, 18) if c[0] == 'f'], [('drop', .055, 'r', fly(s * .5, .52, s * .28, .22, a, .5, 0)) for s, a in ((-1, .3), (1, .45), (-1, .9), (1, 1.05), (-1, 1.45))])
A('runpanic', '우당탕 달리기', '손실', 2.6, [(0, dict(sq=.08, lean=-6)), (.2, dict(yaw=-38, nod=8, **hh('up'), **WOW, tilt=.8)), (1.05, dict(yaw=38)), (2.05, N)], [(c, .2, 2.05, f) for c, _, _, f in step(4.2, .13, 34)] + [('x', .2, 2.05, S_(.56, -.26)), ('hlx', .2, 2.05, S_(4.2, .08)), ('hrx', .2, 2.05, S_(4.2, .08, pi))], [('drop', .05, 'r', fly(s * .5, .55, s * .3, .2, a, .5, 0)) for s, a in ((1, .4), (1, .8), (-1, 1.3), (-1, 1.7))])
A('shiver', '덜덜', '손실', 2.6, [(0, {}), (.2, dict(**hh('chest'), sq=.08, wide=.6, tilt=1, smile=-.5, open=.12, el=.7, er=.7)), (2.1, N)], [('x', .25, 2.1, S_(11, .010)), ('lean', .25, 2.1, S_(11, .7)), ('hlz', .25, 2.1, S_(11, .012)), ('hrz', .25, 2.1, S_(11, .012, 1))], [('drop', .055, 'b', lambda t, T: (.42, -.50, .32 - .14 * ss(.5, 1.8, t), pop(t, .45, T - .6), 0, 0, 0))])
A('facepalm', '이마 짚기', '손실', 2.6, [(0, dict(**h(None, 'out'), nod=-4)), (.25, dict(**h('hip', 'brow'), nod=11, sleepy=1, tilt=.6, smile=-.5, lean=3, sq=.05)), (2.1, N)], [('yaw', .6, 1.9, S_(1.5, 5))], [('drop', .06, 'b', lambda t, T: (-.42, -.48, .34 - .14 * ss(.5, 1.7, t), pop(t, .5, T - .6), 0, 0, 0))])
A('headbang', '머리 쥐어뜯기', '손실', 2.5, [(0, dict(sq=.06)), (.2, dict(**hh('head'), sleepy=1, tilt=-.8, smile=-.8, open=.4, mw=1.2)), (2.0, N)], [('yaw', .3, 2.0, S_(2.6, 13)), ('lean', .3, 2.0, S_(2.6, 5, 1)), ('sq', .3, 2.0, S_(5.2, .02))])
A('dizzy', '어질어질', '손실', 3.0, [(0, {}), (.2, dict(**h('out', 'head'), sleepy=1, tilt=.8, smile=-.4, open=.25, mw=.8)), (2.5, N)], [('lean', .25, 2.5, S_(.95, 11)), ('nod', .25, 2.5, S_(.95, 7, pi / 2)), ('x', .25, 2.5, S_(.95, .07))], [star(.085, orb(i, 3)) for i in range(3)])
A('faint', '벌러덩', '손실', 3.0, [(0, dict(**WOW)), (.35, dict(**hh('wide'), sleepy=1, smile=-.4, open=.3, wide=0)), (.5, dict(flip=-82, z=-.09, flz=.08, frz=.08)), (2.3, dict(flip=0, z=0, flz=0, frz=0, sq=.05)), (2.6, N)], [('sq', .85, 1.5, lambda t: .10 * math.exp(-6 * t) * math.cos(18 * t), 0)], [star(.075, (lambda i: lambda t, T: (.30 * math.cos(4 * t + 2.1 * i), -.45 + .1 * math.sin(4 * t + 2.1 * i), .62, pop(t, 1.0, T - .8), 60 * t, 0, 0))(i)) for i in range(3)])
A('coin_out', '동전 퐁 나감', '매도', 3.0, [(0, dict(sq=.12, sleepy=1, **hh('chest'))), (.45, dict(cz=3.6, cr=500, sq=-.09, ly=1, sleepy=0, **hh('hi'), **WOW)), (1.15, dict(**hh('low'), wide=0, open=0, sq=.06, nod=7, **SADF)), (2.1, dict(cz=0, cr=720, ly=.4)), (2.45, dict(cr=720, **{k: v for k, v in N0.items() if k != 'cr'}))])
A('empty', '탈탈 털기', '손실', 3.0, [(0, dict(cz=2.8, sq=.05)), (.3, dict(**hh('head'), lean=0, sleepy=0, ly=.9, brow=.6, smile=-.2)), (.9, dict(roll=0, nod=4)), (1.9, dict(**hh('wide'), smile=-.7, tilt=1, ly=0)), (2.35, dict(cz=0)), (2.6, N)], [('lean', .4, 1.75, S_(4.5, 8)), ('z', .4, 1.75, AB(4.5, .06)), ('sq', .4, 1.75, S_(4.5, .03))], [('t:plum:0원', .30, 'r', mark(.0, 1.0, 1.75, .85, 0))])
A('rain', '비 맞기', '손실', 3.0, [(0, dict(ly=.8)), (.3, dict(**hh('low'), nod=9, sq=.06, **SADF)), (2.5, N)], [('sq', .4, 2.4, S_(1, .012))], [('cloud', .30, 'r', lambda t, T: (0, -.10, 1.02 + .015 * math.sin(2 * t), pop(t, .12, T - .55), 0, 0, 0))] + [('drop', .038, 'r', rain(x, a)) for x, a in ((-.32, 0), (-.12, .2), (.1, .07), (.3, .3), (-.22, .38), (.2, .45))])
A('umbrella', '우산 쓰기', '방어', 3.0, [(0, dict(ly=.7, wide=.4)), (.25, dict(**h('hip', (.66, -.46, -.06)), smile=1.1, lx=.5, ly=.5)), (2.5, N)], [('lean', .4, 2.4, S_(.8, 2.5))], [('umb', .56, 'r', lambda t, T: (.60, -.56, .70, pop(t, .15, T - .55), 7 + 4 * math.sin(2 * t), 0, 0))] + [('drop', .035, 'r', (lambda x, a: lambda t, T: ((lambda u: (x, -.5, 1.25 - 1.7 * u, pop(t, .3, T - .7) * (1 - ss(.85, 1, u)), 0, 0, 0))(((t - a) % .55) / .55)))(x, a)) for x, a in ((-.95, 0), (-.72, .3), (1.05, .15), (.98, .42))])
A('deflate', '푸쉬식 바람 빠짐', '손실', 2.9, [(0, dict(sq=-.06, open=.2)), (.3, dict(sq=.30, **hh('floor'), sleepy=1, tilt=.8, smile=-.5, mw=.6, open=.25, el=1, er=1, nod=6)), (1.9, dict(sq=-.06, sleepy=0, wide=.4, open=0)), (2.3, N)], [('sq', .4, 1.8, S_(1.4, .02))], [('cloud', .07, 'r', fly(s * .1, -.2, s * .45, .15, a, .8, 0, -.75)) for s, a in ((1, .45), (-1, .7), (1, 1.0))])
A('sulk', '삐져서 돌아앉기', '손실', 3.0, [(0, dict(brow=-.6, tilt=-.8, smile=-.6)), (.4, dict(spin=150, **hh('chest'), sq=.05, nod=6)), (1.35, dict(yaw=24)), (1.9, dict(yaw=0)), (2.15, dict(spin=0, tilt=-.3, smile=-.2)), (2.6, N)], [('frp', 1.0, 2.0, AB(2.5, 20))])
A('kneel', '털썩', '손실', 2.9, [(0, dict(**WOW)), (.35, dict(z=-.10, sq=.12, nod=20, **hh('floor'), sleepy=1, tilt=1, smile=-.8, wide=0, open=.1, flp=-25, frp=-25, y=-.04)), (2.25, dict(z=0, sq=-.03, nod=0, flp=0, frp=0)), (2.5, N)], [('nod', .8, 2.1, S_(.8, 3))], [tx('plum', '...', .46, mark(.0, .92, .8, .8, 0))])
A('hide', '얼굴 가리기', '손실', 2.6, [(0, dict(**WOW)), (.25, dict(**h('eye', 'eye'), wide=0, sleepy=1, sq=.09, open=0, smile=-.3, ea=-.5)), (1.2, dict(**h('eye', 'chin'), sleepy=0, br=0, bl=1, brow=.8, ly=.1)), (2.1, N)], [('sq', .3, 1.2, S_(7, .008))])
A('sweat', '식은땀', '손실', 2.6, [(0, {}), (.2, dict(**h('low', 'cheek'), lx=.9, smile=.5, mw=1.2, tilt=.6, brow=.4, open=.08)), (1.2, dict(lx=-.9)), (2.1, N)], [('hrz', .4, 2, S_(2.4, .03))], [('drop', .06, 'b', lambda t, T: (-.44, -.47, .36 - .26 * ss(.35, 2.0, t), pop(t, .3, T - .5), 0, 0, 0)), ('drop', .045, 'b', lambda t, T: (-.34, -.52, .30 - .2 * ss(.8, 2.1, t), pop(t, .75, T - .5), 0, 0, 0))])
A('angry', '씩씩', '손실', 2.5, [(0, dict(sq=.06)), (.2, dict(**hh('hip'), tilt=-1.4, brow=-.5, smile=-.8, open=.15, mw=1.1, nod=4)), (2.0, N)], [('sq', .3, 2.0, S_(3, .035)), ('flz', .3, 2.0, lambda t: .10 * max(0, math.sin(2 * pi * 2.4 * t)))], [('cloud', .08, 'r', fly(s * .55, .45, s * .28, .22, a, .6, 0)) for s, a in ((-1, .35), (1, .35), (-1, 1.05), (1, 1.05))])
# ============================================================ 고민·질문·분석
A('think', '생각 중', '고민', 3.0, [(0, {}), (.2, dict(**h('belly', 'chin'), lean=6, lx=-.6, ly=.8, brow=.4, smile=.5)), (1.5, dict(lx=.5, ly=.9, lean=3)), (2.5, N)], [('hrz', .5, 2.4, S_(1.8, .015))], [tx('plum', '?', .46, mark(-.60, .84, .55, .5, -10))])
A('pace', '왔다 갔다 고민', '고민', 3.6, [(0, dict(**h('back', 'chin'))), (.2, dict(yaw=-32, brow=-.3, smile=.3, ly=-.4)), (1.6, dict(yaw=32)), (3.1, N)], [(c, .2, 3.1, f) for c, _, _, f in step(1.9, .07, 20)] + [('x', .2, 3.1, S_(.345, -.24))])
A('ask', '갸웃', '질문', 2.5, [(0, dict(lean=-3)), (.15, dict(lean=12, lx=.2, ly=.3, brow=.9, tilt=.3, smile=.8, el=.5, er=-.3, **h('low', 'cheek'))), (2.0, N)], [], [tx('pink', '?', .50, mark(.62, .84, .3))])
A('shrug', '어깨 으쓱', '질문', 2.3, [(0, dict(sq=.06)), (.18, dict(**hh('wide'), sq=-.05, lean=5, brow=1, tilt=.5, smile=-.1, lx=.3, el=.3, er=.3)), (1.75, N)], [], [tx('pink', '?', .44, mark(-.62, .84, .35, .55, -8))])
A('weigh', '저울질', '비교', 3.2, [(0, {}), (.2, dict(**hh('wide'), brow=.3, smile=.6)), (2.7, N)], [('hlz', .35, 2.7, S_(.85, .20)), ('hrz', .35, 2.7, S_(.85, -.20)), ('lean', .35, 2.7, S_(.85, 6)), ('lx', .35, 2.7, S_(.85, .9, pi))], [('coin', .10, 'L', held(.25, .55, 0, -.02, .19)), ('bill', .13, 'R', held(.35, .55, 0, -.02, .15))])
A('around', '두리번', '고민', 3.0, [(0, {}), (.2, dict(**h('low', 'brow'), yaw=30, lx=.8, brow=.5)), (1.2, dict(**h('brow', 'low'), yaw=-30, lx=-.8)), (2.4, N)], [])
A('magnify', '돋보기로 살피기', '분석', 3.2, [(0, {}), (.25, dict(**h('hip', (.40, -.60, -.10)), nod=8, brow=.7, bl=.7, smile=.6)), (1.2, dict(yaw=-14, hrx=.20)), (2.0, dict(yaw=12, hrx=.42)), (2.7, N)], [('y', .4, 2.6, S_(.9, .04))], [('lens', .25, 'R', held(.2, .55, .06, -.22, .30))])
A('chart', '차트 보여주기', '분석', 3.0, [(0, dict(**hh('chest'))), (.2, dict(**h('chest', 'fwd'), lean=-4, **GLAD)), (2.5, N)], [('hrz', .4, 2.4, S_(1.2, .02))], [('phone', .235, 'r', lambda t, T: (.02, -.94, -.27, pop(t, .15, T - .55), 3 * math.sin(2 * t), -6, 0))])
A('phone', '폰으로 확인', '분석', 3.2, [(0, dict(**hh('chest'))), (.2, dict(**h('belly2', 'holdc'), nod=9, ly=-.8, lx=.1, smile=.7, brow=.2)), (1.5, dict(brow=.6)), (2.7, N)], [('hlx', .5, 2.4, AB(2.6, .04)), ('hlz', .5, 2.4, AB(2.6, .06))], [('back', .15, 'r', lambda t, T: (.17, -.94, -.31, pop(t, .2, T - .55), -8, 14, 0))])
A('phoneshock', '폰 보고 깜짝', '손실', 2.9, [(0, dict(**hh('chest'))), (.2, dict(**h('belly2', 'holdc'), nod=9, ly=-.8, smile=.8)), (1.05, dict(**h('cheek', 'chest'), nod=-7, ly=-.3, sq=-.06, **WOW, tilt=.6)), (2.4, N)], [('x', 1.1, 2.0, S_(10, .008))] + hop(1.05, .26, .09, 1, .1), [('back', .15, 'r', lambda t, T: (.17, -.94, -.31 - .03 * ss(1.05, 1.2, t), pop(t, .2, T - .5), -8, 14, 0)), tx('pink', '!', .52, mark(-.60, .86, 1.08, .55))])
A('phonejoy', '폰 보고 방긋', '수익', 2.9, [(0, dict(**hh('chest'))), (.2, dict(**h('belly2', 'holdc'), nod=9, ly=-.8, smile=.8)), (1.05, dict(**h('up', 'holdc'), nod=-5, ly=-.2, sq=-.05, **JOY)), (2.4, N)], hop(1.08, .32, .13, 3, .1), [('back', .15, 'r', lambda t, T: (.17, -.94, -.31 + (.13 * abs(math.sin(pi * (t - 1.08) / .32)) if 1.08 < t < 2.04 else 0), pop(t, .2, T - .5), -8, 14, 0))] + STARS(1.15))
A('calc', '계산기 톡톡', '분석', 3.0, [(0, dict(**hh('chest'))), (.2, dict(**h('holdc', 'chest'), nod=10, ly=-.9, brow=-.2, smile=.5)), (2.1, dict(nod=0, ly=0, **h('holdc', 'hi'), wide=.6, brow=.8, open=.3)), (2.6, N)], [('hrz', .4, 2.0, AB(3.6, -.10)), ('hrx', .4, 2.0, S_(1.4, .06))], [('calc', .20, 'r', lambda t, T: (-.04, -.94, -.38, pop(t, .15, T - .55), 0, -20, 0))])
A('news', '신문 읽기', '뉴스', 3.2, [(0, dict(**hh('chest'))), (.2, dict(**hh('hold'), nod=6, ly=-.5, lx=-.6, smile=.6)), (1.0, dict(lx=.6)), (1.05, dict(lx=-.6, ly=-.7)), (1.8, dict(lx=.6)), (2.7, N)], [], [('news', .30, 'r', lambda t, T: (0, -.90, -.24, pop(t, .15, T - .5), 0, -14, 0))])
A('scratch', '머리 긁적', '고민', 2.5, [(0, {}), (.2, dict(**h('low', 'head'), lean=-5, lx=-.6, ly=.5, smile=.5, brow=.5, tilt=.4)), (2.0, N)], [('hrx', .35, 2.0, S_(5, .035)), ('hrz', .35, 2.0, S_(5, .02, 1)), ('er', .35, 2.0, S_(5, .3))])
A('doubt', '의심의 눈초리', '의심', 2.7, [(0, {}), (.2, dict(**hh('chest'), bl=.55, br=.55, brow=-.2, tilt=-.6, smile=.2, lx=.8, lean=-4)), (1.3, dict(lx=-.8, lean=4)), (2.2, N)], [])
A('peek', '빼꼼', '궁금증', 2.6, [(0, dict(lean=-4)), (.2, dict(lean=17, x=.12, lx=.7, brow=.9, wide=.4, smile=.9, el=.6, **h('low', 'cheek'))), (2.0, N)], [], [tx('pink', '?', .44, mark(-.58, .88, .5, .5, -12))])
A('wow', '깜짝', '놀람', 2.2, [(0, dict(sq=.12)), (.12, dict(**hh('cheek'), **WOW, sq=-.10, nod=-5)), (1.6, N)], hop(.14, .30, .16, 1, .14), [tx('pink', '!', .52, mark(.60, .86, .18, .6))])
A('listen', '귀 기울이기', '소문', 2.6, [(0, {}), (.2, dict(**h('hip', 'ear'), lean=-11, lx=.8, ly=.2, brow=.7, smile=.8, er=-.6)), (2.1, N)], [('er', .5, 2.0, S_(2, .25))])
A('idea', '아하', '발견', 2.4, [(0, dict(**h('hip', 'chin'), ly=.6, smile=.5)), (.55, dict(**h('hip', 'top'), sq=-.07, wide=.6, open=.5, smile=1.4, brow=1)), (1.85, N)], hop(.57, .30, .11, 1), [star(.13, mark(.0, 1.02, .6, .55, 0))])
# ============================================================ 설명·대답
A('explain', '설명하기', '설명', 2.4, [(0, {}), (.15, dict(**h('hip', 'fwd'), lean=-3, brow=.3)), (1.0, dict(**h('fwd', 'chest'), lean=3)), (1.9, N)], [('hrz', .3, 1.8, S_(2.2, .03)), ('hlz', .3, 1.8, S_(2.2, .03, 1))])
A('open', '두 손 펼치기', '설명', 2.3, [(0, dict(**hh('chest'))), (.18, dict(**hh('side'), sq=-.03, brow=.5, **{k: v for k, v in GLAD.items() if k != 'brow'})), (1.8, N)], [('hlz', .4, 1.8, S_(1.5, .025)), ('hrz', .4, 1.8, S_(1.5, .025))])
A('point', '콕 짚기', '설명', 2.2, [(0, ANT), (.16, dict(**h('hip', 'fwdup'), lean=-3, brow=.6, smile=1.1)), (.55, dict(hry=-.50)), (.72, dict(hry=-.74)), (.95, dict(hry=-.50)), (1.12, dict(hry=-.74)), (1.7, N)], [])
A('pointup', '위를 가리키기', '설명', 2.3, [(0, ANT), (.18, dict(**h('hip', 'top'), nod=-7, ly=1, brow=.8, **{k: v for k, v in GLAD.items() if k != 'brow'})), (1.8, N)], [('hrz', .4, 1.7, S_(2.4, .035))])
A('side', '옆 가리키기', '소개', 2.6, [(0, dict(**h(None, 'chest'))), (.18, dict(**h('hip', 'side'), lean=6, lx=1, brow=.6, **{k: v for k, v in GLAD.items() if k != 'brow'})), (1.2, dict(lx=0)), (2.1, N)], [('hrx', .4, 2.0, S_(1.8, .03))])
A('side_l', '반대쪽 가리키기', '소개', 2.6, [(0, dict(**h('chest', None))), (.18, dict(**h('side', 'hip'), lean=-6, lx=-1, brow=.6, **{k: v for k, v in GLAD.items() if k != 'brow'})), (1.2, dict(lx=0)), (2.1, N)], [('hlx', .4, 2.0, S_(1.8, .03))])
A('present', '짜잔', '소개', 2.5, [(0, dict(sq=.10, **hh('chest'))), (.2, dict(**hh('wide'), sq=-.06, lean=-4, **JOY)), (2.0, N)], [], STARS(.28))
A('beat', '박자 맞춰 강조', '설명', 2.1, [(0, {}), (.12, dict(**hh('chest'), brow=.3)), (1.6, N)], [('hlz', .15, 1.6, AB(2.6, .11)), ('hrz', .15, 1.6, AB(2.6, .11)), ('nod', .15, 1.6, AB(2.6, 4))])
A('count', '하나 둘 셋', '설명', 2.9, [(0, {}), (.15, dict(**h('hip', 'hi'), brow=.4, **{k: v for k, v in GLAD.items() if k != 'brow'})), (2.4, N)], [('hrz', .15, 2.3, lambda t: .10 * abs(math.sin(pi * t / .62)) if t < 1.86 else 0), ('nod', .15, 2.3, lambda t: 5 * abs(math.sin(pi * t / .62)) if t < 1.86 else 0)], [tx('pink', '1', .50, lambda t, T: (-.62, -.4, .78, pop(t, .2, .66), 0, 0, 0)), tx('pink', '2', .50, lambda t, T: (-.62, -.4, .78, pop(t, .82, 1.28), 0, 0, 0)), tx('pink', '3', .50, lambda t, T: (-.62, -.4, .78, pop(t, 1.44, 2.3), 0, 0, 0))])
A('yes', '끄덕', '긍정', 2.0, [(0, dict(nod=-4)), (.15, dict(**GLAD, **hh('hip'))), (1.5, N)], [('nod', .15, 1.5, lambda t: 12 * abs(math.sin(pi * t * 1.9))), ('sq', .15, 1.5, S_(1.9, .02))], [('s:pink:ok', .19, 'r', mark(.62, .74, .35, .5))])
A('no', '절레절레', '부정', 2.2, [(0, {}), (.15, dict(sleepy=1, tilt=-.3, smile=-.3, **hh('chest'))), (1.7, N)], [('yaw', .15, 1.7, S_(1.9, 20)), ('hlx', .15, 1.7, S_(1.9, .05)), ('hrx', .15, 1.7, S_(1.9, -.05))], [('s:plum:x', .13, 'r', mark(.64, .76, .35, .5, 0))])
A('stop', '잠깐 멈춰', '경고', 2.1, [(0, ANT), (.15, dict(**h('hip', 'push'), sq=-.03, tilt=-.8, brow=-.1, smile=-.2, open=.3, mw=.7)), (1.6, N)], [])
A('sign_o', 'O 팻말', '퀴즈', 2.5, [(0, dict(sq=.10, **h('hip', 'low'))), (.2, dict(**h('hip', 'hi'), sq=-.05, **JOY)), (2.0, N)], hop(.25, .32, .10, 2, .1), [('O', .24, 'R', held(.12, .5, 0, -.10, .40, 0, 0, 0, 5))])
A('sign_x', 'X 팻말', '퀴즈', 2.5, [(0, dict(sq=.10, **h('hip', 'low'))), (.2, dict(**h('hip', 'hi'), tilt=-.7, smile=-.6, brow=.1)), (2.0, N)], [('yaw', .4, 1.8, S_(1.6, 9))], [('X', .24, 'R', held(.12, .5, 0, -.10, .40, 0, 0, 0, 5))])
A('mega', '확성기로 외치기', '알림', 2.6, [(0, dict(**h('hip', 'chest'))), (.2, dict(**h('hip', (.24, -.68, -.20)), nod=-5, brow=.6, open=.6, smile=.8)), (2.1, N)], [('sq', .3, 2.0, S_(3.2, .03)), ('open', .3, 2.0, S_(3.2, .25))], [('mega', .24, 'r', lambda t, T: (.03, -.86, -.20, pop(t, .15, T - .55), 0, -8, 10)), tx('pink', '!', .40, mark(-.62, .62, .5, .6, -14)), tx('pink', '!', .46, mark(-.48, .84, .7, .6, -8))])
A('whisper', '속닥속닥', '소문', 2.7, [(0, {}), (.2, dict(**h('low', 'cheek'), lean=-9, lx=.9, brow=.4, smile=1.1, mw=.7)), (2.2, N)], [('open', .4, 2.0, AB(4, .22)), ('hry', .4, 2.0, S_(4, .008))], [tx('plum', '...', .42, mark(.70, .40, .5, .6, 0))])
A('shh', '쉿 비밀', '내일 공개', 2.6, [(0, {}), (.2, dict(**h('hip', 'mouth'), nod=5, brow=.5, smile=1.1, mw=.6, bl=.0, y=-.05)), (1.2, dict(bl=1, lean=-5)), (1.55, dict(bl=0)), (2.1, N)], [], [tx('plum', '...', .46, mark(-.60, .84, .5, .5, 0))])
A('wink', '윙크', '인사', 2.0, [(0, {}), (.2, dict(**h('hip', 'cheek'), lean=-8, smile=1.5, open=.2, brow=.4)), (.45, dict(bl=1)), (1.05, dict(bl=0)), (1.5, N)], [], [star(.11, fly(.45, .10, .22, .22, .5, .8))])
# ============================================================ 생활·계절
A('stretch', '기지개', '아침', 3.0, [(0, dict(sq=.08, sleepy=.7)), (.35, dict(**hh('top'), sq=-.13, sleepy=1, open=.5, mw=.8, nod=-7)), (1.4, dict(lean=9)), (1.9, dict(lean=-6)), (2.2, dict(lean=0, sq=.07, **hh('low'), sleepy=0, open=0)), (2.5, N)])
A('yawn', '하품', '아침', 2.8, [(0, dict(sleepy=.5)), (.3, dict(**h('low', 'mouth'), nod=-9, sleepy=1, open=1, mw=.75, sq=-.06, smile=.4)), (1.5, dict(nod=4, open=0, sleepy=.6, sq=.04)), (2.2, N)], [], [('drop', .035, 'b', lambda t, T: (-.33, -.60, .02, pop(t, 1.0, T - .9), 0, 0, 0))])
A('doze', '꾸벅꾸벅', '휴장', 3.6, [(0, dict(sleepy=.8)), (.3, dict(sleepy=1, nod=9, sq=.04, smile=.5, **hh('low'))), (1.1, dict(nod=17, lean=4)), (1.6, dict(nod=7, lean=0)), (2.2, dict(nod=19, lean=-4)), (2.55, dict(nod=-6, lean=0, sleepy=0, wide=1, open=.3, mw=.6, sq=-.05)), (3.1, N)], [], [tx('plum', 'Z', .28, fly(.46, .55, .14, .3, .4, 1.0)), tx('plum', 'Z', .38, fly(.54, .58, .24, .3, .95, 1.1)), tx('plum', 'Z', .30, fly(.48, .56, .12, .32, 1.6, .85))])
A('sleep', '엎드려 쿨쿨', '휴장', 4.0, [(0, dict(sleepy=.6)), (.3, dict(z=-.10, sq=.20, nod=12, **hh('floor'), sleepy=1, smile=.8, el=.8, er=.8, flp=-20, frp=-20, y=-.03)), (3.3, dict(z=0, sq=-.04, sleepy=0, nod=0, flp=0, frp=0)), (3.6, N)], [('sq', .8, 3.2, S_(.55, .035))], [('pillow', .42, 'r', lambda t, T: (0, -.52, -.60, pop(t, .15, T - .75), 0, 0, 0)), tx('plum', 'Z', .28, fly(.50, .35, .14, .32, .8, 1.1)), tx('plum', 'Z', .38, fly(.56, .38, .24, .34, 1.5, 1.2)), tx('plum', 'Z', .30, fly(.50, .36, .14, .32, 2.3, 1.0))])
A('coffee', '커피 한 모금', '아침', 3.0, [(0, dict(**hh('chest'))), (.2, dict(**hh('holdc'), smile=1.1, ly=-.4)), (.95, dict(**hh('mouth'), nod=-9, sleepy=1, open=.1, mw=.6)), (1.8, dict(**hh('holdc'), nod=0, happy=1, sleepy=0, open=.15, mw=1, smile=1.4)), (2.5, N)], [], [('cup', .17, 'r', lambda t, T: ((lambda k: (0, -.92 + .03 * k, -.24 + .10 * k, pop(t, .12, T - .5), 0, -28 * k, 0))(ss(.95, 1.25, t) - ss(1.75, 2.05, t))))])
A('eat', '냠냠', '생활', 2.8, [(0, dict(**hh('chest'))), (.2, dict(**hh('mouth'), happy=0, brow=.4, smile=1.2)), (1.9, dict(**hh('cheek'), happy=1, smile=1.5)), (2.35, N)], [('open', .3, 1.8, AB(4, .55)), ('sq', .3, 1.8, S_(4, .015))], [('coin', .13, 'r', lambda t, T: (0, -.88, -.25, pop(t, .1, 1.15), 0, 0, 0)), hrt(.09, fly(.52, .5, .1, .4, 1.8, .85))])
A('sneeze', '에취', '겨울', 2.4, [(0, {}), (.2, dict(nod=-12, sleepy=1, open=.4, mw=.6, sq=-.07, brow=.6)), (.85, dict(nod=17, sq=.13, open=.5, mw=1, **hh('mouth'))), (1.15, dict(nod=0, sq=0, sleepy=0, lx=.3, smile=.3, open=0)), (1.9, N)], [], [('drop', .035, 'r', fly(.05 * i, -.1, .28 * i, -.1, .88, .4, 0, -.85, -.5)) for i in (-2, -1, 0, 1, 2)])
A('workout', '아령 들기', '노력', 3.0, [(0, dict(sq=.10, **hh('low'))), (.3, dict(**hh('up'), sq=-.05, tilt=-1, smile=.4, brow=-.3)), (.95, dict(**hh('chest'), sq=.09)), (1.45, dict(**hh('up'), sq=-.05)), (2.0, dict(happy=1, open=.4, smile=1.4, tilt=0)), (2.5, N)], [('hlz', .5, 2.4, S_(9, .008)), ('hrz', .5, 2.4, S_(9, .008))], [('bell', .15, 'L', held(.05, .5, 0, -.17, .04)), ('bell', .15, 'R', held(.05, .5, 0, -.17, .04)), ('drop', .045, 'r', fly(.52, .5, .2, .15, 1.0, .6))])
A('run', '달리기', '전환', 2.6, [(0, dict(sq=.08, lean=-5)), (.2, dict(yaw=-34, nod=9, **hh('chest'), smile=1.2, open=.25, brow=.3)), (2.1, N)], [(c, .2, 2.1, f) for c, _, _, f in step(3.4, .15, 38)] + [('hly', .2, 2.1, S_(3.4, .16)), ('hry', .2, 2.1, S_(3.4, .16, pi)), ('z', .2, 2.1, AB(6.8, .05))], [('cloud', .055, 'r', fly(.45, -.55, .45, .10, a, .45, 0, -.1)) for a in (.35, .7, 1.05, 1.4, 1.75)])
A('walk', '걷기', '전환', 3.0, [(0, {}), (.2, dict(yaw=-28, smile=1.2, brow=.2)), (2.5, N)], [(c, .2, 2.5, f) for c, _, _, f in step(1.8, .09, 26)] + [('hly', .2, 2.5, S_(1.8, .14)), ('hry', .2, 2.5, S_(1.8, .14, pi))])
A('march', '씩씩하게 행진', '전환', 2.8, [(0, {}), (.2, dict(smile=1.2, brow=.4, sq=-.03)), (2.3, N)], [(c, .2, 2.3, f) for c, _, _, f in step(1.9, .14, 10)] + [('hlz', .2, 2.3, S_(1.9, .20, pi)), ('hrz', .2, 2.3, S_(1.9, .20)), ('hly', .2, 2.3, S_(1.9, .15, pi)), ('hry', .2, 2.3, S_(1.9, .15))])
A('sneak', '살금살금', '궁금증', 3.4, [(0, dict(sq=.08)), (.25, dict(yaw=-26, sq=.10, nod=9, **hh('chest'), lx=.8, brow=.5, smile=.9)), (1.7, dict(lx=-.8)), (2.9, N)], [(c, .25, 2.9, f) for c, _, _, f in step(1.1, .15, 30)])
A('trip', '꽈당', '손실', 2.8, [(0, dict(yaw=-24, **GLAD)), (.55, dict(nod=30, yaw=0, **hh('up'), **WOW, frz=.12)), (.8, dict(flip=62, z=-.12, y=-.10, frz=0, wide=0, sleepy=1, open=.1, sq=.08)), (1.7, dict(flip=0, z=0, y=0, nod=0, sq=.04, sleepy=0, tilt=1, smile=-.4, **h('head', 'low'))), (2.4, N)], [(c, .05, .55, f) for c, _, _, f in step(3, .10, 24)] + [('sq', .98, 1.6, lambda t: .10 * math.exp(-6 * t) * math.cos(18 * t), 0)], [star(.08, burst(s * .4, -.1, s * .6, 1.2, 1.0, .8)) for s in (-1, 1)])
A('sit', '털썩 앉기', '휴식', 3.2, [(0, dict(sq=-.04)), (.25, dict(z=-.12, sq=.09, fly=-.34, fry=-.34, flz=.13, frz=.13, flx=.05, frx=.05, flp=74, frp=74, nod=-3, **hh('low'), smile=1.2)), (2.6, dict(z=0, sq=-.04, fly=0, fry=0, flz=0, frz=0, flp=0, frp=0)), (2.85, N)], [('flx', .8, 2.5, S_(1.6, .03)), ('frx', .8, 2.5, S_(1.6, .03)), ('lean', .8, 2.5, S_(.8, 3))])
A('balloon', '풍선 들고 둥실', '즐거움', 3.4, [(0, dict(ly=1, **h('hip', 'hi'))), (.3, dict(z=.16, sq=-.05, happy=1, smile=1.4, open=.3, flp=-25, frp=-25)), (2.6, dict(z=0, flp=0, frp=0)), (2.95, N)], [('z', .5, 2.6, S_(.8, .05)), ('lean', .5, 2.6, S_(.5, 5)), ('flz', .5, 2.6, S_(1.4, .04)), ('frz', .5, 2.6, S_(1.4, .04, pi))], [('balloon', .20, 'R', held(.05, .5, 0, -.02, .16, 0, 0, 0, 6))])
A('gift', '선물 내밀기', '이벤트', 2.7, [(0, dict(**hh('belly'))), (.3, dict(**hh('hold'), nod=5, **{**JOY, 'open': .4})), (2.2, N)], [('z', .5, 2.0, AB(2, .03))], [('gift', .22, 'r', lambda t, T: (0, -.92, -.26, pop(t, .1, T - .5), 4 * math.sin(5 * t), -10, 0)), hrt(.09, fly(.55, .45, .1, .4, .6, 1.1)), hrt(.08, fly(-.55, .45, -.1, .4, 1.0, 1.1))])
A('scarf', '입김 호호', '겨울', 2.9, [(0, {}), (.2, dict(**hh('chin'), sq=.05, happy=.0, sleepy=.0, smile=.9, brow=.4, el=.5, er=.5)), (1.6, dict(happy=1)), (2.4, N)], [('x', .3, 1.5, S_(9, .007)), ('lean', .3, 1.5, S_(9, .5))], [('cloud', .06, 'r', fly(.12, -.2, .35, .18, .5, .9, 0, -.8)), ('cloud', .05, 'r', fly(.12, -.2, .35, .18, 1.3, .9, 0, -.8))])
A('shoot', '별 잡기', '도전', 2.7, [(0, dict(ly=1, brow=.6, **hh('low'))), (.3, dict(sq=.15)), (.55, dict(**h('hip', 'top'), sq=-.11, wide=.5, open=.5)), (1.15, dict(**h('chest', 'chest'), sq=.03, happy=1, wide=0, smile=1.5)), (2.2, N)], hop(.55, .55, .38, 1, .18), [star(.15, lambda t, T: ((lambda k: (.42 * (1 - k), -.45 - .38 * k, 1.12 - 1.38 * k + .03 * math.sin(5 * t), pop(t, .05, T - .5), 20 * math.sin(3 * t), 0, 0))(ss(.80, 1.15, t))))])
MOUTHLESS = {'open', 'mw'}
# ------------------------------------------------------------ 계산
def static(keys):
    """단계별 목표 자세(앞 단계에 덧씀, 'N' 은 쉬는 자세)"""
    cur = dict(N0); o = []
    for t, d in keys: cur = dict(N0) if d == N else {**cur, **d}; o.append((t, np.array([cur[k] for k in CH], float)))
    return o
RELV = lambda o: (o + (1,))[:5]
class Spring:
    def __init__(s, x): s.y = x.copy(); s.v = np.zeros_like(x); s.x = x.copy()
    def step(s, x, dt): xd = (x - s.x) / dt; s.x = x.copy(); k2 = np.maximum(K2, np.maximum(dt * dt / 2 + dt * K1 / 2, dt * K1)); s.y = s.y + dt * s.v; s.v = s.v + dt * (x + K3 * xd - s.y - K1 * s.v) / k2; return s.y
def seq(T, tracks, seed=1, idle=1., loop=True, extra=None, fps=FPS):
    """tracks: [(시작초, 동작 이름, 좌우 뒤집기, 세기)] 를 이어 붙인 전체 움직임 → [장마다 자세 dict]. extra(t) → {채널: 더할 값}(말하는 입 등)"""
    r = np.random.default_rng(seed); bl = []; b = r.uniform(.7, 1.4)
    while b < T - .35: bl.append(b); b += r.uniform(1.7, 3.6)
    KS = [(t0, a, m, w, static(ACT[a]['keys'])) for t0, a, m, w in tracks]; base = np.array([N0[k] for k in CH], float); sp = Spring(base); dt = 1 / (fps * SUB); out = []; ps = r.uniform(0, 6, 6); pz = 0.; pl = 0.; Tb = T / max(1, round(T / 3.1)); n = round(T * fps); W0 = np.ones(len(CH))
    for i in range(n * SUB + 1):
        t = i * dt; tg = base.copy(); osc = np.zeros(len(CH)); act = 0
        for j, (t0, a, m, w, ks) in enumerate(KS):
            d = t - t0
            if d < 0 or (j + 1 < len(KS) and t >= KS[j + 1][0] and d > .05): continue
            q = base
            for kt, v in ks:
                if d >= kt: q = v
            q = base + (q - base) * w; act = 1 if d < ACT[a]['T'] - .4 else 0; oo = np.zeros(len(CH))
            for o in ACT[a]['osc']:
                c, o0, o1, f, win = RELV(o); u = d - o0
                if u >= 0 and d <= o1: oo[IX[c]] += f(u) * w * ((ss(0, .16, u) * (1 - ss(o1 - o0 - .20, o1 - o0, u))) if win else 1)
            if m: q = flipLR(q); oo = flipLR(oo, True)
            tg = q; osc = oo
        # 귀·동전·꼬리는 몸의 움직임에 끌려간다
        y = sp.y; vz = (osc[IX['z']] - pz) / dt; pz = osc[IX['z']]; lv = sp.v[IX['lean']] + (osc[IX['lean']] - pl) / dt; pl = osc[IX['lean']]
        tg = tg.copy(); tg[IX['ea']] += np.clip(-vz * .34 - sp.v[IX['nod']] * .008, -1.1, 1.1); s_ = np.clip(lv * .010, -.9, .9); tg[IX['el']] += s_ + abs(np.clip(vz * .10, -.4, .4)); tg[IX['er']] += -s_ + abs(np.clip(vz * .10, -.4, .4)); tg[IX['cy']] += np.clip(-lv * .10 - sp.v[IX['x']] * 6, -16, 16); tg[IX['tail']] += np.clip(-lv * .25, -28, 28)
        if extra:
            for k, v in extra(t).items(): (osc if k not in ('lx', 'ly') else tg)[IX[k]] += v
        y = sp.step(tg, dt)
        if i % SUB: continue
        s = y + osc; e = ss(0, .25, t) * (1 - ss(T - .3, T - .02, t)) if loop else 1.; g = lambda f, p: math.sin(6.283 * f * t + p)
        s[IX['sq']] += idle * .013 * math.sin(6.283 * t / Tb) + 0; s[IX['hlz']] += idle * .010 * math.sin(6.283 * t / Tb - .6) - 0; s[IX['hrz']] += idle * .010 * math.sin(6.283 * t / Tb - .6); s[IX['lean']] += idle * e * (.7 * g(.21, ps[0]) + .4 * g(.47, ps[1])); s[IX['nod']] += idle * e * .5 * g(.33, ps[2]); s[IX['lx']] += idle * e * .10 * g(.6, ps[3]); s[IX['el']] += idle * e * .05 * g(.8, ps[4]); s[IX['er']] += idle * e * .05 * g(.7, ps[5])
        for bt in bl:
            u = t - bt
            if 0 <= u < .24 and not os.environ.get('PIG_NOBLINK'): v = ss(0, .07, u) * (1 - ss(.10, .24, u)); s[IX['bl']] = max(s[IX['bl']], v); s[IX['br']] = max(s[IX['br']], v); s[IX['brow']] -= .25 * v; s[IX['ea']] += .10 * v
        if loop: k = ss(T - .30, T - .03, t); s = s * (1 - k) + base * k; k = 1 - ss(0, .04, t); s = s * (1 - k) + base * k
        d = dict(zip(CH, map(float, s)))
        for k in ('bl', 'br', 'happy', 'sleepy', 'open'): d[k] = min(1., max(0., d[k]))
        d['sq'] = max(-.17, min(.34, d['sq'])); d['mw'] = max(.35, d['mw']); d['wide'] = max(0, d['wide']); d['spin'] = d['spin'] if not (loop and t > T - .30) else (d['spin'] if abs(d['spin']) < 90 else 0)
        for c in ('el', 'er', 'ea'): d[c] = max(-1.3, min(1.5, d[c]))
        out.append(d)
    return out[:n]
SW = [IX[k] for k in CH]
def flipLR(q, osc=False):
    o = q.copy()
    for a, b in (('hlx', 'hrx'), ('hly', 'hry'), ('hlz', 'hrz'), ('flx', 'frx'), ('fly', 'fry'), ('flz', 'frz'), ('flp', 'frp'), ('el', 'er'), ('bl', 'br')): o[IX[a]], o[IX[b]] = q[IX[b]], q[IX[a]]
    for k in ('x', 'lean', 'yaw', 'spin', 'roll', 'lx', 'cy', 'tail'): o[IX[k]] = -q[IX[k]]
    return o
def fixspin(fr):
    """한 바퀴 돈 뒤 360°=0° 로 정리(끝 자세를 섞을 때 거꾸로 풀리지 않게)"""
    return fr
def solve(a, seed=None):
    X = ACT[a]; T = X['T']; fr = seq(T, [(0, a, False, 1.)], seed=seed if seed is not None else sum(map(ord, a)))
    for k in ('spin', 'roll', 'cr'):                          # 한 바퀴 끝: 마지막 목표가 360 배수면 그만큼 뺀 값으로 섞는다
        e = static(X['keys'])[-1][1][IX[k]]
        if abs(e) >= 300: fr2 = seq_raw(a, k); fr = [{**f, k: v} for f, v in zip(fr, fr2)]
    return fr
def seq_raw(a, k):
    X = ACT[a]; T = X['T']; ks = static(X['keys']); i = IX[k]; e = ks[-1][1][i]; dt = 1 / (FPS * SUB); y = v = 0.; px = 0.; o = []
    for j in range(round(T * FPS) * SUB):
        t = j * dt; x = 0.
        for kt, q in ks:
            if t >= kt: x = q[i]
        k2 = max(K2[i], dt * dt / 2 + dt * K1[i] / 2, dt * K1[i]); y += dt * v; v += dt * (x + K3[i] * (x - px) / dt - y - K1[i] * v) / k2; px = x
        if j % SUB == 0: b = ss(T - .4, T - .03, t); o.append(y * (1 - b) + e * b)
    return o
if __name__ == '__main__':
    m = (sys.argv + ['list'])[1]
    if m == 'list': print(len(ACT), '종', sum(round(a['T'] * FPS) for a in ACT.values()), '장'); print(' '.join(ACT))
    else:                                                     # 이음새·순간이동 검사
        z = np.array([N0[k] for k in CH]); lim = dict(hlx=.20, hrx=.20, hlz=.24, hrz=.24, hly=.20, hry=.20, x=.13, z=.13, lean=8, nod=10, yaw=17, sq=.18, flip=21, roll=48, spin=52); bad = 0
        for a in ACT:
            f = np.array([[d[k] for k in CH] for d in solve(a)]); e0 = np.abs(f[0] - z).max(); en = np.abs(((f[-1] - z) + 180) % 360 - 180 if 0 else f[-1] - z); en = max(abs((v + 180) % 360 - 180) if k in ('spin', 'roll', 'cr') else v for k, v in zip(CH, en)); w = [f'{k} {np.abs(np.diff(f[:, IX[k]])).max():.2f}@{np.abs(np.diff(f[:, IX[k]])).argmax()}' for k, l in lim.items() if np.abs(np.diff(f[:, IX[k]])).max() > l]
            if e0 > .06 or en > .2 or w or not np.isfinite(f).all(): bad += 1; print(a, '처음', round(e0, 3), '끝', round(float(en), 3), w)
        print('살펴볼 동작', bad, '/', len(ACT))
