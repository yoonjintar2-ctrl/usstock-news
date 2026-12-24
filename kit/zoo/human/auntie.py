"""62살 동네 아주머니(완전히 가상의 인물). MakeHuman CC0 몸 + 코드로 그린 피부·머리카락·옷.
Char(q), pose(q,T,dt): tiger.py 와 같은 키. 추가 키: hf=((f,p)|None,(f,p)|None) 손 방향, curl=(오른손,왼손) 손가락 굽힘"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(HERE),HERE]
from zoo import *
import mh,shape,paint,cloth,hashlib,inspect,scipy.sparse as sp
from scipy.spatial import cKDTree
SC=.463;ZO=-1.655;U='expression/units/asian/'
def X(p):
    """dm → 무대. 목 아래는 조금 줄여 머리 비율을 동네 아주머니답게(약 6.7등신)"""
    y=p[...,1];w=ss(4.35,3.6,y);kx=1-.10*w;return np.stack([p[...,0]*kx*SC,-((p[...,2]-.3)*kx+.3)*SC,(y+(4.15-y)*.06*w)*SC+ZO],-1)
XV=lambda d:np.stack([d[...,0],-d[...,2],d[...,1]],-1)*SC
def rot(ax,a): return np.array(Matrix.Rotation(a,3,ax))
def rotv(v,a): return np.array(Matrix.Rotation(a,3,Vector(v)))
def nrm(v): v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def cache(name,files,fn,extra=''):
    h=hashlib.md5(b''.join(open(os.path.join(HERE,f),'rb').read() for f in files)+extra.encode()).hexdigest()[:8];os.makedirs(HERE+'/cache',exist_ok=True);p=f'{HERE}/cache/{name}_{h}.npz'
    if os.path.exists(p): return dict(np.load(p))
    for f in os.listdir(HERE+'/cache'):
        if f.startswith(name+'_'): os.unlink(f'{HERE}/cache/{f}')
    r=fn();np.savez_compressed(p,**r);return r
class Strands:
    """머리카락·눈썹·속눈썹용 곡선 묶음(올마다 K 점)"""
    def __init__(s,name,P,rad,col,mat_,taper=None):
        n,K=P.shape[:2];h=s.h=bpy.data.hair_curves.new(name);h.add_curves([K]*n);s.o=bpy.data.objects.new(name,h);bpy.context.collection.objects.link(s.o);h.materials.append(mat_)
        t=np.linspace(0,1,K) if taper is None else None;tp=(1-.75*t**2.5) if taper is None else taper;a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',(np.asarray(rad)[:,None]*tp[None]).astype('f').ravel())
        c=h.attributes.new('hc','FLOAT_COLOR','CURVE');c.data.foreach_set('color',np.c_[col,np.ones(n)].astype('f').ravel());s.set(P)
    def set(s,P): s.h.attributes['position'].data.foreach_set('vector',P.astype('f').ravel());s.h.update_tag()
def hmat(name,ro=.30,rr=.38,coat=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');h=n.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR';a=n.nodes.new('ShaderNodeAttribute');a.attribute_name='hc';n.links.new(a.outputs['Color'],h.inputs['Color'])
    for k,v in (('Roughness',ro),('Radial Roughness',rr),('Random Roughness',.25),('IOR',1.55),('Coat',coat)):
        if k in h.inputs: h.inputs[k].default_value=v
    n.links.new(h.outputs[0],o.inputs['Surface']);return m
def img(name,a):
    h,w=a.shape[:2];a=a if a.ndim==3 else np.repeat(a[...,None],3,2);a=a if a.shape[2]==4 else np.dstack([a,np.ones((h,w),'f')]);i=bpy.data.images.new(name,w,h,alpha=True,float_buffer=True,is_data=True);i.use_half_precision=True;i.alpha_mode='CHANNEL_PACKED';i.pixels.foreach_set(a.astype('f').ravel());i.pack() if 0 else i.update();return i
class N:
    """노드 이어 붙이기 도우미"""
    def __init__(s,m): s.t=m.node_tree;s.b=s.t.nodes.get('Principled BSDF')
    def __call__(s,ty,inp={},out=0,**kw):
        n=s.t.nodes.new('ShaderNode'+ty)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in inp.items(): s.put(v,n.inputs[k])
        return n.outputs[out]
    def put(s,v,i):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else: i.default_value=v
    def m(s,op,a,b=0.,c=0.): return s('Math',{0:a,1:b,2:c},operation=op)
    def set(s,**kw): [s.put(v,s.b.inputs[k.replace('_',' ')]) for k,v in kw.items()]
    def attr(s,n_,o='Vector'): return s('Attribute',out=o,attribute_name=n_)
    def ramp(s,f,st): 
        n=s.t.nodes.new('ShaderNodeValToRGB');s.put(f,n.inputs[0]);e=n.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for q,(p,c) in zip(e,st): q.position=p;q.color=(*c,1) if len(c)==3 else c
        return n.outputs[0]
    def bump(s,h,dist,st=1.,nor=None): return s('Bump',{'Height':h,'Distance':dist,'Strength':st,**({'Normal':nor} if nor else {})})
def mesh(name,v,f,mt,rest=None,uv=None,col=None):
    o=add_mesh(name,v,f,mt,col=col)
    for nm,a in (('rest',rest),('puv',uv)):
        if a is not None: a=np.c_[a,np.zeros(len(a))] if a.shape[1]==2 else a;x=o.data.attributes.new(nm,'FLOAT_VECTOR','POINT');x.data.foreach_set('vector',a.astype('f').ravel())
    return o
def newmat(n): m=bpy.data.materials.new(n);m.use_nodes=True;return m,N(m)
class Rig:
    def __init__(s,v): k=s.k=mh.skeleton(v);s.n=k['names'];s.i={b:j for j,b in enumerate(s.n)};s.h=X(k['head']);s.t=X(k['tail']);s.par=k['par'];s.w=k['w'];s.reset()
    def reset(s): s.R=np.tile(np.eye(3),(len(s.n),1,1));s.T=np.zeros((len(s.n),3))
    def fk(s,loc,glob,root=(np.eye(3),np.zeros(3))):
        """loc: 뼈→부모 기준 추가 회전, glob: 뼈→전체 회전(부모 위치는 유지)"""
        for j,b in enumerate(s.n):
            p=s.par[j];Rp,Tp=(s.R[p],s.T[p]) if p>=0 else root;h=Rp@s.h[j]+Tp
            R=glob[b] if b in glob else (Rp@loc[b] if b in loc else Rp);s.R[j]=R;s.T[j]=h-R@s.h[j]
    def skin(s,v,W): A=W@np.concatenate([s.R.reshape(-1,9),s.T],1);return np.einsum('nij,nj->ni',A[:,:9].reshape(-1,3,3),v)+A[:,9:]
    def pt(s,b,p): j=s.i[b];return s.R[j]@p+s.T[j]
EXP={k:U+n for k,n in dict(cl0='eye-right-closure',cl1='eye-left-closure',sl0='eye-right-slit',sl1='eye-left-slit',op0='eye-right-opened-up',op1='eye-left-opened-up',bu0='eyebrows-right-up',bu1='eyebrows-left-up',bd0='eyebrows-right-down',bd1='eyebrows-left-down',bi0='eyebrows-right-inner-up',bi1='eyebrows-left-inner-up',be0='eyebrows-right-extern-up',be1='eyebrows-left-extern-up',
  corner='mouth-corner-puller',open='mouth-open',dep='mouth-depression',depr='mouth-depression-retraction',elev='mouth-elevation',retr='mouth-retraction',upr='mouth-upward-retraction',part='mouth-part-later',parl='mouth-parling',pur='mouth-pursing',prot='mouth-protusion',comp='mouth-compression',nc='nose-compression',ne0='nose-right-elevation',ne1='nose-left-elevation',plat='neck-platysma').items()}
EXP.update(ch0='cheek/r-cheek-volume-incr',ch1='cheek/l-cheek-volume-incr',ct0='cheek/r-cheek-trans-up',ct1='cheek/l-cheek-trans-up',bag0='eyes/r-eye-bag-incr',bag1='eyes/l-eye-bag-incr')
class Auntie:
    def __init__(s,q=1.):
        s.q=q;v,vt,G=shape.base();s.v0=v;s.rig=Rig(v);s.E={k:target_x(n) for k,n in EXP.items()}
        bf=G['body'];F=np.array([[a for a,b in f] for f in bf]);c=v[F].mean(1);uvc=np.array([[vt[b] for a,b in f] for f in bf]).mean(1);cavf=(uvc[:,0]>.75)&(uvc[:,1]<.14)&(c[:,1]>4);s.eyec=[(lambda e:(e.min(0)+e.max(0))/2)(v[np.unique([a for f in G[f'helper-{k}-eye'] for a,b in f])]) for k in 'rl']
        s.eR=float(np.ptp(v[np.unique([a for f in G['helper-l-eye'] for a,b in f])][:,0])/2)
        hf=(c[:,1]>2.95)&(np.hypot(c[:,0],(c[:,2]-.35)*.75)<.60+.32*ss(3.3,3.0,c[:,1])+.3*ss(3.85,4.05,c[:,1]))
        # ---- 머리·목 표면
        s.hs=Part(s,F[hf],2);s.cavd=np.tile(cavf[hf],len(s.hs.F)//int(hf.sum()))
        s.skinmat(v,F,vt,bf);s.head=mesh('skin',X(s.hs.v),s.hs.F,s.sm,uv=paint.uvn(s.hs.v),rest=s.hs.v)
        cm,n=newmat('입안');z_=n('SeparateXYZ',{0:n.attr('rest')}).node.outputs[2];n.set(**{'Base_Color':n.ramp(n('MapRange',{0:z_,1:1.05,2:1.40}),[(0,(.05,.008,.008)),(.45,(.17,.03,.027)),(.85,(.40,.105,.085)),(1,(.44,.13,.105))]),'Roughness':.32,'Subsurface_Weight':.5,'Subsurface_Radius':(1,.4,.3),'Subsurface_Scale':.008});s.head.data.materials.append(cm);s.head.data.polygons.foreach_set('material_index',s.cavd.astype('i4'))
        # ---- 손
        W=s.rig.w;hi=[j for j,b in enumerate(s.rig.n) if b[:5] in('wrist','finge','metac')];hw=W[:,hi].sum(1);s.ha=Part(s,F[(hw[F].mean(1)>.02)|((np.abs(c[:,0])>3.3)&(c[:,1]>-.5))],2);hc=s.handcol(s.ha,vt,bf);kn=s.handgeo();s.hand=mesh('hand',X(s.ha.v),s.ha.F,s.handmat(),rest=s.ha.v,col=hc);x_=s.hand.data.attributes.new('kn','FLOAT_VECTOR','POINT');x_.data.foreach_set('vector',kn.astype('f').ravel())
        s.teeth(G);s.eyes();s.lashbrow(G);s.hair(q);s.clothes(F)
    # ------------------------------------------------ 피부
    def skinmat(s,v,F,vt,bf):
        def go():
            L=cv2.imread(HERE+'/dl/mpfb2/src/mpfb/data/textures/mpfb_lips.jpg',0)/255.;lp=np.zeros(len(v))
            for f in bf:
                for a,b in f: lp[a]=max(lp[a],L[int((1-vt[b][1])*2047),int(vt[b][0]*2047)]) if vt[b][0]>.64 and vt[b][1]>.16 and abs(v[a,0])<1 else lp[a]
            P=s.hs;ld=(P.S@lp)[P.F];Q=np.concatenate([P.v[P.F],P.N[P.F],ld[...,None]],-1);fc=P.v[P.F].mean(1);fn=P.N[P.F].mean(1);keep=(fc[:,2]>.35)&~s.cavd
            rad=np.stack([fc[:,0],0*fc[:,0],fc[:,2]-.55],1);vis=(fn*nrm(rad)).sum(1)>-.15;keep&=vis;M,hit=paint.bake(Q[keep],paint.uvn(P.v)[P.F][keep]);lips=paint.gf(np.clip(M[...,6],0,1),1.5)
            C,h,d,r,sw=paint.paint(M[...,:3],M[...,3:6],s.marks(lp),lips);return dict(C=C.astype('f2'),h=h.astype('f2'),d=d.astype('f2'),r=r.astype('f2'),s=sw.astype('f2'))
        t=cache('skin',('paint.py','shape.py','mh.py'),go);m,n=newmat('피부');s.sm=m;uv=n.attr('puv');I=lambda nm,a:n('TexImage',{'Vector':uv},image=img(nm,a),extension='EXTEND')
        col=I('skinC',t['C']);h=I('skinH',np.dstack([t['h'],t['r'],t['s']]).astype('f'));dy=n('TexImage',{'Vector':uv},image=img('skinD',np.dstack([t['d'][...,:3],np.ones(t['h'].shape,'f')])),extension='EXTEND');sh=n('SeparateColor',{0:h});r=sh.node.outputs[1];sd=n('SeparateColor',{0:dy})
        s.dyn=[n('Value') for _ in range(3)];hh=sh
        for k in range(3): hh=n.m('MULTIPLY_ADD',sd.node.outputs[k],s.dyn[k],hh)
        fine=n('TexNoise',{'Vector':n.attr('rest'),'Scale':95.,'Detail':3.});hh=n.m('MULTIPLY_ADD',fine,.03,hh)
        n.set(**{'Base_Color':col,'Roughness':r,'Specular_IOR_Level':.42,'Normal':n.bump(hh,SC*.01*2.1),'Subsurface_Weight':sh.node.outputs[2],'Subsurface_Radius':(.80,.38,.22),'Subsurface_Scale':.0040,'Sheen_Weight':.06,'Sheen_Roughness':.4,'Coat_Weight':.12,'Coat_Roughness':.28})
    def marks(s,lp):
        """이정표(dm). 눈 좌우 끝은 눈꺼풀 정점에서"""
        v=s.v0;l=np.where(lp>.5)[0];mc=v[l[np.argmax(v[l,0])]];e=s.eyec[1];P=s.hs.v;m=(np.linalg.norm(P-e,axis=1)<s.eR*1.12)&(P[:,2]>e[2]+.02);r=P[m];hair=lambda Q:scalpf(Q)
        return dict(eye=np.array([e[0],e[1],e[2]+s.eR]),out=r[np.argmax(r[:,0])],inn=r[np.argmin(r[:,0])],mc=mc,ala=np.array([.17,4.90,1.36]),brow=e[1]+.245,chin=4.27,scalp=hair)
    def handcol(s,P,vt,bf):
        im=cv2.imread(HERE+'/dl/mpfb2/src/mpfb/data/textures/mpfb_fingernails.jpg',0)/255.;nl=np.zeros(len(s.v0))
        for f in bf:
            for a,b in f: nl[a]=max(nl[a],im[int((1-vt[b][1])*2047),int(vt[b][0]*2047)])
        k=P.v;c=np.array([.50,.285,.185])*(1+.07*noise(k,3,3)+.05*noise(k,14,4))[:,None];r=np.random.default_rng(2);tip=[s.rig.k['tail'][s.rig.i[f'finger{f}-3.{x}']] for f in range(1,6) for x in 'LR'];d=cKDTree(tip).query(k)[0];c+=(np.array([.60,.27,.19])-c)*(np.exp(-(d/.18)**2)*.6)[:,None]
        kn=[s.rig.k['head'][s.rig.i[f'finger{f}-{j}.{x}']] for f in range(2,6) for j in (1,2,3) for x in 'LR'];d=cKDTree(kn).query(k)[0];c+=(np.array([.47,.21,.14])-c)*(np.exp(-(d/.13)**2)*.45)[:,None]
        for i in r.choice(len(k),34): c+=(np.array([.24,.12,.07])-c)*(np.exp(-(np.linalg.norm(k-k[i],axis=1)/r.uniform(.012,.03))**4)*r.uniform(.25,.6))[:,None]
        nl=np.clip(P.S@nl,0,1);s.nail=nl;return c+(np.array([.66,.36,.30])-c)*(nl*.95)[:,None]
    def handmat(s):
        """마디 주름은 정점에 넣은 '관절에서의 거리'로 셰이더가 가늘게 그린다"""
        m,n=newmat('손');r=n.attr('rest');sx=n('SeparateXYZ',{0:n.attr('kn')});t_,mk,nl=sx,sx.node.outputs[1],sx.node.outputs[2];a=n('TexVoronoi',{'Vector':r,'Scale':46.},feature='DISTANCE_TO_EDGE');b=n('TexNoise',{'Vector':r,'Scale':9.,'Detail':5.});wob=n('TexNoise',{'Vector':r,'Scale':16.})
        cr=n.m('MULTIPLY',n.m('POWER',n.m('ABSOLUTE',n.m('COSINE',n.m('MULTIPLY_ADD',t_,105.,n.m('MULTIPLY',wob,5.)))),.6),n.m('MULTIPLY',mk,1.3));h=n.m('ADD',n.m('MULTIPLY_ADD',n.m('MINIMUM',a,.25),1.2,n.m('MULTIPLY',b,.9)),cr);h=n.m('MULTIPLY',h,n.m('SUBTRACT',1.,nl))
        n.set(**{'Base_Color':n.attr('Col','Color'),'Roughness':n.m('MULTIPLY_ADD',nl,-.28,.52),'Specular_IOR_Level':.4,'Normal':n.bump(h,.0042),'Subsurface_Weight':1.,'Subsurface_Radius':(1.,.36,.18),'Subsurface_Scale':.0045});return m
    def handgeo(s):
        """손등 힘줄·핏줄을 살짝 돋우고 관절 거리 속성을 만든다"""
        P=s.ha;k=P.v;K=s.rig.k;I=s.rig.i;best=np.full(len(k),9.);kt=np.zeros(len(k));off=np.zeros(len(k))
        for x,sd in (('L',1),('R',-1)):
            hd=lambda b:K['head'][I[b+'.'+x]];f0=nrm(hd('finger3-1')-hd('wrist'));p0=nrm(np.cross(f0,hd('finger2-1')-hd('finger5-1'))*sd);pal=np.cross(X(f0*1e-3)-X(f0*0),[0,0,1]) if 0 else p0;dor=ss(-.1,.5,-(P.N@pal)*(1 if True else 1))
            for f in range(1,6):
                for j in (1,2,3):
                    h=hd(f'finger{f}-{j}');b=nrm(K['tail'][I[f'finger{f}-{j}.{x}']]-h);r=k-h;t=r@b;d=np.linalg.norm(r,axis=1);m=d<best;best[m]=d[m];kt[m]=t[m]
                if f>1: a,b_=hd('wrist'),hd(f'finger{f}-1');u=np.clip(((k-a)@(b_-a))/((b_-a)@(b_-a)),.15,1);d=np.linalg.norm(k-a-u[:,None]*(b_-a),axis=1);dl=np.sqrt(np.maximum(0,d**2-((k-a-u[:,None]*(b_-a))@p0)**2));off+=.014*np.exp(-(dl/.028)**2)*dor*(d<.35)*np.sin(np.pi*np.clip(u,.0,1))**.5
        v_=noise(k*np.array([1,1,1]),5,6,2);off+=.007*np.exp(-(v_/.10)**2)*(best>.13);P.off=P.N*off[:,None];return np.stack([kt,np.exp(-(best/.085)**2),s.nail],1)
    # ------------------------------------------------ 이·혀
    def teeth(s,G):
        gu=np.unique([a for f in G['helper-upper-teeth'] for a,b in f]);gl=np.unique([a for f in G['helper-lower-teeth'] for a,b in f]);s.tg=(gu,gl);vu,vl=s.v0[gu],s.v0[gl]
        tm,n=newmat('이');n.set(**{'Base_Color':n.attr('Col','Color'),'Roughness':.16,'Subsurface_Weight':.6,'Subsurface_Radius':(1,.8,.6),'Subsurface_Scale':.006,'Coat_Weight':.5,'Coat_Roughness':.05,'Normal':n.bump(n('TexNoise',{'Vector':n.attr('rest'),'Scale':18.}),.0012)});s.to=[]
        wd=np.array([.082,.068,.075,.070,.070,.095,.095])*.88
        for up,vv in ((1,vu),(0,vl)):
            hw,zf=np.ptp(vv[:,0])/2*.78,vv[:,2].max()-.062;w=wd if up else wd*np.array([.68,.85,.92,1,1,1.1,1.1]);arc=lambda t:np.array([hw*np.sin(t),zf-hw*1.18*(1-np.cos(t))])
            tt=np.linspace(0,1.7,400);pp=np.array([arc(t) for t in tt]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))];cen=np.cumsum(w)-w/2;ts=np.interp(cen*.93,L,tt);y0=(vv[:,1].min()-.004 if up else vv[:,1].max()-.035);r=np.random.default_rng(4+up);T=[]
            for sd in (-1,1):
                for k,(t,ww) in enumerate(zip(ts,w)): c=arc(t);T.append((sd*c[0],c[1],-sd*np.arctan2(hw*1.18*np.sin(t),hw*np.cos(t)),ww,(.105,.092,.10,.088,.085,.08,.075)[k]*(1 if up else .86),(.030,.028,.036,.045,.05,.06,.06)[k],r.normal(0,.03),r.normal(0,.004)))
            sg=1 if up else -1
            def f(P):
                d=np.full(len(P),9.)
                for x,z,a,ww,h,dp,tw,dy in T:
                    c_,s_=np.cos(a+tw),np.sin(a+tw);qx=(P[:,0]-x)*c_-(P[:,2]-z)*s_;qz=(P[:,0]-x)*s_+(P[:,2]-z)*c_;qy=(P[:,1]-y0-dy)*sg;yy=qy-h*.5;hx=ww*.475*(1-.16*ss(h*.4,h*1.1,qy)-.05*ss(h*.15,0,qy));e=np.stack([np.abs(qx)-hx+.016,np.abs(yy)-h*.56+.016,np.abs(qz+.25*yy*0)-dp*(1-.45*ss(h*.5,0,qy))+.016],1);d=np.minimum(d,np.linalg.norm(np.maximum(e,0),axis=1)+np.minimum(e.max(1),0)-.016)
                return d
            lo=np.array([-hw-.12,y0-.06 if up else y0-.24,zf-hw*1.5]);hi=np.array([hw+.12,y0+.24 if up else y0+.06,zf+.09]);v,fa=mesh_sdf(f,lo,hi,.0085);cc_=np.array([.70,.60,.44])*(1+.05*noise(v,14,5))[:,None]*(1-.22*ss(.05,.10,(v[:,1]-y0)*sg))[:,None]*(1-.30*ss(.18,.34,np.abs(v[:,0])))[:,None]
            def gm(P): 
                t=np.arctan2(P[:,0]/hw,(P[:,2]-(zf-hw*1.18))/(hw*1.18));r_=np.hypot(P[:,0]/hw,(P[:,2]-(zf-hw*1.18))/(hw*1.18));wv=np.min([np.abs(P[:,0]-a[0])+np.abs(P[:,2]-a[1]) for a in T],0);y=(P[:,1]-y0)*sg;return np.maximum(np.abs((r_-1)*hw)-(.045 if up else .034),np.maximum(.082+.45*np.maximum(.0,.03-wv)-y,y-(.19 if up else .135))*.9)-.006
            gv,gf_=mesh_sdf(gm,lo,hi+np.array([0,.05,0]),.012);o=mesh('tooth',X(v),fa,tm,rest=v,col=cc_);g_=mesh('gum',X(gv),gf_,s.gum(),rest=gv);s.to.append((o,X(v),g_,X(gv)))
        tf=np.array([[a for a,b in f] for f in G['helper-tongue']]);s.tn=Part(s,tf,2);tm2,n=newmat('혀');n.set(**{'Base_Color':(.42,.13,.115,1),'Roughness':.38,'Subsurface_Weight':.7,'Subsurface_Radius':(1,.4,.3),'Subsurface_Scale':.01,'Normal':n.bump(n('TexNoise',{'Vector':n.attr('rest'),'Scale':45.}),.002)});s.tno=mesh('tongue',X(s.tn.v),s.tn.F,tm2,rest=s.tn.v)
    def gum(s):
        if not hasattr(s,'_g'): s._g,n=newmat('잇몸');n.set(**{'Base_Color':(.42,.12,.10,1),'Roughness':.25,'Subsurface_Weight':.6,'Subsurface_Radius':(1,.4,.3),'Subsurface_Scale':.01,'Coat_Weight':.3})
        return s._g
    # ------------------------------------------------ 눈
    def eyes(s):
        R=s.eR;s.eo=[];wm,n=newmat('안구');th=n.attr('ir','Fac');ph=n.attr('rest')
        rad=n('TexNoise',{'Vector':n('VectorMath',{0:ph,1:(1.,1.,1.)},operation='MULTIPLY'),'Scale':1.,'Detail':4.},noise_dimensions='3D')
        ir=n.ramp(th,[(0,(.002,.002,.002)),(.155,(.002,.002,.002)),(.18,(.075,.028,.010)),(.27,(.12,.045,.014)),(.36,(.040,.016,.007)),(.425,(.012,.007,.005)),(.47,(.20,.17,.15)),(.53,(.60,.53,.48)),(1.,(.58,.45,.40))])
        k=n.m('MULTIPLY_ADD',rad,1.5,.25);irm=n('Mix',{0:1.,6:ir,7:n('CombineColor',{0:k,1:k,2:k})},2,data_type='RGBA',blend_type='MULTIPLY')
        ve=n('TexNoise',{'Vector':n.attr('vein'),'Scale':3.2,'Detail':6.,'Roughness':.62});vm=n.m('MULTIPLY',n.ramp(n.m('ABSOLUTE',n.m('SUBTRACT',ve,.5)),[(0,(1,1,1)),(.028,(0,0,0))]),n.ramp(th,[(.5,(0,0,0)),(1.,(.55,.55,.55))]));sc=n('Mix',{0:vm,6:ir,7:(.42,.10,.07,1)},2,data_type='RGBA')
        n.set(**{'Base_Color':n('Mix',{0:n.ramp(th,[(.43,(0,0,0)),(.47,(1,1,1))]),6:irm,7:sc},2,data_type='RGBA'),'Roughness':.45,'Specular_IOR_Level':.2,'Subsurface_Weight':.35,'Subsurface_Radius':(1,.6,.45),'Subsurface_Scale':.006})
        cm=bpy.data.materials.new('각막');cm.use_nodes=True;t=cm.node_tree;t.nodes.clear();n=N(cm);o=t.nodes.new('ShaderNodeOutputMaterial');fr=n('Fresnel',{'IOR':1.38});mx=n('MixShader',{0:n.m('MULTIPLY',fr,1.1),1:n('BsdfTransparent'),2:n('BsdfGlossy',{'Roughness':.035})});t.links.new(mx,o.inputs[0]);s.cm=cm
        TH_=np.concatenate([np.linspace(0,.60,46),np.linspace(.62,np.pi,40)]);sg=72;f=[(i*sg+j,i*sg+(j+1)%sg,(i+1)*sg+(j+1)%sg,(i+1)*sg+j) for i in range(len(TH_)-1) for j in range(sg)];a=np.linspace(0,2*np.pi,sg,endpoint=False);L=.46
        for i in (0,1):
            z=np.where(TH_<L,R*np.cos(L)-.010-.006*(TH_/L-1)*0+.004*(TH_/L)**2,R*np.cos(TH_)*.998);r=np.where(TH_<L,R*np.sin(TH_),R*np.sin(TH_)*.998);r=np.maximum(r,1e-5)
            mk=lambda r,z:np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),z[:,None]*np.ones(sg)],-1).reshape(-1,3)      # z 앞쪽(dm)
            v=mk(r,z);A=np.tile(a,len(TH_));tr=np.repeat(TH_,sg);b=mesh('eye',X(v),f,wm,rest=np.stack([np.cos(A)*9,np.sin(A)*9,tr*9+7*i],1));x=b.data.attributes.new('ir','FLOAT','POINT');x.data.foreach_set('value',tr.astype('f'));x=b.data.attributes.new('vein','FLOAT_VECTOR','POINT');x.data.foreach_set('vector',(np.stack([np.cos(A)*3.2,np.sin(A)*3.2,tr*.9],1)+i*7).astype('f').ravel())
            Rc=R*1.004+.0125*np.exp(-(TH_/.36)**4);vc=mk(np.maximum(Rc*np.sin(TH_),1e-5),Rc*np.cos(TH_));cc_=mesh('cornea',X(vc),f,cm);s.eo.append((b,v,cc_,vc,tr))
    # ------------------------------------------------ 눈썹·속눈썹
    def lashbrow(s,G):
        r=np.random.default_rng(12);s.lm=hmat('눈썹털',.4,.5);P=s.hs;ey=s.eyec[1]
        # 눈썹: 표면 정점에 뿌리
        x=np.abs(P.v[:,0]);y=P.v[:,1];th=np.arctan2(x,P.v[:,2]-.55)*.78;cx=.275;by=ey[1]+.245;u=(th-(cx-.135))/.36;mid=by+.030-.55*(u-.55)**2*.20+.01;wd=.026*ss(-.02,.22,u)*(1-.72*ss(.45,1.02,u))+.003;w=np.exp(-((y-mid)/wd)**4)*(u>0)*(u<1)*(P.v[:,2]>.8)*(P.N[:,2]>.1)
        T=P.F[w[P.F].max(1)>.05];n=820;tw=w[T].mean(1);i=r.choice(len(T),n,p=tw/tw.sum());ab=r.dirichlet((1,1,1,1),n);s.bS=sp.csr_matrix((ab.ravel(),(np.repeat(np.arange(n),4),T[i].ravel())),(n,len(P.v)));p=s.bS@P.v;nn=nrm(s.bS@P.N);ub=s.bS@u;ok=r.random(n)<np.clip((s.bS@w)*1.3,0,1);s.bS=s.bS[ok];p,nn,ub=p[ok],nn[ok],ub[ok];n=len(p);sd=np.sign(p[:,0]);up=np.stack([sd*(.55+.6*ub),1.0-1.35*ub,-.25*ub],1);up=up-(up*nn).sum(1)[:,None]*nn;d=nrm(nrm(up)+.22*nn+r.normal(size=(n,3))*.13);L=r.uniform(.032,.058,n)*(1-.35*np.abs(ub-.5));K=6;t=np.linspace(0,1,K)
        s.bD=XV(d[:,None]*(t[None]*L[:,None])[...,None]-nn[:,None]*(t[None]**2*L[:,None]*.20)[...,None]+nn[:,None]*.002)
        g=r.random(n)<.10;col=np.where(g[:,None],np.array([.30,.27,.24]),np.array([.046,.029,.021])*r.uniform(.7,1.6,(n,1)));s.br=Strands('brow',X(p)[:,None]+s.bD,r.uniform(.0006,.0010,n),col,s.lm)
        # 속눈썹: 도우미 띠의 뿌리 가장자리
        s.la=[]
        for g_,ln,num,cu in (('eyelashes-2',.045,60,1),('eyelashes-1',.020,26,-1)):
            for k,sd in (('r',-1),('l',1)):
                f=np.array([[a for a,b in q_] for q_ in G[f'helper-{k}-{g_}']]);idx=np.unique(f);d=np.linalg.norm(s.v0[idx]-s.eyec[0 if sd<0 else 1],axis=1);E=np.sort(np.stack([f,np.roll(f,-1,1)],-1).reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);e=u[c==1];dd=np.linalg.norm(s.v0[e].mean(1)-s.eyec[0 if sd<0 else 1],axis=1);e=e[dd<np.quantile(dd,.42)];n=num;i=r.integers(0,len(e),n);a=r.random(n);S=sp.csr_matrix((np.c_[a,1-a].ravel(),(np.repeat(np.arange(n),2),e[i].ravel())),(n,len(s.v0)));p=S@s.v0;ec=s.eyec[0 if sd<0 else 1];o=nrm(p-ec);o=nrm(o*np.array([1.1,.35,1])+np.array([sd*.18,cu*.10,.1])+r.normal(size=(n,3))*.10);L=ln*r.uniform(.6,1.1,n);t=np.linspace(0,1,6);D=XV(o[:,None]*(t[None]*L[:,None])[...,None]+np.array([0,cu,0])*(t[None]**2*L[:,None]*.45)[...,None]);s.la.append((S,D,Strands('lash',X(p)[:,None]+D,np.full(n,.0006),np.full((n,3),.018),s.lm),cu,0 if sd<0 else 1))
    # ------------------------------------------------ 파마머리
    def hair(s,q):
        r=np.random.default_rng(21);P=s.hs;w=scalpf(P.v)*(P.N@np.array([0,0,0.])+1);T=P.F;tw=w[T].mean(1)*np.linalg.norm(np.cross(P.v[T[:,2]]-P.v[T[:,0]],P.v[T[:,3]]-P.v[T[:,1]]),axis=1);nl=int(1500*min(1,q+.25));per=int(20*q)+2;K=26
        i=r.choice(len(T),nl,p=tw/tw.sum());ab=r.dirichlet((1,1,1,1),nl);p=(P.v[T[i]]*ab[...,None]).sum(1);nn=nrm((P.N[T[i]]*ab[...,None]).sum(1));t=np.linspace(0,1,K)
        crown=np.array([.10,6.12,.25]);fl=p-crown;fr=ss(.75,1.25,p[:,2])*ss(5.45,5.75,p[:,1]);fl=nrm(fl);fl=fl*(1-fr)[:,None]+fr[:,None]*np.stack([np.sign(p[:,0]-.18)*(.55+.4*np.abs(p[:,0])),.25+0*fr,.15*np.ones(nl)],1);fl[:,1]-=.45*ss(5.9,5.2,p[:,1]);bk=ss(5.3,4.7,p[:,1]);fl+=r.normal(size=(nl,3))*.35;fl-=(fl*nn).sum(1)[:,None]*nn;fl=nrm(fl)
        top=ss(5.3,6.0,p[:,1]);edge=np.clip(scalpf(p),0,1);Ln=r.uniform(.42,.62,nl)*(1-.42*bk);hgt=(.15+.13*top+.05*r.random(nl))*(1-.55*bk)*(.55+.45*ss(.3,1.,edge));side=ss(5.55,5.2,p[:,1])*ss(4.6,4.9,p[:,1])*(np.abs(p[:,0])>.45);hgt*=1-.45*side;Ln*=1-.3*side
        c=p[:,None]+nn[:,None]*(hgt[:,None]*(1-np.exp(-t[None]*4.5)))[...,None]+fl[:,None]*(Ln[:,None]*(t[None]**1.25))[...,None]+np.array([0,-1,0])*(t[None]**2*Ln[:,None]*.28)[...,None]
        kd=cKDTree(P.v);cl=c.reshape(-1,3);d,j=kd.query(cl);h=((cl-P.v[j])*P.N[j]).sum(1);mn=np.repeat((t*.10)[None],nl,0).ravel();cl=cl+P.N[j]*np.maximum(0,mn-h)[:,None];c=cl.reshape(nl,K,3)
        tg=nrm(np.gradient(c,axis=1));a1=nrm(np.cross(tg,nn[:,None]+1e-3));a2=np.cross(tg,a1);cr=r.uniform(.060,.100,nl)*(1-.10*side);tn=r.uniform(1.6,2.6,nl)*r.choice([-1,1],nl);ph0=r.uniform(0,6.28,nl);rr=cr[:,None]*ss(0,.35,t)[None]*(1-.15*t[None])
        n=nl*per;li=np.repeat(np.arange(nl),per);ph=ph0[li]+r.normal(0,.35,n);k_=1+r.normal(0,.16,n);an=ph[:,None]+(tn[li]*2*np.pi*(1+r.normal(0,.05,n)))[:,None]*t[None]
        A=np.cos(an)[...,None]*a1[li]+np.sin(an)[...,None]*a2[li];off=r.normal(size=(n,3));off=(off-(off*nn[li]).sum(1)[:,None]*nn[li])*.020;fz=np.stack([np.sin(t[None]*r.uniform(5,14,(n,1))+r.uniform(0,6.28,(n,1))) for _ in range(3)],-1)*(r.gamma(1.1,.0035,n)[:,None]*t[None])[...,None]
        st=c[li]+A*(rr[li]*k_[:,None])[...,None]*1.+off[:,None]*(1+.6*t)[None,:,None]+fz;st-=(A[:,:1]*(rr[li]*k_[:,None])[:,:1,None]);ln=r.uniform(.80,1.0,n);it=np.clip(t[None]*ln[:,None]*(K-1),0,K-1.001);f0=it.astype(int);st=st[np.arange(n)[:,None],f0]*(1-(it-f0))[...,None]+st[np.arange(n)[:,None],f0+1]*(it-f0)[...,None]
        s.hK=t;s.hP=X(st);s.li=li;gp=.10+.30*ss(1.0,.6,np.abs(p[li,0])*0+np.where(p[li,2]>.6,1-.55*ss(.45,.75,np.abs(p[li,0])),1))+.12*(r.random(nl)[li]<.18);g=r.random(n)<gp;dk=np.array([.020,.0115,.0085])*r.uniform(.6,1.7,(n,1));col=np.where(g[:,None],np.array([.42,.385,.345])*r.uniform(.6,1.1,(n,1)),dk)
        s.hr=Strands('perm',s.hP,r.uniform(.0011,.0018,n)/min(1,max(q,.25))**.5,col,hmat('머리카락',.28,.34));s.sp_=np.zeros((nl,3));s.sv=np.zeros((nl,3));s.last=None;s.kv=r.uniform(.8,1.25,nl);s.ln_=Ln
    # ------------------------------------------------ 옷
    def clothes(s,F):
        def go(key):
            u,f=mh.compact(F);Sv,f2=mh.cc(f,len(u));v=Sv@s.v0[u];Nn=mh.normals(v,f2);w=Sv@s.rig.w[u];n=s.rig.n;ix=lambda fn:np.array([j for j,b in enumerate(n) if fn(b)]);arm=ix(lambda b:b[:5] in('upper','lower','wrist','finge','metac') and 'leg' not in b);hd=ix(lambda b:b[:4] in('neck','head'));sp1=n.index('spine01');aw=w[:,arm].sum(1);o={};m=(v[:,1]>-2.2)&(v[:,1]<4.6)
            if key=='vest': t=m&(aw<.55);o['v'],o['f']=cloth.vest(v[t],Nn[t]);b=w[t].copy();ka=(.25+.60*ss(2.6,3.1,v[t][:,1]))[:,None];b[:,sp1]+=(b[:,arm]*(1-ka)).sum(1)+b[:,hd].sum(1)*.75;b[:,arm]*=ka;b[:,hd]*=.25;o['w']=cloth.weights(o['v'],v[t],b,k=40)
            if key=='bl': t=m&(np.abs(v[:,0])<4.4);o['v'],o['f']=cloth.blouse(v[t],Nn[t]);b=w[t].copy();b[:,sp1]+=b[:,hd].sum(1)*.6;b[:,hd]*=.4;o['w']=cloth.weights(o['v'],v[t],b,k=24)
            if key=='pa': t=(v[:,1]<1.2)&(np.abs(v[:,0])<2.6)&(aw<.2);o['v'],o['f']=cloth.pants(v[t],Nn[t]);o['w']=cloth.weights(o['v'],v[t],w[t],k=24)
            if key=='sh': t=v[:,1]<-6.8;o['v'],o['f']=cloth.shoes(v[t],Nn[t]);wf=np.zeros((len(o['v']),len(n)));wf[:,n.index('foot.L')]=o['v'][:,0]>0;wf[:,n.index('foot.R')]=o['v'][:,0]<=0;o['w']=wf
            return dict(v=o['v'].astype('f4'),f=o['f'].astype('i4'),w=o['w'].astype('f4'))
        s.cl=[];o={}
        for k in ('vest','bl','pa','sh'): r_=cache(k+'cl',('shape.py','mh.py'),lambda:go(k),extra=''.join(inspect.getsource(x) for x in (dict(vest=cloth.vest,bl=cloth.blouse,pa=cloth.pants,sh=cloth.shoes)[k],cloth.Grid,cloth.smooth)));o.update({k+a:r_[a] for a in 'vfw'})
        for k,mt in (('vest',s.vestmat()),('bl',s.blmat()),('pa',s.pamat()),('sh',s.shmat())): v=o[k+'v'].astype(float);f_=o[k+'f'];c_=v[f_].mean(1);f_=f_[~((np.abs(c_[:,0])<np.where(c_[:,1]>3.05,1.25,.92))&(np.hypot(c_[:,0],(c_[:,2]-.30+.10*(c_[:,1]-3.8))/.86)>.80)&~((c_[:,2]>.1)&(np.abs(c_[:,0])<.60)))] if k=='bl' else f_;ob=mesh(k,X(v),f_,mt,rest=v);s.cl.append((ob,X(v),sp.csr_matrix(np.where(o[k+'w']<.004,0,o[k+'w']))))
        s.zipper(o)
    def zipper(s,o):
        m,n=newmat('지퍼');n.set(**{'Base_Color':(.10,.10,.11,1),'Metallic':.85,'Roughness':.32});v=o['vestv'].astype(float);kd=cKDTree(v)
        for sd in (-1,1):
            y=np.linspace(-.95,4.05,330);x=sd*(.035+.30*ss(2.0,4.0,y)**1.1-.012);c=[]
            for a,b in zip(x,y): k=np.where((np.abs(v[:,1]-b)<.05)&(np.abs(v[:,0]-a)<.05)&(v[:,2]>.2))[0];c.append(v[k][:,2].max()-.02 if len(k) else np.nan)
            c=np.array(c);ok=~np.isnan(c)
            if ok.sum()<20: continue
            c=np.interp(y,y[ok],c[ok]);from_=paint.gf(c,4);p=np.stack([x,y,from_],1);r=.016*(1+.35*np.sign(np.sin(np.arange(330)*np.pi/1.5)));vv,ff=tube(p,r,8);d,i=kd.query(vv,k=6);w=np.asarray(o['vestw'])[i].mean(1);s.cl.append((add_mesh('zip',X(vv),ff,m),X(vv),sp.csr_matrix(w)))
    def vestmat(s):
        m,n=newmat('조끼');r=n.attr('rest');sx=n('SeparateXYZ',{0:r});y=sx.node.outputs[1];w=n('TexNoise',{'Vector':n('VectorMath',{0:r,1:(1.,.55,1.)},operation='MULTIPLY'),'Scale':5.5,'Detail':6.,'Roughness':.55});w2=n('TexNoise',{'Vector':r,'Scale':150.,'Detail':1.})
        st=n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',n.m('SUBTRACT',3.55,y),.56)),0.);ln=n.m('LESS_THAN',n.m('ABSOLUTE',n.m('SUBTRACT',n.m('PINGPONG',st,.5),.022)),.010);ang=n.m('ARCTAN2',sx,n.m('SUBTRACT',sx.node.outputs[2],.35));dash=n.m('GREATER_THAN',n.m('FRACT',n.m('MULTIPLY',ang,42.)),.35);sw=n.m('MULTIPLY',ln,dash)
        n.set(**{'Base_Color':n('Mix',{0:sw,6:(.105,.010,.034,1),7:(.30,.07,.12,1)},2,data_type='RGBA'),'Roughness':.58,'Specular_IOR_Level':.32,'Sheen_Weight':.25,'Sheen_Roughness':.35,'Sheen_Tint':(1.,.6,.75,1),'Normal':n.bump(n.m('ADD',w,n.m('MULTIPLY',w2,.05)),.0125,.6)});return m
    def blmat(s):
        """잔꽃무늬 블라우스: 보로노이 칸마다 꽃 하나(잎 5장)"""
        m,n=newmat('블라우스');r=n.attr('rest');base=(.50,.43,.45,1);col=base
        for sc,off,pc,cc_ in ((3.6,(0,0,0),(.27,.085,.30,1),(.72,.45,.10,1)),(5.2,(3.3,1.7,9.1),(.50,.16,.25,1),(.75,.62,.35,1)),(7.5,(7.3,4.7,2.1),(.10,.20,.13,1),(.10,.20,.13,1))):
            vo=n('TexVoronoi',{'Vector':n('VectorMath',{0:r,1:off},operation='ADD'),'Scale':sc,'Randomness':.75},out='Distance');no=vo.node;d=n('VectorMath',{0:n('VectorMath',{0:n('VectorMath',{0:r,1:off},operation='ADD'),1:(sc,)*3},operation='MULTIPLY'),1:n('VectorMath',{0:no.outputs['Position'],1:(sc,)*3},operation='MULTIPLY')},operation='SUBTRACT');sx=n('SeparateXYZ',{0:d});a=n.m('ARCTAN2',sx.node.outputs[1],n.m('ADD',sx,sx.node.outputs[2]));ra=n.m('SEPARATE',0) if 0 else vo
            pet=n.m('MULTIPLY_ADD',n.m('ABSOLUTE',n.m('COSINE',n.m('MULTIPLY',a,2.5))),.14,.15);k=n.m('LESS_THAN',ra,pet);col=n('Mix',{0:n.m('MULTIPLY',k,.9),6:col,7:pc},2,data_type='RGBA');col=n('Mix',{0:n.m('LESS_THAN',ra,.075),6:col,7:cc_},2,data_type='RGBA')
        w=n('TexNoise',{'Vector':r,'Scale':5.,'Detail':5.});w2=n('TexNoise',{'Vector':r,'Scale':190.});n.set(**{'Base_Color':col,'Roughness':.72,'Specular_IOR_Level':.3,'Sheen_Weight':.2,'Subsurface_Weight':.12,'Subsurface_Scale':.02,'Normal':n.bump(n.m('MULTIPLY_ADD',w2,.03,w),.016,.7)});return m
    def pamat(s):
        m,n=newmat('바지');r=n.attr('rest');w=n('TexNoise',{'Vector':r,'Scale':3.,'Detail':5.});w2=n('TexNoise',{'Vector':r,'Scale':120.});n.set(**{'Base_Color':(.022,.023,.028,1),'Roughness':.75,'Sheen_Weight':.3,'Normal':n.bump(n.m('MULTIPLY_ADD',w2,.05,w),.02,.7)});return m
    def shmat(s):
        m,n=newmat('신발');r=n.attr('rest');y=n('SeparateXYZ',{0:r}).node.outputs[1];sole=n.m('LESS_THAN',y,-8.09);v=n('TexVoronoi',{'Vector':r,'Scale':22.});n.set(**{'Base_Color':n('Mix',{0:sole,6:(.17,.15,.17,1),7:(.62,.58,.54,1)},2,data_type='RGBA'),'Roughness':.65,'Normal':n.bump(n.m('MULTIPLY',v,n.m('SUBTRACT',1.,sole)),.006,.8)});return m
    # ------------------------------------------------ 자세
    def handt(s,i,h):
        """tiger 손 좌표 → 사람 손바닥 중심(무대 좌표), 손가락 방향 f, 손바닥 방향 p, 굽힘"""
        sd=-1 if i==0 else 1;x,y,z=h;ax=abs(x);low=float(ss(-1.75,-2.35,z));hd=float(ss(-1.55,-1.15,z));out=float(ss(.75+.28*hd,1.2+.05*hd,ax));z2=float(np.interp(z,[-3.1,-2.42,-1.9,-1.5,-1.0,-.54,.33,1.0],[-2.0,-.98,-.55,-.20,.43,.66,1.03,1.56]))
        P=np.array([x*(.55+.06*low*out-.13*hd*(1-out)-.03*hd*out),y*(.60-.14*hd),z2-.98*low*out]);P[1]=P[1]*(1-low*out)+low*out*-.24
        wh=low*out;wr=hd*out;wf=hd*(1-out);wc=max(0,1-wh-wr-wf);P[2]-=.25*wf;P[0]-=sd*.03*wf;ce=float(ss(.55,.15,ax))
        f=wh*np.array([sd*.10,-.10,-1.])+wr*np.array([sd*.10,-.12,1.])+wf*np.array([-sd*(.12+.6*ce),-.28*(1-ce),.95-.2*ce])+wc*np.array([-sd*.92,-.10,.40]);p=wh*np.array([-sd*1.,.10,0])+wr*np.array([-sd*.1,-1.,-.05])+wf*np.array([-sd*(.95-.8*ce),.30+.75*ce,.0])+wc*np.array([0,1.,.12]);cu=wh*.38+wr*.10+wf*.10+wc*.16;return P,f,p,cu
    def pose(s,q,T=0.,dt=1/24):
        q={**dict(x=0,z=0,sq=0,lean=0,twist=0,yaw=0,pitch=0,roll=0,hx=0,hz=0,jaw=.0,smile=.8,brow=(0,0),tilt=(0,0),puff=0,lu=(-.30,-.30),ll=(-.55,-.55),cu=(0,0),gx=0,gz=0,pup=1,breath=0,leg=((0,0),(0,0)),hands=(None,None),hrot=((0,0,0),(0,0,0)),hf=(None,None),curl=(None,None),wind=.012,tooth=0.),**q};cl=lambda a,lo=0.,hi=1.:float(min(hi,max(lo,a)))
        g=s.rig;loc={};gl={}
        # ---- 몸통·목
        Re=lambda p,r,y:rot('Z',y)@rot('Y',r)@rot('X',p)
        root=(rot('Z',q['twist']*.6)@rot('Y',q['lean']*.5),np.array([q['x'],0,q['z']+min(0,q['sq'])*.35]));slump=-q['hz']*.9+max(0,-q['sq'])*1.2
        for b,k in (('spine03',.4),('spine02',.35),('spine01',.25)): loc[b]=Re(slump*.35*k,q['lean']*.7*k,q['twist']*.55*k)
        a=(q['pitch']*.85+slump*.12,q['roll']*.9+q['hx']*.3,q['yaw']*.9)
        for b,k in (('neck01',.17),('neck02',.17),('neck03',.16),('head',.50)): loc[b]=Re(a[0]*k,a[1]*k,a[2]*k)
        br=q['breath'];sh=.05*max(0,q['sq'])*8+.012*br
        for c,sd in (('L',1),('R',-1)): loc['clavicle.'+c]=rot('Y',-sd*sh)
        for i,(c,sd) in enumerate((('R',-1),('L',1))):
            rx,lz=q['leg'][i];loc['upperleg01.'+c]=rot('Y',sd*.105)@rot('X',rx*1.2);loc['lowerleg01.'+c]=rot('X',cl(lz*3,0,1.2));loc['foot.'+c]=rot('Y',-sd*.105)
        g.fk(loc,gl,root)
        # ---- 팔 IK
        if not hasattr(s,'vn'):
            v=s.cl[0][1];vn=nrm(vnorm(v,np.array([p.vertices[:] for p in s.cl[0][0].data.polygons])));o_=np.where((vn*(v-np.array([0,-.12,0]))*[1,1,0]).sum(1)>.05)[0][::6];s.vn=vn[o_];s.vk=(v[o_],s.cl[0][2][o_])
        cs=g.skin(*s.vk);kd=cKDTree(cs)
        for i,(c,sd) in enumerate((('R',-1),('L',1))):
            h=q['hands'][i];h=np.array([sd*1.22,-.42,-2.42]) if h is None else np.array(h,float);P,f,p,cu=s.handt(i,h)
            if q['hf'][i] is not None: f,p=q['hf'][i]
            cu=q['curl'][i] if q['curl'][i] is not None else cu;hr=np.array(Euler(q['hrot'][i]).to_matrix());f=nrm(hr@np.asarray(f,float));p=np.asarray(p,float);p=hr@p;p=nrm(p-f*(p@f));j=g.i;rs=root[0]
            P=rs@(P-np.array([0,0,-1.6]))+np.array([0,0,-1.6])+root[1]
            d,k=kd.query(P);nn=g.R[g.i['spine01']]@s.vn[k];pen=(P-cs[k])@nn
            con=float(ss(.30,.14,pen))*(d<.45)*(1-low_(h));p=nrm(p*(1-con)-nn*con*1.);f=nrm(f-p*(f@p));P=P+nn*max(0,.115-pen)*(d<.6);P=P+nn*.085*con*float(ss(.42,.22,np.linalg.norm(P-Pp))) if i else P;Pp=P
            wr=P-f*.20-p*.0;up,lo,wb='upperarm01.','lowerarm01.','wrist.';S0=g.h[j[up+c]];E0=g.h[j[lo+c]];W0=g.h[j[wb+c]];L1=np.linalg.norm(E0-S0);L2=np.linalg.norm(W0-E0)
            hi=cl((wr[2]+.1)/1.0);loc['clavicle.'+c]=rot('Y',-sd*(sh+.22*hi));g.fk(loc,gl,root);S=g.pt(up+c,S0);d=wr-S;D=np.linalg.norm(d);
            if D>(L1+L2)*.992: d*=(L1+L2)*.992/D;D=np.linalg.norm(d);wr=S+d
            u=d/D;co=(L1*L1+D*D-L2*L2)/(2*L1*D);pole=np.array([sd*(.45+.35*hi),.55,-.75]);pole=nrm(pole-u*(pole@u));sn=L1*math.sqrt(max(0,1-co*co));bs=None
            for w_ in (0,.25,-.25,.5,-.5,.8,-.8,1.1,-1.1,1.5,-1.5):                # 팔이 조끼에 파묻히지 않는 팔꿈치 방향 찾기
                pl=rotv(u,w_)@pole;E=S+u*L1*co+pl*sn;sm_=np.concatenate([E+(wr-E)*np.linspace(0,.95,7)[:,None],S+(E-S)*np.linspace(.6,.95,3)[:,None]]);d_,k_=kd.query(sm_);nk=(g.R[g.i['spine01']]@s.vn[k_].T).T;pn=((sm_-cs[k_])*nk).sum(1);cost=np.clip(.125-pn,0,.5)[d_<.6].sum()*4+.12*abs(w_)
                if bs is None or cost<bs[0]: bs=(cost,pl,E)
            pole,E=bs[1],bs[2]
            u1,w1=nrm(E-S),nrm(wr-E);u0,w0=nrm(E0-S0),nrm(W0-E0);n0=nrm(np.cross(u0,w0));n1=np.cross(u1,w1);n1=nrm(n1) if np.linalg.norm(n1)>.02 else nrm(np.cross(u1,-pole))
            fr=lambda a,b:np.stack([a,np.cross(b,a),b],1);RU=fr(u1,n1)@fr(u0,n0).T;RL=fr(w1,n1)@fr(w0,n0).T
            f0=nrm(g.h[j['finger3-1.'+c]]-W0);t0=g.h[j['finger2-1.'+c]]-g.h[j['finger5-1.'+c]];p0=nrm(np.cross(f0,t0)*sd);t0=np.cross(p0,f0)*sd;tt=np.cross(p,f)*sd;RH=np.stack([f,p,tt],1)@np.stack([f0,p0,t0],1).T
            # 손목 비틀림을 아래팔에 나눔
            Q=Quaternion(Matrix(RH@RL.T).to_quaternion());ax=Vector(w1);pr=Vector((Q.x,Q.y,Q.z)).dot(ax);tw=2*math.atan2(pr,Q.w);tw=(tw+math.pi)%(2*math.pi)-math.pi
            gl[up+c]=gl['upperarm02.'+c]=RU;gl[lo+c]=rotv(w1,tw*.30)@RL;gl['lowerarm02.'+c]=rotv(w1,tw*.65)@RL;gl[wb+c]=RH
            for m_ in range(1,5): loc.pop(f'metacarpal{m_}.{c}',0)
            ax0=nrm(np.cross(f0,p0))
            for fi in range(2,6):
                sp_=(fi-3.5)*.05*(1-cu)
                for k,am in ((1,.95),(2,1.15),(3,.75)): loc[f'finger{fi}-{k}.{c}']=rotv(ax0,cu*am*(1+.12*(fi-2))-(.18 if k==1 else .10)*(1-cu))
            for k,am in ((2,.6),(3,.7)): loc[f'finger1-{k}.{c}']=rotv(ax0,cu*am*.6)
        g.fk(loc,gl,root)
        # ---- 표정 계수
        jaw=cl((q['jaw']-.05)/.9);sm=q['smile'];e={};hap=cl((sm-.2)/1.,0,1);sad=cl(-(sm-.35)/1.2);jh=cl(jaw*2.2)*hap;e['corner']=(.06+.62*hap)*(1-.18*jh);e['part']=.45*jh;e['open']=jaw*.86*(1-.28*jh);e['depr']=.55*sad;e['dep']=.35*sad;e['upr']=0.;e['elev']=.22*jh;e['parl']=0.;e['comp']=.15*sad*(1-cl(jaw*4));lau=hap*cl(jaw*2.2)
        ey=[]
        for i in (0,1):
            c_=cl((q['lu'][i]+.30)/1.30);wd=cl((-.30-q['lu'][i])/.75);lw=cl((q['ll'][i]+.55)/1.5);cu=cl(q['cu'][i],-1,1);e[f'cl{i}']=c_*.98;e[f'op{i}']=.10*(1-c_)+wd*1.7;e[f'sl{i}']=.10*hap+.55*lw*(1-c_)+.25*max(0,cu)*(1-c_);b,t=q['brow'][i],q['tilt'][i];e[f'bu{i}']=cl(b*.75);e[f'bd{i}']=cl(-b*.9)+.55*cl(-t);e[f'bi{i}']=1.0*cl(t,0,1.3)*(1-.5*hap);e[f'be{i}']=.0;e[f'ch{i}']=.35*max(0,q['puff'])+.35*hap*(.4+lau);e[f'ct{i}']=.30*hap+.35*lau;e[f'bag{i}']=.35*hap+.3*lau;ey.append(c_)
        e['nc']=.6*cl(-min(q['tilt']))
        for k,a_ in q.get('exp',{}).items(): e[k]=e.get(k,0)+a_
        s.dyn[0].node.outputs[0].default_value=cl(.25*hap+.9*lau+.35*cl(max(q['cu'])),0,1.3);s.dyn[1].node.outputs[0].default_value=cl(.95*max(0,max(q['brow']))+.45*cl(max(q['tilt'])),0,1.2);s.dyn[2].node.outputs[0].default_value=cl(.95*cl(-min(q['tilt']))+.5*cl(max(q['tilt'])))
        dv=np.zeros_like(s.v0)
        for k,a_ in e.items():
            if abs(a_)>1e-3: i_,d_=s.E[k];dv[i_]+=d_*a_
        vb=s.v0+dv
        if abs(q['gz'])>0: pass
        # ---- 안구
        hj=g.i['head'];RH_,TH_=g.R[hj],g.T[hj];vh=None
        def lids(v):
            for i,c in enumerate(s.eyec):
                r=v-c;d=np.linalg.norm(r,axis=1);R=s.eR*1.012;f_=ss(.15,.45,r[:,2]/(d+1e-6));m=(d<R)&(f_>0);v[m]+=(r[m]/d[m][:,None])*((R-d[m])*f_[m])[:,None]
            return v
        vb2=lids(vb);W=lambda P,ex=None:g.skin(X(P.S@vb2+getattr(P,'off',0)) if ex is None else ex,P.W)
        hv=lids(s.hs.S@vb2);hw=g.skin(X(hv),s.hs.W);setv(s.head,hw);setv(s.tno,W(s.tn));setv(s.hand,W(s.ha))
        for (o,tv,go_,gv),idx in zip(s.to,s.tg):
            A,B=s.v0[idx],vb[idx];a0,b0=A.mean(0),B.mean(0);U_,_,Vt=np.linalg.svd((A-a0).T@(B-b0));Rk=(U_@np.diag([1,1,np.sign(np.linalg.det(U_@Vt))])@Vt).T;B3=np.array([[1,0,0],[0,0,-1],[0,1,0]],float);Rk=B3@Rk@B3.T;a1,b1=X(a0),X(b0)
            for ob,v in ((o,tv),(go_,gv)): setv(ob,((v-a1)@Rk.T+b1)@RH_.T+TH_)
        for i,(b,v,co_,vc,tr) in enumerate(s.eo):
            Rg=rot('Z',cl(q['gx'],-.8,.8)*.62+(.015 if i==0 else -.015))@rot('X',-cl(q['gz'],-.8,.8)*.5);c=X(s.eyec[i]);vv=v.copy();k=ss(.44,.20,tr)*(q['pup']*.92-1);vv[:,:2]*=(1+k*.55)[:,None]
            for ob,z in ((b,vv),(co_,vc)): setv(ob,(XV(z)@Rg.T+c)@RH_.T+TH_)
        # ---- 눈썹·속눈썹
        s.br.set((s.bS@hw)[:,None]+s.bD@RH_.T)
        for S,D,st,cu,i in s.la: a_=ey[i]*(1.05 if cu>0 else .1);D2=D@rot('X',a_).T;st.set(((X(S@vb2))[:,None]+D2)@RH_.T+TH_)
        # ---- 옷(숨쉬기: 가슴이 조금 나옴)
        for ob,v,w in s.cl:
            vv=v
            if br and ob.name[:4] in('vest','bl','zip'): m=ss(-1.3,-.6,v[:,2])*ss(-.1,-.35,v[:,2])*ss(.75,.55,np.abs(v[:,0]));vv=v.copy();vv[:,1]-=.012*br*m*(v[:,1]<.0);vv[:,2]+=.006*br*m
            setv(ob,g.skin(vv,w))
        # ---- 머리카락 스프링(곱슬 묶음마다)
        C=X(np.array([0,5.4,.5]))@RH_.T+TH_;Rw=RH_.copy()
        if s.last is None: s.last=(C,np.zeros(3),Rw)
        V=(C-s.last[0])/dt+0;om=(Rw-s.last[2])/dt;A=np.clip((V-s.last[1])/dt,-60,60);tipv=(s.hP[::len(s.li)//len(s.kv),-1]-X(np.array([0,5.4,.5])))[:len(s.kv)]@om.T;n_=4;h_=dt/n_
        for _ in range(n_): s.sv+=(-A*.9-tipv*6-260*s.kv[:,None]*s.sp_-14*s.sv)*h_;s.sp_+=s.sv*h_
        s.last=(C,V,Rw);m=np.linalg.norm(s.sp_,axis=1);o_=s.sp_*(np.minimum(m,.10)/(m+1e-9))[:,None]
        if q['wind']: o_=o_+np.outer(np.sin(T*4.1+np.arange(len(s.kv))*.37)+.5*np.sin(T*7.3+np.arange(len(s.kv))),(1.,.3,.2))*q['wind']*.25
        s.hr.set(s.hP@RH_.T+TH_+(s.hK**1.6)[None,:,None]*o_[s.li][:,None]);bpy.context.view_layer.update()
def low_(h): return float(ss(-1.75,-2.35,h[2])*ss(.75,1.2,abs(h[0])))
def vnorm(v,f):
    f=np.asarray(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=np.zeros_like(v);[np.add.at(o,f[:,k],n) for k in range(3)];return o
def target_x(n): d=mh.target(n);i=np.where(np.abs(d).sum(1)>0)[0];return i,d[i]
def scalpf(P):
    """머리 나는 곳 0~1 (dm)"""
    a=np.abs(np.arctan2(P[...,0],P[...,2]-.55));hl=np.interp(a,[0,.35,.65,.85,1.0,1.12,1.25,1.42,1.6,1.8,2.0,2.4,3.15],[5.80,5.80,5.74,5.62,5.46,5.20,5.02,5.12,5.34,5.28,4.95,4.62,4.52]);hl=hl+.012*np.sin(P[...,0]*41+P[...,2]*30)+.010*np.sin(P[...,0]*87);return ss(hl-.015,hl+.075,P[...,1])
class Part:
    """몸 면 일부를 Catmull-Clark 로 lv 번 나눈 조각: v=S@원래 정점, W 가중치"""
    def __init__(s,ch,F,lv):
        n=len(ch.v0);u,f=mh.compact(F);S=sp.csr_matrix((np.ones(len(u)),(np.arange(len(u)),u)),(len(u),n))
        for _ in range(lv): A,f=mh.cc(f,S.shape[0]);S=(A@S).tocsr()
        s.S=S;s.F=f;s.v=S@ch.v0;s.N=mh.normals(s.v,f);w=S@ch.rig.w;w[w<.003]=0;w/=w.sum(1)[:,None];s.W=sp.csr_matrix(w)
import cv2
Char=Auntie
