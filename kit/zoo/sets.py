"""이야기 무대(배경) — python3 sets.py 이름 폭 표본 출력.jpg   이름: hall(밤 복도) room(밤 안방) living(아침 거실)
단위 m. 카메라 높이 .85, 지평선은 화면 62%. 캐릭터 발은 y .95 근처, 키 1150px 가 앞쪽 2.6m 에 선 1.6m 사람과 맞는다"""
import sys
from zoo import *
from props3d import box
def nm(m): return m.node_tree
def wood(name,a,b,sc=1.,rough=.38,plank=None,up=False):
    m=mat(name,a,rough,coat=.25);n=nm(m);tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9*sc,9*sc,.7*sc) if up else (9*sc,.9*sc,9*sc);t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=3.2;t.inputs['Detail'].default_value=8;t.inputs['Distortion'].default_value=1.4
    r=n.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.33;r.color_ramp.elements[0].color=(*b,1);r.color_ramp.elements[1].position=.68;r.color_ramp.elements[1].color=(*a,1);n.links.new(tc.outputs['Object'],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0]);n.links.new(t.outputs[0],r.inputs[0]);out=r.outputs[0]
    if plank:
        br=n.nodes.new('ShaderNodeTexBrick');br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.72,.72,.72,1);br.inputs['Mortar'].default_value=(.18,.15,.12,1);br.inputs['Scale'].default_value=1;br.inputs['Mortar Size'].default_value=.003;br.inputs['Brick Width'].default_value=1.3;br.inputs['Row Height'].default_value=plank;m2=n.nodes.new('ShaderNodeMapping');m2.inputs['Rotation'].default_value=(0,0,math.pi/2);n.links.new(tc.outputs['Object'],m2.inputs[0]);n.links.new(m2.outputs[0],br.inputs[0])
        mx=n.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;n.links.new(out,mx.inputs[6]);n.links.new(br.outputs[0],mx.inputs[7]);out=mx.outputs[2]
    n.links.new(out,n.nodes['Principled BSDF'].inputs['Base Color']);return m
def paper(name,a,b,kind='flower'):
    """벽지: 은은한 세로줄 + 작은 꽃 무늬"""
    N=1024;im=np.zeros((N,N,3))+np.array(a);x=np.arange(N);im+=(.5+.5*np.sign(np.sin(x/N*2*np.pi*8)))[None,:,None]*(np.array(b)-np.array(a))*.35
    yy,xx=np.mgrid[0:N,0:N]
    if kind=='flower':
        for i in range(8):
            for j in range(8):
                cx,cy=(i+.5)*N/8,((j+.5*(i%2))%8+.25)*N/8;d=np.hypot((xx-cx+N/2)%N-N/2,(yy-cy+N/2)%N-N/2);th=np.arctan2(yy-cy,xx-cx);f=1/(1+np.exp((d-15*(1+.35*np.cos(5*th)))/1.6));im+=f[...,None]*(np.array(b)-np.array(a))*.9;im+=(1/(1+np.exp((d-4.5)/1.2)))[...,None]*(np.array(a)*.6-im)*.5
    px=np.ones((N,N,4),'f');px[...,:3]=np.clip(im,0,1);g=bpy.data.images.new(name,N,N,float_buffer=True);g.colorspace_settings.name='Non-Color';g.pixels.foreach_set(px.ravel())
    m=mat(name,a,.85);n=nm(m);t=n.nodes.new('ShaderNodeTexImage');t.image=g;tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.pi/2,0,0);mp.inputs['Scale'].default_value=(.8,.8,.8);n.links.new(tc.outputs['Object'],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0]);n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color']);return m
def B(w,d,h,loc,m,r=.008,rot=None):
    me=box(w,d,h,min(r,w*.45,d*.45,h*.45),3);o=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(o);me.materials.append(m);o.location=loc
    if rot: o.rotation_euler=rot
    for p in me.polygons: p.use_smooth=True
    return o
def light(loc,tgt,e,size,col,kind='AREA'):
    l=bpy.data.lights.new('l',kind);l.energy=e;l.color=col
    if kind=='AREA': l.size=size
    elif kind=='POINT': l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc
    if tgt is not None: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cloth_grid(x0,x1,y0,y1,fn,m,n=160):
    u=np.linspace(0,1,n);X,Y=np.meshgrid(x0+(x1-x0)*u,y0+(y1-y0)*u,indexing='ij');P=np.stack([X.ravel(),Y.ravel(),np.zeros(n*n)],1);P=fn(P);return add_mesh('cloth',P,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],m)
def cushion(w,d,h,loc,m,rot=(0,0,0)):
    p=lambda P:((np.abs(P[:,0]/(w/2))**3.2+np.abs(P[:,1]/(d/2))**3.2)**(1/3.2)+np.abs(P[:,2]/(h/2*(1.02-.55*np.clip((np.abs(P[:,0]/(w/2))**3+np.abs(P[:,1]/(d/2))**3),0,1))))**2-1)*min(w,d,h)*.35
    v,f=mesh_sdf(p,(-w*.6,-d*.6,-h*.7),(w*.6,d*.6,h*.7),min(w,d,h)/14);v=v+.012*noise(v*6,1.2,5)[:,None]*np.array([.3,.3,1]);o=add_mesh('cushion',v,f,m);o.location=loc;o.rotation_euler=rot;return o
def frame(x,z,w,h,y,m,seed=0):
    B(w,.03,h,(x,y,z),m,.008);r=np.random.default_rng(seed);N=128;yy,xx=np.mgrid[0:N,0:N]/N;im=np.zeros((N,N,3))+np.array([.55,.62,.60]);hz=.42+.1*np.sin(xx*5+seed)+.05*np.sin(xx*13)
    im[yy<hz]=[.16,.24,.17];h2=.28+.07*np.sin(xx*4+2+seed);im[yy<h2]=[.08,.13,.09];d=np.hypot(xx-.7,yy-.74);im[d<.08]=[.85,.60,.35]
    px=np.ones((N,N,4),'f');px[...,:3]=im;g=bpy.data.images.new('pic',N,N,float_buffer=True);g.pixels.foreach_set(px.ravel());pm=mat('그림',(.5,.5,.5),.5,coat=.4);n=nm(pm);t=n.nodes.new('ShaderNodeTexImage');t.image=g;n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
    v=np.array([(-w/2+.045,0,-h/2+.045),(w/2-.045,0,-h/2+.045),(w/2-.045,0,h/2-.045),(-w/2+.045,0,h/2-.045)],float);o=add_mesh('pic',v,[(0,1,2,3)],pm,smooth=False);o.location=(x,y-.018,z);uv=o.data.uv_layers.new();[setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
def plant(x,y,z,s=1.,seed=1):
    r=np.random.default_rng(seed);v,f=lathe([(.001,0),(.10,0),(.13,.05),(.15,.22),(.155,.24),(.135,.24),(.13,.20),(.001,.19)],48);o=add_mesh('pot',v*s,f,mat('화분',(.62,.58,.50),.4,coat=.3));o.location=(x,y,z);g=mat('잎',(.035,.13,.035),.4,coat=.25,sss=.05)
    for i in range(17):
        a=r.uniform(0,6.28);L=r.uniform(.35,.72)*s;t=np.linspace(0,1,14);sp=r.uniform(.18,.5);c=np.c_[np.cos(a)*sp*t**1.3*L,np.sin(a)*sp*t**1.3*L,t*L-.55*sp*t**2.4*L];w=.050*s*np.sin(np.pi*np.clip(t*.92+.06,0,1))**.8;sd=np.array([-np.sin(a),np.cos(a),0]);V=np.concatenate([c+sd*w[:,None],c+np.array([0,0,-.012*s]),c-sd*w[:,None]]);F=[]
        for k in range(13): F+=[(k,k+1,k+15,k+14),(k+14,k+15,k+29,k+28)]
        o=add_mesh('leaf',V,F,g);o.location=(x,y,z+.2*s)
def curtain(x0,x1,z0,z1,y,m,k=9,seed=0):
    n=220;u=np.linspace(0,1,n);z=np.linspace(0,1,40);X=x0+(x1-x0)*u;Yw=.035*np.sin(u*k*2*np.pi+.8*np.sin(u*9+seed))+.01*np.sin(u*k*5.3);U,Z=np.meshgrid(np.arange(n),z,indexing='ij');P=np.stack([X[U]+.01*np.sin(Z*4+U*.2),y+Yw[U]*(.6+.4*Z)*1.0,z1+(z0-z1)*Z],-1).reshape(-1,3);add_mesh('cur',P,[(i*40+j,(i+1)*40+j,(i+1)*40+j+1,i*40+j+1) for i in range(n-1) for j in range(39)],m)
def window(x,z,w,h,y,fm,sky,e):
    sm=mat('하늘',sky,.9,emit=e);v=np.array([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],float);o=add_mesh('sky',v,[(0,1,2,3)],sm,smooth=False);o.location=(x,y+.02,z)
    for a,b,c,d in ((0,h/2,w+.12,.07),(0,-h/2,w+.16,.08),(-w/2,0,.07,h),(w/2,0,.07,h),(0,0,.045,h),(0,h*.12,w,.035)): B(c,.07,d,(x+a,y-.02,z+b),fm,.01)
def shell(wall,floor,base,W=5.4,Dp=1.9,H=2.6):
    B(W,.1,H,(0,Dp+.05,H/2),wall,.001);B(.1,6,H,(-W/2,Dp-3,H/2),wall,.001);B(.1,6,H,(W/2,Dp-3,H/2),wall,.001);B(W,7,.06,(0,Dp-3.4,-.03),floor,.001);B(W,7,.06,(0,Dp-3.4,H+.03),mat('천장',(.72,.69,.63),.9),.001)
    B(W,.03,.11,(0,Dp-.015,.055),base,.006);B(W,.05,.06,(0,Dp-.02,H-.04),base,.01)
def cam(w,spp,dof=2.6):
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.max_bounces=7;c.diffuse_bounces=4;c.sample_clamp_indirect=3
    sc.render.resolution_x=w;sc.render.resolution_y=w*16//9;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=.0
    ca=bpy.data.cameras.new('c');ca.sensor_fit='VERTICAL';ca.sensor_height=36;ca.lens=35;ca.shift_y=.12*1.0;ca.dof.use_dof=True;ca.dof.focus_distance=dof;ca.dof.aperture_fstop=1.1;o=bpy.data.objects.new('c',ca);bpy.context.collection.objects.link(o);o.location=(0,-2.6,.85);o.rotation_euler=(math.pi/2,0,0);sc.camera=o
WD=lambda:wood('원목',(.36,.17,.065),(.17,.070,.024));DK=lambda:wood('짙은나무',(.14,.055,.022),(.055,.020,.009))
def hall():
    """밤 복도: 가운데 살짝 열린 방문 틈으로 노란 불빛"""
    wl=paper('벽지',(.36,.33,.27),(.50,.44,.34));bs=WD();y=1.9;shell(wl,wood('마루',(.33,.155,.06),(.18,.075,.028),1,.28,.16),bs)
    dw,dh=.92,2.04;x=.10;glow=mat('불빛',(1,.60,.24),.9,emit=7);v=np.array([(-dw/2,0,0),(dw/2,0,0),(dw/2,0,dh),(-dw/2,0,dh)],float);o=add_mesh('glow',v,[(0,1,2,3)],glow,smooth=False);o.location=(x,y-.012,0)
    for a,w,h,z in ((-dw/2-.05,.11,dh+.1,dh/2),(dw/2+.05,.11,dh+.1,dh/2),(0,dw+.21,.11,dh+.05)): B(w,.09,h,(x+a,y-.03,z),bs,.012)
    e=empty('door',(x+dw/2,y-.05,0));dm=wood('문',(.42,.205,.085),(.27,.12,.045),.9,.42,up=True);ops=[]
    def D(w,d,h,loc,m=dm,r=.008): o=B(w,d,h,loc,m,r);o.parent=e;return o
    D(dw,.045,dh,(-dw/2,0,dh/2))
    for z,h in ((1.48,.78),(.55,.78)): D(.64,.045,h+.04,(-dw/2,-.020,z),dm,.02);D(.54,.05,h-.06,(-dw/2,-.026,z),bs,.022);D(.46,.05,h-.14,(-dw/2,-.034,z),dm,.022)
    br=mat('손잡이',(.55,.36,.12),.25,metal=1);D(.05,.03,.17,(-dw+.075,-.035,1.0),br,.01);v,f=tube(bez([(0,0,0),(0,-.05,0),(.02,-.06,0),(.12,-.055,0)],20),np.full(20,.011),12);h=add_mesh('hd',v,f,br,parent=e);h.location=(-dw+.075,-.04,1.02)
    e.rotation_euler=(0,0,.24)
    fr=DK();frame(-1.02,1.62,.44,.34,y-.02,fr,1);frame(1.18,1.66,.36,.46,y-.02,fr,4)
    t=WD();B(.80,.34,.04,(-1.25,1.68,.74),t);[B(.045,.045,.72,(-1.25+a,1.68+b,.36),t) for a in (-.36,.36) for b in (-.13,.13)];B(.74,.30,.14,(-1.25,1.69,.645),t);plant(-1.36,1.66,.76,.62,3)
    v,f=lathe([(.001,0),(.05,0),(.075,.05),(.08,.13),(.045,.20),(.03,.26),(.042,.29),(.036,.29),(.001,.25)],48);o=add_mesh('vase',v,f,mat('청자',(.20,.34,.28),.15,coat=.9));o.location=(-1.02,1.64,.76)
    light((x-.32,y-.10,1.0),(x-.55,-1.2,.2),42,.35,(1,.58,.24));light((x-.36,y-.25,.5),(x-.8,-.5,0),14,.2,(1,.58,.24))
    light((-1.8,-2.2,2.45),(0,1.2,.8),62,1.6,(.38,.52,1));light((2.0,-1.0,2.3),(.6,1.9,1.4),26,1.,(.45,.58,1));light((0,-2.4,1.6),(0,1.9,1.2),16,2.,(.55,.62,.95))
def room():
    """밤 안방: 침대, 스탠드, 달빛 창"""
    wl=paper('벽지2',(.40,.33,.255),(.54,.42,.30));bs=WD();y=1.9;shell(wl,wood('마루',(.33,.155,.06),(.18,.075,.028),1,.28,.16),bs)
    window(-.92,1.72,.95,1.05,y-.03,bs,(.05,.09,.22),1.3);mo=mat('달',(1,.93,.72),.9,emit=6);v,f=lathe([(.001,0),(.085,0)],48);o=add_mesh('moon',v,f,mo);o.rotation_euler=(math.pi/2,0,0);o.location=(-1.06,y-.02,1.98)
    cm=mat('커튼',(.42,.17,.12),.85,sheen=.5,bump=[('noise',120,.3,.004)]);curtain(-1.72,-1.36,.35,2.42,y-.13,cm,3.5);curtain(-.50,-.20,.35,2.42,y-.13,cm,3.2,2);v,f=tube(np.array([(-2.0,y-.13,2.44),(-.2,y-.13,2.44)]),np.full(2,.018),16);add_mesh('rod',v,f,mat('봉',(.45,.30,.12),.3,metal=1))
    hb=DK();bx=.95;B(1.75,.09,1.12,(bx,1.82,.56),hb,.03);B(1.55,.03,.42,(bx,1.765,.82),mat('쿠션머리',(.40,.27,.17),.8,sheen=.4),.014);B(1.62,1.62,.26,(bx,1.02,.22),hb,.02);B(1.58,1.56,.22,(bx,1.02,.44),mat('매트',(.75,.71,.64),.85),.06)
    pm=mat('베개',(.80,.75,.66),.85,sheen=.4,bump=[('noise',70,.3,.004)]);cushion(.66,.42,.22,(bx-.40,1.52,.66),pm,(.45,0,.05));cushion(.66,.42,.22,(bx+.40,1.53,.66),pm,(.45,0,-.04))
    qm=paper('이불',(.50,.115,.10),(.78,.50,.30));qm.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.4
    for nd in qm.node_tree.nodes:
        if nd.type=='MAPPING': nd.inputs['Rotation'].default_value=(0,0,0);nd.inputs['Scale'].default_value=(2.0,2.0,2.0)
    def q(P):
        dx=np.clip(np.abs(P[:,0]-bx)-.84,0,1);z=.60+.030*noise(P*2.2,1.6,3)+.028*noise(P*5,1.4,8);z+=.10*np.exp(-((P[:,1]-1.20)/.09)**2);x=bx+np.sign(P[:,0]-bx)*np.minimum(np.abs(P[:,0]-bx),.84+.10*np.tanh(dx*6));z=z-dx*1.0;x+=.03*np.sin(P[:,1]*16+3*noise(P*1.5,1,4))*np.clip(dx*5,0,1)*np.sign(P[:,0]-bx);fy=np.clip(.12-P[:,1],0,1);y_=np.maximum(P[:,1],.09)-(.05+.035*np.sin(P[:,0]*15+2*noise(P*1.5,1,6)))*np.clip(fy*4,0,1);return np.stack([x,y_,z-fy*1.0],1)
    cloth_grid(bx-1.25,bx+1.25,-.30,1.28,q,qm,220)
    t=WD();B(.46,.40,.46,(-.28,1.66,.25),t,.012);[B(.38,.02,.15,(-.28,1.452,z),t,.01) for z in (.36,.16)];[B(.09,.02,.018,(-.28,1.435,z),mat('손잡',(.5,.33,.12),.3,metal=1),.006) for z in (.36,.16)]
    v,f=lathe([(.001,0),(.075,0),(.08,.02),(.03,.05),(.045,.12),(.035,.20),(.012,.24),(.012,.33),(.001,.33)],48);o=add_mesh('lamp',v,f,mat('등',(.55,.40,.22),.3,coat=.6));o.location=(-.28,1.66,.48);v,f=lathe([(.16,.27),(.105,.50)],64);sh=mat('갓',(1,.70,.38),.8,emit=2.6);o=add_mesh('shade',v,f,sh);o.location=(-.28,1.66,.48);light((-.28,1.66,.90),None,17,.07,(1,.62,.30),'POINT');light((-.28,1.40,1.05),(-.3,1.9,1.3),4,.2,(1,.62,.30))
    frame(1.0,1.72,.62,.42,y-.02,DK(),2);plant(-1.95,1.35,0,1.25,5)
    light((-1.3,-2.3,2.4),(0,1.5,.8),70,1.8,(.62,.62,.95));light((1.9,-1.6,2.3),(.8,1.2,.6),62,1.5,(1,.74,.48));light((0,-2.4,1.5),(0,1.9,1.),20,2.,(1,.82,.66))
def living():
    """아침 거실: 소파, 창, 화분"""
    wl=paper('벽지3',(.60,.54,.44),(.70,.60,.46));bs=wood('밝은나무',(.50,.29,.13),(.33,.17,.07));y=1.9;shell(wl,wood('마루',(.45,.25,.11),(.30,.145,.058),1,.25,.16),bs)
    window(-.95,1.62,1.35,1.25,y-.03,mat('흰틀',(.75,.72,.66),.5),(.62,.82,1),4.2);sm=mat('속커튼',(.85,.82,.74),.9,trans=0,sheen=.3);curtain(-1.95,-1.55,.25,2.42,y-.13,sm,4);curtain(-.38,-.02,.25,2.42,y-.13,sm,4,3);v,f=tube(np.array([(-2.1,y-.13,2.44),(.1,y-.13,2.44)]),np.full(2,.018),16);add_mesh('rod',v,f,mat('봉',(.45,.30,.12),.3,metal=1))
    so=mat('소파',(.16,.26,.20),.85,sheen=.5,bump=[('noise',90,.3,.004)]);sx=.75;B(2.1,.80,.24,(sx,1.40,.24),so,.05);B(2.1,.24,.62,(sx,1.73,.62),so,.09);[B(.22,.84,.42,(sx+a,1.38,.42),so,.09) for a in (-1.02,1.02)];[cushion(.92,.74,.24,(sx+a,1.33,.45),so) for a in (-.46,.46)];[cushion(.90,.60,.26,(sx+a,1.58,.76),so,(1.25,0,0)) for a in (-.46,.46)]
    cushion(.42,.42,.17,(sx-.62,1.34,.72),mat('쿠션1',(.72,.30,.07),.85,sheen=.5),(1.15,.1,.1));cushion(.40,.40,.16,(sx+.66,1.34,.71),mat('쿠션2',(.62,.55,.42),.85,sheen=.5),(1.15,-.1,-.12))
    frame(.55,1.72,.60,.46,y-.02,bs,2);frame(1.28,1.76,.42,.54,y-.02,bs,5);plant(-1.86,1.35,0,1.45,7);plant(2.1,1.5,0,1.2,9)
    rg=mat('러그',(.55,.42,.29),.95,sheen=.4,bump=[('noise',140,.6,.01)]);v,f=lathe([(.001,.012),(1.15,.012),(1.17,.004),(1.17,0)],96);o=add_mesh('rug',v,f,rg);o.location=(0,.35,0);o.scale=(1,.62,1)
    s=bpy.data.lights.new('sun','SUN');s.energy=3.2;s.angle=.03;s.color=(1,.88,.70);o=bpy.data.objects.new('sun',s);bpy.context.collection.objects.link(o)
    light((-.95,1.6,1.65),(-.5,-1,.4),80,1.2,(.92,.95,1));light((-1.6,-2.2,2.45),(0,1.5,.9),75,2.,(1,.93,.82));light((1.9,-1.4,2.4),(.6,1.6,.7),62,1.6,(1,.88,.72));s.energy=0
if __name__=='__main__':
    n,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];reset();cam(w,spp);globals()[n]();shot(out)
