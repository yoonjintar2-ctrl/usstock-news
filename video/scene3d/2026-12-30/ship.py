from kit import *
# 세계: 크루즈선과 여객기
w_ = mat('2F5E93', .1, coat=1); box(0, 3, .1, 40, 16, .2, w_, .02)
for i in range(120): ball(random.uniform(-8, 8), random.uniform(-4, 6), .14, random.uniform(.1, .22), w_, (2.4, 1, .45))
ship(-.2, 0, .12, .86, -.12); plane(1.9, .6, 3.0, .62, 2.75, .05, .2)
shoot((-2.4, -10.2, 3.0), (.1, 0, 1.6), 50, -.6)
