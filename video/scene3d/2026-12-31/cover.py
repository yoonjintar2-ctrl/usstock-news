from kit import *
# 표지: 회의록 한 장이 '50,000'을 내리눌러 깨뜨렸다(앞쪽 '50'은 쓰러짐)
M = mat('dark', .32, .35, coat=.7)
text3d('000', .75, .1, 0, 1.75, M, .4)
text3d('50', -1.45, -.55, .0, 1.75, M, .4, (pi / 2, -.42, .12))
for i in range(10): q = .06 + .1 * random.random(); box(-.55 + random.uniform(-.5, .5), -.6 + random.uniform(-.5, .4), q / 2, q, q, q, M, .01, (random.random(), random.random(), random.random()))
grp(new(lambda: paper(0, 0, 0, 1.3, 0, 3, 'FCFBF8', False)), .75, .05, .92, .06, .95, .0, -.1)
cyl(1.15, -.45, 1.11, .3, .05, mat('acc', .45, coat=.3), .01)
shoot((-1.0, -9.6, 2.4), (-.3, 0, .8), 60, -.6, 3.2)
