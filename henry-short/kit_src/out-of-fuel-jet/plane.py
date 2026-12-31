"""The sets and props of the out-of-fuel-jet short, in clay: the jet, the sky, the cockpit, the apron, the map, the airfield and the camp.
The jet has the proportions of a Boeing 767-200 but no airline's name or badge. All rooms, people and staging are invented."""
import math

import bpy
import numpy as np
from mathutils import Vector as V

from detail import blades, concrete, crop, flowers, fluffy, grassy, haze_clouds, jet_detail, tree, treeline
from kit import A, S, box, capsule, clay, egg, glow, lamp, lump, merge, mesh, tube, world

WHITE_, RED, GREY_, DARK = (0.74, 0.73, 0.69), (0.62, 0.035, 0.022), (0.36, 0.38, 0.41), (0.020, 0.024, 0.032)
R0 = 0.31  # radius of the fuselage; one unit is about ten metres


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    S.collection.objects.link(e)
    e.location, e.parent = loc, parent
    return e


def own(parent, *objs):
    for o in objs:
        o.parent = parent
    return objs[0]


def loft(rows, n):
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    return np.vstack(rows), F


def cyl(a, b, ra, rb=None, n=40, soft=0.012):
    """A flat-ended round block with softened edges, from a to b."""
    a, b, rb = A(a, float), A(b, float), ra if rb is None else rb
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    x = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    e = min(soft, L * 0.35, ra * 0.4, rb * 0.4)
    q = np.arange(n) * math.tau / n
    ring = lambda u, r: a + d * u + (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y) * r  # noqa: E731
    rows = [ring(0, 1e-4), ring(0, ra * 0.6), ring(0, ra - e), ring(e * 0.3, ra - e * 0.3), ring(e, ra), ring(L - e, rb), ring(L - e * 0.3, rb - e * 0.3), ring(L, rb - e), ring(L, rb * 0.6), ring(L, 1e-4)]
    return loft(rows, n)


def label(txt, loc, size, m, rot=(math.pi / 2, 0, 0), deep=0.004):
    c = bpy.data.curves.new("label", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude = txt, size, "CENTER", "CENTER", deep
    c.materials.append(m)
    o = bpy.data.objects.new("label", c)
    S.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return o


def _wing(root, tip, le0, le1, y0, y1, z0, z1, t0, t1, side, n=24, m=14, vertical=False):
    rows = []
    for i in range(m):
        u = i / (m - 1)
        k = 1 - max(0, (u - 0.9) / 0.1) ** 2 * 0.45
        c, le, y, z, t = (root + (tip - root) * u) * k, le0 + (le1 - le0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u, (t0 + (t1 - t0) * u) * k
        q = np.arange(n) * math.tau / n
        x = le - c * (0.5 - 0.5 * np.cos(q))
        h = t * np.sin(q) * (0.75 + 0.45 * np.cos(q))
        rows.append(np.column_stack([x, h, np.full(n, y)] if vertical else [x, np.full(n, y * side), z + h]))
    P, F = loft(rows, n)
    for r in (0, m - 1):
        P = np.vstack([P, P[r * n:r * n + n].mean(0)])
        F += [(r * n + j, r * n + (j + 1) % n, len(P) - 1) for j in range(n)]
    return P, F


class Jet:
    """Nose towards +x, left wing towards +y, wheels at z = -0.80. `body` carries everything; fan(side, angle), burn(side, 0 to 1), gear."""

    def __init__(self, wheels=False):
        white, red, grey, dark = clay("jetw", WHITE_, 0.42, 0.10), clay("jetr", RED, 0.42, 0.10), clay("jetg", GREY_, 0.45, 0.10), clay("jetd", DARK, 0.25, 0.0)
        self.body = b = empty("jet")
        n, xs = 96, np.unique(np.concatenate([np.linspace(-2.45, 1.55, 60), 2.42 - 0.87 * np.linspace(1, 0, 34) ** 1.6]))
        rows = []
        for x in xs:
            r, z = self.section(x)
            q = np.arange(n) * math.tau / n
            rows.append(np.column_stack([np.full(n, x), r * np.cos(q), z + r * np.sin(q)]))
        P, F = loft(rows, n)
        own(b, mesh("fuselage", P, F, white))

        def skin(x0, x1, s0, s1, m, nx=60, na=8, lift=0.0035, sides=(-1, 1)):
            """A patch of colour laid on the fuselage between two heights (in radii, relative to its axis)."""
            X = np.linspace(x0, x1, nx)
            for sd in sides:
                rows = []
                for x in X:
                    r, z = self.section(x)
                    q = np.linspace(math.asin(s0), math.asin(s1), na)
                    rows.append(np.column_stack([np.full(na, x), sd * (r + lift) * np.cos(q), z + (r + lift) * np.sin(q)]))
                own(b, mesh("skin", np.vstack(rows), [(i * na + j, i * na + j + 1, (i + 1) * na + j + 1, (i + 1) * na + j) for i in range(nx - 1) for j in range(na - 1)], m))
        skin(-2.35, 2.24, -0.30, -0.08, red, 110)
        skin(-2.3, 2.1, -0.985, -0.66, grey, 90)
        for x0, x1, s0, s1 in ((1.965, 2.045, 0.36, 0.66), (2.058, 2.150, 0.36, 0.72)):
            skin(x0, x1, s0, s1, dark, 8, 10, 0.004)
        for sd in (-1, 1):  # the two front panes
            rows = []
            for x in np.linspace(2.165, 2.275, 10):
                r, z = self.section(x)
                q = np.linspace(math.radians(47), math.radians(86), 10)
                rows.append(np.column_stack([np.full(10, x), sd * (r + 0.004) * np.cos(q), z + (r + 0.004) * np.sin(q)]))
            own(b, mesh("skin", np.vstack(rows), [(i * 10 + j, i * 10 + j + 1, (i + 1) * 10 + j + 1, (i + 1) * 10 + j) for i in range(9) for j in range(9)], dark))
        W = []
        for x in np.arange(-1.45, 1.62, 0.115):
            r, z = R0, 0.0
            if x < -1.0:
                u = (-1.0 - x) / 1.45
                r, z = R0 * (1 - 0.86 * u ** 1.5), 0.20 * u ** 1.5
            h = 0.062
            for s in (-1, 1):
                W.append(egg((x, s * math.sqrt(max(0, r * r - (h - z) ** 2)), h), (0.026, 0.010, 0.034)))
        own(b, mesh("windows", *merge(W), dark))
        for s in (-1, 1):
            own(b, mesh("wing", *_wing(1.05, 0.26, 0.62, -0.72, 0.12, 2.38, -0.17, 0.10, 0.075, 0.018, s), grey))
            own(b, mesh("tailplane", *_wing(0.52, 0.20, -1.78, -2.28, 0.05, 0.92, 0.12, 0.20, 0.032, 0.010, s), grey))
        own(b, mesh("fin", *_wing(0.78, 0.30, -1.52, -2.20, 0.18, 1.20, 0, 0, 0.040, 0.014, 1, vertical=True), red))
        self.fans, self.glows, self.smoke = {}, {}, {}
        for s, y in (("L", 0.86), ("R", -0.86)):
            c = A([0.62, y, -0.42])
            prof = [(-0.42, 0.095), (-0.36, 0.125), (-0.15, 0.172), (0.12, 0.186), (0.24, 0.180), (0.285, 0.166), (0.275, 0.150), (0.20, 0.146), (0.08, 0.146)]
            q = np.arange(48) * math.tau / 48
            P, F = loft([np.column_stack([np.full(48, x), r * np.cos(q), r * np.sin(q)]) + c for x, r in prof], 48)
            own(b, mesh("nacelle", P, F, [white, red, grey, clay("lip", (0.50, 0.52, 0.55), 0.25, 0.0)], [3 if 4 <= f[0] // 48 <= 6 else 1 if f[0] // 48 in (2,) else 0 for f in F]))
            own(b, mesh("pylon", *merge([capsule(c + (-0.10, 0, 0.13), c + (-0.46, 0, 0.24), 0.045, 0.030)]), grey))
            e = self.fans[s] = empty("fan", c + (0.10, 0, 0), b)
            disc = mesh("disc", *cyl((-0.02, 0, 0), (-0.01, 0, 0), 0.146, 0.146), dark)
            bl = []
            for i in range(16):
                a = math.tau * i / 16
                d, w = A([0, math.cos(a), math.sin(a)]), A([0, -math.sin(a), math.cos(a)])
                k0, k1 = d * 0.035, d * 0.138
                g = A([0.020, 0, 0])
                V0 = [k0 - w * 0.006 - g, k0 + w * 0.006 + g, k1 + w * 0.020 + g, k1 - w * 0.016 - g]
                bl.append((A(V0) + A([0.022, 0, 0]), [(0, 1, 2, 3)]))
            blades = mesh("blades", *merge(bl), clay("blade", (0.46, 0.48, 0.52), 0.3, 0.0))
            blades.modifiers.new("s", "SOLIDIFY").thickness = 0.005
            cone = mesh("cone", *egg((0.03, 0, 0), (0.060, 0.042, 0.042)), dark)
            swirl = mesh("swirl", *merge([capsule((0.055, 0.010, 0.0), (0.040, 0.030, 0.018), 0.007, 0.009, 10, 3), capsule((0.040, 0.030, 0.018), (0.028, 0.022, 0.034), 0.009, 0.006, 10, 3)]), white)
            own(e, disc, blades, cone, swirl)
            self.glows[s] = own(b, mesh("burn", *egg((c + (-0.43, 0, 0)), (0.05, 0.088, 0.088)), glow((1.0, 0.36, 0.06), 6)))
        self.nose = empty("nose", (1.72, 0, -0.26), b)
        self.wheels = []
        steel, tyre = clay("strut", (0.55, 0.56, 0.58), 0.35, 0.0), clay("tyre", (0.03, 0.03, 0.034), 0.7, 0.1)
        own(self.nose, mesh("leg", *capsule((0, 0, 0), (0, 0, -0.44), 0.030, 0.026), steel), mesh("tyre", *merge([cyl((0, y - 0.018, -0.45), (0, y + 0.018, -0.45), 0.088, 0.088, 32, 0.015) for y in (-0.052, 0.052)]), tyre))
        for y in (-0.44, 0.44):
            own(b, mesh("leg", *capsule((-0.28, y, -0.16), (-0.28, y, -0.66), 0.040, 0.036), steel))
            own(b, mesh("tyre", *merge([cyl((-0.28 + dx, y + dy - 0.022, -0.69), (-0.28 + dx, y + dy + 0.022, -0.69), 0.108, 0.108, 32, 0.02) for dx in (-0.13, 0.13) for dy in (-0.066, 0.066)]), tyre))
        if not wheels:
            for o in S.objects:
                if o.name.split(".")[0] in ("leg", "tyre"):
                    o.hide_render = True
        jet_detail(self, own)

    @staticmethod
    def section(x):
        """Radius and height of the fuselage at x."""
        r, z = R0, 0.0
        if x > 1.55:
            u = min(1.0, (x - 1.55) / 0.87)
            r, z = R0 * math.sqrt(max(1e-4, 1 - u ** 2.1)), -0.085 * u ** 1.6
        if x < -1.0:
            u = (-1.0 - x) / 1.45
            r, z = R0 * (1 - 0.86 * u ** 1.5), 0.20 * u ** 1.5
        return r, z

    def at(self, loc, yaw=0.0, pitch=0.0, roll=0.0, k=1.0):
        """pitch up and roll to the right are positive."""
        self.body.rotation_mode = "XYZ"
        self.body.location, self.body.rotation_euler, self.body.scale = loc, (roll, -pitch, yaw), (k,) * 3

    def fan(self, s, a):
        self.fans[s].rotation_euler = (a, 0, 0)

    def dead(self):
        """Both engines out."""
        for s in "LR":
            self.burn(s, 0)
        return self

    def burn(self, s, q):
        g = self.glows[s]
        g.hide_render = q < 0.02
        next(x for x in g.data.materials[0].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 6 * q


def sky(low=(1.0, 0.62, 0.36), mid=(0.50, 0.66, 0.86), top=(0.10, 0.27, 0.58), k=0.9, sun=3.2, sun_from=(-0.5, -0.75, 0.42), warm=(1.0, 0.80, 0.58)):
    """An evening sky: warm at the horizon, blue above."""
    world((1, 1, 1), k)
    nt = S.world.node_tree
    N, L = nt.nodes.new, nt.links.new
    tc, sp, cr = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB")
    L(tc.outputs["Generated"], sp.inputs[0])
    L(sp.outputs[2], cr.inputs[0])
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*low, 1)
    e[1].position, e[1].color = 0.62, (*top, 1)
    x = e.new(0.20)
    x.color = (*mid, 1)
    L(cr.outputs[0], next(n for n in nt.nodes if n.type == "BACKGROUND").inputs[0])
    o = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    S.collection.objects.link(o)
    o.data.energy, o.data.color, o.data.angle = sun, warm, 0.12
    o.rotation_euler = V(tuple(A(sun_from, float))).to_track_quat("Z", "Y").to_euler()
    haze_clouds(0.8, 2.2, 1.7)
    return o


_CLOUDS = {}


def small(c, q):
    from head import orb
    o, f = orb(18, 12)
    return o * A([q, q, q * 0.92]) + c, f


def cloud(loc, k=1.0, seed=0, m=None):
    """A heap of billows, large and small. Six shapes are made once and shared."""
    key = seed % 6
    if key not in _CLOUDS:
        R = np.random.default_rng(key)
        P, big = [], [(A([R.uniform(-1.1, 1.1), R.uniform(-0.35, 0.35), R.uniform(-0.06, 0.14)]), A([R.uniform(0.35, 0.60), R.uniform(0.32, 0.5), R.uniform(0.26, 0.42)])) for _ in range(9)]
        for c, r in big:
            P.append(egg(c, r * 0.94))
            for w_ in range(44):
                d = R.normal(0, 1, 3)
                d[2] = abs(d[2]) * 0.9 - 0.15
                d /= np.linalg.norm(d)
                q = R.uniform(0.15, 0.27) if w_ < 12 else R.uniform(0.055, 0.13)
                P.append(small(c + d * r * (0.80 if w_ < 12 else 0.97), q))
        vv, ff = merge(P)
        vv[:, 2] = np.maximum(vv[:, 2], -0.16 + 0.02 * np.sin(5 * vv[:, 0]))
        o = mesh("cloud", vv, ff, m or cloudm())
        _CLOUDS[key] = o.data
    else:
        o = bpy.data.objects.new("cloud", _CLOUDS[key])
        S.collection.objects.link(o)
    o.location, o.scale = loc, (k * (1 if seed % 4 < 2 else -1), k * (1 if seed % 2 else -1), k)
    return o


def cloudm():
    return fluffy(clay("cloudm", (0.80, 0.80, 0.82), 0.95, 0.0))


SHIRT_, NAVY = (0.66, 0.67, 0.68), (0.018, 0.028, 0.060)


def ride(p, o):
    """Something fixed to the chest."""
    p.parts.append((o, A([v.co[:] for v in o.data.vertices]), None))


def uniform(p, stripes=4):
    """A pilot's black tie and gold shoulder stripes over a white shirt."""
    ride(p, mesh("tie", *merge([egg((0, -0.128, 1.222), (0.021, 0.016, 0.018)), capsule((0, -0.140, 1.20), (0, -0.166, 1.02), 0.013, 0.026, 14, 4, 0.5)]), clay("tiem", (0.015, 0.016, 0.022), 0.6, 0.0)))
    navy, gold = clay("epau", NAVY, 0.6, 0.0), clay("gold", (0.86, 0.52, 0.09), 0.35, 0.0)
    for s in (-1, 1):
        ride(p, mesh("epaulette", *egg((s * 0.150, -0.004, 1.247), (0.060, 0.046, 0.017)), navy))
        ride(p, mesh("stripe", *merge([egg((s * (0.122 + 0.018 * i), -0.004, 1.2625 - 0.0022 * i), (0.0055, 0.040, 0.007)) for i in range(stripes)]), gold))
    return p


def vest(p, col=(0.95, 0.30, 0.02)):
    """Two bright bands across a mechanic's chest."""
    m = glow((0.95, 0.80, 0.25), 0.55)
    return p, m, col


# ---- the cockpit ---------------------------------------------------------------------------------------------------------
class Panel:
    """The instrument panel, face on (towards -y): four main screens, four small round stand-by dials, a warning light and three fuel windows."""

    def __init__(self, at=(0, 0, 1.3), k=1.0):
        self.e = e = empty("panel", at)
        e.scale = (k,) * 3
        board, rim, dark, cream = clay("board", (0.20, 0.23, 0.25), 0.6, 0.12), clay("rim", (0.07, 0.08, 0.09), 0.5, 0.1), clay("screenoff", (0.010, 0.013, 0.016), 0.15, 0.0), clay("cream", (0.80, 0.76, 0.62), 0.6, 0.0)
        own(e, box((0, 0.10, 0.45), (3.2, 0.12, 3.6), board, 0.05))
        self.lit, self.mats = [], []
        for x, z, kind in ((-0.27, 0.30, 0), (0.27, 0.30, 1), (-0.27, -0.24, 2), (0.27, -0.24, 3)):
            own(e, box((x, 0.03, z), (0.49, 0.07, 0.47), rim, 0.03), box((x, -0.008, z), (0.42, 0.02, 0.40), dark, 0.016))
            self._screen(e, x, z, kind)
        hand_ = clay("needle", (0.75, 0.10, 0.04), 0.5, 0.0)
        for i, x in enumerate((-0.39, -0.13, 0.13, 0.39)):  # flat round dials: a rim, a cream face, short marks and one straight needle
            z, a = -0.66, (2.2, 0.6, 1.2, 2.7)[i]
            own(e, mesh("rim", *cyl((x, 0.05, z), (x, -0.012, z), 0.118, 0.118, 56), rim), mesh("dial", *cyl((x, 0.0, z), (x, -0.018, z), 0.098, 0.098, 56, 0.004), cream))
            own(e, mesh("tick", *merge([capsule((x + r * math.cos(q), -0.019, z + r * math.sin(q)), (x + 0.088 * math.cos(q), -0.019, z + 0.088 * math.sin(q)), 0.0030, 0.0030, 6, 2) for k_, q in enumerate(np.arange(12) * math.tau / 12) for r in (0.068 if k_ % 3 == 0 else 0.077,)]), rim))
            own(e, mesh("needle", *capsule((x - 0.018 * math.cos(a), -0.028, z - 0.018 * math.sin(a)), (x + 0.066 * math.cos(a), -0.028, z + 0.066 * math.sin(a)), 0.0060, 0.0030, 10, 2), hand_), mesh("hub", *cyl((x, -0.018, z), (x, -0.036, z), 0.014, 0.014, 24, 0.003), rim))
        # the fuel row, above the screens
        self.fuel = []
        for i, x in enumerate((-0.24, 0.05, 0.34)):
            own(e, box((x, 0.03, 0.78), (0.26, 0.06, 0.17), cream, 0.02), box((x, -0.004, 0.78), (0.215, 0.02, 0.122), dark, 0.016))
        pump = [box((-0.52, 0.0, 0.76), (0.12, 0.05, 0.17), clay("pump", (0.90, 0.50, 0.03), 0.5, 0.0), 0.016), box((-0.52, -0.027, 0.795), (0.075, 0.02, 0.055), dark, 0.010), box((-0.52, 0.0, 0.665), (0.16, 0.05, 0.025), clay("pump", (0.90, 0.50, 0.03), 0.5, 0.0), 0.010),
                tube([(-0.455, 0, 0.71), (-0.425, 0, 0.71), (-0.415, 0, 0.80), (-0.435, 0, 0.84), (-0.46, 0, 0.845)], 0.010, clay("pump", (0.90, 0.50, 0.03), 0.5, 0.0), 8)]
        own(e, *pump)
        self.warnm = glow((1.0, 0.33, 0.01), 0.0)
        own(e, box((0.0, 0.02, 1.03), (0.78, 0.06, 0.15), rim, 0.02), box((0.0, -0.012, 1.03), (0.70, 0.03, 0.095), self.warnm, 0.014))
        next(n for n in self.warnm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.06, 0.025, 0.01, 1)
        import props
        props.panel_detail(self)
        self.txt = own(e, label("LOW FUEL PRESSURE", (0, -0.030, 1.028), 0.062, clay("ink", (0.012, 0.010, 0.010), 0.6, 0.0)))

    def _g(self, col, k):
        m = glow(col, k)
        self.mats.append((m, k))
        return m

    def _screen(self, e, x, z, kind):
        y = -0.024
        cy, gr, am, bl, br, wh = [self._g(c, k) for c, k in (((0.10, 0.75, 1.0), 1.3), ((0.10, 1.0, 0.35), 1.3), ((1.0, 0.50, 0.05), 1.6), ((0.06, 0.25, 0.95), 1.0), ((0.42, 0.18, 0.05), 1.0), ((0.85, 0.90, 0.95), 1.1))]

        def line(a, b, m, r=0.0045, up=0.0):
            """A straight stroke on the glass, in the screen's own coordinates."""
            return mesh("stroke", *capsule((x + a[0], y - up, z + a[1]), (x + b[0], y - up, z + b[1]), r, r, 8, 2), m)

        def arc(c, r, q0, q1, m, w=0.0045, n=48):
            Q = np.linspace(q0, q1, n)
            return mesh("arc", *merge([capsule((x + c[0] + r * math.cos(p), y, z + c[1] + r * math.sin(p)), (x + c[0] + r * math.cos(q), y, z + c[1] + r * math.sin(q)), w, w, 8, 2) for p, q in zip(Q, Q[1:])]), m)
        o = []
        if kind == 0:  # the artificial horizon: sky over ground, a level white line, short level marks, the aircraft's own two wings in the middle
            o += [box((x, y, z + 0.085), (0.36, 0.008, 0.17), bl, 0.004), box((x, y, z - 0.085), (0.36, 0.008, 0.17), br, 0.004), line((-0.178, 0), (0.178, 0), wh, 0.0035, 0.004)]
            o += [line((-w, dz), (w, dz), wh, 0.0026, 0.004) for dz, w in ((0.045, 0.022), (0.090, 0.040), (0.135, 0.022), (-0.045, 0.022), (-0.090, 0.040), (-0.135, 0.022))]
            o += [line((-0.115, 0), (-0.045, 0), am, 0.0070, 0.012), line((0.045, 0), (0.115, 0), am, 0.0070, 0.012), mesh("dot", *cyl((x, y - 0.006, z), (x, y - 0.018, z), 0.009, 0.009, 24, 0.002), am)]
        elif kind == 1:  # the route: a compass arc with marks, one straight course line to the next waypoint
            c = (0, -0.125)
            o += [arc(c, 0.255, 0.75, math.pi - 0.75, cy)] + [line((c[0] + 0.255 * math.cos(q), c[1] + 0.255 * math.sin(q)), (c[0] + 0.238 * math.cos(q), c[1] + 0.238 * math.sin(q)), cy, 0.0032) for q in np.linspace(0.75, math.pi - 0.75, 13)]
            o += [line((0, -0.085), (0, 0.075), gr), arc((0, 0.088), 0.013, 0, math.tau, gr, 0.0035, 25)]
            o += [line((0, -0.095), (-0.016, -0.135), wh, 0.0036), line((0, -0.095), (0.016, -0.135), wh, 0.0036), line((-0.016, -0.135), (0.016, -0.135), wh, 0.0036)]
        elif kind == 2:  # the engines: two pairs of round gauges, each with one straight needle, left and right the same
            for dx in (-0.088, 0.088):
                for dz, a in ((0.088, 1.05), (-0.085, 1.55)):
                    o += [arc((dx, dz), 0.066, -0.6, math.pi + 0.6, cy), line((dx, dz), (dx + 0.054 * math.cos(a), dz + 0.054 * math.sin(a)), gr, 0.0045, 0.004), mesh("dot", *cyl((x + dx, y - 0.002, z + dz), (x + dx, y - 0.014, z + dz), 0.009, 0.009, 24, 0.002), wh)]
                    o += [line((dx + 0.066 * math.cos(q), dz + 0.066 * math.sin(q)), (dx + 0.056 * math.cos(q), dz + 0.056 * math.sin(q)), cy, 0.0028) for q in np.linspace(-0.6, math.pi + 0.6, 7)]
        else:  # systems: four upright bars on one base line
            o += [line((-0.15, -0.13), (0.15, -0.13), wh, 0.0035)]
            for i, h in enumerate((0.19, 0.19, 0.155, 0.155)):
                dx = -0.111 + 0.074 * i
                o += [box((x + dx, y, z - 0.125 + h / 2), (0.034, 0.008, h), gr if i < 2 else cy, 0.003)] + [line((dx + 0.024, dz), (dx + 0.033, dz), wh, 0.0024) for dz in np.linspace(-0.10, 0.12, 6)]
        for q in o:
            own(e, q)
        self.lit += o

    def on(self, q):
        for o in self.lit:
            o.hide_render = q < 0.02
        for m, k in self.mats:
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = k * q

    def warn(self, q):
        next(n for n in self.warnm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 3.2 * q


def yoke(x):
    """A control wheel; origin at its hub."""
    e = empty("yoke", (x, -0.42, 1.0))
    m = clay("yokem", (0.055, 0.060, 0.070), 0.45, 0.0)
    own(e, tube([(-0.150, 0, 0.105), (-0.155, 0, -0.055), (-0.06, 0, -0.075), (0.06, 0, -0.075), (0.155, 0, -0.055), (0.150, 0, 0.105)], 0.0165, m, 12), box((0, 0, -0.065), (0.15, 0.05, 0.075), m, 0.02))
    own(empty("stem", (0, 0, 0), None), tube([(x, -0.45, 0.935), (x, -0.62, 0.45)], 0.030, m))
    return e


def cockpit(night=False):
    """Seen from where the windscreen is: two seats, the back wall with its breakers, the glare shield in front."""
    wall, dark, seat = clay("wall", (0.165, 0.200, 0.215), 0.7, 0.12), clay("shield", (0.030, 0.034, 0.040), 0.7, 0.10), clay("seat", (0.10, 0.155, 0.23), 0.8, 0.12)
    box((0, 1.25, 1.4), (3.2, 0.14, 3.4), wall, 0.04)
    for s in (-1, 1):
        box((s * 1.13, 0.2, 1.4), (0.14, 2.6, 3.4), wall, 0.04)
        box((s * 0.43, 0.27, 1.10), (0.48, 0.13, 0.98), seat, 0.06)
        box((s * 0.43, 0.25, 1.64), (0.27, 0.10, 0.20), seat, 0.045)
        for i in range(5):  # breakers on the back wall
            for j in range(7):
                mesh("breaker", *egg((s * (0.50 + 0.105 * i), 1.165, 1.62 + 0.115 * j), (0.020, 0.018, 0.020)), clay("br", (0.62, 0.58, 0.46) if (i * 3 + j) % 11 else (0.90, 0.40, 0.03), 0.5, 0.0))
    box((0, 1.17, 1.15), (0.60, 0.05, 2.1), clay("door", (0.30, 0.33, 0.34), 0.6, 0.12), 0.03)
    box((0, 0.15, 2.32), (1.0, 1.0, 0.16), dark, 0.04)
    lit = [glow(c, 1.8) for c in ((1.0, 0.70, 0.30), (0.20, 0.85, 1.0), (0.3, 1.0, 0.4))]
    for i in range(6):
        for j in range(2):
            mesh("lamp", *egg((-0.38 + 0.152 * i, -0.355, 2.29 + 0.062 * j), (0.022, 0.012, 0.016)), lit[(i + j) % 3])
    vv, ff = merge([capsule((-1.05, -0.80, 0.80), (1.05, -0.80, 0.80), 0.135, 0.135, 28, 6)])
    mesh("glare", vv, ff, dark)
    box((0, -0.80, 0.35), (2.2, 0.24, 0.9), dark, 0.04)
    world((0.55, 0.66, 0.85), 0.22 if night else 0.36)
    import props
    props.cockpit_detail()
    return yoke(0.43), yoke(-0.43)


# ---- the ground ----------------------------------------------------------------------------------------------------------
GRASS, ROAD = (0.20, 0.30, 0.055), (0.17, 0.17, 0.18)


def tuft(n, area, seed, m, avoid=None):
    R = np.random.default_rng(seed)
    P = []
    while len(P) < n:
        x, y = R.uniform(area[0], area[1]), R.uniform(area[2], area[3])
        if avoid and avoid(x, y):
            continue
        for _ in range(3):
            a = R.uniform(0, math.tau)
            P.append(capsule((x, y, -0.02), (x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), R.uniform(0.08, 0.17)), 0.022, 0.006, 7, 2))
    return mesh("tuft", *merge(P), m)


def tent(loc, yaw, col, k=1.0):
    """A ridge tent with an open front (towards -y at yaw 0)."""
    w, d, h = 0.95, 1.15, 1.30
    m, inside = clay("tent", col, 0.8, 0.12), clay("tentin", tuple(c * 0.22 for c in col), 0.9, 0.0)
    e = empty("tent", loc)
    e.rotation_euler, e.scale = (0, 0, yaw), (k,) * 3
    P = [(-w, -d, 0), (0, -d, h), (w, -d, 0), (-w, d, 0), (0, d, h), (w, d, 0)]
    o = mesh("tentw", P, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 5)], m)
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.05
    q = mesh("flap", [(-w, -d, 0), (-0.02, -d, h - 0.03), (-0.44, -d - 0.02, 0), (w, -d, 0), (0.02, -d, h - 0.03), (0.44, -d - 0.02, 0)], [(0, 1, 2), (3, 5, 4)], m)
    q.modifiers.new("s", "SOLIDIFY").thickness = 0.04
    for x in (o, q):
        x.data.polygons.foreach_set("use_smooth", [False] * len(x.data.polygons))
    import props
    props.tent_detail(e, col, k)
    own(e, o, q, mesh("in", [(-w * 0.93, d * 0.9, 0.01), (0, d * 0.9, h * 0.93), (w * 0.93, d * 0.9, 0.01)], [(0, 1, 2)], inside), tube([(0, -d, 0), (0, -d, h + 0.05)], 0.022, clay("pole", (0.55, 0.50, 0.40), 0.5, 0.0)))
    return e


def caravan(loc, yaw=0.0):
    e = empty("caravan", loc)
    e.rotation_euler = (0, 0, yaw)
    cream, teal, dark, glass = clay("van", (0.76, 0.72, 0.60), 0.5, 0.10), clay("vanb", (0.05, 0.30, 0.32), 0.5, 0.10), clay("vand", (0.03, 0.03, 0.035), 0.6, 0.0), glow((1.0, 0.72, 0.34), 0.9)
    own(e, box((0, 0, 1.22), (2.9, 1.5, 1.55), cream, 0.28), box((0, -0.02, 0.72), (2.94, 1.50, 0.40), teal, 0.10), box((-0.62, -0.765, 1.45), (0.85, 0.04, 0.48), glass, 0.03), box((0.72, -0.765, 1.18), (0.62, 0.04, 1.25), teal, 0.04))
    own(e, *[mesh("tyre", *cyl((x, -0.70, 0.30), (x, -0.58, 0.30), 0.30, 0.30), dark) for x in (-0.35, 0.33)])
    return e


def dragster(loc, yaw=0.0, col=(0.80, 0.09, 0.02)):
    """A drag racing car: a long thin nose, small front wheels, huge back tyres, a wing. Nose towards +x."""
    e = empty("dragster", loc)
    e.rotation_euler = (0, 0, yaw)
    m, dark, steel, yel = clay("car", col, 0.35, 0.10), clay("cart", (0.025, 0.025, 0.03), 0.7, 0.1), clay("cars", (0.55, 0.56, 0.58), 0.3, 0.0), clay("cary", (0.92, 0.55, 0.03), 0.45, 0.0)
    own(e, mesh("nose", *capsule((-0.55, 0, 0.34), (2.15, 0, 0.21), 0.235, 0.07, 24, 6), m))
    for y in (-0.52, 0.52):
        own(e, mesh("tyre", *cyl((-0.95, y - 0.15, 0.50), (-0.95, y + 0.15, 0.50), 0.50, 0.50, 40, 0.07), dark), mesh("hub", *cyl((-0.95, y - 0.16, 0.50), (-0.95, y + 0.16, 0.50), 0.20, 0.20), steel))
        own(e, mesh("tyre", *cyl((1.75, y * 0.62 - 0.035, 0.23), (1.75, y * 0.62 + 0.035, 0.23), 0.23, 0.23), dark))
        own(e, tube([(-0.95, y * 0.55, 0.60), (-1.25, y * 0.55, 1.12)], 0.022, steel))
    own(e, tube([(1.75, -0.30, 0.23), (1.75, 0.30, 0.23)], 0.025, steel), tube([(-0.95, -0.5, 0.50), (-0.95, 0.5, 0.50)], 0.05, steel), box((-1.27, 0, 1.16), (0.42, 1.30, 0.05), yel, 0.02, (0, -0.18, 0)))
    own(e, box((-0.55, 0, 0.63), (0.42, 0.34, 0.26), steel, 0.04), mesh("pipes", *merge([capsule((-0.70 + 0.13 * i, s * 0.18, 0.58), (-0.82 + 0.13 * i, s * 0.36, 0.86), 0.034, 0.038, 12, 3) for i in range(4) for s in (-1, 1)]), steel))
    own(e, tube([(-0.12, -0.17, 0.45), (-0.16, -0.12, 0.92), (-0.16, 0.12, 0.92), (-0.12, 0.17, 0.45)], 0.026, steel))
    return e
