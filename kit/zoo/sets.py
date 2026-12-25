"""이야기 무대(배경, 2차) — python3 sets.py 이름 폭 표본 출력.jpg   이름: hall(밤 복도) room(밤 안방) living(아침 거실)
단위 m. 카메라 높이 .85, 지평선은 화면 62%. 캐릭터 발은 y .95 근처, 키 1150px 가 앞쪽 2.6m 에 선 1.6m 사람과 맞는다"""
import sys
from zoo import *
from props3d import box
import cv2
CTX=dict(cast=[])   # film.py 가 채움: [(x,y,발폭 m)] — 러그 털·이불이 닿는 자리에서 눌린다
_seed=[0]
def nm(m): return m.node_tree
class G:
    """셰이더 노드 짧게 쓰기"""
    def __init__(s,m): s.m=m;s.t=m.node_tree;s.b=s.t.nodes['Principled BSDF'].inputs
    def n(s,typ,out=0,set=None,**k):
        o=s.t.nodes.new('ShaderNode'+typ)
        for a,v in (set or {}).items(): setattr(o,a,v)
        for a,v in k.items(): s.p(o.inputs[a.replace('_',' ')],v)
        return o.outputs[out]
    def p(s,i,v): s.t.links.new(v,i) if hasattr(v,'node') else setattr(i,'default_value',v)
    def f(s,op,a,b=0.,c=None):
        o=s.t.nodes.new('ShaderNodeMath');o.operation=op;s.p(o.inputs[0],a);s.p(o.inputs[1],b)
        if c is not None: s.p(o.inputs[2],c)
        return o.outputs[0]
    def noise(s,v,sc,det=3.,dist=0.): return s.n('TexNoise',Vector=v,Scale=sc,Detail=det,Distortion=dist)
    def map(s,v,sc,rot=(0,0,0),loc=(0,0,0)): return s.n('Mapping',Vector=v,Scale=sc,Rotation=rot,Location=loc)
    def rng(s,v,a,b,c=0.,d=1.): return s.n('MapRange',Value=v,From_Min=a,From_Max=b,To_Min=c,To_Max=d)
    def mix(s,k,a,b,mode='MIX'):
        o=s.t.nodes.new('ShaderNodeMix');o.data_type='RGBA';o.blend_type=mode;s.p(o.inputs[0],k);[s.p(o.inputs[i],v if hasattr(v,'node') else (*v[:3],1)) for i,v in ((6,a),(7,b))];return o.outputs[2]
    def gray(s,v): return s.n('CombineColor',Red=v,Green=v,Blue=v)
    def bump(s,h,st,di):
        o=s.t.nodes.new('ShaderNodeBump');s.p(o.inputs['Height'],h);o.inputs['Strength'].default_value=st;o.inputs['Distance'].default_value=di;l=s.b['Normal'].links
        if l: s.t.links.new(l[0].from_socket,o.inputs['Normal'])
        s.t.links.new(o.outputs[0],s.b['Normal'])
    def img(s,im,v,name='i'): return s.n('TexImage',set=dict(image=image(name,im)),Vector=v)
def image(name,im):
    """선형 RGB 배열(위가 첫 줄) → 블렌더 그림"""
    h,w=im.shape[:2];px=np.ones((h,w,4),'f');px[...,:3]=np.clip(im,0,1)[::-1];g=bpy.data.images.new(name,w,h,float_buffer=True);g.colorspace_settings.name='Non-Color';g.pixels.foreach_set(px.ravel());g.pack();return g
def wood(name,a,b,sc=1.,rough=.38,plank=None,up=False,wear=.55):
    """결은 B() 가 적어 둔 'gc'(긴 변=y, 물건마다 다른 자리)를 따른다. 모서리는 'hs' 로 거리를 재서 닳아 밝아진다"""
    m=mat(name,a,rough,coat=.25);g=G(m);gc=g.n('Attribute',1,dict(attribute_name='gc'));ob=g.n('TexCoord',3)
    big=g.noise(g.map(gc,(9*sc,.75*sc,9*sc)),2.4,4,1.1);pore=g.noise(g.map(gc,(150*sc,5*sc,150*sc)),1.6,1)
    col=g.mix(g.rng(big,.33,.68),b,a);col=g.mix(g.rng(pore,.56,.72,0,.45),col,[x*.45 for x in b]);rg=g.rng(g.noise(ob,3.5,2),.3,.7,rough-.07,rough+.13)
    if plank:
        r=g.map(ob,(1,1,1),(0,0,math.pi/2));br=g.n('TexBrick',Vector=r,Color1=(1.08,1.04,1,1),Color2=(.66,.66,.68,1),Mortar=(.16,.13,.10,1),Scale=1,Mortar_Size=.003,Brick_Width=1.3,Row_Height=plank);col=g.mix(1.,col,br,'MULTIPLY')
    else:
        q=g.t.nodes.new('ShaderNodeVectorMath');q.operation='ABSOLUTE';g.p(q.inputs[0],ob);d=g.t.nodes.new('ShaderNodeVectorMath');d.operation='SUBTRACT';g.p(d.inputs[0],g.n('Attribute',1,dict(attribute_name='hs')));g.p(d.inputs[1],q.outputs[0]);sp=g.t.nodes.new('ShaderNodeSeparateXYZ');x,y,z=sp.outputs;g.p(sp.inputs[0],d.outputs[0]);mn=g.f('MINIMUM',g.f('MINIMUM',x,y),z);mx=g.f('MAXIMUM',g.f('MAXIMUM',x,y),z);md=g.f('SUBTRACT',g.f('SUBTRACT',g.f('ADD',g.f('ADD',x,y),z),mn),mx)   # 가운데 값 = 모서리까지 거리
        e=g.f('MULTIPLY',g.rng(g.f('ADD',md,g.f('MULTIPLY',g.noise(ob,28,4),.020)),.017,.009),wear);col=g.mix(e,col,[min(1,x_*1.55+.03) for x_ in a]);rg=g.f('ADD',rg,g.f('MULTIPLY',e,.2))
    g.p(g.b['Base Color'],col);g.p(g.b['Roughness'],rg);g.bump(pore,.22,.012);return m
def _flower(im,c,r,col,core,a=1.,seed=0):
    """부드러운 다섯 잎 꽃 + 잎 두 장(타일 경계는 이어짐)"""
    N=im.shape[0];M=im.shape[1];R=np.random.default_rng(seed);t0=R.uniform(0,6.28)
    for ox in (-M,0,M):
        for oy in (-N,0,N):
            x,y=c[0]+ox,c[1]+oy
            if not(-3*r<x<M+3*r and -3*r<y<N+3*r): continue
            q=lambda x,y:(int(round(x*16)),int(round(y*16)));L=np.zeros((N,M),np.uint8)
            for s_ in (0.,2.5): cv2.ellipse(L,(int(x+1.5*r*math.cos(t0+s_)),int(y+1.5*r*math.sin(t0+s_))),(max(1,int(.75*r)),max(1,int(.28*r))),math.degrees(t0+s_),0,360,255,-1,cv2.LINE_AA)
            w=L[...,None]/255.*a*.7;im[:]=im*(1-w)+np.array(core[1])*w;L[:]=0
            for k in range(5): cv2.circle(L,q(x+.55*r*math.cos(t0+k*1.2566),y+.55*r*math.sin(t0+k*1.2566)),int(.46*r*16),255,-1,cv2.LINE_AA,4)
            w=L[...,None]/255.*a;im[:]=im*(1-w)+np.array(col)*w;L[:]=0;cv2.circle(L,q(x,y),int(.24*r*16),255,-1,cv2.LINE_AA,4);w=L[...,None]/255.*a;im[:]=im*(1-w)+np.array(core[0])*w
def paper(name,a,b,H=2.6,rail=None,low=None):
    """벽지: 엷은 줄 + 작은 꽃가지, 눌러 찍은 결, 이음매, 세월의 얼룩. rail 아래는 low 색"""
    N=1024;a,b=np.array(a),np.array(b);x=np.arange(N)/N;st=.5+.5*np.tanh(3*np.sin(x*2*np.pi*10));im=np.ones((N,N,3))*a+(st[None,:,None]*(b-a)*.22)
    for i in range(10):
        for j in range(5): _flower(im,((i+.25)*N/10,((j+.5*(i%2)+.2)%5)*N/5),12,a+(b-a)*1.0,(a*.72,a*.80+np.array([-.02,.01,-.02])),.62,i*7+j)
    im[:,:2]*=.80;m=mat(name,tuple(a),.82);g=G(m);ob=g.n('TexCoord',3);uv=g.map(ob,(.8,.8,.8),(math.pi/2,0,0),(.31,0,0));tex=g.img(im,uv,name);c=tex
    c=g.mix(1.,c,g.gray(g.rng(g.noise(ob,1.3,3),.3,.72,.86,1.06)),'MULTIPLY');z=g.n('SeparateXYZ',2,Vector=ob);zz=g.f('ADD',z,H/2)
    c=g.mix(1.,c,g.gray(g.f('MULTIPLY',g.rng(zz,0.,.5,.72,1.),g.rng(zz,H,H-.45,.80,1.))),'MULTIPLY')      # 바닥·천장 쪽 때
    if rail: c=g.mix(g.f('LESS_THAN',zz,rail),c,g.mix(1.,low,g.gray(g.rng(g.noise(ob,2.,2),.3,.7,.85,1.08)),'MULTIPLY'))
    g.p(g.b['Base Color'],c);g.bump(g.noise(g.map(ob,(1,1,.25)),260,0),.25,.008);g.bump(g.n('RGBToBW',Color=tex),.35,.010);return m
def jangpan(name='장판',a=(.62,.365,.100),b=(.47,.245,.060)):
    """노란 장판: 한지 결, 겹쳐 바른 네모 이음매, 닳은 자리. 반사를 줄여 발밑 그림자가 보인다"""
    m=mat(name,a,.46,coat=.12);g=G(m);g.b['Coat Roughness'].default_value=.3;ob=g.n('TexCoord',3)
    c=g.mix(g.rng(g.noise(ob,2.6,4,.6),.32,.68),b,a);gr=g.noise(g.map(ob,(34,3.2,34)),1.,4,1.6);c=g.mix(g.rng(gr,.44,.66,0,.62),c,[x*.62 for x in b])
    r=g.map(ob,(1,1,1),(0,0,math.pi/2),(.17,.36,0));br=g.t.nodes.new('ShaderNodeTexBrick');g.p(br.inputs['Vector'],r)
    for k,v in dict(Color1=(1.06,1.04,1,1),Color2=(.84,.83,.80,1),Mortar=(.30,.24,.18,1),Scale=1,**{'Mortar Size':.0045,'Mortar Smooth':.35,'Brick Width':.88,'Row Height':.62}).items(): br.inputs[k].default_value=v
    c=g.mix(1.,c,br.outputs[0],'MULTIPLY');g.p(g.b['Base Color'],c);g.p(g.b['Roughness'],g.rng(g.noise(ob,1.7,3),.35,.65,.38,.56));g.bump(br.outputs[1],-.5,.02);g.bump(gr,.10,.02);return m
def fabric(name,col,sheen=.4,weave=420,st=.35,mottle=.10):
    m=mat(name,col,.88,sheen=sheen);g=G(m);ob=g.n('TexCoord',3);g.p(g.b['Base Color'],g.mix(1.,col,g.gray(g.rng(g.noise(ob,7,2),.3,.7,1-mottle,1+mottle)),'MULTIPLY'));g.bump(g.noise(ob,weave,0),st,.012);return m
def B(w,d,h,loc,m,r=.008,rot=None):
    me=box(w,d,h,min(r,w*.45,d*.45,h*.45),3);o=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(o);me.materials.append(m);o.location=loc
    if rot: o.rotation_euler=rot
    for p in me.polygons: p.use_smooth=True
    n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);L=int(np.argmax((w,d,h)));_seed[0]+=1;R=np.random.default_rng(_seed[0]);c=v[:,[(L+2)%3,L,(L+1)%3]]+(R.uniform(-3,3,3) if max(w,d,h)<5 else 0)      # 나뭇결은 긴 변을 따라, 자리마다 다르게
    for k,x in (('gc',c),('hs',np.tile([w/2,d/2,h/2],(n,1)))): at=me.attributes.new(k,'FLOAT_VECTOR','POINT');at.data.foreach_set('vector',x.astype('f').ravel())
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
def quad(w,h,loc,m,rot=(0,0,0),curl=0.,n=12):
    """그림 붙이는 판(uv 0~1). curl 이면 아래가 말려 나온다"""
    u=np.linspace(0,1,n);U,V=np.meshgrid(u,u,indexing='ij');P=np.stack([(U-.5)*w,-curl*(1-V)**2.5,(V-.5)*h],-1).reshape(-1,3);F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)]
    o=add_mesh('quad',P,F,m);o.location=loc;o.rotation_euler=rot;setuv(o,np.stack([U,V],-1).reshape(-1,2));return o
def setuv(o,uv):
    me=o.data;l=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',l);(me.uv_layers.new()).data.foreach_set('uv',uv[l].astype('f').ravel())
def imgmat(name,im,rough=.5,coat=0.,emit=0.):
    m=mat(name,(.5,.5,.5),rough,coat=coat);g=G(m);c=g.img(im,g.n('TexCoord',2),name);g.p(g.b['Base Color'],c)
    if emit: g.p(g.b['Emission Color'],c);g.b['Emission Strength'].default_value=emit;g.p(g.b['Base Color'],(0,0,0,1))
    return m
def _E(im,c,r,col,ang=0):
    """타원(가장자리 부드럽게) — 자기 둘레만 칠한다"""
    R_=int(max(r))+3;x0,y0=max(0,int(c[0])-R_),max(0,int(c[1])-R_);x1,y1=min(im.shape[1],int(c[0])+R_+1),min(im.shape[0],int(c[1])+R_+1)
    if x1<=x0 or y1<=y0: return
    L=np.zeros((y1-y0,x1-x0),np.uint8);cv2.ellipse(L,(int(round((c[0]-x0)*16)),int(round((c[1]-y0)*16))),tuple(max(1,int(round(v*16))) for v in r),ang,0,360,255,-1,cv2.LINE_AA,4);w=L[...,None]/255.;q=im[y0:y1,x0:x1];q[:]=q*(1-w)+np.array(col)*w
def _arc(im,c,r,a0,a1,col,t):
    L=np.zeros(im.shape[:2],np.uint8);cv2.ellipse(L,(int(c[0]*16),int(c[1]*16)),(max(1,int(r[0]*16)),max(1,int(r[1]*16))),0,a0,a1,255,max(1,int(t)),cv2.LINE_AA,4);w=L[...,None]/255.;im[:]=im*(1-w)+np.array(col)*w
def _poly(im,p,col):
    L=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(L,[np.int32(np.array(p)*16)],255,cv2.LINE_AA,4);w=L[...,None]/255.;im[:]=im*(1-w)+np.array(col)*w
def _tiger(im,x,y,s):
    O,W_,K=(.66,.25,.045),(.84,.78,.66),(.045,.028,.02);_E(im,(x,y+1.95*s),(1.12*s,1.15*s),(.13,.22,.40));_poly(im,[(x-.34*s,y+.86*s),(x+.34*s,y+.86*s),(x,y+1.45*s)],W_)
    for e in (-1,1): _E(im,(x+e*.70*s,y-.66*s),(.30*s,.30*s),O);_E(im,(x+e*.70*s,y-.64*s),(.17*s,.17*s),W_)
    _E(im,(x,y),(s,.92*s),O)
    for e in (-1,1):
        _E(im,(x+e*.58*s,y+.34*s),(.40*s,.36*s),W_);_E(im,(x+e*.40*s,y-.20*s),(.27*s,.22*s),W_);_arc(im,(x+e*.40*s,y-.08*s),(.17*s,.15*s),195,345,K,.085*s)
        for k in (-.12,.14,.38): _poly(im,[(x+e*1.0*s,y+(k-.05)*s),(x+e*1.0*s,y+(k+.05)*s),(x+e*.70*s,y+k*s)],K)
        _poly(im,[(x+e*.17*s,y-.90*s),(x+e*.29*s,y-.86*s),(x+e*.16*s,y-.56*s)],K);_arc(im,(x+e*.13*s,y+.36*s),(.13*s,.11*s),0,180,K,.06*s)
    _E(im,(x,y+.44*s),(.36*s,.26*s),W_);_poly(im,[(x-.06*s,y-.93*s),(x+.06*s,y-.93*s),(x,y-.52*s)],K);_E(im,(x,y+.24*s),(.13*s,.085*s),(.60,.20,.17))
    for e in (-1,1): _arc(im,(x+e*.13*s,y+.38*s),(.13*s,.11*s),10,170,K,.06*s)
def _magpie(im,x,y,s):
    K,W_=(.022,.030,.060),(.84,.80,.72);_E(im,(x,y+1.95*s),(1.02*s,1.2*s),(.62,.20,.27));_E(im,(x,y+.45*s),(.80*s,.95*s),K);_poly(im,[(x-.50*s,y+1.02*s),(x+.50*s,y+1.02*s),(x,y+1.75*s)],W_);_E(im,(x,y-.05*s),(.82*s,.80*s),K)
    for e in (-1,1): _E(im,(x+e*.34*s,y-.12*s),(.25*s,.25*s),W_);_arc(im,(x+e*.34*s,y-.02*s),(.14*s,.14*s),195,345,K,.085*s)
    _poly(im,[(x-.24*s,y+.16*s),(x+.24*s,y+.16*s),(x,y+.56*s)],(.20,.19,.19));_arc(im,(x,y+.12*s),(.22*s,.13*s),10,170,(.06,.06,.06),.045*s)
def picture(kind,w,h,seed=0):
    H_=640;W_=int(H_*w/h);im=np.zeros((H_,W_,3));yy=np.linspace(0,1,H_)[:,None,None];xx=np.linspace(0,1,W_)[None,:];S=H_
    if kind=='hill':                                         # 겹겹 산(직접 그린 무늬)
        im[:]=np.array([.62,.58,.46])*(1-yy*.25);Y=np.linspace(0,1,H_)[:,None]
        for k,(b0,c) in enumerate(((.42,(.38,.44,.42)),(.56,(.22,.32,.29)),(.72,(.10,.18,.15)))): im[Y>b0+.07*np.sin(xx*(5+2*k)+seed+k*2)+.025*np.sin(xx*(15+4*k)+k)]=c
        _E(im,(W_*.72,S*.22),(S*.07,S*.07),(.66,.26,.14))
    else:
        q=np.clip(np.hypot((xx-.5)*1.25,yy[...,0]-.46)*1.5,0,1)[...,None];im[:]=np.array([.60,.50,.36])*(1-q)+np.array([.26,.20,.14])*q
        if kind=='couple': _tiger(im,W_*.34,S*.40,S*.235);_magpie(im,W_*.68,S*.47,S*.205)
        elif kind=='family': _tiger(im,W_*.30,S*.33,S*.195);_magpie(im,W_*.70,S*.36,S*.175);_tiger(im,W_*.41,S*.68,S*.135);_magpie(im,W_*.60,S*.70,S*.12)
        else: _tiger(im,W_*.5,S*.42,S*.27)
    p=max(6,int(S*.085));m=np.ones((H_,W_,3))*np.array([.62,.57,.47]);m[p:-p,p:-p]=im[p:-p,p:-p];m[p-4:p,p:-p]*=.55;m[p:-p,p-4:p]*=.55;return m
def frame(x,z,w,h,y,m,seed=0,kind='hill',tilt=0.):
    """액자: 각진 띠 네 개 + 안쪽 금테 + 유리 광. 살짝 비뚤게"""
    e=empty('frame',(x,y,z));e.rotation_euler=(.03,tilt,0);t=.032;gd=mat('금테',(.24,.155,.062),.5,metal=.6)
    for a,b,c,d in ((0,h/2-t/2,w,t),(0,-h/2+t/2,w,t),(-w/2+t/2,0,t,h-2*t),(w/2-t/2,0,t,h-2*t)): o=B(c,.034,d,(a,-.004,b),m,.009);o.parent=e;q=B(c-(2*t if c>d else -.012),.014,d-(2*t if d>=c else -.012),(a*(1-1.2*t/w),-.014,b*(1-1.2*t/h)),gd,.003);q.parent=e
    o=quad(w-2*t,h-2*t,(0,-.006,0),imgmat('그림',picture(kind,w,h,seed),.45,.8));o.parent=e
def calendar(x,z,y,w=.30,h=.43):
    """큰 숫자 달력(글자 없음): 위 그림 + 날짜, 아래 끝이 살짝 말림"""
    W_,H_=420,600;im=np.ones((H_,W_,3))*np.array([.78,.75,.68]);im[14:200,14:-14]=cv2.resize(picture('hill',2.1,1.,3)[24:-24,30:-30],(W_-28,186))
    L=np.zeros((H_,W_),np.uint8);R=L.copy()
    for d in range(1,32): k=d+2;c,r=k%7,k//7;t=str(d);tw=cv2.getTextSize(t,2,.92,2)[0][0];cv2.putText(R if c==0 else L,t,(int(32+c*52+26-tw/2),262+r*62),2,.92,255,2,cv2.LINE_AA)
    for l,c in ((L,(.05,.06,.09)),(R,(.55,.07,.05))): k=l[...,None]/255.;im=im*(1-k)+np.array(c)*k
    quad(w,h,(x,y-.012,z),imgmat('달력',im,.6),curl=.035);B(w+.01,.012,.018,(x,y-.012,z+h/2),mat('철',(.45,.44,.42),.3,metal=1),.004)
    v,f=lathe([(.001,0),(.007,0),(.007,.014),(.001,.016)],16);o=add_mesh('nail',v,f,mat('못',(.4,.38,.35),.35,metal=1));o.rotation_euler=(math.pi/2,0,0);o.location=(x,y,z+h/2+.03)
def clock(x,z,y):
    """추 달린 벽시계(눈금만)"""
    dk=wood('시계나무',(.21,.075,.028),(.085,.030,.012));B(.27,.11,.64,(x,y-.055,z),dk,.018);B(.32,.13,.035,(x,y-.06,z+.33),dk,.012);B(.32,.13,.035,(x,y-.06,z-.33),dk,.012);B(.17,.13,.05,(x,y-.055,z+.365),dk,.016)
    N=360;im=np.ones((N,N,3))*np.array([.72,.66,.52]);c=N/2
    for k in range(60):
        a=k*math.pi/30;r0=.80 if k%5==0 else .87;L=np.zeros((N,N),np.uint8);cv2.line(L,tuple(int((c+c*r0*f(a))*16) for f in (math.cos,math.sin)),tuple(int((c+c*.92*f(a))*16) for f in (math.cos,math.sin)),255,7 if k%5==0 else 2,cv2.LINE_AA,4);k_=L[...,None]/255.;im=im*(1-k_)+.05*k_
    for a,r,t in ((-1.05,.50,12),(-2.5,.72,7)): L=np.zeros((N,N),np.uint8);cv2.line(L,(int(c),int(c)),(int(c+c*r*math.cos(a)),int(c+c*r*math.sin(a))),255,t,cv2.LINE_AA);k_=L[...,None]/255.;im=im*(1-k_)+.03*k_
    n=48;t=np.linspace(0,2*np.pi,n,endpoint=False);P=np.c_[np.cos(t),0*t,np.sin(t)];o=add_mesh('face',np.r_[P*.098,[[0,0,0]]],[(i,(i+1)%n,n) for i in range(n)],imgmat('눈금',im,.4,.9),smooth=False);setuv(o,np.r_[P[:,[0,2]]*.5+.5,[[.5,.5]]]);o.location=(x,y-.114,z+.165)
    br=mat('놋쇠',(.52,.34,.12),.24,metal=1);v,f=tube(np.r_[P,P[:1]]*.104,np.full(n+1,.009),12,cap=False);add_mesh('ring',v,f,br).location=(x,y-.114,z+.165);B(.17,.012,.27,(x,y-.108,z-.13),mat('안쪽',(.030,.014,.008),.5),.004);B(.008,.006,.20,(x+.012,y-.118,z-.10),br,.002,(0,-.06,0));v,f=lathe([(.001,-.006),(.036,-.004),(.036,.004),(.001,.006)],40);o=add_mesh('bob',v,f,br);o.rotation_euler=(math.pi/2,0,0);o.location=(x+.018,y-.120,z-.21)
def slippers(x,y,col,rot=0.,z=0.):
    """털 안감 실내화 한 켤레(조금 삐뚤게)"""
    a=fabric('실내화',col,.6);b=fabric('안감',(.42,.37,.29),.6)
    for k,(dx,dy,r) in enumerate(((-.062,0,.10),(.062,.035,-.16))):
        e=empty('slip',(x+dx,y+dy,z));e.rotation_euler=(0,0,rot+r)
        sole=lambda P:ell(P,(0,0,.014),(.050,.130,.018));v,f=mesh_sdf(sole,(-.06,-.14,-.01),(.06,.14,.04),.006);add_mesh('sole',v,f,b,parent=e)
        up=lambda P:smax(smax(ell(P,(0,-.045,.022),(.056,.092,.058)),-ell(P,(0,-.030,.016),(.044,.090,.046)),.006),-(P[:,2]-.008),.004);v,f=mesh_sdf(lambda P:smax(up(P),P[:,1]-.012,.01),(-.07,-.15,-.01),(.07,.04,.09),.005);add_mesh('upper',v,f,a,parent=e)
        t=np.linspace(0,np.pi,18);v,f=tube(np.c_[.051*np.cos(t),.008+0*t,.016+.058*np.sin(t)],np.full(18,.010),10);add_mesh('trim',v,f,b,parent=e)
def remote(loc,rz=0.,rx=0.):
    e=empty('remote',loc);e.rotation_euler=(rx,0,rz);B(.045,.17,.018,(0,0,0),mat('리모컨',(.025,.025,.028),.35,coat=.3),.007).parent=e
    for i in range(3):
        for j in range(5): B(.008,.008,.004,(-.012+.012*i,-.055+.022*j,.0095),mat('단추',(.45,.10,.07) if (i,j)==(0,4) else (.42,.42,.40),.5),.002).parent=e
def scratcher(loc,rot):
    """효자손: 대나무 자루 + 굽은 손끝"""
    m=wood('대나무',(.56,.36,.15),(.42,.25,.09),1.6);e=empty('sc',loc);e.rotation_euler=rot;B(.018,.40,.010,(0,0,0),m,.004).parent=e;B(.040,.055,.009,(0,.215,.002),m,.004).parent=e
    for k in range(4): B(.0075,.030,.007,(-.0145+.0097*k,.250,-.006),m,.0025,(-.7,0,0)).parent=e
def medicine(x,y,z):
    """약봉지: 접힌 흰 종이봉투 + 한 포씩 이어진 투명 약 + 물컵"""
    pm=mat('종이봉투',(.74,.72,.66),.8);g=G(pm);g.bump(g.noise(g.n('TexCoord',3),40,4),.5,.02)
    o=cloth_grid(-.045,.045,-.03,.03,lambda P:np.c_[P[:,0],.012*np.cos(P[:,0]*30),P[:,1]*2.1+.063],pm,24);o.location=(x,y,z);o.rotation_euler=(-.16,0,.15)
    fm=mat('약포',(.78,.80,.80),.25,coat=.6);C=((.60,.12,.08),(.70,.50,.12),(.72,.70,.66),(.14,.32,.42))
    for k in range(4):
        B(.050,.044,.004,(x+.09+.052*k-.02,y-.05-.004*k,z+.004+.002*(k%2)),fm,.0015,(0,.05*(-1)**k,.08))
        for j in range(3): v,f=lathe([(.001,0),(.0055,.001),(.0055,.004),(.001,.005)],14);o=add_mesh('pill',v,f,mat('알약',C[(k+j)%4],.35,coat=.4));o.location=(x+.076+.052*k+.012*j-.02,y-.05+.010*((j*7+k)%3-1),z+.007)
def cup(x,y,z,c=(.74,.70,.60)):
    v,f=lathe([(.001,0),(.028,0),(.031,.004),(.036,.078),(.037,.082),(.034,.082),(.031,.02),(.001,.012)],40);add_mesh('cup',v,f,mat('컵',c,.25,coat=.7)).location=(x,y,z)
def celadon(x,y,z,s=1.):
    v,f=lathe([(.001,0),(.05,0),(.058,.012),(.078,.06),(.092,.115),(.085,.16),(.050,.195),(.030,.215),(.028,.245),(.040,.268),(.034,.268),(.022,.24),(.001,.22)],72);m=mat('청자',(.22,.36,.29),.16,coat=.9);g=G(m);ob=g.n('TexCoord',3);cr=g.n('TexVoronoi',0,dict(feature='DISTANCE_TO_EDGE'),Vector=ob,Scale=75);g.p(g.b['Base Color'],g.mix(g.rng(cr,.03,.0,0,.35),g.mix(g.rng(g.noise(ob,14,4),.35,.65),(.18,.32,.25),(.27,.41,.33)),(.10,.17,.13)));add_mesh('vase',v*s,f,m).location=(x,y,z)
def twigs(x,y,z,seed=3):
    """마른 가지에 작은 열매"""
    R=np.random.default_rng(seed);wm=mat('가지',(.075,.040,.022),.8);bm=mat('열매',(.50,.085,.040),.35,coat=.4)
    for k in range(6):
        a=R.uniform(0,6.28);L=R.uniform(.26,.42);t=np.linspace(0,1,12)[:,None];p=np.array([math.cos(a)*.13,math.sin(a)*.05,L])*t**np.array([1.4,1.4,1.])+.010*np.sin(t*9+k)*np.array([[1,.4,0]]);v,f=tube(p,np.linspace(.0035,.0015,12),6);add_mesh('tw',v,f,wm).location=(x,y,z)
        for j in range(5): v,f=lathe([(.001,-.008),(.006,-.005),(.008,0),(.006,.005),(.001,.008)],10);q=p[5+j]+R.normal(size=3)*.012;add_mesh('br',v,f,bm).location=(x+q[0],y+q[1],z+q[2])
def nacre(name,w,h,seed=0,motif='crane'):
    """자개: 검은 옻칠 + 조개 빛 무늬(소나무·학·구름·꽃을 직접 그림)"""
    H_=520;W_=max(64,int(H_*w/h));L=np.zeros((H_,W_),np.uint8);R=np.random.default_rng(seed);S=min(H_,W_);c=lambda x,y,r:cv2.circle(L,(int(x),int(y)),max(1,int(r)),255,-1,cv2.LINE_AA)
    cv2.rectangle(L,(12,12),(W_-13,H_-13),255,3,cv2.LINE_AA);cv2.rectangle(L,(21,21),(W_-22,H_-22),255,1,cv2.LINE_AA)
    bx=W_*(.30 if seed%2 else .68);pts=[(bx+S*.10*math.sin(k*.9+seed),H_*(.92-.68*k/9)) for k in range(10)]
    for p,q,k in zip(pts,pts[1:],range(9)): cv2.line(L,tuple(map(int,p)),tuple(map(int,q)),255,max(2,int(S*.035*(1-k/11))),cv2.LINE_AA)
    for k in (3,5,6,8,9):
        for s_ in (-1,1):
            x,y=pts[k][0]+s_*S*R.uniform(.10,.26),pts[k][1]+S*R.uniform(-.05,.06)
            for j in range(13): a=math.pi*(1+j/12);cv2.line(L,(int(x),int(y)),(int(x+S*.12*math.cos(a)),int(y+S*.085*math.sin(a))),255,2,cv2.LINE_AA)
    for k in range(2):
        x,y=W_*(.72 if seed%2 else .26)+S*.10*k*(-1)**k,H_*(.26+.24*k);cv2.ellipse(L,(int(x),int(y)),(int(S*.10),int(S*.030)),-18,0,360,255,-1,cv2.LINE_AA)
        for a in (-150,-35): cv2.ellipse(L,(int(x+S*.05*math.cos(math.radians(a))),int(y+S*.07*math.sin(math.radians(a)))),(int(S*.095),int(S*.026)),a,0,360,255,-1,cv2.LINE_AA)
        cv2.line(L,(int(x+S*.09),int(y-S*.03)),(int(x+S*.19),int(y-S*.09)),255,2,cv2.LINE_AA)
    for k in range(6):
        x,y=R.uniform(.12,.88)*W_,H_*R.uniform(.80,.92)
        for j in range(5): c(x+S*.026*math.cos(j*1.257),y+S*.026*math.sin(j*1.257),S*.016)
    m=mat(name,(.012,.008,.007),.22,coat=1.);g=G(m);uv=g.n('TexCoord',2);k=g.img(np.repeat(L[...,None]/255.,3,2),uv,name);ob=g.n('TexCoord',3)
    v=g.n('TexVoronoi',1,Vector=ob,Scale=95.);t=g.n('SeparateColor',0,Color=v);fc=g.n('LayerWeight',1,Blend=.45);r=g.t.nodes.new('ShaderNodeValToRGB');cr=r.color_ramp
    for p,cc in ((0,(.72,.62,.42)),(.25,(.78,.24,.42)),(.5,(.10,.62,.46)),(.75,(.14,.30,.82)),(1,(.74,.66,.40))):
        e=cr.elements[int(p)] if p in(0,1) else cr.elements.new(p);e.color=(*cc,1)
    g.p(r.inputs[0],g.f('FRACT',g.f('ADD',g.f('MULTIPLY',t,.55),g.f('ADD',g.f('MULTIPLY',fc,1.6),g.noise(ob,9,2)))));g.p(g.b['Base Color'],g.mix(g.n('RGBToBW',Color=k),(.012,.008,.007),r.outputs[0]));g.p(g.b['Metallic'],g.f('MULTIPLY',g.n('RGBToBW',Color=k),.55));return m
def mungap(x0,x1,y,h=.46,d=.36):
    """자개 문갑(낮은 장): 문짝마다 다른 무늬, 놋쇠 고리"""
    lq=mat('옻칠',(.016,.010,.008),.24,coat=1.);g=G(lq);g.p(g.b['Roughness'],g.rng(g.noise(g.n('TexCoord',3),5,5),.35,.7,.18,.36));br=mat('놋쇠고리',(.52,.34,.12),.26,metal=1);w=x1-x0;xc=(x0+x1)/2;B(w,d,h-.10,(xc,y,.06+(h-.10)/2),lq,.010);B(w+.05,d+.04,.035,(xc,y-.005,h-.0175),lq,.012);B(w-.06,d-.05,.05,(xc,y,.03),lq,.01)
    n=max(2,round(w/.38));p=w/n
    for i in range(n):
        x=x0+p*(i+.5);B(p-.022,.018,h-.14,(x,y-d/2-.004,.06+(h-.10)/2),lq,.006);quad(p-.045,h-.165,(x,y-d/2-.0145,.06+(h-.10)/2),nacre('자개%d'%i,p,h-.14,i))
        s_=1 if i%2==0 else -1;v,f=lathe([(.001,0),(.019,0),(.019,.003),(.001,.005)],28);o=add_mesh('pl',v,f,br);o.rotation_euler=(math.pi/2,0,0);o.location=(x+s_*(p/2-.035),y-d/2-.016,.27);t=np.linspace(0,2*np.pi,24);v,f=tube(np.c_[.014*np.cos(t),0*t,.014*np.sin(t)],np.full(24,.0022),8);add_mesh('rg',v,f,br).location=(x+s_*(p/2-.035),y-d/2-.022,.258)
def pile(fn,n,L,col,seed=5,rad=.0022):
    """짧은 털 러그. fn(난수)→뿌리(n,3). CTX 발자리에서는 눕고 짧아진다"""
    R=np.random.default_rng(seed);P=fn(R,n);n=len(P);K=4;t=np.linspace(0,1,K);D=np.c_[noise(P*np.array([3,3,0]),2.,3)*.5,noise(P*np.array([3,3,0]),2.,9)*.5,np.ones(n)]+R.normal(size=(n,3))*np.array([.28,.28,0]);ln=L*R.uniform(.7,1.15,n)
    for x,y,r in CTX['cast']:
        q=P[:,:2]-np.array([x,y]);d=np.linalg.norm(q,axis=1);k=np.exp(-np.clip(d-r*.7,0,None)**2/(r*.35)**2);D[:,:2]+=q/(d[:,None]+1e-6)*(k*.75)[:,None];D[:,2]*=1-.35*k;ln*=1-.12*k
    D/=np.linalg.norm(D,axis=1)[:,None];V=P[:,None]+D[:,None]*(ln[:,None]*t[None])[...,None];V[...,2]-=(t[None]**2)*ln[:,None]*.22;h=bpy.data.hair_curves.new('pile');h.add_curves([K]*n);h.attributes['position'].data.foreach_set('vector',V.astype('f').ravel());a=h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.tile(rad*np.array([1.1,1.1,.95,.6]),n).astype('f'))
    c=np.clip(col(P)*R.uniform(.82,1.12,n)[:,None],0,1);a=h.attributes.new('hc','FLOAT_COLOR','CURVE');a.data.foreach_set('color',np.c_[c,np.ones(n)].astype('f').ravel());m=mat('러그털',(.5,.4,.3),.9,attr='hc',sheen=.3);h.materials.append(m);o=bpy.data.objects.new('pile',h);bpy.context.collection.objects.link(o);return o
def plant(x,y,z,s=1.,seed=1):
    r=np.random.default_rng(seed);v,f=lathe([(.001,0),(.10,0),(.13,.05),(.15,.22),(.155,.24),(.135,.24),(.13,.20),(.001,.19)],48);o=add_mesh('pot',v*s,f,mat('화분',(.62,.58,.50),.4,coat=.3));o.location=(x,y,z);g=mat('잎',(.035,.13,.035),.4,coat=.25,sss=.05);g_=G(g);ob_=g_.n('TexCoord',3);g_.p(g_.b['Base Color'],g_.mix(g_.rng(g_.noise(ob_,9,4),.35,.7),(.028,.095,.030),(.075,.17,.045)));g_.bump(g_.noise(g_.map(ob_,(1,1,.2)),60,2),.3,.02);v,f=lathe([(.001,0),(.13,0)],32);add_mesh('soil',v*s,f,fabric('흙',(.045,.026,.016),0,60,1.)).location=(x,y,z+.205*s)
    for i in range(17):
        a=r.uniform(0,6.28);L=r.uniform(.35,.72)*s;t=np.linspace(0,1,14);sp=r.uniform(.18,.5);c=np.c_[np.cos(a)*sp*t**1.3*L,np.sin(a)*sp*t**1.3*L,t*L-.55*sp*t**2.4*L];w=.050*s*np.sin(np.pi*np.clip(t*.92+.06,0,1))**.8;sd=np.array([-np.sin(a),np.cos(a),0]);V=np.concatenate([c+sd*w[:,None],c+np.array([0,0,-.012*s]),c-sd*w[:,None]]);F=[]
        for k in range(13): F+=[(k,k+1,k+15,k+14),(k+14,k+15,k+29,k+28)]
        o=add_mesh('leaf',V,F,g);o.location=(x,y,z+.2*s)
def curtain(x0,x1,z0,z1,y,m,k=9,seed=0,amp=.045):
    """주름: 위는 촘촘히 집고 아래로 갈수록 벌어진다. 끝단은 바닥 쪽으로 물결"""
    n=420;nz=70;u=np.linspace(0,1,n);Z=np.linspace(0,1,nz);U,V=np.meshgrid(u,Z,indexing='ij');ph=U*k*2*np.pi+.9*np.sin(U*7+seed)+.35*np.sin(V*5+U*11+seed);w=np.sin(ph);w=np.sign(w)*np.abs(w)**.72
    A=amp*(.45+.75*V**.8)*(1+.35*np.sin(U*13+seed*2));Y=y+A*w+.010*np.sin(U*k*11.3+V*2)*(1-V*.5);X=x0+(x1-x0)*(.5+(U-.5)*(1+.10*V))+.012*np.sin(ph*1.+1.2)*(.3+V);zz=z1+(z0-z1)*V+.006*w*V;P=np.stack([X,Y,zz],-1).reshape(-1,3)
    o=add_mesh('cur',P,[(i*nz+j,(i+1)*nz+j,(i+1)*nz+j+1,i*nz+j+1) for i in range(n-1) for j in range(nz-1)],m);S_=o.modifiers.new('s','SOLIDIFY');S_.thickness=.004;return o
def sheer(name,c):
    """빛이 비치는 속커튼"""
    m=fabric(name,c,.3,500,.3,.04);t=m.node_tree;b=t.nodes['Principled BSDF'];o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];tr=t.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*c,1);mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.45;t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
def view(night):
    """창밖: 먼 산과 아파트 불빛(밤) / 아침 안개 낀 산과 지붕(낮)"""
    N=420;im=np.zeros((N,N,3));Y=np.linspace(0,1,N)[:,None];x=np.linspace(0,1,N)[None,:];R=np.random.default_rng(4);a,b=((.020,.034,.095),(.075,.075,.135)) if night else ((.46,.68,.95),(.92,.90,.80));im[:]=np.array(a)*(1-Y[...,None])+np.array(b)*Y[...,None]
    for k,(h0,c) in enumerate(((.58,(.030,.040,.085)),(.66,(.020,.028,.060))) if night else ((.56,(.58,.70,.76)),(.66,(.42,.55,.52)))): im[np.broadcast_to(Y,(N,N))>h0+.05*np.sin(x*(7+3*k)+k*2)+.02*np.sin(x*19+k)]=c
    for k in range(5):
        x0=int(N*(.02+.20*k+R.uniform(-.02,.02)));w=int(N*R.uniform(.11,.16));t=int(N*R.uniform(.60,.78));im[t:,x0:x0+w]=(.012,.015,.030) if night else (.66,.64,.58)
        for i in range(x0+5,x0+w-6,11):
            for j in range(t+8,N,14): im[j:j+6,i:i+6]=((.95,.62,.25) if R.random()<.34 else (.022,.028,.05)) if night else (.40,.48,.52)
    return cv2.GaussianBlur(im.astype('f'),(0,0),1.6)
def window(x,z,w,h,y,fm,sky,e):
    quad(w,h,(x,y+.02,z),imgmat('창밖',view(sky[0]<.3),.9,0,e))
    for a,b,c,d in ((0,h/2,w+.12,.07),(0,-h/2,w+.16,.08),(-w/2,0,.07,h),(w/2,0,.07,h),(0,0,.045,h),(0,h*.12,w,.035)): B(c,.07 if d!=h else .064,d,(x+a,y-.02,z+b),fm,.01)
    B(w+.20,.12,.03,(x,y-.05,z-h/2-.05),fm,.010)
def shell(wall,floor,base,W=5.4,Dp=1.9,H=2.6,rail=None):
    if rail: B(W,.028,.045,(0,Dp-.014,rail),base,.010);B(W,.018,.016,(0,Dp-.009,rail-.034),base,.005)
    B(W,.1,H,(0,Dp+.05,H/2),wall,.001);B(.1,6,H,(-W/2,Dp-3,H/2),wall,.001);B(.1,6,H,(W/2,Dp-3,H/2),wall,.001);B(W,7,.06,(0,Dp-3.4,-.03),floor,.001);B(W,7,.06,(0,Dp-3.4,H+.03),mat('천장',(.72,.69,.63),.9),.001)
    B(W,.03,.11,(0,Dp-.015,.055),base,.006);B(W,.05,.06,(0,Dp-.02,H-.04),base,.014);B(W,.030,.03,(0,Dp-.015,H-.085),base,.010);B(W,.05,.018,(0,Dp-.022,.012),base,.006)
def cam(w,spp,dof=2.6):
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.max_bounces=7;c.diffuse_bounces=4;c.sample_clamp_indirect=3
    sc.render.resolution_x=w;sc.render.resolution_y=w*16//9;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=.0
    ca=bpy.data.cameras.new('c');ca.sensor_fit='VERTICAL';ca.sensor_height=36;ca.lens=35;ca.shift_y=.12*1.0;ca.dof.use_dof=True;ca.dof.focus_distance=dof;ca.dof.aperture_fstop=1.1;o=bpy.data.objects.new('c',ca);bpy.context.collection.objects.link(o);o.location=(0,-2.6,.85);o.rotation_euler=(math.pi/2,0,0);sc.camera=o
WD=lambda:wood('원목',(.36,.17,.065),(.17,.070,.024));DK=lambda:wood('짙은나무',(.14,.055,.022),(.055,.020,.009))
def _peony(im,x,y,r,seed,c):
    """겹꽃: 잎 → 바깥·가운데·안쪽 꽃잎 → 꽃술"""
    R=np.random.default_rng(seed);t=R.uniform(0,6.28);e=lambda px,py,a,b,ang,col: _E(im,(px,py),(a,b),col,math.degrees(ang)) if -r<px<im.shape[1]+r and -r<py<im.shape[0]+r else None
    for a in (t+.4,t+2.6,t+4.5): e(x+1.12*r*math.cos(a),y+1.12*r*math.sin(a),.46*r,.19*r,a,(.10,.23,.09));e(x+1.12*r*math.cos(a),y+1.12*r*math.sin(a),.38*r,.03*r,a,(.24,.38,.17))
    for n,d,a_,b_,col,o in ((8,.62,.40,.34,c[0],0),(7,.40,.32,.27,c[1],.4),(5,.20,.24,.19,c[2],.1)):
        for k in range(n):
            a=t+o+k*2*math.pi/n;px,py=x+d*r*math.cos(a),y+d*r*math.sin(a);e(px,py,a_*r*1.06,b_*r*1.06,a,[v*.72 for v in col]);e(px,py,a_*r,b_*r,a,[v*R.uniform(.93,1.07) for v in col])
    e(x,y,.13*r,.13*r,0,(.78,.50,.12))
def quilt(bx,m_n=2048,dents=()):
    """목화솜 이불: 칸칸이 부푼 누비, 흰 깃, 팥색 선, 옆으로 흘러내린 자락. dents=[(x,y,반지름,깊이)] 눌린 자리(+방사 주름)"""
    X0,X1,Y0,Y1=bx-1.27,bx+1.27,-.34,1.28;W_,H_=m_n,int(m_n*(Y1-Y0)/(X1-X0));cl=.17
    base=np.array([.70,.59,.43]);im=np.ones((H_,W_,3))*base;pm=W_/(X1-X0);gx=(np.arange(W_)/pm+X0-bx)/cl;gy=(Y1-np.arange(H_)/pm)/cl
    for i in range(int(gx[0])-1,int(gx[-1])+2):
        for j in range(int(gy[-1])-1,int(gy[0])+2):
            X,Y,k=((i+.5)*cl+bx-X0)*pm,(Y1-(j+.5)*cl)*pm,i*31+j+999
            if (i+j)%2==0: _peony(im,X,Y,.072*pm if (i-j)%4==0 else .058*pm,k,((.50,.022,.105),(.66,.10,.20),(.78,.30,.34)) if (i-j)%4==0 else ((.60,.11,.10),(.74,.26,.18),(.82,.46,.32)))
            else: _peony(im,X,Y,.022*pm,k,((.56,.05,.13),(.72,.20,.26),(.80,.40,.38)))
    sx=np.abs(gx-np.round(gx))*cl;sy=np.abs(gy-np.round(gy))*cl;st=np.exp(-(np.minimum(sx[None,:],sy[:,None])/.0035)**2);im*=1-.30*st[...,None]
    k=int((Y1-1.045)*pm);im[:k]=(.50,.030,.105);im[k:k+int(.016*pm)]=(.74,.66,.50);im[-int(.05*pm):]=(.50,.030,.105)
    m=fabric('이불',(.5,.5,.5),.45,330,.35);g=G(m);ob=g.n('TexCoord',3);g.p(g.b['Base Color'],g.mix(1.,g.img(im,g.n('TexCoord',2),'이불'),g.gray(g.rng(g.noise(ob,5,5),.3,.7,.84,1.10)),'MULTIPLY'))
    def q(P):
        u=P[:,0]-bx;y=P[:,1];s_=np.sign(u);a=np.abs(u);top=.835;d=np.clip(a-top,0,None);R_=.075;th=np.clip(d/R_,0,np.pi/2*.94);dn=np.clip(d-R_*np.pi/2*.94,0,None);f=np.clip(.13-y,0,None);tf=np.clip(f/R_,0,np.pi/2*.94);fn=np.clip(f-R_*np.pi/2*.94,0,None)
        x=np.minimum(a,top)+R_*np.sin(th);da=R_*(1-np.cos(th))+dn;db=R_*(1-np.cos(tf))+fn;z=.615-np.maximum(da,db)-.25*np.minimum(da,db);y_=np.maximum(y,.13)-R_*np.sin(tf);nz=np.cos(th)*np.cos(tf);nx=np.sin(th);ny=-np.sin(tf)
        puff=.030*(np.abs(np.sin(np.pi*u/cl))*np.abs(np.sin(np.pi*y/cl)))**.55*np.where(y>1.045,.35,1)*(1+.35*noise(P*3,1.5,2))
        wr=.020*noise(P*np.array([2.2,2.2,0]),1.6,3)+.010*noise(P*np.array([6,4,0]),1.5,8)
        h=puff+wr+.045*np.exp(-((y-1.10)/.10)**2)                                     # 깃을 접어 올린 두께
        for X,Y,r_,dp in dents: e=np.hypot(P[:,0]-X,y-Y);an=np.arctan2(y-Y,P[:,0]-X);h-=dp*np.exp(-(e/r_)**2);h+=.010*np.sin(an*9+2*noise(P*2,1,4))*np.exp(-((e-r_*1.15)/(r_*.45))**2)
        fold=(.030*np.sin(y*15+2.5*noise(P*1.5,1,4)))*np.clip(dn*4,0,1)+.05*np.clip(dn*3,0,1);ff=(.030*np.sin(u*14+2*noise(P*1.5,1,6)))*np.clip(fn*4,0,1)
        return np.stack([bx+s_*(x+nx*h+fold),y_+ny*h-ff,z+nz*h],1)
    o=cloth_grid(X0,X1,Y0,Y1,q,m,340);u=np.linspace(0,1,340);U,V=np.meshgrid(u,u,indexing='ij');setuv(o,np.stack([U,V],-1).reshape(-1,2));S_=o.modifiers.new('s','SOLIDIFY');S_.thickness=.028;S_.offset=-1;return o
def pillow(w,d,h,loc,m,rot,dent=.05):
    """머리 자국이 난 베개 + 가장자리 선"""
    o=cushion(w,d,h,loc,m,rot);n=len(o.data.vertices);v=np.empty(n*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);r2=(v[:,0]/(w*.27))**2+(v[:,1]/(d*.30))**2;an=np.arctan2(v[:,1],v[:,0]);v[:,2]+=np.where(v[:,2]>0,-dent*np.exp(-r2)+.007*np.sin(an*11)*np.exp(-((np.sqrt(r2)-1.35)/.4)**2),0);setv(o,v)
    t=np.linspace(0,2*np.pi,90);c,s_=np.cos(t),np.sin(t);p=np.c_[np.sign(c)*np.abs(c)**(2/3.2)*w*.5,np.sign(s_)*np.abs(s_)**(2/3.2)*d*.5,0*t];vv,f=tube(p,np.full(90,.006),8,cap=False);q=add_mesh('pipe',vv,f,fabric('선',(.30,.065,.050),.2));q.location=loc;q.rotation_euler=rot
def hall():
    """밤 복도: 가운데 살짝 열린 방문 틈으로 노란 불빛. 벽시계·콘솔·청자·가족사진"""
    y=1.9;bs=WD();wl=paper('벽지',(.33,.31,.255),(.47,.42,.33),rail=.88,low=(.235,.215,.180));shell(wl,wood('마루',(.33,.155,.06),(.18,.075,.028),1,.28,.16),bs,rail=.88)
    dw,dh=.92,2.04;x=.10;glow=mat('불빛',(1,.60,.24),.9,emit=7);v=np.array([(-dw/2,0,0),(dw/2,0,0),(dw/2,0,dh),(-dw/2,0,dh)],float);o=add_mesh('glow',v,[(0,1,2,3)],glow,smooth=False);o.location=(x,y-.012,0)
    for a in (-1,1): B(.11,.09,dh,(x+a*(dw/2+.05),y-.03,dh/2),bs,.014);B(.035,.10,dh,(x+a*(dw/2+.018),y-.034,dh/2),bs,.010)
    B(dw+.25,.105,.12,(x,y-.034,dh+.06),bs,.016);B(dw+.33,.13,.030,(x,y-.045,dh+.13),bs,.012);B(dw,.12,.022,(x,y-.05,.011),bs,.008)
    e=empty('door',(x+dw/2,y-.05,0));dm=wood('문',(.42,.205,.085),(.27,.12,.045),.9,.42);ops=[]
    def D(w,d,h,loc,m=dm,r=.008): o=B(w,d,h,loc,m,r);o.parent=e;return o
    D(dw,.045,dh,(-dw/2,0,dh/2))
    for z,h in ((1.48,.78),(.55,.78)): D(.64,.045,h+.04,(-dw/2,-.020,z),dm,.02);D(.54,.05,h-.06,(-dw/2,-.026,z),bs,.022);D(.46,.05,h-.14,(-dw/2,-.034,z),dm,.022)
    br=mat('손잡이',(.55,.36,.12),.25,metal=1);D(.05,.03,.17,(-dw+.075,-.035,1.0),br,.01);v,f=tube(bez([(0,0,0),(0,-.05,0),(.02,-.06,0),(.12,-.055,0)],20),np.full(20,.011),12);h=add_mesh('hd',v,f,br,parent=e);h.location=(-dw+.075,-.04,1.02)
    e.rotation_euler=(0,0,.24)
    clock(-.69,1.56,y);frame(.89,1.62,.27,.31,y-.02,DK(),1,'solo',.03);frame(.93,1.24,.32,.25,y-.02,DK(),4,'hill',-.02)
    t=WD();tx=-.93;B(.80,.34,.035,(tx,1.68,.755),t,.012);[B(.045,.045,.74,(tx+a,1.68+b,.37),t,.010) for a in (-.36,.36) for b in (-.13,.13)];B(.74,.30,.14,(tx,1.69,.665),t);[B(.32,.02,.105,(tx+a,1.535,.665),t,.010) for a in (-.17,.17)]
    for a in (-.17,.17): v,f=lathe([(.001,0),(.012,.002),(.015,.012),(.009,.018),(.001,.02)],24);o=add_mesh('kn',v,f,br);o.rotation_euler=(math.pi/2,0,0);o.location=(tx+a,1.527,.665)
    n=72;tt=np.linspace(0,2*np.pi,n,endpoint=False);rr=.13+.010*np.abs(np.sin(tt*9));P=np.c_[rr*np.cos(tt),rr*.8*np.sin(tt),0*tt];add_mesh('doily',np.r_[P,[[0,0,.001]]],[(i,(i+1)%n,n) for i in range(n)],fabric('레이스',(.66,.62,.52),.2),smooth=False).location=(-.70,1.66,.7745)
    celadon(-.70,1.66,.775,.80);twigs(-.70,1.66,.97);plant(-1.22,1.66,.773,.5,3)
    light((x-.32,y-.10,1.0),(x-.55,-1.2,.2),42,.35,(1,.58,.24));light((x-.36,y-.25,.5),(x-.8,-.5,0),14,.2,(1,.58,.24))
    light((-1.8,-2.2,2.45),(0,1.2,.8),62,1.6,(.38,.52,1));light((2.0,-1.0,2.3),(.6,1.9,1.4),26,1.,(.45,.58,1));light((0,-2.4,1.6),(0,1.9,1.2),16,2.,(.55,.62,.95))
def room():
    """밤 안방: 노란 장판, 자개 문갑, 누비이불 침대, 스탠드, 아파트 불빛 보이는 창"""
    y=1.9;bs=WD();wl=paper('벽지2',(.385,.315,.240),(.52,.41,.29));shell(wl,jangpan(),bs)
    window(-.92,1.72,.95,1.05,y-.03,bs,(.05,.09,.22),1.5);mo=mat('달',(1,.93,.72),.9,emit=5);v,f=lathe([(.001,0),(.075,0)],48);o=add_mesh('moon',v,f,mo);o.rotation_euler=(math.pi/2,0,0);o.location=(-.80,y-.020,2.02)
    cm=fabric('커튼',(.36,.125,.090),.5,260);curtain(-1.72,-1.36,.50,2.42,y-.14,cm,4.5);curtain(-.52,-.17,.50,2.42,y-.14,cm,4.5,2);v,f=tube(np.array([(-2.0,y-.14,2.44),(-.1,y-.14,2.44)]),np.full(2,.016),16);br=mat('봉',(.45,.30,.12),.3,metal=1);add_mesh('rod',v,f,br);v,f=lathe([(.001,-.03),(.02,-.022),(.028,0),(.02,.022),(.001,.03)],24);add_mesh('fin',v,f,br).location=(-.08,y-.14,2.44)
    [(add_mesh('ring',*tube(np.c_[.024*np.cos(np.linspace(0,6.28,20)),0*np.linspace(0,1,20),.024*np.sin(np.linspace(0,6.28,20))][:,[1,0,2]],np.full(20,.003),6),br),setattr(bpy.context.collection.objects[-1],'location',(a,y-.14,2.435))) for a in np.linspace(-.49,-.20,5)]
    hb=DK();bx=1.02;B(1.78,.08,1.02,(bx,1.83,.51),hb,.03);B(1.84,.11,.06,(bx,1.825,1.04),hb,.026);pad=fabric('쿠션머리',(.40,.27,.17),.4,200)
    for k in range(5): B(.305,.06,.40,(bx+(k-2)*.31,1.775,.80),pad,.028)
    B(1.62,1.62,.26,(bx,1.02,.22),hb,.02);B(1.58,1.56,.22,(bx,1.02,.44),fabric('매트',(.70,.66,.58),.2),.06)
    pm=fabric('베개',(.76,.71,.61),.4,380);pillow(.66,.42,.22,(bx-.42,1.53,.70),pm,(.50,0,.05));pillow(.66,.42,.22,(bx+.40,1.54,.70),pm,(.50,0,-.04));quilt(bx,dents=((bx-.38,.62,.24,.060),)+tuple((a,b,r*1.6,.09) for a,b,r in CTX['cast'] if abs(a-bx)<.8 and b>.1))
    scratcher((bx-.55,.80,.690),(0,.02,-.55));remote((bx-.20,.36,.655),.5)
    mungap(-1.60,.03,1.69);v,f=lathe([(.001,0),(.062,0),(.066,.012),(.034,.035),(.058,.085),(.066,.13),(.052,.18),(.020,.215),(.012,.23),(.012,.33),(.001,.33)],64);lx=-.10;o=add_mesh('lamp',v,f,mat('등',(.62,.55,.42),.25,coat=.8));o.location=(lx,1.70,.46)
    t=np.linspace(0,2*np.pi,96,endpoint=False);zz=np.linspace(0,1,12);P=np.stack([np.stack([(.165-.062*z_)*(1+.012*np.cos(t*24))*np.cos(t),(.165-.062*z_)*(1+.012*np.cos(t*24))*np.sin(t),0*t+.27+.23*z_],-1) for z_ in zz]).reshape(-1,3);sh=mat('갓',(1,.66,.34),.8,emit=2.2);o=add_mesh('shade',P,[(i*96+j,i*96+(j+1)%96,(i+1)*96+(j+1)%96,(i+1)*96+j) for i in range(11) for j in range(96)],sh);o.location=(lx,1.70,.46)
    for r_,z_ in ((.168,.27),(.106,.50)): v,f=tube(np.c_[r_*np.cos(np.linspace(0,6.283,60)),r_*np.sin(np.linspace(0,6.283,60)),0*np.linspace(0,1,60)],np.full(60,.005),8,cap=False);add_mesh('hem',v,f,cm).location=(lx,1.70,.46+z_)
    light((lx,1.70,.88),None,17,.07,(1,.62,.30),'POINT');light((lx,1.42,1.05),(lx,1.9,1.3),4,.2,(1,.62,.30));medicine(-.46,1.64,.46);cup(-.33,1.60,.46);celadon(-.72,1.72,.46,.9)
    frame(.72,1.66,.50,.39,y-.02,DK(),2,'couple',.02)
    light((-1.3,-2.3,2.4),(0,1.5,.8),70,1.8,(.62,.62,.95));light((1.5,-1.3,2.45),(-.1,.3,.2),66,.50,(1,.76,.50));light((0,-2.4,1.5),(0,1.9,1.),11,2.,(1,.82,.66))
def living():
    """아침 거실: 소파, 무릎담요, 창, 화분, 큰 숫자 달력, 가족사진, 털 러그"""
    y=1.9;wl=paper('벽지3',(.56,.505,.41),(.68,.59,.46));bs=wood('밝은나무',(.50,.29,.13),(.33,.17,.07));shell(wl,wood('마루',(.43,.235,.10),(.29,.14,.056),1,.25,.16),bs)
    window(-.95,1.62,1.35,1.25,y-.03,wood('흰틀',(.74,.70,.62),(.68,.64,.56),1.,.5,wear=.3),(.62,.82,1),3.4);sm=sheer('속커튼',(.80,.76,.67));curtain(-1.95,-1.55,.12,2.42,y-.13,sm,5);curtain(-.52,-.10,.12,2.42,y-.13,sm,6,3);cm=fabric('겉커튼',(.42,.235,.165),.5,240);curtain(-.16,.10,.12,2.42,y-.17,cm,3.2,5,.05);br=mat('봉',(.45,.30,.12),.3,metal=1);v,f=tube(np.array([(-2.1,y-.15,2.44),(.16,y-.15,2.44)]),np.full(2,.018),16);add_mesh('rod',v,f,br);v,f=lathe([(.001,-.035),(.022,-.025),(.032,0),(.022,.025),(.001,.035)],24);add_mesh('fin',v,f,br).location=(.17,y-.15,2.44)
    so=fabric('소파',(.135,.215,.170),.5,210,.5,.14);sx=.80;pp=fabric('소파선',(.085,.140,.112),.3);B(2.1,.78,.20,(sx,1.40,.24),so,.05);B(2.12,.24,.66,(sx,1.74,.60),so,.10)
    for a in (-1.02,1.02): B(.24,.84,.44,(sx+a,1.37,.42),so,.105)
    for a in (-.46,.46):
        o=cushion(.93,.76,.27,(sx+a,1.31,.45),so);o=cushion(.92,.62,.30,(sx+a,1.57,.76),so,(1.25,0,0));t=np.linspace(0,2*np.pi,90);c,s_=np.cos(t),np.sin(t)
        for w,d,loc,ro in ((.93,.76,(sx+a,1.31,.45),(0,0,0)),(.92,.62,(sx+a,1.57,.76),(1.25,0,0))): p=np.c_[np.sign(c)*np.abs(c)**(2/3.2)*w*.502,np.sign(s_)*np.abs(s_)**(2/3.2)*d*.502,0*t];v,f=tube(p,np.full(90,.007),8,cap=False);o=add_mesh('pipe',v,f,pp);o.location=loc;o.rotation_euler=ro
    for a in (-.90,.90): v,f=lathe([(.001,0),(.020,0),(.028,.14),(.001,.14)],24);add_mesh('leg',v,f,mat('다리',(.12,.05,.02),.4,coat=.4)).location=(sx+a,1.08,0)
    pillow(.42,.42,.17,(sx-.30,1.30,.74),fabric('쿠션1',(.60,.33,.29),.5,240),(1.12,.1,.10),.03);pillow(.40,.40,.16,(sx+.62,1.32,.73),fabric('쿠션2',(.62,.55,.42),.5,240),(1.15,-.1,-.12),.03)
    # 무릎담요: 등받이에서 방석까지 늘어뜨린 굵은 뜨개
    N=512;im=np.ones((N,N,3))*np.array([.66,.60,.48]);Y_=np.arange(N)/N
    for a,b,c in ((.10,.16,(.50,.20,.17)),(.19,.21,(.115,.215,.170)),(.80,.86,(.50,.20,.17)),(.89,.91,(.115,.215,.170))): im[int(a*N):int(b*N)]=c
    xx=np.arange(N)/N;kn=np.abs(np.sin(xx*np.pi*30+.9*np.abs(np.sin(Y_*np.pi*44))[:,None]));im*=(.62+.38*kn)[...,None];bm=fabric('담요',(.6,.5,.4),.6,150,.5);g=G(bm);uv=g.n('TexCoord',2);c=g.img(im,uv,'담요');g.p(g.b['Base Color'],c);g.bump(g.img(np.repeat(kn[...,None],3,2),uv,'담요결'),.8,.03)
    ph=np.array([[1.90,.86],[1.86,1.02],[1.77,1.105],[1.66,1.115],[1.53,1.05],[1.43,.92],[1.375,.78],[1.32,.655],[1.15,.630],[.95,.612],[.885,.54],[.875,.40]]);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ph,axis=0),axis=1))];L_/=L_[-1]
    def bl(P): v=P[:,1];return np.c_[P[:,0]+.02*np.sin(v*7)+.012*np.sin(v*23),np.interp(v,L_,ph[:,0])-.010*noise(P*4,1.5,3),np.interp(v,L_,ph[:,1])+.012*np.sin(P[:,0]*42+2*v)+.012*noise(P*5,1.5,4)]
    o=cloth_grid(-.02,.36,0,1,bl,bm,130);u=np.linspace(0,1,130);U,V=np.meshgrid(u,u,indexing='ij');setuv(o,np.stack([U,V],-1).reshape(-1,2));S_=o.modifiers.new('s','SOLIDIFY');S_.thickness=.012;S_.offset=1
    frame(.57,1.68,.54,.42,y-.02,bs,2,'family',.015);calendar(1.09,1.66,y);plant(-.98,1.52,0,1.35,7);plant(2.1,1.5,0,1.2,9)
    n=26000;rc=lambda P:np.where((np.abs(np.hypot(P[:,0]/1.17,(P[:,1]-.35)/.73)-.86)<.035)[:,None],np.array([.50,.27,.21]),np.array([.66,.57,.43]))
    rm=fabric('러그바탕',(.30,.25,.18),.2,90,1.);v,f=lathe([(.001,.010),(1.15,.010),(1.17,.004),(1.17,0)],96);o=add_mesh('rug',v,f,rm);o.location=(0,.35,0);o.scale=(1,.62,1)
    def spot(R,n): r=np.sqrt(R.random(n));t=R.uniform(0,6.283,n);return np.c_[1.17*r*np.cos(t),.35+.725*r*np.sin(t),0*r+.008]
    pile(spot,n*3,.026,rc,rad=.0024)
    s=bpy.data.lights.new('sun','SUN');s.energy=0;s.angle=.03;o=bpy.data.objects.new('sun',s);bpy.context.collection.objects.link(o)
    light((-.95,1.6,1.65),(-.5,-1,.4),80,1.2,(.92,.95,1));light((-1.6,-2.2,2.45),(0,1.5,.9),75,2.,(1,.93,.82));light((1.9,-1.4,2.4),(.6,1.6,.7),62,1.6,(1,.88,.72))
def front(n,ca,SC,E,frame_):
    """카메라 바로 앞 흐릿한 전경(엿보는 문설주·커튼 자락·화분 잎). 화면 자리 고정, close 는 없음. film.camera 뒤에 부른다"""
    if frame_ not in('full','wide','mid'): return
    old=set(bpy.data.objects);c=Vector((ca.location.x/SC,ca.location.y/SC,(ca.location.z+5.2)/SC));D=.38;hw=D*(36*9/16/ca.data.lens)/2;hh=D*18/ca.data.lens;zc=c.z+ca.data.shift_y*2*hh
    def drape(sd,col,w,A):                                   # w: 화면 폭 비율, A: 가장자리 출렁임
        z=np.linspace(0,1,60);u=np.linspace(0,1,40);Z,U=np.meshgrid(z,u,indexing='ij');ed=hw*(1-2*w-2*A*np.sin(Z*4.2+.6)-.6*A*np.sin(Z*11));X=c.x+sd*(ed+U*.10);Y=c.y+D+.006*np.sin(U*26+Z*3);add_mesh('front',np.stack([X,Y,zc-hh*1.3+Z*hh*2.6],-1).reshape(-1,3),[(i*40+j,(i+1)*40+j,(i+1)*40+j+1,i*40+j+1) for i in range(59) for j in range(39)],mat('앞자락',col,.9))
    if n=='hall': drape(-1,(.022,.012,.010),.025,.010)
    elif n=='room': drape(1,(.060,.013,.012),.030,.018)
    else: drape(-1,(.10,.055,.035),.022,.014)
    for o in set(bpy.data.objects)-old:
        if not o.parent: o.parent=E
if __name__=='__main__':
    n,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];reset();cam(w,spp);globals()[n]();shot(out)
