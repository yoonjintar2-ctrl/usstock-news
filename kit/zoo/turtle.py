"""소곤수첩 — 거북이 할아버지(일흔 남짓, 느긋하고 속 깊은 이웃 어르신). 남생이에서 따온 볼·목의 크림색 줄, 세 줄 등마루 등딱지.
털이 없다: 몸·머리·손은 비늘 범프 + SSS 피부, 등딱지·배딱지는 몸통 뼈에 붙은 딱딱한 물체. Char(머리·손) + Body/Natural(nature 것을 상속, 털 대신 피부)"""
from zoo import *
from scipy.spatial import cKDTree
import act,grip,nature
OL=np.array([.205,.198,.066]);OD=np.array([.068,.078,.028]);OY=np.array([.44,.365,.145]);CR=np.array([.74,.64,.36]);NAIL=np.array([.86,.80,.62]);WT=np.array([.36,.47,.15])
HIP=-2.55;NKZ=-1.15;HDZ=1.05;EY=(.347,-.650,.165);ER=.232
nature.BP['turtle']=dict(nz=NKZ,fz=-3.92,tor=[((0,.02,-3.02),(.62,.52,.40)),((0,.02,-2.02),(.86,.66,.70)),((0,-.05,-2.58),(1.09,.85,.72))],neck=(-1.75,.64,-.85,.445),S=(.90,-.24,-1.80),aL=1.52,ra=(.265,.255,.225),H=(.56,.0,-2.80),K=(.68,-.14,-3.22),A=(.66,.02,-3.58),rl=(.54,.45,.40),foot='plant',fl=(.43,.58),size=.74,fur=.05)
_p=nature.BP['turtle'];_p['sz']=_p['S'][2];_p['cz']=HIP-.35;_p['rb']=1.14;_p['hx']=_p['H'][0]
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def nrm(v): v=np.array(v,float);return v/(np.linalg.norm(v)+1e-9)
def body_push(p,c,r): d=(p-c)/r;n=np.linalg.norm(d);return p if n>=1 else c+d/max(n,1e-3)*r
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(v);F+=[tuple(int(i)+o for i in x) for x in f];o+=len(v)
    return np.concatenate(V),F
def capl(P,p,rr,k=.02):
    d=1e9*np.ones(len(P));p=[np.array(x,float) for x in p]
    for i in range(len(p)-1): b=p[i+1]-p[i];t=np.clip((P-p[i])@b/(b@b),0,1);d=smin(d,np.linalg.norm(P-p[i]-t[:,None]*b,axis=1)-(rr[i]+(rr[i+1]-rr[i])*t),k)
    return d
# ---------- 피부: 비늘 결. rp=쉬는 자세 좌표(움직여도 무늬가 미끄러지지 않게), bs=비늘 세기
def skinmat(name,sc=13.,rough=.48,sss=.25,st=.10,coat=.08):
    st=min(st,.10)
    m=mat(name,rough=rough,attr='Col',spec=.38,coat=coat);m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.35;nt=m.node_tree;N=nt.nodes;I=N['Principled BSDF'].inputs;L=nt.links.new
    I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.10,.055,.022);I['Subsurface Scale'].default_value=.6
    rp=N.new('ShaderNodeAttribute');rp.attribute_name='rp';bs=N.new('ShaderNodeAttribute');bs.attribute_name='bs'
    nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3.;L(rp.outputs['Vector'],nz.inputs['Vector']);ad=N.new('ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';L(nz.outputs['Color'],ad.inputs[0]);ad.inputs[1].default_value=(.10,)*3;L(rp.outputs['Vector'],ad.inputs[2])
    v=N.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=sc;L(ad.outputs[0],v.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs['From Max'].default_value=.22;L(v.outputs[0],mr.inputs['Value']);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L(mr.outputs[0],mu.inputs[0]);L(bs.outputs['Fac'],mu.inputs[1])
    b1=N.new('ShaderNodeBump');b1.inputs['Strength'].default_value=st;b1.inputs['Distance'].default_value=.016;L(mu.outputs[0],b1.inputs['Height'])
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=34.;n2.inputs['Detail'].default_value=4;L(rp.outputs['Vector'],n2.inputs['Vector']);b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.22;b2.inputs['Distance'].default_value=.010;L(n2.outputs['Fac'],b2.inputs['Height']);L(b1.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],I['Normal'])
    # 비늘 틈은 살짝 어둡게
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';at=[x for x in N if x.type=='ATTRIBUTE' and x.attribute_name=='Col'][0];iv=N.new('ShaderNodeMath');iv.operation='MULTIPLY_ADD';L(mr.outputs[0],iv.inputs[0]);iv.inputs[1].default_value=-1;iv.inputs[2].default_value=1;m2=N.new('ShaderNodeMath');m2.operation='MULTIPLY';L(iv.outputs[0],m2.inputs[0]);L(bs.outputs['Fac'],m2.inputs[1]);L(m2.outputs[0],mx.inputs[0]);L(at.outputs['Color'],mx.inputs[6]);mx.inputs[7].default_value=(.94,.95,.90,1);L(mx.outputs[2],I['Base Color']);return m
def attrs(o,v,bs):
    a=o.data.attributes.new('rp','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype('f').ravel());a=o.data.attributes.new('bs','FLOAT','POINT');a.data.foreach_set('value',np.broadcast_to(bs,len(v)).astype('f').ravel());return o
def mot(P,s=0):
    """얼룩진 올리브색: 짙은 얼룩 + 누런 기운"""
    import cute;n1=noise(P,2.2,31+s);n2=noise(P,3.2,32+s,2);c=cute.mx(cute.TG*np.ones((len(P),1)),cute.TG2,.35+.5*n1);return cute.mx(c,cute.TG*.62,.55*ss(.12,.42,n2))      # 맑은 연두 + 둥근 얼룩(2026-12-26)
    n1=noise(P,2.1,31+s);n2=noise(P,7.5,32+s);n3=noise(P,13,33+s,2);c=OL*np.ones((len(P),1));c=c+(OY-c)*(.42*ss(-.25,.75,n1+.35*n2))[:,None];c=c+(OD-c)*(.80*ss(.10,.50,n2-.35*n1+.30*n3))[:,None];return c*(1+.10*n3)[:,None]
# ---------- 머리 (머리 원점 = 두개골 가운데)
def lipz(x): x=np.clip(x,0,.60);return -.375-.048*np.exp(-(x/.085)**2)+.50*np.clip(x-.11,0,.5)**1.55
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-lipz(x))-.040*np.clip(1.10-x/.41,.02,1),P[:,1]+.30),x-.415)
def wrink(P):
    """눈가 부챗살, 눈밑 주름, 팔자, 이마 주름 0~1"""
    x=np.abs(P[:,0]);z=P[:,2];k=0*x
    for an,l in ((.50,.17),(.08,.21),(-.36,.17)):
        dx,dz=math.cos(an),math.sin(an);u=(x-.590)*dx+(z-.115)*dz;v=-(x-.590)*dz+(z-.115)*dx;k=np.maximum(k,.8*np.exp(-((v-.22*u*u)/.013)**2)*ss(-.01,.03,u)*ss(l,l*.4,u))
    for R,a in ((.292,1.),(.345,.60)): r=np.hypot((x-EY[0])/1.08,(z-EY[2])/1.0);k=np.maximum(k,a*np.exp(-((r-R)/.012)**2)*ss(-.06,-.16,z-EY[2])*ss(.26,.12,np.abs(x-EY[0]-.02)))
    u=np.clip((-.10-z)/.26,0,1);k=np.maximum(k,.75*np.exp(-((x-(.36+.17*u**1.1))/.014)**2)*ss(-.10,-.17,z)*ss(-.36,-.28,z))
    for zc,a in ((.60,.8),(.665,.6)): k=np.maximum(k,a*np.exp(-((z-zc-.03*np.cos(x*7)+.10*x*x)/.012)**2)*ss(.42,.20,x))
    u=(x-.345)/.25;bz=.490-.075*u-.05*u*u                                 # 눈썹뼈를 따라 겹친 주름 두 줄 + 미간 세로 주름
    for dz,a in ((.055,.9),(.105,.55),(-.052,.8)): k=np.maximum(k,a*np.exp(-((z-bz-dz)/.012)**2)*ss(1.05,.6,np.abs(u)))
    k=np.maximum(k,.6*np.exp(-((x-.055-.12*(z-.36))/.012)**2)*ss(.24,.30,z)*ss(.47,.40,z));return k*ss(-.05,-.25,P[:,1])
def headsdf(P):
    Q=ab(P);d=ell(Q,(0,.03,.10),(.83,.74,.60));d=smin(d,ell(Q,(.40,-.10,-.24),(.46,.56,.40)),.26);d=smin(d,ell(Q,(0,-.56,-.16),(.43,.48,.30)),.20);d=smin(d,ell(Q,(0,-.90,-.15),(.19,.20,.17)),.16)      # 뺨·주둥이·코끝
    d=smin(d,ell(Q,(EY[0]+.005,EY[1]+.03,EY[2]),(ER*1.24,ER*1.10,ER*1.20)),.10);d=smin(d,ell(Q,(.345,-.615,.465),(.235,.13,.066),(0,.16,0)),.12)      # 눈두덩, 눈썹뼈
    d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.13,EY[2]),(ER*1.10,.25,ER*1.03)),.035)
    d=smin(d,ell(Q,(0,-.46,-.545),(.40,.43,.165)),.10);d=smin(d,ell(Q,(0,-.20,-.68),(.32,.36,.20)),.14)      # 아래턱, 처진 턱살
    r=np.hypot(P[:,0],P[:,1]-.13);st=smax(r-(.485+.030*np.sin((P[:,2]+.98+.05*P[:,1])*40)*ss(-.52,-.70,P[:,2])),np.maximum(P[:,2]+.3,-P[:,2]-1.09),.16);d=smin(d,st,.12)      # 목덜미 겹주름
    d=smin(d,smax(np.abs(Q[:,0])-.075,ell(P,(0,-.88,-.325),(.13,.180,.115)),.03),.045)                       # 부리 끝
    d=smax(d,-ell(Q,(.066,-1.095,-.105),(.020,.045,.015),(0,.5,.3)),.012)                          # 콧구멍
    return smax(d+.019*wrink(P),-cav(P),.026)
JP=np.array([0,-.02,-.34])
def jawW(P): x=np.abs(P[:,0]);zc=lipz(x);return ss(-.12,-.52,P[:,1])*ss(zc+.026,zc-.026,P[:,2])*ss(.62,.34,x)
J0,J1=-.088,.54
def jv(j): return J0+J1*(ss(.03,.16,j)*.10+.95*max(0.,j-.06)**.88)
def face(P,q,W=None):
    o=P.copy();w=jawW(P) if W is None else W;a=jv(q['jaw']);c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.37,-.72,-.33),(.16,.34,.13));o+=g[:,None]*np.array([sd*.075,.06,.120])*q['smile']
        g=G(P,(sd*.55,-.52,-.12),(.25,.3,.15));o+=g[:,None]*np.array([sd*.035,-.06,.055])*max(0,q['smile'])
        g=G(P,(sd*.345,-.66,.49),(.29,.45,.13));o[:,2]+=g*.115*q['brow'][i];inn=np.clip((.37-sd*P[:,0])/.22,-1,1);o[:,2]+=g*inn*(.115 if q['tilt'][i]>0 else .135)*q['tilt'][i];o[:,1]-=g*.03*abs(q['tilt'][i])
        g=G(P,(sd*.56,-.46,-.30),(.30,.40,.24));o[:,0]+=sd*g*.13*q['puff'];o[:,1]-=g*.06*q['puff']
    return o
def strip_(P):
    """남생이 줄무늬: 눈 뒤에서 목으로, 입꼬리에서 목으로 흐르는 크림색 줄"""
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];n=noise(P,5,41,2);u=y+.45;k=0*x
    for z0,s1,w in ((.10,-.62,.030),(-.13,-.55,.036),(-.33,-.45,.028)): k=np.maximum(k,ss(w,w*.45,np.abs(z-(z0+s1*u-.18*u*u)+.035*n)))
    return k*ss(.52,.68,x)*ss(-.46,-.30,y)*ss(.62,.35,y)*ss(-.55,-.15,n+.35)
def headcol(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];c=mot(P);f=ss(-.25,-.65,y);c=c+(OY*1.02-c)*(.50*f*ss(.45,.10,z)+.25*ss(-.35,-.6,z))[:,None];c=c+(OD*1.1-c)*(.40*ss(.45,.8,z))[:,None]
    e=np.hypot((x-EY[0])/1.1,z-EY[2]);c=c+(np.array([.46,.35,.135])-c)*(.45*ss(.36,.24,e)*f)[:,None];ch=np.exp(-((x-.60)/.17)**2-((z+.17)/.12)**2)*ss(.0,-.3,y);c=c+(np.array([.56,.235,.105])-c)*(.42*ch)[:,None]
    c=c+(CR-c)*(.72*strip_(P))[:,None];c=c+(OD*.55-c)*(.62*wrink(P))[:,None]
    bk=np.exp(-(x/.16)**4)*ss(-.235,-.31,z)*ss(-.47,-.44,z)*ss(-.76,-.88,y)*(z>lipz(x)-.02);c=c+(np.array([.50,.36,.15])-c)*(.60*bk)[:,None]            # 부리: 뿔 색
    ll=ss(.026,.008,np.abs(z-lipz(x)))*ss(.42,.36,x)*ss(-.42,-.55,y);c=c+(np.array([.085,.045,.022])-c)*(.85*ll)[:,None];nh=ell(ab(P),(.066,-1.09,-.105),(.028,.06,.022),(0,.5,.3));c=c*(1-.75*ss(.006,-.008,nh))[:,None];return np.clip(c,.004,.95)
def headbs(P): x=np.abs(P[:,0]);f=ss(-.35,-.65,P[:,1]);return np.clip(1.-.72*f*ss(.55,.35,P[:,2])-.3*wrink(P),.12,1)*ss(.008,.05,cav(P))
class Crit:
    def __init__(s,w): s.w,s.x,s.v=w,None,None
    def __call__(s,t,dt):
        t=np.asarray(t,float)
        if s.x is None: s.x,s.v=t.copy(),0*t
        d=s.x-t;b=s.v+s.w*d;e=math.exp(-s.w*dt);s.x=t+(d+b*dt)*e;s.v=(b-s.w*(d+b*dt))*e;return s.x
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,.08,HIP),s.root);s.b=empty('b',(0,-.08,-HIP),s.up);s.neck=empty('neck',(0,.05,NKZ),s.b);s.hd=empty('head',(0,-.09,HDZ),s.neck);s.hd.scale=(.97,)*3;s.skm=skinmat('거북피부')
        v,f=mesh_sdf(headsdf,(-1.05,-1.25,-1.18),(1.05,1.05,1.0),.0165 if q>.8 else .020 if q>.3 else .034);s.hv=v;s.hw=jawW(v);inn=np.exp(-np.clip(cav(v)-.002,0,1)/.010)*(v[:,1]<-.28);col=headcol(v);col=col+(np.array([.165,.050,.038])-col)*np.clip(inn*1.4-.25,0,1)[:,None]
        s.head=attrs(add_mesh('head',v,f,s.skm,col=col,parent=s.hd),v,headbs(v));vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]])
        s.mouth();s.eyemake();s.armsmake(q);s.fxmake();s.hc=[Crit(38.),Crit(38.)];s.hq=[None,None];s.dk=Crit(16.)
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    def mouth(s):
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.46,-.500),(.23,.31,.058)),-ell(P,(0,-.60,-.425),(.018,.35,.04)),.05),(-.4,-1.0,-.7),(.4,-.05,-.35),.017);add_mesh('tongue',tv-JP,tf,mat('혀',(.46,.175,.145),.42,sss=.3,coat=.3),parent=s.jaw)
    # ---------- 눈
    NU,NV,LO=48,22,1.40
    def eyemake(s):
        s.eyes=[];wm=mat('흰자',(.72,.69,.64),.14,coat=.5,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);s.IR=.70;lidm=skinmat('눈꺼풀',22.,.52,.25,.45);ln=mat('눈테',(.040,.026,.014),.45);gl=mat('눈빛',(1,.97,.93),.3,emit=2.2);s.ln=[]
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,s.IR,28);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/s.IR,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),28)
            t=np.linspace(0,.125,8);v,f=lathe([(max(1e-4,ER*1.020*math.sin(k)),ER*1.020*math.cos(k)) for k in t],28);M=np.array((Matrix.Rotation(-.17,3,'Z')@Matrix.Rotation(-.25,3,'X')).to_3x3());v=np.c_[v[:,0],-v[:,2],v[:,1]]@M.T;add_mesh('glint',v,f,gl,parent=e)
            ed=s.edges(-.30,-.55,0,0,sd);uf=s.lid();o=[]
            for k in (1,-1):
                v=s.lidv(k,ed[0 if k>0 else 1]);w=np.tile(np.linspace(0,1,s.NV),s.NU*2);c=mot(v*1.+[sd,0,0],3);c=c+(np.array([.40,.31,.125])-c)*.62;c=c*(1-.42*np.exp(-((w-.62)/.05)**2)-.25*np.exp(-((w-.38)/.05)**2))[:,None];c=c+(np.array([.115,.070,.032])-c)*(ss(.90,1.,w)*.55)[:,None];o.append(attrs(add_mesh('lid',v,uf[0 if k>0 else 1],lidm,col=c,parent=e),v,.55*ss(1.,.75,w)))
            L=[add_mesh('lidln',*tube(s.edge(k,ed[0 if k>0 else 1]),np.full(s.NU,.008),8),ln,parent=e) for k in (1,-1)];s.eyes.append((e,gz,ir,o[0],o[1],sd,L))
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=.35;b.inputs['Specular IOR Level'].default_value=.3;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0]);e[0].position=.0;e[0].color=(.003,.002,.002,1);e[1].position=.55;e[1].color=(.003,.002,.002,1)
        for p,co in ((.61,(.070,.030,.008,1)),(.80,(.235,.115,.026,1)),(.92,(.100,.045,.012,1)),(.98,(.012,.008,.004,1)),(1.,(.02,.013,.01,1))): x=e.new(p);x.color=co
        n.links.new(r.outputs[0],b.inputs['Base Color'])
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
        """눈꺼풀 끝 위도. 어르신 눈: 윗눈꺼풀이 살짝 무겁고 바깥이 처진다. cu>0 눈웃음(∩), 감으면 반드시 만난다"""
        lu=lu+.05*float(ss(-.75,-.25,lu)*ss(.9,.3,lu));u=np.linspace(-1,1,s.NU);o=u*sd;U=.50-(lu+.30)*(.94 if lu>-.30 else .42);Lw=-.62+(ll+.55)*.34;g=np.clip(1-np.abs(u)**2.6/.80,0,1)**.60;mid=-.06-.17*np.clip(o,0,1)**2;arc=cu*(.62*(1-u*u)-.20);t=-tilt*o*(.24 if tilt>0 else .30);el=mid+(Lw-mid)*g+arc*.8+t*.5;eu=mid+(U-mid)*g+arc+t-.12*np.clip(o,0,1)*g;return np.maximum(eu,el+.012),el
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO;top=1.45*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (ER*1.105,ER*1.028):
            R_=R+0*w
            if R>ER*1.05: R_=R_-ER*.035*(w>.97)+ER*.030*np.exp(-((w-.90)/.07)**2)-ER*.030*np.exp(-((w-.62)/.05)**2)-ER*.018*np.exp(-((w-.38)/.05)**2)
            out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def edge(s,k,ed): lo=np.linspace(-1,1,s.NU)*s.LO;R=ER*1.066;return np.stack([R*np.cos(ed)*np.sin(lo),-R*np.cos(ed)*np.cos(lo),R*np.sin(ed)+0*lo],1)
    # ---------- 손: 뭉툭한 손가락 셋 + 엄지, 짧은 뿔 손톱. 손바닥 = +y, 손끝 -z
    PS=1.22
    def fingw(s,P,sd): i=np.clip(np.round(P[:,0]*sd/.112+1),0,2).astype(int);th=(-sd*P[:,0]>.175)|((-sd*P[:,0]>.130)&(P[:,2]>-.19));m=1.-th;return i,ss(-.185,-.255,P[:,2])*m,ss(-.305,-.365,P[:,2])*m
    def curl(s,P,fw,c):
        i,w1,w2=fw;c=np.asarray(c,float)[i];o=P.copy();y=o[:,1];z=o[:,2];a=c*1.35*w2;k,n=np.cos(a),np.sin(a);z1=z+.335;y,z=k*y-n*z1,-.335+n*y+k*z1;b=c*1.30*w1;k,n=np.cos(b),np.sin(b);z1=z+.220;o[:,1]=k*y-n*z1;o[:,2]=-.220+n*y+k*z1;return o
    def armsmake(s,q):
        s.arms=[];hm=skinmat('손피부',16.,.5,.22,.42);r_=.012 if q>.5 else .015 if q>.3 else .024
        for sd in (-1,1):
            h=empty('hand',(0,0,0),s.b);h.scale=(s.PS,)*3;FN=[((.108,-.005,-.20),(.120,-.008,-.325),(.122,.006,-.405)),((.0,-.014,-.21),(.0,-.016,-.350),(.0,.004,-.440)),((-.108,-.005,-.20),(-.120,-.008,-.325),(-.122,.006,-.400))];TH=((-sd*.100,.02,-.07),(-sd*.205,.040,-.165),(-sd*.225,.058,-.245))
            tips=[np.array(p[2])+[0,-.034,-.044] for p in FN]+[np.array(TH[2])+[-sd*.016,-.036,-.034]];nl=lambda P:np.minimum.reduce([ell(P,t,(.034,.020,.040),(.35,0,0)) for t in tips])
            def base(P): d=smin(ell(P,(0,0,-.140),(.180,.112,.165)),ell(P,(0,0,.0),(.178,.178,.178)),.10);d=smin(d,np.minimum.reduce([capl(P,p,(.066,.064,.060)) for p in FN]),.026);d=smin(d,capl(P,TH,(.070,.064,.056)),.05);g=ab(P);d=d+.006*(np.exp(-((P[:,2]+.335)/.010)**2)+np.exp(-((P[:,2]+.31)/.008)**2))*ss(.0,-.05,P[:,1]);return d
            pw=lambda P:smin(base(P),nl(P),.007);v,f=mesh_sdf(pw,(-.33,-.24,-.54),(.33,.24,.235),r_);c=mot(v+[sd*3.,0,0],1);pm=ss(.0,.05,v[:,1])*ss(.02,-.06,v[:,2]);c=c+(np.array([.80,.74,.42])-c)*(.60*pm)[:,None];nm=ss(.010,-.002,nl(v))*(v[:,1]<.03);c=c+(NAIL-c)*nm[:,None];c=c+(WT-c)*(.75*ss(-.20,-.02,v[:,2]))[:,None]
            po=attrs(add_mesh('paw',v,f,hm,col=np.clip(c,.004,.95),parent=h),v+[sd*3.,0,0],(1-nm)*(1-.65*pm));s.arms.append((h,sd,po,v,s.fingw(v,sd)))
    def fxmake(s):
        wa=mat('물',(.42,.74,.97),.06,trans=.20,coat=1,emit=.14);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.80,.02,.015),.3,coat=.6,emit=.12);drop=lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10);dv=mesh_sdf(drop,(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011);s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.b) for _ in range(6)],'heart':[add_mesh('hrt',*hv,re,parent=s.b) for _ in range(6)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.034*np.sin(np.linspace(.35,2.8,16)),12))
        s.fxo['vein']=[add_mesh('vein',*join(vs),an,parent=s.b)]
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for k,par,x,y,z,sc,rz in fx or ():
            if k not in use: continue
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            if par=='h' and k=='tear': x,z=(x*.98,z*.9-.10) if abs(x)<.55 else (x*1.02,z*.9+.02);y=float(s.surf(np.array([x]),np.array([max(z,-.72)]))[0])-.055;sc*=.85
            elif par=='h' and k=='vein': x,z=x*.70,z*.80;y=float(s.surf(np.array([x]),np.array([z]))[0])-.05;sc*=.8
            elif k=='heart': x,z,sc=x*.95,z+.05,sc*.95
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
    def remap(s,o,w):
        """토끼 몸 좌표의 손 자리 → 넓은 거북 몸"""
        x,y,z=o;sd=np.sign(x) or 1;hi=float(ss(-1.35,-.85,z));z2=float(np.interp(z,[-3.4,-2.8,-2.2,-1.6,-1.0,-.4,.1,.6],[-3.05,-2.62,-2.18,-1.72,-1.14,-.54,.0,.45]));return np.array([x*(1.24*(1-hi)+1.20*hi),y*1.18-.05,z2])
    DEF=dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0)),curl=(.25,.25))
    def pose(s,q,T=0.,dt=1/24):
        q={**s.DEF,**{k:v for k,v in q.items() if v is not None}};cv=q['curl'];cv=(cv,cv) if np.isscalar(cv) else cv;cv=[.25 if c is None else float(c) for c in cv];ti=min(q['tilt']);fr=float(ss(.10,.40,1-q['pup'])*ss(-.5,-.1,ti));k=1+q['sq']*(1-.8*fr*(q['sq']>0));s.root.location=(q['x'],0,q['z']*(1-.6*fr));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,0,q['twist'])
        lo=min([h[2] for h in q['hands'] if h is not None]+[0]);bend=.085+.38*float(ss(-2.55,-3.0,lo));s.up.rotation_euler=(bend,q['lean'],0)
        # 놀라거나(동공 축소) 떨거나 움츠리면 목이 등딱지 속으로 쏙, 궁금하면 쑥
        dk=.37*fr+max(0,-q['hz'])*1.0-max(0,q['hz'])*1.6-.10*max(0,-q['ear'])*(1-fr);dk=float(np.clip(s.dk(np.array([dk]),dt)[0],-.10,.39));s.duck=dk
        pit=q['pitch'];pit=pit if pit<0 else pit*(1-.35*max(0,dk)/.39);pit=max(pit,-.30);s.neck.location=(q['hx'],.05-.10*max(0,dk),NKZ-dk);s.neck.rotation_euler=(pit-bend*.85,q['roll']*.9,q['yaw']);s.jaw.rotation_euler=(jv(q['jaw']),0,0);s.fxpose(q['fx']);setv(s.head,face(s.hv,q,s.hw))
        for i,(e,gz,ir,lu,ll,sd,L) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*(1+(q['pup']-1)*.8);R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1));eu,el=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);setv(lu,s.lidv(1,eu));setv(ll,s.lidv(-1,el));[setv(o,tube(s.edge(k_,x),.0085*np.sin(np.linspace(.1,3.04,s.NU))**.5,8)[0]) for o,k_,x in zip(L,(1,-1),(eu,el))]
        pr=q.get('prop')
        for i,(h,sd,po,pv,pw) in enumerate(s.arms):
            hh=q['hands'][i];hd,pole,fc,palm,fd,fk,w=s.hand((sd*1.22,-.42,-2.42) if hh is None else hh,sd,cv[i],q['hx'],-dk,bend);hd=s.remap(hd,w)
            lw=float(ss(-1.45,-1.75,hd[2])*(1-w));hd[1]=hd[1]*(1-lw)+min(hd[1],-.45)*lw                                    # 허리에 짚는 손은 배딱지 옆 앞쪽
            bk=float(ss(-.25,.35,hd[1])*(1-w));hd=hd*(1-bk)+np.array([sd*max(1.30,abs(hd[0])),-.22,max(hd[2],-2.55)])*bk          # 허리 뒤는 등딱지: 옆구리를 짚는다
            hd=hd+w*np.array([sd*.10,-.10,-.50]);sm=s.hc[i](np.r_[hd,fc],dt);hd,fc=sm[:3],np.clip(sm[3:6],0,1.1);setv(po,s.curl(pv,pw,fc))
            S=np.array([sd*.90,-.24,-1.80]);d=hd-S;L=np.linalg.norm(d);l=.75;pl=np.array(pole,float)*[1,.3,1];t=d/L;pl=pl-t*(pl@t);pl/=np.linalg.norm(pl)+1e-6;el=S+d*.5+pl*math.sqrt(max(0,l*l-L*L/4));t=nrm(hd-el);f_=nrm(t*(1-fk)+fd*fk);co=float(np.clip(f_@t,-1,1));lim=math.cos(1.0)
            if co<lim: e_=nrm(f_-t*co);f_=t*lim+e_*math.sin(1.0)
            c0=np.array(s.neck.location)+np.array(Euler(s.neck.rotation_euler).to_matrix())@np.array([0,-.12,1.05]);rr=np.array([.96,1.0,.82])-(0 if pr else .05)+.12*float(ss(.10,.2,abs(q['roll'])))          # 손목~손끝은 큰 머리 겉으로 돌아가고, 짧은 팔이 닿는 데까지만
            if hd[2]>-1.9:
                for _ in range(8):
                    for k_ in (.50,.25,.0): x_=hd+f_*k_;hd=hd+body_push(x_,c0,rr)-x_
                    d=hd-S;L=np.linalg.norm(d);hd=S+d*min(1.,1.52/L)
            z=-Vector(f_);y=Vector(palm);y=y-z*y.dot(z);y=(y+Vector((-sd*.02,.02,.0))).normalized();x=y.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed()@Euler([r*.7 for r in q['hrot'][i]]).to_matrix();Q=M.to_quaternion();Q0=s.hq[i];Q=Q if Q0 is None else Q0.slerp(Q if Q0.dot(Q)>=0 else -Q,1-math.exp(-20*dt));s.hq[i]=Q.copy();h.matrix_basis=Matrix.Translation(Vector(hd))@Q.to_matrix().to_4x4()@Matrix.Scale(s.PS,4)
        s.tl=.38*q['tail'];bpy.context.view_layer.update()
# ---------- 등딱지
SC,SR=np.array([0,.13,-2.24]),np.array([1.56,1.02,1.16])
SEED=np.array([(0,z) for z in (.70,.36,0,-.36,-.70)]+[(sd*.50,z) for sd in (-1,1) for z in (.53,.18,-.18,-.53)],float)
def carapace(res=1.):
    na,nr=int(440*res),int(230*res);A=np.linspace(0,2*np.pi,na,endpoint=False);q=np.linspace(0,1,nr)**.95;Qr,Ar=np.meshgrid(q,A,indexing='ij');U=np.stack([Qr*np.cos(Ar),Qr*np.sin(Ar)],-1).reshape(-1,2)
    wb=np.c_[noise(np.c_[U,0*U[:,0]],6,3,2),noise(np.c_[U,0*U[:,0]+3],6,4,2)]*.012;D=np.linalg.norm((U+wb)[:,None]-SEED[None],axis=2);o=np.argsort(D,1);d1=np.take_along_axis(D,o[:,:1],1)[:,0];d2=np.take_along_axis(D,o[:,1:2],1)[:,0];i=o[:,0];qr=Qr.ravel();an=Ar.ravel();e=(d2-d1)*.5;MR=.835+.012*np.cos(an*4)
    e=np.minimum(e,(MR-qr));mar=qr>MR;nm=24;fa=((an+np.pi/nm)/(2*np.pi/nm))%1;em=np.minimum(np.minimum(fa,1-fa)*2*np.pi/nm*qr,qr-MR);e=np.where(mar,em,e);R=np.where(mar,.075,.17);h=np.clip(e/R,0,1)
    k=np.exp(-((U[:,0])/.028)**2)+.7*np.exp(-((np.abs(U[:,0])-.50-.10*(U[:,1])**2)/.030)**2);k=k*ss(.02,.10,e)*(~mar)
    ring=np.sin(e*2*np.pi/.0235+.8*noise(np.c_[U*1.,0*an],9,8,2))*ss(.012,.03,e)*ss(R*1.,R*.45,e);H=.078*(1-(1-h)**2.4)*np.where(mar,.26,1.)+.0065*ring+.034*k-np.where(mar,.030*ss(1.,.92,qr),.030)*np.exp(-(e/.0085)**2)+.008*noise(np.c_[U,i[:]*.7],7,9,2)
    a=qr*np.pi/2;st=np.sin(a);sc=1+.008*np.exp(-((fa-.5)/.30)**2)*ss(.9,1,qr);zq=np.sin(an);wx=1+.05*ss(.3,-.6,zq);nt=1-(.055*np.exp(-((an-np.pi/2)/.30)**2)+.15*np.exp(-((an-1.5*np.pi)/.18)**2))*ss(.6,1,qr)
    P=np.c_[SR[0]*st*np.cos(an)*wx*sc,SR[1]*np.cos(a)**.92,SR[2]*st*np.sin(an)*sc*nt];N=np.c_[P[:,0]/SR[0]**2,P[:,1]/SR[1]**2,P[:,2]/SR[2]**2];N/=np.linalg.norm(N,axis=1)[:,None];fl=ss(.80,1.,qr)**1.5;P=P+N*H[:,None];rd=np.c_[np.cos(an),0*an,np.sin(an)];P=P+rd*(.085*fl)[:,None];P[:,1]-=.05*fl
    # 색: 짙은 밤색 바탕, 판 가운데 호박색, 부챗살, 이음매 옆 누런 테
    sd=SEED[i];ray_=np.arctan2(U[:,1]-sd[:,1],U[:,0]-sd[:,0]);rn=noise(np.c_[np.cos(ray_)*1.6+i*3.1,np.sin(ray_)*1.6,0*ray_],4.5,12,2);n=noise(np.c_[U*3,0*an],2.2,13);c=np.array([.085,.056,.022])*np.ones((len(U),1));c=c+(np.array([.27,.155,.050])-c)*np.clip(.62*h**1.5+.30*rn*h+.12*n,0,1)[:,None];c=c+(np.array([.115,.105,.036])-c)*(.40*ss(-.1,.6,n))[:,None];c=np.where(mar[:,None],c*.9+np.array([.05,.034,.010])*ss(.90,1.,qr)[:,None],c)
    c=c*(1-.20*(ring<-.2)*ss(.02,.05,e))[:,None];c=c+(np.array([.40,.29,.105])-c)*(.42*np.exp(-((e-.019)/.007)**2))[:,None];c=c+(np.array([.022,.015,.009])-c)*(np.exp(-(e/.0085)**2)*.9)[:,None];c=c+(np.array([.36,.23,.08])-c)*(.35*k)[:,None]
    # 가장자리를 말아 앞면(몸 쪽)으로 닫기
    P=P.reshape(nr,na,3);c=c.reshape(nr,na,3);rim=[];rc=[]
    rk=np.stack([np.cos(A),0*A,np.sin(A)],-1)
    for y,k_ in ((-.030,.004),(-.058,-.010),(-.075,-.035),(-.078,-.070),(-.06,-.13),(-.02,-.22),(.06,-.40),(.12,-.75)): x=P[-1]+rk*k_;x[:,1]=P[-1,:,1]+y;rim.append(x);rc.append(c[-1]*.75+np.array([.15,.10,.04])*.35)
    V=np.concatenate([P,np.array(rim)]).reshape(-1,3)+SC;C=np.concatenate([c,np.array(rc)]).reshape(-1,3);n=nr+len(rim);F=[(i_*na+j,i_*na+(j+1)%na,(i_+1)*na+(j+1)%na,(i_+1)*na+j) for i_ in range(n-1) for j in range(na)];return V,F,np.clip(C,.004,.9)
def shellsdf(P): return smax(ell(P,SC,SR+[.10,.07,.10]),-(P[:,1]-SC[1]+.12),.04)
# ---------- 배딱지: 몸통 겉을 따라 덮는 단단한 판
def plz(P): return (P[:,2]+2.30)/.80
def plast(B,P):
    t=B.trunk(P);x,z=np.abs(P[:,0]),P[:,2];w=np.interp(z,[-3.2,-3.0,-2.8,-2.45,-2.1,-1.8,-1.6,-1.45],[.50,.62,.88,1.12,1.02,.74,.58,.48]);e=smax(x-w,smax(-(z+3.10),z+1.52+.10*np.exp(-(x/.3)**2),.10),.12);return t,smax(e,P[:,1]-.02,.05)
def plgroove(P):
    x,z=np.abs(P[:,0]),P[:,2];k=np.exp(-(P[:,0]/.012)**2)
    for z0,b,p in ((-1.78,-.16,2),(-2.10,.05,2),(-2.42,.02,2),(-2.76,.16,2)): k=np.maximum(k,np.exp(-((z-z0-b*x**p-.012*np.sin(x*9))/.012)**2))
    return k
class Body(nature.Body):
    shell=False
    def __init__(s,nm='turtle'): super().__init__(nm);s.u=np.array([.72,-.10,-.69]);s.u/=np.linalg.norm(s.u);s.E=s.S+s.u*s.L1;s.W=s.E+s.u*s.L1
    def trunk(s,P): return nature.Body.parts(s,P)[0]
    def parts(s,P):
        t,a,l=super().parts(P)
        if s.shell: t=np.minimum(t-.085*ss(.05,-.15,P[:,1]),shellsdf(P))          # 부딪힘 계산에는 딱지까지
        return t,a,l
    def toes(s,P):
        p=s.p;w,L=p['fl'];A=s.A;y=A[1]-L*.34;Q=ab(P);return np.minimum.reduce([ell(Q,(A[0]+.02+x*w,y-L*1.075+.30*abs(x*w),p['fz']+.155),(.062,.060,.055)) for x in (-.70,-.24,.24,.70)])
    def folds(s,P):
        """목 겹주름·팔꿈치·무릎·발목 주름"""
        p=s.p;z=P[:,2];Q=ab(P);n=noise(P,3.5,61,2);t,a,l=s.parts(P);nk=ss(-1.62,-1.45,z)*(a>.02);k=nk*(.5+.5*np.sin((z+.10*n+.10*P[:,1])*2*np.pi/.125))**2
        sa=(Q-s.S)@s.u;ar=(a<np.minimum(t,l)+.02);k=np.maximum(k,ar*np.exp(-((sa-s.L1)/.17)**2)*(.5+.5*np.sin((sa+.03*n)*2*np.pi/.10))**2*.75);k=np.maximum(k,ar*np.exp(-((sa-s.aL+.10)/.10)**2)*(.5+.5*np.sin((sa+.02*n)*2*np.pi/.075))**2*.22)
        lg=(l<np.minimum(t,a)+.02);return np.maximum(k,lg*np.exp(-((z-p['fz']-.52)/.20)**2)*(.5+.5*np.sin((z+.05*n+.1*P[:,1])*2*np.pi/.12))**2*.8)
    def sdf(s,P): d=super().sdf(P);return smin(d+.004,s.toes(P),.03)
    def weights(s,P): w=super().weights(P);z=P[:,2];w['B']=ss(-3.10,-2.72,z)*(1-w['H']);w['N']=ss(-1.66,-1.16,z)*(P[:,1]>-9)*ss(.62,.50,np.hypot(P[:,0],P[:,1]-.05));w['z0']=z;return w
    def skin(s,P,w,J):
        d=J.get('duck',0.);P=P.copy();z=P[:,2];m=np.exp(-((z+1.42)/.17)**2)*w['N']**.5*(1+0*z);k=(max(0,d)*.55-max(0,-d)*.35)*m;P[:,0]*=1+k;P[:,1]=.07+(P[:,1]-.07)*(1+k);return super().skin(P,w,J)
    def color(s,P):
        import cute;t,a,l=s.parts(P);z=P[:,2];c=mot(P+[0,0,-HDZ-NKZ]);bel=ss(.05,-.35,P[:,1])*(~((a<np.minimum(t,l))))*(~((l<np.minimum(t,a))));c=cute.mx(c,cute.TY,.8*np.maximum(bel,ss(-1.75,-1.5,z)*ss(.30,.05,np.abs(P[:,0]))*ss(0,-.2,P[:,1])));nl=ss(.012,-.004,s.toes(P));return np.clip(cute.mx(c,(.86,.80,.62),nl),.004,.95)
        t,a,l=s.parts(P);p=s.p;z=P[:,2];Q=ab(P);c=mot(P+[0,0,-HDZ-NKZ]);sa=(Q-s.S)@s.u;ar=(a<np.minimum(t,l));lg=(l<np.minimum(t,a));bel=ss(.05,-.35,P[:,1])*(~ar)*(~lg);c=c+(OY-c)*(.45*bel)[:,None]
        c=c+(OD*1.15-c)*(.35*lg*ss(p['fz']+.7,p['fz']+.2,z))[:,None];c=c+(WT-c)*(.75*ar*ss(s.aL-.28,s.aL-.05,sa))[:,None];an=np.arctan2(P[:,0],-(P[:,1]-.07));n=noise(P,4,44,2);nk=ss(-1.66,-1.50,z);st=ss(.55,.85,np.sin(np.abs(an)*7.+.5*n+1.2*(z+1.3))+.10*n);c=c+(CR-c)*(.55*st*nk*(np.abs(an)>.35))[:,None];c=c+(OY*1.05-c)*(.55*nk*ss(.7,.2,np.abs(an)))[:,None]
        # 팔·다리 바깥쪽 크림 반점
        sp=ss(.55,.95,noise(P,6.5,47,2)*1.1)*(ar|lg);c=c+(CR*.8-c)*(.34*sp*(1-ar*ss(s.aL-.4,s.aL-.15,sa)))[:,None]
        f=s.folds(P);gr=(ss(.35,.0,f)*(ss(-1.62,-1.45,z)*(~ar)))[:,None];c=c*(1-.38*gr);nl=ss(.012,-.004,s.toes(P));return np.clip(c+(NAIL-c)*nl[:,None],.004,.95)
class Natural(nature.Natural):
    """털 없는 종: nature.Natural 의 자세·손·충돌 계산은 그대로, 몸은 털 대신 피부 재질 + 딱딱한 딱지"""
    def __init__(s,q=1.,wear=None,size=None,cap=False):
        nm=s.nm='turtle';g=s.g=Char(q);s.m=None;s.root=g.root;s.hd=g.hd;s.arms=g.arms;p=nature.BP[nm];s.sz=empty('size');z=size or p['size'];s.sz.scale=(z,)*3;g.root.parent=s.sz;s.hs=[a[0] for a in g.arms];B=s.B=Body()
        r=.024 if q>.8 else .030 if q>.3 else .055;v,f=mesh_sdf(B.sdf,(-2.5,-1.35,p['fz']-.1),(2.5,1.2,p['nz']+.40),r);s.v=v;s.wv=B.weights(v);col=B.color(v);nl=ss(.012,-.004,B.toes(v));s.o=attrs(add_mesh('nbody',v,f,g.skm,col=col,parent=g.root),v,1-nl)
        # 등딱지·배딱지·꼬리: 몸통 뼈(g.b)에 붙어 통째로만 움직인다
        sm=mat('등딱지',rough=.40,attr='Col',spec=.45,coat=.22,bump=[('noise',26,.18,.010),('noise',110,.10,.003)]);sm.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.22;V,F,C=carapace(1. if q>.3 else .4);s.shell=add_mesh('shell',V,F,sm,col=C,parent=g.b)
        f_=lambda P:(lambda te:smax(np.abs(te[0]-.010)-.070+.022*plgroove(P),te[1],.055))(plast(B,P));V,F=mesh_sdf(f_,(-1.5,-1.35,-3.2),(1.5,.12,-1.35),.017 if q>.3 else .04);k=plgroove(V);n=noise(V,3,51);n2=noise(V*np.array([1,1,2.5]),9,52,2);e=plast(B,V)[1]
        C=np.array([.47,.355,.185])*(1+.07*n2)[:,None];C=C+(np.array([.25,.150,.065])-C)*(.55*ss(.1,.8,n+.4*n2)+.45*ss(-.16,-.02,e))[:,None];C=C+(np.array([.22,.135,.050])-C)*(.70*k)[:,None];pm=mat('배딱지',rough=.42,attr='Col',spec=.42,coat=.12,sss=.08,bump=[('noise',14,.16,.012),('noise',90,.10,.003)]);s.plas=add_mesh('plastron',V,F,pm,col=np.clip(C,.004,.95),parent=g.b)
        t=np.linspace(0,1,26);c=bez([(0,.0,-3.10),(0,.15,-3.28),(0,.55,-3.36),(0,1.14,-3.54)],26);rr=.155*(1-t)**.6+.010;tv,tf=tube(c,(rr[:,None]*(1+.05*np.sin(t*38))[:,None])*np.ones(32),32);s.tp=empty('tail',(0,.0,-3.10),g.b);s.tv=tv-np.array([0,.0,-3.10]);s.tt=np.repeat(t,32);s.to=attrs(add_mesh('tailm',s.tv,tf,g.skm,col=mot(tv,2),parent=s.tp),tv,1.)
        g.pose(act.base(0,**act.idle(0,3)),T=0,dt=.1);bpy.context.view_layer.update();s.sz.location=(0,0,-5.2-(np.array(g.root.matrix_world)@np.array([0,0,p['fz'],1]))[2]);bpy.context.view_layer.update();grip.measure(s);s.hsv=[(lambda v:v[::max(1,len(v)//900)])(grip.verts(s.hobj(i),s.hobj(i))) for i in (0,1)];s.ear_z=-.24;s.cheek=.10;s.cl=[];s.cov=[];B.shell=True
    def elbow(s,S1,d,L,sd,up):                                 # 팔꿈치는 등딱지가 막는 뒤가 아니라 옆·아래로
        l=s.B.L1*max(1.,L/(s.B.aL*.995));hh=math.sqrt(max(1e-4,l*l-(L/2)**2));pole=np.array([sd*.95,-.12,-.60+.3*up]);pole-=d*(pole@d);pole/=np.linalg.norm(pole);return S1+d*L/2+pole*hh,l
    def settle(s,q,J,one):
        for _ in range(6):
            f_=not q.get('prop') and grip.face(s)
            if not grip.apart(s,.03,one) and not f_: return J
            J=s.J=s.joints(q)
        grip.apart(s,.03,one);return J
    def joints(s,q):
        J=super().joints(q);g=s.g;l=np.array(g.neck.location);na,nn=nature.aa(np.array(Euler(g.neck.rotation_euler).to_matrix()));J['neck']=dict(p=np.array([0,.05,NKZ]),r=(na,nn),t=l-np.array([0,.05,NKZ]));J['breath']*=.35;J['duck']=g.duck;return J
    def pose(s,q,T=0.,dt=1/24):
        g,B=s.g,s.B;up=bpy.context.view_layer.update;g.pose(q,T=T,dt=dt);up();grip.hold(s,q);up();grip.limit(s,T,dt);pr=q.get('prop');one=pr[1] if pr else None;two=pr and pr[0] in('phone','cup','money')
        if not two: grip.apart(s,one=one)
        J=s.J=s.joints(q);up();J=s.settle(q,J,one) if not two else J;up();grip.wrist(s,J,70 if pr else 58)
        for n_ in range(6):                                    # 손목을 편 뒤 다시 얼굴에 닿으면 손을 비키고 팔을 다시 푼다
            if pr or not grip.face(s): break
            up();J=s.J=s.joints(q);up();grip.wrist(s,J,58+2.5*n_);up()
        vv=B.skin(s.v,s.wv,J);setv(s.o,vv);grip.plant(s,vv,max(0.,q.get('z',0)))
        k=s.tt**1.3;v=s.tv.copy();a=k*g.tl;y=v[:,1].copy();v[:,1]=y*np.cos(a)-v[:,0]*np.sin(a);v[:,0]=v[:,0]*np.cos(a)+y*np.sin(a);v[:,2]+=.05*k*math.sin(T*2.1);setv(s.to,v)
