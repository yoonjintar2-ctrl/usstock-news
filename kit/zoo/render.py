"""python3 render.py 캐릭터 동작 폭 표본 출력폴더 → 캐릭터_동작.webm(투명 배경, 15fps) + .jpg(5장면)"""
import sys,time,importlib,subprocess,glob
from zoo import *
import act,cv2,props3d,homewear
def fill():                                           # 정면 아래 따뜻한 보조광(턱 밑·배 그늘)
    l=bpy.data.lights.new('f','AREA');l.energy=330;l.size=6;l.color=(1,.90,.78);o=bpy.data.objects.new('f',l);bpy.context.collection.objects.link(o);o.location=(0,-11,-4.6);o.rotation_euler=(Vector((0,0,-2.2))-o.location).to_track_quat('-Z','Y').to_euler()
nm,ac,W,spp,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];FPS=15;os.makedirs(out,exist_ok=True);tmp=f'/tmp/fr_{nm}_{ac}';os.makedirs(tmp,exist_ok=True)
home=nm.endswith('_home');m=importlib.import_module(nm.replace('_home',''));reset();stage(W,W*3//2,spp);bpy.context.scene.view_settings.exposure=.38;fill();bpy.context.scene.camera.data.lens*=.96 if nm.startswith('deer') else 1;g=m.Char(1.);PR=props3d.Props(g);
if home: homewear.apply(g,nm.replace('_home',''))
D=act.ACTS[ac][0];N=round(D*FPS);fn=getattr(act,ac);t0=time.time()
for i in range(-6,N):
    for k in (1,0): t=(i-k/2)/FPS;T=max(0,t);q=act.base(T,**fn(T,D));q['twist']=q.get('twist',0)+(.50 if nm.startswith('magpie') and ac in('walk','run') else 0);g.pose(q,T=t,dt=.5/FPS);PR.set(q.get('prop') if .12<T<D-.12 else None)
    if i>=0: shot(f'{tmp}/{i:03d}.png')
print('장당',round((time.time()-t0)/N,1),'초',N,'장')
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',f'{tmp}/%03d.png','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf','20','-b:v','0','-auto-alt-ref','0',f'{out}/{nm}_{ac}.webm'],check=True)
o=[]
for i in np.linspace(0,N-1,6).astype(int): q=cv2.imread(f'{tmp}/{i:03d}.png',-1);a=q[...,3:]/255.;o.append(cv2.resize((q[...,:3]*a+np.array([196,214,232])*(1-a)).astype('uint8'),(320,480),interpolation=cv2.INTER_AREA))
cv2.imwrite(f'{out}/{nm}_{ac}.jpg',np.hstack(o),[1,88])
