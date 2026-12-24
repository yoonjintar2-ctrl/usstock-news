import sys,importlib
from zoo import *
import act,props3d
nm=sys.argv[1];m=importlib.import_module(nm.replace('_home',''));reset();c=stage(330,495,10);bpy.context.scene.view_settings.exposure=.38;g=m.Char(.5);PR=props3d.Props(g)
if nm.endswith('_home'): import homewear;homewear.apply(g,nm.replace('_home',''))
for n in sys.argv[2:]:
    D=act.ACTS[n][0];T=D*.5
    for i in range(5): t=T-(4-i)/15;q=act.base(t,**getattr(act,n)(t,D));g.pose(q,T=t,dt=1/15)
    PR.set(q.get('prop'));shot(f'/tmp/hm_{nm}_{n}.png')
