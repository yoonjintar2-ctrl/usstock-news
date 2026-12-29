"""몸짓 공통 층 — act.py 의 모든 동작 위에 얹는다. 동작 함수 f(T,D) 를 여러 시각에서 불러 섞기만 하므로 시간만으로 정해지고, 어느 컴퓨터가 어느 장을 맡아도 같다.
 1 준비·여운: 가려는 쪽 반대로 살짝 갔다가(ant) 감쇠 스프링으로 따라와 넘쳤다 돌아온다(om, ze)
 2 시간차: 눈 → 골반·몸통 → 머리 → 손
 3 무게: 골반이 한쪽 다리로 옮겨 가고(px) 무릎이 굽고 펴진다(kn). 발은 바닥에 붙어 있고(stand) 많이 돌 때만 한 발씩 떼어 옮긴다
 4 숨·작은 움직임, 말할 때 고개·어깨 박자, 시선이 크게 바뀔 때 깜빡임
 5 긴 샷: 되감지 않는다. 시간은 계속 흐르고 VAR 의 다른 손·자세로 1.6~2.6초마다 갈아탄다
동물 성격은 SPC 표. film.py 는 who(이름) 을 부른다. 안 부른 점검 도구는 명령줄에서 이름을 찾는다.
점검: python3 life.py graph [동물] [동작,…]  → 시간 그래프 점수(튐·정지·아랫몸)"""
import math,sys,numpy as np
S=math.sin
def e(a,b,x): t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
# om 빠르기(클수록 빨리 따라옴) ze 감쇠(작을수록 통통) ant 준비 세기 lag 머리·손 늦음(초) sway 무게 옮기는 폭 per 옮기는 간격 kn 무릎 br 숨 빠르기 bob 말할 때 박자 bounce 통통
SPC=dict(
 bear=dict(om=13,ze=.80,ant=.26,lag=(.05,.07),sway=0.2,per=3.3,kn=.075,br=1.7,bob=.9,bounce=0.),
 turtle=dict(om=11,ze=.95,ant=.16,lag=(.09,.09),sway=0.12,per=4.0,kn=.050,br=1.4,bob=.8,bounce=0.),
 rabbit=dict(om=24,ze=.55,ant=.24,lag=(.02,.04),sway=0.13,per=1.9,kn=.055,br=3.4,bob=1.25,bounce=.030),
 magpie=dict(om=34,ze=.62,ant=.20,lag=(.0,.03),sway=.12,per=1.7,kn=0.,br=3.0,bob=1.1,bounce=.020,snap=.30),
 tiger=dict(om=16,ze=.68,ant=.24,lag=(.04,.06),sway=0.16,per=3.0,kn=.065,br=1.9,bob=1.,bounce=0.),
 deer=dict(om=21,ze=.62,ant=.20,lag=(.05,.05),sway=0.12,per=2.6,kn=.045,br=2.5,bob=.9,bounce=0.),
 fox=dict(om=22,ze=.60,ant=.22,lag=(.04,.05),sway=0.15,per=2.5,kn=.055,br=2.3,bob=1.05,bounce=0.),
 raccoon=dict(om=20,ze=.62,ant=.24,lag=(.03,.05),sway=0.15,per=2.5,kn=.060,br=2.4,bob=1.05,bounce=.010),
 dog=dict(om=21,ze=.58,ant=.24,lag=(.03,.05),sway=0.14,per=2.4,kn=.060,br=2.7,bob=1.1,bounce=.012),
 sheep=dict(om=17,ze=.70,ant=.20,lag=(.05,.06),sway=0.14,per=2.9,kn=.055,br=2.1,bob=.9,bounce=.0))
clear=None                                             # act.clear_eyes(act.py 가 넣는다)
WHO=None;LEN={}                                            # LEN: 동작의 제 길이(act.py 가 채운다)
def who(nm): 
    global WHO
    WHO=nm
def spc():
    global WHO
    if WHO is None:
        t=[x for a in sys.argv[1:] for x in a.replace('/',':').split(':')];WHO=next((x for x in t if x in SPC),'dog')
    return SPC[WHO]
RH,LH=(-1.22,-.42,-2.42),(1.22,-.42,-2.42);REST=np.array(RH+LH)
CORE=('x','z','sq','lean','twist');HEAD=('yaw','pitch','roll','hx','hz')
A3=set()                                                # act3 동작 이름(act.py 가 채운다). 손 자리(at)·자세(post)가 제 시각에 맞물려 있어 손은 늦추지 않는다
MOVE=('walk','run','sneak','stroll','hike','stairs','mopping','vacuum','trot','busdance')                                # 발을 스스로 옮기는 동작: 발 붙이기 없음
RAW=dict(stroll=1.,hike=1.,stairs=1.,mopping=1.,vacuum=1.,trot=1.,busdance=1.,shiver=1.,nervous=.6,laugh=.35,phonelaugh=.35,walk=1.,run=1.,sneak=.8,shock=.3,cheeks=.3,gasp=.3)   # 스프링으로 뭉개지 않고 그대로 두는 비율(떨림·발걸음)
TALK=dict(talk=1.,happy=1.,explain=1.,scold=1.2,gossip=.9,phone=.8,whisper=.7,hello=.7,wavno=.9,beg=.7,shytalk=.7,point=.9,chairtalk=.9,floortalk=.9,stepscold=.8,serve=.6,hug_a=.5,massage_a=.4,comfort_a=.5,eyepoint=.6,browpoint=.6,nosepoint=.6,earpoint=.6)
# 동작별 온몸 자세: px 골반(+ 화면 오른쪽) kn 무릎 tw 몸통 돌림 ln 상체 기울임 fr·fl 오른발·왼발 옮김(옆, 앞-) sw 무게 옮기기 배율
P0=dict(px=0,kn=0,tw=0,ln=0,fr=(0,0),fl=(0,0),sw=1.)
ST=dict(
 idle=dict(px=.05,kn=.01,fl=(.04,-.05),sw=1.7),talk=dict(px=.07,tw=.06,fr=(-.03,-.10)),happy=dict(px=0,kn=.05,sw=1.2),explain=dict(px=-.10,kn=.03,tw=.10,ln=-.03,fr=(-.10,-.20)),
 scold=dict(px=-.08,kn=.06,tw=.08,fr=(-.10,-.30),sw=.5),gossip=dict(px=-.13,kn=.06,ln=-.04,sw=.5),whisper=dict(px=.14,kn=.07,ln=.05,fl=(.12,-.08),sw=.4),phone=dict(px=.12,ln=-.04,tw=-.08,fr=(-.05,-.08),sw=1.2),
 text=dict(px=-.09,kn=.03,ln=.03,fl=(.06,-.08),sw=1.),listen=dict(px=.16,kn=.06,ln=.05,fl=(.14,-.05),sw=.3),shrug=dict(px=.05,kn=.07,ln=-.03,sw=.4),bow=dict(kn=.05,sw=.2),beg=dict(kn=.20,fr=(.05,-.06),fl=(-.05,-.06),sw=.5),
 dance=dict(kn=.08,sw=0),doze=dict(px=.05,kn=.05,sw=1.3),cough=dict(px=-.05,kn=.08,ln=-.03,sw=.4),backache=dict(px=.12,kn=.10,ln=-.03,fl=(.06,-.10),sw=.3),nervous=dict(kn=.05,fr=(.08,0),fl=(-.08,0),sw=1.5),
 wink=dict(px=.14,kn=.03,ln=-.05,tw=-.08,sw=.4),money=dict(px=-.06,kn=.03,sw=1.1),eat=dict(px=.07,kn=.02,sw=1.2),drink=dict(px=-.07,kn=.02,sw=.8),look=dict(kn=.05,sw=.2),gasp=dict(px=0,kn=.05,fr=(.03,.12),sw=.4),
 proud=dict(kn=-.02,fr=(-.14,0),fl=(.14,0),sw=.6),relief=dict(px=.08,kn=.05,sw=.8),glare=dict(px=.12,kn=.02,ln=-.04,fr=(-.08,-.10),sw=.4),phonelaugh=dict(px=.08,kn=.07,sw=.8),shytalk=dict(kn=.05,fr=(.10,-.02),fl=(-.10,0),sw=.6),
 count=dict(px=.09,kn=.03,fr=(-.04,-.08),sw=.8),eyepoint=dict(px=.08,kn=.03,fr=(-.05,-.08),sw=.7),browpoint=dict(px=-.08,kn=.03,fl=(.05,-.08),sw=.7),lippoint=dict(px=.08,kn=.03,fr=(-.05,-.08),sw=.7),nosepoint=dict(px=-.08,kn=.03,fl=(.05,-.08),sw=.7),earpoint=dict(px=.10,kn=.03,sw=.7),
 mirror=dict(px=-.09,kn=.03,fr=(-.05,-.08),sw=.9),lens=dict(sw=.5),stepscold=dict(sw=.35),akimbo=dict(px=.10,sw=.4),crosshuff=dict(px=.08,sw=.4),pant=dict(sw=.5),wipe=dict(px=.06,sw=.7),pill=dict(sw=.5),photo=dict(sw=.7),serve=dict(sw=.4),backcry=dict(sw=.5),kneeslap=dict(sw=.5),eavesdrop=dict(sw=.2),peek=dict(sw=.0),sebae=dict(sw=0),
 cheeks=dict(kn=.05,fr=(0,.14),sw=.7),shock=dict(kn=.05,fr=(-.05,.16),fl=(.05,0),sw=.7),laugh=dict(px=-.05,kn=.10,ln=.02,sw=.8),sigh=dict(px=.07,kn=.08,sw=.7),suspect=dict(px=.13,kn=.05,ln=.03,fl=(.10,-.16),sw=.4),
 nod=dict(px=.05,kn=.03,sw=.6),no=dict(px=0,kn=.03,sw=.6),cry=dict(px=.05,kn=.10,fr=(.09,0),fl=(-.09,0),sw=.6),angry=dict(px=-.04,kn=.05,fr=(-.14,-.10),fl=(.14,0),sw=.3),sulk=dict(px=.13,kn=.02,ln=-.05,sw=.3),
 shy=dict(kn=.05,fr=(.12,-.04),fl=(-.10,0),sw=.4),flutter=dict(kn=.05,fr=(.07,0),fl=(-.07,0),sw=1.),belly=dict(px=-.05,kn=.16,fr=(.08,0),fl=(-.08,0),sw=.4),chest=dict(px=-.10,kn=.10,ln=-.04,fr=(-.05,.12),sw=.3),
 knee=dict(px=.12,kn=.10,fr=(-.04,-.10),sw=.2),dizzy=dict(kn=.08,fr=(-.12,0),fl=(.12,0),sw=.3),shiver=dict(kn=.12,fr=(.10,0),fl=(-.10,0),sw=.3),think=dict(px=.13,ln=-.04,fr=(-.05,-.10),sw=.7),oops=dict(px=-.05,kn=.06,sw=.4),
 wavno=dict(px=0,kn=.05,fr=(0,.12),sw=.5),clap=dict(kn=.05,sw=.9),cheer=dict(kn=.06,fr=(-.10,0),fl=(.10,0),sw=.2),hello=dict(px=.11,kn=.03,ln=-.04,fl=(.06,-.06),sw=.6),yawn=dict(px=.06,kn=.04,ln=.03,sw=.5),point=dict(px=-.14,kn=.05,ln=.02,fr=(-.14,-.14),sw=.3))
# 유지 구간 변주: 손 (오른, 왼 — None 은 원래대로) 과 머리·골반을 바꾼다. 물건을 쥔 동작은 손을 두고 자세만
_h=lambda r=None,l=None,**k:dict(r=r,l=l,**k)
VAR=dict(
 talk=[_h(l=(1.02,-1.36,-1.86),px=-.13,roll=-.05),_h(r=(-1.02,-1.36,-1.86),l=(.62,-1.10,-2.36),px=.10,yaw=.06)],explain=[_h(r=(-.62,-1.18,-2.26),l=(1.18,-1.36,-1.70),px=.18,roll=-.08,twist=-.16),_h(r=(-1.05,-1.42,-1.86),l=(1.05,-1.42,-1.90),px=.05,pitch=.05)],
 happy=[_h(r=(-.34,-1.40,-1.90),l=(.34,-1.40,-1.94),px=.08,roll=.06),_h(r=(-1.25,-1.25,-1.70),l=(.60,-1.25,-2.10),px=-.08)],scold=[_h(r=(-1.02,-.85,-2.22),l=(1.02,-.85,-2.22),pitch=.06,px=.10),_h(px=-.03,roll=.06)],
 gossip=[_h(roll=.05,px=-.04,yaw=-.10),_h(l=(.62,-1.15,-2.20),pitch=.05)],whisper=[_h(r=(-.60,-1.20,-2.20),roll=.03,px=.04),_h(pitch=.05,yaw=.06)],phone=[_h(l=(.98,-1.20,-1.95),px=-.20,roll=.04),_h(l=(.40,-1.18,-2.40),px=.02,pitch=.03,yaw=.05)],
 text=[_h(px=.16,roll=.07),_h(px=.03,roll=-.06,pitch=-.04)],listen=[_h(pitch=.07,px=.02),_h(r=(-.45,-1.18,-2.20),roll=.04)],shrug=[_h(r=(-1.10,-1.15,-2.10),l=(1.10,-1.15,-2.10),roll=-.30,px=-.10),_h(yaw=.16)],
 suspect=[_h(r=(-.30,-1.45,-1.70),yaw=.34,roll=.20,px=-.22,twist=-.20),_h(pitch=.05,hz=-.04)],glare=[_h(pitch=.05,roll=-.10,px=-.14),_h(roll=.04,yaw=-.08)],sulk=[_h(yaw=-.18,pitch=.10),_h(roll=.08,px=-.12)],
 nervous=[_h(r=(-.42,-1.38,-1.90),l=(.10,-1.30,-2.15),yaw=-.10,px=.10),_h(yaw=.12,px=-.10)],hello=[_h(l=(.70,-1.15,-2.20),roll=-.18,px=-.18),_h(pitch=.10)],think=[_h(roll=-.26,yaw=-.30,px=-.18,pitch=.06),_h(roll=.03)],
 sigh=[_h(yaw=-.14,roll=.08,px=-.14),_h(yaw=.10,pitch=-.05)],relief=[_h(roll=-.10,px=-.14),_h(pitch=.05)],angry=[_h(yaw=.12,px=.10,roll=.06),_h(pitch=-.08,px=-.05)],cry=[_h(l=(.40,-1.30,-2.10),roll=.10,px=-.12),_h(pitch=.06)],
 shock=[_h(yaw=.10,roll=.05,px=.06),_h(pitch=.05)],cheeks=[_h(yaw=.10,roll=.06,px=.07),_h(roll=-.06,pitch=.04)],gasp=[_h(yaw=-.10,roll=.06,px=-.07),_h(l=(.60,-1.25,-2.10),px=.07)],shy=[_h(yaw=.30,roll=-.18,px=.05),_h(pitch=.04)],
 shytalk=[_h(yaw=.14,roll=-.12),_h(pitch=.05)],flutter=[_h(roll=.08,px=.08),_h(r=(-.70,-1.42,-1.55),l=(.70,-1.42,-1.55),px=-.08)],proud=[_h(yaw=-.16,roll=-.10,px=.10),_h(pitch=.10)],laugh=[_h(r=(-.62,-1.02,-2.78),pitch=.14,px=.12),_h(l=(.95,-1.20,-2.00),roll=.08,px=-.06)],
 phonelaugh=[_h(pitch=.12,px=-.14),_h(l=(.95,-1.20,-2.00),px=.05)],belly=[_h(roll=.10,px=.12),_h(yaw=.12)],backache=[_h(yaw=.16,roll=-.10,px=-.08),_h(pitch=.06)],chest=[_h(roll=.16,px=.10),_h(yaw=.10)],knee=[_h(yaw=-.12,pitch=-.14),_h(roll=.12)],
 no=[_h(roll=.08,px=.10),_h(roll=-.06,px=-.10)],nod=[_h(roll=.07,px=-.10),_h(roll=-.05)],wavno=[_h(px=.12,roll=.07),_h(px=-.10,pitch=.05)],clap=[_h(px=.12,roll=.06),_h(px=-.12,pitch=.07)],beg=[_h(roll=.10,yaw=.08),_h(pitch=.10,yaw=-.06)],
 point=[_h(l=(.95,-1.30,-1.95),px=.06,yaw=.12),_h(roll=.09)],wink=[_h(roll=.24,px=-.20),_h()],money=[_h(px=.14,roll=.06),_h(px=-.04,roll=-.05)],eat=[_h(px=-.14,roll=-.05),_h(px=.04,yaw=.10)],drink=[_h(px=.14,yaw=.08),_h(px=0,roll=.05)],
 look=[_h(px=0),_h(pitch=.05)],oops=[_h(yaw=-.10,pitch=.06,px=.10),_h(roll=.08)],dizzy=[_h(l=(.98,-1.25,-1.80)),_h()],shiver=[_h(yaw=.08),_h(roll=.05)],cough=[_h(yaw=.12,px=.10),_h(roll=.05)],yawn=[_h(roll=-.12,px=-.12),_h(roll=.05)],cheer=[_h(roll=.08),_h(roll=-.08)],
 bow=[_h(px=.06),_h(px=-.06)],idle=[_h(px=-.12,yaw=.10,roll=-.04),_h(yaw=-.08,roll=.05,px=.03)],doze=[_h(),_h()])
GEN=[_h(yaw=.11,roll=-.07,px=.10),_h(yaw=-.05,pitch=.06,roll=.06,px=-.09)]                 # act3 에서 따로 정하지 않은 동작의 유지 변주(고개·골반만)
QUIET=('sebae','sleep','peek','fallback')            # 유지 변주 없음
PROP=('phone','phonelaugh','text','money','eat','drink')
FACE={('cry','sheep'):(-.24,.12,.16),('cry','deer'):(-.22,.08,.34),('cry','raccoon'):(-.24,.06,.14),('shock','turtle'):(-.08,.0,-.34)}
def swing(T,per,seed=0):
    """왼발·오른발에 번갈아 무게(-1~1). 머무는 시간이 조금씩 다르고 옮길 때는 .45 안팎 걸린다"""
    v=0.;t=-per*.35;s_=1. if seed%2 else -1.;i=seed
    while t<T:
        d=per*(.72+.56*((i*.618+.31)%1));w=.34*per if per<2.5 else .30*per;a=.55+.45*((i*.414+.2)%1);w*=1.35 if per>2.8 else 1.;v+=(s_*a-v)*e(t,t+w,T) if T<t+w else (s_*a-v);t+=d;s_=-s_;i+=1
    return v
def variant(n,T,D):
    """(지금 변주, 이전 변주, 섞임). 첫 변주는 제 길이의 72% 가 지난 뒤"""
    L=VAR.get(n) or (GEN if n in A3 and n not in MOVE+QUIET and n[-2:] not in('_a','_b') else None)
    if not L: return []
    t0=max(1.4,LEN.get(n,D)*.80);o=[];per=spc()['per'];g=.55+.30*per
    if T<t0: return o
    k=0
    while t0<T:
        d=g*(1.35+.5*((k*.618+.2)%1));w=.30+.06*per;up=e(t0,t0+w,T)*(1-e(t0+d,t0+d+w,T))
        c=[L[0],L[1],{}][k%3]
        if up>0 and c: o.append((c,up*(1. if k<3 else .8)))
        t0+=d;k+=1
    return o
_C={}
def kern(om,ze,h,n):
    """감쇠 스프링의 충격 응답 무게(합 1): 지난 시각의 자세를 이 무게로 더하면 늦게 따라와 살짝 넘친다"""
    k=(om,ze,h,n)
    if k not in _C:
        t=(np.arange(n)+.5)*h;wd=om*math.sqrt(max(1e-3,1-ze*ze));w=np.exp(-ze*om*t)*np.sin(wd*t);_C[k]=w/w.sum()
    return _C[k]
H_=1/40.;N_=20
def vec(q):
    h=q.get('hands',(None,None));r=q.get('hrot',((0,0,0),(0,0,0)));return np.array([q.get(k,0.) for k in CORE+HEAD]+list(h[0] if h[0] is not None else RH)+list(h[1] if h[1] is not None else LH)+list(r[0])+list(r[1])+[q.get('jaw',.05)],float)
def feel(n,f,T,D):
    """스프링 앞의 목표 자세(유지 변주 포함)"""
    T=max(0.,T);v=vec(f(T,D))
    k_=FACE.get((n,WHO))                                   # 손이 눈·입을 가리는 종: 볼 바깥으로(손을 든 만큼만)
    if k_:
        for i,sd in ((10,1),(13,-1)): v[i:i+3]+=np.array([k_[0]*sd,k_[1],k_[2]])*min(1,max(0,(v[i+2]+2.42)/.75))
    if n=='oops' and WHO in('rabbit','turtle','raccoon','sheep') and v[12]>-1.5: v[10:13]=(min(v[10],-1.02),v[11],-1.5)      # 팔이 짧아 이마에 못 닿고 눈을 가리던 것: 볼을 친다
    out=1-e(D-.5,D-.1,T)
    for c,k in variant(n,T,D):
        k*=out
        if n not in PROP or c.get('r') is None:
            if c.get('r') is not None: v[10:13]+=(np.array(c['r'])-v[10:13])*k
            if c.get('l') is not None and not n in('text','money','drink'): v[13:16]+=(np.array(c['l'])-v[13:16])*k
        for i,x in enumerate(CORE+HEAD): v[i]+=c.get(x,0.)*k
    return v
def pxvar(n,T,D): o=1-e(D-.5,D-.1,T);return sum(c.get('px',0.)*k for c,k in variant(n,T,D))*o
def live(n,f,T,D):
    p=spc();q=dict(f(T,D));post=q.get('post');pair=n[-2:] in('_a','_b');sit=bool(post) and post[0]!='stand';raw=1. if pair else RAW.get(n,0.);st={**P0,**ST.get(n,{})};mv=n in MOVE;bird=WHO=='magpie'
    w=kern(p['om'],p['ze'],H_,N_);F={}
    def at(t):
        t=round(max(0.,t),4)
        if t not in F: F[t]=feel(n,f,t,D)
        return F[t]
    h=.13;X=np.array([at(T-(j+.5)*H_) for j in range(N_)]);A=np.array([at(T-(j+.5)*H_+h) for j in range(N_)]);v=w@(X-p['ant']*(A-X)*(1-raw))                                   # 준비: 앞으로 갈 만큼의 반대로
    l1,l2=p['lag'];Y=lambda d:w@np.array([(lambda a:a-p['ant']*(at(T-d-(j+.5)*H_+h)-a)*(1-raw))(at(T-d-(j+.5)*H_)) for j in range(N_)])
    vh=Y(l1);va=Y(l2) if l2!=l1 else vh;now=at(T);v[5:10]=vh[5:10];v[10:22]=va[10:22]
    if raw: v[:10]+=(now[:10]-v[:10])*raw;v[10:22]+=(now[10:22]-v[10:22])*raw*(1. if mv else .5)
    if n in('phone','phonelaugh'): v[5:10]=now[5:10]        # 전화기를 볼에 대는 동안 머리와 손이 어긋나지 않게
    if sit: v[:5]=now[:5]                                  # 앉기·눕기: 몸통은 자세 그대로
    if n in PROP or n in A3: v[10:22]=now[10:22]                       # 물건 쥔 손은 쥠(gk)과 같은 때에 움직여야 한다
    if bird and not mv:                                    # 까치: 머리는 멈췄다 톡, 멈췄다 톡
        s=p['snap'];k=math.floor(T/s);j=.10*((k*.618)%1);u=e(k*s+j,k*s+j+.085,T);a,b=at(k*s-.02),at((k+1)*s-.02);v[5:8]=v[5:8]*.35+.65*(a+(b-a)*u)[5:8]
    for i in (12,15):                                      # 준비로 손이 처져 허리가 굽지 않게
        if now[i]>-2.54: v[i]=max(v[i],-2.54)
    d=dict(zip(CORE+HEAD,v[:10]));hr,hl=v[10:13].copy(),v[13:16].copy()
    a=e(.05,.50,T)*(1-e(D-.5,D-.08,T)) if n not in('idle','doze') else 1.
    # 무게 옮기기·무릎
    sd=sum(map(ord,n));sw=swing(T,p['per'],sd)*p['sway']*st['sw']*(0 if mv or sit or pair else 1)
    g=e(0,.22,T-0.)                                        # 자세 옮기기는 손보다 먼저 시작
    px=(st['px']*a*(p['sway']/.10)+sw+pxvar(n,T,D)*(p['sway']/.10))*(0 if mv or sit or pair else 1);px=float(np.clip(px,-.34,.34))
    mot=lambda t:(lambda b_,c_:float(np.abs(b_[[12,15]]-c_[[12,15]]).sum()*.5+np.abs(b_[4]-c_[4])*.6+np.abs(b_[6]-c_[6])*.8))(at(t+.14),at(t))
    push=np.array([mot(T-j*.03) for j in range(4)]).mean();rec=np.array([mot(T-.24-j*.03) for j in range(4)]).mean()          # 움직이기 직전 굽히고, 다 온 뒤 받아 준다
    kn=p['kn']*(1+.25*S(T*p['br']))*(.6 if n=='proud' else 1)+st['kn']*a+min(.22,.26*push*(1-raw)+.13*rec*(1-raw))*(1 if not mv else 0);kn=max(.012,kn) if not mv else 0
    # 말할 때 박자: 소리 덩어리마다 고개·어깨
    tk=TALK.get(n,0)*p['bob']
    if tk:
        J=np.mean([at(T-j*.045)[22] for j in range(6)])-.05;bt=.62+.09*S(T*.9);acc=S(math.pi*((T/bt)%1))**6;d['pitch']+=tk*(.12*J+.045*acc*a);d['hz']+=-.05*tk*J;d['roll']+=tk*.030*S(T*2.3+1)*a;d['lean']+=tk*.018*S(T*1.7)*a;hr[2]-=.05*tk*acc*a*(n!='phone');hl[2]-=.05*tk*acc*a;kn+=.018*tk*acc*a
    # 숨·작은 흔들림(서로 나눠떨어지지 않는 느린 물결)
    r=lambda k,f1:S(T*f1+k*1.7+sd)*.6+S(T*f1*.618+k*2.9+sd*.7)*.4
    br=S(T*p['br']);q['breath']=q.get('breath',br)*(1. if 'breath' in q else 1.1);still=0 if mv else 1
    m_=1.9 if WHO in('bear','turtle') else 1.
    w_=p['br']/2*(1.5 if m_>1 else 1.);d['yaw']+=m_*.060*r(1,1.25*w_)*still;d['pitch']+=(m_*.030*r(2,1.05*w_)-.014*br)*still;d['roll']+=(m_*.036*r(3,.8*w_)-.28*px)*still;d['hz']+=.012*br*still;d['sq']+=.006*br*still
    if n not in PROP and n not in A3: hr+=np.array([.02*r(4,1.1)-.10*px,.02*r(5,.9),.022*br])*still
    if n not in PROP and n not in A3: hl+=np.array([.02*r(6,1.0)-.10*px,.02*r(7,.95),.022*S(T*p['br']-.35)])*still
    d['lean']+=(st['ln']*a-.34*px)*still;d['twist']+=(st['tw']*a+.10*sw/max(.03,p['sway'])*.5)*still;d['hx']+=-.10*px
    if bird and still:                                     # 새 고개: .8초쯤마다 톡 돌리고 갸웃
        z=lambda k:((k*.618+sd*.13)%1-.5,(k*.414+sd*.29)%1-.5) if k>0 else (0.,0.);k=math.floor(T/.8);u=e(k*.8,k*.8+.10,T);a_,b_=z(k-1),z(k);g_=1. if n in('idle','talk','listen','think') else .45;d['yaw']+=.42*g_*(a_[0]+(b_[0]-a_[0])*u);d['roll']+=.26*g_*(a_[1]+(b_[1]-a_[1])*u)
    if p['bounce'] and not mv: b=abs(S(T*(5.2 if WHO=='rabbit' else 4.1)))**2*a;kn+=p['bounce']*(1-b)*(1.4 if TALK.get(n) or n in('happy','clap','flutter','hello') else .7);d['hz']+=.4*p['bounce']*b
    # 까치·호랑이·고라니는 뿌리째 기운다 → 발이 제자리에 있게 옮겨 준다
    leg=q.get('leg',((0,0),(0,0)))
    if post and (sit or pair or not bird):                 # 자세(post)가 있는 동작: 발·골반은 grip.posture 가 맡는다. 서 있을 때만 골반을 흔들고 무릎을 살짝 굽힌다
        if not mv and not sit and not pair: P_=dict(post[2]) if len(post)>2 else {};P_.update(sway=px,dip=kn*.8,lay=P_.get('lay',0.)+d['lean']-now[3],fold=P_.get('fold',0.)+.010*br);q['post']=(post[0],post[1],P_)
        d['lean']=now[3]
    elif not mv:
        L=[];ft=[]
        tws=lambda t:float(np.clip(abs(x_)-.22,0,None)*np.sign(x_)) if (x_:=at(t)[4]) or 1 else 0
        for i,k_ in ((0,'fr'),(1,'fl')):                      # 발: 제때 한 발씩 떼어 옮긴다
            dl=.02+.20*i if d['twist']<=0 else .22-.20*i;ph=lambda t:float(np.mean([tws(t-dl-j*.04) for j in range(6)]));y=ph(T);yv=abs(ph(T+.03)-ph(T-.03))/.06
            u=(T-dl*1.2)/.30;s_=e(0,1,u)*(1-e(D-.45+dl*.5,D-.15+dl*.5,T)) if n not in('idle','doze') else 1.;lift=4*s_*(1-s_)*.13*float(any(st[k_]));lift=max(lift,min(.13,.05*yv))
            ft.append((st[k_][0]*s_,st[k_][1]*s_,y));L.append((leg[i][0],leg[i][1]+kn+lift))
        q['leg']=tuple(L);q['stand']=dict(x=0.,feet=tuple(ft),tw=d['twist'])
        d['x']+=px
    if still and n not in PROP and not q.get('at'):                            # 얼굴 곁에 둔 손은 머리가 더 움직인 만큼 함께 돈다(파고들지 않게)
        om=np.array([d['pitch']-now[6],d['roll']-now[7],d['yaw']-now[5]])
        for h_ in (hr,hl): c_=np.cross(om,h_-np.array([0,0,-1.05]))+np.array([d['hx']-now[8],0,d['hz']-now[9]]);h_+=c_*e(-2.0,-1.55,h_[2])*.9
    q.update({k:float(x) for k,x in d.items()});q['hands']=(tuple(hr),tuple(hl))
    if not mv and n not in A3:                             # 무릎을 굽혀도 늘어뜨린 손이 바닥에 끌리지 않게
        g_=1.1 if WHO=='turtle' else .45;lo=-2.62 if WHO=='turtle' else -9;low=min(now[12],now[15])<-2.7;g_*=.25 if low else 1;lo=-9 if low else lo      # 무릎 짚기·절은 그대로
        q['hands']=tuple((h[0],h[1],max(lo,h[2]+g_*kn*e(-1.9,-2.4,h[2]) if h[2]<-1.9 else h[2])) for h in q['hands'])
    if mv: q['hands']=(tuple(v[10:13]),tuple(v[13:16]))
    q['hrot']=(tuple(v[16:19]),tuple(v[19:22]))
    if bird and not mv and not sit and not pair: q['x']+=5.2*S(q['lean'])*.9;q['leg']=tuple((x,max(0,z-kn)) for x,z in q['leg'])
    if clear is not None: q=clear(q)                       # 층을 얹은 뒤에도 웃을 때 반눈 금지
    if 'stand' in q: q['stand']['x']=-q['x']
    # 고개가 크게 돌 때 눈을 깜빡인다(놀람·감은 눈은 빼고)
    if n not in('shock','cheeks','gasp','laugh','phonelaugh','doze','dizzy','no','run','glare','angry'):
        y=lambda t:at(t)[5]+.6*at(t)[4];c=float(np.clip((abs(y(T+.10)-y(T-.06))-.13)/.12,0,1));lu=q.get('lu',-.30);lu=lu if isinstance(lu,tuple) else (lu,lu);q['lu']=tuple(x+(max(x,.85)-x)*c for x in lu)
    return q
def wrap(n,f):
    def g(T,D): return live(n,f,T,D)
    g.raw=f;g.__name__=n;return g
def foot(N,q,i,t,A0):
    """nature.Natural.joints 가 부른다: 골반이 움직여도 발은 그 자리. 돌려주는 값 = (뿌리 좌표의 발목 자리, 발 방향 보정 행렬)"""
    s=q.get('stand')
    if not s: return t,np.eye(3)
    M=np.array(N.g.root.matrix_basis);R=M[:3,:3];k=np.linalg.norm(R,axis=0);Q=R/k;tz=math.atan2(Q[1,0],Q[0,0]);fx,fy,fy_=s['feet'][i];tw=s['tw'];fac=tz/tw if abs(tw)>.02 else 1.;a=tz+(fy_-tw)*fac
    c,n=math.cos(a),math.sin(a);Z=np.array([[c,-n,0],[n,c,0],[0,0,1.]]);p=(A0+np.array([fx,fy,0]))*np.r_[k[0],k[1],k[2]];w=Z@p;w[0]+=s['x'];lz=t[2]-A0[2]
    o=np.linalg.solve(R,np.array([w[0],w[1],w[2]+lz*k[2]]));return o,Q.T@Z

def score(nms,acts=None,D2=None):
    """동작마다 (튐: 한 프레임 최대 이동, 정지: 거의 멈춘 가장 긴 시간, 아랫몸: 골반·무릎·발이 움직인 폭, 머리·손 움직임) — 고치기 전 / 뒤"""
    import act;R={}
    for nm in nms:
        who(nm)
        for n in acts or list(act.ACTS):
            D=act.ACTS[n][0];E=D2 or D;o=[]
            for g in (globals_raw(act,n),getattr(act,n)):
                V=[];B=[]
                for i in range(int(E*15)+1):
                    t=i/15
                    if D2 and g is not getattr(act,n): m=(t-D*.76)%(D*.8);t=t if t<D*.76 else (D*.76-m if m<=D*.4 else D*.36+m-D*.4)
                    q=act.base(t,**g(t,99 if D2 and g is getattr(act,n) else D));v=vec(q);l=np.array(q.get('leg',((0,0),(0,0))),float);f=q.get('stand',dict(feet=((0,0,0),(0,0,0))))['feet'];V.append(v[:16]);B.append(np.r_[v[0],l[0]*[1.5,1],l[1]*[1.5,1],np.array(f).ravel()*[1,1,.4]*1. if 0 else np.array(f).ravel(),v[2]*4])
                V,B=np.array(V),np.array(B);d=np.abs(np.diff(V,axis=0));sp=d[:,:5].sum(1)*2+d[:,5:10].sum(1)+.5*d[:,10:16].sum(1);r=best=0
                for x in sp: r=r+1 if x<.012 else 0;best=max(best,r)
                hd=max(np.linalg.norm(np.diff(V[:,10:13],axis=0),axis=1).max(),np.linalg.norm(np.diff(V[:,13:16],axis=0),axis=1).max());o.append((round(float(hd),2),round(best/15,2),round(float(np.ptp(B,axis=0).sum()),2),round(float(sp.mean()),3)))
            R[nm,n]=o
    return R
def globals_raw(act,n): return getattr(getattr(act,n),'raw',getattr(act,n))
if __name__=='__main__':
    A=sys.argv
    for k,(a,b) in score(A[2].split(','),A[3].split(',') if len(A)>3 and A[3]!='all' else None,float(A[4]) if len(A)>4 else None).items(): print(k[0],k[1],'전',*a,'뒤',*b)
