"""nice python3 human/final.py 폭 표본 이름,이름..  → human/이름.png"""
import sys;sys.path[:0]=['/home/claude/zoo','/home/claude/zoo/human']
from rend import *
S=dict(face=('face',dict(yaw=.10,roll=-.03,smile=.85,gx=-.10),0),half=('half',dict(yaw=-.08,roll=.03,smile=.85,gx=.08),0),full=('full',dict(smile=.85),0),
 act_laugh=('act','laugh',.40,dict(lu=(.50,.50),ll=(.45,.45),cu=(.8,.8))),act_shock=('act','shock',.40,{}),act_whisper=('act','whisper',.665,dict(gx=-.05,jaw=.24,lu=(-.05,-.05),ll=(-.3,-.3))),act_worried=('act','chest',.70,dict(lu=(-.35,-.35),ll=(-.5,-.5),tilt=(1.3,1.3),jaw=.10,hands=((.16,-1.28,-1.74),None),pitch=.10,gz=.05)))
if __name__=='__main__':
    w,spp,ns=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3].split(',');Q=float(sys.argv[4]) if len(sys.argv)>4 else 1.;D='/home/claude/zoo/human/' if w>=600 else '/tmp/f_';reset();scene(w,w*3//2,spp,'face');g=auntie.Char(Q)
    for n in ns:
        c,k,u,*ex=S[n]
        if isinstance(k,dict): [g.pose({**k,'x':0},T=i/24) for i in range(3)]
        else:
            L=act.ACTS[k][0]
            for i in range(6): t=L*u-(5-i)/24;g.pose({**act.base(t,**{**getattr(act,k)(t,L),'bl':(9.,)}),**ex[0]},T=t,dt=1/24)
        a,l,ln,_=CAM[c];co=bpy.context.scene.camera;co.location=a;co.data.lens=ln;co.rotation_euler=(Vector(l)-Vector(a)).to_track_quat('-Z','Y').to_euler();t0=time.time();shot('/tmp/fin.png');bgcomp('/tmp/fin.png',D+n+'.png');print('SHOT',n,round(time.time()-t0,1),flush=True)
