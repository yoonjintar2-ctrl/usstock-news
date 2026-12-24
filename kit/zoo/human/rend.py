"""nice python3 human/rend.py 이름 폭 표본 카메라[face|half|full|34] 동작키(py dict 또는 act:laugh) q"""
import sys,os,time;sys.path[:0]=['/home/claude/zoo','/home/claude/zoo/human']
from zoo import *
import act,cv2,auntie
CAM=dict(face=((.35,-9.5,.80),(.0,0,.56),128,1.0),half=((.45,-11.,.25),(0,0,-.06),112,1),full=((0,-18,-1.6),(0,0,-2.0),86,1),q34=((4.6,-8.2,.8),(0,0,.50),110,1),act=((.45,-11.,.45),(0,0,.20),128,1),side=((9.4,-1.,.7),(0,0,.5),110,1),eye=((.35,-9.5,.85),(.02,0,.60),215,1),hand=((.3,-9.5,-.4),(.0,0,-.5),110,1))
def scene(w,h,spp,cam):
    c,l,ln,_=CAM[cam];co=stage(w,h,spp,cam=c,look=l,lens=ln);sc=bpy.context.scene;sc.cycles.adaptive_threshold=.02 if spp>16 else .05
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
    def area(loc,tgt,e,size,col): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    f=1 if cam!='full' else 1;area((-3.6,-5.6,3.4),(0,0,.1),430*f,2.3,(1,.95,.88));area((4.6,-5.2,1.0),(0,0,0),95*f,4.,(.86,.92,1));area((3.2,4.4,3.4),(0,0,.3),260*f,1.6,(1,.93,.82));area((-3.6,3.6,2.4),(0,0,.0),130*f,1.8,(.82,.9,1));area((0,-4,-4.5),(0,0,-.6),40,4,(1,.92,.86))
    sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.25;return co
def bgcomp(p,out,bg=((208,214,216),(168,180,186))):
    i=cv2.imread(p,-1).astype('f');h,w=i.shape[:2];a=i[...,3:]/255;y=np.linspace(0,1,h)[:,None,None];x=np.linspace(-1,1,w)[None,:,None];b=np.array(bg[0])*(1-y)+np.array(bg[1])*y;b=b*(1-.10*x*x);cv2.imwrite(out,np.clip(i[...,:3]*a+b*(1-a),0,255).astype('uint8'))
def pose(g,k):
    if isinstance(k,str) and k.startswith('act:'):
        n=k[4:];n,_,u=n.partition('@');D=act.ACTS[n][0];T=D*float(u or .52)
        for i in range(5): t=T-(4-i)/15;g.pose(act.base(t,**getattr(act,n)(t,D)),T=t,dt=1/15)
    else: g.pose(k)
if __name__=='__main__':
    out,w,spp,cams,ks,q=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(','),sys.argv[5],float(sys.argv[6]);ks=[k if k.startswith('act:') else eval(k) for k in ks.split(';')];t0=time.time();reset();scene(w,w*3//2,spp,cams[0]);g=auntie.Char(q);print('BUILD',round(time.time()-t0,1));R=[]
    for k in ks:
        pose(g,k)
        for c in cams: 
            a,l,ln,_=CAM[c];co=bpy.context.scene.camera;co.location=a;co.data.lens=ln;co.rotation_euler=(Vector(l)-Vector(a)).to_track_quat('-Z','Y').to_euler();t0=time.time();shot('/tmp/hr.png');print('SHOT',round(time.time()-t0,1));bgcomp('/tmp/hr.png','/tmp/hr2.png');R.append(cv2.imread('/tmp/hr2.png'))
    cv2.imwrite(out,np.hstack(R))
