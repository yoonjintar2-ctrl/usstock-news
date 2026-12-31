"""바깥·특수 무대 — taxi 택시(앞에서) · taxi_view 택시(뒷자리에서) · dream 꿈속 복도 · funeral 빈소 · wedding 예식장 입구 · entry 현관 · busin 버스 안
 trail 등산로 쉼터 · summit 산 정상 · yard 시골 마당 · market 시장 골목 · park_fall · park_spring 공원 · playground 밤 놀이터 · sunrise 해맞이 바닷가
단위 m. film.py 가 이 파일의 무대 함수·LOOK·front 를 찾아 쓴다. 배우는 y 0 근처, full 반폭 ≈ .241×(3.04+y), 눈높이 z≈1.0(화면 57% 자리), 위 1/4 은 제목 자리.
점검: lab.sh 가지 꼬리표 "py:sets_out.py:taxi+dream,540,0+1" (다섯째 인자는 동물 통일. 무대 +로 여럿, 폭, 샷 번호 0 한 마리 full · 1 두 마리 full · 2 mid)
방사형 줄무늬 금지: 해는 둥근 원과 부드러운 빛만."""
import sys,os
from sets_in import *
from sets_in import _L,_1,_W,_C,_D
import sets,objects as OB
from sets import _E,_poly
H_=OB.hx
def G_(name,c,e,sample=False):
    """빛나는 면. sample=False 면 광원 계산에서 빼서 빠르다"""
    m=mat(name,c,.9,emit=e);m.cycles.emission_sampling='AUTO' if sample else 'NONE';return m
def epic(im,w,h,loc,e=1.,rot=(0,0,0),name='그림빛',alpha=None):
    """빛나는 그림판(하늘·창밖)"""
    o=quad(w,h,loc,imgmat(name,im,.9,0,e),rot);o.data.materials[0].cycles.emission_sampling='NONE'
    if alpha is not None:
        m=o.data.materials[0];g=G(m);k=g.n('RGBToBW',Color=g.img(np.repeat(alpha[...,None],3,2),g.n('TexCoord',2),name+'투명'));t=m.node_tree;out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');g.p(mx.inputs[0],k);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(t.nodes['Principled BSDF'].outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0]);o.visible_shadow=False
    return o
def far(im,Y,hz=.70,e=1.,z=1.):
    """먼 그림: 그림 속 지평선(위에서 hz)이 눈높이에 온다"""
    w=.66*(Y+4);h=w*im.shape[0]/im.shape[1];return epic(im,w,h,(0,Y,z+(hz-.5)*h),e,name='먼그림')
def sun(d,e,c=(1,.92,.80),ang=.03):
    l=bpy.data.lights.new('sun','SUN');l.energy=e/17.85;l.color=c;l.angle=ang;o=bpy.data.objects.new('sun',l);bpy.context.collection.objects.link(o);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();return o      # film.py 가 세기에 17.85 를 곱한다
def ridge(x,b,a,s,k=5): return b+a*(np.sin(x*k+s)*.55+np.sin(x*k*2.3+s*2.1)*.28+np.sin(x*k*5.1+s*3.7)*.12+np.sin(x*k*11+s)*.05)
def skyim(top,low,hz=.70,hills=(),clouds=0.,sunat=None,W=800,H=1200,seed=2,haze=None):
    """하늘 + 겹산. hills=[(지평선 위 높이, 폭, 색, 씨앗)] 색은 '#rrggbb'. sunat=(x,y,반지름,색) 둥근 해와 부드러운 번짐"""
    Y,X=np.mgrid[0:1:H*1j,0:1:W*1j];t=np.clip(Y/hz,0,1)[...,None];im=np.array(lin(top))*(1-t**1.3)+np.array(lin(low))*t**1.3
    if clouds:
        P=np.c_[X[::4,::4].ravel()*7,Y[::4,::4].ravel()*22,0*X[::4,::4].ravel()];n=noise(P,1.,seed,4).reshape(X[::4,::4].shape);n=cv2.resize(n.astype('f'),(W,H),interpolation=cv2.INTER_CUBIC);k=(np.clip((n-.05)*1.6,0,1)*clouds*np.clip(1.15-abs(Y/hz-.55)*1.6,0,1))[...,None];im=im*(1-k)+np.array([.86,.85,.82])*k
    if sunat:
        x,y,r,c=sunat;d=np.hypot((X-x)*W,(Y-y)*H)/(r*W);c=np.array(lin(c));im=im+(np.exp(-(d/3.2)**1.1)*.55)[...,None]*c*(Y<hz+.02)[...,None];k=np.clip((1-d)*r*W/1.5,0,1)[...,None]*(Y<hz)[...,None];im=im*(1-k)+np.array([1.,.86,.62])*k*1.0
    for h,a,c,s in hills: m=Y>ridge(X,hz-h,a,s);g=np.clip((Y-(hz-h))/.22,0,1)[...,None]*(.55 if haze else 0);cc=np.array(lin(c))*(1-g)+(np.array(lin(haze)) if haze else 0)*g;im=np.where(m[...,None],cc,im)
    return cv2.GaussianBlur(np.clip(im,0,1.).astype('f'),(0,0),1.4)
def ground(m,Y=14.,X=14.,z=0.): return B(X*2,Y+4.5,.06,(0,(Y-4.5)/2,z-.03),m,.001)
def soil(name,a,b,sc=3.,peb=.5,rough=.95):
    """흙·모래: 얼룩 + 잔돌 + 고운 결"""
    m=mat(name,a,rough);g=G(m);ob=g.n('TexCoord',3);c=g.mix(g.rng(g.noise(ob,sc,5,.4),.32,.68),b,a);v=g.n('TexVoronoi',0,Vector=ob,Scale=26.);k=g.rng(v,.10,.18,1,0);c=g.mix(g.f('MULTIPLY',k,peb),c,[min(1,x*1.5+.03) for x in a]);g.p(g.b['Base Color'],c);g.bump(g.noise(ob,45,4),.5,.03);g.bump(k,.4*peb,.02);return m
def leafcloud(P,s,cols,m=None,seed=1,flat=0.,name='잎',long=1.6):
    """잎 조각 n 장(마름모, 방향·색 제각각). flat=1 이면 땅에 누운 낙엽"""
    R=np.random.default_rng(seed);n=len(P);a=R.normal(size=(n,3));a[:,2]*=1-flat;a/=np.linalg.norm(a,axis=1)[:,None]+1e-6;b=np.cross(a,R.normal(size=(n,3))*np.array([1-flat*.75,1-flat*.75,1]));b/=np.linalg.norm(b,axis=1)[:,None]+1e-6;q=s*R.uniform(.65,1.25,n)[:,None];up=np.cross(a,b)*q*.22
    V=np.stack([P-a*q*long/2,P+b*q*.5+up,P+a*q*long/2,P-b*q*.5+up],1).reshape(-1,3);i=np.arange(n)*4;C=np.array([lin(c) for c in cols])[R.integers(len(cols),size=n)]*R.uniform(.72,1.18,n)[:,None];return add_mesh(name,V,np.stack([i,i+1,i+2,i+3],1),m or mat(name,(.3,.3,.1),.7,attr='Col',sss=0),True,np.repeat(np.clip(C,0,1),4,0))
def blob(c,r,n,R): d=R.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];return np.array(c)+d*np.array(r)*(R.random(n)**.33)[:,None]
LEAF=dict(green=('#4f7a35','#6b9443','#3d6330','#86a855'),maple=('#c4481f','#de7a26','#a8321c','#e2a03a'),ginkgo=('#e8b92f','#f2cf52','#d9a120','#c9ab3a'),cherry=('#f6d3da','#efb7c5','#fbe8ea','#e79fb2'),pine=('#2f5236','#3d6640','#25432f','#4d7447'))
def tree(x,y,h=4.,kind='green',seed=1,r=.09,crown=1.2,n=5200,leaf=.075,lean=.06,z=0.):
    """줄기 + 가지 + 잎 뭉치"""
    R=np.random.default_rng(seed);bk=soil('나무껍질',(.17,.105,.065) if kind!='cherry' else (.13,.075,.062),(.075,.045,.030),9.,.2);t=np.linspace(0,1,16);P=np.c_[x+lean*h*t*np.sin(seed*2.)+.05*np.sin(t*7+seed),y+.04*np.sin(t*5+seed*3),z+h*.80*t];TB(P,r*(1.25-.85*t)+.05*r*np.sin(t*40),bk,seg=12);L=[]
    for k in range(9):
        i=int(6+k);a=k*2.4+seed;l=crown*R.uniform(.65,1.)*(1-.35*k/9);p=P[min(i,15)];e=p+np.array([math.cos(a)*l,math.sin(a)*l*.8,h*R.uniform(.05,.16)]);TB(bez([p,p+(e-p)*[.3,.3,.5],p+(e-p)*[.7,.7,.8],e],8),np.linspace(r*.42,r*.10,8),bk,seg=6)
        if kind=='pine': L.append(np.concatenate([blob(p+(e-p)*q,(.40*crown,.40*crown,.10),n//18,R) for q in (.7,1.05)]))
        else: L.append(blob(e,(.55*crown,.50*crown,.42*crown),n//10,R));L.append(blob(p+(e-p)*.55,(.40*crown,.4*crown,.32*crown),n//24,R))
    L.append(blob(P[-1]+[0,0,.1*h],(.6*crown,.6*crown,.4*crown if kind!='pine' else .22),n//10,R));return leafcloud(np.concatenate(L),leaf if kind!='pine' else leaf*.7,LEAF[kind],None,seed,name='잎'+kind,long=1.6 if kind!='pine' else 4.)
def rock(x,y,z,r,seed=0,m=None,sq=(1.,.8,.7),moss=0.):
    s_=max(r)*2.2 if not np.isscalar(r) else r*2.2;r=(r,)*3 if np.isscalar(r) else r;r=np.array(r)*np.array(sq)
    f=lambda P:ell(P,(0,0,0),r)+.10*r.min()*noise(P/r.max()*2.2,1.,seed,4)+.10*r.min()*np.abs(noise(P/r.max()*3.4,1.,seed+3,2));v,t=mesh_sdf(f,-r*1.35,r*1.35,r.max()/(22 if r.max()>.3 else 10));o=add_mesh("바위",v,t,m or stone());o.location=(x,y,z);return o
def stone(name='돌',a=(.36,.345,.315),b=(.205,.198,.185),moss=.35):
    m=mat(name,a,.9);g=G(m);ob=g.n('TexCoord',3);c=g.mix(g.rng(g.noise(ob,3.5,5,.6),.33,.67),b,a);c=g.mix(g.rng(g.noise(ob,60,2),.56,.72,0,.45),c,(.08,.078,.074));c=g.mix(g.f('MULTIPLY',g.rng(g.n('SeparateXYZ',2,Vector=g.n('NewGeometry',1)),.35,.9),g.f('MULTIPLY',g.rng(g.noise(ob,5,4),.48,.62),moss)),c,(.10,.135,.045));g.p(g.b['Base Color'],c);g.bump(g.noise(ob,14,6),.7,.03);return m
def mums(P,r,col,core,seed=0,name='국화',tilt=.35):
    """꽃송이 여럿(꽃잎 세 겹)을 한 덩어리로. 앞(-y)과 위를 섞어 본다"""
    R=np.random.default_rng(seed);V=[];F=[]
    for k,(m_,q0,up,l) in enumerate(((13,.10,.10,1.),(11,.08,.42,.80),(8,.05,.75,.55))):
        for j in range(m_): a=(j+.5*k)*2*PI/m_;d=np.array([math.cos(a),math.sin(a)]);s_=np.array([-d[1],d[0]]);b=len(V);V+=[(*(d*q0),.05),(*(d*l*.62+s_*.17),up*.55+.06),(*(d*l),up*.9),(*(d*l*.62-s_*.17),up*.55+.06)];F.append((b,b+1,b+2,b+3))
    V=np.array(V);n0=len(V);P=np.asarray(P,float);n=len(P);O=[];
    for i in range(n): M=np.array(Euler((R.uniform(.15,1.1),R.normal()*tilt,R.uniform(0,6.28))).to_matrix());O.append((V*r*R.uniform(.8,1.15))@M.T+P[i])
    m=mat(name,col,.7,sheen=.2,sss=.05);o=add_mesh(name,np.concatenate(O),[tuple(q+i*n0 for q in f) for i in range(n) for f in F],m);bits([P[i]+[0,-r*.12,r*.25] for i in range(n)],r*.26,mat(name+'술',core,.8),sq=(1,1,.7),seg=8);return o
def bokeh(seed=1,W=700,H=520,rain=True,ahead=False):
    """비 오는 밤거리: 번진 불빛과 유리의 물방울"""
    R=np.random.default_rng(seed);Y,X=np.mgrid[0:1:H*1j,0:1:W*1j];im=(np.array([.010,.016,.045])*(1-Y)[...,None]+np.array([.045,.036,.050])*Y[...,None]).astype('f')
    for k in range(9): x0=int(W*(k/9+R.uniform(-.02,.02)));w=int(W*R.uniform(.07,.12));t=int(H*R.uniform(.05,.42));im[t:int(H*.70),x0:x0+w]=np.array([.014,.017,.038])*R.uniform(.7,1.6);[_E(im,(R.uniform(x0,x0+w),R.uniform(t,H*.6)),(5,6),np.array([.75,.50,.22])*R.uniform(.3,1.)) for _ in range(9)]
    im=cv2.GaussianBlur(im,(0,0),4);C=((.95,.55,.16),(.95,.62,.26),(.95,.80,.50),(.90,.70,.40),(.95,.22,.10),(.25,.62,.72));L=im*0
    for k in range(40): c=C[int(R.integers(len(C)))];y=.68-.34*R.random()**2.2;r=R.uniform(6,17);o=im*0;_E(o,(R.uniform(0,W),y*H),(r,r),np.array(c)*R.uniform(.18,.62));L=np.maximum(L,o)
    if ahead: 
        for x,c in ((.30,(1,.09,.05)),(.40,(1,.09,.05)),(.62,(1,.10,.05)),(.70,(1,.10,.05))): _E(L,(x*W,.70*H),(17,12),c)
        _E(L,(.80*W,.24*H),(15,15),(.95,.12,.07))
    im=im+cv2.GaussianBlur(L,(0,0),2.2)*.9;im[int(H*.74):]+=cv2.GaussianBlur(cv2.flip(im,0)[int(H*.26):int(H*.26)+H-int(H*.74)],(0,0),sigmaX=5,sigmaY=22)*.55
    if rain:
        for k in range(330): x,y,r=R.uniform(0,W),R.uniform(0,H),R.uniform(1.2,4.2);b=im[min(H-1,int(H-y-1)),min(W-1,int(W-x-1))];_E(im,(x,y),(r,r*1.25),b*.6+.020);_E(im,(x-r*.25,y-r*.4),(r*.35,r*.35),b*.7+.18)
    return np.clip(im,0,1)
def ghost(*O):
    """그림자를 만들지 않게(배우 조명을 가리는 지붕·벽)"""
    for o in O: o.visible_shadow=False
    return O
def ribbon(t,x,y,z,w=.12,h=.95,c='#fbfaf4',tc='#222222',rot=(0,0,0),sz=None):
    """화환 리본: 세로 글씨"""
    v=Cv(int(200*w/.12),int(200*h/.12),c);n=len(t);s_=sz or min(150*w/.12,v.h*.86/n);[v.t(v.w/2,v.h*(.08+.84*(i+.5)/n),q,s_,tc,wt='ExtraBold') for i,q in enumerate(t)];return pic(v.out(),w,h,(x,y,z),rot,rough=.5,curl=.02,name='리본글')
# ---------- 1. 택시(앞 유리 쪽에서 본 안쪽)
def _seatm(): return paint('시트',(.060,.064,.072),.55,.1,.22,8.)
# 자리가 정해진 무대: 샷의 cast 에 "seat":"driver"|"back" 만 쓰면 그 자리에 앉는다(x·y·turn 을 직접 적지 않는다). 안 적으면 순서대로 driver, back
SEAT=dict(taxi=dict(driver=dict(x=.37,y=-.82,turn=-6,top=1.50),back=dict(x=-.34,y=.16,turn=8,top=1.34)),taxi_view=dict(driver=dict(x=-.40,y=.55,turn=180,top=1.45)))
def taxi():
    """밤 택시, 앞에서 본 모습. 손님은 뒷자리(x -.30,y .05), 기사는 앞(x .36,y -.80, 화면 오른쪽). frame 은 mid"""
    s=_seatm();dk=paint('차안',(.035,.037,.042),.6,.05);hl=fabric('천장천',(.30,.295,.28),.2,500,.2);tr=paint('문안쪽',(.19,.18,.165),.6,.05);L=[];X=.88
    L.append(B(2.1,2.9,.05,(0,-.25,2.02),hl,.02));L+=[B(.06,2.9,1.02,(a*X,-.25,.50),tr,.02) for a in (-1,1)];L.append(B(2.0,3.,.05,(0,-.2,-.025),fabric('차바닥',(.05,.05,.055),.2,200,.6),.01))
    epic(bokeh(3),1.95,.98,(0,1.42,1.52),1.7,name='뒷창')
    for a in (-1,1): epic(bokeh(7+a),1.9,.90,(a*(X+.09),.05,1.46),1.4,(0,0,-a*PI/2),'옆창');L.append(B(.07,.16,1.05,(a*X,-.50,1.50),dk,.02));L.append(at(B(.11,.12,1.10,(0,0,0),hl,.03),(a*(X-.05),1.12,1.55),(-.28,-a*.16,0)))
    L.append(B(2.,.10,.09,(0,1.20,1.95),hl,.03));L.append(B(2.,.42,.05,(0,1.06,1.10),dk,.015))
    B(1.62,.50,.22,(0,.52,.52),s,.07);o=B(1.62,.22,.72,(0,.84,.84),s,.08,(-.16,0,0))
    for a in (-1,0,1): cushion(.46,.60,.14,(a*.51,.77,.88),s,(PI/2-.16,0,0))
    for a in (-1,1): cushion(.34,.24,.13,(a*.50,.95,1.29),s,(PI/2-.1,0,0));[rod((a*.50+b,.93,1.10),(a*.50+b,.95,1.22),.008,CR()) for b in (-.07,.07)]
    pic(Cv(200,140,'#efe9da').out(),.30,.20,(-.51,.655,1.02),(-.16,0,0),name='등받이보')
    # 앞좌석 등받이: 기사 쪽(화면 오른쪽)은 높게, 조수석은 낮게
    B(.56,.20,.78,(.42,-.50,.62),s,.08);cushion(.30,.22,.12,(.42,-.49,1.14),s,(PI/2,0,0));B(.56,.20,.34,(-.46,-.50,.22),s,.08)
    B(.20,.80,.26,(-.02,-.90,.15),dk,.03);cyl(.045,.10,(-.02,-.95,.28),paint('기어',(.03,.03,.03),.4,.3));B(1.8,.34,.72,(0,-1.62,.36),dk,.05)
    w=paint('운전대',(.028,.028,.032),.45,.25);ring(.185,.017,(.36,-1.30,.62),w,(PI/2-.42,0,0));cyl(.055,.03,(.36,-1.30,.62),w,(PI/2-.42,0,0));[at(B(.15,.022,.026,(0,0,0),w,.008),(.36+.095*q,-1.30,.62),(-.42,0,0)) for q in (-1,1)]
    OB.put('lucky_bag',(-.36,-1.56,.725),(0,0,.2),.55);ghost(*L);[setattr(o,'visible_shadow',False) for o in bpy.data.objects if o.type=='MESH' and any(m and m.name.startswith('운전대') for m in o.data.materials)]      # 핸들 그림자가 기사 턱에 얼룩으로 지던 것
          # 요금기는 손님 쪽을 보므로 앞에서는 안 보인다(글자판이 배우 몸을 가리던 것, 12/29)
    light((0,.35,1.92),(0,.3,0),16,.35,(1,.80,.55));light((0,1.3,1.8),(0,-1,.7),20,1.2,(.50,.55,.95));light((0,-2.4,1.5),(0,0,.8),9,1.2,(.80,.78,1))
def taxi_view():
    """뒷자리에서 앞을 본 모습. 기사는 x -.40,y .55,turn 180. 백미러에 기사 얼굴이 진짜로 비친다. 샷에 "cx":0"""
    s=_seatm();dk=paint('차안',(.035,.037,.042),.6,.05);hl=fabric('천장천',(.30,.295,.28),.2,500,.2);X=.92;L=[B(2.1,4.4,.05,(0,-.2,1.98),hl,.02)]
    epic(bokeh(12,ahead=True),2.3,1.15,(0,1.85,1.44),1.8,name='앞창');L+=[at(B(.10,.10,1.15,(0,0,0),hl,.03),(a*(X-.02),1.50,1.48),(.25,a*.10,0)) for a in (-1,1)]
    for a in (-1,1): epic(bokeh(20+a),2.4,.9,(a*(X+.08),.2,1.46),1.4,(0,0,-a*PI/2),'옆창2');L.append(B(.06,3.6,1.02,(a*X,.1,.50),paint('문안쪽',(.19,.18,.165),.6,.05),.02));L.append(B(.07,.15,1.05,(a*X,.02,1.50),dk,.02))
    B(2.,.62,.20,(0,1.52,.92),dk,.07);B(2.,.40,.80,(0,1.60,.42),dk,.04);B(.44,.10,.34,(.04,1.22,.86),dk,.03)
    led('12,400',.26,.095,(.04,1.17,.96),'#ff5a2a',3.,(-.10,0,0),sz=.78);pic(phone_map(),.115,.20,(.27,1.10,1.10),(-.08,0,-.12),emit=1.3,name='길안내');Bx=B(.13,.012,.215,(.271,1.110,1.10),BK(),.008,(-.08,0,-.12));[B(.10,.016,.055,(.04+a,1.165,.80),paint('바람구멍',(.055,.057,.062),.5),.006) for a in (-.11,.11)]
    OB.put('lucky_bag',(-.18,1.42,1.02),(0,0,.1),.6)
    for x in (-.42,.46): B(.58,.20,.78,(x,.18,.66),s,.08);cushion(.32,.20,.12,(x,.18,1.12),s,(PI/2,0,0));B(.40,.02,.26,(x,.072,.55),paint('뒷주머니',(.05,.052,.06),.8),.012)
    pic(Cv(300,190,'#e9ecef').out(),.24,.15,(.46,.066,.86),name='안내판')
    # 백미러: 기사 눈과 카메라 사이를 반으로 나누는 각도
    p=np.array([.16,1.16,1.74]);e=np.array([-.38,.72,1.31]);c=np.array([0,-1.55,1.0]);n=(e-p)/np.linalg.norm(e-p)+(c-p)/np.linalg.norm(c-p);q=Vector(n).to_track_quat('-Y','Z').to_euler();M=empty('백미러',tuple(p));M.rotation_euler=q;Bp(M,.45,.035,.180,(0,.034,0),BK(),.017);OB.grid(lambda U,V:np.c_[(U-.5)*.42,-.0065+(((U-.5)*.42)**2+((V-.5)*.150)**2)/(2*1.5),(V-.5)*.150],mat('거울',(.88,.90,.93),.012,metal=1),40,16).parent=M;rod(tuple(p+[0,.02,.05]),(.02,1.30,1.96),.010,BK());ghost(*L)
    light((0,-.6,1.92),(0,.4,0),12,.35,(1,.80,.55));light((0,1.7,1.7),(0,-1,.8),16,1.4,(.72,.62,.90));light((0,-1.9,1.5),(0,.6,.8),11,1.2,(.85,.80,1))
def phone_map():
    c=Cv(230,400,'#dfe5d8');[c.l(p,'#ffffff',16) for p in (((0,90),(230,140)),((60,0),(90,400)),((0,300),(230,260)))];c.l([(75,400),(66,120),(230,140)],'#3f7fd0',11);c.e(76,330,14,14,'#d8432f','#ffffff',4);c.r(12,12,218,58,'#2c6a4c',10);c.t(115,36,'300m 앞 우회전',22,'#ffffff');return c.out()
# ---------- 2. 꿈속 복도
def fogsheet(y,z0,h,w,dens,c,seed):
    R=np.random.default_rng(seed);H,W=150,260;Y,X=np.mgrid[0:1:H*1j,0:1:W*1j];n=noise(np.c_[X.ravel()*5,Y.ravel()*3,0*X.ravel()],1.2,seed,4).reshape(H,W);a=np.clip((.55+n*.9),0,1)*np.clip(Y*1.6-.35,0,1)**1.3*np.clip(np.minimum(X,1-X)*6,0,1)*np.clip((1-Y)*3.2,0,1)*dens;return epic(np.ones((8,8,3))*np.array(c),w,h,(0,y,z0+h/2),1.,name='안개%d'%seed,alpha=cv2.GaussianBlur(a.astype('f'),(0,0),3))
def dream(gold=1):
    """안개 낀 긴 복도와 문 두 개: 한쪽 문만 금빛. 금빛 발자국이 그 문으로 이어진다"""
    y=2.7;w=plaster('꿈벽',(.165,.150,.300),mot=.18);dk=wood('꿈문틀',(.150,.085,.110),(.070,.038,.060),1.,.4);fl=wood('꿈마루',(.170,.120,.175),(.090,.062,.105),1,.20,.18);room_(w,fl,-1.85,1.85,y,H=3.3,base=dk,crown=dk,ceil=plaster('꿈천장',(.12,.11,.24),H=9))
    for s_ in (-1,1):
        on=s_==gold;x=.72*s_;W,Hh=.78,1.98
        for a in (-1,1): B(.10,.12,Hh+.10,(x+a*(W/2+.05),y-.05,Hh/2+.05),dk,.014)
        B(W+.34,.15,.12,(x,y-.06,Hh+.10),dk,.02);B(W+.44,.18,.04,(x,y-.07,Hh+.18),dk,.014)
        e=empty('꿈문',(x,y-.06,0));xx=0;changho(xx,1.24,W-.06,1.42,-.01,dk,4,8,1.9 if on else .35,(1,.60,.19) if on else (.45,.50,.95),par=e);Bp(e,W-.05,.045,.44,(xx,0,.28),dk,.012);Bp(e,W-.20,.055,.28,(xx,-.004,.28),wood('꿈판',(.21,.12,.13),(.10,.055,.07),1.),.014);ring(.035,.006,(xx+s_*(W/2-.10),-.05,1.02),mat('꿈고리',(.70,.46,.16),.25,metal=1),(PI/2,0,0),e)
        if on: [B(b_,.01,h_,(x+u_,y-.075,z_),G_('문틈빛',(1,.58,.16),7),.001) for b_,h_,u_,z_ in ((W-.02,.018,0,.012),(.014,Hh,-W/2+.008,Hh/2),(.014,Hh,W/2-.008,Hh/2),(W-.02,.014,0,Hh-.01))];light((x,y-.35,1.1),(x*.5,-.5,0),46,.6,(1,.66,.28));light((x*.7,y-.7,.25),(x*.3,0,0),9,.5,(1,.70,.32))
    # 금빛 발자국
    g=mat('금발자국',(1,.62,.16),.4,emit=2.2);R=np.random.default_rng(1)
    for k in range(9):
        t=k/8;x=(.10+.62*t**1.2)*gold+(-1)**k*.075;yy=-.75+3.05*t;a=math.atan2(.62*gold*1.2*t**.2,3.05)
        for (dx,dy,rx,ry) in ((0,.030,.036,.050),(0,-.052,.027,.030)): o=LZ([(.0005,.0012),(.9,.0012),(1,0)],(x+dx+dy*math.sin(a),yy+dy,.001),g,(0,0,-a),seg=28);o.scale=(rx,ry,1)
    for k in range(3): OB.put('cash',(.45*gold+.10*k,2.05-.16*k,0),(0,0,.4+k),1.1)
    mo=lin('#f1dfae');LZ([(.0005,.02),(.14,.018),(.165,0)],(0,y-.01,2.78),G_('꿈달',mo,1.6),(PI/2,0,0),seg=64)
    for i,(yy,z,h,d) in enumerate(((2.2,-.1,1.0,.72),(.9,-.08,.62,.62))): fogsheet(yy,z,h,3.6,d,(.50,.50,.78),i+3)
    light((-1.4,-1.8,2.8),(0,1.8,.8),70,1.6,(.55,.55,1));light((1.3,-1.,2.9),(0,1.9,1.4),36,1.2,(.72,.55,1))
# ---------- 3. 빈소
def wreath3(x,y,words,s=1.,pal='white',rz=0.):
    """삼단 화환"""
    e=empty('화환',(x,y,0));e.rotation_euler=(0,0,rz);e.scale=(s,)*3;old=set(bpy.data.objects);R=np.random.default_rng(int(abs(x)*100));gr=leafm((.03,.09,.03),(.07,.15,.05));wd=wood('화환다리',(.42,.27,.14),(.28,.16,.07),1.)
    [rod((a*.20,b,0),(a*.04,0,1.65),.014,wd) for a in (-1,1) for b in (-.14,.10)];C=dict(white=((.80,.78,.70),(.62,.55,.16)),pink=((.80,.36,.42),(.78,.55,.20)),mix=((.82,.62,.42),(.60,.22,.10)))[pal]
    for z,r,n in ((1.58,.30,34),(1.05,.36,46),(.52,.36,46)):
        a=np.arange(n)*2.4;q=np.sqrt((np.arange(n)+.5)/n)*r;P=np.c_[q*np.cos(a),-.10+.10*(q/r)**2-.03,z+q*np.sin(a)*.80];mums(P,.072,C[0],C[1],n,'화환꽃'+pal,.5);b=np.arange(26)*2*PI/26;L=np.concatenate([np.c_[(r+R.uniform(-.02,.07,26))*np.cos(b),0*b-.02+R.uniform(-.03,.03,26),z+(r+R.uniform(-.02,.07,26))*np.sin(b)*.85] for _ in range(4)]);leafcloud(L,.075,('#3f6b35','#58843f','#2f5530'),seed=n,name='화환잎')
    [ribbon(w_,a*.17,-.21,1.02,.105,1.05) for a,w_ in zip((-1,1),words)]
    for o in set(bpy.data.objects)-old:
        if o.parent is None and o!=e: o.parent=e
def funeral():
    """장례식장 빈소: 흰 국화 제단, 비어 있는 영정 자리(검은 띠), 촛불과 향, 근조 화환"""
    y=2.55;w=plaster('빈소벽',(.47,.45,.41),mot=.07);dk=wood('제단나무',(.17,.082,.040),(.085,.036,.018),1.,.32);room_(w,jangpan('빈소장판',(.50,.36,.17),(.38,.26,.11)),-1.75,1.75,y,base=dk,crown=dk);[lamp_panel(a*.8,1.2,2.6,.5,.5,(1,.95,.86),3.) for a in (-1,1)]
    sc=paint('흰병풍',(.66,.64,.58),.85);[at(B(.44,.022,1.62,(0,0,0),sc,.004),((k-2.5)*.425,y-.16-.03*(k%2),.98),(0,0,(.13 if k%2 else -.13))) for k in range(6)]
    B(2.5,.62,.60,(0,y-.55,.30),dk,.012);B(2.5,.36,.32,(0,y-.42,.76),dk,.012);B(2.56,.66,.03,(0,y-.55,.615),dk,.008)
    R=np.random.default_rng(3);P=[]
    for z,yy,n in ((1.00,y-.48,2),(.74,y-.72,2)): P+=[(x+R.normal()*.018,yy+R.normal()*.025,z+j*.075+R.normal()*.012+.05*math.cos(x*2.6)) for j in range(n) for x in np.linspace(-1.2,1.2,27)]
    mums(P,.062,(.82,.80,.73),(.66,.60,.18),4,'흰국화');leafcloud(np.array(P)[R.integers(len(P),size=700)]+R.normal(size=(700,3))*np.array([.04,.03,.045])+[0,.03,-.03],.055,('#3f6b35','#58843f','#2f5530'),seed=2)
    # 영정: 얼굴 없이 부드러운 빈 자리
    c=Cv(300,380,'#c9ced2');c.p([(60,380),(78,300),(150,268),(222,300),(240,380)],'#8d959c');c.e(150,188,56,68,'#aab1b7');c.blur(9);framed(c.out(),.40,.50,(0,y-.46,1.74),mat('영정틀',(.022,.020,.020),.3,coat=.5),(-.06,0,0),.035)
    for a in (-1,1): at(B(.040,.010,.20,(0,0,0),mat('검은띠',(.012,.012,.014),.5),.003),(a*.165,y-.487,1.935),(-.06,-a*.80,0))
    bw=mat('놋촛대',(.52,.35,.13),.25,metal=1)
    for a in (-1,1): LZ([(.001,0),(.055,0),(.05,.012),(.012,.03),(.012,.13),(.034,.15),(.034,.158),(.001,.158)],(a*.44,y-.80,.63),bw);cyl(.017,.15,(a*.44,y-.80,.785),mat('흰초',(.80,.77,.68),.5,sss=.2));t=np.linspace(0,1,12);LZ(np.c_[.009*np.sin(PI*t**.62)+.0002,.045*t],(a*.44,y-.80,.94),G_('촛불',(1,.62,.22),9));light((a*.44,y-.84,1.0),None,1.6,.03,(1,.62,.28),'POINT')
    # 낮은 상: 향로, 국화 한 송이씩
    B(.95,.40,.035,(0,1.22,.36),dk,.01);[B(.04,.04,.35,(a*.43,1.22+b,.175),dk,.01) for a in (-1,1) for b in (-.16,.16)];LZ([(.001,.02),(.045,.02),(.068,.05),(.072,.085),(.062,.095),(.056,.085),(.001,.08)],(0,1.20,.375),bw);[rod((.012*(k-1),1.20,.45),(.022*(k-1),1.20,.62),.0016,mat('향',(.20,.10,.05),.9)) for k in range(3)];bits([(.022*(k-1),1.20,.622) for k in range(3)],.003,G_('향불',(1,.25,.06),6))
    P=[(-.36+.05*k,1.10+.03*(k%2),.40) for k in range(4)];mums(P,.045,(.82,.80,.73),(.66,.60,.18),8,'놓은국화');[rod((p[0]+.02,p[1]+.02,.385),(p[0]+.12,p[1]+.18,.383),.004,leafm()) for p in P];fogsheet(1.15,.60,.75,.42,.22,(.62,.62,.62),21)
    wreath3(-1.08,1.45,('오랜벗일동','삼가고인의명복을'),.98,'white',.16);wreath3(1.08,1.45,('삼가고인의명복을','동창회일동'),.98,'white',-.16);bangseok(0,.62,0,(.20,.20,.23),trim=(.38,.36,.32),w=.62)
    light((0,.2,2.5),(0,2.2,.9),70,1.4,(1,.95,.86));light((-1.4,-2,2.4),(0,1.8,.8),40,1.8,(.90,.93,1));light((1.4,-1.6,2.4),(.2,1.9,.9),30,1.6,(1,.92,.80))
# ---------- 4. 예식장 입구
def wedding():
    """예식장 입구: 열린 문 너머 꽃길, 꽃 아치, 축하 화환, 접수대의 축의금 상자"""
    y=2.7;iv=plaster('예식벽',(.62,.56,.48),mot=.06);gd=OB.gold('예식금',(.66,.44,.18),.3);wh=paint('흰몰딩',(.70,.66,.59),.5,.2,.06);room_(iv,tile('대리석',(.62,.575,.50),(.57,.52,.45),.60,.60,'xy',(.42,.36,.29),.003,0,.13,.6,0,.10),-1.8,1.8,y,H=3.1,base=wh,crown=wh,bh=.16)
    N=np.ones((460,360,3))*np.array([1,.86,.66]);Y,X=np.mgrid[0:1:460j,0:1:360j];N*=(1.05-.5*np.hypot(X-.5,(Y-.42)*1.1))[...,None]                      # 문 너머 식장
    _poly(N,[(150,460*.52),(210,460*.52),(300,460),(60,460)],(.95,.90,.84));R=np.random.default_rng(2)
    for k in range(7):
        t=k/6;yy=460*(.54+.44*t**1.5);[_E(N,(180+s_*(38+92*t**1.5)+R.normal()*2,yy+R.normal()*2-10-16*t),(7+13*t,7+12*t),c) for s_ in (-1,1) for c in ((.86,.52,.55),(.95,.82,.76))]
    for x in (110,180,250): _E(N,(x,62),(22,9),(1,.95,.80));[_E(N,(x+q*8,76),(2.6,6),(1,.97,.88)) for q in (-2,-1,0,1,2)]
    dw,dh=1.16,2.14;epic(cv2.GaussianBlur(np.clip(N,0,1)**1.7,(0,0),2.),dw,dh,(0,y-.01,dh/2),.50,name='식장안')
    for a in (-1,1): B(.13,.16,dh+.1,(a*(dw/2+.065),y-.06,dh/2+.05),wh,.02);o=empty('식문',(a*dw/2,y-.12,0));o.rotation_euler=(0,0,a*1.28);dm=wood('식장문',(.33,.165,.075),(.20,.09,.038),1.,.32);Bp(o,.57,.045,dh-.02,(-a*.285,0,dh/2),dm,.008);[Bp(o,.42,.055,h,(-a*.285,0,z),dm,.016) for z,h in ((1.52,.86),(.56,.72))];Bp(o,.022,.09,.42,(-a*.50,0,1.08),gd,.008)
    B(dw+.50,.20,.12,(0,y-.08,dh+.10),wh,.03)
    # 꽃 아치(문 둘레, 배우 머리 위까지)
    t=np.linspace(0,1,64);A=np.r_[np.c_[-.86+0*t,0*t,.10+1.55*t],np.c_[-.86*np.cos(t*PI),0*t,1.65+.80*np.sin(t*PI)],np.c_[.86+0*t,0*t,1.65-1.55*t]];TB(A+[0,y-.55,0],.018,gd,seg=8);k=R.integers(len(A),size=250);P=A[k]+[0,y-.58,0]+R.normal(size=(250,3))*np.array([.050,.045,.050])
    for i,(c,q) in enumerate((((.82,.46,.50),(.80,.60,.24)),((.86,.76,.66),(.80,.62,.30)),((.80,.28,.33),(.70,.50,.20)))): mums(P[i::3],(.066,.075,.055)[i],c,q,i,'아치꽃%d'%i,.6)
    leafcloud(A[R.integers(len(A),size=1500)]+[0,y-.55,0]+R.normal(size=(1500,3))*.062,.07,('#5a8347','#7ba05c','#43693a'),seed=5)
    B(1.05,3.6,.012,(0,.95,.007),fabric('꽃길',(.70,.66,.60),.4,300,.3),.004);leafcloud(np.c_[R.uniform(-.75,.75,150),R.uniform(-.8,2.2,150),R.uniform(.018,.024,150)],.035,('#f0b9c0','#f8dfe0','#d9808c'),seed=8,flat=.95,long=1.1)
    wreath3(-.96,1.25,('신랑측친구일동','축결혼'),.92,'pink',.20)
    tb=fabric('식탁보',(.72,.68,.60),.4,300,.3);cx,cy=.86,1.20;B(.62,.50,.03,(cx,cy,.76),tb,.01);curtain(cx-.31,cx+.31,.03,.76,cy-.25,tb,7,3,.016);B(.60,.46,.72,(cx,cy+.01,.38),tb,.02);OB.put('gift_box',(cx-.08,cy-.02,.776),(0,0,-.12),.92);pic(ledger(),.20,.15,(cx+.20,cy-.13,.781),(-PI/2,0,-.15),name='방명록');v=Cv(320,150,'#fdf8ee');v.r(6,6,314,144,None,8,'#c79a55',4);v.t(160,76,'신부 측 접수',50,'#7a4a34');pic(v.out(),.26,.12,(cx,cy-.29,.60),name='접수')
    [pendant(a*.95,1.6,2.55,3.1,[(.10,0),(.104,.004),(.09,.10),(.03,.14),(.02,.16)],mat('갓금',(.60,.42,.20),.35,metal=.8),2.4) for a in (-1,1)]
    light((0,2.2,1.4),(0,-1,.5),70,1.1,(1,.86,.66));light((-1.4,-2,2.8),(0,1.8,1.),120,1.8,(1,.92,.82));light((1.4,-1.5,2.8),(.3,2.,1.),95,1.6,(1,.88,.74))
def ledger():
    c=Cv(400,300,'#fbf7ec');c.l([(200,0),(200,300)],'#d3c8b0',4);[c.l([(a+20,50+34*i),(a+180,50+34*i)],'#c9b48c',1.5) for a in (0,200) for i in range(7)];[c.t(a+100,38+34*i,s,22,'#2d2a26') for a,L in ((0,('김영자','박철수','이순희','정만복')),(200,('최금자','한기태'))) for i,s in enumerate(L)];return c.out()
# ---------- 5. 현관
def entry(shoes=1):
    """아파트 현관(집 안에서 본): 철문, 신발장과 거울, 낯선 구두. 배우는 마루 위(y 0), 신발 바닥은 y .75 뒤로 한 단 낮다"""
    y=2.55;wl=paper('현관벽지',(.60,.54,.44),(.70,.62,.50));bs=wood('현관목',(.44,.25,.115),(.29,.145,.058),1.,.36);tl=tile('현관타일',(.42,.385,.335),(.36,.325,.28),.30,.30,'xy',(.25,.22,.19),.005,0,.3,.3,.25,.12);xl,xr=-1.24,1.24
    B(xr-xl+.2,.1,2.6,(0,y+.05,1.30),wl,.001);[B(.1,7,2.7,(a*(xr+.05),-.95,1.25),wl,.001) for a in (-1,1)];B(xr-xl+.2,7,.06,(0,-.95,2.63),plaster('천장2',(.70,.68,.63),H=9),.001);B(xr-xl+.2,1.95,.06,(0,1.75,-.13),tl,.001);B(xr-xl+.2,4.9,.10,(0,-1.67,-.05),wood('현관마루',(.40,.215,.092),(.27,.13,.052),1,.26,.16),.006);B(xr-xl,.05,.105,(0,.795,-.048),bs,.012)
    OB.put('front_door',(.10,y-.02,-.10),(0,0,0),1.03)
    B(.17,.030,.115,(.86,y-.015,1.42),paint('인터폰',(.60,.59,.56),.4,.3),.010);pic(Cv(160,110,'#33424d').out(),.085,.062,(.835,y-.032,1.43),emit=.5,name='인터폰화면');cyl(.018,.012,(.915,y-.030,1.42),paint('벨',(.30,.42,.50),.4,.3),(PI/2,0,0))
    # 왼쪽 신발장 + 거울
    cx=-.99;B(.46,1.45,.98,(cx,1.72,.40),bs,.010);B(.50,1.50,.035,(cx+.01,1.72,.905),bs,.010);[B(.018,.66,.88,(cx+.238,1.36+.70*k,.40),wood('신발장문',(.52,.31,.15),(.38,.20,.085),1.,.36),.006) for k in range(2)];[cyl(.012,.03,(cx+.262,1.64+.10*k,.52),OB.gold('신발장손잡이'),(0,PI/2,0)) for k in range(2)];B(.46,1.45,.62,(cx,1.72,2.25),bs,.010)
    B(.025,1.05,.86,(-1.225,1.72,1.46),bs,.01);quad(.98,.80,(-1.209,1.72,1.46),mat('현관거울',(.82,.85,.86),.03,metal=1),(0,0,PI/2))
    celadon(-1.00,1.95,.922,.72);twigs(-1.00,1.95,1.09,5);tissue(-.92,1.32,.922,1.2);e=empty('열쇠',(-.85,1.60,.93));LZ([(.001,0),(.06,0),(.075,.022),(.070,.022),(.056,.006),(.001,.005)],(0,0,0),mat('접시2',(.35,.45,.50),.2,coat=.8),par=e)
    # 오른쪽: 우산꽂이, 가방 걸이
    pot2(1.02,2.22,-.10,.10,.42,(.22,.26,.30));[(rod((1.02+a,2.22+b,.05),(1.02+a*2.2,2.20+b,.78),.030,paint('우산%d'%k,c,.6,.1)),TB(bez([(1.02+a*2.2,2.20+b,.78),(1.02+a*2.4,2.20+b,.94),(1.02+a*2.4+.08,2.20+b,.94),(1.02+a*2.4+.075,2.20+b,.85)],10),.009,bs)) for k,(a,b,c) in enumerate(((-.03,0,(.10,.13,.24)),(.035,.02,(.40,.06,.07))))]
    B(.03,.80,.07,(1.220,1.55,1.62),bs,.01);cm=fabric('외투',(.30,.20,.13),.5,300);[rod((1.205,1.30+.25*k,1.62),(1.130,1.30+.25*k,1.65),.010,OB.gold('옷걸이')) for k in range(3)];o=cushion(.52,.90,.16,(1.130,1.33,1.12),cm,(PI/2,0,PI/2));cushion(.30,.34,.12,(1.120,1.78,1.30),fabric('손가방',(.34,.06,.08),.4,300),(PI/2,0,PI/2));TB(bez([(1.120,1.70,1.44),(1.140,1.74,1.66),(1.140,1.84,1.66),(1.120,1.86,1.44)],16),.008,cm)
    slippers(-.62,1.15,(.42,.12,.14),.25,-.10);slippers(.20,1.55,(.16,.24,.38),-.4,-.10);OB.put('hiking_boots',(-.62,1.98,-.10),(0,0,.2),1.)
    if shoes: OB.put('dress_shoes',(.60,.98,-.10),(0,0,-.35),1.30);light((.55,.75,1.9),(.60,1.0,0),9,.25,(1,.90,.74))
    B(.95,.42,.014,(.12,1.98,-.094),fabric('발매트',(.25,.10,.07),.3,90,1.),.005);LZ([(.001,.0),(.13,0),(.14,.02),(.10,.05),(.001,.055)],(.1,1.4,2.60),GL('센서등',(1,.86,.62),5),(PI,0,0));light((.1,1.4,2.45),(.1,1.3,0),70,.30,(1,.82,.56));light((-.9,-2,2.4),(0,1.8,.8),76,1.6,(1,.92,.80));light((1.1,-1.3,2.4),(0,1.9,.9),24,1.2,(1,.86,.70))
# ---------- 6. 버스 안
def _daystreet(seed=1,W=900,H=420):
    R=np.random.default_rng(seed);Y,X=np.mgrid[0:1:H*1j,0:1:W*1j];im=np.array(lin('#a9cbe0'))*(1-Y[...,None])+np.array(lin('#f1ead8'))*Y[...,None]
    for k in range(9): x0=int(W*(k/9+R.uniform(-.02,.02)));w=int(W*R.uniform(.09,.13));t=int(H*R.uniform(.05,.40));c=np.array(lin(('#d9cbb2','#c4b8a6','#b9c2c4','#cfae94')[k%4]));im[t:,x0:x0+w]=c;[im.__setitem__((slice(j,j+14),slice(i,i+12)),np.array(lin('#6f8796'))) for i in range(x0+8,min(W,x0+w)-12,22) for j in range(t+12,int(H*.62),28)];im[int(H*.70):int(H*.92),x0+6:x0+w-6]=np.array(lin(('#8a5a3c','#4d7f77','#a34f42','#5a6f94')[k%4]));im[int(H*.66):int(H*.72),x0+4:x0+w-4]=np.array(lin(('#e8d9b0','#f0e6d2')[k%2]))
    for k in range(6): x=R.uniform(0,W);[_E(im,(x+R.normal()*26,H*.50+R.normal()*24),(26,22),lin(('#6f9a58','#83aa62','#5b8850')[j%3])) for j in range(16)]
    return cv2.GaussianBlur(im.astype('f'),(0,0),2.4)
def busin():
    """낮 버스 안: 통로에서 뒤를 본 모습. 손잡이, 초록 의자, 하차 벨, 창밖 거리"""
    X=1.16;y=3.9;pn=paint('버스벽',(.52,.52,.49),.5,.1,.08);fl=soil('버스바닥',(.155,.165,.175),(.12,.13,.14),5.,.35,.6);cl=paint('버스천장',(.66,.65,.61),.6);yl=paint('노란봉',(.70,.43,.05),.32,.5);st=fabric('버스의자',(.10,.26,.21),.4,260);sb=paint('의자틀',(.20,.21,.22),.5,.2);L=[]
    B(2*X,8.4,.06,(0,-.2,-.03),fl,.001);L.append(B(2*X+.1,8.4,.06,(0,-.2,2.34),cl,.001));L+=[B(.07,8.4,.86,(a*X,-.2,.43),pn,.01) for a in (-1,1)]+[B(.07,8.4,.40,(a*X,-.2,2.14),pn,.01) for a in (-1,1)]+[at(B(.34,8.4,.05,(0,0,0),cl,.01),(a*(X-.13),-.2,2.23),(0,a*.62,0)) for a in (-1,1)]
    for a in (-1,1): epic(_daystreet(5+a),6.6,1.35,(a*(X+.35),1.2,1.42),1.35,(0,0,-a*PI/2),'거리');L+=[B(.08,.10,1.12,(a*X,yy,1.42),paint('창틀버스',(.06,.065,.07),.45,.3),.012) for yy in (-1.3,.0,1.3,2.6)]
    v=np.array(_daystreet(9));epic(v,2.5,1.2,(0,y+.35,1.52),1.4,name='뒷거리');B(2*X,.08,1.02,(0,y,.51),pn,.01);B(2*X,.08,.36,(0,y,2.16),pn,.01);[B(.10,.09,1.2,(a*(X-.06),y,1.5),pn,.02) for a in (-1,1)]
    def seat(x,yy,w=.44): B(w,.42,.08,(x,yy-.20,.47),st,.035);at(B(w,.08,.62,(0,0,0),st,.036),(x,yy+.03,.80),(-.12,0,0));at(B(w+.02,.03,.64,(0,0,0),sb,.014),(x,yy+.082,.80),(-.12,0,0));B(w-.1,.30,.40,(x,yy-.15,.23),sb,.02);TB(bez([(x-w*.38,yy+.09,1.08),(x-w*.38,yy+.12,1.20),(x+w*.38,yy+.12,1.20),(x+w*.38,yy+.09,1.08)],14),.013,yl)
    [seat(a*.87,yy) for a in (-1,1) for yy in (.62,1.52,2.42)];[seat((k-2)*.45,3.72,.43) for k in range(5)]
    for a in (-1,1):
        rod((a*.48,-3.4,1.98),(a*.48,3.7,1.98),.016,yl);[rod((a*.62,yy,.02),(a*.52,yy,2.24),.016,yl) for yy in (.86,2.66)]
        for k in range(8): yy=-.55+.52*k;s_=.05*math.sin(k*1.7+a);B(.028,.006,.17,(a*.48+s_*.2,yy,1.885),paint('손잡이끈',(.30,.30,.29),.7),.003);ring(.052,.0095,(a*.48+s_*.4,yy,1.755),paint('손잡이',(.66,.64,.58),.35,.4),(PI/2,0,.35*math.sin(k+a)))
        [(B(.03,.055,.09,(a*(X-.055),yy,1.02),paint('벨통',(.62,.12,.08),.4,.3),.008),cyl(.013,.01,(a*(X-.073),yy,1.02),G_('벨불',(1,.35,.15),1.5),(0,-a*PI/2,0))) for yy in (1.05,1.95)]
    c=Cv(900,240,'#f3efe2');c.l([(40,120),(860,120)],'#2f7a66',9);[(c.e(70+127*i,120,15,15,'#ffffff','#2f7a66',6),c.t(70+127*i,(66,176)[i%2],s,30,'#33403a')) for i,s in enumerate(('시장 앞','보건소','복지관','공원','은행','약수터','종점'))];pic(c.out(),1.10,.29,(0,y-.05,2.15),name='노선도');v=Cv(420,120,'#1c2320');v.t(210,62,'다음 보건소',56,'#ffb545');pic(v.out(1.),.62,.18,(0,1.7,2.20),emit=1.6,name='안내');B(.66,.05,.21,(0,1.73,2.20),BK(),.01)
    ghost(*L);[lamp_panel(0,yy,2.33,.34,.9,(1,.97,.90),2.4) for yy in (.2,3.)];[light((a*1.05,1.4,1.7),(-a*.3,.9,.5),34,1.2,(.98,.96,.92)) for a in (-1,1)];light((-.6,-2.2,2.1),(0,1.4,.9),44,1.4,(.95,.97,1));light((0,2.4,2.2),(0,1.6,0),16,.9,(1,.97,.92))
# ---------- 7. 등산로 쉼터
def daylight(key=70,sk=3.2,sc=(1,.93,.82),d=(.55,.75,-1.0),fill=(.70,.82,1)):
    """바깥 낮 빛: 해 하나 + 하늘빛"""
    sun(d,sk,sc,.05);light((0,2,9),(0,3,0),key*9,9,fill);light((-1.5,-5,4),(0,3,1),key*2.2,4,(1,.96,.90))
def signpost(x,y,L,h=1.7,rz=0.):
    w=wood('이정표',(.36,.21,.10),(.22,.115,.05),1.,.6);e=empty('이정',(x,y,0));e.rotation_euler=(0,0,rz);Bp(e,.09,.09,h,(0,0,h/2),w,.012)
    for i,(t,d) in enumerate(L): z=h-.16-.24*i;c=Cv(520,170,'#5d3a1f');c.t(260,88,t,92,'#f6ead0');o=Bp(e,.54,.035,.18,(d*.14,-.06,z),w,.008);pic(c.out(),.50,.163,(d*.14,-.079,z),name='이정글').parent=e;at(B(.127,.034,.127,(0,0,0),w,.006),(d*.41,-.06,z),(0,PI/4,0),e)
def pyeongsang(x,y,w,d,h=.42,rz=0.):
    """평상"""
    m=wood('평상',(.47,.30,.155),(.31,.18,.082),1.,.55,wear=.8);e=empty('평상',(x,y,0));e.rotation_euler=(0,0,rz);n=int(w/.13);[Bp(e,w/n-.010,d,.032,((i+.5)*w/n-w/2,0,h-.016),m,.007) for i in range(n)];[Bp(e,w-.04,.05,.09,(0,b,h-.08),m,.008) for b in (-d/2+.05,d/2-.05)];[Bp(e,.08,.08,h-.04,(a*(w/2-.10),b*(d/2-.10),(h-.04)/2),m,.012) for a in (-1,1) for b in (-1,1)];return e
def mtn(top='#8fb8da',low='#f0e6d2',autumn=True,clouds=.8,seed=3,sunat=None):
    return skyim(top,low,.70,[(.17,.085,'#93a9b8',1.),(.11,.075,'#76938f',3.),(.055,.055,'#7d8a58' if autumn else '#5f8260',5.),(.012,.035,'#8a6a38' if autumn else '#486b43',8.)],clouds,sunat,seed=seed,haze='#dfe0d6')
def trail():
    """산 중턱 등산로 쉼터: 평상 위 김밥·보온병, 배낭, 이정표, 돌계단, 단풍과 소나무"""
    far(mtn(),19,e=1.05);ground(soil('등산흙',(.30,.205,.125),(.175,.115,.070),2.5,.5));R=np.random.default_rng(4)
    cloth_grid(-9,9,3.2,16,lambda P:np.c_[P[:,0],P[:,1],-.05+.9*np.clip((P[:,1]-4)/9,0,1)**1.4*(.5+np.abs(P[:,0])*.42)+.10*noise(P*.9,1.,3)],soil('등산흙2',(.33,.20,.10),(.19,.125,.065),2.,.3),110)
    P=np.c_[R.uniform(-4.5,4.5,2600),R.uniform(-1.2,9,2600),R.uniform(.008,.03,2600)];P=P[np.abs(P[:,0])>.35+.5*R.random(2600)];leafcloud(P,.055,LEAF['maple']+('#8a5a2c','#b98a3a'),seed=3,flat=.93,name='낙엽')
    [rock(.05+.05*math.sin(k*2),2.0+.55*k,.04+.13*k,(.62-.03*k,.30,.13),k,sq=(1,1,1)) for k in range(6)]
    for k,(x,y,s_) in enumerate(((-1.35,2.1,.26),(1.65,2.6,.34),(-.95,3.4,.30),(1.1,3.6,.24),(-2.3,3.8,.5))): rock(x,y,.05,s_,k+9)
    tree(-1.55,3.2,4.6,'pine',2,.13,1.15,6500);tree(1.75,4.6,4.4,'maple',5,.10,1.25,7000);tree(-2.7,6.2,5.,'maple',7,.12,1.5,6000);tree(2.9,7.6,5.2,'ginkgo',9,.12,1.5,5500);tree(.9,9.5,4.6,'maple',11,.10,1.4,4200);tree(-1.1,10.5,5.,'pine',12,.12,1.3,4000)
    pyeongsang(.98,1.30,1.05,.80,.42,-.10);OB.put('kimbap_box',(.80,1.22,.42),(0,0,.15),1.05);OB.put('thermos',(1.13,1.38,.42),(0,0,.3),1.);OB.put('backpack',(-.90,1.42,0),(0,0,.35),1.05);OB.put('trekking_poles',(-1.02,1.72,0),(-.06,0,.2),.92);signpost(-.92,2.45,(('정상 1.2km',1),('약수터',-1)),1.75,.08)
    [rod((a,b,0),(a,b,.75),.030,wood('말뚝',(.33,.20,.10),(.20,.11,.05),1.)) for a,b in ((1.25,2.9),(1.45,3.9),(1.55,4.9))];[TB(bez([(1.25+.2*k*(1-.25*k),2.9+k,.66),(1.3+.2*k*(1-.25*k),3.2+k,.52),(1.4+.1*k,3.6+k,.52),(1.45+.10*k,3.9+k,.66)],12),.012,mat('밧줄',(.50,.40,.24),.9)) for k in (0,1)]
    daylight(sc=(1,.90,.74))
def summit():
    """산 정상: 글자 없는 표지석, 바위, 구름바다와 겹산"""
    im=mtn('#6fa6d8','#f3e9d6',False,.6,5);Y,X=np.mgrid[0:1:im.shape[0]*1j,0:1:im.shape[1]*1j];n=noise(np.c_[X[::4,::4].ravel()*6,Y[::4,::4].ravel()*30,0*X[::4,::4].ravel()],1.,8,4).reshape(X[::4,::4].shape);n=cv2.resize(n.astype('f'),X.shape[::-1]);k=np.clip((n+.35)*2.2,0,1)*np.clip((Y-.62)*14,0,1)*np.clip((.86-Y)*8,0,1);im=im*(1-k[...,None])+np.array([.88,.87,.86])*k[...,None];far(im,24,e=1.05)
    st=stone('산돌',(.40,.375,.335),(.235,.222,.20),.25);cloth_grid(-7,7,-4,7.5,lambda P:np.c_[P[:,0],P[:,1],-.02+np.where(np.abs(P[:,0])+np.abs(P[:,1])*.8<1.2,.012,.09)*noise(P*1.8,1.,4)-.9*np.clip((P[:,1]-4.0)/3.5,0,1)**2+.06*np.clip(np.abs(P[:,0])-1,0,3)],st,200)
    for k,(x,y,z,r) in enumerate(((-1.25,1.8,.05,(.55,.45,.34)),(1.45,2.5,.02,(.70,.5,.42)),(-1.9,3.2,.0,(.8,.6,.62)),(1.05,1.15,.02,(.26,.22,.17)),(.35,3.5,-.05,(.8,.5,.26)),(2.4,4.2,-.1,(.9,.7,.8)))): rock(x,y,z,r,k+2,st,(1,1,1))
    # 표지석: 글자 없는 돌
    f=lambda P:smax(np.linalg.norm(np.maximum(np.abs(P*np.array([1,1,1]))-np.array([.20-.05*np.clip(P[:,2],-1,1),.0*P[:,0]+.07,0*P[:,0]+.52]).T,0),axis=1)-.075+.022*noise(P*4,1.,3,4),-P[:,2]-.60,.02);v,t=mesh_sdf(f,(-.42,-.25,-.62),(.42,.25,.72),.020);add_mesh('표지석',v,t,stone('표지돌',(.47,.455,.42),(.33,.32,.295),.10)).location=(.72,1.72,.72);rock(.72,1.74,.08,(.52,.36,.20),21,st,(1,1,1))
    [rock(-.72+.0*k,1.55,.05+.11*k,(.17-.028*k,.15-.025*k,.075),k+30,st,(1,1,1)) for k in range(5)]                                                         # 돌탑
    tree(-1.75,2.7,2.5,'pine',4,.09,.95,5200,lean=.16,z=.25);tree(2.5,5.0,2.8,'pine',6,.09,1.,4000,z=-.2);R=np.random.default_rng(2);gm=leafm((.16,.14,.05),(.30,.24,.09));[blades((R.uniform(.85,2.4)*a,R.uniform(.4,3.4),.02),26,R.uniform(.18,.34),.004,gm,k,.5,.6) for k,a in enumerate((-1,1)*9)]
    OB.put('backpack',(-.95,.95,0),(0,0,.5),.98);daylight(sc=(1,.94,.84),d=(.6,.6,-.9))
# ---------- 8. 시골 마당
def onggi(x,y,s=1.,z=0.,lid=True,seed=0):
    """항아리: 유약 흐른 자국, 손으로 그은 물결"""
    m=mat('옹기',(.120,.048,.022),.24,coat=.8);g=G(m);ob=g.n('TexCoord',3);g.p(g.b['Base Color'],g.mix(g.rng(g.noise(g.map(ob,(1,1,.35)),9,5,.6),.35,.68),(.070,.027,.014),(.185,.082,.036)));g.bump(g.noise(g.map(ob,(1,1,9)),7,1),.12,.012);R=np.random.default_rng(seed);w=R.uniform(.92,1.08)
    LZ([(.001,0),(.15,0),(.165,.01),(.225*w,.12),(.262*w,.27),(.255*w,.38),(.205*w,.50),(.185,.525),(.205,.545),(.205,.565),(.175,.565),(.17,.52),(.001,.5)],(x,y,z),m,s=s,seg=64)
    if lid: LZ([(.215,.555),(.225,.560),(.225,.575),(.16,.612),(.05,.630),(.045,.655),(.030,.668),(.001,.67)],(x,y,z),m,s=s,seg=64)
def giwa(x0,x1,y0,z0,dy,dz,m,n):
    """기와지붕 한 면"""
    U=[];o=cloth_grid(0,1,0,1,lambda P:np.c_[x0+(x1-x0)*P[:,0],y0+dy*P[:,1],z0+dz*P[:,1]-.10*np.sin(P[:,1]*PI)*.6+.045*np.abs(np.sin(P[:,0]*PI*n))**.6+.020*((P[:,1]*9)%1)],m,240);return o
def yard():
    """시골 마당: 기와집 툇마루, 돌담, 장독대, 감나무, 먼 산"""
    far(mtn('#7fb2dc','#f2e9d6',True,.7,9),20,e=1.05);ground(soil('마당흙',(.46,.355,.235),(.33,.245,.155),1.6,.35));R=np.random.default_rng(6);st=stone('담돌',(.40,.36,.30),(.24,.215,.18),.3)
    # 돌담
    for r_ in range(5):
        x=-3.4+.12*(r_%2)
        while x<3.6: w=R.uniform(.16,.30);rock(x+w/2,4.35+R.normal()*.03,.12+.20*r_,(w*.56,.15,.115),int(R.integers(999)),st,(1,1,1));x+=w
    rf=paint('기와',(.070,.074,.082),.7,.05,.3,6.);giwa(-3.6,3.6,4.02,1.10,.35,.17,rf,30);giwa(-3.6,3.6,4.72,1.10,-.35,.17,rf,30)
    # 장독대(오른쪽)
    B(1.35,1.15,.17,(1.18,2.05,.085),st,.04);[rock(.56+.24*k,1.46,.09,(.14,.09,.09),k+50,st,(1,1,1)) for k in range(6)];[onggi(x,y,s_,.17,True,k) for k,(x,y,s_) in enumerate(((.86,1.75,.92),(1.36,1.72,.74),(.72,2.28,1.22),(1.28,2.32,1.36),(1.78,2.15,1.05)))]
    # 왼쪽 집: 툇마루와 기둥
    wd=wood('한옥나무',(.36,.20,.095),(.22,.11,.045),1.,.5,wear=.8);B(.60,3.6,.07,(-1.22,2.6,.46),wd,.01);[B(.13,.13,2.3,(-.98,y,1.15),wd,.015) for y in (1.05,2.75,4.0)];[rock(-.98,y,.04,(.15,.15,.09),k+70,st,(1,1,1)) for k,y in enumerate((1.05,2.75,4.0))];B(.16,3.8,.18,(-.98,2.5,2.32),wd,.015);B(.08,3.7,2.4,(-1.58,2.6,1.2),plaster('흙벽',(.62,.52,.37)),.01);[changho(0,1.35,.78,1.45,0,wd,3,6,.55,(1,.88,.66),par=at(empty('방문'),(-1.52,y,0),(0,0,PI/2))) for y in (1.95,3.35)]
    cloth_grid(0,1,0,1,lambda P:np.c_[-1.75+1.18*P[:,1],.35+4.1*P[:,0],2.86-.42*P[:,1]+.05*np.abs(np.sin(P[:,0]*PI*18))**.6],rf,220);[rod((-1.7,.45+.34*k,2.76),(-.64,.45+.34*k,2.36),.035,wd) for k in range(12)]
    B(.42,.34,.10,(-.76,2.0,.05),st,.02);slippers(-.76,2.0,(.62,.60,.55),1.3,.10)
    for k in range(3):                                             # 처마 밑 곶감
        yy=1.25+.22*k;rod((-.86,yy,2.24),(-.86,yy,1.40),.004,mat('실끈',(.60,.52,.38),.9));bits([(-.86+.012*(-1)**j,yy,2.08-.125*j) for j in range(6)],.046,mat('곶감',(.62,.20,.035),.5,coat=.3,sss=.1),sq=(1,1,1.1),seg=14)
    # 감나무
    tree(1.7,3.6,4.2,'green',8,.10,1.15,1500,.085);P=np.concatenate([blob((1.6+R.uniform(-.9,.9),3.5+R.uniform(-.5,.5),R.uniform(2.5,3.7)),(.3,.3,.2),4,R) for _ in range(13)]);bits(P,.058,mat('감',(.80,.24,.03),.3,coat=.6),sq=(1,1,.85),seg=16);tree(-2.6,7.5,4.6,'ginkgo',3,.12,1.5,4500);tree(3.2,8.5,4.8,'maple',4,.12,1.5,4500)
    leafcloud(np.c_[R.uniform(-3,3,160),R.uniform(-.6,4,160),R.uniform(.008,.02,160)],.06,LEAF['maple']+LEAF['ginkgo'],seed=6,flat=.93);daylight(sc=(1,.92,.78),d=(.7,.6,-1.))
# ---------- 9. 시장 골목
def awning(x,y,w,d,z,c1,c2,sd):
    """차양: 골목을 따라가는 나란한 줄무늬 천"""
    N=256;im=np.zeros((8,N,3));k=(np.arange(N)//32)%2;im[:,k==0]=lin(c1);im[:,k==1]=lin(c2);n=60
    o=cloth_grid(0,1,0,1,lambda P:np.c_[sd*(x-d*P[:,1]),y+w*(P[:,0]-.5),z-.34*P[:,1]-.05*np.sin(P[:,1]*PI)+.012*np.sin(P[:,0]*30)-np.where(P[:,1]>.97,.10+.03*np.abs(np.sin(P[:,0]*PI*8)),0)],imgmat('차양',im,.85),n);u=np.linspace(0,1,n);U,V=np.meshgrid(u,u,indexing='ij');setuv(o,np.stack([U,V],-1).reshape(-1,2));return o
def market():
    """재래시장 골목: 양옆 좌판과 간판, 비치는 지붕, 전구 줄"""
    fl=tile('시장바닥',(.30,.285,.26),(.25,.235,.215),.40,.40,'xy',(.15,.14,.13),.006,.5,.45,.25,.12);ground(fl,16,4);epic(np.array(_daystreet(21)),5.2,3.2,(0,14.5,1.5),.30,name='골목끝');R=np.random.default_rng(3);sh=paint('가게벽',(.42,.36,.28),.8,0,.2,2.);wd=wood('좌판',(.42,.26,.13),(.27,.15,.065),1.,.6,wear=.8);X=1.30
    rf=epic(np.ones((8,8,3))*np.array([.86,.92,.95]),3.6,18,(0,5.5,3.75),.62,(PI,0,0),'비침지붕');rf.visible_shadow=False;ir=paint('철골',(.20,.27,.29),.5,.2,.2)
    for k in range(8): y=.2+1.7*k;TB(np.c_[1.75*np.cos(np.linspace(0,PI,20)),y+0*np.linspace(0,1,20),3.15+.5*np.sin(np.linspace(0,PI,20))],.028,ir);rod((-1.75,y,3.15),(1.75,y,3.15),.016,ir)
    S=[('반찬','#b9432f'),('과일','#2f7a53'),('생선','#2f5f8f'),('떡집','#8a4f7d'),('건어물','#8a5a2c'),('신발','#3f6f78'),('두부','#5f7d3a'),('잡화','#a0572f')];CL=(('#2f7a5a','#f1ead8'),('#c8622f','#f1ead8'),('#35618f','#f1ead8'),('#a8863a','#f1ead8'))
    for sd in (-1,1):
        B(.12,17,3.3,(sd*(X+.25),6.2,1.65),sh,.01)
        for k in range(6):
            y=1.35+1.75*k;t,c=S[(k*2+(sd>0))%8];awning(X+.12,y,1.55,.62,2.14,*CL[(k+(sd>0)*2)%4],sd);v=Cv(420,150,c);v.r(8,8,412,142,None,8,'#f7efdc',5);v.t(210,78,t,98,'#fffaf0',wt='ExtraBold');im=v.out();o=empty('간판',(sd*.88,y-.55,2.30));o.rotation_euler=(0,0,sd*.10);Bp(o,.72,.09,.27,(0,0,0),paint('간판틀',lin(c),.45,.3),.012);pic(im,.70,.25,(0,-.047,0),emit=.35,name='간판글').parent=o
            for j in range(2):                                        # 계단 좌판
                xx=sd*(X-.30+.0*j-.34*(1-j));zz=.52+.20*j;B(.36,1.45,.04,(xx,y,zz),wd,.006);B(.33,1.40,zz-.02,(xx,y,(zz-.02)/2),paint('좌판앞',lin(('#5f7f76','#8a6a48','#58708a')[(k+j)%3]),.7),.006)
                for i in range(4):
                    yy=y-.54+.36*i;q=(k*3+i+j*2+(sd>0)*4)%7;col=('#d8432f','#e8a02c','#7fa043','#e0702c','#7a3f62','#e9d9a8','#c98a4a')[q];bk=paint('소쿠리',lin(('#c9a25c','#d0484a','#3f79a8')[q%3]),.6);LZ([(.001,0),(.11,0),(.155,.07),(.160,.07),(.115,-.005),(.001,-.005)],(xx,yy,zz+.026),bk,seg=28);n=26;a=np.arange(n)*2.4;r=.128*np.sqrt((np.arange(n)+.5)/n);bits(np.c_[r*np.cos(a),r*np.sin(a),.085+.075*(1-(r/.13)**2)+R.uniform(-.005,.005,n)],.030*R.uniform(.85,1.15,n),mat('물건%d'%q,lin(col),.35,coat=.45),(xx,yy,zz+.02),sq=(1,1,(1.,1.,1.5)[q%3]),seg=10)
                    if j==0 and i%2==0: c2=Cv(150,110,'#fbf4dc');c2.t(75,56,('3천원','5천원','2천원')[(i+k)%3],42,'#b3322a',wt='ExtraBold');o=pic(c2.out(),.13,.095,(xx-sd*.19,yy-.05,zz+.12),(-.15,0,-sd*.6),name='값')
    gl=G_('알전구',(1,.74,.40),9)
    for sd in (-1,1): TB(np.array([(sd*.42,-.5+.25*i,2.62-.09*abs(math.sin(i*.52))) for i in range(48)]),.005,BK(),seg=5);bits([(sd*.42,.10+.75*i,2.50) for i in range(15)],.042,gl,sq=(1,1,1.25),seg=12)
    [light((sd*.7,y,2.3),(sd*1.1,y+.2,.5),26,.5,(1,.76,.46)) for sd in (-1,1) for y in (1.2,3.6,6.4)];light((0,3,3.6),(0,3,0),150,3.2,(.86,.94,1));light((0,-2.6,2.8),(0,2,1),62,2.,(1,.94,.86))
# ---------- 10. 공원
def bench(x,y,rz=0.,w=1.35):
    e=empty('벤치',(x,y,0));e.rotation_euler=(0,0,rz);m=wood('벤치나무',(.44,.24,.105),(.29,.145,.058),1.,.5,wear=.8);k=paint('벤치쇠',(.055,.065,.062),.45,.3,.2);[Bp(e,w,.095,.032,(0,-.16+.115*i,.44),m,.008) for i in range(4)];[Bp(e,w,.030,.095,(0,.245+.028*i,.58+.13*i),m,.008,(-.2,0,0)) for i in range(3)]
    for a in (-1,1): [Bp(e,.045,.045,.43,(a*(w/2-.12),b,.215),k,.006) for b in (-.15,.16)];Bp(e,.045,.42,.035,(a*(w/2-.12),0,.41),k,.006);Bp(e,.045,.035,.50,(a*(w/2-.12),.275,.66),k,.006,(-.2,0,0));Bp(e,.05,.36,.03,(a*(w/2-.12),0,.64),k,.01);Bp(e,.035,.035,.22,(a*(w/2-.12),-.15,.54),k,.006)
    return e
def lamppost(x,y,h=2.7,on=0.,s=1.):
    k=paint('가로등대',(.045,.058,.055),.45,.35,.15);LZ([(.001,0),(.11,0),(.115,.05),(.07,.09),(.05,.30),(.034,.36),(.030,h),(.001,h)],(x,y,0),k);LZ([(.03,h),(.07,h+.02),(.12,h+.24),(.125,h+.25),(.115,h+.255),(.001,h+.25)],(x,y,0),G_('등갓유리',(1,.80,.50),on) if on else mat('등유리',(.74,.72,.64),.25,coat=.8),seg=8);LZ([(.15,h+.25),(.155,h+.265),(.06,h+.36),(.02,h+.40),(.001,h+.42)],(x,y,0),k,seg=8)
def park(kind):
    fall=kind!='cherry';far(skyim('#86b6de' if fall else '#a3c9e6','#f4ead8' if fall else '#fbeeea',.70,[(.10,.05,'#93a48c' if fall else '#a9b99c',2.),(.05,.04,'#a8863f' if fall else '#d9b3b6',5.),(.012,.03,'#8a7a3c' if fall else '#8fae72',8.)],.6,seed=4,haze='#e6e2d4'),20,e=1.05)
    ground(soil('잔디',(.26,.235,.075) if fall else (.15,.225,.065),(.17,.155,.055) if fall else (.095,.155,.045),3.,.1));R=np.random.default_rng(5);n=9000;P=np.c_[R.uniform(-5,5,n),R.uniform(.2,9,n),R.uniform(.01,.05,n)];pw=lambda y:.72+.05*np.sin(y*1.1);cxp=lambda y:.25*np.sin(y*.42)-.0;P=P[np.abs(P[:,0]-cxp(P[:,1]))>pw(P[:,1])+.08];leafcloud(P,.045,('#8a8a3c','#a79a4c','#6f7a35') if fall else ('#7fa552','#93b862','#668f45'),seed=9,flat=.2,long=2.6,name='풀')
    y=np.linspace(-4,15,90);e=np.linspace(-1,1,9);Y,E=np.meshgrid(y,e,indexing='ij');V=np.c_[(cxp(Y)+E*pw(Y)).ravel(),Y.ravel(),(.012-.008*E**2).ravel()];add_mesh('산책길',V,[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(89) for j in range(8)],soil('길',(.50,.43,.335),(.40,.335,.255),2.,.25));[TB(np.c_[cxp(y)+s_*(pw(y)+.03),y,0*y+.02],.045,stone('경계석',moss=.1),seg=8) for s_ in (-1,1)]
    k=('maple','ginkgo') if fall else ('cherry','cherry')
    for i,(x,yy,h,q) in enumerate(((-1.75,2.9,4.3,0),(1.85,3.5,4.4,1),(-2.3,6.2,4.8,1),(2.5,7.2,4.9,0),(-1.9,9.8,4.8,0),(2.1,11.2,5.,1))): tree(x,yy,h,k[q],i+3,.12,1.55,9000 if i<2 else 5200,.070 if fall else .058)
    bench(1.02,1.62,-.30,1.25);lamppost(-1.02,2.4,2.45);pc=LEAF['maple']+LEAF['ginkgo'] if fall else LEAF['cherry'];n=1500;leafcloud(np.c_[R.uniform(-3,3,n),R.uniform(-1.2,8,n),R.uniform(.016,.035,n)],.055 if fall else .030,pc,seed=2,flat=.93,name='떨어진잎');leafcloud(np.c_[R.uniform(-1.6,1.6,55),R.uniform(.6,4.5,55),R.uniform(.5,3.2,55)],.050 if fall else .032,pc,seed=12,name='날리는잎')
    OB.put('mix_coffee',(1.18,1.50,.456),(0,0,.4),.95);daylight(sc=(1,.88,.70) if fall else (1,.95,.88),d=(.6,.7,-1.));light((-.6,-2.4,2.6),(0,1.5,1.),45,1.8,(1,.94,.86))
def park_fall():
    """가을 공원: 단풍·은행나무 길, 벤치, 낙엽"""
    park('fall')
def park_spring():
    """벚꽃 핀 봄 공원: 꽃잎이 날리는 길과 벤치"""
    park('cherry')
# ---------- 11. 밤 놀이터
def aptim(W=900,H=1200,hz=.70):
    R=np.random.default_rng(8);Y,X=np.mgrid[0:1:H*1j,0:1:W*1j];t=np.clip(Y/hz,0,1)[...,None];im=np.array([.010,.016,.050])*(1-t)+np.array([.060,.062,.115])*t;[_E(im,(R.uniform(0,W),R.uniform(0,H*.3)),(1.4,1.4),(.6,.6,.7)) for _ in range(26)]
    for i,(x,w,h,s_) in enumerate(((.02,.26,.46,1.),(.33,.18,.34,.8),(.56,.17,.38,.85),(.76,.27,.50,1.))):
        x0,x1,y0=int(x*W),int((x+w)*W),int((hz-h)*H);im[y0:int(hz*H)+20,x0:x1]=np.array([.030,.034,.060])*s_;im[y0:int(hz*H)+20,x0:x0+int(w*W*.12)]=np.array([.018,.021,.042]);dx,dy=int(30*s_),int(34*s_)
        for a in range(x0+int(w*W*.17),x1-dx,dx):
            for b in range(y0+60,int(hz*H)-10,dy):
                c=((1.,.70,.32),(.95,.84,.60),(.62,.76,.95))[int(R.integers(3))] if R.random()<.36 else (.040,.046,.078);im[b:b+int(dy*.48),a:a+int(dx*.62)]=np.array(c)*(R.uniform(.45,1.) if c[0]>.5 else 1)
    return cv2.GaussianBlur(im.astype('f'),(0,0),1.6)
def playground():
    """아파트 앞 밤 놀이터: 미끄럼틀, 그네, 노란 가로등 불빛"""
    far(aptim(),20,e=1.5);ground(soil('밤흙',(.205,.195,.215),(.135,.13,.155),2.,.2));sand=soil('모래',(.44,.36,.255),(.34,.27,.185),4.,.15);LZ([(.0005,.02),(2.5,.02),(2.6,.0)],(0,2.7,0),sand,seg=80);ring(2.62,.055,(0,2.7,.03),paint('고무경계',(.16,.26,.24),.7),n=90)
    red=paint('놀이빨강',(.52,.07,.05),.35,.5,.2);yl=paint('놀이노랑',(.68,.42,.05),.35,.5,.2);bl=paint('놀이파랑',(.05,.20,.40),.35,.5,.2);ss=steel('미끄럼판',(.58,.59,.60),.22)
    # 미끄럼틀(왼쪽)
    x,y=-1.12,2.75;[rod((x+a,y+b,0),(x+a,y+b,1.95),.032,bl) for a in (-.30,.30) for b in (0,.60)];B(.66,.66,.05,(x,y+.30,1.10),yl,.01);[rod((x+a,y+b,1.55),(x+a2,y+b2,1.55),.018,red) for a,b,a2,b2 in ((-.30,0,-.30,.60),(.30,0,.30,.60),(-.30,.60,.30,.60))]
    v=np.array([(x+a,y-p,q+h) for p,q in zip(np.linspace(0,1.45,24),1.10-.98*np.linspace(0,1,24)**1.0*(1-.0)+.06*np.sin(np.linspace(0,PI,24))) for a,h in ((-.24,.14),(-.22,0),(.22,0),(.24,.14))]);o=add_mesh('판',v,[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j) for i in range(23) for j in range(3)],ss);sm=o.modifiers.new('s','SOLIDIFY');sm.thickness=.012;[TB(v[k::4],.022,red,seg=8) for k in (0,3)];a=np.array([(x-.42,y-.08,1.95),(x+.42,y-.08,1.95),(x+.42,y+.68,1.95),(x-.42,y+.68,1.95),(x,y+.30,2.50)]);o=add_mesh('지붕',a,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],red,smooth=False);sm=o.modifiers.new('s','SOLIDIFY');sm.thickness=.03
    # 그네(오른쪽)
    x,y=1.28,3.05;[rod((x+a*.92+0*b,y+b,0),(x+a*.80,y,2.10),.034,yl) for a in (-1,1) for b in (-.55,.55)];rod((x-.82,y,2.10),(x+.82,y,2.10),.036,bl);ch=steel('쇠줄',(.45,.45,.46),.35)
    for a,t in ((-.36,.10),(.36,-.02)): yy=y-math.sin(t)*1.6;z=2.10-math.cos(t)*1.6;[TB([(x+a+q,y,2.08),(x+a+q,(y+yy)/2,(2.08+z)/2),(x+a+q,yy,z)],.007,ch,seg=6) for q in (-.17,.17)];B(.40,.17,.03,(x+a,yy,z),red,.01,(-t,0,0))
    lamppost(.62,1.85,2.55,7.);light((.62,1.85,2.55),None,64,.12,(1,.70,.36),'POINT');light((.62,1.7,2.95),(.4,1.2,0),60,.4,(1,.70,.38));bench(-.98,1.35,.35,1.0)
    [tree(xx,yy,3.4,'green',k+2,.09,1.1,3200) for k,(xx,yy) in enumerate(((-2.6,6.),(2.9,6.5),(.1,8.5)))];light((-1.6,-2.4,3.4),(0,2.5,.8),62,2.,(.45,.56,1));light((2.4,6,5),(0,2,1),110,2.5,(.42,.54,1))
# ---------- 12. 해맞이 바닷가
def sunhalo(n=220):
    """해 둘레의 둥글고 부드러운 번짐(방향 없는 원)"""
    Y,X=np.mgrid[-1:1:n*1j,-1:1:n*1j];a=np.clip(1-np.hypot(X,Y),0,1)**2.2*.85;return a[...,None]*np.array([1.,.62,.30])
def sunrise():
    """새해 해맞이 바닷가: 수평선 위 둥근 해와 부드러운 빛(줄무늬 없음), 모래, 갯바위, 나무 난간"""
    far(skyim('#4f6f9f','#f7b883',.70,[],.40,(.755,.615,.001,'#ff9a4a'),seed=6),26,e=1.0);W_=.66*30;epic(sunhalo(),7.5,7.5,((.755-.5)*W_,25.7,1.+(.70-.615)*W_*1.5),1.6,name='햇무리',alpha=sunhalo()[...,0]);LZ([(.0005,.02),(1.16,.02),(1.18,0)],((.755-.5)*W_,25.4,1.+(.70-.615)*W_*1.5),G_('해',(1,.50,.17),7.),(PI/2,0,0),seg=96)
    sea=mat('바다',(.045,.085,.125),.10,coat=.3);g=G(sea);ob=g.n('TexCoord',3);g.bump(g.noise(g.map(ob,(.55,2.6,1)),2.6,4,.5),.75,.10);g.bump(g.noise(g.map(ob,(2,9,1)),3.,2),.35,.03);B(44,20.5,.05,(0,15.7,-.05),sea,.001)
    sd=soil('백사장',(.52,.40,.285),(.40,.30,.21),1.8,.12);cloth_grid(-9,9,-4.5,6.6,lambda P:np.c_[P[:,0],P[:,1],.0-.11*np.clip((P[:,1]-3.2)/3,0,1)+.030*noise(P*1.6,1.,4)*np.clip(np.hypot(P[:,0],P[:,1])-.5,0,1)],sd,170)
    fm=mat('물거품',(.80,.78,.74),.8);R=np.random.default_rng(2)
    for k,yy in enumerate((5.15,5.75,6.7)): x=np.linspace(-8,8,170);TB(np.c_[x,yy+.22*np.sin(x*1.1+k*2)+.08*np.sin(x*3.7+k),-.035+0*x],.040+.018*np.sin(x*5+k)+.012*np.sin(x*13),fm,seg=8)
    st=stone('갯바위',(.21,.195,.18),(.105,.10,.098),.15);[rock(x,y,z,r,k+3,st,(1,1,1)) for k,(x,y,z,r) in enumerate(((-1.95,3.9,.05,(.72,.55,.42)),(-1.2,4.5,-.02,(.42,.38,.24)),(2.6,5.4,.0,(.75,.5,.36)),(-2.9,6.4,.05,(1.,.7,.75)),(1.2,2.0,.0,(.17,.14,.09))))]
    wd=wood('난간목',(.40,.26,.145),(.26,.155,.08),1.,.65,wear=.8);[rod((x,2.5,-.05),(x,2.5,.78),.048,wd) for x in (-1.75,-1.05,1.05,1.75)];[TB(bez([(a,2.5,.70),(a+.23*q,2.5,.58),(a+.47*q,2.5,.58),(a+.70*q,2.5,.70)],14),.017,mat('굵은밧줄',(.55,.44,.28),.9)) for a,q in ((-1.75,1),(1.05,1))]
    c=Cv(420,260,'#7a4a2c');[c.t(210,88+86*i,t,68,'#fdf0d2',wt='ExtraBold') for i,t in enumerate(('새해 복','많이 받으세요'))];B(.62,.04,.40,(-.86,1.95,.95),wd,.012);pic(c.out(),.58,.36,(-.86,1.928,.95),name='새해판');[B(.05,.05,.95,(-.86+a,1.98,.45),wd,.01) for a in (-.24,.24)]
    G2=[(.9+.13*math.sin(k*1.7),1.05+.24*k) for k in range(7)];m=soil('발자국',(.36,.27,.19),(.29,.215,.15),3.,.1);[setattr(LZ([(.0005,.004),(.9,.004),(1,0)],(x+.06*(-1)**k,y,.018),m,(0,0,.1),seg=24),'scale',(.040,.085,1)) for k,(x,y) in enumerate(G2)]
    light((2.8,9,1.6),(0,0,.8),620,1.5,(1,.62,.34));light((0,3,8),(0,3,0),360,7,(.62,.68,.92));light((-1.6,-3,3),(0,2,.8),70,2.4,(1,.84,.72))
def _o(side,key,kc,fc,rims,pool,pc,fill=7.,low=5.): return dict(set=_1,emit=1,L=_L(side,key,kc,fc,low=low,fill=fill,rims=rims,pool=pool,pc=pc))
_SW=(1,.92,.80);_SK=(.80,.90,1)
LOOK=dict(
 taxi=dict(set=_1,emit=1,L=_L(-1,19,(1,.82,.64),(.62,.66,1.),low=5,fill=7,floor=1.4,rims=(((-.7,1.1,1.8),22,.5,(.45,.55,1)),((.7,1.1,1.8),18,.5,(1,.52,.24))),pool=5,pc=(1,.82,.62))),
 taxi_view=dict(set=_1,emit=1,L=_L(1,12,(1,.80,.60),(.52,.58,1.),low=2.,fill=3.5,floor=1.,rims=(((.1,1.35,1.45),13,.4,(1,.72,.46)),((-.8,1.5,1.7),15,.5,(.45,.55,1))),pool=4,pc=(1,.82,.62))),
 dream=dict(set=_1,emit=1,L=_L(-1,15,(.80,.78,1),(1,.74,.42),low=4,fill=6,rims=(((1.0,1.5,1.7),46,.6,(1,.62,.24)),((-1.1,1.4,2.1),26,.6,(.50,.50,1))),pool=9,pc=(.80,.76,1))),
 funeral=dict(set=_1,emit=1,L=_L(-1,19,(1,.95,.88),(.92,.94,1),rims=(((-1.1,1.1,2.2),24,.7,(1,.92,.80)),((1.1,1.1,2.2),24,.7,(1,.92,.80))),pool=14,pc=(1,.95,.88))),
 wedding=dict(set=_1,emit=1,L=_L(-1,20,(1,.90,.78),(1,.90,.86),rims=(((-.9,1.4,2.2),34,.7,(1,.78,.52)),((.9,1.4,2.2),34,.7,(1,.78,.52))),pool=15,pc=(1,.91,.80))),
 entry=dict(set=_1,emit=1,L=_L(-1,20,(1,.87,.70),(.94,.94,1),rims=(((-.9,1.1,2.2),30,.6,(1,.78,.52)),((1.1,1.1,2.1),20,.6,(1,.86,.70))),pool=14,pc=(1,.87,.70))),
 busin=dict(set=_1,emit=1,L=_L(-1,19,(.98,.96,.94),(1,.93,.84),rims=(((-.9,1.1,1.8),30,.7,(.92,.96,1)),((.9,1.1,1.8),30,.7,(1,.94,.84))),pool=14,pc=(1,.97,.92))),
 trail=_o(-1,24,_SW,_SK,(((-1.2,1.2,2.4),42,.6,(1,.86,.62)),((1.2,1.2,2.2),22,.7,_SK)),13,_SW),
 summit=_o(-1,25,_SW,_SK,(((-1.2,1.2,2.4),42,.6,(1,.88,.68)),((1.2,1.2,2.2),26,.7,_SK)),13,_SW),
 yard=_o(-1,24,_SW,_SK,(((-1.0,1.2,2.2),36,.6,(1,.84,.60)),((1.2,1.2,2.3),26,.7,_SK)),13,_SW),
 market=_o(1,21,(1,.90,.78),_SK,(((-.9,1.3,2.3),32,.5,(1,.74,.44)),((.9,1.3,2.3),32,.5,(1,.74,.44))),12,(1,.93,.84)),
 park_fall=_o(-1,24,(1,.89,.74),_SK,(((-1.2,1.2,2.4),44,.6,(1,.78,.46)),((1.2,1.2,2.2),24,.7,_SK)),13,(1,.90,.76)),
 park_spring=_o(-1,24,(1,.95,.88),_SK,(((-1.2,1.2,2.4),38,.6,(1,.90,.84)),((1.2,1.2,2.2),28,.7,(1,.84,.88))),13,(1,.95,.90)),
 playground=_o(1,19,(1,.78,.50),(.46,.58,1),(((.62,1.5,2.4),52,.4,(1,.68,.34)),((-1.3,1.2,2.2),34,.7,(.42,.54,1))),10,(1,.78,.50),fill=8.),
 sunrise=_o(1,18,(1,.80,.62),(.70,.76,1),(((1.3,1.4,1.5),58,.6,(1,.58,.28)),((-1.2,1.2,2.2),24,.7,(.66,.72,1))),12,(1,.84,.70)),
)
FRONT={}
def front(n,ca,SC,E,frame_):
    if n in FRONT: sets_in_front(n,ca,SC,E,frame_)
def sets_in_front(n,ca,SC,E,frame_):
    import sets_in as I;I.FRONT[n]=FRONT[n];I.front(n,ca,SC,E,frame_)
#                 샷별 배우(없으면 기본)
PAIR=dict(hall=('dog','fox'),taxi=('rabbit','bear'),taxi_view=('dog','rabbit'),dream=('sheep','rabbit'),funeral=('deer','bear'),wedding=('fox','tiger'),entry=('raccoon','rabbit'),busin=('sheep','magpie'),trail=('dog','fox'),summit=('tiger','bear'),yard=('turtle','sheep'),market=('raccoon','magpie'),park_fall=('deer','bear'),park_spring=('rabbit','dog'),playground=('fox','deer'),sunrise=('tiger','rabbit'))
def shots(n):
    a,b=PAIR[n];q=lambda c,ac,x=0,y=0,t=0:dict(c=c,a=ac,x=x,y=y,turn=t)
    if n=='taxi': return [dict(set=n,dur=2.4,frame='mid',cast=[q(a,'idle',-.24,.05)]),dict(set=n,dur=2.4,frame='mid',cx=.06,cast=[q(b,'idle',.34,-.82),q('tiger','explain',-.38,.05,8)]),dict(set=n,dur=2.4,frame='close',cast=[q(a,'idle',-.24,.05)])]
    if n=='taxi_view': return [dict(set=n,dur=2.4,frame='mid',cx=0,cast=[q(a,'idle',-.32,.55,180)])]*3
    return [dict(set=n,dur=2.4,frame='full',cast=[q(a,'idle')]),dict(set=n,dur=2.4,frame='full',cast=[q(a,'explain',-.33,0,14),q(b,'nod',.33,0,-14)]),dict(set=n,dur=2.4,frame='mid',cast=[q(b,'idle')])]
if __name__=='__main__':
    import json,subprocess
    A=sys.argv;out=A[1];w=A[3] if len(A)>3 else '480';J='/tmp/setout.json';PAIR.update({n:(A[5],A[5]) for n in PAIR} if len(A)>5 else {});S=[shots(n)[int(k)] for n in A[2].split('+') for k in (A[4].split('+') if len(A)>4 else '012')];json.dump(S,open(J,'w'));R=[]
    for k,q in enumerate(S): print(q['set'],flush=True);subprocess.run([sys.executable,'film.py',J,str(k),'/tmp/so','--test','14',w],check=True);R.append(cv2.imread(f'/tmp/so/t{k}_14.png')[...,:3])
    cv2.imwrite(out,np.hstack(R),[1,92])
