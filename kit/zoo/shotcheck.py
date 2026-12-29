"""촬영 전 점검(렌더 없음): python3 film.py 샷.json 번호 /tmp/x --check   ·   한 편 전체: python3 shotcheck.py 샷.json
실제 샷 그대로(상대를 보며 고개를 돌린 채) 모든 장을 훑는다. 발행인 지적(12/29: 손이 이마를 뚫고 나옴, 택시에서 토끼가 좌석 뒤에 숨음)이 다시 안 나가게.
손얼굴·팔얼굴=머리 속으로 들어간 깊이(머리 크기 대비), 가림=무대 물건에 가려진 얼굴 비율, 잘림=화면 밖으로 나간 얼굴 비율, 서로=남의 머리·손과 겹침"""
import sys,json,subprocess
from zoo import *
import grip
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as w2c
LIM=dict(손얼굴=.10,팔얼굴=.14,가림=.25,잘림=.12,서로=.12)
def tree(o):
    M=np.array(o.matrix_world);a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);v=a.reshape(-1,3)@M[:3,:3].T+M[:3,3];return BVHTree.FromPolygons([tuple(x) for x in v],[tuple(p.vertices) for p in o.data.polygons]),v
def headm(g): return max(grip.meshes(g.hd),key=lambda o:(len(o.data.vertices) if o.name.startswith(('head','hd','face')) else 0) or len(o.data.vertices)/1e6) if hasattr(g,'hobj') else None
def deep(T,P):
    d=0
    for p in P: d=max(d,grip.inside(T,p))
    return d
def isc(o,cs):
    while o.parent: o=o.parent
    return o in [g.sz for g in cs]
def run(k,sh,cs,go,N,sc):
    R={};cam=sc.camera;up=bpy.context.view_layer.update;st=[]
    def rec(key,x,f):
        if x>R.get(key,(0,0))[0]: R[key]=(float(x),f)
    dg=None
    for f in range(0,N,3):
        go(f);up();HD=[]
        for g in cs:
            if g.spec['c']=='magpie':
                hv=getattr(g.g,'hvc',g.g.hv)[::60];M=np.array(g.root.matrix_world);w_=hv@M[:3,:3].T+M[:3,3];HD.append((None,w_[w_[:,2]>w_[:,2].max()-.32*np.ptp(w_[:,2])],1.));continue      # 까치는 머리·몸이 한 덩어리: 위 3분의 1만 얼굴로 본다
            T,v=tree(headm(g));g.hbv=getattr(g,'hbv',None) or grip.headcol(g);HD.append((T,v[::max(1,len(v)//160)],float(np.ptp(v[:,2]))))
        for i,g in enumerate(cs):
            n=f"{g.spec['c']}·{g.spec['a']}";T,hv,S=HD[i]
            if T is not None:
                for j in (0,1):
                    hw=grip.verts(g.hobj(j));hw=hw[::max(1,len(hw)//90)];Hm=np.array(g.hd.matrix_world);Hi=np.linalg.inv(Hm);hs=np.linalg.norm(Hm[:3,0]);lo=lambda P:np.asarray(P)@Hi[:3,:3].T+Hi[:3,3];rec((n,'손얼굴'),deep(g.hbv,lo(hw))*hs/S,f)
                    c=np.array(g.hobj(j).matrix_world.translation);a=g.J['arm'][j];Mr=np.array(g.root.matrix_world);d=(Mr[:3,:3]@np.asarray(a['fd']));pts=c-d*np.linspace(.15,g.B.L1*.75,7)[:,None];rec((n,'팔얼굴'),deep(g.hbv,lo(pts))*hs/S,f)
                    for m,(T2,_,S2) in enumerate(HD):
                        if m!=i and T2 is not None: rec((n,'서로'),deep(T2,hw)/S2,f)
                for m,(T2,h2,S2) in enumerate(HD):
                    if m>i and h2 is not None: rec((n,'서로'),deep(T,h2)/S,f)
            uv=[w2c(sc,cam,Vector(p)) for p in hv[::3]];rec((n,'잘림'),np.mean([not(0<u.x<1 and 0<u.y<1) for u in uv]),f)
        if f%12==0:
            hid=[(o,o.hide_viewport) for g in cs for o in bpy.data.objects if o.type in('MESH','CURVES') and isc(o,cs)] if not st else st;st=hid
            for o,_ in hid: o.hide_viewport=True
            up();dg=bpy.context.evaluated_depsgraph_get();O=cam.matrix_world.translation
            for i,g in enumerate(cs):
                P=HD[i][1][::4];b=0
                for p in P: d=Vector(p)-O;h=sc.ray_cast(dg,O,d.normalized(),distance=max(.1,d.length-1.2));b+=bool(h[0]) and not h[4].name.startswith(('안개','창빛'))
                rec((f"{g.spec['c']}·{g.spec['a']}",'가림'),b/max(1,len(P)),f)
            for o,v in hid: o.hide_viewport=v
            up()
    bad=[(n,w,round(x,2),f) for (n,w),(x,f) in R.items() if x>LIM[w]]
    print(f"샷 {k} {sh['set']}",'문제: '+' · '.join(f'{n} {w} {x}({f}장째)' for n,w,x,f in bad) if bad else '통과',flush=True);return bad
if __name__=='__main__':
    S=json.load(open(sys.argv[1]));bad=0
    for k in ([int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(S))):
        r=subprocess.run([sys.executable,'film.py',sys.argv[1],str(k),'/tmp/sc','--check'],capture_output=True,text=True);L=[l for l in r.stdout.splitlines() if l.startswith('샷')];print(L[-1] if L else f'샷 {k} 점검 실패: '+r.stderr[-300:],flush=True);bad+=not L or '통과' not in L[-1]
    print('점검 끝, 문제 있는 샷',bad);sys.exit(1 if bad else 0)
