import sys,importlib
from zoo import *
import act,cv2,props3d
nm,W=sys.argv[1],int(sys.argv[2]);names=sys.argv[3].split(',') if len(sys.argv)>3 else list(act.ACTS);m=importlib.import_module(nm);out=f'pv_{nm}';os.makedirs(out,exist_ok=True)
reset();stage(W,W*3//2,8);g=(getattr(m,'Char',None) or m.Tiger)(.4);PR=props3d.Props(g);bpy.context.scene.view_settings.exposure=.38
o=[]
r=cv2.imread(f'ref/{nm}.png');r=r if r is not None else np.zeros((3,2,3),'uint8');h=W*3//2;w=int(r.shape[1]*h/r.shape[0]);r=cv2.resize(r,(w,h))[:, :W];o.append(np.hstack([r,np.zeros((h,W-r.shape[1],3),'uint8')]))
for n in names:
    D=act.ACTS[n][0];T=D*.52
    for i in range(5): t=T-(4-i)/15;q=act.base(t,**getattr(act,n)(t,D));g.pose(q,T=t,dt=1/15)
    PR.set(q.get('prop'))
    p=f'/home/claude/zoo/{out}/{n}.png';shot(p);i=cv2.imread(p,-1);a=i[...,3:]/255.;o.append(cv2.putText((i[...,:3]*a+np.array([150,175,120])*(1-a)).astype('uint8').copy(),n,(6,18),0,.5,(0,0,0),1))
c=min(8 if W<300 else 4,len(o))
while len(o)%c: o.append(o[0]*0)
cv2.imwrite(f'{out}.jpg',np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]))
