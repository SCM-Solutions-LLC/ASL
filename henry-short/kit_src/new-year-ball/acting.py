"""Real actions for the figures: planted steps, arms that reach a target, heads that turn.
An act is a function of time returning a pose dict (see `apply`). It is sampled at RATE per second on the MakeHuman
rig, and the whole clothed figure is saved as a mesh plus vertex positions per sample. Bake, then `play` it in a clip.
  blender -b --factory-startup --python acting.py -- --bake NAME [NAME ...] [--sheet OUT.png]"""
import json
import os
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
import people
from kit import ANIM, ASSETS, PI, TAU, bone_world, curl, cyl, grid, inst, join, link, pale, plain, scene, turn, wob
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

RATE = 15
DIR = ASSETS / "nyb_acts"
V = Vector


# ---------------------------------------------------------------- timing
def K(t, *ks):
    """Eased value through keys (time, value or tuple); holds before the first and after the last."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if t < b:
            u = (t - a) / (b - a)
            u = u * u * u * (u * (6 * u - 15) + 10)
            return tuple(x + (y - x) * u for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * u
    return ks[-1][1]


def mix(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def walk(t, p0, p1, t0, t1, step=0.62, width=0.085, soft=0.18, lift=0.07, first="L"):
    """Steps along a line in figure space (x to its left, y backwards: figures face -y). Feet stay where they land."""
    p0, p1 = V((*p0, 0)), V((*p1, 0))
    D = (p1 - p0).length
    d = (p1 - p0) / D
    n = max(1, round(D / step))
    L = D / n
    u = (t - t0) / (t1 - t0)
    if u <= 0:
        s = 0.0
    elif u >= 1:
        s = D
    else:  # even pace with a soft start and stop
        k = 1 / (1 - soft)
        s = D * (k * u * u / (2 * soft) if u < soft else k * (u - soft / 2) if u < 1 - soft else 1 - k * (1 - u) ** 2 / (2 * soft))
    yaw = math.atan2(d.x, -d.y)  # facing along the path
    left = V((math.cos(yaw), math.sin(yaw), 0))
    at = {"L": 0.0, "R": 0.0}
    up, pitch = {"L": 0.0, "R": 0.0}, {"L": 0.0, "R": 0.0}
    order = ("L", "R") if first == "L" else ("R", "L")
    for k in range(n):
        f = order[k % 2]
        land = min((k + 1.5) * L, D)
        q = (s - k * L) / L
        if q >= 1:
            at[f] = land
        elif q > 0:
            w = min(1.0, q / 0.86)  # a moment with both feet down
            e = w * w * (3 - 2 * w)
            up[f] = lift * math.sin(PI * w) ** 1.2
            pitch[f] = 0.55 * math.sin(PI * min(1, w * 1.5)) * (w < 0.67) - 0.22 * math.sin(PI * max(0, (w - 0.6) / 0.4))
            at[f] += (land - at[f]) * e
    feet = {f: (*(p0 + d * at[f] + left * width * (1 if f == "L" else -1))[:2], up[f], yaw, pitch[f]) for f in "LR"}
    pace = 0 if u <= 0 or u >= 1 else min(1.0, 6 * u, 6 * (1 - u))
    ph = PI * s / L * (1 if first == "L" else -1)
    c = p0 + d * s + left * 0.018 * -math.cos(ph) * pace
    sw = math.cos(ph) * pace
    return dict(pos=(c.x, c.y), yaw=yaw, drop=0.018 + 0.022 * pace * abs(math.cos(ph)), feet=feet, twist=0.10 * sw, lean=0.05 * pace,
                swing=sw, pace=pace)


def swing(p, amp=1.0):
    """Arms for a walk: opposite to the legs, elbows a little bent."""
    s = p.get("swing", 0) * amp
    p.setdefault("arm.L", ("dir", (0.15, -0.05 + 0.42 * s, -1), (0.03, 0.20 + 0.40 * max(0, s) + 0.12 * s, -1)))
    p.setdefault("arm.R", ("dir", (0.15, -0.05 - 0.42 * s, -1), (0.03, 0.20 + 0.40 * max(0, -s) - 0.12 * s, -1)))
    return p


# ---------------------------------------------------------------- faces
_two = lambda n, w: {n.replace("*", s): w for s in ("left", "right")}
FACES = {  # expression -> weights of the MakeHuman expression units (CC0)
    "smile": {"mouth-corner-puller": 0.75, "mouth-part-later": 0.15, **_two("eye-*-slit", 0.30), **_two("eyebrows-*-extern-up", 0.15)},
    "laugh": {"mouth-corner-puller": 1.0, "mouth-open": 0.45, "mouth-upward-retraction": 0.35, **_two("eye-*-slit", 0.55), **_two("eyebrows-*-up", 0.35)},
    "shout": {"mouth-open": 0.85, "mouth-corner-puller": 0.45, **_two("eyebrows-*-up", 0.8), **_two("eye-*-opened-up", 0.4)},
    "awe": {"mouth-open": 0.38, **_two("eyebrows-*-up", 0.9), **_two("eye-*-opened-up", 0.6)},
    "fear": {"mouth-open": 0.42, "mouth-retraction": 0.55, "mouth-depression-retraction": 0.35, **_two("eyebrows-*-inner-up", 1.0), **_two("eyebrows-*-up", 0.35), **_two("eye-*-opened-up", 0.9), "neck-platysma": 0.6},
    "dread": {"mouth-open": 0.24, "mouth-retraction": 0.10, **_two("eyebrows-*-inner-up", 1.0), **_two("eyebrows-*-up", 0.30), **_two("eye-*-opened-up", 0.35), "neck-platysma": 0.3},  # fear, held in: lips parted, no bared teeth
    "strain": {"mouth-retraction": 0.20, "mouth-compression": 0.35, **_two("eyebrows-*-down", 0.45), **_two("eye-*-slit", 0.55), "neck-platysma": 0.5},
    "focus": {"mouth-compression": 0.55, **_two("eyebrows-*-down", 0.55), **_two("eye-*-slit", 0.35)},
    "grief": {"mouth-depression": 0.75, "mouth-open": 0.10, **_two("eyebrows-*-inner-up", 1.0), **_two("eyebrows-*-down", 0.25), **_two("eye-*-slit", 0.50)},
    "spent": {"mouth-open": 0.22, "mouth-depression": 0.25, **_two("eyebrows-*-inner-up", 0.45), **_two("eye-*-closure", 0.35)},
    "frown": {"mouth-depression": 0.55, "mouth-compression": 0.45, **_two("eyebrows-*-down", 1.0), **_two("eye-*-slit", 0.4), "nose-compression": 0.3},
    "plead": {"mouth-open": 0.18, **_two("eyebrows-*-inner-up", 1.0), **_two("eyebrows-*-up", 0.3), **_two("eye-*-opened-up", 0.3)},
    "shut": _two("eye-*-closure", 1.0), "say": {"mouth-open": 0.40, "mouth-protusion": 0.15},
}
UNITS = sorted({u for f in FACES.values() for u in f})


class Face:
    """The expression units of one figure, worked out for its skin, brows, lashes, teeth and tongue, driven by one shape key."""

    def __init__(self, bm, objs, race):
        from pathlib import Path as P
        import kit
        from kit import HumanService, TargetService
        M = lambda f, k: HumanService.add_mhclo_asset(str(kit.MH / f), bm, asset_type=k, subdiv_levels=0)
        self.new = {"teeth": M("teeth/teeth_base/teeth_base.mhclo", "Teeth"), "tongue": M("tongue/tongue01/tongue01.mhclo", "Tongue"), "lashes": M("eyelashes/eyelashes01/eyelashes01.mhclo", "Eyelashes")}
        svc = sys.modules[HumanService.__module__]

        def recipe(f):  # how the piece sits on the body
            c = svc.Mhclo()
            c.load(str(kit.MH / f))
            return c
        brow = next(k for k in objs if k.startswith("eyebrow"))
        how = [recipe(f) for f in ("teeth/teeth_base/teeth_base.mhclo", "tongue/tongue01/tongue01.mhclo", "eyelashes/eyelashes01/eyelashes01.mhclo", f"eyebrows/{brow}/{brow}.mhclo")]
        base = P(sys.modules[TargetService.__module__].__file__).parent.parent / "data/targets/expression/units" / race
        follow = [*self.new.values(), objs[brow]]
        co = lambda d: np.array([v.co for v in d], np.float32)
        rest = [co(o.data.vertices) for o in follow]
        b0 = co(bm.data.shape_keys.key_blocks[0].data)
        self.units = {}
        for u in UNITS:
            TargetService.load_target(bm, str(base / f"{u}.target.gz"), weight=1.0, name="xp")
            k = bm.data.shape_keys.key_blocks["xp"]
            row = [co(k.data) - b0]
            for o, q, h in zip(follow, rest, how):
                h.clothes = o
                svc.ClothesService.fit_clothes_to_human(o, bm, h, set_parent=False)
                row.append(co(o.data.vertices) - q)
            bm.shape_key_remove(k)
            self.units[u] = row
        for o, q in zip(follow, rest):
            o.data.vertices.foreach_set("co", q.ravel())
        self.keys = []
        for o in (bm, *follow):
            if not o.data.shape_keys:
                o.shape_key_add(name="Basis")
            k = o.shape_key_add(name="face", from_mix=False)
            k.value = 1.0
            self.keys.append((k, co(o.data.shape_keys.key_blocks[0].data)))
        assert max(np.abs(r[0]).max() for r in self.units.values()) > 0.002, "expression units did nothing"

    def set(self, mix_):
        """mix_: {expression or unit: weight}"""
        w = {}
        for n, a in mix_.items():
            for u, b in FACES.get(n, {n: 1.0}).items():
                w[u] = w.get(u, 0) + a * b
        for i, (k, b) in enumerate(self.keys):
            c = b.copy()
            for u, a in w.items():
                if abs(a) > 1e-3:
                    c += min(a, 1.1) * self.units[u][i]
            k.data.foreach_set("co", c.ravel())


def blink(t, seed):
    """Lids: one quick blink every two to five seconds, now and then a double one."""
    import random
    R, x, v = random.Random(seed * 13 + 5), 0.4, 0.0
    while x < t + 0.3:
        for y in (x, x + 0.30) if R.random() < 0.2 else (x,):
            v = max(v, K(t, (y - 0.07, 0.0), (y, 1.0), (y + 0.05, 1.0), (y + 0.17, 0.0)))
        x += R.uniform(1.8, 4.6)
    return v


def alive(act):
    """The act with the stiffness taken out: the eyes and head lead and settle, the trunk follows a little late and gives."""
    def f(t):
        p = act(t)
        q = act(max(0.0, t - 0.14))
        for k, a in (("look", 0.45), ("nod", 0.40), ("roll", 0.4), ("twist", -0.35), ("side", 0.25), ("lean", 0.20)):
            if k in p or k in q:
                p[k] = p.get(k, 0.0) + a * (p.get(k, 0.0) - q.get(k, 0.0))
        p["gaze"] = p.get("gaze") or (max(-0.45, min(0.45, 2.2 * (p.get("look", 0.0) - q.get("look", 0.0)))), max(-0.3, min(0.3, 1.6 * (p.get("nod", 0.0) - q.get("nod", 0.0)))))
        return p
    return f


# ---------------------------------------------------------------- posing
class Fig:
    def __init__(self, spec, seed=1):
        spec = dict(spec, pose_name="stand")
        faced, combed, fringe = spec.pop("face", False), spec.pop("bald", False), spec.pop("fringe", 0.026)
        for k in ("look", "tilt"):
            spec.pop(k, None)
        self.child = spec.get("child", False)
        self.slops = (spec["coat"], spec["legs"]) if spec.pop("slops", False) else None
        self.finish = spec.pop("finish", None)
        self.seed = seed
        self.skirt = bool(spec.get("skirt"))
        self.rig, parts, self.objs = people.brit(seed=seed, **spec)
        if self.finish:
            parts = parts + self.finish(self.rig, self.objs)
        self.face = None
        if faced:
            race = max(spec.get("race") or people.FAIR, key=(spec.get("race") or people.FAIR).get)
            self.face = Face(parts[0], self.objs, race)
            parts += self.face.new.values()
            pale(self.face.new["teeth"], (0.80, 0.70, 0.55))
            people.lived_in(parts[0], seed)
            hk = next((k for k in self.objs if (people.kit_data / "hair" / k).is_dir()), None)
            if hk and not combed:
                parts.append(people.strands(self.objs, hk, spec.get("hairc", (0.10, 0.055, 0.025)), seed, length=fringe, lift=0.30 if fringe > 0.02 else 0.6))
            self.objs.update(self.face.new)
        pb = self.pb = self.rig.pose.bones
        self.body = [o for o in parts if o.parent == self.rig or o in self.objs.values() or o == parts[0]]
        self.extra = [o for o in parts if o not in self.body]
        bpy.context.view_layer.update()
        self.b0 = {b.name: b.matrix.copy() for b in pb}  # the pose the hats and skirts were made in
        dg = bpy.context.evaluated_depsgraph_get()
        self.fix = []
        for o in self.extra:
            me = o.evaluated_get(dg).to_mesh()
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            M = np.array(o.matrix_world, np.float64)
            self.fix.append((o, co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], self.bone_for(o)))
        self.cloth = {}
        if any(b.startswith("cloth") for _, _, b in self.fix):
            self.coat = next(i for i, o in enumerate(self.body) if "suit" in o.name)
            C = self.vert(self.body[self.coat], dg)
            kd = KDTree(len(C))
            for i, v in enumerate(C):
                kd.insert(v, i)
            kd.balance()
            for o, c, b in self.fix:
                if b.startswith("cloth"):
                    if o.name.startswith("tails"):  # they hang from the waist of the coat, not from the thighs
                        top = np.where(C[:, 2] > c[:, 2].max() - 0.03)[0]
                        ix = np.array([top[np.argsort(((C[top] - (v[0], v[1], c[:, 2].max())) ** 2).sum(1))[:24]] for v in c])
                    else:
                        ix = np.array([[i for _, i, _ in kd.find_n(v, 5)] for v in c])
                    self.cloth[o.name] = (ix, c - C[ix].mean(1))
        # rest data for the feet
        for b in pb:
            b.matrix_basis = Matrix()
        bpy.context.view_layer.update()
        self.foot0 = {s: (pb["foot." + s].matrix.copy(), pb["foot." + s].head.copy(), pb["foot." + s].tail.copy()) for s in "LR"}
        self.hands = {}
        for s in "LR":
            for name, a in (("loose", (0.16, 0.22, 0.26, 0.30)), ("fist", (1.05, 1.1, 1.1, 1.1))):
                for b in pb:
                    b.matrix_basis = Matrix()
                bpy.context.view_layer.update()
                curl(self.rig, s, a)
                self.hands[s, name] = {b.name: b.matrix_basis.to_quaternion() for b in pb if b.name.startswith("finger") and b.name.endswith(s)}
        self.arm = [m for o in self.body for m in o.modifiers]
        self.show = [m.show_viewport for m in self.arm]
        self.loose = []
        if self.slops:
            for b in pb:
                b.matrix_basis = Matrix()
            self.loose = self._loose()
            by = {}
            for o in self.loose:
                for sl in o.material_slots:
                    by[sl.material.name.split(".")[0]] = sl.material
            people.wet_cloth = lambda n, c: by[n]  # one set of materials, not one per sample

    def _loose(self):
        return people.loose(self.rig, *self.slops, self.seed)

    def bone_for(self, o):
        n = o.name.split(".")[0]
        if n == "gown":
            return "gown"
        if o.get("bone"):
            return o["bone"]
        return "head"

    @staticmethod
    def vert(o, dg):
        me = o.evaluated_get(dg).to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world, np.float64)
        return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]

    # -- small bone tools in armature space
    def up(self):
        bpy.context.view_layer.update()

    def aim(self, bone, end, d):
        a = self.pb[bone]
        q = (self.pb[end].head - a.head).rotation_difference(d)
        a.matrix = Matrix.Translation(a.head) @ q.to_matrix().to_4x4() @ a.matrix.to_3x3().to_4x4()
        self.up()

    def reach(self, hi, lo, end, target, pole):
        a = self.pb[hi].head.copy()
        l1, l2 = (self.pb[lo].head - a).length, (self.pb[end].head - self.pb[lo].head).length
        d = target - a
        r = max(abs(l1 - l2) + 0.02, min(d.length, (l1 + l2) * 0.9985))
        d.normalize()
        x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
        h = math.sqrt(max(0, l1 * l1 - x * x))
        p = pole - d * pole.dot(d)
        p.normalize()
        joint = a + d * x + p * h
        self.aim(hi, lo, joint - a)
        self.aim(lo, end, a + d * r - self.pb[lo].head)

    def apply(self, p, t):
        """pos, yaw, drop, feet, hip (tilt), lean, side, twist, look, nod, roll, arm.L/R, fist.L/R, palm.L/R"""
        pb, rig, s0 = self.pb, self.rig, self.seed * 31
        self.p = p
        for m in self.arm:
            m.show_viewport = False
        for b in pb:
            b.matrix_basis = Matrix()
        g = lambda k, d=0.0: p.get(k, d)
        x, y = g("pos", (0, 0))
        calm = 1 - 0.7 * g("pace")
        x += 0.014 * wob(t, s0, 0.35) * calm * g("alive", 1)
        yaw = g("yaw")
        rig.location = (x, y, -g("drop", 0.012) + g("rise"))
        rig.rotation_euler = (0, 0, yaw)
        self.up()
        Mi = rig.matrix_world.inverted()
        rate = p.get("breath", 1.0)  # 1 at rest, 2 and more when winded
        br = 0.012 * rate * math.sin(t * (1.5 + 0.9 * rate) + s0)
        if g("sit"):  # whole pelvis tipped back or forward
            turn(rig, "root", (1, 0, 0), g("sit"))
        ln = g("lean") + 0.012 * wob(t, s0 + 1, 0.4)
        for b, w in (("spine05", 0.30), ("spine04", 0.2), ("spine03", 0.25), ("spine02", 0.25)):
            M = Matrix.Rotation(ln * w + (br if b == "spine02" else 0), 3, "X") @ Matrix.Rotation(g("side") * w, 3, "Y") @ Matrix.Rotation(g("twist") * w, 3, "Z")
            q = M.to_quaternion()
            if abs(q.angle) > 1e-6:
                turn(rig, b, q.axis, q.angle)
        look, nod, roll = g("look") + 0.05 * wob(t, s0 + 2, 0.5) * g("alive", 1), g("nod") + 0.03 * wob(t, s0 + 3, 0.45), g("roll") + 0.02 * wob(t, s0 + 4, 0.4)
        for b, w in (("neck01", 0.3), ("neck02", 0.2), ("head", 0.5)):
            if b not in pb:
                continue
            q = (Matrix.Rotation(look * w, 3, "Z") @ Matrix.Rotation(nod * w, 3, "X") @ Matrix.Rotation(roll * w, 3, "Y")).to_quaternion()
            turn(rig, b, q.axis, q.angle)
        if self.child:
            pb["head"].scale = (1.22,) * 3
        feet = g("feet", None) or {}
        for s, sx in (("L", 1), ("R", -1)):
            R0, A0, B0 = self.foot0[s]
            if feet.get(s) == "free":
                th, sh = p["leg." + s]
                self.aim("upperleg01." + s, "lowerleg01." + s, V((th[0] * sx, -th[1], th[2])))
                self.aim("lowerleg01." + s, "foot." + s, V((sh[0] * sx, -sh[1], sh[2])))
                continue
            f = feet.get(s) or (A0.x + 0.012 * sx, A0.y, 0, 0.13 * sx, 0)
            fx, fy, fz, fyaw, pit = f
            Ry, Rx = Matrix.Rotation(fyaw, 3, "Z"), Matrix.Rotation(pit, 3, "X")
            piv = V((A0.x, B0.y, 0)) if pit > 0 else V((A0.x, A0.y + 0.05, 0))  # heel lifts about the toes, toes lift about the heel
            a = Rx @ (A0 - piv) + piv - V((A0.x, A0.y, 0))
            w = V((fx, fy, fz)) + Ry @ a
            tgt = Mi @ w
            kp = p.get("knee." + s) or (0.10 + g("knees"), 1, 0)  # which way the knee points: (out, forward, up)
            fw = (Mi.to_3x3() @ (Ry @ V((kp[0] * sx, -kp[1], kp[2])))).normalized()
            self.reach("upperleg01." + s, "lowerleg01." + s, "foot." + s, tgt, fw)
            R = Mi.to_3x3() @ Ry @ Rx @ R0.to_3x3()
            pb["foot." + s].matrix = Matrix.Translation(pb["foot." + s].head) @ R.to_4x4()
            self.up()
            if pit > 0.05 and "toe1-1." + s in pb:  # toes stay on the ground while the heel lifts
                for i in range(1, 6):
                    if f"toe{i}-1.{s}" in pb:
                        turn(rig, f"toe{i}-1.{s}", Mi.to_3x3() @ Ry @ V((1, 0, 0)), -pit * 0.8)
        for s, sx in (("L", 1), ("R", -1)):
            a = p.get("arm." + s, ("dir", (0.15, 0.02 + 0.03 * wob(t, s0 + 5 + sx, 0.4), -1), (0.05, 0.22 + 0.05 * wob(t, s0 + 8 + sx, 0.4), -1)))
            if a[0] == "blend":  # ("blend", a, b, u): both given as directions
                a = ("dir", mix(tuple(V(a[1][1]).normalized()), tuple(V(a[2][1]).normalized()), a[3]), mix(tuple(V(a[1][2]).normalized()), tuple(V(a[2][2]).normalized()), a[3]))
            raise_ = 0
            if a[0] == "dir":
                raise_ = max(0, V(a[1]).normalized().z)
            if self.face:
                p = {**p, "shrug." + s: p.get("shrug." + s, 0.0) + 1.6 * max(0.0, br)}  # the shoulders rise with the breath
            if raise_ or p.get("shrug." + s):
                for b in ("clavicle." + s, "shoulder01." + s):
                    if b in pb:
                        turn(rig, b, (0, -1, 0), sx * (0.18 * raise_ + p.get("shrug." + s, 0)))
            if a[0] == "dir":
                self.aim("upperarm01." + s, "lowerarm01." + s, V((a[1][0] * sx, -a[1][1], a[1][2])))
                self.aim("lowerarm01." + s, "wrist." + s, V((a[2][0] * sx, -a[2][1], a[2][2])))
            else:  # ("to", point in figure space, elbow direction (out, forward, up) of the body)
                pole = a[2] if len(a) > 2 else (0.5, -0.5, -0.8)
                self.reach("upperarm01." + s, "lowerarm01." + s, "wrist." + s, Mi @ V(a[1]), V((pole[0] * sx, -pole[1], pole[2])))
            pr = p.get("palm." + s, 0.0)  # roll of the hand about the forearm
            if pr:
                ax = (pb["wrist." + s].head - pb["lowerarm01." + s].head).normalized()
                turn(rig, "lowerarm02." + s, ax, pr * sx * 0.5)
                turn(rig, "wrist." + s, ax, pr * sx * 0.5)
            wb = p.get("wrist." + s)
            if wb:  # point the hand itself (out, forward, up)
                self.aim("wrist." + s, "finger3-1." + s, V((wb[0] * sx, -wb[1], wb[2])))
            u = p.get("fist." + s, 0.0)
            for n, q in self.hands[s, "loose"].items():
                pb[n].matrix_basis = q.slerp(self.hands[s, "fist"][n], u).to_matrix().to_4x4()
        if self.face:
            gx, gy = p.get("gaze") or (0.0, 0.0)
            gx, gy = gx + 0.05 * wob(t, s0 + 11, 0.9), gy + 0.03 * wob(t, s0 + 12, 0.8)
            for s in "LR":
                turn(rig, "eye." + s, (0, 0, 1), gx)
                turn(rig, "eye." + s, (1, 0, 0), gy)
            fx = dict(p.get("face") or {})
            shut = max(fx.get("shut", 0.0), blink(t, self.seed))
            fx["shut"] = shut
            self.face.set(fx)
        for m, v in zip(self.arm, self.show):
            m.show_viewport = v
        self.up()

    @staticmethod
    def flap(q, c, t):
        """Coat tails swing a little, most at the hem."""
        h = np.clip((c[:, 2].max() - c[:, 2]) / 0.4, 0, 1) ** 1.5
        q[:, 1] += h * 0.014 * math.sin(t * 3.1)
        q[:, 0] += h * 0.012 * math.sin(t * 2.3 + 1)
        return q

    @staticmethod
    def clear(g, legs, hip, nu=91, gap=0.022, bins=48):
        """Push the skirt out where a knee or shoe would come through."""
        R = g.reshape(nu, -1, 3).transpose(1, 0, 2).copy()  # kit.grid stores columns; work on rings
        for r in R:
            c, z = r.mean(0), r[:, 2].mean()
            if z > hip:
                continue
            L = legs[np.abs(legs[:, 2] - z) < 0.07][:, :2] - c[:2]
            if not len(L):
                continue
            rad = np.hypot(*L.T)
            L, rad = L[rad < 0.62], rad[rad < 0.62]
            if not len(L):
                continue
            k = ((np.arctan2(L[:, 1], L[:, 0]) / TAU % 1) * bins).astype(int) % bins
            m = np.zeros(bins)
            np.maximum.at(m, k, rad + gap)
            m = np.maximum.reduce([np.roll(m, i) for i in (-2, -1, 0, 1, 2)])
            m = sum(np.roll(m, i) * w for i, w in ((-2, 0.1), (-1, 0.22), (0, 0.36), (1, 0.22), (2, 0.1)))
            d = r[:, :2] - c[:2]
            q = np.hypot(*d.T)
            want = np.interp((np.arctan2(d[:, 1], d[:, 0]) / TAU % 1) * bins, np.arange(-1, bins + 1) + 0.5, np.concatenate((m[-1:], m, m[:1])))
            r[:, :2] = c[:2] + d * np.maximum(1, want / np.maximum(q, 1e-3))[:, None]
        return R.transpose(1, 0, 2).reshape(-1, 3)

    def coords(self, t):
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in self.body:
            out.append(self.vert(o, dg))
        legs = np.concatenate(out)
        W = lambda b, e="head": np.array(self.rig.matrix_world @ getattr(self.pb[b], e))
        for s in "LR":  # hands and sleeves do not push the skirt
            a, d = W("lowerarm01." + s), W("finger3-3." + s, "tail") - W("lowerarm01." + s)
            u = np.clip((legs - a) @ d / (d @ d), 0, 1)[:, None]
            legs = legs[np.linalg.norm(legs - a - u * d, axis=1) > 0.11]
        hipz = W("upperleg01.L")[2] - 0.10
        RM = self.rig.matrix_world
        delta = lambda b: np.array(RM @ self.pb[b].matrix @ self.b0[b].inverted(), np.float64)
        ap = lambda M, c: c @ M[:3, :3].T + M[:3, 3]
        for o, c, b in self.fix:
            if b == "gown":  # bodice end follows the ribs, the middle the hips, the hem the feet, a moment late
                zt, zh = c[:, 2].max(), self.b0["upperleg01.L"].translation.z
                up, hip = ap(delta("spine03"), c), ap(delta("root"), c)
                hip[:, 2] = c[:, 2] * (RM.translation.z + zh) / zh
                fc = sum(((RM @ self.pb["foot." + s].head) for s in "LR"), V()) / 2 - sum((self.b0["foot." + s].translation for s in "LR"), V()) / 2
                a = self.rig.rotation_euler.z
                R = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))
                low = c @ R + np.array((fc.x, fc.y, 0))
                self.lag = getattr(self, "lag", low.mean(0)) * 0.72 + low.mean(0) * 0.28
                w = np.clip((c[:, 2] - zh * 0.98) / (zt - zh * 0.98), 0, 1)[:, None]
                w = w * w * (3 - 2 * w)
                h = np.clip(1 - c[:, 2] / (zh * 0.98), 0, 1)[:, None] ** 1.3
                b_ = hip * (1 - h) + (low + (self.lag - low.mean(0)) * np.array((0.8, 0.8, 0))) * h
                fl = c[:, 0] * 0 + 1
                ang = np.arctan2(c[:, 1], c[:, 0])
                sway = 0.012 * np.sin(3 * ang + t * 2.6)[:, None] * h
                r = c.copy()
                r[:, 2] = 0
                b_ += r * sway / 0.3 * fl[:, None]
                out.append(self.clear(up * w + b_ * (1 - w), legs, hipz))
            elif b.startswith("cloth"):
                ix, off = self.cloth[o.name]
                q = out[self.coat][ix].mean(1) + off @ delta(b.split(":")[1])[:3, :3].T
                out.append(self.flap(q, c, t) if o.name.startswith("tails") else q)
            else:
                q = ap(delta(b), c)
                if b == "head" and self.p.get("hat"):
                    side, u = self.p["hat"]  # held by the brim: the hat goes where the fingers are
                    sx = 1 if side == "L" else -1
                    k = np.argmax(c[:, 0] * sx)
                    w = np.array(self.rig.matrix_world @ self.pb["finger2-2." + side].head)
                    q = q + (w - q[k]) * min(1.0, 4 * u)
                out.append(q)
        if self.slops:
            for o in self._loose():
                me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
                co = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", co)
                out.append(co.reshape(-1, 3).astype(np.float64))
                bpy.data.objects.remove(o)
        return np.concatenate(out).astype(np.float32)


# ---------------------------------------------------------------- trimmings of the 1810s
def on_chest(rig, objs, pts, back=False):
    """Points (x, z) thrown onto the front of the coat, or its back."""
    coat = next(o for k, o in objs.items() if "suit" in k)
    ev = coat.evaluated_get(bpy.context.evaluated_depsgraph_get())
    Mi = coat.matrix_world.inverted()
    out = []
    for x, z in pts:
        s = 1 if back else -1
        ok, p, n, _ = ev.ray_cast(Mi @ V((x, 0.6 * s, z)), (Mi.to_3x3() @ V((0, -s, 0))).normalized())
        out.append(coat.matrix_world @ p + V((0, 0.006 * s, 0)) if ok else V((x, 0.12 * s, z)))
    return out


def neck(rig, collar, cravat=(0.62, 0.60, 0.55), knot=True):
    """A white neckcloth wound high, under a standing coat collar."""
    B = lambda n, tail=False: bone_world(rig, n, tail)
    a, top = B("neck01"), B("head")
    ax = (top - a).normalized()
    linen, cl = plain("neckcloth", cravat, 0.9, sheen=0.2), plain("collarc", collar, 0.85, sheen=0.2)
    out = [grid("cravat", 40, 6, lambda u, v: tuple(a + ax * (-0.035 + 0.090 * v) + V((math.sin(u * TAU) * (0.074 - 0.006 * v), -math.cos(u * TAU) * (0.074 - 0.004 * v) + 0.004, 0)) * (1 + 0.03 * math.sin(v * 17 + math.sin(u * TAU) * 2))), [linen])]
    if knot:
        out.append(grid("frill", 14, 12, lambda u, v: tuple(a + V(((u - 0.5) * (0.035 + 0.055 * v), -0.074 - 0.035 * v - 0.010 * math.sin(u * 19) * v - 0.014 * math.sin(u * PI), -0.012 - 0.135 * v))), [linen]))
    c = grid("collar", 44, 5, lambda u, v: tuple(a + ax * (-0.045 + v * 0.072) + V((math.sin((u - 0.5) * 4.9) * (0.086 + 0.004 * v), math.cos((u - 0.5) * 4.9) * (0.084 + 0.004 * v) + 0.008, 0))), [cl])
    c.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    for o in out + [c]:
        o["bone"] = "neck01"
    out[-1]["bone"] = "cloth:spine01" if knot else "neck01"
    return out + [c]


def tails(rig, objs, col, length=0.50):
    """Coat tails hung on the back of the coat; they follow the cloth they hang from."""
    hip, m, out = bone_world(rig, "spine05", False), plain("tailcloth", col, 0.85, sheen=0.2), []
    coat = next(o for k, o in objs.items() if "suit" in k)
    ev, Mi = coat.evaluated_get(bpy.context.evaluated_depsgraph_get()), coat.matrix_world.inverted()
    z0 = hip.z + 0.10

    def reach(a):
        d = V((math.sin(a), math.cos(a), 0))
        ok, p, _, _ = ev.ray_cast(Mi @ (V((hip.x, hip.y, z0)) + d * 0.6), (Mi.to_3x3() @ -d).normalized())
        return ((coat.matrix_world @ p) - V((hip.x, hip.y, z0))).length if ok else 0.13
    for s in (-1, 1):  # figures face -y, so the tails hang on the +y side
        rad = [reach((0.02 + i / 30 * 1.45) * s) for i in range(31)]

        def f(u, v, s=s, rad=rad):
            a = (0.02 + u * 1.45) * s
            q = rad[round(u * 30)] + 0.007 + 0.045 * v ** 0.8 + (0.004 + 0.014 * v) * math.sin(u * 13 + s) * min(1, v * 3)
            return (hip.x + math.sin(a) * q, hip.y + math.cos(a) * q, z0 - v * (length - 0.10 - 0.05 * u))
        o = grid("tails", 30, 16, f, [m])
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        o["bone"] = "cloth:root"
        out.append(o)
    return out


def tailcoat(col, breeches, hang=True):
    """A plain broadcloth coat of the 1810s: standing collar with a deep fall, white neckcloth, two rows of buttons, turned-back cuffs, long tails."""
    def f(rig, objs):
        import clips
        cloth = clips.wool("broadcloth", col)
        coat = next(o for k, o in objs.items() if "suit" in k)
        coat.data.materials[0] = cloth
        if len(coat.data.materials) > 1:
            coat.data.materials[1] = clips.wool("kersey", breeches, 0.7)
        bpy.context.view_layer.update()
        out = neck(rig, col)[:2]
        a = bone_world(rig, "neck01", False)
        ax = (bone_world(rig, "head", False) - a).normalized()

        def fall(u, v):  # stands up the neck, folds over and lies back down on the shoulders
            q = (u - 0.5) * 4.7
            up = -0.045 + 0.072 * min(1, v / 0.5) if v < 0.5 else 0.027 - 0.066 * (v - 0.5) / 0.5
            r = 0.080 + 0.006 * v / 0.5 if v < 0.5 else 0.088 + 0.042 * ((v - 0.5) / 0.5) ** 1.1
            return tuple(a + ax * up + V((math.sin(q) * r * 1.05, math.cos(q) * r + 0.010, 0)))
        c = grid("collar", 48, 12, fall, [plain("velvet", (0.010, 0.009, 0.010), 0.75, sheen=0.05)])
        c.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        c["bone"] = "neck01"
        out += [c] + buttons(rig, objs, xs=(0.075,), z0=0.99, z1=1.20, n=5, r=0.012)
        for s in "LR":
            w0, w1 = bone_world(rig, "lowerarm02." + s, True), bone_world(rig, "lowerarm02." + s, False)
            x = (w1 - w0).normalized()
            q = x.to_track_quat("Z", "Y").to_matrix()
            k = grid("cuff", 40, 4, lambda u, v: tuple(w0 + x * (0.010 + 0.080 * v) + q @ V((math.cos(u * TAU), math.sin(u * TAU), 0)) * (0.046 + 0.006 * v)), [cloth])
            fr = grid("cufflinen", 40, 2, lambda u, v: tuple(w0 + x * (-0.012 + 0.026 * v) + q @ V((math.cos(u * TAU), math.sin(u * TAU), 0)) * 0.041), [plain("neckcloth", (0.62, 0.60, 0.55), 0.9, sheen=0.2)])
            k["bone"] = fr["bone"] = "lowerarm02." + s
            out += [k, fr]
        if hang:
            T = tails(rig, objs, col)
            for o in T:
                o.data.materials[0] = cloth
            out += T
        return out
    return f


def buttons(rig, objs, col=(0.75, 0.50, 0.16), xs=(0.055,), z0=0.98, z1=1.22, n=5, r=0.011):
    m, out = plain("buttonm", col, 0.3, metal=0.9), []
    for x in xs:
        for s in (-1, 1):
            for p in on_chest(rig, objs, [(s * x * (1 + 0.5 * i / n), z0 + (z1 - z0) * i / (n - 1)) for i in range(n)]):
                b = cyl("button", p, r, 0.006, m, rot=(PI / 2, 0, 0), verts=14)
                b["bone"] = "cloth:spine02"
                out.append(b)
    return out


def belts(rig, objs):
    """White crossbelts and a brass plate over a red coat."""
    m, out = plain("pipeclay", (0.68, 0.67, 0.62), 0.7), []
    for s in (-1, 1):
        A = [(s * (0.115 - 0.21 * i / 20), 1.315 - 0.36 * i / 20) for i in range(21)]
        for back in (False, True):
            L, R = on_chest(rig, objs, [(x - 0.021, z - 0.012 * s) for x, z in A], back), on_chest(rig, objs, [(x + 0.021, z + 0.012 * s) for x, z in A], back)
            g = grid("belt", 1, 20, lambda u, v: tuple(L[round(v * 20)].lerp(R[round(v * 20)], u)), [m])
            g.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            g["bone"] = "cloth:spine02"
            out.append(g)
    p = on_chest(rig, objs, [(0.0, 1.13)])[0]
    b = cyl("plate", p + V((0, -0.004, 0)), 0.024, 0.006, plain("buttonm", (0.75, 0.50, 0.16), 0.3, metal=0.9), rot=(PI / 2, 0, 0))
    b["bone"] = "cloth:spine02"
    return out + [b]


def bake(name, spec, act, dur, seed=1, loop=False):
    before = set(bpy.data.objects)
    F = Fig(spec, seed)
    F.apply(act(0.0), 0.0)
    o = join(F.body + F.extra + F.loose, "A_" + name, keep=True)
    n = round(dur * RATE) + (9 if loop else 1)
    S, tr = [], {"L": [], "R": [], "eye": []}
    for x in F.loose:
        bpy.data.objects.remove(x)
    F.loose = []
    for i in range(n):
        F.apply(act(i / RATE), i / RATE)
        S.append(F.coords(i / RATE))
        for s in "LR":
            m = F.rig.matrix_world @ F.pb["wrist." + s].matrix
            k = F.rig.matrix_world @ F.pb["finger3-1." + s].head
            tr[s].append([list(r) for r in m] + [list(k)])
    S = np.stack(S)
    if loop:  # the breathing is not periodic: the last 0.6 s runs into the start
        n -= 9
        w = np.linspace(0, 1, 10)[:9, None, None].astype(np.float32)
        S[:9] = S[n:] * (1 - w) + S[:9] * w
        S = S[:n]
        tr = {k: v[:n] for k, v in tr.items()}
    assert S.shape[1] == len(o.data.vertices), (S.shape, len(o.data.vertices))
    DIR.mkdir(exist_ok=True)
    np.save(DIR / f"{name}.npy", S)
    (DIR / f"{name}.json").write_text(json.dumps(dict(rate=RATE, loop=loop, tracks=tr)))
    for m in o.data.materials:
        m.use_fake_user = True
    if any(i.packed_file is None and i.source == "FILE" for i in bpy.data.images):
        bpy.ops.file.pack_all()
    bpy.data.libraries.write(str(DIR / f"{name}.blend"), {o}, fake_user=True)
    for x in set(bpy.data.objects) - before - {o}:
        bpy.data.objects.remove(x)
    step = np.abs(np.diff(S, axis=0)).max()
    print("BAKED", name, S.shape, "largest step between samples %.3f m" % step, flush=True)
    return o, S


# ---------------------------------------------------------------- playing
_S = {}


def sample(S, f, loop):
    """Smooth (Catmull-Rom) positions at fractional sample f."""
    n = len(S)
    if loop:
        f %= n
        i, ix = int(f), lambda k: k % n
    else:
        f = max(0.0, min(n - 1.0001, f))
        i, ix = int(f), lambda k: max(0, min(n - 1, k))
    u = f - i
    a, b, c, d = (S[ix(i + k)] for k in (-1, 0, 1, 2))
    return b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def load(name):
    if name not in _S:
        with bpy.data.libraries.load(str(DIR / f"{name}.blend")) as (src, dst):
            dst.objects = ["A_" + name]
        j = json.loads((DIR / f"{name}.json").read_text())
        _S[name] = (dst.objects[0], np.load(DIR / f"{name}.npy", mmap_mode="r"), j)
    return _S[name]


TOY = bool(os.environ.get("TOY"))  # puppets of toy.py in place of lifelike people


def beat(t):
    """Time as the figures keep it: what they hold must change when they do."""
    if TOY:
        import toy
        return toy.step(t)
    return t


def clock(name, offset=0.0, speed=1.0, vary=None, mix=False):
    """One mesh playing the act from `offset` seconds: share it among several copies in a crowd."""
    o, S, j = load(name)
    if TOY:
        import toy
        me, pose = toy.make(name, o, S, j["tracks"], j["rate"], j["loop"], vary, mix)

        def g(t):
            x = toy.step(t) * speed + offset
            me.vertices.foreach_set("co", np.ascontiguousarray(pose(sample(S, x * j["rate"], j["loop"]), x), np.float32).ravel())
            me.update()
        ANIM.append(g)
        return me
    me = o.data.copy()

    def f(t):
        me.vertices.foreach_set("co", np.ascontiguousarray(sample(S, (t * speed + offset) * j["rate"], j["loop"]), np.float32).ravel())
        me.update()
    ANIM.append(f)
    return me


def play(name, loc=(0, 0, 0), yaw=0.0, offset=0.0, speed=1.0, s=1.0, parent=None, vary=None, mix=False):
    o = link(bpy.data.objects.new("act_" + name, clock(name, offset, speed, vary, mix)))
    o.location, o.rotation_euler, o.scale = loc, (0, 0, yaw), (s, s, s)
    if parent:
        o.parent = parent
    return o


def held(o, name, side, offset=0.0, M=Matrix(), parent=None):
    """Keep prop `o` in the hand of a played figure (parent = the object returned by `play`)."""
    j = load(name)[2]
    T = j["tracks"][side]
    o.parent = parent

    def f(t):
        t = beat(t)
        x = max(0.0, min(len(T) - 1.0001, (t + offset) * j["rate"])) if not j["loop"] else ((t + offset) * j["rate"]) % len(T)
        i = int(x)
        A, B = (Matrix(T[k % len(T)][:4]) for k in (i, i + 1))
        o.matrix_basis = A.lerp(B, x - i) @ M
    ANIM.append(f)


def carry(o, name, side, offset, fig, d=(0, 0, 0), face=(0, -0.05, 1.52)):
    """Prop `o` (its face along +z) at the knuckles of a played figure, moved by `d` in the figure's space and turned to its eyes."""
    T = load(name)[2]["tracks"][side]
    o.parent = fig

    def f(t):
        t = beat(t)
        x = max(0.0, min(len(T) - 1.0001, (t + offset) * RATE))
        i = int(x)
        p = V(T[i][4]).lerp(V(T[i + 1][4]), x - i) + V(d)
        o.location = p
        o.rotation_euler = (V(face) - p).to_track_quat("Z", "Y").to_euler()
    ANIM.append(f)


def crowd(roles, k=3, seed=1, hug=None, cam=(0, 0)):
    """Give every cast figure already standing in the scene something to do. `roles`: cast name -> acts, dealt so that
    neighbours differ; k phases of each. `hug`: a spot (x, y, z, yaw) cleared for two friends."""
    import random
    R, obs = random.Random(seed), {}
    for o in scene.objects:
        if o.type == "MESH" and o.name.startswith("P_") and o.name[2:].split(".")[0] in roles and not o.hide_render:
            obs.setdefault(o.name[2:].split(".")[0], []).append(o)
    if hug:
        x, y, z, yaw = hug
        for L in obs.values():
            for o in [o for o in L if math.hypot(o.location.x - x, o.location.y - y) < 0.72]:
                L.remove(o)
                bpy.data.objects.remove(o)
        for n in ("n_hugL", "n_hugR"):
            play(n, (x, y, z), yaw)
    n = 0
    for who, L in obs.items():
        L.sort(key=lambda o: math.hypot(o.location.x - cam[0], o.location.y - cam[1]))
        M = []
        for j in range(k):
            for a in roles[who]:
                loop, dur = load(a)[2]["loop"], len(load(a)[1]) / RATE
                M.append(clock(a, dur * j / k + R.random() * 0.4 if loop else 0.65 * j + R.random() * 0.3, R.uniform(0.92, 1.06)))
        for i, o in enumerate(L):
            o.data = M[i % len(M)] if i < 3 * len(M) else R.choice(M)
            n += 1
    print("CROWD", n, {k_: len(v) for k_, v in obs.items()}, flush=True)


def sheet(items, out, n=8, dur=None, yaw=0.7, size=(200, 360), look=(0, 0, 0.9), width=2.3):
    """A quick Workbench contact sheet: n moments of the acts, played together in their own frame."""
    r = scene.render
    r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "BLENDER_WORKBENCH", *size, 100
    scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "OBJECT"
    scene.display.shading.show_cavity = True
    c = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
    c.data.type, c.data.ortho_scale = "ORTHO", width
    L = V(look)
    c.location = L + V((math.sin(yaw) * 6, -math.cos(yaw) * 6, 1.6))
    c.rotation_euler = (L - c.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = c
    for i in range(n):
        for f in ANIM:
            f(dur * i / (n - 1))
        r.filepath = f"{out}_{i:02d}.png"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    import os
    import acts
    names = os.environ["ACTS"].split()
    todo = [k for k in acts.ACTS if any(k == n or (n.endswith("*") and k.startswith(n[:-1])) for n in names)]
    if os.environ.get("BAKE", "1") == "1":
        for k in todo:
            spec, fn, dur, *rest = acts.ACTS[k]
            kw = rest[0] if rest else {}
            if "wet" not in globals():
                wet = people.wet_cloth
            people.wet_cloth = wet
            sys.modules["acting"].bake(k, spec, fn, dur, **kw) if "acting" in sys.modules else bake(k, spec, fn, dur, **kw)
    if os.environ.get("SHEET"):
        for o in list(scene.objects):
            bpy.data.objects.remove(o)
        for k in todo:
            play(k)
        W = [float(x) for x in os.environ.get("VIEW", "0.7 2.3 0 0 0.9").split()]
        sheet(None, os.environ["SHEET"], int(os.environ.get("N", 8)), max(acts.ACTS[k][2] for k in todo), W[0], look=W[2:5], width=W[1])
