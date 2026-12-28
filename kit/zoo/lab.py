"""캐릭터 실험실(점검용 그림판): python3 lab.py 출력.jpg 일감
일감  face:이름[:옷]              얼굴 크게 8가지 표정
      side:이름[:옷]              전신 6방향
      act:이름[:옷]:동작,동작      동작마다 한 줄, 처음부터 끝까지 8장(움직임 흐름을 본다)
      zoom:이름[:옷]:동작@0.5,…    한 순간을 크게(전신 720폭)
      hand:이름[:옷]:동작@0.5,…    손 둘레만 크게
      film:샷파일.json:번호:프레임[:폭]  진짜 무대 한 장(film.py --test, 기본 폭 720)
      py:파일.py:인자,인자           자기 점검 코드 실행(첫 인자로 출력 경로를 받는다)"""
import sys,time,subprocess
if sys.argv[2].startswith('film:'):
    _,j,k,f,*w=sys.argv[2].split(':');w=(w or ['720'])[0];subprocess.run([sys.executable,'film.py',j,k,'/tmp/lf','--test',f,w],check=True);import cv2;cv2.imwrite(sys.argv[1],cv2.imread(f'/tmp/lf/t{k}_{f}.png'),[1,92]);sys.exit()
if sys.argv[2].startswith('py:'): _,f,*a=sys.argv[2].split(':');sys.exit(subprocess.run([sys.executable,f,sys.argv[1]]+(a[0].split(',') if a else [])).returncode)
import cv2
from zoo import *
import act,props3d,nature
A=sys.argv;out=A[1];t=A[2].split(':');kind,nm=t[0],t[1];rest=t[-1] if kind in('act','zoom','hand') else '';wear=(t[2] if len(t)>(3 if rest else 2) else '') or None;t0=time.time()
BG=np.array([178,200,214])
def lab(i,s): return cv2.putText(cv2.putText(i.copy(),s,(8,24),0,.62,(255,255,255),4,16),s,(8,24),0,.62,(20,20,20),1,16)
def flat(p): i=cv2.imread(p,-1);k=i[...,3:]/255.;return (i[...,:3]*k+BG*(1-k)).astype('uint8')
def go(g,PR,n,T,turn=0,warm=5):
    D=act.ACTS[n][0]
    for i in range(warm):
        u=max(0,T-(warm-1-i)/15);q=act.base(u,**getattr(act,n)(u,D));q['twist']=q.get('twist',0)+math.radians(turn);g.pose(q,T=u,dt=1/15)
    PR.set(q.get('prop') if .1<T<D-.05 else None);bpy.context.view_layer.update()
def cam(w,h,spp,c,l,lens): stage(w,h,spp,cam=c,look=l,lens=lens);bpy.context.scene.view_settings.exposure=.38;exec(open('render.py').read().split('homewear\n',1)[1].split('nm,ac,W')[0],globals());fill()
reset();q=.45 if kind=='act' else 1.;R=[]
if kind=='act':
    cam(210,315,10,(0,-18,-1.1),(0,0,-1.95),68);g=nature.make(nm,q,wear,1.);PR=props3d.Props(g)
    for n in rest.split(','):
        D=act.ACTS[n][0];o=[]
        for j in range(8): T=D*(j+.35)/7.7;go(g,PR,n,T,0,6 if j==0 else 5);shot('/tmp/l.png');o.append(flat('/tmp/l.png'))
        o[0]=lab(o[0],n);R.append(np.hstack(o))
elif kind=='side':
    cam(400,620,28,(0,-18,-1.1),(0,0,-1.95),68);g=nature.make(nm,q,wear,1.);PR=props3d.Props(g);o=[]
    for a in (0,35,75,-35,-75,180): go(g,PR,'idle',1.6,a,8);shot('/tmp/l.png');o.append(lab(flat('/tmp/l.png'),f'{nm} {a}'))
    R=[np.hstack(o[:3]),np.hstack(o[3:])]
elif kind=='face':
    cam(480,470,32,(0,-24,0),(0,0,0),100);g=nature.make(nm,q,wear,1.);PR=props3d.Props(g);o=[]
    for n in ('idle','happy','laugh','shock','cry','angry','glare','doze'):
        go(g,PR,n,act.ACTS[n][0]*(.47 if n!='idle' else .2),0,6);c=np.array((g.hd if nm!='magpie' else g.root).matrix_world.translation);C=bpy.context.scene.camera;z=c[2]+.1;C.location=(c[0],-24,z+.5);C.rotation_euler=(Vector((c[0],0,z))-C.location).to_track_quat('-Z','Y').to_euler();C.data.lens=36*24/4.2;shot('/tmp/l.png');o.append(lab(flat('/tmp/l.png'),f'{nm} {n}'))
    R=[np.hstack(o[:4]),np.hstack(o[4:])]
else:
    cam(720,1080,36,(0,-18,-1.1),(0,0,-1.95),68);g=nature.make(nm,q,wear,1.);PR=props3d.Props(g);o=[]
    for x in rest.split(','):
        n,_,f=x.partition('@');go(g,PR,n,act.ACTS[n][0]*float(f or .5),0,8)
        if kind=='hand':
            H=[g.hobj(i).matrix_world.translation for i in (0,1)] if hasattr(g,'hobj') else [Vector((0,-1,-2))]*2;c=(H[0]+H[1])/2;C=bpy.context.scene.camera;C.rotation_euler=(Vector((c[0],0,c[2]))-Vector((0,-18,-1.1))).to_track_quat('-Z','Y').to_euler();C.data.lens=36*18/max(2.6,(H[0]-H[1]).length+1.6)*.72
        shot('/tmp/l.png');o.append(lab(flat('/tmp/l.png'),f'{nm} {n}'))
    while len(o)%3 and len(o)>3: o.append(o[0]*0+200)
    R=[np.hstack(o[i:i+3]) for i in range(0,len(o),3)]
cv2.imwrite(out,np.vstack(R),[1,90]);print(A[2],round(time.time()-t0),'초')
