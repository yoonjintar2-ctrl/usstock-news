import mh,numpy as np
M='macrodetails/'
OLD=.55
def macro():
    d={}
    for a,w in (('old',OLD),('young',1-OLD)):
        d[M+f'asian-female-{a}']=w
        for mu,wm in (('averagemuscle',.7),('minmuscle',.3)):
            for we,ww in (('averageweight',.80),('maxweight',.20)):
                d[M+f'universal-female-{a}-{mu}-{we}']=w*wm*ww
                d[M+f'height/female-{a}-{mu}-{we}-minheight']=w*wm*ww*.15
                d[f'breast/female-{a}-{mu}-{we}-averagecup-minfirmness']=w*wm*ww*.4
                d[M+f'proportions/female-{a}-{mu}-{we}-uncommonproportions']=w*wm*ww*.12
    return d
FACE={'head/head-round':.25,'head/head-oval':.25,'head/head-fat-incr':.08,'neck/neck-scale-horiz-decr':.55,'eyes/l-eye-scale-incr':.42,'eyes/r-eye-scale-incr':.42,'eyes/l-eye-height2-incr':.35,'eyes/r-eye-height2-incr':.33,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-upperlip-volume-incr':.35,'chin/chin-width-decr':.35,'chin/chin-jaw-drop-decr':.3,'mouth/mouth-angles-up':.25,'cheek/l-cheek-volume-incr':.30,'cheek/r-cheek-volume-incr':.30,'cheek/l-cheek-bones-incr':.25,'cheek/r-cheek-bones-incr':.22,
 'eyes/l-eye-epicanthus-in':.35,'eyes/r-eye-epicanthus-in':.35,'eyes/l-eye-bag-incr':.45,'eyes/r-eye-bag-incr':.5,'eyes/l-eye-eyefold-down':.35,'eyes/r-eye-eyefold-down':.38,
 'nose/nose-point-width-incr':.22,'nose/nose-scale-depth-decr':.18,'nose/nose-width2-incr':.2,'mouth/mouth-laugh-lines-in':.30,'neck/neck-double-incr':.35,'chin/chin-height-decr':.15,
 'mouth/mouth-scale-horiz-incr':.12,'eyes/l-eye-corner2-down':.15,'eyes/r-eye-corner2-down':.18,'asym/asym-mouth-1-l':.12,'asym/asym-nose-1-r':.10}
for a in 'lr': FACE.update({f'armslegs/{a}-upperarm-fat-decr':.6,f'armslegs/{a}-upperarm-shoulder-muscle-decr':.6,f'armslegs/{a}-lowerarm-fat-decr':.3})
FACE.update({'head/head-age-incr':.45,'measure/measure-shoulder-dist-decr':.45,'measure/measure-hips-circ-decr':.3,'measure/measure-thigh-circ-decr':.5,'eyes/l-eye-height2-incr':.6,'eyes/r-eye-height2-incr':.57})
def base():
    v,vt,G=mh.obj(mh.R+'/3dobjs/base.obj');return v+mh.mix({**macro(),**FACE}),vt,G
