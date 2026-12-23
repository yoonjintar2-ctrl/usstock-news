"""AI 모의투자 채널 마스코트 — 돼지저금통 로봇 (2026-12-23 발행인 '채널명과 마스코트를 포함해 전체 컨셉을 바꾸자')
분홍 저금통 몸 + 검은 화면 얼굴(빛나는 눈·입) + 정수리 동전 구멍에 금화. usb_base 의 뼈대·동작·립싱크를 쓴다.
soxl.sh setup 이 mascot3d 를 mascot3d_pig 로 복사하고 원본을 usb_base.py, 이 파일을 usb_mascot.py 로 둔다."""
import sys, os, math, bpy, bmesh
import usb_base as B
from mathutils import Vector, Euler
P = B.P
C = lambda h: tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
FONT = os.environ.get('PIG_FONT', '/home/claude/usstock-news/assets/fonts/Pretendard-ExtraBold.otf')
BODY = (.80, .56, .69, .74, .80, .0, .06)                       # 반폭·반두께·반높이·모양·중심 y,z
B.FRONT = -.600; B.EYE_X, B.EYE_Z = .270, .165; B.MOUTH_Z, B.MOUTH_HW = -.190, .115; B.SHOULDER = (.70, 0, -.10); B.HIP_X = .30
def link(n, me, m, pa, smooth=True):
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
    if smooth and hasattr(me, 'polygons'):
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o.parent = pa; P[n] = o; return o
def sq(n, s, m, pa, loc=None, rot=(0, 0, 0), nu=64, nv=112):
    o = B.superq_mesh(n, s[0], s[1], s[2], e1=s[3], e2=s[4], nu=nu, nv=nv); o.location = loc or (0, s[5], s[6]); o.rotation_euler = [math.radians(v) for v in rot]
    o.data.materials.append(m); o.parent = pa; P[n] = o; return o
def slab(n, w, h, y0, y1, m, pa, cz=0., cx=0., p=5., bevel=.03, k=128):
    bm = bmesh.new(); pts = []
    for i in range(k):
        t = 2 * math.pi * i / k; c, s = math.cos(t), math.sin(t); pts.append((cx + w * math.copysign(abs(c) ** (2 / p), c), cz + h * math.copysign(abs(s) ** (2 / p), s)))
    f = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(k): bm.faces.new((f[i], f[(i + 1) % k], b[(i + 1) % k], b[i]))
    bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = link(n, me, m, pa)
    v = o.modifiers.new('b', 'BEVEL'); v.width = bevel; v.segments = 6; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(50); v.harden_normals = True; return o
def text(n, t, size, loc, m, pa, ext=.01, rot=(90, 0, 0)):
    cu = bpy.data.curves.new(n, 'FONT'); cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.body = t; cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.extrude = ext; cu.bevel_depth = .003
    cu.materials.append(m); o = bpy.data.objects.new(n, cu); bpy.context.scene.collection.objects.link(o); o.parent = pa; o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]; P[n] = o; return o
def coin(n, pa, loc, r, X, rot=(0, 0, 0)):
    e = B.empty(n, loc, pa); e.rotation_euler = [math.radians(v) for v in rot]
    slab(n + '_a', r, r, -.045, .045, X['gold'], e, p=2, bevel=.014); slab(n + '_b', r * .80, r * .80, -.050, .050, X['gold2'], e, p=2, bevel=.006); text(n + '_t', '₩', r * 1.15, (0, -.050, 0), X['gold'], e, ext=.012); return e
def ear(n, sx, X, pa):
    """앞으로 접힌 세모 귀"""
    e = B.empty(f'ear_{n}', (sx * .52, -.06, .66), pa); e.rotation_euler = (math.radians(10), math.radians(sx * 30), math.radians(sx * -10))
    def tri(nm, w, h, d, m, y):
        bm = bmesh.new(); pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48; r = 1 / max(math.cos((t - math.pi / 2) % (2 * math.pi / 3) - math.pi / 3), .5); r = min(r, 1.62) ** .82; pts.append((w * r * math.cos(t), h * r * math.sin(t)))
        f = [bm.verts.new((x, y - d, z)) for x, z in pts]; b = [bm.verts.new((x, y + d, z)) for x, z in pts]
        for i in range(48): bm.faces.new((f[i], f[(i + 1) % 48], b[(i + 1) % 48], b[i]))
        bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = link(nm, me, m, e)
        v = o.modifiers.new('b', 'BEVEL'); v.width = d * .95; v.segments = 6; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(50); v.harden_normals = True
    tri(f'ear_o{n}', .150, .165, .050, X['pink'], 0); tri(f'ear_i{n}', .088, .100, .020, X['deep'], -.042)
def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    P.clear(); M = B.materials(); m = B.mat; glow = C('#FFF1D0')
    X = dict(pink=m('G_pink', C('#FF8FB0'), rough=.34, coat=.35), deep=m('G_deep', C('#E8567F'), rough=.45, coat=.1), screen=m('G_screen', C('#1D1430'), rough=.16, coat=.6), rim=m('G_rim', C('#FFF3E4'), rough=.4, coat=.2),
             glow=m('G_glow', glow, rough=.6, emit=glow), hoof=m('G_hoof', C('#3B2559'), rough=.4, coat=.25), gold=m('G_gold', C('#FFC533'), rough=.28, metal=.55, coat=.3), gold2=m('G_gold2', C('#F0A216'), rough=.35, metal=.55), slot=m('G_slot', C('#7A2146'), rough=.7), blush=m('G_blush', C('#FF7FA3'), rough=.9, emit=C('#7A2C4C')))
    root = B.empty('root'); hip = B.empty('hip', (0, 0, 0), root); body = B.empty('body', (0, 0, 0), hip)
    sq('body_mesh', BODY, X['pink'], body)
    slab('rim', .600, .440, B.FRONT + .010, -.36, X['rim'], body, cz=.055, p=4.2, bevel=.030); slab('screen', .548, .388, B.FRONT + .002, -.40, X['screen'], body, cz=.055, p=4.2, bevel=.016)
    for sx, n in ((-1, 'L'), (1, 'R')): ear(n, sx, X, body)
    # 정수리 동전 구멍 + 금화
    sq('slot', (.30, .075, .030, .5, .6), X['slot'], body, loc=(0, -.02, .735), nu=20, nv=60); coin('coin', body, (0, -.02, .905), .235, X, rot=(0, 7, 0))
    # 코(화면 위로 튀어나온 돼지코)
    sq('snout', (.170, .085, .112, .62, 1.0), X['pink'], body, loc=(0, B.FRONT - .045, .030), nu=40, nv=80)
    for sx in (-1, 1): B.sphere(f'nos{sx}', (sx * .060, B.FRONT - .126, .032), (.022, .012, .034), X['deep'], pa=body)
    for sx, n in ((-1, 'L'), (1, 'R')):
        ex = sx * B.EYE_X; e = B.empty(f'eye_{n}', (ex, B.FRONT - .004, B.EYE_Z), body)
        slab(f'eye_ink_{n}', .074, .112, -.008, .004, X['glow'], e, p=2.6, bevel=.004, k=64); slab(f'eye_white_{n}', .01, .01, .002, .004, X['screen'], e, bevel=.001, k=12); lk = B.empty(f'look_{n}', (0, 0, 0), e)
        B.sphere(f'hi1_{n}', (0, .02, 0), (.001,) * 3, X['screen'], pa=lk)
        br = B.empty(f'brow_{n}', (ex, B.FRONT - .006, B.EYE_Z + .160), body); B.tube_curve(f'brow_tube_{n}', [(-.070, 0, -.006), (0, 0, .012), (.070, 0, -.006)], .0135, X['glow'], pa=br)
        for k in ('lid', 'lidlow', 'lash'): B.sphere(f'{k}_{n}', (0, 0, 0), (.001,) * 3, X['screen'], pa=e)
        B.sphere(f'blush_{n}', (sx * .400, B.FRONT - .001, .045), (.066, .004, .036), X['blush'], pa=body)
    mp = B.empty('mouth', (0, 0, B.MOUTH_Z), body)
    for a, b in (('mouth_ink', 'glow'), ('mouth_cav', 'screen'), ('teeth', 'screen')): B.make_strip(a, X[b], B.FRONT, mp)
    B.sphere('tongue', (0, B.FRONT, 0), (.05, .004, .03), X['deep'], pa=mp); B.update_mouth(0.)
    for sx, n in ((-1, 'L'), (1, 'R')):
        B.empty(f'shoulder_{n}', (sx * B.SHOULDER[0], 0, B.SHOULDER[2]), body); hd = B.empty(f'hand_{n}', (sx * .9, -.16, -.36), body); B.tube_curve(f'arm_{n}', [(0, 0, 0)] * 3, .088, X['pink'], pa=body)
        g = B.empty(f'glove_{n}', (0, 0, 0), hd); B.sphere(f'palm_{n}', (0, 0, 0), (.118, .098, .108), X['hoof'], pa=g)
        for k in range(2): B.sphere(f'finger_{n}{k}', (sx * .01 + (k - .5) * .098, -.045, -.070), (.058, .062, .066), X['hoof'], pa=g)
        B.sphere(f'thumb_{n}', (-sx * .098, -.048, .010), (.043, .047, .058), X['hoof'], pa=g)
        c = B.superq_mesh(f'cuff_{n}', .112, .112, .034, e1=.55, e2=1., nu=20, nv=40); c.location = (0, 0, .106); c.data.materials.append(X['rim']); c.parent = g; P[f'cuff_{n}'] = c
        x = sx * B.HIP_X; B.tube_curve(f'leg_{n}', [(x, 0, -.44), (x, 0, -.64), (x, 0, -.80)], .150, X['pink'], pa=hip)
        c = B.superq_mesh(f'foot_{n}', .178, .200, .085, e1=.55, e2=.95, nu=28, nv=80); c.location = (x, -.030, -.865); c.data.materials.append(X['hoof']); c.parent = hip; P[f'foot_{n}'] = c; P[f'sole_{n}'] = c
    root.location = (0, 0, .95); B.lights(); B.world(); B.pose(); return P
REACH = .99
def _arm(n, sx, off):
    sh = P[f'shoulder_{n}']; hd = P[f'hand_{n}']; ox = off[0] * (1.3 if off[0] < 0 else .6)
    hd.location = (sx * (REACH + ox), -.22 + min(0, off[1]) * 1.25 - (.42 if ox < -.12 else 0), -.40 + off[2] * 1.02)
    S = Vector(sh.location); H = Vector(hd.location); mid = (S + H) / 2 + Vector((sx * .09, -.03, -.02)); end = H + (S - H).normalized() * .07
    for p, q in zip(P[f'arm_{n}'].data.splines[0].points, (S + Vector((-sx * .08, 0, 0)), mid, end)): p.co = (*q, 1)
    tw = off[3] if len(off) > 3 else 0.; H0 = Vector((sx * REACH, -.22, -.40)); d0 = (S - H0).normalized(); d = (S - H).normalized(); R0 = Euler((0., math.radians(sx * -18), math.radians(sx * -25 + tw))).to_quaternion()
    hd.rotation_mode = 'QUATERNION'; hd.rotation_quaternion = d0.rotation_difference(d) @ R0
_pose = B.pose
def pose(**k):
    lk = k.get('look', (0, 0)); k['brow_tilt'] = -1.6 * k.get('brow_tilt', 0); _pose(**k)
    for sx, n in ((-1, 'L'), (1, 'R')): P[f'eye_{n}'].location.x = sx * B.EYE_X + .040 * lk[0]; P[f'eye_{n}'].location.z += .025 * lk[1]; P[f'brow_{n}'].location.y = B.FRONT - .006; P[f'brow_{n}'].location.z = min(.345, P[f'brow_{n}'].location.z - .055)
    P['teeth'].hide_render = True; o = k.get('open', 0) < .05; P['mouth_cav'].hide_render = o; P['tongue'].hide_render = o
_v4 = B.stage_light_v4
def stage_light_v4(scene='neutral'):
    _v4(scene); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs['Color'].default_value = (.68, .62, .70, 1); w.inputs['Strength'].default_value = .6
_setup = B.setup_render
def setup_render(*a, **k):
    _setup(*a, **k); v = bpy.context.scene.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.look = 'None'; v.exposure = float(os.environ.get('PIG_EXPO', '-0.55')); s = bpy.context.scene
    s.render.use_persistent_data = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05
    if s.cycles.samples <= 16: s.cycles.denoising_quality = 'FAST'; s.cycles.max_bounces = 4
for f in ('build', '_arm', 'stage_light_v4', 'pose', 'setup_render'): setattr(B, f, globals()[f])
os.environ.setdefault('HOST_LENS', '71'); os.environ.setdefault('HOST_TZ', '1.70')
sys.modules[__name__] = B
