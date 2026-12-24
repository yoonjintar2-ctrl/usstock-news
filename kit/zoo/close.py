import sys,importlib
from zoo import *
import act
m=importlib.import_module(sys.argv[1]);reset();cam=stage(400,400,10);g=m.Char(.6);bpy.context.scene.view_settings.exposure=.45
D=act.ACTS[sys.argv[2]][0];T=D*.5
for i in range(5): t=T-(4-i)/15;g.pose(act.base(t,**getattr(act,sys.argv[2])(t,D)),T=t,dt=1/15)
cam.data.lens=150;cam.location=(-2.6,-17.5,.2);cam.rotation_euler=(Vector((0,0,-.35))-cam.location).to_track_quat('-Z','Y').to_euler();shot(f"/home/claude/zoo/cl_{sys.argv[1]}_{sys.argv[2]}.png")
