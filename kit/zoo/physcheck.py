"""물리 점검기: python3 physcheck.py 이름[:옷] [동작,동작] → 문제 목록. 렌더 없이 모든 동작을 훑는다.
손손=두 손 파고듦, 손얼굴/팔얼굴/물건얼굴=머리 속으로 파고듦, 손몸/팔몸=몸통 파고듦, 팔=늘어남, 손목=꺾임(도), 발=바닥 뚫음/뜸, 튐=한 프레임에 손이 순간이동, 쥠=물건과 손바닥 틈"""
import sys
from zoo import *
import act,props3d,nature,grip
from mathutils.bvhtree import BVHTree
LIM=dict(손손=.07,손얼굴=.10,팔얼굴=.06,물건얼굴=.03,손몸=.12,팔몸=.10,팔=1.08,손목=72,발뚫음=.05,발뜸=.05,튐=1.5,쥠=.20)
def bvh(o,M):
    a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);v=np.c_[a.reshape(-1,3),np.ones(len(a)//3)]@np.array(M).T;return BVHTree.FromPolygons([tuple(x) for x in v[:,:3]],[tuple(p.vertices) for p in o.data.polygons])
def depth(T,P):
    d=0
    for p in P:
        c,n,i,r=T.find_nearest(Vector(p))
        if c is not None and r<.8 and (Vector(p)-c).dot(n)<0: d=max(d,r)
    return d
Fur.update=lambda s,*a,**k:None
def run(nm,acts=None,wear=None,q=.06):
    reset();g=nature.make(nm,q,wear,1.);PR=props3d.Props(g);B=g.B;bad={};HV=[];hm=max(grip.meshes(g.hd),key=lambda o:(len(o.data.vertices) if o.name.startswith(('head','hd','face')) else 0) or len(o.data.vertices)/1e6);T0=None
    for i in (0,1): v=grip.verts(g.hobj(i),g.hobj(i));HV.append(v[::max(1,len(v)//80)])
    hb=bvh(hm,np.eye(4));fz=B.p['fz']
    for n in acts or list(act.ACTS):
        D=act.ACTS[n][0];pre=None;R={k:(0,0) for k in LIM}
        for f in range(int(D*15)+1):
            t=f/15;qq=act.base(t,**getattr(act,n)(t,D));g.pose(qq,T=t,dt=1/15);PR.set(qq.get('prop') if t>.1 else None);bpy.context.view_layer.update();G=np.array(g.root.matrix_world);S=np.linalg.norm(G[:3,0]);Gi=np.linalg.inv(G);Hi=np.linalg.inv(np.array(g.hd.matrix_world));J=g.J;r={}
            W=[np.c_[HV[i],np.ones(len(HV[i]))]@np.array(g.hobj(i).matrix_world).T for i in (0,1)];ax,an=J['bend']['r'];pv=J['bend']['p'];ub=lambda P:pv+(P-pv)@nature.rm(ax,-an).T
            TT=[bvh(max(grip.meshes(g.hobj(i)),key=lambda o:len(o.data.vertices)),max(grip.meshes(g.hobj(i)),key=lambda o:len(o.data.vertices)).matrix_world) for i in (0,1)] if f%2==0 else None
            if TT:
                P0,P1=((w@Gi.T)[:,:3] for w in W);c=P1.mean(0)-P0.mean(0);ov=9
                for x_ in [(1,0,0),(0,1,0),(0,0,1),c]+[(a_,b_,c_) for a_ in (-1,0,1) for b_ in (-.6,0,.6) for c_ in (-.6,0,.6) if a_ or b_ or c_]: x_=np.array(x_,float);x_/=np.linalg.norm(x_);x_=x_ if x_@c>=0 else -x_;ov=min(ov,(P0@x_).max()-(P1@x_).min())
                r['손손']=min(depth(TT[1],W[0][:,:3])/S,max(0,ov))
            r['손얼굴']=max(depth(hb,(w@Hi.T)[:,:3]) for w in W);r['손몸']=max(max(0,-B.parts(ub((w@Gi.T)[:,:3]))[0].min()) for w in W)
            fa=[]
            for i,sd in ((0,-1),(1,1)):
                a=J['arm'][i];w=ub((Gi@np.array(g.hobj(i).matrix_world)[:,3])[:3]);fa.append(w-a['fd']*np.linspace(0,B.L1*.8,9)[:,None]);S1=B.S*[sd,1,1]+a['sh'];r['팔']=max(r.get('팔',0),np.linalg.norm(w-S1)/B.aL)
            r['팔몸']=max(max(0,-(B.parts(x)[0]-B.p['ra'][1]*.55).min()) for x in fa);rot_=nature.rm(ax,an);r['팔얼굴']=max(depth(hb,(np.c_[pv+(x-pv)@rot_.T,np.ones(9)]@G.T@Hi.T)[:,:3]) for x in fa)
            r['손목']=max(g.wr) if not qq.get('prop') else min(g.wr)
            a=np.empty(len(g.v)*3,'f');g.o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);lo=(a@G[2,:3]+G[2,3]).min()+5.2;r['발뚫음']=max(0,-lo);r['발뜸']=max(0,lo-max(0,qq.get('z',0))) if n not in('happy','cheer','dance','run','walk','sneak','clap','flutter','laugh') else 0
            p=[g.hobj(i).matrix_world.translation.copy() for i in (0,1)]
            if pre: r['튐']=max((x-y).length for x,y in zip(p,pre))/S
            pre=p;e=[PR.o[k] for k in PR.o if any(not c.hide_render for c in PR.o[k].children)]
            if e:
                v=grip.verts(e[0]);r['물건얼굴']=depth(hb,(np.c_[v[::7],np.ones(len(v[::7]))]@Hi.T)[:,:3]);gp=[]
                for i in (0,1):
                    c=(np.array(g.hobj(i).matrix_world)@np.array([0,g.hm[i][0]*.8,g.hm[i][1],1]))[:3];b=bvh(max(grip.meshes(e[0]),key=lambda o:len(o.data.vertices)),max(grip.meshes(e[0]),key=lambda o:len(o.data.vertices)).matrix_world);gp.append(b.find_nearest(Vector(c))[3]/S)
                r['쥠']=(max if qq['prop'][0] in('phone','cup','money') else min)(gp) if qq['gk']>.99 else 0
            for k,x in r.items():
                if x>R[k][0]: R[k]=(float(x),f)
        for k,(x,f) in R.items():
            if x>LIM[k]: bad.setdefault(k,[]).append((round(x,2),n,f))
    print('==',nm,wear or '','머리',hm.name)
    for k,l in bad.items(): print(' ',k,len(l),' '.join(f'{n}@{f}:{x}' for x,n,f in sorted(l,reverse=True)[:16]))
    if not bad: print('  문제 없음')
    return bad
if __name__=='__main__':
    nm,_,w=sys.argv[1].partition(':');run(nm,sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='all' else None,w or None)
