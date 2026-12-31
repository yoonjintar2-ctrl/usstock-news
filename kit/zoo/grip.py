"""물건을 손바닥으로 진짜 쥐게: 물건 자리를 먼저 정하고 손을 물건 면에 맞춘다. 손목 꺾임 한계도 여기서 막는다. 손 좌표: 손끝 -z, 손바닥 +y"""
from zoo import *
def meshes(o):
    r=[];st=[o]
    while st:
        x=st.pop();st+=list(x.children)
        if x.type=='MESH' and not x.hide_render: r.append(x)
    return r
def verts(o,base=None):
    """o 아래 메시 점들(base 좌표, 없으면 세계 좌표)"""
    I=np.linalg.inv(np.array(base.matrix_world)) if base else np.eye(4);r=[]
    for m in meshes(o): a=np.empty(len(m.data.vertices)*3,'f');m.data.vertices.foreach_get('co',a);M=I@np.array(m.matrix_world);r.append(np.c_[a.reshape(-1,3),np.ones(len(a)//3)]@M.T)
    return np.concatenate(r)[:,:3]
def measure(N):
    N.hm=[];N.hz=[]
    for i in (0,1): v=verts(N.hobj(i),N.hobj(i));z0,z1=np.percentile(v[:,2],[1,99]);zc=z0+.42*(z1-z0);b=v[np.abs(v[:,2]-zc)<.10*(z1-z0)+.02];N.hm.append((float(np.percentile(b[:,1],96)),zc));N.hz.append(float(zc-z0))
def frame(y,up): y=y.normalized();x=y.cross(up).normalized();up=x.cross(y);return Matrix((x,y,up)).transposed()
def blend(N,i,M,k):
    o=N.hobj(i);A=o.matrix_world.copy();la,qa,sa=A.decompose();lb,qb,_=M.decompose();o.matrix_world=Matrix.LocRotScale(la.lerp(lb,k),qa.slerp(qb,k),sa)
def put(N,i,c,n,f,gap,k):
    """손바닥을 c 에서 gap 만큼 떨어진 면에 댄다. n 손바닥이 보는 쪽, f 손끝 쪽"""
    S=N.hobj(i).matrix_world.to_scale().x;t,zc=N.hm[i];R=frame(n,-f);p=c-R.col[1]*(gap+t*S*.80)-R.col[2]*(zc*S);blend(N,i,Matrix.LocRotScale(p,R.to_quaternion(),(1,1,1)),k)
def reach(N,c):
    """두 손이 편하게 닿는 가슴 앞자리로"""
    G=N.g.root.matrix_world;l=G.inverted()@c;B=N.B;z=max(l.z,B.S[2]-.30*B.aL);x=np.array([0,l.y-B.S[1],z-B.S[2]]);n=np.linalg.norm(x);m=.74*B.aL
    if n>m: x*=m/n
    y=B.S[1]+x[1];z=B.S[2]+x[2];f=-1.6
    ys=np.linspace(-1.7,0,60);d=B.parts(np.c_[0*ys,ys,0*ys+z])[0];s_=ys[int(np.argmax(d<=0))] if (d<=0).any() else 0;y=min(y,s_-B.p.get('gap',.38));return G@Vector((l.x,y,z))
def hold(N,q):
    p=q.get('prop');N.pm=None;N.tg=None;posture(N,q);place(N,q)
    if not p: return
    kind,i,sc=p[:3];k=float(np.clip(q.get('gk',1),0,1));sd=-1 if i==0 else 1;G=N.g.root.matrix_world;Rg=G.to_quaternion();S=N.hobj(i).matrix_world.to_scale().x;s=S*sc*1.4;h=[N.hobj(j).matrix_world.translation.copy() for j in (0,1)]
    if kind=='call':                                   # 귀에 대고 통화: 화면은 볼 쪽, 손은 바깥에서 감싼다
        H=N.hd.matrix_world;hv=getattr(N.g,'hvc',N.g.hv);zt=N.ear_z-.30;b=hv[(np.abs(hv[:,2]-zt)<.16)&(np.abs(hv[:,1]+.25)<.22)];x=np.percentile(np.abs(b[:,0]),95) if len(b) else .9;Rh=H.to_quaternion();Sh=H.to_scale().x
        n=Rh@Vector((-sd,.62,.05));u=Rh@Vector((sd*.16,.30,1));M=frame(n,u);c=H@Vector((sd*(x+N.cheek),-.34,zt));put(N,i,c-M.col[2]*.26*s,M.col[1],M.col[2]*.8+Rh@Vector((-sd*.10,.55,.0)),.05*s,k)      # 아래쪽을 쥐고 손끝은 귀 뒤로;N.tg=(i,N.hobj(i).matrix_world.translation.copy(),Rh@Vector((sd,-.25,0)),S)
    elif kind=='phone':                                  # 두 손으로 받쳐 들고 화면 보기
        c=reach(N,(h[0]+h[1])/2);e=N.hd.matrix_world@Vector((0,-.6,-.1));n=(e-c).normalized()+Rg@Vector((0,.5,0));M=frame(n,Rg@Vector((0,0,1)))
        for j,d in ((0,-1),(1,1)): put(N,j,c+M.col[0]*(-d if (M.col[0]@(Rg@Vector((1,0,0))))<0 else d)*.27*s-M.col[2]*.16*s,M.col[1],M.col[2]+(Rg@Vector((-d*.45,0,0))),.05*s,k)
    elif kind in GRIP or kind in TWO: grab(N,q,kind,i,sc,k,h);return
    else:                                                # 양옆에서 손바닥으로 잡기(찻잔·지폐), 김밥은 한 손
        r=dict(cup=.235,money=.40,kimbap=.200,pear=.38)[kind]*s;two=kind!='kimbap';c=reach(N,(h[0]+h[1])/2+Rg@Vector((0,-.10*S,.10*S))) if two else h[i]+Rg@Vector((-sd*.15*S,-.28*S,.18*S));tl=dict(cup=0,money=-.35,kimbap=.25,pear=.12)[kind];M=(Rg.to_matrix()@Euler((tl,0,0) if kind!='kimbap' else (0,0,tl)).to_matrix())
        for j,d in (((0,-1),(1,1)) if two else ((i,sd),)): put(N,j,c,Rg@Vector((-d,.10,0)),Rg@Vector((-d*.12,-1,.45)),r,k)
    N.pm=(i,N.hobj(i).matrix_world.inverted()@(Matrix.Translation(c)@M.to_4x4()@Matrix.Scale(s,4)) if k>.999 else None,c,M,s)
def prop_matrix(N):
    if len(N.pm)==2: return N.pm[1]()                      # 바닥에 닿는 물건·두 손으로 드는 상은 마지막 손 자리에서 바로 계산
    i,L,c,M,s=N.pm;H=N.hobj(i).matrix_world
    if L is not None: return H@L
    S=H.to_scale().x;t,zc=N.hm[i];return Matrix.Translation(H@Vector((0,t*.8,zc)) + H.to_quaternion()@Vector((0,.05*s,0)))@(M.to_4x4())@Matrix.Scale(s,4)
def wrist(N,J,lim):
    """손이 팔뚝에서 lim 도 이상 꺾이지 않게"""
    if getattr(N,'pl',None): J['leg']=N.pl['leg']
    lock(N,J);N.wr=[0,0];G=np.array(N.g.root.matrix_world)[:3,:3];ax,an=J['bend']['r']
    for i in (0,1):
        f=Vector(G@(np.array(Matrix.Rotation(an,3,Vector(ax)))@J['arm'][i]['fd'])).normalized();o=N.hobj(i);l,r,s=o.matrix_world.decompose();t=(r@Vector((0,0,-1)));a=t.angle(f);m=math.radians(lim)
        if a>m: r=Matrix.Rotation(a-m,3,t.cross(f)).to_quaternion()@r;o.matrix_world=Matrix.LocRotScale(l,r,s);a=m
        N.wr[i]=math.degrees(a)
    q=getattr(N,'q',None) or {};n=getattr(N,'_fw',0)            # 새 동작: 손목까지 정한 뒤 얼굴에 묻힌 손을 빼고 팔을 다시 푼다
    if (q.get('at') or not q.get('prop')) and n<4 and hasattr(N,'hsv'):      # 옛 동작도 마지막에 한 번 더 뺀다(12/29)
        if face(N): N._fw=n+1;J2=N.joints(q);J.clear();J.update(J2);bpy.context.view_layer.update();wrist(N,J,lim)
        N._fw=0
def limit(N,T,dt,vmax=14.):
    """손은 순간이동하지 않는다: 한 순간에 갈 수 있는 거리 제한"""
    Gi=N.g.root.matrix_world.inverted();st=getattr(N,'_lm',None);ok=st and 0<T-st[0]<.25;now=[]
    for i in (0,1):
        o=N.hobj(i);l,r,s=(Gi@o.matrix_world).decompose()
        if ok:
            l0,r0=st[1][i];d=l-l0;m=vmax*(T-st[0])
            if d.length>m: l=l0+d*(m/d.length)
            a=r0.rotation_difference(r).angle;a=min(a,2*math.pi-a);am=16.*(T-st[0])
            if a>am: r=r0.slerp(r,am/a)
            o.matrix_world=N.g.root.matrix_world@Matrix.LocRotScale(l,r,s)
        now.append((l,r))
    if getattr(N,'tg',None):                                  # 전화기를 올릴 때 볼을 긁지 않게 바깥으로 돌아 올린다
        i,t,d,S=N.tg;o=N.hobj(i);m=o.matrix_world.copy();m.translation=m.translation+d*min(.5,.55*(m.translation-t).length/S)*S;o.matrix_world=m
    N._lm=(T,now);bpy.context.view_layer.update()
def apart(N,tol=.03,one=None):
    """두 손은 겹치지 않고 맞닿기만 한다"""
    if not hasattr(N,'hsv'): N.hsv=[(lambda v:v[::max(1,len(v)//300)])(verts(N.hobj(i),N.hobj(i))) for i in (0,1)]
    G=N.g.root.matrix_world;Gi=np.linalg.inv(np.array(G))
    for _ in range(3):
        W=[(np.c_[N.hsv[i],np.ones(len(N.hsv[i]))]@(Gi@np.array(N.hobj(i).matrix_world)).T)[:,:3] for i in (0,1)];c=W[1].mean(0)-W[0].mean(0);best=None
        for a in ((1,0,0),(0,1,0),(0,0,1),c+[1e-3,0,0],(1,.6,0),(1,-.6,0),(1,0,.6),(1,0,-.6),(0,1,.6),(0,1,-.6)):
            a=np.array(a,float);a/=np.linalg.norm(a);a=a if a@c>=0 else -a;ov=(W[0]@a).max()-(W[1]@a).min();cost=ov*(1. if abs(a[0])>.7 else 1.35)
            if best is None or cost<best[0]: best=(cost,ov,a)
        ov,a=best[1:]
        if ov<=tol: return _>0
        a=a if a[0]>=0 or abs(a[0])<.3 else -a
        for i,k in (((0,-.5),(1,.5)) if one is None else (((1,1.),) if one==0 else ((0,-1.),))): o=N.hobj(i);m=o.matrix_world.copy();m.translation=m.translation+(G.to_3x3()@Vector(a*(ov-tol)*k));o.matrix_world=m
        bpy.context.view_layer.update()
    return True
def plant(N,v,hop):
    """발은 바닥에 붙는다. 뛸 때만 뛴 만큼 뜬다"""
    G=np.array(N.g.root.matrix_world);z=v@G[2,:3]+G[2,3];pl=getattr(N,'pl',None);z0=z.min() if not (pl and pl['head']) else min(z.min(),headlow(N))
    hop+=pl['lift'] if pl else 0;N.g.root.location.z+=(-5.2+hop*abs(G[2,2])-z0)/N.sz.matrix_world.to_scale().z;bpy.context.view_layer.update();extras(N,v)
_D6=[Vector(d) for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1))]
def headcol(N,fur=.10):
    """보이는 머리 겉(살갗+털 두께+눈알). 머리 좌표"""
    from mathutils.bvhtree import BVHTree
    hm=max(meshes(N.hd),key=lambda o:(len(o.data.vertices) if o.name.startswith(('head','hd','face')) else 0) or len(o.data.vertices)/1e6);Hi=np.linalg.inv(np.array(N.hd.matrix_world));V=[];F=[];n=0
    for o in [hm]+[o for o in meshes(N.hd) if o.name.startswith('ball')]:
        k=len(o.data.vertices);a=np.empty(k*3,'f');o.data.vertices.foreach_get('co',a);b=np.empty(k*3,'f');o.data.vertices.foreach_get('normal',b);M=Hi@np.array(o.matrix_world);v=a.reshape(-1,3)@M[:3,:3].T+M[:3,3];m=b.reshape(-1,3)@M[:3,:3].T;m/=np.linalg.norm(m,axis=1)[:,None]+1e-9
        V+=[tuple(x) for x in v+m*(fur if o is hm else .03)];F+=[tuple(i+n for i in q.vertices) for q in o.data.polygons];n+=k
    return BVHTree.FromPolygons(V,F)
def inside(T,p):
    """점이 머리 속이면 겉까지 깊이, 아니면 0. 목이 뚫린 모양이라 법선만 보면 멀리 있는 점도 속이라고 한다 → 사방이 막혔는지도 본다"""
    p=Vector(p);c,n,i,r=T.find_nearest(p)
    if c is None or (p-c).dot(n)>=0: return 0.
    return r if sum(T.ray_cast(p,d)[0] is not None for d in _D6)>=3 else 0.      # 눈·입 구멍이 뚫려 있어 다섯 가운데 셋
def face(N,tol=.05):
    """손이 얼굴 속으로 파고들지 않고 털에 닿기만 한다. 움직였으면 True"""
    from mathutils.bvhtree import BVHTree
    if not hasattr(N,'hbv'): N.hbv=headcol(N)
    H=np.array(N.hd.matrix_world);Hi=np.linalg.inv(H);mv=False
    for i in (0,1):
        # 2026-12-29 발행인 지적(여우 손이 이마를 뚫고 나옴): 깊이와 상관없이, 손 전체가 머리 밖으로 나올 때까지 가장 짧은 쪽으로 한 번에 뺀다
        for _ in range(2):
            P=(np.c_[N.hsv[i][::3],np.ones(len(N.hsv[i][::3]))]@(Hi@np.array(N.hobj(i).matrix_world)).T)[:,:3];In=[];dm=0
            for p in P:
                r=inside(N.hbv,p)
                if r: In.append(Vector(p));dm=max(dm,r)
            if dm<=tol: break
            sx=-1 if i==0 else 1;c0=P.mean(0);best=(9,None)
            for d in ((0,-1,0),(sx*.5,-.86,0),(sx*.86,-.5,0),(sx,0,0),(0,-.86,-.5),(sx*.7,-.4,-.6)):
                d=Vector(d).normalized();m=0
                for p in In:
                    q_=p.copy();t=0
                    for _k in range(6):                      # 귀·주름처럼 겹친 면은 끝까지 뚫고 나간다
                        h,n_,j,l=N.hbv.ray_cast(q_,d)
                        if h is None: break
                        t+=l+1e-3;q_=h+d*1e-3
                    m=max(m,t)
                m*=1.12 if d.x*sx<.2 and abs(c0[0])>.55 else 1.
                if m<best[0]: best=(m,d)
            if best[1] is None: break
            o=N.hobj(i);m=o.matrix_world.copy();m.translation=m.translation+(Matrix(H).to_3x3()@best[1])*max(0,best[0]-tol*.6);o.matrix_world=m;mv=True;bpy.context.view_layer.update()
    return mv
# ================= 2026-12-29 새 자세·손 자리·딸린 물건 (act3.py 가 쓴다. 이 키가 없는 옛 동작은 하나도 안 바뀐다)
# post=(이름, 세기 0~1[, 덮어쓰기])  앉기·꿇기·눕기·허리 굽히기.  길이는 다리 길이 배수라 체형이 달라도 같은 자세가 된다
#   fold 앞으로 숙임 · phi 제 몸 축 돌리기 · lay 옆으로 눕히기(라디안) · piv 도는 점(0 골반~1 목) · mv 골반 옮김(옆,뒤) · leg 발목 자리(바깥,앞뒤,위아래|None=바닥) · pole 무릎이 향하는 쪽 · foot (발끝 내림, 발끝 바깥)
# at=((손, 기준, 자리, 손바닥 방향, 손끝 방향, 세기),…)  손을 얼굴·무릎·바닥·상대에게 정확히 댄다
# ex=((물건, …),…)  의자·베개·이불·문처럼 손에 안 든 물건
_P0=dict(fold=0.,phi=0.,lay=0.,piv=0.,mv=(0.,0.),leg=None,pole=(.12,-1.,0.),foot=(0.,0.),body=False,legR=None,legL=None,poleR=None,poleL=None,footR=None,footL=None,lift=0.,sway=0.,dip=0.)      # sway 골반만 옆으로, dip 무릎 굽힘(발은 제자리, 루트 길이)
POST=dict(
 stand=dict(),
 chair=dict(mv=(0,.40),leg=(.10,-.50,-.50),pole=(.35,-1,.9),foot=(0,.25),fold=-.05),
 floor=dict(leg=(.22,-.80,None),pole=(.55,-.15,1.),foot=(-1.05,.35),fold=-.10),                       # 다리 앞으로 뻗고 퍼질러 앉기
 cross=dict(leg=(-.22,-.50,None),pole=(1.,-.45,.10),foot=(.55,-1.0),fold=.04),                        # 양반다리
 kneel=dict(leg=(.02,.30,-.20),pole=(.18,-1.,-.55),foot=(2.3,-.1),fold=.06),                           # 무릎 꿇고 앉기
 crawl=dict(mv=(-.35,.55),leg=(.03,.50,-.38),pole=(.10,-.6,-1.),foot=(1.9,0),fold=1.10),                             # 엎드려 걸레질
 lie=dict(body=True,lay=1.5708,phi=.55,piv=.30,mv=(-.62,.15),leg=(.10,-.48,-.74),pole=(.2,-1.,0.),foot=(.35,0)),     # 옆으로 누워 얼굴은 앞
 back=dict(body=True,fold=-1.25,piv=0.,leg=(.24,-.60,-.42),pole=(.4,-1.,.8),foot=(-.3,.3)))            # 뒤로 벌러덩
def _r(ax,an): return np.array(Matrix.Rotation(an,3,ax))
def unit(N): p=N.B.p;return (p['nz']-p['fz']+2.4)/7.1*N.sz.matrix_world.to_scale().x      # 키에 맞춘 가구 자(곰=1)
def yawm(N,q): return _r('Z',q.get('twist',0))
def posture(N,q):
    N.pl=None;N.q=q;p=q.get('post')
    if not p or p[1]<1e-3: return
    import nature;k=float(p[1]);P={**_P0,**POST[p[0]],**(p[2] if len(p)>2 else {})};B=N.B;L=B.lL;g=N.g;rt=g.root;Z=yawm(N,q);E=np.array(rt.rotation_euler.to_matrix());Sc=np.array(rt.scale);Rp=_r('Y',P['lay']*k)@_r('X',P['fold']*k)@_r('Z',P['phi']*k);R=Z@Rp@Z.T@E
    c=np.array([0,B.H[1],B.H[2]+P['piv']*B.TL])*Sc;l0=np.array(rt.location);w=l0+E@c+Z@np.array([P['mv'][0]*L+P['sway']*Sc[0],P['mv'][1]*L,0])*k;w[0]-=q.get('x',0)*k;rt.rotation_euler=Matrix(R.tolist()).to_euler();rt.location=w-R@c;legs=[];KK=[];AA=[]
    for i,sd in ((0,-1),(1,1)):
        f=np.array([sd,1,1.]);s_='RL'[i];lg,po,ft=(P[n+s_] if P[n+s_] is not None else P[n] for n in ('leg','pole','foot'));off=(B.A-B.H)*f;H0=B.H*f
        if lg is None: v1=off
        else: v1=np.array([lg[0],lg[1],0 if lg[2] is None else lg[2]])*L*f;v1[2]=-B.p['rl'][0]+.95*B.p['rl'][2]+(lg[3]*L if len(lg)>3 else 0) if lg[2] is None else v1[2]
        v1=v1+np.array([-P['sway'],0,P['dip'] if lg is None or lg[2] is not None else 0]);T=np.eye(3) if P['body'] else Rp.T;kp=np.array([.12,-1,0])*(1-k)+np.array(po,float)*k;kp=T@(kp*f);dh=(Rp-np.eye(3))@(H0-c/Sc) if p[0]=='stand' else 0.;v=T@(off*(1-k)+v1*k-dh);n=np.linalg.norm(v);a_,b_=np.linalg.norm(B.K-B.H),np.linalg.norm(B.A-B.K);n_=float(np.clip(n,abs(a_-b_)+.25*min(a_,b_),(a_+b_)*.998));d=v/n;x=(a_*a_-b_*b_+n_*n_)/(2*n_);h=math.sqrt(max(0,a_*a_-x*x));kp=kp-d*(kp@d);kp/=np.linalg.norm(kp)+1e-9;K1=H0+d*x+kp*h;A1=H0+d*n_
        a1,n1=nature.between((B.K-B.H)*f,K1-H0);Rh=nature.rm(a1,n1);a2,n2=nature.between((B.A-B.K)*f,Rh.T@(A1-K1));RK=Rh@nature.rm(a2,n2);fo=T@_r('Z',ft[1]*sd*k)@_r('X',ft[0]*k);a3,n3=nature.aa(RK.T@fo);legs.append(dict(h=(a1,n1),k=(a2,n2),a=(a3,n3)));KK.append(K1);AA.append(A1)
    N.pl=dict(lift=P['lift']*L*k,leg=legs,K=KK,A=AA,k=k,head=abs(P['fold'])*k>.5 or P['lay']!=0,Rp=Rp);bpy.context.view_layer.update()
    if not hasattr(N,'_sv'): j=np.flatnonzero(N.wv['S']<.02)[::23];N._sv=(N.v[j],{a:b[j] for a,b in N.wv.items()})
    v=legskin(N,*N._sv);G=np.array(rt.matrix_world);z=(v@G[2,:3]+G[2,3]).min();z=min(z,headlow(N)) if N.pl['head'] else z;rt.location.z+=(-5.2+(max(0,q.get('z',0))+N.pl['lift'])*abs(G[2,2])-z)/N.sz.matrix_world.to_scale().z;bpy.context.view_layer.update()
def legskin(N,P,w):
    import nature;B=N.B;v=P.copy()
    for sd,i in ((-1,0),(1,1)):
        m=w['sd']==sd;f=np.array([sd,1,1]);x=v[m];l=N.pl['leg'][i]
        for c,n,W_ in ((B.A,'a','A'),(B.K,'k','K'),(B.H,'h','H')): x=c*f+nature.rot(x-c*f,l[n][0],l[n][1]*w[W_][m])
        v[m]=x
    return v
def headlow(N): hv=getattr(N.g,'hvc',N.g.hv)[::37];M=np.array(N.hd.matrix_world);return float((hv@M[2,:3]+M[2,3]).min())+.04
def mark(N,name,sd=1):
    """얼굴 자리 → 머리 좌표 (x,z). 눈·입 위치를 종마다 읽는다"""
    c=getattr(N,'cute',None);S=getattr(c,'S',None)
    if S: s,o=S['cs'],S['off'];E=S['E'];r=S['ER'];lz=S['lip'][0];nz=S['nose'][0][2] if S['nose'] else lz+.18
    else: s,o=1.2,(0,-.02,.05);E=(.37,0,.07);r=.2;lz=-.47;nz=-.2
    x,z=dict(eye=(E[0]+r*1.18,E[2]+.02),under=(E[0],E[2]-r*1.35),brow=(.05,E[2]+.46),temple=(E[0]+r*1.5,E[2]+.22),lip=(.17,lz-.02),nose=(.10,nz),cheek=(.60,-.36),chin=(.06,-.70),ear=(.86,-.12),mouth=(0,lz-.03))[name] if isinstance(name,str) else name
    return np.array([sd*x*s+o[0],z*s+o[2]])
def headpt(N,x,z,out=0.):
    hv=getattr(N.g,'hvc',N.g.hv);b=[]
    for r in (.10,.18,.30) if out<.3 else (.55,):          # 멀리 드는 물건은 튀어나온 주둥이까지 피한다
        b=hv[(np.abs(hv[:,0]-x)<r)&(np.abs(hv[:,2]-z)<r)]
        if len(b): break
    if not len(b): x*=.85;b=hv[(np.abs(hv[:,0]-x)<.3)&(np.abs(hv[:,2]-z)<.4)]
    return Vector((x,(b[:,1].min() if len(b) else -.8)-out,z))
def bodypt(N,x,zf,out,sgn=-1):
    B=N.B;p=B.p;z=p['cz']+zf*(p['sz']-p['cz']);x=x*B.S[0];ys=np.linspace(1.8,-1.8,120)*(-sgn);d=B.parts(np.c_[0*ys+x,ys,0*ys+z])[0];on=np.flatnonzero(d<=0);y=ys[on[-1]] if len(on) else 0;return np.array([x,y+sgn*out,z])
def partner(N):
    import props3d;r=[]
    for g in props3d.CAST:
        try: g.root.name;r.append(g) if g is not N else None
        except ReferenceError: pass
    return min(r,key=lambda g:(g.sz.matrix_world.translation-N.sz.matrix_world.translation).length) if r else None
def shoulder(N,i):
    if hasattr(N,'B'): S=N.B.S*[(-1,1)[i],1,1]
    else: S=np.array([(-1,1)[i]*.92,.02,-1.0])
    return N.g.root.matrix_world@Vector(S)
def meet(N):
    """둘 사이 가운데, 가슴 앞. 두 사람이 같은 식으로 구하니 같은 자리가 나온다"""
    o=partner(N);c=(shoulder(N,0)+shoulder(N,1))/2;S=N.g.root.matrix_world.to_scale().x
    if o is None: return c+Vector((.95 if N.q.get('side',1)>0 else -.95,-1.0,-.55))*S
    d=(shoulder(o,0)+shoulder(o,1))/2;S2=o.g.root.matrix_world.to_scale().x;A=S*(N.B.aL if hasattr(N,'B') else 1.5);A2=S2*(o.B.aL if hasattr(o,'B') else 1.5);return Vector(((c.x*A2+d.x*A)/(A+A2),min(c.y,d.y)-1.20*(S+S2)/2,min(c.z,d.z)-.70*(S+S2)/2))      # 팔이 짧은 쪽으로 조금 가깝게, 얼굴보다 앞·아래
def spot(N,q,i,ref,p):
    """기준 ref 의 자리 p → (세계 좌표, 방향 틀)"""
    G=N.g.root.matrix_world;Sc=N.sz.matrix_world.to_scale().x;Z=N.sz.matrix_world.to_quaternion().to_matrix()@Matrix(yawm(N,q).tolist());B=N.B;hip=G@Vector((0,B.H[1],B.H[2]));sd=(-1,1)[i];V=lambda a:Vector([float(x) for x in a])
    if ref=='h': n,s_,o=p;x,z=mark(N,n,s_);return N.hd.matrix_world@headpt(N,x,z,o),N.hd.matrix_world.to_quaternion().to_matrix()
    if ref=='s': return shoulder(N,i)+Z@V(p)*B.aL*Sc,Z
    if ref=='sb': R=G.to_quaternion().to_matrix();return shoulder(N,i)+R@V(p)*B.aL*Sc,R
    if ref=='k':
        j,u,d=p;f=np.array([(-1,1)[j],1,1]);H0=B.H*f;K=N.pl['K'][j] if N.pl else B.K*f;return G@V(H0+(K-H0)*u)+Z@V(d)*B.p['rl'][1]*Sc,Z
    if ref=='g': x,y,h=p;c=hip+Z@V((x*B.aL,y*B.aL,0))*Sc;c.z=-5.2+h*Sc;return c,Z
    if ref=='hip':                                        # 허리 옆: (높이 0~1, 앞뒤, 띄움)
        zf,y,o=p;pp=B.p;y-=.42 if getattr(B,'shell',False) else 0      # 거북이는 등딱지 앞쪽 옆구리
        for up in range(9):                                # 팔이 짧거나 몸이 넓으면(양) 닿는 높이까지 올려 짚는다. 억지로 당기면 손이 몸에 묻힌다
            z=pp['cz']+(zf+.05*up)*(pp['sz']-pp['cz']);xs=np.linspace(0,2,90);dd=B.parts(np.c_[xs,0*xs+y,0*xs+z])[0];x=xs[np.flatnonzero(dd<=0)[-1]] if (dd<=0).any() else pp['rb']
            if math.dist((x+o,y,z),B.S)<B.aL*1.0: break
        return G@Vector((sd*(x+o),y,z)),G.to_quaternion().to_matrix()
    if ref in('b','bk','arm'): return G@V(bodypt(N,p[0],p[1],p[2],1 if ref=='bk' else -1)),G.to_quaternion().to_matrix()
    if ref=='z': return N.sz.matrix_world.to_quaternion().to_matrix()@V(p)*unit(N)+Vector((N.sz.matrix_world.translation.x,N.sz.matrix_world.translation.y,-5.2)),N.sz.matrix_world.to_quaternion().to_matrix()
    if ref=='m': return meet(N)+V(p)*Sc,Matrix.Identity(3)
    if ref=='p':                                          # 상대 몸: ('near'|'far'|'back'|'hand', 옮김)
        o=partner(N);nm,d=p
        if o is None: return shoulder(N,i)+Vector((sd*1.0,-.1,.05))*B.aL*Sc,Matrix.Identity(3)
        a=[shoulder(o,j) for j in (0,1)];a.sort(key=lambda v:(v-shoulder(N,i)).length);S2=o.g.root.matrix_world.to_scale().x
        c=dict(near=a[0],far=a[1],mid=(a[0]+a[1])/2,back=(a[0]*.45+a[1]*.55)+Vector((0,.75,-.55))*S2)[nm];return c+V(d)*S2,Matrix.Identity(3)
def place(N,q):
    """at: 손끝(tip) 또는 손바닥을 그 자리에. 손끝 방향이 없으면 자리만 옮긴다"""
    N.lk={}
    for a in q.get('at') or ():
        i,ref,p,n,f,k=a[:6]
        if k<=1e-3: continue
        if ref=='bk' and getattr(N.B,'shell',False): ref='hip';p=(.30,-.10,.16);n=(1 if i==0 else -1,.1,0);f=(0,-.9,-.3)      # 거북이는 등딱지 때문에 허리춤
        c,R=spot(N,q,i,ref,p);S=N.hobj(i).matrix_world.to_scale().x
        if n is None: o=N.hobj(i);m=o.matrix_world.copy();m.translation=m.translation.lerp(c,min(1,k));o.matrix_world=m
        else:
            n=(R@Vector(n)).normalized();f=(R@Vector(f)).normalized();tip=len(a)>6 and a[6];c=c-f*(N.hz[i]*S*.92) if tip else c;put(N,i,c,n,f,(.10 if tip else .04)*S,k)
        if ref in LOCK and k>0: N.lk[i]=(ref,k,N.hobj(i).matrix_world.copy())
    if q.get('at'): bpy.context.view_layer.update()
# 한 손에 쥐는 물건: 반지름, 손바닥 방향(오른손 기준, 왼손은 좌우 뒤집음), 손끝 방향, 물건 기울기, 틀(y 몸 방향, h 머리)
TWO=dict(pearplate=(.46,.02,.42),passbook=(.40,.17,-.30))
GRIP=dict(dcap=(.05,(1,.1,0),(.1,-1,.15),(.20,.0,.10),'y'),lens=(.055,(1,.1,0),(.1,-1,.15),(0,.10,0),'y'),mirror=(.06,(1,.1,0),(.1,-1,.15),(-.10,0,.35),'y'),mic=(.075,(.8,.5,0),(.5,-.8,.1),(-.75,.35,0),'y'),remote=(.07,(.35,.2,1),(.35,-1,.1),(-1.35,0,0),'y'),envelope=(.10,(.25,.2,1),(.35,-1,.05),(-1.25,0,.1),'y'),towel=(.07,(.3,1,0),(.3,0,1),(0,0,0),'h'),water=(.16,(1,.1,0),(.15,-1,.05),(0,0,0),'y'),rag=(.10,(0,0,-1),(.12,-1,0),(0,0,0),'y'),stick=(.05,(1,0,0),(.1,-1,.1),None,'y'),vacuum=(.05,(.8,0,-.4),(.2,-1,-.2),None,'y'),table=(.0,None,None,None,'y'))
def grab(N,q,kind,i,sc,k,h):
    G=N.g.root.matrix_world;S=N.hobj(i).matrix_world.to_scale().x;s=S*sc*1.4;sd=(-1,1)[i];Z=N.sz.matrix_world.to_quaternion().to_matrix()@Matrix(yawm(N,q).tolist());r,n,f,E,fr=GRIP['table' if kind in TWO else kind]
    if kind=='table' or kind in TWO:                       # 두 손바닥 사이에 얹는 것: TWO=(손 간격 절반, 높이, 앞으로 기울기)
        W2,H2,X2=TWO.get(kind,(.66,.10,0));c=(h[0]+h[1])/2;w=W2*s;x=Z@Vector((1,0,0))
        for j,d in ((0,-1),(1,1)): put(N,j,c+x*d*w,Z@Vector((-d*.55,-.1,.85)),Z@Vector((-d*.35,-1,.0)),.03*s,k)
        def M_():
            P=[palm(N,j) for j in (0,1)];x=(P[1]-P[0]).normalized();y=Vector((0,0,1)).cross(x).normalized();return Matrix.Translation((P[0]+P[1])/2+Vector((0,0,H2*s)))@Matrix((x,y,x.cross(y))).transposed().to_4x4()@Matrix.Rotation(X2,4,'X')@Matrix.Scale(s,4)
        N.pm=(i,M_);return
    if fr=='h': Z=N.hd.matrix_world.to_quaternion().to_matrix()
    m=lambda v:Z@Vector((-sd*v[0],v[1],v[2]));n,f=(m(v) for v in q.get('pg',(n,f))[:2]);c=h[i];put(N,i,c,n,f,r*s,k)
    if E is None:                                         # 지팡이·청소기: 손바닥에서 바닥까지
        def M_():
            a=palm(N,i);b,_=spot(N,q,i,'g',q.get('gp',(sd*.45,-.35,0)));d=a-b;L=d.length;d.normalize();a=a+d*.30*s;y=(Z@Vector((0,1,0)));x=y.cross(d).normalized();y=d.cross(x);W=.62*N.B.aL*N.sz.matrix_world.to_scale().x/1.1;return Matrix.Translation(b)@Matrix((x,y,d)).transposed().to_4x4()@Matrix.Diagonal((W,W,(L+.30*s),1))
        N.pm=(i,M_);return
    E=q.get('pe',E);M=Z@Euler((E[0],-sd*E[1],-sd*E[2])).to_matrix();bpy.context.view_layer.update()
    if kind=='towel': c=c-n.normalized()*(.68*S)           # 수건은 손등을 덮는다(손바닥 쪽이면 얼굴에 묻힌다)
    N.pm=(i,N.hobj(i).matrix_world.inverted()@(Matrix.Translation(c)@M.to_4x4()@Matrix.Scale(s,4)) if k>.999 else None,c,M,s)
# 팔이 갈 길을 바로 정하는 자리(뒷짐·팔짱·허리): 보통 팔 계산은 손을 늘 몸 앞으로 밀어내서 이 셋은 따로 푼다. 값은 팔꿈치가 향하는 쪽
LOCK=dict(bk=(.95,.55,-.35),arm=(.75,-.55,-.75),hip=(1.,.45,-.10))
def lock(N,J):
    import nature
    for i,(ref,k,M) in getattr(N,'lk',{}).items():
        B=N.B;f=np.array([(-1,1)[i],1,1.]);k=float(ss(.35,.95,k) if ref=='hip' else ss(0,.45,k));o=N.hobj(i);m=o.matrix_world.lerp(M,k);G=np.array(N.g.root.matrix_world);m.translation=m.translation+Vector(G[:3,0])*(f[0]*(1.3*k*(1-k) if ref=='hip' else 0));R=np.linalg.inv(G);ax,an=J['bend']['r'];pv=J['bend']['p'];w=pv+nature.rm(ax,-an)@((R@np.array(m))[:3,3]-pv);a=J['arm'][i];S0=B.S*f;S=S0+a['sh']*(1-k);d=w-S;L=np.linalg.norm(d)
        if L>B.aL*1.04: w=S+d*(B.aL*1.04/L);L=B.aL*1.04;m.translation=Vector((G@np.r_[pv+nature.rm(ax,an)@(w-pv),1])[:3])
        o.matrix_world=m;d=(w-S)/L;l=B.L1*max(1.,L/(B.aL*.995));h=math.sqrt(max(1e-4,l*l-(L/2)**2));u0=B.u*f;p0=S+nature.rm(*a['s'])@(u0*B.L1)-(S+w)/2;p0=p0/(np.linalg.norm(p0)+1e-9);po=np.array((1.,-.45,-.25) if ref=='hip' and getattr(B,'shell',False) else LOCK[ref])*f;po=po/np.linalg.norm(po)*k+p0*(1-k);po-=d*(po@d);po/=np.linalg.norm(po)+1e-9;e=S+d*L/2+po*h;a1,n1=nature.between(u0,e-S);a2,n2=nature.between(u0,nature.rm(a1,n1).T@(w-e));J['arm'][i]=dict(fd=(w-e)/np.linalg.norm(w-e),s=(a1,n1),e=(a2,n2),sh=S-S0)
    if getattr(N,'lk',None): bpy.context.view_layer.update()
def palm(N,i): H=N.hobj(i).matrix_world;return H@Vector((0,N.hm[i][0]*.8,N.hm[i][1]))
def extras(N,v):
    """딸린 물건 자리 맞추기. 몸 점 v(루트 좌표)가 정해진 뒤 부른다"""
    q=getattr(N,'q',{});use=q.get('ex') or ()
    if not hasattr(N,'ex'):
        if not use: return
        N.ex={}
    import props3d
    for e in N.ex.values(): [setattr(c,'hide_render',True) for c in e.children]
    if not use: return
    G=np.array(N.g.root.matrix_world);Sc=N.sz.matrix_world.to_scale().x;Z=N.sz.matrix_world.to_quaternion().to_matrix()@Matrix(yawm(N,q).tolist());B=N.B;hip=N.g.root.matrix_world@Vector((0,B.H[1],B.H[2]));fl=lambda p:Vector((p.x,p.y,-5.2))
    cnt={}
    for u in use:
        k,a=u[0],u[1:]
        cnt[k]=cnt.get(k,0)+1;kk=(k,cnt[k])
        if kk not in N.ex: N.ex[kk]=props3d.make(k)
        e=N.ex[kk];[setattr(c,'hide_render',False) for c in e.children]
        if k=='stool':
            if not hasattr(N,'_bt'): N._bt=np.flatnonzero((np.abs(N.v[:,0])<.45*B.p['rb'])&(N.v[:,2]<B.p['cz']+.9)&(N.wv['S']<.02)&(N.v[:,1]>-.2))
            w=v[N._bt]@G[:3,:3].T+G[:3,3];top=np.percentile(w[:,2],3)+.05;W=max(.62,B.p['rb']*.72)*Sc;e.matrix_world=Matrix.Translation(fl(hip+Z@Vector((0,.12,0))*Sc))@Z.to_4x4()@Matrix.Diagonal((W,W,max(.2,top+5.2),1))
        elif k=='pillow':
            M=N.hd.matrix_world;hv=getattr(N.g,'hvc',N.g.hv)[::29];w=np.c_[hv,np.ones(len(hv))]@np.array(M)[:3].T;c=w.mean(0);z=w[:,2].min();e.matrix_world=Matrix.Translation((c[0],c[1],-5.2))@Z.to_4x4()@Matrix.Diagonal((Sc*1.05,Sc*1.05,max(.18,(z+5.2)+.12),1))
        elif k=='blanket': props3d.drape(e,(v@G[:3,:3].T+G[:3,3])[(N.wv['S']<.05)&(N.v[:,2]<B.p['sz']-a[0]*B.TL)],Sc)
        elif k=='bubble': e.matrix_world=N.hd.matrix_world@Matrix.Translation(headpt(N,*mark(N,'nose',a[1] if len(a)>1 else 1),.02+a[0]*.16))@Matrix.Scale(max(.01,a[0]),4)
        elif k=='cuff':
            i=a[0];J=N.J['arm'][i];M=np.array(N.hobj(i).matrix_world);R=G[:3,:3]/np.linalg.norm(G[:3,0]);ax,an=N.J['bend']['r'];fd=Vector(R@(np.array(Matrix.Rotation(an,3,Vector(ax)))@J['fd'])).normalized();E_=Vector(M[:3,3])-fd*B.L1*Sc;ud=shoulder(N,i)-E_;P=E_+ud*.52;fd=ud.normalized();x=fd.orthogonal().normalized();r=((B.p['ra'][0]+B.p['ra'][1])*.56+B.p['fur']*.5)*Sc;e.matrix_world=Matrix.Translation(P)@Matrix((x,fd.cross(x),fd)).transposed().to_4x4()@Matrix.Diagonal((r*a[1],r*a[1],r*1.2,1))
        elif k=='step': y,h,w_=a;c=fl(hip)+Z@Vector((0,y*B.lL,0))*Sc;c.z+=h*B.lL*Sc;e.matrix_world=Matrix.Translation(c)@Z.to_4x4()@Matrix.Rotation(math.pi,4,'Z')@Matrix.Diagonal((Sc*w_*B.p['hx']/.6,Sc,Sc,1))
        elif k=='pill': H=N.hobj(a[0]);e.matrix_world=Matrix.Translation(palm(N,a[0]))@H.matrix_world.to_quaternion().to_matrix().to_4x4()@Matrix.Scale(Sc*.9,4)
        else:                                               # 문·밥상·발판처럼 바닥에 선 것: (이름, 옆, 앞뒤, 돌림, 크기[, 높이])  캐릭터 자리 기준
            x,y,rz,sc=(tuple(a)+(0,0,0,1))[:4] if len(a)<4 else a[:4];h=a[4] if len(a)>4 else 0;Q=N.sz.matrix_world;e.matrix_world=Matrix.Translation(Vector((Q.translation.x,Q.translation.y,-5.2))+Q.to_quaternion()@Vector((x,y,h))*unit(N))@Q.to_quaternion().to_matrix().to_4x4()@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(unit(N)*sc,4)
    bpy.context.view_layer.update()
