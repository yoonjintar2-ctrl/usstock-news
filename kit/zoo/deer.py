"""소곤수첩 — 사슴 여사님. tiger.py 와 같은 뼈대·같은 pose 키. 모양·옷·털은 전부 이 파일 안에서"""
from zoo import *
from scipy.spatial import cKDTree
TAN=np.array([.62,.295,.095]);TAL=np.array([.72,.385,.145]);CR=np.array([.95,.675,.315]);BR=np.array([.035,.018,.011]);ROSE=np.array([.78,.20,.12])
HS=.80;FT=5.20                                          # 기준 그림 비율: 머리(모자~턱) 23% · 상의 33% · 다리 44%
EY=(.425,-.36,-.09);ER=.25
# ---------- 머리 조각 (머리 원점 = 두개골 가운데, 1 = 화면 0.8)
def headsdf(P):
    Q=P.copy();Q[:,0]=np.abs(Q[:,0])
    d=ell(Q,(0,.10,.14),(.79,.80,.80));d=smin(d,ell(Q,(.34,-.13,-.36),(.49,.52,.47)),.22)
    d=smin(d,ell(Q,(0,-.52,-.28),(.20,.46,.34),(.45,0,0)),.20)                    # 콧등
    d=smin(d,ell(Q,(0,-.70,-.60),(.27,.44,.235)),.16)                             # 주둥이
    d=smin(d,ell(Q,(.12,-.88,-.63),(.16,.22,.14)),.08)
    d=smin(d,ell(Q,(.40,-.50,.17),(.27,.16,.09)),.12)                             # 눈두덩
    d=smin(d,ell(Q,(EY[0],EY[1]+.02,EY[2]),(ER*1.17,ER*1.12,ER*1.10)),.10)
    d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.22,EY[2]),(.245,.24,.20)),.05)
    d=smin(d,ell(Q,(0,-.60,-.79),(.29,.40,.145)),.16)                             # 아래턱
    z=P[:,2];r=.335-.09*ss(-1.25,-1.6,z)-.02*np.exp(-((z+1.15)/.2)**2);nk=(np.hypot(P[:,0],(P[:,1]-.12-.05*(z+1))*.95)-r);nk=np.maximum(np.maximum(nk,-z-1.62),z+.5);d=smin(d,nk,.13)
    return smax(d,-cav(P),.03)
def lipz(x): return -.765+1.05*np.clip(x,0,.4)**1.9
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lipz(x))-.044*np.clip(1.12-x/.31,.02,1),P[:,1]+.36),x-.325)
JP=np.array([0,-.10,-.62])
def jawW(P): x=np.abs(P[:,0]);zc=lipz(x);return ss(-.20,-.58,P[:,1])*ss(zc+.032,zc-.032,P[:,2])*ss(.60,.30,x)
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
J0,J1=-.066,.49
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=J0+q['jaw']*J1;c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.30,-.78,-.69),(.14,.32,.13));o+=g[:,None]*np.array([sd*.085,.05,.165])*q['smile']
        g=G(P,(sd*.52,-.45,-.36),(.24,.3,.16));o+=g[:,None]*np.array([sd*.03,-.055,.06])*max(0,q['smile'])
        g=G(P,(sd*.40,-.55,.20),(.27,.4,.12));o[:,2]+=g*.085*q['brow'][i];inn=np.clip((.42-sd*P[:,0])/.25,-1,1);o[:,2]+=g*inn*(.085 if q['tilt'][i]>0 else .125)*q['tilt'][i];o[:,1]-=g*.02*abs(q['tilt'][i])
        g=G(P,(sd*.52,-.40,-.48),(.28,.38,.24));o[:,0]+=sd*g*.11*q['puff'];o[:,1]-=g*.05*q['puff']
    return o
def headcol(P,brow=True):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,4,3);n2=noise(P,9,4);c=TAN+(TAL-TAN)*np.clip(.5+.45*n1,0,1)[:,None]
    fr=ss(.05,-.35,y);e=np.hypot((x-.43)/1.12,(z+.04)/1.05)
    br=ss(.30,.17,x+.03*n2-.10*ss(.0,.35,z))*ss(-.50,-.38,z)                        # 이마~콧등 황갈색
    eye=ss(.35,.25,e+.02*n2)*(1-br)*.88;low=(1-.75*ss(.56,.80,x)*ss(-.75,-.4,z))*ss(-.12,-.52,z+.05*n2+.55*np.clip(x-.45,0,1))*(1-br*.9)
    sm=ss(.38,.28,x)*ss(-.30,-.42,z)*ss(-.3,-.5,y)*(1-br);bd=ss(.22,-.22,y)
    nk=ss(-.93,-1.05,z);thr=ss(.255,.185,x+.02*n2)*ss(.10,-.05,y);k=np.maximum.reduce([eye*fr,low*bd*(1-nk),sm,thr*nk]);c=c+(CR*(1+.05*n2)[:,None]*(1-np.outer(nk,[-.03,.05,.16]))-c)*np.clip(k,0,1)[:,None]
    c=c+(TAN*.62-c)*(.55*ss(.18,.0,x+.02*n1)*ss(.12,.40,z)*fr)[:,None]                # 이마 가운데 짙은 결
    rs_=np.exp(-((x-.60)/.17)**2-((z+.37)/.125)**2)*ss(.1,-.15,y);c=c+(ROSE-c)*(.80*rs_)[:,None]
    ed=ss(.13,.04,np.abs(z-lipz(x)))*ss(.40,.30,x)*ss(-.6,-.8,y)*.25;c=c*(1-ed[:,None]);ll=ss(.030+.022*ss(.08,.2,x),.012,np.abs(z-lipz(x)))*ss(.330,.285,x)*ss(-.5,-.65,y);c=c+(np.array([.07,.018,.012])-c)*(.9*ll)[:,None];ph=ss(.022,.006,x)*ss(-.68,-.64,z)*ss(-.56,-.60,z)*ss(-.8,-.95,y);c=c*(1-.7*ph[:,None]);return c
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=.085+.05*ss(.45,.8,x)*ss(.1,-.4,z)*ss(-.95,-.6,z);L=L*(1-.52*ss(-.35,-.75,y));L=L+.055*ss(-.90,-1.1,z)*ss(.0,-.2,y)
    e=np.hypot(x-EY[0],z-EY[2]);L*=1-.55*ss(.42,.27,e)*ss(.0,-.3,y);L*=1-.5*bandm(P);return np.maximum(L,.026)
def headflow(P): x=np.abs(P[:,0]);F=P-np.array([0,-1.05,-.42]);F[:,0]*=1.2;F[:,2]+=-.3*ss(.4,.8,x);nk=ss(-.85,-1.05,P[:,2])[:,None];return F*(1-nk)+np.array([0,.1,-1.])*nk
# 챙 모자 띠의 자리: 기운 고리
HA=-.27;HZ=.50
def hatlocal(P): c,n=math.cos(HA),math.sin(HA);y,z=P[:,1]-.08,P[:,2]-HZ;return np.c_[P[:,0],c*y+n*z,-n*y+c*z]
def bandm(P): h=hatlocal(P);return ss(-.17,-.12,h[:,2])*ss(.20,.15,h[:,2])*ss(-.2,0.,P[:,2])
# ---------- 옷 단면표
def smooth_tab(z,v,n=400,it=60):
    zz=np.linspace(z[0],z[-1],n);o=np.interp(-zz,-np.array(z),v)
    for _ in range(it): o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
    return zz,o
TZ=[-.02,-.16,-.28,-.42,-.58,-.82,-1.06,-1.34,-1.62,-1.90,-2.10,-2.20]
_zz,_rx=smooth_tab(TZ,[.34,.44,.56,.65,.665,.625,.575,.555,.625,.705,.750,.758]);_,_ry=smooth_tab(TZ,[.30,.33,.37,.41,.455,.500,.465,.425,.455,.500,.525,.530]);_,_yc=smooth_tab(TZ,[.10,.09,.08,.065,.05,.03,.04,.06,.06,.055,.05,.05])
def torso(A,Z,detail=True):
    """몸통 겉면. A 각도(앞=-90°), Z 높이 → 점"""
    f=lambda t:np.interp(-Z,-_zz,t);rx,ry,yc=f(_rx),f(_ry),f(_yc);ca,sa=np.cos(A),np.sin(A);d=np.zeros_like(Z)
    x=rx*ca;fr=np.clip(-sa,0,1);d=d+.055*np.exp(-((np.abs(x)-.25)/.20)**2-((Z+.80)/.22)**2)*fr**.5
    if detail:
        P=np.stack([ca*rx,sa*ry,Z],-1).reshape(-1,3);sh=Z.shape;w1=noise(P*np.array([1,1,2.2]),3.6,21,3).reshape(sh);w2=noise(P*np.array([1.2,1.2,.8]),7.5,22,2).reshape(sh)
        u=(-.50-Z)/.150+.10*w1;fq=u-np.floor(u);q=np.minimum(fq,1-fq);on=ss(-.50,-.56,Z)*ss(-2.06,-2.00,Z);d=d+on*(.012*(1-np.exp(-(q/.09)**2))-.008)         # 가로 누빔선
        d=d+on*.006*np.sin(P[:,0].reshape(sh)*70+9*w2)*np.exp(-(q/.16)**2)*ss(.10,.2,np.abs(x))
        ws=np.exp(-((Z+1.42)/.30)**2);d=d+.017*w1+.010*w2+.018*ws*np.sin(Z*23+4.2*w1+5*np.abs(x))*ss(.05,.25,np.abs(x))
        ps=np.abs(x)-(.36+.10*((Z+1.35)/.8)**2);d=d-.017*np.exp(-(ps/.013)**2)*ss(-.62,-.70,Z)*ss(-2.06,-2.0,Z)*(sa<0)                               # 세로 절개선
        d=d-.022*np.exp(-((Z+2.075)/.012)**2)+.012*ss(-2.075,-2.10,Z);d=d-.016*np.exp(-((Z+.56+.10*np.abs(x))/.012)**2)*ss(.04,.06,np.abs(x))
        d=d+.012*np.exp(-((np.abs(x)-.052)/.018)**2)*(sa<0)-.016*ss(.040,.028,np.abs(x))*(sa<0)                                                            # 지퍼 덮개
    dip=ss(-.75,-.02,Z)*np.exp(-((np.mod(A+np.pi/2+np.pi,2*np.pi)-np.pi)/.62)**2)
    return np.stack([ca*(rx+d),sa*(ry+d)+yc,Z-.40*dip],-1)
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
        s.root=empty('root');s.neck=empty('neck',(0,.06,.0),s.root);s.neck.scale=(HS,)*3;s.hd=empty('head',(0,-.10,1.03),s.neck);s.hs=[]
        v,f=mesh_sdf(headsdf,(-1.05,-1.35,-2.0),(1.05,1.1,1.1),.021/(1 if q>.5 else .8));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.002,0,1)/.007)*(v[:,1]<-.34);col=headcol(v)*.88;col=col+(np.array([.17,.022,.022])-col)*np.clip(inn*1.4,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        # 앞면 깊이표(눈썹·눈물이 얼굴에 붙도록)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(v[:,2]>-1.1)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]])
        ms=lambda P:(cav(P)>.010)*(ell(np.c_[np.abs(P[:,0]),P[:,1:]],EY,(ER*1.03,)*3)>.0)*(ell(P,(0,-1.13,-.545),(.135,.12,.095))>0)*(1-.9*bandm(P))
        dens=lambda P:ms(P)*(1+1.5*ss(-.2,-.7,P[:,1]))
        s.fur=Fur('hfur',v,f,int(230000*q),headlen,headcol,headflow,s.hd,mask=dens,rad=.0030/q**.5,clump=.38,curl=.10,lie=lambda P:.70+.12*ss(-.4,-.8,P[:,1]));s.fw=jawW(s.fur.P)
        s.brows(q);s.earmake(q);s.nosemouth();s.eyemake(q);s.hat();s.body(q);s.armsmake(q);s.legsmake();s.fxmake()
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def hair(s,name,P,rad,m,parent):
        """P (n,K,3) 가닥 묶음"""
        n,K=P.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*n);cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(rad,(n,K)).astype('f').ravel())
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(m);return cu
    def setc(s,cu,P): cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());cu.update_tag()
    # ---------- 눈썹
    def brows(s,q):
        r=np.random.default_rng(8);n=420;K=5;P=[];t=np.linspace(0,1,K)
        for sd in (-1,1):
            u=r.random(n);w=r.normal(size=n)*.30;th=.024*np.sin(np.pi*np.clip(u*.92+.10,0,1))**.7;x=.235+.35*u;z=.215+.105*np.sin(np.pi*(u*.72+.10))-.075*u**2+w*th
            dx=.075*r.uniform(.8,1.2,n);X=x[:,None]+dx[:,None]*t;Z=z[:,None]+(.018-.055*u)[:,None]*t;Y=s.surf(X.ravel(),Z.ravel()).reshape(X.shape)-.034-.012*np.sin(t*np.pi);P.append(np.stack([sd*X,Y,Z],-1))
        s.bP=np.concatenate(P);s.bw=np.repeat(np.concatenate(P)[:,:1],K,1).reshape(-1,3);s.bc=s.hair('brow',s.bP,.0062*np.array([1,1,.9,.65,.15]),mat('눈썹',(.022,.010,.007),.6),s.hd)
    # ---------- 귀
    def earmake(s,q):
        s.ears=[];EL=1.14
        wf=lambda t:.325*np.clip(np.sin(np.pi*np.clip(t,0,1)**.92),0,1)**.66*(1-.10*t)+.015
        for sd in (-1,1):
            e=empty('ear',(sd*.44,.12,.60),s.hd)
            def b(P,sd=sd):                                       # 잎 모양 컵: 뒤가 둥글고 앞이 파임
                t=(P[:,2]+.10)/(EL+.12);w=wf(t);xx=P[:,0]-sd*.05*np.sin(np.pi*np.clip(t,0,1));o=np.hypot(xx/w,(P[:,1]-.02)/(w*.62+.02));d=(o-1)*w*.62;d=np.maximum(d,np.maximum(-P[:,2]-.10,P[:,2]-EL-.02))
                wi=np.maximum(w-.052,.004);i=(np.hypot(xx/wi,(P[:,1]+.20*w/.27+.03)/(wi*.98+.01))-1)*wi*.8;i=np.maximum(i,.10-P[:,2]);d=smax(d,-i,.035);return smax(d,-(P[:,1]+.055+.05*np.cos(xx*6)),.03)
            v2,f2=mesh_sdf(b,(-.5,-.4,-.2),(.5,.4,1.24),.017)
            def ic(P,sd=sd): t=(P[:,2]+.10)/(EL+.12);w=np.maximum(wf(t)-.045,.01);xx=P[:,0]-sd*.05*np.sin(np.pi*np.clip(t,0,1));return ss(1.02,.90,np.abs(xx)/w)*ss(.06,.16,P[:,2])*ss(.075,.045,P[:,1]-.02-.10*(1-(xx/w)**2)*0)*ss(EL-.02,EL-.10,P[:,2])
            vn=lambda v,f:(lambda T,N:(lambda o:[np.add.at(o,f[:,k],N) for k in range(3)] and o)(np.zeros_like(v)))(0,np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]))
            nn=vn(v2,f2);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;kd=cKDTree(v2);ff=lambda P,kd=kd,nn=nn:ss(.10,-.25,nn[kd.query(P)[1],1])
            I=lambda P,ic=ic,ff=ff:ic(P)*ff(P);PK=np.array([.56,.23,.165]);PF=np.array([.86,.67,.48])
            edge=lambda P,sd=sd:(lambda t,xx:ss(.62,.95,np.abs(xx)/np.maximum(wf(t)-.045,.01)))((P[:,2]+.10)/(EL+.12),P[:,0]-sd*.05*np.sin(np.pi*np.clip((P[:,2]+.10)/(EL+.12),0,1)))
            def cf(P,I=I): k=I(P);c=TAN+(TAL-TAN)*np.clip(.5+.5*noise(P,5,6),0,1)[:,None];c=c*(1-.45*ss(.80,1.08,P[:,2]))[:,None];inn=PK+(PF-PK)*np.clip(edge(P)+.75*ss(.35,.12,P[:,2])+.10*noise(P,9,2),0,1)[:,None];return c+(inn-c)*k[:,None]
            add_mesh('ear',v2,f2,mat('귀',rough=.65,attr='Col',spec=.25,sss=.15),col=cf(v2)*.8,parent=e)
            fr=Fur('efur',v2,f2,int(40000*q),lambda P,I=I:.044+I(P)*(-.022+.17*np.clip(edge(P)+.6*ss(.40,.15,P[:,2]),0,1)*ss(.98,.7,P[:,2])),cf,lambda P,I=I,sd=sd:np.c_[-.9*np.sign(P[:,0]-sd*.05)*I(P)*ss(.02,.12,np.abs(P[:,0]-sd*.05)),0*P[:,0],np.ones(len(P))],e,rad=.0034/q**.5,seed=5+sd,mask=lambda P,I=I:1-.25*I(P)*(1-edge(P)),lie=.70,clump=.45);s.ears.append((e,fr,sd))
    # ---------- 코·입
    def nosemouth(s):
        A=lambda P:np.c_[np.abs(P[:,0]),P[:,1:]]
        nz=lambda P:smax(smin(smin(ell(A(P),(.068,-1.135,-.515),(.088,.085,.062)),ell(P,(0,-1.13,-.575),(.066,.075,.065)),.07),ell(P,(0,-1.10,-.50),(.12,.085,.045)),.03),-ell(A(P),(.083,-1.215,-.548),(.034,.045,.019),(0,.45,0)),.018)
        v,f=mesh_sdf(nz,(-.28,-1.35,-.75),(.28,-.9,-.35),.0095);add_mesh('nose',v,f,mat('코',(.017,.012,.011),.30,bump=[('noise',60,.22,.008)],coat=.55,spec=.5),parent=s.hd)
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.60,-.825),(.185,.37,.055)),-ell(P,(0,-.75,-.75),(.016,.4,.04)),.05),(-.35,-1.15,-1.),(.35,-.1,-.6),.016);add_mesh('tongue',tv-JP,tf,mat('혀',(.62,.14,.14),.36,sss=.3,coat=.35),parent=s.jaw)
        # 윗니: 낮고 둥근 한 줄(입을 크게 벌릴 때만 보임)
        tm=mat('이',(.88,.84,.76),.22,coat=.4,sss=.1);T=[]
        for i in range(8):
            a=(i-3.5)*.19;x=.20*math.sin(a);y=-.70-.20*math.cos(a);T.append(mesh_sdf(lambda P:box(P,(0,0,0),(.0185,.014,.036),.013),(-.03,-.03,-.05),(.03,.03,.05),.007)[0:2]);v,f=T[-1];c,n=math.cos(a),math.sin(a);T[-1]=(np.c_[v[:,0]*c-v[:,1]*n+x,v[:,0]*n+v[:,1]*c+y,v[:,2]+float(lipz(abs(x)))+.066],f)
        add_mesh('teeth',*join(T),tm,parent=s.hd)
    # ---------- 눈
    def eyemake(s,q):
        s.eyes=[];wm=mat('흰자',(.90,.87,.83),.12,coat=.6,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.73
        lidm=mat('눈꺼풀',(.72,.46,.24),.7,sheen=.4,bump=[('noise',38,.4,.015)]);lash=mat('속눈썹',(.006,.004,.004),.45);gl=mat('눈빛',(1,.97,.93),.3,emit=2.6)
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
        for p,co in ((.64,(.040,.013,.005,1)),(.82,(.120,.036,.009,1)),(.93,(.045,.013,.005,1)),(.98,(.010,.005,.004,1)),(1.,(.02,.013,.01,1))): x=e.new(p);x.color=co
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
        u=np.linspace(-1,1,s.NU);o=u*sd;U=.56-(lu+.30)*(.915 if lu>-.30 else .36);Lw=-.60+(ll+.55)*.34;g=np.clip(1-np.abs(u-.04*sd)**2.6/.70,0,1)**.62
        mid=-.10+.17*o+.10*np.clip(o,0,1)**2;arc=cu*(.40*(1-u*u)-.12);t=-tilt*o*(.22 if tilt>0 else .30);el=mid+(Lw-mid)*g+arc*.8+t*.5;eu=mid+(U-mid)*g+arc+t*(1+.0*g)+.05*g*(1-o*.6);return np.maximum(eu,el+.012),el
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO;top=1.45*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (ER*1.085,ER*1.030):
            R_=R-(ER*.03)*(w>.97)*(R>ER*1.05)+(ER*.022*np.exp(-((w-.80)/.07)**2)*(-1) if k>0 and R>ER*1.05 else 0);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lashP(s,eu,sd):
        """아이라인 1줄 + 굽은 속눈썹 9올. 눈꺼풀 끝을 따라다닌다"""
        ul=np.linspace(-1,1,s.NU);sp=lambda la,lo,R:np.stack([R*np.cos(la)*np.sin(lo),-R*np.cos(la)*np.cos(lo),R*np.sin(la)],-1)
        o=np.linspace(-.84,.93,40);u=o*sd;la=np.interp(u,ul,eu);wing=np.clip((o-.72)/.21,0,1);ln=sp(la+.012+.13*wing**2,u*s.LO*(1+.05*wing),ER*(1.085+.05*wing));r1=np.interp(o,[-.84,-.6,0,.6,.82,.93],[.002,.007,.0125,.0165,.013,.002]);K=8;t=np.linspace(0,1,K)[:,None];L=[]
        for i,oo in enumerate(np.linspace(.26,.90,7)):
            uu=oo*sd;la=float(np.interp(uu,ul,eu));p=sp(la+.01,uu*s.LO,ER*1.085);up=np.array([sd*(.35+.75*oo),-.62+.25*oo,.10]);up/=np.linalg.norm(up);le=.070+.045*oo;L.append(p+up*le*t*(1-.28*t)+np.array([sd*.030,.0,.085])*t**2*(.6+.5*oo))
        return (ln[None],r1),(np.array(L),np.linspace(.0085,.0012,K))
    def lidfur(s,e,sd,q):
        out=[];eds=s.edges(.75,-.55,0,0,sd);F=s.lid()
        for k,ed in ((1,eds[0]),(-1,eds[1])):
            v=s.lidv(k,ed);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)]);f=f[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            c0=TAL*.5+CR*.5 if k>0 else CR*.95;fr=Fur('lid',v,tr,int(5200*q),lambda P:.030+0*P[:,0],lambda P,c0=c0:c0+0*P,lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0030/q**.5,seed=60+k+sd,lie=.78,clump=.2)
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,ed);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k;out.append(fr)
        return out
    def lidfurpose(s,fr,ed):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.085;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    # ---------- 챙 모자
    def hat(s):
        h=empty('hat',(0,.08,HZ),s.hd);h.rotation_euler=(HA,0,0);na=220;a=np.linspace(0,2*np.pi,na,endpoint=False)
        def skull(A,z):                                   # 기운 좌표에서 두개골 겉면까지 거리(+여유)
            c,n=math.cos(HA),math.sin(HA);lo=np.zeros_like(A)+.3;hi=lo*0+1.2
            for _ in range(26):
                m=(lo+hi)/2;p=np.stack([m*np.cos(A),m*np.sin(A),z],-1).reshape(-1,3);w=np.c_[p[:,0],c*p[:,1]-n*p[:,2]+.08,n*p[:,1]+c*p[:,2]+HZ];d=ell(w,(0,.10,.14),(.79,.80,.80)).reshape(A.shape);hi=np.where(d>0,m,hi);lo=np.where(d>0,lo,m)
            return lo
        pr=[(-.155,.015),(-.165,.045),(-.15,.062),(-.125,.058)]+[(z,.060+.012*(1-(z/.13)**2)) for z in np.linspace(-.11,.13,22)]+[(.150,.058),(.165,.062),(.180,.045),(.175,.015),(.15,.010),(-.14,.010)]
        z=np.array([p[0] for p in pr]);o=np.array([p[1] for p in pr]);Z,A=np.meshgrid(z,a,indexing='ij');R=skull(A,Z)+o[:,None];v=np.stack([R*np.cos(A),R*np.sin(A),Z],-1).reshape(-1,3);n=len(z);f=[(i*na+j,i*na+(j+1)%na,((i+1)%n)*na+(j+1)%na,((i+1)%n)*na+j) for i in range(n) for j in range(na)]
        # 띠 무늬: 붓자국 같은 소용돌이(글자 아님)
        an=np.arctan2(v[:,1],v[:,0]);p2=np.c_[an*1.6,v[:,2]*2.2,0*an];w=noise(p2,3.2,12,2);sw=np.sin(noise(p2+np.c_[w,w,w]*.35,5.2,13,2)*9);k=ss(.15,.65,sw)*ss(.128,.105,np.abs(v[:,2]-.005));k2=ss(.35,.75,np.sin(noise(p2,7,15,2)*8+2))*ss(.128,.105,np.abs(v[:,2]-.005))
        c=np.array([.74,.60,.45])+0*v;c=c+(np.array([.50,.265,.165])-c)*(.62*k)[:,None];c=c+(np.array([.86,.78,.66])-c)*(.6*k2*(1-k))[:,None]
        add_mesh('band',v,f,mat('띠',rough=.8,attr='Col',sheen=.25,bump=[('noise',170,.35,.006)]),col=c,parent=h);cl=mat('챙',(.74,.61,.44),.8,sheen=.25,bump=[('noise',170,.35,.006),('noise',8,.18,.03)]);st=mat('모자실',(.50,.36,.23),.8)
        # 챙
        nu,nv=120,34;ph=np.linspace(-1,1,nu);t=np.linspace(0,1,nv);PH,TT=np.meshgrid(ph,t,indexing='ij');AA=-np.pi/2+PH*1.36;R0=skull(AA,0*AA-.13)+.045;ext=.60*np.clip(1-np.abs(PH)**2.7,0,1)**.62
        def brim(PH,TT,up): AA=-np.pi/2+PH*1.36;R0=skull(AA,0*AA-.13)+.045;ext=.60*np.clip(1-np.abs(PH)**2.7,0,1)**.62;R=R0+ext*TT;x=R*np.cos(AA);z=-.115-.12*TT*ext/.60-.13*(TT*ext/.6)**2-.30*np.abs(x)**2.2*(ext*TT/.6)+.02*np.sin(3*AA+1)*TT;return np.stack([x,R*np.sin(AA),z+up*(.017*np.sqrt(np.clip(1-((TT-.93)/.07)**2*(TT>.93),0,1)))],-1)
        a_,b_=brim(PH,TT,1),brim(PH,TT,-1);v=np.concatenate([a_.reshape(-1,3),b_.reshape(-1,3)]);f=[];N=nu*nv
        for i in range(nu-1):
            for j in range(nv-1): k=i*nv+j;f+=[(k,k+1,k+nv+1,k+nv),(N+k,N+k+nv,N+k+nv+1,N+k+1)]
            f.append((i*nv+nv-1,N+i*nv+nv-1,N+(i+1)*nv+nv-1,(i+1)*nv+nv-1))
        add_mesh('brim',v,f,cl,parent=h);S=[];pq=np.linspace(-.955,.955,230)
        for tt in (.96,.86,.80,.64,.48,.32):
            c=brim(pq,0*pq+tt,1.05);S.append(tube(c,np.full(230,.013 if tt==.96 else .0034),7,False)) 
        for zz in (-.118,.140):
            c0=skull(a,0*a+zz)+.066;L=np.stack([c0*np.cos(a),c0*np.sin(a),0*a+zz],-1);S.append(tube(np.r_[L,L[:1]],np.full(na+1,.0042),6,False))
        add_mesh('stit',*join(S),st,parent=h)
    # ---------- 윗도리
    def body(s,q):
        s.jm=mat('패딩',(.290,.043,.255),.58,sheen=.40,bump=[('noise',7,.22,.04),('noise',210,.16,.003)]);s.jd=mat('패딩안',(.150,.018,.165),.7,sheen=.3,bump=[('noise',20,.25,.02)]);s.lin=mat('안감',(.43,.165,.255),.85,sheen=.5,bump=[('noise',120,.35,.008),('noise',14,.3,.02)]);s.zt=mat('지퍼천',(.16,.055,.16),.8);s.zm=mat('지퍼쇠',(.36,.31,.34),.32,metal=1);s.pp=mat('배색',(.20,.13,.19),.7,sheen=.3);s.brs=[]
        nz,na=250,260;z=np.linspace(-.02,-2.20,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Z,A=np.meshgrid(z,a,indexing='ij');v=torso(A,Z)
        rim=[]                                             # 밑단: 안으로 말림
        for dz,k in ((-.025,.985),(-.030,.95),(.03,.92),(.16,.90)): b=v[-1].copy();b[:,:2]=(b[:,:2]-[0,.05])*k+[0,.05];b[:,2]+=dz;rim.append(b)
        v=np.concatenate([v,np.array(rim)]);nz+=4;v=v.reshape(-1,3);f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(nz-1) for j in range(na)];s.addb('torso',v,f,s.jm)
        # 앞면 길 → 표면 위 점·법선
        def on(x,z,off=0.):
            x=np.asarray(x,float);z=np.asarray(z,float);an=-np.pi/2+x*1.7
            for _ in range(12): p=torso(an,z,False);an=an+(x-p[:,0])/np.maximum(np.interp(-z,-_zz,_rx),.3)
            p=torso(an,z,False);e=1e-3;U=torso(an+e,z,False)-p;V=torso(an,z+e,False)-p;N=np.cross(U,V);N/=np.linalg.norm(N,axis=1)[:,None];N*=np.sign((N*(p-[0,.05,0])*[1,1,0]).sum(1))[:,None];return p+N*off,N
        s.on=on;zz=np.linspace(-.35,-2.215,170);c,N=on(0*zz,zz,.006);s.addb('ztape',*strip(c,N,.034,.010),s.zt);T=[]
        zz=np.linspace(-.36,-2.20,150);c,N=on(0*zz,zz,.016)
        for i in range(150): x=.0065*(1 if i%2 else -1);T.append((np.array([[x+dx*.013,c[i,1]+dy*.007,c[i,2]+dz*.0042] for dx in (-1,1) for dy in (-1,1) for dz in (-1,1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]))
        s.addb('teethz',*join(T),s.zm,False)
        p,_=on(np.zeros(1),np.array([-.37]),.03);p=p[0];s.addb('pull',*join([(lambda m:(m[0]+p,m[1]))(mesh_sdf(lambda P:np.minimum(box(P,(0,0,0),(.026,.016,.036),.010),smax(box(P,(0,-.016,-.095),(.019,.008,.058),.007),-box(P,(0,-.016,-.120),(.009,.03,.022),.004),.003)),(-.05,-.05,-.18),(.05,.05,.06),.0058))]),s.zm)
        # 옆 주머니 지퍼, 어깨 배색선, 가슴 바대
        for sd in (-1,1):
            t=np.linspace(0,1,60);x=sd*(.40+.13*t);zz=-1.30-.52*t;c,N=on(x,zz,.018);s.addb('pk',*strip(c,N,.022,.010),s.pp);c,N=on(x,zz,.028);s.addb('pk2',*strip(c,N,.0065,.006),s.zm);p=c[2];s.addb('pkp',*(lambda m:(m[0]+p,m[1]))(mesh_sdf(lambda P:box(P,(0,-.012,-.045),(.011,.006,.045),.005),(-.03,-.04,-.11),(.03,.03,.02),.0055)),s.zm)
            zz=-.25-.36*t;x=sd*(.40+.13*t**1.3);c,N=on(x,zz,.020);s.addb('strap',*strip(c,N,.015,.007),s.pp)
            zz=-.36-.24*t;c,N=on(0*t+sd*.215-sd*.02*t,zz,.02);c=c+np.outer(np.sin(t*np.pi)*.012,N[0]);s.addb('cord',*tube(c,np.full(60,.0085),9),s.pp);s.addb('tog',*(lambda m:(m[0]+c[-1],m[1]))(mesh_sdf(lambda P:ell(P,(0,0,-.01),(.017,.017,.032)),(-.03,-.03,-.06),(.03,.03,.04),.006)),s.zm)
        s.hood()
    def addb(s,name,v,f,m,smooth=True): o=add_mesh(name,np.asarray(v,float),f,m,smooth,parent=s.root);s.brs.append((o,np.asarray(v,float)));return o
    def hood(s):
        """앞이 V 로 열린 길(오른쪽 지퍼 끝 → 목 뒤 → 왼쪽)을 따라 단면을 훑는다"""
        def sweep(half,prof,sc,seed,wr=.012,n=260,bag=0.):
            h=np.array(half,float);full=np.r_[h,(h[:-1]*[-1,1,1])[::-1]];cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(full,axis=0),axis=1))];tt=np.linspace(0,cu[-1],n);c=np.stack([np.interp(tt,cu,full[:,i]) for i in range(3)],1)
            for _ in range(160): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
            u=tt/cu[-1];e=np.minimum(u,1-u)*2;T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];O=c-np.array([0,.10,0]);O[:,2]=0;O/=np.linalg.norm(O,axis=1)[:,None];fz=ss(.45,.05,e)[:,None];O=O*(1-fz)+(np.array([0,-1.,.25])+O*.35)*fz;O-=T*(O*T).sum(1)[:,None];O/=np.linalg.norm(O,axis=1)[:,None];U=np.cross(T,O);U*=np.sign(U[:,2:3]+1e-9)
            p=np.array(prof,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t2=np.linspace(0,t[-1],54);p=np.c_[np.interp(t2,t,p[:,0]),np.interp(t2,t,p[:,1])]
            for _ in range(6): p[1:-1]=.25*p[:-2]+.5*p[1:-1]+.25*p[2:]
            k=np.interp(e,*sc);v=c[:,None]+O[:,None]*(p[None,:,0]*k[:,None])[...,None]+U[:,None]*(p[None,:,1]*k[:,None])[...,None]
            B=ss(.55,1,e)[:,None]*np.exp(-((p[None,:,1]+.13)/.13)**2)*(p[None,:,0]>-.02);v[...,1]+=bag*B;v[...,2]-=bag*.5*B;w=noise(v.reshape(-1,3)*np.array([1,1,1.5]),5,seed,3).reshape(v.shape[:2]);v=v+(O[:,None]*w[...,None]*wr+U[:,None]*w[...,None]*wr*.5)
            m=len(p);return v,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]
        P=[(.030,-.475,-.47),(.15,-.455,-.33),(.32,-.36,-.20),(.48,-.19,-.09),(.585,.07,-.04),(.53,.35,-.02),(.30,.52,-.02),(0,.57,-.03)]
        v,f=sweep(P,[(-.01,-.25),(.075,-.16),(.115,-.06),(.100,.045),(.045,.105),(-.010,.095),(-.045,.03),(-.055,-.08),(-.05,-.24)],([0,.12,.35,.6,1],[.30,.50,.85,1.05,1.15]),5,.016,bag=.16);s.addb('hood',v.reshape(-1,3),f,s.jm)
        S=[tube(v[:,j]+0*v[:,j],np.full(len(v),.005),6) for j in (22,)];s.addb('hoodst',*join(S),s.jd)
        P2=[(.022,-.430,-.40),(.10,-.40,-.27),(.20,-.335,-.15),(.285,-.18,-.06),(.325,.06,-.01),(.27,.30,.02),(.14,.40,.03),(0,.425,.03)]
        v,f=sweep(P2,[(.03,-.20),(.030,-.05),(.022,.07),(.008,.098),(-.012,.085),(-.012,-.05),(-.01,-.20)],([0,.10,.3,.6,1],[.45,.85,1.,1.,1.]),9,.008);s.addb('collar',v.reshape(-1,3),f,s.lin)
        P3=[(.030,-.440,-.47),(.15,-.42,-.35),(.27,-.33,-.22),(.42,-.18,-.12),(.50,.07,-.08),(.45,.32,-.06),(.25,.46,-.05),(0,.50,-.05)]
        v,f=sweep(P3,[(.09,.09),(.05,.02),(.02,-.05),(-.01,-.20)],([0,.2,1],[.3,.7,1]),4,.01);s.addb('hoodin',v.reshape(-1,3),f,s.jd)
    # ---------- 팔·손
    L1,L2=.90,.86
    def armv(s,sd,hand,pole=None):
        sh=np.array([sd*.625,.055,-.50]);d=hand-sh;L=np.linalg.norm(d);mx=(s.L1+s.L2)*1.04
        if L>mx: hand=sh+d*mx/L;d=hand-sh;L=mx
        l1=s.L1*max(1,L/(s.L1+s.L2));l2=s.L2*max(1,L/(s.L1+s.L2));mn=.42
        if L<mn: d=d*mn/max(L,1e-3);hand=sh+d;L=mn
        t=d/L;A=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-A*A));pole=np.array([sd*.95,.55,-.65]) if pole is None else np.array(pole,float);pole=pole-t*(pole@t);pole/=np.linalg.norm(pole);el=sh+t*A+pole*hh;bend=hh/s.L1
        n=130;st=sh+np.array([-sd*.30,.0,.02]);k=np.array([st,sh,el,hand]);cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))];tt=np.linspace(0,cu[-1],n);c=np.stack([np.interp(tt,cu,k[:,i]) for i in range(3)],1)
        for it in range(150): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
        g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];tt=np.linspace(0,g[-1],n);c=np.stack([np.interp(tt,g,c[:,i]) for i in range(3)],1);u=(tt-cu[1])/(g[-1]-cu[1]);seg=56;a=np.linspace(0,2*np.pi,seg,endpoint=False)
        base=np.interp(u,[-.3,-.05,.12,.5,.85,1],[.10,.205,.232,.212,.206,.198]);R=base[:,None]*np.ones(seg);x=u*11.5;fq=x-np.floor(x);qq=np.minimum(fq,1-fq);pf=1-np.exp(-(qq/.16)**2);on=ss(.02,.08,u)*ss(1.0,.96,u);R+=((.006*pf-.004)*on)[:,None]
        U=u[:,None];R+=on[:,None]*(.013*np.sin(a*2+U*13+sd)+.010*np.sin(a*3-U*24+2+1.5*np.sin(U*9))+.004*np.sin(a*7+U*17));eb=np.exp(-((U-.51)/.13)**2);R+=(.005+.022*bend)*eb*np.sin(U*88+1.6*np.sin(a+1));R+=.006*ss(.70,.95,U)*np.sin(U*75+1.3*np.sin(a*2+sd))
        R[0]*=.2;v,f=tube(c,R,seg);t=c[-1]-c[-5];s._w=(c[-1],t/np.linalg.norm(t));return v,f
    def cuffv(s,sd,w):
        p,t=w;l=np.array([-.05,-.03,0,.035,.07,.10,.115,.115,.09,.02]);r=np.array([.195,.212,.214,.205,.203,.206,.196,.175,.165,.155]);c=p+t*l[:,None];a=np.linspace(0,2*np.pi,90,endpoint=False);k=np.interp(l,[-.03,.02,.09,.115],[.2,1,1,.3]);R=r[:,None]*(1+.028*k[:,None]*np.sin(a*24+.6*np.sin(a*3)));u=np.cross([t],[[0,1,.01]])[0];u/=np.linalg.norm(u);w_=np.cross(t,u);v=(c[:,None]+R[...,None]*(np.cos(a)[None,:,None]*u+np.sin(a)[None,:,None]*w_)).reshape(-1,3);n=len(l)
        return v,[(i*90+j,i*90+(j+1)%90,(i+1)*90+(j+1)%90,(i+1)*90+j) for i in range(n-1) for j in range(90)]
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
    SP=[((.72,-1.62,-1.42),(.30,.09,.12),(.04,-.06,-.10),(.10,.45,-1.),(0,0,0)),            # 손사래
        ((.98,-1.82,-.98),(.2,.10,.16),(-.06,.0,-.27),(.55,.35,-1.),(.08,.08,.08)),          # 귓속말
        ((.80,-1.30,-.90),(.12,.12,.12),(.17,.05,.38),(1.4,.1,-.5),(.1,.1,.1)),               # 어지러움(관자놀이)
        ((.80,-1.42,-1.52),(.10,.10,.12),(.08,.0,.27),(1.1,.3,-.7),(.45,.45,.45)),            # 눈물
        ((1.12,-1.20,-1.95),(.08,.10,.16),(-.06,.60,-.36),(1.6,.75,-.1),(.6,.65,.7)),         # 허리에 손
        ((.42,-1.62,.28),(.15,.15,.25),(.37,.20,-.38),(1.6,.25,-.35),(.05,.05,.05)),                  # 이마 탁
        ((1.95,-1.15,-.95),(.22,.15,.2),(.18,-.05,.02),(.3,.3,-1.),(0,1.05,1.1)),             # 가리키기
        ((.36,-1.64,-1.30),(.10,.08,.12),(.02,.0,-.02),(.9,.5,-.7),(.1,.85,.95))]             # 턱 괴기
    def spec(s,p,sd):
        off=np.zeros(3);pole=np.array([.95,.55,-.65]);cu=np.array([.10,.13,.17]);ax=abs(p[0])
        for c,w,o,pl,cr in s.SP:
            k=math.exp(-(((ax-c[0])/w[0])**2+((p[1]-c[1])/w[1])**2+((p[2]-c[2])/w[2])**2)**1.5)*(p[0]*sd>0);off+=k*np.array(o)*[sd,1,1];pole=pole*(1-k)+np.array(pl)*k;cu=cu*(1-k)+np.array(cr)*k
        s.ck=math.exp(-((p[1]+1.48)/.07)**4-((p[2]+1.72)/.09)**4)*float(ss(.75,.6,ax))*(p[0]*sd>0);off+=s.ck*np.array([.075*sd,-.14,.02]);pole=pole*(1-s.ck)+np.array([.42,.4,-1.])*s.ck;cu=cu*(1-s.ck)
        kn=float(ss(-2.72,-2.95,p[2]));cr=float(ss(.02,.12,-p[0]*sd))*(1-kn);off[1]+=.10*cr;off+=kn*np.array([-.10-.10*(sd<0)+.04*(sd>0),-.12,.35]);return off,pole*[sd,1,1],cu+.2*cr+.25*kn,cr,kn
    def armsmake(s,q):
        s.arms=[]
        for sd in (-1,1):
            v,f=s.armv(sd,np.array([sd*1.0,-.1,-2.0]));a=add_mesh('arm',v,f,s.jm,parent=s.root);cv,cf=s.cuffv(sd,s._w);cu=add_mesh('cuff',cv,cf,s.jm,parent=s.root);h=empty('hand',(0,0,0),s.root)
            # 손등·손가락 세 개 + 엄지. 끝은 짙은 발굽
            FN=[(( .092,-.005,-.225),( .100,-.005,-.395),( .096,.012,-.520)),((.000,-.012,-.240),(.000,-.012,-.425),(.000,.010,-.560)),((-.092,-.005,-.225),(-.100,-.005,-.395),(-.096,.012,-.510))];TH=((-sd*.095,.02,-.10),(-sd*.180,.040,-.200),(-sd*.172,.062,-.310))
            def cap(P,p,r0,r1): 
                d=1e9*np.ones(len(P));p=[np.array(x) for x in p];rr=[r0,(r0+r1)/2+.004,r1]
                for i in range(2): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),.012)
                return d
            def pw(P,sd=sd):
                d=smin(ell(P,(0,0,-.155),(.148,.092,.165)),ell(P,(0,0,-.0),(.115,.095,.16)),.06);fg=np.minimum.reduce([cap(P,p,.047,.037) for p in FN]);d=smin(d,fg,.022);return smin(d,cap(P,TH,.056,.040),.04)
            def dk(P): return np.maximum(ss(-.385,-.455,P[:,2]),ss(-.225,-.265,P[:,2])*ss(.125,.145,-sd*P[:,0]))
            v2,f2=mesh_sdf(pw,(-.28,-.16,-.65),(.28,.18,.16),.0115);pc=lambda P,dk=dk:(lambda c:c+(BR*1.6-c)*dk(P)[:,None])(TAN+(TAL-TAN)*np.clip(.5+.5*noise(P,8,3),0,1)[:,None])
            po=add_mesh('paw',v2,f2,mat('손',rough=.45,attr='Col',spec=.35),col=pc(v2)*(.75+.0*dk(v2))[:,None],parent=h);fr=Fur('pfur',v2,f2,int(15000*q),lambda P,dk=dk:.036-.020*dk(P),pc,lambda P:np.array([0,.0,-1.])+0*P,h,mask=lambda P,dk=dk:(1-.85*ss(.5,1,dk(P)))*ss(.08,.03,P[:,2]),rad=.0030/q**.5,seed=20+sd,lie=.82);fr.fw=s.fingw(fr.P,sd);s.arms.append((a,cu,h,fr,sd,po,v2,s.fingw(v2,sd)))
    # ---------- 바지·등산화
    def legsmake(s):
        kh=mat('바지',(.225,.160,.088),.86,sheen=.30,bump=[('noise',190,.28,.004),('noise',6,.25,.03)]);ks=mat('바지실',(.135,.080,.038),.85);s.legs=[];s.kn=-3.62;s.hipz=-2.10
        v,f=mesh_sdf(lambda P:ell(P,(0,.05,-2.18),(.60,.40,.33)),(-.8,-.5,-2.6),(.8,.6,-1.75),.04);add_mesh('pel',v,f,kh,parent=s.root)
        nz,na=300,132;z=np.linspace(-2.02,-4.72,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Zt=[-2.02,-2.3,-2.6,-2.95,-3.3,-3.62,-3.95,-4.3,-4.6,-4.72]
        _z,rx=smooth_tab(Zt,[.29,.340,.356,.335,.310,.300,.298,.296,.302,.300],300,20);_,ry=smooth_tab(Zt,[.34,.395,.400,.365,.33,.31,.31,.315,.335,.335],300,20);_,xc=smooth_tab(Zt,[.355,.365,.375,.385,.390,.390,.392,.395,.40,.40],300,20);_,yc=smooth_tab(Zt,[.05,.04,.03,.02,.0,-.02,.02,.05,.05,.05],300,20)
        def pants(A,Z,sd,off=0.,det=True):
            g=lambda t:np.interp(-Z,-_z,t);o=np.cos(A)*sd;ca,sa=np.cos(A),np.sin(A);X,Y=g(rx),g(ry);d=0*Z+off
            if det:
                P=np.stack([ca*.35+sd*3,sa*.35,Z],-1).reshape(-1,3);w=noise(P*np.array([1,1,1.5]),4.2,41,3).reshape(Z.shape);w2=noise(P,9,42,2).reshape(Z.shape);kn=np.exp(-((Z+3.62)/.20)**2);an=ss(-4.05,-4.45,Z);cr=np.exp(-((Z+2.50)/.14)**2)*ss(-.1,.8,-o)
                fold=lambda v:1-np.abs(np.sin(v))**.55
                d=d+.014*w+.010*w2-.026*kn*fold(Z*13+2.2*w+.9*o+sa)*ss(-1.0,.2,-np.abs(sa)+.9)+.004-.034*an*fold(Z*12.5+1.6*w+1.2*np.sin(A+sd))-.016*(1-an)*ss(-2.9,-3.2,Z)*fold(Z*7+3*w+o*1.6)-.022*cr*fold(Z*17+2.4*sa+1.5*w)
                d=d+.014*np.exp(-((A-1.5*np.pi)*X/.035)**2)*ss(-2.3,-2.6,Z)                                                         # 앞주름(다림선)
                d=d-.013*np.exp(-((Z+4.645)/.008)**2)+.006*ss(-4.645,-4.66,Z)-.012*np.exp(-((o*1.0+sa*.0-1)/.0006)**2)
                # 옆 주머니
                s_=(np.mod(A-(0 if sd>0 else np.pi)+np.pi,2*np.pi)-np.pi)*(1 if sd>0 else -1);u=(s_+.42)*.35;pz=(Z+3.02);e=lambda x,h:ss(h+.006,h-.006,np.abs(x));bx=e(u,.205)*e(pz,.265);fl=e(u,.218)*e(pz-.205,.072);d=d+.030*bx+.024*fl-.010*np.exp(-(u/.012)**2)*bx*(1-fl);d=d-.008*(e(u,.190)-e(u,.181))*bx*(1-fl)-.008*(np.exp(-((pz-.146)/.004)**2))*fl
            return np.stack([ca*(X+d)+sd*g(xc),sa*(Y+d)+g(yc),Z],-1)
        Z,A=np.meshgrid(z,a,indexing='ij');lea=mat('가죽',(.235,.088,.034),.52,coat=.10,bump=[('noise',45,.30,.012),('noise',9,.25,.03)]);le2=mat('가죽2',(.150,.055,.024),.55,bump=[('noise',45,.30,.012)]);sol=mat('밑창',(.050,.036,.030),.75,bump=[('noise',60,.3,.01)]);lac=mat('끈',(.055,.030,.020),.8,bump=[('noise',150,.5,.006)]);eym=mat('고리',(.40,.33,.24),.3,metal=1)
        for sd in (-1,1):
            v=pants(A,Z,sd);r=[]
            for dz,k in ((-.012,.985),(-.010,.94),(.08,.92),(.25,.88)): b=v[-1].copy();m=b.mean(0);b[:,:2]=(b[:,:2]-m[:2])*k+m[:2];b[:,2]+=dz;r.append(b)
            v=np.concatenate([v,np.array(r)]);n=len(v);v=v.reshape(-1,3);lp=empty('lp',(0,0,0),s.root);th=empty('thigh',(0,0,0),lp);sh=empty('shin',(0,0,0),th);f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(n-1) for j in range(na)];o=add_mesh('pants',v,f,kh,parent=lp)
            an=0 if sd>0 else np.pi;p=pants(np.array([an-sd*.42]),np.array([-2.885]),sd)[0];dv,df=mesh_sdf(lambda P:ell(P,(0,0,0),(.026,.026,.026)),(-.04,)*3,(.04,)*3,.008);n_=np.array([sd*.8,-.6,0]);add_mesh('pbtn',dv*np.array([.8,.8,1])+p,df,ks,parent=th)
            # 등산화 (발끝 -y, 살짝 바깥으로)
            W=lambda P:np.c_[P[:,0]*sd,P[:,1:]]
            def boot(P):
                Q=P;d=ell(Q,(0,-.36,-4.985),(.255,.36,.205));d=smin(d,ell(Q,(0,.05,-4.97),(.225,.32,.23)),.12);sf=np.maximum(np.hypot(Q[:,0]/.235,(Q[:,1]-.05)/.285)*.25-.25,np.maximum(Q[:,2]+4.56,-Q[:,2]-5.0));d=smin(d,sf,.14);d=smin(d,ell(Q,(0,-.20,-4.80),(.14,.26,.15),(.5,0,0)),.08);return smax(d,-(Q[:,2]+5.085),.01)
            def sole(P):
                x=P[:,0]/(.275-.035*np.exp(-((P[:,1]+.08)/.16)**2));y=(P[:,1]+.19)/.575;o_=(np.abs(x)**2.6+np.abs(y)**2.8)**(1/2.6)-1;d=np.maximum(o_*.26,np.abs(P[:,2]+5.128)-.066);tr=.022*(np.sin(P[:,1]*46)>.25)*ss(-5.120,-5.135,P[:,2])*ss(-.10,-.02,o_*.26);return np.maximum(d+tr,-(P[:,2]+FT-.006-0*y))
            v1,f1=mesh_sdf(boot,(-.36,-.85,-5.15),(.36,.45,-4.5),.0165);toe=ss(-.47,-.50,v1[:,1]+.10*(v1[:,2]+4.95))*ss(-4.80,-4.84,v1[:,2]);heel=ss(.17,.20,v1[:,1]+.25*(v1[:,2]+4.95))*ss(-4.76,-4.80,v1[:,2]);col=np.array([.215,.085,.038])+(np.array([.135,.052,.026])-np.array([.215,.085,.038]))*np.maximum(toe,heel)[:,None];lm=mat('가죽',(.2,.1,.05),.5,attr='Col',coat=.12,bump=[('noise',45,.30,.012),('noise',9,.25,.03)])
            vn=v1.copy();c0=np.array([0,-.1,-4.95]);dr=v1-c0;dr/=np.linalg.norm(dr,axis=1)[:,None];v1=v1+dr*(.010*np.maximum(toe,heel))[:,None]
            bt=empty('boot',(sd*.42,.05,0),sh);bt.rotation_euler=(0,0,sd*.20);add_mesh('boot',v1,f1,lm,col=col*(1+.10*noise(v1,8,3))[:,None],parent=bt);add_mesh('sole',*mesh_sdf(sole,(-.34,-.85,-5.22),(.34,.45,-5.04),.0145),sol,parent=bt)
            kd=cKDTree(v1);top=v1[(np.abs(v1[:,0])<.02)&(v1[:,1]<.0)&(v1[:,2]>-4.9)];S=[];Ey=[]
            def srf(x,y,z): d=np.array([x,y,z])-np.array([0,.05,-4.98]);d/=np.linalg.norm(d);t=np.linspace(.1,.9,240);p=np.array([0,.05,-4.98])+d*t[:,None];g=boot(p);return p[np.argmax(g>0)]
            LV=[(-.42,-4.76),(-.37,-4.70),(-.31,-4.64),(-.26,-4.58)];Lp=[[srf(x*(.092+.004*i),y,z)+np.array([x*.004,-.016,.010]) for x in (-1,1)] for i,(y,z) in enumerate(LV)]
            for i in range(len(LV)):
                for x in (0,1):
                    m2=Lp[i][x];Ey.append((lambda m,m2=m2:(m[0]+m2,m[1]))(mesh_sdf(lambda P:ell(P,(0,0,0),(.017,.017,.017)),(-.03,)*3,(.03,)*3,.007)))
                    if i<len(LV)-1: a0,b0=Lp[i][x],Lp[i+1][1-x];mid=(a0+b0)/2;q0=srf(0,mid[1]-.02,mid[2]+.01)+np.array([0,-.022-.012*x,.014]);t=np.linspace(0,1,18)[:,None];S.append(tube((1-t)**2*a0+2*(1-t)*t*(2*q0-mid)+t*t*b0,np.full(18,.0125),8))
            a0,b0=Lp[0];q0=srf(0,-.46,-4.77)+np.array([0,-.012,.016]);t=np.linspace(0,1,14)[:,None];S.append(tube((1-t)**2*a0+2*(1-t)*t*(2*q0-(a0+b0)/2)+t*t*b0,np.full(14,.0125),8))
            add_mesh('lace',*join(S),lac,parent=bt);add_mesh('eyl',*join(Ey),eym,parent=bt)
            aa=np.linspace(0,2*np.pi,120);S=[];kk=np.c_[.275*np.sign(np.cos(aa))*np.abs(np.cos(aa))**(2/2.5),.555*np.sign(np.sin(aa))*np.abs(np.sin(aa))**(2/2.6)-.19];S.append(tube(np.c_[kk[:,0]*(.985),kk[:,1],np.full(120,-5.062)],np.full(120,.010),6,False));add_mesh('welt',*join(S),le2,parent=bt)
            s.legs.append((th,sh,o,v,sd))
    def legpose(s,rx,lz,i):
        """바지는 뼈 두 개로 부드럽게 휜다(고관절은 윗도리 밑에서부터 서서히)"""
        th,sh,o,v,sd=s.legs[i];kb=min(1.2,abs(rx)*1.55+lz*1.1);hz,kz=-2.28,s.kn;ha=rx*1.25;up=lz*.55
        th.matrix_basis=Matrix.Translation((0,.05,hz+up))@Matrix.Rotation(ha,4,'X')@Matrix.Translation((0,-.05,-hz));sh.matrix_basis=Matrix.Translation((0,.05,kz))@Matrix.Rotation(kb,4,'X')@Matrix.Translation((0,-.05,-kz))
        w=ss(kz+.30,kz-.30,v[:,2])*kb;c,n=np.cos(w),np.sin(w);y,z=v[:,1]-.05,v[:,2]-kz;p=v.copy();p[:,1]=.05+c*y-n*z;p[:,2]=kz+n*y+c*z
        h=ss(-2.12,-2.72,v[:,2]);w=h*ha;c,n=np.cos(w),np.sin(w);y,z=p[:,1]-.05,p[:,2]-hz;p[:,1]=.05+c*y-n*z;p[:,2]=hz+n*y+c*z+up*h;b=ss(-2.40,-2.18,p[:,2]);p[:,1]=p[:,1]*(1-b)+np.maximum(p[:,1],-.38)*b;setv(o,p)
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
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            if k=='tear': 
                sw=abs(x)>.55;x=x*(1.06 if not sw else .98);z=z-.27 if not sw else z-.10;y=float(s.surf(np.array([x]),np.array([max(z,-.85)]))[0])-.075;sc*=.82
            elif k=='vein': x,z=x*.88,z*.10+.02;y=float(s.surf(np.array([x*.92]),np.array([z]))[0])-.10;sc*=.68
            elif k=='heart': x,z,sc=x*.80,z+.55,sc*.85
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.root;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    # ---------- 손 좌표 옮기기 (act.py 의 옛 좌표 → 내 몸)
    HM=([-3.1,-2.5,-2.0,-1.75,-1.5,-1.28,-1.0,-.90,-.54,-.12,.28],[-2.75,-1.88,-1.05,-.72,-.45,-.22,-.05,.05,.35,.80,.98])
    def hmap(s,p):
        x,y,z=p;ax=abs(x);z2=float(np.interp(z,*s.HM));low=float(ss(-1.7,-2.4,z));out=float(ss(.65,1.2,ax))
        x2=x*(.80-.0*out*low);y2=y*.62-.02;k=out*low;y2=y2*(1-k)+(y+.42+(-.05))*k;return np.array([x2,y2,z2*(1-k)+(z+.24)*k])
    def flip(s,p):
        """들어 올려 밖으로 뻗은 손은 손바닥을 앞으로"""
        x,y,z=p;out=float(ss(.95,1.12,abs(x))*ss(-2.1,-1.7,z)*ss(.85,1.1,abs(x)));w=math.exp(-((y+1.62)/.10)**2-((z+1.42)/.10)**2)*float(ss(.42,.5,abs(x)));return max(out,w)
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0))),**q}
        k=1+q['sq'];s.root.location=(q['x'],0,q['z']*.72-FT*(1-k));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,q['lean'],q['twist'])
        kn=max([s.spec(np.array(h,float),1 if i else -1)[4] for i,h in enumerate(q['hands']) if h is not None] or [0])
        for i,(rx,lz) in enumerate(q['leg']): s.legpose(rx-(.66*kn if i==0 else 0),lz,i)
        s.fxpose(q['fx']);s.neck.location=(q['hx'],.06,q['hz']*.8);s.neck.rotation_euler=(q['pitch'],q['roll'],q['yaw']);s.jaw.rotation_euler=(J0+q['jaw']*J1,0,0)
        setv(s.head,face(s.hv,q,s.hw));bw=face(s.bw,q)-s.bw;s.setc(s.bc,s.bP+bw.reshape(s.bP.shape))
        for i,(e,gz,ir,lu,ll,sd,lf,lc) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1))
            eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));s.lidfurpose(lf[0],eu);s.lidfurpose(lf[1],el);[s.setc(c,p) for c,(p,_) in zip(lc,s.lashP(eu,sd))]
        for i,(e,fr,sd) in enumerate(s.ears): e.rotation_euler=(q['ear']*.30-.06,sd*(.72+q['ear']*.72),-sd*.10+sd*q['ear']*.2)
        b=1+.018*q['breath']
        for o,v0 in s.brs: v=v0.copy();m=ss(-2.0,-1.3,v[:,2])*ss(-.1,-.6,v[:,2]);v[:,0]*=1+(b-1)*m;v[:,1]*=1+(b-1)*1.8*m;setv(o,v)
        for i,(a,cu,h,fr,sd,po,pv,pw) in enumerate(s.arms):
            h0=np.array([sd*1.22,-.42,-2.42]) if q['hands'][i] is None else np.array(q['hands'][i],float);off,pole,fc,cr,_k=s.spec(h0,sd);ck=s.ck;hr=np.array(q['hrot'][i],float)*[1,1-.85*ck,1]+[0,0,-sd*.62*ck];hd=s.hmap(h0)+off;v,_=s.armv(sd,hd,pole);setv(po,s.curl(pv,pw,fc));fr.now=s.curl(fr.P,fr.fw,fc,fr.D);setv(a,v);c,_=s.cuffv(sd,s._w);setv(cu,c);p,t=s._w;z=-Vector(t);y=Vector((0,1,0))
            if abs(z.y)>.97: y=Vector((0,1,.3))
            x=y.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed()@Matrix.Rotation(math.pi*s.flip(h0)*(-sd),3,'Z')@Euler(hr).to_matrix()@Matrix.Rotation(.55*cr,3,'X');h.matrix_basis=Matrix.Translation(Vector(p+t*.075))@M.to_4x4()
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);w=s.fw;a=J0+q['jaw']*J1
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A)
        for e,fr,sd in s.ears: fr.update(None,None,W(e),**A)
        for a_ in s.arms: fr=a_[3];fr.update(fr.now[0],lambda D,fr=fr:fr.now[1],W(a_[2]),**{**A,'wind':.0})
