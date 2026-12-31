# ---------- 2026-12-29 추가분 (act.py 가 읽어 들인다). 온몸 동작: 앉기·눕기·꿇기·둘이 하기. 쓰임은 ACT3.md
# 새 키: post 자세, at 손 자리, ex 딸린 물건(뜻은 grip.py) · mag 까치에게만 덮어쓰는 값(drop 은 배가 닿는 바닥 높이)
def seat_(k=1.,h=1.25): return dict(leg=((-1.15*k,0),(-1.15*k,0)),drop=h,dk=k)      # 까치가 의자에
def flo_(k=1.,**m): return dict(leg=((-1.45*k,.26*k),(-1.3*k,.26*k)),drop=.02,dk=k,**m)      # 까치가 바닥에
def pulse(T,p,w=.12,o=0.): x=((T-o)%p)/p;x=min(x,1-x)*p;return math.exp(-(x/w)**2)
def one(a): return max(1e-3,min(1,a))
UPK=lambda j,u=.80,x=0.,y=-.28,h=1.12:('k',(j,u,(x,y,h)),(0,0,-1),((.25 if j==0 else -.25),-1,-.15))      # 손을 무릎에
AK=lambda i,k:(i,'hip',(.34,-.10,.11),(1 if i==0 else -1,.1,0),(.15 if i==0 else -.15,-.9,-.25),k)      # 손을 허리에
ST=('stool',)
# ===== 앉아서
def chairtalk(T,D):
    a=io(D,.1,.4)(T);m=a*talk_(T);b=S(T*5.4)*a
    return dict(bl=(.8,2.2),twist=.22*a,yaw=-.16*a+.07*S(T*1.9)*a,roll=.07*S(T*2.6)*a,pitch=.04*b,jaw=.05+.48*m,smile=.75-.1*m,brow=(.4*a+.2*b,.25*a),ear=.06*S(T*5),tail=.5*S(T*2.4),mag=seat_(),post=('chair',1,dict(legL=(.16,-.62,-.46+.06*max(0,S(T*6))*a),footL=(-.25,.3),fold=-.05+.10*a+.03*b)),ex=(ST,),hands=(L((-.70,-1.0,-2.6),(-1.10,-1.40,-1.66+.10*b),a),(.60,-1.05,-2.62)),at=((1,)+UPK(1)+(1,),(0,)+UPK(0)+(1-min(1,a),)),curl=(.05,.2))
def chairsigh(T,D):
    i=e(.1,.65,T)*(1-e(.7,.95,T));o=e(.75,1.25,T)*(1-e(D-.45,D-.05,T));p=(T-3.2)%3.8;j=.5*e(0,.7,p)*(1-e(.8,1.2,p)) if T>3.2 else 0;i+=j*o;o*=1-.8*j;w=.03*S(T*2.2)*o;x=max(.5*i,o)
    return dict(bl=(9,),pitch=-.14*i+.30*o,roll=-.10*o+w,yaw=.10*o,hz=.04*i-.05*o,breath=1.8*i-1.2*o,jaw=.05+.08*i+.22*o*(1-e(1.5,1.95,T)),smile=.75-1.35*x,brow=(.3*o,)*2,tilt=(1.1*x,)*2,lu=-.30+.15*i+.95*o,ll=(-.45+.3*o,)*2,puff=.5*o*(1-e(1.4,1.85,T)),ear=.75*o,tail=-.2*o,sq=.03*i-.03*o,mag=seat_(),post=('chair',1,dict(fold=-.08-.05*i+.36*o,legL=(.22,-.62,-.46),legR=(.10,-.42,-.52))),ex=(ST,),hands=((-.55,-1.15,-2.62),(.55,-1.15,-2.62)),at=((0,)+UPK(0,.86,.10)+(1,),(1,)+UPK(1,.70,-.10)+(1,)),curl=(.35,.2))
def floortalk(T,D):
    a=io(D,.1,.4)(T);m=a*talk_(T,6.6);b=S(T*4.6)*a;sl=pulse(T,1.5,.13,1.1)*a
    return dict(bl=(.7,2.),twist=-.20*a,yaw=.18*a+.06*S(T*2.2)*a,roll=-.08*a+.05*b,pitch=.05+.05*b,jaw=.05+.50*m,smile=.75+.1*a,brow=(.35*a+.3*sl,)*2,tail=.7*S(T*2.7),ear=.08*b,mag=flo_(),post=('cross',1,dict(fold=.05+.05*b)),hands=((-.62,-1.10,-2.62),(1.12,-1.35,-1.62+.12*b)),at=((0,)+UPK(0,.72)+(1,),(1,)+UPK(1,.75)+(max(sl,1-min(1,a)),)),curl=(.25,.05))
def flop(T,D):
    n=e(.02,.18,T)*(1-e(.18,.32,T));k=e(.22,.52,T);hit=math.exp(-((T-.58)/.09)**2);a=e(.55,.80,T);s=S(T*2.4)*a
    return dict(bl=(9,),mag=flo_(k),post=('floor',max(1e-3,k),dict(fold=-.12+.16*hit+.14*a+.02*s,legL=(.36,-.72,None),legR=(.20,-.86,None))),sq=.05*n-.10*hit,pitch=-.12*n+.30*hit+.14*a+.05*S(T*1.7)*a,roll=.13*a+.05*s,yaw=-.12*a+.20*S((T-1.4)*2.6)*e(1.4,1.9,T)*(.55+.45*S(T*.9)),hz=-.05*a,jaw=.05+.30*k*(1-.6*a),smile=.75-1.3*max(k,a),brow=(.6*k-.3*a,)*2,tilt=(1.1*k,)*2,lu=-.30-.4*k*(1-a)+.55*a,pup=1-.2*k,ear=.6*a-.4*n+.4*hit,tail=.3*hit,breath=1.2*S(T*5)*a,hands=(L(RH,(-1.35,-.60,-2.60),a),L(LH,(1.30,-.95,-2.65),a)),at=((0,'g',(-.72,.10,.10),(0,0,-1),(-.5,-1,0),a),(1,'g',(.66,-.25,.10),(0,0,-1),(.5,-1,0),a)),curl=(.1,.1))
def fallback(T,D):
    n=e(0,.20,T)*(1-e(.20,.40,T));k=e(.24,.62,T);b=math.exp(-((T-.68)/.10)**2);a=e(.66,.85,T);w=S(T*9.5)*a*(1-.55*e(1.4,2.2,T))
    return dict(bl=(9,),twist=.62*k,mag=dict(leg=((-.5*k-.3*w*k,0),(-.5*k+.3*w*k,0)),drop=.02,dk=k,tip=-1.15*k),post=('back',max(1e-3,k),dict(fold=-1.18-.12*b+.03*w,legR=(.26,-.62+.10*w,-.36+.16*w),legL=(.30,-.52-.10*w,-.30-.16*w))),pitch=.05*n-.10*k+.36*a+.12*b,roll=.08*w,yaw=-.40*a,sq=-.06*n,jaw=.05+.62*k*(1-.45*a),smile=.75-1.1*k,brow=(1.1*k,)*2,tilt=(.7*k,)*2,lu=-.30-.7*k*(1-a)+.35*a,pup=1-.35*k*(1-.6*a),ear=-.3*k+.6*a,tail=.6*k,hands=(L(RH,(-1.62,-.70,-.55+.30*w),k),L(LH,(1.62,-.70,-.55-.30*w),k)),curl=(.0,.0))
def floorlaugh(T,D):
    q=laugh(T,D);a=io(D,.1,.4)(T);sl=pulse(T,.44,.085,.1)*a;w=S(T*5.2)*a;h=(1-sl)*a
    q.update(mag=flo_(),sq=.02*S(T*26)*a,twist=.24*a,pitch=-.20*a+.05*S(T*26)*a,yaw=-.25*a,roll=.10*w,post=('floor',1,dict(fold=-.10-.26*a+.10*sl+.03*S(T*26)*a,legR=(.22,-.74,None,.16*max(0,w)),legL=(.34,-.80,None,.20*max(0,-w)))),hands=((-.30,-1.24,-2.35),(1.25,-1.0,-2.55+.9*h)),at=((0,'b',(.05,.42,.06),(0,1,0),(1,-.1,-.15),min(1,a)),(1,'g',(.70,-.38,.10+.42*h),(0,0,-1),(.35,-1,.15*h),1)),curl=(.1,.1));return q
def wail(T,D):
    q=cry(T,D);a=io(D,.1,.4)(T);p=T*2*math.pi/1.0;u=.5+.5*S(p);v=1-u
    q.update(mag=flo_(),x=0,twist=-.16*a,pitch=-.12*a+.26*a*u,yaw=.12*a,roll=.10*S(p*.5)*a,post=('floor',1,dict(fold=-.10+.30*a*u,legR=(.30,-.70,None),legL=(.42,-.84,None))),hands=((-1.05,-1.1,-2.55+1.0*v*a),(1.05,-1.1,-2.55+1.0*u*a)),at=((0,'g',(-.72,-.30,.10+.60*v*a),(0,0,-1),(-.1,-1,.2*v),1),(1,'g',(.72,-.30,.10+.55*u*a),(0,0,-1),(.1,-1,.2*u),1)),curl=(.7,.7));return q
def pressure(T,D):
    a=io(D,.2,.6)(T);z=e(.6,1.1,T)*(1-e(1.9,2.2,T));r_=e(1.9,2.1,T)*(1-e(D-.4,D-.1,T))
    return dict(bl=(.6,1.5),pitch=.14*a+.04*r_,yaw=.18*a,roll=.05*S(T*2)*a+.06*r_,jaw=.05+.05*z+.32*r_,smile=.75-.7*a-.5*r_,brow=(.2*a+.8*r_,.35*a+.7*r_),tilt=(.7*a,)*2,lu=-.30+.15*a-.55*r_,gz=-.5*a,gx=.35*a,pup=1-.25*r_,ear=.2*a-.4*r_,tail=.3*S(T*2),fx=(sweat_(T,.8*a),),mag=seat_(),post=('chair',1,dict(fold=.05+.06*a)),ex=(ST,('desk',.25,-1.95,0,1.45),('monitor',-.42,-1.95,.12,1.25,1.42),('cuff',1,1+.07*z)),hands=((-.55,-1.15,-2.6),(.62,-1.70,-2.0)),at=((1,'z',(.80,-1.62,1.50),(-.1,.1,1),(-.35,-1,.0),1),(0,)+UPK(0,.72)+(1,)),curl=(.3,.15))
def massage_b(T,D):
    a=io(D,.15,.5)(T);b=S(T*2*math.pi/.7)*a;return dict(bl=(9,),mag=seat_(),roll=.10*S(T*2.2)*a,pitch=-.08*a+.05*b,sq=.012*b,jaw=.05+.10*a+.05*b,smile=.75+.5*a,brow=(.6*a,.45*a),lu=-.30+1.42*a,ll=(-.55+1.75*a,)*2,cu=(.85*a,)*2,puff=.15*a,ear=.3*a+.05*b,tail=.7*S(T*2.4),post=('chair',1,dict(fold=-.06+.03*b,legR=(.24,-.58,-.48),legL=(.16,-.46,-.51))),ex=(ST,),hands=((-.55,-1.1,-2.6),(.55,-1.1,-2.6)),at=((0,)+UPK(0,.72)+(1,),(1,)+UPK(1)+(1,)),curl=(.15,.3))
def massage_a(T,D):
    a=io(D,.15,.5)(T);p=S(T*2*math.pi/.7);return dict(bl=(1.,2.),pitch=.04*a+.04*p*a,roll=.06*S(T*2.2)*a,sq=-.02*a-.015*p*a,jaw=.05+.30*a*talk_(T,5),smile=.75+.3*a,brow=(.4*a,)*2,gz=-.4*a,ear=.06*p,tail=.8*S(T*3),post=('stand',one(a),dict(fold=.02+.03*p*a)),hands=(L(RH,(-.55,-1.62,-1.72+.06*p),a),L(LH,(.55,-1.62,-1.72-.06*p),a)),at=((0,'p',('near',(0,.10,.26+.07*p)),(0,-.35,-1),(.1,-1,-.35),min(1,a)),(1,'p',('near',(0,.10,.26-.07*p)),(0,-.35,-1),(-.1,-1,-.35),min(1,a))),curl=(.35+.3*max(0,p),.35+.3*max(0,-p)))
# ===== 눕기·꿇기
LIEM=dict(lean=1.30,x=1.75,leg=((-.5,0),(-.7,0)),drop=.02,dk=1)
def sleep(T,D):
    p=(T%2.0)/2.0;i=S(p*2*math.pi);up=max(0,i);dn=max(0,-i)
    return dict(bl=(9,),mag=LIEM,breath=2.2*i,pitch=-.05-.05*up,roll=-.16,jaw=.10+.34*up+.05*dn*S(T*40),smile=.28,brow=(.15*up,)*2,lu=1.0,ll=(-.1,)*2,cu=(-.15,)*2,puff=.35*dn,ear=.35+.06*up,tail=.05*i,post=('lie',1,dict(phi=.50,legL=(.06,-.30,-.80),legR=(.10,-.56,-.60))),ex=(('mat',1.1,.1,0,1.),('pillow',),('blanket',.42),('bubble',.55+.75*dn+.25*up)),hands=((-.62,-1.05,-2.3),(.35,-1.15,-2.0)),at=((1,'b',(.10,.62,.10),(0,1,0),(-1,-.1,.1),1),(0,'sb',(.12,-.62,.05),(.3,.2,-1),(.2,-1,.1),1)),curl=(.4,.3))
def sleepfight(T,D):
    """누워서 자는 채로 허공에 주먹질·발길질(1/4 저녁). 눈은 끝까지 감고 있다"""
    a=e(.15,.45,T);q=(T*1.55)%2.0;R=pulse(T,1.30,.15,.45)*a;Lp=pulse(T,1.30,.15,1.10)*a;K=pulse(T,1.30,.17,.75)*a;j=max(R,Lp)
    return dict(bl=(9,),mag=LIEM,breath=1.2*S(T*6),pitch=-.05+.05*j,roll=-.16+.10*(R-Lp),yaw=.10*(R-Lp),jaw=.12+.42*j+.10*a*talk_(T,8),smile=.28-.9*a,brow=(-.75*a,-.65*a),tilt=(-.8*a,)*2,lu=1.0,ll=(-.1,)*2,cu=(-.15,)*2,puff=.25*a,ear=.35-.2*j,tail=.4*S(T*9)*a,fx=(sweat_(T,.7*a),),post=('lie',1,dict(phi=.50+.05*j,legL=(.06,-.30+.34*K,-.80+.30*K),legR=(.10,-.56,-.60))),ex=(('mat',1.1,.1,0,1.),('pillow',)),hands=((-.95-1.55*R,-1.15-.25*R,-1.75+1.05*R),(.40-.30*Lp,-1.35-.95*Lp,-1.85+.75*Lp)),curl=(1.,1.))
def bedphone(T,D):
    u=cyc(T,.9,3.6);k=e(1.1,1.25,u)*(1-e(2.6,2.9,u))*(1-e(D-.6,D-.3,T));sc=S(T*13)*(1-k)
    return dict(bl=(.5,2.4),mag=LIEM,pitch=.14-.06*k,roll=-.14,jaw=.05+.20*k,smile=.55+.45*k,brow=(.1+.8*k,)*2,lu=-.30-.2*k,gz=-.45,ear=.1*k,tail=.2*S(T*3),post=('lie',1,dict(phi=.42,legL=(.06,-.30,-.78),legR=(.10,-.50+.03*S(T*3),-.62))),ex=(('mat',1.1,.1,0,1.),('pillow',),('blanket',.30)),hands=((-.22,-1.62,-1.66),(.26,-1.55,-1.76+.03*sc)),curl=(.6,.45),prop=('phone',0,1),gk=1)
def sebae(T,D):
    k=e(.45,.95,T)*(1-e(D-.75,D-.2,T));b=e(.85,1.25,T)*(1-e(D-1.05,D-.65,T));h=e(.02,.40,T)*(1-e(D-.30,D-.02,T))
    return dict(bl=(9,),mag=dict(leg=((.5*k,.3*k),(.5*k,.3*k)),drop=.02,dk=k,tip=.95*b),pitch=.16*h+.12*b,jaw=.05,smile=.85,brow=(.2*h,)*2,lu=-.30+1.5*max(b,.0),ll=(-.55+1.7*b,)*2,cu=(.8*b,)*2,ear=.3*b,tail=.25*S(T*2),post=('kneel',max(k,1e-3),dict(fold=.10+1.02*b,mv=(0,.10*b))),hands=(L(RH,(-.14,-1.24,-2.0),h),L(LH,(.14,-1.28,-2.05),h)),at=((0,'g',(-.13,-1.02,.09),(0,0,-1),(.55,-1,0),b),(1,'g',(.13,-.96,.17),(0,0,-1),(-.55,-1,0),b)),curl=(.0,.0))
def mopping(T,D):
    p=T*2*math.pi/1.05;s=S(p);c=Cc(p)
    return dict(bl=(.9,2.0),twist=.72,mag=dict(leg=((.5,.3),(.5,.3)),drop=.02,dk=1,tip=.62+.08*s),pitch=-.36+.04*s,yaw=-.42,roll=.07*s,jaw=.10+.08*max(0,s),smile=.28,brow=(.15,.3),tilt=(.5,.5),gz=-.4,ear=.15+.08*c,tail=.9*s,breath=1.0*s,fx=(sweat_(T,.8),),post=('crawl',1,dict(fold=.98+.07*s,mv=(-.35,.55+.06*s))),hands=((-.42+.45*s,-1.5,-2.9),(.75,-1.2,-2.9)),at=((0,'g',(.02+.34*s,-1.05-.12*c,.17),(0,0,-1),(.1,-1,0),1),(1,'g',(.46,-.80,.10),(0,0,-1),(.15,-1,0),1)),curl=(.15,.1),prop=('rag',0,1),gk=1)
# ===== 서서(감정·몸짓)
def stepscold(T,D):
    a=back(.10,.36,T,1.6)*(1-e(D-.4,D-.08,T));m=a*talk_(T,7.6);j=pulse(T,.42,.09,.30)*a
    return dict(twist=-.30*a,yaw=.24*a,roll=-.05*a,pitch=.10*a+.07*j,jaw=.05+.64*m,smile=.75-1.45*a,brow=(-.85*a,-.7*a),tilt=(-1.1*a,)*2,lu=-.30+.1*a,ll=(-.55+.35*a,)*2,ear=.6*a,tail=1.2*S(T*7),fx=(('vein','h',.72,-.86,.62,.9*a,.2),),leg=((-.35*a,0),(.2*a,0)),post=('stand',one(a),dict(fold=.24+.08*j,legR=(.05,-.32,-.90),legL=(.02,.24,-.92),mv=(0,-.10-.10*j))),hands=(L(RH,(-1.30,-1.85,-1.18-.12*j),a),L(LH,(1.10,-.78,-2.22),a)),at=((0,'s',(-.12,-.92-.06*j,-.02-.10*j),(0,0,-1),(.05,-1,-.05),min(1,a)),AK(1,min(1,a))),curl=(.75,.7))
def crosshuff(T,D):
    a=io(D,.12,.45)(T);t_=back(.45,.70,T,1.8)*(1-e(D-.45,D-.1,T));h=pulse(T,1.1,.14,.9)*a;tp=max(0,S(T*13))*a
    return dict(bl=(9,),twist=-.28*a,yaw=.72*t_,pitch=-.16*t_-.06*h,roll=.05*t_,sq=.03*a+.015*h,jaw=.05-.05*a+.05*h,smile=.75-1.4*a,brow=(-.45*a,-.2*a),tilt=(-.8*a,)*2,lu=-.30+.9*t_+.2*a,ll=(-.55+.6*a,)*2,puff=.75*a+.3*h,gx=.2*a,ear=.5*a,tail=1.1*S(T*5)*a,leg=((0,0),(0,.08*tp)),post=('stand',one(a),dict(fold=-.08,legR=(.05,.02,-1.),legL=(.16,-.22,-.96),footL=(-.30*tp,.45))),hands=(L(RH,(-.45,-1.35,-1.95),a),L(LH,(.45,-1.30,-2.12),a)),at=((0,'arm',(.62,.66,.30),(0,1,0),(1,.25,.12),min(1,a)),(1,'arm',(-.55,.50,.54),(0,1,0),(-1,.25,.12),min(1,a))),curl=(.3,.3))
def peek(T,D):
    t=cyc(T,.05,3.1);o=e(.25,.65,t)*(1-e(1.35,1.5,t));o=max(o,e(1.75,2.05,t)*(1-e(2.65,2.95,t)))*(1-e(D-.05,D,T))
    return dict(bl=(1.1,),mag=dict(x=-.55+.75*o,lean=.12*o),twist=.10,yaw=-.10-.10*o,roll=.20*o,pitch=.06*o,hz=-.03,jaw=.05+.05*o,smile=.60-.35*o,brow=(.8*o,.5*o),tilt=(.3*o,)*2,lu=-.30-.25*o,gx=-.10*o,ear=-.2*o,tail=.6*S(T*3),post=('stand',1,dict(mv=(-.45+.55*o,.10),fold=.08*o,lay=.16*o)),ex=(('door',-3.02,-1.75,0,1.),),hands=((-.75,-1.45,-1.35),(1.0,-.7,-2.35)),at=((0,'z',(.30,-1.62,2.75),(-1,0,0),(-.1,-1,.35),1),),curl=(.55,.4))
def eavesdrop(T,D):
    a=io(D,.15,.55)(T);n=pulse(T,1.3,.16,1.2)*a
    return dict(bl=(.9,2.1),mag=dict(lean=-.18*a),twist=.42*a,yaw=.05*a,roll=-.34*a,pitch=.05*a+.07*n,hx=-.06*a,jaw=.05+.14*n,smile=.75-.35*a,brow=(.7*a+.3*n,.35*a),lu=-.30-.3*n,gx=-.30*a+.25*S(T*2.4)*a,ear=-.3*a,tail=.5*S(T*3),post=('stand',one(a),dict(fold=.20,lay=-.20,mv=(-.05,.0),legR=(.10,-.10,-.96),legL=(.10,.22,-.92))),ex=(('door',-2.45,-2.2,1.13,1.),),hands=(L(RH,(-1.05,-1.5,-1.2),a),L(LH,(.35,-1.2,-1.95),a)),at=((0,'z',(-1.93,-1.33,2.75),(-.9,.42,0),(.15,.3,1),min(1,a)),),curl=(.05,.2))
def stroll(T,D):
    w=T*2*math.pi/1.9;c=S(w);C=Cc(w);return dict(bl=(1.,),twist=.62,yaw=-.36+.28*S(w*.5),roll=.05*S(w*.5+1),pitch=-.08,z=.02*abs(c),jaw=.06,smile=.95,brow=(.35,.35),ear=.05*c,tail=.8*c,leg=((-.30*C,.10*max(0,-c)),(.30*C,.10*max(0,c))),post=('stand',1,dict(fold=-.09,lay=.04*c,legR=(.03,-.27*C,-.97+.09*max(0,-c)),legL=(.03,.27*C,-.97+.09*max(0,c)),footR=(-.30*max(0,C),.15),footL=(-.30*max(0,-C),.15))),hands=((-.85,.55,-2.35),(.85,.55,-2.35)),at=((0,'bk',(-.16,.22,.20),(0,-1,0),(1,.1,-.2),1),(1,'bk',(.14,.16,.36),(0,-1,0),(-1,.1,-.2),1)),curl=(.4,.4))
def backcry(T,D):
    a=e(.05,.55,T)*(1-e(D-.62,D-.02,T));h=a*(abs(S(T*8.5))**1.6)*(.55+.45*S(T*2.1+1));s=pulse(T,1.35,.12,.75)*a
    return dict(bl=(9,),twist=2.55*a,yaw=.30*a,pitch=.34*a-.12*s,roll=.10*a,hz=-.05*a+.05*h,sq=-.03*a+.045*h+.03*s,jaw=.05+.3*a,smile=.75-1.7*a,tilt=(1.3*a,)*2,lu=-.30+1.2*a,ll=(-.55+1.2*a,)*2,ear=.9*a+.1*h,tail=.12*S(T*8.5)*a,post=('stand',one(a),dict(fold=.24-.06*h,legR=(.0,.05,-.99),legL=(-.04,-.06,-.98))),hands=(L(RH,(-.60,-1.5,-1.40+.06*h),a),L(LH,(.62,-1.3,-1.60+.06*h),a)),at=((0,'h',('under',-1,.04),(.2,1,0),(.3,-.1,1),min(1,a)),),curl=(.5,.4))
def kneeslap(T,D):
    q=laugh(T,D);a=io(D,.1,.35)(T);p=(T%.96)/.96;c1=math.exp(-((p-.18)/.09)**2);c2=math.exp(-((p-.68)/.10)**2);bd=e(.36,.66,p)*(1-e(.76,1.,p));y=.30*(1-c1)*(1-bd);d=.4*(1-c2)
    q.update(z=0,sq=-.02*a*c2,twist=.12*a,yaw=-.10*a,pitch=-.14*a+.30*bd*a,roll=.09*S(T*6.5)*a,post=('stand',one(a),dict(fold=-.06+.62*bd,legR=(.10,-.14,-.90),legL=(.10,-.02,-.94+.05*bd))),hands=((-.42,-1.45,-1.75),(.42,-1.45,-1.75)),at=((0,'s',(.34-y,-.62,-.42),(1,0,0),(.05,-1,.45),one(a)*(1-bd)),(1,'s',(y-.34,-.62,-.42),(-1,0,0),(-.05,-1,.45),one(a)*(1-bd)),(0,'k',(0,.78,(-.05,-1.05-d,.10)),(0,1,-.2),(.2,-.2,-1),one(a)*bd),(1,'k',(1,.70,(.1,-1.05-d,.35)),(0,1,-.2),(-.4,-.2,-1),one(a)*bd)),curl=(.05,.05));return q
def akimbo(T,D):
    a=back(.12,.42,T,1.5)*(1-e(D-.45,D-.1,T));t_=max(0,S(T*11))*a;r=pulse(T,1.3,.2,1.2)*a
    return dict(bl=(9,),twist=.20*a,yaw=-.24*a,pitch=.13*a,roll=.10*a+.06*r,hz=.02*a,jaw=.05-.05*a,smile=.75-1.35*a,brow=(-.75*a,-.35*a+.6*r),tilt=(-1.1*a,)*2,lu=-.30+.50*a,ll=(-.55+.8*a,)*2,puff=.25*a,ear=.55*a,tail=1.1*S(T*5)*a,leg=((0,0),(0,.08*t_)),post=('stand',one(a),dict(lay=.05,legR=(.18,.04,-.99),legL=(.26,-.20,-.96),footL=(-.32*t_,.5))),hands=(L(RH,(-1.20,-.45,-2.30),a),L(LH,(1.20,-.45,-2.30),a)),at=(AK(0,min(1,a)),AK(1,min(1,a))),curl=(.25,.25))
def count(T,D):
    a=io(D,.12,.45)(T);u=cyc(T,.30,3.1);p=(u-.35)/.62;i=int(max(0,min(3,p)));f=max(0,min(1,p-i));on=0<p<4;tp=S(math.pi*min(1,f*1.25))**2*a*on;x=(i+e(0,.35,f))*.055*(1-e(2.9,3.25,u))
    return dict(bl=(.55,1.9),twist=-.10*a,pitch=.17*a+.07*tp,roll=.09*a-.05*i*a,yaw=.12*a,jaw=.05+.40*a*S(math.pi*f)**2*on,smile=.75-.1*a,brow=(.25*a+.35*tp,.45*a),gz=-.45*a,gx=.10*a,ear=.12*tp,tail=.6*S(T*4),hands=(L(RH,(-.10+x,-1.66,-1.62+.10*(1-tp)),a),L(LH,(.40,-1.45,-1.92),a)),at=((1,'s',(-.30,-.68,-.48),(-.15,.25,1),(-.85,-.35,.35),min(1,a)),(0,'s',(.50+x*2,-.76,-.22-.10*tp),(.1,.1,-1),(.75,-.35,-.35),min(1,a),1)),curl=(.35,.0))
# ===== 관상(얼굴 짚기). 손끝을 눈꼬리·이마·입술·콧방울·귓불에 댄다
def _face(T,D,part,sd,h,f,**k):
    a=io(D,.15,.5)(T);r=S(T*2*math.pi/.62)*a*e(.5,.7,T);t_=pulse(T,1.2,.14,1.0)*a;m=a*talk_(T,5.6);i=0 if sd<0 else 1;H=[(-.45,-1.10,-2.22),(.45,-1.10,-2.22)];H[i]=(sd*abs(h[0]),)+h[1:]
    return dict(bl=(9,),twist=.10*sd*a,yaw=-.10*sd*a+.05*S(T*2)*a,roll=k.get('roll',.08)*sd*a,pitch=k.get('pitch',0)*a+.03*t_,jaw=.05+k.get('jaw',.34)*m,smile=.75-.05*m+.15*a,brow=(k.get('brow',.45)*a+.2*t_,)*2,gx=.35*sd*a*k.get('g',1),gz=k.get('gz',0)*a,ear=.05*r,tail=.7*S(T*3),hands=(L(RH,H[0],a),L(LH,H[1],a)),at=((i,'h',(part,sd,.05+.03*(1-max(0,r))),(-.25*sd,1,0),(-sd*f[0],f[1],f[2]),min(1,a),1),),curl=(.12,.3) if sd<0 else (.3,.12))
def eyepoint(T,D): return _face(T,D,'eye',-1,(-.62,-1.72,-1.02),(.62,-.15,.75),roll=.12,brow=.55)
def browpoint(T,D): return _face(T,D,(-.02+.16*S(T*2.6),.50),1,(.30,-1.85,-.55),(.75,-.15,.65),roll=-.06,pitch=-.06,gz=.45,brow=.75,g=.2)
def lippoint(T,D): return _face(T,D,'lip',-1,(-.32,-1.85,-1.45),(.55,-.25,.85),roll=-.08,pitch=-.05,jaw=.16,brow=.3,gz=-.3)
def nosepoint(T,D): return _face(T,D,'nose',1,(.26,-1.90,-1.25),(.60,-.45,.75),roll=.10,pitch=-.08,jaw=.26,brow=.5,gz=-.35,g=.6)
def earpoint(T,D):
    q=_face(T,D,'ear',-1,(-1.05,-1.10,-1.10),(.15,.2,1),roll=.16,brow=.5,g=1.2);q['ear']=.25*S(T*7)*e(.5,.7,T)*(1-e(D-.5,D-.2,T));return q
def mirror(T,D):
    a=io(D,.15,.5)(T);u=cyc(T,.9,3.);s=e(1.2,1.5,u)*(1-e(2.6,2.9,u))*(1-e(D-.6,D-.3,T));r=S(T*2*math.pi/.9)*a
    return dict(bl=(.9,2.6),twist=-.16*a,yaw=.20*a+.30*s*S(T*3)-.08*s,pitch=.05*a-.10*s,roll=-.10*a+.16*s,jaw=.05+.10*s,smile=.75-.35*a+.6*s,brow=(.55*a,.25*a+.4*s),gx=.35*a,gz=-.12*a,puff=.25*s,ear=.08*r,tail=.6*S(T*2.6),hands=(L(RH,(-.72,-1.55,-1.40),a),L(LH,(.62,-1.75,-1.62),a)),at=((1,'s',(.20,-.82,-.10),None,None,min(1,a)),(0,'h',((-.60+.04*r,-.34+.12*r),1,.05),(.35,1,0),(.35,-.1,1),min(1,a),1)),pg=((.75,.75,0),(.75,-.75,.1)),pe=(.12,-.10,.55),curl=(.1,.75),prop=('mirror',1,1),gk=min(1,a))
def lens(T,D):
    a=io(D,.15,.5)(T);sw=S(T*2.1)*a;u=cyc(T,.9,2.8);z=e(1.2,1.5,u)*(1-e(2.4,2.7,u))*(1-e(D-.6,D-.3,T));return dict(bl=(9,),twist=.14*a,yaw=-.06*a+.10*sw,pitch=.12*a,roll=.10*a,hz=-.03*a,hx=-.05*a,jaw=.05+.26*z,smile=.75-.45*a,brow=(.9*a,-.35*a),tilt=(0,-.5*a),lu=(-.30-.55*a,-.30+.75*a),ll=(-.55-.2*a,-.55+.8*a),gx=-.15*a+.2*sw,ear=.1*sw,tail=.6*S(T*3),post=('stand',one(a),dict(fold=.18+.08*z,legR=(.05,-.20,-.95),legL=(.05,.14,-.97))),hands=(L(RH,(-.52,-1.85,-1.52),a),L(LH,(.95,-.75,-2.25),a)),at=((0,'h',((-.40+.10*sw,-.62),1,.75-.10*z),None,None,min(1,a)),AK(1,min(1,a))),pe=(.30,.06,0),curl=(.75,.3),prop=('lens',0,1.12),gk=min(1,a))
# ===== 생활·건강
def serve(T,D):
    a=io(D,.05,.35)(T);p=e(.75,1.2,T)*(1-e(D-.7,D-.25,T));A=min(1,a);return dict(bl=(.6,2.3),twist=.22*(1-p)*a-.10*p,pitch=.05*a+.02*p,roll=.10*p,yaw=-.12*a*(1-p)+.08*p,jaw=.05+.45*p*talk_(T,5.8),smile=.75+.4*a,brow=(.35*a+.35*p,)*2,ear=.06*S(T*4),tail=.9*S(T*3.2),post=('stand',one(a),dict(fold=-.06+.32*p,mv=(0,-.05*p),legR=(.05,-.28*p,-.99+.05*p),legL=(.04,.14*p,-.98))),hands=(L(RH,(-.80,-1.45,-2.0+.1*p),a),L(LH,(.80,-1.45,-2.0+.1*p),a)),at=((0,'s',(.02,-.62-.18*p,-.42-.02*p),None,None,A),(1,'s',(-.02,-.62-.18*p,-.42-.02*p),None,None,A)),curl=(.3,.3),prop=('table',0,.92),gk=A)
def vacuum(T,D):
    p=T*2*math.pi/1.3;s=S(p);c=Cc(p);return dict(bl=(.9,),twist=.52,yaw=-.36+.08*s,pitch=.10,roll=.07*s,jaw=.06+.08*max(0,s),smile=.80,brow=(.2+.15*s,)*2,gz=-.3,ear=.10*c,tail=.9*s,leg=((-.2*max(0,s),0),(.2*max(0,s),0)),post=('stand',1,dict(fold=.20+.12*s,mv=(0,-.10*s),legR=(.06,-.20+.10*s,-.93),legL=(.06,.20+.10*s,-.92))),hands=((-.90,-1.35-.35*s,-1.85),(1.10,-.72,-2.25)),at=((0,'s',(-.10,-.52-.22*s,-.42),None,None,1),AK(1,1)),gp=(-.80,-1.30-.38*s,0),curl=(.8,.3),prop=('vacuum',0,1),gk=1)
def hike(T,D):
    w=T*2*math.pi/1.5;c=S(w);C=Cc(w);return dict(bl=(1.,),twist=.66,yaw=-.40+.06*c,pitch=-.02+.05*abs(c),roll=.06*c,z=.05*abs(c),breath=1.4*S(w*2),jaw=.16+.14*abs(c),smile=.28,brow=(.35,.35),tilt=(.35,.35),ear=.12*abs(c),tail=.7*c,fx=(sweat_(T,.9),),leg=((-.38*C,.24*max(0,-c)),(.38*C,.24*max(0,c))),post=('stand',1,dict(fold=.20+.04*abs(c),lay=.04*c,legR=(.05,-.34*C,-.93+.15*max(0,-c)),legL=(.05,.34*C,-.93+.15*max(0,c)),footR=(-.28*C,.1),footL=(.28*C,.1))),hands=((-1.05,-1.25+.35*C,-1.85),(1.10,-.70-.55*C,-2.15)),at=((0,'s',(-.12,-.52+.16*C,-.30+.05*c),None,None,1),),gp=(-.85,-.55+.42*C,.10*max(0,-c)),curl=(.8,.5),prop=('stick',0,1),gk=1)
def stairs(T,D):
    # 한 걸음(.9초)=뒷발 들기 → 앞 단에 디디고 몸 끌어올리기. 몸은 제자리, 계단이 뒤·아래로 흐른다. h 단 높이, s 단 깊이(다리 길이 배수)
    P=1.8;p=(T%P)/P;hs=p<.5;u=(p*2)%1;lf=e(0,.48,u);ps=e(.46,.98,u);push=S(math.pi*ps);h,s,m=.24,.38,-.04;bu=.14*S(math.pi*lf);A=(.05,m+s-2*s*lf+s*ps,-1.0+2*h*lf+bu-.22*ps+.0*h);B=(.05,m+s*ps,-1.0+h-h*ps);A=A[:2]+(-1.0+2*h*lf+bu-h*ps,)
    r_,l_=(A,B) if hs else (B,A);t=1 if hs else -1;lg=(-.5*lf*(1-ps),.3*lf*(1-ps));z=(0,0);kn=lf*(1-ps*.6);lift=min(2*h*lf+bu-h*ps,h-h*ps)
    return dict(bl=(9,),twist=1.25,yaw=-.78,pitch=.10-.16*push,roll=.07*t*lf,sq=-.02*push,breath=1.6*push,jaw=.10+.34*push,smile=.05-.5*push,brow=(.1,.1),tilt=(.9,.9),lu=-.10+.55*push,ll=(-.55+.6*push,)*2,puff=.3*(1-push),ear=.5,tail=.2*t,fx=(sweat_(T,.9),),leg=(lg,z) if hs else (z,lg),post=('stand',1,dict(fold=.34+.10*push,lay=.05*t*push,legR=r_,legL=l_,lift=max(0,lift))),ex=tuple(('step',m+s-s*n+s*ps-.10,h*(n-ps),1.-.014*n) for n in range(5)),hands=((-.60,-1.15,-2.7),(.95,-.9,-2.3)),at=((0,)+UPK(0,.86)+(kn if hs else 0,),(1,)+UPK(1,.86)+(0 if hs else kn,)),curl=(.2,.2))
def pant(T,D):
    a=io(D,.12,.45)(T);b=S(T*2*math.pi/.62);t=cyc(T,.6,2.5);u=e(.99,1.19,t)*(1-e(1.54,1.79,t));A=min(1,a)
    return dict(bl=(9,),pitch=(-.10-.16*u+.05*b)*a,roll=.07*S(T*1.7)*a,yaw=.10*S(T*1.3)*a,sq=.018*b*a,breath=2.2*b*a,jaw=.05+(.34+.14*b)*a,smile=.75-.85*a,brow=(.25*a+.1*b*a,)*2,tilt=(.95*a,)*2,lu=-.30+(.45+.12*b)*a,ll=(-.55+.4*a,)*2,puff=.15*a,ear=.5*a+.08*b*a,tail=.2*S(T*4),fx=(sweat_(T,a),),post=('stand',one(a),dict(fold=.55-.07*b,legR=(.12,-.10,-.90),legL=(.20,.06,-.91),mv=(0,.10))),hands=(L(RH,(-.42,-1.05,-2.95),a),L(LH,(.30,-1.05,-2.95),a)),at=((0,'k',(0,.88,(0,-.95,.55)),(0,.8,-.6),(.25,-.6,-.8),A),(1,'k',(1,.80,(0,-.95,.65)),(0,.8,-.6),(-.45,-.6,-.8),A)),curl=(.2,.2))
def wipe(T,D):
    a=io(D,.12,.45)(T);r=S(T*2*math.pi/.75)*a;t=cyc(T,1.,2.7);o=e(1.72,1.98,t)*(1-e(2.25,2.52,t))*(1-e(D-.35,D-.08,T));A=min(1,a)
    return dict(bl=(9,),pitch=.20*a-.12*o,roll=.12*a+.04*r,yaw=.12*a+.04*r,sq=-.02*a-.02*o,breath=1.2*S(T*5)*a,jaw=.05+.14*a+.20*o,smile=.75-.8*a+.2*o,brow=(.35*a,)*2,tilt=(.9*a,)*2,lu=-.30+.45*a+.4*o,ll=(-.55+.3*a,)*2,gx=.25*a,ear=.3*a,tail=.3*S(T*2),fx=(sweat_(T,a),),post=('stand',one(a),dict(fold=.05,lay=-.05,legL=(.16,-.12,-.98))),hands=(L(RH,(-.35,-1.85,-.62),a),L(LH,(1.0,-.75,-2.25),a)),at=((0,'h',((-.14+.30*r,.50-.10*abs(r)),1,.29),None,None,A),AK(1,A)),pg=((.25,1,0),(.85,-.1,.6)),curl=(.35,.3),prop=('towel',0,1.0),gk=A)
def pill(T,D):
    a=io(D,.1,.4)(T);p=e(.55,.78,T)*(1-e(1.0,1.2,T));g=e(1.35,1.65,T)*(1-e(2.15,2.4,T));y=e(2.4,2.55,T)*(1-e(D-.35,D-.1,T));A=min(1,a)
    return dict(bl=(9,),pitch=.06*a-.22*p-.20*g+.05*y,roll=-.05*a+.08*y,yaw=.05*a,sq=.02*g,jaw=.05+.45*p+.14*g,smile=.75-.5*a-.3*y,brow=(.2*a+.4*p-.3*y,)*2,tilt=(.5*y,)*2,lu=-.30+.6*p+1.1*g+1.0*y,ll=(-.55+.3*p+.5*g+1.1*y,)*2,puff=.5*e(1.15,1.3,T)*(1-e(2.1,2.3,T)),ear=.2*g,tail=.5*S(T*2.5),post=('stand',one(a),dict(fold=.02-.14*max(p,g))),ex=(('pill',0),) if T<.80 else (),hands=(L(RH,L((-.42,-1.42,-1.95),(-.16,-1.92,-1.32),p),a),L(LH,L((.62,-1.35,-1.98),(.18,-1.85,-1.36),g),a)),at=((0,'s',(.08,-.62,-.32),(0,.1,1),(.3,-1,0),A*(1-p)),(0,'h',('mouth',1,.22),(.1,1,.15),(.35,-.2,.8),A*p),(1,'s',(-.02,-.62,-.36),None,None,A*(1-g)),(1,'h',((.10,-.84),1,.30),None,None,A*g)),pe=(.95*g,0,0),curl=(.25,.6),prop=('water',1,1),gk=A)
def photo(T,D):
    a=io(D,.12,.45)(T);sh=pulse(T,1.0,.06,1.15)*a*(T<D-.5);s=S(T*1.6)*a;return dict(bl=(9,),twist=.10*s,yaw=.05*s,pitch=.08*a,roll=.12*a+.05*s,sq=-.05*a+.02*sh,hz=-.04*a,jaw=.05+.10*a+.25*sh,smile=.75+.35*a,brow=(-.1*a,.75*a),lu=(-.30+1.42*a,-.30-.1*a),ll=(-.55+1.75*a,-.55),cu=(.6*a,0),ear=.10*s,tail=.9*S(T*3.5),post=('stand',one(a),dict(fold=.26,mv=(0,.16),legR=(.12,-.34,-.86),legL=(.12,.12,-.92))),hands=(L(RH,(-.22,-1.75,-1.30),a),L(LH,(.26,-1.72,-1.34+.05*sh),a)),curl=(.55,.45),prop=('phone',0,1),gk=min(1,a))
def trot(T,D):
    w=T*2*math.pi/1.2;c=S(w);b=abs(c);x=e(-.2,.2,S(w*.5));return dict(bl=(9,),z=.05*b,mag=dict(lean=.07*c),twist=.26*c,yaw=-.14*c,roll=.12*Cc(w),pitch=-.10+.05*b,sq=-.03+.04*b,jaw=.10+.50*talk_(T,5.2),smile=1.05,brow=(.65,.75),lu=-.30+1.42*x,ll=(-.55+1.75*x,)*2,cu=(.8*x,)*2,puff=.15,ear=.18*c,tail=1.2*c,leg=((0,.16*max(0,c)),(0,.16*max(0,-c))),post=('stand',1,dict(lay=.10*c,mv=(.10*c,0),legR=(.12,-.06,-.95+.12*max(0,c)),legL=(.16,-.10,-.95+.12*max(0,-c)),footR=(.35*max(0,c),.3),footL=(.35*max(0,-c),.3))),hands=((-.26,-1.72,-1.52),(1.72,-1.0,-.95+.42*c)),at=((0,'h',((-.12,-.74),1,.42),None,None,1),(1,'s',(.52+.10*c,-.42,.30+.30*c),(0,-.6,.9),(.6,-.5,.5),1)),pg=((.6,.7,0),(.6,-.6,.35)),pe=(-.55,.15,0),curl=(.75,.0),prop=('mic',0,1),gk=1)
def busdance(T,D):
    w=T*2*math.pi/.92;c=S(w);b=abs(c);p,n=max(0,c),max(0,-c);return dict(bl=(9,),z=.07*b,mag=dict(lean=-.06*c),twist=-.30*c,yaw=.16*c,roll=-.16*c,pitch=.06*b-.08,sq=-.05+.07*b,jaw=.22+.20*b,smile=1.2,brow=(.75,.75),lu=1.12,ll=(1.2,)*2,cu=(.95,)*2,puff=.25,ear=.22*c,tail=1.35*c,leg=((-.12*p,.24*p),(-.12*n,.24*n)),post=('stand',1,dict(lay=-.09*c,mv=(-.14*c,0),fold=.05,legR=(.18,-.16*p,-.92+.22*p),legL=(.18,-.16*n,-.92+.22*n))),hands=((-1.45,-1.0,-1.3+.95*c),(1.45,-1.0,-1.3-.95*c)),at=((0,'s',(-.34,-.52,.02+.58*c),(0,-1,.2),(-.2,-.3,1),1),(1,'s',(.34,-.52,.02-.58*c),(0,-1,.2),(.2,-.3,1),1)),curl=(.45,.45))
# ===== 둘이 (이름_a 하는 쪽 / 이름_b 받는 쪽. 같은 샷에 넣으면 손이 상대 몸을 찾아간다. a 는 화면 왼쪽)
def hug_a(T,D):
    a=io(D,.15,.55)(T);w=S(T*2*math.pi/1.6)*a;A=min(1,a);return dict(bl=(.9,2.2),yaw=.10*a,roll=.12*a+.05*w,pitch=-.04*a,jaw=.05+.42*a*talk_(T),smile=.75+.45*a,brow=(.6*a,)*2,ear=.08*w,tail=.9*S(T*4),post=('stand',one(a),dict(lay=.06+.05*w,mv=(.05*w,0))),hands=(L(RH,(-1.10,-.80,-2.22),a),L(LH,(1.62,-.62,-1.15),a)),at=((1,'p',('far',(.05,.16,.24)),(0,-.6,-.8),(.75,-.35,-.45),A),AK(0,A)),curl=(.3,.15))
def hug_b(T,D):
    a=io(D,.25,.65)(T);w=S(T*2*math.pi/1.6)*a;return dict(bl=(9,),yaw=-.10*a,roll=-.14*a+.05*w,pitch=-.02*a,jaw=.05+.18*a+.12*a*abs(S(T*7)),smile=.75+.5*a,brow=(.5*a,.6*a),lu=-.30+1.42*a,ll=(-.55+1.75*a,)*2,cu=(.85*a,)*2,ear=.08*w,tail=.9*S(T*4+1),post=('stand',one(a),dict(lay=-.02+.05*w,mv=(.05*w,0))),hands=(L(RH,(-.42,-1.12,-2.2),a),L(LH,(.60,-1.15,-2.05),a)),curl=(.15,.2))
def comfort_a(T,D):
    a=io(D,.15,.5)(T);p=pulse(T,.55,.12,.2)*a;A=min(1,a);return dict(bl=(1.,2.3),twist=.22*a,yaw=.16*a,roll=.13*a,pitch=.08*a+.03*p,jaw=.05+.34*a*talk_(T,5),smile=.75-.45*a,brow=(.45*a,)*2,tilt=(.8*a,)*2,gx=.4*a,ear=.3*a,tail=.5*S(T*2.6),post=('stand',one(a),dict(fold=.12,lay=.05)),hands=(L(RH,(-.35,-1.25,-2.1),a),L(LH,(1.65,-.55,-1.55),a)),at=((1,'p',('back',(0,.10+.30*(1-p),0)),(0,-1,0),(.75,-.35,.35),A),),curl=(.2,.05))
def comfort_b(T,D):
    q=cry(T,D);a=io(D,.1,.45)(T);p=pulse(T,.55,.12,.24)*a;q.update(twist=-.12*a,yaw=-.05*a,pitch=.26*a+.06*p,sq=-.05*a+.02*p,post=('stand',one(a),dict(fold=.24+.05*p,legL=(.02,-.05,-.97))),hands=(L(RH,(-.62,-1.55,-1.35),a),L(LH,(.35,-1.25,-1.95),a)),at=((0,'h',('under',-1,.06),(.2,1,0),(.45,-.1,.9),min(1,a)),),curl=(.45,.35));return q
def _tug(T,D,sd):
    a=back(.12 if sd>0 else .18,.40 if sd>0 else .46,T,1.5)*(1-e(D-.35,D-.05,T));s=S(T*2*math.pi/.7);A=min(1,a);j=.02*S(T*(37 if sd>0 else 39))*a;an=1. if sd>0 else .6;near,far=(.08,-.38,-.86),(.10,.26,-.92)
    return a,s,dict(side=sd,bl=(9,),x=j,yaw=.34*sd*a,twist=.42*sd*a,roll=-.09*sd*a,pitch=.05*sd*a,jaw=.05+.50*a*talk_(T+(.7 if sd<0 else 0),7),smile=.75-1.35*a,brow=(-.8*an*a,)*2,tilt=(-1.*an*a,)*2,lu=-.30+.15*a,ll=(-.55+.4*a,)*2,puff=.2*a,ear=.5*a,tail=1.2*S(T*8+sd),post=('stand',one(a),dict(fold=-.12-.10*s*sd,mv=(0,.10+.10*s*sd),legR=near if sd>0 else far,legL=far if sd>0 else near)),at=((1 if sd>0 else 0,'m',((-.10 if sd>0 else .30)-.16*s,.02,0),(0,.1,-1),(.95*sd,-.35,0),A),))
def tug_a(T,D):
    a,s,q=_tug(T,D,1);q.update(hands=(L(RH,(-1.30,-.9,-1.9),a),L(LH,(.95,-1.5,-1.9),a)),pg=((0,.1,1),(-1,-.25,0)),pe=(-1.57,0,-1.45),curl=(.8,.8),prop=('remote',1,1.15),gk=min(1,a));return q
def tug_b(T,D):
    a,s,q=_tug(T,D,-1);q.update(hands=(L(RH,(-.95,-1.5,-1.9),a),L(LH,(1.30,-.9,-1.9),a)),curl=(.8,.8));return q
def give_a(T,D):
    a=io(D,.10,.40)(T);g=e(.45,.85,T)*(1-e(1.30,1.65,T));b=e(1.35,1.6,T)*(1-e(D-.4,D-.05,T));has=T<1.12;A=min(1,a);q=dict(side=1,bl=(9,),twist=.30*a,yaw=.24*a,pitch=.10*g+.05*b+.045*S((T-1.6)*5.)*b,roll=.08*a+.06*b+.04*S(T*2.1)*b,jaw=.05+.40*a*talk_(T,5.4),smile=.75+.35*a,brow=(.5*a,)*2,ear=.1*g,tail=.8*S(T*3.4),post=('stand',one(a),dict(fold=.05+.16*g,mv=(.0,-.08*g),legR=(.04,.12*g,-.98),legL=(.05,-.22*g,-.97))),hands=(L(RH,(-.40,-1.15,-2.1),a),L(LH,(.62,-1.45,-1.85),a)),at=((1,'s',(-.05,-.60,-.38),None,None,A*(1-g)),(1,'m',(-.10,0,0),None,None,A*g)),pg=((0,.1,1),(-.95,-.45,0)),pe=(-1.35,0,-1.25),curl=(.25,.5 if has else .1))
    if has: q.update(prop=('envelope',1,1),gk=A)
    return q
def give_b(T,D):
    r=e(.50,.90,T);bk=e(1.30,1.70,T);z=1-e(D-.35,D-.05,T);a=r*(1-bk);h=e(1.25,1.6,T)*z;has=1.12<=T<D-.08;u=min(1,a+h);q=dict(side=-1,bl=(9,),twist=-.28*r*z,yaw=-.22*r*z,pitch=.10*a+.12*h+.04*S(T*4.2)*h,roll=-.10*h+.06*S(T*2.6)*h,sq=.03*h*abs(S(T*8)),jaw=.05+.20*a+.35*h,smile=.75+.5*u,brow=(.9*u,)*2,lu=-.30-.4*a*(1-h)+1.42*h,ll=(-.55+1.75*h,)*2,cu=(.85*h,)*2,pup=1+.1*a,puff=.2*h,ear=.2*h,tail=1.3*S(T*3),post=('stand',one(u),dict(fold=.14*a+.05*h)),hands=(L(RH,(-.62,-1.45,-1.85),u),L(LH,(.35,-1.40,-1.85),u)),at=((0,'m',(.38,0,0),None,None,a),(0,'s',(.10,-.68,-.52),None,None,h)),pg=((0,.1*Cc(.9*h)-S(.9*h),Cc(.9*h)),(-.95,-.45*Cc(.9*h),-.45*S(.9*h))),pe=(-1.35+.9*h,0,-1.25*(1-h)),curl=(.02+.48*(1-h) if has else .1,.15))
    if has: q.update(prop=('envelope',0,1),gk=one(u))
    return q
# ===== 2026-12-30 우는 전화 편(처음부터 끝까지 이어 도는 동작이라 LOOP3)
CALLH=(-.96,-1.18,-.92)
def phoneshock(T,D):
    t=S(T*31)*.012+S(T*23+1)*.010;b=S(T*2.6);return dict(bl=(9,),lean=-.03,twist=.04*b,yaw=.05*b+t,roll=-.10+t,pitch=-.05+.02*S(T*5.2),hz=.02,jaw=.29+.07*S(T*3.1),smile=-1.0,brow=(.95+.05*b,)*2,tilt=(.75,)*2,lu=-.62,ll=(-.62,)*2,pup=.80,ear=-.35+.08*S(T*9),tail=0,breath=1.2*S(T*5.2),fx=(sweat_(T,.8),),hands=(CALLH,(.46,-1.30+.01*S(T*27),-1.62+.02*S(T*29))),curl=(.7,.35),prop=('call',0,1),gk=1)
def phoneturn(T,D):
    k=e(.15,.55,T);t=S(T*27)*.010;return dict(bl=(9,),twist=.16*k,yaw=.42*k+t,roll=-.08+.04*S(T*2),pitch=-.04*k,hz=.02*k,jaw=.10+.18*k,smile=.1-1.*k,brow=(.5+.5*k,)*2,tilt=(.45,)*2,lu=-.40-.25*k,ll=(-.6,)*2,gx=.45*k,ear=-.2*k,breath=1.*S(T*4.6),hands=(CALLH,(.55,-1.10,-2.25+.02*S(T*25))),curl=(.7,.30),prop=('call',0,1),gk=1)
def phonesly(T,D):
    m=talk_(T);n=S(T*3.1);return dict(bl=(1.9,),lean=.03*n,twist=-.06,roll=-.12+.03*n,yaw=.10+.05*S(T*1.7),pitch=.03+.03*S(T*6.2),jaw=.05+.42*m,smile=.95,brow=(.85+.1*n,.10),gx=-.12,ear=.10*n,tail=.8*S(T*3),hands=(CALLH,(1.02,-1.22,-1.72+.12*S(T*4.1))),curl=(.7,.08),prop=('call',0,1),gk=1)
def bankbookshake(T,D):
    t=.022*S(T*34)+.016*S(T*26+1);b=S(T*2.4);return dict(bl=(1.4,),pitch=.20+.02*b,roll=.05*b+t*.4,yaw=.05*b,hz=-.03,jaw=.12+.05*abs(S(T*6)),smile=-1.25,brow=(.75,)*2,tilt=(.95,)*2,lu=-.38,ll=(-.5,)*2,gz=-.45,ear=.25,breath=1.4*S(T*5.4),fx=(sweat_(T,.7),),hands=((-.42+t,-1.50,-2.02+t),(.42+t,-1.50,-2.02-t)),curl=(.35,.35),prop=('passbook',0,.85),gk=1)
def peelpear(T,D):
    w=S(T*4.2);b=S(T*2.1);return dict(bl=(1.6,),pitch=.20,roll=.09*b,yaw=.06*b,jaw=.05+.04*max(0,b),smile=.95,brow=(.45,.45),lu=-.45,gz=-.20,ear=.10*b,tail=.7*S(T*4.2),post=('chair',1,dict(fold=.05,legL=(.12,-.60,-.48),legR=(.12,-.60,-.48))),ex=(ST,),hands=((-.40+.03*w,-1.35,-2.02+.03*w),(.40+.01*w,-1.35,-2.02)),curl=(.55,.45),prop=('pear',0,.95),gk=1)
def pearserve(T,D):
    m=talk_(T,5.6);b=S(T*2.8);return dict(bl=(1.2,),twist=-.08,pitch=.02+.03*b,roll=.09*b,yaw=-.10,jaw=.05+.46*m,smile=1.0,brow=(.55,.55),ear=.10*b,tail=1.0*S(T*4.4),post=('stand',1,dict(fold=.05)),hands=((-.62,-1.45,-2.02+.02*b),(.62,-1.45,-2.02+.02*b)),curl=(.3,.3),prop=('pearplate',0,.92),gk=1)
def pearshock(T,D):
    k=e(.1,.35,T);t=S(T*29)*.010*k;return dict(bl=(2.6,),lean=-.05*k,twist=-.06,pitch=-.07*k,yaw=-.12+t,roll=t,hz=.03*k,jaw=.05+.34*k,smile=.3-1.4*k,brow=(.95*k,)*2,tilt=(.3*k,)*2,lu=-.30-.32*k,ll=(-.62,)*2,pup=1-.2*k,ear=.25*k,sq=.04*k,post=('stand',1,dict(fold=-.03*k)),hands=((-.62,-1.45,-2.02+t),(.62,-1.45,-2.02-t)),curl=(.3,.3),prop=('pearplate',0,.92),gk=1)
# ===== 2026-12-31 택시 편(이어 도는 동작)
WHEEL=((-.62,-1.62,-2.02),(.62,-1.62,-2.02))
def gossip(T,D):
    m=talk_(T);b=S(T*3.3);u=S(T*5.1);return dict(bl=(1.7,),lean=.04*b,twist=.10*S(T*1.6),roll=-.12+.05*b,yaw=.10+.10*S(T*1.6),pitch=.03+.05*u,jaw=.05+.50*m,smile=.35,brow=(.75+.25*b,.25),gx=.25*S(T*1.6),ear=.1*b,tail=.7*S(T*4),hands=(CALLH,(1.02+.12*b,-1.20,-1.60+.24*u)),curl=(.7,.12),prop=('call',0,1),gk=1)
def drivetense(T,D):
    k=e(.3,1.6,T);t=S(T*30)*.012*k;return dict(bl=(1.2,),lean=.03*k,yaw=.02*S(T*1.3),pitch=.04*k,roll=t,hz=-.03*k,jaw=.05+.03*k*abs(S(T*7)),smile=.45-1.5*k,brow=(-.35*k,)*2,tilt=(-.55*k,)*2,lu=-.38,ll=(-.4,)*2,gx=.10*S(T*1.1),ear=-.25*k+.05*S(T*8)*k,breath=1.2*S(T*3.4)*k,hands=((WHEEL[0][0]+t,)+WHEEL[0][1:],(WHEEL[1][0]+t,)+WHEEL[1][1:]),curl=(.75+.25*k,)*2)
def mirrorpeek(T,D):
    k=e(.35,.6,T%3.)*(1-e(2.3,2.6,T%3.));return dict(bl=(.2,2.7),yaw=.20*k,pitch=-.10*k,roll=-.03*k,jaw=.05,smile=.2-.9*k,brow=(-.2*k,.75*k),lu=-.42,ll=(-.5,)*2,gx=.55*k,gz=.45*k,ear=.25*k,hands=WHEEL,curl=(.85,.85))
def capoff(T,D):
    a=e(.15,.95,T);b=S(T*2.2)*a;m=talk_(T,5.)*e(2.5,2.7,T);return dict(bl=(1.25,),twist=.18*a,yaw=.10*a+.02*b,pitch=.10*a*(1-e(1.2,1.6,T)),roll=.05*a,jaw=.05+.36*m,smile=.35,brow=(.35*a,.10),lu=-.36,gx=0,ear=.06*b,hands=((-.62+.30*a,-1.05-.60*a,.55-2.95*a),(.55,-1.35,-2.40)),curl=(.65,.4),prop=('dcap',0,1.),gk=1)
def deadpan(T,D):
    m=talk_(T,5.2);b=S(T*2.);return dict(bl=(2.2,),yaw=.05*b,pitch=.03*S(T*4.6),roll=.05*b,jaw=.05+.40*m,smile=.55,brow=(.10,.65),lu=-.36,gx=.12*b,ear=.05*b,hands=WHEEL,curl=(.8,.8))
def caughtphone(T,D):
    t=S(T*31)*.012;return dict(bl=(9,),lean=-.05,yaw=.04*S(T*2)+t,roll=-.08+t,pitch=-.06,hz=.04,jaw=.34+.03*S(T*9),smile=-1.0,brow=(1.,1.),tilt=(.6,)*2,lu=-.64,ll=(-.62,)*2,pup=.78,ear=-.3,breath=1.3*S(T*5),fx=(sweat_(T,.8),),hands=(CALLH,(.55,-1.25,-1.85+.02*S(T*27))),curl=(.7,.3),prop=('call',0,1),gk=1)
NEW3=dict(sleepfight=(3.0,'자면서 주먹·발길질'),gossip=(3.0,'앉아서 전화로 흉보기'),drivetense=(3.0,'운전대를 점점 꽉 쥐기'),mirrorpeek=(3.0,'백미러로 힐끔'),capoff=(7.0,'모자 벗고 돌아보며 말하기'),deadpan=(3.0,'운전대 잡고 태연히 한마디'),caughtphone=(3.0,'전화 든 채 얼어붙기'),pearshock=(3.0,'접시 든 채 굳기'),phoneshock=(3.0,'우는 전화에 질리기'),phoneturn=(3.0,'전화 든 채 옆을 돌아보기'),phonesly=(3.0,'전화로 능청 떨기'),bankbookshake=(3.0,'통장 쥐고 떨기'),peelpear=(3.0,'앉아서 배 깎기'),pearserve=(3.0,'배 접시 내밀기'),chairtalk=(3.0,'의자에 앉아 말하기'),chairsigh=(2.8,'의자에 앉아 한숨'),floortalk=(3.0,'양반다리로 말하기'),flop=(2.6,'털썩 주저앉기'),fallback=(2.8,'뒤로 자빠지기'),floorlaugh=(2.6,'바닥 치며 웃기'),wail=(3.0,'땅 치며 울기'),pressure=(3.0,'혈압 재기'),sleep=(4.0,'코 골며 자기'),bedphone=(3.2,'이불 속 휴대폰'),sebae=(3.4,'세배(큰절)'),mopping=(2.1,'걸레질'),
 stepscold=(2.52,'삿대질하며 다가서기'),crosshuff=(2.4,'팔짱 끼고 고개 홱'),peek=(3.0,'문 뒤에서 엿보기'),eavesdrop=(2.8,'귀 대고 엿듣기'),stroll=(3.8,'뒷짐 지고 어슬렁'),backcry=(2.8,'등 돌리고 울기'),kneeslap=(2.88,'손뼉 치고 무릎 치며 웃기'),akimbo=(2.4,'허리에 손 얹고 째려보기'),count=(3.4,'손가락으로 세기'),
 eyepoint=(2.6,'눈꼬리 짚기'),browpoint=(2.6,'이마 짚기'),lippoint=(2.6,'입술 짚기'),nosepoint=(2.6,'콧방울 짚기'),earpoint=(2.6,'귓불 만지기'),mirror=(3.2,'거울 보며 얼굴 만지기'),lens=(3.0,'돋보기로 들여다보기'),
 serve=(3.0,'밥상 내밀기'),vacuum=(2.6,'청소기 밀기'),hike=(3.0,'지팡이 짚고 등산'),stairs=(3.6,'계단 힘겹게 오르기'),pant=(2.48,'숨 헐떡이기'),wipe=(2.6,'식은땀 닦기'),pill=(3.2,'약 먹기'),photo=(2.6,'사진 찍기'),trot=(2.4,'마이크 잡고 트로트'),busdance=(1.84,'관광버스 춤'),
 massage_a=(2.8,'어깨 주물러 주기'),massage_b=(2.8,'어깨 안마 받기'),hug_a=(3.2,'어깨동무 하기'),hug_b=(3.2,'어깨동무 받기'),comfort_a=(2.75,'등 두드려 주기'),comfort_b=(2.75,'토닥임 받으며 울기'),tug_a=(2.8,'리모컨 안 뺏기기'),tug_b=(2.8,'리모컨 뺏기'),give_a=(2.6,'봉투 건네기'),give_b=(2.6,'봉투 받기'))
LOOP3=('gossip','deadpan','caughtphone','pearshock','phoneshock','phoneturn','phonesly','bankbookshake','peelpear','pearserve','stroll','hike','stairs','vacuum','mopping','trot','busdance','sleep')      # 되감지 말고 이어 돌려야 하는 동작(film.py LOOP 에 더할 것)
