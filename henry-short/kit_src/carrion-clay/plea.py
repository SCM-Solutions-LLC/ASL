"""Shot 01 of the Carrión short in clay: Lima, 1885. Carrión pleads across a desk with two senior doctors; at 6.2 s they
refuse (one shakes his head, one raises a palm); he turns to us, set on it. Built on the safety-elevator clay kit.
  blender -b --factory-startup -P plea.py -- --out /tmp/x_%s.jpg --at 1 7 9.5 --pct 30 --samples 16
  blender -b --factory-startup -P plea.py -- --out /tmp/frames --clip 0 10 --pct 100 --samples 24   (a stopped run carries on)
The office, its furniture and the faces are invented; no likeness of real people. No text anywhere."""
import argparse
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from head import SIZE  # noqa: E402
from kit import A, FPS, S, Puppet, box, camera, clay, egg, keys, lamp, merge, mesh, planted, setup, spring, stance, wob, world  # noqa: E402
from motion import blink  # noqa: E402

IDLE = {"L": (0.25, -0.07, 0.75), "R": (-0.25, -0.07, 0.75)}
SIT = 0.30  # how far a seated doctor's body sits below standing; his legs are behind the desk's front panel


def wood(name, col):
    """Calm wood: tool marks along x, shallow dents (the kit's wood is busier and shimmers when the camera swings)."""
    return clay(name, col, 0.72, 0.12, grain=0)


def k_(v):
    return v if isinstance(v, (list, tuple)) and v and isinstance(v[0], tuple) else ((0, v),)


def play(p, t, at, yaw, sd, L=None, R=None, head=(0, 0, 0), face=None, gaze=(0, 0), lean=(0, 0), crouch=0.0, feet=None, f=1.5, z=0.6):
    """One actor (the safety-elevator kit's play(), trimmed): arms are springs, head and eyes eased, breath and sway never stop."""
    k, at = p.size, A(at, float)
    sh = (0.014 * wob(t, sd, 0.8), 0.010 * wob(t, sd + 5, 0.7), -0.012 + 0.006 * wob(t, sd + 2, 0.9) - float(keys(t, *k_(crouch))))
    b, ft = planted(at, yaw, k, sh, feet or stance(at, yaw, k))
    hands = {s: spring(t, *k_(v if v is not None else IDLE[s]), f=f, z=z) + 0.007 * A([wob(t, sd + 7), wob(t, sd + 8), wob(t, sd + 9)]) for s, v in (("L", L), ("R", R))}
    fc = {n: float(keys(t, *k_(v))) for n, v in (face or {}).items()}
    p.pose(b, yaw, keys(t, *k_(lean)) + 0.012 * A([wob(t, sd + 1, 0.8), wob(t, sd + 3, 0.8)]), hands, {}, ft,
           keys(t, *k_(head)) + 0.018 * A([wob(t, sd + 3, 0.6), wob(t, sd + 4, 0.7), wob(t, sd + 6, 0.6)]), fc, blink(t, sd), keys(t, *k_(gaze)),
           swing=(0.02 * wob(t - 0.2, sd), 0.02 * wob(t - 0.2, sd + 1)))


def moustache(p, col):
    """A clay moustache under the nose, fixed to the head like the kit's beard (head units: x left, f forward, u up)."""
    V_, F = merge([egg((s * 0.026, 0.104, -0.050), (0.030, 0.016, 0.012)) for s in (-1, 1)])
    o = mesh("moustache", V_ * SIZE, F, clay("whisker", col, 0.75, 0.6))
    o["V"] = 0
    p.extra.append((o, None))


def glow(col, k):
    m = bpy.data.materials.new("sky")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


def office():
    """A consulting room in the Lima medical school: plaster walls with a dark dado, framed diplomas, a bookshelf,
    a curtained window throwing warm light, a desk with papers and an inkwell."""
    world((0.25, 0.18, 0.12), 0.25)
    plaster, dado = clay("plaster", (0.62, 0.50, 0.34), 0.9, 0.12), clay("dado", (0.10, 0.13, 0.09), 0.8, 0.12)
    box((0, 1, -0.05), (8, 8, 0.1), wood("floor", (0.22, 0.10, 0.045)))
    box((0, 2.45, 1.6), (6, 0.1, 3.2), plaster)  # back wall
    box((0, 0.8, 3.2), (6, 4, 0.1), clay("ceiling", (0.55, 0.45, 0.32), 0.9, 0.10))
    box((0, 2.38, 0.45), (6, 0.06, 0.9), dado)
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
    for x in (-0.48, 0.48):  # the doctors' high chair backs
        box((x, 1.92, 0.95), (0.52, 0.07, 1.1), wood("chair", (0.12, 0.05, 0.025)), 0.03)
    # light: a warm key from the window side, a soft fill from the room, a faint front light
    lamp("AREA", (-1.4, 2.0, 2.4), 320, (1.0, 0.75, 0.48), 1.2, (0.0, 0.6, 1.2))
    lamp("AREA", (1.6, -1.5, 2.0), 60, (1.0, 0.86, 0.72), 2.0, (0.2, 1.0, 1.3))
    lamp("AREA", (0.0, -2.5, 1.6), 25, (0.9, 0.85, 0.8), 2.5, (0.0, 1.0, 1.4))


def shot():
    office()
    black, grey, white = (0.012, 0.010, 0.009), (0.30, 0.29, 0.28), (0.55, 0.54, 0.52)
    him = Puppet(5, "m", "tan", "part", black, (0.035, 0.035, 0.042), (0.09, 0.09, 0.10), (0.035, 0.035, 0.042), size=1.0)
    d1 = Puppet(7, "m", "fair", "ring", grey, (0.030, 0.026, 0.026), (0.22, 0.18, 0.14), (0.04, 0.04, 0.04), beard=True, size=1.04)
    d2 = Puppet(9, "m", "fair", "part", white, (0.028, 0.032, 0.042), (0.30, 0.05, 0.04), (0.04, 0.04, 0.04), size=1.02)
    moustache(d2, white)
    D1, D2, H = A([0.48, 1.62, 0]), A([-0.48, 1.62, 0]), A([-0.30, 0.30, 0])  # d1 (beard) sits on our right, d2 on our left
    desk_k = 0.79 + SIT  # the desk top in a seated doctor's own frame
    rest_L, rest_R = (0.17, -0.30, desk_k), (-0.17, -0.30, desk_k)
    Y0, Y1 = math.pi, 0.55  # Carrión faces the doctors, then turns three-quarter to the camera
    feet0, feet1 = stance(H, Y0, 1.0), stance(H, Y1, 1.0)

    def his_feet(t):
        """Two steps of the turn: each foot lifts and lands where the new stance needs it."""
        out = {}
        for s, (a, b) in (("L", (8.05, 8.45)), ("R", (8.40, 8.80))):
            u = float(keys(t, (a, 0.0), (b, 1.0)))
            out[s] = feet0[s] * (1 - u) + feet1[s] * u + A([0, 0, 0.06 * math.sin(math.pi * u)])
        return out

    p0, l0 = V((1.6, -1.6, 1.40)), V((-0.22, 1.45, 0.85))  # from his right: neither doctor is behind him
    cam = camera(tuple(p0), tuple(l0), 31, 2.8, (0.0, 1.5, 1.2))
    d_end = V((math.sin(Y1), -math.cos(Y1), 0))  # the way he faces at the end

    def frame(t):
        # Carrión: two open hands with beats on his words, then the arms drop and he turns to us
        beat = lambda s, x: ((0.2, IDLE[s]), (0.9, (x * 0.17, -0.40, 1.02)), (1.8, (x * 0.20, -0.44, 1.10)), (2.6, (x * 0.15, -0.40, 1.00)),  # noqa: E731
                             (3.6, (x * 0.21, -0.45, 1.12)), (4.6, (x * 0.16, -0.40, 1.02)), (5.6, (x * 0.20, -0.43, 1.08)), (6.3, (x * 0.18, -0.40, 1.04)),
                             (6.9, (x * 0.20, -0.30, 0.88)), (7.4, (x * 0.21, -0.28, 0.86)), (8.0, IDLE[s]))
        play(him, t, H, float(keys(t, (8.0, Y0), (8.9, Y1))), 1.0, L=beat("L", 1), R=beat("R", -1), feet=his_feet(t),
             head=((0, (0, -0.22, 0)), (2.0, (0.05, -0.18, 0.04)), (4.0, (-0.05, -0.20, -0.03)), (6.2, (0, -0.20, 0)), (7.2, (0, -0.30, 0.05)),
                   (8.0, (0.0, -0.25, 0)), (8.7, (0.10, 0.02, 0)), (9.3, (0.04, 0.06, 0))),
             gaze=((0, (0, -0.2)), (7.0, (0, -0.2)), (7.6, (0, -0.45)), (8.4, (0.2, 0.0)), (9.0, (0, 0))),
             face=dict(plead=((0, 0.55), (6.2, 0.7), (7.4, 0.8), (8.4, 0.1)), focus=((8.0, 0.0), (9.0, 0.65)), frown=((8.2, 0.0), (9.0, 0.25))),
             lean=((0, (-0.04, 0)), (3.0, (-0.07, 0)), (7.4, (0.02, 0)), (9.0, (0, 0))))
        # d1 (beard, our right): listens, then shakes his head 6.3 to 7.9 s, one hand lifting off the desk
        shake = 0.32 * math.sin(math.tau * 1.9 * (t - 6.3)) * float(keys(t, (6.25, 0), (6.5, 1), (7.6, 1), (8.0, 0)))
        hb = keys(t, (0, (-0.05, -0.05, 0)), (6.2, (-0.05, -0.08, 0))) + A([shake, 0, 0])
        play(d1, t, D1, 0.05, 2.0, L=rest_L, R=((6.0, rest_R), (6.6, (-0.20, -0.28, desk_k + 0.06))), crouch=SIT, head=tuple(hb),
             face=dict(frown=((5.5, 0.15), (6.4, 0.85)), focus=((0, 0.3), (6.0, 0.3))), lean=((0, (0, 0)), (6.3, (0.05, 0))))
        # d2 (moustache, our left): hands on the desk, then an open palm pushed out in front of his chest towards Carrión, clear of his face, held, lowered as Carrión turns
        play(d2, t, D2, -0.05, 3.0, L=((6.15, rest_L), (6.7, (0.08, -0.50, desk_k + 0.14)), (8.0, (0.08, -0.50, desk_k + 0.12)), (8.8, rest_L)), R=rest_R, crouch=SIT,
             head=((0, (0.05, -0.06, 0)), (6.2, (0.05, -0.06, 0)), (6.6, (0.02, 0.02, -0.06)), (8.6, (0.0, -0.10, 0))),
             face=dict(frown=((5.8, 0.1), (6.5, 0.7)), focus=((0, 0.25),)), lean=((6.1, (0, 0)), (6.7, (-0.06, 0)), (8.6, (0, 0))), f=1.8)
        # camera: over his shoulder onto the desk, then round in front of him to his three-quarter face
        u = float(keys(t, (7.8, 0.0), (10.0, 1.0)))
        face_c = V(tuple(him.eyes)) + V((0, 0, -0.04))
        p1 = face_c + d_end * 1.05 + d_end.cross(V((0, 0, 1))) * 0.25 + V((0, 0, -0.06))
        cam.location = p0.lerp(p1, u) + V((0, 0.012 * t * (1 - u), 0))
        look = l0.lerp(face_c + V((0, 0, -0.10)), u)
        cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (V((0.0, 1.5, 1.2)).lerp(face_c, float(keys(t, (6.0, 0.0), (8.6, 1.0)))) - cam.location).length
    return frame


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--clip", nargs=2, type=float)
ap.add_argument("--at", type=float, nargs="+", default=[1.0])
args = ap.parse_args(argv)
setup(args.pct, args.samples)
frame = shot()
if args.clip:
    Path(args.out).mkdir(parents=True, exist_ok=True)
    for f in range(round(args.clip[0] * FPS), round(args.clip[1] * FPS)):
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
