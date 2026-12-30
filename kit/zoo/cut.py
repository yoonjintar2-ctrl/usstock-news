"""아침 편용 새 그림(투명 배경, 무료): python3 cut.py 출력폴더 이름=동물:옷:동작[:시점0~1[:돌림각]] …   → 이름.webp (정사각). 대본 props 에 {"e":"cut/이름"} 으로 쓴다"""
import sys,time,cv2
from zoo import *
import act,nature,props3d
from PIL import Image
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for a in sys.argv[2:]:
    nk,v=a.split('=');nm,wear,n,*r=v.split(':');fr=float(r[0]) if r and r[0] else .45;tn=float(r[1]) if len(r)>1 else 0;t0=time.time();reset();stage(720,1000,40,cam=(0,-24,-1.6),look=(0,0,-2.1),lens=80);bpy.context.scene.view_settings.exposure=.38;exec(open('render.py').read().split('homewear\n',1)[1].split('nm,ac,W')[0]);fill()
    g=nature.make(nm,1.,wear or None,1.);PR=props3d.Props(g);D=act.ACTS[n][0];T=D*fr
    if os.environ.get('NOGLASS'): [setattr(o,'hide_render',True) for o in bpy.data.objects if o.parent and o.parent.name=='glasses']      # 안경 벗은 모습
    for i in range(5): t=T-(4-i)/15;q=act.base(t,**getattr(act,n)(t,D));q['twist']=q.get('twist',0)+math.radians(tn);g.pose(q,T=t,dt=1/15)
    PR.set(q.get('prop'));p=f'/tmp/cut_{nk}.png';shot(p);im=Image.open(p).convert('RGBA');im=im.crop(im.getbbox());z=max(im.size);b=Image.new('RGBA',(z,z));b.paste(im,((z-im.width)//2,(z-im.height)//2));b.resize((900,900),Image.LANCZOS).save(f'{out}/{nk}.webp',quality=90);print(nk,round(time.time()-t0),'초',flush=True)
