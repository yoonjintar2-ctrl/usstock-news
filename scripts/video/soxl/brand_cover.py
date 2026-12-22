import sys, os, math
os.environ['SOCK_DROP']=os.environ.get('SOCK_DROP','0')
sys.path.insert(0,'/home/claude/mascot3d_chip')
import bpy, bmesh, usb_mascot as M, gestures as G
from mathutils import Vector
out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
M.build(); M.setup_render('host',600,spp); M.stage_light_v4('neutral')
L,R,ex=G.gest('wave',0.85,1)
M.pose(open=0.55,smile=1.15,brow=.35,look=(-.1,.05),lean=-3,yaw=-6,arm_l=tuple(L),arm_r=tuple(R))
S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA') or (o not in list(M.P.values())): bpy.data.objects.remove(o,do_unlink=True)
def mat(n,c,r=.5,coat=0,sheen=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=coat; return m
BLUE=mat('set',(0.80,0.415,0.048),.85); CREAM=mat('cream',(0.90,0.90,0.86),.38,.15); INK=mat('ink2',(0.015,0.013,0.012),.4,.2)
COB=mat('cob',(0.78,0.295,0.026),.4,.2); GOLD=bpy.data.materials['Gold']
def add(ob,m): ob.data.materials.append(m); return ob
def link(n,me,m,bev=0,seg=5):
    ob=bpy.data.objects.new(n,me); S.collection.objects.link(ob); me.materials.append(m)
    if bev:
        b=ob.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(35); b.harden_normals=True
        for p in me.polygons: p.use_smooth=True
    return ob
def poly(n,pts,y0,y1,m,bev=.05):
    bm=bmesh.new(); a=[bm.verts.new((x,y0,z)) for x,z in pts]; b=[bm.verts.new((x,y1,z)) for x,z in pts]; k=len(pts)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(k): bm.faces.new((a[i],b[i],b[(i+1)%k],a[(i+1)%k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); return link(n,me,m,bev)
def curve(n,pts,w,dep,m):
    """굵은 획: 중심선을 두께 w 로 밀어 만든 글자"""
    a=[];b=[]
    for i,p in enumerate(pts):
        q=pts[max(0,i-1)]; r=pts[min(len(pts)-1,i+1)]; d=Vector((r[0]-q[0],r[1]-q[1])).normalized(); nx,nz=-d.y,d.x
        a.append((p[0]+nx*w/2,p[1]+nz*w/2)); b.append((p[0]-nx*w/2,p[1]-nz*w/2))
    bm=bmesh.new(); N=len(pts); V=[[bm.verts.new((*[P[i][0]],y,P[i][1])) for P,y in ((a,-dep/2),(b,-dep/2),(b,dep/2),(a,dep/2))] for i in range(N)]
    for i in range(N-1):
        for j in range(4): bm.faces.new((V[i][j],V[i][(j+1)%4],V[i+1][(j+1)%4],V[i+1][j]))
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); return link(n,me,m,.05)
H=2.3; W=.56; D=.62
x=-4.46
# S: 원호 두 개
def Sshape(x0,w):
    r=(H-W)/4; cx=x0+w/2; hw=(w-W)/2-r; P=[]
    def arc(cx,cz,a0,a1,n=26): 
        for i in range(n+1):
            a=math.radians(a0+(a1-a0)*i/n); P.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    zt=H-W/2-r; zb=W/2+r
    arc(cx+hw,zt,8,90); arc(cx-hw,zt,90,270); arc(cx+hw,zb,90,-90); arc(cx-hw,zb,-90,-172)
    Q=[P[0]]
    for p in P[1:]:
        if (Vector(p)-Vector(Q[-1])).length>.012: Q.append(p)
    return curve('S',Q,W,D,CREAM)
FNT=bpy.data.fonts.load('/home/claude/usstock-news/assets/fonts/Pretendard-Black.otf')
def glyph(ch,x0,w):
    c=bpy.data.curves.new(ch,'FONT'); c.body=ch; c.font=FNT; c.size=1; c.resolution_u=24; c.extrude=.1; o=bpy.data.objects.new(ch,c); S.collection.objects.link(o); bpy.context.view_layer.update()
    b=o.bound_box; X0=min(p[0] for p in b);X1=max(p[0] for p in b);Y0=min(p[1] for p in b);Y1=max(p[1] for p in b)
    k=(H-.09)/(Y1-Y0); kx=(w-.09)/(X1-X0); c.size=k; c.extrude=D/2-.045; c.bevel_depth=.045; c.bevel_resolution=5; c.materials.append(CREAM)
    o.scale=(kx/k,1,1); o.rotation_euler=(math.pi/2,0,0); o.location=(x0+.045-X0*kx,0,.045-Y0*k); return o
glyph('S',x,1.86); x+=1.86+.13
def chip(n,loc,rad,thick,rot=(math.pi/2,0,0),hole=True,spin=0):
    """포커칩: 테두리 12조각(크림/검정) + 크림 면 + 가운데 코발트"""
    e=bpy.data.objects.new(n,None); S.collection.objects.link(e); e.location=loc; e.rotation_euler=rot
    def ring(nm,r0,r1,a0,a1,h,m,bev=.02,k=14):
        bm=bmesh.new(); V=[]
        for i in range(k+1):
            a=a0+(a1-a0)*i/k; V.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in ((r0,-h/2),(r1,-h/2),(r1,h/2),(r0,h/2))])
        full=abs(a1-a0-2*math.pi)<1e-6
        for i in range(k):
            for j in range(4): bm.faces.new((V[i][j],V[i][(j+1)%4],V[i+1][(j+1)%4],V[i+1][j]))
        if not full: bm.faces.new(V[0]); bm.faces.new(V[-1])
        else: bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(nm); bm.to_mesh(me); o=link(nm,me,m,bev,4); o.parent=e
    t=2*math.pi
    for i in range(12): ring(f'{n}w{i}',rad*.66,rad,spin+t*i/12,spin+t*(i+1)/12,thick,INK if i%2 else CREAM,.022)
    ring(n+'r',rad*(.44 if hole else .0005),rad*.67,0,t,thick*.86,CREAM,.03,96)
    if hole is None: pass
    return e
R0=H/2; chip('O',(x+R0,0,R0),R0,D,spin=math.radians(15)); x+=2*R0+.14
def X(x0,w):
    s=W*1.22; m=x0+w/2; c=H/2; g=s*.5; v=s*H/(w-s)*.5
    pts=[(x0,0),(x0+s,0),(m,c-v),(x0+w-s,0),(x0+w,0),(m+g,c),(x0+w,H),(x0+w-s,H),(m,c+v),(x0+s,H),(x0,H),(m-g,c)]
    return poly('X',pts,-D/2,D/2,CREAM)
glyph('X',x,2.12); x+=2.12+.15
LF=.44; LW=2.36
poly('L',[(x,0),(x+LW,0),(x+LW,LF),(x+W,LF),(x+W,H),(x,H)],-.37,.33,CREAM); print('right',x+LW)
root=M.P['root']; k=.86; root.scale=(k,k,k); root.location=(x+W+.92,-.02,LF+1.165*k)
# 옆 칩들(데스크톱·TV에서만 보임)
chip('c1',(-6.05,-.25,.62),.62,.20,rot=(math.pi/2,0,math.radians(-24)),hole=False,spin=.2)
for i in range(3): chip(f'st{i}',(6.15+.05*(i%2),.0,.12+.235*i),.74,.22,rot=(0,0,i*.4),hole=False)
# 무대: 바닥→벽 이어진 세트
bm=bmesh.new(); prof=[(-30,0),(.9,0)]+[(.9+.9*math.sin(a),.9-.9*math.cos(a)) for a in [math.pi/2*i/24 for i in range(1,25)]]+[(1.8,40)]
V=[[bm.verts.new((sx,y,z)) for sx in (-60,60)] for y,z in prof]
for a,b in zip(V,V[1:]): bm.faces.new((a[0],a[1],b[1],b[0]))
me=bpy.data.meshes.new('set'); bm.to_mesh(me); o=link('set',me,BLUE)
for p in me.polygons: p.use_smooth=True
# 빛: 단단한 해 + 넓은 하늘
def sun(e,rot,ang,c=(1,1,1)):
    l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=math.radians(ang); l.color=c; o=bpy.data.objects.new('sun',l); S.collection.objects.link(o)
    o.rotation_euler=(Vector(rot)).to_track_quat('-Z','Y').to_euler()
sun(5.6,(.90,.62,-.62),.9,(1,.98,.95))
def area(loc,to,size,e,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
area((6,-9,5),(1,0,1),6,200,(.9,.95,1)); area((x+3.4,-3.5,2.6),(x+1.4,0,1.2),1.6,75,(1,.96,.9))
w=bpy.data.worlds[0]; S.world=w; w.use_nodes=True
bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]
for l in list(bg.inputs['Color'].links): w.node_tree.links.remove(l)
bg.inputs['Color'].default_value=(.85,.93,1,1); bg.inputs['Strength'].default_value=.22
c=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',c); S.collection.objects.link(cam); S.camera=cam
dist=34; c.sensor_width=36; c.lens=36*dist/16.1; el=math.radians(9); tgt=Vector((0,0,1.12))
cam.location=tgt+Vector((-2.6,-dist*math.cos(el),dist*math.sin(el))); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
S.render.film_transparent=False; S.render.resolution_x=2560; S.render.resolution_y=1440; S.render.resolution_percentage=pct
if len(sys.argv)>4: 
    S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_y=.33; S.render.border_max_y=.67
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=float(os.environ.get('EXP','-.62')); S.cycles.samples=spp; S.render.filepath=out; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
bpy.ops.render.render(write_still=True)
