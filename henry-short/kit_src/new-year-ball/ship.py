"""A three-masted East Indiaman of about 1,400 tons, modelled from the Arniston's figures: 176 ft 3 in (53.7 m) long,
43 ft 3 in (13.2 m) beam, launched 1794. Two rows of painted ports, stern galleries, full rig. Bow at +y, waterline z=0."""
import math
import random

import bpy
from kit import TAU, ball, box, cyl, grid, join, lines, link, mesh, nodes_of, plain, rod, sagged, scanned
from mathutils import Matrix, Vector

LEN, BEAM = 53.7, 13.2
MASTS = {"fore": (16.5, 0.92), "main": (0.0, 1.0), "mizzen": (-15.5, 0.76)}


def smooth(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def rail(t):  # height of the rail along the ship, t 0 stern .. 1 stem
    return 7.6 + 2.6 * max(0.0, 0.42 - t) ** 1.6 / 0.25 + 1.5 * max(0.0, t - 0.6) ** 1.7 / 0.21


def half(t, z):  # half-breadth
    zz = min(1.0, max(0.0, (z + 6) / 6.0))
    fill = zz ** (0.35 + 1.3 * smooth(0.6, 1.0, t) + 0.8 * smooth(0.35, 0.0, t))
    bow = (1 - max(0.0, (t - 0.70) / 0.30) ** (2.3 + 0.12 * max(0, z))) if t > 0.70 else 1
    stern = 0.74 + 0.26 * smooth(0.0, 0.34, t)
    tumble = 1 - 0.10 * smooth(1.5, 9.0, z)
    return BEAM / 2 * max(0.0, bow) ** 0.75 * stern * fill * tumble + 0.05


def along(t, z):
    return -LEN / 2 + LEN * t + smooth(0.75, 1, t) * max(0, z) * 0.10 - smooth(0.12, 0, t) * max(0, z - 2.5) * 0.28


def hull_mat(kind):
    m = bpy.data.materials.new("hull_" + kind)
    m.use_fake_user = True
    m.use_nodes = True
    nt, b = nodes_of(m)
    col = {"black": (0.012, 0.011, 0.010), "band": (0.50, 0.30, 0.085), "copper": (0.10, 0.16, 0.12), "inner": (0.34, 0.09, 0.05)}[kind]
    b.inputs["Roughness"].default_value = 0.42
    co, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.4, 0.4, 3.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.5, 9
    nt.links.new(co.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*[c * 0.45 for c in col], 1)
    mx.inputs[7].default_value = (*[min(1, c * 1.5) for c in col], 1)
    nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    # plank seams: a sharp groove every 28 cm of height
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    a = nt.nodes.new("ShaderNodeMath")
    a.operation, a.inputs[1].default_value = "MULTIPLY", 1 / 0.28
    nt.links.new(sep.outputs[2], a.inputs[0])
    f = nt.nodes.new("ShaderNodeMath")
    f.operation = "PINGPONG"
    f.inputs[1].default_value = 0.5
    nt.links.new(a.outputs[0], f.inputs[0])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Max"].default_value = 0.09
    nt.links.new(f.outputs[0], r.inputs[0])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.03
    nt.links.new(r.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def sail_mat(storm=False):
    """Flax canvas: vertical cloths with seams, stains, light shining through."""
    m = bpy.data.materials.new("sail")
    m.use_fake_user = True
    m.use_nodes = True
    nt, b = nodes_of(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    base = (0.36, 0.33, 0.27) if storm else (0.68, 0.60, 0.46)
    co, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["UV"], sep.inputs[0])

    def math_(kind, a, c):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        n.inputs[1].default_value = c
        nt.links.new(a, n.inputs[0])
        return n.outputs[0]

    seam = math_("LESS_THAN", math_("FRACT", math_("MULTIPLY", sep.outputs[0], 22), 0), 0.07)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.6, 8
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*[c * 0.72 for c in base], 1)
    mx.inputs[7].default_value = (*[min(1, c * 1.22) for c in base], 1)
    nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
    m2 = nt.nodes.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    m2.inputs[7].default_value = (*[c * 0.55 for c in base], 1)
    nt.links.new(seam, m2.inputs["Factor"])
    nt.links.new(mx.outputs[2], m2.inputs[6])
    nt.links.new(m2.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    tr, mix = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(m2.outputs[2], tr.inputs[0])
    mix.inputs[0].default_value = 0.38
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def ensign_mat():
    """The Red Ensign with the 1801 Union in the canton, drawn here pixel by pixel."""
    W, H = 240, 120
    red, blue, white = (0.45, 0.012, 0.015), (0.01, 0.02, 0.13), (0.75, 0.73, 0.68)
    px = []
    for j in range(H):
        for i in range(W):
            c = red
            if i < 120 and j >= 60:
                x, y = i - 60, (j - 60) - 30
                d1, d2 = abs(y - x / 2) * 0.894, abs(y + x / 2) * 0.894
                c = blue
                if min(d1, d2) < 6:
                    c = white
                if min(d1, d2) < 2:
                    c = red
                if abs(x) < 10 or abs(y) < 10:
                    c = white
                if abs(x) < 6 or abs(y) < 6:
                    c = red
            px += [*c, 1.0]
    im = bpy.data.images.new("ensign", W, H, float_buffer=True)
    im.pixels = px
    im.pack()
    m = bpy.data.materials.new("ensign")
    m.use_fake_user = True
    m.use_nodes = True
    nt, b = nodes_of(m)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = im
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    return m


def _build(sails="full", brace=0.35, wind=1.0, seed=1, ensign=True, name="ship", lit=False, fph=0.0, sph=0.0, split=None):
    """sails: full, reefed (storm canvas, some blown out) or furled. brace: yard angle in radians."""
    R = random.Random(seed)
    black, band, copper, inner = [hull_mat(k) for k in ("black", "band", "copper", "inner")]
    deckm = scanned("deck", "wood_floor_deck", 2.4, tint=(0.95, 0.85, 0.7))
    spar = scanned("spar", "weathered_planks", 2.6, tint=(0.62, 0.40, 0.22), rough=0.55, bump=0.25)
    teak = scanned("teak", "weathered_planks", 0.9, tint=(0.60, 0.44, 0.29), bump=0.5)
    dark = plain("tarred", (0.02, 0.017, 0.014), 0.6)
    white = plain("shipwhite", (0.62, 0.58, 0.48), 0.5)
    gilt = plain("gilt", (0.62, 0.38, 0.10), 0.35, metal=0.6)
    glass = plain("shipglass", (0.02, 0.03, 0.035), 0.08, emit=2.5 if lit else 0.0, ecol=(1, 0.55, 0.2))
    rope, sm = plain("rope", (0.035, 0.026, 0.018), 0.9), sail_mat(sails == "reefed")
    P = []

    # hull sides, both boards
    levels = [-6, -5, -3.6, -2.2, -1.0, 0.0, 0.5]

    def zs(t):
        r = rail(t)
        k = r - 7.6
        return levels + [1.6 + k * 0.35, 2.25 + k * 0.4, 3.25 + k * 0.45, 3.9 + k * 0.5, 4.6 + k * 0.6, 5.55 + k * 0.7, 6.3 + k * 0.85, 7.1 + k * 0.95, r]
    n = 15
    colour = [2, 2, 2, 2, 2, 2, 0, 0, 1, 0, 0, 1, 0, 0, 0]
    for s in (1, -1):
        def f(u, v, s=s):
            j = round(v * n)
            z = zs(u)[j]
            return (s * half(u, z), along(u, z), z)
        o = grid("side", 90, n, f, [black, band, copper], matf=lambda u, v: colour[int(v * n)])
        if s < 0:
            o.data.flip_normals()
        P.append(o)
        P.append(grid("bulwark", 80, 1, lambda u, v, s=s: (s * (half(0.01 + u * 0.975, rail(0.01 + u * 0.975)) - 0.22), along(0.01 + u * 0.975, rail(0.01 + u * 0.975)), rail(0.01 + u * 0.975) - v * 1.45), [inner]))
        P.append(grid("caprail", 80, 1, lambda u, v, s=s: (s * (half(u, rail(u)) + 0.08 - 0.36 * v), along(u, rail(u)), rail(u) + 0.02), [dark]))
        # mouldings (wales)
        for dz, w_ in ((1.45, 0.13), (4.25, 0.08), (6.35, 0.07)):
            pts = []
            for i in range(61):
                t = i / 60
                k = rail(t) - 7.6
                z = dz + k * (0.33 if dz < 2 else 0.55 if dz < 5 else 0.86)
                pts.append((s * (half(t, z) + 0.03), along(t, z), z))
            P.append(lines("wale", [pts], w_, black if dz < 6 else gilt))
        # gun ports
        for row, (z0, kk, cnt, t0, t1) in enumerate(((2.75, 0.42, 13, 0.13, 0.86), (5.08, 0.65, 13, 0.10, 0.88))):
            for i in range(cnt):
                t = t0 + (t1 - t0) * i / (cnt - 1) + row * 0.012
                k = rail(t) - 7.6
                z = z0 + k * kk
                x, y = half(t, z), along(t, z)
                yaw = math.atan2(half(t + 0.01, z) - half(t - 0.01, z), along(t + 0.01, z) - along(t - 0.01, z))
                P.append(box("port", (s * (x + 0.02), y, z), (0.13, 0.92, 0.80), black, rot=(0, 0, -s * yaw), bevel=0.02))
                P.append(box("portsill", (s * (x + 0.015), y, z + 0.47), (0.17, 1.02, 0.07), black, rot=(0, 0, -s * yaw)))
        # channels and quarter gallery
        for mk, (my, ms) in MASTS.items():
            t = (my - 1.6 + LEN / 2) / LEN
            z = 6.35 + (rail(t) - 7.6) * 0.86
            P.append(box("channel", (s * (half(t, z) + 0.35), my - 2.0, z), (0.8, 6.2 * ms, 0.14), black))
        for zq, h in ((5.0, 1.5), (7.5, 1.7)):
            q = box("qgal", (s * (half(0.03, zq) + 0.30), along(0.03, zq) + 0.6, zq + 0.8), (1.0, 3.4, h), black, bevel=0.25)
            P.append(q)
            for i in range(3):
                P.append(box("qwin", (s * (half(0.03, zq) + 0.80), along(0.03, zq) - 0.4 + i * 0.95, zq + 0.85), (0.08, 0.62, h * 0.6), glass, bevel=0.04))
                P.append(box("qframe", (s * (half(0.03, zq) + 0.79), along(0.03, zq) - 0.4 + i * 0.95, zq + 0.85), (0.06, 0.78, h * 0.72), white, bevel=0.04))
            P.append(box("qmould", (s * (half(0.03, zq) + 0.32), along(0.03, zq) + 0.6, zq + 0.8 + h / 2), (1.15, 3.6, 0.12), gilt))

    # deck, following the sheer
    P.append(grid("deck", 60, 6, lambda u, v: ((v * 2 - 1) * (half(0.012 + u * 0.97, rail(u) - 1.4) - 0.15), along(0.012 + u * 0.97, rail(0.012 + u * 0.97) - 1.4), rail(0.012 + u * 0.97) - 1.4 + 0.12 * (1 - (v * 2 - 1) ** 2)), [deckm]))
    # stern: transom, windows, taffrail, lantern
    ztop = rail(0) + 0.5
    P.append(grid("transom", 12, 14, lambda u, v: ((u * 2 - 1) * half(0, 1.0 + v * (ztop - 1.0)), along(0, 1.0 + v * (ztop - 1.0)) - 0.02, 1.0 + v * (ztop - 1.0)), [black]))
    for zq, cnt in ((5.75, 7), (8.3, 7)):
        hw = half(0, zq) - 0.7
        for i in range(cnt):
            x = -hw + 2 * hw * i / (cnt - 1)
            y = along(0, zq) - 0.05
            P.append(box("swin", (x, y - 0.03, zq), (0.86, 0.10, 1.12), white, rot=(-0.27, 0, 0), bevel=0.03))
            for a in (-1, 1):
                for b in (-1, 0, 1):
                    P.append(box("pane", (x + a * 0.19, y - 0.09 - b * 0.09, zq + b * 0.33), (0.32, 0.05, 0.28), glass, rot=(-0.27, 0, 0)))
        for dz in (-0.85, 0.85):
            P.append(box("smould", (0, along(0, zq + dz) - 0.08, zq + dz), (2 * hw + 1.9, 0.16, 0.15), gilt))
    P.append(cyl("sternlamp", (0, along(0, ztop) - 0.35, ztop + 0.75), 0.28, 0.75, glass, verts=8, r2=0.36))
    P.append(cyl("lampcap", (0, along(0, ztop) - 0.35, ztop + 1.25), 0.40, 0.3, gilt, verts=8, r2=0.04))
    P.append(box("rudder", (0, along(0, 0) - 0.7, -1.5), (0.35, 1.5, 7.5), black))
    # bow: stem, head rails, figurehead, bowsprit
    tip = along(1, rail(1))
    P.append(mesh("stem", [(sx * 0.2, y, z) for sx in (1, -1) for y, z in ((LEN / 2 - 1.4, -6), (LEN / 2 + 0.6, 0), (LEN / 2 + 1.4, 3), (LEN / 2 + 3.6, 5.9), (LEN / 2 + 3.3, 6.8), (LEN / 2 - 0.4, 6.4))],
                  [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6), *[(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)]], black, smooth=False))
    for s in (1, -1):
        for dz in (0, 0.65, 1.3):
            P.append(lines("headrail", [[(s * (half(0.965, 6.0) + 0.05) * (1 - i / 10) ** 0.8 + s * 0.12, along(0.965, 6) + (LEN / 2 + 3.4 - along(0.965, 6)) * i / 10, 5.6 + dz * (1 - 0.6 * i / 10) - 0.9 * math.sin(i / 10 * 3.14) + 0.9 * i / 10) for i in range(11)]], 0.09, gilt if dz == 1.3 else black))
    P.append(ball("figure", (0, LEN / 2 + 3.7, 7.0), 0.42, white, scale=(0.8, 0.8, 1.9)))
    bs0, bs1, jb = Vector((0, LEN / 2 - 2, 7.4)), Vector((0, LEN / 2 + 13, 14.0)), Vector((0, LEN / 2 + 25, 18.6))
    P += [rod("bowsprit", bs0, bs1, 0.42, spar, 16), rod("jibboom", bs0.lerp(bs1, 0.72), jb, 0.2, spar, 12)]
    # deck furniture
    zd = lambda t: rail(t) - 1.35
    for y, sx, sy in ((9, 3.0, 2.6), (3.6, 2.4, 2.4), (-5.5, 2.6, 2.2)):
        t = (y + LEN / 2) / LEN
        P.append(box("hatch", (0, y, zd(t) + 0.22), (sx, sy, 0.4), teak, bevel=0.04))
        P.append(box("hatchwell", (0, y, zd(t) + 0.425), (sx - 0.3, sy - 0.3, 0.02), dark))
        P += [box("grate", (-sx / 2 + 0.2 + i * 0.13, y, zd(t) + 0.45), (0.055, sy - 0.3, 0.05), teak) for i in range(int((sx - 0.3) / 0.13))]
        P += [box("grate", (0, y - sy / 2 + 0.2 + i * 0.13, zd(t) + 0.452), (sx - 0.3, 0.055, 0.05), teak) for i in range(int((sy - 0.3) / 0.13))]
    P.append(cyl("capstan", (0, -8.2, zd(0.34) + 0.6), 0.5, 1.2, spar, r2=0.36))
    P.append(box("binnacle", (0, -18.4, zd(0.15) + 0.6), (1.3, 0.5, 1.2), spar, bevel=0.03))
    P.append(cyl("wheel", (0, -19.3, zd(0.14) + 0.95), 0.85, 0.12, spar, rot=(PI2, 0, 0), verts=20))
    for x in (-1.7, 1.7):  # boats on the booms amidships
        P.append(grid("boat", 16, 8, lambda u, v, x=x: (x + 1.05 * max(0.0, math.sin(u * 3.1416)) ** 0.5 * math.cos((v - 0.5) * 3.1416 + 1.5708) , 6.3 + (u - 0.5) * 7.2, zd(0.6) + 1.5 - 0.95 * abs(math.sin((v) * 3.1416)) * max(0.0, math.sin(u * 3.1416)) ** 0.4), [white]))
    for y in (3.4, 9.2):
        P.append(box("skid", (0, y, zd(0.6) + 0.55), (7, 0.25, 0.25), spar))

    # masts, yards, sails, rigging
    ropes, thin = [], []
    slack, slack_thin = [], []  # with split: rigging from hull to the falling mast, as (points, weight of each point)
    tops = {}
    for mk, (my, s) in MASTS.items():
        mark = (len(P), len(ropes), len(thin))
        t = (my + LEN / 2) / LEN
        d = zd(t)
        rake = -0.03 if mk != "mizzen" else -0.06
        at = lambda z, my=my, rake=rake: Vector((0, my + rake * z, z))
        H = [d - 1, d + 17.5 * s, d + 30.5 * s, d + 41 * s]  # lower mast head, topmast head, topgallant (and pole) head
        P += [rod("lower", at(H[0]), at(H[1] + 2.2), 0.46 * s, spar, 16), rod("topmast", at(H[1] - 0.5) + Vector((0, 0.5, 0)), at(H[2] + 1.2) + Vector((0, 0.5, 0)), 0.27 * s, spar, 12),
              rod("tgmast", at(H[2] - 0.4) + Vector((0, 0.8, 0)), at(H[3]) + Vector((0, 0.8, 0)), 0.16 * s, spar, 10)]
        P.append(cyl("truck", at(H[3]) + Vector((0, 0.8, 0)), 0.2, 0.12, gilt))
        P.append(box("top", at(H[1]) + Vector((0, 0.5, 0)), (5.2 * s, 3.6 * s, 0.16), dark, bevel=0.3))
        P.append(box("trees", at(H[2]) + Vector((0, 0.6, 0)), (2.8 * s, 0.9 * s, 0.1), dark))
        for i in range(3):
            P.append(cyl("woolding", at(d + 4 + 4.4 * i * s), 0.52 * s, 0.35, dark))
        yards = [(d + 14.6 * s, 25.5 * s, 0.30), (d + 26.5 * s, 19.0 * s, 0.21), (d + 35.2 * s, 12.6 * s, 0.14), (d + 40.2 * s, 8.6 * s, 0.10)]
        rot = Matrix.Rotation(brace * (1.0 if mk != "mizzen" else 1.12), 3, "Z")
        pos = lambda x, y, z, at=at, rot=rot: at(z) + Vector((0, 1.0, 0)) + rot @ Vector((x, y, 0))
        for q, (z, L, r) in enumerate(yards):
            down = {"full": 0, "furled": 0, "reefed": 1.6 if q else 0}[sails] * s
            z -= down
            if sails == "reefed" and q == 3:
                continue
            a, b, mid = pos(-L / 2, 0, z), pos(L / 2, 0, z), pos(0, 0, z)
            for e in (a, b):
                y_ = rod("yard", mid, e, r, spar, 10)
                P.append(y_)
            for sx in (-1, 1):  # lifts, braces, footropes
                e = pos(sx * L / 2, 0, z)
                thin.append([at(z + 3.6 * s), e])
                back = Vector((sx * 0.5, my - 14 * s, max(d + 2, z - 9 * s))) if mk != "mizzen" else Vector((sx * 0.4, 0.5, z - 1))
                thin.append(sagged(e, back, 0.5))
                thin.append(sagged(pos(sx * L * 0.46, -0.1, z), pos(0, -0.1, z), 0.9, 8))
            nosail = (mk == "mizzen" and q == 0) or (sails == "reefed" and (q == 0 and mk != "fore" or q == 2 or mk == "mizzen"))
            furled = sails == "furled" or nosail
            if furled:
                P.append(grid("furl", 26, 8, lambda u, v, L=L, z=z, r=r, pos=pos: tuple(pos((u - 0.5) * L * 0.9, 0.0 + 0.32 * math.cos(v * TAU) * (0.75 + 0.35 * math.sin(u * 47) ** 2) * (1 - abs(u - 0.5)), z + r + 0.02 + 0.30 * math.sin(v * TAU) * (0.8 + 0.3 * math.sin(u * 47 + 1) ** 2) * (1 - 0.8 * abs(u - 0.5)))), [sm], uv=True))
                continue
            zl, Ll = (yards[q - 1][0] + 0.6, yards[q - 1][1]) if q else (d + 3.1 * s, L * 0.98)
            if sails == "reefed":
                zl = max(zl, z - 6.0 * s) if q else zl + 4.5
                Ll = L * 1.02 if q else Ll
            torn = sails == "reefed" and mk == "main" and q == 1
            bul = (0.115 if q else 0.10) * L * wind
            ph = R.uniform(0, 6)

            def sf(u, v, z=z, zl=zl, L=L, Ll=Ll, bul=bul, ph=ph, pos=pos, q=q):
                w = L * 0.90 * (1 - v) + Ll * 0.90 * v
                x = (u - 0.5) * w
                depth = bul * math.sin(math.pi * min(1, v * 0.86 + 0.06)) * (1 - (abs(u - 0.5) * 2) ** 2.4) + 0.10 * math.sin(u * 24 + ph) * v * (1 - v) + 0.013 * L * math.sin(u * 7 + v * 5 + ph - sph) * v ** 0.5 * (1.1 - v * 0.5)
                arch = 0.10 * (z - zl) * (1 - (2 * u - 1) ** 2) * v ** 3  # curved foot
                return tuple(pos(x * (1 - 0.05 * math.sin(math.pi * v)), 0.25 + depth, z - 0.15 - (z - zl) * v + arch))
            o = grid("sail", 36, 24, sf, [sm], uv=True)
            if torn:
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.faces.ensure_lookup_table()
                gone = [fc for i, fc in enumerate(bm.faces) if (i % 24) > 3 + 20 * abs(math.sin((i // 24) * 0.55 + 0.4)) * abs((i // 24) / 36 - 0.35) * 1.7 + 2 * math.sin((i // 24) * 2.3)]
                bmesh.ops.delete(bm, geom=gone, context="FACES")
                bm.to_mesh(o.data)
                bm.free()
            P.append(o)
            if not torn:
                thin.append([sf(0, i / 12) for i in range(13)] + [sf(i / 18, 1) for i in range(19)] + [sf(1, 1 - i / 12) for i in range(13)])
                if q in (0, 1):  # reef points
                    for rv in (0.16, 0.30):
                        thin += [[sf(i / 26, rv), tuple(Vector(sf(i / 26, rv + 0.055)) + Vector((0, 0.05, 0)))] for i in range(2, 25)]
        # shrouds and ratlines
        for sx in (1, -1):
            n_s = 8 if mk != "mizzen" else 5
            tt = lambda y: (y + LEN / 2) / LEN
            feet = []
            for i in range(n_s):
                y = my + 0.6 - i * 5.4 * s / (n_s - 1)
                z = 6.4 + (rail(tt(y)) - 7.6) * 0.86
                feet.append(Vector((sx * (half(tt(y), z) + 0.7), y, z)))
            head = at(H[1] + 0.3) + Vector((sx * 0.35, 0, 0))
            if mk == split:
                slack += [([ft, head], (0, 1)) for ft in feet]
            else:
                ropes += [[ft, head] for ft in feet]
            k = 1
            while k * 0.42 < (head.z - feet[0].z) * 0.93:
                fr = k * 0.42 / (head.z - feet[0].z)
                if mk == split:
                    slack_thin.append(([ft.lerp(head, fr) for ft in feet], (fr,) * len(feet)))
                else:
                    thin.append([ft.lerp(head, fr) for ft in feet])
                k += 1
            f2 = [at(H[1]) + Vector((sx * 2.5 * s, 0.7 - i * 0.55 * s, 0.1)) for i in range(4)]
            h2 = at(H[2] - 0.2) + Vector((sx * 0.2, 0.4, 0))
            ropes += [[a, h2] for a in f2]
            thin += [[a.lerp(h2, j / 26) for a in f2] for j in range(1, 24)]
            for j, hz in enumerate((H[2], H[3] - 1.5)):  # backstays
                y = my - 5.2 * s - j * 0.9
                z = 6.4 + (rail(tt(y)) - 7.6) * 0.86
                back = [Vector((sx * (half(tt(y), z) + 0.6), y, z)), at(hz) + Vector((0, 0.7, 0))]
                if mk == split:
                    slack.append((back, (0, 1)))
                else:
                    ropes.append(back)
        tops[mk] = (at, H, d)
        if mk == split:
            Q, qr, qt = P[mark[0]:], ropes[mark[1]:], thin[mark[2]:]
            del P[mark[0]:], ropes[mark[1]:], thin[mark[2]:]
    F, Mn, Mz = tops["fore"], tops["main"], tops["mizzen"]
    stays = [(F[0](F[1][1]), bs0.lerp(bs1, 0.78)), (F[0](F[1][2]), bs1), (F[0](F[1][3] - 1.5), jb), (Mn[0](Mn[1][1]), F[0](F[2] + 2)), (Mn[0](Mn[1][2]), F[0](F[1][1])), (Mn[0](Mn[1][3] - 1.5), F[0](F[1][2])),
             (Mz[0](Mz[1][1]), Mn[0](Mn[2] + 3)), (Mz[0](Mz[1][2]), Mn[0](Mn[1][1])), (Mz[0](Mz[1][3] - 1.5), Mn[0](Mn[1][2])), (bs1, Vector((0, LEN / 2 + 1.0, 1.2))), (jb, bs1 + Vector((0, 0.3, -4.5))), (bs1 + Vector((0, 0.3, -4.5)), Vector((0, LEN / 2 + 1.2, 2.4)))]
    if split:  # the first three stays hang from the foremast, the next three end on it
        slack += [([a, b], (1, 0) if i < 3 else (0, 1)) for i, (a, b) in enumerate(stays[:6])]
    ropes += [[a, b] for a, b in (stays[6:] if split else stays)]
    P.append(rod("martingale", bs1, bs1 + Vector((0, 0.3, -4.5)), 0.12, spar))

    def tri(a, b, c, bulge, sg):  # fore-and-aft sail: head a, tack b, clew c
        a, b, c = Vector(a), Vector(b), Vector(c)
        return grid("jib", 16, 16, lambda u, v: tuple(a.lerp(b.lerp(c, u), v) + Vector((sg * bulge * math.sin(3.14 * u) * math.sin(3.14 * min(1, v * 0.8 + 0.1)), 0, 0))), [sm], uv=True)
    sg = 1 if brace > 0 else -1
    if sails == "full":
        P.append(tri(stays[1][0].lerp(bs1, 0.12), stays[1][0].lerp(bs1, 0.93), (sg * 1.6, LEN / 2 + 0.5, 11.5), 1.1, sg))
        P.append(tri(stays[2][0].lerp(jb, 0.16), stays[2][0].lerp(jb, 0.94), (sg * 1.8, LEN / 2 + 6.5, 15.0), 1.2, sg))
    if sails == "reefed":
        P.append(tri(stays[0][0].lerp(stays[0][1], 0.25), stays[0][0].lerp(stays[0][1], 0.93), (sg * 1.2, LEN / 2 - 4.5, 11), 0.9, sg))
    # driver (spanker) on gaff and boom
    my, s = MASTS["mizzen"]
    d = Mz[2]
    g0, g1 = Vector((0, my - 1.2, d + 11.0)), Vector((sg * 2.4, my - 10.5, d + 17.0))
    b0, b1 = Vector((0, my - 1.0, d + 2.6)), Vector((sg * 3.4, my - 15.5, d + 4.2))
    P += [rod("gaff", g0, g1, 0.15, spar), rod("boom", b0, b1, 0.18, spar)]
    if sails == "full":
        P.append(grid("driver", 18, 18, lambda u, v: tuple(g0.lerp(g1, u).lerp(b0.lerp(b1, u * 0.94), v) + Vector((sg * 1.2 * math.sin(3.14 * u) * math.sin(3.14 * v), 0, 0))), [sm], uv=True))
    if ensign:
        fl = g1 + Vector((0, -0.2, -0.3))
        P.append(grid("ensign", 26, 10, lambda u, v: tuple(fl + Vector((sg * u * 2.2 + 0.45 * math.sin(u * 9 + v - fph) * u, -u * 5.2, -2.9 * (1 - v) - 0.5 * u * u + 0.18 * math.sin(u * 7 - fph) * u))), [ensign_mat()], uv=True))
    ropes.append([g1, b1])
    P += [lines("standing", ropes, 0.045, rope), lines("running", thin, 0.02, rope)]
    if split:
        rig = []
        for g, rad in ((slack, 0.045), (slack_thin, 0.02)):
            m = join([lines("slack", [p for p, _ in g], rad, rope)], name + "_slack")
            w = [v for _, ws in g for v in ws]
            assert len(m.data.vertices) % len(w) == 0
            rig.append((m, [v for v in w for _ in range(len(m.data.vertices) // len(w))]))
        if sails == "reefed":  # the staysail goes with its stay
            jib = next(p for p in P if p.name.split(".")[0] == "jib")
            P.remove(jib)
            m = join([jib], name + "_slack")
            zs = [v.co.z for v in m.data.vertices]
            rig.append((m, [0.75 * (z - min(zs)) / (max(zs) - min(zs)) for z in zs]))
        return join(P, name), join(Q + [lines("qs", qr, 0.045, rope), lines("qt", qt, 0.02, rope)], name + "_mast"), rig
    return join(P, name)


def make_ship(sails="full", alive=False, split=None, **kw):
    """The ship as one mesh. alive=True adds shape keys so the ensign streams and the canvas works; call ship.breathe(o)."""
    kw["sails"] = sails
    first = _build(split=split, **kw)
    o, mast, rig = first if split else (first, None, None)
    if alive:
        import numpy as np

        def co(f, s):
            q = _build(fph=f, sph=s, split=split, **kw)
            q = q if split else (q,)
            a = np.empty(len(q[0].data.vertices) * 3)
            q[0].data.vertices.foreach_get("co", a)
            for x in (*q[:2], *(m for m, _ in (q[2] if split else ()))):
                bpy.data.objects.remove(x)
            return a
        p0 = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", p0)
        cf, cs = (p0 - co(math.pi, 0)) / 2, (p0 - co(0, math.pi)) / 2
        base = p0 - cf - cs
        sf_, ss = co(PI2, 0) - (p0 - cf), co(0, PI2) - (p0 - cs)
        o.data.vertices.foreach_set("co", base)
        o.shape_key_add(name="Basis")
        for n, d in (("fc", cf), ("fs", sf_), ("sc", cs), ("ss", ss)):
            k = o.shape_key_add(name=n)
            k.slider_min, k.slider_max = -1, 1
            k.data.foreach_set("co", base + d)
    return (o, mast, rig) if split else o


def breathe(o, flag=6.5, canvas=2.2, phase=0.0):
    from kit import ANIM
    k = o.data.shape_keys.key_blocks

    def f(t):
        a, b = flag * t + phase, canvas * t + phase
        k["fc"].value, k["fs"].value, k["sc"].value, k["ss"].value = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    ANIM.append(f)


PI2 = math.pi / 2


def deck_z(y):
    """Deck height at ship y, for standing people on."""
    t = (y + LEN / 2) / LEN
    return rail(t) - 1.30


def deck_half(y):
    t = (y + LEN / 2) / LEN
    return half(t, rail(t) - 1.4) - 0.7
