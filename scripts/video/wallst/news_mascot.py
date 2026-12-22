"""월가 늬우스 마스코트 (2026-12-23 발행인 '마스코트도 싹 새롭게'). KIND: bull(황소 기자) | paper(신문) | bell(개장 종)
usb_base 의 뼈대·동작·립싱크를 쓰고 몸·얼굴·옷은 모두 새로 만든다. 회사 로고·실존 상징물은 넣지 않는다."""
import sys, os, math, bpy, bmesh
import usb_base as B
from mathutils import Vector, Euler
P = B.P; KIND = os.environ.get('WALLST_KIND', 'bull')
FONT = os.environ.get('WALLST_FONT', '/home/claude/usstock-news/assets/fonts/Pretendard-ExtraBold.otf')
C = lambda h: tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def sq_front(x, z, a, b, c, e1, e2, cy=0., cz=0.):
    """슈퍼쿼드릭 앞면 y"""
    w = abs((z - cz) / c) ** (2 / e1); 
    if w >= 1: return cy
    r = (1 - w) ** (e1 / e2); u = r - abs(x / a) ** (2 / e2)
    return cy - b * max(0, u) ** (e2 / 2)
CFG = dict(
 bull=dict(eye=(.262, .515), eyes=(.092, .124), brow=.178, mouth=(.125, .150), sh=(.36, 0, -.20), reach=.70, hz=-.50, arm=.092, hand=.92, legx=.185, tilt=-7),
 paper=dict(eye=(.215, .16), eyes=(.075, .108), brow=.18, mouth=(-.055, .135), sh=(.60, 0, -.12), reach=.90, hz=-.46, arm=.060, hand=.98, legx=.24, tilt=-9),
 bell=dict(eye=(.215, .20), eyes=(.080, .115), brow=.185, mouth=(-.02, .140), sh=(.52, 0, -.10), reach=.90, hz=-.44, arm=.062, hand=.98, legx=.22, tilt=-9))[KIND]
HD = (.67, .47, .50, .82, .80, 0, .42); MZ = (.43, .25, .225, .80, .72, -.345, .175); BD = (.42, .33, .38, .72, .80, 0, -.36)
BELL = [(0, .74), (.10, .735), (.22, .70), (.33, .62), (.405, .50), (.44, .34), (.46, .14), (.49, -.08), (.54, -.26), (.62, -.40), (.70, -.48), (.735, -.52), (.74, -.555), (.715, -.585), (.64, -.585), (.60, -.56)]
def bell_r(z):
    for (r1, z1), (r2, z2) in zip(BELL, BELL[1:]):
        if z2 <= z <= z1: return r1 + (r2 - r1) * (z1 - z) / max(1e-6, z1 - z2)
    return .3
def front(x, z, part='face'):
    if KIND == 'bull':
        if part == 'body': return sq_front(x, z, *BD)
        y = sq_front(x, z, *HD); m = sq_front(x, z, *MZ); return min(y, m) if m < MZ[5] else y
    if KIND == 'paper': return -.135
    r = bell_r(z); return -math.sqrt(max(.01, r * r - x * x))
B.FRONT = 0.0; B.EYE_X, B.EYE_Z = CFG['eye']; B.MOUTH_Z, B.MOUTH_HW = CFG['mouth']; B.SHOULDER = CFG['sh']; B.HIP_X = CFG['legx']

def link(name, me, m, pa, smooth=True):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if smooth and hasattr(me, 'polygons'):
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m); ob.parent = pa; P[name] = ob; return ob
def sq(name, s, m, pa, loc=None, rot=(0, 0, 0), nu=56, nv=88):
    o = B.superq_mesh(name, s[0], s[1], s[2], e1=s[3], e2=s[4], nu=nu, nv=nv); o.location = loc or (0, s[5], s[6]); o.rotation_euler = [math.radians(v) for v in rot]
    o.data.materials.append(m); o.parent = pa; P[name] = o; return o
def lathe(name, prof, m, pa, n=112, loc=(0, 0, 0)):
    bm = bmesh.new(); R = []
    for r, z in prof: R.append([bm.verts.new((max(r, 1e-4) * math.cos(2 * math.pi * i / n), max(r, 1e-4) * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(name, me, m, pa); o.location = loc
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; return o
def slab(name, w, h, y0, y1, m, pa, cz=0., cx=0., p=9., bevel=.03, n=112):
    bm = bmesh.new(); pts = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); pts.append((cx + w * math.copysign(abs(c) ** (2 / p), c), cz + h * math.copysign(abs(s) ** (2 / p), s)))
    f = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(n): bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(name, me, m, pa)
    v = o.modifiers.new('b', 'BEVEL'); v.width = bevel; v.segments = 6; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(50); v.harden_normals = True; return o
def patch(name, pts, m, pa, lift=.012, thick=.02, part='body'):
    """옷깃·셔츠·넥타이: 다각형을 몸 앞면에 붙인다"""
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts]); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(4): bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces)
    for v in bm.verts: v.co.y = front(v.co.x, v.co.z, part) - lift
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(name, me, m, pa)
    s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = 0; return o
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
def cap(pa, loc, s, X, card=False, rot=(-8, 0, 0)):
    """신문팔이 모자(뉴스보이 캡)"""
    e = B.empty('cap', loc, pa); e.rotation_euler = [math.radians(v) for v in rot]; e.scale = (s,) * 3
    n = 128; bm = bmesh.new(); R = []; prof = [(.40, 0), (.415, .03), (.47, .075), (.52, .13), (.525, .175), (.47, .235), (.35, .285), (.18, .315), (.0, .322)]
    for r, z in prof:
        row = []
        for i in range(n):
            t = 2 * math.pi * i / n; k = 1 - .030 * abs(math.cos(4 * t)) ** 14 * (1 if .05 < z else 0); fy = 1.0 + .06 * (math.sin(t) < 0)
            row.append(bm.verts.new((max(r, 1e-4) * k * math.cos(t), max(r, 1e-4) * k * fy * math.sin(t), z - .05 * (z / .32) * (math.sin(t) < 0) * -math.sin(t))))
        R.append(row)
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('cap_top'); bm.to_mesh(me); bm.free(); o = link('cap_top', me, X['cap'], e); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1
    bm = bmesh.new(); G = []                                                     # 챙
    for i in range(41):
        t = math.radians(200 + 140 * i / 40); row = []
        for j in range(9):
            u = j / 8; w = math.sin(math.pi * i / 40) ** .6; r = .395 + .21 * u * w; row.append(bm.verts.new((r * math.cos(t), r * math.sin(t), .025 - .085 * (u * w) ** 1.5 + .03 * (1 - abs(math.cos(t))) - .02)))
        G.append(row)
    for a, b in zip(G, G[1:]):
        for j in range(8): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('cap_brim'); bm.to_mesh(me); bm.free(); o = link('cap_brim', me, X['cap2'], e)
    k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .034; k.offset = 0; q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1
    B.sphere('cap_btn', (0, 0, .318), (.045, .045, .026), X['cap2'], pa=e)
    if card:
        c = B.empty('card', (.24, -.475, .165), e); c.rotation_euler = (math.radians(-10), math.radians(9), math.radians(26))
        slab('card_m', .185, .118, -.012, .012, X['paper'], c, p=14, bevel=.006); text('card_t', '월가', .175, (0, -.014, 0), X['navy'], c, ext=.003)
    return e

def build():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    P.clear(); M = B.materials(); m = B.mat
    X = dict(cap=cloth(m('N_cap', C('#1F3A8A'), rough=.8)), cap2=cloth(m('N_cap2', C('#162C6B'), rough=.75)), navy=m('N_navy', C('#14213F'), rough=.55), paper=m('N_paper', C('#F6F0E2'), rough=.75),
             ink=m('N_ink', C('#0D1020'), rough=.42, coat=.12), hi=m('N_hi', (1, 1, 1), rough=.5, emit=(1, 1, 1)), red=m('N_red', C('#E8402F'), rough=.42, coat=.15), white=m('N_white', C('#F7F6F2'), rough=.6),
             fur=cloth(m('N_fur', C('#C46A34'), rough=.62), 140, .22), muz=cloth(m('N_muz', C('#FBE0BF'), rough=.6), 140, .12), horn=m('N_horn', C('#F4E7CB'), rough=.35, coat=.25), hoof=m('N_hoof', C('#3A2216'), rough=.38, coat=.3),
             pink=m('N_pink', C('#E99A86'), rough=.6), suit=cloth(m('N_suit', C('#1F3A8A'), rough=.72)), suit2=cloth(m('N_suit2', C('#162C6B'), rough=.7)), gold=m('N_gold', C('#FFC22E'), rough=.24, metal=.75, coat=.3), gold2=m('N_gold2', C('#E79A12'), rough=.3, metal=.7, coat=.2),
             rule=m('N_rule', C('#8D8A84'), rough=.7), edge=m('N_edge', C('#D9CFB9'), rough=.8), blue=m('N_blue', C('#2F62E8'), rough=.4, coat=.2), brow=m('N_brow', C('#4A2412' if KIND == 'bull' else '#14213F'), rough=.6), tongue=m('N_tongue', C('#F0796B'), rough=.5), cav=m('N_cav', C('#5B1420'), rough=.6))
    root = B.empty('root'); hip = B.empty('hip', (0, 0, 0), root); body = B.empty('body', (0, 0, 0), hip)
    limb = dict(bull=X['suit'], paper=X['navy'], bell=X['navy'])[KIND]; hand_m = dict(bull=X['fur'], paper=X['white'], bell=X['white'])[KIND]; shoe = dict(bull=X['hoof'], paper=X['red'], bell=X['red'])[KIND]; sole = X['white'] if KIND != 'bull' else X['gold']
    if KIND == 'bull':
        sq('head', HD, X['fur'], body); sq('muzzle', MZ, X['muz'], body); sq('torso', BD, X['suit'], body)
        for sx, n in ((-1, 'L'), (1, 'R')):
            horn(f'horn_{n}', [(sx * .44, .02, .74), (sx * .70, .0, .80), (sx * .87, -.03, .93), (sx * .82, -.05, 1.20)], (.105, .098, .070, .012), X['horn'], body)
            e = B.empty(f'ear_{n}', (sx * .74, .03, .52), body); e.rotation_euler = (math.radians(12), math.radians(sx * 20), math.radians(sx * -14))
            B.sphere(f'ear_o{n}', (sx * .06, 0, 0), (.20, .065, .108), X['fur'], pa=e); B.sphere(f'ear_i{n}', (sx * .07, -.042, -.004), (.145, .036, .068), X['pink'], pa=e)
            B.sphere(f'nos_{n}', (sx * .135, front(sx * .135, .265) - .001, .268), (.040, .016, .030), X['hoof'], pa=body)
        patch('shirt', [(-.17, -.02), (.17, -.02), (.0, -.50)], X['white'], body, .010); patch('knot', [(-.052, -.055), (.052, -.055), (.036, -.13), (-.036, -.13)], X['red'], body, .046, .05)
        patch('tie', [(-.032, -.13), (.032, -.13), (.066, -.40), (0, -.47), (-.066, -.40)], X['red'], body, .032, .03)
        for sx in (-1, 1): patch(f'lapel{sx}', [(sx * .15, -.02), (sx * .265, -.09), (sx * .235, -.20), (sx * .275, -.235), (sx * .01, -.53), (sx * .005, -.49)], X['suit2'], body, .026, .026)
        for z in (-.565, -.645): B.sphere(f'btn{z}', (0.012, front(.012, z, 'body') - .008, z), (.024, .014, .024), X['gold'], pa=body)
        cap(body, (0, .03, .875), .92, X, card=True, rot=(3, CFG['tilt'], 0))
    elif KIND == 'paper':
        W, H = .60, .70
        for i, (dx, dz, y) in enumerate(((.035, .03, .10), (.018, .015, .045))): slab(f'sheet{i}', W, H, y - .03, y + .03, X['edge'] if i else X['paper'], body, cx=dx, cz=dz, p=26, bevel=.016)
        slab('front', W, H, -.13, .03, X['paper'], body, p=26, bevel=.035); y = -.136
        text('mast', '월가 늬우스', .215, (0, y, .465), X['navy'], body)
        for k, (z, h) in enumerate(((.345, .010), (.323, .004))): B.box(f'rule{k}', (0, y, z), (.50, .004, h), X['navy'], pa=body)
        for i in range(4): B.box(f'ln{i}', (.25 if i < 3 else .19, y, -.315 - i * .072), (.24 if i < 3 else .18, .004, .013), X['rule'], pa=body)
        B.box('pic', (-.27, y, -.42), (.205, .005, .135), X['blue'], pa=body)
        for i, h in enumerate((.035, .055, .048, .085)): B.box(f'bar{i}', (-.40 + i * .087, y - .005, -.525 + h), (.027, .004, h), X['white'], pa=body)
        cap(body, (-.02, .03, .735), 1.08, X, rot=(0, CFG['tilt'], 0))
    else:
        lathe('bell', BELL, X['gold'], body); 
        for k, (z, r) in enumerate(((-.335, .018), (-.395, .012))):
            bpy.ops.mesh.primitive_torus_add(major_radius=bell_r(z) + .004, minor_radius=r, major_segments=96, minor_segments=14); o = bpy.context.object; o.location = (0, 0, z); o.parent = body; o.data.materials.append(X['gold2']); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
        B.sphere('clap', (0, 0, -.60), (.13, .13, .11), X['gold2'], pa=body)
        for sx in (-1, 1): sq(f'bow{sx}', (.125, .05, .085, .8, .8), X['red'], body, loc=(sx * .12, front(sx * .12, -.215) - .035, -.215), rot=(0, sx * -8, sx * 14), nu=24, nv=40)
        B.sphere('bowk', (0, front(0, -.215) - .06, -.215), (.048, .036, .050), X['red'], pa=body)
        cap(body, (0, -.01, .585), .98, X, card=True, rot=(6, CFG['tilt'], 0))
    ew, eh = CFG['eyes']
    for sx, n in ((-1, 'L'), (1, 'R')):
        ex, ez = sx * B.EYE_X, B.EYE_Z; y = front(ex, ez); d = .02; nx = (front(ex + d, ez) - front(ex - d, ez)) / (2 * d); nz = (front(ex, ez + d) - front(ex, ez - d)) / (2 * d)
        R = (math.atan(-nz) * -1 if 0 else -math.atan(nz) * -1, 0, math.atan(nx)); e = B.empty(f'eye_{n}', (ex, y, ez), body); e.rotation_euler = (-math.atan(nz), 0, math.atan(nx)); e['y'] = y
        B.sphere(f'eye_ink_{n}', (0, -.002, 0), (ew, .018, eh), X['ink'], pa=e); B.sphere(f'eye_white_{n}', (0, -.003, 0), (ew * 1.01, .019, eh * 1.01), X['ink'], pa=e)
        lk = B.empty(f'look_{n}', (0, 0, 0), e); B.sphere(f'hi1_{n}', (.026, -.030, .042), (.024, .006, .027), X['hi'], pa=lk); B.sphere(f'hi2_{n}', (-.026, -.030, -.040), (.011, .005, .012), X['hi'], pa=lk)
        br = B.empty(f'brow_{n}', (ex, front(ex, ez + CFG['brow']) - .008, ez + CFG['brow']), body); br.rotation_euler = e.rotation_euler; br['rz'] = e.rotation_euler.z
        B.tube_curve(f'brow_tube_{n}', [(-.070, .004, -.010), (0, -.006, .014), (.070, .004, -.010)], .019, X['brow'], pa=br)
        for k in ('lid', 'lidlow', 'lash'): B.sphere(f'{k}_{n}', (0, 0, 0), (.001,) * 3, X['ink'], pa=e)
        bx = sx * (B.EYE_X + (.13 if KIND == 'bull' else .115)); bz = ez - .165; B.sphere(f'blush_{n}', (bx, front(bx, bz) + .004, bz), (.062, .014, .036), X['pink'], pa=body); P[f'blush_{n}'].rotation_euler.z = math.atan((front(bx + .02, bz) - front(bx - .02, bz)) / .04)
    mp = B.empty('mouth', (0, 0, B.MOUTH_Z), body)
    B.make_strip('mouth_ink', X['ink'], 0, mp); B.make_strip('mouth_cav', X['cav'], 0, mp); B.make_strip('teeth', X['white'], 0, mp); B.sphere('tongue', (0, 0, 0), (.05, .004, .03), X['tongue'], pa=mp); B.update_mouth(0.)
    for sx, n in ((-1, 'L'), (1, 'R')):
        B.empty(f'shoulder_{n}', (sx * B.SHOULDER[0], B.SHOULDER[1], B.SHOULDER[2]), body); hd = B.empty(f'hand_{n}', (sx * .9, -.16, -.36), body); B.tube_curve(f'arm_{n}', [(0, 0, 0)] * 3, CFG['arm'], limb, pa=body)
        g = B.empty(f'glove_{n}', (0, 0, 0), hd); g.scale = (CFG['hand'],) * 3
        B.sphere(f'palm_{n}', (0, 0, 0), (.112, .090, .100), hand_m, pa=g)
        for k in range(3): B.sphere(f'finger_{n}{k}', (sx * .02 + (k - 1) * .066, -.050, -.074), (.043, .052, .060), hand_m, pa=g)
        B.sphere(f'thumb_{n}', (-sx * .090, -.048, .008), (.041, .045, .057), hand_m, pa=g)
        q = ((.092, X['white'], .108, .020), (.128, X['suit2'], .118, .022)) if KIND == 'bull' else ((.092, X['white'], .094, .030),)
        for i, (z, m_, r, t) in enumerate(q):
            c = B.superq_mesh(f'cuff_{n}{i}', r, r, t, e1=.6, e2=1., nu=16, nv=40); c.location = (0, 0, z); c.data.materials.append(m_); c.parent = g; P[f'cuff_{n}{i}'] = c
        x = sx * B.HIP_X; lr = .135 if KIND == 'bull' else .082
        B.tube_curve(f'leg_{n}', [(x, 0, -.50), (x, 0, -.72), (x, 0, -.88)], lr, X['suit'] if KIND == 'bull' else limb, pa=hip)
        f = B.superq_mesh(f'foot_{n}', .152, .215, .112, e1=.9, e2=.95, nu=40, nv=80); f.location = (x + sx * .012, -.075, -.910); f.rotation_euler = (0, 0, math.radians(sx * 9)); f.data.materials.append(shoe); f.parent = hip; P[f'foot_{n}'] = f
        s = B.superq_mesh(f'sole_{n}', .166, .230, .034, e1=.5, e2=.95, nu=20, nv=80); s.location = (x + sx * .012, -.075, -.982); s.rotation_euler = f.rotation_euler; s.data.materials.append(sole if KIND != 'bull' else X['navy']); s.parent = hip; P[f'sole_{n}'] = s
    root.location = (0, 0, 1.05); B.lights(); B.world(); B.pose(); return P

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
    RE, HZ = CFG['reach'], CFG['hz']; sh = P[f'shoulder_{n}']; hd = P[f'hand_{n}']; ox = off[0] * (1.0 if off[0] < 0 else .7); up = max(0, off[2])
    hd.location = (sx * (RE + ox + (.26 * min(1, up / .5) if KIND == 'bull' and off[0] > -.05 else 0)), -.20 + min(0, off[1]) * 1.2 - (.26 if ox < -.1 else 0) - (.10 * up if KIND == 'bull' else 0), HZ + off[2] * 1.05)
    S = Vector(sh.location); H = Vector(hd.location); mid = (S + H) / 2 + Vector((sx * .08, -.02, -.02)); end = H + (S - H).normalized() * .07
    for p, q in zip(P[f'arm_{n}'].data.splines[0].points, (S + Vector((-sx * .06, 0, 0)), mid, end)): p.co = (*q, 1)
    tw = off[3] if len(off) > 3 else 0.; H0 = Vector((sx * RE, -.20, HZ)); d0 = (S - H0).normalized(); d = (S - H).normalized(); R0 = Euler((0., math.radians(sx * -18), math.radians(sx * -25 + tw))).to_quaternion()
    hd.rotation_mode = 'QUATERNION'; hd.rotation_quaternion = d0.rotation_difference(d) @ R0
_pose = B.pose
def pose(**k):
    lk = k.get('look', (0, 0)); k['brow_tilt'] = -1.3 * k.get('brow_tilt', 0); _pose(**k)
    for sx, n in ((-1, 'L'), (1, 'R')):
        e = P[f'eye_{n}']; x = sx * B.EYE_X + .030 * lk[0]; e.location.x = x; e.location.y = front(x, B.EYE_Z); e.location.z += .020 * lk[1]
        b = P[f'brow_{n}']; b.rotation_euler.z = b['rz']; P[f'blush_{n}'].hide_render = KIND == 'paper' and 0
_v4 = B.stage_light_v4
def stage_light_v4(scene='neutral'):
    _v4(scene); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs['Color'].default_value = (.55, .60, .72, 1); w.inputs['Strength'].default_value = .55
_setup = B.setup_render
def setup_render(*a, **k):
    _setup(*a, **k); v = bpy.context.scene.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.look = 'None'; v.exposure = float(os.environ.get('WALLST_EXPO', '-0.75'))
    sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05     # 장면을 다시 안 올려 장당 9.5초 → 약 4초
    if sc.cycles.samples <= 16: sc.cycles.denoising_quality = 'FAST'; sc.cycles.max_bounces = 4
for f in ('build', '_arm', 'stage_light_v4', 'pose', 'setup_render', 'make_strip', 'set_strip', 'update_mouth', 'mouth_curves'): setattr(B, f, globals()[f])
os.environ.setdefault('HOST_LENS', '80'); os.environ.setdefault('HOST_TZ', '1.18')
sys.modules[__name__] = B
