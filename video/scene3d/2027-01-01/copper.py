from kit import *
# 구리 관세: 구리판(음극판) 더미와 감긴 구리선, 위로 솟은 빨간 화살표
Cu = mat('B87333', .28, 1, bump=.02)
for s in range(2):
    for i in range(7): box(-1.3 + s * .05, -.2 + s * 1.3, .05 + i * .1, 1.9, 1.1, .08, Cu, .015, (0, 0, random.uniform(-.06, .06)))
pts = [(math.cos(t) * .75 + 1.4, math.sin(t) * .75 - .3, .1 + t * .028) for t in [i * .25 for i in range(0, 320)]]
tube(pts, .055, Cu)
arrow(-1.25, -.5, .8, 2.0, 'acc', True, .8, .1)
shoot((-1.4, -9.2, 3.0), (.1, 0, 1.1), 50, -.4)
