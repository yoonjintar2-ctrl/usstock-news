"""꿀꿀개미 v2 (2026-12-29) — 생김새(아기 저금통 돼지)는 그대로, 살·질감·관절을 새로 만든 판.
① 몸·팔·다리가 한 덩어리로 이어진 살(SDF → 메시, pig2_rest.npz 에 미리 계산) ② 한 올씩 심은 벨벳 솜털(몸 움직임에 늦게 따라옴) ③ 팔은 휘는 곡선 하나, 손·팔이 몸을 뚫지 않게 밀어냄
④ 발은 바닥에 붙고 몸만 기운다 ⑤ 웃는 눈(∩)·졸린 눈(∪)·동그란 입 ⑥ 금속 동전
python3 pig2.py rest  → pig2_rest.npz 다시 만들기(모양을 고쳤을 때만, scikit-image 필요)"""
import os, sys, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get('MASCOT3D', '/home/claude/mascot3d_cute'); sys.path.insert(0, KIT); REST = os.path.join(HERE, 'pig2_rest.npz')
A_, B_, C_, PEAR, E1, E2 = .70, .60, .60, .10, .94, .97
SH = np.array([.47, -.09, -.17]); HR = np.array([.80, -.17, -.27]); FT = np.array([.24, -.055, -.585])
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def bsdf(p):
    """몸통까지의 대략 거리(+바깥)"""
    p = np.asarray(p, float); k = 1 - PEAR * np.clip(p[..., 2] / C_, -1, 1); w = (np.abs(p[..., 0] / (A_ * k)) ** (2 / E2) + np.abs(p[..., 1] / (B_ * k)) ** (2 / E2)) ** (E2 / E1) + np.abs(p[..., 2] / C_) ** (2 / E1)
    r = np.linalg.norm(p, axis=-1); return r * (1 - np.maximum(w, 1e-6) ** (-E1 / 2))
def cap(p, a, b, ra, rb): u = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - u[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * u ** 1.3), u
def side(v, s): return v * np.array([s, 1, 1])
def ell(p, c, r): q = p - c; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def full(p):
    d = bsdf(p)
    for s in (-1, 1):
        a = cap(p, side(SH - [.10, -.03, 0], s), side(HR, s), .092, .106)[0]; d = smin(d, a, .055)
        f = ell(p, side(FT, s), np.array([.140, .170, .120])); f = -smin(-f, p[..., 2] + .688, .03); d = smin(d, smin(f, cap(p, side(np.array([.24, -.01, -.40]), s), side(np.array([.24, -.03, -.56]), s), .125, .125)[0], .05), .045)
    return d
def make_rest(res=.0125):
    from skimage.measure import marching_cubes
    lo = np.array([-1.0, -.80, -.76]); hi = np.array([1.0, .74, .68]); n = np.ceil((hi - lo) / res).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]; d = np.empty(n, 'f4'); G = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1).reshape(-1, 2)
    for i, x in enumerate(ax[0]): d[i] = full(np.c_[np.full(len(G), x), G]).reshape(n[1], n[2])
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,) * 3); v = v + lo; f = f[:, ::-1]
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); m = v[f].mean(1)
    if (c * (m - [0, 0, 0])).sum() < 0: f = f[:, ::-1]
    wa = []; ua = []; wf = []
    for s in (-1, 1):
        a, b = side(SH - [.10, -.03, 0], s), side(HR, s); u = ((v - side(SH, s)) @ (b - side(SH, s))) / ((b - side(SH, s)) @ (b - side(SH, s))); q = cap(v, a, b, .092, .106)[0]; wa.append(ss(-.10, .42, u) * ss(.075, .02, q)); ua.append(np.clip(u, 0, 1.35))
        r = np.hypot(v[:, 0] - s * .24, (v[:, 1] + .04) * .8); wf.append(ss(-.44, -.575, v[:, 2]) * ss(.25, .165, r))
    np.savez_compressed(REST, v=v.astype('f4'), f=f.astype('i4'), wa=np.array(wa, 'f4'), ua=np.array(ua, 'f4'), wf=np.array(wf, 'f4')); print('살', len(v), '점', len(f), '면', os.path.getsize(REST) // 1024, 'KB')
if __name__ == '__main__' and sys.argv[1:] == ['rest']: make_rest(); sys.exit()

import bpy
from mathutils import Matrix, Vector, Euler
_f = os.path.join(HERE, 'cute_mascot.py'); _s = importlib.util.spec_from_file_location('cute_v1', _f if os.path.exists(_f) else os.path.join(KIT, 'usb_mascot.py')); CM = importlib.util.module_from_spec(_s); _s.loader.exec_module(CM); B = CM.B; P = B.P; front = CM.front; lin = CM.C
S = {}
# ------------------------------------------------------------ 재질
def _n(m): return m.node_tree.nodes['Principled BSDF'].inputs
def fuzzmat():
    """벨벳: 살결 방향으로 받는 부드러운 확산 + 털 한 올의 은은한 윤기. 뿌리는 진하고 끝은 밝다"""
    m = bpy.data.materials.new('fuzz'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; o = N('ShaderNodeOutputMaterial'); a = N('ShaderNodeAttribute'); a.attribute_name = 'hc'; hi = N('ShaderNodeHairInfo'); cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].color = (.70, .60, .64, 1); e[1].color = (1.10, 1.12, 1.14, 1); x = e.new(.45); x.color = (.97, .96, .97, 1); L(hi.outputs['Intercept'], cr.inputs[0]); mu = N('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L(a.outputs['Color'], mu.inputs[0]); L(cr.outputs[0], mu.inputs[1])
    nn = N('ShaderNodeAttribute'); nn.attribute_name = 'hn'; vt = N('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'; L(nn.outputs['Vector'], vt.inputs[0])
    d = N('ShaderNodeBsdfDiffuse'); L(mu.outputs[0], d.inputs['Color']); L(vt.outputs[0], d.inputs['Normal']); h = N('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; k = {i.name: i for i in h.inputs}; L(mu.outputs[0], k['Color']); k['Roughness'].default_value = .55; k['Radial Roughness'].default_value = .65
    mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .74; L(h.outputs[0], mx.inputs[1]); L(d.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs['Surface']); return m
def tint(p):
    """부위별 색: 바탕 분홍, 배는 밝게, 볼·귀끝·손발 끝은 발그레"""
    c = np.tile(np.array(lin('#FFB9C9')), (len(p), 1)); w = lambda k, h: None
    def mix(k, h):
        nonlocal c; c = c * (1 - k[:, None]) + np.array(lin(h)) * k[:, None]
    mix(.75 * ss(.10, -.42, p[:, 2]) * ss(.0, -.35, p[:, 1]) * ss(.55, .10, np.abs(p[:, 0])), '#FFE6E6')
    for s in (-1, 1): q = np.hypot((p[:, 0] - s * .395) / .115, (p[:, 2] + .080) / .072); mix(.72 * np.exp(-q * q) * (p[:, 1] < 0), '#FF7F9C')
    mix(.34 * ss(.62, .95, np.abs(p[:, 0])) * (p[:, 2] < .1), '#FF97AD'); mix(.50 * ss(-.54, -.68, p[:, 2]), '#FF97AD'); return c
class Fuzz:
    K = 4
    def __init__(s, name, v, f, n, length, color, parent, rad=.0026, seed=1, mask=None, lie=.58, flow=None):
        r = np.random.default_rng(seed); T = v[f]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = np.linalg.norm(nr, axis=1)
        if mask is not None: w = w * np.clip(mask(T.mean(1)), 0, 1)
        i = r.choice(len(f), n, p=w / w.sum()); a, b = r.random(n), r.random(n); q = a + b > 1; a[q], b[q] = 1 - a[q], 1 - b[q]; s.tri = f[i]; s.bc = np.stack([1 - a - b, a, b], 1).astype('f4'); s.f = f; P0, Tx, Ty, N = s.frame(v)
        F = np.array([0, -.10, -1.]) + 0 * P0 if flow is None else flow(P0); F = F - (F * N).sum(1)[:, None] * N; F /= np.linalg.norm(F, axis=1)[:, None] + 1e-6; F = F + r.normal(size=(n, 3)) * .38; L = length(P0) * r.uniform(.70, 1.15, n); t = np.linspace(0, 1, s.K); D = np.empty((n, s.K, 3))
        for k, u in enumerate(t): D[:, k] = (N * (u * (1 - lie) + .10 * u) + F * lie * u ** 1.6) * L[:, None]
        s.D = np.stack([(D * X[:, None]).sum(2) for X in (Tx, Ty, N)], 2).astype('f4'); s.L = L; s.t = t; h = s.h = bpy.data.hair_curves.new(name); h.add_curves([s.K] * n); o = s.o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o); h.materials.append(S['fuzz']); o.parent = parent
        rr = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); rr.data.foreach_set('value', (np.repeat(rad * r.uniform(.8, 1.2, n), s.K) * np.tile([1, .95, .75, .25], n)).astype('f4')); c = np.clip(color(P0) * r.uniform(.90, 1.08, n)[:, None], .004, .86)
        h.attributes.new('hc', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', np.c_[c, np.ones(n)].astype('f4').ravel()); h.attributes.new('hn', 'FLOAT_VECTOR', 'CURVE'); s.last = None; s.off = np.zeros((n, 3)); s.write(v)
    def frame(s, v):
        V = v[s.tri]; P0 = (V * s.bc[..., None]).sum(1); n = s.vn(v)[s.tri]; N = (n * s.bc[..., None]).sum(1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; Tx = V[:, 1] - V[:, 0]; Tx = Tx - (Tx * N).sum(1)[:, None] * N; Tx /= np.linalg.norm(Tx, axis=1)[:, None] + 1e-9; return P0, Tx, np.cross(N, Tx), N
    def vn(s, v):
        T = v[s.f]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); o = np.stack([np.bincount(s.f.ravel(), np.repeat(nr[:, k], 3), len(v)) for k in range(3)], 1); return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-9)
    def write(s, v, dt=None):
        P0, Tx, Ty, N = s.frame(v)
        if dt:                                                               # 솜털이 움직임에 늦게 따라온다(속도의 반대로 눕기)
            if s.last is not None: g = -(P0 - s.last) / dt * .16; m = np.linalg.norm(g, axis=1); g *= (np.minimum(m, .9) / (m + 1e-9))[:, None]; s.off += (g - s.off) * min(1, dt * 14)
            s.last = P0
        D = s.D[..., :1] * Tx[:, None] + s.D[..., 1:2] * Ty[:, None] + s.D[..., 2:] * N[:, None] + (s.t[None] ** 1.5)[..., None] * (s.off * s.L[:, None])[:, None]
        s.h.attributes['hn'].data.foreach_set('vector', N.astype('f4').ravel()); s.h.attributes['position'].data.foreach_set('vector', (P0[:, None] + D).astype('f4').ravel()); s.h.update_tag()
# ------------------------------------------------------------ 만들기
def noisebump(m, sc, st, di):
    T = m.node_tree; n = T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 4; c = T.nodes.new('ShaderNodeTexCoord'); T.links.new(c.outputs['Object'], n.inputs['Vector']); b = T.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = di; T.links.new(n.outputs[0], b.inputs['Height']); T.links.new(b.outputs['Normal'], T.nodes['Principled BSDF'].inputs['Normal'])
def build(q=1.):
    CM.build(); S.clear(); Z = np.load(REST); S.update(v=Z['v'].astype(float), f=Z['f'], wa=Z['wa'].astype(float), ua=Z['ua'].astype(float), wf=Z['wf'].astype(float)); S['fuzz'] = fuzzmat(); M = bpy.data.materials
    for k in ['body_mesh'] + [f'{a}_{n}' for a in ('arm', 'palm', 'foot', 'leg', 'blush', 'lid', 'lidlow', 'lash') for n in 'LR']:
        if k in P: bpy.data.objects.remove(P[k], do_unlink=True); P.pop(k)
    for n in 'LR': P[f'sole_{n}'] = B.empty(f'solev2_{n}', (0, 0, -.565), P['root'])          # 조명 함수가 바닥 높이를 여기서 읽는다
    # 살
    v, f = S['v'], S['f']; me = bpy.data.meshes.new('skin'); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); me.shade_smooth(); o = bpy.data.objects.new('skin', me); bpy.context.scene.collection.objects.link(o); o.parent = P['root']; P['skin'] = o; m = B.mat('P2_skin', lin('#FFB3C5'), rough=.75); I = _n(m); I['Subsurface Weight'].default_value = .25; I['Subsurface Radius'].default_value = (.10, .04, .03); I['Subsurface Scale'].default_value = .3; I['Sheen Weight'].default_value = .4; me.materials.append(m)
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[tint(v) * np.array([.90, .80, .82]), np.ones(len(v))].astype('f4').ravel()); t = m.node_tree; an = t.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'Col'; t.links.new(an.outputs['Color'], I['Base Color'])
    def near(p):
        """얼굴 부품 둘레는 털을 짧게(1=그대로, 0=없음)"""
        k = np.ones(len(p)); fr = p[:, 1] < -.1
        for s in (-1, 1): k = np.minimum(k, np.where(fr, ss(.95, 1.55, np.hypot((p[:, 0] - s * .262) / .056, (p[:, 2] - .035) / .072)), 1))
        k = np.minimum(k, np.where(fr, ss(.90, 1.35, np.hypot(p[:, 0] / .112, (p[:, 2] + .085) / .078)), 1)); k = np.minimum(k, np.where(fr, ss(.80, 1.5, np.hypot(p[:, 0] / .085, (p[:, 2] + .262) / .092)), 1)); return np.minimum(k, np.where(p[:, 2] > .4, ss(.9, 1.25, np.hypot(p[:, 0] / .165, (p[:, 1] + .03) / .060)), 1))
    S['fur'] = Fuzz('fz', v, f, int(150000 * q), lambda p: (.0235 - .006 * ss(.6, .85, np.abs(p[:, 0])) - .008 * ss(-.5, -.66, p[:, 2])) * (.25 + .75 * near(p)), tint, P['root'], rad=.0027 / q ** .5, mask=lambda p: (.15 + .85 * near(p)) * (near(p) > .02) * (p[:, 2] > -.683))
    # 귀: 바깥은 털, 안쪽은 매끈한 분홍
    ed = np.array(lin('#FFB9C9')); tip = np.array(lin('#FF93AB'))
    for k, n in enumerate('LR'):
        o = P[f'ear_o{n}']; e = P[f'ear_{n}']; me = o.data; ev = np.array([x.co[:] for x in me.vertices]); me.calc_loop_triangles(); ef = np.array([x.vertices[:] for x in me.loop_triangles]); ev = ev * [1.10, 1, 1.12]; me.vertices.foreach_set('co', ev.astype('f4').ravel()); me.update(); me.materials.clear(); me.materials.append(B.mat('P2_ear', lin('#FFB3C5'), rough=.8))
        S['fe' + n] = Fuzz('fe' + n, ev, ef, int(16000 * q), lambda p: .022 + 0 * p[:, 0], lambda p: ed * (1 - .6 * ss(.02, .15, p[:, 2]))[:, None] + tip * (.6 * ss(.02, .15, p[:, 2]))[:, None], o, rad=.0025 / q ** .5, seed=5 + k, flow=lambda p: np.array([0, .15, 1.]) + 0 * p, mask=lambda p: 1 - ss(.02, .035, -p[:, 1]) * (np.hypot(p[:, 0] / .085, p[:, 2] / .10) < 1)); e['r0'] = tuple(e.rotation_euler)
    P['tail'].data.materials.clear(); P['tail'].data.materials.append(B.mat('P2_ear', lin('#FFB3C5'), rough=.8))
    # 코·입·눈·동전
    I = _n(M['Q_pink']); I['Base Color'].default_value = (*lin('#FF8FA8'), 1); I['Roughness'].default_value = .42; I['Coat Weight'].default_value = .22; I['Coat Roughness'].default_value = .25; I['Subsurface Weight'].default_value = .3; I['Subsurface Scale'].default_value = .2; I['Subsurface Radius'].default_value = (.10, .04, .03); noisebump(M['Q_pink'], 60, .12, .004); P['snout'].location.y -= .014
    for s in (-1, 1): P[f'nos{s}'].location.y -= .014
    m = M['Q_ink']; I = _n(m); I['Roughness'].default_value = .16; I['Coat Weight'].default_value = .7; I['Coat Roughness'].default_value = .04; T = m.node_tree; g = T.nodes.new('ShaderNodeTexCoord'); sp = T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Object'], sp.inputs[0]); cr = T.nodes.new('ShaderNodeValToRGB'); mr = T.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = .4; T.links.new(sp.outputs['Z'], mr.inputs[0]); T.links.new(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].color = (*lin('#6E3A34'), 1); e[1].color = (*lin('#1B0F12'), 1); T.links.new(cr.outputs[0], I['Base Color'])
    line = B.mat('P2_line', lin('#2A1A1E'), rough=.45, coat=.2); S['arc'] = {}
    for sx, n in ((-1, 'L'), (1, 'R')): S['arc'][n] = B.tube_curve(f'arc_{n}', [(0, 0, 0)] * 7, .0125, line, pa=P['body']); S['arc'][n].data.bevel_resolution = 5
    for k, h, r in (('Q_gold', '#FFD04A', .24), ('Q_gold2', '#F7AE22', .34)): I = _n(M[k]); I['Base Color'].default_value = (*lin(h), 1); I['Metallic'].default_value = .55; I['Roughness'].default_value = r; I['Coat Weight'].default_value = .15; noisebump(M[k], 90, .05, .002)
    me = P['coin_a'].data                                                     # 동전 옆면 톱니
    for x in me.vertices:
        a = math.atan2(x.co.z, x.co.x); r = math.hypot(x.co.x, x.co.z)
        if r > .1: k = 1 + .010 * math.copysign(1, math.sin(a * 56)); x.co.x *= k; x.co.z *= k
    c = P['coin']; S['c0'] = tuple(c.location), tuple(c.rotation_euler); S['t'] = None; pose({}); return P
# ------------------------------------------------------------ 자세
REST_S = dict(x=0, y=0, z=0, lean=0, nod=0, yaw=0, spin=0, roll=0, flip=0, sq=0, hlx=.765, hly=-.17, hlz=-.355, hrx=.765, hry=-.17, hrz=-.355, flx=0, fly=0, flz=0, flp=0, frx=0, fry=0, frz=0, frp=0, el=0, er=0, ea=0, open=0, smile=1, mw=1, lx=0, ly=0, brow=0, tilt=0, wide=0, happy=0, sleepy=0, bl=0, br=0, blush=0, cz=0, cr=0, cy=0, tail=0)
def rot(ax, d): return np.array(Matrix.Rotation(math.radians(d), 4, ax))
def tr(x, y, z): m = np.eye(4); m[:3, 3] = x, y, z; return m
def out(p, r):
    """손·팔이 몸속으로 들어가면 바깥으로 민다"""
    p = np.array(p, float)
    for _ in range(4):
        d = bsdf(p)
        if d >= r: break
        g = np.array([bsdf(p + h) - bsdf(p - h) for h in np.eye(3) * .01]); p = p + g / (np.linalg.norm(g) + 1e-9) * (r - d)
    return p
def arm(sx, h):
    """어깨→손 곡선(2차 베지어). 가까우면 팔꿈치가 아래·바깥으로 접히고, 멀면 늘어나며 가늘어진다"""
    a = side(SH, sx); h = side(np.array(h, float), sx); d = h - a; n = np.linalg.norm(d); mx = .74
    if n > mx: h = a + d / n * mx; n = mx
    h = out(h, .112); d = h - a; n = np.linalg.norm(d); L0 = .365; bend = math.sqrt(max(0, (L0 / 2) ** 2 - (min(n, L0) / 2) ** 2)) + .022; pole = np.array([sx * .75, -.10, -.62]); pole = pole - pole @ d / (n * n + 1e-9) * d; pole /= np.linalg.norm(pole) + 1e-9
    m = out((a + h) / 2 + pole * bend, .098); e = 2 * m - (a + h) / 2; return a, e, h, n
def pose(s=None, dt=None, **kw):
    s = {**REST_S, **(s or {}), **kw}; v = S['v']; root = P['root']
    R = tr(0, 0, .69) @ tr(s['x'], s['y'], s['z']) @ rot('Z', s['spin']) @ tr(0, 0, -.02) @ rot('Y', s['roll']) @ rot('X', s['flip']) @ tr(0, 0, .02); root.matrix_basis = Matrix(R)
    q = s['sq']; pv = -.62; Mb = tr(0, 0, pv) @ rot('Z', s['yaw']) @ rot('Y', s['lean']) @ rot('X', s['nod']) @ np.diag([1 + .55 * q, 1 + .55 * q, 1 - q, 1]) @ tr(0, 0, -pv); S['Mb'] = Mb; P['body'].matrix_basis = Matrix(Mb); P['hip'].matrix_basis = Matrix.Identity(4)
    w = v.copy(); S['hand'] = {}
    for i, (sx, n) in enumerate(((-1, 'l'), (1, 'r'))):
        a, e, h, ln = arm(sx, (s[f'h{n}x'], s[f'h{n}y'], s[f'h{n}z'])); wa = S['wa'][i]; k = wa > .001; p = v[k]; b0 = side(HR, sx); a0 = side(SH, sx); L0 = np.linalg.norm(b0 - a0); t0 = (b0 - a0) / L0; u = S['ua'][i][k]; ax0 = a0 + u[:, None] * (b0 - a0); rad = p - ax0
        uc = np.minimum(u, 1)[:, None]; C = (1 - uc) ** 2 * a + 2 * (1 - uc) * uc * e + uc * uc * h; T = 2 * (1 - uc) * (e - a) + 2 * uc * (h - e); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; C = C + T * (np.maximum(0, u - 1) * L0)[:, None]
        cx = np.cross(np.broadcast_to(t0, T.shape), T); c = (T @ t0)[:, None]; r2 = rad + np.cross(cx, rad) + np.cross(cx, np.cross(cx, rad)) / (1 + np.maximum(c, -.96)); th = np.clip((L0 / max(ln, .2)) ** .30, .80, 1.12); th = th + (1 - th) * ss(.55, .95, u); w[k] = p * (1 - wa[k][:, None]) + (C + r2 * th[:, None]) * wa[k][:, None]; tn = (h - e) / (np.linalg.norm(h - e) + 1e-9); S['hand'][n] = (h, tn)
        X = np.cross(tn, [0, 1, 0.]); X /= np.linalg.norm(X) + 1e-9; m = np.eye(4); m[:3, 0] = X; m[:3, 1] = np.cross(tn, X); m[:3, 2] = tn; m[:3, 3] = h; S['hm' + n] = m
    W = w @ Mb[:3, :3].T + Mb[:3, 3]
    for i, (sx, n) in enumerate(((-1, 'l'), (1, 'r'))):
        c = side(FT, sx); F = tr(c[0] + sx * s[f'f{n}x'], c[1] + s[f'f{n}y'], c[2] + s[f'f{n}z']) @ rot('X', -s[f'f{n}p']) @ tr(*-c); k = S['wf'][i][:, None]; W = W * (1 - k) + (v @ F[:3, :3].T + F[:3, 3]) * k
    o = P['skin']; o.data.vertices.foreach_set('co', W.astype('f4').ravel()); o.data.update(); S['W'] = W
    wd = W @ R[:3, :3].T + R[:3, 3]; S['fur'].write(W, None)
    if dt:                                                                    # 솜털 지연은 세계 좌표 속도로
        f = S['fur']; p0 = (wd[f.tri] * f.bc[..., None]).sum(1)
        if f.last is not None: g = -(p0 - f.last) / dt * .15; mm = np.linalg.norm(g, axis=1); g *= (np.minimum(mm, .8) / (mm + 1e-9))[:, None]; f.off += (g @ R[:3, :3] - f.off) * min(1, dt * 14)
        f.last = p0; f.write(W)
    # 얼굴
    lx, ly = s['lx'], s['ly']
    for sx, n in ((-1, 'L'), (1, 'R')):
        hp, sl = s['happy'], s['sleepy']; bk = s['b' + n.lower()]; c = max(min(1, bk), min(1, sl), min(1, hp)); e = P[f'eye_{n}']; x = sx * B.EYE_X + .020 * lx; sz = (1 + .16 * s['wide']) * (1 - .93 * c); e.scale = (1 + .10 * s['wide'], 1, max(.05, sz)); e.location = (x, front(x, B.EYE_Z) - .006, B.EYE_Z + .012 * ly + .022 * min(1, hp) - .026 * max(min(1, bk) * (hp < .5), min(1, sl))); shut = sz < .22
        for k in (f'eye_ink_{n}', f'eye_white_{n}'): P[k].hide_render = shut
        q = P[f'look_{n}']; q.location = (.010 * lx, 0, .008 * ly); q.scale = (max(.3, min(1, sz * 1.5)), 1, min(1 / max(sz, .2), 1.4) * max(.3, min(1, sz * 1.5)))
        for ch in q.children: ch.hide_render = sz < .42
        a = S['arc'][n]; a.hide_render = not shut
        if shut:
            cu = .030 * min(1, hp) if hp >= max(bk, sl) else -.016 - .006 * min(1, sl); ez = e.location.z - (.012 if cu > 0 else 0)
            for j, pt in enumerate(a.data.splines[0].points): z = -1 + j / 3; X = x + z * .058; Zz = ez + cu * (1 - z * z) - (.0 if cu > 0 else 0); pt.co = (X, front(X, Zz) - .016, Zz, 1)
        b = P[f'brow_{n}']; bz = B.EYE_Z + CM.CFG['brow'] + .055 * s['brow'] + .012 * min(1, hp) - .012 * min(1, sl); bx = sx * B.EYE_X * .95 + .010 * lx; b.location = (bx, front(bx, bz) - .026, bz); b.rotation_euler = (e.rotation_euler.x * .5, math.radians(-sx * (5 * s['brow'] - 17 * s['tilt'])), b['rz'])
        er = P[f'ear_{n}']; r0 = er['r0']; fl = s['e' + n.lower()]; er.rotation_euler = (r0[0] + math.radians(24 * s['ea']), r0[1] + math.radians(sx * 30 * fl), r0[2])
    B.MOUTH_HW = CM.CFG['mouth'][1] * s['mw']; B.update_mouth(max(0, min(1, s['open'])), s['smile'])
    tg = P['tongue']; tg.scale = tuple(np.array(tg.scale) * [s['mw'] * .80, 1, .72]); tg.location.z += .016
    for k in ('mouth_ink', 'mouth_cav', 'tongue'): P[k].location.y = (P[k].location.y if k == 'tongue' else 0) - .017
    c = P['coin']; c.location = (S['c0'][0][0], S['c0'][0][1], S['c0'][0][2] + s['cz']); c.rotation_euler = (S['c0'][1][0], S['c0'][1][1] + math.radians(s['cy']), S['c0'][1][2] + math.radians(s['cr'])); P['tail'].rotation_euler = (0, math.radians(s['tail']), 0)
    S['state'] = s
def setup(mode='host', w=1080, spp=32):
    B.setup_render(mode, w, spp); sc = bpy.context.scene; l = bpy.data.lights.new('bounce', 'AREA'); l.energy = 120; l.size = 3.2; l.color = (1, .80, .80); o = bpy.data.objects.new('bounce', l); sc.collection.objects.link(o); o.location = (0, -2.6, -.9); o.rotation_euler = (Vector((0, 0, .45)) - o.location).to_track_quat('-Z', 'Y').to_euler()       # 바닥에서 되비치는 따뜻한 빛(배가 회색으로 죽지 않게)
    sc.view_settings.exposure = float(os.environ.get('PIG_EXPO', '-.50')); sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 1; sc.cycles.adaptive_threshold = .03 if spp > 16 else .08; sc.cycles.adaptive_min_samples = 0 if spp > 16 else 4; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 4; sc.cycles.denoising_quality = 'HIGH' if spp > 16 else 'FAST'
def shot(p): sc = bpy.context.scene; sc.render.filepath = p; bpy.ops.render.render(write_still=True)
