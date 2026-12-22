"""월가 늬우스 마스코트 — 파란 CPU 칩 + 검은 유리 화면 얼굴 (2026-12-23 발행인 'B안' 확정)
샌디스크 올인 마스코트(usb_mascot.py)의 뼈대·동작·립싱크를 쓰고 몸·얼굴만 바꾼다.
wallst.sh setup 이 mascot3d 를 mascot3d_wallst 로 복사해 원본을 usb_base.py, 이 파일을 usb_mascot.py 로 둔다.
회사 로고·회사 글자는 넣지 않는다. 배 글자는 '월가'만(2026-12-23 채널을 인텔 올인 → 월가 늬우스로 바꾸며 교체)."""
import sys, os, math, bpy, bmesh
import usb_base as B
from mathutils import Vector, Euler
P = B.P
BW, BH, BD, CZ = 0.72, 0.69, 0.215, 0.03
SZ = 0.115                                        # 화면 중심 높이(몸 기준)
B.FRONT = -(BD + 0.052)
B.EYE_X, B.EYE_Z = 0.235, 0.20 + CZ
B.MOUTH_Z, B.MOUTH_HW = -0.105 + CZ, 0.150
B.SHOULDER = (0.70, 0.0, -0.14)
FONT = os.environ.get('WALLST_FONT', '/home/claude/usstock-news/assets/fonts/Pretendard-ExtraBold.otf')

def _link(name, me, m, pa, smooth=True):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m); ob.parent = pa; P[name] = ob; return ob
def slab(name, w, h, y0, y1, m, pa, cz=CZ, p=5.0, bevel=0.03, seg=6, cx=0.0, n=112):
    """둥근 네모 판(정면 -Y)"""
    bm = bmesh.new(); pts = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t)
        pts.append((cx + w * math.copysign(abs(c) ** (2 / p), c), cz + h * math.copysign(abs(s) ** (2 / p), s)))
    f = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(n): bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = _link(name, me, m, pa)
    v = ob.modifiers.new('bevel', 'BEVEL'); v.width = bevel; v.segments = seg; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(50); v.harden_normals = True
    return ob
def pinbox(name, x, z, hx, hz, m, pa): return B.box(name, (x, 0, z), (hx, 0.082, hz), m, bevel=0.022, seg=4, pa=pa)

def build():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    P.clear(); M = B.materials()
    glass = B.mat('Glass', (0.004, 0.007, 0.022), rough=0.22, coat=0.0, spec=0.25); glow = B.mat('Glow', (0.75, 0.93, 1.0), rough=0.6, emit=(0.72, 0.92, 1.0))
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.95
    txt = B.mat('Txt', (0.95, 0.96, 0.98), rough=0.5); deep = B.mat('Deep', (0.004, 0.028, 0.25), rough=0.45); boot = B.mat('Boot', (0.9, 0.92, 0.95), rough=0.5)
    root = B.empty('root'); hip = B.empty('hip', (0, 0, 0), root); body = B.empty('body', (0, 0, 0), hip)
    slab('body_mesh', BW, BH, -BD, BD, M['body'], body, bevel=0.13, seg=10)
    slab('rim', BW + 0.022, BH + 0.022, -0.055, 0.055, M['metal'], body, bevel=0.035, seg=6)
    slab('screen_rim', 0.585, 0.445, -(BD + 0.028), -BD + 0.05, M['metal'], body, cz=CZ + SZ, bevel=0.016, seg=5)
    slab('screen', 0.555, 0.415, -(BD + 0.048), -BD + 0.05, glass, body, cz=CZ + SZ, bevel=0.022, seg=6)
    for i in range(7): pinbox(f'pin_t{i}', (i - 3) * 0.162, CZ + BH + 0.05, 0.047, 0.062, M['gold'], body)
    for sx, nm in ((-1, 'L'), (1, 'R')):
        for k, z in enumerate((0.42, 0.26, 0.10, -0.40)): pinbox(f'pin_{nm}{k}', sx * (BW + 0.05), CZ + z, 0.066, 0.046, M['gold'], body)
    cu = bpy.data.curves.new('allin', 'FONT'); cu.font = bpy.data.fonts.load(FONT); cu.body = '월가'; cu.size = 0.235; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.010; cu.bevel_depth = 0.0015; cu.materials.append(txt)
    t = bpy.data.objects.new('allin', cu); bpy.context.scene.collection.objects.link(t); t.parent = body; t.location = (0, -(BD + 0.008), CZ - 0.475); t.rotation_euler = (math.pi / 2, 0, 0); P['allin'] = t
    for sx, nm in ((-1, 'L'), (1, 'R')):
        ex = sx * B.EYE_X; e = B.empty(f'eye_{nm}', (ex, B.FRONT, B.EYE_Z), body)
        B.sphere(f'eye_ink_{nm}', (0, 0.002, 0), (0.090, 0.006, 0.150), glow, pa=e)          # 감기면 빛나는 선으로 남음
        B.sphere(f'eye_white_{nm}', (0, 0, 0), (0.092, 0.007, 0.152), glow, pa=e)
        B.empty(f'look_{nm}', (0, 0, 0), e)
        br = B.empty(f'brow_{nm}', (ex, B.FRONT, B.EYE_Z + 0.205), body)
        B.tube_curve(f'brow_tube_{nm}', [(-0.095, 0, 0), (0, 0, 0.004), (0.095, 0, 0)], 0.017, glow, pa=br)
        for k in ('lid', 'lidlow', 'lash'): B.sphere(f'{k}_{nm}', (0, 0, 0), (0.001,) * 3, M['ink'], pa=e)
        B.sphere(f'blush_{nm}', (ex, 0, 0), (0.001,) * 3, M['ink'], pa=body)
    mp = B.empty('mouth', (0, 0, B.MOUTH_Z), body)
    for n_ in ('mouth_ink', 'mouth_cav', 'teeth'): B.make_strip(n_, glow, B.FRONT, mp)
    B.sphere('tongue', (0, B.FRONT, 0), (0.05, 0.004, 0.03), M['tongue'], pa=mp); B.update_mouth(0.0)
    for sx, nm in ((-1, 'L'), (1, 'R')):
        B.empty(f'shoulder_{nm}', (sx * B.SHOULDER[0], B.SHOULDER[1], B.SHOULDER[2]), body)
        hand = B.empty(f'hand_{nm}', (sx * 0.9, -0.16, -0.36), body)
        B.tube_curve(f'arm_{nm}', [(0, 0, 0)] * 3, 0.066, M['glove'], pa=body)
        g = B.empty(f'glove_{nm}', (0, 0, 0), hand)
        B.sphere(f'palm_{nm}', (0, 0, 0), (0.108, 0.086, 0.096), M['glove'], pa=g)
        for k in range(3): B.sphere(f'finger_{nm}{k}', (sx * 0.02 + (k - 1) * 0.064, -0.050, -0.072), (0.041, 0.050, 0.058), M['glove'], pa=g)
        B.sphere(f'thumb_{nm}', (-sx * 0.088, -0.048, 0.008), (0.039, 0.043, 0.055), M['glove'], pa=g)
        for q, (z, m_, r) in enumerate(((0.078, M['metal'], 0.090), (0.106, M['red'], 0.093), (0.134, M['metal'], 0.090))):
            c = B.superq_mesh(f'cuff_{nm}{q}', r, r, 0.017, e1=0.6, e2=1.0, nu=16, nv=40); c.location = (0, 0, z); c.data.materials.append(m_); c.parent = g; P[f'cuff_{nm}{q}'] = c
        x = sx * (B.HIP_X + 0.02)
        B.tube_curve(f'leg_{nm}', [(x, 0, -0.55), (x, 0, -0.76), (x, 0, -0.90)], 0.090, M['glove'], pa=hip)
        f = B.superq_mesh(f'foot_{nm}', 0.150, 0.205, 0.120, e1=0.9, e2=0.95, nu=40, nv=80); f.location = (x + sx * 0.012, -0.075, -0.905); f.rotation_euler = (0, 0, math.radians(sx * 8)); f.data.materials.append(M['glove']); f.parent = hip; P[f'foot_{nm}'] = f
        s = B.superq_mesh(f'sole_{nm}', 0.164, 0.220, 0.036, e1=0.5, e2=0.95, nu=20, nv=80); s.location = (x + sx * 0.012, -0.075, -0.980); s.rotation_euler = f.rotation_euler; s.data.materials.append(boot); s.parent = hip; P[f'sole_{nm}'] = s
    root.location = (0, 0, 1.05); B.lights(); B.world(); B.pose(); return P

REACH = 0.97
def _arm(nm, sx, off):
    sh = P[f'shoulder_{nm}']; hd = P[f'hand_{nm}']; ox = off[0] * (1.25 if off[0] < 0 else 0.6)
    hd.location = (sx * (REACH + ox), -0.21 + min(0, off[1]) * 1.15 - (0.12 if ox < -0.1 else 0), -0.42 + off[2] * 1.02)
    S = Vector(sh.location); H = Vector(hd.location); mid = (S + H) / 2 + Vector((sx * 0.09, -0.02, -0.02)); end = H + (S - H).normalized() * 0.07
    for p, q in zip(P[f'arm_{nm}'].data.splines[0].points, (S + Vector((-sx * 0.05, 0, 0)), mid, end)): p.co = (*q, 1)
    tw = off[3] if len(off) > 3 else 0.0; H0 = Vector((sx * REACH, -0.21, -0.42)); d0 = (S - H0).normalized(); d = (S - H).normalized()
    R0 = Euler((0.0, math.radians(sx * -18), math.radians(sx * -25 + tw))).to_quaternion()
    hd.rotation_mode = 'QUATERNION'; hd.rotation_quaternion = d0.rotation_difference(d) @ R0
_v4 = B.stage_light_v4
def stage_light_v4(scene='neutral'):
    _v4(scene)
    def col(n, c, **k):
        b = bpy.data.materials[n].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1)
        for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    col('Charcoal', (0.006, 0.085, 0.80), Roughness=0.36, Coat_Weight=0.3); col('Glove', (0.006, 0.085, 0.80), Roughness=0.38, Coat_Weight=0.2)
    col('RedPlastic', (0.05, 0.62, 1.0), Roughness=0.35); col('Silver', (0.66, 0.70, 0.76), Metallic=0.95, Roughness=0.26)
    col('Gold', (1.0, 0.55, 0.075), Metallic=0.62, Roughness=0.30)
_pose = B.pose
def pose(**k):
    lk = k.get('look', (0, 0)); bt = k.get('brow_tilt', 0); k['blush'] = 0; k['brow_tilt'] = -1.5 * bt; _pose(**k)
    for sx, nm in ((-1, 'L'), (1, 'R')):
        e = P[f'eye_{nm}']; e.location.x = sx * B.EYE_X + 0.045 * lk[0]; e.location.z += 0.03 * lk[1]
        P[f'brow_tube_{nm}'].hide_render = abs(bt) < 0.12
    for n in ('teeth', 'tongue'): P[n].hide_render = True
_curves = B.mouth_curves
def mouth_curves(o, smile=1.0):
    top, bot = _curves(o, smile); return [(x, z + 0.010) for x, z in top], [(x, z - 0.008) for x, z in bot]
_setup = B.setup_render
def setup_render(*a, **k):
    _setup(*a, **k); v = bpy.context.scene.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.look = 'None'; v.exposure = float(os.environ.get('WALLST_EXPO', '-0.55'))
B.build = build; B._arm = _arm; B.stage_light_v4 = stage_light_v4; B.pose = pose; B.setup_render = setup_render; B.mouth_curves = mouth_curves
os.environ.setdefault('HOST_LENS', '86'); os.environ.setdefault('HOST_TZ', '1.16')
sys.modules[__name__] = B
