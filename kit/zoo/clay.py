"""clay.py 출력 이름[:옷] 동작@u,.. [각도,..] [q] : 렌더 없이 점찍기로 모양만 본다"""
import sys,os,time;Z=os.environ.get('ZOO',os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,Z);os.chdir(Z)
from zoo import *
import cv2,act,props3d,nature
Fur.update=lambda s,*a,**k:None
out,nmw,acts=sys.argv[1:4];ang=[float(x) for x in (sys.argv[4] if len(sys.argv)>4 else '0').split(',')];q=float(sys.argv[5]) if len(sys.argv)>5 else .06
zoom=float(os.environ.get('ZOOM','1'));cz=float(os.environ.get('CZ','-1.7'));cx=float(os.environ.get('CX','0'));ROW=[]
W,H=int(400),int(620);S=80*zoom
def draw(objs):
    zb=np.full(W*H,1e9);im=np.tile(np.array([178,200,214.]),(W*H,1));L=np.array([-.45,-.7,.55]);L/=np.linalg.norm(L)
    for o in objs:
        me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];me.calc_loop_triangles();n=len(me.loop_triangles)
        if not n: continue
        f=np.empty(n*3,'i');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3);a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];nr=np.cross(b-a,c-a);ar=np.linalg.norm(nr,axis=1);vn=np.zeros_like(v);[np.add.at(vn,f[:,k],nr) for k in range(3)];vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12
        ca=me.color_attributes.get('Col')
        if ca is not None: col=np.empty(len(v)*4,'f');ca.data.foreach_get('color',col);col=col.reshape(-1,4)[:,:3]
        else:
            m=me.materials[0];bs=m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None;c0=bs.inputs['Base Color'].default_value[:3] if bs else (.5,)*3;col=np.tile(np.array(c0),(len(v),1))
        k=np.clip(np.ceil(np.sqrt(ar)*S*1.5),1,24).astype(int)
        for kk in np.unique(k):
            t=np.where(k==kk)[0];uu=[(i/kk+.33/kk,j/kk+.33/kk) for i in range(kk) for j in range(kk-i)]
            U=np.array(uu);B=np.c_[1-U.sum(1),U]
            P=np.einsum('sb,tbk->tsk',B,v[f[t]]).reshape(-1,3);N=np.einsum('sb,tbk->tsk',B,vn[f[t]]).reshape(-1,3);C=np.einsum('sb,tbk->tsk',B,col[f[t]]).reshape(-1,3)
            x=((P[:,0]-cx)*S+W/2).astype(int);y=(H/2-(P[:,2]-cz)*S).astype(int);ok=(x>=0)&(x<W)&(y>=0)&(y<H);i=(y*W+x)[ok];d=P[ok,1];o_=np.argsort(-d,kind='stable');i,d=i[o_],d[o_];zz=zb.copy();np.minimum.at(zz,i,d);w=d<=zz[i]+1e-9;N=N[ok][o_][w];C=C[ok][o_][w];i=i[w];l=.30+.70*np.clip(N@L,0,1);im[i]=np.clip(np.clip(C,0,1)**.45*l[:,None]*290,0,255)[:,::-1];zb=zz
    return im.reshape(H,W,3).astype('uint8')
t0=time.time()
for x in nmw.split(','):
    nm,_,w=x.partition(':');reset();g=nature.make(nm,q,w or None,1.);PR=props3d.Props(g);o=[]
    for ac in acts.split(','):
        n,_,u=ac.partition('@');D=act.ACTS[n][0];T=D*float(u or .5)
        for i in range(4):
            tt=max(0,T-(3-i)/15);qq=act.base(tt,**getattr(act,n)(tt,D))
            for ai in ((0,) if i<3 else range(len(ang))):
                q2=dict(qq);q2['twist']=q2.get('twist',0)+math.radians(ang[ai]);g.pose(q2,T=tt,dt=1/15);PR.set(q2.get('prop') if .1<T<D-.05 else None);bpy.context.view_layer.update()
                if i==3:
                    r=[ob for ob in bpy.data.objects if ob.type=='MESH' and not ob.hide_render and len(ob.data.polygons)];im=draw(r);cv2.putText(im,f'{x} {n} {ang[ai]:.0f}',(6,20),0,.5,(20,20,20),1,16);o.append(im)
    ROW.append(np.hstack(o));print(x,round(time.time()-t0),flush=True)
cv2.imwrite(out,np.vstack(ROW),[1,90])
