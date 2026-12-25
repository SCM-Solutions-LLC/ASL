"""The shots of the accelerator-head short, in clay. Each returns frame(t), t in seconds from the start of its own shot.
  python scenes.py --shot lean --out /tmp/x.jpg --at 2 [--pct 50] [--samples 16]
  python scenes.py --shot lean --out /tmp/frames/lean --clip 0 5.2 --pct 57 --samples 4     (a stopped run carries on)
What is recorded and what is invented is listed in script/accelerator-head.txt."""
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
from kit import A, FPS, RF, S, SIZE, ZB, Beam, Puppet, Trek, blink, book, box, camera, capsule, clay, clock, co, desk, egg, glow, hall, keys, lamp, merge, mesh, pipe, planted, room, rot, rz, setup, spring, stance, surf, tube, wob, world  # noqa: E402

IDLE = {"L": (0.25, -0.07, 0.75), "R": (-0.25, -0.07, 0.75)}
WHITE, SHIRT, GREY = (0.62, 0.60, 0.54), (0.045, 0.14, 0.30), (0.075, 0.075, 0.085)


def k_(v):
    """A constant, or (time, value) keys."""
    return v if isinstance(v, (list, tuple)) and v and isinstance(v[0], tuple) else ((0, v),)


def play(p, t, at, yaw=0.0, sd=1.0, L=None, R=None, head=(0, 0, 0), face=None, gaze=(0, 0), lean=(0, 0), crouch=0.0, twist=0.0, grip=None, poles=None, feet=None, f=1.5, z=0.6, toe=None, arms=0.0, wrist=0.0, still=1.0):
    """One actor standing at `at`. Everything can be keyed; arms are springs, eyes and head are eased, breath and sway never stop."""
    k, at = p.size, A(at, float)
    sh = (0.014 * still * wob(t, sd, 0.8), 0.010 * still * wob(t, sd + 5, 0.7), -0.012 + 0.006 * still * wob(t, sd + 2, 0.9) - float(keys(t, *k_(crouch))))
    b, ft = planted(at, yaw, k, sh, feet or stance(at, yaw, k))
    hands = {s: spring(t, *k_(v if v is not None else IDLE[s]), f=f, z=z) + 0.007 * A([wob(t, sd + 7), wob(t, sd + 8), wob(t, sd + 9)]) for s, v in (("L", L), ("R", R))}
    fc = {n: float(keys(t, *k_(v))) for n, v in (face or dict(smile=0.3)).items()}
    hands["L"], hands["R"] = hands["L"] + A([0, 0.16 * arms, 0.03 * abs(arms)]), hands["R"] + A([0, -0.16 * arms, 0.03 * abs(arms)])
    g = {s: (hands[s] if c is None else c, ax) for s, (c, ax) in (grip or {}).items()}
    for s, c, w in [(s, c, 0.075) for s, (c, _) in g.items()] + ([(s, hands[s], wrist) for s in "LR"] if wrist else []):  # the wrist sits behind the fist, towards the shoulder
        d = c - A([0.17 if s == "L" else -0.17, 0, 1.18])
        hands[s] = c - d / np.linalg.norm(d) * w
    p.pose(b, yaw, keys(t, *k_(lean)) + 0.012 * still * A([wob(t, sd + 1, 0.8), wob(t, sd + 3, 0.8)]), hands, poles or {}, ft, keys(t, *k_(head)) + 0.018 * still * A([wob(t, sd + 3, 0.6), wob(t, sd + 4, 0.7), wob(t, sd + 6, 0.6)]), fc, blink(t, sd), keys(t, *k_(gaze)), g, float(keys(t, *k_(twist))) - 0.08 * arms, swing=(0.02 * wob(t - 0.2, sd), 0.02 * wob(t - 0.2, sd + 1)), toe=toe)
    p.now = b
    return hands


def under(p, yaw, lean, target):
    """Where to stand, and how far to bend the knees, so that the leaning head is at `target`."""
    c = A([0, -0.012 * math.cos(lean) - 0.707 * math.sin(lean), 0.74 - 0.012 * math.sin(lean) + 0.707 * math.cos(lean)])
    q = A(target, float) - rz(yaw) @ c * p.size
    return A([q[0], q[1], 0.0]), -q[2]


def stuck(p, name, V, F, m):
    """Something that rides on the head, given in head units (x to the figure's right, y forward, z up)."""
    o = mesh(name, A(V) * SIZE, F, m)
    p.extra.append((o, None))
    return o


def half(p):
    """The left side of the face no longer moves (head x below zero is the figure's left)."""
    at, eyes = p.H.at, None  # noqa: F841

    def both(w, shut, gaze=(0, 0)):
        a, b = at(w, shut, gaze), at(dict(spent=0.35), shut * 0.4, gaze)
        if len(a) != len(b):
            return a
        k = np.clip(0.5 - b[:, 0] / (0.022 * SIZE), 0, 1)[:, None]
        q = a * (1 - k) + b * k
        n = len(p.H.fix)
        q[n:, 2] -= (0.006 * SIZE) * k[n:, 0]
        return q
    p.H.at = both
    return p


def anatoli(old=False):
    """An invented physicist in a lab coat. Not a likeness."""
    return Puppet(5, "lab", "fair", "part", (0.33, 0.32, 0.31) if old else (0.060, 0.030, 0.014), WHITE, SHIRT, GREY, old=old, size=1.0)


def doctor(i):
    c = [("fair", "ring", (0.30, 0.29, 0.28), (0.10, 0.30, 0.27)), ("tan", "bun", (0.05, 0.028, 0.015), (0.20, 0.36, 0.34)), ("fair", "crop", (0.20, 0.09, 0.03), (0.16, 0.33, 0.36))][i]
    return Puppet(40 + i, "now" if i == 1 else "lab", c[0], c[1], c[2], c[3], (0.62, 0.62, 0.58), (0.10, 0.16, 0.17), size=(1.0, 0.95, 1.03)[i])


def spanner():
    m = clay("spanner", (0.55, 0.57, 0.60), 0.32, 0.15)
    return mesh("spanner", *merge([capsule((0, 0, -0.10), (0, 0, 0.16), 0.017, 0.017), capsule((0, 0, 0.17), (0.036, 0, 0.225), 0.017, 0.014), capsule((0, 0, 0.17), (-0.036, 0, 0.225), 0.017, 0.014)]), m)


def hold(o, c, d):
    """Turn a prop whose length is z along d, and put it at c."""
    o.location, o.rotation_euler = V(tuple(c)), V(tuple(d)).to_track_quat("Z", "Y").to_euler()


def world_of(p, yaw, q):
    return p.now + rz(yaw) @ (A(q, float) * p.size)


def nearer(cam, t, T, pos, look, lens, push=0.10):
    """A second, closer view that takes over at T seconds, creeping in."""
    if t >= T:
        cam.location = V(pos) + (V(look) - V(pos)).normalized() * push * (t - T)
        cam.rotation_euler = (V(look) - V(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.dof.focus_distance = (V(look) - V(pos)).length


LEFT = -math.pi / 2  # facing along the beam, his left side to the camera
SPOT = (0.10, 0.012, ZB + 0.030)


def leaning(p, t, t0, t1, face, tool, sd=1.0, still=1.0):
    """He bends over the detector, spanner in hand, until his head is in the gap of the pipe."""
    lo, hi = 0.10, 0.50
    at, cr = under(p, LEFT, hi, SPOT)
    q = float(keys(t, (t0, 0), (t1, 1)))
    ln = lo + (hi - lo) * q
    turn = 0.05 * math.sin(math.tau * 0.8 * t) * q
    g = keys(t, (t0, (-0.05, -0.42, 1.05)), (t1, (0.02, -0.50, 0.94)))
    play(p, t, at, LEFT, sd, R=((t0, (-0.20, -0.30, 1.0)), (t1, (-0.14, -0.46, 0.90))), lean=(ln, 0), crouch=cr * q, head=(0.0, ln - 0.03 - 0.10 * (1 - q), 0), face=face, gaze=(0, -0.5), grip={"L": (A([0.05, g[1], g[2] + turn]), (0.1, -0.35, 1))}, still=still)
    hold(tool, world_of(p, LEFT, (0.05, g[1], g[2] + turn)), rz(LEFT) @ A([0.1 + turn * 6, -0.55, 1]))


# ---- the hall --------------------------------------------------------------------------------------------------------------
def shot_lean():
    """The opening: a man in a lab coat puts his head into the gap of a huge machine."""
    hall()
    him, tool = anatoli(), spanner()
    cam = camera((-1.05, -5.6, 1.72), (0.02, 0, 1.17), 64, 2.0, (0.1, 0, 1.4))
    p0 = cam.location.copy()

    def frame(t):
        leaning(him, t, 0.1, 2.3, dict(focus=0.7), tool)
        cam.location = p0 + V((0.03 * t, 0.15 * t, 0))
        nearer(cam, t, 3.1, (-1.55, -2.9, 1.55), (0.0, -0.05, 1.18), 52)
    return frame


def through(him):
    """The beam on both sides of the head: in at the back, out by the left side of the nose."""
    return [Beam((5, 0.012, ZB + 0.012), (0.10, 0.012, ZB + 0.012)), Beam((0.02, -0.012, ZB + 0.006), (-5, -0.032, ZB + 0.006))]


def shot_beam():
    """The beam: a thin line straight through."""
    hall()
    him, tool, b = anatoli(), spanner(), None
    b = through(him)
    a = lamp("POINT", (-0.42, -0.25, ZB + 0.05), 0, (1.0, 0.70, 0.25), 0.05)
    c = lamp("POINT", (0.50, -0.25, ZB + 0.05), 0, (1.0, 0.70, 0.25), 0.05)
    cam = camera((-1.15, -3.7, 1.62), (0.0, 0, 1.23), 60, 2.2, (0.0, -0.1, 1.4))
    p0 = cam.location.copy()

    def frame(t):
        on = t > 0.55
        leaning(him, t + 9, 0, 1, dict(focus=0.7 if not on else 0.1, awe=((0, 0), (9.6, 0), (9.85, 1.0)), smile=0.0), tool, still=0.4)
        for x in b:
            x.on(on)
        a.data.energy = c.data.energy = 7.0 * float(keys(t, (0.55, 0), (0.75, 1))) * (1 + 0.08 * math.sin(31 * t))
        cam.location = p0 + V((0.03 * t, 0.16 * t, 0))
    return frame


def shot_what():
    """Close on the face with the line of light beside it."""
    hall()
    him, tool = anatoli(), spanner()
    b = through(him)
    lamp("POINT", (-0.42, -0.30, ZB + 0.05), 6, (1.0, 0.70, 0.25), 0.05)
    cam = camera((-2.0, -1.55, 1.50), (0.02, -0.03, 1.26), 52, 3.0, (-0.1, -0.1, 1.38))
    p0 = cam.location.copy()

    def frame(t):
        leaning(him, t + 11.6, 0, 1, dict(awe=0.95, fear=((11.6, 0.0), (13, 0.35))), tool, still=0.5)
        cam.location = p0 + V((0.10 * t, 0.075 * t, -0.01 * t))
    return frame


def shot_name():
    """Before it happens: he walks along the ring, clipboard under his arm, and stops."""
    hall(gap=0.40)
    him = anatoli()
    pad = box((0, 0, 0), (0.24, 0.03, 0.32), clay("pad", (0.35, 0.16, 0.05), 0.6, 0.2), 0.012)
    page = box((0, 0, 0), (0.20, 0.036, 0.27), clay("page", (0.80, 0.76, 0.64), 0.8, 0.1), 0.012)
    cam = camera((0.10, -5.0, 1.75), (0.0, 0, 1.17), 58, 2.0, (0, -0.9, 1.45))
    p0 = cam.location.copy()
    go = Trek((0.80, -0.95, 0), LEFT, 0.80, 1.25, 1.0, 1.35)

    def frame(t):
        at, yaw, feet, toe, arms = go.at(t)
        c = A([0.10, -0.40, 1.10])
        play(him, t, at, yaw, 1.5, feet=feet, toe=toe, arms=0, L=(0.17, -0.30, 1.03), R=((1.0, (-0.22, -0.12, 0.80)), (1.6, (-0.02, -0.36, 1.16))), head=((0.8, (0.0, -0.05, 0)), (1.5, (0.1, -0.20, 0.0)), (1.9, (0.1, -0.20, 0)), (2.4, (-0.05, 0.04, 0.06))), gaze=((0.8, (0, 0)), (1.3, (0.2, -0.8)), (1.9, (0.2, -0.8)), (2.1, (0, 0.1))), face=dict(smile=((1.9, 0.2), (2.5, 0.75)), focus=((1.0, 0), (1.5, 0.4), (1.9, 0.4), (2.2, 0))))
        for o in (pad, page):
            o.location = V(tuple(world_of(him, yaw, c + A([0, 0.018 if o is pad else 0.004, 0]))))
            o.rotation_euler = (-0.55, 0, yaw)
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def shot_protons():
    """Inside the pipe: small round protons racing through ring after ring of magnets."""
    world((0.02, 0.05, 0.09), 0.6)
    cop, blue, red = clay("coil", (0.45, 0.13, 0.04), 0.4, 0.2), clay("yoke", (0.030, 0.115, 0.30), 0.5, 0.3), clay("proton", (0.95, 0.30, 0.03), 0.3, 0.1)
    rings = []
    for i in range(9):
        a = np.linspace(0, math.tau, 33)
        o = [tube([(r * math.cos(q), d, r * math.sin(q)) for q in a], w, m, 12) for r, d, w, m in ((1.15, 0, 0.17, blue), (0.98, 0.30, 0.085, cop), (0.98, -0.30, 0.085, cop))]
        rings.append(o)
    far = mesh("end", *egg((0, 26, 0), (0.30, 0.1, 0.30)), glow((1.0, 0.60, 0.20), 3))
    R = np.random.default_rng(4)
    balls = [(mesh("proton", *egg((0, 0, 0), (0.10,) * 3), red), 0.12 + 0.42 * R.random(), R.uniform(0, math.tau), 16 * i / 22) for i in range(22)]
    lamp("POINT", (0.4, -2.6, 0.8), 110, (1.0, 0.85, 0.65), 0.4)
    lamp("POINT", (-0.3, 4.5, 0.3), 120, (1.0, 0.70, 0.40), 0.4)
    lamp("POINT", (0.2, 11, -0.2), 160, (0.5, 0.75, 1.0), 0.4)
    cam = camera((0.10, -3.2, 0.10), (0, 10, -0.35), 34, 2.8, (0, 2.0, 0))
    far.visible_shadow = False

    def frame(t):
        for i, o in enumerate(rings):
            y = (i * 2.4 - 5.0 * t) % (9 * 2.4) - 2.5
            for q in o:
                q.location = (0, y, 0)
        for o, r, a, y in balls:
            d = (y + 8.0 * t) % 16
            o.location = (r * math.cos(a + 0.3 * t), d - 2.8, r * math.sin(a + 0.3 * t))
            o.scale = (0.9, 1.35, 0.9)
        cam.location.x = 0.10 + 0.04 * math.sin(t)
    return frame


def phone():
    m = clay("phone", (0.035, 0.035, 0.04), 0.3, 0.12)
    return mesh("handset", *merge([capsule((0, 0, -0.085), (0, 0, 0.085), 0.021, 0.021), egg((0, -0.028, -0.10), (0.036, 0.040, 0.032)), egg((0, -0.028, 0.10), (0.036, 0.040, 0.032))]), m)


def shot_call():
    """The alarm lamp blinks; he rings the control room."""
    room((0.30, 0.36, 0.26), (0.16, 0.10, 0.06))
    red = desk()
    him, ph = anatoli(), phone()
    base = clay("phoneb", (0.035, 0.035, 0.04), 0.3, 0.12)
    mesh("cradle", *merge([egg((-0.62, -0.72, 0.87), (0.13, 0.11, 0.06)), egg((-0.62, -0.74, 0.92), (0.065, 0.065, 0.03))]), base)
    glo = lamp("POINT", (0.60, 0.75, 1.82), 0, (1.0, 0.06, 0.02), 0.08)
    cam = camera((0.25, -4.7, 1.80), (0.05, 0, 1.24), 56, 2.0, (-0.1, -0.1, 1.5))
    p0 = cam.location.copy()
    at = A([-0.12, 0.10, 0])

    def frame(t):
        on = (t * 1.6) % 1 < 0.55
        red.hide_render = False
        red.scale = (1, 1, 1)
        red.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9 if on else 0.25
        glo.data.energy = 14 if on else 0
        ear = A([-0.225, -0.10, 1.40])
        h = keys(t, (0.55, (-0.38, -0.42, 1.0)), (1.25, tuple(ear)))
        play(him, t, at, 0.10, 2.0, R=None, L=((1.6, (0.30, -0.25, 0.98)), (2.2, (0.36, -0.40, 1.30)), (3.6, (0.36, -0.40, 1.30)), (4.4, (0.30, -0.25, 0.98))), grip={"R": (h, (0.0, 0.18, 1))}, poles={"R": (-0.8, 0.1, -0.7)},
             head=((0.0, (0.55, 0.10, 0)), (0.5, (0.55, 0.10, 0)), (1.2, (0.05, 0.0, -0.07)), (3.5, (0.1, 0.03, -0.09))), gaze=((0.3, (0.8, 0.3)), (0.7, (0, 0))), face=dict(say=((1.2, 0), (1.4, 0.8), (1.65, 0.15), (1.9, 0.9), (2.15, 0.2), (2.4, 0.7), (2.7, 0.1), (2.95, 0.8), (3.2, 0.2), (3.45, 0.7), (3.8, 0)), focus=((0.8, 0.5), (1.6, 0.2)), awe=((0.0, 0.5), (0.9, 0.0)), smile=((3.8, 0), (4.3, 0.4))))
        c = world_of(him, 0.10, h)
        hold(ph, c, rz(0.10) @ A([0.05, 0.20, 1]))
        cam.location = p0 + V((0, 0.09 * t, 0))
        nearer(cam, t, 2.75, (-0.75, -3.0, 1.62), (-0.10, 0.0, 1.27), 52)
    return frame


def shot_early():
    """The clock: five minutes are marked, and he is already on his way."""
    room((0.36, 0.25, 0.12), (0.14, 0.09, 0.06))
    turn = clock((0.0, 1.45, 2.18), 0.46)
    him = anatoli()
    cam = camera((0.0, -4.9, 1.95), (0.0, 0, 1.42), 60, 2.4, (0, 1.0, 2.0))
    p0 = cam.location.copy()
    go = Trek((-0.95, 0.35, 0), math.pi / 2, 2.4, 2.1)

    def frame(t):
        turn(20 + 0.75 * t)
        at, yaw, feet, toe, arms = go.at(t)
        play(him, t, at, yaw, 1.5, feet=feet, toe=toe, arms=arms, head=(0.10, 0.0, 0), face=dict(smile=0.35), R=(-0.22, -0.10, 0.78), L=(0.22, -0.10, 0.78))
        cam.location = p0 + V((0, 0.12 * t, 0))
    return frame


def doorway(dark=True):
    """The way into the hall: a heavy door, and above it a warning sign."""
    room((0.17, 0.24, 0.25), (0.115, 0.115, 0.12), 0.9, 0.85)
    frame_, leafm, iron = clay("frame", (0.42, 0.20, 0.03), 0.55, 0.3), clay("leaf", (0.24, 0.29, 0.33), 0.5, 0.3), clay("iron", (0.05, 0.05, 0.06), 0.4, 0.2)
    void = glow((0.10, 0.27, 0.42), 0.9)
    box((0, 0.85, 1.03), (1.06, 0.05, 2.06), void, 0.01)
    for x in (-0.60, 0.60):
        box((x, 0.80, 1.06), (0.16, 0.24, 2.24), frame_, 0.03)
    box((0, 0.80, 2.14), (1.36, 0.24, 0.16), frame_, 0.03)
    box((0, 0.76, 2.52), (0.86, 0.22, 0.38), iron, 0.04)
    face = box((0, 0.645, 2.52), (0.74, 0.03, 0.27), glow((1.0, 0.07, 0.02), 4.5) if not dark else clay("glass", (0.085, 0.040, 0.036), 0.25, 0.1), 0.012)
    mark = clay("mark", (0.20, 0.13, 0.11), 0.4, 0.1) if dark else glow((1.0, 0.75, 0.35), 5)
    a = [(0.095 * math.cos(q), 0.622, 2.505 + 0.095 * math.sin(q)) for q in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6, math.pi / 2)]
    tube(a, 0.012, mark, 8)
    tube([(0, 0.62, 2.545), (0, 0.62, 2.495)], 0.011, mark, 8)
    mesh("dot", *egg((0, 0.62, 2.472), (0.012, 0.010, 0.012)), mark)
    e = bpy.data.objects.new("hinge", None)
    S.collection.objects.link(e)
    e.location = (-0.52, 0.80, 0)
    for o in (box((0.52, 0, 1.02), (1.02, 0.09, 2.02), leafm, 0.03), box((0.52, -0.055, 1.52), (0.74, 0.03, 0.62), leafm, 0.02), box((0.52, -0.055, 0.55), (0.74, 0.03, 0.72), leafm, 0.02), tube([(0.90, -0.10, 0.98), (0.90, -0.10, 1.18)], 0.028, iron)):
        o.parent = e
    return e, face


def shot_door():
    """No light on the sign, no lock on the door."""
    hinge, _ = doorway()
    him = anatoli()
    lamp("SPOT", (0.3, -2.2, 3.4), 60, (1.0, 0.85, 0.65), 0.3, (0, 0.7, 2.45), 24)
    cam = camera((0.50, -5.3, 1.95), (0.05, 0.6, 1.40), 50, 2.4, (0, 0.6, 2.0))
    p0 = cam.location.copy()
    at, yaw = A([0.74, 0.10, 0]), -2.60

    def frame(t):
        op = -1.25 * float(keys(t, (1.55, 0), (3.0, 1)))
        hinge.rotation_euler = (0, 0, op)
        knob = A([-0.52, 0.80, 0]) + rz(op) @ A([0.90, -0.14, 1.08])
        w = rz(-yaw) @ (knob - at)
        go_ = float(keys(t, (2.05, 0), (2.7, 1)))
        reach = keys(t, (0.6, (0.20, -0.20, 0.85)), (1.35, tuple(w)))
        if t > 1.35:
            reach = w * (1 - go_) + A([0.24, -0.12, 0.80]) * go_
        play(him, t, at, yaw, 2.0, L=None, R=None, grip={"L": (A(reach), (0, 0, 1))}, head=((0.0, (0.45, 0.50, 0.05)), (0.7, (0.45, 0.50, 0.05)), (1.35, (0.25, -0.02, 0)), (2.8, (0.45, 0.0, 0))), gaze=((0.5, (0.2, 0.8)), (1.0, (0, 0))), face=dict(awe=((0.6, 0.2), (1.2, 0))), lean=((1.7, (0, 0)), (3.0, (0.12, 0))), f=2.2)
        cam.location = p0 + V((0, 0.14 * t, 0))
    return frame


def shot_flash():
    """He leans in again, and this time we see what he sees: one burst of light."""
    hall()
    him, tool = anatoli(), spanner()
    b = through(him)
    P, F, n = [], [], 0
    R = np.random.default_rng(8)
    rays = []
    for i in range(26):
        a = math.tau * i / 26 + R.uniform(-0.05, 0.05)
        L = R.uniform(0.55, 1.0) if i % 2 else R.uniform(1.0, 1.7)
        d = A([math.cos(a), 0, math.sin(a)])
        rays.append(capsule(d * 0.15, d * L, 0.045, 0.004, 10, 3))
    star = mesh("star", *merge([egg((0, 0, 0), (0.21, 0.08, 0.21))] + rays), glow((1.0, 0.70, 0.22), 9))
    core = mesh("core", *egg((0, -0.05, 0), (0.15, 0.07, 0.15)), glow((1.0, 0.95, 0.80), 16))
    li = lamp("POINT", (-0.75, -0.7, ZB), 0, (1.0, 0.78, 0.40), 0.15)
    cam = camera((-1.9, -3.4, 1.60), (0.0, 0, 1.22), 58, 2.4, (0.0, -0.1, 1.4))
    p0 = cam.location.copy()
    T = 2.9
    d = (A(p0) - A([-0.24, -0.10, ZB]))
    d = d / np.linalg.norm(d)

    def frame(t):
        leaning(him, t, 0.0, 1.7, dict(focus=((0, 0.6), (T, 0.6), (T + 0.15, 0)), awe=((T, 0), (T + 0.2, 1.0)), fear=((T, 0), (T + 0.4, 0.25))), tool, still=0.7)
        for x in b:
            x.on(t > T)
        s = float(keys(t, (T, 0.0), (T + 0.45, 1.0), (T + 1.5, 1.12), (T + 2.6, 0.55)))
        for o in (star, core):
            o.hide_render = s < 0.01
            o.location = V(tuple(A([-0.27, -0.06, ZB]) + d * 0.35))
            o.scale = (max(s, 1e-3) * 0.62,) * 3
            o.rotation_euler = (-0.05, 0.25 * (t - T), math.atan2(d[0], -d[1]))
        li.data.energy = 55 * s
        cam.location = p0 + V((0.03 * t, 0.12 * t, 0))
    return frame


def shot_fix():
    """No pain. He tightens the last bolt as if nothing had happened."""
    hall()
    him, tool = anatoli(), spanner()
    cam = camera((-0.75, -4.6, 1.70), (0.05, 0, 1.20), 58, 2.2, (0.2, -0.3, 1.45))
    p0 = cam.location.copy()
    yaw = -1.10
    at = A([0.14, -0.34, 0])

    def frame(t):
        w = 0.055 * math.sin(math.tau * 1.0 * t)
        g = rz(-yaw) @ (A([-0.30, -0.24 + 0.6 * w, 1.24]) - at)
        play(him, t, at, yaw, 1.0, L=((0.0, (0.24, -0.20, 0.85)), (0.8, (0.24, -0.20, 0.85)), (1.5, (0.19, -0.13, 1.40)), (2.6, (0.19, -0.13, 1.40)), (3.2, (0.24, -0.20, 0.9))), grip={"R": (g, rz(-yaw) @ A([0.75, -0.35, 0.55]))}, poles={"L": (0.9, -0.1, -0.5)}, head=((0.0, (-0.1, -0.12, 0)), (1.0, (0.05, 0.0, 0.10)), (2.2, (0.22, 0.02, 0.12)), (3.2, (0.0, -0.1, 0.0))), gaze=((0.6, (0, -0.6)), (1.1, (0.2, 0.1)), (2.6, (0.3, 0.1)), (3.0, (0, -0.4))), face=dict(spent=0.25, awe=0.10), lean=(0.14, 0))
        hold(tool, world_of(him, yaw, g), (-0.75, 0.35 + 4 * w, -0.55))
        cam.location = p0 + V((0, 0.10 * t, 0))
        nearer(cam, t, 2.65, (-1.35, -2.6, 1.62), (0.22, -0.30, 1.24), 52)
    return frame


def shot_log():
    """He writes a line in the duty log."""
    room((0.30, 0.36, 0.26), (0.16, 0.10, 0.06))
    desk(0.86).data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
    him = anatoli()
    book((-0.02, -0.62, 0.915), 0.0)
    pen = mesh("pen", *capsule((0, 0, -0.03), (0, 0, 0.15), 0.006, 0.012), clay("pen", (0.70, 0.08, 0.03), 0.35, 0.1))
    ink = clay("ink", (0.06, 0.08, 0.20), 0.7, 0.1)
    line = [mesh("word", *capsule((0.075 + 0.030 * i, -0.608, 0.957), (0.092 + 0.030 * i, -0.602 - 0.008 * (i % 2), 0.957), 0.0065, 0.0065, 8, 3), ink) for i in range(5)]
    cam = camera((0.45, -3.1, 2.15), (0.02, -0.25, 1.17), 50, 2.6, (0.0, -0.4, 1.25))
    p0 = cam.location.copy()
    at = A([0.05, 0.02, 0])

    def frame(t):
        x = 0.070 + 0.150 * min(1, max(0, (t - 0.2) / 2.2))
        tip = A([x + 0.004 * math.sin(26 * t), -0.602 + 0.007 * math.sin(19 * t), 0.955])
        d = A([-0.25, 0.18, 1.0])
        d /= np.linalg.norm(d)
        c = (tip + d * 0.085 - at) / him.size
        play(him, t, at, 0.0, 1.0, L=(0.26, -0.52, 0.98), grip={"R": (c + (0, 0, 0.0), d)}, poles={"R": (-0.9, 0.1, -0.2), "L": (0.9, 0.1, -0.3)}, lean=(0.24, 0), head=(0.0, -0.18, 0.04), gaze=(0.0, -0.8), face=dict(spent=0.2, focus=0.3), still=0.35)
        hold(pen, tip + d * 0.03, d)
        for i, o in enumerate(line):
            o.hide_render = x < 0.085 + 0.030 * i
        cam.location = p0 + V((0, 0.08 * t, -0.02 * t))
    return frame


def swelling(p, k=1.0):
    """The left cheek, pushed out. Returns set(q)."""
    m = clay("clayskin", (0.70, 0.27, 0.19))
    o = stuck(p, "swell", *egg((0, 0, 0), (0.050, 0.038, 0.052)), m)
    base = A([v.co[:] for v in o.data.vertices])
    c = A([-0.060, surf(-0.060, -0.040) - 0.014, -0.040]) * SIZE

    def put(q):
        p.__dict__.setdefault("eb", {})[o.name] = base * (0.35 + 0.65 * q * k) + c * (0.86 + 0.14 * q)
        o["base"] = 1
    return put


def shot_night():
    """Night. The left side of his face swells."""
    room((0.055, 0.075, 0.16), (0.05, 0.04, 0.05), 1.0, 0.26, (0.45, 0.60, 1.0))
    him = Puppet(5, "lab", "fair", "part", (0.060, 0.030, 0.014), (0.16, 0.24, 0.36), (0.50, 0.48, 0.42), GREY)
    sw = swelling(him)
    box((0.72, 0.62, 0.42), (0.5, 0.45, 0.84), clay("table", (0.22, 0.09, 0.03), 0.6, 0.3), 0.03)
    tube([(0.72, 0.60, 0.84), (0.72, 0.60, 1.10)], 0.025, clay("stem", (0.45, 0.25, 0.07), 0.4, 0.1))
    mesh("shade", *merge([capsule((0.72, 0.60, 1.14), (0.72, 0.60, 1.30), 0.15, 0.10, 24, 3)]), glow((1.0, 0.45, 0.12), 1.1))
    box((-0.75, 0.93, 1.85), (0.80, 0.05, 1.05), glow((0.05, 0.12, 0.30), 1.3), 0.02)
    for a in (0, 1):
        box((-0.75, 0.89, 1.85), (0.86, 0.06, 0.06) if a else (0.06, 0.06, 1.1), clay("sash", (0.30, 0.30, 0.34), 0.6, 0.2), 0.012)
    mesh("moon", *egg((-0.92, 0.88, 2.08), (0.10, 0.02, 0.10)), glow((1.0, 0.92, 0.70), 2.6))
    lamp("AREA", (1.1, -1.5, 1.8), 34, (1.0, 0.66, 0.34), 0.7, (0, 0, 1.4))
    lamp("AREA", (-1.6, -2.0, 2.4), 22, (0.45, 0.62, 1.0), 1.0, (0, 0, 1.4))
    cam = camera((0.32, -2.5, 1.60), (0.03, 0, 1.31), 52, 2.2, (0.0, -0.2, 1.45))
    p0 = cam.location.copy()

    def frame(t):
        sw(float(keys(t, (0.3, 0.05), (2.4, 1.0))))
        play(him, t, (0, 0, 0), 0.05, 1.0, L=((0.7, IDLE["L"]), (1.7, (0.24, -0.23, 1.23))), poles={"L": (0.9, -0.2, -0.6)}, head=((0.0, (0.10, -0.08, 0.0)), (1.2, (-0.12, 0.0, -0.06)), (3, (-0.16, 0.02, -0.08))), gaze=((0.8, (0, -0.2)), (1.4, (-0.5, -0.2)), (2.4, (0.0, 0.0))), face=dict(plead=((0.6, 0.2), (1.6, 0.8)), awe=((0.8, 0), (1.5, 0.30))))
        cam.location = p0 + V((0, 0.13 * t, 0))
    return frame


def bust(turn_bg=(0.030, 0.045, 0.075)):
    """A plain dark studio for the diagrams."""
    world((0.45, 0.60, 0.85), 0.22)
    back = clay("back", turn_bg, 0.9, 0.25, far=True)
    box((0, 1.9, 2.0), (12, 0.1, 9), back)
    box((0, 0, -0.05), (12, 9, 0.1), back)
    lamp("AREA", (-1.8, -2.6, 3.4), 170, (1.0, 0.86, 0.66), 1.4, (0, 0, 1.3))
    lamp("AREA", (2.2, -1.6, 2.2), 75, (0.45, 0.68, 1.0), 1.2, (0, 0, 1.3))
    lamp("AREA", (0.6, 1.3, 2.9), 90, (0.65, 0.82, 1.0), 1.0, (0, -1.0, 1.2))


def shot_wounds():
    """The head turns: one mark at the back, one by the left side of the nose."""
    bust()
    him, doc = anatoli(), None  # noqa: F841
    gl = glow((1.0, 0.30, 0.02), 4)
    back = stuck(him, "mark1", *egg((0, -RF - 0.0165, 0.004), (0.0125, 0.010, 0.0125)), gl)
    y = float(surf(-0.021, -0.022, 0.006))
    nose = stuck(him, "mark2", *egg((-0.0215, y, -0.022), (0.0085, 0.009, 0.0085)), gl)
    ring = [mesh("ring", *merge([capsule((math.cos(a), 0, math.sin(a)), (math.cos(b), 0, math.sin(b)), 0.085, 0.085, 8, 2) for a, b in zip(np.linspace(0, math.tau, 25), np.linspace(0, math.tau, 25)[1:])]), glow((1.0, 0.45, 0.04), 3)) for _ in range(2)]
    cam = camera((0.0, -2.35, 1.52), (0.0, 0, 1.33), 54, 2.8, (0, -0.2, 1.45))
    p0 = cam.location.copy()

    def frame(t):
        yaw = float(keys(t, (0.9, math.pi - 0.35), (2.9, 2 * math.pi - 0.42)))
        play(him, t, (0, 0, 0), yaw, 1.0, face=dict(spent=0.3), gaze=(0, 0), still=0.4)
        for o, r, (a, b) in ((back, ring[0], (0.2, 1.3)), (nose, ring[1], (2.6, 9))):
            c = np.mean([v.co[:] for v in o.data.vertices], 0)
            q = float(keys(t, (a, 0), (a + 0.35, 1), (b, 1), (b + 0.3, 0)))
            r.location, r.scale = V(tuple(c + A([0, -0.05, 0]))), (max(1e-3, q * (0.062 + 0.006 * math.sin(6 * t))),) * 3
            r.hide_render = q < 0.02
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def shot_dose():
    """One bead is enough to kill. Then hundreds."""
    bust((0.045, 0.040, 0.060))
    red, hot = clay("bead1", (0.93, 0.42, 0.02), 0.35, 0.15), clay("beads", (0.62, 0.035, 0.020), 0.35, 0.15)
    box((0, -0.55, 0.92), (0.44, 0.34, 0.16), clay("block", (0.42, 0.44, 0.48), 0.5, 0.25), 0.03)
    box((0, -0.55, 0.42), (0.26, 0.22, 0.84), clay("post", (0.10, 0.11, 0.13), 0.6, 0.3), 0.03)
    box((0, 0.55, 0.50), (2.05, 0.30, 0.10), clay("shelf", (0.10, 0.11, 0.13), 0.6, 0.3), 0.03)
    one = mesh("one", *egg((0, 0, 0), (0.095,) * 3), red)
    R = np.random.default_rng(3)
    o, f = egg((0, 0, 0), (1, 1, 1))
    spots = [(-0.90 + 0.10 * i + (0.05 if j % 2 else 0), 0.55 + R.uniform(-0.05, 0.05), 0.62 + 0.0945 * j) for j in range(22) for i in range(19)]
    n = len(spots)
    many = mesh("many", np.vstack([o * 0.001 + A(s) for s in spots]), [tuple(q + i * len(o) for q in g) for i in range(n) for g in f], hot)
    when = A([1.75 + 1.9 * (s[2] - 0.62) / 2.0 + R.uniform(0, 0.35) for s in spots])
    cam = camera((0.0, -4.4, 1.55), (0.0, 0, 1.38), 52, 2.4, (0, -0.4, 1.2))
    p0 = cam.location.copy()

    def frame(t):
        a = float(keys(t, (0.1, 0), (0.5, 1.0)))
        one.location, one.scale = (0, -0.55, 1.09 + 0.25 * (1 - float(keys(t, (0.1, 0), (0.6, 1))))), (max(a, 1e-3),) * 3
        r = 0.050 * np.array([max(0.02, float(spring_(t - w))) for w in when])
        co(many, (o[None] * r[:, None, None] + A(spots)[:, None]).reshape(-1, 3))
        many.hide_render = t < 1.7
        cam.location = p0 + V((0, -0.12 * t, 0.03 * t))
    return frame


def spring_(u):
    return 0.0 if u <= 0 else 1 - math.exp(-9 * u) * math.cos(16 * u)


def ward():
    room((0.36, 0.46, 0.42), (0.17, 0.16, 0.14), 1.3)
    sheet, iron = clay("sheet", (0.66, 0.66, 0.62), 0.85, 0.35), clay("bedi", (0.60, 0.62, 0.62), 0.4, 0.2)
    box((0, 0.10, 0.50), (1.02, 1.9, 0.22), sheet, 0.06)
    box((0, 0.10, 0.36), (1.06, 1.94, 0.09), iron, 0.03)
    for x in (-0.47, 0.47):
        for y in (-0.80, 0.98):
            tube([(x, y, 0), (x, y, 0.36)], 0.036, iron)
    for x in (-0.55, 0.55):
        tube([(x, 1.06, 0), (x, 1.06, 1.28)], 0.032, iron)
    for z in (0.75, 1.02, 1.28):
        tube([(-0.55, 1.06, z), (0.55, 1.06, z)], 0.026, iron)
    mesh("pillow", *lump_(egg((0, 0.80, 1.02), (0.44, 0.14, 0.30))), clay("pillow", (0.74, 0.73, 0.68), 0.9, 0.35))
    VV, F, a, b = [], [], 25, 21
    for i in range(a):
        for j in range(b):
            u, w = -1 + 2 * i / (a - 1), j / (b - 1)
            y = 0.42 - 1.42 * w
            legs = 0.17 * math.exp(-((abs(u) - 0.33) / 0.24) ** 2) * (1 - 0.35 * w) + 0.05
            VV.append((u * 0.60, y, 0.62 + legs * (1 - abs(u) ** 6) - 0.30 * max(0, abs(u) - 0.86) / 0.14 + 0.010 * math.sin(9 * u + 5 * w)))
    F = [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]
    mesh("blanket", VV, F, clay("blanket", (0.10, 0.20, 0.34), 0.9, 0.45)).modifiers.new("s", "SOLIDIFY").thickness = 0.03
    box((0.98, 0.95, 1.95), (0.72, 0.04, 1.0), glow((0.62, 0.80, 1.0), 0.8), 0.02).location.y = 1.26
    sash = clay("sash", (0.50, 0.50, 0.46), 0.6, 0.2)
    for q, z in ((0.80, 0.07), (0.07, 1.08)):
        box((0.98, 1.22, 1.95), (q, 0.06, z), sash, 0.012)
    for sx in (-0.38, 0.38):
        box((0.98 + sx, 1.22, 1.95), (0.07, 0.06, 1.08), sash, 0.012)
    for sz in (-0.52, 0.52):
        box((0.98, 1.22, 1.95 + sz), (0.83, 0.06, 0.07), sash, 0.012)


def lump_(m):
    from kit import lump
    return lump(m[0], 0.02, 5), m[1]


def patient():
    return Puppet(5, "lab", "fair", "part", (0.060, 0.030, 0.014), (0.36, 0.44, 0.52), (0.60, 0.58, 0.52), GREY)


def shot_ward():
    """The doctors have no hope, and nor has he."""
    ward()
    him, d = patient(), [doctor(0), doctor(1)]
    sw = swelling(him, 0.75)
    cam = camera((0.22, -4.5, 1.95), (0.0, 0.2, 1.00), 52, 2.0, (0, 0.3, 1.35))
    p0 = cam.location.copy()

    def frame(t):
        sw(1.0)
        play(him, t, (0, 0.42, -0.10), 0.0, 1.0, L=(0.20, -0.36, 0.86), R=(-0.20, -0.36, 0.86), lean=(-0.16, 0), head=((0.0, (0.05, 0.02, 0.0)), (1.4, (0.10, -0.22, 0.05))), gaze=((0.8, (0, 0)), (1.3, (0, -0.7))), face=dict(plead=0.6, spent=0.5), poles={"L": (0.9, 0.1, -0.4), "R": (-0.9, 0.1, -0.4)})
        play(d[0], t, (-0.80, 0.25, 0), 0.85, 3.0, L=(0.05, -0.27, 0.98), R=(-0.06, -0.28, 0.95), head=((0.2, (0.0, -0.10, 0)), (0.8, (0.25, -0.16, 0)), (1.4, (-0.22, -0.16, 0)), (2.0, (0.20, -0.16, 0)), (2.7, (0.0, -0.26, 0))), face=dict(plead=0.4, frown=0.5))
        play(d[1], t, (0.80, 0.25, 0), -0.85, 5.0, L=(0.06, -0.27, 1.02), R=((0.8, (-0.05, -0.28, 1.0)), (1.6, (0.0, -0.24, 1.22))), head=(0.0, -0.20, 0.06), face=dict(plead=0.8, spent=0.3))
        cam.location = p0 + V((0, 0.13 * t, -0.02 * t))
    return frame


def shot_wakes():
    """But he doesn't die. He opens his eyes and looks at us."""
    ward()
    him = patient()
    sw = swelling(him, 0.45)
    cam = camera((0.18, -2.6, 1.72), (0.0, 0.3, 1.04), 50, 2.4, (0, 0.3, 1.35))
    p0 = cam.location.copy()

    def frame(t):
        sw(0.6)
        play(him, t, (0, 0.42, -0.10), 0.0, 2.2, L=((0.9, (0.20, -0.36, 0.86)), (1.6, (0.34, -0.34, 1.05))), R=((0.9, (-0.20, -0.36, 0.86)), (1.6, (-0.34, -0.34, 1.05))), lean=((0.2, (-0.20, 0)), (0.9, (-0.05, 0))), head=((0.1, (0.18, -0.30, 0.08)), (0.8, (0.0, 0.02, 0.0)), (1.5, (0.0, 0.05, 0.10))), gaze=((0.3, (0, -0.6)), (0.7, (0, 0.1))), face=dict(shut=((0.05, 0.95), (0.55, 0.0)), awe=((0.4, 0), (0.9, 0.6)), smile=((1.1, 0), (1.7, 0.5))), poles={"L": (0.9, 0.1, -0.4), "R": (-0.9, 0.1, -0.4)})
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def figure():
    """The same standing figure for both halves of the comparison."""
    bust()
    p = Puppet(5, "lab", "fair", "part", (0.060, 0.030, 0.014), (0.36, 0.44, 0.52), (0.60, 0.58, 0.52), GREY)
    cam = camera((-0.55, -5.4, 1.35), (0.0, 0, 0.80), 72, 2.4, (0, -0.1, 1.2))
    return p, cam


def shot_body():
    """A big dose to the whole body: rays everywhere."""
    p, cam = figure()
    p0 = cam.location.copy()
    R = np.random.default_rng(6)
    m = glow((1.0, 0.36, 0.03), 3)
    ray = [(mesh("ray", *capsule((0, 0, 0), (0.52, 0, 0), 0.013, 0.013, 10, 3), m), z, y, w) for z, y, w in [(0.12 + 1.58 * i / 21, R.uniform(-0.30, 0.10), R.uniform(0, 0.9)) for i in range(22)]]
    li = [lamp("AREA", (s * 1.5, -0.9, 1.0), 0, (1.0, 0.26, 0.05), 1.2, (0, 0, 0.9)) for s in (-1, 1)]

    def frame(t):
        q = float(keys(t, (0.6, 0), (2.4, 1)))
        play(p, t, (0, 0, 0), -0.75, 1.0, L=((0.6, (0.26, -0.10, 0.76)), (2.2, (0.30, -0.16, 0.86))), R=((0.6, (-0.26, -0.10, 0.76)), (2.2, (-0.30, -0.16, 0.86))), head=((0.7, (0.1, 0.0, 0)), (2.4, (0.0, -0.18, 0.06))), face=dict(plead=((0.8, 0), (2.0, 0.7)), spent=((1.4, 0), (2.6, 0.5))), lean=((1.0, (0, 0)), (2.8, (0.08, 0))))
        for o, z, y, w in ray:
            u = ((t * 1.05 + w) % 1.0)
            o.location, o.hide_render = (1.45 - 2.9 * u - 0.26, y, z), t < 0.15
        for x in li:
            x.data.energy = 85 * q
        cam.location = p0 + V((0, 0.08 * t, 0))
    return frame


def shot_marrow():
    """Inside a bone: the marrow's cells vanish, and germs come in."""
    bust((0.055, 0.030, 0.035))
    bone = clay("bone", (0.74, 0.66, 0.50), 0.6, 0.35)
    z0 = 1.42
    n = 44  # a shaft cut open at the front
    a = np.linspace(math.radians(-42), math.radians(222), n)  # angle from the top; the open side is the front (-y)
    VV, F = [], []
    for r in (0.40, 0.29):
        for x in (-0.60, 0.60):
            VV += [(x, r * math.sin(q), z0 + r * math.cos(q)) for q in a]
    F += [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1) for i in range(n - 1)]
    F += [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]
    mesh("shaft", VV, F, bone)
    for s in (-1, 1):  # the knobs at both ends
        mesh("knob", *lump_(merge([egg((s * 0.74, 0.02, z0 + z), (0.25, 0.34, 0.27)) for z in (-0.20, 0.20)])), bone)
    R = np.random.default_rng(12)
    o, f = egg((0, 0, 0), (1, 1, 1))
    spots = []
    for _ in range(4000):
        c = A([R.uniform(-0.50, 0.50), R.uniform(-0.12, 0.20), R.uniform(-0.23, 0.23)])
        if math.hypot(c[1], c[2]) < 0.24 and all(np.linalg.norm(c - q) > 0.075 for q in spots):
            spots.append(c)
    N = len(spots)
    P = A(spots) + (0, 0, z0)
    cells = mesh("cells", np.vstack([o * 0.06 + q for q in P]), [tuple(q + i * len(o) for q in g) for i in range(N) for g in f], clay("cell", (0.72, 0.035, 0.030), 0.4, 0.2))
    die = R.uniform(0.9, 3.1, N)
    size = R.uniform(0.050, 0.066, N)
    green = clay("germ", (0.20, 0.46, 0.03), 0.5, 0.3)
    dark = clay("bead", (0.004, 0.004, 0.005), 0.08, 0.0)
    germs = []
    for i in range(7):
        sp = [capsule(d * 0.09, d * 0.145, 0.016, 0.022, 8, 3) for d in [A([math.cos(q) * math.cos(e), math.sin(e), math.sin(q) * math.cos(e)]) for q in np.arange(9) * math.tau / 9 for e in ((-1) ** int(q * 3) * 0.35,)]]
        e = bpy.data.objects.new("germ", None)
        S.collection.objects.link(e)
        for m in (mesh("germ", *merge([egg((0, 0, 0), (0.10, 0.09, 0.10))] + sp), green), mesh("gaze", *merge([egg((s * 0.036, -0.086, 0.022), (0.014, 0.010, 0.019)) for s in (-1, 1)]), dark)):
            m.parent = e
        s = -1 if i % 2 else 1
        germs.append((e, A([s * R.uniform(0.9, 1.2), -0.62, z0 + (0.95 if i % 3 else -0.75) + 0.1 * i]), A([(-0.42 + 0.14 * i), -0.36, z0 + R.uniform(-0.12, 0.14)]), 2.0 + 0.16 * i))
    cam = camera((0.0, -4.2, 1.50), (0, 0, 1.08), 52, 2.4, (0, -0.2, 1.42))
    p0 = cam.location.copy()

    def frame(t):
        k = 1 - A([float(keys(t, (d, 0), (d + 0.45, 1))) for d in die]) * 0.98
        w = A([[0.012 * wob(t, i), 0.0, 0.012 * wob(t, i + 9)] for i in range(N)])
        co(cells, (o[None] * (size * k)[:, None, None] + (P + w)[:, None]).reshape(-1, 3))
        for i, (e, a_, b_, w_) in enumerate(germs):
            q = keys(t, (w_, tuple(a_)), (w_ + 1.3, tuple(b_)))
            e.location = V(tuple(q + 0.018 * A([wob(t, i, 1.6), 0, wob(t, i + 3, 1.6)])))
            e.rotation_euler = (0, 0.35 * wob(t, i + 5, 1.2), 0)
        cam.location = p0 + V((0, 0.12 * t, 0))
    return frame


def shot_thin():
    """Close: how thin the beam is against a head. The tag is added in the edit."""
    bust()
    him = anatoli()
    y = -0.012
    z = 1.447 - 0.012
    b = [Beam((3, 0.012, z), (0.10, 0.012, z), 0.0065), Beam((-0.10, y, z - 0.015), (-3, y - 0.02, z - 0.030), 0.0065)]
    pr = [mesh("proton", *egg((0, 0, 0), (0.016, 0.011, 0.011)), glow((1.0, 0.86, 0.55), 12)) for _ in range(10)]
    lamp("POINT", (-0.45, -0.25, 1.45), 4, (1.0, 0.70, 0.25), 0.05)
    cam = camera((-0.55, -2.0, 1.52), (0.0, 0, 1.335), 50, 2.8, (0, -0.1, 1.45))
    p0 = cam.location.copy()

    def frame(t):
        play(him, t, (0, 0.012, 0), LEFT, 1.0, head=(0, 0.0, 0), face=dict(awe=0.2), still=0.25)
        for i, o in enumerate(pr):
            x = 1.4 - ((t * 1.1 + i * 0.28) % 2.8)
            o.location, o.hide_render = (x, 0.012 if x > 0 else y - 0.008, z if x > 0 else z - 0.016), abs(x) < 0.17
        cam.location = p0 + V((0, 0.07 * t, 0))
    return frame


def shot_line():
    """The same figure as before with one thin line through the head; the rest untouched."""
    p, cam = figure()
    p0 = cam.location.copy()
    z = 1.447 - 0.014
    b = [Beam((3, 0.10, z), (0.12, 0.05, z), 0.008), Beam((-0.10, -0.06, z - 0.014), (-3, -0.16, z - 0.026), 0.008)]

    def frame(t):
        for x in b:
            x.on(t > 0.25)
        play(p, t, (0, 0, 0), -1.35, 1.0, L=((1.0, (0.26, -0.10, 0.76)), (1.9, (0.30, -0.36, 1.02))), R=((1.0, (-0.26, -0.10, 0.76)), (1.9, (-0.26, -0.36, 1.02))), head=((0.9, (0.0, 0.0, 0)), (1.7, (0.0, -0.10, 0))), gaze=((0.9, (0, 0)), (1.4, (0, -0.8))), face=dict(awe=((0.3, 0.1), (1.0, 0.5)), smile=((1.6, 0), (2.4, 0.4))), still=0.3)
        cam.location = p0 + V((0, 0.10 * t, 0))
    return frame


def shot_cost():
    """The price: no hearing on the left, and half a face that no longer moves."""
    room((0.34, 0.22, 0.13), (0.15, 0.09, 0.05), 1.0)
    him = half(anatoli())
    cam = camera((0.30, -2.75, 1.60), (0.04, 0, 1.30), 62, 2.4, (0, -0.2, 1.45))
    p0 = cam.location.copy()

    def frame(t):
        play(him, t, (0, 0, 0), 0.0, 1.0, L=((0.4, IDLE["L"]), (1.2, (0.29, -0.09, 1.38)), (2.7, (0.29, -0.09, 1.38)), (3.4, (0.22, -0.26, 1.22)), (4.6, (0.22, -0.26, 1.22)), (5.3, IDLE["L"])), poles={"L": (0.9, 0.0, -0.5)}, head=((0.3, (0.0, 0, 0)), (1.2, (-0.28, 0.0, 0.12)), (2.5, (-0.28, 0.0, 0.12)), (3.3, (0.0, 0.0, 0.0))), gaze=((0.8, (0, 0)), (1.2, (-0.6, 0)), (2.6, (-0.6, 0)), (3.0, (0, 0))), face=dict(plead=((0.5, 0), (1.2, 0.5), (2.8, 0.2), (3.4, 0)), smile=((3.2, 0), (4.0, 0.9)), awe=((3.2, 0), (4.0, 0.5))))
        cam.location = p0 + V((0, 0.08 * t, 0))
        nearer(cam, t, 3.6, (-0.10, -1.95, 1.50), (0.0, 0.0, 1.33), 54)
    return frame


def shot_back():
    """He comes back through the same door."""
    hinge, _ = doorway(False)
    him = half(anatoli())
    lamp("POINT", (0, 0.45, 2.45), 5, (1.0, 0.12, 0.04), 0.1)
    case = box((0, 0, 0), (0.12, 0.40, 0.28), clay("case", (0.26, 0.10, 0.03), 0.5, 0.3), 0.03)
    hinge.rotation_euler = (0, 0, 1.45)
    cam = camera((0.45, -5.2, 1.90), (0.02, 0.6, 1.35), 50, 2.4, (0, 0.2, 1.5))
    p0 = cam.location.copy()
    go = Trek((0.0, 0.62, 0), 0.0, 1.15, 1.9, 1.0, 0.12, 0.05)

    def frame(t):
        at, yaw, feet, toe, arms = go.at(t)
        play(him, t, at, yaw, 1.5, feet=feet, toe=toe, arms=arms * 0.5, R=(-0.25, -0.05, 0.76), head=((0.8, (0.0, 0.0, 0)), (1.4, (0.30, 0.02, 0.0)), (2.0, (0.30, 0.02, 0.0)), (2.5, (0.0, 0.02, 0.05))), gaze=((0.6, (0, 0)), (1.0, (0.6, 0.1)), (2.0, (0.6, 0.1)), (2.3, (0, 0))), face=dict(smile=((1.2, 0.2), (2.4, 0.9)), awe=((1.8, 0), (2.4, 0.3))))
        w = world_of(him, yaw, (-0.27, -0.05 - 0.08 * arms, 0.52))
        case.location, case.rotation_euler = V(tuple(w)), (0, 0, yaw)
        cam.location = p0 + V((0, 0.12 * t, 0))
    return frame


def shot_decades():
    """Grey now, and still planning experiments at the machine."""
    hall(gap=0.62)
    him, her = half(anatoli(True)), Puppet(47, "now", "tan", "bun", (0.05, 0.028, 0.015), (0.55, 0.30, 0.04), (0.62, 0.60, 0.54), (0.05, 0.09, 0.20), size=0.95)
    plan, ink = clay("plan", (0.70, 0.74, 0.78), 0.8, 0.15), clay("ink", (0.05, 0.16, 0.42), 0.7, 0.1)
    e = bpy.data.objects.new("plan", None)
    S.collection.objects.link(e)
    part = [box((0, 0, 0), (0.62, 0.02, 0.40), plan, 0.01)]
    r = 0.13
    part.append(tube([(r * math.cos(a), -0.018, r * math.sin(a)) for a in np.linspace(0, math.tau, 29)], 0.010, ink, 8))
    part.append(tube([(-0.27, -0.018, r), (0.27, -0.018, r)], 0.008, ink, 8))
    for o in part:
        o.parent = e
    cam = camera((0.10, -4.9, 1.75), (0.0, 0, 1.19), 57, 2.2, (0, -0.8, 1.45))
    p0 = cam.location.copy()

    def frame(t):
        play(him, t, (-0.42, -0.72, 0), 0.50, 1.0, L=(0.20, -0.38, 1.08), R=((0.6, (-0.10, -0.40, 1.06)), (1.3, (0.03, -0.42, 1.20)), (2.0, (0.10, -0.42, 1.16)), (2.6, (0.03, -0.42, 1.12)), (3.2, (-0.12, -0.36, 1.02))), head=((0.0, (0.1, -0.20, 0)), (2.4, (0.1, -0.20, 0)), (3.1, (0.35, 0.02, 0.05))), gaze=((0, (0.1, -0.7)), (2.3, (0.1, -0.7)), (2.8, (0.5, 0.0))), face=dict(say=((0.3, 0.2), (0.6, 0.8), (0.9, 0.2), (1.3, 0.7), (1.7, 0.2), (2.1, 0.7), (2.6, 0)), smile=((2.6, 0.2), (3.3, 0.9))))
        play(her, t, (0.50, -0.70, 0), -0.55, 4.0, R=(-0.16, -0.34, 1.12), L=((1.6, IDLE["L"]), (2.3, (0.10, -0.26, 1.18))), head=((0.0, (-0.1, -0.22, 0)), (1.9, (-0.1, -0.22, 0)), (2.5, (-0.30, 0.02, 0.08))), gaze=((0, (-0.2, -0.7)), (2.1, (-0.4, 0.0))), face=dict(awe=((0.8, 0.1), (1.6, 0.5)), smile=((1.8, 0.2), (2.6, 0.8))))
        e.location, e.rotation_euler = (0.05, -1.07, 1.12 + 0.006 * wob(t, 3)), (-0.45, 0.02 * wob(t, 5), 0)
        cam.location = p0 + V((0, 0.10 * t, 0))
        nearer(cam, t, 2.75, (0.35, -3.6, 1.62), (-0.10, -0.75, 1.27), 54)
    return frame


def shot_again():
    """The empty place at the machine, waiting."""
    led = hall()
    lamp("POINT", (-0.44, -0.5, 1.05), 2.0, (1.0, 0.1, 0.04), 0.06)
    b = Beam((5, 0.0, ZB), (-5, 0.0, ZB))
    w = lamp("POINT", (0.0, -0.25, ZB + 0.1), 6, (1.0, 0.70, 0.25), 0.05)
    cam = camera((0.0, -5.7, 1.70), (0.0, 0, 1.12), 50, 2.0, (0, 0, 1.36))
    p0 = cam.location.copy()

    def frame(t):
        led.scale = (1 + 0.15 * math.sin(6 * t),) * 3
        w.data.energy = 6 * (1 + 0.10 * math.sin(23 * t))
        cam.location = p0 + V((0.0, 0.62 * t, -0.02 * t))
        b.on(True)
    return frame


def shot_cover():
    """The still for the covers: his head in the gap, the beam a hand's breadth away, not yet through it."""
    hall()
    him, tool = anatoli(), spanner()
    Beam((5, 0.0, ZB), (0.40, 0.0, ZB), 0.011)
    lamp("POINT", (0.55, -0.35, ZB + 0.1), 9, (1.0, 0.60, 0.20), 0.05)
    wide = args.size[0] > args.size[1]
    if wide:
        camera((-0.95, -3.3, 1.52), (-0.42, 0, 1.36), 40, 2.6, (0.0, -0.1, 1.4))
    else:
        camera((-1.15, -3.5, 1.62), (0.0, 0, 1.30), 48, 2.4, (0.0, -0.1, 1.4))

    def frame(t):
        leaning(him, 11, 0, 1, dict(awe=0.75, fear=0.2), tool, still=0.3)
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
