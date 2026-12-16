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
    # act 2 -- the tree climbs (a tall, narrow subject: keep the trunk and the growth tip in), then widen for the
    # frontier, the minds and the gate
    (8.98, 1.8, 0.0, -0.2), (15.3, 1.8, 0.0, -0.2), (18.4, 2.0, 0.0, 0.15), (21.8, 2.0, 0.0, 0.15),
    (24.0, 2.1, 0.0, 0.0), (35.73, 2.1, 0.0, 0.0),
    # act 5 -- same desk: the question, the site, the terminal, the plaque, the room
    (35.77, 1.7, -0.22, 0.0), (39.33, 1.7, -0.22, 0.0),
    (39.35, 1.8, -0.05, 0.0), (41.43, 1.8, -0.05, 0.0),
    (41.45, 1.6, -0.17, 0.0), (44.03, 1.6, -0.17, 0.0),
    (44.05, 1.25, 0.40, 0.0), (45.35, 1.25, 0.05, 0.0), (45.75, 1.25, 0.05, 0.0),
    (47.65, 1.8, 0.05, 0.0), (50.55, 2.0, 0.0, 0.0),
    # act 6 -- the sparks land on the logo; the end card (logo about 0.3 H from the top, words under it in post)
    (50.77, 1.6, 0.0, -0.1), (57.75, 1.6, 0.0, -0.1),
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
