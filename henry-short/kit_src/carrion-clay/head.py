"""Clay head, hand and material of the puppets in kit_src/new-year-ball/toy.py (draft/2026-12-30-new-year-ball), with a rougher, hand-pressed clay material."""
import math
from random import Random

import bpy
import numpy as np

RX, RF, RU = 0.108, 0.112, 0.132
SIZE = 1.12
BIG = 1.36
# Clay texture strength: every number Saawan may want changed, in one place (the softer look Saawan approved on the accelerator short, commit ad4e6e0: half of 81a010b).
PRINT, RIDGES = 9.0, 17  # thumbprints per metre of clay, ridges per cell
PRINT_SHARE = 0.84  # cells with a print: colour pick above this (0.84 = about one in six)
PRINT_DEPTH, PRINT_RIDGE = 0.0011, 0.00018  # metres: a print's dish, its ridges
DENT_NEAR, DENT_FAR = 0.027, 0.009  # metres of thumb-dent relief at dent 0.35, near and far (far=True) clay
KNEAD_NEAR, KNEAD_FAR = 0.0033, 0.0006  # metres of kneaded unevenness at dent 0.35
TONE = {"grain": (0.62, 1.18), "skin": (0.90, 1.06), "other": (0.86, 1.09)}  # colour range: darkest, lightest times the base colour
DENT = {"skin": 0.55, "coat": 0.40, "trousers": 0.3}  # dent of the puppets' skin and clothes
BLUSH, BLUSH_R = 0.45, 0.020  # cheek blush: strength at its centre on light skin (dark skin a quarter of it), fall-off radius in head units


def clay(name, col, rough=0.6, dent=0.35, grain=None, far=False, prints=True):
    """Modelling clay worked by hand: broad thumb dents, clear thumbprints here and there, shallow drags, uneven colour. `grain` = axis of dragged tool marks.
    Marks are of medium size on purpose: finer ones are redrawn by the denoiser on every frame and shimmer.
    Everything is tied to the vertex attribute "rest", so the marks ride with a figure instead of swimming over it."""
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    N = lambda k: nt.nodes.new("ShaderNode" + k)  # noqa: E731
    L = nt.links.new
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, 0.32
    b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Scale"].default_value = (0.10 if name == "clayskin" else 0.0), 0.01
    at = N("Attribute")
    at.attribute_name = "rest"
    if name in ("bead", "mouth"):
        b.inputs["Base Color"].default_value = (*col, 1)
        return m
    P = at.outputs["Vector"]
    if grain is not None:
        mp = N("Mapping")
        mp.inputs["Scale"].default_value = [0.10 if i == grain else 1.0 for i in range(3)]
        L(P, mp.inputs[0])

    def noise(scale, detail=1.0, src=None):
        n = N("TexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        L(src or P, n.inputs["Vector"])
        return n.outputs[0]

    def mathn(op, x, y=None, z=None):
        n = N("Math")
        n.operation = op
        for i, v in enumerate((x, y, z)):
            if v is not None:
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    L(v, n.inputs[i])
        return n.outputs[0]
    # colour: kneaded clay is never quite one colour
    rp = N("ValToRGB")
    e = rp.color_ramp.elements
    lo, hi = TONE["grain"] if grain is not None else TONE["skin"] if name == "clayskin" else TONE["other"]
    e[0].position, e[1].position = 0.32, 0.70
    e[0].color, e[1].color = (*(c * lo for c in col), 1), (*(min(0.9, c * hi) for c in col), 1)
    L(noise(7, 3.0) if grain is None else noise(24, 2.0, mp.outputs[0]), rp.inputs[0])
    if name == "clayskin":  # cheeks: the head's "blush" attribute tints the skin towards red, fading out; hands have none
        bl, mx = N("Attribute"), N("Mix")
        bl.attribute_name, mx.data_type, mx.blend_type = "blush", "RGBA", "MIX"
        L(mathn("MULTIPLY", bl.outputs["Fac"], BLUSH * (1 if col[0] > 0.35 else 0.27)), mx.inputs["Factor"])
        L(rp.outputs[0], mx.inputs["A"])
        mx.inputs["B"].default_value = (0.80, 0.10, 0.09, 1)
        L(mx.outputs["Result"], b.inputs["Base Color"])
    else:
        L(rp.outputs[0], b.inputs["Base Color"])
    # relief, in metres: thumb dents, then a kneaded unevenness
    k = dent / 0.35
    h = mathn("MULTIPLY", mathn("SQRT", mathn("ADD", mathn("POWER", mathn("ABSOLUTE", mathn("SUBTRACT", noise(11, 0.0), 0.5)), 2.0), 0.0007)), (DENT_FAR if far else DENT_NEAR) * k)
    h = mathn("MULTIPLY_ADD", noise(38, 1.0), (KNEAD_FAR if far else KNEAD_NEAR) * k, h)
    if prints and not far and dent >= 0.15:  # thumbprints: each cell of a Voronoi pattern holds one, a shallow dish with its own ridges
        vo = N("TexVoronoi")
        vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = PRINT, 0.9
        L(P, vo.inputs["Vector"])
        off, sep, pick = N("VectorMath"), N("SeparateXYZ"), N("SeparateColor")
        off.operation = "SUBTRACT"
        L(P, off.inputs[0])
        L(vo.outputs["Position"], off.inputs[1])
        L(off.outputs[0], sep.inputs[0])
        L(vo.outputs["Color"], pick.inputs[0])
        r = mathn("ADD", vo.outputs["Distance"], mathn("MULTIPLY", mathn("ADD", sep.outputs[2], mathn("MULTIPLY", sep.outputs[1], 0.6)), 0.55 * PRINT))  # loops, not rings
        r = mathn("MULTIPLY_ADD", mathn("SUBTRACT", noise(13, 0.0), 0.5), 0.8, r)
        inside = N("MapRange")
        inside.interpolation_type = "SMOOTHSTEP"
        inside.inputs["From Min"].default_value, inside.inputs["From Max"].default_value = 0.44, 0.26
        L(vo.outputs["Distance"], inside.inputs["Value"])
        press = mathn("MULTIPLY", inside.outputs[0], mathn("GREATER_THAN", pick.outputs[0], PRINT_SHARE))  # about one cell in six carries a print
        ridge = mathn("MULTIPLY", mathn("SINE", mathn("MULTIPLY", r, math.tau * RIDGES)), press)
        h = mathn("MULTIPLY_ADD", ridge, PRINT_RIDGE, h)
        h = mathn("MULTIPLY_ADD", press, -PRINT_DEPTH, h)
    if grain is not None:
        h = mathn("MULTIPLY_ADD", noise(48, 1.0, mp.outputs[0]), 0.012, h)
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.85, 1.0
    L(h, bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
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
        cheeks = [np.array((sx * 0.062, surf(sx * 0.062, -0.036, 0.0), -0.036)) for sx in (-1, 1)]  # rosy cheeks: a soft blush in the skin, no raised disc (Saawan)
        # hair: a thick cap of rolled clay with grooves, longer at the back
        h, hf = orb(180, 76)  # fine enough for a clean hairline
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
        if style == "part":  # a round crown instead of a peak
            q[:, 0] *= 1 + 0.20 * np.clip(up, 0, 1) * np.clip(1.6 - 1.2 * up, 0, 1)
            q[:, 2] -= 0.35 * np.clip(q[:, 2] - 0.105, 0, None)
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
        self.blush = np.clip(sum(np.exp(-np.sum((self.fix - c) ** 2, 1) / (2 * BLUSH_R ** 2)) for c in cheeks), 0, 1)  # per vertex of fix, 0..1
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
        out.append(np.stack([x, surf(x, u, 0.0052), u], 1))
        show = float(np.clip((grin - 0.3) * 5, 0, 1) * np.clip((opened - 0.25) * 6, 0, 1))
        top = -0.060 + 0.020 * smile * (1 - 0.65 * grin) * (a * a - 0.35) + (1 - 0.8 * grin) * H * bow - 0.012 * opened * (1 - grin)
        u = top - 0.0015 - (0.5 - 0.5 * v) * 0.30 * show * (1.8 * H * bow)
        out.append(np.stack([x * 0.90, surf(x * 0.90, u, 0.0066), u], 1) if show else np.zeros((len(a), 3)))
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
