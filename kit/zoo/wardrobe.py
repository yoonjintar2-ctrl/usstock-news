"""옷장 — 몸 SDF 를 조금 부풀린 껍질이라 몸과 똑같은 관절로 휘고, 살이 옷을 뚫지 않는다. dress(Natural, 'pajama' ...) → 옷 조각 목록"""
from zoo import *
def cotton(name,A,B_,w=.105,duty=.36,rough=.82,weave=230,sheen=.35,stitch=(.96,.95,.90)):
    """줄무늬 면: 'pu' 속성을 줄 좌표로 쓴다"""
    m=mat(name,A,rough,sheen=sheen,spec=.25,bump=[('noise',6,.22,.03),('noise',weave,.30,.0025)]);n=m.node_tree;at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='pu'
    def mt(op,a,b=None):
        x=n.nodes.new('ShaderNodeMath');x.operation=op;[n.links.new(v,x.inputs[i]) if hasattr(v,'node') else setattr(x.inputs[i],'default_value',v) for i,v in enumerate((a,b)) if v is not None];return x.outputs[0]
    # 줄 가장자리는 실 한 올만큼 들쭉날쭉하고 부드럽게
    tc=n.nodes.new('ShaderNodeTexCoord');no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=60;n.links.new(tc.outputs['Object'],no.inputs['Vector']);nf=no.outputs['Fac'] if 'Fac' in no.outputs else no.outputs[0]
    fr=mt('FRACT',mt('ADD',mt('DIVIDE',at.outputs['Fac'],w),mt('MULTIPLY',nf,.05)));tri=mt('ABSOLUTE',mt('SUBTRACT',fr,.5));f=mt('SUBTRACT',1.,mt('MINIMUM',1.,mt('MAXIMUM',0.,mt('DIVIDE',mt('SUBTRACT',tri,duty/2-.03),.06))));mx=n.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*A,1);mx.inputs[7].default_value=(*B_,1);n.links.new(f,mx.inputs[0]);P_=n.nodes['Principled BSDF'];P_.inputs['Sheen Roughness'].default_value=.55
    # 재봉선: 'ed'(가장자리에서 박음질 줄까지 거리)=0 인 곳이 살짝 눌리고 실땀이 보인다 + 큰 얼룩으로 천이 균일하지 않게
    ed=n.nodes.new('ShaderNodeAttribute');ed.attribute_name='ed';ab=mt('ABSOLUTE',ed.outputs['Fac']);gr=mt('MAXIMUM',0.,mt('SUBTRACT',1.,mt('DIVIDE',ab,.013)));sx=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(tc.outputs['Object'],sx.inputs[0])
    ds=mt('GREATER_THAN',mt('SINE',mt('MULTIPLY',mt('ADD',mt('ADD',sx.outputs[0],mt('MULTIPLY',sx.outputs[2],.83)),mt('MULTIPLY',sx.outputs[1],.31)),175.)),-.10);th=mt('MULTIPLY',mt('MULTIPLY',.65,mt('LESS_THAN',ab,.0034)),ds)
    n2=n.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=2.2;n.links.new(tc.outputs['Object'],n2.inputs['Vector']);n2f=n2.outputs['Fac'] if 'Fac' in n2.outputs else n2.outputs[0]
    va=mt('SUBTRACT',mt('ADD',.90,mt('MULTIPLY',n2f,.20)),mt('MULTIPLY',gr,.28));sc=n.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';n.links.new(mx.outputs[2],sc.inputs[0]);n.links.new(va,sc.inputs['Scale'])
    m3=n.nodes.new('ShaderNodeMix');m3.data_type='RGBA';m3.inputs[7].default_value=(*stitch,1);n.links.new(th,m3.inputs[0]);n.links.new(sc.outputs[0],m3.inputs[6]);n.links.new(m3.outputs[2],P_.inputs['Base Color'])
    old=P_.inputs['Normal'].links[0].from_socket;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.8;bp.inputs['Distance'].default_value=.011;n.links.new(mt('SUBTRACT',mt('MULTIPLY',th,.35),gr),bp.inputs['Height']);n.links.new(old,bp.inputs['Normal']);n.links.new(bp.outputs['Normal'],P_.inputs['Normal']);return m
def band(B,base,res,lo,hi):
    """몸 겉 둘레의 격자 점만 미리 구해 둔다(옷 조각마다 온 공간을 다시 계산하지 않게)"""
    key=(id(base),round(res,4));C=B.__dict__.setdefault('_band',{})
    if key in C: return C[key][1:]
    lo=np.array(lo,float);n=(np.ceil((np.array(hi)-lo)/res)).astype(int)+1;k=4;m=n//k+2;ax=[lo[i]+np.arange(m[i])*res*k for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);dc=np.concatenate([base(g) for g in np.array_split(G,max(1,len(G)//200000))]).reshape(m);near=(dc<.62)&(dc>-.42);I=np.argwhere(near)
    o=np.stack(np.meshgrid(*[np.arange(-k//2,k//2)]*3,indexing='ij'),-1).reshape(-1,3);J=(I[:,None]*k+o[None]).reshape(-1,3);J=J[((J>=0)&(J<n)).all(1)];P=lo+J*res;d=np.concatenate([base(g) for g in np.array_split(P,max(1,len(P)//300000))]);on=(d<.44)&(d>-.16);C[key]=(base,lo,n,J[on],P[on],d[on]);return C[key][1:]
def relax(v,f,it):
    """가장자리 톱니를 펴는 부드럽게 하기(부피가 줄지 않게 줄였다 늘린다)"""
    from scipy.sparse import coo_matrix
    a=np.r_[f[:,0],f[:,1],f[:,2]];b=np.r_[f[:,1],f[:,2],f[:,0]];A=coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),shape=(len(v),)*2).tocsr();A.data[:]=1;d=np.asarray(A.sum(1)).ravel()[:,None]
    for i in range(it): v=v+.55*(A@v/d-v);v=v-.56*(A@v/d-v)
    return v
class Piece:
    """옷 조각: off(P) 부풀림, keep(P)>0 인 곳만, 두께 th"""
    def __init__(s,N,name,off,keep,m,th=.035,res=.027,pu=None,smooth=True,seam=None,base=None,wf=None,rnd=.012,it=0):
        s.N=N;B=N.B;p=B.p
        from skimage.measure import marching_cubes
        B._b0=B.__dict__.get('_b0') or B.sdf;res=.022 if res<.0235 else .0265;lo,n,J,P,d=band(B,base or B._b0,res,(-2.75,-1.75,p['fz']-.05),(2.75,1.75,p['nz']+.6));kp=np.full(len(P),-1.);G=np.full(n,1.,'float32')
        for i in np.array_split(np.arange(len(P)),max(1,len(P)//400000)):
            kk=keep(P[i]);j=i[kk>-.09]                       # 이 조각이 닿지 않는 점은 버린다
            if len(j): o=off(P[j]);G[tuple(J[j].T)]=smax(smax(d[j]-o,-(d[j]-(o-th)),.012),-kk[kk>-.09],rnd)
        v,fa,_,_=marching_cubes(G,0,spacing=(res,)*3);v=v+lo;v=relax(v,fa,it) if it else v;s.v=v;s.w=B.weights(v);s.w=wf(v,s.w) if wf else s.w;s.o=add_mesh(name,v,fa,m,parent=N.g.root);a=s.o.data.attributes.new('rp','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype('f').ravel())
        if pu is not None: a=s.o.data.attributes.new('pu','FLOAT','POINT');a.data.foreach_set('value',pu(v).astype('f'))
        a=s.o.data.attributes.new('ed','FLOAT','POINT');a.data.foreach_set('value',(keep(v)-seam if seam else np.full(len(v),9.)).astype('f'))
    def pose(s,J,T,dt): setv(s.o,s.N.B.skin(s.v,s.w,J))
FUZZ=True
class Fuzz:
    """천 표면의 짧은 보풀: 윤곽이 칼로 자른 듯 매끈하지 않고 빛을 머금는다"""
    def __init__(s,N,o,q,col,n=60000,L=.0095):
        s.N=N;me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float);me.calc_loop_triangles();f=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
        out=lambda P:N.B.sdf(P)>.03                       # 겉면만
        s.f=Fur('fuzz',v,f,int(n*q),lambda P:L+0*P[:,0],col,lambda P:noise_v(P),N.g.root,rad=.0011/q**.5,mask=lambda P:out(P)*1.,clump=0.,curl=.7,lie=.30,seed=17);s.w=N.B.weights(s.f.P)
    def pose(s,J,T,dt):
        B=s.N.B;P=B.skin(s.f.P,s.w,J);s.f.nrm((B.skin(s.f.P+s.f.N*.02,s.w,J)-P)*50);s.f.write(P,B.skin(s.f.P[:,None]+s.f.D,s.w,J)-P[:,None],False)
def noise_v(P): return np.stack([noise(P,9,41+k) for k in range(3)],1)+np.array([0,0,-.2])
class Bits:
    """몸에 붙는 작은 것(단추·바이어스): 조각마다 붙은 점 하나의 움직임을 그대로 따른다"""
    def __init__(s,N,name,parts,m,rigid=False):
        s.N=N;V=[];F=[];C=[];k=0
        for v,f in parts: V.append(v);F+=[tuple(int(i)+k for i in q) for q in f];C.append(np.tile(v.mean(0),(len(v),1)));k+=len(v)
        s.v=np.concatenate(V);s.w=N.B.weights(np.concatenate(C) if rigid else s.v);s.o=add_mesh(name,s.v,F,m,parent=N.g.root)
    def pose(s,J,T,dt): setv(s.o,s.N.B.skin(s.v,s.w,J))
def front(B,x,z,off):
    """몸 앞면 점: (x,z) 에서 앞(-y)으로 나간 자리"""
    y=np.linspace(-1.75,.1,900);o=[]
    for a,b in zip(np.atleast_1d(x),np.atleast_1d(z)): P=np.c_[np.full(900,a),y,np.full(900,b)];d=B.sdf(P);i=int(np.argmax(d<=off));o.append(P[i])
    return np.array(o)
def neckr(B): p=B.p;return max(p['neck'][1]*.98,(B.nk[4]+.06) if B.nk else 0)
CHIN=dict(rabbit=(-.99,-.90),sheep=(-.18,-.19),fox=(.13,.16),dog=(-.26,-.19),bear=(-.22,-.15),raccoon=(-.61,-.57),deer=(.26,.52))      # chintab.py 로 잰 값(앞 턱·옆 볼 아랫면)
def chinline(N):
    """옷이 올라갈 수 있는 천장 z(P). 깃은 언제나 턱·볼보다 아래다(2026-12-30 사용자 지적: 곰 잠옷 깃이 볼을 덮었다)"""
    if N.nm not in CHIN: return lambda P:np.full(len(P),9.)
    f,sd=CHIN[N.nm];g=.55 if N.nm=='rabbit' else 1.;zf=min(f,sd)-.28*g;zs=sd-.19*g
    return lambda P:zf+(zs-zf)*ss(.55,1.35,np.abs(np.arctan2(P[:,0],-(P[:,1]-.08))))
def pajama(N,q,A=(.50,.60,.74),S=(.095,.17,.36),T=(.80,.76,.66),short=False):
    B=N.B;p=B.p;nz,sz,cz,fz=p['nz'],p['sz'],p['cz'],p['fz'];TL=B.TL;hem=cz+.16*TL;vz=sz-.08*TL                       # 밑단 · V 깃 끝
    Q=lambda P:np.c_[np.abs(P[:,0]),P[:,1:]];sa=lambda P:(Q(P)-B.S)@B.u
    arm=lambda P:(lambda t,a,l:a<np.minimum(t,l))(*B.parts(P));cuff=B.aL*(.42 if short else .985)
    nr=neckr(B);vw=lambda z:.24*min(nr,p['neck'][1]*1.1)*np.clip((z-vz)/(nz-.1-vz),0,1)**.8
    hole=lambda P:np.maximum(np.hypot(P[:,0],P[:,1]-.08)-nr*.97,sz+.16-P[:,2]);vv=lambda P:np.maximum(np.abs(P[:,0])-vw(P[:,2]),P[:,1]+.15);ct_=chinline(N);kn=lambda P:np.minimum(np.minimum(hole(P),vv(P)),ct_(P)-P[:,2])      # 목 구멍 + 앞 V + 턱 아래 천장
    # 주름: 뾰족한 산·넓은 골(천이 접힌 느낌). fold(위상,세기)
    fold=lambda ph,k:k*(np.abs(np.cos(ph*.5))**3-.42)
    def off(P):
        s_=sa(P);A_=arm(P);n=noise(P,2.1,31);w=.075+.020*n+.014*np.sin(s_*19+3*noise(P,1.7,8))*np.exp(-((s_-B.L1)/.42)**2)*A_+fold(s_*17+4.5*noise(P,1.5,8)+2.0*np.sin(np.arctan2(P[:,1],P[:,2]-B.S[2])),.050)*np.exp(-((s_-B.L1*1.02)/.50)**2)*A_+fold(s_*15+5*noise(P,1.6,9),.034)*ss(B.L1*1.35,B.aL*.9,s_)*A_-.030*A_*ss(B.aL*.72,B.aL,s_);z=P[:,2];th=np.arctan2(P[:,0],-P[:,1])
        return w+(~A_)*(.030*ss(sz-.3,hem,z)*np.sin(th*7+2*n)*ss(hem+1.2,hem,z)*.7+.045*ss(sz,hem,z)+fold(np.hypot(np.abs(P[:,0])-B.S[0]*1.05,(z-sz+.35)*1.0)*15+3.5*noise(P,1.4,12),.040)*ss(1.05,.25,np.hypot(np.abs(P[:,0])-B.S[0],z-sz+.35))*ss(.12,.4,np.abs(P[:,0]))+fold(z*9+3.2*np.abs(P[:,0])+5*noise(P,1.2,14),.030)*ss(hem+.95,hem+.35,z)*ss(hem+.02,hem+.18,z))
    kt=lambda P:np.minimum(np.minimum(P[:,2]-hem,kn(P)),np.where(arm(P),cuff-sa(P),9.))
    e1=np.array([0,1.,0])-B.u*B.u[1];e1/=np.linalg.norm(e1);e2=np.cross(B.u,e1)      # 소매 줄은 팔 방향을 축으로(어긋나면 팔꿈치에 부챗살 무늬가 생긴다)
    pu=lambda P:np.where(arm(P),np.arctan2((Q(P)-B.S)@e1,(Q(P)-B.S)@e2)*p['ra'][1]*1.15,np.arctan2(P[:,0],-P[:,1]+.05)*p['rb']*.95)+10
    ct=cotton('잠옷',A,S);tr=mat('바이어스',T,.75,sheen=.3,bump=[('noise',200,.3,.002)]);out=[Piece(N,'pjtop',off,kt,ct,th=.065,pu=pu,seam=.095)]
    # 깃: 목둘레 따라 덧댄 넓은 칼라
    # 둥근 깃(2026-12-29): 넓은 판자 깃이 턱을 떠받친 것처럼 보였다 → 목둘레를 따라 도는 좁은 띠 + 앞에서 둥글게 모이는 끝, 줄무늬는 깃 가장자리와 나란히
    cw=.25;hs=lambda P:-smax(-smax(np.hypot(P[:,0],P[:,1]-.08)-nr*.97,(sz+.16-P[:,2])*.8,.25),-(ct_(P)-P[:,2])*(1.1+.5*ss(.35,1.0,np.abs(P[:,0]))),.06)
    cd=lambda P:smax(hs(P)-cw,.10-(np.abs(P[:,0])-vw(P[:,2])*.9)-.085-9.*np.clip(P[:,1]+.1,0,1),.16)          # >0 이면 깃 밖(앞 가운데는 둥글게 갈라짐)
    kc=lambda P:np.minimum(kn(P)+.02,-cd(P));out.append(Piece(N,'collar',lambda P:.165+.045*ss(sz,hem,P[:,2]),kc,cloth('깃천',tuple(.45*a+.55*b for a,b in zip(A,(.86,.84,.78))),'cotton'),th=.10,res=.022,seam=.035,rnd=.085,it=50))
    # 밑단·소매단·앞여밈 바이어스
    out.append(Piece(N,'trim',lambda P:off(P)+.012,lambda P:np.minimum(np.maximum(np.where(arm(P),-1.,np.minimum(P[:,2]-hem+.004,hem+.055-P[:,2])),np.where(arm(P),np.minimum(cuff+.004-sa(P),sa(P)-cuff+.075),-1.)),kn(P)),tr,th=.05,res=.024))
    zz=np.linspace(vz-.02,hem+.02,60);c=front(B,0*zz+.05,zz,0.);c[:,1]-=off(c)+.004;out.append(Bits(N,'placket',[tube(c,np.full(60,.011),8)],tr))
    pb=mat('자개단추',(.86,.83,.76),.16,coat=.8,sss=.1);bt=[]
    for z in np.linspace(vz-.16,hem+.24,4):
        c=front(B,-.035,z,0.)[0];c[1]-=float(off(c[None])[0])+.020;v,f=mesh_sdf(lambda P:smax(smax(ell(P,(0,0,0),(.066,.026,.066)),-ell(P,(0,-.036,0),(.046,.022,.046)),.006),-np.minimum.reduce([ell(P,(a,-.0,b),(.0105,.05,.0105)) for a in (-.017,.017) for b in (-.017,.017)]),.003),(-.09,-.05,-.09),(.09,.05,.09),.0065);bt.append((v+c,f))
    out.append(Bits(N,'pjbtn',bt,pb,rigid=True))
    # 가슴 주머니
    px,pz,pw,ph=.42*p['rb'],sz-.30*TL,.20*p['rb'],.17*TL;kp=lambda P:np.minimum(np.minimum(pw-np.abs(P[:,0]-px),P[:,2]-pz+ph),pz-P[:,2])-9.*(P[:,1]>0);out.append(Piece(N,'pocket',lambda P:off(P)+.018,kp,ct,th=.03,res=.022,pu=pu,seam=.026));out.append(Piece(N,'pkt',lambda P:off(P)+.026,lambda P:np.minimum(np.minimum(pw+.004-np.abs(P[:,0]-px),P[:,2]-pz+.045),pz+.006-P[:,2])-9.*(P[:,1]>0),tr,th=.035,res=.022))
    # 바지
    an=B.A[2]+(.22 if p['foot']=='long' else .08);wz=cz+.34*TL
    def op(P): z=P[:,2];n=noise(P,2.3,77);return .055+.018*n+.035*ss(cz,an,z)+.016*np.sin(z*17+4*noise(P,1.5,5))*np.exp(-((z-B.K[2])/.40)**2)+fold(z*15+5*noise(P,1.4,6)+1.5*P[:,0],.046)*np.exp(-((z-B.K[2]-.05)/.42)**2)+fold(z*17+5*noise(P,1.5,16),.044)*ss(an+.75,an+.2,z)*ss(an+.03,an+.12,z)+fold(np.abs(P[:,0])*10-z*7+3*noise(P,1.4,18),.034)*ss(.75,.15,np.abs(z-cz-.12))
    kb=lambda P:np.minimum(np.minimum(P[:,2]-an,wz-P[:,2]),np.where(arm(P),-1.,9.));out.append(Piece(N,'pjpants',op,kb,ct,th=.055,seam=.095,pu=lambda P:np.arctan2(np.abs(P[:,0])-B.H[0],-P[:,1]+.05)*p['rl'][0]*1.1+10));out.append(Piece(N,'ptrim',lambda P:op(P)+.012,lambda P:np.minimum(P[:,2]-an+.004,an+.06-P[:,2]),tr,th=.045,res=.024))
    Ac,Sc=np.array(A),np.array(S);fc=lambda pf:lambda P:np.where((np.abs(np.mod(pf(P)/.105+.02,1)-.5)<.18)[:,None],Sc,Ac);pp=[x for x in out if x.o.name.startswith('pjpants')][0]      # 보풀 색=그 자리 줄 색
    ppu=lambda P:np.arctan2(np.abs(P[:,0])-B.H[0],-P[:,1]+.05)*p['rl'][0]*1.1+10;fz=[Fuzz(N,out[0].o,q,fc(pu),17000),Fuzz(N,pp.o,q,fc(ppu),11000)] if FUZZ else [];out+=fz
    N.cov.append(lambda P:np.maximum.reduce([ss(-.07,-.01,np.where(arm(P),kt(P)-.34,kt(P))),ss(-.05,.03,kb(P)),ss(-.34,-.24,kn(P))*(P[:,2]>sz-.10)*ss(.05,-.02,P[:,2]-ct_(P))*(1-ss(.12,-.10,P[:,1])*ss(vw(P[:,2])*.95,vw(P[:,2])*.55,np.abs(P[:,0])))]));return out
def dress(N,wear,q):
    o=[]
    for w in wear.split('+'): o+=globals()[w](N,q)
    return o
def bangle(N,q):
    """화면 왼쪽 손목(손을 드는 쪽)에 두꺼운 금팔찌. 손목 뼈와 함께 돈다"""
    B=N.B;p=B.p;u=np.array(B.u,float);e1=np.array([0,1.,0])-u*u[1];e1/=np.linalg.norm(e1);e2=np.cross(u,e1);gd=mat('금팔찌',(.95,.55,.11),.16,metal=1.,coat=.5);V=[]
    for sx in (-1,):
        c=B.S+u*B.aL*.90;r=p['ra'][2]+p['fur']*.30;a=np.linspace(0,2*np.pi,65)
        for k,(dr,ds,w) in enumerate(((0,0,.052),(.012,.062,.030),(.012,-.062,.030))):
            P=c+u*ds+(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2)*(r+dr);P[:,0]*=sx;v,f=tube(P,np.full(65,w),12);V.append((v,f))
    return [Bits(N,'bangle',V,gd)]

# ====================================================================== 2026-12-29 새 옷: 윗옷·바지·치마 틀 하나로 여러 벌
def cloth(name,col,kind='weave',col2=None,rough=.82,sheen=.3):
    """천 재질. 무늬는 쉬는 자세 좌표(rp)에 붙어 몸이 움직여도 미끄러지지 않는다. kind weave 평직 | knit 뜨개 골 | nylon 등산복 | silk 한복감(광택 없는 무명·명주, 발행인 12/29: 한복은 매트하게) | flower 꽃무늬 | check 체크"""
    m=mat(name,col,dict(nylon=.55,silk=.96).get(kind,rough),sheen=.15 if kind=='silk' else sheen,spec=.06 if kind=='silk' else .35);n=m.node_tree;N=n.nodes.new;L=n.links.new;I=n.nodes['Principled BSDF'].inputs;rp=N('ShaderNodeAttribute');rp.attribute_name='rp';V=rp.outputs['Vector'];last=None
    def fac(t): return t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0]
    def bump(h,st,di):
        nonlocal last
        b=N('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;L(h,b.inputs['Height']);last and L(last,b.inputs['Normal']);last=b.outputs[0]
    def no(sc,de=4): t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=de;L(V,t.inputs['Vector']);return fac(t)
    def mt(op,a,b=None):
        x=N('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,b)):
            if v is not None: L(v,x.inputs[i]) if hasattr(v,'node') else setattr(x.inputs[i],'default_value',v)
        return x.outputs[0]
    big=no(2.4,2);bump(no(7),.25,.03);sx=N('ShaderNodeSeparateXYZ');L(V,sx.inputs[0]);X,Y,Z=sx.outputs
    if kind=='knit':
        r=mt('SINE',mt('MULTIPLY',X,95.));c=mt('SINE',mt('ADD',mt('MULTIPLY',Z,120.),mt('MULTIPLY',mt('ABSOLUTE',r),1.6)));bump(mt('ADD',mt('ABSOLUTE',r),mt('MULTIPLY',c,.35)),.55,.010)
    else: bump(no(210 if kind!='nylon' else 60),.30,.003)
    def mix(f,a,b):
        x=N('ShaderNodeMix');x.data_type='RGBA';L(f,x.inputs[0])
        for i,v in ((6,a),(7,b)): L(v,x.inputs[i]) if hasattr(v,'node') else setattr(x.inputs[i],'default_value',(*v,1))
        return x.outputs[2]
    out=mix(big,tuple(np.array(col)*.82),tuple(np.minimum(1,np.array(col)*1.14)))
    if kind=='flower':                                        # 몸뻬 꽃무늬: 꽃잎 다섯 + 노란 술 + 잎
        for sc,pc,off in ((3.4,col2 or (.72,.10,.16),0.),(4.3,(.78,.60,.52),5.),(5.6,(.12,.30,.13),9.)):
            mp=N('ShaderNodeVectorMath');mp.operation='ADD';L(V,mp.inputs[0]);mp.inputs[1].default_value=(off,off*.7,off*.3);w=N('ShaderNodeTexVoronoi');w.inputs['Scale'].default_value=sc;w.inputs['Randomness'].default_value=.75;L(mp.outputs[0],w.inputs['Vector']);d=w.outputs['Distance'];nz=no(16,1);d=mt('ADD',d,mt('MULTIPLY',mt('SUBTRACT',nz,.5),.32));f=mt('MULTIPLY',mt('SUBTRACT',.27 if sc<5 else .19,d),30.);f=mt('MINIMUM',1.,mt('MAXIMUM',0.,f));out=mix(f,out,pc)
            if sc<5: g=mt('MINIMUM',1.,mt('MAXIMUM',0.,mt('MULTIPLY',mt('SUBTRACT',.07,d),50.)));out=mix(g,out,(.82,.56,.08))
    if kind=='check':
        a=mt('LESS_THAN',mt('FRACT',mt('MULTIPLY',X,4.2)),.45);b=mt('LESS_THAN',mt('FRACT',mt('MULTIPLY',Z,4.2)),.45);out=mix(mt('MULTIPLY',mt('ADD',a,b),.42),out,col2 or (.7,.1,.1))
    ed=N('ShaderNodeAttribute');ed.attribute_name='ed';ab=mt('ABSOLUTE',ed.outputs['Fac']);gr=mt('MAXIMUM',0.,mt('SUBTRACT',1.,mt('DIVIDE',ab,.012)));bump(mt('MULTIPLY',gr,-1.),.7,.010);out=mix(mt('MULTIPLY',gr,.30),out,tuple(np.array(col)*.45));L(out,I['Base Color']);L(last,I['Normal']);return m
class Fit:
    """몸마다 다른 자리값: 목 구멍·팔·밑단·주름"""
    def __init__(s,N):
        B=s.B=N.B;p=s.p=B.p;s.N=N;s.nz,s.sz,s.cz,s.fz=p['nz'],p['sz'],p['cz'],p['fz'];s.TL=B.TL;s.nr=neckr(B);s.ny=B.nk[0] if B.nk else .08;s.rb=p['rb'];s.an=B.A[2]+(.22 if p['foot']=='long' else .08);s.f=p['fur']*.32;s.ceil=chinline(N)
    def Q(s,P): return np.c_[np.abs(P[:,0]),P[:,1:]]
    def sa(s,P): return (s.Q(P)-s.B.S)@s.B.u
    def arm(s,P): t,a,l=s.B.parts(P);return a<np.minimum(t,l)
    def th(s,P): return np.arctan2(P[:,0],-P[:,1]+.05)
    def fold(s,ph,k): return k*(np.abs(np.cos(ph*.5))**3-.42)
    def neck(s,P,vz,w=1.,wide=1.03,pw=.85,dz=.16):
        """목 구멍 + 앞 V(vz 까지). w 는 V 의 넓이"""
        vw=.44*s.nr*w*np.clip((P[:,2]-vz)/(s.nz-.1-vz),0,1)**pw;return np.minimum.reduce([np.maximum(np.hypot(P[:,0],P[:,1]-s.ny)-s.nr*wide,s.sz+dz-P[:,2]),np.maximum(np.abs(P[:,0])-vw,P[:,1]+.15),s.ceil(P)-P[:,2]])
    def off(s,hem,base=.065,loose=1.,slv=0.):
        """몸에서 뜨는 두께: 털 길이만큼 띄우고 팔꿈치·겨드랑이·허리에 주름"""
        B=s.B
        def f(P):
            z=P[:,2];sa=s.sa(P);A=s.arm(P);n=noise(P,2.1,31);w=base+s.f+.016*n;w=w+A*(s.fold(sa*17+4.5*noise(P,1.5,8),.040*loose)*np.exp(-((sa-B.L1*1.02)/.45)**2)+slv*ss(B.L1*.5,B.aL*.9,sa));w=w+(~A)*(.050*loose*ss(s.sz,hem,z)+.022*loose*np.sin(s.th(P)*7+2*n)*ss(s.sz-.5,hem,z)+s.fold(np.hypot(np.abs(P[:,0])-B.S[0],z-s.sz+.35)*15+3.5*noise(P,1.4,12),.030*loose)*ss(1.,.25,np.hypot(np.abs(P[:,0])-B.S[0],z-s.sz+.35))*ss(.12,.4,np.abs(P[:,0])));return w
        return f
    def cover(s,k,pad=.02): s.N.cov.append(lambda P:ss(-pad-.05,-pad+.03,k(P)))
def still(k):
    """팔을 들어도 옷 몸판은 조금만 따라간다(소매 없는 옷의 진동·끈이 뾰족하게 뜯기지 않게)"""
    def f(P,w): w=dict(w);w['S']=w['S']*k;w['E']=0*w['E'];return w
    return f
def bstrip(F,off,x,z0,z1,w,m,name,n=60,dy=.012,r=.010):
    zz=np.linspace(z0,z1,n);xx=x(zz) if callable(x) else 0*zz+x;c=front(F.B,xx,zz,0.);c[:,1]-=off(c)+dy;return Bits(F.N,name,[tube(c,np.full(n,r),8)],m)
def buttons(F,off,x,zs,m,r=.055,name='nbtn'):
    bv,bf=mesh_sdf(lambda P:smax(ell(P,(0,0,0),(r,r*.42,r)),-ell(P,(0,-r*.56,0),(r*.68,r*.34,r*.68)),.005),(-r*1.4,)*3,(r*1.4,)*3,r/7);o=[]
    for z in zs: xx=float(x(np.array([z]))[0]) if callable(x) else x;c=front(F.B,xx,z,0.)[0];c[1]-=float(off(c[None])[0])+.016;o.append((bv+c,bf))
    return Bits(F.N,name,o,m,rigid=True)
def trousers(N,q,m,trim=None,loose=1.,hemz=None,waist=None,cuffin=0.):
    F=Fit(N);B=F.B;an=hemz or F.an;wz=waist or F.cz+.30*F.TL
    def op(P): z=P[:,2];n=noise(P,2.3,77);return .050+F.f+.018*n+loose*.045*ss(F.cz,an+.35,z)*(1-cuffin*ss(an+.30,an+.03,z))+F.fold(z*15+5*noise(P,1.4,6)+1.5*P[:,0],.040)*np.exp(-((z-B.K[2]-.05)/.42)**2)+F.fold(z*17+5*noise(P,1.5,16),.040*loose)*ss(an+.75,an+.2,z)*ss(an+.03,an+.12,z)
    kb=lambda P:np.minimum(np.minimum(P[:,2]-an,wz-P[:,2]),np.where(F.arm(P),-1.,9.));o=[Piece(N,'npants',op,kb,m,th=.055,seam=.07)]
    if trim: o.append(Piece(N,'nptrim',lambda P:op(P)+.012,lambda P:np.minimum(np.minimum(P[:,2]-an+.004,an+.075-P[:,2]),np.where(F.arm(P),-1.,9.)),trim,th=.045,res=.024))
    F.cover(kb);return o
def hatfit(N):
    """머리 꼭대기 자리: (붙일 부모, 가운데 y, 모자 밑 z, 각도별 반지름 함수, 배율)"""
    c=getattr(N,'cute',None);g=N.g
    if N.nm=='tiger': par,v=g.hd,g.hv
    else:
        import cute;S=cute.SP[N.nm];par=N.hd;f=lambda P:np.min([1e9*np.ones(len(P))],0);P=[]
        d=np.random.default_rng(1).normal(size=(9000,3));d/=np.linalg.norm(d,axis=1)[:,None];cc,r,_=S['parts'][0];v=(np.array(cc)+d*np.array(r))*S['cs']+np.array(S['off'])
    top=v[:,2].max();z0=top-.30;z0=top-.24;m=np.abs(v[:,2]-z0)<.05;yc=(v[m,1].max()+v[m,1].min())/2;a=np.linspace(-np.pi,np.pi,49);ang=np.arctan2(v[m,1]-yc,v[m,0]);r=np.hypot(v[m,0],v[m,1]-yc);R=np.array([r[np.abs((ang-x+np.pi)%(2*np.pi)-np.pi)<.22].max() for x in a]);R[-1]=R[0];return par,yc,z0,top,(lambda t:np.interp((t+np.pi)%(2*np.pi)-np.pi,a,R))
def hathead(N,col=(.34,.10,.045),band=(.05,.045,.04)):
    """등산 모자: 두 귀 사이에 얹는 챙 모자"""
    par,yc,z0,top,R=hatfit(N);h=top-z0;e=empty('hat_n',(0,0,0),par.parent);e.matrix_basis=par.matrix_basis@Matrix.Translation((0,yc,z0))@Matrix.Rotation(-.12,4,'X')      # 머리를 바꿔 달 때 함께 숨겨지지 않게 목에 붙인다
    m=mat('등산모',col,.72,sheen=.25,bump=[('noise',160,.30,.006),('noise',7,.25,.03)]);pr=[(0,h+.25),(.35,h+.245),(.68,h+.21),(.88,h+.09),(.97,h*.45),(1.03,.05),(1.05,.0)];br=[(1.08,-.005),(1.22,-.045),(1.40,-.10),(1.50,-.14),(1.515,-.155),(1.50,-.160),(1.38,-.120),(1.20,-.065),(1.04,-.02),(.98,.02)];p=np.array([(max(a,.002),b) for a,b in pr+br]);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];tt=np.linspace(0,t[-1],80);p=np.c_[np.interp(tt,t,p[:,0]),np.interp(tt,t,p[:,1])]
    for _ in range(3): p[1:-1]=p[:-2]*.25+p[1:-1]*.5+p[2:]*.25
    def fn(v): a=np.arctan2(v[:,1],v[:,0]);k=np.hypot(v[:,0],v[:,1]);b=ss(1.05,1.5,k);r=(R(a)+.055)*np.minimum(k,1.05)+np.maximum(k-1.05,0)*.62;return np.c_[np.cos(a)*r,np.sin(a)*r,v[:,2]+b*(.035*np.sin(2*a+.6)+.02*np.sin(3*a+1))+.008*noise(v,4,8)]
    v,f=lathe(p,120,fn);add_mesh('hat',v,[x[::-1] for x in f],m,parent=e);a=np.linspace(0,2*np.pi,121);c=fn(np.c_[1.045*np.cos(a),1.045*np.sin(a),0*a+.045]);add_mesh('hband',*tube(c+np.array([0,0,.01]),np.full(121,.026),10,False),mat('모자끈',band,.7),parent=e);return []
def capmesh(e,R,h,k=1.):
    """택시 기사 모자: 앞이 살짝 솟은 둥근 윗면, 금줄 띠, 앞 챙. R(각도)=머리 둘레 반지름, 앞은 -y"""
    na=mat('기사모자',(.018,.030,.075),.62,sheen=.2,bump=[('noise',150,.25,.005)]);p=np.array([(.002,h+.20),(.45,h+.20),(.85,h+.17),(1.12,h+.10),(1.215,h+.045),(1.21,h+.01),(1.12,h*.72),(1.02,h*.52),(1.005,h*.45),(1.005,-.02),(.96,-.03),(.95,.05)]);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];tt=np.linspace(0,t[-1],90);p=np.c_[np.interp(tt,t,p[:,0]),np.interp(tt,t,p[:,1])]
    for _ in range(3): p[1:-1]=p[:-2]*.25+p[1:-1]*.5+p[2:]*.25
    def fn(v): a=np.arctan2(v[:,1],v[:,0]);r=(R(a)+.05*k)*np.hypot(v[:,0],v[:,1]);up=ss(h*.55,h+.05,v[:,2])*np.maximum(0,-np.sin(a))*.16*k;return np.c_[np.cos(a)*r,np.sin(a)*r,v[:,2]*k+up]
    v,f=lathe(p,120,fn);add_mesh('hat',v,[x[::-1] for x in f],na,parent=e);a=np.linspace(0,2*np.pi,121)
    for z,w,m in ((.045,.020,mat('기사금줄',(.72,.46,.10),.3,metal=1)),(h*.45,.020,mat('기사금줄',(.72,.46,.10),.3,metal=1))): c=fn(np.c_[1.02*np.cos(a),1.02*np.sin(a),0*a+z]);add_mesh('hband',*tube(c,np.full(121,w*k),10,False),m,parent=e)
    U,V=40,10;q=[]
    for j in range(V+1):
        for i in range(U+1): t=-np.pi/2+(i/U-.5)*2.15;w=np.sqrt(max(0,1-(2*i/U-1)**2))**.8;r=(R(np.array([t]))[0]+.05*k)+j/V*.52*k*w;q.append((r*np.cos(t),r*np.sin(t),(-.01-.20*(j/V)**1.4*w)*k))
    f=[(j*(U+1)+i,j*(U+1)+i+1,(j+1)*(U+1)+i+1,(j+1)*(U+1)+i) for j in range(V) for i in range(U)];add_mesh('hvisor',np.array(q),f,mat('기사챙',(.008,.009,.012),.16,coat=1.),parent=e).modifiers.new('두께','SOLIDIFY').thickness=.035*k
    F=R(np.array([-np.pi/2]))[0]+.05*k;a=np.linspace(0,np.pi,24);b=np.linspace(0,2*np.pi,33);A_,B_=np.meshgrid(a,b,indexing='ij');V_=np.c_[(np.sin(A_)*np.cos(B_)).ravel()*.095*k,-F-.03*k+(np.sin(A_)*np.sin(B_)).ravel()*.03*k,h*.28*k+.03+np.cos(A_).ravel()*.075*k];add_mesh('hbadge',V_,[(r*33+c,r*33+c+1,(r+1)*33+c+1,(r+1)*33+c) for r in range(23) for c in range(32)],mat('기사금줄',(.72,.46,.10),.3,metal=1),parent=e)
def capdriver(N):
    par,yc,z0,top,R=hatfit(N);e=empty('hat_n',(0,0,0),par.parent);e.matrix_basis=par.matrix_basis@Matrix.Translation((0,yc,z0+.02))@Matrix.Rotation(-.10,4,'X');capmesh(e,R,top-z0);return []
def driver(N,q): return hike(N,q,(.030,.050,.105),(.016,.024,.050),capdriver)
def driver_off(N,q): return hike(N,q,(.030,.050,.105),(.016,.024,.050),lambda N:[])
def hike(N,q,A=(.42,.045,.035),B2=(.045,.050,.060),hat=None):
    """등산 조끼: 앞 지퍼, 주머니 넷, 어깨 덧천"""
    F=Fit(N);B=F.B;hem=F.cz+.20*F.TL;vz=F.sz-.02;off=F.off(hem,.075,.8);m=cloth('조끼천',A,'nylon');d=cloth('덧천',B2,'nylon');zp=mat('지퍼',(.62,.62,.60),.3,metal=1.)
    ah=lambda P:(lambda t,a,l:np.maximum((a-np.minimum(t,l))-.05,.03-F.sa(P)))(*B.parts(P));st=still(.35);k=lambda P:np.minimum(np.minimum(P[:,2]-hem,F.neck(P,vz,.9)),ah(P));o=[Piece(N,'nvest',off,k,m,th=.06,seam=.06,wf=st)]
    o.append(Piece(N,'nyoke',lambda P:off(P)+.014,lambda P:np.minimum(k(P)+.002,P[:,2]-F.sz+.02+.10*np.abs(P[:,0])),d,th=.045,res=.025,wf=st));o.append(Piece(N,'nhem',lambda P:off(P)+.012,lambda P:np.minimum(k(P)+.004,hem+.07-P[:,2]),d,th=.05,res=.025,wf=st))
    o.append(bstrip(F,off,0.,F.sz-.06,hem+.02,0,zp,'nzip',r=.016))
    pt,pb=F.sz-.20*F.TL,hem+.12;ps=pt-pb                 # 위아래 주머니가 겹치지 않게 남은 길이를 나눈다
    for zt,h,x0,w in ((pt,.32*ps,.40*F.rb,.17*F.rb),(pb+.46*ps,.46*ps,.46*F.rb,.22*F.rb)):
        kp=lambda P,zt=zt,h=h,x0=x0,w=w:np.minimum(np.minimum(w-np.abs(np.abs(P[:,0])-x0),P[:,2]-zt+h),zt-P[:,2])-9.*(P[:,1]>0)-9.*F.arm(P);o.append(Piece(N,'npk',lambda P:off(P)+.040,kp,m,th=.05,res=.024,seam=.022));o.append(Piece(N,'nflap',lambda P:off(P)+.054,lambda P,zt=zt,x0=x0,w=w:np.minimum(np.minimum(w+.012-np.abs(np.abs(P[:,0])-x0),P[:,2]-zt+.075),zt+.012-P[:,2])-9.*(P[:,1]>0)-9.*F.arm(P),d,th=.045,res=.024))
    F.cover(k,.05);(hat or hathead)(N);return o
def cardigan(N,q,A=(.36,.13,.17),T=(.80,.74,.62)):
    """카디건: 앞이 살짝 열린 뜨개옷, 골지 단"""
    F=Fit(N);B=F.B;hem=F.cz+.13*F.TL;vz=F.sz-.40*F.TL;off=F.off(hem,.080,1.);m=cloth('뜨개',A,'knit',rough=.92,sheen=.5);t=cloth('골지',tuple(np.array(A)*.62),'knit',rough=.92,sheen=.5);cuff=B.aL*.97
    gap=lambda P:np.where(P[:,1]<.1,np.abs(P[:,0])-(.05+.05*ss(vz,hem,P[:,2])),9.);k=lambda P:np.minimum.reduce([P[:,2]-hem,F.neck(P,vz,1.15),gap(P),np.where(F.arm(P),cuff-F.sa(P),9.)]);o=[Piece(N,'ncard',off,k,m,th=.075)]
    o.append(Piece(N,'ncband',lambda P:off(P)+.018,lambda P:np.minimum(np.minimum(k(P)+.004,.085-np.minimum(F.neck(P,vz,1.15),gap(P))),np.where(F.arm(P),-1.,9.)),t,th=.07,res=.025))
    o.append(Piece(N,'ncrib',lambda P:off(P)+.010,lambda P:np.maximum(np.minimum(k(P)+.003,np.where(F.arm(P),-1.,hem+.13-P[:,2])),np.where(F.arm(P),np.minimum(cuff+.003-F.sa(P),F.sa(P)-cuff+.13),-1.)),t,th=.06,res=.025));o.append(buttons(F,off,.115,np.linspace(vz-.06,hem+.16,4),mat('카디건단추',T,.25,coat=.6),.058));F.cover(k,.06);return o
def shirt(N,q,A=(.80,.82,.84),TI=(.33,.035,.055),P_=(.045,.055,.085)):
    """셔츠+넥타이+바지"""
    F=Fit(N);B=F.B;hem=F.cz+.20*F.TL;vz=F.nz-.16;off=F.off(hem,.058,.8);m=cloth('셔츠',A);cuff=B.aL*.97;nk=lambda P:F.neck(P,vz-.16,.55);k=lambda P:np.minimum.reduce([P[:,2]-hem,nk(P),np.where(F.arm(P),cuff-F.sa(P),9.)]);o=[Piece(N,'nshirt',off,k,m,th=.055,seam=.05)]
    o.append(Piece(N,'nscol',lambda P:off(P)+.045+.03*ss(.02,.16,nk(P)),lambda P:np.minimum(np.minimum(nk(P)+.015,.15+.10*ss(.05,.28,np.abs(P[:,0]))*ss(0,-.2,P[:,1])-nk(P)),np.where(P[:,1]<0,np.minimum(P[:,2]-vz+.42-.35*np.clip(np.abs(P[:,0])-.18,0,1),np.abs(P[:,0])-.02-.62*(vz+.06-P[:,2])),P[:,2]-F.sz+.10)),m,th=.05,res=.022,seam=.03,rnd=.03,it=18))
    tw=lambda z:np.interp(z,[hem+.05,hem+.16,vz-.38,vz-.25],[.0,.125,.062,.050]);ti=cloth('넥타이',TI,'silk',rough=.45);zt=vz-.16;kt=lambda P:np.minimum(np.minimum(tw(P[:,2])-np.abs(P[:,0]),zt-P[:,2]),P[:,2]-hem-.05)-9.*(P[:,1]>0);o.append(Piece(N,'ntie',lambda P:off(P)+.030,kt,ti,th=.03,res=.02))
    o.append(Piece(N,'nknot',lambda P:off(P)+.062,lambda P:np.minimum(.060+.35*(P[:,2]-zt)-np.abs(P[:,0]),np.minimum(zt+.085-P[:,2],P[:,2]-zt+.04))-9.*(P[:,1]>0),ti,th=.06,res=.02));o+=trousers(N,q,cloth('양복바지',P_),waist=hem+.07);o.append(Piece(N,'nbelt',lambda P:off(P)+.020,lambda P:np.minimum(P[:,2]-hem+.045,hem+.055-P[:,2])-9.*F.arm(P),mat('허리띠',(.035,.018,.010),.35,coat=.4),th=.05,res=.024));F.cover(k,.05);return o
def patient(N,q): return pajama(N,q,A=(.74,.82,.83),S=(.27,.50,.58),T=(.42,.62,.68))
def tee(N,q,A,kind='weave',slv=.45):
    F=Fit(N);B=F.B;hem=F.cz+.18*F.TL;off=F.off(hem,.060,1.);zr=max(B.nk[1]+.10 if B.nk else -99,F.sz+.32);nk=lambda P:zr+.38*np.clip(P[:,1]-F.ny,-.7,.35)-P[:,2]+.10*np.minimum(np.abs(P[:,0]),.6);k=lambda P:np.minimum.reduce([P[:,2]-hem,nk(P),np.where(F.arm(P),B.aL*slv-F.sa(P),9.)]);m=cloth('윗도리',A,kind);F.cover(lambda P:np.minimum(k(P),nk(P)-.04),.05);return F,off,nk,[Piece(N,'ntee',off,k,m,th=.055,seam=.055)]
def farm(N,q):
    """밭일: 꽃무늬 몸뻬 + 헐렁한 윗도리 + 목에 두른 수건"""
    F,off,nk,o=tee(N,q,(.52,.45,.60));B=F.B;o+=trousers(N,q,cloth('몸뻬',(.10,.07,.20),'flower'),loose=2.0,cuffin=.9,waist=F.cz+.30*F.TL);tw=mat('수건',(.86,.84,.78),.95,sheen=.6,bump=[('noise',120,.7,.010)]);bl=mat('수건줄',(.20,.42,.66),.95,sheen=.5,bump=[('noise',120,.7,.010)]);zb=F.sz-.42*F.TL
    ring=lambda P:.135-np.abs(nk(P)-.02);x0=.48*F.nr;hang=lambda P:np.minimum(np.minimum(.13*F.nr/.6-np.abs(np.abs(P[:,0])-x0-.02),P[:,2]-zb),nk(P)+.02)-9.*(P[:,1]>0);kt=lambda P:np.maximum(ring(P),hang(P))-9.*F.arm(P);tf=lambda P:off(P)+.085+.012*np.sin(P[:,2]*14+3*P[:,0]);o.append(Piece(N,'ntowel',tf,kt,tw,th=.08,res=.026))
    for dz in (.06,.11): o.append(Piece(N,'ntline',lambda P:tf(P)+.006,lambda P,dz=dz:np.minimum(hang(P)-.004,.014-np.abs(P[:,2]-zb-dz)),bl,th=.03,res=.018))
    return o
# ---------- 두 다리를 함께 덮는 자락(앞치마·두루마기)
def skirt(F,hem,flare=1.10):
    """몸통에서 밑단까지 이어지는 종 모양. 가운데는 두 다리의 평균으로 움직여 갈라지지 않는다"""
    B=F.B;p=F.p;zt=F.cz+.38*F.TL;ry=max(r[1] for c,r in p['tor'])
    def base(P):
        z=P[:,2];u=np.clip((zt-z)/(zt-hem),0,1);rx=F.rb*(.86+(flare-.86)*u);y0=.03;r=np.hypot(P[:,0]/rx,(P[:,1]-y0)/(ry*(.84+(flare-.84)*u)));c=np.maximum((r-1)*rx*.9,np.maximum(z-zt-.1,hem-.3-z));t,a,l=B.parts(P);return smin(np.minimum(B.sdf(P)+9.*(a<np.minimum(t,l)),l),c,.12)
    def wf(P,w):
        w=dict(w);k=.62*ss(.0,.45,np.abs(P[:,0]));lo=ss(F.cz+.25,F.cz-.35,P[:,2]);w['S']=0*k;w['E']=0*k;w['H']=np.maximum(w['H'],lo)*k;w['K']=w['K']*k*.5;w['A']=0*k;w['B']=ss(F.cz+.15,F.cz+1.25,P[:,2]);return w
    return base,wf
def apron(N,q,A=(.70,.58,.40),B2=(.50,.10,.08)):
    """앞치마: 가슴받이 + 치마 자락 + 목끈·허리끈 + 주머니"""
    F=Fit(N);hem=F.B.K[2]-.05;wz=F.cz+.46*F.TL;tp=F.sz-.12*F.TL;off=F.off(hem,.075,.6);m=cloth('앞치마',A);t=cloth('앞치마끈',B2);base,wf=skirt(F,hem);o=[]
    bw=lambda z:F.rb*np.interp(z,[wz,tp],[.62,.36]);kb=lambda P:np.minimum(np.minimum(bw(P[:,2])-np.abs(P[:,0]),tp-P[:,2]),P[:,2]-wz+.05)-9.*(P[:,1]>.05)-9.*F.arm(P);o.append(Piece(N,'nbib',off,kb,m,th=.04,seam=.045,wf=still(0)))
    o2=lambda P:.075+F.f+.030*np.sin(F.th(P)*9+2*noise(P,1.5,3))*ss(wz,hem,P[:,2]);r=.16;kd=lambda P:np.minimum(np.minimum(P[:,2]-hem-r*ss(.55,1.35,np.abs(F.th(P)))**2,wz-P[:,2]),1.62-np.abs(F.th(P)));o.append(Piece(N,'nskirt',o2,kd,m,th=.04,base=base,wf=wf,seam=.05));o.append(Piece(N,'nshem',lambda P:o2(P)+.010,lambda P:np.minimum(kd(P)+.004,.045-kd(P))-9.*(P[:,2]>wz-.06),t,th=.045,base=base,wf=wf,res=.025))
    o.append(Piece(N,'nwaist',lambda P:off(P)+.018,lambda P:.050-np.abs(P[:,2]-wz)-9.*F.arm(P),t,th=.045,res=.024,wf=still(0)));x0=.27*F.rb;sl=.13*F.TL                       # 끈은 앞에서 가슴받이 위로 내려와 단추로 물리고, 뒤에서는 허리끈까지 이어진다
    o.append(Piece(N,'nbtop',lambda P:off(P)+.012,lambda P:np.minimum(kb(P)+.004,.042-(tp-P[:,2])),t,th=.045,res=.022,wf=still(0)))
    o.append(Piece(N,'nstrap',lambda P:off(P)+.034,lambda P:np.minimum(.050-np.abs(np.abs(P[:,0])-np.interp(P[:,2],[tp,F.nz-.12],[x0,F.nr*.92])),np.minimum(np.where(P[:,1]>.05,P[:,2]-wz+.02,P[:,2]-tp+sl-.020*(1-(np.abs(np.abs(P[:,0])-x0)/.05)**2)),F.nz+.05-P[:,2])),t,th=.05,res=.020,wf=still(0)))
    bm=mat('앞치마단추',(.80,.74,.62),.45,coat=.3);[o.append(buttons(F,lambda c:off(c)+.045,sx*x0,[tp-sl+.075],bm,r=.040,name='nabtn')) for sx in (-1,1)]
    pw=.34*F.rb;pz=wz-.12*F.TL;o.append(Piece(N,'napk',lambda P:o2(P)+.022,lambda P:np.minimum(np.minimum(pw-np.abs(P[:,0]),P[:,2]-pz+.20*F.TL),pz-P[:,2])-9.*(P[:,1]>0),m,th=.04,base=base,wf=wf,seam=.028,res=.024));return o
def hanbok_(N,q,A,G,long=False,lining=None):
    """한복 깃(2027-01-02 새로 짬): 왼 자락(화면 오른쪽)이 오른 자락 위로 덮여 y 자로 여며진다. 앞가슴은 절대 벌어지지 않고, 목 밑 작은 틈에는 흰 속저고리가 보인다. 소매 끝에도 흰 속소매."""
    F=Fit(N);B=F.B;hem=F.B.K[2]-.30 if long else F.cz+.34*F.TL;off=F.off(max(hem,F.cz+.2),.080,.6,slv=.055);m=cloth('명주',A,'silk');w=cloth('동정',(.88,.87,.83));g=cloth('고름',G,'silk');gm=m if not lining else cloth('깃',lining,'silk');cuff=B.aL*.96;o=[]
    base,wf=(None,None);wz=F.cz+.36*F.TL
    c0=float(np.min(F.ceil(np.array([[0,-F.nr*1.05,F.sz]]))));zc=min(F.sz-.02,c0-.20);zt=max(zc+.42,F.nz-.05);a=.60*F.nr;zk=zc-.17*F.TL;xk=max(.10,a*((zt-zk)/(zt-zc)-1))      # zc 두 자락이 만나는 높이(턱 아래), (−xk,zk) 고름 자리
    def ln(P,sg): L=np.hypot(a+xk,zt-zk);return ((P[:,0]*sg-a)*(zt-zk)-(P[:,2]-zt)*(a+xk))/L      # + 쪽이 그 자락 천
    d2=lambda P:ln(P,1.);d1=lambda P:ln(P,-1.)
    def nk(P,e=0.): return np.minimum.reduce([np.maximum(np.hypot(P[:,0],P[:,1]-F.ny)-F.nr*1.03+e,F.sz+.16-P[:,2]),np.maximum(np.maximum(d1(P),d2(P))+e,P[:,1]+.15),F.ceil(P)-P[:,2]+e*.5])
    sh=lambda P:F.arm(P)&(F.sa(P)>.55*B.L1)                            # 깃은 어깨에서 끊기지 않게(끊으면 검은 톱니가 생긴다)
    k=lambda P:np.minimum.reduce([P[:,2]-(wz if long else hem),nk(P),np.where(F.arm(P),cuff-F.sa(P),9.)]);o.append(Piece(N,'nhan',off,k,m,th=.06,seam=None if long else .04))
    o.append(Piece(N,'nsok',lambda P:off(P)*.45+.012,lambda P:np.minimum(nk(P,.17),P[:,2]-zk)-9.*F.arm(P),w,th=.04,res=.024))                                  # 속저고리
    o.append(Piece(N,'nsokc',lambda P:off(P)*.55+.010,lambda P:np.where(F.arm(P),np.minimum(cuff+.055-F.sa(P),F.sa(P)-cuff+.34),-9.),w,th=.05,res=.024))         # 속소매
    low=lambda P:np.minimum(np.minimum(.150-d2(P),d2(P)+.012),np.minimum(zc+.10-P[:,2],P[:,2]-zk+.01))-9.*(P[:,1]>0)                                       # 덮은 자락의 깃은 고름까지 이어진다
    git=lambda P:np.maximum(np.minimum(nk(P)+.012,.150-nk(P))-9.*(P[:,2]<zc-.01),low(P))-9.*sh(P)
    o.append(Piece(N,'ngit',lambda P:off(P)+.022+.022*ss(-.02,.02,d2(P))*(P[:,1]<0),git,gm,th=.045,res=.024))
    o.append(Piece(N,'ndong',lambda P:off(P)+.040+.022*ss(-.02,.02,d2(P))*(P[:,1]<0),lambda P:np.maximum(np.minimum(nk(P)+.016,.062-nk(P))-9.*(P[:,2]<zc-.01),np.minimum(np.minimum(d2(P)+.016,.062-d2(P)),np.minimum(zc+.10-P[:,2],P[:,2]-zc+.10))-9.*(P[:,1]>0))-9.*sh(P),w,th=.045,res=.022))
    if long:
        base,wf=skirt(F,hem,1.16);o2=lambda P:.012+.080+F.f+.028*np.sin(F.th(P)*8+2*noise(P,1.5,3))*ss(wz,hem,P[:,2])+.03*ss(-.03,.03,P[:,0]+xk)*(P[:,1]<0);kd=lambda P:np.minimum(P[:,2]-hem,wz+.03-P[:,2]);o.append(Piece(N,'ndura',o2,kd,m,th=.05,base=base,wf=wf));F.cover(lambda P:np.minimum(kd(P)-.05,np.where(F.arm(P),-1.,9.)),.10)
    # 고름(매듭 + 두 가닥): 덮은 자락이 끝나는 화면 왼쪽
    x0=-xk+.03;zg=zk-.03;kg=lambda P:np.maximum(np.minimum(np.minimum(.066-np.abs(P[:,0]-x0-.03*np.sin((zg-P[:,2])*4)),zg-P[:,2]),P[:,2]-zg+F.TL*(.34 if long else .27)),np.minimum(np.minimum(.060-np.abs(P[:,0]-x0-.15-.12*(zg-P[:,2])),zg-P[:,2]),P[:,2]-zg+F.TL*(.25 if long else .19)))-9.*(P[:,1]>0)-9.*F.arm(P);o.append(Piece(N,'ngor',lambda P:off(P)+.045,kg,g,th=.03,res=.022,base=(lambda P:np.minimum(B.sdf(P),base(P))) if long else None))
    kn=front(B,x0+.02,zg,0.)[0];kn[1]-=float(off(kn[None])[0])+.055;v,f=mesh_sdf(lambda P:smin(ell(P,(0,0,0),(.058,.040,.050)),smin(ell(P,(-.10,0,.018),(.095,.026,.042),(0,.25,0)),ell(P,(.06,0,-.03),(.05,.03,.045)),.02),.015),(-.24,-.08,-.12),(.16,.08,.12),.011);o.append(Bits(N,'nknot2',[(v+kn,f)],g,rigid=True));F.cover(k,.05);F.cover(lambda P:np.minimum(nk(P,.17),P[:,2]-zk)-9.*F.arm(P),.02);N.sht.append(lambda P:ss(-.30,-.12,k(P))*ss(F.sz-.45,F.sz-.25,P[:,2]));return o      # 깃 둘레 목털은 짧게
def jeogori(N,q):
    """설빔 저고리(+바지)"""
    F=Fit(N);return hanbok_(N,q,(.72,.62,.30),(.46,.05,.10),lining=(.46,.05,.10))+trousers(N,q,cloth('한복바지',(.62,.60,.66),'silk'),loose=2.0,cuffin=.9,waist=F.cz+.42*F.TL)
def durumagi(N,q):
    """두루마기: 무릎 아래까지 오는 긴 겉옷"""
    return hanbok_(N,q,(.060,.095,.23),(.62,.60,.54),long=True)
