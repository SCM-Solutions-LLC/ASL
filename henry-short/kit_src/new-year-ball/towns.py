"""The crowds at the three drops: who they are, what they wear and what they do. Dress is illustrative, no real people,
no brand or slogan. Idaho: a freezing night. Mobile: a mild Gulf Coast night. St George's: a mild island night."""
import math
from math import cos, sin, tau as TAU
from random import Random

from acting import K, V, on_chest
from kit import ball, bone_world, box, grid, join, lines, plain

# ---------------------------------------------------------------- what they do: hands go from place to place, weight wanders
HAND = {"rest": (0.25, -0.05, 0.80), "up": (0.31, -0.12, 1.92), "wide": (0.52, -0.08, 1.80), "mouth": (0.055, -0.19, 1.46), "chest": (0.045, -0.28, 1.17), "point": (0.20, -0.50, 1.74), "crown": (0.13, -0.01, 1.70),
        "phone": (0.055, -0.40, 1.62), "hip": (0.27, 0.02, 1.00), "elbow": (-0.13, -0.20, 1.12), "self": (0.37, -0.48, 1.70), "friend": (-0.32, -0.36, 1.30), "low": (0.14, -0.30, 1.02), "blow": (0.035, -0.20, 1.40)}


def keyed(t, ks, conv, d=0.55):
    """Holds each thing until the next is due, then moves there in d seconds."""
    out, last = [], conv(ks[0][1])
    for a, p in ks:
        a, q = max(a, 0.0), conv(p)
        out += [(a, last), (a + d, q)]
        last = q
    return K(t, *sorted(out, key=lambda x: x[0]))


def fan(R="rest", L="rest", look=((0, 0.0),), nod=((0, -0.35),), face=((0, "smile"),), seed=1, q=1.0, zest=1.0, turn=0.0):
    """One onlooker. R, L: a place in HAND or a list of (time, place); q: size against a grown man; zest: how lively."""
    r = Random(seed)
    a, b, c, e = (r.uniform(0, TAU) for _ in range(4))
    f1, f2 = r.uniform(0.75, 1.15), r.uniform(1.5, 2.1)
    beat = r.uniform(4.6, 6.2)
    seq = lambda x: [(0.0, x)] if isinstance(x, str) else list(x)
    H = {"R": seq(R), "L": seq(L)}

    def act(t):
        w = 0.65 * sin(f1 * t + a) + 0.35 * sin(f2 * t + b)  # weight, from one foot to the other
        joy = zest * (0.35 + 0.65 * max(0.0, sin(0.95 * t + c)) ** 2)  # comes in bursts
        hop = joy * abs(sin(beat * t / 2 + e)) ** 1.5
        p = dict(pos=(0.040 * q * w, 0.012 * sin(f2 * t + c)), side=-0.075 * w, twist=turn * 0.5 + 0.07 * sin(f1 * t + e), lean=0.03 + 0.03 * sin(f2 * 0.8 * t + a), drop=0.014 + 0.035 * q * (1 - hop) * joy, knees=0.04,
                 look=keyed(t, look, float, 0.45), nod=keyed(t, nod, float, 0.5) + 0.05 * hop, roll=0.07 * sin(f1 * 1.3 * t + c), breath=1.4,
                 feet={"L": (0.115 * q, 0.03 * q, 0.0, 0.20, 0.30 * max(0.0, -w - 0.25) + 0.22 * hop), "R": (-0.115 * q, 0.07 * q, 0.0, -0.22, 0.30 * max(0.0, w - 0.25) + 0.22 * hop)})
        lp = keyed(t, look, float, 0.45)
        for s, sx in (("L", 1), ("R", -1)):
            P = lambda n: (sx * HAND[n][0] * q, HAND[n][1] * q, HAND[n][2] * q)
            x, y, z = keyed(t, H[s], P, r_[s])
            high = keyed(t, H[s], lambda n: 1.0 if n in ("up", "wide") else 0.0, r_[s])
            clap = keyed(t, H[s], lambda n: 1.0 if n == "chest" else 0.0, r_[s])
            rub = keyed(t, H[s], lambda n: 1.0 if n in ("elbow", "blow") else 0.0, r_[s])
            g = sin(beat * t + ph[s])
            x += sx * (high * 0.09 * g * zest + clap * 0.10 * abs(sin(beat * 1.55 * t))) + 0.03 * w * q
            z += high * 0.075 * abs(g) * zest + rub * 0.018 * sin(beat * 2.4 * t + ph[s]) + 0.010 * sin(1.7 * t + ph[s])
            y -= high * 0.04 * g
            p["arm." + s] = ("to", (x, y, z), (0.75, -0.25, -0.75) if z > 1.3 * q else (0.8, -0.5, -0.4))
            p["fist." + s] = keyed(t, H[s], lambda n: {"up": fist[s], "wide": 0.15, "phone": 0.75, "self": 0.8, "point": 0.35, "hip": 0.5, "blow": 0.6}.get(n, 0.2), 0.4)
            if clap > 0.5:
                p["wrist." + s] = (-0.1, 0.8, 0.6)
        ex = {}
        for n in {n for _, n in face}:
            v = keyed(t, face, lambda m, n=n: 1.0 if m == n else 0.0, 0.35)
            if v:
                ex[n] = v
        p["face"] = ex
        return p
    r_ = {"L": r.uniform(0.45, 0.75), "R": r.uniform(0.40, 0.70)}
    ph = {"L": r.uniform(0, TAU), "R": r.uniform(0, TAU)}
    fist = {"L": r.choice((0.1, 1.0)), "R": r.choice((0.1, 1.0))}
    return act


# ---------------------------------------------------------------- what they wear
def tag(o, bone):
    o["bone"] = bone
    return o


def puffer(rig, objs):
    """A thick quilted winter coat out of the fitted jacket: blown up, with stitched rolls."""
    o = next(o for k, o in objs.items() if "suit" in k)
    me = o.data
    me.update()
    wz = bone_world(rig, "upperleg01.L", False).z - 0.02
    at = me.attributes.new("roll", "FLOAT", "POINT")
    n = [v.normal.copy() for v in me.vertices]
    for i, v in enumerate(me.vertices):
        at.data[i].value = v.co.z + 0.06 * abs(v.co.x)
        k = min(1.0, max(0.0, (v.co.z - wz) / 0.06))
        v.co += n[i] * 0.026 * k
    m = me.materials[0]
    nt = m.node_tree
    b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    N = lambda k: nt.nodes.new("ShaderNode" + k)
    a, mt, ab, bp = N("Attribute"), N("Math"), N("Math"), N("Bump")
    sc = N("Math")
    a.attribute_name = "roll"
    sc.operation, mt.operation, ab.operation = "MULTIPLY", "SINE", "ABSOLUTE"
    sc.inputs[1].default_value = 48.0
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.38, 0.012
    nt.links.new(a.outputs["Fac"], sc.inputs[0])
    nt.links.new(sc.outputs[0], mt.inputs[0])
    nt.links.new(mt.outputs[0], ab.inputs[0])
    nt.links.new(ab.outputs[0], bp.inputs["Height"])
    old = b.inputs["Normal"].links
    if old:
        nt.links.new(old[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.62
    return []


def scarf(col, tail=True):
    def f(rig, objs):
        a, top = bone_world(rig, "neck01", False), bone_world(rig, "head", False)
        ax, m = (top - a).normalized(), plain("knitscarf", col, 0.95, sheen=0.4)
        o = [tag(grid("scarf", 48, 14, lambda u, v: tuple(a + ax * (-0.012 + 0.040 * sin(v * TAU) + 0.012 * sin(u * TAU * 2)) + V((sin(u * TAU) * (0.092 + 0.030 * cos(v * TAU)), -cos(u * TAU) * (0.092 + 0.030 * cos(v * TAU)) + 0.006, 0)) * (1 + 0.025 * sin(u * 61 + v * 9))), [m]), "neck01")]
        if tail:
            P = on_chest(rig, objs, [(0.045 + 0.01 * i / 9, a.z - 0.105 - 0.030 * i) for i in range(10)])
            t = grid("scarftail", 6, 18, lambda u, v: tuple(P[min(8, int(v * 9))].lerp(P[min(9, int(v * 9) + 1)], v * 9 - min(8, int(v * 9))) + V(((u - 0.5) * 0.085, -0.030 - 0.010 * sin(u * 3.14), 0))), [m])
            t.modifiers.new("t", "SOLIDIFY").thickness = 0.012
            o.append(tag(t, "cloth:spine02"))
        return o
    return f


def fur(col=(0.42, 0.34, 0.25)):
    def f(rig, objs):
        a, R, S = bone_world(rig, "neck01", False), Random(4), []
        for _ in range(1500):
            u, v = R.uniform(0, TAU), R.uniform(0, TAU)
            c = V((sin(u) * 0.112, -cos(u) * 0.112 + 0.01, -0.01 + 0.03 * -cos(u)))
            n = V((sin(u) * cos(v), -cos(u) * cos(v), sin(v)))
            p = a + c + n * 0.030
            S.append([p, p + (n + V([R.gauss(0, 0.4) for _ in range(3)])) * 0.030])
        return [tag(lines("fur", S, 0.0022, plain("fur", col, 0.9, sheen=0.5)), "neck01")]
    return f


def rest_z(bm):
    """Heights of the body's vertices as this figure is shaped, before posing."""
    k = bm.shape_key_add(name="tmp", from_mix=True)
    z = [d.co.z for d in k.data]
    bm.shape_key_remove(k)
    return z


def body_part(objs_bm, mat, want):
    """Give the body faces chosen by want(names of the bones that hold them, height) another surface."""
    me = objs_bm.data
    me.materials.append(mat)
    i = len(me.materials) - 1
    names = {g.index: g.name for g in objs_bm.vertex_groups}
    top, Z = [], rest_z(objs_bm)
    for v in me.vertices:
        g = max(((x.weight, names.get(x.group, "")) for x in v.groups if names.get(x.group, "").split(".")[0].rstrip("0123456789-") in ("finger", "wrist", "lowerleg", "upperleg", "foot", "toe", "metacarpal")), default=(0, ""))
        top.append(g[1] if g[0] > 0.3 else "")
    for f in me.polygons:
        if all(want(top[k], Z[k]) for k in f.vertices):
            f.material_index = i


def body_of(rig):
    from bl_ext.blender_org.mpfb.services.objectservice import ObjectService
    return next(o for o in rig.children if o.type == "MESH" and ObjectService.object_is_basemesh(o))


def gloves(col):
    def f(rig, objs):
        body_part(body_of(rig), plain("glove", col, 0.9, sheen=0.3), lambda n, z: n.startswith(("finger", "wrist", "metacarpal")))
        return []
    return f


def bermudas(shorts, socks):
    """Bermuda shorts cut above the knee, bare knees and long socks, out of a suit with trousers."""
    def f(rig, objs):
        import bmesh
        o = next(o for k, o in objs.items() if "suit" in k)
        g, bm = o.name, body_of(rig)
        z = rig.data.bones["lowerleg01.L"].head_local.z
        hem = z + 0.045
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-5, plane_co=(0, 0, hem), plane_no=(0, 0, 1), clear_inner=True)
        b.to_mesh(o.data)
        b.free()
        low = [i for i, h in enumerate(rest_z(bm)) if h < hem + 0.02]
        for m in bm.modifiers:  # the trousers no longer hide the legs
            if m.type == "MASK" and "suit" in (m.vertex_group or m.name).lower():
                vg = bm.vertex_groups.get(m.vertex_group)
                if vg:
                    vg.remove(low)
        body_part(bm, plain("sock", socks, 0.95, sheen=0.3), lambda n, h: 0.03 < h < z - 0.065)
        return []
    return f


def beads(*cols):
    """Strings of round beads, Mardi Gras fashion."""
    def f(rig, objs):
        out, a = [], bone_world(rig, "neck01", False)
        for j, c in enumerate(cols):
            low, w, top = a.z - 0.25 - 0.055 * j, 0.080 + 0.006 * j, a.z - 0.035
            n = 26
            fr = [(w * sin(math.pi * (i / n - 0.5)), low + (top - low) * abs(2 * i / n - 1) ** 1.7) for i in range(n + 1)]
            P = on_chest(rig, objs, fr)
            e = P[-1]
            P += [V((e.x * cos(math.pi * i / 14), e.y + (a.y + 0.075 - e.y) * sin(math.pi * i / 14), e.z + 0.055 * sin(math.pi * i / 14))) for i in range(1, 14)]  # round the back of the neck
            m = plain("bead", c, 0.18, metal=0.55)
            B = [ball("bead", p + V((0, -0.006 if k <= n else 0.004, 0)), 0.0095, m, seg=8) for k, p in enumerate(P)]
            out.append(tag(join(B, "beads"), "cloth:spine02"))
        return out
    return f


def phone(side="R"):
    def f(rig, objs):
        w, k, m = (bone_world(rig, n + "." + side, False) for n in ("wrist", "finger3-1", "finger3-3"))
        d = (k - w).normalized()
        o = box("phone", k + d * 0.05, (0.076, 0.009, 0.155), plain("phonecase", (0.012, 0.012, 0.014), 0.3), bevel=0.004)
        s = box("screen", k + d * 0.05 + V((0, 0.0055, 0)), (0.068, 0.001, 0.146), plain("phoneglow", (0.3, 0.4, 0.6), 0.2, emit=2.2, ecol=(0.75, 0.85, 1.0)))
        return [tag(o, "wrist." + side), tag(s, "wrist." + side)]
    return f


def wear(*fs):
    return lambda rig, objs: sum((f(rig, objs) for f in fs), [])


MIX = lambda a, c, e: {"african": a, "caucasian": c, "asian": e}
WHITE, BLACK, BROWN, LATIN, ASIAN = MIX(0, 1, 0), MIX(1, 0, 0), MIX(0.55, 0.45, 0), MIX(0.1, 0.5, 0.4), MIX(0, 0.1, 0.9)
SK = lambda sex, age, k: f"{ {'young': 'young', 'middle': 'middleage', 'old': 'old'}[age] }_{k}_{'male' if sex == 'm' else 'female'}"


def one(sex, age, race, coat, legs, garment, hair="short02", hairc=(0.03, 0.02, 0.015), hat=None, hatc=(0.05, 0.05, 0.06), extra=(), w=None, h=None, child=False, tone=None, **k):
    kind = "african" if race["african"] >= 0.5 else "asian" if race["asian"] >= 0.6 else "caucasian"
    d = dict(sex=sex, age=age, race=race, skin=SK(sex, "young" if child else age, kind), tone=tone or {"african": (1.0, 0.95, 0.90) if race["african"] > 0.8 else (1.0, 0.88, 0.76), "asian": (1.0, 0.90, 0.80), "caucasian": (0.86, 0.68, 0.54) if race is LATIN else (1.0, 0.89, 0.82)}[kind],
             coat=coat, legs=legs, garment=garment, hair=hair, hairc=hairc, hatk=hat, hatc=hatc, face=True, bald=True, **k)
    if extra:
        d["finish"] = wear(*extra)
    if w is not None:
        d["weight"] = w
    if h is not None:
        d["height"] = h
    if garment == M5:  # the jacket reaches below the belt
        d["waist"] = 0.80 if sex == "m" else 0.75
    if child:
        d.update(child=True, waist=0.6)
    return d


M1, M2, M3, M4, M5, M6, OV, SUIT = "male_casualsuit01 male_casualsuit02 male_casualsuit03 male_casualsuit04 male_casualsuit05 male_casualsuit06 male_worksuit01 male_elegantsuit01".split()
F1, F2, F3, FS = "female_casualsuit01 female_casualsuit02 female_sportsuit01 female_elegantsuit01".split()
JEAN, DARK, KHAKI, WHT = (0.035, 0.055, 0.11), (0.018, 0.019, 0.024), (0.30, 0.23, 0.14), (0.62, 0.60, 0.56)
BLOND, AUBURN, GREY, INK, UMBER = (0.42, 0.27, 0.11), (0.20, 0.06, 0.02), (0.40, 0.39, 0.37), (0.010, 0.009, 0.008), (0.07, 0.035, 0.016)
PUR, GRN, GLD = (0.20, 0.02, 0.38), (0.01, 0.30, 0.06), (0.80, 0.50, 0.05)
warm = lambda sc, gl, *x: (puffer, scarf(sc), gloves(gl), *x)
D = 6.8
FOLK = {
    # ---- Boise, Idaho
    "i_cow": (one("m", "old", WHITE, (0.16, 0.085, 0.035), JEAN, M5, hairc=GREY, hat="cowboy", hatc=(0.11, 0.065, 0.03), extra=warm((0.40, 0.05, 0.03), (0.06, 0.035, 0.02)), w=0.75), fan([(0, "hip"), (2.4, "up"), (5.2, "rest")], "hip", face=((0, "smile"), (2.4, "shout"), (5.0, "smile")), seed=3, zest=0.5)),
    "i_red": (one("f", "young", WHITE, (0.45, 0.03, 0.03), DARK, M5, hair="long01", hairc=BLOND, hat="knit", hatc=(0.60, 0.58, 0.54), extra=warm((0.60, 0.56, 0.50), (0.55, 0.52, 0.48)), h=0.4), fan([(0, "blow"), (1.4, "up"), (4.6, "chest")], [(0, "blow"), (1.5, "wide"), (4.5, "chest")], face=((0, "awe"), (1.3, "shout"), (4.4, "laugh")), seed=5, zest=1.1)),
    "i_cold": (one("m", "young", LATIN, (0.03, 0.10, 0.07), DARK, M5, hairc=INK, hat="beanie", hatc=(0.75, 0.33, 0.02), extra=warm((0.05, 0.05, 0.06), (0.02, 0.02, 0.02))), fan([(0, "elbow"), (3.2, "point"), (5.4, "elbow")], "elbow", look=((0, 0.0), (1.2, 0.7), (2.8, 0.0)), face=((0, "smile"), (1.2, "laugh"), (3.2, "awe")), seed=8, zest=0.9)),
    "i_film": (one("f", "middle", WHITE, (0.055, 0.03, 0.12), JEAN, M5, hair="bob01", hairc=AUBURN, hat="beanie", hatc=(0.30, 0.04, 0.12), extra=(puffer, fur(), gloves((0.03, 0.03, 0.04)), phone("R")), w=0.62), fan("phone", [(0, "low"), (1.0, "phone"), (4.2, "mouth")], face=((0, "smile"), (3.0, "awe"), (4.4, "laugh")), nod=((0, -0.18),), seed=11, zest=0.25)),
    "i_plaid": (one("m", "middle", WHITE, (0.30, 0.045, 0.03), JEAN, M5, hairc=UMBER, hat="beanie", hatc=(0.05, 0.06, 0.08), extra=(puffer, gloves((0.25, 0.15, 0.05))), w=0.85, h=0.7), fan([(0, "up"), (2.8, "chest"), (4.4, "up")], [(0, "rest"), (2.7, "chest"), (4.6, "wide")], face=((0, "shout"), (2.6, "smile"), (4.3, "shout")), seed=14, zest=1.0)),
    "i_teal": (one("f", "old", WHITE, (0.03, 0.20, 0.22), DARK, M5, hair="bob02", hairc=(0.20, 0.19, 0.18), hat="knit", hatc=(0.03, 0.12, 0.25), extra=warm((0.62, 0.42, 0.05), (0.10, 0.03, 0.05)), h=0.3), fan([(0, "mouth"), (2.2, "chest")], [(0, "low"), (2.2, "chest")], face=((0, "awe"), (2.2, "laugh")), seed=17, zest=0.5)),
    "i_navy": (one("m", "young", ASIAN, (0.02, 0.035, 0.09), KHAKI, M5, hairc=INK, hat="beanie", hatc=(0.35, 0.36, 0.38), extra=warm((0.30, 0.32, 0.34), (0.05, 0.05, 0.05))), fan([(0, "crown"), (1.8, "up")], [(0, "crown"), (2.0, "up"), (4.8, "rest")], face=((0, "awe"), (1.8, "shout")), seed=20, zest=1.2)),
    "i_kid": (one("f", "young", WHITE, (0.55, 0.10, 0.25), DARK, M2, hair="braid01", hairc=BLOND, hat="knit", hatc=(0.10, 0.30, 0.45), extra=(scarf((0.55, 0.5, 0.1), False), gloves((0.5, 0.1, 0.2))), child=True), fan([(0, "wide"), (3.0, "point")], [(0, "wide"), (3.2, "rest"), (4.8, "wide")], nod=((0, -0.6),), face=((0, "shout"), (3.0, "awe"), (4.8, "laugh")), seed=23, q=0.63, zest=1.5)),
    "i_self": (one("f", "young", LATIN, (0.60, 0.42, 0.06), JEAN, M5, hair="long01", hairc=INK, hat="beanie", hatc=(0.55, 0.52, 0.47), extra=(puffer, scarf((0.25, 0.03, 0.05)), gloves((0.03, 0.03, 0.03)), phone("R"))), fan("self", [(0, "rest"), (1.4, "wide"), (4.0, "rest")], nod=((0, -0.05), (3.2, 0.05)), look=((0, -0.25), (2.6, 0.35), (4.0, -0.2)), face=((0, "laugh"),), seed=26, zest=0.6)),
    # ---- Mobile, Alabama
    "m_jack": (one("m", "middle", BLACK, (0.05, 0.075, 0.05), JEAN, M5, hair="short01", hairc=INK, extra=(beads(PUR, GLD),), w=0.7), fan([(0, "up"), (2.6, "chest"), (4.6, "up")], [(0, "hip"), (2.6, "chest"), (4.7, "wide")], face=((0, "shout"), (2.6, "laugh"), (4.5, "shout")), seed=31, zest=1.0)),
    "m_gold": (one("f", "young", BLACK, (0.55, 0.30, 0.03), WHT, F1, hair="afro01", hairc=INK, extra=(beads(PUR, GRN),)), fan([(0, "wide"), (3.4, "mouth"), (5.0, "up")], [(0, "wide"), (3.6, "rest"), (5.0, "wide")], face=((0, "shout"), (3.2, "laugh")), seed=34, zest=1.3)),
    "m_tee": (one("m", "young", WHITE, (0.18, 0.20, 0.23), KHAKI, M2, hairc=BLOND, hat="party", hatc=(0.18, 0.03, 0.35), extra=(beads(GRN),), w=0.45, h=0.7), fan([(0, "point"), (2.0, "rest"), (3.6, "up")], [(0, "rest"), (3.8, "up")], look=((0, 0.0), (1.8, -0.8), (3.4, 0.0)), face=((0, "awe"), (1.8, "laugh"), (3.6, "shout")), seed=37)),
    "m_stripe": (one("f", "middle", WHITE, (0.10, 0.22, 0.42), DARK, FS, hair="bob01", hairc=UMBER, hat="band", hatc=(0.65, 0.40, 0.05), extra=(beads(GLD, PUR, GRN),), w=0.68), fan([(0, "chest"), (3.0, "up")], [(0, "chest"), (3.2, "hip")], face=((0, "laugh"), (3.0, "shout"), (5.0, "smile")), seed=40, zest=0.8)),
    "m_old": (one("m", "old", WHITE, (0.38, 0.33, 0.24), (0.10, 0.075, 0.05), M3, hair="short01", hairc=GREY, hat="panama", hatc=(0.12, 0.09, 0.06), extra=(beads(GLD),), w=0.6), fan("hip", [(0, "rest"), (2.6, "point"), (5.0, "rest")], face=((0, "smile"), (2.4, "laugh")), seed=43, zest=0.35)),
    "m_film": (one("f", "young", LATIN, (0.42, 0.05, 0.10), JEAN, F1, hair="ponytail01", hairc=UMBER, hat="party", hatc=(0.03, 0.25, 0.10), extra=(phone("R"),)), fan("phone", [(0, "phone"), (3.0, "up"), (5.2, "low")], nod=((0, -0.18),), face=((0, "smile"), (3.0, "shout")), seed=46, zest=0.4)),
    "m_green": (one("m", "young", WHITE, (0.02, 0.22, 0.10), DARK, M4, hair="short04", hairc=UMBER, hat="party", hatc=(0.60, 0.38, 0.04), extra=(beads(PUR),), w=0.4, h=0.65), fan([(0, "crown"), (1.5, "wide")], [(0, "crown"), (1.6, "up"), (4.6, "chest")], face=((0, "awe"), (1.5, "shout"), (4.4, "laugh")), seed=49, zest=1.4)),
    "m_grand": (one("f", "old", BLACK, (0.24, 0.05, 0.26), DARK, FS, hair="bob02", hairc=(0.20, 0.19, 0.18), extra=(beads(GRN, GLD),), w=0.72, h=0.3), fan([(0, "mouth"), (2.4, "chest")], [(0, "hip"), (2.4, "chest")], face=((0, "awe"), (2.4, "laugh")), seed=52, zest=0.5)),
    "m_kid": (one("m", "young", BLACK, (0.55, 0.40, 0.04), JEAN, M4, hair="short01", hairc=INK, hat="party", hatc=(0.25, 0.03, 0.42), child=True), fan([(0, "up"), (3.2, "point")], [(0, "up"), (3.0, "wide")], nod=((0, -0.6),), face=((0, "shout"), (3.0, "awe"), (4.6, "laugh")), seed=55, q=0.63, zest=1.5)),
    "m_self": (one("m", "young", BROWN, (0.04, 0.12, 0.30), KHAKI, M3, hair="short01", hairc=INK, hat="party", hatc=(0.55, 0.05, 0.08), extra=(beads(PUR, GRN, GLD), phone("R"))), fan("self", [(0, "wide"), (2.4, "rest"), (4.0, "up")], nod=((0, -0.05),), look=((0, -0.25), (2.4, 0.4), (3.8, -0.2)), face=((0, "laugh"),), seed=58, zest=0.7)),
    # ---- St George's, Bermuda
    "b_navy": (one("m", "middle", BLACK, (0.012, 0.020, 0.065), (0.55, 0.12, 0.13), SUIT, hair="short01", hairc=INK, extra=(bermudas(0, (0.012, 0.020, 0.065)),), w=0.6), fan([(0, "chest"), (2.8, "point"), (4.8, "rest")], [(0, "chest"), (2.8, "hip")], face=((0, "smile"), (2.6, "laugh")), seed=61, zest=0.6)),
    "b_coral": (one("f", "young", BLACK, (0.80, 0.22, 0.13), WHT, F1, hair="braid01", hairc=INK), fan([(0, "wide"), (2.6, "up"), (5.0, "chest")], [(0, "up"), (3.0, "wide"), (5.0, "chest")], face=((0, "shout"), (4.6, "laugh")), seed=64, zest=1.2)),
    "b_grey": (one("m", "old", WHITE, (0.20, 0.21, 0.23), (0.05, 0.13, 0.32), SUIT, hairc=GREY, hat="panama", hatc=(0.62, 0.55, 0.40), extra=(bermudas(0, (0.55, 0.53, 0.48)),), w=0.7), fan("hip", [(0, "low"), (2.0, "chest"), (4.4, "low")], look=((0, 0.5), (1.6, 0.0)), face=((0, "laugh"), (1.6, "smile")), seed=67, zest=0.35)),
    "b_yel": (one("f", "middle", BROWN, (0.78, 0.55, 0.06), (0.03, 0.28, 0.32), FS, hair="afro01", hairc=INK, w=0.6), fan([(0, "mouth"), (1.8, "chest"), (4.4, "up")], [(0, "rest"), (1.8, "chest")], face=((0, "awe"), (1.8, "laugh"), (4.4, "shout")), seed=70, zest=0.8)),
    "b_aqua": (one("m", "young", BLACK, (0.05, 0.42, 0.45), (0.45, 0.36, 0.22), M6, hair="short04", hairc=INK, w=0.4, h=0.7), fan([(0, "up"), (3.4, "crown")], [(0, "wide"), (3.4, "crown"), (5.2, "up")], face=((0, "shout"), (3.4, "awe"), (5.0, "shout")), seed=73, zest=1.3)),
    "b_film": (one("m", "young", WHITE, (0.60, 0.62, 0.66), (0.24, 0.10, 0.22), SUIT, hairc=UMBER, extra=(bermudas(0, (0.03, 0.05, 0.12)), phone("R"))), fan("phone", [(0, "phone"), (3.4, "hip")], nod=((0, -0.12),), face=((0, "smile"), (3.2, "laugh")), seed=76, zest=0.3)),
    "b_rose": (one("f", "old", BLACK, (0.70, 0.20, 0.34), (0.58, 0.55, 0.50), FS, hair="bob02", hairc=(0.20, 0.19, 0.18), hat="panama", hatc=(0.70, 0.66, 0.56), w=0.66, h=0.3), fan([(0, "chest"), (4.0, "point")], "chest", face=((0, "laugh"), (4.0, "awe")), seed=79, zest=0.5)),
    "b_print": (one("m", "middle", WHITE, (0.85, 0.36, 0.05), WHT, M3, hair="short01", hairc=UMBER, w=0.75), fan([(0, "rest"), (1.8, "up"), (4.8, "hip")], [(0, "point"), (1.8, "up"), (4.6, "rest")], look=((0, -0.6), (1.6, 0.0)), face=((0, "laugh"), (1.8, "shout"), (4.8, "smile")), seed=82, zest=0.9)),
    "b_kid": (one("f", "young", BLACK, (0.30, 0.62, 0.20), WHT, F1, hair="braid01", hairc=INK, child=True), fan([(0, "point"), (2.2, "wide")], [(0, "rest"), (2.4, "wide")], nod=((0, -0.55),), face=((0, "awe"), (2.2, "shout")), seed=85, q=0.63, zest=1.5)),
    "b_self": (one("f", "young", BROWN, (0.05, 0.30, 0.62), (0.70, 0.66, 0.58), F1, hair="long01", hairc=INK, extra=(phone("R"),)), fan("self", [(0, "wide"), (2.8, "rest"), (4.2, "wide")], nod=((0, -0.05),), look=((0, -0.25), (2.6, 0.35), (4.0, -0.2)), face=((0, "laugh"),), seed=88, zest=0.7)),
}


def lifted(f):
    """A father with a child on his shoulders (acts.f_lift, acts.f_kid), given faces."""
    def g(t):
        import acts
        p = getattr(acts, f)(t)
        p["face"] = {"laugh": 0.5 + 0.5 * sin(TAU * t / 5.25), "shout": 0.4 - 0.4 * sin(TAU * t / 5.25)}
        return p
    return g


PAIRS = {
    "i": (one("m", "young", WHITE, (0.09, 0.10, 0.12), JEAN, M5, hairc=AUBURN, hat="beanie", hatc=(0.10, 0.20, 0.12), extra=(puffer, gloves((0.05, 0.05, 0.05)))), one("m", "young", WHITE, (0.62, 0.30, 0.03), DARK, M2, hairc=BLOND, hat="knit", hatc=(0.45, 0.04, 0.05), extra=(scarf((0.05, 0.15, 0.35), False), gloves((0.05, 0.1, 0.3))), child=True)),
    "m": (one("m", "middle", WHITE, (0.32, 0.05, 0.05), KHAKI, M3, hairc=UMBER, extra=(beads(PUR, GLD),), w=0.65), one("f", "young", WHITE, (0.30, 0.10, 0.48), JEAN, F1, hair="ponytail01", hairc=BLOND, hat="party", hatc=(0.03, 0.30, 0.10), child=True)),
    "b": (one("m", "young", BLACK, (0.66, 0.64, 0.58), (0.06, 0.18, 0.40), M6, hair="short01", hairc=INK), one("m", "young", BLACK, (0.75, 0.30, 0.05), KHAKI, M4, hair="short04", hairc=INK, child=True)),
}
ACTS = {k: (spec, fn, D, dict(seed=100 + i)) for i, (k, (spec, fn)) in enumerate(FOLK.items())}
for i, (k, (dad, kid)) in enumerate(PAIRS.items()):
    ACTS[k + "_lift"] = (dad, lifted("f_lift"), 5.25, dict(seed=140 + i, loop=True))
    ACTS[k + "_sit"] = (kid, lifted("f_kid"), 5.25, dict(seed=150 + i, loop=True))
