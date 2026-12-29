from zoo import *
import eyekit
SK=np.array([.70,.16,.03]);OR=np.array([.74,.125,.013]);OL=np.array([.82,.215,.030]);WH=np.array([.93,.81,.64]);BK=np.array([.018,.013,.011])
# ---------- 머리 조각
EY=(.37,-.70,.15);ER=.265
def headsdf(P):
    Q=P.copy();Q[:,0]=np.abs(Q[:,0])
    d=ell(Q,(0,.08,.08),(1.02,.92,.93));d=smin(d,ell(Q,(.52,-.22,-.30),(.55,.52,.50)),.25)
    d=smin(d,ell(Q,(0,-.72,.02),(.23,.40,.24)),.16);d=smin(d,ell(Q,(.38,-.70,.44),(.30,.20,.13)),.16)
    d=smax(d,-ell(Q,(EY[0],EY[1]-.10,EY[2]),(.30,.26,.28)),.09)
    d=smin(d,ell(Q,(.185,-.95,-.27),(.27,.27,.21)),.07);d=smin(d,ell(Q,(0,-.74,-.66),(.33,.34,.19)),.12)
    d=smax(d,-cav(P),.035);return d
def cav(P):                                            # 벌린 상태로 조각하고, 다물 때는 턱을 돌려 닫는다
    x=np.abs(P[:,0]);zc=-.505+.16*np.clip(x,0,.5)**1.3;return np.maximum(np.maximum(np.abs(P[:,2]-zc)-.055*np.clip(1.15-x/.40,0.02,1),P[:,1]+.38),x-.43)
JP=np.array([0,-.12,-.42]);JC=-.150
def jawW(P): x=np.abs(P[:,0]);zc=-.505+.16*np.clip(x,0,.5)**1.3;return ss(-.25,-.62,P[:,1])*ss(zc+.035,zc-.035,P[:,2])*ss(.62,.34,x)
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def uplip(P):
    """윗입술 앞쪽 안면: 놀라거나 울면 뒤집혀 보이는 자리. 빨간 맨살이면 콧구멍처럼 보인다(12/29) → 흰 털로 덮는다"""
    x=np.abs(P[:,0]);zc=-.505+.16*np.clip(x,0,.5)**1.3;return ss(zc-.012,zc+.010,P[:,2])*ss(-.70,-.84,P[:,1])
def face(P,q,W=None):
    """표정 변형. q: jaw 0~1 smile -1~1 brow(L,R) tilt(L,R) puff"""
    o=P.copy();w=jawW(P) if W is None else W;a=JC+q['jaw']*.56;c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.36,-.84,-.44),(.17,.30,.15));o+=g[:,None]*np.array([sd*.095,.06,.20])*q['smile']
        g=G(P,(sd*.55,-.60,-.12),(.26,.3,.17));o+=g[:,None]*np.array([sd*.03,-.05,.075])*max(0,q['smile'])
        g=G(P,(sd*.38,-.80,.50),(.27,.4,.17));o[:,2]+=g*.15*q['brow'][i];inn=np.clip((.38-sd*P[:,0])/.25,-1,1);o[:,2]+=g*inn*.13*q['tilt'][i];o[:,1]-=g*.03*abs(q['tilt'][i])
        g=G(P,(sd*.52,-.62,-.32),(.3,.35,.25));o[:,0]+=sd*g*.12*q['puff'];o[:,1]-=g*.05*q['puff']
    return o
def headcol(P):
    n=len(P);x=np.abs(P[:,0]);y=P[:,1];z=P[:,2];n1=noise(P,3.2,3);n2=noise(P,7,4);c=OR+(OL-OR)*ss(-.1,.7,.45*n1+.3-.6*z)[:,None]
    wh=np.maximum.reduce([ss(.50,.34,np.linalg.norm((P-0)*1.0-np.c_[np.sign(P[:,0])*.20,np.full(n,-.98),np.full(n,-.36)],axis=1)*1.05),ss(-.52,-.68,z+.05*n2),
        ss(.34,.24,np.hypot((x-.42)*.9,(z-.47)*1.35))*ss(-.35,-.55,y), ss(.74,.92,x+.08*n2+.22*np.clip(-z-.1,0,1)-.25*np.clip(z,0,1))*ss(.35,-.05,z), ss(.36,.30,np.hypot(x-.38,z-.12))*ss(-.3,-.5,y)*.75])
    c=c+(WH-c)*wh[:,None]
    # 줄무늬: 이마(가운데서 옆으로 휘는 띠) · 뺨(바깥쪽 호) · 뒤통수
    f=z*9.5+1.9*x**1.5*1.7+.8*n1;fore=(np.sin(f*1.9)-.30-1.0*np.abs(x-.24)*1.2+.25*n2)*ss(.42,.55,z)*ss(.80,.45,x);mid=ss(.050,.028,np.abs(x-.075-.05*np.sin(z*9)))*ss(.50,.64,z)*ss(1.02,.86,z)
    rr=np.hypot(x-.18,(z+.02)*.92);ch=(np.sin(rr*36+1.2*n1+z*3.4)-.42+.30*n2)*ss(.50,.62,rr)*ss(.62,.40,z)*ss(-.95,-.70,z)
    bk=(np.sin(z*13+2*n1)-.05)*ss(-.05,.3,y);br=ss(.050,.022,np.abs(z-.60-.10*np.cos((x-.40)*5)+.03*n2))*ss(.14,.2,x)*ss(.64,.56,x)*ss(-.3,-.5,y)
    k=np.clip(np.maximum.reduce([ss(0,.22,fore),mid*.9,ss(0,.25,ch),ss(0,.3,bk),br]),0,1);ln=ss(.055,.02,np.abs(np.hypot(x-EY[0],z-EY[2])-.285))*ss(-.35,-.55,y)*.9;k=np.maximum(k,ln)
    k*=1-ss(.30,.2,np.linalg.norm(P-np.c_[np.sign(P[:,0])*.18,np.full(n,-1.0),np.full(n,-.32)],axis=1));k*=1-ss(.62,.46,np.linalg.norm((P-np.c_[np.sign(P[:,0])*.12,np.full(n,-.86),np.full(n,-.56)])*np.array([.95,.8,1.15]),axis=1));c=c+(BK-c)*k[:,None]
    dots=ss(.45,.6,np.sin(z*46)*np.sin(x*44+1))*ss(.24,.1,np.hypot(x-.24,(z+.27)*1.4))*ss(-.85,-1.,y)*.0;return c*(1-dots[:,None])
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=np.full(len(P),.17);L+=.27*ss(.60,.98,x)*ss(.35,-.1,z)*ss(-.7,-.2,y);L+=.20*ss(-.62,-.95,z);L*=1-.62*ss(-.45,-.95,y)*ss(-.75,-.35,z);e=np.hypot(x-EY[0],z-EY[2]);L*=1-.62*ss(.40,.27,e)*ss(-.3,-.5,y)
    L*=1-.60*ss(-.30,-.62,z)*ss(.34,.56,x)      # 턱 옆 흰 털이 옷깃·어깨에 얹히지 않게 짧게
    L*=1-.35*ss(.36,.2,x)*ss(-.5,-.8,y);L*=1-.45*uplip(P)*ss(-.36,-.42,z);return np.maximum(L,.032)
def headflow(P): s=np.sign(P[:,0]);x=np.abs(P[:,0]);c=np.array([0,-1.15,-.02]);F=P-c;F[:,0]*=1.25;F[:,2]+=-.35*ss(.5,.9,x);lo=ss(-.45,-.7,P[:,2]);F[:,2]-=.8*lo;return F
HS=.97;FT=6.45;SC=.865;DL=1.25
def legz(z): return np.interp(z,[-5.95,-3.7,9],[-4.70,-3.7,9])-np.clip(-5.95-z,0,None)   # 늘인 다리 → 원래 좌표
#                                   # 머리 배율 · 발바닥 깊이(캔바 기준 그림 비율: 머리 35%, 상의 38%, 다리 27%)
class Tiger:
    def __init__(s,q=1.):
        s.root=empty('root');s.hip=empty('hip',(0,.1,-2.75),s.root);s.neck=empty('neck',(0,.12,-.98),s.root);s.neck.scale=(HS,)*3
        s.hd=empty('head',(0,-.12,.92),s.neck)               # 머리 원점(목이 축)
        v,f=mesh_sdf(headsdf,(-1.35,-1.4,-1.15),(1.35,1.2,1.2),.027/ (1 if q>.5 else .7));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.0,0,1)/(.018-.010*ss(-.80,-.95,v[:,1])))*(v[:,1]<-.36)*(1-.97*uplip(v));col=headcol(v)*.55;col=col+(np.array([.16,.018,.02])-col)*np.clip(inn*1.3,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        ms=lambda P:(cav(P)>(.03-.018*ss(-.80,-.95,P[:,1])*(P[:,2]>-.49))*(1-1.3*uplip(P)))*(ell(np.c_[np.abs(P[:,0]),P[:,1:]],EY,(ER*.98,)*3)>.012)*(ell(P,(0,-1.17,-.10),(.15,.12,.10))>0)
        dens=lambda P:ms(P)*(1+1.6*ss(-.3,-.8,P[:,1]))
        s.fur=Fur('hfur',v,f,int(170000*q),headlen,headcol,headflow,s.hd,mask=dens,rad=.0036/ q**.5,clump=.55,curl=.16,lie=lambda P:.60+.20*ss(-.5,-.9,P[:,1])+.16*ss(.45,.80,P[:,2]),under=.42,fly=.008);s.fw=jawW(s.fur.P)
        # 귀
        s.ears=[]
        for sd in (-1,1):
            e=empty('ear',(sd*.70,.10,.70),s.hd);b=lambda P,sd=sd:smax(ell(P,(sd*.13,.02,.20),(.33,.17,.36),(0,sd*.42,0)),-ell(P,(sd*.13,-.17,.22),(.23,.17,.26),(0,sd*.42,0)),.05);v2,f2=mesh_sdf(b,(-.7,-.4,-.35),(.7,.4,.75),.026)
            ic=lambda P,sd=sd:(ss(.02,-.03,P[:,1]+.10*np.hypot(P[:,0]-sd*.13,P[:,2]-.2))*ss(.31,.25,np.hypot((P[:,0]-sd*.13)*1.05,P[:,2]-.2)))[:,None];cf=lambda P,sd=sd:BK+(WH-BK)*ic(P)
            add_mesh('ear',v2,f2,mat('귀',rough=.7,attr='Col',spec=.2),col=np.where(ic(v2)>.5,np.array([.42,.17,.13]),BK*2),parent=e);fr=Fur('efur',v2,f2,int(20000*q),lambda P:.10+.17*ic(P)[:,0]*ss(.32,.05,P[:,2]),cf,lambda P,sd=sd:P-np.array([sd*.0,.0,-.2]),e,rad=.0042/q**.5,seed=5+sd);s.ears.append((e,fr,sd))
        # 코·수염
        nz=lambda P:smin(smin(ell(np.c_[np.abs(P[:,0]),P[:,1:]],(.065,-1.185,-.085),(.095,.085,.068)),ell(P,(0,-1.18,-.12),(.075,.08,.075)),.07),1e9*np.ones(len(P)),.01);nz2=lambda P:smax(nz(P),-ell(np.c_[np.abs(P[:,0]),P[:,1:]],(.082,-1.275,-.115),(.032,.05,.021)),.02)
        v2,f2=mesh_sdf(nz2,(-.3,-1.45,-.35),(.3,-.95,.1),.011);add_mesh('nose',v2,f2,mat('코',(.43,.105,.080),.38,bump=[('noise',70,.35,.008)],coat=.75,sss=.3),parent=s.hd)
        s.wh=[]
        r=np.random.default_rng(3);cu=bpy.data.hair_curves.new('wh');n=18;K=9;cu.add_curves([K]*n);pp=[]
        for i in range(n):
            sd=-1 if i%2 else 1;p0=np.array([sd*r.uniform(.24,.38),-1.08+r.uniform(-.02,.08),-.27+r.uniform(-.08,.08)]);t=np.linspace(0,1,K)[:,None];d=np.array([sd*1.,-.12,r.uniform(-.12,.28)]);pp.append(p0+d*t*r.uniform(.6,.85)+np.array([0,.12,-.28])*t*t)
        s.whP=np.array(pp);cu.attributes['position'].data.foreach_set('vector',s.whP.astype('f').ravel());a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.tile(np.linspace(.0075,.0012,K),n).astype('f'));o=bpy.data.objects.new('wh',cu);bpy.context.collection.objects.link(o);o.parent=s.hd;cu.materials.append(mat('수염',(.9,.88,.84),.35));s.whc=cu
        # 입속
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.60,-.585),(.21,.36,.065)),-ell(P,(0,-.75,-.50),(.02,.4,.05)),.05),(-.4,-1.2,-.8),(.4,-.1,-.3),.018);add_mesh('tongue',tv-JP,tf,mat('혀',(.62,.13,.13),.38,sss=.3,coat=.3),parent=s.jaw)
        tm=mat('이',(.88,.84,.74),.22,coat=.4,sss=.1)
        def cone(x,y,z,r0,h,par,up): 
            pr=[(r0*(1-t**1.7)+.002,h*t*(1 if up else -1)) for t in np.linspace(0,1,9)];v,f=lathe(pr,14);o_=add_mesh('t',v,f,tm,parent=par);o_.location=(x,y,z);s.tee=getattr(s,'tee',[])+[o_]
        for sd in (-1,1): cone(sd*.175,-1.00,-.425,.032,.074,s.hd,False);cone(sd*.135,-.93-JP[1],-.575-JP[2],.024,.055,s.jaw,True);None
        # 눈
        s.eyes=[]
        lidm=mat('눈꺼풀',rough=.7,attr='Col',sheen=.5,bump=[('noise',38,.22,.012)]);lc=eyekit.edge_color(40,14,(.70,.27,.08),(.035,.014,.010),(.34,.10,.08))
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);gz=empty('gaze',(0,0,0),e);ir=eyekit.Eye(gz,e,sd,ER,.60,.50,((.055,.018,.004),(.40,.150,.022),(.030,.012,.006)),(.86,.82,.76),(.50,.21,.17))
            up=s.lid(1);lo=s.lid(-1);lu=add_mesh('lidU',up[0],up[1],lidm,col=lc,parent=e);ll=add_mesh('lidL',lo[0],lo[1],lidm,col=lc,parent=e);s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q)))
        s.glasses();s.hat();s.body(q);s.fxmake()
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0])
        e[0].position=.0;e[0].color=(.004,.003,.003,1);e[1].position=.56;e[1].color=(.004,.003,.003,1)
        for p,co in ((.60,(.13,.045,.010,1)),(.80,(.27,.105,.020,1)),(.92,(.09,.032,.008,1)),(.97,(.015,.007,.004,1)),(1.,(.03,.02,.015,1))): q=e.new(p);q.color=co
        n.links.new(r.outputs[0],b.inputs['Base Color'])
    def lid(s,k):
        nu,nv=40,14;R0,R1=ER*1.035,ER*1.10;s._l=(nu,nv);v=np.zeros((nu*nv*2,3));f=[]
        for a in range(nu-1):
            for b in range(nv-1): i=a*nv+b;f.append((i,i+nv,i+nv+1,i+1) if k>0 else (i,i+1,i+nv+1,i+nv));j=i+nu*nv;f.append((j,j+1,j+nv+1,j+nv) if k<0 else (j,j+1,j+nv+1,j+nv))
        for a in range(nu-1): i=a*nv+nv-1;j=i+nu*nv;f.append((i,i+nv,j+nv,j))
        return v+1e-3*rs.normal(size=v.shape),f
    def lidv(s,k,close,curve,tilt):
        """k 1 위/-1 아래. close: 위 -1(활짝)~1(완전히 감음). curve>0 눈웃음(∩), tilt 안쪽이 내려감(화남)"""
        nu,nv=s._l;u=np.linspace(-1,1,nu)[:,None];w=np.linspace(0,1,nv)[None];lon=u*1.42
        edge=(.78-.90*(close+1)/2*1.12 if k>0 else -.80+.62*(close+1)/2);edge=edge+(.30*(.45-u*u) if k>0 else -.26*(.45-u*u))+curve*(.42*(1-u*u)-.12)+tilt*u*.30;top=(1.45 if k>0 else -1.45);lat=top+(edge-top)*w
        out=[]
        for R in (ER*1.09,ER*1.035): 
            R_=R-(ER*.035)*(w>.97)*(R>ER*1.05)+(R>ER*1.05)*ER*(.040*np.exp(-((w-.60)/.13)**2)-.018*np.exp(-((w-.36)/.05)**2));out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lidfur(s,e,sd,q):
        out=[]
        for k in (1,-1):
            v=s.lidv(k,.9,0,0);f=np.array(s.lid(k)[1]);f=f[:39*13*2:2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            col=lambda P,k=k:(OL*.86+WH*.14)+0*P if k>0 else WH*.95+0*P
            fr=Fur('lid',v,tr,int(8500*q),lambda P:.055+0*P[:,0],col,lambda P,k=k:np.array([sd*.55,0,.75*k])+0*P,e,rad=.0036/q**.5,seed=60+k+sd,lie=.72,clump=.25);n=len(fr.P);nu,nv=s._l
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));ed=s.lidv(k,.9,0,0).reshape(2,nu,nv,3)[0];le=np.arcsin(np.clip(ed[:,-1,2]/np.linalg.norm(ed[:,-1],axis=1),-1,1));ul=np.linspace(-1,1,nu)*1.42;eg=np.interp(lon,ul,le);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,1);fr.lon=lon;fr.lat=lat;fr.k=k;fr.ul=ul;out.append(fr)
        return out
    def lidfurpose(s,fr,close,curve,tilt):
        nu,nv=s._l;ed=s.lidv(fr.k,close,curve,tilt).reshape(2,nu,nv,3)[0];le=np.arcsin(np.clip(ed[:,-1,2]/np.linalg.norm(ed[:,-1],axis=1),-1,1));eg=np.interp(fr.lon,fr.ul,le);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.09
        P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    def glasses(s):
        m=mat('뿔테',(.16,.055,.018),.16,coat=.8,bump=None);n=m.node_tree;t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=9;t.inputs['Detail'].default_value=3;r=n.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.42;r.color_ramp.elements[0].color=(.02,.008,.005,1);r.color_ramp.elements[1].position=.62;r.color_ramp.elements[1].color=(.36,.12,.025,1);tc=n.nodes.new('ShaderNodeTexCoord');n.links.new(tc.outputs['Object'],t.inputs['Vector']);n.links.new(t.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
        g=s.gl=empty('glasses',(0,-1.075,.10),s.hd)
        for sd in (-1,1):
            a=np.linspace(0,2*math.pi,73)[:-1];c=np.c_[sd*.385+.345*np.cos(a),.10*np.abs(np.cos(a)*.345*sd+.385)**2*1.0,.325*np.sin(a)];n_=len(c);T=np.roll(c,-1,0)-np.roll(c,1,0);T/=np.linalg.norm(T,axis=1)[:,None];U=c-np.array([sd*.385,0,0]);U[:,1]=0;U/=np.linalg.norm(U,axis=1)[:,None];Y=np.cross(T,U);b=np.linspace(0,2*math.pi,15)[:-1]
            v=(c[:,None]+.027*np.cos(b)[None,:,None]*U[:,None]+.036*np.sin(b)[None,:,None]*Y[:,None]).reshape(-1,3);k=14;add_mesh('rim',v,[(i*k+j,((i+1)%n_)*k+j,((i+1)%n_)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n_) for j in range(k)],m,parent=g)
            v,f=tube(bez([(sd*.72,.06,.08),(sd*.95,.12,.10),(sd*1.03,.6,.10),(sd*1.05,1.1,.06)],24),np.full(24,.026),12);add_mesh('leg',v,f,m,parent=g)
        v,f=tube(bez([(-.06,.0,.06),(-.03,-.03,.12),(.03,-.03,.12),(.06,.0,.06)],12),np.full(12,.026),12);add_mesh('br',v,f,m,parent=g)
    def hat(s):
        h=s.ht=empty('hat',(0,.13,.70),s.hd);h.rotation_euler=(-.20,0,.0);cl=mat('모자',(.105,.115,.048),.82,sheen=.35,bump=[('noise',160,.35,.008),('noise',7,.35,.05)])
        pr=[(.001,.80),(.3,.795),(.55,.77),(.72,.72),(.80,.64),(.85,.45),(.90,.2),(.945,.03),(.97,-.01),(1.12,-.075),(1.30,-.17),(1.46,-.275),(1.475,-.295),(1.46,-.305),(1.29,-.20),(1.1,-.105),(.95,-.045),(.90,.0)]
        p=np.array(pr);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];tt=np.linspace(0,t[-1],110);p=np.c_[np.interp(tt,t,p[:,0]),np.interp(tt,t,p[:,1])];ke=np.array([.25,.5,.25]);
        for _ in range(3): p[1:-1]=p[:-2]*.25+p[1:-1]*.5+p[2:]*.25
        def fn(v):
            a=np.arctan2(v[:,1],v[:,0]);r=np.hypot(v[:,0],v[:,1]);b=ss(.95,1.45,r);v=v.copy();v[:,2]+=b*(.085*np.sin(2*a+.6)+.05*np.sin(3*a+1.4)+.022*np.sin(7*a))+(1-b)*.02*noise(v,4,8)*(v[:,2]>.1);k=1+(1-b)*.018*noise(v,5,9);v[:,0]*=k;v[:,1]*=k*.97;return v
        v,f=lathe(p,160,fn);add_mesh('hat',v,[x[::-1] for x in f],cl,parent=h)
        st=mat('실',(.23,.24,.12),.8)                                # 박음질·끈
        for r,z,w in ((1.40,None,.007),(1.31,None,.007),(1.22,None,.007),(1.13,None,.007),(.955,.055,.016),(.925,.13,.007)):
            a=np.linspace(0,2*np.pi,241)[:-1];im_=int(np.argmax(p[:,0]));zz=np.interp(r,p[:im_+1,0],p[:im_+1,1]) if z is None else z;c=fn(np.c_[r*np.cos(a),r*np.sin(a),np.full(240,zz)]);c[:,2]+=.006 if z is None else 0;v,f=tube(np.r_[c,c[:1]],np.full(241,w),6,False);add_mesh('st',v,f,st,parent=h)
        me=mat('쇠',(.35,.33,.30),.3,metal=1);to=mat('토글',(.03,.03,.03),.35,coat=.3)
        for x in (-.17,.17): v,f=tube(np.array([[.028*math.cos(a)+x,-.955+.3*x*x,.30+.028*math.sin(a)] for a in np.linspace(0,2*math.pi,25)]),np.full(25,.009),8,False);add_mesh('ey',v,f,me,parent=h)
        v,f=tube(bez([(-.17,-.945,.30),(-.07,-1.0,.24),(.07,-1.0,.24),(.17,-.945,.30)],20),np.full(20,.013),8);add_mesh('co',v,f,to,parent=h);v,f=mesh_sdf(lambda P:ell(P,(0,-.985,.25),(.052,.036,.042)),(-.1,-1.05,.18),(.1,-.9,.33),.008);add_mesh('tg',v,f,to,parent=h)
    def body(s,q):
        s.jm=mat('패딩',(.70,.125,.014),.56,sheen=.35,coat=.0,bump=[('noise',5,.30,.05),('noise',26,.20,.012)]);rib=mat('시보리',(.62,.115,.014),.8,sheen=.3)
        NB=7;zt,zb=-1.02,-3.55                                         # 몸통: 가로 누빔 띠
        def prof(z): u=(zt-z)/(zt-zb);return .60+.66*ss(-.06,.46,u)+.10*ss(.4,.9,u)-.10*ss(.9,1.05,u)
        def bodyf(ph=0):
            nz,na=150,200;z=np.linspace(zt,zb,nz);a=np.linspace(0,2*np.pi,na,endpoint=False);Z,A=np.meshgrid(z,a,indexing='ij');u=(zt-Z)/(zt-zb)*NB+.10*np.sin(A*2+.5);fr=u-np.floor(u);pf=(np.sin(np.pi*fr))**.42;R=prof(Z)*(1+0*A)+.115*pf-.03
            P=np.stack([np.cos(A)*R,np.sin(A)*R*.84,Z],-1).reshape(-1,3);w=noise(P*np.array([3.2,3.2,1]),3.4,21,3);R2=R+.030*w.reshape(R.shape)*pf+.016*np.sin(A*31+5*noise(P,2,5).reshape(R.shape))*(1-pf)
            da=np.abs(A-1.5*np.pi)*R;uu=(zt-Z)/(zt-zb);gap=.10+.34*uu**.8;R2=R2-.30*ss(gap+.07,gap-.03,da)+.035*np.exp(-((da-gap-.10)/.07)**2);return np.stack([np.cos(A)*R2,np.sin(A)*R2*.84+.1,Z-.02*pf],-1).reshape(-1,3),nz,na
        v,nz,na=bodyf();f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(nz-1) for j in range(na)];s.bv=v;s.bo=add_mesh('torso',v,f,s.jm,parent=s.root)
        v,f=lathe([(1.16,zb+.10),(1.23,zb+.02),(1.22,zb-.07),(1.16,zb-.10),(1.02,zb-.06)],240,lambda v:(lambda w:np.c_[w[:,0],w[:,1]+.30*ss(.52,.40,np.abs(w[:,0]))*(w[:,1]<0),w[:,2]])(np.c_[v[:,0]*(1+.012*np.sin(np.arctan2(v[:,1],v[:,0])*60)),v[:,1]*.84*(1+.012*np.sin(np.arctan2(v[:,1],v[:,0])*60))+.1,v[:,2]]));s.hem=add_mesh('hem',v,[x[::-1] for x in f],rib,parent=s.root)
        # 깃
        cz=-1.02;v,f=lathe([(.74,cz-.14),(.84,cz-.04),(.88,cz+.06),(.86,cz+.15),(.79,cz+.19),(.72,cz+.14),(.68,cz+.0),(.66,cz-.12)],160,lambda v:np.c_[v[:,0],v[:,1]*.88+.1,v[:,2]-.17*ss(.0,-.9,v[:,1])+.03*noise(v,5,2)]);s.col=add_mesh('collar',v,[x[::-1] for x in f],s.jm,parent=s.root)
        # 지퍼
        me=mat('지퍼',(.55,.30,.08),.28,metal=1);vm=mat('조끼',(.47,.34,.185),.85,sheen=.4,bump=[('noise',90,.4,.01),('noise',6,.35,.05)])
        def vest(v): a=np.arctan2(v[:,1],v[:,0]);f_=np.exp(-((np.abs(a+np.pi/2)*1.2-.02)/.05)**2);k=1-.0*f_;v=v.copy();v[:,0]*=k;v[:,1]=v[:,1]*.86*k+.1-.018*(np.abs(v[:,0]-.05)<.045)*(v[:,1]<0);fr_=(v[:,1]<0);vn=ss(.05,-.05,(-1.86+1.55*np.abs(v[:,0]))-v[:,2]);v[:,1]+=.34*vn*fr_;v[:,2]+=.02*noise(v,3,3)-.16*ss(.34,.12,np.abs(np.abs(v[:,0])-.16)+.0)*ss(-3.1,-3.5,v[:,2])*fr_;return v
        zz=np.linspace(-1.05,zb-.02,60);R_=np.array([float(prof(np.array([z]))[0]) for z in zz])-.105;vv,vf=lathe(np.c_[R_,zz],200,vest);s.vv=vv;s.ve=add_mesh('vest',vv,[x[::-1] for x in vf],vm,parent=s.root);bm=mat('단추',(.10,.05,.02),.25,coat=.8)
        for z in np.linspace(-2.02,-3.28,4): y=float(np.interp(-z,-zz,(-(R_)*.86+.1)));dv,df=mesh_sdf(lambda P:smax(ell(P,(0,0,0),(.062,.030,.062)),-np.minimum.reduce([ell(P,(a,-.03,b),(.010,.03,.010)) for a in (-.018,.018) for b in (-.018,.018)]),.004),(-.09,-.05,-.09),(.09,.05,.09),.007);add_mesh('btn',dv+np.array([.0,y-.02,z]),df,bm,parent=s.root)
        cv_,cf_=mesh_sdf(lambda P:ell(P,(0,-.20,-1.42),(.50,.56,.62)),(-.6,-.9,-2.2),(.6,.5,-.7),.035);add_mesh('chest',cv_,cf_,mat('가슴',(.70,.60,.47),.8),parent=s.root);s.cf=Fur('cfur',cv_,cf_,int(30000*q),lambda P:.20+0*P[:,0],lambda P:np.clip(WH*(1.10+.10*noise(P,4,6))[:,None],0,.99),lambda P:np.array([0,-.25,-1.])+.25*P*np.array([1,0,0]),s.root,mask=lambda P:1.*(P[:,1]<-.1),rad=.0045/q**.5,seed=71,lie=.7)
        for sd in (-1,1):
            zz2=np.linspace(-1.12,zb+.04,70);uu=(zt-zz2)/(zt-zb);gp=.10+.34*uu**.8+.0;Rz=np.array([float(prof(np.array([z]))[0]) for z in zz2])+.02;an=1.5*np.pi+sd*gp/Rz;c=np.c_[np.cos(an)*Rz,np.sin(an)*Rz*.84+.085,zz2];v,f=tube(c,np.full(70,.017),8);add_mesh('zip',v,f,me,parent=s.root)
        # 팔
        s.arms=[];s.rib=rib
        for sd in (-1,1):
            v,f=s.armv(sd,np.array([sd*1.78,-.25,-3.15]));a=add_mesh('arm',v,f,s.jm,parent=s.root);cv,cf=s.cuffv(sd,s._w);cu=add_mesh('cuff',cv,cf,rib,parent=s.root);h=empty('hand',(0,0,0),s.root);PS=1.36
            pw=lambda P,sd=sd:PS*pw0(P/PS,sd)
            pw0=lambda P,sd:smin(smin(ell(P,(0,0,-.17),(.215,.155,.22)),np.minimum.reduce([ell(P,(x,-.02,-.36+abs(x)*.22),(.078,.10,.115)) for x in (-.155,-.052,.052,.155)]),.055),ell(P,(-sd*.20,-.05,-.13),(.075,.085,.13),(0,sd*.55,0)),.05)
            v2,f2=mesh_sdf(pw,(-.5,-.38,-.74),(.5,.38,.2),.022);pc0=lambda P:(lambda k:OR*1.05+(WH-OR*1.05)*k[:,None])(ss(-.38,-.47,P[:,2]))*(1-.93*(ss(.25,.6,np.sin(P[:,2]*30+2*noise(P,4,2)))*ss(-.20,-.10,P[:,2])*ss(-.02,.05,np.abs(P[:,0])))[:,None])
            pc=lambda P:pc0(P/PS);pad=lambda P:pad0(P/PS);pad0=lambda P:np.maximum(ss(.10,.075,np.hypot(P[:,0]/1.15,P[:,2]+.17))*(P[:,1]>.09),np.maximum.reduce([ss(.05,.035,np.hypot(P[:,0]-x,P[:,2]+.36-abs(x)*.22))*(P[:,1]>.03) for x in (-.155,-.052,.052,.155)]))
            add_mesh('paw',v2,f2,mat('발바닥',rough=.55,attr='Col',spec=.3,sss=.1),col=pc(v2)*(1-pad(v2))[:,None]*.6+np.array([.20,.085,.065])*pad(v2)[:,None],parent=h);fr=Fur('pfur',v2,f2,int(20000*q),lambda P:.055+0*P[:,0],pc,lambda P:np.array([0,0,-1.])+0*P,h,mask=lambda P:1-pad(P),rad=.0042/q**.5,seed=20+sd,lie=.75);s.arms.append((a,cu,h,fr,sd))
        # 다리·발
        s.legs=[]
        def legc(P): zr=P[:,2];P=np.c_[P[:,0],P[:,1],legz(P[:,2])];n1=noise(P,3,31);k=ss(.0,.25,np.sin(zr*14+1.1*n1-3.4*np.abs(P[:,0]))-.55+.25*n1+.75*ss(.45,1.1,np.abs(P[:,0]))-.9*ss(.42,.22,np.abs(P[:,0])))*ss(-4.95,-4.75,P[:,2]);b=OR+(WH-OR)*np.maximum(ss(-4.80,-5.0,P[:,2]),ss(.30+.16*ss(-4.3,-3.7,P[:,2]),.12,np.abs(P[:,0]))*ss(-4.75,-4.2,P[:,2])*.9)[:,None];return b+(BK-b)*k[:,None]
        for sd in (-1,1):
            g=lambda P,sd=sd:smin(smin(ell(P,(sd*.60,.1,-4.05),(.58,.56,1.0)),ell(P,(sd*.66,-.14,-5.03),(.46,.62,.23)),.25),np.minimum.reduce([ell(P,(sd*.66+x,-.62+.25*abs(x),-5.05),(.14,.20,.175)) for x in (-.31,-.105,.105,.31)]),.05);cut=lambda P,g=g,sd=sd:(lambda Q:smax(smax(g(Q),-(Q[:,2]+5.20),.03),Q[:,2]+3.35,.02))((lambda k:np.c_[sd*.60+(P[:,0]-sd*(.60+.05*ss(-4.6,-5.9,P[:,2])))*k,.1+(P[:,1]-.1)*k,legz(P[:,2])])(1.02+.17*np.exp(-((P[:,2]+5.55)/.42)**2)+.05*np.exp(-((P[:,2]+4.75)/.3)**2)))
            v2,f2=mesh_sdf(cut,(-1.45,-1.0,-6.55),(1.45,.85,-3.25),.038);lp=empty('lp',(0,0,0),s.root);add_mesh('leg',v2,f2,mat('다리',rough=.7,attr='Col',spec=.2),col=legc(v2)*.55,parent=lp);fr=Fur('lfur',v2,f2,int(60000*q),lambda P:.13-.06*ss(-6.0,-6.2,P[:,2]),legc,lambda P:np.array([0,.0,-1.])+.3*P*np.array([1,1,0]),lp,mask=lambda P:ss(-FT,-FT+.03,P[:,2]),rad=.0045/q**.5,seed=30+sd);s.legs.append((lp,fr))
        # 꼬리
        s.tn=60;v,f=tube(s.tailc(0,0),s.tailr(),20);s.tl=add_mesh('tail',v,f,mat('꼬리',(.25,.09,.02),.8),parent=s.root);tr=np.array([(a,b,c) for a,b,c,d in f[:-2]]+[(a,c,d) for a,b,c,d in f[:-2]]);tc=lambda P:s.tcol(P);s.tv0=v
        ti=np.repeat(np.arange(60),20);s.tcolv=ti/59.
        from scipy.spatial import cKDTree
        kd=cKDTree(v);s.tf=Fur('tfur',v,tr,int(26000*q),lambda P:.13+0*P[:,0],lambda P:(lambda u:np.where(((np.sin(u*34)>.25)|(u>.90))[:,None],BK,OR+(WH-OR)*.0))(s.tcolv[kd.query(P)[1]]),lambda P:(lambda u:np.gradient(s.tailc(0,0),axis=0)[np.minimum(59,(u*59).astype(int))])(s.tcolv[kd.query(P)[1]]),s.root,rad=.0045/q**.5,seed=44);s.ti=kd.query(s.tf.P)[1]
    def tcol(s,P): return OR+0*P
    def tailr(s): u=np.linspace(0,1,60);return .15*(1-.22*u)*np.sqrt(np.clip(1-((u-.95)/.055)**2*(u>.95),.02,1))
    def tailc(s,sw,T): b=bez([(.45,.75,-3.85),(1.2,1.25,-4.85),(2.25+.25*sw,.75,-4.75+.1*abs(sw)),(2.15+.5*sw,.45,-3.65)],60);u=np.linspace(0,1,60)[:,None];return b+np.array([.10,0,.05])*np.sin(u*6-T*4)*u*abs(sw)
    def armv(s,sd,hand,bend=1.):
        sh=np.array([sd*1.0,.08,-1.66]);d=hand-sh;L=np.linalg.norm(d);l=1.95;el=sh+d*.5+(lambda n:n/np.linalg.norm(n))(np.cross(d,np.array([0,1.,0]))*(-sd)*.30+np.array([sd*.42,.45,-.45]))*math.sqrt(max(.02,(l/2)**2*1.25-(L/2)**2))*bend if L<l*1.1 else sh+d*.5
        if hand[2]<-2.95 and abs(hand[0])>1.15: el=sh+d*.52+np.array([sd*.24,.10,.0])
        n=110;c=bez([sh-np.array([sd*.36,0,.02]),sh+(el-sh)*.95,el+(hand-el)*.10,hand],n);u=np.linspace(0,1,n);nb=5.;fr=u*nb-np.floor(np.minimum(u*nb,nb-1e-6));pf=np.sin(np.pi*fr)**.42*(.35+.65*ss(.05,.26,u));base=.45-.14*u-.13*ss(.24,0,u);seg=44;a=np.linspace(0,2*np.pi,seg,endpoint=False);R=(base+.075*pf-.03)[:,None]*np.ones(seg);R=R+(.017*np.sin(a*7+u[:,None]*19)+.011*np.sin(a*13-u[:,None]*31+1))*pf[:,None];R*=np.clip(np.sqrt(np.clip(1-(1-u/.10)**2*(u<.10),0,1))+.12,0,1)[:,None];v,f=tube(c,R,seg);t=c[-1]-c[-6];s._w=(c[-1],t/np.linalg.norm(t));return v,f
    def cuffv(s,sd,w):
        p,t=w;c=p+t*np.linspace(-.07,.17,14)[:,None];a=np.linspace(0,2*np.pi,72,endpoint=False);R=np.interp(np.linspace(0,1,14),[0,.15,.85,1],[.24,.285,.255,.20])[:,None]*(1+.035*np.sin(a*18));return tube(c,R,72)
    def fxmake(s):
        wa=mat('물',(.80,.92,1),.03,trans=1,coat=.5);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.72,.02,.015),.3,coat=.6)
        drop=lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10);dv=mesh_sdf(drop,(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011)
        def vein(P): d=1e9*np.ones(len(P));
        s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.root) for _ in range(6)],'heart':[add_mesh('hrt',*hv,re,parent=s.root) for _ in range(6)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.030*np.sin(np.linspace(.35,2.8,16)),12))
        V=np.concatenate([v for v,_ in vs]);F=[tuple(i+k*len(vs[0][0]) for i in f) for k,(_,f_) in enumerate(vs) for f in f_];s.fxo['vein']=[add_mesh('vein',V,F,an,parent=s.root)]
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for k,par,x,y,z,sc,rz in fx:
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.root;x,y,z,sc=(x*1.12,y-.36,z-.04,sc*1.5) if k=='tear' and abs(x)<.6 else (.98,-1.42,1.02,sc*1.5) if k=='vein' else (x,y,z,sc);o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    HM=dict(z=([-3.1,-2.5,-2.0,-1.5,-1.0,-.54,.33,1.0],[-4.05,-2.85,-2.35,-1.62,-.94,-.58,.05,.55]),head=.80)
    def hmap(s,p):
        x,y,z=p;z2=float(np.interp(z,*s.HM['z']));low=float(ss(-1.7,-2.4,z));out=float(ss(.65,1.2,abs(x)));hd=float(ss(-1.5,-1.0,z));x2=x*(1.05+.20*out*low);y2=y*(1+(s.HM['head']-1)*hd)-.44*(1-hd)*(1-out*low);return np.array([x2,y2+.12*out*low,z2-.46*out*low])
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.0,smile=.8,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0))),**q}
        k=1+q['sq'];s.root.location=(q['x'],0,q['z']-5.20+FT*SC*k);s.root.scale=(SC/math.sqrt(k),SC/math.sqrt(k),SC*k);s.root.rotation_euler=(0,q['lean'],q['twist'])
        for (lp,fr),(rx,lz) in zip(s.legs,q['leg']): M=Matrix.Translation((0,.1,-3.6+lz))@Matrix.Rotation(rx,4,'X')@Matrix.Translation((0,-.1,3.6));lp.matrix_basis=M
        s.fxpose(q['fx']);s.neck.location=(q['hx'],.05,-1.14+q['hz']);s.neck.rotation_euler=(q['pitch'],q['roll'],q['yaw']);s.jaw.rotation_euler=(JC+q['jaw']*.56,0,0)
        setv(s.head,face(s.hv,q,s.hw));[setattr(o_,'scale',(1,1,max(.02,float(ss(.10,.28,q['jaw']))))) for o_ in s.tee]
        bpy.context.view_layer.update()
        for i,(e,gz,ir,lu,ll,sd,lf) in enumerate(s.eyes):
            u_=max(q['lu'][i],-.85);l_=q['ll'][i]+.25*(1-float(ss(-.2,.5,q['ll'][i])));t=sd*q['tilt'][i];th,ph=eyekit.aim(e,s.hd,np.array([0,EY[1],EY[2]]),q['gx'],q['gz'],q.get('look'),q.get('lookw',1.));u_=eyekit.follow(u_,ph);up=s.lidv(1,u_,q['cu'][i],-t);lo=s.lidv(-1,l_,q['cu'][i]*.75,0);setv(lu,up);setv(ll,lo);ir.pose(max(.68,q['pup']),th,ph,up,lo,s._l);s.lidfurpose(lf[0],u_,q['cu'][i],-t);s.lidfurpose(lf[1],l_,q['cu'][i]*.75,0)
        for i,(e,fr,sd) in enumerate(s.ears): e.rotation_euler=(q['ear']*.5,sd*q['ear']*.55,0)
        b=1+.022*q['breath'];v=s.bv.copy();m=ss(-3.5,-2.8,v[:,2])*ss(-1.05,-1.6,v[:,2]);v[:,0]*=1+(b-1)*m;v[:,1]*=1+(b-1)*1.6*m;setv(s.bo,v)
        for i,(a,cu,h,fr,sd) in enumerate(s.arms):
            hd=q['hands'][i];hd=s.hmap(np.array([sd*1.22,-.42,-2.42]) if hd is None else np.array(hd,float));v,_=s.armv(sd,hd);setv(a,v);c,_=s.cuffv(sd,s._w);setv(cu,c);p,t=s._w;z=-Vector(t);y=Vector((0,1,0));x=y.cross(z).normalized();y=z.cross(x);tn=math.pi*float(ss(.15,.65,t[2]))*(-sd);M=Matrix((x,y,z)).transposed()@Matrix.Rotation(tn,3,'Z')@Euler(q['hrot'][i]).to_matrix();h.matrix_basis=Matrix.Translation(Vector(p+t*.10))@M.to_4x4()
        tc=s.tailc(q['tail'],T);v,_=tube(tc,s.tailr(),20);setv(s.tl,v);bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world)
        w=s.fw;a=(JC+q['jaw']*.56)
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A)
        for e,fr,sd in s.ears: fr.update(None,None,W(e),**A)
        for a_,cu,h,fr,sd in s.arms: fr.update(None,None,W(h),**{**A,'wind':.0})
        for lp,fr in s.legs: fr.update(None,None,W(lp),**A)
        s.cf.update(None,None,W(s.root),**A)
        s.tf.update(s.tf.P+(v-s.tv0)[s.ti],None,W(s.root),**A)

Char=Tiger
