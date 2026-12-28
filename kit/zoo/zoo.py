"""소곤수첩 3D 동물 엔진 — 형태(SDF 조각)·털(한 올씩 스프링)·옷·표정·관절을 전부 코드로. Blender Cycles(bpy)"""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector, Euler, Quaternion
from skimage.measure import marching_cubes
rs=np.random.default_rng(7)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(p,f=1.,seed=0,oc=3):
    r=np.random.default_rng(seed); o=np.zeros(len(p)); a=1.
    for k in range(oc):
        for _ in range(5): d=r.normal(size=3); d/=np.linalg.norm(d); o+=a*np.sin((p@d)*f*r.uniform(.7,1.4)+r.uniform(0,6.28))
        f*=2.; a*=.5
    return o/5
# ---------- SDF
def ell(P,c,r,rot=None):
    q=P-np.array(c); 
    if rot is not None: q=q@np.array(Euler(rot).to_matrix())
    r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def mesh_sdf(f,lo,hi,res):
    lo=np.array(lo,float);hi=np.array(hi,float);n=np.ceil((hi-lo)/res).astype(int)+1;ax=[lo[i]+np.arange(n[i])*res for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);d=np.empty(G.shape[:3],'float32')
    for i in range(n[0]): d[i]=f(G[i].reshape(-1,3)).reshape(n[1],n[2])
    v,t,_,_=marching_cubes(d,0,spacing=(res,)*3);return v+lo,t
def add_mesh(name,v,f,mat,smooth=True,col=None,parent=None):
    m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],[list(map(int,x)) for x in f]);m.update()
    if smooth: m.shade_smooth()
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(mat)
    if col is not None: a=m.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f').ravel())
    if parent: o.parent=parent
    return o
def setv(o,v): o.data.vertices.foreach_set('co',v.astype('f').ravel());o.data.update()
def empty(name,loc=(0,0,0),parent=None): o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;o.parent=parent;return o
# ---------- 재질
def mat(name,color=(.8,.8,.8),rough=.5,attr=None,bump=None,sheen=0,coat=0,spec=.5,sss=0,trans=0,metal=0,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*color,1);I['Roughness'].default_value=rough;I['Specular IOR Level'].default_value=spec;I['Metallic'].default_value=metal
    I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.4;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.08;I['Transmission Weight'].default_value=trans
    if sss: I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.12,.05,.03);I['Subsurface Scale'].default_value=.5
    if emit: I['Emission Color'].default_value=(*color,1);I['Emission Strength'].default_value=emit
    if attr: a=n.nodes.new('ShaderNodeAttribute');a.attribute_name=attr;n.links.new(a.outputs['Color'],I['Base Color'])
    if bump:                                          # [(종류,배율,세기,거리)]
        last=None
        for kind,sc,st,di in bump:
            tc=n.nodes.new('ShaderNodeTexCoord');t=n.nodes.new('ShaderNodeTexNoise' if kind=='noise' else 'ShaderNodeTexWave')
            t.inputs['Scale'].default_value=sc
            if kind=='noise': t.inputs['Detail'].default_value=5
            n.links.new(tc.outputs['Object'],t.inputs['Vector']);bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=di
            n.links.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0],bp.inputs['Height'])
            if last: n.links.new(last.outputs['Normal'],bp.inputs['Normal'])
            last=bp
        n.links.new(last.outputs['Normal'],I['Normal'])
    return m
_hm={}
def hairmat(dark=False):
    """털 재질. 밝은 털=Chiang+확산(빛 되튐 횟수가 적어도 색이 칙칙해지거나 누렇게 뜨지 않게), 확산은 살결 방향(hn)으로 받아 덩어리 명암이 부드럽다.
    뿌리는 어둡고 끝은 밝다. dark=까치 솜깃: 보는 각도에 따라 남보라→청록으로 도는 윤기를 더한다"""
    if dark in _hm: return _hm[dark]
    m=bpy.data.materials.new('털');m.use_nodes=True;n=m.node_tree;n.nodes.clear();N=n.nodes.new;L=n.links.new;o=N('ShaderNodeOutputMaterial');h=N('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR'
    a=N('ShaderNodeAttribute');a.attribute_name='hc';sk={k.name:k for k in h.inputs}
    for k,v in (dict(Roughness=.42,Coat=0.,IOR=1.45,**{'Radial Roughness':.55,'Random Roughness':.2}) if not dark else dict(Roughness=.34,Coat=.15,IOR=1.45,**{'Radial Roughness':.6,'Random Roughness':.3})).items(): sk[k].default_value=v
    hi=N('ShaderNodeHairInfo');cr=N('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(*HAIR['root'],1);e[1].color=(*HAIR['tip'],1);x=e.new(.42);x.color=(1,1,1,1);L(hi.outputs['Intercept'],cr.inputs[0])
    mu=N('ShaderNodeVectorMath');mu.operation='MULTIPLY';L(a.outputs['Color'],mu.inputs[0]);L(cr.outputs[0],mu.inputs[1]);col=mu.outputs[0];L(col,sk['Color'])
    nn=N('ShaderNodeAttribute');nn.attribute_name='hn';vt=N('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='OBJECT';vt.convert_to='WORLD';L(nn.outputs['Vector'],vt.inputs[0])
    ln=N('ShaderNodeVectorMath');ln.operation='LENGTH';L(nn.outputs['Vector'],ln.inputs[0]);gt=N('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.3;L(ln.outputs['Value'],gt.inputs[0]);g0=N('ShaderNodeNewGeometry');mv=N('ShaderNodeMix');mv.data_type='VECTOR';sv=[k for k in mv.inputs if k.enabled];L(gt.outputs[0],sv[0]);L(g0.outputs['Normal'],sv[1]);L(vt.outputs[0],sv[2]);nrm_=[k for k in mv.outputs if k.enabled][0]      # hn 이 없는 커브(눈썹·파마)는 원래 법선
    d=N('ShaderNodeBsdfDiffuse');L(col,d.inputs['Color']);L(nrm_,d.inputs['Normal']);mx=N('ShaderNodeMixShader');L(h.outputs[0],mx.inputs[1]);L(d.outputs[0],mx.inputs[2]);out=mx.outputs[0]
    if dark:                                          # 흰 배털은 확산, 검은 털은 광택
        mm=N('ShaderNodeMath');mm.operation='MULTIPLY';mm.inputs[1].default_value=.75;L(a.outputs['Fac'],mm.inputs[0]);L(mm.outputs[0],mx.inputs[0])
        ge=N('ShaderNodeNewGeometry');dp=N('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT';L(nrm_,dp.inputs[0]);L(ge.outputs['Incoming'],dp.inputs[1]);r=N('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.04
        for p,c in ((.36,IRI[1]),(.66,IRI[2])): x=e.new(p);x.color=(*c,1)
        r.color_ramp.elements[0].color=(*IRI[0],1);r.color_ramp.elements[-1].color=(*IRI[3],1);L(dp.outputs['Value'],r.inputs[0])
        g=N('ShaderNodeBsdfAnisotropic');g.inputs['Roughness'].default_value=.36;L(r.outputs[0],g.inputs['Color']);L(nrm_,g.inputs['Normal']);bl=N('ShaderNodeMath');bl.operation='LESS_THAN';bl.inputs[1].default_value=.12;L(a.outputs['Fac'],bl.inputs[0])
        zz=N('ShaderNodeBsdfDiffuse');zz.inputs[0].default_value=(0,0,0,1);m2=N('ShaderNodeMixShader');L(bl.outputs[0],m2.inputs[0]);L(zz.outputs[0],m2.inputs[1]);L(g.outputs[0],m2.inputs[2]);ad=N('ShaderNodeAddShader');L(out,ad.inputs[0]);L(m2.outputs[0],ad.inputs[1]);out=ad.outputs[0]
    else: mx.inputs[0].default_value=HAIR['dif']
    L(out,o.inputs['Surface']);_hm[dark]=m;return m
HAIR=dict(dif=.42,root=(.62,.64,.66),tip=(1.08,1.12,1.14))
IRI=((.015,.008,.050),(.002,.010,.037),(.001,.009,.012),(0,0,0))        # 비스듬→정면
# ---------- 털
def turnN(D0,D1,N):
    """털이 도는 만큼 살결 방향도 돌린다: 쉬는 털과 지금 털(뿌리 쪽 방향+끝 방향)로 세운 좌표축을 견준다"""
    def fr(D): a=D[:,1]/(np.linalg.norm(D[:,1],axis=1)[:,None]+1e-12);c=np.cross(a,D[:,-1]);c/=np.linalg.norm(c,axis=1)[:,None]+1e-12;return np.stack([a,c,np.cross(a,c)],1)
    o=np.einsum('nki,nk->ni',fr(D1),np.einsum('nki,ni->nk',fr(D0),N));return o/(np.linalg.norm(o,axis=1)[:,None]+1e-9)
class Fur:
    """K 점짜리 털 N 올. rest=뿌리+빗은 모양. update(뿌리 변형, 스프링)으로 매 프레임 갱신"""
    K=6
    def __init__(s,name,v,f,n,length,color,flow,parent=None,rad=.0042,mask=None,clump=.35,curl=.10,seed=1,lie=.62,under=0.,fly=0.,lock=0.):
        r=np.random.default_rng(seed);T=v[f];nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(nr,axis=1);c0=T.mean(1);w=A.copy()
        if mask is not None: w*=np.clip(mask(c0),0,1)
        i=r.choice(len(f),n,p=w/w.sum());a,b=r.random(n),r.random(n);q=a+b>1;a[q],b[q]=1-a[q],1-b[q];P=T[i,0]+(T[i,1]-T[i,0])*a[:,None]+(T[i,2]-T[i,0])*b[:,None]
        vn=np.zeros_like(v);[np.add.at(vn,f[:,k],nr) for k in range(3)];vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-9
        N=vn[f[i,0]]*(1-a-b)[:,None]+vn[f[i,1]]*a[:,None]+vn[f[i,2]]*b[:,None];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        kd=r.random(n);un=(kd<under)*1.;fl=(kd>1-fly)*1.                # 속털(짧고 가늘고 곧추섬) · 잔머리(길고 뭉치지 않음)
        L=length(P)*r.uniform(.72,1.12,n)*(1-.42*un+.40*fl);F=flow(P);F=F-(F*N).sum(1)[:,None]*N;F/=np.linalg.norm(F,axis=1)[:,None]+1e-9
        F=F+np.stack([noise(P,5,11+k) for k in range(3)],1)*.35+r.normal(size=(n,3))*.13
        # 뭉침: 가까운 대표 털 쪽으로 끝이 모임
        from scipy.spatial import cKDTree
        g=r.choice(n,max(8,n//14),replace=False);_,gi=cKDTree(P[g]).query(P);gi=g[gi]
        t=np.linspace(0,1,s.K);D=np.empty((n,s.K,3));lr=(lie if np.isscalar(lie) else lie(P)[:,None])-((.13*un+.16*fl)[:,None] if under or fly else 0)
        d0=N*(1-lr)+F*lr;d0/=np.linalg.norm(d0,axis=1)[:,None];d1=N*(1-lr)*.35+F*(lr+.25)+np.array([0,0,-.16]);d1/=np.linalg.norm(d1,axis=1)[:,None]
        for k,u in enumerate(t): D[:,k]=(d0*(u-u*u/2)+d1*(u*u/2))*L[:,None]
        ph=r.uniform(0,6.28,n);sx=np.cross(N,F);D+=(np.sin(t[None]*5+ph[:,None])*t[None]*curl*(1+2*fl+.5*un)[:,None]*L[:,None])[...,None]*sx[:,None]*.5
        tip=P[gi]+D[gi,-1];cl=clump*r.uniform(.5,1,n)*(1-fl)*(1-.7*un)*(1+.12*(under>0));D+=(t[None]**1.6)[...,None]*((tip-P-D[:,-1])*np.clip(cl*np.minimum(1,.8*L/(np.linalg.norm(tip-P-D[:,-1],axis=1)+1e-6)),0,1)[:,None])[:,None]
        if lock:                                          # 큰 갈래: 뭉치끼리 다시 느슨하게 모여 결이 층져 보인다
            g2=r.choice(n,max(6,n//260),replace=False);_,j=cKDTree(P[g2]).query(P);j=g2[j];tip=P[j]+D[j,-1];dv=tip-P-D[:,-1];k=lock*(1-fl)*(1-.6*un)*np.minimum(1,.55*L/(np.linalg.norm(dv,axis=1)+1e-6));D+=(t[None]**1.4)[...,None]*(dv*k[:,None])[:,None]
        s.P,s.D,s.N,s.L,s.t=P,D,N,L,t;s.sp=np.zeros((n,3));s.sv=np.zeros((n,3));s.last=None;s.parent=parent
        # 최대 .82: 끝 밝힘(×1.14)까지 해도 1 아래라 흰 털이 날아가지 않고 색조는 유지
        c=np.clip(color(P)*(r.uniform(.84,1.14,n)*(1-.12*un))[:,None],.004,.93);c*=np.minimum(1,.82/c.max(1))[:,None];h=bpy.data.hair_curves.new(name);h.add_curves([s.K]*n);s.h=h
        o=s.o=bpy.data.objects.new(name,h);bpy.context.collection.objects.link(o);h.materials.append(hairmat());o.parent=parent
        rr=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');rr.data.foreach_set('value',(np.repeat(rad*r.uniform(.75,1.2,n)*(1-.2*un-.3*fl)*(1+.12*(under>0)),s.K)*np.tile(np.array([1,1,.95,.8,.5,.12]),n)).astype('f'))
        at=h.attributes.new('hc','FLOAT_COLOR','CURVE');at.data.foreach_set('color',np.c_[c,np.ones(n)].astype('f').ravel());h.attributes.new('hn','FLOAT_VECTOR','CURVE');s.nrm(N);s.write(P,D,False)
    def nrm(s,N): s.h.attributes['hn'].data.foreach_set('vector',N.astype('f').ravel())
    def write(s,P,D,turn=True):
        if turn: s.nrm(turnN(s.D,D,s.N))                # 눈꺼풀처럼 바로 쓰는 곳도 살결 방향이 따라온다
        s.h.attributes['position'].data.foreach_set('vector',(P[:,None]+D).astype('f').ravel());s.h.update_tag()
    def update(s,P=None,rotD=None,world=None,dt=1/24,wind=.0,T=0.,k=210.,c=15.,sub=3,gain=1.,N=None):
        """P 변형된 뿌리(로컬), world 부모 4x4. 뿌리 가속도로 털끝이 늦게 따라온다"""
        P=s.P if P is None else P;D=s.D if rotD is None else rotD(s.D);s.nrm(N) if N is not None else s.nrm(turnN(s.D,D,s.N)) if rotD is not None else None;M=np.eye(4) if world is None else world;W=P@M[:3,:3].T+M[:3,3]
        if s.last is None: s.last=(W.copy(),np.zeros_like(W))
        V=(W-s.last[0])/dt;A=(V-s.last[1])/dt;A=np.clip(A,-90,90);h=dt/sub
        for _ in range(sub): s.sv+=(-A*gain-k*s.sp-c*s.sv)*h;s.sp+=s.sv*h
        s.last=(W,V);R=M[:3,:3];q=s.sp@R                         # 로컬로
        if wind: 
            g=np.sin(W[:,0]*2.6-T*5.2+W[:,2]*1.7)+.5*np.sin(W[:,2]*6.1+W[:,0]*4-T*8.7);q=q+np.outer(g,(R.T@np.array([1.,.35,.15])))*wind
        m=np.linalg.norm(q,axis=1);lim=.55;q=q*(np.minimum(m,lim)/(m+1e-9))[:,None]
        B=D+(s.t[None]**1.7)[...,None]*(q*np.minimum(1,s.L/.16)[:,None]*s.L[:,None]*2.2)[:,None]
        n0=np.linalg.norm(D[:,1:],axis=2);n1=np.linalg.norm(B[:,1:],axis=2);B[:,1:]*=(n0/(n1+1e-9))[...,None];s.write(P,B,False)
# ---------- 관 (팔·꼬리)
def tube(pts,rad,seg=28,cap=True):
    """pts (n,3) 중심선, rad (n,) 또는 (n,seg)"""
    n=len(pts);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];u=np.cross(T[0],[0,1,0.01]);u/=np.linalg.norm(u);U=[u]
    for i in range(1,n): u=U[-1]-T[i]*(U[-1]@T[i]);U.append(u/np.linalg.norm(u))
    U=np.array(U);Vv=np.cross(T,U);a=np.linspace(0,2*np.pi,seg,endpoint=False);R=np.asarray(rad,float);R=R[:,None]*np.ones(seg) if R.ndim==1 else R
    v=pts[:,None]+R[...,None]*(np.cos(a)[None,:,None]*U[:,None]+np.sin(a)[None,:,None]*Vv[:,None]);f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
    if cap: f+=[tuple(range(seg))[::-1],tuple((n-1)*seg+j for j in range(seg))]
    return v.reshape(-1,3),f
def bez(p,n): p=np.array(p,float);t=np.linspace(0,1,n)[:,None];return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def lathe(prof,seg=96,fn=None):
    prof=np.array(prof,float);a=np.linspace(0,2*np.pi,seg,endpoint=False);v=np.stack([prof[:,0:1]*np.cos(a),prof[:,0:1]*np.sin(a),prof[:,1:2]*np.ones(seg)],-1).reshape(-1,3)
    if fn: v=fn(v)
    n=len(prof);return v,[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
# ---------- 무대
def stage(w=720,h=1080,spp=40,cam=(0,-18,-1.1),look=(0,0,-1.88),lens=74):
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=8;c.sample_clamp_indirect=4;sc.cycles_curves.shape='RIBBONS';sc.cycles_curves.subdivisions=2
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.render.threads_mode='AUTO';sc.render.use_persistent_data=True
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=.12
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;n=wd.node_tree;bg=n.nodes['Background'];g=n.nodes.new('ShaderNodeTexGradient');tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,math.pi/2,0);cr=n.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color=(.75,.85,1,1);cr.color_ramp.elements[1].color=(.42,.33,.26,1);n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],g.inputs[0]);n.links.new(g.outputs[0],cr.inputs[0]);n.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.36
    def area(loc,tgt,e,size,col): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    area((-5,-8,5),(0,0,-.6),1000,3.2,(1,.93,.84));area((6,-6,1),(0,0,-1),210,5,(.82,.9,1));area((4.5,5,4.5),(0,0,-.4),330,2.4,(1,.9,.75));area((-5,4.5,2.5),(0,0,-.8),150,2.4,(.75,.87,1))
    ca=bpy.data.cameras.new('c');ca.lens=lens;co=bpy.data.objects.new('c',ca);bpy.context.collection.objects.link(co);co.location=cam;co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler();sc.camera=co;return co
def reset(): _hm.clear();bpy.ops.wm.read_factory_settings(use_empty=True)
def shot(path): sc=bpy.context.scene;sc.render.filepath=path;bpy.ops.render.render(write_still=True)
