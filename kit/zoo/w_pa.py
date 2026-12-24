t=open('act_v1.py').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:60]);t=t.replace(a,b)
r("def io(D,","""_M=(.9,.35,1.,.5,.15,.8,.6,1.,.3,.7,.1,.95,.45,.8,.2)
def talk_(T,r=6.2):                                       # 말하는 입: 음절마다 다르게 벌어지고 중간에 잠깐 다문다
    x=T*r;i=int(x);f=x-i;return _M[i%15]*(S(math.pi*f)**.8)*(.25 if i%9==8 else 1)
def sweat_(T,a): p=(T*.7)%1;return ('tear','h',.68,-.88,.30-.36*p,.8*a*e(0,.12,p)*(1-e(.8,1,p)),0)
def io(D,""")
r("m=a*(.5+.5*S(T*17))*(.6+.4*S(T*5));lk","m=a*talk_(T);lk"); r("jaw=.05+.22*m,smile=.75-.25*m","jaw=.05+.34*m,smile=.75-.25*m")
r("m=a*max(0,.5+.5*S(T*15))*(.55+.45*S(T*4.1));b","m=a*talk_(T);b"); r("jaw=.05+.30*m,smile=.75-.2*m","jaw=.05+.50*m,smile=.75-.2*m")
r("hrot=((-.3+.2*b,0,-.2),(0,0,.4)))\ndef suspect","hrot=((-.3+.2*b,0,-.2),(0,0,.4)),curl=(.05,.15))\ndef suspect")
r("jaw=.05+.34*a*(.5+.5*S(T*15)),smile=.75+.1*a","jaw=.05+.50*a*talk_(T),smile=.75+.1*a")
r("jaw=.05+.24*a,smile=.75+.35*a","jaw=.05+a*(.12+.34*talk_(T)),smile=.75+.35*a"); r("hrot=((0,-.35*b,0),(0,0,0)))\ndef walk","hrot=((0,-.35*b,0),(0,0,0)),curl=(0,.25))\ndef walk")
r("jaw=.05+.22*a*(.5+.5*S(T*13)),smile=.75-.35*a","jaw=.05+.42*a*talk_(T),smile=.75-.35*a")
i=t.index("def walk(");j=t.index("def sneak(")
t=t[:i]+"""def walk(T,D):
    w=T*2*math.pi*1.25;c=S(w);b=abs(S(w));return dict(z=.07*b,lean=.05*c,twist=.62+.10*Cc(w),roll=-.05*c,sq=.02*b-.01,yaw=-.22-.05*Cc(w),smile=.8,jaw=.08,tail=.9*S(w),ear=.08*b,leg=((-.34*Cc(w),.16*max(0,-c)),(.34*Cc(w),.16*max(0,c))),hands=((-1.16,-.42+.50*Cc(w),-2.40+.10*max(0,-Cc(w))),(1.16,-.42-.50*Cc(w),-2.40+.10*max(0,Cc(w)))),curl=(.45,.45))
"""+t[j:]
t+="\nimport os\nexec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'act2.py'),encoding='utf-8').read());ACTS.update(NEW)\n"
open('act.py','w').write(t)
import act as m;print(len(m.ACTS))
for a,(D,_) in m.ACTS.items():
    for k in range(40): m.base(k*D/39,**getattr(m,a)(k*D/39,D))
