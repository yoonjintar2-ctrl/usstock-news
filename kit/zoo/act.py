"""감정 동작. f(u,T): u 0~1 진행, T 초 → pose dict. 스프링 털은 pose 가 알아서"""
import math,numpy as np
S,Cc=math.sin,math.cos
def e(a,b,x): t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def back(a,b,x,c=1.9): t=min(1,max(0,(x-a)/(b-a)));return 1+(c+1)*(t-1)**3+c*(t-1)**2
def blink(T,*at): 
    v=0
    for a in at: v=max(v,1-min(1,abs(T-a)/.10))
    return e(.12,.42,v)      # 반쯤 감긴 채 찍히는 장이 없게: 감거나 뜨거나(발행인 12/29)
def cyc(T,t0,per): return T if T<t0+per else t0+(T-t0)%per            # 긴 샷에서 t0 뒤의 한 토막을 되풀이(처음과 끝 상태가 같은 토막만)
def L(a,b,k): return tuple(np.array(a,float)+(np.array(b,float)-np.array(a,float))*k)
RH,LH=(-1.22,-.42,-2.42),(1.22,-.42,-2.42)
def clear_eyes(k):
    """발행인 지시(12/29): 웃을 때 게슴츠레한 반눈 금지. 또렷이 뜨거나, 완전히 감은 눈웃음이거나 둘 중 하나."""
    sm=k.get('smile',.75);w=e(.30,.50,sm)
    if w<=0: return k
    two=lambda x:tuple(x) if isinstance(x,(tuple,list)) else (x,x)
    lu,ll,cu=two(k.get('lu',-.30)),two(k.get('ll',-.55)),two(k.get('cu',0));U,L,C=[],[],[]
    for u,l,c in zip(lu,ll,cu):
        z=e(.74,.92,max(0,u+.30)/1.3+max(0,l+.55)/1.75)
        ou=u if u<-.30 else -.30-.25*min(1,(u+.30)/.3);ol=l if l<-.55 else -.55+(l+.55)*.22
        u2,l2,c2=ou+(1.12-ou)*z,ol+(1.20-ol)*z,c*.5+(.95-c*.5)*z
        U.append(u+(u2-u)*w);L.append(l+(l2-l)*w);C.append(c+(c2-c)*w)
    t=k.get('tilt',0);k['tilt']=tuple(x*(1-.72*w) if x>0 else x for x in two(t))      # 웃는데 눈꺼풀 바깥이 처지면 졸려 보인다
    k.update(lu=tuple(U),ll=tuple(L),cu=tuple(C));return k
def base(T,**k):
    k=clear_eyes(k);b=blink(T,*k.pop('bl',(.9,)));lu=k.pop('lu',-.30);lu=lu if isinstance(lu,tuple) else (lu,lu);d=dict(hz=0,breath=S(T*2.4),sq=.006*S(T*2.4),ear=.06*S(T*1.7),tail=.5*S(T*2.0),yaw=.03*S(T*1.1),pitch=.02*S(T*1.6),lu=tuple(x+(1.0-x)*b for x in lu));d.update(k);return d

_M=(.9,.35,1.,.5,.15,.8,.6,1.,.3,.7,.1,.95,.45,.8,.2)
def talk_(T,r=6.2):                                       # 말하는 입: 음절마다 다르게 벌어지고 중간에 잠깐 다문다
    x=T*r;i=int(x);f=x-i;return _M[i%15]*(S(math.pi*f)**.8)*(.25 if i%9==8 else 1)
def sweat_(T,a): p=(T*.7)%1;return ('tear','h',.68,-.88,.30-.36*p,.8*a*e(0,.12,p)*(1-e(.8,1,p)),0)
def io(D,a=.15,b=.40,c=.45,d=.10): return lambda T:back(a,b,T,1.4)*(1-e(D-c,D-d,T))
def hands(k,r=None,l=None): return (L(RH,r,k) if r else None,L(LH,l,k) if l else None)
def tears(T,n=2,rate=1.1): 
    o=[]
    for i in range(n*2): p=(T*rate+i*.5/n*1.0+(i%2)*.23)%1;sd=-1 if i%2 else 1;o.append(('tear','h',sd*(.40+.10*p),-.98+.10*p,-.06-.72*p*p-.1*p,.9*e(0,.15,p)*(1-e(.9,1,p)),0))
    return tuple(o)
def hearts(T,k,n=5): 
    o=[]
    for i in range(n): p=(T*.55+i/n)%1;o.append(('heart','r',(-1.75 if i%2 else 1.75)+.22*S(p*7+i*2),-.7,-1.0+2.1*p,k*(.75+.35*((i*37)%5)/5)*e(0,.18,p)*(1-e(.8,1,p)),.25*S(p*9+i)))
    return tuple(o)
def laugh(T,D):
    a=io(D)(T);h=a*(.5+.5*S(T*26));n=e(0,.1,T)*(1-e(.12,.25,T))
    rk=S(T*2.7)*a;return dict(leg=((0,.09*h),(0,.09*h)),z=.05*h,sq=-.06*n+.035*h-.02*a,lean=.06*rk,twist=.10*rk,pitch=.12*n-.24*a+.05*h+.10*max(0,S(T*2.1-1.2))*a,roll=.06*S(T*5.2)*a,yaw=.06*S(T*3)*a,jaw=.05+.80*a*(.75+.25*h),smile=.75+.45*a,brow=(.6*a,)*2,tilt=(.25*a,)*2,puff=.35*a,lu=-.30+1.42*a,ll=(-.55+1.75*a,)*2,cu=(.95*a,)*2,ear=.25*a+.12*h,tail=.8*S(T*5),hands=hands(a,(-.45,-1.22,-2.15+.06*h),(.52,-1.20,-2.45+.06*h)))
def shock(T,D):
    a=back(.12,.44,T,2.0)*(1-e(D-.4,D-.1,T));n=e(0,.10,T)*(1-e(.12,.22,T));t=e(.3,.45,T)*a;j=.012*S(T*46)*t
    return dict(bl=(9,),x=j,z=.24*max(0,S(math.pi*min(1,max(0,(T-.12)/.30)))),sq=-.09*n+.05*a,pitch=.10*n-.08*a,yaw=j*2,jaw=.05+.62*a,smile=.75-1.15*a,brow=(1.25*a,)*2,tilt=(.35*a,)*2,lu=-.30-.95*a,ll=(-.55-.45*a,)*2,pup=1-.42*a,ear=-.35*a+.05*S(T*40)*t,tail=.25*a,hands=hands(a,(-1.18,-1.35,-1.28),(1.18,-1.35,-1.28)))
def whisper(T,D):
    a=io(D,.45,.8)(T);g=e(.05,.2,T)*(1-e(.40,.6,T));m=a*talk_(T);lk=S((T-.05)*12)*g
    return dict(twist=-.10*a,lean=.05*a,roll=.13*a,yaw=.45*lk-.16*a,pitch=.10*a,hz=-.06*a,jaw=.05+.34*m,smile=.75-.25*m,brow=(.5*a,.15*a),lu=(-.30+.30*a+.2*g,-.30+.45*a+.2*g),gx=.45*lk+.12*a,ear=.15*a,tail=.6*S(T*3),hands=hands(a,None,(.98,-1.82,-.98)),hrot=((0,0,0),(0,0,.5)))
def sigh(T,D):
    i=e(.1,.7,T)*(1-e(.75,1.0,T));o=e(.8,1.25,T)*(1-e(D-.35,D-.05,T));p=(T-3.)%3.7;j=.5*e(0,.7,p)*(1-e(.8,1.2,p)) if T>3 else 0;i+=j*o;o*=1-.8*j
    return dict(sq=.05*i-.055*o,hz=.05*i-.09*o,pitch=-.12*i+.26*o,yaw=.08*S(T*2.2)*o,breath=1.6*i-1*o,lean=.03*o,twist=.05*o,jaw=.05+.10*i+.20*o*(1-e(1.5,1.9,T)),smile=.75-1.35*max(i*.6,o),brow=(.35*o,)*2,tilt=(1.1*max(i*.6,o),)*2,lu=-.30+.70*o+.15*i,ll=(-.45,)*2,gz=-.30*o,ear=.75*o,tail=.12*S(T*2)-.2*o,puff=.5*o*(1-e(1.4,1.8,T)))
def explain(T,D):
    a=io(D)(T);m=a*talk_(T);b=S(T*6.2)*a
    return dict(roll=.05*S(T*3.1)*a,yaw=.12*S(T*2.1)*a,pitch=.05*b,jaw=.05+.50*m,smile=.75-.2*m,brow=(.45*a+.25*b,)*2,ear=.08*b,tail=.7*S(T*3),hands=hands(a,(-1.18,-1.38,-1.66+.10*b),(.72,-1.28,-2.30-.05*b)),hrot=((-.3+.2*b,0,-.2),(0,0,.4)),curl=(.05,.15))
def suspect(T,D):
    a=io(D)(T);return dict(twist=.12*a,yaw=-.22*a,roll=-.12*a,pitch=.10*a,hz=-.04*a,x=.05*a,jaw=0.05-.05*a,smile=.75-.95*a,brow=(.75*a,-.55*a),tilt=(-.15*a,-.7*a),lu=(-.30+.55*a,-.30+.98*a),ll=(-.55+.65*a,-.55+.95*a),gx=.30*a+.10*S(T*3)*a,ear=.2*a,tail=.8*S(T*2.4),hands=hands(a,(-.50,-1.42,-1.62),(.55,-1.12,-2.32)))
def nod(T,D):
    a=io(D)(T);b=S(T*11)*a;k=.09*max(0,b);return dict(leg=((0,k),(0,k)),pitch=.13*a+.17*b,hz=-.03*b,sq=.012*b,smile=.75+.2*a,brow=(.3*a,)*2,lu=-.30+.45*a+.15*b,cu=(.25*a,)*2,ll=(-.55+.35*a,)*2,ear=.12*b,tail=.9*S(T*4),hands=hands(a,(-.50,-1.15,-2.25),(.50,-1.15,-2.28)))
def no(T,D):
    a=io(D)(T);b=S(T*10)*a;return dict(yaw=.36*b,roll=-.06*b,twist=-.10*b+.06*S(T*2.3)*a,lean=.03*S(T*5)*a,jaw=.05-.05*a,smile=.75-1.15*a,brow=(-.2*a,)*2,tilt=(.55*a,)*2,lu=-.30+.95*a,ll=(-.55+.6*a,)*2,ear=.3*a,tail=.25*S(T*3))
def cry(T,D):
    a=io(D)(T);h=a*(.5+.5*S(T*13));return dict(sq=-.03*a+.022*h,hz=-.05*a+.03*h,pitch=.10*a-.10*h,roll=.07*S(T*3)*a,jaw=.05+.55*a*(.6+.4*h),smile=.75-1.75*a,brow=(.3*a,)*2,tilt=(1.35*a,)*2,puff=.25*a,lu=-.30+1.25*a,ll=(-.55+1.4*a,)*2,cu=(-.25*a,)*2,ear=.9*a,tail=.1*S(T*8),fx=tears(T) if a>.4 else (),hands=hands(a,(-.84,-1.50,-1.58+.05*h),(.84,-1.50,-1.58-.05*h)))
def angry(T,D):
    a=back(.15,.4,T,2)*(1-e(D-.45,D-.1,T));s=S(T*42)*.012*a;b=max(0,S(T*9))*a;return dict(x=s,sq=.05*a-.03*b,pitch=.12*a,hz=.03*a,yaw=.06*S(T*4)*a,jaw=.05+.42*a*(.5+.5*S(T*14)),smile=.75-1.65*a,brow=(-.95*a,)*2,tilt=(-1.35*a,)*2,lu=-.30+.20*a,ll=(-.55+.45*a,)*2,pup=1-.18*a,ear=.85*a,tail=1.3*S(T*7)*a,puff=.45*a,leg=((0,.20*b),(0,0)),fx=(('vein','h',.72,-.86,.66,a*(1+.15*S(T*12)),.2),),hands=hands(a,(-1.12,-1.20,-1.95+.08*b),(1.12,-1.20,-1.95-.08*b)))
def sulk(T,D):
    a=io(D,.15,.55)(T);h=e(.75,.9,T)*(1-e(1.05,1.3,T))*a;return dict(twist=.60*a,yaw=.20*a+.05*S(T*2)*a,pitch=-.16*a-.08*h,sq=.02*h-.02*a,jaw=.05-.05*a,smile=.75-1.45*a,brow=(-.5*a,)*2,tilt=(-.75*a,)*2,lu=-.30+(1.15+.0*h)*a,ll=(-.55+.7*a,)*2,puff=1.0*a+.3*h,leg=((0,0),(0,.13*max(0,S(T*13))*a*(1 if (T-.7)%2.6<1.3 and T>.7 else 0))),ear=.55*a,tail=.9*S(T*5)*a,hands=hands(a,(.18,-1.18,-2.05),(-.12,-1.22,-2.20)))
def shy(T,D):
    a=io(D,.15,.5)(T);w=S(T*4.2)*a;return dict(twist=.16*w,lean=.025*w,roll=.12*a+.05*w,yaw=-.24*a,pitch=.18*a,jaw=.05-.03*a,smile=.75+.3*a,brow=(.5*a,)*2,tilt=(.7*a,)*2,puff=.35*a,lu=-.30+.55*a,ll=(-.55+.6*a,)*2,cu=(.3*a,)*2,gx=.45*a,gz=-.25*a,ear=.45*a,tail=1.1*S(T*4.2),hands=hands(a,(-.17,-1.38,-1.92+.03*w),(.17,-1.38,-1.92-.03*w)))
def flutter(T,D):
    a=io(D)(T);b=(math.exp(-((T%.62)/.10)**2)+.6*math.exp(-(((T%.62)-.2)/.09)**2))*a;return dict(z=.05*b,sq=.03*b,roll=.10*S(T*2.6)*a,pitch=-.10*a,jaw=.05+.16*a,smile=.75+.45*a,brow=(.8*a,)*2,tilt=(.4*a,)*2,puff=.3*a,lu=-.30-.25*a,pup=1+.20*a,cu=(.15*a,)*2,ear=.1*b,tail=1.2*S(T*5),fx=hearts(T,a),hands=hands(a,(-.26,-1.38,-1.78+.03*b),(.30,-1.42,-1.92+.03*b)))
def belly(T,D):
    a=io(D)(T);t=S(T*30)*.010*a;c=max(0,S(T*5))*a;return dict(x=t,sq=-.055*a-.03*c,lean=.05*S(T*2.5)*a,hz=-.10*a-.04*c,pitch=.30*a+.06*c,roll=.08*S(T*2.5)*a,jaw=.05+.10*a+.12*c,smile=.75-1.75*a,brow=(-.1*a,)*2,tilt=(1.25*a,)*2,lu=-.30+(.95+.3*c)*a,ll=(-.55+(1.0+.3*c)*a,)*2,puff=.3*c,ear=.75*a,tail=.15*S(T*9),fx=(('tear','h',.66,-.86,.30-.32*((T*.7)%1),.8*a*(1-e(.8,1,(T*.7)%1)),0),),hands=hands(a,(-.26,-1.28,-2.42),(.30,-1.30,-2.55)))
def chest(T,D):
    a=back(.12,.35,T,1.6)*(1-e(D-.45,D-.1,T));p=math.exp(-((T%.8)/.12)**2)*a;return dict(sq=-.05*a-.03*p,x=-.03*p,lean=-.05*a,hz=-.07*a-.04*p,pitch=.22*a+.10*p,roll=-.10*a,jaw=.05+.34*a,smile=.75-1.5*a,brow=(.35*a,)*2,tilt=(1.3*a,)*2,lu=-.30+(.35+.75*p)*a,ll=(-.55+(.4+.6*p)*a,)*2,pup=1-.25*a,ear=.7*a,tail=.1,fx=(('tear','h',.68,-.84,.32-.34*((T*.8)%1),.8*a*(1-e(.8,1,(T*.8)%1)),0),),hands=hands(a,(.08,-1.28,-1.86),(.42,-1.30,-1.98)))
def knee(T,D):
    a=io(D,.15,.5)(T);p=max(0,S(T*4.5))*a;return dict(sq=-.07*a-.02*p,lean=-.12*a,hz=-.10*a,hx=-.12*a,pitch=.34*a,roll=-.10*a,yaw=.10*a,jaw=.05+.12*a+.12*p,smile=.75-1.45*a,brow=(0,0),tilt=(1.15*a,)*2,lu=-.30+(.75+.35*p)*a,ll=(-.55+(.8+.4*p)*a,)*2,gz=-.35*a,ear=.65*a,tail=.2*S(T*3),leg=((.0,0),(0,0)),hands=hands(a,(-.42,-1.05,-3.02+.03*p),(-.02,-1.10,-2.95-.03*p)))
def dizzy(T,D):
    a=io(D)(T);c,n=Cc(T*4.4)*a,S(T*4.4)*a;return dict(lean=.10*c,x=.05*c,twist=.10*n,roll=.22*c,pitch=.16*n,yaw=.12*n,jaw=.05+.18*a,smile=.75-1.0*a,brow=(.4*a+.3*n,.4*a-.3*n),tilt=(.7*a,)*2,lu=(-.30+.45*a+.25*c,-.30+.45*a-.25*c),gx=.5*Cc(T*9)*a,gz=.4*S(T*9)*a,pup=1-.2*a,ear=.5*a+.2*c,tail=.8*n,hands=hands(a,(-.94,-1.40,-.96),None))
def shiver(T,D):
    a=io(D)(T);j=S(T*58)*a;return dict(x=.014*j,yaw=.018*S(T*51)*a,roll=.012*j,sq=-.05*a,hz=-.13*a,pitch=.10*a,jaw=.05+.07*a*(.5+.5*S(T*70)),smile=.75-1.15*a,brow=(.2*a,)*2,tilt=(1.1*a,)*2,lu=-.30+.25*a,ll=(-.55+.3*a,)*2,pup=1-.22*a,ear=.8*a+.06*j,tail=.2*j,wind=.012+.05*a,hands=hands(a,(.24,-1.16,-1.78),(-.22,-1.20,-1.92)))
def think(T,D):
    a=io(D,.15,.5)(T);t=S(T*3)*a;return dict(roll=.15*a,yaw=.16*a,pitch=-.10*a,jaw=.05-.03*a,smile=.75-.65*a,brow=(.75*a,.05*a),tilt=(.1*a,-.25*a),lu=(-.30+.05*a,-.30+.35*a),gx=-.42*a+.12*t,gz=.42*a,ear=.12*t,tail=.8*S(T*2.2),hands=hands(a,(-.36,-1.64,-1.30+.03*S(T*9)*a),(.40,-1.10,-2.22)))
def oops(T,D):
    r=e(.25,.42,T)*(1-e(.44,.60,T));h=e(.44,.60,T)*(1-e(D-.45,D-.1,T));k=max(r,h);b=math.exp(-max(0,T-.58)*9)*h;return dict(pitch=-.05*r+.12*h-.22*b,sq=-.05*b,jaw=.05+.30*h,smile=.75-.75*h,brow=(.9*k,)*2,tilt=(.7*h,)*2,lu=-.30-.4*r+1.25*h*(1-e(.95,1.2,T)),ll=(-.55+.6*h*(1-e(.95,1.2,T)),)*2,ear=.4*h-.3*b,tail=.4*S(T*3),hands=(L(RH,L((-1.35,-1.35,.10),(-.42,-1.62,.28),h),max(r,h)),None))
def wavno(T,D):
    a=io(D)(T);b=S(T*13)*a;return dict(yaw=.14*S(T*6.5)*a,twist=.05*b,pitch=-.05*a,hz=.02*a,jaw=.05+.42*a*talk_(T),smile=.75-.35*a,brow=(.7*a,)*2,tilt=(.6*a,)*2,lu=-.30+.10*a,ear=.15*a,tail=.6*S(T*4),hands=hands(a,(-.72+.24*b,-1.62,-1.42),(.72+.24*b,-1.62,-1.42)),hrot=((0,.25*b,0),(0,.25*b,0)))
def clap(T,D):
    a=io(D)(T);b=(.5+.5*S(T*19))*a;k=.08*(a-b);return dict(leg=((0,k),(0,k)),lean=.05*S(T*4.7)*a,z=.03*b,sq=.015*b,roll=.06*S(T*4.7)*a,pitch=-.05*a,jaw=.05+.30*a,smile=.75+.4*a,brow=(.6*a,)*2,lu=-.30+.95*a,ll=(-.55+1.2*a,)*2,cu=(.85*a,)*2,puff=.2*a,ear=.1*b,tail=1.1*S(T*6),hands=hands(a,(-.17-.42*b,-1.48,-1.72),(.17+.42*b,-1.48,-1.72)),hrot=((0,-.6*a,.9*a),(0,.6*a,-.9*a)))
def cheer(T,D):
    a=back(.16,.50,T,1.6)*(1-e(D-.4,D-.1,T));n=e(0,.14,T)*(1-e(.16,.26,T));b=abs(S(T*7.5))*a;return dict(z=.28*b,sq=-.10*n+.05*a-.05*(1-b)*a,pitch=-.14*a,jaw=.05+.70*a,smile=.75+.45*a,brow=(1.0*a,)*2,lu=-.30+1.42*a,ll=(-.55+1.75*a,)*2,cu=(.95*a,)*2,ear=.25*b,tail=1.2*S(T*7),leg=((.12*b,0),(-.12*b,0)),hands=hands(a,(-1.62,-.62,-.12+.12*b),(1.62,-.62,-.12+.12*b)),hrot=((.0,.0,0),(0,0,0)))
def hello(T,D):
    a=io(D)(T);b=S(T*12)*a;return dict(roll=.11*a+.03*b,yaw=.05*a,pitch=-.03*a,z=.02*abs(b),jaw=.05+a*(.12+.34*talk_(T)),smile=.75+.35*a,brow=(.6*a,)*2,lu=-.30+.1*a,cu=(.2*a,)*2,ear=.12*b,tail=1.0*S(T*5),hands=hands(a,(-1.55+.20*b,-1.12,-.72),None),hrot=((0,-.35*b,0),(0,0,0)),curl=(0,.25))
def walk(T,D):
    w=T*2*math.pi*1.25;c=S(w);b=abs(S(w));return dict(z=.07*b,lean=.05*c,twist=.62+.10*Cc(w),roll=-.05*c,sq=.02*b-.01,yaw=-.22-.05*Cc(w),smile=.8,jaw=.08,tail=.9*S(w),ear=.08*b,leg=((-.34*Cc(w),.16*max(0,-c)),(.34*Cc(w),.16*max(0,c))),hands=((-1.16,-.42+.50*Cc(w),-2.40+.10*max(0,-Cc(w))),(1.16,-.42-.50*Cc(w),-2.40+.10*max(0,Cc(w)))),curl=(.45,.45))
def sneak(T,D):
    w=T*2*math.pi*.7;c=S(w);return dict(sq=-.08+.02*abs(c),lean=.06*c,twist=.35,yaw=-.30+.28*S(T*2.2),pitch=.14,hz=-.08,jaw=.03,smile=.55,brow=(.4,-.2),lu=(-.25,.05),gx=.4*S(T*2.2),ear=-.1,tail=.5*S(T*2),leg=((-.45*max(0,c),.18*max(0,c)),(-.45*max(0,-c),.18*max(0,-c))),hands=((-.50,-1.42,-1.66+.05*c),(.55,-1.42,-1.66-.05*c)))
def yawn(T,D):
    a=e(.3,.95,T)*(1-e(1.5,1.9,T));d=e(1.7,2.1,T)*(1-e(D-.3,D-.05,T));return dict(pitch=-.26*a+.24*d,roll=.10*a+.10*d,sq=.05*a-.03*d,hz=.03*a-.05*d,breath=1.8*a,jaw=.05+.95*a,smile=.75-.85*max(a,d),brow=(.5*a,)*2,tilt=(.45*a,)*2,lu=-.30+1.25*a+.95*d,ll=(-.55+1.1*a+.3*d,)*2,ear=.55*a+.4*d,tail=.3*S(T*2),fx=(('tear','h',.62,-.90,.02,.6*e(1.1,1.4,T)*(1-e(2.1,2.3,T)),0),),hands=hands(a,(-.42,-1.95,-.90),None))
def point(T,D):
    a=back(.16,.48,T,1.7)*(1-e(D-.45,D-.1,T));b=S(T*9)*.5*a;return dict(twist=-.16*a,yaw=-.10*a,roll=-.06*a,pitch=-.02*a,jaw=.05+.50*a*talk_(T),smile=.75+.1*a,brow=(.8*a,.4*a),lu=-.30-.10*a,gx=-.30*a,tail=.8*S(T*4),hands=hands(a,(-1.95,-1.15,-.95+.06*b),(.62,-1.05,-2.35)),hrot=((-.2,0,0),(0,0,0)))
def idle(T,D): return dict(bl=(.9,2.3))
ACTS=dict(laugh=(2.4,'박장대소'),shock=(1.8,'충격'),whisper=(2.8,'귓속말'),sigh=(2.4,'한숨'),explain=(3.0,'설명하기'),suspect=(2.2,'의심 눈초리'),nod=(2.0,'끄덕끄덕'),no=(2.0,'절레절레'),cry=(2.4,'눈물'),angry=(2.2,'버럭'),sulk=(2.2,'삐짐'),shy=(2.4,'부끄러움'),flutter=(2.4,'설렘'),belly=(2.4,'배 아픔'),chest=(2.4,'가슴 부여잡기'),knee=(2.2,'무릎 통증'),dizzy=(2.4,'어지러움'),shiver=(2.0,'오들오들'),think=(2.4,'생각하기'),oops=(1.8,'아차'),wavno=(2.0,'손사래'),clap=(2.0,'박수'),cheer=(2.0,'만세'),hello=(2.0,'인사'),walk=(1.6,'걷기'),sneak=(1.43,'살금살금'),yawn=(2.6,'하품'),point=(2.0,'가리키기'),idle=(3.0,'가만히 숨쉬기'))

import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'act2.py'),encoding='utf-8').read());ACTS.update(NEW)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'act3.py'),encoding='utf-8').read());ACTS.update(NEW3)      # 온몸 동작(앉기·눕기·둘이)
import life
life.A3|=set(NEW3);life.LEN.update({k:v[0] for k,v in ACTS.items()})
for _n in ACTS: globals()[_n]=life.wrap(_n,globals()[_n])      # 공통 몸짓 층
who=life.who
