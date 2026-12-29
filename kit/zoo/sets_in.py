"""실내 무대 추가분 — clinic 진료실 · ward 병원 대기 복도 · kitchen 부엌 · saju 철학관 · norae 노래방 · bank 은행 창구 · cafe 커피숍 · sangyeon 상견례 방 · jjim 찜질방
단위 m. 배우는 y 0 근처, 카메라는 y -3 쯤. full 에서 보이는 반폭 ≈ .241×(3.04+y)(뒷벽 y 2.3 이면 ±1.29). 배우가 |x|<.5 를 가리니 이야기 소품은 양옆과 머리 위 z 1.7~2.3 에 둔다.
재질·창문·가구 함수는 sets.py 것을 쓴다(그 파일은 고치지 않는다). 조명표 LOOK 과 앞자락 front 는 film.py 가 읽는다.
점검판: python3 sets_in.py 출력.jpg 무대[+무대][,폭[,번호+번호[,동물]]] → shots() 의 샷을 film.py --test 로 그려 나란히 붙인다"""
import sys,os
from zoo import *
import sets
from sets import *
from sets import _E,_peony
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/fonts/');PI=math.pi
def lin(c):
    """'#rrggbb' 또는 0~255 → 선형값"""
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in (1,3,5)]
    return tuple(float(v) for v in (np.array(c[:3])/255.)**2.2*.9)
class Cv:
    """그림판(두 배로 그려 줄인다). 좌표는 픽셀, 색은 '#rrggbb'"""
    def __init__(s,w,h,bg='#ffffff'): s.w,s.h=w,h;s.i=Image.new('RGB',(w*2,h*2),bg);s.d=ImageDraw.Draw(s.i)
    def r(s,x0,y0,x1,y1,c,rad=0,o=None,w=1): s.d.rounded_rectangle([x0*2,y0*2,x1*2,y1*2],rad*2,fill=c,outline=o,width=int(w*2))
    def e(s,x,y,rx,ry,c,o=None,w=1): s.d.ellipse([(x-rx)*2,(y-ry)*2,(x+rx)*2,(y+ry)*2],fill=c,outline=o,width=int(w*2))
    def l(s,p,c,w=2): s.d.line([(a*2,b*2) for a,b in p],fill=c,width=max(1,int(w*2)),joint='curve')
    def p(s,p,c): s.d.polygon([(a*2,b*2) for a,b in p],fill=c)
    def a(s,x,y,rx,ry,a0,a1,c,w=2): s.d.arc([(x-rx)*2,(y-ry)*2,(x+rx)*2,(y+ry)*2],a0,a1,fill=c,width=int(w*2))
    def t(s,x,y,m,size,c,an='mm',wt='Bold'): s.d.text((x*2,y*2),m,font=ImageFont.truetype(FD+'Pretendard-%s.otf'%wt,int(size*2)),fill=c,anchor=an)
    def blur(s,k): s.i=s.i.filter(ImageFilter.GaussianBlur(k*2));s.d=ImageDraw.Draw(s.i)
    def out(s,k=.9): return (np.asarray(s.i.resize((s.w,s.h),Image.LANCZOS),'f')/255.)**2.2*k
# ---------- 모양
def at(o,loc=(0,0,0),rot=None,par=None):
    o.location=loc
    if rot is not None: o.rotation_euler=rot
    if par: o.parent=par
    return o
def Bp(par,w,d,h,loc,m,r=.008,rot=None): return at(B(w,d,h,loc,m,r),loc,rot,par)
def LZ(prof,loc,m,rot=None,par=None,seg=40,s=1.): v,f=lathe(prof,seg);return at(add_mesh('lz',v*s,f,m),loc,rot,par)
def cyl(r,h,loc,m,rot=None,par=None,seg=36,b=.004): b=min(b,r*.4,h*.4);return LZ([(.0005,0),(r-b,0),(r,b),(r,h-b),(r-b,h),(.0005,h)],loc,m,rot,par,seg)
def TB(p,r,m,loc=(0,0,0),par=None,seg=10): p=np.array(p,float);v,f=tube(p,np.full(len(p),r) if np.isscalar(r) else np.array(r),seg);return at(add_mesh('tb',v,f,m),loc,None,par)
def rod(a,b,r,m,par=None): return TB([a,(np.array(a)+np.array(b))/2,b],r,m,par=par)
def ring(R,r,loc,m,rot=None,par=None,n=48): t=np.linspace(0,2*PI,n);v,f=tube(np.c_[R*np.cos(t),R*np.sin(t),0*t],np.full(n,r),8,cap=False);return at(add_mesh('rg',v,f,m),loc,rot,par)
def boxes(L,m,bev=.002,loc=(0,0,0),rot=None,par=None):
    """[(w,d,h,(x,y,z))] 여러 상자를 한 덩어리로(창살·블라인드·타일). 나뭇결 속성도 적는다"""
    C=np.array([(a,b,c) for a in (-.5,.5) for b in (-.5,.5) for c in (-.5,.5)]);F0=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3));V=[];F=[];Q=[];R=np.random.default_rng(len(L))
    for i,(w,d,h,c) in enumerate(L):
        v=C*np.array([w,d,h]);V.append(v+np.array(c));F+=[tuple(8*i+k for k in f) for f in F0];l=int(np.argmax((w,d,h)));Q.append(v[:,[(l+2)%3,l,(l+1)%3]]+R.uniform(-3,3,3))
    o=add_mesh('bx',np.concatenate(V),F,m,smooth=False);n=8*len(L)
    for k,x in (('gc',np.concatenate(Q)),('hs',np.full((n,3),9.))): a=o.data.attributes.new(k,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',x.astype('f').ravel())
    if bev: md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=2;md.limit_method='NONE'
    return at(o,loc,rot,par)
def bits(P,r,m,loc=(0,0,0),par=None,sq=(1,1,1),seg=10):
    """작은 알갱이 여럿(반찬·구슬·과일)"""
    t=np.linspace(0,PI,7);v0,f0=lathe(np.c_[np.sin(t)+1e-3,-np.cos(t)],seg);P=np.array(P,float);r=np.broadcast_to(np.array(r,float),(len(P),));n=len(v0);V=(v0[None]*np.array(sq)*r[:,None,None]+P[:,None]).reshape(-1,3)
    return at(add_mesh('bits',V,[tuple(k+n*i for k in f) for i in range(len(P)) for f in f0],m),loc,None,par)
def blades(loc,n,L,w,m,seed=1,spread=.4,droop=.5,par=None,tw=0.):
    """잎 여러 장(난초·산세베리아·벼 이삭 모양). droop 처짐, tw 물결"""
    R=np.random.default_rng(seed);K=14;t=np.linspace(0,1,K);V=[];F=[]
    for i in range(n):
        a=R.uniform(0,6.28);l=L*R.uniform(.65,1.);sp=spread*R.uniform(.3,1);c=np.c_[np.cos(a)*sp*t**1.4*l,np.sin(a)*sp*t**1.4*l,t*l-droop*sp*t**2.6*l*1.3];c[:,:2]+=R.normal(size=2)*w*.8
        W=w*np.sin(PI*np.clip(t*.86+.12,0,1))**.7*(1+tw*np.sin(t*20+i));sd=np.array([-np.sin(a+.5),np.cos(a+.5),0]);b=len(V)*K*3;V.append(np.concatenate([c+sd*W[:,None],c-np.array([0,0,.25*w]),c-sd*W[:,None]]));F+=[(b+k+K*j,b+k+1+K*j,b+k+1+K*(j+1),b+k+K*(j+1)) for j in (0,1) for k in range(K-1)]
    return at(add_mesh('bl',np.concatenate(V),F,m),loc,None,par)
# ---------- 재질
def ax_(g,axis):
    """벽 방향에 맞춘 평면 좌표. xz 뒷벽 · yz 옆벽 · xy 바닥"""
    o=g.t.nodes.new('ShaderNodeSeparateXYZ');g.p(o.inputs[0],g.n('TexCoord',3));x,y,z=o.outputs;u,v=dict(xz=(x,z),yz=(y,z),xy=(x,y))[axis];return g.n('CombineXYZ',X=u,Y=v)
def grime(g,c,H):
    z=g.f('ADD',g.n('SeparateXYZ',2,Vector=g.n('TexCoord',3)),H/2);return g.mix(1.,c,g.gray(g.f('MULTIPLY',g.rng(z,0.,.6,.72,1.),g.rng(z,H,H-.45,.82,1.))),'MULTIPLY'),z
def plaster(name,a,low=None,rail=1.,H=2.6,rough=.85,mot=.12,bump=.25,sc=1.6):
    """페인트·회벽: 손때와 롤러 자국, rail 아래는 low 색"""
    m=mat(name,a,rough);g=G(m);ob=g.n('TexCoord',3);c,z=grime(g,a,H)
    if low: c=g.mix(g.f('LESS_THAN',z,rail),c,g.mix(1.,low,g.gray(g.rng(z,0,.35,.78,1.)),'MULTIPLY'))
    c=g.mix(1.,c,g.gray(g.rng(g.noise(ob,sc,4,.4),.3,.7,1-mot,1+mot*.6)),'MULTIPLY');g.p(g.b['Base Color'],c);g.bump(g.noise(ob,150,2),bump,.008);return m
def tile(name,a,b,w,h,axis='xz',grout=(.30,.28,.25),gs=.004,off=0.,rough=.25,coat=.3,fleck=0.,mot=.08):
    """타일·데코타일·벽돌: 장마다 색이 조금씩 다르고 줄눈이 파였다"""
    m=mat(name,a,rough,coat=coat);g=G(m);ob=g.n('TexCoord',3);v=ax_(g,axis);br=g.t.nodes.new('ShaderNodeTexBrick');br.offset=off;g.p(br.inputs['Vector'],v)
    for k,x in dict(Color1=(*a,1),Color2=(*b,1),Mortar=(*grout,1),Scale=1.,**{'Mortar Size':gs,'Mortar Smooth':.2,'Brick Width':w,'Row Height':h}).items(): br.inputs[k].default_value=x
    c=g.mix(1.,br.outputs[0],g.gray(g.rng(g.noise(ob,2.2,4),.3,.7,1-mot,1+mot*.5)),'MULTIPLY')
    if fleck: c=g.mix(1.,c,g.gray(g.rng(g.noise(ob,170,1),.38,.62,1-fleck,1+fleck*.6)),'MULTIPLY')
    g.p(g.b['Base Color'],c);g.p(g.b['Roughness'],g.f('ADD',g.f('MULTIPLY',br.outputs[1],.4),g.rng(g.noise(ob,3,3),.3,.7,rough-.05,rough+.14)));g.bump(br.outputs[1],-.6,.004);return m
def paint(name,a,rough=.45,coat=.15,mot=.10,sc=5.):
    """칠한 가구·플라스틱: 손때 얼룩"""
    m=mat(name,a,rough,coat=coat);g=G(m);ob=g.n('TexCoord',3);n=g.noise(ob,sc,4);g.p(g.b['Base Color'],g.mix(1.,a,g.gray(g.rng(n,.3,.7,1-mot,1+mot*.5)),'MULTIPLY'));g.p(g.b['Roughness'],g.rng(n,.3,.7,rough+.08,rough-.06));return m
def steel(name='스텐',a=(.52,.52,.51),rough=.28,brush=(3,3,160)):
    m=mat(name,a,rough,metal=1);g=G(m);n=g.noise(g.map(g.n('TexCoord',3),brush),1.,2);g.p(g.b['Roughness'],g.rng(n,.3,.7,rough-.07,rough+.12));g.bump(n,.06,.004);return m
def film_(name,c,k=.25,rough=.1):
    """유리·아크릴·비닐: 굴절 없이 비치는 막(계산이 빠르다). k 가 클수록 뿌옇다"""
    m=mat(name,c,rough,coat=.5);t=m.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=k;t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(t.nodes['Principled BSDF'].outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
def leafm(a=(.030,.105,.030),b=(.085,.19,.050)):
    m=mat('잎2',a,.42,coat=.2);g=G(m);g.p(g.b['Base Color'],g.mix(g.rng(g.noise(g.n('TexCoord',3),12,4),.35,.7),a,b));return m
GL=lambda n,c,e: mat(n,c,.9,emit=e)
CR=lambda: mat('크롬',(.62,.62,.62),.16,metal=1)
BK=lambda: mat('검정플',(.022,.022,.025),.42,coat=.2)
def room_(wall,floor,xl,xr,dp,H=2.6,side=None,ceil=None,base=None,crown=None,bh=.10):
    """방 껍데기: 뒷벽 y=dp, 옆벽 x=xl·xr. side 는 (왼쪽, 오른쪽) 재질"""
    xc=(xl+xr)/2;W=xr-xl;sl,sr=side or (wall,wall);D=dp+4.2;ym=dp-D/2;B(W+.2,.1,H,(xc,dp+.05,H/2),wall,.001);B(.1,D,H,(xl-.05,ym,H/2),sl,.001);B(.1,D,H,(xr+.05,ym,H/2),sr,.001)
    B(W+.2,D,.06,(xc,ym,-.03),floor,.001);B(W+.2,D,.06,(xc,ym,H+.03),ceil or plaster('천장2',(.70,.68,.63),H=9),.001)
    if base: B(W,.02,bh,(xc,dp-.01,bh/2),base,.005);[B(.02,D,bh,(x,ym,bh/2),base,.005) for x in (xl+.01,xr-.01)]
    if crown: B(W,.045,.055,(xc,dp-.022,H-.028),crown,.012);[B(.045,D,.055,(x,ym,H-.028),crown,.012) for x in (xl+.022,xr-.022)]
def lamp_panel(x,y,H,w,d,c,e,fr=None): """천장 평판등""";quad(w,d,(x,y,H-.012),GL('등판',c,e),(PI/2,0,0));fr=fr or paint('등틀',(.62,.62,.60));[B(a,b,.02,(x+i,y+j,H-.01),fr,.003) for a,b,i,j in ((w+.05,.03,0,d/2),(w+.05,.03,0,-d/2),(.03,d,w/2,0),(.03,d,-w/2,0))]
def pic(im,w,h,loc,rot=(0,0,0),emit=0.,rough=.55,coat=0.,curl=0.,name='판'): return quad(w,h,loc,imgmat(name,im,rough,coat,emit),rot,curl)
def framed(im,w,h,loc,fm,rot=(0,0,0),t=.022,rough=.45,coat=.5,emit=0.):
    e=empty('fr',loc);e.rotation_euler=rot
    for a,b,c,d in ((0,h/2+t/2,w+2*t,t),(0,-h/2-t/2,w+2*t,t),(-w/2-t/2,0,t,h),(w/2+t/2,0,t,h)): Bp(e,c,.026,d,(a,0,b),fm,.005)
    pic(im,w,h,(0,-.002,0),(0,0,0),emit,rough,coat).parent=e;return e
def blind(x,z,w,h,y,m,ang=.6,n=None):
    """가로 블라인드(각도 조금씩 어긋남, 끈 두 줄)"""
    n=n or int(h/.034);R=np.random.default_rng(3);V=[];F=[]
    for i in range(n):
        a=ang+R.normal()*.03;zz=z+h/2-(i+.5)*h/n;sg=R.normal()*.0015
        for j,xx in enumerate(np.linspace(-w/2,w/2,5)):
            for s_ in (-1,0,1): V.append((x+xx,y+s_*.0125*math.cos(a),zz-s_*.0125*math.sin(a)+(.0018 if s_==0 else 0)+sg*(1-(2*xx/w)**2)))
        b=i*15;F+=[(b+3*j+k,b+3*j+k+1,b+3*j+k+4,b+3*j+k+3) for j in range(4) for k in (0,1)]
    add_mesh('blind',np.array(V),F,m);B(w+.02,.035,.03,(x,y,z+h/2+.012),m,.005);[rod((x+a*w*.34,y-.014,z+h/2),(x+a*w*.34,y-.014,z-h/2),.0012,m) for a in (-1,1)]
    rod((x+w*.44,y-.03,z+h/2),(x+w*.44,y-.035,z-h*.15),.0015,m);cyl(.006,.03,(x+w*.44,y-.035,z-h*.15-.03),m)
def changho(x,z,w,h,y,fm,cx=4,cz=7,e=1.6,col=(1,.80,.52),shadow=None,par=None):
    """한지 창호문: 섬유 결이 비치는 종이 + 띠살. shadow='bamboo' 이면 댓잎 그림자"""
    N=(int(360*w/h),360) if w<h else (360,int(360*h/w));R=np.random.default_rng(int(abs(x)*100)+3);c=Cv(N[0],N[1],'#fff6e6')
    for k in range(260): a=R.uniform(0,PI);p=R.uniform(0,1,2)*N;L=R.uniform(4,16);c.l([(p[0],p[1]),(p[0]+L*math.cos(a),p[1]+L*math.sin(a)+2)],('#f3e6cd','#fffdf6','#ead9ba')[k%3],.7)
    if shadow:
        for k in range(3):
            x0=N[0]*(.25+.28*k)+R.uniform(-8,8);c.l([(x0,N[1]),(x0+18,N[1]*.12)],'#cdb48a',3.2)
            for j in range(11): yy=N[1]*(.15+.07*j)+R.uniform(-6,6);xx=x0+18*(1-yy/N[1]);s_=(-1)**j;L=R.uniform(26,48);c.p([(xx,yy),(xx+s_*L*.5,yy+L*.12-3),(xx+s_*L,yy+L*.5),(xx+s_*L*.45,yy+L*.3)],'#d3bb92')
        c.blur(2.2)
    im=c.out(1.)*np.array(col);yy,xx=np.mgrid[0:1:N[1]*1j,0:1:N[0]*1j];im=im*(1-.38*((xx-.5)**2+(yy-.45)**2)*1.6)[...,None];o=pic(im,w-.05,h-.05,(x,y,z),emit=e,name='한지');o.parent=par
    t=.045;L=[(w,.035,t,(0,-.012,h/2-t/2)),(w,.035,t*1.5,(0,-.012,-h/2+t*.75)),(t,.034,h,(-w/2+t/2,-.012,0)),(t,.034,h,(w/2-t/2,-.012,0))]+[(.011,.018,h-.06,((k/cx-.5)*(w-2*t),-.010,0)) for k in range(1,cx)]+[(w-.06,.020,.011,(0,-.011,(k/cz-.5)*(h-2*t))) for k in range(1,cz)];boxes(L,fm,.0015,(x,y,z),par=par)
def rclock(x,z,y,R_=.15,c='#c9ccc8'):
    """둥근 벽시계(숫자 네 개)"""
    v=Cv(300,300,'#f4f2ea')
    for k in range(60): a=k*PI/30;r0=.80 if k%5==0 else .88;v.l([(150+148*q*math.cos(a),150+148*q*math.sin(a)) for q in (r0,.94)],'#2a2a2a',4 if k%5==0 else 1.2)
    for s,x_,y_ in (('12',150,58),('3',240,150),('6',150,242),('9',58,150)): v.t(x_,y_,s,36,'#222222')
    for a,L,w in ((-2.45,.44,8),(-.30,.66,5)): v.l([(150-14*math.cos(a),150-14*math.sin(a)),(150+148*L*math.cos(a),150+148*L*math.sin(a))],'#1c1c1c',w)
    v.l([(150,150),(172,262)],'#b3261e',2);v.e(150,150,7,7,'#1c1c1c');n=48;t=np.linspace(0,2*PI,n,endpoint=False);P=np.c_[np.cos(t),0*t,np.sin(t)];o=add_mesh('face',np.r_[P*R_,[[0,0,0]]],[(i,(i+1)%n,n) for i in range(n)],imgmat('시계판',v.out(),.4,.6),smooth=False);setuv(o,np.r_[P[:,[0,2]]*.5+.5,[[.5,.5]]]);o.location=(x,y-.035,z)
    LZ([(R_-.004,.0),(R_+.022,0),(R_+.022,.030),(R_+.010,.040),(R_-.004,.036)],(x,y,z),paint('시계테',lin(c),.35,.4),(PI/2,0,0),seg=64)
def wcal(x,z,y,w=.34,h=.48,seed=0,rot=(0,0,0),tint='#7fa07a'):
    """벽걸이 큰 숫자 달력(위는 풍경 그림, 동그라미 친 날)"""
    c=Cv(420,600,'#f1ede2');c.r(0,0,420,190,'#bcd0d8')
    for k,(b,q) in enumerate(((95,'#93adb0'),(125,tint),(152,'#4f7350'))): c.p([(0,190)]+[(i*21,b+16*math.sin(i*.55+k*2+seed)+7*math.sin(i*1.7+k)) for i in range(21)]+[(420,190)],q)
    c.e(330,48,20,20,'#e9b45e');c.t(30,222,str(1+seed%12),44,'#333333','lm');c.l([(14,250),(406,250)],'#8a8a80',2)
    for d in range(1,31): k=d+1+seed%5;x_,y_=k%7,k//7;c.t(40+x_*57,282+y_*62,str(d),33,'#b3261e' if x_==0 else '#2f5c9b' if x_==6 else '#262626')
    c.e(40+3*57,282+2*62,26,24,None,'#c8352c',3);e=empty('cal',(x,y,z));e.rotation_euler=rot;pic(c.out(),w,h,(0,-.012,0),curl=.03).parent=e;Bp(e,w+.01,.012,.018,(0,-.012,h/2),mat('철',(.45,.44,.42),.3,metal=1),.004);cyl(.004,.02,(0,-.0,h/2+.03),CR(),(PI/2,0,0),e)
# ---------- 살림살이
def mug(x,y,z,col,rz=0.,tea=(.10,.035,.010),s=1.,par=None):
    e=empty('mug',(x,y,z));e.rotation_euler=(0,0,rz);e.scale=(s,)*3;e.parent=par;m=mat('머그',col,.25,coat=.7);LZ([(.001,0),(.034,0),(.038,.005),(.040,.088),(.041,.092),(.037,.092),(.035,.078),(.001,.078)],(0,0,0),m,par=e);LZ([(.0005,.079),(.035,.079)],(0,0,0),mat('차물',tea,.06,coat=.6),par=e);a=np.linspace(-1.5,1.5,14);TB(np.c_[.036+.028*np.cos(a),0*a,.045+.026*np.sin(a)],.0055,m,par=e);return e
def papercup(x,y,z,s=1.,tea=(.22,.10,.035)): m=mat('종이컵',(.76,.73,.67),.6);LZ([(.001,0),(.024,0),(.034,.074),(.0355,.076),(.034,.078),(.032,.070),(.001,.070)],(x,y,z),m,s=s,seg=32);LZ([(.0005,.0705),(.0325,.0705)],(x,y,z),mat('믹스',tea,.10,coat=.5),s=s,seg=32);LZ([(.0292,.036),(.0312,.052),(.0308,.052),(.0290,.036)],(x,y,z),mat('컵무늬',lin('#b5643c'),.6),s=s,seg=32)
def mixcoffee(x,y,z,rz=0.):
    """봉지 커피 상자(상표 없음): 노란 막대가 꽂혀 있다"""
    e=empty('mix',(x,y,z));e.rotation_euler=(0,0,rz);c=Cv(260,200,'#e8b22e');c.r(0,130,260,200,'#6b3a1c');c.e(130,78,44,34,'#fbf3e0');c.e(130,78,34,25,'#7a4522');c.a(178,78,18,16,-80,80,'#fbf3e0',7);c.l([(112,34),(118,24),(112,14)],'#fff3d0',4);c.l([(140,34),(146,24),(140,14)],'#fff3d0',4);Bp(e,.17,.085,.13,(0,0,.065),paint('커피갑',lin('#d9a227'),.5),.003);pic(c.out(),.166,.127,(0,-.0435,.065)).parent=e
    m=paint('커피막대',lin('#e9b93a'),.4);R=np.random.default_rng(2)
    for k in range(9): Bp(e,.015,.004,.15,(-.066+.0165*k,-.01+.012*(k%3),.125+R.uniform(0,.02)),m,.0015,(0,R.uniform(-.14,.14),R.uniform(-.4,.4)))
def thermos(x,y,z,col=(.40,.045,.045),s=1.):
    """보온병: 손잡이 달린 옛 모양, 꽃무늬 띠"""
    e=empty('th',(x,y,z));e.scale=(s,)*3;b=paint('보온병',col,.28,.6);LZ([(.001,0),(.060,0),(.066,.008),(.066,.215),(.060,.235),(.040,.250),(.001,.25)],(0,0,0),b,par=e);LZ([(.0665,.012),(.0675,.014),(.0675,.030),(.0665,.032)],(0,0,0),CR(),par=e);LZ([(.0665,.198),(.0675,.200),(.0675,.212),(.0665,.214)],(0,0,0),CR(),par=e);LZ([(.041,.246),(.041,.30),(.036,.312),(.001,.314)],(0,0,0),mat('뚜껑',(.74,.70,.62),.3,coat=.5),par=e)
    a=np.linspace(-1.35,1.35,16);TB(np.c_[.052+.062*np.cos(a),0*a,.135+.082*np.sin(a)],.0075,BK(),par=e);wh=mat('꽃잎',(.78,.70,.62),.5);bits([(.066*math.sin(t0+.11*math.cos(q)),-.066*math.cos(t0+.11*math.cos(q)),.115+.014*math.sin(q)+zz) for t0,zz in ((-.45,.03),(.15,-.03),(.75,.035)) for q in np.arange(5)*1.2566],.0075,wh,par=e);bits([(.068*math.sin(t0),-.068*math.cos(t0),.115+zz) for t0,zz in ((-.45,.03),(.15,-.03),(.75,.035))],.005,mat('꽃술',(.75,.45,.08),.5),par=e)
def bowl(x,y,z,r,h,m,food=None,seed=0,n=26,br=.13,par=None):
    """그릇 + 소복한 음식. food=[색…]"""
    LZ([(.001,0),(r*.45,0),(r*.5,h*.10),(r*.86,h*.55),(r,h),(r*.97,h*1.02),(r*.80,h*.5),(.001,h*.35)],(x,y,z),m,par=par)
    if food:
        R=np.random.default_rng(seed);a=R.uniform(0,6.28,n);q=np.sqrt(R.random(n))*r*.80;P=np.c_[q*np.cos(a),q*np.sin(a),h*.80+(1-(q/r)**2)*h*.38]
        for k,c in enumerate(food): bits(P[k::len(food)],r*br*R.uniform(.75,1.2,len(P[k::len(food)])),mat('찬%d'%k,lin(c),.38,coat=.35),(x,y,z),par,(1.25,.9,.62),8)
def book(x,y,z,w,d,h,rz,col,tie=False):
    e=empty('bk',(x,y,z));e.rotation_euler=(0,0,rz);c=paint('책표지',col,.7,0,.16,14);Bp(e,w,d,.003,(0,0,.0015),c,.001);Bp(e,w,d,.003,(0,0,h-.0015),c,.001);Bp(e,.003,d,h,(-w/2,0,h/2),c,.001);Bp(e,w-.006,d-.006,h-.005,(-.002,0,h/2),paint('속지',(.66,.60,.46),.9,0,.2,60),.001)
    if tie:
        pic(Cv(40,120,'#efe6cf').out(),.028,.10,(w*.28,-d*.12,h+.0008),(-PI/2,0,0)).parent=e
        for k in range(5): Bp(e,.010,.0016,h+.002,(-w/2+.005,(k/4-.5)*d*.84,h/2),mat('실',(.60,.10,.07),.8),.0004)
def tissue(x,y,z,rz=0.,col='#7fb0a6'):
    e=empty('ts',(x,y,z));e.rotation_euler=(0,0,rz);c=Cv(230,70,col);[c.e(12+k*26,35+12*(-1)**k,8,8,'#f0e6d2') for k in range(9)];Bp(e,.23,.115,.065,(0,0,.0325),paint('휴지갑',lin(col),.6),.004);pic(c.out(),.228,.063,(0,-.0583,.0325)).parent=e
    o=cloth_grid(-.05,.05,0,.08,lambda P:np.c_[P[:,0]*(.45+6*P[:,1]),.016*np.sin(P[:,0]*70)+.10*P[:,1]*np.sin(P[:,0]*30+1),P[:,1]*(1-.4*np.abs(P[:,0]*14)**2*.5)],mat('휴지',(.80,.79,.76),.9),26);o.location=(0,0,.062);o.parent=e
def fchair(x,y,rz,sm,fm,h=.45,bh=.46,w=.42,arms=False,z=0.):
    """나무·쇠 의자(방석과 등받이). rz=0 이면 앞(-y)을 본다"""
    e=empty('ch',(x,y,z));e.rotation_euler=(0,0,rz);Bp(e,w,.42,.05,(0,0,h),sm,.022);Bp(e,w-.02,.40,.022,(0,0,h-.034),fm,.008);[Bp(e,.032,.032,h-.03,(a*(w/2-.03),b,(h-.03)/2),fm,.006) for a in (-1,1) for b in (-.17,.17)]
    for a in (-1,1): Bp(e,.030,.026,bh+.04,(a*(w/2-.03),.205,h+bh/2),fm,.007,(-.10,0,0))
    Bp(e,w-.05,.040,bh*.58,(0,.222,h+bh*.70),sm,.018,(-.10,0,0));Bp(e,w-.05,.016,.03,(0,.19,h*.45),fm,.005)
    if arms: [Bp(e,.035,.36,.028,(a*(w/2+.005),.01,h+.20),fm,.008) for a in (-1,1)];[Bp(e,.028,.028,.20,(a*(w/2+.005),-.14,h+.10),fm,.006) for a in (-1,1)]
    return e
def bangseok(x,y,rz,col,z=0.,w=.52,trim=(.62,.46,.20)):
    """방석: 비단 겉감 + 가장자리 선 + 가운데 자수"""
    cushion(w,w,.10,(x,y,z+.045),fabric('방석',col,.6,300,.3,.14),(0,0,rz));t=np.linspace(0,2*PI,90);c,s_=np.cos(t),np.sin(t);p=np.c_[np.sign(c)*np.abs(c)**(2/3.2)*w*.5,np.sign(s_)*np.abs(s_)**(2/3.2)*w*.5,0*t];v,f=tube(p,np.full(90,.007),8,cap=False);at(add_mesh('pi',v,f,fabric('선단',trim,.5)),(x,y,z+.045),(0,0,rz))
def tv(x,z,w,h,y,im,e=1.1,rot=(0,0,0)):
    a=empty('tv',(x,y,z));a.rotation_euler=rot;Bp(a,w+.03,.05,h+.03,(0,0,0),BK(),.008);pic(im,w,h,(0,-.0275,0),emit=e,name='화면').parent=a;return a
def led(t,w,h,loc,col='#ff3b24',e=3.,rot=(0,0,0),sz=.8,fr=True):
    """점등 숫자판"""
    c=Cv(int(200*w/h),200,'#0a0505');c.t(100*w/h,104,t,200*sz,col,wt='ExtraBold');E_=empty('led',loc);E_.rotation_euler=rot;pic(c.out(1.),w,h,(0,-.022,0),emit=e,name='숫자판').parent=E_
    if fr: Bp(E_,w+.03,.04,h+.03,(0,0,0),BK(),.006)
    return E_
def pendant(x,y,z,H,prof,m,e=2.,cc=(1,.74,.42),s=1.):
    """늘어뜨린 갓등. z 는 갓 아래 끝"""
    LZ(prof,(x,y,z),m,s=s,seg=64);rod((x,y,z+prof[-1][1]*s),(x,y,H),.003,BK());cyl(.045,.02,(x,y,H-.02),BK());t=np.linspace(0,PI,10);LZ(np.c_[np.sin(t)*.032+.0004,.05-np.cos(t)*.032],(x,y,z),GL('전구',cc,e*4))
def slipper_row(L,col,rack=None): [slippers(x,y,col,r) for x,y,r in L]
def pot2(x,y,z,r,h,col,rim=True): LZ([(.001,0),(r*.72,0),(r*.76,.01),(r,h-.02),(r*1.06,h-.018),(r*1.06,h),(r*.94,h),(r*.92,h-.03),(.001,h-.03)],(x,y,z),paint('화분2',col,.5,.3,.2,9));LZ([(.0005,h-.028),(r*.92,h-.028)],(x,y,z),fabric('흙2',(.05,.03,.018),0,60,1.))
def sansevieria(x,y,z,s=1.,col=(.42,.20,.11)):
    pot2(x,y,z,.13*s,.22*s,col);m=mat('산세',(.05,.13,.05),.4,coat=.25);g=G(m);w=g.t.nodes.new('ShaderNodeTexWave');w.bands_direction='Z';w.inputs['Scale'].default_value=16/s;w.inputs['Distortion'].default_value=6;g.p(w.inputs['Vector'],g.n('TexCoord',3));g.p(g.b['Base Color'],g.mix(g.rng(w.outputs[1],.3,.7),(.030,.080,.034),(.15,.24,.11)));blades((x,y,z+.18*s),13,.62*s,.034*s,m,4,.20,.0,tw=.04)
def orchid(x,y,z,s=1.,pot=(.60,.62,.58)):
    pot2(x,y,z,.075*s,.15*s,pot);blades((x,y,z+.13*s),22,.44*s,.0075*s,leafm((.028,.085,.022),(.06,.14,.035)),6,1.05,.55)
def sunpatch(src,tgt,e,col,w=.16,h=.20,nx=2,nz=3,bar=.014,d=.35,r=.012):
    """창 모양 햇살: 작은 점광 앞에 창살 틀(카메라에는 안 보임)을 세워 바닥에 창 그림자를 떨어뜨린다"""
    a=Vector(src);v=(Vector(tgt)-a).normalized();l=bpy.data.lights.new('l','SPOT');l.energy=e;l.color=col;l.shadow_soft_size=r;l.spot_size=.95;l.spot_blend=.05;q=v.to_track_quat('-Z','Y').to_euler();o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=a;o.rotation_euler=q;W=.9
    L=[(W,.004,W,(s_*(w/2+W/2),0,0)) for s_ in (-1,1)]+[(w,.004,W,(0,0,s_*(h/2+W/2))) for s_ in (-1,1)]+[(bar,.004,h,((k/nx-.5)*w,0,0)) for k in range(1,nx)]+[(w,.004,bar,(0,0,(k/nz-.5)*h)) for k in range(1,nz)]
    g=boxes([(a_,c_,b_,(x,z_,y_)) for a_,b_,c_,(x,y_,z_) in L],BK(),0,a+v*d,q);g.visible_camera=False;g.visible_glossy=False;g.visible_diffuse=False
# ---------- 1. 진료실
def _xray():
    c=Cv(560,420,'#0c1620')
    for ox in (0,285):                                           # 왼쪽 가슴, 오른쪽 허리
        c.r(ox+8,8,ox+267,412,'#16242f')
    c.e(140,215,112,175,'#33495a');c.e(92,205,40,118,'#0f1a24');c.e(188,205,40,118,'#0f1a24')
    for k in range(8): [c.a(140+s*46,118+k*27,52,26,200 if s<0 else 270,270 if s<0 else 340,'#8fb0c2',5) for s in (-1,1)];c.r(130,72+k*36,150,100+k*36,'#a9c6d4',5)
    c.e(158,255,40,46,'#6d8ea0');[c.l([(140,82),(140+s*95,62)],'#9dbccb',8) for s in (-1,1)]
    for k in range(9): x=425+16*math.sin(k*.42);c.r(x-34,30+k*39,x+34,58+k*39,'#a4c1cf',9);c.r(x-58,40+k*39,x+58,46+k*39,'#5f7f90',3)
    c.p([(330,350),(520,350),(490,412),(360,412)],'#56778a');c.blur(2.4);return c.out(1.)
def _body():
    """인체 그림(글자 없음): 몸 윤곽과 장기"""
    c=Cv(360,520,'#eef0ea');c.r(0,0,360,44,'#5f9f97');k='#e9c7ae';c.e(180,95,34,42,k);c.r(164,125,196,160,k);c.r(116,150,244,350,k,46);[c.l([(180+s*66,175),(180+s*96,270),(180+s*100,345)],k,26) for s in (-1,1)];[c.l([(180+s*34,330),(180+s*38,430),(180+s*38,505)],k,44) for s in (-1,1)]
    c.e(154,212,22,42,'#d98f86');c.e(206,212,22,42,'#d98f86');c.e(190,226,17,20,'#b43b36');c.e(160,268,34,17,'#8c3f35');c.e(206,274,20,20,'#d9a05c')
    for i in range(4): c.a(180,300+i*9,34-i*3,10,0,360,'#d4857c',6)
    for y,s in ((95,1),(212,-1),(268,-1),(230,1),(305,1)): c.l([(180+s*52,y),(180+s*138,y)],'#7a8a88',1.6);c.r(180+s*138-22,y-6,180+s*138+22,y+6,'#b9c4c0',3)
    return c.out()
def _eye():
    c=Cv(260,460,'#f6f5ef');R=np.random.default_rng(6);y=48
    for k,(n,z) in enumerate(((1,72),(2,56),(3,44),(4,34),(5,26),(6,20),(7,15),(7,11))):
        for i in range(n):
            x=130+(i-(n-1)/2)*z*1.45
            if (i+k)%3==0: a=int(R.integers(4))*90;c.a(x,y,z*.42,z*.42,a+28,a+332,'#1d1d1d',z*.17)
            else: c.t(x,y,str(R.integers(2,10)),z,'#1d1d1d')
        y+=z*.5+(56,44,34,26,20,15,11,0)[k]*.5+18
    c.r(0,452,260,460,'#c8463a');return c.out()
def clinic():
    """병원 진료실: 블라인드 창빛, 진찰대, 엑스레이 판독등, 의사 책상과 혈압계"""
    y=2.35;wh=paint('흰가구',(.68,.67,.63),.45);tl=paint('청록',(.16,.33,.30),.5);w=plaster('진료벽',(.70,.655,.54),(.33,.50,.42),1.02,mot=.08);room_(w,tile('데코타일',(.56,.475,.36),(.49,.41,.30),.45,.45,'xy',(.27,.25,.21),.0025,0,.32,.25,.22),-2.2,1.75,y,base=paint('걸레받이',(.10,.17,.15)));B(3.95,.022,.05,(-.22,y-.01,1.02),wood('레일',(.44,.27,.13),(.32,.18,.08)),.008)
    window(-.98,1.66,.80,1.02,y-.03,wh,(.62,.82,1),3.0);blind(-.98,1.86,.80,.62,y-.085,paint('블라인드',(.70,.69,.64),.5),.75)
    # 진찰대
    vm=paint('진찰대',(.075,.23,.225),.38,.35);fr=steel();e=empty('bed',(-1.28,1.86,0));Bp(e,1.75,.62,.10,(0,0,.60),vm,.03);[Bp(e,.035,.035,.55,(a,b,.275),fr,.008) for a in (-.8,.8) for b in (-.26,.26)];Bp(e,1.6,.025,.025,(0,-.26,.18),fr,.006);Bp(e,.55,.60,.09,(-.52,0,.70),vm,.03,(0,.22,0))
    pp=mat('진찰지',(.78,.78,.75),.85);g=G(pp);g.bump(g.noise(g.n('TexCoord',3),24,4),.5,.02);o=cloth_grid(-.62,.87,-.20,.20,lambda P:np.c_[P[:,0],P[:,1],.655+.006*noise(P*7,1.5,3)-np.clip(P[:,0]-.84,0,1)*6],pp,70);o.parent=e;cushion(.36,.24,.11,(-.98+.45,1.90,.72),fabric('진료베개',(.72,.73,.70),.3),(0,.05,.1));cushion(.30,.22,.10,(-.52,1.72,.71),fabric('무릎쿠션',(.42,.24,.17),.4),(0,0,.4))
    boxes([(.42,.30,.035,(0,0,.20)),(.34,.24,.035,(0,.04,.36))]+[(.03,.03,.34,(a,b,.17)) for a in (-.17,.17) for b in (-.10,.13)],wh,.004,(-.72,1.38,0))      # 발판
    # 커튼과 레일
    cm=fabric('진료커튼',(.235,.40,.35),.3,300,.3,.08);curtain(-1.36,-.98,.28,2.24,1.62,cm,5,2,.04);rod((-2.1,1.62,2.27),(-.93,1.62,2.27),.009,CR())
    # 판독등
    B(.78,.07,.60,(.86,y-.035,1.74),wh,.012);pic(_xray(),.70,.51,(.86,y-.073,1.75),emit=1.35,name='엑스레이');B(.72,.02,.02,(.86,y-.078,2.005),CR(),.004)
    # 책상
    dk=wood('사무목',(.46,.30,.16),(.36,.21,.10),1.,.42,wear=.4);B(1.25,.62,.035,(.98,1.72,.735),dk,.008);B(.38,.56,.66,(1.36,1.73,.38),wh,.008);[B(.34,.015,.19,(1.36,1.44,.17+k*.215),wh,.006) for k in range(3)];[B(.12,.018,.012,(1.36,1.428,.225+k*.215),CR(),.004) for k in range(3)];B(.04,.56,.70,(.39,1.73,.36),dk,.006);B(.75,.02,.42,(.8,1.96,.52),dk,.004)
    mo=empty('mon',(.93,1.80,.755));mo.rotation_euler=(0,0,.20);Bp(mo,.58,.03,.36,(0,0,.33),BK(),.008);Bp(mo,.05,.03,.18,(0,.02,.09),BK(),.006);Bp(mo,.22,.17,.012,(0,.01,.006),BK(),.005);c=Cv(520,310,'#12343f');c.r(0,0,520,34,'#2f7f86');c.r(14,48,250,180,'#0a1d25');R=np.random.default_rng(1);xs=np.arange(20,246,3);c.l([(x,118+(-46 if i%19==8 else 24 if i%19==9 else -8 if i%19==13 else 0)+R.normal()*1.2) for i,x in enumerate(xs)],'#67e39a',3);[c.r(270,50+k*26,270+R.uniform(120,230),62+k*26,'#6fa9ad',3) for k in range(9)];c.l([(20+i*24,270-R.uniform(5,60)) for i in range(10)],'#e8a13a',4);pic(c.out(1.),.55,.33,(0,-.0165,.33),emit=1.0,name='진료화면').parent=mo
    B(.40,.13,.016,(.86,1.52,.761),wh,.005,(0,0,.06));boxes([(.018,.018,.006,(-.17+.0262*i,-.045+.024*j,0)) for i in range(14) for j in range(4)],paint('자판',(.58,.57,.53)),.001,(.86,1.52,.773),(0,0,.06))
    # 혈압계 · 청진기 · 솜통 · 약
    e=empty('bp',(.52,1.58,.753));e.rotation_euler=(0,0,.15);Bp(e,.17,.13,.075,(0,0,.037),wh,.012,(.12,0,0));led('128',.10,.045,(0,-.052,.060),'#1b2b20',.0,(-.45,0,0),.8,False).parent=e;cf=fabric('커프',(.055,.085,.16),.2);LZ([(.052,-.07),(.060,-.07),(.060,.07),(.052,.07),(.052,-.07)],(.02,.17,.065),cf,(0,PI/2,.2),e);a=np.linspace(0,1,24);TB(np.c_[.08+.06*np.sin(a*PI),.02+.13*a,.03+.05*np.sin(a*PI)],.005,BK(),par=e)
    for k,(c_,h_) in enumerate((((.72,.73,.72),.10),((.60,.63,.63),.13))): x=1.42+.10*k;cyl(.040,h_,(x,1.86,.753),film_('유리통',(.75,.80,.80),.30));bits(np.random.default_rng(k).uniform(-.022,.022,(16,3))+np.array([0,0,h_*.45]),.014,mat('솜',c_,.9),(x,1.86,.753));cyl(.042,.012,(x,1.86,.753+h_),CR())
    st=CR();a=np.linspace(0,1,40);TB(np.c_[1.40+.10*np.cos(a*PI*1.9+.6)*(1-.2*a),1.55+.07*np.sin(a*PI*1.9+.6),.762+0*a],.0055,mat('청진기',(.10,.02,.03),.4,coat=.4));cyl(.021,.012,(1.33,1.50,.754),st);wcal(.29,1.62,y,.25,.36,3)
    # 벽 그림
    framed(_body(),.40,.58,(-.22,y-.012,1.70),paint('액자흰',(.66,.65,.60)),coat=.3);rclock(.30,2.17,y,.115)
    # 회전의자, 휴지통, 손소독제
    e=empty('st',(.80,1.05,0));LZ([(.001,.44),(.16,.44),(.175,.455),(.175,.49),(.15,.51),(.001,.515)],(0,0,0),vm,par=e);cyl(.022,.36,(0,0,.09),CR(),par=e);cyl(.10,.016,(0,0,.425),BK(),par=e)
    for k in range(5): a=k*1.2566+.3;Bp(e,.20,.030,.022,(.10*math.cos(a),.10*math.sin(a),.085),CR(),.008,(0,0,a));bits([(.20*math.cos(a),.20*math.sin(a),.027)],.027,BK(),par=e)
    LZ([(.001,0),(.10,0),(.125,.30),(.13,.305),(.12,.305),(.10,.03),(.001,.03)],(1.18,1.18,0),paint('휴지통',(.30,.33,.32)));sansevieria(-.42,2.12,0,1.05,(.60,.58,.52))
    lamp_panel(.1,2.0,2.6,1.15,.26,(1,.97,.90),3.);sunpatch((-.98,2.02,2.10),(-.58,.72,0),150,(1,.90,.72))
    light((-.98,2.05,1.7),(-.5,-.2,.3),42,.9,(.86,.93,1));light((-.3,1.0,2.5),(-.1,1.5,0),30,.9,(.95,.98,1));light((.2,-2.2,2.4),(.2,2.2,1.1),62,1.8,(1,.97,.92));light((.86,2.10,1.74),(.86,.8,.9),4,.55,(.70,.86,1))
# ---------- 2. 병원 대기 복도
def wchair(x,y,rz):
    """휠체어"""
    e=empty('wc',(x,y,0));e.rotation_euler=(0,0,rz);c=CR();s_=fabric('휠천',(.035,.060,.13),.2,200)
    for a in (-1,1):
        ring(.285,.014,(a*.27,.08,.30),BK(),(0,PI/2,0),e);ring(.255,.006,(a*.30,.08,.30),c,(0,PI/2,0),e);boxes([(.003,.003,.54,(0,0,0))],c,0,(a*.27,.08,.30),(0,0,0),e);[boxes([(.003,.003,.54,(0,0,0))],c,0,(a*.27,.08,.30),(k*PI/5,0,0),e) for k in range(1,5)];cyl(.03,.04,(a*.27-.02,.08,.30),c,(0,PI/2,0),e);ring(.07,.014,(a*.24,-.34,.085),BK(),(0,PI/2,0),e)
        TB([(a*.225,.24,.94),(a*.225,.22,.86),(a*.225,.20,.50),(a*.225,.19,.30)],.012,c,par=e);TB([(a*.225,.20,.70),(a*.225,-.12,.70),(a*.225,-.20,.66),(a*.225,-.22,.46),(a*.225,-.36,.40),(a*.225,-.44,.12)],.011,c,par=e);TB([(a*.225,.24,.94),(a*.225,.34,.95)],.016,BK(),par=e);Bp(e,.045,.28,.03,(a*.225,.04,.715),BK(),.012);Bp(e,.15,.17,.014,(a*.12,-.47,.11),BK(),.005,(-.3,0,0))
    Bp(e,.43,.42,.045,(0,0,.48),s_,.018);Bp(e,.43,.035,.42,(0,.215,.70),s_,.014,(-.06,0,0));return e
def ivpole(x,y):
    c=CR();cyl(.012,1.85,(x,y,.06),c);[Bp(None,.24,.028,.02,(x+.12*math.cos(a),y+.12*math.sin(a),.06),c,.006,(0,0,a)) for a in np.arange(5)*1.2566+.2];bits([(x+.24*math.cos(a),y+.24*math.sin(a),.03) for a in np.arange(5)*1.2566+.2],.028,BK());TB([(x-.11,y,1.86),(x-.09,y,1.90),(x,y,1.90),(x+.09,y,1.90),(x+.11,y,1.86)],.006,c)
    b=film_('수액',(.72,.76,.66),.55,.2);o=cushion(.15,.24,.06,(x-.10,y-.02,1.70),b,(PI/2,0,0));pic(Cv(80,80,'#f2f2ea').out(),.07,.06,(x-.10,y-.058,1.72));cyl(.012,.06,(x-.10,y-.02,1.50),film_('점적',(.8,.85,.85),.3));t=np.linspace(0,1,24);TB(np.c_[x-.10+.13*t,y-.02-.05*np.sin(t*PI),1.50-.75*t+.18*np.sin(t*PI*2)*t],.0022,film_('줄',(.8,.85,.85),.5));Bp(None,.10,.09,.13,(x,y-.05,1.18),paint('주입기',(.60,.62,.60)),.012);led('60',.06,.03,(x,y-.076,1.21),'#5dff9a',2.2,fr=False)
def dispenser(x,y,rz=0.,h=1.12):
    """정수기: 파랑·빨강 꼭지, 종이컵 통"""
    e=empty('dp',(x,y,0));e.rotation_euler=(0,0,rz);w=paint('정수기',(.66,.66,.63),.35,.4);Bp(e,.31,.34,h,(0,0,h/2),w,.03);Bp(e,.25,.02,.24,(0,-.168,h-.24),BK(),.012);Bp(e,.22,.09,.018,(0,-.20,h-.355),BK(),.006)
    for a,c in ((-.055,(.05,.16,.55)),(.055,(.55,.05,.04))): cyl(.014,.05,(a,-.172,h-.19),w,(PI/2,0,0),e);Bp(e,.026,.05,.014,(a,-.205,h-.165),mat('꼭지',c,.35,coat=.4),.005)
    cyl(.043,.30,(.205,-.03,h-.38),film_('컵통',(.70,.72,.72),.35),par=e);[LZ([(.030,0),(.036,.035),(.037,.035),(.031,0)],(.205,-.03,h-.37+.026*k),mat('겹컵',(.78,.76,.70),.6),par=e,seg=24) for k in range(9)];bits([(-.10,-.186,h-.06),(-.07,-.186,h-.06)],.006,mat('불',(.1,.9,.2),.5,emit=3),par=e);return e
def hdoor(y,side,xw,n,c=(.42,.30,.18)):
    """옆벽 미닫이문. side -1 왼쪽"""
    e=empty('hd',(xw,y,0));e.rotation_euler=(0,0,-side*PI/2);f=steel('문틀',(.45,.46,.45),.35);Bp(e,1.12,.07,2.12,(0,0,1.06),f,.008);Bp(e,1.0,.075,2.04,(0,-.006,1.02),wood('병실문',c,tuple(v*.72 for v in c),.8,.42,wear=.3),.006);Bp(e,.20,.012,.70,(.24,-.044,1.42),GL('문유리',(.86,.92,.90),.9),.004);Bp(e,.035,.05,.42,(-.38,-.066,1.02),CR(),.012);k=Cv(200,110,'#2f7a78');k.t(100,58,n,74,'#ffffff');pic(k.out(),.22,.12,(.78,-.02,1.62),emit=.35).parent=e;return e
def ward():
    """병원 대기 복도: 길게 뻗은 복도 끝의 창빛, 형광등, 줄의자, 대기 번호판, 휠체어"""
    y=7.6;xl,xr=-1.08,1.22;w=plaster('복도벽',(.70,.655,.54),(.30,.47,.42),1.0,mot=.07);fl=tile('복도바닥',(.56,.50,.40),(.51,.45,.355),.6,.6,'xy',(.36,.35,.31),.002,0,.17,.5,.14)
    room_(w,fl,xl,xr,y,base=paint('걸레받이2',(.13,.18,.20)));[B(.05,10,.0015,(x,2.6,.0008),mat('유도선',c,.4,coat=.3),.0004) for x,c in ((-.40,lin('#d99a2b')),(-.32,lin('#3b8f86')))]
    rl=wood('손잡이목',(.42,.25,.12),(.30,.16,.07),1.,.35);[B(.045,8,.10,(xl+.055,3.6,.92),rl,.02)];[B(.05,.03,.04,(xl+.03,a,.90),CR(),.005) for a in np.arange(.4,7.5,1.1)];B(.035,8,.12,(xr-.017,3.6,.92),rl,.012)
    window(.07,1.45,1.50,1.6,y-.03,paint('창틀',(.60,.60,.57)),(.62,.82,1),5.5);sansevieria(-.62,7.0,0,1.5,(.45,.44,.40));plant(.86,6.9,0,1.5,5)
    for k in range(5): lamp_panel(.07,-.6+1.75*k,2.6,1.05,.30,(.95,.98,1),4.2 if k!=3 else 2.2)
    boxes([(xr-xl,.012,.004,(.07,-1.4+.6*k,2.597)) for k in range(15)]+[(.012,9,.004,(xl+.55*k,3.2,2.597)) for k in range(1,5)],paint('천장선',(.42,.41,.38)),0)
    # 줄의자
    sm=paint('줄의자',(.045,.16,.27),.35,.4);c=CR()
    for j,y0 in enumerate((1.95,3.95)):
        for k in range(3): e=empty('sc',(xr-.30,y0+(k-1)*.52,0));e.rotation_euler=(0,0,-PI/2);Bp(e,.47,.43,.028,(0,0,.43),sm,.013,(.06,0,0));Bp(e,.47,.028,.40,(0,.215,.67),sm,.013,(-.18,0,0));boxes([(.035,.004,.03,(-.14+.07*i,.196-.012*jj,.60+.07*jj)) for i in range(5) for jj in range(3)],BK(),.001,par=e)
        B(.05,1.62,.05,(xr-.30,y0,.385),c,.01);[(B(.42,.05,.035,(xr-.30,y0+a,.02),c,.01),B(.04,.04,.36,(xr-.30,y0+a,.20),c,.008)) for a in (-.6,.6)]
    e=book(xr-.30,2.45,.452,.21,.28,.012,1.2,lin('#b34a3c'));e=empty('bag',(xr-.31,1.43,.45));bg=fabric('손가방',(.24,.075,.045),.3,120);Bp(e,.16,.26,.19,(0,0,.10),bg,.04);a=np.linspace(0,PI,16);TB(np.c_[0*a,.075*np.cos(a),.185+.10*np.sin(a)],.007,bg,par=e)
    # 문 · 포스터 · 번호판
    hdoor(2.75,-1,xl,'1');hdoor(4.9,-1,xl,'2');hdoor(5.75,1,xr,'5')
    e=empty('sg',(.07,2.45,2.27));Bp(e,.98,.09,.36,(0,0,0),BK(),.014);k=Cv(560,190,'#0b0f12');k.r(10,10,216,180,'#123c44',8);k.t(112,95,'대기',84,'#dff5ee',wt='Bold');k.t(390,99,'027',158,'#ff5a35',wt='ExtraBold');pic(k.out(1.),.93,.315,(0,-.047,0),emit=1.7,name='번호판').parent=e;[rod((.07+a,2.45,2.44),(.07+a,2.45,2.6),.009,c) for a in (-.36,.36)]
    k=Cv(300,420,'#f2efe4');k.r(0,0,300,250,'#a9cfc6');k.e(150,140,70,66,'#ffffff');k.p([(150,185),(108,135),(128,108),(150,122),(172,108),(192,135)],'#d6574a');[k.r(34,284+i*30,266-40*(i%2),296+i*30,'#8b9a96',4) for i in range(4)];framed(k.out(),.42,.58,(xr-.012,3.0,1.60),paint('액자회',(.40,.41,.40)),(0,0,-PI/2),coat=0,rough=.8);framed(_eye(),.30,.53,(xl+.012,1.95,1.55),paint('액자회2',(.40,.41,.40)),(0,0,PI/2),coat=0,rough=.8)
    wchair(-.60,3.75,.55);ivpole(.62,3.05);dispenser(-.86,1.22,.62)
    light((.07,7.2,1.6),(0,2,.2),150,1.3,(1,.90,.74));[light((.07,a,2.5),(.07,a,0),q,1.,(.95,.98,1)) for a,q in ((1.15,36),(2.9,36),(4.7,16))];light((.1,-2.2,2.3),(.05,2.6,1.1),46,1.6,(1,.96,.90))
# ---------- 3. 부엌
def fridge(x,y,w=.68,h=1.74,col=(.60,.59,.55)):
    e=empty('fr',(x,y,0));e.rotation_euler=(0,0,-.05);m=paint('냉장고',col,.32,.5,.06);Bp(e,w,.62,h,(0,0,h/2),m,.02);Bp(e,w-.006,.045,h*.60-.012,(0,-.325,h*.70),m,.018);Bp(e,w-.006,.045,h*.40-.02,(0,-.325,h*.20+.01),m,.018);[Bp(e,.022,.035,L,(-w/2+.06,-.365,z),CR(),.009) for L,z in ((.42,h*.66),(.28,h*.26))]
    c=Cv(160,200,'#fff3b0');[c.l([(18,40+i*28),(140-22*(i%3),42+i*28)],'#5a6b8c',4) for i in range(5)];pic(c.out(),.105,.13,(.06,-.350,1.38),(0,.06,0),curl=.012).parent=e;c=Cv(200,150,'#cfe3ea');c.e(66,84,34,34,'#f0c8a6');c.e(136,84,34,34,'#e8bd99');c.r(30,112,170,150,'#c0533f');pic(c.out(),.13,.10,(.20,-.350,1.16),(0,-.05,0)).parent=e;c=Cv(150,220,'#f6f2e8');c.r(0,0,150,46,'#d8574a');[c.r(16,64+i*24,130-18*(i%2),72+i*24,'#a7a295',2) for i in range(6)];pic(c.out(),.095,.14,(-.05,-.350,1.13),(0,.03,0),curl=.01).parent=e
    for i,(a,b,q) in enumerate(((.06,1.435,'#d8453a'),(.20,1.205,'#3f8f58'),(-.05,1.19,'#e0a52b'),(.23,1.44,'#4a78b8'),(.17,1.52,'#d8742f'))): cyl(.014,.010,(a,-.349,b),mat('자석',lin(q),.35,coat=.5),(PI/2,0,0),e)
    return e
def kitchen():
    """한국 가정 부엌 겸 식탁: 싱크대 창빛, 냉장고 쪽지, 양은냄비, 식탁등 아래 반찬과 밥상보"""
    y=2.45;wt=paint('싱크문',(.30,.42,.33),.42,.30,.09);w=tile('부엌타일',(.66,.64,.57),(.60,.585,.52),.10,.10,'xz',(.44,.42,.37),.0035,0,.18,.5);pw=plaster('부엌벽',(.62,.56,.44),mot=.07);fl=jangpan('부엌장판',(.50,.32,.13),(.40,.24,.09))
    room_(w,fl,-1.9,1.72,y,side=(pw,pw),base=None);B(3.62,.10,.36,(-.09,y+.035,2.42),pw,.001)
    # 아랫장·상판·개수대
    B(2.42,.56,.76,(-.69,y-.29,.46),wt,.006);B(2.40,.50,.09,(-.69,y-.27,.05),BK(),.004);st=steel();B(2.46,.62,.035,(-.69,y-.31,.875),wood('싱크상판',(.46,.27,.12),(.32,.17,.065),1.,.35),.010)
    for k in range(5): x=-1.66+.484*k;B(.470,.022,.60,(x,y-.578,.42),wt,.008);B(.470,.022,.115,(x,y-.578,.785),wt,.008);B(.16,.022,.014,(x,y-.594,.70),CR(),.005);B(.12,.020,.012,(x,y-.594,.79),CR(),.005)
    B(.52,.38,.012,(-.62,y-.31,.895),mat('개수대',(.10,.10,.10),.35,metal=.8),.004);t=np.linspace(0,PI*1.05,20);TB(np.r_[[(-.62,y-.09,.88),(-.62,y-.09,1.12)],np.c_[-.62+0*t,y-.18+.09*np.cos(t),1.14+.09*np.sin(t)]],.011,CR());cyl(.022,.03,(-.62,y-.09,.89),CR())
    window(-.62,1.56,.92,.70,y-.03,paint('부엌창틀',(.66,.64,.57)),(.62,.82,1),3.4);cf=sheer('가리개',(.76,.70,.56));curtain(-1.09,-.15,1.70,1.96,y-.10,cf,11,1,.018);rod((-1.12,y-.10,1.965),(-.12,y-.10,1.965),.007,CR())
    B(1.0,.12,.022,(-.62,y-.07,1.185),wt,.005);pot2(-.94,y-.08,1.196,.045,.075,(.48,.21,.11));blades((-.94,y-.08,1.26),16,.13,.010,leafm(),8,.6,.3);LZ([(.001,0),(.028,0),(.030,.09),(.014,.115),(.014,.14),(.001,.14)],(-.38,y-.08,1.196),mat('세제',(.10,.36,.12),.3,coat=.5));Bs=mat('수세미',(.72,.50,.05),.9);B(.08,.05,.025,(-.47,y-.08,1.209),Bs,.008)
    # 윗장과 후드, 가스불
    for x0,n in ((-1.62,2),(.12,2)):
        B(.42*n,.32,.62,(x0+.21*n-.02,y-.16,1.98),wt,.006);[B(.408,.020,.60,(x0+.19+.42*k,y-.330,1.98),wt,.008) for k in range(n)];[B(.012,.02,.10,(x0+.19+.42*k+(.16 if k==0 else -.16),y-.345,1.76),CR(),.004) for k in range(n)]
    B(.62,.40,.05,(.22,y-.20,1.635),st,.008);B(.58,.34,.10,(.24,y-.42,.945),BK(),.012)
    for a in (-.14,.14): ring(.075,.006,(.24+a,y-.42,1.002),BK());boxes([(.17,.008,.008,(0,0,0)),(.008,.17,.008,(0,0,0))],BK(),.001,(.24+a,y-.42,1.004));cyl(.018,.02,(.24+a,y-.59,.945),CR(),(PI/2,0,0))
    al=steel('양은',(.62,.44,.13),.26);LZ([(.001,0),(.088,0),(.098,.010),(.100,.085),(.106,.088),(.098,.088)],(.38,y-.42,1.01),al);LZ([(.104,.088),(.080,.102),(.02,.110),(.0005,.110)],(.38,y-.42,1.01),al);cyl(.012,.018,(.38,y-.42,1.118),BK());[B(.035,.03,.008,(.38+a,y-.42,1.075),al,.003) for a in (-.118,.118)]
    # 조리도구 걸이, 밥솥, 그릇 말리개
    rod((-.12,y-.03,1.46),(.62,y-.03,1.46),.006,CR())
    for k,(L,r_) in enumerate(((.24,.040),(.27,.048),(.22,.034))): x=.42+.085*k;rod((x,y-.045,1.455),(x,y-.045,1.455-L),.0045,st);LZ([(.0005,-.012),(r_*.6,-.008),(r_,.008),(r_*.94,.009),(.0005,0)],(x,y-.05,1.455-L-r_*.6),st,(PI/2,0,0))
    e=empty('rc',(-1.28,y-.34,.893));m=paint('밥솥',(.50,.055,.045),.25,.7);Bp(e,.29,.32,.21,(0,0,.115),m,.05);Bp(e,.285,.31,.05,(0,0,.235),paint('밥솥뚜껑',(.63,.62,.58),.25,.6),.022);Bp(e,.12,.012,.055,(0,-.160,.12),BK(),.005);led('12:30',.07,.026,(0,-.146,.128),'#ff8c3a',1.8,fr=False).parent=e;cyl(.018,.014,(0,-.03,.258),BK(),par=e)
    e=empty('rk',(-1.02,y-.24,.893));boxes([(.30,.005,.005,(0,-.10+.05*i,.03)) for i in range(5)]+[(.005,.22,.005,(-.15+.3*i,0,.03+.10*j)) for i in (0,1) for j in (0,1)]+[(.30,.005,.005,(0,a,.13)) for a in (-.11,.11)],CR(),.001,par=e);dm=mat('접시',(.74,.74,.70),.2,coat=.7);[LZ([(.0005,0),(.05,0),(.095,.012),(.095,.016),(.05,.006),(.0005,.005)],(-.11+.045*k,0,.135),dm,(0,PI/2-.12,0),e) for k in range(5)]
    # 냉장고와 그 위
    fridge(1.12,y-.36);bk=mat('바구니',(.42,.25,.10),.8);g=G(bk);w_=g.t.nodes.new('ShaderNodeTexWave');w_.bands_direction='Z';w_.inputs['Scale'].default_value=38;w_.inputs['Distortion'].default_value=1.;g.p(w_.inputs['Vector'],g.n('TexCoord',3));g.bump(w_.outputs[1],.8,.01);LZ([(.001,0),(.14,0),(.19,.12),(.20,.13),(.18,.13),(.13,.02),(.001,.02)],(1.02,y-.40,1.745),bk);bits([(1.02+.07*math.cos(a)*(k%3),y-.40+.07*math.sin(a),1.86+.012*(k%2)) for k,a in enumerate(np.arange(8)*.9)],.045,paint('양파',(.55,.27,.09),.35,.4));B(.26,.24,.18,(1.33,y-.36,1.84),paint('상자',(.45,.31,.17),.8,0),.004,(0,0,.1))
    wcal(.72,1.97,y-.345,.27,.39,8)
    # 식탁
    tw=wood('식탁',(.44,.25,.105),(.30,.15,.055),1.,.34);tx,ty,tz=-1.03,1.06,.72;B(1.10,.74,.032,(tx,ty,tz),tw,.014);[B(.055,.055,tz,(tx+a,ty+b,tz/2),tw,.012) for a in (-.49,.49) for b in (-.31,.31)];B(.98,.62,.06,(tx,ty,tz-.045),tw,.004)
    cc=Cv(700,460,'#efe6cf');[(c_:=(20+k*84,20+j*84),cc.e(c_[0]+42*(j%2),c_[1],9,9,'#c86a5a'),cc.e(c_[0]+42*(j%2),c_[1],4,4,'#f0c860'),cc.l([(c_[0]+42*(j%2)+10,c_[1]+8),(c_[0]+42*(j%2)+24,c_[1]+18)],'#7d9b6a',5)) for k in range(9) for j in range(6)];[cc.r(3+q,3+q,697-q,457-q,None,0,'#b5655a',2.5) for q in (0,9)];clm=imgmat('식탁보',cc.out(),.35,.35)
    o=cloth_grid(0,1,0,1,lambda P:P,clm,70);u=np.linspace(0,1,70);U,V=np.meshgrid(u,u,indexing='ij');X,Y=(U-.5)*1.04,(V-.5)*.88;Yc=np.clip(Y,-.385,.385);Z=tz+.018-np.clip(np.abs(Y)-.375,0,1)*np.where(np.abs(Y)>.375,3.1,0)-.0*X;Yy=np.sign(Y)*np.minimum(np.abs(Y),.382)+np.where(np.abs(Y)>.375,.006*np.sin(X*40),0);setv(o,np.stack([tx+X,ty+Yy,Z],-1).reshape(-1,3));setuv(o,np.stack([U,V],-1).reshape(-1,2))
    z=tz+.019;po=mat('사기',(.76,.75,.70),.2,coat=.7);bowl(tx+.16,ty-.18,z,.056,.050,po,('#f7f3e6','#f2ecda'),1,70,.085);bowl(tx+.30,ty-.16,z,.060,.046,po,None);LZ([(.0005,.034),(.052,.034)],(tx+.30,ty-.16,z),mat('국',(.35,.16,.035),.08,coat=.7))
    for k,(a,b,f) in enumerate(((.02,-.02,('#c23a1e','#e0602c','#f0d9a8')),(.17,.01,('#3f7a2c','#5b9438','#efe2a0')),(.31,.03,('#e9b43a','#f4d060')),(-.12,-.13,('#5a2f16','#7a4522')))): bowl(tx+a,ty+b,z,.048,.028,po,f,k+3,30)
    e=empty('sp',(tx+.42,ty-.17,z+.004));boxes([(.007,.17,.004,(.012,-.01,0)),(.004,.21,.004,(-.008,0,0)),(.004,.21,.004,(-.016,0,0))],CR(),.001,par=e);bits([(.012,.088,0)],.019,CR(),par=e,sq=(1,1.4,.3))
    thermos(tx-.02,ty+.20,z,(.36,.05,.05),.92);mixcoffee(tx+.20,ty+.24,z,-.12);mug(tx+.36,ty+.17,z,lin('#d8d2c0'),.6);medicine(tx-.42,ty-.10,z)
    fchair(tx+.30,ty+.60,0,fabric('의자방석',(.40,.13,.10),.4),tw,.44,.50);fchair(tx-.24,ty+.60,.05,fabric('의자방석',(.40,.13,.10),.4),tw,.44,.50)
    sh=paint('식탁등',(.52,.10,.05),.3,.5);pendant(tx+.18,ty+.02,1.60,2.6,[(.165,0),(.168,.004),(.150,.055),(.095,.120),(.030,.150),(.028,.17)],sh,1.6)
    sl=wood('선반',(.44,.25,.105),(.30,.15,.055));light((tx+.18,ty+.02,1.60),None,8,.05,(1,.72,.42),'POINT')
    light((-.62,2.22,1.56),(-.35,-.4,.3),52,.8,(.92,.96,1));light((.3,.9,2.5),(.2,1.4,.2),20,.9,(1,.84,.62));sunpatch((-.72,1.72,1.90),(-.44,.50,0),150,(1,.86,.62),.18,.16);light((.5,-2.2,2.4),(.1,2.2,1.0),58,1.8,(1,.92,.80))
# ---------- 4. 철학관
def _fold(k,W_=230,H_=640):
    """병풍 그림 한 폭: 0 모란과 바위 1 대나무 2 학과 소나무 3 매화 4 연꽃 5 산수. 빛바랜 종이"""
    R=np.random.default_rng(k+11);c=Cv(W_,H_,'#d9c7a0');k=k%6;ink='#3b352c'
    for i in range(90): x,y=R.uniform(0,W_),R.uniform(0,H_);c.e(x,y,R.uniform(3,20),R.uniform(3,14),('#d3bf95','#deceaa','#cfb98c')[i%3])
    c.blur(5)
    if k==1:
        for j in range(3):
            x=W_*(.30+.20*j);col=('#4c5a45','#6b775c','#39463a')[j]
            for i in range(8): y=H_*(.97-.115*i);c.l([(x+i*3,y),(x+i*3+3,y-H_*.105)],col,9-2*(j==1))
            for i in range(9): yy=H_*(.16+.06*i)+R.uniform(-8,8);xx=x+20+R.uniform(-6,6);s_=1 if i%2 else -1;c.p([(xx,yy),(xx+s_*24,yy+12),(xx+s_*50,yy+44),(xx+s_*20,yy+26)],col)
    elif k==2:
        c.l([(W_*.12,H_*.98),(W_*.30,H_*.62),(W_*.22,H_*.38),(W_*.50,H_*.16)],'#5b4330',17);[c.l([a,b],'#5b4330',7) for a,b in (((W_*.29,H_*.62),(W_*.72,H_*.50)),((W_*.24,H_*.40),(W_*.80,H_*.29)))]
        for x,y in ((.74,.47),(.52,.52),(.82,.26),(.58,.31),(.50,.13),(.28,.18)): c.e(W_*x,H_*y,36,15,'#4d6549');c.e(W_*x-8,H_*y-6,24,9,'#66805d')
        x,y=W_*.60,H_*.74;c.e(x,y,40,20,'#f3ecd9');c.p([(x-34,y-6),(x-66,y+12),(x-30,y+14)],'#2f2d2a');c.l([(x+30,y-10),(x+46,y-46),(x+40,y-72)],'#f3ecd9',9);c.l([(x+44,y-52),(x+41,y-70)],'#33302c',7);c.e(x+41,y-78,8,8,'#f3ecd9');c.e(x+41,y-85,6,4,'#b5392c');c.l([(x+48,y-78),(x+66,y-74)],'#5a5146',3);[c.l([(x+a,y+16),(x+a+4,y+66)],'#4a4238',3) for a in (-4,10)]
    elif k==3:
        c.l([(W_*.85,H_*.98),(W_*.62,H_*.70),(W_*.70,H_*.46),(W_*.38,H_*.20)],'#4a3a2c',14);[c.l([(W_*a,H_*b),(W_*d,H_*e)],'#4a3a2c',5) for a,b,d,e in ((.63,.70,.20,.55),(.69,.48,.90,.28),(.50,.32,.18,.36))]
        for i in range(26): t=R.random();P=((.62-.42*t,.70-.15*t),(.69+.21*t,.48-.20*t),(.50-.32*t,.32+.04*t),(.70-.32*t,.46-.26*t))[i%4];x,y=W_*P[0]+R.normal()*10,H_*P[1]+R.normal()*9;[c.e(x+7*math.cos(a),y+7*math.sin(a),6,6,'#c86f66' if i%3 else '#e8d2c4') for a in np.arange(5)*1.2566];c.e(x,y,3,3,'#e0b04a')
    elif k==4:
        for x,y,r in ((.35,.62,58),(.72,.74,50),(.30,.88,60)): c.l([(W_*x,H_*y),(W_*x-6,H_)],'#5d7050',5);c.e(W_*x,H_*y,r,r*.42,'#66805c');c.e(W_*x,H_*y-4,r*.7,r*.24,'#7c9470')
        for x,y in ((.62,.34),(.28,.44)): c.l([(W_*x,H_*y),(W_*x+8,H_*.96)],'#5d7050',5);[c.e(W_*x+s*15,H_*y+abs(s)*5,12,30-6*abs(s),'#cf8c86' if s%2 else '#e2aba0') for s in (-2,2,-1,1,0)]
    elif k==5:
        for j,(b,q) in enumerate(((.36,'#a7a184'),(.50,'#8a8c73'),(.66,'#66705c'))): c.p([(0,H_)]+[(W_*i/12,H_*(b+.085*math.sin(i*.9+j*2.1)+.035*math.sin(i*2.3+j))) for i in range(13)]+[(W_,H_)],q);c.blur(1)
        c.r(0,H_*.80,W_,H_*.90,'#cbbd97');c.p([(W_*.30,H_*.85),(W_*.62,H_*.85),(W_*.55,H_*.875),(W_*.36,H_*.875)],'#4b3f31');c.e(W_*.72,H_*.13,20,20,'#b8593f')
    else: c.p([(0,H_),(0,H_*.80),(W_*.28,H_*.72),(W_*.52,H_*.80),(W_*.62,H_)],'#6d7a72');c.p([(0,H_*.86),(W_*.2,H_*.78),(W_*.4,H_*.88),(W_*.3,H_)],'#87917f');[c.l([(W_*.34,H_*.80),(W_*x,H_*y)],'#5b4b35',6) for x,y in ((.40,.56),(.70,.40),(.32,.30))]
    im=(np.asarray(c.i.resize((W_,H_),Image.LANCZOS),'f')/255.)**2.2*.8
    if k==0: [_peony(im,W_*x,H_*y,r,i,p) for i,(x,y,r,p) in enumerate(((.40,.56,40,((.42,.07,.09),(.52,.16,.16),(.60,.30,.26))),(.68,.40,36,((.52,.28,.24),(.60,.40,.34),(.66,.52,.42))),(.34,.29,33,((.40,.06,.10),(.50,.15,.17),(.58,.28,.26)))))]
    p=16;b=np.ones((H_,W_,3))*np.array(lin('#4c5a55'))*.7;b[p:-p,p:-p]=im[p:-p,p:-p];b[p-3:p,p:-p]=b[-p:-p+3,p:-p]=(.40,.30,.13);b[p:-p,p-3:p]=b[p:-p,-p:-p+3]=(.40,.30,.13);return b
def byeongpung(x0,n,w,h,y,ks=None,a=.30,m=None):
    """병풍: 지그재그로 세운 n 폭"""
    m=m or mat('병풍등',(.05,.035,.022),.6);x=x0
    for k in range(n):
        s_=1 if k%2 else -1;e=empty('bp',(x+w*math.cos(a)/2,y,0));e.rotation_euler=(0,0,s_*a);x+=w*math.cos(a);Bp(e,w,.022,h,(0,0,h/2+.02),m,.004);pic(_fold(ks[k] if ks else k),w-.012,h-.10,(0,-.0125,h/2+.045),name='병풍',rough=.75).parent=e;Bp(e,w,.026,.055,(0,-.001,.045),m,.004)
def _palm():
    """손금 그림(글자 없음)"""
    c=Cv(300,420,'#e2d0a8');R=np.random.default_rng(2);[c.e(R.uniform(0,300),R.uniform(0,420),18,12,'#dcc89c') for _ in range(30)];c.blur(4);k='#5a4632';s='#ecd9b4'
    for q,g in ((k,5),(s,0)):
        c.r(82-g,190-g,222+g,362+g,q,46);[c.l([(x,230),(x+d,y)],q,31+g*2) or c.e(x+d,y,15.5+g,15.5+g,q) for x,d,y in ((99,-14,92),(134,-4,62),(170,5,70),(205,17,110))];c.l([(206,320),(258,236)],q,34+g*2);c.e(258,236,17+g,17+g,q);c.r(110-g,340,196+g,402,q)
    r='#a8382c';c.a(236,318,82,96,176,262,r,3.4);c.a(170,196,92,54,58,150,r,3.2);c.a(120,212,112,34,18,112,r,3.2);c.l([(152,340),(158,268),(150,214)],r,2.8);[c.e(x,y,5,5,'#a8382c') for x,y in ((99,196),(134,186),(170,188),(204,200),(214,292),(102,300))];c.r(14,14,286,406,None,0,'#7a5a38',2.5);return c.out()
def coins(L,s=1.):
    """엽전: 네모 구멍 뚫린 놋 동전"""
    m=mat('엽전',(.38,.24,.085),.38,metal=1);g=G(m);g.p(g.b['Base Color'],g.mix(g.rng(g.noise(g.n('TexCoord',3),60,3),.4,.6),(.20,.14,.06),(.50,.33,.12)));n=32;t=np.linspace(0,2*PI,n,endpoint=False);sq=lambda q,r:np.c_[np.cos(q)*r/np.maximum(np.abs(np.cos(q)),np.abs(np.sin(q))),np.sin(q)*r/np.maximum(np.abs(np.cos(q)),np.abs(np.sin(q)))]
    R=.017*s;h=.0024*s;ro=[(np.c_[np.cos(t),np.sin(t)]*R,0),(np.c_[np.cos(t),np.sin(t)]*R,h),(np.c_[np.cos(t),np.sin(t)]*R*.86,h),(np.c_[np.cos(t),np.sin(t)]*R*.84,h*.7),(sq(t,R*.33),h*.7),(sq(t,R*.32),h),(sq(t,R*.24),h),(sq(t,R*.24),0)];V=np.concatenate([np.c_[p,np.full(n,z)] for p,z in ro]);F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(7) for j in range(n)]
    for x,y,z,rx,rz in L: at(add_mesh('엽전',V,F,m,smooth=False),(x,y,z),(rx,0,rz))
def hanjilamp(x,y,z,H,w=.20,h=.30,e=2.6):
    """네모 한지 등: 나무 살 + 술"""
    a=empty('hl',(x,y,z));a.rotation_euler=(0,0,.35);p=GL('한지등',(1,.62,.28),e);Bp(a,w-.02,w-.02,h-.03,(0,0,0),p,.002);dk=DK();q=w/2;L=[(.014,.014,h,(i*q,j*q,0)) for i in (-1,1) for j in (-1,1)]+[(w,.012,.014,(0,j*q,k*h/2)) for j in (-1,1) for k in (-1,1)]+[(.012,w,.014,(i*q,0,k*h/2)) for i in (-1,1) for k in (-1,1)]+[(.006,.006,h,(i*q*.33,j*q,0)) for i in (-1,1) for j in (-1,1)]+[(w,.006,.006,(0,j*q,k*h*.17)) for j in (-1,1) for k in (-1,1)]+[(.006,w,.006,(i*q,0,k*h*.17)) for i in (-1,1) for k in (-1,1)]
    boxes(L,dk,.001,par=a);Bp(a,w+.05,w+.05,.018,(0,0,h/2+.01),dk,.006);rod((x,y,z+h/2),(x,y,H),.004,BK());TB([(0,0,-h/2),(0,0,-h/2-.05)],.003,mat('매듭',(.50,.05,.04),.6),par=a);bits([(0,0,-h/2-.055)],.014,mat('매듭',(.50,.05,.04),.6),par=a);LZ([(.004,-.15),(.012,-.148),(.009,-.06),(.002,-.055)],(0,0,-h/2),fabric('술',(.50,.05,.04),.5),par=a)
def soban(x,y,z,R_=.24,h=.24,m=None):
    """소반(둥근 상, 휜 다리)"""
    m=m or wood('소반',(.27,.095,.035),(.12,.040,.015),1.4,.28);LZ([(.001,h-.022),(R_-.02,h-.022),(R_,h-.008),(R_+.006,h+.012),(R_-.004,h+.013),(R_-.014,h-.002),(.001,h-.002)],(x,y,z),m,seg=48)
    for a in np.arange(4)*PI/2+.6: c,s_=math.cos(a),math.sin(a);TB([(x+c*R_*.62,y+s_*R_*.62,z+h-.02),(x+c*R_*.80,y+s_*R_*.80,z+h*.6),(x+c*R_*.66,y+s_*R_*.66,z+h*.22),(x+c*R_*.78,y+s_*R_*.78,z+.008)],[.020,.017,.012,.016],m)
    ring(R_*.68,.007,(x,y,z+.05),m)
def saju():
    """철학관: 병풍 앞 서안, 책력과 엽전, 산통, 손금 그림, 창호 불빛과 한지 등"""
    y=2.3;dk=DK();w=paper('철학관벽지',(.30,.275,.215),(.40,.355,.26));room_(w,jangpan('철학관장판',(.50,.30,.115),(.37,.20,.07)),-1.85,1.75,y,base=dk,crown=dk,ceil=paper('천장지',(.50,.43,.31),(.58,.50,.36),9))
    byeongpung(-.46,6,.40,1.50,y-.20,[1,0,5,2,4,3])
    # 왼쪽: 고서 책장, 위로 손금 그림
    tx=-1.00;p=wood('책장',(.23,.090,.035),(.105,.038,.015),1.,.32)
    for zz in (.05,.40,.75,1.10): B(.60,.32,.024,(tx,y-.19,zz),p,.007)
    [B(.028,.028,1.14,(tx+a,y-.19+b,.57),p,.007) for a in (-.286,.286) for b in (-.146,.146)];B(.55,.012,.32,(tx,y-.055,.58),p,.004)
    C=[lin(q) for q in ('#7d6a41','#3f5a63','#8a4a36','#6a6f4a','#9a8354')];R=np.random.default_rng(3);z=.762
    for k in range(6): book(tx-.13+R.uniform(-.01,.01),y-.20,z,.20,.27,.030+.012*(k%2),-PI/2+R.uniform(-.06,.06),C[k%5],True);z+=.031+.012*(k%2)
    z=.412
    for k in range(5): book(tx+.10,y-.20,z,.20,.27,.034,PI/2+.05*(-1)**k,C[(k+2)%5],True);z+=.035
    for k in range(7): Bp(None,.030+.008*(k%3),.21,.25,(tx-.24+.040*k,y-.18,.19),paint('책등',C[(k*2)%5],.7,0,.2),.003,(0,.06*(k==6),0))
    celadon(tx+.17,y-.19,.762,.78);framed(_palm(),.40,.56,(tx+.10,y-.012,1.62),dk,rough=.7,coat=.35)
    # 산통(대나무 통에 산가지)
    bm=wood('대통',(.50,.33,.13),(.36,.21,.07),2.,.35);LZ([(.001,0),(.044,0),(.046,.004),(.046,.15),(.042,.152),(.040,.02),(.001,.02)],(tx-.16,y-.22,1.112),bm);[rod((tx-.16+.02*math.cos(a),y-.22+.02*math.sin(a),1.13),(tx-.16+.045*math.cos(a),y-.22+.045*math.sin(a),1.36+.02*math.sin(a*5)),.0035,bm) for a in np.arange(13)*.483];bits([(tx+.0,y-.21,1.135)],.024,mat('목탁',(.30,.12,.045),.3,coat=.6))
    # 서안(낮은 책상)
    sx,sy,h=.86,.92,.31;pw=wood('서안',(.30,.105,.038),(.14,.045,.016),1.,.25);B(.92,.42,.030,(sx,sy,h),pw,.010);[B(.030,.36,.040,(sx+a*.462,sy,h+.022),pw,.014) for a in (-1,1)];[B(.026,.34,h-.02,(sx+a*.38,sy,(h-.02)/2),pw,.010) for a in (-1,1)];B(.74,.30,.085,(sx,sy,h-.055),pw,.008);[B(.33,.014,.062,(sx+a,sy-.152,h-.057),pw,.007) for a in (-.18,.18)];br=mat('놋쇠고리2',(.52,.34,.12),.26,metal=1);[ring(.014,.0025,(sx+a,sy-.168,h-.065),br,(PI/2,0,0)) for a in (-.18,.18)]
    z=h+.016;e=empty('ob',(sx-.10,sy-.03,z));e.rotation_euler=(0,0,.10)                           # 펼친 책력
    c=Cv(520,360,'#efe4c8');R=np.random.default_rng(5)
    for s_ in (0,262):
        c.r(s_+16,18,s_+244,342,None,0,'#5a4a38',2.5)
        for i in range(1,8): c.l([(s_+16+28.5*i,18),(s_+16+28.5*i,342)],'#8b7657',1.3)
        for i in range(8):
            for j in range(int(R.integers(7,14))): x_,y_=s_+30+28.5*i,34+j*23;q='#a5352a' if R.random()<.10 else '#3a3128';c.l([(x_-6,y_-5),(x_+6,y_-5)],q,2.4);c.l([(x_+R.uniform(-3,3),y_-8),(x_+R.uniform(-3,3),y_+7)],q,2.2);R.random()<.6 and c.l([(x_-6,y_+3),(x_+7,y_+4)],q,2.)
    im=c.out(.85);n=40;u=np.linspace(0,1,n);U,V=np.meshgrid(u,u,indexing='ij');X=(U-.5)*.42;Z=.012+.020*np.exp(-((np.abs(X)-.06)/.07)**2)-.016*np.exp(-(X/.012)**2);o=add_mesh('open',np.stack([X,(V-.5)*.27,Z],-1).reshape(-1,3),[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],imgmat('책력',im,.8));setuv(o,np.stack([U,V],-1).reshape(-1,2));o.parent=e;Bp(e,.43,.28,.010,(0,0,.005),paint('책속',(.60,.54,.40),.9),.002)
    coins([(sx+.20+.030*a,sy-.10+.026*b,z+.0002,0,a*2.) for a,b in ((0,0),(1.2,.2),(.5,1.2),(2.1,1.0),(1.6,-1.0))]+[(sx+.235,sy-.092,z+.003,.10,.4),(sx+.10,sy-.17,z,0,.2)],1.25)
    LZ([(.001,0),(.036,0),(.042,.01),(.042,.095),(.039,.10),(.036,.02),(.001,.02)],(sx+.36,sy+.12,z),bm)                 # 붓통과 붓
    for a,c_ in ((.3,(.30,.12,.04)),(2.2,(.06,.05,.05)),(4.4,(.45,.30,.12))): x_,y_=sx+.36+.05*math.cos(a),sy+.12+.03*math.sin(a);rod((sx+.36,sy+.12,z+.03),(x_,y_,z+.20),.005,mat('붓대',c_,.4));LZ([(.005,0),(.008,.012),(.006,.030),(.0005,.046)],(x_,y_,z+.20),mat('붓털',(.30,.22,.13),.9))
    B(.10,.075,.022,(sx+.30,sy+.02,z+.011),mat('벼루',(.030,.030,.034),.5),.006);LZ([(.001,0),(.055,0),(.058,.006),(.014,.012),(.011,.05),(.030,.058),(.030,.064),(.001,.064)],(sx-.36,sy+.11,z),br);cyl(.013,.085,(sx-.36,sy+.11,z+.064),mat('초',(.76,.70,.56),.5,sss=.2));LZ([(.0004,0),(.006,.009),(.0055,.018),(.0004,.040)],(sx-.36,sy+.11,z+.150),GL('촛불',(1,.62,.20),16))
    bangseok(sx+.02,sy+.56,.03,(.30,.035,.045),w=.62);bangseok(-.82,.84,.14,(.055,.10,.20));bangseok(-.80,.86,-.10,(.30,.035,.045),.075)
    e=soban(-1.10,1.42,0,.19,.20);mug(-1.13,1.38,.20,lin('#8fa58f'),1.,(.25,.14,.03),.9);LZ([(.001,0),(.055,0),(.075,.035),(.070,.075),(.040,.095),(.020,.10),(.010,.115),(.001,.12)],(-1.03,1.46,.20),mat('찻주전자',lin('#8fa58f'),.25,coat=.7))
    hanjilamp(.70,1.55,1.98,2.6);hanjilamp(-.62,1.75,2.08,2.6,.17,.26)
    changho(-1.845+.05,1.35,1.0,1.6,.6,dk,4,7,1.4);bpy.context.view_layer.update()
    light((.70,1.55,1.76),None,24,.08,(1,.66,.34),'POINT');light((-.62,1.75,1.88),None,16,.07,(1,.66,.34),'POINT');light((sx-.36,sy+.08,z+.21),None,2.2,.015,(1,.55,.20),'POINT')
    light((-1.6,.2,1.7),(.4,1.8,.8),30,1.0,(1,.80,.55));light((1.2,-2.0,2.4),(.2,2.,1.0),34,1.6,(1,.82,.62));light((-.4,-2.4,1.6),(0,1.9,.9),20,2.,(.72,.78,1))
# ---------- 5. 노래방
def mic(par,loc,rot,c=(.55,.55,.56)):
    e=empty('mic',loc,par);e.rotation_euler=rot;LZ([(.001,-.165),(.012,-.165),(.015,-.15),(.018,-.02),(.021,-.005),(.021,0),(.001,0)],(0,0,0),BK(),par=e);LZ([(.0215,-.004),(.0235,-.002),(.0235,.004),(.0215,.006)],(0,0,0),CR(),par=e);m=mat('마이크망',c,.35,metal=1);g=G(m);g.bump(g.n('TexVoronoi',0,Vector=g.n('TexCoord',3),Scale=330.),1.,.004);t=np.linspace(-PI*.32,PI/2,12);LZ(np.c_[np.cos(t)*.027+.0004,.022+np.sin(t)*.029],(0,0,0),m,par=e);return e
def tamb(x,y,z,rot=(0,0,0),R_=.115):
    e=empty('tb',(x,y,z));e.rotation_euler=rot;r=paint('탬버린',(.55,.04,.05),.3,.6);LZ([(R_-.008,0),(R_,0),(R_+.001,.022),(R_,.045),(R_-.008,.045),(R_-.008,0)],(0,0,0),r,par=e,seg=56);LZ([(.0005,.044),(R_-.004,.044)],(0,0,0),mat('탬버린막',(.72,.67,.56),.6),par=e)
    for a in np.arange(7)*2*PI/7: [LZ([(.0005,0),(.016,.001),(.016,.0025),(.0005,.0045)],((R_+.002)*math.cos(a),(R_+.002)*math.sin(a),.016+.007*k),CR(),par=e,seg=20) for k in (0,1)]
def norae():
    """노래방: 자막 화면, 네온 음표, 색줄 조명, 거울 공과 벽의 빛점, 소파와 탬버린"""
    y=2.45;R=np.random.default_rng(8);c=Cv(900,650,'#2a2140')
    for k in range(9): c.r(k*100+3,0,k*100+97,650,('#31264b','#2c2245')[k%2],4)
    for k in range(70): x,yy=R.uniform(0,900),R.uniform(20,520);q=R.uniform(4,9);c.e(x,yy,q*1.25,q,('#7a62b8','#9c5f9e','#5a72b8','#b58a6a')[k%4])
    c.blur(1.6);w=mat('노래방벽',(.1,.08,.18),.6);g=G(w);v=g.map(ax_(g,'xz'),(1/3.6,1/2.6,1),loc=(.5,.5,0));im=g.img(c.out(1.),v,'빛점');g.p(g.b['Base Color'],im);g.p(g.b['Emission Color'],im);g.b['Emission Strength'].default_value=.55
    sd=plaster('노래방옆벽',(.10,.065,.16));room_(w,tile('노래방바닥',(.085,.075,.10),(.070,.062,.085),.60,.60,'xy',(.02,.02,.03),.003,0,.32,.25,.35),-1.85,1.75,y,side=(sd,sd),ceil=plaster('노래방천장',(.13,.11,.17),H=9),base=BK())
    pk,bl,am=(1,.09,.42),(.10,.34,1),(1,.52,.12)
    # 천장 턱과 색줄
    cd=paint('턱',(.16,.12,.22));B(3.6,.34,.10,(-.05,y-.17,2.50),cd,.006);B(3.5,.012,.022,(-.05,y-.355,2.462),GL('줄분홍',pk,5),.003);B(3.6,.02,.02,(-.05,y-.012,1.06),GL('줄파랑',bl,4),.003)
    # 허리 아래 누빔판
    pd=fabric('누빔',(.13,.045,.12),.4,200)
    for k in range(9): B(.40,.09,1.02,(-1.72+.41*k,y-.04,.53),pd,.035)
    # 화면
    c=Cv(900,520,'#1c4a7a')
    for k in range(26): c.r(0,k*20,900,k*20+20,'#%02x%02x%02x'%(int(28+k*7.5),int(74+k*4),int(122+k*1)))
    c.e(690,300,60,60,'#ffd98a');c.p([(0,520),(0,330),(170,250),(330,340),(520,270),(720,360),(900,300),(900,520)],'#20304f');c.p([(0,520),(0,420),(260,360),(560,430),(900,390),(900,520)],'#131d33');c.r(0,395,900,520,'#0d1424')
    for x,t_,q in ((292,'오늘도 웃으며','#ffd23c'),(655,'함께 불러요','#ffffff')): [c.t(x+a,458+b,t_,60,'#000000') for a,b in ((3,3),(-2,0))];c.t(x,458,t_,60,q)
    c.r(24,22,150,66,'#e0366e',8);c.t(87,44,'98점',32,'#ffffff');tv(.70,1.86,1.10,.64,y-.09,c.out(1.),1.5)
    # 네온 음표
    e=empty('neon',(-.80,y-.05,1.86));N_=GL('네온',(1,.16,.40),9);N2=GL('네온2',(.12,.75,1),7);TB([(-.13,0,-.14),(-.13,0,.17),(.0,0,.215),(.13,0,.26),(.13,0,-.09)],.011,N_,par=e);t=np.linspace(0,2*PI,26)
    for a,b in ((-.185,-.15),(.075,-.10)): TB(np.c_[a+.056*np.cos(t),0*t,b+.040*np.sin(t)+.015*np.cos(t)],.011,N_,par=e)
    t=np.linspace(0,2*PI,60);TB(np.c_[.34*np.sign(np.cos(t))*np.abs(np.cos(t))**.5,0*t+.01,.05+.33*np.sign(np.sin(t))*np.abs(np.sin(t))**.5],.008,N2,par=e)
    # 거울 공
    n=14;V=[];F=[]
    for i in range(n):
        a0,a1=PI*i/n,PI*(i+1)/n;mm=max(4,int(26*math.sin((a0+a1)/2)))
        for j in range(mm):
            b0,b1=2*PI*j/mm,2*PI*(j+1)/mm;P=np.array([(math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)) for a,b in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))]);q=P.mean(0);P=(q+(P-q)*.90);F.append(tuple(len(V)+k for k in range(4)));V+=list(P*.135)
    bx,by,bz=-.40,1.35,2.27;o=add_mesh('ball',np.array(V),F,mat('거울',(.75,.75,.78),.05,metal=1),smooth=False);o.location=(bx,by,bz);bits([(bx,by,bz)],.131,BK(),seg=24);rod((bx,by,bz+.13),(bx,by,2.6),.006,CR())
    # 소파(ㄱ 자)
    so=mat('인조가죽',(.27,.020,.040),.34,coat=.35);g=G(so);g.bump(g.noise(g.n('TexCoord',3),90,3),.18,.01)
    for k in range(6): x=-1.60+.62*k;B(.612,.60,.16,(x,y-.42,.38),so,.05);B(.612,.17,.46,(x,y-.20,.64),so,.06);bits([(x+a,y-.292,zz) for a in (-.15,.15) for zz in (.58,.74)],.012,so)
    B(3.7,.52,.30,(-.05,y-.40,.15),BK(),.01);B(3.6,.012,.014,(-.05,y-.665,.05),GL('줄밑',pk,3),.003)
    cushion(.38,.36,.14,(1.24,y-.36,.62),fabric('반짝쿠션',(.55,.36,.08),.6),(1.15,.1,-.1))
    # 탁자
    tx,ty,tz=-.98,1.06,.46;gl=mat('유리상판',(.030,.028,.040),.07,coat=1);B(.98,.56,.025,(tx,ty,tz),gl,.010);[B(.05,.05,tz-.02,(tx+a,ty+b,(tz-.02)/2),CR(),.01) for a in (-.42,.42) for b in (-.22,.22)];z=tz+.0126
    tamb(tx+.32,ty-.08,z,(0,0,.3));e=mic(None,(tx+.04,ty-.17,z+.026),(0,PI/2,.35));mic(None,(tx+.02,ty-.09,z+.026),(0,PI/2,.15),(.60,.42,.10));e=empty('sb',(tx-.26,ty-.06,z));e.rotation_euler=(0,0,.2);c=Cv(300,400,'#26305e');c.r(18,18,282,382,None,10,'#e9b84a',5);c.t(150,120,'노래책',62,'#ffd86a');c.e(120,262,26,20,'#ffd86a');c.l([(143,262),(143,190),(196,205)],'#ffd86a',8);Bp(e,.22,.30,.035,(0,0,.0175),paint('노래책',lin('#26305e'),.5),.005);pic(c.out(),.216,.295,(0,0,.0356),(-PI/2,0,0)).parent=e
    for k,(a,b,q) in enumerate(((-.02,.15,'#2e8b57'),(.09,.19,'#d9772b'))): cyl(.033,.115,(tx+a,ty+b,z),paint('캔',lin(q),.25,.6),b=.006);cyl(.028,.003,(tx+a,ty+b,z+.114),CR());LZ([(.0333,.035),(.0335,.036),(.0335,.075),(.0333,.076)],(tx+a,ty+b,z),mat('캔띠',(.75,.72,.64),.4))
    pl=mat('접시2',(.70,.70,.68),.2,coat=.7);LZ([(.0005,0),(.07,0),(.13,.022),(.128,.025),(.07,.006),(.0005,.005)],(tx+.27,ty+.14,z),pl);P=R.normal(size=(60,3))*np.array([.045,.045,.012])+np.array([0,0,.028]);bits(P,.013,paint('뻥과자',(.72,.52,.24),.8,0),(tx+.27,ty+.14,z),sq=(1.3,.8,.8));remote((tx-.05,ty+.05,z+.009),1.1)
    # 스피커·마이크대
    B(.34,.30,.60,(1.52,1.50,.30),BK(),.02);[(LZ([(r_*.2,.0),(r_*.9,.03),(r_,.034),(r_*1.06,.028)],(1.52,1.348,zz),mat('콘',(.05,.05,.055),.6),(PI/2,0,0)),ring(r_*1.03,.006,(1.52,1.318,zz),CR(),(PI/2,0,0)),bits([(1.52,1.34,zz)],r_*.28,BK())) for r_,zz in ((.115,.21),(.055,.44))]
    x,yy=.80,.80;cyl(.15,.022,(x,yy,0),BK());cyl(.011,1.02,(x,yy,.02),CR());mic(None,(x-.055,yy-.10,1.11),(.75,-.4,0));cyl(.016,.05,(x,yy,.98),BK())
    light((.80,y-.45,1.70),(.2,-.4,.5),20,.8,(.55,.72,1));light((-.86,y-.35,1.8),(-.6,.2,.6),13,.5,(1,.22,.45));light((-.05,y-.5,2.42),(-.05,y,1.2),16,1.6,pk);light((-1.6,.4,2.45),(-.2,1.8,.3),40,.7,(.32,.42,1));light((1.5,.2,2.45),(.6,1.8,.2),34,.7,(1,.30,.62));light((.0,-2.3,2.2),(0,2.2,1.),18,1.6,(.85,.70,1))
    r=np.random.default_rng(4)
    for k in range(16): a=r.uniform(-1.5,1.5);b=r.uniform(.5,1.95);q=r.uniform(.020,.034);LZ([(.0005,0),(q,0)],(a,b,.0015),GL('바닥점',(pk,bl,am,(.6,.35,1))[k%4],.75),seg=14)
# ---------- 6. 은행 창구
def bank():
    """은행 창구: 번호 등, 가림판, 창구 물건, 번호표 기계와 줄 세우는 띠"""
    y=3.3;w=plaster('은행벽',(.64,.62,.56),mot=.06);nv=(.030,.13,.17);sl=wood('은행목',(.42,.255,.12),(.31,.175,.075),1.,.4,wear=.2);fl=tile('은행바닥',(.58,.51,.40),(.54,.47,.365),.60,.60,'xy',(.33,.32,.29),.002,0,.34,.25,.10);room_(w,fl,-2.1,2.1,y,base=paint('은행받이',nv))
    B(4.2,.03,1.15,(0,y-.015,2.03),plaster('은행띠',nv,H=9),.001);boxes([(.045,.03,1.45,(-2.05+.082*k,y-.03,.725)) for k in range(51)],sl,.002)
    # 뒷벽 그림: 저금통, 새싹 동전
    c=Cv(560,380,'#f1e7cf');c.r(0,300,560,380,'#cfe0cf');c.e(190,215,104,82,'#e59a92');c.e(278,205,34,28,'#d98379');[c.e(272+a,205,5,8,'#8d443d') for a in (-0,14)];c.e(235,172,8,9,'#3a2622');[c.r(x,280,x+28,318,'#d98379',6) for x in (130,222)];c.p([(150,142),(176,106),(196,140)],'#d98379');c.r(168,122,218,131,'#8d443d',4);[c.e(400,296-i*24,54,15,('#d59a2e','#eebd4d')[i%2]) for i in range(5)];c.l([(400,186),(400,128)],'#4f8a4a',7);c.e(374,122,28,15,'#62a45b');c.e(428,112,30,16,'#73b56a');framed(c.out(),.98,.66,(-1.02,y-.045,1.98),paint('은행액자',(.62,.60,.55)),coat=.3);rclock(1.12,2.08,y-.03,.17)
    c=Cv(300,420,'#2f6f72');c.p([(0,420),(0,250),(150,180),(300,240),(300,420)],'#3f8a86');c.e(120,150,30,30,'#f2cfae');c.e(190,158,27,27,'#e9c09c');c.r(80,184,160,300,'#f1e2c4',26);c.r(162,190,226,300,'#e8b04a',24);c.r(36,330,264,350,'#f3efe2',5);c.r(66,364,234,380,'#a9cbc6',5);framed(c.out(),.44,.62,(.40,y-.045,1.98),paint('은행액자',(.62,.60,.55)),coat=.3)
    # 창구
    cy=1.62;top=paint('창구상판',(.60,.57,.50),.28,.6,.05);B(4.0,.62,.045,(0,cy,.78),top,.012);B(4.0,.30,.040,(0,cy-.24,1.06),top,.012);B(4.0,.05,1.04,(0,cy-.30,.52),sl,.004);boxes([(4.0,.014,.012,(0,cy-.330,.18+.28*k)) for k in range(3)],BK(),.001);B(4.0,.06,.10,(0,cy-.30,.05),BK(),.004);B(4.0,.012,.018,(0,cy-.335,1.022),GL('창구줄',(1,.80,.50),2.2),.003)
    fr=film_('가림판',(.62,.76,.76),.34,.25)
    for x in (-1.36,0.,1.36): B(.022,.52,.48,(x,cy-.10,1.32),fr,.006);B(.03,.54,.02,(x,cy-.10,1.09),CR(),.004)
    for k,x in enumerate((-.70,.70)):
        # 번호 등
        s_=empty('ns',(x,cy-.10,2.10));Bp(s_,.74,.10,.30,(0,0,0),paint('번호등틀',nv,.4),.012);c=Cv(470,186,'#0f4a57');c.r(10,10,176,176,'#f6f1e2',14);c.t(93,98,str(k+2),146,'#0f4a57',wt='ExtraBold');c.r(192,26,456,160,'#120707',8);c.t(324,97,('128','131')[k],116,'#ff5a35',wt='ExtraBold');pic(c.out(1.),.70,.277,(0,-.052,0),emit=1.35,name='번호등').parent=s_;[rod((x+a,cy-.10,2.25),(x+a,cy-.10,2.6),.008,CR()) for a in (-.28,.28)]
        # 직원 자리
        fchair(x,2.55,PI,fabric('직원의자',(.045,.06,.075),.3),BK(),.50,.52,.50);m_=empty('mo',(x+.26,2.02,.80));m_.rotation_euler=(0,0,PI-.45);Bp(m_,.50,.035,.31,(0,0,.36),BK(),.01);Bp(m_,.05,.03,.22,(0,.02,.12),BK(),.006);Bp(m_,.22,.18,.012,(0,.01,.006),BK(),.005)
        z=1.081;cyl(.040,.014,(x-.30,cy-.30,z),BK());rod((x-.30,cy-.30,z+.012),(x-.265,cy-.33,z+.15),.0045,mat('볼펜',(.05,.09,.30),.3,coat=.6));a=np.linspace(0,1,24);TB(np.c_[x-.30-.10*a,cy-.30+.03*np.sin(a*9),z+.02-.016*a],.0022,CR())
        e=empty('tr',(x+.02,cy-.27,z));Bp(e,.26,.17,.014,(0,0,.007),paint('돈접시',(.13,.055,.04),.35,.4),.006);Bp(e,.22,.13,.004,(0,0,.0145),fabric('깔판',(.05,.13,.10),.3),.001)
        for i in range(3): Bp(e,.145,.068,.0012,(-.015+.012*i,-.005+.004*i,.0175+.0014*i),paint('만원권',(.33,.44,.24),.8,0,.25,40),.0003,(0,0,.12*i-.1))
        c=Cv(180,260,('#d9a53a','#3f8a86')[k]);c.r(18,18,162,120,'#f3ecd8',6);[c.r(18,140+i*26,150-24*(i%2),152+i*26,'#f3ecd8',4) for i in range(4)]
        e=empty('br',(x+.34,cy-.24,z));Bp(e,.24,.09,.02,(0,0,.01),film_('꽂이',(.8,.85,.85),.35),.004);[setattr(pic(c.out(),.10,.16,(a,.01+.01*j,.10),(-.20,0,b),name='안내지'),'parent',e) for j,(a,b) in enumerate(((-.058,.05),(.058,-.04),(-.05,.0)))]
    e=empty('cc',(-.98,cy-.28,1.081));e.rotation_euler=(0,0,.2);Bp(e,.12,.17,.022,(0,0,.018),BK(),.006,(.12,0,0));Bp(e,.095,.035,.004,(0,.052,.036),mat('액정',(.30,.36,.26),.2,coat=.5),.001,(.12,0,0));boxes([(.017,.014,.006,(-.036+.024*i,-.055+.021*j,.026+.0025*j)) for i in range(4) for j in range(4)],paint('계산기키',(.58,.57,.53)),.001,par=e)
    v,f=lathe([(.001,0),(.05,0),(.062,.05),(.05,.09),(.052,.095),(.045,.095),(.001,.06)],36);at(add_mesh('사탕그릇',v,f,film_('유리그릇',(.75,.82,.82),.35)),(1.18,cy-.28,1.081));R=np.random.default_rng(3);P=np.c_[R.uniform(-.036,.036,(26,2)),R.uniform(.06,.095,26)];[bits(P[k::4],.012,mat('사탕',q,.25,coat=.6),(1.18,cy-.28,1.081),sq=(1.4,.8,.8)) for k,q in enumerate(((.62,.06,.05),(.72,.42,.05),(.10,.36,.12),(.72,.68,.60)))]
    B(.14,.20,.10,(-1.12,2.02,.85),paint('서류함',(.25,.28,.30)),.006);[B(.21,.29,.004,(-1.02+.01*k,1.80,.806+.005*k),paint('서류',(.70,.69,.64),.8),.001,(0,0,.1*k)) for k in range(4)];orchid(1.18,2.0,.80,.9)
    # 번호표 기계 · 줄 띠
    e=empty('tk',(-.80,1.05,0));e.rotation_euler=(0,0,.30);m=paint('번호표기',(.62,.62,.59),.35,.4);Bp(e,.06,.06,.92,(0,0,.47),CR(),.01);LZ([(.001,0),(.15,0),(.155,.012),(.03,.028),(.001,.028)],(0,0,0),CR(),par=e);Bp(e,.28,.20,.30,(0,0,1.03),m,.03);c=Cv(260,260,'#0f4a57');c.t(130,58,'번호표',58,'#f4f0e2');c.r(40,104,220,222,'#1a0b08',10);c.t(130,166,'133',96,'#ff6a3d',wt='ExtraBold');pic(c.out(1.),.22,.22,(0,-.103,1.055),emit=.9,name='번호표화면').parent=e;Bp(e,.13,.02,.012,(0,-.103,.915),BK(),.003);pic(Cv(80,120,'#f6f3ea').out(),.075,.11,(0,-.112,.862),curl=.03).parent=e
    for x,yy in ((.86,.72),(1.42,1.05)): LZ([(.001,0),(.13,0),(.135,.010),(.05,.026),(.022,.04),(.022,.88),(.030,.89),(.030,.93),(.001,.94)],(x,yy,0),CR(),seg=48)
    a=np.linspace(0,1,24);X=.86+.56*a;Y=.72+.33*a;Z=.90-.05*np.sin(a*PI);V=np.concatenate([np.c_[X,Y,Z+.025],np.c_[X,Y,Z-.025]]);add_mesh('띠',V,[(i,i+1,i+25,i+24) for i in range(23)],fabric('줄띠',(.35,.035,.05),.3))
    plant(-1.42,2.95,0,1.7,3)
    for x in (-.8,.8): lamp_panel(x,2.35,2.6,.60,.45,(1,.96,.88),3.)
    light((0,.8,2.5),(0,1.5,.8),64,1.8,(1,.96,.90));light((0,1.2,1.5),(0,2.0,2.6),22,1.6,(1,.93,.82));light((0,2.5,2.5),(0,3.1,1.2),34,1.6,(1,.93,.82));light((.6,-2.2,2.3),(0,2.4,1.1),60,1.8,(1,.97,.92))
    [light((x,cy-.14,1.93),(x,cy-.2,1.),4,.3,(1,.88,.70)) for x in (-.70,.70)]
# ---------- 7. 동네 커피숍
def _street():
    """창밖 골목(흐릿한 해 질 녘 불빛, 간판은 글자 없는 색판)"""
    c=Cv(520,560,'#e8c79a')
    for k in range(28): t=k/27;c.r(0,k*20,520,k*20+20,'#%02x%02x%02x'%tuple(int(a+(b-a)*t) for a,b in ((150,244),(172,196),(205,146))))
    R=np.random.default_rng(5)
    for x0,w,t,q in ((0,150,150,'#8a7568'),(140,120,210,'#a08674'),(255,140,120,'#77685f'),(390,140,190,'#93796a')):
        c.r(x0,t,x0+w,470,q);[c.r(x0+14+i*32,t+18+j*46,x0+34+i*32,t+44+j*46,'#ffdf9a' if R.random()<.45 else '#5f5a5c') for i in range(int((w-14)//32)) for j in range(4)]
    for x0,q in ((12,'#d2604a'),(160,'#4d8f86'),(272,'#e0a23c'),(402,'#5a78a8')): c.r(x0,386,x0+104,412,q,3);c.r(x0+6,416,x0+98,470,'#ffe9bd')
    c.r(0,470,520,560,'#8f8076');c.blur(3.2);[c.e(R.uniform(10,510),R.uniform(330,470),r,r,q) for r,q in zip(R.uniform(7,15,12),['#ffe2a0','#ffb98a','#fff0cc']*4)];c.blur(2.);return c.out()
def cafe():
    """동네 커피숍: 큰 창과 골목 불빛, 칠판 메뉴, 갓등, 계모임 탁자(장부·봉투·돋보기)"""
    y=2.65;dk=wood('짙은카페목',(.20,.088,.036),(.10,.040,.016),1.,.4);md=wood('카페목',(.44,.25,.11),(.30,.155,.06),1.,.36);br=tile('흰벽돌',(.56,.50,.41),(.50,.435,.35),.235,.078,'xz',(.38,.34,.28),.009,.5,.8,0,.12,.16);pw=plaster('카페벽',(.50,.42,.31),mot=.1)
    room_(br,wood('카페마루',(.30,.155,.07),(.18,.082,.034),1,.32,.13),-1.95,1.80,y,side=(pw,pw),base=dk,ceil=plaster('카페천장',(.58,.53,.45),H=9));[B(.11,7,.12,(x,-.5,2.54),dk,.012) for x in (-1.25,.05,1.35)]
    wx,wz,ww,wh=.86,1.50,1.30,1.38;pic(_street(),ww,wh,(wx,y-.02,wz),emit=2.0,name='골목')
    for a,b,c_,d in ((0,wh/2,ww+.12,.07),(0,-wh/2,ww+.12,.07),(-ww/2,0,.07,wh),(ww/2,0,.07,wh),(0,0,.035,wh),(0,.32,ww,.030)): B(c_,.09,d,(wx+a,y-.045,wz+b),dk,.008)
    B(ww+.22,.20,.035,(wx,y-.10,wz-wh/2-.045),dk,.008);cm=sheer('카페가리개',(.72,.62,.46));curtain(wx-ww/2+.03,wx+ww/2-.03,wz-.68,wz-.18,y-.11,cm,13,4,.016);rod((wx-ww/2,y-.11,wz-.175),(wx+ww/2,y-.11,wz-.175),.008,mat('놋봉',(.45,.30,.12),.3,metal=1))
    for k,(x,s_) in enumerate(((.42,1.),(.62,.8),(1.36,1.1))): pot2(x,y-.17,wz-wh/2-.026,.055*s_,.10*s_,((.50,.23,.12),(.60,.56,.48),(.20,.26,.24))[k]);blades((x,y-.17,wz-wh/2+.06*s_),17,.24*s_,.016*s_,leafm(),k+4,.8,.7)
    # 왼쪽: 칠판 메뉴, 만드는 곳
    c=Cv(560,420,'#27302c');R=np.random.default_rng(2);[c.e(R.uniform(0,560),R.uniform(0,420),R.uniform(30,80),R.uniform(12,30),('#2b3531','#303a36')[i%2]) for i in range(40)];c.blur(8);q='#efe9d8'
    c.t(280,46,'오늘의 차',52,'#f3d9a0');c.l([(150,82),(410,82)],q,2)
    for i,t_ in enumerate(('쌍화차','대추차','커피')): yy=136+i*84;c.t(196,yy,t_,50,q,'lm');c.l([(372,yy+12),(520,yy+12)],'#b8b2a2',2);x,y_=100,yy;c.r(x-26,y_-20,x+22,y_+20,None,8,q,3.5);c.a(x+24,y_,13,12,-90,90,q,3.5);[c.l([(x-14+a,y_-28),(x-9+a,y_-36),(x-14+a,y_-44)],q,2.5) for a in (0,14)]
    framed(c.out(),.84,.62,(-.88,y-.012,1.92),md,t=.035,rough=.85,coat=0)
    B(1.75,.56,.05,(-1.10,y-.62,1.00),md,.012);B(1.72,.04,.98,(-1.10,y-.88,.50),dk,.006);boxes([(.10,.02,.84,(-1.90+.118*k,y-.905,.50)) for k in range(14)],paint('판자',(.16,.24,.215),.55),.003)
    e=empty('es',(-1.18,y-.60,1.025));st=steel();Bp(e,.52,.38,.10,(0,0,.06),st,.015);Bp(e,.52,.20,.30,(0,.09,.24),paint('기계옆',(.42,.045,.035),.25,.7),.02);Bp(e,.54,.40,.05,(0,0,.40),st,.015);[(cyl(.032,.05,(a,-.08,.29),CR(),par=e),TB([(a,-.10,.285),(a,-.16,.278),(a,-.22,.27)],.012,BK(),par=e)) for a in (-.12,.12)];[mug(-.17+.085*k,.02+.07*(k%2),.425,(.70,.66,.58),k*1.3,s=.8,par=e) for k in range(5)];mug(-.12,-.09,.112,(.70,.66,.58),.4,s=.8,par=e)
    for k,q in enumerate(((.55,.30,.12),(.30,.13,.05),(.62,.50,.26))): x=-.70+.13*k;LZ([(.001,0),(.048,0),(.050,.01),(.050,.12),(.042,.14),(.001,.14)],(x,y-.62,1.025),film_('찻잎통',(.78,.80,.76),.28));bits(np.c_[np.random.default_rng(k).uniform(-.03,.03,(40,2)),np.random.default_rng(k+9).uniform(.012,.10,40)],.013,mat('찻잎',q,.8),(x,y-.62,1.025));cyl(.044,.022,(x,y-.62,1.163),dk)
    e=empty('ck',(-.38,y-.66,1.025));tr=mat('받침',(.72,.70,.64),.2,coat=.7);cyl(.13,.012,(0,0,.06),tr,par=e);cyl(.03,.06,(0,0,0),tr,par=e);LZ([(.001,0),(.095,0),(.10,.008),(.10,.075),(.092,.085),(.001,.085)],(0,0,.072),paint('케이크',(.68,.55,.36),.7,0),par=e);bits([(.07*math.cos(a),.07*math.sin(a),.165) for a in np.arange(7)*.897],.014,mat('딸기',(.55,.04,.03),.3,coat=.5),par=e)
    sh=paint('법랑갓',(.045,.13,.11),.28,.7);pr=[(.150,0),(.153,.004),(.125,.045),(.060,.085),(.030,.10),(.028,.14)];pendant(.86,1.05,1.86,2.6,pr,sh,2.);pendant(-.72,1.30,1.96,2.6,pr,sh,2.)
    # 계모임 탁자
    tx,ty,tz=.98,1.02,.71;LZ([(.001,0),(.40,0),(.415,.010),(.415,.024),(.405,.032),(.001,.032)],(tx,ty,tz-.032),md,seg=72);cyl(.028,tz-.05,(tx,ty,.02),BK());LZ([(.001,0),(.24,0),(.245,.012),(.05,.035),(.001,.035)],(tx,ty,0),BK(),seg=48);z=tz+.0005
    mug(tx-.24,ty-.12,z,lin('#d9cdb2'),2.6);mug(tx+.06,ty+.24,z,lin('#a9573f'),.4);mug(tx-.18,ty+.17,z,lin('#5f7f78'),1.6);pl=mat('접시3',(.72,.70,.64),.2,coat=.7);LZ([(.0005,0),(.06,0),(.095,.010),(.094,.013),(.06,.004),(.0005,.004)],(tx+.17,ty+.05,z),pl);bits(np.random.default_rng(1).normal(size=(9,3))*np.array([.026,.026,.004])+np.array([0,0,.016]),.017,paint('과자',(.55,.32,.12),.8,0),(tx+.17,ty+.05,z),sq=(1,1,.5))
    e=empty('nb',(tx-.06,ty-.18,z));e.rotation_euler=(0,0,.16);c=Cv(420,290,'#f3ecd9');[c.l([(14,44+i*30),(406,44+i*30)],'#b9c4cc',1.4) for i in range(8)];c.l([(210,0),(210,290)],'#a79c86',4);R=np.random.default_rng(6)
    for s_ in (0,208):
        for i in range(5): c.l([(s_+24,36+i*30),(s_+24+R.uniform(40,70),34+i*30)],'#3a4a78',4);c.l([(s_+116,36+i*30),(s_+168,35+i*30)],'#3a4a78',4);c.a(s_+184,34+i*30,8,8,0,360,'#c0392b',2.5)
    Bp(e,.30,.21,.012,(0,0,.006),paint('장부표지',(.055,.12,.20),.6),.002);pic(c.out(),.29,.20,(0,0,.0128),(-PI/2,0,0)).parent=e;rod((.03,-.03,.018),(.13,.045,.018),.0045,mat('볼펜2',(.05,.05,.06),.3,coat=.5),e)
    for k in range(3): Bp(None,.20,.095,.003,(tx+.15+.012*k,ty-.20+.010*k,z+.002+.0032*k),paint('봉투',(.72,.66,.50),.8,0),.0006,(0,0,-.25+.16*k))
    e=empty('gl',(tx-.27,ty+.02,z+.018));e.rotation_euler=(PI/2-.1,0,1.1);bw=mat('안경테',(.16,.055,.02),.3,coat=.6);[ring(.021,.0022,(a,0,0),bw,None,e) for a in (-.026,.026)];rod((-.006,.004,0),(.006,.004,0),.0018,bw,e);[rod((a,.004,0),(a*.9,-.010,-.10),.0018,bw,e) for a in (-.047,.047)]
    sf=fabric('카페방석',(.40,.17,.07),.4);fchair(tx+.10,ty+.62,.0,sf,dk);fchair(tx-.62,ty+.52,.9,sf,dk);fchair(tx+.62,ty-.10,-1.75,sf,dk)
    e=empty('hb',(tx+.12,ty+.54,.475));bg=mat('핸드백',(.30,.035,.05),.4,coat=.3);Bp(e,.27,.12,.20,(0,0,.10),bg,.035);a=np.linspace(0,PI,18);[TB(np.c_[.075*np.cos(a),0*a+b,.19+.11*np.sin(a)],.006,bg,par=e) for b in (-.04,.04)];cyl(.012,.008,(0,-.06,.15),mat('금장식',(.55,.36,.12),.25,metal=1),(PI/2,0,0),e)
    # 왼쪽 앞 작은 탁자와 꽃
    lx,ly=-1.05,.98;LZ([(.001,0),(.30,0),(.312,.010),(.312,.022),(.30,.03),(.001,.03)],(lx,ly,.68),md,seg=64);cyl(.026,.66,(lx,ly,.02),BK());LZ([(.001,0),(.20,0),(.205,.012),(.05,.03),(.001,.03)],(lx,ly,0),BK(),seg=48);mug(lx+.12,ly-.08,.7105,lin('#d9cdb2'),.5);fchair(lx-.02,ly+.52,.1,sf,dk);LZ([(.001,0),(.03,0),(.034,.02),(.022,.10),(.018,.14),(.022,.15),(.018,.15),(.014,.10),(.001,.01)],(lx-.06,ly+.06,.7105),mat('꽃병',(.52,.55,.50),.25,coat=.7));fm=[mat('꽃',lin(q),.6) for q in ('#e07a6a','#f0c46a','#e9d9c8')];lf=leafm();hc=mat('꽃심',(.55,.30,.05),.6)
    for k in range(7): a=k*.9;h=.26+.03*(k%3);p=(lx-.06+.055*math.cos(a),ly+.06+.055*math.sin(a),.7105+h);TB([(lx-.06,ly+.06,.80),(lx-.06+.02*math.cos(a),ly+.06+.02*math.sin(a),.71+h*.7),p],.002,lf);bits([(p[0]+.012*math.cos(b),p[1]-.006,p[2]+.012*math.sin(b)) for b in np.arange(5)*1.2566],.009,fm[k%3]);bits([(p[0],p[1]-.012,p[2])],.007,hc)
    light((wx-.05,y-.62,1.75),(.1,-.2,.4),44,.9,(1,.80,.56));light((wx,y-.45,2.2),(wx,y,1.),7,.8,(1,.82,.60));light((.86,1.05,1.80),None,17,.07,(1,.70,.40),'POINT');light((-.72,1.30,1.90),None,15,.07,(1,.70,.40),'POINT');light((-1.0,y-.4,2.45),(-1.0,y,1.7),9,.6,(1,.78,.50));light((-.4,-2.2,2.4),(0,2.2,1.),52,1.8,(1,.88,.72))
# ---------- 8. 상견례 방
def _scroll():
    """족자: 난초 한 포기와 달"""
    c=Cv(230,520,'#e7dcc0');R=np.random.default_rng(4);[c.e(R.uniform(0,230),R.uniform(0,520),24,16,('#e2d6b8','#ebe1c8')[i%2]) for i in range(30)];c.blur(5);c.e(158,120,34,34,'#f3ead2');c.a(158,120,34,34,0,360,'#b9ab88',2)
    for a,L in ((-74,230),(-50,190),(-108,220),(-128,160),(-32,130),(-92,250),(-62,250)):
        r=math.radians(a);P=[(108+L*t*math.cos(r)+(26 if a>-90 else -26)*t*t,430+L*t*math.sin(r)+50*t**3) for t in np.linspace(0,1,14)];[c.l([p,q],'#3f4a3a',1.5+7*math.sin(PI*min(1,(i+1)/13*.9+.08))) for i,(p,q) in enumerate(zip(P,P[1:]))]
    for x,y_ in ((92,236),(140,262)): [c.p([(x,y_),(x+24*math.cos(a)-3,y_+20*math.sin(a)),(x+28*math.cos(a+.25),y_+22*math.sin(a+.25))],'#8f6f8d') for a in (-2.6,-1.9,-1.1,-.4,1.2)]
    c.p([(60,452),(100,424),(160,430),(196,462),(150,478)],'#8c8a78');c.r(186,470,206,490,'#b3382c',2);return c.out()
def sangyeon():
    """상견례 방: 댓잎 그림자 비치는 창호, 긴 상 차림, 한지 갓등, 족자와 난"""
    y=2.50;dk=wood('한정식목',(.21,.080,.030),(.095,.032,.012),1.,.30);w=paper('한정식벽지',(.55,.48,.355),(.62,.54,.40));room_(w,wood('한정식마루',(.33,.165,.07),(.21,.095,.036),1,.26,.15),-1.95,1.85,y,base=dk,crown=dk)
    for k in range(4): changho(-1.46+.60*k,1.18,.60,1.96,y-.05-.02*(k%2),dk,4,8,1.45,(1,.86,.64),'bamboo')
    B(2.52,.14,.09,(-.56,y-.06,2.205),dk,.010);B(2.52,.14,.06,(-.56,y-.06,.17),dk,.008);B(.10,.12,2.55,(.72,y-.05,1.28),dk,.010)
    # 족자, 반닫이와 난
    e=empty('jj',(1.06,y-.02,1.66));quad(.40,.98,(0,0,0),fabric('족자비단',lin('#56706a'),.5)).parent=e;pic(_scroll(),.32,.72,(0,-.004,.0),rough=.8).parent=e;ax=mat('축',(.55,.36,.12),.3,metal=1)
    for z in (.49,-.49): rod((-.23,0,z),(.23,0,z),.013,dk,e);bits([(-.235,0,z),(.235,0,z)],.017,ax,par=e)
    TB([(-.12,0,.50),(0,0,.60),(.12,0,.50)],.003,mat('끈',(.45,.05,.04),.6),par=e)
    B(.84,.36,.52,(1.22,y-.22,.30),dk,.012);B(.90,.40,.03,(1.22,y-.22,.575),dk,.010);br=mat('놋장석',(.52,.34,.12),.28,metal=1);[B(.10,.006,.14,(1.22+a,y-.404,.36),br,.004) for a in (-.27,0,.27)];[B(.06,.006,.06,(1.22+a,y-.404,b),br,.004) for a in (-.37,.37) for b in (.52,.08)];orchid(.96,y-.24,.59,1.05,(.24,.34,.29));celadon(1.28,y-.24,.59,.85)
    # 상
    tx,ty,tz=.0,1.30,.73;B(2.75,.80,.045,(tx,ty,tz-.022),dk,.012);B(2.6,.66,.08,(tx,ty,tz-.085),dk,.006);[B(.08,.08,tz-.05,(tx+a,ty+b,(tz-.05)/2),dk,.012) for a in (-1.28,1.28) for b in (-.32,.32)]
    B(2.76,.36,.004,(tx,ty,tz+.002),fabric('상보',(.70,.66,.56),.3,300,.25,.05),.001);z=tz+.004;po=mat('백자',(.76,.76,.72),.16,coat=.8);yu=mat('유기',(.56,.38,.13),.26,metal=1)
    F=(('#3f7a2c','#6a9a44','#efe2a0'),('#c23a1e','#e0602c','#f0d9a8'),('#e9b43a','#f4d060','#d8602c'),('#6a3a1c','#8a5228','#c98a4a'),('#e8dcc0','#d9c49a','#7aa05a'),('#7a3f86','#5a8f4a','#e6b84a'))
    for s_ in (-1,1):
        for x in (.46,.98): X=s_*x;bowl(X-.08,ty-.27,z,.055,.050,yu,('#f7f3e6','#f2ecda'),1,64,.085);bowl(X+.055,ty-.27,z,.058,.045,yu);LZ([(.0005,.034),(.050,.034)],(X+.055,ty-.27,z),mat('맑은국',(.40,.24,.07),.08,coat=.7));e=empty('sj',(X+.155,ty-.26,z+.003));boxes([(.006,.19,.004,(.010,0,0)),(.0035,.21,.0035,(-.006,0,0)),(.0035,.21,.0035,(-.013,0,0))],yu,.001,par=e);bits([(.010,.10,0)],.018,yu,par=e,sq=(1,1.4,.3));cyl(.024,.055,(X+.15,ty-.09,z),po)
        for k,(a,b) in enumerate(((.36,.02),(.53,.05),(.70,.0),(.87,.05),(1.04,.02),(1.20,.05),(.44,.20),(.98,.20),(1.20,.22))): bowl(s_*a,ty+b,z,.056+.010*(k%2),.026,po,F[(k+(s_>0)*2)%6],k+(s_>0)*20,34)
        X=s_*.72;LZ([(.0005,0),(.09,0),(.145,.016),(.144,.020),(.09,.007),(.0005,.007)],(X,ty+.18,z),po);bits([(X+.085*math.cos(a)*q,ty+.18+.085*math.sin(a)*q,z+.018+.006*(i%3)) for i,(a,q) in enumerate(zip(np.arange(14)*.9,(1,.9,1,.45)*4))],.030,paint('전',(.66,.40,.10),.55,.2,.35,60),sq=(1,1,.32))
        LZ([(.001,0),(.040,0),(.044,.01),(.044,.15),(.022,.20),(.020,.23),(.001,.23)],(s_*.29,ty+.22,z),film_('물병',(.62,.76,.76),.35))
    sf=fabric('비단방석',(.30,.045,.05),.6,300);[fchair(a,2.03,.0,sf,dk,.45,.62) for a in (-1.12,-.60,.60,1.14)]
    pp=GL('한지갓',(1,.70,.38),2.5);n=72;t=np.linspace(0,2*PI,n,endpoint=False);rr=lambda q:.175*math.sin(PI*(.16+.68*q))**.6
    for x in (-.70,.74):
        V=np.concatenate([np.c_[rr(q)*np.cos(t),rr(q)*np.sin(t),0*t+.24*q] for q in np.linspace(0,1,13)]);at(add_mesh('갓2',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(12) for j in range(n)],pp),(x,1.30,1.98));[ring(rr(q)+.001,.0022,(x,1.30,1.98+.24*q),dk) for q in np.linspace(0,1,7)];rod((x,1.30,2.22),(x,1.30,2.6),.004,BK());cyl(.05,.02,(x,1.30,2.58),dk)
    light((-.70,1.30,1.95),None,19,.12,(1,.72,.42),'POINT');light((.74,1.30,1.95),None,19,.12,(1,.72,.42),'POINT');light((-.4,2.30,1.4),(-.2,.2,.5),26,1.6,(1,.86,.66));light((.3,-2.2,2.4),(0,2.3,1.),58,1.8,(1,.88,.70));light((1.4,1.3,2.5),(1.4,2.4,1.2),12,.6,(1,.82,.58))
# ---------- 9. 찜질방
def towelhead(x,y,z,rz=0.):
    """양머리 수건"""
    m=fabric('수건',(.74,.66,.50),.7,170,.8,.08);e=empty('yg',(x,y,z));e.rotation_euler=(0,0,rz);v,f=mesh_sdf(lambda P:smax(smax(ell(P,(0,0,.05),(.115,.115,.085)),-ell(P,(0,0,.02),(.098,.098,.085)),.01),-(P[:,2]-.002),.004),(-.14,-.14,-.02),(.14,.14,.16),.009);add_mesh('모',v,f,m,parent=e)
    for s_ in (-1,1): v,f=lathe([(.001,-.028),(.030,-.030),(.052,-.018),(.058,0),(.050,.018),(.030,.024),(.026,.012),(.014,.018),(.001,.010)],32);at(add_mesh('귀말이',v,f,m),(s_*.125,0,.055),(0,s_*PI/2,0),e)
def jjim():
    """찜질방 휴게실: 황토벽, 불가마 입구의 붉은 빛, 목침과 자리, 식혜와 구운 달걀"""
    y=2.55;w=mat('황토벽',(.47,.27,.125),.92);g=G(w);ob=g.n('TexCoord',3);c,_=grime(g,(.47,.27,.125),2.6);c=g.mix(1.,c,g.gray(g.rng(g.noise(ob,2.4,5,.8),.3,.7,.78,1.12)),'MULTIPLY');st=g.noise(g.map(ob,(55,55,9),(0,.8,0)),1.,2,.4);c=g.mix(g.rng(st,.68,.74,0,.55),c,(.62,.47,.24));g.p(g.b['Base Color'],c);g.bump(g.noise(ob,26,4),.35,.03);g.bump(st,.2,.01)
    sw=wood('편백',(.52,.33,.16),(.40,.235,.10),1.,.5);dk=wood('찜질목',(.27,.125,.05),(.14,.058,.022),1.,.42);room_(w,wood('찜질마루',(.50,.285,.12),(.36,.185,.07),1,.32,.12),-1.95,1.85,y,base=dk,ceil=wood('편백천장',(.44,.27,.13),(.33,.19,.08),1.,.6,.14))
    # 불가마 입구
    gx=-.80;ir=.44;hz=.92;R=np.random.default_rng(5);ms=[mat('돌%d'%k,q,.85) for k,q in enumerate(((.24,.19,.145),(.19,.155,.12),(.28,.21,.145),(.16,.135,.115)))]
    for m_ in ms: g=G(m_);g.bump(g.noise(g.n('TexCoord',3),18,5),.7,.03)
    for r_ in (ir+.085,ir+.245):
        n=int(PI*r_/.17)
        for i in range(n): a=PI*(i+.5)/n;B(.150,.26+.05*R.random(),PI*r_/n-.014,(gx+r_*math.cos(a),y-.13,hz+r_*math.sin(a)),ms[R.integers(4)],.035,(0,-a,0))
        for s_ in (-1,1):
            for j in range(5): h=hz/5;B(.150,.26+.05*R.random(),h-.014,(gx+s_*r_,y-.13,h*(j+.5)),ms[R.integers(4)],.035,(0,R.uniform(-.03,.03),0))
    n=30;a=np.linspace(0,PI,n);V=np.r_[[[gx-ir,y-.02,0],[gx+ir,y-.02,0]],np.c_[gx+ir*np.cos(a),0*a+y-.02,hz+ir*np.sin(a)]]
    N_=256;yy,xx=np.mgrid[0:1:N_*1j,0:1:N_*1j];q=np.exp(-(((xx-.5)/.36)**2+((yy-.78)/.52)**2));im=np.stack([.10+.95*q,.018+.36*q**1.5,.004+.07*q**2.4],-1);rr=np.random.default_rng(1)
    for i in range(16): cx,cy=rr.uniform(.12,.88),rr.uniform(.80,.97);im+=np.exp(-(((xx-cx)/.05)**2+((yy-cy)/.035)**2))[...,None]*np.array([.5,.17,.02])
    o=add_mesh('가마속',V,[tuple([0,1]+list(range(2,2+n)))],imgmat('불빛가마',im,.9,0,.85),smooth=False);setuv(o,np.c_[(V[:,0]-gx)/(2*ir)+.5,V[:,2]/(hz+ir)])
    B(.80,.10,.05,(gx,y-.27,.05),dk,.012);curtain(gx-ir+.01,gx+ir-.01,hz+.06,hz+ir-.06,y-.10,fabric('가마발',(.26,.19,.105),.2,60,1.,.2),8,1,.018)
    # 편백 널벽 + 온도판 + 수건 선반
    for k in range(12): B(.150,.03,2.5,(.25+.155*k,y-.02,1.28),sw,.006)
    B(.07,.07,2.55,(.14,y-.035,1.28),dk,.01);e=empty('tp',(.88,y-.075,2.02));Bp(e,.72,.05,.30,(0,0,0),dk,.012);c=Cv(480,184,'#160a06');c.t(130,94,'황토방',74,'#ffcf8a');c.t(350,96,'62℃',94,'#ff5a30',wt='ExtraBold');pic(c.out(1.),.66,.252,(0,-.027,0),emit=1.5,name='온도판').parent=e
    B(1.10,.26,.028,(1.0,y-.16,1.62),dk,.006);B(1.10,.26,.028,(1.0,y-.16,1.28),dk,.006);[B(.028,.24,.55,(1.0+a,y-.15,1.42),dk,.006) for a in (-.54,.54)];T=[fabric('수건%d'%k,q,.7,170,.8,.08) for k,q in enumerate(((.62,.36,.14),(.74,.68,.55),(.42,.13,.09)))]
    for i in range(4):
        for j in range(5 if i%2 else 4): B(.225,.20,.044,(.60+.265*i,y-.17,1.317+.047*j),T[(i+(j>2))%3],.018,(0,0,R.uniform(-.04,.04)))
    for i in range(5): LZ([(.012,0),(.048,0),(.050,.10),(.045,.20),(.012,.20)],(.62+.115*i,y-.08,1.685),T[(i*2)%3],(PI/2,0,0),seg=28)
    towelhead(1.32,y-.17,1.634,.2)
    # 바닥: 자리, 목침, 소반
    mt=[fabric('자리%d'%k,q,.4,120,.6,.1) for k,q in enumerate(((.50,.19,.075),(.17,.24,.19)))];B(.62,1.55,.035,(-.98,1.15,.018),mt[0],.015,(0,0,.05));B(.62,1.5,.035,(1.10,1.55,.018),mt[1],.015,(0,0,-.08))
    def mok(x,y_,z,r): v,f=mesh_sdf(lambda P:smax(np.max(np.abs(P)-np.array([.145,.055,.045]),axis=1)-.008,-ell(P,(0,0,.215),(.30,.4,.185)),.012),(-.17,-.08,-.07),(.17,.08,.07),.0075);at(add_mesh('목침',v,f,dk),(x,y_,z),(0,0,r))
    mok(-.95,1.72,.088,.08);mok(1.05,2.05,.088,-.1);[B(.30,.115,.10,(1.52,1.98,.09+.104*k),dk,.014,(0,0,.1*k-.1)) for k in range(4)]
    sx,sy=.88,.98;soban(sx,sy,0,.255,.26);z=.262;bk=mat('달걀바구니',(.45,.27,.11),.8);LZ([(.001,0),(.075,0),(.105,.05),(.110,.055),(.100,.055),(.070,.012),(.001,.012)],(sx-.10,sy+.04,z),bk);eg=paint('구운달걀',(.36,.165,.065),.5,.15,.18,14);bits([(-.045,-.02,.045),(.035,-.035,.045),(.0,.045,.045),(.055,.03,.045),(-.05,.045,.042),(.0,-.0,.082)],.029,eg,(sx-.10,sy+.04,z),sq=(1,.82,.82),seg=20);bits([(sx-.02,sy-.13,z+.024)],.028,mat('깐달걀',(.52,.30,.14),.35,coat=.3),sq=(1.15,.85,.85),seg=20)
    for k,(a,b) in enumerate(((.10,-.09),(.14,.08))): LZ([(.001,0),(.034,0),(.044,.12),(.046,.122),(.041,.12),(.032,.01),(.001,.01)],(sx+a,sy+b,z),film_('식혜잔',(.80,.80,.74),.25));LZ([(.0005,.010),(.031,.010),(.0395,.098),(.0005,.098)],(sx+a,sy+b,z),mat('식혜',(.58,.43,.20),.2,coat=.6));bits(np.c_[np.random.default_rng(k).uniform(-.024,.024,(14,2)),np.full(14,.099)],.005,mat('밥알',(.76,.70,.54),.5),(sx+a,sy+b,z),sq=(1.5,.8,.6));cyl(.004,.17,(sx+a+.01,sy+b,z+.012),paint('빨대',(.60,.12,.08)),(.12,.16,0))
    # 선풍기와 화분
    fx,fy=1.42,1.12;fw=paint('선풍기',(.55,.62,.60),.35,.4);LZ([(.001,0),(.15,0),(.16,.015),(.05,.04),(.001,.04)],(fx,fy,0),fw,seg=48);cyl(.014,.62,(fx,fy,.03),CR());e=empty('fn',(fx,fy-.06,.78));e.rotation_euler=(0,0,-.35);[ring(r_,.0025,(0,-.05,0),CR(),(PI/2,0,0),e) for r_ in (.05,.09,.13,.17)];ring(.185,.007,(0,-.03,0),fw,(PI/2,0,0),e);cyl(.055,.12,(0,.10,0),fw,(PI/2,0,0),e);cyl(.035,.02,(0,-.045,0),fw,(PI/2,0,0),e);bm=paint('날개',(.20,.36,.40),.3,.4)
    for k in range(3): a=k*2.094+.4;v,f=lathe([(.001,-.02),(.06,-.02),(.065,0),(.06,.02),(.001,.02)],24);at(add_mesh('날개',v*np.array([1,1,.12]),f,bm),(.085*math.cos(a),-.01,.085*math.sin(a)),(PI/2-.3,0,0),e)
    plant(-1.62,2.2,0,1.35,4);sansevieria(.30,2.34,0,1.0)
    light((gx,y-.42,.55),(gx+.5,-.2,.25),26,.6,(1,.36,.10));light((gx,y-1.1,1.9),(gx,y,1.1),12,.6,(1,.72,.46));light((.9,1.0,2.5),(.9,2.2,1.),34,.9,(1,.80,.55));light((.9,y-.4,1.86),(.9,y,1.4),3.5,.5,(1,.60,.30));light((.4,-2.2,2.4),(.1,2.3,1.),74,1.8,(1,.86,.70))
# ---------- 조명표와 앞자락
_W,_C,_D=(1,.84,.66),(.95,.97,1),(.80,.90,1)
def _L(side,key,kc,fc,low=5.,fill=4.,floor=2.4,rims=(),room=(),pool=13,pc=_W):
    """side: 주광이 오는 쪽(-1 왼쪽). 배우 앞빛 셋 + 바닥 반사 + 뒤빛(rims) + 방에도 닿는 빛(room) + 발밑 빛웅덩이"""
    return [('c',(1.3*side,-1.5,1.9),.9,key,.8,kc,'C'),('c',(.5*side,-1.8,.55),.35,low,.9,kc,'C'),('c',(-1.3*side,-1.5,1.9),.9,fill,.8,fc,'C'),('c',(0,-.75,.04),.8,floor,1.,fc,'C')]+[('s',p,1.,e,s_,c,'C') for p,e,s_,c in rims]+[('s',p,.2,e,s_,c,'A') for p,e,s_,c in room]+[('c',(-.15,-.25,2.5),0,pool*1.35,.45,pc,'A')]
_1=(1,)*12
LOOK=dict(
 clinic=dict(set=_1,emit=1,L=_L(-1,21,_C,_W,rims=(((-1.3,1.3,2.0),32,.8,_D),((1.4,1.2,2.1),20,.6,(.80,.92,1))),pool=15,pc=(1,.97,.92))),
 ward=dict(set=_1,emit=1,L=_L(1,20,_C,(1,.94,.86),rims=(((-.8,1.3,2.2),30,.6,_D),((.95,1.3,2.2),30,.6,_D)),pool=16,pc=(.97,.98,1))),
 kitchen=dict(set=_1,emit=1,L=_L(-1,21,_W,_W,rims=(((-1.2,1.0,2.0),34,.8,(1,.80,.55)),((1.2,1.2,2.1),20,.6,_D)),pool=14)),
 saju=dict(set=_1,emit=1,L=_L(1,20,(1,.78,.52),(.80,.78,.95),fill=3.5,rims=(((1.1,1.0,1.9),40,.5,(1,.62,.30)),((-1.2,1.1,2.0),26,.5,(1,.70,.40))),pool=13,pc=(1,.80,.55))),
 norae=dict(set=_1,emit=1,L=_L(1,25,(1,.84,.76),(.72,.56,1),low=7,fill=9,rims=(((-1.3,1.0,2.0),46,.5,(1,.20,.50)),((1.3,1.0,2.0),46,.5,(.25,.45,1))),pool=9,pc=(1,.72,.80))),
 bank=dict(set=_1,emit=1,L=_L(-1,21,(1,.93,.84),_C,rims=(((-1.2,1.0,2.2),26,.7,_C),((1.2,1.0,2.2),26,.7,_W)),pool=16,pc=(1,.95,.88))),
 cafe=dict(set=_1,emit=1,L=_L(1,21,(1,.82,.62),(.90,.90,1),rims=(((1.2,1.2,1.9),42,.8,(1,.74,.46)),((-1.2,1.1,2.1),20,.6,(1,.78,.52))),pool=13,pc=(1,.84,.64))),
 sangyeon=dict(set=_1,emit=1,L=_L(1,21,(1,.83,.64),(.95,.90,.92),rims=(((-1.1,1.0,2.1),30,.7,(1,.78,.52)),((1.1,1.0,2.1),30,.7,(1,.78,.52))),pool=14,pc=(1,.86,.68))),
 jjim=dict(set=_1,emit=1,L=_L(1,20,(1,.82,.62),(1,.62,.36),fill=6,rims=(((-1.1,1.1,1.2),46,.6,(1,.38,.12)),((1.2,1.0,2.1),24,.6,(1,.80,.56))),pool=14,pc=(1,.84,.62))))
FRONT=dict(clinic=(-1,(.12,.24,.21),.020,.012),ward=(1,(.10,.12,.13),.018,.002),kitchen=(1,(.16,.13,.10),.018,.002),saju=(-1,(.045,.018,.009),.022,.002),norae=(-1,(.050,.008,.030),.024,.013),bank=(1,(.020,.055,.07),.016,.002),cafe=(-1,(.045,.020,.010),.020,.002),sangyeon=(1,(.045,.018,.008),.022,.002),jjim=(-1,(.13,.070,.030),.022,.012))
def front(n,ca,SC,E,frame_):
    """카메라 바로 앞 흐릿한 문설주(출렁임 .002)나 자락. film.camera 뒤에 부른다"""
    if frame_ not in('full','wide','mid') or n not in FRONT: return
    sd,col,w,A=FRONT[n];c=Vector((ca.location.x/SC,ca.location.y/SC,(ca.location.z+5.2)/SC));D=.38;hw=D*(36*9/16/ca.data.lens)/2;hh=D*18/ca.data.lens;zc=c.z+ca.data.shift_y*2*hh;Z,U=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,40),indexing='ij');ed=hw*(1-2*w-2*A*np.sin(Z*4.2+.6)-.6*A*np.sin(Z*11))
    o=add_mesh('front',np.stack([c.x+sd*(ed+U*.10),c.y+D+.006*np.sin(U*26+Z*3)*(A>.005),zc-hh*1.3+Z*hh*2.6],-1).reshape(-1,3),[(i*40+j,(i+1)*40+j,(i+1)*40+j+1,i*40+j+1) for i in range(59) for j in range(39)],mat('앞자락',col,.9));o.parent=E
NAMES=tuple(LOOK)
PAIR=dict(clinic=("fox","rabbit"),ward=("bear","sheep"),kitchen=("rabbit","bear"),saju=("turtle","raccoon"),norae=("raccoon","magpie"),bank=("sheep","fox"),cafe=("deer","rabbit"),sangyeon=("tiger","sheep"),jjim=("bear","turtle"),hall=("dog","fox"),room=("tiger","deer"),living=("bear","rabbit"))
def shots(n):
    """점검 샷 셋: full 한 마리 · full 두 마리 · mid 한 마리"""
    a,b=PAIR[n];return [dict(set=n,dur=2.4,frame='full',cast=[dict(c=a,a='idle',x=0,y=0)]),dict(set=n,dur=2.4,frame='full',cast=[dict(c=a,a='explain',x=-.33,y=0,turn=14),dict(c=b,a='nod',x=.33,y=0,turn=-14)]),dict(set=n,dur=2.4,frame='mid',cast=[dict(c=b,a='idle',x=0,y=0)])]
if __name__=='__main__':
    import json,subprocess,cv2
    A=sys.argv;out=A[1];w=A[3] if len(A)>3 else '480';J='/tmp/setin.json';S=[]                       # 무대는 +로 여럿, 다섯째 인자는 동물 통일(렌더 시간 견주기)
    for n in A[2].split('+'):
        if len(A)>5: PAIR[n]=(A[5],A[5])
        S+=[shots(n)[int(k)] for k in (A[4].split('+') if len(A)>4 else '012')]
    json.dump(S,open(J,'w'));R=[]
    for k,q in enumerate(S): print(q['set'],flush=True);subprocess.run([sys.executable,'film.py',J,str(k),'/tmp/si','--test','14',w],check=True);R.append(cv2.imread(f'/tmp/si/t{k}_14.png')[...,:3])
    cv2.imwrite(out,np.hstack(R),[1,92])
