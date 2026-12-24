"""Clay scenes for the newton-birthday short: every figure and prop is built here from rounded primitives.

Runs on the CPU with the pip `bpy` wheel (Python 3.13, bpy 5.3.1) or inside Blender:
  python tools/blender/newton_birthday.py --shot cradle --secs 7.4 --out /tmp/nb/cradle      # 0001.jpg ...
  python tools/blender/newton_birthday.py --shot cradle --secs 7.4 --out /tmp/chk --only 1 60 --pct 50
Frames are 15 a second (clay animation on twos); ffmpeg them to public/3d/newton-birthday/<shot>.mp4.
Nothing here copies a photo or a real room: staging, clothes, night and lanterns are invented (see SOURCES).
"""
import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True)
ap.add_argument("--secs", type=float, default=5)
ap.add_argument("--cue", type=float, nargs="*", default=[], help="seconds of the shot's beats, see each shot")
ap.add_argument("--out", required=True)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--only", type=int, nargs="*")
ap.add_argument("--threads", type=int, default=0, help="0: all cores")
ap.add_argument("--wide", action="store_true", help="1280x720 instead of 720x1280 (thumbnails)")
args = ap.parse_args(argv)
FPS = 15
V = Vector
UP = V((0, 0, 1))
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "../../public/fonts/Inter-Black.otf")

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


# ---------------------------------------------------------------- render, camera, light
def setup():
    r = S.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = (1280, 720) if args.wide else (720, 1280)
    r.resolution_percentage = args.pct
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 93
    r.use_persistent_data = True
    if args.threads:
        r.threads_mode, r.threads = "FIXED", args.threads
    c = S.cycles
    c.device = "CPU"
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = args.samples, True, 0.06
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_prefilter, c.denoising_quality, c.denoising_input_passes = "FAST", "FAST", "RGB_ALBEDO"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 4, 2, 2, 2
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"


CAM = None


def cam(pos, look, lens=50, fstop=None):
    global CAM
    if CAM is None:
        CAM = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        S.collection.objects.link(CAM)
        S.camera = CAM
        CAM.data.sensor_fit, CAM.data.sensor_width = "HORIZONTAL", 24 if not args.wide else 36
        CAM.data.clip_start = 0.02
    CAM.location = pos
    CAM.rotation_euler = (V(look) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    CAM.data.lens = lens
    if fstop:
        CAM.data.dof.use_dof = True
        CAM.data.dof.focus_distance = (V(look) - V(pos)).length
        CAM.data.dof.aperture_fstop = fstop


def world(col, k):
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*col, 1), k


def light(kind, loc, energy, col=(1, 0.85, 0.65), size=0.5, look=None):
    o = bpy.data.objects.new(kind, bpy.data.lights.new(kind, kind))
    S.collection.objects.link(o)
    o.location, o.data.energy, o.data.color = loc, energy, col
    if kind == "AREA":
        o.data.size = size
        o.visible_camera = False
    elif kind == "SUN":
        o.data.angle = size
    else:
        o.data.shadow_soft_size = size
    if look is not None:
        o.rotation_euler = (V(look) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------------------------------------------------------------- clay
MATS = {}


def mat(col, emit=0.0, rough=0.75, wood=False):
    key = (tuple(col), emit, rough, wood)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda k: nt.nodes.new("ShaderNode" + k)  # noqa: E731
    out = N("OutputMaterial")
    if emit:
        e = N("Emission")
        e.inputs[0].default_value, e.inputs[1].default_value = (*col, 1), emit
        nt.links.new(e.outputs[0], out.inputs[0])
        MATS[key] = m
        return m
    p = N("BsdfPrincipled")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    tc, nz, bump = N("TexCoord"), N("TexNoise"), N("Bump")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 9, 5
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.35, 0.02
    if wood:  # long soft grain along x
        mp, ramp = N("Mapping"), N("ValToRGB")
        mp.inputs["Scale"].default_value = (0.6, 7, 7)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.7
        ramp.color_ramp.elements[0].color = (*(c * 0.55 for c in col), 1)
        ramp.color_ramp.elements[1].color = (*(min(1, c * 1.15) for c in col), 1)
        nt.links.new(nz.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    else:
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    nt.links.new(p.outputs[0], out.inputs[0])
    MATS[key] = m
    return m


def link(name, me, m, smooth=True, parent=None):
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    if m:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None)
    S.collection.objects.link(o)
    o.location = loc
    o.parent = parent
    return o


def ball(loc, r, m, sc=(1, 1, 1), rot=(0, 0, 0), parent=None):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=r)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me)
    o = link("ball", me, m, parent=parent)
    o.location, o.scale, o.rotation_euler = loc, sc, rot
    return o


def box(loc, size, m, bev=0.02, rot=(0, 0, 0), parent=None):
    x, y, z = (s / 2 for s in size)
    me = bpy.data.meshes.new("box")
    me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = link("box", me, m, parent=parent)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = min(bev, min(size) * 0.45), 4
    o.location, o.rotation_euler = loc, rot
    return o


def lathe(prof, m, loc=(0, 0, 0), nu=40, wob=0.0, seed=0, parent=None, sc=(1, 1, 1)):
    """A surface of revolution through (radius, z) points; `wob` adds soft cloth folds."""
    R = random.Random(seed)
    ph, n = R.uniform(0, 6), R.choice((7, 8, 9))
    vs = [(math.cos(a) * r * (1 + wob * math.sin(a * n + ph) * k), math.sin(a) * r * (1 + wob * math.sin(a * n + ph) * k), z)
          for i, (r, z) in enumerate(prof) for k in [i / max(1, len(prof) - 1)] for a in [j / nu * math.tau for j in range(nu)]]
    fs = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(len(prof) - 1) for j in range(nu)]
    me = bpy.data.meshes.new("lathe")
    me.from_pydata(vs, [], fs)
    o = link("lathe", me, m, parent=parent)
    o.location, o.scale = loc, sc
    sb = o.modifiers.new("s", "SUBSURF")
    sb.levels = sb.render_levels = 1
    return o


def torus(loc, R, r, m, rot=(0, 0, 0), sc=(1, 1, 1), parent=None, arc=math.tau):
    n, k = 48, 12
    full = arc >= math.tau - 1e-6
    rows = n if full else n + 1
    vs = [((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))
          for i in range(rows) for a in [arc * i / n] for b in [math.tau * j / k for j in range(k)]]
    fs = [(i * k + j, ((i + 1) % rows) * k + j, ((i + 1) % rows) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
    me = bpy.data.meshes.new("torus")
    me.from_pydata(vs, [], fs)
    o = link("torus", me, m, parent=parent)
    o.location, o.rotation_euler, o.scale = loc, rot, sc
    return o


def text(body, loc, size, m, rot=(math.pi / 2, 0, 0), parent=None, depth=0.006):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth = body, size, depth, size * 0.012 if depth > 0.003 else 0
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.materials.append(m)
    o = bpy.data.objects.new("t", cu)
    S.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, rot, parent
    return o


class Limb:
    """A soft tapered limb that can be re-aimed every frame: set(a, b)."""

    def __init__(self, ra, rb, m, wob=0.0, seed=0, caps=(True, True), parent=None):
        self.o = lathe([(ra + (rb - ra) * i / 6, i / 6) for i in range(7)], m, wob=wob, seed=seed, parent=parent)
        self.o.rotation_mode = "QUATERNION"
        self.a = ball((0, 0, 0), ra * 0.99, m, parent=parent) if caps[0] else None
        self.b = ball((0, 0, 0), rb * 0.99, m, parent=parent) if caps[1] else None

    def set(self, a, b):
        a, b = V(a), V(b)
        d = b - a
        self.o.location = a
        self.o.rotation_quaternion = d.to_track_quat("Z", "Y")
        self.o.scale = (1, 1, max(d.length, 1e-4))
        if self.a:
            self.a.location = a
        if self.b:
            self.b.location = b


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(t, a, b):
    return ease((t - a) / max(1e-6, b - a))


def elbow(sh, hand, reach, bend):
    """Two-bone joint: where the elbow sits for equal bones of total length `reach`, bent towards `bend`."""
    sh, hand = V(sh), V(hand)
    d = hand - sh
    half = reach / 2
    h = math.sqrt(max(0.0, half * half - (d.length / 2) ** 2))
    b = V(bend) - d.normalized() * V(bend).dot(d.normalized())
    return (sh + hand) / 2 + b.normalized() * h


SKIN = (0.80, 0.50, 0.36)
DARK = (0.03, 0.022, 0.02)
CHEEK = (0.78, 0.30, 0.24)
CREAM = (0.80, 0.74, 0.62)
OAK = (0.30, 0.16, 0.075)
GOLD = (0.85, 0.52, 0.10)


class Face:
    """Dot eyes that blink, brows, nose, cheeks and a mouth on a head of radius r at the parent's origin; faces -y."""

    def __init__(self, r, parent, brow=(0.2, 0.12, 0.07), old=False, skin=SKIN):
        self.r, dk = r, mat(DARK, rough=0.3)
        at = lambda x, z, out=0.0: (x * r, -math.sqrt(max(0, 1 - x * x - z * z)) * r - out * r, z * r)  # noqa: E731
        ball((0, 0, 0), r, mat(skin), sc=(1, 0.96, 1.05), parent=parent)
        self.eyes = [ball(at(s * 0.33, 0.08, -0.03), 0.095 * r, dk, sc=(1, 0.6, 1.3), parent=parent) for s in (-1, 1)]
        self.brows = [torus(at(s * 0.34, 0.30, -0.02), 0.15 * r, 0.032 * r, mat(brow), rot=(math.pi / 2, 0, 0), arc=math.pi * 0.8, sc=(1, 0.55, 1), parent=parent) for s in (-1, 1)]
        for b in self.brows:
            b.rotation_euler = (math.pi / 2, math.radians(-18), 0)
        ball(at(0, -0.10, 0.02), (0.17 if old else 0.13) * r, mat(tuple(min(1, c * 1.05) for c in skin)), sc=(0.85, 1, 1.25 if old else 1), parent=parent)
        for s in (-1, 1):
            ball(at(s * 0.52, -0.20, -0.07), 0.17 * r, mat(CHEEK), sc=(1, 0.5, 0.8), rot=(0, 0, s * 0.55), parent=parent)
            ball((s * 0.99 * r, 0.02 * r, 0), 0.19 * r, mat(skin), sc=(0.5, 0.9, 1.1), parent=parent)
        self.mouth = ball(at(0, -0.44, -0.04), 0.13 * r, mat((0.32, 0.05, 0.05)), sc=(1.4, 0.45, 0.3), parent=parent)

    def set(self, blink=0.0, talk=0.0, brow=0.0, smile=1.4):
        for e in self.eyes:
            e.scale.z = 1.3 * (1 - 0.92 * blink)
        for s, b in zip((-1, 1), self.brows):
            b.location.z = (0.30 + 0.07 * brow) * self.r
        self.mouth.scale = (smile - 0.35 * talk, 0.45, 0.28 + 0.8 * talk)


def blink_at(t, seed=0):
    p = (t + seed * 0.77) % 2.9
    return max(0.0, 1 - abs(p - 0.12) / 0.1)


# ---------------------------------------------------------------- props
class Candle:
    def __init__(self, loc, h=0.16, power=14, parent=None, holder=True):
        x, y, z = loc
        if holder:
            lathe([(0, 0.0), (0.085, 0.0), (0.095, 0.02), (0.05, 0.022), (0.032, 0.05), (0.0, 0.05)], mat((0.45, 0.30, 0.12), rough=0.35), loc=loc, parent=parent)
        lathe([(0.0, 0.03), (0.026, 0.03), (0.025, 0.03 + h), (0.012, 0.035 + h), (0.0, 0.03 + h)], mat((0.85, 0.76, 0.56)), loc=loc, parent=parent)
        self.f = ball((x, y, z + h + 0.075), 0.017, mat((1.0, 0.55, 0.14), emit=22), sc=(1, 1, 2.3), parent=parent)
        self.l = light("POINT", (x, y, z + h + 0.13), power, (1, 0.58, 0.24), 0.035)
        self.l.parent = parent
        self.p, self.z = power, z + h + 0.075

    def set(self, t, low=0.0):
        n = 0.5 + 0.5 * math.sin(t * 9.1) * math.sin(t * 5.3 + 1) + 0.2 * math.sin(t * 17)
        self.l.data.energy = self.p * (0.86 + 0.2 * n) * (1 - 0.45 * low)
        self.f.scale = (1, 1, (2.1 + 0.35 * n) * (1 - 0.35 * low))
        self.f.rotation_euler = (0.08 * math.sin(t * 6), 0.12 * math.sin(t * 7.7), 0)


class Lantern:
    def __init__(self, power=9):
        self.e = empty()
        m = mat((0.10, 0.07, 0.05), rough=0.4)
        lathe([(0, 0), (0.075, 0), (0.08, 0.02), (0.0, 0.022)], m, loc=(0, 0, -0.34), parent=self.e)
        lathe([(0.08, 0), (0.07, 0.03), (0.025, 0.08), (0.0, 0.085)], m, loc=(0, 0, -0.14), parent=self.e)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            box((math.cos(a) * 0.066, math.sin(a) * 0.066, -0.23), (0.012, 0.012, 0.2), m, parent=self.e)
        torus((0, 0, -0.03), 0.032, 0.006, m, rot=(math.pi / 2, 0, 0), parent=self.e)
        self.f = ball((0, 0, -0.24), 0.026, mat((1.0, 0.52, 0.13), emit=40), sc=(1, 1, 1.8), parent=self.e)
        self.l = light("POINT", (0, 0, -0.24), power, (1, 0.55, 0.2), 0.05)
        self.l.parent = self.e
        self.f.visible_shadow = False
        self.p = power

    def set(self, loc, t, sway=0.0):
        self.e.location = loc
        self.e.rotation_euler = (sway, sway * 0.5, 0)
        self.l.data.energy = self.p * (0.9 + 0.1 * math.sin(t * 11) * math.sin(t * 4))


class Woman:
    """A cloaked country woman. pose(): root, yaw (0 faces -y), sit 0..1, stride phase, hands, head turn."""

    def __init__(self, dress, cloak, seed, hood=True):
        self.r = empty()
        d, c = mat(dress), mat(cloak)
        self.up = Limb(0.17, 0.18, d, parent=self.r)
        self.lo = Limb(0.18, 0.33, d, wob=0.10, seed=seed, parent=self.r, caps=(True, False))
        self.torso = empty(parent=self.r)
        ball((0, 0, 0.22), 0.2, d, sc=(0.95, 0.75, 1.35), parent=self.torso)
        box((0, -0.10, 0.02), (0.24, 0.12, 0.1), mat(CREAM), 0.05, parent=self.torso)
        self.cape = lathe([(0.10, 0.53), (0.20, 0.44), (0.27, 0.28), (0.31, 0.08), (0.36, -0.16)], c, wob=0.06, seed=seed, sc=(1, 0.9, 1), parent=self.torso)
        self.cape.location.y = 0.045
        self.head = empty((0, 0, 0.68), parent=self.torso)
        self.face = Face(0.165, self.head)
        ball((0, 0.05, 0.03), 0.172, mat(CREAM), sc=(1.02, 0.92, 1.02), parent=self.head)  # linen cap
        rim = mat((0.88, 0.84, 0.74))
        torus((0, -0.045, 0.02), 0.150, 0.020, rim, rot=(math.pi / 2 - 0.12, 0, 0), sc=(1.0, 1.10, 1), parent=self.head)
        if hood:  # pushed back far enough to leave the whole face open
            ball((0, 0.075, 0.045), 0.205, c, sc=(1.02, 0.86, 1.08), parent=self.head)
            torus((0, -0.012, 0.03), 0.180, 0.034, c, rot=(math.pi / 2 - 0.15, 0, 0), sc=(1.0, 1.12, 1), parent=self.head)
            torus((0, 0.02, -0.17), 0.12, 0.045, c, sc=(1.1, 1, 1), parent=self.head)
        else:
            self.cape.scale = (0.72, 0.62, 1.0)
        self.arm = [(Limb(0.062, 0.055, c, parent=self.r), Limb(0.055, 0.047, d, parent=self.r), ball((0, 0, 0), 0.05, mat(SKIN), parent=self.r)) for _ in (0, 1)]
        self.feet = [ball((0, 0, 0), 0.062, mat(DARK), sc=(0.85, 1.6, 0.65), parent=self.r) for _ in (0, 1)]

    def pose(self, root, yaw, t, sit=0.0, walk=0.0, ph=0.0, seat=0.46, hands=None, turn=0.0, nod=0.0, talk=0.0, lean=0.0, seed=0, shake=0.0):
        self.r.location, self.r.rotation_euler = root, (0, 0, yaw)
        bob = walk * 0.028 * abs(math.sin(ph))
        hz = 0.86 * (1 - sit) + (seat + 0.12) * sit + bob
        hip = V((0, 0.02 + 0.06 * sit, hz))
        knee = V((0, -0.02 * (1 - sit) - 0.36 * sit, 0.55 * (1 - sit) + (seat + 0.07) * sit + bob))
        hem = V((0.03 * walk * math.sin(ph), -0.02 * (1 - sit) - 0.42 * sit + 0.03 * walk * math.cos(ph), 0.05))
        self.up.set(hip, knee)
        self.lo.set(knee, hem)
        self.lo.o.scale.x = self.lo.o.scale.y = 1 - 0.22 * sit
        for s, f in zip((-1, 1), self.feet):
            sw = math.sin(ph + (0 if s < 0 else math.pi))
            f.location = (s * 0.1, hem.y - 0.12 - 0.17 * walk * sw - 0.10 * sit, 0.05 + 0.06 * walk * max(0, math.cos(ph + (0 if s < 0 else math.pi))))
        self.torso.location = hip
        self.torso.rotation_euler = (0.05 + 0.05 * walk + lean, 0.03 * walk * math.sin(ph), 0.05 * walk * math.sin(ph))
        bpy.context.view_layer.update()
        inv = self.r.matrix_world.inverted()
        T = inv @ self.torso.matrix_world
        out = []
        for i, s in enumerate((-1, 1)):
            sh = T @ V((s * 0.19, 0, 0.42))
            h = V(hands[i]) if hands and hands[i] is not None else V((s * 0.27, -0.05 - 0.13 * walk * math.sin(ph + (math.pi if s < 0 else 0)), hz + 0.02))
            if (h - sh).length > 0.55:
                h = sh + (h - sh).normalized() * 0.55
            e = elbow(sh, h, 0.56, (s * 0.7, 0.6, -0.5))
            a, b, hand = self.arm[i]
            a.set(sh, e)
            b.set(e, h)
            hand.location = h
            out.append(self.r.matrix_world @ h)
        self.head.rotation_euler = (nod + 0.02 * math.sin(t * 2 + seed), 0.03 * math.sin(t * 1.3 + seed), turn + 0.02 * math.sin(t * 1.1 + seed) + shake * 0.16 * math.sin(t * 9))
        self.face.set(blink_at(t, seed), talk * (0.5 + 0.5 * math.sin(t * 15 + seed)), 0.4 * talk)
        return out


class Newton:
    """The older Newton: long silver hair parted in the middle, white cravat, brown coat. Sits at a desk."""

    def __init__(self, scale=1.0, legs=False):
        self.r = empty()
        self.r.scale = (scale,) * 3
        coat = (0.20, 0.085, 0.045)
        c = mat(coat)
        self.torso = empty((0, 0, 0.0), parent=self.r)
        ball((0, 0, 0.25), 0.26, c, sc=(1.02, 0.78, 1.35), parent=self.torso)
        if legs:
            lathe([(0.25, 0.12), (0.27, -0.08), (0.31, -0.34)], c, wob=0.05, parent=self.r)
            for s in (-1, 1):
                Limb(0.065, 0.055, mat(CREAM), parent=self.r).set((s * 0.11, 0, -0.28), (s * 0.11, 0, -0.62))
                ball((s * 0.11, -0.05, -0.66), 0.075, mat(DARK), sc=(0.9, 1.6, 0.7), parent=self.r)
        for z in (0.12, 0.24, 0.36):
            ball((0, -0.205 + abs(z - 0.25) * 0.08, z), 0.017, mat(GOLD, rough=0.35), parent=self.torso)
        for k, (z, w) in enumerate(((0.50, 0.075), (0.43, 0.09), (0.355, 0.07))):
            ball((0, -0.185, z), w, mat((0.86, 0.83, 0.76)), sc=(1.0, 0.45, 0.8), parent=self.torso)
        self.head = empty((0, -0.02, 0.76), parent=self.torso)
        self.face = Face(0.2, self.head, brow=(0.42, 0.40, 0.37), old=True)
        h = mat((0.50, 0.48, 0.45))
        ball((0, 0.045, 0.055), 0.205, h, sc=(1.04, 0.98, 0.98), parent=self.head)
        for s in (-1, 1):
            for x, y, z, r in ((0.10, -0.115, 0.165, 0.07), (0.165, -0.06, 0.10, 0.075), (0.20, -0.02, 0.0, 0.075), (0.21, -0.01, -0.10, 0.08), (0.20, -0.03, -0.20, 0.08), (0.17, -0.05, -0.29, 0.07)):
                ball((s * x, y, z), r, h, sc=(0.85, 1, 1.05), parent=self.head)
            ball((s * 0.13, 0.10, -0.17), 0.13, h, parent=self.head)
        self.arm = [(Limb(0.085, 0.072, c, parent=self.r), Limb(0.072, 0.078, c, parent=self.r), torus((0, 0, 0), 0.06, 0.028, mat((0.86, 0.83, 0.76)), parent=self.r), ball((0, 0, 0), 0.062, mat(SKIN), sc=(1, 1.1, 0.85), parent=self.r)) for _ in (0, 1)]

    def pose(self, t, hands, turn=0.0, nod=0.0, lean=0.0, brow=0.0, talk=0.0, smile=1.4):
        self.torso.rotation_euler = (lean, 0.015 * math.sin(t * 1.4), 0)
        bpy.context.view_layer.update()
        T = self.r.matrix_world.inverted() @ self.torso.matrix_world
        for i, s in enumerate((-1, 1)):
            sh, h = T @ V((s * 0.25, 0, 0.43)), V(hands[i])
            if (h - sh).length > 0.66:
                h = sh + (h - sh).normalized() * 0.66
            e = elbow(sh, h, 0.68, (s * 0.8, 0.35, -0.5))
            a, b, cuff, hand = self.arm[i]
            a.set(sh, e)
            b.set(e, h.lerp(e, 0.15))
            cuff.location = h.lerp(e, 0.17)
            cuff.rotation_euler = (h - e).to_track_quat("Z", "Y").to_euler()
            hand.location = h
        self.head.rotation_euler = (nod, 0.02 * math.sin(t * 1.7), turn)
        self.face.set(blink_at(t, 2), talk, brow, smile)


def hold(t, *keys):
    """Piecewise eased value through (time, value) keys; values may be numbers or tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            k = seg(t, a, b)
            return tuple(p + (q - p) * k for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * k
    return keys[-1][1]


def room(wall=(0.20, 0.125, 0.075), floor=OAK, depth=1.8):
    for i in range(-7, 8):
        box((i * 0.42, depth - 2.4, -0.03), (0.41, 6, 0.06), mat(tuple(c * (0.75 + 0.1 * (i * 7 % 4)) for c in floor), wood=False), 0.01)
    box((0, depth, 1.6), (9, 0.1, 3.6), mat(wall), 0.01)
    for x in (-1.35, 1.5):
        box((x, depth - 0.07, 1.6), (0.2, 0.14, 3.6), mat((0.10, 0.052, 0.028), wood=True), 0.03)


# ---------------------------------------------------------------- shots: each returns update(t)
def cradle():
    """A candlelit room: the mother rocks the cradle; the baby stirs and reaches up."""
    world((0.05, 0.06, 0.11), 0.6)
    room()
    light("AREA", (-2.2, -1.6, 2.6), 40, (0.42, 0.55, 1.0), 1.4, (0, 0.2, 0.6))
    light("AREA", (1.7, -2.0, 1.9), 42, (1.0, 0.70, 0.42), 1.2, (0, 0, 0.6))
    # window with the night outside
    box((-0.62, 1.74, 1.95), (0.62, 0.05, 0.8), mat((0.10, 0.17, 0.38), emit=0.9), 0.01)
    for x in (-0.95, -0.62, -0.29):
        box((x, 1.70, 1.95), (0.05, 0.06, 0.9), mat(OAK, wood=True), 0.01)
    for z in (1.53, 1.95, 2.37):
        box((-0.62, 1.70, z), (0.72, 0.06, 0.05), mat(OAK, wood=True), 0.01)
    # a stool with the candle
    lathe([(0, 0.55), (0.2, 0.55), (0.21, 0.50), (0.0, 0.5)], mat(OAK), loc=(0.72, 0.05, 0))
    for a in (0.4, 2.5, 4.6):
        Limb(0.028, 0.024, mat(OAK)).set((0.72 + 0.12 * math.cos(a), 0.05 + 0.12 * math.sin(a), 0.5), (0.72 + 0.19 * math.cos(a), 0.05 + 0.19 * math.sin(a), 0.02))
    c = Candle((0.72, 0.05, 0.55), h=0.17, power=17)
    # the cradle, long side to the camera, open end tilted so the baby is seen
    k = empty((0, 0, 0.16))
    w = mat((0.36, 0.19, 0.085), wood=True)
    box((0, 0, 0.07), (1.0, 0.46, 0.05), w, parent=k)
    box((0, -0.25, 0.17), (1.04, 0.045, 0.22), w, rot=(0.2, 0, 0), parent=k)
    box((0, 0.27, 0.24), (1.04, 0.045, 0.36), w, rot=(-0.2, 0, 0), parent=k)
    box((-0.52, 0, 0.34), (0.05, 0.56, 0.58), w, parent=k)
    box((0.52, 0, 0.20), (0.05, 0.54, 0.28), w, parent=k)
    box((-0.34, 0.02, 0.63), (0.42, 0.60, 0.04), w, rot=(0, -0.12, 0), parent=k)  # the hood
    for x in (-0.36, 0.36):
        torus((x, 0, 0.52), 0.62, 0.028, w, rot=(math.pi / 2, 0, math.pi / 2), parent=k, arc=0.95).rotation_euler = (math.pi / 2, -math.pi / 2 - 0.475 + 3.14159, math.pi / 2)
    ball((-0.22, 0, 0.18), 0.24, mat(CREAM), sc=(0.95, 0.85, 0.5), parent=k)  # pillow
    # a swag of holly along the wall: Christmas, before a word is said
    gr, R = mat((0.05, 0.24, 0.08)), random.Random(12)
    for i in range(64):
        u = i / 63
        x, z = -0.15 + 1.5 * u, 2.02 - 0.24 * math.sin(math.pi * ((u * 2) % 1.0)) + R.uniform(-0.03, 0.03)
        ball((x, 1.71, z), 0.062, gr, sc=(1.2, 0.5, 0.55), rot=(0, R.uniform(-1.4, 1.4), 0))
        if i % 5 == 2:
            for d in (-0.02, 0.022):
                ball((x + d, 1.665, z + d * 0.6), 0.026, mat((0.72, 0.03, 0.03), rough=0.3))
    blanket = ball((0.20, -0.01, 0.20), 0.28, mat((0.42, 0.10, 0.09)), sc=(1.12, 0.76, 0.62), parent=k)
    torus((-0.09, -0.01, 0.24), 0.15, 0.04, mat(CREAM), rot=(0, math.pi / 2, 0), sc=(0.85, 1.1, 1), parent=k)
    bh = empty((-0.19, -0.05, 0.36), parent=k)
    f = Face(0.125, bh, brow=(0.5, 0.32, 0.2), skin=(0.86, 0.56, 0.44))
    ball((0, 0.035, 0.03), 0.132, mat((0.86, 0.82, 0.72)), sc=(1.03, 0.92, 1.0), parent=bh)
    torus((0, -0.028, 0.02), 0.118, 0.018, mat((0.9, 0.87, 0.8)), rot=(math.pi / 2 - 0.15, 0, 0), sc=(1.02, 1.08, 1), parent=bh)
    arms = [(Limb(0.034, 0.028, mat(CREAM), parent=k), ball((0, 0, 0), 0.034, mat((0.86, 0.56, 0.44)), parent=k)) for _ in (0, 1)]
    mum = Woman((0.13, 0.20, 0.30), (0.55, 0.50, 0.42), 3, hood=False)

    def up(t):
        rock = 0.075 * math.sin(t * 2.0)
        k.rotation_euler = (rock * 0.7, 0, 0)
        c.set(t, low=seg(t, args.cue[0] if args.cue else 99, (args.cue[0] if args.cue else 99) + 1.2))
        weak = seg(t, args.cue[0] if args.cue else 99, (args.cue[0] if args.cue else 99) + 1.0)
        reach = (0.5 + 0.5 * math.sin(t * 1.9 + 0.6)) * (1 - 0.8 * weak)
        for i, (a, h) in enumerate(arms):
            s = (-1, 1)[i]
            r = reach if i == 1 else 0.5 * (1 - 0.8 * weak) * (0.5 + 0.5 * math.sin(t * 2.6))
            hd = V((0.04 + 0.02 * math.sin(t * 3 + i), 0.0 + s * 0.12, 0.34 + 0.22 * r + 0.02 * math.sin(t * 5 + i)))
            a.set((-0.09, -0.02 + s * 0.09, 0.27), hd)
            h.location = hd
        blanket.scale = (1.12, 0.76, 0.62 + 0.012 * math.sin(t * 3.2))
        bh.rotation_euler = (-0.10, 0.10 * math.sin(t * 0.9), 0.45 + 0.18 * math.sin(t * 1.1))
        bl = max(blink_at(t, 1), 0.75 * weak)
        f.set(bl, 0.35 * reach, 0.5, 0.9)
        bpy.context.view_layer.update()
        rail = k.matrix_world @ V((0.16, 0.29, 0.44))
        mum.pose((0.10, 0.74, 0), 0.0, t, sit=1, seat=0.44, nod=0.30, lean=0.10 + 0.05 * math.sin(t * 2.0), turn=-0.18,
                 hands=[tuple(mum.r.matrix_world.inverted() @ rail) if t > 0 else None, (0.22, -0.32, 0.72)], seed=2)
        q = ease(t / args.secs)
        cam((0.45 - 0.42 * q, -2.75 + 0.85 * q, 1.62 - 0.10 * q), (0.04 - 0.09 * q, 0.15, 0.66 - 0.05 * q), 40, 2.4)
    return up


def night(house=(-1.6, 9.0)):
    """Moonlit fields, a dry-stone wall, bare trees and the farmhouse with one lit window."""
    world((0.035, 0.06, 0.15), 0.75)
    light("SUN", (-4, 3, 7), 2.3, (0.50, 0.65, 1.0), 0.05, (0, 0, 0))
    light("AREA", (2.5, -4, 4), 150, (0.45, 0.58, 1.0), 4, (0, 0, 0.6))
    R = random.Random(4)
    n, L = 90, 30.0
    hz = lambda x, y: 0.06 * math.sin(x * 1.3 + y * 0.7) * min(1, abs(y + 0.3) / 1.2) + (0.05 * max(0, y - 2.5)) + 0.25 * math.sin(x * 0.35 + 1) * max(0, min(1, (y - 3) / 4))  # noqa: E731
    vs = [((i / n - 0.5) * L, (j / n) * L - 7, hz((i / n - 0.5) * L, (j / n) * L - 7)) for j in range(n + 1) for i in range(n + 1)]
    me = bpy.data.meshes.new("g")
    me.from_pydata(vs, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)])
    link("ground", me, mat((0.085, 0.125, 0.055)))
    box((0, -0.15, -0.045), (30, 1.15, 0.12), mat((0.17, 0.115, 0.07)), 0.05)
    tuft = mat((0.13, 0.17, 0.06))
    for _ in range(150):
        x, y = R.uniform(-7, 7), R.choice((R.uniform(-2.2, -0.85), R.uniform(0.5, 2.2), R.uniform(2.6, 6)))
        for d in (-0.4, 0, 0.4):
            Limb(0.014, 0.003, tuft, caps=(False, False)).set((x, y, hz(x, y)), (x + d * 0.12, y, hz(x, y) + R.uniform(0.08, 0.17)))
    hx, hy = house
    hs = empty((hx, hy, hz(hx, hy)))
    box((0, 0, 0.95), (3.1, 1.7, 2.2), mat((0.26, 0.23, 0.19)), 0.05, parent=hs)
    for s in (-1, 1):
        box((0, s * 0.52, 2.48), (3.4, 1.42, 0.12), mat((0.075, 0.06, 0.06)), 0.03, rot=(-s * 0.80, 0, 0), parent=hs)
    for s in (-1, 1):
        box((s * 1.38, 0, 2.9), (0.34, 0.5, 1.0), mat((0.22, 0.18, 0.15)), 0.03, parent=hs)
    glow = mat((1.0, 0.50, 0.12), emit=5)
    for x, z, on in ((-0.9, 0.7, 0), (0.85, 0.75, 1), (-0.9, 1.6, 1), (0.85, 1.6, 0)):
        box((x, -0.86, z), (0.42, 0.05, 0.5), glow if on else mat((0.04, 0.05, 0.08), rough=0.2), 0.01, parent=hs)
        box((x, -0.90, z), (0.035, 0.05, 0.5), mat(OAK), 0.005, parent=hs)
        box((x, -0.90, z), (0.42, 0.05, 0.035), mat(OAK), 0.005, parent=hs)
    box((0, -0.86, 0.5), (0.5, 0.06, 1.05), mat((0.10, 0.05, 0.03)), 0.02, parent=hs)
    bark = mat((0.055, 0.045, 0.045))
    for tx, ty, h in ((2.7, 5.4, 2.7), (-4.4, 6.3, 3.0), (4.6, 8.6, 3.0)):
        def grow(p, d, ln, r, depth):
            q = p + d * ln
            Limb(r, r * 0.62, bark).set(p, q)
            if depth:
                for _ in range(3):
                    nd = (d + V((R.uniform(-0.8, 0.8), R.uniform(-0.5, 0.5), R.uniform(0.0, 0.5)))).normalized()
                    grow(q, nd, ln * 0.68, r * 0.6, depth - 1)
        grow(V((tx, ty, hz(tx, ty) - 0.1)), UP, h * 0.36, 0.13, 3)
    ball((2.4, 26, 10.8), 0.95, mat((0.9, 0.93, 1.0), emit=2.6))
    star = mat((0.9, 0.93, 1), emit=4)
    for _ in range(130):
        ball((R.uniform(-13, 13), 28, R.uniform(4.5, 19)), R.uniform(0.018, 0.05), star)
    return hz


def wall(gap):
    """Dry-stone wall along x at y=0.95 with a wooden stile in the gap."""
    R = random.Random(9)
    for row in range(4):
        x = -7.0
        while x < 7:
            w = R.uniform(0.26, 0.5)
            if not (gap - 0.62 < x + w / 2 < gap + 0.62):
                g = R.uniform(0.16, 0.27)
                box((x + w / 2, 0.95 + R.uniform(-0.03, 0.03), 0.10 + row * 0.19), (w * 0.97, 0.34, 0.2), mat((g, g * 0.95, g * 0.9)), 0.07, rot=(0, R.uniform(-0.05, 0.05), 0))
            x += w
    w = mat((0.27, 0.165, 0.09), wood=True)
    for s in (-1, 1):
        box((gap + s * 0.62, 0.95, 0.55), (0.11, 0.13, 1.15), w, 0.02)
        box((gap + s * 0.44, 0.62, 0.21), (0.08, 0.32, 0.42), w, 0.02)
    box((gap, 0.62, 0.44), (1.28, 0.38, 0.07), w, 0.025)  # the step they sit on
    box((gap, 0.95, 0.88), (1.28, 0.10, 0.10), w, 0.025)
    box((gap, 0.95, 0.62), (1.28, 0.08, 0.09), w, 0.025)


def walk():
    """Two women hurry along the path by lantern light."""
    night(house=(-1.3, 8.6))
    wall(9)
    a, b = Woman((0.30, 0.10, 0.08), (0.13, 0.085, 0.07), 5), Woman((0.12, 0.19, 0.27), (0.08, 0.12, 0.10), 8)
    la = Lantern(13)

    def up(t):
        ph = t * 6.4
        x = -1.55 + 0.62 * t
        yaw = math.radians(72)
        q = math.sin(ph) * 0.05
        ha = a.pose((x + 0.42, -0.42, 0), yaw, t, walk=1, ph=ph, hands=[None, (0.30, -0.30 + q * 0.4, 1.02)], turn=-0.32, seed=1, lean=0.04)
        b.pose((x - 0.36, 0.08, 0), yaw, t, walk=1, ph=ph + 1.2, turn=-0.40 + 0.25 * math.sin(t * 1.2), talk=seg(t, 1.2, 1.6) * (1 - seg(t, 2.8, 3.2)), seed=4)
        la.set(ha[1], t, 0.16 * math.sin(ph))
        q = t / args.secs
        cam((x + 0.75 + 0.5 * q, -3.6 + 0.5 * q, 1.35), (x + 0.06 + 0.1 * q, 0, 0.93), 33, 3.2)
    return up


def stile():
    """They reach the stile, sit down on the step, put the lantern down and settle in to talk. cue: sat, talk."""
    night(house=(-2.0, 8.6))
    wall(0)
    sat, talk = (args.cue + [2.0, 3.2])[:2] if args.cue else (2.0, 3.2)
    a, b = Woman((0.30, 0.10, 0.08), (0.13, 0.085, 0.07), 5), Woman((0.12, 0.19, 0.27), (0.08, 0.12, 0.10), 8)
    la = Lantern(15)

    def up(t):
        w = 1 - seg(t, sat - 1.3, sat - 0.9)
        ph = 6.4 * min(t, sat - 1.0)
        s1, s2 = seg(t, sat - 0.75, sat), seg(t, sat - 0.45, sat + 0.35)
        ax = hold(t, (0, -0.55), (sat - 1.0, 0.30))
        bx = hold(t, (0, -1.30), (sat - 0.8, -0.30))
        ay, by = hold(t, (0, -0.25), (sat - 1.0, 0.18), (sat, 0.42)), hold(t, (0, -0.1), (sat - 0.7, 0.18), (sat + 0.35, 0.42))
        yw = lambda k: math.radians(75) * (1 - k)  # noqa: E731
        ka, kb = seg(t, sat - 1.3, sat - 0.7), seg(t, sat - 1.1, sat - 0.4)
        down = seg(t, sat + 0.15, sat + 0.8)
        g1 = seg(t, talk, talk + 0.4)
        wave = g1 * math.sin((t - talk) * 5.0)
        lan = (0.30 + 0.05 * down, -0.32 - 0.05 * down, 1.02 * (1 - down) + 0.42 * down)
        after = seg(t, sat + 0.8, sat + 1.2)
        rh = tuple(p + (q - p) * after for p, q in zip(lan, (0.16, -0.36, 0.70)))
        lh = (-0.24 - 0.10 * g1, -0.30 - 0.06 * g1, 0.68 + g1 * (0.20 + 0.09 * wave)) if s1 > 0.5 else None
        ha = a.pose((ax, ay, 0), yw(ka), t, sit=s1, walk=w, ph=ph, hands=[lh, rh], turn=(-0.32 * (1 - ka)) + 0.72 * -seg(t, sat, sat + 0.5), talk=g1 * (1 - seg(t, talk + 2.2, talk + 2.5)), shake=0.8 * g1 * (1 - seg(t, talk + 1.4, talk + 1.8)), seed=1)
        b2 = seg(t, talk + 2.0, talk + 2.5)
        b.pose((bx, by, 0), yw(kb), t, sit=s2, walk=w * 1.0, ph=ph + 1.2, hands=[(-0.16, -0.36, 0.70), (0.14, -0.38 - 0.05 * b2, 0.70 + 0.14 * b2)] if s2 > 0.5 else None,
               turn=0.68 * seg(t, sat, sat + 0.6), nod=0.10 * math.sin(t * 6) * seg(t, talk + 1.0, talk + 1.3) + 0.25 * b2, talk=b2, seed=4)
        if down < 1:
            la.set(ha[1], t, 0.12 * w * math.sin(ph))
            la.low = V(la.e.location)
        else:
            la.set((0.36 + ax - 0.0, ay - 0.37, 0.37), t, 0)
        q = ease(t / args.secs)
        cam((0.75 - 0.55 * q, -4.0 + 1.35 * q, 1.35 - 0.05 * q), (0.0, 0.3, 0.92 - 0.12 * q), 33, 3.2)
    return up


def desk_top(z=0.78):
    box((0, 0, z - 0.04), (1.9, 0.95, 0.08), mat((0.27, 0.135, 0.06), wood=True), 0.02)
    for x in (-0.85, 0.85):
        for y in (-0.38, 0.38):
            box((x, y, z / 2 - 0.05), (0.09, 0.09, z), mat((0.20, 0.10, 0.045), wood=True), 0.02)


def books(x, y, z, n, seed):
    R = random.Random(seed)
    for i in range(n):
        h = R.uniform(0.045, 0.075)
        c = R.choice(((0.30, 0.07, 0.05), (0.09, 0.17, 0.12), (0.22, 0.13, 0.05), (0.08, 0.11, 0.22)))
        r = R.uniform(-0.25, 0.25)
        box((x, y, z + h / 2), (0.30, 0.22, h), mat(c), 0.012, rot=(0, 0, r))
        box((x, y - 0.006, z + h / 2), (0.285, 0.215, h * 0.72), mat(CREAM), 0.004, rot=(0, 0, r))
        z += h


def study():
    """Newton at his desk by candlelight, writing the draft."""
    world((0.05, 0.055, 0.09), 0.6)
    room(wall=(0.10, 0.12, 0.10))
    for r in range(3):  # bookshelf
        box((0.1, 1.55, 1.35 + r * 0.42), (2.3, 0.34, 0.05), mat(OAK, wood=True), 0.01)
        R, x = random.Random(r), -0.98
        while x < 1.15:
            w, h = R.uniform(0.05, 0.10), R.uniform(0.24, 0.34)
            c = R.choice(((0.28, 0.07, 0.05), (0.09, 0.16, 0.11), (0.24, 0.14, 0.05), (0.09, 0.11, 0.20), (0.30, 0.22, 0.12)))
            box((x + w / 2, 1.48, 1.375 + r * 0.42 + h / 2), (w * 0.93, 0.22, h), mat(c), 0.012)
            x += w
    light("AREA", (-2.0, -1.8, 2.8), 26, (0.45, 0.58, 1.0), 1.4, (0, 0.2, 0.9))
    light("AREA", (1.6, -2.2, 2.0), 24, (1.0, 0.72, 0.45), 1.2, (0, 0.2, 1.0))
    desk_top()
    books(-0.70, 0.14, 0.78, 4, 3)
    c = Candle((0.60, 0.12, 0.78), h=0.20, power=17)
    pg = box((0.02, -0.20, 0.785), (0.40, 0.46, 0.006), mat((0.84, 0.77, 0.61)), 0.002, rot=(0, 0, -0.08))
    ink = mat((0.10, 0.06, 0.04))
    ls = [Limb(0.0035, 0.0035, ink, parent=pg) for _ in range(9)]
    lathe([(0, 0), (0.055, 0), (0.06, 0.05), (0.03, 0.07), (0.032, 0.085), (0.0, 0.08)], mat((0.05, 0.07, 0.10), rough=0.25), loc=(0.36, -0.12, 0.78))
    n = Newton()
    n.r.location = (0, 0.62, 0.70)
    quill = empty()
    Limb(0.007, 0.004, mat(CREAM), parent=quill).set((0, 0, 0), (0.06, 0.05, 0.22))
    fe = ball((0.085, 0.07, 0.30), 0.10, mat((0.86, 0.84, 0.78)), sc=(0.28, 0.10, 1.25), parent=quill)
    fe.rotation_euler = (-0.2, 0.28, 0.6)
    look = args.cue[0] if args.cue else 99

    def up(t):
        bpy.context.view_layer.update()
        c.set(t)
        line = min(8, int(t / 0.85))
        u = (t % 0.85) / 0.85
        for i, l in enumerate(ls):
            y = 0.17 - i * 0.04
            k = 1 if i < line else u if i == line else 0.0
            wob = 0.004 * math.sin(i * 5)
            l.set((-0.15, y, 0.006), (-0.15 + max(0.002, 0.29 * k * (0.8 + 0.2 * math.cos(i * 3))), y + wob, 0.006))
            l.o.hide_render = l.a.hide_render = l.b.hide_render = k <= 0
        tip = pg.matrix_world @ V((-0.15 + 0.27 * u, 0.17 - line * 0.04, 0.008 + 0.02 * (u > 0.93)))
        pz = seg(t, look, look + 0.5)
        tip = tip + V((0.05, 0.02, 0.10)) * pz
        quill.location = tip + V((0, 0, 0.004 * math.sin(t * 40) * (1 - pz)))
        quill.rotation_euler = (0.1 * math.sin(t * 13) * (1 - pz), 0.08 * math.sin(t * 11) * (1 - pz), 0)
        hw = tip + V((0.022, 0.05, 0.055))
        inv = n.r.matrix_world.inverted()
        n.pose(t, [tuple(inv @ V((-0.24, 0.0, 0.83))), tuple(inv @ hw)], turn=0.10 * (1 - pz) - 0.0 * pz, nod=0.34 * (1 - pz) - 0.02 * pz, lean=0.20 - 0.10 * pz, brow=1.3 * pz)
        q = ease(t / args.secs)
        cam((-0.55 + 0.42 * q, -2.75 + 0.5 * q, 1.62 - 0.05 * q), (0.02, 0.2, 1.10), 42, 2.6)
    return up


def tiles(days, z=0.0, w=0.30, m=CREAM):
    """A row of clay day tiles along x; returns the x of each label."""
    xs = {}
    for i, (lab, col) in enumerate(days):
        x = i * (w + 0.035)
        box((x, 0, z + 0.03), (w, 0.36, 0.06), mat(col), 0.02)
        text(lab, (x, 0.0, z + 0.064), 0.17, mat((0.12, 0.05, 0.035)), rot=(0, 0, 0))
        xs[lab] = x
    return xs


def holly(parent):
    """Christmas, as a token: a round pudding-dark base with holly on top."""
    g = mat((0.05, 0.26, 0.085))
    lathe([(0, 0), (0.115, 0), (0.12, 0.02), (0.11, 0.045), (0, 0.05)], mat((0.55, 0.06, 0.045)), parent=parent)
    for a in (0.5, 2.6, 4.7):
        for k in range(4):
            r = 0.035 + 0.026 * k
            ball((math.cos(a) * r, math.sin(a) * r, 0.075 + 0.006 * k), 0.036 - 0.006 * k, g, sc=(1, 1, 0.45), parent=parent)
    for a in (0, 2.1, 4.2):
        ball((0.026 * math.cos(a), 0.026 * math.sin(a), 0.105), 0.026, mat((0.75, 0.03, 0.03), rough=0.3), parent=parent)


class Hand:
    """A clay hand in a coat sleeve, coming in from the front of the frame; pinches what it carries."""

    def __init__(self):
        self.e = empty()
        sk, coat = mat(SKIN), mat((0.20, 0.085, 0.045))
        ball((0, -0.10, 0.12), 0.075, sk, sc=(1, 1.15, 0.75), parent=self.e)
        for x in (-0.045, -0.015, 0.018, 0.048):
            Limb(0.024, 0.019, sk, parent=self.e).set((x, -0.05, 0.135), (x * 0.8, 0.025, 0.12))
            Limb(0.019, 0.017, sk, parent=self.e).set((x * 0.8, 0.025, 0.12), (x * 0.6, 0.045, 0.065))
        Limb(0.026, 0.02, sk, parent=self.e).set((-0.06, -0.10, 0.10), (-0.03, -0.04, 0.05))
        torus((0, -0.19, 0.135), 0.075, 0.035, mat((0.86, 0.83, 0.76)), rot=(math.pi / 2 - 0.2, 0, 0), parent=self.e)
        Limb(0.10, 0.15, coat, parent=self.e).set((0, -0.22, 0.14), (0.05, -1.4, 0.42))


def move():
    """Christmas is lifted off DEC 25 and set down on JAN 1, then on JAN 2. cue: lift, down on 1, down on 2."""
    world((0.09, 0.07, 0.06), 0.8)
    box((1.6, 0, -0.05), (9, 4, 0.1), mat((0.24, 0.12, 0.055), wood=True), 0.01)
    light("AREA", (0.5, 1.6, 2.6), 46, (1.0, 0.74, 0.46), 1.2, (1.6, 0, 0))
    light("AREA", (3.6, -1.5, 2.2), 20, (0.55, 0.66, 1.0), 1.4, (1.6, 0, 0))
    d, j = (0.74, 0.66, 0.50), (0.52, 0.64, 0.66)
    xs = tiles([(str(n), d) for n in range(24, 32)] + [("1", j), ("2", j), ("3", j)])
    x25, x1, x2 = xs["25"], xs["1"], xs["2"]
    text("DEC", (x25, 0.33, 0.0), 0.20, mat((0.86, 0.76, 0.55)), rot=(0, 0, 0), depth=0.012)
    text("JAN", ((x1 + x2) / 2, 0.33, 0.0), 0.20, mat((0.62, 0.78, 0.82)), rot=(0, 0, 0), depth=0.012)
    c = Candle((x1 - 0.75, 0.72, 0.0), h=0.22, power=9)
    c2 = Candle((x25 + 0.75, 0.80, 0.0), h=0.16, power=7)
    tok = empty()
    holly(tok)
    h = Hand()
    lift, a, b = (args.cue + [1.0, 4.0, 6.5])[:3] if args.cue else (1.0, 4.0, 6.5)
    z0 = 0.075

    def up(t):
        c.set(t)
        c2.set(t + 3)
        x = hold(t, (lift, x25), (a - 0.25, x1), (b - 0.9, x1), (b - 0.2, x2))
        up_ = max(math.sin(math.pi * max(0, min(1, (t - lift) / (a - lift)))) ** 0.6 * 0.20, 0.10 * math.sin(math.pi * max(0, min(1, (t - b + 0.9) / 0.9))) ** 0.8)
        tok.location = (x, 0, z0 + up_)
        tok.rotation_euler = (0, 0.12 * math.sin(t * 3) * (up_ > 0.02), 0)
        hx = hold(t, (0, x25 - 0.25), (lift - 0.15, x25)) if t < lift else x
        away = hold(t, (0, 1.0), (lift - 0.15, 0.0), (b, 0.0), (b + 0.3, 0.0), (b + 1.2, 1.0))
        rest = seg(t, a, a + 0.35) * (1 - seg(t, b - 1.25, b - 0.95))
        h.e.location = (hx + 0.12 * away, -0.085 - 0.75 * away - 0.10 * rest, z0 + up_ + 0.03 + 0.10 * away + 0.10 * rest)
        cx = hold(t, (0, x25 + 0.10), (lift, x25 + 0.12), (a, x1 + 0.05), (args.secs, x1 + 0.17))
        cam((cx, -1.0, 1.62), (cx, -0.12, 0.0), 36, 3.5)
    return up


def spring():
    """Spring's first day (a daffodil) slides back along March from 21 to 11. cue: start, end."""
    world((0.42, 0.55, 0.72), 0.75)
    box((1.6, 0, -0.05), (12, 6, 0.1), mat((0.20, 0.36, 0.10)), 0.01)
    light("AREA", (0.2, 2.0, 3.2), 90, (1.0, 0.90, 0.72), 1.4, (1.6, 0, 0))
    xs = tiles([(str(n), (0.78, 0.70, 0.54)) for n in range(10, 23)])
    R = random.Random(2)
    for _ in range(240):
        x, y = R.uniform(-1.4, 5.4), R.choice((R.uniform(0.3, 1.6), R.uniform(-0.95, -0.46)))
        Limb(0.012, 0.003, mat((0.16, 0.38, 0.08)), caps=(False, False)).set((x, y, 0), (x + R.uniform(-0.05, 0.05), y, R.uniform(0.06, 0.15)))
    for x in (xs["11"], xs["21"], xs["16"]):
        text("MARCH", (x, -0.36, 0.01), 0.17, mat((0.95, 0.92, 0.80)), rot=(0.35, 0, 0), depth=0.012)
    e = empty()
    lathe([(0, 0), (0.10, 0), (0.105, 0.03), (0.05, 0.06), (0, 0.065)], mat((0.20, 0.10, 0.05)), parent=e)
    Limb(0.016, 0.013, mat((0.12, 0.36, 0.07)), parent=e).set((0, 0, 0.05), (0, -0.01, 0.40))
    for s in (-1, 1):
        ball((s * 0.05, 0.0, 0.17), 0.13, mat((0.12, 0.36, 0.07)), sc=(0.13, 0.2, 1), rot=(0, s * 0.3, 0), parent=e)
    fl = empty((0, -0.02, 0.43), parent=e)
    fl.rotation_euler = (0.75, 0, 0)
    for k in range(6):
        a = k / 6 * math.tau
        ball((0.085 * math.cos(a), 0.085 * math.sin(a), 0), 0.065, mat((0.95, 0.72, 0.06)), sc=(1.25, 0.72, 0.28), rot=(0, 0, a), parent=fl)
    lathe([(0.02, 0.0), (0.045, 0.02), (0.05, 0.07), (0.066, 0.095), (0.05, 0.085), (0.03, 0.02)], mat((0.95, 0.38, 0.03)), parent=fl)
    a, b = (args.cue + [1.0, 4.0])[:2] if args.cue else (1.0, 4.0)

    def up(t):
        k = max(0.0, min(1.0, (t - a) / (b - a))) * 10
        i = min(9, int(k))
        u = seg(k - i, 0.12, 0.9) if k < 10 else 1
        x = xs["21"] + (xs["11"] - xs["21"]) * (i + u) / 10
        hop = math.sin(math.pi * u) * 0.10 if 0 < k < 10 else 0
        e.location = (x, 0.02, 0.062 + hop)
        e.rotation_euler = (0, -0.22 * math.sin(math.pi * u) * (0 < k < 10) + 0.05 * math.sin(t * 2.2), 0)
        fl.scale = (1 + 0.04 * math.sin(t * 3),) * 3
        cx = hold(t, (0, xs["21"] - 0.12), (a, xs["21"] - 0.15), (b, xs["11"] + 0.12), (args.secs, xs["11"] + 0.08))
        cam((cx + 0.15, -1.75, 1.35), (cx, 0.05, 0.20), 34, 4)
    return up


def pages(month, first, last):
    """A tear-off block on a wall: the days between first and last tear away. cue: start, end."""
    world((0.10, 0.08, 0.07), 0.9)
    room(wall=(0.30, 0.13, 0.085) if month == "OCT" else (0.10, 0.19, 0.22), depth=0.12)
    light("AREA", (-1.4, -2.2, 2.9), 60, (1.0, 0.80, 0.55), 1.0, (0, 0, 1.4))
    light("AREA", (2.0, -2.0, 1.4), 16, (0.55, 0.66, 1.0), 1.4, (0, 0, 1.4))
    box((0, 0.02, 1.40), (0.98, 0.10, 1.30), mat((0.26, 0.13, 0.06), wood=True), 0.03)
    paper, red, ink = mat((0.86, 0.80, 0.66)), mat((0.62, 0.06, 0.05)), mat((0.10, 0.06, 0.05))
    box((0, -0.05, 1.36), (0.80, 0.07, 1.02), paper, 0.01)
    nums = [first, *range(first + 1, last), last]
    pg = []
    for i, n in enumerate(nums):
        e = empty((0, -0.092 - 0.004 * (len(nums) - i), 1.84))
        box((0, 0, -0.485), (0.80, 0.0035, 0.97), paper, 0.001, parent=e)
        box((0, -0.003, -0.13), (0.80, 0.003, 0.26), red, 0.001, parent=e)
        text(month, (0, -0.006, -0.13), 0.20, mat((0.92, 0.88, 0.78)), parent=e, depth=0.001)
        text(str(n), (0, -0.004, -0.60), 0.50, ink, parent=e, depth=0.001)
        pg.append(e)
    for x in (-0.25, 0.25):
        torus((x, -0.11, 1.87), 0.035, 0.010, mat(GOLD, rough=0.3), rot=(0, math.pi / 2, 0))
    a, b = (args.cue + [1.2, 3.2])[:2] if args.cue else (1.2, 3.2)
    R = random.Random(3)
    dirs = [(R.uniform(-1.0, 1.0), R.uniform(-0.55, -0.3), R.uniform(-0.5, 0.4), R.uniform(-2.0, 2.0)) for _ in pg]
    base = [V(e.location) for e in pg]

    def up(t):
        n = len(pg) - 1
        for i, e in enumerate(pg[:-1]):
            t0 = a + (b - a) * i / n
            u = max(0.0, t - t0)
            lift = seg(u, 0, 0.22)
            v = max(0.0, u - 0.14)
            dx, dy, dz, sp = dirs[i]
            e.location = base[i] + V((dx * v * 1.5, dy * v * 1.6, dz * v + 0.5 * v - 2.4 * v * v))
            e.rotation_euler = (-1.1 * lift - 1.3 * v, sp * v * 0.8, sp * v)
            hid = v > 1.5
            for ch in e.children:
                ch.hide_render = hid
        q = ease(t / args.secs)
        cam((0.42 - 0.34 * q, -2.75 + 0.35 * q, 1.52), (0.0, 0, 1.36), 40, 4)
    return up


def chest():
    """The plan goes into a box of papers and the lid comes down. cue: lid starts closing."""
    world((0.05, 0.055, 0.09), 0.6)
    light("AREA", (-1.6, -1.4, 2.4), 24, (0.45, 0.58, 1.0), 1.2, (0, 0, 0.2))
    light("AREA", (1.4, -1.2, 2.0), 26, (1.0, 0.72, 0.45), 1.0, (0, 0, 0.2))
    box((0, 0, -0.05), (6, 5, 0.1), mat((0.24, 0.12, 0.055), wood=True), 0.01)
    w = mat((0.33, 0.16, 0.07), wood=True)
    box((0, 0, 0.02), (1.0, 0.66, 0.04), w)
    for s in (-1, 1):
        box((0, s * 0.32, 0.18), (1.0, 0.045, 0.34), w)
        box((s * 0.49, 0, 0.18), (0.045, 0.66, 0.34), w)
        box((s * 0.36, -0.345, 0.18), (0.05, 0.02, 0.34), mat(GOLD, rough=0.35), 0.005)
    R = random.Random(6)
    ink = mat((0.10, 0.06, 0.04))

    def sheet(loc, rot, parent=None, tint=1.0):
        s = box(loc, (0.60, 0.44, 0.006), mat(tuple(c * tint for c in (0.84, 0.77, 0.61))), 0.002, rot=rot, parent=parent)
        for i in range(8):
            Limb(0.0032, 0.0032, ink, parent=s).set((-0.24, 0.16 - i * 0.043, 0.005), (-0.24 + R.uniform(0.32, 0.47), 0.16 - i * 0.043, 0.005))
        return s
    for i in range(9):
        sheet((R.uniform(-0.09, 0.09), R.uniform(-0.05, 0.05), 0.06 + i * 0.018), (R.uniform(-0.03, 0.03), R.uniform(-0.03, 0.03), R.uniform(-0.2, 0.2)), tint=R.uniform(0.75, 1))
    p = sheet((0, 0, 0.5), (0, 0, 0))
    lid = empty((0, 0.34, 0.355))
    box((0, -0.34, 0.03), (1.05, 0.72, 0.06), w, parent=lid)
    box((0, -0.70, -0.02), (0.10, 0.025, 0.12), mat(GOLD, rough=0.35), 0.01, parent=lid)
    c = Candle((0.80, 0.25, 0.0), h=0.24, power=15)
    h = Hand()
    cl = args.cue[0] if args.cue else 1.8

    def up(t):
        c.set(t)
        d = seg(t, 0.0, cl - 0.35)
        p.location = (0, -0.42 * (1 - d) + 0.0, 0.62 - 0.37 * d)
        p.rotation_euler = (0.25 * (1 - d), 0.05 * math.sin(t * 4) * (1 - d), -0.10 * (1 - d) + 0.05)
        off = seg(t, cl - 0.35, cl + 0.25)
        h.e.location = V(p.location) + V((0.05, -0.24 - 0.9 * off, 0.0 + 0.25 * off))
        k = max(0.0, min(1.0, (t - cl) / 0.95))
        ang = -1.75 * (1 - k * k) - 0.05 * math.sin(math.pi * min(1, max(0, (t - cl - 0.95) / 0.25)))
        lid.rotation_euler = (min(0, ang), 0, 0)
        q = ease(t / args.secs)
        cam((-0.35 + 0.3 * q, -2.0 + 0.25 * q, 1.65), (0.03, 0.05, 0.24), 38, 3.5)
    return up


def birthday():
    """Newton between two date blocks, DEC 25 and JAN 4, looking from one to the other. cue: first, second, ask."""
    world((0.09, 0.075, 0.10), 0.8)
    room(wall=(0.13, 0.17, 0.27), depth=1.3)
    light("AREA", (-1.7, -2.2, 2.9), 58, (1.0, 0.78, 0.52), 1.1, (0, 0, 0.9))
    light("AREA", (2.2, -1.8, 1.8), 22, (0.5, 0.63, 1.0), 1.4, (0, 0, 0.9))
    a, b, ask = (args.cue + [2.4, 3.8, 5.0])[:3] if args.cue else (2.4, 3.8, 5.0)
    n = Newton(scale=1.0, legs=True)
    n.r.location = (0, 0.25, 0.71)
    blocks = []
    for s, mo, d, c in ((-1, "DEC", "25", (0.62, 0.06, 0.05)), (1, "JAN", "4", (0.06, 0.25, 0.42))):
        e = empty((s * 0.46, -0.36, 0))
        lathe([(0, 0.34), (0.17, 0.34), (0.18, 0.30), (0.08, 0.26), (0.07, 0.05), (0.15, 0.0), (0, 0)], mat(OAK), loc=(s * 0.46, -0.36, 0))
        box((0, 0, 0.60), (0.46, 0.14, 0.50), mat((0.86, 0.80, 0.66)), 0.035, parent=e)
        box((0, -0.006, 0.775), (0.462, 0.14, 0.155), mat(c), 0.03, parent=e)
        text(mo, (0, -0.082, 0.775), 0.115, mat((0.92, 0.88, 0.78)), parent=e, depth=0.004)
        text(d, (0, -0.076, 0.525), 0.27, mat((0.10, 0.06, 0.05)), parent=e, depth=0.004)
        blocks.append(e)

    def up(t):
        turn = hold(t, (0, 0.0), (a - 0.3, 0.0), (a + 0.1, -0.62), (b - 0.3, -0.62), (b + 0.15, 0.62), (ask - 0.2, 0.62), (ask + 0.3, 0.0),
                    (ask + 1.4, 0.0), (ask + 1.8, -0.5), (ask + 2.5, -0.5), (ask + 3.0, 0.5), (ask + 3.7, 0.5), (ask + 4.2, 0.0))
        pl, pr = seg(t, a - 0.35, a + 0.05) * (1 - seg(t, b - 0.3, b)), seg(t, b - 0.35, b + 0.05) * (1 - seg(t, ask - 0.2, ask + 0.2))
        sh = seg(t, ask, ask + 0.5)  # both hands turned up: which one?
        weigh = sh * 0.05 * math.sin((t - ask) * 2.4)
        L = V((-0.36, -0.06, -0.02)).lerp(V((-0.44, -0.42, 0.30)), pl).lerp(V((-0.42, -0.34, 0.24 + weigh)), sh)
        R_ = V((0.36, -0.06, -0.02)).lerp(V((0.44, -0.42, 0.30)), pr).lerp(V((0.42, -0.34, 0.24 - weigh)), sh)
        n.pose(t, [tuple(L), tuple(R_)], turn=turn, nod=0.16 * abs(turn), brow=1.2 * max(pl, pr, sh), smile=1.4)
        for e, k0 in zip(blocks, (a, b)):
            j = max(0.0, t - k0)
            e.location.z = 0.10 * abs(math.sin(j * 7)) * math.exp(-j * 3.2) if t > k0 else 0
            e.rotation_euler = (0, 0, 0.06 * math.sin(t * 1.2 + k0) )
        q = ease(t / args.secs)
        cam((0.10 - 0.1 * q, -3.25 + 0.4 * q, 1.40), (0.0, 0, 0.86), 42, 4)
    return up


def caesar():
    """A marble bust in a laurel wreath, and a clock whose long hand overruns by eleven minutes. cue: start, end."""
    world((0.10, 0.09, 0.09), 0.9)
    box((0, 1.0, 1.4), (9, 0.1, 4.5), mat((0.33, 0.10, 0.07)), 0.01)
    box((0, -0.8, 0.35), (6, 3.4, 0.1), mat((0.50, 0.44, 0.36)), 0.03)
    light("AREA", (-1.6, -2.2, 2.9), 62, (1.0, 0.82, 0.60), 0.9, (0, 0, 1.2))
    light("AREA", (2.0, -1.6, 1.6), 20, (0.55, 0.66, 1.0), 1.4, (0, 0, 1.2))
    st, gold = mat((0.74, 0.71, 0.65), rough=0.45), mat(GOLD, rough=0.35)
    g = empty((-0.36, 0.0, 0.40))
    lathe([(0, 0), (0.19, 0), (0.19, 0.05), (0.13, 0.08), (0.11, 0.20), (0.15, 0.25), (0, 0.25)], st, parent=g)
    lathe([(0.10, 0.24), (0.25, 0.33), (0.30, 0.45), (0.25, 0.56), (0.12, 0.62), (0.10, 0.74)], st, sc=(1, 0.68, 1), parent=g)
    for k in range(5):  # folds of a toga over one shoulder
        torus((0.02, -0.02, 0.44 + k * 0.022), 0.25 - 0.012 * k, 0.02, st, rot=(0.12, 0.42, 0), sc=(1, 0.72, 1), parent=g)
    h = empty((0, 0, 0.86), parent=g)
    r = 0.185
    ball((0, 0, 0), r, st, sc=(0.93, 0.98, 1.14), parent=h)
    ball((0, -0.185, -0.015), 0.034, st, sc=(0.8, 1, 1.7), parent=h)
    for s in (-1, 1):
        ball((s * 0.062, -0.160, 0.035), 0.025, st, sc=(1.25, 0.6, 0.8), parent=h)
        torus((s * 0.064, -0.160, 0.060), 0.032, 0.008, st, rot=(math.pi / 2, 0, 0), arc=math.pi, sc=(1, 0.5, 1), parent=h)
        ball((s * 0.176, 0.01, 0.0), 0.036, st, sc=(0.5, 0.9, 1.3), parent=h)
    ball((0, -0.170, -0.092), 0.030, st, sc=(1.5, 0.45, 0.32), parent=h)
    ball((0, -0.150, -0.165), 0.050, st, sc=(1.1, 0.7, 0.7), parent=h)
    ball((0, 0.02, 0.06), r * 1.02, st, sc=(0.95, 0.98, 1.08), parent=h)
    R = random.Random(5)
    for i in range(34):
        a_ = math.radians(-205 + 230 * i / 33 + 0)
        ball((math.cos(a_) * 0.182, math.sin(a_) * -0.182 * -1.0, 0.115 + R.uniform(-0.012, 0.012)), 0.040, gold, sc=(1.25, 0.35, 0.55), rot=(R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5), a_ + math.pi / 2 + 0.4), parent=h)
    h.rotation_euler = (0, 0, 0.28)
    ck = empty((0.40, -0.10, 0.80))
    lathe([(0, 0), (0.33, 0), (0.355, 0.02), (0.355, 0.10), (0, 0.10)], mat((0.30, 0.15, 0.065), wood=True), parent=ck).rotation_euler = (math.pi / 2, 0, 0)
    lathe([(0, 0), (0.30, 0), (0.30, 0.012), (0, 0.012)], mat((0.86, 0.80, 0.66)), loc=(0, -0.10, 0), parent=ck).rotation_euler = (math.pi / 2, 0, 0)
    ink = mat((0.10, 0.06, 0.05))
    at = lambda m_, q, y=-0.118: (q * math.sin(m_ / 60 * math.tau), y, q * math.cos(m_ / 60 * math.tau))  # noqa: E731
    for m_ in range(60):
        Limb(0.007 if m_ % 5 == 0 else 0.0028, 0.007 if m_ % 5 == 0 else 0.0028, ink, parent=ck).set(at(m_, 0.245 if m_ % 5 == 0 else 0.262), at(m_, 0.275))
    Limb(0.013, 0.009, ink, parent=ck).set((0, -0.128, 0), at(0, 0.15, -0.128))
    red = mat((0.70, 0.06, 0.04))
    hand = Limb(0.011, 0.006, red, parent=ck)
    ball((0, -0.135, 0), 0.022, red, parent=ck)
    dots = [ball(at(q, 0.262, -0.125), 0.0155, red, sc=(1, 0.5, 1), parent=ck) for q in range(1, 12)]
    for s in (-1, 1):
        ball((s * 0.20, 0.0, -0.335), 0.055, mat(GOLD, rough=0.35), parent=ck)
    a, b = (args.cue + [2.5, 4.0])[:2] if args.cue else (2.5, 4.0)

    def up(t):
        m_ = 60 * seg(t, 0.1, a - 0.25) + 11 * seg(t, a, b)  # once round, then eleven too many
        hand.set((0, -0.135, 0), at(m_, 0.235, -0.135))
        for i, d in enumerate(dots):
            d.hide_render = m_ < 60 + i + 0.7
        q = ease(t / args.secs)
        cam((-0.30 + 0.42 * q, -2.75 + 0.45 * q, 1.32), (-0.04 + 0.12 * q, 0, 0.88), 40, 4)
    return up


SHOTS = {"caesar": caesar, "cradle": cradle, "walk": walk, "stile": stile, "study": study, "move": move, "spring": spring, "chest": chest, "birthday": birthday,
         "oct": lambda: pages("OCT", 4, 15), "sept": lambda: pages("SEPT", 2, 14)}

setup()
update = SHOTS[args.shot]()
os.makedirs(args.out, exist_ok=True)
S.render.fps = FPS
total = math.ceil(args.secs * FPS) + 1
for fr in args.only or range(1, total + 1):
    out = f"{args.out}/{fr:04d}.jpg"
    if os.path.exists(out) and not args.only:
        continue  # a stopped run picks up where it was
    update((fr - 1) / FPS)
    S.render.filepath = out
    bpy.ops.render.render(write_still=True)
