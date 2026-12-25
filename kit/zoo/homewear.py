"""집 안 차림(_home): 모자를 벗고, 까치·여우 같은 아주머니는 헤어롤을 만다"""
from zoo import *
import act
def hide(g):
    for k in ('ht','hat_','cap'):
        o=getattr(g,k,None)
        if o is None or callable(o): continue
        st=[o]
        while st: x=st.pop();x.hide_render=True;x.hide_viewport=True;st+=list(x.children)
def apply(g,nm):
    hide(g)
    if nm=='magpie': rollers(g)
def rollers(g):
    g.pose(act.base(0,**act.idle(0,3)));vl=bpy.context.view_layer;vl.update();dg=bpy.context.evaluated_depsgraph_get();H=g.hd.matrix_world;c=H@Vector((0,.05,.25));R=H.to_quaternion().to_matrix()
    ro=mat('롤',(.80,.16,.30),.45,sheen=.3,bump=[('wave',30,.5,.01)]);nt=mat('롤망',(.95,.55,.62),.6);hr=mat('롤머리',(.012,.016,.035),.35,sheen=.3);pn=mat('핀',(.75,.74,.70),.25,metal=1)
    for x,y,z,ang in ((0,-.62,.95,0),(0,-.12,1.1,0),(0,.42,1.0,0),(-.62,-.32,.86,.5),(.62,-.32,.86,-.5),(-.66,.28,.82,.4),(.66,.28,.82,-.4)):
        d=(R@Vector((x,y,z))).normalized();hit,p,n,_,ob,_=bpy.context.scene.ray_cast(dg,c+d*3,-d)
        r_=ob
        while hit and r_.parent: r_=r_.parent
        g_=g.root
        while g_.parent: g_=g_.parent
        if not hit or r_!=g_: continue
        e=empty('roller',(0,0,0));q=n.to_track_quat('Z','X');ax=R@Vector((math.cos(ang),0,math.sin(ang)*-.6));xa=(ax-n*ax.dot(n)).normalized();ya=n.cross(xa);M=Matrix((xa,ya,n)).transposed().to_4x4();M.translation=p+n*.10
        v,f=lathe([(.075,-.21),(.115,-.21),(.115,.21),(.075,.21)],40);v=v[:,[2,0,1]];add_mesh('ro',v,f,ro,parent=e)
        for s_ in (-1,1): v,f=lathe([(.095+.022*math.cos(a),.205*s_+.022*math.sin(a)) for a in np.linspace(0,2*math.pi,13)],40);add_mesh('ri',v[:,[2,0,1]],f,nt,parent=e)
        v,f=lathe([(.118+.028*math.sin(np.pi*t)**.5,-.155+.31*t) for t in np.linspace(0,1,20)],40,lambda v:v*(1+.02*np.sin(v[:,2:3]*120)*np.array([1,1,0])));add_mesh('hr',v[:,[2,0,1]],f,hr,parent=e)
        v,f=tube(np.array([(-.14,.02,.150),(0,.02,.158),(.14,.02,.150)]),np.full(3,.010),8);add_mesh('pn',v,f,pn,parent=e)
        e.matrix_world=M;vl.update();mw=e.matrix_world.copy();e.parent=g.hd;e.matrix_world=mw
