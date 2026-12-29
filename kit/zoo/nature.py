"""옷 없는 '동물 몸' — 한 덩어리로 이어진 몸통·팔·다리에 온몸 털, 관절은 부분 회전으로 부드럽게 휜다.
머리·표정·손은 기존 캐릭터 파일 것을 그대로 쓰고, 옛 몸(옷)은 숨긴다. Natural(이름,q,wear) / pose(q,T,dt) 는 옛 Char 와 같다"""
import grip,eyekit,life
import importlib,act
from zoo import *
def rot(v,ax,an):
    """점마다 다른 각 an 으로 축 ax 둘레 회전"""
    ax=np.asarray(ax,float);n=np.linalg.norm(ax)
    if n<1e-9: return v
    if np.ndim(an):                                         # 무게 0 인 점(대부분)은 건너뛴다. 결과는 그대로
        on=np.abs(an)>1e-9
        if not on.any(): return v
        if on.mean()<.8: o=v.copy();o[on]=rot(v[on],ax,an[on]);return o
    ax=ax/n;c=np.cos(an);s_=np.sin(an)
    while c.ndim<v.ndim: c=c[...,None];s_=s_[...,None]
    x,y,z=v[...,0],v[...,1],v[...,2];cr=np.stack([ax[1]*z-ax[2]*y,ax[2]*x-ax[0]*z,ax[0]*y-ax[1]*x],-1)
    return v*c+cr*s_+ax*(v@ax)[...,None]*(1-c)
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);ax=np.cross(a,b);n=np.linalg.norm(ax);return (ax/n if n>1e-7 else np.array([1.,0,0])),math.atan2(n,float(a@b))
def aa(R): q=Matrix(R.tolist()).to_quaternion();ax,an=q.to_axis_angle();an=(an+math.pi)%(2*math.pi)-math.pi;return np.array(ax),an
def rm(ax,an): return np.array(Matrix.Rotation(an,3,Vector(ax)))
def ell_(P,c,r): return ell(P,c,r)
def cap(P,a,b,ra,rb,bul=0.):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);t=np.clip((P-a)@d/(L*L),0,1);return np.linalg.norm(P-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t+bul*np.sin(np.pi*t))
def limb(P,a,b,ra,rb,b0=0.,b1=.35,k=.45,end=None):
    """근육이 있는 팔다리 마디: 굵기가 ra→rb 로 줄면서 b1 자리가 k 폭으로 b0 만큼 불룩하고, end 가 있으면 끝에서 그 굵기로 오므라든다"""
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);t=np.clip((P-a)@d/(L*L),0,1);r=ra+(rb-ra)*t+b0*np.exp(-((t-b1)/k)**2)
    if end is not None: r=r+(end-r)*ss(.52,1.,t)
    return np.linalg.norm(P-a-t[:,None]*d,axis=1)-r
# ---------- 캐릭터별 몸. nz 목, sz 어깨 높이, sx 어깨 폭, cz 가랑이, fz 바닥, rc 가슴, rb 배, ra 팔, rl 허벅지, nr 목 굵기, size 몸집(곰=1)
# 종마다 다른 해부: tor 몸통 덩어리(중심,반지름), S 어깨 aL 팔 길이 ra 팔 굵기, H 골반 K 무릎 A 발목(뒤꿈치), foot 발 모양(plant 발바닥 전체 | digi 까치발 | hoof 발굽 | long 긴 발), neck (z0,r0,z1,r1)
BP=dict(
 tiger=dict(nz=-1.14,fz=-6.35,tor=[((0,.06,-2.02),(1.0,.80,.80)),((0,.04,-2.95),(.92,.80,.88)),((0,.10,-3.82),(.88,.74,.62))],neck=(-1.7,.80,-1.0,.72),S=(.88,.04,-1.72),aL=2.0,ra=(.42,.355,.255),H=(.48,.08,-4.0),K=(.56,-.10,-4.95),A=(.58,.14,-5.82),rl=(.60,.43,.33),foot='plant',fl=(.40,.60),size=1.0,fur=.14),
 bear=dict(nz=-.28,fz=-5.0,tor=[((0,.12,-1.12),(1.04,.86,.80)),((0,.36,-.72),(.80,.50,.46)),((0,-.08,-2.25),(1.27,1.10,1.06))],neck=(-.8,.84,-.15,.76),S=(.90,.10,-.86),aL=1.95,ra=(.47,.43,.38),H=(.60,.08,-3.15),K=(.67,-.06,-3.88),A=(.68,.06,-4.62),rl=(.67,.55,.47),foot='plant',fl=(.47,.68),size=1.06,fur=.18),
 deer=dict(nz=-.10,fz=-5.45,tor=[((0,.04,-1.18),(.60,.60,.66)),((0,.04,-1.92),(.58,.55,.62)),((0,.10,-2.50),(.62,.58,.50))],neck=(-.85,.40,.05,.28),S=(.50,.04,-.84),aL=1.78,ra=(.21,.155,.125),H=(.34,.12,-2.66),K=(.38,-.13,-3.62),A=(.38,.24,-4.55),rl=(.42,.21,.125),foot='hoof',fl=(.15,.20),size=.92,fur=.075),
 rabbit=dict(nz=-1.02,fz=-4.25,tor=[((0,.04,-1.62),(.60,.54,.52)),((0,.06,-2.62),(.98,.90,.86))],neck=(-1.5,.52,-.95,.56),S=(.52,.0,-1.46),aL=1.22,ra=(.22,.19,.175),H=(.60,.10,-2.95),K=(.80,-.24,-3.45),A=(.68,.16,-3.98),rl=(.62,.46,.25),foot='long',fl=(.27,.86),size=.78,fur=.075),
 fox=dict(nz=-.05,fz=-4.85,tor=[((0,.02,-1.08),(.70,.66,.66)),((0,.04,-1.88),(.66,.60,.62)),((0,.10,-2.52),(.80,.70,.62))],neck=(-.75,.50,.05,.40),S=(.60,.04,-.84),aL=1.70,ra=(.28,.215,.18),H=(.42,.10,-2.74),K=(.50,-.14,-3.46),A=(.47,.22,-4.15),rl=(.51,.32,.20),foot='digi',fl=(.24,.34),size=.86,fur=.12),
 raccoon=dict(nz=-.84,fz=-4.45,tor=[((0,.12,-1.45),(.82,.74,.68)),((0,-.02,-2.45),(1.10,1.0,.92))],neck=(-1.3,.70,-.75,.66),S=(.68,.06,-1.34),aL=1.48,ra=(.30,.26,.225),H=(.50,.08,-3.08),K=(.60,-.10,-3.62),A=(.58,.05,-4.14),rl=(.55,.41,.31),foot='plant',fl=(.31,.50),size=.84,fur=.17),
 dog=dict(nz=-.36,fz=-5.1,tor=[((0,-.03,-1.26),(.84,.82,.80)),((0,.04,-2.10),(.76,.70,.72)),((0,.10,-2.74),(.76,.68,.56))],neck=(-.95,.56,-.2,.46),S=(.72,.02,-1.0),aL=1.80,ra=(.31,.25,.225),H=(.46,.12,-2.95),K=(.52,-.13,-3.72),A=(.51,.20,-4.48),rl=(.50,.33,.23),foot='digi',fl=(.28,.40),size=.90,fur=.075),
 sheep=dict(nz=-.36,fz=-4.75,tor=[((0,.04,-1.26),(.88,.82,.76)),((0,.0,-2.34),(1.32,1.20,1.07))],neck=(-1.0,.58,-.2,.47),S=(.74,.04,-1.04),aL=1.68,ra=(.27,.205,.165),H=(.50,.08,-3.0),K=(.54,-.10,-3.66),A=(.51,.16,-4.26),rl=(.52,.26,.165),foot='hoof',fl=(.235,.31),size=.86,fur=.15,gap=.60))
for _p in BP.values(): _p['sz']=_p['S'][2];_p['cz']=_p['H'][2]-.25;_p['rb']=_p['tor'][-1][1][0];_p['hx']=_p['H'][0]
NK_=dict(tiger=(.12,-.98,-.60,.60,.64))                                               # cute.py 머리를 쓰지 않는 동물의 목(필요하면)
def mix(a,b,k): return a+(b-a)*np.clip(k,0,1)[:,None]
TRUE_COLOR=True
TUFT=dict(tiger=.75,bear=.40,deer=.9,rabbit=1.1,fox=1.25,raccoon=.75,dog=1.25)      # 털 뭉치가 보통 털보다 얼마나 더 긴가
class Body:
    """몸 모양·무게·색. P 는 쉬는 자세 좌표(루트 공간)"""
    def __init__(s,nm,nk=None,wr=None):
        """nk 머리 쪽 목 원통(y, 밑 z, 위 z, 위 굵기, 밑 굵기): 몸의 목이 이것을 감싼다. wr 손목 굵기"""
        import cute;c_=cute.SP.get(nm,{});s.nkm=.030+c_.get('fl',.05)*c_.get('cs',1.2)*(.75 if nm=='rabbit' else .45)      # 머리 목털이 비집고 나오지 않을 만큼
        s.nk=nk;s.wr=wr or .8*BP[nm]['ra'][2]
        s.nm=nm;p=s.p=BP[nm];s.mod=importlib.import_module(nm);s.S=np.array(p['S'],float);s.u=np.array(p.get('u',(.94,-.02,-.34)));s.u/=np.linalg.norm(s.u);s.aL=p['aL'];s.L1=s.aL*.5;s.E=s.S+s.u*s.L1;s.W=s.E+s.u*s.L1
        s.H,s.K,s.A=(np.array(p[k],float) for k in 'HKA');s.ld=(s.A-s.H)/np.linalg.norm(s.A-s.H);s.lL=np.linalg.norm(s.A-s.H);s.kt=float((s.K-s.H)@s.ld);s.TL=p['nz']-p['cz']
    def parts(s,P):
        """같은 점 묶음을 잇달아 물으면 앞 답을 돌려준다(옷 조각은 한 점 묶음에 여러 번 묻는다)"""
        if len(P)<20000: return s.parts_(P)
        C=s.__dict__.setdefault('_pc',[])
        for A,k,r in C:
            if A is P and k==float(P[::997].sum()): return r
        r=s.parts_(P);C.append((P,float(P[::997].sum()),r));del C[:-2];return r
    def parts_(s,P):
        p=s.p;Q=np.c_[np.abs(P[:,0]),P[:,1:]];t=None
        for c,r in p['tor']: d=ell(Q,c,r);t=d if t is None else smin(t,d,.38)
        z0,r0,z1,r1=p['neck'];t=smin(t,cap(Q,(0,.10,z0),(0,.05,z1),r0,r1),.28);t=smin(t,ell(Q,(s.S[0]*.80,s.S[1],s.S[2]+.0),(p['ra'][0]*.95,)*3),.25);ra=p['ra'];rl=p['rl']
        if s.nk:                                               # 목덜미에서 어깨로 흐르는 비탈(승모근) + 머리 목 원통을 감싸는 목
            y,zb,zt,r1,r2=s.nk;zs=min(zb+.10,p['nz']-.02);mg=s.nkm;t=smin(t,cap(Q,(0,y+.02,zs-.42),(0,y,zb+.02),r2+.09+mg,r2+mg),.34);t=smin(t,cap(Q,(0,y,zb),(0,y,zt+.1),r2+mg,r1+mg-.01),.10);t=smin(t,cap(Q,(r2*.55,y+.03,zs-.12),(s.S[0]*.92,s.S[1]+.02,s.S[2]+ra[0]*.18),ra[0]*.62,ra[0]*.80),.36)
        t=smin(t,ell(Q,(s.H[0]*.80,s.H[1]+rl[0]*.42,s.H[2]+rl[0]*.30),(rl[0]*.74,rl[0]*.72,rl[0]*.80)),.24)      # 엉덩이 살
        th=float(np.clip((.34-ra[1])/.16,0,1));a=smin(limb(Q,s.S,s.E,ra[0],ra[1],ra[1]*(.03+.08*th),.45,.32),limb(Q,s.E,s.W,ra[1],ra[2],ra[1]*(.02+.12*th),.26,.26,s.wr),.05)
        lb=.12 if p['foot'] in('digi','hoof') else .03;l=smin(limb(Q,s.H,s.K,rl[0],rl[1],rl[1]*.08,.40,.40),limb(Q,s.K,s.A,rl[1],rl[2],rl[1]*lb,.34,.34),.12);fz=p['fz'];w,L=p['fl'];A=s.A;k=p['foot']
        if k in('digi','hoof'):
            B_=np.array([A[0],A[1]-.30,fz+(.16 if k=='digi' else .26)]);l=smin(l,cap(Q,A,B_,rl[2],rl[2]*.92),.06);hk=w/.15
            if k=='hoof': f=smin(ell(Q,(A[0]-.055*hk,B_[1]-.05,fz+.12),(.085*hk,.15*hk,.19)),ell(Q,(A[0]+.055*hk,B_[1]-.05,fz+.12),(.085*hk,.15*hk,.19)),.012);l=smin(l,f,.05)
            else: f=smin(ell(Q,(A[0],B_[1]-.10,fz+.14),(w,L,.19)),np.minimum.reduce([ell(Q,(A[0]+x*w,B_[1]-.08-L*.80+.30*abs(x*w),fz+.12),(w*.34,L*.36,.125)) for x in (-.70,-.24,.24,.70)]),.05);l=smin(l,f,.12)
        else:
            y=A[1]-L*(.42 if k=='long' else .34);f=smin(ell(Q,(A[0]+.02,y,fz+.19),(w,L,.24)),np.minimum.reduce([ell(Q,(A[0]+.02+x*w,y-L*.80+.30*abs(x*w),fz+.15),(w*.34,L*.32,.155)) for x in (-.70,-.24,.24,.70)]),.05);l=smin(l,f,.15)
        return t,a,l
    def sdf(s,P): t,a,l=s.parts(P);d=smin(smin(t,l,.20),a,.13);d=d-s.mod.bodybump(s,P) if hasattr(s.mod,'bodybump') else d;return smax(smax(d,(P[:,2]-s.nk[2]-.16*np.clip(P[:,1],-.7,0)-.42*np.clip(P[:,1],0,.6)) if s.nk else P[:,2]-s.p['nz']-(.04 if s.nm in('tiger','bear','rabbit','raccoon') else .22),.14 if s.nk else .12),-(P[:,2]-s.p['fz']),.03)
    def weights(s,P):
        t,a,l=s.parts(P);Q=np.c_[np.abs(P[:,0]),P[:,1:]];sd=np.where(P[:,0]<0,-1,1);p=s.p
        ga=ss(.10,-.12,a-np.minimum(t,l));sa=(Q-s.S)@s.u;kj=float(np.clip(p['ra'][0]/.36,.55,1));wS=ga*ss(-.18*kj,.42*kj,sa);wE=ga*ss(s.L1-.30*kj,s.L1+.30*kj,sa)      # 가는 팔은 관절 구간도 짧게
        gl=ss(.10,-.16,l-t)*(P[:,2]<p['cz']+.9)*(1-ga);sl=(Q-s.H)@s.ld;wH=gl*ss(-.30,.45,sl);wK=gl*ss(s.kt-.26,s.kt+.26,sl);wA=gl*ss(s.lL-.16,s.lL+.10,sl)
        return dict(sd=sd,S=wS,E=wE,H=wH,K=wK,A=wA,B=ss(p['cz']+.15,p['cz']+1.25,P[:,2])*(1-wH),N=ss(p['nz']-.42,p['nz']+.12,P[:,2])*(1-ga),br=ss(p['cz'],p['cz']+.5*s.TL,P[:,2])*ss(p['nz']-.1,p['sz']-.2,P[:,2])*(1-ga))
    def skin(s,P,w,J):
        """J: 관절 상태. P (n,3) 또는 (n,k,3)"""
        ex=(lambda x:x[:,None]) if P.ndim==3 else (lambda x:x);v=P.copy();br=J['breath']
        v[...,0]*=1+ex(br*w['br']);v[...,1]*=1+ex(1.5*br*w['br'])
        for sd,i in ((-1,0),(1,1)):
            m=w['sd']==sd
            if not m.any(): continue
            f=np.array([sd,1,1]);x=v[m];a=J['arm'][i];l=J['leg'][i]
            x=s.E*f+rot(x-s.E*f,a['e'][0],a['e'][1]*w['E'][m]);x=s.S*f+rot(x-s.S*f,a['s'][0],a['s'][1]*w['S'][m])+ex(w['S'][m])[...,None]*a['sh']
            x=s.A*f+rot(x-s.A*f,l['a'][0],l['a'][1]*w['A'][m]);x=s.K*f+rot(x-s.K*f,l['k'][0],l['k'][1]*w['K'][m]);x=s.H*f+rot(x-s.H*f,l['h'][0],l['h'][1]*w['H'][m]);v[m]=x
        n=J['neck'];v=n['p']+rot(v-n['p'],n['r'][0],n['r'][1]*w['N'])+ex(w['N'])[...,None]*n['t'];b=J['bend'];v=b['p']+rot(v-b['p'],b['r'][0],b['r'][1]*w['B'])
        return v
    # 털색
    def color(s,P):
        if hasattr(s.mod,'bodycolor'): return np.clip(s.mod.bodycolor(s,P),0,.985)
        if TRUE_COLOR: return np.clip(s.color0(P),0,.985)      # 새 털 재질은 색이 그대로 나오므로 보정 불필요
        c=np.clip(s.color0(P),0,1);k=s.nm;lk=ss(.62,1.0,s.length(P)/s.p['fur'])[:,None]
        if k in('fox','tiger','deer'): o=ss(.15,.45,c[:,0]-c[:,2])[:,None]*lk;c=c*(1+o*(np.array(dict(fox=(1.35,.92,1.),tiger=(1.25,.95,1.),deer=(1.12,1.02,1.))[k])-1))
        if k in('dog','rabbit'): c=c*(1-.55-.45*lk)+c**.35*(.55+.45*lk)
        w=ss(.55,.8,c.min(1))[:,None];return np.clip(c*(1+.06*w*lk),0,.985)
    def color0(s,P):
        nm=s.nm;t,a,l=s.parts(P);p=s.p;Q=np.c_[np.abs(P[:,0]),P[:,1:]];z=P[:,2];n1=noise(P,2.6,3);n2=noise(P,7,4);sa=(Q-s.S)@s.u;arm=(a<t-.02)&(sa>.05);leg=(l<t-.02)&(z<p['cz']+.5);fr=ss(.05,-.35,P[:,1]);TL=s.TL
        bel=ss(1.05,.80,np.hypot(P[:,0]/(p['rb']*.66),(z-(p['cz']+.42*TL))/(TL*.62))+.05*n2)*ss(-.05,-.30,P[:,1])*(~arm)          # 배·가슴 밝은 털
        if nm=='tiger':
            O=np.array([.74,.125,.013]);W=np.array([.93,.81,.64]);K=np.array([.018,.013,.011]);c=mix(O*np.ones((len(P),1)),np.array([.82,.215,.030]),.45*n1+.3)
            inl=leg*ss(p['hx']+.04,p['hx']-.22,Q[:,0])*ss(p['fz']+.6,p['fz']+1.5,z);ina=arm*0.;c=mix(c,W,np.maximum(bel,inl*.9))
            bib=ss(.66,.46,np.abs(P[:,0])+.05*n2)*ss(.12,-.12,P[:,1])*ss(p['sz']-.55,p['sz']-.25,z)*(~arm);bel=np.maximum(bel,bib);c=mix(c,W,bib);side=np.sin(z*8.2+1.3*n1+2.2*np.abs(P[:,0]))-.52+.35*n2-1.6*bel;k=np.where(arm,np.sin(sa*10.5+1.1*n1)-.50+.3*n2,np.where(leg,np.sin(z*10+1.2*n1-1.5*Q[:,0])-.45+.3*n2-1.4*inl,side));k=ss(0,.28,k)*ss(p['fz']+.42,p['fz']+.62,z)*ss(p['nz']-.05,p['nz']-.35,z)
            wr=ss(s.aL*.74,s.aL*.92,sa)*arm;c=mix(c,K,k*(1-wr));c=mix(c,np.array([.80,.150,.018]),wr);return mix(c,W,ss(p['fz']+.40,p['fz']+.26,z+.03*n2))
        if nm=='bear':
            c=mix(np.array([.055,.0175,.0070])*np.ones((len(P),1)),np.array([.190,.066,.0245]),.55+.5*n1+.2*n2);c=mix(c,np.array([.36,.150,.064]),.35*bel);cz_=p['sz']-.42;r=np.hypot(P[:,0]*1.0,(z-cz_-.42)*1.15);return mix(c,np.array([.86,.66,.40]),ss(.10,.05,np.abs(r-.47)+.02*n2)*ss(cz_+.33,cz_+.18,z)*fr)      # 반달 무늬
        if nm=='deer':
            c=mix(np.array([.55,.24,.075])*np.ones((len(P),1)),np.array([.72,.385,.145]),.5+.5*n1);c=mix(c,np.array([.95,.70,.38]),np.maximum(bel,leg*.6*ss(p['hx'],p['hx']-.2,Q[:,0])));return mix(c,np.array([.05,.028,.018]),ss(p['fz']+.30,p['fz']+.22,z))
        if nm=='rabbit': import cute;c=cute.BUN*(1+.08*n1)[:,None];c=mix(c,cute.CRM,bel);c=mix(c,cute.CRM,np.where(arm,ss(s.L1*1.35,s.L1*1.62,sa+.04*n2),np.where(leg,ss(p['fz']+.62,p['fz']+.34,z+.04*n2),0)));return c
        if nm=='fox':
            c=mix(np.array([.60,.120,.014])*np.ones((len(P),1)),np.array([.72,.190,.030]),.5+.5*n1);c=mix(c,np.array([.97,.78,.50]),bel);return mix(c,np.array([.030,.016,.012]),np.where(arm,ss(s.L1*1.0,s.L1*1.45,sa+.05*n2),np.where(leg,ss(p['fz']+1.05,p['fz']+.65,z+.05*n2),0)))
        if nm=='raccoon':
            c=mix(np.array([.105,.054,.028])*np.ones((len(P),1)),np.array([.235,.150,.090]),.5+.5*n1+.2*n2);c=mix(c,np.array([.50,.35,.22]),.8*bel);return mix(c,np.array([.030,.017,.011]),np.where(arm,ss(s.L1*.7,s.L1*1.3,sa+.05*n2),np.where(leg,ss(p['fz']+1.2,p['fz']+.6,z+.05*n2),0)))
        c=np.array([.85,.765,.655])*(1+.05*n1)[:,None];return mix(c,np.array([.74,.51,.30]),.42*ss(.0,.5,P[:,1])*(~leg)+.10*(1-bel)*(~arm))                       # dog
    def length0(s,P):
        if hasattr(s.mod,'bodylen'): return s.mod.bodylen(s,P)
        t,a,l=s.parts(P);z=P[:,2];p=s.p;L=np.full(len(P),p['fur']);L*=1+.45*ss(p['sz']-.1,p['nz']+.1,z);L*=1-.42*(a<t-.05);L*=1-.55*ss(.30,.05,np.abs(a-t))*ss(p['sz']+.1,p['sz']-.3,z)*(z>p['cz']+.4);L*=1-.35*(l<t-.05)*ss(p['cz'],p['cz']-.6,z);L*=1+s.tuft(P,t,a,l)*TUFT.get(s.nm,.6);return L*(1-.55*ss(p['fz']+.45,p['fz']+.2,z))
    def tuft(s,P,t,a,l):
        """털 뭉치가 나는 곳 0~1: 앞가슴, 엉덩이, 허벅지 뒤, 팔꿈치 뒤, 어깨 뒤 갈기"""
        p=s.p;x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];Q=np.c_[x,y,z];cz=p['sz']-.12*s.TL
        ch=np.exp(-(x/(.50*p['tor'][0][1][0]))**2-((z-cz)/(.20*s.TL))**2)*ss(.05,-.25,y);bt=np.exp(-((z-s.H[2]-.10)/(.18*s.TL))**2)*ss(.10,.45,y);th=(l<t)*np.exp(-((z-(s.H[2]+s.K[2])/2+.1)/.45)**2)*ss(.0,.25,y-s.H[1]);sa=(Q-s.S)@s.u;el=(a<t)*np.exp(-((sa-s.L1)/.22)**2)*ss(.0,.12,y-s.S[1]);nk=ss(p['nz']-.5,p['nz'],z)*ss(-.1,.3,y)
        return np.maximum.reduce([ch,.75*bt,.7*th,.55*el,.45*nk])
    def wrist(s,P): t_,a,l=s.parts(P);Q=np.c_[np.abs(P[:,0]),P[:,1:]];return ss(s.aL*.76,s.aL*.90,(Q-s.S)@s.u)*(a<np.minimum(t_,l))
    def length(s,P): return s.length0(P)*(1-(1-min(1,.055/s.p['fur']))*s.wrist(P))       # 손목 털은 손처럼 짧게
    def flow(s,P):
        t,a,l=s.parts(P);sd=np.sign(P[:,0]);F=np.tile([0,-.05,-1.],(len(P),1))+.22*P*np.array([1,1,0]);x=P[:,0];z=P[:,2];p=s.p;fr=ss(.05,-.3,P[:,1]);cz=p['sz']-.10*s.TL;F[:,0]+=fr*np.exp(-((z-cz)/(.22*s.TL))**2)*(-(.35 if s.nm=='bear' else 1.)*np.clip(x/.5,-1,1))+fr*np.exp(-((z-p['cz']-.40*s.TL)/(.30*s.TL))**2)*.7*np.clip(x/.8,-1,1);F[:,:2]+=.28*np.stack([noise(P,1.7,71,2),noise(P,1.7,72,2)],1);m=a<t;F[m]=np.c_[sd[m]*s.u[0],0*sd[m],np.full(m.sum(),s.u[2])]+np.array([0,.40,0]);return F
KEEP=('hand','tear','hrt','vein','tail','tfur')
class Magpie:
    """까치: 몸은 원래 깃털 그대로. wear='vest' 꽃조끼, 'rollers' 헤어롤, 'sun' 선캡 (+로 겹침)"""
    def __init__(s,q=1.,wear='',size=None):
        import magpie as m,homewear;w=(wear or '').split('+');m.VEST='vest' in w;m.APRON='apron' in w;g=s.g=m.Char(q);s.root=g.root;s.hd=g.hd;s.wg=g.wg;s.sz=empty('size');z=size or .66;s.sz.scale=(z,)*3;s.sz.location=(0,0,-5.2*(1-z));g.root.parent=s.sz;s.nm='magpie'
        if not m.VEST:
            for o in bpy.data.objects:
                if o.name.startswith('lining') and o.parent==g.root: o.hide_render=True
                c=o
                while c.parent and c.parent!=g.root: c=c.parent
                if any(c.name.startswith(k) for k in ('vest','pip','btn','pk','pocket','stitch','flower','but','st')) and c.parent==g.root and c.type!='EMPTY': o.hide_render=True
        if 'sun' not in w: homewear.hide(g)
        if 'rollers' in w: homewear.rollers(g)
    def pose(s,q,T=0.,dt=1/24): s.g.pose(q,T=T,dt=dt);eyekit.smileline(s.g,q)
def make(nm,q=1.,wear=None,size=None):
    if nm=='turtle': import turtle;import cute;return cute.attach(turtle.Natural(q,wear,size),q)      # 털 없는 종: 피부 + 딱지
    import cute;return Magpie(q,wear,size) if nm=='magpie' else cute.attach(Natural(nm,q,wear,size),q)
class Natural:
    def __init__(s,nm,q=1.,wear=None,size=None,cap=False):
        m=s.m=importlib.import_module(nm);s.nm=nm
        if nm=='rabbit': m.hairm=lambda P:0*P[:,0];m.Char.perm=lambda s,q:None;m.Char.permpose=lambda s,*a:None
        if nm=='fox': m.hairline=lambda P:0*P[:,0]-99;m.Char.wig=lambda s,q:setattr(s,'wf',type('N',(),dict(update=lambda s,*a,**k:None,P=np.zeros((0,3))))())
        old=set(bpy.data.objects);g=s.g=(getattr(m,'Char',None) or m.Tiger)(q);s.root=g.root;s.hd=g.hd;s.arms=g.arms
        for k in ('ht','hat_','cap'):
            o=getattr(g,k,None)
            if isinstance(o,bpy.types.Object) and not cap: s._hide(o)
        for o in list(bpy.data.objects):
            if o in old or o.type not in('MESH','CURVES'): continue
            c=[o];
            while c[-1].parent: c.append(c[-1].parent)
            nms=[x.name.split('.')[0] for x in c]
            if g.hd in c:
                if ('ering' in nms or 'pearl' in nms or (not cap and ('hat' in nms or 'cap' in nms))): o.hide_render=True
                continue
            if not any(n in KEEP for n in nms) or (nm=='rabbit' and 'tail' in nms): o.hide_render=True;o.hide_viewport=True
        s.sz=empty('size');z=size or BP[nm]['size'];s.sz.scale=(z,)*3;g.root.parent=s.sz;s.hs=[]
        for a in g.arms: c=[x for x in a if isinstance(x,bpy.types.Object) and x.name.startswith('hand')];c.sort(key=lambda o:0 if any(k.type=='CURVES' for k in o.children) else 1);s.hs.append(c[0])
        g.pose(act.base(0,**act.idle(0,3)),T=0,dt=.1);bpy.context.view_layer.update();s.sz.location=(0,0,-5.2-(np.array(g.root.matrix_world)@np.array([0,0,BP[nm]['fz'],1]))[2]);bpy.context.view_layer.update();Ri=np.linalg.inv(np.array(g.root.matrix_world));h=[(Ri@np.array(s.hobj(i).matrix_world))[:3,3] for i in (0,1)]
        grip.measure(s);s.ear_z=dict(rabbit=.0,deer=.0).get(nm,-.12);s.cheek=.13
        p=BP[nm];s.B=Body(nm,s._neck(),s._wrist());B=s.B;s.rest=h
        res=.040 if q>.5 else .055;v,f=mesh_sdf(B.sdf,(-3.4,-1.6,p['fz']-.1),(3.4,1.5,max(p['nz']+.62,B.nk[2]+.2 if B.nk else -9)),res);s.v=v;s.wv=B.weights(v);col=B.color(v)*((.55+.37*ss(.30,.60,B.color(v).min(1)))+(.35 if nm in('tiger','fox','bear','raccoon') else .12)*B.wrist(v)).clip(0,1)[:,None];col=col*m.bodyskin(B,v)[:,None] if hasattr(m,'bodyskin') else col;s.o=add_mesh('nbody',v,f,mat('몸피부',rough=.7,attr='Col',spec=.2),col=col,parent=g.root)
        if nm=='rabbit': v2,f2=mesh_sdf(lambda P:ell(P,(0,1.0,-2.95),(.27,.25,.25)),(-.4,.6,-3.3),(.4,1.4,-2.6),.03);add_mesh('cot',v2,f2,mat('꼬리',(.5,.44,.38),.8),parent=g.root);Fur('cotf',v2,f2,int(30000*q),lambda P:.20+0*P[:,0],lambda P:np.array([.93,.84,.72])+0*P,lambda P:P-np.array([0,.6,-2.9]),g.root,rad=.0042/q**.5,seed=9,lie=.35)
        s.sht=[];s.cov=[]                                       # 옷이 덮는 곳(털 심지 않음)
        if wear:
            import wardrobe;s.cl=wardrobe.dress(s,wear,q)
        else: s.cl=[]
        dens=lambda P:np.prod([1-c(P) for c in s.cov],0)*(P[:,2]>p['fz']+.02) if s.cov else 1.*(P[:,2]>p['fz']+.02)
        s.fur=Fur('nfur',v,f,int(420000*q),lambda P:B.length(P)*np.prod([1-.76*c(P) for c in s.sht],0) if s.sht else B.length(P),B.color,B.flow,g.root,mask=dens,rad=.0046/q**.5,clump=.60,curl=.16,lie=lambda P:.70-.16*B.tuft(P,*B.parts(P)),seed=91,under=.42,fly=.035,lock=.42);[m.bodyfur(B,s.fur) for _ in (0,) if hasattr(m,'bodyfur')];s.wf=B.weights(s.fur.P);s.wd={k:x for k,x in s.wf.items()}
    def _neck(s):
        """새 머리(cute.py)의 목 원통이 몸 좌표에서 어디 있나"""
        import cute;S=cute.SP.get(s.nm);M=np.linalg.inv(np.array(s.g.root.matrix_world))@np.array(s.hd.matrix_world);k=np.linalg.norm(M[:3,0])
        if not S: a,b,c0,c1,c2=NK_[s.nm];return (M[1,3]+a*k,M[2,3]+b*k,M[2,3]+c0*k,c1*k,c2*k)
        c=S['cs']*k;o=M[:3,3]+np.array(S['off'])*k;r0,r1,z1=S['neck'];return (o[1]+.12*c,o[2]+z1*c,o[2]-(.48 if s.nm=='rabbit' else .60)*c,r0*c,r1*c)
    def _wrist(s):
        v=grip.verts(s.hobj(0),s.root);z=(np.linalg.inv(np.array(s.root.matrix_world))@np.array(s.hobj(0).matrix_world));u=z[:3,2]/np.linalg.norm(z[:3,2]);h=(v-z[:3,3])@u;x=v-z[:3,3];x-=(x@u)[:,None]*u;r=np.linalg.norm(x,axis=1);g=lambda c:float(np.percentile(r[np.abs(h-c)<.07],70)) if (np.abs(h-c)<.07).sum()>5 else 0.;return max(g(0.),(.95 if s.nm in('tiger','bear') else .74)*g(-.20))      # 손등보다 가늘어져 소매처럼 끊겨 보이지 않게
    def _hide(s,o):
        st=[o]
        while st: x=st.pop();x.hide_render=True;st+=list(x.children)
    def hobj(s,i): return s.hs[i]
    def settle(s,q,J,one):                                     # 손끼리·몸에 안 겹칠 때까지 자리 다시 잡기
        for _ in range(4):
            f_=not q.get('prop') and grip.face(s)
            if not grip.apart(s,.06,one) and not f_: return J
            J=s.J=s.joints(q)
        grip.apart(s,.06,one);return J
    def elbow(s,S1,d,L,sd,up):
        l=s.B.L1*max(1.,L/(s.B.aL*.995));hh=math.sqrt(max(1e-4,l*l-(L/2)**2));pole=np.array([sd*(.75-.45*up),.55-1.35*up,-.55-.45*up]);      # 손을 들수록 팔꿈치는 아래로
        pole-=d*(pole@d);pole/=np.linalg.norm(pole);return S1+d*L/2+pole*hh,l
    def joints(s,q):
        g,B,p=s.g,s.B,s.B.p;R=np.linalg.inv(np.array(g.root.matrix_world));par=R@np.array(g.neck.parent.matrix_world);bR=par[:3,:3];ax,an=aa(bR);piv=np.array([0,.08,p['cz']+.35])
        J=dict(breath=.020*q.get('breath',0),bend=dict(p=piv,r=(ax,an)));ub=lambda x:piv+rm(ax,-an)@(np.asarray(x)-piv)
        nm_=np.array(Euler(g.neck.rotation_euler).to_matrix());na,nn=aa(nm_);J['neck']=dict(p=np.array([0,.05,p['nz']]),r=(na,nn*.75),t=np.array([q.get('hx',0),0,q.get('hz',0)*.6]))
        J['arm']=[];J['leg']=[];hx_=.12 if q.get('prop') and q['prop'][0] in('phone','cup','money') else 1.
        for i,sd in ((0,-1),(1,1)):
            f=np.array([sd,1,1]);H=(R@np.array(s.hobj(i).matrix_world));w=ub(H[:3,3]);S=B.S*f;up=float(ss(p['sz']-.5,p['sz']+.6,w[2]));sh=np.array([0,-.03,.16])*up+np.array([-sd*.06,-.06,0])*float(ss(.45,.0,w[0]*sd));S1=S+sh;d=w-S1;L=np.linalg.norm(d);
            w0=w.copy();cx_=p['ra'][2]*1.18
            if hx_==1 and .03<sd*w[0]<cx_: w[0]=sd*cx_                  # 두 앞발이 겹치지 않게
            for _ in range(5):
                h_=.03;ds=B.parts(np.array([w,w+[h_,0,0],w+[0,h_,0]]))[0]
                if ds[0]>p['ra'][2]*.72: break
                gr=np.array([ds[1]-ds[0],min(ds[2]-ds[0],-.3*h_),0]);gr/=np.linalg.norm(gr)+1e-9;w=w+gr*(p['ra'][2]*.75-ds[0])
            for _ in range(5):                                     # 팔뚝이 몸통에 묻히면 배를 돌아 바깥·앞으로
                d=w-S1;L=np.linalg.norm(d)
                if L>B.aL*1.05: w=S1+d*(B.aL*1.05/L);d=w-S1;L=B.aL*1.05
                e=s.elbow(S1,d/L,L,sd,up)[0];pt=e+(w-e)*np.linspace(.15,.95,9)[:,None];dd=B.parts(pt)[0]-p['ra'][1]*.62;j=int(dd.argmin())
                if dd[j]>=-.01: break
                h_=.03;x=pt[j];g3=B.parts(np.array([x+[h_,0,0],x+[0,h_,0],x+[0,0,h_]]))[0]-B.parts(x[None])[0];g3=np.array([g3[0]*hx_,min(g3[1],-.4*h_),.3*g3[2]]);w=w-g3/np.linalg.norm(g3)*dd[j]*1.15
            if hasattr(s,'hsv'):                                   # 손끝까지 몸통 밖으로
                ov=((s.hsv[i][::4]@(R@np.array(s.hobj(i).matrix_world))[:3,:3].T)@rm(ax,-an).T)
                for _ in range(3):
                    pt=w+ov;dd=B.parts(pt)[0];j=int(dd.argmin())
                    if dd[j]>-.05: break
                    h_=.03;x=pt[j];g3=B.parts(np.array([x+[h_,0,0],x+[0,h_,0],x+[0,0,h_]]))[0]-dd[j];g3=np.array([g3[0]*hx_,g3[1] if hx_==1 else min(g3[1],-.4*h_),g3[2]*.3]);w=w-g3/(np.linalg.norm(g3)+1e-9)*(dd[j]+.03)
            d=w-S1;L=np.linalg.norm(d);mv=np.linalg.norm(w-w0)>.004
            if mv or L>B.aL*1.06:                                   # 안 닿으면 손을 닿는 곳으로
                l_=min(L,B.aL*1.06);w=S1+d*(l_/L);d=w-S1;L=l_;M=s.hobj(i).matrix_world.copy();M.translation=Vector((np.array(g.root.matrix_world)@np.r_[piv+rm(ax,an)@(w-piv),1])[:3]);s.hobj(i).matrix_world=M
            d/=L;e,l=s.elbow(S1,d,L,sd,up);u0=B.u*f;a1,n1=between(u0,e-S1);Rs=rm(a1,n1);a2,n2=between(u0,Rs.T@(w-e));J['arm'].append(dict(fd=(w-e)/np.linalg.norm(w-e),s=(a1,n1),e=(a2,n2),sh=sh))
            rx,lz=q.get('leg',((0,0),(0,0)))[i];rx=float(np.clip(rx,-.8,.8));H0=B.H*f;A0=B.A*f;off=A0-H0;t=H0+rm((1,0,0),rx)@off+np.array([0,0,lz]);t,Fo=life.foot(s,q,i,t,A0);dd=t-H0;Lq=min(np.linalg.norm(dd),(np.linalg.norm(B.K-B.H)+np.linalg.norm(B.A-B.K))*.999);dn=dd/np.linalg.norm(dd);kl=np.linalg.norm(B.K-B.H);k2=np.linalg.norm(B.A-B.K);Lq=max(Lq,abs(kl-k2)+.02);xa=(kl*kl-k2*k2+Lq*Lq)/(2*Lq);kh=math.sqrt(max(0,kl*kl-xa*xa));kp=np.array([sd*.12,-1,0]);kp-=dn*(kp@dn);kp/=np.linalg.norm(kp);K1=H0+dn*xa+kp*kh
            a1,n1=between((B.K-B.H)*f,K1-H0);Rh=rm(a1,n1);a2,n2=between((B.A-B.K)*f,Rh.T@(H0+dn*Lq-K1));RK=Rh@rm(a2,n2);fo=Fo@rm((1,0,0),q['fp'][i] if q.get('fp') else rx*.55-(.55*max(0,lz) if rx>0 else 0));a3,n3=aa(RK.T@fo);J['leg'].append(dict(h=(a1,n1),k=(a2,n2),a=(a3,n3)))
        return J
    def pose(s,q,T=0.,dt=1/24):
        g,B=s.g,s.B;g.pose(q,T=T,dt=dt);bpy.context.view_layer.update();grip.hold(s,q);bpy.context.view_layer.update();grip.limit(s,T,dt);pr=q.get('prop');one=pr[1] if pr else None;two=pr and pr[0] in('phone','cup','money');(None if two else grip.apart(s,one=one));J=s.J=s.joints(q);bpy.context.view_layer.update();J=s.settle(q,J,one) if not two else J;bpy.context.view_layer.update();grip.wrist(s,J,70 if q.get('prop') else 58);vv=B.skin(s.v,s.wv,J);setv(s.o,vv);grip.plant(s,vv,max(0.,q.get('z',0)));P=B.skin(s.fur.P,s.wf,J)
        tip=B.skin(s.fur.P[:,None]+s.fur.D,s.wf,J)-P[:,None];s.fur.update(P,lambda D:tip,np.array(g.root.matrix_world),N=(B.skin(s.fur.P+s.fur.N*.02,s.wf,J)-P)*50,T=T,dt=dt,wind=q.get('wind',.012))
        for c in s.cl: c.pose(J,T,dt)
