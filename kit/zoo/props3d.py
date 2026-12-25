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
    return e
#            손 기준 위치(손끝 -z, 손바닥 +y), 회전
AT=dict(call=((0,.33,-.30),(0,0,0)),phone=((0,.33,-.30),(0,0,0)),money=((0,.10,-.42),(0,0,0)),cup=((0,.20,-.36),(0,0,0)),kimbap=((0,.06,-.62),(0,0,0)))
class Props:
    def __init__(s,g): s.g=g;s.o={}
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
        e=s.o[k];[setattr(c,'hide_render',False) for c in e.children];bpy.context.view_layer.update();h=s.hand(i).matrix_world;q=h.to_quaternion().to_matrix();loc,ro=AT[k];S0=h.to_scale().x
        P=h.translation+q@(Vector(loc)*S0)
        if getattr(s.g,'pm',None): import grip;e.matrix_world=grip.prop_matrix(s.g);return
        ho=s.hand(1-i).matrix_world.translation
        if k in('cup','money'): P=(h.translation+ho)/2+Vector((0,-.34,.20) if k=='cup' else (-.05,-.26,.16))*S0
        elif k=='kimbap': P=h.translation+q@Vector((0,0,-.42))*S0+Vector((0,-.10,.16))*S0
        wing=hasattr(s.g,"wg")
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
