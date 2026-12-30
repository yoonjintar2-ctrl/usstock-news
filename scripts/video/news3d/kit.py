#!/usr/bin/env python3
"""아침 신문 사진칸용 3D 소품 묶음(A안, 12/30 발행인 선택). 장면 파일(video/scene3d/D/NN_이름.py)이 `from kit import *` 로 쓴다.
매일 소품을 새로 조합하고, 없는 물건은 장면 파일 안에서 box·cyl·ball·lathe·tube·text3d 로 직접 만든다. 쓰는 법 = docs/NEWS3D.md"""
import bpy, math, sys, os, random
from mathutils import Vector
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.environ.get('N3_OUT', '/tmp/n3.png'); DRAFT = os.environ.get('N3_DRAFT') == '1'
style = 'studio'; pi = math.pi
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
hx = lambda s: tuple(((int(s[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(s[i:i + 2], 16) > 10 else int(s[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4)) + (1,)
# 색 이름: acc=신문 빨강(장면마다 주인공 한 곳에만) · acc2=남색 · dark·mid·metal·base·wood·gold·glass
PAL = dict(bg='DEDCD7', base='E4E1DA', dark='1E2126', mid='848A92', metal='C4C8CE', acc='D62B1F', acc2='234A86', wood='8A5F3C', gold='D9A032', green='3FBF8F', skin='E8B998')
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
        L.append(box(sx * .1, -.345, 1.6, .1, .03, .045, mat('FFFFFF', .3, emit=9), .015, (0, sx * -.18, 0)))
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

# ---------------------------------------------------------------- 12/30 추가 소품
def grp(parts, x=0, y=0, z=0, rz=0., s=1., rx=0., ry=0.):
    """여러 물건을 한 덩어리로 묶어 옮기고 돌린다"""
    e = bpy.data.objects.new('g', None); col.objects.link(e)
    for o in parts:
        r = o
        while r.parent: r = r.parent
        if r is not e: r.parent = e
    e.location = (x, y, z); e.rotation_euler = (rx, ry, rz); e.scale = (s,) * 3; return e
def new(fn, *a, **k):
    """fn 이 만든 물건을 모아 돌려준다: grp(new(lambda: (box(..), cyl(..))), x=1)"""
    b = set(bpy.data.objects); fn(*a, **k); return [o for o in bpy.data.objects if o not in b]
def text3d(t, x, y, z, size=1., m=None, depth=.12, rot=(pi / 2, 0, 0), align='CENTER', w='Black'):
    """입체 글자(숫자·기호만 짧게: '5%', '$'). z = 글자 바닥"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = bpy.data.fonts.load(f'{R}/assets/fonts/Pretendard-{w}.otf', check_existing=True); c.size = size; c.extrude = depth; c.bevel_depth = .008 * size; c.bevel_resolution = 3; c.align_x = align
    o = bpy.data.objects.new('t', c); col.objects.link(o); o.location = (x, y, z); o.rotation_euler = rot; c.materials.append(m or mat('acc', .3, coat=.6)); return o
def chip(x, y, z, s=1., rz=0., m='dark', top='metal', glow=None):
    """AI 칩(기판+금속 뚜껑+단자)"""
    def f():
        box(0, 0, .06, 1.9, 1.9, .12, mat('17402F', .45, coat=.5, bump=.05), .03); box(0, 0, .2, 1.3, 1.3, .18, mat(m, .35, .4), .05); box(0, 0, .31, .92, .92, .06, mat(glow or top, .22, .95 if not glow else 0, emit=2.5 if glow else 0, coat=.3), .04)
        for i in range(11):
            for a in range(4):
                p = -.75 + i * .15; q = .95; X, Y = [(p, -q), (p, q), (-q, p), (q, p)][a]; box(X, Y, .06, .07 if a < 2 else .16, .16 if a < 2 else .07, .1, mat('gold', .25, 1), .01)
        for i in range(12): a = 2 * pi * i / 12; box(.8 * math.copysign(1, math.cos(a)) if abs(math.cos(a)) > .7 else .75 * math.cos(a) * 1.3, .8 * math.sin(a), .15, .1, .07, .06, mat('wood', .5), .01)
    return grp(new(f), x, y, z, rz, s)
def ram(x, y, z, s=1., rz=0., rx=0., ry=0., n=8, m='17402F'):
    """메모리 모듈(세워진 판)"""
    def f():
        box(0, 0, .55, 4.2, .09, 1.0, mat(m, .42, coat=.5, bump=.05), .02)
        for i in range(n): box(-1.78 + i * 3.56 / (n - 1), -.075, .62, .36, .08, .62, mat('dark', .42, bump=.08), .02)
        for i in range(34):
            if i != 15: box(-1.98 + i * .12, -.05, .1, .075, .03, .14, mat('gold', .22, 1), .004)
        for i in range(14): box(-1.9 + i * .29, -.06, .98, .1, .04, .05, mat('wood', .5), .006)
    return grp(new(f), x, y, z, rz, s, rx, ry)
def coins(x, y, n=6, r=.42, m='gold', z=0.):
    """동전 더미"""
    def f():
        for i in range(n):
            dx, dy = random.uniform(-.03, .03), random.uniform(-.03, .03); cyl(dx, dy, .06 + i * .125, r, .11, mat(m, .24, 1, bump=.02), .025); cyl(dx, dy, .06 + i * .125, r * .8, .116, mat(m, .32, 1), .01)
        for k in range(36): pass
    return grp(new(f), x, y, z)
def goldbar(x, y, z, rz=0., s=1.):
    v = bpy.data.meshes.new('b'); a, b, h = (.95, .42), (.8, .3), .32
    v.from_pydata([(-a[0], -a[1], 0), (a[0], -a[1], 0), (a[0], a[1], 0), (-a[0], a[1], 0), (-b[0], -b[1], h), (b[0], -b[1], h), (b[0], b[1], h), (-b[0], b[1], h)], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = bpy.data.objects.new('b', v); col.objects.link(o); fin(o, mat('gold', .2, 1, bump=.03), .04); return grp([o], x, y, z, rz, s)
def barrel(x, y, z=0., m='acc2', s=1.):
    def f():
        lathe(0, 0, 0, [(0, .02), (.52, .02), (.56, .0), (.56, .06), (.53, .1), (.53, .5), (.56, .54), (.56, .58), (.53, .62), (.53, 1.02), (.56, 1.06), (.56, 1.1), (.53, 1.14), (.53, 1.52), (.56, 1.56), (.56, 1.62), (.52, 1.62), (.5, 1.57), (0, 1.57)], mat(m, .32, .3, coat=.6, bump=.03), sub=0); cyl(.25, -.15, 1.6, .09, .06, mat('metal', .3, 1), .015)
    return grp(new(f), x, y, z, 0, s)
def house(x, y, z=0., s=1., rz=0., wall='F4EFE6', roof='acc', lit=False):
    def f():
        box(0, 0, .55, 1.7, 1.4, 1.1, mat(wall, .7, bump=.05), .03)
        v = bpy.data.meshes.new('r'); v.from_pydata([(-.85, -.7, 1.1), (-.85, .7, 1.1), (-.85, 0, 1.75), (.85, -.7, 1.1), (.85, .7, 1.1), (.85, 0, 1.75)], [], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (0, 3, 5, 2), (1, 2, 5, 4)]); o = bpy.data.objects.new('r', v); col.objects.link(o); fin(o, mat(wall, .7, bump=.05), 0, smooth=False)
        a = math.atan2(.65, .7); L = math.hypot(.65, .7) + .22
        for q in (-1, 1): box(0, q * .4, 1.4, 2.0, L, .1, mat(roof, .5, coat=.2, bump=.1), .03, (-q * a, 0, 0))
        box(.45, .2, 1.75, .26, .26, .6, mat('wood', .7, bump=.2), .02); box(-.35, -.715, .4, .38, .05, .78, mat('acc2', .4, coat=.4), .02); ball(-.22, -.755, .4, .03, mat('gold', .2, 1))
        for X, Z in ((.35, .62),): box(X, -.71, Z, .52, .05, .46, mat('FFFFFF', .5), .02); box(X, -.73, Z, .42, .04, .36, mat('FFD58A' if lit else '9DB7D1', .12, emit=3 if lit else 0, coat=.8), .01); box(X, -.755, Z, .03, .02, .38, mat('FFFFFF', .5), .004); box(X, -.755, Z, .44, .02, .03, mat('FFFFFF', .5), .004)
        box(-.35, -.9, .05, .6, .36, .1, mat('mid', .7), .02)
    return grp(new(f), x, y, z, rz, s)
def bank(x, y, z=0., s=1., m='base', n=6):
    """기둥 건물(연준·은행·거래소)"""
    M = mat(m, .55, bump=.05)
    def f():
        for i in range(4): box(0, -.12 * (3 - i) / 1., .07 + i * .13, 4.6 - i * .2, 2.4 - i * .16, .14, M, .015)
        box(0, .3, 1.55, 3.7, 1.3, 2.0, M, .02); box(0, 0, 2.66, 4.1, 2.0, .24, M, .02); box(0, 0, 2.84, 4.25, 2.15, .1, M, .02)
        for i in range(n): X = -1.7 + i * 3.4 / (n - 1); lathe(X, -.72, .54, [(0, 0), (.24, 0), (.24, .08), (.19, .12), (.175, .6), (.155, 1.75), (.2, 1.82), (.23, 1.9), (.23, 2.0), (0, 2.0)], M, v=40, sub=0)
        v = bpy.data.meshes.new('p'); v.from_pydata([(-2.15, -1.05, 2.89), (2.15, -1.05, 2.89), (0, -1.05, 3.62), (-2.15, .9, 2.89), (2.15, .9, 2.89), (0, .9, 3.62)], [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); o = bpy.data.objects.new('p', v); col.objects.link(o); fin(o, M, .02, smooth=False)
        box(0, -.36, 1.2, .62, .08, 1.3, mat('acc2', .35, coat=.4), .02)
    return grp(new(f), x, y, z, 0, s)
def clock(x, y, z, r=1., h=4, mi=0, m='acc', rz=0.):
    """벽시계(h시 mi분)"""
    def f():
        cyl(0, 0, 0, r, .24, mat('dark', .3, .4, coat=.6), .05, (pi / 2, 0, 0), 96); cyl(0, -.1, 0, r * .9, .1, mat('FBFAF6', .5), .01, (pi / 2, 0, 0), 96)
        for i in range(12): a = 2 * pi * i / 12; L = .16 if i % 3 == 0 else .09; box(math.sin(a) * r * .76, -.16, math.cos(a) * r * .76, r * (.05 if i % 3 == 0 else .03), .02, r * L, mat('dark', .5), .004, (0, a, 0))
        for a, L, wd, c, yy in ((2 * pi * ((h % 12) + mi / 60) / 12, .46, .075, 'dark', -.18), (2 * pi * mi / 60, .7, .05, m, -.205)): box(math.sin(a) * r * L / 2, yy, math.cos(a) * r * L / 2, r * wd, .025, r * L, mat(c, .35, coat=.4), .008, (0, a, 0))
        cyl(0, -.22, 0, r * .07, .05, mat(m, .3, coat=.4), .01, (pi / 2, 0, 0))
    return grp(new(f), x, y, z, rz)
def calendar(x, y, z=0., t='31', s=1., rz=0., m='acc'):
    def f():
        box(0, .12, .95, 1.7, .5, .1, mat('dark', .5), .03) if False else None
        box(0, 0, .85, 1.7, .16, 1.7, mat('FCFBF8', .75), .03, (-.12, 0, 0)); box(0, -.05, 1.5, 1.72, .2, .42, mat(m, .4, coat=.4), .03, (-.12, 0, 0)); box(0, .35, .8, 1.6, .1, 1.7, mat('mid', .6), .03, (.3, 0, 0))
        for i in (-1, 1): bpy.ops.mesh.primitive_torus_add(location=(i * .45, .06, 1.74), rotation=(0, pi / 2, 0), major_radius=.13, minor_radius=.028); fin(bpy.context.object, mat('metal', .2, 1))
        text3d(t, 0, -.12, .28, 1.05, mat('dark', .5), .015, (pi / 2 - .12, 0, 0))
    return grp(new(f), x, y, z, rz, s)
def siren(x, y, z=0., s=1., on=True):
    """경광등"""
    def f():
        cyl(0, 0, .12, .62, .24, mat('dark', .4, .4), .04); cyl(0, 0, .28, .54, .1, mat('metal', .25, 1), .02)
        lathe(0, 0, .32, [(.5, 0), (.5, .5), (.46, .72), (.32, .88), (0, .93)], mat('acc', .06, emit=.5 if on else 0, coat=1, trans=.35)); ball(0, 0, .72, .17, mat('FFD9C8', .3, emit=26 if on else 0))
    return grp(new(f), x, y, z, 0, s)
def podium(x, y, z=0., s=1., mics=3):
    def f():
        box(0, 0, .75, 1.5, .8, 1.5, mat('wood', .35, coat=.6, bump=.05), .05); box(0, -.42, .75, 1.2, .04, 1.15, mat('wood', .3, coat=.8), .03); box(0, -.08, 1.56, 1.75, 1.0, .1, mat('wood', .3, coat=.8), .04, (.18, 0, 0))
        for i in range(mics): X = (i - (mics - 1) / 2) * .34; tube([(X, .1, 1.6), (X, .02, 1.95), (X * .8, -.25, 2.12)], .018, mat('dark', .4, .5)); ball(X * .8, -.31, 2.15, .085, mat('acc' if i == mics // 2 else '2A2D33', .7, bump=.5), (1, 1.4, 1))
    return grp(new(f), x, y, z, 0, s)
def ship(x, y, z=0., s=1., rz=0.):
    """크루즈선"""
    def f():
        n = 24; vs, fs = [], []
        for i in range(n + 1):
            t = i / n; X = -3 + 6 * t; w = .72 * min(1, (1 - t) * 3.2) ** .6 * min(1, .75 + t * 2); 
            for h, k in ((0, .78), (.5, .95), (1.0, 1.05)): vs += [(X + h * .35 * t, -w * k, h), (X + h * .35 * t, w * k, h)]
        for i in range(n):
            a, b = i * 6, i * 6 + 6
            for j in (0, 2): fs += [(a + j, b + j, b + j + 2, a + j + 2), (a + j + 1, a + j + 3, b + j + 3, b + j + 1)]
            fs += [(a + 4, b + 4, b + 5, a + 5), (a + 1, b + 1, b, a)]
        fs += [(0, 2, 4, 5, 3, 1)]
        me = bpy.data.meshes.new('h'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('h', me); col.objects.link(o); fin(o, mat('acc2', .3, coat=.7), .02)
        for k in range(4):
            L = 4.6 - k * .62; box(-.35 - k * .12, 0, 1.13 + k * .3, L, 1.16 - k * .1, .27, mat('FBFAF7', .5, coat=.3), .05)
            for i in range(int(L / .22)): box(-.35 - k * .12 - L / 2 + .15 + i * .22, -(.58 - k * .05), 1.14 + k * .3, .12, .02, .11, mat('2B4C7E', .15, coat=1), .01)
        for X in (-1.5, -.75): cyl(X, 0, 2.6, .24, .7, mat('acc', .35, coat=.5), .03, (0, -.18, 0)); cyl(X - .06, 0, 2.93, .25, .14, mat('dark', .4), .02, (0, -.18, 0))
    return grp(new(f), x, y, z, rz, s)
def plane(x, y, z, s=1., rz=0., ry=0., rx=0., m='acc'):
    def f():
        lathe(0, 0, 0, [(0, -2.3), (.12, -2.2), (.3, -1.5), (.36, -.8), (.36, 1.1), (.3, 1.6), (.16, 1.95), (0, 2.05)], mat('FBFAF7', .35, coat=.6)).rotation_euler = (0, pi / 2, 0)
        for q in (-1, 1):
            v = bpy.data.meshes.new('w'); v.from_pydata([(.5, q * .25, -.1), (-.45, q * .25, -.1), (-1.0, q * 2.5, .14), (-.62, q * 2.5, .14), (.5, q * .25, -.02), (-.45, q * .25, -.02), (-1.0, q * 2.5, .18), (-.62, q * 2.5, .18)], [], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (2, 6, 7, 3), (0, 4, 5, 1)]); o = bpy.data.objects.new('w', v); col.objects.link(o); fin(o, mat('metal', .35, .5), .02, smooth=False)
            v = bpy.data.meshes.new('w'); v.from_pydata([(-1.6, q * .12, .12), (-2.05, q * .12, .12), (-2.35, q * .95, .2), (-2.1, q * .95, .2), (-1.6, q * .12, .18), (-2.05, q * .12, .18), (-2.35, q * .95, .23), (-2.1, q * .95, .23)], [], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (2, 6, 7, 3), (0, 4, 5, 1)]); o = bpy.data.objects.new('w', v); col.objects.link(o); fin(o, mat('metal', .35, .5), .02, smooth=False)
            cyl(-.05, q * 1.0, -.22, .17, .62, mat('mid', .3, .6), .04, (0, pi / 2, 0))
        v = bpy.data.meshes.new('t'); v.from_pydata([(-1.45, -.05, .25), (-2.1, -.05, .2), (-2.45, -.04, 1.15), (-2.1, -.04, 1.15), (-1.45, .05, .25), (-2.1, .05, .2), (-2.45, .04, 1.15), (-2.1, .04, 1.15)], [], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (2, 6, 7, 3), (0, 4, 5, 1)]); o = bpy.data.objects.new('t', v); col.objects.link(o); fin(o, mat(m, .35, coat=.5), .02, smooth=False)
        for i in range(12): ball(1.2 - i * .2, -.345, .1, .05, mat('234A86', .1, coat=1), (1, .3, 1.2))
    return grp(new(f), x, y, z, rz, s, rx, ry)
def lock(x, y, z=0., s=1., opened=False, m='gold', rz=0.):
    def f():
        box(0, 0, .6, 1.3, .5, 1.1, mat(m, .25, .9, bump=.03), .12); cyl(0, -.26, .68, .13, .04, mat('dark', .5), .01, (pi / 2, 0, 0)); box(0, -.26, .48, .09, .04, .3, mat('dark', .5), .01)
        d = .34 if opened else 0; tube([(-.4, 0, 1.05 + d), (-.4, 0, 1.5 + d), (-.28, 0, 1.78 + d), (0, 0, 1.9 + d), (.28, 0, 1.78 + d), (.4, 0, 1.5 + d), (.4, 0, 1.3 + d if opened else 1.05)], .1, mat('metal', .18, 1))
    return grp(new(f), x, y, z, rz, s)
def gavel(x, y, z=0., s=1., rz=0.):
    def f():
        w = mat('6E3F22', .28, coat=.9, bump=.05); cyl(0, 0, .12, .62, .24, w, .05); cyl(0, 0, .72, .27, .95, w, .05, (0, pi / 2 - .35, 0)); 
        for q in (-1, 1): cyl(q * .36, 0, .72 + q * .13, .3, .1, mat('gold', .22, 1), .03, (0, pi / 2 - .35, 0))
        tube([(-.05, .15, .72), (-.4, 1.2, .8), (-.7, 2.2, .82)], .085, w)
    return grp(new(f), x, y, z, rz, s)
def paper(x, y, z=0., s=1., rz=0., n=4, m='FCFBF8', stamp=True):
    """서류 더미"""
    def f():
        for i in range(n): box(random.uniform(-.05, .05), random.uniform(-.05, .05), .02 + i * .035, 1.5, 2.0, .03, mat(m, .8), .005, (0, 0, random.uniform(-.07, .07)))
        t = .02 + n * .035
        for i in range(8): L = random.uniform(.8, 1.15); box(-.6 + L / 2, .7 - i * .17, t + .003, L, .045, .006, mat('mid', .7), .001)
        if stamp: cyl(.42, -.72, t + .01, .2, .02, mat('acc', .5), .005)
    return grp(new(f), x, y, z, rz, s)
def arrow(x, y, z, L=2., m='acc', up=False, s=1., rz=0., tilt=.0):
    """두꺼운 화살표. up=False 면 아래로"""
    v = bpy.data.meshes.new('a'); h, w, W, k = L, .28, .66, .7; P = [(0, 0), (W, k), (w, k), (w, h), (-w, h), (-w, k), (-W, k)]; n = len(P); q = .2
    v.from_pydata([(a, -q, b) for a, b in P] + [(a, q, b) for a, b in P], [], [(0, 1, 2, 5, 6), (2, 3, 4, 5), (n + 6, n + 5, n + 2, n + 1, n), (n + 5, n + 4, n + 3, n + 2)] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    o = bpy.data.objects.new('a', v); col.objects.link(o); fin(o, mat(m, .28, coat=.8), .06)
    if up: o.rotation_euler = (0, pi, 0); o.location = (0, 0, L)
    return grp([o], x, y, z, rz, s, 0, tilt)
def bars(x, y, vals, w=.5, gap=.18, m='mid', hl=-1, hm='acc', H=2.4, d=.5):
    """실제 숫자 막대. vals 는 원래 값 그대로(가장 큰 값 = H)"""
    mx = max(vals); L = len(vals) * (w + gap) - gap; hl %= len(vals)
    return grp(new(lambda: [box(-L / 2 + w / 2 + i * (w + gap), 0, H * v / mx / 2, w, d, H * v / mx, mat(hm if i == hl else m, .3, coat=.6), .04) for i, v in enumerate(vals)]), x, y)
def gauge(x, y, z=0., v=.8, s=1., m='acc'):
    """계기판 바늘(v 0~1)"""
    def f():
        cyl(0, 0, 0, 1.3, .22, mat('dark', .3, .4, coat=.6), .05, (pi / 2, 0, 0), 96); cyl(0, -.09, 0, 1.18, .1, mat('FBFAF6', .5), .01, (pi / 2, 0, 0), 96)
        for i in range(21):
            t = i / 20; a = -2.2 + 4.4 * t; box(math.sin(a) * .98, -.15, math.cos(a) * .98, .05, .02, .2 if i % 5 == 0 else .11, mat(m if t >= .75 else 'dark', .4), .004, (0, a, 0))
        a = -2.2 + 4.4 * v; box(math.sin(a) * .42, -.19, math.cos(a) * .42, .07, .03, .92, mat(m, .3, coat=.6), .01, (0, a, 0)); cyl(0, -.2, 0, .13, .09, mat('metal', .2, 1), .02, (pi / 2, 0, 0))
    return grp(new(f), x, y, z + 1.3 * s, 0, s)
def series(tk):
    """저장소 실제 시세: (50일선 목록, 200일선 목록) — 마지막 값은 summary.txt"""
    L = [l for l in open(f'{R}/data/raw_series.txt').read().split('\n') if l.startswith(tk)][0].split('|'); a50, a200 = ([float(v) / 10 for v in L[k].split()] for k in (4, 5))
    sm = [l for l in open(f'{R}/data/summary.txt') if l.startswith(tk)][0].split('|')[1].split(','); k0 = next(i for i in range(len(a200)) if min(a200[i:]) > 0); a50, a200 = a50[k0:], a200[k0:]
    if abs(a50[-1] - float(sm[8])) < 1e-6: a50.pop(); a200.pop()
    return a50 + [float(sm[8])], a200 + [float(sm[9])]
def dense(a):
    o = []
    for i in range(len(a) - 1):
        p0, p1, p2, p3 = a[max(0, i - 1)], a[i], a[i + 1], a[min(len(a) - 1, i + 2)]
        for k in range(6): t = k / 6; o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return o + [a[-1]]
def cross(tk='^GSPC', x0=-2.9, x1=2.35):
    """50일선·200일선 교차(실제 값). 데드크로스·골든크로스"""
    a50, a200 = series(tk); mn, mx = min(a50 + a200), max(a50 + a200); f = lambda v: .7 + 1.9 * (v - mn) / (mx - mn); A, B = [f(v) for v in dense(a50)], [f(v) for v in dense(a200)]
    ribbon(B, x0, x1, .3, .62, .12, mat('acc2', .28, coat=.8)); ribbon(A, x0, x1, -.3, .62, .12, mat('acc', .25, coat=.9))
    for i in range(12): x = x0 + i * (x1 - x0) / 11; k = int(i / 11 * (len(A) - 1)); lo = min(A[k], B[k]) - .06; cyl(x, 0, lo / 2, .022, lo, mat('metal', .25, .9), .004, v=24)
    zc = (A[-1] + B[-1]) / 2; bpy.ops.mesh.primitive_torus_add(location=(x1, 0, zc), rotation=(pi / 2, 0, 0), major_radius=.52, minor_radius=.055, major_segments=96, minor_segments=24); fin(bpy.context.object, mat('dark', .2, .3, coat=1)); return zc

# ---------------------------------------------------------------- 무대·빛·렌더
def light(loc, tgt, e, size=2, c='FFFFFF'):
    d = bpy.data.lights.new('L', 'AREA'); d.energy = e; d.color = hx(c)[:3]; d.size = size; o = bpy.data.objects.new('L', d); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
BLEED = set()
def bleed(*groups):
    """화면 밖으로 이어져도 되는 '배경' 물건 표시(바다, 뒤에 늘어선 서버). bleed(new(lambda: rack(..))) — 주인공에는 쓰지 않는다"""
    for g in groups:
        for o in (g if isinstance(g, (list, tuple)) else [g]): BLEED.add(o.name); BLEED.update(c.name for c in o.children_recursive)
def _bbox(co, objs):
    from bpy_extras.object_utils import world_to_camera_view as wc
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in objs:
        e = o.evaluated_get(dg)
        try: me = e.to_mesh()
        except RuntimeError: me = None
        if me and len(me.vertices): V = list(me.vertices); P += [wc(sc, co, e.matrix_world @ v.co) for v in V[::max(1, len(V) // 600)]]
    return min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)
def fit_cam(co, objs):
    """12/31 표지 '50,000' 잘림 사고 뒤: 주인공 물건 전체가 안전 상자 안에 들어올 때까지 카메라를 자동으로 옮기고 넓힌다.
    안전 상자 = 천천히 확대(최대 12%) + 휴대폰이 좌우 5%를 자르는 것까지 뺀 자리. 표지는 더 좁다"""
    cd = co.data; cov = os.path.basename(OUT).startswith('cover'); mx, my = (.13, .13) if cov else (.085, .12); l0 = cd.lens
    for _ in range(12):
        bpy.context.view_layer.update(); x0, x1, y0, y1 = _bbox(co, objs)
        if x0 >= mx and x1 <= 1 - mx and y0 >= my and y1 <= 1 - my: break
        cd.shift_x += (x0 + x1) / 2 - .5; cd.shift_y += ((y0 + y1) / 2 - .5) * .6
        k = max((x1 - x0) / (1 - 2 * mx), (y1 - y0) / (1 - 2 * my)); cd.lens /= max(1., k * 1.006)
    print(f'FIT {x0:.3f} {x1:.3f} {y0:.3f} {y1:.3f} lens {l0:.0f}->{cd.lens:.0f}', 'OK' if x0 >= mx - .004 and x1 <= 1 - mx + .004 and y0 >= my - .004 and y1 <= 1 - my + .004 else 'BAD')
def shoot(cam=(-2.2, -9, 3.2), tgt=(0, 0, 1.3), lens=50, focus=-.6, f=4., key=1.):
    """마지막에 한 번 부른다. 화면 비율 5:3. 물건은 대략 x -3~3, z 0~3.4 안에"""
    main = [o for o in col.all_objects if o.type in ('MESH', 'FONT', 'CURVE') and o.name not in BLEED]
    prof = [(-40, 0)] + [(5 + 5 * math.sin(a), 5 - 5 * math.cos(a)) for a in [pi / 2 * i / 24 for i in range(25)]] + [(10, 40)]
    n = len(prof); me = bpy.data.meshes.new('c'); me.from_pydata([(x, y, h) for x in (-60, 60) for y, h in prof], [], [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)]); o = bpy.data.objects.new('c', me); col.objects.link(o); fin(o, mat('bg', .8))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = hx('E8EDF4'); bg.inputs[1].default_value = .32
    light((-4.5, -4.5, 7), (0, 0, 1), 900 * key, 2.2, 'FFF6EA'); light((6.5, -3.5, 3.5), (0, 0, 1.2), 130 * key, 4, 'D9E6FF'); light((2.5, 4.2, 6.5), (0, 0, 1.4), 420 * key, 2, 'FFFFFF'); light((-6.5, 1.5, 3), (0, 0, 1.4), 120 * key, 2.5, 'E6EEFF')
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); col.objects.link(co); sc.camera = co; co.location = cam; co.rotation_euler = (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'
    cd.dof.use_dof = True; cd.dof.focus_distance = (Vector(cam) - Vector((tgt[0], focus, tgt[2]))).length; cd.dof.aperture_fstop = f
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = 14 if DRAFT else int(os.environ.get('N3_SPP', 80)); c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 7; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = (400, 240) if DRAFT else (1200, 720); sc.render.resolution_percentage = 100
    fit_cam(co, main)
    vs = sc.view_settings; vs.view_transform = 'Khronos PBR Neutral'; vs.exposure = .1; vs.gamma = 1.
    sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
    if not DRAFT:                                   # 깊이 그림(입체로 움직이는 카메라용)
        m = bpy.data.materials.new('z'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeCameraData'); r = nt.nodes.new('ShaderNodeMapRange'); e = nt.nodes.new('ShaderNodeEmission'); q = nt.nodes.new('ShaderNodeOutputMaterial'); D = (Vector(cam) - Vector(tgt)).length
        r.inputs['From Min'].default_value = D - 3.5; r.inputs['From Max'].default_value = D + 9; r.inputs['To Min'].default_value = 1; r.inputs['To Max'].default_value = 0
        nt.links.new(a.outputs['View Z Depth'], r.inputs['Value']); nt.links.new(r.outputs['Result'], e.inputs['Color']); nt.links.new(e.outputs[0], q.inputs['Surface'])
        bpy.context.view_layer.material_override = m; cd.dof.use_dof = False; c.samples = 1; c.use_denoising = False; vs.view_transform = 'Raw'; vs.exposure = 0; sc.render.resolution_percentage = 50; sc.render.image_settings.color_mode = 'BW'; sc.render.filepath = os.path.abspath(OUT)[:-4] + '_z.png'; bpy.ops.render.render(write_still=True)
    print('ok', OUT)
