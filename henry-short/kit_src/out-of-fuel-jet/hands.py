"""Clay hands. Each pose is modelled once as one soft skin (palm, four fingers, thumb), then placed whole: nothing is rebuilt from
loose parts from frame to frame. Hand frame: the wrist at the origin, x towards the thumb, y along the fingers, z out of the back."""
import functools
import math

import numpy as np

A = np.array
# base x and y of each finger (index first), its length and radius
FINGERS = ((0.0350, 0.064, 0.062, 0.0126), (0.0118, 0.069, 0.069, 0.0130), (-0.0116, 0.067, 0.064, 0.0126), (-0.0340, 0.059, 0.052, 0.0116))
# bend at each of the three joints (radians, towards the palm; one triple for all fingers, or one each), sideways fan, and the thumb's three points
POSES = {
    "relaxed": ((0.22, 0.38, 0.28), 0.05, ((0.030, 0.018, -0.008), (0.053, 0.046, -0.018), (0.056, 0.076, -0.026))),
    "desk": ((0.16, 0.42, 0.30), 0.10, ((0.030, 0.018, -0.006), (0.058, 0.042, -0.014), (0.066, 0.070, -0.022))),
    "flat": ((0.05, 0.08, 0.06), 0.03, ((0.030, 0.018, -0.006), (0.053, 0.046, -0.010), (0.056, 0.078, -0.012))),
    "hold": ((0.45, 0.60, 0.40), 0.05, ((0.030, 0.018, -0.010), (0.050, 0.042, -0.034), (0.046, 0.070, -0.048))),
    "plate": ((0.04, 0.05, 0.04), 0.06, ((0.034, 0.016, -0.012), (0.070, 0.042, -0.036), (0.046, 0.070, -0.058))),  # a flat board on the open palm, the thumb over its edge
    "edge": ((0.04, 0.05, 0.04), 0.04, ((0.034, 0.010, -0.014), (0.040, 0.036, -0.052), (0.030, 0.076, -0.057))),  # a flat board taken by its side: fingers under it, the thumb on top
    "clasp": ((0.95, 0.75, 0.25), 0.00, ((0.030, 0.018, -0.008), (0.050, 0.046, -0.016), (0.044, 0.070, -0.030))),
    "point": (((0.04, 0.06, 0.04), (1.15, 1.50, 1.0), (1.20, 1.55, 1.1), (1.20, 1.55, 1.1)), 0.00, ((0.032, 0.020, -0.012), (0.046, 0.050, -0.036), (0.020, 0.066, -0.050))),
    "fist": ((1.25, 1.55, 1.15), 0.00, ((0.032, 0.020, -0.012), (0.046, 0.052, -0.040), (0.016, 0.074, -0.056))),
}
BAR = A([0.0, 0.062, -0.028])  # what a fist closes round runs along x through here


def unit(v):
    return v / max(1e-9, np.linalg.norm(v))


@functools.lru_cache(None)
def shape(pose):
    """The hand in one pose: vertices, faces, and the same vertices as the place its clay marks are fixed to."""
    from puppet import capsule, egg, fuse, lump
    bends, fan, thumb = POSES[pose]
    P = [capsule((0, -0.030, 0), (0, 0.012, 0), 0.030, 0.034, flat=0.80, ref=(1, 0, 0)),  # the wrist, inside the cuff
         egg((0.000, 0.034, 0.000), (0.045, 0.044, 0.022)), egg((0.022, 0.028, -0.009), (0.022, 0.030, 0.017)), egg((-0.022, 0.032, -0.006), (0.020, 0.034, 0.017))]
    for i, (x, y, L, r) in enumerate(FINGERS):
        side, p, a = math.sin(fan * (1.5 - i)), A([x, y, 0.0]), 0.0
        P.append(capsule((x * 0.72, 0.034, 0.002), p, r * 1.05, r * 1.06, 14, 5))  # the bone through the palm: a soft knuckle
        for b, share, q in zip(bends[i] if isinstance(bends[0], tuple) else bends, (0.42, 0.32, 0.26), (1.04, 1.0, 0.94)):
            a += b
            e = p + L * share * A([side * math.cos(a), math.cos(a), -math.sin(a)])
            P.append(capsule(p, e, r * (q + 0.03), r * q, 14, 5))
            p = e
    t0, t1, t2 = (A(t, float) for t in thumb)
    P += [capsule(t0, t1, 0.0185, 0.0155, 14, 5), capsule(t1, t2, 0.0155, 0.0140, 14, 5)]
    V, F = fuse(P, 0.0032, 4)
    return lump(V, 0.0010, 22), F


def place(pose, wr, d, n, side):
    """The hand at a wrist, fingers along d, its back facing n. side: 1 left, -1 right."""
    V, F = shape(pose)
    d = unit(A(d, float))
    n = unit(A(n, float) - d * (A(n, float) @ d))
    R = np.column_stack([np.cross(d, n) * side, d, n])
    return V @ R.T + wr, F if side > 0 else [f[::-1] for f in F]


def grip(c, axis, el, side):
    """A fist round a bar through c along axis (towards the thumb), in line with a forearm from el. Returns vertices, faces and its wrist."""
    V, F = shape("fist")
    c, fore = A(c, float), unit(A(c, float) - el)
    ax = unit(A(axis, float))
    ax = unit(ax - fore * (ax @ fore) * 0.5)  # a bar that runs along the forearm lies aslant in the palm, as in a real grip
    u = unit(fore - ax * (fore @ ax))
    R = np.column_stack([ax, u, np.cross(ax, u) * side])
    return (V - BAR) @ R.T + c, F if side > 0 else [f[::-1] for f in F], c - R @ BAR
