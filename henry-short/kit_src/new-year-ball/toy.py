"""Stop-motion puppets: the same acted bodies, with a clay head instead of a lifelike one, moving on every frame.
The head is a simple shape with bead eyes, brows and a mouth cut from a sheet, driven by the act's own expressions."""
import math
from random import Random

import bmesh
import bpy
import numpy as np


# scenes played by puppets, and how much softer than the lifelike version the picture is outside the plane of focus
SOFT = {"c04s_v3": 5, "c10w_v3": 5, "c04_v3": 4, "c05b_v4": 3, "c10_v5": 1.0, "c12_v4": 2.2, "c13_v3": 3, "c15_v3": 3, "c13_v4": 3, "c19c_v4": 1.6, "c20_v5": 1.4, "c15_v4": 3, "c19_v5": 1.6, "c19b_v4": 1.6, "c19b_v5": 1.6, "c18_v3": 0.35, "c19_v4": 1.6, "c19b_v3": 1.6, "c19c_v3": 1.6, "c20_v4": 1.4}
SCOTT = ("x_scott", "x_plane", "s_huddle")
TURN = {"o_master": (0.50, 0.0), "w_watch": (0.12, 0.0), "s_huddle": (-0.50, 0.12)}  # a head turned a little towards us: yaw, pitch
CALM = {"d": dict(smile=0.7), "y": dict(awe=0.3, smile=0.7), "n": dict(laugh=0.6, smile=0.3), "f": dict(laugh=0.6, smile=0.3), "h": dict(smile=0.4)}  # acts made before faces were


GONE = ("Human.low-poly", "Human.eyebrow", "Human.teeth", "Human.tongue", "Human.eyelashes", "strand")
HAIR = ("Human.short", "Human.bob", "Human.afro", "Human.braid", "Human.long", "Human.ponytail")
RX, RF, RU = 0.108, 0.112, 0.132
SIZE = 1.12
BIG = 1.36  # how much larger than life the heads are, on top of that


def clay(name, col, rough=0.6, dent=0.35, blush=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*col, 1), rough
    b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Scale"].default_value = 0.12, 0.01
    N = lambda k: nt.nodes.new("ShaderNode" + k)
    tc, a, c, mx, bp = N("TexCoord"), N("TexNoise"), N("TexNoise"), N("Math"), N("Bump")
    a.inputs["Scale"].default_value, c.inputs["Scale"].default_value = 26, 210
    mx.operation, mx.inputs[1].default_value = "MULTIPLY_ADD", 0.25
    nt.links.new(tc.outputs["Object"], a.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], c.inputs["Vector"])
    nt.links.new(c.outputs[0], mx.inputs[0])
    nt.links.new(a.outputs[0], mx.inputs[2])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = dent, 0.006
    nt.links.new(mx.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def surf(x, u, lift=0.0):
    """How far forward the face is at (x, u)."""
    w = RX * (1 + 0.10 * np.clip(-u / RU, -0.6, 1))
    return RF * np.sqrt(np.clip(1 - (x / w) ** 2 - (u / RU) ** 2, 0.02, 1)) + lift


def orb(nu, nv):
    V = [(math.cos(TAU_ * i / nu) * math.sin(math.pi * j / nv), math.sin(TAU_ * i / nu) * math.sin(math.pi * j / nv), math.cos(math.pi * j / nv)) for j in range(nv + 1) for i in range(nu)]
    F = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv) for i in range(nu)]
    return np.array(V, np.float64), F


TAU_ = math.tau
NUDGE = np.array([-0.11, 0.03, 0.0])


class Head:
    """Clay head in its own frame: x to the figure's left, f forward, u up; origin between the eyes and the back of the skull."""

    def __init__(self, hair, hat, old, female, seed):
        style = hair
        self.P, self.F, self.M, n = [], [], [], 0
        R = Random(seed)

        def put(V, F, m):
            nonlocal n
            self.P.append((n, n + len(V)))
            self.F += [tuple(i + n for i in f) for f in F]
            self.M += [m] * len(F)
            n += len(V)
            return V
        o, of = orb(40, 28)
        k = o * (RX, RF, RU)
        k[:, 0] *= 1 + 0.10 * np.clip(-k[:, 2] / RU, -0.6, 1)
        if hat:  # the crown is inside the hat
            k *= (1 - 0.24 * np.clip(o[:, 2] * 2.2 - (1.0 if hat == "bonnet" else 0.35), 0, 1))[:, None]
        fix = [put(k, of, 0)]
        s, sf = orb(16, 10)
        fix.append(put(s * (0.0150, 0.018, 0.0155) + (0, surf(0, -0.020, 0.005), -0.020), sf, 0))  # nose
        for sx in (-1, 1):
            fix.append(put(s * (0.014, 0.020, 0.028) + (sx * (RX + 0.004), -0.008, -0.012), sf, 0))  # ears
        for sx in (-1, 1):  # rosy cheeks
            v = s * (0.021, 0.006, 0.017) + (sx * 0.062, 0, -0.036)
            v[:, 1] += surf(v[:, 0], v[:, 2], 0.0)
            put(v, sf, 4)
            fix.append(v)
        # hair: a thick cap of rolled clay with grooves, longer at the back
        h, hf = orb(72, 30)
        a, up = np.arctan2(h[:, 0], h[:, 1]), h[:, 2]
        front = np.clip(np.cos(a), 0, 1)
        lump = np.sin(h[:, 0] * 16 + seed) * np.sin(h[:, 1] * 16) * np.sin(h[:, 2] * 16 + 1)
        low = {"b": -0.80, "l": -1.0, "a": -0.55}.get(hair[0], -0.70)
        rim = 0.42 * front ** 1.5 + (low if female or hair[0] in "bla" else -0.26) * (1 - front ** 0.6) + 0.10 * np.sin(a * 5 + seed) * front
        t = np.clip((up - rim) / 0.16, 0, 1)
        if style in ("crop", "ring"):
            rim = (0.50 if style == "crop" else 0.1) * front ** 1.2 - 0.30 * (1 - front ** 0.6)
            t = np.clip((up - rim) / 0.12, 0, 1)
        if style == "ring":  # bald on top
            t = np.clip((up + 0.45) / 0.14, 0, 1) * np.clip((0.42 - up) / 0.14, 0, 1) * np.clip((0.45 - front) / 0.2, 0, 1)
        deep = {"afro": 0.040, "curls": 0.026, "crop": 0.009, "ring": 0.018, "bun": 0.012}.get(style, 0.016)
        thick = deep * np.sqrt(t) * (0.55 if hat else 1) - 0.010 * (1 - t)
        side = 1 if seed % 2 else -1
        if style == "part":
            thick += 0.016 * t * np.clip(np.sin((side * h[:, 0] + 0.35) * 2.4), -0.5, 1) * np.clip(up, 0, 1)
            groove = 0.0035 * np.sin(h[:, 1] * 17 + side * h[:, 0] * 5) * t
        elif style == "quiff":
            thick += 0.022 * t * np.clip(front * 1.3 - 0.2, 0, 1) * np.clip(up * 1.6 - 0.5, 0, 1)
            groove = 0.0035 * np.sin(h[:, 0] * 19 + 2 * h[:, 1]) * t
        elif style in ("curls", "afro"):
            groove = 0.012 * lump * t
        elif style == "crop":
            groove = 0.002 * lump * t
        else:
            groove = 0.0035 * np.sin(a * 17 + 2.0 * np.sin(up * 5 + seed)) * t
        if style == "bob":
            thick += 0.016 * np.clip(-up, 0, 1) * t * (1 - front)
        if hat:  # nothing may come through the crown
            thick = np.where(up > (0.62 if hat == "bonnet" else 0.20), -0.045, thick)
        q = h * (RX, RF, RU) + h * (thick + groove)[:, None]
        q[:, 0] *= 1 + 0.10 * np.clip(-q[:, 2] / RU, -0.6, 1)
        fix.append(put(q, hf, 1))
        if style == "bun" and not hat:
            fix.append(put(s * (0.050, 0.044, 0.046) + (0, -0.078, 0.135), sf, 1))
        if hair.startswith(("braid", "pony")):
            for i in range(9):
                fix.append(put(s * (0.022 - 0.0012 * i, 0.020, 0.021) + (0.006 * (-1) ** i, -RF - 0.012 + 0.004 * i, -0.02 - 0.030 * i), sf, 1))
        elif hair.startswith("long"):
            for sx in (-1, -0.4, 0.4, 1):
                fix.append(put(s * (0.040, 0.030, 0.105) + (sx * 0.070, -0.070, -0.125), sf, 1))
        self.fix = np.vstack(fix)
        self.eye, ef = orb(16, 12)
        self.brow = orb(14, 8)
        self.sheet = [(a_, v) for a_ in np.linspace(-1, 1, 17) for v in np.linspace(-1, 1, 7)]
        sh = [(i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1) for i in range(16) for j in range(6)]
        for _ in (0, 1):
            put(self.eye, ef, 2)
        for _ in (0, 1):
            put(self.brow[0], self.brow[1], 1)
        put(np.zeros((len(self.sheet), 3)), sh, 3)
        put(np.zeros((len(self.sheet), 3)), sh, 5)  # the upper teeth of a laugh
        self.sheet = np.array(self.sheet)
        self.n = n
        self.skew = R.uniform(-1, 1)

    def at(self, w, shut, gaze=(0, 0)):
        g = lambda **k: sum(w.get(n.replace("_", "-"), 0) * v for n, v in k.items())
        smile = g(smile=1.0, laugh=1.1, shout=0.45, grief=-1.0, frown=-0.7, spent=-0.5, dread=-0.55, fear=-0.55, plead=-0.2, strain=-0.4, awe=0.1) + w.get("mouth-corner-puller", 0) * 0.6
        opened = min(1.1, g(laugh=0.65, shout=1.0, awe=0.55, dread=0.50, fear=0.55, say=0.45, spent=0.10, smile=0.05) + w.get("mouth-open", 0) * 0.8)
        worry = min(1.1, g(fear=1.0, dread=1.0, grief=1.0, plead=0.9, spent=0.55))
        cross = min(1.0, g(frown=1.0, strain=0.8, focus=0.55))
        high = g(awe=0.9, shout=0.7, laugh=0.5, smile=0.25, dread=0.35, fear=0.35)
        lid = max(0.10, 1 - shut - min(0.9, g(shut=1.0, spent=0.30, focus=0.22, laugh=0.35, strain=0.35, grief=0.30)) + 0.25 * g(awe=1, dread=0.7, fear=0.7))
        out = [self.fix]
        for sx in (-1, 1):
            x, u = sx * 0.040 + 0.010 * gaze[0], 0.004 + 0.010 * gaze[1]
            out.append(self.eye * (0.0140, 0.009, 0.0185 * min(1.2, lid)) + (x, surf(x, u, 0.001), u))
        for sx in (-1, 1):
            b = self.brow[0] * (0.024, 0.008, 0.0062)
            i = -sx * b[:, 0] / 0.024  # +1 at the inner end
            b[:, 2] += 0.013 * i * (worry - 0.6 * cross + 0.35 * max(0.0, smile)) - 0.004 * i * i
            c = (sx * 0.042, 0.034 + 0.012 * high - 0.007 * cross)
            b[:, 0] += c[0]
            b[:, 2] += c[1]
            b[:, 1] += surf(b[:, 0], b[:, 2], 0.004)
            out.append(b)
        a, v = self.sheet[:, 0], self.sheet[:, 1]
        W = 0.032 + 0.007 * max(0, smile) - 0.008 * opened * (smile < 0.2)
        H = 0.0042 + 0.022 * opened
        x = a * W + 0.002 * self.skew
        grin = np.clip(smile, 0, 1) * min(1, opened * 2)  # a laugh opens downwards from a nearly straight upper lip
        bow = np.sqrt(np.clip(1 - a * a, 0.0, 1))
        u = -0.060 + 0.020 * smile * (1 - 0.65 * grin) * (a * a - 0.35) + (v - 0.8 * grin) * H * bow - 0.012 * opened * (1 - grin)
        out.append(np.stack([x, surf(x, u, 0.0016), u], 1))
        show = float(np.clip((grin - 0.3) * 5, 0, 1) * np.clip((opened - 0.25) * 6, 0, 1))
        top = -0.060 + 0.020 * smile * (1 - 0.65 * grin) * (a * a - 0.35) + (1 - 0.8 * grin) * H * bow - 0.012 * opened * (1 - grin)
        u = top - 0.0015 - (0.5 - 0.5 * v) * 0.30 * show * (1.8 * H * bow)
        out.append(np.stack([x * 0.90, surf(x * 0.90, u, 0.0030), u], 1) if show else np.zeros((len(a), 3)))
        return np.vstack(out) * SIZE


def mitten():
    """A hand of clay in its own frame: y from the wrist to the knuckles, z the back of the hand, thumb to +x."""
    o, of = orb(20, 14)
    s, sf = orb(12, 8)
    p = o * (0.047, 0.064, 0.036) + (0, 0.062, 0)
    th = s * (0.018, 0.034, 0.018)
    a = 0.75
    th = np.stack([th[:, 0] * math.cos(a) + th[:, 1] * math.sin(a), -th[:, 0] * math.sin(a) + th[:, 1] * math.cos(a), th[:, 2]], 1) + (0.046, 0.055, 0)
    cu = o * (0.040, 0.020, 0.036) + (0, 0.004, 0)
    n, F = len(p), list(of)
    F += [tuple(i + n for i in f) for f in sf]
    F += [tuple(i + n + len(th) for i in f) for f in of]
    return np.vstack([p, th, cu]), F


def soften(P, E, n, move, k):
    """Rub out small creases: k rounds of moving each vertex half way to its neighbours."""
    I, J = np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([E[:, 1], E[:, 0]])
    for _ in range(k):
        q = np.stack([np.bincount(I, P[J, i], len(P)) for i in range(3)], 1)
        P = np.where(move[:, None], 0.5 * P + 0.5 * q / n[:, None], P)
    return P


def flat(m):
    """The plain colour of a cloth, whatever is multiplied over it."""
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    if b.links:
        x = b.links[0].from_node
        c = [i for i in x.inputs if i.type == "RGBA" and not i.links]
        return tuple(c[0].default_value[:3]) if c else (0.05, 0.035, 0.025)
    return tuple(b.default_value[:3])


def kabsch(A, B):
    a, b = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - a).T @ (B - b))
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    return R, b - R @ a


_T = {}


def tint(spec):
    r = spec.get("race") or {"caucasian": 1.0}
    C = {"african": (0.165, 0.070, 0.036), "caucasian": (0.66, 0.36, 0.25), "asian": (0.60, 0.36, 0.21)}
    v = [sum(r.get(k, 0) * math.log(c[i]) for k, c in C.items()) / max(1e-6, sum(r.values())) for i in range(3)]
    return tuple(math.exp(q) for q in v)


def look(name, spec, vary, mix):
    """Hair and skin of one puppet: from the cast list, and changed for the 2nd, 3rd ... double of the same person."""
    hair, sex, hc, col = spec.get("hair") or "short02", spec.get("sex", "m"), spec.get("hairc", (0.10, 0.055, 0.025)), tint(spec)
    r = Random(f"{name}{vary}")
    if name in SCOTT:
        return hair, 3, hc, col
    if mix and vary is not None:
        race = r.choice(("african", "caucasian", "asian", "mix", "mix2"))
        col = tint(dict(race={"mix": {"african": 0.5, "caucasian": 0.5}, "mix2": {"african": 0.12, "caucasian": 0.5, "asian": 0.38}}.get(race, {race: 1.0})))
        hc = r.choice(((0.03, 0.02, 0.015), (0.05, 0.028, 0.015)) + (((0.32, 0.17, 0.06), (0.16, 0.05, 0.02), (0.20, 0.19, 0.18)) if race == "caucasian" else ()))
    dark = col[0] < 0.36
    if sex == "f":
        pool = ("afro", "braid", "bun", "curls", "long") if dark else ("bob", "long", "pony", "bun", "curls", "braid")
        first = {"bob02": "bun", "bob01": "bob", "afro01": "afro"}.get(hair, hair)
    else:
        pool = ("crop", "curls", "afro", "crop") if dark else ("part", "quiff", "crop", "curls", "short")
        first = {"short01": "crop" if dark else "part", "short04": "curls" if dark else "quiff", "afro01": "afro"}.get(hair) or r.choice(pool)
        if spec.get("age") == "old":
            pool, first = pool + ("ring",), r.choice(("ring", "part"))
    if vary:
        first = r.choice(pool)
        col = tuple(min(0.75, c * r.uniform(0.82, 1.2)) for c in col)
    return first, r.randrange(1000), hc, col


def make(name, o, S, tracks, rate, loop=False, vary=None, mix=False):
    """Mesh, and a function (positions of the acted mesh, time) -> positions of the puppet."""
    import acts
    tracks = {k: tracks[k] for k in "LR"}
    spec, act = acts.ACTS[name][:2]
    me = o.data
    X = np.asarray(S[0], np.float64)
    part = {}
    for p in me.polygons:
        part.setdefault(p.material_index, set()).update(p.vertices)
    base = {i: me.materials[i].name for i in part}
    ids = lambda *k: sorted(set().union(*[v for i, v in part.items() if base[i].startswith(k)] or [set()]))
    eyes, jaw, skin = ids("Human.low-poly"), ids("Human.teeth"), np.array(ids("Human.body"))
    E = X[eyes]
    d = E - E.mean(0)
    ax = np.linalg.svd(d, full_matrices=False)[2][0]
    mid = E.mean(0)
    U = mid - X[jaw].mean(0) if jaw else X[ids("Human.eyebrow")].mean(0) - mid
    U -= ax * (U @ ax)
    U /= np.linalg.norm(U)
    near = skin[np.linalg.norm(X[skin] - mid, axis=1) < 0.20]
    near = near[(X[near] - mid) @ U > -0.06]
    Fw = np.cross(ax, U)
    Fw *= np.sign(Fw @ (mid - X[near].mean(0)))
    c, s = math.cos(-0.16 if jaw else 0.25), math.sin(-0.16 if jaw else 0.25)  # the teeth sit further back than the eyes
    U, Fw = U * c - Fw * s, Fw * c + U * s
    fr = np.stack([np.cross(Fw, U), Fw, U])  # rows
    # skull points that never move against each other
    Z = np.asarray(S[len(S) // 2], np.float64)
    good = near
    for _ in range(6):
        R, t = kabsch(X[good], Z[good])
        e = np.linalg.norm(X[good] @ R.T + t - Z[good], axis=1)
        good = good[e <= np.quantile(e, 0.75)]
    size = 0.92 if spec.get("child") else 1.0
    if not jaw:  # an older figure without teeth: take the head's axes from one that has them, by the same eyes and brows
        import acting
        ro, rS, _ = acting.load("x_plane")
        rx = np.asarray(rS[0], np.float64)
        rp = {}
        for p in ro.data.polygons:
            rp.setdefault(ro.data.materials[p.material_index].name, set()).update(p.vertices)
        pick = lambda k: sorted(next(v for n, v in rp.items() if n.startswith(k)))
        a, b = pick("Human.low-poly") + pick("Human.eyebrow"), eyes + ids("Human.eyebrow")
        if len(a) == len(b):
            Rr, _ = kabsch(rx[a], X[b])
            rm, rj = rx[pick("Human.low-poly")].mean(0), rx[pick("Human.teeth")].mean(0)
            rax = np.linalg.svd(rx[pick("Human.low-poly")] - rm, full_matrices=False)[2][0]
            u = rm - rj - rax * ((rm - rj) @ rax)
            u /= np.linalg.norm(u)
            f = np.cross(rax, u)
            f *= np.sign(f @ (rx[pick("Human.eyebrow")].mean(0) - rm))
            u, f = u * math.cos(-0.16) - f * math.sin(-0.16), f * math.cos(-0.16) + u * math.sin(-0.16)
            U, Fw = Rr @ u, Rr @ f
            fr = np.stack([np.cross(Fw, U), Fw, U])
    org = mid - Fw * 0.066 * size + U * 0.046
    # what belongs to the head: hats and the like, which move with the skull
    R, t = kabsch(X[good], Z[good])
    hat = []
    for i, v in part.items():
        if base[i].startswith((*GONE, *HAIR, "Human.body")):
            continue
        v = np.array(sorted(v))
        if np.linalg.norm(X[v] @ R.T + t - Z[v], axis=1).max() < 0.012 and ((X[v] - mid) @ U).mean() > -0.03 and np.linalg.norm(X[v].mean(0) - mid) < 0.3:
            hat += list(v)
    hat = np.array(sorted(set(hat)), int)
    q = (X - org) @ fr.T
    inhand = np.zeros(len(X), bool)  # replaced by mittens
    for T in tracks.values():
        w, kn = np.array(T[0][:4], float)[:3, 3], np.array(T[0][4], float)
        d = (kn - w) / np.linalg.norm(kn - w)
        a = (X - w) @ d
        inhand |= (a > 0.0) & (np.linalg.norm(X - w, axis=1) < 0.24) & (np.linalg.norm(X - w - a[:, None] * d, axis=1) < 0.12)
    inhead = (q[:, 2] > -0.105) & (np.linalg.norm(q, axis=1) < 0.21)
    hair, hseed, hc, col = look(name, spec, vary, mix)
    H = Head(hair, len(hat) > 0 and spec.get("hatk") not in ("party", "band") and (spec.get("hatk") or True), spec.get("age"), spec.get("sex") == "f", hseed)
    m2 = me.copy()
    bm = bmesh.new()
    bm.from_mesh(m2)
    oi = bm.verts.layers.int.new("oi")
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        v[oi] = v.index
    drop = [f for f in bm.faces if base[f.material_index].startswith((*GONE, *HAIR)) or (base[f.material_index].startswith("Human.body") and all(inhead[v.index] or inhand[v.index] for v in f.verts)) or (base[f.material_index].startswith("glove"))]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    wool = [v for v in bm.verts if v.link_faces and base[v.link_faces[0].material_index].startswith("knitscarf")]
    parts, seen = [], set()
    for v in wool:  # the hanging ends of a scarf are stiff boards on a puppet: keep only what goes round the neck
        if v not in seen:
            seen.add(v)
            part_, todo = [], [v]
            while todo:
                w = todo.pop()
                part_.append(w)
                for e in w.link_edges:
                    o_ = e.other_vert(w)
                    if o_ not in seen:
                        seen.add(o_)
                        todo.append(o_)
            parts.append((sum(w.co.z for w in part_) / len(part_), part_))
    if parts:
        top = max(z for z, _ in parts)
        bmesh.ops.delete(bm, geom=[w for z, p in parts if z < top - 0.08 for w in p], context="VERTS")
    for i, n in base.items():  # close the seams of a gown
        if n.startswith(("gown", "shirt", "slops")):
            bmesh.ops.remove_doubles(bm, verts=list({v for f in bm.faces if f.material_index == i for v in f.verts}), dist=2e-4)
    k = len(m2.materials)
    MV, MF = mitten()
    nh = len(tracks) * len(MV)
    new = [bm.verts.new((0, 0, 0)) for _ in range(H.n + nh)]
    for i, v in enumerate(new):
        v[oi] = -1 - i
    for f, m in zip(H.F, H.M):
        if len(set(f)) == len(f):
            g = bm.faces.new([new[i] for i in f])
            g.material_index, g.smooth = k + m, True
    for j in range(len(tracks)):
        for f in MF:
            if len(set(f)) == len(f):
                g = bm.faces.new([new[H.n + j * len(MV) + i] for i in f])
                g.material_index, g.smooth = k + 6, True
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(m2)
    bm.free()
    for i, n in base.items():
        if n.startswith("Human.body"):
            m2.materials[i] = clay("clayskin", col)
        elif n.startswith("Human.shoes"):
            m2.materials[i] = clay("clayshoe", (0.045, 0.028, 0.018))
        elif not n.startswith((*GONE, *HAIR, "bead", "phone", "screen", "glove", "brass", "gold")):
            m2.materials[i] = clay(n.split(".")[0], tuple(spec["coat"]) if n.startswith("shirt") else tuple(spec["legs"]) if n.startswith("slops") else flat(me.materials[i]), 0.75, 0.30)
    k_ = 0.45 if col[0] > 0.35 else 0.10
    for m in (clay("clayskin", col), clay("clayhair", tuple(max(0.012, c) for c in hc), 0.7, 0.6), clay("bead", (0.004, 0.004, 0.005), 0.08, 0.0), clay("mouth", (0.20, 0.016, 0.018) if k_ > 0.3 else (0.26, 0.022, 0.025), 0.5, 0.0), clay("cheek", tuple(c * (1 - k_) + k_ * d for c, d in zip(col, (0.80, 0.10, 0.09))), 0.7, 0.2), clay("clayteeth", (0.80, 0.76, 0.66), 0.5, 0.0)):
        m2.materials.append(m)
    gl = [flat(me.materials[i]) for i, n in base.items() if n.startswith("glove")]
    m2.materials.append(clay("clayglove", gl[0], 0.85) if gl else clay("clayskin", col))
    idx = np.zeros(len(m2.vertices), int)
    m2.attributes["oi"].data.foreach_get("value", idx)
    old = idx >= 0
    # clothes and skin lose their small creases and get a little stouter; props and hats stay as they are
    stiff = set(ids("bead", "phone", "screen")) | set(hat.tolist())
    soft = np.array([i >= 0 and i not in stiff for i in idx])
    puff = np.array([i >= 0 for i in idx]) & soft & ~np.isin(idx, skin)
    bare = soft & np.isin(idx, skin)
    Ed = np.empty(len(m2.edges) * 2, int)
    m2.edges.foreach_get("vertices", Ed)
    Ed = Ed.reshape(-1, 2)
    Ed = Ed[old[Ed[:, 0]] & old[Ed[:, 1]]]
    deg = np.maximum(1, np.bincount(Ed.ravel(), minlength=len(idx)))
    tri = np.array([(p.vertices[0], p.vertices[1], p.vertices[2]) for p in m2.polygons if old[p.vertices[0]]])
    # small metal things sit on the cloth and ride with the nearest bit of it, so that the plumper cloth does not swallow them
    metal = set(ids("button", "wire")) - set(hat.tolist())
    pin = np.array([k_ for k_, i in enumerate(idx) if i in metal], int)
    if len(pin):
        soft[pin] = puff[pin] = False
        cl = np.flatnonzero(puff)
        near_ = cl[[int(((X[idx[cl]] - X[idx[p]]) ** 2).sum(1).argmin()) for p in pin]]
    A0, seed = X[good], (sum(map(ord, name)) + 31 * (vary or 0)) % 97
    ty, tp = TURN.get(name, (0, 0))
    calm = CALM.get(name[0] if name[1] == "_" else "", {})
    grow = 1.20 * size * BIG

    def pose(P, t):
        import acting
        P = np.asarray(P, np.float64)
        R, _ = kabsch(A0, P[good])
        c = P[good].mean(0) + R @ (org - A0.mean(0))
        lift = np.zeros(3)
        if name == "x_scott":  # his cheek clears the rope
            c = c + NUDGE
        if name.endswith("_sit"):  # sits on a bigger head
            lift[2] = 0.15
        B = R @ fr.T  # columns: x, f, u in the world
        B = B @ np.array([[math.cos(ty), -math.sin(ty), 0], [math.sin(ty), math.cos(ty), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(tp), -math.sin(tp)], [0, math.sin(tp), math.cos(tp)]])
        a = act(t)
        h = H.at(a.get("face") or calm, acting.blink(t + 1.5 + seed % 11 * 0.43, seed), a.get("gaze", (0, 0))) * size * BIG
        out = np.empty((len(idx), 3))
        if len(hat):
            P = P.copy()
            P[hat] = c + (P[hat] - c) * grow + B[:, 2] * (0.060 if spec.get("hatk") == "cocked" else 0.044)
        out[old] = P[idx[old]]
        q = soften(out, Ed, deg, soft, 7)
        q = soften(q, Ed, deg, bare, 22)
        fn = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
        nr = np.stack([np.bincount(tri.T.ravel(), np.tile(fn[:, i], 3), len(q)) for i in range(3)], 1)
        nr /= np.maximum(1e-12, np.linalg.norm(nr, axis=1))[:, None]
        new_ = np.where(puff[:, None], q + 0.014 * nr, q)
        if len(pin):
            new_[pin] = out[pin] + (new_ - out)[near_] + 0.004 * nr[near_]
        out = new_
        extra = [c + h @ B.T]
        f = t * rate
        for sd, T in tracks.items():
            x = f % len(T) if loop else max(0.0, min(len(T) - 1.0001, f))
            i, u = int(x), x % 1
            p, q_ = T[i], T[(i + 1) % len(T)]  # between two samples, as the rest of the body
            W, kn = (np.array(p[:4], float) * (1 - u) + np.array(q_[:4], float) * u), (np.array(p[4], float) * (1 - u) + np.array(q_[4], float) * u)
            y = kn - W[:3, 3]
            y /= np.linalg.norm(y)
            z = W[:3, 2] / np.linalg.norm(W[:3, 2])
            z = z - y * (z @ y)
            z /= np.linalg.norm(z)
            x = np.cross(y, z)
            m = MV * ((1 if sd == "L" else -1), 1, 1) * (1.12 * size if not spec.get("child") else 0.72)
            extra.append(W[:3, 3] + m @ np.stack([x, y, z]))
        out[~old] = np.vstack(extra)[-1 - idx[~old]]
        out += lift
        return out
    return m2, pose


def miniature(scene, amount=0.72, soft=5):
    """The set as a table-top model: textures calmed towards one colour, relief softened, a hand-worked surface."""
    for m in bpy.data.materials:
        if not m.node_tree or m.name.startswith(("clay", "bead", "mouth", "cheek")):
            continue
        nt = m.node_tree
        for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
            c = b.inputs["Base Color"]
            if c.links and c.links[0].from_node.type in ("TEX_IMAGE", "MIX", "MIX_RGB", "HUE_SAT", "BRIGHTCONTRAST", "GAMMA") and m.users:
                im = next((n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.image.colorspace_settings.name != "Non-Color"), None)
                src = c.links[0].from_socket
                mx = nt.nodes.new("ShaderNodeMixRGB")
                mx.inputs[0].default_value = amount
                if im and im.size[0]:
                    a = np.empty(len(im.pixels), np.float32)
                    im.pixels.foreach_get(a)
                    a = a.reshape(-1, im.channels)[:: max(1, len(a) // im.channels // 20000), :3].mean(0)
                    if not im.is_float:
                        a = ((a + 0.055) / 1.055) ** 2.4
                    k = nt.nodes.new("ShaderNodeRGB")
                    k.outputs[0].default_value = (*a, 1)
                    nt.links.new(src, mx.inputs[1])
                    nt.links.new(k.outputs[0], mx.inputs[2])
                    nt.links.new(mx.outputs[0], c)
            for n in nt.nodes:
                if n.type == "NORMAL_MAP":
                    n.inputs["Strength"].default_value *= 0.3
                if n.type == "BUMP":
                    n.inputs["Strength"].default_value *= 0.6
            if not b.inputs["Roughness"].links and b.inputs["Metallic"].default_value < 0.5 and b.inputs["Transmission Weight"].default_value < 0.1:
                b.inputs["Roughness"].default_value = max(0.62, b.inputs["Roughness"].default_value)
    d = scene.camera.data.dof
    d.use_dof = True
    d.aperture_fstop = max(0.25, d.aperture_fstop / soft)
