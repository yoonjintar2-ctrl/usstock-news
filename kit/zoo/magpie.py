"""까치 — 수다스러운 할머니. 온몸이 한 덩어리(머리→목→배)라 뼈대 가중치로 휘고, 날개·꼬리는 깃털 한 장씩"""
from zoo import *
import cv2,eyekit
FLT=(.24,.30,.10)                                     # 감은 눈두덩을 누르는 정도(앞면 깊이, 볼록함, 옆 넓힘)
SMILE=(.62,.56,.50)                                   # 눈웃음 선 색: 검은 얼굴이라 밝은 선
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
BKC=np.array([.0115,.0155,.028]);WHC=np.array([.90,.79,.62]);BLU=np.array([.0055,.0145,.029])
APRON=False;WG=BKC*1.15;VEST=True                                # 어깨 깃 색(예전엔 흰색) · 조끼 입음
FT=5.20;BASE=-.46                                   # 발바닥 깊이 · 기본 몸 방향(기준 그림처럼 비스듬히)
EY=(.53,-.755,.235);ER=.250;EROT=.42;NK=np.array([0,.05,-1.0]);PV=np.array([0,-.82,-.10])
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
# ---------- 몸 전체 조각 (머리 원점 = 세계 0)
def core(P):
    Q=np.c_[np.abs(P[:,0]),P[:,1:]]
    d=smin(ell(Q,(0,.04,.10),(1.15,.95,1.00)),ell(Q,(0,-.0,-.36),(1.15,.95,.72)),.30)
    d=smin(d,ell(Q,(0,.05,-1.25),(1.10,1.00,.92)),.40);d=smin(d,ell(Q,(0,.04,-2.78),(1.36,1.24,1.30)),.45);d=smin(d,ell(Q,(0,.02,-3.10),(1.10,1.08,1.12)),.25)
    d=smin(d,ell(Q,(.40,.04,-4.02),(.17,.20,.20)),.16);d=smin(d,ell(Q,(0,.85,-3.05),(.55,.50,.55)),.35);return d
def cav(P): return ell(P,(0,-.86,-.10),(.29,.34,.12))
def skinsdf(P):
    Q=np.c_[np.abs(P[:,0]),P[:,1:]];d=core(P);d=smin(d,ell(Q,(EY[0]+.01,EY[1]+.10,EY[2]),(.32,.27,.32)),.10);d=smin(d,ell(Q,(0,-.84,.08),(.23,.26,.20)),.14)
    d=smax(d,-ell(Q,(EY[0]+.03,EY[1]-.05,EY[2]),(.262,.262,.262)),.04);return smax(d,-cav(P),.03)
def surf(fn,o,dr,lo,hi,off=0.,it=26):
    """o 에서 dr 방향으로 나가 fn=off 가 되는 거리"""
    lo=np.full(len(o),float(lo));hi=np.full(len(o),float(hi))
    for _ in range(it): m=(lo+hi)/2;i=fn(o+dr*m[:,None])<off;lo=np.where(i,m,lo);hi=np.where(i,hi,m)
    return (lo+hi)/2
def hw(P): return ss(-1.40,-.45,P[:,2])               # 머리를 따라가는 정도
def face(P,q):
    o=P.copy();j=max(0,q['jaw']-.05)
    g=G(P,(0,-.92,-.55),(.42,.35,.24));o[:,1]+=g*.10*j;o[:,2]-=g*.10*j
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.44,-.84,-.10),(.17,.26,.15));o[:,2]+=g*.065*q['smile'];g=G(P,(sd*.62,-.62,-.24),(.26,.35,.20));o+=g[:,None]*np.array([sd*.035,-.04,.045])*max(0,q['smile'])
        g=G(P,(sd*.46,-.80,.56),(.28,.35,.12));o[:,2]+=g*.07*q['brow'][i];o[:,1]-=g*.05*abs(q['tilt'][i]);inn=np.clip((.46-sd*P[:,0])/.25,-1,1);o[:,2]+=g*inn*.08*q['tilt'][i]
        g=G(P,(sd*.68,-.52,-.36),(.36,.42,.30));o+=g[:,None]*np.array([sd*.15,-.09,0])*q['puff']
    return o
def furcol(P):
    x=np.abs(P[:,0]);n=noise(P,4,5);w=ss(-2.75,-2.95,P[:,2]+.04*n)*ss(.62,.46,P[:,1]+.10*n+.10*(P[:,2]+3.4));n2=noise(P,2.2,9)
    b=BKC*(1+.25*n2)[:,None]+np.array([0,.0012,.006])*ss(-.2,.6,n)[:,None];return b+(WHC-b)*w[:,None]
def furlen(P):
    x=np.abs(P[:,0]);z=P[:,2];L=.075+.045*ss(-.35,-.9,z)+.02*ss(-3,-3.5,z);L+=.10*ss(.95,1.15,z)*ss(-.3,.2,P[:,1]);L*=1-.55*ss(-.45,-.85,P[:,1])*ss(-.45,-.2,z);e=np.sqrt((x-EY[0])**2+(P[:,1]-EY[1])**2+(z-EY[2])**2);L*=1-.55*ss(.44,.30,e)
    L+=.10*G(P,(0,-.98,.27),(.24,.3,.10));return np.maximum(L,.028)
def furflow(P):
    F=P-np.array([0,-1.35,.05]);F/=np.linalg.norm(F,axis=1)[:,None];d=np.array([0,.12,-1.])+P*np.array([.15,.1,0]);w=ss(-.25,-.9,P[:,2])[:,None];F=F*(1-w)+d*w;f=np.clip(1.4*G(P,(0,-1.0,.28),(.25,.35,.13)),0,1)[:,None];return F*(1-f)+np.array([0,-1.,-.45])*f
# ---------- 깃털 한 장
def leaf(ns,nw):
    a=np.linspace(0,1,ns);c=np.linspace(-1,1,nw);w=np.clip(a/.22,0,1)**.5*np.sqrt(np.clip(1-(np.clip((a-.62)/.385,0,1))**2.4,0,1));A,C=np.meshgrid(a,c,indexing='ij');W=w[:,None]*np.ones(nw);return A.ravel(),C.ravel(),W.ravel(),[(i*nw+j,i*nw+j+1,(i+1)*nw+j+1,(i+1)*nw+j) for i in range(ns-1) for j in range(nw-1)]
def feathermat(name,iri=1.):
    m=mat(name,rough=.36,attr='Col',spec=.75,coat=.25);n=m.node_tree;N=n.nodes;L=n.links;b=N['Principled BSDF'];b.inputs['Coat Roughness'].default_value=.3
    at=N.new('ShaderNodeAttribute');at.attribute_name='fu';sp=N.new('ShaderNodeSeparateColor');L.new(at.outputs['Color'],sp.inputs[0])
    def mt(op,a,b_=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    ac=mt('ABSOLUTE',sp.outputs[1]);ph=mt('SUBTRACT',sp.outputs[0],mt('MULTIPLY',ac,.16));br=mt('SINE',mt('MULTIPLY',ph,520.));sh=mt('SMOOTH_MIN',mt('MULTIPLY',ac,14.),1.);h=mt('ADD',mt('MULTIPLY',br,.16),mt('MULTIPLY',sh,-1.))
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.006;L.new(h,bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.45;L.new(bp.outputs[0],lw.inputs['Normal']);cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(0,0,0,1);e[1].color=(.016*iri,.010*iri,.060*iri,1);x=e.new(.38);x.color=(.001*iri,.035*iri,.056*iri,1);y_=e.new(.70);y_.color=(.003*iri,.018*iri,.075*iri,1);L.new(lw.outputs['Facing'],cr.inputs[0])
    mx=N.new('ShaderNodeVectorMath');mx.operation='ADD';ca=[k for k in N if k.type=='ATTRIBUTE' and k.attribute_name=='Col'][0];L.new(ca.outputs['Color'],mx.inputs[0]);L.new(cr.outputs[0],mx.inputs[1])
    ba=N.new('ShaderNodeVectorMath');ba.operation='SCALE';L.new(mx.outputs[0],ba.inputs[0]);L.new(mt('ADD',.88,mt('MULTIPLY',br,.12)),ba.inputs['Scale']);L.new(ba.outputs[0],b.inputs['Base Color']);return m
def addfu(o,fu): a=o.data.color_attributes.new('fu','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[fu,np.ones(len(fu))].astype('f').ravel())
def down(*a,**k): f=Fur(*a,**k);f.h.materials[0]=hairmat(True);return f
class Spr:
    """끝이 늦게 따라오는 스프링 하나(깃털 끝)"""
    def __init__(s): s.x=np.zeros(3);s.v=np.zeros(3);s.l=None
    def step(s,p,dt,k=120.,c=9.,lim=.35):
        if s.l is None: s.l=(p.copy(),np.zeros(3))
        V=(p-s.l[0])/dt;A=np.clip((V-s.l[1])/dt,-70,70);s.l=(p.copy(),V);h=dt/6
        for _ in range(6): s.v+=(-A*.55-k*s.x-c*s.v)*h;s.x+=s.v*h
        n=np.linalg.norm(s.x);s.x*=min(n,lim)/(n+1e-9);return s.x
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.neck=empty('neck',tuple(NK),s.root);s.hd=empty('head',tuple(-NK),s.neck);s.q=q;s.def_=[]
        v,f=mesh_sdf(skinsdf,(-1.5,-1.45,-4.45),(1.5,1.6,1.3),.040 if q>.5 else .05);s.hv=v;s.w=hw(v)
        inn=np.exp(-np.clip(cav(v),0,1)/.02)*(v[:,1]<-.45);col=furcol(v)*.6;col=col+(np.array([.13,.014,.016])-col)*np.clip(inn*1.3,0,1)[:,None];s.body_=add_mesh('body',v,f,mat('피부',rough=.75,attr='Col',spec=.15),col=col,parent=s.root)
        s.vest(q);APRON and s.apron()
        def ms(P):
            Q=np.c_[np.abs(P[:,0]),P[:,1:]];a=np.arctan2(P[:,0],-(P[:,1]-.1));e=s.edge(a,P[:,2]) if VEST else -np.ones(len(P));bk=((P[:,1]+.70)>0)|(((P[:,0]/.45)**2+((P[:,2]+.06)/np.where(P[:,2]>-.06,.27,.20))**2)>1)
            return (cav(P)>.03)*(ell(Q,(EY[0]+.03,EY[1]-.05,EY[2]),(.255,)*3)>.012)*bk*(1-ss(.05,.12,e))*(1+.9*ss(-.4,-.8,P[:,1])*ss(-.8,-.5,P[:,2]))
        s.fur=down('down',v,f,int(300000*q),furlen,furcol,furflow,s.root,mask=ms,rad=.0040/q**.5,clump=.32,curl=.12,lie=lambda P:.80+.04*ss(-.5,-.9,P[:,1]));s.fw=hw(s.fur.P)
        s.beak();s.eyes_(q);s.hat();s.crown();s.wings(q);s.tailmake();s.legsmake();s.fxmake()
    # ---------- 꽃무늬 누빔 조끼
    def edge(s,a,z):
        x=np.abs(a);zn=-1.70+1.10*np.clip(x/1.12,0,1)**.95*(1-.0*x)+.12*ss(.9,1.7,x);zh=-3.30+.17*np.exp(-(x/.085)**2)+.05*ss(1.,3.,x);ar=(np.sqrt(((x-1.52)/.50)**2+((z+1.66)/.76)**2)-1)*.56;return np.minimum(np.minimum(zn-z,z-zh),ar)
    def vr(s,a,z,off): o=np.c_[0*a,0*a+.1,z];d=np.c_[np.sin(a),-np.cos(a),0*a];return surf(core,o,d,.2,2.2,off)
    def vp(s,a,z,r): return np.c_[np.sin(a)*r,.1-np.cos(a)*r,z]
    def pocket(s,a,z): x=np.abs(a)*1.2;return np.minimum.reduce([x-.36,.98-x,z+3.02,-2.48-z+.10*(x-.67)*0])
    def vest(s,q):
        res=.016 if q>.5 else .022;na=int(2*np.pi*1.25/res);nz=int(3.05/res);A=np.linspace(-np.pi,np.pi,na);Z=np.linspace(-3.40,-.35,nz);aa,zz=[k.ravel() for k in np.meshgrid(A,Z,indexing='ij')]
        # 표면 반지름은 성긴 격자에서 구해 보간
        from scipy.interpolate import RegularGridInterpolator as RG
        ca=np.linspace(-np.pi,np.pi,121);cz=np.linspace(-3.45,-.25,96);c1,c2=[k.ravel() for k in np.meshgrid(ca,cz,indexing='ij')];s.rv=RG((ca,cz),s.vr(c1,c2,.075).reshape(121,96),bounds_error=False,fill_value=None);r=s.rv(np.c_[aa,zz])
        e=s.edge(aa,zz);S_=aa*1.2;D=.40;u1=(S_+zz*.86)/D;u2=(S_-zz*.86)/D;pf=(np.abs(np.sin(np.pi*u1))*np.abs(np.sin(np.pi*u2)))**.45;pk=ss(-.005,.02,s.pocket(aa,zz));k=ss(.0,.10,e)*ss(.02,.10,np.abs(S_));P0=s.vp(aa,zz,r)
        r=r+.052*pf*k+.030*pk+.008*noise(P0,7,6)*k+.012*noise(P0,2.6,7)-.012*np.exp(-(S_/.018)**2);v=s.vp(aa,zz,r);keep=e>-.004;F=[];idx=keep.reshape(na,nz);ij=np.argwhere(idx[:-1,:-1]&idx[1:,:-1]&idx[:-1,1:]&idx[1:,1:]);i=ij[:,0]*nz+ij[:,1];f=np.c_[i,i+nz,i+nz+1,i+1];us,inv=np.unique(f,return_inverse=True);f=inv.reshape(f.shape);v=v[us]
        m=mat('조끼',rough=.78,sheen=.35,spec=.3,bump=[('noise',170,.30,.006),('noise',11,.25,.03)]);n=m.node_tree;tx=n.nodes.new('ShaderNodeTexImage');tx.image=s.flowers(D);tx.extension='EXTEND';n.links.new(tx.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
        o=add_mesh('vest',v,f,m,parent=s.root);uv=o.data.uv_layers.new(name='UVMap');vi=np.empty(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',vi);uu=np.c_[(aa[us]+np.pi)/(2*np.pi),(zz[us]+3.45)/3.2];uv.data.foreach_set('uv',uu[vi].astype('f').ravel());s.reg(o,v)
        # 안감
        s.pip=mat('파이핑',(.60,.155,.19),.7,sheen=.4,bump=[('noise',150,.3,.005)]);li=s.vp(aa,zz,s.rv(np.c_[aa,zz])-.05)[us];s.reg(add_mesh('lining',li,[x[::-1] for x in f],s.pip,parent=s.root),li)
        from skimage.measure import find_contours
        def pipe(c,rad,out=.0,seg=10): a_,z_=c[:,0],c[:,1];p=s.vp(a_,z_,s.rv(np.c_[a_,z_])+out);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];m_=max(8,int(t[-1]/.03));tt=np.linspace(0,t[-1],m_);p=np.stack([np.interp(tt,t,gaussian_filter1d(p[:,k],2,mode='nearest')) for k in range(3)],1);v_,f_=tube(p,np.full(m_,rad),seg);s.reg(add_mesh('pipe',v_,f_,s.pip,parent=s.root),v_)
        for c in find_contours(e.reshape(na,nz),.0):
            if len(c)>40: pipe(np.c_[np.interp(c[:,0],np.arange(na),A),np.interp(c[:,1],np.arange(nz),Z)],.040,.012)
        z_=np.linspace(-3.14,-1.66,60);pipe(np.c_[0*z_+.0,z_],.026,.012)
        for sd in (-1,1):
            x0,x1,z0,z1=.36,.98,-3.02,-2.48;w=np.array([(x0,z1),(x0,z0+.07),(x0+.02,z0+.02),(x0+.07,z0),(x1-.07,z0),(x1-.02,z0+.02),(x1,z0+.07),(x1,z1)]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))];tt=np.linspace(0,t[-1],80);c=np.c_[sd*np.interp(tt,t,w[:,0])/1.2,np.interp(tt,t,w[:,1])];pipe(c,.020,.062,8);xx=np.linspace(x0-.01,x1+.01,40);pipe(np.c_[sd*xx/1.2,0*xx+z1],.034,.062)
        bm=mat('단추',(.66,.17,.21),.28,coat=.6,sss=.1)
        bv,bf=mesh_sdf(lambda P:smax(ell(P,(0,0,0),(.082,.040,.082)),-ell(P,(0,-.060,0),(.052,.032,.052)),.012),(-.1,-.06,-.1),(.1,.06,.1),.0075)
        for z in (-1.84,-2.34,-2.84): a_=np.array([.105]);r_=float(s.rv(np.c_[a_,[z]])[0])+.055;c_,n_=math.cos(.105),math.sin(.105);p=np.c_[bv[:,0]*c_-bv[:,1]*n_,bv[:,0]*n_+bv[:,1]*c_,bv[:,2]]+s.vp(a_,np.array([z]),np.array([r_]));s.reg(add_mesh('btn',p,bf,bm,parent=s.root),p)
    def apron(s):
        """앞치마: 가슴받이+치마 한 장, 끈, 주머니"""
        import wardrobe;m=wardrobe.cloth('까치앞치마',(.74,.60,.40));t=wardrobe.cloth('까치앞치마끈',(.50,.10,.08));na,nz=170,130;A=np.linspace(-1.5,1.5,na);Z=np.linspace(-3.92,-1.72,nz);aa,zz=[k.ravel() for k in np.meshgrid(A,Z,indexing='ij')];wz=-2.42
        w=np.where(zz<wz,1.42-.55*ss(-3.35,-3.92,zz)**2,.44+.98*ss(wz+.16,wz-.0,zz)**3);u=np.clip(aa/1.5,-1,1);a2=u*w;rr=lambda a,z,o=0.:s.vr(a,z,.125-.055*ss(1.5,1.9,np.abs(a))+o)+.030*np.sin(a*10+1)*ss(wz,-3.8,z)
        for nm_,o,mm in (('apron',0.,m),('apronin',-.022,m)):
            v=s.vp(a2,zz,rr(a2,zz,o));i=np.arange((na-1)*nz).reshape(na-1,nz)[:,:-1].ravel();f=np.c_[i,i+nz,i+nz+1,i+1];ob=add_mesh(nm_,v,f if o==0 else f[:,::-1],mm,parent=s.root);at=ob.data.attributes.new('rp','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',v.astype('f').ravel());e_=ob.data.attributes.new('ed','FLOAT','POINT');e_.data.foreach_set('value',np.minimum.reduce([w-np.abs(a2),zz-Z[0]]).astype('f')-.05);s.reg(ob,v)
        def pipe(a,z,rad,out=.012): p=s.vp(a,z,rr(a,z,out));v,f=tube(p,np.full(len(p),rad),10);ob=add_mesh('apipe',v,f,t,parent=s.root);at=ob.data.attributes.new('ed','FLOAT','POINT');at.data.foreach_set('value',np.full(len(v),9.,'f'));s.reg(ob,v)
        g=v.reshape(na,nz,3);G2=a2.reshape(na,nz);k=np.r_[[G2[0,j] for j in range(nz)][::-1],G2[1:-1,0],[G2[-1,j] for j in range(nz)]];kz=np.r_[Z[::-1],np.full(na-2,Z[0]),Z];pipe(k,kz,.030);a=np.linspace(-np.pi,np.pi,120);pipe(a,0*a+wz,.042,.02);a=np.linspace(-.44,.44,30);pipe(a,0*a+Z[-1],.030)
        for sd in (-1,1): u=np.linspace(0,1,70);pipe(sd*(.40+(np.pi-.40)*u**1.25),Z[-1]+.92*np.sin(np.clip(u*1.9,0,np.pi/2)),.032,-.02)
        a=np.linspace(-.36,.36,40);x=np.r_[np.full(16,-.36),a,np.full(16,.36)];z=np.r_[np.linspace(-2.72,-3.20,16),np.full(40,-3.22)+.0*a,np.linspace(-3.20,-2.72,16)];pipe(x,z,.014,.010);pipe(a,0*a-2.72,.026,.012)
    def reg(s,o,v): s.def_.append((o,v,hw(v)*.42))
    def flowers(s,D):
        W,H=4096,1536;im=np.empty((H,W,3),'f');im[:]=(.74,.335,.345);r=np.random.default_rng(5);px=W/(2*np.pi*1.2);yy,xx=np.mgrid[0:H,0:W].astype('f');S_=(xx/W-.5)*2*np.pi*1.2;Z=yy/H*3.2-3.45
        im*=(1+.05*cv2.resize(r.normal(size=(24,64)).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC))[...,None]
        pal=[(.62,.085,.125),(.80,.72,.62),(.35,.45,.66),(.74,.20,.24),(.80,.50,.42)];pts=[];tr=0
        while len(pts)<900 and tr<60000:
            tr+=1;p=r.uniform((0,0),(W,H))
            if all((p[0]-q[0])**2+(p[1]-q[1])**2>50**2 for q in pts): pts.append(p)
        P=lambda x,y:(int(x*16),int(y*16))
        for x,y in pts:
            k=r.random();rot=r.uniform(0,6.28);R=r.uniform(13,21)
            for _ in range(r.integers(1,4)):                       # 줄기·잎
                a=r.uniform(0,6.28);l=r.uniform(24,38);x2,y2=x+math.cos(a)*l,y+math.sin(a)*l;g=(.17,.26,.12) if r.random()<.6 else (.30,.36,.20);cv2.line(im,P(x,y),P(x2,y2),g,2,cv2.LINE_AA,4)
                for t,s_ in ((.75,1),(1.,-1)): b=a+s_*.6;cx,cy=x+math.cos(a)*l*t+math.cos(b)*5,y+math.sin(a)*l*t+math.sin(b)*5;cv2.ellipse(im,P(cx,cy),P(9,4.4),math.degrees(b),0,360,g,-1,cv2.LINE_AA,4)
            if k<.86:
                c=np.array(pal[r.integers(len(pal))])*r.uniform(.85,1.1)
                for i in range(5): a=rot+i*2*np.pi/5;cv2.ellipse(im,P(x+math.cos(a)*R*.72,y+math.sin(a)*R*.72),P(R*.62,R*.46),math.degrees(a),0,360,tuple(map(float,c)),-1,cv2.LINE_AA,4);cv2.line(im,P(x,y),P(x+math.cos(a)*R*.9,y+math.sin(a)*R*.9),tuple(map(float,c*.75)),1,cv2.LINE_AA,4)
                cv2.circle(im,P(x,y),int(R*.30*16),(.72,.46,.08),-1,cv2.LINE_AA,4)
            else:
                for i in range(3): cv2.circle(im,P(x+r.uniform(-9,9),y+r.uniform(-9,9)),int(3.6*16),(.62,.085,.125),-1,cv2.LINE_AA,4)
        for sg in (1,-1):                                          # 누빔 골 그늘 + 바늘땀
            u=(S_+sg*Z*.86)/D;d=np.abs(u-np.round(u))*D;v=(S_-sg*Z*.86)/D;im*=(1-.26*np.exp(-(d/.013)**2))[...,None];st=(np.exp(-(d/.0055)**2)*(np.sin(v*2*np.pi*7)>-.1))[...,None];im+=(np.array([.46,.12,.15],'f')-im)*st*.85
        I=bpy.data.images.new('꽃',W,H,float_buffer=True);I.colorspace_settings.name='Non-Color';I.pixels.foreach_set(np.concatenate([np.clip(im,0,1),np.ones((H,W,1),'f')],-1).astype('f').ravel());I.pack();return I
    # ---------- 부리
    def beak(s):
        ns,na=46,30;l=np.linspace(0,1,ns)**.9;ph=np.linspace(0,np.pi,na);y0=-.72
        def half(up):
            Le=.88 if up else .76;y=y0-Le*l;w=(.53 if up else .505)*np.clip(1-l**1.15,0,1)**.95*(1-.10*np.sin(np.pi*l));h=(.37 if up else .26)*np.clip(1-l**1.12,0,1)**(.92 if up else .85)*(1-.10*np.sin(np.pi*l));ed=-.10+.035*np.sin(np.pi*l)-.19*l**2.2 if up else -.10+.035*np.sin(np.pi*l)-.155*l**2.2;sg=1 if up else -1
            cph,sph=np.cos(ph),np.sin(ph);O=np.stack([w[:,None]*np.sign(cph)*np.abs(cph)**.88,y[:,None]*np.ones(na),ed[:,None]+sg*h[:,None]*sph**(1.12 if up else 1.)],-1)
            if up: O[...,2]-=.0
            I=np.stack([.90*w[:,None]*cph,(y0-Le*.975*l)[:,None]*np.ones(na),ed[:,None]+sg*(.006+.50*h[:,None]*sph)],-1);v=np.r_[O.reshape(-1,3),I.reshape(-1,3)];n=ns*na;f=[]
            for i in range(ns-1):
                for j in range(na-1): a=i*na+j;q=(a,a+1,a+na+1,a+na);f.append(q if not up else q[::-1]);q=tuple(k+n for k in q);f.append(q[::-1] if not up else q)
                for j in (0,na-1): a=i*na+j;q=(a,a+na,a+na+n,a+n);f.append(q)
            g=np.array([.098,.100,.110]);n1=noise(v*np.array([2,1,2]),7,3);lt=np.r_[np.repeat(l,na),np.repeat(l,na)];sp=np.r_[np.tile(sph,ns),np.tile(sph,ns)];c=g*(1+.22*n1+.35*lt)[:,None]*(1+.7*np.exp(-(sp/.16)**2))[:,None];inside=np.arange(len(v))>=n
            pk=np.array([.20,.040,.045])*(1-.5*ss(.45,.0,lt))[:,None];c=np.where((inside*ss(.06,.26,sp))[:,None]>.5,pk,c);return v,f,c
        m=mat('부리',rough=.36,attr='Col',spec=.5,coat=.18,bump=[('noise',9,.18,.03),('noise',60,.12,.004)]);m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.25
        s.bk=[]
        for up in (1,0): v,f,c=half(up);s.bk.append((add_mesh('beak',v,f,m,col=c,parent=s.hd),v,up))
        nm=mat('콧구멍',(.006,.006,.007),.6)
        for sd in (-1,1): v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.018,.050,.020)),(-.04,-.07,-.04),(.04,.07,.04),.007);v=v+np.array([sd*.235,-1.10,.105]);s.bk.append((add_mesh('nos',v,f,nm,parent=s.hd),v,1))
        s.jaw=empty('jaw',tuple(PV),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-1.02,-.150),(.17,.32,.045)),-ell(P,(0,-1.10,-.095),(.014,.34,.03)),.03),(-.25,-1.4,-.25),(.25,-.6,-.05),.014);add_mesh('tongue',tv-PV,tf,mat('혀',(.66,.15,.16),.33,sss=.3,coat=.4),parent=s.jaw)
    # ---------- 눈
    def eyes_(s,q):
        s.eyes=[];lidm=mat('눈꺼풀',rough=.85,spec=.12,attr='Col',sheen=.3,bump=[('noise',45,.3,.012)]);lc=eyekit.edge_color(40,14,(.040,.048,.080),(.020,.024,.040),(.09,.03,.035))
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);e.rotation_euler=(0,0,sd*EROT);gz=empty('gaze',(0,0,0),e);ir=eyekit.Eye(gz,e,sd,ER,.74,.66,((.020,.009,.004),(.150,.066,.022),(.012,.007,.005)),(.84,.82,.79),(.13,.075,.080))
            up=s.lid(1);lo=s.lid(-1);lu=add_mesh('lidU',up[0],up[1],lidm,col=lc,parent=e);ll=add_mesh('lidL',lo[0],lo[1],lidm,col=lc,parent=e);s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q)))
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0]);e[0].position=.0;e[0].color=(.003,.003,.003,1);e[1].position=.60;e[1].color=(.003,.003,.003,1)
        for p,co in ((.65,(.016,.011,.008,1)),(.84,(.034,.021,.013,1)),(.94,(.020,.012,.008,1)),(1.,(.008,.006,.005,1))): q=e.new(p);q.color=co
        n.links.new(r.outputs[0],b.inputs['Base Color'])
    def lid(s,k):
        nu,nv=40,14;s._l=(nu,nv);v=np.zeros((nu*nv*2,3));f=[]
        for a in range(nu-1):
            for b in range(nv-1): i=a*nv+b;f.append((i,i+nv,i+nv+1,i+1) if k>0 else (i,i+1,i+nv+1,i+nv));j=i+nu*nv;f.append((j,j+1,j+nv+1,j+nv) if k<0 else (j,j+1,j+nv+1,j+nv))
        for a in range(nu-1): i=a*nv+nv-1;j=i+nu*nv;f.append((i,i+nv,j+nv,j))
        return v+1e-3*rs.normal(size=v.shape),f
    def lidv(s,k,close,curve,tilt):
        nu,nv=s._l;tilt=tilt*(1-.75*float(ss(.35,1.,close)));u=np.linspace(-1,1,nu)[:,None];w=np.linspace(0,1,nv)[None];lon=u*1.46
        edge=(1.34-1.49*(close+1)/2*1.12 if k>0 else -.98+.80*(close+1)/2);edge=edge+(.30*(.45-u*u) if k>0 else -.26*(.45-u*u))+curve*(.42*(1-u*u)-.12)+tilt*u*.34;top=(1.45 if k>0 else -1.45);lat=top+(edge-top)*w;out=[]
        for R in (ER*1.10,ER*1.03): R_=R-(ER*.035)*(w>.97)*(R>ER*1.05)+(R>ER*1.05)*ER*(.045*np.exp(-((w-.60)/.13)**2)-.020*np.exp(-((w-.36)/.05)**2));out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lidfur(s,e,sd,q):
        out=[]
        for k in (1,-1):
            v=s.lidv(k,.9,0,0);f=np.array(s.lid(k)[1]);f=f[:39*13*2:2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            fr=down('lid',v,tr,int(5200*q),lambda P:.034+0*P[:,0],lambda P:np.array([.044,.054,.092])+0*P,lambda P,k=k:np.array([sd*.55,0,.75*k])+0*P,e,rad=.0034/q**.5,seed=60+k+sd,lie=.78,clump=.25);nu,nv=s._l
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));ed=s.lidv(k,.9,0,0).reshape(2,nu,nv,3)[0];le=np.arcsin(np.clip(ed[:,-1,2]/np.linalg.norm(ed[:,-1],axis=1),-1,1));ul=np.linspace(-1,1,nu)*1.46;eg=np.interp(lon,ul,le);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,1);fr.lon=lon;fr.lat=lat;fr.k=k;fr.ul=ul;out.append(fr)
        return out
    def lidfurpose(s,fr,close,curve,tilt,fl=0.):
        nu,nv=s._l;ed=s.lidv(fr.k,close,curve,tilt).reshape(2,nu,nv,3)[0];le=np.arcsin(np.clip(ed[:,-1,2]/np.linalg.norm(ed[:,-1],axis=1),-1,1));eg=np.interp(fr.lon,fr.ul,le);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.10
        P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);P0=P;P=eyekit.flat(P,fl,*FLT);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None];D=D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c);D[...,1]*=1-.6*fl;fr.write(P,D);fl and fr.nrm(eyekit.flatn(P0,fl,FLT[1]))
    # ---------- 선캡
    def hat(s):
        h=s.ht=empty('hat',(0,.03,.61),s.hd);h.rotation_euler=(-.36,0,0);s.htR=np.array(Euler((-.36,0,0)).to_matrix());R=s.htR;o0=np.array([0,.03,.61]);cl=mat('선캡',(.87,.62,.37),.8,sheen=.35,bump=[('noise',190,.35,.006),('noise',6,.2,.03)]);st=mat('실',(.60,.44,.28),.8)
        na=200;a=np.linspace(0,2*np.pi,na,endpoint=False);dl=np.c_[np.sin(a),-np.cos(a),0*a]
        def rad(z): return surf(core,np.tile(o0+R@np.array([0,0,z]),(na,1)),dl@R.T,.05,2.,.0)
        r0,r1=gaussian_filter1d(rad(.0),3,mode='wrap')+.075,gaussian_filter1d(rad(.34),3,mode='wrap')+.075;r1=r1*.45+r0*.55
        hb=lambda:.32-.06*(1-np.cos(a))/2
        def bp(t,off): r=r0+(r1-r0)*t+off+.02*math.sin(math.pi*np.clip(t,0,1));return np.c_[dl[:,0]*r,dl[:,1]*r,hb()*t]
        pr=[(0,-.05),(0,.0),(.03,.018),(.5,.022),(.97,.018),(1.02,.0),(1.0,-.03),(.5,-.03),(0,-.05)];v=np.concatenate([bp(t,o) for t,o in pr]);f=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(len(pr)-1) for j in range(na)];add_mesh('band',v,f,cl,parent=h)
        for t in (.10,.88): c=bp(t,.022);v,f=tube(np.r_[c,c[:1]],np.full(na+1,.006),6,False);add_mesh('st',v,f,st,parent=h)
        # 챙
        AM=1.30;nb,nv=110,26;b=np.linspace(-AM,AM,nb);rb=np.interp(b%(2*np.pi),np.r_[a,2*np.pi],np.r_[r0,r0[:1]])+.012;p0=np.c_[np.sin(b)*rb,-np.cos(b)*rb,0*b+.05]
        def br(v,dz): ex=.86*np.clip(np.cos(b/AM*np.pi/2),0,1)**.62;d=np.c_[np.sin(b)*.62,-np.cos(b)*.55-.52];p=p0+np.c_[d*(ex*v)[:,None],0*b];x=p[:,0];p[:,2]+=-.46*v**1.15*(ex/.86)-.21*(np.abs(x)/1.05)**2.2*ss(0,.45,v*ex)+.075*math.sin(math.pi*v)*(ex/.86)+dz;return p
        vs=[(v,.017*math.sqrt(max(0,1-v**14))) for v in np.linspace(0,1,nv)];V=np.concatenate([br(v,d) for v,d in vs]+[br(v,-d) for v,d in vs[::-1]]);n=len(vs)*2;f=[(i*nb+j,(i+1)*nb+j,(i+1)*nb+j+1,i*nb+j+1) for i in range(n-1) for j in range(nb-1)];s.brv=V;add_mesh('brim',V,f,cl,parent=h)
        v,f=tube(np.c_[np.sin(b)*(rb+.012),-np.cos(b)*(rb+.012),0*b+.066],np.full(nb,.013),8);add_mesh('seam',v,f,cl,parent=h)
        for v in (.95,.80,.65,.50): c=br(v,.019)[4:-4];vv,f=tube(c,np.full(len(c),.0055),6);add_mesh('st',vv,f,st,parent=h)
    # ---------- 정수리 깃
    def crown(s):
        s.fm=feathermat('깃털');A,C,W,f=leaf(9,5);r=np.random.default_rng(2);s.cr=[]
        for i in range(17):
            x=r.uniform(-.34,.34);y=r.uniform(-.05,.52);p=np.array([x,y,0.]);z=float(surf(core,np.array([[x,y,.2]]),np.array([[0,0,1.]]),0,1.5)[0])+.19;L=r.uniform(.24,.40);w=.052;e=empty('cr',(x,y,z-.02),s.hd);v=np.c_[C*W*w,L*A,L*(.42*A-.30*A*A)-.25*w*C*C*W+r.uniform(-.02,.05)*A];o=add_mesh('crown',v,f,s.fm,col=np.tile(BKC*1.5,(len(v),1)),parent=e);addfu(o,np.c_[A*L,C*W*w/.1,A*0]);s.cr.append((e,x*1.1+r.uniform(-.25,.25),r.uniform(0,6),r.uniform(-.1,.35)))
    # ---------- 날개
    UW=.60
    def wingcurve(s,sd,tg,roll,lag,up=0.):
        n=64;U=np.linspace(0,1,n);sh=np.array([sd*.92,.02,-1.00]);d=tg-sh;L=np.linalg.norm(d);dn=d/(L+1e-9);out=np.array([sd*.75,.45,-.55]);out-=dn*(out@dn);out/=np.linalg.norm(out)+1e-9
        el=sh+d*.46+out*math.sqrt(max(.0,.80**2-(L*.5)**2))*.62+out*.05;fd=tg-el;fd/=np.linalg.norm(fd);rz=float(ss(-2.3,-1.6,tg[2])*max(ss(.25,.6,abs(tg[0])),ss(-1.5,-1.1,tg[2]))*ss(2.15,1.85,abs(tg[0])));rz=max(rz,up);fd=fd*np.array([1-.85*rz,1-.35*rz,1-.35*rz])+np.array([sd*.10,.12,.75])*rz;fd/=np.linalg.norm(fd);wr=tg-fd*.30;tip=wr+fd*1.0+(np.array([0,.10,0]) if fd[2]<-.7 else 0)
        c=CubicSpline([0,.30,s.UW,1.],np.array([sh,el,wr,tip]))(U)
        for it in range(6):                              # 몸·머리 밖으로 밀기
            for fn,w0,mg in ((lambda P:core(P),ss(.10,.32,U),.25+.07*ss(-.5,-1.,c[:,1])),):
                e=.02;d0=fn(c);g=np.stack([fn(c+np.eye(3)[k]*e)-d0 for k in range(3)],1)/e;g/=np.linalg.norm(g,axis=1)[:,None]+1e-6;c=c+g*(np.clip(mg-d0,0,.8)*w0)[:,None]
            c=np.c_[[gaussian_filter1d(c[:,k],2.5 if it<4 else 1.2,mode='nearest') for k in range(3)]].T
        c=c+lag*(U**2.2)[:,None]
        T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;up=ss(-.05,.65,T[:,2]);dw=ss(.45,.92,-T[:,2]);g=np.c_[sd*1.3*up+sd*.75*dw,dw,-(1-dw)*(1-up)-.12];B=g-(g*T).sum(1)[:,None]*T
        B/=np.linalg.norm(B,axis=1)[:,None]+1e-9;B=gaussian_filter1d(B,5,axis=0,mode='nearest');B-=(B*T).sum(1)[:,None]*T;B/=np.linalg.norm(B,axis=1)[:,None]+1e-9;N=np.cross(T,B)*sd;a=roll*ss(.35,.7,U);ca,sa=np.cos(a)[:,None],np.sin(a)[:,None];B,N=B*ca+N*sa,N*ca-B*sa;return U,c,T,B,N
    def wr_(s,u): return np.interp(u,[0,.05,.14,.30,.50,.70,.85,1],[.16,.40,.53,.60,.57,.45,.30,.14]),np.interp(u,[0,.05,.14,.30,.50,.70,.85,1],[.10,.24,.30,.28,.21,.12,.06,.02])
    def at(s,F,u): U=F[0];x=np.clip(u,0,1)*(len(U)-1);i=np.minimum(x.astype(int),len(U)-2);t=(x-i)[:,None];ex=(np.clip(u-1,0,1)*2.5)[:,None];return [k[i]*(1-t)+k[i+1]*t+(F[2][-1]*ex if j==0 else 0) for j,k in enumerate(F[1:])]
    def wsurf(s,F,u,th,h=0.,back=0.):
        c,T,B,N=s.at(F,u);rb,rn=s.wr_(u);ct,st=np.cos(th)[:,None],np.sin(th)[:,None];nn=B*ct*rn[:,None]+N*st*rb[:,None];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;return c+B*ct*rb[:,None]+N*st*rn[:,None]+nn*(np.zeros(len(u))+h)[:,None]
    def idle_hand(s,sd): return np.array([sd*1.50,.16,-2.80])
    def wings(s,q):
        s.wg=[];r=np.random.default_rng(12)
        for sd in (-1,1):
            F=s.wingcurve(sd,s.idle_hand(sd),0,np.zeros(3));nu,nt=46,30;u=np.repeat(np.linspace(0,.64,nu),nt);th=np.tile(np.linspace(0,2*np.pi,nt,endpoint=False),nu);v=s.wsurf(F,u,th);f=[(i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j) for i in range(nu-1) for j in range(nt)]+[tuple(range(nt))[::-1]]
            tr=np.array([(a,b,c) for a,b,c,d in f[:-1]]+[(a,c,d) for a,b,c,d in f[:-1]]);nr=np.cross(v[tr[:,1]]-v[tr[:,0]],v[tr[:,2]]-v[tr[:,0]]);cc=np.repeat(s.at(F,u)[0][None],1,0)[0]
            if (nr*(v[tr[:,0]]-cc[tr[:,0]])).sum()<0: tr=tr[:,::-1];f=[x[::-1] for x in f]
            kw=(ss(.125,.15,u)*ss(.42,.40,u))[:,None];co=add_mesh('wcore',v,f,mat('날개살',rough=.8,attr='Col',spec=.15),col=np.array([.007,.010,.018])*(1-kw)+WG*.72*kw,parent=s.root)
            kd=cKDTree(v);uv_=u;wcol=lambda P:(lambda i:(lambda k:BKC+(WG*1.02-BKC)*k[:,None])(ss(.135,.165,u[i]+.012*noise(P,6,3))*ss(.445,.425,u[i]+.012*noise(P,7,4))))(kd.query(P)[1])
            fr=down('wfur',v,tr,int(46000*q),lambda P:.065+.075*ss(.14,.2,u[kd.query(P)[1]]),wcol,lambda P:np.array([0,0,-1.])+0*P,s.root,mask=lambda P:ss(.405,.375,u[kd.query(P)[1]]+.03*np.sin(P[:,1]*17)),rad=.0042/q**.5,seed=80+sd,lie=.80,clump=.6,curl=.10);ti=kd.query(fr.P)[1]
            # 덮깃(기와처럼)
            A,C,W,lf=leaf(9,5);UU=[];TH=[];HH=[];FA=[];CO=[];FU=[];k=0;PH=[]
            for ri,u0 in enumerate(np.linspace(.35,.52,5)):
                m=12 if ri<5 else 10;le=.175+.05*ri/7;rb,rn=s.wr_(np.array([u0+.08]));pe=float(np.sqrt((rb**2+rn**2)/2)[0]);wd=2*np.pi*pe/m*1.05
                for j in range(m):
                    t0=(j+.5*(ri%2))/m*2*np.pi+r.normal()*.03;l=le*r.uniform(.9,1.12);jh=.016*(j%2);UU.append(u0+l*A+r.normal()*.006);TH.append(t0+C*W*wd/pe*(.9-.3*A));HH.append(.010+jh+.045*A**1.5-.020*(C*W)**2+.012*np.exp(-(C/.22)**2)*(1-A));FA+=[tuple(x+k for x in y) for y in lf];k+=len(A);b=BLU*r.uniform(.6,1.5)*(1+.5*ri/13);CO.append(np.tile(b,(len(A),1))*(.45+.55*A+1.5*np.clip((np.abs(C)-.55)/.45,0,1)*A+1.3*ss(.8,1.,A))[:,None]);FU.append(np.c_[A*l*2.4,C*W,0*A]);PH.append(np.full(len(A),r.uniform(0,6.28))*1.)
            cu,ch,cth=np.concatenate(UU),np.concatenate(HH),np.concatenate(TH);v=s.wsurf(F,cu,cth,ch);cov=add_mesh('covert',v,FA,s.fm,col=np.concatenate(CO),parent=s.root);addfu(cov,np.concatenate(FU));cvA=np.tile(A,len(UU));cvp=np.concatenate(PH)
            # 긴 깃: u0,b0 → u1, b1(접음/폄)
            A,C,W,lf=leaf(26,9);PR=[]
            for i in range(9): x=i/8;PR.append((.46+.012*i,-.35+.60*x,1.03-.022*abs(i-3)**1.35,-.22+.36*x,-.52+1.02*x,.130,.034-.0075*i))
            for i in range(8): x=i/7;PR.append((.37+.03*i,.30-.05*x,.74+.030*i,.38-.20*x,.50-.0*x,.150,.044-.004*i))
            P_=[];FA=[];CO=[];FU=[]
            for i,(u0,b0,u1,b1,b2,w,h) in enumerate(PR):
                a_=A;P_.append(np.c_[u0+(u1-u0)*A,b0+(b1-b0)*A**1.3+C*W*w,b0+(b2-b0)*A**1.15+C*W*w*1.02,h-.35*w*(C*W)**2+.012*np.exp(-(C/.13)**2)-.05*A**3,A,np.full(len(A),i*1.7)]);FA+=[tuple(x+i*len(A) for x in y) for y in lf];b=BLU*r.uniform(.8,1.25)*(.7+1.5*np.clip((np.abs(C)-.6)/.4,0,1)+.4*A)[:,None]*np.array([1,1.15,1.1]);CO.append(b*(1+.5*np.exp(-(C/.09)**2))[:,None]);FU.append(np.c_[A*(u1-u0)*2.4,C*W,0*A])
            P_=np.concatenate(P_);v=s.blade(F,P_,0,0);pr=add_mesh('primary',v,FA,s.fm,col=np.concatenate(CO),parent=s.root);addfu(pr,np.concatenate(FU));s.wg.append(dict(sd=sd,F0=F,core=co,u=u,th=th,v0=s.wsurf(F,u,th),fur=fr,ti=ti,cov=cov,cu=cu,ch=ch,cth=cth,cA=cvA,cp=cvp,pr=pr,P=P_,sp=Spr()))
    def blade(s,F,P,sp,T): c,Tt,B,N=s.at(F,P[:,0]);b=P[:,1]*(1-sp)+P[:,2]*sp;rb,rn=s.wr_(P[:,0]);h=P[:,3]+.018*np.sin(T*6.5+P[:,5])*P[:,4]**2+.92*rn*np.sqrt(np.clip(1-(b/(rb+.06))**2,.0,1));return c+B*b[:,None]+N*h[:,None]
    def wingpose(s,w,tg,roll,T,dt,M,sp,up=0.):
        sd=w['sd'];F=s.wingcurve(sd,tg,roll,np.zeros(3),up);lag=w['sp'].step((M[:3,:3]@F[1][-1]+M[:3,3]),dt)@M[:3,:3];F=s.wingcurve(sd,tg,roll,lag,up);w['F']=F;v=s.wsurf(F,w['u'],w['th']);setv(w['core'],v);setv(w['cov'],s.wsurf(F,w['cu'],w['cth'],w['ch']+.010*np.sin(T*5+w['cp'])*w['cA']**2+.25*np.linalg.norm(lag)*.12*w['cA']));setv(w['pr'],s.blade(F,w['P'],sp,T))
        a0=s.at(w['F0'],w['u']);a1=s.at(F,w['u']);ti=w['ti'];X0=np.stack(a0[1:],1)[ti];X1=np.stack(a1[1:],1)[ti];R=np.einsum('nki,nkj->nij',X1,X0);fr=w['fur'];P=v[ti]+np.einsum('nij,nj->ni',R,fr.P-w['v0'][ti]);return P,lambda D:np.einsum('nij,nkj->nki',R,D)
    # ---------- 꼬리
    def tailmake(s):
        A,C,W,lf=leaf(30,9);s.tP=[];FA=[];CO=[];FU=[];r=np.random.default_rng(4);k=0;s.tsp=Spr()
        def one(L,w,fan,h,r0): 
            nonlocal k
            s.tP.append(np.c_[r0+L*A,C*W*w,h-.45*w*(C*W)**2+.014*np.exp(-(C/.12)**2),np.full(len(A),fan),A,np.full(len(A),r.uniform(0,6.28))]);FA.extend([tuple(x+k for x in y) for y in lf]);k+=len(A);CO.append(BLU*r.uniform(.8,1.3)*(1+.5*np.exp(-(C/.09)**2))[:,None]*np.array([.9,1.15,1.05]));FU.append(np.c_[A*L,C*W,0*A])
        for i in range(-5,6): one(2.35-.085*abs(i)**1.25,.20,i*.066,.06-.018*abs(i)+.004*(i>0),0)
        for i in range(-4,5): one(.85-.05*abs(i),.13,i*.09,.12-.018*abs(i),-.08)
        for i in range(-3,4): one(.55-.03*abs(i),.12,i*.14,.17-.02*abs(i),-.15)
        s.tP=np.concatenate(s.tP);s.tl=add_mesh('tail',s.tailv(0,np.zeros(3),0),FA,s.fm,col=np.concatenate(CO),parent=s.root);addfu(s.tl,np.concatenate(FU))
    def tailv(s,sw,lag,T):
        l,x,h,fan,A,ph=s.tP.T;base=np.array([.30,1.00,-2.98]);az=.80+.20*sw;el=.62-.05*abs(sw);y=np.array([math.sin(az),math.cos(az),0])*math.cos(el)+np.array([0,0,-math.sin(el)]);xx=np.array([math.cos(az),-math.sin(az),0]);z=np.cross(xx,y);xx,z=xx*.80+z*.60,z*.80-xx*.60
        f=fan*(1+.35*abs(sw));X=l*np.sin(f)+x*np.cos(f)+.10*sw*np.clip(l,0,3)**2*.35;Y=l*np.cos(f)-x*np.sin(f);Z=h-.045*np.clip(l,0,3)**2+.022*np.sin(T*4.6+ph)*A**2;return base+X[:,None]*xx+Y[:,None]*y+Z[:,None]*z+lag*(A**2)[:,None]
    # ---------- 다리
    def legsmake(s):
        s.legs=[];m=mat('비늘다리',rough=.42,attr='Col',spec=.5,coat=.12,bump=[('noise',42,.5,.012)]);cl=mat('발톱',(.012,.012,.014),.22,coat=.5)
        for sd in (-1,1):
            lp=empty('lp',(0,0,0),s.root);X=sd*.50;V=[];Fs=[];k=0
            def put(v,f):
                nonlocal k
                V.append(v);Fs.extend([tuple(i+k for i in x) for x in f]);k+=len(v)
            def scaly(p,r0,r1,ring,am,kn=()):
                n=len(p);t=np.linspace(0,1,n);R=r0+(r1-r0)*t
                for c,wd,a in kn: R=R*(1+a*np.exp(-((t-c)/wd)**2))
                sg=22;a=np.linspace(0,2*np.pi,sg,endpoint=False);R=R[:,None]*(1+am*(np.abs(np.sin(np.pi*(t[:,None]*ring+.5*(np.sin(a*2)>0)*0)))**.5-.6)+.03*np.cos(a*5));return tube(p,R,sg)
            hp=np.array([sd*.45,.02,-3.95]);an=np.array([X,.20,-5.06]);put(*scaly(bez([hp,hp+np.array([0,.10,-.4]),an+np.array([0,.08,.45]),an+np.array([0,0,-.03])],100),.092,.080,17,.13,((.97,.10,.35),(.0,.2,.35))))
            for a,L,rr in ((-.62,.56,.066),(.0,.68,.070),(.62,.56,.066),(np.pi+.12*sd,.36,.062)):
                d=np.array([math.sin(a),-math.cos(a),0]);g=-FT+rr*.95;p=bez([an+np.array([0,0,.01]),an+d*L*.30+np.array([0,0,.05]),np.r_[(an+d*L*.62)[:2],g+.05],np.r_[(an+d*L)[:2],g]],64);put(*scaly(p,rr*1.12,rr*.80,9,.15,((.36,.07,.16),(.68,.06,.18),(.95,.07,.12))))
                e=p[-1];cv=bez([e-d*.03+np.array([0,0,.012]),e+d*.07+np.array([0,0,.04]),e+d*.13+np.array([0,0,.02]),e+d*.175+np.array([0,0,-.050])],16);v,f=tube(cv,.047*(1-np.linspace(0,1,16)**1.5)+.004,12);add_mesh('claw',v,f,cl,parent=lp)
            v=np.concatenate(V);c=np.array([.040,.037,.040])*(1+.35*noise(v,9,2)+.25*np.sin(v[:,2]*90))[:,None];add_mesh('leg',v,Fs,m,col=np.clip(c,.008,1),parent=lp);s.legs.append(lp)
    # ---------- 효과(눈물·하트·핏대)
    def fxmake(s):
        wa=mat('물',(.80,.92,1),.03,trans=.85,coat=.5,emit=.10);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.80,.02,.015),.3,coat=.6,emit=.25)
        dv=mesh_sdf(lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10),(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011);s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.root) for _ in range(6)],'heart':[add_mesh('hrt',*hv,re,parent=s.root) for _ in range(6)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.030*np.sin(np.linspace(.35,2.8,16)),12))
        V=np.concatenate([v for v,_ in vs]);F=[tuple(i+k*len(vs[0][0]) for i in f) for k,(_,f_) in enumerate(vs) for f in f_];s.fxo['vein']=[add_mesh('vein',V,F,an,parent=s.root)]
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for k,par,x,y,z,sc,rz in fx:
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            if par=='h':
                if k=='tear': x*=1.28;z+=.06
                if k=='vein': x,z=.80,-.16
                t=surf(lambda P:-skinsdf(P),np.array([[x,-1.7,z]]),np.array([[0,1.,0]]),0,1.6);y=-1.7+float(t[0])-.05
            elif k=='heart': x*=1.12
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;o.parent=s.hd if par=='h' else s.root;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,-BASE if par=='r' else (.75 if k=='vein' else 0))
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    HMZ=([-3.1,-2.5,-2.0,-1.5,-1.0,-.54,.33,1.0],[-3.75,-2.95,-2.25,-1.38,-.62,.05,.60,1.45])
    def hmap(s,p,sd):
        idle=np.array([sd*1.22,-.42,-2.42]);k=float(np.clip(np.linalg.norm((p-idle)*np.array([1,1,1]))/.95,0,1));k=k*k*(3-2*k);z=float(np.interp(p[2],*s.HMZ));hd=float(ss(-1.55,-1.0,p[2]));q=np.array([p[0]*1.12,(p[1]*1.12-.06)*(1-.68*float(ss(.75,1.15,abs(p[0]))*ss(-2.2,-1.7,p[2]))),z]);fz=float(ss(1.15,.8,abs(p[0]))*ss(-1.35,-1.5,p[1]))*hd;q[1]=q[1]*(1-fz)-(1.4+(-p[1]-1.62)*1.36)*fz;q[0]+=(.65 if sd<0 else .06)*max(0,-q[1]-1.05)*float(ss(1.15,.8,abs(p[0])))*hd;sl=fz*float(ss(-.5,.2,p[2]));q+=np.array([.20 if sd<0 else 0,-.68,-.10])*sl;return s.idle_hand(sd)*(1-k)+q*k,k
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0))),**q}
        k=1+q['sq'];s.root.location=(q['x'],0,q['z']-FT*(1-k));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,q['lean'],BASE+q['twist'])
        for lp,(rx,lz) in zip(s.legs,q['leg']): lp.matrix_basis=Matrix.Translation((0,.05,-3.9+lz))@Matrix.Rotation(rx,4,'X')@Matrix.Translation((0,-.05,3.9))
        s.fxpose(q['fx']);nl=NK+np.array([q['hx'],0,q['hz']]);eu=Euler((q['pitch'],q['roll'],q['yaw']));s.neck.location=nl;s.neck.rotation_euler=eu;R=np.array(eu.to_matrix());ja=max(0,q['jaw']-.05)
        b=q['breath']*.020
        def bre(P): m=(ss(-3.9,-2.8,P[:,2])*ss(-.9,-1.7,P[:,2])*b)[:,None];return P*(1+m*np.array([.8,1.4,0]))
        def skin(P,w): Q=(P-NK)@R.T+nl;return P+(Q-P)*w[:,None]
        setv(s.body_,skin(bre(face(s.hv,q)),s.w))
        for o,v,w in s.def_: setv(o,skin(bre(v),w))
        ua,la=-ja*.13,ja*.70
        for o,v,up in s.bk:
            a=ua if up else la;c,n=math.cos(a),math.sin(a);p=v-PV;w=v.copy();w[:,1]=PV[1]+c*p[:,1]-n*p[:,2];w[:,2]=PV[2]+n*p[:,1]+c*p[:,2]
            for sd in (-1,1): g=G(v,(sd*.44,-.84,-.10),(.20,.30,.20));w[:,2]+=g*.065*q['smile']
            setv(o,w)
        s.jaw.rotation_euler=(la,0,0)
        bpy.context.view_layer.update()
        for i,(e,gz,ir,lu,ll,sd,lf) in enumerate(s.eyes):
            t=-sd*(q['tilt'][i]+.40);u_=max(q['lu'][i],-.85);l_=q['ll'][i];u_+=.12*(1-float(ss(.0,.7,u_)));l_+=.42*(1-float(ss(-.2,.5,l_)));hp=.42*float(ss(.4,.8,q['cu'][i])*ss(.0,.6,u_));u_+=hp;l_+=hp*.6;zz=float(ss(.70,1.,q['lu'][i])*ss(.45,.85,q['cu'][i]));u_+=(1.10-u_)*zz;l_+=(1.40-l_)*zz      # 눈웃음 선은 눈 가운데에
            th,ph_=eyekit.aim(e,s.hd,np.array([0,EY[1],EY[2]]),q['gx']+.17,q['gz'],q.get('look'),q.get('lookw',1.),(.70,.55));u_=eyekit.follow(u_,ph_);up=s.lidv(1,u_,q['cu'][i],t);lo=s.lidv(-1,l_,q['cu'][i]*.75,0);nu,nv=s._l;gp=(up.reshape(2,nu,nv,3)[0][:,-1,2]-lo.reshape(2,nu,nv,3)[0][:,-1,2])[6:-6].max()/ER;fl=float(ss(.45,.08,gp));setv(lu,eyekit.flat(up,fl,*FLT));setv(ll,eyekit.flat(lo,fl,*FLT));ir.pose(max(.70,q['pup']),th,ph_,up,lo,s._l);gz.scale.y=ir.sk.scale.y=ir.wet.scale.y=1-.68*fl;ir.iris.hide_render=ir.ball.hide_render=ir.sk.hide_render=ir.wet.hide_render=fl>.80;s.lidfurpose(lf[0],u_,q['cu'][i],t,fl);s.lidfurpose(lf[1],l_,q['cu'][i]*.75,0,fl)
        for e,yw,ph,lf in s.cr: e.rotation_euler=(.05+lf-q['ear']*.55+.05*math.sin(T*5+ph),0,-yw)
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);M=W(s.root);A=dict(T=T,dt=dt,wind=q['wind'])
        s.fur.update(skin(bre(face(s.fur.P,q)),s.fw),lambda D:D+(D@R.T-D)*s.fw[:,None,None],M,**A)
        for i,w in enumerate(s.wg):
            sd=w['sd'];h=q['hands'][i];tg,k=s.hmap(np.array([sd*1.22,-.42,-2.42]) if h is None else np.array(h,float),sd);w['tg']=tg if w.get('tg') is None or T<w['t'] else w['tg']+(tg-w['tg'])*(1-math.exp(-dt/.055));w['k']=k if w.get('t') is None or T<w['t'] else w['k']+(k-w['k'])*(1-math.exp(-dt/.055));w['t']=T;tg,k=w['tg'],w['k'];hr=q['hrot'][i];uf=float(ss(.35,.85,abs(hr[2])));tg=tg.copy();tg[0]=sd*max(sd*tg[0],.30) if uf>.5 else tg[0];P,rd=s.wingpose(w,tg,.5*(hr[1]+hr[2]),T,dt,M,k*.8,uf);w['fur'].update(P,rd,M,**{**A,'wind':q['wind']*.6})
        tv=s.tailv(q['tail'],np.zeros(3),T);tp=tv[(30*9)*5+29*9+4];lag=s.tsp.step(M[:3,:3]@tp+M[:3,3],dt,90.,7.)@M[:3,:3];setv(s.tl,s.tailv(q['tail'],lag,T))
