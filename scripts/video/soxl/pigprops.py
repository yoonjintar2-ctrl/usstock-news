"""꿀꿀개미 소품(직접 만든 3D 모형). make(이름) → 크기 1 안팎의 빈 물체. 화폐·상표·실제 제품을 베끼지 않는다"""
import math, bpy, bmesh, numpy as np
from mathutils import Vector
import pig2 as Q
B = Q.B; lin = Q.lin; SC = lambda: bpy.context.scene.collection.objects; MT = {}
COL = dict(pink='#F0467F', plum='#7A5AD0', gold='#FFC933', blue='#63BDF7', white='#FFFFFF', ink='#2B2136', mint='#7ED9B4', coral='#FF7A6B', cream='#FFF3E0', brown='#A8704A', gray='#B9B7C9', sky='#CFE9FF', navy='#3A2F63')
def mt(c, rough=.32, coat=.35, metal=0, emit=0):
    k = (c, rough, metal, emit)
    if k not in MT: MT[k] = B.mat(f'PR_{len(MT)}_{c}', lin(COL.get(c, c)), rough=rough, coat=coat, metal=metal, emit=lin(COL.get(c, c)) if emit else None)
    return MT[k]
def grp(): e = bpy.data.objects.new('pr', None); SC().link(e); return e
def add(o, m, pa, loc=(0, 0, 0), r=(0, 0, 0)):
    o.data.materials.clear(); o.data.materials.append(m); o.parent = pa; o.location = loc; o.rotation_euler = [math.radians(v) for v in r]
    if o.name not in SC(): SC().link(o)
    return o
def poly(P2, d=.24, bev=.16, seg=6, ang=25):
    bm = bmesh.new(); f = [bm.verts.new((x, -d, z)) for x, z in P2]; b = [bm.verts.new((x, d, z)) for x, z in P2]; q = len(P2)
    for j in range(q): bm.faces.new((f[j], f[(j + 1) % q], b[(j + 1) % q], b[j]))
    bm.faces.new(f[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('poly'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('poly', me); v = o.modifiers.new('b', 'BEVEL'); v.width = bev; v.segments = seg; v.limit_method = 'ANGLE'; v.angle_limit = math.radians(ang); return o
def rb(w, h, d, r=.08): return poly([(sx * w + cx * r * math.cos(a) - sx * r * 0, 0) for sx, cx, a in ()] or rrect(w, h, r), d, min(d, r) * .45, 4, 40)
def rrect(w, h, r, n=7):
    o = []
    for cx, cz, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)): o += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return o
def ball(rx, ry=None, rz=None, seg=40):
    me = bpy.data.meshes.new('ball'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co = (v.co.x * rx, v.co.y * (ry or rx), v.co.z * (rz or rx))
    for p in me.polygons: p.use_smooth = True
    return bpy.data.objects.new('ball', me)
def lathe(prof, seg=56, ax='z'):
    vs, fs = [], []; n = len(prof)
    for r, h in prof:
        for j in range(seg): a = 2 * math.pi * j / seg; vs.append((r * math.cos(a), r * math.sin(a), h) if ax == 'z' else (r * math.cos(a), h, r * math.sin(a)))
    for i in range(n - 1):
        for j in range(seg): a, b = i * seg + j, i * seg + (j + 1) % seg; fs.append((a, b, b + seg, a + seg))
    me = bpy.data.meshes.new('lathe'); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True
    return bpy.data.objects.new('lathe', me)
def tube(pts, r):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True; s = cu.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_endpoint_u = True; s.order_u = 3; return bpy.data.objects.new('tube', cu)
def txt(t, size, ext=.06, bev=.012, sym=False):
    cu = bpy.data.curves.new('tx', 'FONT'); cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if sym else Q.CM.FONT, check_existing=True); cu.body = t; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = ext; cu.bevel_depth = bev; cu.bevel_resolution = 4; return bpy.data.objects.new('tx', cu)
star = [((1 if i % 2 == 0 else .52) * math.sin(math.pi * i / 5), (1 if i % 2 == 0 else .52) * math.cos(math.pi * i / 5)) for i in range(10)]
heart = [(math.sin(a) ** 3, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [2 * math.pi * i / 44 for i in range(44)]]
arrow = [(0, 1), (.85, .08), (.36, .08), (.36, -.9), (-.36, -.9), (-.36, .08), (-.85, .08)]; check = [(-1.0, .05), (-.62, .45), (-.22, .02), (.68, .88), (1.05, .48), (-.22, -.78)]
_c = .30; cross = [(0, _c * 1.4), (1 - _c * .7, 1), (1, 1 - _c * .7), (_c * 1.4, 0), (1, -1 + _c * .7), (1 - _c * .7, -1), (0, -_c * 1.4), (-1 + _c * .7, -1), (-1, -1 + _c * .7), (-_c * 1.4, 0), (-1, 1 - _c * .7), (-1 + _c * .7, 1)]
def coin(e, y=0): add(lathe([(0, -.13), (.9, -.13), (1, -.07), (1, .07), (.9, .13), (0, .13)], ax='y'), mt('gold', .24, .2, .5), e); add(txt('₩', 1.25, .03, .02), mt('#F2A81C', .3, .2, .5), e, (0, -.14, 0), (90, 0, 0)); add(txt('₩', 1.25, .03, .02), mt('#F2A81C', .3, .2, .5), e, (0, .14, 0), (90, 0, 180))
def bill(e, c='mint'): add(rb(1, .52, .012, .06), mt(c, .6, 0), e); add(rb(.88, .40, .014, .05), mt('#C9F2DF', .6, 0), e); add(lathe([(0, -.02), (.26, -.02), (.26, .02), (0, .02)], ax='y'), mt(c, .6, 0), e); add(txt('₩', .42, .004, .002), mt('#2E8F6B', .6, 0), e, (0, -.024, 0), (90, 0, 0))
def make(n):
    e = grp(); m = mt
    if n in COLS: pass
    if n.startswith('t:'): _, c, t = n.split(':', 2); add(txt(t, 1., .09, .018, t in '♪♫'), m(c), e, r=(90, 0, 0))
    elif n.startswith('s:'): _, c, k = n.split(':'); add(poly(dict(star=star, heart=heart, up=arrow, down=[(x, -z) for x, z in arrow][::-1], x=cross, ok=check)[k]), m(c), e)
    elif n == 'drop':
        o = ball(1)
        for v in o.data.vertices:
            if v.co.z > 0: q = 1 - .85 * v.co.z ** 1.6; v.co.x *= q; v.co.y *= q; v.co.z *= 1.55
        add(o, m('blue', .08, .8), e)
    elif n == 'coin': coin(e)
    elif n == 'bill': bill(e)
    elif n == 'fan':
        for i in range(5): g = grp(); g.parent = e; bill(g, 'mint'); g.rotation_euler = (0, math.radians(-90 + (i - 2) * 24), 0); a = math.radians((i - 2) * 24); g.location = (.95 * math.sin(a), .02 * i, .95 * math.cos(a) - .3)
    elif n == 'phone': add(rb(.52, 1, .07, .14), m('ink', .25, .6), e); add(rb(.46, .92, .072, .10), m('#F6F3FF', .5, 0, 0, 1), e); add(tube([(x, -.085, z) for x, z in ((-.36, -.35), (-.2, -.1), (-.05, -.22), (.12, .12), (.22, .02), (.36, .42))], .032), m('plum', .5, 0), e); [add(rb(.07, h, .073, .02), m('#D9CFF7', .6, 0), e, (-.3 + .2 * i, -.004, -.72 + h)) for i, h in enumerate((.08, .13, .10, .18))]
    elif n == 'back': add(rb(.52, 1, .07, .14), m('plum', .3, .5), e); add(ball(.09, .03, .09), m('ink', .1, .8), e, (-.3, -.075, .74)); add(ball(.09, .03, .09), m('ink', .1, .8), e, (-.05, -.075, .74)); add(poly(heart, .02, .01, 2), m('white', .4), e, (0, -.075, -.05)).scale = (.16, 1, .16)
    elif n == 'lens':
        add(lathe([(.62 + .09 * math.cos(a), .09 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(17)]], ax='y'), m('gold', .25, .3, .5), e); g = bpy.data.materials.new('glass'); g.use_nodes = True; I = Q._n(g); I['Base Color'].default_value = (.86, .95, 1, 1); I['Roughness'].default_value = .02; I['Alpha'].default_value = .22; add(lathe([(0, -.05), (.3, -.045), (.6, 0)], ax='y'), g, e); add(tube([(0, 0, -.70), (0, 0, -1.0), (0, 0, -1.45)], .10), m('plum', .35), e)
    elif n == 'sack':
        add(lathe([(0, -.8), (.55, -.78), (.82, -.5), (.80, -.1), (.55, .28), (.24, .48), (.30, .62), (.42, .74), (.30, .70), (.1, .56)]), m('brown', .8, 0), e); add(lathe([(.27 + .055 * math.cos(a), .49 + .055 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(13)]]), m('gold', .4), e); add(txt('₩', .8, .03, .012), m('gold', .3, .3, .4), e, (0, -.80, -.22), (78, 0, 0))
    elif n == 'pouch':
        add(lathe([(0, -.72), (.6, -.68), (.86, -.35), (.74, .05), (.36, .30), (.44, .44), (.62, .58), (.44, .54), (.16, .38)]), m('#E8425A', .55, .1), e); add(lathe([(.38 + .045 * math.cos(a), .30 + .045 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(13)]]), m('gold', .35), e); add(txt('복', .74, .03, .01), m('gold', .3, .3, .4), e, (0, -.84, -.24), (84, 0, 0)); [add(tube([(s * .1, -.40, .28), (s * .35, -.62, .1), (s * .28, -.72, -.15)], .03), m('gold', .4), e) for s in (-1, 1)]
    elif n == 'umb':
        o = lathe([(0, .62), (.35, .58), (.75, .38), (1.05, .05), (1.02, .04), (.72, .34), (.33, .53), (0, .57)], 64)
        for v in o.data.vertices: a = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y); v.co.z -= .10 * abs(math.sin(a * 4)) ** 3 * r * r * 0 + .07 * (1 - abs(math.cos(a * 4))) * r * r * -1
        add(o, m('coral', .5, .2), e); add(tube([(0, 0, .72), (0, 0, 0), (0, 0, -1.2), (.02, 0, -1.42), (.16, 0, -1.48), (.26, 0, -1.34)], .035), m('white', .3), e); add(ball(.06), m('gold'), e, (0, 0, .68))
    elif n == 'cup': add(lathe([(0, -.6), (.42, -.6), (.52, -.5), (.60, .55), (.54, .55), (.48, .40), (0, .40)]), m('white', .3, .5), e); add(lathe([(0, .42), (.50, .42)]), m('#6B3F2A', .25, .3), e); add(tube([(.55, 0, .32), (.92, 0, .30), (.92, 0, -.25), (.52, 0, -.28)], .075), m('white', .3, .5), e); add(poly(heart, .02, .01, 2), m('pink'), e, (0, -.58, -.05)).scale = (.2, 1, .2)
    elif n == 'news':
        for s in (-1, 1): g = add(rb(.62, .80, .015, .02), m('cream', .8, 0), e, (s * .6, .10, 0), (0, 0, s * 18)); [add(rb(w, .035, .017, .01), m('gray', .8, 0), g, (0, -.004, z)) for w, z in ((.5, .30), (.5, .16), (.42, .02), (.5, -.40), (.36, -.54))]; add(rb(.5, .13, .018, .02), m('ink', .8, 0), g, (0, -.004, .58)); add(rb(.5, .15, .018, .02), m('#F6B9C8', .8, 0), g, (0, -.004, -.18))
    elif n == 'calc': add(rb(.62, .86, .10, .12), m('plum', .35), e); add(rb(.48, .17, .11, .04), m('#DFF6E4', .5, 0, 0, 1), e, (0, 0, .54)); [add(rb(.10, .09, .13, .03), m('coral' if (i, j) == (3, 3) else 'white', .4), e, (-.36 + .24 * i, 0, .20 - .23 * j)) for i in range(4) for j in range(4)]
    elif n == 'bell': add(tube([(-.9, 0, 0), (0, 0, 0), (.9, 0, 0)], .07), m('gray', .3, .3, .4), e); [add(lathe([(0, -.13), (R, -.13), (R + .04, -.08), (R + .04, .08), (R, .13), (0, .13)]), m('plum'), e, (s * x, 0, 0), (0, 90, 0)) for s in (-1, 1) for x, R in ((.72, .42), (.98, .30))]
    elif n == 'balloon':
        o = ball(.8, .8, .95)
        for v in o.data.vertices:
            if v.co.z < 0: k = 1 - .22 * (v.co.z / .95) ** 2; v.co.x *= k; v.co.y *= k
        add(o, m('pink', .12, .8), e, (0, 0, 1.6)); add(poly([(0, .1), (.09, -.06), (-.09, -.06)], .05, .02, 3), m('pink'), e, (0, 0, .60)); add(tube([(0, 0, .58), (.10, 0, .2), (-.08, 0, -.3), (0, 0, -.8)], .014), m('white'), e)
    elif n == 'gift': add(rb(.7, .55, .6, .08), m('#FFE2EA', .4), e, (0, 0, -.12)); add(rb(.78, .16, .68, .06), m('pink'), e, (0, 0, .46)); add(rb(.13, .57, .615, .02), m('gold', .3), e, (0, 0, -.12)); [add(tube([(0, -.1, .62), (s * .22, -.1, 1.0), (s * .52, -.1, .92), (s * .40, -.1, .68), (0, -.1, .62)], .07), m('gold', .3), e) for s in (-1, 1)]
    elif n == 'crown':
        o = lathe([(.62, -.2), (.68, .1), (.74, .42), (.70, .42), (.64, .1), (.58, -.2)], 60)
        for v in o.data.vertices:
            if v.co.z > .3: a = math.atan2(v.co.y, v.co.x); v.co.z += .30 * abs(math.cos(a * 2.5 + math.pi / 2 * 1.5)) ** 1.6
        add(o, m('gold', .2, .3, .6), e); [add(ball(.075), m(c, .1, .8), e, (.69 * math.sin(a), -.69 * math.cos(a), .06)) for a, c in ((-.9, 'blue'), (0, 'pink'), (.9, 'blue'))]
    elif n == 'trophy': add(lathe([(0, -.85), (.42, -.85), (.42, -.66), (.12, -.58), (.09, -.25), (.32, -.08), (.56, .30), (.60, .72), (.54, .72), (.48, .30), (0, .1)]), m('gold', .2, .3, .6), e); [add(tube([(s * .56, 0, .56), (s * .95, 0, .55), (s * .85, 0, .1), (s * .38, 0, .02)], .05), m('gold', .2, .3, .6), e) for s in (-1, 1)]; add(poly(star, .05, .02, 3), m('white'), e, (0, -.56, .36)).scale = (.2, 1, .2)
    elif n == 'mega': add(lathe([(.14, 0), (.18, .3), (.34, .75), (.62, 1.15), (.66, 1.18), (.58, 1.12), (.28, .72), (.1, .3)], ax='y'), m('white', .3), e, r=(0, 0, 180)); add(lathe([(0, -.28), (.17, -.28), (.2, 0), (.2, .12), (0, .12)], ax='y'), m('coral'), e, r=(0, 0, 180)); add(tube([(0, -.1, -.12), (0, -.05, -.35), (0, 0, -.6)], .09), m('coral'), e)
    elif n == 'shades': [add(rb(.33, .24, .03, .12), m('ink', .08, .9), e, (s * .52, 0, 0)) for s in (-1, 1)]; add(tube([(-.22, 0, .08), (0, -.01, .12), (.22, 0, .08)], .035), m('ink', .1), e); [add(rb(.05, .12, .034, .02), m('white', .3), e, (s * .52 - .12, -.002, .06), (0, 25, 0)) for s in (-1, 1)]
    elif n == 'popper': add(lathe([(0, -.7), (.06, -.7), (.34, .3), (.40, .34), (.30, .30)]), m('plum'), e); [add(lathe([(.10 + .32 * k, -.6 + k), (.14 + .32 * k, -.48 + k)]), m('gold'), e) for k in (.1, .42, .72)]
    elif n in ('O', 'X'): add(rb(.72, .72, .06, .20), m('white', .4), e); add(lathe([(.42 + .09 * math.cos(a), .06 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(17)]], ax='y'), m('pink'), e, (0, -.07, 0)) if n == 'O' else setattr(add(poly(cross, .15, .06), m('plum'), e, (0, -.06, 0)), 'scale', (.44, .44, .44)); add(tube([(0, 0, -.7), (0, 0, -1.1), (0, 0, -1.6)], .05), m('brown', .5), e)
    elif n == 'cloud': [add(ball(r), m('#B9BEDA', .9, 0), e, (x, 0, z)) for x, z, r in ((-.75, -.05, .38), (-.3, .18, .50), (.28, .22, .56), (.78, -.02, .40), (0, -.12, .48))]
    elif n == 'pillow':
        o = ball(1, .5, .32)
        for v in o.data.vertices: v.co.x = math.copysign(abs(v.co.x) ** .55, v.co.x); v.co.y = .62 * math.copysign(abs(v.co.y / .5) ** .6, v.co.y)
        add(o, m('sky', .8, 0), e)
    elif n == 'scarf': add(lathe([(.66 + .10 * math.cos(a), .10 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(17)]]), m('coral', .9, 0), e)
    elif n.startswith('bit:'): add(rb(.5, .28, .03, .05), m(n[4:], .4), e)
    elif n == 'plank': add(rb(1, .1, .1, .04), m('brown', .7), e)
    return e
COLS = ()
