"""오브제 창고(3D 소품) — 이름으로 불러 무대나 투명 배경에 놓는다. 단위 m, 실물 크기, 바닥 z=0, 앞면 -y
    import objects;objects.put('phone',(x,y,z),(0,0,.3),1.)      # 무대 위에 놓기(1.=실물 크기)
    python3 objshot.py phone 출력.webp                            # 투명 배경으로 크게 뽑기
이름·한글 이름·보는 각도는 OBJ 표. 상표·실제 지폐 도안·실제 화투 도안은 쓰지 않는다(모두 직접 그린 무늬)"""
from sets import *
from sets import _peony,_E,_arc,_poly
from PIL import Image,ImageDraw,ImageFont
import bmesh
OBJ={}
PI=math.pi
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
        slab(.0745,.157,.0082,.0105,bd,im_('화면'+kind,phone_ui(kind),.10,1.,emit=1.25),.0022);slab(.0785,.1605,.0078,.0125,cs,e=.0028,loc=(0,.0022,0))
        for z,h in ((.030,.024),(.004,.012)): B(.0016,.0035,h,(.0397,.001,z),cs,.0007)
        for z in (.056,.038): lat([(.0001,0),(.0075,0),(.0075,.0018),(.006,.0022),(.0001,.0022)],bd,(-.021,.006,z),(-PI/2,0,0),32)
@obj('휴대폰(모르는 전화)',18,8)
def phone_call(): phone('call','2f4a63')
@obj('휴대폰(잠금 화면 알림)',-18,8)
def phone_lock(): phone('lock','6a5a86')
def bill_im(s=0):
    """만 원권 '느낌'만: 초록 종이·흰 여백·둥근 꽃무늬. 실제 도안·글자·숫자 없음"""
    im,d=canvas(1180,544,'cfe0c4');S=np.zeros((544,1180),np.uint8)
    for k in range(34): cv2.polylines(S,[np.int32([(x,272+(60+k*5)*math.sin(x*.0125+k*.13+s)*math.cos(x*.0041)) for x in range(0,1181,6)])],False,255,1,cv2.LINE_AA)
    im.paste(Image.new('RGB',im.size,'#8db58a'),mask=Image.fromarray((S*.75).astype('uint8')));d.rectangle([26,26,1153,517],outline='#5f8f63',width=7);d.rectangle([42,42,1137,501],outline='#8fb78c',width=3)
    d.rectangle([60,60,230,483],fill='#e9efdf');d.ellipse([92,190,198,296],outline='#bccfb2',width=5)
    for r,c in ((170,'7fae7f'),(150,'dbe8d0'),(128,'6b9d70'),(110,'cfe0c4')): d.ellipse([850-r,272-r*1.15,850+r,272+r*1.15],fill='#'+c)
    for k in range(12): a=k*PI/6;d.ellipse([850+58*math.cos(a)-26,272+58*math.sin(a)-26,850+58*math.cos(a)+26,272+58*math.sin(a)+26],outline='#4f8357',width=6)
    flower(d,850,272,56,'5f9566','e6efd9',8)
    for x in (330,440,550): flower(d,x,410,34,'7dac7f','e6efd9');d.line([(x-40,460),(x+40,460)],fill='#6b9d70',width=6)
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
        with grp((.002,-.004,.062),(0,PI/2,0)): bills(6,.055)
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
    for s_ in (-1,1): ball((s_*.030,-.064,.113),(.0055,.004,.0065),k);ball((s_*.043,-.052,.093),(.010,.007,.0075),ch)
    t=np.linspace(0,1,40);rod(np.c_[.010*np.sin(t*11),.092+.022*t,.092+.010*np.cos(t*11)],np.linspace(.0045,.0025,40),m);g=gold('동전',(.70,.47,.16),.3);pr=[(.0001,0),(.0125,0),(.0132,.0006),(.0132,.0015),(.0125,.0021),(.0001,.0021)];lat(pr,g,(-.001,.010,.156),(0,PI/2,0),48);[lat(pr,g,p,r,48) for p,r in (((.078,-.075,0),(0,0,0)),((.086,-.068,.0021),(.05,0,0)),((-.082,-.070,0),(0,0,0)))]
#=PART2=
