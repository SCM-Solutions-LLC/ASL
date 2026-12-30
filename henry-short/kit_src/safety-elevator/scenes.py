"""The shots of the safety-elevator short, in clay. Each returns frame(t), t in seconds from the start of its own shot.
  python scenes.py --shot hook --out /tmp/x.jpg --at 2 [--pct 50] [--samples 16]
  python scenes.py --shot hook --out /tmp/frames --clip 0 5.2 --pct 57 --samples 8     (a stopped run carries on)
  python scenes.py --shot hook --out - --fast --clip 0 5                                (numbers for sliding and jerks, no picture)
What is recorded and what is invented is listed in script/safety-elevator.txt."""
import argparse
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403
from kit import A, FPS, S, Car, Trek, Walk, Puppet, Rope, blink, box, camera, capsule, clay, co, crate, crowd, egg, glow, hall, keys, lamp, merge, mesh, planted, platform, rails, react, rot, rz, setup, spring, stance, tube, wob, wood, world  # noqa: E402

IDLE = {"L": (0.25, -0.07, 0.75), "R": (-0.25, -0.07, 0.75)}


def k_(v):
    """A constant, or (time, value) keys."""
    return v if isinstance(v, (list, tuple)) and v and isinstance(v[0], tuple) else ((0, v),)


def play(p, t, at, yaw=0.0, sd=1.0, L=None, R=None, head=(0, 0, 0), face=None, gaze=(0, 0), lean=(0, 0), crouch=0.0, twist=0.0, grip=None, poles=None, feet=None, f=1.5, z=0.6, toe=None, arms=0.0, wrist=0.0):
    """One actor standing at `at`. Everything can be keyed; arms are springs, eyes and head are eased, breath and sway never stop."""
    k, at = p.size, A(at, float)
    sh = (0.014 * wob(t, sd, 0.8), 0.010 * wob(t, sd + 5, 0.7), -0.012 + 0.006 * wob(t, sd + 2, 0.9) - float(keys(t, *k_(crouch))))
    b, ft = planted(at, yaw, k, sh, feet or stance(at, yaw, k))
    hands = {s: spring(t, *k_(v if v is not None else IDLE[s]), f=f, z=z) + 0.007 * A([wob(t, sd + 7), wob(t, sd + 8), wob(t, sd + 9)]) for s, v in (("L", L), ("R", R))}
    fc = {n: float(keys(t, *k_(v))) for n, v in (face or dict(smile=0.3)).items()}
    hands["L"], hands["R"] = hands["L"] + A([0, 0.16 * arms, 0.03 * abs(arms)]), hands["R"] + A([0, -0.16 * arms, 0.03 * abs(arms)])
    g = {s: (hands[s] if c is None else c, ax) for s, (c, ax) in (grip or {}).items()}
    for s, c, w in [(s, c, 0.075) for s, (c, _) in g.items()] + ([(s, hands[s], wrist) for s in "LR"] if wrist else []):  # the wrist sits behind the fist, towards the shoulder
        d = c - A([0.17 if s == "L" else -0.17, 0, 1.18])
        hands[s] = c - d / np.linalg.norm(d) * w
    p.pose(b, yaw, keys(t, *k_(lean)) + 0.012 * A([wob(t, sd + 1, 0.8), wob(t, sd + 3, 0.8)]), hands, poles or {}, ft, keys(t, *k_(head)) + 0.018 * A([wob(t, sd + 3, 0.6), wob(t, sd + 4, 0.7), wob(t, sd + 6, 0.6)]), fc, blink(t, sd), keys(t, *k_(gaze)), g, float(keys(t, *k_(twist))) - 0.08 * arms, swing=(0.02 * wob(t - 0.2, sd), 0.02 * wob(t - 0.2, sd + 1)), toe=toe)
    return hands


def inventor(hat=None):
    return Puppet(3, "m", "fair", "crop", (0.055, 0.028, 0.014), (0.022, 0.034, 0.075), (0.30, 0.004, 0.010), (0.085, 0.070, 0.060), hat, beard=True, size=1.08)


def worker(i):
    c = [((0.16, 0.075, 0.030), (0.10, 0.20, 0.22), "quiff", (0.20, 0.09, 0.03), "fair", False), ((0.045, 0.085, 0.050), (0.55, 0.36, 0.10), "curls", (0.03, 0.02, 0.015), "brown", True), ((0.09, 0.09, 0.10), (0.34, 0.33, 0.30), "part", (0.32, 0.17, 0.06), "fair", False)][i]
    return Puppet(60 + i, "m", c[4], c[2], c[3], c[0], c[1], (0.11, 0.085, 0.065), None, beard=c[5], size=(1.0, 1.05, 0.97)[i])


def factory(loft=True):
    """A plank workshop with a loft behind the hoist and big daylight windows."""
    wall, beam, floor = clay("wall", (0.36, 0.185, 0.075), 0.85, 0.35, 2, True), wood("beam", (0.17, 0.070, 0.028)), wood("floorw", (0.30, 0.165, 0.080), 1)
    for i in range(13):
        box((-3.9 + 0.65 * i, 3.6, 4.2), (0.645, 0.12, 9.0), wall, 0.03)
    for i in range(17):
        box((-4.2 + 0.52 * i, 0, -0.06), (0.50, 9.5, 0.12), floor, 0.02)
    sky = glow((0.30, 0.62, 1.0), 1.25)
    for x in (-2.55, 0.0, 2.55):
        for z in (1.75, 4.45):
            box((x, 3.52, z), (1.15, 0.04, 1.25), sky, 0.02)
            for a in (-0.60, 0.0, 0.60):
                box((x + a, 3.46, z), (0.07, 0.08, 1.34), beam)
            for a in (-0.65, 0.0, 0.65):
                box((x, 3.46, z + a), (1.27, 0.08, 0.07), beam)
    if loft:
        for i in range(10):
            box((-4.05 + 0.9 * i, 2.35, 3.02), (0.88, 2.4, 0.09), floor, 0.02)
        box((0, 1.16, 2.93), (9.2, 0.16, 0.24), beam)
        for x in (-3.3, -1.55, 1.55, 3.3):
            box((x, 1.18, 1.42), (0.17, 0.17, 2.85), beam)
        for x in (-3.3, -1.55, 1.55, 3.3):
            box((x, 1.18, 3.5), (0.09, 0.09, 0.95), beam)
        for s in (-1, 1):
            box((s * 2.45, 1.18, 3.95), (1.9, 0.10, 0.08), beam)
    world((0.55, 0.62, 0.75), 0.42)
    lamp("AREA", (-3.4, -4.6, 6.2), 620, (1.0, 0.86, 0.66), 2.4, (0.2, 0, 1.8))
    lamp("AREA", (3.8, -2.6, 4.0), 190, (0.55, 0.75, 1.0), 2.2, (0, 0, 1.6))
    lamp("AREA", (0, 2.9, 5.6), 260, (0.75, 0.88, 1.0), 2.0, (0, 0, 2.4))


def group(fn, *a):
    """Everything fn makes, tied to one handle."""
    was = set(bpy.data.objects)
    fn(*a)
    e = bpy.data.objects.new("group", None)
    S.collection.objects.link(e)
    for o in set(bpy.data.objects) - was - {e}:
        if o.parent is None:
            o.parent = e
    return e


class Machine:
    """A heavy iron machine: a flywheel on a cast bed with a brass cylinder. The wheel turns about y through its hub."""

    def __init__(self):
        green, brass, dark = clay("cast", (0.022, 0.135, 0.105), 0.42, 0.3), clay("brass", (0.62, 0.34, 0.07), 0.35, 0.2), clay("iron2", (0.05, 0.05, 0.058), 0.45, 0.3)

        def body():
            box((0, 0, 0.10), (1.24, 0.62, 0.20), green, 0.04)
            box((0.40, 0, 0.36), (0.34, 0.46, 0.36), green, 0.05)
            tube([(0.40, 0, 0.50), (0.40, 0, 0.92)], 0.15, brass, 24)
            tube([(0.40, 0, 0.92), (0.40, 0, 0.97)], 0.18, dark, 24)
            for y in (-0.22, 0.22):
                tube([(-0.42, y, 0.18), (-0.20, y, 0.62)], 0.055, green)
                tube([(0.02, y, 0.18), (-0.20, y, 0.62)], 0.055, green)
            for x in (-0.55, 0.55):
                for y in (-0.25, 0.25):
                    mesh("bolt", *egg((x, y, 0.21), (0.035, 0.035, 0.025)), brass)

        def wheel():
            r = 0.47
            c = [(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, math.tau, 33)]
            tube(c, 0.062, clay("wheel", (0.42, 0.035, 0.022), 0.45, 0.3), 14)
            for a in np.arange(6) * math.tau / 6:
                tube([(0, 0, 0), (r * math.cos(a), 0, r * math.sin(a))], 0.030, dark, 10)
            mesh("hub", *egg((0, 0, 0), (0.095, 0.13, 0.095)), brass)
        self.b, self.w = group(body), group(wheel)
        self.set((0, 0, 0))

    def set(self, at, tilt=0.0, turn=0.0, wheel=None):
        at = A(at, float)
        self.b.location, self.b.rotation_euler = at, (0, tilt, 0)
        h = at + rot("Y", tilt) @ A([-0.20, -0.36, 0.64])
        self.w.location, self.w.rotation_euler = (h if wheel is None else wheel), (0, turn, 0)


class Puffs:
    """Dust as balls of cotton clay that swell and shrink away."""

    def __init__(self, c, n=14, seed=2, size=0.20):
        R = np.random.default_rng(seed)
        m = clay("cotton", (0.85, 0.80, 0.70), 0.95, 0.10)
        self.b = []
        for i in range(n):
            a = R.uniform(-0.25, math.pi + 0.25)
            o = mesh("puff", *egg((0, 0, 0), (1, 0.9, 0.85)), m)
            self.b.append((o, A(c, float), A([math.cos(a) * R.uniform(0.7, 1.35), -R.uniform(0.2, 0.9), 0.12 + 0.50 * abs(math.sin(a)) * R.random()]), R.uniform(0.6, 1.3) * size, R.uniform(0, 0.12)))

    def set(self, t):
        for o, c, d, r, w in self.b:
            u = t - w
            o.location = c + d * (1 - math.exp(-3.2 * max(0, u)))
            o.scale = (max(1e-4, r * float(keys(u, (0, 0), (0.22, 1), (1.6, 0)))),) * 3


def pulley(z, y=0.0, x=0.0, beam=True):
    dark, iron = wood("gantry", DARK), clay("iron3", (0.05, 0.05, 0.058), 0.42, 0.25)
    if beam:
        box((x + 0.35, y, z + 0.42), (4.2, 0.22, 0.24), dark)
    r = [(x + 0.24 * math.cos(a), y, z + 0.24 * math.sin(a)) for a in np.linspace(0, math.tau, 25)]
    tube(r, 0.05, iron, 12)
    mesh("hub", *egg((x, y, z), (0.20, 0.05, 0.20)), wood("sheave", OAK_))
    tube([(x, y - 0.08, z), (x, y - 0.08, z + 0.34)], 0.035, iron)


OAK_ = (0.36, 0.150, 0.045)


# ---- the fair ------------------------------------------------------------------------------------------------------------
FAR = [(-2.55, 1.9, "m"), (-1.75, 2.3, "f"), (-0.95, 2.0, "m"), (-0.15, 2.4, "f"), (0.65, 2.0, "m"), (1.45, 2.35, "f"), (2.25, 1.95, "m"), (-2.2, 3.2, "f"), (-1.3, 3.3, "m"), (-0.4, 3.35, "m"), (0.5, 3.2, "f"), (1.3, 3.3, "m"), (2.3, 3.2, "m")]
SIDE = [(-1.95, -0.1, "f"), (1.98, 0.1, "m"), (-2.1, 0.95, "m"), (2.15, 1.05, "f")]
NEAR = [(-1.00, -2.9, "m"), (0.98, -3.0, "f"), (-1.55, -1.7, "f"), (1.62, -1.6, "m")]


def fair(people):
    P = platform()
    lamp("SPOT", (-2.6, -6.0, 6.8), 2900, (1.0, 0.74, 0.46), 0.5, (-0.1, 0, 4.4), 30)
    lamp("AREA", (3.2, 2.6, 6.2), 420, (0.25, 0.52, 1.0), 1.6, (0, 0, 3.8))
    lamp("AREA", (0, -3.6, 5.6), 420, (1.0, 0.64, 0.34), 2.5, (0, 2.0, 1.3))
    lamp("AREA", (-3.6, 3.6, 4.2), 420, (1.0, 0.55, 0.22), 1.0, (0, 1.5, 1.3))
    lamp("AREA", (-3.4, -6.2, 3.6), 130, (0.45, 0.62, 1.0), 2.0, (0, -3.0, 1.2))
    P["people"] = crowd((0, -0.1, 3.9), FAR + SIDE + NEAR) if people else []
    P["line"].set((0, 0, 2.75 + Car.TIE), (0, 0, 10.5), 2.75 + Car.TIE + 3)
    return P


def shot_hook():
    P = fair(True)
    cam = camera((0.50, -8.4, 2.55), (-0.03, 0, 2.62), 47, 1.1, (-0.3, -0.4, 4.6))
    p0 = cam.location.copy()

    def frame(t):
        P["act"](t * 0.60, 0, 0)
        for c in P["people"]:
            react(c, t * 0.8)
        cam.location = p0 + V((0, 0.10 * t, 0.02 * t))
    return frame


def shot_rope():
    """Close on the rope, the knife and his face: a look at the rope, a look at us."""
    P = fair(False)
    cam = camera((0.42, -4.3, 5.10), (-0.16, 0, 4.72), 76, 1.6, (-0.28, -0.4, 4.95))
    p0 = cam.location.copy()

    def frame(t):
        P["act"](1.75 + t * 0.85, 0, 0)
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def shot_cover():
    """The still behind the 9:16 cover."""
    P = fair(False)
    camera((0.30, -4.3, 4.75), (-0.10, 0, 4.40), 58, 2.0, (-0.28, -0.4, 4.95))
    return lambda t: P["act"](1.75 + t * 0.85, 0, 0)


def shot_wide():
    """The still behind the 16:9 YouTube thumbnail: he stands to the left, the headline goes to the right."""
    P = fair(False)
    S.render.resolution_x, S.render.resolution_y = 1280, 720
    camera((0.75, -4.3, 5.10), (0.42, 0, 4.78), 46, 2.0, (-0.28, -0.4, 4.95))
    return lambda t: P["act"](1.75 + t * 0.85, 0, 0)


def shot_ride():
    """The platform goes up with him on it, over the heads of the crowd."""
    P = fair(True)
    cam = camera((0.50, -8.6, 2.45), (-0.03, 0, 2.62), 46, 1.1, (-0.3, -0.4, 3.6))
    p0 = cam.location.copy()

    def frame(t):
        z = -2.15 * (1 - float(keys(t, (0.0, 0.10), (5.0, 1.0))))
        P["act"](0.35 + 0.35 * t, z)
        P["car"].place(2.75 + z)
        P["line"].set((0, 0, 2.75 + z + Car.TIE), (0, 0, 10.5), 2.75 + z + Car.TIE + 3)
        for c in P["people"]:
            react(c, t)
        cam.location = p0 + V((0, 0.06 * t, 0))
    return frame


CUT = 1.30  # the rope parts, seconds into the shot


def shot_cut():
    """He saws; the strands go one by one; the spring drops and the catches bite."""
    P = fair(False)
    cam = camera((0.36, -5.4, 5.02), (0.12, 0, 4.66), 58, 1.8, (-0.2, -0.3, 4.9))
    p0 = cam.location.copy()
    z0 = 2.75 + 0.083

    def frame(t):
        u = t - CUT
        drop = -0.055 * float(keys(u, (0.02, 0), (0.12, 1))) + 0.010 * math.exp(-9 * max(0, u - 0.12)) * math.sin(38 * max(0, u - 0.12))
        q = 1.0 * float(keys(u, (0.0, 0), (0.09, 1))) + 0.10 * math.exp(-10 * max(0, u - 0.09)) * math.sin(45 * max(0, u - 0.09))
        a = 4.0 + 0.72 * t if u < 0 else 4.0 + 0.72 * CUT + 0.72 * u
        P["act"](a, 0.083 + drop)
        P["car"].place(z0 + drop)
        P["car"].spring(q)
        zc = z0 + Car.TIE + 0.12
        pops = [float(keys(t, (CUT - w, 0), (CUT - w + 0.16, 1))) for w in (0.80, 0.40, 0.04)]
        P["line"].set((0, 0, z0 + drop + Car.TIE - 0.04), (0, 0, 10.5), zc + 0.0, pops, 0.75 * (1 - math.exp(-7 * max(0, u))) * (1 + 0.10 * math.sin(9 * max(0, u))), low_len=0.16)
        s = 0.012 * math.exp(-6 * max(0, u)) * (u > 0)
        cam.location = p0 + V((s * math.sin(70 * u), 0.05 * t, s * math.cos(83 * u)))
    return frame


def shot_holds():
    """The whole hall sees it: he hangs there, the rope swinging loose above him."""
    P = fair(True)
    P["car"].place(2.778)
    P["car"].spring(1.0)
    cam = camera((0.50, -8.1, 2.60), (-0.03, 0, 2.70), 47, 1.1, (-0.3, -0.4, 4.6))
    p0 = cam.location.copy()

    def frame(t):
        P["act"](5.15 + 0.4 * t, 0.028)
        P["line"].set((0, 0, 2.778 + Car.TIE - 0.04), (0.05 * math.sin(2.2 * t), 0, 10.5), 5.0, (1, 1, 1), 1.0 + 0.05 * math.sin(5 * t) * math.exp(-t), low_len=0.16)
        for c in P["people"]:
            c["act"], c["face"] = ("cheer" if int(c["seed"]) % 3 else "clutch"), dict(smile=0.9, awe=0.7, laugh=0.4)
            c["when"] = 0.10 + (c["seed"] * 0.37) % 0.55
            react(c, t)
        cam.location = p0 + V((0, 0.12 * t, 0))
    return frame


def shot_invite():
    """Back on the platform: he makes room and holds out a hand to the viewer."""
    P = fair(True)
    him = P["him"]
    for o in P["knife"]:
        o.hide_render = True
    cam = camera((0.55, -5.2, 4.55), (0.02, 0, 4.28), 50, 1.4, (-0.2, -0.4, 4.6))
    p0 = cam.location.copy()
    at = A([-0.40, -0.62, 2.755])
    for o in P["hat"]:
        o.hide_render = True

    def frame(t):
        play(him, t, at, 0.12, 2.0, L=((0.7, IDLE["L"]), (1.35, (0.40, -0.32, 1.02))), R=((0, (-0.20, -0.10, 0.88)), (1.0, (-0.24, -0.08, 0.80))), head=((0.3, (0.30, 0.0, 0)), (1.0, (0.0, 0.0, 0.10)), (2.6, (0.02, 0.04, -0.06))),
             face=dict(smile=((0, 0.3), (1.2, 0.9)), awe=((0.8, 0), (1.4, 0.25))), gaze=((0.1, (0.5, 0)), (0.7, (0, 0.05))), lean=((0.7, (0, 0)), (1.5, (0.10, 0))))
        for c in P["people"]:
            react(c, t + 1)
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


# ---- the factory ---------------------------------------------------------------------------------------------------------
def shot_problem():
    """He walks up to a heavy machine, then looks at the loft where it has to go."""
    factory()
    him, m = inventor(), Machine()
    m.set((0.55, 0.0, 0))
    crate((2.05, 0.25, 0), (0.7, 0.6, 0.55), wood("cratewood", (0.36, 0.20, 0.085)), 0.2)
    cam = camera((0.35, -7.2, 1.8), (-0.05, 0.4, 1.12), 50, 1.6, (0, -0.2, 1.4))
    p0, W = cam.location.copy(), 2.5
    go = Walk((-2.35, -0.55, 0), math.pi / 2, 1.72, W, him.size, -0.75)

    def frame(t):
        at, yaw, feet, toe, arms = go.at(t)
        K = lambda *k: tuple((W + a, b) for a, b in k)  # noqa: E731
        play(him, t, at, yaw, 1.5, feet=feet, toe=toe, arms=arms, L=K((0.1, (0.24, -0.06, 0.77)), (0.7, (0.27, -0.33, 1.00)), (2.3, (0.27, -0.33, 1.00)), (2.9, (0.30, -0.34, 1.42))), R=K((2.0, IDLE["R"]), (2.6, (-0.10, -0.24, 1.22))), head=K((-1, (0.10, 0, 0)), (0.2, (0, 0, 0)), (0.7, (0.25, -0.22, 0)), (2.2, (0.25, -0.22, 0)), (2.8, (0.75, 0.42, 0.06))),
             face=dict(smile=K((0.6, 0.35), (1.5, 0)), awe=K((2.3, 0), (2.8, 0.45)), plead=K((2.4, 0), (2.9, 0.5))), gaze=K((0.0, (0, 0)), (0.4, (0.4, -0.5)), (2.0, (0.4, -0.5)), (2.3, (0.5, 0.9))))
        if t < 3.5:
            cam.location = p0 + V((0.03 * t, 0.10 * t, 0))
        else:  # cut to a nearer view, then tilt up with his eyes to the loft
            cam.location = (0.30, -5.7 + 0.06 * t, 1.75)
            up = float(keys(t, (W + 2.3, 0), (W + 3.6, 1)))
            cam.rotation_euler = (V((-0.05, 0.4, 0.82 + 0.45 * up)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    return frame


def hoisting(thick=1.0, mech=False, teeth=None):
    factory()
    car = Car(mech=mech)
    line = Rope(0.046 * thick, car.hemp, turns=6 / thick)
    pulley(5.15)
    return car, line


def heave(p, t, at, yaw, x, z_top, line, sd=1.0, go=1.0, face=None, head=(0, 0.25, 0)):
    """Hand over hand on a rope hanging at world x: one hand always holds while the other reaches up."""
    k, w = p.size, 0.75
    c = t * go * w
    H = {}
    for s, o in (("L", 0.0), ("R", 0.5)):
        u = (c + o) % 1
        if u < 0.6:
            z, off = 1.42 - 0.46 * u / 0.6, 0.0
        else:  # the empty hand swings up and meets the rope at the rope's own speed
            v, m = (u - 0.6) / 0.4, -0.46 / 0.6 * 0.4
            z = (2 * v ** 3 - 3 * v * v + 1) * 0.96 + (v ** 3 - 2 * v * v + v) * m + (3 * v * v - 2 * v ** 3) * 1.42 + (v ** 3 - v * v) * m
            off = 0.07 * math.sin(math.pi * v) ** 2
        H[s] = A([(0.02 if s == "L" else -0.02) + (off if s == "L" else -off), -0.36, z])
    b = 0.5 + 0.5 * math.sin(math.tau * 2 * c - 0.8)
    W_ = {s: h - (h - A([0.17 if s == "L" else -0.17, 0, 1.18])) / np.linalg.norm(h - A([0.17 if s == "L" else -0.17, 0, 1.18])) * 0.075 for s, h in H.items()}
    p.pose(*(lambda q: (q[0], yaw))(planted(A(at, float), yaw, k, (0, 0, -0.03 - 0.035 * b), stance(at, yaw, k, 0.14))), (-0.06 - 0.10 * b, 0), W_, {}, planted(A(at, float), yaw, k, (0, 0, -0.03 - 0.035 * b), stance(at, yaw, k, 0.14))[1], head, face or dict(focus=0.6), blink(t, sd), (0, 0.5), {s: (h, (0, 0.05, 1)) for s, h in H.items()}, twist=0.06 * math.sin(math.tau * c))
    return A(at, float) + rz(yaw) @ (A([0, -0.36, 0]) * k)


def shot_hoist():
    """The machine goes up: he hauls on the rope, hand over hand."""
    car, line = hoisting()
    m, him, mate = Machine(), inventor(), worker(0)
    cam = camera((0.55, -8.2, 2.0), (0.10, 0, 1.72), 45, 1.6, (0, 0, 1.6))
    p0 = cam.location.copy()
    tail = Rope(0.046, car.hemp)
    hx = A([1.50, -0.62, 0])
    pulley(5.15, -0.30, 1.22, False)

    def frame(t):
        z = 0.30 + 0.50 * t + 0.035 * math.sin(math.tau * 1.5 * t - 0.8)
        car.place(z)
        m.set((0.0, 0.10, z), 0, 0.06 * math.sin(3 * t))
        line.set((0, 0, z + 1.86), (0, 0, 5.15), z + 1.86 + (5.15 - z - 1.86) / 2)
        c = heave(him, t, hx, -math.pi / 2 + 0.55, 0, 0, None, head=(-0.25, 0.42, 0))
        tail.set((c[0], c[1], 0.05), (c[0], c[1], 5.2), 3.0)
        play(mate, t, (-1.75, -0.25, 0), 0.75, 4.0, L=((0.6, IDLE["L"]), (1.3, (0.22, -0.36, 1.35))), head=(0.35, 0.36, 0), face=dict(awe=0.4, smile=0.5), gaze=(0.3, 0.6))
        cam.location = p0 + V((0, 0.08 * t, 0.10 * t))
    return frame


SNAP = 0.95


def shot_snap():
    """Close on the rope: it frays, strand by strand, and goes."""
    car, line = hoisting()
    m = Machine()
    cam = camera((0.30, -3.9, 4.15), (0.0, 0, 4.02), 62, 1.6, (0, 0, 4.25))
    p0 = cam.location.copy()

    def frame(t):
        u = t - SNAP
        z = 1.95 + 0.05 * min(t, SNAP) - (3.6 * max(0, u) ** 2)
        car.place(z)
        m.set((0.0, 0.10, z))
        pops = [float(keys(t, (a, 0), (a + 0.20, 1))) for a in (0.12, 0.50, SNAP - 0.10)]
        line.set((0, 0, z + 1.86), (0, 0, 5.15), 4.42, pops, 0.32 * (1 - math.exp(-8 * max(0, u))), low_len=4.42 - (1.95 + 0.05 * min(t, SNAP)) - 1.86, low_path=lambda s: A([0.10 * math.sin(5 * s) * min(1, 6 * max(0, u)) * s, 0, 0]) + (0, 0, z + 1.86 + s * (1 - 0.25 * min(1, 3 * max(0, u)))))
        cam.location = p0 + V((0.006 * math.sin(60 * t) * (0 < u < 0.25), 0.10 * t, 0))
    return frame


def shot_fall():
    """The platform comes down with the machine on it; both men jump clear."""
    car, line = hoisting()
    m, him, mate = Machine(), inventor(), worker(0)
    dust = Puffs((0, -0.75, 0.1), 18)
    cam = camera((0.55, -7.8, 1.9), (0.02, 0, 1.45), 46, 1.6, (0, 0, 1.2))
    p0 = cam.location.copy()
    z0, g, fl = 2.35, 4.6, 0.18
    hit = math.sqrt(2 * (z0 - fl) / g)

    def frame(t):
        u = t - hit
        if u < 0:
            z, tilt = z0 - 0.5 * g * t * t, 0.10 * t
        else:
            z = fl + 0.16 * abs(math.sin(7.5 * u)) * math.exp(-5.5 * u)
            tilt = 0.10 * hit * math.exp(-6 * u) + 0.075 * float(keys(u, (0, 0), (0.2, 1)))
        car.place(z, tilt=tilt)
        w = None
        if u > 0:  # the flywheel breaks loose and rolls away
            r = 1.35 * u * math.exp(-0.35 * u)
            w = A([-0.20 - r, -0.36 - 0.75 * min(1, u * 2.2), max(0.535, z + 0.64 - 2.0 * u * u) if u < 0.5 else 0.535])
        m.set((0.0, 0.10, z + 0.02), tilt + (0.13 * float(keys(u, (0, 0), (0.25, 1)))), -(r / 0.535) if u > 0 else 0, w)
        line.set((0, 0, z + 1.86), (0, 0, 5.15), 4.3, (1, 1, 1), 0.10, low_len=0.75, low_path=lambda s: A([0.30 * s * s + 0.06 * math.sin(7 * s + 5 * t), 0, z + 1.86 + s * (0.75 - 0.35 * float(keys(u, (0, 0), (0.4, 1))) * s / 0.75)]))
        dust.set(u)
        fr = dict(awe=((0.0, 0.2), (0.35, 1.0)), fear=((0.1, 0), (0.5, 0.5)))
        play(him, t, (1.72, -0.80, 0), -0.75, 1.0, L=((0.05, (0.05, -0.36, 1.2)), (0.45, (0.30, -0.30, 1.52))), R=((0.05, (-0.05, -0.36, 1.1)), (0.45, (-0.26, -0.32, 1.46))), head=((0.0, (-0.1, 0.40, 0)), (hit, (-0.15, -0.05, 0)), (hit + 0.9, (-0.25, -0.15, 0.05))), face=fr, lean=((0.1, (0, 0)), (0.55, (-0.20, 0)), (1.6, (-0.10, 0))), crouch=((0.3, 0.0), (hit, 0.09), (1.8, 0.02)), f=2.2)
        play(mate, t, (-1.95, 0.10, 0), 0.85, 4.0, L=((0.15, IDLE["L"]), (0.6, (0.12, -0.28, 1.50))), R=((0.15, IDLE["R"]), (0.6, (-0.12, -0.28, 1.50))), head=((0, (0.2, 0.35, 0)), (hit, (0.1, -0.08, 0))), face=fr, lean=((0.15, (0, 0)), (0.6, (-0.22, 0))), crouch=((0.3, 0.0), (hit, 0.12), (1.8, 0.05)), f=2.2)
        k = 0.035 * math.exp(-5 * max(0, u)) * (u > 0)
        cam.location = p0 + V((k * math.sin(55 * u), 0.04 * t, k * math.cos(61 * u)))
    return frame


THICK = 3.35


def shot_thick():
    """A rope three times as fat. He pats it. It snaps too."""
    car, line = hoisting(2.3)
    m, him = Machine(), inventor()
    crate((0.95, -0.72, 0), (0.62, 0.55, 0.52), wood("cratewood", (0.36, 0.20, 0.085)), 0.1)
    cam = camera((0.30, -5.6, 2.35), (0.22, 0, 2.02), 50, 1.6, (0.3, -0.3, 2.2))
    p0 = cam.location.copy()

    def frame(t):
        u = t - THICK
        z = 0.52 - min(0.34, 4.5 * max(0, u) ** 2) + 0.05 * abs(math.sin(9 * max(0, u - 0.27))) * math.exp(-6 * max(0, u - 0.27)) * (u > 0.27)
        car.place(z)
        m.set((-0.05, 0.10, z))
        pops = [float(keys(t, (a, 0), (a + 0.20, 1))) for a in (THICK - 1.0, THICK - 0.5, THICK - 0.10)]
        line.set((0, 0, z + 1.86), (0, 0, 5.15), 3.08, pops, 0.34 * (1 - math.exp(-8 * max(0, u))), low_len=3.08 - 0.52 - 1.86, low_path=lambda s: A([-0.25 * s * s * min(1, 5 * max(0, u)), 0, z + 1.86 + s * (1 - 0.15 * min(1, 5 * max(0, u)))]))
        pat = 0.05 * abs(math.sin(math.tau * 1.25 * (t - 0.6))) * float(keys(t, (0.5, 0), (0.7, 1), (1.5, 1), (1.7, 0)))
        play(him, t, (0.86, -0.62, 0.52), -0.65, 1.0, L=((0, (0.18, -0.12, 0.92)), (THICK, (0.18, -0.12, 0.92)), (THICK + 0.35, (0.28, -0.34, 1.35))), R=((0.0, (-0.24 - 0.0, -0.40, 1.42)), (THICK - 0.1, (-0.24, -0.40, 1.42)), (THICK + 0.3, (-0.30, -0.22, 1.50))),
             head=((0.2, (-0.55, 0.05, 0)), (0.9, (0.45, 0.02, 0.10)), (1.5, (0.45, 0.02, 0.10)), (THICK - 0.55, (-0.55, 0.12, 0))), gaze=((0.1, (-0.5, 0.1)), (0.6, (0, 0)), (THICK - 0.95, (0, 0)), (THICK - 0.75, (-0.8, 0.3))),
             face=dict(smile=((0.3, 0.5), (0.9, 1.0), (THICK - 0.7, 0.8), (THICK - 0.35, 0)), awe=((THICK - 0.7, 0), (THICK - 0.35, 0.6), (THICK + 0.1, 1)), fear=((THICK - 0.1, 0), (THICK + 0.2, 0.45))), lean=((THICK, (0, 0)), (THICK + 0.35, (-0.14, 0))), twist=-0.1 + pat, f=2.0)
        k = 0.02 * math.exp(-6 * max(0, u - 0.27)) * (u > 0.27)
        cam.location = p0 + V((k * math.sin(55 * u), 0.05 * t, k * math.cos(61 * u)))
    return frame


def shot_idea():
    """He stares at the broken end, lets it go, and looks at the platform instead."""
    factory()
    him = inventor()
    hemp = clay("hemp", (0.62, 0.42, 0.19), 0.9, 0.7)
    bit = Rope(0.052, hemp, n=80, turns=5)
    bit.o[1].hide_render = True
    car = Car()
    car.leaf and [setattr(o, "hide_render", True) for o in car.leaf + car.link + [car.post, car.knot]]
    car.place(0.20, 1.25, 1.0)
    cam = camera((0.14, -3.9, 1.80), (0.10, 0, 1.34), 58, 1.5, (0, -0.25, 1.7))
    p0 = cam.location.copy()
    at, D = A([-0.18, 0, 0]), 2.9  # D: he lets go

    def frame(t):
        h = play(him, t, at, 0.0, 1.0, L=((0.0, (0.07, -0.37, 1.13)), (D, (0.07, -0.37, 1.13)), (D + 0.35, (0.17, -0.33, 1.00)), (3.6, (0.17, -0.33, 1.00)), (4.2, (0.36, -0.30, 1.24))), R=((0.0, (-0.11, -0.35, 1.05)), (D, (-0.11, -0.35, 1.05)), (D + 0.4, (-0.20, -0.20, 0.90))),
                 head=((0.0, (0.05, -0.24, 0.05)), (0.9, (0.05, -0.24, 0.05)), (1.5, (0.0, 0.02, -0.05)), (3.2, (0.0, 0.03, -0.05)), (3.75, (0.55, -0.02, 0.0))), gaze=((0.0, (0.1, -0.9)), (0.75, (0.1, -0.9)), (1.05, (0.0, 0.25)), (3.05, (0, 0.1)), (3.3, (0.9, 0))),
                 face=dict(plead=((0.0, 0.6), (0.9, 0.5), (1.3, 0)), awe=((0.8, 0), (1.25, 0.75), (2.2, 0.35)), smile=((1.7, 0), (2.4, 0.7), (3.4, 0.7), (4.0, 1.0))), grip={"L": (None, (0.75, -0.2, 0.62)), "R": (None, (0.75, -0.2, 0.62))} if t < D else None, wrist=0.0 if t < D else 0.075 * (1 - float(keys(t, (D, 0), (D + 0.35, 1)))))
        g = him.size * (h["L"] + h["R"]) / 2 + at
        f = max(0, t - D)
        d = A([0.75, -0.2, 0.62]) / np.linalg.norm([0.75, -0.2, 0.62])
        c = g - d * 0.42 + (0, 0, -4.9 * f * f)
        co(bit.o[0], bit._half(lambda s: c + d * s + A([0, 0, -0.10 * math.sin(math.pi * min(1, s / 0.8))]), 0.80, (0.8, 0.9, 0.8), 0, 2))
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def saw():
    """A hand saw along +X, its grip at the origin."""
    prof = [(0.05, 0.05), (0.60, 0.02), (0.60, -0.02)] + [(0.60 - 0.55 * i / 22, -0.045 - (0.016 if i % 2 else 0)) for i in range(23)]
    k = len(prof)
    VV = [(a, y, b) for y in (-0.006, 0.006) for a, b in prof]
    o = mesh("sawblade", VV, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], clay("bright", (0.62, 0.66, 0.70), 0.38, 0.2))
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return [o, mesh("sawgrip", *merge([capsule((0, 0, -0.07), (0, 0, 0.07), 0.028, 0.028), capsule((0, 0, 0.06), (0.09, 0, 0.03), 0.022, 0.026), capsule((0, 0, -0.06), (0.09, 0, -0.03), 0.022, 0.026)]), wood("sawwood", (0.30, 0.10, 0.03)))]


def shot_rails():
    """Two rails grow up the sides, then teeth open along them from the bottom up while he saws."""
    factory()
    him, R_, tool = inventor(), rails(6.2, 0.02), saw()
    cam = camera((0.10, -5.9, 1.9), (0.04, 0, 1.18), 48, 1.6, (0.4, -0.2, 1.7))
    p0 = cam.location.copy()
    G, B = 2.0, 2.5  # rails up; teeth begin

    def frame(t):
        up = float(keys(t, (0.05, 0.02), (G, 1)))
        for r in R_:
            r.o.location.z = -6.0 * (1 - up)
        z = 0.7 + 1.9 * max(0, t - B)
        for r in R_:
            h = [float(keys(z - (r.z0 + (i + 1) * r.P), (0, 0.02), (0.16, 1.18), (0.32, 1.0))) if t > B else 0.02 for i in range(r.n)]
            r.set(h)
        st = 0.13 * math.sin(math.tau * 1.45 * t) * float(keys(t, (B - 0.2, 0), (B + 0.1, 1)))
        at, yaw = A([0.06, -0.62, 0]), -1.15 + math.pi  # he faces the right-hand rail
        yaw = 1.45
        hand = A([0.02, -0.33, 1.02])
        w = play(him, t, at, yaw, 1.0, L=tuple((a, b) for a, b in ((0, (0.12, -0.32, 1.12)),)), R=((0, (-0.05, -0.30, 1.05)),), head=((0.0, (0.1, 0.45, 0)), (G, (0.0, 0.35, 0)), (B + 0.2, (0, -0.06, 0.04)), (4.0, (0, -0.02, 0.04)), (4.6, (0.0, 0.45, 0))), gaze=((G, (0, 0.5)), (B, (0, -0.4)), (4.0, (0, -0.2)), (4.3, (0, 0.8))),
                 face=dict(smile=((0, 0.5), (2.3, 0.2), (4.3, 0.7)), focus=((2.1, 0), (2.5, 0.35), (4.1, 0.3), (4.5, 0))), lean=(0.06, 0), twist=0.25 * st / 0.13 * 0.4, grip={"R": (A([-0.05, -0.30 - st, 1.05]), (0, 0, 1.0))})
        g = A(at) + rz(yaw) @ (A([-0.05, -0.30 - st, 1.05]) * him.size)
        for o in tool:
            o.location, o.rotation_euler = g, (0, 0, yaw - math.pi / 2)
        cam.location = p0 + V((0, 0.12 * t, 0.10 * t))
    return frame


# ---- the safety catch, close ---------------------------------------------------------------------------------------------
def catch_set(z=1.0):
    factory(False)
    R_ = rails(7.0)
    car = Car()
    line = Rope(0.046, car.hemp)
    return R_, car, line


def shot_spring():
    """He sets a stiff spring on the frame and ties the rope to it."""
    R_, car, line = catch_set()
    him = inventor()
    z = 0.62
    car.place(z)
    cw = wood("cratewood", (0.36, 0.20, 0.085))
    crate((-0.20, 0.52, 0), (0.85, 0.62, 0.72), cw)
    crate((-0.20, 0.52, 0.72), (0.70, 0.58, z + 0.86 - 0.72), cw, 0.06)
    H = z + 1.78
    cam = camera((0.22, -5.2, H + 0.50), (0.0, 0, H + 0.10), 54, 1.6, (0, 0.1, H + 0.2))
    p0 = cam.location.copy()
    at = A([-0.20, 0.44, z + 0.86])

    def frame(t):
        dz = 0.62 * (1 - float(keys(t, (0.05, 0), (0.85, 1)))) + 0.02 * math.exp(-9 * max(0, t - 0.85)) * math.sin(40 * max(0, t - 0.85)) * (t > 0.85)
        car.spring(0.0 if t > 1.9 else 0.35 * (1 - float(keys(t, (1.45, 0), (1.9, 1)))), dz)
        rp = float(keys(t, (0.9, 1), (1.45, 0)))
        car.knot.location.z = 2.13 + 1.2 * rp
        lo = z + Car.TIE + 1.2 * rp
        line.set((0, 0, lo - 0.03), (0, 0, 8.0), lo + 2.0)
        s = him.size
        zs = z + 1.98 + dz
        a = float(keys(t, (0.85, 0), (1.3, 1), (1.9, 1), (2.35, 2)))
        def path(x):
            p = [A([-0.16 + x * 0.30, 0.03, zs + 0.02]), A([x * 0.075 - 0.02, 0.02, z + 2.17 + 0.22 * rp]), A([-0.20 + x * 0.30, 0.10, z + 1.92])]
            i = min(1, int(a))
            return (p[i] * (1 - (a - i)) + p[i + 1] * (a - i) - at) / s
        play(him, t, at, 0.0, 1.0, L=((0, tuple(path(1))),), R=((0, tuple(path(-1))),), head=((0, (0, -0.30, 0)), (1.0, (0.15, -0.34, 0)), (1.9, (0.15, -0.30, 0.04)), (2.4, (0, -0.05, 0.06))), gaze=((0, (0, -0.8)), (1.9, (0, -0.6)), (2.3, (0, 0))), face=dict(focus=((0, 0.35), (1.8, 0.35), (2.3, 0)), smile=((1.8, 0.1), (2.4, 0.8))), lean=(0.05, 0))
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def shot_slide():
    """Rope tight: the catches are held in and pass the teeth."""
    R_, car, line = catch_set()
    cam = camera((0.30, -5.3, 3.0), (0.02, 0, 2.62), 54, 1.6, (0, 0, 2.9))
    p0 = cam.location.copy()

    def frame(t):
        z = 0.30 + 0.42 * t
        car.place(z)
        car.spring(0.02 * math.sin(9 * t))
        line.set((0, 0, z + Car.TIE - 0.03), (0, 0, 9.0), z + Car.TIE + 2)
        cam.location = p0 + V((0.10 * t - 0.2, 0, z + 1.78 - 2.70 - 0.0))
    return frame


SLACK, BITE = 2.2, 1.95  # the rope parts; how much later the catches bite


def shot_bite():
    """Rope slack: the spring lets go and the catches slam into the teeth."""
    R_, car, line = catch_set()
    cam = camera((0.46, -3.3, 3.12), (0.50, 0, 2.74), 62, 1.8, (0.5, 0, 2.95))
    p0 = cam.location.copy()
    n = 6
    rest = 0.05 + (n + 11) * 0.155 - 0.004 - 1.918  # a catch sits on the flat top of a tooth
    dust = Puffs((0, -0.2, 0), 1, 3, 0.0001)

    def frame(t):
        u = t - SLACK
        # shown in slow motion up to the bite, so the order can be followed: rope, spring, catches
        fall = 0.07 * float(keys(u, (0, 0), (BITE - 0.05, 1))) + 0.05 * float(keys(u, (BITE - 0.12, 0), (BITE + 0.06, 1)))
        v = max(0, u - BITE - 0.05)
        z = rest + 0.12 - fall + 0.012 * math.exp(-9 * v) * abs(math.sin(30 * v))
        q = 0.42 * float(keys(u, (0.45, 0), (1.35, 1))) + 0.58 * float(keys(u, (BITE - 0.10, 0), (BITE + 0.03, 1))) + 0.10 * math.exp(-9 * v) * math.sin(46 * v)
        car.place(z)
        car.spring(q)
        sl = float(keys(u, (-0.02, 0), (0.9, 1)))
        pops = [float(keys(t, (a, 0), (a + 0.14, 1))) for a in (0.75, 1.45, SLACK - 0.10)]
        top = z + Car.TIE
        line.set((0, 0, top - 0.03), (0, 0, 9.0), rest + 0.12 + Car.TIE + 0.36, pops, 1.2 * (1 - math.exp(-6 * max(0, u))), low_len=0.39, low_path=lambda s: A([0.95 * sl * s * s * 1.2, -0.15 * sl * s, top - 0.03 + s * (1 - 0.35 * sl * s / 0.39)]))
        dust.set(-1)
        k = 0.014 * math.exp(-6 * max(0, u - BITE)) * (u > BITE)
        near = float(keys(u, (0.3, 0), (BITE, 1)))
        cam.location = p0 + V((0.20 * near + k * math.sin(75 * u), 0.85 * near + 0.04 * t, k * math.cos(83 * u) - 2.92 + rest + 1.80))
    return frame


def shot_trust():
    """It works, and he waves them on. Nobody wants to be first."""
    factory()
    rails(6.2)
    car = Car()
    car.place(0.143)
    car.spring(1.0)
    line = Rope(0.046, car.hemp)
    line.set((0, 0, 0.143 + Car.TIE - 0.03), (0, 0, 9), 2.75, (1, 1, 1), 9 - 2.8, low_len=0.36, low_path=lambda s: A([1.1 * s * s, -0.1 * s, 0.143 + Car.TIE - 0.03 + s * (1 - 0.9 * s)]))
    him, W_ = inventor(), [worker(i) for i in range(3)]
    cam = camera((0.35, -7.4, 1.9), (0.0, 0, 1.18), 46, 1.6, (0.3, -0.5, 1.5))
    p0 = cam.location.copy()

    def frame(t):
        play(him, t, (-0.28, -0.35, 0.143), 0.35, 1.0, L=((0.1, (0.22, -0.20, 1.0)), (0.7, (0.36, -0.30, 1.12)), (1.3, (0.20, -0.26, 1.20)), (1.8, (0.36, -0.30, 1.12)), (2.6, (0.30, -0.18, 0.95))), R=((0.2, IDLE["R"]), (0.8, (-0.36, -0.18, 1.10)), (2.4, (-0.32, -0.16, 1.0))), head=((0, (0.25, 0.0, 0)), (2.0, (0.35, 0.0, 0.10))), gaze=(0.5, 0), face=dict(smile=((0, 0.9), (1.9, 0.8), (2.7, 0.2)), plead=((1.9, 0), (2.7, 0.7))))
        for i, (w, x, y, yaw) in enumerate(((W_[0], 1.12, -1.20, -0.95), (W_[1], 1.62, -0.45, -0.95), (W_[2], -1.36, -0.95, 0.95))):
            d = 0.55 + 0.35 * i
            no = 0.30 * math.sin(math.tau * 1.05 * (t - d)) * float(keys(t, (d, 0), (d + 0.3, 1), (d + 1.7, 1), (d + 2.1, 0)))
            hd = A([0.05, 0.0, 0.0]) + (no, -0.05, 0)
            up = ((d - 0.3, IDLE["L"]), (d + 0.35, (0.17, -0.34, 1.10)))
            play(w, t, (x, y, 0), yaw, 5.0 + 3 * i, L=up, R=((d - 0.3, IDLE["R"]), (d + 0.35, (-0.17, -0.34, 1.08))) if i != 1 else ((d, IDLE["R"]), (d + 0.6, (0.02, -0.22, 1.02))), head=tuple(hd), face=dict(plead=0.5, fear=((d, 0.0), (d + 0.4, 0.3))), lean=((d, (0, 0)), (d + 0.6, (-0.12, 0))), gaze=(0, 0.05))
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


# ---- the store, and today ------------------------------------------------------------------------------------------------
def shot_store():
    """1857: a shopper walks into the car, the gate behind her is open, and it carries them up past the china."""
    wall, white, gold = clay("plaster", (0.52, 0.30, 0.22), 0.8, 0.3, far=True), clay("castwhite", (0.72, 0.66, 0.54), 0.55, 0.25), clay("gilt", (0.62, 0.36, 0.08), 0.4, 0.2)
    floor, dark, china, blue = wood("floors", (0.26, 0.10, 0.045), 1), wood("shelf", (0.16, 0.055, 0.025)), clay("china", (0.80, 0.78, 0.72), 0.25, 0.12), clay("chinablue", (0.05, 0.14, 0.42), 0.25, 0.12)
    red = clay("velvet", (0.30, 0.010, 0.022), 0.9, 0.4)
    box((0, 0, -0.05), (12, 12, 0.10), floor)
    box((0, 3.0, 3.4), (12, 0.12, 7.0), wall)
    for x in (-2.35, 2.35):
        tube([(x, 0.6, 0), (x, 0.6, 6.5)], 0.13, white, 20)
        mesh("cap", *merge([egg((x, 0.6, 0.12), (0.24, 0.24, 0.14)), egg((x, 0.6, 3.05), (0.27, 0.27, 0.14))]), gold)
    box((-3.1, 0.9, 3.28), (3.6, 4.0, 0.22), white, 0.04)  # the floor above, open at the shaft
    box((3.1, 0.9, 3.28), (3.6, 4.0, 0.22), white, 0.04)
    R = np.random.default_rng(4)
    for x in (-2.0, 2.0):
        for z in (0.55, 1.12, 1.69, 2.26, 4.0, 4.6):
            box((x, 2.62, z), (1.5, 0.42, 0.06), dark)
            for i in range(4):
                xx = x - 0.54 + 0.36 * i
                m = blue if R.random() < 0.4 else china
                if R.random() < 0.5:
                    p, f = egg((0, 0, 0), (0.15, 0.022, 0.15))
                    mesh("plate", p + A([xx, 2.62, z + 0.18]), f, m)
                else:
                    mesh("vase", *merge([egg((xx, 2.6, z + 0.13), (0.085, 0.085, 0.11)), capsule((xx, 2.6, z + 0.2), (xx, 2.6, z + 0.30), 0.035, 0.05)]), m)

    def cabin():
        for i in range(7):
            box((0, -0.62 + 0.2 * i, -0.03), (1.9, 0.19, 0.08), dark, 0.012)
        box((0, 0.72, 1.2), (1.9, 0.06, 2.4), red, 0.02)
        for x in (-0.93, 0.93):
            for y in (-0.66, 0.70):
                tube([(x, y, 0), (x, y, 2.4)], 0.05, gold, 14)
            tube([(x, -0.66, 0.95), (x, 0.70, 0.95)], 0.035, gold)
            for y in np.linspace(-0.5, 0.55, 6):
                tube([(x, y, 0.02), (x, y, 0.95)], 0.018, gold, 8)
        box((0, 0, 2.45), (2.05, 1.6, 0.12), gold, 0.03)
        for i in range(9):  # a scalloped valance
            mesh("scallop", *egg((-0.88 + 0.22 * i, -0.72, 2.38), (0.115, 0.03, 0.11)), red)
        mesh("lampglobe", *egg((0, 0, 2.22), (0.10, 0.10, 0.12)), glow((1.0, 0.68, 0.30), 9))
    car = group(cabin)
    hemp = clay("hemp", (0.62, 0.42, 0.19), 0.9, 0.7)
    line = Rope(0.05, hemp)
    lady = Puppet(41, "f", "fair", "bun", (0.20, 0.09, 0.03), (0.055, 0.20, 0.28), hat="bonnet", hatc=(0.55, 0.36, 0.14), shawl=(0.45, 0.38, 0.26), size=0.96)
    inside = [Puppet(42, "f", "brown", "bun", (0.03, 0.02, 0.015), (0.42, 0.22, 0.05), hat="bonnet", hatc=(0.60, 0.52, 0.40), size=0.95), Puppet(43, "m", "fair", "part", (0.20, 0.19, 0.18), (0.035, 0.075, 0.062), (0.55, 0.36, 0.10), (0.09, 0.085, 0.09), "top", (0.02, 0.02, 0.024), beard=True)]
    world((0.60, 0.52, 0.45), 0.5)
    lamp("AREA", (-3.2, -4.8, 5.6), 620, (1.0, 0.82, 0.58), 2.2, (0, 0, 1.7))
    lamp("AREA", (3.4, -3.0, 3.6), 190, (0.62, 0.78, 1.0), 2.0, (0, 0, 1.6))
    lamp("AREA", (0, 0.5, 6.2), 260, (1.0, 0.75, 0.45), 1.6, (0, 1.8, 2.5))
    cam = camera((0.35, -6.9, 2.05), (0.05, 0, 1.50), 47, 1.5, (0, -0.2, 1.7))
    p0 = cam.location.copy()
    W = 1.5
    go = Trek((-0.10, -1.62, 0), math.pi, 1.25, W, 0.96, -math.pi * 0.92, 0.05)

    def frame(t):
        z = 0.06 + 2.3 * float(keys(t, (W + 0.45, 0), (W + 4.2, 1)))
        car.location.z = z
        line.set((0, 0, z + 2.5), (0, 0, 9.5), z + 5)
        fc = dict(awe=((W, 0.1), (W + 0.7, 0.8)), smile=0.6)
        at, yaw, feet, toe, arms = go.at(t)
        at[2] += max(z, 0.0) if t > W else 0.06 * float(keys(t, (0.5, 0), (0.9, 1)))
        play(lady, t, at, yaw, 2.0, L=(0.12, -0.22, 0.98), R=(-0.12, -0.22, 0.98), face=dict(awe=((W + 0.3, 0.1), (W + 1.0, 0.8)), smile=0.7), head=((W + 0.4, (0, 0, 0)), (W + 1.2, (0.1, -0.12, 0.05))))
        play(inside[0], t, (-0.62, 0.25, z), 0.25, 5.0, face=fc, L=((0.2, IDLE["L"]), (0.9, (0.10, -0.24, 1.0))), head=((0.2, (0.5, 0.0, 0)), (W + 0.6, (0.0, -0.10, 0))))
        play(inside[1], t, (0.60, 0.20, z), -0.20, 8.0, face=dict(smile=0.7, awe=((W, 0), (W + 0.7, 0.4))), R=((0.1, IDLE["R"]), (0.6, (-0.30, -0.34, 1.16)), (1.3, (-0.30, -0.34, 1.16)), (1.9, IDLE["R"])), head=((0.2, (-0.45, 0.0, 0)), (W + 0.6, (0.05, -0.05, 0))))
        cam.location = p0 + V((0, 0.08 * t, 0.10 * max(0, t - W)))
    return frame


# ---- why it mattered: the low city, the stairs, the tall city ------------------------------------------------------------
def shot_wary():
    """An empty hoist, still swinging a little on its one rope. Nobody will step on."""
    car, line = hoisting()
    W_ = [worker(i) for i in range(3)]
    cam = camera((0.35, -7.6, 1.95), (0.0, 0, 1.42), 43, 1.6, (0.0, -0.4, 1.5))
    p0 = cam.location.copy()

    def frame(t):
        z = 0.42 + 0.012 * math.sin(2.1 * t)
        car.place(z, tilt=0.016 * math.sin(2.6 * t))
        line.set((0, 0, z + 1.86), (0, 0, 5.15), z + 1.86 + (3.29 - z) / 2)
        play(W_[0], t, (-1.30, -0.85, 0), 0.95, 5.0, L=((0.2, IDLE["L"]), (0.8, (0.16, -0.34, 1.12))), R=((0.2, IDLE["R"]), (0.8, (-0.16, -0.34, 1.10))), head=((0.1, (0.2, 0.30, 0)), (0.8, (-0.25, 0.05, 0)), (1.2, (0.25, 0.05, 0)), (1.6, (-0.22, 0.05, 0)), (2.0, (0.1, 0.05, 0))),
             face=dict(plead=0.5, fear=((0.3, 0), (0.8, 0.45))), lean=((0.3, (0, 0)), (0.9, (-0.13, 0))))
        play(W_[1], t, (1.28, -0.90, 0), -0.95, 8.0, R=((0.1, IDLE["R"]), (0.7, (-0.03, -0.26, 1.17)), (1.9, (-0.03, -0.26, 1.17))), head=((0, (0, 0.42, 0)), (1.3, (0, 0.42, 0)), (1.9, (0.30, 0.0, 0))), face=dict(awe=0.35, fear=0.3), gaze=((0, (0, 0.6)), (1.4, (0, 0))))
        play(W_[2], t, (2.22, 0.45, 0), -0.95, 11.0, L=((0.6, IDLE["L"]), (1.1, (0.12, -0.22, 1.02))), R=((0.6, IDLE["R"]), (1.1, (-0.10, -0.24, 1.00))), head=((0.4, (0, 0.2, 0)), (1.0, (0.20, 0, 0)), (1.4, (-0.20, 0, 0)), (1.8, (0.12, 0, 0))), face=dict(plead=0.6), lean=(-0.05, 0))
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


FLOOR = 0.62  # one storey of the toy city


def storey(w, d, m, n, sill, cols=None):
    """One floor of a building as (wall, windows, sill course), centred on x, y with its foot at z 0. Windows only face the camera and the sides."""
    a = box((0, 0, FLOOR / 2), (w, d, FLOOR), m, 0.02)
    win = []
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        win.append(box((x, -d / 2, FLOOR * 0.52), (w / n * 0.46, 0.05, FLOOR * 0.58), cols, 0.016))
    c = box((0, 0, 0.02), (w + 0.07, d + 0.07, 0.05), sill, 0.016)
    return [a, *win, c]


class Tower:
    """Floors that can be stacked one by one; every floor after the first shares the first one's shape."""

    def __init__(self, x, y, w, d, floors, wall, n, lit, trim, roof=0.16, base=0.0):
        proto = storey(w, d, wall, n, trim, lit)
        self.f = []
        for k in range(floors):
            e = bpy.data.objects.new("floor", None)
            S.collection.objects.link(e)
            e.location = (x, y, base + k * FLOOR)
            for o in proto:
                q = o if k == 0 else o.copy()
                if k:
                    S.collection.objects.link(q)
                q.parent = e
            self.f.append(e)
        self.top = box((0, 0, roof / 2), (w + 0.16, d + 0.16, roof), trim, 0.03)
        self.x, self.y, self.base = x, y, base
        self.set(floors)

    def set(self, n):
        """n floors stand; the fraction is the next one landing."""
        h = 0.0
        for k, e in enumerate(self.f):
            u = min(1.0, max(0.0, n - k))
            s = u * (1 + 0.22 * math.sin(math.pi * u))
            e.scale = (1, 1, max(1e-3, s))
            for o in e.children:
                o.hide_render = u <= 0
            e.location.z = self.base + h
            h += FLOOR * s
        self.top.location = (self.x, self.y, self.base + h + 0.08)
        return h


BRICK = [(0.40, 0.085, 0.040), (0.30, 0.055, 0.030), (0.52, 0.30, 0.15), (0.44, 0.15, 0.07), (0.56, 0.42, 0.26), (0.24, 0.10, 0.07)]
STONE = [(0.60, 0.52, 0.40), (0.50, 0.36, 0.22), (0.36, 0.42, 0.46), (0.62, 0.46, 0.30), (0.42, 0.24, 0.15)]


def clouds(spots):
    m = clay("cotton", (0.88, 0.88, 0.90), 0.95, 0.15, far=True)
    for i, (x, y, z, k) in enumerate(spots):
        mesh("cloud", *merge([egg((x + k * a, y, z + k * b), (k * c, k * 0.5, k * c * 0.72)) for a, b, c in ((-1.0, 0, 0.55), (-0.35, 0.22, 0.75), (0.4, 0.12, 0.68), (1.05, -0.02, 0.48))]), m)


def city(row, day=True):
    trim, dark = clay("trim", (0.60, 0.50, 0.36), 0.7, 0.3, far=True), clay("pane", (0.035, 0.055, 0.085), 0.30, 0.1, far=True)
    warm = glow((1.0, 0.62, 0.24), 1.6)
    box((0, 6, -0.06), (46, 46, 0.12), clay("street", (0.20, 0.165, 0.135), 0.9, 0.4, far=True))
    box((0, -0.62, 0.03), (30, 0.8, 0.08), clay("kerb", (0.38, 0.33, 0.27), 0.9, 0.3, far=True))
    T = []
    for i, (x, w, n) in enumerate(row):
        T.append(Tower(x, 0.75, w, 1.7, n, clay("brick%d" % i, BRICK[i % 6], 0.85, 0.35, far=True), max(2, round(w / 0.42)), warm if i % 4 == 2 else dark, trim))
        box((x, -0.12, 0.24), (0.26, 0.06, 0.48), wood("door%d" % i, [(0.05, 0.14, 0.12), (0.22, 0.03, 0.02), (0.07, 0.09, 0.20)][i % 3]), 0.016)
        for k in (-1, 1):
            box((x + k * w * 0.3, 0.9, n * FLOOR + 0.34), (0.16, 0.2, 0.42), clay("chimney", (0.30, 0.09, 0.05), 0.9, 0.3, far=True), 0.02)
    world((0.16, 0.46, 1.0), 1.0)
    lamp("SUN", (0, 0, 9), 3.2, (1.0, 0.84, 0.62), 0.05, None).rotation_euler = (math.radians(52), 0, math.radians(-34))
    return T, trim, dark, warm


ROW = [(-5.1, 1.55, 4), (-3.5, 1.45, 5), (-2.0, 1.35, 4), (-0.62, 1.30, 5), (0.78, 1.36, 5), (2.2, 1.35, 4), (3.65, 1.45, 5), (5.2, 1.5, 4)]


def shot_street():
    """A street of about 1854: every roof ends at four or five floors."""
    city(ROW)
    clouds([(-2.6, 9, 6.6, 0.95), (2.3, 10, 7.9, 1.15), (0.2, 11, 5.6, 0.7)])
    iron = clay("post", (0.03, 0.05, 0.05), 0.5, 0.2)
    for x in (-1.32, 1.50):
        tube([(x, -0.85, 0), (x, -0.85, 1.05)], 0.030, iron)
        mesh("lantern", *egg((x, -0.85, 1.15), (0.085, 0.085, 0.12)), glow((1.0, 0.75, 0.40), 1.6))
        mesh("lid", *egg((x, -0.85, 1.27), (0.10, 0.10, 0.035)), iron)
    cam = camera((1.7, -8.4, 1.25), (0.05, 0.8, 1.95), 43, 4.0, (0, -0.1, 1.8))
    p0 = cam.location.copy()

    def frame(t):
        u = float(keys(t, (0, 0), (4.5, 1)))
        cam.location = p0 + V((-0.8 * u, 0.7 * u, 0.9 * u))
        cam.rotation_euler = (V((0.05 - 0.1 * u, 0.8, 2.15 + 0.15 * u)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    return frame


def shot_stairs():
    """The top landing: she has carried the shopping up five flights, and there is one more."""
    wall, step, rail = clay("wallp", (0.34, 0.26, 0.15), 0.85, 0.3, 2, True), wood("step", (0.30, 0.13, 0.05)), wood("rail", (0.13, 0.045, 0.02))
    box((0, 1.55, 2.6), (9, 0.12, 7.4), wall)
    box((0.6, -1.6, -0.06), (9.0, 6.4, 0.12), step)
    box((-0.9, 1.47, 0.14), (4.6, 0.05, 0.28), rail)
    n = 13
    for i in range(n):  # the next flight climbs away to the right
        box((1.22 + 0.27 * i, 0.72, 0.10 + 0.20 * i), (0.30, 1.35, 0.20), step, 0.02)
    for i in range(0, n, 1):
        tube([(1.22 + 0.27 * i, 0.08, 0.20 + 0.20 * i), (1.22 + 0.27 * i, 0.08, 0.98 + 0.20 * i)], 0.022, rail, 8)
    tube([(1.0, 0.08, 0.92), (1.22 + 0.27 * (n - 1), 0.08, 1.02 + 0.20 * (n - 1))], 0.042, rail)
    tube([(0.98, 0.08, 0), (0.98, 0.08, 1.06)], 0.065, rail, 16)
    mesh("knob", *egg((0.98, 0.08, 1.14), (0.10, 0.10, 0.10)), rail)
    for x in (-2.15,):
        box((x, 1.48, 1.05), (0.95, 0.08, 2.1), wood("door", (0.10, 0.16, 0.14)), 0.03)
        mesh("doorknob", *egg((x + 0.34, 1.40, 1.0), (0.045, 0.045, 0.045)), clay("brass", (0.62, 0.34, 0.07), 0.35, 0.2))
    box((0.05, 1.47, 2.05), (0.85, 0.05, 1.05), glow((0.42, 0.68, 1.0), 1.5), 0.02)
    for a in (-0.42, 0, 0.42):
        box((0.05 + a, 1.42, 2.05), (0.05, 0.06, 1.12), rail)
    for a in (-0.54, 0, 0.54):
        box((0.05, 1.42, 2.05 + a), (0.92, 0.06, 0.05), rail)
    straw = clay("basket", (0.50, 0.30, 0.11), 0.9, 0.6)
    for x in (-0.86,):
        for i in range(5):
            r = 0.20 + 0.022 * i
            tube([(x + r * math.cos(a), -0.38 + 0.75 * r * math.sin(a), 0.05 + 0.065 * i) for a in np.linspace(0, math.tau, 25)], 0.036, straw, 10)
        tube([(x + 0.27 * math.cos(a), -0.38, 0.33 + 0.26 * math.sin(a)) for a in np.linspace(0, math.pi, 15)], 0.026, straw)
        for i, (c, q) in enumerate((((-0.10, 0), (0.42, 0.03, 0.02)), ((0.08, 0.05), (0.55, 0.30, 0.05)), ((0.0, -0.07), (0.16, 0.26, 0.05)))):
            mesh("fruit", *egg((x + c[0], -0.38 + c[1], 0.36), (0.09, 0.09, 0.09)), clay("fruit%d" % i, q, 0.5, 0.2))
    lady = Puppet(47, "f", "fair", "bun", (0.12, 0.045, 0.02), (0.05, 0.17, 0.20), hat="bonnet", hatc=(0.55, 0.36, 0.14), shawl=(0.42, 0.05, 0.05), size=0.97)
    world((0.62, 0.58, 0.52), 0.42)
    lamp("AREA", (-3.0, -4.4, 4.8), 420, (1.0, 0.82, 0.60), 2.2, (-0.2, 0, 1.2))
    lamp("AREA", (3.6, -2.8, 4.2), 170, (0.60, 0.78, 1.0), 2.0, (0.6, 0, 1.6))
    cam = camera((0.55, -6.5, 1.85), (0.45, 0.2, 1.38), 53, 1.6, (-0.1, -0.3, 1.5))
    p0 = cam.location.copy()

    def frame(t):
        puff = 0.5 + 0.5 * math.sin(math.tau * 0.85 * t)  # she is out of breath
        play(lady, t, (-0.22, -0.30, 0), 0.30, 4.0, L=((0.0, (0.10, -0.20, 1.02)), (1.0, (0.10, -0.20, 1.02)), (1.6, (0.28, -0.18, 0.92))), R=((0.0, (-0.13, -0.26, 1.55)), (0.2, (-0.13, -0.26, 1.55)), (0.8, (0.02, -0.27, 1.56)), (1.1, (0.02, -0.27, 1.56)), (1.8, (-0.24, -0.16, 0.95))),
             head=((0.0, (0.0, -0.22, 0.05)), (1.1, (0.0, -0.12, 0.05)), (1.7, (0.62, 0.34, 0.0)), (2.6, (0.62, 0.34, 0.0)), (3.0, (0.15, -0.16, 0.10))), gaze=((0, (0, -0.3)), (1.3, (0.6, 0.6)), (2.7, (0, 0))), lean=(0.10 + 0.035 * puff, 0), crouch=0.015 * puff,
             face=dict(plead=((0, 0.5), (1.6, 0.8)), awe=((0.0, 0.25 + 0.0), (1.4, 0.2), (1.8, 0.55), (2.8, 0.15))))
        cam.location = p0 + V((0.03 * t, 0.10 * t, 0.03 * t))
    return frame


HIGH = [(-3.9, 3.2, 1.7, 15, 0.0), (-1.75, 3.6, 1.6, 22, 0.35), (0.35, 3.4, 1.75, 30, 0.75), (2.45, 3.7, 1.6, 19, 0.2), (4.45, 3.2, 1.7, 13, 0.5), (-2.9, 6.2, 1.9, 34, 1.0), (1.4, 6.4, 2.0, 46, 0.9), (3.9, 6.6, 1.9, 28, 0.6)]


def shot_skyline():
    """The same street, and behind it towers stack up floor by floor while the camera rises with them."""
    _, trim, dark, warm = city(ROW)
    T = [(Tower(x, y, w, 1.6, n, clay("stone%d" % i, STONE[i % 5], 0.8, 0.3, far=True), 4, warm if i % 3 == 1 else dark, trim), n, d) for i, (x, y, w, n, d) in enumerate(HIGH)]
    clouds([(-3.4, 14, 10.5, 1.5), (3.6, 15, 16.0, 1.8), (-2.6, 15, 21.0, 1.6)])
    cam = camera((0.9, -10.2, 2.3), (0.05, 0.8, 2.4), 42, 5.0, (0, 1.0, 2.5))
    p0 = cam.location.copy()
    E = 6.2

    def frame(t):
        for b, n, d in T:
            b.set(5 + (n - 5) * float(keys(t, (d * 0.3 - 0.5, 0), (E - 0.9 + 0.3 * d, 1))))
        u = float(keys(t, (0.3, 0), (E, 1)))
        cam.location = p0 + V((-0.6 * u, -4.2 * u, 9.6 * u))
        cam.rotation_euler = (V((0.05, 0.8 + 2.8 * u, 2.4 + 10.4 * u)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (V((0, 1 + 2.4 * u, 2.5 + 10 * u)) - cam.location).length
    return frame


def shot_view():
    """The top floor: she walks out to the rail, and the whole city is below."""
    _, trim, dark, warm = city([], True)
    R = np.random.default_rng(9)
    B = 11.0  # the terrace stands this high
    for i in range(26):
        x, y = -9 + 18 * R.random(), 5 + 15 * R.random()
        n = int(R.integers(5, 14) if y < 9 else R.integers(9, 20))
        Tower(x, y, 1.5 + 0.5 * R.random(), 1.6, n, clay("stone%d" % i, STONE[i % 5], 0.8, 0.3, far=True), 4, warm if i % 4 == 1 else dark, trim)
    clouds([(-3.2, 24, 16.5, 1.6), (3.4, 25, 18.5, 1.9)])
    fl, stone = clay("terrace", (0.46, 0.38, 0.28), 0.8, 0.3), clay("balus", (0.62, 0.54, 0.42), 0.7, 0.3)
    box((0, -0.6, B - 0.08), (6.0, 3.4, 0.16), fl)
    box((0, 1.0, B + 0.96), (6.0, 0.26, 0.14), stone, 0.03)
    box((0, 1.0, B + 0.06), (6.0, 0.26, 0.12), stone, 0.03)
    for i in range(19):
        mesh("bal", *merge([capsule((-2.7 + 0.3 * i, 1.0, B + 0.1), (-2.7 + 0.3 * i, 1.0, B + 0.9), 0.045, 0.045), egg((-2.7 + 0.3 * i, 1.0, B + 0.40), (0.085, 0.085, 0.20))]), stone)
    lady = Puppet(44, "f", "tan", "bun", (0.05, 0.028, 0.015), (0.46, 0.05, 0.06), size=0.97)
    man = Puppet(45, "m", "fair", "part", (0.20, 0.09, 0.03), (0.035, 0.075, 0.12), (0.55, 0.36, 0.10), (0.09, 0.085, 0.09), size=1.04)
    lamp("AREA", (-2.6, -3.6, B + 3.4), 240, (1.0, 0.86, 0.66), 2.0, (0, 0.3, B + 1.3))
    cam = camera((0.35, -5.0, B + 2.55), (0.0, 1.2, B + 1.22), 46, 3.2, (0, 0.5, B + 1.4))
    p0 = cam.location.copy()

    def frame(t):
        play(lady, t, (0.42, 0.40, B), 2.05, 2.0, L=((0.2, IDLE["L"]), (0.9, (0.20, -0.34, 1.02))), R=((0.2, (-0.20, -0.30, 1.02)), (1.0, (-0.20, -0.30, 1.02)), (1.7, (-0.30, -0.42, 1.42)), (2.9, (-0.30, -0.42, 1.42))), head=((0, (0.0, 0.0, 0)), (0.9, (-0.55, 0.02, 0)), (2.0, (-0.95, 0.0, 0.08))), face=dict(awe=((0.2, 0.2), (0.9, 0.8)), smile=0.8))
        play(man, t, (-0.55, 0.40, B), -2.10, 6.0, L=(0.17, -0.32, 1.04), R=((0.5, IDLE["R"]), (1.3, (-0.18, -0.30, 1.04))), head=((0, (0.2, 0, 0)), (1.6, (0.85, 0.0, 0.05))), face=dict(smile=0.8, awe=0.3))
        cam.location = p0 + V((0, 0.14 * t, 0.04 * t))
    return frame


def text(s, size, m, depth=0.012):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.align_x, cu.align_y = s, size, depth, 0.004, "CENTER", "CENTER"
    cu.space_character = 1.12
    cu.materials.append(m)
    o = bpy.data.objects.new("text", cu)
    S.collection.objects.link(o)
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def shot_name():
    """Elisha Otis turns to us in front of the platform he made safe."""
    factory()
    rails(6.2)
    car = Car()
    car.place(0.55)
    line = Rope(0.046, car.hemp)
    line.set((0, 0, 0.55 + Car.TIE - 0.03), (0, 0, 9), 5)
    him = inventor("top")
    cam = camera((0.12, -4.9, 1.95), (0.02, -0.5, 1.66), 58, 1.5, (0, -1.1, 1.85))
    p0 = cam.location.copy()

    def frame(t):
        play(him, t, (0.0, -0.95, 0), 0.75 - 0.72 * float(keys(t, (0.0, 0), (0.8, 1))), 1.0, L=((0.5, IDLE["L"]), (1.1, (0.135, -0.19, 1.03))), R=((0.5, IDLE["R"]), (1.2, (-0.135, -0.18, 1.04))), head=((0, (0.3, 0.1, 0)), (0.7, (0, 0.0, 0.0)), (1.4, (0.0, 0.04, 0.09))), face=dict(smile=((0.3, 0.2), (1.2, 0.95))), gaze=((0, (0.5, 0.2)), (0.4, (0, 0))))
        cam.location = p0 + V((0, 0.14 * t, 0))
    return frame


def shot_today():
    """Now: someone in a lift presses a button and spots the name above it."""
    steel, dark, wall = clay("steelwall", (0.36, 0.39, 0.42), 0.35, 0.18, 2), clay("panel", (0.10, 0.11, 0.125), 0.4, 0.15), clay("liftwall", (0.42, 0.21, 0.09), 0.6, 0.25, 2)
    for x in (-1.15, -0.38, 0.39):
        box((x, 1.0, 2.0), (0.76, 0.08, 4.4), wall, 0.03)
    box((1.40, 1.0, 2.0), (1.22, 0.08, 4.4), steel, 0.03)
    box((0, 0, -0.05), (6, 4, 0.1), clay("lino", (0.10, 0.12, 0.15), 0.6, 0.2))
    box((1.12, 0.93, 1.55), (0.52, 0.06, 1.35), dark, 0.04)
    box((1.12, 0.89, 2.03), (0.44, 0.04, 0.17), clay("plate", (0.66, 0.68, 0.70), 0.3, 0.1), 0.02)
    o = text("OTIS", 0.135, clay("ink", (0.02, 0.022, 0.03), 0.5, 0.1))
    o.location = (1.12, 0.862, 2.03)
    tube([(-1.5, 0.86, 1.0), (0.75, 0.86, 1.0)], 0.028, steel)
    off, on = clay("button", (0.70, 0.68, 0.62), 0.4, 0.1), glow((1.0, 0.62, 0.18), 3.5)
    B = {}
    for i in range(4):
        for j in (-1, 1):
            q = (1.12 + 0.10 * j, 0.885, 1.76 - 0.155 * i)
            B[i, j] = mesh("btn", *merge([capsule((q[0], q[1], q[2]), (q[0], q[1] - 0.012, q[2]), 0.050, 0.048, 20)]), off)
    lit = B[1, -1].data
    p = Puppet(81, "now", "tan", "bun", (0.05, 0.028, 0.015), (0.60, 0.36, 0.04), (0.62, 0.60, 0.54), (0.05, 0.09, 0.20), size=0.98)
    world((0.7, 0.75, 0.82), 0.6)
    lamp("AREA", (0.2, -1.2, 3.4), 85, (1.0, 0.93, 0.82), 1.6, (0.6, 0.6, 1.4))
    lamp("AREA", (2.6, -2.2, 2.6), 45, (0.7, 0.85, 1.0), 1.4, (0.9, 0.8, 1.7))
    cam = camera((0.74, -3.0, 1.75), (0.74, 0.6, 1.46), 48, 2.0, (0.9, 0.7, 1.8))
    p0 = cam.location.copy()
    at, yaw, k = A([0.60, 0.46, 0]), 2.05, 0.98
    btn = rz(-yaw) @ (A([1.02, 0.80, 1.605]) - at) / k

    def frame(t):
        P_ = 0.95
        lit.materials[0] = on if t > P_ else off
        w = btn - rz(-yaw) @ A([0.10, 0.09, 0.0])
        play(p, t, at, yaw, 3.0, L=((0.05, IDLE["L"]), (0.85, tuple(w)), (1.1, tuple(w)), (1.7, (0.2, -0.2, 0.95))), head=((0.0, (0, -0.10, 0)), (1.2, (0.0, -0.05, 0)), (1.8, (-0.15, 0.24, 0.08))), gaze=((0, (0, -0.2)), (1.3, (0, 0.6))), face=dict(smile=((1.3, 0.2), (2.1, 1.0)), awe=((1.3, 0), (1.9, 0.5))))
        cam.location = p0 + V((0.05 * t, 0.16 * t, 0.0))
    return frame


ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--clip", nargs=2, type=float, help="seconds: render these frames into the folder --out")
ap.add_argument("--at", type=float, nargs="+", default=[2.0], help="the moments shown by stills; with several, --out needs a %%s")
ap.add_argument("--every", type=int, default=1)
ap.add_argument("--fast", action="store_true", help="numbers only")
args = ap.parse_args()
setup(args.pct, args.samples)
frame = globals()["shot_" + args.shot]()


def numbers(a, b):
    """How far a planted shoe creeps and the largest jump in speed between two frames."""
    pts, who = {}, [o for o in bpy.data.objects if o.name.split(".")[0] in ("shoe", "head", "hand") and len(o.data.vertices)]
    for f in range(round(a * FPS), round(b * FPS)):
        frame(f / FPS)
        for o in who:
            v = o.data.vertices
            n = min(len(v), 400)
            pts.setdefault(o.name, []).append(np.mean([v[i].co[:] for i in range(0, n, 8)], 0))
    for kind in ("shoe", "head", "hand"):
        q = {k: np.array(v) for k, v in pts.items() if k.startswith(kind)}
        if not q:
            continue
        acc = {k: np.linalg.norm(np.diff(v, 2, axis=0), axis=1) * 1000 for k, v in q.items()}
        print(args.shot, kind, len(q), "largest jump (mm, frame):", sorted(((round(float(v.max()), 1), int(v.argmax()) + 1, k) for k, v in acc.items()), reverse=True)[:3])


if args.fast:
    numbers(*(args.clip or (0, 3)))
elif args.clip:
    Path(args.out).mkdir(parents=True, exist_ok=True)
    for f in range(round(args.clip[0] * FPS), round(args.clip[1] * FPS), args.every):
        name = Path(args.out) / f"{f:04d}.jpg"
        if name.exists():
            continue
        t0 = time.time()
        frame(f / FPS)
        S.render.filepath = str(name)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(time.time() - t0, 1), flush=True)
else:
    for a in args.at:
        frame(a)
        S.render.filepath = args.out.replace("%s", f"{a:g}")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("STILL", a, round(time.time() - t0, 1), flush=True)
