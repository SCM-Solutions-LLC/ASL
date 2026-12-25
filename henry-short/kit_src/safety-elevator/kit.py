"""Everything the shots of the safety-elevator short are built from, all clay, all made here.
The hall, crowd, clothes, crates and knife are invented: no picture of the 1854 exhibit is known. The toothed uprights, the
spring on top of the frame and the man on the platform follow the Practical Mechanic's Journal, July 1854 (see SOURCES)."""
import math
import sys
from pathlib import Path
from random import Random

import bpy
import numpy as np
from mathutils import Matrix
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from head import clay  # noqa: E402
from motion import Trek, blink, keys, planted, rz, spring, stance, walk, wob  # noqa: E402
from puppet import A, Puppet, capsule, egg, lump, merge, mesh, rot  # noqa: E402

FPS = 30
S = bpy.context.scene


def setup(pct=100, samples=48):
    r, c = S.render, S.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 94
    c.device, c.samples, c.use_adaptive_sampling = "CPU", samples, True
    if sys.platform == "darwin":  # a Mac renders on its own graphics chip
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "METAL"
        p.refresh_devices()
        for d in p.devices:
            d.use = d.type == "METAL"
        c.device = "GPU"
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 3, 2, 1, 1
    c.adaptive_threshold, r.use_persistent_data = 0.05, True
    c.sample_clamp_indirect = 4
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"


def camera(pos, look, lens, fstop, focus):
    o = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    S.collection.objects.link(o)
    S.camera = o
    o.location, o.rotation_euler = pos, (V(look) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    o.data.sensor_fit, o.data.sensor_width, o.data.lens = "HORIZONTAL", 24, lens
    o.data.dof.use_dof, o.data.dof.aperture_fstop = True, fstop
    o.data.dof.focus_distance = (V(focus) - V(pos)).length
    return o


def world(col, k):
    w = S.world = bpy.data.worlds.new("w")
    if not w.node_tree:
        w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value, b.inputs[1].default_value = (*col, 1), k


def lamp(kind, loc, energy, col, size=0.5, look=None, angle=None):
    o = bpy.data.objects.new(kind, bpy.data.lights.new(kind, kind))
    S.collection.objects.link(o)
    o.location, o.data.energy, o.data.color = loc, energy, col
    if kind == "AREA":
        o.data.size, o.visible_camera = size, False
    else:
        o.data.shadow_soft_size = size
    if angle:
        o.data.spot_size, o.data.spot_blend = math.radians(angle), 0.6
    if look is not None:
        o.rotation_euler = (V(look) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def glow(col, k):
    m = bpy.data.materials.new("glow")
    m.node_tree or setattr(m, "use_nodes", True)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


def wood(name, col, axis=0, scale=1.0):
    """Planks rolled from clay, with the grain dragged in by a tool."""
    return clay(name, col, 0.72, 0.35, grain=axis)


def box(c, size, m, bev=0.02, rot=(0, 0, 0), n=None):
    """A slab of clay: rounded edges that are not quite straight."""
    h = A(size, float) / 2
    r = min(max(bev, 0.016), h.min() * 0.9)
    k = [max(3, min(26, int(v / 0.055) + 2)) for v in size]
    VV, F = [], []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        tu, tw = (np.concatenate([[-1], np.linspace(-1 + r / h[q], 1 - r / h[q], k[q]), [1]]) for q in (u, w))
        for sg in (-1, 1):
            o = len(VV)
            for i in tu:
                for j in tw:
                    p = np.zeros(3)
                    p[ax], p[u], p[w] = sg * h[ax], i * h[u], j * h[w]
                    q = np.clip(p, -(h - r), h - r)
                    d = p - q
                    VV.append(q + d / max(1e-9, np.linalg.norm(d)) * r)
            M = len(tw)
            F += [(o + i * M + j, o + (i + 1) * M + j, o + (i + 1) * M + j + 1, o + i * M + j + 1)[::sg] for i in range(len(tu) - 1) for j in range(M - 1)]
    VV = lump(A(VV) + A(c) * 0, min(0.010, h.min() * 0.16), 5, float(np.sum(A(c)) * 1.3)) if max(size) < 6 else A(VV)
    o = mesh("box", VV, F, m)
    o.location, o.rotation_euler = c, rot
    return o


def tube(pts, r, m, n=12):
    return mesh("tube", *merge([capsule(a, b, r, r, n, 3) for a, b in zip(pts, pts[1:])]), m)


def rope(a, b, r, m, turns_per_m=9):
    """Three strands twisted round each other."""
    a, b = A(a, float), A(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    x = np.cross(d, (0, 1, 0))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    n, k = int(L * 90), 8
    VV, F = [], []
    for s in range(3):
        o = len(VV)
        for i in range(n + 1):
            t = i / n
            q = t * L * turns_per_m * math.tau + s * math.tau / 3
            c = a + d * L * t + (x * math.cos(q) + y * math.sin(q)) * r * 0.52
            VV += [c + (x * math.cos(w) + y * math.sin(w)) * r * 0.56 for w in np.arange(k) * math.tau / k]
        F += [(o + i * k + j, o + i * k + (j + 1) % k, o + (i + 1) * k + (j + 1) % k, o + (i + 1) * k + j) for i in range(n) for j in range(k)]
    return mesh("rope", A(VV), F, m)


OAK, PINE, DARK = (0.36, 0.150, 0.045), (0.52, 0.27, 0.085), (0.15, 0.055, 0.022)
X0 = 0.98  # half the distance between the inner faces of the uprights


class Upright:
    """A guide post; saw teeth stand out of its inner side by `set(heights)`, one height for each tooth (0 to 1)."""
    P, H = 0.155, 0.075

    def __init__(self, x, z0, z1, m, on=1.0):
        self.x, self.z0, self.z1, self.s = x, z0, z1, -1 if x > 0 else 1
        self.n = int((z1 - z0) / self.P)
        VV = self._v(np.ones(self.n))
        k = len(VV) // 2
        F = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        self.o = mesh("upright", VV, F, m)
        self.o.data.polygons.foreach_set("use_smooth", [False] * len(self.o.data.polygons))
        b = self.o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = 0.016, 4, "ANGLE"
        if on < 1:
            self.set(np.full(self.n, on))

    def _v(self, q):
        p, h, z0, w = self.P, self.H, self.z0, 0.17
        prof = [(-w, z0)]
        for i in range(self.n):  # flat on top of each tooth, sloping below: a catch coming down is held
            a = max(0.02, q[i])
            prof += [(0.0, z0 + i * p), (h * a, z0 + (i + 1) * p - 0.022), (h * a, z0 + (i + 1) * p - 0.004)]
        prof += [(0.0, self.z1), (-w, self.z1)]
        return [(self.x + self.s * a, y, z) for y in (-0.10, 0.10) for a, z in prof]

    def set(self, q):
        co(self.o, self._v(q))


def upright(x, z0, z1, m):
    return Upright(x, z0, z1, m).o


def co(o, P):
    o.data.vertices.foreach_set("co", np.ascontiguousarray(P, np.float32).ravel())
    o.data.update()


class Rope:
    """A laid rope of three strands that can part: strand by strand, then altogether."""

    def __init__(self, r, m, L=6.0, n=300, turns=6):
        self.r, self.L, self.n, self.turns, self.k = r, L, n, turns, 8
        self.o = [mesh("rope", *self._mesh(h), m) for h in (0, 1)]

    def _half(self, path, L, pops, end, seed):
        """path(s) for s metres from the end that holds; the last 0.3 m can fray."""
        S_ = np.linspace(0, L, self.n + 1)
        C = A([path(s) for s in S_])
        d = np.gradient(C, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        x = np.cross(d, (0, 1.0, 0.001))
        x /= np.linalg.norm(x, axis=1)[:, None]
        y = np.cross(d, x)
        out = []
        for j in range(3):
            q = S_ * self.turns * math.tau * (1 if not end else -1) + j * math.tau / 3
            u = np.clip((S_ - (L - 7 * self.r)) / (7 * self.r), 0, 1)
            flare = self.r * (0.52 + pops[j] * (1.9 + 0.5 * math.sin(seed + j)) * u ** 2)
            c = C + (x * np.cos(q)[:, None] + y * np.sin(q)[:, None]) * flare[:, None] - d * (pops[j] * self.r * 2.2 * u ** 2)[:, None]
            w = self.r * 0.56 * (1 - 0.55 * pops[j] * u ** 3)
            for a in np.arange(self.k) * math.tau / self.k:
                out.append(c + (x * math.cos(a) + y * math.sin(a)) * w[:, None])
        V_ = np.stack(out, 0).reshape(3, self.k, self.n + 1, 3).transpose(0, 2, 1, 3).reshape(-1, 3)
        return V_

    def _mesh(self, h):
        V_ = self._half(lambda s: (0, 0, s), self.L / 2, (0, 0, 0), h, 0)
        k, n, F = self.k, self.n, []
        for s in range(3):
            o = s * (n + 1) * k
            F += [(o + i * k + j, o + i * k + (j + 1) % k, o + (i + 1) * k + (j + 1) % k, o + (i + 1) * k + j) for i in range(n) for j in range(k)]
        return V_, F

    def set(self, low, high, at, pops=(0, 0, 0), up=0.0, low_path=None, low_len=None):
        """Held at `low` (moving) and `high`; parts at height `at`; `up` = how far the upper end has sprung back."""
        low, high = A(low, float), A(high, float)
        ll = at - low[2] if low_len is None else low_len
        lp = low_path or (lambda s: low + (0, 0, s))
        co(self.o[0], self._half(lp, max(0.02, ll), pops, 0, 1))
        lu = max(0.05, high[2] - at - up)
        co(self.o[1], self._half(lambda s: high - (0, 0, s), lu, pops, 1, 4))


class Car:
    """The platform with its frame, moved by `place`. Its spring and catches are bent by `q`: 0 held back, 1 let go."""
    TIE = 1.78 + 0.36

    def __init__(self, mech=True, plain=False):
        before = set(bpy.data.objects)
        oak, dark = wood("oak", OAK), wood("dark", DARK)
        iron, self.steel = clay("iron", (0.045, 0.048, 0.055), 0.42, 0.25), clay("steel", (0.30, 0.31, 0.33), 0.32, 0.15)
        for i in range(9):
            box((0, -0.80 + 0.2 * i, -0.03), (1.72, 0.19, 0.06), wood(f"plank{i}", tuple(c * (0.85 + 0.12 * (i * 7 % 4)) for c in OAK)), 0.012)
        for y in (-0.83, 0.83):
            box((0, y, -0.115), (1.76, 0.10, 0.12), dark)
        for x in (-0.80, 0.80):
            box((x, 0, -0.115), (0.12, 1.6, 0.12), dark)
            box((x, 0, 0.89), (0.12, 0.15, 1.76), oak, 0.025)
            tube([(x * 0.93, 0, 1.42), (x * 0.60, 0, 1.76)], 0.035, dark)
            for q in (0.12, 1.62):
                mesh("bolt", *egg((x, -0.085, q), (0.030, 0.022, 0.030)), iron)
        box((0, 0, 1.78), (1.84, 0.17, 0.15), oak, 0.025)
        self.hemp = clay("hemp", (0.62, 0.42, 0.19), 0.9, 0.7)
        self.knot = mesh("knot", *merge([egg((0, 0, 0), (0.062, 0.062, 0.05)), egg((0.02, -0.02, 0.06), (0.050, 0.050, 0.035))]), self.hemp)
        self.knot.location = (0, 0, 2.13 if mech else 1.88)
        self.leaf = self.link = self.post = None
        if mech:
            self.post = box((0, 0, 1.95), (0.13, 0.14, 0.24), iron)
            self.leaf = [mesh("leaf", *self._leaf(k, 0), self.steel) for k in range(3)]
            self.link = [mesh("link", *self._link(s, 0), clay("catch", (0.50, 0.020, 0.018), 0.42, 0.2)) for s in (-1, 1)]
            for s in (-1, 1):
                mesh("pivot", *egg((s * 0.76, -0.045, 1.92), (0.034, 0.026, 0.034)), self.steel)
                box((s * 0.76, 0.055, 1.89), (0.075, 0.035, 0.12), iron)
        self.root = bpy.data.objects.new("car", None)
        S.collection.objects.link(self.root)
        self.parts = [o for o in bpy.data.objects if o not in before and o is not self.root]
        for o in self.parts:
            o.parent = self.root

    @staticmethod
    def _leaf(k, q):
        w = (0.62, 0.44, 0.27)[k] * (1 + 0.035 * q)
        sag = 0.15 - 0.115 * q
        pts = [(w * t, 0, 1.78 + 0.30 - sag * (w * t / 0.62) ** 2 - 0.026 * k) for t in np.linspace(-1, 1, 15)]
        return merge([capsule(a, b, 0.028, 0.028, 12, 3, flat=0.55) for a, b in zip(pts, pts[1:])])

    @staticmethod
    def _link(s, q):
        """A bent lever on a pivot: the spring's end lifts its inner arm, so its outer arm drops into the teeth."""
        e = A([0.62 * (1 + 0.035 * q), 0, 1.78 + 0.30 - (0.15 - 0.115 * q)])
        th = 1.02 - 0.89 * q
        c = A([0.76, 0, 1.92])
        p = [e * (s, 1, 1), c * (s, 1, 1), (c + 0.20 * A([math.cos(th), 0, math.sin(th)])) * (s, 1, 1)]
        return merge([capsule(p[0], p[1], 0.028, 0.032, 12, 5), capsule(p[1], p[2], 0.040, 0.030, 12, 5)])

    def spring(self, q, dz=0.0):
        for k, o in enumerate(self.leaf):
            co(o, self._leaf(k, q)[0])
            o.location.z = dz
        for s, o in zip((-1, 1), self.link):
            co(o, self._link(s, q)[0])

    def place(self, z, x=0.0, y=0.0, tilt=0.0):
        self.root.location, self.root.rotation_euler = (x, y, z), (0, tilt, 0)


def rails(top=9.5, teeth=1.0, base=True):
    pine, dark = wood("pine", PINE, 2), wood("dark2", DARK)
    out = []
    for x in (-X0, X0):
        out.append(Upright(x, 0.05, top, pine, teeth))
        if base:
            box((x * 1.09, 0, 0.09), (0.62, 0.75, 0.20), dark)
    return out


def crate(c, size, m, rot=0.0):
    x, y, z = size
    box((*c[:2], c[2] + z / 2), (x * 0.94, y * 0.94, z * 0.96), m, 0.01, (0, 0, rot))
    R = lambda a, b: (c[0] + a * math.cos(rot) - b * math.sin(rot), c[1] + a * math.sin(rot) + b * math.cos(rot))  # noqa: E731
    d = wood("slat", tuple(v * 1.0 for v in PINE))
    for h in (0.05, z - 0.05):
        for sy in (-1, 1):
            box((*R(0, sy * y / 2), c[2] + h), (x, 0.03, 0.08), d, 0.01, (0, 0, rot))
        for sx in (-1, 1):
            box((*R(sx * x / 2, 0), c[2] + h), (0.03, y, 0.08), d, 0.01, (0, 0, rot))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((*R(sx * x / 2, sy * y / 2), c[2] + z / 2), (0.07, 0.07, z), d, 0.012, (0, 0, rot))


def hall():
    """An iron and glass hall by gaslight: slender columns, a gallery, round ribs and night behind the panes."""
    iron = clay("hall", (0.030, 0.085, 0.115), 0.5, 0.2, far=True)
    gold = clay("gilt", (0.55, 0.30, 0.07), 0.45, 0.2, far=True)
    red = clay("bunting", (0.42, 0.018, 0.030), 0.85, 0.4, far=True)
    floor = wood("floor", (0.17, 0.085, 0.045), 1, 0.7)
    box((0, 6, -0.05), (40, 40, 0.1), floor)
    W, Hc = 4.3, 6.2
    warm = glow((1.0, 0.55, 0.17), 16)
    for y in np.arange(3.2, 24, 3.4):
        for s in (-1, 1):
            tube([(s * W, y, 0), (s * W, y, Hc)], 0.12, iron, 16)
            mesh("cap", *merge([egg((s * W, y, Hc), (0.24, 0.24, 0.14)), egg((s * W, y, 3.05), (0.20, 0.20, 0.09)), egg((s * W, y, 0.1), (0.24, 0.24, 0.16))]), gold)
            tube([(s * (W - 0.12), y, 4.35), (s * (W - 0.55), y, 4.45)], 0.028, gold)
            mesh("globe", *egg((s * (W - 0.62), y, 4.62), (0.13, 0.13, 0.15)), warm)
        arc = [(W * math.cos(a), y, Hc + W * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
        tube(arc, 0.10, iron)
        tube([(x * 0.90, yy, Hc + (z - Hc) * 0.90) for x, yy, z in arc], 0.035, gold, 8)
    for a in np.linspace(0, math.pi, 13):
        tube([(W * math.cos(a), 1.0, Hc + W * math.sin(a)), (W * math.cos(a), 24, Hc + W * math.sin(a))], 0.045, iron, 8)
    for s in (-1, 1):  # galleries with railings and swags
        box((s * (W + 1.3), 12, 3.05), (2.6, 24, 0.22), iron, 0.04)
        tube([(s * W, 0, 4.0), (s * W, 24, 4.0)], 0.045, gold, 8)
        for y in np.arange(0.2, 20, 0.36):
            tube([(s * W, y, 3.15), (s * W, y, 4.0)], 0.018, iron, 6)
        for y in np.arange(3.2, 20, 3.4):
            t = np.linspace(0, 1, 13)
            VV, F = [], []
            for i, u in enumerate(t):
                g = 4 * u * (1 - u)
                VV += [(s * (W - 0.07 - 0.05 * math.sin(k * 1.6) * g), y + 3.4 * u, 3.98 - g * (0.30 + 0.34 * k / 5) - 0.10 * k / 5) for k in range(6)]
            F = [(i * 6 + k, i * 6 + k + 1, (i + 1) * 6 + k + 1, (i + 1) * 6 + k) for i in range(12) for k in range(5)]
            mesh("swag", VV, F, red)
    # the glazed end wall: night outside, panes between ribs
    ye = 23.5
    nt = glow((0.018, 0.075, 0.17), 1.5)
    box((0, ye + 0.3, 6), (30, 0.05, 20), nt, 0.001)
    for a in np.linspace(0, math.pi, 17):
        tube([(0, ye, Hc), (W * math.cos(a), ye, Hc + W * math.sin(a))], 0.05, iron, 6)
    for r in (0.35, 0.68):
        tube([(W * r * math.cos(a), ye, Hc + W * r * math.sin(a)) for a in np.linspace(0, math.pi, 25)], 0.05, iron, 6)
    for x in np.linspace(-W, W, 10):
        tube([(x, ye, 0), (x, ye, Hc)], 0.05, iron, 6)
    for z in (1.6, 3.1, 4.6, 6.2):
        tube([(-W, ye, z), (W, ye, z)], 0.06, iron, 6)
    # glass over the vault
    VV = [(1.03 * W * math.cos(a), y, Hc + 1.03 * W * math.sin(a)) for y in (1.0, 24) for a in np.linspace(0, math.pi, 25)]
    mesh("glass", VV, [(i, i + 1, 26 + i, 25 + i) for i in range(24)], glow((0.014, 0.055, 0.13), 1.0))
    for s in (-1, 1):
        box((s * 7.0, 12, 5), (0.05, 26, 11), glow((0.012, 0.045, 0.10), 0.8), 0.001)


COATS = [(0.030, 0.042, 0.095), (0.075, 0.045, 0.028), (0.035, 0.075, 0.062), (0.060, 0.060, 0.070), (0.115, 0.045, 0.040), (0.10, 0.085, 0.055)]
VESTS = [(0.55, 0.36, 0.10), (0.34, 0.33, 0.30), (0.10, 0.20, 0.22), (0.42, 0.10, 0.05)]
GOWNS = [(0.055, 0.17, 0.24), (0.30, 0.105, 0.045), (0.16, 0.20, 0.085), (0.24, 0.085, 0.16), (0.42, 0.30, 0.16), (0.10, 0.09, 0.20)]
STRAW = [(0.55, 0.36, 0.14), (0.60, 0.52, 0.40), (0.22, 0.10, 0.05), (0.40, 0.14, 0.12)]


def crowd(look, spots):
    """spots: (x, y, 'm' or 'f'); everyone turns to `look` and reacts in their own way."""
    R = Random(11)
    out = []
    for i, (x, y, k) in enumerate(spots):
        skin = ("fair", "fair", "brown", "tan", "fair", "dark", "fair")[i % 7]
        dark = skin in ("brown", "dark")
        hc = (0.03, 0.02, 0.015) if dark else R.choice([(0.05, 0.028, 0.015), (0.20, 0.09, 0.03), (0.32, 0.17, 0.06), (0.20, 0.19, 0.18), (0.12, 0.045, 0.02)])
        if k == "m":
            hat = "top" if R.random() < 0.72 else None
            p = Puppet(i + 20, "m", skin, "crop" if dark else R.choice(["part", "quiff", "curls"]), hc, COATS[i % 6], VESTS[i % 4], R.choice([(0.09, 0.085, 0.09), (0.16, 0.12, 0.08), (0.05, 0.05, 0.06)]), hat, R.choice([(0.018, 0.018, 0.022), (0.05, 0.030, 0.020), (0.10, 0.10, 0.11)]), beard=R.random() < 0.35, size=R.uniform(0.96, 1.06))
        else:
            hat = "bonnet" if R.random() < 0.75 else None
            p = Puppet(i + 20, "f", skin, "bun", hc, GOWNS[i % 6], hat=hat, hatc=STRAW[i % 4], shawl=R.choice([(0.40, 0.03, 0.04), (0.45, 0.38, 0.26), (0.05, 0.10, 0.14)]) if R.random() < 0.65 else None, size=R.uniform(0.90, 0.99))
        dx, dy = look[0] - x, look[1] - y
        yaw = math.atan2(dx, -dy)
        pitch = min(0.62, 0.75 * math.atan2(look[2] - 1.5, math.hypot(dx, dy)))
        out.append(dict(p=p, at=A([x, y, 0.0]), yaw=yaw, pitch=pitch, act=R.choice(["point", "gasp", "clutch", "rest", "gasp", "clutch"]), s=R.choice([-1, 1]), when=R.uniform(0.5, 1.9), seed=i + R.random(),
                        face=R.choice([dict(awe=0.9), dict(awe=0.5, smile=0.3), dict(fear=0.45, awe=0.3), dict(awe=0.7, plead=0.4), dict(smile=0.6, awe=0.2)])))
    return out


def react(c, t):
    """One onlooker: shifts weight, breathes, raises a hand when the knife goes up."""
    p, sd, s, w = c["p"], c["seed"], c["s"], c["when"]
    a, b = ("L", "R") if s > 0 else ("R", "L")
    k = p.size
    shift = (0.030 * wob(t, sd, 0.8), 0.020 * wob(t, sd + 5, 0.7), -0.012 + 0.010 * wob(t, sd + 2, 0.9))
    at, feet = planted(c["at"], c["yaw"], k, shift, stance(c["at"], c["yaw"], k))
    low = {a: (0.25 * s, -0.08, 0.75), b: (-0.25 * s, -0.06, 0.74)}
    up = dict(point={a: (0.20 * s, -0.42, 1.42)}, gasp={a: (0.06 * s, -0.29, 1.17)}, clutch={a: (0.05 * s, -0.24, 1.05), b: (-0.07 * s, -0.25, 1.01)}, rest={}, cheer={a: (0.30 * s, -0.16, 1.60 + 0.07 * math.sin(9 * t + sd)), b: (-0.28 * s, -0.18, 1.52 + 0.07 * math.sin(9 * t + sd + 2))})[c["act"]]
    hands = {}
    for h in (a, b):
        g = spring(t, (w - 0.2, low[h]), (w + 0.55, up.get(h, low[h])), f=1.6)
        hands[h] = g + 0.016 * A([wob(t, sd + 7), wob(t, sd + 8), wob(t, sd + 9)])
    q = float(keys(t, (w - 0.35, 0), (w + 0.25, 1)))
    calm = dict(smile=0.35, awe=0.15)
    face = {n: calm.get(n, 0) * (1 - q) + c["face"].get(n, 0) * q for n in {*calm, *c["face"]}}
    p.pose(at, c["yaw"], (-0.04 - 0.05 * q + 0.015 * wob(t, sd, 0.8), 0.030 * wob(t, sd + 1, 0.8)), hands, {}, feet, (0.10 * wob(t, sd + 3, 0.6), c["pitch"] * (0.80 + 0.20 * q), 0.07 * wob(t, sd + 4, 0.6)), face, blink(t, sd), (0, 0.6), swing=(0.02 * wob(t - 0.2, sd), 0.025 * wob(t - 0.2, sd + 1, 0.8)))


def stroll(c, t):
    """A latecomer walking in, looking up."""
    p, k = c["p"], c["p"].size
    s = 0.80 * t + 0.1
    at, feet, toe, ph = walk(c["at"], c["yaw"], k, s)
    b = at
    f = {q: rz(-c["yaw"]) @ (v - b) / k for q, v in feet.items()}
    m = math.sin(ph)
    p.pose(b, c["yaw"], (0.05, 0.02 * m), {"L": (0.24, -0.06 + 0.17 * m, 0.77 + 0.03 * abs(m)), "R": (-0.24, -0.06 - 0.17 * m, 0.77 + 0.03 * abs(m))}, {}, f, (c["turn"], 0.36, 0.03 * m), dict(awe=0.6, smile=0.2), blink(t, 3.3), (0, 0.6), twist=-0.10 * m, toe=toe)


def platform():
    Z = 2.75
    world((0.05, 0.10, 0.18), 0.35)
    hall()
    rails()
    car = Car()
    car.place(Z)
    line = Rope(0.046, car.hemp)
    tie = (0, 0, Z + Car.TIE)
    fixed = set(bpy.data.objects)
    pine = wood("cratewood", (0.36, 0.20, 0.085))
    crate((-0.40, -0.28, Z), (0.62, 0.50, 0.46), pine)
    crate((0.42, 0.42, Z), (0.62, 0.55, 0.55), pine, 0.12)
    crate((0.50, -0.42, Z), (0.44, 0.40, 0.34), pine, -0.2)
    for o in set(bpy.data.objects) - fixed:
        o.parent, o.location = car.root, o.location - V((0, 0, Z))
    # the inventor on a crate: his hat lifted to the crowd, then a knife laid against the only rope
    him = Puppet(3, "m", "fair", "crop", (0.055, 0.028, 0.014), (0.022, 0.034, 0.075), (0.30, 0.004, 0.010), (0.085, 0.070, 0.060), beard=True, size=1.08)
    hat = [o for o, _ in him._top(clay("felt", (0.018, 0.018, 0.022), 0.6, 0.3), clay("band", (0.26, 0.004, 0.010), 0.6, 0.3))]
    for o in hat:
        o.scale = (1.36 * 1.08,) * 3
    knife = blade()
    base, k, yaw = A([-0.42, -0.27, Z + 0.46]), 1.08, 0.10
    cut = A([0, 0, tie[2] + 0.12])
    feet = stance(base, yaw, k, 0.112)

    def act(t, dz=0.0, cut_=1.0):
        """0 to 3 s: the hat goes up, the knife comes to the rope. After that: a look at the rope, a look at us, two slow strokes."""
        up = A([0, 0, dz])
        bs, ct, f0 = base + up, cut + up, {s: p + up for s, p in feet.items()}
        saw = cut_ * 0.055 * math.sin(math.tau * 0.75 * (t - 4.1)) * float(keys(t, (3.9, 0), (4.4, 1)))
        lean = keys(t, (0.2, (0, 0)), (1.0, (0.0, -0.05)), (1.5, (0, -0.04)), (2.4, (0, 0.05)))
        shift = A([0.035 * lean[1] / 0.05 + 0.006 * wob(t, 1), 0.006 * wob(t, 2), -0.012 + 0.008 * wob(t, 3, 1.2)])
        at, ft = planted(bs, yaw, k, shift, f0)
        loc = lambda p: rz(-yaw) @ (A(p) - at) / k  # noqa: E731
        g = spring(t, (1.15, bs + (0.36, -0.40, 0.98)), (1.65, bs + (0.42, -0.42, 1.45)), (2.25, ct + (-0.17, -0.12, -0.03)), f=1.9, z=0.75) + (saw, 0, 0)
        d = keys(t, (1.15, (0.55, -0.55, 0.5)), (2.2, (0.985, 0.155, 0.12)))
        wv = spring(t, (0.1, bs + (-0.36, -0.40, 1.12)), (0.85, bs + (-0.50, -0.20, 1.72)), (3.2, bs + (-0.50, -0.20, 1.72)), (3.9, bs + (-0.46, -0.28, 1.55)), f=1.5, z=0.5)
        sway = 0.05 * math.sin(math.tau * 1.1 * (t - 0.9)) * float(keys(t, (0.8, 0), (1.1, 1), (2.0, 1), (2.6, 0)))
        wv = wv + (sway, 0, 0.3 * abs(sway))
        tilt = float(keys(t, (0.1, 0.0), (0.9, -0.45))) - 2.2 * sway
        # the eyes go first, then the head
        gz = keys(t, (1.0, (0, -0.35)), (1.25, (-0.9, 0.5)), (2.5, (-0.9, 0.6)), (2.75, (0, -0.3)), (3.3, (0, -0.2)), (3.5, (-0.9, 0.5)), (4.7, (-0.9, 0.5)), (4.9, (0, 0)))
        hd = keys(t, (0.0, (-0.15, -0.05, 0.0)), (0.9, (0.10, -0.12, 0.05)), (1.2, (0.08, -0.12, 0.05)), (1.75, (0.42, 0.12, -0.04)), (2.55, (0.42, 0.12, -0.04)), (3.05, (0.02, -0.08, 0.08)), (3.4, (0.02, -0.08, 0.08)), (3.85, (0.40, 0.10, -0.05)), (4.75, (0.40, 0.10, -0.05)), (5.2, (0.0, 0.0, 0.09)))
        w = {n: float(keys(t, *v)) for n, v in dict(smile=((0, 0.45), (0.8, 1.0), (1.3, 0.8), (1.8, 0.25), (2.6, 0.25), (3.0, 0.85), (3.5, 0.8), (3.9, 0.15), (4.7, 0.15), (5.1, 0.95)), awe=((2.6, 0.0), (3.0, 0.22), (3.5, 0.1), (3.9, 0.0), (4.8, 0), (5.1, 0.30)), focus=((1.3, 0), (1.9, 0.8), (2.5, 0.8), (2.8, 0), (3.5, 0), (3.9, 0.9), (4.7, 0.9), (4.95, 0)), laugh=((0.3, 0), (0.8, 0.45), (1.2, 0.35), (1.5, 0))).items()}
        shut = max(blink(t, 1.2), math.sin(math.pi * min(1, max(0, (t - 2.62) / 0.2))) ** 2)
        him.pose(at, yaw, (0.01 * wob(t, 4), float(lean[1])), {"L": loc(g) + (-0.045, -0.02, -0.06), "R": loc(wv) + (0.03, 0, -0.07)}, {"L": (0.8, -0.3, -0.7), "R": (-0.6, 0.3, -0.8)}, ft, hd + 0.012 * A([wob(t, 6), wob(t, 7), wob(t, 8)]), w, shut, gz,
                 {"L": (loc(g), rz(-yaw) @ d), "R": (loc(wv), (0.2, 1, 0.1))}, swing=(0.0, 0.6 * float(lean[1])))
        for o in hat:
            o.rotation_euler, o.location = (0.10, tilt, 0), wv + rot("Y", tilt) @ A([-0.20, 0, -0.06])
        x = d / np.linalg.norm(d)
        n = np.cross(x, (0, 0, 1.0))
        n /= np.linalg.norm(n)
        z = np.cross(n, x)
        for o in knife:
            o.matrix_world = Matrix(np.vstack([np.column_stack([x, z, n, g]), [0, 0, 0, 1]]).tolist())
    return dict(act=act, cut=cut, car=car, line=line, him=him, hat=hat, knife=knife, base=base, yaw=yaw, k=k, feet=feet)


def blade():
    """A broad work knife along +X with the fist at the origin and its edge down."""
    L = 0.42
    prof = [(0.06, 0.030), (L * 0.80, 0.036), (L + 0.03, -0.018), (L * 0.85, -0.050), (0.06, -0.040)]
    VV = [(a, b, t) for t in (-0.009, 0.009) for a, b in prof]
    k = len(prof)
    o = mesh("blade", VV, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], clay("bright", (0.62, 0.66, 0.70), 0.38, 0.2))
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.006, 3
    return [o, mesh("handle", *merge([capsule((-0.09, 0, 0), (0.07, 0, 0), 0.026, 0.028)]), clay("handle", (0.10, 0.035, 0.018), 0.6, 0.3))]
