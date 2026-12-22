"""Period people for the New Year ball scenes: MakeHuman bodies and garments (CC0) recoloured in two parts, with
gowns, coat tails and hats modelled here. Generic faces, no portraits. `cast()` bakes them once into one .blend."""
import math
import random

import bmesh
import bpy
from kit import (ASSETS, FWD, POSES, TAU, ball, bone_world, box, cyl, eyes_at, face_frame, grid, inst, join, lines,
                 lumpy, mesh, person, plain, ring, scene, turn)
from mathutils import Matrix, Vector

BRIT = [(1.0, 0.93, 0.88), (0.98, 0.88, 0.8), (0.9, 0.78, 0.68), (1.0, 0.9, 0.84)]
FAIR = {"asian": 0.0, "caucasian": 1.0, "african": 0.0}
SKINS = {("m", "young"): "young_caucasian_male", ("m", "middle"): "middleage_caucasian_male", ("m", "old"): "old_caucasian_male",
         ("f", "young"): "young_caucasian_female", ("f", "middle"): "middleage_caucasian_female", ("f", "old"): "old_caucasian_female"}
POSES.update({
    "look_out": {"upperarm01.L": (0.3, -0.15, -1), "lowerarm01.L": (-0.45, -0.35, -0.55), "upperarm01.R": (0.28, -0.12, -1), "lowerarm01.R": (-0.45, -0.35, -0.6), "upperleg01.L": (0.08, 0.05, -1), "upperleg01.R": (0.06, -0.04, -1)},
    "hold_rail": {"upperarm01.L": (0.2, 0.4, -1), "lowerarm01.L": (0.0, 1, -0.2), "upperarm01.R": (0.14, 0.02, -1), "lowerarm01.R": (0.07, 0.2, -1), "upperleg01.L": (0.06, 0.03, -1), "upperleg01.R": (0.05, -0.02, -1)},
    "slump": {"upperarm01.L": (0.12, 0.3, -1), "lowerarm01.L": (-0.1, 0.5, -1), "upperarm01.R": (0.14, 0.25, -1), "lowerarm01.R": (-0.12, 0.6, -0.9), "upperleg01.L": (0.1, 0.12, -1), "lowerleg01.L": (0, -0.1, -1), "upperleg01.R": (0.07, -0.08, -1), "lean": 0.3, "nod": 0.45},
    "sit_sand": {"upperarm01.L": (0.2, 0.55, -0.8), "lowerarm01.L": (-0.4, 0.8, 0.1), "upperarm01.R": (0.2, 0.55, -0.8), "lowerarm01.R": (-0.4, 0.8, 0.1), "upperleg01.L": (0.16, 1, 0.55), "lowerleg01.L": (0, 0.35, -1), "upperleg01.R": (0.14, 1, 0.5), "lowerleg01.R": (0, 0.45, -1), "lean": 0.35, "nod": 0.6},
})


def two_tone(obj, top, bottom, waist, rough=0.85):
    """Flat cloth colours above and below `waist` (rest height in metres): a coat over pale trousers."""
    def cloth(col):
        m = plain("cloth", tuple(round(c, 3) for c in col), rough, sheen=0.2)
        return m
    a, b = cloth(top), cloth(bottom)
    me = obj.data
    bm = bmesh.new()  # cut the mesh at the waist first, so the hem is a clean line
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, waist), plane_no=(0, 0, 1))
    bm.to_mesh(me)
    bm.free()
    normal = None
    me.materials.clear()
    me.materials.append(a)
    me.materials.append(b)
    zs = [v.co.z for v in me.vertices]
    for f in me.polygons:
        z = sum(zs[i] for i in f.vertices) / len(f.vertices)
        f.material_index = 0 if z > waist else 1
    return normal


def gown(rig, col, top, r_hem=0.42, hem=0.03, r_top=0.17, seed=1, drop=0.0):
    """A skirt from height fraction `top` of the figure to the ground, with folds."""
    R = random.Random(seed)
    head = bone_world(rig, "head", tail=False)
    base = rig.location
    h = (head.z - base.z)
    zt = base.z + h * top
    c0 = bone_world(rig, "spine05", tail=False)
    ph, n = R.uniform(0, 6), 13
    r_top = min(r_top, 0.105 * h / 1.45)  # the top edge sits just inside the bodice

    def f(u, v):
        a = u * TAU
        r = r_top + (r_hem - r_top) * (v ** 0.52)
        r *= 1 + 0.06 * v * math.sin(a * n + ph) + 0.05 * v * math.sin(a * 5 + ph * 2)
        z = zt + (base.z + hem - zt) * v
        return (c0.x * (1 - v) + base.x * v + math.cos(a) * r, c0.y * (1 - v) + base.y * v + math.sin(a) * r * 0.92, z)
    return grid("gown", 90, 14, f, [plain("gown", col, 0.85, sheen=0.3)])


def on_head(rig, objs, build):
    """Build a hat in head space: origin at the crown centre line, +y forward, z up; then tilt it with the head."""
    e, f, up = face_frame(rig, objs)
    pb = rig.pose.bones["head"]
    crown = rig.matrix_world @ pb.tail
    parts = build()
    x = f.cross(up)
    M = Matrix((x, f, up)).transposed().to_4x4()
    c = e - f * 0.095
    M.translation = Vector((c.x, c.y, e.z + 0.055))
    out = []
    for o in parts:
        o.matrix_world = M @ o.matrix_world
        out.append(o)
    bpy.context.view_layer.update()
    return out


def hat(kind, col=(0.02, 0.02, 0.022)):
    felt = plain("beaver", col, 0.85) if kind == "cocked" else plain("felt", col, 0.75, sheen=0.3)
    gold = plain("lace", (0.75, 0.48, 0.12), 0.35, metal=0.7)

    def lathe(prof, mat, sx=1.0, sy=1.15, curl=0.0):
        n = len(prof) - 1

        def f(u, v):
            k = min(n - 1, int(v * n))
            t = v * n - k
            r = prof[k][0] * (1 - t) + prof[k + 1][0] * t
            z = prof[k][1] * (1 - t) + prof[k + 1][1] * t
            a = u * TAU
            return (math.cos(a) * r * sx, math.sin(a) * r * sy, z + (curl * abs(math.cos(a)) ** 2 if r > 0.115 else 0))
        return grid("hat", 40, n, f, [mat])

    def b():
        if kind == "round":  # sailor's tarred or straw round hat
            return [lathe([(0.17, 0.0), (0.168, 0.012), (0.1, 0.014), (0.098, 0.10), (0.092, 0.112), (0.0, 0.115)], felt)]
        if kind == "topper":
            return [lathe([(0.165, 0.0), (0.163, 0.01), (0.099, 0.012), (0.095, 0.10), (0.106, 0.17), (0.1, 0.175), (0.0, 0.175)], felt, curl=0.022)]
        if kind == "bowler":
            return [lathe([(0.15, 0.0), (0.149, 0.012), (0.1, 0.012), (0.101, 0.05), (0.093, 0.095), (0.065, 0.122), (0.03, 0.131), (0.0, 0.132)], felt, curl=0.022)]
        if kind == "cap":
            return [lathe([(0.105, 0.0), (0.125, 0.045), (0.12, 0.06), (0.05, 0.07), (0.0, 0.068)], felt), mesh("peak", [(-0.07, 0.10, 0.012), (0.07, 0.10, 0.012), (0.045, 0.165, -0.004), (-0.045, 0.165, -0.004)], [(0, 1, 2, 3)], felt)]
        if kind == "bonnet":
            return [lathe([(0.102, -0.05), (0.112, 0.02), (0.1, 0.075), (0.06, 0.11), (0.0, 0.118)], felt, sy=1.1),
                    grid("brim", 20, 5, lambda u, v: (math.cos((u * 1.1 - 0.05) * math.pi) * (0.112 + 0.05 * v), 0.06 + v * 0.11, 0.0 + math.sin((u * 1.1 - 0.05) * math.pi) * (0.10 + 0.045 * v) - 0.01), [felt])]
        if kind == "wide":  # women's hat, 1907
            return [lathe([(0.24, 0.02), (0.238, 0.03), (0.11, 0.02), (0.112, 0.09), (0.08, 0.12), (0.0, 0.122)], felt, sy=1.05, curl=0.03), ball("plume", (0.09, 0.02, 0.09), 0.07, plain("plume", tuple(min(1, c * 2 + 0.05) for c in col), 0.9), scale=(0.8, 1.4, 0.7), seg=12)]
        if kind == "shako":
            return [lathe([(0.108, -0.01), (0.106, 0.15), (0.112, 0.16), (0.0, 0.16)], felt), cyl("plate", (0, 0.122, 0.075), 0.035, 0.01, gold, rot=(math.pi / 2, 0, 0)), mesh("peak", [(-0.08, 0.10, 0.0), (0.08, 0.10, 0.0), (0.05, 0.175, -0.025), (-0.05, 0.175, -0.025)], [(0, 1, 2, 3)], felt)]
        if kind == "cocked":  # a captain's cocked hat worn fore and aft: two tall flaps pressed together, peaks front and back
            def fan(sx):
                def f(u, v):
                    y = (u - 0.5) * 2
                    top = 0.175 * (1 - abs(y) ** 1.9) + 0.012
                    z = -0.012 + v * top + 0.035 * abs(y) ** 2 * (1 - v)
                    x = sx * (0.098 * (1 - y * y) ** 0.5 * (1 - v ** 1.5) + 0.012 + 0.016 * v * (1 - v))
                    return (x, y * 0.225, z - 0.034)
                return f
            s = []
            for sx in (1, -1):
                s.append(grid("flap", 40, 12, fan(sx), [felt]))
                s.append(lines("hatlace", [[fan(sx)(i / 40, 1.0) for i in range(41)]], 0.0035, gold))
            s.append(lines("loop", [[(0.098, 0.05, 0.02), (0.075, 0.045, 0.07), (0.040, 0.04, 0.120)]], 0.0035, gold))
            s.append(cyl("cockade", (0.048, 0.04, 0.110), 0.028, 0.008, plain("cockade", (0.008, 0.008, 0.008), 0.5), rot=(0, math.pi / 2, 0)))
            s.append(ball("button", (0.100, 0.05, 0.02), 0.010, gold, seg=12))
            return s
        raise KeyError(kind)
    return b


def brit(loc=(0, 0, 0), yaw=0.0, *, sex="m", age="middle", coat=(0.03, 0.04, 0.08), legs=None, waist=0.95, hatk=None, hatc=(0.02, 0.02, 0.022), skirt=None, skirt_top=0.62, garment=None, seed=1, hair=None, hairc=(0.10, 0.055, 0.025), **kw):
    r = random.Random(seed)
    g = garment or ("male_elegantsuit01" if sex == "m" else "female_elegantsuit01")
    hair = hair if hair is not None else ("short02" if sex == "m" else "braid01")
    rig, bm, objs = person(loc, yaw, sex=sex, age=age, clothes=(g,), shoes=kw.pop("shoes", "shoes02"), hair=hair, race=FAIR, skin=SKINS[(sex, age)],
                           tone=kw.pop("tone", r.choice(BRIT)), tint={hair: hairc} if hair else None, seed=seed, **kw)
    if g in objs:
        two_tone(objs[g], coat, legs or coat, waist)
    parts = [bm, *objs.values()]
    if skirt:
        parts.append(gown(rig, skirt, skirt_top, seed=seed, r_hem=0.24 if kw.get("child") else 0.31))
    if hatk:
        parts += on_head(rig, objs, hat(hatk, hatc))
    return rig, parts, objs


NAVY, RED, CREAM, TAN = (0.012, 0.018, 0.05), (0.36, 0.02, 0.018), (0.58, 0.54, 0.45), (0.28, 0.2, 0.12)
CAST = {
    # 1815: seamen, soldiers of the garrison, passengers
    "sea1": dict(coat=NAVY, legs=CREAM, hatk="round", pose_name="hold_rail", garment="male_casualsuit01"),
    "sea2": dict(coat=(0.4, 0.38, 0.33), legs=(0.09, 0.11, 0.16), hatk="round", hatc=(0.3, 0.22, 0.1), pose_name="stand", age="young", garment="male_casualsuit01"),
    "sea3": dict(coat=(0.22, 0.05, 0.04), legs=CREAM, pose_name="talk", age="young", garment="male_casualsuit01"),
    "sol1": dict(coat=RED, legs=(0.45, 0.44, 0.42), hatk="shako", pose_name="stand"),
    "sol2": dict(coat=RED, legs=(0.45, 0.44, 0.42), pose_name="slump", age="young"),
    "gent": dict(coat=(0.05, 0.04, 0.03), legs=TAN, hatk="topper", pose_name="talk2", age="middle"),
    "lady1": dict(sex="f", coat=(0.55, 0.5, 0.42), skirt=(0.58, 0.54, 0.46), skirt_top=0.80, hatk="bonnet", hatc=(0.42, 0.3, 0.14), pose_name="stand"),
    "lady2": dict(sex="f", age="young", coat=(0.12, 0.17, 0.26), skirt=(0.12, 0.17, 0.26), skirt_top=0.80, hatk="bonnet", hatc=(0.35, 0.26, 0.14), pose_name="hug"),
    "boy": dict(coat=(0.10, 0.12, 0.2), legs=CREAM, child=True, age="young", pose_name="hold_rail", waist=0.6),
    "girl": dict(sex="f", coat=(0.5, 0.45, 0.4), skirt=(0.5, 0.45, 0.4), child=True, age="young", pose_name="stand", skirt_top=0.75),
    # survivors
    "sur1": dict(coat=(0.33, 0.30, 0.25), legs=(0.10, 0.11, 0.14), pose_name="slump", garment="male_casualsuit01", shoes=None),
    "sur2": dict(coat=(0.08, 0.09, 0.13), legs=(0.36, 0.32, 0.26), pose_name="stand", garment="male_casualsuit01", shoes=None, tilt=0.35),
    "sur3": dict(coat=(0.30, 0.27, 0.22), legs=(0.08, 0.08, 0.1), pose_name="stand", age="young", garment="male_casualsuit01", shoes=None),
    "sur4": dict(coat=(0.20, 0.06, 0.05), legs=(0.32, 0.29, 0.24), pose_name="sit_sand", garment="male_casualsuit01", shoes=None),
    # 1907 and today
    "m07a": dict(coat=(0.018, 0.018, 0.02), hatk="bowler", pose_name="cheer1"),
    "m07b": dict(coat=(0.05, 0.04, 0.032), hatk="bowler", hatc=(0.05, 0.03, 0.02), pose_name="stand", tilt=-0.5, age="old"),
    "m07c": dict(coat=(0.035, 0.037, 0.045), hatk="cap", hatc=(0.08, 0.07, 0.055), pose_name="cheer", age="young"),
    "m07d": dict(coat=(0.02, 0.02, 0.022), hatk="topper", pose_name="pockets", tilt=-0.5),
    "f07a": dict(sex="f", coat=(0.10, 0.025, 0.03), skirt=(0.10, 0.025, 0.03), hatk="wide", hatc=(0.04, 0.02, 0.02), pose_name="stand", tilt=-0.5),
    "f07b": dict(sex="f", age="young", coat=(0.03, 0.05, 0.08), skirt=(0.03, 0.05, 0.08), hatk="wide", hatc=(0.10, 0.09, 0.07), pose_name="cheer1"),
    "m07e": dict(coat=(0.06, 0.055, 0.05), hatk="bowler", hatc=(0.03, 0.028, 0.026), pose_name="stand", tilt=-0.5),
    "m07f": dict(coat=(0.028, 0.022, 0.018), hatk="bowler", pose_name="talk", tilt=-0.5, age="young"),
    "f07c": dict(sex="f", coat=(0.07, 0.055, 0.04), skirt=(0.07, 0.055, 0.04), hatk="wide", hatc=(0.025, 0.02, 0.02), pose_name="hug", tilt=-0.5),
    "now1": dict(coat=(0.04, 0.10, 0.2), legs=(0.02, 0.025, 0.04), pose_name="cheer", hatk="cap", hatc=(0.3, 0.05, 0.04), garment="male_casualsuit01", age="young"),
    "now2": dict(coat=(0.28, 0.06, 0.04), legs=(0.02, 0.025, 0.04), pose_name="cheer1", garment="male_casualsuit01"),
    "now3": dict(sex="f", coat=(0.25, 0.2, 0.05), legs=(0.03, 0.03, 0.04), pose_name="cheer", garment="female_casualsuit01", age="young"),
    "now4": dict(coat=(0.05, 0.05, 0.055), legs=(0.03, 0.035, 0.06), pose_name="phone", garment="male_casualsuit01"),
}
LIB = ASSETS / "nyb_people.blend"


def bake():
    keep = set()
    for i, (k, spec) in enumerate(CAST.items()):
        spec = dict(spec)
        rig, parts, _ = brit(seed=11 + i, **spec)
        o = join(parts, "P_" + k)
        # the same figure a moment later: head turned, arms shifted; blended by the "idle" shape key
        pn = spec.get("pose_name", "stand")
        up = "cheer" in pn
        POSES["_later"] = {b: ((v[0] + (0.16 if up else 0.03) * (1 if ".L" in b else -0.7), v[1] + (0.22 if up else 0.07), v[2] - (0.22 if up else 0.0)) if isinstance(v, tuple) and "arm" in b else v) for b, v in POSES[pn].items()}
        rig2, parts2, _ = brit(seed=11 + i, **{**spec, "pose_name": "_later", "look": spec.get("look", 0) + (0.12 if up else 0.30) * (1 if i % 2 else -1), "tilt": spec.get("tilt", 0) + 0.06})
        o2 = join(parts2, "L_" + k)
        if len(o2.data.vertices) == len(o.data.vertices):
            o.shape_key_add(name="Basis")
            kb = o.shape_key_add(name="idle")
            kb.data.foreach_set("co", [c for v in o2.data.vertices for c in v.co])
        else:
            print("NO IDLE", k, len(o.data.vertices), len(o2.data.vertices))
        for x in list(bpy.data.objects):
            if x not in keep and x is not o:
                bpy.data.objects.remove(x)
        keep.add(o)
        for m in o.data.materials:
            m.use_fake_user = True
        print("BAKED", k, len(o.data.polygons), [round(c, 2) for c in o.dimensions])
    bpy.ops.file.pack_all()
    bpy.data.libraries.write(str(LIB), keep, fake_user=True)


def cast(*names):
    """The baked figures as {name: object}, unlinked: place copies with kit.inst."""
    with bpy.data.libraries.load(str(LIB)) as (src, dst):
        dst.objects = ["P_" + n for n in names]
    return {o.name.split(".")[0][2:]: o for o in dst.objects}
