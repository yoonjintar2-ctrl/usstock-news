"""속도 재기: 같은 컴퓨터에서 옛 코드(base 커밋)와 지금 코드를 번갈아 그려 장당 초를 견준다. lab 일감 py:bench.py:이름,커밋,옷"""
import sys,os,subprocess,time,json
out,nm,base=sys.argv[1:4];w=sys.argv[4] if len(sys.argv)>4 else '';H=os.path.dirname(os.path.abspath(__file__));B='/tmp/benchbase'
W='''
import sys,time;sys.argv=['lab.py','/tmp/x.jpg','zoom:%s%s:idle@.4']
src=open('lab.py',encoding='utf-8').read().split("reset();q=.45")[0];exec(src)
reset();cam(720,1080,40,(0,-18,-1.1),(0,0,-1.95),68);t=time.time();g=nature.make('%s',1.,%r,1.);PR=props3d.Props(g);t1=time.time();R=[]
for a in ('idle','cheer'):
    go(g,PR,a,.8,20,3);t2=time.time();shot('/tmp/l.png');R.append(round(time.time()-t2,1))
print('BENCH',%r,'준비',round(t1-t,1),'장당',R,flush=True)
'''
if not os.path.exists(B): subprocess.run(f'mkdir -p {B} && cd {H}/../.. && git fetch -q --depth 1 origin {base} && git archive {base} kit/zoo | tar x -C {B}',shell=True,check=True)
for r in range(2):
    for tag,d in (('옛',B+'/kit/zoo'),('새',H)): open(d+'/_b.py','w').write(W%(nm,'',nm,w or None,tag));subprocess.run([sys.executable,'_b.py'],cwd=d)
import numpy as np,cv2;cv2.imwrite(out,np.zeros((40,40,3),'uint8'))
