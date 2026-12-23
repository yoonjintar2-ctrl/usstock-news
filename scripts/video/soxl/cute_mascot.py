"""AI 투자기록 채널 마스코트 (2026-12-23 발행인 A안 pig 확정: 모니터 없는 말랑한 아기 저금통). KIND: pig(아기 저금통 돼지) | sprout(새싹 찹쌀떡) | chick(동전지갑 병아리)
usb_base 의 뼈대·동작·립싱크를 쓰고 모양은 모두 새로 만든 창작 캐릭터."""
import sys, os, math, bpy, bmesh
import usb_base as B
from mathutils import Vector, Euler
P = B.P; KIND = os.environ.get('CUTE_KIND', 'pig')
FONT = os.environ.get('WALLST_FONT', '/home/claude/usstock-news/assets/fonts/Pretendard-ExtraBold.otf')
C = lambda h: tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
CFG = dict(
 pig=dict(body=(.70, .60, .60), pear=.10, eye=(.262, .035), eyes=(.050, .064), brow=.150, mouth=(-.205, .060), col='#FFC2CF', belly=None),
 sprout=dict(body=(.68, .59, .62), pear=.16, eye=(.225, .000), eyes=(.050, .066), brow=.150, mouth=(-.095, .062), col='#FFF6E6', belly=None),
 chick=dict(body=(.67, .59, .63), pear=.14, eye=(.245, .045), eyes=(.050, .064), brow=.150, mouth=(-.090, .055), col='#FFDD70', belly='#FFF1C4'))[KIND]
A_, B_, C_ = CFG['body']; E1, E2 = .94, .97
def wid(z): return 1 - CFG['pear'] * (z / C_)
def front(x, z, part='face'):
    w = abs(z / C_) ** (2 / E1)
    if w >= 1: return 0.
    k = wid(z); u = (1 - w) ** (E1 / E2) - abs(x / (A_ * k)) ** (2 / E2)
    return -B_ * k * max(0, u) ** (E2 / 2)
B.FRONT = 0.0; B.EYE_X, B.EYE_Z = CFG['eye']; B.MOUTH_Z, B.MOUTH_HW = CFG['mouth']; B.SHOULDER = (.50, -.10, -.17); B.HIP_X = .24
def link(name, me, m, pa, smooth=True):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if smooth and hasattr(me, 'polygons'):
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m); ob.parent = pa; P[name] = ob; return ob
def sq(name, s, m, pa, loc=None, rot=(0, 0, 0), nu=56, nv=88):
    o = B.superq_mesh(name, s[0], s[1], s[2], e1=s[3], e2=s[4], nu=nu, nv=nv); o.location = loc or (0, s[5], s[6]); o.rotation_euler = [math.radians(v) for v in rot]
    o.data.materials.append(m); o.parent = pa; P[name] = o; return o
def slab(name, w, h, y0, y1, m, pa, cz=0., cx=0., p=9., bevel=.03, n=112):
    bm = bmesh.new(); pts = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); pts.append((cx + w * math.copysign(abs(c) ** (2 / p), c), cz + h * math.copysign(abs(s) ** (2 / p), s)))
    f = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(n): bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(name, me, m, pa)
    v = o.modifiers.new('b', 'BEVEL'); v.width = bevel; v.segments = 6; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(50); v.harden_normals = True; return o
def text(name, t, size, loc, m, pa, ext=.008, rot=(90, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.body = t; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = ext; cu.bevel_depth = .001
    cu.materials.append(m); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.parent = pa; o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]; P[name] = o; return o
def horn(name, pts, rad, m, pa):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 10; cu.use_fill_caps = True; cu.resolution_u = 24
    s = cu.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for p, q, r in zip(s.points, pts, rad): p.co = (*q, 1); p.radius = r
    s.use_endpoint_u = True; s.order_u = 3; o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); o.parent = pa; P[name] = o; return o
def cloth(m, scale=90, s=.25):
    t = m.node_tree; b = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3
    c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], n.inputs['Vector']); p = t.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = s; p.inputs['Distance'].default_value = .006
    t.links.new(n.outputs['Fac'], p.inputs['Height']); t.links.new(p.outputs['Normal'], b.inputs['Normal']); b.inputs['Sheen Weight'].default_value = .25; return m
def leaf(n, sx, m, pa, L=.34, W=.15, lift=28):
    e = B.empty(f'leaf_{n}', (0, 0, .16), pa); e.rotation_euler = (math.radians(8), math.radians(-sx * lift), math.radians(sx * 6)); vs, fs = [], []; NU, NV = 20, 8
    for i in range(NU + 1):
        u = i / NU; w = W * math.sin(math.pi * u ** .8) ** .85
        for j in range(NV + 1):
            v = j / NV * 2 - 1; vs.append((sx * L * u, w * v, .10 * math.sin(math.pi * u * .9) + .035 * abs(v) * (1 - u)))
    for i in range(NU):
        for j in range(NV): a = i * (NV + 1) + j; fs.append((a, a + 1, a + NV + 2, a + NV + 1))
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); me.update(); o = link(f'leafm_{n}', me, m, e); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .035; t.offset = 0; q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2
def coin(n, pa, loc, r, X, rot=(0, 0, 0)):
    e = B.empty(n, loc, pa); e.rotation_euler = [math.radians(v) for v in rot]; slab(n + '_a', r, r, -.045, .045, X['gold'], e, p=2, bevel=.02); slab(n + '_b', r * .78, r * .78, -.050, .050, X['gold2'], e, p=2, bevel=.006); text(n + '_t', '₩', r * 1.15, (0, -.050, 0), X['gold'], e, ext=.012); return e
def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    P.clear(); M = B.materials(); m = B.mat
    X = dict(skin=cloth(m('Q_skin', C(CFG['col']), rough=.72), 150, .10), belly=cloth(m('Q_belly', C(CFG['belly'] or '#FFFFFF'), rough=.75), 150, .1), ink=m('Q_ink', C('#2A1A1E'), rough=.35, coat=.2), hi=m('Q_hi', (1, 1, 1), rough=.5, emit=(1, 1, 1)), pink=m('Q_pink', C('#FF9DB0'), rough=.7),
             deep=m('Q_deep', C('#F0839B'), rough=.6), cav=m('Q_cav', C('#7E2536'), rough=.7), tongue=m('Q_tongue', C('#FF8E9E'), rough=.6), brow=m('Q_brow', C('#5B3A3F'), rough=.6), gold=m('Q_gold', C('#FFC933'), rough=.32, metal=.4, coat=.3), gold2=m('Q_gold2', C('#F2A81C'), rough=.4, metal=.4),
             green=m('Q_green', C('#7CC96B'), rough=.5, coat=.15), slot=m('Q_slot', C('#9C4A5E'), rough=.8), beak=m('Q_beak', C('#FF9A3C'), rough=.5, coat=.15), bag=cloth(m('Q_bag', C('#E8574A'), rough=.75), 110, .2), strap=m('Q_strap', C('#C43F38'), rough=.7))
    X['skin'].node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .45
    root = B.empty('root'); hip = B.empty('hip', (0, 0, 0), root); body = B.empty('body', (0, 0, 0), hip)
    o = B.superq_mesh('body_mesh', A_, B_, C_, e1=E1, e2=E2, nu=80, nv=128)
    for v in o.data.vertices: k = wid(v.co.z); v.co.x *= k; v.co.y *= k
    o.data.materials.append(X['skin']); o.parent = body; P['body_mesh'] = o
    if KIND == 'pig':
        for sx, n in ((-1, 'L'), (1, 'R')):
            e = B.empty(f'ear_{n}', (sx * .36, -.05, .52), body); e.rotation_euler = (math.radians(26), math.radians(sx * 26), math.radians(sx * 12))
            sq(f'ear_o{n}', (.125, .050, .145, 1.25, 1.0), X['skin'], e, loc=(0, 0, .02), nu=32, nv=48); sq(f'ear_i{n}', (.072, .030, .090, 1.25, 1.0), X['pink'], e, loc=(0, -.036, .012), nu=24, nv=40)
        z = -.085; y = front(0, z); sq('snout', (.112, .060, .078, .80, 1.0), X['pink'], body, loc=(0, y - .022, z), nu=36, nv=64)
        for sx in (-1, 1): B.sphere(f'nos{sx}', (sx * .038, y - .080, z), (.014, .010, .022), X['cav'], pa=body)
        sq('slot', (.165, .055, .022, .5, .6), X['slot'], body, loc=(0, -.03, .592), nu=20, nv=48); coin('coin', body, (0, -.03, .700), .150, X, rot=(0, 8, 0))
        pts = [(.0, .56, -.12), (.03, .66, -.08), (.09, .70, -.02), (.10, .68, .06), (.03, .70, .08), (.0, .76, .02)]; horn('tail', pts, [.030] * 6, X['skin'], body)
    elif KIND == 'sprout':
        st = B.empty('sprout', (0, -.02, .60), body); horn('stem', [(0, 0, -.06), (.01, 0, .06), (0, 0, .17)], (.030, .026, .024), X['green'], st); leaf('L', -1, X['green'], st); leaf('R', 1, X['green'], st)
        z = -.40; coin('coin', body, (0, front(0, z) - .055, z), .135, X, rot=(12, 0, 0))
    else:
        e = B.empty('tuft', (0, -.02, .60), body)
        for i, (a, l) in enumerate(((-26, .15), (4, .19), (32, .14))): horn(f'tuft{i}', [(0, 0, -.04), (math.sin(math.radians(a)) * l * .5, 0, l * .55), (math.sin(math.radians(a * 1.7)) * l, 0, l)], (.036, .032, .010), X['skin'], e)
        z = -.065; sq('beak', (.066, .060, .036, 1.0, 1.0), X['beak'], body, loc=(0, front(0, z) - .022, z), nu=28, nv=48)
        Q = [(-.60 + .92 * t, -.175 - .20 * math.sin(math.pi / 2 * t)) for t in [q / 14 for q in range(15)]]; horn('strap', [(x, front(x, z) - .006, z) for x, z in Q], (.019,) * 15, X['strap'], body)
        b = B.empty('bag', (.33, front(.33, -.36) - .075, -.375), body); b.rotation_euler = (0, 0, math.radians(26)); sq('bag_m', (.150, .070, .120, .75, .85), X['bag'], b, loc=(0, 0, 0), nu=32, nv=56); B.sphere('clasp1', (-.022, -.012, .128), (.024,) * 3, X['gold'], pa=b); B.sphere('clasp2', (.022, -.012, .128), (.024,) * 3, X['gold'], pa=b); text('bag_t', '₩', .125, (0, -.072, -.010), X['gold'], b, ext=.008)
    ew, eh = CFG['eyes']
    for sx, n in ((-1, 'L'), (1, 'R')):
        ex, ez = sx * B.EYE_X, B.EYE_Z; y = front(ex, ez); d = .02; nx = (front(ex + d, ez) - front(ex - d, ez)) / (2 * d); nz = (front(ex, ez + d) - front(ex, ez - d)) / (2 * d)
        e = B.empty(f'eye_{n}', (ex, y, ez), body); e.rotation_euler = (-math.atan(nz), 0, math.atan(nx)); B.sphere(f'eye_ink_{n}', (0, -.004, 0), (ew, .022, eh), X['ink'], pa=e); B.sphere(f'eye_white_{n}', (0, -.003, 0), (ew * .9, .018, eh * .9), X['ink'], pa=e)
        lk = B.empty(f'look_{n}', (0, 0, 0), e); B.sphere(f'hi1_{n}', (.012, -.024, .026), (.0195, .007, .0215), X['hi'], pa=lk); B.sphere(f'hi2_{n}', (-.013, -.024, -.024), (.0095, .006, .0105), X['hi'], pa=lk)
        br = B.empty(f'brow_{n}', (ex * .95, front(ex * .95, ez + CFG['brow']) - .006, ez + CFG['brow']), body); br.rotation_euler = e.rotation_euler; br['rz'] = e.rotation_euler.z; B.tube_curve(f'brow_tube_{n}', [(-.036, .002, -.004), (0, -.002, .006), (.036, .002, -.004)], .0115, X['brow'], pa=br)
        for k in ('lid', 'lidlow', 'lash'): B.sphere(f'{k}_{n}', (0, 0, 0), (.001,) * 3, X['ink'], pa=e)
        bx, bz = sx * (B.EYE_X + .125), ez - .105; B.sphere(f'blush_{n}', (bx, front(bx, bz) + .006, bz), (.070, .014, .040), X['pink'], pa=body); P[f'blush_{n}'].rotation_euler.z = math.atan((front(bx + .02, bz) - front(bx - .02, bz)) / .04)
    mp = B.empty('mouth', (0, 0, B.MOUTH_Z), body); B.make_strip('mouth_ink', X['ink'], 0, mp); B.make_strip('mouth_cav', X['cav'], 0, mp); B.make_strip('teeth', X['hi'], 0, mp); B.sphere('tongue', (0, 0, 0), (.05, .004, .03), X['tongue'], pa=mp); B.update_mouth(0.)
    for sx, n in ((-1, 'L'), (1, 'R')):
        B.empty(f'shoulder_{n}', (sx * B.SHOULDER[0], B.SHOULDER[1], B.SHOULDER[2]), body); hd = B.empty(f'hand_{n}', (sx * .7, -.2, -.3), body); B.tube_curve(f'arm_{n}', [(0, 0, 0)] * 3, .088, X['skin'], pa=body); g = B.empty(f'glove_{n}', (0, 0, 0), hd); B.sphere(f'palm_{n}', (0, 0, 0), (.094, .092, .094), X['skin'], pa=g)
        x = sx * B.HIP_X; f = B.superq_mesh(f'foot_{n}', .135, .165, .125, e1=.95, e2=1., nu=40, nv=72); f.location = (x, -.055, -.565); f.data.materials.append(X['beak'] if KIND == 'chick' else X['skin']); f.parent = hip; P[f'foot_{n}'] = f; P[f'sole_{n}'] = f
        if KIND == 'chick': f.scale = (.95, 1.05, .62); f.location.z = -.605
        for k in ('leg',): B.tube_curve(f'leg_{n}', [(x, 0, -.40), (x, 0, -.46), (x, 0, -.52)], .09, X['skin'], pa=hip)
    root.location = (0, 0, .69); B.lights(); B.world(); B.pose(); return P
ROW = 10                                                                     # 입은 휜 얼굴에 붙으므로 세로로도 잘게 나눈다(안 나누면 주둥이가 뚫고 나옴)
def make_strip(name, m, y, pa):
    n = B.MOUTH_N; W = ROW + 1; f = [(i * W + j, (i + 1) * W + j, (i + 1) * W + j + 1, i * W + j + 1) for i in range(n - 1) for j in range(ROW)]
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * (n * W), [], f); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); B.give(ob, m); ob.parent = pa; P[name] = ob; return ob
def set_strip(ob, co, y):
    k = 0
    for i in range(0, len(co), 2):
        (x0, z0), (x1, z1) = co[i], co[i + 1]
        for j in range(ROW + 1):
            u = j / ROW; x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * u; ob.data.vertices[k].co = (x, front(x, z + B.MOUTH_Z) + y - .004, z); k += 1
    ob.data.update()
_mc = B.mouth_curves
def mouth_curves(o, smile=1.):
    t, b = _mc(o, smile); n = B.MOUTH_HW; k = .030 * smile                              # 입꼬리를 더 올리고, 다물면 가는 선
    return [(x, z + k * (x / n) ** 2) for x, z in t], [(x, z + k * (x / n) ** 2 + .010 * (1 - min(1, o * 4)) * (1 - (x / n) ** 2)) for x, z in b]
_um = B.update_mouth
def update_mouth(o, smile=1.):
    _um(o, smile); t = P['tongue']; tz = t.location.z + B.MOUTH_Z; t.location.y += front(0, tz) - .005; t.rotation_euler.x = -math.atan((front(0, tz + .01) - front(0, tz - .01)) / .02); P['teeth'].hide_render = True
def _arm(n, sx, off):
    sh = P[f'shoulder_{n}']; hd = P[f'hand_{n}']; S = Vector(sh.location); up = max(0, off[2]); ox = off[0]
    hd.location = (sx * (.70 + ox * (.75 if ox < 0 else .25) + .03 * min(1, up)), -.24 + min(0, off[1]) * .8 - (.20 if ox < -.1 else 0) - .06 * up, -.315 + off[2] * .52)
    H = Vector(hd.location); mid = (S + H) / 2 + Vector((sx * .02, -.02, 0)); a = S + Vector((-sx * .08, .04, 0))
    for p, q in zip(P[f'arm_{n}'].data.splines[0].points, (a, mid, H)): p.co = (*q, 1)

_pose = B.pose
def pose(**k):
    lk = k.get('look', (0, 0)); k['brow_tilt'] = -1.3 * k.get('brow_tilt', 0); _pose(**k)
    for sx, n in ((-1, 'L'), (1, 'R')):
        e = P[f'eye_{n}']; x = sx * B.EYE_X + .020 * lk[0]; e.location.x = x; e.location.z += .012 * lk[1]; e.location.y = front(x, B.EYE_Z)
        q = P[f'look_{n}']; q.location = (.008 * lk[0], 0, .006 * lk[1]); q.scale = (1, 1, 1)      # 반짝임이 작은 눈 안에 머물게
        b = P[f'brow_{n}']; bz = B.EYE_Z + CFG['brow'] + .05 * k.get('brow', 0); b.location = (sx * B.EYE_X * .95, front(sx * B.EYE_X * .95, bz) - .008, bz); b.rotation_euler.z = b['rz']; P[f'blush_{n}'].hide_render = False
    if KIND == 'chick': P['mouth_ink'].hide_render = k.get('open', 0) < .05
    if KIND == 'sprout':                                                        # 새싹: 오르면 쫑긋, 내리면 시든다(SOCK_DROP 0~1)
        d = float(os.environ.get('SOCK_DROP', 0)); 
        for sx, n in ((-1, 'L'), (1, 'R')): P[f'leaf_{n}'].rotation_euler.y = math.radians(-sx * (30 - 72 * d))
_v4 = B.stage_light_v4
def stage_light_v4(scene='neutral'):
    _v4(scene); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs['Color'].default_value = (.55, .60, .72, 1); w.inputs['Strength'].default_value = .55
_setup = B.setup_render
def setup_render(*a, **k):
    _setup(*a, **k); v = bpy.context.scene.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.look = 'None'; v.exposure = float(os.environ.get('CUTE_EXPO', '-0.62'))
    sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05     # 장면을 다시 안 올려 장당 9.5초 → 약 4초
    if sc.cycles.samples <= 16: sc.cycles.denoising_quality = 'FAST'; sc.cycles.max_bounces = 4
for f in ('build', '_arm', 'stage_light_v4', 'pose', 'setup_render', 'make_strip', 'set_strip', 'update_mouth', 'mouth_curves'): setattr(B, f, globals()[f])
os.environ.setdefault('HOST_LENS', '88'); os.environ.setdefault('HOST_TZ', '1.36')
sys.modules[__name__] = B
