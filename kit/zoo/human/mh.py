"""MakeHuman CC0 자료(base.obj, *.target, 뼈대·가중치)를 직접 읽는 작은 파서 + Catmull-Clark 희소행렬"""
import numpy as np, json, os, scipy.sparse as sp
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dl/mh/makehuman/data')
def obj(path):
    v,vt,G=[],[],{};g='x'
    for l in open(path):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): G.setdefault(g,[]).append([tuple(int(y)-1 for y in x.split('/')[:2]) for x in l.split()[1:]])
    return np.array(v),np.array(vt),G
_c={}
def target(name,n=19158):
    """name: targets/ 아래 경로(확장자 없이) → (n,3) 이동량"""
    if name in _c: return _c[name]
    d=np.zeros((n,3));p=os.path.join(R,'targets',name+'.target')
    for l in open(p):
        if l[0]!='#' and l.strip(): a=l.split();d[int(a[0])]=[float(x) for x in a[1:4]]
    _c[name]=d;return d
def mix(names):
    d=0
    for k,w in names.items(): d=d+target(k)*w
    return d
def skeleton(v):
    d=json.load(open(R+'/rigs/default.mhskel'));J={k:v[i].mean(0) for k,i in d['joints'].items()};B=d['bones'];o=[]
    def add(b):
        if b in o: return
        if B[b]['parent']: add(B[b]['parent'])
        o.append(b)
    [add(b) for b in B];W=json.load(open(R+'/rigs/default_weights.mhw'))['weights'];w=np.zeros((len(v),len(o)))
    for i,b in enumerate(o):
        for k,x in W.get(b,[]): w[k,i]=x
    s=w.sum(1);w[s==0,o.index('root')]=1;w/=w.sum(1)[:,None]
    return dict(names=o,par=[o.index(B[b]['parent']) if B[b]['parent'] else -1 for b in o],head=np.array([J[B[b]['head']] for b in o]),tail=np.array([J[B[b]['tail']] for b in o]),w=w)
def cc(F,n):
    """Catmull-Clark 한 단계. F (m,4) 사각형, n 정점수 → (S 희소행렬, 새 면). 경계 모서리도 매끈하게"""
    F=np.asarray(F);m=len(F);E=np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1);U,inv,cnt=np.unique(E,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();ne=len(U);ef=inv.reshape(m,4)
    f=sp.csr_matrix((np.full(m*4,.25),(np.repeat(np.arange(m),4),F.ravel())),(m,n));bd=cnt==1
    e2v=sp.csr_matrix((np.full(ne*2,.5),(np.repeat(np.arange(ne),2),U.ravel())),(ne,n));e2f=sp.csr_matrix((np.ones(m*4),(inv,np.repeat(np.arange(m),4))),(ne,m))
    di=sp.diags(np.where(bd,0,.5));db=sp.diags(np.where(bd,1.,.5));e=db@e2v+(di@sp.diags(.5*np.ones(ne))@e2f)@f if True else 0
    # 내부: (v1+v2)/2*.5 + (f1+f2)/2*.5
    val=np.bincount(F.ravel(),minlength=n).astype(float);v2f=sp.csr_matrix((np.ones(m*4),(F.ravel(),np.repeat(np.arange(m),4))),(n,m));ev=np.bincount(U.ravel(),minlength=n).astype(float)
    v2e=sp.csr_matrix((np.ones(ne*2),(U.ravel(),np.repeat(np.arange(ne),2))),(n,ne));B=np.zeros(n,bool);B[U[bd].ravel()]=True;N=np.maximum(val,1)
    vi=sp.diags(1/N**2)@v2f@f+sp.diags(2/(N*np.maximum(ev,1)))@v2e@e2v+sp.diags((N-3)/N)
    vb=sp.diags(np.full(n,.5))+sp.diags(np.full(n,.25))@v2e@sp.diags(bd.astype(float))@e2v
    vv=sp.diags((~B).astype(float))@vi+sp.diags(B.astype(float))@vb;iso=sp.diags((val==0).astype(float));vv=sp.diags((val>0).astype(float))@vv+iso
    S=sp.vstack([vv,e,f]).tocsr();a=np.arange(m)+n+ne;NF=np.concatenate([np.stack([F[:,k],n+ef[:,k],a,n+ef[:,(k+3)%4]],1) for k in range(4)]);return S,NF
def cc_uv(uvf):
    """면별 UV (m,4,2) 를 같은 순서로 나눔"""
    c=uvf.mean(1);return np.concatenate([np.stack([uvf[:,k],(uvf[:,k]+uvf[:,(k+1)%4])/2,c,(uvf[:,k]+uvf[:,(k+3)%4])/2],1) for k in range(4)])
def compact(F): u,i=np.unique(np.asarray(F),return_inverse=True);return u,i.reshape(np.asarray(F).shape)
def normals(v,F):
    T=v[F];nr=np.cross(T[:,2]-T[:,0],T[:,3]-T[:,1]);o=np.zeros_like(v)
    for k in range(4): np.add.at(o,F[:,k],nr)
    return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
