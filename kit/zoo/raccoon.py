"""소곤수첩 — 너구리 아저씨(돈 빌리는 친구·말재간꾼). 베이지 체크 헌팅캡, 겨자갈색 블레이저, 흰 셔츠, 느슨한 초록 넥타이, 볼록한 배.
deer.py/bear.py 와 같은 pose 키 + curl(손가락 0 쫙~1 주먹). 모르는 키는 무시한다. 모든 모양은 이 파일 안에서"""
from zoo import *
from scipy.spatial import cKDTree
GB=np.array([.105,.054,.028]);GL=np.array([.215,.135,.080]);MASK=np.array([.016,.0085,.0055]);PALE=np.array([.58,.415,.27]);DKB=np.array([.040,.022,.013])
HS=.96;HZ=.07;FT=5.20;HIP=-2.80                          # 머리 배율·머리 중심·발바닥·허리 축
EY=(.350,-.545,.00);ER=.215
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def groove(k,w): return np.exp(-(k/w)**2)
def rid(P,f,seed,oc=2): return np.clip(1-np.abs(noise(P,f,seed,oc))*2.6,0,1)**1.6
def box(P,c,h,r): q=np.abs(P-np.array(c))-np.array(h)+r;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def sdbox(x,y,cx,cy,w,h,r): qx=np.abs(x-cx)-w+r;qy=np.abs(y-cy)-h+r;return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def ray(f,o,d,t1=3.,n=900): o=np.array(o,float);d=np.array(d,float);d/=np.linalg.norm(d);t=np.linspace(0,t1,n);v=f(o+t[:,None]*d);i=int(np.argmax(v<0));return o+t[i]*d
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(np.asarray(v));F+=[tuple(int(i)+o for i in x) for x in f];o+=len(v)
    return np.concatenate(V),F
def gridf(n,m,wrap=False,flip=False):
    f=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n-1) for j in range(m if wrap else m-1)];return [x[::-1] for x in f] if flip else f
def slab(o,i):
    """두께 있는 천: 겉 격자 o (n,m,3), 안 격자 i → 닫힌 판"""
    n,m=o.shape[:2];N=n*m;f=gridf(n,m);g=[tuple(N+k for k in x[::-1]) for x in f];r=[(k,k+1) for k in range(m-1)]+[(k*m+m-1,(k+1)*m+m-1) for k in range(n-1)]+[(N-1-k,N-2-k) for k in range(m-1)]+[((n-1-k)*m,(n-2-k)*m) for k in range(n-1)]
    return np.concatenate([o.reshape(-1,3),i.reshape(-1,3)]),f+g+[(a,b,b+N,a+N) for a,b in r]
def tabs(z,v,n=400,it=50):
    zz=np.linspace(z[0],z[-1],n);o=np.interp(-zz,-np.array(z),v)
    for _ in range(it): o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
    return zz,o
# ---------- 머리
def headsdf(P):
    Q=ab(P);d=ell(Q,(0,.08,.12),(.82,.80,.78));d=smin(d,ell(Q,(.44,-.10,-.30),(.46,.55,.46)),.25)
    d=smin(d,ell(Q,(0,-.60,-.14),(.17,.44,.25),(.30,0,0)),.18);d=smin(d,ell(Q,(0,-.76,-.42),(.33,.50,.27)),.15)
    d=smin(d,ell(Q,(.145,-1.05,-.415),(.195,.225,.165)),.08);d=smin(d,ell(Q,(.36,-.56,.30),(.28,.20,.11)),.13)
    d=smin(d,ell(Q,(EY[0],EY[1]+.03,EY[2]),(ER*1.17,ER*1.10,ER*1.12)),.10);d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.20,EY[2]),(.215,.22,.185)),.05)
    d=smin(d,ell(Q,(0,-.70,-.665),(.31,.41,.17)),.13);return smax(d,-cav(P),.03)
def lipz(x): return -.560+.75*np.clip(x,0,.45)**2.0
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lipz(x))-.046*np.clip(1.12-x/.40,.02,1),P[:,1]+.36),x-.405)
JP=np.array([0,-.10,-.42])
def jawW(P): x=np.abs(P[:,0]);zc=lipz(x);return ss(-.20,-.60,P[:,1])*ss(zc+.032,zc-.032,P[:,2])*ss(.55,.36,x)
J0,J1=-.085,.60
SMK=(.72,1.45)                                           # 한쪽 입꼬리가 더 올라간 능글맞은 웃음
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=J0+q['jaw']*J1;c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        sm=q['smile'];sm=min(1.30+.12*(i*2-1),sm*SMK[i]) if sm>0 else sm
        g=G(P,(sd*.37,-.78,-.47),(.16,.32,.14));o+=g[:,None]*np.array([sd*.095,.045,.175])*sm
        g=G(P,(sd*.56,-.50,-.24),(.25,.3,.16));o+=g[:,None]*np.array([sd*.03,-.055,.065])*max(0,sm)
        g=G(P,(sd*.37,-.62,.30),(.26,.4,.13));o[:,2]+=g*.095*q['brow'][i];inn=np.clip((.38-sd*P[:,0])/.24,-1,1);o[:,2]+=g*inn*(.095 if q['tilt'][i]>0 else .125)*q['tilt'][i];o[:,1]-=g*.02*abs(q['tilt'][i])
        g=G(P,(sd*.54,-.45,-.40),(.28,.38,.24));o[:,0]+=sd*g*.13*q['puff'];o[:,1]-=g*.06*q['puff']
    return o
def muz(P): d=ell(ab(P),(0,-.98,-.50),(.44,.62,.36));return ss(.05,-.06,d+.02*noise(P,9,4))*ss(-.35,-.60,P[:,1])
def maskw(P):
    """눈가 검은 무늬: 눈을 감싸고 바깥 아래로 처진 물방울"""
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n=.03*noise(P,7,14);u,v=x-.40,z+.03;c,s=math.cos(-.72),math.sin(-.72);a=c*u+s*v;b=-s*u+c*v;d=np.hypot((a-.085)/.36,b/.24)
    return ss(1.10,.88,d+n)*ss(.12,-.12,y)
def headcol(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,3.6,3);n2=noise(P*np.array([1,1,.5]),14,4);fr=ss(.10,-.30,y)
    c=GB+(GL-GB)*ss(-.35,.60,.55*n1+.55*n2)[:,None]
    br=np.exp(-((x-.36)/.33)**2-((z-.285-.10*np.cos((x-.3)*3)+.09)/.105)**2)*fr;c=c+(PALE*.92-c)*(.95*np.clip(br*1.35,0,1))[:,None]             # 눈썹 위 밝은 띠
    ck=ss(.50,.74,x)*ss(.16,-.10,z)*ss(-.95,-.55,z)*ss(.02,-.38,y+.06*n1);c=c+(PALE*.80-c)*(.85*ck*(.8+.2*n2))[:,None]                                  # 볼 옆 밝은 털
    st=ss(.13,.03,x+.02*n2)*ss(-.05,.25,z)*fr;c=c+(DKB*1.6-c)*(.60*st)[:,None]
    m=muz(P);c=c+(PALE*(1+.08*n1)[:,None]-c)*m[:,None];nb=ss(.17,.06,x)*ss(-.55,-.80,y)*ss(-.34,-.20,z);c=c+(GB*.9-c)*(.75*nb)[:,None]           # 콧등은 회갈색
    k=maskw(P)*(1-.85*m);c=c+(MASK*(1.3+.5*n2)[:,None]-c)*np.clip(k,0,1)[:,None]
    ll=ss(.034,.012,np.abs(z-lipz(x)))*ss(.42,.36,x)*ss(-.5,-.65,y);c=c+(np.array([.045,.014,.010])-c)*(.88*ll)[:,None];ph=ss(.020,.006,x)*ss(-.58,-.54,z)*ss(-.40,-.44,z)*ss(-.9,-1.05,y);return c*(1-.7*ph[:,None])
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=.125+.23*ss(.46,.82,x)*ss(.22,-.18,z)*ss(-.62,-.15,y)+.08*ss(-.45,-.75,z)*ss(-.6,-.35,y);L*=1-.45*ss(-.40,-.75,y)
    e=np.hypot(x-EY[0],z-EY[2]);L*=1-.55*ss(.38,.25,e)*ss(-.1,-.4,y);m=muz(P);L=L*(1-m)+.036*m;L*=1-.75*ss(.42,.55,z-.10*np.clip(y,0,1));return np.maximum(L,.026)
def headflow(P): x=np.abs(P[:,0]);F=P-np.array([0,-1.15,-.10]);F[:,0]*=1.35;F[:,2]+=-.30*ss(.4,.8,x);F[:,2]-=.6*ss(-.45,-.7,P[:,2]);return F
# ---------- 몸 단면표
Z_=[-.70,-.84,-.95,-1.06,-1.25,-1.55,-1.90,-2.25,-2.52,-2.76,-2.95,-3.08]
zS,sX=tabs(Z_,[.29,.33,.45,.60,.70,.74,.79,.83,.82,.76,.72,.70]);_,sF=tabs(Z_,[.29,.32,.37,.43,.51,.63,.82,.96,.94,.70,.55,.50]);_,sB=tabs(Z_,[.29,.32,.35,.40,.45,.46,.45,.45,.47,.50,.50,.48])
ZJ=[-.76,-.86,-.95,-1.06,-1.25,-1.55,-1.90,-2.25,-2.60,-2.85,-3.02,-3.10]
zJ,jX=tabs(ZJ,[.37,.47,.62,.76,.84,.85,.875,.905,.92,.93,.94,.94],400,30);_,jF=tabs(ZJ,[.37,.40,.46,.52,.60,.71,.87,1.00,1.01,.95,.91,.89]);_,jB=tabs(ZJ,[.37,.40,.44,.48,.53,.54,.53,.54,.58,.61,.63,.64])
YC=.05
def surf_(A,Z,zt,X,F,B,d=0.):
    g=lambda t:np.interp(-Z,-zt,t);ca,sa=np.cos(A),np.sin(A);h=.5-.5*np.tanh(sa*4);ry=g(F)*h+g(B)*(1-h);return np.stack([ca*(g(X)+d),sa*(ry+d)+YC,Z+0*A],-1)
def shirt(A,Z,d=0.): return surf_(A,Z,zS,sX,sF,sB,d)
def coat(A,Z,d=0.): return surf_(A,Z,zJ,jX,jF,jB,d)
def on(fn,x,z,off=0.):
    """앞면에서 (x,z) 를 지나는 표면 점과 법선"""
    x,z,off=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float),np.asarray(off,float));sh=x.shape;x,z,off=x.ravel(),z.ravel(),off.ravel();X=np.interp(-z,-(zS if fn is shirt else zJ),sX if fn is shirt else jX);A=-np.pi/2+np.arcsin(np.clip(x/X,-.985,.985))
    p=fn(A,z);e=1e-3;N=np.cross(fn(A+e,z)-p,fn(A,z+e)-p);N/=np.linalg.norm(N,axis=1)[:,None];N*=np.sign((N*(p-[0,YC,0])*[1,1,0]).sum(1))[:,None];return (p+N*off[:,None]).reshape(*sh,3),N.reshape(*sh,3)
def frontx(z): return np.interp(-z,[.76,1.02,1.45,1.95,2.30,2.62,2.85,3.0,3.10],[.16,.20,.25,.31,.36,.42,.49,.58,.74])          # 블레이저 앞 여밈선
# ---------- 천 재질: 정점 실수 속성 u,v(천 결 좌표) k(봉제선 거리)
def fattr(o,**k):
    for n,v in k.items(): a=o.data.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',np.asarray(v).astype('f').ravel())
def fabric(name,A,B,f=70.,kind='tweed',rough=.85,sheen=.3,amt=.5,bump=.35,seamc=.45):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Sheen Roughness'].default_value=.4;b.inputs['Specular IOR Level'].default_value=.3
    def mt(op,*a):
        x=N.new('ShaderNodeMath');x.operation=op
        for i,v in enumerate(a):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: nt.links.new(v,x.inputs[i])
        return x.outputs[0]
    def at(n): x=N.new('ShaderNodeAttribute');x.attribute_name=n;return x.outputs['Fac']
    def mix(f,a,c,bl='MIX'):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=bl
        if isinstance(f,(int,float)): x.inputs[0].default_value=f
        else: nt.links.new(f,x.inputs[0])
        for i,v in ((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: nt.links.new(v,x.inputs[i])
        return x.outputs[2]
    u,v,k=at('u'),at('v'),at('k');s=lambda x:mt('SINE',x)
    if kind=='tweed': zig=mt('PINGPONG',mt('MULTIPLY',u,1.),.034);h=s(mt('MULTIPLY',mt('ADD',v,zig),f*2.2))          # 헤링본
    elif kind=='twill': h=s(mt('MULTIPLY',mt('ADD',u,v),f*2.))
    else: h=mt('MULTIPLY',s(mt('MULTIPLY',u,f*2.)),s(mt('MULTIPLY',v,f*2.)))
    h01=mt('ADD',mt('MULTIPLY',h,.5),.5);col=mix(mt('MULTIPLY',h01,amt),A,B)
    if kind=='check':
        def bnd(x,p,c0,w): return mt('LESS_THAN',mt('ABSOLUTE',mt('SUBTRACT',mt('FRACT',mt('DIVIDE',mt('ADD',x,10.),p)),c0)),w)
        P=.235;w1=mt('ADD',bnd(u,P,.30,.15),bnd(v,P,.30,.15));col=mix(mt('MULTIPLY',w1,.42),col,(.30,.165,.070));w2=mt('MAXIMUM',bnd(u,P,.78,.028),bnd(v,P,.78,.028));col=mix(mt('MULTIPLY',w2,.75),col,(.115,.045,.022))
    if kind=='stripe': col=mix(mt('MULTIPLY',mt('LESS_THAN',mt('FRACT',mt('DIVIDE',mt('ADD',mt('ADD',u,v),10.),.135)),.17),.75),col,(.30,.27,.12))
    tc=N.new('ShaderNodeTexCoord')
    def nz(sc,d=4): x=N.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=d;nt.links.new(tc.outputs['Object'],x.inputs['Vector']);return x.outputs['Fac']
    col=mix(mt('MULTIPLY',nz(120),.30),col,tuple(x*.45 for x in A));seam=mt('LESS_THAN',mt('ABSOLUTE',k),.008);col=mix(mt('MULTIPLY',seam,1-seamc),col,tuple(x*.10 for x in A));st=mt('MULTIPLY',mt('LESS_THAN',mt('ABSOLUTE',mt('SUBTRACT',mt('ABSOLUTE',k),.035)),.0045),mt('GREATER_THAN',mt('FRACT',mt('MULTIPLY',mt('ADD',u,v),20.)),.35));col=mix(mt('MULTIPLY',st,.45),col,tuple(min(1,x*2.+.04) for x in B))
    nt.links.new(col,b.inputs['Base Color']);last=None
    for hh,stg,di in ((h01,bump,.006),(nz(7),.22,.035)):
        bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=stg;bp.inputs['Distance'].default_value=di;nt.links.new(hh,bp.inputs['Height'])
        if last: nt.links.new(last.outputs['Normal'],bp.inputs['Normal'])
        last=bp
    nt.links.new(last.outputs['Normal'],b.inputs['Normal']);return m
def push(p,c,r): d=(p-c)/r;n=np.linalg.norm(d);return p if n>=1 else c+d/max(n,1e-3)*r
# ---------- 꼬리
def tailc(sw,n=40):
    """등 아래에서 나와 옆으로 늘어졌다가 끝이 살짝 들린 꼬리 중심선. sw=-1~1 흔들림"""
    t=np.linspace(0,1,n);a=.62+.42*sw;x=np.sin(a*np.clip(t*1.5,0,1.2))*1.75*t**1.05;y=.52+.42*np.sin(t*2.2)-.15*t;z=-2.86-1.15*np.sin(t*2.05)*(1-.12*sw)+.52*t**2.4;return np.stack([x+.10*sw*np.sin(t*4),y,z],1)
def frames(c):
    T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];u=np.cross(T[0],[1,0,0.]);u/=np.linalg.norm(u);U=[u]
    for i in range(1,len(c)): u=U[-1]-T[i]*(U[-1]@T[i]);U.append(u/np.linalg.norm(u))
    U=np.array(U);return np.stack([U,np.cross(T,U),T],2)                                  # 열: U V T
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,.1,HIP),s.root);s.b=empty('b',(0,-.1,-HIP),s.up);s.nz=HZ-.95*HS;s.neck=empty('neck',(0,.06,s.nz),s.b);s.neck.scale=(HS,)*3;s.hd=empty('head',(0,-.10,.95),s.neck);s.brs=[]
        v,f=mesh_sdf(headsdf,(-1.1,-1.5,-1.0),(1.1,1.05,1.05),.021/(1 if q>.5 else .8));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.002,0,1)/.006)*(v[:,1]<-.34)*ss(.445,.40,np.abs(v[:,0]));col=headcol(v)*.80;col=col+(np.array([.10,.014,.013])-col)*np.clip(inn*1.3,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]])
        ms=lambda P:(cav(P)>.010)*(ell(ab(P),EY,(ER*1.03,)*3)>.0)*(ell(P,(0,-1.29,-.315),(.155,.13,.105))>0)*(1-.8*ss(.55,.68,P[:,2]-.12*P[:,1]))
        s.fur=Fur('hfur',v,f,int(230000*q),headlen,headcol,headflow,s.hd,mask=lambda P:ms(P)*(1+1.8*ss(-.2,-.7,P[:,1])),rad=.0034/q**.5,clump=.60,curl=.14,lie=lambda P:.60+.18*ss(-.4,-.8,P[:,1]));s.fw=jawW(s.fur.P)
        s.brows();s.earmake(q);s.nosemouth();s.eyemake(q);s.cap();s.body(q);s.armsmake(q);s.legsmake();s.tailmake(q);s.fxmake()
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def hair(s,name,P,rad,m,parent):
        n,K=P.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*n);cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(rad,(n,K)).astype('f').ravel())
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(m);return cu
    def setc(s,cu,P): cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());cu.update_tag()
    # ---------- 눈썹(숱 많고 바깥이 처진) + 수염
    def brows(s):
        r=np.random.default_rng(8);n=620;K=5;P=[];t=np.linspace(0,1,K)
        for sd in (-1,1):
            u=r.random(n);w=np.clip(r.normal(size=n)*.45,-1,1);th=.046*np.sin(np.pi*np.clip(u*.86+.12,0,1))**.6*(1-.25*u);x=.155+.40*u;z=.262+.080*np.sin(np.pi*(u*.70+.08))-.10*u**2+w*th
            dx=.085*r.uniform(.8,1.25,n);X=x[:,None]+dx[:,None]*t;Z=z[:,None]+(.030-.085*u)[:,None]*t;Y=s.surf(X.ravel(),Z.ravel()).reshape(X.shape)-.050-.030*np.sin(t*np.pi*.8);P.append(np.stack([sd*X,Y,Z],-1))
        s.bP=np.concatenate(P);s.bw=np.repeat(s.bP[:,:1],K,1).reshape(-1,3);s.bc=s.hair('brow',s.bP,.0072*np.array([1,1,.9,.65,.15]),mat('눈썹',(.020,.011,.008),.6),s.hd)
        W=[];K=7;t=np.linspace(0,1,K)[:,None]
        for sd in (-1,1):
            for i in range(5): p=np.array([sd*(.235+.015*(i%2)),-1.135+.05*i,-.40-.025*i]);W.append(p+np.array([sd*1.,.22,.05-.10*i])*t*(.52-.05*(i%2))+np.array([0,0,-.13])*t**2)
        s.hair('whisk',np.array(W),.0042*np.linspace(1,.15,K),mat('수염',(.10,.07,.05),.5),s.hd)
    def earmake(s,q):
        s.ears=[]
        for sd in (-1,1):
            e=empty('ear',(sd*.72,.10,.46),s.hd);b=lambda P,sd=sd:smax(ell(P,(sd*.07,.02,.16),(.235,.13,.255),(0,sd*.50,0)),-ell(P,(sd*.075,-.13,.165),(.165,.13,.185),(0,sd*.50,0)),.05);v,f=mesh_sdf(b,(-.45,-.3,-.25),(.45,.3,.55),.018)
            rr=lambda P,sd=sd:np.hypot((P[:,0]-sd*.075)*1.05,(P[:,2]-.165)*.95);ic=lambda P,rr=rr:ss(.0,-.05,P[:,1]+.10*rr(P))*ss(.215,.165,rr(P))
            cf=lambda P,ic=ic:(lambda c:c+(PALE*.75-c)*(ic(P)*.9)[:,None])(MASK*1.8+(GB*.7-MASK*1.8)*ss(.12,-.10,P[:,2])[:,None]);add_mesh('ear',v,f,mat('귀',rough=.7,attr='Col',spec=.2),col=cf(v)*.6,parent=e)
            fr=Fur('efur',v,f,int(26000*q),lambda P,ic=ic:.075+.05*ic(P),cf,lambda P:P-np.array([0,0,-.15]),e,rad=.0038/q**.5,seed=5+sd,clump=.5);s.ears.append((e,fr,sd))
    def nosemouth(s):
        nz=lambda P:smax(smin(ell(ab(P),(.072,-1.300,-.285),(.112,.095,.076)),ell(P,(0,-1.285,-.345),(.092,.085,.078)),.08),-ell(ab(P),(.092,-1.388,-.322),(.034,.048,.021),(0,.45,0)),.018)
        v,f=mesh_sdf(nz,(-.3,-1.5,-.5),(.3,-1.05,-.1),.0095);add_mesh('nose',v,f,mat('코',(.013,.010,.010),.28,bump=[('noise',60,.22,.008)],coat=.7),parent=s.hd)
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.64,-.625),(.235,.44,.085)),-ell(P,(0,-.80,-.525),(.012,.4,.030)),.05),(-.4,-1.2,-.85),(.4,-.1,-.4),.017);add_mesh('tongue',tv-JP,tf,mat('혀',(.60,.14,.14),.36,sss=.3,coat=.35),parent=s.jaw)
        tm=mat('이',(.86,.80,.68),.22,coat=.4,sss=.1);T=[]
        for i in range(8):
            a=(i-3.5)*.20;x=.255*math.sin(a);y=-.90-.225*math.cos(a);v,f=mesh_sdf(lambda P:box(P,(0,0,0),(.0245,.016,.043),.015),(-.04,-.04,-.06),(.04,.04,.06),.008);c,n=math.cos(a),math.sin(a);T.append((np.c_[v[:,0]*c-v[:,1]*n+x,v[:,0]*n+v[:,1]*c+y,v[:,2]+float(lipz(abs(x)))+.060],f))
        add_mesh('teeth',*join(T),tm,parent=s.hd);T=[]
        for i in range(6): a=(i-2.5)*.20;x=.215*math.sin(a);y=-.86-.20*math.cos(a);v,f=mesh_sdf(lambda P:box(P,(0,0,0),(.0205,.014,.034),.013),(-.04,-.04,-.05),(.04,.04,.05),.008);c,n=math.cos(a),math.sin(a);T.append((np.c_[v[:,0]*c-v[:,1]*n+x,v[:,0]*n+v[:,1]*c+y,v[:,2]+float(lipz(abs(x)))-.058]-JP,f))
        add_mesh('teethL',*join(T),tm,parent=s.jaw)
    # ---------- 눈(눈꺼풀은 사슴 공식: 감으면 반드시 만난다)
    def eyemake(s,q):
        s.eyes=[];wm=mat('흰자',(.88,.85,.79),.12,coat=.6,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.64
        lidm=mat('눈꺼풀',(.060,.034,.022),.7,sheen=.4,bump=[('noise',38,.4,.015)]);lash=mat('눈매선',(.005,.004,.003),.45);gl=mat('눈빛',(1,.97,.93),.3,emit=2.2)
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,s.IR,28);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/s.IR,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),28)
            for lon,lat,r in ((-.20,.24,.105),(.22,-.20,.040)):
                t=np.linspace(0,r,8);v,f=lathe([(max(1e-4,ER*1.020*math.sin(k)),ER*1.020*math.cos(k)) for k in t],28);M=np.array((Matrix.Rotation(lon,3,'Z')@Matrix.Rotation(-lat,3,'X')).to_3x3());v=np.c_[v[:,0],-v[:,2],v[:,1]]@M.T;add_mesh('glint',v,f,gl,parent=gz)
            eu,el=s.edges(-.30,-.55,0,0,sd);uf=s.lid();lu=add_mesh('lidU',s.lidv(1,eu),uf[0],lidm,parent=e);ll=add_mesh('lidL',s.lidv(-1,el),uf[1],lidm,parent=e);p,r=s.lashP(eu,sd);s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q),s.hair('lash',p,r,lash,e)))
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=.5;b.inputs['Specular IOR Level'].default_value=.3;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0]);e[0].position=.0;e[0].color=(.003,.002,.002,1);e[1].position=.50;e[1].color=(.003,.002,.002,1)
        for p,co in ((.55,(.065,.022,.007,1)),(.76,(.19,.068,.016,1)),(.90,(.075,.026,.008,1)),(.97,(.012,.006,.004,1)),(1.,(.02,.013,.01,1))): x=e.new(p);x.color=co
        n.links.new(r.outputs[0],b.inputs['Base Color'])
    NU,NV,LO=44,14,1.36
    def lid(s):
        nu,nv=s.NU,s.NV;o=[]
        for k in (1,-1):
            f=[]
            for a in range(nu-1):
                for b in range(nv-1): i=a*nv+b;j=i+nu*nv;f.append((i,i+nv,i+nv+1,i+1) if k>0 else (i,i+1,i+nv+1,i+nv));f.append((j,j+1,j+nv+1,j+nv) if k>0 else (j,j+nv,j+nv+1,j+1))
            for a in range(nu-1): i=a*nv+nv-1;j=i+nu*nv;f.append((i,i+nv,j+nv,j))
            o.append(f)
        return o
    def edges(s,lu,ll,cu,tilt,sd):
        """위·아래 눈꺼풀 끝 위도. 기본이 살짝 게슴츠레. cu>0 눈웃음(∩), tilt>0 슬픔(안쪽이 올라감)"""
        u=np.linspace(-1,1,s.NU);o=u*sd;lu0=lu;lu=-.30+(lu+.30)*(.87 if lu>-.30 else .55)+(.17*(1-ss(.2,.9,lu)) if lu>-.30 else .17);U=.56-(lu+.30)*.915;Lw=-.58+(ll+.55)*.34;g=np.clip(1-np.abs(u-.04*sd)**2.6/.70,0,1)**.62
        mid=-.10+.10*o+.06*np.clip(o,0,1)**2;arc=cu*(.40*(1-u*u)-.12);t=-tilt*o*(.22 if tilt>0 else .30);el=mid+(Lw-mid)*g+arc*.8+t*.5;eu=mid+(U-mid)*g+arc+t+.03*g*(1-o*.6);return np.maximum(eu,el+.012),el
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO;top=1.45*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (ER*1.085,ER*1.030): R_=R-(ER*.03)*(w>.97)*(R>ER*1.05)+(ER*.022*np.exp(-((w-.80)/.07)**2)*(-1) if R>ER*1.05 else 0);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lashP(s,eu,sd):
        ul=np.linspace(-1,1,s.NU);o=np.linspace(-.86,.90,40);u=o*sd;la=np.interp(u,ul,eu)+.010;lo=u*s.LO;R=ER*1.085;return np.stack([R*np.cos(la)*np.sin(lo),-R*np.cos(la)*np.cos(lo),R*np.sin(la)],-1)[None],np.interp(o,[-.86,-.6,0,.6,.90],[.002,.008,.0125,.013,.002])
    def lidfur(s,e,sd,q):
        out=[];eds=s.edges(.75,-.55,0,0,sd);F=s.lid()
        for k,ed in ((1,eds[0]),(-1,eds[1])):
            v=s.lidv(k,ed);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)]);f=f[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            c0=GB*.75 if k>0 else MASK*2.2;fr=Fur('lid',v,tr,int(6500*q),lambda P:.030+0*P[:,0],lambda P,c0=c0:c0+0*P,lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0032/q**.5,seed=60+k+sd,lie=.78,clump=.2)
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,ed);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k;out.append(fr)
        return out
    def lidfurpose(s,fr,ed):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.085;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None];fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    # ---------- 헌팅캡
    def cap(s):
        h=s.hat=empty('cap',(0,.08,.585),s.hd);h.rotation_euler=(-.05,-.05,-.05);cm=fabric('체크',(.56,.40,.235),(.70,.53,.34),62,'check',.9,.35,.45,.5)
        def crown(P):
            y=P[:,1];top=.430-.13*ss(.25,-.95,y);o=np.hypot(P[:,0]/.80,(y-.04)/.93);d=(o-1)*.80;r=np.clip(o,0,1);zt=top*np.sqrt(np.clip(1-r**3.2,0,1));d=smax(d,(P[:,2]-zt)*.8,.06);d=smax(d,-(P[:,2]+.10),.05);return smax(d,-ell(P,(0,.02,-.30),(.76,.80,.52)),.03)
        v,f=mesh_sdf(crown,(-.95,-1.05,-.2),(.95,1.1,.62),.019);v=v+.012*(noise(v*np.array([1,1,2.]),4,31)*ss(.02,.15,v[:,2]))[:,None]*(v/np.linalg.norm(v,axis=1)[:,None]);o=add_mesh('crown',v,f,cm,parent=h);sd=ss(.12,.02,v[:,2]);an=np.arctan2(v[:,1],v[:,0])
        zz=.43-v[:,2];fattr(o,u=v[:,0]+.8*zz*np.tanh(v[:,0]*3),v=v[:,1]+.9*zz*np.tanh(v[:,1]*4),k=np.where(v[:,2]>.10,np.minimum(np.abs(v[:,0]),9),9))
        v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.055,.055,.028)),(-.08,)*3,(.08,)*3,.012);v=v+[0,.10,.425];o=add_mesh('capbtn',v,f,cm,parent=h);fattr(o,u=v[:,0],v=v[:,1],k=v[:,0]*0+9)
        nu,nv=100,26;ph=np.linspace(-1,1,nu)[:,None];t=np.linspace(0,1,nv)[None]
        def brim(up):
            A=-np.pi/2+ph*1.02;R=np.hypot(.78*np.cos(A),.90*np.sin(A))-.06;e=.36*np.clip(1-np.abs(ph)**2.6,0,1)**.60;r=R+e*t;x=r*np.cos(A);y=r*np.sin(A)+.04;z=-.045-.055*e*t/.4-.095*(t*e/.4)**2-.24*np.abs(x)**2*(.35+.65*t);return np.stack([x,y,z+up*.021*np.sqrt(np.clip(1-((t-.9)/.1)**2*(t>.9),0,1))+0*x],-1)
        a_,b_=brim(1),brim(-1);v,f=slab(a_,b_);o=add_mesh('brim',v,f,cm,parent=h);w=np.tile((np.clip(1-t,0,1)*.40+.0*ph).ravel(),2);fattr(o,u=v[:,0],v=v[:,1],k=w-.012)
        s.capsdf=crown
    def addb(s,name,v,f,m,smooth=True,/,**uv):
        v=np.asarray(v,float);o=add_mesh(name,v,f,m,smooth,parent=s.b);s.brs.append((o,v))
        if uv: fattr(o,**{**dict(k=np.full(len(v),9.)),**uv})
        return o
    # ---------- 셔츠·넥타이·블레이저
    def body(s,q):
        wh=fabric('셔츠',(.70,.70,.70),(.80,.80,.80),95,'plain',.75,.15,.6,.25,.6);bl=s.bl=fabric('블레이저',(.165,.085,.024),(.30,.165,.050),92,'tweed',.92,.45,.60,.5);li=mat('안감',(.10,.045,.018),.6,sheen=.3);tie=fabric('넥타이',(.010,.052,.030),(.018,.080,.046),80,'stripe',.45,.25,.6,.35);lea=mat('벨트',(.135,.050,.020),.42,coat=.25,bump=[('noise',45,.30,.010)]);br=mat('놋쇠',(.62,.42,.17),.28,metal=1);bu=mat('단추',(.075,.032,.014),.3,coat=.5);pb=mat('자개',(.78,.76,.72),.25,coat=.5)
        nz,na=230,260;z=np.linspace(-.80,-2.90,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Z,A=np.meshgrid(z,a,indexing='ij');P=shirt(A,Z).reshape(-1,3);x=np.abs(P[:,0]);fr=(np.sin(A)<0).ravel();zz=Z.ravel()
        d=.012*noise(P*np.array([1,1,1.7]),3.6,21)+.020*(rid(P*np.array([1.2,1,2.4]),2.4,22)-.3)*ss(-1.2,-1.5,zz)+.028*(rid(P*np.array([2.4,1,.7]),2.6,23)-.3)*ss(-2.45,-2.70,zz)+.009*fr*(ss(.066,.058,x)-groove(x-.066,.007)*1.3);v=shirt(A,Z,d.reshape(Z.shape)).reshape(-1,3);s.addb('shirt',v,gridf(nz,na,True),wh,u=(A*.75).ravel(),v=zz,k=np.where(fr,x-.050,9))
        T=[]
        for z0 in (-1.02,-2.50,-2.66): c,N=on(shirt,0,z0,.022);w,f=lathe([(1e-4,.010),(.020,.012),(.027,.008),(.028,0),(1e-4,-.002)],24);M=np.array(Vector(N).to_track_quat('Z','Y').to_matrix());T.append((w@M.T+c,f))
        s.addb('sbtn',*join(T),pb)
        # 셔츠 깃: 목을 감는 스탠드 + 앞으로 뾰족한 두 잎
        n,m=150,16;ph=np.linspace(-1,1,n)[:,None];w=np.linspace(0,1,m)[None];th=np.abs(ph)*np.pi;sg=np.sign(ph);b=ss(.0,1.,1-np.abs(ph))         # ph=±1 앞, 0 뒤
        fwd=np.abs(ph);A=np.pi/2+ph*(np.pi-.17);top=-.745-.185*ss(.35,1.,fwd);R=.385;lf=.17+.135*np.exp(-((fwd-.90)/.13)**2);dn=w*lf;out=.018+(.012+.09*ss(.62,.90,fwd))*np.sin(np.clip(w*1.5,0,1.57))*(1-.30*fwd)+.02*w*fwd
        Rx=R+out;Ry=R*.98+out+.02*fwd;zc=top+.025*np.sin(np.pi*np.clip(w*2.5,0,1))-dn;v=np.stack([Rx*np.cos(A)*(1+.05*w*fwd),Ry*np.sin(A)*1.0+YC-.02,zc+0*A],-1);vi=np.stack([(Rx-.030)*np.cos(A),(Ry-.030)*np.sin(A)+YC-.02,zc-.01],-1)
        V,F=slab(v,vi);uu=np.tile((A*.4+0*w).ravel(),2);vv=np.tile((dn+0*A).ravel(),2);e=np.tile(np.minimum(lf*(1-w),(1-fwd)*1.2+0*w).ravel(),2);s.addb('scol',V,F,wh,u=uu,v=vv,k=e-.0)
        an=np.linspace(0,2*np.pi,120);S=[]
        for r,zq,ti in ((.375,-.80,.16),): c=np.c_[r*np.cos(an),r*.97*np.sin(an)+YC-.02,zq+ti*.62*np.sin(an)-.02];S.append(tube(c,np.full(120,.055),10,False))
        V,F=join(S);s.addb('stand',V,F,wh,u=V[:,0],v=V[:,2])
        # 넥타이: 매듭이 살짝 내려오고 한쪽으로 돌아감
        n,m=130,20;t=np.linspace(0,1,n)[:,None];w=np.linspace(-1,1,m)[None];zt=-1.17-1.27*t;hw=(.058+.112*ss(0,.80,t))*np.where(t>.90,np.clip((1-t)/.10,0,1),1.)+.001;cx=.018+.035*np.sin(t*2.6);x=cx+w*hw;zz=zt+0*w-.0*w;o_,N=on(shirt,x,zz,.045+.022*np.sqrt(np.clip(1-w*w,0,1))+.030*np.exp(-(t/.08)**2)-.010*groove(w,.25)*np.exp(-(t/.25)**2)+.0*t);i_=o_-N*.022;V,F=slab(o_,i_);s.addb('tie',V,F,tie,u=np.tile(x.ravel(),2),v=np.tile(zz.ravel(),2),k=np.tile((hw*(1-np.abs(w))).ravel(),2)*0+9)
        kp,N=on(shirt,.018,-1.115,.085)
        kn=lambda P:smax(np.maximum(np.abs(P[:,0])-(.112+.42*np.clip(P[:,2]+.02,-.2,.2)*.55),np.abs(P[:,2])-.088)*.86,np.abs(P[:,1])-.062+.9*P[:,0]**2,.045)
        v,f=mesh_sdf(kn,(-.25,-.15,-.17),(.25,.15,.17),.012);v=v@np.array(Euler((-.25,.10,0)).to_matrix()).T+kp;s.addb('knot',v,f,tie,u=v[:,0],v=v[:,2]);S=[]
        for sg in (-1,1): c=bez([kp+[sg*.06,.02,.055],kp+[sg*.17,.03,.12],kp+[sg*.23,.14,.15],kp+[sg*.27,.32,.17]],24);S.append(tube(c,np.interp(np.linspace(0,1,24),[0,1],[.042,.035]),10))
        V,F=join(S);s.addb('tieband',V,F,tie,u=V[:,0],v=V[:,2])
        # 벨트·버클·바지 허리
        A=np.linspace(0,2*np.pi,200,endpoint=False);Z0=lambda a:-2.815+.045*np.sin(a);R=[]
        for dz,o_ in ((.062,-.02),(.062,.026),(.05,.036),(-.05,.036),(-.062,.026),(-.062,-.02)): R.append(shirt(A,np.full(200,-2.80),.022+o_)+np.c_[0*A,0*A,Z0(A)+2.80+dz])
        v=np.array(R).reshape(-1,3);s.addb('belt',v,gridf(6,200,True),lea);bp=shirt(np.array([-np.pi/2]),np.array([-2.80]),.065)[0]+[0,0,-.06];fr=lambda P:smax(box(P,(0,0,0),(.105,.020,.085),.02),-box(P,(0,0,0),(.074,.06,.055),.01),.012);v,f=mesh_sdf(lambda P:np.minimum(fr(P),box(P,(.03,-.012,0),(.075,.010,.011),.008)),(-.14,-.05,-.12),(.14,.05,.12),.010);s.addb('buckle',v+bp,f,br);v,f=mesh_sdf(lambda P:box(P,(0,0,0),(.026,.024,.082),.012),(-.05,-.05,-.12),(.05,.05,.12),.010)
        s.addb('loop',*join([(v@np.array(Euler((0,0,sg*.45)).to_matrix()).T+shirt(np.array([-np.pi/2+sg*.55]),np.array([-2.80]),.058)[0]+[0,0,-.04],f) for sg in (-1,1)]),lea)
        # 블레이저 겉감: 앞이 열린 껍데기
        nz,na=230,280;t=np.linspace(0,1,nz)[:,None];zc=-.80-2.30*t;X=np.interp(-zc,-zJ,jX);a0=np.arcsin(np.clip(frontx(zc)/X,0,.99));w=np.linspace(0,1,na)[None];A=-np.pi/2+a0+(2*np.pi-2*a0)*w;x=np.cos(A)*X;Z=zc+0*A;ed=np.minimum(w,1-w)*(2*np.pi-2*a0)*.85
        P=coat(A,Z).reshape(-1,3);zz=Z.ravel();ax=np.abs(np.cos(A)).ravel();sa=np.sin(A).ravel();E=ed.ravel()
        d=.020*noise(P*np.array([1,1,1.4]),2.8,31)+.030*(rid(P*np.array([1,1,1.9]),2.3,32)-.3)*ss(-1.1,-1.5,zz)+.030*(rid(P*np.array([2,2,.6]),2.6,33)-.3)*ss(-2.2,-2.8,zz)*(sa<.3)
        ss_=np.abs(P[:,0]);pk=sdbox(ss_*1.15,zz,.80,-2.60,.185,.20,.05)+9*(sa>-.12);fl=sdbox(ss_*1.15,zz,.80,-2.42,.200,.055,.02)+9*(sa>-.12);d+=.018*ss(.012,-.012,pk)+.022*ss(.010,-.010,fl);side=np.abs(np.abs(P[:,0])-.0)+9*(sa<0);bk=np.where(sa>0,np.abs(P[:,0]),9);d-=.012*groove(bk,.012)+.010*groove(zz+3.055,.010);d-=.03*ss(.05,0.,E)*0
        # 뒤 중심 트임 근처는 꼬리 자리로 조금 들림
        d+=.09*ss(-2.55,-3.05,zz)*np.exp(-(P[:,0]/.40)**2)*(sa>0);v=coat(A,Z,d.reshape(Z.shape));vi=coat(A,Z,d.reshape(Z.shape)-.045);V,F=slab(v,vi);kk=np.minimum.reduce([np.abs(pk),np.abs(fl),np.abs(zz+3.06),bk,np.abs(E-.012)]);s.addb('coat',V,F,bl,u=np.tile((A*.85).ravel(),2),v=np.tile(zz,2),k=np.tile(kk,2))
        # 라펠·깃
        n,m=90,26;t=np.linspace(0,1,n)[:,None];w=np.linspace(0,1,m)[None]
        for sg in (-1,1):
            ix=.175+.135*t;iz=-1.02-.93*t;ox=np.interp(t,[0,.10,.35,.70,1],[.535,.555,.50,.405,.318]);oz=np.interp(t,[0,.10,.35,.70,1],[-1.20,-1.27,-1.45,-1.72,-1.955]);x=ix+(ox-ix)*w;z_=iz+(oz-iz)*w;of=.060+.050*np.sin(np.clip(w*2.2,0,1.57))*(1-.7*t)-.02*w-.01*t;o_,N=on(coat,x,z_,of);r_=.032*np.clip(1-w*3,0,1);V,F=slab(o_-N*r_[...,None],o_-N*.030);V[:,0]*=sg
            s.addb('lapel',V,F if sg>0 else [f[::-1] for f in F],bl,u=np.tile((x*.9+z_*.5).ravel(),2),v=np.tile(z_.ravel(),2),k=np.tile(np.minimum(np.minimum(w*0+9,(1-w)*(ox-ix)),9).ravel()-.004,2))
        n=170;ph=np.linspace(-1,1,n)[:,None];fw=np.abs(ph);A=np.pi/2+ph*(np.pi-.20);R0=.420+.03*(1-fw);it=-.745-.235*ss(.30,1.,fw);wd=.185+.03*fw;ix,iy=R0*np.cos(A)*(1-.15*ss(.75,1,fw)),R0*np.sin(A)+YC
        ozf=it-wd*(.65+.35*fw)-.0;oz=ozf;OA=np.pi/2+ph*(np.pi-.62);O=coat(OA,np.broadcast_to(oz,OA.shape),.055);w_=w[...,None];I=np.stack([ix,iy,it],-1);M=(I*(1-w_)+O*w_);nr=np.stack([np.cos(A),np.sin(A),0*A+.9],-1);nr/=np.linalg.norm(nr,axis=-1,keepdims=True);v=M+nr*(.055*np.sin(np.pi*np.clip(w*.95+.05,0,1)))[...,None];V,F=slab(v,v-nr*.032);s.addb('ccol',V,F,bl,u=np.tile((A*.4+0*w).ravel(),2),v=np.tile((wd*w+0*A).ravel(),2),k=np.tile(np.minimum(wd*(1-w),(1-fw)*1.3+0*w).ravel()-.004,2))
        T=[];bw,bf=lathe([(1e-4,.010),(.016,.010),(.024,.018),(.036,.018),(.042,.006),(.042,-.004),(1e-4,-.004)],28);s._bw=(bw,bf)
        for zb in (-2.06,-2.40): c,N=on(coat,float(frontx(np.array(zb)))+.075,zb,.030);M=np.array(Vector(N).to_track_quat('Z','Y').to_matrix());T.append((bw@M.T+c,bf))
        s.addb('cbtn',*join(T),bu);s.bu=bu;s.wh=wh
        # 목 털
        nk=lambda P:smin(ell(P,(0,.06,-.80),(.38,.36,.40)),ell(P,(0,.20,-.52),(.36,.30,.34)),.12);v,f=mesh_sdf(nk,(-.7,-.7,-1.25),(.7,.7,.1),.035);add_mesh('neckm',v,f,mat('목피부',(.08,.045,.025),.8),parent=s.b)
        s.nf=Fur('nfur',v,f,int(24000*q),lambda P:.12+0*P[:,0],lambda P:GB+(PALE*.7-GB)*ss(-.05,-.3,P[:,1])[:,None],lambda P:np.array([0,-.25,-1.])+0*P,s.b,mask=lambda P:(.45+.55*ss(.2,-.05,P[:,1]))*ss(-.96,-.87,P[:,2])*ss(-.62,-.70,P[:,2]),rad=.0045/q**.5,seed=51,lie=.75,clump=.5)
    # ---------- 팔·손
    L1,L2=.86,.80
    def armpush(s,c,u):
        X=np.interp(-c[:,2],-zJ,jX)+.13;Fy=np.interp(-c[:,2],-zJ,jF)+.17;By=np.interp(-c[:,2],-zJ,jB)+.15;yy=c[:,1]-YC;d=np.c_[c[:,0]/X,yy/np.where(yy<0,Fy,By)];n=np.linalg.norm(d,axis=1)+1e-6;k=np.minimum(np.where(n<1,1/n-1,0),.6)*ss(.22,.45,u)*ss(-3.25,-3.0,c[:,2]);dx=np.c_[c[:,0]*k,yy*k];K=np.ones(15)/15
        dx=np.stack([np.convolve(np.pad(dx[:,i],7,mode='edge'),K,'valid') for i in (0,1)],1);c=c.copy();c[:,:2]+=dx;return c
    def armv(s,sd,hand,pole):
        sh=np.array([sd*.735,.06,-1.215]);d=hand-sh;L=np.linalg.norm(d);mx=(s.L1+s.L2)*1.03
        if L>mx: hand=sh+d*mx/L;d=hand-sh;L=mx
        l1=s.L1*max(1,L/(s.L1+s.L2));l2=s.L2*max(1,L/(s.L1+s.L2));mn=.48
        if L<mn: d=d*mn/max(L,1e-3);hand=sh+d;L=mn
        t=d/L;A=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-A*A));pole=pole-t*(pole@t);pole/=np.linalg.norm(pole)+1e-6;el=sh+t*A+pole*hh;bend=hh/s.L1
        n=130;st=sh+np.array([-sd*.30,.0,.03]);k=np.array([st,sh,el,hand]);cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))];tt=np.linspace(0,cu[-1],n);c=np.stack([np.interp(tt,cu,k[:,i]) for i in range(3)],1)
        for it in range(130): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
        c=s.armpush(c,(tt-cu[1])/(cu[-1]-cu[1]));g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];tt=np.linspace(0,g[-1],n);c=np.stack([np.interp(tt,g,c[:,i]) for i in range(3)],1);u=(tt-cu[1])/(g[-1]-cu[1]);sg=60;a=np.linspace(0,2*np.pi,sg,endpoint=False)
        base=np.interp(u,[-.32,-.12,.08,.45,.75,1],[.10,.235,.268,.240,.218,.212]);U=np.repeat(u,sg);An=np.tile(a,n);Q=np.c_[U*3.6+sd*3,np.cos(An)*.45,np.sin(An)*.45];on_=ss(.05,.2,U)
        w=on_*(.026*(rid(Q*np.array([1.5,1,1]),2.8,61)-.3)+(.018+.060*min(1,bend))*np.exp(-((U-.50)/.13)**2)*(rid(Q*np.array([2.4,1,1]),3.0,63)-.3)+.022*np.exp(-((U-.86)/.10)**2)*(rid(Q*np.array([2.4,1,1]),3.2,64)-.3));w-=.012*groove(U-.985,.006)
        R=np.repeat(base,sg)+w;R=R.reshape(n,sg);R[0]*=.2;R[-1]*=.93;v,f=tube(c,R,sg);t=c[-1]-c[-5];s._w=(c[-1],t/np.linalg.norm(t));s._ua=(U,An);return v,f
    def ring(s,l,r,sg=80):
        p,t=s._w;c=p+t*np.array(l)[:,None];a=np.linspace(0,2*np.pi,sg,endpoint=False);u=np.cross(t,[0,1,.01]);u/=np.linalg.norm(u);w=np.cross(t,u);v=(c[:,None]+np.array(r)[:,None,None]*(np.cos(a)[None,:,None]*u+np.sin(a)[None,:,None]*w)).reshape(-1,3);return v,gridf(len(l),sg,True,True)
    CL=[-.12,-.02,.035,.052,.058,.050,.02];CR_=[.182,.186,.188,.186,.180,.168,.150]
    def sbtn(s,sd):
        """소매 단추 둘: 바깥 뒤쪽"""
        p,t=s._w;o=np.array([sd*.75,-.55,.1]);o=o-t*(o@t);o/=np.linalg.norm(o);M=np.array(Vector(o).to_track_quat('Z','Y').to_matrix());v,f=s._bw;return join([(v*.62@M.T+p-t*l+o*.215,f) for l in (.075,.16)])
    PS=1.17
    def fingw(s,P,sd): i=np.clip(np.round(P[:,0]*sd/.096+1),0,2).astype(int);th=(-sd*P[:,0]>.150)|((-sd*P[:,0]>.105)&(P[:,2]>-.20));m=1.-th;return i,ss(-.205,-.265,P[:,2])*m,ss(-.365,-.425,P[:,2])*m,ss(.085,.150,-sd*P[:,0])*th*ss(.0,-.10,P[:,2])
    def curl(s,P,fw,c,sd,D=None):
        """손가락 접기. c=(검지,중지,약지) 0~1, 엄지는 평균을 따라 손바닥 위로"""
        i,w1,w2,wt=fw;c0=np.asarray(c,float);c=c0[i];o=P.copy();y=o[:,1];z=o[:,2];a=c*1.50*w2;k,n=np.cos(a),np.sin(a);y1,z1=y,z+.395;y,z=k*y1-n*z1,-.395+n*y1+k*z1;b=c*1.40*w1;k,n=np.cos(b),np.sin(b);y1,z1=y,z+.235;o[:,1]=k*y1-n*z1;o[:,2]=-.235+n*y1+k*z1
        g=-sd*wt*(float(c0[1:].mean())*1.45-.10);k,n=np.cos(g),np.sin(g);x1,y1=o[:,0]+sd*.085,o[:,1]-.02;o[:,0]=-sd*.085+k*x1-n*y1;o[:,1]=.02+n*x1+k*y1+.05*wt*float(c0[1:].mean())
        if D is None: return o
        k,n=np.cos(a+b)[:,None],np.sin(a+b)[:,None];E=D.copy();E[...,1]=k*D[...,1]-n*D[...,2];E[...,2]=n*D[...,1]+k*D[...,2];return o,E
    REST=np.array([1.10,-.04,-2.70]);RO=np.array([1.22,-.42,-2.42])
    HMZ=([-3.1,-2.5,-2.0,-1.75,-1.5,-1.28,-1.0,-.72,-.54,-.12,.28,1.],[-3.15,-2.42,-1.92,-1.62,-1.30,-1.02,-.72,-.50,-.32,.32,.62,1.1])
    # 닿는 동작: act 좌표 근처면 내 몸 좌표로 바로 (중심, 폭, 손목 자리, 팔꿈치 방향, 손가락 접기 or None, 손바닥 앞으로)
    SP=[((.98,-1.82,-.98),(.2,.10,.16),(.98,-1.02,-.92),(1.2,.2,-.8),(.0,.0,.05),0),             # 귓속말
        ((.80,-1.30,-.90),(.12,.12,.12),(1.02,-.92,-.50),(1.4,.3,-.4),(.12,.12,.12),0),               # 관자놀이
        ((.80,-1.42,-1.52),(.10,.10,.12),(.86,-1.00,-.70),(1.3,.1,-.6),(.85,.85,.85),0),              # 눈물 닦기
        ((1.12,-1.20,-1.95),(.08,.10,.16),(1.10,-.30,-2.42),(1.6,.55,-.0),(.75,.8,.85),0),            # 허리에 손
        ((1.02,-.80,-2.22),(.10,.14,.12),(1.10,-.30,-2.42),(1.6,.55,-.0),(.7,.75,.8),0),              # 으스대기
        ((.86,-1.72,-1.08),(.09,.10,.10),(.92,-1.08,-.96),(1.2,.2,-.8),(.0,.0,.05),0),                # 수군수군
        ((1.00,-1.15,-.89),(.09,.10,.10),(1.13,-.52,-.46),(1.3,.3,-.8),(.2,.2,.2),0),                 # 전화·귀 기울이기
        ((.62,-1.78,-1.40),(.12,.10,.14),(.92,-1.00,-1.02),(1.0,.4,-1.),(0,1.,1.05),0),               # 따지는 검지
        ((.17,-1.95,-1.20),(.10,.09,.10),(.45,-1.28,-.98),(1.3,.1,-.6),(.05,.05,.05),0),              # 입 틀어막기
        ((.30,-1.72,-1.32),(.05,.06,.10),(.48,-1.24,-.98),(1.2,.1,-.7),(.9,.9,.9),0),                 # 기침
        ((1.02,-1.52,-1.42),(.08,.10,.10),(1.04,-.95,-1.00),(.5,.4,-1.),(0,0,.0),1),                  # 윙크 손
        ((.42,-1.62,.28),(.15,.15,.25),(.74,-1.12,-.02),(1.7,.3,-.15),(.05,.05,.05),0),                # 이마 탁
        ((1.95,-1.15,-.95),(.22,.15,.2),(1.66,-.62,-.62),(.3,.3,-1.),(0,1.,1.),0),                    # 가리키기
        ((.36,-1.64,-1.30),(.10,.08,.12),(.50,-1.16,-1.10),(1.0,.3,-.8),(.05,.95,1.),0),
        ((.50,-1.42,-1.62),(.07,.06,.05),(.54,-1.14,-1.14),(1.0,.3,-.8),(.30,.9,1.),0),              # 턱 괴기
        ((.42,-1.95,-.90),(.12,.12,.15),(.56,-1.22,-.92),(1.2,.0,-.8),(.10,.10,.12),0)]               # 하품 가리기
    def hmap(s,p,sd,hx,hz):
        x,y,z=p;ax=abs(x);o=np.array([x*(.94+.10*float(ss(1.0,1.6,ax))),y*.80-.02,float(np.interp(z,*s.HMZ))]);d=p-s.RO*[sd,1,1];w=math.exp(-(d[0]/.50)**2-(d[1]/.80)**2-(d[2]/.55)**2);r=s.REST*[sd,1,1]+d*[1.,1.05,1.];o=o*(1-w)+r*w
        o1=o;zz=np.clip(o[2],-3.0,-.95);X,Fy=float(np.interp(-zz,-zJ,jX)),float(np.interp(-zz,-zJ,jF if y<0 else jB));o=push(o,np.array([0,YC,o[2]]),np.array([X+.17,Fy+.23,9.])) if o[2]<-.95 else o;o=push(o,np.array([hx*.7,-.05,HZ-.10+hz]),np.array([1.05,1.22,1.0]));o=o1+(o-o1)*float(ss(.97,.55,w))
        pole=np.array([sd*.95,.45,-.65]);cu=None;fl=float(ss(.95,1.12,ax)*ss(-2.1,-1.7,z));fl=max(fl,math.exp(-((y+1.62)/.10)**2-((z+1.42)/.10)**2)*float(ss(.42,.5,ax)));cw=0
        for c,wd,tg,pl,cr,fp in s.SP:
            e=(np.array([ax,y,z])-c)/wd;k=math.exp(-float(e@e)**1.5)*(x*sd>0)
            if k>.002: o=o*(1-k)+(np.array(tg)*[sd,1,1]+(p-np.array(c)*[sd,1,1])*.8)*k;pole=pole*(1-k)+np.array(pl)*[sd,1,1]*k;fl=fl*(1-k)+fp*k;cu=(np.array(cr),k) if cu is None or k>cu[1] else cu
        return o,pole,fl,cu
    def armsmake(s,q):
        s.arms=[];PK=np.array([.30,.135,.085]);DH=np.array([.036,.020,.013])
        for sd in (-1,1):
            v,f=s.armv(sd,s.REST*[sd,1,1],np.array([sd*.95,.45,-.65]));a=add_mesh('arm',v,f,s.bl,parent=s.b);U,An=s._ua;fattr(a,u=An*.24,v=U*1.7,k=np.minimum(np.abs(U-.965)*1.66,np.abs(np.abs(An-np.pi)-np.pi+0)*.24+9*0+.02));cv,cf=s.ring(s.CL,s.CR_);cu=add_mesh('cuff',cv,cf,s.wh,parent=s.b);fattr(cu,u=cv[:,0],v=cv[:,2],k=np.full(len(cv),9.));bv,bf=s.sbtn(sd);bt=add_mesh('slbtn',bv,bf,s.bu,parent=s.b);h=empty('hand',(0,0,0),s.b);h.scale=(s.PS,)*3
            FN=[((.092,-.005,-.225),(.100,-.005,-.395),(.096,.012,-.500)),((.000,-.012,-.240),(.000,-.012,-.415),(.000,.010,-.535)),((-.092,-.005,-.225),(-.100,-.005,-.395),(-.096,.012,-.495))];TH=((-sd*.095,.02,-.09),(-sd*.190,.035,-.195),(-sd*.190,.055,-.300))
            def capl(P,p,r0,r1):
                d=1e9*np.ones(len(P));p=[np.array(x) for x in p];rr=[r0,(r0+r1)/2+.004,r1]
                for i in range(2): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),.012)
                return d
            def pw(P): d=smin(ell(P,(0,0,-.155),(.152,.098,.165)),ell(P,(0,0,-.0),(.115,.095,.16)),.06);fg=np.minimum.reduce([capl(P,p,.050,.042) for p in FN]);d=smin(d,fg,.020);return smin(d,capl(P,TH,.058,.044),.04)
            def pad(P): xx=np.abs(P[:,0]);return ss(.012,.034,P[:,1])*ss(.03,-.04,P[:,2])
            v2,f2=mesh_sdf(pw,(-.30,-.16,-.62),(.30,.18,.16),.0115);pc=lambda P,pad=pad:(lambda c:c+(PK-c)*pad(P)[:,None])(DH*(1+.4*noise(P,8,3))[:,None]+(GB*.8-DH)*ss(-.10,.05,P[:,2])[:,None])
            lines=.45*groove(v2[:,2]+.225,.012)+.4*groove(v2[:,2]+.395,.010)+.35*groove(v2[:,2]+.13+.25*v2[:,0]*sd,.010);cc=pc(v2)*(.9-lines*pad(v2))[:,None];po=add_mesh('paw',v2,f2,mat('손',rough=.55,attr='Col',spec=.3,sss=.08),col=cc,parent=h);fr=Fur('pfur',v2,f2,int(17000*q),lambda P:.036+.03*ss(-.25,-.02,P[:,2]),pc,lambda P:np.array([0,.0,-1.])+0*P,h,mask=lambda P,pad=pad:(1-ss(.15,.6,pad(P)))*ss(.10,.05,P[:,2]),rad=.0030/q**.5,seed=20+sd,lie=.80);fr.fw=s.fingw(fr.P,sd);s.arms.append((a,cu,h,fr,sd,po,v2,s.fingw(v2,sd),bt))
    # ---------- 바지·로퍼
    def legsmake(s):
        kh=fabric('바지',(.030,.031,.036),(.060,.062,.070),75,'twill',.85,.25,.6,.35);s.legs=[];s.kn=-3.92;s.hipz=-2.90;s.pel=empty('pl',(0,0,0),s.root);v,f=mesh_sdf(lambda P:smin(ell(P,(0,.02,-2.90),(.735,.53,.27)),ell(P,(0,.10,-3.05),(.60,.46,.28)),.1),(-.9,-.7,-3.4),(.9,.8,-2.5),.035);v[:,2]=np.minimum(v[:,2],-2.77);o=add_mesh('pel',v,f,kh,parent=s.pel);fattr(o,u=v[:,0],v=v[:,2],k=np.where(v[:,1]<0,v[:,0],9))
        nz,na=280,140;z=np.linspace(-2.80,-4.985,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Zt=[-2.80,-3.0,-3.25,-3.6,-3.92,-4.25,-4.6,-4.85,-4.985];tb=lambda v:tabs(Zt,v,300,15);_z,rx=tb([.345,.375,.380,.350,.325,.310,.300,.302,.305]);_,rf=tb([.44,.46,.44,.385,.350,.330,.325,.345,.355]);_,xc=tb([.365,.365,.370,.385,.395,.400,.405,.41,.41]);_,yc=tb([.05,.05,.04,.03,.01,.04,.06,.05,.04])
        def pants(A,Z,sd):
            g=lambda t:np.interp(-Z,-_z,t);ca,sa=np.cos(A),np.sin(A);o=ca*sd;X,Y=g(rx),g(rf);P=np.stack([ca*.35+sd*3,sa*.35,Z],-1).reshape(-1,3);n=lambda q,f,k,oc=2:rid(P*np.array(q),f,k,oc).reshape(Z.shape)
            d=.012*noise(P*np.array([1,1,1.5]),4.2,41).reshape(Z.shape)+.030*np.exp(-((Z+3.95)/.20)**2)*(n([1,1,2.2],3.2,42)-.3)+.050*ss(-4.45,-4.85,Z)*(n([.8,.8,2.4],3.0,43)-.3)+.030*np.exp(-((Z+3.18)/.16)**2)*ss(.2,-.7,o)*(n([1,1,1.8],3.4,44)-.3);d=d+.020*np.exp(-((np.mod(A+np.pi/2+np.pi,2*np.pi)-np.pi)*X/.030)**2)*ss(-3.0,-3.3,Z)*(1-.6*ss(-4.5,-4.9,Z))+.010*ss(-4.90,-4.93,Z)-.010*groove(Z+4.90,.007)      # 다림질 주름
            return np.stack([ca*(X+d)+sd*g(xc),sa*(Y+d)+g(yc),Z],-1)
        Z,A=np.meshgrid(z,a,indexing='ij');lm=mat('로퍼',rough=.40,attr='Col',coat=.35,bump=[('noise',45,.20,.008),('noise',9,.2,.02)]);sol=mat('밑창',(.045,.026,.016),.6,bump=[('noise',60,.3,.006)]);C1,C2=np.array([.195,.072,.026]),np.array([.120,.042,.016])
        def shoe(P):                                       # 로퍼: 납작한 앞코, 낮은 발등
            d=ell(P,(0,-.42,-5.035),(.265,.41,.175));d=smin(d,ell(P,(0,.06,-5.00),(.225,.32,.21)),.14);d=smin(d,ell(P,(0,-.10,-4.90),(.17,.28,.17),(.35,0,0)),.10);return smax(d,-(P[:,2]+5.10),.01)
        def sole(P):
            x=P[:,0]/(.288-.030*np.exp(-((P[:,1]+.10)/.16)**2));y=(P[:,1]+.22)/.625;o_=(np.abs(x)**2.5+np.abs(y)**2.6)**(1/2.55)-1;h=ss(.02,.05,P[:,1]);top=-5.085+0*h;bt=np.where(P[:,1]>.03,-FT,-FT+.012);return smax(np.maximum(o_*.27,P[:,2]-top),bt-P[:,2],.008)
        for sd in (-1,1):
            v=pants(A,Z,sd);r=[]
            for dz,k in ((-.012,.985),(-.010,.94),(.08,.92),(.25,.88)): b=v[-1].copy();m=b.mean(0);b[:,:2]=(b[:,:2]-m[:2])*k+m[:2];b[:,2]+=dz;r.append(b)
            v=np.concatenate([v,np.array(r)]);n=len(v);v=v.reshape(-1,3);lp=empty('lp',(0,0,0),s.root);th=empty('thigh',(0,0,0),lp);sh=empty('shin',(0,0,0),th);o=add_mesh('pants',v,gridf(n,na,True),kh,parent=lp);AA=np.r_[A.ravel(),np.tile(a,4)];ZZ=np.r_[Z.ravel(),np.full(4*na,-5.)];side=np.abs(np.mod(AA-(0 if sd>0 else np.pi)+np.pi,2*np.pi)-np.pi)*.35;fattr(o,u=AA*.35,v=ZZ,k=np.minimum(side,np.abs(ZZ+4.90)))
            bt=empty('shoe',(sd*.41,.05,0),sh);bt.rotation_euler=(0,0,sd*.20);v1,f1=mesh_sdf(shoe,(-.36,-.95,-5.15),(.36,.5,-4.65),.0150);x,y,zz=np.abs(v1[:,0]),v1[:,1],v1[:,2];n8=noise(v1,8,3)
            apron=np.hypot(v1[:,0]/.185,(y+.36)/.33)-1;apron=apron*.185;ap=np.where(zz>-5.06,apron,.2);strap=np.abs(y+.225+.05*(zz+4.9))-.075;sm=ss(.010,-.010,strap)*ss(-5.07,-5.05,zz);rid_=groove(ap,.020)*(1-sm);col=C1+(C2-C1)*np.clip(sm*.8+groove(ap,.010)*.9*(1-sm)+groove(np.abs(strap),.008)*.8+ss(.02,-.02,y*-1+.30)*0,0,1)[:,None];slot=sdbox(v1[:,0],y,0,-.235,.060,.022,.010);col=col*(1-.85*ss(.004,-.004,slot)*sm)[:,None]
            dr=v1-np.array([0,-.1,-5.05]);dr/=np.linalg.norm(dr,axis=1)[:,None];v1=v1+dr*(.014*rid_+.016*sm)[:,None];add_mesh('shoe',v1,f1,lm,col=np.clip(col*(1+.12*n8)[:,None],.003,1),parent=bt);add_mesh('sole',*mesh_sdf(sole,(-.36,-.95,-5.25),(.36,.5,-5.03),.0125),sol,parent=bt);v2,f2=mesh_sdf(lambda P:ell(P,(0,.06,-4.88),(.19,.24,.25)),(-.3,-.3,-5.2),(.3,.4,-4.5),.03);add_mesh('sock',v2,f2,mat('양말',(.06,.035,.02),.9),parent=bt);s.legs.append((th,sh,o,v,sd));s.shoe=getattr(s,'shoe',[])+[bt];s.fz=[0.,0.];s.lps=getattr(s,'lps',[])+[lp]
    def legpose(s,rx,lz,i,hip=0.):
        """바지는 뼈 두 개로 부드럽게 휜다. 무릎이 먼저 접혀 발이 바닥 뒤로 끌린다"""
        th,sh,o,v,sd=s.legs[i];kb=min(1.5,max(0.,rx)*.55+abs(rx)*.12+lz*3.2);hz,kz=s.hipz,s.kn;ha=rx*1.05-lz*1.5;up=lz*.10;th.matrix_basis=Matrix.Translation((0,.05,hz+up))@Matrix.Rotation(ha,4,'X')@Matrix.Translation((0,-.05,-hz));sh.matrix_basis=Matrix.Translation((0,.05,kz))@Matrix.Rotation(kb,4,'X')@Matrix.Translation((0,-.05,-kz));bt=s.shoe[i];an=-(ha+kb)*(.92-.55*float(ss(.02,.16,lz)));bt.matrix_basis=Matrix.Translation((sd*.41,.10,-4.86))@Matrix.Rotation(an,4,'X')@Matrix.Rotation(sd*.20,4,'Z')@Matrix.Translation((0,-.05,4.86));MM=th.matrix_basis@sh.matrix_basis@bt.matrix_basis;s.fz[i]=min((MM@Vector((0,y_,-FT))).z for y_ in (.30,-.80))+FT
        w=ss(kz+.30,kz-.30,v[:,2])*kb;c,n=np.cos(w),np.sin(w);y,z=v[:,1]-.05,v[:,2]-kz;p=v.copy();p[:,1]=.05+c*y-n*z;p[:,2]=kz+n*y+c*z;h=ss(-2.86,-3.35,v[:,2]);w=h*ha;c,n=np.cos(w),np.sin(w);y,z=p[:,1]-.05,p[:,2]-hz;p[:,1]=.05+c*y-n*z;p[:,2]=hz+n*y+c*z+up*h;setv(o,p)
    # ---------- 꼬리
    def tailmake(s,q):
        c=tailc(0.);t=np.linspace(0,1,len(c));s.tr=np.interp(t,[0,.12,.45,.75,.92,1],[.10,.155,.235,.225,.135,.03]);F=frames(c);sg=40;v,f=tube(c,s.tr,sg);f=np.array([x for x in f if len(x)==4]);tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);cc=c[(tr[:,0]//sg)]
        if (nr*(a.mean(1)-cc)).sum()<0: tr=tr[:,::-1]
        kd=cKDTree(c);tt=lambda P:t[kd.query(P)[1]];Tn=F[:,:,2]
        def col(P): k=tt(P);n=noise(P,5,71);b=GB+(GL-GB)*ss(-.3,.5,n+.3*noise(P,14,72))[:,None];b=b*(1-.25*ss(.2,.6,np.sin(k*21)))[:,None];return b+(MASK*1.6-b)*ss(.66,.86,k+.05*n)[:,None]
        s.tf=Fur('tfur',v,tr,int(46000*q),lambda P:.13+.17*np.sin(np.pi*np.clip(tt(P)*.9+.08,0,1)),col,lambda P:Tn[kd.query(P)[1]],s.root,rad=.0046/q**.5,seed=77,lie=.60,clump=.62)
        s.ta=(t,c,F,v,f,sg);s.tm=add_mesh('tail',v,f.tolist(),mat('꼬리살',(.05,.028,.016),.9),parent=s.root);i=kd.query(s.tf.P)[1];s.ti=i;s.tl=np.einsum('nij,ni->nj',F[i],s.tf.P-c[i]);s.tD=np.einsum('nij,nki->nkj',F[i],s.tf.D);s.vi=np.repeat(np.arange(len(c)),sg);s.vl=np.einsum('nij,ni->nj',F[s.vi],v-c[s.vi])
    def tailpose(s,sw,A,dz=0.):
        c=tailc(sw)+[0,0,dz];F=frames(c);setv(s.tm,c[s.vi]+np.einsum('nij,nj->ni',F[s.vi],s.vl));P=c[s.ti]+np.einsum('nij,nj->ni',F[s.ti],s.tl);D=np.einsum('nij,nkj->nki',F[s.ti],s.tD);s.tf.update(P,lambda _:D,np.array(s.root.matrix_world),**A)
    # ---------- 만화 효과
    def fxmake(s):
        wa=mat('물',(.45,.76,.97),.06,trans=.25,coat=1,emit=.18);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.80,.02,.015),.3,coat=.6,emit=.12);drop=lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10);dv=mesh_sdf(drop,(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011);s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.b) for _ in range(8)],'heart':[add_mesh('hrt',*hv,re,parent=s.b) for _ in range(8)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.034*np.sin(np.linspace(.35,2.8,16)),12))
        s.fxo['vein']=[add_mesh('vein',*join(vs),an,parent=s.b)]
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for k,par,x,y,z,sc,rz in fx or ():
            if k not in s.fxo: continue
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            if par=='h':
                if k=='tear': x=x*1.10;z=z-.16;y=float(s.surf(np.array([x]),np.array([max(z,-.80)])).min())-.13-.05*sc;sc*=1.05         # 볼 털 앞으로 흐른다
                elif k=='vein': x,y,z=x*.72,-1.02,z*.55+.32;sc*=.95            # 모자 챙 앞
            elif k=='heart': x,z=x*.92,z+.35
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.b;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    DEF=dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0)),curl=None)
    def pose(s,q,T=0.,dt=1/24):
        q={**s.DEF,**(q or {})}
        for k in ('brow','tilt','lu','ll','cu'):
            if np.isscalar(q[k]): q[k]=(q[k],)*2
        q['brow']=(q['brow'][0]-.10,q['brow'][1]+.42)                                    # 한쪽 눈썹이 늘 살짝 올라가 있다
        k=1+q['sq'];hop=q['z']*.8;fl=max(0.,hop-.055);bow=.62*float(ss(.34,.60,q['pitch']));s.root.location=(q['x'],0,fl-FT*(1-k));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,0,q['twist'])       # 작은 들썩임은 상체만, 발은 바닥에
        lo=min([h[2] for h in q['hands'] if h is not None]+[0]);bend=.72*float(ss(-2.62,-2.98,lo));
        for i,(rx,lz) in enumerate(q['leg']): s.legpose(rx,lz,i)
        dr=min(s.fz)                                                             # 디딘 발이 늘 바닥에 닿게 골반을 낮춘다
        for lp in s.lps+[s.pel]: lp.location=(0,0,-dr)
        s.up.location=(0,.1,HIP+hop-fl-dr);s.up.rotation_euler=(bend+bow,q['lean'],0)
        s.fxpose(q['fx']);s.neck.location=(q['hx'],.06-.10*bend,s.nz+q['hz']*.8+.05*max(0.,q['jaw']-.2));s.neck.rotation_euler=(q['pitch']-bend*1.05-bow*.95,q['roll'],q['yaw']);s.jaw.rotation_euler=(J0+q['jaw']*J1,0,0);setv(s.head,face(s.hv,q,s.hw));bw=face(s.bw,q)-s.bw;s.setc(s.bc,s.bP+bw.reshape(s.bP.shape)*1.15)
        for i,(e,gz,ir,lu,ll,sd,lf,lc) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1));eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));s.lidfurpose(lf[0],eu);s.lidfurpose(lf[1],el);s.setc(lc,s.lashP(eu,sd)[0])
        for i,(e,fr,sd) in enumerate(s.ears): e.rotation_euler=(q['ear']*.35,sd*(.16+q['ear']*.50),-sd*.12)
        b=.020*q['breath']
        for o,v0 in s.brs: v=v0.copy();m=ss(-2.75,-2.3,v[:,2])*ss(-.85,-1.4,v[:,2]);v[:,0]*=1+b*m*.6;v[:,1]*=1+b*1.6*m;setv(o,v)
        R=[]
        for i,h0 in enumerate(q['hands']): sd=1 if i else -1;R.append(s.hmap(s.RO*[sd,1,1] if h0 is None else np.array(h0,float),sd,q['hx'],q['hz']))
        H=[r[0] for r in R];kb=bend/.72
        if bend>0: H=[h*(1-kb)+kb*np.array([x_,-.80,-3.10]) for h,x_ in zip(H,(-.80,-.20))]
        PR=[0.,0.]
        for i,h0 in enumerate(q['hands']):
            if h0 is None or q.get('prop'): continue
            sd=1 if i else -1;x_,y_,z_=h0;x_=x_*sd;PR[i]=math.exp(-((y_+1.50)/.115)**4-((z_+1.67)/.17)**4)*float(ss(.80,.64,x_)*ss(-.05,.05,x_));PR[i]*=float(ss(.045,.01,abs(q['hands'][0][0]+q['hands'][1][0]))) if None not in q['hands'] else 0.;H[i]=H[i]*(1-PR[i])+PR[i]*np.array([sd*(.125+max(0.,x_-.14)*.95),-1.24+(y_+1.50),-1.66+(z_+1.67)*.6])
        d=H[1]-H[0];n=np.linalg.norm(d)
        ms_=.56*(1-max(PR))
        if n<ms_: e_=d/(n+1e-6)+np.array([.4*np.clip(d[0]/.2,-1,1),.25,.0]);e_/=np.linalg.norm(e_);H=[H[0]-e_*(ms_-n)/2,H[1]+e_*(ms_-n)/2]           # 두 손이 겹치지 않게
        cont=getattr(s,'_lt',None) is not None and 0<=T-s._lt[0]<=1.6*dt+1e-6          # 이어지는 프레임이면 손 속도·손목 회전 속도를 제한해 튐을 없앤다
        if cont:
            for i in (0,1): d_=H[i]-s._lt[1][i];l_=np.linalg.norm(d_);H[i]=s._lt[1][i]+d_*min(1.,19.*dt/(l_+1e-9))
        lq=s._lt[2] if cont else [None,None];s._lt=(T,[x.copy() for x in H],[None,None])
        for i,(a,cu,h,fr,sd,po,pv,pw,bt) in enumerate(s.arms):
            _,pole,fl,sc=R[i];cq=q['curl'];c=.25 if cq is None else (cq if np.isscalar(cq) else cq[i]);c=.25 if c is None else c;up=float(fl) if cq is None else 0.;c=c*(1-up)+.04*up;fc=np.clip(np.array([c*.85,c,c*1.08]),0,1.08)
            c=c*(1-PR[i]);fc=fc*(1-PR[i])
            if sc is not None: kk=sc[1] if cq is None or sc[0][0]<.5*sc[0][1] else 0.;fc=fc*(1-kk)+sc[0]*kk
            v,_=s.armv(sd,H[i],pole);setv(a,v);setv(cu,s.ring(s.CL,s.CR_)[0]);setv(bt,s.sbtn(sd)[0]);setv(po,s.curl(pv,pw,fc,sd));fr.now=s.curl(fr.P,fr.fw,fc,sd,fr.D);p,t=s._w;z=-Vector(t);y=Vector((0,1,0)) if abs(z.y)<.97 else Vector((0,1,.3))
            x=y.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed()@Matrix.Rotation(math.pi*fl*(-sd),3,'Z')@Euler([a_*(1-PR[i]) for a_ in q['hrot'][i]]).to_matrix()
            if PR[i]>.001: zz=-Vector((-sd*.10,-.42,1.)).normalized();yy=Vector((-sd,0,0));xx=yy.cross(zz).normalized();yy=zz.cross(xx);M=M.to_quaternion().slerp(Matrix((xx,yy,zz)).transposed().to_quaternion(),PR[i]).to_matrix()
            Q_=M.to_quaternion()
            if lq[i] is not None:
                if Q_.dot(lq[i])<0: Q_.negate()
                an=2*math.acos(min(1.,abs(Q_.dot(lq[i]))));mxa=22.*dt;Q_=lq[i].slerp(Q_,mxa/an) if an>mxa else Q_
            s._lt[2][i]=Q_.copy();M=Q_.to_matrix();h.matrix_basis=Matrix.Translation(Vector(p+t*.045))@M.to_4x4()@Matrix.Scale(s.PS,4)
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);w=s.fw;a=J0+q['jaw']*J1
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A)
        for e,fr,sd in s.ears: fr.update(None,None,W(e),**A)
        s.nf.update(None,None,W(s.b),**{**A,'wind':0.});s.tailpose(float(np.clip(q['tail'],-1.4,1.4))*.75,A,-dr)
        for a_ in s.arms: fr=a_[3];fr.update(fr.now[0],lambda D,fr=fr:fr.now[1],W(a_[2]),**{**A,'wind':.0})
