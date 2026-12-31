"""무대 안 촬영 — python3 film.py 샷.json 번호 출력폴더 [시작 끝] [--test 프레임 폭]
샷 = {"set":"hall","dur":2.4,"frame":"full|mid|close","focus":0,"cast":[{"c":"magpie","wear":"rollers+vest","a":"gasp","x":0,"y":0,"turn":0,"dx":0}]}   x·y 는 m, turn 은 도(+ 가 화면 오른쪽)
캐릭터와 무대를 한 장면으로 계산해 그림자·불빛이 진짜로 생긴다. 배경은 고화질 한 장(plate) + 프레임마다 (사람 있음 − 없음) 차이를 더한다."""
import sys,json,time,subprocess,cv2
import gait
from zoo import *
import act,nature,props3d,sets,eyekit
_fu=Fur.update;Fur.update=lambda s,*a,**k:None if s.o.hide_render else _fu(s,*a,**k)      # 안 그리는 털은 계산도 안 한다
SC=4.225;FPS=15;W,H=1080,1920
SM=[sets]                                                  # 무대 파일: sets + (있으면) sets_in 실내 추가분 · sets_out 바깥
for _n in ('sets_in','sets_out','sets_night'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),_n+'.py')): SM.append(__import__(_n))
def smod(n): return next(m for m in SM if hasattr(m,n))
def build_set(n):
    getattr(smod(n),n)();E=empty('set',(0,0,-5.2));E.scale=(SC,)*3;ob=[]
    for o in list(bpy.data.objects):
        if o is E or o.parent: 
            if o is not E: ob.append(o)
            continue
        ob.append(o)
        if o.type=='LIGHT': l=o.data;o.location=Vector(o.location)*SC+Vector((0,0,-5.2));l.energy*=SC*SC;(setattr(l,'size',l.size*SC) if l.type=='AREA' else setattr(l,'shadow_soft_size',l.shadow_soft_size*SC))
        else: o.parent=E
    return ob
def seats(sh):
    """차 안처럼 자리가 정해진 무대: 배우를 정해진 자리에 앉힌다. 자리보다 배우가 많으면 멈춘다"""
    Z=getattr(smod(sh['set']),'SEAT',{}).get(sh['set'])
    if not Z: return
    free=[z for z in Z if z not in [c.get('seat') for c in sh['cast']]]
    for c in sh['cast']:
        if c.get('seat') is None:
            if not free: raise SystemExit(f"{sh['set']} 에는 자리가 {len(Z)}개뿐이다")
            c['seat']=free.pop(0)
        c.update(Z[c['seat']]);c.update(turn=c['sturn']) if 'sturn' in c else None      # sturn: 자리는 그대로, 몸만 돌려 앉기
def put_objs(sh):
    """샷에 소품 놓기: "objs":[{"n":"jeonbok_sang","at":[x,y,z],"rz":도,"s":크기,…만드는 값}] 단위 m, 배우 앞은 y 음수"""
    if not sh.get('objs'): return
    import objects
    for q in sh['objs']:
        k={a:b for a,b in q.items() if a not in('n','at','rz','s')};o=objects.put(q['n'],q.get('at',(0,0,0)),(0,0,math.radians(q.get('rz',0))),q.get('s',1.),**k);o.parent=bpy.data.objects['set']
OR,WW,CW,BL=(1,.55,.24),(1,.84,.66),(.86,.93,1),(.45,.62,1)     # 문틈·스탠드 주황 / 따뜻한 흰 / 창가 흰 / 달빛
# set: 무대 조명 배율(만든 순서), emit: 창·갓·문틈 발광 배율. 나머지 (위치 m, 볼 곳, 세기, 크기 m, 색, 'C' 배우만|'A' 방 전체). 위치의 x·y 는 'c' 표시가 있으면 배우 기준, 없으면 무대 기준
LOOK=dict(
 hall=dict(set=(1.5,1.4,.8,.7,.4),emit=1.3,L=[('c',(1.3,-1.5,1.9),.9,15.5,.8,CW,'C'),('c',(.5,-1.8,.55),.35,3,.9,CW,'C'),('c',(-1.3,-1.5,1.9),.9,9,.8,(1,.74,.48),'C'),('c',(0,-.75,.04),.8,1.6,1.,OR,'C'),('s',(-.95,1.05,.95),.8,55,.5,OR,'C'),('s',(1.2,1.2,2.),1.,48,.6,BL,'C'),('s',(-.62,1.45,.8),.3,12,.35,OR,'A'),('c',(-.15,-.25,2.5),0,8,.7,CW,'A')]),
 room=dict(set=(1.3,1.2,.50,.78,.30),emit=1.25,L=[('c',(1.3,-1.5,1.9),.9,22.5,.8,(1,.77,.54),'C'),('c',(.5,-1.8,.55),.35,6,.9,(1,.80,.60),'C'),('c',(-1.3,-1.5,1.9),.9,4,.8,BL,'C'),('c',(0,-.75,.04),.8,2.4,1.,(1,.70,.42),'C'),('s',(-.05,1.2,1.25),1.,30,.45,(1,.62,.32),'C'),('s',(-1.45,1.0,2.),1.,32,.6,BL,'C'),('c',(-.15,-.25,2.5),0,15,.7,WW,'A'),('c',(-.6,-1.3,2.5),.4,7,.55,WW,'A')]),
 living=dict(set=(1.4,.6,.5,1),emit=1.15,L=[('c',(-1.3,-1.5,1.9),.9,22.5,.8,CW,'C'),('c',(-.5,-1.8,.55),.35,5,.9,WW,'C'),('c',(1.3,-1.5,1.9),.9,4,.8,WW,'C'),('c',(0,-.75,.04),.8,2.4,1.,WW,'C'),('s',(-1.5,1.1,1.8),1.,35,.9,CW,'C'),('s',(1.4,1.1,2.),1.,23,.6,WW,'C'),('s',(-1.7,-.2,2.2),.2,24,.35,(1,.88,.70),'A'),('c',(-.15,-.25,2.5),0,13,.7,WW,'A')]))
for _m in SM[1:]: LOOK.update(getattr(_m,'LOOK',{}))      # 추가 무대의 조명은 그 무대 파일 안 LOOK 에 있다
# 감정별: 배율(set, 앞빛 key, 뒤빛 rim, 방 전체 pool) 과 앞빛 색 곱
MOOD=dict(tense=(.72,.75,1.35,.8,(.86,.95,1.12)),warm=(1.05,1.05,1.,1.15,(1.06,1.,.88)))
def char_lights(n,cs,cam,mood=None):
    """방 안 광원과 방향·색을 맞춘 배우 조명 + 방에도 닿는 빛(발밑 그림자·바닥 빛웅덩이)"""
    col=bpy.data.collections.new('배우')
    for c in cs:
        for o in bpy.data.objects:
            r=o
            while r.parent: r=r.parent
            if r==c.sz and o.type in('MESH','CURVES'): col.objects.link(o)
    k=LOOK.get(n,LOOK['living']);ms,mk,mr,mp,mc=MOOD.get(mood,(1,1,1,1,(1,1,1)));x=np.mean([c.px for c in cs]);y=np.mean([c.py for c in cs])
    for o,g in zip([o for o in bpy.data.objects if o.type=='LIGHT'],k['set']): o.data.energy*=g*ms
    for m in bpy.data.materials:
        b=m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if b and m.name in('불빛','갓','하늘','달'): b.inputs['Emission Strength'].default_value*=k['emit']
    P=lambda p:Vector(p)*SC+Vector((0,0,-5.2))
    for rel,loc,tz,e,size,co,to in k['L']:
        front=rel=='c' and to=='C';g=mp if to=='A' else mk if front else mr;co=tuple(np.array(co)*mc) if front else co
        l=bpy.data.lights.new('k','AREA');l.energy=e*g*SC*SC;l.size=size*SC;l.color=co;o=bpy.data.objects.new('k',l);bpy.context.collection.objects.link(o)
        a=P((loc[0]+x*(rel=='c'),loc[1]+y*(rel=='c'),loc[2]));o.location=a;o.rotation_euler=(P((x,y,tz))-a).to_track_quat('-Z','Y').to_euler()
        if to=='C': o.light_linking.receiver_collection=col
def camera(sh,cs):
    f=cs[sh.get('focus',0)] if sh.get('focus',0) is not None else None;F=sh.get('frame','full');mult=dict(wide=.78,full=1.,mid=1.45,close=2.0)[F]*sh.get('zoom',1.);top=max(c.top for c in cs) if len(cs)>1 and F in('full','wide') else f.top
    lens=42;fp=1920*lens/36;h=top;px=1180*mult*(1 if h>1.3 or len(cs)>1 else .86+.14*h/1.3);d=fp*h/px;tx=sh.get('cx',np.mean([c.px for c in cs]) if len(cs)>1 else f.px);ty=min(c.py for c in cs);cz=max(.45,h*.62)
    ca=bpy.data.cameras.new('c');ca.sensor_fit='VERTICAL';ca.sensor_height=36;ca.lens=lens;ca.shift_y=-(960-sh.get('head',650)-(h-cz)*fp/d)/1920*1.;ca.dof.use_dof=True;ca.dof.focus_distance=(d-.12)*SC;ca.dof.aperture_fstop=sh.get('fstop',dict(wide=1.6,full=1.6,mid=1.8,close=2.2)[F])/SC;ca.clip_end=200
    o=bpy.data.objects.new('c',ca);bpy.context.collection.objects.link(o);o.location=(tx*SC,(ty-d)*SC,cz*SC-5.2);o.rotation_euler=(math.pi/2,0,0);bpy.context.scene.camera=o;return d
def render(p,spp,border=None,w=W):
    s=bpy.context.scene;s.cycles.samples=spp;s.render.resolution_x=w;s.render.resolution_y=w*16//9;s.render.use_border=border is not None;s.render.use_crop_to_border=False
    if border: s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=border
    s.render.filepath=p;bpy.ops.render.render(write_still=True);return cv2.imread(p,-1)[...,:3].astype('int32')
def matte(p):
    """방금 렌더에서 배우 자리(0~1). 패스는 EXR 로 한 번 더 저장해 읽는다(재계산 없음). OpenEXR 가 없으면 None → 예전 방식"""
    try: import OpenEXR
    except ImportError: print('OpenEXR 없음: 알파 합성 생략',flush=True);return None
    s=bpy.context.scene;i=s.render.image_settings;q=p[:-4]+'_m.exr';i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';bpy.data.images['Render Result'].save_render(q,scene=s);i.media_type='IMAGE';i.file_format='PNG';i.color_depth='8'      # 깊이를 되돌리지 않으면 다음 장이 16비트로 저장된다
    m=next(v.pixels for z in OpenEXR.File(q,separate_channels=True).parts for k,v in z.channels.items() if 'Object Index' in k);os.remove(q)
    return cv2.GaussianBlur(cv2.medianBlur((m>.5).astype('uint8')*255,5),(0,0),1.5).astype('f')/255
FIX=('sebae',)                                            # 일어나야 끝나는 동작은 제 길이대로(더 길면 선 채로 이어진다)
def actT(a,T,D):
    """되감지 않는다: 시간은 그대로 흐르고, 끝맺는 몸짓이 나오지 않게 길이만 아주 길게 준다. 유지 구간의 변주·되풀이는 life.py 와 각 동작이 맡는다"""
    return T,D if a in FIX else 99.
def main():
    A=sys.argv;S=json.load(open(A[1]));k=int(A[2]);out=A[3];sh=S[k];test='--test' in A;chk='--check' in A;q=.06 if chk else .55 if test else 1.;os.makedirs(out,exist_ok=True);t0=time.time()
    seats(sh);reset();sc=bpy.context.scene;sc.render.engine='CYCLES';sets.CTX['cast']=[(c.get('x',0)+sx,c.get('y',0)-.05,.11) for c in sh['cast'] for sx in ((-.13,.13) if c['c']!='magpie' else (-.09,.09))];build_set(sh['set']);put_objs(sh);cs=[]
    for c in sorted(sh['cast'],key=lambda c:c['c']!='magpie'):
        g=nature.make(c['c'],q*c.get('q',1.),c.get('wear'),c.get('size'));g.px,g.py=c.get('x',0),c.get('y',0);g.spec=c;g.PR=props3d.Props(g);bz=g.sz.location.z;g.bz=bz;g.sz.location=(g.px*SC,g.py*SC,bz);g.sz.rotation_euler=(0,0,math.radians(c.get('turn',0)));g.pose(act.base(0,**act.idle(0,3)),T=0,dt=.1);bpy.context.view_layer.update()
        hv=getattr(g.g,'hvc',g.g.hv);M=np.array((g.hd if c['c']!='magpie' else g.root).matrix_world);z=(np.c_[hv,np.ones(len(hv))]@M.T)[:,2].max();g.top=(z+5.2)/SC;cs.append(g)
    c=sc.cycles;c.device='CPU';c.use_adaptive_sampling=True;c.adaptive_threshold=.035;c.adaptive_min_samples=16;c.caustics_reflective=False;c.caustics_refractive=False;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=8;c.sample_clamp_indirect=3;c.seed=0;c.use_animated_seed=False;sc.cycles_curves.shape='RIBBONS';sc.cycles_curves.subdivisions=2
    for g in cs:                                              # 앉은 배우: 정수리가 자리마다 정한 높이에 오게 올린다(작은 동물도 방석 위로)
        if g.spec.get('top') and hasattr(g,'hobj'):
            q0=act.base(0,**act.idle(0,3));q0['post']=('chair',1.);g.pose(q0,T=0,dt=.1);bpy.context.view_layer.update();hv=getattr(g.g,'hvc',g.g.hv);M=np.array(g.hd.matrix_world);t_=((np.c_[hv,np.ones(len(hv))]@M.T)[:,2].max()+5.2)/SC;g.spec['lift']=g.spec['top']-t_;g.top=g.spec['top']
    sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0.
    for g in cs:                                              # 걷는 배우: 카메라는 지나가는 길의 가운데를 본다
        g.mv=lambda t,g=g:gait.shift(g,g.spec,t) if gait.ok(g.spec) else (g.spec.get('dx',0)*t,0.);g.x0,g.y0=g.px,g.py;mx,my=g.mv(sh['dur']) if gait.ok(g.spec) else (0,0);g.px+=mx/2;g.py+=my/2
    d=camera(sh,cs);getattr(smod(sh['set']),'front',sets.front)(sh['set'],sc.camera,SC,bpy.data.objects['set'],sh.get('frame','full'));char_lights(sh['set'],cs,None,sh.get('mood'));N=round(sh['dur']*FPS)+1;st=lambda v:[setattr(o,'hide_render',v or getattr(o,'hr0',False)) for o in []]
    act_ob=[(o,o.hide_render) for g in cs for o in bpy.data.objects if (lambda r:r==g.sz)(top_(o)) and o.type in('MESH','CURVES')]
    print('준비',round(time.time()-t0,1),'초 거리',round(d,2),'키',[round(g.top,2) for g in cs],flush=True)
    ymin=min(g.py for g in cs)
    for g in cs: g.px,g.py=g.x0,g.y0
    tick=getattr(smod(sh['set']),'TICK',{}).get(sh['set'],lambda sh,t:None);tick(sh,0)      # 움직이는 무대(방문): 무대 파일의 TICK[이름](샷, 초)
    def go(i):
        tick(sh,i/FPS)
        for h in range(-5,1) if go.last!=i-1 else (0,):
            for kk in (1,0):
                t=(i+h-kk/2)/FPS
                for g in cs: c=g.spec;a=c['a'];act.who(c['c']);D0=act.ACTS[a][0];sk=max(x.spec.get('skip',0) for x in cs if x.spec['a'][-2:] in('_a','_b')) if a[-2:] in('_a','_b') else c.get('skip',0);T,D=actT(a,max(0,t)+sk,D0);qq=act.base(T,**getattr(act,a)(T,D));qq.update({'post':('chair',1.)} if c.get('seat') and not qq.get('post') else {});qq['z']=qq.get('z',0)+c.get('lift',0)*SC;T2,_=actT(a,max(0,t-.10)+sk,D0);qq=eyekit.direct(g,cs,qq,act.base(T2,**getattr(act,a)(T2,D)),a,max(0,t),k);qq['twist']=qq.get('twist',0)+(.50 if c['c']=='magpie' and a in('walk','run') else 0);qq=gait.pose(g,c,max(0,t),qq) if gait.ok(c) else qq;gx,gy=g.mv(max(0,t));g.sz.location=((g.px+gx)*SC,(g.py+gy)*SC,g.bz);g.pose(qq,T=t,dt=.5/FPS);g.PR.set(qq.get('prop') if .1<T or t>.5 else None)
        go.last=i
    go.last=-99
    def vis(v): [setattr(o,'hide_render',(True if not v else h)) for o,h in act_ob]
    if chk: import shotcheck;return shotcheck.run(k,sh,cs,go,N,sc)
    if test:
        i=int(A[A.index('--test')+1]);w=int(A[A.index('--test')+2]);go(i);t1=time.time();render(f'{out}/t{k}_{i}.png',24,None,w);print('한 장',round(time.time()-t1,1),'초');return
    a,b=(int(A[4]),int(A[5])) if len(A)>5 else (0,N);b=min(b,N)
    vis(False);c_=sc.cycles;c_.adaptive_threshold=.015;c_.adaptive_min_samples=0;plate=render(f'{out}/p{k}.png',120);c_.adaptive_threshold=.035;c_.adaptive_min_samples=16
    # 사람이 차지하는 자리(그림자 여유 포함)
    f=1920*42/36;co=sc.camera.data;cx=sc.camera.location.x/SC;cz=(sc.camera.location.z+5.2)/SC;xs=[];zs=[]
    for g in cs:
        for t in (0,sh['dur']): X=g.px+g.mv(t)[0];dd=d+g.py+g.mv(t)[1]-ymin;xs+=[540+(X-cx-.62*g.top)*f/dd,540+(X-cx+.62*g.top)*f/dd];zs+=[960-(g.top*1.16-cz)*f/dd+co.shift_y*1920,960-(0-cz)*f/dd+co.shift_y*1920+170]
    bd=(max(0,min(xs)-90)/W,min(W,max(xs)+90)/W,1-min(H,max(zs))/H,1.);bd=(0.,1.,0.,1.) if sh.get('door') else bd;base=render(f'{out}/b{k}.png',40,bd);Y0,Y1,X0,X1=int((1-bd[3])*H)+2*(bd[3]<1),int((1-bd[2])*H)-2*(bd[2]>0),int(bd[0]*W)+2*(bd[0]>0),int(bd[1]*W)-2*(bd[1]<1)  # 위는 늘 화면 끝까지 그린다(토끼 귀가 평평하게 잘리던 것, 2026-12-26). 화면 끝에서는 자르지 않는다(맨 아래 두 줄이 배경으로 남던 것)
    fe=np.ones((Y1-Y0,X1-X0),'float32');m=40;r_=np.linspace(0,1,m)
    if X0>4: fe[:,:m]*=r_
    if X1<W-4: fe[:,-m:]*=r_[::-1]
    if Y0>4: fe[:m]*=r_[:,None]
    if Y1<H-4: fe[-m:]*=r_[::-1,None]
    vis(True);t1=time.time();bpy.context.view_layer.use_pass_object_index=True;dif=(plate-base)[Y0:Y1,X0:X1].astype('f')
    for o_,_h in act_ob: o_.pass_index=1
    for i in range(a,b):
        go(i);im=render(f'{out}/r{k}.png',40,bd);al=matte(f'{out}/r{k}.png');o=plate.copy();I=im[Y0:Y1,X0:X1];J=I+dif*(1-(0 if al is None else al[Y0:Y1,X0:X1,None]));o[Y0:Y1,X0:X1]=np.clip(plate[Y0:Y1,X0:X1]*(1-fe[...,None])+J*fe[...,None]+.5,0,255);cv2.imwrite(f'{out}/s{k:02d}_{i:04d}.jpg',o,[1,97])
        if i==a: print('첫 장',round(time.time()-t1,1),'초',bd,flush=True)
    print('장당',round((time.time()-t1)/max(1,b-a),1),'초',b-a,'장')
def top_(o):
    while o.parent: o=o.parent
    return o
if __name__=='__main__': main()
