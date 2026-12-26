"""What the shots of the accelerator-head short are built from, all clay, all made here: the hall with its magnets, the beam, rooms and props.
The hall, magnets, door, sign, rooms, clothes and the man's looks are invented; the figure is not a likeness of Anatoli Bugorski.
The clay tools (setup to tube) come from the safety-elevator short."""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from head import RF, SIZE, clay, surf  # noqa: E402
from motion import Trek, blink, keys, planted, rz, spring, stance, wob  # noqa: E402
from puppet import A, REST, Puppet, capsule, egg, fuse, lump, merge, mesh, pen_hand, rot  # noqa: E402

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


def co(o, P):
    o.data.vertices.foreach_set("co", np.ascontiguousarray(P, np.float32).ravel())
    o.data.update()


ZB = 1.36  # height of the beam in the hall
BLUE, COPPER, STEEL, SUN = (0.030, 0.115, 0.30), (0.62, 0.20, 0.055), (0.34, 0.36, 0.39), (1.0, 0.62, 0.12)


def magnet(x, L=1.05, y=0.0):
    """One block of the ring: a blue yoke, copper coils that stick out at both ends, bolts and a yellow stripe."""
    blue, cop, iron = clay("yoke", BLUE, 0.5, 0.3), clay("coil", COPPER, 0.42, 0.2), clay("foot", (0.05, 0.055, 0.065), 0.5, 0.3)
    for z in (-0.33, 0.33):
        box((x, y, ZB + z), (L, 0.86, 0.36), blue, 0.05)
    box((x, y + 0.30, ZB), (L, 0.26, 0.40), blue, 0.03)
    for s in (-1, 1):
        for z in (-0.105, 0.105):
            tube([(x + s * (L / 2 + 0.05), y - 0.32, ZB + z), (x + s * (L / 2 + 0.05), y + 0.24, ZB + z)], 0.062, cop, 14)
        mesh("bolt", *merge([egg((x + s * L * 0.38, y - 0.44, ZB + z), (0.034, 0.022, 0.034)) for z in (-0.42, -0.24, 0.24, 0.42)]), clay("bolt", STEEL, 0.35, 0.1))
    box((x, y - 0.435, ZB + 0.33), (L * 0.56, 0.02, 0.075), clay("stripe", (0.90, 0.50, 0.03), 0.5, 0.2), 0.01)
    for s in (-1, 1):
        box((x + s * L * 0.30, y, (ZB - 0.51) / 2), (0.20, 0.62, ZB - 0.51), iron, 0.03)


def pipe(x0, x1, y=0.0):
    steel = clay("pipe", STEEL, 0.30, 0.12)
    tube([(x0, y, ZB), (x1, y, ZB)], 0.050, steel, 18)
    for x in (x0, x1):
        if abs(x) < 3:
            mesh("flange", *capsule((x - 0.018, y, ZB), (x + 0.018, y, ZB), 0.092, 0.092, 24, 3), steel)


def hall(gap=0.78):
    """The ring at the place where the pipe is open: magnets left and right, a detector in the gap."""
    wall, floor = clay("wall", (0.090, 0.165, 0.175), 0.85, 0.3, far=True), clay("floor", (0.115, 0.115, 0.120), 0.7, 0.3, far=True)
    box((0, 0, -0.06), (14, 9, 0.12), floor)
    for i in range(9):
        box((-5.2 + 1.3 * i, 1.75, 2.2), (1.27, 0.16, 4.8), wall, 0.05)
    lampm = glow((1.0, 0.86, 0.62), 5)
    for x in (-1.95, 0.0, 1.95):
        mesh("light", *capsule((x - 0.42, 1.55, 3.05), (x + 0.42, 1.55, 3.05), 0.055, 0.055), lampm)
    for z, c in ((2.55, (0.42, 0.10, 0.035)), (2.42, (0.16, 0.20, 0.10)), (2.31, (0.05, 0.05, 0.06))):
        tube([(-6, 1.58, z), (6, 1.58, z)], 0.045, clay("cable", c, 0.6, 0.2, far=True))
    for s in (-1, 1):
        magnet(s * (gap + 0.60))
        magnet(s * (gap + 1.95))
        pipe(*sorted((s * gap * 0.80, s * 6)))
    dark, gold = clay("det", (0.075, 0.080, 0.095), 0.45, 0.25), clay("detface", (0.55, 0.30, 0.06), 0.4, 0.2)
    box((-0.40, 0, 0.50), (0.40, 0.46, 1.0), dark, 0.04)  # the detector on its stand, just below the beam
    box((-0.40, 0, 1.07), (0.34, 0.40, 0.14), gold, 0.03)
    led = mesh("led", *egg((-0.40, -0.235, 0.93), (0.030, 0.022, 0.030)), glow((1.0, 0.05, 0.02), 9))
    world((0.45, 0.60, 0.75), 0.30)
    lamp("AREA", (-2.6, -3.8, 4.2), 330, (1.0, 0.83, 0.62), 2.0, (0, 0, 1.3))
    lamp("AREA", (2.8, -2.4, 2.8), 95, (0.50, 0.72, 1.0), 1.8, (0, 0, 1.3))
    lamp("AREA", (0, 1.2, 3.6), 130, (0.75, 0.88, 1.0), 1.4, (0, 0, 1.0))
    return led


class Beam:
    """A thin glowing line between points; drawn so that it can be seen."""

    def __init__(self, a, b, r=0.0085, k=3.2, col=(1.0, 0.24, 0.01)):
        a, b = A(a, float), A(b, float)
        self.o = [mesh("beam", *capsule(a, b, r, r, 12, 3), glow(col, k))]

    def on(self, yes):
        for o in self.o:
            o.hide_render = not yes


def room(wallc, floorc, y=1.5, light=1.0, warm=(1.0, 0.84, 0.64)):
    wall, floor, skirt = clay("wall", wallc, 0.85, 0.3, far=True), clay("floor", floorc, 0.75, 0.3, far=True), clay("skirt", tuple(c * 0.45 for c in wallc), 0.7, 0.3, far=True)
    box((0, y + 0.08, 2.2), (12, 0.16, 5.0), wall)
    box((0, 0, -0.06), (12, 9, 0.12), floor)
    box((0, y - 0.03, 0.55), (12, 0.08, 1.1), skirt, 0.03)
    world((0.6, 0.68, 0.8), 0.32 * light)
    lamp("AREA", (-2.4, -3.6, 3.8), 270 * light, warm, 1.8, (0, 0, 1.3))
    lamp("AREA", (2.6, -2.2, 2.6), 85 * light, (0.55, 0.75, 1.0), 1.6, (0, 0, 1.3))


def desk(z=0.80):
    """A control desk: dials, rows of lamps and a telephone. Returns the lamp that goes red."""
    top, front, cream = clay("desk", (0.20, 0.085, 0.030), 0.6, 0.3, prints=False), clay("panel", (0.16, 0.24, 0.22), 0.55, 0.10), clay("dial", (0.80, 0.74, 0.58), 0.6, 0.2)
    box((0, -0.62, z), (2.6, 0.62, 0.07), top, 0.03)
    box((0, -0.62, z / 2), (2.4, 0.50, z - 0.05), clay("deskf", (0.12, 0.050, 0.020), 0.7, 0.10, prints=False), 0.03)
    box((0, 1.28, 1.95), (3.4, 0.22, 1.7), front, 0.05)
    black = clay("needle", (0.03, 0.03, 0.035), 0.5, 0.1)
    for i, x in enumerate((-1.05, -0.35, 0.35, 1.05)):
        mesh("dial", *egg((x, 1.17, 2.38), (0.235, 0.045, 0.235)), cream)
        a = 0.5 + 0.6 * i
        tube([(x, 1.10, 2.38), (x + 0.17 * math.cos(a), 1.10, 2.38 + 0.17 * math.sin(a))], 0.015, black, 8)
    cols = [(0.9, 0.55, 0.10), (0.15, 0.75, 0.30), (0.9, 0.80, 0.50)]
    for i in range(9):
        for j in range(3):
            if (i, j) != (6, 1):
                mesh("key", *egg((-1.2 + 0.30 * i, 1.16, 1.98 - 0.17 * j), (0.040, 0.030, 0.040)), glow(cols[(i * 5 + j * 3) % 3], 0.9))
    return mesh("alarm", *egg((0.60, 1.13, 1.81), (0.085, 0.06, 0.085)), glow((1.0, 0.03, 0.01), 8))


def book(at, yaw=0.0):
    page, cover = clay("page", (0.80, 0.76, 0.64), 0.8, 0.14), clay("cover", (0.30, 0.025, 0.020), 0.6, 0.2)
    at = A(at, float)
    box(at, (0.56, 0.38, 0.03), cover, 0.012, (0, 0, yaw))
    for s in (-1, 1):
        box(at + rz(yaw) @ A([0.132 * s, 0, 0.024]), (0.25, 0.34, 0.028), page, 0.012, (0, 0, yaw))
    ink = clay("ink", (0.06, 0.08, 0.20), 0.7, 0.1)
    for s in (-1, 1):
        for i in range(5):
            q = [at + rz(yaw) @ A([0.132 * s + a, 0.12 - 0.052 * i, 0.041]) for a in (-0.09, 0.09 - 0.03 * (i % 3))]
            if s < 0 or i < 2:  # the left page is full, the right one has two lines
                tube(q, 0.0055, ink, 6)


def clock(c, r=0.34, start=20):
    """A wall clock with the next five minutes marked in yellow. Returns the minute hand (turned about y)."""
    c = A(c, float)
    mesh("rim", *egg(c, (r * 1.12, 0.07, r * 1.12)), clay("rim", (0.10, 0.045, 0.025), 0.5, 0.2))
    mesh("face", *egg(c - (0, 0.035, 0), (r, 0.06, r)), clay("face", (0.82, 0.77, 0.64), 0.7, 0.15))
    ang = lambda m: math.pi / 2 - math.tau * m / 60  # noqa: E731
    a = np.linspace(ang(start), ang(start + 5), 9)
    y0 = c[1] - 0.108
    VV = [(c[0], y0, c[2])] + [(c[0] + r * 0.84 * math.cos(q), y0, c[2] + r * 0.84 * math.sin(q)) for q in a]
    mesh("five", VV, [(0, i, i + 1) for i in range(1, 9)], clay("five", (0.93, 0.50, 0.02), 0.6, 0.1))
    dark = clay("tick", (0.03, 0.03, 0.035), 0.5, 0.1)
    for m in range(0, 60, 5):
        q = ang(m)
        mesh("tick", *egg((c[0] + r * 0.86 * math.cos(q), c[1] - 0.082, c[2] + r * 0.86 * math.sin(q)), (0.017, 0.016, 0.017)), dark)
    q = ang(start + 5) - 2.2
    tube([(c[0], y0 - 0.015, c[2]), (c[0] + r * 0.45 * math.cos(q), y0 - 0.015, c[2] + r * 0.45 * math.sin(q))], 0.018, dark)
    h = mesh("minute", *merge([capsule((0, 0, 0), (0, 0, r * 0.78), 0.015, 0.010), egg((0, 0, 0), (0.030, 0.022, 0.030))]), dark)
    h.location = (c[0], y0 - 0.035, c[2])
    return lambda m: setattr(h, "rotation_euler", (0, math.tau * m / 60, 0))
