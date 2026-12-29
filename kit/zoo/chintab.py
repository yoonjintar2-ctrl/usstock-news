"""동물별 '옷이 올라갈 수 있는 천장'(앞 턱 아래, 옆 볼 아래)을 잰다: python3 chintab.py → wardrobe.CHIN 에 옮긴다. 머리 모양을 고치면 다시 잴 것"""
import film,nature,numpy as np
from zoo import *
from wardrobe import neckr
for n in ('rabbit','sheep','fox','dog','bear','raccoon','deer'):
    film.reset();g=nature.make(n,.02);bpy.context.view_layer.update();o=[x for x in bpy.data.objects if x.name.startswith('head_c')][0]
    c=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',c);M=np.linalg.inv(np.array(g.root.matrix_world))@np.array(o.matrix_world);H=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    r=np.hypot(H[:,0],H[:,1]-.08);t=np.abs(np.arctan2(H[:,0],-(H[:,1]-.08)));a=max(.88,neckr(g.B)+.08);k=(r>a)&(r<a+.32)
    print("CHIN %s=(%.2f,%.2f), sz %.2f nz %.2f nr %.2f"%(n,H[k&(t<.7),2].min(),np.percentile(H[k&(t>1.0)&(t<1.9),2],8),g.B.p['sz'],g.B.p['nz'],neckr(g.B)))
