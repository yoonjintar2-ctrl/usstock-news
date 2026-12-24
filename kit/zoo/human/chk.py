import sys;sys.path[:0]=['/home/claude/zoo','/home/claude/zoo/human']
from rend import *
reset();scene(200,300,6,'half');g=auntie.Char(.3);R=[];tt=[]
for n in act.ACTS:
    D=act.ACTS[n][0]
    for i in range(6): t=D*.45-(5-i)/24;t0=time.time();g.pose(act.base(t,**{**getattr(act,n)(t,D),'bl':(9.,)}),T=t,dt=1/24);tt.append(time.time()-t0)
    assert np.isfinite(g.sp_).all();shot('/tmp/ck.png');bgcomp('/tmp/ck.png','/tmp/ck2.png');R.append(cv2.putText(cv2.imread('/tmp/ck2.png'),n,(5,15),0,.45,(0,0,0),1))
R.append(R[0]*0+200);cv2.imwrite('/tmp/ck.jpg',np.vstack([np.hstack(R[i:i+10]) for i in range(0,30,10)]));print('POSE',np.mean(tt),flush=True)
