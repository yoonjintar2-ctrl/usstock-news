"""오브제 창고(3D 소품) — 이름으로 불러 무대나 투명 배경에 놓는다. 단위 m, 실물 크기, 바닥 z=0, 앞면 -y
    import objects;objects.put('phone',(x,y,z),(0,0,.3),1.)      # 무대 위에 놓기(1.=실물 크기)
    python3 objshot.py phone 출력.webp                            # 투명 배경으로 크게 뽑기
이름·한글 이름·보는 각도는 OBJ 표. 상표·실제 지폐 도안·실제 화투 도안은 쓰지 않는다(모두 직접 그린 무늬)"""
from sets import *
from sets import _peony,_E,_arc,_poly,_seed
from PIL import Image,ImageDraw,ImageFont
import bmesh
OBJ={}
PI=math.pi
_am=add_mesh
def add_mesh(name,v,f,mat,smooth=True,col=None,parent=None):
    """나뭇결 재질(wood)이 읽는 좌표 gc·hs 를 모든 모양에 적는다(긴 축을 따라 결이 흐른다)"""
    v=np.asarray(v,float);o=_am(name,v,f,mat,smooth,col,parent)
    if len(v) and any(n.type=='ATTRIBUTE' and n.attribute_name=='gc' for n in mat.node_tree.nodes):
        L=int(np.argmax(np.ptp(v,axis=0)));_seed[0]+=1;c=v[:,[(L+2)%3,L,(L+1)%3]]+np.random.default_rng(_seed[0]).uniform(-3,3,3)
        for k,x in (('gc',c),('hs',np.full((len(v),3),9.))): a=o.data.attributes.new(k,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',x.astype('f').ravel())
    return o
from scipy.interpolate import PchipInterpolator
_pc={}
def crv(x,xs,ys):
    """모나지 않은 보간(양 끝은 고정값)"""
    k=(tuple(xs),tuple(ys));f=_pc.setdefault(k,PchipInterpolator(xs,ys));return f(np.clip(x,xs[0],xs[-1]))
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','fonts')
def hx(s): v=np.array([int(s[i:i+2],16) for i in (0,2,4)])/255.;return tuple(float(x) for x in np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4))
def lin(im): v=np.asarray(im.convert('RGB'),'float32')/255.;return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def font(z,w='Bold'): return ImageFont.truetype(f'{FD}/Pretendard-{w}.otf',z)
def canvas(w,h,c): im=Image.new('RGB',(w,h),'#'+c);return im,ImageDraw.Draw(im)
def text(d,x,y,s,z,c,w='Bold',a='mm'): d.text((x,y),s,font=font(z,w),fill='#'+c,anchor=a)
class grp:
    """안에서 만든 것들을 한 덩어리로 묶는다"""
    def __init__(s,loc=(0,0,0),rot=(0,0,0),sc=1.,name='grp'): s.a=(loc,rot,sc,name)
    def __enter__(s): s.old=set(o.name for o in bpy.data.objects);l,r,c,n=s.a;s.e=e=empty(n,l);e.rotation_euler=r;e.scale=(c,)*3;return e
    def __exit__(s,*a):
        for o in list(bpy.data.objects):
            if o.name not in s.old and o is not s.e and o.parent is None: o.parent=s.e
def put(name,loc=(0,0,0),rot=(0,0,0),sc=1.,**k):
    with grp(loc,rot,sc,'obj_'+name) as e: OBJ[name]['fn'](**k)
    return e
def obj(ko,yaw=18,el=14,ev=0.):
    """yaw·el: 보는 각도(도), ev: 밝기 보정"""
    def f(fn): OBJ[fn.__name__]=dict(fn=fn,ko=ko,yaw=yaw,el=el,ev=ev);return fn
    return f
# ---------- 재질
def pl(name,col,rough=.45,coat=.2,wear=.35,mott=.10,metal=0.,er=.0012,sc=30.,sheen=0.,lift=1.7):
    """생활감 있는 겉면: 얼룩덜룩한 명암·광 + 모서리 닳음(베벨 법선과 견줌)"""
    m=mat(name,col,rough,coat=coat,metal=metal,sheen=sheen);g=G(m);ob=g.n('TexCoord',3);c=g.mix(1.,col,g.gray(g.rng(g.noise(ob,sc,4),.3,.7,1-mott,1+mott)),'MULTIPLY')
    if wear:
        bv=g.t.nodes.new('ShaderNodeBevel');bv.samples=4;bv.inputs[0].default_value=er;ge=g.t.nodes.new('ShaderNodeNewGeometry');dp=g.t.nodes.new('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT';g.p(dp.inputs[0],bv.outputs[0]);g.p(dp.inputs[1],ge.outputs['True Normal'])
        e=g.f('MULTIPLY',g.rng(g.f('ADD',dp.outputs['Value'],g.f('MULTIPLY',g.f('SUBTRACT',g.noise(ob,sc*5,4),.5),.25)),.96,.80),wear);c=g.mix(e,c,[min(.85,x*lift+.04) for x in col])
    g.p(g.b['Base Color'],c);g.p(g.b['Roughness'],g.rng(g.noise(ob,sc*1.7,4),.3,.7,max(.03,rough-.07),rough+.10));return m
def im_(name,im,rough=.6,coat=0.,mott=.06,fib=0.,emit=0.):
    """그림 재질(PIL 그림 또는 선형 배열) + 손때"""
    m=mat(name,(.5,)*3,rough,coat=coat);g=G(m);ob=g.n('TexCoord',3);t=g.img(lin(im) if isinstance(im,Image.Image) else im,g.n('TexCoord',2),name)
    if emit: g.p(g.b['Emission Color'],t);g.b['Emission Strength'].default_value=emit;g.p(g.b['Base Color'],(0,0,0,1));return m
    g.p(g.b['Base Color'],g.mix(1.,t,g.gray(g.rng(g.noise(ob,25,4),.3,.7,1-mott,1+mott)),'MULTIPLY'))
    if fib: g.bump(g.noise(ob,900,2),fib,.0006)
    return m
def solid(name,c,rough=.8,mott=.06,fib=.5): return im_(name,Image.new('RGB',(32,32),'#'+c),rough,0,mott,fib)
def steel(name='강철',c=(.56,.57,.58),r=.26): return pl(name,c,r,0,0.,.05,1.,sc=60)
def gold(name='금',c=(.72,.46,.14),r=.24): return pl(name,c,r,0,0.,.08,1.,sc=80)
def lensmat(name,tint=(.92,.97,1),a=.10):
    """얇은 유리알: 거의 비치고 비스듬할수록 반사"""
    m=mat(name,tint,.04);t=m.node_tree;N=t.nodes;b=N['Principled BSDF'];o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];tr=N.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*tint,1);fr=N.new('ShaderNodeLayerWeight');fr.inputs[0].default_value=.25;mx=N.new('ShaderNodeMixShader');ad=N.new('ShaderNodeMath');ad.inputs[1].default_value=a;ad.use_clamp=True
    b.inputs['Metallic'].default_value=1;t.links.new(fr.outputs[0],ad.inputs[0]);t.links.new(ad.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(b.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
# ---------- 모양
def outline(w,h,r,n=8):
    r=max(1e-6,min(r,w/2,h/2));P=[]
    for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,PI/2),(-w/2+r,-h/2+r,PI),(w/2-r,-h/2+r,1.5*PI)): P+=[(cx+r*math.cos(a0+PI/2*k/n),cz+r*math.sin(a0+PI/2*k/n)) for k in range(n+1)]
    return np.array(P)
def slab(w,h,d,r,m,front=None,e=None,loc=(0,0,0),rot=(0,0,0),back=None,n=10,k=5):
    """모서리 둥근 판(xz 면, 두께 y). front=앞면 재질(uv 0~1)"""
    e=min(d*.46,.0016 if e is None else e);R=[]
    for sd in (-1,1):
        for j in range(k) if sd<0 else range(k-1,-1,-1): a=PI/2*j/(k-1);i=e*(1-math.sin(a));o=outline(w-2*i,h-2*i,r-i,n);R.append(np.c_[o[:,0],np.full(len(o),sd*(d/2-e*(1-math.cos(a)))),o[:,1]])
    N=len(R[0]);v=np.concatenate(R);L=len(R);f=[tuple(range(N))]+[tuple((L-1)*N+j for j in range(N))[::-1]]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(L-1) for j in range(N)]
    o=add_mesh('slab',v,f,m);me=o.data;setuv(o,np.c_[v[:,0]/w+.5,v[:,2]/h+.5]);me.materials.append(front or m);me.materials.append(back or m);me.polygons[0].material_index=1;me.polygons[1].material_index=2;me.polygons[0].use_smooth=me.polygons[1].use_smooth=False
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o.location=loc;o.rotation_euler=rot;return o
def lat(prof,m,loc=(0,0,0),rot=(0,0,0),seg=64,fn=None,sc=(1,1,1)): v,f=lathe(prof,seg,fn);o=add_mesh('lat',v,f,m);o.location=loc;o.rotation_euler=rot;o.scale=sc;return o
def rod(P,r,m,seg=14,loc=(0,0,0),rot=(0,0,0),cap=True): P=np.array(P,float);v,f=tube(P,np.full(len(P),r) if np.isscalar(r) else np.array(r),seg,cap);o=add_mesh('rod',v,f,m);o.location=loc;o.rotation_euler=rot;return o
def torus(R,r,m,loc=(0,0,0),rot=(0,0,0),n=64,sx=1.,sz=1.,seg=12,sq=1.):
    a=np.linspace(0,2*PI,n,endpoint=False);b=np.linspace(0,2*PI,seg,endpoint=False);c,s_=np.cos(a),np.sin(a);c=np.sign(c)*np.abs(c)**sq;s_=np.sign(s_)*np.abs(s_)**sq;C=np.c_[c*R*sx,0*a,s_*R*sz];T=np.roll(C,-1,0)-np.roll(C,1,0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-12;U=np.cross(T,[0,1,0]);v=(C[:,None]+r*(np.cos(b)[None,:,None]*U[:,None]+np.sin(b)[None,:,None]*np.array([0,1,0]))).reshape(-1,3)
    o=add_mesh('tor',v,[(i*seg+j,i*seg+(j+1)%seg,((i+1)%n)*seg+(j+1)%seg,((i+1)%n)*seg+j) for i in range(n) for j in range(seg)],m);o.location=loc;o.rotation_euler=rot;return o
def ball(c,r,m,rot=(0,0,0),n=24):
    r=(r,)*3 if np.isscalar(r) else r;t=np.linspace(-PI/2,PI/2,n//2+1);return lat(np.c_[np.maximum(np.cos(t),1e-4),np.sin(t)],m,c,rot,n,sc=r)
def sdf(f,lo,hi,res,m,loc=(0,0,0),rot=(0,0,0)): v,t=mesh_sdf(f,lo,hi,res);o=add_mesh('sdf',v,t,m);o.location=loc;o.rotation_euler=rot;return o
def grid(fn,m,nu=60,nv=60,thick=0.,loc=(0,0,0),rot=(0,0,0)):
    """fn(u,v 0~1)→(n,3). v 는 아래→위"""
    U,V=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');U,V=U.ravel(),V.ravel();P=fn(U,V);o=add_mesh('grid',P,[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)],m);setuv(o,np.c_[U,V]);o.location=loc;o.rotation_euler=rot
    if thick: S_=o.modifiers.new('s','SOLIDIFY');S_.thickness=thick
    return o
def pouch(w,h,dep,mf,mb=None,seed=0,wr=.12,loc=(0,0,0),rot=(0,0,0),pw=3.):
    """종이봉투·주머니: 가운데가 부푼 앞뒤 두 장 + 구김"""
    with grp(loc,rot) as e:
        for sd in (-1,1):
            def fn(U,V):
                q=np.c_[U*w*9,V*h*9,0*U]/max(w,h);b=(1-np.abs(2*U-1)**pw)*(1-np.abs(2*V-1)**pw);y=dep/2*b**.7+dep*wr*b*(noise(q,1.1,seed+sd+1,3)+.6*np.abs(noise(q,.8,seed+6+sd,2)));return np.c_[(U-.5)*w*(1-.02*b),sd*np.maximum(y,.0002),(V-.5)*h]
            grid(fn,mf if sd<0 else (mb or mf),70,80)
    return e
def label(r,h,z,im,arc=2.6,rough=.55,coat=.1,name='라벨',loc=(0,0,0)): return grid(lambda U,V:np.c_[r*np.sin((U-.5)*arc),-r*np.cos((U-.5)*arc),z+V*h],im_(name,im,rough,coat),60,4,0,loc)
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg','-':'g'}
def seg7(d,x,y,h,s,c):
    """액정 숫자"""
    w=h*.52;t=h*.12
    for ch in s:
        if ch=='.': d.rectangle([x-t*.2,y+h-t,x+t*.8,y+h],fill=c);x+=t*1.5;continue
        L=dict(a=(t*.6,0,w-t*.6,t),g=(t*.6,h/2-t/2,w-t*.6,h/2+t/2),d=(t*.6,h-t,w-t*.6,h),f=(0,t*.6,t,h/2-t*.3),b=(w-t,t*.6,w,h/2-t*.3),e=(0,h/2+t*.3,t,h-t*.6),c=(w-t,h/2+t*.3,w,h-t*.6))
        for q in SEG.get(ch,''): a,b,p,r=L[q];d.rounded_rectangle([x+a,y+b,x+p,y+r],t*.3,fill=c)
        x+=w+t*1.3
    return x
def flower(d,x,y,r,c,core='f2c230',n=5,t=0.):
    for k in range(n): a=t+k*2*PI/n;px,py=x+.58*r*math.cos(a),y+.58*r*math.sin(a);d.ellipse([px-.46*r,py-.46*r,px+.46*r,py+.46*r],fill='#'+c)
    d.ellipse([x-.24*r,y-.24*r,x+.24*r,y+.24*r],fill='#'+core)
# ---------- 1) 돈·문서
def phone_ui(kind='chat'):
    """화면(1080×2280): chat=말풍선 대화, call=전화, lock=잠금"""
    im,d=canvas(1080,2280,'aebfd0' if kind=='chat' else '1d2740')
    d.rectangle([0,0,1080,230],fill='#9db0c3' if kind=='chat' else '#1d2740');d.ellipse([515,50,565,100],fill='#05070a');text(d,140,86,'9:41',44,'20262e' if kind=='chat' else 'ffffff')
    if kind=='chat':
        text(d,540,178,'우리 막내',58,'20262e');d.line([(70,150),(45,178),(70,206)],fill='#20262e',width=9)
        def bub(y,s,me):
            f=font(66,'SemiBold');L=s.split('|');w=max(d.textlength(t,font=f) for t in L)+100;h=70+88*len(L);x=1080-50-w if me else 200;c='#cfe8b0' if me else '#ffffff'
            d.polygon([(x+w-46,y+18),(x+w+26,y+6),(x+w-10,y+66)] if me else [(x+46,y+18),(x-26,y+6),(x+10,y+66)],fill=c);d.rounded_rectangle([x,y,x+w,y+h],52,fill=c)
            for i,t in enumerate(L): d.text((x+50,y+78+88*i),t,font=f,fill='#22262c',anchor='lm')
            if not me: d.rounded_rectangle([50,y-10,170,y+110],44,fill='#f3b79a');d.ellipse([88,y+14,132,y+58],fill='#fff3ea');d.pieslice([72,y+62,148,y+140],180,360,fill='#fff3ea')
            return y+h+46
        y=bub(320,'엄마, 뭐 하세요?',0);y=bub(y,'밥 먹는다',1);y=bub(y,'이번 주말에|집에 갈게요!',0);y=bub(y,'그래, 조심히 와라|김치 싸 놓을게',1);y=bub(y,'네! 사랑해요',0);y=bub(y,'나도',1)
        d.rectangle([0,2090,1080,2280],fill='#f4f6f8');d.rounded_rectangle([110,2125,930,2235],55,fill='#ffffff',outline='#cfd6dd',width=4);d.ellipse([955,2130,1055,2230],fill='#9ccb74');d.polygon([(985,2155),(1035,2180),(985,2205)],fill='#ffffff')
    elif kind=='call':
        text(d,540,520,'모르는 번호',96,'ffffff');text(d,540,640,'전화가 왔습니다',54,'b8c4dc','SemiBold');d.ellipse([370,820,710,1160],fill='#3c4b70');d.ellipse([470,890,610,1030],fill='#c9d3ea');d.pieslice([420,1040,660,1290],180,360,fill='#c9d3ea');d.rectangle([370,1161,710,1300],fill='#1d2740')
        for x,c in ((270,'e0483e'),(810,'3fb55f')): d.ellipse([x-110,1680,x+110,1900],fill='#'+c);d.arc([x-52,1755,x+52,1880],200,340,fill='#ffffff',width=30)
    else:
        for k in range(1100): t=k/1100;d.line([(0,1180+k),(1080,1180+k)],fill=(int(29+70*t),int(39+40*t),int(64+70*t)))
        text(d,540,480,'9:41',230,'ffffff');text(d,540,650,'새 메시지 1개',58,'d6def0','SemiBold');d.rounded_rectangle([70,860,1010,1080],50,fill='#33415f');d.rounded_rectangle([115,905,245,1035],36,fill='#9ccb74');text(d,290,935,'김여사',54,'ffffff',a='lm');text(d,290,1010,'내일 산에 갈까요?',50,'d6def0','SemiBold','lm')
    return im
@obj('휴대폰(말풍선 대화)',-20,8)
def phone(kind='chat',case='9c2f35'):
    bd=pl('폰몸',(.020,.022,.028),.25,.8,.2);cs=pl('폰케이스',hx(case),.55,.1,.45,.10,lift=1.5)
    with grp((0,0,.0803)):
        slab(.0745,.157,.0082,.0105,bd,im_('화면'+kind,phone_ui(kind),.10,.25,emit=1.0),.0022);slab(.0785,.1605,.0078,.0125,cs,e=.0028,loc=(0,.0022,0))
        for z,h in ((.030,.024),(.004,.012)): B(.0016,.0035,h,(.0397,.001,z),cs,.0007)
        for z in (.056,.038): lat([(.0001,0),(.0075,0),(.0075,.0018),(.006,.0022),(.0001,.0022)],bd,(-.021,.006,z),(-PI/2,0,0),32)
@obj('휴대폰(모르는 전화)',18,8)
def phone_call(): phone('call','2f4a63')
@obj('휴대폰(잠금 화면 알림)',-18,8)
def phone_lock(): phone('lock','6a5a86')
def bill_im(s=0):
    """만 원권 '느낌'만: 초록 종이·흰 여백·둥근 꽃무늬. 실제 도안·글자·숫자 없음"""
    im,d=canvas(1180,544,'b9d6a8');S=np.zeros((544,1180),np.uint8)
    for k in range(34): cv2.polylines(S,[np.int32([(x,272+(60+k*5)*math.sin(x*.0125+k*.13+s)*math.cos(x*.0041)) for x in range(0,1181,6)])],False,255,1,cv2.LINE_AA)
    im.paste(Image.new('RGB',im.size,'#6fa56c'),mask=Image.fromarray((S*.75).astype('uint8')));d.rectangle([26,26,1153,517],outline='#3f7a47',width=7);d.rectangle([42,42,1137,501],outline='#6fa36c',width=3)
    d.rectangle([60,60,230,483],fill='#dfe9cf');d.ellipse([92,190,198,296],outline='#bccfb2',width=5)
    for r,c in ((170,'5f9a60'),(150,'cfe3bf'),(128,'4a8652'),(110,'b9d6a8')): d.ellipse([850-r,272-r*1.15,850+r,272+r*1.15],fill='#'+c)
    for k in range(12): a=k*PI/6;d.ellipse([850+58*math.cos(a)-26,272+58*math.sin(a)-26,850+58*math.cos(a)+26,272+58*math.sin(a)+26],outline='#356e40',width=6)
    flower(d,850,272,56,'44804e','e6efd9',8)
    for x in (330,440,550): flower(d,x,410,34,'7dac7f','e6efd9');d.line([(x-40,460),(x+40,460)],fill='#4a8652',width=6)
    for y in (110,146,182): d.rounded_rectangle([300,y,300+260-(y-110)*1.6,y+14],7,fill='#6f9f74')
    return im
def bill(m,loc,rot,seed=0,amp=.004):
    a,b=np.random.default_rng(seed).uniform(-1,1,2);return grid(lambda U,V:np.c_[(U-.5)*.148,amp*(a*np.sin(U*PI)+b*np.sin(U*5+V*2)+.4*np.sin(V*4+U*3)),(V-.5)*.068],m,24,12,.00022,loc,rot)
def bills(n=8,fan=.10):
    m=im_('지폐',bill_im(),.75,0,.10,.3);[bill(m,(0,.0017*k,0),(0,(k-(n-1)/2)*fan,0),k,.0006) for k in range(n)]
@obj('만 원권 느낌 지폐 다발',-14,30)
def cash():
    m=im_('지폐',bill_im(),.75,0,.10,.3);ed=pl('지폐옆',hx('b9ccae'),.85,0,0,.2,sc=400);bd=solid('띠지','f1ead8',.75,.1,.3)
    for x,y,z,r in ((0,0,.0085,.06),(.006,.004,.0262,-.10),(-.004,0,.0439,.03)):
        with grp((x,y,z),(0,0,r)): slab(.148,.068,.0165,.0008,ed,m,.0004,(0,0,0),(-PI/2,0,0));slab(.024,.0695,.0174,.001,bd,e=.0004,loc=(-.022,0,0),rot=(-PI/2,0,0))
    for k,(a,b,r) in enumerate(((-.055,-.062,.42),(.045,-.070,-.25))): bill(m,(a,b,.0045+.002*k),(-PI/2+.03,0,r),k+3,.003)
@obj('돈 봉투(지폐가 삐져나온 흰 봉투)',14,8)
def money_envelope(word='감사합니다'):
    im,d=canvas(560,1100,'f6f2e8');[text(d,280,300+i*116,c,92,'2a2a2e','SemiBold') for i,c in enumerate(word)];m=im_('봉투',im,.8,0,.05,.5);bk=solid('봉투뒤','f2ecdf')
    with grp((0,0,.098),(-.06,0,0)):
        with grp((.002,-.004,.062),(0,PI/2,0)): bills(5,.022)
        pouch(.096,.196,.018,m,bk,3)
@obj('축의금 봉투',-12,8)
def gift_envelope():
    im,d=canvas(560,1100,'f7f3ea');d.rectangle([0,0,560,1100],outline='#e8dfcd',width=8);[text(d,280,250+i*170,c,150,'2b2624','SemiBold') for i,c in enumerate('축결혼')];flower(d,280,900,80,'d3574f');flower(d,400,960,50,'e59a8e');d.line([(130,975),(200,985)],fill='#6a8f5b',width=9)
    with grp((0,0,.098),(-.06,0,0)): pouch(.096,.196,.010,im_('봉투2',im,.8,0,.05,.5),solid('봉투뒤2','f2ecdf'),7)
@obj('통장',-22,18)
def bankbook():
    im,d=canvas(1000,640,'2f6f8f');d.polygon([(0,430),(1000,250),(1000,640),(0,640)],fill='#e9efe9');d.polygon([(0,430),(1000,250),(1000,290),(0,470)],fill='#e8b84a');text(d,80,120,'통 장',120,'ffffff','ExtraBold','lm');text(d,84,230,'저축예금',54,'d7e8ee','SemiBold','lm');text(d,84,560,'이름',40,'5a6a70','SemiBold','lm');d.line([(180,585),(520,585)],fill='#8fa0a4',width=4);text(d,350,555,'김 복 순',50,'2a3438');flower(d,870,120,72,'7fb3c7','e9efe9')
    pg,q=canvas(1000,640,'f3f1e4');q.rectangle([40,40,960,100],fill='#cfe0df');[text(q,x,70,s,36,'3e5a5e') for x,s in ((130,'날짜'),(350,'찾으신 돈'),(600,'맡기신 돈'),(840,'남은 돈'))]
    for i,(a,b,c,e) in enumerate((('12.01','','300,000','1,254,000'),('12.05','50,000','','1,204,000'),('12.11','128,000','','1,076,000'),('12.20','','700,000','1,776,000'),('12.24','200,000','','1,576,000'),('12.28','','5,000','1,581,000'))):
        y=150+i*76;q.line([(40,y+38),(960,y+38)],fill='#b9cfcc',width=3);[text(q,x,y,s,38,'2c3236','SemiBold','rm' if x>200 else 'mm') for x,s in ((130,a),(450,b),(700,c),(940,e))]
    cv=im_('통장표지',im,.42,.35,.06);pm=im_('통장속',pg,.8,0,.05,.4);pe=pl('종이옆',hx('efe9d8'),.9,0,0,.15,sc=500);bk=pl('통장뒤',hx('2a6482'),.45,.3,.4)
    with grp((-.022,.040,.047),(-.24,0,.05)): slab(.142,.091,.0016,.004,pe,pm,.0005);slab(.146,.094,.0012,.005,bk,e=.0004,loc=(0,.0018,0))
    with grp((.022,-.030,.0465),(-.24,0,-.05)): slab(.140,.089,.0045,.003,pe,e=.0006,loc=(-.001,.0030,0));slab(.146,.093,.0011,.005,bk,cv,.0004);slab(.146,.093,.0011,.005,bk,e=.0004,loc=(0,.0060,0))
@obj('영수증',16,6)
def receipt():
    im,d=canvas(560,1500,'f8f6f0');text(d,280,90,'영 수 증',76,'2b2b2e','ExtraBold');text(d,280,170,'2026-12-28  18:42',34,'55555a','SemiBold');y=230
    def ln(y): d.line([(40,y),(520,y)],fill='#8a8a8a',width=3)
    ln(y);y+=50
    for a,b in (('두부','2,500'),('대파','3,200'),('고등어','8,900'),('배추','6,800'),('귤 한 상자','15,000'),('달걀','7,400'),('소고기 국거리','24,000'),('믹스커피','12,500')): text(d,44,y,a,42,'333338','SemiBold','lm');text(d,516,y,b,42,'333338','SemiBold','rm');y+=76
    ln(y);y+=62;text(d,44,y,'합 계',58,'1d1d20','ExtraBold','lm');text(d,516,y,'80,300',58,'1d1d20','ExtraBold','rm');y+=70;ln(y);y+=56;text(d,280,y,'고맙습니다',46,'44444a','SemiBold');R=np.random.default_rng(2);x=70
    while x<490: w=int(R.integers(3,10));d.rectangle([x,y+70,x+w,y+190],fill='#26262a');x+=w+int(R.integers(4,10))
    def fn(U,V):
        s=V*.21;r=.020;b=.028;th=np.clip((b-s)/r,0,2.4);z=np.where(s>b,s-b,-r*np.sin(th));y=np.where(s>b,0,-r*(1-np.cos(th)));t=np.clip((V-.80)/.2,0,1);return np.c_[(U-.5)*.078,y+.030*t**2+.0030*np.sin(V*9+U*2)+.0010*noise(np.c_[U*4,V*14,0*U],1.2,3),z+.0205-.010*t**2]
    grid(fn,im_('영수증',im,.55,.05,.04,.2),40,160,.0002)
@obj('도장과 인주',-20,24)
def seal(pad=True):
    w=wood('도장나무',(.30,.085,.035),(.15,.035,.015),6,.25);lat([(.0001,0),(.0085,0),(.0092,.0008),(.0092,.004),(.0085,.012),(.0078,.030),(.0084,.046),(.0092,.054),(.0085,.0605),(.005,.064),(.0001,.0645)],w);ball((0,-.0086,.040),(.0016,.0010,.0016),pl('점',(.75,.70,.55),.3,.5,0));lat([(.0001,-.0004),(.0084,-.0004),(.0090,.0012)],pl('인주물',(.45,.025,.018),.6,.2,0))
    if pad:
        c=pl('인주통',(.030,.030,.034),.3,.6,.4);lat([(.0001,0),(.026,0),(.028,.002),(.028,.012),(.0265,.0135),(.0245,.0135),(.0240,.010),(.0001,.010)],c,(-.045,.006,0));lat([(.0001,.0118),(.018,.0115),(.0238,.0100)],pl('인주',(.52,.020,.014),.75,.1,0,.25,sc=300),(-.045,.006,0));lat([(.0001,.004),(.0265,.004),(.0290,.002),(.0290,-.009),(.0275,-.009),(.0270,.001),(.0001,.001)],c,(-.055,.050,.024),(1.15,0,.2))
@obj('유언장 봉투와 도장',-16,10)
def will():
    im,d=canvas(620,1200,'e6d3ac');d.rectangle([36,36,584,1164],outline='#b89a63',width=5);[text(d,310,320+i*190,c,170,'241a14','ExtraBold') for i,c in enumerate('유언장')];d.ellipse([240,900,380,1040],outline='#b3271f',width=13);text(d,310,970,'인',80,'b3271f','ExtraBold')
    with grp((0,0,.108),(-.07,0,0)): pouch(.112,.216,.010,im_('유언봉투',im,.85,0,.10,.6),solid('유언뒤','dcc79c',.85,.1,.6),11);grid(lambda U,V:np.c_[(U-.5)*.100,.0008*np.sin(U*6),V*.030+.092],solid('유언속','f5efe0'),20,6,.0012)
    with grp((.072,-.030,0),(0,0,.3)): seal(False)
@obj('청첩장',16,8)
def invitation():
    im,d=canvas(860,1200,'fbf6ef');d.rectangle([44,44,816,1156],outline='#d9b98a',width=6)
    for x in (190,670): d.ellipse([x-46,330,x+46,362],fill='#8fae83')
    for x,y,r,c in ((430,250,86,'e79a97'),(318,300,60,'f3c3b7'),(548,300,62,'f0b3aa'),(240,360,38,'e79a97'),(622,366,40,'f3c3b7')): flower(d,x,y,r,c)
    text(d,430,560,'저희 결혼합니다',86,'5a4335','ExtraBold');[text(d,430,690+72*i,s,46,'7a6553','SemiBold') for i,s in enumerate(('오셔서 따뜻한 마음으로','축복해 주세요'))];d.line([(300,860),(560,860)],fill='#d9b98a',width=4);text(d,430,930,'새봄 토요일 낮 한 시',46,'7a6553','SemiBold')
    pe=pl('카드옆',hx('f3ebdd'),.85,0,0,.05)
    with grp((0,0,.079),(-.10,0,0)): slab(.112,.156,.0012,.002,pe,im_('청첩장',im,.7,.05,.03,.4),.0004);slab(.112,.156,.0012,.002,pe,e=.0004,loc=(.012,.020,0),rot=(0,0,-.32))
    rb=mat('리본',hx('c9807d'),.4,sheen=.5)
    with grp((0,-.014,.012)):
        for s_ in (-1,1): grid(lambda U,V:np.c_[s_*(.002+.017*np.sin(U*PI)+.004*U),.004*np.cos(U*2*PI)-.004,.010*np.sin(U*2*PI)+(V-.5)*.007],rb,40,5,.0005);grid(lambda U,V:np.c_[s_*(.002+.020*U)+(V-.5)*.007,-.003+.002*np.sin(U*5),-.009*U],rb,20,5,.0005)
        ball((0,-.004,0),(.0045,.0035,.005),rb)
@obj('돼지 저금통',-28,10)
def piggybank():
    m=pl('돼지',hx('e58c93'),.22,.9,.15,.05)
    def f(P):
        d=ell(P,(0,.01,.085),(.068,.088,.066));d=smin(d,ell(P,(0,-.074,.088),(.030,.024,.026)),.022)
        for s_ in (-1,1):
            for y in (-.040,.058): d=smin(d,ell(P,(s_*.036,y,.022),(.018,.018,.026)),.014)
            d=smin(d,ell(P,(s_*.040,-.036,.146),(.020,.009,.024),(.35,s_*.5,0)),.010);d=smax(d,-ell(P,(s_*.010,-.098,.090),(.0045,.006,.007)),.003)
        return smax(smax(d,-P[:,2],.004),-np.maximum(np.maximum(np.abs(P[:,0])-.0024,np.abs(P[:,1]-.010)-.020),.135-P[:,2]),.002)
    sdf(f,(-.085,-.115,-.004),(.085,.115,.18),.0030,m);k=pl('돼지눈',(.02,.015,.015),.15,1,0);ch=pl('볼',hx('e0676f'),.35,.5,0)
    for s_ in (-1,1): ball((s_*.030,-.064,.113),(.0055,.004,.0065),k);ball((s_*.0425,-.0555,.093),(.011,.0035,.008),ch,(0,0,s_*.62))
    t=np.linspace(0,1,40);rod(np.c_[.010*np.sin(t*11),.092+.022*t,.092+.010*np.cos(t*11)],np.linspace(.0045,.0025,40),m);g=gold('동전',(.70,.47,.16),.3);pr=[(.0001,0),(.0125,0),(.0132,.0006),(.0132,.0015),(.0125,.0021),(.0001,.0021)];lat(pr,g,(-.001,.010,.156),(0,PI/2,0),48);[lat(pr,g,p,r,48) for p,r in (((.078,-.075,0),(0,0,0)),((.086,-.068,.0021),(.05,0,0)),((-.082,-.070,0),(0,0,0)))]
# ---------- 2) 건강
def tablet(m,loc,rot=(0,0,0),r=.0045,h=.0036): lat([(.0001,0),(r*.86,0),(r,h*.22),(r,h*.78),(r*.86,h),(.0001,h*1.08)],m,loc,rot,24)
def pills(): return [pl('알'+c,hx(c),.3,.6,0,.04) for c in ('f4f1ea','e8a13a','d9534a','7fb7c9')]
@obj('약봉지',-14,10)
def pill_bag():
    im,d=canvas(860,1200,'fbfaf5');d.rectangle([0,0,860,150],fill='#3f8f7a');text(d,430,78,'약 봉 투',92,'ffffff','ExtraBold');text(d,430,430,'약',330,'2f7a66','Black');y=690
    for a,b in (('이름','박 순 자 님'),('먹는 때','아침 · 점심 · 저녁'),('식사 뒤','30분')): text(d,80,y,a,48,'6b7772','SemiBold','lm');text(d,300,y,b,56,'29322f','Bold','lm');d.line([(280,y+42),(780,y+42)],fill='#b9c6c0',width=4);y+=120
    d.rounded_rectangle([80,1060,780,1150],20,fill='#e6f1ec');text(d,430,1105,'물과 함께 드세요',46,'2f7a66')
    with grp((0,.02,.094),(-.08,0,0)): pouch(.132,.186,.026,im_('약봉투',im,.75,0,.05,.5),solid('약봉뒤','f3f1ea'),5)
    P=pills();sm=pl('약포띠',hx('8fc3b2'),.5,.2,0);fm=pl('약포',(.80,.84,.84),.18,.8,0,.03)
    for k in range(3):
        with grp((-.052+.052*k,-.045-.004*(k%2),.008),(-PI/2+.10,0,.05*(k-1))):
            pouch(.048,.062,.009,lensmat('투명포%d'%k,(.93,.96,.97),.16),fm,k,.10);slab(.048,.010,.0008,.0005,sm,loc=(0,-.0006,.031))
            for j in range(4): tablet(P[(j+k)%4],(-.012+.009*j,-.0015,-.012+.006*((j*7+k)%3)),(PI/2,0,0),.0046)
@obj('알약통',16,12)
def pill_bottle():
    im,d=canvas(1200,620,'fbfaf6');d.rectangle([0,0,1200,120],fill='#d8703f');text(d,600,62,'하루 한 알',80,'ffffff','ExtraBold');text(d,600,270,'영양제',170,'33302c','Black');text(d,600,420,'아침 식사 뒤',72,'6b625a','SemiBold');d.rectangle([0,540,1200,620],fill='#f0d9c8')
    lat([(.0001,0),(.027,0),(.030,.003),(.030,.068),(.027,.076),(.021,.081),(.021,.084),(.0001,.084)],pl('약병',hx('b8622a'),.12,1.,0,.05));label(.0304,.046,.014,im,3.4)
    rib=lambda v:v*np.where((np.hypot(v[:,0],v[:,1])>.0243)&(v[:,2]<.1035),1+.022*np.sin(np.arctan2(v[:,1],v[:,0])*48),1)[:,None]*[1,1,0]+v*[0,0,1]
    lat([(.0001,.084),(.0245,.084),(.0252,.086),(.0252,.102),(.0238,.1045),(.0001,.105)],pl('흰뚜껑',hx('f2efe8'),.45,.2,.3),fn=rib,seg=288);P=pills()
    for x,y,k in ((-.046,-.030,0),(-.036,-.046,1),(.040,-.040,2),(.052,-.028,0),(-.058,-.044,2),(.030,-.052,1),(.004,-.046,3)): tablet(P[k],(x,y,0),(0,0,0),.0062,.0050)
def dropper(col,word,cap,loc,rz=0.,h=1.):
    """작은 물약 병(안약·무좀약이 헷갈리는 바로 그 크기)"""
    im,d=canvas(900,500,'fbfaf6');d.rectangle([0,0,900,90],fill='#'+col);d.rectangle([0,440,900,500],fill='#'+col);text(d,450,265,word,230 if len(word)<3 else 185,'26282b','Black')
    with grp(loc,(0,0,rz)):
        lat([(.0001,0),(.0125,0),(.0135,.001),(.0135,.036*h),(.0120,.041*h),(.0068,.044*h),(.0068,.048*h),(.0001,.048*h)],pl('물약병',hx('eef0ee'),.35,.3,.1,.03),seg=48);label(.01365,.026*h,.007,im,2.9)
        lat([(.0001,.046*h),(.0088,.046*h),(.0092,.047*h),(.0080,.066*h),(.0062,.070*h),(.0001,.071*h)],pl('병뚜껑'+cap,hx(cap),.45,.3,.3),fn=lambda v:v*[1,1,0]*(1+.03*np.sin(np.arctan2(v[:,1],v[:,0])*24))[:,None]+v*[0,0,1],seg=192)
@obj('안약과 무좀약(똑같이 생긴 작은 병 다섯)',-8,14)
def eye_drops():
    for i,(c,w,k,y) in enumerate((('d9773f','무좀약','f2f0ea',.004),('4f8fc4','안약','f2f0ea',-.004),('5f9a68','물파스','f2f0ea',.006),('b0525f','빨간약','f2f0ea',-.002),('8a72b0','귀약','f2f0ea',.005))): dropper(c,w,k,((i-2)*.0325,y,0),(-.12,.1,-.05,.14,-.1)[i])
@obj('무좀약 한 병',-12,10)
def foot_drop(): dropper('d9773f','무좀약','f2f0ea',(0,0,0))
@obj('감기약 상자와 알약 판',-18,20)
def cold_medicine():
    im,d=canvas(1200,700,'f8f6ef');d.rectangle([0,0,1200,190],fill='#2f76a8');text(d,70,98,'콧물 · 재채기 · 코막힘',84,'ffffff','ExtraBold','lm');text(d,70,370,'감기약',240,'28323a','Black','lm');text(d,76,560,'10알',90,'6a7680','Bold','lm');[d.ellipse([830+130*i,420,940+130*i,530],fill=c) for i,c in enumerate(('#e8a13a','#7fb7c9'))]
    b=pl('약상자',hx('f3f1ea'),.6,.1,.3,.04)
    with grp((0,.020,.032),(0,0,.06)): slab(.115,.064,.022,.0012,b,im_('감기약',im,.5,.25),.0008)
    s_=steel('은박',(.66,.67,.68),.32);P=[pl('노랑알',hx('e8a13a'),.25,.7,0,.03),pl('하늘알',hx('7fb7c9'),.25,.7,0,.03)]
    with grp((.006,-.042,.004),(-PI/2+.05,0,-.14)):
        slab(.098,.042,.0012,.004,s_,e=.0004)
        for i in range(10):
            x,z=(i%5-2)*.0178,(i//5-.5)*.019
            if i in(4,9): lat([(.0062,0),(.0068,.0006),(.0060,.0012)],s_,(x,-.0006,z),(PI/2,0,0),24);lat([(.0001,.0002),(.0060,.0002)],pl('빈자리',(.12,.12,.13),.6,0,0),(x,-.0007,z),(PI/2,0,0),24)
            else: ball((x,-.0010,z),(.0062,.0040,.0062),P[i%2],n=20)
    tablet(P[0],(.066,-.052,0),(0,0,0),.0058,.0046);tablet(P[1],(.052,-.066,0),(0,0,0),.0058,.0046)
@obj('혈압계(위 138 아래 86)',-20,24)
def bp_monitor(hi='138',lo='86',pulse='72'):
    im,d=canvas(900,760,'c4cfba');k='#1d2a22';[text(d,60,y,s,60,'33443a','Bold','lm') for y,s in ((150,'최고'),(400,'최저'),(630,'맥박'))]
    for s,y,h in ((hi,40,220),(lo,300,200),(pulse,560,140)): seg7(d,850-len(s)*h*.676,y,h,s,k)
    bd=pl('혈압계몸',hx('f0efe9'),.4,.3,.25,.04);gy=pl('혈압계회색',hx('9fb2bd'),.45,.3,.3);bl=pl('시작단추',hx('2f78b5'),.35,.5,.3)
    with grp((0,0,.052),(-1.02,0,0)):
        slab(.150,.120,.046,.016,bd,e=.009);slab(.086,.074,.003,.005,gy,loc=(-.022,-.0232,.012));slab(.078,.066,.0015,.003,gy,im_('액정',im,.15,.9),.0005,(-.022,-.0252,.012));slab(.036,.030,.005,.012,bl,e=.002,loc=(.049,-.0240,-.018));[slab(.030,.013,.004,.006,gy,e=.0015,loc=(.049,-.0238,z)) for z in (.018,.036)]
    cf=fabric('커프',hx('3f5a72'),.5,900,.3)
    with grp((.165,.030,.057),(0,0,-.5)):
        grid(lambda U,V:np.c_[(.054-.010*U)*np.cos(U*7.6+1.2),(V-.5)*.135,(.054-.010*U)*np.sin(U*7.6+1.2)],cf,120,16,.0055)
    rod(bez([(.072,.02,.030),(.13,-.07,.004),(.11,-.10,.004),(.175,-.040,.012)],50),.0034,pl('고무관',(.05,.055,.06),.5,.2,0))
@obj('혈당기(108)',-16,34)
def glucose_meter(val='108'):
    im,d=canvas(700,560,'c6d2c0');seg7(d,350-len(val)*300*.676/2,90,300,val,'#1b2822');text(d,560,480,'mg/dL',62,'2f4037');text(d,130,480,'식후',62,'2f4037')
    bd=pl('혈당기몸',hx('f1f0ec'),.32,.5,.25,.03);bl=pl('혈당기띠',hx('3b8f9c'),.4,.4,.3)
    with grp((0,0,.010),(-PI/2+.05,0,.12)):
        slab(.056,.096,.018,.020,bl,e=.006);slab(.050,.090,.0185,.018,bd,e=.004,loc=(0,-.0012,0));slab(.040,.034,.0012,.004,bl,im_('혈당액정',im,.12,.9),.0004,(0,-.0112,.014));lat([(.0001,0),(.0075,0),(.0080,.0008),(.0075,.0022),(.0001,.0026)],bl,(0,-.0105,-.026),(PI/2,0,0),40)
        slab(.0062,.034,.0006,.001,pl('시험지',hx('f6f4ee'),.6,.1,0),loc=(0,0,-.058));slab(.0062,.007,.0008,.001,pl('피',hx('b5231f'),.25,.6,0),loc=(0,0,-.071))
    with grp((.056,.006,.0085),(-PI/2,0,-.18)): lat([(.0001,-.050),(.0070,-.049),(.0082,-.040),(.0082,.030),(.0070,.034),(.0070,.036),(.0062,.048),(.0030,.053),(.0001,.053)],bd);lat([(.00835,-.012),(.0088,-.010),(.0088,.012),(.00835,.014)],bl)
    lat([(.0001,0),(.0135,0),(.0142,.001),(.0142,.040),(.0155,.0405),(.0155,.050),(.0148,.0515),(.0001,.0515)],pl('시험지통',hx('3b4a55'),.4,.4,.3),(-.056,.022,0));q,d=canvas(600,300,'f3f1ea');text(d,300,150,'시험지',110,'3b4a55','ExtraBold');label(.0144,.026,.007,q,2.6,loc=(-.056,.022,0))
@obj('안마기(두드리는 방망이)',-24,14)
def massager():
    a=pl('안마몸',hx('ece8df'),.35,.4,.3,.05);b=pl('안마띠',hx('c9583f'),.42,.4,.3,.06);k=pl('안마고무',(.05,.052,.058),.7,0,.2)
    with grp((0,0,.060),(.10,1.25,.25)):
        t=np.linspace(0,1,40);rod(np.c_[0*t,.012*np.sin(t*PI),t*.27-.14],np.interp(t,[0,.04,.10,.45,.8,1],[.010,.019,.021,.0185,.021,.030]),a,32)
        sdf(lambda P:smin(ell(P,(0,0,.160),(.040,.040,.044)),ell(P,(0,-.012,.165),(.058,.036,.040)),.02),(-.07,-.06,.10),(.07,.06,.22),.0030,a)
        for s_ in (-1,1): lat([(.0001,.026),(.012,.025),(.021,.018),(.024,.008),(.024,0),(.0001,0)],k,(s_*.027,-.040,.168),(PI/2,0,0),40);torus(.0245,.003,b,(s_*.027,-.0415,.168))
        for z in (-.105,-.02): torus(.0205,.0022,b,(0,.004,z),(PI/2,0,0),48)
        slab(.018,.034,.006,.008,b,e=.002,loc=(0,-.0125,.030));[ball((0,-.0165,.060+.012*i),(.0022,.0014,.0022),pl('불',hx('63c26b'),.3,.5,0),n=12) for i in range(3)]
@obj('체온계(38.2도)',-10,16)
def thermometer(val='38.2'):
    im,d=canvas(700,260,'c9d6c3');x=seg7(d,90,40,180,val,'#1b2822');text(d,x+70,90,'℃',100,'1b2822');w=pl('체온계',hx('f3f2ee'),.35,.5,.2,.03);b=pl('체온계끝',hx('5a9fc4'),.42,.4,.2)
    with grp((0,0,.040),(-.35,-.42,0)):
        def f(P): x=P[:,0];h=np.interp(x,[-.066,-.03,.02,.034,.062],[.0100,.0110,.0088,.0045,.0030]);return smax(np.hypot(P[:,1]*1.35,P[:,2])-h,np.abs(x+.002)-.064,.004)*.8
        sdf(f,(-.072,-.014,-.014),(.068,.014,.014),.0011,w);slab(.034,.0128,.002,.002,b,im_('체온액정',im,.12,.9),.0006,(-.022,-.0076,0));slab(.010,.009,.003,.004,b,e=.001,loc=(-.052,-.0070,0));rod([(.058,0,0),(.066,0,0),(.073,0,0),(.0755,0,0)],[.0029,.0029,.0025,.0008],steel('센서'),20)
@obj('저울(체중계)',-14,40)
def scale():
    im,d=canvas(560,240,'c4d0bb');seg7(d,50,40,160,'68.4','#1a261f');text(d,480,170,'kg',72,'1a261f');gl=pl('저울판',hx('dfe5e4'),.16,.9,.35,.03);st=pl('발판무늬',hx('9fb0b2'),.5,.2,0);bk=pl('저울밑',(.05,.055,.06),.5,.2,.2)
    with grp((0,0,.022),(-PI/2,0,0)):
        slab(.300,.300,.014,.030,gl,e=.004);slab(.27,.27,.016,.02,bk,loc=(0,.010,0));slab(.090,.038,.0012,.006,bk,im_('저울액정',im,.12,.9),.0004,(0,-.0074,.110));disc=[(.0001,.0004),(.97,.0004),(1,0)]
        for s_ in (-1,1):
            for z,a,b in ((-.055,.030,.034),(.030,.034,.050)): lat(disc,st,(s_*.068,-.0070,z),(PI/2,0,0),48,sc=(a,b,1))
            for x,z,r in ((-.012,.092,.012),(.010,.092,.009),(.027,.084,.008)): lat(disc,st,(s_*(.066-x),-.0070,z),(PI/2,0,0),32,sc=(r,r*1.2,1))
@obj('병원 진료 의자',-28,12)
def clinic_chair():
    v=pl('비닐',hx('5f9f98'),.38,.3,.25,.08,sc=9,er=.006,lift=1.35);c=pl('크롬',(.62,.63,.64),.16,0,0,.05,1.);k=pl('바퀴',(.035,.037,.042),.5,.2,.2);pp=fabric('파이핑',hx('3f746f'),.3)
    slab(.48,.46,.085,.09,v,e=.036,loc=(0,0,.500),rot=(-PI/2,0,0));slab(.42,.40,.085,.10,v,e=.036,loc=(0,.245,.840),rot=(-.10,0,0));torus(1.,.0045,pp,(0,0,.500),(-PI/2,0,0),80,.236,.226,8,.55);torus(1.,.0045,pp,(0,.2435,.840),(-.10,0,0),80,.206,.196,8,.55)
    for s_ in (-1,1): rod(bez([(s_*.10,.05,.452),(s_*.10,.33,.44),(s_*.10,.315,.60),(s_*.10,.292,.80)],30),.0105,c);rod(bez([(s_*.20,.08,.46),(s_*.30,.08,.46),(s_*.292,.08,.55),(s_*.292,.08,.66)],20),.010,c);slab(.052,.27,.032,.022,v,e=.013,loc=(s_*.292,0,.675),rot=(-PI/2,0,0))
    rod([(0,0,.10),(0,0,.28),(0,0,.45)],.024,c,24);rod([(0,0,.16),(0,0,.30)],.034,k,24)
    for i in range(5):
        a=i*2*PI/5+.3;x,y=math.cos(a),math.sin(a);rod([(.02*x,.02*y,.115),(.15*x,.15*y,.095),(.27*x,.27*y,.072)],[.022,.018,.013],c);rod([(.27*x,.27*y,.075),(.27*x,.27*y,.045)],.007,c)
        for s_ in (-1,1): lat([(.0001,-.009),(.024,-.009),(.027,-.005),(.027,.005),(.024,.009),(.0001,.009)],k,(.27*x-y*s_*.013,.27*y+x*s_*.013,.027),(PI/2,0,a),28)
# ---------- 3) 집 안 물건
@obj('리모컨',-24,46)
def remote3():
    k=pl('리모컨몸',(.030,.031,.036),.42,.2,.35,.1);g=pl('고무단추',(.32,.33,.34),.7,0,.1);C=[pl('단추'+c,hx(c),.6,.1,.2) for c in ('cf3b2f','3d9a5b','e0b23a','3c74b8')]
    with grp((0,0,.011),(-PI/2,0,0)):
        slab(.050,.196,.020,.012,k,e=.006);lat([(.0001,0),(.0055,0),(.0055,.0016),(.0045,.0024),(.0001,.0024)],C[0],(-.014,-.0098,.084),(PI/2,0,0),28);slab(.013,.007,.0035,.003,g,e=.001,loc=(.013,-.0105,.084))
        for i in range(9): im,d=canvas(120,90,'9a9da0');text(d,60,46,str(i+1),70,'16181b','ExtraBold');slab(.0112,.0086,.0034,.0028,g,im_('단추%d'%i,im,.7),.0009,((i%3-1)*.0145,-.0108,.062-.0135*(i//3)))
        for s_ in (-1,1): im,d=canvas(120,320,'9a9da0');d.line([(35,70),(85,70)],fill='#16181b',width=12);d.line([(60,45),(60,95)],fill='#16181b',width=12);d.line([(35,250),(85,250)],fill='#16181b',width=12);slab(.0125,.034,.0040,.006,g,im_('소리%d'%s_,im,.7),.0012,(s_*.0145,-.0108,.0035))
        torus(.0135,.0042,g,(0,-.0098,-.033));lat([(.0001,0),(.0075,0),(.0075,.0020),(.0060,.0030),(.0001,.0030)],C[3],(0,-.0098,-.033),(PI/2,0,0),32);[slab(.0085,.0052,.0030,.0022,c,e=.0009,loc=((i-1.5)*.0112,-.0108,-.062)) for i,c in enumerate(C)];[slab(.0098,.0058,.0028,.0024,g,e=.0009,loc=((i%3-1)*.0140,-.0106,-.074-.0085*(i//3))) for i in range(6)]
@obj('돋보기',-10,8)
def magnifier():
    g=gold('돋보기테',(.60,.42,.17),.28);w=wood('손잡이나무',(.24,.080,.032),(.11,.032,.012),5,.28);r=np.linspace(.0001,.0435,12);y=.0045*(1-(r/.0435)**2)
    with grp((0,0,.110),(-.06,.55,0)):
        torus(.044,.0036,g,(0,0,.060));lat(np.r_[np.c_[r,-y],np.c_[r[::-1],y[::-1]]],lensmat('돋보기알',(.90,.96,.98),.07),(0,0,.060),(PI/2,0,0))
        lat([(.0001,-.012),(.0050,-.012),(.0066,-.004),(.0060,.004),(.0045,.010),(.0040,.014),(.0001,.014)],g);lat([(.0001,-.112),(.006,-.111),(.0092,-.104),(.0098,-.088),(.0078,-.055),(.0070,-.030),(.0062,-.012),(.0001,-.012)],w);lat([(.0072,-.028),(.0080,-.026),(.0080,-.022),(.0068,-.020)],g)
@obj('안경(돋보기 안경)',-24,14)
def glasses():
    f=pl('안경테',hx('5b2f1c'),.22,.9,.3,.2,sc=120);g=gold('안경쇠',(.60,.43,.18),.28)
    with grp((0,0,.022)):
        for s_ in (-1,1):
            torus(1.,.0021,f,(s_*.033,0,0),(0,0,s_*.06),72,.0255,.0200,12,.80);a=np.linspace(0,2*PI,64,endpoint=False);q=lambda v:np.sign(v)*np.abs(v)**.80;P=np.c_[q(np.cos(a))*.0252,0*a,q(np.sin(a))*.0197];o=add_mesh('알',np.r_[P,[[0,-.0012,0]]],[(i,(i+1)%64,64) for i in range(64)],lensmat('안경알%d'%s_,(.90,.95,1.),.08));o.location=(s_*.033,0,0);o.rotation_euler=(0,0,s_*.06)
            B(.006,.007,.007,(s_*.0605,.0035,.008),f,.0016);rod(bez([(s_*.0615,.006,.008),(s_*.066,.05,.0085),(s_*.066,.09,.008),(s_*.064,.112,.004)],30).tolist()+bez([(s_*.064,.113,.0038),(s_*.0635,.125,0),(s_*.062,.134,-.010),(s_*.061,.137,-.020)],14).tolist(),np.interp(np.linspace(0,1,44),[0,.65,.8,1],[.0016,.0016,.0021,.0026]),f);ball((s_*.0633,.0045,.008),.0013,g,n=10)
        rod(bez([(-.0085,0,.006),(-.004,-.001,.0105),(.004,-.001,.0105),(.0085,0,.006)],16),.0021,f)
@obj('손거울',-10,8)
def hand_mirror():
    m=pl('거울테',hx('b0705f'),.35,.5,.3,.10);g=gold('거울금',(.66,.46,.20),.3);mr=mat('거울면',(.86,.90,.93),.03,metal=1.);n=96;t=np.linspace(0,1,30)
    with grp((0,0,.128),(-.10,.18,0)):
        torus(1.,.0068,m,(0,0,.052),(0,0,0),n,.056,.066,14);lat([(.0001,.004),(.95,.004),(1,.002),(1,0)],m,(0,.001,.052),(-PI/2,0,0),n,sc=(.056,.066,1));lat([(.0001,0),(1.,0)],mr,(0,-.0012,.052),(PI/2,0,0),n,sc=(.0515,.0615,1));torus(1.,.0016,g,(0,-.0046,.052),(0,0,0),n,.0505,.0605)
        rod(np.c_[0*t,0*t,-.016-.104*t],np.interp(t,[0,.10,.30,.75,.92,1],[.011,.0075,.0072,.0105,.0095,.004]),m,24);ball((0,-.004,-.016),(.008,.006,.007),g)
        for k in range(5): b=PI/2+(k-2)*.24;ball((.058*math.cos(b),-.004,.052+.068*math.sin(b)),(.0052,.0040,.0052),g)
@obj('열쇠 꾸러미',-6,10)
def key():
    b=gold('열쇠쇠',(.62,.45,.20),.30);s_=steel('열쇠은',(.58,.59,.60),.28)
    def one(m,rot,y,seed):
        R=np.random.default_rng(seed)
        with grp((0,y,.118),(0,rot,0)):
            torus(.0090,.0026,m,(0,0,-.0150),(0,0,0),48,1.12,1.,10).scale=(1,.55,1);slab(.0062,.050,.0024,.0008,m,e=.0005,loc=(0,0,-.048))
            for k in range(6): h=R.uniform(.0018,.0052);slab(h,.0048,.0020,.0004,m,e=.0004,loc=(.0030+h/2,0,-.045-.0050*k))
    [torus(.0165,.0013,s_,(0,y,.128),(0,0,.12),72) for y in (0,.0024)];one(b,.28,-.002,1);one(s_,-.12,.003,4);im,d=canvas(300,460,'d9a441');flower(d,150,200,86,'f6ead0','b9502f');text(d,150,370,'우리 집',76,'5a2f16','ExtraBold')
    with grp((0,.006,.112),(0,-.62,0)): slab(.026,.040,.0035,.006,pl('가죽',hx('a9682c'),.6,.1,.4),im_('열쇠고리',im,.55,.2),.0012,(0,0,-.024))
def _lock():
    """도어락 몸(가운데 원점, 앞 -y)"""
    st=pl('도어락몸',(.20,.205,.215),.30,0,.35,.08,.8);im,d=canvas(420,620,'0d0f13')
    for i,c in enumerate('123456789*0#'): text(d,90+120*(i%3),110+130*(i//3),c,84,'dfe9f2','SemiBold')
    slab(.068,.190,.026,.014,st,e=.005);slab(.058,.110,.003,.008,st,im_('숫자판',im,.10,1.,.02),.001,(0,-.0138,.026));slab(.058,.056,.004,.010,st,e=.0015,loc=(0,-.0140,-.062));lat([(.0001,0),(.006,0),(.006,.001),(.0001,.0014)],mat('파란불',hx('58b7e8'),.3,emit=1.5),(0,-.0158,-.044),(PI/2,0,0),24);return st
@obj('도어락',-18,6)
def doorlock():
    cr=pl('도어락손잡이',(.60,.60,.61),.24,0,0,.06,1.)
    with grp((0,0,.150)):
        slab(.200,.300,.030,.010,pl('문판',hx('5f6a6d'),.5,.2,.2,.08,sc=14),e=.004,loc=(0,.032,0))
        with grp((0,.004,.035)): st=_lock()
        slab(.052,.052,.012,.026,st,e=.004,loc=(0,.012,-.095));rod(bez([(0,.010,-.095),(0,-.034,-.095),(.004,-.046,-.095),(.020,-.046,-.095)],16).tolist()+[(.05,-.046,-.096),(.085,-.044,-.098)],.0095,cr,20);ball((.085,-.044,-.098),.0095,cr)
@obj('아파트 현관문',-24,4)
def front_door(num='702'):
    fr=pl('문틀',hx('8b7a63'),.45,.2,.35,.10,sc=8,er=.004);dm=pl('철문',hx('4f6a66'),.42,.25,.30,.10,sc=6,er=.005);cr=pl('문고리',(.60,.60,.61),.24,0,0,.06,1.);w,h=.90,2.05
    for s_ in (-1,1): B(.075,.14,h+.07,(s_*(w/2+.0375),0,(h+.07)/2),fr,.008)
    B(w+.15,.14,.075,(0,0,h+.075/2),fr,.008);B(w+.15,.15,.030,(0,-.01,.015),steel('문턱'),.006)
    with grp((0,-.018,.030)):
        slab(w-.008,h-.036,.045,.004,dm,e=.003,loc=(0,0,(h-.036)/2))
        for z,hh in ((1.50,.72),(.62,.80)): slab(.62,hh,.012,.012,dm,e=.006,loc=(0,-.024,z));slab(.55,hh-.07,.010,.010,dm,e=.005,loc=(0,-.031,z))
        with grp((.355,-.036,1.08)): st=_lock()
        rod(np.r_[bez([(.355,-.03,.925),(.355,-.075,.925),(.350,-.085,.925),(.330,-.085,.925)],14),[[.26,-.083,.922]]],.0105,cr,18);lat([(.0001,.012),(.026,.011),(.028,0)],st,(.355,-.022,.925),(PI/2,0,0));lat([(.0001,.004),(.008,.006),(.012,.005),(.013,0)],cr,(0,-.036,1.62),(PI/2,0,0));im,d=canvas(400,180,'e8dfc9');text(d,200,92,num,130,'3a342b','ExtraBold');slab(.13,.058,.005,.008,cr,im_('호수판',im,.4,.4),.0015,(0,-.038,1.78));slab(.30,.05,.008,.01,cr,e=.002,loc=(0,-.037,.36))
        for z in (.25,1.0,1.8): rod([(-.455,-.026,z-.05),(-.455,-.026,z+.05)],.010,cr)
@obj('냉장고',-26,6)
def fridge():
    bd=pl('냉장고',hx('e6e2d6'),.30,.5,.25,.05,sc=5,er=.006);gk=pl('고무패킹',(.10,.10,.10),.7,0,0);cr=pl('냉장고손잡이',(.58,.58,.57),.28,0,0,.06,1.);B(.70,.62,1.70,(0,.05,.89),bd,.022);B(.66,.60,.05,(0,.05,.030),gk,.008);B(.685,.02,1.66,(0,-.262,.89),gk,.004)
    for z,h in ((1.405,.62),(.575,1.02)): slab(.70,h,.062,.026,bd,e=.020,loc=(0,-.300,z))
    for z,h in ((1.24,.22),(.93,.24)): rod(np.r_[bez([(-.29,-.325,z-h/2),(-.29,-.372,z-h/2),(-.29,-.372,z-h/2+.01),(-.29,-.372,z-h/2+.04)],12),bez([(-.29,-.372,z+h/2-.04),(-.29,-.372,z+h/2-.01),(-.29,-.372,z+h/2),(-.29,-.325,z+h/2)],12)],.0095,cr)
    kid,d=canvas(700,520,'fdfaf0');d.ellipse([560,40,650,130],fill='#f2a33a');d.polygon([(60,300),(200,180),(340,300)],fill='#d2553f');d.rectangle([90,300,310,460],fill='#f3cf7a');d.rectangle([170,360,230,460],fill='#8a5a34')
    for x,c in ((430,'4a7fb5'),(530,'cf5f7c'),(610,'5fa35f')): d.ellipse([x-34,250,x+34,318],fill='#f3c9a4');d.rounded_rectangle([x-32,320,x+32,430],18,fill='#'+c);[d.ellipse([x+q-5,276,x+q+5,288],fill='#3a2a20') for q in (-13,13)];d.arc([x-14,284,x+14,306],20,160,fill='#b5463a',width=5)
    d.line([(20,462),(680,462)],fill='#6aa357',width=14);memo,q=canvas(400,400,'f6e27a');[text(q,200,60+92*i,s,60,'3a3426','SemiBold') for i,s in enumerate(('두부','대파','약 먹기','전화하기'))]
    curl=lambda w,h,c:lambda U,V:np.c_[(U-.5)*w,-c*(1-V)**2.5,(V-.5)*h];grid(curl(.24,.178,.016),im_('아이그림',kid,.8,0,.05,.3),30,30,.0004,(.06,-.3335,1.46),(0,.05,0));grid(curl(.13,.13,.018),im_('메모',memo,.85,0,.05,.3),20,20,.0004,(.17,-.3335,.94),(0,-.06,0))
    for (x,z),c in zip(((.03,1.545),(.10,1.542),(.17,.998),(-.13,1.30),(.24,1.22)),('cf3b2f','3d8f5b','3c74b8','e0a13a','d9707f')): lat([(.0001,.009),(.010,.0085),(.015,.005),(.016,0)],pl('자석'+c,hx(c),.3,.7,.2),(x,-.3335,z),(PI/2,0,0),32)
@obj('문 열린 냉장고 속 안경',-16,10,.15)
def fridge_open():
    bd=pl('냉장고',hx('e6e2d6'),.30,.5,.25,.05,sc=5,er=.006);wh=pl('냉장고속',hx('eef3f5'),.35,.4,0,.03);gk=pl('고무패킹',(.10,.10,.10),.7,0,0);sh=pl('선반',hx('b9d6e0'),.12,.8,0,.03);lamp=im_('속등',Image.new('RGB',(32,32),'#fff6dc'),emit=6.)
    W,H,D=.74,.98,.52
    for w,d,h,l in ((.04,D,H,(-W/2+.02,0,H/2)),(.04,D,H,(W/2-.02,0,H/2)),(W-.012,D-.012,.05,(0,0,.031)),(W-.012,D-.012,.05,(0,0,H-.031)),(W-.012,.03,H-.012,(0,D/2-.021,H/2))): B(w,d,h,l,bd,.008)
    B(W-.09,.006,H-.11,(0,D/2-.036,H/2),wh,.002);B(.26,.10,.012,(0,-.05,H-.058),lamp,.003)
    for z in (.33,.64): B(W-.085,D-.09,.014,(0,-.005,z),sh,.004)
    # 문(오른쪽 경첩, 활짝)
    with grp((W/2,-D/2-.005,0),(0,0,math.radians(-112)*-1)):
        B(W,.055,H,(-W/2,-.03,H/2),bd,.02);B(W-.07,.02,H-.08,(-W/2,.006,H/2),wh,.006)
        for z in (.12,.52):
            B(W-.12,.11,.015,(-W/2,.065,z),sh,.004);B(W-.12,.010,.09,(-W/2,.118,z+.045),sh,.004)
        for x,c,h in ((-.18,'4f8f4e',.27),(-.32,'c8493a',.23),(-.46,'e0b04a',.25),(-.58,'7a4a2a',.21)):
            lat([(.0001,0),(.038,0),(.040,.012),(.040,h*.62),(.017,h*.80),(.016,h*.93),(.0001,h*.93)],pl('병'+c,hx(c),.18,.8,0,.03),(x,.063,.128));lat([(.0001,0),(.019,0),(.019,.026),(.0001,.026)],pl('뚜껑',hx('f3efe4'),.4),(x,.063,.128+h*.92))
    # 반찬 통·김치 통·두부·달걀
    def tub(x,y,z,w,d,h,c,l): B(w,d,h,(x,y,z+h/2),pl('통'+c,hx(c),.25,.6,0,.05),.012);B(w+.012,d+.012,.020,(x,y,z+h+.008),pl('통뚜껑'+l,hx(l),.35,.4,0,.03),.006)
    tub(-.17,.02,.05,.27,.26,.20,'c23a22','f4f1ea');tub(.17,.02,.05,.24,.26,.13,'e9d9a8','3f8f86');tub(.17,.03,.20,.20,.22,.09,'7fae5a','3f8f86')
    tub(-.20,.09,.647,.20,.18,.12,'e08a3c','f4f1ea');tub(.17,.09,.647,.26,.18,.10,'8fb8c9','4a78a5')
    eg=pl('달걀',hx('e3b58f'),.5,.1,0,.05)
    for i in range(4): ball((.06+.072*i,-.10,.647+.040),(.030,.030,.039),eg)
    # 안경: 가운데 선반 앞, 잘 보이게 크게
    with grp((-.01,-.13,.345),(math.radians(8),0,math.radians(-10)),3.6): glasses()
def quilt_im(N=900,bg=(.62,.44,.40)):
    im=np.ones((N,N,3))*np.array(bg);n=5
    for i in range(-1,n+1):
        for j in range(-1,n+1): (_peony(im,(i+.5)*N/n,(j+.5)*N/n,.42*N/n,i*31+j+99,((.42,.015,.07),(.60,.07,.14),(.76,.26,.28))) if (i+j)%2==0 else _peony(im,(i+.5)*N/n,(j+.5)*N/n,.20*N/n,i*17+j+99,((.55,.20,.05),(.72,.40,.12),(.82,.62,.30))))
    return im
@obj('개어 놓은 이불과 베개',-22,16)
def bedding():
    q=im_('이불천',quilt_im(),.9,0,.10,.3);ln=fabric('이불안',hx('c9b48c'),.4,300,.3)
    def fold(z0,w,d,th,m,seed):
        """세 겹으로 접은 이불: 둥근 배와 겹 사이 골"""
        def f(P):
            x,y,z=P[:,0],P[:,1]+.010*noise(P*7,1.,seed),P[:,2]-z0+.010*noise(P*5,1.,seed+3);o=None
            for k in range(3): r=th*.56;dx=np.maximum(np.abs(x)-(w/2-r-.008*((k*7+seed)%3)),0);dy=np.maximum(np.abs(y)-(d/2-r-.006*((k*5+seed)%3)),0);e=np.sqrt(dx**2+dy**2+(z-th*(k+.5))**2)-r;o=e if o is None else smin(o,e,.008)
            return o
        v,t=mesh_sdf(f,(-w/2-.03,-d/2-.03,z0-.03),(w/2+.03,d/2+.03,z0+th*3+.05),.011);o=add_mesh('fold',v,t,m);setuv(o,np.c_[v[:,0]*1.5+.5,(v[:,1]-v[:,2])*1.5+.5])
    fold(0,.80,.56,.062,ln,1);fold(.182,.77,.54,.072,q,4);pc=fabric('베갯잇',hx('eee6d3'),.4,500,.35);ec=fabric('베개끝',hx('b43a3a'),.4,500)
    pf=lambda P,x0,x1,o:smax(smax(np.linalg.norm(np.maximum(np.abs(P-np.array([0,0,.482]))-np.array([.17,.060,.012]),0),axis=1)-.062-o-.006*noise(P*9,1.,2),P[:,0]-x1,.006),x0-P[:,0],.006)
    with grp((0,0,0),(0,0,.06)): sdf(lambda P:pf(P,-.185,.185,0),(-.24,-.14,.39),(.24,.14,.57),.007,pc);[sdf(lambda P:pf(P,*((-.30,-.178) if q<0 else (.178,.30)),.0025),(-.25,-.14,.39),(.25,.14,.57),.007,ec) for q in (-1,1)]
@obj('남자 구두 한 켤레(낯선 구두)',-36,20)
def dress_shoes(col='2a1810'):
    a=pl('구두가죽',hx(col),.20,.8,.35,.16,sc=28,er=.004,lift=2.4);s_=pl('구두창',(.035,.026,.020),.6,.1,.3,.15,sc=60);inn=pl('구두안',hx('b08a5e'),.75,0,.2,.12,sc=40);lc=fabric('구두끈',(.025,.018,.014),.2,1200)
    def flat(P,o=0.): y=np.clip(P[:,1],-.100,.103);r=crv(y,[-.100,-.055,.02,.06,.103],[.030,.0455,.0360,.0325,.0310])+o;return np.hypot(P[:,0]-.007*np.sin((y+.1)*14),P[:,1]-y)-r
    top=lambda y:crv(y,[-.135,-.110,-.070,-.030,.0,.035,.09,.14],[.030,.046,.058,.076,.090,.074,.072,.084])
    def shell(P): return smax(smax(flat(P,-np.clip((P[:,2]-.045)*.16,-.006,.02)),P[:,2]-top(P[:,1]),.014),-(P[:,2]-.016),.004)
    hole=lambda P:smax(smax(flat(P,-.0075),-(P[:,1]+.006),.008),-(P[:,2]-.034),.004)
    def one():
        sdf(lambda P:smax(shell(P)+.0008*noise(P*50,1.,3),-hole(P),.005),(-.060,-.140,.010),(.060,.145,.105),.0022,a);sdf(lambda P:smax(smax(flat(P,-.009),-(P[:,1]+.02),.003),np.abs(P[:,2]-.0345)-.0022,.002),(-.055,-.135,.028),(.055,.14,.042),.0025,inn)
        sdf(lambda P:smax(flat(P,.0045),np.abs(P[:,2]-.0135)-.0045,.002),(-.065,-.145,.004),(.065,.15,.022),.0028,s_);sdf(lambda P:smax(smax(flat(P,.002),-(P[:,1]-.050),.003),np.abs(P[:,2]-.0055)-.0055,.002),(-.055,.04,-.003),(.055,.15,.014),.0028,s_)
        for i in range(4):
            y=-.052+.013*i;z=float(top(np.array(y)))+.0006;w=.0085+.001*i;rod(bez([(-w,y,z-.0012),(-w*.4,y,z+.0022),(w*.4,y+.002,z+.0022),(w,y+.003,z-.0008)],10),.0016,lc,8)
        for q in (-1,1): rod(bez([(0,-.012,.0885),(q*.012,-.024,.096),(q*.030,-.020,.090),(q*.020,-.010,.086)],14).tolist()+bez([(q*.02,-.010,.086),(q*.01,-.008,.087),(q*.004,-.010,.088),(0,-.012,.0885)],8).tolist(),.0015,lc,8);rod(bez([(0,-.012,.088),(q*.014,-.030,.084),(q*.026,-.036,.072),(q*.030,-.040,.062)],12),.0015,lc,8)
    for sg,r in ((-1,.06),(1,-.10)):
        with grp((sg*.055,.012 if sg>0 else 0,0),(0,0,r)): one()
@obj('졸업 앨범(한 자리만 비었다)',-12,34)
def album():
    im,d=canvas(1700,1150,'efe7d3');R=np.random.default_rng(6);d.rectangle([838,0,862,1150],fill='#d8cbb0')
    for i in range(16):
        x,y=70+(i%4)*190+(860 if i>7 else 0)-(0 if i<8 else 0),150+((i//4)%2)*480;x=70+(i%4)*190+(0 if i<8 else 830)
        d.rectangle([x-8,y-8,x+168,y+238],fill='#fbf7ec');d.rectangle([x,y,x+160,y+230],fill='#9b9384' if i!=10 else '#d6cdb9')
        if i==10: text(d,x+80,y+115,'?',150,'b23a30','Black')
        else: s_=['#e6cdb0','#d9bd9d','#ecd8bd'][int(R.integers(3))];d.pieslice([x+8,y+150,x+152,y+330],180,360,fill='#2b2f3c');d.rectangle([x,y+230,x+160,y+240],fill='#fbf7ec');d.ellipse([x+42,y+48,x+118,y+148],fill=s_);d.pieslice([x+36,y+34,x+124,y+140],180,360,fill='#231d1a');[d.ellipse([x+q,y+94,x+q+9,y+105],fill='#231d1a') for q in (60,91)];d.arc([x+64,y+104,x+96,y+130],20,160,fill='#a5563f',width=4);d.polygon([(x+62,y+152),(x+98,y+152),(x+80,y+178)],fill='#f2eee4')
        d.rounded_rectangle([x+30,y+258,x+130,y+274],8,fill='#8d8168')
    text(d,410,72,'3학년 2반',64,'3b3226','ExtraBold');text(d,1270,72,'우리들의 얼굴',64,'3b3226','ExtraBold');c=pl('앨범표지',hx('7c2230'),.6,.1,.4,.15,sc=24);pe=pl('앨범옆',hx('e8dcc0'),.9,0,0,.2,sc=500)
    U0=lambda U:np.abs(U-.5)*2;B(.51,.345,.006,(0,0,.003),c,.002)
    for s_ in (-1,1): B(.238,.328,.016,(s_*.125,0,.013),pe,.003)
    grid(lambda U,V:np.c_[(U-.5)*.492,(V-.5)*.332,.0225+.010*np.exp(-((U0(U)-.10)/.10)**2)-.012*np.exp(-(U0(U)/.03)**2)+.0015*np.sin(U*9+V*3)],im_('앨범면',im,.55,.15,.05),90,16,.0006)
@obj('축의금 상자',-20,16)
def gift_box():
    im,d=canvas(1000,760,'f4ead8');d.rectangle([30,30,970,730],outline='#c79a55',width=9);text(d,500,330,'축의금',230,'8d2430','Black');flower(d,300,560,60,'d9737a');flower(d,500,580,72,'c94f58');flower(d,700,560,60,'e59a8e')
    b=pl('축의함',hx('a8323c'),.45,.3,.35,.08,sc=12,er=.003);g=gold('축의금띠');B(.34,.24,.26,(0,0,.13),b,.008);B(.36,.26,.045,(0,0,.275),b,.008);slab(.27,.18,.003,.004,g,im_('축의금판',im,.6,.1),.001,(0,-.1215,.125));B(.362,.262,.006,(0,0,.250),g,.002);B(.19,.022,.004,(0,-.02,.2985),pl('투입구',(.02,.01,.01),.8,0,0),.001);m=solid('흰봉투','f7f3ea');bk=solid('흰봉투뒤','efe9da')
    for x,y,r,s_ in ((-.02,-.02,.12,1),(.03,-.018,-.10,2)): pouch(.095,.15,.006,m,bk,s_,loc=(x,y,.345),rot=(-.10,r,0))
    for i,(x,y,r) in enumerate(((-.20,-.17,.5),(.19,-.19,-.35),(.02,-.20,.1))): pouch(.095,.19,.007,m,bk,i+4,loc=(x,y,.006+.004*i),rot=(-PI/2,0,r))
@obj('판사봉',-22,18)
def gavel():
    w=wood('봉나무',(.30,.115,.042),(.15,.045,.016),4,.28);g=gold('봉띠');lat([(.0001,0),(.062,0),(.066,.004),(.066,.012),(.060,.017),(.056,.024),(.0001,.026)],w)
    with grp((0,0,.058),(0,-.12,.25)):
        lat([(.0001,-.056),(.026,-.056),(.031,-.050),(.031,-.040),(.027,-.034),(.027,.034),(.031,.040),(.031,.050),(.026,.056),(.0001,.056)],w,rot=(PI/2,0,0));[lat([(.0272,z-.005),(.0285,z-.004),(.0285,z+.004),(.0272,z+.005)],g,rot=(PI/2,0,0)) for z in (-.018,.018)]
        t=np.linspace(0,1,40);rod(np.c_[.024+.235*t,0*t,0*t],np.interp(t,[0,.06,.12,.45,.8,.94,1],[.008,.010,.0075,.0105,.0095,.013,.006]),w,24)
@obj('현금 인출기(거래할 수 없습니다)',-18,8)
def atm(msg='거래할 수|없습니다'):
    b=pl('인출기몸',hx('d5dad9'),.45,.2,.3,.05,sc=6,er=.005);n=pl('인출기남색',hx('27486b'),.4,.3,.3,.08,sc=6,er=.005);k=pl('인출기검정',(.03,.032,.036),.4,.3,.2);im,d=canvas(1000,760,'17406b');d.rectangle([0,0,1000,120],fill='#0f2d4d');text(d,500,62,'안내',70,'dfe9f4');d.polygon([(500,170),(585,310),(415,310)],fill='#f0b13a');text(d,500,262,'!',90,'17406b','Black');[text(d,500,430+145*i,s,130,'ffffff','ExtraBold') for i,s in enumerate(msg.split('|'))]
    hd,q=canvas(1200,240,'27486b');text(q,600,120,'현금 인출기',130,'ffffff','ExtraBold');B(.62,.55,.92,(0,.03,.46),b,.014);B(.62,.42,.72,(0,.10,1.26),b,.014);slab(.62,.15,.10,.012,n,im_('인출기머리',hd,.4,.3,emit=.8),.004,(0,-.13,1.55))
    with grp((0,-.135,1.22),(-.18,0,0)): slab(.46,.37,.05,.010,k,e=.004);slab(.40,.305,.004,.004,k,im_('인출기화면',im,.12,.9,emit=1.1),.001,(0,-.026,0))
    with grp((0,-.225,.965),(-1.05,0,0)):
        slab(.60,.24,.03,.010,n,e=.004)
        for i in range(12): im,d=canvas(140,110,'c9cdd0');text(d,70,56,'123456789*0#'[i],84,'1c2024','ExtraBold');slab(.034,.027,.008,.004,k,im_('키%d'%i,im,.5,.2),.0015,(-.17+.042*(i%3),-.018,.066-.036*(i//4 if 0 else i//3)))
        slab(.12,.018,.006,.004,k,loc=(.12,-.017,.06));slab(.14,.008,.004,.002,mat('초록불',hx('63d08a'),.4,emit=1.2),loc=(.12,-.017,.035));slab(.20,.030,.008,.004,k,loc=(.12,-.017,-.045))
    B(.64,.02,.05,(0,-.25,.05),n,.004)
@obj('나무로 깎은 얼굴(코만 금빛)',-24,6)
def wood_face():
    """관상 편 흉상: 앞은 -y. 둥글고 순한 얼굴, 웃는 눈과 입, 복스러운 코만 금빛"""
    w=_zw(3.);g=gold('금코',(.80,.52,.16),.22)
    def arc(P,x,z,w_,h,t):                                          # 앞면에 파는 활 모양 홈(웃는 눈·입)
        u=(P[:,0]-x)/w_;return np.maximum(np.maximum(np.abs(P[:,2]-(z+h*(1-u**2)))-t*np.clip(1.15-np.abs(u),.25,1),np.abs(u)*w_-w_),P[:,1]+.02)
    def f(P):
        d=ell(P,(0,.02,.262),(.108,.112,.118));d=smin(d,ell(P,(0,-.010,.212),(.092,.090,.078)),.05);d=smin(d,smax(np.hypot(P[:,0],P[:,1]-.02)-.060,np.abs(P[:,2]-.11)-.05,.02),.03);d=smin(d,ell(P,(0,.02,.045),(.135,.080,.050)),.05)
        for s_ in (-1,1):
            d=smin(d,ell(P,(s_*.052,-.075,.222),(.030,.022,.026)),.024);d=smin(d,ell(P,(s_*.040,-.090,.312),(.024,.008,.0062),(0,s_*.16,0)),.010)
            e=smax(ell(P,(s_*.112,.022,.246),(.014,.026,.044),(0,s_*.10,s_*.35)),-ell(P,(s_*.123,.010,.250),(.009,.012,.024)),.006);d=smin(d,e,.008);d=smin(d,ell(P,(s_*.112,.014,.205),(.012,.013,.017)),.008)
        for s_ in (-1,1): d=smax(d,-arc(P,s_*.041,.272,.024,.010,.0026),.003)
        return smax(smax(d,-arc(P,0,.176,.036,-.014,.0028),.003),-P[:,2]+.004,.004)
    sdf(f,(-.19,-.13,-.002),(.19,.15,.40),.0028,w)
    def nose(P):
        d=ell(P,(0,-.098,.246),(.0140,.016,.030),(-.22,0,0));d=smin(d,ell(P,(0,-.110,.222),(.0190,.0180,.0165)),.010)
        for s_ in (-1,1): d=smin(d,ell(P,(s_*.0205,-.099,.219),(.0125,.0145,.0115)),.006)
        return d
    sdf(nose,(-.045,-.145,.19),(.045,-.06,.30),.0016,g)
@obj('손톱깎이와 손톱',-20,26)
def nail_clipper():
    s_=steel('손톱깎이쇠',(.62,.62,.61),.20)
    with grp((0,0,.004),(0,0,.3)):
        slab(.075,.013,.0022,.003,s_,e=.0008,loc=(0,0,.0012),rot=(-PI/2,0,0));slab(.075,.013,.0022,.003,s_,e=.0008,loc=(0,0,.0095),rot=(-PI/2,.13,0));ball((.036,0,.0055),(.005,.0066,.0065),s_);rod([(.027,0,0),(.027,0,.022)],.0022,s_);rod(bez([(.030,0,.020),(.0,0,.026),(-.020,0,.030),(-.040,0,.036)],24),.0001,s_);grid(lambda U,V:np.c_[.030-.072*U,(V-.5)*.011*(1-.15*U),.0195+.018*U-.004*np.sin(U*PI)],s_,30,6,.0018)
    m=pl('손톱',hx('f0dcc6'),.35,.5,0,.05,sc=200)
    for i in range(7): x,y,r=((-.045,-.030,.2),(-.028,-.043,1.4),(-.006,-.038,2.5),(.022,-.035,.7),(.040,-.028,3.),(.008,-.052,1.9),(-.052,-.012,2.2))[i];t=np.linspace(-1.1,1.1,14);rod(np.c_[.0062*np.sin(t),.0062*np.cos(t)-.0045,.001+0*t],.0013*np.cos(t*1.25)**.6+.0002,m,8,(x,y,.0006),(0,0,r))
# ---------- 4) 등산·먹을 것
@obj('등산 배낭',-24,10)
def backpack():
    a=pl('배낭천',hx('b5472d'),.78,0,.35,.14,sc=22,er=.006,sheen=.3,lift=1.4);g=G(a);g.bump(g.noise(g.n('TexCoord',3),520,1),.35,.002);b=pl('배낭검정',hx('34383d'),.8,0,.3,.12,sc=30,sheen=.3);z_=steel('지퍼',(.45,.45,.44),.35);bu=pl('버클',(.02,.021,.024),.45,.3,.2);n1=lambda P:.006*noise(P*np.array([9,9,7]),1.,4)+.003*noise(P*22,1.,7);rb=lambda P,c,h,r:np.linalg.norm(np.maximum(np.abs(P-np.array(c))-np.array(h),0),axis=1)-r
    sdf(lambda P:smin(ell(P,(0,.02,.235),(.165,.115,.245)),smax(rb(P,(0,.02,.21),(.09,.045,.13),.060),P[:,2]-.42,.04),.05)+n1(P),(-.20,-.13,-.02),(.20,.18,.52),.0075,a);sdf(lambda P:rb(P,(0,-.095,.150),(.075,.010,.060),.036)+n1(P),(-.14,-.16,.03),(.14,-.03,.28),.006,a)
    for s_ in (-1,1): sdf(lambda P:rb(P,(s_*.158,.02,.120),(.004,.035,.055),.030)+n1(P)*.6,(s_*.158-.05,-.06,.02),(s_*.158+.05,.10,.22),.006,b)
    t=np.linspace(0,PI,40);rod(np.c_[.100*np.cos(t),-.137+0*t,.165+.070*np.sin(t)],.0036,b);rod(np.c_[.100*np.cos(t),-.1395+0*t,.165+.070*np.sin(t)],.0017,z_);sdf(lambda P:smax(ell(P,(0,.005,.400),(.158,.128,.085))+n1(P),-(P[:,2]-.385),.02),(-.18,-.15,.36),(.18,.16,.51),.0065,b)
    for x in (-.055,.055): slab(.018,.13,.0035,.002,b,e=.001,loc=(x,-.140,.330),rot=(-.16,0,0));slab(.030,.026,.010,.005,bu,e=.003,loc=(x,-.150,.300),rot=(-.10,0,0))
    rod(bez([(-.035,.09,.470),(-.035,.10,.545),(.035,.10,.545),(.035,.09,.470)],24),.0085,b);a_=np.linspace(0,9*2*PI,400);r_=.012+.0045*a_/(2*PI);T=np.linspace(0,1,400);grid(lambda U,V:np.c_[(V-.5)*.36,np.interp(U,T,r_*np.cos(a_))+.005,np.interp(U,T,r_*np.sin(a_))],pl('돗자리',hx('5b7f6a'),.75,0,0,.1,sc=60),420,6,.0022,(0,0,.522))
    for x in (-.09,.09): torus(.056,.004,b,(x,.005,.522),(0,0,PI/2),40)
@obj('등산 지팡이 한 쌍',-4,6)
def trekking_poles():
    c=pl('스틱위',hx('b8432f'),.25,.6,.3,.06,.3);s_=steel('스틱아래',(.55,.56,.58),.25);k=pl('스틱손잡이',(.05,.05,.055),.75,0,.2,.1);co=pl('코르크',hx('a7794c'),.85,0,.2,.3,sc=160);st=fabric('손목끈',(.06,.065,.07),.3,900);z=np.linspace(0,1,30)
    for sg in (-1,1):
        with grp((sg*.17,sg*.018,.022),(0,-sg*.31,0)):
            rod([(0,0,0),(0,0,.25),(0,0,.50)],.0065,s_,18);rod([(0,0,.46),(0,0,.7),(0,0,1.02)],.0085,c,20);rod([(0,0,.43),(0,0,.45),(0,0,.47)],.0110,k,20);rod([(0,0,.62),(0,0,.64),(0,0,.665)],.0091,pl('띠',hx('f0e6d0'),.4,.4,0),20);rod([(0,0,-.022),(0,0,-.008),(0,0,.004)],[.0018,.0040,.0065],s_,14);lat([(.006,.055),(.030,.050),(.033,.052),(.031,.056),(.006,.062)],k)
            rod(np.c_[0*z,-.002*np.sin(z*PI*4),.99+.15*z],np.interp(z,[0,.05,.3,.5,.7,.88,1],[.012,.0145,.0135,.0155,.0140,.0170,.012]),co,24);ball((0,-.003,1.145),(.0175,.022,.014),k);rod(bez([(0,.008,1.135),(sg*.035,.03,1.10),(sg*.075,.01,.90),(sg*.035,0,.93)],24).tolist()+bez([(sg*.035,0,.93),(sg*.01,0,.96),(sg*.012,.012,1.08),(0,.010,1.130)],24).tolist(),.0030,st,8)
@obj('나무 지팡이',-10,6)
def cane():
    w=wood('지팡이나무',(.34,.150,.055),(.17,.062,.022),3,.32);k=pl('지팡이고무',(.03,.03,.032),.8,0,.2)
    with grp((0,0,0),(0,.13,0)): P=np.r_[[[0,0,z] for z in np.linspace(.03,.74,30)],bez([(0,0,.76),(0,0,.89),(-.13,0,.89),(-.125,0,.775)],40)];rod(P,np.interp(np.arange(70),[0,28,45,69],[.0095,.0130,.0145,.0135])*(1+.05*np.sin(np.arange(70)*1.3)),w,24);ball((-.125,0,.775),.0135,w);lat([(.0001,0),(.015,0),(.016,.004),(.0125,.035),(.0100,.045)],k);lat([(.0142,.735),(.0148,.737),(.0148,.752),(.0142,.754)],gold('지팡이띠'))
@obj('등산화 한 켤레',-38,18)
def hiking_boots():
    a=pl('등산화가죽',hx('8a5a35'),.70,.05,.40,.16,sc=34,er=.004,lift=1.45);g=G(a);g.bump(g.noise(g.n('TexCoord',3),260,3),.35,.0016);b=pl('등산화천',hx('4b5a48'),.85,0,.2,.12,sc=60,sheen=.3);s_=pl('밑창',(.045,.043,.042),.85,0,.35,.2,sc=80);mid=pl('중창',hx('c9b999'),.75,0,.2,.12,sc=60);lc=fabric('신발끈',hx('d8a23c'),.3,1200);br=gold('끈고리',(.55,.40,.18),.35)
    def flat(P,o=0.): y=np.clip(P[:,1],-.103,.100);r=np.interp(y,[-.103,-.06,.02,.06,.100],[.040,.0495,.0405,.0375,.0365]);return np.hypot(P[:,0]-.006*np.sin((y+.1)*14),P[:,1]-y)-r-o
    top=lambda y:np.interp(y,[-.145,-.125,-.085,-.045,-.010,.02,.14],[.040,.064,.080,.098,.128,.20,.20])
    up=lambda P,o=0.:smax(smin(smax(flat(P,o-.004-np.clip((P[:,2]-.045)*.18,0,.030)),P[:,2]-top(P[:,1])-o,.030),smax(np.hypot(P[:,0]/.90,(P[:,1]-.055)*.92)-.047-o,P[:,2]-.166-o,.006),.034),-(P[:,2]-.024),.004)
    rim=lambda P:np.hypot(P[:,0]/.86,(P[:,1]-.055)*.94)-.036
    tread=lambda P:smax(smax(flat(P,.0085),P[:,2]-.019,.003),np.maximum(-P[:,2],np.minimum(.009-P[:,2],np.abs((P[:,1]+.2)%.024-.012)-.0085)),.0015)
    def one():
        sdf(lambda P:smax(up(P)+.0014*noise(P*60,1.,3),-smax(rim(P),-(P[:,2]-.095),.01),.006),(-.075,-.155,.015),(.075,.150,.195),.0040,a);sdf(lambda P:smax(smax(flat(P,.0065),P[:,2]-.034,.004),-P[:,2]+.016,.003),(-.075,-.16,.010),(.075,.155,.040),.0040,mid);sdf(tread,(-.076,-.162,-.003),(.076,.157,.024),.0030,s_)
        torus(1.,.0105,b,(0,.055,.172),(PI/2,0,0),48,.0405,.0480,12);sdf(lambda P:smax(smax(ell(P,(0,-.004,.150),(.026,.014,.062),(.42,0,0)),-(P[:,2]-.10),.01),P[:,2]-.205,.01),(-.04,-.05,.08),(.04,.05,.215),.0035,b);sdf(lambda P:smax(smax(up(P,.0022),P[:,1]+.092,.003),P[:,2]-.066,.003),(-.075,-.16,.015),(.075,-.08,.09),.0035,s_);Y=[(-.066,.091),(-.050,.100),(-.034,.111),(-.018,.126),(-.004,.147),(.004,.166)]
        for i,(y,z) in enumerate(Y):
            w=.021+.0012*i
            if i<5: y2,z2=Y[i+1];[rod(bez([(q*w,y,z+.001),(q*w*.4,y-.004,z+.010),(-q*w*.4,y2-.006,z2+.009),(-q*(w+.001),y2,z2+.001)],16),.0021,lc,8) for q in (-1,1)]
            for q in (-1,1): torus(.0034,.0012,br,(q*(w+.002),y-.001,z+.001),(.9,0,q*.5),20)
        for q in (-1,1): rod(bez([(0,-.012,.170),(q*.012,-.032,.185),(q*.040,-.038,.182),(q*.030,-.028,.166)],16).tolist()+bez([(q*.030,-.028,.166),(q*.02,-.022,.160),(q*.008,-.016,.165),(0,-.012,.170)],12).tolist(),.0021,lc,8);rod(bez([(0,-.013,.169),(q*.014,-.030,.160),(q*.030,-.036,.140),(q*.034,-.042,.120)],14),.0021,lc,8)
        torus(.012,.0028,b,(0,.107,.178),(0,0,PI/2),24)
    for sg,r in ((-1,.10),(1,-.16)):
        with grp((sg*.066,.02 if sg>0 else 0,0),(0,0,r)): one()
def slice_kimbap(loc,rot,seed=0,s=1.,M=None):
    """김밥 한 알(축 z, 반지름 .019)"""
    M=M or kimbap_mats();R=np.random.default_rng(seed);nori,rice=M[:2]
    with grp(loc,rot,s):
        lat([(.0182,0),(.0192,.0006),(.0192,.0164),(.0182,.017)],nori,seg=40);lat([(.0001,.001),(.0183,.001),(.0183,.016),(.0001,.016)],rice,seg=40);n=90;a=R.uniform(0,2*PI,n);r=np.sqrt(R.uniform(.14,1,n))*.0170;V=[];F=[];t=np.linspace(-PI/2,PI/2,5);bv,bf=lathe(np.c_[np.maximum(np.cos(t),.01)*.00125,np.sin(t)*.0026],6)
        for i in range(n): X=np.array(Euler((PI/2+R.normal()*.3,R.uniform(0,6.28),R.uniform(0,6.28))).to_matrix());F+=[tuple(k+i*len(bv) for k in q) for q in bf];V.append(bv@X.T+[r[i]*math.cos(a[i]),r[i]*math.sin(a[i]),.0164])
        add_mesh('밥알들',np.concatenate(V),F,rice)
        for (x,y),m,w,h in zip(((-.0048,.0045),(.0048,.0050),(0,-.0050),(-.0072,-.0035),(.0070,-.0032),(.0002,.0008)),M[2:],(.0068,.0052,.0085,.0050,.0052,.0048),(.0060,.0052,.0048,.0062,.0050,.0040)): B(w,h,.0186,(x,y,.0094),m,.0012,(0,0,R.normal()*.3))
def kimbap_mats(): return [pl('김',(.010,.018,.011),.55,.1,.15,.3,sc=300),mat('밥알',(.82,.80,.72),.55,sss=.05)]+[pl('속'+c,hx(c),.45,.3,0,.2,sc=260) for c in ('f0c531','e07a2a','4f8f3a','d98a86','e8cf55','8a5a34')]
@obj('김밥 도시락',-16,36)
def kimbap_box():
    w=wood('도시락나무',(.50,.300,.140),(.34,.180,.072),3,.45);sp=mat('깨',hx('ead9ae'),.6);M=kimbap_mats();B(.215,.125,.007,(0,0,.0035),w,.002);[B(.215,.007,.040,(0,s_*.0625,.020),w,.002) for s_ in (-1,1)];[B(.007,.132,.040,(s_*.1075,0,.020),w,.002) for s_ in (-1,1)];R=np.random.default_rng(3)
    for k in range(15): slice_kimbap((-.079+.0395*(k%5),-.0395+.0395*(k//5),.0075+R.uniform(0,.002)),(R.normal()*.05,R.normal()*.05,R.uniform(0,6.28)),k,1.,M)
    for i in range(3): slice_kimbap((-.060+.0405*i,-.004+R.normal()*.004,.0265),(R.normal()*.06,R.normal()*.06,R.uniform(0,6.28)),i+20,1.,M)
    for i in range(50): x,y=R.uniform(-.09,.09),R.uniform(-.05,.05);ball((x,y,.0268 if not(-.085<x<.045 and abs(y+.004)<.021) else .0455),(.0013,.0008,.0006),sp,(0,0,R.uniform(0,6)),8)
    g=pl('단무지',hx('f0c431'),.3,.5,0,.05);[lat([(.0001,0),(.0125,0),(.0132,.0008),(.0132,.0030),(.0125,.0038),(.0001,.0038)],g,(.072+.007*i,.004*(i%2)-.004,.0270+.0026*i),(.25,.45,0),32) for i in range(4)]
    for s_ in (0,1): rod([(-.145,-.092+.012*s_,.0035),(0,-.096+.010*s_,.0035),(.105,-.099+.007*s_,.0035)],[.0036,.0030,.0019],w,12)
@obj('보온병',14,8)
def thermos():
    m=pl('보온병몸',hx('2f6a5a'),.36,.3,.35,.08,.3,er=.003);s_=steel('보온병쇠',(.60,.60,.59),.27);lat([(.0001,0),(.034,0),(.036,.002),(.036,.010)],s_);lat([(.036,.010),(.0372,.012),(.0372,.185),(.035,.196),(.028,.204)],m);lat([(.028,.203),(.0285,.205),(.0285,.213),(.0315,.214),(.0322,.225),(.0322,.262),(.0305,.270),(.026,.2735),(.0001,.274)],s_);[torus(.0324,.0011,s_,(0,0,z),(PI/2,0,0)) for z in (.226,.232)]
    rod([(.036,0,.055),(.049,0,.065),(.052,0,.09),(.052,0,.14),(.049,0,.165),(.036,0,.175)],.0055,pl('보온병검정',(.035,.036,.04),.6,.1,.2),14);lat([(.0001,.003),(.022,.003),(.026,.010),(.0285,.040),(.0300,.044),(.0290,.0455),(.0270,.044),(.0250,.012),(.0001,.0105)],s_,(-.070,-.030,0));lat([(.0001,.034),(.0268,.034)],pl('보리차',hx('a4642a'),.05,1.,0,.03),(-.070,-.030,0))
@obj('믹스커피',-16,28)
def mix_coffee():
    im,d=canvas(1200,560,'f7f1e4')
    for i in range(12): flower(d,50+100*i,150+(i%2)*200,54,('d9a05a','c26b4a')[i%2],'fff3da')
    d.rectangle([0,0,1200,40],fill='#b5522f');d.rectangle([0,520,1200,560],fill='#b5522f');lat([(.0001,.004),(.0235,.004),(.0245,0),(.0255,.001),(.0340,.070),(.0352,.0705),(.0358,.0725),(.0350,.0745),(.0336,.0735),(.0325,.066),(.0240,.008),(.0001,.008)],pl('종이컵',hx('f7f2e7'),.6,.1,0,.03));grid(lambda U,V:np.c_[(.0258+.0084*V)*np.sin(U*2*PI),-(.0258+.0084*V)*np.cos(U*2*PI),.006+.0600*V],im_('종이컵무늬',im,.6,.1),90,3)
    cf=mat('커피물',hx('9a6238'),.08,coat=1);g=G(cf);g.p(g.b['Base Color'],g.mix(g.rng(g.noise(g.n('TexCoord',3),60,3),.45,.65),hx('8a5228'),hx('b98352')));lat([(.0001,.062),(.0325,.062)],cf);s1,d=canvas(200,1560,'e9b03c');d.rectangle([0,0,200,120],fill='#c9912a');d.rectangle([0,1000,200,1560],fill='#7a3c22');[(d.ellipse([60,1060+140*i,140,1160+140*i],fill='#c98a52'),d.arc([70,1060+140*i,120,1160+140*i],100,260,fill='#4c2413',width=7)) for i in range(3)];[text(d,100,270+140*i,c,120,'5a2b16','Black') for i,c in enumerate('달달커피')];m=im_('스틱',s1,.28,.7,.05)
    for x,y,rz,z in ((.066,-.010,.35,.0055),(.088,.012,.10,.0060)):
        with grp((x,y,z),(-PI/2,0,rz)): pouch(.022,.152,.011,m,m,int(x*999),.12,pw=6)
    s=steel('찻숟가락');rod([(-.085,-.030,.003),(-.05,-.042,.003),(-.02,-.052,.003)],.0020,s);ball((-.012,-.0552,.0035),(.012,.0078,.0022),s,(0,0,-.38))
@obj('떡국 한 그릇',-12,36)
def tteokguk():
    bw=mat('사기그릇',(.74,.72,.66),.20,coat=.9);lat([(.0001,.004),(.034,.004),(.036,0),(.040,.001),(.041,.008),(.062,.020),(.084,.048),(.092,.072),(.0935,.0755),(.0915,.0762),(.0885,.072),(.080,.048),(.058,.024),(.0001,.014)],bw,seg=96);lat([(.0888,.0600),(.0893,.0603),(.0909,.0650),(.0906,.0655)],pl('쪽빛줄',hx('35557f'),.25,.8,0),seg=96);lat([(.0001,.0635),(.082,.0635),(.0862,.0645)],mat('국물',(.62,.55,.40),.10,coat=1),seg=96);rc=mat('떡',(.84,.82,.76),.32,coat=.5,sss=.1);R=np.random.default_rng(12)
    for i in range(26): a=i*2.4;r=.0135*math.sqrt(i);lat([(.0001,-.0022),(.93,-.0020),(1.,-.0008),(1.,.0008),(.93,.0020),(.0001,.0022)],rc,(r*math.cos(a),r*math.sin(a),.0650+.0022*R.random()+max(0,.006-.0014*r/.012)),(R.normal()*.16,R.normal()*.16,R.uniform(0,6)),32,sc=(.0170,.0110,1.))
    for c,n,cx,cy in (('f2c43a',11,-.012,.006),('f6f1e3',10,.012,.012),('1c2a1c',13,.002,-.014)): m=pl('고명'+c,hx(c),.5,.2,0,.12,sc=300);[B(.0032,.030,.0012,(cx+R.normal()*.0055,cy+R.normal()*.004,.0745+.0007*i),m,.0004,(R.normal()*.12,R.normal()*.10,R.normal()*.9)) for i in range(n)]
    g=pl('파',hx('6fa045'),.4,.3,0,.15,sc=300);mt=pl('고기',hx('6b3d26'),.7,.2,0,.3,sc=200)
    for i in range(14): a,r=R.uniform(0,6.28),R.uniform(.03,.070);torus(.0032,.0010,g,(r*math.cos(a),r*math.sin(a),.0705),(PI/2+R.normal()*.3,0,0),18,1.,1.,6)
    for i in range(6): B(.010,.006,.004,(-.004+R.normal()*.012,-.004+R.normal()*.010,.0785),mt,.0015,(R.normal()*.3,R.normal()*.3,R.uniform(0,6)))
    st=steel('수저',(.64,.63,.60),.22);rod([(.125,-.075,.004),(.125,.02,.006),(.125,.085,.004)],[.0030,.0026,.0042],st);sdf(lambda P:smax(ell(P,(0,0,.004),(.0185,.026,.006)),-ell(P,(0,0,.0085),(.0165,.024,.0075)),.001),(-.022,-.03,-.004),(.022,.03,.012),.0010,st,(.125,-.092,.001));[rod([(.150+.009*i,-.110,.003),(.15+.0085*i,-.01,.003),(.150+.008*i,.085,.003)],[.0014,.002,.0026],st) for i in (0,1)]
# ---------- 전복 밥상(2027-01-01-b '남편 밥상에 전복이 올라왔어요')
def abalone(loc=(0,0,0),rot=(0,0,0),s=1.,seed=0,M=None):
    """구운 전복 하나: 껍데기(안쪽 자개빛) + 칼집 낸 살 + 검은 날개. 길이 약 11cm, 위가 +z"""
    R=np.random.default_rng(seed);sh,nac,meat,rim,oil=M
    with grp(loc,rot,s,'abalone') as e:
        r=(.056,.040,.026);f=lambda P:ell(P,(0,0,.026),r)+.0009*np.sin(P[:,0]*230+3*np.sin(P[:,1]*90))
        sdf(lambda P:smax(f(P),P[:,2]-.024-.10*P[:,0]**2/.056,.002),(-.06,-.045,-.004),(.06,.045,.032),.0016,sh)
        lat([(.0001,.0245),(.80,.0245),(.97,.0262),(1.,.0272),(.985,.0282)],nac,(0,0,0),(0,0,0),72,None,(.0545,.0385,1.))
        for i in range(5): ball((-.043+.0045*i*1.6,.0335-.0052*abs(i-2)*.4+(-.004 if i in(0,4) else 0),.0275),(.0014,.0014,.0008),rim)
        def wav(U,V):
            a=U*2*PI;w=.0026*np.sin(a*17+seed)+.0016*np.sin(a*29+1);k=.86+.14*V;return np.c_[(.0455*k+w*V)*np.cos(a),(.0315*k+w*V)*np.sin(a),.026+.007*np.sin(V*PI)+.0016*np.sin(a*23)*V]
        grid(wav,rim,220,10,.0012)
        def body(P):
            d=ell(P,(0,0,.030),(.0430,.0292,.0165));x,y=(P[:,0]+P[:,1])*.7071,(P[:,0]-P[:,1])*.7071;g=lambda t:np.abs((t+.0055)%.011-.0055);return smax(d,-(np.minimum(g(x),g(y))*.75-.0016+np.maximum(0,.0425-P[:,2])*.55),.0012)
        sdf(body,(-.046,-.033,.014),(.046,.033,.049),.00085,meat)
    return e
def abalone_mats():
    n=mat('자개',(.55,.62,.62),.16,metal=.55,coat=1);g=G(n);c=g.n('TexCoord',3);k=g.noise(c,38,4,.6);g.p(g.b['Base Color'],g.mix(g.rng(k,.35,.65),g.mix(g.rng(g.noise(c,22,3),.4,.6),(.62,.42,.58,1)[:3],(.30,.62,.58)),(.78,.80,.66)))
    m=pl('전복살',hx('e3b468'),.26,.7,0,.30,sc=70);G(m).b['Subsurface Weight'].default_value=.12
    return pl('전복껍데기',hx('4a3a33'),.8,.05,.2,.45,sc=70),n,m,pl('전복날개',hx('2a2420'),.40,.5,0,.4,sc=160),None
@obj('전복 한 접시',-14,34)
def jeonbok_plate(n=6):
    lat([(.0001,.006),(.085,.006),(.088,0),(.094,.001),(.096,.007),(.140,.018),(.168,.030),(.1695,.0325),(.166,.0335),(.138,.0225),(.095,.0125),(.0001,.0115)],mat('흰접시',(.76,.75,.70),.16,coat=1),seg=128);lat([(.1575,.0288),(.1580,.0292),(.1625,.0308),(.1630,.0306)],pl('접시금줄',hx('3f6a8a'),.25,.8,0),seg=128)
    M=abalone_mats();g=pl('쪽파',hx('5f9a3a'),.4,.3,0,.15,sc=300);rd=pl('홍고추',hx('c22a1c'),.3,.6,0,.12,sc=300);ss=mat('깨알',hx('ead9ae'),.6);R=np.random.default_rng(4)
    P=[(-.076,-.046,.014,.50,0,.25),(.040,-.064,.014,.50,0,-.12),(.108,.004,.018,.42,0,.35),(-.028,.030,.030,.62,0,.05),(-.104,.040,.020,.46,0,-.35),(.060,.072,.026,.52,0,.18)][:n]
    for i,(x,y,z,a,b,c) in enumerate(P):
        e=abalone((x,y,z),(a,b,c),1.08,i,M)
        for j in range(5):
            with grp((x+R.normal()*.013,y+R.normal()*.009+math.sin(-a)*.044,z+math.cos(a)*.0505),(a,0,R.uniform(0,6)),1.): torus(.0030,.0010,g if j%2 else rd,(0,0,0),(PI/2+R.normal()*.3,0,0),16,1,1,6)
        [ball((x+R.normal()*.015,y+R.normal()*.010+math.sin(-a)*.045,z+math.cos(a)*.050),(.0017,.0011,.0008),ss,(a,0,R.uniform(0,6)),8) for j in range(9)]
    lf=pl('상추',hx('4f8a2c'),.45,.3,0,.3,sc=60)
    for i in range(7):
        a=i*.9;grid(lambda U,V,a=a:np.c_[(.10+.055*V)*np.cos(a+(U-.5)*.8),(.10+.055*V)*np.sin(a+(U-.5)*.8),.016+.020*V+.006*np.sin(U*38+a)*V],lf,50,12,.0008)
@obj('전복 밥상',-10,24)
def jeonbok_sang(h=.34,k=1.75):
    """둥근 소반 위 전복 접시·전복죽·김치·나물·수저. h 상 높이, k 음식 크기(화면에서 읽히게)"""
    w=wood('소반',(.30,.120,.045),(.16,.055,.020),2.,.30);lat([(.0001,h-.022),(.40,h-.022),(.435,h-.012),(.440,h+.018),(.428,h+.020),(.420,h),(.0001,h)],w,seg=128)
    for i in range(4): a=PI/4+i*PI/2;c,s_=math.cos(a),math.sin(a);rod([(.30*c,.30*s_,h-.02),(.335*c,.335*s_,h*.62),(.305*c,.305*s_,h*.25),(.35*c,.35*s_,.012)],[.026,.021,.017,.024],w)
    torus(.285,.012,w,(0,0,h*.36),(PI/2,0,0))
    with grp((0,-.02,h),(0,0,0),k*.78): jeonbok_plate()
    bw=mat('밥그릇',(.76,.75,.70),.16,coat=1);cup=[(.0001,.004),(.030,.004),(.032,0),(.036,.001),(.037,.007),(.056,.022),(.066,.046),(.068,.056),(.0665,.057),(.064,.050),(.052,.026),(.0001,.012)]
    def bowl(x,y,s,mt,top,sc=1.):
        with grp((x,y,h),(0,0,0),k*s): lat(cup,bw,seg=72);lat([(.0001,top),(.040,top-.002),(.0635,.047)],mt,seg=72)
    por=mat('죽',(.78,.72,.52),.30,coat=.7,sss=.1);G(por).bump(G(por).noise(G(por).n('TexCoord',3),160,3),.6,.002);rice=mat('흰밥',(.86,.84,.78),.5,sss=.12);G(rice).bump(G(rice).noise(G(rice).n('TexCoord',3),240,2),.9,.003)
    bowl(-.262,-.165,.92,rice,.078);bowl(.262,-.165,.92,por,.052)
    kd=pl('김치',hx('c0341c'),.32,.6,0,.35,sc=80);nm=pl('나물',hx('3f7a2c'),.45,.4,0,.35,sc=90);R=np.random.default_rng(8)
    for x,y,mt in ((-.275,.135,kd),(.275,.135,nm)):
        with grp((x,y,h),(0,0,0),k*.80):
            lat([(.0001,.004),(.030,.004),(.034,0),(.040,.002),(.060,.012),(.063,.016),(.060,.017),(.038,.008),(.0001,.008)],bw,seg=72)
            for i in range(16): a,r=R.uniform(0,6.28),.030*math.sqrt(R.random());grid(lambda U,V,q=R.uniform(0,9):np.c_[(U-.5)*.034,(V-.5)*.017,.004*np.sin(U*7+q)+.003*np.sin(V*6+q)],mt,14,8,.0012,(r*math.cos(a),r*math.sin(a),.012+.016*(1-r/.03)*R.random()+.004),(R.normal()*.4,R.normal()*.4,R.uniform(0,6)))
    st=steel('수저',(.64,.63,.60),.22)
    with grp((.0,-.325,h+.002),(0,0,PI/2),k*.95): rod([(0,-.07,.004),(0,.02,.006),(0,.085,.004)],[.0030,.0026,.0042],st);sdf(lambda P:smax(ell(P,(0,0,.004),(.0185,.026,.006)),-ell(P,(0,0,.0085),(.0165,.024,.0075)),.001),(-.022,-.03,-.004),(.022,.03,.012),.0010,st,(0,-.087,.001))
@obj('생일 케이크',-14,16)
def cake():
    cr=mat('생크림',(.83,.79,.71),.45,sss=.15,coat=.15);g=G(cr);g.bump(g.noise(g.n('TexCoord',3),70,3),.35,.003);b=mat('딸기',hx('c9242a'),.25,coat=.8,sss=.05);sd=mat('딸기씨',hx('e8c25a'),.5);lat([(.0001,.006),(.07,.006),(.115,.012),(.122,.016),(.121,.0185),(.112,.0155),(.0001,.0135)],mat('접시',(.72,.74,.74),.18,coat=.9),seg=96);lat([(.0001,.014),(.088,.014),(.0905,.018),(.0905,.088),(.087,.094),(.0001,.096)],cr,seg=96);lat([(.0911,.046),(.0918,.047),(.0918,.053),(.0911,.054)],pl('케이크띠',hx('d98a94'),.5,.2,0),seg=96)
    def swirl(x,y,z,s): t=np.linspace(0,1,40);v,f=lathe(np.c_[s*(1-t)**.75+.0002,z+s*1.35*t],48);a=np.arctan2(v[:,1],v[:,0]);h=(v[:,2]-z)/(s*1.35);k=1+.16*np.sin(a*7+h*5);v[:,0]=v[:,0]*k+x;v[:,1]=v[:,1]*k+y;add_mesh('sw',v,f,cr)
    def straw(x,y,z,r):
        with grp((x,y,z),(.15*math.cos(r),.15*math.sin(r),r),.0125):
            lat([(.0001,0),(.45,0),(.80,.12),(.90,.42),(.78,.85),(.45,1.5),(.18,1.88),(.0001,1.95)],b,seg=32)
            for i in range(30): h=.15+1.55*((i*.618)%1);a=i*2.4;q=np.interp(h,[.12,.42,.85,1.5,1.88],[.80,.90,.78,.45,.18]);ball((q*math.cos(a),q*math.sin(a),h),(.045,.045,.07),sd,n=6)
    for i in range(12): a=i*PI/6;swirl(.075*math.cos(a),.075*math.sin(a),.092,.0125)
    for i in range(18): a=i*PI/9;swirl(.0945*math.cos(a),.0945*math.sin(a),.0125,.0090)
    for i in range(6): a=i*PI/3+.26;straw(.047*math.cos(a),.047*math.sin(a),.094,a)
    for i,(x,y) in enumerate(((-.020,.004),(0,-.010),(.020,.006))):
        t=np.linspace(0,14,60);rod([(x,y,.09),(x,y,.12),(x,y,.150)],.0030,pl('초%d'%i,hx(('e8a03c','6aa7c4','d9707f')[i]),.45,.4,0));rod(np.c_[x+.0031*np.cos(t),y+.0031*np.sin(t),.097+t*.0037],.0006,mat('초줄',(.8,.78,.72),.5),6);t=np.linspace(0,1,16);lat(np.c_[.0042*np.sin(PI*t**.62)**1.1+.0001,.152+.0165*t],mat('불꽃%d'%i,(1,.55,.13),.5,emit=6),(x,y,0),seg=20)
# ---------- 5) 전통·운세
@obj('화투 느낌 패(새로 그린 무늬)',0,10)
def hwatu():
    R=pl('패옆',hx('a8231f'),.35,.6,.3,.08);C=[]
    for k in range(5):
        im,d=canvas(480,740,'f3ecd9');E=d.ellipse
        if k==0: d.rectangle([0,0,480,740],fill='#24344f');E([110,90,370,350],fill='#f1dc9a');d.pieslice([-120,470,340,1000],180,360,fill='#3f6a4e');d.pieslice([180,520,620,1000],180,360,fill='#2f523d');[E(b,fill='#efe6d6') for b in ([190,470,300,560],[262,420,340,494],[276,340,300,436],[306,344,330,440])];E([312,448,324,460],fill='#3a2320')      # 산토끼와 보름달
        elif k==1: d.line([(60,680),(200,430),(420,120)],fill='#5a3a26',width=22);d.line([(200,430),(120,240)],fill='#5a3a26',width=14);[(E([x-58,y-52,x+58,y+52],fill='#e07a24'),d.polygon([(x-26,y-50),(x+26,y-50),(x,y-24)],fill='#4f7a3a')) for x,y in ((120,300),(310,330),(250,520),(390,220))]      # 감나무
        elif k==2: d.rectangle([0,540,480,740],fill='#cfa96a');d.polygon([(150,400),(30,520),(80,540),(190,440)],fill='#2f4a72');E([130,280,330,470],fill='#1f2738');E([270,210,380,320],fill='#1f2738');d.polygon([(372,250),(440,268),(372,286)],fill='#d99a3a');E([170,360,310,470],fill='#f3ecd9');E([318,244,336,262],fill='#f3ecd9');[d.line([(x,470),(x,545)],fill='#d99a3a',width=9) for x in (210,250)]      # 까치
        elif k==3:                                                   # 연꽃
            d.rectangle([0,430,480,740],fill='#5f97a0');[E([x-90,y-26,x+90,y+26],fill='#4c8a57') for x,y in ((130,560),(340,640))]
            for a,c in ((-70,'e9a5ae'),(70,'e9a5ae'),(-38,'dc7f8d'),(38,'dc7f8d'),(0,'c95a70')): p=Image.new('L',(480,740),0);ImageDraw.Draw(p).ellipse([200,230,280,470],fill=255);im.paste(Image.new('RGB',im.size,'#'+c),mask=p.rotate(-a,center=(240,460),resample=3))
            d=ImageDraw.Draw(im)
        else: d.rectangle([0,0,480,740],fill='#e6d3a3');[E([x-34,y-30,x+34,y+30],fill='#a3b968') for x,y in ((106,300),(374,300),(120,500),(360,500))];E([200,150,280,262],fill='#a3b968');E([100,250,380,530],fill='#4f7f52');[E([x-38,y-38,x+38,y+38],outline='#a9c27a',width=11) for x,y in ((240,390),(168,340),(312,340),(180,450),(300,450))];[E([x-7,186,x+7,200],fill='#2a2a20') for x in (222,258)]      # 거북이
        d.rectangle([0,0,479,739],outline='#a8231f',width=26);C.append(im_('패%d'%k,im,.35,.6,.04))
    fc=dict(rot=(-PI/2,0,0))
    with grp((0,0,.034)):
        for k in range(5): a=(k-2)*.30;slab(.0360,.0555,.0016,.0025,R,C[k],.0005,(math.sin(a)*.082,-.0022*k,math.cos(a)*.082-.076+.0),(-.06,a,0))
    for i in range(5): slab(.0360,.0555,.0017,.0025,R,e=.0005,loc=(.078+.0012*(i%2),.010,.001+.0018*i),rot=(-PI/2,0,.18+.03*(i%3)))
    slab(.0360,.0555,.0016,.0025,R,C[1],.0005,(-.078,-.016,.001),(-PI/2,0,.35))
@obj('복주머니',-14,8)
def lucky_bag():
    s_=mat('비단',hx('b51f2b'),.42,sheen=.6);g=G(s_);ob=g.n('TexCoord',3);im=Image.new('L',(700,700),0);d=ImageDraw.Draw(im);d.ellipse([95,95,605,605],outline=255,width=14);d.ellipse([125,125,575,575],outline=255,width=4);d.text((350,346),'복',font=font(330,'Black'),fill=255,anchor='mm');im=np.asarray(im)/255.
    k=g.n('RGBToBW',Color=g.img(np.repeat(im[...,None],3,2),g.n('TexCoord',2),'자수'));base=g.mix(1.,hx('b51f2b'),g.gray(g.rng(g.noise(ob,55,2),.50,.58,1.,.80)),'MULTIPLY');g.p(g.b['Base Color'],g.mix(k,base,hx('e2ac3c')));g.p(g.b['Metallic'],g.f('MULTIPLY',k,.35));g.bump(k,.6,.0015)
    def f(P): z=P[:,2];a=np.arctan2(P[:,1],P[:,0]);fo=np.clip((z-.072)/.035,0,1);r=crv(z,[0,.004,.018,.045,.075,.095,.106,.112,.120,.140,.150],[.030,.044,.058,.064,.056,.036,.021,.019,.027,.043,.046]);return smax(smax((np.hypot(P[:,0],P[:,1]*1.28)-r*(1+fo*.10*np.sin(a*9+1)+.012*np.sin(a*5)))*.55,-z,.004),z-.146-.004*np.sin(a*9),.002)
    v,t=mesh_sdf(f,(-.075,-.075,-.004),(.075,.075,.155),.0020);o=add_mesh('bag',v,t,s_);setuv(o,np.where((v[:,1:2]<0),np.c_[v[:,0]/.082+.5,(v[:,2]-.046)/.082+.5],.02).clip(.01,.99));c=pl('매듭끈',hx('e0a93a'),.5,.2,0,.1,sc=300);[torus(.0225,.0022,c,(0,0,z),(PI/2,0,0),48,1.,.80) for z in (.108,.113)];R=np.random.default_rng(3);bd=mat('구슬',hx('3f8f86'),.2,coat=.8)
    for q in (-1,1):
        rod(bez([(0,-.0185,.110),(q*.016,-.030,.128),(q*.040,-.032,.112),(0,-.021,.108)],24),.0021,c,8);rod(bez([(0,-.0205,.108),(q*.012,-.040,.100),(q*.020,-.064,.085),(q*.022,-.069,.060)],24),.0021,c,8);ball((q*.022,-.0690,.057),(.0050,.0050,.0055),bd)
        for i in range(26): a=R.uniform(0,6.28);r=.0040*math.sqrt(R.random());rod(bez([(q*.022+r*w*math.cos(a),-.069+r*w*math.sin(a),z) for w,z in ((.5,.053),(1,.045),(1.2,.035),(1.5,.025))],8),.00055,c,5)
def yeopjeon(m,loc,rot):
    """엽전: 네모 구멍, 테두리 돋움"""
    N=48;hw=.0030;a=np.linspace(0,2*PI,N,endpoint=False)+PI/4;cs=np.c_[np.cos(a),np.sin(a)];sq=lambda s:cs/np.abs(cs).max(1)[:,None]*s;ci=lambda r:cs*r;rings=[(ci(.0128),-.0011),(ci(.0138),-.0008),(ci(.0138),.0008),(ci(.0128),.0011),(ci(.0119),.0010),(ci(.0115),.0005),(sq(hw+.0012),.0005),(sq(hw+.0008),.0010),(sq(hw),.0010),(sq(hw),-.0010),(sq(hw+.0008),-.0010),(sq(hw+.0012),-.0005),(ci(.0115),-.0005),(ci(.0119),-.0010)]
    v=np.concatenate([np.c_[p,np.full(N,z)] for p,z in rings]);L=len(rings);o=add_mesh('엽전',v,[(i*N+j,i*N+(j+1)%N,((i+1)%L)*N+(j+1)%N,((i+1)%L)*N+j) for i in range(L) for j in range(N)],m);setuv(o,v[:,:2]/.0276+.5);o.location=loc;o.rotation_euler=rot
def coinmat():
    im=Image.new('L',(600,600),0);d=ImageDraw.Draw(im);[d.text(p,c,font=font(118,'Black'),fill=255,anchor='mm') for p,c in zip(((300,125),(300,480),(475,300),(125,300)),'부귀다복')];m=mat('엽전쇠',(.42,.27,.10),.42,metal=.85);g=G(m);ob=g.n('TexCoord',3);k=g.n('RGBToBW',Color=g.img(np.repeat((np.asarray(im)/255.)[...,None],3,2),g.n('TexCoord',2),'엽전글'));c=g.mix(g.rng(g.noise(ob,240,4),.35,.65),(.20,.13,.055),(.52,.33,.12));c=g.mix(g.rng(g.noise(ob,120,3),.60,.75,0,.55),c,(.12,.24,.17));g.p(g.b['Base Color'],g.mix(g.f('MULTIPLY',k,.8),c,(.72,.50,.20)));g.bump(k,.9,.0006);return m
@obj('엽전 꾸러미',-18,26)
def yeopjeon_string():
    m=coinmat();c=pl('붉은끈',hx('b52a26'),.6,.1,0,.15,sc=300);R=np.random.default_rng(1);n=24;P=bez([(-.072,.020,.0145),(-.03,.030,.0145),(.02,.020,.0145),(.056,-.012,.0145)],n)
    for i in range(n): t=P[min(i+1,n-1)]-P[max(i-1,0)];yeopjeon(m,P[i]+[0,R.normal()*.0006,0],(PI/2+R.normal()*.03,0,math.atan2(t[1],t[0])+PI/2+R.normal()*.06))
    rod(np.r_[bez([(-.125,-.020,.002),(-.12,.012,.002),(-.095,.016,.014),(-.072,.020,.0145)],20)[:-1],P,bez([(.056,-.012,.0145),(.075,-.026,.0145),(.085,-.036,.004),(.120,-.030,.002)],20)[1:]],.0018,c,10)
    for x,y,z,r in ((-.030,-.030,.0011,0),(-.005,-.044,.0011,1.),(-.014,-.032,.0036,.3),(.030,-.052,.0011,.6)): yeopjeon(m,(x,y,z),(0 if z<.002 else .10,0,r))
@obj('사주 책력',-24,36)
def almanac():
    im,d=canvas(900,1280,'c08a3e');R=np.random.default_rng(3)
    for _ in range(900): x,y=R.integers(0,900),R.integers(0,1280);d.line([(x,y),(x+R.integers(-22,22),y+R.integers(-5,5))],fill=('#b57f36','#cb9649','#a8742f')[R.integers(3)],width=1)
    d.rectangle([90,90,330,860],fill='#f2e8cf',outline='#4a3520',width=7);[text(d,210,200+180*i,c,150,'1f1712','Black') for i,c in enumerate('사주책력')];d.ellipse([505,300,785,580],fill='#b5813a',outline='#8d5c22',width=6);flower(d,645,440,96,'d9ab63','8d5c22');cv=im_('책표지',im,.8,0,.10,.6);ed=pl('책옆',hx('e4d6b4'),.95,0,0,.25,sc=700);bk=pl('책뒤',hx('b07c35'),.85,0,.3,.12,sc=60);th=pl('책실',hx('f0e6cc'),.8,0,0)
    def book(w,h,d_,cover):
        slab(w-.004,h-.004,d_-.002,.0015,ed,e=.0008);slab(w,h,.0016,.003,bk,cover,.0006,(0,-d_/2-.0004,0));slab(w,h,.0016,.003,bk,e=.0006,loc=(0,d_/2+.0004,0));x=w/2-.014;y=-d_/2-.0018
        for i in range(5): z=-h/2+.018+(h-.036)*i/4;rod([(x,y,z),((x+w/2)/2,y,z),(w/2+.0012,y,z)],.0011,th,8);rod([(w/2+.0012,y,z),(w/2+.0012,0,z),(w/2+.0012,d_/2,z)],.0011,th,8)
        rod([(x,y,-h/2),(x,y,0),(x,y,h/2)],.0011,th,8)
    with grp((0,.01,.015),(-PI/2,0,.10)): book(.172,.245,.026,None)
    with grp((.006,0,.040),(-PI/2,0,-.12)): book(.168,.240,.020,cv)
@obj('부채(삼태극 둥근 부채)',-8,6)
def fan():
    N=1000;im,d=canvas(N,N,'f4ecd8');C=('b8322c','2f5a94','e0ab3a');yy,xx=np.mgrid[0:N,0:N];x,y=(xx-N/2)/(N*.36),(yy-N/2)/(N*.36);r=np.hypot(x,y);k=(((np.arctan2(y,x)+PI*1.05*r**.9)%(2*PI))/(2*PI/3)).astype(int);A=np.array(im)
    for i,c in enumerate(C): A[(r<1)&(k==i)]=[int(c[j:j+2],16) for j in (0,2,4)]
    im=Image.fromarray(cv2.GaussianBlur(A,(0,0),1.2));ImageDraw.Draw(im).ellipse([N*.14-7,N*.14-7,N*.86+7,N*.86+7],outline='#7a3b22',width=10);bd=pl('부채테',hx('7a2b22'),.45,.4,.3,.1);w=wood('부채손잡이',(.30,.115,.045),(.15,.05,.02),5,.3);sx,sz,n=.108,.112,96;t=np.linspace(0,1,30)
    with grp((0,0,.150),(-.08,.24,0)):
        o=lat([(.0001,-.0006),(.5,-.0004),(1.,0)],im_('부채종이',im,.75,.05,.06,.5),(0,0,.105),(PI/2,0,0),n,sc=(sx,sz,1));v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);setuv(o,v.reshape(-1,3)[:,:2]*.5+.5);torus(1.,.0026,bd,(0,0,.105),(0,0,0),n,sx,sz);rod(np.c_[0*t,0*t-.001,.040-.160*t],np.interp(t,[0,.10,.25,.40,.80,.95,1],[.0015,.0050,.0062,.0066,.0085,.0088,.005]),w,20);ball((0,-.0055,.004),(.012,.0035,.016),bd);c=pl('부채술',hx('d9a23a'),.6,.1,0);rod(bez([(0,-.004,-.112),(.012,-.006,-.125),(.022,-.004,-.128),(.026,0,-.140)],16),.0014,c,8);R=np.random.default_rng(3)
        for i in range(30): q=R.normal(size=2)*.0022;rod([(.026+q[0]*.4,q[1]*.4,-.138),(.026+q[0],q[1],-.150),(.024+q[0]*1.6,q[1]*1.6,-.172)],.0006,c,5)
# ---------- 6) 선물·잔치
def rose(loc,rot,s,m,seed=0):
    """장미 한 송이: 안에서 밖으로 말린 꽃잎"""
    with grp(loc,rot,s):
        for i in range(17):
            u=i/16.;a=i*2.4;r0=.05+.52*u**1.1;op=.10+1.05*u**1.6;wd=1.9-.75*u;h=.95-.22*u
            def fn(U,V): t=(U-.5)*wd*(.55+.62*np.sin(np.clip(V*.62+.15,0,1)*PI));rr=r0*(.45+.55*V)+op*.42*V**2.6+.10*(np.abs(U-.5)*2)**2*V;return np.c_[rr*np.cos(a+t),rr*np.sin(a+t),V*h*(1-.16*(np.abs(U-.5)*2)**3)-.10*op*V**4+.02*np.sin(U*9+i)*V]
            grid(fn,m,14,12,.012)
def rosemat(n,a,b): m=mat(n,hx(a),.55,sheen=.3,sss=.08);g=G(m);g.p(g.b['Base Color'],g.mix(g.rng(g.n('SeparateXYZ',2,Vector=g.n('TexCoord',3)),0.,.8),hx(b),hx(a)));return m
@obj('꽃다발',-10,34)
def bouquet():
    C=[rosemat(*q) for q in (('장미분홍','e79aa2','c95f72'),('장미빨강','c22f38','8f1722'),('장미크림','f5e3c6','e0b98f'))];lf=pl('꽃잎사귀',hx('4f7a45'),.5,.2,0,.2,sc=60);rb=mat('꽃리본',hx('b54a55'),.35,sheen=.6);bb=pl('안개꽃',hx('f7f4ec'),.7,0,0,.05)
    with grp((0,0,.012),(-.16,.10,0)):
        def wrap(m,h,sp,seed,arc): grid(lambda U,V:(lambda A,r:np.c_[r*np.sin(A),r*np.cos(A)*.78,V*h*(1+.07*np.sin(U*21+seed)+.05*np.sin(U*8))])((U-.5)*arc,.014+sp*np.clip(V-.30,0,1)**1.15*(1+.10*np.sin(U*26+seed))+.022*(1-np.clip(V/.30,0,1))),m,120,40,.0006)
        wrap(solid('포장지2','d9a7a0'),.300,.150,2,5.0);wrap(solid('포장지','efe2cf'),.262,.135,5,4.4);R=np.random.default_rng(4)
        for i,(x,y,z,c) in enumerate([(0,-.045,.300,0),(-.052,-.030,.292,2),(.052,-.028,.294,1),(-.026,.010,.322,1),(.030,.012,.324,0),(0,.045,.335,2),(-.078,.012,.290,0),(.080,.014,.288,2),(-.048,.050,.322,0),(.052,.052,.322,1)]): rose((x,y,z-.028),(-y*3.2+(-.18 if y<0 else 0)-.12,x*4.5,R.uniform(0,6)),.0335,C[c],i)
        for i in range(16): a=i*2*PI/16+.2;grid(lambda U,V:np.c_[(U-.5)*.030*np.sin(np.clip(V*.95+.03,0,1)*PI)**.8,.012*V**2-.004*np.abs(U-.5),V*.062],lf,7,14,.0005,(.078*math.cos(a),.060*math.sin(a),.270+R.uniform(-.01,.02)),(-math.sin(a)*.8,math.cos(a)*.8,R.uniform(-.6,.6)))
        for i in range(70): a=R.uniform(0,6.28);r=R.uniform(.055,.108);ball((r*math.cos(a),r*.78*math.sin(a),.312+R.uniform(-.015,.028)),R.uniform(.0028,.0045),bb,n=10)
        t=np.linspace(0,6.283,40);rod(np.c_[.0225*np.cos(t),.0185*np.sin(t),.094+0*t],.006,rb)
        for q in (-1,1): grid(lambda U,V:np.c_[q*(.002+.040*np.sin(U*PI)+.006*U),-.024-.008*np.sin(U*PI),.094+.020*np.sin(U*2*PI)+(V-.5)*.020],rb,40,6,.0007);grid(lambda U,V:np.c_[q*(.002+.028*U)+(V-.5)*.017,-.026-.006*np.sin(U*4),.094-.085*U],rb,30,6,.0007)
        ball((0,-.030,.094),(.0085,.0060,.0095),rb)
@obj('반지함',-22,20)
def ring_box():
    v=mat('벨벳',hx('7a1f2c'),.95,sheen=1.);s_=mat('안감천',hx('f0e4cd'),.7,sheen=.5);gd=gold('반지금',(.86,.58,.22),.14);h=.028;slab(.058,.054,h,.009,v,e=.004,loc=(0,0,h/2),rot=(-PI/2,0,0));slab(.050,.046,.004,.006,s_,e=.0018,loc=(0,0,h+.0005),rot=(-PI/2,0,0));[rod([(-.020,y,h+.0030),(0,y,h+.0034),(.020,y,h+.0030)],[.0048,.0056,.0048],s_) for y in (-.004,.0058)]
    with grp((0,.027,h+.001),(-.28,0,0)): slab(.058,.054,.020,.009,v,e=.004,loc=(0,.010,.027));slab(.048,.044,.003,.006,s_,e=.0014,loc=(0,-.0005,.027))
    torus(.0100,.0012,gd,(0,.0008,h+.0110),n=72);dm=mat('보석',(.90,.95,1.),.02,trans=1.);dm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=2.1;p,f=lathe([(.0001,.0062),(.0016,.0062),(.0034,.0048),(.0034,.0044),(.0001,0)],8);add_mesh('gem',p,f,dm,smooth=False).location=(0,.0008,h+.0212);[rod([(.0014*math.cos(a),.0008+.0014*math.sin(a),h+.0208),(.0025*math.cos(a),.0008+.0025*math.sin(a),h+.0235),(.0035*math.cos(a),.0008+.0035*math.sin(a),h+.0262)],.0005,gd,8) for a in np.arange(4)*PI/2+PI/4]
# ---------- 7) 열두 띠 나무 조각상
def _zw(k=1.):
    """깎은 나무: 결 + 칼자국 면 + 불로 지진 무늬(burn 속성)"""
    m=mat('조각나무',(.38,.19,.075),.42,coat=.18);g=G(m);ob=g.map(g.n('TexCoord',3),(k,k,k));gr=g.noise(g.map(ob,(5.2,5.2,.75),(.12,.2,0)),1.4,4,1.4);c=g.mix(g.rng(gr,.33,.66),(.300,.140,.052),(.430,.225,.090));pr=g.noise(g.map(ob,(60,60,4)),1.2,2);c=g.mix(g.rng(pr,.56,.72,0,.22),c,(.16,.070,.026));vo=g.n('TexVoronoi',0,dict(feature='SMOOTH_F1'),Vector=g.map(ob,(1,1,.62)),Scale=5.6,Smoothness=.35);c=g.mix(g.f('MULTIPLY',g.n('Attribute',2,dict(attribute_name='burn')),.86),c,(.045,.020,.010));g.p(g.b['Base Color'],c);g.p(g.b['Roughness'],g.rng(g.noise(ob,4,3),.3,.7,.34,.52));g.bump(vo,.55,.012/k);g.bump(pr,.15,.003/k);return m
E_=lambda c,r,rot=None:(c,r,rot)
def carve(parts,sym,cut=(),burn=None,eyes=(),k=.10,res=.030,extra=None,eye=.050):
    """parts=가운데 조각 [(중심,반지름,회전)], sym=좌우 짝(+부드러움), cut=파낼 것(좌우). 키 약 2 → 8cm 로 줄여 받침 위에"""
    L=[(p,k) for p in parts]
    for p in sym: c,r,ro=p[:3];kk=p[3] if len(p)>3 else k;L+=[((c,r,ro),kk),(((-c[0],c[1],c[2]),r,None if ro is None else (ro[0],-ro[1],-ro[2])),kk)]
    def f(P):
        d=None
        for (c,r,ro),kk in L: e=ell(P,c,r,ro);d=e if d is None else smin(d,e,kk)
        if extra: d=extra(P,d)
        for c,r in cut:
            for s_ in ((-1,1) if c[0] else (1,)): d=smax(d,-ell(P,(c[0]*s_,c[1],c[2]),r),.02)
        return smax(d,-P[:,2],.03)
    v,t=mesh_sdf(f,(-1.25,-1.35,-.05),(1.25,1.35,2.75),res)
    with grp((0,0,.010),(0,0,0),.040):
        o=add_mesh('조각',v,t,_zw());a=o.data.attributes.new('burn','FLOAT','POINT');a.data.foreach_set('value',(np.clip(burn(v),0,1) if burn else np.zeros(len(v))).astype('f'));dk=mat('조각눈',(.012,.008,.006),.2,coat=.7)
        for x,y,z in eyes: [ball((s_*x,y,z),(eye,eye*.75,eye*1.12),dk) for s_ in (-1,1)]
    lat([(.0001,0),(.96,0),(1.,.0018),(1.,.0075),(.95,.0100),(.0001,.0100)],wood('받침',(.17,.070,.028),(.080,.030,.012),5,.35),seg=72,sc=(.044,.049,1.))
def chain(p,r0,r1,n,k=.03): return [(tuple(q),(r,)*3,None,k) for q,r in zip(bez(p,n),np.linspace(r0,r1,n))]
def sit(head,hr,w=1.,leg=.13):
    """앉은 네발짐승 몸"""
    return ([E_((0,.22,.72),(.47*w,.52,.68)),E_((0,-.10,.98),(.36*w,.36,.46)),E_(head,hr)],[E_((.23*w,-.36,.42),(leg,leg+.02,.44)),E_((.23*w,-.47,.09),(leg+.03,.19,.10)),E_((.44*w,.24,.36),(.25,.42,.36)),E_((.48*w,-.16,.09),(.14,.27,.10))])
strp=lambda a,w=.35:np.clip((np.sin(a)-1+w)/.12,0,1)
def nosemark(P,c,r): return (((P-np.array(c))/np.array(r))**2).sum(1)<1
Z_KO=dict(rat='쥐',ox='소',tiger='호랑이',rabbit='토끼',dragon='용',snake='뱀',horse='말',sheep='양',monkey='원숭이',rooster='닭',dog='개',pig='돼지')
def z_rat():
    p,s_=sit((0,-.28,1.28),(.36,.42,.34),.95,.10);p+=[E_((0,-.66,1.18),(.17,.26,.16)),E_((0,-.90,1.20),(.07,.07,.06))]+[E_(tuple(q),(.085-.004*i,)*3) for i,q in enumerate(bez([(0,.70,.12),(.75,1.0,.10),(1.0,.2,.10),(.72,-.35,.10)],14))];s_+=[((.36,-.12,1.62),(.25,.09,.26),(.2,.25,-.3),.05)];carve(p,s_,[((.36,-.23,1.62),(.17,.09,.18))],None,[(.19,-.62,1.36)],eye=.055)
def z_ox():
    p,s_=sit((0,-.26,1.42),(.40,.40,.42),1.12,.15);p+=[E_((0,-.62,1.24),(.29,.22,.22)),E_((0,-.16,1.82),(.20,.18,.12))];s_+=[((.52,-.14,1.52),(.24,.10,.12),(0,.25,-.3),.05)]+chain([(.24,-.14,1.80),(.44,-.16,1.86),(.56,-.18,2.02),(.47,-.22,2.24)],.105,.040,14);carve(p,s_,[((.11,-.83,1.29),(.045,.06,.04)),((0,-.86,1.13),(.17,.07,.018))],None,[(.26,-.55,1.56)],eye=.055)
def z_tiger():
    p,s_=sit((0,-.22,1.50),(.50,.42,.44),1.08);p+=[E_((0,-.62,1.40),(.21,.15,.14)),E_((0,-.74,1.48),(.075,.05,.05))]+[E_(tuple(q),(.10,)*3) for q in bez([(.10,.72,.15),(.95,1.05,.15),(1.02,.15,.12),(.74,-.25,.16)],14)];s_+=[((.13,-.62,1.36),(.15,.13,.11),None,.04),((.38,-.12,1.86),(.17,.10,.17),None,.05)]
    def b(P): x,y,z=P.T;a=np.abs(x);h=z>1.18;return np.maximum.reduce([strp(z*15+2.2*a*2,.42)*(a>.20)*~h*(y>-.25),np.maximum(strp((z+.35*a)*21,.5)*(a>.33)*(z<1.72),((a<.045)|((np.abs(a-.15)<.035)&(z>1.70)))*1.*(z>1.66))*h*(y<.25),strp(z*13,.45)*(y>.1)*h,strp((x+y)*13,.4)*(z<.28)*(a>.62)*(y>-.35),nosemark(P,(0,-.79,1.50),(.09,.06,.05))*1.])
    carve(p,s_,[((0,-.77,1.30),(.012,.06,.07)),((.38,-.20,1.86),(.09,.06,.10))],b,[(.19,-.565,1.58)],eye=.058)
def z_rabbit():
    p,s_=sit((0,-.20,1.36),(.41,.39,.37),.95,.11);p+=[E_((0,-.54,1.28),(.17,.12,.12)),E_((0,.74,.42),(.17,.16,.17))];s_+=[((.17,-.08,1.98),(.115,.085,.42),(.10,.16,0),.05),((.09,-.58,1.25),(.10,.09,.08),None,.03)];carve(p,s_,[((.175,-.185,2.02),(.055,.06,.30)),((0,-.68,1.22),(.012,.05,.05))],lambda P:nosemark(P,(0,-.665,1.325),(.055,.05,.035)),[(.215,-.50,1.44)],eye=.058)
def z_dragon():
    """똬리를 틀고 고개를 든 아기 용"""
    a=np.linspace(0,3.1*PI,44);q=np.linspace(0,1,44);C=np.r_[np.c_[(.78-.34*q)*np.cos(a+2.2),.10+(.72-.30*q)*np.sin(a+2.2),.17+.50*q**1.7],bez([((.44)*math.cos(a[-1]+2.2),.10+.42*math.sin(a[-1]+2.2),.72),(.36,.52,1.02),(0,.42,1.30),(0,-.02,1.58)],14)[1:]];r=np.interp(np.arange(len(C)),[0,6,22,44,56],[.05,.13,.225,.215,.20])
    p=[E_(tuple(c),(w,)*3) for c,w in zip(C,r)]+[E_((0,-.18,1.76),(.33,.33,.29)),E_((0,-.52,1.69),(.215,.24,.15))]
    s_=chain([(.13,-.02,1.98),(.18,.06,2.14),(.24,.14,2.26),(.25,.10,2.44)],.060,.026,12,.02)+chain([(.20,.10,2.18),(.27,.02,2.24),(.33,-.03,2.28),(.36,-.06,2.36)],.042,.022,8,.02)+chain([(.15,-.70,1.70),(.28,-.80,1.70),(.38,-.72,1.62),(.46,-.76,1.72)],.026,.012,14,.015)+[((.10,-.71,1.76),(.075,.055,.055),None,.03),((.35,.02,1.76),(.17,.06,.10),(0,.5,-.4),.04),((.30,-.44,.92),(.09,.17,.08),(-.3,0,-.3),.05),((.34,-.58,.94),(.09,.055,.05),None,.03)]
    def b(P): i=np.argmin(((P[:,None]-C[None])**2).sum(2),1);d=P-C[i];up=d[:,2]/(np.linalg.norm(d,axis=1)+1e-6);return ((np.abs((i/2.6)%2-1)<(up-.35)*.9)*(P[:,2]<1.45))*.7
    carve(p,s_,[((0,-.68,1.625),(.24,.14,.014))],b,[(.195,-.435,1.86)],k=.05,res=.024,eye=.060)
def z_snake():
    a=np.linspace(0,4.2*PI,64);R=np.interp(a,[0,a[-1]],[.78,.40]);z=np.interp(a,[0,2*PI,4*PI,a[-1]],[.17,.20,.52,.62]);C=np.r_[np.c_[R*np.cos(a+.8),.05+R*np.sin(a+.8)*.92,z],bez([(.40*math.cos(a[-1]+.8),.05+.37*math.sin(a[-1]+.8),.66),(.30,.42,.98),(0,.35,1.20),(0,-.02,1.52)],16)];r=np.interp(np.arange(len(C)),[0,8,30,64,79],[.05,.14,.20,.19,.155]);p=[E_(tuple(q),(w,)*3) for q,w in zip(C,r)]+[E_((0,-.14,1.62),(.25,.30,.17)),E_((0,-.36,1.58),(.17,.18,.11))]
    def b(P): i=np.argmin(((P[:,None]-C[None])**2).sum(2),1);d=P-C[i];up=d[:,2]/(np.linalg.norm(d,axis=1)+1e-6);return ((np.abs((i/3.2)%2-1)<(up-.25)*.95)*(P[:,2]<1.52))*.85
    carve(p,[],[((0,-.50,1.545),(.17,.12,.014)),((.06,-.545,1.62),(.018,.03,.016))],b,[(.165,-.31,1.70)],k=.05,res=.028,eye=.050)
def z_horse():
    p,s_=sit((0,-.40,1.66),(.24,.30,.29),1.,.12);p+=[E_((0,-.12,1.32),(.24,.30,.42),(.35,0,0)),E_((0,-.68,1.46),(.175,.25,.17),(.75,0,0)),E_((0,-.82,1.32),(.155,.14,.13))]+[E_((0,.06+.09*i-.02*i*i,1.92-.17*i),(.075,.13,.13)) for i in range(5)]+[E_((0,-.36,1.96),(.085,.15,.09))]+[E_((.02*i,.76+.05*i,.70-.11*i),(.12,.11,.15)) for i in range(5)];s_+=[((.13,-.26,2.02),(.065,.055,.16),(0,.15,0),.03)]
    carve(p,s_,[((.075,-.935,1.36),(.03,.05,.035)),((0,-.93,1.25),(.14,.07,.014))],lambda P:((np.abs(P[:,0])<.10)&(P[:,2]>1.12)&(P[:,1]>np.maximum(0,.36-.42*(P[:,2]-1.12))))*.75+((P[:,1]>.78)*(P[:,2]<.85))*.7,[(.200,-.555,1.73)],k=.08,eye=.048)
def z_sheep():
    p,s_=sit((0,-.40,1.34),(.25,.30,.29),1.0,.105);p+=[E_((0,-.62,1.24),(.165,.16,.15))]
    for i in range(70):                                              # 뭉게뭉게 털
        z=1-2*(i+.5)/70;a=i*2.4;q=math.sqrt(1-z*z);c=(.50*q*math.cos(a),.24+.56*q*math.sin(a),.80+.62*z)
        if c[2]>.28: p.append(E_(c,(.155,)*3))
    p+=[E_(c,(.125,)*3) for c in ((0,-.34,1.66),(-.15,-.28,1.64),(.15,-.28,1.64),(0,-.18,1.70),(-.11,-.12,1.62),(.11,-.12,1.62))];s_+=[((.33,-.32,1.40),(.17,.07,.09),(0,.35,-.2),.04)]+[((.27+.13*math.cos(t),-.12-.03*t,1.55+.13*math.sin(t)),(.068-.006*t,)*3,None,.03) for t in np.linspace(.6,5.2,9)]
    carve(p,s_,[((.05,-.765,1.29),(.02,.04,.022)),((0,-.76,1.19),(.09,.05,.012))],None,[(.155,-.625,1.42)],k=.035,eye=.045)
def z_monkey():
    p=[E_((0,.20,.66),(.42,.44,.62)),E_((0,.02,1.02),(.33,.32,.36)),E_((0,-.10,1.58),(.41,.38,.38)),E_((0,-.40,1.46),(.23,.17,.17)),E_((0,-.36,1.66),(.27,.12,.13))]+[E_(tuple(q),(.075,)*3) for q in bez([(0,.62,.12),(.80,1.0,.08),(1.05,.35,.60),(.80,.30,1.02)],16)];s_=[((.44,-.08,1.58),(.09,.12,.15),None,.03),((.40,-.02,.92),(.12,.13,.30),(.3,-.25,0),.07),((.34,-.28,.70),(.10,.24,.10),(.4,0,.3),.07),((.19,-.45,.76),(.11,.10,.09),None,.05),((.38,-.10,.34),(.19,.36,.24),(-.35,0,-.2),.08),((.40,-.42,.10),(.13,.25,.10),None,.05)]
    def b(P): x,y,z=P.T;a=np.abs(x);fc=(((a-.12)/.17)**2+((z-1.62)/.17)**2<1)|((a/.24)**2+((z-1.45)/.16)**2<1);return (z>1.22)*(y<.45)*(~(fc&(y<-.28)))*(a<.40)*.62
    carve(p,s_,[((.05,-.565,1.53),(.018,.04,.018)),((0,-.57,1.42),(.13,.05,.013)),((.46,-.20,1.58),(.05,.07,.085))],b,[(.125,-.475,1.66)],eye=.050)
def z_rooster():
    p=[E_((0,.12,.86),(.40,.58,.44)),E_((0,-.24,1.12),(.30,.32,.42),(.2,0,0)),E_((0,-.36,1.55),(.21,.22,.30)),E_((0,-.40,1.78),(.215,.235,.20)),E_((0,-.68,1.75),(.055,.15,.055)),E_((0,-.62,1.55),(.055,.06,.12)),E_((0,.02,.34),(.24,.30,.22)),E_((0,.02,.07),(.52,.56,.15))]+[E_((0,-.62+.13*i,2.00+.055*math.sin(i*.9)),(.045,.095,.125-.012*i)) for i in range(5)]
    for i,(h,l) in enumerate(((1.95,.98),(1.75,1.10),(1.52,1.14),(1.28,1.08))): p+=[E_(tuple(q),(.055+.03*math.sin(j/9*PI),.10,.10)) for j,q in enumerate(bez([(0,.45,1.0-.06*i),(0,.62,h),(0,l-.15,h+.12),(0,l,h-.35)],10))]
    def b(P): x,y,z=P.T;a=np.abs(x);return np.maximum.reduce([((z>1.93)&(y<.10)&(a<.09))*.75,(a>.40)*strp(y*20+z*6,.35)*(z<1.2)*.8,strp(z*24+np.cos(np.arctan2(y+.3,x)*10)*1.2,.28)*(z<1.55)*(z>1.05)*(y<.1)*.7,((y>.60)&(z>.9))*strp(np.hypot(y-.3,z-.9)*24,.35)*.7])
    carve(p,[((.38,.16,.92),(.10,.40,.27),(-.15,0,.1),.04),((.42,.40,.86),(.07,.26,.14),(-.3,0,.1),.03),((.07,-.55,1.62),(.05,.05,.10),None,.03)],[((0,-.74,1.735),(.06,.12,.008))],b,[(.165,-.525,1.83)],k=.05,eye=.045)
def z_dog():
    p,s_=sit((0,-.22,1.46),(.41,.38,.38),1.0,.12);p+=[E_((0,-.58,1.34),(.19,.20,.15)),E_((0,-.77,1.41),(.075,.055,.055))]+[E_((.05+.17*math.cos(t),.76+.02*t,.62+.17*math.sin(t)),(.105-.006*t,)*3) for t in np.linspace(-1.6,3.6,11)];s_+=[((.40,-.14,1.60),(.095,.15,.25),(0,-.28,0),.035)];carve(p,s_,[((0,-.76,1.30),(.012,.06,.06)),((0,-.72,1.25),(.13,.09,.013))],lambda P:nosemark(P,(0,-.815,1.425),(.08,.06,.05)),[(.185,-.525,1.56)],eye=.052)
def z_pig():
    p,s_=sit((0,-.24,1.30),(.45,.42,.41),1.18,.14);p+=[E_((0,-.66,1.24),(.18,.13,.145)),E_((0,-.75,1.24),(.165,.05,.135))]+[E_((.06*math.cos(t*2),.76+.02*t,.62+.07*math.sin(t*2)),(.045,)*3) for t in np.linspace(0,3.6,9)];s_+=[((.29,-.30,1.68),(.15,.07,.19),(.5,.35,0),.05)];carve(p,s_,[((.062,-.80,1.25),(.032,.06,.048)),((0,-.66,1.06),(.15,.10,.014))],None,[(.21,-.575,1.42)],eye=.052)
for _k in Z_KO: OBJ['zodiac_'+_k]=dict(fn=globals()['z_'+_k],ko=Z_KO[_k]+'띠 나무 조각',yaw=-28,el=12,ev=0.)
@obj('열두 띠 나무 조각 한 벌',-8,20)
def zodiac_all():
    for i,n in enumerate(Z_KO):
        with grp(((i%4-1.5)*.105,.115-(i//4)*.115,0),(0,0,.12*(1.5-i%4))): globals()['z_'+n]()
# ---------- 신라(2027-01-01 아침 편)
@obj('비단 치마(붉은 주름치마)',10,6)
def silk_chima():
    s=pl('비단',hx('b3222f'),.34,.25,0,.12,sheen=.6);b=pl('비단단',hx('1f3f78'),.34,.25,0,.10,sheen=.6);w=pl('말기',hx('f3ead6'),.6,.1,0,.06);g=gold()
    def sk(z0,z1,off=0.):
        def fn(U,V):
            z=z0+(z1-z0)*V;a=2*PI*U;k=1-z/.90;R=.115+.27*np.maximum(k,0)**.62;R=R+(.006+.017*np.maximum(k,0))*np.sin(26*a+.7*np.sin(3*a))+off;zz=z+.012*np.maximum(k,0)*np.sin(5*a+1);return np.c_[R*np.sin(a),-R*np.cos(a)*.82,zz]
        return fn
    grid(sk(.10,.90),s,500,60,.002);grid(sk(.02,.105,.001),b,500,12,.002);grid(sk(.100,.110,.005),g,500,4,.002)
    a=np.linspace(0,2*PI,97)[:-1];o=lat([(.112,.885),(.122,.89),(.122,.975),(.112,.98)],w,seg=96,sc=(1,.82,1))
    for x,l,r in ((-.012,.34,-.10),(.020,.27,.13)):
        def rb(U,V,x=x,l=l,r=r): z=.93-l*(1-V);t=(1-V);return np.c_[x+r*.55*t+(U-.5)*.036,-.108-.17*t**.62-.010*np.sin(t*7),z]
        grid(rb,w,6,40,.002)
    for q in (-1,1): torus(.030,.011,w,(q*.034,-.112,.932),(0,q*.35,0),40,1.25,.62)
    ball((0,-.120,.932),(.015,.012,.015),w)
@obj('신라 금관',12,8)
def silla_crown():
    g=pl('금판',(.83,.55,.13),.27,0,0,.08,1.,sc=80);j=pl('곡옥',hx('2f8f5b'),.18,.7,0,.12);R=.095
    lat([(R,0),(R+.0025,.0005),(R+.0025,.0445),(R,.045)],g,seg=96)
    for z in (.004,.041): torus(R+.0025,.0016,g,(0,0,z),(PI/2,0,0),96)
    def jade(p,s=1.):
        ball(p,.0052*s,j);t=np.linspace(0,1,10);rod(np.c_[p[0]+.0045*s*np.sin(t*2.6),0*t+p[1],p[2]-.013*s*t],.0040*s*(1-.72*t),j,10)
    def bar(x,z,w,h): slab(w,h,.0020,.0008,g,e=.0005,loc=(x,-.0012 if w>h else 0,z))
    for A in (-52,0,52):                                            # 앞의 出 자 세움 장식 셋
        a=math.radians(A)
        with grp((R*math.sin(a),-(R+.003)*math.cos(a),.040),(0,0,a)):
            bar(0,.075,.010,.150)
            for z in (.045,.082,.119):
                bar(0,z,.058,.009)
                for q in (-1,1): bar(q*.0265,z+.014,.008,.030);jade((q*.0265,-.004,z+.022),.8)
                ball((0,-.003,z-.012),(.0045,.0014,.0045),g)
            slab(.024,.024,.002,.001,g,e=.0005,loc=(0,-.0012,.156),rot=(0,PI/4,0));jade((0,-.004,.158))
    for A in (128,-128):                                            # 뒤의 사슴뿔 장식 둘
        a=math.radians(A);s=1 if A>0 else -1
        with grp((R*math.sin(a),-R*math.cos(a),.040),(0,0,0)):
            t=np.linspace(0,1,24);rod(np.c_[s*.045*t**1.4,0*t,.175*t],.0040,g)
            for k,(z,q) in enumerate(((.05,-1),(.085,1),(.12,-1))): x=s*.045*(z/.175)**1.4;u=np.linspace(0,1,14);rod(np.c_[x+s*q*.038*u**.6,0*u,z+.034*u],.0032,g);ball((x+s*q*.038,0,z+.036),.0055,g)
    for k in range(13): a=math.radians(-78+13*k);p=((R+.006)*math.sin(a),-(R+.006)*math.cos(a),.026);ball(p,(.0055,.0022,.0055),g) if k%2 else jade(p,.75)
    for s in (-1,1):                                                # 옆으로 늘어진 드리개
        x,y=s*(R+.003)*math.sin(math.radians(72)),-(R+.003)*math.cos(math.radians(72))
        for dx,n in ((0,11),(.010*s,8)):
            for k in range(n): ball((x+dx,y,-.006-.0095*k),(.0042,.0022,.0046),g)
            jade((x+dx,y,-.010-.0095*n),1.2)
@obj('만 원권 느낌 지폐 한 장',-10,10)
def one_bill(): bill(im_('지폐',bill_im(),.75,0,.08,.3),(0,0,.04),(-.25,.10,0),5,.010)
@obj('갓 쓴 도포 그림자(얼굴 없음)가 돈다발을 안음',-12,5)
def ghost_robe():
    c=pl('도포',hx('dfe6ee'),.7,.05,0,.08,sc=14,sheen=.5);tr=pl('도포단',hx('27324a'),.6,.1,0,.1);bk=pl('갓',hx('16151a'),.42,.3,0,.15,sc=60);dk=pl('속',hx('0d1020'),.95,0,0,.1)
    def body(U,V):
        a=2*PI*U;R=crv(V,[0,.25,.6,.85,.95,1],[.36,.31,.235,.215,.13,.075]);R=R*(1+.05*(1-V)**1.3*np.sin(11*a+1.3*np.sin(2*a)));return np.c_[R*np.sin(a),-R*np.cos(a)*.72,.05+V*1.05+.025*(1-V)**2*np.sin(5*a)]
    grid(body,c,260,90,.004)
    for s in (-1,1):                                                # 넓은 소매: 어깨에서 가슴 앞으로 모은 팔
        P=bez([(s*.17,0,.97),(s*.40,-.02,.80),(s*.38,-.20,.60),(s*.10,-.32,.66)],40);rod(P,np.linspace(.085,.125,40),c,28);torus(.118,.012,tr,tuple(P[-1]),(0,0,s*1.25),48);ball(tuple(P[-1]+np.array([-s*.012,.0,0])),(.02,.105,.105),dk)
    for s in (-1,1): grid(lambda U,V,s=s:np.c_[s*(.012+.085*V**1.1)+(U-.5)*.045,-.72*np.sqrt(np.maximum(crv(.55+.43*V,[0,.25,.6,.85,.95,1],[.36,.31,.235,.215,.13,.075])**2-(s*(.012+.085*V**1.1)+(U-.5)*.045)**2,1e-5))-.008,.05+1.05*(.55+.43*V)],tr,8,50,.003)
    ball((0,0,1.17),(.085,.08,.10),dk)                              # 얼굴은 비운다(그림자)
    lat([(.0001,1.215),(.085,1.215),(.30,1.205),(.305,1.209),(.30,1.213),(.098,1.226),(.088,1.232),(.076,1.375),(.070,1.383),(.0001,1.386)],bk,seg=128,sc=(1,.95,1))
    for s in (-1,1): rod(bez([(s*.085,-.03,1.21),(s*.085,-.09,1.12),(s*.045,-.125,1.05),(0,-.15,1.02)],20),.006,bk)
    m=im_('지폐',bill_im(),.75,0,.08,.3);ed=pl('지폐옆',hx('b9ccae'),.85,0,0,.2,sc=400);bd=solid('띠지','f1ead8',.75,.1,.3)
    for x,z,r,y in ((-.10,.80,.20,-.33),(.10,.81,-.22,-.33),(0,.88,.02,-.31),(-.01,.76,-.05,-.37)):
        with grp((x,y,z),(-.25,r,0),1.75): slab(.148,.068,.0165,.0008,ed,m,.0004);slab(.024,.0695,.0174,.001,bd,e=.0004)
@obj('방문 둘(왼쪽은 어둡고 오른쪽 창호문은 환함)',-8,4)
def two_doors():
    w=wood('문살',(.30,.125,.05),(.15,.055,.022),2.,.35);wl=pl('흙벽',hx('b99c78'),.9,0,0,.12,sc=9);pd=solid('꺼진창호','4b5568',.9,.08,.4);pg=im_('켜진창호',Image.new('RGB',(32,32),'#ffc65a'),.9,emit=2.1);st=steel('문고리',(.5,.45,.34),.3)
    B(2.5,.10,2.25,(0,.06,1.125),wl,.01);B(2.66,.20,.13,(0,0,2.29),w,.012);B(2.66,.34,.10,(0,-.06,.05),w,.012)
    for x in (-1.26,0,1.26): B(.13,.17,2.25,(x,0,1.125),w,.01)
    for x,p in ((-.63,pd),(.63,pg)):
        B(.98,.03,1.86,(x,-.005,1.08),p,.002)
        for q in (-.47,.47): B(.08,.07,1.92,(x+q,-.04,1.08),w,.006)
        for z in (.16,.56,2.02): B(1.0,.07,.08,(x,-.04,z),w,.006)
        B(.90,.045,.34,(x,-.03,.36),w,.006)
        for i in range(1,6): B(.022,.03,1.42,(x-.47+i*.94/6,-.045,1.29),w,.003)
        for i in range(1,8): B(.90,.026,.022,(x,-.052,.60+i*1.40/8),w,.003)
        torus(.040,.008,st,(x+(-.38 if x>0 else .38),-.095,1.02))
@obj('번호 여섯 개 칠한 복권 종이와 금화',-14,16)
def lotto_slip():
    im,d=canvas(900,1200,'fdf8ea');d.rectangle([0,0,900,190],fill='#d8483c');text(d,450,98,'행운의 번호',104,'fff6dc','ExtraBold');R=[4,11,17,23,30,38]
    for i in range(42):
        x,y=110+(i%7)*113,290+(i//7)*128;on=i+1 in R;d.rounded_rectangle([x-42,y-50,x+42,y+50],14,outline='#d8483c',width=5,fill='#2b2f3c' if on else '#fdf8ea');text(d,x,y,str(i+1),46,'ffffff' if on else 'c98078','Bold')
    d.line([(60,1060),(840,1060)],fill='#d8b9a0',width=5);text(d,450,1125,'꿈 덕일까?',74,'7a4a3a','ExtraBold');m=im_('복권',im,.7,.05,.04,.3)
    with grp((0,0,.17),(-.10,0,0)): grid(lambda U,V:np.c_[(U-.5)*.24,.008*np.sin(U*PI)+.004*np.sin(V*5),(V-.5)*.32],m,40,40,.0008)
    g=gold()
    for x,y,z,r in ((-.115,-.05,.030,.3),(.120,-.045,.030,-.35),(.075,-.075,.022,.15)): lat([(.0001,-.004),(.030,-.004),(.032,-.002),(.032,.002),(.030,.004),(.026,.004),(.025,.0025),(.0001,.0025)],g,(x,y,z),(PI/2-.1,0,r),72)
@obj('제사상(밥·국·과일·촛불)과 갓 그림자 사진틀',-10,17)
def jesa_sang():
    w=wood('제상',(.24,.085,.035),(.11,.038,.016),2.,.28);br=pl('유기',(.74,.52,.20),.25,0,0,.06,1.,sc=70);rice=mat('메',(.86,.84,.78),.5,sss=.12);so=pl('탕',hx('a8703a'),.25,.7,0,.2)
    B(1.30,.74,.045,(0,0,.34),w,.012);B(1.16,.60,.05,(0,0,.30),w,.006)
    for x in (-.56,.56):
        for y in (-.28,.28): B(.07,.07,.31,(x,y,.155),w,.012)
    T=.3625;dish=[(.0001,.030),(.030,.030),(.034,.0),(.040,.001),(.036,.034),(.095,.046),(.100,.052),(.094,.053),(.0001,.040)]
    def d_(x,y): lat(dish,br,(x,y,T),seg=72)
    def bw(x,y,mt,top): lat([(.0001,0),(.045,0),(.048,.006),(.082,.045),(.088,.085),(.084,.086),(.078,.05),(.0001,.03)],br,(x,y,T),seg=72);lat([(.0001,top),(.05,top-.012),(.081,.070)],mt,(x,y,T),seg=72)
    bw(-.16,-.20,rice,.125);bw(.10,-.20,so,.076)
    for x,col,n in ((-.47,'b3262b',7),(.47,'e2a33a',7),(-.25,'e0701f',7)):   # 사과·배·감
        d_(x,.05 if abs(x)>.4 else .06);f=pl('과일'+col,hx(col),.3,.5,0,.18,sc=22)
        for k in range(n):
            a=k*PI/3;r=.052 if k<6 else 0;z=T+.085 if k<6 else T+.150;ball((x+r*1.05*math.cos(a),.055+r*1.05*math.sin(a),z),(.037,.037,.034),f);rod([(x+r*1.05*math.cos(a),.055+r*1.05*math.sin(a),z+.028),(x+r*1.05*math.cos(a)+.004,.055+r*1.05*math.sin(a),z+.048)],.0022,w)
    d_(.26,.06);yk=pl('약과',hx('9a5a22'),.28,.6,0,.2)
    for k in range(9): a=k*PI/2+.4;lat([(.0001,0),(.030,0),(.033,.006),(.031,.018),(.0001,.020)],yk,(.26+.042*math.cos(a)*(k<8),.06+.042*math.sin(a)*(k<8),T+.045+.021*(k//4)),seg=24)
    wx=mat('초',(.85,.80,.68),.4,sss=.2);fl=im_('불꽃',Image.new('RGB',(16,16),'#ffb53a'),.9,emit=6.)
    for x in (-.50,.50):
        lat([(.0001,0),(.050,0),(.052,.008),(.014,.02),(.012,.10),(.034,.115),(.034,.122),(.0001,.122)],br,(x,.27,T),seg=48);lat([(.0001,0),(.017,0),(.017,.16),(.012,.166),(.0001,.163)],wx,(x,.27,T+.12),seg=32);lat([(.0001,0),(.009,.014),(.010,.024),(.005,.046),(.0001,.062)],fl,(x,.27,T+.287),seg=24)
    im,d=canvas(600,760,'c9c3b2');d.ellipse([90,80,510,620],fill='#d9d4c5');d.pieslice([70,470,530,1100],180,360,fill='#ece8dc');d.polygon([(300,640),(235,500),(365,500)],fill='#b9b2a0');d.ellipse([205,255,395,530],fill='#5d5a58');d.ellipse([110,262,490,322],fill='#1c1b1f');d.rounded_rectangle([212,120,388,295],22,fill='#1c1b1f');d.line([(215,310),(262,520)],fill='#1c1b1f',width=7);d.line([(385,310),(338,520)],fill='#1c1b1f',width=7)
    with grp((0,.30,T+.27),(-.10,0,0)):
        fm=pl('사진틀',hx('17161a'),.3,.5,.2,.1);slab(.40,.49,.03,.008,fm,e=.004);slab(.325,.415,.006,.002,fm,im_('사진',im,.5,.2),.001,(0,-.016,0))
if __name__=='__main__': print(len(OBJ),'개');[print(f'{k:16s}{v["ko"]}') for k,v in OBJ.items()]
