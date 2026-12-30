"""Sewn detail for the clay figures: collars, button strips, pockets, cuffs, belts, creases, laces and soles. Real raised parts, no surface texture.
Every part is laid on the garment in its rest pose and copies the bone weights of the cloth under it, so it bends with the cloth."""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from head import clay
from kit import A, capsule, egg, merge, mesh

_T = {}  # garment kind: (surface, nearest vertex); the rest shapes are the same for every figure


def _cloth(p, kind):
    o, V, w = next(q for q in p.parts if q[0].name.split(".")[0] == kind)
    if kind not in _T:
        t, k = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(f.vertices) for f in o.data.polygons]), KDTree(len(V))
        for i, v in enumerate(V):
            k.insert(tuple(v), i)
        k.balance()
        _T[kind] = t, k
    return (*_T[kind], w)


def hit(p, kind, q, d):
    """Where a ray from q along d meets the cloth, and the cloth's normal there."""
    loc, nor, *_ = _cloth(p, kind)[0].ray_cast(Vector(tuple(q)), Vector(tuple(d)))
    if loc is None:
        return None
    n = A(nor)
    return A(loc), n if n @ A(d, float) < 0 else -n


def front(p, kind, x, z, lift=0.0):
    r = hit(p, kind, (x, -1.0, z), (0, 1, 0))
    return r[0] + r[1] * lift if r else A([x, -0.1, z])


def sew(p, kind, name, VF, m, body=False):
    """Fix a finished part to the cloth; body: it follows the trunk only, never an arm."""
    V, F = A(VF[0]), VF[1]
    _, k, (bones, W) = _cloth(p, kind)
    i = [k.find(tuple(v))[1] for v in V]
    W = W[:, i]
    if body:
        W = W * A([[b in ("hip", "chest")] for b in bones], float) + 1e-9
        W = W / W.sum(0)
    p.parts.append((mesh(name, V, F, m), V, (bones, W)))


def patch(p, kind, c, w, h, lift, n=9, m=9, point=0.0):
    """A flat piece of cloth laid on the front, w wide and h high about c = (x, z); point: how far its lower edge comes to a point."""
    G, back = [], []
    for j in range(m):
        for i in range(n):
            u, v = i / (n - 1) * 2 - 1, j / (m - 1) * 2 - 1
            x, z = c[0] + u * w / 2, c[1] + v * h / 2 - (point * (1 - abs(u)) * (1 - v) / 2)
            r = hit(p, kind, (x, -1.0, z), (0, 1, 0))
            q, nn = r if r else (A([x, -0.1, z]), A([0, -1.0, 0]))
            edge = i in (0, n - 1) or j in (0, m - 1)
            G.append(q + nn * (lift * (0.55 if edge else 1.0)))
            back.append(q - nn * 0.003)
    F, q = [], n * m
    for j in range(m - 1):
        for i in range(n - 1):
            a, b, c_, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
            F += [(a, b, c_, d), (q + a, q + d, q + c_, q + b)]
    rim = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    F += [(a, q + a, q + b, b) for a, b in zip(rim, rim[1:] + rim[:1])]
    return A(G + back), F


def line(p, kind, P, r, lift=0.001):
    """A raised seam or crease through the front points P = [(x, z), ...]."""
    Q = [front(p, kind, x, z, lift) for x, z in P]
    return merge([capsule(a, b, r, r, 8, 2) for a, b in zip(Q, Q[1:])])


def band(p, kind, z, h, lift, lean=0.0, n=48):
    """A ring of cloth or leather round the body at height z."""
    out = []
    for s in (-1, 1):
        for k in (0, 1):
            R = []
            for i in range(n):
                a = 2 * math.pi * i / n
                d = A([math.cos(a), math.sin(a), 0])
                r = hit(p, kind, A([0, 0, z + s * h / 2]), d)  # from the middle outwards: from outside it would meet the hanging arms
                R.append((r[0] if r else d * 0.15 + (0, 0, z)) + d * (lift if k else -0.004))
            out.append(A(R))
    lo_in, lo, hi_in, hi = out
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(n + i, n + j, 3 * n + j, 3 * n + i), (3 * n + i, 3 * n + j, 2 * n + j, 2 * n + i), (i, j, n + j, n + i)]
    return np.vstack([lo_in, lo, hi_in, hi]), F


def cuff(p, s, m, btn, rest, w=0.036, kind="shirt"):
    """A sewn cuff with one button at the end of a sleeve."""
    el, wr = rest["el" + s], rest["wr" + s]
    d = (wr - el) / np.linalg.norm(wr - el)
    c = wr - d * 0.030
    a = np.cross(d, A([0, 1.0, 0]))
    a /= np.linalg.norm(a)
    b = np.cross(d, a)
    n, V, F = 32, [], []
    for off, lift in ((-w / 2, -0.004), (-w / 2, 0.0045), (w / 2, 0.0045), (w / 2, -0.004)):
        for i in range(n):
            q = 2 * math.pi * i / n
            e = a * math.cos(q) + b * math.sin(q)
            r = hit(p, kind, c + d * off + e * 0.16, -e)
            V.append((r[0] if r else c + d * off + e * 0.066) + e * lift)
    for k in range(3):
        F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    sew(p, kind, "cuffband", (A(V), F), m)
    r = hit(p, kind, c + A([0, -0.2, 0]), (0, 1, 0))
    if r:
        sew(p, kind, "cuffbtn", egg(r[0] + r[1] * 0.005, (0.007, 0.005, 0.007)), btn)


def trousers(p, col, belt=True):
    dk = clay("seam", tuple(0.55 * c for c in col), 0.8, 0.0)
    for x in (-1, 1):
        sew(p, "trousers", "crease", line(p, "trousers", [(x * (0.098 + 0.004 * i), 0.66 - 0.060 * i) for i in range(10)], 0.0028, 0.0), clay("creasem", tuple(min(0.9, 1.5 * c) for c in col), 0.8, 0.0))
        sew(p, "trousers", "pocketslit", line(p, "trousers", [(x * 0.108, 0.795), (x * 0.128, 0.765), (x * 0.142, 0.730)], 0.0035, 0.0005), dk)
    if belt:
        z = 0.815
        sew(p, "shirt", "waistbelt", band(p, "shirt", z, 0.030, 0.010), clay("leather", (0.030, 0.018, 0.012), 0.4, 0.0), True)
        c = front(p, "shirt", 0, z, 0.012)
        g = clay("bucklem", (0.70, 0.44, 0.12), 0.3, 0.0)
        P = [c + A(q) for q in ((-0.021, 0, -0.018), (0.021, 0, -0.018), (0.021, 0, 0.018), (-0.021, 0, 0.018), (-0.021, 0, -0.018))]
        sew(p, "shirt", "beltbuckle", merge([capsule(a, b, 0.0042, 0.0042, 8, 2) for a, b in zip(P, P[1:])] + [capsule(c + A([-0.018, -0.003, 0]), c + A([0.014, -0.004, 0]), 0.003, 0.003, 8, 2)]), g, True)


def shoes(p, lace=(0.10, 0.075, 0.055)):
    m, l_ = clay("sole", (0.012, 0.010, 0.010), 0.7, 0.0), clay("lacem", lace, 0.7, 0.0)
    for o in p.shoes.values():
        V = A([v.co[:] for v in o.data.vertices])
        sole = merge([egg((0, -0.045, 0.008), (0.067, 0.118, 0.011)), egg((0, 0.035, 0.009), (0.057, 0.066, 0.012))])
        laces = merge([capsule((-0.022, -0.030 - 0.022 * i, 0.093 - 0.004 * i), (0.022, -0.036 - 0.022 * i, 0.093 - 0.004 * i), 0.004, 0.004, 8, 2) for i in range(3)])
        F = [tuple(f.vertices) for f in o.data.polygons]
        n = len(V)
        W = np.vstack([V, sole[0], laces[0]])
        F2, F3 = [tuple(i + n for i in f) for f in sole[1]], [tuple(i + n + len(sole[0]) for i in f) for f in laces[1]]
        me = o.data
        mats = [me.materials[0], m, l_]
        me.clear_geometry()
        me.from_pydata([tuple(v) for v in W], [], F + F2 + F3)
        me.materials.clear()
        for q in mats:
            me.materials.append(q)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.polygons.foreach_set("material_index", [0] * len(F) + [1] * len(F2) + [2] * len(F3))


def shirt(p, col, rest, style="pilot", legs=None, pen=True):
    """style: "pilot" (white, two flap pockets), "work" (zip, big pockets) or "plain" (button-up shirt)."""
    lite = clay("sewn", tuple(min(0.95, c * (1.10 if max(col) < 0.7 else 1.0)) for c in col), 0.75, 0.0)
    dk = clay("seamd", tuple(0.62 * c for c in col), 0.8, 0.0)
    btn = clay("btnm", (0.80, 0.78, 0.72) if max(col) < 0.5 else (0.26, 0.26, 0.28), 0.4, 0.0)
    for x in (-1, 1):  # the collar's two points
        P = [(x * 0.012, 1.228), (x * 0.036, 1.212), (x * 0.060, 1.194)]
        a, b, c = A([x * 0.078, -0.044, 1.272]), A([x * 0.014, -0.104, 1.248]), front(p, "shirt", x * 0.052, 1.188, 0.006)
        sew(p, "shirt", "collarpt", merge([capsule(a, c, 0.015, 0.007, 10, 4, 0.6, (0, 1, 0.4)), capsule(b, c, 0.015, 0.007, 10, 4, 0.6, (0, 1, 0.4)), capsule(a, b, 0.016, 0.014, 10, 4, 0.6, (0, 1, 0.4))]), lite)
        del P
    if style == "work":
        z = [(0, 1.19 - 0.025 * i) for i in range(15)]
        sew(p, "shirt", "zip", line(p, "shirt", z, 0.0055, 0.001), clay("zipm", (0.50, 0.50, 0.52), 0.35, 0.0))
        sew(p, "shirt", "pull", capsule(front(p, "shirt", 0, 1.165, 0.010), front(p, "shirt", 0, 1.135, 0.012), 0.006, 0.008, 10, 3), clay("zipm", (0.50, 0.50, 0.52), 0.35, 0.0))
    else:
        for x in (-0.017, 0.017):
            sew(p, "shirt", "placket", line(p, "shirt", [(x, 1.20 - 0.027 * i) for i in range(14)], 0.0022, 0.0002), dk)
        sew(p, "shirt", "buttons", merge([egg(front(p, "shirt", 0, z, 0.003), (0.0085, 0.0050, 0.0085)) for z in (1.165, 1.105, 1.045, 0.985, 0.925, 0.868)]), btn)
    zp = 1.055 if style != "plain" else 1.06
    for x in ((-1, 1) if style != "plain" else (1,)):
        c = (x * 0.095, zp)
        sew(p, "shirt", "pocket", patch(p, "shirt", c, 0.082, 0.086, 0.0055, point=0.010), lite)
        sew(p, "shirt", "pocketseam", line(p, "shirt", [(c[0] - 0.041, zp + 0.043), (c[0] - 0.041, zp - 0.043), (c[0], zp - 0.055), (c[0] + 0.041, zp - 0.043), (c[0] + 0.041, zp + 0.043)], 0.0024, 0.0045), dk)
        if style != "plain":
            sew(p, "shirt", "flap", patch(p, "shirt", (c[0], zp + 0.040), 0.088, 0.026, 0.0110, point=0.014), lite)
            sew(p, "shirt", "flapseam", line(p, "shirt", [(c[0] - 0.044, zp + 0.027), (c[0], zp + 0.012), (c[0] + 0.044, zp + 0.027)], 0.0022, 0.0085), dk)
            sew(p, "shirt", "flapbtn", egg(front(p, "shirt", c[0], zp + 0.026, 0.012), (0.0065, 0.004, 0.0065)), btn)
    if pen:  # a pen in the pocket on the figure's left
        c = front(p, "shirt", 0.118, zp + 0.050, 0.012)
        sew(p, "shirt", "pen", capsule(c - A([0, 0, 0.012]), c + A([0.002, -0.001, 0.030]), 0.0055, 0.0050, 10, 3), clay("penm", (0.03, 0.10, 0.32), 0.3, 0.0))
    for s in "LR":
        cuff(p, s, lite, btn, rest)
    if legs:
        trousers(p, legs)
    shoes(p)
    return p


def coat(p, col, rest, legs=None):
    """An open jacket: two patch pockets, buttons down one edge, sewn cuffs."""
    lite, dk = clay("sewn", tuple(min(0.95, c * 1.10) for c in col), 0.75, 0.0), clay("seamd", tuple(0.55 * c for c in col), 0.8, 0.0)
    btn = clay("btnm", (0.70, 0.60, 0.42), 0.4, 0.0)
    for x in (-0.115, 0.115):
        sew(p, "coat", "pocket", patch(p, "coat", (x, 0.905), 0.080, 0.070, 0.0065), lite, True)
        sew(p, "coat", "pocketseam", line(p, "coat", [(x - 0.040, 0.940), (x - 0.040, 0.870), (x + 0.040, 0.870), (x + 0.040, 0.940), (x - 0.040, 0.940)], 0.0024, 0.0050), dk, True)
    sew(p, "coat", "buttons", merge([egg(front(p, "coat", 0.092 - 0.010 * i, 1.10 - 0.055 * i, 0.003), (0.0095, 0.0055, 0.0095)) for i in range(3)]), btn, True)
    for s in "LR":
        cuff(p, s, lite, btn, rest, kind="coat")
    if legs:
        trousers(p, legs, belt=False)
    shoes(p)
    return p
