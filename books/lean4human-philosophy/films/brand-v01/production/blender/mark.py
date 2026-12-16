"""The Lean4Human mark (web/src/BrandMark.tsx, 32-unit box): chamfered octagon, inner octagon, turnstile, diamond."""
OCT = [(9.5, 1.5), (22.5, 1.5), (30.5, 9.5), (30.5, 22.5), (22.5, 30.5), (9.5, 30.5), (1.5, 22.5), (1.5, 9.5)]
INNER = [(10.6, 4.6), (21.4, 4.6), (27.4, 10.6), (27.4, 21.4), (21.4, 27.4), (10.6, 27.4), (4.6, 21.4), (4.6, 10.6)]
TS_V = ((8.6, 9.5), (8.6, 22.5))
TS_H = ((8.6, 16.0), (17.0, 16.0))
DIA = [(21.0, 12.2), (24.8, 16.0), (21.0, 19.8), (17.2, 16.0)]
STROKE = 2.0      # octagon stroke
TS_W = 2.6        # turnstile stroke (square caps)
INNER_W = 0.75    # inner octagon stroke, 28% opacity
# the diamond is filled


def w(p, size):
    """32-unit SVG coords (y down) -> (x, z) world, centred, `size` world units across"""
    return ((p[0] - 16) / 32 * size, (16 - p[1]) / 32 * size)


def scale_about_center(poly, k):
    return [(16 + (x - 16) * k, 16 + (y - 16) * k) for x, y in poly]


def outline_samples(n_per_unit, rnd):
    """points along the mark's strokes (SVG units), for particles to land on"""
    pts = []
    def seg(a, b, width):
        import math
        L = math.dist(a, b); n = max(2, int(L * n_per_unit))
        for i in range(n):
            t = rnd.random(); off = rnd.uniform(-width / 2, width / 2)
            x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            pts.append((x + nx * off, y + ny * off))
    for i in range(8): seg(OCT[i], OCT[(i + 1) % 8], STROKE)
    for i in range(8): seg(INNER[i], INNER[(i + 1) % 8], INNER_W)
    seg((8.6, 8.2), (8.6, 23.8), TS_W); seg((8.6, 16.0), (18.3, 16.0), TS_W)
    for _ in range(int(14 * n_per_unit)):   # filled diamond
        while True:
            u, v = rnd.uniform(-3.8, 3.8), rnd.uniform(-3.8, 3.8)
            if abs(u) + abs(v) <= 3.8: break
        pts.append((21 + u, 16 + v))
    return pts
