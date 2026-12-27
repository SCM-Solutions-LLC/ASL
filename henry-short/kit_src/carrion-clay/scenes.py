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
from mathutils import Matrix, Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puppet import WRITE_K, fuse, pen_hand  # noqa: E402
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


def play(p, t, at, yaw=0.0, sd=1.0, L=None, R=None, head=(0, 0, 0), face=None, gaze=(0, 0), lean=(0, 0), crouch=0.0, twist=0.0, grip=None, poles=None, feet=None, f=1.5, z=1.0, toe=None, arms=0.0, still=1.0, palm=None, down=None, write=None):
    """One actor: arms are critically damped springs (z=1.0, no overshoot), head and eyes eased. No idle sway or wobble:
    a resting actor is still except for blinks and gaze; life comes from one clear, eased move at a time, then a hold.
    lean[0] > 0 bends forward. Hands are in the actor's own frame (x to his left, -y forward, z up, standing height)."""
    k, at = p.size, A(at, float)
    sh = (0.0, 0.0, -0.012 - float(keys(t, *k_(crouch))))
    b, ft = planted(at, yaw, k, sh, feet or stance(at, yaw, k))
    hands = {s: spring(t, *k_(v if v is not None else IDLE[s]), f=f, z=z) for s, v in (("L", L), ("R", R))}
    fc = {n: float(keys(t, *k_(v))) for n, v in (face or dict(smile=0.2)).items()}
    hands["L"], hands["R"] = hands["L"] + A([0, 0.16 * arms, 0.03 * abs(arms)]), hands["R"] + A([0, -0.16 * arms, 0.03 * abs(arms)])
    g = {s: (hands[s] if c is None else c, ax) for s, (c, ax) in (grip or {}).items()}
    for s, c in [(s, c) for s, (c, _) in g.items()]:  # the wrist sits behind the fist, towards the shoulder
        d = c - A([0.17 if s == "L" else -0.17, 0, 1.18])
        hands[s] = c - d / np.linalg.norm(d) * 0.075
    for s, (nib, R_) in (write or {}).items():  # the wrist where the writing hand needs it
        hands[s] = nib + R_ @ (pen_hand()[3] * WRITE_K)
    p.pose(b, yaw, keys(t, *k_(lean)), hands, poles or {}, ft,
           keys(t, *k_(head)), fc, blink(t, sd), keys(t, *k_(gaze)), g,
           float(keys(t, *k_(twist))) - 0.08 * arms, swing=(0.0, 0.0), toe=toe, palm=palm, down=down, write=write)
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

def carrion(night=False):
    """Carrión: young, light-brown skin, black side-parted hair, dark coat, grey waistcoat, white neck cloth; night: a nightshirt, in bed."""
    if night:
        return Puppet(5, "m", "light", "part", BLACK, (0.66, 0.64, 0.58), (0.66, 0.64, 0.58), (0.66, 0.64, 0.58), size=1.0, shirt=True)
    return Puppet(5, "m", "light", "part", BLACK, COAT, (0.20, 0.20, 0.21), LEGS, size=1.0)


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
    """An 1885 lancet: a flat, leaf-shaped, two-edged steel blade (a third of the length) on dark horn handle scales,
    along +z, the handle's end at the origin. The flat faces look along x."""
    steel = bpy.data.materials.new("steel")
    steel.use_nodes = True
    b = next(n for n in steel.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = (0.90, 0.91, 0.93, 1), 1.0, 0.18
    leaf = [capsule((0, 0, 0.114), (0, 0, 0.146), 0.0070, 0.0165, 16, 4, flat=0.10, ref=(0, 1, 0)),  # widens out of the handle...
            capsule((0, 0, 0.146), (0, 0, 0.176), 0.0165, 0.0010, 16, 4, flat=0.10, ref=(0, 1, 0))]  # ...to a point, both edges sharp
    return [mesh("lancet", *merge([capsule((0, 0, 0), (0, 0, 0.118), 0.0105, 0.0125, 16, 4, flat=0.40, ref=(0, 1, 0))]), clay("horn", (0.17, 0.09, 0.05), 0.35, 0.1)),
            mesh("blade", *merge(leaf), steel)]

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
    side = -1 if picture == "pick" else 1  # each drawing has a page to itself; the inner pages stay free for the notebook of 14
    for o in (parts[2:6] if side < 0 else parts[7:11]):
        bpy.data.objects.remove(o)
    parts = parts[:2] + parts[6:] if side < 0 else parts[:7]
    ink, red = clay("drawink", (0.20, 0.09, 0.04), 0.7, 0.1), clay("drawred", (0.62, 0.06, 0.05), 0.6, 0.1)
    q = lambda x, y: c + rz(yaw) @ A([x, y, 0.024])  # noqa: E731
    if picture == "pick":  # bold strokes: they must read on a phone
        parts.append(tube([q(-0.150, -0.10), q(-0.085, 0.06)], 0.008, ink, 6))
        parts.append(tube([q(-0.165, 0.065), q(-0.085, 0.07), q(-0.035, 0.015)], 0.009, ink, 6))
    else:
        parts.append(tube([q(0.045, -0.07), q(0.175, 0.07)], 0.016, ink, 6))
        for a, b in ((0.075, -0.03), (0.11, 0.01), (0.145, 0.045), (0.10, -0.05), (0.14, -0.01)):
            parts.append(mesh("redbump", *egg(q(a, b) + A([0, 0, 0.010]), (0.018, 0.018, 0.010)), red))
    return parts


def bare_arm(p, side, m, bumps=None, roll=1.0, big=1.0, face=None):
    """A rolled-up sleeve: a skin forearm over the coat from the elbow to the wrist, and a cuff of shirt at the elbow.
    Call after every pose. bumps: list of (u along the forearm, angle) for red wart bumps.
    roll: 0 sleeve down at the wrist, 1 rolled to the elbow (the bare skin and bumps show below the cuff). big scales the bumps."""
    key = "arm" + side
    if key not in p.__dict__:
        p.__dict__[key] = (mesh("forearm", *capsule((0, 0, 0), (0, 0, 0.24), 0.064, 0.037, 24, 6), p.skin),  # tapers to the wrist; the sleeve under it is shrunk in pose() (p.bare)
                           mesh("cuff", *merge([egg((0, 0, 0), (0.080, 0.080, 0.042))]), m),
                           [mesh("bump", *egg((0, 0, 0), (0.016, 0.016, 0.012)), clay("wart", (0.70, 0.05, 0.04), 0.5, 0.05)) for _ in (bumps or [])])
    fa, cuff, bs = p.__dict__[key]
    el, wr = p.joint[side]
    d = wr - el
    uc = 0.02 + 0.98 * (1 - roll)  # where the cuff sits along the forearm
    hold(fa, el + d * (uc - 0.02), d / np.linalg.norm(d))
    fa.scale = (1, 1, float(np.linalg.norm(d)) * (1.02 - (uc - 0.02)) / 0.24)
    fa.hide_render = fa.hide_viewport = roll < 0.03
    hold(cuff, el + d * uc, d)
    x = np.cross(d, (0, 0, 1.0))
    x /= np.linalg.norm(x) + 1e-9
    y = np.cross(d / np.linalg.norm(d), x)
    a0 = 0.0 if face is None else math.atan2(A(face) @ y, A(face) @ x) - 3.5  # face: the bumps' angles count from this direction (3.5 = straight at it)
    for o, (u, a) in zip(bs, bumps or []):
        o.location = V(tuple(el + d * u + (x * math.cos(a + a0) + y * math.sin(a + a0)) * (0.062 - 0.021 * u)))
        o.scale = (big, big, big)
        o.hide_render = o.hide_viewport = u < uc + (0.04 if face is None else 0.30)  # face: a hand is drawing the cuff down, so each bump shows once the hand is past it


# ---- sets --------------------------------------------------------------------------------------------------------------------

def office(chairs=True, key=1.0, fill=1.0, wall=(0.62, 0.50, 0.34), desk=True):
    """A consulting room in the Lima medical school: plaster walls with a dark dado, framed diplomas, a bookshelf,
    a curtained window throwing warm light, a desk with papers and an inkwell."""
    world((0.25, 0.18, 0.12), 0.25)
    plaster, dado = clay("plaster", wall, 0.9, 0.12, far=True), clay("dado", (0.10, 0.13, 0.09), 0.8, 0.12, far=True)
    box((0, 1, -0.05), (8, 8, 0.1), wood("floor", (0.22, 0.10, 0.045)))
    box((0, 2.45, 1.6), (6, 0.1, 3.2), plaster)  # back wall
    box((0, 0.8, 3.2), (6, 4, 0.1), clay("ceiling", (0.55, 0.45, 0.32), 0.9, 0.10, far=True))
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
    red = clay("curtain", (0.36, 0.06, 0.05), 0.95, 0.15, far=True)
    for s in (-1, 1):
        box((wx + s * 0.68, 2.30, wz - 0.1), (0.32, 0.10, 2.3), red, 0.05)
    box((wx, 2.30, wz + 0.88), (1.6, 0.12, 0.26), red, 0.04)
    # diplomas and a chart: parchment in dark frames, ruled marks and a seal only
    dark, parch, ink, seal = wood("frame", (0.07, 0.035, 0.02)), clay("parchment", (0.72, 0.62, 0.42), 0.85, 0.3, prints=False), clay("ink", (0.18, 0.08, 0.04), 0.8, 0.2), clay("seal", (0.45, 0.03, 0.03), 0.5, 0.2)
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
            box((x + w / 2, 2.13, z - 0.02), (w * 0.92, 0.20, 0.34 - 0.04 * (i % 3)), clay(f"book{j}{i}", cols[(i + j) % 5], 0.7, 0.3, far=True), 0.008)
            x, i = x + w, i + 1
    # the desk: oak top, a front panel that hides the doctors' legs, papers, a ledger, an inkwell and a quill
    oak = wood("desk", (0.30, 0.14, 0.055))
    chairs = chairs and desk
    if desk:
        box((0, 1.11, 0.74), (2.0, 0.56, 0.06), oak, 0.02)  # its back edge at y = 1.39, in front of the doctors' waists
        box((0, 0.86, 0.38), (1.92, 0.05, 0.70), oak, 0.02)
        for s in (-1, 1):
            box((s * 0.95, 1.11, 0.38), (0.08, 0.50, 0.70), oak, 0.02)
        paper = clay("paper", (0.80, 0.74, 0.60), 0.85, 0.2, prints=False)
        for x, y, r in ((-0.45, 1.10, 0.1), (-0.32, 1.18, -0.15), (0.42, 1.08, 0.05), (0.55, 1.22, 0.3)):
            box((x, y, 0.775), (0.21, 0.29, 0.006), paper, 0.002, (0, 0, r))
        mesh("inkwell", *egg((0.80, 1.24, 0.80), (0.045, 0.045, 0.04)), clay("inkpot", (0.02, 0.02, 0.03), 0.3, 0.1))
        mesh("quill", *egg((0.80, 1.25, 0.91), (0.012, 0.03, 0.11)), clay("feather", (0.75, 0.72, 0.65), 0.8, 0.3))
    for x in ((-0.48, 0.48) if chairs else ()):  # the doctors' high chair backs
        box((x, 1.92, 0.95), (0.52, 0.07, 1.1), wood("chair", (0.12, 0.05, 0.025)), 0.03)
    # light: a warm key from the window side, a soft fill from the room, a faint front light
    lamp("AREA", (-1.4, 2.0, 2.4), 320 * key, (1.0, 0.75, 0.48), 1.2, (0.0, 0.6, 1.2))
    lamp("AREA", (1.6, -1.5, 2.0), 60 * fill, (1.0, 0.86, 0.72), 2.0, (0.2, 1.0, 1.3))
    lamp("AREA", (0.0, -2.5, 1.6), 25 * fill, (0.9, 0.85, 0.8), 2.5, (0.0, 1.0, 1.4))


DOC_A, DOC_B = A([0.48, 1.62, 0]), A([-0.48, 1.62, 0])  # A (beard) sits on the camera's right when we look across the desk from Carrión's side
SIT_D = 0.22  # the doctors sit higher, so their forearms come over the desk's edge and not through it
DESK_K = 0.815 + SIT_D  # a wrist resting on the desk top, in a seated doctor's own frame
REST_L, REST_R = (0.16, -0.38, DESK_K), (-0.16, -0.38, DESK_K)


def seated(p, t, at, yaw, sd, **kw):
    """A doctor sitting behind the desk, hands on it unless keyed."""
    kw.setdefault("L", REST_L)
    kw.setdefault("R", REST_R)
    kw.setdefault("down", {"L": (0, 0, 1), "R": (0, 0, 1)})  # palms on the desk
    kw.setdefault("poles", {"L": (0.65, 0.40, 0.10), "R": (-0.65, 0.40, 0.10)})  # elbows out, level with the desk top
    return play(p, t, at, yaw, sd, crouch=SIT_D, **kw)


# ---- the shots ---------------------------------------------------------------------------------------------------------------

def shot_01a():
    """He leans over the desk, both hands open, and looks from one doctor to the other. We see his face between their shoulders."""
    office(chairs=False, key=0.50, fill=0.4)  # the window is behind the doctors and full on his face: half of it keeps his skin light brown
    him, a, b = carrion(), doc_a(), doc_b()
    pa, pb, H = A([0.37, 1.62, 0]), A([-0.37, 1.62, 0]), A([0.0, 0.52, 0])
    cam = camera((0.0, 2.45, 1.30), (0.0, 0.50, 1.18), 44, 2.2, (0.0, 0.50, 1.45))
    p0 = V((0.0, 2.45, 1.30))

    def frame(t):
        # Hook acting on the words: hands clasped at his chest, begging; one slow press forward on "begged" (1.90-2.45 s); turns to one doctor,
        # then the other; hands open, palms up, on "infect him" (3.56-4.34 s); clasped again. Mouth moving, a blink, brows shifting.
        cl = lambda x: tuple(A([x * 0.065, -0.44, 1.05]) + x * HALF)  # noqa: E731  clasped in front of his chest, below the chin
        op = lambda x: (x * 0.18, -0.47, 1.06)  # noqa: E731  opened out over the desk
        pr = lambda x: tuple(A([x * 0.065, -0.53, 1.08]) + x * HALF)  # noqa: E731  the clasped hands pressed slowly forward to them on "begged"
        HALF = A([0, -0.0075, -0.0055])  # half a finger's width along the thumbs: the clasped fingers interlock
        hand = lambda x: ((0.0, cl(x)), (1.80, cl(x)), (2.45, pr(x)), (2.85, pr(x)), (3.30, cl(x)), (3.50, cl(x)), (4.10, pr(x)), (6.1, pr(x)))  # noqa: E731  on "infect him" pressed forward once more, then held
        opened = False  # hands stay clasped the whole shot: open palms read as deformed
        look = ((0.0, (0.0, -0.06, 0)), (0.7, (0.24, -0.08, 0.05)), (2.55, (0.24, -0.06, 0.05)), (3.0, (-0.24, -0.08, -0.05)), (3.55, (-0.24, -0.08, -0.05)),
                (3.85, (0.0, -0.04, 0)), (4.6, (0.0, -0.04, 0)), (5.0, (0.14, -0.06, 0.03)), (6.1, (0.14, -0.06, 0.03)))
        say = tuple((0.35 + 0.16 * k, 0.45 if k % 2 else 0.05) for k in range(32))  # mouthing his plea in time with the words
        play(him, t, H, math.pi, 1.0, L=hand(1), R=hand(-1), lean=((0, (0.16, 0)), (1.9, (0.20, 0)), (2.3, (0.28, 0)), (3.5, (0.24, 0)), (4.1, (0.32, 0)), (6.0, (0.32, 0))), head=look,
             gaze=((0.3, (0.6, -0.1)), (2.5, (0.6, -0.1)), (2.9, (-0.6, -0.1)), (3.6, (-0.6, -0.1)), (3.9, (0, -0.05)), (4.9, (0, -0.05)), (5.2, (0.35, -0.1))),
             face=dict(plead=((0, 0.70), (2.0, 1.0), (3.2, 0.85), (4.0, 1.0), (6.0, 0.9)), dread=((0, 0.10), (2.2, 0.35), (3.4, 0.15), (5.0, 0.30)),
                       say=say, shut=((1.20, 0.0), (1.28, 0.9), (1.38, 0.0), (5.05, 0.0), (5.13, 0.9), (5.23, 0.0))),
             poles={"L": (0.55, 0.15, -1), "R": (-0.55, 0.15, -1)},  # elbows down: the sleeves meet only at the clasped hands
             palm={"L": ((0.1, -0.55, 1), (0.25, -1, 0.25)), "R": ((-0.1, -0.55, 1), (-0.25, -1, 0.25))} if opened else  # palms up to the doctors
                  {"L": ((-1, 0, 0), (-0.5, -0.75, 1), "clasp"), "R": ((1, 0, 0), (0.5, -0.75, 1), "clasp")})  # pressed together, each wrist out to its own side: the sleeves never meet
        seated(a, t, pa, 0.18, 2.0, head=(0.10, -0.10, 0), face=dict(frown=0.3, focus=0.3))
        seated(b, t, pb, -0.18, 3.0, head=(-0.10, -0.10, 0), face=dict(frown=0.2, focus=0.3))
    return frame  # camera locked: he carries the movement


def shot_01b():
    """Reverse, tight on both doctors: B snaps a red casebook shut and pushes it away; A shakes his head firmly. One second to read."""
    office()
    a, b = doc_a(), doc_b()
    DOC_A, DOC_B = A([0.40, 1.62, 0]), A([-0.40, 1.62, 0])  # closer together than the wide office: both faces fill the tall frame
    cam = camera((0.0, 0.12, 1.36), (0.0, 1.45, 1.02), 24, 2.8, (0.0, 1.40, 1.1))
    p0 = cam.location.copy()
    redc, leaves = clay("casebook", (0.50, 0.05, 0.04), 0.6, 0.2), clay("leaves", (0.80, 0.74, 0.60), 0.85, 0.2, prints=False)
    W, D, TOP = 0.21, 0.28, 0.77  # the book: width (x), depth (y); the desk top
    base, pages, cover = box((0, 0, 0), (W, D, 0.018), redc, 0.006), box((0, 0, 0), (W - 0.012, D - 0.014, 0.020), leaves, 0.004), box((0, 0, 0), (W, D, 0.008), redc, 0.003)

    def frame(t):
        shake = float(keys(t, (0.10, 0.0), (0.42, 0.30), (0.78, -0.30), (1.10, 0.0)))  # one firm "no": left, right, centre in 1 s
        seated(a, t, DOC_A, 0.05, 2.0, R=((0.0, REST_R), (0.4, (-0.20, -0.28, DESK_K + 0.06))), head=(-0.05 + shake, -0.08, 0), face=dict(frown=((0, 0.5), (0.3, 0.9))), lean=(0.05, 0))
        push = float(keys(t, (0.32, 0.0), (0.80, 1.0)))
        c = A([-0.31, 1.13 - 0.12 * push, TOP])  # square in front of B: neither arm has to cross
        th = float(keys(t, (0.0, 2.6), (0.12, 2.6), (0.27, 0.0)))  # the cover lies open, then is slapped shut
        base.location, pages.location = c + A([0, 0, 0.009]), c + A([0.003, 0, 0.028])
        hinge = c + A([-W / 2, 0, 0.042])
        cover.location, cover.rotation_euler = hinge + A([W / 2 * math.cos(th), 0, W / 2 * math.sin(th)]), (0, -th, 0)
        UP_ = (-0.22, -0.40, DESK_K + 0.24)  # above the open cover, behind it as it swings shut
        seated(b, t, DOC_B, -0.05, 3.0, R=((0.0, UP_), (0.10, UP_), (0.27, (0.0, -0.44, DESK_K + 0.055)), (0.32, (0.0, -0.44, DESK_K + 0.055)), (0.80, (0.0, -0.56, DESK_K + 0.055))),
               L=((0.0, (0.30, -0.34, DESK_K)), (0.24, (0.30, -0.34, DESK_K)), (0.36, (0.185, -0.40, DESK_K + 0.055)), (0.80, (0.185, -0.52, DESK_K + 0.055))),
               head=((0, (0.0, -0.22, 0)), (0.30, (0.0, -0.18, 0)), (0.9, (0.04, 0.02, -0.04))), face=dict(frown=((0, 0.5), (0.3, 0.9))), lean=((0, (0.10, 0)), (0.8, (0.16, 0)), (1.6, (0.12, 0))))
    return frame  # camera locked

def shot_01c():
    """Close on Carrion, waist up: his face falls, he looks down, then up with a set, determined face, one small firm nod, and holds.
    No exit; the doctors soft at the edges. Camera locked."""
    office(chairs=False, key=0.50, fill=0.4)
    him, a, b = carrion(), doc_a(), doc_b()
    pa, pb, H = A([0.30, 1.62, 0]), A([-0.30, 1.62, 0]), A([0.0, 0.52, 0])
    camera((0.08, 2.30, 1.40), (0.0, 0.52, 1.50), 52, 2.0, (0.0, 0.52, 1.52))
    feet0 = stance(H, math.pi, him.size)

    def frame(t):
        nod = float(keys(t, (1.55, 0.0), (1.75, -0.10), (1.95, 0.0)))  # one small firm nod
        play(him, t, H, math.pi, 1.0, feet=feet0, lean=((0, (0.10, 0)), (0.6, (0.06, 0))),
             head=((0, (0.0, -0.06, 0)), (0.35, (0.0, -0.32, 0.04)), (0.85, (0.0, -0.32, 0.04)), (1.25, (0.0, -0.02, 0)), (1.95, (0.0, -0.02, 0))) if t < 1.55 else (0.0, -0.02 + nod, 0.0),
             gaze=((0, (0, 0)), (0.3, (0, -0.7)), (0.9, (0, -0.7)), (1.2, (0, 0))),
             face=dict(plead=((0, 0.8), (0.5, 0.2)), grief=((0.1, 0.0), (0.5, 0.5), (1.0, 0.1)), focus=((0.9, 0.0), (1.3, 0.8)), frown=((1.0, 0.0), (1.3, 0.35)),
                       shut=((2.30, 0.0), (2.37, 0.9), (2.46, 0.0))))
        seated(a, t, pa, 0.18, 2.0, head=(0.10, -0.10, 0), face=dict(frown=0.6))
        seated(b, t, pb, -0.18, 3.0, head=(-0.10, -0.10, 0), face=dict(frown=0.4))
    return frame


def lamproom(stool=(0.0, 0.42), lampat=(0.74, 0.44), book=True, lampw=130):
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
    sx, sy = stool
    box((sx, sy, 0.47), (0.30, 0.26, 0.05), tw, 0.02)  # his stool, under his seat and behind his knees
    for x in (-0.11, 0.11):
        for y in (-0.10, 0.10):
            box((sx + x, sy + y, 0.22), (0.04, 0.04, 0.44), tw, 0.01)
    brass = clay("brass", (0.62, 0.40, 0.10), 0.35, 0.05)
    L = A([lampat[0], lampat[1], 0.77])
    mesh("lampfoot", *egg(L + (0, 0, 0.03), (0.07, 0.07, 0.03)), brass)
    mesh("lampbody", *egg(L + (0, 0, 0.11), (0.06, 0.06, 0.07)), brass)
    mesh("burner", *egg(L + (0, 0, 0.180), (0.024, 0.024, 0.018)), brass)  # the burner carries the flame: no gap under it
    teardrop(L + (0, 0, 0.215))
    lamp("POINT", tuple(L + (0, 0, 0.27)), lampw, (1.0, 0.62, 0.30), 0.30)
    lamp("AREA", (-0.9, -1.3, 1.7), 45, (0.95, 0.72, 0.50), 1.6, (0.2, 0.6, 1.1))  # soft warm fill from our side: faces, no hard nose shadows
    lamp("AREA", (1.4, -1.8, 1.6), 40, (0.55, 0.62, 0.85), 2.0, (0, 0.3, 1.0))  # faint moonlit fill so the dark side keeps its shape
    if book:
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
    lamproom(stool=(-0.04, 0.42))
    him, f1, f2, f3 = carrion(), friend(1), friend(2), friend(3)
    shirt = clay("shirt", SHIRT, 0.8, 0.1)
    H, P1, P2, P3 = A([-0.04, 0.30, 0]), A([-0.82, 0.13, 0]), A([-0.78, 1.18, 0]), A([0.52, 1.20, 0])  # each with clear air around his coat
    Y1, Y2, Y3 = toward(P1, H), toward(P2, H), toward(P3, H)
    tool = lancet()
    cam = camera((0.55, -1.75, 1.22), (-0.22, 0.35, 0.80), 31, 2.4, (-0.2, 0.3, 1.05))
    p0 = cam.location.copy()
    UP = {"L": ((0, 0, 1), (0.30, -1, 0.05)), "Lx": ((0, -0.2, 1), (-0.25, -1, 0.0))}
    him.bare = {"L": 0.02, "R": 0.02}
    TAKE = 2.75  # Friend 1 takes the lancet from his shaking hand
    PEN = 3.0  # and, on the way, turns it into a pen hold
    feet0 = stance(H, 0.0, him.size)
    home = world_of_at(P1, Y1, f1.size, (-0.10, -0.42, 1.02))  # where Friend 1 brings the lancet back to, by his own chest

    def frame(t):
        tremble = 0.005 * float(keys(t, (1.05, 0), (1.3, 1), (1.75, 1), (1.95, 0))) * A([math.sin(53 * t), math.sin(41 * t + 1), math.sin(47 * t + 2)])  # under 1 s, small
        own = keys(t, (0.2, (-0.12, -0.30, 0.90)), (0.9, (0.10, -0.25, 1.06)), (1.8, (0.11, -0.25, 1.05)), (2.5, (-0.36, -0.30, 1.02)))  # tries, then holds it out to Friend 1
        winces = sum(math.exp(-((t - c) / 0.07) ** 2) for c in (5.75, 6.10, 6.45, 6.80))
        face = dict(focus=((0, 0.6), (1.6, 0.2)), strain=((0.9, 0.0), (1.6, 0.8), (2.3, 0.2)), plead=((1.8, 0.0), (2.4, 0.5), (3.3, 0.2)), dread=((3.2, 0.0), (3.5, 0.4), (5.4, 0.3), (7.0, 0.1)))
        face["strain"] = float(keys(t, *face["strain"])) + 0.7 * winces
        held = t < TAKE
        offer = float(keys(t, (3.95, 0), (4.45, 1), (5.15, 1), (5.65, 0)))  # lifts the left arm off the table, across to Friend 1, then puts it back
        L = A([0.42, -0.24, 1.165]) * (1 - offer) + A([0.14, -0.50, 0.84]) * offer  # held out low and forward to Friend 1, well clear of his throat
        R = keys(t, (TAKE, (-0.36, -0.30, 1.02)), (3.2, (-0.14, -0.30, 0.86)))
        play(him, t, H, -0.70 * offer, 1.0, L=tuple(L), R=None if held else R, crouch=SIT, lean=(0.06, 0), feet=feet0,  # turns on the stool towards Friend 1, feet planted
             head=((0, (-0.25, 0.10, 0)), (0.9, (-0.35, 0.20, -0.08)), (2.0, (0.30, 0.05, 0)), (2.9, (0.30, 0.10, 0)), (3.3, (0.40, 0.18, 0.06)), (4.1, (0.20, 0.10, 0)), (5.0, (0.0, -0.02, 0)), (5.6, (0.0, -0.06, 0))),
             gaze=((0, (-0.3, 0.5)), (1.9, (0.6, 0.0)), (3.2, (0.6, 0.5)), (4.4, (0.4, 0.3)), (5.2, (0, 0))),
             face=face, grip={"R": (A(own) + tremble, (0.2, -0.3, 0.9))} if held else None,
             palm={"L": UP["Lx"] if offer > 0.4 else UP["L"]}, poles={"L": (0.9, 0.2, 0.5 - 0.9 * offer), "R": (-0.9, 0.2, -0.4)})
        for s in "LR":
            bare_arm(him, s, shirt)
        T = {}  # it stops a finger's width short of the skin
        for s, x in (("L", 1), ("R", -1)):
            el, sh = him.joint[s][0], world_of(him, (0.17 * x, 0, 1.16))
            T[s] = el + 0.12 * (sh - el) + (A([-0.085, -0.025, 0.045]) if s == "L" else A([-0.095, 0, 0]))  # the rolled sleeve's edge: outside of the right upper arm, top of the offered left
        fist = world_of(him, A(own) + tremble)
        d_own = unit_(A([0.2, -0.3, 0.9]))
        dR, dL = unit_(A([0.9, 0.1, -0.4])), unit_(A([0.85, 0.30, -0.30]))  # both come in from Friend 1's side, low: his fist never rises to Carrión's chest
        W = keys(t, (TAKE, fist + d_own * 0.02), (3.25, T["R"] - dR * 0.09), (3.5, T["R"]), (3.9, T["R"]), (4.25, T["R"] - dR * 0.12), (4.55, T["L"] - dL * 0.09), (4.75, T["L"]), (5.05, T["L"]), (5.5, home))
        W = W + A([0.10, -0.16, 0]) * float(keys(t, (TAKE, 0), (3.0, 1), (3.15, 1), (3.45, 0), (3.9, 0), (4.1, 1), (4.3, 1), (4.55, 0)))  # round the front of his own coat, not through it
        dW = unit_(keys(t, (TAKE, d_own), (3.25, dR), (4.0, dR), (4.5, dL), (5.4, dL)))
        grip1 = W - dW * 0.13 if not held else fist + d_own * 0.06  # his fist on the handle: the blade and a little handle show past it  # his fingers close on the blade end while Carrión still holds the handle
        reach = frame_of(f1, P1, Y1, grip1)
        play(f1, t, P1, Y1, 2.0, R=((1.9, (-0.12, -0.20, 0.80)), (2.55, tuple(reach))), lean=((1.9, (0.05, 0)), (2.5, (0.18, 0)), (3.4, (0.14, 0)), (4.4, (0.22, 0)), (5.2, (0.20, 0)), (5.8, (0.08, 0))),
             grip={"R": (reach, tuple(rz(Y1).T @ dW))} if 2.5 <= t < PEN else None,
             write={"R": (frame_of(f1, P1, Y1, W - dW * 0.075), rz(Y1).T @ pen_axes(dW, PEN_WRIST))} if t >= PEN else None, head=((0, (0.0, 0.15, 0)), (1.8, (0.0, 0.30, 0)), (3.3, (0.0, 0.35, 0)), (4.5, (0.05, 0.38, 0))), gaze=(0, 0.6), face=dict(focus=0.7, plead=0.3))
        play(f2, t, P2, Y2, 3.0, head=((2.2, (0.0, 0.2, 0)), (2.5, (-0.9, 0.05, 0)), (3.1, (-0.9, 0.05, 0)), (3.4, (0.0, 0.25, 0))), gaze=((2.2, (0, 0.5)), (2.4, (-0.8, 0)), (3.1, (-0.8, 0)), (3.3, (0, 0.5))), face=dict(dread=0.5), L=(0.12, -0.20, 0.95), R=(-0.10, -0.22, 0.97))
        play(f3, t, P3, Y3, 4.0, head=((2.3, (0.0, 0.2, 0)), (2.6, (0.9, 0.05, 0)), (3.1, (0.9, 0.05, 0)), (3.4, (0.0, 0.25, 0))), gaze=((2.3, (0, 0.5)), (2.5, (0.8, 0)), (3.1, (0.8, 0)), (3.3, (0, 0.5))), face=dict(fear=0.4), L=(0.16, -0.12, 0.90))
        hold_all(tool, fist - d_own * 0.03, d_own) if held else hold_all(tool, W - dW * 0.176, dW)  # the (1.6x) lancet's tip at W
        S.view_settings.exposure = 0.0  # his "light" skin is the close-up's old half-stop-down tone, so no per-shot exposure trick
        if t < 5.7:  # locked wide
            cam.location = p0
            cam.rotation_euler = (V((-0.12, 0.40, 0.76)) - V(tuple(cam.location))).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens, cam.data.dof.focus_distance = 31, 2.4
        else:  # locked close-up: from 5.7 s he holds still (head keys end at 5.6, the arm is down by 5.65), so his eyes are a fixed point
            e = eyes(him)
            pos, look = V(tuple(e + A([0.10, -0.62, 0.02]))), V(tuple(e - A([0, 0, 0.03])))
            cam.location = pos
            cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens, cam.data.dof.focus_distance = 60, (look - pos).length
    return frame


def unit_(v):
    v = A(v, float)
    return v / np.linalg.norm(v)


# ---- the ward (02, 06, 09, 10, 11, 12, 13) ------------------------------------------------------------------------------------

WARD_X = 1.55  # beds stand along both long walls, heads to the wall; the aisle runs along y
WARD_Y = [-3.2, -1.6, 0.0, 1.6, 3.2, 4.8, 6.4]
CARRION_BED = (WARD_X, 0.0)


def bed(B, yaw, made=True, used=True):
    """An iron hospital bed at B, head towards local +y; made = blanket flat (empty), else shaped over legs. Returns local->world."""
    B, R = A([B[0], B[1], 0.0], float), rz(yaw)
    W = lambda q: B + R @ A(q, float)  # noqa: E731
    sheet, iron = clay("sheet", (0.70, 0.69, 0.64), 0.85, 0.10), clay("bedi", (0.20, 0.22, 0.22), 0.4, 0.08)
    box(W((0, 0.10, 0.50)), (1.02, 1.9, 0.22), sheet, 0.06, (0, 0, yaw))
    box(W((0, 0.10, 0.36)), (1.06, 1.94, 0.09), iron, 0.03, (0, 0, yaw))
    for x in (-0.47, 0.47):
        for y in (-0.80, 0.98):
            tube([W((x, y, 0)), W((x, y, 0.36))], 0.030, iron)
    for x in (-0.52, 0.52):
        tube([W((x, 1.06, 0)), W((x, 1.06, 1.15))], 0.028, iron)
        tube([W((x, -0.86, 0)), W((x, -0.86, 0.78))], 0.028, iron)
    for z in (0.75, 1.15):
        tube([W((-0.52, 1.06, z)), W((0.52, 1.06, z))], 0.022, iron)
    tube([W((-0.52, -0.86, 0.78)), W((0.52, -0.86, 0.78))], 0.022, iron)
    pv, pf = egg((0, 0.80, 0.68), (0.40, 0.13, 0.11))
    mesh("pillow", (A(pv) @ R.T) + B, pf, clay("pillow", (0.78, 0.77, 0.72), 0.9, 0.08))
    VV, a, b = [], 25, 21
    for i in range(a):
        for j in range(b):
            u, w = -1 + 2 * i / (a - 1), j / (b - 1)
            y = (0.42 if not made else 0.55) - (1.21 if not made else 1.34) * w  # ends short of the foot rail
            legs = 0 if made else 0.17 * math.exp(-((abs(u) - 0.33) / 0.24) ** 2) * (1 - 0.35 * w) + 0.05
            VV.append((u * 0.60, y, 0.62 + legs * (1 - abs(u) ** 6) - 0.30 * max(0, abs(u) - 0.86) / 0.14 + (0 if made else 0.010 * math.sin(9 * u + 5 * w))))
    F = [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]
    mesh("blanket", (A(VV) @ R.T) + B, F, clay("blanket", (0.30, 0.34, 0.40) if used else (0.36, 0.40, 0.46), 0.9, 0.10)).modifiers.new("s", "SOLIDIFY").thickness = 0.03
    return W


def ward(mood="day", patients=False):
    """A long ward of 1885: pale plaster, tall windows down both walls, iron beds head to the wall. mood: day, night, morning.
    patients: the other beds hold sleeping patients (a head on the pillow, legs under the blanket)."""
    sky = {"day": ((0.80, 0.88, 1.0), 1.3), "night": ((0.10, 0.14, 0.30), 0.5), "morning": ((1.0, 0.86, 0.62), 1.8)}[mood]
    world((0.6, 0.66, 0.75) if mood != "night" else (0.12, 0.14, 0.22), {"day": 0.35, "night": 0.06, "morning": 0.30}[mood])
    plaster, dado = clay("wardwall", (0.58, 0.60, 0.52), 0.85, 0.08, far=True), clay("warddado", (0.22, 0.30, 0.27), 0.8, 0.08, far=True)
    sash = clay("wardsash", (0.62, 0.62, 0.58), 0.6, 0.05)
    box((0, 2.5, -0.05), (6, 16, 0.1), wood("wardfloor", (0.24, 0.15, 0.08)))
    box((0, 2.5, 4.05), (6, 16, 0.1), plaster)
    box((0, 9.4, 2.0), (6, 0.1, 4.0), plaster)
    box((0, -5.4, 2.0), (6, 0.1, 4.0), plaster)  # the far end: double doors into the corridor
    box((0, -5.34, 0.55), (6, 0.04, 1.1), dado)
    for dx in (-0.36, 0.36):
        box((dx, -5.33, 1.15), (0.68, 0.06, 2.3), wood("warddoor", (0.30, 0.20, 0.11)), 0.02)
    for s in (-1, 1):
        box((s * 2.3, 2.5, 2.0), (0.1, 16, 4.0), plaster)
        box((s * 2.24, 2.5, 0.55), (0.04, 16, 1.1), dado)
        for y in WARD_Y + [8.0]:
            wy = y + 0.80
            box((s * 2.245, wy, 2.35), (0.02, 0.80, 1.90), glow(*sky), 0.002)
            for dz in (-0.95, 0.0, 0.95):
                box((s * 2.23, wy, 2.35 + dz), (0.05, 0.86, 0.06), sash, 0.01)
            for dy in (-0.43, 0.0, 0.43):
                box((s * 2.23, wy + dy, 2.35), (0.05, 0.06, 1.96), sash, 0.01)
            if mood != "night":  # weak and broad: strong small window lamps left hot spots on the floor under each window
                lamp("AREA", (s * 2.0, wy, 2.4), 16 if mood == "day" else 22, sky[0], 2.2, (0, wy, 1.0))
    for x in (-WARD_X, WARD_X):
        for y in WARD_Y:
            if (x, y) != CARRION_BED:
                Wb = bed((x, -1.95 if x > 0 and y == -1.6 else y), -math.pi / 2 if x > 0 else math.pi / 2, made=not patients)
                if patients:
                    i = int(3 * x + 7 * y) % 4
                    mesh("sleeper", *egg(Wb((0, 0.62, 0.80)), (0.11, 0.11, 0.12)), clay(f"sleeperskin{i}", ((0.55, 0.36, 0.24), (0.66, 0.46, 0.32), (0.42, 0.27, 0.17), (0.60, 0.42, 0.28))[i], 0.8, 0.05))
                    mesh("sleeperhair", *egg(Wb((0, 0.68, 0.84)), (0.115, 0.10, 0.10)), clay(f"sleeperhair{i}", ((0.05, 0.04, 0.03), (0.30, 0.28, 0.26), (0.10, 0.06, 0.03), (0.55, 0.55, 0.52))[i], 0.9, 0.05))
    lamp("AREA", (0, -3.5, 2.2), {"day": 40, "night": 8, "morning": 30}[mood], (0.9, 0.85, 0.8), 3.0, (0, 1, 1.2))
    if mood != "night":  # warm sun raking in from the right-hand windows, more contrast, half a stop down
        lamp("AREA", (2.1, 0.5, 3.4), 420 if mood == "day" else 380, (1.0, 0.84, 0.62), 2.5, (-0.6, 0.2, 0.4))
        S.view_settings.exposure = -0.45
        try:
            S.view_settings.look = "AgX - High Contrast"
        except TypeError:
            pass


def teardrop(B):
    """The lamp flame: a small hot teardrop whose base is at B, narrowing to a point at the top."""
    B = A(B, float)
    fv, ff = egg(B, (0.013, 0.013, 0.030))
    fq = A(fv)
    up = np.clip((fq[:, 2] - B[2]) / 0.030, 0, 1)
    fq[:, :2] = B[:2] + (fq[:, :2] - B[:2]) * (1 - 0.8 * up[:, None])
    fm = glow((1.0, 0.33, 0.04), 14.0)
    fb = next(x for x in fm.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    fb.inputs["Specular IOR Level"].default_value, fb.inputs["Roughness"].default_value = 0.0, 1.0  # the lamp light sits just above it: no white sheen
    return mesh("flame", fq, ff, fm)


def table_lamp(c, k=1.0, drop=False):
    """A small bedside table with an oil lamp (lit when k > 0; k=None: the bare table)."""
    c = A(c, float)
    tw = wood("bedtable", (0.24, 0.12, 0.05))
    box(c + (0, 0, 0.66), (0.42, 0.38, 0.04), tw, 0.015)
    box(c + (0, 0, 0.32), (0.38, 0.34, 0.62), tw, 0.02)
    if k is None:
        return
    brass = clay("brass", (0.62, 0.40, 0.10), 0.35, 0.05)
    mesh("lampfoot", *egg(c + (0.06, 0.05, 0.71), (0.06, 0.06, 0.03)), brass)
    mesh("lampbody", *egg(c + (0.06, 0.05, 0.78), (0.05, 0.05, 0.06)), brass)
    if k and drop:  # drop=True: the small teardrop flame of the lamplit room instead of a glowing chimney
        teardrop(c + (0.06, 0.05, 0.86))
    else:
        mesh("chimney", *egg(c + (0.06, 0.05, 0.90), (0.030, 0.030, 0.08)), glow((1.0, 0.62, 0.25), 2.5 * k) if k else clay("glass", (0.6, 0.6, 0.55), 0.2, 0.0))
    if k:
        lamp("POINT", tuple(c + (0.06, 0.05, 0.94)), 70 * k, (1.0, 0.62, 0.30), 0.30)


def in_bed(p, t, W, yaw, sd, **kw):
    """Sitting up against the pillow under the blanket (as the accelerator patient)."""
    kw.setdefault("lean", (-0.16, 0))
    kw.setdefault("poles", {"L": (0.9, 0.1, -0.4), "R": (-0.9, 0.1, -0.4)})
    kw.setdefault("down", {"L": (0.25, 0, 1), "R": (-0.25, 0, 1)})  # hands lying on the blanket
    at = W((0, 0.42, 0))
    return play(p, t, (at[0], at[1], -0.10), yaw, sd, **kw)


def yellowing(p):
    """Returns set(k): his skin (face and hands) moves from its own brown to a natural straw tone, k from 0 to 1."""
    ramp = next(n for n in p.skin.node_tree.nodes if n.type == "VALTORGB")
    c0 = [A(e.color[:3]) for e in ramp.color_ramp.elements]
    straw = A([0.50, 0.36, 0.13])

    def set_(k):
        k *= 0.55  # a slow natural straw tone over his own brown, never lemon
        for e, c in zip(ramp.color_ramp.elements, c0):
            e.color = (*(c * (1 - k) + straw * (c.mean() / c0[1].mean()) * k), 1)
    return set_


def drape(W):
    """The sheet turned down over the blanket's edge, just in front of his waist: a clean fold that touches no part of him."""
    VV, a, b = [], 25, 7
    for i in range(a):
        for j in range(b):
            u, w = -1 + 2 * i / (a - 1), j / (b - 1)
            legs = 0.17 * math.exp(-((abs(u) - 0.33) / 0.24) ** 2) + 0.05  # as the blanket in bed()
            VV.append(W((u * 0.60, 0.20 - 0.17 * w, 0.655 + 0.012 * math.sin(math.pi * w) + legs * (1 - abs(u) ** 6) - 0.30 * max(0, abs(u) - 0.86) / 0.14)))
    F = [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]
    m = mesh("drape", VV, F, clay("turndown", (0.70, 0.69, 0.64), 0.9, 0.10))
    m.modifiers.new("s", "SOLIDIFY").thickness = 0.03
    return m


def brow_cloth(p):
    """A folded wet cloth shaped on his own forehead: it lies over the skin and the hair, above the brows. Fixed to his head."""
    from mathutils.bvhtree import BVHTree
    skull = BVHTree.FromPolygons([tuple(v) for v in p.H.at({}, 0.0, (0, 0))], [tuple(q.vertices) for q in p.head.data.polygons])
    LO, HI, SPAN, a, b = 0.053, 0.093, 0.95, 25, 6  # head units: from just above the brows to the hairline
    D = np.zeros((a, b))
    height = lambda i, j: 0.5 + (j / (b - 1) - 0.5) * (1 - 0.35 * (2 * i / (a - 1) - 1) ** 2)  # a little narrower towards the ends  # noqa: E731
    for i in range(a):
        g = SPAN * (2 * i / (a - 1) - 1)
        for j in range(b):
            d = V((math.sin(g), math.cos(g), 0.0))
            hit = skull.ray_cast(d * 0.5 + V((0, 0, (LO + (HI - LO) * height(i, j)) * SIZE)), -d)[3]
            D[i, j] = 0.5 - hit
    D = np.maximum(D, D.max(1, keepdims=True) - 0.022)  # follows the forehead and the hair, without folding back under itself
    P_ = np.pad(D, ((1, 1), (0, 0)), "edge")
    D = np.maximum(D, (P_[:-2] + P_[1:-1] + P_[2:]) / 3) + 0.004
    VV = []
    for lift in (0.0, 0.013):
        for i in range(a):
            g = SPAN * (2 * i / (a - 1) - 1)
            for j in range(b):
                rim = 1 - 0.65 * max(abs(2 * i / (a - 1) - 1) ** 6, abs(2 * j / (b - 1) - 1) ** 4)  # thin at the hems
                d = D[i, j] + lift * rim
                VV.append((d * math.sin(g), d * math.cos(g), (LO + (HI - LO) * height(i, j)) * SIZE + 0.0035 * math.sin(5.3 * g + 2.0 * j / b)))
    q, n = (lambda i, j, k: k * a * b + i * b + j), a * b  # noqa: F841
    F = [(q(i, j, 1), q(i + 1, j, 1), q(i + 1, j + 1, 1), q(i, j + 1, 1)) for i in range(a - 1) for j in range(b - 1)]
    F += [(q(i, j, 0), q(i, j + 1, 0), q(i + 1, j + 1, 0), q(i + 1, j, 0)) for i in range(a - 1) for j in range(b - 1)]
    for i in range(a - 1):
        F += [(q(i, 0, 0), q(i + 1, 0, 0), q(i + 1, 0, 1), q(i, 0, 1)), (q(i, b - 1, 1), q(i + 1, b - 1, 1), q(i + 1, b - 1, 0), q(i, b - 1, 0))]
    for j in range(b - 1):
        F += [(q(0, j, 1), q(0, j + 1, 1), q(0, j + 1, 0), q(0, j, 0)), (q(a - 1, j, 0), q(a - 1, j + 1, 0), q(a - 1, j + 1, 1), q(a - 1, j, 1))]
    m = mesh("wetcloth", VV, F, clay("wetcloth", (0.80, 0.80, 0.76), 0.9, 0.05))
    m["V"] = 0
    m.modifiers.new("s", "SUBSURF").render_levels = 1
    p.extra.append((m, None))
    m["front"] = (a // 2) * b + b // 2 + n
    return m


def on_brow(cloth):
    """The middle of the cloth's outer face, in the world, where it lies on his forehead."""
    return A(cloth.data.vertices[cloth["front"]].co[:])


def shot_09():
    """In bed, blanket to the chin, shivering. Friend 1 lays a cloth on his forehead. From 3.0 his face and hands slowly turn
    straw yellow; Friend 1 notices and leans back."""
    ward("night")
    Y = -math.pi / 2
    W = bed(CARRION_BED, Y, made=False)
    drape(W)
    table_lamp((WARD_X + 0.48, -1.06, 0))
    lamp("AREA", (0.2, 0.9, 1.8), 30, (0.95, 0.75, 0.55), 1.5, (1.9, -0.1, 1.1))  # soft fill from the aisle: faces, no hard shadows
    him, f1 = carrion(night=True), friend(1)
    tint = yellowing(him)
    P1 = A([WARD_X + 0.17, -0.74, 0])
    Y1 = toward(P1, W((0, 0.42, 0)))
    cloth = brow_cloth(him)
    cam = camera((0.55, 0.55, 1.80), (1.86, -0.18, 1.00), 30, 2.4, (1.85, -0.3, 1.1))
    p0 = cam.location.copy()
    start = world_of_at(P1, Y1, f1.size, (0.24, -0.24, 1.16))

    def frame(t):
        tint(float(keys(t, (3.0, 0.0), (4.7, 1.0))))
        # chills as acting, not a buzz: shoulders hunch, the blanket is pulled up once, then one slow shudder
        pull = float(keys(t, (0.15, 0.0), (0.75, 1.0)))
        shudder = float(keys(t, (2.2, 0.0), (2.55, 1.0), (2.95, -0.5), (3.4, 0.0)))
        in_bed(him, t, W, Y, 1.0, lean=((0.15, (-0.16, 0)), (0.75, (-0.10, 0))), head=A([0.15, 0.02, 0.0]) + A([0.0, -0.03 * pull, 0.05 * shudder]),
               face=dict(spent=0.6, dread=0.35, strain=((0.15, 0.0), (0.6, 0.4), (1.6, 0.15))), gaze=((0, (0.4, 0.0)), (1.0, (0.6, 0.3)), (2.0, (0.2, 0.0))),
               L=(0.15, -0.34, 1.02), R=(-0.15, -0.34, 1.02))  # hands resting on the turned-down sheet, clear of each other
        on_head = on_brow(cloth)
        placed = t >= 1.55  # he lets go only after his hand has settled on the brow
        out = rz(Y + 0.15) @ A([0, -1.0, 0.0])  # straight out from his forehead
        c = keys(t, (0.2, start), (0.85, on_head + out * 0.12), (1.3, on_head), (1.6, on_head), (2.0, on_head + out * 0.12))  # in from the front, never past his face; then the hand draws back the same way
        fing = unit_(rz(Y1) @ A([0.10, -1.0, 0.25]))
        reach = frame_of(f1, P1, Y1, c + out * 0.022 - fing * 0.035)  # the palm on the cloth's outer face
        away = float(keys(t, (1.95, 0), (2.6, 1)))
        h1 = play(f1, t, P1, Y1, 2.0, palm={"L": (tuple(rz(Y1).T @ -out), (0.10, -1.0, 0.25), "relaxed")} if t < 2.2 else None,
             L=tuple(reach * (1 - away) + A(IDLE["L"]) * away), R=tuple(IDLE["R"]), poles={"L": (0.25, -0.1, -1.0), "R": (-0.9, 0.30, -0.45)},
             lean=((0.3, (0.10, 0)), (1.1, (0.24, 0)), (1.6, (0.22, 0)), (2.1, (0.10, 0)), (3.6, (0.10, 0)), (4.3, (-0.06, 0))),
             head=((0, (0.0, -0.30, 0)), (3.4, (0.0, -0.32, 0)), (4.2, (0.08, -0.12, 0.10))), gaze=(0, -0.6),
             face=dict(focus=((0, 0.7), (3.5, 0.6), (4.1, 0.0)), plead=0.25, awe=((3.5, 0.0), (4.1, 0.6)), fear=((3.6, 0.0), (4.3, 0.45))))
        cloth.location = V((0, 0, 0)) if placed else V(tuple(world_of(f1, h1["L"]) - world_of(f1, reach) + c - on_head))  # in his hand until it is on the forehead
    return frame  # camera locked


def group(parts, name="group"):
    """Parent loose meshes to one empty so they move as a single prop."""
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in parts:
        o.parent = e
    return e


def pen(quill=False):
    """A dip pen: a dark holder with a steel nib, along +z from its end; quill adds a pale feather past the end."""
    return [mesh("pen", *capsule((0, 0, 0), (0, 0, 0.12), 0.006, 0.005, 10, 3), clay("penholder", (0.08, 0.05, 0.03), 0.5, 0.05)),
            mesh("nib", *capsule((0, 0, 0.12), (0, 0, 0.145), 0.004, 0.001, 10, 3), clay("steel", (0.62, 0.66, 0.70), 0.3, 0.05))] + \
        ([mesh("quill", *egg((0, 0, -0.05), (0.008, 0.022, 0.085)), clay("feather", (0.86, 0.82, 0.72), 0.8, 0.3))] if quill else [])  # a pale feather past his fist, so the pen reads


def rot_to(o, yaw, pitch):
    """Point an object's local -y along yaw (as actors) and tip it by pitch about its own x."""
    o.rotation_mode = "YXZ"  # tipped about its own x first, then turned
    o.rotation_euler = (pitch, 0, yaw)


def page_axes(pitch):
    """The writer's page in his own frame: columns = along the line (his right), up the page, off the page. pitch < 0 raises the far edge, as in rot_to."""
    c, s = math.cos(pitch), math.sin(-pitch)
    return np.column_stack([(-1, 0, 0), (0, -c, s), (0, s, c)])


def shot_10():
    """He tries to write in bed; the pen slips from his fingers. Friend 1 catches the notebook as it slides, nods, and writes."""
    ward("night")
    Y = -math.pi / 2
    W = bed(CARRION_BED, Y, made=False)
    drape(W)
    table_lamp((WARD_X + 0.48, -1.06, 0))
    lamp("AREA", (0.2, 0.9, 1.8), 30, (0.95, 0.75, 0.55), 1.5, (1.9, -0.1, 1.1))
    him, f1 = carrion(night=True), friend(1)
    yellowing(him)(1.0)
    P1 = A([WARD_X + 0.17, -0.74, 0])
    Y1 = toward(P1, W((0, 0.42, 0)))
    cloth = brow_cloth(him)
    Yb = Y + (Y1 - Y + math.pi) % math.tau - math.pi  # his facing, the short way round from the bed's
    book = group(notebook((0, 0, 0)), "book")
    his_pen, f1_pen = pen(quill=True), pen()  # the feather makes his pen read past his fist
    cam = camera((0.55, 0.50, 1.75), (1.88, -0.24, 1.02), 28, 2.4, (1.85, -0.25, 1.05))
    p0 = cam.location.copy()
    SLIP, CATCH = 1.5, 2.1

    def frame(t):
        # him: notebook on the blanket at his chest, pen in his right hand; the hand jerks, the pen drops
        jerk = A([0, 0.02, -0.05]) * float(keys(t, (SLIP - 0.05, 0), (SLIP + 0.1, 1)))
        tremble = A([0.0, 0.0, 0.0])  # no buzz: his weakness reads in the face and the slip
        page_ = page_axes(-0.6)
        nib = A([0.0, -0.37, 1.12]) + page_ @ A([0.045, -0.01, 0.020])  # resting on the right-hand page, not writing
        wrist = nib + jerk + page_ @ (pen_hand()[3] * WRITE_K)
        drop = float(keys(t, (SLIP + 0.1, 0), (SLIP + 0.55, 1)))
        in_bed(him, t, W, Y, 1.0, head=((0, (0.0, -0.30, 0)), (SLIP, (0.0, -0.35, 0)), (CATCH, (0.35, 0.0, 0.05)), (3.0, (0.25, -0.05, 0.08))),
               face=dict(spent=0.7, focus=((0, 0.6), (SLIP, 0.5), (SLIP + 0.3, 0.0)), dread=((SLIP, 0.1), (SLIP + 0.3, 0.5)), plead=((CATCH, 0.0), (3.0, 0.5))),
               gaze=((0, (0.0, -0.8)), (SLIP + 0.2, (0.3, -0.6)), (CATCH + 0.2, (0.6, 0.0))),
               L=keys(t, (0, (0.15, -0.35, 1.12)), (SLIP + 0.1, (0.15, -0.35, 1.12)), (SLIP + 0.35, (0.29, -0.17, 1.02))),
               write={"R": (nib + tremble + jerk, page_)} if t < SLIP + 0.1 else None,
               R=tuple(wrist + (A([-0.16, -0.34, 1.02]) - wrist) * drop + A([-0.13, 0.0, 0.05]) * math.sin(math.pi * drop)))  # then the empty hand sinks to the blanket, round the side of the notebook
        page = world_of(him, (0.0, -0.37, 1.12))  # where the notebook rests on the blanket at his chest
        f1_read = world_of_at(P1, Y1, f1.size, (0.0, -0.30, 1.05))
        slide = float(keys(t, (CATCH, 0), (2.85, 1)))  # it lies there until Friend 1 has hold of its near end, then goes up with his hand
        book.location = V(tuple(page + (f1_read - page) * slide + A([0, 0, 0.07 * math.sin(math.pi * slide)])))
        yb, pb = Y + (Yb - Y) * slide, -0.6 + 0.05 * slide  # far edge raised: the page faces the reader's eyes
        rot_to(book, yb, pb)
        # his pen: in his fingers, then falling onto the blanket
        if t < SLIP + 0.1:
            tip = world_of(him, nib + tremble + jerk)
            d = -rz(Y) @ page_ @ pen_hand()[2]  # end to nib
        else:
            u = float(keys(t, (SLIP + 0.1, 0), (SLIP + 0.5, 1)))
            j1 = A([0, 0.02, -0.05])  # where the jerk left it
            tip = world_of(him, (nib + j1) * (1 - u) + A([-0.03, -0.42, 1.025]) * u + A([0, 0, 0.04 * math.sin(math.pi * u)]))  # drops from his fingers to the blanket
            d = unit_(rz(Y) @ (-page_ @ pen_hand()[2] * (1 - u) + A([1.0, 0.6, 0.05]) * u))  # and tips over to lie flat
        hold_all(his_pen, tip - d * 0.145, d)
        # Friend 1: steps in to catch with both hands, straightens, nods, writes
        book_w = A(book.location[:])
        reach = frame_of(f1, P1, Y1, book_w)
        page1 = page_axes(-0.55)
        fnib = frame_of(f1, P1, Y1, f1_read + rz(Y1) @ page1 @ A([0.045, -0.01, 0.022]))  # the pen held to the page, still
        ax_b = rz(yb - Y1) @ page_axes(pb)  # the book as he holds it: his left thumb over its near end, nothing through the pages
        gl = reach + ax_b @ A([-0.185, -0.02, -0.036])
        turn = float(keys(t, (2.75, 0), (3.35, 1)))  # his pen comes up from his side, over the page, and is set down on it
        pen_ax = page_axes(0.3 - 0.85 * turn)  # the pen waits before his waist (the wall is at his elbow), then tips onto the page
        nib1 = A([-0.12, -0.36, 0.86]) * (1 - turn) + fnib * turn + A([0, -0.02, 0.12]) * math.sin(math.pi * turn)
        play(f1, t, P1, Y1, 2.0, lean=((0, (0.08, 0)), (SLIP, (0.08, 0)), (CATCH - 0.1, (0.26, 0)), (2.8, (0.10, 0))), poles={"L": (0.9, 0.2, -0.6), "R": (-0.35, 0.6, -0.7)},
             L=((SLIP, (0.25, -0.20, 0.80)), (CATCH - 0.1, tuple(gl))) if t < CATCH else tuple(gl),
             palm={"L": (ax_b @ A([0, 0, 1.0]), ax_b @ A([1.0, 0.15, 0]), "hold")} if t > SLIP else None,
             write={"R": (nib1, pen_ax)},
             head=((0, (0.0, -0.20, 0)), (CATCH, (0.0, -0.40, 0)), (2.85, (0.0, -0.10, 0)), (3.0, (0.0, -0.30, 0)), (3.15, (0.0, -0.10, 0)), (3.3, (0.0, -0.40, 0))),
             gaze=((0, (0, -0.5)), (2.6, (-0.4, -0.1)), (3.3, (0, -0.8))), face=dict(focus=((0, 0.5), (CATCH, 0.8)), plead=0.3, grief=((2.6, 0.0), (3.0, 0.3))))
        d1 = -rz(Y1) @ pen_ax @ pen_hand()[2]
        hold_all(f1_pen, world_of(f1, nib1) - d1 * 0.145, d1)
    return frame  # camera locked


def shot_11():
    """Friend 1 stops writing and looks up at Carrión: realisation. Push in on the friend's face, Carrión soft in the foreground."""
    ward("night")
    lamp("AREA", (1.2, -4.6, 2.6), 45, (1.0, 0.72, 0.45), 3.0, (1.2, -5.4, 1.4))  # a dim warm wash on the far wall: no black void behind him
    Y = -math.pi / 2
    W = bed(CARRION_BED, Y, made=False)
    drape(W)
    table_lamp((WARD_X + 0.48, -1.06, 0))
    lamp("AREA", (1.2, 0.9, 1.7), 35, (0.95, 0.75, 0.55), 1.5, (1.7, -0.7, 1.4))  # fill on the friend's face
    him, f1 = carrion(night=True), friend(1)
    yellowing(him)(1.0)
    P1 = A([WARD_X + 0.17, -0.74, 0])
    Y1 = toward(P1, W((0, 0.42, 0)))
    cloth = brow_cloth(him)
    book = group(notebook((0, 0, 0)), "book")
    f1_pen = pen()
    face1 = world_of_at(P1, Y1, f1.size, (0, 0, 1.45))
    p0 = V((1.64, 0.58, 1.42))  # just past his head, on the aisle side: it stays a soft shape at the frame's edge
    cam = camera(tuple(p0), tuple(face1), 42, 2.0, tuple(face1))
    LOOK = 0.75

    def frame(t):
        in_bed(him, t, W, Y, 1.0, head=((0, (0.30, 0.05, 0.08)), (2.0, (0.25, 0.00, 0.10))), face=dict(spent=0.8, shut=0.5), L=(0.15, -0.34, 1.02), R=(-0.15, -0.34, 1.02))
        read = world_of_at(P1, Y1, f1.size, (0.0, -0.30, 1.05)) + A([0, 0, -0.04 * float(keys(t, (LOOK, 0), (LOOK + 0.5, 1)))])
        book.location = V(tuple(read))
        tip_ = -0.55 + 0.2 * float(keys(t, (LOOK, 0), (LOOK + 0.5, 1)))
        rot_to(book, Y1, tip_)
        page1 = page_axes(tip_)
        wnib = read + rz(Y1) @ page1 @ A([0.045, -0.01, 0.020])  # no writing: the pen rests still on the page from frame 0
        play(f1, t, P1, Y1, 2.0, lean=((0, (0.10, 0)), (LOOK, (0.10, 0)), (LOOK + 0.6, (-0.04, 0))),
             L=tuple(frame_of(f1, P1, Y1, read) + page1 @ A([-0.185, -0.02, -0.036])), palm={"L": (page1 @ A([0, 0, 1.0]), page1 @ A([1.0, 0.15, 0]), "hold")},  # his left under the book, the thumb over its edge
             poles={"L": (0.9, 0.30, -0.45), "R": (-0.8, 0.9, -0.5)},
             write={"R": (frame_of(f1, P1, Y1, wnib), page1)},
             head=((0, (0.0, -0.40, 0)), (LOOK, (0.0, -0.40, 0)), (LOOK + 0.45, (0.10, -0.06, 0.0)), (2.4, (0.12, -0.08, 0.04))),
             gaze=((0, (0, -0.8)), (LOOK - 0.1, (0, -0.8)), (LOOK + 0.15, (0.5, -0.1)), (2.0, (0.5, -0.1))),
             face=dict(focus=((0, 0.7), (LOOK, 0.6), (LOOK + 0.3, 0.0)), awe=((LOOK, 0.0), (LOOK + 0.4, 0.7), (2.2, 0.5)), dread=((LOOK + 0.3, 0.0), (1.6, 0.6)), grief=((1.6, 0.0), (2.8, 0.35))))
        d1 = -rz(Y1) @ page1 @ pen_hand()[2]
        hold_all(f1_pen, wnib - d1 * 0.145, d1)
    return frame  # camera locked: his look up carries the shot


def apparatus(name="apparatus"):
    """The 1885 transfusion kit on a steel tray: a glass bottle, a rubber tube and a glass bowl. Built at the origin, moved as one."""
    glass, steel = clay("apglass", (0.66, 0.78, 0.76), 0.12, 0.0), clay("tray", (0.55, 0.56, 0.56), 0.35, 0.04)
    parts = [box((0, 0, 0.012), (0.40, 0.26, 0.024), steel, 0.01),
             mesh("bottle", *egg((-0.09, 0.02, 0.14), (0.055, 0.055, 0.12)), glass),
             mesh("neck", *egg((-0.09, 0.02, 0.275), (0.022, 0.022, 0.035)), glass),
             tube([(-0.09 + 0.18 * u, 0.02 - 0.08 * math.sin(u * math.pi / 2), 0.297 + 0.10 * u - 0.33 * u * u) for u in np.linspace(0, 1, 14)], 0.008, clay("rubber", (0.32, 0.16, 0.08), 0.6, 0.05)),
             mesh("bowl", *egg((0.09, -0.06, 0.045), (0.07, 0.07, 0.03)), glass)]
    return group(parts, name)


def shot_02():
    """The ward by day. Carrion stands beside the one empty, made bed, waist up, a closed notebook held flat against his chest under
    his hand. He looks down at it, up to us on his name (local 1.28 s), holds, then looks down at the empty bed. Camera locked."""
    ward("day", patients=True)
    bed(CARRION_BED, -math.pi / 2, made=True, used=False)
    him = carrion()
    book = group(notebook((0, 0, 0), open_=False), "book")
    H = A([0.30, 0.30, 0])
    feet0 = stance(H, 0.0, him.size)
    camera((0.18, -1.05, 1.42), (0.34, 0.30, 1.22), 38, 3.0, (0.30, 0.30, 1.40))
    lamp("AREA", (0.15, -0.95, 1.55), 22, (1.0, 0.90, 0.78), 1.4, look=(0.30, 0.30, 1.40))  # soft front fill: his skin as light as in 01a and 17
    chest = A([0.02, -0.17, 1.10])  # the book's centre on his chest, in his own frame

    def frame(t):
        play(him, t, H, 0.0, 1.0, feet=feet0, R=(-0.02, -0.22, 1.10), L=tuple(IDLE["L"]),
             palm={"R": ((0.0, -1.0, 0.0), (0.6, 0.0, 0.8))},  # flat over the cover, fingers up and across
             head=((0, (0.0, -0.36, 0)), (1.0, (0.0, -0.36, 0)), (1.40, (0.0, 0.02, 0)), (2.75, (0.0, 0.02, 0)), (3.30, (0.62, -0.28, 0.04))),
             gaze=((0, (0.0, -0.7)), (1.0, (0.0, -0.7)), (1.35, (0.0, 0.0)), (2.75, (0.0, 0.0)), (3.25, (0.6, -0.5))),
             face=dict(plead=((0, 0.30), (1.1, 0.15)), grief=((2.9, 0.0), (3.5, 0.35)), dread=((3.0, 0.0), (3.6, 0.2)), shut=((2.10, 0.0), (2.17, 0.9), (2.26, 0.0))))  # calm, thoughtful brows
        rot_to(book, 0.0, math.pi / 2)  # upright against his chest, cover facing out
        book.location = V(tuple(world_of(him, chest)))
    return frame

def screen(c, yaw, n=3, w=0.40, h=1.55):
    """A folding ward screen: wooden frames with pale cloth, panels zig-zagged; centred at c, facing along yaw."""
    c, fr, cl = A(c, float), wood("screenframe", (0.26, 0.15, 0.07)), clay("screencloth", (0.78, 0.74, 0.62), 0.95, 0.10)
    for i in range(n):
        u = (i - (n - 1) / 2) * w * 0.96
        a = yaw + (0.35 if i % 2 else -0.35)
        q = c + rz(yaw) @ A([u, 0.04 * (i % 2), 0])
        box(q + (0, 0, 0.10 + h / 2), (w, 0.012, h - 0.10), cl, 0.005, (0, 0, a))
        for x in (-w / 2, w / 2):
            box(q + rz(a) @ A([x, 0, 0]) + (0, 0, 0.05 + h / 2), (0.035, 0.035, h + 0.10), fr, 0.01, (0, 0, a))
        box(q + (0, 0, 0.10 + h), (w, 0.035, 0.035), fr, 0.01, (0, 0, a))


def shot_06():
    """The ward by lamplight. Carrion stands at the lamp beside the folding screen (the patient hidden behind it), a small lancet held
    carefully; he lifts it into the light, looks at it, breathes out. No walking; camera locked."""
    ward("night", patients=True)
    bed(CARRION_BED, -math.pi / 2, made=True, used=False)
    screen((-0.50, 1.84, 0), math.pi / 2)  # clear of the bed's foot rail and of his coat
    L0 = A([0.12, 0.80, 0])
    table_lamp(L0, 1.2, drop=True)
    lamp("AREA", (0.9, -0.6, 1.7), 18, (1.0, 0.75, 0.5), 1.5, (-0.1, 0.9, 1.2))  # a little warm fill on his face from the room
    him, tool = carrion(), lancet()
    for o in tool:
        o.scale = (1.6, 1.6, 1.6)  # read at phone size; still small in his hand
    at, yaw = A([-0.36, 0.80, 0]), math.pi / 2  # in the aisle at the table, between two beds and touching neither
    cam = camera((0.74, -0.10, 1.30), (-0.10, 0.80, 1.12), 30, 2.8, (-0.30, 0.80, 1.42))  # waist up, his face in the upper third, the lancet and the lamp in view
    p0 = cam.location.copy()

    def frame(t):
        lift = float(keys(t, (2.4, 0), (3.2, 1)))
        out = float(keys(t, (3.9, 0), (4.6, 1), (5.4, 0.6)))  # the long breath out
        hand = A([-0.10, -0.28, 1.02]) * (1 - lift) + A([-0.04, -0.40, 1.08]) * lift  # held out into the lamplight at chest height, well below his face
        ax = (0.25, -0.35, 0.90)
        play(him, t, at, yaw, 1.0, grip={"R": (hand, ax)}, L=(0.18, -0.21, 0.96),
             lean=((0, (0.05, 0)), (3.9, (0.02, 0)), (4.6, (0.10, 0))),
             head=((0, (0.0, -0.30, 0)), (1.6, (0.0, -0.25, 0)), (2.5, (-0.08, -0.30, 0)), (3.3, (-0.05, -0.38, 0)), (4.4, (0.0, -0.20, 0)), (5.4, (0.0, -0.12, 0))),
             gaze=((0, (0, -0.7)), (2.4, (0, -0.6)), (3.1, (0.0, -0.7)), (4.3, (0, -0.4))),
             face=dict(focus=((0, 0.8), (3.9, 0.6), (4.4, 0.2)), dread=((2.9, 0.0), (3.6, 0.35), (4.6, 0.10)), shut=((4.0, 0.0), (4.5, 0.6), (5.2, 0.1))))
        d = unit_(rz(yaw) @ A(ax))
        hold_all(tool, world_of(him, hand) - d * 0.03, d)
    return frame


def shot_08():
    """Writing by lamplight, a top-down insert: the page upright, filling most of the width, in the upper two thirds; only his
    right hand, cuff and pen come in from the lower right. The ink line grows behind the nib, left to right, along one ruled line
    below the lines already written. Camera locked."""
    H, Y = A([0.0, 0.24, 0]), math.pi / 2  # facing the table (+x); his right is -y
    lamproom(stool=(-0.02, 0.24), lampat=(0.70, 0.46), book=False, lampw=45)  # the lamp a hand's length away: turned down, his skin keeps its light brown
    page, yb = A([0.47, 0.20, 0.775]), -math.pi / 2  # page top away from him (+x, up on screen), lines running to his right (-y, right on screen)
    notebook(tuple(page), yb)
    him, nib = carrion(), pen()  # no feather: it would stick out past the close-up hand
    x0, x1, row = 0.071 - 0.058, 0.071 + 0.058, -0.080  # the right-hand page: the next ruled line, below the written ones
    line = lambda u: page + rz(yb) @ A([x0 + (x1 - x0) * u, row, 0.0205])  # noqa: E731
    n = 240  # the wet ink: a strip along the line, revealed from the left as the nib passes
    rng = np.random.default_rng(1885)  # fixed: the same handwriting every run
    marks, q = [], 0.0  # letters of uneven width and height, in words with small gaps
    while q < 1.0:
        for _ in range(int(rng.integers(3, 7))):
            w = float(rng.uniform(0.045, 0.085))
            marks.append((q, q + w, float(rng.uniform(0.0008, 0.0022)), True))
            q += w
        marks.append((q, q + float(rng.uniform(0.035, 0.05)), 0.0, False))  # a word gap
        q = marks[-1][1]
    def hand_at(q):
        for a, b_, h, ink_ in marks:
            if a <= q < b_:
                return h * math.sin(math.pi * (q - a) / (b_ - a)) * (1 if int(a * 97) % 2 else -1), ink_
        return 0.0, False
    VV = []
    for k in range(n):
        q = k / (n - 1)
        wig, on = hand_at(q)
        half = 0.0012 if on else 0.0  # no ink in a word gap
        VV += [(q, wig - half, 0.0), (q, wig + half, 0.0)]
    ink = mesh("wetink", VV, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n - 1)], clay("ink", (0.18, 0.08, 0.04), 0.7, 0.1))
    INK = np.array(VV, dtype=float)
    ink.location, ink.rotation_euler = V(tuple(line(0.0) + A([0, 0, 0.0005]))), (0, 0, yb)
    cam = camera((0.438, 0.129, 1.24), (0.438, 0.129, 0.0), 50, 16.0, tuple(line(0.5)))  # f/16: the whole hand in focus
    cam.rotation_euler = (0.0, 0.0, -math.pi / 2)  # straight down, +x (the page top) up on screen
    cam.data.dof.focus_distance = 1.24 - 0.80
    feet0 = stance(H, Y, him.size)
    HV, HF, d, wr = pen_hand()  # the writer's frame: x along the line (right on screen), y up the page, z off it, nib at 0
    hand = mesh("penhand", HV, HF, him.skin)  # his own light-brown skin
    hand.data.attributes["rest"].data.foreach_set("vector", (HV * 1.25).astype(np.float32).ravel())  # seen close up, so smaller marks
    out = A([0.386, -0.918, 0.092])  # from the wrist out of frame, to the lower right
    cuff = mesh("cuff", *fuse([capsule(wr + out * 0.030, wr + out * 0.050, 0.050, 0.052)], 0.006, 4), clay("cuffw", (0.80, 0.78, 0.72), 0.8, 0.4))
    sleeve = mesh("sleeve", *fuse([capsule(wr + out * 0.045, wr + out * 0.60, 0.054, 0.080)], 0.006, 4), clay("sleevec", COAT, 0.8, 0.15))
    w = rz(yb) @ d  # the pen, nib to end, in the room

    def frame(t):
        u = float(np.clip(t / 2.2, 0.0, 1.0))  # one steady line over the whole shot, no jump back
        tip = line(u) + rz(yb) @ A([0.0, hand_at(u)[0], 0.0]) + A([0, 0, 0.0 if hand_at(u)[1] else 0.002])  # on the ink's own line, lifted a hair across a word gap
        play(him, t, H, Y, 1.0, crouch=SIT, feet=feet0, lean=(0.08, 0), R=(-0.20, -0.10, 0.95),  # his own right hand stays below the frame; the close-up hand writes
             L=(0.20, -0.20, 1.06), head=(0.10, -0.20, 0), gaze=(-0.2, -0.9), face=dict(focus=0.9))
        for o in (hand, cuff, sleeve):
            o.location, o.rotation_euler, o.scale = V(tuple(tip)), (0, 0, yb), (0.85, 0.85, 0.85)  # scaled about the nib: the pinch stays on the pen
        hold_all(nib, tip + w * 0.145, -w)
        wet = INK.copy()  # the ink stays where it was written: only the part the nib has not reached yet is folded away under it
        wet[INK[:, 0] > u] = (u, hand_at(u)[0], 0.0)
        ink.data.vertices.foreach_set("co", (wet * (x1 - x0, 1.0, 1.0)).astype(np.float32).ravel())
        ink.data.update()
    return frame


def shot_17():
    """The 1885 room. Carrion behind the table, forearms resting on it, hands loosely closed; the lancet lies between him and us.
    He looks at us, glances down at the lancet, slowly back up into the lens with a small lift of the brows, and holds there,
    breathing and blinking (the follow card covers the middle from 2.45 s)."""
    H, Y = A([0.56, 0.88, 0]), 0.0  # behind the table, facing us
    lamproom(stool=(0.56, 0.98), lampat=(0.78, 0.40), book=False, lampw=18)  # the lamp at the frame's right edge, its flame in shot; turned down, it is this near his face
    him, tool = carrion(), lancet()
    hold_all(tool, A([0.36, 0.14, 0.779]), unit_(A([0.80, 0.42, 0.0])))  # lying on the table between him and us, near the lens, the blade pointing in towards him
    for o in tool:
        o.scale = (1.8, 1.8, 1.8)
    cam = camera((0.52, -0.42, 1.14), (0.55, 0.60, 0.94), 40, 7.0, (0.50, 0.55, 1.05))  # close and low: his face large in the top third, the lancet big below; deep focus keeps both readable
    p0 = cam.location.copy()
    feet0 = stance(H, Y, him.size)

    def frame(t):
        breath = 0.003 * math.sin(math.tau * t / 3.2)  # a breath: about 2 px at full size
        play(him, t, H, Y, 1.0, crouch=SIT, feet=feet0, R=(-0.135, -0.35, 1.115), poles={"L": (0.5, 0.4, 0.15), "R": (-0.5, 0.4, 0.15)}, L=(0.135, -0.35, 1.115), down={"L": (0, 0, 1), "R": (0, 0, 1)}, lean=(0.14 + breath, 0),  # forearms and palms on the table
             head=((0, (0.0, 0.02, 0)), (1.5, (0.0, 0.02, 0)), (1.9, (0.0, -0.22, 0)), (2.3, (0.0, -0.22, 0)), (3.0, (0.0, 0.04, 0)), (6.5, (0.0, 0.05, 0.02))),
             gaze=((0, (0.0, 0.0)), (1.5, (0.0, 0.0)), (1.8, (0.0, -0.7)), (2.3, (0.0, -0.7)), (3.0, (0.0, 0.0))),  # at us, down at the lancet, back up into the lens
             face=dict(focus=((0, 0.4), (1.5, 0.5), (2.2, 0.7), (3.0, 0.4)), plead=((0, 0.20), (2.4, 0.20), (3.0, 0.50), (6.5, 0.45)), smile=((3.2, 0.0), (4.5, 0.10)),
                       shut=((0.9, 0.0), (0.97, 0.9), (1.06, 0.0), (4.1, 0.0), (4.17, 0.9), (4.26, 0.0), (5.6, 0.0), (5.67, 0.9), (5.76, 0.0))))
    return frame  # camera locked

def desk_books():
    """The two casebooks on the office desk, each grouped so it can slide: B's (the pickaxe) and A's (the red bumps)."""
    return group(casebook((0, 0, 0), 0.0, "pick"), "case_pick"), group(casebook((0, 0, 0), 0.0, "warts"), "case_warts")


def shot_05():
    """A and B at the desk, two open casebooks: a pickaxe drawing, a red-bump drawing. A slides his book against the other and looks up hopeful; B shrugs, palms up."""
    office(key=0.8, fill=0.9)
    DA, DB = A([0.402, 1.62, 0]), A([-0.402, 1.62, 0])  # closer than the office default: both fit a phone frame; their elbows clear each other
    a, b = doc_a(), doc_b()
    pick, warts = desk_books()
    pick.location = V((-0.245, 1.03, 0.775))
    ON = A([0, 0.06, 0.025])  # hands on the top edge of the open book
    cam = camera((0.0, 0.02, 1.98), (0.0, 1.30, 0.90), 30, 2.2, (0.0, 1.15, 0.85))  # high enough to see the drawings, the desk front out of shot
    p0 = cam.location.copy()

    def frame(t):
        u = float(keys(t, (0.5, 0), (1.5, 1)))
        wx = 0.44 - 0.195 * u  # A pushes the warts book until it meets the pickaxe book
        warts.location = V((wx, 1.03, 0.775))
        edge = A([wx + 0.215, 1.20, 0.84])  # its far edge: he pushes with the near hand, nothing crosses his chest
        on = float(keys(t, (0.2, 0), (0.5, 1), (1.6, 1), (1.9, 0)))
        ha = frame_of(a, DA, 0.0, edge) + A([0, 0, SIT_D])
        seated(a, t, DA, 0.0, 2.0, R=tuple(A(REST_R) + ON), L=tuple((A(REST_L) + ON) * (1 - on) + ha * on),
               lean=((0, (0.05, 0)), (0.6, (0.20, 0)), (1.6, (0.18, 0)), (2.0, (0.05, 0))),
               head=((0, (0.0, -0.35, 0)), (1.6, (0.0, -0.35, 0)), (2.0, (-0.55, -0.05, 0)), (2.3, (-0.55, 0.02, 0.06))),
               gaze=((0, (0, -0.8)), (1.8, (0, -0.6)), (2.0, (-0.7, 0))), face=dict(focus=((0, 0.7), (1.8, 0.0)), smile=((1.8, 0.0), (2.2, 0.45)), awe=((1.8, 0.0), (2.2, 0.35))))
        up = float(keys(t, (2.6, 0), (3.1, 1), (4.3, 1), (4.8, 0.6)))
        shrug = lambda r, x: tuple((A(r) + ON) * (1 - up) + A([x, -0.40, 1.24]) * up)  # palms up in front of his chest  # noqa: E731
        seated(b, t, DB, 0.0, 3.0, L=shrug(REST_L, 0.15), R=shrug(REST_R, -0.15),
               down={"L": (0.9 * up, 0, 1 - 0.6 * up), "R": (-0.9 * up, 0, 1 - 0.6 * up)},  # palms on the desk, turned in as the hands come up: open palms read as claws
               head=((0, (0.0, -0.30, 0)), (2.0, (0.0, -0.30, 0)), (2.4, (0.45, -0.05, 0)), (3.0, (0.35, 0.0, -0.12)), (4.0, (0.35, 0.0, -0.10))),
               gaze=((0, (0, -0.7)), (2.3, (0.6, 0)), (3.2, (0.4, 0))), face=dict(frown=((2.4, 0.0), (3.0, 0.4)), plead=((2.6, 0.0), (3.1, 0.4)), smile=0.0))
    return frame  # camera locked


def shot_14():
    """The desk of 05. Friend 1's hand puts the notebook down on both casebooks, bridging them. A reads it, looks up at B; B slowly nods."""
    office(key=0.8, fill=0.9)
    DA, DB = A([0.402, 1.62, 0]), A([-0.402, 1.62, 0])  # closer than the office default: both fit a phone frame; their elbows clear each other
    a, b, f1 = doc_a(), doc_b(), friend(1)
    pick, warts = desk_books()
    pick.location, warts.location = V((-0.245, 1.03, 0.775)), V((0.245, 1.03, 0.775))
    HANDS = dict(L=tuple(A(REST_L) + A([0, 0.06, 0.025])), R=tuple(A(REST_R) + A([0, 0.06, 0.025])))  # on the books' top edges
    book = group(notebook((0, 0, 0), open_=True), "bridge")
    P1, Y1 = A([-0.30, 0.42, 0]), math.pi - 0.25
    rest = A([0.0, 1.00, 0.806])
    cam = camera((0.25, 0.05, 1.95), (0.0, 1.28, 0.90), 30, 2.2, (0.0, 1.12, 0.85))
    p0 = cam.location.copy()

    def frame(t):
        down = float(keys(t, (0.3, 0), (1.25, 1)))
        away = float(keys(t, (1.45, 0), (2.2, 1)))
        carry = world_of_at(P1, Y1, f1.size, (-0.12, -0.30, 1.05))
        at = carry * (1 - down) + rest * down + A([0, 0, 0.05 * math.sin(math.pi * down)])
        book.location = V(tuple(at))
        book.rotation_euler = (0, 0, (Y1 - math.pi) * (1 - down))
        hand = frame_of(f1, P1, Y1, at + A([-0.05, -0.175, 0.045]))  # the wrist short of the near edge, only his fingers on the page's margin
        play(f1, t, P1, Y1, 4.0, R=tuple(hand * (1 - away) + A([-0.14, -0.10, 0.92]) * away), lean=((0, (0.10, 0)), (1.2, (0.30, 0)), (2.0, (0.05, 0))), poles={"R": (-0.7, 0.5, -0.2), "L": (0.9, 0.30, -0.45)},
             palm={"R": ((0, 0.15, -1), (0, -1, -0.15), "relaxed")} if away < 0.3 else None, head=(0.0, -0.35, 0), face=dict(focus=0.6))
        seated(a, t, DA, 0.0, 2.0, **HANDS, lean=((1.2, (0.05, 0)), (1.8, (0.18, 0)), (3.2, (0.16, 0)), (3.6, (0.04, 0))),
               head=((0, (0.0, -0.20, 0)), (1.3, (-0.15, -0.42, 0)), (3.2, (-0.10, -0.42, 0)), (3.6, (-0.55, 0.0, 0.05))),
               gaze=((0, (-0.2, -0.5)), (1.3, (-0.3, -0.8)), (3.3, (-0.2, -0.7)), (3.6, (-0.7, 0))), face=dict(focus=((1.3, 0.3), (2.0, 0.8), (3.3, 0.4)), awe=((3.3, 0.0), (3.7, 0.5))))
        nod = (-0.10 * float(keys(t, (3.9, 0), (4.3, 1), (4.7, 0.2), (5.1, 1), (5.6, 0.3))))
        seated(b, t, DB, 0.0, 3.0, **HANDS, head=((0, (0.0, -0.25, 0)), (1.3, (0.12, -0.40, 0)), (3.5, (0.12, -0.38, 0)), (3.8, (0.45, -0.05, 0))) if t < 3.9 else (0.45, -0.05 + nod * 2.2, 0.0),
               gaze=((0, (0.1, -0.5)), (1.3, (0.2, -0.8)), (3.7, (0.6, 0))), face=dict(frown=((0, 0.3), (3.8, 0.1)), smile=((4.2, 0.0), (5.0, 0.3))))
    return frame  # camera locked


def straw_hat(p, col=(0.62, 0.50, 0.28)):
    """A worker's wide straw hat, fixed to the head like the moustache (head units)."""
    V_, F = merge([egg((0, 0.0, 0.118), (0.105, 0.105, 0.065)), egg((0, 0.01, 0.090), (0.16, 0.16, 0.012))])
    o = mesh("hat", V_ * SIZE, F, clay("straw", col, 0.9, 0.2))
    o["V"] = 0
    p.extra.append((o, None))


def worker(i):
    """Railway labourers: light cotton shirts, dark trousers, straw hats; varied skin and size."""
    skin, shirt = [("tan", (0.50, 0.44, 0.34)), ("brown", (0.42, 0.30, 0.22)), ("tan", (0.32, 0.36, 0.42)), ("dark", (0.48, 0.40, 0.28)), ("brown", (0.40, 0.30, 0.24))][i % 5]  # sun-faded cotton, not white
    p = Puppet(30 + i, "m", skin, "crop", (0.03, 0.02, 0.015), shirt, shirt, (0.16, 0.13, 0.10), size=(1.0, 0.97, 1.03, 0.99, 1.01)[i % 5], shirt=True)  # tucked shirts, no neck cloths
    straw_hat(p, ((0.62, 0.50, 0.28), (0.55, 0.44, 0.24), (0.66, 0.56, 0.34))[i % 3])
    return p


def pickaxe():
    """A pick: an ash handle along +z from its end, an iron head across the top."""
    return [mesh("pickhandle", *merge([capsule((0, 0, 0), (0, 0, 0.80), 0.016, 0.018, 10, 3)]), wood("ash", (0.45, 0.32, 0.18))),
            mesh("pickhead", *merge([capsule((-0.24, 0, 0.80), (0.24, 0, 0.80), 0.018, 0.006, 10, 3)]), clay("iron", (0.18, 0.18, 0.19), 0.4, 0.05))]


def swing(t, t0, per=1.25):
    """The pick's arc: 0 overhead, 1 at the strike. Fast down, slow back up."""
    u = ((t - t0) % per) / per
    return (u / 0.30) ** 2 if u < 0.30 else 1 - ((u - 0.30) / 0.70) ** 1.5


def pick_pose(u):
    """Hands (actor frame) and the handle's direction for the swing at u (0 overhead, 1 struck)."""
    hands = A([0, 0.02, 1.62]) * (1 - u) + A([0, -0.42, 0.92]) * u
    d = unit_(A([0, 0.45, 1.0]) * (1 - u) + A([0, -1.0, -0.55]) * u)
    return hands, d


def andes():
    """A ledge cut into a steep Andes slope, seen along its length: rock wall on one side, the drop on the other, rails laid up to where the men dig, snow peaks far ahead."""
    world((0.26, 0.50, 0.95), 1.0)  # deep high-altitude blue
    rock, dirt = clay("rock", (0.36, 0.30, 0.25), 0.9, 0.10, prints=False), clay("dirt", (0.42, 0.33, 0.24), 0.95, 0.20, prints=False)
    box((-4.0, 0.0, -0.10), (20.0, 1.7, 0.2), dirt)  # the ledge, running away from the camera along -x
    box((-4.0, 1.05, 1.4), (20.0, 0.5, 3.2), rock, 0.10, (-0.22, 0, 0))  # the cut face, leaning back
    box((-4.0, 2.4, 3.6), (20.0, 2.5, 5.0), rock, 0.2, (-0.45, 0, 0))
    box((-4.0, -1.40, -1.75), (20.0, 1.4, 2.4), rock, 0.10, (0.35, 0, 0))  # the drop below the ledge
    for x, y, h, r, c in ((-18, -5.0, 9.0, 3.2, 0.30), (-23, 1.0, 12.0, 4.0, 0.36), (-29, -9, 13.0, 4.6, 0.33), (-15, -11, 8.0, 3.0, 0.28), (-34, -3, 15.0, 5.5, 0.40)):  # steep, far, hazy: beyond the ledge's end
        mesh("peak", *egg((x, y, -1.0), (r, r * 0.8, h)), clay(f"peak{x}", (c * 0.95, c * 1.05, c * 1.25), 0.95, 0.3, far=True))
        mesh("snow", *egg((x, y + 0.15 * r, h * 0.78 - 1.0), (r * 0.36, r * 0.30, h * 0.24)), clay("snow", (0.92, 0.93, 0.95), 0.8, 0.1, far=True))
    mesh("valley", *egg((-14, -6, -4.0), (16, 7, 3.2)), clay("valleygreen", (0.25, 0.36, 0.18), 0.95, 0.2, far=True))
    oak = wood("sleeper", (0.30, 0.20, 0.10))
    for k in range(13):  # sleepers and rails from behind the men up to the camera: the line is built towards us
        box((-2.6 + 0.55 * k, -0.42, 0.03), (0.20, 0.75, 0.07), oak, 0.01)
    for y in (-0.62, -0.22):
        tube([(-2.7, y, 0.09), (3.9, y, 0.09)], 0.022, clay("rail", (0.30, 0.28, 0.27), 0.4, 0.05))
    lamp("SUN", (0, 0, 10), 4.2, (1.0, 0.90, 0.74), 0.5, look=(-1.0, 0.35, 0))  # hard sunny key from behind the camera, on their faces
    lamp("AREA", (3.5, -1.5, 2.0), 30, (0.70, 0.80, 1.0), 3.0, (0.0, 0.2, 1.0))  # sky fill
    S.view_settings.exposure = -0.35

def shot_03():
    """Andes railway works, seen from ahead of the gang. No swings: the men stand tired, fists on the tops of upright pick handles.
    At about 2.2 s the nearest man's legs give and he sinks slowly to his knees, still holding the handle, his face up under the hat.
    The mate beside him turns his head, then puts one hand on his shoulder. The men behind stand still. Camera locked."""
    andes()
    w1, mate, w3, w4 = worker(0), worker(1), worker(2), worker(3)
    picks = [pickaxe() for _ in range(4)]
    Yw = math.pi / 2  # all face +x, towards the camera
    P1, P3, P4 = A([1.18, 0.20, 0]), A([-0.80, 0.20, 0]), A([-1.85, 0.26, 0])  # beside the track, their feet clear of the sleepers
    T = A([0.93, -0.42, 0])  # between the rails and between two sleepers; the mate stands beside him on the camera side, so both faces show
    YT = toward(T, P1) * 0.0 + Yw  # facing the same way as him; he turns only his head
    cam = camera((2.75, -0.32, 1.24), (0.9, 0.22, 1.0), 30, 3.5, (1.30, 0.05, 1.2))
    lamp("AREA", (2.45, -0.70, 1.75), 45, (1.0, 0.92, 0.80), 1.2, look=(1.30, 0.05, 1.45))  # a little more light on the nearest man's face
    p0 = cam.location.copy()
    TOP, UPRIGHT = 0.86, A([0.0, 0.0, -1.0])  # the handle's top above the ground; the pick stands head down

    def stand_pick(p, P, Y, parts, sd, kneel=0.0, ground=0.14, **kw):
        """His right fist on the top of an upright pick that stands well outside his right foot, its iron head lying on the track.
        As he sinks the fist slides down the handle, which stays upright beside him, clear of his leg, knee and face."""
        base = world_of_at(P, Y, p.size, (-0.40, -0.24, 0.0)) + A([0, 0, ground])
        up = unit_(rz(Y) @ A([0.10 * kneel, -0.03, 1.0]))  # along the handle, head to top
        top = base + up * 0.80
        fwd = unit_(np.cross(up, rz(Y) @ A([1.0, -0.62, 0])))  # the iron head lies slantwise, pointing past us, clear of his foot
        side = np.cross(up, fwd)
        for o in parts:  # the head turned towards us, so it reads as a pick
            o.location, o.rotation_euler = V(tuple(top)), Matrix(np.column_stack([side, fwd, -up]).tolist()).to_euler()
        c = 0.46 * kneel
        R = tuple(frame_of(p, P, Y, top - up * (0.015 + 0.235 * kneel)) + A([0, 0, c]))
        play(p, kw.pop("t"), P, Y, sd, crouch=c, grip={"R": (R, tuple(rz(Y).T @ up))}, R=R, poles={"R": (-0.8, 0.9, -0.5), "L": (0.9, 0.30, -0.45)}, **kw)

    def frame(t):
        kneel = float(keys(t, (2.2, 0), (3.6, 1)))
        stand_pick(w1, P1, Yw, picks[0], 1.0, kneel=kneel, t=t, L=((2.2, (0.25, -0.08, 0.76)), (3.5, (0.24, -0.30, 1.02))), lean=((0, (0.14, 0)), (2.2, (0.16, 0)), (3.6, (0.18, 0))),
                   head=((0, (0.0, -0.15, 0)), (2.2, (0.0, -0.10, 0)), (3.0, (0.08, 0.12, 0.06)), (5.4, (0.08, 0.10, 0.06))),
                   gaze=((0, (0, -0.3)), (2.4, (0, 0.1))), face=dict(spent=((0, 0.5), (2.2, 0.8), (3.4, 0.95)), strain=((2.0, 0.2), (2.8, 0.6), (3.6, 0.3)), shut=((3.6, 0.0), (4.2, 0.45))))
        look = float(keys(t, (2.5, 0), (2.9, 1)))
        reach = float(keys(t, (3.0, 0), (3.7, 1)))
        sh = world_of(w1, (-0.15, 0.02, 1.28))  # the top of the near (right) shoulder of the kneeling man, after his pose this frame
        rest = A([0.25, -0.08, 0.76])
        over = frame_of(mate, T, YT, sh + A([-0.05, -0.05, 0.05]))  # his palm comes down on it from above
        Lm = tuple(rest * (1 - reach) + over * reach + A([0.04, -0.05, 0.10]) * math.sin(math.pi * reach))
        stand_pick(mate, T, YT, picks[1], 2.0, t=t, L=Lm, palm={"L": ((0.1, 0.0, -1.0), (0.6, -0.8, -0.1), "relaxed")} if reach > 0.35 else None, lean=(0.10 + 0.12 * reach, 0.10 * reach),
                   head=(1.1 * look, -0.12 - 0.15 * look, 0.0), gaze=(0.4 * look, -0.3 * look), face=dict(strain=0.3, dread=((2.5, 0.0), (3.0, 0.6)), plead=((3.0, 0.0), (3.6, 0.35))))
        for k, (p, P) in enumerate(((w3, P3), (w4, P4))):
            stand_pick(p, P, Yw, picks[2 + k], 3.0 + k, t=t, ground=(0.142, 0.03)[k], lean=(0.12, 0), head=(0, -0.15, 0), face=dict(spent=0.4))
        down = 0.55  # locked between the standing gang and the kneeling man
        cam.location = p0 + V((0.30 * down, -0.05 * down, -0.36 * down))
        aim = A([0.9, 0.22, 1.0]) * (1 - down) + A([1.15, 0.15, 0.78]) * down
        cam.rotation_euler = (V(tuple(aim)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    return frame

def valley():
    """A green Andean valley: a low adobe wall and a house with a tile roof, fields, the same steep peaks far behind."""
    world((0.28, 0.52, 0.95), 1.0)
    box((0, 6, -0.05), (40, 30, 0.1), clay("grass", (0.24, 0.38, 0.14), 0.95, 0.2, far=True))
    for k, (x, c) in enumerate(((-3, (0.30, 0.42, 0.16)), (1.5, (0.42, 0.44, 0.18)), (6, (0.26, 0.36, 0.13)))):  # fields up the valley floor
        box((x, 9 + 2 * k, 0.0), (4.2, 5.0, 0.04), clay(f"field{k}", c, 0.95, 0.3, far=True), 0.02, (0, 0, 0.12 * (k - 1)))
    adobe, roof, oak = clay("adobe", (0.62, 0.46, 0.32), 0.95, 0.35, far=True), clay("tile", (0.52, 0.20, 0.10), 0.8, 0.2, prints=False), wood("door", (0.33, 0.20, 0.10))
    box((0.6, 1.05, 0.45), (3.4, 0.30, 0.90), adobe, 0.06)  # the garden wall behind him
    box((-2.1, 1.9, 1.2), (2.6, 2.2, 2.4), adobe, 0.08)  # the house, to his right
    box((-2.1, 1.9, 2.55), (2.9, 2.5, 0.18), roof, 0.05, (0.0, 0.10, 0))
    box((-1.15, 0.79, 0.95), (0.70, 0.06, 1.85), oak, 0.03)
    box((0.0, 0.32, 0.262), (1.30, 0.34, 0.06), oak, 0.02)  # the bench, right under his seat
    for x in (-0.55, 0.55):
        box((x, 0.32, 0.12), (0.08, 0.30, 0.24), oak, 0.02)
    for x, y, h, r, c in ((-6, 22, 11, 5.0, 0.30), (2, 28, 14, 6.0, 0.36), (10, 24, 12, 5.0, 0.33), (17, 32, 16, 6.5, 0.40), (-14, 30, 13, 6.0, 0.34)):
        mesh("peak", *egg((x, y, -1.0), (r, r * 0.8, h)), clay(f"peak{x}", (c * 0.95, c * 1.05, c * 1.25), 0.95, 0.3, far=True))
        mesh("snow", *egg((x, y - 0.15 * r, h * 0.78 - 1.0), (r * 0.36, r * 0.30, h * 0.24)), clay("snow", (0.92, 0.93, 0.95), 0.8, 0.1, far=True))
    lamp("SUN", (0, 0, 10), 4.2, (1.0, 0.90, 0.74), 0.5, look=(-0.8, 1.2, 0))
    lamp("AREA", (0.8, -2.5, 1.6), 35, (0.80, 0.86, 1.0), 3.0, (0.0, 0.2, 1.0))
    S.view_settings.exposure = -0.35


def shot_04():
    """The valley. A farmer on a bench rolls up his sleeve and finds smooth red bumps on his forearm; he looks up, worried."""
    valley()
    shirt = (0.16, 0.30, 0.36)  # faded blue: clear of the wall behind him and of the red bumps
    him = Puppet(40, "m", "brown", "crop", (0.03, 0.02, 0.015), shirt, shirt, (0.20, 0.16, 0.12), size=1.0, shirt=True)  # a plain cotton shirt, nothing over it
    straw_hat(him)
    H, Y = A([0.0, 0.24, 0]), 0.0
    bumps = [(0.43, 3.5), (0.51, 3.05), (0.55, 3.85), (0.65, 3.4), (0.74, 3.85), (0.77, 3.05), (0.87, 3.5)]  # angle ~pi+0.4: the inside of the forearm, towards us
    cam = camera((0.45, -1.95, 1.05), (0.02, 0.24, 1.00), 36, 2.8, (0.0, 0.10, 1.05))
    p0 = cam.location.copy()
    arm = A([0.27, -0.36, 1.27])  # his left forearm held up beside his face, its inside turned to him and to us: the other arm never crosses it

    def frame(t):
        roll = float(keys(t, (0.5, 0), (1.9, 1)))
        up = float(keys(t, (3.5, 0), (4.1, 1)))
        kw = dict(crouch=SIT, L=tuple(arm), palm={"L": ((-0.5, -0.85, 0.0), (0.05, 0.0, 1.0)), **({"R": ((0.15, 1.0, 0.0), (1.0, 0.1, 0.1))} if t < 2.2 else {})}, poles={"L": (0.25, -0.1, -1.0), "R": (-0.7, 0.2, -0.7)},
                  lean=((0, (0.10, 0)), (2.2, (0.16, 0)), (3.5, (0.14, 0)), (4.1, (0.04, 0))),
                  head=((0, (0.20, -0.40, 0)), (2.0, (0.25, -0.50, 0.05)), (3.4, (0.25, -0.48, 0.05)), (4.1, (0.05, 0.02, 0.0)), (5.6, (0.02, 0.04, 0.0))),
                  gaze=((0, (0.3, -0.8)), (3.5, (0.3, -0.8)), (4.0, (0, 0))),
                  face=dict(focus=((0, 0.4), (2.0, 0.6), (3.5, 0.2)), frown=((1.8, 0.0), (2.6, 0.6)), dread=((2.4, 0.0), (3.2, 0.5), (4.2, 0.7)), fear=((3.6, 0.0), (4.3, 0.45))))
        him.bare = {"L": 0.02 + 0.98 * (1 - roll)}
        play(him, t, H, Y, 1.0, R=(-0.10, -0.30, 0.98), **kw)
        el, wr = him.joint["L"]
        cuff = el + (wr - el) * (0.02 + 0.98 * (1 - roll)) + (el - wr) * 0.12  # his fingers below the cuff's rim, not over the bumps
        pull = tuple(frame_of(him, H, Y, cuff) + A([-0.08, -0.125, SIT]))  # the wrist stays outside the sleeve, the fingers on the cuff
        rest = (-0.16, -0.26, 0.80)
        R = pull if t < 2.0 else tuple(A(pull) * (1 - float(keys(t, (2.0, 0), (2.5, 1)))) + A(rest) * float(keys(t, (2.0, 0), (2.5, 1))))
        play(him, t, H, Y, 1.0, R=R, **kw)
        bare_arm(him, "L", clay("sleeve", shirt, 0.8, 0.1), bumps, roll, 1.9, face=(0.05, -1.0, 0.0))
    return frame  # camera locked


def clerk(hat=None):
    """The official of 15a and 15b: bald with a grey ring and moustache, black frock coat; a top hat in the street."""
    p = Puppet(50, "m", "fair", "crop" if hat else "ring", (0.10, 0.09, 0.085) if hat else GREYH, (0.03, 0.03, 0.035), (0.12, 0.12, 0.14), (0.05, 0.05, 0.06), size=1.06, hat=hat)  # under a hat: short grey hair, no ring
    moustache(p, GREYH)
    if hat:  # one solid patch of short hair from under the brim to the nape: no band of skin or shadow across the back of his head
        V_, F = egg((0, -0.062, -0.005), (0.104, 0.058, 0.095))
        o = mesh("nape", V_ * SIZE, F, clay("napehair", (0.10, 0.09, 0.085), 0.8, 0.2))
        o["V"] = 0
        p.extra.append((o, None))
    return p


def lima_street():
    """A Lima street: painted two-storey fronts with dark carved wooden balconies, cobbles, a church front closing the far end."""
    world((0.28, 0.52, 0.95), 1.0)
    box((0, 5, -0.05), (5, 20, 0.1), clay("cobble", (0.36, 0.32, 0.28), 0.95, 0.6, prints=False))
    paint = [(0.78, 0.62, 0.30), (0.42, 0.55, 0.66), (0.70, 0.38, 0.26), (0.80, 0.74, 0.62), (0.52, 0.60, 0.42)]
    bal, door = wood("balcony", (0.16, 0.08, 0.04)), wood("streetdoor", (0.22, 0.12, 0.06))
    for side in (-1, 1):
        for k in range(6):
            y, x = -1.5 + 2.6 * k, side * 2.1
            box((x, y, 2.4), (0.3, 2.6, 4.8), clay(f"front{side}{k}", paint[(k + (side > 0) * 2) % 5], 0.9, 0.3, far=True), 0.04)
            box((x - side * 0.17, y - 0.5, 1.05), (0.06, 0.9, 2.1), door, 0.02)
            box((x - side * 0.45, y + 0.45, 3.15), (0.60, 1.4, 1.30), bal, 0.04)  # the enclosed balcony
            for j in range(5):
                box((x - side * 0.76, y - 0.12 + 0.28 * j, 3.25), (0.02, 0.18, 0.80), clay("lattice", (0.30, 0.17, 0.08), 0.7, 0.2, far=True), 0.01)
            box((x - side * 0.45, y + 0.45, 3.86), (0.70, 1.5, 0.10), bal, 0.02)
    church = clay("church", (0.80, 0.64, 0.42), 0.9, 0.3, far=True)
    box((0, 14.5, 3.5), (5.0, 0.6, 7.0), church, 0.05)
    for x in (-1.6, 1.6):
        box((x, 14.4, 6.5), (1.0, 0.8, 4.0), church, 0.05)
    box((0, 14.15, 1.4), (1.2, 0.1, 2.8), door, 0.03)
    lamp("SUN", (0, 0, 10), 4.2, (1.0, 0.90, 0.74), 0.5, look=(0.9, 1.4, 0))
    lamp("AREA", (0.5, -3.0, 2.0), 55, (0.85, 0.88, 1.0), 3.0, (0.0, 2.0, 1.5))
    S.view_settings.exposure = -0.35


def newspaper():
    """A folded newspaper standing in its own plane (local x across, z up): pale sheet, grey columns of print."""
    sheet = box((0, 0, 0), (0.25, 0.010, 0.33), clay("newsprint", (0.80, 0.78, 0.70), 0.9, 0.2, prints=False), 0.003)
    marks = []
    for i in range(6):
        for c in (-1, 1):
            marks.append(box((0.058 * c, -0.007, 0.115 - 0.042 * i), (0.092, 0.003, 0.010 if i else 0.034), clay("print", (0.20, 0.20, 0.20), 0.9, 0.1), 0.001))
    return group([sheet] + marks, "news")


def shot_15b():
    """A Lima street. Townspeople of all sorts hold up newspapers at the official; two or three shake their heads once; he leans back and
    lowers his paper. Nobody walks or waves; camera locked."""
    lima_street()
    folk = [Puppet(60, "m", "tan", "part", BLACK, (0.10, 0.08, 0.06), (0.45, 0.30, 0.12), LEGS, hat="top"),
            Puppet(61, "f", "brown", "bun", BLACK, (0.30, 0.10, 0.12), (0.30, 0.10, 0.12), LEGS, shawl=(0.55, 0.42, 0.20)),
            Puppet(62, "m", "fair", "ring", WHITEH, (0.20, 0.18, 0.16), (0.35, 0.30, 0.22), LEGS, old=True, beard=True),
            Puppet(65, "m", "dark", "crop", BLACK, (0.30, 0.22, 0.14), (0.62, 0.56, 0.44), (0.20, 0.16, 0.12)),
            Puppet(66, "f", "fair", "bun", (0.10, 0.05, 0.02), (0.20, 0.30, 0.22), (0.20, 0.30, 0.22), LEGS, hat="bonnet", hatc=(0.70, 0.60, 0.40))]
    spots = [(-1.16, 2.0), (-0.40, 1.85), (0.44, 2.15), (-1.10, 3.35), (-0.34, 3.55)]  # three in front holding papers up, two behind them in the gaps; clear air around everyone
    papers = [newspaper() for _ in folk[:3]]
    off = clerk(hat="top")  # outdoors: the hat also hides the grey ring, which from behind read as a headset
    sheet = box((0, 0, 0), (0.26, 0.36, 0.004), clay("form", (0.82, 0.76, 0.62), 0.85, 0.2, prints=False), 0.002)
    PO = A([0.80, 0.15, 0])  # near the camera on the right, waist up in the foreground; the crowd faces him from behind
    cam = camera((0.55, -1.60, 1.42), (-0.10, 2.1, 1.44), 26, 4.0, (0.0, 1.9, 1.5))
    p0 = cam.location.copy()

    def frame(t):
        for k, (p, (x, y)) in enumerate(zip(folk, spots)):
            ph = 1.3 * k
            yaw = toward((x, y), PO)
            up = float(keys(t, (0.1 + 0.12 * k, 0.0), (0.6 + 0.12 * k, 1.0)))  # each raises the paper once, then holds it up
            R = tuple(A([-0.20, -0.20, 1.05]) * (1 - up) + A([-0.36 + 0.06 * (k == 2), -0.14, 1.42 + 0.22 * (k == 2)]) * up) if k < 3 else IDLE["R"]  # a fist beside the shoulder, clear of the face
            no = 0.0
            if k in (0, 2, 4):  # three of them shake their heads once: left, right, centre
                t0 = 1.0 + 0.35 * (k // 2)
                no = float(keys(t, (t0, 0.0), (t0 + 0.30, 0.25), (t0 + 0.65, -0.25), (t0 + 0.95, 0.0)))
            play(p, t, (x, y, 0), yaw, 60.0 + k, R=R, grip={"R": (R, (1, 0, 0))} if k < 3 else None, poles={"R": (-0.8, 0.2, -0.8), "L": (0.9, 0.30, -0.45)},
                 head=(no, 0.05, 0.0), gaze=(0, 0.1), face=dict(frown=0.6, shout=((0.2 + 0.12 * k, 0.1), (0.7 + 0.12 * k, 0.5)), say=0.2))
            if k > 2:
                continue
            hand = world_of(p, R)
            papers[k].location = V(tuple(hand + rz(yaw) @ A([-0.01, 0.0, 0.195 * p.size])))  # its bottom edge stands in his closed fist, the sheet above it
            papers[k].rotation_euler = (0.0, 0, yaw)
        tuck = 0.0  # he no longer tucks it away: he lowers it
        lower = float(keys(t, (1.2, 0), (2.0, 1)))
        at = PO
        R = tuple(A([-0.14, -0.34, 1.38]) * (1 - lower) + A([-0.18, -0.22, 0.92]) * lower)  # raised before him, then lowered
        yo = toward(PO, (0.55, -1.60)) - 0.60  # three-quarters to camera, half turned to the crowd; his body never turns
        play(off, t, at, yo, 50.0, R=R, L=(0.20, -0.16, 0.98), grip={"R": (R, (1, 0, 0))},  # the bottom edge of the paper in his fist
             head=((0, (0.30, 0.02, 0)), (1.2, (0.30, 0.02, 0)), (2.0, (0.10, -0.32, 0))), gaze=((0, (0.3, 0)), (1.3, (0.3, 0)), (1.9, (0, -0.6))),
             face=dict(dread=((0.3, 0.2), (1.2, 0.5)), plead=((1.2, 0.0), (2.0, 0.5))))  # lowers the paper and looks down
        hand = world_of(off, R)
        tilt = math.radians(100 + 145 * lower)  # held up facing them, then it hangs from his fist, its face to us (edge-on it read as a white blade)
        sheet.location = V(tuple(hand + rz(off.yaw) @ A([0, math.cos(tilt), math.sin(tilt)]) * 0.20))
        sheet.rotation_euler = (tilt, 0, off.yaw)
    return frame  # camera locked


def shot_15a():
    """An official behind a high desk brings his fist down on a form and points. Cut to the three friends in a row: shocked, they lean closer
    together. Two locked set-ups, no whip pan, nobody steps."""
    office(key=0.7, fill=0.9, wall=(0.40, 0.44, 0.38), desk=False)  # a government office: the same room, a cold green-grey wall, no doctors' desk
    oak, paper = wood("highdesk", (0.20, 0.09, 0.04)), clay("paper", (0.82, 0.76, 0.62), 0.85, 0.2, prints=False)
    desk = [box((0.0, 0.42, 0.55), (1.3, 0.46, 1.10), oak, 0.03),  # the high desk
            box((0.0, 0.40, 1.115), (1.42, 0.56, 0.05), oak, 0.02),
            box((-0.42, 0.44, 1.16), (0.22, 0.30, 0.05), paper, 0.004, (0, 0, 0.2))]  # a stack of forms
    off = clerk()
    sheet = box((0, 0, 0), (0.26, 0.36, 0.004), paper, 0.002)
    fs = [friend(i) for i in (1, 2, 3)]
    FC, FY = 0.62, -0.88  # the friends' row, across the camera's view
    PO = A([0.0, 0.96, 0])  # clear of the desk's back edge
    YO = toward(PO, (FC, FY))  # he faces them
    row = (A([FC - 0.31, FY + 0.40]), A([FC, FY - 0.08]), A([FC + 0.31, FY + 0.40]))  # two in front, one behind and between them: close together, no coat touching another
    P = A([1.24, 0.30, 1.46])
    cam = camera(tuple(P), (0.0, 0.82, 1.52), 32, 2.4, (0.0, 0.82, 1.55))
    P2 = A([0.58, 1.12, 1.56])  # the second set-up, square on to the row, from where the official stood
    W0 = 2.30  # the cut

    def frame(t):
        # the official: the paper up, slammed down at 0.9, then a hard point at them
        R = keys(t, (0.0, (-0.20, -0.30, 1.45)), (0.55, (-0.16, -0.34, 1.62)), (0.90, (-0.12, -0.44, 1.20)), (1.25, (-0.12, -0.44, 1.20)), (1.70, (-0.04, -0.72, 1.42)))
        play(off, t, PO, YO, 5.0, R=R, L=(0.24, -0.40, 1.20), poles={"L": (0.9, 0.1, 0.3), "R": (-0.9, 0.1, 0.3)}, lean=((0.5, (0.02, 0)), (0.9, (0.14, 0)), (1.7, (0.10, 0))),
             palm={"R": ((0, 0, -1), (0, -1, 0.1), "point") if t > 1.4 else ((1, 0, 0), (0, -0.55, 0.85) if t < 0.55 else tuple(keys(t, (0.55, (0, -0.55, 0.85)), (0.9, (0, -1.0, -0.05)))), "fist")}, down={"L": (0, 0, 1), "R": (0, 0, 1)},
             head=((0, (0, -0.15, 0)), (0.9, (0, -0.30, 0)), (1.5, (0, 0.0, 0))), gaze=((0, (0, -0.4)), (1.4, (0, 0))),
             face=dict(frown=0.7, shout=((0.8, 0.0), (0.95, 0.8), (1.3, 0.3), (1.7, 0.8), (2.3, 0.6))))
        sheet.location, sheet.rotation_euler = V((-0.06, 0.40, 1.144)), (0, 0, -0.1)  # the refused form, under his fist
        # the friends: still, shocked, then they shuffle together
        u = float(keys(t, (3.0, 0), (3.8, 1)))
        turn3q = []  # heads turned three-quarters to the camera
        for k in range(3):
            d = (toward(row[k], P2[:2]) - toward(row[k], (0.45, 0.9)) + math.pi) % (2 * math.pi) - math.pi
            turn3q.append(max(-0.75, min(0.75, 0.7 * d)))
        for k, f in enumerate(fs):
            side = (1 - k) * 0.07 * u  # the outer two lean in towards the middle one
            play(f, t, (*row[k], 0), toward(row[k], (0.45, 0.9)), 11.0 + k,
                 L=((2.4, (0.10, -0.24, 0.90)), (3.4, (0.085, -0.25, 0.96))), R=((2.4, (-0.10, -0.25, 0.92)), (3.4, (-0.085, -0.27, 0.97))),
                 lean=(0.02, side), head=(turn3q[k], 0.12, 0.03 * (k - 1)), gaze=(0.4 * math.copysign(1, turn3q[k]), 0.2),
                 face=dict(plead=((2.4, 0.5), (3.6, 0.8)), grief=0.25, awe=0.2))  # a small worried frown, brows up, mouth closed
        w = 1.0 if t >= W0 else 0.0  # a cut from the official to the friends
        for o in desk + [sheet]:  # the camera now stands where the desk was
            o.hide_render = o.hide_viewport = w > 0
        off_ = t >= W0
        for o in [off.head] + [e for e, _ in off.extra] + [q[0] for q in off.parts] + list(off.hands.values()) + list(off.shoes.values()):
            o.hide_render = o.hide_viewport = off_
        pos = P2 if w else P
        aim = A([FC, FY + 0.40, 1.22]) if w else A([-0.24, 0.76, 1.44])
        cam.location = V(tuple(pos))
        cam.rotation_euler = (V(tuple(aim)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 27 if w else 32
        cam.data.dof.focus_distance = float(np.linalg.norm((A([FC, FY + 0.30, 1.45]) if w else A([0.0, 0.96, 1.55])) - pos))
    return frame


def lobby():
    """A bright present-day hospital lobby: pale tiled floor, white walls, tall glowing windows, plants, a Peruvian flag."""
    world((0.85, 0.88, 0.92), 0.35)
    box((0, 1, -0.05), (10, 10, 0.1), clay("tile", (0.58, 0.54, 0.48), 0.35, 0.05, prints=False))  # warm tiles
    white = clay("wall", (0.56, 0.66, 0.54), 0.8, 0.05, far=True)  # pale green walls: the white coats and the candle stand out against them
    box((0, 3.0, 2.0), (10, 0.1, 4.0), white)
    for s in (-1, 1):
        box((s * 3.2, 1, 2.0), (0.1, 8, 4.0), white)
    for x in (-2.0, 0.0, 2.0):  # tall windows in the back wall
        box((x, 2.94, 2.0), (1.3, 0.02, 2.8), glow((0.92, 0.96, 1.0), 0.9), 0.002)
    box((0, 2.90, 3.55), (6.4, 0.08, 0.10), clay("trim", (0.60, 0.64, 0.68), 0.5, 0.05, far=True))
    pot, leaf = clay("pot", (0.30, 0.32, 0.34), 0.5, 0.05), clay("leaf", (0.12, 0.36, 0.14), 0.7, 0.2, far=True)
    for x in (-2.6, 2.6):
        box((x, 2.4, 0.30), (0.45, 0.45, 0.60), pot, 0.05)
        for k in range(5):
            mesh("leaves", *egg((x + 0.12 * math.cos(k * 1.3), 2.4 + 0.12 * math.sin(k * 1.3), 0.95 + 0.12 * k), (0.22, 0.22, 0.30)), leaf)
    # the flag of Peru on a pole: red, white, red in vertical bands
    tube([(-0.98, 2.2, 0.0), (-0.98, 2.2, 2.35)], 0.025, clay("pole", (0.72, 0.62, 0.30), 0.3, 0.05, far=True))
    red, wht = clay("flagred", (0.78, 0.06, 0.08), 0.8, 0.1, far=True), clay("flagwhite", (0.92, 0.92, 0.90), 0.8, 0.1, far=True)
    for i, m in enumerate((red, wht, red)):
        box((-0.84 + 0.25 * i, 2.2, 1.98), (0.25, 0.02, 0.70), m, 0.005)
    lamp("AREA", (0, 1.5, 3.8), 300, (1.0, 0.98, 0.95), 4.0, (0, 1.0, 0))
    lamp("AREA", (0.6, -2.5, 1.8), 90, (1.0, 0.95, 0.90), 3.0, (0.0, 1.0, 1.2))


def shot_16():
    """Today. In a bright hospital lobby doctors and nurses, men and women, gather at a small table; one lights a candle beside a small vase of flowers; the others bow their heads and smile softly."""
    lobby()
    oak = wood("table", (0.35, 0.22, 0.12))
    box((0, 0.42, 0.74), (0.80, 0.50, 0.04), oak, 0.01)
    for x in (-0.34, 0.34):
        box((x, 0.42, 0.37), (0.05, 0.42, 0.72), oak, 0.01)
    S.view_settings.exposure = -0.4
    # a small vase of flowers beside the candle
    mesh("vase", *capsule((-0.17, 0.46, 0.77), (-0.17, 0.46, 0.90), 0.040, 0.026, 14, 4), clay("vase", (0.30, 0.42, 0.62), 0.3, 0.05))
    stem, petals = clay("stem", (0.18, 0.40, 0.14), 0.7, 0.1), [clay(f"petal{k}", c, 0.7, 0.2) for k, c in enumerate(((0.92, 0.72, 0.10), (0.85, 0.20, 0.22), (0.95, 0.92, 0.88)))]
    for k, (dx, dy, h) in enumerate(((0.0, 0.0, 1.06), (-0.05, 0.02, 1.02), (0.05, -0.01, 1.03), (0.02, 0.04, 1.08), (-0.03, -0.03, 1.00))):
        tip = (-0.17 + dx, 0.46 + dy, h)
        tube([(-0.17, 0.46, 0.88), tip], 0.004, stem)
        mesh("bloom", *egg(tip, (0.026, 0.026, 0.020)), petals[k % 3])
    mesh("candle", *capsule((0.14, 0.38, 0.76), (0.14, 0.38, 0.90), 0.028, 0.028, 12, 3), clay("wax", (0.92, 0.90, 0.84), 0.5, 0.05))
    flame = mesh("flame", *egg((0, 0, 0), (0.012, 0.012, 0.030)), glow((1.0, 0.70, 0.30), 8.0))
    light = lamp("POINT", (0.14, 0.38, 0.96), 0.0, (1.0, 0.70, 0.40), 0.02)
    match = [mesh("match", *capsule((0, 0, 0), (0, 0, 0.140), 0.004, 0.004, 6, 2), wood("matchwood", (0.70, 0.55, 0.30))),
             mesh("matchflame", *egg((0, 0, 0.147), (0.008, 0.008, 0.018)), glow((1.0, 0.65, 0.25), 6.0))]
    white, teal, navy = (0.90, 0.90, 0.90), (0.20, 0.52, 0.55), (0.14, 0.20, 0.36)
    crew = [(Puppet(70, "lab", "tan", "part", BLACK, white, (0.40, 0.55, 0.70), (0.20, 0.22, 0.26)), (0.39, 1.00)),  # he lights it
            (Puppet(71, "now", "brown", "bun", BLACK, white, (0.70, 0.30, 0.40), navy), (-0.38, 1.04)),
            (Puppet(72, "now", "fair", "bun", (0.35, 0.22, 0.10), teal, teal, teal), (-1.00, 1.22)),
            (Puppet(73, "lab", "brown", "crop", BLACK, teal, teal, teal), (1.04, 1.22)),
            (Puppet(74, "now", "tan", "bun", BLACK, white, (0.30, 0.45, 0.35), (0.25, 0.25, 0.28)), (0.02, 1.62)),
            (Puppet(75, "lab", "fair", "ring", GREYH, white, (0.50, 0.50, 0.55), (0.25, 0.25, 0.28), beard=True), (-0.68, 1.72)),
            (Puppet(76, "now", "dark", "curls", BLACK, teal, teal, teal), (0.72, 1.72))]  # everyone has clear air around their coat
    WICK = A([0.14, 0.38, 0.92])
    LIT = 2.0
    cam = camera((0.06, -1.85, 1.52), (0.0, 0.9, 1.20), 29, 3.0, (0.1, 0.6, 1.1))
    p0 = cam.location.copy()

    def frame(t):
        lit = float(keys(t, (LIT, 0), (LIT + 0.35, 1)))
        bow = float(keys(t, (LIT + 0.5, 0), (LIT + 1.4, 1)))
        for k, (p, (x, y)) in enumerate(crew):
            yaw = toward((x, y), (0.05, 0.40)) * 0.6
            if k == 0:
                reach = float(keys(t, (0.6, 0), (1.6, 1), (LIT + 0.3, 1), (LIT + 1.0, 0)))
                tip = frame_of(p, (x, y, 0), yaw, WICK + A([0.0, 0.0, 0.01]))
                pinch = A([-0.20, -0.30, 0.96]) * (1 - reach) + tip * reach + A([0, 0, 0.06]) * math.sin(math.pi * reach)  # the match's head, held like a pen between thumb and finger
                hold_axes = page_axes(0.0)
                play(p, t, (x, y, 0), yaw, 70.0, write={"R": (pinch, hold_axes)}, lean=(0.05 + 0.26 * reach, 0),
                     head=((0, (0.0, -0.10, 0)), (1.4, (0.0, -0.55, 0)), (LIT + 0.8, (0.0, -0.50, 0)), (LIT + 1.6, (0.0, -0.35, 0))),
                     gaze=(0, -0.7), face=dict(smile=((0.0, 0.15), (LIT + 0.4, 0.15), (LIT + 1.2, 0.45)), plead=0.30))  # soft and calm: inner brows a little up, never knitted
                d = -rz(yaw) @ hold_axes @ pen_hand()[2]
                hold_all(match, world_of(p, pinch) - d * 0.145, d)
            else:
                play(p, t, (x, y, 0), yaw, 70.0 + k, L=(0.12, -0.18, 0.90) if k % 2 else None, R=(-0.12, -0.18, 0.90) if k % 2 else None,
                     head=(0.0, -0.10 - 0.34 * bow, 0.03 * (k % 3 - 1)), gaze=(0, -0.4 - 0.5 * bow), lean=(0.08 * bow, 0),
                     face=dict(smile=0.15 + 0.35 * bow, shut=((LIT + 1.0, 0.0), (LIT + 1.8, 0.55 * (k % 2)))))
        flame.location = V(tuple(WICK + A([0, 0, 0.03])))
        flame.scale = (1.4 * lit, 1.4 * lit, 1.4 * lit)  # steady: a flicker read as a glitch
        flame.hide_render = flame.hide_viewport = lit < 0.02
        light.data.energy = 20.0 * lit
    return frame  # camera locked


def shot_12():
    """Daylight ward, from the bed: his blanket and yellowed hands soft in the foreground, his head out of frame. A and B are already
    standing at the bedside, faces to us, A carrying the transfusion kit on a tray, the glass between them. B looks at A, doubtful; A nods. A starts to set the tray
    down on the bedside table. Never connected."""
    ward("day")
    Y = -math.pi / 2
    W = bed(CARRION_BED, Y, made=False)
    drape(W)
    him, a, b = carrion(night=True), doc_a(), doc_b()
    yellowing(him)(1.0)
    kit = apparatus()
    PA, YA = A([0.98, -0.92, 0]), math.pi / 2 + 0.45  # beside the bed, half turned to it
    PB, YB = A([0.34, -0.12, 0]), math.pi / 2  # past the foot rail
    FOC = A([0.90, -0.60, 1.42])  # between the doctors' faces
    cam = camera((2.32, -0.34, 1.36), (0.95, -0.56, 1.04), 24, 1.6, tuple(FOC))  # low by the bed head, off to the side of his pillow: his head is out of frame, his hands on the blanket soft along the bottom
    cam.data.clip_start = 0.2  # the wall behind the bed head starts 7 cm from the lens and blurred into two corners
    p0 = cam.location.copy()

    def frame(t):
        in_bed(him, t, W, Y, 1.0, head=(0.15, 0.10, 0.06), face=dict(spent=0.9, shut=0.85), L=(0.13, -0.42, 0.90), R=(-0.13, -0.40, 0.90))  # hands down on the blanket, in the foreground
        mid = A([0.0, -0.40, 0.90])  # held still: lowering it pushed his fingertips up through the tray
        ends = {"L": ((0, 0, 1), (-1, -0.15, 0), "hold"), "R": ((0, 0, 1), (1, -0.15, 0), "hold")}  # a hand under each short end, thumbs over the rim
        play(a, t, PA, YA, 2.0, L=tuple(mid + A([0.258, 0.02, -0.054])), R=tuple(mid + A([-0.258, 0.02, -0.054])), palm=ends,
                 lean=((0, (0.08, 0)), (2.0, (0.05, 0)), (3.55, (0.05, 0))),
                 head=((0, (0.0, -0.05, 0)), (2.1, (0.0, -0.10, 0)), (2.5, (0.45, 0.0, 0)), (3.0, (0.40, -0.25, 0)), (3.2, (0.40, 0.02, 0)), (3.4, (0.40, -0.22, 0)), (3.7, (0.0, -0.30, 0))),
                 gaze=((0, (0, 0)), (2.5, (0.5, 0)), (3.6, (0, -0.6))), face=dict(focus=0.7, frown=0.2, dread=((2.4, 0.0), (3.0, 0.2))))
        kit.location, kit.rotation_euler = V(tuple(world_of(a, mid))), (0, 0, YA)
        play(b, t, PB, YB, 3.0,
             head=((0, (0.0, 0.0, 0)), (2.2, (0.0, -0.05, 0)), (2.5, (-0.55, -0.05, -0.08)), (3.4, (-0.55, -0.02, -0.10)), (3.9, (-0.1, -0.20, 0))),
             gaze=((0, (0, 0)), (2.5, (-0.6, 0)), (3.9, (-0.2, -0.4))), face=dict(frown=((2.2, 0.1), (2.6, 0.6)), dread=((2.2, 0.0), (2.6, 0.5)), plead=((2.4, 0.0), (2.8, 0.3))))
    return frame  # camera locked


def chair(c, yaw, back=True):
    """A plain wooden ward chair (back=False: a stool); seat height fits a puppet sitting with crouch=SIT."""
    W, w = (lambda q: A(c, float) + rz(yaw) @ A(q, float)), wood("wardchair", (0.20, 0.10, 0.045))  # noqa: E731
    box(W((0, 0, 0.47)), (0.40, 0.38, 0.05), w, 0.02, (0, 0, yaw))
    if back:
        box(W((0, 0.17, 0.80)), (0.38, 0.04, 0.48), w, 0.02, (0, 0, yaw))
    for x in (-0.17, 0.17):
        for y in (-0.15, 0.16):
            box(W((x, y, 0.23)), (0.04, 0.04, 0.46), w, 0.01, (0, 0, yaw))


def shot_13():
    """Morning. The same bed, made and empty; the apparatus unused on the side table. Friend 1 sits beside it near the pillow, the closed
    notebook in his hands, eyes down; seen low from across the bed, his sad face beside the empty pillow."""
    ward("morning")
    Y = -math.pi / 2
    bed(CARRION_BED, Y, made=True, used=False)
    T = A([1.22, -1.02, 0])  # on his far side from the pillow, so he sits right by it
    table_lamp(T, None)  # the tray needs the whole top
    kit = apparatus()
    kit.location = V(tuple(T + A([0, 0, 0.68])))
    kit.rotation_euler, kit.scale = (0, 0, 0.0), (1.10, 1.10, 1.10)
    f1 = friend(1)
    P1 = A([1.88, -0.86, 0])
    Y1 = toward(P1, A([2.20, 0.0, 0]))  # turned to the pillow
    chair(P1 + rz(Y1) @ A([0, 0.06, 0]), Y1, back=False)  # a stool: a chair back read as a loose bar behind him
    book = group(notebook((0, 0, 0), open_=False), "book")
    AIM = A([1.80, -0.45, 0.88])  # between his face and the pillow
    cam = camera((1.98, 1.45, 1.14), tuple(AIM), 34, 2.3, (1.5, -0.85, 1.1))  # low, across the bed: his face, not the top of his head
    S.view_settings.exposure = -0.55  # morning through the windows: keep the plaster from burning out
    p0 = cam.location.copy()

    def frame(t):
        breath = 0.003 * math.sin(2 * math.pi * t / 3.6)  # about 2 px at full size
        lap = (0.0, -0.33, 0.86 + breath)  # the closed book held upright in his lap, hands around it
        play(f1, t, P1, Y1, 2.0, crouch=SIT, lean=(0.22, 0), L=(0.09, -0.30, 0.80), R=(-0.09, -0.30, 0.80),
             head=((0, (0.0, -0.22, 0.0)), (1.8, (0.0, -0.28, 0.0)), (3.0, (0.05, -0.30, 0.03))),  # pitch > 0 looks up: bowed, but the face reads
             gaze=((0, (0, -0.9)),), face=dict(grief=0.75, spent=0.4, shut=((0, 0.2), (2.0, 0.55))))
        rot_to(book, Y1, 1.05)
        book.location = V(tuple(world_of(f1, lap)))
        cam.location = p0 + (V(tuple(AIM)) - p0) * 0.03 * t  # a slow push in
    return frame


def world_of_at(at, yaw, size, q):
    """world_of before the actor has been posed (from where he stands)."""
    return A([at[0], at[1], -0.012]) + rz(yaw) @ (A(q, float) * size)


def pen_axes(tip, wrist):
    """Axes for write= that point the pen's nib along tip, with the wrist turned to the side of wrist."""
    _, _, d, w = pen_hand()
    a = [d, unit_(w - d * (w @ d))]
    b = [-unit_(tip), None]
    b[1] = unit_(A(wrist, float) - b[0] * (A(wrist, float) @ b[0]))
    return np.column_stack(b + [np.cross(*b)]) @ np.column_stack(a + [np.cross(*a)]).T


PEN_WRIST = (0, 0.4, -1)  # his thumb and forefinger pinch the handle, the hand behind and below it


def cover(wide=False):
    """The thumbnail: Carrión close behind the lamplit table, looking straight at us, brows up, pleading; right sleeve rolled, the bare
    forearm held out to us, fist closed, inside of the forearm up. Friend 1's bare hand comes in from the left with the lancet, stopped well short of the arm.
    Tall: the top quarter is left clear for the headline. Wide (1280x720, its own framing): the top fifth."""
    if wide:
        S.render.resolution_x, S.render.resolution_y = 1280, 720
    if args.out.endswith(".png"):
        S.render.image_settings.file_format = "PNG"
    H, Y = A([0.56, 0.88, 0]), 0.0
    lamproom(stool=(0.56, 0.98), lampat=(0.80, 0.42), book=False, lampw=18)
    him, f1, tool = carrion(), friend(1), lancet()
    shirt = clay("shirt", SHIRT, 0.8, 0.1)
    W, dW = A([0.30, 0.46, 0.90]), unit_(A([1.0, 0.25, -0.12]))  # the lancet's tip, a hand's width short of his inner forearm
    P1 = A([-0.40, 0.25, 0])  # off frame to the left
    Y1 = toward(P1, W)
    feet0 = stance(H, Y, him.size)
    lamp("AREA", (0.40, -0.30, 1.75), 12, (1.0, 0.86, 0.68), 0.6, look=(0.56, 0.80, 1.22))  # warm light on his face, from the lamp's side of the camera
    if wide:
        camera((0.50, -0.78, 1.50), (0.52, 0.55, 1.09), 22, 4.0, (0.50, 0.55, 0.95))  # from above: he looks up at us
    else:
        camera((0.27, -0.30, 1.56), (0.32, 0.55, 1.16), 36,  # panned left: the lancet's handle and the holding hand come into frame
                4.0, (0.50, 0.55, 0.95))  # close and from above: he looks up at us, the palm-up forearm shows its length

    him.bare = {"R": 0.02}

    def frame(t):
        play(him, 3.0, H, Y, 1.0, crouch=SIT, feet=feet0, R=(-0.10, -0.56, 1.18),  # held out over the table towards us, clear of the top: the forearm shows its length
             palm={"L": ((0, 0, -1), (0.2, -1, 0)), "R": ((0, -0.25, 1), (0.05, -1, -0.15), "relaxed")},  # an open hand, palm up, as for an injection
             head=(0.0, 0.30, 0.0), gaze=(0.0, 0.35), face=dict(plead=0.9, dread=0.25, focus=0.2))  # looking up into the lens
        bare_arm(him, "R", shirt)
        nib = W - dW * 0.16  # held like a pen, far enough back that the whole blade shows
        play(f1, 3.0, P1, Y1, 2.0, R=tuple(frame_of(f1, P1, Y1, W - dW * 0.3)), write={"R": (frame_of(f1, P1, Y1, nib), rz(Y1).T @ pen_axes(dW, PEN_WRIST))}, lean=(0.12, 0), head=(0, 0.2, 0))
        hold_all(tool, W - dW * 0.176 * 1.8, dW)  # scaled: the tip stays where it stops
        for o in tool:
            o.scale = (1.8, 1.8, 1.8)
    return frame


SHOTS = {"01a-plea": shot_01a, "02-ward": shot_02, "06-prep": shot_06, "08-writing": shot_08, "17-lancet": shot_17, "05-suspicion": shot_05, "14-evidence": shot_14, "03-railway": shot_03, "04-warts": shot_04, "15a-clerk": shot_15a, "15b-crowd": shot_15b, "16-today": shot_16, "01b-refused": shot_01b, "01c-anyway": shot_01c, "07-inoculation": shot_07, "09-fever": shot_09, "10-notebook": shot_10, "11-caught": shot_11, "12-transfusion": shot_12, "13-empty-bed": shot_13, "cover-tall": cover, "cover-wide": lambda: cover(wide=True)}

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True, choices=sorted(SHOTS))
ap.add_argument("--out", required=True)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--clip", nargs=2, type=float, help="seconds: render these frames into the folder --out")
ap.add_argument("--at", type=float, nargs="+", default=[1.0])
ap.add_argument("--every", type=int, default=1)
ap.add_argument("--probe", type=int, help="frame-order test: pose this frame fresh, then after the frame before it; print the largest vertex move")
args = ap.parse_args(argv)
setup(args.pct, args.samples)
frame = SHOTS[args.shot]()
if args.probe is not None:
    def verts():
        dg = bpy.context.evaluated_depsgraph_get()
        out = {}
        for o in S.objects:
            if o.type == "MESH":
                e = o.evaluated_get(dg)
                out[o.name] = np.array([e.matrix_world @ v.co for v in e.data.vertices]).reshape(-1, 3)
        return out
    frame(args.probe / FPS)
    a = verts()
    frame((args.probe - 1) / FPS)
    frame(args.probe / FPS)
    b = verts()
    worst = max(((float(np.abs(a[k] - b[k]).max()) if a[k].shape == b[k].shape else 1e9), k) for k in a if k in b)
    print("PROBE", args.shot, args.probe, "max move %.6f m in %s" % worst, flush=True)
    if args.out.endswith(".npz"):  # for a run-to-run check: save the vertices of the fresh pose
        np.savez(args.out, **a)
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
    for a_ in args.at:
        frame(a_)
        S.render.filepath = args.out.replace("%s", f"{a_:g}")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("STILL", a_, round(time.time() - t0, 1), flush=True)
