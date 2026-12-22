"""SOXL 올인 마스코트 — 머스타드 반도체 칩 (2026-12-23 발행인 지시: 토스 속슬 아이콘 색 #E9A140 톤, 이전 검정 몸·파란 양말을 대체)
샌디스크 올인 USB 마스코트(usb_mascot.py)의 뼈대·표정·동작·조명을 그대로 쓰고 몸·팔 길이·양말만 바꾼다.
soxl.sh setup 이 mascot3d 를 mascot3d_chip 으로 복사하고 원본을 usb_base.py, 이 파일을 usb_mascot.py 로 둔다.
→ talk_render2.py 등 기존 스크립트가 'import usb_mascot as M' 그대로 칩을 그린다.
양말: SOCK_DROP=0(끌어올림)~1(발목까지 흘러내림). 오르면 0, 급락 이야기면 1. (빨강/초록 대신 쓰는 등락 표시)"""
import sys, os, math, bpy, bmesh
import usb_base as B
from mathutils import Vector, Euler

P = B.P
BW, BH, BD, CH = 0.70, 0.69, 0.19, 0.13       # 몸 반폭·반높이·반두께·모서리 깎기
CZ = 0.03                                      # 몸 중심 높이
B.FRONT = -(BD + 0.030)
B.EYE_X, B.EYE_Z = 0.255, 0.120 + CZ
B.MOUTH_Z, B.MOUTH_HW = -0.215 + CZ, 0.165
B.SHOULDER = (0.70, 0.0, -0.10)
MUSTARD = (0.80, 0.42, 0.05)                  # 화면에서 #E9A140 근처로 보이게 맞춘 값
DROP = float(os.environ.get('SOCK_DROP', 0))

def _link(name, me, m, pa, smooth=True):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m); ob.parent = pa; P[name] = ob
    return ob

def octa(w, h, c):
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]

def prism(name, w, h, c, y0, y1, m, pa, bevel=0.03, seg=5, hole=None, cz=CZ):
    """모서리 깎은 사각판(정면 -Y). hole=(w,h,c) 이면 액자처럼 가운데를 뚫음"""
    bm = bmesh.new(); out = octa(w, h, c); n = 8
    def ring(poly, y): return [bm.verts.new((x, y, z + cz)) for x, z in poly]
    of, ob_ = ring(out, y0), ring(out, y1)
    for i in range(n): bm.faces.new((of[i], of[(i + 1) % n], ob_[(i + 1) % n], ob_[i]))
    if hole:
        inn = octa(*hole); f2, b2 = ring(inn, y0), ring(inn, y1)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((f2[j], f2[i], b2[i], b2[j])); bm.faces.new((of[j], of[i], f2[i], f2[j])); bm.faces.new((ob_[i], ob_[j], b2[j], b2[i]))
    else:
        bm.faces.new(of[::-1]); bm.faces.new(ob_)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(name, me, m, pa)
    bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(30); bv.harden_normals = True
    return ob

def pin(name, sx, z, m, pa):
    """금색 걸윙 핀: 옆면에서 나와 살짝 내려앉는 S자"""
    path = [(0.0, 0.018), (0.055, 0.018), (0.085, 0.006), (0.105, -0.010), (0.135, -0.014), (0.20, -0.014)]
    t, hy = 0.034, 0.046; bm = bmesh.new(); rows = []
    for x, dz in path:
        rows.append([bm.verts.new((sx * (BW - 0.03 + x), y, z + dz + s * t)) for y, s in ((-hy, -1), (hy, -1), (hy, 1), (-hy, 1))])
    for a, b in zip(rows, rows[1:]):
        for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(name, me, m, pa)
    bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = 0.010; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40); bv.harden_normals = True
    return ob

def knit(name, color):
    m = bpy.data.materials.get(name)
    if m: return m
    m = B.mat(name, color, rough=0.92, spec=0.2); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = 0.35
    tc = nt.nodes.new('ShaderNodeTexCoord'); ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 90
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.01
    nt.links.new(tc.outputs['Object'], ns.inputs['Vector']); nt.links.new(ns.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def tube_knit(name, prof, cx, cy, m, pa, ribs=26, amp=0.030, nv=208, stitch=0.0):
    """세로 골지 뜨개 통. prof = [(z, 반지름)]"""
    vs, fs = [], []
    for k, (z, r) in enumerate(prof):
        for j in range(nv):
            a = 2 * math.pi * j / nv; rr = r * (1 + amp * abs(math.cos(ribs / 2 * a)) + stitch * math.sin(k * 1.9))
            vs.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
    for k in range(len(prof) - 1):
        for j in range(nv): fs.append((k * nv + j, k * nv + (j + 1) % nv, (k + 1) * nv + (j + 1) % nv, (k + 1) * nv + j))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    return _link(name, me, m, pa)

def sock(nm, sx, hip, blue, cream):
    x = sx * (B.HIP_X + 0.035); y = 0.0; zb = -1.10
    top = -0.80 - 0.16 * DROP; H = top - zb                       # 흘러내리면 짧고 더 쭈글쭈글
    N = 64; prof = []
    for i in range(N + 1):
        u = i / N; z = zb + H * u
        wr = (0.007 + 0.013 * DROP) * math.sin(u * (3.2 + 2.2 * DROP) * 2 * math.pi) * (1 - u) ** 0.4 * (1 if u < 0.62 else 0.25)
        prof.append((z, 0.108 + 0.016 * u + wr + (0.012 if u > 0.60 else 0) + 0.02 * DROP))
    prof += [(top + 0.012, 0.128 + 0.02 * DROP), (top + 0.010, 0.108), (top - 0.03, 0.095)]
    tube_knit(f'sockleg_{nm}', prof, x, y, blue, hip)
    for q, u0 in enumerate((0.70, 0.84)):                         # 크림색 줄 두 개
        z0 = zb + H * u0; h = 0.030 * (H / 0.30) ** 0.5; r = 0.128 + 0.016 * u0 + 0.02 * DROP
        tube_knit(f'sockband_{nm}{q}', [(z0, r - 0.004), (z0 + h * .15, r), (z0 + h * .5, r + 0.002), (z0 + h * .85, r), (z0 + h, r - 0.004)], x, y, cream, hip)
    # 발: 앞으로 둥글게 나온 뜨개 발
    f = B.superq_mesh(f'sole_{nm}', 0.132, 0.215, 0.092, e1=0.72, e2=0.85, nu=48, nv=112)
    for v in f.data.vertices:                                     # 가로 뜨개골
        k = 1 + 0.018 * abs(math.sin(v.co.y * 62)); v.co.x *= k; v.co.z *= k
        if v.co.z < -0.062: v.co.z = -0.062
    f.location = (x + sx * 0.012, y - 0.085, zb + 0.005); f.rotation_euler = (0, 0, math.radians(sx * 10))
    f.data.materials.append(blue); f.parent = hip; P[f'sole_{nm}'] = f

def build():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    P.clear(); M = B.materials()
    b = M['red'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.018, 0.105, 0.46, 1)     # 손목 밴드 코발트
    M['gold'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.93, 0.58, 0.18, 1)
    blue = knit('KnitBlue', (0.022, 0.105, 0.40)); cream = knit('KnitCream', (0.78, 0.68, 0.50))
    root = B.empty('root'); hip = B.empty('hip', (0, 0, 0), root); body = B.empty('body', (0, 0, 0), hip)
    # 몸: 두꺼운 칩 + 은색 테 + 얼굴판
    prism('body_mesh', BW, BH, CH, -BD, BD, M['body'], body, bevel=0.045, seg=6)
    prism('frame', BW - 0.055, BH - 0.055, CH - 0.02, -(BD + 0.016), -BD + 0.03, M['metal'], body, bevel=0.010, seg=3, hole=(BW - 0.10, BH - 0.10, CH - 0.035))
    prism('plate', BW - 0.112, BH - 0.112, CH - 0.045, -(BD + 0.028), -BD + 0.03, M['body'], body, bevel=0.018, seg=4)
    # 1번 핀 표시(왼쪽 위 오목한 점)
    B.sphere('dimple_rim', (-0.44, B.FRONT + 0.004, 0.455 + CZ), (0.052, 0.006, 0.052), M['ink'], pa=body)
    B.sphere('dimple', (-0.44, B.FRONT + 0.002, 0.455 + CZ), (0.044, 0.006, 0.044), M['body'], pa=body)
    for sx, nm in ((-1, 'L'), (1, 'R')):
        for k in range(4): pin(f'pin_{nm}{k}', sx, 0.50 - k * 0.145 + CZ, M['gold'], body)
    # 눈(원본 비율, 1.2배)
    q = 1.32
    for sx, nm in ((-1, 'L'), (1, 'R')):
        ex = sx * B.EYE_X
        e = B.empty(f'eye_{nm}', (ex, B.FRONT - 0.005, B.EYE_Z), body)
        B.sphere(f'eye_ink_{nm}', (0, 0.010, 0), (0.116 * q, 0.022, 0.144 * q), M['ink'], pa=e)
        B.sphere(f'eye_white_{nm}', (0, 0.002, 0), (0.107 * q, 0.019, 0.135 * q), M['white'], pa=e)
        lk = B.empty(f'look_{nm}', (sx * 0.012, 0, -0.012), e); lk.scale = (1.0, 0.6, 1.0)
        B.sphere(f'iris_ring_{nm}', (0, -0.030, 0), (0.072 * q, 0.014, 0.086 * q), M['iris_ring'], pa=lk)
        B.sphere(f'iris_{nm}', (0, -0.036, -0.004), (0.065 * q, 0.012, 0.078 * q), M['iris'], pa=lk)
        B.sphere(f'pupil_{nm}', (0, -0.043, 0.002), (0.042 * q, 0.008, 0.052 * q), M['pupil'], pa=lk)
        B.sphere(f'hi1_{nm}', (0.026, -0.052, 0.036), (0.0125, 0.0024, 0.0140), M['hi'], pa=lk)
        br = B.empty(f'brow_{nm}', (ex, B.FRONT - 0.004, B.EYE_Z + 0.205), body); br.scale = (1.05, 1, 1)
        B.tube_curve(f'brow_tube_{nm}', [(-sx * 0.080, 0, 0.012), (0, -0.004, 0.062), (sx * 0.088, 0, 0.026)], 0.0185, B.mat('Brow2', (0.045, 0.045, 0.050), rough=0.45), pa=br)
        for k in ('lid', 'lidlow', 'lash'): B.sphere(f'{k}_{nm}', (0, 0, 0), (0.001, 0.001, 0.001), M['ink'], pa=e)
        B.sphere(f'blush_{nm}', (ex + sx * 0.10, B.FRONT - 0.002, B.EYE_Z - 0.225), (0.066, 0.004, 0.036), B.mat('Blush', (0.55, 0.10, 0.12), rough=0.85), pa=body)
    M['mink'] = B.mat('MouthInk', (0.085, 0.085, 0.092), rough=0.5); M['brow2'] = B.mat('Brow2', (0.045, 0.045, 0.050), rough=0.45)
    mp = B.empty('mouth', (0, 0, B.MOUTH_Z), body)
    for n_, m_ in (('mouth_ink', 'mink'), ('mouth_cav', 'cavity'), ('teeth', 'teeth')): B.make_strip(n_, M[m_], B.FRONT, mp)
    B.sphere('tongue', (0, B.FRONT, 0), (0.05, 0.004, 0.03), M['tongue'], pa=mp); B.update_mouth(0.0)
    # 팔·손
    for sx, nm in ((-1, 'L'), (1, 'R')):
        B.empty(f'shoulder_{nm}', (sx * B.SHOULDER[0], B.SHOULDER[1], B.SHOULDER[2]), body)
        hand = B.empty(f'hand_{nm}', (sx * 0.9, -0.16, -0.36), body)
        B.tube_curve(f'arm_{nm}', [(0, 0, 0)] * 3, 0.064, M['glove'], pa=body)
        g = B.empty(f'glove_{nm}', (0, 0, 0), hand)
        B.sphere(f'palm_{nm}', (0, 0, 0), (0.108, 0.086, 0.096), M['glove'], pa=g)
        for k in range(3): B.sphere(f'finger_{nm}{k}', (sx * 0.02 + (k - 1) * 0.064, -0.050, -0.072), (0.041, 0.050, 0.058), M['glove'], pa=g)
        B.sphere(f'thumb_{nm}', (-sx * 0.088, -0.048, 0.008), (0.039, 0.043, 0.055), M['glove'], pa=g)
        cu = B.superq_mesh(f'cuff_{nm}', 0.092, 0.092, 0.034, e1=0.55, e2=1.0, nu=20, nv=40); cu.location = (0, 0, 0.100)
        cu.data.materials.append(M['red']); cu.parent = g; P[f'cuff_{nm}'] = cu
    for sx, nm in ((-1, 'L'), (1, 'R')):
        B.tube_curve(f'leg_{nm}', [(sx * B.HIP_X, 0.0, -0.60), (sx * (B.HIP_X + 0.02), 0.0, -0.84), (sx * (B.HIP_X + 0.035), 0.0, -1.06)], 0.078, M['glove'], pa=hip)
        sock(nm, sx, hip, blue, cream)
    root.location = (0, 0, 1.16); B.lights(); B.world(); B.pose()
    return P

REACH = 0.93                                   # 칩은 옆으로 넓어서 손을 더 바깥에 둔다
def _arm(nm, sx, off):
    sh = P[f'shoulder_{nm}']; hd = P[f'hand_{nm}']
    ox = off[0] * (1.25 if off[0] < 0 else 0.75)                  # 몸 안쪽 동작은 더 깊게, 바깥 동작은 화면 밖으로 안 나가게
    hd.location = (sx * (REACH + ox), -0.19 + min(0, off[1]) * 1.15 - (0.10 if ox < -0.1 else 0), -0.38 + off[2] * 1.02)
    S = Vector(sh.location); H = Vector(hd.location); mid = (S + H) / 2 + Vector((sx * 0.09, -0.02, -0.02))
    end = H + (S - H).normalized() * 0.07
    for p, q in zip(P[f'arm_{nm}'].data.splines[0].points, (S + Vector((-sx * 0.05, 0, 0)), mid, end)): p.co = (*q, 1)
    tw = off[3] if len(off) > 3 else 0.0
    H0 = Vector((sx * REACH, -0.19, -0.38)); d0 = (S - H0).normalized(); d = (S - H).normalized()
    R0 = Euler((0.0, math.radians(sx * -18), math.radians(sx * -25 + tw))).to_quaternion()
    hd.rotation_mode = 'QUATERNION'; hd.rotation_quaternion = d0.rotation_difference(d) @ R0

_v4 = B.stage_light_v4
def stage_light_v4(scene='neutral'):
    """원본 조명 + 칩 색 보정(확정 디자인: 짙은 무광 블랙·코발트·진한 금색)"""
    _v4(scene)
    def col(n, c, **k):
        b = bpy.data.materials[n].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1)
        for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    col('Charcoal', MUSTARD, Roughness=0.55, Coat_Weight=0.06)             # 몸
    col('Glove', (0.0125, 0.0115, 0.0110), Roughness=0.55)                  # 팔다리
    col('RedPlastic', (0.80, 0.70, 0.50), Roughness=0.45, Coat_Weight=0.10) # 손목 밴드 크림
    col('Silver', (0.016, 0.014, 0.013), Metallic=0.0, Roughness=0.40)      # 얼굴 테
    col('Gold', (0.016, 0.014, 0.013), Metallic=0.0, Roughness=0.36)        # 핀
    col('EyeWhite', (0.86, 0.84, 0.78)); col('Iris', (0.062, 0.022, 0.008)); col('MouthCavity', (0.05, 0.004, 0.006)); col('Tongue', (0.62, 0.13, 0.14))
    col('Brow2', (0.014, 0.012, 0.011)); col('MouthInk', (0.014, 0.012, 0.011))
    col('KnitBlue', (0.80, 0.70, 0.50)); col('KnitCream', (0.016, 0.014, 0.013))   # 양말: 크림 바탕에 검정 줄
_pose = B.pose
def pose(**k):
    k['blush'] = 0; k['brow_tilt'] = -1.5 * k.get('brow_tilt', 0); _pose(**k)      # 눈썹 안쪽이 올라가야 걱정하는 얼굴
    P['mouth_cav'].hide_render = k.get('open', 0) < 0.05                 # 확정 디자인엔 볼터치 없음
_setup = B.setup_render
def setup_render(*a, **k):
    _setup(*a, **k)
    v = bpy.context.scene.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = float(os.environ.get('CHIP_EXP', -0.72))   # AgX 는 머스타드가 살구색으로 바래서 Standard
B.build = build; B._arm = _arm; B.stage_light_v4 = stage_light_v4; B.pose = pose; B.setup_render = setup_render
os.environ.setdefault('HOST_LENS', '78'); os.environ.setdefault('HOST_TZ', '1.52')
sys.modules[__name__] = B
