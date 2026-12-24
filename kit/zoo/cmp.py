import sys
from zoo import *
import act,importlib
nm,ac=sys.argv[1:];m=importlib.import_module(nm);reset();cam=stage(540,810,16);bpy.context.scene.view_settings.exposure=.38
exec(open('render.py').read().split('import act,cv2')[1].split('nm,ac,W')[0]);fill();g=m.Char(1.);D=act.ACTS[ac][0];T=D*.5
for i in range(6): t=T-(5-i)/15;g.pose(act.base(t,**getattr(act,ac)(t,D)),T=t,dt=1/15)
cam.data.lens=112;cam.rotation_euler=(Vector((0,0,-.95))-cam.location).to_track_quat('-Z','Y').to_euler();shot(f'/home/claude/zoo/cmp_{nm}.png')
