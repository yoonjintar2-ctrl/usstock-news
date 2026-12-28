"""설명용 3D(몸속·관상·사주·돈). 쓰는 법은 EXPLAIN3D.md
  python3 explain3d.py 출력.jpg sheet,이름[+옵션=값…],이름…      이름마다 한 줄(p=0,.5,1) 작은 점검표
  python3 explain3d.py 출력.jpg clip,이름[+옵션=값…][,장수,폭]    움직임 한 벌을 한 장(색 위, 투명도 아래)으로 → unpack 으로 푼다
  python3 explain3d.py 출력폴더 unpack,아틀라스.jpg,저장이름       (Actions 밖) webm(투명)+정지 webp
  python3 explain3d.py 출력.jpg quick,이름…                    블렌더 렌더 없이 점찍기로 모양만 확인(몇 초)
장면 함수는 모두 f(p,u,**옵션): p 0 정상→1 문제, u 0~1 되풀이 움직임(박동·흐름). 앞에서 본 그림은 병원 그림처럼 '그 사람의 오른쪽'이 화면 왼쪽."""
import sys,subprocess,time
from zoo import *
from scipy.spatial import cKDTree
from scipy.ndimage import zoom
pi=math.pi;V=lambda *a:np.array(a,float);L=lambda a,b,t:a+(b-a)*t
S={}
def scene(f): S[f.__name__]=f;return f
# ---------- 모양 도구
def tub(P,pts,r):
    """굵기가 변하는 관까지의 거리. pts (n,3), r 수 또는 (n,)"""
    pts=np.asarray(pts,float);m=len(pts);t=np.linspace(0,m-1,max(120,m*10));i=np.minimum(t.astype(int),m-2);w=(t-i)[:,None];Q=pts[i]*(1-w)+pts[i+1]*w
    r=np.broadcast_to(np.asarray(r,float),(m,));R=r[i]*(1-w[:,0])+r[i+1]*w[:,0];d,j=cKDTree(Q).query(P);return d-R[j]
def spl(p,n=60):
    from scipy.interpolate import CubicSpline
    p=np.array(p,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(t,p)(np.linspace(0,t[-1],n))
def rbox(P,c,h,r): q=np.abs(P-np.array(c))-np.array(h)+r;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def fm(F,lo,hi,res,s=4):
    """겉 가까이만 촘촘히 재는 빠른 등위면"""
    lo=np.array(lo,float);n=np.ceil((np.array(hi)-lo)/(res*s)).astype(int)+1;ax=[lo[i]+np.arange(n[i])*res*s for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=F(G).reshape(n);m=(n-1)*s+1;D=zoom(d,m/n,order=1,grid_mode=False,mode='nearest').astype('f');A=np.argwhere(np.abs(D)<res*s*2.4);
    if len(A): D[tuple(A.T)]=np.concatenate([F(lo+a*res) for a in np.array_split(A,max(1,len(A)//300000))])
    if not D.min()<0<D.max(): return None
    v,t,_,_=marching_cubes(D,0,spacing=(res,)*3);return v+lo,t
_M={};_C={}
KIND=dict(soft=dict(rough=.45,coat=.22,sss=.10),wet=dict(rough=.26,coat=.6,sss=.12),matte=dict(rough=.75),clay=dict(rough=.62,sss=.10,sheen=.15),metal=dict(rough=.28,metal=1),paper=dict(rough=.8))
def M(kind='soft',color=None,alpha=1,emit=0):
    k=(kind,color,alpha,emit)
    if k in _M: return _M[k]
    m=mat('ex',color or (.8,.8,.8),attr=None if color else 'Col',emit=emit,**KIND[kind]);n=m.node_tree;I=n.nodes['Principled BSDF'].inputs
    if not color: a=n.nodes.new('ShaderNodeAttribute');a.attribute_name='Glow';n.links.new(a.outputs['Color'],I['Emission Color']);I['Emission Strength'].default_value=1
    I['Alpha'].default_value=alpha;_M[k]=m;return m
def put(F,lo,hi,res=.03,col=(.8,.8,.8),kind='soft',glow=None,key=None,alpha=1,emit=0,xf=None):
    """거리함수 F → 물체. col 색 또는 색함수(P)→(n,3), glow 빛 함수(P)→(n,3), key 를 주면 모양을 다시 재지 않는다"""
    k=key and (key,res);r=_C.get(k) if k else None
    if r is None: r=fm(F,lo,hi,res);_C.update({k:r}) if k else None
    if r is None: return None
    v,f=r
    if not callable(col): return add_mesh('x',v if xf is None else xf(v),f,M(kind,tuple(col),alpha,emit))
    o=add_mesh('x',v if xf is None else xf(v),f,M(kind,None,alpha),col=np.clip(col(v),0,1));a=o.data.color_attributes.new('Glow','FLOAT_COLOR','POINT');g=glow(v) if glow else np.zeros_like(v);a.data.foreach_set('color',np.c_[g,np.ones(len(v))].astype('f').ravel());return o
def tubo(pts,r,color,kind='soft',alpha=1,emit=0,seg=20):
    pts=np.asarray(pts,float);n=len(pts);r=np.broadcast_to(np.asarray(r,float),(n,));v,f=tube(pts,r,seg);o=add_mesh('t',v,f,M(kind,tuple(color),alpha,emit))
    for e in (0,-1): ball(pts[e],r[e]*.995,color,kind,alpha,emit) if alpha==1 else None
    return o
def ball(c,r,color,kind='soft',alpha=1,emit=0,rot=(0,0,0)):
    if 'ball' not in _C: a=np.linspace(0,pi,25);_C['ball']=lathe(np.c_[np.maximum(np.sin(a),1e-4),-np.cos(a)],40)
    v,f=_C['ball'];o=add_mesh('b',v,f,M(kind,tuple(color),alpha,emit));o.location=c;o.scale=np.broadcast_to(r,3);o.rotation_euler=rot;return o
def lat(prof,color,kind='soft',loc=(0,0,0),rot=(0,0,0),alpha=1,emit=0,seg=72): v,f=lathe(prof,seg);o=add_mesh('l',v,f,M(kind,tuple(color),alpha,emit));o.location=loc;o.rotation_euler=rot;return o
def cell(c,r,rot,color=(.72,.035,.03)):               # 붉은피톨: 가운데가 얕게 눌린 원반
    a=np.linspace(0,pi,19);_C.setdefault('cell',lathe(np.c_[np.maximum(np.sin(a),1e-4),-np.cos(a)*(.20+.22*np.sin(a)**2)],28));v,f=_C['cell'];o=add_mesh('c',v,f,M('wet',color));o.location=c;o.scale=(r,)*3;o.rotation_euler=rot;return o
def front(F,x,z,y0=-3,y1=2):
    """(x,z) 에서 앞쪽(카메라 쪽) 겉면의 y"""
    x,z=np.broadcast_arrays(np.atleast_1d(np.asarray(x,float)),np.asarray(z,float));y=np.full(x.shape,float(y0))
    for _ in range(70): y=np.minimum(y+np.clip(F(np.c_[x,y,z]),0,.2)*.8,y1)
    return np.c_[x,y,z]
def mixc(a,b,t): t=np.clip(np.asarray(t,float),0,1);t=t[:,None] if t.ndim else t;return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def gs(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
ORG=dict(red=(.70,.085,.075),blue=(.10,.20,.60),bone=(.86,.76,.58),cart=(.42,.68,.86),fat=(.93,.62,.10),nerve=(.95,.72,.12),pink=(.86,.36,.32),dead=(.32,.22,.27),gold=(1.,.60,.10))
O=ORG
# ---------- ① 몸속
@scene
def heart(p,u):
    """심장: 뛰는 모습. 문제=심장 겉 혈관(관상동맥)이 기름때로 막히고 그 아래 근육이 거무스름해지며 박동이 약해진다"""
    q=(2*u)%1;c=math.exp(-((q-.30)/.10)**2);a=math.exp(-((q-.10)/.08)**2);k=1-.115*c*(1-.6*p);ka=1-.12*a*(1-.5*p)
    def body(P):
        d=smin(ell(P,(.30,.05,-.50),(.98*k,.86*k,1.28*(.5+.5*k)),(0,-.50,0)),ell(P,(-.22,-.24,-.36),(.92*k,.74*k,1.05*(.5+.5*k)),(0,-.62,0)),.22);return smin(d,ell(P,(.86*(.5+.5*k),-.08,-1.36*(.6+.4*k)),(.40,.40,.42)),.4)
    def atr(P): return np.minimum(ell(P,(-.96,.02,.42),(.56*ka,.60*ka,.66*ka)),ell(P,(.92,.16,.52),(.44*ka,.46*ka,.36*ka),(0,-.4,0)))
    F=lambda P:smin(body(P),atr(P),.10)
    h=lambda P:p*gs(P,(.72,-.5,-1.05),(.62,1.6,.66))
    put(F,(-2,-1.7,-2.1),(1.9,1.5,1.5),.035,lambda P:mixc(mixc(O['red'],(.80,.22,.19),ss(.05,-.05,atr(P)-body(P))),O['dead'],h(P)*.9),'wet')
    tubo(spl([(.02,.05,.3),(-.16,.02,1.0),(-.10,.08,1.62),(.30,.22,1.92),(.72,.42,1.70),(.82,.55,1.1)]),.33,(.80,.12,.10),'wet')
    for x,y,e in ((-.12,.10,-.12),(.20,.2,.06),(.50,.32,.2)): tubo([(x,y,1.7),(x+e*.3,y,2.05),(x+e*.6,y,2.36)],.115,(.80,.12,.10),'wet')
    tubo(spl([(.22,-.50,.10),(.38,-.36,.62),(.52,-.10,1.02),(.62,.10,1.20)]),.30,O['blue'],'wet');tubo(spl([(.55,.06,1.14),(1.0,.12,1.26),(1.42,.25,1.18)]),.19,O['blue'],'wet')
    tubo([(-.86,.12,.6),(-.84,.14,1.2),(-.82,.16,2.0)],.25,O['blue'],'wet');tubo([(-.72,.28,-.2),(-.74,.30,-1.0),(-.72,.32,-1.55)],.23,O['blue'],'wet')
    A=spl([(.55,.30),(.46,-.05),(.60,-.50),(.86,-1.0),(.98,-1.45)],40);R=spl([(-.12,.22),(-.50,.10),(-.78,-.25),(-.72,-.75),(-.40,-1.05)],40);D=spl([(.60,-.50),(.95,-.62),(1.18,-.92)],20)
    bl=lambda t,c_,w:np.exp(-((t-c_)/w)**2)
    for X,r in ((A,.075),(R,.070),(D,.050)):
        Q=front(F,X[:,0],X[:,1]);t=np.linspace(0,1,len(Q));Q[:,1]-=.02;dim=X is not R
        n=int(len(Q)*(.33 if X is A else 0)) if dim else len(Q)
        if n>1: tubo(Q[:n+1],r*(1-.3*t[:n+1]),(.95,.13,.09),'wet')
        if dim: tubo(Q[n:],r*(1-.4*t[n:]),tuple(mixc((.95,.13,.09),(.30,.10,.14),p)),'wet')
        if X is A and p>.02: tubo(Q[n-5:n+6],r*(1.05+.55*p*bl(np.linspace(-1,1,11),0,.6)),O['fat'],'soft',emit=.25*p)
    return dict(w=5.0,c=(.0,.18),az=-6,el=4)
@scene
def vessel(p,u,clot=1):
    """혈관을 가로로 자른 단면: 깨끗함 → 벽 안쪽에 기름때(죽상반) → 거의 막힘. p>.85 이면 피떡까지"""
    a=np.linspace(0,2*pi,144,endpoint=False);w=np.exp(-((np.angle(np.exp(1j*(a+pi/2+.25))))/1.25)**2);ri=1.34-1.02*p*w-.18*p;ro=np.full(144,1.86);rm=np.full(144,1.40);wob=1+.03*p*np.sin(a*5+1)+.02*p*np.sin(a*9);ri=ri*wob
    lx=np.cos(a);lz=np.sin(a);c=-.30*p*0
    def ring(r0,r1,y0,y1,col,kind='soft',bev=.05,emit=0):       # 앞면이 둥글게 깎인 고리
        pr=[(r0,y1),(r0,y0+bev),(r0+bev*.3,y0+bev*.3),(r0+bev,y0),(r1-bev,y0),(r1-bev*.3,y0+bev*.3),(r1,y0+bev),(r1,y1)];v=np.concatenate([np.c_[r*lx,np.full(144,y),r*lz] for r,y in pr]);n=144;f=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(7) for j in range(n)];return add_mesh('r',v,f,M(kind,tuple(col),1,emit))
    ring(rm+.16,ro,0,4.5,(.72,.12,.11),'wet');ring(rm-.02,rm+.17,.03,4.5,(.90,.38,.33));
    if p>.01: ring(np.minimum(ri+.055,rm-.03),rm-.015,.02+.05*(1-p),4.5,O['fat'],'soft',min(.05,.02+.03*p),.05)
    ring(ri,ri+np.minimum(.06,np.maximum(rm-ri,.03)),.0,4.5,(.97,.60,.54),'wet',.02)
    if p>.05:                                       # 기름 알갱이
        r=np.random.default_rng(3)
        for i in range(26):
            t=-pi/2-.25+r.normal()*.75;j=int((t%(2*pi))/(2*pi)*144)%144;g=rm[j]-ri[j]-.12
            if g>.12: x=ri[j]+.09+g*r.uniform(.15,.8);ball((x*math.cos(t),.0,x*math.sin(t)),min(.11,g*.35)*r.uniform(.6,1),(1.,.80,.30),'wet')
    r=np.random.default_rng(5);cz=.62*p;n=30
    for i in range(n):
        f=(u*(1-.0)+r.random())%1;y=L(3.6,-1.5,f)if p<.8 else L(3.6,.35,f);t=r.uniform(0,6.28);m=math.sqrt(r.random())*.82*np.interp(t%(2*pi),a,ri)*(.80 if p>.5 else 1);q=r.uniform(-1,1,3)
        if r.random()<.55*p: continue
        s=min(1,f/.08,(1-f)/.12)*(.23-.05*p);cell((m*math.cos(t),y,m*math.sin(t)),s,(1.2+q[0]*.6+u*2*pi*round(q[1]),q[1],q[2]*2))
    if clot and p>.7:
        k=ss(.7,1,p);r=np.random.default_rng(8);X=ri*lx;Z=ri*lz;cx,cz=X.mean(),Z.mean()
        F=lambda P:smin(ell(P,(cx,.35,cz+.05),(.80*k,.40,.60*k)),noise(P,5,4)*.10+ell(P,(cx,.32,cz),(.86*k,.36,.52*k)),.1)+.03*noise(P,9,2);put(F,(-1.4,-.4,-1),(1.4,1.1,1.6),.03,(.30,.012,.02),'wet')
    return dict(w=4.9,c=(.22,.10),az=16,el=12)
LOBE=dict(front=(-1.15,.55),top=(.25,1.10),back=(1.45,.10),side=(-.25,-.45),small=(1.15,-1.0),memory=(-.05,-.40))
@scene
def brain(p,u,glow=''):
    """뇌 옆모습(얼굴이 왼쪽). 문제=쪼그라들고 주름 고랑이 넓어짐. glow=front(이마엽) top back side small(소뇌) memory(기억 자리) 중 하나를 밝힘"""
    k=1-.085*p;W=.085+.085*p;dp=.12+.10*p
    def fold(P):
        Q=P*V(1,1,1)+np.stack([noise(P,1.3,31+i,2) for i in range(3)],1)*.55;n=np.sin(Q[:,0]*3.5+1.5*np.sin(Q[:,2]*2.6+Q[:,1]))+np.sin(Q[:,2]*4.2+1.4*np.sin(Q[:,0]*2.2+1)+Q[:,1]*2.4);return np.exp(-(n/(W*8))**2)
    def cer(P):
        d=smin(ell(P,(-.15,0,.32),(1.78*k,1.22*k,1.22*k)),ell(P,(.72,0,.15),(1.08*k,1.10*k,.98*k)),.4);t=ell(P,(-.42,-.52,-.48),(1.02*k,.62*k,.46*k),(0,.20,0));d=smin(d,t,.05);return d
    sy=spl([(-1.05,-1,-.16),(-.4,-1.1,-.02),(.3,-1.1,.24),(.75,-1,.42)],30)
    F=lambda P:cer(P)+dp*fold(P)*ss(-.35,-.02,cer(P)+.12)+.12*np.exp(-(tub(P*V(1,.25,1),sy*V(1,.25,1),0)/(.055+.05*p))**2)
    def cb(P): d=ell(P,(1.10,0,-.92),(.74*k,.82*k,.50*k),(0,-.15,0));return d+.028*np.sin(P[:,2]*34+P[:,0]*5+3*np.cos(P[:,0]*2))
    def gl(P,m=1):
        if not glow: return np.zeros_like(P)
        x,z=LOBE[glow];g=np.exp(-((P[:,0]-x)/(.62 if glow!='memory' else .42))**2-((P[:,2]-z)/(.55 if glow!='memory' else .20))**2)*(.7+.3*math.cos(2*pi*u));return g[:,None]*V(1,.42,.05)*.75*m
    put(F,(-2.2,-1.6,-1.4),(2.1,1.5,1.8),.032,lambda P:mixc(mixc((.86,.40,.36),(.62,.18,.20),fold(P)*.75),mixc((.62,.50,.47),(.34,.24,.25),fold(P)),p*.85),'soft',gl)
    put(cb,(.2,-1,-1.7),(2.,1,-.2),.028,lambda P:mixc(mixc((.78,.30,.28),(.55,.15,.17),.5-.5*np.sin(P[:,2]*34+P[:,0]*5+3*np.cos(P[:,0]*2))),(.52,.42,.41),p*.7),'soft',gl if glow=='small' else None)
    tubo(spl([(.30,0,-.35),(.42,0,-.95),(.58,0,-1.45),(.66,0,-2.1)]),np.linspace(.36,.21,60),mixc((.90,.62,.48),(.66,.55,.48),p),'soft')
    return dict(w=5.0,c=(-.05,-.12),az=-10,el=10)
@scene
def knee(p,u):
    """무릎(앞에서 본 오른쪽 무릎). 문제=하늘색 연골이 닳아 얇아지고 틈이 좁아지며 뼈 가장자리에 가시처럼 돋음(골극)"""
    g=.36-.25*p;t=.13*(1-.93*p);tl=.13*(1-.55*p);dz=lambda x:g*(1 if x<0 else 1)
    sh=.10*p   # 안쪽(화면 오른쪽)이 더 좁아진다
    def fem(P):
        s=tub(P,[(0,0,.9),(0,0,1.7),(0,0,2.9)],[.62,.42,.42]);c=smin(ell(P,(-.62,0,.62-g*0),(.62,.72,.56)),ell(P,(.62,0,.60),(.62,.72,.58)),.10);return smax(smin(s,c,.45),-ell(P,(0,-.1,.05),(.24,1.2,.34)),.10)
    Z0=.02                                           # 넙다리뼈 바닥
    top=-g
    def tib(P): d=smin(rbox(P,(0,0,top-.30),(1.16,.68,.27),.24),tub(P,[(0,0,top-.4),(0,0,top-1.2),(0,0,-3.0)],[.72,.44,.38]),.35);d=smax(d,-ell(P,(-.60,0,top+.33),(.62,.8,.36)),.05);d=smax(d,-ell(P,(.60,0,top+.33),(.62,.8,.36)),.05);return smin(d,ell(P,(0,0,top-.05),(.14,.2,.13)),.08)
    if p>.05:
        sp=lambda P:np.minimum.reduce([ell(P,(sx*1.17,-.12,z),(.22*p,.20*p,.13*p),(0,sx*r,0)) for sx,z,r in ((-1,.50,.5),(1,.42,.6),(-1,top-.12,-.5),(1,top-.10,-.6))])
        F1=lambda P:smin(fem(P),sp(P),.12);F2=lambda P:smin(tib(P),sp(P),.12)
    else: F1,F2=fem,tib
    red=lambda P,z:p*.75*(gs(P,(.65,-.2,z),(.50,1.2,.16))+.6*gs(P,(-.65,-.2,z),(.40,1.2,.13)))
    put(F1,(-1.7,-1.1,-.2),(1.7,1.1,2.75),.034,lambda P:mixc(O['bone'],(.80,.13,.08),red(P,.03)),'soft')
    put(F2,(-1.7,-1.1,-2.6),(1.7,1.1,.4),.034,lambda P:mixc(O['bone'],(.80,.13,.08),red(P,top-.05)),'soft')
    tubo([(-1.18,.30,top-.72),(-1.12,.32,top-1.1),(-1.0,.3,-3.0)],[.25,.17,.16],O['bone'])
    ho=lambda P,s:(.10*p*np.maximum(0,noise(P*V(1,1,0),4.5,s))+.05*p*(P[:,0]>0))
    ca=lambda P:smax(smax(fem(P)-t-.02+ho(P,3),-(fem(P)-.004),.01),P[:,2]-.42,.05)
    cb=lambda P:smax(smax(smax(tib(P)-t-.02+ho(P,6),-(tib(P)-.004),.01),-(P[:,2]-top+.10),.04),np.abs(P[:,0])-1.08,.05)
    put(ca,(-1.5,-1.1,-.3),(1.5,1.1,.6),.022,O['cart'],'wet');put(cb,(-1.4,-1,top-.3),(1.4,1,top+.35),.022,O['cart'],'wet')
    for sx in (-1,1):                                # 반달 연골판
        h=.10*(1-.5*p);put(lambda P:smax(rbox(P,(sx*.98,0,(top+.10)),(.22,.55,h),.06),-ell(P,(sx*.58,0,0),(.42,.9,.5)),.05),(sx*.98-.4,-.8,top-.2),(sx*.98+.4,.8,top+.4),.024,mixc((.62,.82,.90),(.75,.55,.40),p*.7),'wet')
    put(lambda P:ell(P,(0,-.98,1.12),(.46,.20,.50))+.02*noise(P,3,3),(-.7,-1.4,.4),(.7,-.6,1.8),.03,mixc(O['bone'],(1,.9,.72),.4),key='pat')
    return dict(w=4.4,c=(0,-.05),az=-14,el=7)
@scene
def spine(p,u):
    """허리뼈를 옆에서 반으로 자른 모습(왼쪽이 배, 오른쪽이 등). 문제=아래쪽 디스크 속 젤리(주황)가 등 쪽으로 밀려 신경(노랑)을 누름"""
    Zs=[1.72,.42,-.88];X=lambda z:-.24*np.cos((z+.1)*.95)+.12;cut=lambda P,d:smax(d,-P[:,1],.03);hot=.75+.25*math.cos(4*pi*u)
    B=[];
    for i,z in enumerate(Zs):
        x=X(z);a=(-.16,0,.14)[i]
        def f(P,x=x,z=z,a=a):
            c,s=math.cos(a),math.sin(a);q=P-V(x,0,z);q=np.c_[q[:,0]*c-q[:,2]*s,q[:,1],q[:,0]*s+q[:,2]*c];b=rbox(q,(0,0,0),(.76,.85,.43),.16)+.07*np.exp(-(q[:,2]/.22)**2)
            sp=tub(q,[(1.28,0,.12),(1.75,0,-.10),(2.10,0,-.34)],[.17,.20,.19]);sp=np.maximum(sp,np.abs(q[:,1])-.16);return np.minimum(b,sp)
        put(lambda P,f=f:cut(P,f(P)),(x-1.1,-.1,z-.9),(x+2.5,1,z+.7),.03,lambda P:mixc(O['bone'],(.90,.60,.42),(P[:,1]<.05)*.35*(.6+.4*noise(P,9,2))),'soft',key=f'v{i}')
    put(lambda P:cut(P,rbox(P,(X(-2.1)+.05,0,-2.22),(.72,.85,.42),.18)),(-1.2,-.1,-2.9),(1.2,1,-1.6),.03,O['bone'],key='sac')
    for i,(z,q) in enumerate(((1.07,.12*p),(-.23,.15*p),(-1.52,p))):       # 디스크
        x=X(z);h=.225*(1-(.42 if i==2 else .1)*q)
        ann=lambda P:cut(P,smin(rbox(P,(x-.02,0,z),(.80+.03*q,.88,h),.12),ell(P,(x+.80,0,z),(.10+.10*q,.3,h*.9)),.05))
        nu=lambda P:smin(ell(P,(x+.02+.25*q,0,z),(.42-.05*q,.5,h*.72)),np.minimum(tub(P,[(x+.2,0,z),(x+.6,0,z),(x+.6+.62*q,0,z-.03)],[h*.62,h*.45,.05+.21*q]),ell(P,(x+.62+.52*q,0,z-.04),(.05+.26*q,.05+.30*q,.05+.21*q))) if i==2 and q>.03 else np.full(len(P),9.),.10)
        put(ann,(x-1.2,-.1,z-.4),(x+1.3,1.1,z+.4),.026,(.30,.55,.78),'wet')
        put(lambda P:smax(nu(P),-(P[:,1]+.045),.03),(x-.8,-.2,z-.5),(x+1.7,1.1,z+.5),.024,(1.,.40,.05),'wet',emit=.08+.10*(q if i==2 else 0))
    N=np.array([(X(z)+1.12+ .20*p*math.exp(-((z+1.55)/.36)**2),.10,z) for z in np.linspace(2.45,-2.7,60)]);red=lambda P:p*np.exp(-((P[:,2]+1.55)/.42)**2)
    put(lambda P:np.minimum.reduce([tub(P,N,.15)]+[tub(P,spl([(X(z)+1.12,.05,z),(X(z)+1.25,-.10,z-.22),(X(z)+1.36,-.22,z-.62)],20),.075) for z in (1.15,-.15,-1.45)]),(-.4,-.5,-2.8),(2.2,.6,2.6),.028,lambda P:mixc(O['nerve'],(1,.05,.02),red(P)),'wet',lambda P:(red(P)*hot)[:,None]*V(1,.05,.01)*.9)
    return dict(w=5.2,c=(.45,-.15),az=-7,el=5)
@scene
def kidney(p,u):
    """콩팥 한 쌍과 소변길(화면 오른쪽 콩팥은 속을 보이게 자름). 문제=작아지고 거칠고 칙칙해짐"""
    k=1-.24*p
    def kid(P,cx,cz): q=(P-V(cx,0,cz))/k;q[:,0]*=(1 if cx>0 else -1);d=ell(q,(0,0,0),(.66,.46,1.12),(0,-.14,0));return (smax(d,-ell(q,(-.72,0,0),(.36,.9,.42)),.30)+p*(.055*noise(q,5.5,7)+.03*noise(q,11,3)))*k
    c0=mixc((.60,.12,.09),(.33,.20,.17),p);A,B=(-1.28,.12),(1.28,.40)
    put(lambda P:kid(P,*A),(-2.4,-.8,-1.4),(-.2,.8,1.6),.032,lambda P:mixc(c0,c0*.6,ss(0,.8,noise(P,5.5,7))*p),'wet')
    F=lambda P:kid(P,*B);cz=B[1]
    def inn(P):
        q=(P-V(B[0],0,cz))/k;x=q[:,0]+.18;z=q[:,2];a=np.arctan2(z*.62,x);r=np.hypot(x/.66,z/1.12);c=np.broadcast_to(mixc((.80,.30,.20),(.46,.32,.27),p),P.shape).copy();w=np.abs(((a+pi/2)/(pi/6)+.5)%1-.5);py=(r<.88)&(r>.36)&(w<.40*(r-.28)/.6)&(np.abs(a)<1.75);c[py]=mixc((.60,.07,.06),(.36,.18,.16),p);pv=(r<.40)|((x<.05)&(np.abs(z)<.30));c[pv]=(.95,.74,.42);return np.where((P[:,1]<.03)[:,None],c,c0)
    put(lambda P:smax(F(P),-P[:,1],.03),(.2,-.1,-1.1),(2.4,.8,1.9),.022,inn,'wet')
    tubo([(-.17,.25,2.0),(-.17,.25,-1.9)],.17,(.80,.10,.08),'wet');tubo([(-.02+.2,.28,2.0),(.18,.28,-1.9)],.19,O['blue'],'wet')
    for (cx,z),s in ((A,-1),(B,1)):
        e=cx-s*.40*k;tubo(spl([(s*.1,.22,z+.18),(cx*.4,.12,z+.15),(e,.1,z+.10)],20),.085,(.80,.10,.08) if s>0 else O['blue'],'wet')
        U=spl([(e+s*.05,.02,z-.10),(cx-s*.68,.0,z-.45),(cx-s*.72,-.02,-.9),(s*.42,-.05,-1.72)],50);tubo(U,.075+.05*np.exp(-np.linspace(0,9,50)),(.95,.70,.36),'wet')
        for i in range(4):
            f=(u+i/4)%1
            if i/4<1-.55*p: j=int(f*49);ball(U[j]+V(0,-.10,0),.055*(1-.2*p),(1.,.78,.10),'wet',emit=.4)
    ball((0,.0,-2.0),(.58,.42,.42),(.90,.50,.42),'wet');return dict(w=5.3,c=(0,-.15),az=0,el=5)
@scene
def liver(p,u):
    """간(앞모습, 큰 쪽이 화면 왼쪽). p 0 건강 → .5 지방간(누렇게 붓고 기름방울) → 1 굳은 간(작아지고 울퉁불퉁)"""
    f=ss(0,.45,p)*(1-ss(.6,1,p));c=ss(.55,1,p);k=1+.07*f-.17*c
    r=np.random.default_rng(2);H=np.c_[r.uniform(-1.9,1.7,420),r.uniform(-1,1,420),r.uniform(-1.2,1.2,420)];T=cKDTree(H)
    def F(P):
        q=P/k;d=smin(ell(q,(-.72,.05,.0),(1.22,.92,1.05),(0,.12,0)),ell(q,(.55,-.05,.34),(1.30,.62,.52),(0,-.10,0)),.35);d=smax(d,-(q[:,2]+.82-.42*(q[:,0]+.6)),.22);d=d+.10*np.exp(-((q[:,0]-.30-.1*q[:,2])/.045)**2)*(q[:,1]<0)
        if c>0: a,_=T.query(q,2);d=d-c*(.10*np.sqrt(np.clip((a[:,1]-a[:,0])/.22,0,1))-.05)
        return d*k
    h0=(.50,.085,.060);col=mixc(mixc(h0,(.90,.52,.16),f),(.50,.27,.15),c)
    def C(P):
        o=np.broadcast_to(col,P.shape)
        if c>0: a,_=T.query(P/k,2);o=mixc(o,(.26,.12,.08),c*.8*(1-np.clip((a[:,1]-a[:,0])/.10,0,1)))
        return o
    put(F,(-2.4,-1.3,-1.5),(2.3,1.3,1.5),.034,C,'wet')
    if f>.05:
        q=r.uniform((-1.7,-.62),(1.3,.72),(60,2));X=front(F,q[:,0],q[:,1],-2,1)
        for x in X[X[:,1]<.35]: ball(x,.10*f*r.uniform(.5,1.1),(1.,.80,.30),'wet')
    ball((-.42,-.30,-1.0*k),(.24,.24,.42),(.16,.42,.10),'wet',rot=(0,.25,0));tubo(spl([(-.34,-.1,-.72),(-.05,.05,-.95),(.02,.1,-1.45)],20),.07,(.25,.50,.12),'wet')
    return dict(w=4.7,c=(-.05,-.10),az=4,el=6)
@scene
def stomach(p,u):
    """위: 앞을 열어 속 주름을 보임(식도는 위, 불룩한 쪽이 화면 오른쪽, 샘창자는 왼쪽). 문제=아래쪽 벽이 둥글게 헒(궤양)"""
    w=.03*math.sin(2*pi*u);C_=spl([(.10,0,2.2),(.16,0,1.45),(.55,0,.95),(.78,0,.20),(.52,0,-.62),(-.15,0,-1.02),(-.82,0,-.78),(-1.18,0,-.42)],60);t=np.linspace(0,1,60);R=np.interp(t,[0,.17,.25,.36,.52,.66,.78,.90,.96,1],[.19,.20,.42,.88,.92,.76,.60,.42,.22,.20])+w*np.exp(-((t-.72)/.1)**2)
    fun=lambda P:ell(P,(.86,0,1.05),(.80,.74,.72));out=lambda P:smin(tub(P,C_,R),fun(P),.25)
    duo=spl([(-1.15,0,-.44),(-1.62,.05,-.42),(-1.78,.1,-1.0),(-1.62,.1,-1.72),(-.9,.12,-1.90)],40)
    win=lambda P:smax(ell(P,(.28,-1.0,-.12),(1.10,1.05,1.22),(0,.35,0)),tub(P*V(1,.0,1),C_[14:50]*V(1,0,1),R[14:50]*.80),.10)
    ul=V(-.02,.40,-.92)
    fold=lambda P:.05*np.sin(14*(P[:,0]*.75+P[:,2]*.30)+2.2*np.sin(P[:,2]*2.5)+noise(P,2,3))
    def F(P):
        o=out(P);i=o+.17+fold(P);d=smax(smax(o,-i,.03),-win(P),.06)
        if p>.02: g=gs(P,ul,(.30*p**.5,.6,.24*p**.5));d=d-.10*p*np.exp(-((np.sqrt(((P[:,0]-ul[0])/.33)**2+((P[:,2]-ul[2])/.26)**2)/p**.5-1)/.28)**2)*(i<.05)*(P[:,1]>0)+.10*p*g*(P[:,1]>0)
        return d
    def C(P):
        o=out(P);inn=ss(-.05,-.12,o);c=mixc((.86,.30,.27),mixc((.98,.62,.52),(.86,.36,.32),.5+10*fold(P)),inn)
        if p>.02: rr=np.sqrt(((P[:,0]-ul[0])/.33)**2+((P[:,2]-ul[2])/.26)**2)/p**.5;m=(P[:,1]>0)*(inn>.5);c=mixc(c,(.80,.03,.03),m*ss(1.55,.9,rr));c=mixc(c,(.98,.80,.52),m*ss(.75,.45,rr)*p)
        return c
    put(F,(-1.6,-1.1,-1.8),(1.9,1.1,2.1),.030,C,'wet');tubo(duo,.23,(.88,.40,.30),'wet');tubo(C_[:9]+V(0,0,.0),.21,(.86,.34,.30),'wet')
    return dict(w=4.8,c=(-.02,.08),az=0,el=7)
def haus(pts,r,n,a=.16): t=np.linspace(0,1,len(pts));return r*(1-a+2*a*np.abs(np.sin(pi*n*t))**.7)
COL=lambda:np.concatenate([bezq for bezq in (spl([(-1.55,0,-1.15),(-1.62,0,-.3),(-1.60,0,.75),(-1.36,-.02,1.22),(-.8,-.12,1.16),(0,-.18,.98),(.8,-.12,1.18),(1.34,0,1.45),(1.62,.02,1.0),(1.62,0,.1),(1.56,0,-.75),(1.22,-.02,-1.22),(.72,-.05,-1.12),(.38,-.05,-1.30),(.10,0,-1.62),(.04,.05,-2.2)],220),)])
@scene
def colon(p,u):
    """큰창자 전체(맹장이 화면 왼쪽 아래). 문제=내려오는 쪽 벽에 용종이 돋음(들여다보는 창으로 보임)"""
    C_=COL();t=np.linspace(0,1,220);R=haus(C_,.33,24)*np.interp(t,[0,.08,.6,.85,1],[1.28,1.12,.95,.82,.80]);c=C_[int(.58*220)]
    c=V(1.60,0,.18);F0=lambda P:tub(P,C_,R);win=lambda P:ell(P,c+V(0,-.42,0),(.25,.42,.62))
    F=lambda P:smax(smax(F0(P),-(F0(P)+.085),.02),-win(P),.04)
    put(F,(-2.2,-.8,-2.4),(2.2,.8,2.1),.030,lambda P:mixc((.90,.44,.36),(.97,.68,.58),ss(-.03,-.07,F0(P))),'wet',key='colon')
    tubo(spl([(-1.45,0,-1.5),(-1.35,-.05,-1.85),(-1.15,-.05,-1.95),(-1.05,-.05,-1.78)],20),.085,(.86,.36,.30),'wet');tubo(spl([(-.55,.0,-1.05),(-.9,.05,-.95),(-1.25,0,-.90)],20),.15,(.96,.66,.52),'wet')
    r=np.random.default_rng(4);Q=spl([(-.6,.1,-1.05),(.3,.0,-.95),(.85,.1,-.6),(0,-.05,-.45),(-.95,.1,-.35),(-.5,.0,.05),(.5,-.05,-.05),(1.0,.1,.25),(.2,.0,.50),(-.8,.1,.45)],200);tubo(Q,.215,(.97,.72,.58),'soft')
    if p>.03: tubo([c+V(0,.22,-.02),c+V(-.02,.05,0),c+V(-.03,-.12,.02)],.07*p,(.90,.25,.22),'wet');ball(c+V(-.03,-.16,.05),.215*p,(.86,.05,.05),'wet',emit=.12+.10*math.cos(2*pi*u))
    return dict(w=5.0,c=(0,-.1),az=0,el=5)
@scene
def polyp(p,u):
    """큰창자 속을 길게 열어 본 모습. 밋밋한 벽 → 버섯처럼 자란 용종"""
    def F0(P): x=P[:,0];r=np.hypot(P[:,1],P[:,2]);return r-(1.42-.20*np.exp(-(((x+.0)%1.5-.75)/.17)**2))
    F=lambda P:smax(smax(smax(F0(P)-.22,-F0(P),.05),-(P[:,1]+.25+.25*P[:,2]*0),.06),np.abs(P[:,0])-2.35,.06)
    put(F,(-2.6,-.6,-1.9),(2.6,1.9,1.9),.032,lambda P:mixc((.98,.62,.52),(.86,.33,.28),ss(.08,.16,F0(P))),'wet',key='open')
    b=V(.05,.55,-1.12);q=ss(0,1,p)
    if p>.02:
        F2=lambda P:smin(tub(P,[b+V(0,.1,-.25),b+V(.03,-.02,.30*q),b+V(.0,-.10,.70*q)],[.40*q+.05,.20*q,.22*q]),ell(P,b+V(0,-.14,.95*q),(.56*q,.50*q,.42*q))+.05*q*noise(P,6.5,5),.12);put(F2,(-.9,-.4,-1.7),(1.,1.4,.7),.028,lambda P:mixc((.96,.52,.44),(.80,.07,.07),ss(-.9,-.4,P[:,2])*q),'wet')
    return dict(w=5.1,c=(0,-.05),az=-8,el=10)
@scene
def prostate(p,u):
    """방광과 전립선을 앞에서 반으로 자른 모습. 문제=전립선(밤톨)이 커져 가운데 소변길을 조이고 소변이 남음"""
    k=1+.55*p;cut=lambda P,d:smax(d,-P[:,1],.03);w=.17*(1-.80*p);bz=.85
    bo=lambda P:smin(ell(P,(0,0,bz),(1.42,1.0,1.18)),tub(P,[(0,0,-.1),(0,0,-.3)],.36),.35);bi=lambda P:smin(ell(P,(0,0,bz+.02),(1.42-.20-.08*p,.8,1.18-.18-.08*p)),tub(P,[(0,0,.2),(0,0,-.5)],[.20,w]),.16)
    pr=lambda P:np.minimum(ell(P,(-.42*k,0,-1.0),(.56*k,.6*k,.62*k)),0*P[:,0]+9);pz=-.92-.12*p;pr=lambda P:smin(ell(P,(-.36*k,0,pz),(.50*k,.55*k,.60*k)),ell(P,(.36*k,0,pz),(.50*k,.55*k,.60*k)),.12)
    cz=lambda z:w+0*z
    lum=lambda P:np.hypot(P[:,0],P[:,1])-(L(.17,w,np.exp(-((P[:,2]-pz)/(.55*k))**4)))
    put(lambda P:cut(P,smax(smax(bo(P),-bi(P),.03),-lum(P)*1-(P[:,2]>.6)*9,.02)),(-1.8,-.1,-.8),(1.8,1.2,2.3),.028,lambda P:mixc((.90,.42,.34),(.98,.70,.58),ss(.0,.1,P[:,1]<.02)),'wet')
    put(lambda P:cut(P,smax(pr(P),-lum(P),.03)),(-1.9,-.1,-2.2),(1.9,1.1,.3),.028,lambda P:mixc(mixc((.72,.36,.22),(.80,.12,.08),p*.8),(.95,.62,.40),.45*(np.hypot(P[:,0],0)>.55*k)),'wet')
    put(lambda P:cut(P,smax(np.hypot(P[:,0],P[:,1])-.34,-lum(P),.03)+np.maximum(0,P[:,2]-pz)+np.maximum(0,-2.35-P[:,2])),(-.6,-.1,-2.6),(.6,.6,-1.0),.026,(.93,.52,.42),'wet')
    lv=L(1.05,1.62,p)-.05*math.sin(2*pi*u)*(1-p);put(lambda P:smax(smax(np.minimum(bi(P)+.02,lum(P)+.03+(P[:,2]>.4)*9),P[:,2]-lv,.03),.06-P[:,1],.02),(-1.5,0,-2.5),(1.5,1.1,2.2),.028,(.98,.70,.07),'wet',emit=.12)
    n=6
    for i in range(n):
        f=(u+i/n)%1
        if p>.6 and i%3: continue
        ball((0,.02,-2.35-.55*f),(.085*(1-.45*p),.085*(1-.45*p),.12*(1-.4*p)*min(1,(1-f)*5)),(.98,.72,.08),'wet',emit=.2)
    return dict(w=5.4,c=(0,-.38),az=0,el=4)
@scene
def eye(p,u):
    """눈을 옆에서 반으로 자른 모습(왼쪽이 앞). 문제=수정체(렌즈)가 뿌옇게 되어 빛이 뒤쪽 망막에 모이지 못함"""
    R=1.62;cut=lambda P,d:smax(d,-P[:,1],.02);r=lambda P:np.linalg.norm(P,axis=1)
    hole=lambda P:np.maximum(P[:,0]+1.22,np.hypot(P[:,1],P[:,2])-1.02)
    put(lambda P:cut(P,smax(smax(r(P)-R,-(r(P)-R+.15),.02),-hole(P),.03)),(-1.8,-.1,-1.8),(1.8,1.8,1.8),.026,lambda P:np.where((r(P)<R-.125)[:,None],V(.93,.30,.12),np.where((r(P)<R-.07)[:,None],V(.60,.10,.08),V(.93,.90,.85))),'soft',key='scl')
    cor=lambda P:np.linalg.norm(P-V(-.80,0,0),axis=1)-1.10
    put(lambda P:cut(P,smax(smax(cor(P),-(cor(P)+.09),.02),P[:,0]+1.16,.03)),(-2.1,-.1,-1.2),(-1.,1.3,1.2),.024,(.62,.86,.98),'wet',key='cor',alpha=.55)
    for s in (-1,1): put(lambda P:cut(P,smax(np.abs(P[:,0]+1.12+.10*(1-np.hypot(P[:,1],P[:,2])))-.055,smax(np.hypot(P[:,1],P[:,2])-1.0,.40-np.hypot(P[:,1],P[:,2]),.03),.04)),(-1.4,-.1,-1.1),(-.8,1.1,1.1),.022,(.30,.13,.04),'soft',key='iris') if s>0 else None
    ln=lambda P:np.maximum(np.linalg.norm(P-V(-.28,0,0),axis=1)-.86,np.linalg.norm(P-V(-1.22,0,0),axis=1)-.78);ln=lambda P:ell(P,(-.76,0,0),(.31,.68,.68))
    lc=mixc((.50,.82,1.),(.86,.78,.55),ss(0,.7,p));put(ln,(-1.2,-.8,-.8),(-.3,.8,.8),.024,tuple(np.round(lc,3)),'wet',alpha=.38+.60*float(ss(0,.8,p)),emit=.10)
    if p>.2: [ball((-.80+x*.13,y,z),s_*p,(.95,.93,.84),'matte') for x,y,z,s_ in ((-.4,-.56,.15,.10),(.3,-.60,-.12,.12),(-.2,-.52,-.32,.08),(.5,-.50,.36,.08),(0,-.62,.0,.12))]
    for z in (.70,-.70): tubo([(-.76,.05,z*.98),(-.92,.05,z*1.35)],.035,(.80,.45,.35),'soft')
    tubo(spl([(1.45,.25,-.25),(1.9,.25,-.36),(2.45,.25,-.62)],20),.25,O['nerve'],'soft');tgt=V(1.44,-.0,.02);fl=.85+.15*math.sin(4*pi*u)
    for z in (-.30,0,.30):                          # 빛줄기: 흐려지면 흩어진다
        tubo([(-3.05,-.02,z),(-.95,-.02,z)],.040,(1.,.75,.18),'matte',emit=1.6*fl)
        if p<.97: tubo([(-.55,-.02,z*.92),(L(1.44,.3,p),-.02,L(z*.02,z*.7+.05*np.sign(z),p))],[.036,.026],(1.,.75,.18),'matte',emit=1.5*fl*(1-p)+.02,alpha=float(1-.8*p))
    if p>.15:
        for a in np.linspace(-.85,.85,7): tubo([(-.48,-.02,.55*a),(-.48+(.5+.35*p)*math.cos(a),-.02,.55*a+(.5+.35*p)*math.sin(a))],[.030,.012],(1.,.86,.55),'matte',emit=.5*p,alpha=.65*p)
    ball(tgt,.15*(1-p)+.001,(1.,.80,.30),'matte',emit=3*fl)
    return dict(w=5.6,c=(-.25,0),az=-3,el=4)
@scene
def ear(p,u):
    """귀 속: 귓바퀴 → 귓구멍 → 고막 → 작은 뼈 셋 → 달팽이관 → 신경. 문제=달팽이관이 지쳐 소리 신호가 신경까지 못 감"""
    cut=lambda P,d:smax(d,-(P[:,1]+.0),.03);ca=spl([(-1.75,0,.02),(-1.1,0,.10),(-.5,0,.0),(.02,0,-.06)],40)
    tis=lambda P:smax(smax(rbox(P,(-.35,.5,-.05),(1.15,.5,1.45),.30),-tub(P,ca,np.linspace(.34,.25,40)),.06),-ell(P,(.42,0,.12),(.44,.42,.56)),.05)
    put(lambda P:cut(P,tis(P)),(-1.7,-.1,-1.7),(1.1,1.2,1.6),.030,lambda P:mixc((.95,.66,.50),(.90,.50,.40),ss(.0,.16,-tis(P))*(P[:,1]<.03)*.8),'soft',key='tis')
    def pin(P): d=ell(P,(-1.92,.12,.18),(.24,.62,1.28),(0,-.10,0));d=smin(d,ell(P,(-1.86,.05,-1.05),(.20,.34,.38)),.2);d=smax(d,-ell(P,(-2.16,-.05,.30),(.20,.40,.86),(0,-.12,0)),.10);d=smin(d,tub(P,spl([(-2.02,-.25,.75),(-2.05,-.02,.35),(-1.98,-.12,-.35)],20),.10),.10);return smax(d,-tub(P,ca,.27),.05)
    put(pin,(-2.6,-.8,-1.6),(-1.3,1,1.7),.028,(.95,.66,.50),'soft',key='pin')
    vb=.03*math.sin(6*pi*u);ball((.06+vb,.02,-.06),(.045,.32,.34),(.97,.82,.66),'wet',rot=(0,.28,0))
    b=(.93,.86,.70);tubo([(.12+vb,-.05,-.18),(.18+vb,-.05,.10),(.24+vb,-.05,.34)],[.05,.06,.12],b);tubo([(.34+vb,-.05,.36),(.50+vb,-.05,.30),(.54+vb,-.05,.02)],[.13,.09,.05],b);tubo([(.58+vb,-.05,.0),(.80+vb,-.05,.08)],.035,b);tubo([(.58+vb,-.05,.0),(.80+vb,-.05,-.10)],.035,b);ball((.84+vb,-.05,-.01),(.04,.10,.15),b)
    t=np.linspace(0,1,150);a=t*2.6*2*pi;r=L(.60,.05,t**.85);H=np.c_[1.52-r*np.cos(a),-.02-.42*t,-.28+r*np.sin(a)];rad=L(.225,.10,t);cc=mixc((.62,.36,.78),(.40,.37,.42),p);tubo(np.r_[[(.92,.02,-.02)],H[2:]],np.r_[.18,rad[2:]],cc,'wet',seg=24)
    for i,(ax,ry) in enumerate(((.0,.0),(1.2,.4),(-.9,.5))): q=np.linspace(-.5,pi+.5,30);tubo(np.c_[1.12+.12*i+.36*np.cos(q)*math.cos(ax*.6),.12+.36*np.cos(q)*math.sin(ax*.6),.42+.42*np.sin(q)],.075,(.72,.52,.80),'wet')
    N=spl([(1.62,.1,-.15),(2.05,.12,.10),(2.7,.12,.28)],40);tubo(N,.17,mixc(O['nerve'],(.55,.50,.42),p*.8),'soft')
    for i in range(3):                              # 소리 물결이 귓구멍으로 들어가고, 신호 구슬이 신경을 지난다
        f=(u+i/3)%1;x=L(-2.95,-.15,f);rr=L(.52,.20,f);lat([(rr+.03*math.cos(e),.03*math.sin(e)) for e in np.linspace(0,2*pi,13)],(.10,.62,1.),'matte',(x,-.05,np.interp(x,ca[:,0],ca[:,2])),(0,pi/2,0),emit=1.2)
        j=int(f*39)
        if p<.85: ball(N[j]+V(0,-.17,0),.085*(1-p)+.01,(1.,.80,.15),'matte',emit=2*(1-p)+.05)
    for i in range(12): e=H[8+i*10]+V(0,-.2*(1-i/16),0);ball(e,.042,tuple(mixc((1.,.80,.15),(.22,.20,.22),p*(1.2 if i%2 else .9))),'matte',emit=float(max(0,1.4*(1-1.15*p)*(.6+.4*math.sin(2*pi*(u-i/12))))))
    return dict(w=5.9,c=(-.12,.0),az=0,el=5)
@scene
def airway(p,u):
    """누워 자는 옆얼굴 단면: 코·입 → 목구멍 → 숨길. 문제=혀뿌리와 목젖이 뒤로 처져 숨길이 좁아짐(코골이)"""
    # 세운 얼굴(왼쪽을 봄)로 만들어 마지막에 눕힌다. x 앞(-)뒤(+), z 위아래, y 두께
    snd=.035*math.sin(6*pi*u)*ss(.3,.8,p)
    pf=spl([(-1.18,1.75),(-1.30,1.2),(-1.24,.86),(-1.44,.55),(-1.72,.22),(-1.44,.06),(-1.40,-.08),(-1.52,-.26),(-1.40,-.40),(-1.48,-.56),(-1.30,-.74),(-1.36,-1.0),(-1.06,-1.22),(-.55,-1.30),(-.42,-1.75),(-.40,-2.4)],160)
    from matplotlib.path import Path
    poly=np.r_[pf,[(1.25,-2.4),(1.22,-1.5),(1.62,-.4),(1.85,.9),(1.55,2.0),(.6,2.55),(-.5,2.45)]];
    c=spl(np.r_[poly[160:],poly[:1]],80);poly=np.r_[pf,c[1:-1]];T=cKDTree(spl(np.r_[poly,poly[:1]],900))
    head=lambda P:T.query(P[:,[0,2]])[0]*np.where(Path(poly).contains_points(P[:,[0,2]]),-1,1)
    X=lambda P,q,r:tub(P*V(1,0,1),np.array([(a,0,b) for a,b in q]),r)
    nas=lambda P:X(P,spl([(-1.38,.17),(-1.0,.32),(-.3,.42),(.25,.30),(.46,-.05)],30),np.r_[.07,np.linspace(.15,.17,29)]);thr=lambda P:X(P,[(.44,.10),(.50,-.5),(.46,-1.1),(.36,-1.5),(.30,-2.6)],[.18,.24,.25,.19,.18]);mou=lambda P:X(P,spl([(-1.55,-.33),(-1.1,-.30),(-.4,-.22),(.35,-.40)],30),np.r_[np.linspace(.035,.09,29),.12]);buc=lambda P:ell(P*V(1,0,1),(-.42,0,-.52),(.80,1,.46))
    cav=lambda P:smin(smin(smin(nas(P),thr(P),.08),mou(P),.05),buc(P),.05)
    y=lambda P,a,b:np.maximum(a-P[:,1],P[:,1]-b)
    col=lambda P:np.where((P[:,1]<.03)[:,None],mixc((.96,.60,.48),(.90,.42,.35),ss(.10,.02,cav(P))),mixc((.97,.70,.54),(.72,.20,.18),ss(.12,.02,cav(P))))
    ob=[put(lambda P:smax(smax(head(P),y(P,0,1.0),.10),-np.maximum(cav(P),P[:,1]-.62),.03),(-2,-.1,-2.3),(2.1,1.15,2.8),.034,col,'soft',key='head')]
    dx=.36*p;tg=lambda P:smin(ell(P,(-.50+dx*.5,.42,-.50),(.72,.40,.33),(0,.12,0)),ell(P,(-.06+dx*1.0,.42,-.78),(.36,.40,.50)),.18)
    ob.append(put(tg,(-1.6,-.2,-1.6),(1.1,1,.1),.028,lambda P:mixc((.86,.20,.20),(.70,.10,.12),ss(0,.6,P[:,0])*p),'wet'))
    sp=spl([(-1.05,.03),(-.4,.12),(.06,.06),(.22+.13*p+snd,-.18),(.24+.22*p+snd*2,-.46-.10*p)],40);ob.append(put(lambda P:tub(P*V(1,.35,1),np.c_[sp[:,0],np.full(40,.35*.42),sp[:,1]],np.r_[np.linspace(.07,.085,28),np.linspace(.09,.125,12)]),(-1.3,-.3,-.9),(.9,1.1,.4),.026,(.92,.34,.30),'wet'))
    ob.append(put(lambda P:X(P,spl([(.02+dx*.7,-1.22),(.16+dx*.45,-1.02),(.22+dx*.45,-.88)],10),.05)+0*P[:,0] if 0 else np.maximum(X(P,spl([(.02+dx*.5,-1.25),(.15+dx*.4,-1.05),(.22+dx*.4,-.90)],10),.055),y(P,.05,.8)),(-.4,-.1,-1.6),(.9,1,-.6),.026,(.95,.70,.45),'wet'))
    br=spl([(-1.0,1.5)],1) if 0 else None;ob.append(put(lambda P:smax(smax(ell(P,(.25,.3,1.42),(1.12,.8,.80)),-P[:,1]-.05,.04)+.05*np.exp(-(np.sin(P[:,0]*7+2*np.sin(P[:,2]*6))/.35)**2)*(P[:,1]<.02),P[:,1]-.6,.1),(-1.1,-.15,.5),(1.5,.8,2.4),.032,(.95,.62,.58),'soft',key='br'))
    path=spl([(-2.05,.10),(-1.38,.17),(-1.0,.32),(-.3,.42),(.25,.30),(.50,-.10),(.56,-.55),(.54,-1.1),(.40,-1.5),(.32,-2.2)],100);n=11
    for i in range(n):
        f=(u+i/n)%1;pas=1-ss(.55,.62,f)*p*(.0 if i%3==0 else 1)
        if pas<.3: continue
        x,z=path[int(f*99)];s=.085*min(1,f*8,(1-f)*8)*(1-.35*p*ss(.45,.6,f))
        if s>.004: ob.append(ball((x+.08*p*ss(.45,.55,f)*ss(.85,.75,f),-.03,z),s,(.10,.60,1.),'matte',emit=1.0))
    if p>.4: ob.append(put(lambda P:np.abs(np.linalg.norm((P-V(.50,-.02,-.62))*V(1,1,.8),axis=1)-.50)*1.0-.030+np.maximum(0,np.abs(P[:,1]+.02)-.03),(-.4,-.2,-1.5),(1.4,.2,.3),.022,(1.,.12,.04),'matte',emit=.9*float(ss(.4,.9,p))*(.8+.2*math.cos(4*pi*u))))
    e=empty('lie');[setattr(o,'parent',e) for o in ob if o];e.rotation_euler=(0,pi/2,0);e.location=(0,0,0)      # 얼굴이 위, 정수리가 오른쪽
    tubo(spl([(2.6,.55,-2.0),(1.6,.55,-2.10),(.6,.55,-2.02)],20),[.42]*20,(.45,.62,.80),'matte')
    return dict(w=5.6,c=(.10,-.12),az=0,el=4)
@scene
def vein(p,u):
    """다리 정맥을 길게 자른 속(위가 심장 쪽). 정상=문(판막)이 닫혀 피가 위로만. 문제=문이 헐거워 피가 도로 내려와 고이고 늘어남"""
    xc=lambda z:.22*p*np.sin(z*1.9+.5);R=lambda z:.74+.36*p*(.75+.25*np.cos(z*2.6-.6));r=lambda P:np.hypot(P[:,0]-xc(P[:,2]),P[:,1])
    F=lambda P:smax(smax(smax(r(P)-R(P[:,2])-.17,-(r(P)-R(P[:,2])),.03),-(P[:,1]+.12),.05),np.abs(P[:,2])-2.55,.05)
    put(F,(-1.8,-.4,-2.7),(1.8,1.5,2.7),.032,lambda P:mixc((.62,.68,.93),(.13,.20,.58),ss(.04,.13,r(P)-R(P[:,2]))),'wet')
    op=.5-.5*math.cos(2*pi*u*2)
    for z0 in (1.15,-1.05):
        for s in (-1,1):                            # 문 두 짝: 벽에서 위 가운데로 뻗은 주머니
            R0=R(z0);tip=L(.07+.38*op,.60+.10*math.sin(2*pi*u+s),p);g=np.linspace(0,1,14);h=np.linspace(-1,1,17);v=[]
            for a in g:
                for b in h: x=L(R0*.99*math.sqrt(max(0,1-(.98*b)**2*.98)),tip*R0*(1-.0*b*b),a**.8);y=.98*b*R0*(1-.05*a);zz=z0-.42+a*L(.88,.50,p)-(1-a)*.0+ .16*math.sin(pi*a)*0-.18*(1-b*b)*(1-a);v.append((xc(zz)+s*x,y if y>-.25 else -.25,zz))
            f=[(i*17+j,i*17+j+1,(i+1)*17+j+1,(i+1)*17+j) for i in range(13) for j in range(16)];o=add_mesh('m',np.array(v),f,M('wet',(.93,.88,.98)));m=o.modifiers.new('s','SOLIDIFY');m.thickness=.06;m.offset=0
    q=np.random.default_rng(6);n=30+0
    for i in range(n):
        s=q.random();dn=(i%2==0) and p>.45;f=(s-u if dn else s+u)%1;z=L(-2.4,2.4,f);nr=min(abs(z-1.45),abs(z+.75));sq=L(.32+.45*ss(.1,.7,nr),.80,p);a=q.uniform(-1,1);x=a*sq*R(z)*.92;y=q.uniform(-.1,.45)
        k=min(1,f/.06,(1-f)/.06);cell((xc(z)+x,y,z),.17*k+.002,(1.1+q.uniform(-.5,.5),q.uniform(-.6,.6),0),(.62,.03,.06) if not dn else (.30,.02,.16))
    for s,zz in ((1,0),) : 
        up=1-ss(.45,.8,p);x0=1.72 if p<.5 else 1.85;d=1 if p<.6 else -1;c=(.10,.62,1.) if d>0 else (1.,.16,.05);y=.0;b=.18*math.sin(2*pi*u)*d
        tubo([(x0,y,-.75*d+b),(x0,y,.45*d+b)],.10,c,'matte',emit=.7);lat([(.001,.62),(.28,0),(.001,-.02)],c,'matte',(x0,y,.42*d+b),(0 if d>0 else pi,0,0),emit=.7)
    return dict(w=5.4,c=(.25,0),az=6,el=6)
@scene
def leg(p,u):
    """종아리(뒤에서 본 모습). 문제=피부 밑 정맥이 굵고 꼬불꼬불 튀어나옴"""
    def F(P): d=smin(tub(P,[(0,0,3),(0,0,1.9),(0,.05,.0),(0,.12,-1.45),(0,.14,-1.9)],[.92,.80,.62,.36,.36]),ell(P,(-.26,-.28,.75),(.56,.52,1.10)),.3);d=smin(d,ell(P,(.28,-.28,.82),(.56,.52,1.05)),.25);d=smin(d,ell(P,(0,-.12,-2.12),(.36,.44,.34)),.2);return smin(d,ell(P,(0,.75,-2.32),(.42,1.1,.22)),.2)
    sk=(.93,.62,.45);A=spl([(.30,2.2),(.10,1.5),(-.12,.8),(.06,.1),(-.02,-.6),(.16,-1.3),(.22,-1.7)],140);t=np.linspace(0,1,140);w=p*.17*np.sin(t*42)*np.exp(-((t-.45)/.30)**2);A=A+np.c_[w,np.zeros(140)]
    B=spl([(-.12,.8),(-.42,.45),(-.36,-.1),(-.22,-.55)],70);tb=np.linspace(0,1,70);B=B+np.c_[p*.10*np.sin(tb*26)*np.sin(pi*tb),0*tb];D=spl([(.06,.1),(.42,.35),(.55,.9)],50)
    qa,qb,qd=(front(F,x[:,0],x[:,1]) for x in (A,B,D));near=lambda P:np.exp(-(np.minimum.reduce([tub(P,q,0) for q in (qa,qb,qd)])/.13)**2)
    put(F,(-1.1,-1.1,-2.7),(1.1,2,2.5),.032,lambda P:mixc(sk,(.80,.36,.36),near(P)*.55*p),'soft')
    c=mixc((.42,.45,.62),(.12,.13,.52),p)
    for q,r,s in ((qa,.115,t),(qb,.085,tb),(qd,.05,np.linspace(0,1,50))): tubo(q+V(0,.03-.05*p,0),(.028+r*p*(.75+.35*np.sin(s*36+1)))*(1-.25*s),c,'wet')
    return dict(w=5.2,c=(0,-.05),az=16,el=5)
@scene
def pancreas(p,u):
    """췌장(머리는 화면 왼쪽 샘창자 품에, 꼬리는 오른쪽 지라 쪽). 노란 알=혈당을 낮추는 인슐린. 문제=알이 줄고 칙칙해짐"""
    C_=spl([(-1.42,0,-.55),(-1.12,0,-.18),(-.45,-.05,.08),(.45,0,.12),(1.25,.08,.42),(1.72,.12,.62)],60);R=np.interp(np.linspace(0,1,60),[0,.15,.35,.7,1],[.55,.62,.38,.32,.18])*(1-.07*p)
    r=np.random.default_rng(3);H=np.c_[r.uniform(-2.2,2,900),r.uniform(-.8,.8,900),r.uniform(-1.3,1.1,900)];T=cKDTree(H)
    def F(P): a=T.query(P,2)[0];return tub(P,C_,R)-.085*np.sqrt(np.clip((a[:,1]-a[:,0])/.16,0,1))+.04
    put(F,(-2.3,-.9,-1.4),(2.1,.9,1.1),.028,lambda P:mixc(mixc((.95,.58,.22),(.75,.32,.12),1-np.clip(np.diff(T.query(P,2)[0],axis=1)[:,0]/.10,0,1)),(.50,.38,.30),p*.75),'wet')
    D=spl([(-1.05,.05,1.00),(-1.75,.02,.95),(-2.18,0,.35),(-2.20,0,-.65),(-1.80,0,-1.32),(-.95,.05,-1.42)],60);tubo(D,.26*(1+.05*np.sin(np.linspace(0,60,60))),(.90,.42,.36),'wet');ball((2.05,.25,.92),(.42,.40,.66),(.42,.08,.20),'wet',rot=(0,.4,0))
    q=np.random.default_rng(9);X=np.linspace(4,56,13).astype(int);n=len(X)
    for i,j in enumerate(X):
        on=float(np.clip(1.6-p*1.55-(i*5%n)/n*.6*p*1.6,0,1));b=C_[j]+V(q.uniform(-.1,.1),0,q.uniform(-.12,.12));y=front(F,b[0],b[2],-2,1)[0];ball(y,.095,tuple(mixc((.38,.30,.27),(1.,.78,.10),on)),'wet',emit=.9*on)
        for m in range(2):
            f=(u+q.random()+m/2)%1
            if on>.25: ball(y+V(q.uniform(-.1,.1),-.15,1.15*f*(.8+.3*math.sin(i))+.05),.062*on*min(1,f*6,(1-f)*4)+.001,(1.,.82,.18),'matte',emit=1.4)
    return dict(w=5.4,c=(-.05,.0),az=0,el=6)
@scene
def tooth(p,u):
    """아랫니 셋과 잇몸·턱뼈를 앞에서 자른 모습. 문제=치석이 끼고 잇몸이 붓고 내려앉아 뿌리가 드러나고 흔들림"""
    g=lambda x:.10-.62*p*(.75+.25*np.cos(x*3.4))+.13*np.cos(x*2*pi/1.42+pi)*(1-.4*p);bn=lambda x:-.32-.95*p+.10*np.cos(x*2*pi/1.42+pi);cut=lambda P,d,y=0:smax(d,y-P[:,1],.03)
    def th(P,x,a): c,s=math.cos(a),math.sin(a);q=P-V(x,0,-1.1);q=np.c_[q[:,0]*c-q[:,2]*s,q[:,1],q[:,0]*s+q[:,2]*c]+V(0,0,-1.1);cr=smin(rbox(q,(0,0,.72),(.58,.52,.50),.30),tub(q,[(0,0,.2),(0,0,0)],.46),.2);cr=smax(cr,-ell(q,(0,-.1,1.32),(.22,.4,.18)),.14);rt=np.minimum(*[tub(q,spl([(k*.18,0,.05),(k*.27,0,-.8),(k*.20,0,-1.65)],16),np.linspace(.33,.13,16)) for k in (-1,1)]);return smin(cr,rt,.16)
    wob=.05*math.sin(4*pi*u)*ss(.5,1,p);TH=[(-1.42,0.),(0,.09*p+wob),(1.42,-.03*p)]
    for x,a in TH: put(lambda P:th(P,x,a),(x-1,-.8,-2.95),(x+1,.8,1.5),.028,lambda P:mixc((.93,.90,.82),(.90,.72,.42),ss(.12,-.10,P[:,2])),'wet',key=None if x==0 else f't{x}{a:.2f}')
    allt=lambda P:np.minimum.reduce([th(P,x,a) for x,a in TH])
    box=lambda P,z:np.maximum(np.maximum(np.abs(P[:,0])-2.25,P[:,1]-.95),z)
    put(lambda P:cut(P,smax(smax(box(P,-2.5-P[:,2]),P[:,2]-bn(P[:,0]),.12),-allt(P)+.07,.03)+.03*noise(P,7,2)*(P[:,1]<.03)),(-2.5,-.1,-2.7),(2.5,1.1,.1),.030,lambda P:mixc(O['bone'],(.80,.55,.36),.5+.5*noise(P,8,5)),'matte')
    sw=1+.6*p;put(lambda P:smax(smax(smax(rbox(P,(0,.35,-1.2),(2.28,.95,1.75),.2),P[:,2]-g(P[:,0]),.18*sw),-(P[:,1]-.62)-0*P[:,0],.05),-allt(P)+.02,.05),(-2.5,-.7,-3),(2.5,1.4,.6),.034,mixc((.94,.40,.38),(.82,.08,.08),p),'wet')
    F2=lambda P:cut(P,smax(smax(np.abs(P[:,0])-2.25,P[:,2]-g(P[:,0]),.14*sw),bn(P[:,0])+.01-P[:,2],.05),0);put(lambda P:smax(smax(F2(P),P[:,1]-.62,.03),-allt(P)+.015,.03),(-2.5,-.1,-1.9),(2.5,.8,.6),.028,mixc((.94,.40,.38),(.82,.08,.08),p),'wet')
    if p>.05:
        r=np.random.default_rng(1)
        for i in range(34): x,a=TH[i%3];s=(-1)**i;xx=x+r.uniform(-.55,.55);zz=g(xx)+.10+r.uniform(0,.26);y=front(allt,xx,zz,-1.5,.8)[0];(ball(y,(.13*p,.07*p,.10*p),(.78,.56,.16),'matte') if y[1]<.6 else None)
    return dict(w=4.9,c=(0,-.72),az=5,el=8)
