import sys,time
from zoo import *
import act,nature,props3d
out=sys.argv[1];Q=float(sys.argv[2])
for a in sys.argv[3:]:
    nm,n,fr,zm=a.split(':');t0=time.time();reset();g=nature.make(nm,Q,None,1.)
    D=act.ACTS[n][0];T=D*float(fr)
    for i in range(3): t=T-(2-i)/15;g.pose(act.base(t,**getattr(act,n)(t,D)),T=t,dt=1/15)
    c=np.array(g.hd.matrix_world.translation);z=c[2]+(.1 if zm=='f' else -1.3);sc=(26 if zm=='f' else 13);stage(520,560,24,cam=(0,-24,z+.6),look=(0,0,z),lens=36*24/ (4.1 if zm=='f' else 8.6));bpy.context.scene.view_settings.exposure=.38;exec(open('render.py').read().split('homewear\n',1)[1].split('nm,ac,W')[0]);fill();shot(f'{out}/{nm}_{n}_{zm}.png');print(nm,round(time.time()-t0),'초',flush=True)
