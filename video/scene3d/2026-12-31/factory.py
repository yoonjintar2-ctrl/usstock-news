from kit import *
# 지표: 공장(톱니 지붕·굴뚝)과 계기판 53.9(50이 확장·위축의 경계), 옆에 기름통(원유 재고)
M = mat('F2EEE6', .6, bump=.04)
box(-1.2, .8, .7, 3.2, 1.8, 1.4, M, .03)
for i in range(4): v = bpy.data.meshes.new('r'); X = -2.6 + i * .8; v.from_pydata([(X, -.1, 1.4), (X + .8, -.1, 1.4), (X + .8, -.1, 2.0), (X, 1.7, 1.4), (X + .8, 1.7, 1.4), (X + .8, 1.7, 2.0)], [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); o = bpy.data.objects.new('r', v); col.objects.link(o); fin(o, mat('acc2', .4, coat=.4), smooth=False)
for X in (.0, .45): cyl(X, 1.3, 2.3, .16, 2.0, mat('mid', .5), .02)
gauge(1.95, -.6, 0, .539, .82, 'acc')
barrel(2.95, .9, 0, 'dark', .8)
shoot((-1.8, -9.6, 2.8), (.2, 0, 1.3), 50, -.6)
