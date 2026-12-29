"""걸음 — 손으로 짠 키 포즈 걷기(2026-12-29 사용자 지적: 제자리에서 발만 젓고 몸이 미끄러져 화면을 늘린 것처럼 보였다).
원칙: 디딘 발은 바닥의 그 자리에 못 박히고, 몸이 그 위를 지나간다. 앞으로 간 거리는 걸음 수에서 나온다(따로 미는 dx 없음).
쓰기: cast 에 "a":"walk|sneak|trudge|hurry", "turn":±60~75(가는 쪽), "x":출발 자리. 더 넣을 수 있는 값 "wait":서 있다 출발(초), "steps":걸음 수(다 걷고 멈춰 선다)
키 표 = 한 발이 뜬 동안(u 0~1)의 자세: (u, 값). 값 사이는 부드럽게 잇는다"""
import math,numpy as np
SC=4.225
def key(u,K):
    u=min(max(u,K[0][0]),K[-1][0])
    for (a,x),(b,y) in zip(K,K[1:]):
        if u<=b: t=(u-a)/(b-a);t=t*t*(3-2*t);return x+(y-x)*t
    return K[-1][1]
# P 한 걸음(초) st 보폭 배율 lift 발 높이 fwd 발 앞으로 · heel 뒤꿈치 들기(+)/발끝 들기(-) · dip 무릎 굽힘 · v 디딜 때 남은 속도(0=한 발마다 멈칫)
G=dict(
 walk=dict(P=.52,st=1.0,v=1.,fwd=((0,0),(.5,.52),(.88,1.),(1,1.)),lift=((0,0),(.38,.20),(.70,.11),(1,0)),swing=((0,.50),(.25,.28),(.55,-.05),(.85,-.16),(1,0)),off=((0,0),(.62,0),(1,.55)),dip=((0,.14),(.18,.15),(.55,.05),(.85,.08),(1,.14)),side=.10,roll=.035,twist=.09,lean=0.,arm=.46),
 sneak=dict(P=.84,st=.66,v=.12,fwd=((0,0),(.18,.04),(.62,.90),(.80,1.),(1,1.)),lift=((0,0),(.34,.27),(.62,.22),(.86,0),(1,0)),swing=((0,.35),(.22,.30),(.45,.04),(.66,.04),(.86,.12),(1,0)),off=((0,0),(.55,.05),(1,.35)),dip=((0,.17),(.30,.06),(.62,.10),(.86,.19),(1,.17)),side=.15,roll=.05,twist=.05,lean=.0,arm=0.),
 trudge=dict(P=.80,st=.72,v=.55,fwd=((0,0),(.5,.46),(.92,1.),(1,1.)),lift=((0,0),(.45,.09),(1,0)),swing=((0,.30),(.4,.22),(.9,0),(1,0)),off=((0,0),(.7,0),(1,.30)),dip=((0,.13),(.25,.16),(.6,.08),(1,.13)),side=.17,roll=.07,twist=.06,lean=0.,arm=.22),
 hurry=dict(P=.30,st=1.06,v=1.,fwd=((0,0),(.5,.55),(.9,1.),(1,1.)),lift=((0,0),(.42,.26),(1,0)),swing=((0,.65),(.4,.5),(.8,-.1),(1,0)),off=((0,0),(.5,0),(1,.65)),dip=((0,.13),(.25,.15),(.6,.05),(1,.13)),side=.06,roll=.03,twist=.12,lean=0.,arm=.55))
def ok(c): return c['a'] in G and c['c']!='magpie'
def stride(N,g):
    B=N.B;L=np.linalg.norm(B.K-B.H)+np.linalg.norm(B.A-B.K);h=(B.H[2]-B.A[2])-.10;return 1.10*g['st']*math.sqrt(max(.05,(L*.985)**2-h*h))
def plan(n,wait,t):
    """t 초에 몇 번째 걸음(j)의 어디(u)인가. n=None 이면 끝없이"""
    x=max(0.,t-wait);return x
def state(N,c,t):
    g=G[c['a']];P=g['P']*c.get('pace',1.);S=stride(N,g);n=c.get('steps');n=int(n) if n else 10**6;x=max(0.,t-c.get('wait',0.))/P;j=int(x);u=x-j;done=j>=n+1
    if done: j=n;u=1.
    pl=lambda k:0. if k<0 else S*(min(k,n-1)+1) if n<10**6 else S*(k+1)          # k 번째 걸음이 딛는 자리. 마지막 걸음은 발을 모은다
    a,b=(pl(j-2)+pl(j-1))/2,(pl(j-1)+pl(j))/2                                          # 골반: 두 발의 가운데에서 다음 가운데로
    v=lambda k:0. if k<=0 or k>n else g['v']*S
    h00=2*u**3-3*u*u+1;h10=u**3-2*u*u+u;h01=-2*u**3+3*u*u;h11=u**3-u*u;r=h00*a+h10*v(j)+h01*b+h11*v(j+1)
    sw=j%2;f=[0,0];f[sw]=pl(j-2)+(pl(j)-pl(j-2))*key(u,g['fwd']);f[1-sw]=pl(j-1)
    return g,S,j,u,sw,r,f,done or t<=c.get('wait',0.),n
def dist(N,c,t):
    """앞으로 간 거리(m)"""
    k=N.g.root.matrix_basis.to_scale().y*N.sz.scale.y/SC;return state(N,c,t)[5]*getattr(N,'_gk',k) if N.__dict__.setdefault('_gk',k) else 0.
def shift(N,c,t):
    d=dist(N,c,t);a=math.radians(c.get('turn',0));return d*math.sin(a),-d*math.cos(a)
def pose(N,c,t,q):
    """q(표정이 든 기본 자세)에 걸음 포즈를 덮는다"""
    g,S,j,u,sw,r,f,rest,n=state(N,c,t);sg=1 if c.get('turn',0)>=0 else -1;w=lambda K:key(u,K);amp=min(1.,(j+u)/1.) if n>10**5 else min(1.,j+u)*max(0.,min(1.,n+1-(j+u)));amp=max(0.,amp)
    pd=1 if sw else -1                                                                 # 디딘 발 쪽(+왼발 x+)은 뜬 발의 반대
    side=-pd*g['side']*math.sin(math.pi*u)*amp;dip=w(g['dip'])*amp+.02
    ft=float(N.B.p['fl'][1]);hs=w(g['swing'])*amp;ho=w(g['off'])*amp;L=[0,0];fp=[0,0]
    up=lambda a:ft*math.sin(max(0,a))*.80
    L[sw]=w(g['lift'])*amp*(S/.8)**.5+up(hs);fp[sw]=hs;L[1-sw]=up(ho);fp[1-sw]=ho
    yaw_=g['twist']*(1 if sw else -1)*math.cos(math.pi*u)*amp
    q.pop('post',None);q.update(leg=((0,L[0]+dip),(0,L[1]+dip)),fp=tuple(fp),z=0,sq=0,x=side,twist=yaw_,roll=q.get('roll',0)*.4-side*.5,hx=-side*.3)
    q['stand']=dict(x=0.,feet=tuple((0.,-(f[i]-r),0.) for i in (0,1)),tw=yaw_)
    fw=[(f[i]-r)/S for i in (0,1)]                                                    # 팔: 반대쪽 발과 함께
    if c['a']=='sneak':
        b=math.sin(math.pi*min(1,u/.8));k=1 if sw else -1
        q.update(lean=0.,pitch=.10-.05*b,yaw=-sg*(.34 if j%4==1 and u>.0 else .10)*1.,hz=-.05+.04*b,ear=-.10+.12*b,hands=((-.56,-1.30-.10*fw[1],-1.72+.16*(b if k>0 else 0)),(.56,-1.30-.10*fw[0],-1.72+.16*(b if k<0 else 0))),curl=(.45,.45))
        y0=(.34 if (j-1)%4==1 else .10);y1=(.34 if j%4==1 else .10);e=min(1,u/.45);e=e*e*(3-2*e);q['yaw']=-sg*(y0+(y1-y0)*e);q['gx']=-sg*.25
    else:
        a=g['arm']*amp;z=-2.42;q.update(yaw=-sg*.16-yaw_*.8,pitch=.02+(.16 if c['a']=='trudge' else 0)+.03*math.sin(2*math.pi*u),hz=(-.04 if c['a']=='trudge' else 0)+.02*math.sin(2*math.pi*u),ear=.10*math.sin(2*math.pi*u-.8)*amp,hands=((-1.16,-.34-a*2*fw[1],z+.35*a*abs(fw[1])),(1.16,-.34-a*2*fw[0],z+.35*a*abs(fw[0]))),curl=(.45,.45))
    q['tail']=.6*math.sin(math.pi*(j+u));return q
