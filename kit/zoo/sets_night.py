"""밤 무대 추가분 — nightliving 밤 거실(옆방 문이 열린다) · daughterroom 딸이 쓰던 방
단위 m, 규칙은 sets_in.py 와 같다. 두 배우는 x ±.36, 앞에 작은 상 자리(y -.5~-.1)는 비워 둔다.
문: 샷 값 "door":1 이면 .3~1.5초에 닫힘→75도, "doorstay":1 이면 내내 열림, 없으면 닫힘. film.py 의 go(i) 가 TICK[무대](샷,초) 를 부른다.
벽시계는 10시 정각. 글자·숫자는 모두 지어낸 것이다.
점검판: python3 sets_night.py 출력.jpg [폭]"""
import sys,os
import sets_in
from sets_in import *
from sets_in import _L,_1
OPEN=math.radians(75);T0,T1=.3,1.5
DX,DW,DH,WY=.74,.86,2.03,1.95                              # 거실 방문: 가운데 x, 폭, 높이, 뒷벽 y
_D={}                                                      # 이번에 지은 문: 문짝 축과 닫혔을 때만 켜는 문틈 빛
# ---------- 두 무대가 같이 쓰는 살림
def _pw(): return paper('딸방벽지',(.60,.49,.40),(.70,.57,.48))
def _jp(): return jangpan('딸방장판',(.60,.37,.13),(.47,.26,.075))
def nightwin(x,z,w,h,y,fm,moon=None,e=1.6):
    window(x,z,w,h,y-.03,fm,(.05,.09,.22),e)
    if moon: LZ([(.0005,0),(.052,0)],(moon[0],y-.022,moon[1]),mat('달',(1,.93,.72),.9,emit=4.),(PI/2,0,0),seg=48)
def crod(x0,x1,z,y):
    br=mat('봉',(.45,.30,.12),.3,metal=1);rod((x0,y,z),(x1,y,z),.013,br);bits([(x0,y,z),(x1,y,z)],.024,br)
def tlamp(x,y,z,r=.115,h=.17,body=(.55,.47,.34),e=2.4,base=.17):
    """갓 스탠드: 도자기 몸통 + 천 갓"""
    s=base/.17;LZ([(.001,0),(.052*s,0),(.056*s,.010),(.030*s,.028),(.050*s,.070),(.054*s,.105),(.036*s,.145),(.012,base),(.010,base+.05),(.001,base+.05)],(x,y,z),mat('등몸',body,.25,coat=.8),seg=56);LZ([(r,0),(r*.66,h)],(x,y,z+base+.01),mat('갓',(1,.66,.34),.8,emit=e),seg=72);t=fabric('갓테',(.42,.22,.12),.3);[ring(q,.004,(x,y,z+base+.01+k),t) for q,k in ((r,0),(r*.66,h))]
def bed(x0,x1,yb,d=.80,h=.50,head=-1):
    """벽에 붙인 낮은 침대(옆으로 놓임): 조각보 이불이 앞으로 흘러내린다. head 베개 쪽"""
    w=x1-x0;xc=(x0+x1)/2;wd=wood('침대목',(.46,.27,.13),(.32,.17,.07),1.,.4);y0=yb-d;B(w,d,.20,(xc,yb-d/2,.17),wd,.015);[B(.06,.06,.08,(xc+a*(w/2-.08),yb-d/2+b*(d/2-.07),.04),wd,.01) for a in (-1,1) for b in (-1,1)];hx=x0 if head<0 else x1;B(.05,d+.02,.62,(hx,yb-d/2,.53),wd,.022);B(w-.03,d-.03,.20,(xc,yb-d/2,h-.13),fabric('요',(.74,.69,.60),.2),.05)
    N,M=512,1024;im=np.zeros((N,M,3));P=[lin(c) for c in ('#d98f7c','#ecd9b4','#8fa98a','#e6b873','#d9b3a0','#93a7b5')];R=np.random.default_rng(7);q=64
    for j in range(N//q):
        for i in range(M//q):
            c=np.array(P[(i*2+j*3+(i//3))%6])*R.uniform(.92,1.05);im[j*q:(j+1)*q,i*q:(i+1)*q]=c
            if (i+j)%3==0: cv2.circle(im,(i*q+q//2,j*q+q//2),11,[float(v) for v in np.minimum(c*1.25,.85)],-1,cv2.LINE_AA)
    X_=np.arange(M)%q;Y_=np.arange(N)%q;im*=(1-.35*(np.minimum(X_,q-X_)<2.2))[None,:,None];im*=(1-.35*(np.minimum(Y_,q-Y_)<2.2))[:,None,None];im[-26:]=lin('#b9695a')
    m=fabric('조각이불',(.5,.5,.5),.45,330,.3);g=G(m);g.p(g.b['Base Color'],g.mix(1.,g.img(im,g.n('TexCoord',2),'조각보'),g.gray(g.rng(g.noise(g.n('TexCoord',3),5,4),.3,.7,.86,1.08)),'MULTIPLY'))
    ph=np.array([[yb-.03,h],[y0+.06,h+.012],[y0+.015,h],[y0-.018,h-.035],[y0-.028,h-.09],[y0-.034,h-.30]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ph,axis=0),axis=1))];s/=s[-1];a0,a1=(x0+.50,x1+.01) if head<0 else (x0-.01,x1-.50)
    def f(P_): v=P_[:,1];X=P_[:,0];pf=.020*(np.abs(np.sin(X*PI/.115))*np.abs(np.sin(v*PI*8)))**.6;dn=np.clip((v-.68)*4,0,1);return np.c_[X,np.interp(v,s,ph[:,0])-dn*(pf+.012*np.sin(X*19+2*np.sin(X*5))),np.interp(v,s,ph[:,1])+(1-dn)*(pf+.012*noise(P_*np.array([4,3,0]),1.5,3))]
    o=cloth_grid(a0,a1,0,1,f,m,220);u=np.linspace(0,1,220);U,V=np.meshgrid(u,u,indexing='ij');setuv(o,np.stack([U,1-V],-1).reshape(-1,2));S_=o.modifiers.new('s','SOLIDIFY');S_.thickness=.018;S_.offset=-1
    pillow(.44,d*.74,.17,(hx-head*.28,yb-d/2,h+.045),fabric('베개',(.78,.70,.60),.4,380),(0,head*.18,0),.03)
def teddy(x,y,z,s=1.,col=(.36,.20,.09),rz=0.,rib='#c0483c'):
    """앉은 곰 인형"""
    e=empty('td',(x,y,z));e.scale=(s,)*3;e.rotation_euler=(0,0,rz);m=fabric('인형',col,.8,190,.7,.14);l=fabric('인형배',tuple(min(.8,v*1.9+.05) for v in col),.6,190,.5);k=mat('인형눈',(.02,.015,.012),.2,coat=.8)
    bits([(0,0,.095)],.085,m,par=e,sq=(1,.86,1.12),seg=24);bits([(0,-.030,.092)],.058,l,par=e,sq=(1,.86,1.1),seg=20);bits([(0,-.012,.225)],.072,m,par=e,sq=(1.08,.94,.95),seg=24);bits([(-.057,0,.287),(.057,0,.287)],.028,m,par=e,sq=(1,.6,1),seg=16);bits([(-.057,-.012,.287),(.057,-.012,.287)],.017,l,par=e,sq=(1,.6,1),seg=14)
    bits([(-.055,-.085,.030),(.055,-.085,.030)],.040,m,par=e,sq=(1,1.35,1),seg=18);bits([(-.092,-.022,.120),(.092,-.022,.120)],.031,m,par=e,sq=(.9,1,1.5),seg=16);bits([(0,-.070,.208)],.034,l,par=e,sq=(1.1,.8,.8),seg=18);bits([(0,-.098,.220)],.011,k,par=e,sq=(1.3,.8,.9));bits([(-.027,-.073,.243),(.027,-.073,.243)],.0085,k,par=e)
    r=fabric('리본',lin(rib),.4);bits([(-.026,-.072,.158),(.026,-.072,.158)],.022,r,par=e,sq=(1.1,.5,.75));bits([(0,-.080,.158)],.010,r,par=e)
def award(t,name,x,z,y,w=.29,h=.21,seed=0):
    """오래된 상장(지어낸 글)"""
    c=Cv(420,300,'#f3e8cd');[c.r(12+q,12+q,408-q,288-q,None,4,o,k) for q,o,k in ((0,'#b98a34',5),(10,'#d3b064',2))];c.t(210,66,'상  장',46,'#3a2a1c',wt='ExtraBold');c.t(210,136,t,30,'#4a3a2a');c.t(210,184,name,26,'#5a4a38');c.t(190,240,'새솔초등학교',23,'#4a3a2a');c.r(292,220,330,258,'#c4412f',4);c.l([(300,230),(322,230),(311,230),(311,250),(300,250),(322,250)],'#f3e8cd',3)
    framed(c.out(.85),w,h,(x,y-.018,z),wood('상장틀',(.34,.17,.07),(.20,.09,.035)),(.02,.012*(-1)**seed,0),.016)
def desk(x,yb,w=.72,d=.44):
    """작은 책상: 서랍, 스탠드, 책 몇 권, 연필꽂이"""
    wd=wood('책상목',(.50,.30,.145),(.36,.20,.085),1.,.38);B(w,d,.032,(x,yb-d/2,.70),wd,.010);[B(.030,d-.04,.685,(x+a*(w/2-.03),yb-d/2,.343),wd,.006) for a in (-1,1)];B(w-.09,.018,.115,(x,yb-d+.035,.622),wd,.006);cyl(.012,.018,(x,yb-d+.027,.622),CR(),(PI/2,0,0))
    R=np.random.default_rng(3);q=x+w/2-.05
    for k,c in enumerate(('#b9584a','#e0c68a','#5f8075','#d9a05a','#56698a')): t=.024+.010*(k%3);h=.18+.022*((k*2)%3);Bp(None,t,.135,h,(q-t/2,yb-.10,.717+h/2),paint('책%d'%k,lin(c),.7),.002);q-=t+.002
    cyl(.030,.085,(x+.04,yb-.13,.717),paint('연필꽂이',lin('#8fa98a'),.4));[rod((x+.04+.010*math.cos(a),yb-.13+.010*math.sin(a),.73),(x+.04+.032*math.cos(a),yb-.13+.032*math.sin(a),.90),.0036,mat('연필',lin(c),.5)) for a,c in ((.3,'#e0a52b'),(2.2,'#c0483c'),(4.2,'#4a78b8'))]
def rug(n,w,d,yc,bg,line,dot):
    """짧은 천 깔개: 두 줄 테두리와 드문드문 작은 꽃"""
    c=Cv(int(620*w/d),620,bg);W_=c.w;[c.r(q,q,W_-q,620-q,None,6,line,k) for q,k in ((22,10),(44,3))]
    for j in range(4):
        for i in range(7):
            x,y=W_*(i+.5+.5*(j%2))/7.5,110+j*133
            if x<W_-70: [c.e(x+11*math.cos(a),y+11*math.sin(a),7,7,dot) for a in np.arange(5)*1.2566];c.e(x,y,5,5,line)
    m=fabric('깔개'+n,lin(bg),.3,150,.8,.14);g=G(m);g.p(g.b['Base Color'],g.mix(1.,g.img(c.out(),g.n('TexCoord',2),'깔개그림'+n),g.gray(g.rng(g.noise(g.n('TexCoord',3),4,4),.3,.7,.82,1.06)),'MULTIPLY'));B(w,d,.012,(0,yc,.006),fabric('깔개단'+n,lin(line),.3,150,.6),.005);quad(w-.02,d-.02,(0,yc,.0128),m,(-PI/2,0,0))
def _family():
    """가족사진: 단순한 얼굴 셋(토끼 엄마·곰 아빠·사슴 딸)"""
    c=Cv(480,380,'#c9b48e');c.e(240,190,220,170,'#d9c7a3');c.blur(16);D='#33241c'
    def face(x,y,r,col,mz,body):
        c.e(x,y+2.15*r,1.12*r,1.25*r,body);c.e(x,y,r,.94*r,col);c.e(x,y+.36*r,.46*r,.34*r,mz);[c.e(x+a*.38*r,y-.06*r,.095*r,.12*r,D) for a in (-1,1)];c.e(x,y+.22*r,.12*r,.085*r,D);c.a(x,y+.30*r,.20*r,.17*r,20,160,D,3);[c.e(x+a*.62*r,y+.26*r,.15*r,.10*r,'#e39a86') for a in (-1,1)]
    [c.e(330+a*48,92,24,24,'#7a4a2a') for a in (-1,1)];face(330,140,66,'#8d5a35','#e2c49c','#3f5268')
    [(c.e(150+a*26,78,15,52,'#efe4d6'),c.e(150+a*26,84,7,36,'#e6b0a4')) for a in (-1,1)];face(150,160,58,'#f3eadd','#fff8ee','#a85a5a')
    [c.e(240+a*44,206,20,11,'#b9793f') for a in (-1,1)];face(240,236,46,'#c98a4c','#f3dfc0','#e2b04c');c.r(3,3,477,377,None,0,'#f4ecd8',16);return c.out(.80)
# ---------- 1. 밤 거실
def _clock10(x,z,y,R_=.120):
    """10시 정각 벽시계: 굵은 두 바늘, 숫자 열둘"""
    v=Cv(320,320,'#f6f0df');cx=160
    for k in range(1,13): a=math.radians(k*30-90);v.t(cx+122*math.cos(a),cx+122*math.sin(a),str(k),40 if k%3==0 else 31,'#2a211a',wt='ExtraBold')
    for a,L,w in ((-150,70,15),(-90,98,10)): a=math.radians(a);v.l([(cx-16*math.cos(a),cx-16*math.sin(a)),(cx+L*math.cos(a),cx+L*math.sin(a))],'#17120e',w)
    v.e(cx,cx,11,11,'#a8322a');n=56;t=np.linspace(0,2*PI,n,endpoint=False);P=np.c_[np.cos(t),0*t,np.sin(t)];o=add_mesh('face',np.r_[P*R_,[[0,0,0]]],[(i,(i+1)%n,n) for i in range(n)],imgmat('시계10',v.out(),.5,.2),smooth=False);setuv(o,np.r_[P[:,[0,2]]*.5+.5,[[.5,.5]]]);o.location=(x,y-.036,z)
    LZ([(R_-.004,0),(R_+.018,0),(R_+.020,.028),(R_+.008,.042),(R_-.004,.038)],(x,y,z),wood('시계목',(.34,.15,.06),(.20,.08,.03)),(PI/2,0,0),seg=64)
def _telcal(x,z,y,w=.23,h=.33):
    """식구 전화번호를 크게 적어 둔 달력"""
    c=Cv(420,600,'#f0e9d8');c.r(0,0,420,74,'#7d9a86');c.t(210,39,'우리 집',42,'#fbf6e8',wt='ExtraBold')
    for i,(a,b,q) in enumerate((('딸','2580','#b3382c'),('병원','7117','#2b2b2b'))): c.t(34,122+i*68,a,50,q,'lm','ExtraBold');c.t(390,122+i*68,b,54,q,'rm','ExtraBold')
    c.l([(20,232),(400,232)],'#9a927e',3)
    for d in range(1,31): k=d+2;c.t(42+k%7*56,268+k//7*62,str(d),31,'#b3261e' if k%7==0 else '#2b2b2b')
    c.e(42+4*56,268+2*62,26,24,None,'#c8352c',4);pic(c.out(.85),w,h,(x,y-.012,z),curl=.02,name='전화달력');B(w+.01,.012,.018,(x,y-.012,z+h/2),mat('철',(.45,.44,.42),.3,metal=1),.004)
def _phone(x,y,z,rz=0.):
    """집 전화기: 수화기 얹힌 누름단추식"""
    e=empty('ph',(x,y,z));e.rotation_euler=(0,0,rz);m=paint('전화기',(.52,.44,.31),.4,.3);Bp(e,.15,.18,.04,(0,0,.022),m,.012,(.10,0,0));boxes([(.016,.013,.006,(.012+.022*i,-.050+.022*j,0)) for i in range(3) for j in range(4)],mat('단추판',(.16,.13,.10),.5),.002,(0,0,.046),(.10,0,0),e);TB([(-.045,-.075,.070),(-.045,-.05,.083),(-.045,.0,.086),(-.045,.05,.092),(-.045,.075,.085)],[.019,.015,.013,.015,.019],m,par=e)
def nightliving():
    """밤 거실: 스탠드 불빛, 소파, 창밖 아파트 불빛, 열 시를 가리키는 벽시계, 오른쪽 뒤 방문"""
    y=WY;H=2.6;bs=WD();wl=paper('밤벽지',(.40,.35,.27),(.52,.44,.33));fl=wood('밤마루',(.36,.18,.075),(.21,.095,.036),1,.30,.16);xl,xr=-1.95,1.95;x0,x1=DX-DW/2,DX+DW/2
    # 뒷벽(문 자리를 비운다)·옆벽·바닥·천장
    boxes([(x0-xl+.1,.1,H,((x0+xl-.1)/2,0,0)),(xr+.1-x1,.1,H,((xr+.1+x1)/2,0,0)),(DW,.1,H-DH,(DX,0,DH/2))],wl,0,(0,y+.05,H/2));D=y+4.2;ym=y-D/2;[B(.1,D,H,(s_,ym,H/2),wl,.001) for s_ in (xl-.05,xr+.05)];B(xr-xl+.2,D,.06,(0,ym,-.03),fl,.001);B(xr-xl+.2,D,.06,(0,ym,H+.03),plaster('밤천장',(.55,.51,.44),H=9),.001)
    for a,b in ((xl,x0-.09),(x1+.09,xr)): B(b-a,.022,.10,((a+b)/2,y-.011,.05),bs,.005)
    B(xr-xl,.04,.05,(0,y-.02,H-.025),bs,.010)
    # 문틀과 문짝(왼쪽 경첩, 안쪽으로 열린다)
    for s_,xe in ((-1,x0),(1,x1)): B(.085,.05,DH+.08,(xe+s_*.0425,y-.022,(DH+.08)/2),bs,.012);B(.022,.12,DH,(xe-s_*.010,y+.052,DH/2),bs,.004)
    B(DW+.17,.05,.09,(DX,y-.022,DH+.045),bs,.012);B(DW,.12,.022,(DX,y+.052,DH-.011),bs,.004);B(DW,.13,.014,(DX,y+.045,.007),bs,.004)
    dw=DW-.052;e=empty('방문',(x0+.026,y+.030,0));dm=wood('방문목',(.44,.235,.105),(.31,.15,.06),.9,.62);dm.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=0.;Bp(e,dw,.040,DH-.055,(dw/2,0,.020+(DH-.055)/2),dm,.005)
    for z,h in ((1.44,.86),(.53,.66)): Bp(e,.58,.018,h,(dw/2,-.020,z),bs,.006);Bp(e,.52,.022,h-.06,(dw/2,-.024,z),dm,.010)
    br=mat('문손잡이',(.55,.36,.12),.25,metal=1);cyl(.030,.010,(dw-.060,-.020,1.0),br,(PI/2,0,0),e);TB(bez([(0,0,0),(0,-.045,0),(-.02,-.052,0),(-.11,-.048,0)],16),.010,br,(dw-.060,-.022,1.0),e)
    # 닫힌 문틈으로 새는 빛
    gl=GL('문틈빛',(1,.52,.18),3.6);gap=[B(DW-.06,.004,.012,(DX,y+.006,.020),gl,0),B(.007,.004,DH-.05,(x1-.0235,y+.006,DH/2),gl,0),B(DW-.06,.004,.006,(DX,y+.006,DH-.025),gl,0),*[light((x0+DW*(k+.5)/6,y-.035,.028),None,.09,.03,(1,.60,.26),'POINT') for k in range(6)]];[setattr(o,'visible_glossy',False) for o in gap];_D.update(e=e,gap=gap)
    # 안쪽 방(딸 방과 같은 벽지·장판·이불)
    ix0,ix1,iy=.02,2.45,3.95;pw=_pw();B(ix1-ix0+.2,.1,H,((ix0+ix1)/2,iy+.05,H/2),pw,.001);[B(.1,iy-y-.1,H,(s_,(iy+y+.1)/2,H/2),pw,.001) for s_ in (ix0-.05,ix1+.05)];B(ix1-ix0+.2,iy-y,.06,((ix0+ix1)/2,(iy+y)/2+.05,-.03),_jp(),.001);B(ix1-ix0+.2,iy-y,.06,((ix0+ix1)/2,(iy+y)/2+.08,H+.03),plaster('딸천장',(.72,.68,.60),H=9),.001);B(ix1-ix0,.02,.09,((ix0+ix1)/2,iy-.01,.045),bs,.004)
    bed(.62,2.38,iy-.02,.86,.50,1);teddy(1.02,iy-.40,.515,1.15,rz=-.15);award('그림 잘 그린 상','4학년 1반 최고예요',1.10,1.52,iy,.36,.26);LZ([(.0005,0),(.09,.006),(.150,.045),(.160,.085),(.145,.125),(.06,.155),(.0005,.158)],(1.16,3.15,2.06),mat('갓',(1,.74,.44),.8,emit=2.2),seg=56);rod((1.16,3.15,2.2),(1.16,3.15,H),.004,BK())
    # 창과 커튼
    nightwin(-.95,1.55,.66,1.06,y,wood('밤창틀',(.42,.26,.13),(.30,.16,.07),1.,.5),(-1.03,1.80));sm=sheer('밤속커튼',(.50,.47,.42));cm=fabric('밤커튼',(.33,.115,.085),.5,260);curtain(-1.62,-1.22,.10,2.36,y-.13,cm,5);curtain(-.70,-.47,.10,2.36,y-.13,cm,3.4,2);crod(-1.72,-.44,2.38,y-.13)
    # 소파
    so=fabric('밤소파',(.075,.135,.150),.5,210,.5,.14);pp=fabric('소파선',(.045,.085,.095),.3);sx=-1.02;B(1.42,.76,.20,(sx,1.40,.24),so,.05);B(1.44,.22,.60,(sx,1.72,.56),so,.10);[B(.20,.80,.40,(sx+a,1.38,.40),so,.09) for a in (-.70,.70)]
    for a in (-.305,.305): cushion(.61,.70,.24,(sx+a,1.31,.43),so);cushion(.60,.56,.26,(sx+a,1.55,.70),so,(1.25,0,0))
    pillow(.36,.36,.15,(sx+.42,1.32,.68),fabric('밤쿠션',(.55,.33,.12),.5,240),(1.12,-.1,-.14),.03);[LZ([(.001,0),(.020,0),(.028,.14),(.001,.14)],(sx+a,1.08,0),mat('다리',(.12,.05,.02),.4,coat=.4)) for a in (-.62,.62)]
    # 협탁: 스탠드와 집 전화
    tw=wood('협탁목',(.34,.15,.06),(.20,.08,.03),1.,.32);tx,ty=-.055,1.735;B(.46,.36,.028,(tx,ty,.64),tw,.010);B(.42,.32,.15,(tx,ty,.555),tw,.006);B(.38,.018,.115,(tx,ty-.162,.555),tw,.006);cyl(.011,.018,(tx,ty-.170,.555),br,(PI/2,0,0));B(.40,.30,.022,(tx,ty,.20),tw,.006);[B(.032,.032,.63,(tx+a,ty+b,.315),tw,.007) for a in (-.20,.20) for b in (-.15,.15)];[book(tx-.02,ty,.211+.032*k,.24,.18,.030,.06*(-1)**k,lin(q)) for k,q in enumerate(('#7a4a3a','#4f6a5c'))]
    lx=tx-.125;tlamp(lx,ty,.654,.118,.17);_phone(tx+.115,ty-.05,.654,-.12)
    # 벽: 시계·가족사진·전화번호 달력
    _clock10(.045,1.735,y);framed(_family(),.27,.214,(-.295,y-.018,1.62),wood('사진틀',(.36,.17,.07),(.22,.09,.035)),(.02,-.012,0),.018);_telcal(.055,1.31,y)
    # 바닥 깔개와 슬리퍼
    rug('밤',1.62,1.02,.10,'#6d3a34','#d8bf94','#a9654f');slippers(.98,1.62,(.52,.24,.20),.15)
    # 빛: 스탠드, 밤 기운, 안쪽 방
    light((lx,ty,.93),None,15,.07,(1,.62,.30),'POINT');light((lx,ty-.24,1.10),(lx+.05,y,1.45),4.5,.25,(1,.66,.34));light((-1.4,-2.3,2.4),(-.1,1.8,.9),34,1.8,(.56,.62,1));light((1.4,-1.6,2.4),(.5,1.9,1.1),20,1.2,(1,.78,.54));light((0,-2.4,1.5),(0,1.9,1.),12,2.,(.90,.84,.90))
    light((1.16,3.15,2.02),None,15,.12,(1,.74,.44),'POINT');light((1.02,3.30,2.25),(.60,1.0,0),300,.16,(1,.70,.38));light((1.2,2.6,2.5),(1.2,3.6,.8),26,.8,(1,.80,.56))
def door_at(sh,t):
    """샷 값과 시각 → 열린 정도 0~1"""
    if sh.get('doorstay'): return 1.
    if not sh.get('door'): return 0.
    k=min(1.,max(0.,(t-T0)/(T1-T0)));return k*k*k*(k*(6*k-15)+10)
def tick_night(sh,t):
    k=door_at(sh,t);_D['e'].rotation_euler=(0,0,OPEN*k)
    for o in _D['gap']: o.hide_render=k>.004
TICK=dict(nightliving=tick_night)                          # 무대 이름 → 프레임마다 부를 함수(샷, 초)
# ---------- 2. 딸이 쓰던 방
def daughterroom():
    """딸 방: 조각보 이불 침대, 책상과 스탠드, 상장, 곰 인형, 밤 창"""
    y=1.95;wt=wood('딸창틀',(.62,.50,.36),(.52,.40,.27),1.,.5,wear=.3);room_(_pw(),_jp(),-1.85,1.85,y,base=wt,crown=wt)
    nightwin(-.16,1.55,.86,.98,y,wt,(-.37,1.83),1.5);cm=fabric('딸커튼',(.66,.42,.20),.5,260,.35,.08);curtain(-.86,-.58,.94,2.34,y-.12,cm,4);curtain(.26,.54,.94,2.34,y-.12,cm,4,2);crod(-.92,.60,2.36,y-.12)
    bed(-1.72,.36,y-.03,.80,.50,-1);teddy(.02,y-.42,.515,1.12,rz=.05);teddy(-.24,y-.36,.512,.74,(.62,.50,.38),.22,'#5f8075')
    desk(.90,y-.01);tlamp(.70,y-.16,.717,.105,.15,(.36,.46,.40),2.2,.16);award('그림 잘 그린 상','4학년 1반 최고예요',.98,1.68,y,.31,.225);award('책 많이 읽은 상','3학년 2반 최고예요',.98,1.36,y,.28,.20,1);pic(_family(),.17,.135,(-1.02,y-.004,1.62),(0,.03,0),name='사진')
    fchair(1.14,1.16,.35,fabric('딸의자',(.55,.27,.20),.4),wood('의자목',(.46,.27,.13),(.32,.17,.07)),.42,.36,.36)
    rug('딸',1.56,1.10,-.04,'#cfae86','#a45a4c','#f0e2c4')
    light((.70,y-.16,1.00),None,11,.07,(1,.68,.38),'POINT');light((0,.5,2.5),(0,1.0,0),46,.9,(1,.82,.58));light((.4,-2.2,2.4),(0,1.9,1.),66,1.8,(1,.86,.68));light((-1.2,-1.6,2.3),(-.6,1.8,1.),26,1.2,(.82,.82,1));light((-1.2,1.0,2.3),(-1.0,1.9,1.),7,.6,(1,.78,.50))
# ---------- 조명표·앞자락·점검
LOOK=dict(
 nightliving=dict(set=_1,emit=1,L=_L(-1,19,(1,.80,.60),(.62,.68,1),low=5.,fill=6.5,floor=1.8,rims=(((-1.2,1.1,2.0),34,.7,(.50,.60,1)),((.95,1.25,1.9),36,.5,(1,.66,.34))),pool=11,pc=(1,.80,.58))),
 daughterroom=dict(set=_1,emit=1,L=_L(1,20,(1,.84,.66),(.96,.90,.92),rims=(((1.1,1.0,2.0),32,.6,(1,.74,.46)),((-1.1,1.1,2.1),26,.7,(.66,.74,1))),pool=14,pc=(1,.86,.66))))
FRONT=dict(nightliving=(-1,(.040,.016,.012),.020,.010),daughterroom=(-1,(.10,.055,.030),.018,.010))
def front(n,ca,SC,E,frame_): sets_in.FRONT.update(FRONT);sets_in.front(n,ca,SC,E,frame_)
NAMES=tuple(LOOK)
PAIR=dict(nightliving=('rabbit','deer'),daughterroom=('rabbit','deer'))
def shots(n):
    """점검 샷: full 둘 · mid 하나 · close 하나 (밤 거실은 문이 열리는 샷을 덧붙인다)"""
    a,b=PAIR[n];A=dict(c=a,a='idle',wear='pajama',x=-.36,turn=25);Z=dict(c=b,a='idle',wear='cardigan',x=.36,turn=-18);k=dict(doorstay=1) if n=='nightliving' else {}
    return [dict(set=n,dur=3,frame='full',**k,cast=[A,Z]),dict(set=n,dur=3,frame='mid',cast=[A if n=='nightliving' else dict(A,x=0,turn=0)]),dict(set=n,dur=3,frame='close',**k,cast=[Z if n=='nightliving' else dict(Z,x=0,turn=0)])]+([dict(set=n,dur=3,frame='wide',door=1,cx=.08,cast=[A])] if n=='nightliving' else [])
if __name__=='__main__':
    import json,subprocess
    A=sys.argv;w=A[2] if len(A)>2 else '480';J='/tmp/setnight.json';S=[q for n in NAMES for q in shots(n)];json.dump(S,open(J,'w'));R=[]
    for k,q in enumerate(S):
        for f in ((5,15,25,45) if q.get('door') else (45,)): subprocess.run(['flock','/tmp/render.lock',sys.executable,'film.py',J,str(k),'/tmp/sn','--test',str(f),w],check=True);R.append(cv2.imread(f'/tmp/sn/t{k}_{f}.png')[...,:3])
    while len(R)%5: R.append(R[0]*0)
    cv2.imwrite(A[1],np.vstack([np.hstack(R[i:i+5]) for i in range(0,len(R),5)]),[1,92])
