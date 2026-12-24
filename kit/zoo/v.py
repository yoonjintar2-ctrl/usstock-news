import sys,cv2,numpy as np
o=[]
for f in sys.argv[2:]:
    i=cv2.imread(f,-1);a=i[...,3:]/255.;b=np.array([150,175,120]);o.append((i[...,:3]*a+b*(1-a)).clip(0,255).astype('uint8'))
cv2.imwrite(sys.argv[1],np.hstack(o))
