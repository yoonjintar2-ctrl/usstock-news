"""눈 묶음(호랑이·까치 공용): 오목한 홍채 + 둥근 반짝임 하나 + 음영 든 흰자 + 젖은 눈꺼풀 선 + 두 눈이 한 점을 보는 시선"""
from zoo import *
import act
NP,NR=96,34
def spark_mat():
    """눈동자 위 둥글고 부드러운 반짝임 하나(조명 모양과 상관없음)"""
    m=bpy.data.materials.get('반짝임')
    if m: return m
    m=bpy.data.materials.new('반짝임');m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');t=n.nodes.new('ShaderNodeBsdfTransparent');g=n.nodes.new('ShaderNodeEmission');g.inputs[0].default_value=(1,.96,.90,1);g.inputs[1].default_value=1.7
    a=n.nodes.new('ShaderNodeAttribute');a.attribute_name='Col';x=n.nodes.new('ShaderNodeMixShader');n.links.new(a.outputs['Fac'],x.inputs[0]);n.links.new(t.outputs[0],x.inputs[1]);n.links.new(g.outputs[0],x.inputs[2]);n.links.new(x.outputs[0],o.inputs['Surface']);return m
def _fan(nr): return [(i*NP+j,(i+1)*NP+j,(i+1)*NP+(j+1)%NP,i*NP+(j+1)%NP) for i in range(nr-1) for j in range(NP)]
def follow(u,ph): return u-.55*float(np.clip(ph,-.35,.40))*(1-float(ss(.3,.8,u)))      # 위를 보면 윗눈꺼풀이 따라 올라가고 아래를 보면 내려온다
def ramp(m):
    """예전 홍채 재질의 색띠를 그대로 읽어 온다 → (색, 눈동자 비율)"""
    e=[n for n in m.node_tree.nodes if n.type=='VALTORGB'][0].color_ramp.elements;p=np.array([x.position for x in e]);c=np.array([tuple(x.color)[:3] for x in e]);k=int(np.flatnonzero(c[:,0]<.005)[-1]);return dict(p=p,c=c),float((p[k]+p[k+1])/2)
def _col(o,c): o.data.color_attributes['Col'].data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel())
class Eye:
    def __init__(s,gz,e,sd,ER,TH,pe,iris,white,wet):
        """TH 홍채 반각, pe 눈동자/홍채 비율, iris (안쪽,가운데,테두리) 색"""
        s.gz,s.ER,s.TH,s.pe,s.sd=gz,ER,TH,pe,sd;ph=np.linspace(0,2*np.pi,NP,endpoint=False);s.cp,s.sp=np.cos(ph),np.sin(ph);r=np.random.default_rng(8)
        s.u=np.linspace(0,1,NR);U=np.repeat(s.u,NP);PH=np.tile(ph,NR);k=(U-pe)/(1-pe);fib=sum(a*np.sin(PH*f+r.uniform(0,6.28)+k*b) for f,a,b in ((9,.25,1.5),(17,.30,-2),(31,.30,2.5),(47,.22,-1)));a,b,c=(np.array(x) for x in iris) if not isinstance(iris,dict) else (0,0,0)
        C=a+(b-a)*ss(.0,.45,k)[:,None] if not isinstance(iris,dict) else np.stack([np.interp(U,iris['p'],iris['c'][:,j]) for j in range(3)],1);C=C*(1+(.26 if isinstance(iris,dict) else .42)*fib*ss(-.05,.25,k)*ss(1.05,.7,k))[:,None];C=C*(1+(.35 if isinstance(iris,dict) else .85)*ss(.1,-.95,np.sin(PH))*ss(.05,.4,k)*ss(1.,.7,k))[:,None];C=C+(c-C)*ss(.72,1.,k)[:,None] if not isinstance(iris,dict) else C;C=C+(np.array([.003]*3)-C)*ss(.03,-.03,k)[:,None];s.ci=np.clip(C,.002,.9)
        s.iris=add_mesh('iris',np.zeros((NR*NP,3))+1e-3*r.normal(size=(NR*NP,3)),_fan(NR),mat('홍채',rough=.5,attr='Col',spec=.15),col=s.ci,parent=gz)
        s.tb=np.linspace(0,1,44)**1.25;s.cw=np.array(white);s.ball=add_mesh('ball',1e-3*r.normal(size=(44*NP,3)),_fan(44),mat('흰자',rough=.32,attr='Col',spec=.35,sss=.12),col=np.tile(s.cw,(44*NP,1)),parent=gz)
        a=np.linspace(0,2*np.pi,24,endpoint=False);rr=np.linspace(0,1,8);s.kx=(rr[:,None]*np.cos(a)).ravel();s.kz=(rr[:,None]*np.sin(a)).ravel();k=np.repeat(ss(1.,.62,rr),24);f=[(i*24+j,(i+1)*24+j,(i+1)*24+(j+1)%24,i*24+(j+1)%24) for i in range(7) for j in range(24)]
        s.sk=add_mesh('spark',1e-3*r.normal(size=(192,3)),f,spark_mat(),col=np.tile(k[:,None],(1,3)),parent=e);s.sk.visible_diffuse=s.sk.visible_shadow=s.sk.visible_glossy=False;s.e=e
        s.wn=36;v,f=tube(np.c_[np.linspace(-1,1,s.wn),0*np.linspace(0,1,s.wn),0*np.linspace(0,1,s.wn)],np.full(s.wn,.01),8);s.wet=add_mesh('wet',v,f,mat('눈물선',wet,.05,coat=1,sss=.15),parent=e)
    def ring(s,t,R): return np.stack([(R*np.sin(t))[:,None]*s.cp,-(R*np.cos(t))[:,None]*np.ones(NP),(R*np.sin(t))[:,None]*s.sp],-1).reshape(-1,3)
    def pose(s,pup,th,ph,up,lo,shape):
        """th 좌우·ph 위아래(라디안). up/lo 눈꺼풀 점, shape (nu,nv)"""
        ER=s.ER;H=s.TH*(1-(1-pup)*.45);pe=s.pe*pup**.6;u=np.where(s.u<s.pe,s.u/s.pe*pe,pe+(s.u-s.pe)/(1-s.pe)*(1-pe));s.gz.rotation_euler=(-ph,0,th)
        rho=ER*.998*np.sin(H)*u;y=-(ER*np.cos(H)-ER*.075*(1-u*u));vi=np.stack([rho[:,None]*s.cp,y[:,None]*np.ones(NP),rho[:,None]*s.sp],-1).reshape(-1,3);setv(s.iris,vi)
        tb=H+(np.pi-1e-3-H)*s.tb;vb=s.ring(tb,ER*np.ones(44));setv(s.ball,vb)
        nu,nv=shape;eu,el=(x.reshape(2,nu,nv,3)[1][:,-1] for x in (up,lo));R=np.array(Euler((-ph,0,th)).to_matrix());lon=lambda p:np.arctan2(p[:,0],-p[:,1]);lat=lambda p:np.arcsin(np.clip(p[:,2]/(np.linalg.norm(p,axis=1)+1e-9),-1,1))
        R0=np.array(Euler((-ph,0,th)).to_matrix());g=R0@np.array([0,-1.,0]);M=np.array(s.e.matrix_world)[:3,:3];o=np.linalg.inv(M)@np.array([-.62,0,.78]);o-=g*(o@g);o/=np.linalg.norm(o);b=np.cross(g,o);c0=g*np.cos(H*.52)+o*np.sin(H*.52);w_=H*.21;lt=math.asin(float(np.clip(c0[2],-1,1)));lm=float(np.interp(math.atan2(c0[0],-c0[1]),lon(eu),lat(eu)))-w_*1.25;lt=min(lt,lm);an=math.atan2(c0[0],-c0[1]);c0=np.array([math.cos(lt)*math.sin(an),-math.cos(lt)*math.cos(an),math.sin(lt)]);b=np.cross(g,c0);b/=np.linalg.norm(b)+1e-9;t2=np.cross(b,c0)
        p=c0+(b*s.kx[:,None]+t2*s.kz[:,None])*w_;setv(s.sk,p/np.linalg.norm(p,axis=1)[:,None]*ER*1.012)
        def sh(v): # 눈꺼풀이 드리우는 부드러운 그늘
            p=v@R.T;lo_,la=lon(p),lat(p);du=np.interp(lo_,lon(eu),lat(eu))-la;dl=la-np.interp(lo_,lon(el),lat(el));return ((1-.58*np.exp(-np.clip(du,0,3)/.15))*(1-.28*np.exp(-np.clip(dl,0,3)/.10))*(1-.35*ss(.75,1.35,np.abs(lo_))))[:,None]
        t=np.repeat(tb,NP);w=s.cw*(1-.55*np.exp(-((t-H)/.045)**2))[:,None];w=w+(w*np.array([.86,.70,.64])-w)*ss(H+.15,1.45,t)[:,None];_col(s.ball,w*sh(vb));_col(s.iris,s.ci*(.35+.65*sh(vi)))
        x=np.linspace(.06,.94,s.wn)*(nu-1);c=np.stack([np.interp(x,np.arange(nu),el[:,k]) for k in range(3)],1);c[:,2]+=.004;c*=1.006;setv(s.wet,tube(c,ER*.034*np.sin(np.linspace(.15,np.pi-.15,s.wn))**.5,8)[0])
def edge_color(nu,nv,base,edge,inner): # 눈꺼풀: 가장자리로 갈수록 짙은 눈매, 안쪽은 살색
    w=np.tile(np.linspace(0,1,nv),nu);o=np.array(base)+(np.array(edge)-np.array(base))*ss(.70,.93,w)[:,None];return np.r_[o,np.tile(inner,(nu*nv,1))]
def aim(e,hd,eyes_mid,gx,gz,look,w,lim=(.62,.50)):
    """두 눈이 같은 점을 본다. look 세계 좌표 점(없으면 머리 앞 gx,gz 쪽 먼 점)"""
    I=np.linalg.inv(np.array(e.matrix_world));H=np.array(hd.matrix_world);d=np.array([math.sin(gx)*math.cos(gz),-math.cos(gx)*math.cos(gz),math.sin(gz)])*7;p=H@np.r_[eyes_mid+d,1]
    def ang(p): q=I@p;return math.atan2(q[0],-q[1]),math.atan2(q[2],math.hypot(q[0],q[1]))
    a=ang(p)
    if look is not None and w>0: b=ang(np.r_[look,1]);a=tuple(x+(y-x)*w for x,y in zip(a,b))
    return tuple(x/(1+abs(x/l)**6)**(1/6) for x,l in zip(a,lim))
def flat(v,k,a=.47,b=.38,w=.13):
    """감은 눈두덩 납작하게: 공 모양 점을 k 만큼 얼굴 쪽으로 눌러 얕은 언덕으로 만든다"""
    if k<=0: return v
    o=v.copy();r=np.linalg.norm(v,axis=1);o[:,1]=v[:,1]+(-a*r+b*v[:,1]-v[:,1])*k;o[:,0]*=1+w*k;return o
def flatn(v,k,b=.38): n=v*np.array([1,1/(1-k*(1-b)),1]);return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
# ---------- 연기: 시선·머리 방향·깜빡임·뒤따름 (film.py 가 부른다)
SC=4.225
def eyesof(g): e=[x[0] for x in g.g.eyes];return sum((np.array(x.matrix_world.translation) for x in e),np.zeros(3))/len(e)
def natural_blink(T,seed):
    """불규칙하게 1.4~3.4초마다. 감을 때 빠르고 뜰 때 느리다. 시간만으로 정해져 어느 컴퓨터가 어느 장을 맡아도 같다"""
    r=np.random.default_rng(seed);t=r.uniform(.5,1.5);v=0.
    while t<T+.2: v=max(v,act.e(t-.09,t,T)*(1-act.e(t+.04,t+.20,T)));t+=.30 if r.random()<.15 else r.uniform(1.4,3.4)
    return act.e(.25,.6,v)
SOLO=dict(phone=0,phonelaugh=0,text=0,think=0,suspect=0,listen=0,look=0,dizzy=0,nervous=.3,shy=0,shytalk=.6,sigh=0,doze=0,relief=.4,whisper=.3,gossip=.3)      # 혼자일 때 카메라를 보는 정도
PAIR=dict(phone=.35,phonelaugh=.2,text=0,think=0,doze=0,dizzy=0,look=0,sulk=0,cry=.4,laugh=.5,nervous=.65,sigh=.45,relief=.4,shy=.5,shytalk=.7)                   # 둘일 때 상대를 보는 정도
def direct(g,cs,q,qd,a,t,k):
    """시선·머리 방향·깜빡임·귀 꼬리 뒤따름을 동작 위에 얹는다"""
    p0=q.get('pitch',0);c=g.spec;mode=c.get('look') or ('partner' if len(cs)>1 else 'camera');cam=np.array(bpy.context.scene.camera.location)
    if mode=='partner' and len(cs)>1:
        p=[x for x in cs if x is not g][0];P=eyesof(p);tg=P+np.array([0,-.50*SC,0]);w=c.get('lookw',PAIR.get(a,1.))       # 옆에 나란히 서 있으니 상대 얼굴 조금 앞을 본다(옆얼굴이 되지 않게)
        gl=act.e(2.1,2.25,t%4.6)*(1-act.e(2.9,3.05,t%4.6)) if a in('talk','happy','explain','gossip','flutter') else 0;tg=tg+(cam-tg)*.75*gl
        E=eyesof(g);d=tg-E;face_=math.radians(c.get('turn',0))+(-.46 if c['c']=='magpie' else 0)+q.get('twist',0)+q.get('yaw',0);da=math.atan2(d[0],-d[1])-face_;s_=w*act.e(0,.3,t);q['yaw']=q.get('yaw',0)+float(np.clip(.50*da,-.42,.42))*s_;q['pitch']=q.get('pitch',0)-float(np.clip(.40*math.atan2(d[2],math.hypot(d[0],d[1])),-.22,.22))*s_
    elif mode in('partner','camera'): tg=cam;w=c.get('lookw',SOLO.get(a,.85))
    else: tg=None;w=0
    if a=='text' and 'phone' in g.PR.o: tg=np.array(g.PR.o['phone'].matrix_world.translation);w=act.e(.15,.5,t)*.9
    q['look']=tg;q['lookw']=w;b=natural_blink(t,(k+1)*97+cs.index(g)*13);q['lu']=tuple(x+(1-x)*b for x in q['lu'])
    q['ear']=q.get('ear',0)*.4+qd.get('ear',0)*.6+float(np.clip(1.8*(p0-qd.get('pitch',0)),-.28,.28));q['tail']=qd.get('tail',0)
    return q

def smileline(g,q,skip=()):
    """새 얼굴(cute)을 안 쓰는 종(호랑이·까치): 감고 웃을 때 굵은 ∩ 선을 얹는다"""
    from zoo import tube,add_mesh,setv,mat,ss
    if not hasattr(g,'smln'):
        import sys;m=mat('웃는선',getattr(sys.modules.get(type(g).__module__),'SMILE',(.012,.008,.006)),.6,spec=.2);g.smln=[]
        for x in g.eyes: o=add_mesh('smline',*tube(np.stack([np.linspace(-.1,.1,g._l[0]),0*np.linspace(0,1,g._l[0]),0*np.linspace(0,1,g._l[0])],1),np.full(g._l[0],.001),8),m,parent=x[0]);g.smln.append(o)
    nu,nv=g._l
    for i,x in enumerate(g.eyes):
        lu,cu=(q[k][i] if isinstance(q.get(k),(tuple,list)) else q.get(k,d) for k,d in (('lu',-.3),('cu',0)));z=float(ss(.70,1.,lu)*ss(.45,.85,cu));o=g.smln[i];o.hide_render=z<.02
        if z<.02: continue
        v=np.empty(len(x[3].data.vertices)*3,'f');x[3].data.vertices.foreach_get('co',v);E=v.reshape(2,nu,nv,3)[0][:,-1];R=np.linalg.norm(E,axis=1).max();t=np.linspace(0,1,nu);k=np.clip(np.interp(np.linspace(.07,.93,nu),t,np.arange(nu)),0,nu-1);E=np.stack([np.interp(k,np.arange(nu),E[:,j]) for j in range(3)],1);E[:,1]-=.050*R
        setv(o,tube(E,.095*R*z*np.sin(np.linspace(.12,3.02,nu))**.5+.0005,8)[0])
