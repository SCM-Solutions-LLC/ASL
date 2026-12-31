"""The shots of the out-of-fuel-jet short, in clay. Each returns frame(t), t in seconds from the start of its own shot.
  python scenes.py --shot jet --out /tmp/x.jpg --at 2 [--pct 50] [--samples 16]
  python scenes.py --shot jet --out /tmp/frames/jet --clip 0 5.2 --pct 57 --samples 4     (a stopped run carries on)
What is recorded and what is invented is listed in script/out-of-fuel-jet.txt."""
import argparse
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403
from kit import A, FPS, RF, S, SIZE, Puppet, Trek, blink, box, camera, capsule, clay, co, egg, glow, keys, lamp, merge, fuse, lump, mesh, planted, room, rot, rz, setup, spring, stance, surf, tube, wob, world  # noqa: E402
from plane import *  # noqa: E402,F403
import props  # noqa: E402
import outfit  # noqa: E402
from puppet import REST, WRITE_K, pen_hand  # noqa: E402
from detail import dress, ribbon  # noqa: E402

IDLE = {"L": (0.25, -0.07, 0.75), "R": (-0.25, -0.07, 0.75)}
WHITE, SHIRT, GREY = (0.62, 0.60, 0.54), (0.045, 0.14, 0.30), (0.075, 0.075, 0.085)


def k_(v):
    """A constant, or (time, value) keys."""
    return v if isinstance(v, (list, tuple)) and v and isinstance(v[0], tuple) else ((0, v),)


def play(p, t, at, yaw=0.0, sd=1.0, L=None, R=None, head=(0, 0, 0), face=None, gaze=(0, 0), lean=(0, 0), crouch=0.0, twist=0.0, grip=None, poles=None, feet=None, f=1.5, z=1.0, toe=None, arms=0.0, wrist=0.0, palm=None, down=None, write=None):
    """One actor standing at `at`. Everything can be keyed; arms settle without overshoot, eyes and head are eased. Nobody moves unless they are doing something."""
    k, at = p.size, A(at, float)
    sh = (0, 0, -0.012 - float(keys(t, *k_(crouch))))
    b, ft = planted(at, yaw, k, sh, feet or stance(at, yaw, k))
    hands = {s: spring(t, *k_(v if v is not None else IDLE[s]), f=f, z=z) for s, v in (("L", L), ("R", R))}
    fc = {n: float(keys(t, *k_(v))) for n, v in (face or dict(smile=0.3)).items()}
    hands["L"], hands["R"] = hands["L"] + A([0, 0.16 * arms, 0.03 * abs(arms)]), hands["R"] + A([0, -0.16 * arms, 0.03 * abs(arms)])
    g = {s: (hands[s] if c is None else c, ax) for s, (c, ax) in (grip or {}).items()}
    for s, c, w in [(s, c, 0.075) for s, (c, _) in g.items()] + ([(s, hands[s], wrist) for s in "LR"] if wrist else []):  # the wrist sits behind the fist, towards the shoulder
        d = c - A([0.17 if s == "L" else -0.17, 0, 1.18])
        hands[s] = c - d / np.linalg.norm(d) * w
    p.pose(b, yaw, keys(t, *k_(lean)), hands, poles or {}, ft, keys(t, *k_(head)), fc, blink(t, sd), keys(t, *k_(gaze)), g, float(keys(t, *k_(twist))) - 0.08 * arms, toe=toe, palm=palm, down=down, write=write)
    p.now = b
    return hands


EASY = {"L": ((-0.60, 0.80, 0.0), None, "relaxed"), "R": ((0.60, 0.80, 0.0), None, "relaxed")}  # palms towards the body all through a move, so that a hand never flips over


def stuck(p, name, V, F, m):
    """Something that rides on the head, given in head units (x to the figure's right, y forward, z up)."""
    o = mesh(name, A(V) * SIZE, F, m)
    p.extra.append((o, None))
    return o


def hold(o, c, d):
    """Turn a prop whose length is z along d, and put it at c."""
    o.location, o.rotation_euler = V(tuple(c)), V(tuple(d)).to_track_quat("Z", "Y").to_euler()


def world_of(p, yaw, q):
    return p.now + rz(yaw) @ (A(q, float) * p.size)


def nearer(cam, t, T, pos, look, lens):
    """A second, closer view that takes over at T seconds."""
    if t >= T:
        cam.location = pos
        cam.rotation_euler = (V(look) - V(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.dof.focus_distance = (V(look) - V(pos)).length




CAPT = dict(smile=0.1)


def headset(p):
    m, pad = clay("hs", (0.03, 0.03, 0.036), 0.5, 0.0), clay("hsp", (0.10, 0.10, 0.11), 0.6, 0.0)
    a = np.linspace(-0.12, math.pi + 0.12, 21)
    r, h = 0.117, 0.143
    stuck(p, "headset", *merge([capsule((r * math.cos(q), -0.012, h * math.sin(q) + 0.004), (r * math.cos(w), -0.012, h * math.sin(w) + 0.004), 0.0085, 0.0085, 10, 2) for q, w in zip(a, a[1:])]), m)
    stuck(p, "cup", *merge([egg((s * 0.112, -0.012, -0.012), (0.020, 0.032, 0.038)) for s in (-1, 1)]), pad)
    return p


def pearson(hs=False):
    """An invented captain in his forties. Not a likeness of Robert Pearson."""
    p = uniform(Puppet(61, "lab", "fair", "part", (0.16, 0.13, 0.11), SHIRT_, SHIRT_, NAVY, shirt=True), 4)
    outfit.shirt(p, SHIRT_, REST, "pilot", NAVY, pen=not hs)
    return headset(props.harness(p)) if hs else (props.badge(p), p)[1]


def quintal(hs=False):
    """An invented first officer."""
    p = uniform(Puppet(23, "lab", "fair", "crop", (0.045, 0.026, 0.014), SHIRT_, SHIRT_, NAVY, shirt=True, size=0.98), 3)
    outfit.shirt(p, SHIRT_, REST, "pilot", NAVY, pen=not hs)
    return headset(props.harness(p)) if hs else (props.badge(p), p)[1]


def mechanic(i=0):
    """Ground crew: orange working clothes and yellow ear defenders."""
    p = Puppet(33 + i, "lab", ("tan", "fair")[i % 2], ("crop", "part")[i % 2], ((0.03, 0.02, 0.012), (0.20, 0.09, 0.03))[i % 2], (0.72, 0.20, 0.015), (0.72, 0.20, 0.015), (0.045, 0.065, 0.12), shirt=True, size=(1.02, 0.97)[i % 2])
    dress(p, "bands", (0.85, 0.83, 0.62))
    outfit.shirt(p, (0.72, 0.20, 0.015), REST, "work", (0.045, 0.065, 0.12))
    m = clay("ears", (0.90, 0.58, 0.03), 0.45, 0.0)
    a = np.linspace(0, math.pi, 17)
    stuck(p, "ears", *merge([capsule((0.119 * math.cos(q), -0.012, 0.145 * math.sin(q)), (0.119 * math.cos(w), -0.012, 0.145 * math.sin(w)), 0.008, 0.008, 10, 2) for q, w in zip(a, a[1:])] + [egg((s * 0.114, -0.012, -0.008), (0.023, 0.034, 0.040)) for s in (-1, 1)]), m)
    return p


ON_YOKE = {"L": (0.150, -0.42, 1.06), "R": (-0.150, -0.42, 1.06)}


def fly(p, t, x, sd, w, turn=0.0, **kw):
    """A pilot in the seat at x with both hands on the control wheel; turn = the wheel's angle."""
    c = A([0, -0.42, 1.0])
    g = {}
    for s, d in (("L", 1), ("R", -1)):
        g[s] = (c / p.size + rot("Y", turn) @ A([d * 0.153, 0, 0.045]) / p.size, rot("Y", turn) @ A([0, 0.05, 1.0]))
    play(p, t, (x, 0, 0), 0.0, sd, grip=g, poles={"L": (0.9, 0.05, -0.6), "R": (-0.9, 0.05, -0.6)}, **kw)
    w.location, w.rotation_euler = (x, -0.42, 1.0 - 0.0), (0, turn, 0)


def cocklight(k=1.0):
    lamp("AREA", (-1.0, -2.6, 2.7), 62 * k, (1.0, 0.86, 0.70), 1.0, (0, 0, 1.4))
    lamp("AREA", (1.4, -2.2, 2.2), 26 * k, (0.55, 0.75, 1.0), 0.9, (0, 0, 1.4))
    lamp("AREA", (0, 0.9, 2.2), 14 * k, (0.7, 0.85, 1.0), 0.6, (0, 0, 1.3))


# ---- in the air ----------------------------------------------------------------------------------------------------------
def engine(e):
    """The main engine's flame under the spacecraft: a bright core in a pale plume, and its light."""
    core, plume = glow((1.0, 0.72, 0.40), 7), glow((1.0, 0.34, 0.07), 2.6)
    n = next(x for x in plume.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    n.inputs["Alpha"].default_value = 0.42
    a = own(e, mesh("core", *capsule((0, 0, -0.34), (0, 0, -0.66), 0.045, 0.004, 20, 6), core), mesh("plume", *capsule((0, 0, -0.35), (0, 0, -1.05), 0.072, 0.010, 28, 8), plume))
    a = [o for o in e.children if o.name.split(".")[0] in ("core", "plume")]
    li = lamp("POINT", (0, 0, -0.55), 0, (1.0, 0.60, 0.28), 0.10)
    li.parent = e

    def burn(q, t):
        for i, o in enumerate(a):
            k = max(q, 1e-3) * (1 + 0.07 * wob(t, 3 + i, 9))
            o.hide_render, o.scale = q < 0.02, (min(1.0, 0.4 + q) * 1.0, min(1.0, 0.4 + q) * 1.0, k)
            o.location = (0, 0, -0.34 * (1 - k))
        li.data.energy = 14 * q
    return burn


BURN = 2.4


def shot_arrive():
    """Mars swells up ahead; the spacecraft has turned its main engine forwards and lights it to slow down."""
    space((-0.8, -0.45, 0.35), 70)
    mars, e = marsball(A([0, 0, 0]), 3.0), probe()
    burn = engine(e)
    camera((-0.25, -4.4, 1.25), (0.05, 0, 1.18), 38, 8.0, (0, 0, 1.2))

    def frame(t):
        u = ease_(t / 5.4) * 0.5 + 0.5 * min(1.0, t / 5.4)
        k = 0.40 + 0.75 * u
        mars.scale = (k,) * 3
        bpy.data.objects["air"].scale, bpy.data.objects["air"].location = (k,) * 3, (0, 0, 0)
        mars.location = (3.0 - 0.75 * u, 8.0 - 1.2 * u, 0.25 - 0.55 * u)
        bpy.data.objects["air"].location = mars.location
        mars.rotation_euler = (0.2, 0.25, 0.015 * t)
        q = float(keys(t, (BURN, 0), (BURN + 0.35, 1)))
        e.location = (-0.42 + 0.05 * t - 0.03 * q, -0.2, 1.42 + 0.004 * wob(t, 2, 9) * q)
        e.rotation_euler = (0.22, -1.00 + 0.03 * t, -0.30)
        burn(q, t)
    return frame


def limb(cam_, look, lens):
    """Mars filling the lower part of the picture, and a path that runs away from us low over the ground and down behind the edge."""
    space((-0.70, -0.35, 0.50), 30)
    C0, R0_ = A([0.25, 5.2, -5.6]), 6.0
    mars, e = marsball(C0, R0_), probe()
    e.scale = (1.0,) * 3
    burn = engine(e)
    cam = camera(cam_, look, lens, 11.0, (0, 0.5, 1.2))

    def at(a, h, x):
        return C0 + A([x, (R0_ + h) * math.sin(a), (R0_ + h) * math.cos(a)])
    return mars, e, burn, cam, at


AWAY = 1.65


def shot_behind():
    """It races away over the edge of Mars, its engine still burning, sinks towards the ground and is gone behind the planet."""
    mars, e, burn, cam, at = limb((0.0, -6.2, 2.15), (0.10, 1.0, 1.15), 40)
    e0 = cam.rotation_euler.copy()

    def frame(t):
        u = max(0.0, t) / AWAY
        a = -1.02 + 0.62 * u + 0.80 * u * u
        h = 1.25 - 0.85 * min(1.0, u)
        e.location = tuple(at(a, max(h, 0.33), -0.55 + 0.85 * min(u, 1.3)))
        e.rotation_euler = (0.45 + 0.75 * u, -0.95, -0.35 + 0.25 * u)
        burn(1.0, t)
        mars.rotation_euler = (0.2 - 0.02 * t, 0.25, 0.0)
        cam.rotation_euler = e0
        cam.rotation_euler.rotate_axis("X", -0.012 * t)
    return frame


def shot_low():
    """Far too low: the ground tears past just under the spacecraft, and thin air begins to glow around it. What happened after that is not known, so the shot ends there."""
    space((-0.70, -0.45, 0.40), 40)
    C0, R0_ = A([0.0, 2.2, -7.32]), 8.0
    mars, e = marsball(C0, R0_), probe()
    hot = glow((1.0, 0.33, 0.06), 3.0)
    ST = streaks(130, 6, hot, (0.50, 0.42), 0.55)
    li = lamp("POINT", (0.75, -0.55, 0.95), 0, (1.0, 0.42, 0.12), 0.3)
    cam = camera((-0.55, -3.1, 1.55), (0.02, 0, 1.00), 36, 8.0, (0, 0, 1.2))
    p0 = cam.location.copy()

    def frame(t):
        mars.rotation_euler = (0.0, -0.16 * t - 0.3, 0.0)
        q = float(keys(t, (0.2, 0), (1.8, 1)))
        e.location = (0.05 + 0.012 * wob(t, 3, 14) * (0.3 + q), 0.010 * wob(t, 5, 12) * q, 1.33 - 0.07 * t + 0.014 * wob(t, 7, 15) * (0.3 + q))
        e.rotation_euler = (0.18 + 0.02 * wob(t, 1, 11) * q, 0.10 + 0.03 * wob(t, 2, 13) * q, -0.55)
        for o, y, z, w, k in ST:
            v = (t * 3.2 * k + w) % 1.0
            o.location = (1.05 - 3.1 * v, y * 0.7, 1.22 - 0.07 * t + z * 0.9 * (0.5 + 0.7 * v))
            s_ = q * math.sin(math.pi * min(1.0, v * 1.5)) if v < 0.667 else 0.0
            o.scale, o.hide_render = (0.4 + 0.8 * s_ * k, max(s_, 0.05) * 0.26, max(s_, 0.05) * 0.26), s_ < 0.12 or w > 0.25 + 0.75 * q
        li.data.energy = 9 * q * (1 + 0.25 * wob(t, 4, 9))
        cam.location = p0 + V((0, 0, 0.006 * wob(t, 6, 12) * q))
    return frame


def shot_ahead():
    """Back to the long way there: the spacecraft from behind, Mars a small red ball ahead."""
    space((-0.6, -0.7, 0.45), 70)
    mars = marsball(A([-1.55, 13.0, 3.9]), 1.15)
    e = probe()
    camera((0.55, -3.9, 1.30), (-0.02, 0, 1.30), 40, 8.0, (0, 0, 1.2))

    def frame(t):
        mars.rotation_euler = (0.2, 0.25, 0.03 * t)
        e.location = (0.10 - 0.05 * t, -0.1 + 0.12 * t, 1.05 + 0.02 * t)
        e.rotation_euler = (0.24, -0.16 + 0.02 * t, -0.85 + 0.05 * t)
    return frame


def deck(m, z=-2.4, n=26, seed=3, far=26):
    """A layer of cloud under the jet."""
    from detail import cloudfloor
    R = np.random.default_rng(seed)
    o = [(box((6, 20, z - 1.35), (200, 160, 0.3), cloudfloor(), 0.02), None, 0)]
    for i in range(n):
        o.append((cloud((0, 0, z - R.uniform(0, 0.5)), R.uniform(1.4, 2.6), seed + i, m), R.uniform(-14, 14), R.uniform(-1.5, far)))
    return o


def drift(o, t, v):
    for c, x, y in o:
        if x is None:
            c.location[0] = 6 - v * t
            continue
        c.location[0], c.location[1] = (x - v * t + 14) % 28 - 14, y


def shot_jet():
    """The opening: a passenger jet over the evening clouds, calm, both engines still running."""
    sky()
    j, m = Jet(), cloudm()
    low = deck(m, n=44)
    li = {s: lamp("POINT", (0.98, y, -0.06), 1.2, (1.0, 0.42, 0.10), 0.05) for s, y in (("L", 0.86), ("R", -0.86))}
    camera((6.3, -1.15, 0.42), (0.6, 0.0, -0.42), 47, 5.6, (1.2, 0, 0))

    def frame(t):
        j.at((0, 0, 0.35 - 0.03 * t), 0.0, 0.05 - 0.012 * t, 0.02 * math.sin(0.8 * t))
        for s in li:
            j.fan(s, 5 * t)
            j.burn(s, 1)
        drift(low, t, 1.6)
    return frame


def shot_cover():
    """The cover: the jet head-on over the clouds, both engines dark and still, one wing low."""
    wide = args.size[0] > args.size[1]
    sky((1.0, 0.46, 0.16), (0.40, 0.44, 0.72), (0.03, 0.10, 0.34), 0.9, 4.2, (0.70, -0.55, 0.30))
    j, m = Jet().dead(), cloudm()
    deck(m, -3.2, 44) if wide else deck(m, -3.1, 60, 8)
    if wide:
        camera((6.2, -1.3, -0.75), (0.6, 0.0, 0.30), 33, 8.0, (1.6, 0, 0))
    else:
        camera((6.3, -1.3, 0.35), (0.6, 0.0, 0.02), 45, 8.0, (1.6, 0, 0))

    def frame(t):
        j.at((0, 0, -0.05), 0.0, -0.045, 0.13)
    return frame


def shot_cruise():
    """The flight before the trouble: the same jet in warm light, both engines running."""
    sky()
    j, m = Jet(), cloudm()
    low = deck(m, n=44, seed=9)
    camera((4.6, 4.4, 0.55), (0.62, 0.0, -0.22), 36, 5.6, (0.6, 0.4, 0))

    def frame(t):
        j.at((-0.10 + 0.10 * t, 0, 0.03 * math.sin(0.9 * t)), 0.0, 0.0, 0.03 * math.sin(0.7 * t))
        for s in "LR":
            j.fan(s, 5 * t)
            j.burn(s, 1)
        drift(low, t, 1.6)
    return frame


def shot_crew():
    """Faces: the captain and the first officer look at each other."""
    w = cockpit()
    cap, fo = pearson(True), quintal(True)
    cocklight()
    camera((0.0, -3.35, 1.62), (0.0, 0, 1.20), 55, 2.8, (0, -0.1, 1.45))

    def frame(t):
        fly(cap, t, 0.43, 1.3, w[0], 0.0, head=((0.2, (0.0, -0.16, 0)), (0.8, (0.42, 0.02, 0.0))), gaze=((0.1, (0, -0.6)), (0.5, (0.6, 0))), face=dict(awe=((0.2, 0.2), (0.8, 0.8)), plead=0.3))
        fly(fo, t, -0.43, 2.4, w[1], 0.0, head=((0.5, (0.0, -0.14, 0)), (1.2, (-0.42, 0.02, 0.0))), gaze=((0.4, (0, -0.6)), (0.9, (-0.6, 0))), face=dict(awe=((0.4, 0.3), (1.1, 0.7)), plead=0.4))
    return frame


def shot_gauges():
    """Before takeoff: the screens work, but all three fuel windows stay dark. The view moves in on them."""
    world((0.6, 0.7, 0.85), 0.40)
    p = Panel((0, 0, 1.3))
    p.on(1)
    p.warn(0)
    lamp("AREA", (-1.2, -2.0, 2.8), 48, (1.0, 0.86, 0.68), 0.9, (0, 0, 1.7))
    lamp("AREA", (1.4, -1.8, 1.8), 16, (0.55, 0.75, 1.0), 0.8, (0, 0, 1.5))
    cam = camera((-0.02, -2.3, 1.98), (-0.06, 0, 1.82), 46, 4.0, (0, 0, 2.05))

    def frame(t):
        k = float(keys(t, (0.3, 0.0), (3.5, 1.0)))
        pos, look = A([-0.02, -2.48, 1.98]) * (1 - k) + A([-0.06, -2.10, 2.06]) * k, A([-0.06, 0, 1.82]) * (1 - k) + A([-0.06, 0, 1.96]) * k
        cam.location = V(tuple(pos))
        cam.rotation_euler = (V(tuple(look)) - V(tuple(pos))).to_track_quat("-Z", "Y").to_euler()
    return frame


def apron(low=(1.0, 0.80, 0.60)):
    """Under the right wing of the parked jet, a fuel truck behind."""
    sky(low, (0.60, 0.74, 0.90), (0.18, 0.38, 0.70), 0.75, 2.6, (-0.5, -0.7, 0.55))
    box((0, 4, -0.06), (24, 22, 0.12), concrete((0.34, 0.33, 0.31), 0.9, 2.6))
    props.apron_detail()
    wing, red, dark = clay("jetg", (0.42, 0.44, 0.47), 0.45, 0.06), clay("jetr", RED, 0.45, 0.06), clay("jetd", DARK, 0.4, 0.0)
    box((0, 0.55, 2.42), (7.0, 2.5, 0.26), wing, 0.10, (0.0, 0.05, 0))
    mesh("nacelle", *capsule((1.55, -0.55, 1.72), (1.55, 1.2, 1.72), 0.56, 0.50, 48, 5), clay("jetw", WHITE_, 0.45, 0.06))
    mesh("lip", *merge([capsule((1.55 + 0.52 * math.cos(a), -0.62, 1.72 + 0.52 * math.sin(a)), (1.55 + 0.52 * math.cos(b), -0.62, 1.72 + 0.52 * math.sin(b)), 0.06, 0.06, 12, 2) for a, b in zip(np.linspace(0, math.tau, 33), np.linspace(0, math.tau, 33)[1:])]), clay("lipm", (0.52, 0.54, 0.57), 0.3, 0.0))
    # the fuel truck
    yel, tank = clay("truck", (0.85, 0.46, 0.03), 0.5, 0.08), clay("tank", (0.66, 0.66, 0.63), 0.4, 0.06)
    mesh("tank", *capsule((-2.6, 6.2, 1.75), (0.7, 6.2, 1.75), 0.82, 0.82, 40, 8), tank)
    mesh("band", *cyl((-2.55, 6.2, 1.75), (-2.35, 6.2, 1.75), 0.845, 0.845), red)
    box((-1.0, 6.2, 0.75), (4.2, 1.5, 0.25), dark, 0.04)
    box((1.75, 6.2, 1.45), (1.2, 1.7, 1.7), yel, 0.16)
    box((1.75, 5.33, 1.75), (0.75, 0.04, 0.60), clay("glass", (0.10, 0.17, 0.22), 0.2, 0.0), 0.02)
    for x in (-2.2, -1.1, 1.7):
        mesh("tyre", *cyl((x, 5.24, 0.48), (x, 5.60, 0.48), 0.48, 0.48), dark)


def stick():
    """The measuring stick that slides down out of the wing: white, with marks."""
    e = empty("stick")
    own(e, mesh("rod", *capsule((0, 0, 0), (0, 0, 0.86), 0.017, 0.017), clay("rod", (0.82, 0.80, 0.72), 0.4, 0.0)))
    own(e, mesh("marks", *merge([capsule((0, 0, 0.10 + 0.05 * i), (0, 0, 0.108 + 0.05 * i), 0.0195, 0.0195, 16, 2) for i in range(15)]), clay("mark", (0.70, 0.04, 0.02), 0.5, 0.0)))
    return e


def scrawl(x0, y, R, n=34):
    """Handwriting as one joined line that cannot be read."""
    u, f, g = np.linspace(0, 1, n), R.uniform(0, 6, 3), R.uniform(0.7, 1.3, 3)
    w = R.uniform(0.026, 0.038)
    return [(x0 + w * a + 0.0022 * math.sin(26 * a * g[0] + f[0]), y + 0.0105 + 0.0052 * math.sin(26 * a * g[0] + f[0] + 1.4) * (0.65 + 0.5 * math.sin(7 * a * g[1] + f[1]))) for a in u]


def clipboard(rows=5):
    """A clipboard in the writer's own directions: x to the right, y up the page, z off the paper. Board, two sheets, a printed form with figures already filled in, a steel clip."""
    e = empty("clip")
    dk, blue = clay("formink", (0.10, 0.10, 0.12), 0.7, 0.0), clay("penink", (0.03, 0.08, 0.36), 0.5, 0.0)
    own(e, box((0, 0, 0), (0.23, 0.30, 0.011), clay("board", (0.30, 0.13, 0.04), 0.55, 0.0), 0.006),
        box((0.002, -0.013, 0.0072), (0.205, 0.262, 0.0035), clay("paper2", (0.70, 0.67, 0.55), 0.8, 0.0), 0.001),
        box((0, -0.010, 0.0095), (0.205, 0.262, 0.0025), clay("paper", (0.86, 0.84, 0.76), 0.8, 0.0), 0.001))
    z = 0.0112
    F = [capsule((-0.085, y, z), (0.085, y, z), 0.0009, 0.0009, 6, 2) for y in np.linspace(0.070, -0.125, 9)] + [capsule((x, 0.070, z), (x, -0.125, z), 0.0009, 0.0009, 6, 2) for x in (-0.085, -0.020, 0.032, 0.085)]
    F += [capsule((-0.085, 0.092, z), (-0.010, 0.092, z), 0.0034, 0.0034, 6, 2), capsule((-0.078, 0.081, z), (0.020, 0.081, z), 0.0014, 0.0014, 6, 2)]
    F += [capsule((-0.078, y + 0.008, z), (-0.078 + w, y + 0.008, z), 0.0020, 0.0020, 6, 2) for y, w in zip(np.linspace(0.0456, -0.125, 8), (0.044, 0.036, 0.048, 0.030, 0.042, 0.038, 0.046, 0.034))]
    own(e, mesh("form", *merge(F), dk))
    R, I = np.random.default_rng(4), []
    for y in np.linspace(0.0456, -0.125, 8)[:rows]:
        for x0 in (-0.014, 0.038):
            P = scrawl(x0, y, R)
            I += [capsule((*a, z), (*b_, z), 0.0012, 0.0012, 6, 2) for a, b_ in zip(P, P[1:])]
    if I:
        own(e, mesh("figures", *merge(I), blue))
    st = props.steel()
    own(e, box((0, 0.137, 0.013), (0.105, 0.028, 0.008), st, 0.003), mesh("spring", *capsule((-0.036, 0.143, 0.020), (0.036, 0.143, 0.020), 0.0065, 0.0065, 14, 3), st), mesh("lever", *capsule((0, 0.143, 0.020), (0, 0.166, 0.030), 0.010, 0.013, 14, 3, 0.4, (0, 0, 1)), st))
    return e


def pen():
    """The pen in a writing hand, nib at the origin, along z."""
    e = empty("biro")
    own(e, mesh("nib", *capsule((0, 0, 0), (0, 0, 0.012), 0.0012, 0.004, 10, 2), props.steel()), mesh("biro", *capsule((0, 0, 0.012), (0, 0, 0.128), 0.0062, 0.0062, 14, 3), clay("birom", (0.03, 0.09, 0.34), 0.3, 0.0)), mesh("cap", *capsule((0, 0, 0.128), (0, 0, 0.136), 0.0050, 0.0040, 12, 2), props.steel()))
    return e


def noting(p, t, at, yaw, sd, pad, biro, nib=((0, (0.045, -0.050)),), O=(0.000, -0.430, 1.085), tilt=0.62, hold_=False, **kw):
    """Standing and writing on a clipboard. The left hand has it by the left edge, fingers under it and thumb on top; the right hand writes on top of it, nib on the paper.
    nib: the pen's place on the page, keyed; hold_: the pen is lifted clear of the page."""
    k, O = p.size, A(O, float)
    M = np.column_stack([A([-1.0, 0, 0]), A([0, -math.cos(tilt), math.sin(tilt)]), A([0, math.sin(tilt), math.cos(tilt)])])  # the page's right, up and outwards
    n = A(keys(t, *nib), float)
    up = float(keys(t, *k_(hold_))) if hold_ else 0.0
    N = O + M @ A([n[0] / k, n[1] / k, 0.0125 / k + 0.035 * up])
    _, _, d, wr = pen_hand()
    f = A([0.94, 0.34, 0.0])  # the left hand comes in from the side, so neither wrist nor sleeve is ever under or through the board
    left = O + M @ (A([-0.115 / k, -0.045 / k, -0.036]) - 0.062 * f)
    play(p, t, at, yaw, sd, L=tuple(left), R=tuple(N + M @ (wr * WRITE_K)), write={"R": (N, M)}, palm={"L": (M[:, 2], M @ f, "edge")}, poles={"L": (1.0, 0.25, -0.45), "R": (-0.95, 0.35, -0.45)}, **kw)
    Q = rz(yaw) @ M
    pad.matrix_world = Matrix.Translation(V(tuple(world_of(p, yaw, O)))) @ Matrix(Q.tolist()).to_4x4()
    hold(biro, world_of(p, yaw, N), Q @ d)
    return N


def shot_sticks():
    """Fuel measured by hand: a mechanic draws the stick out of the wing, a pilot writes the figure down. Then again, at the next airport."""
    apron()
    m, cap, st, pad, biro = mechanic(0), quintal(), stick(), clipboard(), pen()
    cam = camera((-0.35, -4.4, 1.55), (0.0, 0, 1.38), 48, 4.0, (-0.1, 0, 1.6))
    PT = A([-0.62, -0.42, 0.0])

    def frame(t):
        u = t if t < 2.55 else t - 2.55 + 0.35
        z = float(keys(u, (0.5, 1.66), (1.5, 1.38)))
        yaw = 0.62
        at = A([-0.42, 0.02, 0])
        c = rz(-yaw) @ (A([PT[0] + 0.0, PT[1], z]) - at) / m.size
        play(m, t, at + (0, 0, 0), yaw, 1.2, grip={"R": (c, (0, 0, 1))}, L=(0.24, -0.10, 0.76), poles={"R": (-0.9, 0.3, -0.3)}, head=(-0.35, ((0.4, 0.34), (1.5, 0.10))[1][1] if u > 1.5 else 0.34 - 0.24 * float(keys(u, (0.5, 0), (1.5, 1))), 0), gaze=(-0.3, 0.3), face=dict(focus=0.15, smile=0.15), palm={"L": EASY["L"]})
        st.location = (PT[0], PT[1], z - 0.045)
        w = 0.012 * math.sin(11 * u) * float(keys(u, (1.3, 0), (1.5, 1)))  # small strokes once the stick is out
        noting(cap, t, (0.46 if t < 2.55 else 0.66, -0.05, 0), -0.80, 3.0, pad, biro, ((0, (0.045 + w, -0.055 + 0.3 * w)),), hold_=((0.9, 1.0), (1.35, 0.0)), head=((0.5, (-0.30, 0.14, 0)), (1.25, (-0.05, -0.30, 0))), gaze=((0.6, (-0.4, 0.2)), (1.1, (0, -0.7))), face=dict(focus=0.1, smile=0.15))
        if t >= 2.55:
            cam.location, cam.data.lens = (1.55, -3.3, 1.66), 49
            cam.rotation_euler = (V((-0.08, 0, 1.44)) - V((1.55, -3.3, 1.66))).to_track_quat("-Z", "Y").to_euler()
            cam.data.dof.focus_distance = 3.5
    return frame


def shot_what():
    """The captain alone, close: he does not understand it either."""
    w = cockpit()
    cap = pearson(True)
    cocklight()
    camera((0.10, -2.2, 1.56), (0.40, 0, 1.36), 56, 2.8, (0.43, -0.2, 1.45))

    def frame(t):
        fly(cap, t, 0.43, 1.0, w[0], 0.0, head=((0.1, (0.0, -0.12, 0.0)), (0.9, (-0.05, 0.03, 0.10))), gaze=((0.1, (0, -0.7)), (0.6, (0.0, 0.1))), face=dict(plead=((0.2, 0.3), (0.9, 0.7)), focus=0.3, awe=0.2))
    return frame


def book_(col):
    e = empty("book")
    own(e, box((-0.075, 0, 0), (0.15, 0.016, 0.21), clay("cover", col, 0.6, 0.0), 0.008, (0, 0, 0.25)), box((0.075, 0, 0), (0.15, 0.016, 0.21), clay("cover", col, 0.6, 0.0), 0.008, (0, 0, -0.25)))
    return e


def shot_cabin(full=False):
    """The passengers, every seat taken: a calm cabin on a summer evening. full: the same people once the engines have stopped, and nobody smiling."""
    wall, seat, bin_ = clay("wall", (0.62, 0.60, 0.54), 0.7, 0.08), clay("seat", (0.42, 0.045, 0.030), 0.8, 0.08), clay("bin", (0.70, 0.68, 0.62), 0.6, 0.08)
    world((0.75, 0.80, 0.9), 0.45)
    for s in (-1, 1):
        box((s * 1.27, 1.6, 1.4), (0.14, 7, 3.2), wall, 0.04)
        box((s * 0.95, 1.6, 2.22), (0.80, 7, 0.44), bin_, 0.10)
    box((0, 5.0, 1.4), (3, 0.1, 3.2), wall)
    box((0, 0.3, 2.62), (3, 9.6, 0.10), wall)
    box((0, 1.6, -0.05), (3, 9, 0.1), clay("carpet", (0.10, 0.13, 0.20), 0.95, 0.08))
    box((0, 4.9, 1.05), (0.42, 0.10, 2.1), clay("door", (0.35, 0.37, 0.38), 0.6, 0.08))
    for y in (-0.4, 1.0, 2.4):
        mesh("tube", *capsule((-0.12, y, 2.55), (0.12, y, 2.55), 0.03, 0.03), glow((1.0, 0.86, 0.66), 4))
    X, RISE = (-0.87, -0.37, 0.37, 0.87), 0.20  # every row sits a little higher than the one before it, so that all sixteen faces are seen
    red = (0.42, 0.045, 0.030)
    for r in range(4):
        for x in X:
            box((x, 0.27 + 1.05 * r, 0.80 + RISE * r), (0.44, 0.14, 1.0), seat, 0.07)
            box((x, 0.25 + 1.05 * r, 1.31 + RISE * r), (0.29, 0.10, 0.15), clay("rest", (0.72, 0.70, 0.62), 0.8, 0.0), 0.05)
    for x in X:  # the row in front, seen from behind
        box((x, -0.80, 0.52), (0.46, 0.14, 0.92), seat, 0.07)
    props.cabin_detail(X, red, RISE)
    # shirt or coat, hair, "now" a woman and "lab" a man, skin, hair colour, print
    C = [((0.10, 0.28, 0.30), "bun", "now", "tan", (0.05, 0.028, 0.015), None), ((0.62, 0.36, 0.05), "crop", "lab", "brown", (0.02, 0.014, 0.01), ("stripes", (0.80, 0.74, 0.55))),
         ((0.10, 0.16, 0.36), "ring", "lab", "fair", (0.36, 0.35, 0.33), ("check", (0.03, 0.05, 0.13))), ((0.40, 0.10, 0.22), "bun", "now", "fair", (0.30, 0.13, 0.04), ("dots", (0.80, 0.72, 0.66))),
         ((0.20, 0.30, 0.10), "part", "lab", "light", (0.04, 0.025, 0.015), ("check", (0.55, 0.52, 0.30))), ((0.62, 0.60, 0.52), "bun", "now", "dark", (0.015, 0.012, 0.01), None),
         ((0.42, 0.13, 0.04), "part", "lab", "fair", (0.12, 0.06, 0.03), ("stripes", (0.70, 0.60, 0.42))), ((0.06, 0.20, 0.34), "crop", "lab", "tan", (0.03, 0.02, 0.012), ("check", (0.62, 0.62, 0.58))),
         ((0.55, 0.42, 0.08), "bob", "now", "fair", (0.42, 0.24, 0.07), None), ((0.30, 0.42, 0.50), "ring", "lab", "light", (0.05, 0.045, 0.04), None),
         ((0.24, 0.10, 0.34), "bob", "now", "brown", (0.018, 0.013, 0.010), ("dots", (0.72, 0.66, 0.74))), ((0.52, 0.50, 0.44), "part", "lab", "tan", (0.025, 0.017, 0.012), ("stripes", (0.12, 0.20, 0.36))),
         ((0.08, 0.30, 0.18), "crop", "lab", "fair", (0.36, 0.17, 0.05), None), ((0.50, 0.16, 0.10), "bun", "now", "light", (0.03, 0.02, 0.014), ("dots", (0.80, 0.74, 0.60))),
         ((0.12, 0.13, 0.17), "part", "lab", "dark", (0.012, 0.010, 0.009), ("check", (0.42, 0.44, 0.50))), ((0.10, 0.34, 0.42), "bob", "now", "tan", (0.10, 0.045, 0.02), None)]
    P = []
    for i, (c, h, sx, sk, hc, pr) in enumerate(C):
        r, kid = i // 4, i == 1
        p = Puppet(70 + i, sx, sk, h, hc, c, c if sx == "lab" else (0.62, 0.60, 0.54), (0.10, 0.10, 0.13), shirt=sx == "lab", size=0.78 if kid else (0.86, 0.87, 0.85)[i % 3])
        P.append((p, X[i % 4], 1.05 * r, (0.16 if kid else 0.0) + RISE * r))
        outfit.shirt(p, c, REST, "plain") if sx == "lab" else outfit.coat(p, c, REST)  # sewn detail before the prints, so that pockets and collars stay plain
        if pr:
            dress(p, *pr)
    lamp("AREA", (0, -3.7, 2.45), 190, (1.0, 0.88, 0.72), 1.2, (0, 0.4, 1.4))
    lamp("AREA", (0, 1.2, 2.5), 40, (1.0, 0.88, 0.72), 0.9, (0, 2.2, 1.3))
    camera(*(((0.0, -2.95, 2.34), (0.0, 0.6, 1.27), 38, 9.0, (0, 0.9, 1.4)) if full else ((0.0, -3.3, 2.34), (0.0, 0.5, 1.27), 40, 9.0, (0, 0.7, 1.4))))
    H = dict(L=(0.13, -0.30, 0.93), R=(-0.13, -0.30, 0.93))
    seat_ = lambda x, y, z: (x + (0.060 if abs(x) > 0.5 else -0.010) * (1 if x > 0 else -1), y, z)  # noqa: E731

    def tense(t):
        """The engines are silent: everybody looks up and around, one after another."""
        for i, (p, x, y, z) in enumerate(P):
            a, d = -0.35 + 0.09 * ((i * 7) % 11), (0.42, -0.42, 0.15, -0.20)[(i * 3) % 4]
            play(p, t, seat_(x, y, z), 0.0, 1 + i, **H, head=((a, (0.0, -0.06, 0)), (a + 0.7, (d, 0.06, 0.04 * (i % 3 - 1)))), gaze=((a, (0, 0)), (a + 0.4, (d, 0.2))), face=dict(plead=((a, 0.4), (a + 0.6, 0.8)), awe=((a, 0.1), (a + 0.6, 0.35))))
    if full:
        return tense

    book = book_((0.05, 0.22, 0.36))

    def frame(t):
        for i, (p, x, y, z) in enumerate(P):
            kw, hands = dict(head=(0.05 * (i % 3 - 1), -0.03, 0), face=dict(smile=0.35)), H
            if i == 0:
                hands, kw = dict(L=(0.12, -0.32, 1.02), R=(-0.12, -0.32, 1.02)), dict(head=(0, -0.30, 0), gaze=(0, -0.7), face=dict(focus=0.2, smile=0.2))
            elif i == 1:
                kw = dict(head=((0.4, (-0.15, 0.0, 0)), (1.3, (0.55, 0.05, 0.0))), gaze=((0.3, (0, 0)), (0.8, (0.6, 0))), face=dict(smile=((0.6, 0.3), (1.4, 0.95))))
            elif i == 2:
                kw = dict(head=((0.7, (0.05, -0.05, 0)), (1.7, (-0.45, -0.10, 0.0))), gaze=((0.7, (0, 0)), (1.2, (-0.6, -0.1))), face=dict(smile=((1.2, 0.2), (2.0, 0.9))))
            elif i in (3, 9):
                kw = dict(head=(0.12, -0.16, 0.22 if i == 3 else -0.20), face=dict(shut=1.0, smile=0.1))
            elif i in (4, 7, 11, 13):  # neighbours chatting, or a look out of the window
                d, a = (0.45, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.40, 0.0, 0.0, 0.0, 0.50, 0.0, 0.42)[i], 0.25 + 0.11 * i
                kw = dict(head=((a, (0.0, -0.03, 0)), (a + 0.9, (d, 0.0, 0.03))), gaze=((a, (0, 0)), (a + 0.5, (d, 0))), face=dict(smile=((a, 0.3), (a + 0.9, 0.75))))
            play(p, t, seat_(x, y, z), 0.0, 1 + i, **hands, **kw)
        book.location, book.rotation_euler = V(tuple(world_of(P[0][0], 0.0, (0, -0.42, 1.06)))), (-0.65, 0, 0)
    return frame


def shot_full():
    return shot_cabin(True)


def shot_warn():
    """The warning lights up; its orange falls on the captain's face."""
    world((0.55, 0.65, 0.85), 0.28)
    p = Panel((0, 0, 1.3))
    lamp("AREA", (-1.2, -2.0, 2.8), 30, (1.0, 0.86, 0.68), 0.9, (0, 0, 1.7))
    lamp("AREA", (1.4, -1.8, 1.8), 12, (0.55, 0.75, 1.0), 0.8, (0, 0, 1.5))
    li = lamp("POINT", (0, -0.45, 2.33), 0, (1.0, 0.35, 0.04), 0.1)
    p.on(1)
    camera((-0.06, -2.3, 2.12), (-0.06, 0, 1.94), 46, 4.0, (0, 0, 2.3))

    def frame(t):
        q = 1.0 if t > 1.45 and not 1.75 < t < 1.92 and not 2.2 < t < 2.35 else 0.0
        p.warn(q)
        li.data.energy = 2.2 * q
    return frame


def shot_look():
    """Both pilots turn to the light on the panel."""
    w = cockpit()
    cap, fo = pearson(True), quintal(True)
    cocklight(0.85)
    lamp("POINT", (0.0, -0.95, 1.15), 5, (1.0, 0.36, 0.05), 0.15)
    camera((-0.20, -2.9, 1.58), (0.02, 0, 1.22), 50, 2.8, (0, -0.1, 1.45))

    def frame(t):
        fly(cap, t, 0.43, 1.7, w[0], 0.0, head=((0.05, (0.0, 0.02, 0)), (0.6, (-0.30, -0.14, 0.0))), gaze=((0.05, (0, 0)), (0.35, (-0.3, -0.6))), face=dict(awe=((0.2, 0.0), (0.8, 0.6)), focus=((0.8, 0), (1.4, 0.4))))
        fly(fo, t, -0.43, 2.9, w[1], 0.0, head=((0.15, (0.0, 0.02, 0)), (0.75, (0.30, -0.14, 0.0))), gaze=((0.15, (0, 0)), (0.45, (0.3, -0.6))), face=dict(awe=((0.3, 0.0), (0.9, 0.7))))
    return frame


def shot_turn():
    """The captain turns the wheel; the room leans with him."""
    w = cockpit()
    cap = pearson(True)
    cocklight()
    cam = camera((0.10, -2.55, 1.58), (0.38, 0, 1.28), 50, 2.8, (0.43, -0.2, 1.45))
    e0 = cam.rotation_euler.copy()

    def frame(t):
        a = float(keys(t, (0.4, 0.0), (1.8, 0.62)))
        fly(cap, t, 0.43, 1.9, w[0], -a, head=((0.5, (0.0, 0.0, 0)), (1.6, (0.12, 0.02, 0.10))), gaze=((0.5, (0, 0)), (1.0, (0.4, 0.1))), face=dict(focus=0.2, awe=0.1))
        cam.rotation_euler = e0
        cam.rotation_euler.rotate_axis("Z", 0.10 * float(keys(t, (0.7, 0), (2.4, 1))))
    return frame


def mapset():
    """The route on a clay map, seen from the south: lakes, a road, two pins. Places are roughly where they are; distances are not to scale."""
    world((0.75, 0.82, 0.95), 0.45)
    land, water, road = grassy((0.27, 0.34, 0.09), 0.35), clay("water", (0.045, 0.22, 0.42), 0.35, 0.05), clay("road", (0.66, 0.55, 0.34), 0.8, 0.0)
    box((0, 4, -0.10), (30, 30, 0.2), land, 0.05)
    mesh("lake", *merge([egg((x, y, 0.0), (a, b, 0.022)) for x, y, a, b in ((-0.10, 0.74, 0.36, 0.40), (-0.05, 1.05, 0.39, 0.42), (0.0, 1.40, 0.40, 0.45), (0.03, 1.75, 0.38, 0.45), (0.0, 2.15, 0.42, 0.5), (-0.05, 2.6, 0.52, 0.5), (1.35, 0.35, 0.16, 0.09), (1.55, 1.25, 0.20, 0.12), (0.95, -0.95, 0.22, 0.10), (-1.05, 1.35, 0.13, 0.30))]), water)
    tube([(-3, -1.32, 0.004), (-0.80, -1.18, 0.004), (3, -1.30, 0.004)], 0.018, road, 8)
    tube([(-0.80, -1.18, 0.004), (-0.62, -0.2, 0.004), (-0.52, 0.72, 0.004)], 0.014, road, 8)
    R = np.random.default_rng(5)
    T = [(R.uniform(0.55, 2.2), R.uniform(-0.75, 2.6)) for _ in range(70)]
    T += [(R.uniform(-2.4, -1.0), R.uniform(-0.8, 2.6)) for _ in range(60)] + [(R.uniform(-2.0, 2.4), R.uniform(-3.4, -1.62)) for _ in range(70)] + [(R.uniform(-0.4, 2.4), R.uniform(-1.15, -0.75)) for _ in range(14)]
    wet = [(-0.10, 0.74, 0.36, 0.40), (-0.05, 1.05, 0.39, 0.42), (0.0, 1.40, 0.40, 0.45), (0.03, 1.75, 0.38, 0.45), (0.0, 2.15, 0.42, 0.5), (-0.05, 2.6, 0.52, 0.5), (1.35, 0.35, 0.16, 0.09), (1.55, 1.25, 0.20, 0.12), (0.95, -0.95, 0.22, 0.10), (-1.05, 1.35, 0.13, 0.30)]
    dry = lambda x, y, g=0.05: all(((x - a) / (rx + g)) ** 2 + ((y - b) / (ry + g)) ** 2 > 1 for a, b, rx, ry in wet)  # noqa: E731
    built = lambda x, y: -1.02 < x < -0.52 and -1.52 < y < -1.08 or abs(y + 1.28) < 0.12 or abs(x + 0.55) < 0.10 and 0.55 < y < 1.05 or -0.86 < x < -0.46 and -1.2 < y < 0.75 and abs(x + 0.66 - 0.12 * (y + 0.2)) < 0.12  # noqa: E731
    for i, (x, y) in enumerate(T):
        if dry(x, y) and not built(x, y):
            tree((x, y, 0.0), R.uniform(0.13, 0.24), i)
    blades(9000, (-2.4, 2.4, -3.3, 2.8), 21, lambda x, y: not dry(x, y, 0.0) or built(x, y), (0.012, 0.030), wide=0.0032, per=4)
    R = np.random.default_rng(7)
    town = [box((-0.92 + 0.10 * (i % 4), -1.42 + 0.10 * (i // 4), 0.05), (0.065, 0.065, R.uniform(0.08, 0.24)), clay("house", ((0.66, 0.60, 0.50), (0.55, 0.30, 0.18), (0.45, 0.47, 0.50))[i % 3], 0.7, 0.0), 0.016) for i in range(12)]  # noqa: F841
    box((-0.55, 0.80, 0.008), (0.06, 0.34, 0.02), clay("strip", (0.20, 0.20, 0.21), 0.8, 0.0), 0.006, (0, 0, 0.25))
    lamp("AREA", (-2.4, -3.0, 4.5), 260, (1.0, 0.86, 0.66), 1.6, (0, 0, 0))
    lamp("AREA", (3.0, 1.5, 3.5), 90, (0.6, 0.78, 1.0), 1.6, (0, 0, 0))


def pin(at, col):
    m = clay("pin", col, 0.35, 0.0)
    e = empty("pin", at)
    own(e, mesh("pin", *merge([capsule((0, 0, 0.02), (0, 0, 0.30), 0.012, 0.030, 16, 4), egg((0, 0, 0.38), (0.105, 0.105, 0.105))]), m))
    return e


WPG, GIM = A([-0.72, -1.15, 0.0]), A([-0.62, 0.80, 0.0])


def path_(P, s):
    """Position and heading along a smooth line through P, s from 0 to 1."""
    P = A(P, float)
    n = len(P) - 1

    def at(u):
        u = min(max(u, 0), 1) * n
        i = min(int(u), n - 1)
        f = u - i
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]
        return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
    q, d = at(s), at(min(1, s + 0.01)) - at(max(0, s - 0.01))
    return q, math.atan2(d[1], d[0]), at


def dots(at, n, m):
    return [mesh("dot", *egg(tuple(at((i + 0.5) / n) * (1, 1, 0) + A([0, 0, 0.03])), (0.022, 0.022, 0.014)), m) for i in range(n)]


def _map(P, s0, s1, T, dive, show=None, cam_=None):
    mapset()
    pw, pg = pin(WPG, (0.80, 0.06, 0.03)), pin(GIM, (0.92, 0.50, 0.02))
    j = Jet()
    _, _, at = path_(P, 0)
    D = dots(at, 26, clay("dots", (0.86, 0.84, 0.76), 0.6, 0.0))
    camera(*(cam_ or ((0.20, -3.2, 4.4), (0.18, -0.10, 0.0), 45, 8.0, (0, 0, 0.2))))

    def frame(t):
        s = s0 + (s1 - s0) * float(keys(t, *T))
        q, h, _ = path_(P, s)
        q2, h2, _ = path_(P, min(1, s + 0.05))
        dh = (h2 - h + math.pi) % math.tau - math.pi
        j.at(tuple(q), h, -0.05 * dive, -1.0 * dh, 0.17)
        for i, o in enumerate(D):
            o.hide_render = (i + 0.5) / 26 > s - 0.03
        for p, t0 in ((pw, 0.15), (pg, show)):
            k = 0.0 if t0 is None else float(keys(t, (t0, 0.0), (t0 + 0.40, 1.0)))
            p.scale = (max(k, 1e-3),) * 3
            for o in p.children:
                o.hide_render = k < 0.01
    return frame


WAY = [(2.05, 1.05, 0.62), (1.35, 0.72, 0.60), (0.75, 0.32, 0.52), (0.28, 0.02, 0.42), (-0.02, -0.06, 0.34), (-0.30, 0.08, 0.28), (-0.46, 0.38, 0.20)]


def shot_route():
    """The map: one pin, Winnipeg, and the little jet on its way to it."""
    return _map(WAY, 0.15, 0.40, ((0.0, 0), (2.8, 1)), 1)


def shot_divert():
    """The second pin, much closer: Gimli. The jet swings towards it."""
    return _map(WAY, 0.42, 0.93, ((0.0, 0), (3.6, 1)), 1, 0.35)


def shot_engines():
    """The left engine runs down and stops. Then the right one."""
    sky()
    j, m = Jet(), cloudm()
    low = deck(m, n=30)
    cam = camera((2.55, 1.75, -0.18), (0.40, 0.80, -0.36), 44, 4.0, (0.9, 0.86, -0.4))
    li = {s: lamp("POINT", (0.98, y, -0.42), 0, (1.0, 0.42, 0.10), 0.05) for s, y in (("L", 0.86), ("R", -0.86))}
    T2 = 1.25

    def frame(t):
        j.at((0, 0, 0), 0, 0.0, 0)
        for s, t0 in (("L", 0.45), ("R", T2 + 0.20)):
            u = max(0.0, t - t0)
            j.fan(s, 5 * min(t, t0) + 5 * 0.45 * (1 - math.exp(-u / 0.45)))
            q = 1 - float(keys(t, (t0, 0), (t0 + 0.5, 1)))
            j.burn(s, q)
            li[s].data.energy = 1.2 * q
        drift(low, t, 1.6)
        nearer(cam, t, T2, (2.55, -1.75, -0.18), (0.40, -0.80, -0.36), 44)
    return frame


def shot_screens():
    """The four big screens go black; four small dials are all that is left."""
    world((0.55, 0.65, 0.85), 0.22)
    p = Panel((0, 0, 1.3))
    p.warn(1)
    lamp("AREA", (-1.2, -2.0, 2.8), 22, (1.0, 0.86, 0.68), 0.9, (0, 0, 1.4))
    lamp("AREA", (1.4, -1.8, 1.8), 10, (0.55, 0.75, 1.0), 0.8, (0, 0, 1.2))
    g = lamp("AREA", (0, -1.2, 1.3), 0, (0.45, 0.8, 1.0), 0.8, (0, 0, 1.3))
    camera((0.0, -2.85, 1.52), (0.0, 0, 1.36), 46, 4.0, (0, 0, 1.3))

    def frame(t):
        q = 1.0 if t < 1.20 else 0.25 if t < 1.30 else 0.8 if t < 1.45 else 0.0
        p.on(q)
        g.data.energy = 6 * q
    return frame


def shot_glide():
    """No engines, no sound: the jet slides down towards the clouds."""
    sky((1.0, 0.55, 0.30), (0.55, 0.58, 0.78), (0.09, 0.20, 0.46), 0.8, 3.0, (0.75, 0.35, 0.30))
    j, m = Jet().dead(), cloudm()
    low = deck(m, n=44)
    camera((-4.9, -4.4, 1.9), (0.3, 0, -0.35), 40, 5.6, (0, 0, 0))

    def frame(t):
        j.at((0.10 * t, 0, 0.50 - 0.22 * t), 0.0, -0.09, 0.03 * math.sin(0.7 * t))
        drift(low, t, 1.3)
    return frame


# ---- the airfield --------------------------------------------------------------------------------------------------------
def evening(k=0.75):
    return sky((1.0, 0.66, 0.40), (0.58, 0.68, 0.86), (0.13, 0.30, 0.60), k, 3.0, (-0.62, -0.62, 0.40))


def field(x0, x1, y0=-60, y1=120, seed=2):
    """Grass with a strip of concrete between x0 and x1, running away along y."""
    box((0, 30, -0.10), (160, 200, 0.16), grassy(GRASS, 0.8), 0.02)
    box(((x0 + x1) / 2, (y0 + y1) / 2, -0.055), (x1 - x0, y1 - y0, 0.10), concrete((0.36, 0.35, 0.33), 1.0, 2.8), 0.02)


def shot_strip():
    """Part of the old runway: a drag racing car in its lane, orange cones, a barrier."""
    evening()
    field(-4.2, 4.2)
    white, orange, steel = clay("paint", (0.80, 0.79, 0.74), 0.8, 0.0), clay("cone", (0.92, 0.26, 0.02), 0.6, 0.0), clay("rail", (0.60, 0.61, 0.62), 0.4, 0.0)
    box((0, 30, 0.0), (0.14, 90, 0.012), white, 0.004)
    for i in range(8):
        for j in range(2):
            box((-3.15 + 0.9 * i, 2.75 + 0.45 * j, 0.002), (0.45, 0.45, 0.012), white if (i + j) % 2 else clay("chk", (0.03, 0.03, 0.03), 0.8, 0.0), 0.004)
    for s in (-1, 1):
        box((s * 4.0, 20, 0.62), (0.10, 60, 0.30), steel, 0.03)
        for i in range(14):
            box((s * 4.0, -5 + 3.2 * i, 0.30), (0.12, 0.12, 0.60), steel, 0.02)
    for x, y in ((0.12, 0.6), (0.12, 2.0)):
        props.cone(x, y)
    props.strip_props()
    props.far_country()
    blades(2600, (-9, -4.25, -3, 22), 3)
    blades(900, (4.25, 9, -3, 22), 4)
    a, b = dragster((-1.25, 2.6, 0), -math.pi / 2), dragster((2.0, 7.2, 0), -math.pi / 2, (0.03, 0.18, 0.50))  # noqa: F841
    cam = camera((1.35, -4.6, 2.15), (-0.55, 1.6, 0.45), 40, 4.0, (-1.2, 1.6, 0.5))
    p0 = cam.location.copy()

    def frame(t):
        cam.location = p0 + V((0.10 * t, 0.12 * t, 0))
    return frame


def family():
    dad = Puppet(81, "lab", "tan", "part", (0.045, 0.028, 0.016), (0.10, 0.28, 0.33), (0.10, 0.28, 0.33), (0.10, 0.13, 0.20), shirt=True)
    mum = Puppet(47, "now", "fair", "bun", (0.33, 0.14, 0.04), (0.72, 0.42, 0.05), (0.66, 0.63, 0.55), (0.07, 0.10, 0.18), size=0.95)
    kid = Puppet(90, "lab", "tan", "crop", (0.05, 0.03, 0.018), (0.70, 0.08, 0.04), (0.70, 0.08, 0.04), (0.12, 0.16, 0.26), shirt=True, size=0.66)
    dress(dad, "check", (0.55, 0.52, 0.42))
    dress(kid, "stripes", (0.82, 0.78, 0.68))
    dress(mum, "dots", (0.86, 0.78, 0.60))
    return dad, mum, kid


def fire(at):
    """A small camp fire in a ring of stones."""
    x, y, z = at
    mesh("stones", *merge([egg((x + 0.30 * math.cos(q), y + 0.30 * math.sin(q), z + 0.04), (0.085, 0.075, 0.07)) for q in np.arange(9) * math.tau / 9]), clay("stone", (0.30, 0.29, 0.27), 0.9, 0.1))
    mesh("logs", *merge([capsule((x - 0.17, y - 0.08, z + 0.05), (x + 0.17, y + 0.08, z + 0.09), 0.04, 0.04, 12, 3), capsule((x - 0.14, y + 0.12, z + 0.05), (x + 0.15, y - 0.10, z + 0.10), 0.04, 0.04, 12, 3)]), clay("log", (0.16, 0.07, 0.03), 0.9, 0.0))
    f = [(mesh("flame", *merge([egg((0, 0, 0.11), (0.075, 0.075, 0.11)), capsule((0, 0, 0.12), (0, 0, 0.32), 0.060, 0.008, 16, 5)]), glow(c, k)), dx, dy, s) for dx, dy, s, c, k in ((0, 0, 1.0, (1.0, 0.36, 0.04), 4), (-0.09, 0.02, 0.7, (1.0, 0.24, 0.02), 3), (0.09, -0.02, 0.75, (1.0, 0.55, 0.08), 4))]
    li = lamp("POINT", (x, y - 0.05, z + 0.35), 9, (1.0, 0.48, 0.12), 0.12)

    def go(t):
        for i, (o, dx, dy, s) in enumerate(f):
            o.location, o.scale = (x + dx, y + dy, z + 0.06), (s, s, s * (1 + 0.16 * wob(t, i + 1, 2.2)))
        li.data.energy = 9 + 1.5 * wob(t, 3, 2.0)
    return go


def campset(back=True):
    grass = clay("tuft", (0.17, 0.27, 0.05), 0.95, 0.0)
    out = lambda x, y: (x - 0.05) ** 2 + (y + 0.55) ** 2 < 0.25  # noqa: E731
    blades(5200, (-3.6, 3.6, -2.2, 8), 4, out)
    flowers(46, (-3.2, 3.2, -1.6, 7), 5, out)
    camp_ = props.camp_props  # noqa: F841
    if back:
        props.camp_props()
        props.far_country(48)
        tent((-1.55, 2.6, 0), 0.35, (0.85, 0.30, 0.03), 1.15)
        tent((1.75, 4.9, 0), -0.25, (0.05, 0.30, 0.50), 1.15)
        caravan((-0.6, 8.2, 0), 0.10)
    tuft(90, (-4, 4, -1.6, 9), 4, grass, lambda x, y: abs(x) < 1.7 and -0.9 < y < 1.2)


def shot_camp():
    """Just past the strip: tents, a caravan, and a family round the fire."""
    evening(0.65)
    box((0, 30, -0.10), (160, 200, 0.16), grassy(GRASS, 0.8), 0.02)
    campset()
    dad, mum, kid = family()
    go = fire((0.05, -0.55, 0))
    stick_ = mesh("twig", *merge([capsule((0, 0, 0), (0, 0, 0.80), 0.013, 0.010, 10, 3)]), clay("twig", (0.22, 0.11, 0.04), 0.9, 0.0))
    mallow = mesh("mallow", *egg((0, 0, 0.80), (0.042, 0.042, 0.052)), clay("mallow", (0.85, 0.82, 0.76), 0.8, 0.0))
    camera((0.15, -5.0, 1.75), (0.02, 0.4, 1.02), 46, 4.0, (0, 0, 1.0))

    def frame(t):
        go(t)
        play(dad, t, (-0.72, 0.10, 0), 0.62, 1.0, L=(0.24, -0.12, 0.76), R=((0.4, IDLE["R"]), (1.2, (-0.16, -0.26, 1.10))), head=((0.6, (0.2, -0.12, 0)), (1.5, (0.45, 0.0, 0.05))), face=dict(smile=0.7, say=((0.6, 0), (0.9, 0.6), (1.2, 0.1), (1.5, 0.6), (1.9, 0))), palm=EASY)
        play(mum, t, (0.80, 0.12, 0), -0.62, 3.0, L=(0.15, -0.28, 1.0), R=(-0.13, -0.29, 0.98), head=((0.9, (-0.25, -0.05, 0)), (1.8, (-0.35, -0.22, 0.05))), face=dict(smile=((0.8, 0.5), (1.6, 0.95))), palm=EASY)
        c = A([-0.15, -0.46, 0.98])
        play(kid, t, (0.02, 0.42, 0), 0.0, 2.0, grip={"R": (c, (0.30, -0.70, -0.15))}, L=(0.22, -0.12, 0.78), head=((0.5, (0, -0.25, 0)), (1.6, (-0.30, 0.10, 0.0))), gaze=((0.5, (0, -0.5)), (1.2, (0, 0))), face=dict(smile=0.9), palm=EASY)
        w, d = world_of(kid, 0.0, c), A([0.25, -0.70, -0.05])
        for o in (stick_, mallow):
            hold(o, w - d / np.linalg.norm(d) * 0.05, d)
    return frame


def ground_(k=1.0):
    """The airfield from the air, for the model jet: fields, the lake shore and the runway along +x. The strip starts at x = 0 and is 13 long."""
    box((6, 0, -0.10), (90, 90, 0.2), grassy(GRASS, 0.7), 0.02)
    field_ = [crop(c, 0.45, i) for i, c in enumerate( ((0.42, 0.36, 0.08), (0.27, 0.17, 0.07), (0.30, 0.34, 0.09)))]
    R = np.random.default_rng(11)
    for i in range(26):
        x, y = R.uniform(-14, 30), R.choice([-1, 1]) * R.uniform(4.5, 20)
        box((x, y, 0.002 + 0.0008 * i), (R.uniform(3, 7), R.uniform(2.5, 5), 0.02), field_[i % 3], 0.006)
    road, white = concrete((0.21, 0.21, 0.21), 0.30, 2.2), clay("paint", (0.80, 0.79, 0.74), 0.8, 0.0)
    box((6.5, 0, 0.012), (13.4, 1.05, 0.05), road, 0.01)
    for i in range(18):
        box((1.4 + 0.66 * i, 0, 0.040), (0.36, 0.040, 0.008), white, 0.003)
    for i in range(8):
        box((0.35, -0.42 + 0.12 * i, 0.040), (0.50, 0.060, 0.008), white, 0.003)
    # taxiways, lanes, hedges and woods, so the land has a scale
    lane = clay("lane", (0.42, 0.37, 0.27), 0.95, 0.0)
    box((5.2, 1.9, 0.020), (9.5, 0.34, 0.03), road, 0.006)
    for x in (0.7, 5.2, 9.8):
        box((x, 1.15, 0.018), (0.34, 1.5, 0.03), road, 0.006)
    for x, y, L, a in ((4, -3.4, 60, 0.03), (8, 3.9, 60, -0.02), (-3.2, 0, 60, math.pi / 2 + 0.06), (17.5, 0, 60, math.pi / 2 - 0.04)):
        box((x, y, 0.030), (L, 0.09, 0.012), lane, 0.003, (0, 0, a))
    k_ = 0
    for x, y, n_, sx, sy in ((-1.0, -2.3, 16, 1.0, 0.3), (3.2, -2.6, 22, 1.6, 0.35), (8.5, -2.2, 18, 1.2, 0.5), (1.5, 3.0, 20, 1.4, 0.35), (7.5, 3.1, 22, 1.8, 0.35), (13.0, 2.6, 20, 0.9, 0.7), (20, -3, 60, 2.5, 2.5), (24, 6, 60, 3, 2), (-5.0, 3.2, 26, 2.2, 0.3), (-5.5, -3.4, 26, 2.2, 0.3)):
        for _ in range(n_):
            q = (R.normal(x, sx * 0.6), R.normal(y, sy * 0.6))
            if abs(q[1]) > 0.75 or not -1.0 < q[0] < 14.0:
                k_ += 1
                tree((*q, 0.01), R.uniform(0.22, 0.42), k_)
    blades(26000, (-9, 15, -5.2, 5.2), 23, lambda x, y: abs(y) < 0.60 and -0.4 < x < 13.4 or 0.4 < x < 10.1 and 1.6 < y < 2.15 or min(abs(x - 0.7), abs(x - 5.2), abs(x - 9.8)) < 0.22 and 0 < y < 2 or 13.6 < x < 15.4 and abs(y) < 1.0, (0.022, 0.060), wide=0.0060, per=4)
    for x, y, a, b, c in ((-6.2, -1.6, 4.5, 2.2, 0), (-7.5, 1.9, 5, 2.4, 2), (1.8, -4.8, 5, 2.4, 1), (7.4, -4.9, 5, 2.4, 0), (12.6, -2.0, 3.6, 2.6, 2), (-1.2, 5.1, 4, 2.2, 0), (4.0, 5.2, 5, 2.4, 2)):
        box((x, y, 0.024), (a, b, 0.02), field_[c], 0.006)
    # the racing end, and the camp behind it
    orange = clay("cone", (0.92, 0.26, 0.02), 0.6, 0.0)
    for s in (-1, 1):
        box((10.6, s * 0.48, 0.09), (4.6, 0.04, 0.10), clay("rail", (0.70, 0.70, 0.70), 0.4, 0.0), 0.01)
    for i in range(11):
        o = R.uniform(-1, 1, 2)
        mesh("tents", [(14.0 + 0.36 * (i % 4) + 0.06 * o[0] + a, -0.75 + 0.55 * (i // 4) + 0.06 * o[1] + b, 0.03 + c) for a, b, c in ((-0.13, -0.11, 0), (-0.13, 0.11, 0), (0.13, -0.11, 0), (0.13, 0.11, 0), (-0.13, 0, 0.17), (0.13, 0, 0.17))], [(0, 2, 5, 4), (1, 4, 5, 3), (0, 4, 1), (2, 3, 5)], (orange, clay("tb", (0.05, 0.30, 0.50), 0.8, 0.0), clay("tw", (0.78, 0.74, 0.62), 0.7, 0.0))[i % 3])


def shot_final():
    """One chance: the jet, silent, high above the only strip ahead of it."""
    evening()
    ground_()
    mesh("lake", *egg((26, 24, 0.02), (30, 14, 0.03)), clay("water", (0.05, 0.22, 0.40), 0.3, 0.0))
    j = Jet().dead()
    cam = camera((-11.6, -2.3, 5.1), (0.0, 0.05, 0.85), 48, 8.0, (-4, 0, 2.6))
    p0 = cam.location.copy()

    def frame(t):
        j.at((-4.2 + 0.42 * t, -0.25 + 0.08 * t, 2.55 - 0.14 * t), 0.02, -0.08, 0.05 * math.sin(0.9 * t))
        cam.location = p0 + V((0.36 * t, 0, -0.08 * t))
    return frame


def shot_glider():
    """His hobby: a small glider on a clear day, long thin wings, no engine at all."""
    from plane import _wing, loft
    sky((0.70, 0.84, 0.98), (0.26, 0.52, 0.90), (0.05, 0.20, 0.56), 0.85, 3.2, (-0.45, -0.7, 0.55), (1.0, 0.93, 0.80))
    box((0, 60, -9.0), (300, 300, 0.3), crop((0.20, 0.29, 0.07), 9.0, 0), 0.02)
    R = np.random.default_rng(4)
    cols = [crop(c, 2.6, i) for i, c in enumerate(((0.46, 0.40, 0.10), (0.28, 0.18, 0.08), (0.34, 0.38, 0.12)))]
    land = [(box((0, 0, -8.862 + 0.001 * i), (R.uniform(8, 16), R.uniform(8, 18), 0.04), cols[i % 3], 0.016), R.uniform(-45, 45), R.uniform(6, 90)) for i in range(40)]
    R2 = np.random.default_rng(9)
    for i in range(420):  # hedges, single trees and little woods between the fields
        g = i // 14
        Rg = np.random.default_rng(900 + g)
        x0, y0, turn_ = Rg.uniform(-45, 45), Rg.uniform(7, 80), Rg.uniform(0, math.pi)
        u, v = (R2.uniform(-5, 5), R2.normal(0, 0.18)) if g % 3 else (R2.normal(0, 1.3), R2.normal(0, 1.3))
        o = tree((0, 0, -8.86), R2.uniform(0.9, 1.7), i)
        land.append((o, x0 + u * math.cos(turn_) - v * math.sin(turn_), y0 + u * math.sin(turn_) + v * math.cos(turn_)))
    m = cloudm()
    far = [(cloud((0, 0, z), k, 20 + i, m), x, y) for i, (x, y, z, k) in enumerate(((-7.5, 17, 3.6, 1.7), (3.0, 22, 5.2, 1.9), (8.5, 16, 1.6, 1.3)))]
    e = empty("glider")
    white, red, dark = clay("gw", (0.80, 0.79, 0.75), 0.4, 0.04), clay("gr", RED, 0.4, 0.04), clay("gd", (0.05, 0.06, 0.08), 0.5, 0.0)
    X, n = np.linspace(-3.3, 1.75, 90), 48  # pod and boom, nose towards +x, cut open at the seat
    rows = []
    for x in X:
        r = 0.34 * max(0.02, 1 - (max(0, x - 0.45) / 1.31) ** 2.3) ** 0.62 if x > 0.45 else 0.34 if x > -0.2 else 0.085 + 0.255 * (1 - ease_((-0.2 - x) / 2.0))
        q = np.arange(n) * math.tau / n
        z = r * np.sin(q)
        up = 0.16 * ease_((-0.2 - x) / 2.0)
        if -0.18 < x < 0.80:
            z = np.minimum(z, 0.12)
        rows.append(np.column_stack([np.full(n, x), 0.80 * r * np.cos(q), z + up]))
    P, F = loft(rows, n)
    own(e, mesh("pod", P, F, [white, red], [1 if P[list(f)][:, 0].mean() > 1.22 else 0 for f in F]))
    for s in (-1, 1):
        own(e, mesh("wing", *_wing(0.60, 0.24, -0.20, -0.34, 0.05, 5.4, 0.26, 0.55, 0.045, 0.014, s), white), mesh("tip", *_wing(0.262, 0.236, -0.330, -0.341, 4.75, 5.42, 0.515, 0.552, 0.0215, 0.018, s), red), mesh("tail", *_wing(0.34, 0.20, -2.98, -3.10, 0.02, 0.85, 0.90, 0.92, 0.022, 0.012, s), white))
    own(e, mesh("fin", *_wing(0.60, 0.34, -2.68, -2.98, 0.10, 0.95, 0, 0, 0.035, 0.018, 1, vertical=True), red), box((0.31, 0, 0.06), (0.98, 0.46, 0.03), dark, 0.012))
    def skin(x, q, lift=0.004):
        """A point on the pod and its outward direction; q is the angle, 0 at the right side, going up."""
        i = float(np.interp(x, X, np.arange(len(X))))
        a_, b_ = rows[int(i)], rows[min(len(X) - 1, int(i) + 1)]
        c_ = a_ + (b_ - a_) * (i % 1)
        w_ = q / math.tau * n % n
        P_ = c_[int(w_) % n] + (c_[(int(w_) + 1) % n] - c_[int(w_) % n]) * (w_ % 1)
        N_ = P_ - c_.mean(0)
        N_ = N_ / np.linalg.norm(N_)
        return P_ + N_ * lift, N_

    def paint(pts, w_, m_, lift=0.004):
        q_ = [skin(x, q, lift) for x, q in pts]
        own(e, mesh("line", *ribbon([a for a, _ in q_], [b for _, b in q_], w_), m_))
    seam = clay("seam", (0.30, 0.31, 0.33), 0.6, 0.0)
    for x in (-2.35, -1.55, -0.62, 1.10):  # joints round the body
        paint([(x, q) for q in np.linspace(-math.pi * 0.98, -0.02 if x < 0.9 else 0.3, 40)], 0.008, seam)
    for s in (-0.42, math.pi + 0.42):  # a red stripe down each side
        paint([(x, s) for x in np.linspace(-2.3, 1.18, 60)], 0.055, red, 0.005)
        paint([(x, s - 0.28 * (1 if s < 1 else -1)) for x in np.linspace(-1.5, 1.14, 50)], 0.014, dark, 0.005)
    rim = [(x, yy) for x, yy in [(0.36 + 0.63 * math.cos(q), 0.272 * math.sin(q)) for q in np.linspace(0, math.tau, 61)]]
    own(e, mesh("rim", *merge([capsule((a[0], a[1], 0.125), (b[0], b[1], 0.125), 0.013, 0.013, 8, 2) for a, b in zip(rim, rim[1:])]), clay("rimm", (0.30, 0.31, 0.33), 0.4, 0.0)))
    hoop = [(0.36, 0.285 * math.cos(q), 0.09 + 0.62 * math.sin(q)) for q in np.linspace(0.06, math.pi - 0.06, 40)]
    own(e, mesh("hoop", *merge([capsule(A(a) * (1, 0.84, 0.84) + (-0.36, 0, 0.015), A(b) * (1, 0.84, 0.84) + (-0.36, 0, 0.015), 0.008, 0.008, 6, 2) for a, b in zip(hoop, hoop[1:])]), seam))
    cx, cf = egg((0, 0, 0), (0.66, 0.285, 0.62))
    own(e, mesh("canopy", cx + (0.36, 0, 0.09), [f for f in cf if np.mean(cx[list(f)][:, 2]) > 0.0], seethrough((0.85, 0.93, 1.0), 0.045)))
    him = headset(pearson())
    for o in list(him.shoes.values()) + [him.parts[0][0]]:
        o.hide_render = True  # his legs are inside the nose
    him.size = 0.62
    camera((2.75, -3.3, 0.95), (0.26, 0, 0.27), 62, 4.0, (0.4, -0.1, 0.5))

    def frame(t):
        z = 0.05 * math.sin(0.8 * t)
        e.location, e.rotation_euler = (0, 0, z), (0.04 * math.sin(0.7 * t + 0.4), 0.0, 0.0)
        play(him, t, (0.22, 0, -0.545 + z), math.pi / 2, 1.0, L=(0.10, -0.20, 0.98), R=(-0.10, -0.20, 0.98), head=((0.4, (0.0, 0.0, 0)), (1.4, (-0.62, 0.0, 0.0))), face=dict(smile=((0.6, 0.4), (1.5, 1.0))))
        for o, x, y in land:
            o.location[0], o.location[1] = (x - 1.6 * t), y
        for o, x, y in far:
            o.location[0], o.location[1] = x - 0.5 * t, y
    return frame


def ease_(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def streaks(n, seed, m, spread=(1.6, 0.9), L=0.55):
    R = np.random.default_rng(seed)
    return [(mesh("streak", *capsule((-L / 2, 0, 0), (L / 2, 0, 0), 0.016, 0.016, 8, 3), m), R.uniform(-spread[0], spread[0]), R.uniform(-spread[1], spread[1]), R.uniform(0, 1), R.uniform(0.8, 1.2)) for _ in range(n)]


def shot_slip():
    """The side-slip: the jet comes down the approach with its nose turned away from the way it is going, one wing low."""
    evening()
    ground_()
    j = Jet(True).dead()
    cam = camera((4.3, -0.62, 0.72), (-2.4, 0.02, 1.12), 46, 8.0, (-2.4, 0, 1.4))

    def frame(t):
        q = float(keys(t, (0.4, 0), (1.7, 1)))
        u = 0.62 * t
        x, z = -4.9 + u * 0.92, 2.55 - 0.20 * t - 0.10 * q * max(0, t - 1.0)
        c = A([x, 0.0, z])
        j.at(tuple(c), -0.55 * q, -0.10, -0.34 * q)
        nearer(cam, t, 2.6, (-8.4, 0.35, 4.3), (-1.0, 0.0, 1.35), 40)  # from behind: the nose points off to one side of the runway ahead
    return frame


def scroll(speed, dur):
    """Distance rolled after t seconds, from `speed` down to `speed[1]`."""
    a, b = speed
    return lambda t: a * t - (a - b) * t * t / (2 * dur)


def runwayside(jet_kw=True):
    """The jet stands still in the frame; the airfield runs past it."""
    evening()
    roll = [box((0, 0, -0.10), (150, 90, 0.2), grassy(GRASS, 0.35), 0.02), box((0, 0, 0.0), (150, 2.3, 0.06), concrete((0.30, 0.295, 0.285), 0.40, 2.2), 0.01)]
    white, post = clay("paint", (0.80, 0.79, 0.74), 0.8, 0.0), clay("post", (0.85, 0.30, 0.03), 0.6, 0.0)
    R = np.random.default_rng(3)
    mv = []
    for i in range(26):
        mv.append((box((0, -0.10, 0.035), (0.75, 0.07, 0.008), white, 0.003), 1.5 * i, 39.0, -0.10, 0.035))
    for i in range(20):
        mv.append((mesh("light", *merge([capsule((0, 0, 0), (0, 0, 0.09), 0.018, 0.018, 10, 3), egg((0, 0, 0.11), (0.032, 0.032, 0.030))]), post), 1.95 * i, 39.0, -1.32, 0.0))
    for i in range(46):
        h = R.uniform(0.35, 0.75)
        mv.append((tree((0, 0, 0), h * 1.9, i), R.uniform(0, 39), 39.0, R.uniform(9, 16), 0.0))
    for i in range(60):
        mv.append((tree((0, 0, 0), R.uniform(0.35, 0.7), i), R.uniform(0, 39), 39.0, R.uniform(8.0, 9.5), 0.0))
    for a, y0, y1, n_ in ((0, -6.3, -1.20, 13000), (1, 1.20, 9, 9000)):  # grass on both sides: three equal lengths that take turns
        for o in blades(n_, (0, 39, y0, y1), 40 + a, None, (0.030, 0.085), wide=0.0075):
            for i in range(3):
                q = o if i == 0 else bpy.data.objects.new("blades", o.data)
                if i:
                    S.collection.objects.link(q)
                mv.append((q, 39.0 * i, 117.0, 0.0, 0.0))

    def go(s):
        for o in roll:
            o.location[0] = -s
        for o, x, L, y, z in mv:
            o.location = ((x - s + L / 2) % L - L / 2, y, z)
    return go


def puffs(n, seed, m):
    R = np.random.default_rng(seed)
    return [(cloud((0, 0, 0), 1.0, i, m), R.uniform(0, 1), R.uniform(-0.3, 0.3), R.uniform(0.5, 0.9)) for i in range(n)]


TOUCH = 0.92


def shot_touch():
    """The main wheels hit in a burst of smoke, the nose still up."""
    go = runwayside()
    j = Jet(True).dead()
    sm = clay("smoke", (0.62, 0.61, 0.60), 1.0, 0.0)
    PF = puffs(12, 2, sm)
    SP = [(mesh("spark", *egg((0, 0, 0), (0.030, 0.012, 0.012)), glow((1.0, 0.55, 0.12), 14)), w, a, b) for w, a, b in np.random.default_rng(8).uniform(0, 1, (30, 3))]
    li = lamp("POINT", (2.1, -0.3, 0.12), 0, (1.0, 0.45, 0.10), 0.05)
    cam = camera((0.9, -7.0, 1.35), (0.15, 0, 0.42), 40, 5.6, (0, -0.5, 0.7))
    H, D, T0, T1 = 0.80 + 0.03, 0.55, TOUCH, 9.0  # touch-down; the nose comes down in shot_nose
    s = scroll((7.0, 0.35), 4.3)

    def frame(t):
        go(s(t))
        down = float(keys(t, (-0.4, 0), (T0, 1)))
        pitch = 0.075 - 0.075 * float(keys(t, (T0 + 0.1, 0), (T1 - 0.25, 1))) - 0.205 * float(keys(t, (T1, 0), (T1 + 0.45, 1)))
        # turn about the main wheels
        w = A([-0.28, 0, -0.80])
        R = rot("Y", -pitch)
        c = A([-0.28, 0, 0.03 + D * (1 - down) * 0.5]) - R @ w
        j.at((c[0], 0, c[2]), 0, pitch, 0)
        j.nose.rotation_euler = (0, 1.45 * float(keys(t, (T1 - 0.05, 0), (T1 + 0.40, 1))), 0)
        for o, w_, y, k in PF:
            u = t - T0 - 0.55 * w_
            q = max(0.0, u)
            o.hide_render = u < 0 or u > 1.1
            o.location, o.scale = (-0.45 - 2.6 * q, (-0.44 if y < 0 else 0.44) + y, 0.10 + 0.34 * q), (max(1e-3, k * (0.05 + 0.34 * q) * min(1, 2.6 * (1.1 - q))),) * 3
        rub = float(keys(t, (T1 + 0.35, 0), (T1 + 0.5, 1), (3.5, 1), (4.0, 0)))
        for o, w_, a, b in SP:
            u = ((t * 2.2 + w_) % 1.0) * 0.45
            o.hide_render = rub < 0.05 + 0.9 * w_
            o.location = (1.95 - (3.6 + 2.0 * a) * u, -0.30 * (b - 0.35) * (1 + 3 * u), 0.05 + 1.5 * a * u - 3.0 * u * u if 0.05 + 1.5 * a * u - 3.0 * u * u > 0.04 else 0.04)
        li.data.energy = 5 * rub * (1 + 0.3 * wob(t, 2, 6))
        nearer(cam, t, T1 - 0.35, (3.6, -3.6, 0.72), (1.45, 0, 0.32), 44)
    return frame


FOLD, HIT = 1.22, 1.92


def shot_nose():
    """Low on the runway, right in front of it: the nose wheel folds, the nose drops, hits the concrete and throws up sparks, dust and chips."""
    go = runwayside()
    j = Jet(True).dead()
    dust = clay("smoke", (0.50, 0.48, 0.45), 1.0, 0.0)
    PF = puffs(20, 5, dust)
    R = np.random.default_rng(8)
    hot = [glow(c, k) for c, k in (((1.0, 0.30, 0.03), 8), ((1.0, 0.52, 0.12), 11))]
    SP = [(mesh("spark", *capsule((-0.5, 0, 0), (0.5, 0, 0), 0.02, 0.07, 6, 2), hot[i % 2]), *R.uniform(0, 1, 5)) for i in range(230)]
    CH = [(mesh("chip", *egg((0, 0, 0), A([1, 0.8, 0.6]) * R.uniform(0.008, 0.022)), clay("chip", (0.27, 0.265, 0.255), 0.9, 0.0)), *R.uniform(0, 1, 4)) for _ in range(40)]
    li = lamp("POINT", (2.25, -0.35, 0.10), 0, (1.0, 0.45, 0.10), 0.05)
    cam = camera((3.95, -1.00, 0.27), (2.02, -0.02, 0.40), 40, 5.6, (2.2, -0.1, 0.4))
    p0, e0 = cam.location.copy(), cam.rotation_euler.copy()
    s = scroll((6.0, 2.6), 4.5)
    LOW = -0.205

    def frame(t):
        go(s(t) + 3.0)
        u = max(0.0, t - FOLD) / (HIT - FOLD)
        if u < 1:
            pitch = LOW * u ** 2.2 + 0.004 * wob(t, 3, 9)
        else:  # one short bounce, then it grinds
            v = t - HIT
            pitch = LOW + 0.050 * math.exp(-5.5 * v) * abs(math.sin(11.0 * v)) + 0.0025 * wob(t, 5, 12)
        Ry = rot("Y", -pitch)
        c = A([-0.28, 0, 0.03]) - Ry @ A([-0.28, 0, -0.80])
        j.at((c[0], 0, c[2]), 0, pitch, 0)
        shimmy = 0.10 * math.sin(38 * t) * float(keys(t, (0.35, 0), (FOLD, 1)))
        j.nose.rotation_euler = (0, 1.50 * min(1.0, u) ** 0.8, shimmy * (1 - min(1.0, u)))
        v = t - HIT
        nose = A([2.02, 0.0, 0.04])
        for o, w, a, b, d, e_ in SP:
            if w < 0.45:  # the burst at the moment it hits
                q, live = v, 0 <= v < 0.35 + 0.5 * a
                vel = A([1.6 - 4.4 * a, (b - 0.62) * 4.6, 1.0 + 2.8 * d])
            else:  # and then a steady stream
                q = ((t * 1.9 + e_) % 1.0) * 0.55
                live = v > q + 0.02
                vel = A([-1.2 - 3.4 * a, (b - 0.60) * 3.4, 0.4 + 1.8 * d])
            q = max(q, 0.0)
            pos = nose + A([0.12 * (d - 0.5), 0.30 * (b - 0.5), 0]) + vel * q - A([0, 0, 3.6]) * q * q
            way = vel - A([0, 0, 7.2]) * q
            live = live and pos[2] > 0.03
            o.hide_render = not live
            if live:
                o.location = tuple(pos)
                o.rotation_mode = "QUATERNION"
                o.rotation_quaternion = V(way).to_track_quat("X", "Z")
                k = 0.10 * (1 - 0.6 * q)
                o.scale = (k * (0.7 + 0.8 * a), k, k)
        for o, a, b, d, e_ in CH:
            vel = A([2.0 - 5.0 * a, (b - 0.6) * 4.0, 1.4 + 2.6 * d])
            pos = nose + vel * max(v, 0) - A([0, 0, 4.9]) * max(v, 0) ** 2
            o.hide_render = v < 0 or pos[2] < 0.03
            o.location, o.rotation_euler = tuple(pos), (9 * v * a, 11 * v * b, 0)
        for i, (o, w, y, k) in enumerate(PF):
            if i < 11:
                q, live = v - 0.05 * w, 0 <= v - 0.05 * w < 1.5
                pos = A([1.9 - 3.4 * max(q, 0) * (0.75 + 0.5 * w), (0.35 + 1.1 * (1 - math.exp(-2.5 * max(q, 0)))) * (-1 if i % 2 else 1) * (0.5 + abs(y) * 2), 0.05 + 0.30 * max(q, 0)])
                size = 0.50 * k * (1 - math.exp(-5 * max(q, 0))) * max(0.0, 1 - max(q, 0) / 1.5) ** 0.5
            else:
                q = (t * 0.9 + w) % 1.0
                live = v > q + 0.1
                pos = A([1.8 - 3.2 * q, y * 1.6 * (0.4 + q), 0.06 + 0.34 * q])
                size = 0.46 * k * math.sin(math.pi * q)
            o.hide_render = not live or size < 0.01
            o.location, o.scale = tuple(pos), (max(size, 1e-3),) * 3
        glowq = 0.0 if v < 0 else 1.0 + 3.0 * math.exp(-6 * v)
        li.data.energy = 7 * glowq * (1 + 0.35 * wob(t, 2, 7))
        # the blow goes through the camera: one hard knock that dies away, then a faint tremble
        k = 0.0 if v < 0 else math.exp(-5.0 * v)
        cam.location = p0 + V((0.0, 0.0, -0.05 * k * math.cos(34 * v))) + V((0.10 * t, 0, 0))
        cam.rotation_euler = e0
        cam.rotation_euler.rotate_axis("X", 0.016 * k * math.sin(40 * v) + (0.0012 * wob(t, 4, 9) if v > 0 else 0))
        cam.rotation_euler.rotate_axis("Z", 0.010 * k * math.sin(31 * v))
    return frame


def shot_stop():
    """Seen from the camp: the jet slides towards the families, nose on the ground, and stops."""
    evening()
    box((0, 30, -0.10), (160, 200, 0.16), grassy(GRASS, 0.8), 0.02)
    box((0, 52, -0.02), (15, 86, 0.06), concrete((0.30, 0.295, 0.285), 2.0, 2.4), 0.01)
    white = clay("paint", (0.80, 0.79, 0.74), 0.8, 0.0)
    for i in range(12):
        box((0, 13 + 6 * i, 0.016), (0.35, 3.0, 0.012), white, 0.004)
    tent((-2.05, 3.6, 0), 2.9, (0.85, 0.30, 0.03), 1.1)
    tent((2.35, 4.8, 0), 3.4, (0.05, 0.30, 0.50), 1.1)
    blades(5200, (-4, 4, -2.2, 9), 6)
    flowers(50, (-3.5, 3.5, -1.5, 8.5), 6)
    props.far_country(110)
    dad, mum, kid = family()
    j = Jet(True).dead()
    for o in j.nose.children:  # folded away under the nose
        o.hide_render = True
    sm = clay("smoke", (0.62, 0.61, 0.60), 1.0, 0.0)
    PF = puffs(12, 4, sm)
    K = 6.2
    camera((0.35, -4.6, 1.95), (0.05, 6, 1.95), 42, 5.6, (0, 6, 1.6))

    def frame(t):
        y = float(keys(t, (-2.2, 66), (1.50, 25.5)))
        R = rot("Y", 0.205)
        c = R @ A([-0.28, 0, -0.80])
        j.at((0.3, y, 0.05 - c[2] * K), -math.pi / 2, -0.205, 0, K)
        sp = max(0, 1 - max(0, t) / 1.7)
        for i, (o, w, a, k) in enumerate(PF):
            u = (t * 0.8 + w) % 1.0
            o.location = (0.3 + a * 9, y - 9 + 14 * u, 0.6 + 1.6 * u)
            q = k * (0.5 + 1.5 * u) * sp ** 0.7 * math.sin(math.pi * u)
            o.scale, o.hide_render = (max(q, 1e-3),) * 3, q < 0.05
        for p, x, yy, sd in ((dad, -0.74, 1.0, 1), (mum, 0.86, 1.2, 2), (kid, 0.08, 0.7, 3)):
            up = float(keys(t, (0.0 + 0.10 * sd, 0), (0.6 + 0.10 * sd, 1)))
            play(p, t, (x, yy, 0), math.pi - 0.25 * (1 if x < 0 else -1), sd, L=((0.1, IDLE["L"]), (0.75, (0.30, -0.24, 1.02 + 0.25 * (sd == 2)))), R=((0.1, IDLE["R"]), (0.75, (-0.30, -0.24, 1.02 + 0.25 * (sd == 2)))), lean=(-0.08 * up, 0), head=(0, 0.02, 0), face=dict(awe=0.7), palm=EASY)
    return frame


def shot_safe():
    """Everyone is out: the captain and passengers on the grass, the jet behind them with its nose on the ground."""
    evening()
    box((0, 30, -0.10), (160, 200, 0.16), grassy(GRASS, 0.8), 0.02)
    j = Jet(True).dead()
    for o in j.nose.children:  # folded away under the nose
        o.hide_render = True
    c = rot("Y", 0.205) @ A([-0.28, 0, -0.80])
    j.at((-2.8, 17, 0.0 - c[2] * 4.6), 0.12, -0.205, 0, 4.6)
    blades(5200, (-4, 4, -2.2, 10), 6)
    flowers(50, (-3.5, 3.5, -1.5, 9), 6, lambda x, y: abs(x) < 1.0 and abs(y) < 0.5)
    props.far_country(70)
    cap = pearson()
    a = Puppet(70, "now", "tan", "bun", (0.05, 0.028, 0.015), (0.10, 0.28, 0.30), (0.62, 0.60, 0.54), (0.10, 0.10, 0.13), size=0.96)
    b = Puppet(71, "lab", "brown", "crop", (0.02, 0.014, 0.01), (0.62, 0.36, 0.05), (0.62, 0.36, 0.05), (0.10, 0.10, 0.13), shirt=True, size=0.68)
    outfit.coat(a, (0.10, 0.28, 0.30), REST, (0.10, 0.10, 0.13))
    outfit.shirt(b, (0.62, 0.36, 0.05), REST, "plain", (0.10, 0.10, 0.13), pen=False)
    camera((0.15, -4.6, 1.70), (0.02, 0.6, 1.24), 46, 5.6, (0, 0, 1.3))

    def frame(t):
        play(cap, t, (0.52, 0.0, 0), -0.30, 1.0, head=((0.2, (0.0, -0.10, 0)), (0.9, (-0.20, 0.0, 0.05))), face=dict(smile=((0.2, 0.3), (1.0, 0.95)), spent=((0.2, 0.4), (0.9, 0.0))), palm=EASY)
        play(a, t, (-0.55, 0.10, 0), 0.25, 3.0, R=(-0.31, -0.13, 0.80), L=((0.2, (0.31, -0.13, 0.80)), (0.9, (0.20, -0.22, 1.05))), head=((0.3, (0.1, 0.0, 0)), (1.0, (0.30, -0.02, 0.05))), face=dict(smile=((0.3, 0.4), (1.0, 1.0))), palm=EASY)
        play(b, t, (-0.02, -0.12, 0), 0.05, 2.0, L=((0.3, IDLE["L"]), (0.9, (0.34, -0.12, 1.45))), R=((0.3, IDLE["R"]), (0.9, (-0.34, -0.12, 1.45))), face=dict(laugh=((0.4, 0), (1.0, 0.8)), smile=0.5), poles={"L": (0.9, 0.2, -0.2), "R": (-0.9, 0.2, -0.2)}, palm={"L": ((0, -1, 0.1), None, "flat"), "R": ((0, -1, 0.1), None, "flat")})
    return frame


# ---- what went wrong -----------------------------------------------------------------------------------------------------
def studio(col=(0.030, 0.050, 0.080), board=True):
    world((0.50, 0.62, 0.85), 0.26)
    b = clay("back", col, 0.9, 0.12, far=True)
    box((0, 2.2, 2.0), (12, 0.1, 9), b)
    box((0, 0, -0.05), (12, 9, 0.1), b)
    props.workshop(col, board)
    lamp("AREA", (-1.8, -2.8, 3.5), 175, (1.0, 0.86, 0.66), 1.4, (0, 0, 1.2))
    lamp("AREA", (2.2, -1.8, 2.3), 70, (0.50, 0.70, 1.0), 1.2, (0, 0, 1.2))
    lamp("AREA", (0.4, 1.6, 3.2), 80, (0.70, 0.84, 1.0), 1.0, (0, -0.5, 1.0))


AMBER = (0.90, 0.30, 0.012)


def seethrough(col=(0.75, 0.88, 1.0), a=0.16):
    m = clay("glassy", col, 0.08, 0.0)
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = a
    return m


def shot_empty():
    """The captain and a mechanic at an opened tank: one last drop falls. Nothing more comes."""
    apron((1.0, 0.62, 0.40))
    m, cap = mechanic(1), pearson()
    mesh("spout", *merge([capsule((0.02, -0.45, 2.20), (0.02, -0.45, 1.98), 0.060, 0.050, 24, 4)]), clay("spout", (0.5, 0.52, 0.55), 0.3, 0.0))
    pail = mesh("bucket", *cyl((0.02, -0.45, 0.02), (0.02, -0.45, 0.34), 0.17, 0.215), clay("bucket", (0.10, 0.30, 0.42), 0.45, 0.0))  # noqa: F841
    mesh("in", *cyl((0.02, -0.45, 0.335), (0.02, -0.45, 0.345), 0.19), clay("dark", (0.015, 0.04, 0.06), 0.8, 0.0))
    drop = mesh("drop", *merge([egg((0, 0, 0), (0.032, 0.032, 0.036)), capsule((0, 0, 0.01), (0, 0, 0.075), 0.024, 0.004, 14, 4)]), clay("fuel", AMBER, 0.15, 0.0))
    camera((0.05, -4.6, 1.60), (0.02, 0, 1.33), 50, 4.0, (0, -0.2, 1.5))
    T = 0.75

    def frame(t):
        z = 1.93 if t < T else 1.93 - 4.0 * (t - T) ** 2
        g = float(keys(t, (0.0, 0.2), (T, 1.0)))
        drop.location, drop.scale, drop.hide_render = (0.02, -0.45, z), (g,) * 3, z < 0.36
        play(m, t, (-0.62, 0.0, 0), 0.60, 1.2, L=((1.6, IDLE["L"]), (2.3, (0.30, -0.26, 1.02))), R=((1.6, IDLE["R"]), (2.3, (-0.30, -0.26, 1.02))), head=((0.7, (0.10, 0.24, 0)), (1.3, (0.10, -0.12, 0)), (1.8, (0.10, -0.12, 0)), (2.4, (0.35, 0.02, 0.10))), gaze=((0.7, (0, 0.6)), (1.1, (0, -0.4)), (2.0, (0.2, 0))), face=dict(plead=((1.0, 0.1), (2.2, 0.7)), awe=0.15), palm={"L": ((-0.2, -0.3, 1.0), None, "relaxed"), "R": ((0.2, -0.3, 1.0), None, "relaxed")} if t > 1.6 else EASY)
        play(cap, t, (0.66, 0.0, 0), -0.60, 2.6, head=((0.7, (-0.10, 0.24, 0)), (1.35, (-0.10, -0.14, 0)), (2.0, (-0.10, -0.14, 0)), (2.7, (-0.35, 0.0, -0.05))), gaze=((0.7, (0, 0.6)), (1.15, (0, -0.5)), (2.3, (-0.2, 0))), face=dict(plead=((1.0, 0.2), (2.0, 0.6)), awe=((1.2, 0.1), (2.0, 0.5))), palm=EASY)
    return frame


def jug(level=0.80):
    """A clear one-litre jug with red marks and amber fuel. Origin at its foot; about 0.5 high."""
    e = empty("jug")
    q = np.arange(40) * math.tau / 40
    from plane import loft
    prof = [(0.0, 0.02), (0.150, 0.02), (0.165, 0.05), (0.178, 0.46), (0.186, 0.50), (0.172, 0.50), (0.160, 0.06)]
    P, F = loft([np.column_stack([r * np.cos(q), r * np.sin(q), np.full(40, z)]) for r, z in prof], 40)
    own(e, mesh("jugg", P, F, seethrough(a=0.12)))
    own(e, mesh("fuel", *cyl((0, 0, 0.065), (0, 0, 0.06 + 0.40 * level), 0.152, 0.160), clay("fuel", AMBER, 0.2, 0.0)))
    red = clay("mark", (0.75, 0.04, 0.02), 0.5, 0.0)
    own(e, mesh("marks", *merge([capsule((-0.045 - 0.02 * (i % 2), -0.176, 0.12 + 0.075 * i), (0.045 + 0.02 * (i % 2), -0.176, 0.12 + 0.075 * i), 0.0065, 0.0065, 8, 2) for i in range(5)]), red))
    own(e, tube([(0.175, 0, 0.42), (0.27, 0, 0.40), (0.28, 0, 0.22), (0.17, 0, 0.16)], 0.020, seethrough(a=0.5), 12))
    return e


def scale_(x, unit_, col, y=0.0, z0=0.62):
    """Kitchen scales with a big round dial. Returns (needle(angle), height of the plate)."""
    body, cream, dark = clay("scale", col, 0.45, 0.06), clay("dialf", (0.82, 0.78, 0.66), 0.6, 0.0), clay("needle", (0.75, 0.04, 0.02), 0.4, 0.0)
    box((x, y, z0 + 0.31), (0.60, 0.40, 0.62), body, 0.08)
    mesh("face", *cyl((x, y - 0.19, z0 + 0.31), (x, y - 0.225, z0 + 0.31), 0.245, 0.245), cream)
    ink = clay("ink", (0.03, 0.03, 0.035), 0.6, 0.0)
    mesh("ticks", *merge([capsule((x + 0.205 * math.cos(q), y - 0.232 - 0.24 * 0, z0 + 0.31 + 0.205 * math.sin(q)), (x + 0.180 * math.cos(q), y - 0.232, z0 + 0.31 + 0.180 * math.sin(q)), 0.0055, 0.0055, 8, 2) for q in np.linspace(-0.55, math.pi + 0.55, 11)]), ink)
    for o in S.objects:
        if o.name.startswith("ticks") and o.location.y == 0 and "moved" not in o:
            o["moved"] = 1
            o.location.y = -0.235
    label(unit_, (x, y - 0.474, z0 + 0.175), 0.125, ink)
    mesh("neck", *capsule((x, y, z0 + 0.60), (x, y, z0 + 0.72), 0.05, 0.05, 20, 3), dark)
    box((x, y, z0 + 0.735), (0.56, 0.46, 0.045), clay("plate", (0.60, 0.61, 0.62), 0.3, 0.0), 0.018)
    n = mesh("hand", *merge([capsule((0, 0, 0), (0, 0, 0.165), 0.013, 0.006, 10, 3), egg((0, 0, 0), (0.026, 0.016, 0.026))]), dark)
    n.location = (x, y - 0.482, z0 + 0.31)
    return (lambda a: setattr(n, "rotation_euler", (0, a, 0))), z0 + 0.76


def shot_litres():
    """A jug of fuel, marked in litres, is lifted on to scales marked in kilograms."""
    studio()
    box((0, 0, 0.28), (2.6, 1.0, 0.56), clay("bench", (0.16, 0.075, 0.03), 0.7, 0.10), 0.05)
    props.bench_detail(2.6, 0.56)
    nd, zp = scale_(0.42, "kg", (0.10, 0.33, 0.36), 0.05, 0.56)
    j = jug()
    tb = label("LITRES", (0, -0.190, 0.445), 0.066, clay("ink", (0.86, 0.82, 0.70), 0.5, 0.0))
    tb.parent = j
    camera((0.0, -4.3, 1.72), (0.02, 0, 1.02), 52, 4.0, (0, 0, 1.1))

    def frame(t):
        T = 0.45
        up = float(keys(t, (T, 0), (T + 0.55, 1)))
        ac = float(keys(t, (T + 0.35, 0), (T + 1.05, 1)))
        dn = float(keys(t, (T + 0.95, 0), (T + 1.35, 1)))
        top = zp + 0.30
        z = 0.56 + (top - 0.56) * up - (top - zp) * dn
        j.location = (-0.45 + 0.87 * ac, -0.05 + 0.10 * ac, z)
        w = max(0.0, t - T - 1.30)
        nd(-2.0 + 1.75 * (1 - math.exp(-5 * w) * math.cos(9 * w)))
    return frame


def shot_scales():
    """The same jug on two scales: one shows pounds, the other kilograms. The tags are added in the edit."""
    studio()
    box((0, 0, 0.28), (3.0, 1.0, 0.56), clay("bench", (0.16, 0.075, 0.03), 0.7, 0.10), 0.05)
    props.bench_detail(3.0, 0.56)
    a, zp = scale_(-0.40, "lb", (0.55, 0.075, 0.03), 0.05, 0.56)
    b, _ = scale_(0.40, "kg", (0.10, 0.33, 0.36), 0.05, 0.56)
    J = [jug(), jug()]
    camera((0.0, -4.6, 1.80), (0.0, 0, 1.15), 56, 4.0, (0, 0, 1.2))

    def frame(t):
        for o, x, f, t0, end in ((J[0], -0.40, a, 0.1, 1.15), (J[1], 0.40, b, 0.4, -0.55)):
            q = float(keys(t, (t0, 0), (t0 + 0.55, 1)))
            o.location = (x, 0.05, zp + 1.40 * (1 - q))
            w = max(0.0, t - t0 - 0.48)
            f(-2.0 + (end + 2.0) * (1 - math.exp(-5 * w) * math.cos(9 * w)))
    return frame


def shot_balance():
    """A pound against a kilogram: the beam drops on the kilogram's side."""
    studio((0.045, 0.040, 0.060))
    gold, dark = clay("brass", (0.72, 0.42, 0.08), 0.35, 0.05), clay("ink", (0.03, 0.03, 0.035), 0.6, 0.0)
    mesh("post", *merge([capsule((0, 0, 0.60), (0, 0, 1.70), 0.045, 0.035, 20, 4), egg((0, 0, 0.60), (0.36, 0.26, 0.09)), egg((0, 0, 1.76), (0.07, 0.06, 0.07))]), gold)
    box((0, 0, 0.26), (2.6, 1.0, 0.52), clay("bench", (0.16, 0.075, 0.03), 0.7, 0.10), 0.05)
    props.bench_detail(2.6, 0.52)
    beam = mesh("beam", *merge([capsule((-0.62, 0, 0), (0.62, 0, 0), 0.028, 0.028, 16, 4)]), gold)
    pans = []
    for s, u, r, h, c in ((-1, "1 lb", 0.108, 0.20, (0.62, 0.075, 0.03)), (1, "1 kg", 0.140, 0.265, (0.10, 0.33, 0.36))):
        e = empty("pan")
        own(e, *[mesh("wire", *capsule((0, 0, 0), (0.25 * math.cos(q), 0.20 * math.sin(q), -0.58), 0.006, 0.006, 8, 2), gold) for q in (0.5, 2.6, 4.7)])
        own(e, mesh("dish", *egg((0, 0, -0.60), (0.29, 0.24, 0.035)), gold))
        wt = empty("weight", (0, 0, -0.565), e)
        own(wt, mesh("w", *merge([cyl((0, 0, 0.0), (0, 0, h), r, r * 0.86, 40, 0.03), egg((0, 0, h + r * 0.62), (r * 0.36, r * 0.36, r * 0.34)), capsule((0, 0, h), (0, 0, h + r * 0.7), r * 0.2, r * 0.2, 14, 3)]), clay("w", c, 0.45, 0.0)))
        t_ = label(u, (0, -r - 0.012, h * 0.47), 0.108 if s < 0 else 0.135, clay("cream", (0.86, 0.82, 0.70), 0.6, 0.0), deep=0.010)
        t_.parent = wt
        pans.append((s, e, wt))
    camera((0.0, -4.4, 1.70), (0.0, 0, 1.12), 58, 4.0, (0, 0, 1.2))

    def frame(t):
        w = max(0.0, t - 0.75)
        a = 0.24 * (1 - math.exp(-3.2 * w) * math.cos(5 * w)) if w else 0.0
        beam.location, beam.rotation_euler = (0, 0, 1.72), (0, a, 0)
        for s, e, wt in pans:
            e.location = (s * 0.62 * math.cos(a), 0, 1.72 - s * 0.62 * math.sin(a))
            wt.location = (0, 0, -0.565)
    return frame


def shot_half():
    """A see-through tank between the two pilots: the yellow line is what they thought they had; the fuel stops halfway."""
    studio()
    cap, fo = pearson(), quintal()
    y, r = -0.05, 0.245
    mesh("tankg", *cyl((0, y, 0.36), (0, y, 1.82), r), seethrough(a=0.14))
    steel = clay("steel", (0.42, 0.44, 0.48), 0.35, 0.05)
    for z in (0.33, 1.86):
        mesh("cap", *cyl((0, y, z - 0.035), (0, y, z + 0.035), r + 0.03, r + 0.03), steel)
    box((0, y, 0.15), (0.42, 0.36, 0.30), steel, 0.04)
    o, f = cyl((0, y, 0.37), (0, y, 0.41), r - 0.018, r - 0.018)
    fuel = mesh("fuel", o, f, clay("fuel", AMBER, 0.2, 0.0))
    a = np.linspace(math.pi * 1.03, math.pi * 1.97, 12)
    yel = glow((1.0, 0.62, 0.05), 2.2)
    mesh("line", *merge([capsule((1.06 * r * math.cos(p), y + 1.06 * r * math.sin(p), 1.70), (1.06 * r * math.cos(q), y + 1.06 * r * math.sin(q), 1.70), 0.012, 0.012, 8, 2) for p, q in list(zip(a, a[1:]))[::2]]), yel)
    camera((0.0, -4.5, 1.60), (0.0, 0, 1.24), 52, 4.0, (0, -0.2, 1.4))
    top = o[:, 2] > 0.39

    def frame(t):
        h = 0.655 * float(keys(t, (0.1, 0.03), (1.9, 1)))
        P = o.copy()
        P[top, 2] += h
        co(fuel, P)
        look = 0.10 - 0.22 * 0
        for p, x, yaw, s, sd in ((cap, 0.66, -0.55, -1, 1.4), (fo, -0.66, 0.55, 1, 2.7)):
            play(p, t, (x, 0.05, 0), yaw, sd, head=((0.9, (0.25 * s, look, 0)), (1.6, (0.25 * s, look, 0)), (2.3, (0.25 * s, -0.16, 0.0))), gaze=((1.2, (0.2 * s, 0.3)), (1.9, (0.2 * s, -0.6))), face=dict(awe=((1.8, 0.1), (2.5, 0.8)), plead=((1.8, 0.0), (2.5, 0.4))), palm=EASY)
    return frame


def shot_nobody():
    """Two mechanics and two pilots over one clipboard; shoulders go up."""
    apron()
    P = [mechanic(0), quintal(), pearson(), mechanic(1)]
    pad = clipboard()
    camera((0.0, -5.2, 1.85), (0.0, 0, 1.27), 47, 4.0, (0, -0.1, 1.4))
    at = [(-1.02, 0.32, 0.62), (-0.46, -0.02, 0.30), (0.36, 0.0, -0.34), (0.90, 0.10, -0.66)]

    def frame(t):
        for i, (p, (x, y, yaw)) in enumerate(zip(P, at)):
            s = 1 if x < 0 else -1
            up = 0.35 + 0.22 * i
            sh = dict(L=((up, IDLE["L"]), (up + 0.7, (0.33, -0.22, 1.05))), R=((up, IDLE["R"]), (up + 0.7, (-0.33, -0.22, 1.05))))
            if i == 1:
                sh = dict(L=(0.12, -0.34, 1.02), R=(-0.12, -0.34, 1.02))
            play(p, t, (x, y, 0), yaw, 1 + i * 1.3, **sh, head=((0.2 + 0.1 * i, (0.2 * s, -0.16, 0)), (0.9 + 0.1 * i, (0.45 * s if i in (0, 3) else -0.45 * s, 0.03, 0.12 * s))), gaze=((0.2, (0, -0.6)), (0.8, (0.2 * s, 0))), face=dict(plead=((0.4, 0.2), (1.1, 0.8))), palm=EASY if i == 1 else {"L": ((-0.2, -0.3, 1.0), None, "relaxed"), "R": ((0.2, -0.3, 1.0), None, "relaxed")} if t > up else EASY)
        pad.location, pad.rotation_euler = V(tuple(world_of(P[1], at[1][2], (0, -0.43, 1.05)))), (-0.75, 0, at[1][2])
    return frame


def shot_leave():
    """The take-off: the jet lifts off the runway and climbs away."""
    go = runwayside()
    j = Jet(True)
    cam = camera((1.6, -7.4, 1.25), (0.35, 0, 1.05), 33, 5.6, (0, -0.5, 0.9))  # noqa: F841
    T = 1.0

    def frame(t):
        go(7.0 * t)
        pitch = 0.16 * float(keys(t, (T - 0.7, 0), (T + 0.5, 1)))
        up = 0.0 if t < T else 0.34 * (t - T) ** 2
        w = A([-0.28, 0, -0.80])
        c = A([-0.28, 0, 0.03 + up]) - rot("Y", -pitch) @ w
        j.at((c[0] + 0.25 * max(0, t - T), 0, c[2]), 0, pitch, 0)
        for s in "LR":
            j.fan(s, 9 * t)
            j.burn(s, 0.7)
    return frame


# ---- the spacecraft ------------------------------------------------------------------------------------------------------
SUIT = (0.30, 0.42, 0.55)


def stars(n=900, seed=5):
    from detail import tiny
    R = np.random.default_rng(seed)
    D = R.normal(0, 1, (n, 3))
    D = D[D[:, 1] > 0.2]
    mesh("stars", *merge([tiny(d / np.linalg.norm(d) * 60, r_) for d, r_ in zip(D, R.uniform(0.03, 0.10, len(D)))]), glow((0.9, 0.93, 1.0), 2.5))


def space(sun=(-0.75, -0.55, 0.45), fill=60):
    world((0.10, 0.12, 0.18), 0.10)
    stars()
    o = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    S.collection.objects.link(o)
    o.data.energy, o.data.color, o.data.angle = 4.2, (1.0, 0.93, 0.84), 0.03
    o.rotation_euler = V(sun).to_track_quat("Z", "Y").to_euler()
    lamp("AREA", (2.5, -3.5, 2.5), fill, (0.45, 0.6, 1.0), 2.0, (0, 0, 1.0)).data.specular_factor = 0.0


def marsball(C0, R0_):
    """Mars: dark plains, pale dust, craters, a white polar cap and a thin shell of air."""
    from detail import _of, dark
    from head import orb
    red = clay("mars", (0.50, 0.17, 0.055), 0.95, 0.0, far=True)
    n, p, q, b, c = _of(red)
    c = n.mix(n.step(n.noise(p, 2.2 / R0_, 5.0), 0.42, 0.62), c, dark((0.50, 0.17, 0.055), 0.42))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 6.0 / R0_, 4.0), 0.52, 0.68), 0.7), c, (0.68, 0.33, 0.14))
    n.set(b.inputs["Base Color"], c)
    n.set(b.inputs["Normal"], n.n("Bump", Strength=1.0, Distance=1.0, Height=n.math("MULTIPLY", n.noise(p, 14.0 / R0_, 5.0), 0.025 * R0_)).outputs[0])
    h, f = orb(300, 170)
    K = np.random.default_rng(12)
    P = h.copy()
    lift = np.zeros(len(P))
    for d, r in zip(K.normal(0, 1, (150, 3)), 0.016 + 0.075 * K.random(150) ** 3):  # craters: a bowl with a raised rim
        a = np.linalg.norm(P - d / np.linalg.norm(d), axis=1) / r
        lift += np.where(a < 1, 0.22 * r * (a * a - 0.72), 0) + np.where((a >= 1) & (a < 1.7), 0.062 * r * (1.7 - a) / 0.7, 0)
    mars = mesh("mars", h * (1 + lift)[:, None] * R0_, f, red)
    mars.location = C0
    air = seethrough((1.0, 0.50, 0.25), 0.07)
    ab = next(x for x in air.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    ab.inputs["Roughness"].default_value, ab.inputs["Specular IOR Level"].default_value = 1.0, 0.0
    mesh("air", h * (R0_ * 1.022) + C0, f, air)
    return mars


def probe():
    """The orbiter, simplified from NASA's pictures: a box in gold foil, solar panels on one side only, a dish on a mast, tanks, thrusters and struts."""
    e = empty("probe")
    foil, blue, st, w = clay("foil", (0.80, 0.46, 0.07), 0.26, 0.45), clay("cells", (0.018, 0.045, 0.16), 0.2, 0.0), props.steel(), clay("dish", (0.78, 0.77, 0.73), 0.5, 0.0)
    dk = clay("noz", (0.10, 0.10, 0.11), 0.4, 0.0)
    own(e, box((0, 0, 0), (0.34, 0.32, 0.44), foil, 0.02), box((0, 0, 0.24), (0.38, 0.36, 0.04), st, 0.01), box((0, 0, -0.24), (0.38, 0.36, 0.04), st, 0.01))
    # creases and tape on the foil, an equipment hatch, small boxes and a camera
    R = np.random.default_rng(6)
    own(e, mesh("foilfold", *merge([capsule((x, -0.163, z), (x + a, -0.163, z + b_), 0.0045, 0.0020, 8, 2) for x, z, a, b_ in zip(R.uniform(-0.14, 0.10, 22), R.uniform(-0.18, 0.18, 22), R.uniform(-0.05, 0.05, 22), R.uniform(-0.06, 0.06, 22))]), clay("foil2", (0.95, 0.62, 0.16), 0.22, 0.0)))
    own(e, box((0.05, -0.168, 0.07), (0.15, 0.020, 0.16), w, 0.008), mesh("hatchbolts", *merge([egg((0.05 + a, -0.180, 0.07 + b_), (0.006, 0.004, 0.006)) for a in (-0.062, 0, 0.062) for b_ in (-0.066, 0.066)]), dk), box((-0.09, -0.185, -0.12), (0.09, 0.05, 0.09), dk, 0.010),
        mesh("lens", *merge([cyl((-0.09, -0.21, -0.12), (-0.09, -0.25, -0.12), 0.030, 0.034, 24)]), st), mesh("glasseye", *egg((-0.09, -0.247, -0.12), (0.024, 0.006, 0.024)), clay("lensg", (0.02, 0.05, 0.12), 0.05, 0.0)))
    own(e, mesh("struts", *merge([capsule((s * 0.17, -0.165, -0.22), (s * 0.02, -0.165, -0.02), 0.007, 0.007, 8, 2) for s in (1,)] + [capsule((0.17, y, 0.10), (0.25, y * 0.4, 0.0), 0.009, 0.009, 8, 2) for y in (-0.12, 0.12)] + [capsule((0.17, 0, 0), (0.26, 0, 0), 0.020, 0.020, 12, 2)]), st))
    for i in range(3):
        x = 0.42 + 0.37 * i
        own(e, box((x, 0, 0), (0.35, 0.02, 0.50), blue, 0.006), mesh("grid", *merge([capsule((x - 0.17, -0.012, z), (x + 0.17, -0.012, z), 0.003, 0.003, 6, 2) for z in np.linspace(-0.22, 0.22, 7)] + [capsule((x + d, -0.012, -0.245), (x + d, -0.012, 0.245), 0.003, 0.003, 6, 2) for d in (-0.17, -0.085, 0, 0.085, 0.17)]), st))
        own(e, mesh("frame", *merge([capsule((x - 0.178, -0.004, z), (x + 0.178, -0.004, z), 0.009, 0.009, 8, 2) for z in (-0.252, 0.252)] + [capsule((x + d, -0.004, -0.252), (x + d, -0.004, 0.252), 0.009, 0.009, 8, 2) for d in (-0.178, 0.178)] + [egg((x - 0.185, -0.004, z), (0.016, 0.016, 0.026)) for z in (-0.15, 0.15)]), w))
    own(e, tube([(-0.17, 0, 0.05), (-0.34, 0, 0.18)], 0.016, st), mesh("dish", *merge([capsule((-0.34, 0, 0.18), (-0.40, -0.05, 0.22), 0.05, 0.19, 40, 8)]), w), tube([(-0.40, -0.05, 0.22), (-0.50, -0.13, 0.29)], 0.008, st), mesh("feed", *egg((-0.50, -0.13, 0.29), (0.020, 0.020, 0.020)), foil),
        mesh("nozzle", *capsule((0, 0, -0.26), (0, 0, -0.36), 0.035, 0.075, 20, 2), dk), mesh("mast", *merge([capsule((0.10, 0.10, 0.26), (0.10, 0.10, 0.46), 0.006, 0.004, 8, 2), egg((0.10, 0.10, 0.47), (0.012, 0.012, 0.012))]), st))
    own(e, mesh("jets", *merge([capsule((sx * 0.17, -0.13, sz * 0.265), (sx * 0.215, -0.15, sz * 0.285), 0.010, 0.022, 14, 2) for sx in (-1, 1) for sz in (-1, 1)]), dk))
    return e


def shot_teaser():
    """The spacecraft on its way, Mars still far off."""
    space()
    marsball(A([1.9, 13.0, 3.7]), 1.55)
    e = probe()
    camera((-0.1, -4.2, 1.15), (0.12, 0, 1.24), 40, 8.0, (0, 0, 1.2))

    def frame(t):
        e.location = (-0.42 + 0.075 * t, -0.35 + 0.05 * t, 1.08 + 0.02 * t)
        e.rotation_euler = (0.16, 0.12 + 0.012 * t, -0.42 + 0.045 * t)
    return frame


def turned(P, n=48):
    """A shape turned on a lathe from its outline [(radius, height), ...], bottom to top."""
    a = np.linspace(0, math.tau, n, endpoint=False)
    V_ = np.vstack([np.column_stack([r_ * np.cos(a), r_ * np.sin(a), np.full(n, h)]) for r_, h in P])
    return V_, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]


def earthball(C0, k):
    from detail import _of
    from head import orb
    sea = clay("earthm", (0.02, 0.10, 0.34), 0.5, 0.0, far=True)
    n, p, _, b, c = _of(sea)
    c = n.mix(n.step(n.noise(p, 0.55, 5.0), 0.53, 0.56), c, (0.10, 0.20, 0.045))
    c = n.mix(n.step(n.noise(p, 1.1, 6.0), 0.55, 0.70), c, (0.86, 0.88, 0.90))
    n.set(b.inputs["Base Color"], c)
    h, f = orb(160, 90)
    o = mesh("earth", h * 3.3, f, sea)
    o.location, o.scale = C0, (k, k, k)
    return o


def shot_weather():
    """What it was sent to study: Mars, with thin clouds and a storm of dust turning over the ground."""
    from detail import _of
    from head import orb
    space()
    mars = marsball(A([0.15, 4.5, 1.05]), 2.05)
    h, f = orb(200, 110)
    L = []
    for name, col, sc, lo, hi, k in (("dust", (0.80, 0.48, 0.25), 0.55, 0.50, 0.70, 1.012), ("ice", (0.92, 0.92, 0.94), 0.95, 0.55, 0.68, 1.022)):
        m = clay(name, col, 0.95, 0.0)
        n, p, _, b, _ = _of(m)
        n.set(b.inputs["Alpha"], n.math("MULTIPLY", n.step(n.noise(p, sc, 5.0), lo, hi), 0.75))
        o = mesh(name, h * 2.05 * k, f, m)
        o.location = mars.location
        L.append(o)
    camera((0.0, -5.2, 1.5), (0.0, 1.0, 1.30), 36, 11.0, (0, 2.6, 1.2))

    def frame(t):
        mars.rotation_euler = (0.2, 0.25, 0.06 * t)
        for o, v in zip(L, (0.13, 0.20)):
            o.rotation_euler = (0.2, 0.25, v * t)
    return frame


def shot_launch():
    """December 1998: the rocket lifts off from the coast of Florida. Rocket and pad are simplified."""
    sky((0.93, 0.80, 0.66), (0.42, 0.62, 0.86), (0.10, 0.28, 0.60), 0.85, 3.4, (-0.6, -0.65, 0.55))
    box((0, 30, -0.10), (160, 100, 0.2), grassy(GRASS, 0.3), 0.02)
    box((0, 0, 0.0), (9.0, 5.0, 0.16), concrete((0.34, 0.33, 0.31), 0.5, 1.2), 0.02)
    sea = clay("sea", (0.05, 0.20, 0.32), 0.25, 0.0, far=True)
    box((0, 75, 0.02), (260, 70, 0.02), sea, 0.01)
    treeline(30, -26, 26, 4, 0.75, 120)
    treeline(9, -9, -3.2, 14, 0.42, 16)
    treeline(10, 4.2, 10, 15, 0.42, 16)
    blades(15000, (-7, 7, -10.2, 9), 16, lambda x, y: abs(x) < 4.6 and abs(y) < 2.6, (0.05, 0.14), wide=0.012, per=5)
    flowers(60, (-5, 5, -9, -3), 16)
    teal, w, st, dk, rd = clay("teal", (0.04, 0.27, 0.32), 0.5, 0.0), clay("rw", (0.80, 0.79, 0.76), 0.5, 0.0), props.steel(), clay("noz", (0.08, 0.08, 0.09), 0.4, 0.0), clay("tower", (0.62, 0.11, 0.04), 0.6, 0.0)
    r = empty("rocket")
    own(r, mesh("core", *merge([cyl((0, 0, 0.45), (0, 0, 3.35), 0.30)]), teal), mesh("upper", *turned([(0.0, 3.36), (0.30, 3.36), (0.30, 3.88), (0.35, 3.96), (0.35, 4.62), (0.345, 4.74), (0.32, 4.88), (0.275, 5.02), (0.21, 5.15), (0.13, 5.26), (0.05, 5.32), (0.0, 5.33)]), w),
        mesh("rings", *merge([cyl((0, 0, z - 0.015), (0, 0, z + 0.015), 0.308) for z in (0.95, 1.55, 2.15, 2.75, 3.35)]), dk), mesh("fairseam", *merge([capsule((0, -0.352, 4.05), (0, -0.335, 4.72), 0.005, 0.005, 6, 2)]), dk))
    B, N_ = [], [capsule((0, 0, 0.45), (0, 0, 0.22), 0.12, 0.19, 24, 3)]
    for q in np.linspace(0, math.tau, 6, endpoint=False) + 0.30:
        x, y = 0.43 * math.cos(q), 0.43 * math.sin(q)
        B.append(merge([cyl((x, y, 0.45), (x, y, 1.75), 0.115), capsule((x, y, 1.75), (x * 0.90, y * 0.90, 2.02), 0.112, 0.020, 20, 5)]))
        N_.append(capsule((x, y, 0.45), (x, y, 0.33), 0.06, 0.095, 16, 2))
    own(r, mesh("boost", *merge(B), w), mesh("nozzles", *merge(N_), dk))
    fl = [mesh("flame", *merge([capsule((0, 0, 0.25), (0, 0, -1.15), 0.20, 0.03, 24, 8)] + [capsule((0.43 * math.cos(q), 0.43 * math.sin(q), 0.33), (0.43 * math.cos(q), 0.43 * math.sin(q), -0.65), 0.09, 0.02, 14, 6) for q in np.linspace(0, math.tau, 6, endpoint=False) + 0.30]), glow((1.0, 0.45, 0.10), 9))]
    own(r, *fl)
    T = []
    for x, y in ((1.05, 0.5), (1.65, 0.5), (1.05, 1.1), (1.65, 1.1)):
        T.append(capsule((x, y, 0), (x, y, 5.1), 0.035, 0.035, 8, 2))
    for i in range(10):
        z = 0.15 + 0.5 * i
        T += [capsule((1.05, 0.5, z), (1.65, 0.5, z + 0.5 if i % 2 else z), 0.018, 0.018, 6, 2), capsule((1.05, 0.5, z), (1.65, 0.5, z), 0.022, 0.022, 6, 2), capsule((1.05, 0.5, z), (1.05, 1.1, z), 0.022, 0.022, 6, 2), capsule((1.65, 0.5, z), (1.65, 1.1, z), 0.022, 0.022, 6, 2)]
    mesh("gantry", *merge(T), rd)
    arms = [(mesh("arm", *merge([capsule((0, 0, 0), (-0.62, -0.32, 0), 0.035, 0.028, 10, 2)]), rd), z) for z in (2.3, 3.6)]
    for o, z in arms:
        o.location = (1.05, 0.5, z)
    mesh("mast", *merge([capsule((x, y, 0), (x, y, 6.3), 0.05, 0.02, 10, 2) for x, y in ((-2.9, 3.2), (3.3, 4.0))]), st)
    li = lamp("POINT", (0, -0.7, 0.5), 0, (1.0, 0.55, 0.2), 0.4)
    sm = clay("smoke", (0.80, 0.78, 0.76), 1.0, 0.0)
    K_ = np.random.default_rng(3)
    PF = [(cloud((0, 0, 0), 1.0, i, sm), K_.uniform(0, 1), 0, K_.uniform(0.7, 1.2)) for i in range(40)]
    cam = camera((-1.2, -11.5, 1.10), (0.15, 0, 3.05), 40, 8.0, (0, 0, 2.0))

    vent = [(cloud((0, 0, 0), 1.0, 7 + i, sm), i / 9) for i in range(9)]  # cold vapour before the start

    def frame(t):
        for o, w_ in vent:
            q = (t * 0.55 + w_) % 1.0
            o.hide_render = t > 1.9
            o.location, o.scale = (-0.34 - 0.75 * q, -0.10 - 0.25 * q, 2.62 - 0.45 * q), (0.02 + 0.16 * math.sin(math.pi * q) * (1 - 0.3 * q),) * 3
        t = t - 1.65
        u = max(0.0, t - 0.55)
        z = 0.42 * u * u + 0.10 * u
        r.location = (0, 0, z)
        b = float(keys(t, (0.05, 0.0), (0.45, 1.0)))
        fl[0].scale = (max(0.01, b), max(0.01, b), max(0.01, b) * (1 + 0.06 * wob(t, 4, 7)))
        fl[0].hide_render = b < 0.02
        li.data.energy, li.location = 420 * b, (0, -0.8, 0.4 + z)
        for o, _ in arms:
            o.rotation_euler = (0, 0, -1.2 * float(keys(t, (-1.3, 0), (-0.1, 1))))
        for i, (o, w_, y, k) in enumerate(PF):
            a = i * 2.399
            v = t - 0.15 - 1.1 * w_
            o.hide_render = v < 0
            v = max(v, 0.0)
            d = (0.25 + 2.3 * (1 - math.exp(-1.0 * v))) * (0.55 + 0.6 * (i % 5) / 4)
            s = k * (0.10 + 0.62 * (1 - math.exp(-1.3 * v)))
            o.location, o.scale = (d * math.cos(a) * 1.35, d * math.sin(a) * 0.7 + 0.1, 0.16 * s + 0.05 * v), (max(s, 1e-3),) * 3
        look = V((0.15, 0, 2.75 + 0.62 * z))
        cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    return frame


def gas(n, seed):
    """Small pale puffs from a thruster."""
    m = seethrough((0.85, 0.92, 1.0), 0.30)
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 1.0
    R = np.random.default_rng(seed)
    return [(mesh("gas", *egg((0, 0, 0), (1, 1, 1)), m), i / n, R.normal(0, 1, 3)) for i in range(n)]


def shot_thrust():
    """Close to the spacecraft: a small thruster fires twice, and it turns a little each time."""
    space((-0.55, -0.75, 0.40), 90)
    e = probe()
    earth = earthball((3.3, 17.0, 5.3), 0.55)
    G_ = gas(60, 3)
    camera((-0.75, -2.55, 1.45), (0.10, 0, 1.12), 42, 5.6, (0, -0.2, 1.1))
    NZ, D = A([-0.215, -0.15, -0.285]), A([-0.62, -0.28, -0.72])
    D = D / np.linalg.norm(D)

    def frame(t):
        earth.rotation_euler = (0.3, 0.2, 0.02 * t)
        turn_ = sum(0.10 * float(keys(t, (a, 0), (a + 1.1, 1))) for a in (0.45, 1.75))
        e.location, e.rotation_euler = (0.02, 0, 1.10), (0.10, 0.10 + 0.6 * turn_, -0.30 + turn_)
        bpy.context.view_layer.update()
        M = np.array(e.matrix_world)
        o0, d = M[:3, :3] @ NZ + M[:3, 3], M[:3, :3] @ D
        for o, w_, r in G_:
            best = None
            for a in (0.45, 1.75):
                v = t - a - 0.50 * w_
                if 0 <= v < 0.75:
                    best = v
            o.hide_render = best is None
            if best is not None:
                o.location = o0 + d * (0.02 + 1.15 * best) + r * 0.11 * best
                o.scale = (0.010 + 0.16 * best * (1 - best / 0.78),) * 3
    return frame


def engineer(i):
    """Invented mission engineers, 1998: shirts, trousers and a badge on a cord."""
    a = (dict(seed=52, sex="lab", skin="brown", hair="crop", hairc=(0.015, 0.011, 0.009), col=(0.80, 0.77, 0.66)), dict(seed=35, sex="lab", skin="fair", hair="part", hairc=(0.24, 0.11, 0.035), col=(0.14, 0.34, 0.44)),
         dict(seed=64, sex="lab", skin="tan", hair="bob", hairc=(0.022, 0.014, 0.010), col=(0.62, 0.20, 0.13)))[i]
    p = Puppet(a["seed"], a["sex"], a["skin"], a["hair"], a["hairc"], a["col"], a["col"], ((0.12, 0.11, 0.10), (0.10, 0.09, 0.08), (0.035, 0.045, 0.075))[i], shirt=True, size=(1.0, 0.98, 0.95)[i])
    outfit.shirt(p, a["col"], REST, "plain", ((0.12, 0.11, 0.10), (0.10, 0.09, 0.08), (0.035, 0.045, 0.075))[i], pen=i != 2)
    cord, card = clay("cord", (0.04, 0.09, 0.26), 0.7, 0.0), clay("cardm", (0.86, 0.85, 0.80), 0.5, 0.0)
    f = lambda x, z, l: outfit.front(p, "shirt", x, z, l)  # noqa: E731
    for s in (-1, 1):
        P = [f(s * 0.075, 1.215, 0.004), f(s * 0.058, 1.15, 0.006), f(s * 0.036, 1.07, 0.007), f(s * 0.006, 1.00, 0.009)]
        outfit.sew(p, "shirt", "cord", merge([capsule(a_, b_, 0.0042, 0.0042, 8, 2) for a_, b_ in zip(P, P[1:])]), cord, True)
    outfit.sew(p, "shirt", "idcard", outfit.patch(p, "shirt", (0, 0.955), 0.062, 0.082, 0.012), card, True)
    outfit.sew(p, "shirt", "idface", outfit.patch(p, "shirt", (0, 0.968), 0.028, 0.032, 0.0145), clay("photo", (0.42, 0.25, 0.17), 0.6, 0.0), True)
    if i == 1:  # glasses
        m = clay("rims", (0.03, 0.025, 0.022), 0.3, 0.0)
        G = []
        for s in (-1, 1):
            c = A([s * 0.040, surf(0.040, -0.002, 0.012), -0.002])
            q = np.linspace(0, math.tau, 21)
            R_ = [c + A([0.026 * math.cos(a_), 0.004, 0.026 * math.sin(a_)]) for a_ in q]
            G += [capsule(u, v, 0.0028, 0.0028, 8, 2) for u, v in zip(R_, R_[1:])]
            G.append(capsule(c + A([s * 0.026, 0.004, 0]), (s * 0.112, -0.005, 0.0), 0.0028, 0.0028, 8, 2))
        G.append(capsule((-0.014, surf(0, 0.0, 0.018), 0.0), (0.014, surf(0, 0.0, 0.018), 0.0), 0.0028, 0.0028, 8, 2))
        stuck(p, "glasses", *merge(G), m)
    return p


def monitor(x, y, z, yaw=0.0, k=1.0, kind="plot"):
    """A deep 1990s screen in beige plastic; what it shows faces the camera. Returns its root and the parts of the picture that can change."""
    e = empty("monitor", (x, y, z))
    beige, dk = clay("beige", (0.52, 0.47, 0.36), 0.6, 0.0), clay("vent", (0.18, 0.16, 0.12), 0.7, 0.0)
    own(e, box((0, 0, 0.30), (0.62, 0.10, 0.52), beige, 0.03), box((0, 0.17, 0.30), (0.50, 0.30, 0.42), beige, 0.05), box((0, 0.10, 0.025), (0.30, 0.28, 0.05), beige, 0.02), box((0, -0.045, 0.325), (0.50, 0.03, 0.38), dk, 0.012),
        mesh("btns", *merge([egg((0.16 + 0.035 * i, -0.055, 0.075), (0.010, 0.008, 0.010)) for i in range(3)]), dk), mesh("led", *egg((-0.24, -0.055, 0.075), (0.008, 0.006, 0.008)), glow((0.2, 1.0, 0.35), 4)))
    own(e, box((0, -0.062, 0.325), (0.455, 0.012, 0.335), glow((0.012, 0.055, 0.075), 1.0), 0.010))
    e.scale, e.rotation_euler = (k,) * 3, (0, 0, yaw)
    g, a = glow((0.25, 0.95, 0.55), 1.6), glow((1.0, 0.62, 0.12), 2.0)
    parts = []
    ax = mesh("axis", *merge([capsule((-0.19, -0.071, 0.20), (0.19, -0.071, 0.20), 0.0025, 0.0025, 6, 2), capsule((-0.19, -0.071, 0.20), (-0.19, -0.071, 0.45), 0.0025, 0.0025, 6, 2)]), glow((0.35, 0.55, 0.60), 0.9))
    if kind == "plot":
        P = [(-0.18 + 0.024 * i, 0.235 + 0.18 * (i / 15) ** 1.6) for i in range(16)]
        Q = [(-0.18 + 0.024 * i, 0.235 + 0.10 * (i / 15) ** 1.6) for i in range(16)]
        parts = [mesh("curve", *merge([capsule((a_[0], -0.072, a_[1]), (b_[0], -0.072, b_[1]), 0.0048, 0.0048, 6, 2) for a_, b_ in zip(R_, R_[1:])]), m) for R_, m in ((P, g), (Q, a))]
        own(e, ax, *parts)
    elif kind == "text":
        R = np.random.default_rng(int(abs(x) * 100) + 3)
        T = []
        for i in range(9):
            q = -0.19
            while q < 0.12:
                w = R.uniform(0.02, 0.075)
                T.append(capsule((q, -0.071, 0.455 - 0.031 * i), (q + w, -0.071, 0.455 - 0.031 * i), 0.0050, 0.0050, 6, 2))
                q += w + 0.020
        parts = [mesh("text", *merge(T), g)]
        own(e, *parts)
    return e, parts


def desk(x0, x1, y, z=0.74, d=0.62):
    top, leg = clay("desk", (0.34, 0.30, 0.24), 0.6, 0.0), clay("deskleg", (0.10, 0.11, 0.12), 0.6, 0.0)
    c, w = (x0 + x1) / 2, x1 - x0
    box((c, y, z - 0.025), (w, d, 0.05), top, 0.016)
    box((c, y - d / 2 + 0.06, z / 2 - 0.03), (w - 0.08, 0.04, z - 0.06), leg, 0.016)
    mesh("deskseams", *merge([capsule((x, y - d / 2 + 0.037, 0.06), (x, y - d / 2 + 0.037, z - 0.08), 0.004, 0.004, 6, 2) for x in np.arange(x0 + 0.62, x1 - 0.2, 0.62)]), clay("gap", (0.02, 0.02, 0.022), 0.9, 0.0))


def deskthings(x, y, z=0.74, seed=1):
    """A keyboard, a mug, papers with rows of figures and a pencil on a desk."""
    R = np.random.default_rng(seed)
    beige, key, pap, dk = clay("beige", (0.52, 0.47, 0.36), 0.6, 0.0), clay("keysm", (0.72, 0.68, 0.58), 0.6, 0.0), clay("paper", (0.84, 0.82, 0.74), 0.8, 0.0), clay("formink", (0.10, 0.10, 0.12), 0.7, 0.0)
    box((x, y, z + 0.014), (0.40, 0.15, 0.026), beige, 0.010)
    mesh("keys", *merge([egg((x - 0.17 + 0.0262 * i, y - 0.048 + 0.031 * j, z + 0.029), (0.0105, 0.0125, 0.006)) for i in range(14) for j in range(4)]), key)
    c = ((0.55, 0.08, 0.04), (0.06, 0.24, 0.36), (0.70, 0.42, 0.05))[seed % 3]
    mg = clay("mug", c, 0.4, 0.0)
    q = np.linspace(-1.35, 1.35, 9)
    mesh("mug", *merge([cyl((x + 0.32, y + 0.02, z), (x + 0.32, y + 0.02, z + 0.098), 0.040, 0.043)] + [capsule((x + 0.36 + 0.026 * math.cos(a), y + 0.02, z + 0.050 + 0.030 * math.sin(a)), (x + 0.36 + 0.026 * math.cos(b), y + 0.02, z + 0.050 + 0.030 * math.sin(b)), 0.0065, 0.0065, 8, 2) for a, b in zip(q, q[1:])]), mg)
    mesh("coffee", *cyl((x + 0.32, y + 0.02, z + 0.092), (x + 0.32, y + 0.02, z + 0.0995), 0.036), clay("coffeem", (0.05, 0.02, 0.008), 0.3, 0.0))
    box((x - 0.34, y - 0.02, z + 0.005), (0.17, 0.22, 0.008), pap, 0.002, (0, 0, R.uniform(-0.2, 0.2)))


def missionroom():
    """An invented control room of the late 1990s: a wide wall map of the flight from Earth to Mars, clocks, shelves of folders, rows of screens."""
    world((0.45, 0.58, 0.85), 0.24)
    wall = clay("wall", (0.055, 0.085, 0.115), 0.85, 0.0, far=True)
    box((0, 2.6, 2.0), (12, 0.12, 5.2), wall)
    box((0, 0, -0.06), (12, 9, 0.12), clay("floor", (0.085, 0.095, 0.115), 0.7, 0.0, far=True))
    g = clay("seamw", (0.028, 0.045, 0.062), 0.9, 0.0)
    mesh("wallseams", *merge([capsule((x, 2.535, 0), (x, 2.535, 4.4), 0.007, 0.007, 6, 2) for x in np.arange(-3.0, 3.1, 1.0)]), g)
    box((0, 2.52, 2.62), (3.10, 0.08, 1.55), clay("scrf", (0.09, 0.10, 0.11), 0.5, 0.0), 0.02)
    box((0, 2.475, 2.62), (2.94, 0.02, 1.39), glow((0.010, 0.032, 0.060), 1.0), 0.008)
    y = 2.455
    mesh("suns", *egg((-0.10, y, 2.50), (0.105, 0.012, 0.105)), glow((1.0, 0.66, 0.16), 3.0))
    mesh("orbits", *merge([capsule((-0.10 + r * math.cos(a), y, 2.50 + r * 0.52 * math.sin(a)), (-0.10 + r * math.cos(b), y, 2.50 + r * 0.52 * math.sin(b)), 0.0045, 0.0045, 6, 2) for r in (0.62, 1.12) for a, b in zip(np.linspace(0, math.tau, 61), np.linspace(0, math.tau, 61)[1:])]), glow((0.22, 0.38, 0.52), 1.0))
    way = [A([-0.10 + (0.62 + 0.50 * u) * math.cos(-2.6 + 2.95 * u), y - 0.004, 2.50 + 0.52 * (0.62 + 0.50 * u) * math.sin(-2.6 + 2.95 * u)]) for u in np.linspace(0, 1, 40)]
    mesh("way", *merge([capsule(a, b, 0.0080, 0.0080, 6, 2) for a, b in list(zip(way, way[1:]))[::2]]), glow((1.0, 0.72, 0.18), 2.4))
    mesh("earths", *egg(way[0], (0.055, 0.012, 0.055)), glow((0.10, 0.42, 1.0), 2.2))
    mesh("marss", *egg(way[-1], (0.050, 0.012, 0.050)), glow((1.0, 0.22, 0.06), 2.2))
    dot = mesh("craft", *egg((0, 0, 0), (0.030, 0.012, 0.030)), glow((1.0, 0.98, 0.9), 5))
    wh, dk = clay("clockw", (0.80, 0.78, 0.72), 0.6, 0.0), clay("ink", (0.03, 0.03, 0.035), 0.6, 0.0)
    for i, (x, h) in enumerate(((-2.05, 1.1), (2.05, 3.9))):
        mesh("clock", *cyl((x, 2.50, 2.95), (x, 2.54, 2.95), 0.20), wh)
        mesh("hands_", *merge([capsule((x, 2.49, 2.95), (x + 0.10 * math.sin(h), 2.49, 2.95 + 0.10 * math.cos(h)), 0.010, 0.008, 6, 2), capsule((x, 2.49, 2.95), (x + 0.155 * math.sin(h * 5), 2.49, 2.95 + 0.155 * math.cos(h * 5)), 0.007, 0.006, 6, 2)] + [egg((x + 0.17 * math.sin(a), 2.495, 2.95 + 0.17 * math.cos(a)), (0.008, 0.005, 0.008)) for a in np.linspace(0, math.tau, 12, endpoint=False)]), dk)
    R = np.random.default_rng(9)
    for x0 in (-3.0, 1.55):  # folders on low cabinets
        box((x0 + 0.72, 2.25, 0.50), (1.5, 0.44, 1.0), clay("cab", (0.13, 0.15, 0.17), 0.6, 0.0), 0.02)
        x = x0 + 0.05
        while x < x0 + 1.35:
            w, h = R.uniform(0.05, 0.10), R.uniform(0.26, 0.36)
            box((x + w / 2, 2.22, 1.0 + h / 2), (w * 0.94, 0.24, h), clay("folder", ((0.20, 0.035, 0.02), (0.03, 0.10, 0.17), (0.24, 0.15, 0.03), (0.20, 0.20, 0.18), (0.04, 0.12, 0.07))[R.integers(5)], 0.6, 0.0), 0.006)
            mesh("spine", *egg((x + w / 2, 2.098, 1.0 + h * 0.62), (w * 0.28, 0.003, 0.045)), wh)
            x += w + 0.006
    lamp("AREA", (-1.9, -2.6, 3.3), 150, (1.0, 0.88, 0.70), 1.3, (0, 0, 1.2))
    lamp("AREA", (2.3, -1.6, 2.4), 60, (0.48, 0.70, 1.0), 1.2, (0, 0, 1.2))
    lamp("AREA", (0.0, 1.9, 2.6), 26, (0.45, 0.75, 1.0), 1.4, (0, -0.6, 1.2))

    def craft(u):
        k = min(max(u, 0), 0.999) * 39
        i = int(k)
        dot.location = way[i] + (way[i + 1] - way[i]) * (k - i) - A([0, 0.01, 0])
    craft(0.5)
    return craft


TYPE = dict(poles={"L": (0.9, 0.35, -0.5), "R": (-0.9, 0.35, -0.5)}, down={"L": (0.0, 0.05, 1.0), "R": (0.0, 0.05, 1.0)})


def shot_control():
    """Mission control: two engineers at their keyboards follow the flight on the wall."""
    craft = missionroom()
    desk(-1.45, 1.45, -0.52)
    a, b = engineer(0), engineer(2)
    for x, s in ((-0.52, 3), (0.52, 1)):
        deskthings(x, -0.475, 0.74, s)
    monitor(-1.10, -0.50, 0.74, 0.50, 0.78, "text")
    monitor(1.10, -0.50, 0.74, -0.50, 0.78, "plot")
    camera((0.0, -4.7, 1.72), (0.0, 0, 1.34), 57, 4.0, (0, -0.1, 1.4))

    def frame(t):
        craft(0.30 + 0.035 * t)
        for p, x, s, sd, k in ((a, -0.52, 1, 1.7, 1.0), (b, 0.52, -1, 3.1, 0.95)):
            q = [0.012 * max(0.0, math.sin(9.0 * t + f + sd)) * (1 if 0.2 < t < 2.4 else 0) for f in (0, 2.1)]
            play(p, t, (x, 0.05, 0), 0.0, sd, L=(0.095, -0.44 / k, 0.790 / k + q[0]), R=(-0.095, -0.44 / k, 0.790 / k + q[1]), lean=((0, (0.13, 0)),),
                 head=((0.6 + 0.4 * (s < 0), (0.0, -0.24, 0)), (1.3 + 0.4 * (s < 0), (0.55 * s, -0.04, 0))), gaze=((0.5, (0, -0.6)), (1.2 + 0.4 * (s < 0), (0.4 * s, 0))), face=dict(focus=0.25, smile=0.15), **TYPE)
    return frame


def shot_programs():
    """Two programs as two machines: the first sends out a block marked "lb"; the second has a slot marked "metric" and takes it in all the same."""
    missionroom()
    top = clay("desk", (0.34, 0.30, 0.24), 0.6, 0.0)
    box((0, 0, 0.70), (2.7, 0.9, 0.08), top, 0.02)
    box((0, -0.38, 0.33), (2.6, 0.05, 0.66), clay("deskleg", (0.10, 0.11, 0.12), 0.6, 0.0), 0.02)
    cream, dk = clay("cream", (0.86, 0.82, 0.70), 0.6, 0.0), clay("ink", (0.03, 0.03, 0.035), 0.6, 0.0)
    red, teal, st = clay("lbm", (0.55, 0.075, 0.03), 0.45, 0.05), clay("kgm", (0.10, 0.33, 0.36), 0.45, 0.05), props.steel()
    M = []
    for x, col, word in ((-0.66, red, "pounds"), (0.66, teal, "metric")):
        s = 1 if x < 0 else -1
        e, pr = monitor(x, 0.10, 1.22, 0.0, 0.92, "text")
        box((x, 0.10, 0.98), (0.62, 0.56, 0.46), col, 0.03)
        box((x, -0.185, 1.12), (0.46, 0.02, 0.11), cream, 0.008)
        label(word, (x, -0.200, 1.118), 0.088, dk, deep=0.003)
        box((x + s * 0.312, -0.02, 0.925), (0.03, 0.30, 0.27), dk, 0.010)  # the opening towards the belt
        mesh("vents", *merge([capsule((x - 0.16 + 0.04 * i, -0.186, 0.84), (x - 0.16 + 0.04 * i, -0.186, 0.97), 0.006, 0.006, 6, 2) for i in range(9)]), dk)
        M.append(pr[0])
    belt = clay("beltm", (0.06, 0.065, 0.07), 0.8, 0.0)
    box((0, -0.02, 0.775), (0.78, 0.30, 0.05), belt, 0.02)
    rib = mesh("ribs", *merge([capsule((-0.36 + 0.06 * i, -0.165, 0.802), (-0.36 + 0.06 * i, 0.125, 0.802), 0.004, 0.004, 6, 2) for i in range(13)]), clay("ribm", (0.13, 0.135, 0.14), 0.8, 0.0))
    mesh("rolls", *merge([cyl((x, -0.185, 0.775), (x, -0.172, 0.775), 0.018) for x in np.linspace(-0.33, 0.33, 7)]), st)
    B = []
    for _ in range(3):
        e = empty("block")
        own(e, box((0, 0, 0), (0.20, 0.20, 0.19), red, 0.02), label("lb", (0, -0.106, 0.008), 0.135, cream, deep=0.006))
        B.append(e)
    camera((0.0, -4.0, 1.62), (0.0, 0, 1.16), 46, 4.0, (0, -0.1, 1.0))

    def frame(t):
        rib.location = ((0.20 * t) % 0.06 - 0.03, 0, 0)
        for i, e in enumerate(B):
            x = -0.62 + 0.42 * (t - 0.1 - 1.35 * i)
            e.location, inside = (x, -0.02, 0.902), abs(x) > 0.60
            for o in e.children:
                o.hide_render = inside
        for i, o in enumerate(M):
            o.scale = (1, 1, 1)
    return frame


def arrow_(m, r=0.035):
    """An arrow along +x from the origin; grow() sets its whole length, tip included."""
    e = empty("arrow")
    s, h = mesh("shaft", *cyl((0, 0, 0), (1, 0, 0), r), m), mesh("tip", *capsule((0, 0, 0), (0.16, 0, 0), r * 2.5, 0.006, 28, 6), m)
    own(e, s, h)

    def grow(L):
        k = min(1.0, max(1e-3, L / 0.24))
        L = max(1e-3, L - 0.166 * k)
        s.scale, h.location = (L, 1, 1), (L, 0, 0)
        h.scale = (k, k, k)
    return e, grow


def shot_weak():
    """One push of the thruster, twice: what really happened, and what the computer believed. The arrows are 4.45 to 1."""
    missionroom()
    st, yel = props.steel(), clay("yel", (0.93, 0.62, 0.05), 0.6, 0.0)
    box((0, 0.35, 1.50), (2.30, 0.06, 2.0), clay("boardm", (0.035, 0.065, 0.085), 0.8, 0.0), 0.03)
    mesh("legs_", *merge([capsule((x, 0.36, 0.03), (x, 0.36, 0.60), 0.026, 0.026, 10, 2) for x in (-0.95, 0.95)] + [capsule((x, 0.05, 0.03), (x, 0.70, 0.03), 0.026, 0.026, 10, 2) for x in (-0.95, 0.95)]), st)
    mesh("bframe", *merge([capsule((-1.15, 0.31, z), (1.15, 0.31, z), 0.022, 0.022, 10, 2) for z in (0.50, 1.50, 2.50)] + [capsule((x, 0.31, 0.50), (x, 0.31, 2.50), 0.022, 0.022, 10, 2) for x in (-1.15, 1.15)]), st)
    mesh("grid_", *merge([capsule((x, 0.317, 0.52), (x, 0.317, 2.48), 0.0022, 0.0022, 6, 2) for x in np.arange(-1.0, 1.1, 0.2)] + [capsule((-1.13, 0.317, z), (1.13, 0.317, z), 0.0022, 0.0022, 6, 2) for z in np.arange(0.7, 2.45, 0.2)]), clay("gridm", (0.09, 0.15, 0.19), 0.8, 0.0))
    A_ = []
    for z, word, m in ((2.0, "REAL PUSH", clay("ar", (0.86, 0.30, 0.02), 0.4, 0.0)), (1.0, "WHAT THE COMPUTER SAW", clay("ab", (0.07, 0.42, 0.52), 0.4, 0.0))):
        e = probe()
        e.scale, e.location, e.rotation_euler = (0.52,) * 3, (-0.72, 0.05, z - 0.02), (0.05, 0.0, math.pi)
        t_ = label(word, (0, 0.300, z + 0.335), 0.105 if len(word) > 12 else 0.125, yel, deep=0.006)
        a, g = arrow_(m, 0.036)
        a.location = (-0.42, -0.02, z)
        A_.append((e, g, t_, a))
    camera((0.0, -4.3, 1.60), (0.0, 0, 1.36), 43, 5.6, (0, 0, 1.4))

    def frame(t):
        for (_, g, *_), L, t0 in zip(A_, (1.34, 1.34 / 4.45), (0.35, 1.15)):
            q = float(keys(t, (t0, 0), (t0 + 0.9, 1)))
            g(L * q)
    return frame


def shot_notice():
    """One of the engineers sees two curves drift apart and points it out. The other looks, and goes back to work."""
    craft = missionroom()
    desk(-1.45, 1.45, -0.62)
    a, b = engineer(2), engineer(1)
    deskthings(0.62, -0.535, 0.74, 5)
    mon, _ = monitor(-0.98, -0.52, 0.74, 0.62, 0.95, "plot")
    camera((-0.06, -4.2, 1.66), (-0.12, 0, 1.36), 45, 4.0, (0, -0.1, 1.4))

    def frame(t):
        craft(0.62 + 0.02 * t)
        k = 0.95
        play(a, t, (-0.28, 0.05, 0), -0.30, 2.1, R=((0.5, (-0.10, -0.40, 0.90)), (1.2, (-0.25, -0.38, 1.11)), (3.3, (-0.25, -0.38, 1.11)), (4.0, (-0.12, -0.38, 0.92))), L=((0.5, (0.16, -0.36, 0.90)),),
             palm={"R": (A([0.0, 0.0, -1.0]), A([-0.96, -0.26, 0.10]), "point")}, down={"L": (0, 0.05, 1.0)}, head=((0.3, (-0.35, -0.12, 0)), (1.3, (-0.35, -0.10, 0)), (1.9, (0.62, 0.02, 0)), (3.4, (0.62, 0.02, 0)), (4.1, (0.10, -0.18, 0))), gaze=((0.3, (-0.5, -0.3)), (1.2, (-0.5, -0.3)), (1.7, (0.5, 0)), (3.5, (0.3, 0)), (3.9, (0, -0.5))),
             face=dict(focus=((0.8, 0.2), (1.3, 0.5)), plead=((1.8, 0.1), (2.4, 0.7)), smile=0.0))
        q = [0.012 * max(0.0, math.sin(9.0 * t + f)) * (1 if t < 1.4 or t > 3.7 else 0) for f in (0, 2.1)]
        play(b, t, (0.62, 0.05, 0), 0.0, 3.3, L=(0.095, -0.50, 0.780 + q[0]), R=(-0.095, -0.50, 0.780 + q[1]), lean=((0, (0.13, 0)),), head=((1.5, (0.0, -0.24, 0)), (2.1, (-0.62, -0.02, 0)), (3.1, (-0.62, -0.02, 0)), (3.7, (0.0, -0.24, 0))), gaze=((1.4, (0, -0.6)), (1.9, (-0.5, 0)), (3.1, (-0.5, 0)), (3.6, (0, -0.6))),
             face=dict(focus=((1.6, 0.2), (2.3, 0.6))), **TYPE)
    return frame


def shot_approach():
    """Two ways past Mars: the planned one well above the ground, the real one far lower. Heights are 140 to 35; the planet's size is not to that scale."""
    space((-0.55, -0.65, 0.55), 40)
    C0, R0_ = A([0.0, 3.0, -4.55]), 5.0
    mars = marsball(C0, R0_)
    cream, red = glow((0.98, 0.90, 0.66), 1.5), glow((1.0, 0.24, 0.05), 2.4)

    def way(h, n=46):
        out = []
        for u in np.linspace(-1, 1, n):
            a = 0.62 * u
            r = R0_ + h + 1.10 * h * u * u + 0.42 * u * u
            out.append(C0 + A([r * math.sin(a), -0.9, r * math.cos(a)]))
        return out
    W = [(way(1.52), cream, 0.15, 2.3), (way(0.38), red, 4.0, 5.3)]
    D = []
    for P, m, t0, t1 in W:
        for i, (p, q) in enumerate(list(zip(P, P[1:]))[::2]):
            D.append((mesh("dash", *capsule(p, p + (q - p) * 0.9, 0.022, 0.022, 10, 2), m), t0 + (t1 - t0) * i / (len(P) / 2)))
    e = probe()
    e.scale = (0.62,) * 3
    st = clay("ruler", (0.86, 0.82, 0.70), 0.6, 0.0)
    G = []
    for h, x, t0 in ((1.52, -0.02, 1.35), (0.38, 0.02, 4.75)):
        o = mesh("height", *merge([capsule((0, 0, 0), (0, 0, h), 0.010, 0.010, 8, 2), capsule((-0.06, 0, 0.004), (0.06, 0, 0.004), 0.010, 0.010, 8, 2), capsule((-0.06, 0, h), (0.06, 0, h), 0.010, 0.010, 8, 2)]), st)
        o.location = (x, 2.1, R0_ + C0[2])
        G.append((o, t0))
    camera((0.0, -5.6, 1.75), (0.0, 1.5, 1.42), 39, 11.0, (0, 2.0, 1.0))

    def frame(t):
        for o, t0 in D:
            o.hide_render = t < t0
        for o, t0 in G:
            k = float(keys(t, (t0, 0), (t0 + 0.35, 1)))
            o.scale, o.hide_render = (1, 1, max(1e-3, k)), k < 0.02
        G[0][0].hide_render = G[0][0].hide_render or t > 4.0
        P = W[1][0]
        u = float(np.clip((t - 3.95) / 1.7, 0, 0.999)) * (len(P) - 1)
        i = int(u)
        p = P[i] + (P[min(i + 1, len(P) - 1)] - P[i]) * (u - i)
        e.location, e.rotation_euler = tuple(p + A([0, -0.05, 0.0])), (0.18, 0.25 + 0.5 * (u / len(P) - 0.5), -0.3)
        for o in e.children:
            o.hide_render = t < 3.95
        mars.rotation_euler = (0.0, 0.012 * t, 0.0)
    return frame


SIGNAL = 0.45


def shot_signal():
    """Close on the screen: the signal beats, then falls flat."""
    return shot_silence((0.0, -2.05, 1.30), (0.0, -0.45, 1.17), 45, 0.0)


def shot_silence(pos=(0.0, -4.3, 1.62), look=(0.0, 0, 1.38), lens=48, late=0.9):
    """The control room waits. The trace on the screen has gone flat."""
    craft = missionroom()
    craft(0.985)
    desk(-1.45, 1.45, -0.62)
    a, b, c = engineer(0), engineer(2), engineer(1)
    e, _ = monitor(0.0, -0.62, 0.74, 0.0, 0.92, "none")
    g = glow((0.25, 0.95, 0.55), 2.0)
    N = 60
    X = np.linspace(-0.20, 0.20, N)
    trace = mesh("trace", *merge([capsule((x0, -0.074, 0.325), (x1, -0.074, 0.325), 0.0048, 0.0048, 6, 2) for x0, x1 in zip(X, X[1:])]), g)
    own(e, trace)
    base = A([v.co[:] for v in trace.data.vertices])
    camera(pos, look, lens, 4.0, (0, -0.1, 1.4) if late else (0, -0.68, 1.15))

    def frame(t):
        t = t + late
        P = base.copy()
        head_ = 0.20 - 0.40 * max(0.0, t + 1.0 if late else t - SIGNAL) / (1.3 if late else 0.55)  # the living part of the trace runs off to the left
        live = np.clip((head_ - P[:, 0]) / 0.02, 0, 1)
        P[:, 2] += live * 0.085 * np.sin(75 * (P[:, 0] + 0.31 * t)) * (0.6 + 0.4 * np.sin(23 * (P[:, 0] + 0.31 * t)))
        co(trace, P)
        for p, x, y, yaw, sd, hd, d in ((a, -0.72, 0.10, 0.35, 1.7, (0.05, -0.12, 0), 0.0), (b, 0.02, 0.42, 0.0, 3.1, (0.0, -0.14, 0), 0.25), (c, 0.74, 0.10, -0.35, 2.3, (-0.05, -0.12, 0), 0.5)):
            s = 1 if p is c else -1
            play(p, t, (x, y, 0), yaw, sd, head=((1.5 + d, hd), (2.3 + d, (hd[0] + (0.0 if p is b else -0.45 * s), -0.20 if p is b else 0.0, 0.0))), gaze=((0.2, (0, -0.5)), (1.7 + d, (0, -0.5)), (2.2 + d, (0, -0.7) if p is b else (-0.4 * s, 0))), face=dict(plead=((0.8 + d, 0.2), (1.8 + d, 0.9)), focus=((0.8 + d, 0.3), (1.8 + d, 0.0)), smile=0.0), palm=EASY)
    return frame


def shot_mars():
    """The spacecraft comes in too low over Mars and passes behind the planet. NASA does not know whether it burned up or flew on, so neither is shown."""
    space()
    mars, e = marsball(A([0.6, 4.5, -3.1]), 4.0), probe()
    camera((0.0, -5.2, 1.7), (0.0, 1.0, 1.05), 40, 11.0, (0, 0.2, 1.2))

    def frame(t):
        t = 1.3 + 1.9 * t
        u = ease_(t / 6.0) * 0.4 + 0.6 * t / 6.0
        e.location = (-1.15 + 1.9 * u, -0.6 + 2.6 * u, 2.05 - 0.95 * u)
        e.rotation_euler = (0.18, 0.22 + 0.10 * u, -0.35 + 0.22 * u)
        mars.rotation_euler = (0.2, 0.25, 0.012 * t)
    return frame


def shot_paper():
    """Over the writer's own shoulder: the last row of the fuel form is filled in and ticked. The figures cannot be read, on purpose."""
    apron()
    cap, pad, biro = quintal(), clipboard(4), pen()
    z = 0.0112
    blue = clay("penink", (0.03, 0.08, 0.36), 0.5, 0.0)
    y = float(np.linspace(0.0456, -0.125, 8)[4])
    R = np.random.default_rng(15)
    P = [scrawl(-0.014, y, R), scrawl(0.038, y, R), [(0.046, y - 0.030), (0.054, y - 0.041), (0.076, y - 0.010)]]  # two figures and a tick
    I, K, t = [], [(P[0][0], 0.0)], 0.25
    for s_, dur in zip(P, (0.75, 0.75, 0.35)):  # pen keys: along each stroke, then over to the next
        t += 0.22
        K.append((s_[0], t))
        Q = s_ if len(s_) > 4 else [tuple(A(a) + (A(b_) - A(a)) * k) for a, b_ in zip(s_, s_[1:]) for k in np.linspace(0, 1, 6)]
        for a, b_ in zip(Q, Q[1:]):
            t += dur / (len(Q) - 1)
            o = mesh("ink_", *capsule((*a, z), (*b_, z), 0.0013, 0.0013, 6, 2), blue)
            own(pad, o)
            I.append((o, t))
            K.append((b_, t))
    K.append(((0.088, y - 0.030), t + 0.35))
    T = [k[1] for k in K]
    camera((0.03, -0.24, 1.62), (0.0, -0.470, 1.045), 35, 5.6, (0.0, -0.45, 1.09))

    def frame(t):
        nib = (float(np.interp(t, T, [k[0][0] for k in K])), float(np.interp(t, T, [k[0][1] for k in K])))
        noting(cap, t, (0, 0, 0), 0.0, 3.0, pad, biro, ((0, nib),))
        cap.head.hide_render = True  # the camera is where the writer's eyes are
        for o, _ in cap.extra:
            o.hide_render = True
        for o, a in I:
            o.hide_render = t < a
    return frame


def shot_both():
    """The jet and the spacecraft as two models. Each needed its own unit; each was given pounds."""
    studio(board=False)
    box((0, 0, 0.28), (3.0, 1.0, 0.56), clay("bench", (0.16, 0.075, 0.03), 0.7, 0.10), 0.05)
    props.bench_detail(3.0, 0.56)
    cream, dk, st = clay("num", (0.84, 0.76, 0.58), 0.55, 0.0), clay("ink", (0.03, 0.03, 0.035), 0.6, 0.0), props.steel()
    red, teal = clay("blk", (0.55, 0.075, 0.03), 0.45, 0.05), clay("blk2", (0.10, 0.33, 0.36), 0.45, 0.05)
    j = Jet()
    e = probe()
    e.scale = (0.36,) * 3
    for x in (-0.44, 0.32):
        mesh("stand", *merge([capsule((x, 0.10, 0.57), (x, 0.10, 1.47 if x < 0 else 1.44), 0.016, 0.012, 12, 3), egg((x, 0.10, 0.565), (0.17, 0.13, 0.022))]), st)
    B = []
    for x, word in ((-0.44, "kg"), (0.44, "metric")):
        box((x, -0.30, 0.615), (0.50, 0.24, 0.10), teal, 0.02)
        label(word, (x, -0.428, 0.612), 0.080, cream, deep=0.005)
        b = empty("block")
        own(b, box((0, 0, 0), (0.23, 0.22, 0.21), red, 0.025), label("lb", (0, -0.116, 0.010), 0.155, cream, deep=0.007))
        B.append(b)
    camera((0.0, -4.5, 1.66), (0.0, 0, 1.12), 54, 4.0, (0, -0.1, 1.1))

    def frame(t):
        j.at((-0.44, 0.10, 1.50), 0.0 - 2.55 + 0.05 * t, 0.03, 0.0, 0.165)
        e.location, e.rotation_euler = (0.32, 0.10, 1.52), (0.10, 0.08, -0.28 + 0.05 * t)
        for b, x, t0 in ((B[0], -0.44, 0.35), (B[1], 0.44, 0.95)):
            q = float(keys(t, (t0, 0), (t0 + 0.65, 1)))
            b.location = (x + (1 - q) * 1.1 * (1 if x > 0 else -1), -0.30, 0.772)
    return frame


def shot_share():
    """A pilot and an engineer, side by side: a sheepish look at each other, then at us."""
    studio()
    cap, en = pearson(), engineer(2)
    camera((0.0, -4.3, 1.62), (0.0, 0, 1.22), 59, 4.0, (0, -0.2, 1.4))

    def frame(t):
        up = lambda s: ((1.9, IDLE[s]), (2.6, (0.31 if s == "L" else -0.31, -0.24, 1.00)), (4.2, (0.31 if s == "L" else -0.31, -0.24, 1.00)), (4.9, IDLE[s]))  # noqa: E731
        op = {"L": (A([-0.15, -0.35, 0.92]), A([0.45, -0.85, 0.10])), "R": (A([0.15, -0.35, 0.92]), A([-0.45, -0.85, 0.10]))}
        play(cap, t, (0.44, 0, 0), -0.16, 1.4, head=((0.3, (-0.45, 0.0, 0)), (1.1, (-0.45, 0.0, 0)), (1.8, (0.12, 0.02, 0.07))), gaze=((0.2, (-0.5, 0)), (1.0, (-0.5, 0)), (1.5, (0.0, 0.05))), face=dict(plead=((0.3, 0.2), (1.8, 0.5)), smile=((1.6, 0.2), (2.6, 0.7))), palm=EASY)
        play(en, t, (-0.44, 0, 0), 0.16, 2.8, L=up("L"), R=up("R"), head=((0.5, (0.48, 0.0, 0)), (1.3, (0.48, 0.0, 0)), (2.1, (-0.12, 0.02, -0.08))), gaze=((0.3, (0.5, 0)), (1.2, (0.5, 0)), (1.8, (0.0, 0.05))), face=dict(plead=((0.3, 0.3), (2.2, 0.7)), smile=((2.0, 0.1), (3.0, 0.6))), palm=op if 1.95 < t else EASY)
    return frame


ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--clip", nargs=2, type=float, help="seconds: render these frames into the folder --out")
ap.add_argument("--at", type=float, nargs="+", default=[2.0], help="the moments shown by stills; with several, --out needs a %%s")
ap.add_argument("--every", type=int, default=1)
ap.add_argument("--size", nargs=2, type=int, default=[1080, 1920])
args = ap.parse_args()
setup(args.pct, args.samples)
S.render.resolution_x, S.render.resolution_y = args.size
frame = globals()["shot_" + args.shot]()

if args.clip:
    Path(args.out).mkdir(parents=True, exist_ok=True)
    for f in range(round(args.clip[0] * FPS), round(args.clip[1] * FPS), args.every):
        name = Path(args.out) / f"{f:04d}.jpg"
        if name.exists():
            continue
        t0 = time.time()
        frame(f / FPS)
        bpy.context.view_layer.update()  # or the picture still shows the camera and props of the frame before
        S.render.filepath = str(name)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(time.time() - t0, 1), flush=True)
else:
    for a in args.at:
        frame(a)
        bpy.context.view_layer.update()
        S.render.filepath = args.out.replace("%s", f"{a:g}")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("STILL", a, round(time.time() - t0, 1), flush=True)
