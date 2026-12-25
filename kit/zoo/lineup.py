"""단체 사진: python3 lineup.py 출력폴더 이름:옷:동작 …  → 이름.png(투명, 실제 키 비율)"""
import sys,time
from zoo import *
import act,nature,props3d
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for a in sys.argv[2:]:
    nm,wear,n,*fr=a.split(':');t0=time.time();reset();stage(560,840,48,cam=(0,-24,-1.6),look=(0,0,-2.3),lens=88);bpy.context.scene.view_settings.exposure=.38;exec(open('render.py').read().split('homewear\n',1)[1].split('nm,ac,W')[0]);fill()
    g=nature.make(nm,1.,wear or None,None);PR=props3d.Props(g);D=act.ACTS[n][0];T=D*float(fr[0] if fr else .45)
    for i in range(5): t=T-(4-i)/15;q=act.base(t,**getattr(act,n)(t,D));g.pose(q,T=t,dt=1/15)
    PR.set(None);shot(f'{out}/{nm}.png');print(nm,round(time.time()-t0),'초',flush=True)
