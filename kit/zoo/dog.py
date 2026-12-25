"""소곤수첩 — 진돗개 사위(서른다섯쯤, 순하고 듬직). deer.py 뼈대에서 출발. 남색 집업·회색 니트·청바지·흰 운동화.
발바닥 z=-5.20, 정수리 약 1.50, 귀 끝 약 2.05. 모양·옷·털은 전부 이 파일 안에서"""
from zoo import *
from scipy.spatial import cKDTree
WH=np.array([.85,.765,.655]);WS=np.array([.72,.625,.515]);CM=np.array([.74,.51,.30]);PK=np.array([.58,.27,.22]);NV=(.0085,.0165,.048)
HS=1.10;NZ=-.36;HDZ=.87;FT=5.20;HIP=-2.28                  # 머리 배율 · 목 축 높이 · 목→머리 중심 · 발바닥 · 허리 축
EY=(.350,-.385,.055);ER=.235
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
# ---------- 머리 조각 (머리 원점 = 두개골 가운데)
def headsdf(P):
    Q=ab(P);d=ell(Q,(0,.10,.16),(.77,.78,.76));d=smin(d,ell(Q,(.41,-.08,-.20),(.46,.52,.46)),.24)
    d=smin(d,ell(Q,(0,-.53,-.12),(.205,.42,.31),(.35,0,0)),.18)                    # 콧등
    d=smin(d,ell(Q,(0,-.71,-.42),(.305,.48,.235)),.16)                             # 주둥이
    d=smin(d,ell(Q,(.140,-.925,-.465),(.185,.24,.155)),.08)
    d=smin(d,ell(Q,(.33,-.50,.31),(.27,.17,.09)),.12)                             # 눈두덩
    d=smin(d,ell(Q,(EY[0],EY[1]+.03,EY[2]),(ER*1.17,ER*1.12,ER*1.10)),.10)
    d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.21,EY[2]),(.232,.23,.185)),.05)
    d=smin(d,ell(Q,(0,-.60,-.660),(.295,.42,.155)),.14)                           # 아래턱
    z=P[:,2];nk=np.hypot(P[:,0],(P[:,1]-.10)*.95)-.325;nk=np.maximum(np.maximum(nk,-z-1.16),z+.4);d=smin(d,nk,.14)
    return smax(d,-cav(P),.03)
def lipz(x,y=-1.1): return -.600+.55*np.clip(x,0,.45)**1.9+.19*ss(-1.02,-.42,y)
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lipz(x,P[:,1]))-.044*np.clip(1.12-x/.36,.02,1)*(.12+.88*ss(-.50,-.74,P[:,1])),P[:,1]+.50),x-.335)
JP=np.array([0,-.08,-.44])
def jawW(P): x=np.abs(P[:,0]);zc=lipz(x,P[:,1]);return ss(-.30,-.78,P[:,1])*ss(zc+.032,zc-.032,P[:,2])*ss(.66,.34,x)
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def jawa(j): j=max(0.,j-.05);return -.045+.48*(j+.80*j*max(0,1-j))                   # 말할 때(작은 값)도 잘 벌어지게
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=jawa(q['jaw']);c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.34,-.80,-.53),(.16,.34,.14));o+=g[:,None]*np.array([sd*.085,.05,.175])*q['smile']
        g=G(P,(sd*.52,-.46,-.20),(.24,.3,.16));o+=g[:,None]*np.array([sd*.03,-.055,.06])*max(0,q['smile'])
        g=G(P,(sd*.36,-.55,.36),(.27,.4,.13));o[:,2]+=g*.095*q['brow'][i];inn=np.clip((.37-sd*P[:,0])/.25,-1,1);o[:,2]+=g*inn*(.10 if q['tilt'][i]>0 else .125)*q['tilt'][i];o[:,1]-=g*.02*abs(q['tilt'][i])
        g=G(P,(sd*.54,-.40,-.34),(.28,.38,.24));o[:,0]+=sd*g*.11*q['puff'];o[:,1]-=g*.05*q['puff']
    return o
def headcol(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,4,3);n2=noise(P,9,4);c=WS+(WH-WS)*np.clip(.72+.45*n1,0,1)[:,None]
    ck=np.exp(-((x-.72)/.24)**2-((z+.20)/.30)**2)*ss(.55,-.2,y);tp=ss(.35,.80,z)*ss(.55,.0,np.abs(y-.05))*.45;br=np.exp(-(x/.11)**2)*ss(-.35,.0,z)*ss(-.2,-.5,y)*.40
    k=np.clip((.62*ck+tp+br)*(1+.35*n2),0,1);c=c+(CM-c)*k[:,None]
    bl=np.exp(-((x-.56)/.15)**2-((z+.21)/.11)**2)*ss(.1,-.15,y);c=c+(PK-c)*(.42*bl)[:,None]
    e=np.hypot(x-EY[0],z-EY[2]);c=c*(1-.35*ss(.30,.22,e)*ss(-.2,-.4,y))[:,None]
    ll=ss(.030+.022*ss(.08,.2,x),.012,np.abs(z-lipz(x,y)))*ss(.35,.30,x)*ss(-.5,-.65,y);c=c+(np.array([.05,.016,.013])-c)*(.92*ll)[:,None];ph=ss(.022,.006,x)*ss(-.53,-.49,z)*ss(-.39,-.43,z)*ss(-.8,-.95,y);return c*(1-.7*ph[:,None])
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=.090+.11*ss(.50,.85,x)*ss(.25,-.25,z)*ss(-.65,-.2,y);L=L*(1-.50*ss(-.40,-.75,y))+.05*ss(-.78,-.98,z)*ss(-.60,-.35,y)
    e=np.hypot(x-EY[0],z-EY[2]);L*=1-.55*ss(.40,.25,e)*ss(.0,-.3,y);return np.maximum(L,.027)
def headflow(P): x=np.abs(P[:,0]);F=P-np.array([0,-1.10,-.25]);F[:,0]*=1.2;F[:,2]+=-.35*ss(.4,.8,x);nk=ss(-.70,-.90,P[:,2])[:,None];return F*(1-nk)+np.array([0,.1,-1.])*nk
# ---------- 옷 단면표
def smooth_tab(z,v,n=400,it=60):
    zz=np.linspace(z[0],z[-1],n);o=np.interp(-zz,-np.array(z),v)
    for _ in range(it): o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
    return zz,o
TZ=[-.04,-.16,-.28,-.36,-.46,-.58,-.74,-.96,-1.22,-1.5,-1.85,-2.2,-2.36,-2.48]
_zz,_rx=smooth_tab(TZ,[.545,.52,.48,.475,.60,.715,.765,.760,.725,.695,.690,.710,.722,.700],it=25);_,_ry=smooth_tab(TZ,[.485,.465,.435,.42,.44,.475,.505,.525,.505,.480,.475,.490,.500,.480],it=25);_,_yc=smooth_tab(TZ,[.08,.08,.08,.08,.075,.06,.04,.02,.02,.03,.03,.03,.03,.03],it=25)
ZO=-1.42                                                                        # 지퍼가 여기까지 열려 있다
def hw(z): return .009+.285*np.clip((z-ZO)/1.05,0,1.25)**.85
def tab(Z): return tuple(np.interp(-Z,-_zz,t) for t in (_rx,_ry,_yc))
def jac(A,Z,off=0.,detail=True):
    """재킷 겉면. A 각도(앞=-90°), Z 높이"""
    rx,ry,yc=tab(Z);ca,sa=np.cos(A),np.sin(A);d=np.zeros_like(Z)+off;x=rx*ca;fr=np.clip(-sa,0,1);ed=np.abs(x)-hw(Z)
    d=d+(.045*np.exp(-(ed/.10)**2)*ss(ZO-.02,ZO+.5,Z))*(sa<0)+.018*np.exp(-((np.abs(x)-.32)/.20)**2-((Z+.86)/.22)**2)*fr      # 열린 앞자락이 살짝 들림
    if detail:
        P=np.stack([ca*rx,sa*ry,Z],-1).reshape(-1,3);sh=Z.shape;w1=noise(P*np.array([1,1,2.0]),3.4,21,3).reshape(sh);w2=noise(P*np.array([1.2,1.2,.8]),7.5,22,2).reshape(sh);bd=ss(-.45,-.6,Z)*ss(-2.34,-2.24,Z)
        arm=np.exp(-((np.abs(x)-.60)/.16)**2-((Z+.95)/.28)**2);d=d+bd*(.017*w1+.010*w2+.020*arm*np.sin(Z*17+9*np.abs(x)+3*w1)+.012*np.exp(-((Z+2.05)/.22)**2)*np.sin(Z*21+4*w1+3*np.abs(x)))
        d=d-.017*np.exp(-((Z+.345)/.012)**2)-.012*np.exp(-((Z+.80+.10*np.abs(x))/.010)**2)*ss(.05,.09,ed+(sa>0)*9)                       # 깃 솔기·요크
        d=d-.020*np.exp(-((Z+2.29)/.012)**2)+ss(-2.29,-2.31,Z)*(.006*np.sin(A*95)-.004)                                                     # 시보리 밑단
        d=d-.012*np.exp(-((ed-.075)/.009)**2)*(sa<0)*ss(-2.29,-2.22,Z)
    return np.stack([ca*(rx+d),sa*(ry+d)+yc,Z],-1)
def groove(k,w=.009): return np.exp(-(k/w)**2)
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
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,.05,HIP),s.root);s.b=empty('b',(0,-.05,-HIP),s.up);s.neck=empty('neck',(0,.06,NZ),s.b);s.neck.scale=(HS,)*3;s.hd=empty('head',(0,-.08,HDZ),s.neck)
        v,f=mesh_sdf(headsdf,(-1.05,-1.45,-1.55),(1.05,1.1,1.1),.021/(1 if q>.5 else .8));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.002,0,1)/.007)*(v[:,1]<-.49);col=headcol(v)*.75;col=col+(np.array([.17,.022,.022])-col)*np.clip(inn*1.4,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(v[:,2]>-1.0)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]])
        ms=lambda P:(cav(P)>.010)*(ell(ab(P),EY,(ER*1.03,)*3)>.0)*(ell(P,(0,-1.195,-.36),(.165,.13,.11))>0)*ss(-1.10,-1.0,P[:,2])*(1-ss(-.76,-.86,P[:,2])*ss(-.12,.0,P[:,1]))
        dens=lambda P:ms(P)*(1+1.5*ss(-.2,-.7,P[:,1]))
        s.fur=Fur('hfur',v,f,int(230000*q),headlen,headcol,headflow,s.hd,mask=dens,rad=.0031/q**.5,clump=.50,curl=.12,lie=lambda P:.66+.14*ss(-.4,-.8,P[:,1]));s.fw=jawW(s.fur.P)
        s.brows(q);s.earmake(q);s.nosemouth();s.eyemake(q);s.body(q);s.armsmake(q);s.legsmake();s.tailmake(q);s.fxmake()
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def hair(s,name,P,rad,m,parent):
        """P (n,K,3) 가닥 묶음"""
        n,K=P.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*n);cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(rad,(n,K)).astype('f').ravel())
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(m);return cu
    def setc(s,cu,P): cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());cu.update_tag()
    # ---------- 눈썹: 짧고 곧은 연갈색 털
    def brows(s,q):
        r=np.random.default_rng(8);n=2600;K=5;P=[];t=np.linspace(0,1,K)
        for sd in (-1,1):
            u=r.random(n);w=r.normal(size=n)*.50;th=.034*np.sin(np.pi*np.clip(u*.94+.08,0,1))**1.1;x=.165+.36*u;z=.372+.075*np.sin(np.pi*(u*.72+.12))-.075*u**2+w*th
            dx=.070*r.uniform(.5,1.4,n);X=x[:,None]+dx[:,None]*t;Z=z[:,None]+(.045-.075*u+.02*r.normal(size=n))[:,None]*t;Y=s.surf(X.ravel(),Z.ravel()).reshape(X.shape)-.022-.024*np.sin(t*np.pi)-.018*r.random(n)[:,None];P.append(np.stack([sd*X,Y,Z],-1))
        s.bP=np.concatenate(P);s.bw=np.repeat(s.bP[:,:1],K,1).reshape(-1,3);s.bc=s.hair('brow',s.bP,.0046*np.array([1,1,.9,.65,.15]),hairmat(),s.hd)
        ed=np.abs(r.normal(size=2*n))*.35;c=np.array([.235,.132,.068])*r.uniform(.55,1.25,2*n)[:,None];c=c+(WH-c)*(ed>.52)[:,None];s.bc.attributes.new('hc','FLOAT_COLOR','CURVE').data.foreach_set('color',np.c_[c,np.ones(2*n)].astype('f').ravel())
    # ---------- 귀: 세모꼴 컵. 끝 절반은 ear 에 따라 앞으로 접힌다
    EL=.67
    def earmake(s,q):
        s.ears=[];EL=s.EL
        def wf(t): t=np.clip(t,0,1);return .335*(1-t)**.80*(1+.55*t)*ss(-.35,.12,t)+.028*np.sqrt(np.clip(1-t,0,1))+.006
        for sd in (-1,1):
            e=empty('ear',(sd*.47,.06,.62),s.hd);T_=lambda P:(P[:,2]+.14)/(EL+.14);cx=lambda P,sd=sd:P[:,0]-sd*.035*np.sin(np.pi*np.clip(T_(P),0,1))
            def b(P):
                w=wf(T_(P));xx=cx(P);d=(np.hypot(xx/w,(P[:,1]-.02)/(w*.55+.030))-1)*w*.55;d=np.maximum(d,np.maximum(-P[:,2]-.14,P[:,2]-EL-.01));wi=np.maximum(w-.050,.004)
                i=(np.hypot(xx/wi,(P[:,1]+.60*w+.02)/(wi*.95+.01))-1)*wi*.8;i=np.maximum(i,.03-P[:,2]);return smax(d,-i,.030)
            v2,f2=mesh_sdf(b,(-.46,-.32,-.18),(.46,.34,.80),.0145)
            nn=np.zeros_like(v2);NN=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]);[np.add.at(nn,f2[:,k],NN) for k in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;kd=cKDTree(v2)
            edge=lambda P:ss(.60,.95,np.abs(cx(P))/np.maximum(wf(T_(P))-.040,.01))
            I=lambda P,nn=nn,kd=kd:ss(1.0,.86,np.abs(cx(P))/np.maximum(wf(T_(P))-.035,.01))*ss(.0,.08,P[:,2])*ss(EL-.03,EL-.12,P[:,2])*ss(.05,-.30,nn[kd.query(P)[1],1])
            def cf(P,I=I): k=I(P);c=WS+(WH-WS)*np.clip(.6+.5*noise(P,5,6),0,1)[:,None];c=c+(CM-c)*(.62*ss(.10,.55,P[:,2]))[:,None];inn=PK+(WH-PK)*np.clip(.9*edge(P)+.55*ss(.22,.04,P[:,2])+.10*noise(P,9,2),0,1)[:,None];return c+(inn-c)*k[:,None]
            o=add_mesh('ear',v2,f2,mat('귀',rough=.65,attr='Col',spec=.25,sss=.15),col=cf(v2)*.85,parent=e)
            fr=Fur('efur',v2,f2,int(36000*q),lambda P,I=I:.058+I(P)*(-.034+.12*np.clip(edge(P)+.6*ss(.26,.06,P[:,2]),0,1)*ss(.70,.45,P[:,2])),cf,lambda P,I=I:np.c_[-.9*np.sign(cx(P))*I(P)*ss(.02,.12,np.abs(cx(P))),0*P[:,0],np.ones(len(P))],e,rad=.0034/q**.5,seed=5+sd,mask=lambda P,I=I:1-.35*I(P)*(1-edge(P)),lie=.70,clump=.45);s.ears.append((e,fr,sd,o,v2))
    def earfold(s,P,k,D=None):
        """끝이 앞으로 접힘(라디안 k)"""
        w=ss(.20,.56,P[:,2])*k;c,n=np.cos(w),np.sin(w);z0=.36;y,z=P[:,1]-.03,P[:,2]-z0;o=P.copy();m=ss(.16,.24,P[:,2]);o[:,1]=P[:,1]*(1-m)+m*(.03+c*y-n*z);o[:,2]=P[:,2]*(1-m)+m*(z0+n*y+c*z)
        if D is None: return o
        c,n=c[:,None],n[:,None];E=D.copy();E[...,1]=c*D[...,1]-n*D[...,2];E[...,2]=n*D[...,1]+c*D[...,2];return o,E
    # ---------- 코·입
    def nosemouth(s):
        nz=lambda P:smax(smin(smin(ell(ab(P),(.080,-1.195,-.330),(.105,.098,.073)),ell(P,(0,-1.19,-.400),(.082,.088,.078)),.08),ell(P,(0,-1.155,-.312),(.15,.10,.055)),.03),-ell(ab(P),(.098,-1.287,-.368),(.038,.050,.022),(0,.45,0)),.018)
        v,f=mesh_sdf(nz,(-.32,-1.42,-.60),(.32,-.95,-.15),.0105);add_mesh('nose',v,f,mat('코',(.013,.011,.012),.30,bump=[('noise',60,.22,.008)],coat=.55,spec=.5),parent=s.hd)
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.62,-.668),(.205,.40,.058)),-ell(P,(0,-.83,-.59),(.016,.4,.04)),.05),(-.35,-1.25,-.85),(.35,-.1,-.45),.016);add_mesh('tongue',tv-JP,tf,mat('혀',(.62,.14,.14),.36,sss=.3,coat=.35),parent=s.jaw)
        tm=mat('이',(.80,.76,.68),.22,coat=.4,sss=.1);T=[]
        for i in range(8):
            a=(i-3.5)*.20;x=.23*math.sin(a);y=-.705-.23*math.cos(a);v,f=mesh_sdf(lambda P:box(P,(0,0,0),(.0215,.015,.040),.014),(-.035,-.03,-.055),(.035,.03,.055),.007);c,n=math.cos(a),math.sin(a);T.append((np.c_[v[:,0]*c-v[:,1]*n+x,v[:,0]*n+v[:,1]*c+y,v[:,2]+float(lipz(abs(x)))+.066],f))
        add_mesh('teeth',*join(T),tm,parent=s.hd)
    # ---------- 눈
    def eyemake(s,q):
        s.eyes=[];wm=mat('흰자',(.80,.77,.73),.12,coat=.6,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.76
        lidm=mat('눈꺼풀',tuple(WS*.8),.7,sheen=.4,bump=[('noise',38,.4,.015)]);lash=mat('눈선',(.012,.007,.006),.45);gl=mat('눈빛',(1,.97,.93),.3,emit=2.4)
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,s.IR,28);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/s.IR,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),28)
            for lon,lat,r in ((-.17,.27,.135),(.24,-.24,.050)):
                t=np.linspace(0,r,8);v,f=lathe([(max(1e-4,ER*1.020*math.sin(k)),ER*1.020*math.cos(k)) for k in t],28);M=np.array((Matrix.Rotation(lon,3,'Z')@Matrix.Rotation(-lat,3,'X')).to_3x3());v=np.c_[v[:,0],-v[:,2],v[:,1]]@M.T;add_mesh('glint',v,f,gl,parent=e)
            eu,el=s.edges(-.30,-.55,0,0,sd);uf=s.lid();lu=add_mesh('lidU',s.lidv(1,eu),uf[0],lidm,parent=e);ll=add_mesh('lidL',s.lidv(-1,el),uf[1],lidm,parent=e)
            lc=[s.hair('rim',p,r,lash,e) for p,r in s.lashP(eu,el,sd)];s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q),lc))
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
        """위아래 눈가 검은 테(진돗개 눈선)"""
        ul=np.linspace(-1,1,s.NU);sp=lambda la,lo,R:np.stack([R*np.cos(la)*np.sin(lo),-R*np.cos(la)*np.cos(lo),R*np.sin(la)],-1);o=np.linspace(-.90,.90,40);u=o*sd;e=np.sin(np.linspace(.12,3.02,40))**.6
        return (sp(np.interp(u,ul,eu)+.010,u*s.LO,ER*1.105)[None],.0150*e+.001),(sp(np.interp(u,ul,el)-.010,u*s.LO,ER*1.095)[None],.0095*e+.001)
    def lidfur(s,e,sd,q):
        out=[];eds=s.edges(.75,-.55,0,0,sd);F=s.lid()
        for k,ed in ((1,eds[0]),(-1,eds[1])):
            v=s.lidv(k,ed);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)]);f=f[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            c0=WH*.92 if k>0 else WH*.95;fr=Fur('lid',v,tr,int(5200*q),lambda P:.030+0*P[:,0],lambda P,c0=c0:c0+0*P,lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0030/q**.5,seed=60+k+sd,lie=.78,clump=.2)
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,ed);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k;out.append(fr)
        return out
    def lidfurpose(s,fr,ed):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.085;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    # ---------- 챙 모자
    # ---------- 윗도리: 회색 니트 + 남색 집업(가운데 반쯤 열림)
    def addb(s,name,v,f,m,smooth=True,col=None): o=add_mesh(name,np.asarray(v,float),f,m,smooth,col=col,parent=s.b);s.brs.append((o,np.asarray(v,float)));return o
    def body(s,q):
        s.brs=[];s.jm=mat('집업',NV,.80,sheen=.22,bump=[('noise',7,.20,.03),('noise',85,.35,.006)],spec=.3);s.jr=mat('시보리',tuple(np.array(NV)*.72),.85,sheen=.35,bump=[('noise',160,.3,.004)]);s.ji=mat('안감',(.030,.045,.085),.8,sheen=.3);s.zt=mat('지퍼천',(.010,.017,.045),.8);s.zm=mat('지퍼쇠',(.42,.43,.46),.30,metal=1);kn=mat('니트',(.150,.156,.170),.9,sheen=.5,bump=[('noise',140,.45,.006),('noise',9,.2,.02)])
        # 니트 몸통(앞판만 보인다)
        z=np.linspace(-.455,-2.0,130);a=np.linspace(-np.pi,0,200);Z,A=np.meshgrid(z,a,indexing='ij');rx,ry,yc=tab(np.minimum(Z,-.44));o_=-.055+.004*np.sin(A*150)+.010*noise(np.stack([np.cos(A),np.sin(A),Z*1.6],-1).reshape(-1,3),4,31,3).reshape(Z.shape)+.010*np.sin(Z*16+4*np.cos(A))*ss(-1.0,-1.3,Z)
        s.addb('knit',np.stack([np.cos(A)*(rx+o_),np.sin(A)*(ry+o_)+yc,Z],-1).reshape(-1,3),[(i*200+j,(i+1)*200+j,(i+1)*200+j+1,i*200+j+1) for i in range(129) for j in range(199)],kn)
        a=np.linspace(0,2*np.pi,361)[:-1];pr=np.linspace(0,2*np.pi,17)[:-1];V=[]
        for t in pr: u=np.cos(t)*.030;w=np.sin(t)*.062;rr=1+.012*np.sin(a*72)*(np.cos(t)>-.3);V.append(np.stack([np.cos(a)*(.402+u-.25*w)*rr,np.sin(a)*(.395+u-.25*w)*rr+.06,-.395+w-.115*np.clip(-np.sin(a),0,1)**2+0*a],-1))
        V=np.array(V);s.addb('crew',V.reshape(-1,3),[(i*360+j,((i+1)%16)*360+j,((i+1)%16)*360+(j+1)%360,i*360+(j+1)%360) for i in range(16) for j in range(360)],kn)
        # 집업: 열린 앞자락을 따라 각도 범위가 변하는 판
        nz,na=300,300;z=np.linspace(-.04,-2.48,nz);t=np.linspace(0,1,na);t=t+.10*np.sin(2*np.pi*t)/(2*np.pi)*-1;rx=tab(z)[0];al=np.arcsin(np.clip(hw(z)/rx,0,.95));A=-np.pi/2+al[:,None]+(2*np.pi-2*al)[:,None]*t[None];Z=np.repeat(z[:,None],na,1);Z=Z-.10*ss(-.30,-.06,Z)*np.clip(-np.sin(A),0,1)**2
        out=jac(A,Z);inn=jac(A,Z,-.040,False);v=np.concatenate([out,inn[:,::-1]],1);m=2*na;f=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(nz-1) for j in range(m)];f+=[(i,i+1,m-2-i,m-1-i) for i in range(na-1)];f+=[((nz-1)*m+i+1,(nz-1)*m+i,(nz-1)*m+m-1-i,(nz-1)*m+m-2-i) for i in range(na-1)]
        c=np.where((v[...,2]<-2.295)[...,None],np.array(NV)*.70,np.array(NV));c[:,na:]=(.034,.050,.095);jm=mat('집업천',rough=.80,attr='Col',sheen=.22,bump=[('noise',7,.20,.03),('noise',85,.35,.006)],spec=.3);s.addb('jacket',v.reshape(-1,3),f,jm,col=c.reshape(-1,3))
        def on(x,z,off=0.):
            x=np.asarray(x,float);z=np.asarray(z,float);an=-np.pi/2+np.arcsin(np.clip(x/tab(z)[0],-1,1))
            for _ in range(8): p=jac(an,z,0,False);an=an+(x-p[:,0])/np.maximum(tab(z)[0],.3)
            p=jac(an,z,0,False);e=1e-3;U=jac(an+e,z,0,False)-p;V=jac(an,z+e,0,False)-p;N=np.cross(U,V);N/=np.linalg.norm(N,axis=1)[:,None];N*=np.sign((N*(p-[0,.05,0])*[1,1,0]).sum(1))[:,None];return p+N*off,N
        s.on=on;T=[]
        for sd in (-1,1):
            zz=np.linspace(-.17,-2.45,200);c,N=on(sd*(hw(zz)+.002),zz,.012);s.addb('ztape',*strip(c,N,.026,.009),s.zt);zz=np.linspace(-.18,-2.44,170);c,N=on(sd*(hw(zz)-.012*ss(ZO,ZO+.1,zz)-.004*(zz<ZO)),zz,.018)
            for i in range(170): p=c[i]+np.array([0,0,.006*(sd>0)]);T.append((np.array([[p[0]+dx*.0115,p[1]+dy*.007,p[2]+dz*.0036] for dx in (-1,1) for dy in (-1,1) for dz in (-1,1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]))
        s.addb('teethz',*join(T),s.zm,False);pu=lambda P:np.minimum(box(P,(0,0,0),(.026,.016,.036),.010),smax(box(P,(0,-.016,-.095),(.019,.008,.058),.007),-box(P,(0,-.016,-.120),(.009,.03,.022),.004),.003));p=on(np.zeros(1),np.array([ZO-.02]),.032)[0][0];v,f=mesh_sdf(pu,(-.05,-.05,-.18),(.05,.05,.06),.0058);s.addb('pull',v+p,f,s.zm)
        for sd in (-1,1):                                                          # 옆 주머니
            t=np.linspace(0,1,60);x=sd*(.36+.15*t);zz=-1.58-.48*t;c,N=on(x,zz,.014);s.addb('pk',*strip(c,N,.026,.012),s.jr);c,N=on(x,zz,.026);s.addb('pk2',*strip(c,N,.0065,.006),s.zm);v,f=mesh_sdf(lambda P:box(P,(0,-.012,-.045),(.011,.006,.045),.005),(-.03,-.04,-.11),(.03,.03,.02),.0055);s.addb('pkp',v+c[2],f,s.zm)
    # ---------- 팔·손
    L1,L2=.95,.92
    def armv(s,sd,hand,pole=None):
        sh=np.array([sd*.715,.045,-.64]);d=hand-sh;L=np.linalg.norm(d);mx=(s.L1+s.L2)*1.03
        if L>mx: hand=sh+d*mx/L;d=hand-sh;L=mx
        l1=s.L1*max(1,L/(s.L1+s.L2));l2=s.L2*max(1,L/(s.L1+s.L2));mn=.48
        if L<mn: d=d*mn/max(L,1e-3);hand=sh+d;L=mn
        t=d/L;A=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-A*A));pole=np.array([sd*.95,.55,-.65]) if pole is None else np.array(pole,float);pole=pole-t*(pole@t);pole/=np.linalg.norm(pole);el=sh+t*A+pole*hh;bend=hh/s.L1
        n=130;st=sh+np.array([-sd*.34,.0,.03]);k=np.array([st,sh,el,hand]);cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))];tt=np.linspace(0,cu[-1],n);c=np.stack([np.interp(tt,cu,k[:,i]) for i in range(3)],1)
        for it in range(150): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
        g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];tt=np.linspace(0,g[-1],n);c=np.stack([np.interp(tt,g,c[:,i]) for i in range(3)],1);u=(tt-cu[1])/(g[-1]-cu[1]);seg=60;a=np.linspace(0,2*np.pi,seg,endpoint=False)
        base=np.interp(u,[-.3,-.05,.12,.5,.85,1],[.14,.255,.268,.236,.222,.200]);R=base[:,None]*np.ones(seg);on=ss(.02,.12,u)*ss(1.0,.96,u);U=u[:,None]
        R+=on[:,None]*(.013*np.sin(a*2+U*13+sd)+.011*np.sin(a*3-U*24+2+1.5*np.sin(U*9)));eb=np.exp(-((U-.51)/.13)**2);R+=(.006+.026*bend)*eb*np.sin(U*40+1.9*np.sin(a+1));R+=.012*ss(.72,.92,U)*np.sin(U*48+1.7*np.sin(a*2+sd));R-=.014*np.exp(-((U-.04-.03*np.sin(a))/.012)**2)
        R[0]*=.2;v,f=tube(c,R,seg);t=c[-1]-c[-5];s._w=(c[-1],t/np.linalg.norm(t));return v,f
    def cuffv(s,sd,w):
        p,t=w;l=np.array([-.07,-.05,-.02,.02,.06,.10,.125,.13,.10,.02]);r=np.array([.20,.222,.222,.212,.208,.208,.198,.178,.168,.158]);c=p+t*l[:,None];a=np.linspace(0,2*np.pi,120,endpoint=False);k=np.interp(l,[-.05,.0,.10,.125],[.2,1,1,.3]);R=r[:,None]*(1+.026*k[:,None]*np.sin(a*30));u=np.cross([t],[[0,1,.01]])[0];u/=np.linalg.norm(u);w_=np.cross(t,u);v=(c[:,None]+R[...,None]*(np.cos(a)[None,:,None]*u+np.sin(a)[None,:,None]*w_)).reshape(-1,3);n=len(l)
        return v,[(i*120+j,i*120+(j+1)%120,(i+1)*120+(j+1)%120,(i+1)*120+j) for i in range(n-1) for j in range(120)]
    PS=1.27                                                                       # 손 크기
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
        s.arms=[];PS=s.PS;PAD=np.array([.30,.125,.105])
        for sd in (-1,1):
            v,f=s.armv(sd,np.array([sd*1.05,-.1,-2.2]));a=add_mesh('arm',v,f,s.jm,parent=s.b);cv,cf=s.cuffv(sd,s._w);cu=add_mesh('cuff',cv,cf,s.jr,parent=s.b);h=empty('hand',(0,0,0),s.b);h1=empty('hs',(0,0,0),h);h1.scale=(PS,)*3
            FN=[(( .096,-.005,-.225),( .104,-.005,-.385),( .100,.012,-.490)),((.000,-.012,-.240),(.000,-.012,-.415),(.000,.010,-.530)),((-.096,-.005,-.225),(-.104,-.005,-.385),(-.100,.012,-.480))];TH=((-sd*.095,.02,-.10),(-sd*.185,.040,-.200),(-sd*.182,.062,-.300))
            def cap(P,p,r0,r1):
                d=1e9*np.ones(len(P));p=[np.array(x) for x in p];rr=[r0,(r0+r1)/2+.004,r1]
                for i in range(2): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),.012)
                return d
            def pw(P,sd=sd):
                d=smin(ell(P,(0,0,-.155),(.156,.098,.165)),ell(P,(0,0,-.0),(.118,.098,.16)),.06);fg=np.minimum.reduce([cap(P,p,.050,.046) for p in FN]);d=smin(d,fg,.022);d=smin(d,cap(P,TH,.058,.047),.04);return d-.012*pad(P)
            def pad(P,sd=sd):                                                      # 말랑한 발바닥 살: 손바닥 하나 + 손끝
                m=ss(.105,.080,np.hypot(P[:,0]/1.08,(P[:,2]+.165)*1.15));m=np.maximum.reduce([m]+[ss(.040,.028,np.hypot(P[:,0]-p[2][0],(P[:,2]-p[2][2]-.012)*.75)) for p in FN]+[ss(.040,.028,np.hypot(P[:,0]-TH[2][0],(P[:,2]-TH[2][2]-.01)*.75))]);return m*ss(.030,.055,P[:,1])
            v2,f2=mesh_sdf(pw,(-.28,-.16,-.62),(.28,.18,.16),.0110);pc=lambda P:WS+(WH-WS)*np.clip(.6+.5*noise(P,8,3),0,1)[:,None]
            po=add_mesh('paw',v2,f2,mat('손',rough=.55,attr='Col',spec=.3,sss=.12),col=(lambda k:pc(v2)*.75*(1-k)+PAD*k)(pad(v2)[:,None]),parent=h1);fr=Fur('pfur',v2,f2,int(20000*q),lambda P:.040-.012*ss(-.3,-.5,P[:,2])-.014*ss(.0,.05,P[:,1]),pc,lambda P:np.array([0,.0,-1.])+0*P,h1,mask=lambda P:(1-pad(P))*ss(.08,.03,P[:,2]),rad=.0030/q**.5,seed=20+sd,lie=.80);fr.fw=s.fingw(fr.P,sd);s.arms.append((a,cu,h1,fr,sd,po,v2,s.fingw(v2,sd),h))
    # ---------- 청바지·흰 운동화
    def legsmake(s):
        jn=mat('청바지',rough=.82,attr='Col',sheen=.22,bump=[('noise',210,.35,.004),('noise',6,.25,.03)],spec=.25);ks=mat('바지실',(.40,.205,.070),.7);s.legs=[];s.kn=-3.68;s.hipz=-2.22;D0=np.array([.030,.042,.070]);D1=np.array([.085,.120,.175])
        def den(P,k): n=noise(P*np.array([1,1,.45]),13,71,3);m=noise(P,3.1,72,2);return np.clip((D0+(D1-D0)*np.clip(k+.10*m,0,1)[:,None])*(1+.16*n)[:,None],.004,1)
        v,f=mesh_sdf(lambda P:smin(ell(P,(0,.03,-2.36),(.625,.425,.34)),ell(P,(0,.05,-2.62),(.50,.36,.27)),.12),(-.8,-.6,-3.0),(.8,.65,-1.9),.035);add_mesh('pel',v,f,jn,col=den(v,np.full(len(v),.34)),parent=s.root)
        nz,na=330,150;z=np.linspace(-2.10,-4.90,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Zt=[-2.10,-2.4,-2.7,-3.0,-3.35,-3.68,-4.0,-4.35,-4.7,-4.90]
        _z,rx=smooth_tab(Zt,[.30,.350,.362,.345,.318,.300,.290,.280,.290,.300],330,20);_,ry=smooth_tab(Zt,[.38,.435,.420,.375,.340,.320,.312,.315,.355,.385],330,20);_,xc=smooth_tab(Zt,[.355,.365,.375,.385,.390,.392,.395,.400,.41,.41],330,20);_,yc=smooth_tab(Zt,[.05,.04,.03,.01,-.01,-.03,.02,.05,.075,.085],330,20)
        def pants(A,Z,sd,off=0.,det=True,col=False):
            g=lambda t:np.interp(-Z,-_z,t);o=np.cos(A)*sd;ca,sa=np.cos(A),np.sin(A);X,Y=g(rx),g(ry);d=0*Z+off-.085*ss(-2.66,-2.46,Z);P=np.stack([ca*.35+sd*3,sa*.35,Z],-1).reshape(-1,3);sh=Z.shape
            if det:
                w=noise(P*np.array([1,1,1.5]),4.2,41,3).reshape(sh);w2=noise(P,9,42,2).reshape(sh);kn=np.exp(-((Z+3.70)/.20)**2);an=ss(-4.22,-4.62,Z);cr=np.exp(-((Z+2.72)/.17)**2)*ss(-.1,.8,-o);fold=lambda v:1-np.abs(np.sin(v))**.55
                F=.024*kn*fold(Z*13+2.2*w+.9*o+sa)*ss(-1.0,.2,-np.abs(sa)+.9)+.040*an*fold(Z*12.0+1.6*w+1.2*np.sin(A+sd))+.014*(1-an)*ss(-2.9,-3.2,Z)*fold(Z*7+3*w+o*1.6)+.026*cr*fold(Z*15+2.8*sa+1.5*w);d=d+.014*w+.010*w2+.004-F
                d=d-.012*np.exp(-((Z+4.80)/.008)**2)+.007*ss(-4.80,-4.815,Z)
                u=np.arccos(np.clip(o,-1,1))*.32;d=d-.010*np.exp(-((u-.012)/.007)**2)*(o>0)+.005*ss(.05,.035,u)                             # 옆솔기
                if col:
                    fr=ss(.1,.9,-sa);k=.20+.62*fr*np.exp(-((Z+3.45)/.62)**2)+.16*ss(-.3,.8,-sa);wh=np.sin(Z*44+7*np.abs(o)+2*w)*np.exp(-((Z+2.92)/.14)**2)*fr;k=k+(.34-k)*ss(-2.95,-2.72,Z);k=k+.16*wh-6.0*F+.28*(np.exp(-((Z+4.80)/.03)**2)+np.exp(-((Z+4.885)/.014)**2))+.22*np.exp(-((u-.030)/.012)**2)*(o>0);return den(P,k.ravel())
            return np.stack([ca*(X+d)+sd*g(xc),sa*(Y+d)+g(yc),Z],-1)
        Z,A=np.meshgrid(z,a,indexing='ij');gr=.055
        wl=mat('운동화',rough=.42,attr='Col',spec=.4,coat=.12,bump=[('noise',90,.18,.004),('noise',9,.18,.02)]);sol=mat('밑창',(.56,.55,.52),.6,bump=[('noise',60,.2,.006)]);so2=mat('밑창띠',(.13,.135,.15),.7);lac=mat('끈',(.60,.59,.565),.75,bump=[('noise',150,.5,.006)]);eym=mat('고리',(.30,.31,.33),.35,metal=1);SC=1.17
        for sd in (-1,1):
            v=pants(A,Z,sd);col=pants(A,Z,sd,col=True);r=[]
            for dz,k in ((-.012,.985),(-.010,.94),(.08,.92),(.25,.88)): b=v[-1].copy();m=b.mean(0);b[:,:2]=(b[:,:2]-m[:2])*k+m[:2];b[:,2]+=dz;r.append(b)
            v=np.concatenate([v,np.array(r)]);n=len(v);v=v.reshape(-1,3);nv=len(v);F=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(n-1) for j in range(na)];CL=np.r_[col,np.tile(D0,(4*na,1))];lp=empty('lp',(0,0,0),s.root);th=empty('thigh',(0,0,0),lp);sh=empty('shin',(0,0,0),th)
            # 박음질(점선): 밑단 두 줄·옆솔기·앞주머니. 바지와 같은 그물에 넣어 함께 휜다
            S=[];an=0 if sd>0 else np.pi
            def dash(c,L=.030,G_=.017,rad=.0042):
                g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];t=0.
                while t<g[-1]-L: tt=np.linspace(t,t+L,4);S.append(tube(np.stack([np.interp(tt,g,c[:,i]) for i in range(3)],1),np.full(4,rad),5));t+=L+G_
            aa=np.linspace(0,2*np.pi,240);dash(pants(aa,np.full(240,-4.775),sd,.004));zz=np.linspace(-2.42,-4.76,500)
            for ds in (-.075,.120): dash(pants(np.full(500,an-sd*ds),zz,sd,.004))
            t=np.linspace(0,1,80);dash(pants(an-sd*(1.02-.80*t**1.4),-2.36-.36*t**.75,sd,.005));dash(pants(an-sd*(.95-.80*t**1.4),-2.36-.32*t**.75,sd,.005))
            Sv,Sf=join(S);o=add_mesh('pants',np.r_[v,Sv],F+[tuple(i+nv for i in x) for x in Sf],jn,col=np.r_[CL,np.tile([.40,.205,.070],(len(Sv),1))],parent=lp);V0=np.r_[v,Sv]
            # 운동화 (발끝 -y)
            def shoe(P):
                Q=P;d=ell(Q,(0,-.39,-5.000),(.250,.335,.165));d=smin(d,ell(Q,(0,.05,-4.985),(.222,.31,.215)),.14);sf=np.maximum(np.hypot(Q[:,0]/.205,(Q[:,1]-.06)/.255)*.23-.23,np.maximum(Q[:,2]+4.77+.10*(Q[:,1]-.1),-Q[:,2]-5.0));d=smin(d,sf,.12);d=smin(d,ell(Q,(0,-.22,-4.845),(.130,.25,.115),(.42,0,0)),.09);return smax(d,-(Q[:,2]+5.095),.01)
            def sole(P):
                x=P[:,0]/(.272-.030*np.exp(-((P[:,1]+.08)/.16)**2));y=(P[:,1]+.20)/.575;o_=(np.abs(x)**2.6+np.abs(y)**2.8)**(1/2.6)-1;up=.030*ss(-.45,-.75,P[:,1])+.030*ss(.1,.35,P[:,1]);d=smax(o_*.26,np.abs(P[:,2]+5.120-up*.5)-.070-up*.5,.018);tr=.005*(np.sin(P[:,1]*52)>.25)*ss(-5.140,-5.155,P[:,2])*ss(-.10,-.02,o_*.26);return np.maximum(d+tr,-(P[:,2]+FT))
            v1,f1=mesh_sdf(shoe,(-.36,-.85,-5.15),(.36,.45,-4.60),.0150);x,y,zz=np.abs(v1[:,0]),v1[:,1],v1[:,2]
            toe=y+.50+.9*(x**2)-.15*(zz+4.95);hl=.17-y-.35*(zz+4.95);tong=np.maximum(x-(.066+.05*ss(-.40,-.05,y)),np.maximum(y+.02,-y-.455));eye=np.maximum(x-(.130+.05*ss(-.40,-.05,y)),np.maximum(y+.0,-y-.50));fox=zz+5.00-.05*ss(-.35,-.6,y)
            C0=np.array([.60,.592,.565]);col=np.tile(C0,(len(v1),1));mx=lambda c,k:col+(np.array(c)-col)*np.clip(k,0,1)[:,None];st=lambda d,w=.010:ss(w,-w,d)
            col=mx((.50,.495,.475),st(eye));col=mx((.44,.44,.43),st(tong));col=mx((.36,.36,.36),st(hl));col=mx((.50,.495,.475),st(fox)*(1-st(hl)));gv=np.maximum.reduce([groove(toe),groove(eye),groove(tong)*(y<-.05),groove(hl),groove(fox)]);sidep=np.abs(y+.13+.9*(zz+4.93))-.05;gv=np.maximum(gv,.55*groove(sidep,.008)*(eye>.03)*(fox>.02));col=col*(1-.60*gv)[:,None]
            c0=np.array([0,-.1,-4.98]);dr=v1-c0;dr/=np.linalg.norm(dr,axis=1)[:,None];v1=v1+dr*(.009*st(eye)*(1-st(tong))-.010*st(tong)+.006*st(-toe)*0-.009*gv)[:,None]
            bt=empty('boot',(sd*.42,.02,-5.2+5.2*SC),sh);bt.scale=(SC,)*3;bt.rotation_euler=(0,0,sd*.20);add_mesh('shoe',v1,f1,wl,col=col,parent=bt);add_mesh('sole',*mesh_sdf(sole,(-.34,-.85,-5.22),(.34,.45,-4.98),.0130),sol,parent=bt)
            aa=np.linspace(0,2*np.pi,140);sg=lambda c,e:np.sign(c)*np.abs(c)**e;S=tube(np.c_[.274*sg(np.cos(aa),2/2.5),.577*sg(np.sin(aa),2/2.6)-.20,np.full(140,-5.125)+.020*ss(-.45,-.75,.577*np.sin(aa)-.2)],np.full(140,.0085),6,False);add_mesh('line',*S,so2,parent=bt)
            v,f=mesh_sdf(lambda P:np.maximum(np.abs(np.hypot(P[:,0]/.150,(P[:,1]-.05)/.205)*.17-.17)-.030,np.abs(P[:,2]+4.80)-.05),(-.25,-.25,-4.88),(.25,.32,-4.72),.014);add_mesh('coll',v,f,mat('발목',(.36,.36,.36),.85),parent=bt)
            S=[];Ey=[]
            def srf(x,y,z): d=np.array([x,y,z])-np.array([0,.05,-4.99]);d/=np.linalg.norm(d);t=np.linspace(.08,.9,300);p=np.array([0,.05,-4.99])+d*t[:,None];g=shoe(p);return p[np.argmax(g>0)]
            LV=[(-.43,-4.85),(-.365,-4.81),(-.30,-4.77),(-.235,-4.73),(-.17,-4.70)];Lp=[[srf(x*(.098+.006*i),y,z)+np.array([x*.002,-.016,.014]) for x in (-1,1)] for i,(y,z) in enumerate(LV)]
            def lace(a0,b0,h=.030,rr=.0150): q0=srf(0,(a0[1]+b0[1])/2,(a0[2]+b0[2])/2+.02)+np.array([0,-h*.7,h]);t=np.linspace(0,1,18)[:,None];S.append(tube((1-t)**2*a0+2*(1-t)*t*(2*q0-(a0+b0)/2)+t*t*b0,np.full(18,rr),8))
            for i in range(len(LV)):
                for x in (0,1): v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.017,.017,.017)),(-.03,)*3,(.03,)*3,.007);Ey.append((v+Lp[i][x],f))
                lace(*Lp[i])
                if i<len(LV)-1: lace(Lp[i][0],Lp[i+1][1],.020,.0115);lace(Lp[i][1],Lp[i+1][0],.026,.0115)
            tp=srf(0,-.19,-4.70)+np.array([0,-.040,.035])
            for k in (-1,1): S.append(tube(bez([tp,tp+np.array([k*.13,-.05,.06]),tp+np.array([k*.19,-.09,-.05]),tp+np.array([k*.01,-.02,-.01])],22),np.full(22,.0125),8));S.append(tube(bez([tp,tp+np.array([k*.05,-.07,-.01]),tp+np.array([k*.09,-.12,-.05]),tp+np.array([k*.12,-.13,-.12])],16),np.full(16,.0115),8))
            v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.028,.022,.024)),(-.04,)*3,(.04,)*3,.008);S.append((v+tp,f));add_mesh('lace',*join(S),lac,parent=bt);add_mesh('eyl',*join(Ey),eym,parent=bt);s.legs.append((th,sh,o,V0,sd))
    def legpose(s,rx,lz,i):
        """바지는 뼈 두 개로 부드럽게 휜다(고관절은 윗도리 밑에서부터 서서히)"""
        th,sh,o,v,sd=s.legs[i];kb=min(1.35,(abs(rx) if rx<0 else .4*rx)*1.05+lz*1.35);hz,kz=-2.42,s.kn;ha=rx*1.25;up=lz*.55
        th.matrix_basis=Matrix.Translation((0,.05,hz+up))@Matrix.Rotation(ha,4,'X')@Matrix.Translation((0,-.05,-hz));sh.matrix_basis=Matrix.Translation((0,.05,kz))@Matrix.Rotation(kb,4,'X')@Matrix.Translation((0,-.05,-kz))
        w=ss(kz+.30,kz-.30,v[:,2])*kb;c,n=np.cos(w),np.sin(w);y,z=v[:,1]-.05,v[:,2]-kz;p=v.copy();p[:,1]=.05+c*y-n*z;p[:,2]=kz+n*y+c*z
        h=ss(-2.26,-2.86,v[:,2]);w=h*ha;c,n=np.cos(w),np.sin(w);y,z=p[:,1]-.05,p[:,2]-hz;p[:,1]=.05+c*y-n*z;p[:,2]=hz+n*y+c*z+up*h;setv(o,p)
    # ---------- 말려 올라간 두툼한 꼬리
    TN=64
    def tailc(s,sw,T):
        k=np.array([[0,0],[.28,-.05],[.76,.05],[1.18,.36],[1.34,.84],[1.14,1.26],[.74,1.40],[.42,1.18],[.46,.88]]);u=np.linspace(0,1,s.TN);kk=np.linspace(0,1,len(k));p=np.stack([np.interp(u,kk,k[:,i]) for i in (0,1)],1)
        for _ in range(26): p[1:-1]=.25*p[:-2]+.5*p[1:-1]+.25*p[2:]
        ph=1.22+sw*(.12+.42*u)+.05*np.sin(T*2.2-u*4)*u;droop=max(0,-sw*0);r=p[:,0];return np.stack([.05+r*np.sin(ph),.36+r*np.cos(ph)*.80,-2.44+p[:,1]*1.0-.10*abs(sw)*u],1)
    def tailr(s): u=np.linspace(0,1,s.TN);return .125*(.75+.5*np.sin(np.pi*np.clip(u*1.05,0,1))**.8)*np.sqrt(np.clip(1-((u-.94)/.065)**2*(u>.94),.02,1))
    def frames(s,c):
        T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];u=np.cross(T[0],[0,0,1.]);u/=np.linalg.norm(u);U=[u]
        for i in range(1,len(c)): u=U[-1]-T[i]*(U[-1]@T[i]);U.append(u/np.linalg.norm(u))
        U=np.array(U);return np.stack([T,U,np.cross(T,U)],1)
    def tailv(s,c,B): a=np.linspace(0,2*np.pi,22,endpoint=False);R=s.tailr();return (c[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*B[:,1][:,None]+np.sin(a)[None,:,None]*B[:,2][:,None])).reshape(-1,3)
    def tailmake(s,q):
        c=s.tailc(0,0);B=s.frames(c);v=s.tailv(c,B);n=s.TN;f=[(i*22+j,i*22+(j+1)%22,(i+1)*22+(j+1)%22,(i+1)*22+j) for i in range(n-1) for j in range(22)]+[tuple((n-1)*22+j for j in range(22))];s.tl=add_mesh('tail',v,f,mat('꼬리',tuple(WS*.8),.8),parent=s.root);tr=np.array([(a,b,d) for a,b,d,e in f[:-1]]+[(a,d,e) for a,b,d,e in f[:-1]])
        x=v[tr];nr=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);mid=np.repeat(c,22,0)[tr[:,0]]
        if (nr*(x.mean(1)-mid)).sum()<0: tr=tr[:,::-1]
        kd=cKDTree(c);col=lambda P:(lambda k,n_:(WS+(WH-WS)*np.clip(.65+.5*n_,0,1)[:,None])+(CM-WH)*(.35*k*np.clip(1+n_,0,1))[:,None])(ss(.35,.75,kd.query(P)[1]/n),noise(P,7,9))
        s.tf=Fur('tfur',v,tr,int(42000*q),lambda P:.27-.10*ss(.12,.0,kd.query(P)[1]/n),col,lambda P:B[kd.query(P)[1],0],s.root,rad=.0042/q**.5,seed=44,lie=.60,clump=.62,curl=.12);s.ti=kd.query(s.tf.P)[1];s.tc0,s.tB0=c,B;s.sw=None
    def tailpose(s,sw,T,dt):
        c=s.tailc(sw,T);B=s.frames(c);setv(s.tl,s.tailv(c,B));R=np.einsum('nki,nkj->nij',B,s.tB0)[s.ti]                                    # 뿌리마다 회전
        P=np.einsum('nij,nj->ni',R,s.tf.P-s.tc0[s.ti])+c[s.ti];return P,(lambda D:np.einsum('nij,nkj->nki',R,D))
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
        kn=max([s.spec(np.array(h,float),1 if i else -1)[4] for i,h in enumerate(q['hands']) if h is not None] or [0]);bend=q['bend']+.88*kn+.62*float(ss(.42,.55,q['pitch']));s.up.rotation_euler=(bend,q['lean'],0)
        lg=[list(l) for l in q['leg']]
        for i in (0,1):
            if lg[i][0]<0 and lg[1-i][0]==0: lg[1-i][0]=-.40*lg[i][0]                       # 한 발이 나가면 딛는 발은 뒤로
        for i,(rx,lz) in enumerate(lg): s.legpose(rx-(.40*kn if i==0 else 0),lz,i)
        s.fxpose(q['fx']);s.neck.location=(q['hx'],.06,NZ+q['hz']*.7);s.neck.rotation_euler=(q['pitch']-.55*bend,q['roll'],q['yaw']);s.jaw.rotation_euler=(jawa(q['jaw']),0,0)
        setv(s.head,face(s.hv,q,s.hw));bw=face(s.bw,{**q,'tilt':tuple(1.35*x for x in q['tilt'])},np.zeros(len(s.bw)))-s.bw;s.setc(s.bc,s.bP+bw.reshape(s.bP.shape))
        for i,(e,gz,ir,lu,ll,sd,lf,lc) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1))
            eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));s.lidfurpose(lf[0],eu);s.lidfurpose(lf[1],el);[s.setc(c,p) for c,(p,_) in zip(lc,s.lashP(eu,el,sd))]
        ea=q['ear'];ef=[]
        for i,(e,fr,sd,o,v0) in enumerate(s.ears): e.rotation_euler=(-.10-max(0,ea)*.15,sd*(.30+max(0,ea)*.60+min(0,ea)*.35),-sd*(.22-ea*.25));fk=.95*float(ss(.05,1.,ea));setv(o,s.earfold(v0,fk));ef.append(s.earfold(fr.P,fk,fr.D))
        b=1+.018*q['breath']
        for o,v0 in s.brs: v=v0.copy();m=ss(-2.1,-1.4,v[:,2])*ss(-.25,-.7,v[:,2]);v[:,0]*=1+(b-1)*m;v[:,1]*=1+(b-1)*1.8*m;setv(o,v)
        cb,nb=math.cos(bend),math.sin(bend);cg=q['curl'];cg=(cg,cg) if (cg is not None and np.isscalar(cg)) else cg;TG=[]
        for i,(a,cu,h1,fr,sd,po,pv,pw,h) in enumerate(s.arms):
            rest=q['hands'][i] is None;h0=np.array([sd*1.22,-.42,-2.42]) if rest else np.array(q['hands'][i],float);off,pole,fc,cr,_k=s.spec(h0,sd);hd=s.hmap(h0)+off
            if bend and not rest:                                                    # 숙인 만큼 되돌려 손을 무릎께에 둔다
                kt=np.array([-.66 if sd<0 else -.22,-.60 if sd<0 else -.74,-3.10]);hd=hd*(1-_k)+kt*_k;y,z=hd[1]-.05,hd[2]-HIP;r=np.array([hd[0],.05+cb*y+nb*z,HIP-nb*y+cb*z]);hd=hd*(1-_k)+r*_k
            if not rest: hd=hd*_k+s.push(hd,q['hx'],q['hz'])*(1-_k)
            TG.append((h0,pole,fc,cr,s.ck,hd))
        for i,(a,cu,h1,fr,sd,po,pv,pw,h) in enumerate(s.arms):
            h0,pole,fc,cr,ck,hd=TG[i]
            if cg is not None and not (fc[0]<.05 and fc[1]>.6): fc=np.full(3,float(cg[i]))+[0,.02,.05]
            hr=np.array(q['hrot'][i],float)*[1,1-.85*ck,1]+[0,0,-sd*.62*ck];v,_=s.armv(sd,hd,pole);setv(po,s.curl(pv,pw,fc));fr.now=s.curl(fr.P,fr.fw,fc,fr.D);setv(a,v);c,_=s.cuffv(sd,s._w);setv(cu,c);p,t=s._w;z=-Vector(t);y=Vector((0,1,0))
            if abs(z.y)>.97: y=Vector((0,1,.3))
            x=y.cross(z).normalized();y=z.cross(x);lo=float(ss(-1.9,-2.3,h0[2])*ss(.8,1.1,abs(h0[0])));M=Matrix((x,y,z)).transposed()@Matrix.Rotation(math.pi*s.flip(h0)*(-sd)-sd*.75*lo,3,'Z')@Euler(hr).to_matrix()@Matrix.Rotation(.55*cr,3,'X');h.matrix_basis=Matrix.Translation(Vector(p+t*.085))@M.to_4x4()
        tp,tr=s.tailpose(q['tail'],T,dt)
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);w=s.fw;a=jawa(q['jaw'])
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A);s.tf.update(tp,tr,W(s.root),**{**A,'gain':.6})
        for (e,fr,sd,o,v0),(P,D) in zip(s.ears,ef): fr.update(P,lambda _,D=D:D,W(e),**A)
        for a_ in s.arms: fr=a_[3];fr.update(fr.now[0],lambda D,fr=fr:fr.now[1],W(a_[2]),**{**A,'wind':.0})
