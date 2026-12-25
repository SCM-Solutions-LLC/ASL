"""Why a ball drops at New Year: the eleven test stills. One scene per call:
  blender -b --factory-startup --python scenes.py -- --scene b --out OUT.jpg [--samples 24] [--pct 100]
Run fetch_assets.py first, then --scene bake once (bakes the people). Period details and sources: SOURCES.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403
import people  # noqa: E402
import ship  # noqa: E402

R = random.Random(7)
U = R.uniform


def crowd_on_deck(sh, names, n, seed=3):
    """Baked figures standing on a ship instance's deck."""
    C, r = people.cast(*names), random.Random(seed)
    out = []
    for i in range(n):
        o = C[names[i % len(names)]]
        y = r.uniform(-22, 19)
        side = r.choice((-1, 1))
        x = side * (ship.deck_half(y) - r.choice((0.45, 0.6, 1.2, 2.2, 3.2)))
        c = inst(o, (x, y, ship.deck_z(y)), yaw=(side * PI / 2 + r.uniform(-0.7, 0.7)))
        c.parent = sh
        out.append(c)
    return out


def windows_mat(name, lit=0.4, scale=(1, 1), wall=(0.10, 0.08, 0.07), col=(1.0, 0.62, 0.28), strength=3.0, frac=0.55, seed=0.0):
    """A building face: a grid of windows, some lit, on object x+y and z."""
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    m.use_nodes = True
    nt, b = nodes_of(m)
    L = nt.links.new

    def mt(kind, a, c=0.0, d=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for s, x in zip(n.inputs, (a, c, d)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                s.default_value = x
            else:
                L(x, s)
        return n.outputs[0]
    co, sep, geo, ns = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
    L(co.outputs["Position"], sep.inputs[0])
    L(geo.outputs["True Normal"], ns.inputs[0])
    use_x = mt("GREATER_THAN", mt("ABSOLUTE", ns.outputs[1]), 0.6)
    u = mt("ADD", mt("MULTIPLY", sep.outputs[0], use_x), mt("MULTIPLY", sep.outputs[1], mt("SUBTRACT", 1.0, use_x)))
    a, c = mt("DIVIDE", u, scale[0]), mt("DIVIDE", sep.outputs[2], scale[1])
    fa, fc = mt("FRACT", a), mt("FRACT", c)
    inside = mt("MULTIPLY", mt("LESS_THAN", mt("ABSOLUTE", mt("SUBTRACT", fa, 0.5)), frac / 2), mt("LESS_THAN", mt("ABSOLUTE", mt("SUBTRACT", fc, 0.5)), 0.31))
    flat_ = mt("LESS_THAN", mt("ABSOLUTE", ns.outputs[2]), 0.5)
    inside = mt("MULTIPLY", inside, flat_)
    cmb, wn = nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeTexWhiteNoise")
    L(mt("ADD", mt("FLOOR", a), seed), cmb.inputs[0])
    L(mt("FLOOR", c), cmb.inputs[1])
    L(use_x, cmb.inputs[2])
    L(cmb.outputs[0], wn.inputs[0])
    on = mt("MULTIPLY", inside, mt("LESS_THAN", wn.outputs[0], lit))
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(inside, mx.inputs["Factor"])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*wall, 1), (0.012, 0.014, 0.018, 1)
    L(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (*col, 1)
    L(mt("MULTIPLY", on, mt("ADD", mt("MULTIPLY", wn.outputs[0], strength / max(lit, 0.01)), 0.15 * strength)), b.inputs["Emission Strength"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.85, 0.12
    L(inside, rr.inputs[0])
    L(rr.outputs[0], b.inputs["Roughness"])
    return m


# ---------------------------------------------------------------- a: today's ball
def scene_a():
    """Today's ball: 12.5 ft across, 5,280 round crystals in three sizes, each over an LED puck, on its pole at night."""
    import colorsys
    world((0.004, 0.006, 0.014), 1.0)
    RR, N = 1.905, 5280
    vs, fs, cols, idx = [], [], [], []
    ga = PI * (3 - 5 ** 0.5)
    for i in range(N):
        z = 1 - 2 * (i + 0.5) / N
        r = (1 - z * z) ** 0.5
        n = Vector((r * math.cos(ga * i), r * math.sin(ga * i), z))
        t = n.orthogonal().normalized()
        t = Matrix.Rotation(i * 1.7, 3, n) @ t
        w = n.cross(t)
        rad = (0.0285, 0.0375, 0.045)[(i * 7 + i // 13) % 3]
        lon, lat = math.atan2(n.y, n.x), math.asin(n.z)
        k = 0.5 + 0.5 * math.sin(lon * 5 + lat * 7)
        s = max(0.0, math.cos(lon * 6) * math.cos(lat * 6))
        hue = (0.60 + 0.07 * math.sin(lat * 4)) if k > 0.42 else 0.095
        c = colorsys.hsv_to_rgb(hue, 0.86 - 0.6 * s, (0.35 + 1.0 * abs(k - 0.42) + 0.9 * s ** 2) * (0.25 + 1.5 * R.random() ** 2))
        base = len(vs)
        m = 10
        for ring_, (rr, h) in enumerate(((1.0, 0.0), (1.0, 0.012), (0.62, 0.030))):
            for j in range(m):
                a = TAU * (j + 0.5 * (ring_ == 2)) / m
                vs.append(n * (RR + h) + (t * math.cos(a) + w * math.sin(a)) * rad * rr)
        vs.append(n * (RR + 0.034))
        for ring_ in (0, 1):
            for j in range(m):
                q = base + ring_ * m
                fs.append((q + j, q + (j + 1) % m, q + m + (j + 1) % m, q + m + j))
                idx.append(0)
        for j in range(m):
            fs.append((base + 2 * m + j, base + 2 * m + (j + 1) % m, base + 3 * m))
            idx.append(0)
        cols += [(*c, 1)] * (3 * m + 1)
    g = bpy.data.materials.new("crystal")
    g.use_nodes = True
    nt, b = nodes_of(g)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "led"
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 2.6, 0.5
    nt.links.new(lw.outputs["Facing"], mr.inputs[0])
    nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(mr.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.04, 1.0
    o = mesh("crystals", vs, fs, [g], idx, smooth=False)
    ca = o.data.color_attributes.new("led", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", [x for c in cols for x in c])
    steel = plain("steel", (0.42, 0.43, 0.46), 0.38, metal=0.6)
    ball("core", (0, 0, 0), RR - 0.004, plain("core", (0.02, 0.02, 0.025), 0.2, metal=0.9), seg=96)
    cyl("pole", (0, 0, 0), 0.17, 44, steel, verts=32)
    for z in range(-20, 22, 2):
        cyl("collar", (0, 0, z), 0.21, 0.12, steel, verts=32)
    cyl("capT", (0, 0, RR + 0.05), 0.42, 0.22, steel, verts=48, r2=0.26)
    cyl("capB", (0, 0, -RR - 0.05), 0.26, 0.22, steel, verts=48, r2=0.42)
    # the square: towers with plain light panels, no marks of any kind
    pal = [(1.0, 0.25, 0.08), (0.1, 0.35, 1.0), (1.0, 0.72, 0.3), (0.9, 0.08, 0.35), (0.15, 0.9, 0.75), (1, 0.95, 0.85), (0.5, 0.18, 1.0)]
    for i in range(26):
        s = 1 if i % 2 else -1
        y = 25 + (i // 2) * 15 + U(-3, 3)
        w, h = U(14, 24), U(45, 120)
        x = s * (17 + (i // 2) * 1.2 + w / 2)
        box("tower", (x, y, h / 2 - 75), (w, 13, h), windows_mat(f"tw{i}", U(0.2, 0.5), (U(1.0, 1.6), 3.0), (0.03, 0.03, 0.035), (1, U(0.7, 0.9), U(0.45, 0.8)), 1.6, seed=i))
        for k in range(3):
            ph, pw = U(5, 16), U(4, 9)
            c = R.choice(pal)
            box("panel", (s * (17 + (i // 2) * 1.2 - 0.4), y + U(-3, 3), U(-62, 12)), (0.3, pw, ph), glow(f"pn{i}{k}", c, U(2.0, 7.0)))
    ground = box("street", (0, 120, -75), (300, 400, 0.4), plain("wet", (0.02, 0.02, 0.025), 0.15))
    # confetti
    cm = [glow(f"cf{i}", c, 0.5) for i, c in enumerate(((1, 0.85, 0.5), (0.9, 0.9, 1), (0.25, 0.5, 1), (1, 0.3, 0.35)))]
    cv, cf_, ci = [], [], []
    for i in range(900):
        c = Vector((U(-7, 7), U(-8, 16), U(-9, 9)))
        if c.xy.length < 2.4 and abs(c.z) < 2.3:
            continue
        q = Matrix.Rotation(U(0, 6), 3, Vector((U(-1, 1), U(-1, 1), U(-1, 1))).normalized())
        a, b_ = q @ Vector((0.045, 0, 0)), q @ Vector((0, 0.022, 0.004))
        n = len(cv)
        cv += [c - a - b_, c + a - b_, c + a + b_, c - a + b_]
        cf_.append((n, n + 1, n + 2, n + 3))
        ci.append(i % 4)
    mesh("confetti", cv, cf_, cm, ci, smooth=False)
    area("key", (-7, -8, 5), (0, 0, 0), 4, 350, (0.7, 0.8, 1))
    area("rim", (7, 6, 1), (0, 0, 0), 5, 700, (1, 0.6, 0.3))
    camera((0.35, -13.4, 3.2), (0.1, 0, -0.55), 70, dof=11.9, fstop=1.1)


# ---------------------------------------------------------------- b: the Arniston
def scene_b():
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.75, 200, tint=(1.0, 0.95, 0.88))
    sun(24, 60, 4.2, (1, 0.83, 0.62), 0.8)
    s = ship.make_ship("full", brace=0.42)
    s.rotation_euler = (math.radians(1.0), math.radians(6.5), 0)
    crowd_on_deck(s, ["sea1", "lady1", "sol1", "sea2", "gent", "lady2", "sol2", "boy", "sea3", "girl"], 95)
    sea(190, 18, 1.5, 9, 5, foam=0.05, col=(0.008, 0.045, 0.06))
    wake()
    haze((0, -300, 60), (3000, 3000, 160), 0.00022, (0.85, 0.88, 0.95))
    camera((57, 74, 27), (0.0, 14.5, 21.0), 38)


def wake(M=None, density=0.42, sharp=5.0, col=(0.8, 0.84, 0.84)):
    """White water at the stem and along both sides."""
    out = []
    for s in (1, -1):
        out.append(foam_patch("bow", lambda u, v, s=s: (s * (0.3 + 6.0 * max(0, 1 - ((u * 1.1) ** 0.45)) * 0 + ship.half(max(0.02, 0.995 - u * 0.95), 0.2) - 0.35 + v * (1.0 + 3.8 * u)), ship.LEN / 2 + 1.0 - u * 52, 0.55 + 0.8 * math.sin(min(1, u * 9) * PI) * (1 - v) - 0.15 * u), 60, 10, density + 0.12, col, 0.7, sharp))
    out.append(foam_patch("stern", lambda u, v: ((v - 0.5) * (9 + 9 * u), -ship.LEN / 2 + 3 - u * 60, 0.75), 30, 16, density - 0.12, col, 1.1, sharp))
    if M:
        for o in out:
            o.matrix_world = M
    return out


# ---------------------------------------------------------------- the marine chronometer
def brass_mat(rough=0.24):
    return plain("brass", (0.72, 0.46, 0.16), rough, metal=1.0)


def chrono_box(loc, yaw, lid=1.9, full=True, s=0.2):
    """A brass-bound mahogany box, 18-20 cm, lid open; gimbal ring inside. Without the clock when full is False."""
    wood = scanned("mahogany", "wood_table_worn", 0.32, tint=(0.62, 0.26, 0.13), rough=0.28, bump=0.5)
    br, vel = brass_mat(), plain("baize", (0.012, 0.045, 0.022), 0.95, sheen=0.9)
    e = bpy.data.objects.new("chrono", None)
    link(e)
    h, w, t = s * 0.62, s, s * 0.055
    P = [box("base", (0, 0, t / 2), (w, w, t), wood, bevel=0.0015), box("floor", (0, 0, t + 0.001), (w - 2 * t, w - 2 * t, 0.002), vel)]
    for i in range(4):
        a = i * PI / 2
        c = Vector((math.cos(a), math.sin(a), 0)) * (w / 2 - t / 2)
        P.append(box("side", (c.x, c.y, h / 2), (t if i % 2 == 0 else w, w if i % 2 == 0 else t, h), wood, bevel=0.0015))
        k = Vector((math.cos(a + PI / 4), math.sin(a + PI / 4), 0)) * (w / 2 ** 0.5)
        for z in (0.09, 0.91):
            P.append(box("corner", (k.x * 0.985, k.y * 0.985, h * z), (s * 0.085, s * 0.085, s * 0.10), br, bevel=0.0015))
        P.append(box("rim", (c.x, c.y, h + 0.0008), (t if i % 2 == 0 else w, w if i % 2 == 0 else t, 0.0016), br))
    P.append(cyl("escutcheon", (0, -w / 2 - 0.0008, h * 0.62), s * 0.05, 0.002, br, rot=(PI / 2, 0, 0), verts=40))
    P.append(cyl("keyhole", (0, -w / 2 - 0.002, h * 0.63), s * 0.012, 0.002, plain("hole", (0, 0, 0), 1), rot=(PI / 2, 0, 0)))
    P.append(box("button", (0, -w / 2 - 0.002, h * 0.90), (s * 0.10, 0.004, s * 0.035), br, bevel=0.001))
    for x in (-1, 1):
        P.append(ring("handle", (x * (w / 2 + 0.006), 0, h * 0.5), s * 0.17, s * 0.016, br, rot=(0, PI / 2, 0)))
    # lid
    lm = Matrix.Translation((0, w / 2, h)) @ Matrix.Rotation(-lid, 4, "X")
    L = [box("lidt", (0, -w / 2, s * 0.17), (w, w, t), wood, bevel=0.0015)]
    for x, y, sx, sy in ((-1, 0, t, w), (1, 0, t, w), (0, -1, w, t), (0, 1, w, t)):
        L.append(box("lids", (x * (w / 2 - t / 2), -w / 2 + y * (w / 2 - t / 2), s * 0.085), (sx, sy, s * 0.17), wood, bevel=0.0015))
    for x in (-1, 1):
        for y in (0, -1):
            L.append(box("lidc", (x * w * 0.487, -w / 2 + (y + 0.5) * 2 * w * 0.487, s * 0.17), (s * 0.085, s * 0.085, s * 0.075), br, bevel=0.0015))
    L.append(box("plate", (0, -w / 2, s * 0.17 + t / 2), (s * 0.28, s * 0.13, 0.0012), br))
    for o in L:
        o.matrix_world = lm @ o.matrix_world
    P += L
    zc, rg = h * 0.80, w * 0.385
    if full:
        P.append(ring("gimbal", (0, 0, zc), rg, s * 0.014, br))
    else:  # two empty pivot screws and a faint ring worn in the baize where a clock would sit
        P.append(ring("worn", (0, 0, t + 0.002), w * 0.31, 0.0012, plain("worn", (0.03, 0.085, 0.045), 0.98)))
    for x in (-1, 1):
        P.append(cyl("pivot", (x * (w / 2 - t - s * 0.02), 0, zc), s * 0.018, s * 0.05, br, rot=(0, PI / 2, 0)))
        P.append(box("cock", (x * (w / 2 - t - 0.001), 0, zc - s * 0.03), (0.003, s * 0.07, s * 0.12), br))
    for o in P:
        mw = o.matrix_world.copy()
        o.parent = e
        o.matrix_world = mw
    e.location, e.rotation_euler.z = loc, yaw
    return e, zc, rg, P


def dial(e, zc, rg, s=0.2, hour=1.0, minute=0.0, sec=0.0):
    """Two-day marine chronometer dial: silvered, Roman hours, seconds dial at VI, up-and-down dial at XII, gold hands."""
    br = brass_mat(0.18)
    silver = plain("silvered", (0.74, 0.72, 0.67), 0.42, metal=0.35)
    ink = plain("ink", (0.008, 0.008, 0.01), 0.55)
    gold = plain("goldhand", (0.80, 0.50, 0.16), 0.2, metal=1.0)
    blue = plain("blued", (0.02, 0.035, 0.16), 0.25, metal=0.9)
    r = rg * 0.86
    P = [cyl("bowl", (0, 0, zc - s * 0.13), r, s * 0.26, br, verts=96), ring("bezel", (0, 0, zc + s * 0.012), r * 0.985, s * 0.016, br)]
    bpy.context.view_layer.objects.active = P[1]
    P.append(cyl("dial", (0, 0, zc + 0.0006), r * 0.955, 0.0012, silver, verts=128))
    z = zc + 0.0014
    D = r * 0.955

    def bar(cx, cy, w, h, rot, m=ink, zz=z):
        o = box("mark", (cx, cy, zz), (w, h, 0.0002), m, rot=(0, 0, rot))
        P.append(o)

    def circ(cx, cy, rad, w):
        P.append(grid("circ", 96, 1, lambda u, v: (cx + math.cos(u * TAU) * (rad - w * v), cy + math.sin(u * TAU) * (rad - w * v), z + 0.0001), [ink]))
    circ(0, 0, D * 0.975, D * 0.008)
    circ(0, 0, D * 0.915, D * 0.006)
    for i in range(60):
        a = TAU * i / 60
        bar(math.sin(a) * D * 0.945, math.cos(a) * D * 0.945, D * (0.022 if i % 5 == 0 else 0.007), D * 0.06, -a)
    subs = [(0, -D * 0.46, D * 0.30), (0, D * 0.46, D * 0.21)]
    num = {1: "I", 2: "II", 3: "III", 4: "IIII", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII"}
    for k, t in num.items():
        a = TAU * k / 12
        H = D * 0.20
        rr = D * 0.785
        adv = {"I": 0.040, "V": 0.105, "X": 0.105}
        x = -sum(adv[c] for c in t) * D / 2
        M = Matrix.Translation((math.sin(a) * rr, math.cos(a) * rr, 0)) @ Matrix.Rotation(-a, 4, "Z")

        def stroke(x0, y0, x1, y1, w):
            p0, p1 = M @ Vector((x0, y0, 0)), M @ Vector((x1, y1, 0))
            d = p1 - p0
            bar((p0.x + p1.x) / 2, (p0.y + p1.y) / 2, w, d.length, math.atan2(-d.x, d.y))
        for c in t:
            wd = adv[c] * D
            if c == "I":
                stroke(x + wd / 2, -H / 2, x + wd / 2, H / 2, D * 0.021)
            elif c == "V":
                stroke(x + wd * 0.12, H / 2, x + wd / 2, -H / 2, D * 0.024)
                stroke(x + wd * 0.88, H / 2, x + wd / 2, -H / 2, D * 0.008)
            else:
                stroke(x + wd * 0.10, H / 2, x + wd * 0.90, -H / 2, D * 0.024)
                stroke(x + wd * 0.90, H / 2, x + wd * 0.10, -H / 2, D * 0.008)
            x += wd
        w = sum(adv[c] for c in t) * D
        for y in (-H / 2, H / 2):
            stroke(-w / 2, y, w / 2, y, D * 0.006)
    for q, (cx, cy, rs) in enumerate(subs):
        P.append(cyl("sub", (cx, cy, z + 0.0002), rs, 0.0003, plain("silver2", (0.66, 0.64, 0.6), 0.5, metal=0.4), verts=96))
        zz = z + 0.0006
        n = 60 if q == 0 else 24
        for i in range(n):
            a = TAU * i / n
            if q and 0.40 < i / n < 0.60:
                continue
            ln = rs * (0.17 if i % 5 == 0 and q == 0 or q and i % 4 == 0 else 0.09)
            bar(cx + math.sin(a) * (rs * 0.95 - ln / 2), cy + math.cos(a) * (rs * 0.95 - ln / 2), rs * (0.035 if ln > rs * 0.1 else 0.015), ln, -a, zz=zz)

    def hand(cx, cy, a, L, w, m, zz, tail=0.18, spade=False):
        pts = [(-w * 0.35, -L * tail), (w * 0.35, -L * tail), (w * 0.5, 0), (w * 0.35, L * 0.62), (w * (1.5 if spade else 0.3), L * 0.74), (0, L), (-w * (1.5 if spade else 0.3), L * 0.74), (-w * 0.35, L * 0.62), (-w * 0.5, 0)]
        M = Matrix.Translation((cx, cy, zz)) @ Matrix.Rotation(-a, 4, "Z")
        vs = [M @ Vector((x, y, dz)) for dz in (0, 0.0005) for x, y in pts]
        n = len(pts)
        P.append(mesh("hand", vs, [tuple(range(n))[::-1], tuple(range(n, 2 * n)), *[(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]], m, smooth=False))
        P.append(cyl("boss", (cx, cy, zz + 0.0003), w * 1.1, 0.0012, m, verts=32))
    hand(subs[0][0], subs[0][1], TAU * sec / 60, subs[0][2] * 0.86, D * 0.018, blue, z + 0.0012, 0.3)
    hand(subs[1][0], subs[1][1], TAU * 0.09, subs[1][2] * 0.8, D * 0.02, blue, z + 0.0012, 0.25)
    hand(0, 0, TAU * (hour + minute / 60) / 12, D * 0.56, D * 0.036, gold, z + 0.0024, spade=True)
    hand(0, 0, TAU * minute / 60, D * 0.88, D * 0.028, gold, z + 0.0036, spade=True)
    gl = plain("crystalglass", (1, 1, 1), 0.0, transmission=1.0, alpha=0.10)
    P.append(grid("glass", 64, 10, lambda u, v: (math.cos(u * TAU) * r * 0.97 * v, math.sin(u * TAU) * r * 0.97 * v, zc + s * 0.012 + s * 0.045 * (1 - v * v)), [gl]))
    for o in P:
        mw = o.matrix_world.copy()
        o.parent = e
        o.matrix_world = e.matrix_world @ mw
    return P


def chart(center, w, d, yaw, seed=2):
    """An old sea chart: laid paper, a drawn coast, soundings as dots, rhumb lines. No lettering."""
    paper = bpy.data.materials.new("paper")
    paper.use_nodes = True
    nt, b = nodes_of(paper)
    co, nz, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 5, 12
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.33, 0.22, 0.11, 1), (0.66, 0.54, 0.36, 1)
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.3, 0.6
    nt.links.new(co.outputs["Object"], nz.inputs[0])
    nt.links.new(nz.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    r = random.Random(seed)
    ph = [r.uniform(0, 6) for _ in range(6)]
    M = Matrix.Translation(center) @ Matrix.Rotation(yaw, 4, "Z")

    def z(x, y):
        e = max(0.0, abs(x) / (w / 2) - 0.86)
        return 0.0015 + 0.0020 * (1 + math.sin(x * 9 + ph[0]) * math.sin(y * 7 + ph[1])) + 3.2 * e * e * w
    grid("chart", 60, 40, lambda u, v: M @ Vector(((u - 0.5) * w, (v - 0.5) * d, z((u - 0.5) * w, (v - 0.5) * d))), [paper])
    ink = plain("chartink", (0.05, 0.028, 0.015), 0.9)
    on = lambda x, y: M @ Vector((x, y, z(x, y) + 0.0012))
    seg = []
    coast = [(-w * 0.40 + w * 0.80 * i / 160, d * 0.10 + 0.05 * math.sin(i / 23 + ph[2]) - 0.12 * math.exp(-((i - 62) / 22) ** 2) * 1.0 + 0.012 * math.sin(i / 3.1 + ph[3]) + 0.006 * math.sin(i * 1.3)) for i in range(161)]
    seg.append([on(x, y) for x, y in coast])
    for k in range(1, 4):
        seg.append([on(x, y - 0.006 * k) for x, y in coast])
    for a in range(16):
        c = Vector((w * 0.18, -d * 0.18))
        e_ = c + Vector((math.cos(a * PI / 8), math.sin(a * PI / 8))) * d * 0.24
        seg.append([on(*c.lerp(e_, i / 10)) for i in range(11)])
    for f in (0.465, 0.45):
        q = [(-w * f, -d * f), (w * f, -d * f), (w * f, d * f), (-w * f, d * f), (-w * f, -d * f)]
        for a, b_ in zip(q, q[1:]):
            seg.append([on(*Vector(a).lerp(Vector(b_), i / 30)) for i in range(31)])
    tr = [(-w * 0.36 + i * 0.032 * w * 0.9, -d * 0.30 + 0.018 * math.sin(i * 0.8) + i * 0.006) for i in range(22)]
    for a, b_ in zip(tr[::2], tr[1::2]):
        seg.append([on(*a), on(*b_)])
    lines("inkwork", seg, 0.0004, ink)
    for _ in range(150):
        x, y = r.uniform(-0.42, 0.42) * w, r.uniform(-0.42, 0.0) * d
        cyl("sounding", on(x, y), 0.0014, 0.0004, ink, verts=6)


def cabin():
    """The great cabin's stern: raked panelled wall, a row of sash windows on a night sea, beams, a table."""
    wall = scanned("panel", "dark_paneled_wood", 1.6, tint=(0.95, 0.72, 0.5), rough=0.45)
    pw = plain("cream", (0.36, 0.30, 0.20), 0.45)
    fl = scanned("cabinfloor", "wood_floor_deck", 2.0, tint=(0.6, 0.45, 0.3))
    beam = scanned("beam", "wood_table_worn", 1.4, tint=(0.5, 0.33, 0.2), rough=0.6)
    box("floor", (0, 0, -0.05), (6, 7, 0.1), fl)
    box("ceil", (0, 0, 2.28), (6, 7, 0.08), pw)
    for i in range(7):
        box("beam", (0, -2.6 + i * 0.9, 2.15), (6, 0.2, 0.2), beam, bevel=0.012)
    for s in (-1, 1):
        box("side", (s * 2.6, 0, 1.1), (0.1, 7, 2.4), wall)
        box("rail", (s * 2.53, 0, 0.95), (0.06, 7, 0.07), pw, bevel=0.01)
    y0 = 2.3
    box("dado", (0, y0, 0.42), (5.2, 0.12, 0.86), wall)
    box("seat", (0, y0 - 0.28, 0.50), (5.0, 0.5, 0.07), beam, bevel=0.02)
    box("seatb", (0, y0 - 0.12, 0.25), (5.0, 0.2, 0.5), wall)
    box("head", (0, y0 + 0.05, 2.02), (5.2, 0.12, 0.4), pw)
    glass = plain("pane", (1, 1, 1), 0.02, transmission=1.0)
    for i in range(6):
        x = -2.5 + i * 1.0
        box("pilaster", (x, y0, 1.34), (0.17, 0.13, 1.1), pw, bevel=0.012)
    for i in range(5):
        x = -2.0 + i
        for k in range(4):
            box("bar", (x - 0.415 + k * 0.277, y0, 1.34), (0.028, 0.045, 1.0), pw)
        for k in range(5):
            box("bar", (x, y0, 0.86 + k * 0.245), (0.84, 0.045, 0.028), pw)
        box("glass", (x, y0 + 0.01, 1.34), (0.83, 0.006, 1.0), glass)
    return beam, pw


# ---------------------------------------------------------------- c: the empty clock box
def table_top(z=0.78):
    top = scanned("tabletop", "wood_table_worn", 0.9, tint=(0.70, 0.42, 0.25), rough=0.34)
    box("table", (0, 0, z - 0.025), (1.7, 1.05, 0.05), top, bevel=0.008)
    for x in (-0.75, 0.75):
        for y in (-0.42, 0.42):
            box("leg", (x, y, (z - 0.05) / 2), (0.08, 0.08, z - 0.05), top, bevel=0.01)
    for y in (-0.53, 0.53):  # fiddle rail against rolling
        box("fiddle", (0, y, z + 0.012), (1.7, 0.016, 0.03), top, bevel=0.004)
    return z


def lantern(loc, h=0.30, power=8, yaw=0.4):
    """A brass ship's lantern: base, four guards, glass chimney with a flame, vented cap and a ring."""
    x, y, z = loc
    br, r = brass_mat(0.3), h * 0.24
    cyl("lbase", (x, y, z + h * 0.05), r * 1.25, h * 0.10, br, verts=40, r2=r * 1.1)
    cyl("lfont", (x, y, z + h * 0.15), r * 0.7, h * 0.12, br, verts=32)
    cyl("wick", (x, y, z + h * 0.24), r * 0.12, h * 0.07, plain("wick", (0.02, 0.015, 0.01), 0.9))
    for k in range(4):
        a = yaw + PI / 2 * k
        rod("guard", (x + math.cos(a) * r, y + math.sin(a) * r, z + h * 0.08), (x + math.cos(a) * r, y + math.sin(a) * r, z + h * 0.72), h * 0.010, br)
    for q in (0.30, 0.52):
        ring("hoop", (x, y, z + h * q), r, h * 0.008, br)
    g = grid("chimney", 40, 6, lambda u, v: (x + math.cos(u * TAU) * r * 0.84, y + math.sin(u * TAU) * r * 0.84, z + h * (0.12 + 0.60 * v)), [plain("lglass", (1, 1, 1), 0.02, transmission=1.0, alpha=0.12)])
    g.visible_shadow = False
    cyl("lcap", (x, y, z + h * 0.79), r * 1.2, h * 0.14, br, verts=40, r2=r * 0.5)
    cyl("lvent", (x, y, z + h * 0.89), r * 0.45, h * 0.08, br, verts=32)
    ring("lring", (x, y, z + h * 1.00), h * 0.075, h * 0.009, br, rot=(PI / 2, 0, yaw))
    f = ball("flame", (x, y, z + h * 0.36), h * 0.035, glow("flame", (1, 0.42, 0.09), 60), scale=(0.8, 0.8, 2.4), seg=16)
    f.visible_shadow = False
    point("lamp", (x, y, z + h * 0.38), power, (1, 0.52, 0.21), 0.015)


def scene_c(clock=None):
    """`clock`: None is the first version's empty box, True the chronometer in its box, False the bare chart."""
    hdri("qwantani_night_puresky", 0.5, 100, tint=(0.55, 0.75, 1.25))
    cabin()
    z = table_top()
    sea(80, 12, 0.7, 7, 5, col=(0.004, 0.012, 0.02)).location.z = -5
    chart((-0.08, 0.02, z), 1.15, 0.78, 0.10)
    if clock is None:
        chrono_box((0.10, -0.10, z + 0.003), 0.30, lid=1.92, full=False, s=0.24)
    elif clock:
        e, zc, rg, _ = chrono_box((0.10, -0.10, z + 0.003), 0.14, lid=1.92, s=0.24)
        bpy.context.view_layer.update()
        dial(e, zc, rg, s=0.24, hour=10, minute=8, sec=20)
    lantern((-0.25, 0.06, z), 0.30, 5)
    model("seadogs_compass", (-0.20, -0.27, z + 0.006), 0.11, rot=(0, 0, 0.9))
    br = brass_mat(0.3)
    for s in (-1, 1):  # dividers
        rod("divider", (0.44, 0.02, z + 0.014), (0.44 + s * 0.035 - 0.04, -0.15, z + 0.008), 0.0035, br)
    cyl("dividerh", (0.44, 0.025, z + 0.015), 0.011, 0.012, br)
    for i, c in enumerate(((0.16, 0.05, 0.03), (0.05, 0.07, 0.05), (0.13, 0.08, 0.04))):
        box("book", (0.60 + 0.01 * i, 0.27, z + 0.022 + i * 0.044), (0.21, 0.28, 0.042), plain("bk", c, 0.6), rot=(0, 0, 0.2 - i * 0.16), bevel=0.004)
        box("pages", (0.60 + 0.01 * i - 0.004, 0.268, z + 0.022 + i * 0.044), (0.212, 0.268, 0.032), plain("pg", (0.5, 0.42, 0.29), 0.9), rot=(0, 0, 0.2 - i * 0.16))
    area("fill", (1.8, -2.4, 2.0), (0.1, 0, 0.9), 1.2, 5, (1, 0.62, 0.35))
    area("soft", (-0.35, -0.75, 1.95), (0.1, -0.05, 0.85), 0.5, 5.5, (1, 0.68, 0.40))
    haze((0, 0, 1.1), (5, 6, 2.2), 0.035, (1, 0.9, 0.8))
    camera((0.16, -0.74, 1.62), (0.02, -0.02, 0.885), 44, dof=0.98, fstop=5.0)


# ---------------------------------------------------------------- d: the convoy
def scene_d():
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.65, 30, tint=(1, 0.95, 0.88))
    sun(26, 235, 4.0, (1, 0.84, 0.64), 0.7)
    a = ship.make_ship("full", brace=0.42, name="s1")
    b = ship.make_ship("full", brace=0.38, seed=5, name="s2")
    spots = [(0, 0, 1.0, a), (-95, 105, 1.0, b), (85, 150, 0.98, b), (-30, 265, 1.02, a), (-185, 255, 0.98, b), (150, 330, 1.0, a), (40, 430, 0.8, b), (-140, 470, 1.0, a), (-40, 560, 0.75, b)]  # the Arniston, six Indiamen, two warships
    for i, (x, y, s, o) in enumerate(spots):
        c = o if i in (0, 1) else inst(o, (0, 0, 0))
        c.scale = (s, s, s)
        c.location = (x, y, 0)
        c.rotation_euler = (0, math.radians(6 + i % 3), math.radians(-14 + (i * 37 % 9) - 4))
        bpy.context.view_layer.update()
        wake(Matrix.Translation((x, y, 0.1)) @ Matrix.Rotation(c.rotation_euler.z, 4, "Z") @ Matrix.Scale(s, 4), 0.42, 2.4, (0.50, 0.58, 0.60))
    sea(230, 18, 1.3, 9, 25, foam=0.0, col=(0.006, 0.04, 0.058)).location = (0, 1900, 0)
    haze((0, 700, 45), (5000, 4000, 130), 0.0003, (0.70, 0.78, 0.88))
    camera((62, -118, 118), (-18, 118, 0), 28)


# ---------------------------------------------------------------- e: storm, the reef between her and the open sea
def scene_e():
    hdri("wasteland_clouds_puresky", 0.34, 150, tint=(0.62, 0.74, 0.86), sat=0.45)
    s = ship.make_ship("reefed", brace=-0.75, wind=1.2, seed=3)
    s.location, s.rotation_euler = (4, 0, -1.6), (math.radians(-5), math.radians(17), math.radians(64))
    sea(260, 20, 7.5, 21, 7, foam=0.30, col=(0.010, 0.032, 0.036), chop=1.35, dirn=1.2, seed=4, rough=0.12, foam_col=(0.55, 0.60, 0.60))
    # the reef in the foreground: rocks awash in broken water; the shore low behind the ship
    r = random.Random(12)
    rock = scanned("wetrock", "rock_face_03", 5.0, tint=(0.24, 0.23, 0.22), rough=0.22, bump=1.0)
    for i in range(40):
        x = -75 + i * 3.8 + r.uniform(-3, 3)
        y = -52 + 6 * math.sin(i * 0.5) + r.uniform(-5, 5)
        o = ball("reef", (x, y, 0.7 + r.uniform(-1.4, 1.2)), r.uniform(1.6, 4.6), rock, scale=(r.uniform(0.9, 1.7), r.uniform(0.7, 1.2), r.uniform(0.45, 0.85)), seg=48)
        lumpy(o, 1.6, 1.5)
        lumpy(o, 0.35, 0.28)
    for k in range(4):
        foam_patch("break", lambda u, v, k=k: (-90 + u * 175, -66 + k * 7.5 + v * 13 + 5 * math.sin(u * 11 + k), 0.9 + 1.7 * math.sin(v * PI) * (0.5 + 0.5 * math.sin(u * 23 + k * 2)) + 0.3 * k), 150, 16, 0.62, (0.62, 0.67, 0.67), scale=0.28)
    dune = scanned("dune", "coast_sand_rocks_02", 14, tint=(0.50, 0.48, 0.42))
    grid("shore", 160, 30, lambda u, v: (-900 + u * 1800, 235 + v * 260 + 20 * math.sin(u * 17), -3 + 40 * v ** 0.7 * (0.6 + 0.4 * math.sin(u * 31) * math.sin(u * 11 + 1)) + 1.5 * math.sin(u * 160)), [dune])
    for k in range(3):
        foam_patch("surf", lambda u, v, k=k: (-500 + u * 1000, 170 + k * 22 + v * 12 + 9 * math.sin(u * 25 + k), 2.6 + 1.4 * math.sin(v * PI)), 200, 6, 0.75, (0.6, 0.65, 0.65), scale=0.10)
    # spray bursts on the reef: soft volumes
    for x, y, z, q in ((-24, -47, 4.5, 5.5), (17, -50, 3.8, 5.0), (40, -44, 5.0, 6.5), (-46, -52, 4.0, 5.0)):
        for k in range(4):
            foam_patch("spray", lambda u, v, x=x, y=y, q=q, k=k: (x + (u - 0.5) * q * 3.2 * (0.45 + v) + 1.6 * v * v, y + (k - 1.5) * 1.3, -0.8 + v * q * 1.7 * (1 - 0.5 * (2 * u - 1) ** 2)), 24, 24, 0.36, (0.62, 0.67, 0.68), scale=0.55 + 0.2 * k)
    # rain
    rs = []
    for _ in range(2600):
        x, y, z = r.uniform(-34, 34), r.uniform(-112, -70), r.uniform(0, 46)
        l = r.uniform(0.5, 1.3)
        rs.append([(x, y, z), (x + 0.42 * l, y + 0.1 * l, z - l)])
    lines("rain", rs, 0.0045, plain("rain", (0.55, 0.6, 0.63), 0.2, alpha=0.30))
    haze((0, 150, 60), (2400, 900, 150), 0.0019, (0.62, 0.68, 0.72))
    area("break_light", (-120, 220, 160), (0, 0, 10), 90, 8e5, (0.85, 0.92, 1.0))
    camera((16, -122, 13.5), (0, 0, 17.5), 38)


# ---------------------------------------------------------------- f: dawn, six survivors
def scene_f(loose=False, figures=True):
    hdri("qwantani_dawn_puresky", 0.75, 285, tint=(1.0, 0.84, 0.70), sat=1.5)
    sand = scanned("sand", "damp_beach_sand_02", 5.5, tint=(0.75, 0.66, 0.55), bump=0.8)
    grid("beach", 220, 260, lambda u, v: ((u - 0.5) * 260, -40 + v * 300, beach_z((u - 0.5) * 260, -40 + v * 300)), [sand])
    dune = scanned("dunes", "coast_sand_rocks_02", 9, tint=(0.62, 0.52, 0.42))
    grid("dunes", 150, 60, lambda u, v: (-24 - u * 150, -30 + v * 420, beach_z(-24, 0) + 15 * (1 - math.cos(min(1, u * 3.2) * PI)) / 2 * (0.62 + 0.38 * math.sin(v * 19 + u * 5)) + 0.7 * math.sin(v * 70 + u * 30) * u - 0.3), [dune])
    s = sea(150, 16, 0.9, 7, 7, foam=0.10, col=(0.02, 0.05, 0.06), dirn=0.0)
    s.location = (400 + 14, 100, -0.75)
    for k in range(4):
        foam_patch("swash", lambda u, v, k=k: (12.5 + k * 8 + 2.6 * math.sin(u * 15 + k * 2) + 1.2 * math.sin(u * 47) + v * (3.0 + k), -38 + u * 280, (-0.62 if k == 0 else -0.28 + 0.5 * math.sin(v * PI))), 260, 8, 0.6, (0.75, 0.72, 0.70), scale=0.7)
    who = ("cas4", "cas1", "cas2", "cas5", "cas3", "cas6") if loose else ("sur4", "sur1", "sur2", "sur4", "sur3", "sur2")
    C = people.cast(*dict.fromkeys(who))
    for n, (_, x, y, yaw) in () if not figures else zip(who, (("sur4", -2.4, 25.0, 1.9), ("sur1", -0.8, 24.0, 2.3), ("sur2", 0.9, 25.6, 1.5), ("sur4", -4.2, 27.0, 1.3), ("sur3", 4.6, 31.5, 0.6), ("sur2", 6.4, 29.8, 2.0))):
        o = inst(C[n], (x, y, beach_z(x, y) - 0.02), yaw)
        if n in ("sur4", "cas4", "cas5"):
            V = [v.co for v in o.data.vertices]
            lo = min(v.z for v in V)
            seat = min(v.z for v in V if v.y > -0.05) - lo
            by = sum(v.y for v in V if v.y > -0.05) / sum(v.y > -0.05 for v in V)
            o.location.z = beach_z(x, y) - lo - 0.02
            back = Matrix.Rotation(yaw, 3, "Z") @ Vector((0, by, 0))
            box("seat", (x + back.x, y + back.y, beach_z(x, y) + seat / 2 - 0.03), (1.9, 0.34, seat + 0.02), scanned("wreckseat", "weathered_planks", 1.6, tint=(0.36, 0.29, 0.23), rough=0.75), rot=(0, 0, yaw + 0.12), bevel=0.04)
    w = scanned("wreckwood", "weathered_planks", 1.6, tint=(0.42, 0.34, 0.27), rough=0.75)
    r = random.Random(5)
    for i in range(75):
        x, y = r.gauss(5, 4.6), r.uniform(6, 95)
        if (x + 1) ** 2 + (y - 26) ** 2 < 18 or (not figures and abs(x - 0.6) < 4.2 and 16 < y < 25):
            continue
        L = r.uniform(0.8, 4.6)
        box("plank", (x, y, beach_z(x, y) + 0.05), (r.uniform(0.14, 0.32), L, r.uniform(0.05, 0.12)), w, rot=(r.uniform(-0.10, 0.10), r.uniform(-0.2, 0.2), r.uniform(0, PI)), bevel=0.01)
    for i in range(7):  # a broken frame of the hull, ribs curving up
        rx, ry = 5.4 + i * 0.75, 13.5 + i * 1.0
        pts = [Vector((rx + 1.7 * math.sin(k / 9 * 1.5), ry + 0.35 * math.sin(i), beach_z(rx, ry) - 0.2 + (2.7 - 0.35 * abs(i - 3)) * (1 - math.cos(k / 9 * 1.6)) * 0.95)) for k in range(10)]
        for a, b_ in zip(pts, pts[1:]):
            rod("rib", a, b_, 0.13, w, 6)
    for i in range(4):
        box("strake", (7.6 + i * 0.12, 16.4, beach_z(7, 16) + 0.5 + i * 0.36), (0.08, 6.8 - i * 0.9, 0.30), w, rot=(0, 0.35, 0.64 - PI / 2 * 0 - 1.28), bevel=0.01)
    rod("spar", (-5, 12, beach_z(-5, 12) + 0.12), (2.6, 17.6, beach_z(2.6, 17.6) + 0.16), 0.19, w, 12)
    for x, y, a in ((2.4, 11.8, 0.4), (-3.4, 20.5, 1.2), (8.8, 24.5, 2.0), (3.2, 41, 0.2)):
        barrel((x, y, beach_z(x, y) + 0.30), a, w)
    rod("sternpost", (46, 118, -2), (47.2, 119, 4.4), 0.42, plain("wet", (0.03, 0.025, 0.02), 0.4), 8)  # the only part of her still standing
    sun(4.5, 118, 3.0, (1, 0.55, 0.28), 1.2)
    haze((0, 180, 14), (900, 520, 44), 0.0021, (1.0, 0.80, 0.66), 0.5)
    camera((-2.4, 11.6, 2.0), (2.0, 28, 1.9), 42)


def beach_z(x, y):
    return 0.35 - 0.062 * max(-26, x) + 0.05 * math.sin(x * 0.5 + y * 0.13) + 0.03 * math.sin(y * 0.9) - (0.0008 * max(0, x) ** 2)


def barrel(loc, yaw, mat):
    iron = plain("hoop", (0.05, 0.04, 0.035), 0.7, metal=0.6)
    o = grid("cask", 32, 12, lambda u, v: ((v - 0.5) * 0.95, math.cos(u * TAU) * (0.27 + 0.075 * math.sin(v * PI)), math.sin(u * TAU) * (0.27 + 0.075 * math.sin(v * PI))), [mat])
    for x in (-0.44, 0.44):
        e = cyl("headc", (x, 0, 0), 0.268, 0.02, mat, rot=(0, PI / 2, 0))
        e.parent = o
    for x in (-0.36, -0.18, 0.18, 0.36):
        h = cyl("hoop", (x, 0, 0), 0.275 + 0.075 * math.sin((x / 0.95 + 0.5) * PI), 0.045, iron, rot=(0, PI / 2, 0), verts=32)
        h.parent = o
    o.location, o.rotation_euler = loc, (0.1, 0.06, yaw)
    return o


# ---------------------------------------------------------------- g: the ship's clock
def scene_g():
    hdri("qwantani_night_puresky", 0.8, 100, tint=(0.6, 0.8, 1.2))
    cabin()
    z = table_top()
    chart((-0.05, 0.0, z), 1.15, 0.78, -0.12, seed=6)
    e, zc, rg, _ = chrono_box((0, 0, z + 0.003), -0.12, lid=1.95, s=0.2)
    bpy.context.view_layer.update()
    dial(e, zc, rg, hour=10, minute=8, sec=38)
    lantern((-0.25, 0.20, z), 0.28, 4)
    model("seadogs_compass", (0.27, 0.02, z + 0.004), 0.12, rot=(0, 0, -0.5))
    area("soft", (-0.55, -0.45, 1.75), (0, 0, 0.9), 0.55, 5.0, (1, 0.70, 0.42))
    area("moon", (0.9, 1.3, 1.9), (0, 0, 0.9), 0.8, 5, (0.5, 0.7, 1))
    camera((0.075, -0.34, 1.262), (0.0, 0.012, 0.887), 50, dof=0.475, fstop=5.0)


# ---------------------------------------------------------------- h: Captain Wauchope
def scene_h():
    hdri("kloofendal_misty_morning_puresky", 0.95, 250, tint=(1.0, 0.95, 0.9))
    gold = plain("bullion", (0.78, 0.50, 0.14), 0.36, metal=0.85)
    white = (0.62, 0.60, 0.55)
    rig, parts, objs = people.brit((0, 0, 0), 0.62, coat=(0.008, 0.013, 0.042), legs=white, waist=0.98, hatk="cocked", hatc=(0.008, 0.008, 0.010), hair="short02", hairc=(0.13, 0.075, 0.04), pose_name="look_out", age="middle", seed=23, look=0.25, height=0.55, weight=0.42)
    uniform(rig, objs, gold)
    stone = scanned("quay", "white_sandstone_blocks_02", 2.6, tint=(0.52, 0.49, 0.44), bump=0.9)
    cob = scanned("cobbles", "cobblestone_embedded_asphalt", 2.4, tint=(0.62, 0.58, 0.52), bump=1.0)
    box("quayfloor", (0, -4, -0.25), (30, 14, 0.5), cob)
    box("parapet", (0, 1.35, 0.42), (30, 0.55, 0.84), stone, bevel=0.03)
    box("coping", (0, 1.35, 0.90), (30, 0.72, 0.14), stone, bevel=0.03)
    wd = scanned("post", "weathered_planks", 1.2, tint=(0.5, 0.42, 0.34))
    sm = ship.make_ship("furled", brace=0.05, name="moored")
    sm.location, sm.rotation_euler.z = (4, 165, -3.4), 1.05
    s2 = inst(sm, (52, 190, -3.4), 2.2)
    s3 = inst(sm, (-85, 260, -3.4), 0.5)
    s4 = ship.make_ship("full", brace=0.4, name="sailing")
    s4.location, s4.rotation_euler.z = (20, 330, -3.4), 1.9
    sea(120, 14, 0.28, 4, 9, col=(0.02, 0.045, 0.05)).location = (0, 540, -3.4)
    hill = scanned("hill", "grass_ground", 30, tint=(0.40, 0.42, 0.33))
    grid("far", 120, 16, lambda u, v: (-900 + u * 1800, 700 + v * 260, -6 + 62 * v ** 0.8 * (0.5 + 0.28 * math.sin(u * 9 + 1) + 0.2 * math.sin(u * 23))), [hill])
    haze((0, 420, 30), (2200, 760, 120), 0.0022, (0.92, 0.92, 0.93))
    sun(20, 235, 3.2, (1, 0.84, 0.64), 2.0)
    area("fill", (-2.6, -3.2, 2.4), (0, 0, 1.5), 2.5, 34, (0.85, 0.9, 1))
    eye = eyes_at(objs)
    camera((0.34, -1.78, 1.52), (0.05, 0, eye.z - 0.075), 78, dof=(Vector((0.34, -1.78, 1.52)) - eye).length, fstop=3.2)


def uniform(rig, objs, gold):
    """A post-captain's undress coat of the 1820s: two rows of gilt buttons, a pair of bullion epaulettes, laced cuffs, black stock."""
    g = objs["male_elegantsuit01"]
    dg = bpy.context.evaluated_depsgraph_get()
    ev = g.evaluated_get(dg)
    Minv = g.matrix_world.inverted()
    yaw = rig.rotation_euler.z
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
    rt = Vector((math.cos(yaw), math.sin(yaw), 0))
    chest = bone_world(rig, "spine02", tail=True)

    def on_front(x, z):
        o = Vector((rig.location.x, rig.location.y, z)) + rt * x + fwd * 1.0
        ok, p, n, _ = ev.ray_cast(Minv @ o, (Minv.to_3x3() @ -fwd).normalized())
        return (g.matrix_world @ p, (g.matrix_world.to_3x3() @ n).normalized()) if ok else (None, None)
    navy_f = plain("front", (0.010, 0.016, 0.050), 0.85, sheen=0.2)

    def front(u, v):
        x, z = (u - 0.5) * 0.235 * (1 - 0.22 * v), 1.475 - v * 0.46
        p, n = on_front(x, z)
        return tuple(p + fwd * 0.006) if p else tuple(Vector((rig.location.x, rig.location.y, z)) + rt * x + fwd * 0.10)
    pf = grid("closed_front", 20, 36, front, [navy_f])
    sm_ = pf.modifiers.new("s", "SMOOTH")
    sm_.factor, sm_.iterations = 0.5, 12
    pf.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    for k in range(8):
        for s in (-1, 1):
            z = 1.44 - k * 0.058
            p, n = on_front(s * (0.088 - k * 0.0055), z)
            if p:
                b = cyl("btn", p + fwd * 0.021, 0.0105, 0.006, gold, verts=20)
                b.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
    for side, s in (("L", 1), ("R", -1)):
        sh = bone_world(rig, f"upperarm01.{side}", tail=False)
        out = (sh - Vector((rig.location.x, rig.location.y, sh.z)))
        out.z = 0
        out.normalize()
        o = Vector((sh.x, sh.y, sh.z + 0.4)) + out * 0.005
        ok, p, n, _ = ev.ray_cast(Minv @ o, (Minv.to_3x3() @ Vector((0, 0, -1))).normalized())
        top = (g.matrix_world @ p) if ok else sh + Vector((0, 0, 0.05))
        c = top + Vector((0, 0, 0.008))
        side_v = out.cross(Vector((0, 0, 1)))
        inner_ = c - out * 0.075 + Vector((0, 0, 0.018))
        st = grid("strap", 10, 8, lambda u, v: tuple(inner_.lerp(c, u) + side_v * (v - 0.5) * 0.058 + Vector((0, 0, 0.006 * math.sin(v * PI)))), [gold])
        st.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        d = cyl("epaulette", c + out * 0.030 + Vector((0, 0, 0.000)), 0.056, 0.014, gold, verts=40)
        d.rotation_euler = (Vector((0, 0, 1)) + out * 0.30).to_track_quat("Z", "Y").to_euler()
        fr = []
        for i in range(46):
            a = -PI * 0.62 + PI * 1.24 * i / 45
            dr = out * math.cos(a) + side_v * math.sin(a)
            q = c + out * 0.030 + dr * 0.055
            q.z -= 0.016 * max(0, math.cos(a))
            fr.append([q, q + dr * 0.009 + Vector((0, 0, -0.018)), q + dr * 0.010 + Vector((0, 0, -0.062))])
        lines("bullion", fr, 0.0036, gold)
        w0, w1 = bone_world(rig, f"lowerarm02.{side}", tail=True), bone_world(rig, f"lowerarm02.{side}", tail=False)
        ax = (w1 - w0).normalized()
        for k in range(2):
            r_ = ring("cuff", w0 + ax * (0.045 + 0.030 * k), 0.049 + 0.002 * k, 0.0055, gold)
            r_.rotation_euler = ax.to_track_quat("Z", "Y").to_euler()
    nk = bone_world(rig, "neck01", tail=False)
    nt_ = bone_world(rig, "neck01", tail=True)
    ax = (nt_ - nk).normalized()
    st = grid("stock", 40, 6, lambda u, v: tuple(nk + ax * (-0.030 + v * 0.088) + fwd * (0.020 + 0.012 * v) + (rt * math.cos(u * TAU) * (0.074 - 0.006 * v) + fwd * math.sin(u * TAU) * 0.080)), [plain("stock", (0.008, 0.008, 0.01), 0.4)])
    co = grid("collar", 40, 6, lambda u, v: tuple(nk + ax * (-0.045 + v * 0.085) + fwd * 0.012 + (rt * math.cos((0.09 + u * 0.82) * TAU + PI / 2) * 0.090 + fwd * math.sin((0.09 + u * 0.82) * TAU + PI / 2) * 0.094)), [plain("collar", (0.008, 0.013, 0.042), 0.8, sheen=0.3)])
    co.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    # coat tails behind
    hip = bone_world(rig, "spine05", tail=False)
    navy = plain("tails", (0.008, 0.013, 0.042), 0.85, sheen=0.3)
    grid("tails", 24, 16, lambda u, v: tuple(Vector((rig.location.x, rig.location.y, 1.02 - v * 0.52)) + rt * math.sin((u - 0.5) * 2.2) * (0.175 + 0.015 * v) - fwd * (math.cos((u - 0.5) * 2.2) * (0.125 + 0.05 * v) - 0.0)), [navy])


# ---------------------------------------------------------------- i: the Greenwich time ball
def flamsteed(M=Matrix(), timeball=True):
    """Flamsteed House (Wren, 1675-76), river front: brick with stone quoins, the tall Octagon Room, two turrets.
    The 1833 time ball stands on a mast on the eastern turret."""
    brick = scanned("brick", "red_brick", 1.7, tint=(0.66, 0.50, 0.42), bump=0.7)
    stone = scanned("dress", "white_sandstone_blocks_02", 3.0, tint=(0.78, 0.74, 0.66), bump=0.4)
    slate = scanned("slate", "roof_slates_02", 2.5, tint=(0.6, 0.62, 0.66))
    lead = plain("lead", (0.16, 0.17, 0.18), 0.55, metal=0.3)
    white, glass = plain("sash", (0.62, 0.60, 0.55), 0.5), plain("wpane", (0.015, 0.02, 0.025), 0.06)
    P = [box("body", (0, 5, 5.2), (15, 9, 10.4), brick)]
    vs, fs = [], []
    A = [(math.cos(math.radians(22.5 + 45 * k)) * 5.4, math.sin(math.radians(22.5 + 45 * k)) * 5.4 + 1.8) for k in range(8)]
    P.append(mesh("oct", [(x, y, z) for z in (0, 11.4) for x, y in A], [*[(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)], tuple(range(8, 16))], brick, smooth=False))
    P.append(cyl("leads", (0, 1.8, 12.62), 5.35, 0.12, lead, rot=(0, 0, math.radians(22.5)), verts=8, smooth=False))
    for z, h, q in ((4.0, 0.35, 5.55), (11.3, 0.55, 5.8), (12.55, 0.22, 5.65)):
        P.append(cyl("band", (0, 1.8, z), q, h, stone, rot=(0, 0, math.radians(22.5)), verts=8, smooth=False))
    P.append(cyl("parapet", (0, 1.8, 12.0), 5.5, 1.0, brick, rot=(0, 0, math.radians(22.5)), verts=8, smooth=False))
    for k in range(8):
        a, b = Vector((*A[k], 0)), Vector((*A[(k + 1) % 8], 0))
        mid = (a + b) / 2
        n = Vector((mid.x, mid.y - 1.8, 0)).normalized()
        if n.y > 0.3:
            continue
        rz = math.atan2(n.y, n.x) + PI / 2
        for z0, h in ((7.55, 5.4), (2.0, 2.4)):  # the Octagon Room's tall windows over the lower storey
            c = mid + n * 0.04 + Vector((0, 0, z0))
            P.append(box("surround", c, (2.25, 0.18, h + 0.5), stone, rot=(0, 0, rz)))
            P.append(box("glass", c + n * 0.10, (1.7, 0.05, h), glass, rot=(0, 0, rz)))
            t = Vector((-n.y, n.x, 0))
            for i in range(5):
                P.append(box("mullion", c + n * 0.14 + t * (-0.85 + i * 0.425), (0.06, 0.06, h), white, rot=(0, 0, rz)))
            for i in range(int(h / 0.55) + 1):
                P.append(box("glazing", c + n * 0.14 + Vector((0, 0, -h / 2 + i * h / int(h / 0.55))), (1.7, 0.05, 0.05), white, rot=(0, 0, rz)))
        P.append(box("quoin", a + Vector((0, 0, 5.6)), (0.5, 0.5, 11), stone, rot=(0, 0, rz + 0.39)))
    for s in (-1, 1):  # the turrets, with lead caps
        x, y = s * 6.1, 2.4
        P.append(box("turret", (x, y, 7.2), (3.0, 3.0, 14.4), brick))
        for sx in (-1, 1):
            for sy in (-1, 1):
                for q in range(22):
                    P.append(box("quoins", (x + sx * (1.30 if q % 2 else 1.20), y + sy * (1.20 if q % 2 else 1.30), 0.33 + q * 0.62), (0.46 if q % 2 else 0.66, 0.66 if q % 2 else 0.46, 0.60), stone, bevel=0.012))
        for z, w in ((10.6, 3.3), (14.4, 3.5), (14.75, 3.2)):
            P.append(box("cornice", (x, y, z), (w, w, 0.32), stone, bevel=0.05))
        P.append(box("twin", (x, y - 1.52, 12.4), (1.0, 0.1, 1.9), glass))
        P.append(box("twinf", (x, y - 1.50, 12.4), (1.35, 0.1, 2.25), stone))
        P.append(grid("cap", 32, 14, lambda u, v, x=x, y=y: (x + math.cos(u * TAU) * 1.45 * math.cos(v * PI / 2) ** 0.7, y + math.sin(u * TAU) * 1.45 * math.cos(v * PI / 2) ** 0.7, 14.9 + 1.5 * math.sin(v * PI / 2)), [lead]))
    # mast, ball, compass arms and vane on the eastern turret (east is +x's opposite when looking from the river: -x here)
    mx, my = -6.1, 2.4
    wood = plain("mast", (0.55, 0.52, 0.46), 0.5)
    dark = plain("tball", (0.045, 0.014, 0.010), 0.42)
    P.append(cyl("mast", (mx, my, 19.2), 0.13, 7.2, wood, verts=20))
    P.append(cyl("collar", (mx, my, 16.5), 0.5, 0.35, lead))
    if timeball:
        P.append(ball("timeball", (mx, my, 20.4), 0.76, dark, seg=48))
    for k in range(8 if timeball else 0):
        a = k * PI / 8
        P.append(ring("seam", (mx, my, 20.4), 0.763, 0.010, plain("seam", (0.02, 0.008, 0.006), 0.5), rot=(PI / 2, 0, a)))
    for a in (0, PI / 2):
        P.append(rod("arm", (mx - math.cos(a) * 0.75, my - math.sin(a) * 0.75, 22.3), (mx + math.cos(a) * 0.75, my + math.sin(a) * 0.75, 22.3), 0.028, lead))
    P.append(rod("vrod", (mx, my, 22.6), (mx, my, 23.7), 0.03, lead))
    P.append(mesh("vane", [(mx - 0.7, my, 23.35), (mx - 0.15, my, 23.2), (mx + 0.7, my, 23.12), (mx + 0.55, my, 23.35), (mx + 0.7, my, 23.58), (mx - 0.15, my, 23.5)], [(0, 1, 2, 3, 4, 5)], plain("vgold", (0.6, 0.38, 0.1), 0.35, metal=0.8), smooth=False))
    P.append(box("roof", (0, 7, 11.2), (15.6, 7, 0.4), slate))
    for x in (-5, 5):
        P.append(box("chimney", (x, 8, 12.6), (1.8, 1.0, 3.2), brick, bevel=0.03))
        for q in (-0.5, 0, 0.5):
            P.append(cyl("pot", (x + q, 8, 14.5), 0.16, 0.6, plain("pot", (0.4, 0.18, 0.09), 0.8)))
    o = join(P, "flamsteed")
    o.matrix_world = M
    return o


def tree(seed, h=9.0):
    """A broad park tree: trunk, limbs and a cloud of leaf cards."""
    r = random.Random(seed)
    bark, leaf = plain("bark", (0.06, 0.045, 0.03), 0.9), [plain("leaf%d" % i, c, 0.7, sheen=0.2) for i, c in enumerate(((0.045, 0.085, 0.018), (0.07, 0.11, 0.025), (0.03, 0.06, 0.014)))]
    P = [rod("trunk", (0, 0, -0.5), (0.2, 0, h * 0.42), h * 0.035, bark, 8)]
    hubs = []
    for i in range(12):
        a, q = r.uniform(0, TAU), r.uniform(0.1, 0.36) * h
        c = Vector((math.cos(a) * q, math.sin(a) * q, h * r.uniform(0.5, 0.88)))
        hubs.append((c, h * r.uniform(0.13, 0.2)))
        P.append(rod("limb", (0.2, 0, h * 0.38), c, h * 0.012, bark, 5))
    vs, fs, idx = [], [], []
    for c, q in hubs:
        for _ in range(520):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.8))).normalized() * q * r.uniform(0.72, 1.05)
            p0 = c + d
            u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * h * 0.018
            w = u.cross(d).normalized() * h * 0.014
            n = len(vs)
            vs += [p0 - u, p0 + w, p0 + u, p0 - w]
            fs.append((n, n + 1, n + 2, n + 3))
            idx.append(r.randrange(3))
    P.append(mesh("leaves", vs, fs, leaf, idx, smooth=False))
    return join(P, "tree")


def scene_i(timeball=True):
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.85, 120, tint=(1.0, 0.95, 0.87))
    sun(38, 215, 3.8, (1, 0.88, 0.70), 0.8)
    # x east-west (east = -x), +y south, -y north to the river. The camera looks north past the house.
    flamsteed(timeball=timeball)
    grass = scanned("park", "grass_ground", 7, tint=(0.42, 0.50, 0.26), bump=0.6)
    hz = lambda x, y: -0.1 if y > -9 else -0.1 - 45 * (1 - math.exp(-(-9 - y) / 70)) + 1.0 * math.sin(x * 0.03) * min(1, (-9 - y) / 60)
    grid("hill", 90, 130, lambda u, v: ((u - 0.5) * 900, 40 - v * 700, hz((u - 0.5) * 900, 40 - v * 700)), [grass])
    stone = scanned("terrace", "white_sandstone_blocks_02", 2.5, tint=(0.62, 0.58, 0.5))
    box("terrace", (0, -7.0, 0.4), (44, 0.5, 1.3), stone, bevel=0.04)
    T = [tree(s, 13) for s in (1, 2, 3)]
    r = random.Random(4)
    for i in range(330):
        x, y = r.uniform(-330, 330), r.uniform(-240, -40)
        if abs(x + 25) < 34 and y > -330:
            continue
        inst(T[i % 3], (x, y, hz(x, y) - 0.4), r.uniform(0, 6), r.uniform(0.8, 1.35))
    for t_ in T:
        t_.location = (-60 - 20 * T.index(t_), -60, hz(-60, -60))
    # Queen's House and the Royal Hospital with its twin domes
    port, slate, dk = plain("portland", (0.60, 0.57, 0.50), 0.8), plain("slateg", (0.17, 0.19, 0.22), 0.7), windows_mat("hosp", 0.0, (5.2, 7.0), (0.56, 0.53, 0.46))
    z0 = -45
    box("queens", (-25, -245, z0 + 6), (35, 34, 12), windows_mat("qh", 0.0, (5.0, 5.8), (0.66, 0.64, 0.58)))
    box("qpar", (-25, -245, z0 + 12.4), (36, 35, 0.8), port)
    for s in (-1, 1):
        x = -25 + s * 47
        box("range", (x + s * 12, -345, z0 + 9), (30, 90, 18), dk)
        box("range2", (x + s * 10, -400, z0 + 9), (36, 60, 18), dk)
        box("rroof", (x + s * 12, -345, z0 + 18.8), (28, 88, 2), slate)
        cyl("drum", (x, -312, z0 + 25), 6.4, 14, port, verts=40)
        for k in range(16):
            a = TAU * k / 16
            cyl("col", (x + math.cos(a) * 7.4, -312 + math.sin(a) * 7.4, z0 + 25.5), 0.55, 11, port, verts=10)
        cyl("entab", (x, -312, z0 + 31.8), 8.2, 1.6, port, verts=40)
        ball("dome", (x, -312, z0 + 33), 6.4, slate, scale=(1, 1, 1.15), seg=40)
        cyl("lant", (x, -312, z0 + 42), 1.3, 4.5, port, verts=16)
        cyl("spirelet", (x, -312, z0 + 45.6), 1.2, 2.8, slate, verts=16, r2=0.05)
    # town roofs, river, ships, the Isle of Dogs beyond
    hs = [windows_mat(f"h{i}", 0.0, (2.6, 3.2), c) for i, c in enumerate(((0.26, 0.15, 0.10), (0.34, 0.27, 0.19), (0.20, 0.13, 0.10)))]
    for i in range(330):
        x, y = r.uniform(-520, 520), r.uniform(-428, -262)
        if abs(x + 25) < 105:
            continue
        w, d, h = r.uniform(7, 14), r.uniform(7, 12), r.uniform(6, 11)
        box("house", (x, y, z0 + h / 2), (w, d, h), hs[i % 3])
        mesh("gable", [(x - w / 2, y - d / 2, z0 + h), (x + w / 2, y - d / 2, z0 + h), (x + w / 2, y + d / 2, z0 + h), (x - w / 2, y + d / 2, z0 + h), (x - w / 2, y, z0 + h + 3.4), (x + w / 2, y, z0 + h + 3.4)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], plain("tiles", (0.24, 0.12, 0.08), 0.85) if i % 3 else slate, smooth=False)
    river = sea(160, 12, 0.22, 4, 12, col=(0.045, 0.055, 0.045), rough=0.12)
    river.location = (0, -440 - 960, z0 - 0.3)
    river.scale.y = 1.0
    grid("dogs", 60, 8, lambda u, v: (-1600 + u * 3200, -960 - v * 1500, z0 + 1.5 + 1.2 * math.sin(u * 40)), [scanned("marsh", "grass_ground", 40, tint=(0.44, 0.47, 0.30))])
    a = ship.make_ship("furled", brace=0.05, name="anchored")
    a.location, a.rotation_euler.z = (-34, -505, z0), 1.45
    b = ship.make_ship("full", brace=0.35, name="under_way")
    b.location, b.rotation_euler.z = (28, -590, z0), -1.35
    for x, y, yaw, o in ((-190, -820, 1.7, a), (120, -745, 1.5, a), (215, -860, -1.6, b), (-20, -900, 1.6, a), (-290, -760, 1.4, a), (310, -770, 1.6, a), (-120, -905, -1.4, b), (70, -915, 1.5, a)):
        inst(o, (x, y + 165, z0), yaw, r.uniform(0.7, 0.95))
    haze((0, -900, 30), (4000, 1900, 170), 0.00036, (0.86, 0.87, 0.88))
    camera((-12.0, 13.6, 22.2), (-7.0, 2.4, 19.6), 44)


# ---------------------------------------------------------------- j: 31 December 1907
def scene_j():
    world((0.010, 0.013, 0.026), 1.0)
    H = 70.0  # the parapet above the street; the real one was about 110 m, lowered so the crowd reads on a phone
    stone = scanned("terracotta", "white_sandstone_blocks_02", 3.0, tint=(0.70, 0.62, 0.50), bump=0.5)
    iron, wood = plain("iron", (0.05, 0.048, 0.045), 0.5, metal=0.7), scanned("staves", "weathered_planks", 0.6, tint=(0.55, 0.42, 0.3))
    pole = plain("pole", (0.62, 0.58, 0.5), 0.45)
    # the ball: 5 ft across, iron ribs and wood, a hundred 25-watt bulbs
    c, rb = Vector((0, 0, H + 13.5)), 0.76
    cyl("flagpole", (0, 0, H + 11), 0.16, 24, pole, verts=24)
    ball("truck", (0, 0, H + 23.1), 0.24, plain("gilt", (0.7, 0.45, 0.15), 0.3, metal=0.9))
    ball("shell", c, rb * 0.90, wood, seg=40)
    for k in range(10):
        ring("rib", c, rb, 0.017, iron, rot=(PI / 2, 0, k * PI / 10))
    for k in range(1, 8):
        z = -rb + 2 * rb * k / 8
        ring("hoop", c + Vector((0, 0, z)), (rb * rb - z * z) ** 0.5, 0.013, iron)
    bulb = glow("bulb", (1.0, 0.56, 0.20), 34)
    brass, ga = plain("sock", (0.5, 0.33, 0.12), 0.35, metal=0.9), PI * (3 - 5 ** 0.5)
    for i in range(100):
        z = 1 - 2 * (i + 0.5) / 100
        n = Vector(((1 - z * z) ** 0.5 * math.cos(ga * i), (1 - z * z) ** 0.5 * math.sin(ga * i), z))
        o = cyl("socket", c + n * (rb + 0.02), 0.016, 0.05, brass, verts=10)
        o.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        ball("bulb", c + n * (rb + 0.075), 0.033, bulb, scale=(1, 1, 1), seg=10)
    point("ballglow", c + Vector((0, 0, -1.3)), 420, (1, 0.6, 0.26), 0.6)
    for a in (0.4, 2.5, 4.6):
        lines("tackle", [[c + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.6)), (math.cos(a) * 0.2, math.sin(a) * 0.2, H + 22)], sagged(c + Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, -0.66)), (math.cos(a) * 2.4, math.sin(a) * 2.4, H + 1.2), 0.3)], 0.014, plain("hemp", (0.3, 0.22, 0.13), 0.9))
    # tower top: roof, parapet with balusters, corner turrets, cornice, the shaft down to the street
    X, Y = 5.2, 11
    box("roof", (0, 0, H - 0.3), (2 * X, 2 * Y, 0.6), scanned("gravel", "asphalt_02", 3, tint=(0.9, 0.85, 0.8)))
    for s in (-1, 1):
        box("par", (s * X, 0, H + 1.45), (0.5, 2 * Y, 0.28), stone, bevel=0.04)
        box("par", (0, s * Y, H + 1.45), (2 * X, 0.5, 0.28), stone, bevel=0.04)
        box("pbase", (s * X, 0, H + 0.2), (0.55, 2 * Y, 0.4), stone, bevel=0.04)
        box("pbase", (0, s * Y, H + 0.2), (2 * X, 0.55, 0.4), stone, bevel=0.04)
        for i in range(36):
            cyl("bal", (s * X, -Y + 0.6 + i * 0.6, H + 0.86), 0.12, 0.95, stone, verts=12, r2=0.09)
        for i in range(17):
            cyl("bal", (-X + 0.55 + i * 0.6, s * Y, H + 0.86), 0.12, 0.95, stone, verts=12, r2=0.09)
        for t in (-1, 1):
            cyl("finial", (s * X, t * Y, H + 1.4), 0.55, 2.8, stone, verts=8, smooth=False)
            cyl("fincap", (s * X, t * Y, H + 3.5), 0.68, 1.5, stone, verts=8, r2=0.05, smooth=False)
    box("cornice", (0, 0, H - 0.9), (2 * X + 2.2, 2 * Y + 2.2, 0.6), stone, bevel=0.1)
    box("frieze", (0, 0, H - 1.9), (2 * X + 1.0, 2 * Y + 1.0, 1.5), stone, bevel=0.05)
    box("shaft", (0, 0, H / 2 - 1.5), (2 * X, 2 * Y, H - 3), windows_mat("times", 0.55, (2.1, 3.9), (0.34, 0.28, 0.21), strength=3.5, frac=0.5))
    # six men on the roof lower the ball by hand
    C = people.cast("m07a", "m07b", "m07c", "m07d", "f07a", "f07b")
    for i in range(6):
        a = 0.5 + i * 1.02
        x, y = math.cos(a) * 2.6, math.sin(a) * 3.4
        inst(C[("m07b", "m07d")[i % 2]], (x, y, H), math.atan2(x, -y) + PI)
    # the square: two avenues meeting, buildings with lit windows, gas and electric lamps, a dense crowd
    asph = scanned("paving", "asphalt_02", 7, tint=(0.75, 0.68, 0.60), rough=0.35)
    box("square", (0, 250, -0.2), (900, 1100, 0.4), asph)
    r = random.Random(3)
    for side in (-1, 1):
        y = -90.0
        i = 0
        while y < 620:
            w = r.uniform(12, 26)
            h = r.choice((16, 20, 24, 30, 38, 46))
            xx = side * (33 + 0.05 * y + 13)
            box("block", (xx, y + w / 2, h / 2), (26, w - 0.4, h), windows_mat(f"bl{side}{i}", r.uniform(0.3, 0.75), (r.uniform(1.8, 2.6), r.uniform(3.4, 4.0)), r.choice(((0.16, 0.08, 0.055), (0.22, 0.19, 0.15), (0.12, 0.09, 0.075))), strength=4.5, seed=i * 3.1))
            box("corn", (xx, y + w / 2, h), (27.4, w, 0.9), plain("tin", (0.13, 0.11, 0.09), 0.8))
            box("shop", (xx - side * 13.1, y + w / 2, 2.3), (0.3, w * 0.84, 3.0), glow(f"shop{side}{i}", (1, r.uniform(0.55, 0.72), 0.28), r.uniform(1.5, 5)))
            y += w
            i += 1
    for i in range(46):
        s = -1 if i % 2 else 1
        y = -70 + (i // 2) * 16
        x = s * (28 + 0.05 * y)
        cyl("post", (x, y, 2.6), 0.10, 5.2, iron, verts=8)
        ball("globe", (x, y, 5.5), 0.42, glow("globe", (1, 0.74, 0.42), 40), seg=16)
        point("lampl", (x, y, 5.3), 4200, (1, 0.68, 0.36), 0.4)
    names = list(C)
    for i in range(22000):
        y = r.uniform(11, 560)
        x = r.uniform(-1, 1) * (30 + 0.05 * y)
        if abs(x) < X + 1 and abs(y) < Y + 1:
            continue
        inst(C[names[r.randrange(6)]], (x, y, 0), math.atan2(x, -y) + PI + r.uniform(-0.4, 0.4), r.uniform(0.93, 1.05))
    for x, y in ((-9, 62), (9, 118), (-9, 172)):  # streetcars stopped in the crowd
        box("car", (x, y, 1.9), (2.5, 11, 2.7), windows_mat("car%d" % y, 1.0, (1.2, 2.4), (0.17, 0.05, 0.025), strength=7, frac=0.75))
        box("carroof", (x, y, 3.45), (2.1, 10, 0.5), plain("carr", (0.25, 0.2, 0.14), 0.7), bevel=0.15)
    haze((0, 260, 30), (900, 1100, 80), 0.0009, (1.0, 0.80, 0.60), 0.2)
    sun(72, 200, 1.4, (1, 0.76, 0.52), 12)
    area("moonfill", (-30, -40, H + 45), (0, 0, H + 8), 25, 9000, (0.5, 0.62, 1))
    camera((1.5, -7.0, H + 21.3), (0.55, 1.0, H + 13.7), 54, dof=12.0, fstop=9)


# ---------------------------------------------------------------- k: a giant potato
def scene_k():
    world((0.007, 0.011, 0.028), 1.0)
    # the potato: russet skin with eyes and scurf, lit warm from inside, hung from a crane
    skin = bpy.data.materials.new("russet")
    skin.use_nodes = True
    nt, b = nodes_of(skin)
    co = nt.nodes.new("ShaderNodeTexCoord")

    def noise(sc, det, ro=0.6):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = sc, det, ro
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        return n.outputs["Fac"]
    rp = nt.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.32, (0.10, 0.036, 0.013, 1)
    e[1].position, e[1].color = 0.70, (0.46, 0.215, 0.080, 1)
    x = e.new(0.5)
    x.color = (0.29, 0.120, 0.042, 1)
    nt.links.new(noise(4.5, 14, 0.72), rp.inputs[0])
    at, mx = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeVectorMath")
    at.attribute_name, mx.operation = "eye", "SCALE"  # the skin darkens in the eyes
    nt.links.new(rp.outputs[0], mx.inputs[0])
    nt.links.new(at.outputs["Fac"], mx.inputs["Scale"])
    nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.78
    b.inputs["Subsurface Weight"].default_value = 0.12
    b.inputs["Subsurface Scale"].default_value = 0.2
    nt.links.new(mx.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.42
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.05
    nt.links.new(noise(11, 14, 0.75), bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    r = random.Random(8)
    eyes = [Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() for _ in range(17)]
    eyes += [Vector((-0.2, -0.95, 0.25)).normalized(), Vector((0.55, -0.8, -0.2)).normalized(), Vector((-0.65, -0.72, -0.25)).normalized()]
    eyes += [Vector(q).normalized() for q in ((0.15, -0.9, -0.42), (-0.32, -0.8, -0.55), (0.72, -0.62, 0.12), (-0.82, -0.5, 0.12), (0.40, -0.7, -0.75), (0.28, -0.95, 0.30))]
    ph = [r.uniform(0, 6) for _ in range(6)]

    def pt(u, v):
        a, t = u * TAU, (v - 0.5) * PI
        n = Vector((math.sin(t), math.cos(t) * math.cos(a), math.cos(t) * math.sin(a)))
        q = 1 + 0.05 * math.sin(n.x * 3 + ph[0]) + 0.045 * math.sin(n.y * 4 + ph[1] + n.x * 2) + 0.035 * math.sin(n.z * 4 + ph[2])
        for k in eyes:
            d = (n - k).length
            q -= 0.075 * math.exp(-(d / 0.070) ** 2) - 0.034 * math.exp(-((d - 0.14) / 0.050) ** 2)
        return Vector((n.x * 2.75 * q + 0.10 * n.y, n.y * 1.55 * q, n.z * 1.62 * q + 0.16 * n.x * n.x))
    P = grid("potato", 220, 140, pt, [skin])
    A = P.data.attributes.new("eye", "FLOAT", "POINT")
    for i, v in enumerate(P.data.vertices):
        n = Vector((v.co.x / 2.75, v.co.y / 1.55, v.co.z / 1.62)).normalized()
        A.data[i].value = 1 - 0.80 * max(math.exp(-((n - k).length / 0.065) ** 2) for k in eyes)
    P.scale = (1.3, 1.3, 1.3)
    P.location, P.rotation_euler = (0, 0, 10.4), (0.10, -0.20, 0.22)
    steel, yellow = plain("cable", (0.10, 0.10, 0.11), 0.4, metal=0.9), plain("craney", (0.62, 0.36, 0.03), 0.45)
    hook = Vector((0, 0, 15.6))
    ropes = []
    for x_, y_ in ((-1.95, -1.2), (-1.95, 1.2), (1.95, -1.2), (1.95, 1.2)):
        ropes.append([hook, (x_, y_, 11.35 + (0.0 if x_ < 0 else 0.1))])
    ropes.append([hook, hook + Vector((0, 0, 24))])
    lines("slings", ropes, 0.045, steel)
    ball("hookblock", hook, 0.32, yellow, scale=(0.7, 0.5, 1.2))
    for xx in (-1.45, 1.45):  # webbing round the potato
        pts = []
        for i in range(61):
            a = TAU * i / 60
            best = pt((a / TAU) % 1, 0.5 + math.asin(max(-1, min(1, xx / 2.85))) / PI)
            pts.append(P.matrix_basis @ (best * 1.012))
        lines("strap", [pts], 0.05, plain("web", (0.02, 0.02, 0.022), 0.7))
    # crane: a lattice boom rising from the right
    A, B = Vector((26, 30, 1.5)), Vector((0, 0, 40))
    ax = (B - A).normalized()
    sx = ax.cross(Vector((0, 0, 1))).normalized()
    sy = sx.cross(ax)
    cs = [(sx * i + sy * j) * 0.75 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    n = 28
    seg = [[A + q, B + q * 0.6] for q in cs]
    for k in range(n):
        for m in range(4):
            seg.append([(A + cs[m]).lerp(B + cs[m] * 0.6, k / n), (A + cs[(m + 1) % 4]).lerp(B + cs[(m + 1) % 4] * 0.6, (k + 1) / n)])
    lines("boom", seg, 0.075, yellow)
    box("cab", (27, 31, 1.8), (4.5, 6, 3.6), yellow, bevel=0.2)
    # a small downtown square: brick fronts, string lights, bare trees, a little snow
    snow = scanned("snow", "snow_02", 4, tint=(0.62, 0.66, 0.74), bump=0.8)
    box("ground", (0, 30, -0.2), (200, 200, 0.4), snow)
    y = -28.0
    fronts = [("red_brick", (0.62, 0.42, 0.36)), ("white_sandstone_blocks_02", (0.55, 0.48, 0.40)), ("red_brick", (0.45, 0.34, 0.30))]
    x_ = -44.0
    i = 0
    warm = [glow(f"wf{k}", (1, 0.62 + 0.1 * k, 0.26 + 0.1 * k), 3.2 + k) for k in range(3)]
    tin = plain("corn", (0.20, 0.17, 0.14), 0.7)
    sashw = plain("sashk", (0.32, 0.30, 0.27), 0.6)
    while x_ < 44:
        w, h = r.uniform(8.5, 13), r.choice((8.5, 11.5, 12.5, 15))
        nm, tn = fronts[i % 3]
        box("front", (x_ + w / 2, 44, h / 2), (w - 0.15, 12, h), scanned(f"fr{i}", nm, 2.2, tint=tn, bump=0.6))
        box("corn", (x_ + w / 2, 37.7, h - 0.4), (w - 0.1, 0.9, 0.7), tin, bevel=0.08)
        box("snowcap", (x_ + w / 2, 44, h + 0.12), (w, 12.4, 0.25), snow, bevel=0.1)
        box("shopf", (x_ + w / 2, 37.92, 1.75), (w * 0.82, 0.1, 2.5), warm[i % 3])
        for k in range(5):
            box("smull", (x_ + w * 0.09 + w * 0.82 * k / 4, 37.8, 1.75), (0.14, 0.14, 2.6), tin)
        aw = grid("awning", 1, 6, lambda u, v, x_=x_, w=w: (x_ + w * 0.06 + u * w * 0.88, 37.9 - v * 1.5, 3.7 - v * 0.75), [plain(f"aw{i % 3}", ((0.12, 0.02, 0.02), (0.015, 0.05, 0.035), (0.02, 0.03, 0.08))[i % 3], 0.8)])
        f = 1
        while 3.6 + f * 3.0 < h:
            m = int(w // 2.3)
            for k in range(m):
                cx = x_ + w * (k + 0.5) / m
                box("wsur", (cx, 37.98, 2.9 + f * 3.0), (1.25, 0.12, 2.0), sashw)
                box("wgl", (cx, 37.90, 2.9 + f * 3.0), (0.98, 0.06, 1.72), warm[(i + k) % 3] if r.random() < 0.42 else plain("dkgl", (0.01, 0.013, 0.02), 0.08))
                box("wbar", (cx, 37.85, 2.9 + f * 3.0), (1.0, 0.05, 0.07), sashw)
            f += 1
        x_ += w
        i += 1
    bulbs, wires = [], []
    gb = glow("string", (1, 0.68, 0.32), 32)
    for k in range(7):
        a, b_ = Vector((-26, 7 + k * 4.4, 7.6)), Vector((26, 9 + k * 4.4, 7.6))
        q = sagged(a, b_, 1.3, 46)
        wires.append(q)
        for j_ in range(1, 46):
            ball("sb", q[j_] - Vector((0, 0, 0.09)), 0.055, gb, seg=8)
        for q0 in (a, b_):
            cyl("sp", (q0.x, q0.y, 3.8), 0.07, 7.7, tin, verts=8)
    lines("wires", wires, 0.012, tin)
    for k in range(12):
        point("sl", (-20 + (k % 4) * 13, -6 + (k // 4) * 13, 6.0), 1500, (1, 0.66, 0.34), 1.5)
    C = people.cast("now1", "now2", "now3", "now4")
    ns = list(C)
    for m in {m for o in C.values() for m in o.data.materials}:  # coats differ from person to person
        nt_, b_ = nodes_of(m)
        c0 = b_.inputs["Base Color"]
        if c0.is_linked or max(c0.default_value[:3]) - min(c0.default_value[:3]) < 0.06:
            continue
        oi, wn, hs = nt_.nodes.new("ShaderNodeObjectInfo"), nt_.nodes.new("ShaderNodeTexWhiteNoise"), nt_.nodes.new("ShaderNodeHueSaturation")
        wn.noise_dimensions = "1D"
        hs.inputs["Color"].default_value = c0.default_value[:]
        hs.inputs["Saturation"].default_value = 0.6
        vm = nt_.nodes.new("ShaderNodeMapRange")
        vm.inputs["To Min"].default_value, vm.inputs["To Max"].default_value = 0.12, 0.9
        nt_.links.new(oi.outputs["Random"], hs.inputs["Hue"])
        nt_.links.new(oi.outputs["Random"], wn.inputs["W"])
        nt_.links.new(wn.outputs["Value"], vm.inputs[0])
        nt_.links.new(vm.outputs[0], hs.inputs["Value"])
        nt_.links.new(hs.outputs[0], c0)
    for k in range(900):
        x0, y0 = r.uniform(-24, 24), r.uniform(-9.5, 33)
        if y0 < -7 and abs(x0 - 1) < 0.9:
            continue
        inst(C[ns[r.randrange(4)]], (x0, y0, 0), math.atan2(x0, -y0) + PI + r.uniform(-0.3, 0.3), r.uniform(0.9, 1.05))
    fl = []
    for k in range(700):
        fl.append(Vector((r.uniform(-12, 12), r.uniform(-9, 20), r.uniform(0, 26))))
    sf = plain("flake", (0.8, 0.85, 0.95), 0.9, emit=0.25)
    mesh("flakes", [q + Vector(d) * 0.028 for q in fl for d in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1))], [tuple(range(4 * k, 4 * k + 4)) for k in range(len(fl))], sf, smooth=False)
    spot("beam1", (-15, -9, 1.0), (0, 0, 10.6), 5200, (1, 0.80, 0.54), 26, 0.6, 0.5)
    spot("beam2", (14, -11, 1.0), (0.4, 0, 10.2), 3000, (0.72, 0.82, 1), 26, 0.6, 0.5)
    spot("beam3", (3, 20, 2.0), (0, 0, 10.8), 13000, (0.6, 0.72, 1), 30, 0.6, 0.5)
    haze((0, 12, 13), (110, 80, 27), 0.0045, (0.85, 0.88, 1), 0.3)
    camera((1.0, -15.5, 1.75), (0, 2, 8.4), 36)


if __name__ != "__main__":
    pass
elif args.scene == "bake":
    people.bake()
    people.bake(people.CASTAWAYS, people.LIB2)
elif args.scene == "bake_castaways":
    people.bake(people.CASTAWAYS, people.LIB2)
elif args.scene == "lineup":
    hdri("kloofendal_48d_partly_cloudy_puresky", 1.0, 60)
    for i_, o_ in enumerate(people.cast(*people.CAST).values()):
        inst(o_, ((i_ % 6) * 1.1 - 2.75, (i_ // 6) * 0.1, -(i_ // 6) * 2.3))
    camera((0, -16, -3), (0, 0, -2.6), 52)
    finish()
else:
    globals()["scene_" + args.scene]()
    finish()
