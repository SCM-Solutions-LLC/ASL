"""Scenes of the safety-elevator short, all clay, all built here.
  python scenes.py --shot platform --out /tmp/x.jpg [--pct 50] [--samples 32]
The hall, crowd, clothes, crates and knife are invented: no picture of the 1854 exhibit is known. The toothed uprights, the
spring on top of the frame and the man on the platform follow the Practical Mechanic's Journal, July 1854 (see SOURCES)."""
import argparse
import time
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
from motion import blink, keys, planted, rz, spring, stance, walk, wob  # noqa: E402
from puppet import A, Puppet, capsule, egg, lump, merge, mesh, rot  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--shot", default="platform")
ap.add_argument("--out", required=True)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--clip", nargs=2, type=float, help="seconds: render these frames into the folder --out")
ap.add_argument("--at", type=float, default=2.9, help="the moment shown by a still")
ap.add_argument("--every", type=int, default=1)
ap.add_argument("--fast", action="store_true", help="plain workbench picture, to judge movement")
args = ap.parse_args()
FPS = 30
S = bpy.context.scene


def setup():
    r, c = S.render, S.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, args.pct
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 94
    c.device, c.samples, c.use_adaptive_sampling = "CPU", args.samples, True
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


def upright(x, z0, z1, m):
    """A guide post with saw teeth cut into its inner side."""
    s = -1 if x > 0 else 1
    p, h, w, d = 0.155, 0.075, 0.17, 0.10
    prof = [(-w, z0)]
    n = int((z1 - z0) / p)
    for i in range(n):  # flat on top of each tooth, sloping below: a hook coming down catches
        prof += [(0.0, z0 + i * p), (h, z0 + (i + 1) * p - 0.022), (h, z0 + (i + 1) * p - 0.004)]
    prof += [(0.0, z1), (-w, z1)]
    k = len(prof)
    VV = [(x + s * a, y, z) for y in (-d, d) for a, z in prof]
    F = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    o = mesh("upright", VV, F, m)
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = 0.016, 4, "ANGLE"
    return o


def hoist(z, top=9.5):
    """The platform at height z with its frame, spring and rope. Returns where the rope is tied on."""
    oak, pine, dark = wood("oak", OAK), wood("pine", PINE, 2), wood("dark", DARK)
    iron, steel = clay("iron", (0.045, 0.048, 0.055), 0.42, 0.25), clay("steel", (0.30, 0.31, 0.33), 0.32, 0.15)
    for x in (-X0, X0):
        upright(x, 0.05, top, pine)
        box((x * 1.09, 0, 0.09), (0.62, 0.75, 0.20), dark)
    for i in range(9):
        box((0, -0.80 + 0.2 * i, z - 0.03), (1.72, 0.19, 0.06), wood(f"plank{i}", tuple(c * (0.85 + 0.12 * (i * 7 % 4)) for c in OAK)), 0.012)
    for y in (-0.83, 0.83):
        box((0, y, z - 0.115), (1.76, 0.10, 0.12), dark)
    for x in (-0.80, 0.80):
        box((x, 0, z - 0.115), (0.12, 1.6, 0.12), dark)
        box((x, 0, z + 0.89), (0.12, 0.15, 1.76), oak, 0.025)
        tube([(x * 0.93, 0, z + 1.42), (x * 0.60, 0, z + 1.76)], 0.035, dark)
        for q in (0.12, 1.62):
            o = mesh("bolt", *egg((x, -0.085, z + q), (0.030, 0.022, 0.030)), iron)
            o.data.update()
    H = z + 1.78
    box((0, 0, H), (1.84, 0.17, 0.15), oak, 0.025)
    # a stiff leaf spring bowed upwards on the crosshead, its ends linked to a hook on each side
    for k, w in ((0, 0.62), (1, 0.44), (2, 0.27)):
        pts = [(w * t, 0, H + 0.30 - 0.15 * (w * t / 0.62) ** 2 - 0.026 * k) for t in np.linspace(-1, 1, 15)]
        mesh("leaf", *merge([capsule(a, b, 0.028, 0.028, 12, 3, flat=0.55) for a, b in zip(pts, pts[1:])]), steel)
    box((0, 0, H + 0.17), (0.13, 0.14, 0.24), iron)
    for s in (-1, 1):
        tube([(s * 0.62, 0, H + 0.15), (s * 0.76, 0, H + 0.02), (s * 0.855, 0, H + 0.115)], 0.028, iron)
        mesh("pivot", *egg((s * 0.76, -0.09, H + 0.02), (0.038, 0.03, 0.038)), steel)
    hemp = clay("hemp", (0.62, 0.42, 0.19), 0.9, 0.7)
    tie = (0, 0, H + 0.36)
    mesh("knot", *merge([egg((0, 0, H + 0.35), (0.062, 0.062, 0.05)), egg((0.02, -0.02, H + 0.41), (0.050, 0.050, 0.035))]), hemp)
    rope((0, 0, H + 0.38), (0, 0, top + 1), 0.046, hemp, 6)
    return tie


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
    up = dict(point={a: (0.20 * s, -0.42, 1.42)}, gasp={a: (0.06 * s, -0.29, 1.17)}, clutch={a: (0.05 * s, -0.24, 1.05), b: (-0.07 * s, -0.25, 1.01)}, rest={})[c["act"]]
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
    tie = hoist(Z)
    pine = wood("cratewood", (0.36, 0.20, 0.085))
    crate((-0.40, -0.28, Z), (0.62, 0.50, 0.46), pine)
    crate((0.42, 0.42, Z), (0.62, 0.55, 0.55), pine, 0.12)
    crate((0.50, -0.42, Z), (0.44, 0.40, 0.34), pine, -0.2)
    # the inventor on a crate: his hat lifted to the crowd, then a knife laid against the only rope
    him = Puppet(3, "m", "fair", "crop", (0.055, 0.028, 0.014), (0.022, 0.034, 0.075), (0.30, 0.004, 0.010), (0.085, 0.070, 0.060), beard=True, size=1.08)
    hat = [o for o, _ in him._top(clay("felt", (0.018, 0.018, 0.022), 0.6, 0.3), clay("band", (0.26, 0.004, 0.010), 0.6, 0.3))]
    for o in hat:
        o.scale = (1.36 * 1.08,) * 3
    knife = blade()
    base, k, yaw = A([-0.42, -0.27, Z + 0.46]), 1.08, 0.10
    cut = A([0, 0, tie[2] + 0.12])
    feet = stance(base, yaw, k, 0.112)

    def act(t):
        """0 to 3 s: the hat goes up, the knife comes to the rope. After that: a look at the rope, a look at us, two slow strokes."""
        saw = 0.055 * math.sin(math.tau * 0.75 * (t - 4.1)) * float(keys(t, (3.9, 0), (4.4, 1)))
        lean = keys(t, (0.2, (0, 0)), (1.0, (0.0, -0.05)), (1.5, (0, -0.04)), (2.4, (0, 0.05)))
        shift = A([0.035 * lean[1] / 0.05 + 0.006 * wob(t, 1), 0.006 * wob(t, 2), -0.012 + 0.008 * wob(t, 3, 1.2)])
        at, ft = planted(base, yaw, k, shift, feet)
        loc = lambda p: rz(-yaw) @ (A(p) - at) / k  # noqa: E731
        g = spring(t, (1.15, base + (0.36, -0.40, 0.98)), (1.65, base + (0.42, -0.42, 1.45)), (2.25, cut + (-0.17, -0.12, -0.03)), f=1.9, z=0.75) + (saw, 0, 0)
        d = keys(t, (1.15, (0.55, -0.55, 0.5)), (2.2, (0.985, 0.155, 0.12)))
        wv = spring(t, (0.1, base + (-0.36, -0.40, 1.12)), (0.85, base + (-0.50, -0.20, 1.72)), (3.2, base + (-0.50, -0.20, 1.72)), (3.9, base + (-0.46, -0.28, 1.55)), f=1.5, z=0.5)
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
    return act, cut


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


def shot_platform():
    act, cut = platform()
    look = (0, -0.1, 3.9)
    far = [(-2.55, 1.9, "m"), (-1.75, 2.3, "f"), (-0.95, 2.0, "m"), (-0.15, 2.4, "f"), (0.65, 2.0, "m"), (1.45, 2.35, "f"), (2.25, 1.95, "m"), (-2.2, 3.2, "f"), (-1.3, 3.3, "m"), (-0.4, 3.35, "m"), (0.5, 3.2, "f"), (1.3, 3.3, "m"), (2.3, 3.2, "m")]
    side = [(-1.95, -0.1, "f"), (1.98, 0.1, "m"), (-2.1, 0.95, "m"), (2.15, 1.05, "f")]
    near = [(-1.00, -2.9, "m"), (0.98, -3.0, "f"), (-1.55, -1.7, "f"), (1.62, -1.6, "m")]
    people = crowd(look, far + side + near) if args.shot == "platform" else []
    late = dict(p=Puppet(71, "m", "fair", "quiff", (0.20, 0.09, 0.03), (0.16, 0.075, 0.030), (0.10, 0.20, 0.22), (0.10, 0.09, 0.09), "top", (0.05, 0.030, 0.020), size=1.0), at=A([-2.35, 1.25, 0.0]), yaw=1.45, turn=-0.75)
    lamp("SPOT", (-2.6, -6.0, 6.8), 2900, (1.0, 0.74, 0.46), 0.5, (-0.1, 0, 4.4), 30)
    lamp("AREA", (3.2, 2.6, 6.2), 420, (0.25, 0.52, 1.0), 1.6, (0, 0, 3.8))
    lamp("AREA", (0, -3.6, 5.6), 420, (1.0, 0.64, 0.34), 2.5, (0, 2.0, 1.3))
    lamp("AREA", (-3.6, 3.6, 4.2), 420, (1.0, 0.55, 0.22), 1.0, (0, 1.5, 1.3))
    lamp("AREA", (-3.4, -6.2, 3.6), 130, (0.45, 0.62, 1.0), 2.0, (0, -3.0, 1.2))
    if args.shot == "platform":
        cam = camera((0.50, -8.4, 2.55), (-0.03, 0, 2.62), 47, 1.1, (-0.3, -0.4, 4.6))
    else:  # close on his face, the knife and the rope
        cam = camera((0.42, -4.3, 5.10), (-0.16, 0, 4.72), 76, 1.6, (-0.28, -0.4, 4.95))
    p0 = cam.location.copy()

    def frame(t):
        act(t)
        if args.shot == "platform":
            for c in people:
                react(c, t)
            stroll(late, t)
            cam.location = p0 + V((0, 0.10 * t, 0.02 * t))
        else:
            cam.location = p0 + V((0, 0.10 * (t - 3), 0))
    return frame


shot_close = shot_platform
setup()
frame = globals()["shot_" + args.shot]()
if args.fast:
    # numbers instead of a picture: how far a planted shoe creeps, and the largest jump in speed between two frames
    pts = {}
    who = [o for o in bpy.data.objects if o.name.split(".")[0] in ("shoe", "head", "hand") and len(o.data.vertices)]
    for f in range(0, 90):
        frame(f / FPS)
        for o in who:
            v = o.data.vertices
            n = min(len(v), 400)
            pts.setdefault(o.name, []).append(np.mean([v[i].co[:] for i in range(0, n, 8)], 0))
    for kind in ("shoe", "head", "hand"):
        q = {k: np.array(v) for k, v in pts.items() if k.startswith(kind)}
        acc = {k: np.linalg.norm(np.diff(v, 2, axis=0), axis=1).max() * 1000 for k, v in q.items()}
        still = max((np.linalg.norm(np.diff(v, axis=0), axis=1)[(v[1:, 2] - v[:, 2].min()) < 0.002].max(initial=0) * 1000) for v in q.values()) if kind == "shoe" else 0
        print(kind, len(q), "largest jump mm:", sorted(((round(float(a), 1), k) for k, a in acc.items()), reverse=True)[:4], "creep of a planted shoe mm/frame:", round(float(still), 1))
    sys.exit()
if False:
    S.render.engine = "BLENDER_WORKBENCH"
if args.clip:
    Path(args.out).mkdir(parents=True, exist_ok=True)
    for f in range(round(args.clip[0] * FPS), round(args.clip[1] * FPS), args.every):
        name = Path(args.out) / f"{f:04d}.jpg"
        if name.exists():  # a stopped run carries on where it was
            continue
        t0 = time.time()
        frame(f / FPS)
        S.render.filepath = str(name)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(time.time() - t0, 1), flush=True)
else:
    frame(args.at)
    S.render.filepath = args.out
    bpy.ops.render.render(write_still=True)
