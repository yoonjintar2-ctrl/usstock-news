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
    N.hm=[]
    for i in (0,1): v=verts(N.hobj(i),N.hobj(i));z0,z1=np.percentile(v[:,2],[1,99]);zc=z0+.42*(z1-z0);b=v[np.abs(v[:,2]-zc)<.10*(z1-z0)+.02];N.hm.append((float(np.percentile(b[:,1],96)),zc))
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
    p=q.get('prop');N.pm=None;N.tg=None
    if not p: return
    kind,i,sc=p[:3];k=float(np.clip(q.get('gk',1),0,1));sd=-1 if i==0 else 1;G=N.g.root.matrix_world;Rg=G.to_quaternion();S=N.hobj(i).matrix_world.to_scale().x;s=S*sc*1.4;h=[N.hobj(j).matrix_world.translation.copy() for j in (0,1)]
    if kind=='call':                                   # 귀에 대고 통화: 화면은 볼 쪽, 손은 바깥에서 감싼다
        H=N.hd.matrix_world;hv=getattr(N.g,'hvc',N.g.hv);zt=N.ear_z-.30;b=hv[(np.abs(hv[:,2]-zt)<.16)&(np.abs(hv[:,1]+.25)<.22)];x=np.percentile(np.abs(b[:,0]),95) if len(b) else .9;Rh=H.to_quaternion();Sh=H.to_scale().x
        n=Rh@Vector((-sd,.62,.05));u=Rh@Vector((sd*.16,.30,1));M=frame(n,u);c=H@Vector((sd*(x+N.cheek),-.34,zt));put(N,i,c-M.col[2]*.26*s,M.col[1],M.col[2]*.8+Rh@Vector((-sd*.10,.55,.0)),.05*s,k)      # 아래쪽을 쥐고 손끝은 귀 뒤로;N.tg=(i,N.hobj(i).matrix_world.translation.copy(),Rh@Vector((sd,-.25,0)),S)
    elif kind=='phone':                                  # 두 손으로 받쳐 들고 화면 보기
        c=reach(N,(h[0]+h[1])/2);e=N.hd.matrix_world@Vector((0,-.6,-.1));n=(e-c).normalized()+Rg@Vector((0,.5,0));M=frame(n,Rg@Vector((0,0,1)))
        for j,d in ((0,-1),(1,1)): put(N,j,c+M.col[0]*(-d if (M.col[0]@(Rg@Vector((1,0,0))))<0 else d)*.27*s-M.col[2]*.16*s,M.col[1],M.col[2]+(Rg@Vector((-d*.45,0,0))),.05*s,k)
    else:                                                # 양옆에서 손바닥으로 잡기(찻잔·지폐), 김밥은 한 손
        r=dict(cup=.235,money=.40,kimbap=.200)[kind]*s;two=kind!='kimbap';c=reach(N,(h[0]+h[1])/2+Rg@Vector((0,-.10*S,.10*S))) if two else h[i]+Rg@Vector((-sd*.15*S,-.28*S,.18*S));tl=dict(cup=0,money=-.35,kimbap=.25)[kind];M=(Rg.to_matrix()@Euler((tl,0,0) if kind!='kimbap' else (0,0,tl)).to_matrix())
        for j,d in (((0,-1),(1,1)) if two else ((i,sd),)): put(N,j,c,Rg@Vector((-d,.10,0)),Rg@Vector((-d*.12,-1,.45)),r,k)
    N.pm=(i,N.hobj(i).matrix_world.inverted()@(Matrix.Translation(c)@M.to_4x4()@Matrix.Scale(s,4)) if k>.999 else None,c,M,s)
def prop_matrix(N):
    i,L,c,M,s=N.pm;H=N.hobj(i).matrix_world
    if L is not None: return H@L
    S=H.to_scale().x;t,zc=N.hm[i];return Matrix.Translation(H@Vector((0,t*.8,zc)) + H.to_quaternion()@Vector((0,.05*s,0)))@(M.to_4x4())@Matrix.Scale(s,4)
def wrist(N,J,lim):
    """손이 팔뚝에서 lim 도 이상 꺾이지 않게"""
    N.wr=[0,0];G=np.array(N.g.root.matrix_world)[:3,:3];ax,an=J['bend']['r']
    for i in (0,1):
        f=Vector(G@(np.array(Matrix.Rotation(an,3,Vector(ax)))@J['arm'][i]['fd'])).normalized();o=N.hobj(i);l,r,s=o.matrix_world.decompose();t=(r@Vector((0,0,-1)));a=t.angle(f);m=math.radians(lim)
        if a>m: r=Matrix.Rotation(a-m,3,t.cross(f)).to_quaternion()@r;o.matrix_world=Matrix.LocRotScale(l,r,s);a=m
        N.wr[i]=math.degrees(a)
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
    G=np.array(N.g.root.matrix_world);z=v@G[2,:3]+G[2,3];N.g.root.location.z+=(-5.2+hop*G[2,2]-z.min())/N.sz.matrix_world.to_scale().z;bpy.context.view_layer.update()
def face(N,tol=.05):
    """손이 얼굴 속으로 파고들지 않고 털에 닿기만 한다. 움직였으면 True"""
    from mathutils.bvhtree import BVHTree
    if not hasattr(N,'hbv'):
        o=max(meshes(N.hd),key=lambda o:(len(o.data.vertices) if o.name.startswith(('head','hd','face')) else 0) or len(o.data.vertices)/1e6);a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);v=(np.c_[a.reshape(-1,3),np.ones(len(a)//3)]@(np.linalg.inv(np.array(N.hd.matrix_world))@np.array(o.matrix_world)).T)[:,:3];N.hbv=BVHTree.FromPolygons([tuple(x) for x in v],[tuple(p.vertices) for p in o.data.polygons])
    H=np.array(N.hd.matrix_world);Hi=np.linalg.inv(H);mv=False
    for i in (0,1):
        for _ in range(3):
            P=(np.c_[N.hsv[i][::4],np.ones(len(N.hsv[i][::4]))]@(Hi@np.array(N.hobj(i).matrix_world)).T)[:,:3];b=(0,None)
            for p in P:
                c,n,j,r=N.hbv.find_nearest(Vector(p))
                if c is not None and r<.6 and (Vector(p)-c).dot(n)<0 and r>b[0]: b=(r,n)
            if b[0]<=tol: break
            n=b[1].copy();n.y=min(n.y,-.25);n.normalize();o=N.hobj(i);m=o.matrix_world.copy();m.translation=m.translation+(Matrix(H).to_3x3()@n)*(b[0]-tol*.6);o.matrix_world=m;mv=True;bpy.context.view_layer.update()
    return mv
