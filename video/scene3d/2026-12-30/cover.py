from kit import *
# 표지: 줄지은 서버 앞, 코드를 들고 나오는 해커(정면 클로즈업)
for i, x in enumerate((-3.3, -1.75, 1.75, 3.3)): rack(x, 1.2 - abs(x) * .28, -.3 if x > 0 else .3, alert=i in (1, 2), openslot=4 if i == 2 else None)
rack(0, 2.6, 0, alert=True)
thief(0, -1.6, -.12, 1.35)
for i in range(16): q = .05 + .07 * random.random(); a = random.uniform(-1.4, 1.4); box(a * 1.5, -1.9 + random.uniform(-.6, .8), .3 + random.random() * 2.3, q, q, q, mat('acc', .15, emit=.6, coat=1), .012, (random.random(), random.random(), random.random())) if abs(a) > .6 else None
shoot((-1.1, -8.6, 2.0), (0, 0, 1.32), 58, -1.8, 2.8)
