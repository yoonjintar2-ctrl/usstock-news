"""오브제 하나를 투명 배경으로 크게 — python3 objshot.py 이름 출력.webp|png [폭=900] [표본=96]
  실험실용: lab.py 일감 py:objshot.py:이름,이름,…   (한 줄에 색|투명도 두 칸, 여러 개는 아래로)
  풀기:     python3 objshot.py --unpack 그림판.jpg 폴더 이름,이름,… → 폴더/이름.webp
  모아 보기: python3 objshot.py --board 폴더 출력.jpg [이름,이름,…]"""
import sys,os,time
import numpy as np,cv2
P=900
def save(p,rgba,q=84):
    from PIL import Image
    im=Image.fromarray(rgba);im.save(p,quality=q,method=6,alpha_quality=92) if p.endswith('.webp') else im.save(p)
def render(name,px=P,spp=96):
    """→ RGBA(정사각형, 물체가 화면의 약 92%)"""
    import objects as O;from zoo import bpy,math,Vector,reset,shot
    reset();q=O.OBJ[name];q['fn']();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();V=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg);me=e.to_mesh();v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);V.append(v.reshape(-1,3)@M[:3,:3].T+M[:3,3]);e.to_mesh_clear()
    V=np.concatenate(V);c=(V.min(0)+V.max(0))/2;R=float(np.linalg.norm(V-c,axis=1).max());sc=bpy.context.scene;sc.render.engine='CYCLES';C=sc.cycles;C.device='CPU';C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.015;C.use_denoising=True;C.max_bounces=8;C.diffuse_bounces=3;C.transparent_max_bounces=16;C.sample_clamp_indirect=4;C.film_transparent_glass=True
    r=sc.render;r.film_transparent=True;r.resolution_x=r.resolution_y=px;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=.35+q['ev']
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree;bg=n.nodes['Background'];bg.inputs[1].default_value=.55;tc=n.nodes.new('ShaderNodeTexCoord');sx=n.nodes.new('ShaderNodeSeparateXYZ');mr=n.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;cr=n.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.34,.27,.21,1);cr.color_ramp.elements[1].color=(.86,.93,1,1);L=n.links.new;L(tc.outputs['Generated'],sx.inputs[0]);L(sx.outputs[2],mr.inputs[0]);L(mr.outputs[0],cr.inputs[0]);L(cr.outputs[0],bg.inputs[0])
    ya,el=math.radians(q['yaw']),math.radians(q['el']);d=np.array([math.sin(ya)*math.cos(el),-math.cos(ya)*math.cos(el),math.sin(el)]);cv=Vector(c)
    def area(x,y,z,e,s,col):                                      # 카메라 기준 자리(물체 크기 R 배)
        p=c+R*(x*np.array([math.cos(ya),math.sin(ya),0])+y*np.array([math.sin(ya),-math.cos(ya),0])+z*np.array([0,0,1]));l=bpy.data.lights.new('l','AREA');l.energy=e*R*R;l.size=s*R;l.color=col;o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(cv-Vector(p)).to_track_quat('-Z','Y').to_euler()
    area(-3.0,3.2,4.0,190,2.2,(1,.94,.86));area(4.0,3.0,1.2,46,3.2,(.84,.92,1));area(2.6,-3.4,3.4,120,1.6,(1,.90,.76));area(-3.4,-2.8,1.6,40,1.8,(.76,.88,1))
    ca=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ca);bpy.context.collection.objects.link(co);sc.camera=co;D=R*8.5;co.location=Vector(c+d*D);co.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler();ca.sensor_width=36;ca.clip_start=.001;ca.clip_end=D*3;bpy.context.view_layer.update()
    m=np.array(co.matrix_world.inverted());U=V@m[:3,:3].T+m[:3,3];u=U[:,:2]/-U[:,2:];a,b=u.min(0),u.max(0);S=max(b-a)/.92;ca.lens=36/S;ca.shift_x,ca.shift_y=((a+b)/2/S);t='/tmp/obj_%s.png'%name;t0=time.time();shot(t);print(name,q['ko'],round(time.time()-t0,1),'초',flush=True)
    return cv2.cvtColor(cv2.imread(t,-1),cv2.COLOR_BGRA2RGBA)
def main():
    A=sys.argv
    if A[1]=='--unpack':
        im=cv2.imread(A[2]);N=A[4].split(',');h=im.shape[0]//len(N);os.makedirs(A[3],exist_ok=True)
        for i,n in enumerate(N):
            r=im[i*h:(i+1)*h];c=r[:,:h][...,::-1].astype('f');al=r[:,h:2*h].mean(2);al=np.where(al<4,0,np.where(al>250,255,al));k=(al/255)[...,None];c=np.where(k>.02,np.clip(c/np.maximum(k,.02),0,255),0);save(f'{A[3]}/{n}.webp',np.dstack([c,al]).round().astype('uint8'))
        return
    if A[1]=='--board':
        from PIL import Image
        N=A[4].split(',') if len(A)>4 else sorted(f[:-5] for f in os.listdir(A[2]) if f.endswith('.webp'));T=330;k=5;o=np.zeros((-(-len(N)//k)*T,k*T,3),'uint8');o[:]=(214,206,192)
        for i,n in enumerate(N): a=np.asarray(Image.open(f'{A[2]}/{n}.webp').convert('RGBA').resize((T,T),3)).astype('f');y,x=i//k*T,i%k*T;al=a[...,3:]/255;t=(a[...,:3]*al+o[y:y+T,x:x+T]*(1-al)).astype('uint8').copy();cv2.putText(t,n,(6,T-8),0,.45,(40,40,40),1,16);o[y:y+T,x:x+T]=t
        cv2.imwrite(A[3],o[...,::-1],[1,90]);return
    if A[1].endswith('.jpg'):                                       # 실험실: 여러 개를 한 장에
        R=[]
        for n in A[2:]:
            try: a=render(n)
            except Exception: import traceback;traceback.print_exc();a=np.zeros((P,P,4),'uint8')
            k=a[...,3:]/255.;R.append(np.hstack([(a[...,:3]*k).round().astype('uint8')[...,::-1],np.repeat(a[...,3:],3,2)]))
        cv2.imwrite(A[1],np.vstack(R),[1,97]);return
    save(A[2],render(A[1],int(A[3]) if len(A)>3 else P,int(A[4]) if len(A)>4 else 96))
if __name__=='__main__': main()
