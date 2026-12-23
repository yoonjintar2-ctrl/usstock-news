import sys, os, math
os.environ['SOCK_DROP']=os.environ.get('SOCK_DROP','0')
sys.path.insert(0,'/home/claude/mascot3d_cute')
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
BLUE=mat('set',(0.93,0.235,0.385),.85); CREAM=mat('cream',(0.93,0.88,0.90),.38,.15); INK=mat('ink2',(0.015,0.013,0.012),.4,.2)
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
FNT=bpy.data.fonts.load('/home/claude/usstock-news/assets/fonts/Pretendard-Black.otf')
def glyph(ch,x0,w):
    c=bpy.data.curves.new(ch,'FONT'); c.body=ch; c.font=FNT; c.size=1; c.resolution_u=24; c.extrude=.1; o=bpy.data.objects.new(ch,c); S.collection.objects.link(o); bpy.context.view_layer.update()
    b=o.bound_box; X0=min(p[0] for p in b);X1=max(p[0] for p in b);Y0=min(p[1] for p in b);Y1=max(p[1] for p in b)
    k=(H-.09)/(Y1-Y0); kx=(w-.09)/(X1-X0); c.size=k; c.extrude=D/2-.045; c.bevel_depth=.045; c.bevel_resolution=5; c.materials.append(CREAM)
    o.scale=(kx/k,1,1); o.rotation_euler=(math.pi/2,0,0); o.location=(x0+.045-X0*kx,0,.045-Y0*k); return o

def coin3(n,loc,r,th,rot=(math.pi/2,0,0),sym=True):
    e=bpy.data.objects.new(n,None); S.collection.objects.link(e); e.location=loc; e.rotation_euler=rot
    G1=mat('gA',(0.95,0.52,0.05),.30,.3); G2=mat('gB',(0.86,0.36,0.02),.36,.2)
    for m in (G1,G2): m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.45
    def cyl(nm,rr,h,m,bv):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=128,radius1=rr,radius2=rr,depth=h); me=bpy.data.meshes.new(nm); bm.to_mesh(me); o=link(nm,me,m,bv,5); o.parent=e; return o
    cyl(n+'a',r,th,G1,.035); cyl(n+'b',r*.78,th+.012,G2,.012)
    if sym:
        for sg in (1,):
            t=bpy.data.curves.new(n+'t','FONT'); t.body='₩'; t.font=FNT; t.size=r*1.25; t.extrude=.02; t.bevel_depth=.012; t.align_x='CENTER'; t.align_y='CENTER'; t.materials.append(G1)
            o=bpy.data.objects.new(n+'t',t); S.collection.objects.link(o); o.parent=e; o.location=(0,-.02*r,th/2+.02)
    return e

x=-4.98
glyph('1',x,1.02); x+=1.02+.16
R0=H/2
for q in range(2): coin3(f'O{q}',(x+R0,0,R0),R0,D); x+=2*R0+.12
x+=.10; glyph('만',x,1.95); x+=1.95
M.P['root'].location=(x+1.03,-.25,.69*1.12); k=1.12; M.P['root'].scale=(k,k,k)
print('right',x+2.3)
coin3('c1',(-6.75,-.2,.60),.60,.20,rot=(math.pi/2,0,math.radians(-24)))
for i in range(4): coin3(f'st{i}',(6.75+.05*(i%2),.0,.11+.215*i),.70,.20,rot=(0,0,i*.4),sym=i==3)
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
area((6,-9,5),(1,0,1),6,200,(.9,.95,1)); area((x+3.2,-4.5,2.6),(x+1.2,0,1.2),1.8,45,(1,.97,.96))
w=bpy.data.worlds[0]; S.world=w; w.use_nodes=True
bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]
for l in list(bg.inputs['Color'].links): w.node_tree.links.remove(l)
bg.inputs['Color'].default_value=(.85,.93,1,1); bg.inputs['Strength'].default_value=.22
c=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',c); S.collection.objects.link(cam); S.camera=cam
dist=34; c.sensor_width=36; c.lens=36*dist/16.9; el=math.radians(9); tgt=Vector((0,0,1.12))
cam.location=tgt+Vector((-2.6,-dist*math.cos(el),dist*math.sin(el))); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
S.render.film_transparent=False; S.render.resolution_x=2560; S.render.resolution_y=1440; S.render.resolution_percentage=pct
if len(sys.argv)>4: 
    S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_y=.33; S.render.border_max_y=.67
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=float(os.environ.get('EXP','-.62')); S.cycles.samples=spp; S.render.filepath=out; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
bpy.ops.render.render(write_still=True)
