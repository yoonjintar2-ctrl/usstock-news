"""소곤수첩 — 귀여운 얼굴(2026-12-26 발행인 지시). 양·거북이·토끼·여우·백구의 머리를 통째로 바꾼다.
원칙: 크고 둥근 눈을 얼굴 아래쪽에 넓게, 짧은 주둥이, 통통한 볼, 단순한 눈꺼풀. 사람 같은 속눈썹·눈화장·눈주름·가는 눈썹 없음. 눈썹은 털색 점으로만.
몸·팔·손·자세는 옛 캐릭터 것 그대로. attach(N) 가 옛 머리를 숨기고 새 머리를 N.hd 에 붙인 뒤 g.pose 뒤에 표정을 맞춘다"""
from zoo import *
from scipy.spatial import cKDTree
import eyekit
def ab(P): Q=P.copy();Q[:,0]=np.abs(Q[:,0]);return Q
def G(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def mx(a,b,k): return a+(np.asarray(b)-a)*np.clip(k,0,1)[:,None]
# E 눈 가운데 · ER 눈알 · U/L 위아래 눈꺼풀 끝(라디안) · sl 바깥쪽이 올라간 정도 · pw 눈 모양(클수록 네모) · LO 눈 너비
_B=dict(cs=1.22,off=(0,-.02,.10),E=(.385,-.555,.06),ER=.285,U=.74,L=-.74,sl=.05,pw=2.0,LO=1.10,IR=.90,iris=((.055,.020,.008),(.20,.085,.028)),
 parts=[((0,.06,.16),(.88,.82,.80),0),((.44,-.14,-.26),(.50,.52,.44),.26),((0,-.60,-.30),(.36,.40,.27),.20),((.145,-.80,-.325),(.21,.20,.165),.09),((0,-.60,-.53),(.25,.30,.13),.12)],
 nose=((0,-1.02,-.20),(.115,.075,.075)),nosec=(.55,.20,.17),lip=(-.475,.42),neck=(.42,.42,-1.05),fl=.055,brow=(.40,.50),browc=None,teeth=None,rim=.010,white=(.80,.78,.74),n=170000,open=1.)
SP=dict(
 rabbit=dict(_B,cs=1.26,off=(0,-.02,.13),parts=[((0,.08,.16),(.84,.82,.80),0),((.46,-.18,-.30),(.50,.52,.44),.26),((0,-.60,-.30),(.33,.33,.24),.20),((.150,-.74,-.330),(.225,.20,.175),.08),((0,-.58,-.53),(.22,.26,.12),.11)],
   E=(.420,-.570,.06),ER=.222,sl=.02,nose=((0,-.955,-.215),(.088,.060,.056)),nosec=(.62,.24,.22),lip=(-.470,.40),teeth='buck',neck=(.46,.48,-.95),brow=(.42,.44)),
 fox=dict(_B,cs=1.20,off=(0,-.04,.02),parts=[((0,.06,.16),(.86,.78,.76),0),((.52,-.10,-.24),(.50,.48,.40),.26),((0,-.66,-.30),(.31,.48,.23),.22),((.120,-.98,-.330),(.170,.18,.135),.09),((0,-.76,-.50),(.21,.32,.11),.11)],
   E=(.385,-.540,.07),ER=.275,U=.62,L=-.62,sl=.20,iris=((.085,.030,.006),(.42,.19,.030)),nose=((0,-1.205,-.225),(.112,.075,.078)),nosec=(.020,.014,.013),lip=(-.468,.50),neck=(.38,.38,-1.05),fl=.060,brow=(.38,.47)),
 dog=dict(_B,cs=1.20,off=(0,-.03,.05),parts=[((0,.06,.17),(.90,.82,.78),0),((.48,-.12,-.24),(.50,.52,.44),.26),((0,-.64,-.30),(.37,.44,.27),.20),((.150,-.90,-.335),(.215,.21,.165),.09),((0,-.70,-.55),(.26,.32,.13),.12)],
   E=(.375,-.545,.10),ER=.215,U=.05,L=-.09,sl=.26,pw=2.0,LO=1.25,arc=.45,wide=.05,carve=.40,IR=.90,iris=((.006,.004,.003),(.010,.006,.004)),white=(.008,.005,.004),glint=(),nose=((0,-1.125,-.200),(.140,.085,.095)),nosec=(.020,.014,.013),lip=(-.500,.50),neck=(.44,.40,-1.05),fl=.060,brow=(.38,.40),rim=.019),
 sheep=dict(_B,cs=1.22,off=(0,-.02,.10),parts=[((0,.10,.12),(.80,.78,.78),0),((.42,-.16,-.28),(.47,.50,.42),.26),((0,-.66,-.27),(.36,.38,.28),.22),((.150,-.84,-.320),(.205,.20,.165),.09),((0,-.62,-.52),(.25,.30,.13),.12)],
   E=(.395,-.590,.04),ER=.212,sl=-.03,nose=((0,-1.035,-.225),(.105,.062,.060)),nosec=(.56,.23,.20),lip=(-.470,.44),neck=(.44,.44,-1.0),brow=(.40,.40),fl=.040),
 turtle=dict(_B,cs=1.22,off=(0,-.02,.14),parts=[((0,.04,.16),(.86,.80,.74),0),((.44,-.18,-.24),(.50,.54,.42),.28),((0,-.56,-.26),(.52,.46,.34),.26),((0,-.52,-.50),(.42,.42,.17),.16)],
   E=(.400,-.655,.15),ER=.220,U=.62,L=-.74,sl=-.08,nose=None,lip=(-.400,.52),neck=(.40,.38,-1.15),brow=(.41,.50),browc='tuft',n=0,iris=((.060,.026,.008),(.22,.11,.030))))
_IR=((.045,.017,.007),(.175,.070,.024))
for _k in ('rabbit','sheep','turtle'): SP[_k]['iris']=_IR
SP['fox'].update(ER=.235,E=(.385,-.575,.06),U=.54,L=-.62,sl=.20,iris=((.070,.026,.006),(.30,.125,.022)),teeth='row',brow=(.38,.44))
SP['sheep'].update(sl=-.07);SP['turtle'].update(U=.40,sl=-.12)
SP['bear']=dict(_B,cs=1.26,off=(0,-.02,.02),parts=[((0,.08,.14),(.90,.84,.78),0),((.46,-.10,-.26),(.52,.54,.46),.26),((0,-.62,-.28),(.40,.44,.30),.20),((.165,-.86,-.330),(.235,.22,.185),.10),((0,-.66,-.54),(.28,.32,.14),.12)],
   E=(.350,-.625,.09),ER=.190,U=.66,L=-.72,sl=-.05,iris=((.036,.014,.006),(.135,.052,.018)),nose=((0,-1.085,-.175),(.155,.090,.095)),nosec=(.020,.014,.013),lip=(-.480,.42),teeth='row',neck=(.52,.60,-1.0),fl=.085,brow=(.36,.42))
SP['raccoon']=dict(_B,cs=1.22,off=(0,-.03,.06),parts=[((0,.08,.14),(.86,.80,.74),0),((.52,-.08,-.24),(.50,.50,.40),.26),((0,-.64,-.29),(.33,.44,.25),.21),((.130,-.90,-.325),(.185,.19,.150),.09),((0,-.70,-.50),(.22,.31,.12),.11)],
   E=(.365,-.590,.07),ER=.205,U=.58,L=-.66,sl=.08,iris=((.045,.018,.008),(.18,.078,.026)),nose=((0,-1.110,-.205),(.120,.078,.080)),nosec=(.020,.014,.013),lip=(-.465,.46),teeth='row',neck=(.50,.56,-1.0),fl=.075,brow=(.38,.42))
SP['deer']=dict(_B,cs=1.16,off=(0,-.02,.04),parts=[((0,.08,.16),(.80,.80,.78),0),((.42,-.14,-.24),(.46,.50,.42),.26),((0,-.66,-.31),(.30,.44,.24),.21),((.120,-.92,-.340),(.175,.18,.150),.09),((0,-.70,-.52),(.21,.31,.12),.11)],
   E=(.425,-.545,.05),ER=.232,U=.80,L=-.72,sl=.10,LO=1.16,iris=((.038,.014,.006),(.145,.054,.020)),nose=((0,-1.120,-.215),(.105,.072,.070)),nosec=(.022,.015,.013),lip=(-.470,.44),neck=(.36,.40,-1.36),zb=-1.46,fl=.045,brow=(.42,.45))
# 2026-12-26 저녁: 토끼=늘어진 귀(롭이어) 아기 얼굴, 거북이=동그란 얼굴·발그레한 볼
SP['rabbit'].update(cs=1.34,off=(0,-.02,.08),parts=[((0,.06,.10),(.90,.82,.74),0),((.50,-.20,-.26),(.50,.52,.40),.28),((0,-.60,-.29),(.30,.32,.20),.20),((.110,-.76,-.315),(.165,.17,.130),.08),((0,-.60,-.47),(.19,.25,.10),.11)],
   E=(.435,-.560,-.03),ER=.225,U=.78,L=-.74,sl=-.02,nose=((0,-.955,-.215),(.082,.058,.052)),lip=(-.415,.42),brow=(.42,.34),fl=.070)
SP['turtle'].update(cs=1.32,off=(0,-.03,-.05),parts=[((0,.04,.10),(.92,.82,.70),0),((.50,-.20,-.24),(.48,.52,.38),.28),((0,-.60,-.25),(.37,.38,.24),.24),((0,-.56,-.43),(.30,.36,.13),.15)],
   E=(.455,-.560,.02),ER=.225,U=.66,L=-.74,sl=-.05,brow=(.45,.42),lip=(-.375,.42))
for _k,_f in dict(bear=.105,raccoon=.098,fox=.082,dog=.086,deer=.060,rabbit=.086,sheep=.050).items(): SP[_k]['fl']=_f      # 2026-12-29: 몸털이 길어진 만큼 머리털도(밋밋한 봉제 느낌 줄이기)
SP['dog'].update(teeth='row')
class Cute:
    def __init__(s,N,q=1.):
        nm=N.nm;S=s.S=SP[nm];s.N=N;s.nm=nm;s.q=q;s.ER=S['ER'];s.E=np.array(S['E']);s.LO=S['LO'];s.mw=dict(rabbit=.165,sheep=.245,turtle=.27,fox=.27,dog=.27,bear=.285,raccoon=.255,deer=.215)[nm];s.JP=np.array([0,-.10,-.34]);s.hd=empty('cute',tuple(np.array(S['off'])),N.hd);s.hd.scale=(S['cs'],)*3;s.dg=0.;bpy.context.view_layer.update();s.Mb=np.linalg.inv(np.array(N.root.matrix_world))@np.array(s.hd.matrix_world)
        b=1.08 if nm!='fox' else 1.12;v,f=mesh_sdf(s.sdf,(-b,-1.40,S.get('zb',-1.12)),(b,1.0,1.06 if nm!='sheep' else 1.10),(.0120 if nm=='turtle' else .0165) if q>.45 else .030);s.hv=v;s.hw=s.jawW(v);inn=np.exp(-np.clip(s.cav(v)-.001,0,1)/.0065)*(v[:,1]<(-.42 if nm!='turtle' else -.24));inn=s.soft(inn,f);col=s.color(v)*(.80 if S['n'] else 1.);col=mx(col,np.array([.15,.020,.022])*(.22+.78*ss(-.50,-.86,v[:,1]))[:,None],inn*1.4)      # 입 안: 깊을수록 어둡다
        if S['n']: s.head=add_mesh('head_c',v,f,mat('얼굴',rough=.6,attr='Col',spec=.25),col=col,parent=s.hd)
        else:
            m=mat('매끈피부',rough=.46,attr='Col',spec=.35,coat=.10,sss=.25,bump=[('noise',9,.05,.010)]);m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.35;s.head=add_mesh('head_c',v,f,m,col=col,parent=s.hd)
        vn=np.array([n.vector[:] for n in s.head.data.vertex_normals]);fm=(vn[:,1]<-.1)&(s.cav(v)>.04);s._fv=v[fm];s._kd=cKDTree(s._fv[:,[0,2]]);s.furs=[]
        if S['n']:
            ms=lambda P:(s.cav(P)>.020)*(ell(ab(P),s.E,(s.ER*1.035,)*3)>0)*((s.nosef(P)>.0) if S['nose'] else 1)*ss(S.get('zb',-1.12)+.02,S.get('zb',-1.12)+.10,P[:,2])*(1+.8*ss(-.2,-.7,P[:,1]))*(1-s.wool(P)*(s.nm=='sheep'))
            s.fur=Fur('cfur',v,f,int(S['n']*q),s.length,s.color,s.flow,s.hd,mask=ms,rad=.0035/q**.5,clump=.46,curl=.14,lie=lambda P:.62+.14*ss(-.4,-.8,P[:,1])+.05*noise(P,3.5,15,2),under=.30,fly=.004,lock=.34*(nm!='sheep'),seed=3);s.fw=s.jawW(s.fur.P);s.furs.append(s.fur)
            if nm=='sheep':
                import sheep;s.wf=Fur('cwool',v,f,int(150000*q),lambda P:sheep.FL*(.75+.35*ss(.3,1.,s.wool(P))),s.color,lambda P:P-np.array([0,-.2,-.2]),s.hd,mask=lambda P:s.wool(P)*ss(-1.10,-1.0,P[:,2]),rad=.0040/q**.5,seed=71,lie=.10,under=.3);sheep.fluff(s.wf,int(1500*max(q,.3)));s.furs.append(s.wf)
        s.eyes_();s.ears_();s.mouth_()
        if S['browc']=='tuft': s.tufts()
        # 옛 자리에 새 머리 점들을 알려 준다(손 피하기·카메라 여백)
        N.g.hvc=v*S['cs']+np.array(S['off']);s.sock=None
    def soft(s,k,f,n=5):
        """입꼬리에서 안팎 색이 한 점씩 번갈아 줄무늬가 되지 않게 이웃끼리 섞는다"""
        c=np.zeros(len(k))
        for j in range(3): np.add.at(c,f[:,j],2.)
        for _ in range(n):
            m=np.zeros(len(k))
            for j in range(3): np.add.at(m,f[:,j],k[f[:,(j+1)%3]]+k[f[:,(j+2)%3]])
            k=.4*k+.6*m/np.maximum(c,1)
        return ss(.28,.62,k)
    # ---------- 모양
    def base(s,P):
        Q=ab(P);d=None
        for c,r,k in s.S['parts']: e=ell(Q,c,r);d=e if d is None else smin(d,e,k)
        return d
    def wool(s,P):
        """양: 정수리·귀 뒤를 감싸는 뽀글 모자"""
        if s.nm!='sheep': return 0*P[:,0]
        x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];w=np.maximum((z-.50-.10*np.cos(x*3.2)+.16*ss(-.35,.1,y))/.14,(y-.12+.10*ss(-.2,-.6,z))/.14);return ss(-.5,.5,w+.35*np.sin(x*15)+.2*np.sin(z*13))
    def sdf(s,P):
        S=s.S;Q=ab(P);E=s.E;ER=s.ER;d=s.base(P)
        if s.nm=='sheep':
            import sheep;cp=smin(ell(P,(0,.12,.56),(.76,.70,.50)),ell(P,(0,-.30,.70),(.40,.32,.24)),.18);d=smin(d,cp,.10);d=d-s.wool(P)*sheep.puff(P*1.25)*.8
        d=smin(d,ell(Q,E+[0,.045,0],(ER*1.17,ER*1.12,ER*1.17)),.12);d=smax(d,-ell(Q,E+[.0,-ER*.98,ER*.02],(ER*1.03,ER*1.05,ER*S.get('carve',1.0 if S['U']>.48 else .80))),.045)
        r0,r1,z1=S['neck'];z=P[:,2];nk=np.hypot(P[:,0],P[:,1]-.12)-(r1+(r0-r1)*ss(z1,-.4,z));nk=smax(nk,np.maximum(-z+z1,z+.2),.12);d=smin(d,nk,.16);return smax(d,-s.cav(P),.028 if s.nm!='turtle' else .040)
    def lz(s,x,y=-1.):
        z0,a=s.S['lip'];x=np.clip(x,0,.5);r=np.clip(x/s.mw,0,1.4);return z0+(.050*r**2.4+(-.010*np.exp(-(x/.075)**2)+.0*r) if s.nm!='turtle' else .085*r**2.2)+.10*ss(-.95,-.45,y)
    def cav(s,P):
        x=np.abs(P[:,0]);w=s.mw;yb=-.46 if s.nm!='turtle' else -.34;return np.maximum(np.maximum(np.abs(P[:,2]-s.lz(x,P[:,1]))-.036*np.clip(1.10-x/w,.50,1)*(.12+.88*ss(yb,yb-.24,P[:,1])),P[:,1]-yb),x-w)
    def jawW(s,P): x=np.abs(P[:,0]);zc=s.lz(x,P[:,1]);w=s.mw*1.14;return ss(-.24,-.66,P[:,1])*ss(zc+.011,zc-.011,P[:,2])*np.clip(1-(x/w)**3.4,0,1)**.55
    def row_(s,j):
        r=getattr(s,'row',None)
        if r is None: return
        k=float(ss(.14,.34,j));r.hide_render=k<.02;z=s.S['lip'][0]+.055;r.scale=(1,1,max(k,.02));r.location=(0,0,z*(1-max(k,.02)))
    def ja(s,j): o=float(ss(.16,.34,j));j=max(0.,j-.05);return -.026-.026*o+.50*(j+.7*j*max(0,1-j))      # 다문 입은 face() 가 붙여 주므로 턱을 더 올리지 않는다(옆에서 붉은 쐐기가 보이던 것)
    def nosef(s,P): (c,r)=s.S['nose'];Q=ab(P);d=smin(ell(Q,(r[0]*.36,c[1],c[2]+r[2]*.22),(r[0]*.72,r[1],r[2]*.62)),ell(P,(0,c[1]+.005,c[2]-r[2]*.42),(r[0]*.42,r[1]*.92,r[2]*.62)),.045);return smax(d,-ell(Q,(r[0]*.52,c[1]-r[1]*.98,c[2]-r[2]*.02),(r[0]*.20,r[1]*.42,r[2]*.17),(0,.5,0)),.010) if s.nm!='rabbit' else d
    def face(s,P,q,W=None):
        o=P.copy();zl=s.lz(np.abs(P[:,0]),P[:,1]);nr=ss(.075,.030,np.abs(P[:,2]-zl))*ss(s.mw+.05,s.mw-.01,np.abs(P[:,0]))*ss(-.40,-.55,P[:,1]);cl=1-float(ss(.16,.34,q['jaw']));o[:,2]=zl+(P[:,2]-zl)*(1-.90*nr*cl);P0=P;w=s.jawW(P) if W is None else W;a=s.ja(q['jaw']);JP=s.JP;c,n=np.cos(a*w),np.sin(a*w);y,z=o[:,1]-JP[1],o[:,2]-JP[2];o[:,1]=JP[1]+c*y-n*z;o[:,2]=JP[2]+n*y+c*z;k=1.25 if s.nm=='turtle' else 1.;mxx=s.mw*1.05;my=s.S['parts'][2][0][1]-.12;bx,bz=s.S['brow'];sm=q['smile'];zk=min(1.,s.mw/.24)*(1. if sm>.35 else 1.2)
        if s.nm=='turtle' and sm<.35: sm=.35-1.55*math.tanh((.35-sm)*1.6)      # 웃는 입매가 기본이라 놀람·화남에서 입꼬리를 더 내린다
        for sd,i in ((-1,0),(1,1)):
            g=G(P,(sd*mxx,my,-.40),(.150*k,.34,.13));o+=g[:,None]*np.array([sd*(.050 if sm>.35 else .030),.035,.080*zk])*((sm-.35)*(1.14 if sd>0 else .88))
            g=G(P,(sd*.50,-.46,-.20),(.26,.32,.18));o+=g[:,None]*np.array([sd*.045,-.055,.055])*max(0,sm)
            g=G(P,(sd*bx,-.60,bz),(.26,.42,.14))*ss(s.E[2]+s.ER*.75,s.E[2]+s.ER*1.35,P[:,2]);o[:,2]+=g*.120*q['brow'][i];inn=np.clip((bx-sd*P[:,0])/.22,-1,1);o[:,2]+=g*inn*.115*q['tilt'][i];o[:,1]-=g*.03*abs(q['tilt'][i])
            g=G(P,(sd*.54,-.42,-.32),(.30,.38,.24));o[:,0]+=sd*g*.12*q['puff'];o[:,1]-=g*.06*q['puff']
        return o
    # ---------- 색·털
    def color(s,P):
        nm=s.nm;x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n1=noise(P,3,3);n2=noise(P,8,4);o=np.ones((len(P),1));bx,bz=s.S['brow'];e=np.hypot(x-s.E[0],z-s.E[2]);bw=np.exp(-((x-bx)/.115)**4-((z-bz-.05*(1-((x-bx)/.12)**2))/.040)**4)*ss(0,-.3,y);bl=np.exp(-((x-.60)/.15)**2-((z+.20)/.11)**2)*ss(.05,-.2,y);ll=ss(.022,.008,np.abs(z-s.lz(x,y)))*ss(s.mw+.012,s.mw-.03,x)*ss(-.5,-.62,y);front=ss(.1,-.35,y)
        if nm=='rabbit':
            c=BUN*o*(1+.10*n1[:,None]);muz=np.maximum(ss(.10,-.12,z+.04*n2+.30*np.maximum(x-.34,0))*ss(-.30,-.62,y),ss(.115,.055,x+.03*n2)*ss(-.2,-.5,y)*ss(.62,.42,z));c=mx(c,CRM,muz);c=mx(c,CRM,.85*ss(-.46,-.62,z)*ss(.12,-.22,y+.05*n2));c=mx(c,CRM,.75*ss(s.ER*1.42,s.ER*1.14,e)*front);c=mx(c,BUN*.42,.85*bw)
        elif nm=='fox':
            c=mx(np.array([.66,.150,.018])*o,(.80,.235,.040),.5+.5*n1);wz=.02-.10*ss(.2,.75,x)+.30*np.exp(-((x-.60)/.26)**2)*0;w=np.maximum(ss(wz+.05,wz-.07,z+.05*n2)*ss(.10,.22,x+.9*np.maximum(-.18-z,0)),ss(-.24,-.34,z))*ss(.30,.0,y)*(1-ss(-.70,-.86,z)*ss(.16,.32,x+.05*n2));c=mx(c,(.98,.86,.68),w);c=mx(c,(.98,.86,.68),.95*np.exp(-((x-bx)/.12)**4-((z-bz)/.055)**4)*front)
        elif nm=='dog':
            c=np.array([.90,.82,.71])*o*(1+.04*n1[:,None]);c=mx(c,(.78,.53,.31),.32*np.maximum(ss(.2,.7,z)*ss(-.5,.2,y),ss(.05,.60,y)));c=mx(c,(.62,.40,.22),.60*bw)
        elif nm=='bear':
            import bear as M;c=mx(M.DK*o,M.MD,ss(-.75,.30,.55*n1+.55*n2+.20*z));c=mx(c,M.LT,.80*ss(.0,.70,.6*n2+.5*n1));muz=ss(.05,-.06,ell(np.c_[x,y,z],(0,-.88,-.36),(.40,.42,.30))+.02*n2);c=mx(c,M.TN*1.08,muz);c=mx(c,M.LT*1.15,.55*ss(s.ER*1.9,s.ER*1.2,e)*front*(1-muz));c=mx(c,M.DK*.55,.85*bw)
        elif nm=='raccoon':
            import raccoon as M;c=mx(M.GB*o,M.GL,ss(-.35,.60,.55*n1+.55*n2));c=mx(c,M.PALE*.95,.95*np.exp(-((x-.42)/.34)**4-((z-.36+.25*np.maximum(x-.5,0))/.085)**2)*front);c=mx(c,M.PALE*.85,.9*ss(.52,.72,x)*ss(.10,-.10,z)*front);muz=ss(.04,-.05,ell(np.c_[x,y,z],(0,-.88,-.38),(.34,.42,.25))+.02*n2);mk=ss(.045,-.03,ell(np.c_[x,0*y,z+.42*np.maximum(x-.40,0)],(.42,0,.045),(.36,1,.205))+.018*n2)*ss(.10,.17,x)*ss(.05,-.25,y);c=mx(c,M.MASK*1.5,mk*(1-muz));c=mx(c,M.PALE,muz);c=mx(c,M.GB*.8,.8*ss(.13,.05,x)*ss(-.02,.05,z+.30)*ss(-.3,-.6,y))
        elif nm=='deer':
            import deer as M;c=mx(M.TAN*o,M.TAL,.5+.45*n1);c=mx(c,M.CR,.88*ss(s.ER*1.55,s.ER*1.18,e)*front);c=mx(c,M.CR,ss(-.22,-.40,z+.05*n2-.10*ss(.5,.2,x))*ss(.2,-.2,y)*ss(-1.0,-.85,z));c=mx(c,M.CR,ss(.25,.17,x)*ss(-.90,-1.05,z)*ss(.05,-.1,y));c=mx(c,M.TAN*.60,.50*ss(.16,.0,x)*ss(.15,.42,z)*front);c=mx(c,M.TAN*.45,.75*bw)
        elif nm=='sheep':
            import sheep;c=np.array([.90,.70,.53])*o*(1+.05*n1[:,None]);c=mx(c,(.95,.83,.70),.65*ss(-.55,-.85,y)*ss(-.05,-.25,z));c=mx(c,(.50,.30,.18),.70*bw);c=mx(c,sheep.CREAM,s.wool(P))
        else:
            c=mx(TG*o,TG2,.35+.5*n1);c=mx(c,TY,.75*ss(-.18,-.42,z+.05*n2)*ss(.3,-.2,y));sp=0*x
            for a_,b_,r_ in ((.16,.66,.070),(.36,.70,.050),(.02,.50,.045),(.60,.56,.055)): sp=np.maximum(sp,ss(r_+.02,r_-.02,np.hypot(x-a_,z-b_)))
            c=mx(c,TG*.70,.75*sp*ss(.45,.2,y));c=mx(c,TY,.55*ss(s.ER*1.42,s.ER*1.16,e)*front)
        if nm!='turtle':
            c=c*(1+.10*noise(P,2.3,21,2)+.085*noise(P,14,22,2)+.06*ss(.1,-.5,z)-.07*ss(.35,.85,z))[:,None];c=c*(1+np.outer(.05*noise(P,1.8,23,2),[1.,.0,-1.]))
            w=ss(-.68,-.86,z)*ss(max(s.S['neck'][:2])+.11,max(s.S['neck'][:2])+.03,np.hypot(x,y-.12));i=w>.01
            if i.any() and hasattr(s.N,'B'): c[i]=mx(c[i],s.N.B.color(P[i]@s.Mb[:3,:3].T+s.Mb[:3,3]),w[i])
        c=mx(c,(.86,.30,.24),dict(fox=.25,turtle=.50,bear=.15,raccoon=0.,deer=.55).get(nm,.42)*bl);c=mx(c,(.13,.05,.04),.9*ll)
        if s.S['nose'] and nm!='turtle': nz=s.S['nose'][0][2];c=mx(c,(.25,.10,.08),.75*ss(.016,.005,x)*ss(s.lz(0*x,y)-.01,s.lz(0*x,y)+.01,z)*ss(nz-.02,nz-.05,z)*ss(-.7,-.85,y))
        return np.clip(c,.004,.96)
    def length(s,P):
        x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];L=s.S['fl']*(1-.45*ss(-.45,-.85,y));e=np.hypot(x-s.E[0],z-s.E[2]);L=L*(1-.45*ss(s.ER*1.5,s.ER*1.1,e)*ss(.0,-.3,y));k=dict(fox=2.3,dog=1.5,rabbit=1.2,sheep=.2,bear=1.3,raccoon=1.9,deer=.5).get(s.nm,0);L=L*(1+k*ss(.62,.90,x)*ss(.10,-.20,z)*ss(-.45,-.1,y));L=L*(1+.45*ss(.0,.5,y))*(1+.30*noise(P,2.6,41,2)+.16*noise(P,9,42,2));L=L*(1+(.45 if s.nm in('bear','raccoon','dog','fox') else .12)*ss(.42,.72,x)*ss(.05,-.35,z)*ss(-.65,-.30,y));L=L*(1-.25*ss(.30,.05,x)*ss(.10,.40,z)*ss(-.2,-.5,y))
        return np.maximum(L*(1-.72*ss(.10,.02,np.abs(z-s.lz(x,y)))*ss(-.5,-.65,y)*ss(s.mw+.10,s.mw,x)),.013)
    def flow(s,P):
        """코에서 바깥으로, 뒤통수에서는 목덜미 아래로 빗는다(뒤에서 살결과 나란해져 결이 흩어지던 것 고침)"""
        x=np.abs(P[:,0]);F=P-np.array([0,-1.15,-.12]);F[:,2]-=.35*ss(.4,.9,x);F/=np.linalg.norm(F,axis=1)[:,None]+1e-9;w=ss(-.30,.42,P[:,1])[:,None];D=np.c_[.30*P[:,0],np.full(len(P),.10),np.full(len(P),-1.)];F=F*(1-w)+D*w;F[:,:2]+=.22*np.stack([noise(P,2.1,71,2),noise(P,2.1,72,2)],1);return F
    def surf(s,x,z,k=6): d,i=s._kd.query(np.c_[x,z],k=k);w=1/(d+.004);w/=w.sum(1)[:,None];return (s._fv[i,1]*w).sum(1)
    # ---------- 눈
    NU,NV=48,14
    def edges(s,lu,ll,cu,tilt,sd):
        S=s.S;u=np.linspace(-1,1,s.NU);o=u*sd;U0,L0=S['U'],S['L'];k=min(1.05,max(0,lu+.30)/1.3)**1.25;U=U0-(U0-L0*.62)*k if lu>-.30 else U0+(-.30-lu)*S.get('wide',.55);Lw=L0+(ll+.55)*min(.40,S.get('wide',.40));Lw+=max(0,L0*.45-Lw)*float(ss(.35,1.,lu));g=np.clip(1-np.abs(u)**S['pw'],0,1)**.52;mid=S['sl']*o-.02;arc=(cu+S.get('arc',0))*(.46*(1-u*u)-.14);t=-tilt*o*.26
        el=mid+(Lw-mid)*g+arc*.9+t*.4;eu=mid+(U-mid)*g+arc+t*np.clip(g,.2,1);eu=np.minimum(eu,mid+1.0*g+.02);return np.maximum(eu,el+.012),el
    def lidcol(s,cc,k):
        """눈꺼풀 털색. 너구리는 가장자리가 가면색이고 감기는 선 쪽으로 갈수록 밝아, 원판처럼 도드라지지 않으면서 눈웃음 선이 보인다"""
        def f(P):
            c=cc*(1+.10*noise(P,9,5,2))[:,None]
            if s.nm=='raccoon': la=np.arcsin(np.clip(P[:,2]/np.linalg.norm(P,axis=1),-1,1))*k;lo=np.abs(np.arctan2(P[:,0],-P[:,1]));m=np.clip(ss(.62,.05,la)*ss(1.0,.45,lo),0,1);import raccoon as M;c=mx(M.MASK*1.5+0*c,np.array([.33,.22,.145]) if k>0 else np.array([.13,.082,.052]),m)
            return c
        return f
    def lid(s):
        nu,nv=s.NU,s.NV;o=[]
        for k in (1,-1):
            f=[]
            for a in range(nu-1):
                for b in range(nv-1): i=a*nv+b;j=i+nu*nv;f.append((i,i+nv,i+nv+1,i+1) if k>0 else (i,i+1,i+nv+1,i+nv));f.append((j,j+1,j+nv+1,j+nv) if k>0 else (j,j+nv,j+nv+1,j+1))
            for a in range(nu-1): i=a*nv+nv-1;j=i+nu*nv;f.append((i,i+nv,j+nv,j))
            o.append(f)
        return o
    def lidv(s,k,ed):
        nv=s.NV;w=np.linspace(0,1,nv)[None];lon=np.linspace(-1,1,s.NU)[:,None]*s.LO*1.02;top=1.50*k;lat=top+(ed[:,None]-top)*w;out=[]
        for R in (s.ER*1.075,s.ER*1.022):
            R_=R-s.ER*.028*(w>.97)*(R>s.ER*1.05);out.append(np.stack([R_*np.cos(lat)*np.sin(lon),-R_*np.cos(lat)*np.cos(lon),R_*np.sin(lat)*np.ones_like(lon)],-1).reshape(-1,3))
        return np.concatenate(out)
    def edge(s,ed,R=1.062): lo=np.linspace(-1,1,s.NU)*s.LO;R=s.ER*R;return np.stack([R*np.cos(ed)*np.sin(lo),-R*np.cos(ed)*np.cos(lo),R*np.sin(ed)],1)
    def eyes_(s):
        S=s.S;ER=s.ER;s.eyes=[];wm=mat('흰자',S['white'],.30,attr=None if 'glint' in S else 'Col',coat=0,spec=.25,sss=.12);im=bpy.data.materials.new('홍채');im.use_nodes=True;s.iris(im);IR=S['IR'];blk='glint' in S;gl=mat('눈빛',(1,.98,.95),.3,emit=3.);ln=mat('눈테',(.022,.013,.009) if not blk else (.006,.004,.003),.60 if not blk else .75,spec=.2 if not blk else .1)
        if blk: wm=mat('검은눈',(.006,.004,.003),.8,spec=.08);im=wm
        for sd in (-1,1):
            e=empty('eye',tuple(s.E*[sd,1,1]),s.hd);a=np.linspace(0,math.pi,44);v,f=lathe([(max(1e-4,ER*math.sin(t)),-ER*math.cos(t)) for t in a],72);gz=empty('gaze',(0,0,0),e);bv=v[:,[0,2,1]];ba=add_mesh('ball',bv,[x[::-1] for x in f],wm,parent=gz,col=np.tile(np.array(S['white']),(len(bv),1)));s.bv=bv;gls=[]
            th=np.linspace(0,IR,30);R=ER*1.004;v,f=lathe([(max(1e-4,R*math.sin(t)),R*math.cos(t)) for t in th],72);v=np.c_[v[:,0],-v[:,2],v[:,1]];ir=add_mesh('iris',v,f,im,parent=gz);ir['k']=0;s.xt=getattr(s,'xt',[])+[(ba,gls)];ra=ir.data.attributes.new('ir','FLOAT','POINT');ra.data.foreach_set('value',np.repeat(th/IR,72).astype('f'));s.ith=np.repeat(th,72);s.iph=np.tile(np.linspace(0,2*np.pi,72,endpoint=False),30);rv=ir.data.attributes.new('iv','FLOAT','POINT');rv.data.foreach_set('value',(1.02-.62*np.sin(s.ith)/math.sin(IR)*np.sin(s.iph)).astype('f'))
            for r_,ax,az in S['glint'] if 'glint' in S else ((.165,-.26,-.27 if S['U']>.48 else -.12),):      # 큰 빛 하나, 작은 빛 하나
                t=np.linspace(0,r_,10);v,f=lathe([(max(1e-4,ER*1.018*math.sin(k)),ER*1.018*math.cos(k)) for k in t],32);M=np.array((Matrix.Rotation(ax,3,'Z')@Matrix.Rotation(az,3,'X')).to_3x3());gls.append(add_mesh('glint',np.c_[v[:,0],-v[:,2],v[:,1]]@M.T,f,gl,parent=e))
            ed=s.edges(-.30,-.55,0,0,sd);F=s.lid();lids=[];c0=s.color(np.array([[sd*s.E[0],s.E[1]-ER*.9,s.E[2]+ER*1.22],[sd*s.E[0],s.E[1]-ER*.9,s.E[2]-ER*1.22]]))
            if s.nm=='turtle': c0=np.array([TG2*.95+TY*.05,TG2*.75+TY*.25])
            if s.nm=='raccoon': c0=np.array([[.075,.045,.028]]*2)      # 감은 눈꺼풀은 가면보다 밝게(눈웃음 선이 보이게)
            if s.nm in('fox','bear'): c0[1]=c0[1]*.5+c0[0]*.5 if s.nm=='bear' else c0[0]*.88
            for k in (1,-1):
                v=s.lidv(k,ed[0 if k>0 else 1]);cc=c0[0 if k>0 else 1];o=add_mesh('lid',v,F[0 if k>0 else 1],mat('눈꺼풀',tuple(cc*(.85 if S['n'] else .97)),.6,sheen=.3 if S['n'] else 0,sss=0 if S['n'] else .2),parent=e);fr=None
                if S['n']:
                    v1=s.lidv(k,s.edges(.75,-.55,0,0,sd)[0 if k>0 else 1]);f=np.array(F[0 if k>0 else 1][:-(s.NU-1)])[::2];tr=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);a_=v1[tr];nr=np.cross(a_[:,1]-a_[:,0],a_[:,2]-a_[:,0]);tr=tr[:,::-1] if (nr*a_.mean(1)).sum()<0 else tr
                    fr=Fur('clid',v1,tr,int(6500*s.q),lambda P:.042+0*P[:,0],s.lidcol(cc,k),lambda P,k=k:np.array([sd*.6,0,.7*k])+0*P,e,rad=.0031/s.q**.5,seed=60+k+sd,lie=.78,clump=.2);lon=np.arctan2(fr.P[:,0],-fr.P[:,1]);lat=np.arcsin(np.clip(fr.P[:,2]/np.linalg.norm(fr.P,axis=1),-1,1));fr.ul=np.linspace(-1,1,s.NU)*s.LO;eg=np.interp(lon,fr.ul,s.edges(.75,-.55,0,0,sd)[0 if k>0 else 1]);top=1.50*k;fr.w=np.clip((lat-top)/(eg-top+1e-9),0,.985);fr.lon=lon;fr.lat=lat;fr.k=k
                lids.append((o,fr,k))
            rim=[add_mesh('rim',*tube(s.edge(ed[i]),np.full(s.NU,.01),8),ln,parent=e) for i in (0,1)];s.eyes.append((e,gz,ir,lids,rim,sd))
    def iris(s,m):
        """홍채는 공 겉에 그린 그림이 아니라 볼록한 각막 안쪽 원판으로 보인다: 화소마다 시선을 굴절시켜 안쪽 면에서 만나는 자리의 색을 읽는다(도형·빛 되튐이 늘지 않아 렌더 시간 그대로)"""
        a_,b_=s.S['iris'];n=m.node_tree;N=n.nodes.new;L=n.links.new;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.06;b.inputs['Coat Weight'].default_value=0;b.inputs['Coat Roughness'].default_value=.02;b.inputs['Specular IOR Level'].default_value=.03
        def M(op,x,y=None,z=None):
            k=N('ShaderNodeMath');k.operation=op
            for i,v in enumerate((x,y,z)):
                if v is None: continue
                if isinstance(v,(int,float)): k.inputs[i].default_value=v
                else: L(v,k.inputs[i])
            return k.outputs[0]
        def V(op,x,y=None,sc=None):
            k=N('ShaderNodeVectorMath');k.operation=op
            for i,v in enumerate((x,y)):
                if v is None: continue
                if isinstance(v,tuple): k.inputs[i].default_value=v
                else: L(v,k.inputs[i])
            if sc is not None:
                if isinstance(sc,(int,float)): k.inputs['Scale'].default_value=sc
                else: L(sc,k.inputs['Scale'])
            return k.outputs['Value' if op in('LENGTH','DOT_PRODUCT') else 'Vector']
        s.vn=[N('ShaderNodeValue') for _ in range(3)];y0,rs_,H=(x.outputs[0] for x in s.vn);P=N('ShaderNodeTexCoord').outputs['Object'];vt=N('ShaderNodeVectorTransform');vt.vector_type='VECTOR';vt.convert_from='WORLD';vt.convert_to='OBJECT';L(N('ShaderNodeNewGeometry').outputs['Incoming'],vt.inputs[0])
        D=V('NORMALIZE',V('ADD',V('SCALE',V('NORMALIZE',vt.outputs[0]),sc=-.72),V('SCALE',V('NORMALIZE',P),sc=-.28)));sp=N('ShaderNodeSeparateXYZ');L(P,sp.inputs[0]);sd=N('ShaderNodeSeparateXYZ');L(D,sd.inputs[0]);t=M('MAXIMUM',M('DIVIDE',M('SUBTRACT',y0,sp.outputs[1]),M('MAXIMUM',sd.outputs[1],.30)),0.);Q=V('MULTIPLY',V('ADD',P,V('SCALE',D,sc=t)),(1,0,1));u=M('DIVIDE',M('ARCSINE',M('MINIMUM',M('DIVIDE',V('LENGTH',Q),rs_),1.)),H)
        r=N('ShaderNodeValToRGB');e=r.color_ramp.elements;L(u,r.inputs[0]);e[0].position=.0;e[0].color=(.003,.002,.002,1);e[1].position=.55;e[1].color=(.003,.002,.002,1)
        for p,co in ((.63,(*a_,1)),(.80,(*b_,1)),(.91,(*[x*.8 for x in b_],1)),(1.,(.012,.007,.005,1))): x=e.new(p);x.color=co
        nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=5.5;nz.inputs['Detail'].default_value=2.;ad=N('ShaderNodeCombineXYZ');L(M('MULTIPLY',u,.35),ad.inputs[1]);L(V('ADD',V('NORMALIZE',Q),ad.outputs[0]),nz.inputs['Vector']);fb=M('MULTIPLY_ADD',nz.outputs[0],1.1,.45)      # 홍채 결(은은하게)
        av=N('ShaderNodeAttribute');av.attribute_name='iv';L(V('SCALE',r.outputs[0],sc=M('MULTIPLY',av.outputs['Fac'],fb)),b.inputs['Base Color'])
    def irH(s,R,H):
        if getattr(s,'_H',None)==(R,H): return
        s._H=(R,H)
        for n,v in zip(s.vn,(-R*(math.cos(H)+(1-math.cos(H))*.35),R,H)): n.outputs[0].default_value=v
    def lidfur(s,fr,ed,fl=0.):
        eg=np.interp(fr.lon,fr.ul,ed);top=1.50*fr.k;lat=top+(eg-top)*fr.w;R=s.ER*1.075;P=np.stack([R*np.cos(lat)*np.sin(fr.lon),-R*np.cos(lat)*np.cos(fr.lon),R*np.sin(lat)],1);P0=P;P=eyekit.flat(P,fl);d=lat-fr.lat;ax=np.stack([np.cos(fr.lon),np.sin(fr.lon),0*d],1)*-1;c,n=np.cos(d)[:,None,None],np.sin(d)[:,None,None];D=fr.D;A=ax[:,None];D=D*c+np.cross(np.broadcast_to(A,D.shape),D)*n+A*(D*A).sum(-1,keepdims=True)*(1-c);D[...,1]*=1-.6*fl;fr.write(P,D);fl and fr.nrm(eyekit.flatn(P0,fl))
    # ---------- 귀: (자리, 길이, 너비, 두께비, 벌어짐, 앞뒤 기울기, 접힘)
    EAR=dict(rabbit=((.60,.10,.60),1.22,.285,.42,2.42,-.10,0.),fox=((.50,.08,.60),.92,.36,.42,.36,-.02,0.),dog=((.54,.06,.66),.62,.31,.46,.34,-.10,.0),sheep=((.80,.06,.34),.66,.215,.50,1.95,-.12,.35),bear=((.62,.10,.60),.40,.275,.50,.52,-.06,0.),raccoon=((.60,.08,.58),.40,.255,.45,.50,-.06,0.),deer=((.64,.08,.52),.92,.275,.42,1.02,-.08,0.))
    def prof(s,t):
        t=np.clip(t,0,1)
        if s.nm in('fox','dog'): return np.maximum(1-t**(1.35 if s.nm=='fox' else 1.55),0)**(.85 if s.nm=='fox' else .75)*(.94+.06*ss(0,.2,t))
        if s.nm in('bear','raccoon'): return np.sqrt(np.clip(1-(np.maximum(t-.42,0)/.58)**2,0,1))*(.90+.10*ss(0,.3,t))
        if s.nm=='deer': return np.clip(np.sin(np.pi*np.clip(.16+t*.84,0,1)**1.05),0,1)**.72
        return np.clip(np.sin(np.pi*np.clip(t*(.93 if s.nm=='rabbit' else .95)+(.12 if s.nm=='rabbit' else .06),0,1)**.86),0,1)**.6
    def ears_(s):
        s.ears=[]
        if s.nm not in s.EAR: return
        loc,EL,Wd,th,sp,fw,fo=s.EAR[s.nm];T_=lambda P:(P[:,2]+.12)/(EL+.12);wf=lambda t:Wd*s.prof(t)+.020;q=s.q
        for sd in (-1,1):
            e=empty('ear',(sd*loc[0],loc[1],loc[2]),s.hd)
            def b(P):
                w=wf(T_(P));d=(np.hypot(P[:,0]/w,(P[:,1]-.02)/(w*th+.030))-1)*w*(th+.05);d=smax(d,np.maximum(-P[:,2]-.12,P[:,2]-EL*(.93 if s.nm in('rabbit','sheep') else 1.)),.09 if s.nm in('rabbit','sheep') else .03);wi=np.maximum(w-.050,.004);i=(np.hypot(P[:,0]/wi,(P[:,1]+.62*w+.02)/(wi*.92+.01))-1)*wi*.8;i=np.maximum(i,.04-P[:,2]);return smax(d,-i,.03)
            v,f=mesh_sdf(b,(-Wd-.1,-Wd*.8-.08,-.16),(Wd+.1,Wd*.8+.08,EL+.05),.017);nn=np.zeros_like(v);NN=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(nn,f[:,k],NN) for k in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;kd=cKDTree(v);rel=lambda P:np.abs(P[:,0])/np.maximum(wf(T_(P))-.030,.012)
            I=lambda P,nn=nn,kd=kd:ss(1.02,.80,rel(P))*ss(.0,.10,P[:,2])*ss(EL-.01,EL-.14,P[:,2])*ss(.05,-.30,nn[kd.query(P)[1],1])
            def cf(P,I=I):
                k=I(P);o=np.ones((len(P),1));import sheep,bear,deer,raccoon
                out=dict(rabbit=BUN*o,fox=mx(np.array([.70,.170,.022])*o,(.030,.017,.013),ss(EL*.52,EL*.72,P[:,2]+.04*noise(P,6,2))),dog=mx(np.array([.90,.82,.71])*o,(.80,.55,.32),.35+0*k),sheep=np.array([.92,.74,.58])*o,bear=mx(bear.DK*o,bear.LT,.45+0*k),raccoon=mx(raccoon.PALE*o,raccoon.MASK*1.6,ss(.90,.62,rel(P))*0),deer=deer.TAN*o)[s.nm];inn=dict(rabbit=(.90,.52,.44),fox=(.97,.86,.70),dog=(.90,.62,.52),sheep=(.88,.48,.40),bear=(.62,.36,.20),raccoon=(.10,.06,.045),deer=(.90,.55,.46))[s.nm];return np.clip(mx(out,inn,k*(.95 if s.nm!='fox' else 1-ss(EL*.60,EL*.82,P[:,2])*.9)),.004,.95)
            o=add_mesh('ear',v,f,mat('귀',rough=.65,attr='Col',spec=.25,sss=.15),col=cf(v)*.85,parent=e);tuf=dict(fox=.17,dog=.09,rabbit=.03,sheep=.02,deer=.10,bear=.03,raccoon=.03)[s.nm]
            fr=Fur('cefur',v,f,int(34000*q),lambda P,I=I:.050+I(P)*(-.020+tuf*ss(.55,.98,rel(P))*ss(EL*.8,EL*.45,P[:,2])),cf,lambda P,I=I:np.c_[-.8*np.sign(P[:,0])*I(P),0*P[:,0],np.ones(len(P))],e,rad=.0034/q**.5,seed=5+sd,mask=lambda P,I=I:1-.45*I(P)*ss(.95,.7,rel(P)),lie=.72,clump=.42);s.ears.append((e,fr,sd,o,v,(EL,sp,fw,fo)))
    def fold(s,P,k,EL,D=None):
        w=ss(EL*.36,EL*.72,P[:,2])*k;c,n=np.cos(w),np.sin(w);z0=EL*.52;y,z=P[:,1]-.02,P[:,2]-z0;m=ss(EL*.32,EL*.44,P[:,2]);o=P.copy();o[:,1]=P[:,1]*(1-m)+m*(.02+c*y-n*z);o[:,2]=P[:,2]*(1-m)+m*(z0+n*y+c*z)
        if D is None: return o
        c,n=c[:,None],n[:,None];E=D.copy();E[...,1]=c*D[...,1]-n*D[...,2];E[...,2]=n*D[...,1]+c*D[...,2];return o,E
    # ---------- 코·입
    def wetnose(s,m): m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.20;return m      # 오톨도톨한 살 위에 얇은 물기
    def mouth_(s):
        S=s.S
        if S['nose']:
            c,r=S['nose'];v,f=mesh_sdf(s.nosef,(-r[0]*1.6,c[1]-.16,c[2]-.16),(r[0]*1.6,c[1]+.16,c[2]+.14),.0085);dk=S['nosec'][0]<.1;add_mesh('nose',v,f,s.wetnose(mat('코',S['nosec'],.44 if dk else .46,bump=[('noise',46,.42,.010),('noise',7,.10,.02)],coat=.75 if dk else .45,spec=.40,sss=0 if dk else .2)),parent=s.hd)
        else: s.nost=[add_mesh('nost',*mesh_sdf(lambda P,sd=sd:ell(P,(sd*.075,float(s.surf(np.array([sd*.075]),np.array([-.16]))[0])-.002,-.16),(.024,.014,.018)),(-.2,-1.3,-.3),(.2,-.7,0),.007),mat('콧구멍',(.05,.06,.02),.6),parent=s.hd) for sd in (-1,1)]
        s.jaw=empty('jaw',tuple(s.JP),s.hd);z0=S['lip'][0];y0=S['parts'][-1][0][1];cf_=S['parts'][-1][0][1]-S['parts'][-1][1][1];s.tong=add_mesh('tongue',*mesh_sdf(lambda P:ell(P,(0,cf_+.38,z0-.080),(s.mw*.74,.27,.055))+.012*np.exp(-(P[:,0]/.018)**2)*ss(z0-.09,z0-.04,P[:,2]),(-.4,cf_-.05,z0-.2),(.4,cf_+.65,z0+.05),.014),mat('혀',(.74,.235,.225),.40,sss=.3,coat=.35,bump=[('noise',55,.18,.006)]),parent=s.jaw);s.tong.data.transform(Matrix.Translation(tuple(-s.JP)))
        if S['teeth']=='row':
            fy=S['parts'][3][0][1]-S['parts'][3][1][1]+.10;R=s.mw*.66;f_=lambda P:np.maximum(np.maximum(np.abs(P[:,1]-(fy+.55*P[:,0]**2/R))-.016,np.abs(P[:,2]-(z0+.052+.10*P[:,0]**2/R))-.040*np.clip(1.12-(np.abs(P[:,0])/R)**2,.05,1)),np.abs(P[:,0])-R)-.008;v,f=mesh_sdf(f_,(-.3,fy-.06,z0-.08),(.3,fy+.25,z0+.13),.008);s.row=add_mesh('teeth',v,f,mat('이',(.88,.85,.78),.28,coat=.3,sss=.1),parent=s.hd)
        if S['teeth']=='buck':
            y1=-.845;f_=lambda P:np.minimum(*[np.linalg.norm(np.maximum(np.abs(P-np.array([sd*.028,y1+.012,z0+.030]))-np.array([.010,.002,.056]),0),axis=1)-.017 for sd in (-1,1)]);v,f=mesh_sdf(f_,(-.14,y1-.05,z0-.16),(.14,y1+.05,z0+.06),.007);add_mesh('teeth',v,f,mat('이',(.86,.82,.74),.24,coat=.4,sss=.1),parent=s.hd)
    def tufts(s):
        """거북이 할아버지: 폭신한 흰 눈썹"""
        bx,bz=s.S['brow'];s.tv=[]
        for sd in (-1,1):
            y=float(s.surf(np.array([sd*bx]),np.array([bz]))[0]);v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.175,.050,.058),(0,-sd*-.22,0)),(-.25,-.12,-.16),(.25,.12,.16),.014);e=empty('tuft',(sd*bx,y-.012,bz),s.hd);add_mesh('tuftm',v,f,mat('눈썹살',(.7,.68,.62),.8),parent=e);fr=Fur('tuftf',v,f,int(9000*s.q),lambda P:.115+0*P[:,0],lambda P:np.array([.93,.90,.84])+0*P,lambda P:np.array([sd*1.,-.15,-.25])+0*P,e,rad=.0040/s.q**.5,seed=8,lie=.55,clump=.45,curl=.25);s.tv.append((e,fr,sd,(sd*bx,y-.012,bz)))
    # ---------- 표정
    def pose(s,q,T,dt):
        S=s.S;q={**dict(jaw=.05,smile=.75,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,ear=0,wind=.012),**{k:v for k,v in q.items() if v is not None}};two=lambda x:(x,x) if np.isscalar(x) else x
        for k in ('lu','ll','cu','brow','tilt'): q[k]=two(q[k])
        setv(s.head,s.face(s.hv,q,s.hw));s.jaw.rotation_euler=(s.ja(q['jaw']),0,0);s.row_(q['jaw']);s.tong.location=(0,-.05*float(ss(.12,.45,q['jaw'])),.085*float(ss(.12,.45,q['jaw'])));ER=s.ER
        for i,(e,gz,ir,lids,rim,sd) in enumerate(s.eyes):
            gz.rotation_euler=(-q['gz']*.9,0,q['gx']*.9);h=s.ith*(1+(q['pup']-1)*.55);R=ER*1.006;vi=np.stack([R*np.sin(h)*np.cos(s.iph),-R*np.cos(h),R*np.sin(h)*np.sin(s.iph)],1);setv(ir,vi);ed=s.edges(q['lu'][i],q['ll'][i],q['cu'][i],q['tilt'][i],sd);blk='glint' in S
            fl=0. if blk else float(ss(.34,.04,(ed[0]-ed[1]).max()));ba,gls=s.xt[i]      # 감을수록 눈두덩을 얼굴에 납작하게 붙인다(공처럼 불룩하던 것)
            for o in (gz,*gls): o.scale.y=1-.68*fl
            for o in (ba,ir): o.hide_render=fl>.80
            for o in gls: o.hide_render=float(ed[0][s.NU//2-4:s.NU//2+4].mean())<.24      # 눈꺼풀이 덮은 반짝임이 살 밖으로 새지 않게
            for (o,fr,k),x in zip(lids,ed): setv(o,eyekit.flat(s.lidv(k,x),fl));fr and s.lidfur(fr,x,fl)
            if not blk: # 윗눈꺼풀 그늘(눈의 깊이)
                s.irH(ER*1.006,S['IR']*(1+(q['pup']-1)*.55));M_=np.array(Euler(gz.rotation_euler).to_matrix());ul=np.linspace(-1,1,s.NU)*s.LO
                def sh(v): p=v@M_.T;lo=np.arctan2(p[:,0],-p[:,1]);la=np.arcsin(np.clip(p[:,2]/ER,-1,1));return (1-.62*np.exp(-np.clip(np.interp(lo,ul,ed[0])-la,0,3)/.17))*(1-.22*np.exp(-np.clip(la-np.interp(lo,ul,ed[1]),0,3)/.10))*(1-.30*ss(.70,1.25,np.abs(lo)))
                ir.data.attributes['iv'].data.foreach_set('value',((1.02-.62*np.sin(s.ith)/math.sin(S['IR'])*np.sin(s.iph))*(.40+.60*sh(vi))).astype('f'));w=np.array(S['white'])*sh(s.bv)[:,None];w=w*(1-.30*ss(.95,1.5,np.arccos(np.clip(-s.bv[:,1]/ER,-1,1)))[:,None]*np.array([.4,.9,1.]));ba.data.color_attributes['Col'].data.foreach_set('color',np.c_[w,np.ones(len(w))].astype('f').ravel())
            # 눈웃음(감고 ∩): 선을 굵고 진하게. 울거나 졸 때 감은 눈은 가는 선이라 서로 달라 보인다
            z=float(ss(.70,1.,q['lu'][i])*ss(.45,.85,q['cu'][i]));c_=fl*(1-z);r=S['rim'];p=np.sin(np.linspace(.12,3.02,s.NU))**.5;push=np.array([0,-.030*ER*fl,0])
            setv(rim[0],tube(eyekit.flat(s.edge(ed[0],1.062+.045*z),fl)+push,(r+(max(r,(.120 if s.nm=='raccoon' else .108)*ER)-r)*z+(.055*ER-r)*c_*(r<.055*ER))*p+.001,8)[0]);setv(rim[1],tube(eyekit.flat(s.edge(ed[1]),fl),r*.30*(1-z)*(1-fl)*p+.0005,8)[0])
        bpy.context.view_layer.update();W=lambda o:np.array(o.matrix_world);A=dict(T=T,dt=dt,wind=q['wind']);pr=q.get('prop');call=lambda i:float(np.clip(q.get('gk',1),0,1)) if pr and pr[0]=='call' and pr[1]==i else 0.
        if S['n']:
            w=s.fw;a=s.ja(q['jaw'])
            def rd(D): c,n=np.cos(a*w)[:,None],np.sin(a*w)[:,None];o=D.copy();o[...,1]=c*D[...,1]-n*D[...,2];o[...,2]=n*D[...,1]+c*D[...,2];return o
            s.fur.update(s.face(s.fur.P,q,w),rd,W(s.hd),**A)
            if s.nm=='sheep': s.wf.update(None,None,W(s.hd),**{**A,'gain':.5})
        ea=float(np.clip(q['ear'],-1,1))
        for i,(e,fr,sd,o,v0,(EL,sp,fw,fo)) in enumerate(s.ears):
            kc=call(i);d=dict(rabbit=-.32,fox=.60,dog=.55,sheep=.45,deer=.50).get(s.nm,.25);e.rotation_euler=(fw+.1*max(0,ea)+.35*kc,sd*(sp+d*max(0,ea)+.25*min(0,ea)-(.0 if s.nm!='sheep' else .6*kc)),sd*(-.22+(.5*kc)));fk=fo+dict(rabbit=.0,dog=.8,fox=.2,sheep=.3).get(s.nm,.1)*float(ss(.1,1.,ea));bpy.context.view_layer.update();setv(o,s.fold(v0,fk,EL));P,D=s.fold(fr.P,fk,EL,fr.D);fr.update(P,lambda _,D=D:D,W(e),**A)
        for i,(e,fr,sd,p) in enumerate(getattr(s,'tv',())): zb_=p[2]+.060*min(q['brow'][i],.9);e.location=(p[0],float(s.surf(np.array([p[0]]),np.array([zb_]))[0])-.012-.030*float(np.clip(q['brow'][i],0,1)),zb_);e.rotation_euler=(0,sd*(.42*q['tilt'][i])*1.,0)
        # 눈물·하트·핏대는 새 얼굴 겉으로 옮긴다
        cs=S['cs'];off=np.array(S['off'])
        for k,l in getattr(s.N.g,'fxo',{}).items():
            for o in l:
                if o.hide_render or o.parent!=s.N.hd: continue
                x,z=(o.location.x-off[0])/cs,(o.location.z-off[2])/cs
                if k=='vein' and s.nm in('turtle','sheep'): x,z=(.16,.64) if s.nm=='turtle' else (.40,.62)
                if k in('tear','vein'):
                    if k=='tear' and abs(x)<.62: x=math.copysign(max(abs(x),s.E[0]+.06),x);z=min(z,s.E[2]-s.ER*.9)
                    y=float(s.surf(np.array([x]),np.array([max(z,-.62)]))[0])-(.05 if s.nm!='sheep' or k=='tear' else .26)
                    o.location=(x*cs+off[0],y*cs+off[1],z*cs+off[2])
BUN=np.array([.50,.285,.145]);CRM=np.array([.95,.86,.74]);TG=np.array([.30,.45,.13]);TG2=np.array([.43,.58,.20]);TY=np.array([.80,.74,.42])
def attach(N,q=1.):
    """옛 머리를 숨기고 새 머리를 단다"""
    if N.nm not in SP:
        import eyekit;g=N.g;p0=g.pose
        if hasattr(g,'_l') and getattr(g,'eyes',None):
            def pose1(qq,T=0.,dt=1/24): p0(qq,T=T,dt=dt);eyekit.smileline(g,qq)
            g.pose=pose1
        return N
    old=[];st=list(N.hd.children);fx=set(o for l in getattr(N.g,'fxo',{}).values() for o in l)
    while st:
        o=st.pop();st+=list(o.children)
        if o in fx: continue
        o.name='old_'+o.name;o.hide_render=True;o.hide_viewport=False;old.append(o)
    c=N.cute=Cute(N,q);g=N.g;p0=g.pose;g.eyes_old=g.eyes
    def pose(qq,T=0.,dt=1/24): p0(qq,T=T,dt=dt);bpy.context.view_layer.update();c.pose(qq,T,dt)
    g.pose=pose;return N
