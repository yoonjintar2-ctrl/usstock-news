from kit import *
# 큰일①: 바다 위 유조선과 앞쪽에 떠 있는 빨간 기뢰(호르무즈 기뢰 주장)
sea = mat('5C8DB8', .55)
cyl(0, 1.0, -.02, 4.6, .06, sea, 0, (0, 0, 0), 96)
def tk():
    H = mat('243447', .35, coat=.5); box(0, 0, .45, 5.4, 1.2, .9, H, .12); box(-.05, 0, .93, 5.1, 1.05, .06, mat('8A3B2E', .5), .02)
    box(-2.0, 0, 1.45, .9, .95, 1.0, mat('F4F1EA', .5), .05); box(-2.0, -.48, 1.75, .8, .02, .18, mat('2B4C7E', .15, coat=1), .01)
    cyl(-2.25, 0, 2.2, .12, .5, mat('acc2', .4), .02)
    for X in (-.9, .1, 1.1, 2.0): cyl(X, 0, 1.0, .07, .08, mat('metal', .3, 1), .01, (pi / 2, 0, 0)); tube([(X - .4, 0, 1.05), (X + .4, 0, 1.05)], .05, mat('metal', .3, 1))
grp(new(tk), .1, 1.4, -.1, .12)
def mine():
    M = mat('acc', .35, .3, coat=.5); ball(0, 0, 0, .42, M)
    for a, b in [(0, 0), (pi / 2, 0), (pi / 2, pi / 2), (pi / 2, pi), (pi / 2, -pi / 2), (pi / 4, pi / 4), (pi / 4, -3 * pi / 4), (3 * pi / 4, pi / 4), (3 * pi / 4, -3 * pi / 4)]:
        d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); cyl(*(d * .5), .06, .2, mat('metal', .3, 1), .01, d.to_track_quat('Z', 'Y').to_euler())
grp(new(mine), 1.9, -1.3, .25)
grp(new(mine), -2.4, -.6, .15, 0, .7)
shoot((-1.0, -9.8, 2.4), (.0, 0, .9), 50, -1.0)
