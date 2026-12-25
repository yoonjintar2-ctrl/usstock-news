"""소곤수첩 — 여우 여사님(멋쟁이 친구·첫사랑·소문통). deer.py 와 같은 뼈대·같은 pose 키 + curl. 모양·옷·털은 전부 이 파일 안에서.
몸 좌표는 사슴과 같은 자(발바닥 -5.2)로 짜고 root 를 BS 배로 줄인다 → 발바닥은 세계 z=-5.2 그대로, 귀 끝은 곰의 약 95%"""
from zoo import *
from scipy.spatial import cKDTree
OR=np.array([.60,.120,.014]);OL=np.array([.72,.190,.030]);RD=np.array([.36,.052,.008]);CR=np.array([.97,.76,.45]);BK=np.array([.022,.011,.009]);BLUSH=np.array([.80,.24,.15])
HS=1.05;BS=.835;FT=5.20;NZ=-.05;HO=.90;HIP=np.array([0,.05,-2.15])
EY=(.400,-.385,-.075);ER=.25
# ---------- 머리 조각 (머리 원점 = 두개골 가운데)
def headsdf(P):
    Q=P.copy();Q[:,0]=np.abs(Q[:,0])
    d=ell(Q,(0,.10,.12),(.80,.80,.78));d=smin(d,ell(Q,(.375,-.08,-.29),(.42,.50,.37)),.24)
    d=smin(d,ell(Q,(0,-.52,-.24),(.190,.50,.29),(.42,0,0)),.20)                   # 콧등
    d=smin(d,ell(Q,(0,-.80,-.565),(.185,.50,.180)),.17)                           # 뾰족한 주둥이
    d=smin(d,ell(Q,(.105,-.88,-.585),(.150,.28,.130)),.08)
    d=smin(d,ell(Q,(.40,-.50,.17),(.27,.16,.09)),.12)                             # 눈두덩
    d=smin(d,ell(Q,(EY[0],EY[1]+.02,EY[2]),(ER*1.17,ER*1.12,ER*1.10)),.10)
    d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.22,EY[2]),(.245,.24,.20)),.05)
    d=smin(d,ell(Q,(0,-.62,-.745),(.215,.44,.120)),.15)                           # 아래턱
    z=P[:,2];r=.30-.02*ss(-1.,-1.3,z);nk=np.hypot(P[:,0],(P[:,1]-.12-.05*(z+1))*.95)-r;nk=np.maximum(np.maximum(nk,-z-1.60),z+.5);d=smin(d,nk,.13)
    return smax(d,-cav(P),.03)
def lipz(x): return -.700+.95*np.clip(x,0,.4)**1.8
def lz(P): x=np.abs(P[:,0]);return lipz(x)+.115*ss(-1.05,-.60,P[:,1])*ss(.08,.20,x)      # 옆에서 봐도 입꼬리가 올라가게
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lz(P))-.044*np.clip(1.12-x/.31,.02,1),P[:,1]+.56),x-.30)
JP=np.array([0,-.10,-.56])
def jawW(P): x=np.abs(P[:,0]);zc=lz(P);c=np.maximum(ss(.24,.40,x),ss(-.66,-.40,P[:,1]));h=.030+.20*c;return ss(-.34,-.92,P[:,1])*ss(zc+h*.55,zc-h,P[:,2])*ss(.56,.22,x)      # 입꼬리로 갈수록 턱 움직임이 0 으로, 경계는 넓게
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
J0,J1=-.085,.62
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=J0+q['jaw']*J1;c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.29,-.62,-.60),(.15,.36,.14));o+=g[:,None]*np.array([sd*.075,.05,.185])*q['smile']
        g=G(P,(sd*.52,-.45,-.33),(.24,.3,.16));o+=g[:,None]*np.array([sd*.03,-.055,.06])*max(0,q['smile'])
        g=G(P,(sd*.40,-.55,.20),(.27,.4,.12));o[:,2]+=g*.085*q['brow'][i];inn=np.clip((.40-sd*P[:,0])/.25,-1,1);o[:,2]+=g*inn*(.125 if q['tilt'][i]>0 else .125)*q['tilt'][i];o[:,1]-=g*.02*abs(q['tilt'][i])
        g=G(P,(sd*.52,-.40,-.42),(.28,.38,.24));o[:,0]+=sd*g*.11*q['puff'];o[:,1]-=g*.05*q['puff']
    return o
def headcol(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,4,3);n2=noise(P,9,4);c=OR+(OL-OR)*np.clip(.5+.5*n1,0,1)[:,None];c=c+(RD-c)*(.45*ss(-.1,.8,n2)*ss(.1,-.2,y)*ss(-.3,.1,z))[:,None]
    # 콧등·이마의 붉은 털 ↔ 볼·주둥이 옆의 크림색: 눈 밑에서 귀 밑으로 올라가는 선
    bw=.115+.13*ss(-.95,-.50,y);bridge=ss(bw+.04,bw-.03,x+.02*n2)*ss(-.50,-.42,z-.10*ss(-.8,-1.2,y))
    line=-.30+.62*np.clip(x-.40,0,1)-.10*np.exp(-((x-.42)/.13)**2)+.03*n2;k=ss(line+.035,line-.045,z)*(1-bridge)*ss(.30,-.05,y)
    sp=np.exp(-((x-.30)/.105)**2-((z-.285)/.050)**2)*ss(-.3,-.5,y)*.40                     # 눈썹 밑 밝은 점
    thr=ss(-.80,-.95,z)*ss(.34,.22,x+.02*n2)*ss(.20,.0,y);k=np.clip(np.maximum.reduce([k,sp,thr]),0,1);c=c+(CR*(1+.05*n2)[:,None]-c)*k[:,None]
    c=c+(RD*.75-c)*(.45*np.exp(-((x-.215)/.045)**2-((z+.33)/.13)**2)*ss(-.45,-.6,y))[:,None]    # 눈물선 그늘
    rs_=np.exp(-((x-.60)/.16)**2-((z+.385)/.11)**2)*ss(.1,-.15,y);c=c+(BLUSH-c)*(.55*rs_)[:,None]
    ll=ss(.030+.022*ss(.08,.2,x),.012,np.abs(z-lz(P)))*ss(.310,.265,x)*ss(-.56,-.70,y);c=c+(np.array([.10,.014,.014])-c)*(.9*ll)[:,None];ph=ss(.022,.006,x)*ss(-.64,-.58,z)*ss(-.50,-.54,z)*ss(-.9,-1.05,y);return c*(1-.7*ph[:,None])
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=.080+.24*ss(.50,.80,x)*ss(.05,-.30,z)*ss(-.90,-.50,z)*ss(-.62,-.25,y);L=L*(1-.55*ss(-.35,-.75,y));L=L+.10*ss(-.72,-.95,z)*ss(-.45,-.15,y)
    e=np.hypot(x-EY[0],z-EY[2]);L*=1-.55*ss(.42,.27,e)*ss(.0,-.3,y);L=L*(1-.8*ss(-.80,-1.0,z)*ss(-.05,.12,y));return np.maximum(L,.025)
def headflow(P): x=np.abs(P[:,0]);F=P-np.array([0,-1.05,-.30]);F[:,0]*=1.3;F[:,2]+=-.22*ss(.4,.8,x);nk=ss(-.80,-1.0,P[:,2])[:,None];return F*(1-nk)+np.array([0,.1,-1.])*nk
# ---------- 머리 모양: 굵은 웨이브 가닥(공 줄기)들. (정면에서 잰 각, 높이각) 길
def dirp(ph,el,r=1.): ph,el=np.radians(ph),np.radians(el);return np.stack([np.sin(ph)*np.cos(el),-np.cos(ph)*np.cos(el),np.sin(el)],-1)*(r if np.isscalar(r) else np.asarray(r)[...,None])
SKC=np.array([0,.10,.12]);SKR=np.array([.80,.80,.78])
def spl(p,n):
    p=np.array(p,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as I;return I(t/t[-1],p)(np.linspace(0,1,n))
def locks():
    """→ 점 (M,3), 반지름, 접선, 가닥 번호"""
    # (방위, 고도, 뜬 높이, 반지름)
    A=[ [(-14,80,.02,.05),(4,58,.17,.12),(28,46,.20,.135),(53,38,.15,.12),(70,20,.12,.105),(79,0,.13,.105),(80,-17,.17,.10),(74,-30,.16,.07),(70,-36,.12,.02)],
        [(-30,86,.04,.06),(20,70,.13,.11),(50,56,.14,.115),(76,40,.10,.10),(88,18,.12,.105),(93,-2,.15,.11),(94,-20,.19,.11),(90,-34,.17,.08),(84,-41,.12,.02)],
        [(60,86,.05,.07),(84,70,.12,.11),(104,50,.10,.10),(108,24,.12,.105),(108,2,.15,.11),(110,-18,.19,.115),(108,-34,.18,.09),(100,-44,.12,.02)],
        [(100,84,.05,.08),(118,62,.12,.115),(126,36,.12,.11),(125,10,.15,.115),(128,-12,.18,.12),(127,-25,.19,.10),(120,-36,.12,.02)],
        [(120,84,.05,.08),(140,58,.12,.115),(145,30,.13,.115),(144,4,.15,.115),(146,-16,.18,.12),(146,-26,.18,.10),(140,-37,.12,.02)],
        [(140,86,.05,.08),(160,60,.12,.115),(165,30,.13,.115),(163,4,.15,.12),(166,-16,.18,.12),(164,-27,.18,.10),(160,-38,.12,.02)]]
    C=[];R=[];T=[];I=[];k=0
    for sd in (-1,1):
        for j,a in enumerate(A):
            a=np.array(a,float)
            if sd<0 and j==0: a=np.array([(18,82,.0,.05),(34,64,.12,.10),(50,51,.14,.11),(63,36,.10,.095),(74,18,.12,.10),(80,0,.13,.105),(80,-17,.17,.10),(74,-30,.16,.07),(70,-36,.12,.02)],float)
            b=spl(a,70);t=np.linspace(0,1,70);b[:,2]+=.03+.055*np.sin(t*17+j*.9)*ss(.12,.3,t);b[:,0]+=6*np.sin(t*17+1.2+j*.9)*ss(.1,.3,t);c=dirp(b[:,0],b[:,1],1+b[:,2])*SKR*np.array([1.0,1.02,1.03])*np.array([sd,1,1])+SKC
            c[:,0]+=-.10*ss(.35,0,t);tn=np.gradient(c,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];C.append(c);R.append(b[:,3]*1.05);T.append(tn);I.append(np.full(70,k));k+=1
    return np.concatenate(C),np.concatenate(R),np.concatenate(T),np.concatenate(I)
def hairline(P):                                        # 머리카락 덮인 정도 0~1
    q=(P-SKC)/SKR;ph=np.degrees(np.abs(np.arctan2(q[:,0],-q[:,1])));el=np.degrees(np.arctan2(q[:,2],np.hypot(q[:,0],q[:,1])));h=np.interp(ph,[0,30,50,66,78,95,140,180],[54,50,44,34,8,-12,-24,-28]);return (el-h)
# ---------- 옷 단면표
def smooth_tab(z,v,n=400,it=60):
    zz=np.linspace(z[0],z[-1],n);o=np.interp(-zz,-np.array(z),v)
    for _ in range(it): o[1:-1]=.25*o[:-2]+.5*o[1:-1]+.25*o[2:]
    return zz,o
ZE=-3.14
TZ=[-.02,-.16,-.28,-.42,-.58,-.82,-1.06,-1.34,-1.62,-1.90,-2.20,-2.55,-2.85,ZE]
_zz,_rx=smooth_tab(TZ,[.30,.39,.51,.61,.635,.600,.550,.525,.585,.655,.700,.745,.795,.845]);_,_ry=smooth_tab(TZ,[.28,.31,.35,.39,.435,.475,.445,.410,.450,.500,.530,.560,.600,.640]);_,_yc=smooth_tab(TZ,[.10,.09,.08,.065,.05,.03,.04,.06,.06,.055,.05,.05,.05,.05])
VB=-1.40                                                # 깃이 만나는(여밈) 높이
def roll(z): return .30*np.clip((z-VB)/(-.30-VB),0,1.2)**.85    # 깃 꺾임선의 x
def torso(A,Z,detail=True):
    """코트 겉면. A 각도(앞=-90°), Z 높이 → 점"""
    f=lambda t:np.interp(-Z,-_zz,t);rx,ry,yc=f(_rx),f(_ry),f(_yc);ca,sa=np.cos(A),np.sin(A);d=np.zeros_like(Z)
    x=rx*ca;fr=np.clip(-sa,0,1);d=d+.050*np.exp(-((np.abs(x)-.24)/.20)**2-((Z+.82)/.22)**2)*fr**.5
    if detail:
        P=np.stack([ca*rx,sa*ry,Z],-1).reshape(-1,3);sh=Z.shape;w1=noise(P*np.array([1,1,1.5]),2.6,21,3).reshape(sh);w2=noise(P*np.array([1.2,1.2,.5]),6.0,22,2).reshape(sh);low=ss(-1.5,-2.6,Z)
        d=d+.012*w1*(1+low)+.006*w2;ws=np.exp(-((Z+1.38)/.20)**2);d=d+.010*ws*np.sin(Z*26+4*w1+4*np.abs(x))*ss(.10,.3,np.abs(x))
        d=d+low*(.030*np.sin(A*5+.8+1.2*w1)*ss(-.35,.5,sa)+.014*np.sin(A*9+2*w1)*ss(.2,-.4,sa)*ss(.35,.6,np.abs(x)))                  # 아랫자락의 부드러운 골
        gr=lambda k,w=.012:np.exp(-(k/w)**2);ps=np.abs(x)-(.33+.09*((Z+1.36)/.8)**2*(Z>-1.36)+.10*ss(-1.36,-3.2,Z));d=d-.012*gr(ps)*ss(-.60,-.68,Z)*(sa<0);d=d-.010*gr(np.abs(A-np.where(A>np.pi,2*np.pi,0))*rx)*(np.abs(sa)<.2)
        ov=x-OV(Z);fz=(sa<0)*ss(VB+.10,VB-.02,Z);d=d+fz*(.026*ss(.006,-.006,ov)*ss(-.9,-.3,ov)-.008*gr(ov+.045,.006));d=d-.014*gr(Z-ZE-.10,.008)                     # 겹쳐 여민 앞단·박음질·단
        d=d-.020*gr(x,.010)*(sa>.3)*ss(-1.95,-2.05,Z)-.010*gr(x,.008)*(sa>.3)                                                                              # 등솔기·뒤트임
        pk=np.abs(x)-.485;t_=(Z+1.93)-.22*(np.abs(x)-.48);fl=ss(.125,.113,np.abs(pk))*ss(.052,.042,np.abs(t_))*(sa<0);d=d+.022*fl-.006*fl*gr(np.abs(t_)-.030,.004)                                   # 주머니 뚜껑
    dip=ss(-.75,-.02,Z)*np.exp(-((np.mod(A+np.pi/2+np.pi,2*np.pi)-np.pi)/.62)**2)
    return np.stack([ca*(rx+d),sa*(ry+d)+yc,Z-.40*dip],-1)
def OV(Z): return .245-.03*ss(-1.4,-3.3,Z)
def strip(c,nrm,w,t):
    n=len(c);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;S=np.cross(T,nrm);S/=np.linalg.norm(S,axis=1)[:,None]+1e-9;a=np.linspace(0,2*np.pi,13)[:-1];sq=lambda v:np.sign(v)*np.abs(v)**.6
    v=c[:,None]+w*sq(np.cos(a))[None,:,None]*S[:,None]+t*sq(np.sin(a))[None,:,None]*nrm[:,None];k=12
    return v.reshape(-1,3),[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(v);F+=[tuple(int(i)+o for i in x) for x in f];o+=len(v)
    return np.concatenate(V),F
def box(P,c,h,r): q=np.abs(P-np.array(c))-np.array(h)+r;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def sheet(P,flip=False):
    """(n,m,3) 격자 → 면"""
    n,m=P.shape[:2];f=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)];return P.reshape(-1,3),[x[::-1] for x in f] if flip else f
def axrot(V,ax,an):                                     # 점마다 다른 각으로 축 ax 둘레 회전
    c,n=np.cos(an),np.sin(an);sh=V.shape[:-1]+(1,);c=np.broadcast_to(np.asarray(c).reshape(c.shape+(1,)*(V.ndim-np.ndim(c))),sh);n=np.broadcast_to(np.asarray(n).reshape(n.shape+(1,)*(V.ndim-np.ndim(n))),sh);return V*c+np.cross(np.broadcast_to(ax,V.shape),V)*n+np.array(ax)*(V@np.array(ax))[...,None]*(1-c)
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,0,0),s.root);s.neck=empty('neck',(0,.06,NZ),s.up);s.neck.scale=(HS,)*3;s.hd=empty('head',(0,-.10,HO),s.neck)
        v,f=mesh_sdf(headsdf,(-1.05,-1.45,-1.9),(1.05,1.1,1.1),.021/(1 if q>.5 else .8));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.002,0,1)/.007)*(v[:,1]<-.34);col=headcol(v)*.8;col=col+(np.array([.17,.022,.022])-col)*np.clip(inn*1.4,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(v[:,2]>-1.0)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]])
        ms=lambda P:(cav(P)>.010)*(1-(np.abs(P[:,2]-lz(P)+.012)<.056)*(np.abs(P[:,0])<.40)*(P[:,1]<-.34))*(ell(np.c_[np.abs(P[:,0]),P[:,1:]],EY,(ER*1.03,)*3)>.0)*(ell(P,(0,-1.27,-.495),(.115,.11,.085))>0)*(hairline(P)<6)
        dens=lambda P:ms(P)*(1-ss(-.90,-1.02,P[:,2])*ss(-.02,.10,P[:,1]))*(1+1.5*ss(-.2,-.7,P[:,1]))
        s.fur=Fur('hfur',v,f,int(210000*q),headlen,headcol,headflow,s.hd,mask=dens,rad=.0031/q**.5,clump=.50,curl=.12,lie=lambda P:.70+.12*ss(-.4,-.8,P[:,1])-.10*ss(.5,.8,np.abs(P[:,0]))*ss(.0,-.3,P[:,2]));s.fw=jawW(s.fur.P)
        s.brows(q);s.earmake(q);s.nosemouth();s.eyemake(q);s.wig(q);s.body(q);s.armsmake(q);s.legsmake();s.tailmake(q);s.fxmake()
    def wig(s,q):
        """세팅한 웨이브 단발: 굵은 가닥 덩어리 + 결을 따라 누운 머리카락"""
        C,R,T,I=locks();kd=cKDTree(C)
        def f(P):
            d,i=kd.query(P,k=8);dl=(d-R[i]).min(1);cap=np.maximum(ell(P,SKC,SKR+.045),-hairline(P)*.0135);return smin(dl,cap,.03)
        v,fa=mesh_sdf(f,(-1.15,-.95,-.80),(1.15,1.25,1.20),.020);m=mat('머리밑',(.012,.0052,.0032),.55,sheen=.1);s.wg=add_mesh('wig',v,fa,m,parent=s.hd)
        def fl(P): d,i=kd.query(P,k=5);w=1/(d+.02);t=(T[i]*w[...,None]).sum(1);return t/(np.linalg.norm(t,axis=1)[:,None]+1e-9)
        def co(P): n=noise(P,7,31,2);d,i=kd.query(P);g=np.sin(I[i]*2.4)*.25;return np.array([.034,.0125,.0062])*(1+.35*n+g)[:,None]+np.array([.13,.048,.018])*(ss(.35,1.0,n)*.55)[:,None]
        s.wf=Fur('wfur',v,fa,int(80000*q),lambda P:.17+0*P[:,0],co,fl,s.hd,rad=.0046/q**.5,seed=91,lie=.93,clump=.55,curl=.16)
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def hair(s,name,P,rad,m,parent):
        """P (n,K,3) 가닥 묶음"""
        n,K=P.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*n);cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(rad,(n,K)).astype('f').ravel())
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(m);return cu
    def setc(s,cu,P): cu.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());cu.update_tag()
    def brows(s,q):
        r=np.random.default_rng(8);n=420;K=5;P=[];t=np.linspace(0,1,K)
        for sd in (-1,1):
            u=r.random(n);w=r.normal(size=n)*.30;th=.021*np.sin(np.pi*np.clip(u*.92+.10,0,1))**.7;x=.235+.35*u;z=.190+.105*np.sin(np.pi*(u*.72+.10))-.075*u**2+w*th
            dx=.075*r.uniform(.8,1.2,n);X=x[:,None]+dx[:,None]*t;Z=z[:,None]+(.018-.055*u)[:,None]*t;Y=s.surf(X.ravel(),Z.ravel()).reshape(X.shape)-.034-.012*np.sin(t*np.pi);P.append(np.stack([sd*X,Y,Z],-1))
        s.bP=np.concatenate(P);s.bw=np.repeat(np.concatenate(P)[:,:1],K,1).reshape(-1,3);s.bc=s.hair('brow',s.bP,.0062*np.array([1,1,.9,.65,.15]),mat('눈썹',(.022,.010,.007),.6),s.hd)
    # ---------- 귀: 크고 뾰족, 끝은 검정, 안쪽은 크림색 솜털
    def earmake(s,q):
        s.ears=[];EL=1.00
        wf=lambda t:.330*np.clip(1-np.clip(t,0,1),0,1)**.72*(1-.22*ss(.35,.0,t))+.012
        for sd in (-1,1):
            e=empty('ear',(sd*.475,.10,.56),s.hd)
            def b(P,sd=sd):
                t=(P[:,2]+.10)/(EL+.12);w=wf(t);xx=P[:,0]-sd*.05*np.sin(np.pi*np.clip(t,0,1));o=np.hypot(xx/w,(P[:,1]-.02)/(w*.58+.02));d=(o-1)*w*.58;d=np.maximum(d,np.maximum(-P[:,2]-.10,P[:,2]-EL-.02))
                wi=np.maximum(w-.050,.004);i=(np.hypot(xx/wi,(P[:,1]+.20*w/.27+.03)/(wi*.98+.01))-1)*wi*.8;i=np.maximum(i,.10-P[:,2]);d=smax(d,-i,.035);return smax(d,-(P[:,1]+.055+.05*np.cos(xx*6)),.03)
            v2,f2=mesh_sdf(b,(-.5,-.4,-.2),(.5,.4,1.12),.017);rel=lambda P,sd=sd:np.abs(P[:,0]-sd*.05*np.sin(np.pi*np.clip((P[:,2]+.10)/(EL+.12),0,1)))/np.maximum(wf((P[:,2]+.10)/(EL+.12))-.045,.01)
            nr=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]);nn=np.zeros_like(v2);[np.add.at(nn,f2[:,k],nr) for k in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;kd=cKDTree(v2)
            I=lambda P,kd=kd,nn=nn,rel=rel:ss(1.04,.88,rel(P))*ss(.04,.14,P[:,2])*ss(EL-.02,EL-.14,P[:,2])*ss(.10,-.25,nn[kd.query(P)[1],1])
            def cf(P,I=I,rel=rel):
                k=I(P);n=noise(P,7,6);c=OR+(OL-OR)*np.clip(.5+.5*n,0,1)[:,None];c=c+(BK-c)*ss(.44,.58,P[:,2]+.05*n)[:,None];inn=np.array([.50,.17,.10])+(np.array([.90,.68,.44])-np.array([.50,.17,.10]))*np.clip(ss(.45,.85,rel(P))+.8*ss(.45,.10,P[:,2]),0,1)[:,None];return c+(inn-c)*k[:,None]
            add_mesh('ear',v2,f2,mat('귀',rough=.65,attr='Col',spec=.25,sss=.15),col=cf(v2)*.75,parent=e)
            fr=Fur('efur',v2,f2,int(30000*q),lambda P,I=I,rel=rel:.050+I(P)*(-.02+.17*np.clip(ss(.45,.95,rel(P))+.7*ss(.40,.1,P[:,2]),0,1)*ss(EL,EL-.35,P[:,2])),cf,lambda P,I=I,sd=sd:np.c_[-.9*np.sign(P[:,0]-sd*.05)*I(P)*ss(.02,.12,np.abs(P[:,0]-sd*.05)),0*P[:,0],np.ones(len(P))],e,rad=.0036/q**.5,seed=5+sd,lie=.70,clump=.45);s.ears.append((e,fr,sd))
            # 진주 귀걸이: 귀 바깥 아래에 매달림
            g=empty('ering',(sd*.865,-.27,-.02),s.hd);v,f=mesh_sdf(lambda P:ell(P,(0,0,-.135),(.088,.088,.092)),(-.1,-.1,-.24),(.1,.1,-.03),.011);add_mesh('pearl',v,f,s.pearl(),parent=g)
            add_mesh('hook',*join([tube(np.array([[0,.03*math.sin(t),-.055+.055*math.cos(t)] for t in np.linspace(0,6.28,24)]),np.full(24,.008),8),mesh_sdf(lambda P:ell(P,(0,0,0),(.024,.024,.024)),(-.04,)*3,(.04,)*3,.007)]),s.gold(),parent=g);s.eg=getattr(s,'eg',[])+[g]
    def pearl(s):
        m=bpy.data.materials.get('진주')
        if m: return m
        m=mat('진주',(.86,.79,.70),.16,coat=.8,sss=.25,sheen=.3);return m
    def gold(s): return bpy.data.materials.get('금') or mat('금',(.72,.44,.14),.25,metal=1)
    def nosemouth(s):
        A=lambda P:np.c_[np.abs(P[:,0]),P[:,1:]]
        nz=lambda P:smax(smin(smin(ell(A(P),(.055,-1.275,-.475),(.074,.080,.055)),ell(P,(0,-1.27,-.525),(.055,.070,.058)),.06),ell(P,(0,-1.24,-.460),(.10,.085,.040)),.03),-ell(A(P),(.070,-1.350,-.500),(.028,.042,.016),(0,.45,0)),.015)
        v,f=mesh_sdf(nz,(-.24,-1.48,-.68),(.24,-1.05,-.32),.0085);add_mesh('nose',v,f,mat('코',(.017,.012,.011),.30,bump=[('noise',60,.22,.008)],coat=.55,spec=.5),parent=s.hd)
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.64,-.755),(.160,.42,.052)),-ell(P,(0,-.80,-.685),(.016,.42,.04)),.05),(-.35,-1.25,-.95),(.35,-.1,-.5),.016);add_mesh('tongue',tv-JP,tf,mat('혀',(.62,.14,.14),.36,sss=.3,coat=.35),parent=s.jaw)
        # 윗니: 낮고 둥근 한 줄(입을 크게 벌릴 때만 보임)
        tm=mat('이',(.88,.84,.76),.22,coat=.4,sss=.1);T=[]
        for i in range(8):
            a=(i-3.5)*.19;x=.175*math.sin(a);y=-.90-.19*math.cos(a);T.append(mesh_sdf(lambda P:box(P,(0,0,0),(.0185,.014,.036),.013),(-.03,-.03,-.05),(.03,.03,.05),.007)[0:2]);v,f=T[-1];c,n=math.cos(a),math.sin(a);T[-1]=(np.c_[v[:,0]*c-v[:,1]*n+x,v[:,0]*n+v[:,1]*c+y,v[:,2]+float(lipz(abs(x)))+.050],f)
        add_mesh('teeth',*join(T),tm,parent=s.hd)
    def eyemake(s,q):
        s.eyes=[];wm=mat('흰자',(.90,.87,.83),.12,coat=.6,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.73
        lidm=mat('눈꺼풀',(.30,.080,.048),.7,sheen=.4);lidn=mat('아래눈꺼풀',(.60,.20,.06),.7,sheen=.4);lash=mat('속눈썹',(.006,.004,.004),.45);gl=mat('눈빛',(1,.97,.93),.3,emit=2.6)
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,s.IR,28);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/s.IR,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),28)
            for lon,lat,r in ((-.24+.10,.30,.155),(.26,-.26,.060)):                        # 눈동자에 맺힌 빛
                t=np.linspace(0,r,8);v,f=lathe([(max(1e-4,ER*1.020*math.sin(k)),ER*1.020*math.cos(k)) for k in t],28);M=np.array((Matrix.Rotation(lon,3,'Z')@Matrix.Rotation(-lat,3,'X')).to_3x3());v=np.c_[v[:,0],-v[:,2],v[:,1]]@M.T;add_mesh('glint',v,f,gl,parent=e)
            eu,el=s.edges(-.30,-.55,0,0,sd);uf=s.lid();lu=add_mesh('lidU',s.lidv(1,eu),uf[0],lidm,parent=e);ll=add_mesh('lidL',s.lidv(-1,el),uf[1],lidn,parent=e)
            LP=s.lashP(eu,sd);lc=[s.hair('lash',p,r,lash,e) for p,r in LP];s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q),lc))
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=.35;b.inputs['Specular IOR Level'].default_value=.3;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0])
        e[0].position=.0;e[0].color=(.003,.002,.002,1);e[1].position=.52;e[1].color=(.003,.002,.002,1)
        for p,co in ((.60,(.16,.050,.006,1)),(.76,(.46,.170,.016,1)),(.88,(.30,.090,.009,1)),(.95,(.040,.012,.004,1)),(1.,(.02,.013,.01,1))): x=e.new(p);x.color=co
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
        u=np.linspace(-1,1,s.NU);o=u*sd;U=.37-(lu+.30)*(.77 if lu>-.30 else .56);Lw=-.60+(ll+.55)*.34;g=np.clip(1-np.abs(u-.04*sd)**2.6/.70,0,1)**.62
        mid=-.10+.28*o+.10*np.clip(o,0,1)**2;arc=cu*(.40*(1-u*u)-.12);t=-tilt*o*(.22 if tilt>0 else .30);el=mid+(Lw-mid)*g+arc*.8+t*.5;eu=mid+(U-mid)*g+arc+t*(1+.0*g)+.05*g*(1-o*.6);return np.maximum(eu,el+.012),el
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO;top=1.45*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (ER*1.085,ER*1.030):
            R_=R-(ER*.03)*(w>.97)*(R>ER*1.05)+(ER*.022*np.exp(-((w-.80)/.07)**2)*(-1) if k>0 and R>ER*1.05 else 0);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lashP(s,eu,sd):
        """아이라인 1줄 + 굽은 속눈썹 9올. 눈꺼풀 끝을 따라다닌다"""
        ul=np.linspace(-1,1,s.NU);sp=lambda la,lo,R:np.stack([R*np.cos(la)*np.sin(lo),-R*np.cos(la)*np.cos(lo),R*np.sin(la)],-1)
        o=np.linspace(-.84,.93,40);u=o*sd;la=np.interp(u,ul,eu);wing=np.clip((o-.72)/.21,0,1);ln=sp(la+.012+.13*wing**2,u*s.LO*(1+.05*wing),ER*(1.085+.05*wing));r1=np.interp(o,[-.84,-.6,0,.6,.82,.93],[.003,.009,.0145,.0200,.016,.002]);K=8;t=np.linspace(0,1,K)[:,None];L=[]
        for i,oo in enumerate(np.linspace(.26,.90,7)):
            uu=oo*sd;la=float(np.interp(uu,ul,eu));p=sp(la+.01,uu*s.LO,ER*1.085);up=np.array([sd*(.35+.75*oo),-.62+.25*oo,.10]);up/=np.linalg.norm(up);le=.070+.045*oo;L.append(p+up*le*t*(1-.28*t)+np.array([sd*.030,.0,.085])*t**2*(.6+.5*oo))
        return (ln[None],r1),(np.array(L),np.linspace(.0085,.0012,K))
    def lidfur(s,e,sd,q):
        out=[];eds=s.edges(.75,-.55,0,0,sd);F=s.lid()
        for k,ed in ((1,eds[0]),(-1,eds[1])):
            v=s.lidv(k,ed);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)]);f=f[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            c0=np.array([.33,.075,.050]) if k>0 else OL*.6+CR*.35;fr=Fur('lid',v,tr,int(5200*q),lambda P:.030+0*P[:,0],lambda P,c0=c0:c0+0*P,lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0030/q**.5,seed=60+k+sd,lie=.78,clump=.2)
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,ed);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k;out.append(fr)
        return out
    def lidfurpose(s,fr,ed):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.085;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    # ---------- 코트·니트·진주·스카프
    def addb(s,name,v,f,m,smooth=True,col=None): o=add_mesh(name,np.asarray(v,float),f,m,smooth,col=col,parent=s.root);s.brs.append((o,np.asarray(v,float)));return o
    def body(s,q):
        s.brs=[];s.wool=mat('모직',(.150,.0075,.021),.82,sheen=.35,bump=[('noise',9,.22,.03),('noise',95,.38,.010),('noise',260,.35,.004)],spec=.25);s.wd=mat('박음실',(.075,.004,.011),.8);kn=mat('니트',(.78,.64,.44),.85,sheen=.35,bump=[('noise',90,.35,.008)])
        nz,na=270,280;z=np.linspace(-.02,ZE,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Z,A=np.meshgrid(z,a,indexing='ij');v=torso(A,Z);rim=[]
        for dz,k in ((-.022,.985),(-.026,.955),(.03,.94),(.5,.90)): b=v[-1].copy();b[:,:2]=(b[:,:2]-[0,.05])*k+[0,.05];b[:,2]+=dz;rim.append(b)
        v=np.concatenate([v,np.array(rim)]);nz+=4;v=v.reshape(-1,3);f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(nz-1) for j in range(na)];s.addb('coat',v,f,s.wool)
        def sur(A,Z,off):
            A,Z,off=np.broadcast_arrays(np.asarray(A,float),np.asarray(Z,float),np.asarray(off,float));e=1e-3;p=torso(A,Z,False);N=np.cross(torso(A+e,Z,False)-p,torso(A,Z+e,False)-p);N/=np.linalg.norm(N,axis=-1)[...,None]+1e-12;N*=np.sign((N*(p-[0,.05,0])*[1,1,0]).sum(-1)+1e-9)[...,None];return p+N*off[...,None],N
        def on(x,z,off=0.):
            x=np.asarray(x,float);z=np.asarray(z,float);an=-np.pi/2+x*1.7
            for _ in range(12): p=torso(an,z,False);an=an+(x-p[...,0])/np.maximum(np.interp(-z,-_zz,_rx),.3)
            return sur(an,z,off)
        s.sur,s.on=sur,on
        # 깃 (꺾임선 θr,Zr) → (바깥선 θo,Zo)
        K=np.array([0,.10,.22,.385,.420,.455,.62,.78,1.]);RO=np.array([(.02,VB-.03),(.20,-1.26),(.36,-1.08),(.54,-.84),(.58,-.79),(.62,-.74),(.86,-.44),(1.30,-.20),(math.pi,-.05)]);OU=np.array([(.05,VB-.09),(.44,-1.24),(.80,-1.02),(1.13,-.70),(.88,-.655),(1.16,-.565),(1.36,-.50),(1.75,-.42),(math.pi,-.38)])
        s.thr=lambda Z:np.interp(Z,RO[:,1],RO[:,0]);nk=420;k=np.linspace(0,1,nk);ro=np.stack([np.interp(k,K,RO[:,i]) for i in (0,1)],1);ou=np.stack([np.interp(k,K,OU[:,i]) for i in (0,1)],1)
        for _ in range(500): ro[1:-1]=.25*ro[:-2]+.5*ro[1:-1]+.25*ro[2:]
        for _ in range(5): ou[1:-1]=.25*ou[:-2]+.5*ou[1:-1]+.25*ou[2:]
        ns=26;t=np.linspace(0,1,ns)[None]
        for sd in (-1,1):
            th=ro[:,:1]+(ou-ro)[:,:1]*t;zz=ro[:,1:]+(ou-ro)[:,1:]*t;g=ss(0,.12,k)[:,None];w=np.linalg.norm(ou-ro,axis=1)[:,None]*.6;off=.030+g*(.038*np.exp(-(t/.16)**2)+.018*np.sin(np.pi*t)+.010)+.004*noise(np.c_[(th*3).ravel(),(zz*5).ravel(),0*zz.ravel()],3,8).reshape(th.shape)-.010*np.exp(-(((1-t)*w-.030)/.006)**2)*g
            P,N=sur(-np.pi/2+sd*th,zz,off);P[...,2]+=.13*ss(.5,.8,k)[:,None]*(1-t)**2;P2,_=sur(-np.pi/2+sd*th,zz,.004+0*off);P2[...,2]+=.10*ss(.5,.8,k)[:,None]*(1-t)**2;Q=np.concatenate([P2[:,:1],P,P2[:,::-1]],1);v,f=sheet(Q);s.addb('lapel',v,f,s.wool)
        # 니트(브이 사이)와 목단
        zz=np.linspace(-.03,VB-.12,130)[:,None];u=np.linspace(-1,1,150)[None];th=u*(s.thr(zz)+.10);P,N=sur(-np.pi/2+th,zz,.012+.006*np.abs(np.sin(th*46))**.6);v,f=sheet(P);s.addb('knit',v,f,kn)
        aa=np.linspace(0,2*np.pi,300,endpoint=False);sv=np.linspace(0,1,16);P0=torso(aa,0*aa-.13,False);P1=torso(aa,0*aa-.02,False);rib=.008*np.sin(aa*52);rr=[]
        for t_ in sv: h=t_/.72 if t_<.72 else 1-(t_-.72)/.5;p=P0*(1-h)+(P1+[0,0,.07])*h;o_=(.045+rib)*(np.sin(np.pi*min(1,t_/.75))**.5 if t_<.72 else -.55);rr.append(p+np.stack([np.cos(aa),np.sin(aa),0*aa],1)*np.asarray(o_)[...,None])
        n=300;s.addb('crew',np.concatenate(rr),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(15) for j in range(n)],kn)
        # 진주 목걸이
        pa=np.linspace(-np.pi,np.pi,600);pz=-.10-.62*np.exp(-(pa/.62)**2);c,_=sur(-np.pi/2+pa,pz,.055);cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];sv_,sf=mesh_sdf(lambda P:np.linalg.norm(P,axis=1)-.040,(-.05,)*3,(.05,)*3,.0095);np_=int(cu[-1]/.079);pp=[np.array([np.interp((i+.5)/np_*cu[-1],cu,c[:,j]) for j in range(3)]) for i in range(np_)];s.addb('pearls',*join([(sv_+p,sf) for p in pp if p[1]<.05]),s.pearl())
        # 단추 여섯, 주머니·앞단 박음질
        B=[];pr=[(1e-4,.020),(.020,.020),(.032,.022),(.040,.030),(.050,.028),(.056,.014),(.054,.0),(.040,-.006)]
        for zb in (-1.58,-1.93,-2.28):
            for x in (-.150,.150):
                p,N=on(np.array([x]),np.array([zb]),.030 if x<.2 else .02);v,f=lathe(pr,36);M=np.array(Vector(N[0]).to_track_quat('Z','Y').to_matrix());B.append((v@M.T+p[0],f))
        s.addb('btn',*join(B),mat('단추',(.42,.24,.085),.28,metal=.9,coat=.3));S=[]
        # 비단 스카프
        s.silk=mat('비단',rough=.30,attr='Col',sheen=.5,coat=.18,spec=.6,bump=[('noise',14,.12,.02)])
        def pat(u,v):                                        # 붓질 같은 추상 무늬 (천 좌표)
            P=np.c_[u,v,0*u];n=noise(P,3.6,71,2);n2=noise(P+np.c_[n,n,n]*.25,5.0,72,2);c=np.array([.012,.120,.135])+0*P;c=c+(np.array([.80,.36,.045])-c)*ss(.30,.36,n2)[:,None];c=c+(np.array([.88,.76,.56])-c)*(ss(.34,.40,noise(P,6.5,73,2)))[:,None];c=c+(np.array([.50,.030,.045])-c)*ss(.42,.47,noise(P,5,74,2))[:,None];return c
        na,sg=260,72;th=np.linspace(-np.pi,np.pi,na);fr=np.exp(-(th/.95)**2);zc=-.03-.20*fr;c,_=sur(-np.pi/2+th,zc,.045+.05*fr);c[:,2]+=.075;b=np.linspace(0,2*np.pi,sg,endpoint=False);rad=.092*(1+.22*np.sin(b*5+th[:,None]*2.2)+.10*np.sin(b*9-th[:,None]*3.1))*(1+.20*fr[:,None])*np.sqrt(np.cos(b)**2*1.0+1.25*np.sin(b)**2)
        v,f=tube(c,rad,sg,False);s.addb('sloop',v,f,s.silk,col=pat(np.repeat(th*.55,sg),np.tile(np.sin(b)*.35+b*.1,na)))
        kp,_=on(np.array([.135]),np.array([-.36]),.13);kp=kp[0];v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.105,.088,.112),(0,.35,0))-.010*np.sin(P[:,0]*60+P[:,2]*30+3*np.sin(P[:,2]*12)),(-.17,)*3,(.17,)*3,.010);s.addb('sknot',v+kp,f,s.silk,col=pat(v[:,0]+3,v[:,2]*1.2))
        for i,(x1,L,wd,sd0) in enumerate(((.42,.66,.155,3),(.13,.56,.135,8))):
            nt,nw=110,46;t=np.linspace(0,1,nt)[:,None];w=np.linspace(-1,1,nw)[None];zz=-.40-L*(t+.10*w*t**3*(1 if i else -1));W=.035+wd*ss(0,.45,t)*(1-.0*t);x=.135+(x1-.135)*t**.8+w*W;off=.115+.030*i-.045*t+.020*np.sin(w*7+sd0+1.8*t)*ss(.0,.3,t)*(1-.3*t);P,N=on(x.ravel(),np.broadcast_to(zz,x.shape).ravel(),off.ravel());P=P.reshape(nt,nw,3);N=N.reshape(nt,nw,3);Q=np.concatenate([P,(P-N*.010)[:,::-1]],1);v,f=sheet(Q);f+=[(j*2*nw+2*nw-1,j*2*nw,(j+1)*2*nw,(j+1)*2*nw+2*nw-1) for j in range(nt-1)];ww=np.concatenate([w,w[:,::-1]],1);cc=pat((ww*wd+sd0+0*t).ravel(),(t*L+0*ww).ravel());ed=np.maximum(ss(.88,.90,np.abs(ww)+0*t),ss(.945,.955,t+0*ww)).ravel();cc=cc+(np.array([.50,.030,.045])-cc)*ed[:,None];o=s.addb('stail',v,f,s.silk,col=cc);s.sct=getattr(s,'sct',[])+[(len(s.brs)-1,np.repeat(t.ravel(),2*nw),i)]
    L1,L2=.90,.86
    def armv(s,sd,hand,pole=None):
        sh=np.array([sd*.60,.055,-.50]);d=hand-sh;L=np.linalg.norm(d);mx=(s.L1+s.L2)*1.04
        if L>mx: hand=sh+d*mx/L;d=hand-sh;L=mx
        l1=s.L1*max(1,L/(s.L1+s.L2));l2=s.L2*max(1,L/(s.L1+s.L2));mn=.42
        if L<mn: d=d*mn/max(L,1e-3);hand=sh+d;L=mn
        t=d/L;A=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-A*A));pole=np.array([sd*.95,.55,-.65]) if pole is None else np.array(pole,float);pole=pole-t*(pole@t);pole/=np.linalg.norm(pole);el=sh+t*A+pole*hh;bend=hh/s.L1
        n=130;st=sh+np.array([-sd*.30,.0,.02]);k=np.array([st,sh,el,hand]);cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))];tt=np.linspace(0,cu[-1],n);c=np.stack([np.interp(tt,cu,k[:,i]) for i in range(3)],1)
        for it in range(150): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
        g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];tt=np.linspace(0,g[-1],n);c=np.stack([np.interp(tt,g,c[:,i]) for i in range(3)],1);u=(tt-cu[1])/(g[-1]-cu[1]);seg=56;a=np.linspace(0,2*np.pi,seg,endpoint=False)
        base=np.interp(u,[-.3,-.05,.12,.5,.85,1],[.10,.200,.222,.200,.190,.186]);R=base[:,None]*np.ones(seg);x=u*11.5;fq=x-np.floor(x);qq=np.minimum(fq,1-fq);pf=1-np.exp(-(qq/.16)**2);on=ss(.02,.08,u)*ss(1.0,.96,u);pass
        U=u[:,None];R+=on[:,None]*(.013*np.sin(a*2+U*13+sd)+.010*np.sin(a*3-U*24+2+1.5*np.sin(U*9))+.004*np.sin(a*7+U*17));eb=np.exp(-((U-.51)/.13)**2);R+=(.005+.022*bend)*eb*np.sin(U*88+1.6*np.sin(a+1));R+=.006*ss(.70,.95,U)*np.sin(U*75+1.3*np.sin(a*2+sd))
        R[0]*=.2;v,f=tube(c,R,seg);t=c[-1]-c[-5];s._w=(c[-1],t/np.linalg.norm(t));return v,f
    def cuffv(s,sd,w):
        p,t=w;l=np.array([-.20,-.215,-.205,-.12,-.02,.06,.085,.090,.075,.0]);r=np.array([.180,.212,.226,.231,.233,.234,.226,.205,.185,.170]);c=p+t*l[:,None];a=np.linspace(0,2*np.pi,90,endpoint=False);R=np.repeat(r[:,None],90,1);u=np.cross([t],[[0,1,.01]])[0];u/=np.linalg.norm(u);w_=np.cross(t,u);v=(c[:,None]+R[...,None]*(np.cos(a)[None,:,None]*u+np.sin(a)[None,:,None]*w_)).reshape(-1,3);n=len(l)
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
    SP=[((.72,-1.62,-1.42),(.30,.09,.12),(.10,-.06,-.10),(.10,.45,-1.),(0,0,0)),            # 손사래
        ((.98,-1.82,-.98),(.2,.10,.16),(.04,.0,-.27),(.55,.35,-1.),(.08,.08,.08)),           # 귓속말
        ((.80,-1.30,-.90),(.12,.12,.12),(.30,.05,.38),(1.4,.1,-.5),(.1,.1,.1)),               # 어지러움(관자놀이)
        ((.80,-1.42,-1.52),(.10,.10,.12),(.16,.0,.27),(1.1,.3,-.7),(.45,.45,.45)),            # 눈물
        ((1.12,-1.20,-1.95),(.08,.10,.16),(-.08,.60,-.36),(1.6,.75,-.1),(.6,.65,.7)),         # 허리에 손
        ((.42,-1.62,.28),(.15,.15,.25),(.42,.10,-.30),(1.6,.25,-.35),(.05,.05,.05)),                  # 이마 탁
        ((1.95,-1.15,-.95),(.22,.15,.2),(.18,-.05,.02),(.3,.3,-1.),(0,1.05,1.1)),             # 가리키기
        ((.99,-1.15,-.89),(.13,.13,.13),(.36,.42,.12),(1.3,.2,-.8),(.6,.7,.7)),               # 전화
        ((1.55,-1.12,-.72),(.30,.12,.14),(.32,.0,.26),(.55,.3,-1.),(0,0,0)),                  # 손 흔들기
        ((.86,-1.72,-1.08),(.07,.06,.07),(.24,.06,.02),(1.0,.35,-.9),(.08,.08,.08)),         # 수군수군
        ((.36,-1.64,-1.30),(.10,.08,.12),(.02,-.10,-.02),(.9,.5,-.7),(.1,.85,.95))]             # 턱 괴기
    def spec(s,p,sd):
        off=np.zeros(3);pole=np.array([.95,.55,-.65]);cu=np.array([.10,.13,.17]);ax=abs(p[0])
        for c,w,o,pl,cr in s.SP:
            k=math.exp(-(((ax-c[0])/w[0])**2+((p[1]-c[1])/w[1])**2+((p[2]-c[2])/w[2])**2)**1.5)*(p[0]*sd>0);off+=k*np.array(o)*[sd,1,1];pole=pole*(1-k)+np.array(pl)*k;cu=cu*(1-k)+np.array(cr)*k
        s.ck=math.exp(-((p[1]+1.48)/.07)**4-((p[2]+1.72)/.09)**4)*float(ss(.75,.6,ax))*(p[0]*sd>0);off+=s.ck*np.array([.075*sd,-.14,.02]);pole=pole*(1-s.ck)+np.array([.42,.4,-1.])*s.ck;cu=cu*(1-s.ck)
        kn=float(ss(-2.60,-2.95,p[2]));cr=float(ss(.02,.12,-p[0]*sd))*(1-kn);off[1]+=.10*cr;return off,pole*[sd,1,1],cu+.2*cr+.25*kn,cr,kn
    def armsmake(s,q):
        s.arms=[];NAIL=np.array([.42,.010,.030])
        for sd in (-1,1):
            v,f=s.armv(sd,np.array([sd*1.0,-.1,-2.0]));a=add_mesh('arm',v,f,s.wool,parent=s.up);cv,cf=s.cuffv(sd,s._w);cu=add_mesh('cuff',cv,cf,s.wool,parent=s.up);h=empty('hand',(0,0,0),s.up)
            # 손등(-y)·손바닥(+y), 손가락 세 개 + 엄지. 발톱 대신 매니큐어
            FN=[(( .088,-.005,-.225),( .098,-.005,-.405),( .096,.010,-.555)),((.000,-.012,-.240),(.000,-.012,-.440),(.000,.008,-.605)),((-.088,-.005,-.225),(-.098,-.005,-.405),(-.096,.010,-.545))];TH=((-sd*.095,.02,-.10),(-sd*.185,.040,-.205),(-sd*.192,.062,-.330))
            def cap(P,p,r0,r1): 
                d=1e9*np.ones(len(P));p=[np.array(x) for x in p];rr=[r0,(r0+r1)/2+.004,r1]
                for i in range(2): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),.012)
                return d
            def nl(P,sd=sd):                                  # 손톱 판
                d=np.minimum.reduce([ell(P,np.array(p[2])+[0,-.020,-.022],(.030,.026,.052)) for p in FN]);return np.minimum(d,ell(P,np.array(TH[2])+[-sd*.010,-.022,-.022],(.032,.026,.050)))
            def pw(P,sd=sd):
                d=smin(ell(P,(0,0,-.155),(.140,.082,.165)),ell(P,(0,0,-.0),(.110,.090,.16)),.06);fg=np.minimum.reduce([cap(P,p,.045,.032) for p in FN]);d=smin(d,fg,.022);d=smin(d,cap(P,TH,.054,.035),.04);return smin(d,nl(P),.004)
            pad=lambda P,FN=FN,TH=TH:np.maximum.reduce([ss(.115,.085,np.hypot(P[:,0]*.95,(P[:,2]+.165)*1.0))*ss(.035,.055,P[:,1])]+[ss(.034,.022,np.hypot(P[:,0]-p[2][0],(P[:,2]-p[2][2]-.02)*.62))*ss(.018,.030,P[:,1]) for p in FN])
            v2,f2=mesh_sdf(pw,(-.30,-.16,-.70),(.30,.18,.16),.0115);nm=lambda P,nl=nl:ss(.012,.002,nl(P))
            def pc(P,pad=pad,nm=nm): c=OR+(OL-OR)*np.clip(.5+.5*noise(P,8,3),0,1)[:,None];c=c+(CR*.95-c)*(ss(.00,.035,P[:,1])*ss(.0,-.08,P[:,2]))[:,None];c=c+(np.array([.62,.25,.17])-c)*pad(P)[:,None];return c+(NAIL-c)*nm(P)[:,None]
            po=add_mesh('paw',v2,f2,mat('손',rough=.38,attr='Col',spec=.4,coat=.15),col=pc(v2)*(.80+.2*nm(v2))[:,None],parent=h);fr=Fur('pfur',v2,f2,int(15000*q),lambda P,pad=pad:.034-.014*pad(P),pc,lambda P:np.array([0,.0,-1.])+0*P,h,mask=lambda P,pad=pad,nm=nm:(1-pad(P))*(1-nm(P))*ss(.08,.03,P[:,2]),rad=.0030/q**.5,seed=20+sd,lie=.84);fr.fw=s.fingw(fr.P,sd);s.arms.append((a,cu,h,fr,sd,po,v2,s.fingw(v2,sd)))
    # ---------- 검은 바지·굽 낮은 앵클부츠
    def legsmake(s):
        kh=mat('바지',(.018,.016,.019),.72,sheen=.45,bump=[('noise',220,.25,.003),('noise',6,.2,.03)]);s.legs=[];s.kn=-3.62
        v,f=mesh_sdf(lambda P:ell(P,(0,.05,-2.25),(.56,.38,.33)),(-.8,-.5,-2.7),(.8,.6,-1.8),.04);add_mesh('pel',v,f,kh,parent=s.root)
        nz,na=260,110;z=np.linspace(-2.02,-4.80,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Zt=[-2.02,-2.3,-2.6,-2.95,-3.3,-3.62,-3.95,-4.3,-4.6,-4.80]
        _z,rx=smooth_tab(Zt,[.28,.310,.310,.285,.262,.250,.240,.228,.222,.222],300,20);_,ry=smooth_tab(Zt,[.33,.37,.370,.33,.295,.280,.285,.275,.262,.262],300,20);_,xc=smooth_tab(Zt,[.29,.30,.305,.305,.305,.305,.305,.305,.305,.305],300,20);_,yc=smooth_tab(Zt,[.05,.04,.03,.02,.0,-.01,.03,.06,.06,.06],300,20)
        Z,A=np.meshgrid(z,a,indexing='ij');g=lambda t:np.interp(-Z,-_z,t);lea=mat('부츠가죽',rough=.30,attr='Col',coat=.45,spec=.5,bump=[('noise',55,.14,.008),('noise',7,.2,.02)]);sol=mat('밑창',(.030,.018,.013),.6);self_=s
        zs=lambda y:-5.168+.135*ss(-.34,.02,y)
        def foot(P):
            x=P[:,0]/(1-.30*ss(-.30,-.80,P[:,1]));Q=np.c_[x,P[:,1:]];d=ell(Q,(0,-.36,-5.045),(.195,.44,.155));d=smin(d,ell(Q,(0,.075,-4.93),(.180,.235,.23)),.14);sf=np.maximum(np.hypot(P[:,0]/.185,(P[:,1]-.075)/.215)*.19-.19,np.maximum(P[:,2]+4.52,-P[:,2]-5.0));d=smin(d,sf,.12);return smin(d,ell(P,(0,-.19,-4.88),(.135,.28,.145),(.52,0,0)),.09)
        def boot(P): return smax(foot(P),zs(P[:,1])-P[:,2],.008)
        def sole(P):
            Q=P.copy();y=P[:,1];Q[:,2]=zs(y)+.05;d=foot(Q)-.010;top=zs(y)+.008;fl=np.maximum(d,np.maximum(P[:,2]-top,top-.040-P[:,2]));hl=np.maximum(np.maximum(d+.018+.10*np.clip(top-P[:,2],0,.2),P[:,2]-top),np.maximum(-(P[:,2]+FT),-.01-y+.06*(top-P[:,2])));return np.minimum(np.maximum(fl,-(P[:,2]+FT)),hl)
        for sd in (-1,1):
            P=np.stack([np.cos(A)*.3+sd*3,np.sin(A)*.3,Z],-1).reshape(-1,3);w=noise(P*np.array([1,1,1.5]),4.2,41,3).reshape(Z.shape);fold=lambda v:1-np.abs(np.sin(v))**.55;o=np.cos(A)*sd;kn=np.exp(-((Z+3.62)/.16)**2);an=ss(-4.35,-4.70,Z)
            d=.008*w-.012*kn*fold(Z*13+2.2*w+.9*o)-.014*an*fold(Z*11+1.6*w+1.2*np.sin(A+sd))+.014*np.exp(-((A-1.5*np.pi)*.25/.022)**2)*ss(-2.6,-2.9,Z);v=np.stack([np.cos(A)*(g(rx)+d)+sd*g(xc),np.sin(A)*(g(ry)+d)+g(yc),Z],-1);r=[]
            for dz,k in ((-.010,.985),(-.008,.95),(.06,.93),(.25,.90)): b=v[-1].copy();m=b.mean(0);b[:,:2]=(b[:,:2]-m[:2])*k+m[:2];b[:,2]+=dz;r.append(b)
            v=np.concatenate([v,np.array(r)]);n=len(v);v=v.reshape(-1,3);lp=empty('lp',(0,0,0),s.root);th=empty('thigh',(0,0,0),lp);sh=empty('shin',(0,0,0),th);f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(n-1) for j in range(na)];ob=add_mesh('pants',v,f,kh,parent=lp)
            bt=empty('boot',(sd*.315,0,0),sh);bt.rotation_euler=(0,0,sd*.17);v1,f1=mesh_sdf(boot,(-.3,-.95,-5.25),(.3,.42,-4.45),.0145);seam=np.minimum(np.abs(v1[:,1]+.16+.55*(v1[:,2]+4.85)),9);col=np.array([.052,.014,.012])*(1+.12*noise(v1,8,3))[:,None]*(1-.6*np.exp(-(seam/.010)**2)*ss(-5.02,-4.98,v1[:,2]))[:,None];add_mesh('boot',v1,f1,lea,col=col,parent=bt);sv=mesh_sdf(sole,(-.32,-.97,-5.24),(.32,.44,-4.98),.0125);add_mesh('sole',*sv,sol,parent=bt);w_=sv[0][sv[0][:,2]<-5.13];s.solep=w_[::max(1,len(w_)//400)];s.bts=getattr(s,'bts',{});s.bts[sd]=bt;bt.rotation_mode='XYZ'
            bk=np.array([[-.0,0,0]]);t=np.linspace(0,2*np.pi,60);an_=np.c_[.190*np.cos(t),.075+.222*np.sin(t),-4.885+.0*t+.045*np.sin(t)];bt_m=s.gold()
            s.legs.append((th,sh,ob,v,sd))
    def legpose(s,rx,lz,i):
        """바지는 뼈 두 개로 부드럽게 휜다"""
        th,sh,o,v,sd=s.legs[i];kb=min(1.4,abs(rx)*1.55+lz*1.1);hz,kz=-2.28,s.kn;ha=rx*1.25;up=lz*.55
        th.matrix_basis=Matrix.Translation((0,.05,hz+up))@Matrix.Rotation(ha,4,'X')@Matrix.Translation((0,-.05,-hz));sh.matrix_basis=Matrix.Translation((0,.05,kz))@Matrix.Rotation(kb,4,'X')@Matrix.Translation((0,-.05,-kz))
        w=ss(kz+.30,kz-.30,v[:,2])*kb;c,n=np.cos(w),np.sin(w);y,z=v[:,1]-.05,v[:,2]-kz;p=v.copy();p[:,1]=.05+c*y-n*z;p[:,2]=kz+n*y+c*z
        h=ss(-2.12,-2.72,v[:,2]);w=h*ha;c,n=np.cos(w),np.sin(w);y,z=p[:,1]-.05,p[:,2]-hz;p[:,1]=.05+c*y-n*z;p[:,2]=hz+n*y+c*z+up*h;setv(o,p);s._lg[i]=(ha,up,sd,kb)
    def coatdef(s,v,R):
        """코트: 아랫자락은 허벅지를 따라 밀리고, 허리 위는 상체 회전을 따라 부드럽게 돈다"""
        o=v
        if v[:,2].min()<-2.2:
            o=v.copy()
            for ha,up,sd,kb in s._lg:
                if abs(ha)+up<1e-4: continue
                w=ss(-2.15,-2.95,v[:,2])*ss(-.22,.26,v[:,0]*sd);fb=ss(.35,-.25,v[:,1]);w=w*(.25+.75*fb if ha<0 else 1-.7*fb);a=w*ha;c,n=np.cos(a),np.sin(a);y,z=v[:,1]-.05,v[:,2]+2.28;o[:,1]+=c*y-n*z-y;o[:,2]+=n*y+c*z-z+up*.5*w
        ax,an=R
        if abs(an)>1e-5: w=ss(-2.75,-1.75,v[:,2]);o=axrot(o-HIP,ax,w*an)+HIP
        return o
    # ---------- 꼬리: 줄기 곡선 + 뿌리부터 끝으로 늦게 따라오는 흔들림
    TN=44
    def tailc(s,A):
        """A (TN,) 마디마다의 흔들림 각 → 중심선"""
        c0=s.tc0;sg=np.diff(c0,axis=0);u=np.linspace(0,1,s.TN)[1:];a=A[1:]*(.15+.85*u);b=A[1:]*.55*u;sg=axrot(sg,np.array([0,1.,0]),a);sg=axrot(sg,np.array([0,0,1.]),b);return np.r_[c0[:1],c0[:1]+np.cumsum(sg,0)]
    def frames(s,c):
        T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];u=np.cross(T[0],[0,1,.01]);u/=np.linalg.norm(u);U=[u]
        for i in range(1,len(c)): u=U[-1]-T[i]*(U[-1]@T[i]);U.append(u/np.linalg.norm(u))
        U=np.array(U);return np.stack([U,np.cross(T,U),T],2)                                # (n,3,3) 열=축
    def tailmake(s,q):
        c=spl(np.array([(.02,.42,-2.42),(.14,.80,-2.78),(.52,1.00,-3.02),(.98,.98,-2.82),(1.24,.90,-2.32),(1.25,.86,-1.78),(1.10,.86,-1.30),(1.02,.88,-1.05)]),200);
        for _ in range(300): c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]
        g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];s.tc0=np.stack([np.interp(np.linspace(0,g[-1],s.TN),g,c[:,i]) for i in range(3)],1);u=np.linspace(0,1,s.TN);s.tr=np.interp(u,[0,.10,.25,.45,.65,.82,.93,1],[.09,.12,.20,.295,.320,.255,.145,.03]);s.tA=None
        v,f=tube(s.tc0,s.tr,40);v=np.asarray(v);f=[x for x in f if len(x)==4];tri=np.array([t for a,b,c_,d in f for t in ((a,b,c_),(a,c_,d))]);a_=v[tri];nr=np.cross(a_[:,1]-a_[:,0],a_[:,2]-a_[:,0]);ce=np.repeat(s.tc0,40,0)
        if (nr*(a_.mean(1)-ce[tri[:,0]])).sum()<0: tri=tri[:,::-1]
        kd=cKDTree(s.tc0);uu=lambda P:kd.query(P)[1]/(s.TN-1);F0=s.frames(s.tc0)
        def col(P): u=uu(P);n=noise(P,6,55);n2=noise(P,14,56);c=np.array([.74,.052,.005])+(np.array([.82,.085,.009])-np.array([.74,.052,.005]))*np.clip(.5+.5*n,0,1)[:,None];c=c+(RD*1.4-c)*(.5*ss(.0,.8,n2))[:,None];c=c+(BK*2-c)*(.55*ss(.60,.70,u+.05*n2)*ss(.78,.72,u+.05*n2))[:,None];return c+(CR-c)*ss(.72,.78,u+.05*n2)[:,None]
        s.tail=add_mesh('tail',v,tri,mat('꼬리살',rough=.7,attr='Col'),col=col(v)*.7,parent=s.root)
        s.tf=Fur('tfur',v,tri,int(110000*q),lambda P:.14+.20*np.interp(uu(P),[0,.3,.6,.85,1],[.2,.8,1,1,.9]),col,lambda P:F0[np.minimum(kd.query(P)[1],s.TN-1),:,2],s.root,rad=.0044/q**.5,seed=77,lie=.62,clump=.60,curl=.16)
        P=s.tf.P;i=kd.query(P)[1];i=np.clip(i,0,s.TN-1);s.ti=i;s.tl=np.einsum('nji,nj->ni',F0[i],P-s.tc0[i]);s.tD=np.einsum('nji,nkj->nki',F0[i],s.tf.D)
    def tailpose(s,th,dt):
        n=s.TN
        if s.tA is None: s.tA=np.full((3,n),th)
        k=1-math.exp(-dt/.16)                                        # 세 겹의 늦음: 뿌리 → 가운데 → 끝
        for _ in range(1): s.tA[0]+=(th-s.tA[0])*min(1,k*2.2);s.tA[1]+=(s.tA[0]-s.tA[1])*k;s.tA[2]+=(s.tA[1]-s.tA[2])*k
        u=np.linspace(0,1,n);A=np.where(u<.5,s.tA[0]*(1-2*u)+s.tA[1]*2*u,s.tA[1]*(2-2*u)+s.tA[2]*(2*u-1));c=s.tailc(A);setv(s.tail,tube(c,s.tr,40)[0]);F=s.frames(c)[s.ti];return c[s.ti]+np.einsum('nij,nj->ni',F,s.tl),np.einsum('nij,nkj->nki',F,s.tD)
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
                sw=abs(x)>.55;x=x*(1.06 if not sw else .98);z=z-.25 if not sw else z-.12;y=float(s.surf(np.array([x]),np.array([max(z,-.80)]))[0])-.115-.05*float(ss(-.35,-.6,z));sc*=.95
            elif k=='vein': x,z=x*.60,z*.86;y=-1.02;sc*=.95
            elif k=='heart': x,z,sc=x*.95,z+.75,sc*1.05
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.root;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    # ---------- 손 좌표 옮기기 (act.py 의 옛 좌표 → 내 몸)
    HM=([-3.1,-2.5,-2.0,-1.75,-1.5,-1.28,-1.0,-.90,-.54,-.12,.28],[-2.75,-1.88,-1.05,-.72,-.45,-.22,-.05,.05,.35,.90,1.15])
    def hmap(s,p,hx=0.,hz=0.):
        x,y,z=p;ax=abs(x);z2=float(np.interp(z,*s.HM));low=float(ss(-1.7,-2.4,z));out=float(ss(.65,1.2,ax));x2=x*(.80-.0*out*low);y2=y*.62-.02;k=out*low;y2=y2*(1-k)+(y+.42+(-.05))*k;return np.array([x2,y2,z2*(1-k)+(z+.24)*k])
    def clear(s,o,hx,hz):                                   # 손목이 머리·주둥이·몸통 속으로 들어가지 않게
        for c,r in (((hx,-.02,NZ+HS*.86+hz),(1.04,1.00,1.02)),((hx,-.95,NZ+HS*.30+hz),(.42,.62,.34)),((0,.03,-1.2),(.74,.60,1.7))):
            c=np.array(c);r=np.array(r);d=(o-c)/r;n=np.linalg.norm(d)
            if n<1: d=d+np.array([0,-.35,0])*(1-n);o=c+d/np.linalg.norm(d)*r
        return o
    def flip(s,p):
        """들어 올려 밖으로 뻗은 손은 손바닥을 앞으로"""
        x,y,z=p;out=float(ss(.965,1.015,abs(x))*ss(-2.1,-1.7,z));w=math.exp(-((y+1.62)/.10)**2-((z+1.42)/.10)**2)*float(ss(.42,.5,abs(x)));return max(out,w)
    def wrist(s,i,x,z,T,dt):
        """손목이 한 장면 만에 뒤집히지 않게 팔 축 둘레 회전 빠르기를 묶는다(초당 20라디안)"""
        st=s.__dict__.setdefault('_wr',{});pv=st.get(i);x=x.normalized()
        if pv is not None and 0<=T-pv[1]<=2.5*dt:
            p=pv[0]-z*pv[0].dot(z)
            if p.length>.15: p.normalize();an=math.atan2(z.dot(p.cross(x)),p.dot(x));m=20*dt;x=(Matrix.Rotation(max(-m,min(m,an)),3,z)@p).normalized()
        st[i]=(x.copy(),T);return x
    def ground(s,q,k):
        """다리를 움직일 때 디딘 발이 바닥(-5.2)에 붙게 몸을 올리고 내린다"""
        ac=max(abs(a)+b for a,b in q['leg'])+abs(s._lg[0][0])
        if ac<1e-4: return 0.
        lo=9.
        for th,sh,o,v,sd in s.legs: M=np.array(th.matrix_basis@sh.matrix_basis@s.bts[sd].matrix_basis);lo=min(lo,(s.solep@M[:3,:3].T+M[:3,3])[:,2].min())
        d=-FT-(s.root.location[2]+BS*k*lo);return d if d>0 else d*min(1,ac/.10)*(1-float(ss(.09,.13,q['z'])))
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0)),curl=None),**q}
        q['lu']=q['lu'] if isinstance(q['lu'],(tuple,list)) else (q['lu'],)*2;k=1+q['sq'];rk=BS/math.sqrt(k);s.root.location=(q['x'],0,q['z']*.72-FT*(1-BS*k));s.root.scale=(rk,rk,BS*k);s.root.rotation_euler=(0,0,q['twist']*.75)
        kn=max([s.spec(np.array(h,float),1 if i else -1)[4] for i,h in enumerate(q['hands']) if h is not None] or [0]);bend=.62*kn
        R=Euler((bend,q['lean'],q['twist']*.25)).to_quaternion();ax,an=R.to_axis_angle();ax=np.array(ax) if abs(an)>1e-6 else np.array([0,0,1.]);UP=Matrix.Translation(HIP)@R.to_matrix().to_4x4()@Matrix.Translation(-HIP);s.up.matrix_basis=UP;s._lg=[(0,0,-1,0),(0,0,1,0)]
        for i,(rx,lz) in enumerate(q['leg']): s.legpose(rx-(.42*kn if i==0 else 0),lz,i)
        s.root.location[2]+=s.ground(q,k);s.fxpose(q['fx']);s.neck.location=(q['hx'],.06,NZ+q['hz']*.8);s.neck.rotation_euler=(q['pitch']-bend*.45,q['roll'],q['yaw']);s.jaw.rotation_euler=(J0+q['jaw']*J1,0,0)
        setv(s.head,face(s.hv,q,s.hw));bw=face(s.bw,q)-s.bw;s.setc(s.bc,s.bP+bw.reshape(s.bP.shape))
        for i,(e,gz,ir,lu,ll,sd,lf,lc) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1))
            eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));s.lidfurpose(lf[0],eu);s.lidfurpose(lf[1],el);[s.setc(c,p) for c,(p,_) in zip(lc,s.lashP(eu,sd))]
        for i,(e,fr,sd) in enumerate(s.ears): e.rotation_euler=(q['ear']*.30-.06,sd*(.26+q['ear']*.62),-sd*.12+sd*q['ear']*.2);s.eg[i].rotation_euler=(-q['pitch'],-q['roll']+.10*math.sin(T*3.1+sd),0)
        b=1+.018*q['breath'];tw={i:(t,j) for i,t,j in s.sct}
        for i,(o,v0) in enumerate(s.brs):
            v=v0.copy();m=ss(-2.0,-1.3,v[:,2])*ss(-.1,-.6,v[:,2]);v[:,0]*=1+(b-1)*m;v[:,1]*=1+(b-1)*1.8*m
            if i in tw: t,j=tw[i];v[:,0]+=t**2*(.022*math.sin(T*2.3+j*1.7)-.10*q['roll']*0+.05*math.sin(T*1.1+j));v[:,1]-=t**2*.02*(1+math.sin(T*2.9+j))
            setv(o,s.coatdef(v,(ax,an)))
        IU=np.array(UP.inverted())
        for i,(a,cu,h,fr,sd,po,pv,pw) in enumerate(s.arms):
            h0=np.array([sd*1.22,-.42,-2.42]) if q['hands'][i] is None else np.array(q['hands'][i],float);off,pole,fc,cr,_k=s.spec(h0,sd);ck=s.ck
            if q['curl'] is not None:
                c_=float(q['curl'][i]) if isinstance(q['curl'],(tuple,list)) else float(q['curl'])
                if abs(c_-.25)>1e-3: fc=np.array([c_,c_*1.03,c_*1.06])*(np.array([.0,1,1]) if fc[2]-fc[0]>.7 else 1)
            hr=np.array(q['hrot'][i],float)*[1,1-.85*ck,1]+[0,0,-sd*.62*ck];hd=s.clear(s.hmap(h0)+off,q['hx'],q['hz']*.8)
            if _k>0: kp=IU@np.array([-.52 if sd<0 else -.02,-1.02,-2.66,1]);hd=hd*(1-_k)+kp[:3]*_k
            v,_=s.armv(sd,hd,pole);setv(po,s.curl(pv,pw,fc));fr.now=s.curl(fr.P,fr.fw,fc,fr.D);setv(a,v);c,_=s.cuffv(sd,s._w);setv(cu,c);p,t=s._w;z=-Vector(t);y=Vector((0,1,0))
            if abs(z.y)>.97: y=Vector((0,1,.3))
            x=y.cross(z).normalized();x=s.wrist(i,Matrix.Rotation(math.pi*s.flip(h0)*(-sd),3,z)@x,z,T,dt);y=z.cross(x);M=Matrix((x,y,z)).transposed()@Euler(hr).to_matrix()@Matrix.Rotation(.55*cr,3,'X');h.matrix_basis=Matrix.Translation(Vector(p+t*.075))@M.to_4x4()
        tp,td=s.tailpose(float(np.clip(q['tail'],-1.6,1.6))*.26-.25*q['twist']*0,dt)
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);w=s.fw;a=J0+q['jaw']*J1
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A);s.wf.update(None,None,W(s.hd),**A);s.tf.update(tp,lambda D:td,W(s.root),**A)
        for e,fr,sd in s.ears: fr.update(None,None,W(e),**A)
        for a_ in s.arms: fr=a_[3];fr.update(fr.now[0],lambda D,fr=fr:fr.now[1],W(a_[2]),**{**A,'wind':.0})
