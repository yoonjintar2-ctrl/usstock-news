from kit import *
# 정책: 의회 앞 증인석 다섯 자리
box(0, -.2, .93, 4.9, .85, .09, mat('wood', .32, coat=.6, bump=.05), .035); box(0, .1, .47, 4.6, .1, .86, mat('wood', .45, coat=.3, bump=.05), .03)
for i in range(5):
    x = -1.88 + i * .94; chair(x, -1.05, mat('acc' if i == 2 else 'dark', .42, coat=.25, bump=.12)); mic(x, -.12, .97); box(x + .02, -.38, .995, .34, .24, .012, mat('FFFFFF', .7), .004, (0, 0, .06 * (i - 2)))
box(0, 2.6, .45, 7.5, 2.2, .9, mat('base', .5), .05); capitol(0, 2.7, .9, .98, mat('FBFAF6', .55, bump=.05))
shoot((-3.0, -12.9, 4.4), (0, .3, 2.2), 50, -1.0, key=.85)
