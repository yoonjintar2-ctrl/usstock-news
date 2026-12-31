"""손에 드는 물건: prop=(이름, 손 번호 0 오른손/1 왼손, 크기). 어느 캐릭터든 손 위치에 붙인다"""
from zoo import *
def box(w,d,h,r=.03,n=4):
    import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(w,d,h),verts=bm.verts);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=n,affect='EDGES');me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();return me
def ob(me,m,par,loc=(0,0,0)): o=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(o);me.materials.append(m);o.parent=par;o.location=loc;[setattr(p,'use_smooth',True) for p in me.polygons];return o
def make(k):
    e=empty('prop_'+k)
    if k in('phone','call'):
        ob(box(.42,.055,.80,.024),mat('폰',(.02,.022,.03),.18,coat=1,metal=.3),e);ob(box(.385,.012,.75,.005,2),mat('화면',(.55,.75,1),.05,coat=1,emit=1.6),e,(0,.030,0))
        for z in (.30,.20): ob(box(.07,.02,.07,.02),mat('렌즈',(.01,.01,.015),.05,coat=1),e,(.12,-.032,z))
        ob(box(.40,.045,.60,.02),mat('케이스',(.55,.06,.10),.5),e,(0,-.012,-.03))
    elif k=='money':
        m=mat('지폐',(.60,.50,.20),.7,bump=[('noise',40,.3,.01)]);r=np.random.default_rng(1)
        for i in range(9): o=ob(box(.78,.008,.38,.003,1),m,e,(.012*(i%3),-.03+.011*i,.01*(i%2)));o.rotation_euler=(0,r.uniform(-.05,.05)+.035*(i-4),0)
        ob(box(.10,.13,.40,.01),mat('띠',(.85,.80,.70),.7),e,(-.1,0,0));v,f=lathe([(.001,0),(.11,0),(.11,.006),(.001,.006)],40);o=add_mesh('c',v,f,mat('도장',(.42,.32,.10),.6),parent=e);o.rotation_euler=(math.pi/2,0,0);o.location=(.18,-.045,0)
    elif k=='cup':
        v,f=lathe([(.001,-.20),(.15,-.20),(.17,-.17),(.23,.18),(.235,.20),(.215,.20),(.20,.16),(.001,.15)],64);add_mesh('cup',v,f,mat('찻잔',(.80,.74,.62),.25,coat=.7),parent=e);v,f=lathe([(.001,.165),(.205,.165)],48);add_mesh('tea',v,f,mat('차',(.20,.07,.015),.05,coat=1),parent=e)
        a=np.linspace(-1.9,1.9,20);v,f=tube(np.c_[.21+.11*np.cos(a),0*a,.0+.11*np.sin(a)],np.full(20,.026),10);add_mesh('ha',v,f,mat('찻잔',(.80,.74,.62),.25,coat=.7),parent=e)
        v,f=lathe([(.219,.05),(.226,.05),(.232,.09),(.225,.09)],64);add_mesh('ln',v,f,mat('줄',(.05,.12,.35),.3,coat=.6),parent=e)
    elif k=='kimbap':
        v,f=lathe([(.001,-.09),(.19,-.09),(.205,-.075),(.205,.075),(.19,.09),(.001,.09)],56);o=add_mesh('김',v,f,mat('김',(.012,.022,.012),.5),parent=e);o.rotation_euler=(math.pi/2,0,0)
        v,f=lathe([(.001,0),(.182,0),(.182,.012),(.001,.016)],48);rm=mat('밥',(.88,.86,.78),.7,bump=[('noise',45,1,.03)])
        for s_ in (-1,1): o=add_mesh('밥',v,f,rm,parent=e);o.rotation_euler=(-s_*math.pi/2,0,0);o.location=(0,s_*.088,0)
        for (x,z),c,w in zip(((-.05,.04),(.05,.045),(.0,-.05),(-.07,-.04),(.07,-.03)),((.85,.55,.05),(.80,.22,.03),(.08,.30,.05),(.75,.20,.18),(.85,.75,.15)),(.05,.045,.05,.04,.04)): ob(box(w*1.5,.21,w*1.4,.012),mat('속',c,.5),e,(x,0,z))
    elif k in MORE: MORE[k](e)
    return e
# ---------- 2026-12-29 생활 물건. 손에 드는 것은 폰(.42×.80)과 같은 자, 바닥에 서는 것은 캐릭터 몸 단위
WOOD=lambda:mat('나무',(.30,.150,.062),.45,coat=.25,bump=[('noise',9,.25,.02)])
def cyl(e,p,r,m,seg=20): v,f=tube(np.array(p,float),np.full(len(p),r) if np.isscalar(r) else np.array(r,float),seg);return add_mesh('p',v,f,m,parent=e)
def ball(e,c,r,m): v,f=mesh_sdf(lambda P:ell(P,(0,0,0),r),[-1.25*x for x in r],[1.25*x for x in r],min(r)/7);o=add_mesh('p',v,f,m,parent=e);o.location=c;return o
def turn(e,prof,m,loc=(0,0,0),rot=None,seg=48): v,f=lathe(prof,seg);o=add_mesh('p',v,f,m,parent=e);o.location=loc;o.rotation_euler=rot or (0,0,0);return o
def ln(a,b,n=8): return np.array(a,float)+(np.array(b,float)-np.array(a,float))*np.linspace(0,1,n)[:,None]
def ringp(r,n=48,a0=0,a1=2*np.pi): a=np.linspace(a0,a1,n);return np.c_[r*np.cos(a),0*a,r*np.sin(a)]
def m_lens(e):
    cyl(e,ln((0,0,-.24),(0,0,.20)),.052,WOOD());g=mat('금테',(.75,.48,.16),.22,metal=1);cyl(e,ln((0,0,.20),(0,0,.27)),.04,g);cyl(e,ringp(.31)+[0,0,.57],.034,g,12);turn(e,[(.001,-.018),(.16,-.014),(.295,0),(.16,.014),(.001,.018)],mat('알',(.93,.98,1),.02,trans=1.),(0,0,.57),(math.pi/2,0,0))
def m_mirror(e):
    p=mat('거울테',(.62,.16,.20),.30,coat=.6);cyl(e,ln((0,0,-.26),(0,0,.20)),.055,p);cyl(e,ringp(.33)*[1,1,1.18]+[0,0,.60],.045,p,14);o=turn(e,[(.001,-.03),(.33,-.03),(.33,.006),(.001,.006)],p,(0,0,.60),(math.pi/2,0,0));o.scale=(1,1.18,1);o=turn(e,[(.001,.0),(.315,.0),(.315,.010),(.001,.012)],mat('거울면',(.86,.92,.96),.03,metal=1),(0,.006,.60),(-math.pi/2,0,0));o.scale=(1,1.18,1)
def m_mic(e): cyl(e,ln((0,0,-.42),(0,0,.24)),np.linspace(.055,.078,8),mat('마이크',(.03,.03,.035),.35,coat=.4));cyl(e,ln((0,0,.22),(0,0,.27)),.088,mat('은테',(.7,.7,.72),.25,metal=1));ball(e,(0,0,.37),(.135,.135,.14),mat('철망',(.55,.55,.57),.35,metal=.9,bump=[('noise',60,.8,.02)]))
def m_remote(e):
    ob(box(.22,.075,.80,.03),mat('리모컨',(.035,.037,.045),.4,coat=.3),e);b=mat('단추',(.60,.62,.66),.5);ob(box(.055,.03,.055,.012),mat('빨강단추',(.75,.03,.02),.4,emit=.15),e,(.055,.040,.33))
    for i in range(3):
        for j in range(4): ob(box(.042,.03,.042,.010),b,e,((i-1)*.062,.040,.17-j*.075))
    turn(e,[(.001,0),(.07,0),(.07,.018),(.001,.02)],b,(0,.036,-.22),(-math.pi/2,0,0))
def m_envelope(e):
    w=mat('봉투',(.86,.83,.76),.75);ob(box(.46,.035,.92,.008,2),w,e,(0,0,.20));ob(box(.47,.040,.10,.008,2),mat('띠지',(.62,.045,.04),.5),e,(0,0,.12));o=ob(box(.30,.010,.30,.004,2),mat('뚜껑',(.76,.73,.66),.75),e,(0,.018,.56));o.rotation_euler=(0,math.pi/4,0);o.scale=(1,1,1)
def m_towel(e):
    m=mat('수건',(.42,.62,.60),.95,sheen=.6,bump=[('noise',120,.7,.02)]);x=np.linspace(-.22,.22,16);z=np.linspace(-.30,.26,20);X,Z=np.meshgrid(x,z,indexing='ij');Y=.035*np.sin(X*17+Z*3)+.03*np.sin(Z*11);v=np.concatenate([np.c_[X.ravel(),(Y+o).ravel(),Z.ravel()] for o in (.022,-.022)]);n=16*20;f=[]
    for i in range(15):
        for j in range(19): a=i*20+j;f+=[(a,a+1,a+21,a+20),(n+a,n+a+20,n+a+21,n+a+1)]
    B_=[i*20 for i in range(16)]+[15*20+j for j in range(1,20)]+[i*20+19 for i in range(14,-1,-1)]+[j for j in range(18,0,-1)];f+=[(B_[i],B_[(i+1)%len(B_)],n+B_[(i+1)%len(B_)],n+B_[i]) for i in range(len(B_))];add_mesh('p',v,f,m,parent=e)
def m_water(e): turn(e,[(.001,-.24),(.13,-.24),(.165,.22),(.150,.22),(.118,-.20),(.001,-.20)],mat('유리',(.86,.95,1),.03,trans=.9));turn(e,[(.001,-.19),(.118,-.19),(.139,.08),(.001,.08)],mat('물잔물',(.55,.80,.95),.03,trans=.6))
def m_rag(e): v,f=mesh_sdf(lambda P:ell(P,(0,0,0),(.34,.26,.085))-.03*np.sin(P[:,0]*21)*np.cos(P[:,1]*17),(-.45,-.36,-.16),(.45,.36,.16),.022);add_mesh('p',v,f,mat('걸레',(.30,.42,.50),.95,sheen=.4,bump=[('noise',70,.7,.02)]),parent=e)
def m_stick(e): cyl(e,ln((0,0,0),(0,0,.95),14),np.linspace(.026,.040,14),WOOD());cyl(e,ln((0,0,.93),(0,0,1.0)),.062,mat('손잡이',(.07,.035,.02),.5));cyl(e,ln((0,0,0),(0,0,.03)),.040,mat('고무',(.02,.02,.02),.7))
def m_vacuum(e):
    r=mat('청소기',(.60,.05,.045),.28,coat=.7);g=mat('회색관',(.42,.43,.46),.35,metal=.5);d=mat('검정',(.03,.03,.035),.5);cyl(e,ln((0,0,.03),(0,0,.98),10),.040,g);ob(box(.80,.34,.055,.02),d,e,(0,-.06,.020));cyl(e,ln((0,0,.60),(0,0,.84),6),[.05,.12,.135,.135,.12,.05],r);cyl(e,ln((0,0,.92),(0,0,1.0)),.055,d)
def m_table(e):
    w=mat('상',(.20,.045,.022),.28,coat=.7);ob(box(1.36,.92,.055,.02),w,e);cyl(e,np.array([(x*.68,y*.46,.03) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]),.022,w,8)
    for x in (-.52,.52):
        for y in (-.32,.32): ob(box(.09,.09,.24,.02),w,e,(x,y,-.13))
    c=mat('사기',(.80,.77,.70),.22,coat=.7);bowl=[(.001,.0),(.075,.0),(.09,.02),(.165,.13),(.155,.13),(.09,.05),(.001,.05)]
    for (x,y,s_),(col,h) in zip(((-.36,-.20,1.05),(.0,-.20,1.05),(.38,-.22,.80),(.36,.16,.9),(-.02,.18,.85),(-.38,.18,.8)),(((.90,.88,.82),.17),((.50,.13,.03),.105),((.62,.05,.02),.12),((.75,.50,.10),.12),((.09,.22,.04),.13),((.36,.17,.07),.12))): o=turn(e,bowl,c,(x,y,.03));o.scale=(s_,)*3;ball(e,(x,y,.03+h*s_*.62),(.135*s_,.135*s_,.075*s_ if h<.16 else .11*s_),mat('찬',col,.6,bump=[('noise',26,.9,.03)]))
def m_stool(e):                                            # 높이 1 로 만들고 앉은 높이만큼 세로로 늘인다
    w=WOOD();turn(e,[(.001,.86),(.95,.86),(1.0,.90),(1.0,.96),(.95,1.0),(.001,1.0)],w);turn(e,[(.001,.98),(.88,.98),(.93,1.01),(.86,1.05),(.001,1.06)],mat('방석',(.16,.26,.34),.9,sheen=.5,bump=[('noise',80,.5,.01)]))
    for a in (.8,2.35,3.95,5.5): cyl(e,ln((.62*math.cos(a),.62*math.sin(a),.88),(.86*math.cos(a),.86*math.sin(a),0)),.085,w)
def m_pillow(e): v,f=mesh_sdf(lambda P:(np.abs(P[:,0]/1.15)**3.2+np.abs(P[:,1]/.72)**3.2+np.abs((P[:,2]-.5)/.52)**2.2)**(1/2.6)*.6-.6,(-1.3,-.9,-.1),(1.3,.9,1.1),.05);add_mesh('p',v,f,mat('베개',(.80,.74,.66),.9,sheen=.3,bump=[('noise',5,.4,.04)]),parent=e)
BN=(64,40)
def m_blanket(e):
    a,b=BN;f=[(i*b+j,(i+1)*b+j,(i+1)*b+j+1,i*b+j+1) for i in range(a-1) for j in range(b-1)];v=np.c_[np.repeat(np.linspace(0,1,a),b),np.tile(np.linspace(0,1,b),a),np.zeros(a*b)];u,w=v[:,0]*8.5%1,v[:,1]*5.5%1;c=np.tile([.46,.30,.36],(a*b,1));c=np.where(((u<.5)^(w<.5))[:,None],c*.80,c);c=np.where((v[:,0]>.955)[:,None],[.80,.72,.62],c);o=add_mesh('p',v,f,mat('이불',rough=.92,attr='Col',sheen=.5,bump=[('noise',7,.35,.05)]),col=c,parent=e);m=o.modifiers.new('두께','SOLIDIFY');m.thickness=.10;m.offset=1;s_=o.modifiers.new('부드럽게','SUBSURF');s_.levels=1;s_.render_levels=1
def drape(e,P,Sc):
    """몸 위에 이불을 덮는다: 칸마다 가장 높은 살 + 두께, 가장자리는 바닥까지 흘러내린다"""
    from scipy.ndimage import gaussian_filter,maximum_filter
    o=e.children[0];a,b=BN;x0,x1=P[:,0].min()-.45*Sc,P[:,0].max()+.02*Sc;y0,y1=P[:,1].min()-.40*Sc,P[:,1].max()+.45*Sc;h=np.zeros((a,b));i=np.clip(((P[:,0]-x0)/(x1-x0)*(a-1)).round().astype(int),0,a-1);j=np.clip(((P[:,1]-y0)/(y1-y0)*(b-1)).round().astype(int),0,b-1);np.maximum.at(h,(i,j),P[:,2]+5.2);h=maximum_filter(h,5);h=gaussian_filter(h,1.6,mode='nearest');h=np.maximum(h,gaussian_filter(h,3.,mode='nearest'))+.10*Sc
    X=np.linspace(x0,x1,a)[:,None]*np.ones(b);Y=np.linspace(y0,y1,b)[None]*np.ones((a,1));h+=.035*Sc*np.sin(X*3.1/Sc+Y*2.2/Sc)*np.clip(h,0,1);e.matrix_world=Matrix.Translation((0,0,-5.2));setv(o,np.stack([X,Y,h],-1).reshape(-1,3))
def m_bubble(e): ball(e,(0,0,0),(.17,.17,.19),mat('콧방울',(.80,.93,1),.02,trans=.92,coat=1))
def m_cuff(e): turn(e,[(1.0,-.42),(1.13,-.40),(1.17,0),(1.13,.40),(1.0,.42)],mat('커프',(.07,.13,.27),.8,bump=[('noise',90,.5,.02)]),seg=40);turn(e,[(1.15,-.08),(1.185,-.07),(1.185,.07),(1.15,.08)],mat('커프띠',(.70,.72,.74),.6),seg=40)
def m_desk(e):
    w=WOOD();ob(box(1.7,.85,.09,.02),w,e,(0,0,.95))
    for x in (-.74,.74):
        for y in (-.32,.32): ob(box(.10,.10,.95,.015),w,e,(x,y,.47))
def m_monitor(e):
    b=ob(box(.72,.50,.30,.06),mat('혈압계',(.78,.78,.76),.4,coat=.3),e,(0,0,.16));b.rotation_euler=(.42,0,0);s_=ob(box(.42,.36,.02,.02),mat('액정',(.32,.42,.34),.2,emit=.35),e,(-.08,-.055,.315));s_.rotation_euler=(.42,0,0);d=mat('글자',(.01,.012,.01),.5)
    for z,w_ in ((.09,.26),(-.01,.22),(-.10,.14)): o=ob(box(w_,.045,.012,.004,1),d,e,(-.08,-.055+z*.9,.330+z*.42));o.rotation_euler=(.42,0,0)
    o=turn(e,[(.001,0),(.055,0),(.055,.03),(.001,.035)],mat('단추파랑',(.05,.20,.55),.4),(.24,-.06,.31));o.rotation_euler=(.42,0,0)
def m_pill(e): v,f=mesh_sdf(lambda P:(lambda x:np.sqrt((P[:,0]-x)**2+P[:,1]**2+P[:,2]**2)-.052)(np.clip(P[:,0],-.06,.06)),(-.14,-.08,-.08),(.14,.08,.08),.012);add_mesh('p',v,f,mat('알약',rough=.25,attr='Col',coat=.8),col=np.where(v[:,:1]>0,[.80,.10,.05],[.88,.85,.78]),parent=e)
def m_door(e):                                             # 왼쪽 모서리가 0, 오른쪽(+x)으로 뻗는 문짝. 높이는 몸 단위 6.9
    w=mat('문짝',(.36,.185,.085),.5,coat=.15,bump=[('noise',7,.25,.03)]);d=mat('문살',(.22,.105,.045),.5);ob(box(3.1,.18,6.9,.03),w,e,(1.55,0,3.45))
    for z,h in ((5.05,2.7),(1.75,2.5)): ob(box(2.1,.05,h,.03),d,e,(1.60,-.085,z))
    ball(e,(.32,-.20,3.35),(.13,.13,.13),mat('손잡이쇠',(.75,.55,.22),.25,metal=1))
def m_step(e): ob(box(2.5,.95,.56,.03),mat('계단',(.52,.47,.40),.8,bump=[('noise',14,.4,.02)]),e,(0,0,-.28));ob(box(2.5,.10,.05,.015),mat('계단코',(.30,.26,.21),.7),e,(0,-.43,.005))
def m_mat(e): ob(box(4.4,3.0,.06,.02),mat('방바닥깔개',(.40,.30,.16),.9,bump=[('noise',60,.4,.01)]),e,(0,0,.03))
def m_passbook(e):
    """통장: 겉장이 보는 사람 쪽(-y)"""
    import objects as OB
    im,d=OB.canvas(1000,680,'2f6f8f');d.polygon([(0,470),(1000,290),(1000,680),(0,680)],fill='#e9efe9');d.polygon([(0,470),(1000,290),(1000,335),(0,515)],fill='#e8b84a');OB.text(d,500,190,'통 장',230,'ffffff','ExtraBold')
    ob(box(.86,.050,.585,.010,2),mat('통장속지',(.80,.77,.68),.85),e);ob(box(.88,.012,.60,.006,2),mat('통장뒷장',(.045,.16,.24),.5,coat=.2),e,(0,.030,0));ob(box(.88,.012,.60,.006,2),mat('통장앞장',(.045,.16,.24),.5,coat=.2),e,(0,-.030,0))
    v=np.array([(-.43,-.0372,-.29),(.43,-.0372,-.29),(.43,-.0372,.29),(-.43,-.0372,.29)]);o=add_mesh('통장그림',v,[(0,1,2,3)],OB.im_('통장겉',im,.45,.3,.0),parent=e,smooth=False) if 'smooth' in add_mesh.__code__.co_varnames else add_mesh('통장그림',v,[(0,1,2,3)],OB.im_('통장겉',im,.45,.3,.0),parent=e)
    uv=o.data.uv_layers.new(name='UVMap');[setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
PSK=lambda:mat('배껍질',(.62,.36,.10),.55,coat=.25,bump=[('noise',70,.25,.006)]);PFL=lambda:mat('배속살',(.90,.78,.40),.38,sss=.25,coat=.35,bump=[('noise',26,.12,.004)])
def m_pearplate(e):
    """깎은 배 여섯 쪽과 포크 둘을 담은 접시"""
    v,f=lathe([(.001,0),(.30,0),(.33,.015),(.50,.085),(.515,.10),(.500,.108),(.33,.045),(.001,.036)],72);add_mesh('접시',v,f,mat('접시도자',(.10,.26,.36),.16,coat=.9),parent=e);v,f=lathe([(.462,.0925),(.482,.1015),(.487,.1050),(.467,.0965)],72);add_mesh('접시줄',v,f,mat('접시파랑',(.75,.72,.62),.25,coat=.7),parent=e)
    v,f=mesh_sdf(lambda P:smax(np.linalg.norm(P*np.array([1,1,1.05]),axis=1)-.27,smax(P@np.array([-.50,-.866,0]),P@np.array([-.50,.866,0]),.02),.03),(-.1,-.30,-.30),(.32,.30,.30),.012);fl=PFL()
    for i in range(6): a=i*math.pi/3+.2;o=add_mesh('배쪽',v,f,fl,parent=e);o.scale=(.78,.72,.72);o.rotation_euler=(math.pi/2-.25,.25,a+math.pi/2);o.location=(.235*math.cos(a),.235*math.sin(a),.150)
    st=mat('포크',(.62,.62,.62),.2,metal=1)
    for a,x in ((1.1,-.03),(2.0,.06)):
        c,q=math.cos(a),math.sin(a);cyl(e,[(x,0,.27),(x+.12*c,.12*q,.40),(x+.24*c,.24*q,.53)],.012,st,10);cyl(e,[(x+.22*c,.22*q,.51),(x+.32*c,.32*q,.62)],[.02,.028],mat('포크자루',(.70,.09,.10),.35,coat=.5),14)
def m_pear(e):
    """깎는 중인 배(왼손, +x)와 과도(오른손, -x), 늘어진 껍질"""
    g=empty('배',(.13,0,0),e);sf=lambda P:np.linalg.norm(P*np.array([1,1,1.08]),axis=1)-.235+.03*np.exp(-((P[:,0]**2+P[:,1]**2)/.004))*(P[:,2]>0)
    v,f=mesh_sdf(sf,(-.3,-.3,-.3),(.3,.3,.3),.012);k=v[f].mean(1)[:,2]>.02;add_mesh('배살',v,f[k],PFL(),parent=g);add_mesh('배겉',v*1.012,f[~k],PSK(),parent=g);cyl(g,[(0,0,.20),(.01,0,.27),(.03,0,.32)],.011,mat('배꼭지',(.13,.07,.03),.8),8)
    t=np.linspace(0,1,46);a=-2.2+t*5.2;r=np.where(t<.25,.238,.238-.10*(t-.25));P=np.c_[r*np.cos(a)-.05*t,r*np.sin(a)-.10*t,.03-.62*np.clip(t-.12,0,1)**1.15];w=.034;v=np.concatenate([P+np.array([0,0,w]),P-np.array([0,0,w])]);n=len(P);add_mesh('껍질',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],PSK(),parent=g).modifiers.new('두께','SOLIDIFY').thickness=.012
    st=mat('과도날',(.66,.67,.68),.13,metal=1);v=np.array([(-.02,-.235,.06),(-.34,-.25,.03),(-.34,-.25,.115),(-.05,-.235,.115)]);add_mesh('날',v,[(0,1,2,3)],st,parent=e).modifiers.new('두께','SOLIDIFY').thickness=.010;cyl(e,[(-.33,-.25,.072),(-.45,-.245,.066),(-.60,-.235,.055)],[.030,.038,.030],mat('과도자루',(.40,.045,.04),.35,coat=.5),18)
def m_dcap(e):
    import wardrobe as WD
    g=empty('벗은모자',(0,-.10,.16),e);g.rotation_euler=(.15,0,0);WD.capmesh(g,lambda t:.47+0*np.asarray(t,float),.30,.52)
MORE={k[2:]:f for k,f in list(globals().items()) if k.startswith('m_')}
#            손 기준 위치(손끝 -z, 손바닥 +y), 회전
AT=dict(call=((0,.33,-.30),(0,0,0)),phone=((0,.33,-.30),(0,0,0)),money=((0,.10,-.42),(0,0,0)),cup=((0,.20,-.36),(0,0,0)),kimbap=((0,.06,-.62),(0,0,0)))
def magpose(g,q,T,dt):
    """까치: act3 동작의 mag 값(까치만의 자세)과 의자·문 같은 딸린 물건"""
    m=dict(q.get('mag') or {});dr=m.pop('drop',None);dk=m.pop('dk',1.);tip=m.pop('tip',0.);g._p0({**q,**m} if m else q,T=T,dt=dt);bpy.context.view_layer.update();rt=g.root;Sc=g.sz.matrix_world.to_scale().x;rt.rotation_euler.x=tip;bpy.context.view_layer.update()
    if dr is not None and dk>0:
        o=g.g.body_;a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);G=np.array(o.matrix_world);z=(a.reshape(-1,3)@G[2,:3]+G[2,3]).min();rt.location.z+=dk*(-5.2+dr*Sc-z)/Sc;bpy.context.view_layer.update()
    if not hasattr(g,'ex'): g.ex={}
    for e in g.ex.values(): [setattr(c,'hide_render',True) for c in e.children]
    Q=g.sz.matrix_world;fl=lambda x,y,h=0:Vector((Q.translation.x,Q.translation.y,-5.2))+Q.to_quaternion()@Vector((x,y,h))*Sc
    cnt={}
    for u in q.get('ex') or ():
        k,a=u[0],u[1:]
        if k in('cuff','pill'): continue
        cnt[k]=cnt.get(k,0)+1;kk=(k,cnt[k])
        if kk not in g.ex: g.ex[kk]=make(k)
        e=g.ex[kk];[setattr(c,'hide_render',False) for c in e.children];R=Q.to_quaternion().to_matrix().to_4x4()
        if k=='stool': e.matrix_world=Matrix.Translation(fl(0,.05))@R@Matrix.Diagonal((Sc,Sc,Sc*(dr or 1.2)+.06,1))
        elif k=='pillow':
            c=g.hd.matrix_world@Vector((0,0,.1));e.matrix_world=Matrix.Translation((c.x,c.y+.1,-5.2))@R@Matrix.Diagonal((Sc*1.05,Sc*1.05,max(.2,(c.z+5.2)-.80*Sc),1))
        elif k=='step': Z=R@Matrix.Rotation(q.get('twist',0)-.46,4,'Z');e.matrix_world=Matrix.Translation(fl(0,0)+Z.to_3x3()@Vector((0,a[0]*1.3,0))*Sc+Vector((0,0,a[1]*1.3*Sc)))@Z@Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(Sc,4)
        elif k=='blanket': o=g.g.body_;b=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',b);b=b.reshape(-1,3);G=np.array(o.matrix_world);drape(e,b[b[:,2]<-1.9]@G[:3,:3].T+G[:3,3],Sc)
        elif k=='bubble': e.matrix_world=g.hd.matrix_world@Matrix.Translation((.10,-1.35,.05))@Matrix.Scale(max(.01,a[0]),4)
        else: x,y,rz,sc=a[:4];e.matrix_world=Matrix.Translation(fl(x,y,a[4] if len(a)>4 else 0))@R@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(Sc*sc,4)
    bpy.context.view_layer.update()
def wingprop(s,k,i,sc,S0):
    """까치: 날개 끝에 붙인다. 지팡이·청소기는 날개 끝에서 바닥까지, 상은 두 날개 사이"""
    G=s.g.root.matrix_world;Z=G.to_quaternion().to_matrix();h=[s.hand(j).matrix_world.translation.copy() for j in (0,1)];sd=(-1,1)[i];a=h[i]
    if k in('stick','vacuum'): b=a+Z@Vector((sd*.12,-.35,0))*S0;b.z=-5.2;d=a-b;L=d.length+.35*S0;d.normalize();x=(Z@Vector((0,1,0))).cross(d).normalized();return Matrix.Translation(b)@Matrix((x,d.cross(x),d)).transposed().to_4x4()@Matrix.Diagonal((S0*1.1,S0*1.1,L,1))
    if k=='table': return Matrix.Translation((h[0]+h[1])/2+Vector((0,-.30,.12))*S0)@Z.to_4x4()@Matrix.Scale(S0*sc*1.4,4)
    E=dict(remote=(-1.35,0,0),envelope=(-1.25,0,0),mic=(-.75,.3*-sd,0),rag=(0,0,0)).get(k,(0,0,0));return Matrix.Translation(a+Vector((-sd*.04,-.16,.10))*S0)@Z.to_4x4()@Euler(E).to_matrix().to_4x4()@Matrix.Scale(S0*sc*1.4,4)
CAST=[]                                                    # 한 장면에 나온 배우들(둘이 하는 동작이 상대 자리를 찾을 때)
class Props:
    def __init__(s,g):
        s.g=g;s.o={};CAST.append(g)
        if hasattr(g,'wg') and not hasattr(g,'_p0'): g._p0=g.pose;g.pose=lambda q,T=0.,dt=1/24:magpose(g,q,T,dt)
    def hand(s,i):
        if hasattr(s.g,'hobj'): return s.g.hobj(i)
        if hasattr(s.g,'arms'): return s.g.arms[i][2]
        c=np.asarray(s.g.wg[i]['F'][1]);n=len(c);p=c[int(n*.80)];d=p-c[int(n*.55)];d=Vector(d/np.linalg.norm(d))      # 까치: 날개 끝 쪽
        h=s.o2=getattr(s,'o2',None) or [empty('wt',(0,0,0),s.g.root) for _ in range(2)];z=-d;y=Vector((0,1,0));x=y.cross(z).normalized();y=z.cross(x);h[i].matrix_basis=Matrix.Translation(Vector(p))@Matrix((x,y,z)).transposed().to_4x4();bpy.context.view_layer.update();return h[i]
    def set(s,p):
        for e in s.o.values(): [setattr(c,'hide_render',True) for c in e.children]
        if not p: return
        k,i,sc=p[:3]
        if k not in s.o: s.o[k]=make(k)
        e=s.o[k];[setattr(c,'hide_render',False) for c in e.children];bpy.context.view_layer.update();h=s.hand(i).matrix_world;q=h.to_quaternion().to_matrix();loc,ro=AT.get(k,((0,.1,-.4),(0,0,0)));S0=h.to_scale().x;P=h.translation+q@(Vector(loc)*S0)
        if getattr(s.g,'pm',None): import grip;e.matrix_world=grip.prop_matrix(s.g);return
        ho=s.hand(1-i).matrix_world.translation
        if k in('cup','money'): P=(h.translation+ho)/2+Vector((0,-.34,.20) if k=='cup' else (-.05,-.26,.16))*S0
        elif k=='kimbap': P=h.translation+q@Vector((0,0,-.42))*S0+Vector((0,-.10,.16))*S0
        wing=hasattr(s.g,"wg")
        if k in MORE: e.matrix_world=wingprop(s,k,i,sc,S0);return
        if wing and k in('phone','call'):                    # 까치: 통화는 볼 옆에서 날개가 감싸고, 문자는 두 날개 끝으로 받친다
            Rg=s.g.root.matrix_world.to_quaternion();hh=[s.hand(j).matrix_world.translation.copy() for j in (0,1)]
            if k=='call': P=hh[0]+Vector((-.20,.10,.10))*S0;y=Vector((.80,.60,0));up=Vector((.10,.12,1))
            else: P=(hh[0]+hh[1])/2+Vector((-.02,-.10,.42))*S0;y=Vector((.15,1,.45));up=Vector((0,-.35,1))
            y.normalize();x=y.cross(up).normalized();up=x.cross(y);e.matrix_world=Matrix.Translation(P)@Matrix((x,y,up)).transposed().to_4x4()@Matrix.Scale(S0*sc*1.25,4);return
        if k in('phone','call'):                                   # 화면이 얼굴 쪽을 보게, 세워서 든다
            up=q@Vector((0,0,-1));up=(up+Vector((0,0,1.6))).normalized();y=Vector((0,1,0.25));x=y.cross(up).normalized();y=up.cross(x);M=Matrix((x,y,up)).transposed()
        elif k=='kimbap': M=Matrix.Rotation(.25,3,'Z')
        elif k=='money': M=Euler((-.35,0,.0)).to_matrix()
        else: M=Matrix.Identity(3)
        e.matrix_world=Matrix.Translation(P)@M.to_4x4()@Matrix.Scale(S0*sc*1.4,4)
