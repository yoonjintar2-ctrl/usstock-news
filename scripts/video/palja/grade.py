"""최종 색보정(후처리) — 완성된 프레임에 바로. 자막을 얹기 '전에' 쓴다.
  from grade import Grade
  G=Grade('hall')                 # 무대 hall|room|living, mood=None|'tense'|'warm', amount 0~1
  out=G(frame_bgr_uint8,i)        # i=프레임 번호(필름 입자만 바뀜)
같은 샷은 같은 Grade 로 처리한다. 화면 내용으로 자동 노출·자동 색을 재지 않으므로 밝기가 출렁이지 않는다.
얼굴을 흐리거나 선명하게 하는 단계는 없다(위치마다 정해진 밝기·색 + 빛번짐 + 입자)."""
import numpy as np, cv2
# 값은 모두 표시(감마) 공간. sh/hi=어두운/밝은 곳 색 더하기(B,G,R, 0~1), con=명암, vig=가장자리, top=천장 누르기, bot=바닥 누르기, bloom=번짐, veil=넓은 공기빛, sat=채도
P=dict(
 hall  =dict(sh=(.020,.004,-.008),hi=(-.022,.002,.018),con=.10,lift=.10,vig=.26,top=.16,bot=.10,bloom=.34,veil=.20,sat=1.02,grain=1.0),
 room  =dict(sh=(.012,-.002,-.004),hi=(-.050,-.004,.012),con=.14,lift=.02,vig=.24,top=.30,bot=.12,bloom=.26,veil=.14,sat=.97,grain=1.0),
 living=dict(sh=(.010,.002,-.004),hi=(-.018,-.002,.010),con=.16,lift=.05,vig=.16,top=.16,bot=.08,bloom=.18,veil=.07,sat=1.05,grain=.8))
MOOD=dict(tense=dict(sh=(.018,.004,-.010),hi=(.018,.004,-.014),con=.06,lift=-.10,vig=.12,sat=-.07,top=.06),
          warm =dict(sh=(-.006,.002,.010),hi=(-.022,.002,.014),con=-.03,lift=.08,vig=.02,sat=.03,bloom=.08,veil=.04))
class Grade:
    def __init__(s,set='room',mood=None,w=1080,h=1920,amount=1.,focus=(.5,.42),seed=0):
        p=dict(P.get(set,P['living']))
        if mood:
            for k,v in MOOD[mood].items(): p[k]=tuple(np.add(p[k],v)) if isinstance(v,tuple) else p[k]+v
        s.p,s.w,s.h,s.a=p,w,h,amount;a=amount
        # 1) 색 곡선: 밝기 올림(감마) → 부드러운 S → 어두운/밝은 곳 색
        x=np.linspace(0,1,256);g=x**(1/(1+p['lift']*a));c=p['con']*a;g=g+c*(g-.42)*4*g*(1-g)*.62;L=np.zeros((1,256,3),'f')
        for k in range(3): L[0,:,k]=g+a*(p['sh'][k]*4*g*(1-g)**3*1.6+p['hi'][k]*np.clip((g-.25)/.75,0,1)**1.2)
        s.L=np.clip(L*255,0,255).round().astype('uint8')
        # 2) 위치별 밝기(비네트·천장·바닥) — 가운데(얼굴·몸)는 1.0 그대로
        yy,xx=np.mgrid[0:h//4,0:w//4].astype('f');u=(xx/(w/4)-focus[0])/.62;v=(yy/(h/4)-focus[1])/.66;r=np.sqrt(u*u+v*v);t=lambda a_,b_,z:(lambda q:q*q*(3-2*q))(np.clip((z-a_)/(b_-a_),0,1))
        m=(1-p['vig']*a*t(.55,1.35,r))*(1-p['top']*a*(1-t(.0,.26,yy/(h/4))))*(1-p['bot']*a*t(.84,1.,yy/(h/4)));s.m=cv2.merge([cv2.resize(m.astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)]*3)
        # 3) 필름 입자: 미리 만든 큰 장을 프레임마다 어긋나게
        q=np.random.default_rng(seed);n=cv2.GaussianBlur(q.normal(size=(h+256,w+256)).astype('f'),(0,0),.75);n/=n.std();s.n=cv2.merge([n*p['grain']*a]*3);s.seed=seed
    def __call__(s,im,i=0):
        p,a=s.p,s.a
        if im.shape[:2]!=(s.h,s.w): raise ValueError(f'크기 {im.shape} != {(s.h,s.w)}')
        im=cv2.copyMakeBorder(im[2:-2,2:-2],2,2,2,2,cv2.BORDER_REPLICATE)    # 화면 끝 2줄 보수: 기존 film.py 는 맨 아래 두 줄이 배경으로 남아 검은 줄이 보인다
        sm=cv2.resize(im,(s.w//4,s.h//4),interpolation=cv2.INTER_AREA).astype('f')
        # 빛번짐: 아주 밝은 곳만(좁게) + 밝은 창·불빛이 공기를 채우는 넓은 빛
        y=sm.max(2);k=np.clip((y-150)/105,0,1);k=(k*k)[...,None]*sm;g1=cv2.GaussianBlur(k,(0,0),5);s2=cv2.resize(k,(s.w//16,s.h//16),interpolation=cv2.INTER_AREA);g2=cv2.resize(cv2.GaussianBlur(s2,(0,0),9),(s.w//4,s.h//4),interpolation=cv2.INTER_LINEAR)
        gl=(g1*p['bloom']*.45+g2*p['veil']*1.6)*np.array([.86,.96,1.08],'f')*a
        gl*=1-sm/255*.9                                                   # 이미 밝은 곳은 더 안 탄다(흰 털·흰 옷 보호)
        o=cv2.LUT(im,s.L)
        if abs(1+(p['sat']-1)*a-1)>1e-3:
            z=1+(p['sat']-1)*a;l=np.array([.114,.587,.299],'f');o=cv2.transform(o,np.eye(3,dtype='f')*z+(1-z)*l[None])
        o=cv2.multiply(o,s.m,dtype=cv2.CV_32F);o=cv2.add(o,cv2.resize(gl,(s.w,s.h),interpolation=cv2.INTER_LINEAR))
        r=np.random.default_rng((s.seed,int(i)));dy,dx=r.integers(0,256,2);o=cv2.add(o,s.n[dy:dy+s.h,dx:dx+s.w])  # 입자는 8비트로 바꾸기 전에 → 벽의 띠(밴딩)도 줄어든다
        return cv2.convertScaleAbs(cv2.max(o,0.))
if __name__=='__main__':
    import sys                                                            # python3 grade.py 무대 입력.jpg 출력.jpg [mood]
    f=cv2.imread(sys.argv[2]);cv2.imwrite(sys.argv[3],Grade(sys.argv[1],*(sys.argv[4:5]),w=f.shape[1],h=f.shape[0])(f),[1,95])
