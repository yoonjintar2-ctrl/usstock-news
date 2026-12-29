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
KIND=dict(soft=dict(rough=.45,coat=.22,sss=.10),wet=dict(rough=.26,coat=.6,sss=.12),matte=dict(rough=.75),fog=dict(rough=1),clay=dict(rough=.62,sss=.10,sheen=.15),metal=dict(rough=.28,metal=1),paper=dict(rough=.8))
def M(kind='soft',color=None,alpha=1,emit=0):
    k=(kind,color,alpha,emit)
    if k in _M: return _M[k]
    m=mat('ex',color or (.8,.8,.8),attr=None if color else 'Col',emit=emit,**KIND[kind]);n=m.node_tree;I=n.nodes['Principled BSDF'].inputs
    if not color: a=n.nodes.new('ShaderNodeAttribute');a.attribute_name='Glow';n.links.new(a.outputs['Color'],I['Emission Color']);I['Emission Strength'].default_value=1
    I['Alpha'].default_value=alpha
    if kind=='fog': N_=n.nodes.new;w=N_('ShaderNodeLayerWeight');w.inputs['Blend'].default_value=.5;v=N_('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;q=N_('ShaderNodeMath');q.operation='POWER';q.inputs[1].default_value=2.2;r=N_('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=alpha;n.links.new(w.outputs['Facing'],v.inputs[1]);n.links.new(v.outputs[0],q.inputs[0]);n.links.new(q.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],I['Alpha'])
    _M[k]=m;return m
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
    for e in (0,-1):
        if alpha==1: ball(pts[e],r[e]*.97,color,kind,alpha,emit).parent=o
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
def vessel(p,u,clot=1,tia=0):
    """혈관을 가로로 자른 단면: 깨끗함 → 벽 안쪽에 기름때(죽상반) → 거의 막힘. p>.7 이면 피떡까지. tia=1 이면 기름때는 그대로 있고 피떡만 생겼다 풀림(잠깐 막힘)"""
    K=float(ss(.05,.40,p)*ss(.92,.62,p)) if tia else float(ss(.7,1,p)) if clot else 0;p=.70 if tia else p;stop=K>.35 if tia else p>=.8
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
        f=(u*(1-.0)+r.random())%1;y=L(3.6,.35 if stop else -1.5,f);t=r.uniform(0,6.28);m=math.sqrt(r.random())*.82*np.interp(t%(2*pi),a,ri)*(.80 if p>.5 else 1);q=r.uniform(-1,1,3)
        if r.random()<.55*p: continue
        s=min(1,f/.08,(1-f)/.12)*(.23-.05*p);cell((m*math.cos(t),y,m*math.sin(t)),s,(1.2+q[0]*.6+u*2*pi*round(q[1]),q[1],q[2]*2))
    if K>.03:
        k=K*(1.22 if tia else 1);r=np.random.default_rng(8);X=ri*lx;Z=ri*lz;cx,cz=X.mean(),Z.mean()
        F=lambda P:smin(ell(P,(cx,.35,cz+.05),(.80*k,.40,.60*k)),noise(P,5,4)*.10+ell(P,(cx,.32,cz),(.86*k,.36,.52*k)),.1)+.03*noise(P,9,2);put(F,(-1.4,-.4,-1),(1.4,1.1,1.6),.03,(.30,.012,.02),'wet')
    return dict(w=4.9,c=(.22,.10),az=16,el=12)
LOBE=dict(front=(-1.15,.55),top=(.25,1.10),back=(1.45,.10),side=(-.25,-.45),small=(1.15,-1.0),memory=(-.05,-.40))
@scene
def brain(p,u,glow=''):
    """뇌 옆모습(얼굴이 왼쪽). 문제=쪼그라들고 주름 고랑이 넓어짐. glow=front(이마엽) top back side small(소뇌) memory(기억 자리) 중 하나를 밝힘"""
    k=1-.085*p;W=.085+.085*p;dp=.10+.07*p
    def fold(P):
        Q=P*V(1,1,1)+np.stack([noise(P,1.3,31+i,2) for i in range(3)],1)*.55;n=np.sin(Q[:,0]*6.2+1.9*np.sin(Q[:,2]*4.1+Q[:,1]*2))+np.sin(Q[:,2]*7.0+1.9*np.sin(Q[:,0]*3.6+1)+Q[:,1]*3.6);return np.exp(-(n/(W*8))**2)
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
    tubo([(.18,.25,2.0),(.18,.25,-1.9)],.17,(.80,.10,.08),'wet');tubo([(-.18,.28,2.0),(-.18,.28,-1.9)],.19,O['blue'],'wet')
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
        if p>.02: g=gs(P,ul,(.30*p**.5,.6,.24*p**.5));d=d-.10*p*np.exp(-((np.sqrt(((P[:,0]-ul[0])/.33)**2+((P[:,2]-ul[2])/.26)**2)/p**.5-1)/.28)**2)*(i<.05)*(P[:,1]>0)+.045*p*g*(P[:,1]>0)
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
    put(lambda P:cut(P,smax(np.maximum(smax(bo(P),-bi(P),.03),-lum(P)-(P[:,2]>.6)*9),-pr(P)-.01,.02)),(-1.8,-.1,-.8),(1.8,1.2,2.3),.028,lambda P:mixc((.90,.42,.34),(.98,.70,.58),ss(.0,.1,P[:,1]<.02)),'wet')
    put(lambda P:cut(P,smax(pr(P),-lum(P),.03)),(-1.9,-.1,-2.2),(1.9,1.1,.3),.028,lambda P:mixc(mixc((.72,.36,.22),(.80,.12,.08),p*.8),(.95,.62,.40),.55*ss(.45*k,.75*k,np.abs(P[:,0]))),'wet')
    put(lambda P:cut(P,np.maximum(np.maximum(smax(np.hypot(P[:,0],P[:,1])-.34,-lum(P),.03),-pr(P)),np.maximum(P[:,2]-pz,-2.35-P[:,2]))),(-.6,-.1,-2.6),(.6,.6,-1.0),.026,(.93,.52,.42),'wet')
    lv=L(1.05,1.62,p)-.05*math.sin(2*pi*u)*(1-p);put(lambda P:smax(smax(np.minimum(bi(P)+.02,lum(P)+.03+(P[:,2]>.4)*9),P[:,2]-lv,.03),.06-P[:,1],.02),(-1.5,0,-2.5),(1.5,1.1,2.2),.028,(.98,.70,.07),'wet',emit=.12)
    n=6
    for i in range(n):
        f=(u+i/n)%1
        if p>.6 and i%3: continue
        ball((0,.02,-2.35-.55*f),(.085*(1-.45*p),.085*(1-.45*p),.12*(1-.4*p)*min(1,(1-f)*5)),(.98,.72,.08),'wet',emit=.2)
    return dict(w=5.8,c=(0,-.48),az=0,el=4)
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
    if p>.1:                                       # 흩어진 빛은 뿌연 안개로(부챗살 줄무늬 금지)
        for x,rr,al in ((.02,.34,.30),(.26,.56,.20),(.52,.76,.12)): ball((x,.0,0),(rr*.9,rr*.9,rr*(.6+.4*p)),(1.,.88,.62),'fog',alpha=float(np.round(al*p*2.2,3)),emit=.35)
    ball(tgt,.15*(1-p)+.001,(1.,.80,.30),'matte',emit=3*fl)
    return dict(w=5.6,c=(-.25,0),az=-3,el=4)
@scene
def ear(p,u):
    """귀 속: 귓바퀴 → 귓구멍 → 고막 → 작은 뼈 셋 → 달팽이관 → 신경. 문제=달팽이관이 지쳐 소리 신호가 신경까지 못 감"""
    cut=lambda P,d:smax(d,-(P[:,1]+.0),.03);ca=spl([(-1.75,0,.02),(-1.1,0,.10),(-.5,0,.0),(.02,0,-.06)],40)
    tis=lambda P:smax(smax(rbox(P,(-.42,.5,-.05),(1.12,.5,1.18),.49),-tub(P,ca,np.linspace(.34,.25,40)),.06),-ell(P,(.42,0,.12),(.44,.42,.56)),.05)
    put(lambda P:cut(P,tis(P)),(-1.7,-.1,-1.7),(1.1,1.2,1.6),.030,lambda P:mixc(mixc((.95,.66,.50),(.92,.50,.38),ss(.0,.16,-tis(P))*(P[:,1]<.03)*.8),(.62,.14,.11),ss(.02,.12,P[:,1])*(np.minimum(tub(P,ca,np.linspace(.34,.25,40)),ell(P,(.42,0,.12),(.44,.42,.56)))<.06)),'soft',key='tis')
    rim=spl([(-1.62,-.20,.42),(-1.66,-.26,.98),(-2.10,-.30,1.24),(-2.56,-.26,.88),(-2.62,-.22,.20),(-2.40,-.20,-.42),(-2.12,-.20,-.80)],50)
    def pin(P): d=smin(ell(P,(-2.10,.02,.28),(.52,.17,.94),(0,-.10,0)),ell(P,(-1.98,.0,-.80),(.31,.17,.34)),.18);d=smin(d,tub(P,rim,np.linspace(.13,.10,50)),.05);d=smin(d,tub(P,spl([(-1.90,-.20,.78),(-2.24,-.22,.55),(-2.28,-.22,.05),(-1.98,-.20,-.38)],30),.10),.07);d=smax(d,-ell(P,(-1.86,-.24,.06),(.30,.22,.34)),.08);return smin(d,ell(P,(-1.56,-.12,.0),(.13,.14,.20)),.06)
    put(pin,(-2.9,-.8,-1.4),(-1.2,.5,1.6),.026,lambda P:mixc((.95,.66,.50),(.70,.30,.22),ss(.24,.05,np.linalg.norm((P-V(-1.80,-.05,.04))/V(1.5,1.,1.8),axis=1))),'soft',key='pin')
    vb=.03*math.sin(6*pi*u);ball((.06+vb,.02,-.06),(.045,.32,.34),(.97,.82,.66),'wet',rot=(0,.28,0))
    b=(.93,.86,.70);tubo([(.12+vb,-.05,-.18),(.18+vb,-.05,.10),(.24+vb,-.05,.34)],[.05,.06,.12],b);tubo([(.34+vb,-.05,.36),(.50+vb,-.05,.30),(.54+vb,-.05,.02)],[.13,.09,.05],b);tubo([(.58+vb,-.05,.0),(.80+vb,-.05,.08)],.035,b);tubo([(.58+vb,-.05,.0),(.80+vb,-.05,-.10)],.035,b);ball((.84+vb,-.05,-.01),(.04,.10,.15),b)
    t=np.linspace(0,1,150);a=t*2.6*2*pi;r=L(.60,.05,t**.85);H=np.c_[1.52-r*np.cos(a),-.02-.42*t,-.28+r*np.sin(a)];rad=L(.225,.10,t);cc=mixc((.62,.36,.78),(.40,.37,.42),p);tubo(np.r_[[(.92,.02,-.02)],H[2:]],np.r_[.18,rad[2:]],cc,'wet',seg=24)
    for i,(ax,ry) in enumerate(((.0,.0),(1.2,.4),(-.9,.5))): q=np.linspace(-.5,pi+.5,30);tubo(np.c_[1.12+.12*i+.36*np.cos(q)*math.cos(ax*.6),.12+.36*np.cos(q)*math.sin(ax*.6),.42+.42*np.sin(q)],.075,(.72,.52,.80),'wet')
    N=spl([(1.62,.1,-.15),(2.05,.12,.10),(2.7,.12,.28)],40);tubo(N,.17,mixc(O['nerve'],(.55,.50,.42),p*.8),'soft')
    for i in range(3):                              # 소리 물결이 귓구멍으로 들어가고, 신호 구슬이 신경을 지난다
        f=(u+i/3)%1;x=L(-3.05,-.15,f);rr=L(.46,.18,f);lat([(rr+.03*math.cos(e),.03*math.sin(e)) for e in np.linspace(0,2*pi,13)],(.10,.62,1.),'matte',(x,L(-.42,-.05,float(ss(-1.9,-1.2,x))),np.interp(x,ca[:,0],ca[:,2])),(0,pi/2,0),emit=1.2)
        j=int(f*39)
        if p<.85: ball(N[j]+V(0,-.17,0),.085*(1-p)+.01,(1.,.80,.15),'matte',emit=2*(1-p)+.05)
    for i in range(12): e=H[8+i*10]+V(0,-.2*(1-i/16),0);ball(e,.042,tuple(mixc((1.,.80,.15),(.22,.20,.22),p*(1.2 if i%2 else .9))),'matte',emit=float(max(0,1.4*(1-1.15*p)*(.6+.4*math.sin(2*pi*(u-i/12))))))
    return dict(w=6.4,c=(-.15,.05),az=0,el=5)
@scene
def airway(p,u):
    """누워 자는 옆얼굴 단면: 코·입 → 목구멍 → 숨길. 문제=혀뿌리와 목젖이 뒤로 처져 숨길이 좁아짐(코골이)"""
    # 세운 얼굴(왼쪽을 봄)로 만들어 마지막에 눕힌다. x 앞(-)뒤(+), z 위아래, y 두께
    snd=.035*math.sin(6*pi*u)*ss(.3,.8,p)
    pf=spl([(-1.18,1.75),(-1.30,1.2),(-1.22,.90),(-1.50,.56),(-1.86,.20),(-1.44,.06),(-1.40,-.08),(-1.52,-.26),(-1.40,-.40),(-1.48,-.56),(-1.30,-.74),(-1.36,-1.0),(-1.06,-1.22),(-.55,-1.30),(-.42,-1.75),(-.40,-2.4)],160)
    from skimage.measure import points_in_poly
    poly=np.r_[pf,[(1.25,-2.4),(1.22,-1.5),(1.62,-.4),(1.85,.9),(1.55,2.0),(.6,2.55),(-.5,2.45)]];
    c=spl(np.r_[poly[160:],poly[:1]],80);poly=np.r_[pf,c[1:-1]];T=cKDTree(spl(np.r_[poly,poly[:1]],900))
    head=lambda P:T.query(P[:,[0,2]])[0]*np.where(points_in_poly(P[:,[0,2]],poly),-1,1)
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
    ob.append(put(lambda P:smax(smax(head(P)-.05,y(P,-.06,1.04),.10),1.42-P[:,2]-.55*P[:,0]+.05*np.sin(P[:,0]*9),.06),(-1.6,-.2,.2),(2.2,1.2,2.8),.034,(.30,.29,.29),'clay',key='hair'))
    bk=(.10,.05,.04);ob.append(tubo(spl([(-1.13,-.03,.86),(-.96,-.05,.74),(-.74,-.03,.84)],16),.035,bk,'matte'));ob.append(tubo(spl([(-1.10,-.02,1.16),(-.92,-.03,1.27),(-.66,-.02,1.16)],16),np.r_[.03,np.full(14,.055),.03],(.30,.29,.29),'matte'))
    ob.append(put(lambda P:smin(smax(ell(P,(.98,.0,.52),(.27,.10,.40),(0,.2,0)),-ell(P,(.94,-.12,.54),(.15,.09,.25)),.05),ell(P,(.90,0,.16),(.14,.09,.14)),.06),(.5,-.3,-.2),(1.5,.3,1.1),.024,(.95,.62,.48),'soft',key='er2'))
    path=spl([(-2.05,.10),(-1.38,.17),(-1.0,.32),(-.3,.42),(.25,.30),(.50,-.10),(.56,-.55),(.54,-1.1),(.40,-1.5),(.32,-2.2)],100);n=11
    for i in range(n):
        f=(u+i/n)%1;pas=1-ss(.55,.62,f)*p*(.0 if i%3==0 else 1)
        if pas<.3: continue
        x,z=path[int(f*99)];s=.085*min(1,f*8,(1-f)*8)*(1-.35*p*ss(.45,.6,f))
        if s>.004: ob.append(ball((x+.08*p*ss(.45,.55,f)*ss(.85,.75,f),-.03,z),s,(.10,.60,1.),'matte',emit=1.0))
    if p>.4: ob.append(put(lambda P:np.abs(np.linalg.norm((P-V(.50,-.02,-.62))*V(1,1,.8),axis=1)-.50)*1.0-.030+np.maximum(0,np.abs(P[:,1]+.02)-.03),(-.4,-.2,-1.5),(1.4,.2,.3),.022,(1.,.12,.04),'matte',emit=.9*float(ss(.4,.9,p))*(.8+.2*math.cos(4*pi*u))))
    e=empty('lie');[setattr(o,'parent',e) for o in ob if o];e.rotation_euler=(0,pi/2,0);e.location=(0,0,0)      # 얼굴이 위, 정수리가 오른쪽
    tubo(spl([(2.7,.45,-2.02),(1.4,.45,-2.16),(.2,.45,-2.02)],20),[.44]*20,(.45,.62,.80),'matte')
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
    for q,r,s in () if p<.03 else ((qa,.115,t),(qb,.085,tb),(qd,.05,np.linspace(0,1,50))): tubo(q+V(0,.03-.05*p,0),(.028+r*p*(.75+.35*np.sin(s*36+1)))*(1-.25*s),c,'wet')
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
    sw=1+.6*p;put(lambda P:smax(smax(smax(rbox(P,(0,.35,-1.2),(2.28,.95,1.75),.2),np.maximum(P[:,2]-g(P[:,0]),-2.40-P[:,2]),.18*sw),-(P[:,1]-.62),.05),-allt(P)+.02,.05),(-2.5,-.7,-3),(2.5,1.4,.6),.034,mixc((.94,.40,.38),(.82,.08,.08),p),'wet')
    F2=lambda P:cut(P,smax(smax(np.abs(P[:,0])-2.25,P[:,2]-g(P[:,0]),.14*sw),bn(P[:,0])+.01-P[:,2],.05),0);put(lambda P:smax(smax(F2(P),P[:,1]-.62,.03),-allt(P)+.015,.03),(-2.5,-.1,-1.9),(2.5,.8,.6),.028,mixc((.94,.40,.38),(.82,.08,.08),p),'wet')
    if p>.05:
        r=np.random.default_rng(1)
        for i in range(34): x,a=TH[i%3];s=(-1)**i;xx=x+r.uniform(-.55,.55);zz=g(xx)+.10+r.uniform(0,.26);y=front(allt,xx,zz,-1.5,.8)[0];(ball(y,(.13*p,.07*p,.10*p),(.78,.56,.16),'matte') if y[1]<.6 else None)
    return dict(w=4.9,c=(0,-.72),az=5,el=8)
# ---------- ② 관상: 특정인이 아닌 점토 흉상
PARTS=dict(forehead=[(0,.92,.72,.36)],brow=[(.44,.50,.36,.13)],eye=[(.43,.13,.30,.17)],eyetail=[(.74,.12,.17,.17)],nose=[(0,-.12,.20,.40),(0,-.33,.34,.17)],nostril=[(.17,-.35,.17,.15)],philtrum=[(0,-.545,.13,.12)],lips=[(0,-.76,.38,.15)],jaw=[(.70,-.86,.30,.34)],chin=[(0,-1.16,.36,.20)],cheek=[(.66,-.28,.26,.24)],ear=[(1.17,.0,.30,.46)],earlobe=[(1.12,-.33,.22,.18)],between=[(0,.42,.16,.20)],undereye=[(.44,-.10,.28,.10)])
KO=dict(이마='forehead',눈썹='brow',눈='eye',눈꼬리='eyetail',코='nose',콧방울='nostril',인중='philtrum',입술='lips',턱='chin',턱선='jaw',볼='cheek',귀='ear',귓불='earlobe',미간='between',눈밑='undereye')
TOUR=['forehead','brow','eyetail','nose','philtrum','lips','chin','ear']
MOLE=dict(forehead=(.30,.95),between=(.0,.44),eyetail=(.80,.02),undereye=(.42,-.13),nose=(.05,-.24),cheek=(.62,-.36),philtrum=(.17,-.56),lips=(.34,-.90),chin=(.18,-1.16))
@scene
def face(p,u,sex='m',on='',mole='',tour=0,chg='',a=-1.,b=1.,**kw):
    """점토 흉상. on=빛낼 곳(여럿은 -), mole=점 자리, tour=1 이면 p 0→1 동안 여덟 곳을 차례로, chg=바꿀 생김새를 p 0→1 에 a→b
    생김새(모두 -1~1, 0 보통): eyetail 눈꼬리 올라감 · eyesize · nose 콧방울 넓이 · nosebridge 콧대 높이 · lips 두께 · mouth 입꼬리 · jaw 네모남 · chin 길이 · forehead 넓이 · browtilt · browthick · philtrum 길이 · ear 크기 · lobe 귓불"""
    q=dict(eyetail=0,eyesize=0,nose=0,nosebridge=0,lips=0,mouth=.55,jaw=.15 if sex=='m' else -.35,chin=0,forehead=0,browtilt=0,browthick=.2 if sex=='m' else -.35,philtrum=0,ear=0,lobe=0);q.update({k:float(v) for k,v in kw.items()})
    if chg: q[chg]=L(float(a),float(b),p)
    q=type('Q',(),q);f=sex=='f';X=lambda P:np.c_[np.abs(P[:,0]),P[:,1:]]
    zf=.05*q.forehead;jw=.60+.13*q.jaw;cz=-1.18-.11*q.chin;lz=-.745-.045*q.philtrum;ex,ez=.435,.13;tl=.36*q.eyetail
    def skull(P):
        A=X(P);d=smin(ell(P,(0,.18,.48+zf),(1.10,1.22,1.12+.06*q.forehead)),ell(P,(0,-.05,-.25),(1.0,.98,1.05)),.3);d=smin(d,ell(P,(0,-.12,-.80),(jw+.12,.80,.56)),.28);d=smin(d,ell(A,(.40+.16*q.jaw,.02,-.88),(.36+.05*q.jaw,.52,.30+.04*q.jaw)),.22)
        d=smin(d,ell(P,(0,-.76,cz),(.30+.05*q.jaw,.24,.21)),.24);d=smin(d,ell(A,(.55,-.66,-.27),(.33,.30,.30)),.22);d=smin(d,ell(A,(.42,-.90,.40),(.38,.13,.13)),.18);return smax(d,-ell(A,(ex,-1.16,ez),(.30,.26,.19)),.16)
    nw=.170+(.105 if q.nose>0 else .055)*q.nose
    def nose(P):
        A=X(P);b=.05*q.nosebridge;d=tub(P,[(0,-.93-b*.6,.36),(0,-1.05-b,.10),(0,-1.20-b,-.16),(0,-1.27-b*.6,-.31)],[.085,.095,.115+.012*q.nose,(.155+.035*q.nose)]);d=smin(d,ell(A,(nw,-1.08,-.355),(.105+.045*q.nose,.17,.10+.028*q.nose)),.075);return smax(d,-ell(A,(.085+.35*(nw-.165),-1.17,-.475),(.055,.085,.05)),.035)
    th=1+.42*q.lips;mw=.36;mc=lambda x:lz+.10*q.mouth*(x/mw)**2-.012*np.cos(np.clip(x/.12,-pi,pi))
    def lips(P):
        A=X(P);x=np.clip(A[:,0],0,mw);t=np.sqrt(np.clip(1-(x/mw)**1.7,0,1));y0=-.995+.42*x*x;zc=mc(x);w=np.maximum(0,A[:,0]-mw)
        up=np.sqrt((P[:,2]-zc-.045*th)**2+(P[:,1]-y0)**2+w*w)-(.010+.052*th*t*(1-.14*np.exp(-(x/.05)**2)));lo=np.sqrt((P[:,2]-zc+.055*th)**2+(P[:,1]-y0-.012)**2+w*w)-(.010+.066*th*t);return up,lo
    def ear(P):
        A=X(P);s=1+.16*q.ear;c=V(1.10,.12,-.02);d=ell(A,c+V(.02,0,.06),(.15,.30*s,.40*s),(0,.22,.35));d=smin(d,ell(A,c+V(-.03,-.05,-.34*s-.05*q.lobe),(.10+.02*q.lobe,.15+.04*q.lobe,.13+.06*q.lobe)),.12);d=smax(d,-ell(A,c+V(.13,-.16,.08),(.10,.17*s,.25*s),(0,.2,.35)),.06);return smin(d,ell(A,c+V(.02,-.20,-.02),(.05,.07,.09)),.06)
    def neck(P): d=smin(tub(P,[(0,.22,-.7),(0,.24,-1.7)],[.54,.60] if not f else [.46,.48]),smin(ell(P,(0,.30,-2.55),(1.62 if not f else 1.40,.72,.68)),ell(P,(0,.10,-2.6),(1.05,.72,.62)),.3),.32);return smax(d,-2.62-P[:,2],.06)
    # 눈: 눈알 + 눈꺼풀(아몬드 모양으로 연 껍질)
    E=V(ex,-.80,ez);h=.092*(1+.32*q.eyesize);h*=1-.94*math.exp(-((u-.5)/.055)**2)
    def op(P): A=X(P);x=(A[:,0]-ex)/.235;c=ez-.005+tl*np.where(x>0,x,.2*x)*.5;return np.maximum(P[:,2]-(c+h*(1-np.abs(x)**2.2)),(c-.72*h*(1-np.abs(x)**2.4))-P[:,2])
    lid=lambda P:smax(np.linalg.norm(X(P)-E,axis=1)-.262,-np.maximum(op(P),P[:,1]+.80),.018)
    gro=lambda P:.020*np.exp(-(tub(X(P)*V(1,0,1),spl([(.27,0,-.38),(.42,0,-.58),(.47,0,-.80)],12),0)/.045)**2)*(P[:,1]<-.4)      # 팔자 주름(옅게)
    sk=lambda P:smin(smin(smin(skull(P),nose(P),.10),lid(P),.05),np.minimum(ear(P),neck(P)),.09)+gro(P)+.022*np.exp(-(P[:,0]/.05)**2-((P[:,2]-(lz+.20))/.10)**2)*(P[:,1]<-.7)
    al=lambda P:np.minimum(*lips(P));F=lambda P:smin(sk(P),al(P),.045)
    skin=V(.80,.47,.31) if not f else V(.86,.54,.39);lipc=V(.66,.21,.16) if not f else V(.74,.17,.16);reg={}
    for n_ in [KO.get(x,x) for x in on.split('-') if x]: reg[n_]=.75+.25*math.cos(2*pi*u)
    if tour:
        g=p*8*.9999
        for i,n_ in enumerate(TOUR):
            w=float(ss(i-.02,i+.22,g)*(1-ss(i+.86,i+1.06,g) if i<7 else 1))
            if w>.01: reg[n_]=w
    dy=dict(philtrum=(lz+.745)*.5,lips=lz+.745,chin=cz+1.18)
    def G_(P):
        o=np.zeros(len(P));A=X(P)
        for n_,w in reg.items():
            for x,z,rx,rz in PARTS[n_]: m=np.exp(-(((A[:,0]-x)/rx)**2+((A[:,2]-z-dy.get(n_,0))/rz)**2)**1.6)*(P[:,1]<(.55 if 'ear' in n_ else -.15));o=np.maximum(o,m*w)
        return o
    def C(P):
        A=X(P);c=mixc(np.broadcast_to(skin,P.shape),skin*V(1.02,.72,.66),.55*np.exp(-((A[:,0]-.62)/.26)**2-((P[:,2]+.30)/.22)**2)*(P[:,1]<0)+.35*np.exp(-(A[:,0]/.2)**2-((P[:,2]+.32)/.14)**2)*(P[:,1]<-1.1));c=mixc(c,lipc,ss(.016,-.004,al(P))*(P[:,1]<-.7));c=mixc(c,lipc*.35,np.exp(-((P[:,2]-mc(np.clip(A[:,0],0,mw)))/.012)**2)*(A[:,0]<mw)*(P[:,1]<-.8)*.8)
        cl=V(.13,.22,.34) if not f else V(.46,.13,.20);c=mixc(c,cl,ss(-1.98,-2.02,P[:,2]+.42*np.exp(-(A[:,0]/.36)**2)*(P[:,1]<.2)));return mixc(c,(1.,.60,.10),G_(P)*.75)
    put(F,(-1.8,-1.6,-2.75),(1.8,1.6,1.9),.026,C,'clay',lambda P:G_(P)[:,None]*V(1,.34,.01)*.60)
    for s in (-1,1):
        c=E*V(s,1,1);ball(c,.238,(.90,.86,.80),'wet');d=V(-.17-s*.02,-1,.03);d/=np.linalg.norm(d);rr=Vector(d).to_track_quat('Z','Y').to_euler();ball(c+d*.150,(.118,.118,.094),(.045,.018,.008),'wet',rot=rr);ball(c+d*.240+V(-.035,0,.040),.016,(1,1,1),'matte',emit=2)
        if h<.05: x=np.linspace(-.92,.92,22);zc=ez-.005+tl*np.where(x>0,x,.2*x)*.5-.045*(1-x*x);tubo(front(lid,s*(ex+.235*x),zc,-1.4,-.5)+V(0,.004,0),.013*np.interp(np.abs(x),[0,.7,.92],[1,1,.4]),(.20,.09,.06),'clay')
    hc=(.16,.15,.145) if not f else (.060,.040,.032);gb=reg.get('brow',0)
    for s in (-1,1):                               # 눈썹
        n=26;x=np.linspace(.17,.72,n);z=.445+.085*np.sin(np.linspace(.15,2.6,n))+.16*q.browtilt*(x-.44)-.02;Q=front(F,s*x,z);w=(.040+.018*q.browthick)*np.interp(np.linspace(0,1,n),[0,.12,.5,1],[.55,1,1,.25]);tubo(Q+V(0,.012,0),w,mixc(hc,(1.,.55,.08),gb*.8),'clay',emit=.6*gb)
    hz=1.02+.13*q.forehead                          # 머리카락 덩어리
    def hair(P):
        A=X(P);w=.022*noise(P*V(1.8,1,.7),5 if not f else 4,9)
        if not f: d=ell(P,(0,.24,.60+zf),(1.19,1.26,1.15+.06*q.forehead));line=hz+.10-.62*(A[:,0]/.9)**3-.45*ss(.80,1.02,A[:,0]);line=L(line,-.55,ss(-.45,.35,P[:,1]));return smax(d+w,line-P[:,2],.09)
        d=smin(ell(P,(0,.26,.66+zf),(1.30,1.30,1.16+.06*q.forehead)),ell(A,(1.02,.32,-.18),(.40,.72,.72)),.3);d=d+w+.045*np.sin(P[:,2]*9+3*A[:,0]+2*np.sin(P[:,1]*4));line=hz+.06+.10*np.cos((P[:,0]+.25)*2.2)-.55*(A[:,0]/.8)**2.5-.75*ss(.72,1.0,A[:,0]);line=L(line,-1.0,ss(-.50,.10,P[:,1]));return smax(smax(d,line-P[:,2],.10),-ell(A,(1.24,-.22,-.02),(.22,.50,.48)),.08)
    put(hair,(-1.7,-1.5,-1.3),(1.7,1.8,2.1),.032,lambda P:mixc(hc,V(.42,.41,.40) if not f else V(.12,.07,.05),.5+.5*noise(P*V(2.4,1,.6),7,4)),'clay')
    if mole:
        x,z=MOLE[KO.get(mole,mole)];y=front(F,x,z)[0];ball(y,(.040,.022,.040),(.03,.015,.01),'clay');a_=np.linspace(0,2*pi,29);Q=front(F,x+.14*np.cos(a_),z+.14*np.sin(a_));tubo(Q+V(0,-.03,0),.014,(1.,.55,.08),'matte',emit=1.2*(.75+.25*math.sin(2*pi*u)))
    return dict(w=4.7,c=(0,-.36),az=-12,el=3)
# ---------- ③ 사주·띠
ZO=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'];ZE=['rat','ox','tiger','rabbit','dragon','snake','horse','sheep','monkey','rooster','dog','pig']
_Z={}
def zhead(k):
    """띠 동물 머리: [(거리함수, 색)…], (눈 자리, 눈 크기). 얼굴이 -y"""
    if _Z: return _Z[k]
    W=lambda P:np.c_[np.abs(P[:,0]),P[:,1:]];h=lambda a=.72,b=.62,c=.66,z=0:(lambda P:ell(P,(0,0,z),(a,b,c)));mz=lambda c,r:(lambda P:ell(P,c,r));pr=lambda c,r,ro=None:(lambda P:ell(W(P),c,r,ro));tu=lambda pts,r:(lambda P:tub(W(P),spl(pts,16),np.interp(np.linspace(0,1,16),np.linspace(0,1,len(r)),r)))
    wh=(.93,.88,.80);bk=(.03,.022,.02);pk=(.90,.42,.38);E=((.27,-.56,.10),.085);gr=(.42,.42,.46);br=(.42,.20,.08);og=(.93,.40,.05);g2=(.08,.42,.22);ye=(.95,.66,.12);sn=(.36,.52,.12);hb=(.50,.24,.09);mb=(.40,.20,.09);mf=(.94,.68,.50);rd=(.82,.05,.04);dg=(.86,.58,.30);pg=(.95,.55,.50);sf=(.90,.70,.55)
    _Z.update(
     rat=([(h(.62,.62,.58,-.05),gr),(pr((.56,.10,.55),(.34,.10,.34)),gr),(pr((.56,.02,.55),(.24,.08,.24)),pk),(mz((0,-.55,-.18),(.28,.40,.24)),(.62,.61,.63)),(mz((0,-.94,-.12),(.085,)*3),pk),(tu([(.12,-.80,-.20),(.45,-.74,-.14),(.72,-.66,-.10)],[.012,.008]),bk)],E),
     ox=([(h(.62,.60,.66),br),(pr((.76,.05,.22),(.26,.10,.15),(0,.25,0)),br),(tu([(.36,0,.52),(.66,0,.72),(.64,-.02,1.06)],[.13,.10,.03]),(.90,.80,.60)),(mz((0,-.42,-.36),(.50,.36,.34)),(.86,.66,.50)),(pr((.17,-.76,-.32),(.06,.04,.075)),(.20,.08,.05))],((.30,-.54,.14),.085)),
     tiger=([(h(.76,.62,.68),og),(pr((.52,.05,.58),(.22,.12,.22)),og),(pr((.52,-.04,.57),(.13,.08,.13)),wh),(pr((.17,-.52,-.24),(.25,.22,.20)),wh),(mz((0,-.74,-.12),(.11,.07,.075)),pk),(tu([(.0,-.58,.46),(.16,-.57,.44)],[.045,.02]),bk),(tu([(.0,-.52,.60),(.13,-.51,.58)],[.04,.018]),bk),(tu([(.78,-.10,.05),(.52,-.48,.0)],[.045,.012]),bk),(tu([(.75,-.10,-.18),(.52,-.45,-.17)],[.045,.012]),bk)],E),
     rabbit=([(h(.62,.58,.58,-.10),wh),(pr((.26,.10,.80),(.17,.12,.52),(0,.12,0)),wh),(pr((.26,.0,.80),(.09,.08,.38),(0,.12,0)),pk),(pr((.14,-.50,-.26),(.19,.17,.15)),(.98,.95,.90)),(mz((0,-.66,-.17),(.075,.05,.05)),pk),(pr((.055,-.60,-.44),(.05,.03,.08)),(1,1,.98))],((.27,-.52,.02),.090)),
     dragon=([(h(.60,.60,.60),g2),(mz((0,-.52,-.22),(.42,.42,.27)),(.12,.50,.26)),(pr((.20,-.84,-.10),(.12,.10,.09)),(.10,.45,.24)),(tu([(.28,.05,.50),(.42,.1,.86),(.62,.1,1.12)],[.10,.075,.03]),ye),(tu([(.41,.1,.84),(.24,.1,1.02)],[.055,.025]),ye),(tu([(.62,-.05,.10),(.84,.0,.16),(.98,.05,.02)],[.13,.09,.02]),ye),(tu([(.62,-.05,-.20),(.80,.0,-.22),(.92,.05,-.38)],[.13,.09,.02]),ye),(tu([(.26,-.88,-.12),(.62,-.92,-.06),(.86,-.84,-.30)],[.035,.028,.012]),ye),(pr((.27,-.50,.30),(.16,.10,.06),(0,-.25,0)),ye)],((.27,-.56,.14),.095)),
     snake=([(h(.58,.56,.46,.10),sn),(mz((0,-.45,-.02),(.42,.36,.24)),(.50,.62,.20)),(lambda P:tub(P,spl([(0,.1,-.1),(.25,.2,-.45),(-.35,.12,-.62),(-.1,-.1,-.88),(.55,-.05,-.80)],40),np.interp(np.linspace(0,1,40),[0,.6,1],[.28,.22,.08])),sn),(mz((0,-.88,-.12),(.03,.16,.015)),(.85,.05,.05))],((.29,-.46,.22),.085)),
     horse=([(h(.48,.55,.60,.12),hb),(mz((0,-.38,-.36),(.36,.38,.46)),hb),(mz((0,-.52,-.58),(.33,.28,.24)),(.80,.58,.42)),(pr((.30,.08,.78),(.11,.09,.24),(0,.12,0)),hb),(pr((.14,-.78,-.56),(.05,.035,.06)),bk),(mz((0,-.22,.66),(.17,.36,.26)),(.06,.03,.02)),(mz((.0,-.52,.34),(.10,.10,.24)),(.06,.03,.02))],((.36,-.40,.14),.085)),
     sheep=([(lambda P:ell(P,(0,.10,.12),(.76,.60,.72))+.06*np.sin(P[:,0]*11)*np.sin(P[:,2]*11)*np.cos(P[:,1]*9),wh),(mz((0,-.38,-.10),(.42,.32,.50)),sf),(pr((.70,-.10,.02),(.25,.09,.13),(0,.45,0)),sf),(tu([(.45,-.10,.62),(.80,-.10,.66),(.92,-.14,.32),(.72,-.22,.26)],[.13,.12,.09,.03]),(.62,.44,.25)),(mz((0,-.69,-.22),(.09,.04,.05)),pk)],((.21,-.62,.04),.080)),
     monkey=([(h(.66,.60,.64),mb),(pr((.70,.0,.04),(.21,.10,.24)),(.92,.64,.47)),(pr((.20,-.42,.12),(.28,.22,.28)),mf),(mz((0,-.45,-.26),(.44,.28,.30)),mf),(pr((.05,-.71,-.12),(.03,.03,.022)),bk),(tu([(0,-.70,-.40),(.16,-.67,-.35)],[.018,.012]),(.45,.12,.08))],((.21,-.58,.13),.085)),
     rooster=([(h(.55,.52,.60),(.95,.90,.80)),(mz((0,-.05,.62),(.10,.18,.24)),rd),(mz((0,.18,.58),(.10,.18,.26)),rd),(mz((0,-.26,.55),(.09,.14,.17)),rd),(mz((0,-.62,-.02),(.15,.26,.12)),(.98,.62,.08)),(pr((.09,-.50,-.32),(.09,.08,.20)),rd)],((.27,-.44,.14),.085)),
     dog=([(h(.66,.60,.62),dg),(pr((.62,.0,.12),(.16,.18,.46),(0,-.22,0)),(.45,.22,.09)),(mz((0,-.52,-.22),(.32,.30,.24)),wh),(mz((0,-.80,-.10),(.12,.07,.085)),bk),(mz((0,-.62,-.46),(.09,.10,.07)),(.88,.25,.24))],E),
     pig=([(h(.72,.60,.64),pg),(pr((.45,-.05,.60),(.20,.10,.22),(0,.35,0)),pg),(mz((0,-.60,-.12),(.27,.18,.20)),(.90,.40,.37)),(pr((.09,-.78,-.12),(.04,.03,.06)),(.45,.12,.10))],E))
    return _Z[k]
def zoo12(k,loc,s,glow=0):
    parts,((ex,ey,ez),er)=zhead(k);e=empty('z',loc);e.scale=(s,)*3;o=[]
    for i,(F,c) in enumerate(parts): o.append(put(F,(-1.25,-1.2,-1.25),(1.25,1.0,1.5),.040,c,'clay',key=f'z{k}{i}',emit=round(.10*glow,2)))
    for sx in (-1,1): o+=[ball((sx*ex,ey-.02,ez),er,(.02,.014,.012),'wet'),ball((sx*ex-.03,ey-er*.92,ez+.035),er*.26,(1,1,1),'matte',emit=1.5)]
    for x in o: x.parent=e
    return e
@scene
def zodiac(p,u,sel='토끼',spin=1):
    """열두 띠 원판(쥐가 맨 위, 시계 방향). 한 바퀴 돌아 sel 띠가 맨 위로 오고, 커지며 빛난다"""
    k=ZO.index(sel) if sel in ZO else ZE.index(sel);turn=k/12*ss(0,.72,p)+float(spin)*ss(0,.72,p);hi=ss(.74,.95,p);R=1.92;gd=(.95,.62,.20);ring=lambda r0,r,y:lat([(r0+r*math.cos(a),r*math.sin(a)) for a in np.linspace(0,2*pi,17)],gd,'metal',(0,y,0),(pi/2,0,0),seg=128)
    lat([(.001,-.30),(2.62,-.30),(2.70,-.22),(2.70,-.02),(2.64,.04),(.001,.04)],(.10,.025,.03),'soft',rot=(pi/2,0,0),seg=128);ring(2.62,.055,-.04);ring(1.10,.035,-.04)
    for i in range(12):
        a=2*pi*(i/12-turn);x,z=R*math.sin(a),R*math.cos(a);g=hi if i==k else 0;s=.40*(1+.45*g)
        lat([(.001,-.06),(.46,-.06),(.46,.03),(.43,.06),(.001,.06)],tuple(np.round(mixc((.90,.80,.62),(1,.70,.20),g),3)),'soft',(x,-.06-.30*g,z),(pi/2,0,0),emit=round(.35*g,2)).scale=(1+.35*g,)*3;zoo12(ZE[i],(x,-.24-.50*g,z-.03),s*(1-.10*hi*(i!=k)),g)
    zoo12(ZE[k],(0,-.35,-.06),.78*hi) if hi>.02 else ball((0,-.10,0),(.32,.14,.32),gd,'metal')
    return dict(w=6.4,c=(0,.10),az=0,el=0)
@scene
def calendar(p,u,frm='12',to='1',sub=''):
    """탁상 달력 한 장이 넘어감. frm→to 는 숫자(글꼴은 블렌더 기본이라 숫자·영문만)"""
    W,H=2.9,2.7;tl=.24;ik=(.07,.06,.06);cr_=(.95,.92,.85);rd=(.72,.07,.05);e=empty('cal');e.rotation_euler=(-tl,0,0)
    def txt(s,sz,z,y,c):
        cu=bpy.data.curves.new('t','FONT');cu.body=str(s);cu.size=sz;cu.align_x='CENTER';cu.align_y='CENTER';cu.offset=.02;cu.resolution_u=6;o=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(o);cu.materials.append(M('matte',c));o.rotation_euler=(pi/2,0,0);o.location=(0,y,z);o.parent=e;return o
    def sheet(y,z0,z1,c): o=add_mesh('p',np.array([(-W/2,y,z0),(W/2,y,z0),(W/2,y,z1),(-W/2,y,z1)],float),[(0,1,2,3)],M('paper',c),False);o.parent=e
    put(lambda P:rbox(P,(0,.10,-H/2-.03),(W/2+.10,.07,H/2+.12),.05),(-1.7,-.1,-3),(1.7,.3,.2),.03,(.45,.20,.09),'soft',key='calb').parent=e
    for i in range(3): sheet(.012-.008*i,-.02,-H-.02*(2-i),(.88,.84,.76) if i<2 else cr_)
    sheet(-.012,-.18,-.62,rd);txt(to,1.75,-1.62,-.014,ik);txt(sub,.36,-.40,-.022,(1,.95,.85)) if sub else 0
    t=ss(.12,.88,p);n=40;zz=np.linspace(0,1,n);ang=np.minimum(pi*1.93*t*(1+zz*1.2*math.sin(pi*t)),pi*1.93);ds=H/(n-1);yy=np.r_[0,np.cumsum(-np.sin(ang[1:])*ds)]-.05;pz=np.r_[0,np.cumsum(-np.cos(ang[1:])*ds)]
    v=np.concatenate([np.c_[np.full(n,x),yy,pz] for x in (-W/2,W/2)]);f=[(i,i+n,i+n+1,i+1) for i in range(n-1)];hd=((zz>.066)&(zz<.23))*1.;q=add_mesh('fp',v,f,M('paper'),True,col=mixc(np.tile(cr_,(2*n,1)),rd,np.r_[hd,hd]));q.data.color_attributes.new('Glow','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile([0,0,0,1.],2*n).astype('f'));q.parent=e;m=q.modifiers.new('s','SOLIDIFY');m.thickness=.008;m.offset=0
    if t<.995:                                      # 숫자도 종이를 따라 휜다
        import bmesh
        o=txt(frm,1.75,0,0,ik);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);bm=bmesh.new();bm.from_mesh(me)
        for c in np.arange(-.9,.95,.08): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,float(c),0),plane_no=(0,1,0))
        bm.to_mesh(me);bm.free();w=np.array([x.co[:] for x in me.vertices]);d=(1.62-w[:,1])/H*(n-1);i=np.clip(d.astype(int),0,n-2);r=d-i;a=L(ang[i],ang[i+1],r);w=np.c_[w[:,0],L(yy[i],yy[i+1],r)-np.cos(a)*.016,L(pz[i],pz[i+1],r)+np.sin(a)*.016];me.vertices.foreach_set('co',w.astype('f').ravel());me.materials.clear();me.materials.append(M('matte',ik));o=bpy.data.objects.new('n',me);bpy.context.collection.objects.link(o);o.parent=e
    for x in np.linspace(-W/2+.18,W/2-.18,11): lat([(.10+.018*math.cos(a),.018*math.sin(a)) for a in np.linspace(0,2*pi,11)],(.80,.78,.74),'metal',(x,0,.02),(0,pi/2,0),seg=28).parent=e
    return dict(w=5.6,c=(0,-.85),az=-16,el=8,floor=-H*math.cos(tl)-.16)
PL=dict(생명선=[(-.76,.02),(-.40,-.02),(-.14,-.42),(-.10,-.92),(-.30,-1.42)],두뇌선=[(-.76,.06),(-.30,.0),(.20,-.22),(.58,-.52)],감정선=[(.84,.10),(.45,.12),(.05,.26),(-.24,.56)],운명선=[(.02,-1.45),(.06,-.9),(.03,-.3),(.02,.44)])
PCOL=dict(생명선=(1.,.12,.06),두뇌선=(.10,.45,1.),감정선=(1.,.30,.62),운명선=(1.,.66,.08))
@scene
def palm(p,u,on=''):
    """왼손 손바닥(엄지가 화면 왼쪽). p 0→1 동안 생명선·두뇌선·감정선·운명선이 하나씩 그어지며 빛남. on=한 줄만"""
    FG=[((-.60,.0,.62),(-.74,-.02,1.28),(-.80,-.10,1.86),.225),((-.17,.0,.74),(-.20,-.02,1.50),(-.21,-.12,2.12),.232),((.27,.0,.68),(.32,-.02,1.38),(.35,-.12,1.96),.220),((.68,.02,.46),(.80,.0,.98),(.88,-.08,1.42),.188)]
    def F(P):
        d=smin(rbox(P,(.02,.08,-.35),(.86,.30,1.02),.28),ell(P,(-.46,-.10,-.78),(.46,.34,.72),(0,-.25,0)),.22);d=smin(d,ell(P,(.56,-.06,-.75),(.36,.30,.78)),.22);d=smin(d,ell(P,(.05,-.10,.42),(.82,.26,.24)),.2)
        for a,b,c,r in FG:
            q=spl([a,b,c],24);t=np.linspace(0,1,24);d=smin(d,tub(P,q,r*(1-.13*t+.03*np.cos(t*6*pi))),.09)
            for w in (.30,.64): x=q[int(w*23)];d=d+.028*np.exp(-((P[:,2]-x[2])/.028)**2)*(np.abs(P[:,0]-x[0])<r)*(P[:,1]<0)
        d=smin(d,tub(P,spl([(-.62,-.02,-.92),(-1.08,-.10,-.42),(-1.36,-.16,.10),(-1.46,-.20,.46)],24),np.linspace(.38,.215,24)),.16);d=smin(d,tub(P*V(1,1.25,1),[(.0,.12,-1.2),(.0,.14,-2.5)],[.62,.60]),.25);return smax(d,-ell(P,(.05,-.62,-.32),(.52,.42,.62)),.22)
    names=[x for x in PL if not on or x in on.split('-')];Q={}
    for n in PL:
        if ('pl',n) not in _C: a=spl([(x,0,z) for x,z in PL[n]],70);_C[('pl',n)]=front(F,a[:,0],a[:,2],-2,1)
        Q[n]=_C[('pl',n)]
    ln=lambda P,w:np.exp(-(np.minimum.reduce([tub(P,q,0) for q in Q.values()])/w)**2)
    put(lambda P:F(P)+.030*ln(P,.035),(-1.9,-1.0,-2.35),(1.4,.9,2.45),.026,lambda P:mixc((.93,.62,.46),(.74,.32,.24),.75*ln(P,.030)+.18*gs(P,(-.45,-.4,-.8),(.5,1,.7))+.18*gs(P,(.55,-.4,-.8),(.4,1,.7))),'soft',key='palm')
    g=p*len(names);b=.8+.2*math.cos(2*pi*u)
    for i,n in enumerate(names):
        t=float(np.clip((g-i)/.75,0,1))
        if t>.03: q=Q[n][:max(3,int(70*t))];cur=1 if g<i+1.02 or on else .55;tubo(q+V(0,-.012,0),.040*np.interp(np.linspace(0,1,len(q)),[0,.1,.9,1],[.6,1,1,.6]),PCOL[n],'matte',emit=round(1.1*cur*b,2))
    return dict(w=5.0,c=(-.05,.05),az=-6,el=3)
# ---------- ④ 돈
GOLD=(1.,.62,.13)
def coin(c,rot=(0,0,0),r=.52):
    e=empty('c',c);e.rotation_euler=rot
    for o in (lat([(.001,-.05),(r-.02,-.05),(r,-.035),(r,.035),(r-.02,.05),(r-.07,.05),(r-.09,.032),(.001,.032)],GOLD,'metal',seg=56),lat([(r*.52,.032),(r*.52,.048),(r*.42,.048),(r*.42,.032)],GOLD,'metal',seg=40)): o.parent=e
@scene
def coins(p,u,frm=3,to=26):
    """동전 더미. frm→to 개수(줄어들게 하려면 frm 을 크게). 새 동전은 위에서 떨어진다"""
    frm,to=float(frm),float(to);n=L(frm,to,p);N=int(math.ceil(max(frm,to)));r=np.random.default_rng(4);X=[(-1.30,.0),(0,.12),(1.30,-.02)];o=[r.uniform(-.035,.035,3) for _ in range(N)];h=[0,0,0];lim=(.22,.33,.45)
    for i in range(N):
        j=int(np.argmin([(h[k]+.5)/lim[k] for k in range(3)]));l=h[j];h[j]+=1;f=n-i
        if f<=0: continue
        y=1.5*(1-f/1.6)**2 if f<1.6 and n<N-.01 and i>=min(frm,to) else 0;coin((X[j][0]+o[i][0],X[j][1]+o[i][1],-1.84+l*.108+y),(.35*min(1,y),.25*min(1,y)*(-1)**i,o[i][2]*20))
    return dict(w=5.0,c=(0,-.75),az=0,el=17,floor=-1.9)
@scene
def bankbook(p,u,frm='.92-.78-.60-.42-.22',to='.30-.45-.60-.78-.95'):
    """통장 위 잔고 막대 다섯. frm→to 높이(0~1). 색으로 오르내림을 말하지 않고 모두 금빛"""
    a=[float(x) for x in frm.split('-')];b=[float(x) for x in to.split('-')]
    put(lambda P:rbox(P,(0,.1,-1.80),(2.05,1.15,.075),.06),(-2.2,-1.2,-2),(2.2,1.4,-1.6),.03,(.06,.22,.40),'soft',key='bb');put(lambda P:rbox(P,(0,.08,-1.70),(1.96,1.08,.05),.03),(-2.2,-1.2,-1.85),(2.2,1.4,-1.5),.03,(.95,.92,.84),'paper',key='bp')
    for z in np.linspace(-.80,.85,6): add_mesh('ln',np.array([(-1.8,z,-1.645),(1.8,z,-1.645),(1.8,z+.018,-1.645),(-1.8,z+.018,-1.645)]),[(0,1,2,3)],M('paper',(.50,.62,.72)),False)
    for i in range(5):
        h=round(max(.05,L(a[i],b[i],float(ss(.08*i,.60+.10*i,p)))*2.9),3);x=-1.40+.70*i;last=i==4;put(lambda P:rbox(P,(x,.12,-1.65+h/2),(.24,.24,h/2),min(.09,h/2.2)),(x-.35,-.25,-1.75),(x+.35,.5,1.6),.026,(1.,.52,.08) if last else (.98,.72,.32),'wet',emit=.22 if last else 0)
    return dict(w=5.0,c=(0,-.20),az=-16,el=17,floor=-1.88)
# ---------- 찍기
def clear():
    for o in list(bpy.data.objects):
        if not o.get('keep'): bpy.data.objects.remove(o,do_unlink=True)
    for b in (bpy.data.meshes,bpy.data.curves):
        for x in list(b): b.remove(x) if x.users==0 else None
def setup(w,h,spp):
    reset();_M.clear();stage(w,h,spp);sc=bpy.context.scene;sc.view_settings.look='None';sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=-.55;sc.cycles.adaptive_threshold=.04
    l=bpy.data.lights.new('f','AREA');l.energy=300;l.size=6;l.color=(1,.92,.84);o=bpy.data.objects.new('f',l);bpy.context.collection.objects.link(o);o.location=(1,-11,-3.4);o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
    for o in bpy.data.objects: o['keep']=1
def parse(s): s=s.replace('face_m','face').replace('face_f','face+sex=f');n,*k=s.split('+');return n,dict(x.split('=') for x in k)
def frame(name,opt,p,u):
    clear();o=dict(opt);w0=float(o.pop('w',0));p=1-p if o.pop('rev',0) else p;p=float(ss(0,.4,p)*ss(1,.6,p)) if o.pop('back',0) else p;d=S[name](float(p),float(u),**o);w=w0 or d['w'];x,z=d['c'];az,el=math.radians(d['az']),math.radians(d['el']);C=bpy.context.scene.camera;c=Vector((x,0,z));C.location=c+Vector((20*math.sin(az)*math.cos(el),-20*math.cos(az)*math.cos(el),20*math.sin(el)));C.rotation_euler=(c-C.location).to_track_quat('-Z','Y').to_euler();C.data.lens=36*20/w;bpy.context.scene['vw']=w
    if 'floor' in d: k=d['floor'];o=add_mesh('fl',np.array([(-9,-9,k),(9,-9,k),(9,9,k),(-9,9,k)],float),[(0,1,2,3)],M('matte',(.5,.45,.4)),False);o.is_shadow_catcher=True
def quick(W=300):
    """점찍기 미리보기: 렌더러 없이 겉면 점을 뿌려 가까운 것만 남긴다(모양·색 확인용)"""
    import cv2
    sc=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();C=sc.camera;Mi=np.array(C.matrix_world.inverted());f=C.data.lens/36;im=np.full((W*W,3),(178,200,214),'f');r=np.random.default_rng(0);I,D_,K=[],[],[]
    for o in bpy.data.objects:
        if o.type not in('MESH','FONT') or o.is_shadow_catcher: continue
        m=o.evaluated_get(dg).to_mesh();m.calc_loop_triangles();n=len(m.vertices)
        if not n or not len(m.loop_triangles): continue
        v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);mw=np.array(o.matrix_world);v=v.reshape(-1,3)@mw[:3,:3].T+mw[:3,3];T=v[t];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(N,axis=1)+1e-12;k=max(400,int(A.sum()/2*(W/sc['vw'])**2*3.5));i=r.choice(len(t),k,p=A/A.sum());a,b=r.random((2,k,1));s=a+b>1;a=np.where(s,1-a,a);b=np.where(s,1-b,b);P=T[i,0]+(T[i,1]-T[i,0])*a+(T[i,2]-T[i,0])*b;N=N[i]/A[i,None]
        bs=m.materials[0].node_tree.nodes['Principled BSDF'].inputs;lk=bs['Base Color'].is_linked;c=np.broadcast_to(np.array(bs['Base Color'].default_value[:3]),P.shape);e=0 if lk else bs['Emission Strength'].default_value
        if lk: q=np.empty(n*4,'f');m.attributes['Col'].data.foreach_get('color',q);g=np.empty(n*4,'f');m.attributes['Glow'].data.foreach_get('color',g);c=(q.reshape(-1,4)[:,:3]+.5*g.reshape(-1,4)[:,:3])[t[i,0]]
        al=bs['Alpha'].default_value
        if al<.9: s=r.random(k)<al*.4;P,N,c=P[s],N[s],c[s]
        q=P@Mi[:3,:3].T+Mi[:3,3];N=N*np.sign(N@np.array(C.matrix_world)[:3,2]+1e-9)[:,None];l=np.clip(N@V(-.5,-.65,.57),0,1)*.75+.32+min(e,.6);x=((q[:,0]/-q[:,2]*f+.5)*W).astype(int);y=((.5-q[:,1]/-q[:,2]*f)*W).astype(int);ok=(x>=0)&(x<W)&(y>=0)&(y<W);I.append((y*W+x)[ok]);D_.append(-q[ok,2]);K.append((c*l[:,None])[ok])
    I,D_,K=map(np.concatenate,(I,D_,K));o=np.lexsort((-D_,I));im[I[o]]=np.clip(K[o],0,1)**(1/2.2)*255;return cv2.medianBlur(im.reshape(W,W,3)[...,::-1].astype('uint8').copy(),3)
def main():
    import cv2
    out=sys.argv[1];kind,*A=','.join(sys.argv[2:]).split(',');BG=np.array([72,52,40.]);flat=lambda i:(i[...,:3]*(i[...,3:]/255.)+BG*(1-i[...,3:]/255.)).astype('uint8')
    if kind=='unpack':
        a=cv2.imread(A[0]).astype('f');nm=A[1];meta=dict(x.split('=') for x in A[2:]);W,N,cols=[int(meta.get(k,d)) for k,d in (('W',1080),('N',28),('cols',7))];rw=a.shape[0]//W//2;d=f'/tmp/up_{nm}';subprocess.run(['rm','-rf',d]);os.makedirs(d)
        for i in range(N):
            y,x=i//cols*W,i%cols*W;al=np.clip((a[rw*W+y:rw*W+y+W,x:x+W].mean(2)-6)/243,0,1);rgb=np.clip(a[y:y+W,x:x+W]/np.maximum(al,.02)[...,None],0,255).astype('uint8');ok=(al>=.35)
            k=lambda z:cv2.GaussianBlur(cv2.resize(z.astype('f'),(135,135),interpolation=cv2.INTER_AREA),(0,0),6);s=k(rgb*ok[...,None])/(k(ok)[...,None]+1e-3);s=np.clip(cv2.resize(s,(W,W)),0,255).astype('uint8');rgb[~ok]=s[~ok]      # 바깥 색을 번지게 채워 가장자리에 검은 테가 없게
            im=np.dstack([rgb,(al*255).astype('uint8')]);cv2.imwrite(f'{d}/{i:03d}.png',im,[16,1])
            for k_,j in (('0',0),('1',N-1)):
                if i==j: cv2.imwrite(f'{out}/{nm}_{k_}.webp',cv2.resize(im,(900,900),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,int(meta.get('q',80))])
        subprocess.run(['ffmpeg','-v','error','-y','-framerate','15','-i',f'{d}/%03d.png','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf',meta.get('crf','36'),'-b:v','0','-auto-alt-ref','0','-row-mt','1',f'{out}/{nm}.webm'],check=True);subprocess.run(['rm','-rf',d]);return
    if kind in('sheet','quick'):
        R=[];W=400 if kind=='sheet' else 300;setup(W,W,14)
        for s in A:
            n,o=parse(s);r=[];t0=time.time()
            for p in (0,.5,1):
                frame(n,o,p,.18 if p<1 else .3)
                if kind=='sheet': shot('/tmp/e.png');r.append(flat(cv2.imread('/tmp/e.png',-1)))
                else: r.append(quick(W))
            r[0]=cv2.putText(r[0].copy(),n,(6,18),0,.5,(255,255,255),1,16);R.append(np.hstack(r));print(s,round(time.time()-t0),'초',flush=True)
        if len(R)>1: R+=[R[0]*0]*(len(R)%2);R=[np.hstack(R[i:i+2]) for i in range(0,len(R),2)]
        cv2.imwrite(out,np.vstack(R),[1,92]);return
    n,o=parse(A[0]);N=int(A[1]) if len(A)>1 else 28;W=int(A[2]) if len(A)>2 else 1080;cols=7;setup(W,W,22);rw=-(-N//cols);at=np.zeros((rw*W*2,cols*W,3),'uint8');t0=time.time();lin=o.get('tour') or n in('palm','zodiac')
    for i in range(N):
        t=i/(N-1);frame(n,o,t if lin else ss(.12,.86,t),(i/N)%1);shot('/tmp/e.png');q=cv2.imread('/tmp/e.png',-1).astype('f');br=lambda q:q[...,:3][q[...,3]>200].mean()
        for k in range(3):
            if br(q)>45: break
            print('검은 장',i);bpy.context.scene.cycles.seed=k+1;bpy.context.scene.cycles.use_denoising=k<1;shot('/tmp/e.png');q=cv2.imread('/tmp/e.png',-1).astype('f');bpy.context.scene.cycles.use_denoising=True
        y,x=i//cols*W,i%cols*W;at[y:y+W,x:x+W]=q[...,:3]*(q[...,3:]/255);at[rw*W+y:rw*W+y+W,x:x+W]=q[...,3:]*(247/255)+4
    cv2.imwrite(out,at,[1,95]);print(A[0],'장당',round((time.time()-t0)/N,1),'초')
if __name__=='__main__': main()
