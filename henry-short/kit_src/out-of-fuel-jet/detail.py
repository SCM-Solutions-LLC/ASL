"""Surface detail for version 2: ground, sky, crop fields, grass, printed cloth, and the panel lines, doors and lights of the jet.
Skin stays clean (Saawan, 25 Dec: blotches and prints on people looked worse); detail is made of real parts and painted patterns, tied to each object so nothing crawls."""
import math

import bpy
import numpy as np

from head import clay
from kit import A, S, capsule, egg, glow, merge, mesh


class Net:
    """Short names for building shader nodes on a material or a world."""

    def __init__(self, owner):
        self.nt = owner.node_tree

    def n(self, kind, **inputs):
        x = self.nt.nodes.new("ShaderNode" + kind)
        for k, v in inputs.items():
            self.set(x.inputs[int(k[1:]) if k[0] == "i" and k[1:].isdigit() else k], v)
        return x

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None, c=None):
        x = self.n("Math")
        x.operation = op
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.set(x.inputs[i], v)
        return x.outputs[0]

    def step(self, v, a, b):
        x = self.n("MapRange")
        x.interpolation_type = "SMOOTHSTEP"
        for k, q in (("Value", v), ("From Min", a), ("From Max", b)):
            self.set(x.inputs[k], q)
        return x.outputs[0]

    def noise(self, p, scale, detail=2.0):
        return self.n("TexNoise", Vector=p, Scale=scale, Detail=detail).outputs[0]

    def mix(self, f, a, b):
        x = self.n("Mix")
        x.data_type = "RGBA"
        for i, v in ((0, f), (6, a), (7, b)):
            self.set(x.inputs[i], (*v, 1) if isinstance(v, tuple) else v)
        return x.outputs[2]


def _of(m):
    n = Net(m)
    at = n.n("Attribute")
    at.attribute_name = "rest"
    sep = n.n("SeparateXYZ", i0=at.outputs["Vector"])
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    old = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else tuple(b.inputs["Base Color"].default_value)[:3]
    return n, at.outputs["Vector"], sep.outputs, b, old


def dark(c, k):
    return tuple(min(0.95, v * k) for v in c)


def concrete(col, k=1.0, joint=2.4, name="concreted"):
    """Old concrete: slabs with tar joints, stains, cracks and chips. k = size of the marks."""
    m = clay(name, col, 0.9, 0.0, far=True)
    n, p, (x, y, z), b, c = _of(m)
    c = n.mix(n.step(n.noise(p, 0.55 / k, 3.0), 0.42, 0.68), c, dark(col, 0.70))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 5.0 / k, 3.0), 0.50, 0.72), 0.55), c, dark(col, 1.35))
    chip = n.n("TexVoronoi", Vector=p, Scale=15.0 / k)
    c = n.mix(n.math("MULTIPLY", n.step(chip.outputs["Distance"], 0.26, 0.16), n.math("GREATER_THAN", n.n("SeparateColor", i0=chip.outputs["Color"]).outputs[0], 0.55)), c, dark(col, 0.62))
    warp = n.n("VectorMath", i0=p, i1=n.n("TexNoise", Vector=p, Scale=2.2 / k, Detail=3.0).outputs[1])
    warp.operation = "ADD"
    crack = n.n("TexVoronoi", Vector=warp.outputs[0], Scale=0.42 / k)
    crack.feature = "DISTANCE_TO_EDGE"
    line = n.math("MULTIPLY", n.step(crack.outputs["Distance"], 0.016, 0.006), n.step(n.noise(p, 0.35 / k), 0.46, 0.54))
    if joint:
        for q in (x, y):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", q, joint * k)), 0.5))
            line = n.math("MAXIMUM", line, n.step(f, 0.5 - 0.011, 0.5 - 0.005))
    c = n.mix(line, c, dark(col, 0.22))
    n.set(b.inputs["Base Color"], c)
    h = n.math("SUBTRACT", n.math("MULTIPLY", n.noise(p, 9.0 / k, 3.0), 0.03 * k), n.math("MULTIPLY", line, 0.03 * k))
    n.set(b.inputs["Normal"], n.n("Bump", Strength=0.7, Distance=1.0, Height=h).outputs[0])
    return m


def grassy(col, k=1.0, name="grassd"):
    """Rough grass: light and dark patches, dry spots, clumps."""
    m = clay(name, col, 0.95, 0.0, far=True)
    n, p, _, b, c = _of(m)
    c = n.mix(n.step(n.noise(p, 0.16 / k, 3.0), 0.40, 0.62), c, dark(col, 0.60))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 0.55 / k, 4.0), 0.50, 0.70), 0.75), c, (0.40, 0.36, 0.09))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 7.0 / k, 3.0), 0.45, 0.65), 0.55), c, dark(col, 0.42))
    n.set(b.inputs["Base Color"], c)
    n.set(b.inputs["Normal"], n.n("Bump", Strength=1.0, Distance=1.0, Height=n.math("MULTIPLY", n.noise(p, 6.0 / k, 4.0), 0.16 * k)).outputs[0])
    return m


def crop(col, k=1.0, seed=0.0):
    """A field with drilled rows."""
    m = clay("crop", col, 0.95, 0.0)
    n, p, (x, y, z), b, c = _of(m)
    row = n.math("SINE", n.math("ADD", n.math("MULTIPLY", y if int(seed) % 2 else x, 34.0 / k), n.math("MULTIPLY", n.noise(p, 1.2), 2.0)))
    c = n.mix(n.math("MULTIPLY", n.step(row, -0.2, 0.7), 0.7), c, dark(col, 0.55))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 0.9 / k, 3.0), 0.48, 0.66), 0.6), c, dark(col, 1.45))
    n.set(b.inputs["Base Color"], c)
    return m


def cloudfloor():
    """The top of the cloud layer far below: folds and hollows, with darker gaps."""
    m = clay("haze", (0.80, 0.79, 0.82), 1.0, 0.0, far=True)
    n, p, _, b, c = _of(m)
    h = n.noise(p, 0.20, 3.0)
    n.set(b.inputs["Base Color"], n.mix(n.step(h, 0.34, 0.60), (0.60, 0.64, 0.74), (0.84, 0.83, 0.85)))
    n.set(b.inputs["Normal"], n.n("Bump", Strength=1.0, Distance=1.0, Height=n.math("MULTIPLY", h, 2.2)).outputs[0])
    return m


def printed(m, kind, c2, size=1.0):
    """A pattern printed on a figure's clothes, in the figure's rest pose, so it moves with the cloth."""
    n, p, (x, y, z), b, c = _of(m)
    if kind == "stripes":
        f = n.step(n.math("SINE", n.math("MULTIPLY", z, 125.0 / size)), -0.12, 0.12)
    elif kind == "check":
        g = [n.math("MULTIPLY", n.step(n.math("SINE", n.math("MULTIPLY", q, 100.0 / size)), 0.25, 0.45), 0.5) for q in (x, z)]
        f = n.math("ADD", *g)
    elif kind == "dots":
        v = n.n("TexVoronoi", Vector=p, Scale=22.0 / size, Randomness=0.25)
        f = n.step(v.outputs["Distance"], 0.30, 0.24)
    else:  # reflective bands of a work jacket
        f = 0.0
        for a, h in ((0.985, 0.020), (1.125, 0.020)):
            f = n.math("MAXIMUM", n.step(n.math("ABSOLUTE", n.math("SUBTRACT", z, a)), h + 0.002, h), f)
    n.set(b.inputs["Base Color"], n.mix(f, c, c2))
    return m


def dress(p, kind, c2, size=1.0):
    """The same for a whole figure's top."""
    for o, *_ in p.parts:
        if o.name.split(".")[0] in ("shirt", "coat"):
            for m in o.data.materials:
                printed(m, kind, c2, size)
    return p


def haze_clouds(amount=0.75, scale=2.2, seed=0.0, col=(1.0, 0.94, 0.88)):
    """Thin high cloud across the sky, in the world itself: far away, so it never moves."""
    n = Net(S.world)
    bg = next(x for x in S.world.node_tree.nodes if x.type == "BACKGROUND")
    old = bg.inputs[0].links[0].from_socket
    g = n.n("TexCoord").outputs["Generated"]
    mp = n.n("Mapping", Vector=g)
    mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (1.0, 1.0, 4.2), (seed, 0.3 * seed, 0)
    s = n.noise(mp.outputs[0], scale, 6.0)
    up = n.n("SeparateXYZ", i0=g).outputs[2]
    f = n.math("MULTIPLY", n.math("MULTIPLY", n.step(s, 0.47, 0.70), amount), n.step(up, 0.0, 0.06))
    n.set(bg.inputs[0], n.mix(f, old, col))


def blades(n, area, seed, avoid=None, h=(0.07, 0.19), cols=((0.15, 0.25, 0.04), (0.24, 0.33, 0.07), (0.36, 0.34, 0.09)), wide=0.014, per=6):
    """Tufts of grass: `per` bent blades each, in a few greens; one mesh per colour. Heights and widths in metres."""
    R = np.random.default_rng(seed)
    P = np.column_stack([R.uniform(area[0], area[1], 3 * n), R.uniform(area[2], area[3], 3 * n)])
    if avoid:
        P = P[[not avoid(*q) for q in P]]
    P = np.repeat(P[:n], per, 0)
    N = len(P)
    P = P + R.normal(0, 0.030, (N, 2))
    a, H, w = R.uniform(0, math.tau, N), R.uniform(*h, N), wide * R.uniform(0.7, 1.3, N)
    d, s = np.column_stack([np.cos(a), np.sin(a)]), np.column_stack([-np.sin(a), np.cos(a)])
    out = []
    for u, k in ((0.0, 1.0), (0.55, 0.8), (1.0, 0.12)):
        c = P + d * (H * 0.55 * u * u)[:, None]
        for q in (-1, 1):
            out.append(np.column_stack([c + s * (q * w * k)[:, None], H * u - 0.01]))
    V = np.stack(out, 1).reshape(-1, 3)
    pick = R.integers(0, len(cols), N)
    o = []
    for i, c in enumerate(cols):
        ids = np.flatnonzero(pick == i)
        if len(ids):
            vv = V.reshape(N, 6, 3)[ids].reshape(-1, 3)
            o.append(mesh("blades", vv, [(6 * j + a_, 6 * j + b_, 6 * j + c_, 6 * j + d_) for j in range(len(ids)) for a_, b_, c_, d_ in ((0, 1, 3, 2), (2, 3, 5, 4))], clay("blade", c, 0.8, 0.0)))
    return o


def flowers(n, area, seed, avoid=None):
    R = np.random.default_rng(seed)
    P = [(x, y) for x, y in np.column_stack([R.uniform(*area[:2], n), R.uniform(*area[2:], n)]) if not (avoid and avoid(x, y))]
    for i, c in enumerate(((0.86, 0.62, 0.05), (0.82, 0.80, 0.74))):
        q = P[i::2]
        if q:
            mesh("flower", *merge([egg((x, y, 0.13), (0.020, 0.020, 0.012)) for x, y in q]), clay("flower", c, 0.7, 0.0))


GREENS = ((0.050, 0.125, 0.030), (0.085, 0.180, 0.040), (0.135, 0.215, 0.045))
_TREES = {}


def _tree(kind):
    """One leafy tree of height 1 standing at the origin: trunk, a few branches, a lumpy crown covered in small leaves of three greens."""
    if kind in _TREES:
        return _TREES[kind]
    R = np.random.default_rng(100 + kind)
    tall = kind % 3 == 2
    crown = [(A([0, 0, 0.62 if tall else 0.60]), A([0.19, 0.19, 0.36] if tall else [0.27, 0.27, 0.27]))]
    for i in range(6):
        a, z = i * math.tau / 6 + R.uniform(-0.3, 0.3), R.uniform(0.40, 0.78)
        d = (0.12 if tall else 0.21) * R.uniform(0.7, 1.1)
        crown.append((A([d * math.cos(a), d * math.sin(a), z]), A([1, 1, 0.9]) * R.uniform(0.11, 0.17) * (0.8 if tall else 1.0)))
    parts, mats = [], []
    wood = [capsule((0, 0, -0.03), (0, 0, 0.55), 0.034, 0.018, 8, 2)] + [capsule((0, 0, 0.24 + 0.05 * i), c * 0.92, 0.014, 0.007, 6, 2) for i, (c, _) in enumerate(crown[1:5])]
    parts.append(merge(wood))
    mats.append(0)
    from head import orb
    bv, bf = orb(16, 10)
    parts.append(merge([(bv * r * 0.90 + c, bf) for c, r in crown]))
    mats.append(1)
    leaves = [[], [], []]
    for c, r in crown:
        n = int(1500 * float(np.mean(r)) + 40)
        D = R.normal(0, 1, (n, 3))
        D /= np.linalg.norm(D, axis=1)[:, None]
        for d in D:
            q = c + d * r * R.uniform(0.86, 1.12)
            u = np.cross(d, R.normal(0, 1, 3))
            u /= np.linalg.norm(u)
            v = np.cross(d, u) + 0.5 * d
            k = R.uniform(0.022, 0.038)
            g = int(np.clip(1 + (0.9 * d[2] + R.normal(0, 0.6)), 0, 2))  # lighter above, darker below
            leaves[g].append((A([q - u * k * 0.55, q - v * k, q + u * k * 0.55, q + v * k]), [(0, 1, 2, 3)]))
    for g, L in enumerate(leaves):
        parts.append(merge(L))
        mats.append(1 + g)
    P, F = merge(parts)
    idx = [m for (_, f), m in zip(parts, mats) for _ in f]
    o = mesh("treet", P, F, [clay("bark", (0.16, 0.095, 0.050), 0.9, 0.0)] + [clay("leaf", c, 0.85, 0.0) for c in GREENS], idx)
    _TREES[kind] = o.data
    bpy.data.objects.remove(o)
    return _TREES[kind]


def tree(loc, h, i=0):
    """The one kind of tree used in every scene, at any size."""
    o = bpy.data.objects.new("tree", _tree(i % 6))
    S.collection.objects.link(o)
    w = h * (0.92 + 0.05 * (i * 7 % 5))
    o.location, o.scale, o.rotation_euler = loc, (w, w, h), (0, 0, i * 2.4)
    return o


def treeline(y, x0, x1, seed=1, k=1.0, n=60, along="x"):
    """A far belt of the same leafy trees, with bushes at their feet."""
    R = np.random.default_rng(seed)
    for i in range(int(n * 1.6)):
        u, h = R.uniform(x0, x1), k * (R.uniform(2.0, 4.2) if i % 4 else R.uniform(0.9, 1.5))
        x, q = (u, y + R.uniform(-2, 2) * k) if along == "x" else (y + R.uniform(-2, 2) * k, u)
        tree((x, q, 0.0), h, i)


def fluffy(m, k=1.0):
    """Cloud surface with small curls instead of smooth balls."""
    n, p, _, b, _ = _of(m)
    h = n.math("ADD", n.noise(p, 7.0 * k, 4.0), n.math("MULTIPLY", n.noise(p, 22.0 * k, 3.0), 0.35))
    n.set(b.inputs["Normal"], n.n("Bump", Strength=0.9, Distance=1.0, Height=n.math("MULTIPLY", h, 0.10 / k)).outputs[0])
    return m


# ---- the jet -------------------------------------------------------------------------------------------------------------
LINE = (0.27, 0.27, 0.28)


def ribbon(P, N, w):
    """A flat painted line of width w through the points P on a surface with normals N."""
    P, N = A(P, float), A(N, float)
    T = np.gradient(P, axis=0)
    s = np.cross(T, N)
    s /= np.maximum(1e-9, np.linalg.norm(s, axis=1))[:, None]
    V = np.stack([P - s * w / 2, P + s * w / 2], 1).reshape(-1, 3)
    return V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]


def jet_detail(j, own):
    """Panel lines, doors, window rims, flaps, rivets, probes, aerials and lights on plane.Jet."""
    b, sec = j.body, j.section

    def on(x, q, lift):
        r, z = sec(x)
        return (x, (r + lift) * math.cos(q), z + (r + lift) * math.sin(q)), (0, math.cos(q), math.sin(q))

    def line(pts, w, lift):
        return ribbon(*zip(*[on(x, q, lift) for x, q in pts]), w)
    L = [line([(x, q) for q in np.linspace(0, math.tau, 73)], 0.0042, 0.0046) for x in (-2.02, -1.66, -1.30, -0.94, -0.58, -0.22, 0.14, 0.50, 0.86, 1.22, 1.58, 1.90)]
    L += [line([(x, q) for q in np.linspace(0, math.tau, 73)], 0.0055, 0.0040) for x in (2.262,)]  # the radome
    for q in (0.62, 1.08, -0.62):
        L += [line([(x, s) for x in np.linspace(-2.2, 1.9, 70)], 0.0032, 0.0044) for s in (q, math.pi - q)]

    def patch(x0, x1, a0, a1, w=0.0055, lift=0.0052, r=0.018):
        """A rounded door outline between two stations and two angles, on both sides."""
        o = []
        for s in (0, 1):
            k = []
            ra = r / 0.31
            for cx, ca, t0 in ((x1 - r, a1 - ra, 0), (x0 + r, a1 - ra, 1), (x0 + r, a0 + ra, 2), (x1 - r, a0 + ra, 3)):
                k += [(cx + r * math.cos(t), ca + ra * math.sin(t)) for t in np.linspace(t0, t0 + 1, 6) * math.pi / 2]
            k.append(k[0])
            f = [k[0]]
            for p, q in zip(k, k[1:]):  # short steps, so the line follows the round hull
                f += [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for u in np.linspace(0, 1, 6)[1:]]
            o.append(line([(x, a if s == 0 else math.pi - a) for x, a in f], w, lift))
        return o
    D = patch(1.755, 1.865, -0.30, 0.52) + patch(-1.62, -1.52, -0.32, 0.55) + patch(0.02, 0.09, -0.02, 0.42, 0.004) + patch(0.98, 1.36, -1.02, -0.45, 0.005)
    own(b, mesh("lines", *merge(L), clay("linem", LINE, 0.6, 0.0)), mesh("doors", *merge(D), clay("doorm", (0.16, 0.16, 0.17), 0.6, 0.0)))
    H = []
    for x in (1.775, -1.535):  # door handles
        for s in (0, 1):
            q = 0.05
            H.append(capsule(on(x, q if s == 0 else math.pi - q, 0.004)[0], on(x + 0.022, q if s == 0 else math.pi - q, 0.004)[0], 0.0045, 0.0045, 8, 2))
    own(b, mesh("handles", *merge(H), clay("steelm", (0.40, 0.41, 0.43), 0.3, 0.0)))
    # a thin dark pinstripe under the red band, and a light frame round every window
    navy = clay("pin", (0.03, 0.05, 0.12), 0.45, 0.0)
    own(b, mesh("pinstripe", *merge([line([(x, q) for x in np.linspace(-2.3, 2.2, 90)], 0.010, 0.0040) for q in (math.asin(-0.375), math.pi - math.asin(-0.375))]), navy))
    F = []
    for x in np.arange(-1.45, 1.62, 0.115):
        r, z = sec(x) if x < -1 else (0.31, 0.0)
        for s in (-1, 1):
            q = math.asin((0.062 - z) / r)
            k = [(x + 0.033 * math.cos(t), q + 0.043 / r * math.sin(t)) for t in np.linspace(0, math.tau, 21)]
            F.append(line([(u, a if s == 1 else math.pi - a) for u, a in k], 0.0085, 0.0042))
    own(b, mesh("frames", *merge(F), clay("framem", (0.46, 0.47, 0.49), 0.3, 0.0)))

    # wings: slats, flaps, ailerons, spoilers, access panels
    def wingpt(u, f, s, up, spec, lift=0.0025):
        root, tip, le0, le1, y0, y1, z0, z1, t0, t1 = spec
        k = 1 - max(0, (u - 0.9) / 0.1) ** 2 * 0.45
        c, le, y, z, t = (root + (tip - root) * u) * k, le0 + (le1 - le0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u, (t0 + (t1 - t0) * u) * k
        q = math.acos(1 - 2 * f)
        h = t * math.sin(q) * (0.75 + 0.45 * math.cos(q))
        return (le - c * f, y * s, z + up * (h + lift)), (0, 0, up)
    W = (1.05, 0.26, 0.62, -0.72, 0.12, 2.38, -0.17, 0.10, 0.075, 0.018)
    T = (0.52, 0.20, -1.78, -2.28, 0.05, 0.92, 0.12, 0.20, 0.032, 0.010)
    L, B = [], []
    for s in (-1, 1):
        for up in (-1, 1):
            seg = lambda u0, f0, u1, f1, w=0.0055, sp=W: L.append(ribbon(*zip(*[wingpt(u0 + (u1 - u0) * v, f0 + (f1 - f0) * v, s, up, sp) for v in np.linspace(0, 1, 24)]), w))  # noqa: B023,E731
            seg(0.09, 0.11, 0.95, 0.11)
            seg(0.09, 0.72, 0.95, 0.70, 0.008)
            for u in (0.10, 0.34, 0.45, 0.72, 0.95):
                seg(u, 0.71, u, 0.985)
            for u in (0.22, 0.36, 0.50, 0.64, 0.78, 0.92):
                seg(u, 0.02, u, 0.11, 0.004)
            for u in (0.18, 0.30, 0.42, 0.54, 0.66, 0.80):
                seg(u, 0.13, u, 0.70, 0.0032)
            seg(0.10, 0.40, 0.95, 0.40, 0.0032)
            if up > 0:
                seg(0.16, 0.58, 0.70, 0.58, 0.005)
            seg(0.10, 0.68, 0.96, 0.66, 0.005, T)
            B += [tiny(wingpt(u, f, s, up, W, 0.0005)[0], 0.0030) for f in (0.135, 0.38, 0.42, 0.685) for u in np.linspace(0.1, 0.94, 60)]
        for u in (0.20, 0.42, 0.62):  # the fairings of the flap tracks
            p = A(wingpt(u, 0.80, s, -1, W)[0])
            own(b, mesh("track", *egg(p + (-0.05, 0, -0.012), (0.155, 0.020, 0.026)), clay("trackm", (0.36, 0.38, 0.41), 0.45, 0.0)))
        tp = A(wingpt(0.985, 0.25, s, 1, W)[0])
        own(b, mesh("navl", *egg(tp, (0.030, 0.016, 0.012)), glow((1.0, 0.04, 0.02) if s > 0 else (0.05, 1.0, 0.25), 7)))
        for u in np.linspace(0.62, 0.95, 5):  # static wicks
            p = A(wingpt(u, 0.99, s, 1, W)[0])
            own(b, mesh("wick", *capsule(p, p + (-0.045, 0, 0), 0.0022, 0.0012, 6, 2), clay("wickm", (0.05, 0.05, 0.05), 0.6, 0.0)))
    own(b, mesh("wlines", *merge(L), clay("wlinem", (0.15, 0.16, 0.18), 0.6, 0.0)))
    # fin: rudder hinge, ribs, a white band
    L = []

    def finpt(u, f, s):
        c, le, z, t = 0.78 - 0.48 * u, -1.52 - 0.68 * u, 0.18 + 1.02 * u, 0.040 - 0.026 * u
        q = math.acos(1 - 2 * f)
        return (le - c * f, s * (t * math.sin(q) * (0.75 + 0.45 * math.cos(q)) + 0.002), z), (0, s, 0)
    for s in (-1, 1):
        fl = lambda u0, f0, u1, f1, w=0.005: ribbon(*zip(*[finpt(u0 + (u1 - u0) * v, f0 + (f1 - f0) * v, s) for v in np.linspace(0, 1, 20)]), w)  # noqa: B023,E731
        L += [fl(0.12, 0.68, 0.93, 0.66, 0.007), fl(0.12, 0.10, 0.93, 0.10), fl(0.50, 0.68, 0.50, 0.98), fl(0.36, 0.10, 0.36, 0.67, 0.0035), fl(0.62, 0.10, 0.62, 0.67, 0.0035)]
    own(b, mesh("flines", *merge(L), clay("flinem", (0.22, 0.012, 0.010), 0.6, 0.0)))
    own(b, mesh("fairing", *egg((0.10, 0, -0.245), (0.66, 0.215, 0.105)), clay("fairm", (0.36, 0.38, 0.41), 0.45, 0.10)))
    # engines: cowl joints, latches, a strake, the hot section behind
    for y in (0.86, -0.86):
        c = A([0.62, y, -0.42])
        rg = lambda x, r, w=0.005: ribbon([c + (x, r * math.cos(q), r * math.sin(q)) for q in np.linspace(0, math.tau, 49)], [(0, math.cos(q), math.sin(q)) for q in np.linspace(0, math.tau, 49)], w)  # noqa: B023,E731
        own(b, mesh("cowl", *merge([rg(0.205, 0.1845), rg(-0.15, 0.1745, 0.006), rg(-0.02, 0.1810, 0.004), rg(0.115, 0.1885, 0.004)]), clay("cowlm", (0.17, 0.17, 0.18), 0.6, 0.0)))
        B += [tiny(c + (x, r * math.cos(q), r * math.sin(q)), 0.0030) for x, r in ((0.19, 0.1845), (-0.135, 0.1755), (-0.165, 0.1700), (0.10, 0.1870)) for q in np.linspace(0, math.tau, 41)[:-1]]
        own(b, mesh("latch", *merge([capsule(c + (x, 0.012 * s, -0.1845), c + (x + 0.03, 0.012 * s, -0.1845), 0.004, 0.004, 8, 2) for x in (0.0, 0.07, 0.14) for s in (-1, 1)]), clay("steelm", (0.40, 0.41, 0.43), 0.3, 0.0)))
        hot = clay("hot", (0.13, 0.115, 0.105), 0.35, 0.0)
        own(b, mesh("core", *merge([capsule(c + (-0.36, 0, 0), c + (-0.50, 0, 0), 0.080, 0.050, 32, 4), capsule(c + (-0.50, 0, 0), c + (-0.60, 0, 0), 0.036, 0.010, 24, 4)]), hot))
    for x in (1.93, 1.96):
        for s in (-1, 1):  # speed probes
            q = -0.12 if s > 0 else math.pi + 0.12
            p, o = A(on(x, q, 0)[0]), A(on(x, q, 0.022)[0])
            own(b, mesh("probe", *merge([capsule(p, o, 0.0035, 0.003, 8, 2), capsule(o, o + (0.036, 0, 0), 0.003, 0.002, 8, 2)]), clay("steelm", (0.40, 0.41, 0.43), 0.3, 0.0)))
    for x, s in ((1.05, 1), (-0.55, 1), (0.75, -1)):  # blade aerials
        r, z = sec(x)
        own(b, mesh("aerial", [(x, -0.005, z + s * r), (x, 0.005, z + s * r), (x - 0.075, 0, z + s * r), (x - 0.045, -0.002, z + s * (r + 0.062)), (x - 0.045, 0.002, z + s * (r + 0.062)), (x - 0.085, 0, z + s * (r + 0.062))], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5)], clay("aerialm", (0.60, 0.60, 0.58), 0.5, 0.0)))
    j.beacons = [own(b, mesh("beacon", *egg((0.30, 0, 0.318), (0.028, 0.020, 0.020)), glow((1.0, 0.05, 0.02), 5)))]
    # wiper, and rows of rivets beside the hull's frames
    for x in (-1.66, -0.94, -0.22, 0.50, 1.22, 1.90):
        for dx in (-0.016, 0.016):
            B += [tiny(on(x + dx, q, 0.0005)[0], 0.0028) for q in np.linspace(0, math.tau, 81)[:-1]]
    own(b, mesh("rivets", *merge(B), clay("rivet", (0.40, 0.40, 0.41), 0.4, 0.0)))


_T = (A([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])


def tiny(c, r):
    return _T[0] * r + A(c, float), _T[1]
