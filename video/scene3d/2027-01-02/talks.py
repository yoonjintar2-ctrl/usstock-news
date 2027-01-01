from kit import *
# 이란: 둥근 회담 탁자와 여섯 의자(1/3 테헤란 외무장관 회담), 가운데 빨간 전화기 대신 빨간 서류철
W = mat('6E3F22', .3, coat=.8, bump=.04)
cyl(0, 0, .82, 1.6, .1, W, .03, v=96)
cyl(0, 0, .42, .2, .8, mat('dark', .4, .4), .02)
cyl(0, 0, .04, .8, .08, mat('dark', .4, .4), .02)
import math as _m
for i in range(6):
    a = 2 * pi * i / 6 + pi / 6; X, Y = 2.15 * _m.cos(a), 2.15 * _m.sin(a)
    grp(new(lambda: chair(0, 0, mat('acc2' , .45, coat=.3))), X, Y, 0, a - pi / 2 + pi)
paper(0, 0, .87, .45, .3, 3, 'FCFBF8', False)
box(-.5, .25, .94, .55, .7, .06, mat('acc', .4, coat=.5), .02, (0, 0, .5))
for q in (-1, 1): mic(q * .9, q * -.6 + .1, .87)
shoot((-.6, -8.8, 4.6), (0, 0, .8), 46, -.3)
