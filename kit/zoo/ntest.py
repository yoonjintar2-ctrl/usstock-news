"""새 몸 확인: python3 nt.py 출력.jpg 이름[:옷] 동작,동작 폭 표본 q  (여러 이름은 +)"""
import sys,importlib
from zoo import *
import act,props3d,nature,cv2
out,names,acts,W,spp,qq=sys.argv[1],sys.argv[2].split('/'),sys.argv[3].split(','),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]);rows=[];sizes=len(sys.argv)>7 and sys.argv[7]=='true'
for nm in names:
    nm,_,wear=nm.partition(':');reset();stage(W,W*3//2,spp);bpy.context.scene.view_settings.exposure=.38;exec(open('render.py').read().split('homewear\n',1)[1].split('nm,ac,W')[0]);fill();g=nature.make(nm,qq,wear or None,None if sizes else 1.);PR=props3d.Props(g);o=[]
    for n in acts:
        n,_,fr=n.partition('@');D=act.ACTS[n][0];T=D*(float(fr) if fr else .5)
        for i in range(5): t=T-(4-i)/15;q=act.base(t,**getattr(act,n)(t,D));g.pose(q,T=t,dt=1/15)
        PR.set(q.get('prop'));shot('/tmp/nt.png');i=cv2.imread('/tmp/nt.png',-1);k=i[...,3:]/255.;o.append((i[...,:3]*k+np.array([190,210,225])*(1-k)).astype('uint8'))
    rows.append(np.hstack(o))
cv2.imwrite(out,np.vstack(rows),[1,90])
