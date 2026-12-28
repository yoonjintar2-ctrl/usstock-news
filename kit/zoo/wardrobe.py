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
class Piece:
    """옷 조각: off(P) 부풀림, keep(P)>0 인 곳만, 두께 th"""
    def __init__(s,N,name,off,keep,m,th=.035,res=.027,pu=None,smooth=True,seam=None):
        s.N=N;B=N.B;p=B.p
        def f(P): d=B.sdf(P);o=off(P);return smax(smax(d-o,-(d-(o-th)),.012),-keep(P),.012)
        lo,hi=(-2.75,-1.75,p['fz']-.05),(2.75,1.75,p['nz']+.6);v,fa=mesh_sdf(f,lo,hi,res);s.v=v;s.w=B.weights(v);s.o=add_mesh(name,v,fa,m,parent=N.g.root)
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
def pajama(N,q,A=(.50,.60,.74),S=(.095,.17,.36),T=(.80,.76,.66),short=False):
    B=N.B;p=B.p;nz,sz,cz,fz=p['nz'],p['sz'],p['cz'],p['fz'];TL=B.TL;hem=cz+.16*TL;vz=sz-.30*TL                       # 밑단 · V 깃 끝
    Q=lambda P:np.c_[np.abs(P[:,0]),P[:,1:]];sa=lambda P:(Q(P)-B.S)@B.u
    arm=lambda P:(lambda t,a,l:a<np.minimum(t,l))(*B.parts(P));cuff=B.aL*(.42 if short else .985)
    nr=p['neck'][1]*.98;vw=lambda z:.44*nr*np.clip((z-vz)/(nz-.1-vz),0,1)**.8
    kn=lambda P:np.minimum(np.maximum(np.hypot(P[:,0],P[:,1]-.08)-nr*1.03,sz+.16-P[:,2]),np.maximum(np.abs(P[:,0])-vw(P[:,2]),P[:,1]+.15))      # 목 구멍 + 앞 V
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
    kc=lambda P:np.minimum(np.minimum(kn(P)+.02,.16+.14*ss(vz,vz+.7,P[:,2])-kn(P)),P[:,2]-vz+.02);out.append(Piece(N,'collar',lambda P:off(P)+.045,kc,ct,th=.040,pu=lambda P:P[:,2]+10,seam=.032))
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
    N.cov.append(lambda P:np.maximum.reduce([ss(-.13,-.05,np.where(arm(P),kt(P)-.34,kt(P))),ss(-.05,.03,kb(P)),ss(-.34,-.24,kn(P))*(P[:,2]>sz-.10)*(1-ss(.12,-.10,P[:,1])*ss(vw(P[:,2])*.95,vw(P[:,2])*.55,np.abs(P[:,0])))]));return out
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
