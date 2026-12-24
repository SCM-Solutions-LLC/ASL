"""What each figure does, as functions of time for acting.bake. Figure space: x to the figure's left, -y ahead, z up.
Figures that touch each other share one space and are played at the same spot."""
from math import cos, pi as PI, sin, tau as TAU

from acting import K, alive, belts, buttons, mix, neck, swing, tails, tailcoat, walk
from people import CAST, CASTAWAYS

st = lambda x=0.105, y=0.06, z=0.0, yaw=0.13, pitch=0.0: (x, y, z, yaw, pitch)
HANG = ("dir", (0.15, 0.02, -1), (0.05, 0.22, -1))
blend = lambda a, b, u: ("blend", a, b, u)
up2 = lambda x: 0.5 - 0.5 * cos(x)


# ---------------------------------------------------------------- the deck, 1815
def lady_child(t):
    """Looks out to sea, feels the tug, turns and bends to the child, a hand to its cheek."""
    a, b = K(t, (0.5, 0.0), (1.3, 1.0)), K(t, (1.0, 0.0), (2.2, 1.0))
    tug = 0.05 * sin(t * 6.2) * K(t, (0, 1.0), (1.7, 0.25))
    return dict(yaw=K(t, (0.5, 0.0), (1.8, 0.72)), twist=0.20 * a, look=K(t, (0, -0.55), (0.45, -0.45), (1.15, 0.35)), nod=K(t, (0, -0.05), (0.6, 0.0), (1.4, 0.45), (3.0, 0.40), (3.6, 0.5)),
                lean=0.03 + 0.50 * b, drop=0.015 + 0.02 * b, feet={"L": st(0.10, 0.05, yaw=0.3), "R": st(-0.10, 0.10, yaw=-0.05)},
                **{"arm.L": ("to", (0.36 + tug, -0.16, 0.70 - 0.02 * b), (0.5, -0.6, -0.4)), "palm.L": 0.4,
                   "arm.R": ("to", mix((-0.20, -0.10, 0.76), (0.47, -0.42, 0.93 + 0.02 * sin(t * 4)), b), (0.35, -0.3, -1)), "fist.R": 0.1})


def child_tug(t):
    """Hangs on her hand, pulling and bobbing, looking up at her."""
    k = K(t, (0, 1.0), (1.7, 0.25))
    tug = 0.05 * sin(t * 6.2) * k
    bob = abs(sin(t * 6.2)) * k
    s = sin(t * 3.1) * k
    return dict(pos=(0.66 + tug, -0.40), yaw=-1.15, lean=-0.14 * k, twist=0.2 * s, look=0.25, nod=-0.42 + 0.06 * sin(t * 2.5), drop=0.01 + 0.03 * bob,
                feet={"L": (0.66 + 0.02, -0.40 - 0.07, 0.05 * max(0, s), -1.0, 0.4 * max(0, s)), "R": (0.66 + 0.05, -0.40 + 0.07, 0.05 * max(0, -s), -1.3, 0.4 * max(0, -s))},
                **{"arm.R": ("to", (0.40 + tug, -0.19, 0.66), (0.5, -0.4, -0.8)), "arm.L": ("dir", (0.4, 0.2 + 0.4 * s, -1), (0.2, 0.7, -0.2 + 0.4 * s))})


def run(dist, T, t0=-0.4, step=0.55):
    def f(t):
        p = walk(t, (0, 0), (0, -dist), t0, T, step=step, width=0.05, lift=0.13, soft=0.08)
        s = p["swing"]
        p.update(lean=0.16, look=0.25 * sin(t * 1.7), nod=-0.12, drop=p["drop"] + 0.02)
        p["arm.L"] = ("dir", (0.22, 0.65 * s, -0.8), (-0.1, 0.75 + 0.3 * s, 0.35 + 0.3 * s))
        p["arm.R"] = ("dir", (0.22, -0.65 * s, -0.8), (-0.1, 0.75 - 0.3 * s, 0.35 - 0.3 * s))
        return p
    return f


def stroll(dist, T, t0=-0.6, step=0.58, look=0.0, arm=None, amp=0.8):
    def f(t):
        p = walk(t, (0, 0), (0, -dist), t0, T, step=step)
        p.update(look=look + K(t, (0.8, 0.0), (1.5, 0.35), (2.6, 0.3), (3.3, 0.0)) * (1 if look >= 0 else -1), nod=0.04)
        if arm:
            p.update(arm)
        return swing(p, amp)
    return f


def crutch(t):
    """An invalid soldier: weight on the crutch, eases the bad leg, wipes his brow, looks up at the sails."""
    w = K(t, (0, 0.0), (0.9, 1.0), (1.9, 0.2), (2.9, 0.9), (3.7, 0.4))
    b = K(t, (0.7, 0.0), (1.4, 1.0), (2.2, 1.0), (2.9, 0.0))
    return dict(pos=(-0.035 - 0.035 * w, 0.0), side=-0.07 - 0.07 * w, lean=0.10 + 0.03 * w, drop=0.02 + 0.012 * w, look=K(t, (0, 0.4), (0.9, 0.1), (2.3, 0.1), (3.0, -0.55)), nod=K(t, (0, 0.1), (1.2, 0.30), (2.2, 0.28), (3.0, -0.25)),
                feet={"R": st(-0.10, 0.05), "L": st(0.13, 0.02, 0.0, 0.25, 0.32 + 0.10 * w)}, roll=-0.05,
                **{"arm.R": ("to", (-0.265, -0.03, 0.80), (0.5, -0.9, -0.2)), "fist.R": 0.9, "shrug.R": 0.12, "arm.L": ("to", mix((0.27, -0.08, 0.78), (0.01 + 0.035 * sin(t * 6), -0.215, 1.43), b), (0.9, 0.0, -0.35)), "fist.L": 0.3})


def haul(rate=1.0, look=-0.35, x=0.0, y=-0.36, hi=1.72, lo=0.98, ph=0.0, turn_at=None):
    """Hand over hand down a rope hanging in front, the whole back in it."""
    def f(t):
        a = (t * rate + ph) % 1.0
        p, z = {}, {}
        for s, o, sx in (("L", 0.0, 1), ("R", 0.5, -1)):
            q = (a + o) % 1.0
            if q < 0.60:  # pulling down, hand closed
                u = q / 0.60
                u = u * u * (3 - 2 * u)
                h, out, fist = hi + (lo - hi) * u, 0.0, 1.0
            else:  # opens and goes up beside the rope
                u = (q - 0.60) / 0.40
                e = u * u * (3 - 2 * u)
                h, out, fist = lo + (hi - lo) * e, sin(PI * u), 1.0 - 0.8 * sin(PI * u)
            z[s] = h
            p["arm." + s] = ("to", (x + sx * (0.045 + 0.12 * out), y + 0.05 + 0.10 * out, h - 0.10), (0.9, -0.3, -0.5))
            p["fist." + s] = fist
        d = (z["L"] - z["R"]) / (hi - lo)
        dip = up2(2 * TAU * a + 0.8)
        lk = turn_at(t) if turn_at else (look, 0.0)
        return dict(p, lean=0.12 + 0.12 * dip, drop=0.035 + 0.055 * dip, twist=-0.16 * d, side=0.05 * d, nod=lk[0] + 0.08 * dip, look=lk[1], alive=0.4, feet={"L": st(0.13, -0.10, yaw=0.15), "R": st(-0.13, 0.20, yaw=-0.3, pitch=0.18 * dip)})
    return f


def talker(seed=0, other=1):
    """A 4 s loop of easy talk: one hand explains, weight shifts, a look round."""
    def f(t):
        w = TAU * t / 4
        a = up2(w + seed)
        b = 0.5 + 0.5 * sin(2 * w + seed)
        p = {"arm." + "LR"[seed % 2]: blend(HANG, ("dir", (0.25, 0.35, -0.9), (0.15 + 0.4 * b, 0.9, 0.15 + 0.35 * b)), 0.25 + 0.75 * a)}
        return dict(p, look=0.35 * sin(w + seed * 2) * other, nod=0.08 * sin(3 * w), twist=0.12 * sin(w + seed), pos=(0.025 * sin(w + 1), 0), lean=0.04 + 0.03 * b, side=0.04 * sin(w + 1), drop=0.014)
    return f


# ---------------------------------------------------------------- the owner's office: world space, desk top at 0.78
CAP, OWN = (0.10, -0.74), (0.0, 0.60)
BOX = lambda t: K(t, (0.10, -0.20), (0.95, 0.05), (2.25, 0.05), (2.95, -0.25))
c_ = lambda x, y, z: (CAP[0] - x, CAP[1] - y, z)  # world to the captain's space (he faces +y)
o_ = lambda x, y, z: (x - OWN[0], y - OWN[1], z)


def master(t):
    """Slides the clock across with the far hand, waits, and takes the refusal."""
    y = BOX(t)
    on = K(t, (1.05, 1.0), (1.55, 0.0), (2.45, 0.0), (2.85, 0.0))
    ask = K(t, (1.05, 0.0), (1.6, 1.0), (2.3, 1.0), (3.0, 0.0))  # the open hand: please
    sad = K(t, (2.6, 0.0), (3.4, 1.0))
    push = c_(0.13, y - 0.19, 0.90)
    say = ask * max(0.0, sin(t * 10.5))
    return dict(face={"plead": ask + 0.35 * on, "say": 0.7 * say, "frown": sad, "mouth-compression": 0.5 * sad}, breath=1.0 + 1.6 * sad, lean=K(t, (0, 0.16), (0.95, 0.34), (1.6, 0.22), (2.6, 0.20), (3.4, 0.10)), look=K(t, (0.7, 0.05), (1.3, -0.05)), nod=K(t, (0, 0.30), (0.7, 0.24), (1.2, -0.02), (2.5, 0.0), (3.4, 0.62)), drop=0.02 + 0.03 * sad, roll=0.05 * ask,
                feet={"L": st(0.12, -0.10, yaw=0.1), "R": st(-0.12, 0.10, yaw=-0.2, pitch=0.10)},
                **{"arm.R": ("to", mix(mix((-0.24, -0.16, 0.84), c_(0.26, -0.30, 1.02 + 0.02 * sin(t * 5)), ask), push, on), (0.7, -0.3, -0.7)), "palm.R": 0.9 * ask,
                   "arm.L": ("to", (0.25, -0.03, 0.79), (0.7, 0.7, -0.3)), "fist.L": 0.35, "shrug.L": -0.10 * sad, "shrug.R": -0.10 * sad, "wrist.R": mix((0.0, 1, 0.25), (0.1, 1, -0.05), on)})


def owner(t):
    """Seated. Bends to look, sits back, shakes the head with a palm up, and pushes the clock away."""
    y = BOX(t)
    see = K(t, (0.35, 0.0), (0.9, 1.0), (1.05, 1.0), (1.4, 0.0))
    no = K(t, (1.05, 0.0), (1.25, 1.0), (3.2, 1.0), (3.8, 0.2))
    stop = K(t, (1.0, 0.0), (1.4, 1.0), (2.0, 1.0), (2.3, 0.0))
    push = K(t, (1.95, 0.0), (2.28, 1.0), (3.0, 1.0), (3.6, 0.0))
    w = sin((t - 1.15) * 8.4)
    rest = o_(-0.22, 0.24, 0.815), o_(0.24, 0.22, 0.815)
    palm = o_(-0.17 + 0.04 * w * stop, 0.20, 1.13)
    say = max(0.0, sin((t - 1.1) * 9.5)) * no * (1 - push)
    return dict(face={"focus": see, "frown": 0.9 * no + 0.25 * (1 - no) * (1 - see), "say": 0.75 * say, "shut": 0.45 * stop * (1 - see)}, breath=1.2, drop=0.36, lean=0.08 + 0.24 * see - 0.05 * stop + 0.26 * push, look=0.55 * no * w, nod=0.02 + 0.36 * see - 0.04 * no, side=0.03 * no, roll=0.04 * no * w,
                feet={"L": st(0.13, -0.36), "R": st(-0.13, -0.32)}, alive=0.4,
                **{"arm.R": ("to", mix(mix(rest[0], palm, stop), o_(-0.13, y + 0.19, 0.90), push), (0.8, -0.4, -0.5)), "arm.L": ("to", mix(rest[1], o_(0.11, y + 0.19, 0.90), push), (0.8, -0.4, -0.5)),
                   "wrist.R": mix(mix((-0.4, 1, -0.10), (0.0, 0.25, 1), stop), (0.0, 1, 0.55), push), "wrist.L": mix((-0.4, 1, -0.10), (0.0, 1, 0.55), push), "fist.R": 0.15 * (1 - stop), "fist.L": 0.15})


# ---------------------------------------------------------------- survivors
def stagger(t):
    """Up from the surf, bent, each step a little wrong; then hands to the knees."""
    p = walk(t, (0, 0), (0, -2.0), -0.5, 3.1, step=0.42, width=0.13, lift=0.05, soft=0.12)
    d = K(t, (2.9, 0.0), (3.9, 1.0))
    p.update(lean=0.34 + 0.10 * sin(t * 2.7) + 0.42 * d, side=0.12 * sin(t * 3.1), nod=0.35 + 0.15 * sin(t * 2.2), look=0.2 * sin(t * 1.3), drop=p["drop"] + 0.05 + 0.03 * abs(sin(t * 3)) + 0.05 * d, yaw=p["yaw"] + 0.12 * sin(t * 1.9))
    p.update(face={"spent": 1.0, "strain": 0.45 * abs(sin(t * 3)) * (1 - d), "mouth-open": 0.25 * d}, breath=3.0)
    a = 0.35 * sin(t * 3.1)
    y = p["pos"][1]
    k = lambda sx: ("to", (sx * 0.15, y - 0.16, 0.56), (0.9, 0.1, 0.2))
    if d > 0:
        p["arm.L"], p["arm.R"] = (("to", mix((sx * 0.30, y - 0.30, 0.72), k(sx)[1], d), (0.9, 0.1, 0.0)) for sx in (1, -1))
    else:
        p["arm.L"], p["arm.R"] = (("to", (sx * (0.30 + 0.10 * sin(t * 3.1 + sx)), y - 0.30 - 0.12 * a * sx, 0.72 + 0.10 * a * sx), (0.9, 0.1, 0.0)) for sx in (1, -1))
    return p


def sitter(t):
    """Lying back on his elbows, helped until he sits up and holds the helper's arm."""
    u = K(t, (0.7, 0.0), (2.7, 1.0))
    c = 0.04 * sin(t * 9) * K(t, (2.4, 0.0), (2.7, 1.0), (3.0, 1.0), (3.3, 0.0))  # coughs
    v = K(t, (2.8, 0.0), (3.6, 1.0))  # then he puts a hand over his face
    return dict(face={"spent": 0.9, "strain": 14 * abs(c) + 0.5 * u * (1 - u) * 4, "grief": 0.4 * u}, breath=2.6, drop=0.73, sit=-0.75 + 0.68 * u, lean=-0.10 + 0.55 * u + c, nod=0.45 - 0.05 * u + c + 0.12 * v + 0.03 * v * sin(t * 6), look=0.15 * v, alive=0.3,
                feet={"L": (0.14, -0.55, 0, 0.2, 0), "R": (-0.12, -0.70, 0, -0.1, -0.1)}, **{"knee.L": (0.3, 0.3, 1), "knee.R": (0.2, 0.3, 1),
                "arm.R": ("to", mix(mix((-0.34, 0.34, 0.06), (-0.16, -0.40, 0.34), u), (-0.05, -0.335, 0.575), v), (0.8, -0.6 + 0.4 * v, 0.2 - 0.9 * v)), "wrist.R": mix(mix((0.1, -0.4, -0.9), (-0.3, 0.9, -0.3), u), (-0.35, 0.05, 1.0), v), "fist.R": 0.25, "arm.L": ("to", mix((0.33, 0.30, 0.08), (0.30, -0.20, 0.52), u), (0.8, -0.4, -0.2))})


def helper(t):
    """Kneels beside him, an arm behind his back, and lifts."""
    u = K(t, (0.7, 0.0), (2.7, 1.0))
    X = 0.60
    return dict(face={"plead": 0.8, "strain": 2.4 * u * (1 - u), "say": 0.5 * max(0.0, sin(t * 7)) * u}, breath=2.0, pos=(X - 0.02 * u, 0.10), yaw=-PI / 2, drop=0.44 - 0.03 * u, lean=0.50 - 0.28 * u, look=-0.1, nod=0.42 - 0.12 * u + 0.05 * sin(t * 3), alive=0.3,
                feet={"L": (X - 0.34, -0.06, 0, -PI / 2, 0), "R": (X + 0.36, 0.22, 0.0, -PI / 2, 0.9)}, **{"knee.L": (0.15, 1, 0.6), "knee.R": (0.0, 1, -0.5),
                "arm.R": ("to", mix((0.16, 0.34, 0.30), (0.10, 0.22, 0.52), u), (0.6, -0.5, -0.4)), "arm.L": ("to", mix((0.26, -0.02, 0.36), (0.27, -0.14, 0.50), u), (0.7, -0.4, -0.4)), "fist.L": 0.3})


spin = lambda p, a: (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])


def to_sea(t):
    """Turns round to the water, step by step, a hand to the brow."""
    a, b, c = K(t, (0.5, 0.0), (1.2, 1.0)), K(t, (1.0, 0.0), (1.7, 1.0)), K(t, (0.4, 0.0), (1.9, 1.0))
    l1, l2 = sin(PI * a) * 0.05, sin(PI * b) * 0.05
    h = K(t, (1.8, 0.0), (2.7, 1.0))
    Y = 1.5
    return dict(face={"grief": 0.9}, breath=1.8, yaw=Y * c, twist=0.35 * (c - b) + 0.1 * a, look=K(t, (0.1, 0.0), (0.9, 0.5), (1.9, 0.05), (3.0, -0.1), (4.0, 0.25)), nod=K(t, (0, 0.40), (1.2, 0.05), (2.6, -0.05)), lean=0.08, drop=0.03,
                feet={"L": (0.105 * cos(Y * a) - 0.03 * sin(Y * a), 0.105 * sin(Y * a) + 0.03, l1, 0.13 + Y * a, 3 * l1), "R": (-0.105 * cos(Y * b) - 0.03 * sin(Y * b), -0.105 * sin(Y * b) + 0.03, l2, -0.13 + Y * b, 3 * l2)},
                **{"arm.R": ("to", spin(mix((-0.26, -0.06, 0.78), (-0.09, -0.20, 1.50), h), Y * c + 0.35 * (c - b)), (0.9, 0.1, -0.3))})


def huddle(t):
    """Sits with arms round the knees, rocking, then lifts the head."""
    h = K(t, (1.2, 1.0), (2.4, 0.0))
    r = 0.022 * sin(t * 1.7) + 0.012 * sin(t * 2.9 + 1)
    sob = 0.035 * abs(sin(t * 7.5)) * h
    up = 1 - h
    return dict(face={"grief": 0.95, "shut": 0.95 * K(t, (1.5, 1.0), (2.5, 0.0), (3.35, 0.0), (3.55, 0.9), (3.8, 0.0)), "awe": 0.25 * up}, breath=1.6 + h, gaze=(0.0, -0.18 * up),
                drop=0.73, sit=-0.12 + r, lean=0.42 + 0.10 * h + sob, nod=0.10 + 0.55 * h - 0.10 * K(t, (2.8, 0.0), (4.2, 1.0)), look=K(t, (2.0, 0.0), (3.4, 0.7)), roll=0.10 * up, alive=0.3, feet={"L": (0.11, -0.42, 0, 0.1, 0), "R": (-0.11, -0.44, 0, -0.1, 0)},
                **{"knee.L": (0.1, 0.3, 1), "knee.R": (0.1, 0.3, 1), "arm.L": ("to", (-0.02, -0.40, 0.30), (0.9, 0.0, -0.2)), "arm.R": ("to", (0.05, -0.36, 0.26), (0.9, 0.0, -0.2))})


def straighten(t):
    """Hands on knees, getting his breath; stands up, wipes his face, looks at the others."""
    u = K(t, (0.8, 0.0), (2.0, 1.0))
    w = K(t, (2.0, 0.0), (2.7, 1.0), (3.4, 1.0), (4.1, 0.0))
    b = 0.03 * sin(t * 5.5) * (1 - 0.6 * u)
    cover = K(t, (2.0, 0.0), (2.6, 1.0))
    k = lambda sx: (sx * 0.15, -0.17, 0.55)
    p = dict(lean=0.80 - 0.74 * u + b, drop=0.10 - 0.08 * u, nod=K(t, (0.8, 0.30), (2.0, -0.05), (2.7, 0.2), (3.5, 0.1)), look=K(t, (2.9, 0.0), (3.8, 0.6)), feet={"L": st(0.15, 0.02, yaw=0.2), "R": st(-0.15, 0.08, yaw=-0.2)})
    p["arm.L"] = ("to", mix(k(1), (0.25, -0.08, 0.80), u), (0.9, -0.2, 0))
    p["face"], p["breath"] = {"spent": 1 - cover, "grief": cover, "shut": 0.9 * cover}, 2.8 - 1.2 * u
    p["nod"] = p["nod"] + 0.35 * cover
    p["arm.R"] = ("to", mix(mix(k(-1), (-0.25, -0.08, 0.80), u), (-0.045 + 0.008 * sin(t * 6), -0.225, 1.45), cover), (0.9, 0.1, -0.5))  # he covers his face
    return p


# ---------------------------------------------------------------- the deck as she strikes (at HIT seconds)
HIT = 1.2
JOLT = lambda t, d=0.0, rest=0.4: K(t, (HIT + d, 0.0), (HIT + d + 0.28, 1.0), (HIT + d + 1.1, rest), (HIT + d + 1.9, rest + 0.12), (HIT + d + 3.0, rest))


def scott(t):
    """Charles Scott on a rope: braced, thrown against it, looks round at the mast, reaches out to the others, holds on again."""
    j, sh = JOLT(t), 0.012 * sin(t * 9.0)
    r = K(t, (2.35, 0.0), (2.85, 1.0), (3.75, 1.0), (4.25, 0.0))
    w = K(t, (HIT, 0.0), (HIT + 0.35, 1.0))
    hold = lambda x, z: (x + sh, -0.36, z - 0.10 * j)
    hit, call = K(t, (HIT - 0.02, 0.0), (HIT + 0.14, 1.0), (HIT + 0.75, 0.0)), K(t, (2.35, 0.0), (2.75, 1.0), (3.7, 1.0), (4.2, 0.0))
    scared = K(t, (0, 0.45), (HIT, 0.55), (HIT + 0.5, 1.0), (4.7, 0.9)) * (1 - hit)
    says = max(0.0, sin(t * 11)) * call
    return dict(face={"fear": scared * (1 - 0.35 * call), "strain": 0.95 * hit + 0.25 * j * (1 - hit), "shout": 0.60 * call * (0.45 + 0.55 * says)}, breath=2.6,
                pos=(0.05 * j + 0.012 * sin(t * 1.6), -0.05 * j), lean=0.10 + 0.30 * j, side=-0.10 * j + 0.10 * r, twist=-0.25 * r, drop=0.03 + 0.055 * j,
                look=K(t, (0, 0.35), (0.7, 0.25), (1.35, -0.15), (1.9, -0.95), (2.4, -0.90), (2.9, -0.75), (3.8, -0.55), (4.3, 0.15)), nod=K(t, (0, -0.12), (1.2, 0.0), (1.5, 0.42), (2.0, -0.28), (2.6, -0.05), (4.3, 0.05)) - 0.25 * j,
                feet={"L": st(0.16 + 0.05 * w, 0.03 - 0.05 * w, 0.03 * sin(PI * w), 0.30), "R": st(-0.15, 0.12, yaw=-0.30, pitch=0.12 * j)},
                **{"arm.L": ("to", hold(0.075, 1.80), (1.0, 0.1, -0.5)), "wrist.L": (-1.0, 0.45, 0.15), "fist.L": 1.0, "arm.R": ("to", mix(hold(-0.075, 1.10), (-0.60, -0.16, 1.32 + 0.03 * sin(t * 8)), r), (0.9, -0.3, -0.6)), "wrist.R": mix((-1.0, 0.45, 0.10), (0.7, 0.6, 0.15), r), "fist.R": 1.0 - 0.9 * r})


def stroke(t, T=1.05, a=2.1, b=3.05):
    """The plane on the plank: (x, height). Two strokes, a pause from a to b while he looks up, and on."""
    u = t / T if t < a else a / T if t < b else (t - b + a) / T
    u %= 1.0
    if u < 0.58:
        q = u / 0.58
        return -0.26 + 0.56 * q * q * (3 - 2 * q), 0.0
    q = (u - 0.58) / 0.42
    return 0.30 - 0.56 * q * q * (3 - 2 * q), 0.035 * sin(PI * q)


def carpenter(t):
    """Charles Scott at his trade: planes a plank lying across in front of him, looks up, and goes on."""
    x, z = stroke(t)
    up = K(t, (1.95, 0.0), (2.45, 1.0), (3.0, 1.0), (3.45, 0.0))
    h = 0.945 + z
    glad = K(t, (2.15, 0.0), (2.75, 1.0), (3.3, 0.7), (4.4, 0.35))
    return dict(face={"focus": 1.0 - up, "smile": 0.7 * glad, "mouth-corner-puller": 0.45 * glad, "mouth-open": 0.10 * glad, "mouth-parling": 0.10 * up}, breath=1.5, gaze=(-0.10 * up, 0.26 * (1 - up) - 0.06 * up),
                pos=(0.35 * x - 0.02, 0.0), lean=0.30 + 0.10 * x - 0.10 * up, twist=0.45 * x, side=0.10 * x, drop=0.05 + 0.03 * abs(x), look=0.35 * x * (1 - up) - 0.42 * up, nod=0.16 * (1 - up) - 0.10 * up,
                feet={"L": st(0.24, -0.02, yaw=0.45), "R": st(-0.22, 0.10, yaw=-0.25, pitch=0.25 * max(0, x))},
                **{"arm.R": ("to", (x - 0.13, -0.36, h + 0.01), (0.8, -0.6, 0.0)), "wrist.R": (-0.8, 0.5, -0.35), "fist.R": 0.75, "arm.L": ("to", (x + 0.15, -0.35, h + 0.02), (0.9, -0.2, 0.0)), "wrist.L": (-0.75, 0.55, -0.45), "fist.L": 0.6})


def shelter(t):
    """A mother bent over her child, both arms round it, thrown a little and holding tighter."""
    j = JOLT(t, 0.05)
    hit = K(t, (HIT, 0.0), (HIT + 0.18, 1.0), (HIT + 1.2, 0.35))
    return dict(face={"fear": 0.85 * (1 - 0.6 * hit), "strain": 0.5 * hit, "shut": hit * (t < HIT + 1.0), "grief": 0.5 * hit}, breath=2.6, pos=(0.07 * j, 0.0), lean=0.34 + 0.16 * j + 0.02 * sin(t * 5), drop=0.05 + 0.07 * j, side=-0.08 * j, nod=K(t, (0, -0.15), (0.8, -0.30), (1.5, 0.35), (2.3, -0.32), (3.4, -0.38), (4.4, -0.25)), look=K(t, (0, 0.5), (0.9, 0.35), (1.5, 0.0), (2.4, 0.45), (3.4, 0.30), (4.2, -0.2)),
                feet={"L": st(0.15, 0.06, yaw=0.25), "R": st(-0.14, 0.12, yaw=-0.25)},
                **{"arm.L": ("to", (0.10 + 0.07 * j, -0.47, 0.86 - 0.05 * j), (0.9, -0.2, -0.4)), "wrist.L": (-1, 0.1, -0.1), "arm.R": ("to", (-0.10 + 0.07 * j, -0.47, 0.76 - 0.05 * j), (0.9, -0.2, -0.4)), "wrist.R": (-1, 0.1, -0.1)})


def cling(t):
    """The child, face against her, arms round her waist."""
    j = JOLT(t, 0.05)
    return dict(face={"grief": 0.8, "fear": 0.4}, breath=2.4, pos=(0.07 * j, -0.37), yaw=PI, lean=0.12 + 0.06 * j, nod=0.10, look=0.7 + 0.1 * sin(t * 2), drop=0.02 + 0.05 * j, feet={"L": (-0.08, -0.40, 0, PI, 0), "R": (0.08, -0.40, 0, PI, 0)},
                **{"arm.L": ("to", (-0.17 + 0.07 * j, -0.12, 0.72), (0.9, 0.1, -0.3)), "arm.R": ("to", (0.17 + 0.07 * j, -0.12, 0.72), (0.9, 0.1, -0.3))})


def embrace(t):
    """Both arms round the mast, cheek to it (its axis stands 0.66 ahead)."""
    j, f = JOLT(t, 0.03), 0.02 * sin(t * 7)
    return dict(face={"fear": 1.0 - 0.6 * j, "strain": 0.6 * j}, breath=2.4, pos=(0.0, -0.08 * j), lean=0.20 + 0.12 * j, drop=0.05 + 0.15 * j, look=K(t, (0, 0.6), (1.2, 0.5), (1.7, -0.6), (3.0, -0.8), (4.2, -0.3)), nod=K(t, (1.2, 0.0), (1.6, 0.3), (2.2, -0.35), (4.2, -0.1)),
                feet={"L": st(0.20, 0.10, yaw=0.3), "R": st(-0.18, 0.25, yaw=-0.3, pitch=0.2 * j)}, **{f"arm.{s}": ("to", (sx * 0.40, -0.52, 1.34 - 0.12 * j + f * sx), (1.0, 0.3, 0.0)) for s, sx in (("L", 1), ("R", -1))}, **{"fist.L": 0.3, "fist.R": 0.3})


def at_rail(d=0.0, back=-0.7):
    """Two hands on the rail (0.42 ahead, 1.30 up); flung on to it, ducks the water, looks back at the others."""
    def f(t):
        j = JOLT(t, d, 0.35)
        return dict(face={"fear": 1.0 - 0.6 * j, "strain": 0.6 * j}, breath=2.4, pos=(0, -0.05 * j), lean=0.18 + 0.32 * j, drop=0.05 + 0.18 * j, nod=0.05 + 0.45 * K(t, (HIT + d, 0.0), (HIT + d + 0.25, 1.0), (HIT + d + 1.2, 0.1)), look=back * K(t, (2.4 + d, 0.0), (3.1 + d, 1.0)), side=0.05 * sin(t * 2.3 + d),
                    feet={"L": st(0.18, 0.12, yaw=0.25), "R": st(-0.18, 0.30, yaw=-0.25, pitch=0.25 * j)}, **{f"arm.{s}": ("to", (sx * 0.27, -0.40, 1.33), (0.9, -0.2, 0.1)) for s, sx in (("L", 1), ("R", -1))}, **{"fist.L": 0.9, "fist.R": 0.9})
    return f


# ---------------------------------------------------------------- the captain and the signal mast
def watch(t):
    """Eyes on the ships, a turn of the head, the watch from the waistcoat, a look at it, and up again."""
    h = K(t, (0.7, 0.0), (1.7, 1.0))
    lift = K(t, (1.2, 0.0), (2.1, 1.0), (3.4, 1.0), (4.4, 0.72))
    down = K(t, (1.3, 0.0), (2.0, 1.0), (3.1, 1.0), (3.7, 0.0))
    side = (0.30, -0.02, 0.76)
    pocket, up = (0.10, -0.20, 0.98), (0.10, -0.33, 1.17)
    idea = K(t, (3.0, 0.0), (3.9, 1.0))
    return dict(face={"frown": 0.55 * (1 - idea), "focus": 0.6 * down, "smile": 0.75 * idea, "eyebrows-left-up": 0.6 * idea, "eyebrows-right-up": 0.6 * idea}, breath=1.2, pos=(0.018 * sin(t * 0.9), 0.0), side=0.03 * sin(t * 0.9 + 0.4), look=K(t, (0, -0.45), (0.9, 0.30), (1.5, 0.12), (3.1, 0.08), (3.9, -0.40)), nod=-0.03 + 0.50 * down, lean=0.02 + 0.05 * down, drop=0.012, twist=0.05 * h,
                feet={"L": st(0.12, 0.02, yaw=0.25), "R": st(-0.10, 0.08, yaw=-0.2)},
                **{"arm.L": ("to", mix(mix(side, pocket, h), up, lift), (0.7, -0.5, -0.8)), "fist.L": 0.25 + 0.45 * h, "palm.L": -1.0 * lift, "arm.R": ("dir", (0.25, -0.32, -1), (-0.45, -0.30, -0.6))})


def shade(t):
    """Follows the ball up, a hand over the eyes, then points."""
    h = K(t, (0.8, 0.0), (1.6, 1.0), (3.6, 1.0), (4.2, 0.0))
    q = K(t, (3.7, 0.0), (4.5, 1.0))
    a = ("to", mix(mix((-0.26, -0.06, 0.78), (-0.09, -0.21, 1.50), h if t < 3.7 else 1.0), (-0.24, -0.46, 1.72), q), (0.9, 0.1, -0.35))
    return dict(nod=K(t, (0, 0.05), (1.2, -0.35), (5.4, -0.65)), look=K(t, (0, -0.3), (1.2, 0.1)), lean=K(t, (0.8, 0.02), (5.0, -0.12)), side=0.03 * sin(t), twist=-0.15 * h, feet={"L": st(0.14, 0.0, yaw=0.3), "R": st(-0.12, 0.10, yaw=-0.25)}, **{"arm.R": a, "fist.R": 0.1 + 0.4 * q})


def glance(t):
    return K(t, (0, -0.25), (1.2, -0.05), (2.0, -0.1), (3.0, -0.6), (5.2, -0.7)), K(t, (0, 0.2), (1.0, 0.7), (1.9, 0.6), (2.8, 0.0))


# ---------------------------------------------------------------- crowds
UPWARD = lambda t, a=0.8: K(t, (a, 0.02), (a + 0.8, -0.55))


def c07_point(t):
    q = K(t, (1.0, 0.0), (1.7, 1.0), (3.6, 1.0), (4.3, 0.0))
    return dict(nod=UPWARD(t, 0.6), look=K(t, (0, -0.7), (0.5, -0.6), (1.2, 0.0), (2.2, 0.0), (2.7, 0.65), (3.3, 0.6), (3.9, 0.0)), lean=-0.03, twist=-0.18 * q, drop=0.014 + 0.012 * up2(t * 5) * q, **{"arm.R": blend(HANG, ("dir", (0.32, 0.55, 0.85), (0.12, 0.45 + 0.05 * sin(t * 6), 1)), q), "fist.R": 0.5 * q})


def hatter(side="R", a=1.0, wave=1.0, top=1.60):
    """Hat off and held up, waved, and back on."""
    def f(t):
        h = K(t, (a, 0.0), (a + 0.7, 1.0), (a + 1.6, 1.0))
        off = K(t, (a + 0.7, 0.0), (a + 1.3, 1.0), (a + 3.4, 1.0), (a + 4.1, 0.0))
        dn = K(t, (a + 4.1, 1.0), (a + 4.8, 0.0))
        sx = 1 if side == "L" else -1
        w = wave * sin((t - a) * 5.5) * off
        o = (sx * (0.07 * off + 0.045 * w), -0.05 * off, 0.13 * off + 0.012 * abs(w))
        brim = (sx * 0.155 + o[0], -0.05 + o[1], top - 0.10 + o[2])
        r = h * dn if t > a + 4.1 else h
        return dict(nod=UPWARD(t, 0.4) * (0.75 if off else 1), look=0.25 * sin(t * 0.8 + a), lean=-0.02, side=-sx * 0.05 * off, drop=0.014 + 0.015 * up2(t * 5.5) * off, hat=(side, off) if off > 0 else None,
                    **{"arm." + side: ("to", mix((sx * 0.27, -0.06, 0.80), brim, r), (0.9, 0.2, -0.3)), "fist." + side: 0.6 * r, "shrug." + side: 0.05 * off})
    return f


def c07_turn(t):
    """She turns to the one beside her, laughs, then looks up with a hand to her hat."""
    h = K(t, (1.8, 0.0), (2.5, 1.0))
    return dict(look=K(t, (0, 0.8), (1.1, 0.75), (1.9, 0.0), (3.6, 0.0), (4.2, -0.6), (5.2, -0.5), (6, 0)), nod=K(t, (0, 0.05), (0.4, -0.08), (0.8, 0.1), (1.2, 0.0), (2.0, -0.50)), twist=K(t, (0, 0.3), (1.3, 0.25), (2.1, 0.0)), lean=0.02 + 0.03 * sin(t * 8) * K(t, (0, 1.0), (1.4, 0.0)),
                **{"arm.R": ("to", mix((-0.24, -0.08, 0.76), (-0.20, -0.12, 1.50), h), (0.9, 0.3, -0.4)), "arm.L": blend(HANG, ("dir", (0.15, 0.4, -0.9), (-0.6, 0.8, 0.2)), 0.7)})


def c07_clap(t):
    a = K(t, (1.0, 0.0), (1.6, 1.0))
    c = abs(sin(t * 9)) * a
    return dict(nod=UPWARD(t, 0.4), look=0.3 * sin(t * 0.9 + 2), drop=0.014 + 0.015 * up2(t * 4.5), side=0.03 * sin(t * 2.2), **{"arm." + s: ("to", mix((sx * 0.24, -0.08, 0.74), (sx * (0.035 + 0.12 * c), -0.30, 1.16), a), (0.8, -0.2, -0.7)) for s, sx in (("L", 1), ("R", -1))}, **{"wrist.L": (-0.1, 0.8, 0.7), "wrist.R": (-0.1, 0.8, 0.7)} if a > 0.5 else {})


def bounce(t, T, n, amp=1.0, jump=0.0, ph=0.0):
    """Up on the toes n times in T seconds, or a small jump."""
    a = (t / T * n + ph) % 1.0
    air = max(0.0, sin(TAU * a)) if jump else 0.0
    b = up2(TAU * a)
    z = jump * air
    pit = 0.35 * amp * b if not jump else 0.55 * min(1, 3 * air)
    return dict(drop=0.02 + 0.05 * amp * (1 - b) if not jump else 0.02 + 0.10 * max(0, -sin(TAU * a)) - z, feet={s: st(sx * 0.12, 0.05, z, 0.15 * sx, pit) for s, sx in (("L", 1), ("R", -1))}), b, air


def n_wave(t, T=3.2):
    p, b, _ = bounce(t, T, 6)
    w = sin(TAU * 3 * t / T)
    return dict(p, nod=-0.35 + 0.06 * b, look=0.25 * sin(TAU * t / T), side=0.08 * w, twist=0.08 * w, **{"arm.L": ("dir", (0.45 + 0.35 * w, 0.15, 0.85), (0.10 + 0.55 * w, 0.1, 1)), "arm.R": ("dir", (0.45 - 0.35 * w, 0.15, 0.85), (0.10 - 0.55 * w, 0.1, 1))})


def n_pump(t, T=2.8):
    p, b, _ = bounce(t, T, 6, 0.8, ph=0.3)
    u = up2(TAU * 6 * t / T)
    return dict(p, nod=-0.30, look=0.45 * sin(TAU * t / T + 1), twist=-0.12 * u, **{"arm.R": ("dir", (0.45, 0.25, 0.15 + 0.85 * u), (0.05, 0.10 + 0.25 * (1 - u), 1)), "fist.R": 1.0, "arm.L": ("dir", (0.35, 0.05 + 0.1 * u, -1), (0.25, 0.75, 0.1 * u))})


def n_clap(t, T=2.8):
    p, b, _ = bounce(t, T, 5, 0.6, ph=0.1)
    c = abs(sin(PI * 9 * t / T))
    a = {f"arm.{s}": ("to", (sx * (0.03 + 0.15 * c), -0.22, 1.56 + 0.03 * b), (1, 0.1, -0.1)) for s, sx in (("L", 1), ("R", -1))}
    return dict(p, nod=-0.30, look=0.3 * sin(TAU * t / T + 2), side=0.05 * sin(TAU * t / T), **a, **{"wrist.L": (-0.1, 0.2, 1), "wrist.R": (-0.1, 0.2, 1)})


def n_jump(t, T=2.6):
    p, b, air = bounce(t, T, 4, jump=0.11)
    return dict(p, nod=-0.30, look=0.15 * sin(TAU * t / T), lean=0.05 - 0.08 * air, **{"arm.L": ("dir", (0.40 + 0.2 * (1 - air), 0.2, 0.55 + 0.45 * air), (0.15, 0.1, 1)), "arm.R": ("dir", (0.45 + 0.2 * (1 - air), 0.15, 0.50 + 0.45 * air), (0.18, 0.12, 1)), "fist.L": 0.6, "fist.R": 0.8})


def n_point(t, T=4.0):
    """Points up, turns to a friend, talks, and points again."""
    w = TAU * t / T
    q = 0.5 + 0.5 * max(-1, min(1, 2.2 * sin(w)))
    p, b, _ = bounce(t, T, 4, 0.5)
    return dict(p, nod=-0.40 * q + 0.02, look=-0.75 * (1 - q), twist=-0.2 * (1 - q), **{"arm.L": blend(("dir", (0.25, 0.4, -0.9), (0.2, 0.9, 0.3)), ("dir", (0.25, 0.55, 0.85), (0.05, 0.5 + 0.06 * sin(6 * w), 1)), q), "fist.L": 0.5, "arm.R": ("dir", (0.2, 0.2, -1), (-0.3, 0.8, 0.1))})


def n_hug(side, T=4.0):
    """Two friends, an arm round each other, rocking from foot to foot; the free arms wave."""
    sx = 1 if side == "L" else -1  # which side the friend is on

    def f(t):
        w = sin(TAU * 2 * t / T)
        v = sin(TAU * 5 * t / T + sx)
        o = "R" if side == "L" else "L"
        X = -sx * 0.27 + 0.045 * w
        ft = {s: (-sx * 0.27 + q * 0.10, 0.05, 0.035 * max(0, -q * w), 0.12 * q, 0.35 * max(0, -q * w)) for s, q in (("L", 1), ("R", -1))}
        return dict(pos=(X, 0), feet=ft, drop=0.03, side=0.10 * w, look=sx * (0.30 + 0.35 * sin(TAU * t / T + 0.6 * sx)), nod=-0.20 + 0.12 * sin(TAU * t / T), alive=0.3,
                    **{"arm." + side: ("to", (sx * 0.36 + 0.045 * w, 0.17, 1.17), (0.6, -0.9, 0.0)), "arm." + o: ("dir", (0.55 + 0.25 * v, 0.2, 0.75), (0.1 + 0.45 * v, 0.1, 1))})
    return f


def f_front(t, T=5.25):
    """Bounces, arms up; lets them drop, looks round laughing at a friend, claps, and throws them up again."""
    p, b, _ = bounce(t, T, 10, 0.9)
    w = TAU * t / T
    q = 0.5 + 0.5 * max(-1, min(1, 3.0 * sin(w)))  # 1 arms high, 0 clapping low
    c = abs(sin(PI * 14 * t / T))
    v = sin(TAU * 7 * t / T)
    arms = {f"arm.{s}": ("to", mix((sx * (0.04 + 0.12 * c), -0.32, 1.22 + 0.03 * b), (sx * 0.30 + 0.10 * v, -0.12, 1.90 + 0.03 * b), q), (0.9, -0.1, -0.35)) for s, sx in (("L", 1), ("R", -1))}
    return dict(p, nod=-0.34 * q + 0.05 * (1 - q) + 0.05 * b, look=0.95 * (1 - q), twist=0.30 * (1 - q), side=0.07 * v * q, **arms)


def f_lift(t, T=5.25):
    """A child on the shoulders: holds its shins, bobs up and down and rocks from side to side."""
    w = TAU * t / T
    return dict(drop=0.02 + 0.05 * up2(6 * w), knees=0.1, side=0.05 * sin(3 * w), nod=-0.16, look=0.30 * sin(w),
                **{"arm." + s: ("to", (sx * 0.15 + 0.02 * sin(3 * w), -0.24, 1.22 - 0.05 * up2(6 * w)), (0.9, 0.1, -0.5)) for s, sx in (("L", 1), ("R", -1))})


def f_kid(t, T=5.25):
    """Up there, both arms going, now looking round, now up at the ball."""
    w = TAU * t / T
    k, q = sin(7 * w), up2(2 * w)
    return dict(pos=(0.045 * sin(3 * w), 0.07), rise=1.17 - 0.05 * up2(6 * w), side=0.06 * sin(3 * w), nod=-0.25, look=0.45 * sin(w + 2), alive=0.2, feet={"L": "free", "R": "free"},
                **{"leg." + s: ((0.34, 1.0, -0.35), (-0.10, 0.10, -1)) for s in "LR"},
                **{"arm." + s: ("dir", (0.60, 0.15, 0.35 + 0.5 * q), (0.30 + 0.30 * sx * k, 0.1, 0.9)) for s, sx in (("L", 1), ("R", -1))})


def y_look(ph):
    """Looks up, shifts from foot to foot, says something to the neighbour; hands down."""
    return lambda t: dict(nod=UPWARD(t, 0.4) + 0.22 * K(t, (2.2 + ph, 0.0), (2.7 + ph, 1.0), (3.6 + ph, 1.0), (4.2 + ph, 0.0)), look=0.12 * sin(t * 0.9 + ph) + (0.6 if ph < 0.5 else -0.6) * K(t, (2.2 + ph, 0.0), (2.7 + ph, 1.0), (3.6 + ph, 1.0), (4.2 + ph, 0.0)), side=0.045 * sin(t * 1.7 + ph), drop=0.014 + 0.012 * up2(t * 3.4 + ph))


KID = dict(coat=(0.50, 0.26, 0.03), legs=(0.03, 0.04, 0.08), child=True, age="young", waist=0.6, hatk="knit", hatc=(0.05, 0.16, 0.30), garment="male_casualsuit01")
BR = dict(garment="male_elegantsuit01")
civil = lambda col, cr=(0.62, 0.60, 0.55): lambda rig, objs: neck(rig, col, cr) + tails(rig, objs, col) + buttons(rig, objs)
redcoat = lambda rig, objs: neck(rig, (0.62, 0.42, 0.06), (0.02, 0.02, 0.02), knot=False) + tails(rig, objs, (0.36, 0.02, 0.018), 0.34) + belts(rig, objs)


def post_captain(rig, objs):
    """The undress coat of scenes.uniform, every piece tied to the cloth or the limb it sits on."""
    import bpy
    from kit import plain
    import scenes
    had = set(bpy.data.objects)
    scenes.uniform(rig, objs, plain("wire", (0.50, 0.30, 0.075), 0.5, metal=0.75))
    out = [o for o in bpy.data.objects if o not in had]
    for o in out:
        n = o.name.split(".")[0]
        bpy.context.view_layer.update()
        c = sum(((o.matrix_world @ type(o.location)(v)) for v in o.bound_box), type(o.location)()) / 8
        s = "L" if c.x > rig.location.x else "R"
        o["bone"] = "neck01" if n in ("stock", "collar") else "lowerarm02." + s if n == "cuff" else "cloth:root" if n == "tails" else "cloth:shoulder01." + s if n in ("strap", "epaulette", "bullion") else "cloth:spine02"
    return out


MASTER = dict(finish=tailcoat((0.016, 0.030, 0.042), (0.42, 0.40, 0.35)), coat=(0.016, 0.030, 0.042), legs=(0.52, 0.49, 0.42), waist=0.84, age="middle", hairc=(0.12, 0.08, 0.05))
OWNER = dict(finish=tailcoat((0.060, 0.030, 0.018), (0.10, 0.09, 0.08), hang=False), coat=(0.085, 0.045, 0.028), legs=(0.09, 0.085, 0.08), waist=0.84, age="old", hairc=(0.42, 0.40, 0.37), weight=0.72)
GENT, SOL1, SOL2 = dict(CAST["gent"], finish=civil((0.05, 0.04, 0.03))), dict(CAST["sol1"], finish=redcoat), dict(CAST["sol2"], finish=redcoat)
AWAKE = lambda spec: dict(spec, face=True)
ACTS = {
    "d_lady": (CAST["lady2"], lady_child, 3.8, dict(seed=16)), "d_tug": (CAST["girl"], child_tug, 3.8, dict(seed=19)),
    "d_run": (CAST["boy"], run(6.2, 4.6), 3.8, dict(seed=18)), "d_gent": (GENT, stroll(3.6, 4.6, look=0.25), 3.8, dict(seed=15)),
    "d_lady1": (CAST["lady1"], stroll(3.3, 4.6, step=0.44, look=-0.3, arm={"arm.L": ("dir", (0.2, 0.3, -0.9), (-0.5, 0.8, 0.0)), "arm.R": ("dir", (0.2, 0.3, -0.9), (-0.5, 0.8, 0.0))}), 3.8, dict(seed=14)),
    "d_crutch": (SOL2, crutch, 3.8, dict(seed=17)), "d_haul": (CAST["sea2"], haul(0.80), 3.8, dict(seed=21)),
    "d_sail": (CAST["sea1"], stroll(3.2, 4.4), 3.8, dict(seed=20)), "d_talk": (SOL1, talker(0), 4.0, dict(seed=13, loop=True)), "d_talk2": (CAST["sea3"], talker(1, -1), 4.0, dict(seed=22, loop=True)),
    "o_master": (dict(MASTER, face=True, fringe=0.011), alive(master), 4.2, dict(seed=31)), "o_owner": (dict(OWNER, face=True, fringe=0.011), alive(owner), 4.2, dict(seed=33)),
    "s_stagger": (AWAKE(CASTAWAYS["cas1"]), alive(stagger), 4.4, dict(seed=11)), "s_helper": (AWAKE(CASTAWAYS["cas2"]), alive(helper), 4.4, dict(seed=12)), "s_sea": (AWAKE(CASTAWAYS["cas3"]), alive(to_sea), 4.4, dict(seed=13)),
    "s_sitter": (AWAKE(CASTAWAYS["cas4"]), alive(sitter), 4.4, dict(seed=14)), "s_huddle": (AWAKE(CASTAWAYS["cas5"]), alive(huddle), 4.4, dict(seed=15)), "s_wipe": (AWAKE(CASTAWAYS["cas6"]), alive(straighten), 4.4, dict(seed=16)),
    "x_plane": (dict(CASTAWAYS["cas5"], face=True, fringe=0.020), alive(carpenter), 4.8, dict(seed=15)),
    "x_scott": (AWAKE(CASTAWAYS["cas5"]), alive(scott), 4.8, dict(seed=15)), "x_mother": (dict(CAST["lady2"], face=True, hatk=None), alive(shelter), 4.8, dict(seed=16)), "x_child": (AWAKE(CAST["girl"]), alive(cling), 4.8, dict(seed=19)),
    "x_mast": (AWAKE(SOL1), alive(embrace), 4.8, dict(seed=13)), "x_rail1": (AWAKE(SOL2), alive(at_rail(0.0)), 4.8, dict(seed=17)), "x_rail2": (AWAKE(CAST["sea1"]), alive(at_rail(0.08, 0.6)), 4.8, dict(seed=20)),
    "h_haul": (CAST["sea3"], haul(0.85, -0.5, y=-0.50, hi=1.66), 5.6, dict(seed=22)), "h_haul2": (CAST["sea1"], haul(0.85, -0.3, y=-0.50, hi=1.66, ph=0.35, turn_at=glance), 5.6, dict(seed=20)), "h_shade": (GENT, shade, 5.6, dict(seed=15)),
    "w_watch": (dict(face=True, fringe=0.009, finish=post_captain, coat=(0.0085, 0.0115, 0.026), legs=(0.60, 0.58, 0.52), waist=0.84, hatk="cocked", hatc=(0.008, 0.008, 0.010), hairc=(0.10, 0.06, 0.035), height=0.55, weight=0.42), alive(watch), 5.0, dict(seed=23)),
    "y_point": (CAST["m07f"], c07_point, 7.2, dict(seed=30)), "y_hat": (CAST["m07b"], hatter("R", 1.0), 7.2, dict(seed=26)), "y_hat2": (CAST["m07d"], hatter("L", 1.6), 7.2, dict(seed=28)), "y_hat3": (CAST["m07e"], hatter("R", 0.4, 1.4), 7.2, dict(seed=32)),
    **{f"y_look{n[2:]}{n[0]}": (CAST[n], y_look(0.45 * (i % 3)), 7.2, dict(seed=60 + i)) for i, n in enumerate(("m07a", "m07b", "m07c", "m07d", "m07e", "m07f", "f07a", "f07b", "f07c"))},
    "y_turn": (CAST["f07a"], c07_turn, 7.2, dict(seed=29)), "y_clap": (CAST["f07c"], c07_clap, 7.2, dict(seed=34)), "y_clap2": (CAST["f07b"], c07_clap, 7.2, dict(seed=30)), "y_point2": (CAST["m07a"], c07_point, 7.2, dict(seed=25)), "y_hat4": (CAST["m07c"], hatter("R", 0.8, 1.2), 7.2, dict(seed=27)),
    "n_wave": (CAST["now1"], n_wave, 3.2, dict(seed=35, loop=True)), "n_jump": (CAST["now1"], n_jump, 2.6, dict(seed=35, loop=True)), "n_pump": (CAST["now2"], n_pump, 2.8, dict(seed=36, loop=True)), "n_clap": (CAST["now3"], n_clap, 2.8, dict(seed=37, loop=True)),
    "f_front": (CAST["now1"], f_front, 5.25, dict(seed=35, loop=True)), "f_lift": (CAST["now4"], f_lift, 5.25, dict(seed=38, loop=True)), "f_kid": (KID, f_kid, 5.25, dict(seed=39, loop=True)),
    "n_wave3": (CAST["now3"], n_wave, 3.2, dict(seed=37, loop=True)), "n_point": (CAST["now4"], n_point, 4.0, dict(seed=38, loop=True)), "n_hugL": (CAST["now2"], n_hug("L"), 4.0, dict(seed=36, loop=True)), "n_hugR": (CAST["now3"], n_hug("R"), 4.0, dict(seed=37, loop=True)),
}
import towns  # noqa: E402

ACTS.update(towns.ACTS)
