"""9:16 framing for the vertical cut.

The vertical film is rendered by the same act cameras. Each frame is a 1080x1920 window on the landscape
picture, described by three numbers:
  k   window height in landscape heights (k = 1: a plain centre crop; k = 2: twice as tall and wide)
  cx  window centre, in landscape widths from the centre (+ right)
  cy  window centre, in landscape heights from the centre (+ up)
Where the window reaches past the landscape frame, Blender renders more of the scene.
Consecutive knots are joined with a smootherstep; two knots 0.02 s apart make a cut.
"""
from timeline import sss, lerp

W, H = 1080, 1920
LAND_W, LAND_H = 1920, 1080

KNOTS = [
    # act 1 -- chat close-up on the typing line and the replies; then the desk
    (0.0, 1.6, -0.19, 0.0), (5.5, 1.6, -0.19, 0.0), (8.9, 2.0, 0.02, 0.0),
    # act 2 -- the growth front, the frontier, the dive into one open question
    (8.98, 1.55, -0.17, 0.0), (15.6, 1.55, -0.17, 0.0), (19.4, 2.0, 0.25, 0.0), (22.3, 2.0, 0.25, 0.0),
    (24.3, 1.0, 0.0, 0.0),
    # act 3 -- the paper; the chart wide, then in on the counterexample; the Lean card
    (24.38, 1.7, 0.02, 0.12), (29.58, 1.7, 0.02, 0.12),
    (29.6, 2.2, -0.10, 0.0), (32.6, 2.2, -0.10, 0.0), (34.2, 1.5, 0.10, 0.03), (36.18, 1.5, 0.10, 0.03),
    (36.2, 2.65, -0.02, 0.0), (39.0, 2.65, -0.07, 0.0),
    # act 4 -- the gate
    (39.02, 1.5, 0.0, 0.0), (53.0, 1.5, 0.0, 0.0),
    # act 5 -- same desk: the question, the site, the terminal, the plaque, the room
    (53.02, 1.7, -0.22, 0.0), (56.58, 1.7, -0.22, 0.0),
    (56.6, 1.8, -0.05, 0.0), (58.68, 1.8, -0.05, 0.0),
    (58.7, 1.6, -0.17, 0.0), (61.28, 1.6, -0.17, 0.0),
    (61.3, 1.25, 0.40, 0.0), (62.6, 1.25, 0.05, 0.0), (63.0, 1.25, 0.05, 0.0),
    (64.9, 1.8, 0.05, 0.0), (67.8, 2.0, 0.0, 0.0),
    # act 6 -- the seal and the end card
    (68.02, 1.0, 0.0, 0.0), (75.0, 1.0, 0.0, 0.0),
]


def framing(t):
    if t <= KNOTS[0][0]: return KNOTS[0][1:]
    for (t0, *a), (t1, *b) in zip(KNOTS, KNOTS[1:]):
        if t <= t1:
            x = sss(t, t0, t1)
            return tuple(lerp(p, q, x) for p, q in zip(a, b))
    return KNOTS[-1][1:]


def camera(t, lens_sensor_w=36.0):
    """sensor height and lens shift for a VERTICAL-fit camera that shows this window"""
    k, cx, cy = framing(t)
    sh = lens_sensor_w * LAND_H / LAND_W * k
    return sh, cx * (lens_sensor_w / sh), cy / k


def window(t):
    """the window in landscape pixel coordinates (x0, y0, x1, y1), for previews from landscape frames"""
    k, cx, cy = framing(t)
    h = k * LAND_H; w = h * W / H
    xc = (0.5 + cx) * LAND_W; yc = (0.5 - cy) * LAND_H
    return xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2
