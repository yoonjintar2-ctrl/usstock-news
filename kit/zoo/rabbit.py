"""소곤수첩 — 토끼 할머니(일흔다섯, 친정·시어머니 역). 흰 털, 은회색 파마, 초록 저고리·적갈색 치마. 다른 동물과 같은 pose 키."""
from zoo import *
from scipy.spatial import cKDTree
WH=np.array([.93,.825,.685]);WD=np.array([.80,.69,.57]);PK=np.array([.80,.36,.29]);SV=np.array([.40,.38,.37])
GR=(.008,.086,.050);CRM=(.86,.76,.58);WINE=(.150,.022,.018);RIB=(.33,.030,.035)
FT=5.20;HIP=-2.80;NKZ=-1.02;HDZ=.86                      # 발바닥 z=-5.20 · 허리 축 · 목 축 · 목에서 머리 중심까지
EY=(.325,-.475,.075);ER=.205
# ---------- 머리 조각 (머리 원점 = 두개골 가운데)
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
def headsdf(P):
    Q=ab(P);d=ell(Q,(0,.10,.15),(.70,.72,.70));d=smin(d,ell(Q,(.345,-.14,-.37),(.475,.53,.42)),.24)
    d=smin(d,ell(Q,(0,-.44,-.20),(.21,.44,.30),(.35,0,0)),.20)                      # 콧등
    d=smin(d,ell(Q,(.135,-.70,-.43),(.205,.235,.165)),.13)                          # 볼록한 윗입술 두 쪽
    d=smin(d,ell(Q,(.34,-.50,.31),(.24,.14,.08)),.12)                               # 눈두덩
    d=smin(d,ell(Q,(EY[0],EY[1]+.02,EY[2]),(ER*1.18,ER*1.08,ER*1.10)),.10);d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.20,EY[2]),(.205,.22,.170)),.05)
    d=smin(d,ell(Q,(0,-.50,-.665),(.27,.36,.155)),.14)                              # 아래턱
    d=d+.020*np.exp(-(Q[:,0]/.018)**2)*ss(-.80,-.88,P[:,1])*ss(-.32,-.38,P[:,2])*ss(-.60,-.54,P[:,2])
    return smax(d+.016*wrink(P),-cav(P),.03)
def lipz(x): x=np.clip(x,0,.45);return -.555-.030*np.sin(np.pi*np.clip(x/.20,0,1))+1.35*np.clip(x-.10,0,.4)**1.75
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lipz(x))-.040*np.clip(1.12-x/.31,.02,1),P[:,1]+.26),x-.325)
JP=np.array([0,-.06,-.44])
def jawW(P): x=np.abs(P[:,0]);zc=lipz(x);return ss(-.14,-.50,P[:,1])*ss(zc+.030,zc-.030,P[:,2])*ss(.58,.30,x)
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
J0,J1=-.075,.60
def jv(j): return J0+J1*(ss(.03,.16,j)*.10+.95*max(0.,j-.06)**.88)                    # 말할 때 작은 값도 또렷이 벌어지게
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=jv(q['jaw']);c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.29,-.66,-.49),(.14,.32,.13));o+=g[:,None]*np.array([sd*.070,.05,.130])*q['smile']
        g=G(P,(sd*.45,-.50,-.25),(.23,.3,.15));o+=g[:,None]*np.array([sd*.035,-.065,.060])*max(0,q['smile'])
        g=G(P,(sd*.34,-.55,.36),(.25,.4,.13));o[:,2]+=g*.105*q['brow'][i];inn=np.clip((.34-sd*P[:,0])/.20,-1,1);o[:,2]+=g*inn*(.10 if q['tilt'][i]>0 else .135)*q['tilt'][i];o[:,1]-=g*.02*abs(q['tilt'][i])
        g=G(P,(sd*.50,-.42,-.42),(.28,.38,.24));o[:,0]+=sd*g*.13*q['puff'];o[:,1]-=g*.06*q['puff']
    return o
def hairline(y): return np.interp(y,[-.75,-.45,-.22,-.02,.20,.55],[.50,.46,.30,-.02,-.36,-.58])
def hairm(P): return ss(-.02,.05,P[:,2]-hairline(P[:,1]))
def wrink(P):
    """눈가 부챗살 잔주름·눈밑 주름·팔자주름: 털빛을 살짝 눌러 그린다"""
    x=np.abs(P[:,0]);z=P[:,2];k=0*x
    for an,l in ((.62,.13),(.16,.165),(-.30,.15)):
        dx,dz=math.cos(an),math.sin(an);u=(x-.525)*dx+(z-.035)*dz;v=-(x-.525)*dz+(z-.035)*dx;k=np.maximum(k,np.exp(-((v-.25*u*u)/.0125)**2)*ss(-.01,.02,u)*ss(l,l*.5,u))
    r=np.hypot((x-EY[0])/1.05,(z-EY[2])/1.0);k=np.maximum(k,1.*np.exp(-((r-.262)/.010)**2)*ss(-.02,-.10,z-EY[2])*ss(.20,.10,np.abs(x-EY[0])))
    u=np.clip((-.24-z)/.24,0,1);nl=.245+.13*u**1.2;k=np.maximum(k,.80*np.exp(-((x-nl)/.012)**2)*ss(-.24,-.29,z)*ss(-.48,-.42,z));return k*ss(-.1,-.3,P[:,1])
def headcol(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,4,3);n2=noise(P,10,4);c=WH*(1+.05*n1)[:,None];c=c+(WD-c)*(.40*ss(-.2,.4,y)+.25*ss(-.62,-.80,z))[:,None]
    ch=np.exp(-((x-.50)/.16)**2-((z+.27)/.13)**2)*ss(.1,-.15,y);c=c+(PK-c)*(.78*ch)[:,None]
    e=np.hypot((x-EY[0])/1.1,z-EY[2]);c=c+(np.array([.74,.50,.40])-c)*(.45*ss(.29,.21,e)*ss(0,-.3,y))[:,None];c=c+(np.array([.34,.21,.155])-c)*(.92*wrink(P))[:,None]
    ll=ss(.026,.010,np.abs(z-lipz(x)))*ss(.330,.285,x)*ss(-.45,-.6,y);c=c+(np.array([.22,.060,.045])-c)*(.9*ll)[:,None];ph=ss(.020,.006,x)*ss(-.60,-.53,z)*ss(-.34,-.37,z)*ss(-.75,-.85,y);c=c+(np.array([.36,.12,.10])-c)*(.8*ph)[:,None]
    m=(np.exp(-(((x-.19)%.055-.027)/.008)**2-((((z+.415)%.05)-.025)/.008)**2)*ss(.16,.19,x)*ss(.33,.30,x)*ss(.07,.05,np.abs(z+.40))*ss(-.6,-.75,y));c=c*(1-.55*m)[:,None]       # 수염 뿌리 점
    return c+(SV*.55-c)*hairm(P)[:,None]
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=.078+.075*ss(.42,.72,x)*ss(.0,-.35,z)+.05*ss(-.62,-.80,z)*ss(-.75,-.5,y);L=L*(1-.52*ss(-.40,-.70,y)*ss(-.75,-.6,z));e=np.hypot(x-EY[0],z-EY[2]);L*=1-.55*ss(.36,.22,e)*ss(.0,-.3,y);L*=1-.35*wrink(P);return np.maximum(L*(1-.6*hairm(P)),.024)
def headflow(P): x=np.abs(P[:,0]);F=P-np.array([0,-1.0,-.30]);F[:,0]*=1.2;F[:,2]+=-.45*ss(.35,.7,x);F[:,2]-=.6*ss(-.55,-.75,P[:,2]);return F
def ray(f,o,d,t1=3.,n=1500): o=np.array(o,float);d=np.array(d,float);d/=np.linalg.norm(d);t=np.linspace(0,t1,n);v=f(o+t[:,None]*d);i=int(np.argmax(v<0));return o+t[i]*d
# ---------- 옷 단면표
def smooth_tab(z,v,n=400,it=60):
    zz=np.linspace(z[0],z[-1],n);o=np.interp(-zz,-np.array(z),v)
    for _ in range(it): o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
    return zz,o
def strip(c,nrm,w,t):
    """길 c 를 따라가는 납작한 띠(지퍼 테이프·끈). nrm 겉 방향"""
    n=len(c);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;S=np.cross(T,nrm);S/=np.linalg.norm(S,axis=1)[:,None]+1e-9;a=np.linspace(0,2*np.pi,13)[:-1];sq=lambda v:np.sign(v)*np.abs(v)**.6
    v=c[:,None]+w*sq(np.cos(a))[None,:,None]*S[:,None]+t*sq(np.sin(a))[None,:,None]*nrm[:,None];k=12
    return v.reshape(-1,3),[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(v);F+=[tuple(int(i)+o for i in x) for x in f];o+=len(v)
    return np.concatenate(V),F
def box(P,c,h,r): q=np.abs(P-np.array(c))-np.array(h)+r;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
TZ=[-.96,-1.06,-1.16,-1.27,-1.40,-1.56,-1.76,-1.98,-2.20,-2.40,-2.52]
_zz,_rx=smooth_tab(TZ,[.355,.385,.455,.570,.640,.665,.665,.665,.690,.735,.760],400,30);_,_ry=smooth_tab(TZ,[.345,.365,.400,.440,.490,.535,.555,.550,.565,.600,.620],400,30);_,_yc=smooth_tab(TZ,[.07,.07,.06,.05,.04,.02,.01,.0,.0,.0,.0],400,30)
def tg(t,Z): return np.interp(-Z,-_zz,t)
def torso(A,Z,out=0.,det=False):
    """저고리 겉면. A 각도(앞=-90°)"""
    A,Z=np.broadcast_arrays(np.asarray(A,float),np.asarray(Z,float));rx,ry,yc=tg(_rx,Z),tg(_ry,Z),tg(_yc,Z);ca,sa=np.cos(A),np.sin(A);x=rx*ca;fr=np.clip(-sa,0,1);d=out+.050*np.exp(-((np.abs(x)-.24)/.21)**2-((Z+1.82)/.24)**2)*fr**.5
    if det:
        P=np.stack([ca*rx,sa*ry,Z],-1).reshape(-1,3);sh=Z.shape;w1=noise(P*np.array([1,1,1.3]),3.2,21,3).reshape(sh);w2=noise(P*np.array([1.5,1.5,.6]),6.,22,2).reshape(sh);ax=np.exp(-((np.abs(x)-.52)/.16)**2-((Z+1.75)/.30)**2)
        lo=ss(-1.9,-2.4,Z);d=d+.012*w1+.006*w2-.026*ax*(1-np.abs(np.sin(Z*16+np.abs(x)*9+2.5*w1))**.6)+lo*.014*np.sin(A*11+3*w1)-.010*np.exp(-((Z+2.455)/.010)**2)
        d=d-.010*np.exp(-((np.abs(np.abs(sa*1.)-0)*ry)/.012)**2)*(np.abs(ca)>.9)
    return np.stack([ca*(rx+d),sa*(ry+d)+yc,Z],-1)
def proj(P,out=0.): Z=P[...,2];return torso(np.arctan2((P[...,1]-tg(_yc,Z))/tg(_ry,Z),P[...,0]/tg(_rx,Z)),Z,out)
VX,VZ=-.045,-1.60                                         # 깃이 만나는 점
def neckz(A):                                           # 목둘레 높이: 뒤는 높고 앞은 V
    t=(np.asarray(A)+np.pi/2-VX/.55+np.pi)%(2*np.pi)-np.pi;a=np.abs(t);return VZ+(-1.0-VZ)*np.clip(a/1.25,0,1)**.86+.03*ss(1.2,2.6,a)
SZ=[-2.20,-2.45,-2.70,-3.1,-3.6,-4.1,-4.5,-4.86]
_sz,_sx=smooth_tab(SZ,[.60,.650,.735,.845,.945,1.02,1.065,1.09],400,30);_,_sy=smooth_tab(SZ,[.49,.535,.620,.720,.800,.855,.885,.905],400,30)
def skirt(A,Z,out=0.):
    A,Z=np.broadcast_arrays(np.asarray(A,float),np.asarray(Z,float));rx,ry=np.interp(-Z,-_sz,_sx),np.interp(-Z,-_sz,_sy);u=np.clip((-2.2-Z)/2.66,0,1);ca,sa=np.cos(A),np.sin(A)
    ph=1.1*np.sin(A*2+.7)+.7*np.sin(A*3+2.1)+.35*u*np.sin(A*5+1.3);f1=np.abs(np.sin(A*8+ph))**.75;f2=np.abs(np.sin(A*17+1.7*ph+.9))**.8;n=.02*np.sin(A*4+Z*2.2)*u
    d=out+(.012+.105*u**1.25)*(f1-.62)+(.022*(1-u)**2+.020*u*(1-u)+.012*u)*(f2-.6)+n;return np.stack([ca*(rx+d),sa*(ry+d)+.02,Z],-1)
def body_push(p,c,r): d=(p-c)/r;n=np.linalg.norm(d);return p if n>=1 else c+d/max(n,1e-3)*r
def nrm(v): v=np.array(v,float);return v/(np.linalg.norm(v)+1e-9)
def ribbon(c,S,N,w,t):
    """길 c, 폭 방향 S, 겉 방향 N 의 납작 띠. w 폭(반) t 두께(반)"""
    n=len(c);a=np.linspace(0,2*np.pi,17)[:-1];sq=lambda v,e:np.sign(v)*np.abs(v)**e;w=np.broadcast_to(w,n)[:,None,None];v=c[:,None]+w*sq(np.cos(a),.45)[None,:,None]*S[:,None]+t*sq(np.sin(a),.8)[None,:,None]*N[:,None];k=16
    return v.reshape(-1,3),[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]
class Spr:
    """값 하나(벡터)가 목표를 늦게 따라가는 스프링. 첫 호출은 그대로"""
    def __init__(s,k,c): s.k,s.c,s.x,s.v=k,c,None,None
    def __call__(s,t,dt,sub=4):
        t=np.asarray(t,float)
        if s.x is None: s.x=t.copy();s.v=0*t
        h=dt/sub
        for _ in range(sub): s.v=s.v+(s.k*(t-s.x)-s.c*s.v)*h;s.x=s.x+s.v*h
        return s.x
class Crit:
    """임계감쇠 따라가기(정확해). 손·팔꿈치가 한 프레임에 튀지 않게"""
    def __init__(s,w): s.w,s.x,s.v=w,None,None
    def __call__(s,t,dt):
        t=np.asarray(t,float)
        if s.x is None: s.x,s.v=t.copy(),0*t
        d=s.x-t;b=s.v+s.w*d;e=math.exp(-s.w*dt);s.x=t+(d+b*dt)*e;s.v=(b-s.w*(d+b*dt))*e;return s.x
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,.05,HIP),s.root);s.b=empty('b',(0,-.05,-HIP),s.up);s.neck=empty('neck',(0,.05,NKZ),s.b);s.hd=empty('head',(0,-.09,HDZ),s.neck)
        v,f=mesh_sdf(headsdf,(-1.0,-1.15,-1.0),(1.0,1.0,1.0),.019/(1 if q>.5 else .8));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.002,0,1)/.007)*(v[:,1]<-.25);col=headcol(v)*.9;col=col+(np.array([.30,.045,.04])-col)*np.clip(inn*1.4,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]]);s.vn=vn
        ms=lambda P:(cav(P)>.010)*(ell(ab(P),EY,(ER*1.03,)*3)>.0)*(ell(P,(0,-.93,-.275),(.095,.10,.065))>0)*(1-.8*hairm(P));dens=lambda P:ms(P)*(1+1.4*ss(-.2,-.6,P[:,1]))
        s.fur=Fur('hfur',v,f,int(230000*q),headlen,headcol,headflow,s.hd,mask=dens,rad=.0030/q**.5,clump=.34,curl=.10,lie=lambda P:.68+.12*ss(-.4,-.7,P[:,1]));s.fw=jawW(s.fur.P)
        s.brows(q);s.whisk();s.earmake(q);s.nosemouth();s.eyemake(q);s.perm(q);s.body(q);s.armsmake(q);s.legsmake();s.fxmake()
        s.sway=Spr(70.,6.5);s.tw=Spr(60.,7.);s.earl=Spr(120.,9.);s.hairs=None;s.hc=[Crit(42.),Crit(42.)];s.hq=[None,None]
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def hair(s,name,P,rad,m,parent):
        """P (n,K,3) 가닥 묶음"""
        n,K=P.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*n);cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(rad,(n,K)).astype('f').ravel())
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(m);return cu
    def setc(s,cu,P): cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());cu.update_tag()
    # ---------- 눈썹·수염
    def brows(s,q):
        r=np.random.default_rng(8);n=420;K=5;P=[];t=np.linspace(0,1,K)
        for sd in (-1,1):
            u=r.random(n);w=r.normal(size=n)*.34;th=.021*np.sin(np.pi*np.clip(u*.92+.10,0,1))**.7;x=.185+.30*u;z=.352+.052*np.sin(np.pi*(u*.9+.05))-.060*u**2+w*th
            dx=.085*r.uniform(.8,1.3,n);X=x[:,None]+dx[:,None]*t;Z=z[:,None]+(.030-.070*u)[:,None]*t;Y=s.surf(X.ravel(),Z.ravel()).reshape(X.shape)-.040-.016*np.sin(t*np.pi);P.append(np.stack([sd*X,Y,Z],-1))
        s.bP=np.concatenate(P);s.bw=np.repeat(s.bP[:,:1],K,1).reshape(-1,3);s.bc=s.hair('brow',s.bP,.0056*np.array([1,1,.9,.65,.15]),mat('눈썹',(.19,.165,.15),.6),s.hd)
    def whisk(s):
        P=[];K=14;t=np.linspace(0,1,K)[:,None]
        for sd in (-1,1):
            for i,(x,z,an,l) in enumerate(((.24,-.36,.20,.62),(.27,-.40,.05,.70),(.25,-.44,-.12,.66),(.22,-.40,.12,.50),(.28,-.36,.13,.46),(.27,-.45,-.22,.46))): y=float(s.surf(np.array([x]),np.array([z]))[0]);d=np.array([sd*math.cos(an),-.10+.05*(i%3),math.sin(an)]);P.append(np.array([sd*x,y+.02,z])+d*l*t+np.array([0,.10,-.12])*t**2*l)
        s.wP=np.array(P);s.ww=np.repeat(s.wP[:,:1],K,1).reshape(-1,3);s.wc=s.hair('whisk',s.wP,np.linspace(.0062,.0012,K),mat('수염',(.90,.88,.84),.4,emit=.15),s.hd)
    # ---------- 귀: 길게 선 귀. 슬프면 밖으로 휘어 처진다
    EL=1.22
    def earmake(s,q):
        s.ears=[];EL=s.EL;wf=lambda t:.205*np.clip(np.sin(np.pi*np.clip(t,0,1)**.86*.93+.12),0,1)**.62*(1-.10*t)+.012
        def b(P):
            t=(P[:,2]+.08)/(EL+.10);w=wf(t);o=np.hypot(P[:,0]/w,(P[:,1]-.02)/(w*.55+.02));d=(o-1)*w*.6;d=np.maximum(d,np.maximum(-P[:,2]-.08,P[:,2]-EL-.02));wi=np.maximum(w-.042,.004);i=(np.hypot(P[:,0]/wi,(P[:,1]+.17*w/.2+.02)/(wi*1.0+.01))-1)*wi*.8;i=np.maximum(i,.14-P[:,2]);d=smax(d,-i,.03);return smax(d,-(P[:,1]+.050),.03)
        v2,f2=mesh_sdf(b,(-.30,-.2,-.14),(.30,.24,EL+.08),.0145);ic=lambda P:(lambda t:ss(1.,.86,np.abs(P[:,0])/np.maximum(wf(t)-.036,.01))*ss(.08,.18,P[:,2])*ss(EL-.01,EL-.09,P[:,2]))((P[:,2]+.08)/(EL+.10))
        nn=np.zeros_like(v2);N=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]);[np.add.at(nn,f2[:,k],N) for k in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;kd=cKDTree(v2);I=lambda P:ic(P)*ss(.10,-.25,nn[kd.query(P)[1],1])
        edge=lambda P:ss(.55,.95,np.abs(P[:,0])/np.maximum(wf((P[:,2]+.08)/(EL+.10))-.036,.01));IP=np.array([.76,.33,.27])
        def cf(P): k=I(P);c=WH*(1+.05*noise(P,5,6))[:,None];inn=IP+(np.array([.82,.60,.50])-IP)*np.clip(.8*edge(P)+.5*ss(.35,.12,P[:,2]),0,1)[:,None];return c+(inn-c)*k[:,None]
        for sd in (-1,1):
            e=empty('ear',(sd*.285,.12,.72),s.hd);m=add_mesh('ear',v2,f2,mat('귀',rough=.65,attr='Col',spec=.25,sss=.2),col=cf(v2)*.9,parent=e)
            fr=Fur('efur',v2,f2,int(36000*q),lambda P:.050+I(P)*(-.030+.09*edge(P)*ss(.95,.6,P[:,2])),cf,lambda P:np.c_[-.7*np.sign(P[:,0])*I(P),0*P[:,0],np.ones(len(P))],e,rad=.0032/q**.5,seed=5+sd,mask=lambda P:1-.55*I(P),lie=.72,clump=.4);s.ears.append((e,fr,sd,m,v2))
    def bend(s,P,ax,ay,D=None):
        """길이 방향으로 갈수록 더 휘는 굽힘. ax 옆(라디안, 끝 기준) ay 앞뒤"""
        EL=s.EL;h=np.linspace(-.2,EL+.3,90);u=np.clip(h/EL,0,1.15)**1.25;tx,ty=ax*u,ay*u;dx=np.sin(tx)*np.cos(ty);dy=np.sin(ty);dz=np.cos(tx)*np.cos(ty);st=h[1]-h[0];C=np.stack([np.cumsum(v)*st for v in (dx,dy,dz)],1);i0=int(np.argmin(np.abs(h)));C-=C[i0]
        z=P[:,2];c=np.stack([np.interp(z,h,C[:,k]) for k in range(3)],1);a,b=np.interp(z,h,tx),np.interp(z,h,ty)
        def R(V): x,y,zz=V[...,0],V[...,1],V[...,2];sh=[-1]+[1]*(x.ndim-1);ca,sa,cb,sb=[f(k).reshape(sh) for k in (a,b) for f in (np.cos,np.sin)];y1=cb*y+sb*zz;z1=-sb*y+cb*zz;return np.stack([ca*x+sa*z1,y1,-sa*x+ca*z1],-1)
        o=c+R(np.c_[P[:,:2],0*z]);return o if D is None else (o,R(D))
    # ---------- 코·입·앞니
    def nosemouth(s):
        nz=lambda P:smax(smin(ell(ab(P),(.040,-.925,-.262),(.062,.055,.038)),ell(P,(0,-.928,-.300),(.036,.045,.042)),.045),-ell(ab(P),(.052,-.985,-.285),(.018,.03,.009),(0,.5,0)),.01)
        v,f=mesh_sdf(nz,(-.18,-1.08,-.42),(.18,-.78,-.16),.0075);s.nv=v;s.no=add_mesh('nose',v,f,mat('코',(.70,.20,.185),.36,bump=[('noise',60,.15,.005)],coat=.35,sss=.2),parent=s.hd)
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.50,-.655),(.165,.33,.050)),-ell(P,(0,-.62,-.59),(.016,.35,.04)),.05),(-.3,-.95,-.85),(.3,-.1,-.5),.015);add_mesh('tongue',tv-JP,tf,mat('혀',(.66,.17,.17),.36,sss=.3,coat=.3),parent=s.jaw)
        tm=mat('이',(.92,.86,.74),.22,coat=.4,sss=.1);T=[]
        for x in (-.041,.041): v,f=mesh_sdf(lambda P:smax(box(P,(0,0,0),(.0375,.020,.070),.020),-(P[:,2]+.20),.01),(-.06,-.04,-.12),(.06,.04,.12),.0075);T.append((v+np.array([x,-.870+abs(x)*.05,-.582]),f))
        add_mesh('teeth',*join(T),tm,parent=s.hd)
    # ---------- 은회색 뽀글 파마: 말린 타래 하나하나가 머리카락 다발
    def perm(s,q):
        r=np.random.default_rng(12);v=s.hv;m=np.where((hairm(v)>.45)&(v[:,2]>-.52))[0];ear=np.minimum(np.linalg.norm((v[m]-[.285,.12,.72])/[1.35,1,1],axis=1),np.linalg.norm((v[m]-[-.285,.12,.72])/[1.35,1,1],axis=1));m=m[ear>.12];r.shuffle(m);C=[];I=[]
        for i in m:
            if not C or np.min(np.linalg.norm(np.array(C)-v[i],axis=1))>.150: C.append(v[i]);I.append(i)
        C=np.array(C);N=s.vn[I];n=len(C);ns=max(30,int(190*q));K=20;t=np.linspace(0,1,K);PP=[];CC=[];LK=[]
        for i in range(n):
            nn=N[i];ax=np.cross(nn,[0,0,1.])+nn*r.normal()*.45+r.normal(size=3)*.35;ax=nrm(ax);e1=nrm(nn-ax*(nn@ax));e2=np.cross(ax,e1);top=ss(.45,.8,C[i,2]);R0=r.uniform(.092,.122)*(1+.12*top);tr=r.uniform(1.25,1.7);sg=1 if r.random()<.75 else -1;c=C[i]+nn*(.050+.030*top)
            w=r.normal(size=ns)*.36;w=np.clip(w,-.95,.95);rr=R0*(1.0-.30*np.abs(w)**2+r.normal(size=ns)*.045);ph=math.pi+r.normal(size=ns)*.16;an=ph[:,None]+sg*t*2*math.pi*tr;rad=rr[:,None]*(1.05-.50*t)*(1+.03*np.sin(an*3+i))
            sh=(w*.125)[:,None]*(1-.25*t)+(.075*(t-.4))*(1 if i%2 else -1);P=c+rad[...,None]*(np.cos(an)[...,None]*e1+np.sin(an)[...,None]*e2)+sh[...,None]*ax;PP.append(P);LK+= [i]*ns;tone=r.uniform(.78,1.18);CC.append(np.clip(SV*tone*r.uniform(.72,1.3,(ns,1)),.02,.9))
        P=np.concatenate(PP);s.pP=P;s.pl=np.array(LK);s.pc=C+N*.05;s.pn=N;s.pt=np.clip(((P-s.pc[s.pl][:,None])*s.pn[s.pl][:,None]).sum(-1)/.1+.6,0,1.6)
        h=bpy.data.hair_curves.new('perm');h.add_curves([K]*len(P));a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',(np.ones((len(P),1))*np.interp(t,[0,.1,.8,1],[.7,1,.9,.2])*.0044/q**.5).astype('f').ravel());at=h.attributes.new('hc','FLOAT_COLOR','CURVE');c=np.concatenate(CC);at.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel())
        o=bpy.data.objects.new('perm',h);bpy.context.collection.objects.link(o);o.parent=s.hd;h.materials.append(hairmat());s.pcu=h;s.setc(h,P)
    def permpose(s,M,dt,T,wind):
        W=s.pc@M[:3,:3].T+M[:3,3]
        if s.hairs is None: s.hairs=Spr(260.,17.)
        x=s.hairs(W,dt);d=(x-W)@M[:3,:3];m=np.linalg.norm(d,axis=1)[:,None];d=d*np.minimum(1,.045/(m+1e-9))+.10*wind*np.sin(T*4+s.pc[:,:1]*5);s.setc(s.pcu,s.pP+(d[s.pl][:,None]*s.pt[...,None]))
    # ---------- 눈
    def eyemake(s,q):
        s.eyes=[];wm=mat('흰자',(.90,.87,.83),.12,coat=.6,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.73
        lidm=mat('눈꺼풀',(.72,.50,.40),.7,sheen=.4,bump=[('noise',38,.4,.015)]);lash=mat('속눈썹',(.006,.004,.004),.45);gl=mat('눈빛',(1,.97,.93),.3,emit=2.6)
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,s.IR,28);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/s.IR,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),28)
            for lon,lat,r in ((-.24+.10,.30,.155),(.26,-.26,.060)):                        # 눈동자에 맺힌 빛
                t=np.linspace(0,r,8);v,f=lathe([(max(1e-4,ER*1.020*math.sin(k)),ER*1.020*math.cos(k)) for k in t],28);M=np.array((Matrix.Rotation(lon,3,'Z')@Matrix.Rotation(-lat,3,'X')).to_3x3());v=np.c_[v[:,0],-v[:,2],v[:,1]]@M.T;add_mesh('glint',v,f,gl,parent=e)
            eu,el=s.edges(-.30,-.55,0,0,sd);uf=s.lid();lu=add_mesh('lidU',s.lidv(1,eu),uf[0],lidm,parent=e);ll=add_mesh('lidL',s.lidv(-1,el),uf[1],lidm,parent=e)
            LP=s.lashP(eu,sd);lc=[s.hair('lash',p,r,lash,e) for p,r in LP];s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q),lc))
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=.35;b.inputs['Specular IOR Level'].default_value=.3;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0])
        e[0].position=.0;e[0].color=(.003,.002,.002,1);e[1].position=.58;e[1].color=(.003,.002,.002,1)
        for p,co in ((.64,(.055,.018,.006,1)),(.82,(.190,.065,.016,1)),(.93,(.070,.022,.008,1)),(.98,(.010,.005,.004,1)),(1.,(.02,.013,.01,1))): x=e.new(p);x.color=co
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
        """위·아래 눈꺼풀 끝 위도. 바깥 눈꼬리가 올라간 아몬드꼴, 감으면 반드시 만난다. cu>0 눈웃음(∩), tilt>0 슬픔(바깥이 처짐)"""
        u=np.linspace(-1,1,s.NU);o=u*sd;U=.45-(lu+.30)*(.915 if lu>-.30 else .36);Lw=-.60+(ll+.55)*.34;g=np.clip(1-np.abs(u-.04*sd)**2.6/.70,0,1)**.62
        mid=-.08+.02*o-.05*np.clip(o,0,1)**2;arc=cu*(.62*(1-u*u)-.20);t=-tilt*o*(.22 if tilt>0 else .30);el=mid+(Lw-mid)*g+arc*.8+t*.5;eu=mid+(U-mid)*g+arc+t*(1+.0*g)+.05*g*(1-o*1.3);return np.maximum(eu,el+.012),el
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO;top=1.45*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (ER*1.085,ER*1.030):
            R_=R-(ER*.03)*(w>.97)*(R>ER*1.05)+(ER*.022*np.exp(-((w-.80)/.07)**2)*(-1) if k>0 and R>ER*1.05 else 0);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lashP(s,eu,sd):
        """아이라인 1줄 + 굽은 속눈썹 9올. 눈꺼풀 끝을 따라다닌다"""
        ul=np.linspace(-1,1,s.NU);sp=lambda la,lo,R:np.stack([R*np.cos(la)*np.sin(lo),-R*np.cos(la)*np.cos(lo),R*np.sin(la)],-1)
        o=np.linspace(-.84,.93,40);u=o*sd;la=np.interp(u,ul,eu);wing=np.clip((o-.72)/.21,0,1);ln=sp(la+.012+.13*wing**2,u*s.LO*(1+.05*wing),ER*(1.085+.05*wing));r1=np.interp(o,[-.84,-.6,0,.6,.82,.93],[.002,.007,.0125,.0165,.013,.002]);K=8;t=np.linspace(0,1,K)[:,None];L=[]
        for i,oo in enumerate(np.linspace(.30,.88,5)):
            uu=oo*sd;la=float(np.interp(uu,ul,eu));p=sp(la+.01,uu*s.LO,ER*1.085);up=np.array([sd*(.35+.75*oo),-.62+.25*oo,.10]);up/=np.linalg.norm(up);le=.040+.022*oo;L.append(p+up*le*t*(1-.28*t)+np.array([sd*.030,.0,.085])*t**2*(.6+.5*oo))
        return (ln[None],r1),(np.array(L),np.linspace(.0085,.0012,K))
    def lidfur(s,e,sd,q):
        out=[];eds=s.edges(.75,-.55,0,0,sd);F=s.lid()
        for k,ed in ((1,eds[0]),(-1,eds[1])):
            v=s.lidv(k,ed);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)]);f=f[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            c0=np.array([.80,.63,.52]) if k>0 else np.array([.82,.68,.57]);fr=Fur('lid',v,tr,int(5200*q),lambda P:.030+0*P[:,0],lambda P,c0=c0:c0+0*P,lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0030/q**.5,seed=60+k+sd,lie=.78,clump=.2)
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,ed);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k;out.append(fr)
        return out
    def lidfurpose(s,fr,ed):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.085;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    # ---------- 저고리
    def silk(s,n,c,rough=.62): return mat(n,c,rough,sheen=.45,spec=.28,bump=[('noise',5,.20,.03),('noise',230,.22,.0026)])
    def addb(s,name,v,f,m,smooth=True): o=add_mesh(name,np.asarray(v,float),f,m,smooth,parent=s.b);s.brs.append((o,np.asarray(v,float)));return o
    def body(s,q):
        s.brs=[];s.gm=s.silk('저고리',GR,.64);s.cm=s.silk('동정',CRM,.55);s.rb=s.silk('고름',RIB,.55);s.git=s.silk('깃',(.006,.066,.040),.62);na,nz=280,150;A=np.linspace(0,2*np.pi,na,endpoint=False);u=np.linspace(0,1,nz)[:,None];z0=neckz(A);Z=z0+(-2.50-z0)*u;v=torso(A,Z,0.,True);rim=[]
        for dz,k in ((-.012,.985),(-.012,.955),(.03,.94),(.14,.92)): b=v[-1].copy();b[:,:2]*=k;b[:,2]+=dz;rim.append(b)
        v=np.concatenate([v,np.array(rim)]);n=len(v);s.addb('torso',v.reshape(-1,3),[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(n-1) for j in range(na)],s.gm)
        # 목
        nk=lambda P:smin(ell(P,(0,.06,-1.20),(.34,.35,.42)),ell(P,(0,.05,-.80),(.31,.31,.35)),.12);v,f=mesh_sdf(nk,(-.5,-.5,-1.75),(.5,.6,-.4),.028);add_mesh('neckm',v,f,mat('목피부',(.55,.42,.34),.8),parent=s.b);s.nf=Fur('nfur',v,f,int(16000*q),lambda P:.095+0*P[:,0],lambda P:WH*.96+0*P,lambda P:np.array([0,-.1,-1.])+0*P,s.b,mask=lambda P:ss(.35,.15,P[:,1])*ss(-1.72,-1.6,P[:,2]),rad=.0036/q**.5,seed=51,lie=.75,clump=.4)
        # 깃·동정: 목둘레 선을 따라 도는 띠. 왼 자락(화면 오른쪽)이 위로 덮는다
        def loop(side,ext,n=150):
            """side 1 화면 오른쪽(왼 자락) 길: 앞 만나는 점 → 어깨 → 뒤 가운데"""
            a=np.linspace(0,np.pi,n)**1.0*side;Aa=-np.pi/2+VX/.55+a;p=torso(Aa,neckz(Aa))
            if ext>0: d=nrm(p[0]-p[9]);k=np.linspace(ext,0,40)[:-1,None];p=np.r_[proj(p[0]+d*k),p]
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.linspace(0,L[-1],n);p=np.stack([np.interp(t,L,p[:,i]) for i in range(3)],1)
            for _ in range(8): p[1:-1]=.25*p[:-2]+.5*p[1:-1]+.25*p[2:]
            return p,t
        def band(p,side,w0,w1,out,m,name,rnd=0.):
            T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];e=proj(p,.05)-proj(p,0.);N=e/np.linalg.norm(e,axis=1)[:,None];S=np.cross(T,N)*-side;S/=np.linalg.norm(S,axis=1)[:,None];n=len(p);w=np.linspace(0,1,9);W=w0+(w1-w0)*w;wd=np.ones(n)
            if rnd: k=np.arange(n)*np.linalg.norm(p[1]-p[0]);wd=np.sqrt(np.clip(1-(1-np.clip(k/rnd,0,1))**2,.02,1))
            g=p[:,None]+S[:,None]*(W[None]*wd[:,None])[...,None];up=(p[:,2]>-1.12)[:,None]*0;h=out*np.array([.2,.85,1,1,1,1,1,.85,.2]);g=proj(g,0*g[...,0]+h[None]+up);k=9;f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n-1) for j in range(k-1)]
            s.addb(name,g.reshape(-1,3),f if side<0 else [x[::-1] for x in f],m)
        pr,_=loop(-1,.06);pl,_=loop(1,.40);band(pr,-1,-.004,.115,.020,s.git,'gitR');band(pl,1,-.004,.120,.036,s.git,'gitL',.05);band(pr[1:],-1,-.022,.046,.034,s.cm,'dongR');band(pl[23:],1,-.022,.048,.050,s.cm,'dongL')
        # 앞여밈선
        e0=pl[0];zz=np.linspace(e0[2]-.06,-2.505,70);x=np.full(70,e0[0]-.03)+.0*zz;c=np.stack([x,0*zz-.5,zz],1);c=s.frontp(c[:,0],zz,.014);s.addb('open',*tube(c,np.full(70,.010),8),s.git)
        # 고름(고 하나 + 두 가닥)
        B=s.frontp(np.array([-.135]),np.array([-1.86]),.075)[0];s.B=B;T=[]
        t=np.linspace(0,1,70);an=t*2*np.pi;lx=.39*(.5-.5*np.cos(an))**.8;dr=np.array([.93,0,-.36]);c=B[None]+np.array([.02,-.030,0])+lx[:,None]*dr;c[:,1]+=-.052*np.sin(an)*(.25+lx/.39)+.07*lx;T_=np.gradient(c,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];S=np.array([.36,.10,.93])+0*c;S-=T_*(S*T_).sum(1)[:,None];S/=np.linalg.norm(S,axis=1)[:,None];s.addb('go',*ribbon(c,S,np.cross(T_,S),.082*(.50+.50*ss(0,.16,lx)),.008),s.rb)
        kv,kf=mesh_sdf(lambda P:ell(P,(0,0,0),(.060,.050,.066))+.006*np.sin(P[:,0]*90),(-.09,)*3,(.09,)*3,.009);s.addb('knot',kv+B+np.array([0,-.03,0]),kf,s.rb)
        s.tails=[]
        for x1,ln,off,ph in ((-.115,1.12,.030,0.),(.075,.92,.044,1.4)):
            n=90;t=np.linspace(0,1,n);zz=B[2]-.03-ln*t;x=B[0]+x1*t**.6+.018*np.sin(t*5+ph);c=s.frontp(x,zz,off+.012*np.sin(t*7+ph));S=np.array([1.,0,0])+0*c;S[:,1]=.25*np.sin(t*4+ph);T_=np.gradient(c,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];S-=T_*(S*T_).sum(1)[:,None];S/=np.linalg.norm(S,axis=1)[:,None];v,f=ribbon(c,S,np.cross(S,T_),.066*np.interp(t,[0,.12,1],[.5,1,1.08]),.007);o=add_mesh('tail',v,f,s.rb,parent=s.b);s.tails.append((o,v,np.repeat(t,16)))
        # 치마
        ma=s.silk('치마',WINE,.64);na,nz=340,110;A=np.linspace(0,2*np.pi,na,endpoint=False);Z=np.linspace(-2.2,-4.86,nz)[:,None]*np.ones(na);v=skirt(A,Z);rim=[]
        for dz,k in ((-.012,.99),(-.006,.965),(.10,.955),(.6,.90)): b=v[-1].copy();b[:,:2]*=k;b[:,2]+=dz;rim.append(b)
        v=np.concatenate([v,np.array(rim)]);n=len(v);s.sv=v.reshape(-1,3);s.sk=add_mesh('chima',s.sv,[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(n-1) for j in range(na)],ma,parent=s.root)
    def frontp(s,x,z,out):
        """앞에서 본 (x,z) → 저고리와 치마 중 더 앞선 겉면"""
        x,z=np.asarray(x,float),np.asarray(z,float)
        def sol(f,rx):
            a=-np.pi/2+x/rx
            for _ in range(14): a=a+(x-f(a)[:,0])/rx
            return f(a)
        zt=np.maximum(z,-2.50);p=sol(lambda a:torso(a,zt,out),tg(_rx,zt));zs=np.minimum(z,-2.25);k=sol(lambda a:skirt(a,zs,out+.02),np.interp(-zs,-_sz,_sx));y=np.where(z<-2.50,k[:,1],p[:,1]);b=ss(-2.42,-2.72,z);y=np.where(z>-2.42,p[:,1],np.where(z<-2.72,k[:,1],np.minimum(p[:,1]*(1-b)+k[:,1]*b,k[:,1])));return np.stack([x,y,z],1)
    # ---------- 팔: 배래가 둥근 소매 + 크림색 끝동
    L1,L2=.80,.80
    def armv(s,sd,hand,pole):
        sh=np.array([sd*.545,.045,-1.475]);d=hand-sh;L=np.linalg.norm(d);mx=(s.L1+s.L2)*1.03
        if L>mx: hand=sh+d*mx/L;d=hand-sh;L=mx
        k=max(1,L/(s.L1+s.L2));l1,l2=s.L1*k,s.L2*k;mn=.50
        if L<mn: d=d*mn/max(L,1e-3);hand=sh+d;L=mn
        t=d/L;A=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-A*A));pole=np.array(pole,float);pole=pole-t*(pole@t);pole/=np.linalg.norm(pole)+1e-6;el=sh+t*A+pole*hh;bend=hh/s.L1
        n=110;st=sh+np.array([-sd*.26,.0,.05]);kk=np.array([st,sh,el,hand]);cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(kk,axis=0),axis=1))];tt=np.linspace(0,cu[-1],n);c=np.stack([np.interp(tt,cu,kk[:,i]) for i in range(3)],1)
        for it in range(110): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
        g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];tt=np.linspace(0,g[-1],n);c=np.stack([np.interp(tt,g,c[:,i]) for i in range(3)],1);u=(tt-cu[1])/(g[-1]-cu[1]);seg=52;a=np.linspace(0,2*np.pi,seg,endpoint=False)
        R=np.interp(u,[-.3,-.05,.12,.45,.75,1],[.10,.215,.235,.225,.215,.185])[:,None]*np.ones(seg);U=u[:,None];on=ss(.02,.12,U)*ss(1.,.93,U);eb=np.exp(-((U-.52)/.17)**2);R+=on*(.012*np.sin(a*2+U*9+sd)+.010*np.sin(a*3-U*17+2+1.5*np.sin(U*7)))+(.004+.030*bend)*eb*np.sin(U*62+1.6*np.sin(a+1));R[0]*=.2
        v,f=tube(c,R,seg);w=v.reshape(n,seg,3)-c[:,None];dz=np.clip(-w[...,2]/(np.linalg.norm(w,axis=2)+1e-9),0,1);fd=c[-1]-c[-6];fd/=np.linalg.norm(fd);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];hz=1-np.abs(T[:,2])[:,None]**2;ba=(.055+.135*hz)*np.exp(-((U-.66)/.24)**2)*ss(.92,.70,U)*ss(.1,.4,U)
        v=(c[:,None]+w+np.array([0,0,-1.])*(ba*dz**1.3)[...,None]).reshape(-1,3);s._w=(c[-1],fd);return v,f
    def cuffv(s,sd,w):
        p,t=w;l=np.array([-.20,-.195,-.17,-.10,-.03,.02,.035,.035,.0,-.08]);r=np.array([.190,.212,.219,.213,.206,.203,.196,.180,.170,.160]);c=p+t*l[:,None];a=np.linspace(0,2*np.pi,72,endpoint=False);R=r[:,None]*(1+.018*np.sin(a*2+1)+.01*np.sin(a*5+sd));u=np.cross(t,[0,1,.01]);u/=np.linalg.norm(u);w_=np.cross(t,u);v=(c[:,None]+R[...,None]*(np.cos(a)[None,:,None]*u+np.sin(a)[None,:,None]*w_)).reshape(-1,3);n=len(l)
        return v,[(i*72+j,i*72+(j+1)%72,(i+1)*72+(j+1)%72,(i+1)*72+j) for i in range(n-1) for j in range(72)]
    # ---------- 손 (손가락 셋 + 엄지, 손바닥 = +y)
    PS=1.12
    def fingw(s,P,sd):
        i=np.clip(np.round(P[:,0]*sd/.096+1),0,2).astype(int);th=(-sd*P[:,0]>.155)|((-sd*P[:,0]>.115)&(P[:,2]>-.20));m=1.-th;return i,ss(-.205,-.265,P[:,2])*m,ss(-.345,-.405,P[:,2])*m
    def curl(s,P,fw,c,D=None):
        i,w1,w2=fw;c=np.asarray(c,float)[i];o=P.copy();y=o[:,1];z=o[:,2];a=c*1.45*w2;k,n=np.cos(a),np.sin(a);z1=z+.375;y,z=k*y-n*z1,-.375+n*y+k*z1;b=c*1.35*w1;k,n=np.cos(b),np.sin(b);z1=z+.235;o[:,1]=k*y-n*z1;o[:,2]=-.235+n*y+k*z1
        if D is None: return o
        k,n=np.cos(a+b)[:,None],np.sin(a+b)[:,None];E=D.copy();E[...,1]=k*D[...,1]-n*D[...,2];E[...,2]=n*D[...,1]+k*D[...,2];return o,E
    def armsmake(s,q):
        s.arms=[]
        for sd in (-1,1):
            v,f=s.armv(sd,np.array([sd*.9,-.1,-2.7]),(sd,.5,-.6));a=add_mesh('arm',v,f,s.gm,parent=s.b);cv,cf=s.cuffv(sd,s._w);cu=add_mesh('cuff',cv,cf,s.cm,parent=s.b);h=empty('hand',(0,0,0),s.b);h.scale=(s.PS,)*3
            FN=[((.092,-.005,-.215),(.106,-.005,-.365),(.108,.010,-.470)),((.0,-.012,-.225),(.0,-.012,-.395),(.0,.008,-.510)),((-.092,-.005,-.215),(-.106,-.005,-.365),(-.108,.010,-.460))];TH=((-sd*.090,.02,-.09),(-sd*.190,.040,-.195),(-sd*.205,.060,-.290))
            def cap(P,p,r0,r1):
                d=1e9*np.ones(len(P));p=[np.array(x) for x in p];rr=[r0,(r0+r1)/2+.004,r1]
                for i in range(2): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),.012)
                return d
            def pw(P): d=smin(ell(P,(0,0,-.150),(.158,.098,.165)),ell(P,(0,0,-.0),(.115,.095,.16)),.06);d=smin(d,np.minimum.reduce([cap(P,p,.052,.046) for p in FN]),.022);return smin(d,cap(P,TH,.060,.047),.04)
            v2,f2=mesh_sdf(pw,(-.30,-.17,-.62),(.30,.18,.16),.0115)
            def pad(P): return (P[:,1]>.0)*np.maximum.reduce([ss(.095,.065,np.hypot(P[:,0]/1.15,P[:,2]+.155))]+[ss(.034,.022,np.hypot(P[:,0]-p[2][0],(P[:,2]-p[2][2]-.012)/1.25)) for p in FN]+[ss(.036,.024,np.hypot(P[:,0]-TH[2][0],P[:,2]-TH[2][2]-.012))])
            pc=lambda P,pad=pad:(lambda c:c+(np.array([.80,.36,.30])-c)*(.85*pad(P))[:,None])(WH*(1+.05*noise(P,8,3))[:,None]);po=add_mesh('paw',v2,f2,mat('손',rough=.55,attr='Col',spec=.3,sss=.15),col=pc(v2)*.95,parent=h)
            fr=Fur('pfur',v2,f2,int(17000*q),lambda P:.034+0*P[:,0],pc,lambda P:np.array([0,.0,-1.])+0*P,h,mask=lambda P,pad=pad:(1-pad(P))*ss(.08,.03,P[:,2]),rad=.0028/q**.5,seed=20+sd,lie=.84);fr.fw=s.fingw(fr.P,sd);s.arms.append((a,cu,h,fr,sd,po,v2,s.fingw(v2,sd)))
    # ---------- 버선·옥색 고무신
    def legsmake(s):
        s.legs=[];so=mat('버선',(.84,.80,.74),.8,sheen=.3,bump=[('noise',160,.25,.003)]);ru=mat('고무신',(.33,.60,.50),.30,coat=.45,sss=.08,spec=.5);li=mat('신테',(.80,.80,.72),.5);sl=mat('신바닥',(.30,.36,.32),.7)
        def out(P): y=P[:,1];w=np.interp(y,[-.62,-.45,-.25,.0,.22,.34],[.05,.17,.205,.175,.165,.10]);return y,w
        def shoe(P,k=0.):
            up=.13*ss(-.36,-.66,P[:,1])**1.4;Z=P[:,2]-up;q=np.c_[P[:,:2],Z];d=smin(ell(q,(0,-.27,-5.075),(.212,.36,.130)),ell(q,(0,.08,-5.055),(.185,.27,.150)),.12);d=smin(d,ell(q,(0,-.56,-5.055),(.050,.11,.045)),.10);return smax(d-k,-(Z+FT-.004),.02)
        op=lambda P:ell(P,(0,.06,-4.92),(.150,.285,.115))
        sh=lambda P:smax(np.maximum(shoe(P),-shoe(P,-.022)),-op(P),.012)
        sock=lambda P:smin(smin(ell(P,(0,-.10,-5.06),(.165,.32,.125)),ell(P,(0,.10,-5.0),(.150,.20,.16)),.08),np.maximum(np.hypot(P[:,0]/.135,(P[:,1]-.12)/.15)*.14-.14,np.maximum(P[:,2]+4.3,-P[:,2]-5.0)),.09)
        for sd in (-1,1):
            lp=empty('lp',(0,0,0),s.root);bt=empty('shoe',(sd*.33,-.28,0),lp);bt.rotation_euler=(0,0,sd*.16);v,f=mesh_sdf(sh,(-.30,-.78,-5.24),(.30,.42,-4.80),.0135);add_mesh('gomu',v,f,ru,parent=bt);v,f=mesh_sdf(lambda P:np.maximum(shoe(P,.006),P[:,2]-.13*ss(-.36,-.66,P[:,1])**1.4+5.165),(-.30,-.78,-5.24),(.30,.42,-5.0),.0135);add_mesh('sole',v,f,sl,parent=bt);v,f=mesh_sdf(sock,(-.3,-.5,-5.2),(.3,.4,-4.25),.02);add_mesh('sock',v,f,so,parent=bt)
            a=np.linspace(0,2*np.pi,80);r=[]
            for t in a:
                x,y=.150*math.cos(t),.06+.285*math.sin(t);z=np.linspace(-5.10,-4.80,120);d=np.maximum(shoe(np.c_[np.full(120,x*.985),np.full(120,y*.985+.001),z]),0*z-9);i=int(np.argmax(d>0));r.append((x*.985,y*.985,z[i]-.004))
            r=np.array(r);r[:,2]=np.convolve(np.r_[r[-6:-1,2],r[:,2],r[1:6,2]],np.ones(11)/11,'valid');add_mesh('rim',*tube(r,np.full(80,.014),8,False),li,parent=bt);s.legs.append(lp)
    # ---------- 만화 효과
    def fxmake(s):
        wa=mat('물',(.42,.74,.97),.06,trans=.20,coat=1,emit=.14);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.80,.02,.015),.3,coat=.6,emit=.12);drop=lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10);dv=mesh_sdf(drop,(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011);s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.b) for _ in range(6)],'heart':[add_mesh('hrt',*hv,re,parent=s.b) for _ in range(6)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.034*np.sin(np.linspace(.35,2.8,16)),12))
        s.fxo['vein']=[add_mesh('vein',*join(vs),an,parent=s.b)]
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for e in fx or ():
            try: k,par,x,y,z,sc,rz=e
            except Exception: continue
            if k not in use: continue
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            if par=='h' and k=='tear':
                if abs(x)<.55: x=x*.86;z=z*.80-.13;y=float(s.surf(np.array([x]),np.array([max(z,-.75)]))[0])-.095
                else: x=x*.80;z=z*.9-.02;y=float(s.surf(np.array([x]),np.array([max(z,-.7)]))[0])-.11
                sc*=.85
            elif par=='h' and k=='vein': x,z=x*.56,z*.50;y=float(s.surf(np.array([x]),np.array([z]))[0])-.17;sc*=.80
            elif k=='heart': x,z,sc=x*.85,z-.05,sc*.9
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.b;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    # ---------- 손 좌표 (act.py 옛 좌표 → 할머니 몸)
    HM=([-3.4,-3.1,-2.75,-2.5,-2.25,-2.0,-1.75,-1.5,-1.28,-1.0,-.90,-.54,-.12,.33,1.0],[-3.55,-3.32,-2.75,-2.42,-2.18,-1.96,-1.72,-1.42,-1.14,-.84,-.74,-.44,.02,.36,.9]);REST=np.array([.96,-.16,-2.80])
    # (act 좌표, 폭, 내 몸 좌표 목표, 팔꿈치 방향, 손가락(검·중·약), 손바닥 방향, 손끝 방향, 손끝 세기) — 오른쪽/왼쪽 대칭(+x 기준)
    SP=[((1.18,-1.38,-1.66),(.30,.20,.20),(1.02,-.72,-1.62),(.7,.5,-1.),(.0,.05,.10),(-.1,-.78,.62),(.62,-.45,.62),.75),      # 설명: 손바닥 위·앞
        ((1.55,-1.12,-.72),(.40,.25,.30),(1.12,-.50,-.78),(.9,.2,-1.),(0,0,0),(-.1,-1,.05),(.18,-.1,1.),.85),                      # 인사
        ((1.62,-.62,-.12),(.40,.30,.35),(1.10,-.25,-.12),(1.,.2,.1),(0,0,0),(-.1,-1,.0),(.25,.0,1.),.5),                          # 만세
        ((.72,-1.62,-1.42),(.32,.12,.14),(.76,-.98,-1.32),(.75,.45,-1.),(0,0,0),(-.1,-1,.05),(.08,-.15,1.),.9),                   # 손사래
        ((.98,-1.82,-.98),(.22,.12,.18),(.60,-1.08,-1.20),(1.,.35,-.9),(.06,.06,.06),(-1.,.35,.0),(-.10,-.15,1.),.85),               # 귓속말
        ((.80,-1.30,-.90),(.14,.14,.14),(.90,-.56,-.52),(1.4,.1,-.5),(.15,.15,.15),(-.75,.65,0),(-.35,-.10,.95),.6),               # 관자놀이
        ((.80,-1.42,-1.52),(.12,.12,.14),(.66,-.86,-.84),(1.1,.3,-.7),(.62,.65,.70),(-.45,.9,0),(-.45,.05,.9),.7),                    # 눈물 훔치기
        ((1.12,-1.20,-1.95),(.10,.14,.18),(.80,-.12,-2.28),(1.5,.70,-.1),(.45,.5,.55),(-.2,.6,-.8),(-.75,-.45,-.35),.75),           # 허리에 손
        ((.42,-1.62,.28),(.18,.18,.28),(.50,-1.02,.06),(1.5,-.55,-.45),(.05,.05,.05),(0,1,-.1),(-.72,.10,.62),.85),                    # 이마 탁
        ((1.95,-1.15,-.95),(.26,.18,.24),(1.42,-.62,-1.02),(.5,.35,-1.),(0,1.05,1.1),(-.2,-.6,-.8),(.90,-.10,.42),.8),              # 가리키기
        ((.99,-1.15,-.90),(.13,.12,.16),(1.24,-.42,-.86),(1.,.3,-.9),(.30,.30,.30),(-.9,-.30,0),(-.12,.05,1.),.85),               # 전화·귀 기울이기
        ((.24,-1.62,-1.78),(.34,.10,.13),(.20,-.96,-2.20),(1.,.3,-.8),(.30,.30,.30),(-.25,.85,.45),(-.40,-.35,.75),.7),              # 휴대폰 보기·돈 세기
        ((1.42,-1.22,-1.72),(.22,.18,.22),(1.20,-.62,-1.66),(.6,.5,-1.),(0,.03,.05),(.0,-.75,.65),(.75,-.40,.50),.8),               # 으쓱
        ((1.02,-1.52,-1.42),(.13,.08,.15),(.98,-.80,-1.20),(.9,.35,-1.),(.0,.0,.0),(-.15,-1,.05),(.05,-.08,1.),.9),                  # 윙크할 때 손
        ((.52,-1.66,-1.36),(.12,.045,.06),(.62,-.92,-1.66),(.9,.4,-.9),(.05,.05,.05),(-.35,.9,.1),(-.35,-.2,.9),.7),                  # 수군수군 받치는 손
        ((1.22,-.12,-2.12),(.25,.22,.16),(.50,.66,-2.32),(1.4,.10,-.2),(.25,.25,.25),(-.2,-1,.0),(-.75,.1,-.45),.7),                    # 허리 뒤 짚기
        ((.62,-1.78,-1.36),(.16,.10,.22),(.60,-1.06,-1.30),(.8,.35,-1.),(0,1.05,1.1),(-.95,-.25,.1),(-.05,-.30,1.),.85),            # 삿대질
        ((.36,-1.64,-1.30),(.13,.10,.14),(.27,-.92,-1.02),(.9,.5,-.8),(.10,.85,.95),(-.2,.9,.2),(-.25,.1,1.),.6),                  # 턱 괴기
        ((.42,-1.95,-.90),(.16,.14,.18),(.16,-1.17,-.72),(1.1,.3,-.8),(.08,.08,.08),(-.1,1,0),(-.55,.05,.85),.7),                   # 하품 가리기
        ((1.18,-1.35,-1.28),(.18,.15,.16),(.78,-.60,-.86),(1.2,.3,-.8),(.05,.05,.05),(-.65,-.75,0),(-.02,-.10,1.),.8)]              # 충격(볼 옆)
    def hand(s,h,sd,cv,hx,hz,bend):
        """act 손 좌표 하나 → 목표·팔꿈치·손가락·손바닥·손끝 방향"""
        a=np.array(h,float)*[sd,1,1];x,y,z=a;R=np.array([1.22,-.42,-2.42]);w=math.exp(-(((x-1.22)/.50)**2+((y+.42)/.70)**2+((z+2.42)/.50)**2)**1.4)
        o=np.array([x*.80 if x>0 else x*.72,y*.56-.03-.10*float(ss(-1.5,-1.2,z)),float(np.interp(z,*s.HM))]);o=o*(1-w)+(s.REST+np.array([(x-1.22)*.8,(y+.42)*.95,(z+2.42)*.9]))*w
        out=float(ss(.85,1.15,x)*ss(-2.15,-1.75,z));pole=np.array([.95,.50,-.65]);cu=np.full(3,cv)*np.array([.85,1.,1.1])
        cr=float(ss(.10,-.05,x))*(1-w)
        palm=nrm(np.array([-.10,1,0])*(1-w)*(1-out)+np.array([-.85,.55,0])*w+np.array([-.45,-1,.15])*out*(1-w));fd=np.array([-.55,-.10,.05+.2*cr]);fk=.45*(1-w)*(1-out)*float(ss(-1.2,-1.6,z))
        kn=float(ss(-2.70,-2.95,z));fk*=(1-kn);palm=nrm(palm*(1-kn)+kn*np.array([-.1,.6,-.8]))
        ck=math.exp(-((y+1.48)/.07)**4-((z+1.72)/.09)**4)*float(ss(.75,.6,abs(x)))          # 박수: 손바닥 마주
        if ck>.01: o=o*(1-ck)+ck*np.array([.105+(x-.17)*.62,-.98,-1.70]);pole=pole*(1-ck)+ck*np.array([.75,.35,-1.]);cu=cu*(1-ck);palm=nrm(palm*(1-ck)+ck*np.array([-1.,.05,0]));fd=fd*(1-ck)+ck*np.array([-.08,-.45,.9]);fk=fk*(1-ck)+.9*ck
        for c,wd,t,pl,cr3,pa,fg,g in s.SP:
            k=math.exp(-(((x-c[0])/wd[0])**2+((y-c[1])/wd[1])**2+((z-c[2])/wd[2])**2)**1.5)
            if k<.003: continue
            m=np.array([.45,.50,.75]);tt=np.array(t)+(a-np.array(c))*m;o=o*(1-k)+tt*k;pole=pole*(1-k)+np.array(pl)*k;cc=np.array(cr3,float);cc=cc if max(cr3)>.4 else np.maximum(cc,min(1,max(0,cv-.25)*1.33));cu=cu*(1-k)+cc*k;palm=nrm(palm*(1-k)+np.array(pa)*k);fd=fd*(1-k)+np.array(fg)*k;fk=fk*(1-k)+g*k
        if kn>.01:                                          # 무릎: 치마 앞자락 위, 굽힌 몸 기준으로 되돌림
            wx=np.array([x*.74,-1.16-.10*bend,-3.24+(z+3.0)*.8]);r=wx-np.array([0,.05,HIP]);c_,s_=math.cos(bend),math.sin(bend);tb=np.array([r[0],c_*r[1]+s_*r[2],-s_*r[1]+c_*r[2]])+np.array([0,.05,HIP]);o=o*(1-kn)+kn*tb;pole=pole*(1-kn)+kn*np.array([1.3,.2,.3]);w=w*(1-kn)
        o=o*[sd,1,1];o1=o;near=float(ss(1.35,.9,abs(o[0])));o=body_push(o,np.array([hx*.7,-.02,-.22+hz]),np.array([.70,.86,.92]));o=body_push(o,np.array([0,.0,-2.1]),np.array([.80,.74,1.1]));o=o1+(o-o1)*(1-w)*(1-kn)
        return o,pole*[sd,1,1],cu,palm*[sd,1,1],nrm(fd)*[sd,1,1],fk,w
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0)),curl=(.25,.25)),**{k:v for k,v in q.items() if v is not None}}
        cv=q['curl'];cv=(cv,cv) if np.isscalar(cv) else cv;cv=[.25 if c is None else float(c) for c in cv]
        k=1+q['sq'];s.root.location=(q['x'],0,q['z']*.85-FT*(1-k));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,0,q['twist'])
        RH=(-1.22,-.42,-2.42);lo=min([h[2] for h in q['hands'] if h is not None]+[0]);bend=.045+.66*float(ss(-2.55,-3.0,lo));s.up.rotation_euler=(bend,q['lean'],0)
        for lp,(rx,lz) in zip(s.legs,q['leg']): lp.matrix_basis=Matrix.Translation((0,.05,-2.9+lz*.8))@Matrix.Rotation(rx*.62,4,'X')@Matrix.Translation((0,-.05,2.9))
        s.fxpose(q['fx']);hz=q['hz']*.9;s.neck.location=(q['hx'],.05,NKZ+hz);s.neck.rotation_euler=(q['pitch']-bend*.60,q['roll'],q['yaw']);s.jaw.rotation_euler=(jv(q['jaw']),0,0)
        setv(s.head,face(s.hv,q,s.hw));setv(s.no,face(s.nv,q,0*s.nv[:,0]));qb={**q,'tilt':tuple(t*(1.7 if t<0 else 1.25) for t in q['tilt'])};s.setc(s.bc,s.bP+(face(s.bw,qb,0*s.bw[:,0])-s.bw).reshape(s.bP.shape));s.setc(s.wc,s.wP+(face(s.ww,q,0*s.ww[:,0])-s.ww).reshape(s.wP.shape))
        for i,(e,gz,ir,lu,ll,sd,lf,lc) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1))
            eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));s.lidfurpose(lf[0],eu);s.lidfurpose(lf[1],el);[s.setc(c,p) for c,(p,_) in zip(lc,s.lashP(eu,sd))]
        b=1+.018*q['breath']
        for o,v0 in s.brs: v=v0.copy();m=ss(-2.5,-2.0,v[:,2])*ss(-1.1,-1.5,v[:,2]);v[:,0]*=1+(b-1)*m;v[:,1]*=1+(b-1)*1.8*m;setv(o,v)
        H=[s.hand((sd*1.22,-.42,-2.42) if h is None else h,sd,c,q['hx'],hz,bend) for h,sd,c in zip(q['hands'],(-1,1),cv)];d=H[1][0]-H[0][0];n=np.linalg.norm(d);ov=.30
        if n<ov: e_=d/(n+1e-6)+np.array([.3,.55,.25]);e_/=np.linalg.norm(e_);H=[(H[0][0]-e_*(ov-n)/2,)+H[0][1:],(H[1][0]+e_*(ov-n)/2,)+H[1][1:]]
        for i,(a,cu,h,fr,sd,po,pv,pw) in enumerate(s.arms):
            hd,pole,fc,palm,fd,fk,w=H[i];sm=s.hc[i](np.r_[hd,nrm(pole),fc],dt);hd,pole,fc=sm[:3],sm[3:6],np.clip(sm[6:9],0,1.15);v,_=s.armv(sd,hd,pole);setv(a,v);c,_=s.cuffv(sd,s._w);setv(cu,c);setv(po,s.curl(pv,pw,fc));fr.now=s.curl(fr.P,fr.fw,fc,fr.D);p,t=s._w
            f_=nrm(t*(1-fk)+fd*fk);co=float(np.clip(f_@t,-1,1));lim=math.cos(1.15)
            if co<lim: e_=nrm(f_-t*co);f_=t*lim+e_*math.sin(1.15)
            z=-Vector(f_);y=Vector(palm);y=y-z*y.dot(z);y=(y+Vector((-sd*.02,.02,.0))).normalized();x=y.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed()@Euler([r*.7 for r in q['hrot'][i]]).to_matrix();Q=M.to_quaternion();Q0=s.hq[i];Q=Q if Q0 is None else Q0.slerp(Q if Q0.dot(Q)>=0 else -Q,1-math.exp(-20*dt));s.hq[i]=Q.copy();M=Q.to_matrix();h.matrix_basis=Matrix.Translation(Vector(p+t*.015)-M.col[2]*.045)@M.to_4x4()@Matrix.Scale(s.PS,4)
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);MR=W(s.root)
        # 치마: 골반을 늦게 따라오는 단 + 다리가 미는 앞자락 + 허리 굽힘
        hp=(MR@np.array([0,0,-3.,1]))[:3];lag=(s.sway(hp,dt)-hp)@MR[:3,:3];lag=np.clip(lag,-.35,.35);tl=float(np.clip(s.tw(np.array([q['twist']]),dt)[0]-q['twist'],-.5,.5));v=s.sv.copy();u=np.clip((-2.45-v[:,2])/2.4,0,1.1);wv=q['wind']*1.1*np.sin(T*2.3+np.arctan2(v[:,1],v[:,0])*2+v[:,2])
        an=tl*u**1.5;c,n=np.cos(an),np.sin(an);x,y=v[:,0].copy(),v[:,1].copy();v[:,0]=c*x-n*y;v[:,1]=n*x+c*y;v[:,0]+=lag[0]*u**1.6*1.1+wv*u*np.sign(v[:,0])*.6;v[:,1]+=lag[1]*u**1.6*1.1;v[:,2]+=lag[2]*.25*u**2
        for sd,(rx,lz) in zip((-1,1),q['leg']): dy=math.sin(rx*.62)*2.2;fr_=ss(.3,-.5,v[:,1]) if dy<0 else ss(-.3,.5,v[:,1]);g=np.exp(-((v[:,0]-sd*.33)/.46)**2)*fr_*u;v[:,1]+=dy*.78*g;v[:,2]+=.10*max(0,lz)*g
        B=np.array((Matrix.Translation((0,.05,HIP))@Euler((bend,q['lean'],0)).to_matrix().to_4x4()@Matrix.Translation((0,-.05,-HIP))));w=ss(-3.15,-2.45,v[:,2])[:,None];vb=v@B[:3,:3].T+B[:3,3];s0=v;v=v*(1-w)+vb*w
        setv(s.sk,v)
        for j,(o,v0,t) in enumerate(s.tails): v=v0.copy();k=t**1.6;v[:,0]+=(lag[0]*1.3+.022*math.sin(T*2.1+j)*(1+q['wind']*20))*k;v[:,1]+=np.minimum(0,lag[1]*.9)*k-.40*(bend-.045)*t*.9;setv(o,v)
        w=s.fw;a=jv(q['jaw'])
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);HM_=W(s.hd);s.fur.update(face(s.fur.P,q,w),rd,HM_,**A);s.permpose(HM_,dt,T,q['wind']);tip=(HM_@np.array([0,.2,1.8,1]))[:3];el=np.clip((s.earl(tip,dt)-tip)@HM_[:3,:3],-.35,.35)
        E=q['ear']
        for i,(e,fr,sd,m,v0) in enumerate(s.ears):
            dn=max(0,E);e.rotation_euler=(-.10+.10*dn,sd*(.17+.42*dn+.12*min(0,E)),-sd*(.10+.25*dn));ax=sd*(.10+1.15*dn+(.10 if sd>0 else 0))+.9*el[0]+q['wind']*.8*math.sin(T*2.4+i);ay=.10+.15*dn-.9*el[1]
            P,D=s.bend(fr.P,ax,ay,fr.D);setv(m,s.bend(v0,ax,ay));fr.update(P,lambda _,D=D:D,W(e),**A)
        s.nf.update(None,None,W(s.b),**{**A,'wind':0.})
        for a_ in s.arms: fr=a_[3];fr.update(fr.now[0],lambda D,fr=fr:fr.now[1],W(a_[2]),**{**A,'wind':.0})
