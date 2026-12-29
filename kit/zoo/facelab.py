"""머리만 크게: facelab.py 출력.jpg 이름[:옷] [동작@각도,...]  기본 여덟 칸(옆·뒤·표정). lab 일감 py:facelab.py:이름 또는 py:facelab.py:이름,동작@각도,…"""
import sys
out,nm=sys.argv[1:3];C=sys.argv[3:] or ['idle@0','idle@35','idle@80','idle@180','laugh@0','cry@0','angry@15','doze@0']
sys.argv=['lab.py',out,'face:'+nm];src=open('lab.py',encoding='utf-8').read().split("reset();q=.45")[0];exec(src)
nm,_,wear=nm.partition('+');wear=wear or None
reset();cam(480,470,32,(0,-24,0),(0,0,0),100);g=nature.make(nm,1.,wear,1.);PR=props3d.Props(g);o=[];cy=bpy.context.scene.camera
for c in C:
    n,_,a=c.partition('@');a=float(a or 0);go(g,PR,n,act.ACTS[n][0]*(.47 if n!='idle' else .2),a,6);p=np.array((g.hd if nm!='magpie' else g.root).matrix_world.translation);z=p[2]+.1;cy.location=(p[0],-24,z+.5);cy.rotation_euler=(Vector((p[0],0,z))-cy.location).to_track_quat('-Z','Y').to_euler();cy.data.lens=36*24/3.5;t=time.time();shot('/tmp/l.png');print(c,round(time.time()-t,1),flush=True);o.append(lab(flat('/tmp/l.png'),f'{nm} {n} {a:.0f}'))
while len(o)%4: o.append(o[0]*0+200)
cv2.imwrite(out,np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]),[1,90])
