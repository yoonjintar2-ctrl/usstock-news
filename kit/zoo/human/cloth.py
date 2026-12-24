"""옷: 몸 표면 거리장을 격자에서 부풀리고 매끈하게 한 뒤 잘라 껍질로 만든다(조끼·블라우스·바지·신발). 단위 dm, x 옆 y 위 z 앞"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from skimage.measure import marching_cubes
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smax(a,b,k): h=np.clip(.5-.5*(b-a)/k,0,1);return b*(1-h)+a*h+k*h*(1-h)
def smin(a,b,k): return -smax(-a,-b,k)
def nse(p,f,seed,oc=3):
    r=np.random.default_rng(seed);o=np.zeros(p.shape[:-1]);a=1.
    for k in range(oc):
        for _ in range(5): d=r.normal(size=3);d/=np.linalg.norm(d);o+=a*np.sin((p@d)*f*r.uniform(.7,1.4)+r.uniform(0,6.28))
        f*=2.;a*=.5
    return o/5
def smooth(v,f,n=8,a=.55,b=-.57):
    """격자 자국 없애기(Taubin)"""
    import scipy.sparse as sp
    i=np.r_[f[:,0],f[:,1],f[:,2],f[:,1],f[:,2],f[:,0]];j=np.r_[f[:,1],f[:,2],f[:,0],f[:,0],f[:,1],f[:,2]];A=sp.csr_matrix((np.ones(len(i)),(i,j)),(len(v),)*2);A.data[:]=1;A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(n):
        for k in (a,b): v=v+k*(A@v-v)
    return v,f
class Grid:
    def __init__(s,lo,hi,h): s.lo=np.array(lo,float);s.h=h;n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1;s.n=n;s.P=np.stack(np.meshgrid(*[s.lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).astype('f')
    def body(s,v,N):
        """부호 거리: 가까운 정점 6개의 법선 평면 평균"""
        t=cKDTree(v);P=s.P.reshape(-1,3).astype('f');o=np.empty(len(P),'f')
        for a in range(0,len(P),200000):
            p=P[a:a+200000];d,i=t.query(p,k=6);w=1/(d+1e-3)**2;w/=w.sum(1)[:,None];pl=((p[:,None]-v[i])*N[i]).sum(-1);q=(pl*w).sum(1);o[a:a+200000]=np.where(d[:,0]<.12,q,np.where(d[:,0]<.25,np.sign(q),np.sign(pl[:,0]))*d[:,0])
        return o.reshape(s.n)
    def mesh(s,d):
        v,f,_,_=marching_cubes(np.pad(d,1,constant_values=1.),0,spacing=(s.h,)*3);return smooth(v+s.lo-s.h,f)
def weights(v,bv,bw,k=20,p=1.5,sm=.06):
    d,i=cKDTree(bv).query(v,k=k);w=1/(d+sm)**p;w/=w.sum(1)[:,None];import scipy.sparse as sp;return (sp.csr_matrix((w.ravel(),i.ravel(),np.arange(0,len(v)*k+1,k)),(len(v),len(bv)))@bw).astype('f')
def close(d,r,s,h):
    """틈 메우기: r 만큼 부풀렸다 줄이는 근사(가우시안 섞기)"""
    a=gf(d,s/h);return smin(d,a-r*.0,.12)
def vest(v,N,G=None):
    g=Grid((-2.15,-1.5,-1.35),(2.15,4.35,2.0),.030);P=g.P;x,y,z=P[...,0],P[...,1],P[...,2];d=g.body(v,N);d0=d;ax=np.abs(x)
    d=smin(d,gf(d,(9,9,9)),.15);d=gf(d,1.2)
    # 아래로 갈수록 여유 있게 떨어짐
    th=np.arctan2(x,z-.35);u=(3.55-y)/.56;fr=u-np.floor(u);puff=np.abs(np.sin(np.pi*fr))**.5
    off=.16+.03*ss(2.7,3.1,y)*ss(.8,1.1,ax)+.10*puff*ss(3.75,3.5,y)+.06*ss(1.6,-.2,y)+.020*nse(P*[1,2.2,1],5.,3)+(.026*np.sin(th*31+5*nse(P,1.5,4))+.018*np.sin(th*57+6*nse(P,2.3,6)))*np.clip(1.15-puff,0,1)*ss(4.0,3.6,y)+.022*np.abs(nse(P*[1.6,.8,1.6],6.,9))
    col=ss(3.62,3.80,y)                              # 세운 깃
    cr=np.sqrt((x/1.0)**2+((z-.30+.10*(y-3.8))/.86)**2);cd=(cr-(.86+.05*np.abs(np.sin(np.pi*np.clip((y-3.75)/.36,0,1)))**.6-.05*(y-3.8)))*.85
    d=np.maximum(d,(y-3.80)*.9+off);o=d-off;o=smin(o,np.maximum(np.maximum(cd,y-4.15+.12*ss(.2,1.1,z)),3.45-y),.10)
    inn=np.minimum(d-off+.075,np.where(y>3.5,cd+.075,9));sh=smax(o,-inn,.03)
    arm=1.40-.20*ss(2.2,3.0,y)*ss(3.7,3.0,y)-ax+.0*y;arm=np.where(y>1.95,-arm,-9);sh=smax(sh,arm,.05)
    gap=.035+.30*ss(2.0,4.0,y)**1.1;fg=np.where(z>.25,gap-ax,-9);sh=smax(sh,fg,.05);sh=smax(sh,-1.02-y-.10*ss(.9,.0,ax)*0,.05)
    return g.mesh(sh)
def blouse(v,N):
    g=Grid((-4.1,-.6,-1.3),(4.1,4.35,2.35),.036);P=g.P;x,y,z=P[...,0],P[...,1],P[...,2];d=g.body(v,N);ax=np.abs(x);d=gf(d,1.5)
    s=np.clip((ax-1.4)/2.5,0,1);arm=ss(1.5,1.9,ax)                # 소매 진행
    f=nse(P*[1,1,1],3.2,11);ri=np.sin((ax*.75-y*.66)*8+3.*f);el=np.exp(-((ax-2.85)/.42)**2)+.8*np.exp(-((ax-3.6)/.22)**2)
    off=.065+arm*(.05+.06*np.sin(np.pi*np.clip(s*1.05,0,1))+.05*f+.085*ri*(.40+el)+.055*np.abs(nse(P*[1.,1.,1.],4.5,12))-.02)+(1-arm)*(.02*f+.045*ss(.75,.4,ax)*ss(.4,.8,z))
    off=np.where(ax>1.5,np.maximum(off,.075),off);wx=(np.stack([ax,y,z],-1)@np.array([.55,-.56,.62],'f'));wx=wx-(3.28*.55-1.23*.56+1.12*.62);cuff=ss(.60,.68,wx)*arm;off=off*(1-cuff)+cuff*.10
    d=np.maximum(d,(y-3.92)+off);o=d-off;sh=smax(o,-np.where(ax>1.3,d-.02,o+.05),.02)
    # 깃: 셔츠 칼라
    cr=np.sqrt((x/1.0)**2+((z-.30+.10*(y-3.8))/.86)**2);fold=.70+.16*ss(4.12,3.80,y)+.10*ss(.3,1.1,z)*ss(4.0,3.7,y);co=np.abs((cr-fold)*.85)-.028;co2=np.abs((cr-.735-.05*(y-3.9))*.85)-.024
    ct=4.12-.10*ss(.2,1.1,z);co=np.maximum(np.maximum(co,y-ct),3.68-.22*ss(.4,1.1,z)-y+.0*x);co2=np.maximum(np.maximum(co2,y-ct),3.5-y);cl=np.maximum(co2,np.where(z>.3,.12+.36*ss(3.45,4.1,y)-ax,-9))
    neck=np.maximum(.72-cr,-9);sh=np.where(y>3.45,smax(sh,np.where(y>3.45,(.70-cr)*.85,-9),.02),sh);vn=np.where((z>.5)&(y>2.9),.42*ss(2.95,4.1,y)-ax,-9);sh=smax(sh,vn,.03);sh=np.minimum(sh,cl);sh=np.where(ax>2.6,smax(sh,wx-.86,.03),sh);sh=np.maximum(sh,-.4-y)
    return g.mesh(sh)
def pants(v,N,feet=-7.62):
    g=Grid((-2.5,-7.8,-1.4),(2.5,.6,1.7),.05);P=g.P;x,y,z=P[...,0],P[...,1],P[...,2];d=g.body(v,N);ax=np.abs(x);d=smin(d,gf(d,5),.1);d=gf(d,1.2);f=nse(P*[1,.6,1],2.6,21)
    kn=np.exp(-((y+4.2)/.5)**2)+ss(-6.6,-7.4,y);off=.10+.20*ss(-1.6,-4.5,y)+.04*f+.045*np.sin(y*9+3*f)*kn+.02*nse(P,6,22);o=d-off;sh=smax(o,-(o+.10),.02);sh=np.maximum(np.maximum(sh,y-.45),feet-y-.12*ss(.6,1.0,z));cr=np.where((np.abs(z-.2)<3),-9,-9);return g.mesh(sh)
def shoes(v,N):
    g=Grid((-3.0,-8.62,-1.1),(3.0,-6.95,2.6),.032);P=g.P;x,y,z=P[...,0],P[...,1],P[...,2];d=g.body(v,N);d2=d.copy()
    # 발바닥 평면 투영으로 밑창 윤곽
    k=np.argmin(np.abs(g.lo[1]+np.arange(g.n[1])*g.h+7.95));ol=gf(d[:,k],2)[:,None]*np.ones(d.shape);up=smin(d-.13,gf(d,4)-.10,.1);up=np.maximum(up,-8.12-y);up=smax(up,y+7.30-.12*ss(.6,-.4,z),.05);up=smin(up,1e9,.01)
    so=smax(ol-.17-.02*np.sin((y+8.3)*60)*ss(-8.1,-8.16,y),np.abs(y+8.23)-.17,.05);return g.mesh(smin(up,so,.03))
