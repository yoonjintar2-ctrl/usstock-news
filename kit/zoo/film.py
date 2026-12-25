"""무대 안 촬영 — python3 film.py 샷.json 번호 출력폴더 [시작 끝] [--test 프레임 폭]
샷 = {"set":"hall","dur":2.4,"frame":"full|mid|close","focus":0,"cast":[{"c":"magpie","wear":"rollers+vest","a":"gasp","x":0,"y":0,"turn":0,"dx":0}]}   x·y 는 m, turn 은 도(+ 가 화면 오른쪽)
캐릭터와 무대를 한 장면으로 계산해 그림자·불빛이 진짜로 생긴다. 배경은 고화질 한 장(plate) + 프레임마다 (사람 있음 − 없음) 차이를 더한다."""
import sys,json,time,subprocess,cv2
from zoo import *
import act,nature,props3d,sets
SC=4.225;FPS=15;W,H=1080,1920;LOOP=('walk','run','sneak','idle','dance','doze')
def build_set(n):
    getattr(sets,n)();E=empty('set',(0,0,-5.2));E.scale=(SC,)*3;ob=[]
    for o in list(bpy.data.objects):
        if o is E or o.parent: 
            if o is not E: ob.append(o)
            continue
        ob.append(o)
        if o.type=='LIGHT': l=o.data;o.location=Vector(o.location)*SC+Vector((0,0,-5.2));l.energy*=SC*SC;(setattr(l,'size',l.size*SC) if l.type=='AREA' else setattr(l,'shadow_soft_size',l.shadow_soft_size*SC))
        else: o.parent=E
    return ob
KEY=dict(hall=((1,.80,.60),(.52,.66,1),1.0),room=((1,.80,.60),(1,.66,.40),1.05),living=((1,.95,.88),(.85,.93,1),.9))
def char_lights(n,cs,cam):
    """캐릭터에만 닿는 얼굴 조명과 윤곽 빛(무대 밝기는 그대로)"""
    col=bpy.data.collections.new('배우')
    for c in cs:
        for o in bpy.data.objects:
            r=o
            while r.parent: r=r.parent
            if r==c.sz and o.type in('MESH','CURVES'): col.objects.link(o)
    k,r,g=KEY.get(n,KEY['living']);x=np.mean([c.px for c in cs])*SC;y=np.mean([c.py for c in cs])*SC
    for loc,tgt,e,size,co in (((x-6,y-9,5.5),(x,y,-1),900*g,4.5,k),((x+5.5,y-7,1.),(x,y,-2),260*g,5.,k),((x+5,y+5.5,5.),(x,y,-1),620*g,2.4,r),((x-5.5,y+5,4.),(x,y,-1),420*g,2.4,r)):
        l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=size;l.color=co;o=bpy.data.objects.new('k',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.light_linking.receiver_collection=col
def camera(sh,cs):
    f=cs[sh.get('focus',0)] if sh.get('focus',0) is not None else None;F=sh.get('frame','full');mult=dict(wide=.78,full=1.,mid=1.45,close=2.0)[F]*sh.get('zoom',1.);top=max(c.top for c in cs) if len(cs)>1 and F in('full','wide') else f.top
    lens=42;fp=1920*lens/36;h=top;px=1180*mult*(1 if h>1.3 or len(cs)>1 else .86+.14*h/1.3);d=fp*h/px;tx=sh.get('cx',np.mean([c.px for c in cs]) if len(cs)>1 else f.px);ty=min(c.py for c in cs);cz=max(.45,h*.62)
    ca=bpy.data.cameras.new('c');ca.sensor_fit='VERTICAL';ca.sensor_height=36;ca.lens=lens;ca.shift_y=-(960-sh.get('head',650)-(h-cz)*fp/d)/1920*1.;ca.dof.use_dof=True;ca.dof.focus_distance=(d-.12)*SC;ca.dof.aperture_fstop=2.6/SC;ca.clip_end=200
    o=bpy.data.objects.new('c',ca);bpy.context.collection.objects.link(o);o.location=(tx*SC,(ty-d)*SC,cz*SC-5.2);o.rotation_euler=(math.pi/2,0,0);bpy.context.scene.camera=o;return d
def render(p,spp,border=None,w=W):
    s=bpy.context.scene;s.cycles.samples=spp;s.render.resolution_x=w;s.render.resolution_y=w*16//9;s.render.use_border=border is not None;s.render.use_crop_to_border=False
    if border: s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=border
    s.render.filepath=p;bpy.ops.render.render(write_still=True);return cv2.imread(p,-1)[...,:3].astype('int32')
def actT(a,T,D):
    """시작 동작 뒤에는 가운데 구간을 오가며 감정을 유지"""
    if a in LOOP: return T%D
    e0,e1=D*.36,D*.76
    if T<e1: return T
    m=(T-e1)%(2*(e1-e0));return e1-m if m<=e1-e0 else e0+m-(e1-e0)
def main():
    A=sys.argv;S=json.load(open(A[1]));k=int(A[2]);out=A[3];sh=S[k];test='--test' in A;q=.55 if test else 1.;os.makedirs(out,exist_ok=True);t0=time.time()
    reset();sc=bpy.context.scene;sc.render.engine='CYCLES';build_set(sh['set']);cs=[]
    for c in sorted(sh['cast'],key=lambda c:c['c']!='magpie'):
        g=nature.make(c['c'],q*c.get('q',1.),c.get('wear'),c.get('size'));g.px,g.py=c.get('x',0),c.get('y',0);g.spec=c;g.PR=props3d.Props(g);bz=g.sz.location.z;g.bz=bz;g.sz.location=(g.px*SC,g.py*SC,bz);g.sz.rotation_euler=(0,0,math.radians(c.get('turn',0)));g.pose(act.base(0,**act.idle(0,3)),T=0,dt=.1);bpy.context.view_layer.update()
        hv=g.g.hv;M=np.array((g.hd if c['c']!='magpie' else g.root).matrix_world);z=(np.c_[hv,np.ones(len(hv))]@M.T)[:,2].max();g.top=(z+5.2)/SC;cs.append(g)
    c=sc.cycles;c.device='CPU';c.use_adaptive_sampling=True;c.adaptive_threshold=.035;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=8;c.sample_clamp_indirect=3;c.seed=0;c.use_animated_seed=False;sc.cycles_curves.shape='RIBBONS';sc.cycles_curves.subdivisions=2
    sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0.
    d=camera(sh,cs);char_lights(sh['set'],cs,None);N=round(sh['dur']*FPS)+1;st=lambda v:[setattr(o,'hide_render',v or getattr(o,'hr0',False)) for o in []]
    act_ob=[(o,o.hide_render) for g in cs for o in bpy.data.objects if (lambda r:r==g.sz)(top_(o)) and o.type in('MESH','CURVES')]
    print('준비',round(time.time()-t0,1),'초 거리',round(d,2),'키',[round(g.top,2) for g in cs],flush=True)
    def go(i):
        for h in range(-5,1) if go.last!=i-1 else (0,):
            for kk in (1,0):
                t=(i+h-kk/2)/FPS
                for g in cs: c=g.spec;a=c['a'];D=act.ACTS[a][0];T=actT(a,max(0,t)+c.get('skip',0),D);qq=act.base(T,**getattr(act,a)(T,D));qq['twist']=qq.get('twist',0)+(.50 if c['c']=='magpie' and a in('walk','run') else 0);g.sz.location=((g.px+c.get('dx',0)*max(0,t))*SC,g.py*SC,g.bz);g.pose(qq,T=t,dt=.5/FPS);g.PR.set(qq.get('prop') if .1<T or t>.5 else None)
        go.last=i
    go.last=-99
    def vis(v): [setattr(o,'hide_render',(True if not v else h)) for o,h in act_ob]
    if test:
        i=int(A[A.index('--test')+1]);w=int(A[A.index('--test')+2]);go(i);t1=time.time();render(f'{out}/t{k}_{i}.png',24,None,w);print('한 장',round(time.time()-t1,1),'초');return
    a,b=(int(A[4]),int(A[5])) if len(A)>5 else (0,N);b=min(b,N)
    vis(False);c_=sc.cycles;c_.adaptive_threshold=.015;plate=render(f'{out}/p{k}.png',120);c_.adaptive_threshold=.035
    # 사람이 차지하는 자리(그림자 여유 포함)
    f=1920*42/36;co=sc.camera.data;cx=sc.camera.location.x/SC;cz=(sc.camera.location.z+5.2)/SC;xs=[];zs=[]
    for g in cs:
        for t in (0,sh['dur']): X=g.px+g.spec.get('dx',0)*t;dd=d+g.py-min(q.py for q in cs);xs+=[540+(X-cx-.62*g.top)*f/dd,540+(X-cx+.62*g.top)*f/dd];zs+=[960-(g.top*1.16-cz)*f/dd+co.shift_y*1920,960-(0-cz)*f/dd+co.shift_y*1920+90]
    bd=(max(0,min(xs)-90)/W,min(W,max(xs)+90)/W,1-min(H,max(zs))/H,1-max(0,min(zs)-20)/H);base=render(f'{out}/b{k}.png',40,bd);Y0,Y1,X0,X1=int((1-bd[3])*H)+2,int((1-bd[2])*H)-2,int(bd[0]*W)+2,int(bd[1]*W)-2
    fe=np.ones((Y1-Y0,X1-X0),'float32');m=40;r_=np.linspace(0,1,m)
    if X0>4: fe[:,:m]*=r_
    if X1<W-4: fe[:,-m:]*=r_[::-1]
    if Y0>4: fe[:m]*=r_[:,None]
    if Y1<H-4: fe[-m:]*=r_[::-1,None]
    vis(True);t1=time.time()
    for i in range(a,b):
        go(i);im=render(f'{out}/r{k}.png',40,bd);o=plate.copy();o[Y0:Y1,X0:X1]=np.clip(plate[Y0:Y1,X0:X1]+((im-base)[Y0:Y1,X0:X1]*fe[...,None]),0,255);cv2.imwrite(f'{out}/s{k:02d}_{i:04d}.jpg',o,[1,97])
        if i==a: print('첫 장',round(time.time()-t1,1),'초',bd,flush=True)
    print('장당',round((time.time()-t1)/max(1,b-a),1),'초',b-a,'장')
def top_(o):
    while o.parent: o=o.parent
    return o
if __name__=='__main__': main()
