"""The shots of the Carrión short in clay (kit_src/carrion-clay/SHOTS.md). Each returns frame(t), t in seconds from the start of its own clip.
  blender -b --factory-startup -P scenes.py -- --shot 01a-plea --out /tmp/x_%s.jpg --at 1 3 [--pct 30] [--samples 16]
  blender -b --factory-startup -P scenes.py -- --shot 01a-plea --out /tmp/frames --clip 0 6.1 --pct 100 --samples 24   (a stopped run carries on)
Sets, props, clothes and faces are invented: no likeness of Daniel Carrión, his friends or the doctors. No text on any prop.
The clay kit (kit, puppet, head, motion) comes from the accelerator-head short; the office from plea.py."""
import argparse
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import A, FPS, S, SIZE, Puppet, Trek, blink, box, camera, capsule, clay, egg, keys, lamp, merge, mesh, planted, rot, rz, setup, spring, stance, tube, wob, world  # noqa: E402

IDLE = {"L": (0.25, -0.07, 0.75), "R": (-0.25, -0.07, 0.75)}
SIT = 0.30  # a seated body sits this far below standing (chairs and stools are 0.45 high)
BLACK, GREYH, WHITEH = (0.012, 0.010, 0.009), (0.30, 0.29, 0.28), (0.55, 0.54, 0.52)
COAT, LEGS = (0.035, 0.035, 0.042), (0.035, 0.035, 0.042)
CLIP = {"01a-plea": 6.10, "01b-refused": 1.60, "01c-anyway": 2.65, "02-ward": 4.10, "03-railway": 5.40, "04-warts": 5.60, "05-suspicion": 4.35,
        "06-prep": 5.70, "07-inoculation": 7.40, "08-writing": 2.20, "09-fever": 5.30, "10-notebook": 4.95, "11-caught": 3.10, "12-transfusion": 4.55,
        "13-empty-bed": 3.85, "14-evidence": 5.30, "15a-clerk": 5.45, "15b-crowd": 3.00, "16-today": 5.95, "17-lancet": 5.95}


def k_(v):
    """A constant, or (time, value) keys."""
    return v if isinstance(v, (list, tuple)) and v and isinstance(v[0], tuple) else ((0, v),)


def play(p, t, at, yaw=0.0, sd=1.0, L=None, R=None, head=(0, 0, 0), face=None, gaze=(0, 0), lean=(0, 0), crouch=0.0, twist=0.0, grip=None, poles=None, feet=None, f=1.5, z=0.6, toe=None, arms=0.0, still=1.0, palm=None):
    """One actor (the kit's play()): arms are springs, head and eyes eased, breath and sway never stop.
    lean[0] > 0 bends forward. Hands are in the actor's own frame (x to his left, -y forward, z up, standing height)."""
    k, at = p.size, A(at, float)
    sh = (0.014 * still * wob(t, sd, 0.8), 0.010 * still * wob(t, sd + 5, 0.7), -0.012 + 0.006 * still * wob(t, sd + 2, 0.9) - float(keys(t, *k_(crouch))))
    b, ft = planted(at, yaw, k, sh, feet or stance(at, yaw, k))
    hands = {s: spring(t, *k_(v if v is not None else IDLE[s]), f=f, z=z) + 0.007 * A([wob(t, sd + 7), wob(t, sd + 8), wob(t, sd + 9)]) for s, v in (("L", L), ("R", R))}
    fc = {n: float(keys(t, *k_(v))) for n, v in (face or dict(smile=0.2)).items()}
    hands["L"], hands["R"] = hands["L"] + A([0, 0.16 * arms, 0.03 * abs(arms)]), hands["R"] + A([0, -0.16 * arms, 0.03 * abs(arms)])
    g = {s: (hands[s] if c is None else c, ax) for s, (c, ax) in (grip or {}).items()}
    for s, c in [(s, c) for s, (c, _) in g.items()]:  # the wrist sits behind the fist, towards the shoulder
        d = c - A([0.17 if s == "L" else -0.17, 0, 1.18])
        hands[s] = c - d / np.linalg.norm(d) * 0.075
    p.pose(b, yaw, keys(t, *k_(lean)) + 0.012 * still * A([wob(t, sd + 1, 0.8), wob(t, sd + 3, 0.8)]), hands, poles or {}, ft,
           keys(t, *k_(head)) + 0.018 * still * A([wob(t, sd + 3, 0.6), wob(t, sd + 4, 0.7), wob(t, sd + 6, 0.6)]), fc, blink(t, sd), keys(t, *k_(gaze)), g,
           float(keys(t, *k_(twist))) - 0.08 * arms, swing=(0.02 * wob(t - 0.2, sd), 0.02 * wob(t - 0.2, sd + 1)), toe=toe, palm=palm)
    p.now, p.yaw = b, yaw
    return hands


def world_of(p, q):
    """A point given in the actor's own frame (as hands are), in the world, after his last pose."""
    return p.now + rz(p.yaw) @ (A(q, float) * p.size)


def eyes(p):
    """The point between the eyes in the world (Puppet.eyes is in the puppet's own frame)."""
    return p.now + rz(p.yaw) @ (A(p.eyes, float) * p.size)


def hold(o, c, d):
    """Turn a prop whose length is z along d, and put it at c."""
    o.location, o.rotation_euler = V(tuple(c)), V(tuple(d)).to_track_quat("Z", "Y").to_euler()


def wood(name, col):
    """Calm wood: tool marks along x, shallow dents (the kit's wood shimmers when the camera moves)."""
    return clay(name, col, 0.72, 0.12, grain=0)


def glow(col, k):
    m = bpy.data.materials.new("glow")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


# ---- the cast ----------------------------------------------------------------------------------------------------------------

def carrion():
    """Carrión: young, light-brown skin, black side-parted hair, dark coat, grey waistcoat, white neck cloth."""
    return Puppet(5, "m", "tan", "part", BLACK, COAT, (0.20, 0.20, 0.21), LEGS, size=1.0)


def moustache(p, col):
    """A clay moustache under the nose, fixed to the head like the kit's beard (head units: x left, f forward, u up)."""
    V_, F = merge([egg((s * 0.026, 0.104, -0.050), (0.030, 0.016, 0.012)) for s in (-1, 1)])
    o = mesh("moustache", V_ * SIZE, F, clay("whisker", col, 0.75, 0.15))
    o["V"] = 0
    p.extra.append((o, None))


def doc_a():
    """Doctor A: grey ring of hair and a chin beard."""
    return Puppet(7, "m", "fair", "ring", GREYH, (0.030, 0.026, 0.026), (0.22, 0.18, 0.14), (0.04, 0.04, 0.04), beard=True, size=1.04)


def doc_b():
    """Doctor B: white hair and a moustache."""
    p = Puppet(9, "m", "fair", "part", WHITEH, (0.028, 0.032, 0.042), (0.30, 0.05, 0.04), (0.04, 0.04, 0.04), size=1.02)
    moustache(p, WHITEH)
    return p


def friend(i):
    """Friends 1-3, young students: green, wine and mustard waistcoats. Friend 1 holds the lancet and keeps the notes."""
    skin, hair, vest = [("fair", "crop", (0.10, 0.28, 0.12)), ("tan", "quiff", (0.35, 0.05, 0.08)), ("brown", "curls", (0.55, 0.40, 0.08))][i - 1]
    return Puppet(10 + i, "m", skin, hair, (0.03, 0.02, 0.015), COAT, vest, LEGS, size=(0.98, 1.02, 0.97)[i - 1])


# ---- props -------------------------------------------------------------------------------------------------------------------

def lancet():
    """A small lancet: a bone handle and a short steel blade along +z, the handle's end at the origin."""
    return [mesh("lancet", *merge([capsule((0, 0, 0), (0, 0, 0.075), 0.007, 0.007, 10, 3)]), clay("bone", (0.78, 0.72, 0.58), 0.6, 0.1)),
            mesh("blade", *merge([capsule((0, 0, 0.075), (0, 0, 0.11), 0.0045, 0.001, 10, 3)]), clay("steel", (0.62, 0.66, 0.70), 0.3, 0.05))]


def hold_all(parts, c, d):
    for o in parts:
        hold(o, c, d)


def notebook(c, yaw=0.0, open_=True, col=(0.28, 0.16, 0.08)):
    """A notebook lying at c: cover and cream pages, a few lines of brown ink (illegible marks)."""
    page, cover, ink = clay("page", (0.80, 0.76, 0.64), 0.8, 0.1), clay("cover", col, 0.6, 0.1), clay("ink", (0.18, 0.08, 0.04), 0.7, 0.1)
    c, parts = A(c, float), []
    w = 0.30 if open_ else 0.15
    parts.append(box(c, (w, 0.21, 0.016), cover, 0.006, (0, 0, yaw)))
    if open_:
        for s in (-1, 1):
            parts.append(box(c + rz(yaw) @ A([0.071 * s, 0, 0.012]), (0.135, 0.195, 0.012), page, 0.005, (0, 0, yaw)))
            for i in range(4):
                q = [c + rz(yaw) @ A([0.071 * s + a, 0.06 - 0.035 * i, 0.0195]) for a in (-0.05, 0.05 - 0.02 * (i % 2))]
                parts.append(tube(q, 0.0025, ink, 5))
    return parts


def casebook(c, yaw, picture):
    """A big casebook lying open with a brown-ink drawing on its right page: 'pick' (a pickaxe) or 'warts' (a forearm with red bumps)."""
    c = A(c, float)
    parts = notebook(c, yaw, True, (0.15, 0.10, 0.20))
    for o in parts:
        o.scale = (1.5, 1.5, 1.0)
        o.location = V(tuple(c + (A(o.location) - c) * A([1.5, 1.5, 1.0])))
    ink, red = clay("drawink", (0.20, 0.09, 0.04), 0.7, 0.1), clay("drawred", (0.62, 0.06, 0.05), 0.6, 0.1)
    q = lambda x, y: c + rz(yaw) @ A([x, y, 0.031])  # noqa: E731
    if picture == "pick":
        tube([q(0.07, -0.08), q(0.15, 0.08)], 0.005, ink, 6)
        tube([q(0.10, 0.10), q(0.15, 0.08), q(0.21, 0.03)], 0.005, ink, 6)
    else:
        tube([q(0.06, -0.06), q(0.20, 0.06)], 0.010, ink, 6)
        for a, b in ((0.10, -0.02), (0.13, 0.01), (0.16, 0.03), (0.12, -0.04)):
            mesh("redbump", *egg(q(a, b) + A([0, 0, 0.004]), (0.012, 0.012, 0.006)), red)
    return parts


def bare_arm(p, side, m, bumps=None):
    """A rolled-up sleeve: a skin forearm over the coat from the elbow to the wrist, and a cuff of shirt at the elbow.
    Call after every pose. bumps: list of (u along the forearm, angle) for red wart bumps."""
    key = "arm" + side
    if key not in p.__dict__:
        p.__dict__[key] = (mesh("forearm", *capsule((0, 0, 0), (0, 0, 0.24), 0.074, 0.068, 16, 6), p.skin),
                           mesh("cuff", *merge([egg((0, 0, 0), (0.088, 0.088, 0.045))]), m),
                           [mesh("bump", *egg((0, 0, 0), (0.016, 0.016, 0.012)), clay("wart", (0.70, 0.05, 0.04), 0.5, 0.05)) for _ in (bumps or [])])
    fa, cuff, bs = p.__dict__[key]
    el, wr = p.joint[side]
    d = wr - el
    hold(fa, el, d / np.linalg.norm(d))
    fa.scale = (1, 1, float(np.linalg.norm(d)) / 0.24 * 1.02)
    hold(cuff, el + d * 0.02, d)
    x = np.cross(d, (0, 0, 1.0))
    x /= np.linalg.norm(x) + 1e-9
    y = np.cross(d / np.linalg.norm(d), x)
    for o, (u, a) in zip(bs, bumps or []):
        o.location = V(tuple(el + d * u + (x * math.cos(a) + y * math.sin(a)) * 0.066))


# ---- sets --------------------------------------------------------------------------------------------------------------------

def office(chairs=True, key=1.0, fill=1.0):
    """A consulting room in the Lima medical school: plaster walls with a dark dado, framed diplomas, a bookshelf,
    a curtained window throwing warm light, a desk with papers and an inkwell."""
    world((0.25, 0.18, 0.12), 0.25)
    plaster, dado = clay("plaster", (0.62, 0.50, 0.34), 0.9, 0.12), clay("dado", (0.10, 0.13, 0.09), 0.8, 0.12)
    box((0, 1, -0.05), (8, 8, 0.1), wood("floor", (0.22, 0.10, 0.045)))
    box((0, 2.45, 1.6), (6, 0.1, 3.2), plaster)  # back wall
    box((0, 0.8, 3.2), (6, 4, 0.1), clay("ceiling", (0.55, 0.45, 0.32), 0.9, 0.10))
    box((0, 2.38, 0.45), (6, 0.06, 0.9), dado)
    box((0, -1.35, 1.6), (6, 0.1, 3.2), plaster)  # front wall, seen behind Carrión from the doctors' side: a door and a chart
    box((0, -1.28, 0.45), (6, 0.06, 0.9), dado)
    door = wood("door", (0.20, 0.10, 0.05))
    box((-0.95, -1.27, 1.05), (0.95, 0.06, 2.1), door, 0.02)
    for z in (0.55, 1.45):
        box((-0.95, -1.235, z), (0.70, 0.02, 0.62), wood("panel", (0.16, 0.08, 0.04)), 0.02)
    mesh("knob", *egg((-0.58, -1.22, 1.0), (0.035, 0.03, 0.035)), clay("brassknob", (0.70, 0.45, 0.12), 0.35, 0.05))
    for s in (-1, 1):  # side walls
        box((s * 2.5, 0.8, 1.6), (0.1, 4, 3.2), plaster)
        box((s * 2.44, 0.8, 0.45), (0.06, 4, 0.9), dado)
    # window in the back wall, left of the desk: warm sky behind the panes, curtains either side
    wx, wz = -1.45, 1.75
    box((wx, 2.395, wz), (1.0, 0.02, 1.4), glow((1.0, 0.78, 0.5), 1.1), 0.002)
    sash = wood("sash", (0.30, 0.20, 0.12))
    for dx in (-0.52, 0, 0.52):
        box((wx + dx, 2.37, wz), (0.06, 0.05, 1.48), sash)
    for dz in (-0.72, 0, 0.72):
        box((wx, 2.37, wz + dz), (1.10, 0.05, 0.06), sash)
    red = clay("curtain", (0.36, 0.06, 0.05), 0.95, 0.15)
    for s in (-1, 1):
        box((wx + s * 0.68, 2.30, wz - 0.1), (0.32, 0.10, 2.3), red, 0.05)
    box((wx, 2.30, wz + 0.88), (1.6, 0.12, 0.26), red, 0.04)
    # diplomas and a chart: parchment in dark frames, ruled marks and a seal only
    dark, parch, ink, seal = wood("frame", (0.07, 0.035, 0.02)), clay("parchment", (0.72, 0.62, 0.42), 0.85, 0.3), clay("ink", (0.18, 0.08, 0.04), 0.8, 0.2), clay("seal", (0.45, 0.03, 0.03), 0.5, 0.2)
    for x, z, w, h in ((0.05, 1.85, 0.42, 0.32), (0.62, 1.95, 0.42, 0.32), (0.34, 1.45, 0.36, 0.28), (-0.55, 1.6, 0.30, 0.42)):
        box((x, 2.385, z), (w, 0.03, h), dark, 0.01)
        box((x, 2.365, z), (w - 0.07, 0.01, h - 0.07), parch, 0.003)
        for i in range(3):
            box((x - 0.02 * (i % 2), 2.355, z + h * (0.18 - 0.14 * i)), (w * 0.5, 0.006, 0.012), ink, 0.002)
        box((x + w * 0.25, 2.355, z - h * 0.28), (0.04, 0.006, 0.04), seal, 0.004)
    # bookshelf on the right of the back wall
    shelf, bx = wood("shelf", (0.20, 0.09, 0.04)), 1.55
    box((bx, 2.25, 1.1), (1.0, 0.32, 2.2), shelf, 0.02)
    cols = [(0.32, 0.05, 0.04), (0.08, 0.16, 0.10), (0.30, 0.20, 0.08), (0.10, 0.08, 0.16), (0.42, 0.30, 0.16)]
    for j, z in enumerate((0.35, 0.85, 1.35, 1.85)):
        box((bx, 2.10, z - 0.21), (0.92, 0.04, 0.03), shelf, 0.01)
        x, i = bx - 0.42, 0
        while x < bx + 0.40:
            w = 0.05 + 0.025 * ((i * 7 + j) % 3)
            box((x + w / 2, 2.13, z - 0.02), (w * 0.92, 0.20, 0.34 - 0.04 * (i % 3)), clay(f"book{j}{i}", cols[(i + j) % 5], 0.7, 0.3), 0.008)
            x, i = x + w, i + 1
    # the desk: oak top, a front panel that hides the doctors' legs, papers, a ledger, an inkwell and a quill
    oak = wood("desk", (0.30, 0.14, 0.055))
    box((0, 1.25, 0.74), (2.0, 0.85, 0.06), oak, 0.02)
    box((0, 0.86, 0.38), (1.92, 0.05, 0.70), oak, 0.02)
    for s in (-1, 1):
        box((s * 0.95, 1.25, 0.38), (0.08, 0.80, 0.70), oak, 0.02)
    paper = clay("paper", (0.80, 0.74, 0.60), 0.85, 0.2)
    for x, y, r in ((-0.45, 1.10, 0.1), (-0.32, 1.18, -0.15), (0.42, 1.08, 0.05), (0.55, 1.22, 0.3)):
        box((x, y, 0.775), (0.21, 0.29, 0.006), paper, 0.002, (0, 0, r))
    box((0.05, 1.30, 0.80), (0.30, 0.22, 0.06), clay("ledger", (0.22, 0.05, 0.04), 0.6, 0.3), 0.01, (0, 0, 0.08))
    mesh("inkwell", *egg((0.78, 1.38, 0.80), (0.045, 0.045, 0.04)), clay("inkpot", (0.02, 0.02, 0.03), 0.3, 0.1))
    mesh("quill", *egg((0.80, 1.42, 0.90), (0.012, 0.03, 0.11)), clay("feather", (0.75, 0.72, 0.65), 0.8, 0.3))
    for x in ((-0.48, 0.48) if chairs else ()):  # the doctors' high chair backs
        box((x, 1.92, 0.95), (0.52, 0.07, 1.1), wood("chair", (0.12, 0.05, 0.025)), 0.03)
    # light: a warm key from the window side, a soft fill from the room, a faint front light
    lamp("AREA", (-1.4, 2.0, 2.4), 320 * key, (1.0, 0.75, 0.48), 1.2, (0.0, 0.6, 1.2))
    lamp("AREA", (1.6, -1.5, 2.0), 60 * fill, (1.0, 0.86, 0.72), 2.0, (0.2, 1.0, 1.3))
    lamp("AREA", (0.0, -2.5, 1.6), 25 * fill, (0.9, 0.85, 0.8), 2.5, (0.0, 1.0, 1.4))


DOC_A, DOC_B = A([0.48, 1.62, 0]), A([-0.48, 1.62, 0])  # A (beard) sits on the camera's right when we look across the desk from Carrión's side
DESK_K = 0.79 + SIT  # the desk top in a seated doctor's own frame
REST_L, REST_R = (0.17, -0.30, DESK_K), (-0.17, -0.30, DESK_K)


def seated(p, t, at, yaw, sd, **kw):
    """A doctor sitting behind the desk, hands on it unless keyed."""
    kw.setdefault("L", REST_L)
    kw.setdefault("R", REST_R)
    return play(p, t, at, yaw, sd, crouch=SIT, **kw)


# ---- the shots ---------------------------------------------------------------------------------------------------------------

def shot_01a():
    """He leans over the desk, both hands open, and looks from one doctor to the other. We see his face between their shoulders."""
    office(chairs=False, key=0.50, fill=0.4)  # the window is behind the doctors and full on his face: half of it keeps his skin light brown
    him, a, b = carrion(), doc_a(), doc_b()
    pa, pb, H = A([0.37, 1.62, 0]), A([-0.37, 1.62, 0]), A([0.0, 0.52, 0])
    cam = camera((0.0, 2.45, 1.30), (0.0, 0.50, 1.18), 44, 2.2, (0.0, 0.50, 1.45))
    p0 = V((0.0, 2.45, 1.30))

    def frame(t):
        opn = lambda x: ((0.0, (x * 0.17, -0.44, 1.02)), (1.2, (x * 0.19, -0.48, 1.07)), (2.4, (x * 0.16, -0.44, 1.01)), (3.6, (x * 0.20, -0.49, 1.08)), (4.8, (x * 0.17, -0.45, 1.03)))  # noqa: E731
        look = ((0.0, (0.0, -0.10, 0)), (0.6, (0.22, -0.12, 0.04)), (2.2, (0.22, -0.12, 0.04)), (2.8, (-0.22, -0.12, -0.04)), (4.2, (-0.22, -0.12, -0.04)), (4.8, (0.0, -0.08, 0)))
        play(him, t, H, math.pi, 1.0, L=opn(1), R=opn(-1), lean=((0, (0.18, 0)), (3.0, (0.24, 0)), (6.0, (0.22, 0))), head=look,
             gaze=((0.3, (0.6, -0.1)), (2.0, (0.6, -0.1)), (2.4, (-0.6, -0.1)), (4.0, (-0.6, -0.1)), (4.5, (0, -0.1))),
             face=dict(plead=((0, 0.75), (3.0, 0.9), (6.0, 0.8))), palm={"L": ((0.25, -1, 0.5), (0.35, -0.35, 1)), "R": ((-0.25, -1, 0.5), (-0.35, -0.35, 1))})  # palms open towards the doctors, who are where the camera is
        seated(a, t, pa, 0.18, 2.0, head=(0.10, -0.10, 0), face=dict(frown=0.3, focus=0.3))
        seated(b, t, pb, -0.18, 3.0, head=(-0.10, -0.10, 0), face=dict(frown=0.2, focus=0.3))
        cam.location = p0 + V((0, -0.04 * t, -0.006 * t))
    return frame


def shot_01b():
    """Reverse, tight on both doctors: B's palm comes up big and clear, A shakes his head. It must read in one second."""
    office()
    a, b = doc_a(), doc_b()
    DOC_A, DOC_B = A([0.30, 1.62, 0]), A([-0.30, 1.62, 0])  # closer together than the wide office: both faces fill the tall frame
    cam = camera((0.0, 0.25, 1.30), (0.0, 1.62, 1.14), 32, 2.8, (0.0, 1.45, 1.2))
    p0 = cam.location.copy()

    def frame(t):
        shake = 0.30 * math.sin(math.tau * 2.0 * (t - 0.05)) * float(keys(t, (0.0, 0.3), (0.2, 1), (1.3, 1), (1.6, 0.6)))
        seated(a, t, DOC_A, 0.05, 2.0, R=((0.0, REST_R), (0.4, (-0.20, -0.28, DESK_K + 0.06))), head=(-0.05 + shake, -0.08, 0), face=dict(frown=((0, 0.5), (0.3, 0.9))), lean=(0.05, 0))
        seated(b, t, DOC_B, -0.05, 3.0, L=((0.0, REST_L), (0.35, (0.14, -0.58, 1.30)), (1.6, (0.14, -0.59, 1.31))), palm={"L": ((0.0, -1, 0.1), (0.05, 0.1, 1))}, f=2.6, z=0.7,
               head=((0, (0.04, -0.04, 0)), (0.3, (0.02, 0.04, -0.06))), face=dict(frown=((0, 0.4), (0.3, 0.8))), lean=((0, (0, 0)), (0.35, (-0.05, 0))))
        cam.location = p0 + V((0, 0.06 * t, 0))
    return frame


def shot_01c():
    """Close on Carrión: his face falls, then hardens. He turns and walks out of the frame; the doctors soft at the edges."""
    office(chairs=False, key=0.50, fill=0.4)
    him, a, b = carrion(), doc_a(), doc_b()
    pa, pb, H = A([0.30, 1.62, 0]), A([-0.30, 1.62, 0]), A([0.0, 0.52, 0])
    cam = camera((0.08, 2.30, 1.40), (0.0, 0.52, 1.50), 52, 2.0, (0.0, 0.52, 1.52))
    Y0, Y1, T0 = math.pi, math.pi + 2.6, 1.30  # he turns to his left, away from the desk
    f0, f1 = stance(H, Y0, 1.0), stance(H, Y1, 1.0)
    go = Trek(H, Y1, 1.6, 1.25)

    def frame(t):
        face = dict(plead=((0, 0.8), (0.7, 0.2)), grief=((0.2, 0.0), (0.6, 0.45), (0.9, 0.1)), focus=((0.7, 0.0), (1.1, 0.8)), frown=((0.8, 0.0), (1.1, 0.35)))
        if t < T0 + 0.55:
            ft = {}
            for s, (u0, u1) in (("L", (T0, T0 + 0.3)), ("R", (T0 + 0.25, T0 + 0.55))):
                u = float(keys(t, (u0, 0.0), (u1, 1.0)))
                ft[s] = f0[s] * (1 - u) + f1[s] * u + A([0, 0, 0.06 * math.sin(math.pi * u)])
            play(him, t, H, float(keys(t, (T0, Y0), (T0 + 0.55, Y1))), 1.0, feet=ft, lean=((0, (0.10, 0)), (0.6, (0.02, 0))),
                 head=((0, (0, -0.10, 0)), (0.5, (0, -0.30, 0.05)), (1.0, (0, -0.05, 0)), (1.4, (0.25, 0.0, 0))), gaze=((0, (0, 0)), (0.5, (0, -0.6)), (1.0, (0, 0)), (1.3, (0.6, 0))), face=face)
        else:
            at, yaw, feet, toe, arms = go.at(t - T0 - 0.55)
            play(him, t, at, yaw, 1.0, feet=feet, toe=toe, arms=arms, head=(0.1, 0.0, 0), face=face)
        seated(a, t, pa, 0.18, 2.0, head=(0.10, -0.10, 0), face=dict(frown=0.6))
        seated(b, t, pb, -0.18, 3.0, head=(-0.10, -0.10, 0), face=dict(frown=0.4))
    return frame


def lamproom():
    """Carrión's room at night: dark warm plaster, plank floor, a table with an oil lamp (the only light), a stool."""
    world((0.20, 0.14, 0.09), 0.10)
    plaster, floor = clay("nightwall", (0.40, 0.30, 0.20), 0.85, 0.10, far=True), wood("planks", (0.16, 0.08, 0.035))
    box((0, 1.9, 1.6), (6, 0.1, 3.2), plaster)
    box((-2.4, 0, 1.6), (0.1, 6, 3.2), plaster)
    box((0, 0.5, -0.05), (6, 6, 0.1), floor)
    box((0, 1.84, 0.45), (6, 0.04, 0.9), wood("nightdado", (0.12, 0.07, 0.04)), 0.01)
    tw = wood("table", (0.26, 0.13, 0.06))
    box((0.56, 0.25, 0.74), (0.70, 0.60, 0.05), tw, 0.02)
    for x in (0.27, 0.86):
        for y in (0.00, 0.50):
            box((x, y, 0.36), (0.05, 0.05, 0.72), tw, 0.01)
    box((0, 0.30, 0.43), (0.36, 0.34, 0.05), tw, 0.02)  # his stool
    for x in (-0.14, 0.14):
        for y in (0.16, 0.44):
            box((x, y, 0.21), (0.04, 0.04, 0.42), tw, 0.01)
    brass, glass = clay("brass", (0.62, 0.40, 0.10), 0.35, 0.05), glow((1.0, 0.62, 0.25), 2.5)
    L = A([0.74, 0.44, 0.77])
    mesh("lampfoot", *egg(L + (0, 0, 0.03), (0.07, 0.07, 0.03)), brass)
    mesh("lampbody", *egg(L + (0, 0, 0.11), (0.06, 0.06, 0.07)), brass)
    mesh("chimney", *egg(L + (0, 0, 0.25), (0.035, 0.035, 0.09)), glass)
    lamp("POINT", tuple(L + (0, 0, 0.27)), 130, (1.0, 0.62, 0.30), 0.30)
    lamp("AREA", (-0.9, -1.3, 1.7), 45, (0.95, 0.72, 0.50), 1.6, (0.2, 0.6, 1.1))  # soft warm fill from our side: faces, no hard nose shadows
    lamp("AREA", (1.4, -1.8, 1.6), 40, (0.55, 0.62, 0.85), 2.0, (0, 0.3, 1.0))  # faint moonlit fill so the dark side keeps its shape
    notebook((0.66, 0.05, 0.77), -0.3)
    return L


def toward(frm, to):
    """The yaw that turns an actor at frm to face the point to (front is -y at yaw 0)."""
    d = A(to, float)[:2] - A(frm, float)[:2]
    return math.atan2(d[0], -d[1])


def frame_of(p, at, yaw, W):
    """A world point in an actor's own frame (the inverse of world_of), from where he stands."""
    return rz(-yaw) @ ((A(W, float) - A([at[0], at[1], -0.012])) / p.size)


SHIRT = (0.74, 0.71, 0.64)


def shot_07():
    """Side-on to the lamp table, his left forearm on it palm up, sleeves rolled. He tries the lancet himself and his hand shakes;
    Friend 1 takes it and touches the left upper arm at the sleeve edge; he offers the right arm, palm up, and it is touched too.
    Then close on his face: four small winces, then steady."""
    lamproom()
    him, f1, f2, f3 = carrion(), friend(1), friend(2), friend(3)
    shirt = clay("shirt", SHIRT, 0.8, 0.1)
    H, P1, P2, P3 = A([0, 0.30, 0]), A([0.22, 0.80, 0]), A([-0.70, 0.95, 0]), A([0.95, 1.10, 0])
    Y1, Y2, Y3 = toward(P1, H), toward(P2, H), toward(P3, H)
    tool = lancet()
    cam = camera((-0.30, -1.80, 1.22), (0.12, 0.40, 0.76), 33, 2.4, (0, 0.32, 1.05))
    p0 = cam.location.copy()
    UP = {"L": ((0, 0, 1), (0.30, -1, 0.05)), "R": ((0, 0, 1), (-0.15, -1, 0.05))}

    def frame(t):
        tremble = 0.014 * float(keys(t, (0.8, 0), (1.6, 1), (1.9, 1), (2.2, 0))) * A([math.sin(53 * t), math.sin(41 * t + 1), math.sin(47 * t + 2)])
        own = keys(t, (0.2, (-0.12, -0.30, 0.90)), (0.9, (0.08, -0.15, 1.08)), (1.8, (0.09, -0.15, 1.07)), (2.3, (-0.08, -0.28, 0.95)))
        winces = sum(math.exp(-((t - c) / 0.07) ** 2) for c in (5.75, 6.10, 6.45, 6.80))
        face = dict(focus=((0, 0.6), (1.6, 0.2)), strain=((0.9, 0.0), (1.6, 0.8), (2.3, 0.2)), plead=((1.8, 0.0), (2.4, 0.5), (3.3, 0.2)), dread=((3.2, 0.0), (3.5, 0.4), (5.4, 0.3), (7.0, 0.1)))
        face["strain"] = float(keys(t, *face["strain"])) + 0.7 * winces
        held = t < 2.6
        offer = float(keys(t, (3.9, 0), (4.35, 1)))
        R = keys(t, (2.6, (-0.12, -0.30, 0.90)), (3.0, (-0.14, -0.30, 0.86)), (3.9, (-0.14, -0.30, 0.86)), (4.4, (0.16, -0.40, 1.11)))  # across his lap onto the table, palm up
        play(him, t, H, 0.0, 1.0, L=(0.42, -0.24, 1.10), R=None if held else R, crouch=SIT, lean=(0.06, 0), twist=0.12 * offer,
             head=((0, (-0.25, 0.10, 0)), (0.9, (-0.35, 0.20, -0.08)), (2.2, (-0.15, 0.12, 0)), (2.5, (0.10, -0.02, 0)), (3.3, (-0.35, 0.18, -0.08)), (4.1, (0.30, 0.18, 0.06)), (5.0, (0.0, -0.02, 0)), (5.6, (0.0, -0.06, 0))),
             gaze=((0, (-0.3, 0.5)), (2.2, (-0.3, 0.3)), (2.5, (0.3, -0.2)), (3.2, (-0.5, 0.6)), (4.0, (0.5, 0.6)), (5.2, (0, 0))),
             face=face, grip={"R": (A(own) + tremble, (0.6, -0.3, 0.3))} if held else None,
             palm={"L": UP["L"], **({"R": UP["R"]} if offer > 0.3 else {})}, poles={"L": (0.9, 0.2, -0.4), "R": (-0.9, 0.2, -0.4)})
        for s in "LR":
            bare_arm(him, s, shirt)
        T = {}
        for s, x in (("L", 1), ("R", -1)):
            el, sh = him.joint[s][0], world_of(him, (0.17 * x, 0, 1.16))
            T[s] = el + 0.28 * (sh - el) + (A([0.075, 0, 0]) if s == "L" else A([0, 0.02, 0.075]))  # just above the rolled sleeve: outside of the left upper arm, top of the right
        fist = world_of(him, A(own) + tremble)
        d_own = unit_(A([0.6, -0.3, 0.3]))
        hover = lambda s: T[s] + A([0.10 if s == "L" else -0.10, -0.02, 0.07])  # noqa: E731
        W = keys(t, (2.6, fist), (3.2, hover("L")), (3.5, T["L"]), (3.9, T["L"]), (4.2, hover("L")), (4.55, T["R"] + A([0, 0, 0.08])), (4.75, T["R"]), (5.05, T["R"]), (5.4, T["R"] + A([0.05, 0, 0.12])))
        dW = unit_(keys(t, (2.6, d_own), (3.2, (-0.55, -0.15, -0.55)), (4.0, (-0.55, -0.15, -0.55)), (4.5, (-0.30, -0.30, -0.90)), (5.4, (-0.30, -0.30, -0.90))))
        grip1 = W - dW * 0.085
        reach = frame_of(f1, P1, Y1, fist if t < 2.6 else grip1)
        play(f1, t, P1, Y1, 2.0, R=((1.9, (-0.20, -0.10, 0.78)), (2.5, tuple(reach))), lean=((1.9, (0.05, 0)), (2.5, (0.22, 0)), (4.2, (0.24, 0)), (4.7, (0.36, 0)), (5.2, (0.36, 0)), (5.8, (0.10, 0))), crouch=((2.0, 0), (3.0, 0.10), (4.2, 0.10), (4.7, 0.18)),
             grip={"R": (reach, tuple(rz(Y1).T @ dW))} if t >= 2.6 else None, head=((0, (0.0, 0.25, 0)), (3.3, (0.15, 0.45, 0)), (4.3, (-0.15, 0.45, 0))), gaze=(0, 0.7), face=dict(focus=0.8, plead=0.2))
        play(f2, t, P2, Y2, 3.0, head=((2.2, (0.0, 0.2, 0)), (2.5, (-0.9, 0.05, 0)), (3.1, (-0.9, 0.05, 0)), (3.4, (0.0, 0.25, 0))), gaze=((2.2, (0, 0.5)), (2.4, (-0.8, 0)), (3.1, (-0.8, 0)), (3.3, (0, 0.5))), face=dict(dread=0.5), L=(0.12, -0.20, 0.95), R=(-0.10, -0.22, 0.97))
        play(f3, t, P3, Y3, 4.0, head=((2.3, (0.0, 0.2, 0)), (2.6, (0.9, 0.05, 0)), (3.1, (0.9, 0.05, 0)), (3.4, (0.0, 0.25, 0))), gaze=((2.3, (0, 0.5)), (2.5, (0.8, 0)), (3.1, (0.8, 0)), (3.3, (0, 0.5))), face=dict(fear=0.4), L=(0.16, -0.12, 0.90))
        hold_all(tool, fist - d_own * 0.03, d_own) if held else hold_all(tool, W - dW * 0.11, dW)
        if t < 5.6:
            cam.location = p0 + V((0, 0.06 * t, 0))
            cam.rotation_euler = (V((0.12, 0.40, 0.76)) - V(tuple(cam.location))).to_track_quat("-Z", "Y").to_euler()
        else:
            e = eyes(him)
            pos, look = V(tuple(e + A([0.10, -0.62, 0.02]))), V(tuple(e - A([0, 0, 0.03])))
            cam.location = pos + (look - pos).normalized() * 0.04 * (t - 5.6)
            cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens, cam.data.dof.focus_distance = 60, (look - pos).length
    return frame


def unit_(v):
    v = A(v, float)
    return v / np.linalg.norm(v)


SHOTS = {"01a-plea": shot_01a, "01b-refused": shot_01b, "01c-anyway": shot_01c, "07-inoculation": shot_07}

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True, choices=sorted(SHOTS))
ap.add_argument("--out", required=True)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--clip", nargs=2, type=float, help="seconds: render these frames into the folder --out")
ap.add_argument("--at", type=float, nargs="+", default=[1.0])
ap.add_argument("--every", type=int, default=1)
args = ap.parse_args(argv)
setup(args.pct, args.samples)
frame = SHOTS[args.shot]()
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
    for a_ in args.at:
        frame(a_)
        S.render.filepath = args.out.replace("%s", f"{a_:g}")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("STILL", a_, round(time.time() - t0, 1), flush=True)
