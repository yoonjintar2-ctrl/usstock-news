"""곰 삼촌 — 푸근한 중년 갈색곰. 파란 등산 재킷(남색 요크·후드), 카고 바지, 가죽 등산화. 호랑이와 같은 리그(Char.pose)."""
from zoo import *
DK=np.array([.055,.0175,.0070]);MD=np.array([.190,.066,.0245]);LT=np.array([.36,.150,.064]);TN=np.array([.62,.34,.145]);BRW=np.array([.022,.0075,.0030])
BL=(.009,.125,.47);NV=(.016,.032,.098);TR=(.034,.057,.118);KN=(.034,.037,.052)
HS=.90;HZ=.55;FT=5.20;HIP=-2.85                          # 머리 배율·머리 중심 높이·발바닥·허리 축 (기준 그림 실측: 머리 24%, 상의 37%, 다리 31%)
# ---------- 머리 조각
EY=(.375,-.715,.10);ER=.205
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
def headsdf(P):
    Q=ab(P);d=ell(Q,(0,.08,.14),(.90,.90,.87));d=smin(d,ell(Q,(.44,-.12,-.32),(.49,.60,.53)),.28)
    d=smin(d,ell(Q,(0,-.80,-.02),(.21,.36,.22)),.18);d=smin(d,ell(Q,(.36,-.70,.40),(.30,.17,.12)),.16)
    d=smax(d,-ell(Q,(EY[0]+.01,EY[1]-.10,EY[2]),(.225,.21,.205)),.08)
    d=smin(d,ell(Q,(0,-.80,-.38),(.46,.50,.41)),.10);d=smin(d,ell(Q,(.17,-1.0,-.37),(.27,.28,.20)),.10);d=smin(d,ell(Q,(0,-.76,-.70),(.32,.40,.20)),.12)
    d=d+.020*np.exp(-(Q[:,0]/.018)**2)*ss(-1.0,-1.1,P[:,1])*ss(-.26,-.32,P[:,2])      # 인중
    return smax(d,-cav(P),.035)
def zcut(x): return -.555+.16*np.clip(x,0,.5)**1.3
def cav(P): x=np.abs(P[:,0]);return np.maximum(np.maximum(np.abs(P[:,2]-zcut(x))-.055*np.clip(1.15-x/.40,0.02,1),P[:,1]+.38),x-.455)
JP=np.array([0,-.12,-.47])
def jawW(P): x=np.abs(P[:,0]);zc=zcut(x);return ss(-.25,-.62,P[:,1])*ss(zc+.035,zc-.035,P[:,2])*ss(.62,.34,x)
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def face(P,q,W=None):
    """표정 변형. q: jaw 0~1 smile -1~1 brow(L,R) tilt(L,R) puff"""
    o=P.copy();w=jawW(P) if W is None else W;a=-.138+q['jaw']*.575;c,s=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-s*z;o[:,2]=JP[2]+s*y+c*z
    for sd,i in ((-1,0),(1,1)):
        g=G(P,(sd*.36,-.84,-.49),(.17,.30,.15));o+=g[:,None]*np.array([sd*.10,.05,.20])*q['smile']
        g=G(P,(sd*.56,-.62,-.14),(.26,.3,.17));o+=g[:,None]*np.array([sd*.03,-.05,.07])*max(0,q['smile'])
        g=G(P,(sd*.40,-.80,.45),(.27,.45,.15));o[:,2]+=g*.13*q['brow'][i];inn=np.clip((.40-sd*P[:,0])/.22,-1,1);inn=np.where(inn<0,inn*(.40 if q['tilt'][i]<0 else 1.),inn);o[:,2]+=g*inn*.11*q['tilt'][i];o[:,1]-=g*.03*abs(q['tilt'][i])
        g=G(P,(sd*.54,-.62,-.32),(.3,.35,.25));o[:,0]+=sd*g*.12*q['puff'];o[:,1]-=g*.05*q['puff']
    return o
def muz(P):                                             # 주둥이(밝은 털) 정도 0~1
    d=ell(ab(P),(0,-.98,-.43),(.47,.52,.45));return ss(.035,-.045,d+.02*noise(P,9,4))*ss(-.42,-.62,P[:,1])
def headcol(P):
    x=np.abs(P[:,0]);y=P[:,1];z=P[:,2];n1=noise(P,3.4,3);n2=noise(P*np.array([1,1,.5]),15,4)
    c=DK+(MD-DK)*ss(-.75,.30,.55*n1+.55*n2+.20*z)[:,None];c=c+(LT-c)*(.90*ss(.0,.70,.6*n2+.5*n1+.25*ss(-.2,-.7,y)))[:,None]
    e=np.hypot(x-EY[0],z-EY[2]);c=c+(LT*1.05-c)*(.55*ss(.36,.24,e)*ss(-.4,-.6,y))[:,None];c=c+(DK-c)*(.45*ss(-.45,-.85,z)*ss(-.9,-.6,y))[:,None]
    m=muz(P);c=c+(TN*(1+.10*n1)[:,None]-c)*m[:,None];return c
def headlen(P):
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=np.full(len(P),.190);L+=.20*ss(.50,.88,x)*ss(.30,-.15,z)*ss(-.75,-.25,y);L+=.13*ss(-.5,-.85,z)*ss(-.75,-.5,y);L+=.05*ss(.6,.95,z)
    L*=1-.45*ss(-.45,-.85,y)*ss(-.7,-.3,z);e=np.hypot(x-EY[0],z-EY[2]);L*=1-.60*ss(.36,.23,e)*ss(-.3,-.5,y);m=muz(P);return np.maximum(L*(1-m)+.034*m,.028)
def headflow(P): x=np.abs(P[:,0]);c=np.array([0,-1.15,-.05]);F=P-c;F[:,0]*=1.2;F[:,2]+=-.40*ss(.45,.9,x);F[:,2]-=.8*ss(-.45,-.7,P[:,2]);return F
def ray(f,o,d,t1=3.,n=1500):                            # 바깥 o 에서 d 쪽으로 첫 표면
    o=np.array(o,float);d=np.array(d,float);d/=np.linalg.norm(d);t=np.linspace(0,t1,n);v=f(o+t[:,None]*d);i=int(np.argmax(v<0));return o+t[i]*d
# ---------- 천: 정점 실수 속성 k(색 경계 거리) k2(봉제선 거리) l(박음질 진행)
def fattr(o,**k):
    for n,v in k.items(): a=o.data.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',np.asarray(v).astype('f').ravel())
def cloth(name,A,B,rough=.62,stitch=(.35,.42,.55),weave=.10,sheen=.18):
    m=mat(name,A,rough,sheen=sheen,bump=[('noise',7,.22,.035),('noise',150,weave,.004)],spec=.35);nt=m.node_tree;N=nt.nodes;b=N['Principled BSDF']
    def mt(op,a,c=None,d=None):
        x=N.new('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,c,d)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: nt.links.new(v,x.inputs[i])
        return x.outputs[0]
    def at(n): x=N.new('ShaderNodeAttribute');x.attribute_name=n;return x.outputs['Fac']
    def mix(f,a,c):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';nt.links.new(f,x.inputs[0])
        for i,v in ((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: nt.links.new(v,x.inputs[i])
        return x.outputs[2]
    k,k2,l=at('k'),at('k2'),at('l');col=mix(mt('GREATER_THAN',k,0.),A,B);seam=mt('LESS_THAN',mt('MINIMUM',mt('ABSOLUTE',k),mt('ABSOLUTE',k2)),.0075)
    dash=mt('GREATER_THAN',mt('FRACT',mt('MULTIPLY',l,22.)),.32);st=mt('MULTIPLY',dash,mt('LESS_THAN',mt('ABSOLUTE',mt('SUBTRACT',mt('MINIMUM',mt('ABSOLUTE',k),mt('ABSOLUTE',k2)),.034)),.0045))
    dk=N.new('ShaderNodeMix');dk.data_type='RGBA';dk.blend_type='MULTIPLY';nt.links.new(seam,dk.inputs[0]);nt.links.new(col,dk.inputs[6]);dk.inputs[7].default_value=(.22,.22,.25,1)
    lt=N.new('ShaderNodeMix');lt.data_type='RGBA';lt.blend_type='ADD';nt.links.new(mt('MULTIPLY',st,.10),lt.inputs[0]);nt.links.new(dk.outputs[2],lt.inputs[6]);lt.inputs[7].default_value=(*stitch,1);nt.links.new(lt.outputs[2],b.inputs['Base Color']);return m
def rid(P,f,seed,oc=2): return np.clip(1-np.abs(noise(P,f,seed,oc))*2.6,0,1)**1.6      # 접힌 주름 능선
def groove(k,w=.016): return np.exp(-(k/w)**2)
def grid(n,m,flip=False): f=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n-1) for j in range(m)];return [x[::-1] for x in f] if flip else f
def sdbox(x,y,cx,cy,w,h,r): qx=np.abs(x-cx)-w+r;qy=np.abs(y-cy)-h+r;return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
# ---------- 재킷 몸통
ZB=-2.68;ZR=np.array([-.02,-.12,-.22,-.35,-.5,-.7,-.9,-1.3,-1.8,-2.3,-2.55,-2.68]);RR=np.array([.50,.55,.64,.80,.91,.965,.99,1.015,1.04,1.06,1.055,1.03])
def Rz(z): return np.interp(-z,-ZR,RR)
def neckz(th): t=np.clip(th/.95,0,1);return -.80+.64*(t*(1.25-.25*t))+.06*ss(1.0,2.4,th)      # 목둘레(V) 높이. th=정면에서 잰 각
def dep(P): P[:,1]=P[:,1]*np.where(P[:,1]<0,.86,.80)+.10-.10*np.exp(-((P[:,2]+1.75)/.75)**2)*ss(.1,-.7,P[:,1]);return P
def jack(A,Z,out=0.,wr=True):
    """각 A, 높이 Z, 바깥으로 out → 재킷 표면"""
    A,Z=np.broadcast_arrays(np.asarray(A,float),np.asarray(Z,float));R=Rz(Z)*(1+.030*np.cos(4*(A-math.pi/4))*-1*ss(-.6,-1.2,Z));sh=A.shape;P=np.stack([np.cos(A)*R,np.sin(A)*R,Z],-1).reshape(-1,3)
    if wr:
        z=P[:,2];x=np.abs(P[:,0]);arm=ss(.55,.95,x)*np.exp(-((z+1.05)/.45)**2);low=ss(-1.7,-2.45,z)*ss(-2.62,-2.5,z);w=.030*(rid(P*np.array([1,1,2.1]),2.6,21)-.35)+.040*arm*(rid(P*np.array([1.4,1,1.0])+P[:,[2,0,1]]*.9,4.2,5)-.3)+.030*low*(rid(P*np.array([2.2,2.2,.6]),4.6,8)-.3)+.014*(rid(P*np.array([1,1,1.6]),7,9)-.3)
        w-=.022*groove(z-YK,.02);fz=np.abs(P[:,0])*ss(0,-.3,P[:,1])+9*(P[:,1]>0);w*=.35+.65*ss(.05,.22,fz);w-=.016*groove(z+2.55,.018)
        n=np.hypot(P[:,0],P[:,1])[:,None];P[:,:2]*=1+w[:,None]/n
    n=np.hypot(P[:,0],P[:,1])[:,None];P[:,:2]*=1+np.broadcast_to(np.asarray(out,float),sh).reshape(-1,1)/n;return dep(P).reshape(*sh,3)
YK=-.88
def zipline(xs,zs,out): return np.array([jack(-math.pi/2+math.asin(min(.99,x/Rz(z))),z,out,False) for x,z in zip(xs,zs)]).reshape(-1,3)
# ---------- 바지·신발
def legc(z): z=-z;K=[2.45,3.2,3.85,4.3,4.5,4.62];return np.interp(z,K,[.44,.515,.55,.59,.605,.61]),np.interp(z,K,[.06,.06,.03,.07,.08,.08]),np.interp(z,K,[.45,.485,.425,.40,.41,.375]),np.interp(z,K,[.56,.55,.47,.44,.45,.40])
def bootup(P):                                          # 발목 기준 좌표, 앞=-y
    d=smin(ell(P,(0,-.50,-4.98),(.365,.46,.30)),ell(P,(0,.10,-4.86),(.33,.40,.40)),.22);sh=np.hypot(P[:,0]/1.0,(P[:,1]-.08)/1.12)-.315;d=smin(d,smax(sh,np.abs(P[:,2]+4.72)-.26,.06),.10)
    d=d-.030*np.exp(-((P[:,2]+4.50)/.05)**2);return smax(d,-(P[:,2]+5.08),.02)
def bootsole(P):
    q=np.c_[P[:,:2],np.zeros(len(P))];p=smin(ell(q,(0,-.52,0),(.405,.50,1.)),ell(q,(0,.12,0),(.355,.42,1.)),.25);a=np.arctan2(P[:,1]+.2,P[:,0]);tr=.020*ss(-.1,.35,np.sin(a*26))*ss(-5.06,-5.10,P[:,2]);up=.10*ss(-.70,-1.0,P[:,1])
    return smax(p+tr,np.maximum(P[:,2]+5.065-up,-(P[:,2]+FT)),.03)
def body_push(p,c,r):                                   # 타원체 안으로 들어간 점을 앞/바깥으로
    d=(p-c)/r;n=np.linalg.norm(d);return p if n>=1 else c+d/max(n,1e-3)*r
class Char:
    def __init__(s,q=1.):
        s.root=empty('root');s.up=empty('up',(0,.1,HIP),s.root);s.b=empty('b',(0,-.1,-HIP),s.up);s.nz=HZ-.92*HS;s.neck=empty('neck',(0,.05,s.nz),s.b);s.neck.scale=(HS,)*3
        s.hd=empty('head',(0,-.10,.92),s.neck);v,f=mesh_sdf(headsdf,(-1.35,-1.5,-1.15),(1.35,1.2,1.2),.027/(1 if q>.5 else .7));s.hv=v;s.hw=jawW(v)
        inn=np.exp(-np.clip(cav(v)-.0,0,1)/.018)*(v[:,1]<-.36);col=headcol(v)*(.6+.3*muz(v))[:,None];col=col+(np.array([.13,.016,.018])-col)*np.clip(inn*1.3,0,1)[:,None];s.head=add_mesh('head',v,f,mat('피부',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        ms=lambda P:(cav(P)>.03)*(ell(ab(P),EY,(ER*.98,)*3)>.012)*(ell(P,(0,-1.29,-.20),(.21,.14,.14))>0);dens=lambda P:ms(P)*(1+1.8*ss(-.3,-.8,P[:,1])+2.6*muz(P))
        s.fur=Fur('hfur',v,f,int(190000*q),headlen,headcol,headflow,s.hd,mask=dens,rad=.0036/q**.5,clump=.78,curl=.20,lie=lambda P:.56+.20*ss(-.5,-.9,P[:,1]));s.fw=jawW(s.fur.P)
        # 눈썹: 도톰한 털 능선
        s.brows=[]
        for sd in (-1,1):
            t=np.linspace(0,1,16);bx=.20+.35*t;bz=.505-.150*t**1.4+.035*np.sin(t*3.1);c=np.array([ray(headsdf,(sd*x,-1.6,z),(0,1,0)) for x,z in zip(bx,bz)]);rr=.044*np.sin(np.pi*np.clip(.10+.86*t,0,1))**.5*(1-.25*t)
            def bs(P,c=c,rr=rr): d=np.linalg.norm(P[:,None]-c[None],axis=2)-rr[None];return d.min(1)
            v2,f2=mesh_sdf(bs,c.min(0)-.1,c.max(0)+.1,.016);o=add_mesh('brow',v2,f2,mat('눈썹',(.012,.005,.002),.8),parent=s.hd);fr=Fur('bfur',v2,f2,int(9000*q),lambda P:.062+0*P[:,0],lambda P:BRW+0*P,lambda P,sd=sd:np.array([sd*1.,0,-.12])+0*P,s.hd,rad=.0044/q**.5,seed=70+sd,lie=.78,clump=.5);s.brows.append((o,v2,fr))
        # 귀
        s.ears=[]
        for sd in (-1,1):
            e=empty('ear',(sd*.645,.10,.66),s.hd);b=lambda P,sd=sd:smax(ell(P,(sd*.09,.02,.17),(.285,.17,.29),(0,sd*.42,0)),-ell(P,(sd*.09,-.17,.18),(.19,.16,.20),(0,sd*.42,0)),.06);v2,f2=mesh_sdf(b,(-.7,-.4,-.35),(.7,.4,.75),.024)
            ic=lambda P,sd=sd:(ss(.02,-.03,P[:,1]+.10*np.hypot(P[:,0]-sd*.09,P[:,2]-.17))*ss(.25,.19,np.hypot((P[:,0]-sd*.09)*1.05,P[:,2]-.17)))[:,None];cf=lambda P,sd=sd:(lambda c:c+(LT*1.1-c)*ic(P)*.55)(DK+(MD-DK)*ss(-.5,.4,noise(P,8,6))[:,None])
            add_mesh('ear',v2,f2,mat('귀',rough=.7,attr='Col',spec=.2),col=np.where(ic(v2)>.5,np.array([.16,.06,.03]),MD*.5),parent=e);fr=Fur('efur',v2,f2,int(20000*q),lambda P:.085+.03*ic(P)[:,0],cf,lambda P:P-np.array([.0,.0,-.2]),e,rad=.0042/q**.5,seed=5+sd);s.ears.append((e,fr,sd))
        # 코(크고 검고 반들반들)
        def nose(P): Q=ab(P);d=smin(ell(Q,(.080,-1.29,-.155),(.135,.105,.088)),ell(P,(0,-1.27,-.225),(.115,.095,.100)),.09);d=smax(d,-ell(Q,(.105,-1.395,-.205),(.038,.055,.027)),.02);return d+.012*np.exp(-(Q[:,0]/.012)**2)*ss(-.19,-.23,P[:,2])
        v2,f2=mesh_sdf(nose,(-.33,-1.5,-.42),(.33,-1.05,.05),.010);add_mesh('nose',v2,f2,mat('코',(.012,.009,.009),.30,bump=[('noise',60,.22,.008)],coat=.75),parent=s.hd)
        # 입속
        s.jaw=empty('jaw',tuple(JP),s.hd);tv,tf=mesh_sdf(lambda P:smax(ell(P,(0,-.68,-.620),(.22,.38,.080)),-ell(P,(0,-.80,-.55),(.02,.4,.05)),.05),(-.4,-1.2,-.8),(.4,-.1,-.3),.018);add_mesh('tongue',tv-JP,tf,mat('혀',(.58,.13,.13),.38,sss=.3,coat=.3),parent=s.jaw)
        tm=mat('이',(.88,.84,.74),.22,coat=.4,sss=.1)
        for x in (-.125,-.075,-.025,.025,.075,.125):
            y=-1.165+2.0*x*x;tv,tf=mesh_sdf(lambda P:ell(P,(0,0,0),(.029,.017,.034)),(-.05,-.03,-.05),(.05,.03,.05),.006);add_mesh('t',tv+np.array([x,y,-.488+.5*x*x]),tf,tm,parent=s.hd)
        # 눈
        s.eyes=[];s.lash=[];wm=mat('흰자',(.90,.88,.85),.12,coat=.6,sss=.15);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im)
        lidm=mat('눈꺼풀',(.085,.033,.014),.75,sheen=.4,bump=[('noise',38,.5,.02)])
        for sd in (-1,1):
            e=empty('eye',(sd*EY[0],EY[1],EY[2]),s.hd);a=np.linspace(0,math.pi,40);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],64);v=v[:,[0,2,1]];gz=empty('gaze',(0,0,0),e);add_mesh('ball',v,[x[::-1] for x in f],wm,parent=gz)
            th=np.linspace(0,.62,26);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],64);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/.62,64).astype('f'));s.ith=np.repeat(th,64);s.iph=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),26)
            v,f=lathe([(ER*1.055*math.sin(t),ER*1.055*math.cos(t)) for t in np.linspace(1.36,2.9,24)],64);add_mesh('cup',np.c_[v[:,0],-v[:,2],v[:,1]],f,lidm,parent=e)      # 눈알 옆·뒤를 덮는 살(옆모습에서 흰자 안 보이게)
            up=s.lid(1);lo=s.lid(-1);lu=add_mesh('lidU',up[0],up[1],lidm,parent=e);ll=add_mesh('lidL',lo[0],lo[1],lidm,parent=e);s.eyes.append((e,gz,ir,lu,ll,sd,s.lidfur(e,sd,q)))
            v,f=tube(s.lashc(up[0]),np.full(s._l[0],.012),8);s.lash.append(add_mesh('lash',v,f,mat('속눈썹선',(.012,.006,.004),.6),parent=e))
        s.body(q);s.legsmake(q);s.fxmake();b=bpy.data.materials['물'].node_tree.nodes['Principled BSDF'].inputs;b['Transmission Weight'].default_value=.55;b['Emission Color'].default_value=(.55,.80,1,1);b['Emission Strength'].default_value=.12
    def iris(s,m):
        n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
        r=n.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='ir';n.links.new(at.outputs['Fac'],r.inputs[0])
        e[0].position=.0;e[0].color=(.004,.003,.003,1);e[1].position=.60;e[1].color=(.004,.003,.003,1)
        for p,co in ((.64,(.060,.022,.007,1)),(.80,(.19,.070,.018,1)),(.92,(.055,.020,.007,1)),(.97,(.015,.007,.004,1)),(1.,(.03,.02,.015,1))): q=e.new(p);q.color=co
        n.links.new(r.outputs[0],b.inputs['Base Color'])
    def lid(s,k):
        nu,nv=40,14;R0,R1=ER*1.035,ER*1.10;s._l=(nu,nv);v=np.zeros((nu*nv*2,3));f=[]
        for a in range(nu-1):
            for b in range(nv-1): i=a*nv+b;f.append((i,i+nv,i+nv+1,i+1) if k>0 else (i,i+1,i+nv+1,i+nv));j=i+nu*nv;f.append((j,j+1,j+nv+1,j+nv) if k<0 else (j,j+1,j+nv+1,j+nv))
        for a in range(nu-1): i=a*nv+nv-1;j=i+nu*nv;f.append((i,i+nv,j+nv,j))
        return v+1e-3*rs.normal(size=v.shape),f
    def lashc(s,v): nu,nv=s._l;p=v.reshape(2,nu,nv,3)[0][:,-1];return p*(ER*1.085/(np.linalg.norm(p,axis=1)[:,None]+1e-9))      # 윗눈꺼풀 가장자리 선
    meet=0.;cuv=0.                                       # 두 눈꺼풀이 만나는 정도(감김)·그 선의 휨
    def lidv(s,k,close,curve,tilt):
        """k 1 위/-1 아래. close: 위 -1(활짝)~1(완전히 감음). curve>0 눈웃음(∩), tilt 안쪽이 내려감(화남)"""
        nu,nv=s._l;u=np.linspace(-1,1,nu)[:,None];w=np.linspace(0,1,nv)[None];lon=u*1.42;m=s.meet;cc=s.cuv
        edge=(.78-.90*(close+1)/2*1.12 if k>0 else -.80+.62*(close+1)/2);edge=edge+(.07+.30*(.45-u*u) if k>0 else -.26*(.45-u*u))+curve*(.42*(1-u*u)-.12)+tilt*u*.30;edge=edge*(1-m)+m*(-.16+cc*(.42*(1-u*u)-.12)+(-.035 if k>0 else -.01));cn=.97*ss(.50,1.,np.abs(u))**1.5;edge=edge*(1-cn)+cn*(-.10-tilt*u*-.12+(-.02 if k>0 else .0));top=(1.45 if k>0 else -1.45);lat=top+(edge-top)*w
        out=[]
        for R in (ER*1.09,ER*1.035): 
            R_=R-(ER*.035)*(w>.97)*(R>ER*1.05);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def lidfur(s,e,sd,q):
        out=[]
        for k in (1,-1):
            v=s.lidv(k,.9,0,0);f=np.array(s.lid(k)[1]);f=f[:39*13*2:2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a=v[tr];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if (nr*a.mean(1)).sum()<0: tr=tr[:,::-1]
            col=lambda P,k=k:(MD*.85+LT*.22)*(1+.35*noise(P,14,6))[:,None]
            fr=Fur('lid',v,tr,int(11000*q),lambda P:.055+0*P[:,0],col,lambda P,k=k:np.array([sd*.55,0,.75*k])+0*P,e,rad=.0036/q**.5,seed=60+k+sd,lie=.72,clump=.25);n=len(fr.P);nu,nv=s._l
            lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));ed=s.lidv(k,.9,0,0).reshape(2,nu,nv,3)[0];le=np.arcsin(np.clip(ed[:,-1,2]/np.linalg.norm(ed[:,-1],axis=1),-1,1));ul=np.linspace(-1,1,nu)*1.42;eg=np.interp(lon,ul,le);top=1.45*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,1);fr.lon=lon;fr.lat=lat;fr.k=k;fr.ul=ul;out.append(fr)
        return out
    def lidfurpose(s,fr,close,curve,tilt):
        nu,nv=s._l;ed=s.lidv(fr.k,close,curve,tilt).reshape(2,nu,nv,3)[0];le=np.arcsin(np.clip(ed[:,-1,2]/np.linalg.norm(ed[:,-1],axis=1),-1,1));eg=np.interp(fr.lon,fr.ul,le);top=1.45*fr.k;lat=top+(eg-top)*fr.w;R=ER*1.09
        P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None]
        fr.write(P,D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c))
    def att(s,o,v): s.brm.append((o,v))                  # 숨쉴 때 몸통과 같이 움직이는 부속
    def body(s,q):
        s.brm=[];s.jm=cloth('재킷',BL,NV,.55);nvm=cloth('남색천',NV,NV,.60);zt=mat('지퍼테이프',(.010,.017,.045),.7);me=mat('지퍼쇠',(.045,.05,.065),.32,metal=.8)
        nz,na=230,380;A=np.linspace(0,2*np.pi,na,endpoint=False);th=np.abs((A+np.pi/2+np.pi)%(2*np.pi)-np.pi);z0=neckz(th);u=np.linspace(0,1,nz)[:,None];Z=z0+(ZB-z0)*u;v=jack(np.broadcast_to(A,Z.shape),Z)
        e1=jack(A,np.full(na,ZB-.035),-.03,False);e2=jack(A,np.full(na,ZB-.02),-.12,False);v=np.concatenate([v.reshape(-1,3),e1,e2,e2*np.array([.6,.6,1])+np.array([0,.03,.25])]);n=nz+3;s.bo=add_mesh('torso',v,grid(n,na),s.jm,parent=s.b)
        Zc=np.r_[Z.ravel(),np.full(3*na,ZB)];Ac=np.r_[np.broadcast_to(A,Z.shape).ravel(),np.tile(A,3)];side=np.abs(np.abs((Ac+np.pi/2+np.pi)%(2*np.pi)-np.pi)-np.pi/2)*1.0;fattr(s.bo,k=Zc-YK,k2=np.minimum(np.abs(Zc+2.55),side+9*(Zc>YK)),l=np.where(side<.06,Zc,Ac));s.att(s.bo,v)
        # 가운데 지퍼 + 바람막이 여밈
        zz=np.linspace(-.80,ZB-.01,90)
        for w,out,m_ in ((.034,.012,zt),):
            L_=np.array([jack(-np.pi/2+x/Rz(zz),zz,o_,False) for x,o_ in ((-w*1.5,-.03),(-w*1.3,out),(-w*.3,out+.006),(w*.3,out+.006),(w*1.3,out),(w*1.5,-.03))]).transpose(1,0,2);v=L_.reshape(-1,3);f=[(i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j) for i in range(89) for j in range(5)];s.att(add_mesh('ztape',v,f,m_,parent=s.b),v)
        tv,tf=[],[];
        for i,z in enumerate(np.linspace(-.82,ZB+.01,88)):    # 지퍼 이빨
            c=jack(-np.pi/2+(.006 if i%2 else -.006),z,.022,False).reshape(3);bx=np.array([(x,y,w) for x in (-.013,.013) for y in (-.009,.009) for w in (-.0055,.0055)])+c;k=len(tv)*8;tv.append(bx);tf+=[tuple(k+j for j in t) for t in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
        tv=np.concatenate(tv);s.att(add_mesh('teeth',tv,tf,me,smooth=False,parent=s.b),tv)
        def pull(c,rx=0,sc=1.):
            for (o_,r_) in (((0,-.012,0),(.034,.022,.045)),((0,-.030,-.13),(.024,.012,.085))): v,f=mesh_sdf(lambda P:smax(ell(P,(0,0,0),r_),np.abs(P[:,1])-.012,.01),-np.array(r_)*1.3,np.array(r_)*1.3,.007);v=v@np.array(Euler((0,rx,0)).to_matrix()).T*sc+c+np.array(Euler((0,rx,0)).to_matrix())@np.array(o_)*sc;s.att(add_mesh('pull',v,f,me if o_[2]==0 else zt,parent=s.b),v)
        pull(jack(-np.pi/2,-.86,.035,False).reshape(3))
        for sd in (-1,1):                                    # 옆주머니 지퍼(비스듬)
            zs=np.linspace(-1.50,-2.25,40);xs=.80+.10*np.linspace(0,1,40)
            for w,o_,m_ in ((.036,.012,zt),(.013,.040,me)): c=zipline(xs,zs,o_);c[:,0]*=sd;v,f=tube(c,np.full(40,w)*np.sqrt(np.clip(np.sin(np.linspace(.12,3.02,40))*4,0,1)),10);s.att(add_mesh('pz',v,f,m_,parent=s.b),v)
            c=zipline(xs[:1],zs[:1],.055)[0]*np.array([sd,1,1]);pull(c,-sd*.10,.75)
        # 깃: 목둘레에서 일어나 바깥으로 접힘. 가장자리 파랑 바인딩
        nt,nv=260,22;t=np.linspace(-1,1,nt);th=np.abs(t)*np.pi;A=-np.pi/2+np.sign(t)*th*.999;vv=np.linspace(0,1,nv)[:,None];g_=ss(0,.95,th);w=ss(.0,.06,th);h_=(.10+.24*g_)*w;o_=(.10+.16*g_)*w
        P0=jack(A,neckz(th)-.015,-.02,False);nr=np.stack([np.cos(A),np.sin(A),0*A],1);P=P0[None]+nr[None]*((vv**1.7)*o_+.02*np.sin(vv*3.14)*w)[...,None]+np.array([0,0,1.])*((np.sin(vv*1.95)*h_))[...,None];P[...,2]+=.012*noise(P.reshape(-1,3),5,3).reshape(nv,nt)
        In=P-nr[None]*(.045*np.sin(np.pi*np.clip(vv*.94+.06,0,1))**.5)[...,None]*w[:,None];v=np.concatenate([P,In[::-1]]).reshape(-1,3);f=[(i*nt+j,i*nt+j+1,(i+1)*nt+j+1,(i+1)*nt+j) for i in range(2*nv-1) for j in range(nt-1)]
        co=add_mesh('collar',v,f,s.jm,parent=s.b);kk=np.r_[np.repeat(.90-vv[:,0],nt),np.repeat((.90-vv[:,0])[::-1],nt)]*.3;fattr(co,k=kk,k2=np.full(len(v),9.),l=np.tile(t*4,2*nv));s.att(co,v)
        # 후드: 뒤로 젖혀 목 뒤에 쌓인 천 고리(두 겹) + 조임끈
        for (R0,z_,rr,rz,a0,sd_,dz) in ((.82,-.17,.20,.22,.72,31,.02),(.86,.03,.14,.15,.95,33,.02)):
            a=np.linspace(a0,2*np.pi-a0,150);en=np.sin(np.linspace(0,np.pi,150))**.42;c=np.c_[np.sin(a)*(R0+.05*en),-np.cos(a)*(R0*.80)+.12,z_-.30*(1-en)+dz*np.sin(a*3)];sg=64;b=np.linspace(0,2*np.pi,sg,endpoint=False);wr=rid(np.c_[np.repeat(a,sg)*1.6,np.tile(np.cos(b),150)*.5,np.tile(np.sin(b),150)*.5],3.6,sd_).reshape(150,sg)
            Rr=(rr*en)[:,None]*np.sqrt(np.cos(b)**2+(rz/rr*np.sin(b))**2)*(1+.20*(wr-.4))+.004;v,f=tube(c,Rr,sg);h=add_mesh('hood',v,f,nvm,parent=s.b);fattr(h,k=np.full(len(v),9.),k2=np.tile(np.abs(b-2.4)*.2,150),l=np.repeat(a,sg));s.att(h,v)
        # 목·가슴 털
        nk=lambda P:smin(ell(P,(0,.02,-.55),(.60,.62,.62)),ell(P,(0,-.02,-.05),(.55,.56,.45)),.2);v,f=mesh_sdf(nk,(-.9,-.9,-1.3),(.9,.9,.5),.04);add_mesh('neckm',v,f,mat('목피부',(.06,.02,.007),.8),parent=s.b);ncol=lambda P:DK+(MD-DK)*ss(-.5,.5,noise(P*np.array([1,1,.4]),9,4))[:,None]
        s.nf=Fur('nfur',v,f,int(26000*q),lambda P:.19+0*P[:,0],ncol,lambda P:np.array([0,-.25,-1.])+0*P,s.b,mask=lambda P:ss(.1,-.15,P[:,1])*ss(-1.0,-.9,P[:,2]),rad=.0045/q**.5,seed=51,lie=.72,clump=.6)
        # 팔·손
        s.arms=[];cufm=cloth('소매끝',BL,BL,.6);PS=1.12
        def pw0(P,sd):
            fg=[(-.152,-.035,-.42,.070),(-.053,-.055,-.48,.074),(.051,-.055,-.475,.074),(.150,-.035,-.41,.068)];d=ell(P,(0,0,-.15),(.225,.165,.24));fd=np.minimum.reduce([smin(ell(P,(x,y,z),(r,.085,.165)),ell(P,(x*.96,y-.055,z-.065),(r*.93,.080,.075)),.05) for x,y,z,r in fg]);d=smin(d,fd,.035);return smin(d,smin(ell(P,(-sd*.215,-.07,-.17),(.080,.085,.14),(0,sd*.50,0)),ell(P,(-sd*.262,-.105,-.285),(.066,.070,.085)),.05),.05)
        for sd in (-1,1):
            v,f=s.armv(sd,np.array([sd*1.38,-.15,-2.42]));a=add_mesh('arm',v,f,s.jm,parent=s.b);uu,ang=s._ua;ku=.40+.035*np.sin(ang)-uu;fattr(a,k=ku*1.95,k2=np.minimum(np.abs(uu-.925)*1.95,9),l=ang*.4);cv,cf=s.cuffv(sd,s._w);cu=add_mesh('cuff',cv,cf,cufm,parent=s.b);fattr(cu,k=np.full(len(cv),-9.),k2=np.full(len(cv),9.),l=np.zeros(len(cv)));h=empty('hand',(0,0,0),s.b)
            pw=lambda P,sd=sd:PS*pw0(P/PS,sd);v2,f2=mesh_sdf(pw,(-.5,-.4,-.80),(.5,.38,.2),.020);pad=lambda P:pad0(P/PS);pad0=lambda P:np.maximum(ss(.10,.075,np.hypot(P[:,0]/1.2,P[:,2]+.17))*(P[:,1]>.09),np.maximum.reduce([ss(.048,.034,np.hypot(P[:,0]-x,P[:,2]+.37-abs(x)*.22))*(P[:,1]>.03) for x in (-.15,-.052,.05,.148)]))
            pc=lambda P:(lambda n:DK*1.5+(MD*1.35-DK)*ss(-.6,.35,n)[:,None])(noise(P,9,12));add_mesh('paw',v2,f2,mat('발바닥',rough=.55,attr='Col',spec=.3,sss=.1),col=pc(v2)*(1-pad(v2))[:,None]*.6+np.array([.045,.020,.013])*pad(v2)[:,None],parent=h)
            fr=Fur('pfur',v2,f2,int(26000*q),lambda P:.040+.060*ss(-.36,-.12,P[:,2]),pc,lambda P:np.array([0,0,-1.])+0*P,h,mask=lambda P:1-pad(P),rad=.0040/q**.5,seed=20+sd,lie=.72,clump=.5);s.arms.append((a,cu,h,fr,sd))
    def legsmake(s,q):
        s.legs=[];tm=cloth('바지',TR,KN,.78,stitch=(.20,.25,.35),weave=.35,sheen=.10);lea=mat('가죽',rough=.52,attr='Col',spec=.4,bump=[('noise',34,.35,.012),('noise',120,.25,.004)]);sol=mat('밑창',(.020,.015,.013),.75,bump=[('noise',60,.3,.006)]);lace=mat('끈',(.045,.022,.012),.8,bump=[('noise',150,.6,.004)]);eym=mat('고리',(.16,.12,.08),.32,metal=1)
        nz,na=250,300;z=np.linspace(-2.45,-4.60,nz);A=np.linspace(0,2*np.pi,na,endpoint=False)
        for sd in (-1,1):
            lp=empty('lp',(0,0,0),s.root);cx,cy,rx,ry=[np.asarray(t)[:,None] for t in legc(z)];Zg=np.repeat(z[:,None],na,1);px=np.cos(A)*rx;py=np.sin(A)*ry;Q=np.stack([px,py,Zg],-1).reshape(-1,3)+np.array([sd*3.,0,0])
            zf=Zg.ravel();ax=(np.cos(A)*np.ones((nz,1))).ravel()*sd;fy=(np.sin(A)*np.ones((nz,1))).ravel()     # ax>0 바깥
            ank=np.exp(-((zf+4.38)/.20)**2);kne=np.exp(-((zf+4.02)/.16)**2)+.5*np.exp(-((zf+3.42)/.2)**2);cr=np.exp(-((zf+3.15)/.28)**2)*ss(.3,-.6,ax)
            w=.085*ank*(rid(Q*np.array([.8,.8,2.6]),3.3,41+sd)-.3)+.055*kne*(rid(Q*np.array([1,1,2.0]),3.4,45+sd)-.35)+.055*cr*(rid(Q+Q[:,[2,0,1]]*.8,3.6,49)-.3)+.028*(rid(Q*np.array([1.6,1.6,.7]),3.2,52+sd)-.35)+.018*np.exp(-((fy+1)/.012)**2)*ss(-4.4,-4.1,zf)
            w+=.012*np.sin(A*30+3*np.sin(A*5))[None].repeat(nz,0).ravel()*ss(-4.44,-4.52,zf)*1.0-.03*groove(zf+4.47,.018)
            kd=sdbox((px*sd).ravel(),zf,.02,-3.86,.27,.33,.09)+9*(fy>0);w+=.012*ss(.01,-.01,kd)-.012*groove(kd,.012)
            arc=((A if sd>0 else (np.pi-A))+np.pi)%(2*np.pi)-np.pi;s_=(arc[None]*.50*np.ones((nz,1))).ravel()+.24;pd=sdbox(s_,zf,0,-3.36,.24,.31,.05);fd=sdbox(s_,zf,0,-3.145,.262,.095,.03);bul=.045+.018*rid(Q,5,57)*ss(0,-.1,pd)
            pk=ss(.012,-.012,pd)*bul;fk=ss(.010,-.010,fd)*.085;w=np.maximum(w,pk)*(pd<.02)+w*(pd>=.02);w=np.where(fd<.012,np.maximum(w,fk),w);w-=.010*groove(np.abs(s_)-.10,.010)*(pd<-.03)*(fd>.02)
            R=np.stack([np.cos(A)*(rx+w.reshape(nz,na)),np.sin(A)*(ry+w.reshape(nz,na)),Zg],-1)+np.stack([np.broadcast_to(sd*cx,Zg.shape),np.broadcast_to(cy,Zg.shape),0*Zg],-1);v=R.reshape(-1,3);e1=(R[-1]-np.array([sd*float(cx[-1,0]),float(cy[-1,0]),0]))*np.array([.80,.80,1])+np.array([sd*float(cx[-1,0]),float(cy[-1,0]),.02]);v=np.r_[v,e1];o=add_mesh('leg',v,grid(nz+1,na),tm,parent=lp)
            k2=np.minimum.reduce([np.abs(pd),np.abs(fd),np.abs(zf+4.47),np.abs(np.abs(ax)-0)*0+np.where(pd>.05,np.abs(np.abs(arc[None].repeat(nz,0).ravel())-0)*.5,9)]);pad_=lambda x,c:np.r_[x,np.full(na,c)];fattr(o,k=pad_(-kd,-9.),k2=pad_(k2,9.),l=pad_(np.where((np.abs(np.abs(pd))<.05)&(np.abs(s_)>.2),zf,s_),0.))
            bn=mat('단추',(.02,.025,.04),.3,coat=.4)
            for q_ in (-.17,.17):
                an=(q_-.24)/.50;an=an if sd>0 else np.pi-an;C=[float(t) for t in legc(-3.19)];c=np.array([sd*C[0]+np.cos(an)*(C[2]+.091),C[1]+np.sin(an)*(C[3]+.091),-3.19]);dv,df=mesh_sdf(lambda P:ell(P,(0,0,0),(.026,.026,.026)),(-.04,)*3,(.04,)*3,.008);add_mesh('snap',dv*np.array([.6,1,1])+c,df,bn,parent=lp)
            # 등산화
            bt=empty('boot',(sd*.62,.06,0),lp);bt.rotation_euler=(0,0,sd*.16);v,f=mesh_sdf(bootup,(-.6,-1.15,-5.2),(.6,.7,-4.38),.020);L1,L2=np.array([.235,.100,.040]),np.array([.120,.050,.022])
            toe=np.hypot(v[:,0]*.9,v[:,1]+1.02)-.36;heel=.02-v[:,1]+.35;qtr=v[:,1]+.36+.35*(v[:,2]+4.75);tong=np.abs(v[:,0])-.115-.10*ss(-4.55,-4.9,v[:,2]);tong=np.maximum(tong,-(v[:,1]+.86)*.0-ss(-.05,-.2,v[:,1])*.0+ (v[:,1]>-.12)*9);rand=v[:,2]+4.955+.05*ss(-.6,-.95,v[:,1])*-1
            n_=noise(v,6,3);cc=L1*(1+.22*n_)[:,None];dk=np.maximum.reduce([ss(.012,-.012,toe),ss(.012,-.012,heel+.0),ss(.02,-.02,rand)*.9]);cc=cc+(L2*(1+.2*n_)[:,None]-cc)*dk[:,None];cc=cc+(np.array([.045,.024,.014])-cc)*(ss(.012,-.012,tong)*(toe>.02))[:,None]
            cc=cc+(np.array([.05,.028,.018])-cc)*ss(-4.60,-4.56,v[:,2])[:,None];gr=np.maximum.reduce([groove(toe,.012),groove(heel,.012),groove(rand,.012),groove(tong,.012)*(toe>0),groove(v[:,2]+4.60,.014)]);cc*=(1-.75*gr)[:,None];v=v-np.c_[v[:,:2]*.0,0*gr]
            cr_=v-np.array([0,-.2,-4.9]);cr_/=np.linalg.norm(cr_,axis=1)[:,None];v=v-cr_*(.014*gr)[:,None]+cr_*(.010*dk)[:,None];add_mesh('boot',v,f,lea,col=np.clip(cc,.004,1),parent=bt);v,f=mesh_sdf(bootsole,(-.6,-1.2,-5.25),(.6,.7,-4.85),.020);add_mesh('sole',v,f,sol,parent=bt)
            ys=np.linspace(-.40,-.74,5);
            def ins(x,y): return ray(bootup,(x,y-.9,-4.2+.0),(0,.72,-.62) if y>-.5 else (0,.55,-.75),2.0)
            pts=[(ins(-(.115+.02*i),y),ins(.115+.02*i,y),ins(0,y)) for i,y in enumerate(np.linspace(-.05,-.42,5))]
            up_=np.array([0,-.022,.022])
            for i,(a_,b_,m_) in enumerate(pts):
                for p_ in (a_,b_): v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.026,.026,.026)),(-.04,)*3,(.04,)*3,.009);add_mesh('eyelet',v+p_+up_*.3,f,eym,parent=bt)
                seg=[(a_,b_,m_)]
                if i: seg=[(pts[i-1][0],b_,(pts[i-1][2]+m_)/2),(pts[i-1][1],a_,(pts[i-1][2]+m_)/2)]
                for j,(p_,q2,mm) in enumerate(seg): v,f=tube(bez([p_+up_*.6,p_*.45+mm*.55+up_*(1.1+.5*j),q2*.45+mm*.55+up_*(1.1+.5*j),q2+up_*.6],16),np.full(16,.0155),8);add_mesh('lace',v,f,lace,parent=bt)
            top=pts[0][2]+up_*1.6
            for k in (-1,1):                                  # 리본 매듭
                v,f=tube(bez([top,top+np.array([k*.16,-.05,.05]),top+np.array([k*.20,-.07,-.07]),top+np.array([k*.01,-.02,-.01])],20),np.full(20,.014),8);add_mesh('bow',v,f,lace,parent=bt);v,f=tube(bez([top,top+np.array([k*.05,-.07,-.03]),top+np.array([k*.09,-.09,-.09]),top+np.array([k*.10,-.07,-.17])],16),np.full(16,.013),8);add_mesh('bow',v,f,lace,parent=bt)
            v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.034,.026,.030)),(-.05,)*3,(.05,)*3,.009);add_mesh('knot',v+top,f,lace,parent=bt);s.legs.append(lp)
    def armpush(s,c,sd):                                  # 팔 중심선이 몸통을 뚫지 않게 바깥으로 밀고 다듬는다
        u=np.linspace(0,1,len(c));a=1.24*np.interp(-c[:,2],[.3,.9],[.75,1.]);b_=1.14*np.interp(-c[:,2],[.3,.9],[.75,1.]);d=np.c_[c[:,0]/a,(c[:,1]-.05)/b_];n=np.linalg.norm(d,axis=1)+1e-6;k=np.where(n<1,1/n-1,0)*ss(.16,.42,u)*ss(-2.95,-2.6,c[:,2]);k=np.minimum(k,.8);dx=np.c_[d[:,0]*k*a,d[:,1]*k*b_];K=np.ones(17)/17
        dx=np.stack([np.convolve(np.pad(dx[:,i],8,mode='edge'),K,'valid') for i in (0,1)],1);c=c.copy();c[:,:2]+=dx*ss(1.,.93,u)[:,None]+dx[-1]*ss(.93,1.,u)[:,None]*1.;return c
    def armv(s,sd,hand,bend=1.):
        sh=np.array([sd*.88,.08,-.68]);d=hand-sh;L=np.linalg.norm(d);l=1.98;hh=math.sqrt(max(.004,(l/2)**2-(min(L,l*.995)/2)**2));dn=d/L;pol=np.array([sd*.55,.42,-.55]);pol=pol-dn*(pol@dn);pol/=np.linalg.norm(pol)+1e-6;el=sh+d*.5+pol*hh*1.05
        n=120;c=s.armpush(bez([sh-np.array([sd*.40,0,-.20]),sh+(el-sh)*.95+np.array([sd*.10,0,.05]),el+(hand-el)*.10,hand],n),sd);u=np.linspace(0,1,n);seg=60;a=np.linspace(0,2*np.pi,seg,endpoint=False);base=np.interp(u,[0,.2,.45,.75,.90,.955,1],[.30,.375,.345,.315,.315,.27,.245])
        cr=min(1,hh/.8);U=np.repeat(u,seg);An=np.tile(a,n);Q=np.c_[U*4.2+sd*3,np.cos(An)*.45,np.sin(An)*.45];w=.030*(rid(Q*np.array([1.5,1,1]),2.8,61)-.35)+(.030+.045*cr)*np.exp(-((U-.52)/.13)**2)*(rid(Q*np.array([2.4,1,1]),3.0,63)-.3)+.045*np.exp(-((U-.86)/.06)**2)*(rid(Q*np.array([3,1,1]),3.4,64)-.3)+.012*np.sin(An*22)*ss(.90,.96,U)
        w-=.018*groove((.40+.035*np.sin(An)-U)*1.95,.022)+.022*groove((U-.925)*1.95,.02);R=np.repeat(base,seg)+w;R*=np.clip(np.sqrt(np.clip(1-(1-U/.10)**2*(U<.10),0,1))+.10,0,1);s._ua=(U,An);v,f=tube(c,R.reshape(n,seg),seg);t=c[-1]-c[-6];s._w=(c[-1],t/np.linalg.norm(t));return v,f
    def cuffv(s,sd,w):
        p,t=w;c=p+t*np.linspace(-.07,.10,14)[:,None];a=np.linspace(0,2*np.pi,96,endpoint=False);R=np.interp(np.linspace(0,1,14),[0,.15,.5,.85,1],[.235,.262,.272,.252,.19])[:,None]*(1+.030*np.sin(a*24+.6*np.sin(a*5)));return tube(c,R,96)
    def fxmake(s):
        wa=mat('물',(.80,.92,1),.03,trans=1,coat=.5);re=mat('하트',(.75,.012,.03),.18,coat=1,sss=.2);an=mat('핏대',(.72,.02,.015),.3,coat=.6)
        drop=lambda P:smin(ell(P,(0,0,-.03),(.10,.10,.105)),ell(P,(0,0,.09),(.035,.035,.13)),.10);dv=mesh_sdf(drop,(-.18,-.18,-.2),(.18,.18,.3),.016)
        def heart(P): x,y,z=P[:,0]/.16,P[:,1]/.13,P[:,2]/.16;return ((x*x+2.0*y*y+z*z-1)**3-x*x*z**3-.1*y*y*z**3)/9*.16
        hv=mesh_sdf(heart,(-.24,-.16,-.24),(.24,.16,.26),.011)
        def vein(P): d=1e9*np.ones(len(P));
        s.fxo={'tear':[add_mesh('tear',*dv,wa,parent=s.b) for _ in range(6)],'heart':[add_mesh('hrt',*hv,re,parent=s.b) for _ in range(6)]};vs=[]
        for a in range(4): c,n=math.cos(a*math.pi/2),math.sin(a*math.pi/2);p=bez([(.045,0,.20),(.05,0,.07),(.07,0,.05),(.20,0,.045)],16);p=np.c_[p[:,0]*c-p[:,2]*n,p[:,1],p[:,0]*n+p[:,2]*c];vs.append(tube(p,.030*np.sin(np.linspace(.35,2.8,16)),12))
        V=np.concatenate([v for v,_ in vs]);F=[tuple(i+k*len(vs[0][0]) for i in f) for k,(_,f_) in enumerate(vs) for f in f_];s.fxo['vein']=[add_mesh('vein',V,F,an,parent=s.b)]
    def fxfit(s,k,par,x,y,z,sc):                            # 눈물·땀은 얼굴 표면을 타고 흐르고 핏대는 이마에 붙는다
        if par!='h': return x,y,z
        if k=='vein': x,z=x*.62,z*.88;return x,ray(headsdf,(x,-1.7,z),(0,1,0))[1]-.17,z
        x=x*(1.12 if abs(x)<.6 else 1.);p=ray(headsdf,(x,-1.7,z),(0,1,0));return x,min(-.35,p[1])-.055*sc-.04,z
    def fxpose(s,fx):
        use={k:0 for k in s.fxo}
        for k,par,x,y,z,sc,rz in fx:
            i=use[k]
            if i>=len(s.fxo[k]) or sc<.02: continue
            o=s.fxo[k][i];use[k]+=1;o.hide_render=False;x,y,z=s.fxfit(k,par,x,y,z,sc);o.parent=s.hd if par=='h' else s.b;o.location=(x,y,z);o.scale=(sc,)*3;o.rotation_euler=(0,rz,0)
        for k,l in s.fxo.items():
            for o in l[use[k]:]: o.hide_render=True
    HM=dict(z=([-3.1,-2.5,-2.0,-1.5,-1.0,-.54,.33,1.0],[-4.05,-2.85,-2.35,-1.75,-1.12,-.72,.02,.55]),head=.80)
    HM=dict(z=([-3.1,-2.5,-2.0,-1.5,-1.0,-.54,.33,1.0],[-3.0,-2.1,-1.47,-.72,-.20,.08,.95,1.6]));REST=np.array([1.43,-.13,-2.42])
    def hmap(s,p,hx=0.,hz=0.):
        x,y,z=p;z2=float(np.interp(z,*s.HM['z']));hd=float(ss(-1.7,-1.1,z));o=np.array([x*(1.02-.10*hd+.10*float(ss(1.7,1.9,abs(x)))),y*(.86-.02*hd),z2]);sd=1 if x>0 else -1;w=math.exp(-(((x-sd*1.22)/.55)**2+((y+.42)/.80)**2+((z+2.42)/.60)**2));r=np.array([sd*s.REST[0],s.REST[1]+(y+.42)*1.1,s.REST[2]+(z+2.42)]);o=o*(1-w)+r*w
        if w<.97:
            o1=o;o=body_push(o,np.array([hx*.7,-.05,HZ+hz]),np.array([1.12,1.16,1.10]));o=body_push(o,np.array([0,.05,-1.6]),np.array([1.30,1.16,1.6]));o=o1+(o-o1)*float(ss(.97,.55,w))
        return o
    def handpos(s,q,bend):
        H=[s.hmap(np.array([sd*1.22,-.42,-2.42]) if h is None else np.array(h,float),q['hx'],q['hz']) for h,sd in zip(q['hands'],(-1,1))];d=H[1]-H[0];n=np.linalg.norm(d)
        if bend>0: k_=bend/.62;H=[h*(1-k_)+k_*np.array([x_,-.95,-3.0]) for h,x_ in zip(H,(-1.02,-.42))];d=H[1]-H[0];n=np.linalg.norm(d)
        if n<.62: e_=d/(n+1e-6)+np.array([.45*np.clip(d[0]/.25,-1,1),.12,0]);e_/=np.linalg.norm(e_);H=[H[0]-e_*(.62-n)/2,H[1]+e_*(.62-n)/2]          # 두 손이 겹치지 않게
        return H
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,tail=0,breath=0,wind=.012,leg=((0,0),(0,0)),fx=(),hands=(None,None),hrot=((0,0,0),(0,0,0))),**q}
        k=1+q['sq'];s.root.location=(q['x'],0,q['z']-FT*(1-k));s.root.scale=(1/math.sqrt(k),1/math.sqrt(k),k);s.root.rotation_euler=(0,0,q['twist'])
        lo=min([h[2] for h in q['hands'] if h is not None]+[0]);bend=.62*float(ss(-2.55,-3.0,lo));s.up.rotation_euler=(bend,q['lean'],0)      # 허리에서 굽힌다
        for lp,(rx,lz) in zip(s.legs,q['leg']): M=Matrix.Translation((0,.1,-2.9+lz))@Matrix.Rotation(rx,4,'X')@Matrix.Translation((0,-.1,2.9));lp.matrix_basis=M
        s.fxpose(q['fx']);s.neck.location=(q['hx'],.05,s.nz+q['hz']);s.neck.rotation_euler=(q['pitch']-bend*.55,q['roll'],q['yaw']);s.jaw.rotation_euler=(-.138+q['jaw']*.575,0,0)
        setv(s.head,face(s.hv,q,s.hw))
        for i,(e,gz,ir,lu,ll,sd,lf) in enumerate(s.eyes): gz.rotation_euler=(-q['gz'],0,q['gx']);h_=s.ith*q['pup'];R_=ER*1.006;setv(ir,np.stack([R_*np.sin(h_)*np.cos(s.iph),-R_*np.cos(h_),R_*np.sin(h_)*np.sin(s.iph)],1));t=-sd*q['tilt'][i];s.meet=float(max(ss(.55,.97,q['lu'][i]),ss(.42,.72,(q['lu'][i]+q['ll'][i])/2)));s.cuv=q['cu'][i];vu=s.lidv(1,q['lu'][i],q['cu'][i],t*-1);setv(lu,vu);setv(s.lash[i],tube(s.lashc(vu),.013*np.sin(np.linspace(.15,2.99,s._l[0]))**.6,8)[0]);setv(ll,s.lidv(-1,q['ll'][i],q['cu'][i]*.75,0));s.lidfurpose(lf[0],q['lu'][i],q['cu'][i],-t);s.lidfurpose(lf[1],q['ll'][i],q['cu'][i]*.75,0);s.meet=0.
        for i,(e,fr,sd) in enumerate(s.ears): e.rotation_euler=(q['ear']*.5,sd*q['ear']*.55,0)
        b=.022*q['breath']
        for o,v0 in s.brm: v=v0.copy();m=ss(-2.68,-2.2,v[:,2])*ss(-.25,-.9,v[:,2]);v[:,0]*=1+b*m;v[:,1]*=1+b*1.6*m;setv(o,v)
        H=s.handpos(q,bend)
        for i,(a,cu,h,fr,sd) in enumerate(s.arms):
            hd=H[i];v,_=s.armv(sd,hd);setv(a,v);c,_=s.cuffv(sd,s._w);setv(cu,c);p,t=s._w;z=-Vector(t);y=Vector((0,1,0));x=y.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed()@Euler(q['hrot'][i]).to_matrix();h.matrix_basis=Matrix.Translation(Vector(p+t*.05))@M.to_4x4()
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world)
        w=s.fw;a=(-.138+q['jaw']*.575)
        def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
        A=dict(T=T,dt=dt,wind=q['wind']);s.fur.update(face(s.fur.P,q,w),rd,W(s.hd),**A);w0=0.
        qb={**q,'tilt':tuple(x*(2.5 if x<0 else 1.) for x in q['tilt'])}               # 화날 때 눈썹은 더 크게 꺾는다
        for o,v0,fr in s.brows: setv(o,face(v0,qb,np.zeros(len(v0))));fr.update(face(fr.P,qb,np.zeros(len(fr.P))),None,W(s.hd),**A)
        for e,fr,sd in s.ears: fr.update(None,None,W(e),**A)
        s.nf.update(None,None,W(s.b),**{**A,'wind':q['wind']*.5})
        for a_,cu,h,fr,sd in s.arms: fr.update(None,None,W(h),**{**A,'wind':.0})
