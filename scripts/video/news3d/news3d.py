#!/usr/bin/env python3
"""뉴스 3D 삽화(12/30) — python3 news3d.py <scene> <style> <out.png> [w h samples]
scene: heist(해킹) hearing(청문회) cross(데드크로스, 실제 이동평균) · style: studio dark diorama"""
import bpy, math, sys, os, random
from mathutils import Vector
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
scene, style, out = sys.argv[1:4]; W, H, SPP = (list(map(int, sys.argv[4:7])) + [900, 760, 96][len(sys.argv) - 4:])[:3]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
hx = lambda s: tuple(((int(s[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(s[i:i + 2], 16) > 10 else int(s[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4)) + (1,)
PAL = dict(studio=dict(bg='E9E8E5', base='F4F3F0', dark='23262B', mid='8C9198', metal='C9CDD2', acc='D8372B', acc2='2B4C7E', wood='B99470'),
           dark=dict(bg='0A0F18', base='1A2230', dark='0E131B', mid='38445A', metal='7F8CA3', acc='FF5A3C', acc2='35B6FF', wood='4A3226'),
           diorama=dict(bg='FBF0DC', base='F4EFE6', dark='2B3140', mid='9AA6B5', metal='D8DDE3', acc='F0624D', acc2='2F6FB3', wood='D9A66B'))[style]
_m = {}
def mat(c, rough=.5, metal=0., emit=0., coat=0., bump=0., trans=0., name=None):
    c = PAL.get(c, c); k = (c, rough, metal, emit, coat, bump, trans)
    if k in _m: return _m[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hx(c); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12; b.inputs['Transmission Weight'].default_value = trans
    if emit: b.inputs['Emission Color'].default_value = hx(c); b.inputs['Emission Strength'].default_value = emit
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 6
        u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02
        nt.links.new(n.outputs['Fac'], u.inputs['Height']); nt.links.new(u.outputs['Normal'], b.inputs['Normal'])
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = max(0, rough - .12); r.inputs['To Max'].default_value = min(1, rough + .12)
        nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    _m[k] = m; return m
def fin(o, m, bev=0., sub=0, smooth=True, seg=4):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = False
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
        if not sub:
            w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return o
def box(x, y, z, sx, sy, sz, m, bev=.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return fin(o, m, min(bev, min(sx, sy, sz) * .45))
def cyl(x, y, z, r, h, m, bev=.02, rot=(0, 0, 0), v=64, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z), rotation=rot, vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=(x, y, z), rotation=rot, vertices=v)
    return fin(bpy.context.object, m, bev)
def ball(x, y, z, r, m, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=64, ring_count=32); o = bpy.context.object; o.scale = s; return fin(o, m)
def lathe(x, y, z, prof, m, v=72, sub=1):
    vs, fs = [], []; n = len(prof)
    for i in range(v):
        a = 2 * math.pi * i / v
        for r, h in prof: vs.append((r * math.cos(a), r * math.sin(a), h))
    for i in range(v):
        for j in range(n - 1): a, b = i * n + j, ((i + 1) % v) * n + j; fs.append((a, b, b + 1, a + 1))
    me = bpy.data.meshes.new('l'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('l', me); col.objects.link(o); o.location = (x, y, z); return fin(o, m, sub=sub)
def tube(pts, r, m, cyc=False):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.use_fill_caps = True; s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    s.use_cyclic_u = cyc; o = bpy.data.objects.new('t', cu); col.objects.link(o); cu.materials.append(m); return o
def light(kind, loc, tgt, e, size=2, c='FFFFFF', spot=50):
    d = bpy.data.lights.new('L', kind); d.energy = e; d.color = hx(c)[:3]
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = .6; d.shadow_soft_size = .4
    o = bpy.data.objects.new('L', d); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = not (style == 'dark' and kind == 'AREA'); return o

if style == 'diorama':                           # 마스코트가 장면을 가리킨다
    V5 = '/home/claude/mascot3d_v5'; keep = set()
    sys.path[:0] = [V5]; import usb_mascot as M
    M.build(); sc = bpy.context.scene; col = sc.collection; lights = [o for o in bpy.data.objects if o not in keep and o.type in ('LIGHT', 'CAMERA')]
    hv = dict(heist=dict(arm_r=(.30, .1, .42, 0), arm_l=(.1, .22, .1, 0), widen=.6, brow=1.2, open=.5, look=(.6, 0)), hearing=dict(arm_r=(.34, .1, .5, 0), arm_l=(.08, .1, 0, 0), brow=.6, open=.35, look=(.5, .1)), cross=dict(arm_r=(.34, .1, .55, 0), arm_l=(.05, .15, .05, 0), brow=.8, open=.45, look=(.7, .1)))[scene]
    try: M.pose(**hv)
    except Exception as e: print('pose', e); M.pose()
    for o in lights: bpy.data.objects.remove(o, do_unlink=True)
    root = [o for o in bpy.data.objects if o not in keep and o.parent is None]; e = bpy.data.objects.new('mroot', None); col.objects.link(e)
    bpy.context.view_layer.update(); mb = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o not in keep and o.type in ('MESH', 'CURVE') for c in o.bound_box]; z0 = min(v.z for v in mb); print('mascot z', z0, max(v.z for v in mb), len(root))
    for o in root:
        if o is not e: o.parent = e
    k = .82; e.scale = (k,) * 3; e.location = (-2.55 if scene != 'hearing' else -2.75, -2.05 if scene != 'hearing' else -2.0, -z0 * k); e.rotation_euler = (0, 0, .28)


# ---------------------------------------------------------------- 무대
def stage(z=0.):
    if style == 'diorama':
        cyl(0, 0, z - .22, 3.55, .44, mat('base', .55, bump=.08), .12, v=160); cyl(0, 0, z - .52, 3.75, .2, mat('acc2', .4, coat=.3), .06, v=160)
        z -= .62
    if True:                                       # 이음매 없는 배경(호리존트)
        prof = [(-30, 0)] + [(6 + 5 * math.sin(a), 5 - 5 * math.cos(a)) for a in [math.pi / 2 * i / 24 for i in range(25)]] + [(11, 40)]
        vs = [(x, y, h + z) for x in (-60, 60) for y, h in prof]; n = len(prof); fs = [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)]
        me = bpy.data.meshes.new('c'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('c', me); col.objects.link(o)
        fin(o, mat('bg', .9) if style != 'dark' else mat('0E1622', .22, coat=.4, bump=.03))

# ---------------------------------------------------------------- 물건
def rack(x, y, rz=0., openslot=None, h=3.0, w=1.35, d=1.2, alert=False):
    e = bpy.data.objects.new('e', None); col.objects.link(e); L = []
    L.append(box(0, 0, h / 2, w, d, h, mat('dark', .38, .5, bump=.04), .05)); L.append(box(0, -d / 2 - .005, h / 2, w - .16, .05, h - .18, mat('111418', .6), .02))
    n = 9; sh = (h - .36) / n
    for i in range(n):
        z = .2 + sh * (i + .5)
        if i == openslot:
            L.append(box(0, -d / 2 - .38, z, w - .3, .86, sh * .72, mat('metal', .3, .8), .025)); L.append(box(0, -d / 2 - .82, z, w - .22, .05, sh * .84, mat('acc', .35, coat=.4), .02)); continue
        L.append(box(0, -d / 2 - .035, z, w - .24, .06, sh * .8, mat('mid', .36, .7, bump=.03), .02))
        for k in range(7): L.append(box(-w / 2 + .3 + k * .085, -d / 2 - .07, z, .035, .02, sh * .5, mat('16191E', .7), .005))
        for k in range(3):
            c = 'acc' if alert and random.random() < .5 else ('acc2' if style == 'dark' else '3FBF8F'); L.append(ball(w / 2 - .27 - k * .09, -d / 2 - .072, z, .022, mat(c, .3, emit=14 if style == 'dark' else 5)))
    for o in L: o.parent = e
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); return e
def thief(x, y, rz=0., s=1.):
    e = bpy.data.objects.new('e', None); col.objects.link(e); cl = mat('24272E' if style != 'dark' else '1C2433', .82, bump=.35); L = []
    L.append(lathe(0, 0, 0, [(0, .02), (.5, .02), (.56, .08), (.52, .5), (.44, .95), (.33, 1.28), (.2, 1.42), (0, 1.44)], cl))
    h = ball(0, .02, 1.62, .42, cl, (1, 1.02, 1.08)); L.append(h)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.33, location=(0, -.27, 1.58), segments=48, ring_count=24); c = bpy.context.object; c.scale = (.92, .8, 1.05); c.hide_render = True
    b = h.modifiers.new('x', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; L.append(c)
    L.append(ball(0, -.06, 1.57, .3, mat('050608', .9))); L.append(tube([(.31 * math.cos(a), -.27 - .03 * math.sin(a), 1.58 + .355 * math.sin(a)) for a in [2 * math.pi * i / 14 for i in range(14)]], .035, cl, True))
    for sx in (-1, 1):
        L.append(box(sx * .1, -.345, 1.6, .1, .03, .045, mat('FFFFFF' if style != 'dark' else 'acc', .3, emit=9), .015, (0, sx * -.18, 0)))
        L.append(tube([(sx * .36, 0, 1.12), (sx * .56, -.2, .86), (sx * .34, -.56, .92)], .115, cl)); L.append(ball(sx * .3, -.62, .94, .125, mat('0C0D10', .55)))
        L.append(ball(sx * .22, -.18, .07, .17, mat('0C0D10', .5), (1, 1.5, .62)))
    cube = []                                    # 훔쳐 가는 빛나는 코드 상자
    g = 'acc2' if style != 'studio' else 'acc'
    cube.append(box(0, -.78, 1.0, .5, .5, .5, mat(g, .08, emit=.9 if style != 'dark' else 1.5, coat=1), .07))
    for i in range(5): wd = [.3, .2, .34, .24, .3][i]; cube.append(box(-.17 + wd / 2, -1.035, 1.16 - i * .078, wd, .02, .035, mat('FFFFFF', .3, emit=6 if style != 'dark' else 16), .012))
    for o in L + cube: o.parent = e
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; return e
def mic(x, y, z):
    m = mat('16181C', .4, .5); cyl(x, y, z + .02, .12, .04, m, .015); tube([(x, y, z + .03), (x, y + .02, z + .25), (x, y + .13, z + .44)], .014, m); ball(x, y + .15, z + .47, .05, mat('2A2D33', .7, bump=.5), (1, 1, 1.35))
    ball(x, y - .09, z + .045, .014, mat('acc', .3, emit=12))
def chair(x, y, m):
    box(x, y, .52, .56, .54, .13, m, .06); box(x, y - .27, .98, .58, .12, .86, m, .06, (.1, 0, 0))
    for sx in (-1, 1): box(x + sx * .32, y - .02, .74, .07, .46, .06, mat('wood', .4, coat=.5), .025); box(x + sx * .32, y + .14, .62, .05, .05, .22, mat('wood', .4), .015)
    cyl(x, y, .28, .045, .4, mat('metal', .25, 1)); [box(x + .16 * math.cos(a), y + .16 * math.sin(a), .06, .34, .05, .05, mat('metal', .25, 1), .02, (0, 0, a)) for a in [2 * math.pi * i / 5 for i in range(5)]]
def capitol(x, y, z, s, m):
    e = bpy.data.objects.new('e', None); col.objects.link(e); L = []
    for i in range(4): L.append(box(0, -.1 * (4 - i) + .2, .06 + i * .1, 5.4 - i * .16, 1.9 - i * .1, .1, m, .015))
    L.append(box(0, .3, .95, 5, 1.2, 1.1, m, .03)); L.append(box(0, .3, 1.55, 5.14, 1.34, .12, m, .02)); L.append(box(0, .05, .98, 1.7, 1.5, 1.2, m, .03)); L.append(box(0, .05, 1.62, 1.84, 1.66, .13, m, .02))
    for i in range(18):
        cx = -2.35 + i * 4.7 / 17
        L.append(cyl(cx, -.76 if abs(cx) < .8 else -.4, .95, .055, 1.02, m, .008, v=24))
    for i in range(12):
        cx = -2.2 + i * .4
        if abs(cx) > .9: L.append(box(cx, -.32, .98, .16, .06, .5, mat('acc2' if style != 'dark' else 'FFC36B', .2, emit=0 if style != 'dark' else 5), .01))
    v = bpy.data.meshes.new('p'); v.from_pydata([(-.95, -.8, 1.69), (.95, -.8, 1.69), (0, -.8, 2.08), (-.95, .5, 1.69), (.95, .5, 1.69), (0, .5, 2.08)], [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); o = bpy.data.objects.new('p', v); col.objects.link(o); L.append(fin(o, m, .02, smooth=False))
    L.append(cyl(0, .3, 2.0, .82, .7, m, .03)); L.append(cyl(0, .3, 2.4, .9, .08, m, .02))
    for i in range(20): a = 2 * math.pi * i / 20; L.append(cyl(.76 * math.cos(a), .3 + .76 * math.sin(a), 2.72, .042, .58, m, .006, v=20))
    L.append(cyl(0, .3, 2.72, .62, .58, m, .02)); L.append(cyl(0, .3, 3.05, .86, .09, m, .02))
    L.append(lathe(0, .3, 3.09, [(.78, 0), (.77, .2), (.7, .45), (.56, .7), (.36, .9), (.18, .99), (0, 1.0)], m))
    for i in range(16): a = 2 * math.pi * i / 16; L.append(tube([(.79 * math.cos(a), .3 + .79 * math.sin(a), 3.1), (.72 * math.cos(a), .3 + .72 * math.sin(a), 3.54), (.38 * math.cos(a), .3 + .38 * math.sin(a), 3.98)], .016, m))
    L.append(cyl(0, .3, 4.2, .15, .3, m, .02)); L.append(ball(0, .3, 4.38, .15, m, (1, 1, .8))); L.append(cyl(0, .3, 4.6, .05, .36, mat('metal', .3, .8), .01, r2=.012))
    for o in L: o.parent = e
    e.location = (x, y, z); e.scale = (s,) * 3
def ribbon(zs, x0, x1, y, wid, thick, m):
    n = len(zs); vs, fs = [], []; X = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    for i in range(n):
        a = max(0, i - 1); b = min(n - 1, i + 1); dx, dz = X[b] - X[a], zs[b] - zs[a]; q = math.hypot(dx, dz); nx, nz = -dz / q * thick / 2, dx / q * thick / 2
        vs += [(X[i] + nx, y - wid / 2, zs[i] + nz), (X[i] + nx, y + wid / 2, zs[i] + nz), (X[i] - nx, y + wid / 2, zs[i] - nz), (X[i] - nx, y - wid / 2, zs[i] - nz)]
    for i in range(n - 1):
        for k in range(4): a = i * 4 + k; b = i * 4 + (k + 1) % 4; fs.append((a, b, b + 4, a + 4))
    fs += [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    me = bpy.data.meshes.new('r'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('r', me); col.objects.link(o); return fin(o, m, .03, seg=3)

# ---------------------------------------------------------------- 장면
stage(); tgt = (0, 0, 1.2)
if scene == 'heist':
    rack(-1.45, 1.0, .16); rack(.05, 1.25, 0, openslot=5, alert=True); rack(1.55, 1.0, -.16)
    thief(1.05 if style != 'diorama' else .95, -1.0, -.62, 1.06)
    if style != 'studio':
        for i in range(9): q = .05 + .05 * random.random(); box(.15 + i * .1 + random.uniform(-.1, .1), -.35 - i * .06, 1.75 - i * .06 + random.uniform(-.18, .22), q, q, q, mat('acc2', .1, emit=6 if style == 'dark' else 1.5), .012, (random.random(), random.random(), random.random()))
    tgt = (.05, 0, 1.4); cam = (-1.0, -8.2, 2.7); lens = 55
elif scene == 'hearing':
    box(0, -.2, .93, 4.9, .85, .09, mat('wood', .32, coat=.6, bump=.05), .035); box(0, .1, .47, 4.6, .1, .86, mat('wood', .45, coat=.3, bump=.05), .03)
    for i in range(6): box(-2.05 + i * .82, .04, .47, .62, .04, .6, mat('wood', .38, coat=.5), .03)
    for i in range(5):
        x = -1.88 + i * .94; chair(x, -1.02, mat('acc' if i == 2 else 'dark', .42, coat=.25, bump=.12)); mic(x, -.12, .97)
        box(x + .02, -.38, .995, .34, .24, .012, mat('FFFFFF', .7), .004, (0, 0, .06 * (i - 2))); cyl(x + .33, -.28, 1.05, .045, .15, mat('DDEEFF', .05, trans=.95), .008, v=32)
    box(0, 1.7, .5, 5.7, 1.0, 1.0, mat('base' if style != 'dark' else 'mid', .5), .05) if style != 'diorama' else None
    capitol(0, 2.3 if style != 'diorama' else 1.75, 1.0 if style != 'diorama' else 0, .92 if style != 'diorama' else .86, mat({'studio': 'FFFFFF', 'dark': 'A9B4C8', 'diorama': 'E9E6DF'}[style], .55, bump=.05))
    tgt = (0, .4, 1.95 if style != 'diorama' else 1.55); cam = (-2.2, -9.2, 3.6); lens = 50
else:
    L = [l for l in open(f'{R}/data/raw_series.txt').read().split('\n') if l.startswith('^GSPC')][0].split('|')
    a50, a200 = ([float(v) / 10 for v in L[k].split()] for k in (4, 5)); sm = [l for l in open(f'{R}/data/summary.txt') if l.startswith('^GSPC')][0].split('|')[1].split(',')
    k0 = next(i for i in range(len(a200)) if min(a200[i:]) > 0); a50, a200 = a50[k0:], a200[k0:]     # 200일 평균이 없는 앞부분(0)은 버린다
    if abs(a50[-1] - float(sm[8])) < 1e-6: a50.pop(); a200.pop()
    a50.append(float(sm[8])); a200.append(float(sm[9])); mn, mx = min(a50 + a200), max(a50 + a200); f = lambda v: .7 + 1.9 * (v - mn) / (mx - mn)
    def dense(a):
        o = []
        for i in range(len(a) - 1):
            p0, p1, p2, p3 = a[max(0, i - 1)], a[i], a[i + 1], a[min(len(a) - 1, i + 2)]
            for k in range(6): t = k / 6; o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        return o + [a[-1]]
    A, B = [f(v) for v in dense(a50)], [f(v) for v in dense(a200)]; ex = [A[-1] - (A[-7] - A[-1]) / 6 * i for i in range(1, 9)]
    ribbon(B, -2.9, 2.35, .28, .62, .1, mat('mid' if style != 'dark' else '5F7494', .3, .2, coat=.6)); ribbon(A, -2.9, 2.35, -.28, .62, .1, mat('acc', .25, coat=.9, emit=0 if style != 'dark' else .7))
    for i in range(12):
        x = -2.9 + i * 5.25 / 11; k = int(i / 11 * (len(A) - 1)); lo = min(A[k], B[k]) - .06
        cyl(x, 0, lo / 2, .022, lo, mat('metal', .25, .9), .004, v=24)
    zc = (A[-1] + B[-1]) / 2; bpy.ops.mesh.primitive_torus_add(location=(2.35, 0, zc), rotation=(math.pi / 2, 0, 0), major_radius=.52, minor_radius=.05, major_segments=96, minor_segments=24); fin(bpy.context.object, mat('acc2' if style == 'dark' else 'dark', .2, .3, coat=1, emit=6 if style == 'dark' else 0))
    tgt = (.05, 0, 1.5); cam = (-2.6, -8.6, 3.5); lens = 50

# ---------------------------------------------------------------- 빛·카메라·렌더
w = bpy.data.worlds.new('w2'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = hx({'studio': 'F2F4F7', 'dark': '0B1322', 'diorama': 'FFF1DC'}[style]); bg.inputs[1].default_value = {'studio': .55, 'dark': .35, 'diorama': .6}[style]
if style == 'studio':
    light('AREA', (-5, -5, 7), (0, 0, 1), 720, 3.5); light('AREA', (6, -3, 4), (0, 0, 1), 170, 4, 'DDE8FF'); light('AREA', (1, 5, 6), (0, 0, 1.6), 260, 2.5, 'FFF2E0')
elif style == 'dark':
    light('SPOT', (-3.5, -5, 7.5), (.2, 0, 1), 1700, c='CFE0FF', spot=52); light('AREA', (6, 2.5, 4.2), (0, .5, 1.6), 380, 2, 'FF6A45'); light('AREA', (-6, 2.5, 3.5), (0, 0, 1.4), 380, 2, '3AA8FF'); light('AREA', (0, 4.5, 6.5), (0, 1, 2), 260, 3, '8FB4FF')
    if scene == 'hearing': light('AREA', (-1.5, -5.5, 4.2), (0, -.6, .7), 210, 2.5, 'CFE0FF'); light('AREA', (0, -.3, 3.1), (0, -.6, .9), 60, 3.2, 'FFE2B8')
    if scene == 'heist': light('AREA', (-2, -6, 4.5), (0, 1, 1.4), 330, 3, 'B9D2FF')
    if scene == 'heist': light('POINT', (.75, -1.9, 1.2), (0, 0, 0), 45, c='35B6FF')
else:
    light('AREA', (-4.5, -5.5, 7.5), (0, 0, 1), 760, 2.2, 'FFF0D8'); light('AREA', (6, -2, 4), (0, 0, 1), 200, 4, 'D6E6FF'); light('AREA', (0, 5, 5.5), (0, 0, 1.5), 260, 3, 'FFE3C2')
asp = W / H
if style == 'diorama': d = Vector(cam) - Vector(tgt); cam = tuple(Vector(tgt) + d * (1.12 if scene != 'hearing' else 1.18) + Vector((0, 0, 1.2))); tgt = (0, -.3, tgt[2] - .25); lens = 50
tall = asp < .8 and style == 'dark'
if style == 'diorama' and asp < .8: cam = tuple(Vector(tgt) + (Vector(cam) - Vector(tgt)) * 1.17); tgt = (tgt[0] - .12, tgt[1], tgt[2] - 2.15)
if style == 'studio' and scene == 'hearing': cam = tuple(Vector(tgt) + (Vector(cam) - Vector(tgt)) * 1.3); tgt = (tgt[0], tgt[1], tgt[2] + .12)
if tall: cam = tuple(Vector(tgt) + (Vector(cam) - Vector(tgt)) * {'heist': 1.5, 'hearing': 1.62, 'cross': 1.75}[scene]); tgt = (tgt[0], tgt[1], tgt[2] - .35)
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); col.objects.link(co); sc.camera = co; co.location = cam; co.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; cd.sensor_fit = 'VERTICAL' if tall else 'HORIZONTAL'
if tall: cd.sensor_height = 36; cd.lens = lens * 1.05
cd.dof.use_dof = True; cd.dof.focus_distance = (Vector(cam) - Vector((tgt[0], -.6, tgt[2]))).length; cd.dof.aperture_fstop = {'studio': 4., 'dark': 1.6, 'diorama': 1.1}[style]
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 6; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if style != 'dark' else 'AgX - High Contrast'; sc.view_settings.exposure = {'studio': .55, 'dark': .35, 'diorama': .45}[style]
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print('ok', out)
