"""Whole clay puppets that need no scanned body: coats, trousers and gowns are rolled from primitives, fused into one skin and bent by joints."""
import functools
import math
from random import Random

import bpy
import numpy as np
from mathutils import Vector, noise

from head import BIG, DENT, RF, RU, RX, SIZE, Head, clay, orb

A = np.array
K = SIZE * BIG  # head units to metres
REST = dict(hip=A([0, 0, 0.74]), chest=A([0, 0, 1.02]), neck=A([0, 0, 1.27]))
for s_, x_ in (("L", 1), ("R", -1)):  # she or he faces -Y, so the left hand is at +X
    sh = A([0.165 * x_, 0, 1.185])
    el = sh + A([0.7071 * x_, 0, -0.7071]) * 0.25
    REST |= {"sh" + s_: sh, "el" + s_: el, "wr" + s_: el + A([0.7071 * x_, 0, -0.7071]) * 0.24,
             "th" + s_: A([0.092 * x_, 0, 0.72]), "kn" + s_: A([0.098 * x_, 0, 0.40]), "an" + s_: A([0.100 * x_, 0, 0.075])}


def unit(v):
    return v / max(1e-9, np.linalg.norm(v))


def capsule(a, b, ra, rb, n=20, k=8, flat=1.0, ref=None):
    a, b = A(a, float), A(b, float)
    d = unit(b - a)
    x = unit(np.cross(d, ref if ref is not None else (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)))
    y = np.cross(d, x)
    rows = [(a, ra, -math.cos(t) * ra, math.sin(t)) for t in np.linspace(0, math.pi / 2, k)] + [(b, rb, math.sin(t) * rb, math.cos(t)) for t in np.linspace(0, math.pi / 2, k)]
    V = [c + d * u + (x * math.cos(q) + y * math.sin(q) * flat) * r * w for c, r, u, w in rows for q in np.arange(n) * math.tau / n]
    m = len(rows)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return A(V), F


def egg(c, r):
    o, f = orb(28, 18)
    return o * r + A(c, float), f


def merge(parts):
    V, F, n = [], [], 0
    for v, f in parts:
        V.append(v)
        F += [tuple(i + n for i in q) for q in f]
        n += len(v)
    return np.vstack(V), F


def lump(V, amp=0.006, scale=7.0, seed=0):
    """Push a surface about the way fingers do."""
    V = A(V, float)
    # noise.noise at three fixed offsets, one per axis: noise_vector gave different numbers in every Blender run
    off = [Vector((seed * 3.7 + 11.3 * k, 23.9 * k, 37.1 * k)) for k in range(3)]
    return V + amp * A([[noise.noise(Vector(v) * scale + o) for o in off] for v in V])


def rest(me, V):
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.ascontiguousarray(A(V), np.float32).ravel())


def mesh(name, V, F, mats, idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [f for f in F if len(set(f)) == len(f)])
    for m in mats if isinstance(mats, (list, tuple)) else [mats]:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if idx is not None:
        me.polygons.foreach_set("material_index", idx)
    rest(me, V)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def fuse(parts, voxel=0.011, smooth=9):
    """One soft skin round overlapping primitives."""
    V, F = merge(parts)
    o = mesh("tmp", V, F, [])
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    P = np.empty(len(e.vertices) * 3)
    e.vertices.foreach_get("co", P)
    out = P.reshape(-1, 3).copy(), [tuple(p.vertices) for p in e.polygons]
    bpy.data.objects.remove(o)
    return out


def sleeves(r=0.062, cuff=0.064):
    out = []
    for s in "LR":
        sh, el, wr = REST["sh" + s], REST["el" + s], REST["wr" + s]
        out += [capsule(sh, el, r * 1.18, r), capsule(el, wr, r, cuff * 0.88), capsule(wr - (wr - el) * 0.18, wr - (wr - el) * 0.02, cuff, cuff * 1.02)]
    return out


def skirt(z0, z1, r0, r1, gap=0.0, fold=0.02, n=96, m=16, thick=0.022):
    """Bell of cloth; `gap` radians left open in front."""
    ang = np.linspace(-math.pi / 2 + gap / 2, 1.5 * math.pi - gap / 2, n)
    out = []
    for off in (0.0, -thick):
        for i in range(m):
            u = i / (m - 1)
            r = r0 + (r1 - r0) * u ** 0.75 + off + fold * u * np.sin(ang * 11)
            out.append(np.stack([np.cos(ang) * r, np.sin(ang) * r * 0.84, np.full(n, z0 + (z1 - z0) * u)], 1))
    V = np.vstack(out)
    F, q = [], n * m
    for i in range(m - 1):
        for j in range(n - 1):
            a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            F += [(a, b, c, d), (q + a, q + d, q + c, q + b)]
    for j in range(n - 1):
        F += [(j, q + j, q + j + 1, j + 1), ((m - 1) * n + j, (m - 1) * n + j + 1, q + (m - 1) * n + j + 1, q + (m - 1) * n + j)]
    for i in range(m - 1):
        for j in (0, n - 1):
            F.append((i * n + j, (i + 1) * n + j, q + (i + 1) * n + j, q + i * n + j))
    return V, F


_G, SPLIT, SEW = {}, {}, {}  # finished garments; how far inside the coat opening each vertex is; where the skirt begins


def garment(kind):
    """(vertices, faces, material index per face) in the rest pose, built once."""
    if kind in _G:
        return _G[kind]
    if kind == "trousers":
        P = [egg((0, 0, 0.76), (0.165, 0.125, 0.11))]
        for s in "LR":
            P += [capsule(REST["th" + s], REST["kn" + s], 0.088, 0.072), capsule(REST["kn" + s], REST["an" + s] + A([0, 0, 0.02]), 0.072, 0.078)]
        V, F = fuse(P)
        idx = [0] * len(F)
    elif kind == "coat":
        P = [egg((0, 0, 1.07), (0.200, 0.145, 0.185)), egg((0, -0.012, 0.90), (0.180, 0.145, 0.16)), capsule((-0.12, 0, 1.19), (0.12, 0, 1.19), 0.075, 0.075), capsule((0, 0, 1.18), (0, 0, 1.27), 0.095, 0.080)] + sleeves()
        for x in (-1, 1):  # lapels
            P += [capsule((0.088 * x, -0.055, 1.270), (0.105 * x, -0.128, 1.13), 0.024, 0.030), capsule((0.105 * x, -0.128, 1.13), (0.040 * x, -0.160, 0.87), 0.030, 0.018)]
        P.append(capsule((-0.085, 0.045, 1.285), (0.085, 0.045, 1.285), 0.028, 0.028))
        V, F = fuse(P)
        n = len(V)
        W, G = skirt(0.90, 0.50, 0.170, 0.255, gap=0.95)
        w = np.interp(V[:, 2], [0.80, 0.86, 1.13, 1.28], [0.022, 0.030, 0.092, 0.075])
        open_ = np.where((V[:, 1] < -0.03) & (V[:, 2] > 0.80), w - np.abs(V[:, 0]), -0.1)  # above zero: the waistcoat shows
        SPLIT[kind] = np.concatenate([open_, np.full(len(W), -0.1)])
        SEW[kind] = n
        idx = [0] * (len(F) + len(G))
        V, F = np.vstack([V, W]), F + [tuple(i + n for i in f) for f in G]
    elif kind == "shirt":  # a working shirt tucked into the trousers: the coat's body and sleeves without tails or lapels
        P = [egg((0, 0, 1.07), (0.190, 0.140, 0.180)), egg((0, -0.010, 0.90), (0.172, 0.138, 0.15)), capsule((-0.12, 0, 1.19), (0.12, 0, 1.19), 0.072, 0.072), capsule((0, 0, 1.18), (0, 0, 1.27), 0.090, 0.076)] + sleeves()
        V, F = fuse(P)
        idx = [0] * len(F)
    elif kind == "poncho":  # a wool cape from the neck to the thigh, worn over the shirt
        V, F = skirt(1.275, 0.90, 0.090, 0.36, gap=0.0, fold=0.014, thick=0.022)
        idx = [0] * len(F)
    elif kind == "gown":
        P = [egg((0, 0, 1.08), (0.165, 0.130, 0.17)), egg((0, 0, 0.93), (0.130, 0.110, 0.13)), capsule((-0.10, 0, 1.18), (0.10, 0, 1.18), 0.066, 0.066), capsule((0, 0, 1.18), (0, 0, 1.26), 0.075, 0.06)] + sleeves(0.066, 0.052)
        V, F = fuse(P)
        n = len(V)
        W, G = skirt(0.94, 0.03, 0.125, 0.43, fold=0.022)
        SEW[kind] = n
        V, F = np.vstack([V, W]), F + [tuple(i + n for i in f) for f in G]
        idx = [0] * len(F)
    elif kind == "shawl":
        V, F = skirt(1.265, 0.90, 0.085, 0.275, gap=0.25, fold=0.010, thick=0.018)
        idx = [0] * len(F)
    V = lump(V, 0.009, 6) if kind not in ("shawl", "poncho") else lump(V, 0.006, 6)
    _G[kind] = V, F, idx
    return _G[kind]


def turn_to(a, b):
    q = Vector(a).rotation_difference(Vector(b))
    return A(q.to_matrix())


def rot(ax, t):
    from mathutils import Matrix
    return A(Matrix.Rotation(t, 3, ax))


def bend(root, tip, la, lb, pole, soft=False):
    """Elbow or knee between two points; the tip is pulled in when it is out of reach."""
    d = tip - root
    L, R = np.linalg.norm(d), la + lb
    if soft and L > 0.90 * R:  # an arm slows down before it is straight instead of snapping taut
        L = R * (0.90 + 0.095 * (1 - math.exp(-(L / R - 0.90) / 0.095)))
    L = min(L, R * 0.997)
    u = unit(d)
    a = (la * la - lb * lb + L * L) / (2 * L)
    p = A(pole, float)
    p = unit(p - u * (p @ u))
    return root + u * a + p * math.sqrt(max(0, la * la - a * a)), root + u * L


def two_tone(m, col):
    """The coat's clay, with the waistcoat's colour where the coat is open."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    was = b.inputs["Base Color"].links[0].from_socket
    at, mr, mx = (nt.nodes.new("ShaderNode" + k) for k in ("Attribute", "MapRange", "MixRGB"))
    at.attribute_name = "open"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.001, 0.001
    mx.inputs[2].default_value = (*col, 1)
    nt.links.new(was, mx.inputs[1])
    nt.links.new(at.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    return m


SKIN = {"fair": (0.66, 0.36, 0.25), "tan": (0.50, 0.26, 0.16), "light": (0.38, 0.20, 0.115), "brown": (0.24, 0.105, 0.055), "dark": (0.13, 0.055, 0.030)}


class Puppet:
    def __init__(self, seed=0, sex="m", skin="fair", hair="part", hairc=(0.05, 0.028, 0.015), coat=(0.03, 0.035, 0.07), vest=(0.45, 0.02, 0.03), legs=(0.09, 0.085, 0.09),
                 hat=None, hatc=(0.02, 0.02, 0.024), shawl=None, beard=False, old=False, size=1.0, shirt=False, poncho=None):
        # shirt: a man in a tucked working shirt (coat colour), no frock coat, no cravat. poncho: a wool poncho of that colour over it.
        modern, woman, sex = sex in ("now", "lab"), sex == "now", "m" if sex in ("now", "lab") else sex  # "now": a woman, "lab": a man, both in trousers and an open coat, no cravat
        self.o, self.size, self.sex, self.hat, self.beard = [], size, sex, hat, beard
        c = SKIN[skin]
        k = 0.45 if c[0] > 0.35 else 0.12
        self.skin = clay("clayskin", c, dent=DENT["skin"])
        cheek = tuple(a * (1 - k) + k * b for a, b in zip(c, (0.80, 0.10, 0.09)))
        hm = clay("clayhair", hairc, 0.7, 0.6)
        self.H = Head(hair, hat, old, sex == "f" or woman, seed)
        face = [self.skin, hm, clay("bead", (0.004, 0.004, 0.005), 0.08, 0.0), clay("mouth", (0.20, 0.016, 0.018), 0.5, 0.0), clay("cheek", cheek, 0.7, 0.2), clay("clayteeth", (0.80, 0.76, 0.66), 0.5, 0.0)]
        self.H.fix = lump(self.H.fix, 0.0035, 14, seed)
        P = self.H.at({}, 0)
        keep = [(f, m) for f, m in zip(self.H.F, self.H.M) if len(set(f)) == len(f)]
        self.head = mesh("head", P, [f for f, _ in keep], face, [m for _, m in keep])
        b = np.zeros(len(P), np.float32)
        b[:len(self.H.blush)] = self.H.blush  # fix comes first in the head's vertices
        self.head.data.attributes.new("blush", "FLOAT", "POINT").data.foreach_set("value", b)
        self.extra = []  # fixed to the head, in head units
        if beard:
            self.extra.append((mesh("beard", *self._beard(), hm), None))
        if hat == "top":
            self.extra += self._top(clay("felt", hatc, 0.55, 0.15), clay("band", (0.10, 0.012, 0.016), 0.5, 0.1))
        elif hat == "bonnet":
            self.extra += self._bonnet(clay("straw", hatc, 0.8, 0.5))
        for o, _ in self.extra:
            o["V"] = 0
        self.parts = []
        cm = clay("cloth", coat, 0.8, DENT["coat"])
        top = ("shirt", [cm]) if shirt else ("coat", [two_tone(cm, vest)])
        for kind, mats in ((("trousers", [clay("cloth2", legs, 0.8, DENT["trousers"])]), top) if sex == "m" else (("gown", [cm]),)) + ((("shawl", [clay("wool", shawl, 0.9, 0.7)]),) if shawl else ()) + ((("poncho", [clay("poncho", poncho, 0.95, 0.6)]),) if poncho else ()):
            V, F, idx = garment(kind)
            o = mesh(kind, V, F, mats, idx)
            if kind in SPLIT:
                o.data.attributes.new("open", "FLOAT", "POINT").data.foreach_set("value", SPLIT[kind].astype(np.float32))
            self.parts.append((o, V, self._weights(kind, V)))
        self.hands = {}
        self.shoes = {}
        for s in "LR":
            self.hands[s] = mesh("hand", *merge([egg((0, 0, 0), (0.05, 0.06, 0.04))]), self.skin)
            if sex == "m":
                v = merge([egg((0, -0.045, 0.040), (0.062, 0.112, 0.050)), egg((0, 0.035, 0.050), (0.052, 0.060, 0.062))])
                v[0][:, 2] = np.maximum(v[0][:, 2], 0.0)
                self.shoes[s] = mesh("shoe", *v, clay("shoe", (0.022, 0.015, 0.012), 0.35, 0.15))
        if sex == "m" and not modern and not shirt:  # white shirt front and a cravat
            self.collar = mesh("collar", *merge([egg((0, -0.040, 1.268), (0.088, 0.070, 0.036)), egg((0.038, -0.118, 1.238), (0.040, 0.020, 0.024)), egg((-0.038, -0.118, 1.238), (0.040, 0.020, 0.024)), egg((0, -0.126, 1.238), (0.017, 0.018, 0.019))]), clay("linen", (0.72, 0.69, 0.62), 0.8, 0.3))
            self.parts.append((self.collar, A([v.co[:] for v in self.collar.data.vertices]), None))
            B = [egg((0, -0.158 - 0.004 * i, 1.10 - 0.062 * i), (0.011, 0.008, 0.011)) for i in range(4)]
            b = mesh("button", *merge(B), clay("brass", (0.70, 0.42, 0.10), 0.35, 0.0))
            self.parts.append((b, A([v.co[:] for v in b.data.vertices]), None))

    def _weights(self, kind, V):
        if kind in ("shawl", "poncho"):
            return None
        R = REST
        seg = {"hip": (R["hip"], A([0, 0, 0.90]), 0.15), "chest": (A([0, 0, 1.00]), A([0, 0, 1.25]), 0.13)}
        for s in "LR":
            seg |= {"ua" + s: (R["sh" + s], R["el" + s], 0.06), "fa" + s: (R["el" + s], R["wr" + s] * 1.5 - R["el" + s] * 0.5, 0.06), "th" + s: (R["th" + s], R["kn" + s], 0.08), "sn" + s: (R["kn" + s], R["an" + s], 0.07)}
        use = ["hip", "thL", "thR", "snL", "snR"] if kind == "trousers" else ["hip", "chest", "uaL", "uaR", "faL", "faR"]
        D = []
        for b in use:
            a, c, r = seg[b]
            u = np.clip(((V - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1)
            D.append(np.linalg.norm(V - a - u[:, None] * (c - a), axis=1) - r)
        W = np.exp(-A(D) / 0.022)
        if kind in SEW:  # the skirts hang from the waist
            W[:, SEW[kind]:] = 0
            W[0, SEW[kind]:] = 1
        return use, W / W.sum(0)

    def _beard(self):
        """A chin curtain: rolled clay from ear to ear under the jaw, the lip shaven."""
        h, f = orb(72, 30)
        a, up = np.arctan2(h[:, 0], h[:, 1]), h[:, 2]
        front = np.clip(np.cos(a), 0, 1)
        edge = -0.10 - 0.62 * np.clip(front, 0, 1) ** 2.2
        t = np.clip((edge - up) / 0.10, 0, 1) * np.clip((np.cos(a) + 0.12) / 0.15, 0, 1)
        thick = 0.024 * np.sqrt(t) * (0.25 + 1.05 * front) - 0.012 * (1 - t) + 0.0035 * np.sin(a * 21 + 3 * up) * t
        q = h * (RX, RF, RU) + h * thick[:, None]
        q[:, 0] *= 1 + 0.10 * np.clip(-q[:, 2] / RU, -0.6, 1)
        return q * SIZE, f

    def _top(self, felt, band):
        def lathe(prof, n=48):
            V = A([(math.cos(q) * r, math.sin(q) * r * 1.04, z) for r, z in prof for q in np.arange(n) * math.tau / n])
            return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
        z = 0.045
        V, F = lathe([(0.100, z), (0.165, z + 0.006), (0.172, z + 0.013), (0.165, z + 0.018), (0.112, z + 0.015), (0.106, z + 0.03), (0.103, z + 0.10), (0.110, z + 0.165), (0.104, z + 0.176), (0.06, z + 0.180), (0.0005, z + 0.180)])
        r = np.hypot(V[:, 0], V[:, 1])
        V[:, 2] += np.where(r > 0.12, 0.018 * (V[:, 0] / 0.17) ** 2 / 1.0, 0)
        B, G = lathe([(0.108, z + 0.018), (0.113, z + 0.022), (0.111, z + 0.046), (0.104, z + 0.050)])
        return [(mesh("tophat", V * SIZE, F, felt), None), (mesh("hatband", B * SIZE, G, band), None)]

    def _bonnet(self, straw):
        h, f = orb(64, 32)
        # a cap over the back of the head, opening into a flared rim round the face
        ax = unit(A([0, 0.86, 0.38]))
        c = h @ ax
        t = np.clip((c + 0.05) / 0.5, 0, 1)
        q = h * (RX * 1.17, RF * 1.20, RU * 1.14) + A([0, -0.012, 0.012])
        V, F = [], []
        n, m = 56, 18
        x = A([1.0, 0, 0])
        y = np.cross(ax, x)
        for i in range(m):
            u = i / (m - 1)
            b = math.pi * (1 - 0.60 * u)  # from the back of the skull forward
            r, d = math.sin(b), math.cos(b)
            fl = 0.055 * max(0, (u - 0.72) / 0.28) ** 1.4
            for j in range(n):
                g = math.tau * j / n
                low = max(0.0, -math.sin(g) * (1 if y[2] > 0 else -1))
                p = (x * math.cos(g) * RX * 1.20 + y * math.sin(g) * RU * 1.16) * r * (1 - 0.22 * low * u) + ax * d * RF * 1.22
                p = p + unit(x * math.cos(g) + y * math.sin(g)) * fl * (1 - low) + ax * (0.055 * max(0, (u - 0.6) / 0.4) * (1 - low))
                V.append(p)
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
        o = mesh("bonnet", A(V) * SIZE, F, straw)
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness = 0.014
        return [(o, None)]

    def pose(self, at=(0, 0, 0), yaw=0.0, lean=(0, 0), hands=None, poles=None, feet=None, head=(0, 0, 0), face=None, shut=0.0, gaze=(0, 0), grip=None, twist=0.0, swing=(0, 0), toe=None, palm=None, down=None, write=None):
        """hands and feet in the puppet's own frame (metres, before `size`), head = yaw, pitch up, tilt."""
        hands, poles, feet, grip = hands or {}, poles or {}, feet or {}, grip or {}
        R0 = rot("X", lean[0]) @ rot("Y", lean[1])
        Rc = R0 @ rot("Z", twist)
        hip = REST["hip"]
        up = lambda p, R: hip + R @ (p - hip)  # noqa: E731
        M = {"hip": (rot("X", swing[0]) @ rot("Y", swing[1]), hip + (0, 0, 0.14), hip + (0, 0, 0.14)), "chest": (Rc, hip, hip)}
        end = {}
        for s in "LR":
            x = 1 if s == "L" else -1
            sh = up(REST["sh" + s], Rc)
            tgt = A(hands.get(s, (0.25 * x, -0.06, 0.74)), float)
            el, wr = bend(sh, tgt, 0.25, 0.24, poles.get(s, (0.9 * x, 0.30, -0.45)), True)
            du, df = unit(REST["el" + s] - REST["sh" + s]), unit(REST["wr" + s] - REST["el" + s])
            M["ua" + s] = (turn_to(Rc @ du, el - sh) @ Rc, REST["sh" + s], sh)
            M["fa" + s] = (turn_to(M["ua" + s][0] @ df, wr - el) @ M["ua" + s][0], REST["el" + s], el)
            end[s] = (wr, unit(wr - el))
            self.__dict__.setdefault("joint", {})[s] = [(q * self.size) @ rot("Z", yaw).T + A(at, float) for q in (el, wr)]  # elbow, wrist in the world: for bare forearms
            th, an = REST["th" + s], A(feet.get(s, (0.105 * x, 0, 0.0)), float) + (0, 0, 0.075)
            sole = an - (0, 0, 0.075)
            kn, an = bend(th, an, 0.322, 0.327, (0.10 * x, -1, 0))
            dz = A([0, 0, -1.0])
            M["th" + s] = (turn_to(dz, kn - th), REST["th" + s], th)
            M["sn" + s] = (turn_to(dz, an - kn), REST["kn" + s], kn)
            if s in self.shoes:
                self._put(self.shoes[s], None, rot("Z", 0.22 * x) @ rot("X", (toe or {}).get(s, 0)), sole, at, yaw)
        for o, V, w in self.parts:
            if w is None:
                R, a, b = M["chest"]
                P = (V - a) @ R.T + b
            else:
                P = sum(w[1][i][:, None] * ((V - M[b][1]) @ M[b][0].T + M[b][2]) for i, b in enumerate(w[0]))
            self._co(o, P, at, yaw)
        # head: x to the puppet's right, f forward, u up
        Rh = R0 @ rot("Z", head[0]) @ rot("X", -head[1]) @ rot("Y", head[2])
        B = Rh @ A([[-1, 0, 0], [0, -1, 0], [0, 0, 1.0]]).T
        c = up(A([0, -0.012, 1.262 + 0.185]), Rc)
        self.eyes = c + B @ A([0, RF * K, 0.0])
        self._co(self.head, c + (self.H.at(face or {}, shut, gaze) * BIG) @ B.T, at, yaw)
        for o, _ in self.extra:
            if "base" not in o:
                o["base"] = 1
                self.__dict__.setdefault("eb", {})[o.name] = A([v.co[:] for v in o.data.vertices])
            self._co(o, c + (self.eb[o.name] * BIG) @ B.T, at, yaw)
        for s in "LR":
            wr, d = end[s]
            sd = 1 if s == "L" else -1
            kind = "write" if s in (write or {}) else "fist" if s in grip else "flat" if s in (palm or {}) else "down" if s in (down or {}) else "mitt"
            if kind == "write":  # write[s] = (nib, the page's axes as columns): the hand sits on the page, the arm only follows it
                V, F = pen_hand()[:2]
                mark, V = V, V * WRITE_K @ write[s][1].T + write[s][0]
            else:
                if kind == "fist":
                    V, F = fist(*grip[s], wr, d)
                else:  # one smooth skin, fused once and turned into place: no sausage seams, and the marks stay put
                    y = down[s] if kind == "down" else (palm[s][0] if len(palm[s]) == 2 else palm[s]) if kind == "flat" else M["fa" + s][0] @ A([0, -1.0, 0])
                    V, F = soft(kind, wr, unit(A(palm[s][1], float)) if kind == "flat" and len(palm[s]) == 2 else d, y, sd)
            me = self.hands[s].data
            if len(me.vertices) != len(V) or me.get("kind") != kind:  # rebuilt whenever the hand type changes, not only its vertex count
                me.clear_geometry()
                me.from_pydata([tuple(v) for v in V], [], [f for f in F if len(set(f)) == len(f)])
                me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
                me["kind"] = kind
                dn, o = A([0.0, 0.0, -1.0]), A([0.0, 0, 0])  # marks laid out on a hand in one fixed pose, whichever frame a render starts on
                rest(me, mark if kind == "write" else fist((0, 0, -0.085), (0, 1, 0), o, dn)[0] if kind == "fist" else _soft(kind, sd)[0])
            self._co(self.hands[s], V, at, yaw)
        return self

    def _put(self, o, _, R, t, at, yaw):
        if o.name not in self.__dict__.setdefault("eb", {}):
            self.eb[o.name] = A([v.co[:] for v in o.data.vertices])
        self._co(o, self.eb[o.name] @ R.T + t, at, yaw)

    def _co(self, o, P, at, yaw):
        P = (np.asarray(P) * self.size) @ rot("Z", yaw).T + A(at, float)
        o.data.vertices.foreach_set("co", np.ascontiguousarray(P, np.float32).ravel())
        o.data.update()


def mitt(wr, d, side, thumb=None):
    """A relaxed hand of clay, a little curled, thumb forward."""
    f = A(thumb or [-0.6 * side, -0.5, 0.8], float)  # never along a hand in any of our poses, so the thumb cannot flip over
    f = unit(f - d * (f @ d))
    P = [capsule(wr - d * 0.01, wr + d * 0.052, 0.038, 0.045, flat=0.80, ref=f), capsule(wr + d * 0.03 + f * 0.036, wr + d * 0.074 + f * 0.058, 0.019, 0.016, ref=f)]
    for i, n in enumerate((0.100, 0.114, 0.118, 0.108)):  # four fingers side by side, the last next to the thumb
        P.append(capsule(wr + d * 0.05 + f * (0.0200 * (i - 1.5)), wr + d * n + f * (0.0215 * (i - 1.5) + 0.006), 0.0165, 0.0145, 14, 5, ref=f))
    return merge(P)


def flat(wr, d, n, side):
    """An open hand, fingers spread a little: the palm faces n (puppet frame); n may be (normal, finger direction), else the fingers run on from the forearm."""
    if len(n) == 2:
        n, d = n[0], unit(A(n[1], float))
    n = unit(A(n, float) - d * (A(n, float) @ d))
    s = np.cross(d, n) * -side  # towards the thumb
    P = [capsule(wr - d * 0.01, wr + d * 0.075, 0.046, 0.050, flat=0.42, ref=s)]
    for o in (-1.5, -0.5, 0.5, 1.5):  # short thick fingers side by side, touching, curled a little towards the palm
        b = wr + d * 0.072 - s * (0.0215 * o + 0.003)
        L = 0.044 - 0.006 * abs(o)
        m = b + d * L * 0.55
        P += [capsule(b, m, 0.0175, 0.0170, 12, 4), capsule(m, m + unit(d + n * 0.20) * L * 0.5, 0.0170, 0.0155, 12, 4)]  # a slight curl: more reads as a claw
    P.append(capsule(wr + d * 0.020 + s * 0.040, wr + d * 0.050 + s * 0.080 + n * 0.012, 0.020, 0.017, 12, 4))  # the thumb, held apart
    return merge(P)


def down_hand(wr, d, n, side):
    """A hand at rest: the back of it faces n (up, on a desk), the fingers side by side and bent down over the edge of the palm, the thumb along them."""
    n = unit(A(n, float))
    d = unit(d - n * (d @ n) * 0.85)
    n = unit(n - d * (n @ d))
    s, wr = np.cross(d, n) * side, wr + n * 0.012  # s: towards the thumb
    P = [capsule(wr - d * 0.012, wr + d * 0.062, 0.040, 0.047, flat=0.62, ref=s)]
    for o, L in zip((-1.5, -0.5, 0.5, 1.5), (0.034, 0.042, 0.044, 0.038)):  # fingers lying forward on the desk, only the tips eased down: bent down they read as fists
        b = wr + d * 0.058 + s * 0.0205 * o + n * 0.002
        m = b + d * L - n * 0.006
        P += [capsule(b, m, 0.0180, 0.0170, 12, 4), capsule(m, m + d * 0.018 - n * 0.008, 0.0170, 0.0150, 12, 4)]
    P.append(capsule(wr + d * 0.018 + s * 0.036 - n * 0.008, wr + d * 0.070 + s * 0.058 - n * 0.016, 0.020, 0.0165, 12, 4))  # the thumb, along the side
    return merge(P)


@functools.lru_cache(None)
def _soft(kind, side):
    """A mitt, flat or down hand fused into one smooth skin, once, in its own frame: x along the fingers, y the facing (thumb, palm or back)."""
    o, ex, ey = A([0.0, 0, 0]), A([1.0, 0, 0]), A([0, 1.0, 0])
    V, F = fuse([mitt(o, ex, side, tuple(ey)) if kind == "mitt" else flat(o, ex, (ey, ex), side) if kind == "flat" else down_hand(o, ex, ey, side)], 0.004, 5)
    return lump(V, 0.0012, 22), F


def soft(kind, wr, d, y, side):
    """_soft(kind) turned so its fingers run along d and its facing is y (made square to d), at the wrist wr."""
    d = unit(A(d, float))
    y = unit(A(y, float) - d * (A(y, float) @ d))
    V, F = _soft(kind, side)
    return A(wr, float) + V @ np.stack([d, y, np.cross(d, y)]), F


WRITE_K = 0.85  # the writing hand's size on a figure


@functools.lru_cache(1)
def pen_hand():
    """A right hand writing, seen as the writer sees it: x to the right, y up the page, z off the paper, the nib at the origin.
    Thumb and forefinger pinch the pen, the other fingers curl under and rest on the page. Returns V, F, the pen's direction and the wrist."""
    d = unit(A([0.50, -0.42, 0.66]))

    def run(pts, r):
        return [capsule(p, q, a, b, 14, 5) for p, q, a, b in zip(pts, pts[1:], r, r[1:])]
    P = [egg((0.112, -0.088, 0.044), (0.044, 0.050, 0.036)), egg((0.086, -0.100, 0.040), (0.030, 0.036, 0.028))]  # palm, ball of the thumb
    P += run([(0.100, -0.060, 0.066), (0.062, -0.008, 0.074), (0.026, -0.004, 0.036)], (0.021, 0.018, 0.0145))  # forefinger, on top of the pen
    P += run([(0.080, -0.102, 0.046), (0.046, -0.070, 0.050), (0.019, -0.031, 0.034)], (0.023, 0.019, 0.0155))  # thumb, on its near side
    P += run([(0.120, -0.058, 0.052), (0.092, -0.004, 0.046), (0.050, -0.010, 0.020)], (0.022, 0.019, 0.016))  # the rest, curled under
    P += run([(0.136, -0.070, 0.042), (0.118, -0.020, 0.030), (0.080, -0.022, 0.018)], (0.021, 0.018, 0.016))
    wrist = A([0.150, -0.160, 0.046])
    P.append(capsule((0.116, -0.096, 0.044), wrist + (0.03, -0.05, 0), 0.036, 0.032))
    V, F = fuse(P, 0.004, 5)
    return lump(V, 0.0012, 22), F, d, wrist


def fist(c, axis, wr, d):
    """Four rolled fingers and a thumb closed round a bar through c along `axis`."""
    c, ax = A(c, float), unit(A(axis, float))
    back = unit((wr - c) - ax * ((wr - c) @ ax))
    side = np.cross(ax, back)
    P = [capsule(wr, c + back * 0.040, 0.038, 0.044, ref=ax), egg(c + back * 0.036, (0.046, 0.046, 0.050))]
    for i in range(4):
        o = c + ax * (0.030 * (i - 1.5))
        pts = [o + 0.040 * (back * math.cos(a) + side * math.sin(a)) for a in np.linspace(0.4, 4.0, 6)]
        P += [capsule(p, q, 0.0185, 0.0185, 12, 4, ref=ax) for p, q in zip(pts, pts[1:])]
    P.append(capsule(c + back * 0.030 - side * 0.034 + ax * 0.03, c - back * 0.022 - side * 0.040 + ax * 0.050, 0.021, 0.018))
    return merge(P)
