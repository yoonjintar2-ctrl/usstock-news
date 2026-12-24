"""피부 그림: 얼굴 UV 섬 위에 색(가산 점·기미·홍조·입술 화장)과 높이(모공·잔주름, 표정 주름)를 코드로 그린다"""
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
W,H=1920,2325;TH=1.75;V0,V1=3.4,6.5
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def uvn(P):
    """기준 위치(dm) → 원통 UV. v 에 z 를 조금 섞어 턱밑·코밑이 눌리지 않게"""
    return np.stack([np.arctan2(P[...,0],P[...,2]-.55)/(2*TH)+.5,(P[...,1]+.3*P[...,2]-V0)/(V1-V0)],-1)
def bake(Q,uvq,k=14):
    """Q (m,4,c) 사각형 꼭짓점 값, uvq (m,4,2) 0~1 → 그림(H,W,c)"""
    c=Q.shape[-1];out=np.zeros((H,W,c),'f');hit=np.zeros((H,W),bool);t=(np.arange(k)+.5)/k
    for a in t:
        for b in t:
            w=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]);uv=np.einsum('mkc,k->mc',uvq,w);p=np.einsum('mkc,k->mc',Q,w);x=(uv[:,0]*W).astype(int);y=(uv[:,1]*H).astype(int);o=(x>=0)&(x<W)&(y>=0)&(y<H);x,y,p=x[o],y[o],p[o];out[y,x]=p;hit[y,x]=True
    i=edt(~hit,return_distances=False,return_indices=True);return out[i[0],i[1]],hit
def lines(P,L,seed=0):
    """L: [(점들[(각도거리 t,z)], 폭, 깊이)] → 홈 높이(음수). P (H,W,2)"""
    r=np.random.default_rng(seed);h=np.zeros(P.shape[:2],'f')
    for pts,w,d in L:
        p=np.array(pts,float);n=len(p);tt=np.linspace(0,n-1,60);q=np.stack([np.interp(tt,range(n),p[:,k]) for k in (0,1)],1)
        for _ in range(8): q[1:-1]=q[1:-1]*.5+(q[:-2]+q[2:])*.25
        s=np.linspace(0,1,60);q+=np.stack([gf(r.normal(size=60),5),gf(r.normal(size=60),5)],1)*.02
        lo,hi=q.min(0)-w*5,q.max(0)+w*5;m=(P[...,0]>lo[0])&(P[...,0]<hi[0])&(P[...,1]>lo[1])&(P[...,1]<hi[1])
        if not m.any(): continue
        dd,i=cKDTree(q).query(P[m]);a=np.sin(np.pi*np.clip(s*.92+.04,0,1))**.7*(.75+.25*np.sin(s*17+r.uniform(0,6)));g=(-np.exp(-(dd/w)**1.4)+.32*np.exp(-((dd-2.2*w)/(1.3*w))**2))*d*a[i];h[m]+=g
    return h
def mir(L,j=.012,seed=3):
    r=np.random.default_rng(seed);return L+[([(-x+r.uniform(-j,j),z+r.uniform(-j,j)) for x,z in p],w*r.uniform(.85,1.15),d*r.uniform(.7,1.15)) for p,w,d in L]
def paint(P,N,lm,lips):
    """P 텍셀별 기준 위치(dm), lm 이정표 dict(eye(x,z), out, inn, mc 입꼬리, nose), lips 0~1"""
    r=np.random.default_rng(5);X,Y,Z=P[...,0],P[...,1],P[...,2];th=np.arctan2(X,Z-.55)*.78;T=np.stack([th,Y],-1);A=np.abs(th);wn=lambda s:gf(r.normal(size=(H,W)).astype('f'),s)
    def nz(s): a=wn(s*.75);return a/a.std()
    fr=ss(1.35,1.0,A)*ss(lm['chin']-.5,lm['chin']-.1,Y)
    to=lambda x,z:np.arctan2(x,z-.55)*.78
    ex,ey=to(*lm['eye'][[0,2]]),lm['eye'][1];ox,oy=to(*lm['out'][[0,2]]),lm['out'][1];ix,iy=to(*lm['inn'][[0,2]]),lm['inn'][1];mx,my=to(*lm['mc'][[0,2]]),lm['mc'][1];nx,ny=to(*lm['ala'][[0,2]]),lm['ala'][1];by=lm['brow']
    # ---- 색(선형)
    skin=np.array([.560,.320,.208]);C=np.ones((H,W,3),'f')*skin
    def tint(m,c,k=1.): 
        nonlocal C;C=C+(np.array(c)-C)*np.clip(m*k,0,1)[...,None]
    g=lambda x,y,a,b:np.exp(-((A-x)/a)**2-((Y-y)/b)**2)
    C*=(1+.045*nz(60)+.035*nz(22)+.03*nz(7))[...,None];C*=1+np.stack([.02*nz(30),-.03*nz(14),-.035*nz(14)],-1)
    tint(g(ex+.09,ny+.10,.17,.15),(.60,.235,.165),.50);tint(np.exp(-(th/.10)**2-((Y-ny-.02)/.11)**2),(.58,.23,.16),.42);tint(g(.0,lm['chin']+.12,.16,.10),(.58,.26,.18),.22)
    tint(ss(.95,1.2,A)*fr,(.56,.25,.17),.30);tint(np.exp(-(th/.5)**2-((Y-by-.32)/.2)**2),(.60,.355,.225),.35)
    lid=np.exp(-((A-ex)/.20)**2-((Y-ey+.0)/.095)**2);tint(lid,(.36,.175,.125),.42);tint(np.exp(-((A-ex+.04)/.17)**2-((Y-ey+.13)/.055)**2),(.40,.205,.155),.40)
    tint(np.exp(-((A-nx-.0)/.035)**2-((Y-ny)/.05)**2),(.42,.17,.12),.45);tint(np.exp(-((A-mx-.02)/.05)**2-((Y-my)/.05)**2),(.40,.19,.13),.35)
    tint(ss(lm['chin']-.05,lm['chin']-.5,Y),(.54,.305,.20),.45)
    # 기미·주근깨·검버섯
    mel=np.clip(nz(9)*.7+nz(20)*.6-.35,0,2)*g(ex+.17,ny+.17,.15,.10);tint(mel,(.33,.165,.095),.42)
    n=420;a=r.normal(0,1,(n,2));px=np.where(r.random(n)<.5,-1,1)*(ex+.10+a[:,0]*.20);py=ny+.16+a[:,1]*.17;rd=r.uniform(.004,.010,n);op=r.uniform(.12,.42,n)
    big=[(ox+.17,ny+.10,.034,.42),(-ox-.22,ey+.16,.028,.40),(ox+.26,ey+.10,.022,.4),(-ox-.09,ny-.06,.020,.38),(.30,by+.33,.022,.30),(-ox-.30,ny-.02,.03,.35),(-.36,my-.05,.0085,.85),(.17,by+.2,.007,.6)]
    px=np.r_[px,[b[0] for b in big]];py=np.r_[py,[b[1] for b in big]];rd=np.r_[rd,[b[2] for b in big]];op=np.r_[op,[b[3] for b in big]];wob=nz(5)
    for x,y,q,o in zip(px,py,rd,op):
        m=(np.abs(th-x)<q*3)&(np.abs(Y-y)<q*3)&(Z>.3)
        if m.any(): d=np.hypot(th[m]-x,Y[m]-y)/q*(1+.16*wob[m]);k=(ss(1.25,.55,d)*o)[:,None];C[m]=C[m]*(1-k)+np.array([.235,.115,.065])*k
    # 입술(연한 장미색) · 눈썹 밑색 · 두피
    lipm=lips*(.88+.10*nz(3));tint(lipm,(.44,.130,.105),.72)
    bl=np.exp(-((Y-by-.045+1.1*(A-ex-.02)**2+.0*A)/.030)**2)*ss(ix-.03,ix+.06,A)*ss(ox+.10,ox-.03,A);tint(bl,(.17,.09,.06),.30)
    scalp=lm['scalp'](P);tint(scalp*(1+.1*nz(6)),(.075,.050,.040),.88)
    C=np.clip(C,.01,.9)
    # ---- 높이 mm
    pts=r.random((int(H*W/34),2))*[W,H];gy,gx=np.mgrid[0:H,0:W];d,_=cKDTree(pts).query(np.c_[gx.ravel()+3*wob.ravel(),gy.ravel()],k=2,workers=1);cell=((d[:,1]-d[:,0])/5.8).reshape(H,W).astype('f')
    po=nz(1.6);pore=-np.clip(po-1.15,0,2);nose=np.exp(-(th/.17)**2-((Y-ny-.05)/.16)**2);chk=g(ex+.05,ny+.05,.2,.2)
    Hh=.030*np.minimum(cell,.5)+.045*pore*(.45+1.5*nose+.8*chk)+.018*nz(4)+.035*nz(12)
    Hh*=1-.55*lips
    lipv=np.zeros((H,W),'f')
    for k in range(46): x=-mx*1.05+2.1*mx*k/45+r.normal(0,.004);lipv-=np.exp(-((th-x-.12*(Y-my)*np.sign(x)*r.random())/.0042)**2)*r.uniform(.3,1)
    Hh+=lipv*lips*.11
    up=ss(my+.02,my+.10,Y)*ss(my+.22,my+.13,Y)
    st=[([(x,my+.10),(x*1.06,my+.17)],.006,.09) for x in np.linspace(.03,mx*.95,6)]+[([(x,my-.12),(x*1.04,my-.17)],.006,.05) for x in np.linspace(.05,mx*.8,4)]
    st+=[([(ix+.02,ey-.09),(ex-.03,ey-.155),(ex+.10,ey-.135),(ox+.03,ey-.07)],.012,.24),([(ix+.03,ey-.13),(ex-.02,ey-.20),(ex+.09,ey-.205),(ox+.02,ey-.17)],.012,.15),([(ix+.05,ey-.075),(ex,ey-.115),(ex+.10,ey-.095)],.007,.12)]
    cf=[([(ox+.025,oy+dy*.25),(ox+.09,oy+dy*.8-.005),(ox+.09+l,oy+dy*1.9-.02)],.0085,dp) for dy,l,dp in ((.075,.10,.16),(.035,.13,.21),(-.012,.12,.22),(-.055,.10,.18),(-.09,.06,.12))]
    st+=cf;st+=[([(nx+.02,ny+.02),(nx+.085,ny-.07),(mx+.055,my+.05),(mx+.06,my-.02)],.014,.30),([(mx+.015,my-.01),(mx+.045,my-.10),(mx+.035,my-.19)],.014,.26)]
    fo=[([(.0,by+z+.012),(.12,by+z+.028),(.27,by+z+.02),(.40,by+z-.02)],.013,d) for z,d in ((.20,.11),(.30,.14),(.40,.10))];st+=fo+[([(.045,by-.06),(.042,by+.02),(.055,by+.09)],.010,.13)]
    nk=[([(-.7,z+.10),(-.3,z),(.0,z-.03),(.3,z),(.7,z+.10)],.018,.35) for z in (lm['chin']-.28,lm['chin']-.45,lm['chin']-.62)]
    Hh+=1.55*lines(T,mir(st),1)+lines(T,nk,2)*(Z>.1)
    dyn=np.zeros((H,W,4),'f')
    lc=[(p,w*1.15,d*2.6) for p,w,d in cf]+[([(ix+.03,ey-.10),(ex,ey-.15),(ox+.0,ey-.10),(ox+.10,ey-.04)],.012,.5),([(ex-.05,ey-.20),(ex+.08,ey-.21),(ox+.06,ey-.14),(ox+.16,ey-.08)],.014,.45),([(nx+.03,ny+.02),(nx+.12,ny-.09),(mx+.10,my+.03),(mx+.11,my-.05)],.018,.7),([(mx+.13,my+.08),(mx+.17,my),(mx+.14,my-.09)],.014,.40),([(.03,by-.10),(.06,by-.14)],.009,.3)]
    dyn[...,0]=lines(T,mir(lc,seed=8),4)
    dyn[...,1]=lines(T,mir([(p,w*1.25,.62) for p,w,d in fo]+[([(.05,by+.12),(.2,by+.135),(.33,by+.11)],.011,.4)],seed=9),5)
    dyn[...,2]=lines(T,mir([([(.05,by-.09),(.045,by),(.07,by+.11)],.012,.75),([(.085,by-.02),(.10,by+.07)],.010,.35)],seed=10),6)
    Hh+=.25*dyn[...,0]*0
    # 거칠기: 이마·코 번들, 입술 촉촉
    ro=.47-.10*nose-.07*np.exp(-(th/.3)**2-((Y-by-.25)/.2)**2)-.05*chk+.03*nz(8)-.17*lips-.06*lid;ro=np.clip(ro,.26,.62)
    sw=1-.88*np.exp(-(th/.40)**4-((Y-my-.06)/.24)**4);return C.astype('f'),Hh.astype('f'),dyn,ro.astype('f'),sw
