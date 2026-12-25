"""소곤수첩 — 양 여사(60대, 수다스럽고 정 많은 계모임 총무). 머리·귀·손·꼬리와 온몸 양털. 옷 없음.
양털 = 둥근 덩어리(lump, SDF 부피) + 곱슬 타래(woolify, 타래마다 같은 나선). nature.py 가 body* 함수를 불러 몸에도 같은 양털을 입힌다"""
from zoo import *
from scipy.spatial import cKDTree
WOOL=np.array([.95,.82,.61]);WOOD=np.array([.74,.52,.31]);FC=np.array([.90,.68,.45]);FD=np.array([.74,.51,.31]);PK=np.array([.70,.30,.25]);HOOF=np.array([.075,.045,.032])
HS=1.10;NZ=-.36;HDZ=.87;FT=5.20;HIP=-2.85
EY=(.365,-.385,.055);ER=.225
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
# ---------- 양털 부피: 고르게 흩은 점마다 둥근 덩어리 하나
def _cells(sp,seed):
    r=np.random.default_rng(seed);ax=[np.arange(-2.6,2.6,sp),np.arange(-1.8,1.8,sp),np.arange(-5.2,2.,sp)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);g[::2,:,:,1]+=sp*.5;g[:,::2,:,2]+=sp*.5;p=g.reshape(-1,3);return cKDTree(p+r.uniform(-.30,.30,p.shape)*sp),r.uniform(.72,1.30,len(p))*sp
_CB,_CH=_cells(.62,3),_cells(.39,5)
def lump(P,t=_CB):
    """-.62~.38: 덩어리 꼭대기 +, 골 -. 덩어리마다 크기가 다르다"""
    d,i=t[0].query(P,k=5);d=np.sort(d/t[1][i],1);e=d[:,1]-d[:,0];return np.sqrt(np.clip(1-(d[:,0]/.92)**2,0,1))*.70+.30*ss(0,.30,e)-.62
def woolify(f,m=1000,rad=.030,turn=1.35,seed=1,lift=.60,down=.25):
    """곱슬 타래: 가까운 털끼리 같은 축·같은 위상의 나선으로 말린다"""
    n=len(f.P);r=np.random.default_rng(seed);m=min(m,n//4);g=r.choice(n,m,replace=False);_,i=cKDTree(f.P[g]).query(f.P);N=f.N[g];R=r.normal(size=(m,3))+np.array([0,-.2,-down*2]);R-=N*(R*N).sum(1)[:,None];R/=np.linalg.norm(R,axis=1)[:,None]
    A=N*lift+R*(1-lift*.35);A/=np.linalg.norm(A,axis=1)[:,None];U=np.cross(A,N+R*.3);U/=np.linalg.norm(U,axis=1)[:,None]+1e-9;V=np.cross(A,U);ph=r.uniform(0,6.28,m);sg=r.choice([-1,1],m);t=f.t;L=f.L[:,None];w=(ph[i]+r.normal(size=n)*.45)[:,None]+(sg[i]*turn*6.283)[:,None]*t[None]
    rr=rad*r.uniform(.75,1.25,n)[:,None]*(t[None]**.6)*(1-.25*t[None]);w0=w[:,:1];D=A[i][:,None]*(L*t[None])[...,None]+(np.cos(w)*rr)[...,None]*U[i][:,None]+(np.sin(w)*rr)[...,None]*V[i][:,None]
    D+=((f.P[g][i]-f.P)*.22)[:,None]*(t[None]**1.2)[...,None];D[:,0]=0;D[:,1:]+=f.N[:,None]*(.10*L*np.sin(np.pi*t[None]))[:,1:,None]
    h=(D*f.N[:,None]).sum(-1);D+=f.N[:,None]*np.maximum(0,.012*t[None]**.5-h)[...,None];f.D=D;f.write(f.P,D)
_wm=None
def woolmat():
    """양털·얼굴 털 재질: 겉결(머리카락 셰이더)+살결 방향 확산. 뿌리는 따뜻한 그늘색, 끝은 밝은 크림. 되튐 횟수가 적어도 회색으로 죽지 않는다"""
    global _wm
    try:
        if _wm and _wm.name: return _wm
    except ReferenceError: pass
    m=_wm=bpy.data.materials.new('양털');m.use_nodes=True;n=m.node_tree;n.nodes.clear();N=n.nodes.new;L=n.links.new;o=N('ShaderNodeOutputMaterial');h=N('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR'
    for k,v in (('Roughness',.5),('Radial Roughness',.7),('Coat',0.),('Random Roughness',.3),('IOR',1.45)):
        if k in h.inputs: h.inputs[k].default_value=v
    a=N('ShaderNodeAttribute');a.attribute_name='hc';hi=N('ShaderNodeHairInfo');cr=N('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(.60,.47,.36,1);e[1].color=(1.06,1.05,1.03,1);x=e.new(.45);x.color=(.95,.91,.86,1);L(hi.outputs['Intercept'],cr.inputs[0])
    mu=N('ShaderNodeVectorMath');mu.operation='MULTIPLY';L(a.outputs['Color'],mu.inputs[0]);L(cr.outputs[0],mu.inputs[1]);L(mu.outputs[0],h.inputs['Color'])
    nn=N('ShaderNodeAttribute');nn.attribute_name='wn';vt=N('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='OBJECT';vt.convert_to='WORLD';L(nn.outputs['Vector'],vt.inputs[0])
    d=N('ShaderNodeBsdfDiffuse');L(mu.outputs[0],d.inputs['Color']);L(vt.outputs[0],d.inputs['Normal']);mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=.72;L(h.outputs[0],mx.inputs[1]);L(d.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs['Surface']);return m
def setmat(f,N=None):
    f.h.materials.clear();f.h.materials.append(woolmat());a=f.h.attributes.get('wn') or f.h.attributes.new('wn','FLOAT_VECTOR','CURVE');a.data.foreach_set('vector',(f.N if N is None else N).astype('f').ravel());return f
def follow(f,m=900):
    """몸이 휘면 살결 방향(wn)도 따라 돌린다: 가까운 털끼리 묶어 쉬는 털 D → 지금 털의 회전을 구한다"""
    n=len(f.P);g=np.random.default_rng(2).choice(n,min(m,n),replace=False);_,i=cKDTree(f.P[g]).query(f.P);m=len(g);up=f.update
    def update(P=None,rotD=None,*a,**k):
        if rotD is not None:
            T=rotD(f.D);X,Y=f.D[:,2::3],T[:,2::3];H=np.stack([np.bincount(i,(X[...,p]*Y[...,q]).sum(1),m) for p in range(3) for q in range(3)],1).reshape(m,3,3);U,_s,V=np.linalg.svd(H);S=np.linalg.det(np.einsum('nij,njk->nik',U,V));V=V.copy();V[:,2]*=S[:,None];R=np.einsum('nij,njk->nik',U,V);nw=np.einsum('ni,nij->nj',f.N,R[i]);f.h.attributes['wn'].data.foreach_set('vector',nw.astype('f').ravel())
        return up(P,rotD,*a,**k)
    f.update=update;return f
# ---------- 몸(nature.py 가 부른다)
def bodywool(B,P,e=.05):
    """1=뭉친 양털, 0=짧은 털(팔꿈치 아래·무릎 아래)"""
    t,a,l=B.parts(P);p=B.p;Q=ab(P);sa=(Q-B.S)@B.u;wv=.05*np.sin(np.arctan2(Q[:,1],Q[:,0]-.6)*4+2)
    return np.minimum(1-(a<np.minimum(t,l)+.02)*ss(B.L1*1.20-e,B.L1*1.20+e,sa+wv),1-ss(B.K[2]+.12+e,B.K[2]+.12-e,P[:,2]+wv))
def pit(B,P): t,a,l=B.parts(P);return ss(.42,.10,np.abs(a-np.minimum(t,l)))*ss(B.S[2]+.10,B.S[2]-.25,P[:,2])      # 팔과 몸통이 맞닿는 틈(겨드랑이)
def bodybump(B,P): t,a,l=B.parts(P);w=bodywool(B,P,.09)*(1-.85*pit(B,P))*(1-.45*(a<t)*ss(B.S[2]+.1,B.S[2]-.2,P[:,2]));return w*(np.where(np.minimum(t,l)<a,-.045,.085)+.44*lump(P))          # 몸통 반지름(BP)은 털까지 친 크기라 살은 안쪽
def bodycolor(B,P):
    w=bodywool(B,P,.03)[:,None];h=lump(P);n=noise(P,3,3);c=WOOD+(WOOL-WOOD)*np.clip(ss(-.50,.12,h)+.08*n,0,1)[:,None];s_=FC*(1+.06*n)[:,None];c=s_+(c-s_)*w;return c+(HOOF-c)*ss(B.p['fz']+.34,B.p['fz']+.27,P[:,2]+.02*n)[:,None]
def bodylen(B,P): w=bodywool(B,P,.03);return (.050+(.150-.050)*w*(.62+.42*ss(-.45,.15,lump(P)))*(1-.28*pit(B,P)))*(1-.75*ss(B.p['fz']+.36,B.p['fz']+.26,P[:,2]))
def bodyfur(B,f):
    w=bodywool(B,f.P,.03)>.5;D0=f.D.copy();woolify(f,m=2300,rad=.043,turn=1.3,seed=4);f.D[~w]=D0[~w];f.write(f.P,f.D);follow(setmat(f))
def bodyskin(B,P): return 1-.42*bodywool(B,P,.03)*(1-.7*pit(B,P))                                 # 양털 밑 살은 그늘색
# ---------- 머리 조각 (머리 원점 = 두개골 가운데)
def headwool(P,e=.04):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];wv=.045*np.sin(x*17+1)+.075*np.sin(z*11+1.2)+.05*lump(P,_CH)
    top=(z+.10*ss(.0,-.5,y)*ss(.30,.0,x)-.60-.10*ss(.25,.6,x))/.16                                          # 정수리(이마 가운데로 조금 내려온 앞머리 뭉치)
    bk=(y-(.20-.02*ss(.2,.5,z)-.14*ss(-.20,-.55,z)-.66*ss(-.70,-.84,z)))/.16                                                 # 귀 뒤~목덜미
    w=np.maximum(top,bk)+wv/.16;return ss(-e/.16,e/.16,w)*np.maximum(ss(-.62,-.45,y),ss(.3,.5,z))
def head0(P):
    Q=ab(P);d=ell(Q,(0,.10,.14),(.75,.76,.74));d=smin(d,ell(Q,(.36,-.12,-.18),(.43,.48,.44)),.24)
    d=smin(d,ell(Q,(0,-.52,-.10),(.265,.50,.36),(.42,0,0)),.20)                   # 넓고 둥근 콧등
    d=smin(d,ell(Q,(0,-.90,-.29),(.25,.30,.21),(.18,0,0)),.18);d=smin(d,ell(Q,(0,-.74,-.40),(.335,.50,.265)),.17)                            # 길고 둥근 주둥이
    d=smin(d,ell(Q,(.140,-.96,-.445),(.195,.25,.175)),.09)
    d=smin(d,ell(Q,(.34,-.50,.30),(.27,.17,.09)),.12)                             # 눈두덩
    d=smin(d,ell(Q,(EY[0],EY[1]+.03,EY[2]),(ER*1.17,ER*1.12,ER*1.10)),.10)
    d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.21,EY[2]),(.222,.23,.175)),.05)
    d=smin(d,ell(Q,(0,-.62,-.655),(.300,.44,.165)),.14)                           # 아래턱
    z=P[:,2];nk=np.hypot(P[:,0],(P[:,1]-.10)*.95)-.36;nk=np.maximum(np.maximum(nk,-z-1.16),z+.4);d=smin(d,nk,.14)
    return d
def topknot(P): return smin(ell(P,(0,.14,.72),(.50,.56,.32)),ell(P,(0,-.24,.76),(.32,.30,.20),(.25,0,0)),.14)
def headsdf(P):
    d=head0(P);w=headwool(P,.10);k=topknot(P);d=smin(d,k,.12);b=np.maximum(w,ss(.06,-.02,k)*ss(.50,.62,P[:,2]));d=d-b*(.045+.18*lump(P,_CH)*(1-.85*ss(-.50,-.78,P[:,2])));return smax(d,-cav(P),.03)
def lipz(x,y=-1.1): return -.600+.55*np.clip(x,0,.45)**1.9+.19*ss(-1.02,-.42,y)
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lipz(x,P[:,1]))-.044*np.clip(1.12-x/.36,.02,1)*(.12+.88*ss(-.50,-.74,P[:,1])),P[:,1]+.50),x-.335)
JP=np.array([0,-.08,-.44])
def jawW(P): x=np.abs(P[:,0]);zc=lipz(x,P[:,1]);return ss(-.30,-.78,P[:,1])*ss(zc+.032,zc-.032,P[:,2])*ss(.66,.34,x)
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def jawa(j): j=max(0.,j-.05);return -.045+.46*(j+.80*j*max(0,1-j))
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=jawa(q['jaw']);c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.34,-.82,-.53),(.16,.34,.14));o+=g[:,None]*np.array([sd*.085,.05,.175])*q['smile']
        g=G(P,(sd*.52,-.46,-.20),(.24,.3,.16));o+=g[:,None]*np.array([sd*.035,-.065,.065])*max(0,q['smile'])
        g=G(P,(sd*.37,-.55,.36),(.27,.4,.13))*ss(.62,.48,P[:,2]);o[:,2]+=g*.095*q['brow'][i];inn=np.clip((.37-sd*P[:,0])/.25,-1,1);o[:,2]+=g*inn*(.10 if q['tilt'][i]>0 else .125)*q['tilt'][i];o[:,1]-=g*.02*abs(q['tilt'][i])
        g=G(P,(sd*.54,-.40,-.34),(.28,.38,.24));o[:,0]+=sd*g*.11*q['puff'];o[:,1]-=g*.05*q['puff']
    return o
def headcol(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,4,3);n2=noise(P,9,4);c=FD+(FC-FD)*np.clip(.78+.45*n1,0,1)[:,None];c=c+(np.array([.95,.82,.64])-c)*(.6*ss(-.62,-.90,y+.05*n2)*ss(-.15,-.35,z))[:,None]
    bl=np.exp(-((x-.55)/.16)**2-((z+.22)/.12)**2)*ss(.1,-.15,y);c=c+(PK-c)*(.50*bl)[:,None]
    e=np.hypot(x-EY[0],z-EY[2]);c=c*(1-.30*ss(.30,.21,e)*ss(-.2,-.4,y))[:,None]
    for a in (-.10,.16,.40):                                                       # 눈가 웃음주름(옅게)
        dx,dz=x-EY[0]-.02,z-EY[2]+.02;u=dx*math.cos(a)-dz*math.sin(a);v_=dx*math.sin(a)+dz*math.cos(a);c=c*(1-.26*np.exp(-((v_+.25*(u-.2)**2)/.011)**2)*ss(.255,.285,u)*ss(.40,.34,u)*ss(-.05,-.2,y))[:,None]
    ll=ss(.030+.022*ss(.08,.2,x),.012,np.abs(z-lipz(x,y)))*ss(.35,.30,x)*ss(-.5,-.65,y);c=c+(np.array([.16,.045,.035])-c)*(.90*ll)[:,None];ph=ss(.020,.006,x)*ss(-.555,-.52,z)*ss(-.41,-.45,z)*ss(-.8,-.95,y);c=c+(np.array([.40,.15,.12])-c)*(.8*ph)[:,None]
    h=lump(P,_CH);wc=WOOD+(WOOL-WOOD)*np.clip(ss(-.50,.12,h)+.08*n1,0,1)[:,None];return c+(wc-c)*headwool(P,.03)[:,None]
def headlen(P):
    y,z=P[:,1],P[:,2];x=np.abs(P[:,0]);L=.066*(1-.45*ss(-.40,-.75,y));e=np.hypot(x-EY[0],z-EY[2]);L*=1-.50*ss(.40,.25,e)*ss(.0,-.3,y);return np.maximum(L,.025)
def headflow(P): x=np.abs(P[:,0]);F=P-np.array([0,-1.10,-.25]);F[:,0]*=1.2;F[:,2]+=-.35*ss(.4,.8,x);return F
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(v);F+=[tuple(int(i)+o for i in x) for x in f];o+=len(v)
    return np.concatenate(V),F
def box(P,c,h,r): q=np.abs(P-np.array(c))-np.array(h)+r;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,.05,HIP),s.root);s.b=empty('b',(0,-.05,-HIP),s.up);s.neck=empty('neck',(0,.06,NZ),s.b);s.neck.scale=(HS,)*3;s.hd=empty('head',(0,-.08,HDZ),s.neck)
        v,f=mesh_sdf(headsdf,(-1.1,-1.5,-1.55),(1.1,1.15,1.3),.021/(1 if q>.5 else .8));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.002,0,1)/.007)*(v[:,1]<-.49);col=headcol(v)*(.75*(1-.42*headwool(v,.03)))[:,None];col=col+(np.array([.17,.022,.022])-col)*np.clip(inn*1.4,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(v[:,2]>-1.0)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]])
        ms=lambda P:(cav(P)>.010)*(ell(ab(P),EY,(ER*1.03,)*3)>.0)*(nosef(P)>-.004)*ss(-1.10,-1.0,P[:,2])
        s.fur=Fur('hfur',v,f,int(190000*q),headlen,headcol,headflow,s.hd,mask=lambda P:ms(P)*(1+1.5*ss(-.2,-.7,P[:,1]))*(headwool(P,.03)<.5),rad=.0031/q**.5,clump=.42,curl=.12,lie=lambda P:.70+.12*ss(-.4,-.8,P[:,1]));s.fw=jawW(s.fur.P)
        s.wool=Fur('wfur',v,f,int(95000*q),lambda P:.055+.070*ss(.5,1,headwool(P,.12)),headcol,headflow,s.hd,mask=lambda P:(headwool(P,.03)>=.5)*ss(-1.10,-1.0,P[:,2]),rad=.0044/q**.5,seed=71);woolify(s.wool,m=720,rad=.036,turn=1.3,seed=6,down=.1);s.ww=np.zeros(len(s.wool.P))
        s.brows(q);s.earmake(q);s.nosemouth();s.eyemake(q);s.armsmake(q);s.tailmake(q);s.fxmake()
        for f_ in [s.fur,s.wool,s.tf]+[e[1] for e in s.ears]+[a[3] for a in s.arms]+[x for e in s.eyes for x in e[6]]: setmat(f_)
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def hair(s,name,P,rad,m,parent):
        """P (n,K,3) 가닥 묶음"""
        n,K=P.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*n);cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(rad,(n,K)).astype('f').ravel())
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(m);return cu
    def setc(s,cu,P): cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());cu.update_tag()
    # ---------- 눈썹: 가늘고 둥근 연갈색
    def brows(s,q):
        r=np.random.default_rng(8);n=900;K=5;P=[];t=np.linspace(0,1,K)
        for sd in (-1,1):
            u=r.random(n);w=r.normal(size=n)*.50;th=.034*np.sin(np.pi*np.clip(u*.92+.10,0,1))**.9;x=.185+.34*u;z=.335+.090*np.sin(np.pi*(u*.74+.10))-.050*u**2+w*th
            dx=.050*r.uniform(.5,1.3,n);X=x[:,None]+dx[:,None]*t;Z=z[:,None]+(.035-.075*u+.02*r.normal(size=n))[:,None]*t;Y=s.surf(X.ravel(),Z.ravel()).reshape(X.shape)-.014-.008*np.sin(t*np.pi)-.010*r.random(n)[:,None];P.append(np.stack([sd*X,Y,Z],-1))
        s.bP=np.concatenate(P);s.bw=np.repeat(s.bP[:,:1],K,1).reshape(-1,3);s.bc=s.hair('brow',s.bP,.0046*np.array([1,1,.9,.65,.15]),hairmat(),s.hd)
        c=np.array([.56,.36,.205])*r.uniform(.75,1.25,2*n)[:,None];s.bc.attributes.new('hc','FLOAT_COLOR','CURVE').data.foreach_set('color',np.c_[c,np.ones(2*n)].astype('f').ravel())
    # ---------- 귀: 옆으로 처진 긴 잎 모양 컵
    EL=.76
    def earmake(s,q):
        s.ears=[];EL=s.EL
        def wf(t): return .215*np.clip(np.sin(np.pi*np.clip(t*.94+.05,0,1)**.85),0,1)**.62+.010
        for sd in (-1,1):
            e=empty('ear',(sd*.62,.02,.30),s.hd);T_=lambda P:(P[:,2]+.14)/(EL+.14)
            def b(P):
                w=wf(T_(P));xx=P[:,0];d=(np.hypot(xx/w,(P[:,1]-.02)/(w*.55+.030))-1)*w*.55;d=np.maximum(d,np.maximum(-P[:,2]-.14,P[:,2]-EL-.01));wi=np.maximum(w-.045,.004)
                i=(np.hypot(xx/wi,(P[:,1]+.60*w+.02)/(wi*.95+.01))-1)*wi*.8;i=np.maximum(i,.03-P[:,2]);return smax(d,-i,.030)
            v2,f2=mesh_sdf(b,(-.36,-.28,-.18),(.36,.30,.86),.0145)
            nn=np.zeros_like(v2);NN=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]);[np.add.at(nn,f2[:,k],NN) for k in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;kd=cKDTree(v2)
            edge=lambda P:ss(.55,.95,np.abs(P[:,0])/np.maximum(wf(T_(P))-.030,.01))
            I=lambda P,nn=nn,kd=kd:ss(1.0,.84,np.abs(P[:,0])/np.maximum(wf(T_(P))-.030,.01))*ss(.0,.08,P[:,2])*ss(EL-.02,EL-.12,P[:,2])*ss(.05,-.30,nn[kd.query(P)[1],1])
            def cf(P,I=I): k=I(P);c=FD+(FC-FD)*np.clip(.6+.5*noise(P,5,6),0,1)[:,None];inn=np.array([.74,.36,.28])+(FC-np.array([.74,.36,.28]))*np.clip(.9*edge(P)+.5*ss(.22,.04,P[:,2]),0,1)[:,None];return c+(inn-c)*k[:,None]
            o=add_mesh('ear',v2,f2,mat('귀',rough=.65,attr='Col',spec=.25,sss=.15),col=cf(v2)*.85,parent=e)
            fr=Fur('efur',v2,f2,int(34000*q),lambda P,I=I:.052+I(P)*(-.028+.05*edge(P)),cf,lambda P:np.c_[0*P[:,0],0*P[:,0],np.ones(len(P))],e,rad=.0034/q**.5,seed=5+sd,mask=lambda P,I=I:1-.30*I(P)*(1-edge(P)),lie=.74,clump=.45);s.ears.append((e,fr,sd,o,v2))
    def earfold(s,P,k,D=None):
        """끝이 앞으로 접힘(라디안 k)"""
        w=ss(.20,.56,P[:,2])*k;c,n=np.cos(w),np.sin(w);z0=.36;y,z=P[:,1]-.03,P[:,2]-z0;o=P.copy();m=ss(.16,.24,P[:,2]);o[:,1]=P[:,1]*(1-m)+m*(.03+c*y-n*z);o[:,2]=P[:,2]*(1-m)+m*(z0+n*y+c*z)
        if D is None: return o
        c,n=c[:,None],n[:,None];E=D.copy();E[...,1]=c*D[...,1]-n*D[...,2];E[...,2]=n*D[...,1]+c*D[...,2];return o,E
    # ---------- 코·입
    def nosemouth(s):
        v,f=mesh_sdf(nosef,(-.32,-1.50,-.62),(.32,-.95,-.10),.0100);add_mesh('nose',v,f,mat('코',(.62,.235,.20),.42,bump=[('noise',60,.22,.008)],coat=.25,spec=.4,sss=.2),parent=s.hd)
        T=[]
        for sd in (-1,1): v,f=mesh_sdf(lambda P:nostril(P,sd)+.004,(-.3,-1.50,-.62),(.3,-1.0,-.10),.0085);T.append((v+np.array([0,.012,0]),f))
        add_mesh('nostril',*join(T),mat('콧구멍',(.13,.030,.026),.6),parent=s.hd)
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.64,-.668),(.205,.41,.058)),-ell(P,(0,-.85,-.59),(.016,.4,.04)),.05),(-.35,-1.25,-.85),(.35,-.1,-.45),.016);add_mesh('tongue',tv-JP,tf,mat('혀',(.62,.14,.14),.36,sss=.3,coat=.35),parent=s.jaw)
        tm=mat('이',(.76,.71,.62),.24,coat=.4,sss=.1);T=[]
        for i in range(8):
            a=(i-3.5)*.20;x=.23*math.sin(a);y=-.735-.23*math.cos(a);v,f=mesh_sdf(lambda P:np.linalg.norm(np.maximum(np.abs(P)-np.array([.0085,.002,.024]),0),axis=1)-.0145,(-.035,-.03,-.055),(.035,.03,.055),.007);c,n=math.cos(a),math.sin(a);T.append((np.c_[v[:,0]*c-v[:,1]*n+x,v[:,0]*n+v[:,1]*c+y,v[:,2]+float(lipz(abs(x)))+.066],f))
        add_mesh('teeth',*join(T),tm,parent=s.hd)
    # ---------- 눈: 둥근 눈동자(가로 눈동자 아님)
    def eyemake(s,q):
        s.eyes=[];wm=mat('흰자',(.72,.69,.64),.14,coat=.6,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.76
        lidm=mat('눈꺼풀',tuple(FD*.9),.7,sheen=.4,bump=[('noise',38,.4,.015)]);lash=mat('속눈썹',(.014,.007,.005),.5);gl=mat('눈빛',(1,.97,.93),.3,emit=2.2)
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,s.IR,28);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/s.IR,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),28)
            t=np.linspace(0,.125,8);v,f=lathe([(max(1e-4,ER*1.020*math.sin(k)),ER*1.020*math.cos(k)) for k in t],28);M=np.array((Matrix.Rotation(-.17,3,'Z')@Matrix.Rotation(-.27,3,'X')).to_3x3());v=np.c_[v[:,0],-v[:,2],v[:,1]]@M.T;add_mesh('glint',v,f,gl,parent=e)
            eu,el=s.edges(-.30,-.55,0,0,sd);uf=s.lid();lu=add_mesh('lidU',s.lidv(1,eu),uf[0],lidm,parent=e);ll=add_mesh('lidL',s.lidv(-1,el),uf[1],lidm,parent=e)
            lc=[s.hair('lash',p,r,lash,e) for p,r in s.lashP(eu,el,sd)];s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q),lc))
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=.35;b.inputs['Specular IOR Level'].default_value=.3;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0])
        e[0].position=.0;e[0].color=(.003,.002,.002,1);e[1].position=.55;e[1].color=(.003,.002,.002,1)
        for p,co in ((.61,(.045,.017,.007,1)),(.80,(.115,.043,.014,1)),(.92,(.045,.016,.006,1)),(.98,(.010,.005,.004,1)),(1.,(.02,.013,.01,1))): x=e.new(p);x.color=co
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
        """위·아래 눈꺼풀 끝 위도. 순한 아몬드꼴, 감으면 반드시 만난다. cu>0 눈웃음(∩), tilt>0 슬픔(안쪽이 올라감)"""
        u=np.linspace(-1,1,s.NU);o=u*sd;U=.57-(1.19*(min(1.05,(lu+.30)/1.3))**1.35 if lu>-.30 else (lu+.30)*.36);Lw=-.60+(ll+.55)*.34;Lw+=max(0,-.24-Lw)*float(ss(.35,1.,lu));g=np.clip(1-np.abs(u-.02*sd)**2.5/.74,0,1)**.60
        mid=-.09+.09*o;arc=cu*(.40*(1-u*u)-.12);t=-tilt*o*(.24 if tilt>0 else .23);el=mid+(Lw-mid)*g+arc*.8+t*(.5 if tilt>0 else .75);eu=mid+(U-mid)*g+arc+t+.03*g*(1-o*.6);return np.maximum(eu,el+.012),el
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO;top=1.45*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (ER*1.085,ER*1.030):
            R_=R-(ER*.03)*(w>.97)*(R>ER*1.05)+(ER*.022*np.exp(-((w-.80)/.07)**2)*(-1) if k>0 and R>ER*1.05 else 0);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lashP(s,eu,el,sd):
        """눈선 + 바깥쪽 짧은 속눈썹"""
        ul=np.linspace(-1,1,s.NU);sp=lambda la,lo,R:np.stack([R*np.cos(la)*np.sin(lo),-R*np.cos(la)*np.cos(lo),R*np.sin(la)],-1);o=np.linspace(-.90,.90,40);u=o*sd;e=np.sin(np.linspace(.12,3.02,40))**.6;K=8;t=np.linspace(0,1,K)[:,None];L=[]
        for oo in np.linspace(.42,.88,4):
            uu=oo*sd;la=float(np.interp(uu,ul,eu));p=sp(la+.01,uu*s.LO,ER*1.095);up=np.array([sd*(.30+.70*oo),-.62+.25*oo,.12]);up/=np.linalg.norm(up);le=.026+.024*oo;L.append(p+up*le*t*(1-.28*t)+np.array([sd*.010,0,.030])*t**2*(.6+.5*oo))
        return (sp(np.interp(u,ul,eu)+.010,u*s.LO,ER*1.105)[None],.0135*e+.001),(sp(np.interp(u,ul,el)-.010,u*s.LO,ER*1.095)[None],.0070*e+.001),(np.array(L),np.linspace(.0055,.0012,K))
    def lidfur(s,e,sd,q):
        out=[];eds=s.edges(.75,-.55,0,0,sd);F=s.lid()
        for k,ed in ((1,eds[0]),(-1,eds[1])):
            v=s.lidv(k,ed);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)]);f=f[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            c0=FC*.92 if k>0 else FC*.95;fr=Fur('lid',v,tr,int(5200*q),lambda P:.030+0*P[:,0],lambda P,c0=c0:c0+0*P,lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0030/q**.5,seed=60+k+sd,lie=.78,clump=.2)
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,ed);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k;out.append(fr)
        return out
    def lidfurpose(s,fr,ed):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.085;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    # ---------- 팔(보이지 않음: 손목 자리·방향만)·손
    L1,L2=.86,.82
    def armv(s,sd,hand,pole=None):
        sh=np.array([sd*.74,.045,-1.02]);d=hand-sh;L=np.linalg.norm(d);mx=(s.L1+s.L2)*1.03
        if L>mx: hand=sh+d*mx/L;d=hand-sh;L=mx
        l1=s.L1*max(1,L/(s.L1+s.L2));l2=s.L2*max(1,L/(s.L1+s.L2));mn=.48
        if L<mn: d=d*mn/max(L,1e-3);hand=sh+d;L=mn
        t=d/L;A=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-A*A));pole=np.array([sd*.95,.55,-.65]) if pole is None else np.array(pole,float);pole=pole-t*(pole@t);pole/=np.linalg.norm(pole);el=sh+t*A+pole*hh;w=hand-el;s._w=(hand,w/np.linalg.norm(w))
    PS=1.24                                                                       # 손 크기
    def fingw(s,P,sd):
        """(손가락 번호 0=검지쪽, 첫마디 무게, 둘째마디 무게)"""
        i=np.clip(np.round(P[:,0]*sd/.096+1),0,2).astype(int);th=(-sd*P[:,0]>.150)|((-sd*P[:,0]>.105)&(P[:,2]>-.20));m=1.-th;return i,ss(-.205,-.265,P[:,2])*m,ss(-.365,-.425,P[:,2])*m
    def curl(s,P,fw,c,D=None):
        i,w1,w2=fw;c=np.asarray(c,float)[i];o=P.copy();y=o[:,1];z=o[:,2]
        a=c*1.45*w2;k,n=np.cos(a),np.sin(a);y1,z1=y+.0,z+.395;y,z=k*y1-n*z1,-.395+n*y1+k*z1
        b=c*1.35*w1;k,n=np.cos(b),np.sin(b);y1,z1=y,z+.235;o[:,1]=k*y1-n*z1;o[:,2]=-.235+n*y1+k*z1
        if D is None: return o
        k,n=np.cos(a+b)[:,None],np.sin(a+b)[:,None];E=D.copy();E[...,1]=k*D[...,1]-n*D[...,2];E[...,2]=n*D[...,1]+k*D[...,2];return o,E
    # (act.py 좌표, 폭, 옮김, 팔꿈치 방향, 손가락 접기(검지·중지·약지))
    SP=[((.72,-1.62,-1.42),(.30,.09,.12),(.16,-.06,-.20),(.10,.45,-1.),(0,0,0)),            # 손사래
        ((.98,-1.82,-.98),(.2,.10,.16),(-.06,.0,-.20),(.55,.35,-1.),(.08,.08,.08)),          # 귓속말
        ((.80,-1.30,-.90),(.12,.12,.12),(.17,.05,.34),(1.4,.1,-.5),(.1,.1,.1)),               # 어지러움(관자놀이)
        ((.80,-1.42,-1.52),(.10,.10,.12),(.30,.0,.14),(1.1,.3,-.7),(.35,.35,.35)),            # 눈물
        ((1.12,-1.20,-1.95),(.08,.10,.16),(-.02,.66,-.42),(1.6,.75,-.1),(.6,.65,.7)),         # 허리에 손
        ((.42,-1.62,.28),(.15,.15,.25),(.32,.10,-.40),(1.6,.25,-.35),(.05,.05,.05)),          # 이마 탁
        ((1.95,-1.15,-.95),(.22,.15,.2),(.10,-.05,.02),(.3,.3,-1.),(0,1.05,1.1)),             # 가리키기
        ((.36,-1.64,-1.30),(.10,.08,.12),(.02,-.10,-.10),(.9,.5,-.7),(.1,.85,.95)),          # 턱 괴기
        ((.62,-1.78,-1.40),(.12,.10,.35),(.46,-.04,-.22),(.7,.3,-.9),(0,.95,1.)),            # 따지기(검지 세움)
        ((.46,-1.56,-1.65),(.20,.045,.12),(.02,-.10,-.36),(.9,.3,-.8),(.3,.3,.3)),
        ((.24,-1.59,-1.77),(.09,.06,.12),(.02,-.10,-.36),(.9,.3,-.8),(.4,.4,.4)),           # 휴대폰 보기·돈 세기
        ((.96,-1.18,-.92),(.12,.09,.12),(.20,.30,.02),(1.2,.1,-.7),(.6,.6,.6)),
        ((1.02,-1.52,-1.42),(.12,.07,.25),(.26,.06,.06),(.5,.4,-1.),(.1,.1,.1))]            # 전화
    #            # 턱 괴기
    def spec(s,p,sd):
        off=np.zeros(3);pole=np.array([.95,.55,-.65]);cu=np.array([.10,.13,.17]);ax=abs(p[0])
        for c,w,o,pl,cr in s.SP:
            k=math.exp(-(((ax-c[0])/w[0])**2+((p[1]-c[1])/w[1])**2+((p[2]-c[2])/w[2])**2)**1.5)*(p[0]*sd>0);off+=k*np.array(o)*[sd,1,1];pole=pole*(1-k)+np.array(pl)*k;cu=cu*(1-k)+np.array(cr)*k
        s.ck=math.exp(-((p[1]+1.48)/.07)**4-((p[2]+1.72)/.09)**4)*float(ss(.75,.6,ax))*(p[0]*sd>0);s.ck=max(s.ck,math.exp(-((ax-.11)/.05)**4-((p[1]+1.52)/.14)**4-((p[2]+1.62)/.08)**4)*(p[0]*sd>0));off+=s.ck*np.array([.075*sd,-.14,.02]);pole=pole*(1-s.ck)+np.array([.42,.4,-1.])*s.ck;cu=cu*(1-s.ck)
        kn=float(ss(-2.72,-2.95,p[2]));cr=float(ss(.02,.12,-p[0]*sd))*(1-kn);off[1]+=.10*cr;off+=kn*np.array([-.10-.10*(sd<0)+.04*(sd>0),-.12,.35]);return off,pole*[sd,1,1],cu+.2*cr+.25*kn,cr,kn
    def armsmake(s,q):
        s.arms=[];PS=s.PS
        for sd in (-1,1):
            h=empty('hand',(0,0,0),s.b);h1=empty('hs',(0,0,0),h);h1.scale=(PS,)*3
            FN=[(( .096,-.005,-.225),( .104,-.005,-.385),( .100,.012,-.490)),((.000,-.012,-.240),(.000,-.012,-.415),(.000,.010,-.530)),((-.096,-.005,-.225),(-.104,-.005,-.385),(-.100,.012,-.480))];TH=((-sd*.095,.02,-.10),(-sd*.185,.040,-.200),(-sd*.182,.062,-.300))
            def cap(P,p,r0,r1):
                d=1e9*np.ones(len(P));p=[np.array(x) for x in p];rr=[r0,(r0+r1)/2+.004,r1]
                for i in range(2): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),.012)
                return d
            def dk(P): return np.maximum(ss(-.400,-.425,P[:,2]),ss(-.232,-.255,P[:,2])*ss(.130,.145,-sd*P[:,0]))          # 굽 손끝
            def pw(P): d=smin(ell(P,(0,0,-.155),(.160,.102,.165)),ell(P,(0,0,-.0),(.122,.102,.16)),.06);fg=np.minimum.reduce([cap(P,p,.052,.049) for p in FN]);d=smin(d,fg,.022);d=smin(d,cap(P,TH,.060,.050),.04);return d-.006*dk(P)
            v2,f2=mesh_sdf(pw,(-.28,-.16,-.62),(.28,.18,.16),.0110);pc=lambda P,dk=dk:(lambda c:c+(HOOF-c)*dk(P)[:,None])(FD+(FC-FD)*np.clip(.65+.5*noise(P,8,3),0,1)[:,None])
            po=add_mesh('paw',v2,f2,mat('손',rough=.42,attr='Col',spec=.35),col=pc(v2)*(.78+.5*dk(v2))[:,None],parent=h1);fr=Fur('pfur',v2,f2,int(20000*q),lambda P:.038-.010*ss(-.3,-.4,P[:,2]),pc,lambda P:np.array([0,.0,-1.])+0*P,h1,mask=lambda P,dk=dk:(1-ss(.1,.4,dk(P)))*ss(.08,.03,P[:,2]),rad=.0030/q**.5,seed=20+sd,lie=.80);fr.fw=s.fingw(fr.P,sd);s.arms.append((None,None,h1,fr,sd,po,v2,s.fingw(v2,sd),h))
    # ---------- 작고 몽실한 꼬리
    def tailmake(s,q):
        s.te=empty('tail',(0,1.20,-2.50),s.root);g=lambda P:ell(P,(0,.14,-.10),(.27,.25,.33),(.35,0,0))-.05-.10*lump(P,_CH);v,f=mesh_sdf(g,(-.50,-.30,-.66),(.50,.62,.42),.025);cl=lambda P:WOOD+(WOOL-WOOD)*np.clip(.8+.55*lump(P,_CH),0,1)[:,None]
        add_mesh('tailb',v,f,mat('꼬리',attr='Col',rough=.8),col=cl(v)*.45,parent=s.te);s.tf=Fur('tfur',v,f,int(12000*q),lambda P:.125+0*P[:,0],cl,lambda P:P,s.te,rad=.0044/q**.5,seed=44);woolify(s.tf,m=110,rad=.040,turn=1.3,seed=9)
    # ---------- 만화 효과(눈물·하트·핏대)
    def fxmake(s):
        wa=mat('물',(.50,.78,.95),.06,trans=.25,coat=1,emit=.12);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.72,.02,.015),.3,coat=.6)
        drop=lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10);dv=mesh_sdf(drop,(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011);s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.root) for _ in range(6)],'heart':[add_mesh('hrt',*hv,re,parent=s.root) for _ in range(6)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.030*np.sin(np.linspace(.35,2.8,16)),12))
        s.fxo['vein']=[add_mesh('vein',*join(vs),an,parent=s.root)]
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for k,par,x,y,z,sc,rz in fx:
            if k not in s.fxo: continue
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            if k=='tear':
                sw=abs(x)>.55;x=x*(.98 if not sw else .98);z=z-.13 if not sw else z-.02;y=float(s.surf(np.array([x]),np.array([max(z,-.80)]))[0])-.10;sc*=.92
            elif k=='vein': x,z=x*.44,z*.45+.32;y=float(s.surf(np.array([x]),np.array([z]))[0])-.24;sc*=.95
            elif k=='heart': x,z=x*.90,z+.45
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.b;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    # ---------- 손 좌표 옮기기 (act.py 의 옛 좌표 → 내 몸)
    HM=([-3.1,-2.5,-2.0,-1.75,-1.5,-1.28,-1.0,-.90,-.54,-.12,.28],[-2.95,-2.12,-1.32,-1.00,-.76,-.58,-.40,-.32,.10,.62,.80])
    def hmap(s,p):
        x,y,z=p;ax=abs(x);z2=float(np.interp(z,*s.HM));low=float(ss(-1.7,-2.4,z));out=float(ss(.65,1.2,ax))
        x2=x*.88;y2=y*.70-.02;k=out*low;y2=y2*(1-k)+(y+.42-.10)*k;return np.array([x2,y2,z2*(1-k)+(z+.02)*k])
    def push(s,p,hx,hz):
        """손목이 몸통·머리 속으로 들어가지 않게"""
        for c,r in ((np.array([0,.03,-1.35]),np.array([.84,.68,1.45])),(np.array([hx,-.05,.52+hz]),np.array([.98,.98,.92])),(np.array([hx,-.85,.08+hz]),np.array([.42,.62,.36]))):
            d=(p-c)/r;n=np.linalg.norm(d)
            if n<1:
                g=d.copy();g[1]-=.35;g/=np.linalg.norm(g)+1e-9;b=d@g;t=-b+math.sqrt(max(0,b*b+1-n*n));p=c+(d+g*t)*r
        return p
    def flip(s,p):
        """들어 올려 밖으로 뻗은 손은 손바닥을 앞으로"""
        x,y,z=p;out=float(ss(.95,1.12,abs(x))*ss(-2.1,-1.7,z));w=math.exp(-((y+1.62)/.10)**2-((z+1.42)/.10)**2)*float(ss(.42,.5,abs(x)));return max(out,w,float(ss(.88,1.0,abs(x))*ss(-1.32,-1.46,y)*ss(-2.1,-1.7,z)))
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,bend=0.,curl=None,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0))),**{k:v for k,v in q.items() if v is not None}}
        k=1+q['sq'];s.root.location=(q['x'],0,q['z']*.62-FT*(1-k));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,0,q['twist'])
        kn=max([s.spec(np.array(h,float),1 if i else -1)[4] for i,h in enumerate(q['hands']) if h is not None] or [0]);bend=q['bend']+.80*kn+.62*float(ss(.42,.55,q['pitch']));s.up.rotation_euler=(bend,q['lean'],0)
        s.fxpose(q['fx']);s.neck.location=(q['hx'],.06,NZ+q['hz']*.7);s.neck.rotation_euler=(q['pitch']-.55*bend,q['roll'],q['yaw']);s.jaw.rotation_euler=(jawa(q['jaw']),0,0)
        setv(s.head,face(s.hv,q,s.hw));bw=face(s.bw,{**q,'tilt':tuple(1.35*x for x in q['tilt'])},np.zeros(len(s.bw)))-s.bw;s.setc(s.bc,s.bP+bw.reshape(s.bP.shape))
        for i,(e,gz,ir,lu,ll,sd,lf,lc) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1))
            eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));s.lidfurpose(lf[0],eu);s.lidfurpose(lf[1],el);[s.setc(c,p) for c,(p,_) in zip(lc,s.lashP(eu,el,sd))]
        ea=q['ear'];ef=[]
        pr=q.get('prop');call=lambda i:float(np.clip(q.get('gk',1),0,1)) if pr and pr[0]=='call' and pr[1]==i else 0.           # 전화기를 대는 쪽 귀는 뒤로 젖혀 준다
        for i,(e,fr,sd,o,v0) in enumerate(s.ears): kc=call(i);e.rotation_euler=(-.10,sd*((1.86+max(0,ea)*.42+min(0,ea)*.80)*(1-kc)+1.35*kc),sd*(-.12*(1-kc)+1.15*kc));fk=.35*float(ss(.05,1.,ea));setv(o,s.earfold(v0,fk));ef.append(s.earfold(fr.P,fk,fr.D))
        cb,nb=math.cos(bend),math.sin(bend);cg=q['curl'];cg=(cg,cg) if (cg is not None and np.isscalar(cg)) else cg;TG=[]
        for i,(_a,_c,h1,fr,sd,po,pv,pw,h) in enumerate(s.arms):
            rest=q['hands'][i] is None;h0=np.array([sd*1.22,-.42,-2.42]) if rest else np.array(q['hands'][i],float);off,pole,fc,cr,_k=s.spec(h0,sd);hd=s.hmap(h0)+off
            if bend and not rest:                                                    # 숙인 만큼 되돌려 손을 무릎께에 둔다
                kt=np.array([-.66 if sd<0 else -.22,-.60 if sd<0 else -.74,-3.10]);hd=hd*(1-_k)+kt*_k;y,z=hd[1]-.05,hd[2]-HIP;r=np.array([hd[0],.05+cb*y+nb*z,HIP-nb*y+cb*z]);hd=hd*(1-_k)+r*_k
            if not rest: hd=hd*_k+s.push(hd,q['hx'],q['hz'])*(1-_k)
            if not rest: hd=hd+np.array([0,0,-sd*.09])*float(ss(.0,.15,-h0[0]*sd))*(1-_k)            # 팔짱: 두 손목이 위아래로 비켜 간다
            if (q.get('prop') or ' ')[0]=='phone': hd=hd+np.array([sd*.32,-.10,0])                         # 두 손으로 전화기를 들기 전엔 벌려서 다가간다
            TG.append((h0,pole,fc,cr,s.ck,hd))
        for i,(_a,_c,h1,fr,sd,po,pv,pw,h) in enumerate(s.arms):
            h0,pole,fc,cr,ck,hd=TG[i]
            if cg is not None and not (fc[0]<.05 and fc[1]>.6): fc=np.full(3,float(cg[i]))+[0,.02,.05]
            hr=np.array(q['hrot'][i],float)*[1,1-.85*ck,1]+[0,0,-sd*.62*ck];s.armv(sd,hd,pole);setv(po,s.curl(pv,pw,fc));fr.now=s.curl(fr.P,fr.fw,fc,fr.D);p,t=s._w;z=-Vector(t);y=Vector((0,1,0))
            if abs(z.y)>.97: y=Vector((0,1,.3))
            x=y.cross(z).normalized();y=z.cross(x);lo=float(ss(-1.9,-2.3,h0[2])*ss(.8,1.1,abs(h0[0])));M=Matrix((x,y,z)).transposed()@Matrix.Rotation(math.pi*s.flip(h0)*(-sd)-sd*.75*lo,3,'Z')@Euler(hr).to_matrix()@Matrix.Rotation(.55*cr,3,'X');h.matrix_basis=Matrix.Translation(Vector(p+t*.085))@M.to_4x4()
        s.te.rotation_euler=(-.05*abs(q['tail']),0,.30*q['tail'])
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);w=s.fw;a=jawa(q['jaw'])
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A);B_={**A,'gain':.45,'wind':q['wind']*.35};s.wool.update(face(s.wool.P,q,s.ww),None,W(s.hd),**B_);s.tf.update(None,None,W(s.te),**B_)
        for (e,fr,sd,o,v0),(P,D) in zip(s.ears,ef): fr.update(P,lambda _,D=D:D,W(e),**A)
        for a_ in s.arms: fr=a_[3];fr.update(fr.now[0],lambda D,fr=fr:fr.now[1],W(a_[2]),**{**A,'wind':.0})
def nostril(P,sd): return ell(P,(sd*.100,-1.318,-.325),(.050,.055,.020),(0,sd*.62,0))
def nosef(P):
    """납작한 Y 꼴 분홍 코"""
    Q=ab(P);d=smin(ell(Q,(.078,-1.205,-.305),(.118,.105,.074),(0,-.45,0)),ell(P,(0,-1.215,-.385),(.066,.095,.100)),.06);return smax(d,-nostril(Q,1),.014)
