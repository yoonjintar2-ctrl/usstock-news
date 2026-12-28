"""샌디스크 올인 USB 마스코트 v5 (2026-12-22) — 캐릭터 바이블 6면도에 맞춘 새 모델.
usb_base.py(v4)의 자세·입·표정 규칙을 그대로 쓰고 모양·재질·손·조명만 새로 만든다 → gestures/expressions/talk_render2 호환.
바뀐 것: ①만화 외곽선 제거 ②진짜 속이 빈 금속 단자(뚫린 구멍·접점) ③고리 구멍을 아래로(바이블 고정 규칙), 뒷면 빨간 테두리+검정 판
④손가락이 따로 움직이는 손(메타볼): 펴기·주먹·가리키기·엄지 ⑤두꺼운 팔다리·신발 ⑥무광 고무 재질·입체 눈썹 ⑦밝은 스튜디오 조명
눈은 A안(무광 프린트 눈, 반사점 1개) 유지."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler
import usb_base as B
from usb_base import P, mat, give, empty, sphere, box, superq_mesh, tube_curve, make_strip, update_mouth, render, save
B.MOUTH_N = 41
BA, BB, BC = 0.535, 0.29, 0.73
FRONT = B.FRONT; EYE_X, EYE_Z = B.EYE_X, B.EYE_Z
HIP_X = 0.215

# ---------------------------------------------------------------- 모양 도구
def rrect(a, z0, z1, rt, rb, n=14):
    """둥근 사각 외곽선: d 만큼 안으로 줄인 점 목록을 돌려주는 함수"""
    def f(d):
        A = a - d; Z0 = z0 + d; Z1 = z1 - d; out = []
        for cx, cz, r, s in ((A, Z1, rt, 0), (-A, Z1, rt, 90), (-A, Z0, rb, 180), (A, Z0, rb, 270)):
            r = max(0.004, r - d); ox = cx - math.copysign(r, cx); oz = cz - r if cz == Z1 else cz + r
            for i in range(n + 1):
                t = math.radians(s + 90 * i / n); out.append((ox + r * math.cos(t), oz + r * math.sin(t)))
        return out
    return f

def slab(name, outline, y0, y1, r0, r1, m, pa, k=9):
    """외곽선을 y0(앞)→y1(뒤)로 밀어 낸 판. r0/r1 = 앞/뒤 모서리 둥글기"""
    rings = [(r0 * 1.35, y0)]
    for i in range(k + 1):
        t = math.pi / 2 * i / k; rings.append((r0 * (1 - math.sin(t)), y0 + r0 * (1 - math.cos(t))))
    for i in range(k + 1):
        t = math.pi / 2 * i / k; rings.append((r1 * (1 - math.cos(t)), y1 - r1 * (1 - math.sin(t))))
    rings.append((r1 * 1.35, y1))
    vs = []; fs = []; n = 0
    for d, y in rings:
        pts = outline(d); n = len(pts); vs += [(x, y, z) for x, z in pts]
    for i in range(len(rings) - 1):
        for j in range(n):
            j2 = (j + 1) % n; fs.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); give(ob, m); ob.parent = pa; P[name] = ob
    return ob

def plate(name, outer, holes, y, half, bevel, m, pa):
    """구멍 뚫린 판(2D 커브)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = half - bevel; cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.offset = -bevel
    for pts in [outer] + holes:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True; sp.use_smooth = True
        for p, q in zip(sp.points, pts): p.co = (q[0], q[1], 0, 1)
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(m)
    ob.rotation_euler = (math.pi / 2, 0, 0); ob.location = (0, y, 0); ob.parent = pa; P[name] = ob
    return ob

def smooth_poly(corners, r=0.05, n=8):
    """모서리를 둥글린 다각형"""
    out = []; N = len(corners)
    for i, c in enumerate(corners):
        a, b, c2 = Vector(corners[i - 1]), Vector(c), Vector(corners[(i + 1) % N])
        rr = min(r, (a - b).length * .48, (c2 - b).length * .48); p0 = b + (a - b).normalized() * rr; p2 = b + (c2 - b).normalized() * rr
        for k in range(n + 1): t = k / n; q = p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p2 * t * t; out.append((q.x, q.y))
    return out

def boolean(ob, cut):
    md = ob.modifiers.new('cut', 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me
    bpy.data.objects.remove(cut, do_unlink=True)

# ---------------------------------------------------------------- 재질
def _nodes(m): return m.node_tree, m.node_tree.nodes['Principled BSDF']
def rubber(name, col, rough, bump=0.06, coat=0.0, spec=0.4, sheen=0.25, edge=1.5, grain=130, sss=0.0):
    """소프트터치 고무: 고운 알갱이 결(가까이서 보임) + 손때처럼 고르지 않은 광택 + 닳은 모서리가 살짝 밝음 + 가장자리 보송함(sheen)"""
    m = mat(name, col, rough=rough, coat=coat, spec=spec); nt, b = _nodes(m); N = nt.nodes.new; K = nt.links.new
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45; b.inputs['Sheen Tint'].default_value = (1, .96, .92, 1)
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.06, .012, .008); b.inputs['Subsurface Scale'].default_value = .5
    tc = N('ShaderNodeTexCoord')
    n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = grain; n1.inputs['Detail'].default_value = 3
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 2.6; n2.inputs['Detail'].default_value = 5; n2.inputs['Distortion'].default_value = .6
    n3 = N('ShaderNodeTexVoronoi'); n3.inputs['Scale'].default_value = grain * .42
    for n in (n1, n2, n3): K(tc.outputs['Object'], n.inputs['Vector'])
    ad = N('ShaderNodeMath'); ad.operation = 'ADD'; K(n1.outputs['Fac'], ad.inputs[0]); K(n3.outputs['Distance'], ad.inputs[1])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.012
    K(ad.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7
    mr.inputs['To Min'].default_value = rough - 0.11; mr.inputs['To Max'].default_value = rough + 0.09
    K(n2.outputs['Fac'], mr.inputs['Value']); K(mr.outputs[0], b.inputs['Roughness'])
    if edge > 1:                                              # 볼록한 모서리(포인티니스)만 살짝 밝게
        g = N('ShaderNodeNewGeometry'); er = N('ShaderNodeMapRange'); er.inputs['From Min'].default_value = .505; er.inputs['From Max'].default_value = .56
        K(g.outputs['Pointiness'], er.inputs['Value']); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs['A'].default_value = (*col, 1); mx.inputs['B'].default_value = (*[min(1, c * edge) for c in col], 1); K(er.outputs[0], mx.inputs['Factor']); K(mx.outputs['Result'], b.inputs['Base Color'])
    return m
def brushed(name):
    m = mat(name, (0.66, 0.65, 0.63), rough=0.28, metal=1.0); nt, b = _nodes(m); b.inputs['Anisotropic'].default_value = 0.45
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (90, 90, 1.5)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2; n.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.17; mr.inputs['To Max'].default_value = 0.40
    nt.links.new(n.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    return m
def iris_mat():
    m = mat('Iris', (0.11, 0.05, 0.022), rough=0.6); nt, b = _nodes(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 0.8
    nt.links.new(sx.outputs['Z'], mr.inputs['Value'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (0.105, 0.040, 0.014, 1); r.color_ramp.elements[1].color = (0.016, 0.007, 0.004, 1)
    nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    return m
def materials():
    return dict(body=rubber('Charcoal', (0.0150, 0.0152, 0.0172), 0.44, 0.035, spec=.42, sheen=.12, edge=2.2, grain=210), glove=rubber('Glove', (0.0170, 0.0168, 0.0178), 0.60, 0.10, spec=.32, sheen=.40, edge=1.0, grain=150),
        red=rubber('RedPlastic', (0.40, 0.004, 0.004), 0.36, 0.05, coat=0.10, spec=.40, sheen=.08, edge=1.25, sss=.12), metal=brushed('Silver'),
        gold=mat('Gold', (0.9, 0.62, 0.28), rough=0.3, metal=1.0), hole=mat('Hole', (0.008, 0.008, 0.009), rough=0.8),
        white=mat('EyeWhite', (0.70, 0.685, 0.65), rough=0.62), iris=iris_mat(), iris_ring=mat('IrisRing', (0.010, 0.007, 0.006), rough=0.5),
        pupil=mat('Pupil', (0.005, 0.004, 0.004), rough=0.5), hi=mat('Highlight', (0.85, 0.82, 0.78), rough=0.7, emit=(0.6, 0.58, 0.55)),
        ink=mat('Ink', (0.006, 0.006, 0.007), rough=0.6), brow=mat('Brow', (0.004, 0.004, 0.005), rough=0.5),
        cavity=mat('MouthCavity', (0.13, 0.006, 0.010), rough=0.6), tongue=mat('Tongue', (0.62, 0.12, 0.13), rough=0.45), teeth=mat('Teeth', (0.86, 0.85, 0.82), rough=0.4),
        blush=mat('Blush', (0.40, 0.060, 0.060), rough=0.85))

# ---------------------------------------------------------------- 손: 손가락 굽힘 0 펴기 ~ 1 주먹
# [검지, 중지, 약지, 엄지 굽힘, 벌림, 손바닥 방향 x(+ 안쪽) y(- 앞) z, 손가락 방향 x(+ 안쪽) y z, 손가락 방향 지정 비중]
SHAPE = {
 'relax': (.26, .30, .36, .25, .35,  .80, -.45, 0,  0, 0, 0, 0),
 'open':  (.04, .02, .05, .00, 1.0,  .10, -1, .15, 0, 0, 0, 0),
 'up':    (.12, .16, .20, .05, .80,  .15, -.55, .85, 0, 0, 0, 0),
 'fist':  (1.0, 1.0, 1.0, .95, .00,  .35, -1, 0,   0, 0, 0, 0),
 'point': (.00, 1.0, 1.0, .95, .00,  .20, -1, 0,   0, 0, 0, 0),
 'shh':   (.00, 1.0, 1.0, .95, .00,  .3, 1, 0,     .05, -.25, 1, 1.0),
 'vee':   (.00, .00, 1.0, .95, .90,  .10, -1, 0,   0, 0, 0, 0),
 'grip':  (.72, .74, .78, .60, .00,  .60, -.8, 0,  0, 0, 0, 0),
 'fwd':   (.00, 1.0, 1.0, .20, .00,  1, 0, 0,      .10, -1, .10, 1.0),      # 앞으로 가리킴(손가락 총)
 'stop':  (.00, .00, .02, .05, .55,  0, -1, 0,     0, 0, 1, .85),           # 손바닥을 앞으로, 손끝 위
 'down':  (.10, .12, .16, .15, .35,  0, 0, -1,     .55, -.8, 0, .7),        # 손바닥 아래로
 'thumb': (1.0, 1.0, 1.0, -.35, .0,  1, 0, 0,      .30, -1, .05, 1.0),
 'in':    (.10, .10, .12, .15, .30,  1, .15, 0,    0, 0, 0, 0),
 'back':  (.18, .20, .24, .25, .45,  .1, 1, 0,     0, 0, 0, 0),
}
_hand = {'L': SHAPE['relax'], 'R': SHAPE['relax']}
def _ball(mb, r):
    e = mb.elements.new(type='BALL'); e.radius = r / 0.60; e.stiffness = 2.2; return e
FR = [(0.044, .062), (0.043, .058), (0.040, .054)]          # 마디 반지름, 길이
def make_hand(nm, m, pa):
    mb = bpy.data.metaballs.new(f'hand{nm}'); mb.resolution = 0.016; mb.render_resolution = 0.011; mb.threshold = 0.55
    ob = bpy.data.objects.new(f'hand{nm}', mb); bpy.context.scene.collection.objects.link(ob); mb.materials.append(m); ob.parent = pa
    els = [_ball(mb, .066) for _ in range(5)] + [_ball(mb, .036) for _ in range(3 * 5)] + [_ball(mb, .038) for _ in range(4)]
    P[f'meta_{nm}'] = ob
def set_hand(nm, sx, v):
    el = P[f'meta_{nm}'].data.elements; c = v[:3]; ct = v[3]; spr = v[4]
    for e, p in zip(el[:5], ((0, 0, .035), (.042, 0, -.012), (-.042, 0, -.012), (0, 0, -.030), (0, -.012, .0))): e.co = p
    i = 5
    for f in range(3):                                     # f=0 검지(엄지 쪽)
        x = sx * (.056 - .056 * f); p = Vector((x, 0, -.055)); fan = sx * (1 - f) * (.10 + .30 * spr); a = c[f] * .35
        for s in range(5):
            el[i].co = p; el[i].radius = (.0365 - .0016 * s) / .60; i += 1
            a += c[f] * .72; st = .033 if s else .026
            p = p + Vector((math.sin(fan) * math.cos(a), -math.sin(a), -math.cos(a) * math.cos(fan))) * st
    p = Vector((sx * .070, -.012, .012)); a = .95 - 1.05 * max(0, ct) - .55 * min(0, ct); fw = .25 + 1.0 * max(0, ct)   # 엄지
    for s in range(4):
        el[i].co = p; el[i].radius = (.040 - .0015 * s) / .60; i += 1
        p = p + Vector((sx * math.sin(a), -math.sin(fw) * .7, -math.cos(a))).normalized() * .034; a -= .28 * max(0, ct); fw += .2 * max(0, ct)

def _arm(nm, sx, off):
    v = _hand[nm]; sh = P[f'shoulder_{nm}']; hd = P[f'hand_{nm}']
    H = Vector((sx * (0.720 + (min(.17, off[0] * .72) if off[0] > 0 else off[0])), -0.13 + off[1], -0.33 + off[2])); S = Vector(sh.location); hd.location = H
    f = (H - S).normalized(); g = Vector((-sx * v[8], v[9], v[10]))
    if v[11] > 0.01 and g.length > .01: f = (f * (1 - v[11]) + g.normalized() * v[11]).normalized()
    elif v[11] <= .01: f = (f + Vector((0, 0, -.25 if off[2] < .2 else .15))).normalized()      # 손목이 살짝 꺾여 자연스럽게
    p = Vector((-sx * v[5], v[6], v[7])); p = p - f * p.dot(f)
    if p.length < .05: p = Vector((0, -1, 0)) - f * -f.y
    p.normalize(); z = -f; y = -p; x = y.cross(z)
    R = Matrix((x, y, z)).transposed().to_quaternion()
    tw = off[3] if len(off) > 3 else 0.0
    hd.rotation_mode = 'QUATERNION'; hd.rotation_quaternion = R @ Euler((0, 0, math.radians(sx * tw * .25))).to_quaternion()
    up = min(1, max(0, off[2] / .8)); S = S + Vector((-sx * .02 * up, 0, .055 * up))                 # 어깨 들림
    W = H + z * .115; dist = (W - S).length; slack = math.sqrt(max(0, .35 ** 2 - (dist / 2) ** 2))      # 팔 길이가 일정한 것처럼 접힘
    pole = Vector((sx * (.75 - .25 * up), .55 - .2 * up, -.45 - .3 * up)).normalized()                     # 팔꿈치는 바깥·뒤·아래로
    ax = (W - S).normalized(); pole = (pole - ax * pole.dot(ax)); pole = pole.normalized() if pole.length > .05 else Vector((sx, 0, 0))
    mid = (S + W) / 2 + pole * (.55 * slack) + z * .03
    pts = [S + Vector((-sx * .05, 0, 0.0)), S + Vector((sx * .040, 0, -.045 + .09 * min(1, max(0, off[2])))), mid, W + z * .055, W - z * .03]
    for q, c in zip(P[f'arm_{nm}'].data.splines[0].points, pts): q.co = (*c, 1)
    set_hand(nm, sx, v)
B._arm = _arm

def _leg(nm, sx, M4, off, hop):
    """발은 바닥에, 골반 위치(M4)에서 발목까지 다리를 잇고 가까워지면 무릎이 앞으로 굽는다. off = (바깥, 앞(-), 위, 발끝 들기°)"""
    ft = P[f'foot_{nm}']; A = Vector((sx * (HIP_X + .035 + off[0]), -.02 + off[1], -1.166 + off[2] + hop + (.235 * math.sin(math.radians(-off[3])) if off[3] < 0 else 0))); ft.location = A      # 까치발: 발끝은 바닥에 두고 뒤꿈치가 올라간다
    ft.rotation_euler = (math.radians(-off[3]), 0, math.radians(sx * 7 + (off[4] if len(off) > 4 else 0)))
    an = A + ft.rotation_euler.to_matrix() @ Vector((-sx * .012, -.012, .125)); hp = M4 @ Vector((sx * HIP_X, -.03, -.62))
    d = (hp - an).length; bend = max(0, .435 - d); kn = (hp + an) / 2 + Vector((sx * (.012 + .35 * bend), -.02 - 1.25 * bend, .0))
    for q, c in zip(P[f'leg_{nm}'].data.splines[0].points, (hp + (hp - an).normalized() * .06, hp * .72 + kn * .28, kn, an)): q.co = (*c, 1)

P_LIGHT = {}
PIV = Vector((0, 0, -.72))                                   # 몸은 골반(아래쪽)을 축으로 기울어진다
def pose(hand_l=None, hand_r=None, sway=0.0, sink=0.0, twist=0.0, spin=0.0, foot_l=(0, 0, 0, 0), foot_r=(0, 0, 0, 0), round=0.0, wide=0.0, foothop=None, **k):
    """추가(12/29): sway 골반 좌우 · sink 무릎 굽혀 앉기 · twist 몸 비틀기° · spin 제자리 회전° · foot_* 발 · round 오므린 입(ㅗㅜ) · wide 옆으로 벌린 입(ㅣㅡ)"""
    _hand['L'] = tuple(hand_l) if hand_l is not None else SHAPE['relax']; _hand['R'] = tuple(hand_r) if hand_r is not None else SHAPE['relax']
    lean, nod, yaw, bob, hop = (k.get(n, 0.0) for n in ('lean', 'nod', 'yaw', 'bob', 'hop'))
    B.pose(**{**k, 'lean': 0, 'nod': 0, 'yaw': 0, 'bob': 0, 'hop': 0})
    hip, body = P['hip'], P['body']; e1 = Euler((math.radians(nod * .35), math.radians(lean * .55), math.radians((yaw + twist) * .45))); e2 = Euler((math.radians(nod * .65), math.radians(lean * .65), math.radians((yaw + twist) * .55)))
    hip.rotation_euler = e1; hip.location = Vector((sway, 0, hop - sink)) + PIV - e1.to_matrix() @ PIV
    sq = k.get('squash', 0.0); sc = Vector((1 + sq * .5, 1 + sq * .5, 1 - sq)); body.rotation_euler = e2
    body.location = Vector((0, 0, max(-.03, min(.03, bob)))) + PIV - e2.to_matrix() @ Vector((PIV.x * sc.x, PIV.y * sc.y, PIV.z * sc.z))
    P['root'].rotation_euler = (0, 0, math.radians(spin))
    side = min(1.0, abs(math.sin(math.radians(spin + (yaw + twist) * .8))) / .75) if abs(spin) % 360 > 1 or abs(yaw + twist) > 14 else 0.0      # 몸을 돌리면 옆 조명이 앞면에 그대로 비쳐 하얗게 번쩍임 → 그만큼 줄인다
    for n in ('stripL', 'stripR'):
        L = bpy.data.objects.get(n)
        if L: L.data.energy = P_LIGHT.setdefault(n, L.data.energy) * (1 - .90 * side)
    M4 = Matrix.LocRotScale(hip.location, e1, None) @ Matrix.LocRotScale(body.location, e2, sc); fh = hop if foothop is None else foothop
    _leg('L', -1, M4, foot_l, fh); _leg('R', 1, M4, foot_r, fh)
    P['mouth'].scale = (1 - .42 * round + .16 * wide, 1, 1 + .10 * round - .22 * wide)
    o = k.get('open', 0.0); shut = o < .05
    for n in ('mouth_cav',): P[n].hide_render = shut
    if shut:
        top, _ = B.mouth_curves(0.0, k.get('smile', 1.0)); c = []
        for i, (x, z) in enumerate(top):
            q = -1 + 2 * i / (B.MOUTH_N - 1); h = .0095 * (1 - q ** 6) + .002; c += [(x * 1.12, z + h - .012), (x * 1.12, z - h - .012)]
        B.set_strip(P['mouth_line'], c, FRONT - .0025)
    P['mouth_line'].hide_render = not shut; P['mouth_ink'].hide_render = shut
    for nm in 'LR':                                         # 눈 테두리는 감길 때도 얇게만
        P[f'blush_{nm}'].hide_render = k.get('blush', 0) < .02
        sh = P[f'eye_white_{nm}'].hide_render; P[f'eye_ink_{nm}'].hide_render = sh; P[f'shut_{nm}'].hide_render = not sh; P[f'shut_{nm}'].scale.z = 1.0 if k.get('smile', 1.0) > 0 else -0.8

# ---------------------------------------------------------------- 빌드
def build():
    sc = bpy.context.scene
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    P.clear(); M = materials()
    root = empty('root'); hip = empty('hip', (0, 0, 0), root); bp = empty('body', (0, 0, 0), hip)
    # 몸통(앞 껍데기) → 빨간 테두리 → 뒤판
    slab('body_mesh', rrect(BA, -BC, BC, .17, .23, 18), FRONT, .185, .120, .02, M['body'], bp, 12)
    slab('swivel', rrect(BA + .016, -BC - .016, BC + .016, .185, .245, 18), .165, .250, .024, .030, M['red'], bp, 6)
    slab('rear', rrect(BA - .040, -BC + .045, BC - .040, .150, .20, 18), .235, .300, .01, .045, M['body'], bp, 8)
    # 아래 고리(키링) — 바이블: 항상 아래
    tail = smooth_poly([(-.40, -.60), (.40, -.60), (.36, -.80), (.17, -.965), (-.17, -.965), (-.36, -.80)], .10)
    slot = smooth_poly([(-.155, -.815), (.155, -.815), (.125, -.895), (-.125, -.895)], .035)
    plate('tail', tail, [slot], .208, .040, .016, M['red'], bp)
    # USB-A 단자: 속이 빈 금속 껍데기
    pl = empty('plug', (0, -.030, BC - .03), bp)
    sh = slab('plug_shell', rrect(.300, -.122, .122, .030, .030, 6), 0, .52, .002, .010, M['metal'], pl, 4); sh.rotation_euler = (math.pi / 2, 0, 0)
    for v in sh.data.vertices: v.co = (v.co.x, v.co.y, v.co.z)
    me = sh.data; me.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.flip_normals(); sh.rotation_euler = (0, 0, 0)
    inv = pl.matrix_world
    bpy.context.view_layer.update(); O = pl.matrix_world.translation.copy()
    def cutter(loc, half):
        c = box('_cut', (0, 0, 0), half, M['hole']); c.location = O + Vector(loc); P.pop('_cut', None); bpy.context.view_layer.update(); return c
    boolean(sh, cutter((0, 0, .36), (.278, .100, .22)))
    for sx in (-1, 1):
        boolean(sh, cutter((sx * .125, -.115, .315), (.050, .035, .046))); boolean(sh, cutter((sx * .125, .115, .315), (.050, .035, .046)))
    sh.data.materials.clear(); sh.data.materials.append(M['metal'])
    for p in sh.data.polygons: p.material_index = 0; p.use_smooth = True
    sh.data.set_sharp_from_angle(angle=math.radians(35))
    bv = sh.modifiers.new('bv', 'BEVEL'); bv.width = .005; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50)
    box('plug_dark', (0, .0, .24), (.276, .098, .06), M['hole'], pa=pl)
    box('plug_tongue', (0, .045, .36), (.262, .035, .15), M['hole'], bevel=.006, pa=pl)
    for i in range(4): box(f'plug_pin{i}', ((i - 1.5) * .12, .006, .39), (.032, .004, .11), M['gold'], pa=pl)
    for sx, nm in ((-1, 'L'), (1, 'R')):                    # 구멍 안쪽 스프링 접점
        s = box(f'plug_spring_{nm}', (sx * .125, -.078, .300), (.030, .004, .040), M['metal'], bevel=.003, pa=pl); s.rotation_euler = (math.radians(14), 0, 0)
    box('plug_gasket', (0, -.030, BC - .004), (.318, .138, .010), M['hole'], bevel=.01, pa=bp)

    # 눈(A안: 무광·반사점 1개)
    for sx, nm in ((-1, 'L'), (1, 'R')):
        ex = sx * EYE_X; e = empty(f'eye_{nm}', (ex, FRONT - .004, EYE_Z), bp)
        sphere(f'eye_ink_{nm}', (0, .010, 0), (.121, .020, .150), M['ink'], seg=64, ring=32, pa=e)
        sphere(f'eye_white_{nm}', (0, .003, 0), (.110, .022, .139), M['white'], seg=64, ring=32, pa=e)
        lk = empty(f'look_{nm}', (sx * .012, 0, -.012), e); lk.scale = (1, .6, 1)
        sphere(f'iris_ring_{nm}', (0, -.032, 0), (.078, .014, .092), M['iris_ring'], seg=56, ring=28, pa=lk)
        sphere(f'iris_{nm}', (0, -.038, -.003), (.070, .012, .083), M['iris'], seg=56, ring=28, pa=lk)
        sphere(f'pupil_{nm}', (0, -.045, .002), (.049, .008, .060), M['pupil'], pa=lk)
        sphere(f'hi1_{nm}', (.022, -.053, .034), (.011, .003, .0135), M['hi'], pa=lk)
        b = empty(f'brow_{nm}', (ex + sx * .004, FRONT + .002, EYE_Z + .205), bp)
        t = tube_curve(f'brow_tube_{nm}', [(-sx * .080, 0, .002), (-sx * .045, 0, .022), (sx * .008, 0, .030), (sx * .058, 0, .010), (sx * .090, 0, -.030)], .0205, M['brow'], pa=b); t.scale = (1, .75, 1)
        for q, r in zip(t.data.splines[0].points, (.55, .95, 1.1, .85, .35)): q.radius = r
        for k in ('lid', 'lidlow', 'lash'): P[f'{k}_{nm}'] = empty(f'{k}_{nm}', (0, 0, 0), bp)
        w = tube_curve(f'shut_{nm}', [(-.092, 0, -.022), (-.055, 0, .018), (0, 0, .034), (.055, 0, .018), (.092, 0, -.022)], .0135, M['brow'], pa=bp); w.location = (ex, FRONT + .002, EYE_Z - .03)
        sphere(f'blush_{nm}', (ex + sx * .070, FRONT + .001, EYE_Z - .190), (.055, .004, .030), M['blush'], pa=bp)
    mp = empty('mouth', (0, 0, B.MOUTH_Z), bp)
    for n, mm in (('mouth_ink', 'ink'), ('mouth_cav', 'cavity'), ('teeth', 'teeth')): make_strip(n, M[mm], FRONT, mp)
    make_strip('mouth_line', mat('MouthLine', (0.155, 0.012, 0.010), rough=.6), FRONT, mp)
    sphere('tongue', (0, FRONT, 0), (.05, .004, .03), M['tongue'], pa=mp); update_mouth(0.0)
    # 가슴: 채널 체커 무늬(양각)
    s = .056
    for i, (cx, cz) in enumerate([(1, 0), (0, 1), (1, 2), (0, 3)]):
        box(f'emb_{i}', ((cx - .5) * s * 1.02, FRONT - .003, -.325 + (1.5 - cz) * s * 1.02), (s / 2, .012, s / 2), M['red'], bevel=.006, seg=3, pa=bp)
    # 팔·손
    for sx, nm in ((-1, 'L'), (1, 'R')):
        empty(f'shoulder_{nm}', (sx * .50, -.03, -.02), bp); hd = empty(f'hand_{nm}', (sx * .7, -.16, -.36), bp); hd.scale = (1.17,) * 3
        a = tube_curve(f'arm_{nm}', [(0, 0, 0)] * 5, .074, M['glove'], pa=bp); a.data.bevel_resolution = 10
        for q, r in zip(a.data.splines[0].points, (1.2, 1.2, 1.08, 1.0, .98)): q.radius = r
        make_hand(nm, M['glove'], hd)
        c = superq_mesh(f'cuff_{nm}', .088, .088, .033, e1=.55, e2=1.0, nu=20, nv=48); c.location = (0, 0, .105); give(c, M['red']); c.parent = hd; P[f'cuff_{nm}'] = c
    # 다리·신발
    for sx, nm in ((-1, 'L'), (1, 'R')):
        l = tube_curve(f'leg_{nm}', [(sx * HIP_X, -.03, -.62), (sx * (HIP_X + .008), -.03, -.84), (sx * (HIP_X + .020), -.03, -1.05), (sx * (HIP_X + .020), -.03, -1.05)], .098, M['glove'], pa=root); l.data.bevel_resolution = 10
        for q, r in zip(l.data.splines[0].points, (1.10, 1.02, .98, 1.0)): q.radius = r
        x = sx * (HIP_X + .035); ft = empty(f'foot_{nm}', (x, -.02, -1.166), root)          # 발뒤꿈치 쪽 바닥이 회전 중심
        sh_ = superq_mesh(f'shoe_{nm}', .148, .205, .125, e1=.80, e2=.85, nu=36, nv=56); sh_.location = (0, -.065, .091); give(sh_, M['glove']); sh_.parent = ft; P[f'shoe_{nm}'] = sh_
        for v in sh_.data.vertices:                          # 바닥은 평평, 발끝은 도톰
            v.co.z = max(v.co.z, -.058); v.co.z *= 1 - .18 * max(0, v.co.y / .205)
        so = superq_mesh(f'sole_{nm}', .160, .217, .030, e1=.45, e2=.85, nu=16, nv=56); so.location = (0, -.065, .028); give(so, M['red']); so.parent = ft; P[f'sole_{nm}'] = so
    root.location = (0, 0, 1.16); studio(); pose(); return P

# ---------------------------------------------------------------- 조명: 흰 스튜디오(점심 3D A안 배경과 같은 결)
def studio(gain=None):
    g = gain or float(os.environ.get('V5_GAIN', 1.0))
    for ob in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(ob, do_unlink=True)
    w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (1.0, .965, .92, 1); bg.inputs['Strength'].default_value = .42 * g
    def area(n, loc, e, sx, sy, col, tgt=(0, 0, 1.2)):
        d = bpy.data.lights.new(n, 'AREA'); d.shape = 'RECTANGLE'; d.size = sx; d.size_y = sy; d.energy = e * g; d.color = col
        o = bpy.data.objects.new(n, d); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area('key', (-3.0, -4.0, 4.6), 700, 2.4, 2.4, (1, .97, .93)); area('fill', (3.8, -3.4, 1.8), 85, 3.5, 3.5, (.90, .95, 1))
    area('stripL', (-3.0, 1.3, 1.9), 270, .8, 3.6, (1, .98, .95)); area('stripR', (3.0, 1.5, 2.0), 400, .8, 3.6, (1, .95, .88)); area('top', (0, .8, 5.2), 170, 2.6, 1.6, (1, 1, 1))
def setup_render(mode='pip', res=520, samples=40):
    lt = os.environ.pop('LIGHT', None)                       # 옛 조명 프리셋 이름이 와도 v5 조명을 쓴다
    B.setup_render(mode, res, samples)
    if lt: os.environ['LIGHT'] = lt
    sc = bpy.context.scene; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = .25; sc.cycles.max_bounces = 5; sc.cycles.use_adaptive_sampling = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'FAST' if samples <= 12 else 'HIGH'
    if mode == 'host': sc.render.resolution_x = int(res * 4 / 3)          # 정사각 화면: 팔을 벌려도 잘리지 않게(몸 크기는 그대로)
    if mode == 'host': bpy.data.objects['cam'].location = (.70, -7.6, 1.9); bpy.data.objects['cam_tgt'].location.z = float(os.environ.get('HOST_TZ', 1.375))
