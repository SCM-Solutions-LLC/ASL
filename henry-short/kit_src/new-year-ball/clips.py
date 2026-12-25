"""The animated clips, one function each, built on the still scenes.
  blender -b --factory-startup --python clips.py -- --scene c03 --clip --out FRAMES_DIR --samples 32   (resumes)
  add --every 6 --pct 40 for a preview, or --at 2.0 with --out FILE.jpg for one moment. Then encode.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes import *  # noqa: E402,F403
import kit  # noqa: E402
import toy  # noqa: E402
import acting  # noqa: E402
import people  # noqa: E402
import ship  # noqa: E402

O = bpy.data.objects
_make = ship.make_ship


def living_ships(**extra):
    """Every ship built after this call has a streaming ensign and working canvas."""
    n = [0]

    def f(*a, **k):
        r = _make(*a, alive=True, **{**k, **extra})
        ship.breathe(r[0] if isinstance(r, tuple) else r, phase=n[0] * 1.9)
        n[0] += 1
        return r
    ship.make_ship = f


def idle_all(k=3, rate=0.35):
    """Give the baked figures already placed small, unsynchronised movement."""
    users = {}
    for o in scene.objects:
        if o.type == "MESH" and o.data.shape_keys and "idle" in o.data.shape_keys.key_blocks:
            users.setdefault(o.data, []).append(o)
    for i, (me, obs) in enumerate(users.items()):
        copies = [me] + [me.copy() for _ in range(min(k, len(obs)) - 1)]
        for j, c in enumerate(copies):
            kb = c.shape_keys.key_blocks["idle"]
            ANIM.append(lambda t, kb=kb, s=100 * i + j: setattr(kb, "value", 0.5 + 0.5 * max(-1, min(1, wob(t, s, rate)))))
        for q, o in enumerate(obs):
            o.data = copies[q % len(copies)]


def move(o, f):
    """Offset object o from where it was built by f(t)."""
    p0 = o.location.copy()
    ANIM.append(lambda t: setattr(o, "location", p0 + Vector(f(t))))


def group(names, name="group"):
    e = link(O.new(name, None))
    for o in list(scene.objects):
        if o.name.split(".")[0] in names:
            o.parent = e
    return e


def drop(*names):
    for o in list(O):
        if o.name.split(".")[0] in names:
            O.remove(o)


def rain(bounds, n=5000, vel=(3.4, 0.8, -9.5)):
    return falling("rain", n, bounds, vel, 0.0055, [plain("rain", (0.55, 0.6, 0.63), 0.2, alpha=0.34)], wobble=0.0, streak=[v * 0.085 for v in vel])


def gulls(n, center, spread, seed=2):
    r = random.Random(seed)
    m = plain("gull", (0.55, 0.55, 0.54), 0.8)
    for i in range(n):
        o = mesh("gull", [(0, 0.22, 0), (0, -0.2, 0), (0.6, 0.05, 0), (1.15, -0.12, 0), (-0.6, 0.05, 0), (-1.15, -0.12, 0)], [(0, 1, 2), (2, 1, 3), (1, 0, 4), (1, 4, 5)], m, smooth=False)
        c = Vector([a + r.uniform(-s, s) for a, s in zip(center, spread)])
        R_, w, ph = r.uniform(8, 18), r.choice((-1, 1)) * r.uniform(0.25, 0.45), r.uniform(0, 6)
        k = o.shape_key_add(name="Basis")
        up = o.shape_key_add(name="up")
        up.slider_min = -1
        for j, z in ((2, 0.22), (4, 0.22), (3, 0.62), (5, 0.62)):
            up.data[j].co.z = z

        def f(t, o=o, c=c, R_=R_, w=w, ph=ph, up=up):
            a = ph + w * t
            o.location = c + Vector((math.cos(a) * R_, math.sin(a) * R_, 0.8 * math.sin(a * 2)))
            o.rotation_euler = (0, -0.35 * (1 if w > 0 else -1), a + (0 if w > 0 else PI))
            up.value = 0.35 + 0.55 * math.sin(t * 13 + ph) * max(0.0, math.sin(t * 1.1 + ph))
        ANIM.append(f)


# ---------------------------------------------------------------- 01-02
def c01():
    D = 4.9
    scene_a()
    drop("confetti")
    g = group({"crystals", "core", "capT", "capB"})
    move(g, lambda t: (0, 0, 2.1 - 0.70 * t))
    # the crystals' colours travel over the ball
    nt, b = nodes_of(bpy.data.materials["crystal"])
    at = next(n for n in nt.nodes if n.type == "ATTRIBUTE")
    co, nz, mr, hs = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "TexNoise", "MapRange", "HueSaturation")]
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.8, 1
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.35, 0.65
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.35, 1.9
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mr.inputs[0])
    nt.links.new(at.outputs["Color"], hs.inputs["Color"])
    nt.links.new(mr.outputs[0], hs.inputs["Value"])
    nt.links.new(hs.outputs[0], b.inputs["Emission Color"])
    ANIM.append(lambda t: (setattr(nz.inputs["W"], "default_value", 0.45 * t), setattr(hs.inputs["Hue"], "default_value", 0.5 + 0.035 * math.sin(t * 0.9))))
    cm = [glow(f"cf{i}", c, 0.5) for i, c in enumerate(((1, 0.85, 0.5), (0.9, 0.9, 1), (0.25, 0.5, 1), (1, 0.3, 0.35)))]
    falling("confetti", 1300, ((-8, 8), (-9, 18), (-10, 10)), (0.25, 0.1, -1.0), 0.045, cm, wobble=1.0, keep=lambda p: (p[:, 0] ** 2 + p[:, 1] ** 2 > 6.2).astype(float))
    dolly((0.6, -15.6, 3.6), (0.1, 0, 0.6), (0.2, -13.0, 2.7), (0.1, 0, -1.0), D)
    return D


def storm_sky(strength=0.34, rot=150):
    hdri("wasteland_clouds_puresky", strength, rot, tint=(0.62, 0.74, 0.86), sat=0.45)


def c02():
    D = 2.9
    storm_sky(0.21, 60)
    sea(170, 23, 7.5, 21, 7, foam=0.26, col=(0.006, 0.018, 0.022), chop=1.35, dirn=1.2, seed=9, rough=0.12, foam_col=(0.50, 0.55, 0.56))
    water_moves((0.6, -2.2), 1.0)
    rain(((-26, 26), (-28, 20), (-4, 34)), 9000)
    haze((0, 300, 60), (2400, 900, 150), 0.0028, (0.50, 0.57, 0.62))
    area("break_light", (-90, 420, 190), (0, 0, 10), 90, 1.3e5, (0.85, 0.92, 1.0))
    camera((0, -34, 8.5), (0, 60, 5), 32)
    dolly((0, -34, 9.0), (0, 60, 4.5), (1.2, -29, 7.6), (3, 60, 4.0), D, shake=0.10)
    return D


# ---------------------------------------------------------------- 03-04
def c03():
    D = 4.5
    living_ships()
    scene_b()
    idle_all()
    s = O["ship"]
    rock(s, 1.6, 0.7, 0.25, 7.5)
    water_moves((0, -4.6), 1.0)
    foam_moves((0, -4.6))
    a = math.atan2(74, 57)
    orbit((0, 0), a - 0.10, a + 0.13, 93.4, 26.5, (0.0, 14.5, 21.0), D)
    return D


def c04():
    D = 3.7
    living_ships()
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.75, 200, tint=(1.0, 0.95, 0.88))
    sun(28, 215, 4.4, (1, 0.83, 0.62), 0.8)
    s = ship.make_ship("full", brace=0.42)
    s.name = "ship"
    names = ["sol1", "lady1", "boy", "gent", "sol2", "lady2", "girl", "sea1", "sea2", "sea3"]
    C = people.cast(*names)
    dz = ship.deck_z
    put = [("lady2", 1.95, -5.3, 1.9), ("girl", 1.75, -4.6, 2.2), ("sol1", 0.75, -4.5, -1.4), ("sol2", -1.0, -3.3, -0.9), ("gent", 3.5, -3.8, 1.2), ("lady2", -0.1, -2.9, 1.2), ("boy", 0.25, -3.6, 0.6),
           ("sol1", -3.4, -4.4, 1.7), ("sol2", -4.0, -5.3, 2.4), ("sea1", -5.0, -9.0, -1.57), ("sea2", 4.6, -8.3, 1.4), ("sea3", 4.0, 0.6, 0.6), ("lady1", -2.6, 0.8, 0.2), ("sol1", 2.4, 1.5, -0.4), ("boy", 3.0, 0.4, 0.8), ("sea1", 5.2, 3.4, 1.57), ("sea2", -4.8, 2.6, -1.4), ("gent", -3.4, 3.8, 0.4), ("sol2", 1.0, 5.4, 0.2)]
    for i, (n, x, y, yaw) in enumerate(put):
        o = inst(C[n], (x, y, dz(y) + 0.03), yaw)
        o.parent = s
        sway(o, 0.7, i * 7)
    idle_all(3, 0.45)
    wd = scanned("cask", "weathered_planks", 1.2, tint=(0.55, 0.40, 0.28))
    hemp = plain("hemp", (0.30, 0.22, 0.12), 0.9)
    for x, y, a in ((-3.7, -8.6, 0), (-4.4, -8.2, 1), (4.7, -5.6, 2)):
        b = barrel((x, y, dz(y) + 0.5), a, wd)
        b.rotation_euler = (0, PI / 2, a)
        b.parent = s
    for x, y in ((2.9, -8.4), (-5.2, -6.2), (5.3, -2.0)):
        for k in range(5):
            r = ring("coil", (x, y, dz(y) + 0.06 + k * 0.045), 0.34 - 0.012 * k, 0.028, hemp)
            r.parent = s
    for x, y, q in ((3.3, -6.6, 0.55), (-2.7, -5.9, 0.6)):
        c = box("chest", (x, y, dz(y) + q * 0.36), (0.95, 0.5, q * 0.7), wd, rot=(0, 0, 0.3 * x), bevel=0.02)
        c.parent = s
    sea(190, 18, 1.5, 9, 5, foam=0.05, col=(0.008, 0.045, 0.06))
    water_moves((0, -4.6))
    haze((0, -300, 60), (3000, 3000, 160), 0.00022, (0.85, 0.88, 0.95))
    c = camera((0, 0, 0), (0, 1, 0), 44, dof=4.3, fstop=4.0)
    c.parent = s
    rock(s, 1.5, 0.6, 0.2, 7.5)
    z = dz(-12)
    dolly((-1.95, -8.5, z + 1.72), (0.75, -4, z + 1.80), (-1.5, -7.75, z + 1.68), (0.75, -4, z + 1.82), D)
    return D


# ---------------------------------------------------------------- 05, 11: the cabin
def cabin_alive():
    water_moves((0, -3.5), 1.0)
    flicker(O["lamp"], O["flame"])
    e = O.get("lamp")
    p0 = e.location.copy()
    ANIM.append(lambda t: setattr(e, "location", p0 + Vector((0.004 * wob(t, 8, 1.4), 0.004 * wob(t, 9, 1.4), 0.003 * wob(t, 10, 4)))))


def c05a():
    D = 4.1
    scene_c()
    cabin_alive()
    scene.camera.data.dof.focus_distance = 1.0
    area("boxlight", (-0.45, -0.55, 1.75), (0.1, 0, 0.88), 0.35, 8.5, (1.0, 0.74, 0.46))
    dolly((0.26, -0.86, 1.52), (0.04, 0.0, 0.90), (0.20, -0.60, 1.42), (0.08, -0.03, 0.88), D, shake=0.002)
    return D


def c05b():
    D = 4.1
    scene_c()
    cabin_alive()
    area("boxlight", (-0.45, -0.55, 1.75), (0.1, 0, 0.88), 0.35, 8.5, (1.0, 0.74, 0.46))
    c = scene.camera
    c.data.lens = 62
    ANIM.append(lambda t: setattr(c.data.dof, "focus_distance", (c.location - Vector((0.10, -0.10, 0.85))).length))
    dolly((-0.16, -0.62, 1.44), (0.09, -0.09, 0.87), (0.10, -0.56, 1.50), (0.10, -0.09, 0.86), D, shake=0.002)
    ANIM.append(ANIM.pop(-2))  # focus after the move
    return D


def tick(w=0.2):
    """The seconds hand of the chronometer (box width w) turns about its own small dial, in half-second beats."""
    h = next(o for o in O if o.name.split(".")[0] == "hand")  # made first
    r = w * 0.385 * 0.86 * 0.955
    c = Vector((0, -r * 0.46, 0))
    m0 = h.matrix_local.copy()

    def f(t):
        n = math.floor(t * 2)
        k = n + min(1.0, (t * 2 - n) / 0.16)
        a = -TAU / 60 * k / 2
        h.matrix_local = m0 @ Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-c)
    ANIM.append(f)


def c11():
    D = 4.5
    scene_g()
    cabin_alive()
    tick()
    cam = scene.camera
    ANIM.append(lambda t: setattr(cam.data.dof, "focus_distance", (cam.location - Vector((0.0, -0.01, 0.905))).length))
    dolly((0.10, -0.40, 1.30), (0.0, 0.015, 0.89), (0.055, -0.27, 1.20), (0.0, -0.012, 0.892), D, shake=0.0015)
    ANIM.append(ANIM.pop(-2))
    return D


# ---------------------------------------------------------------- 06-09: convoy, storm, reef
def fleet_rocks(roll=1.8, pitch=0.7, heave=0.25):
    i = 0
    for o in scene.objects:
        if o.type == "MESH" and o.data.shape_keys and "fc" in o.data.shape_keys.key_blocks:
            rock(o, roll, pitch, heave, 7 + (i * 1.7) % 2.2, i * 2.1)
            i += 1


def c06():
    D = 4.7
    living_ships()
    scene_d()
    fleet_rocks()
    d = math.radians(-14)
    v = (math.sin(d) * 4.4, -math.cos(d) * 4.4)
    water_moves(v)
    foam_moves(v)
    dolly((70, -128, 124), (-16, 112, 0), (54, -100, 108), (-20, 122, 0), D)
    return D


def storm_sea(foam=0.30, seed=4, waves=7.5):
    return sea(260, 20, waves, 21, 7, foam=foam, col=(0.010, 0.032, 0.036), chop=1.35, dirn=1.2, seed=seed, rough=0.12, foam_col=(0.55, 0.60, 0.60))


def c07():
    D = 4.5
    storm_sky(0.32)
    living_ships()
    a = ship.make_ship("reefed", brace=-0.6, wind=1.2, seed=3, name="near")
    b = ship.make_ship("reefed", brace=-0.6, wind=1.1, seed=8, name="far")
    near = [(a, -6, 0, 0.35), (b, 50, 85, 0.15), (a, -68, 120, 0.05), (b, 16, 200, 0.2), (a, 105, 230, 0.1), (b, -50, 290, 0.12)]
    for i, (o, x, y, yaw) in enumerate(near):
        s = o if o.users_collection and i < 2 else inst(o, (0, 0, 0))
        s.location, s.rotation_euler = (x, y, -1.2), (math.radians(-2), math.radians(11 + i % 3), yaw - 0.4)
        rock(s, 5.5, 3.0, 1.2, 8.0 + i * 0.4, i * 1.7)
        if i:  # the others draw away
            p0, k = s.location.copy(), 3.0 + i * 0.6
            ANIM.append(lambda t, s=s, p0=p0, k=k: setattr(s, "location", (p0.x + 0.5 * k * t, p0.y + k * t * 1.6, s.location.z)))
    storm_sea(seed=11)
    water_moves((0.8, -3.0), 1.0)
    rain(((-46, 46), (-116, -60), (-4, 62)), 13000)
    h = haze((0, 250, 60), (2400, 900, 160), 0.002, (0.58, 0.64, 0.68), glow=0.10)
    vs = next(n for n in h.data.materials[0].node_tree.nodes if n.type == "PRINCIPLED_VOLUME").inputs

    def thicken(t):
        d = 0.0018 + 0.0068 * ease(t / 4.0)
        vs["Density"].default_value, vs["Emission Strength"].default_value = d, 0.10 * d
    ANIM.append(thicken)
    area("break_light", (-120, 420, 190), (0, 0, 10), 240, 4.5e5, (0.85, 0.92, 1.0))
    camera((0, -120, 20), (0, 0, 18), 34)
    dolly((-14, -122, 19), (6, 40, 17), (-8, -116, 17.5), (8, 40, 17), D, shake=0.25)
    return D


def c08():
    D = 3.6
    storm_sky(0.32)
    living_ships()
    s = ship.make_ship("reefed", brace=-0.7, wind=1.25, seed=3)
    s.location, s.rotation_euler = (0, 0, -1.4), (math.radians(-3), math.radians(15), math.radians(118))
    rock(s, 6.0, 3.5, 1.5, 6.5, 0.6, yaw=math.radians(-7.5))
    storm_sea(seed=6, waves=8.5)
    water_moves((3.4, -1.6), 1.0)
    rain(((-46, 46), (-100, -48), (-4, 60)), 12000)
    haze((0, 150, 60), (2400, 900, 150), 0.0026, (0.60, 0.66, 0.70))
    area("break_light", (-120, 320, 170), (0, 0, 10), 90, 1.5e5, (0.85, 0.92, 1.0))
    camera((0, -100, 12), (0, 0, 17), 38)
    dolly((-20, -96, 10.5), (2, 0, 17), (-8, -93, 11.5), (-1, 0, 17), D, shake=0.3)
    return D


def breaking_ship(**extra):
    """The next ship built has its foremast loose. Returns (made, slack) for `topple`."""
    import numpy as np
    made, slack = [], []

    def f(*a, **k):
        o, m, rig = _make(*a, alive=True, split="fore", **{**k, **extra})
        ship.breathe(o)
        m.parent = o
        made.append(m)
        for g, w in rig:
            g.parent = o
            co = np.empty(len(w) * 3)
            g.data.vertices.foreach_get("co", co)
            slack.append((g.data, co.reshape(-1, 3), np.array(w)[:, None]))
        return o
    ship.make_ship = f
    return made, slack


def topple(mast, slack, t0=0.9):
    """The foremast goes over the side, slowly at first, then all at once."""
    import numpy as np
    p = Vector((0, 16.2, 8.2))

    def fall(t):
        u = max(0.0, t - t0)
        a = min(math.radians(86), 0.020 * u + 0.105 * u ** 2.35)
        ax = Vector((-0.25, 1, 0)).normalized()
        M = mast.matrix_local = Matrix.Translation(p) @ Matrix.Rotation(a, 4, ax) @ Matrix.Translation(-p)
        A = np.array(M)
        for me, co, w in slack:  # one end stays on the hull, the other goes with the mast
            me.vertices.foreach_set("co", (co * (1 - w) + (co @ A[:3, :3].T + A[:3, 3]) * w).ravel())
            me.update()
    ANIM.append(fall)


def c09():
    D = 5.2
    made, slack = breaking_ship()
    scene_e()
    drop("rain")
    for o in list(scene.objects):
        n = o.name.split(".")[0]
        if o.type == "LIGHT" and o.data.type == "AREA":  # a dim break in the cloud, not a lamp
            o.data.energy *= 0.2
        if n == "break":  # surf on the reef: thinner, softer, and heaving with the swell
            for q in o.data.materials[0].node_tree.nodes:
                if q.type == "MATH" and q.operation == "MULTIPLY":
                    v = round(q.inputs[1].default_value, 2)
                    if not q.inputs[1].is_linked and v in (0.62, 5.0):
                        q.inputs[1].default_value = 0.47 if v == 0.62 else 2.2
            k = float(o.name.split(".")[1]) if "." in o.name else 0.0
            move(o, lambda t, k=k: (0.6 * math.sin(t * 0.9 + k), 1.6 * math.sin(t * 1.1 + k * 1.9), 0.7 * math.sin(t * 1.5 + k * 2.1) - 0.3))
    s, mast = next(o for o in O if o.name.startswith("ship") and o.data.shape_keys), made[0]
    topple(mast, slack)
    r0, l0 = s.rotation_euler.copy(), s.location.copy()

    def pound(t):  # aground: heel grows, short hard lifts instead of a free roll
        k = math.sin(TAU * t / 3.1)
        s.rotation_euler = (r0.x + math.radians(-1.0 * ease(t / D) + 1.1 * k), r0.y + math.radians(9 * ease(t / D) + 1.6 * math.sin(TAU * t / 3.1 + 0.8)), r0.z)
        s.location = l0 + Vector((0, 0, 0.45 * max(0, k) - 1.2 * ease(t / D)))
    ANIM.append(pound)
    w = scanned("flotsam", "weathered_planks", 1.6, tint=(0.30, 0.24, 0.19), rough=0.5)
    r = random.Random(4)
    for i in range(26):  # planks and spars washing out from her side
        x, y = r.uniform(-30, 34), r.uniform(-26, -9)
        o = box("wreckage", (x, y, 0.6), (r.uniform(0.25, 0.5), r.uniform(2, 6.5), 0.16), w, rot=(0, 0, r.uniform(0, PI)), bevel=0.02)
        t0, z0 = r.uniform(0.4, 3.0), r.uniform(0, 6)

        def g(t, o=o, x=x, y=y, t0=t0, z0=z0):
            k = max(0.0, min(1.0, (t - t0) / 0.8))
            o.location = (x + 0.5 * t, y - 0.7 * t, -2.4 + 3.2 * k + 0.7 * math.sin(t * 1.3 + z0))
            o.rotation_euler = (0.22 * math.sin(t * 1.3 + z0), 0.18 * math.sin(t * 1.7 + z0), o.rotation_euler.z)
        ANIM.append(g)
    water_moves((0.8, 2.2), 1.0)
    foam_moves((0.4, 1.8))
    for o in scene.objects:  # spray bursts rise and fall
        if o.name.split(".")[0] == "spray":
            ph = r.uniform(0, 6)
            ANIM.append(lambda t, o=o, ph=ph: setattr(o, "scale", (1, 1, 0.45 + 0.75 * max(0.0, math.sin(t * 1.9 + ph)) ** 0.7)))
    rain(((-34, 34), (-112, -66), (-2, 48)), 11000)
    dolly((18, -124, 13.5), (0, 0, 17.0), (12, -113, 13.0), (1, 0, 16.0), D, shake=0.22)
    return D


# ---------------------------------------------------------------- 10: dawn
def c10(loose=False):
    D = 4.3
    scene_f(loose)
    fig = [o for o in scene.objects if o.type == "MESH" and o.data.shape_keys and "idle" in o.data.shape_keys.key_blocks]
    assert len(fig) == 6, len(fig)
    for i, o in enumerate(fig):
        if o.name.split(".")[0] not in ("P_sur4", "P_cas4", "P_cas5"):
            sway(o, 0.7, i * 5)
    idle_all(3, 0.4)
    water_moves((-0.5, 0), 1.0)
    for i, o in enumerate([o for o in scene.objects if o.name.split(".")[0] == "swash"]):
        move(o, lambda t, i=i: (1.5 * math.sin(t * 0.75 + i * 1.5), 0.3 * t, 0.05 * math.sin(t * 0.75 + i * 1.5)))
    foam_moves((-0.25, 0.1))
    scene.camera.data.lens = 47
    dolly((-2.6, 9.4, 2.15), (1.2, 28, 2.1), (-2.2, 11.4, 2.05), (1.0, 28, 2.05), D)
    return D


def c10_v2():
    """The same shot with the survivors in loose shirts and wide trousers."""
    return c10(loose=True)


# ---------------------------------------------------------------- 12-13: the harbour
def wool(name, col, folds=1.0):
    """Broadcloth: a scanned weave, dyed, with soft creases."""
    m = scanned(name, "rough_linen", 0.22, tint=tuple(c * 2.2 for c in col), rough=0.94, bump=0.55, mono=True)
    nt, b = nodes_of(m)
    b.inputs["Sheen Weight"].default_value = 0.08
    b.inputs["Sheen Roughness"].default_value = 0.5
    old = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].is_linked else None
    co, mp, nz, bp = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "Bump")]
    mp.inputs["Scale"].default_value = (9, 9, 3.2)
    mp.inputs["Rotation"].default_value = (0.35, 0.25, 0)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.0, 3, 1.4
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.022 * folds
    nt.links.new(co.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    if old:
        nt.links.new(old, bp.inputs["Normal"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def captain():
    """A post-captain seen from behind: broadcloth coat with long tails, worked-gold epaulettes and flat cuff lace. Faces +y."""
    navy = (0.0085, 0.0115, 0.026)
    rig, parts, objs = people.brit((0, 0, 0), PI, coat=navy, legs=(0.60, 0.58, 0.52), waist=0.84, hatk="cocked", hatc=(0.008, 0.008, 0.010), hair="short02", hairc=(0.10, 0.06, 0.035), pose_name="look_out", age="middle", seed=23, look=0.22, height=0.55, weight=0.42)
    captain_trim(rig, objs)
    return rig


def captain_trim(rig, objs, navy=(0.0085, 0.0115, 0.026)):
    """Broadcloth, lace, epaulettes, tails and collar for a figure in the pose it stands in."""
    cloth_m = wool("broadcloth", navy)
    coat = objs["male_elegantsuit01"]
    coat.data.materials[0] = cloth_m
    coat.data.materials[1] = wool("kersey", (0.34, 0.32, 0.27), 0.7)
    sb = coat.modifiers.new("sub", "SUBSURF")
    sb.levels = sb.render_levels = 2
    tx = bpy.data.textures.new("creases", "CLOUDS")
    tx.noise_scale, tx.noise_depth = 0.11, 2
    dp = coat.modifiers.new("creases", "DISPLACE")
    dp.texture, dp.strength, dp.mid_level, dp.texture_coords = tx, 0.020, 0.5, "GLOBAL"
    gold = plain("wire", (0.50, 0.30, 0.075), 0.5, metal=0.75)
    nt, b = nodes_of(gold)
    co, wv, bp = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "TexNoise", "Bump")]
    wv.inputs["Scale"].default_value, wv.inputs["Detail"].default_value = 420, 2
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.9, 0.002
    nt.links.new(co.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    for o in O:  # hat lace in the same worked gold
        if o.name.split(".")[0] in ("hatlace", "loop"):
            o.data.materials[0] = gold
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev, Mi = coat.evaluated_get(dg), coat.matrix_world.inverted()

    def hit(o, d):
        ok, p, n, _ = ev.ray_cast(Mi @ Vector(o), (Mi.to_3x3() @ Vector(d)).normalized())
        return coat.matrix_world @ p if ok else None
    for side in "LR":
        sh = bone_world(rig, f"upperarm01.{side}", tail=False)
        out = Vector((sh.x, sh.y - 0.0, 0)) - Vector((rig.location.x, sh.y, 0))
        out.z = 0
        out.normalize()
        fwd = Vector((0, 1, 0))
        top = hit(sh + Vector((0, 0, 0.4)) + out * 0.01, (0, 0, -1)) or sh + Vector((0, 0, 0.05))
        c = top + Vector((0, 0, 0.004))
        inn = hit(Vector((sh.x, sh.y, sh.z + 0.4)) - out * 0.075, (0, 0, -1)) or c - out * 0.075
        st = grid("strap", 12, 6, lambda u, v: tuple((inn + Vector((0, 0, 0.004))).lerp(c, u) + fwd * (v - 0.5) * 0.052 + Vector((0, 0, 0.004 * math.sin(v * PI)))), [gold])
        st.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        k = c + out * 0.022
        grid("crescent", 30, 6, lambda u, v: tuple(k + (out * math.cos((u - 0.5) * PI * 1.25) + fwd * math.sin((u - 0.5) * PI * 1.25)) * (0.050 * v + 0.004) + Vector((0, 0, 0.007 * (1 - v * v) - 0.016 * v * max(0, math.cos((u - 0.5) * PI * 1.25))))), [gold])
        fr = []
        r = random.Random(5)
        for row in range(2):
            for i in range(74):
                a = (i / 73 - 0.5) * PI * 1.22
                d = out * math.cos(a) + fwd * math.sin(a)
                q = k + d * (0.050 - 0.006 * row) + Vector((0, 0, -0.012 * max(0, math.cos(a)) - 0.002))
                L = r.uniform(0.046, 0.054)
                j = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)) * 0.0016
                fr.append([q, q + d * 0.006 + Vector((0, 0, -0.012)), q + d * 0.007 + j + Vector((0, 0, -L * 0.6)), q + d * 0.006 + j * 2 + Vector((0, 0, -L))])
        lines("bullion", fr, 0.0015, gold)
        w0, w1 = bone_world(rig, f"lowerarm02.{side}", tail=True), bone_world(rig, f"lowerarm02.{side}", tail=False)
        ax = (w1 - w0).normalized()
        q = ax.to_track_quat("Z", "Y").to_matrix()
        grid("cuff", 40, 4, lambda u, v: tuple(w0 + ax * (0.012 + 0.085 * v) + q @ Vector((math.cos(u * TAU), math.sin(u * TAU), 0)) * (0.043 + 0.007 * v + 0.0012 * math.sin(u * TAU * 5))), [cloth_m])
        for z in (0.080, 0.060):  # two flat bands of lace
            grid("lace", 40, 1, lambda u, v: tuple(w0 + ax * (0.012 + z + 0.011 * v) + q @ Vector((math.cos(u * TAU), math.sin(u * TAU), 0)) * (0.0520 + 0.0012 * math.sin(u * TAU * 5))), [gold])
    # coat tails: two skirts meeting at a centre vent, deep side pleats, folds that swing a little
    hip = bone_world(rig, "spine05", tail=False)
    tails = []
    for s in (-1, 1):
        def tail(u, v, s=s, ph=0.0):
            a = (0.02 + u * 1.55) * s  # 0 = centre of the back (toward -y), out to the hip
            rx, ry = 0.168 + 0.050 * v, 0.128 + 0.075 * v
            fold = (0.010 + 0.020 * v) * math.sin(u * 15 + 0.6 * s + 0.5 * v) * min(1, v * 3) + 0.012 * v * math.sin(u * 7 + ph)
            z = 1.06 - v * (0.50 - 0.05 * u)
            return (hip.x + math.sin(a) * (rx + fold) + 0.012 * v * math.sin(ph + s), hip.y - math.cos(a) * (ry + fold) - 0.02 * v * math.sin(ph * 1.0 + 0.8), z)
        o = grid("tails", 44, 26, tail, [cloth_m])
        o.shape_key_add(name="Basis")
        for n, ph in (("c", 0.0), ("s", PI / 2)):
            kb = o.shape_key_add(name=n)
            kb.slider_min = -1
            z_, p_ = grid("tmp", 44, 26, lambda u, v, ph=ph: tail(u, v, ph=ph), [cloth_m]), grid("tmp", 44, 26, lambda u, v, ph=ph: tail(u, v, ph=ph + PI), [cloth_m])
            for i, (a, b_) in enumerate(zip(z_.data.vertices, p_.data.vertices)):
                kb.data[i].co = o.data.vertices[i].co + (a.co - b_.co) / 2
            O.remove(z_)
            O.remove(p_)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        tails.append(o)
        p = tail(0.10, 0.02)
        bt = cyl("btn", (p[0], p[1] - 0.006, p[2] - 0.01), 0.0105, 0.006, gold, rot=(PI / 2, 0, 0), verts=20)
    for o in tails:
        k = o.data.shape_keys.key_blocks
        ANIM.append(lambda t, k=k: (setattr(k["c"], "value", 0.55 * math.cos(t * 1.5) * (0.6 + 0.4 * math.sin(t * 0.6))), setattr(k["s"], "value", 0.55 * math.sin(t * 1.5))))
    # standing collar
    nk, n1 = bone_world(rig, "neck01", tail=False), bone_world(rig, "neck01", tail=True)
    ax = (n1 - nk).normalized()
    co = grid("collar", 48, 6, lambda u, v: tuple(nk + ax * (-0.030 + v * 0.078) + Vector((math.sin((u - 0.5) * 5.4) * (0.082 - 0.004 * v), -math.cos((u - 0.5) * 5.4) * (0.080 + 0.004 * v) + 0.010, 0))), [cloth_m])
    co.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return rig


def breath(rig, names=("chest", "spine02", "spine01")):
    """Live figure: a slow breath and a slight turn of the head and shoulders."""
    pb = {n: rig.pose.bones.get(n) for n in ("spine02", "head", "spine03")}
    b0 = {n: p.matrix_basis.copy() for n, p in pb.items() if p}

    def f(t):
        for n, ang, ax in (("spine02", math.radians(0.8) * math.sin(t * 1.7), "X"), ("spine03", math.radians(0.7) * wob(t, 4, 0.3), "Y"), ("head", math.radians(4) * wob(t, 5, 0.25), "Y")):
            if pb.get(n):
                pb[n].matrix_basis = b0[n] @ Matrix.Rotation(ang, 4, ax)
    ANIM.append(f)


def rowboat(loc, yaw, sail=False):
    wd = scanned("boatwood", "weathered_planks", 1.4, tint=(0.55, 0.42, 0.30))
    P = [grid("hull", 24, 10, lambda u, v: ((1.0 * max(0.0, math.sin(u * PI)) ** 0.55) * math.sin((v - 0.5) * PI), (u - 0.5) * 6.4, 0.62 - 1.0 * math.cos((v - 0.5) * PI) * max(0.0, math.sin(u * PI)) ** 0.35 + 0.35 * abs(u - 0.5) ** 2 * 4), [wd])]
    P += [box("thwart", (0, y, 0.38), (1.7, 0.26, 0.05), wd) for y in (-1.6, 0, 1.5)]
    if sail:
        P.append(rod("bmast", (0, 0.8, 0), (0, 0.6, 6.2), 0.06, wd))
        P.append(grid("lug", 12, 12, lambda u, v: (0.55 * math.sin(u * PI) * math.sin(v * PI), 0.9 - u * 3.6, 5.9 - 0.6 * u - v * (4.4 - 0.4 * u)), [ship.sail_mat()], uv=True))
    o = join(P, "rowboat")
    o.location, o.rotation_euler.z = loc, yaw
    C = people.cast("sea1", "sea2")
    for n, y in (("sea1", -1.2), ("sea2", 1.0)):
        c = inst(C[n], (0, y, -0.05), 0.3)
        c.parent = o
    rock(o, 3.0, 1.5, 0.08, 3.2, yaw * 3)
    return o


def harbour(z=-3.4):
    """A crowded roadstead of the 1820s beyond a stone quay: ships at anchor, two under way, boats pulling between them."""
    hdri("kloofendal_misty_morning_puresky", 0.80, 250, tint=(1.0, 0.94, 0.86))
    living_ships()
    A = ship.make_ship("furled", brace=0.05, name="moored")
    B = ship.make_ship("furled", brace=-0.1, seed=4, name="moored2")
    F = ship.make_ship("full", brace=0.4, name="sailing")
    spots = [(A, -34, 92, 1.95, 0.80), (B, 40, 128, 1.15, 0.95), (A, 6, 205, 1.7, 1.0), (B, -88, 215, 1.35, 1.0), (A, 100, 250, 1.8, 1.0), (B, -28, 320, 1.4, 1.0), (A, 52, 370, 1.75, 1.0), (B, -140, 360, 1.6, 1.0), (F, 78, 470, 2.2, 1.0), (F, -84, 520, -1.0, 1.0)]
    seen = set()
    for i, (o, x, y, yaw, s) in enumerate(spots):
        c = o if o.name not in seen else inst(o, (0, 0, 0))
        seen.add(o.name)
        c.scale, c.location, c.rotation_euler = (s, s, s), (x, y, z), (0, 0, yaw)
        rock(c, 0.7, 0.25, 0.10, 6 + i % 3, i * 1.3)
        if o is F:
            d = Matrix.Rotation(yaw, 3, "Z") @ Vector((0, 1, 0)) * 2.4
            p0 = c.location.copy()
            ANIM.append(lambda t, c=c, d=d, p0=p0: setattr(c, "location", (p0.x + d.x * t, p0.y + d.y * t, c.location.z)))
    for x, y, yaw, sl in ((-9, 34, 1.2, False), (12, 52, -1.0, False), (22, 80, 0.8, True), (-24, 60, 2.2, True), (3, 95, 1.7, False)):
        o = rowboat((x, y, z + 0.05), yaw, sl)
        d = Matrix.Rotation(yaw, 3, "Z") @ Vector((0, 1, 0)) * (1.1 if sl else 0.7)
        p0 = o.location.copy()
        ANIM.append(lambda t, o=o, d=d, p0=p0: setattr(o, "location", (p0.x + d.x * t, p0.y + d.y * t, o.location.z)))
    w = sea(120, 16, 0.30, 4, 9, col=(0.025, 0.050, 0.052))
    w.location = (0, 540, z)
    water_moves((0.3, -0.4), 0.9)
    hill = scanned("hill", "grass_ground", 30, tint=(0.40, 0.42, 0.33))
    grid("far", 120, 16, lambda u, v: (-900 + u * 1800, 700 + v * 260, -6 + 62 * v ** 0.8 * (0.5 + 0.28 * math.sin(u * 9 + 1) + 0.2 * math.sin(u * 23))), [hill])
    haze((0, 420, 30), (2200, 760, 120), 0.0010, (0.95, 0.90, 0.85))
    sun(17, 235, 3.6, (1, 0.80, 0.56), 1.5)
    gulls(11, (0, 60, 12), (40, 35, 9))
    stone = scanned("quay", "white_sandstone_blocks_02", 2.6, tint=(0.52, 0.49, 0.44), bump=0.9)
    cob = scanned("cobbles", "cobblestone_embedded_asphalt", 2.4, tint=(0.62, 0.58, 0.52), bump=1.0)
    box("quayfloor", (0, -8, -0.25), (60, 22, 0.5), cob)
    box("quaywall", (0, 2.4, -2.2), (60, 1.0, 4.0), stone)
    return stone


def c12():
    D = 4.8
    stone = harbour()
    box("parapet", (0, 2.2, 0.36), (60, 0.55, 0.72), stone, bevel=0.03)
    box("coping", (0, 2.2, 0.79), (60, 0.74, 0.14), stone, bevel=0.03)
    iron = plain("bollard", (0.035, 0.033, 0.03), 0.5, metal=0.6)
    cyl("bollard", (1.9, 0.9, 0.35), 0.17, 0.75, iron, r2=0.13)
    ball("bcap", (1.9, 0.9, 0.74), 0.19, iron, scale=(1, 1, 0.6))
    breath(captain())
    camera((0, -5, 2), (0, 5, 1.5), 58, dof=4.4, fstop=5.6)
    dolly((1.45, -4.5, 1.86), (0.22, 3.0, 1.86), (1.02, -3.9, 1.84), (0.16, 3.0, 1.88), D)
    return D


def c13():
    """An idea made real: a ball hoisted up its mast on a signal tower above the harbour."""
    D = 5.4
    stone = harbour(-14)
    wood, dark = plain("mastw", (0.42, 0.36, 0.28), 0.55), scanned("ballcanvas", "rough_linen", 0.7, tint=(0.085, 0.030, 0.024), rough=0.7, bump=0.7, mono=True)
    iron, hemp = plain("iron", (0.05, 0.048, 0.045), 0.5, metal=0.7), plain("hemp", (0.30, 0.22, 0.13), 0.9)
    drop("quayfloor", "quaywall")
    cyl("tower", (0, 0, -8), 3.5, 16, stone, verts=64)
    cyl("cornice", (0, 0, -0.1), 3.75, 0.35, stone, verts=64)
    for k in range(20):
        a = TAU * k / 20
        rod("post", (math.cos(a) * 3.35, math.sin(a) * 3.35, 0), (math.cos(a) * 3.35, math.sin(a) * 3.35, 1.05), 0.028, iron)
    for z in (0.55, 1.05):
        ring("railr", (0, 0, z), 3.35, 0.024, iron)
    cyl("mast", (0, 0, 5.2), 0.13, 10.4, wood, verts=24)
    cyl("step", (0, 0, 0.2), 0.34, 0.4, iron)
    for a in (0, PI / 2):
        rod("arm", (-math.cos(a) * 0.8, -math.sin(a) * 0.8, 9.6), (math.cos(a) * 0.8, math.sin(a) * 0.8, 9.6), 0.028, iron)
    ball("truck", (0, 0, 10.45), 0.13, plain("tr", (0.6, 0.38, 0.1), 0.4, metal=0.8))
    e = link(O.new("lift", None))
    b = [ball("timeball", (0, 0, 0), 0.76, dark, seg=64)] + [ring("seam", (0, 0, 0), 0.765, 0.009, plain("seamr", (0.02, 0.01, 0.008), 0.7), rot=(PI / 2, 0, k * PI / 8)) for k in range(8)] + [cyl("eye", (0, 0, 0.76), 0.2, 0.08, iron), cyl("eye", (0, 0, -0.76), 0.2, 0.08, iron)]
    for o in b:
        o.parent = e
    z = lambda t: 3.0 + 4.9 * ease(t / 5.0)
    ANIM.append(lambda t: setattr(e, "location", (0, 0, z(t))))
    rope = cyl("halyard", (0.16, 0.0, 0), 0.012, 1.0, hemp)
    down = cyl("halyard", (0.30, -0.35, 4.9), 0.012, 9.6, hemp)
    down.rotation_euler = (0.09, 0.0, 0)
    ANIM.append(lambda t: (setattr(rope, "location", (0.10, 0, (z(t) + 9.6) / 2 + 0.38)), setattr(rope, "scale", (1, 1, max(0.05, 9.6 - z(t) - 0.76)))))
    C = people.cast("sea1", "sea3", "gent")
    for i, (n, x, y, yaw) in enumerate((("sea3", 0.55, -1.15, PI + 0.2), ("sea1", -1.9, 0.6, 2.6), ("gent", 2.1, 0.7, 2.2))):
        sway(inst(C[n], (x, y, 0.08), yaw), 1.0, i * 9)
    idle_all(1, 0.6)
    camera((0, 0, 0), (0, 1, 0), 34)
    dolly((3.6, -10.8, 2.0), (0.35, 3, 4.6), (2.6, -9.6, 3.4), (0.25, 3, 5.9), D)
    return D


# ---------------------------------------------------------------- 14-15: Greenwich
def time_ball(e_loc, dist, start, dur=1.15):
    """The Greenwich ball as its own object: held at the top, then released, checked softly at the foot."""
    dark = scanned("ballcanvas", "rough_linen", 0.7, tint=(0.085, 0.030, 0.024), rough=0.7, bump=0.7, mono=True)
    e = link(O.new("lift", None))
    for o in [ball("timeball", (0, 0, 0), 0.76, dark, seg=64)] + [ring("seam", (0, 0, 0), 0.765, 0.009, plain("seamr", (0.02, 0.01, 0.008), 0.7), rot=(PI / 2, 0, k * PI / 8)) for k in range(8)]:
        o.parent = e

    def f(t):
        u = max(0.0, min(1.0, (t - start) / dur))
        k = u * u * 1.18 if u < 0.80 else 1 - (1 - 0.80 ** 2 * 1.18) * ((1 - u) / 0.20) ** 1.6
        e.location = (e_loc[0], e_loc[1], e_loc[2] - dist * min(1, k))
    ANIM.append(f)
    return e


def c14():
    D = 6.7
    living_ships()
    scene_i(timeball=False)
    time_ball((-6.1, 2.4, 21.35), 3.75, 4.75)
    i = 0
    for o in scene.objects:
        if o.type == "MESH" and o.data.shape_keys and "fc" in o.data.shape_keys.key_blocks:
            rock(o, 0.6, 0.2, 0.08, 6, i)
            if o.name.startswith("under_way"):
                d = Matrix.Rotation(o.rotation_euler.z, 3, "Z") @ Vector((0, 1, 0)) * 2.6
                p0 = o.location.copy()
                ANIM.append(lambda t, o=o, d=d, p0=p0: setattr(o, "location", (p0.x + d.x * t, p0.y + d.y * t, o.location.z)))
            i += 1
    water_moves((0.5, 0), 0.8)
    gulls(5, (-12, -45, 24), (25, 20, 5))
    dolly((-12.8, 15.2, 22.6), (-7.1, 2.4, 19.9), (-11.4, 12.2, 21.9), (-7.0, 2.4, 19.7), 6.0)
    return D


def greenwich_hill(rise=30.5, start=0.45, dur=1.15, trees_from=0):
    """The park, the house and its time ball, drawn close, seen from the river."""
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.85, 120, tint=(1.0, 0.95, 0.87))
    sun(38, 160, 3.8, (1, 0.88, 0.70), 0.8)
    grass = scanned("park", "grass_ground", 7, tint=(0.42, 0.50, 0.26), bump=0.6)
    # the hill, drawn close: x across, +y away from the ship; the house faces the river (-y)
    hz = lambda x, y: -2.5 + rise * (1 / (1 + math.exp(-(y - 72) / 8))) + 1.2 * math.sin(x * 0.05)
    grid("hill", 110, 90, lambda u, v: ((u - 0.5) * 700, 36 + v * 300, hz((u - 0.5) * 700, 36 + v * 300)), [grass])
    X, Y, Z = 2.0, 108.0, hz(0, 108) - 0.4
    flamsteed(Matrix.Translation((X, Y, Z)), timeball=False)
    time_ball((X - 6.1, Y + 2.4, Z + 21.35), 3.75, 0.45, 1.15)
    T = [tree(s, 12) for s in (1, 2, 3)]
    r = random.Random(4)
    for i in range(230):
        x, y = r.uniform(-120, 120), r.uniform(42, 124) if i > 70 else r.uniform(39, 47)
        if abs(x - X) < 15 and y > 66 or y < trees_from:
            continue
        inst(T[i % 3], (x, y, hz(x, y) - 0.4), r.uniform(0, 6), r.uniform(0.55, 1.05) if y > 47 else r.uniform(0.5, 0.8))
    for i, t_ in enumerate(T):
        t_.location = (-60 - 20 * i, 80, hz(-60, 80))
    box("embankment", (0, 36.5, -2.0), (700, 1.2, 3.4), scanned("bank", "white_sandstone_blocks_02", 3.0, tint=(0.26, 0.25, 0.21)))
    sea(80, 14, 0.25, 4, 5, col=(0.045, 0.055, 0.045), rough=0.12).location.z = -3.2
    water_moves((0.8, 0), 0.8)


def c15():
    D = 2.4
    greenwich_hill()
    # our deck: planking, bulwark with a rail, shrouds, a table with the clock, the sailor bending to set it
    dk = scanned("deckp", "wood_floor_deck", 2.2, tint=(0.95, 0.85, 0.7))
    red, tar = scanned("bulw", "wood_table_worn", 1.6, tint=(0.70, 0.26, 0.17), rough=0.6), plain("tar", (0.02, 0.017, 0.014), 0.6)
    e = link(O.new("deck", None))
    P = [box("deckf", (0, 0, -0.05), (16, 5.4, 0.1), dk), box("bulwark", (0, 2.55, 0.38), (16, 0.16, 0.76), red), box("caprail", (0, 2.55, 0.80), (16, 0.36, 0.09), tar, bevel=0.02)]
    P.append(lines("shrouds", [[(3.0 + i * 0.55, 2.75, 1.0), (4.6, 1.6, 16)] for i in range(5)] + [[(3.0 + (4.6 - 3.0) * k / 40, 2.75 - 1.15 * k / 40, 1 + 15 * k / 40), (5.2 + (4.6 - 5.2) * k / 40, 2.75 - 1.15 * k / 40, 1 + 15 * k / 40)] for k in range(1, 30)], 0.018, plain("rope", (0.035, 0.026, 0.018), 0.9)))
    P.append(box("skylight", (0.35, 0.55, 0.42), (1.2, 0.8, 0.84), scanned("oak", "weathered_planks", 1.1, tint=(0.62, 0.45, 0.30)), bevel=0.03))
    P.append(box("skytop", (0.35, 0.55, 0.86), (1.42, 1.02, 0.06), scanned("skyt", "wood_table_worn", 0.9, tint=(0.7, 0.42, 0.25)), bevel=0.015))
    ch, zc, rg, _ = chrono_box((0.16, 0.36, 0.892), 0.25, lid=1.75, s=0.24)
    bpy.context.view_layer.update()
    dial(ch, zc, rg, s=0.24, hour=1, minute=0, sec=0)
    rig, parts, objs = people.brit((-0.62, 0.44, 0.0), 1.66, coat=(0.012, 0.018, 0.05), legs=(0.58, 0.54, 0.45), hatk="round", pose_name="operate", age="middle", seed=31, garment="male_casualsuit01", look=0.55, tilt=-0.05)
    objs["male_casualsuit01"].data.materials[0] = wool("jacket", (0.012, 0.018, 0.045))
    breath(rig)
    for o in list(scene.objects):
        if o.parent is None and (o in P or o is ch or o is rig):
            o.parent = e
    rock(e, 0.35, 0.2, 0.03, 5.5)
    haze((0, 200, 30), (900, 330, 90), 0.0007, (0.86, 0.87, 0.88))
    camera((0.55, -1.75, 1.78), (-0.1, 30, 7), 45, dof=3.6, fstop=11)
    dolly((0.52, -2.75, 1.66), (-1.4, 30, 7.6), (0.42, -2.55, 1.68), (-1.5, 30, 7.7), D)
    return D


def c15_v2():
    """The chronometer at one o'clock on a ship's desk in daylight; behind it, on the hill, the ball falls."""
    D = 2.4
    greenwich_hill(8.0, 0.5, 1.3, 68)
    oak = scanned("desk", "wood_table_worn", 0.9, tint=(0.72, 0.46, 0.28), rough=0.5)
    red, tar = scanned("bulw", "wood_table_worn", 1.6, tint=(0.70, 0.26, 0.17), rough=0.6), plain("tar", (0.02, 0.017, 0.014), 0.6)
    e = link(O.new("deck", None))
    e.location = (0, 30, 0)  # lying close under the bank
    tilt = math.radians(38)  # a sloping chart desk, so the dial faces us
    d = link(O.new("slope", None), e)
    d.location, d.rotation_euler = (0, 0, 0.9), (tilt, 0, 0)
    P = [box("deskt", (0, -0.05, -0.02), (1.5, 0.50, 0.04), oak, bevel=0.006), box("ledge", (0, -0.29, 0.008), (1.5, 0.025, 0.03), oak, bevel=0.004)]
    for o in P:
        o.parent = d
    for o in (box("bulwark", (0, 1.6, 0.38), (16, 0.16, 0.9), red), box("caprail", (0, 1.6, 0.86), (16, 0.36, 0.09), tar, bevel=0.02)):
        o.parent = e
    ch, zc, rg, _ = chrono_box((0, 0, 0), 0.10, lid=1.95, s=0.2)
    bpy.context.view_layer.update()
    dial(ch, zc, rg, hour=1, minute=0, sec=59.5)  # reaches 60 as the ball is let go
    ch.parent = d
    tick()
    for o in O:  # this close, the brass rings need a smooth outline
        if o.name.split(".")[0] in ("bezel", "gimbal"):
            o.modifiers.new("round", "SUBSURF").render_levels = 2
    foot = [Vector((0.41 + i * 0.13, 1.7, 0.9)) for i in range(3)]
    head = Vector((1.5, 1.5, 9))
    lines("shrouds", [[p, head] for p in foot] + [[p.lerp(head, k * 0.045) for p in foot] for k in range(1, 16)], 0.011, tar).parent = e
    rock(e, 0.25, 0.15, 0.004, 5.5)
    haze((0, 200, 30), (900, 330, 90), 0.0007, (0.86, 0.87, 0.88))
    camera((0, 0, 0), (0, 1, 0), 72, dof=0.72, fstop=40)
    dolly((0.05, 29.22, 1.12), (-0.35, 40, 1.87), (0.04, 29.31, 1.115), (-0.35, 40, 1.87), D)
    return D


# ---------------------------------------------------------------- 16: New York, about 1880
def western_union():
    """The Western Union Telegraph Building of 1875, 195 Broadway: 43 m walls in banded brick and granite, a three-storey
    mansard, and the corner clock tower rising to 70 m, whose staff carried the noon time ball from 1877. Front at -y."""
    brick, gran = scanned("wubrick", "red_brick", 1.7, tint=(0.62, 0.42, 0.34), bump=0.6), scanned("wugranite", "white_sandstone_blocks_02", 3.0, tint=(0.66, 0.63, 0.58), bump=0.5)
    slate, iron = scanned("wuslate", "roof_slates_02", 2.2, tint=(0.5, 0.5, 0.54)), plain("wuiron", (0.06, 0.058, 0.055), 0.6, metal=0.5)
    gl, wh = plain("wug", (0.012, 0.016, 0.02), 0.07), plain("wuw", (0.5, 0.48, 0.43), 0.5)
    P = [box("wub", (0, 23, 21.5), (23, 46, 43), brick)]
    lev = [0, 6.5, 12, 17, 22, 27, 32, 43]
    for z in lev[1:]:
        P.append(box("band", (0, 23, z), (24.0, 47, 0.7), gran, bevel=0.08))
    for z in range(8, 43, 2):
        P.append(box("stripe", (0, 23, z + 0.4), (23.12, 46.12, 0.32), gran))

    def bay(cx, cy, z, w, h, side):  # side 0 = front (-y), 1 = +x, -1 = -x
        d = lambda q: (cx, cy - q, z) if side == 0 else (cx + side * q, cy, z)
        sz = lambda a, t, c: (a, t, c) if side == 0 else (t, a, c)
        P.append(box("sur", d(0.10), sz(w + 0.7, 0.3, h + 0.7), gran, bevel=0.03))
        P.append(box("gl", d(0.22), sz(w, 0.12, h), gl))
        P.append(box("mul", d(0.29), sz(0.09, 0.06, h), wh))
        P.append(box("mulh", d(0.29), sz(w, 0.06, 0.09), wh))
        P.append(cyl("arch", d(0.12)[:2] + (z + h / 2,), w / 2 + 0.3, 0.3, gran, rot=(PI / 2, 0, 0) if side == 0 else (0, PI / 2, 0), verts=24))
        P.append(cyl("archg", d(0.24)[:2] + (z + h / 2,), w / 2, 0.12, gl, rot=(PI / 2, 0, 0) if side == 0 else (0, PI / 2, 0), verts=24))
    for a, b in zip(lev, lev[1:]):
        h = (b - a) * 0.52
        for i in range(5):
            bay(-9.0 + i * 4.5, 0, (a + b) / 2 - 0.3, 2.1, h, 0)
        for i in range(10):
            for s in (-1, 1):
                bay(s * 11.5, 2.6 + i * 4.5, (a + b) / 2 - 0.3, 2.1, h, s)
    # mansard: steep slate sides, two rows of dormers, iron cresting
    M0, M1 = (11.7, 0.0, 46.0, 43.6), (8.4, 3.6, 42.6, 57.5)
    vs = [(sx * M[0], y, M[3]) for M in (M0, M1) for sx, y in ((-1, M[1]), (1, M[1]), (1, M[2]), (-1, M[2]))]
    P.append(mesh("mansard", vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], slate, smooth=False))
    for row, z in enumerate((46.4, 51.8)):
        k = (z - 43.6) / 13.9
        w = 1.9 - 0.4 * row
        for i in range(4 if row == 0 else 3):
            x = (i - (3 if row == 0 else 2) / 2) * 5.0
            y = 3.6 * k
            P += [box("dorm", (x, y + 0.9, z), (w + 0.7, 2.6, 3.2), gran, bevel=0.05), box("dg", (x, y - 0.42, z), (w * 0.8, 0.12, 2.2), gl), mesh("ped", [(x - w * 0.8, y - 0.5, z + 1.6), (x + w * 0.8, y - 0.5, z + 1.6), (x, y - 0.5, z + 2.9), (x - w * 0.8, y + 2.6, z + 1.6), (x + w * 0.8, y + 2.6, z + 1.6), (x, y + 2.6, z + 2.9)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], gran, smooth=False)]
        for i in range(8):
            y = 4.6 + i * 5.2
            for s in (-1, 1):
                x = s * (11.7 - 3.3 * k)
                P += [box("dorm", (x - s * 0.9, y, z), (2.6, w + 0.7, 3.2), gran, bevel=0.05), box("dg", (x + s * 0.42, y, z), (0.12, w * 0.8, 2.2), gl)]
    for s in (-1, 1):
        P.append(lines("crest", [[(s * 8.4, 3.6 + j * 0.8, 57.5), (s * 8.4, 3.6 + j * 0.8, 58.6)] for j in range(49)] + [[(s * 8.4, 3.6, 58.3), (s * 8.4, 42.6, 58.3)]], 0.05, iron))
    # clock tower at the Broadway front
    P += [box("ct", (0, 3.4, 52.5), (6.4, 6.4, 19), gran), box("ctc", (0, 3.4, 53.2), (7.3, 7.3, 0.6), gran, bevel=0.1), box("ctc2", (0, 3.4, 59.6), (7.6, 7.6, 0.7), gran, bevel=0.12), box("ctc3", (0, 3.4, 62.2), (6.8, 6.8, 0.5), gran, bevel=0.1)]
    face, ink = plain("clockface", (0.70, 0.67, 0.58), 0.5), plain("clockink", (0.01, 0.01, 0.012), 0.5)
    for ax in range(4):
        R_ = Matrix.Translation((0, 3.4, 56.3)) @ Matrix.Rotation(ax * PI / 2, 4, "Z")
        for o in [cyl("cf", (0, -3.3, 0), 1.75, 0.1, face, rot=(PI / 2, 0, 0), verts=48), ring("cr", (0, -3.34, 0), 1.85, 0.12, gran, rot=(PI / 2, 0, 0)), box("hh", (0, -3.40, 0.45), (0.16, 0.05, 1.1), ink), box("mh", (0, -3.42, 0.70), (0.10, 0.05, 1.55), ink)] + [box("tick", (math.sin(TAU * i / 12) * 1.5, -3.38, math.cos(TAU * i / 12) * 1.5), (0.08, 0.04, 0.32), ink, rot=(0, TAU * i / 12, 0)) for i in range(12)]:
            o.matrix_world = R_ @ o.matrix_basis
            P.append(o)
    P.append(mesh("spire", [(-3.2, 0.2, 62.4), (3.2, 0.2, 62.4), (3.2, 6.6, 62.4), (-3.2, 6.6, 62.4), (-0.8, 2.6, 68.4), (0.8, 2.6, 68.4), (0.8, 4.2, 68.4), (-0.8, 4.2, 68.4)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], slate, smooth=False))
    P += [box("gal", (0, 3.4, 68.6), (2.3, 2.3, 0.35), gran, bevel=0.05), cyl("staff", (0, 3.4, 73.4), 0.10, 9.6, plain("wustaff", (0.55, 0.52, 0.46), 0.5)), ball("knob", (0, 3.4, 78.3), 0.2, plain("wugilt", (0.6, 0.38, 0.1), 0.4, metal=0.8))]
    return join(P, "western_union")


def c16():
    D = 3.8
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.80, 20, tint=(1.0, 0.94, 0.85), sat=0.85)
    sun(46, 215, 4.0, (1, 0.88, 0.70), 0.8)
    western_union()
    cop = plain("copper", (0.42, 0.17, 0.075), 0.32, metal=0.95)
    b = ball("timeball", (0, 3.4, 77.2), 0.535, cop, seg=48)
    move(b, lambda t: (0, 0, -6.5 * min(1.0, 0.5 * 1.45 * max(0, t - 0.7) ** 2 / 3.6)))
    r = random.Random(12)
    roof, tin = plain("tar", (0.055, 0.05, 0.047), 0.95), plain("tincornice", (0.22, 0.17, 0.12), 0.8)
    cols = [(0.30, 0.13, 0.085), (0.40, 0.33, 0.25), (0.24, 0.12, 0.09), (0.36, 0.30, 0.25), (0.20, 0.13, 0.10)]
    wm = [windows_mat(f"ny{i}", 0.0, (2.0, 3.9), c, frac=0.46) for i, c in enumerate(cols)]
    pots = scanned("chimney", "red_brick", 1.2, tint=(0.55, 0.4, 0.35))
    for side in (-1, 1):  # both sides of Broadway, and blocks behind
        for col in range(9):
            y = -115.0
            while y < 330:
                w, h = r.uniform(8, 15), r.uniform(14, 23)
                x = side * (11 + 13) + (0 if col == 0 else side * col * 27) - (0 if side < 0 else -12)
                if not (abs(x) < 30 and -4 < y + w / 2 < 52) and not (col == 0 and side < 0 and y > -8 and y < 50 and x > -13):
                    box("house", (x, y + w / 2, h / 2), (24, w - 0.1, h), wm[r.randrange(5)])
                    box("hroof", (x, y + w / 2, h + 0.14), (23.4, w - 0.5, 0.12), roof)
                    box("hcorn", (x, y + w / 2, h - 0.3), (25.2, w, 0.9), tin)
                    for q in (-7, 7):
                        if r.random() < 0.7:
                            box("stack", (x + q, y + 1.0, h + 1.3), (1.5, 0.8, 2.6), pots)
                y += w
    st = scanned("street", "cobblestone_embedded_asphalt", 3, tint=(0.5, 0.47, 0.43))
    box("ground", (0, 200, -0.2), (1600, 1400, 0.4), st)
    wood = scanned("pole", "weathered_planks", 1.4, tint=(0.4, 0.3, 0.22))
    wires, prev = [], None
    for k in range(9):  # telegraph poles, many cross-arms
        x, y = -13.5, -100 + k * 24
        rod("tpole", (x, y, 0), (x, y, 25), 0.2, wood, 10)
        arm = []
        for a in range(8):
            z = 24.4 - a * 0.75
            box("arm", (x, y, z), (3.0, 0.12, 0.14), wood)
            arm += [Vector((x + q, y, z + 0.12)) for q in (-1.4, -0.9, -0.45, 0.45, 0.9, 1.4)]
        if prev:
            wires += [sagged(p, q, 0.35, 8) for p, q in zip(prev, arm)]
        prev = arm
    lines("twires", wires, 0.012, plain("wire", (0.02, 0.02, 0.02), 0.6))
    haze((0, 250, 40), (1700, 1100, 120), 0.0005, (0.90, 0.86, 0.80))
    gulls(6, (6, 40, 66), (26, 30, 7), 5)
    camera((0, 0, 0), (0, 1, 0), 82)
    dolly((26, -92, 53), (0.8, 4, 64.5), (21, -85, 56), (0.4, 4, 65.5), D)
    return D


# ---------------------------------------------------------------- 17-18: Times Square, 1907
TH = 110.0  # the tower's roof above the street; the flagpole top is about 128 m


def times_tower(pole_light=14000):
    """The Times building of 1904 from the square: a trapezoid 6.1 m wide at its north end (y 0), 17.8 m at 42nd Street
    (y 42), 69 m high, with the campanile-like tower over the southern 18 m."""
    stone, brick = scanned("limestone", "white_sandstone_blocks_02", 3.0, tint=(0.70, 0.62, 0.50), bump=0.5), windows_mat("times", 0.42, (2.05, 3.9), (0.42, 0.36, 0.28), strength=4.0, frac=0.46, seed=2)
    wt = lambda y: 3.05 + (8.9 - 3.05) * y / 42

    def prism(y0, y1, z0, z1, g, m, name):
        a, b = wt(y0) + g, wt(y1) + g
        return mesh(name, [(sx * w, y, z) for z in (z0, z1) for sx, w, y in ((-1, a, y0 - g), (1, a, y0 - g), (1, b, y1 + g), (-1, b, y1 + g))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m, smooth=False)
    prism(0, 42, 0, 69, 0, brick, "shaft")
    prism(24, 42, 69, TH, 0, brick, "tower")
    for z0, z1, g in ((0, 1.2, 0.35), (12.5, 13.5, 0.8), (13.5, 14.0, 0.45), (52, 52.7, 0.6), (66.2, 67, 0.5), (67, 68.4, 1.3), (68.4, 70.2, 0.45)):
        prism(0, 42, z0, z1, g, stone, "course")
    for z0, z1, g in ((74, 74.7, 0.5), (88, 88.8, 0.6), (102, 103, 0.8), (103, 104.6, 1.9), (104.6, 106, 1.2), (109.2, 110.0, 0.8), (110, 111.2, 0.25)):
        prism(24, 42, z0, z1, g, stone, "tcourse")
    lit = glow("archlight", (1, 0.62, 0.28), 1.3)
    for y0, y1, z0, z1, n in ((0, 0, 14, 66, 3), (24, 24, 75, 102, 5)):
        w = wt(y0)
        for i in range(n + 1):  # north-face piers
            x = -w + 2 * w * i / n
            box("pier", (x, y0 - 0.18, (z0 + z1) / 2), (0.62, 0.5, z1 - z0), stone, bevel=0.05)
    for i in range(5):  # tall arched windows under the tower's crown
        x = -10.4 / 2 + 10.4 * i / 4
        box("aw", (x, 23.72, 95), (1.35, 0.3, 9.5), lit)
        cyl("awt", (x, 23.72, 99.75), 0.675, 0.3, lit, rot=(PI / 2, 0, 0), verts=24)
        box("amull", (x, 23.55, 95.3), (0.12, 0.1, 10), stone)
    for i in range(13):  # brackets of the great cornice
        x = -(wt(24) + 0.4) + 2 * (wt(24) + 0.4) * i / 12
        box("bracket", (x, 23.0, 102.2), (0.45, 1.5, 2.2), stone, bevel=0.1)
    for sx in (-1, 1):  # corner turrets
        for y in (24, 42):
            cyl("turret", (sx * (wt(y) - 0.4), y + (0.4 if y == 24 else -0.4), 112.3), 0.95, 5, stone, verts=8, smooth=False)
            cyl("tcap", (sx * (wt(y) - 0.4), y + (0.4 if y == 24 else -0.4), 115.7), 1.15, 2.4, stone, verts=8, r2=0.05, smooth=False)
    pole = plain("pole", (0.60, 0.56, 0.48), 0.45)
    cyl("flagpole", (0, 33, 119), 0.17, 18, pole, verts=24, r2=0.10)
    ball("truck", (0, 33, 128.1), 0.24, plain("gilt", (0.7, 0.45, 0.15), 0.3, metal=0.9))
    # floodlight on the crown, so the pole reads against the night
    for sx in (-1, 1):
        spot("crown", (sx * 5.5, 29, 111.6), (0, 33, 122), pole_light, (1, 0.74, 0.46), 34, 0.8, 0.5)
        area("wash", (sx * 26, -10, 62), (sx * 2, 26, 98), 10, 26000, (1, 0.70, 0.42))
    return stone


def ball_1907(power=2600):
    """Iron ribs, wooden shell, a hundred 25-watt bulbs, 5 ft across; at the origin of the returned empty."""
    e = link(O.new("ball1907", None))
    rb = 0.76
    iron, wood = plain("iron", (0.05, 0.048, 0.045), 0.5, metal=0.7), scanned("staves", "weathered_planks", 0.6, tint=(0.55, 0.42, 0.3))
    P = [ball("shell", (0, 0, 0), rb * 0.90, wood, seg=40)] + [ring("rib", (0, 0, 0), rb, 0.017, iron, rot=(PI / 2, 0, k * PI / 10)) for k in range(10)]
    bulb, ga = glow("bulb", (1.0, 0.66, 0.32), 220), PI * (3 - 5 ** 0.5)
    for i in range(100):
        z = 1 - 2 * (i + 0.5) / 100
        n = Vector(((1 - z * z) ** 0.5 * math.cos(ga * i), (1 - z * z) ** 0.5 * math.sin(ga * i), z))
        P.append(ball("bulb", n * (rb + 0.075), 0.040, bulb, seg=10))
    P.append(point("ballglow", (0, -1.3, 0), power, (1, 0.62, 0.28), 0.7))
    for o in P:
        o.parent = e
    return e


def night_sky():
    """City night: warm light pollution low down, deep blue overhead."""
    world((0.012, 0.016, 0.034), 1.0)
    nt = scene.world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    co, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(co.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs[2], rp.inputs[0])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.085, 0.052, 0.034, 1)
    el[1].position, el[1].color = 0.75, (0.006, 0.010, 0.026, 1)
    m = el.new(0.22)
    m.color = (0.026, 0.024, 0.036, 1)
    nt.links.new(rp.outputs[0], bg.inputs["Color"])


def longacre(crowd=900, seed=3):
    """The square north of the tower at night, 31 December 1907: lit fronts, lamps, streetcar wires left out, no signs."""
    night_sky()
    r = random.Random(seed)
    box("square", (0, 60, -0.2), (900, 1100, 0.4), scanned("paving", "asphalt_02", 7, tint=(0.55, 0.50, 0.44), rough=0.35))
    for side in (-1, 1):
        y, i = -190.0, 0
        while y < 420:
            w, h = r.uniform(12, 26), r.choice((16, 20, 24, 30, 36, 44))
            x = side * (30 + 0.02 * (y + 190) + 13)
            box("block", (x, y + w / 2, h / 2), (26, w - 0.4, h), windows_mat(f"bl{side}{i}", r.uniform(0.3, 0.7), (r.uniform(1.8, 2.6), r.uniform(3.4, 4.0)), r.choice(((0.16, 0.08, 0.055), (0.22, 0.19, 0.15), (0.12, 0.09, 0.075))), strength=3.6, seed=i * 3.1))
            box("corn", (x, y + w / 2, h), (27.4, w, 0.9), plain("tin", (0.13, 0.11, 0.09), 0.8))
            box("shop", (x - side * 13.1, y + w / 2, 2.3), (0.3, w * 0.84, 3.0), glow(f"shop{side}{i}", (1, r.uniform(0.55, 0.72), 0.28), r.uniform(1.0, 3)))
            y += w
            i += 1
    iron = plain("iron", (0.05, 0.048, 0.045), 0.5, metal=0.7)
    for i in range(26):
        s = -1 if i % 2 else 1
        y = -170 + (i // 2) * 17
        x = s * (13 + 0.03 * (y + 170))
        cyl("post", (x, y, 2.6), 0.10, 5.2, iron, verts=8)
        ball("globe", (x, y, 5.5), 0.34, glow("globe", (1, 0.74, 0.42), 26), seg=16)
        point("lampl", (x, y, 5.3), 1500, (1, 0.68, 0.36), 0.4)


def hatted_crowd(cam_y, n=760, seed=8, near=2.7):
    C = people.cast("m07b", "m07d", "m07e", "m07f", "f07a", "f07b", "f07c", "m07a", "m07c")
    N = list(C)
    r, placed = random.Random(seed), []
    tries = 0
    while len(placed) < n and tries < 60000:
        tries += 1
        d = near + 45 * r.random() ** 1.9
        x = r.uniform(-1, 1) * (0.45 + d * 0.22)
        if any((x - a) ** 2 + (d - b) ** 2 < 0.24 for a, b in placed) or (d < 4.2 and abs(x) < 0.42):
            continue
        placed.append((x, d))
        nm = N[r.choice((0, 0, 1, 1, 2, 2, 3, 3, 4, 5, 6))] if r.random() < 0.93 or d < 4 else N[7 + r.randrange(2)]
        o = inst(C[nm], (x, cam_y + d, 0), PI + r.uniform(-0.25, 0.25), r.uniform(0.95, 1.05))
        if d < 14:
            sway(o, 1.0, tries, 0.5)
    idle_all(3, 0.5)


def street_view(D, crowd=True):
    cy = -172.0
    if crowd:
        hatted_crowd(cy)
        area("faces", (0, cy + 13, 9), (0, cy + 5, 1.4), 8, 900, (1, 0.70, 0.40))
        area("rimL", (-7, cy + 1, 5.5), (0, cy + 5, 1.5), 2.5, 900, (1, 0.72, 0.42))
        area("rimR", (7, cy + 2, 5.0), (0, cy + 5, 1.5), 2.5, 520, (0.55, 0.68, 1.0))
    camera((0, cy, 0.62), (0, 33, 80), 142)
    dolly((0.15, cy - 0.35, 0.60), (0.4, 33, 80.0), (0.0, cy + 0.15, 0.66), (0.2, 33, 81.5), D)


def c18():
    D = 5.2
    longacre()
    times_tower()
    e = ball_1907()
    ANIM.append(lambda t: setattr(e, "location", (0, 33, 126.3 - 1.05 * t)))
    street_view(D)
    falling("snowflakes", 260, ((-12, 12), (-158, -110), (0, 34)), (0.3, 0.1, -0.8), 0.012, [plain("flake", (0.8, 0.85, 0.95), 0.9, emit=0.2)], wobble=0.8)
    return D


def c17a():
    """The empty flagpole: from the square, craning up the tower."""
    D = 3.7
    longacre()
    times_tower(70000)
    camera((0, 0, 0), (0, 1, 0), 135)
    dolly((26, -150, 10), (0, 30, 86), (22, -146, 13), (0, 32, 108), D)
    return D


def roof_and_city(pole_light=70000):
    """The tower's roof with its parapet, and Manhattan running south. Returns the height of the roof deck."""
    stone, R0 = times_tower(pole_light), TH + 1.2
    box("roofdeck", (0, 33, R0 + 0.05), (16, 17.6, 0.15), scanned("gravel", "asphalt_02", 3, tint=(0.9, 0.85, 0.8)))
    for y, w in ((24.2, 12.6), (41.8, 17.4)):
        box("parap", (0, y, R0 + 1.35), (w, 0.45, 0.25), stone, bevel=0.03)
        for i in range(int(w / 0.55)):
            cyl("bal", (-w / 2 + 0.3 + i * 0.55, y, R0 + 0.75), 0.11, 1.0, stone, verts=10, r2=0.08)
    r = random.Random(6)
    ms = [windows_mat(f"city{i}", r.uniform(0.25, 0.6), (r.uniform(2.0, 2.8), 3.8), ((0.10, 0.07, 0.055), (0.13, 0.11, 0.09))[i % 2], strength=5.0, seed=i * 7) for i in range(8)]
    for i in range(900):  # Manhattan running south
        x, y = r.uniform(-900, 900), r.uniform(70, 1900)
        h = r.choice((14, 16, 18, 20, 24, 30, 48)) * r.uniform(0.9, 1.15)
        box("far", (round(x / 34) * 34, round(y / 30) * 30, h / 2), (27, 24, h), ms[i % 8])
    return R0


def c17b():
    """The roof beside the bare pole, the lit city beyond."""
    D = 3.7
    longacre()
    R0 = roof_and_city()
    C = people.cast("m07b", "m07e")
    for i, (n, x, y, yaw) in enumerate((("m07b", -2.4, 30.4, PI - 0.7), ("m07e", 2.6, 31.2, PI + 0.8))):
        sway(inst(C[n], (x, y, R0 + 0.12), yaw), 0.8, i * 7)
    idle_all(1, 0.5)
    lines("halyards", [[(0.22, 32.9, R0 + 1.2), (0.16, 33, 127.4)], [(-0.22, 32.9, R0 + 1.2), (-0.16, 33, 127.4)]], 0.012, plain("hemp", (0.35, 0.27, 0.16), 0.9))
    area("roofl", (-5, 25, TH + 9), (0, 33, TH), 3, 700, (1, 0.72, 0.44))
    camera((0, 0, 0), (0, 1, 0), 33)
    dolly((9.5, 6, TH + 9.5), (-0.6, 40, TH + 6.0), (7.5, 8.5, TH + 8.2), (-0.4, 40, TH + 7.0), D)
    return D


def c18b():
    """The 1907 ball close to: a hundred round glass bulbs on iron and wood, coming down its pole."""
    D = 3.0
    longacre()
    roof_and_city(1500)
    e, rb = link(O.new("ballclose", None)), 0.76
    iron = plain("ironc", (0.075, 0.068, 0.06), 0.45, metal=0.8)
    wood, brass = scanned("staves", "weathered_planks", 0.6, tint=(0.62, 0.44, 0.28)), plain("sock", (0.5, 0.33, 0.12), 0.35, metal=0.9)
    P = [ball("shell", (0, 0, 0), rb * 0.92, wood, seg=64)]
    P += [ring("rib", (0, 0, 0), rb, 0.015, iron, rot=(PI / 2, 0, i * PI / 10)) for i in range(10)]
    for i in range(1, 8):
        z = -rb + 2 * rb * i / 8
        P.append(ring("hoop", (0, 0, z), (rb * rb - z * z) ** 0.5, 0.012, iron))
    for o in P[1:]:
        o.modifiers.new("round", "SUBSURF").render_levels = 2
    bulb = glow("bulbc", (1.0, 0.62, 0.26), 9.0)  # a hot heart in clear glass that is amber at the edge
    nt = bulb.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    lw, rp = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeValToRGB")
    lw.inputs["Blend"].default_value = 0.5
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.06, (1.0, 0.74, 0.38, 1)
    el[1].position, el[1].color = 0.50, (0.10, 0.028, 0.004, 1)
    nt.links.new(lw.outputs["Facing"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Roughness"].default_value = 0.05
    ga = PI * (3 - 5 ** 0.5)
    for i in range(100):
        z = 1 - 2 * (i + 0.5) / 100
        n = Vector(((1 - z * z) ** 0.5 * math.cos(ga * i), (1 - z * z) ** 0.5 * math.sin(ga * i), z))
        s = cyl("socket", n * (rb + 0.025), 0.021, 0.055, brass, verts=16)
        s.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        P += [s, ball("bulb", n * (rb + 0.088), 0.042, bulb, seg=24)]
    for a in (0.5, 2.6, 4.7):
        P.append(lines("tackle", [[(math.cos(a) * 0.45, math.sin(a) * 0.45, 0.60), (math.cos(a) * 0.17, math.sin(a) * 0.17, 9)]], 0.012, plain("hemp", (0.35, 0.27, 0.16), 0.9)))
    P.append(point("bulblight", (-1.5, -2.6, 0.5), 210, (1, 0.66, 0.34), 0.9))  # what the bulbs throw back on the frame
    for o in P:
        o.parent = e
    area("roofl", (-5, 25, TH + 9), (0, 33, TH), 3, 500, (1, 0.72, 0.44))
    ANIM.append(lambda t: setattr(e, "location", (0, 33, 116.75 - 0.36 * t)))
    camera((0, 0, 0), (0, 1, 0), 50)
    dolly((-1.8, 28.7, 115.2), (0.1, 33, 116.0), (-1.7, 28.85, 115.2), (0.1, 33, 115.75), D)
    return D


# ---------------------------------------------------------------- 19: the potato
def c19():
    D = 4.6
    scene_k()
    drop("flakes")
    g = link(O.new("load", None))
    hook = Vector((0, 0, 15.6 + 24))
    g.location = hook
    for o in list(scene.objects):
        if o.name.split(".")[0] in ("potato", "strap", "slings", "hookblock"):
            mw = o.matrix_world.copy() if o.name != "potato" else o.matrix_basis.copy()
            o.parent = g
            o.matrix_parent_inverse = Matrix.Translation(-hook)

    def f(t):
        g.location = hook + Vector((0, 0, 2.9 - 0.62 * t))
        g.rotation_euler = (0.006 * math.sin(t * 0.55), 0.008 * math.sin(t * 0.5 + 1), 0.05 * math.sin(t * 0.33))
    ANIM.append(f)
    i = 0
    for o in list(scene.objects):
        if o.type == "MESH" and o.data.shape_keys and "idle" in o.data.shape_keys.key_blocks and o.location.y < 6:
            sway(o, 1.3, i * 3, 0.7)
            i += 1
    idle_all(4, 0.9)
    falling("flakes", 700, ((-12, 12), (-9, 20), (0, 26)), (0.35, 0.1, -0.9), 0.022, [plain("flake", (0.8, 0.85, 0.95), 0.9, emit=0.25)], wobble=1.0)
    dolly((1.5, -14.6, 1.75), (0, 2, 9.6), (0.9, -13.0, 1.75), (0, 2, 8.7), D)
    return D


# ---------------------------------------------------------------- 20: today's ball again, from the crowd
def c20():
    D = 10.5
    c01()
    ANIM.pop()  # that clip's camera
    ANIM.pop()  # and its confetti
    drop("confetti")
    G = -21.6
    O["street"].location.z = G - 0.2
    g = O["group"]
    ANIM[0] = lambda t: setattr(g, "location", (0, 0, 2.4 - 0.52 * t))
    # the building she stands on: plain light panels, no marks of any kind
    st = plain("facade", (0.03, 0.03, 0.035), 0.5)
    box("oneroof", (0, 9, -15.6), (11, 16, 12), windows_mat("onewin", 0.45, (1.3, 2.6), (0.03, 0.03, 0.035), (1, 0.8, 0.6), 1.6, seed=3))
    box("onecap", (0, 9, -9.4), (11.6, 16.6, 0.5), st, bevel=0.05)
    for i, (z, h, c, k) in enumerate(((-11.4, 2.6, (0.12, 0.35, 1.0), 2.4), (-14.6, 3.0, (1.0, 0.72, 0.32), 1.8), (-18.0, 3.0, (0.9, 0.10, 0.35), 2.0))):
        box("onepanel", (0, 0.86, z), (8.6, 0.2, h), glow(f"one{i}", c, k))
    C = people.cast("now1", "now2", "now3", "now4")
    N, r, put = list(C), random.Random(21), []
    cy = -31.0
    for n in range(20000):
        d = 2.5 + 27 * r.random() ** 1.4
        x = r.uniform(-1, 1) * (0.6 + 0.42 * d)
        if len(put) > 420 or any((x - a) ** 2 + (d - b) ** 2 < 0.26 for a, b in put) or (d < 4.5 and abs(x) < 0.5):
            continue
        put.append((x, d))
        o = inst(C[N[r.randrange(4)]], (x, cy + d, G), PI + r.uniform(-0.25, 0.25), r.uniform(0.94, 1.05))
        if d < 16:
            sway(o, 1.3, n, 0.6)
    idle_all(4, 0.8)
    area("screenL", (-9, cy + 7, G + 7), (0, cy + 6, G + 1.4), 5, 420, (0.35, 0.55, 1.0))
    area("screenR", (9, cy + 9, G + 7), (0, cy + 6, G + 1.4), 5, 420, (1.0, 0.55, 0.35))
    area("back", (0, cy - 3, G + 6), (0, cy + 5, G + 1.4), 4, 35, (0.8, 0.8, 1.0))
    cm = [glow(f"cg{i}", c, 0.6) for i, c in enumerate(((1, 0.85, 0.5), (0.9, 0.9, 1), (0.25, 0.5, 1), (1, 0.3, 0.35)))]
    falling("confetti", 2600, ((-14, 14), (cy + 4, 8), (G, 12)), (0.3, 0.1, -1.0), 0.045, cm, wobble=1.0, keep=lambda p: (p[:, 0] ** 2 + p[:, 1] ** 2 > 6.2).astype(float))
    camera((0, 0, 0), (0, 1, 0), 64)
    dolly((0.5, cy, G + 1.0), (0, 0, -4.4), (0.1, cy + 0.8, G + 1.1), (0, 0, -5.6), D)
    return D


def on_chart(clock):
    """The chronometer in its box, big on the chart, and the same shot without it: dissolve.py joins the two."""
    D = 4.2
    scene_c(clock)
    cabin_alive()
    if clock:
        tick(0.24)
    cam = scene.camera
    area("boxlight", (-0.45, -0.55, 1.75), (0.1, 0, 0.88), 0.35, 8.5, (1.0, 0.74, 0.46))
    cam.data.lens = 52
    dolly((0.18, -0.54, 1.41), (0.088, -0.065, 0.90), (0.145, -0.45, 1.33), (0.09, -0.065, 0.89), D, shake=0.0015)
    ANIM.append(lambda t: setattr(cam.data.dof, "focus_distance", (cam.location - Vector((0.10, -0.11, 0.90))).length))
    return D


def c05a_on():
    return on_chart(True)


def c05a_off():
    return on_chart(False)


def office():
    """A shipowner's counting room about 1814: plain panelling, a desk, ledgers, a lamp, a window on the dusk. No writing anywhere."""
    wall = scanned("panel", "dark_paneled_wood", 1.7, tint=(0.80, 0.66, 0.48), rough=0.55)
    pl = plain("plaster", (0.30, 0.25, 0.17), 0.9)
    fl = scanned("offloor", "wood_floor_deck", 2.0, tint=(0.55, 0.42, 0.28))
    oak = scanned("oak", "wood_table_worn", 1.1, tint=(0.55, 0.34, 0.20), rough=0.45)
    top = scanned("tabletop", "wood_table_worn", 0.9, tint=(0.70, 0.42, 0.25), rough=0.36)
    box("floor", (0, 0, -0.05), (8, 8, 0.1), fl)
    box("wainscot", (0, 2.3, 0.55), (8, 0.08, 1.1), wall)
    box("rail", (0, 2.25, 1.12), (8, 0.07, 0.06), oak, bevel=0.01)
    box("plaster", (0, 2.32, 2.0), (8, 0.06, 1.8), pl)
    box("sidewall", (2.9, 0, 1.4), (0.08, 8, 2.9), pl)
    box("ceil", (0, 0, 2.85), (8, 8, 0.08), pl)
    z = 0.78
    box("desk", (0, 0, z - 0.02), (1.70, 0.78, 0.04), top, bevel=0.008)
    for x in (-0.62, 0.62):
        box("pedestal", (x, 0.02, (z - 0.04) / 2), (0.40, 0.66, z - 0.04), oak, bevel=0.01)
        for k in range(3):
            box("drawer", (x, 0.355, 0.17 + 0.23 * k), (0.34, 0.02, 0.19), oak, bevel=0.006)
    # shelf of plain ledgers behind the owner
    R = random.Random(4)
    for q in (1.42, 1.86):
        box("shelf", (0.62, 2.12, q), (1.9, 0.30, 0.03), oak, bevel=0.004)
        x = -0.28
        while x < 1.48:
            w, h = R.uniform(0.035, 0.075), R.uniform(0.27, 0.36)
            c = R.choice(((0.16, 0.05, 0.03), (0.06, 0.07, 0.05), (0.13, 0.09, 0.05), (0.20, 0.15, 0.08), (0.05, 0.05, 0.07)))
            if R.random() < 0.86:
                box("ledger", (x + w / 2, 2.10, q + 0.015 + h / 2), (w * 0.94, 0.22, h), plain("lb%d" % (sum(c) * 100), c, 0.65), bevel=0.004)
            x += w
    # window, small panes, dusk outside
    pw = plain("cream", (0.34, 0.29, 0.20), 0.5)
    box("dusk", (-1.45, 2.275, 1.95), (1.0, 0.01, 1.30), glow("dusk", (0.10, 0.17, 0.34), 0.55))
    for i in range(4):
        box("bar", (-1.95 + i / 3, 2.25, 1.95), (0.045, 0.05, 1.34), pw)
    for i in range(5):
        box("bar", (-1.45, 2.25, 1.30 + i * 0.325), (1.04, 0.05, 0.04), pw)
    # the owner's chair
    for x in (-0.25, 0.25):
        rod("post", (x, 0.98, 0), (x * 1.05, 1.06, 1.12), 0.021, oak, 12)
        rod("leg", (x, 0.50, 0), (x, 0.50, 0.43), 0.021, oak, 12)
    for q in (0.68, 0.86, 1.05):
        box("slat", (0, 1.0 + 0.07 * q, q), (0.50, 0.018, 0.075), oak, bevel=0.006)
    box("seat", (0, 0.74, 0.435), (0.54, 0.52, 0.035), oak, bevel=0.012)
    lantern((-0.56, 0.24, z), 0.27, 12)
    pg = plain("sheet", (0.62, 0.53, 0.38), 0.9)
    for i, (x, y, a) in enumerate(((0.50, 0.10, 0.1), (0.53, 0.06, -0.12), (-0.38, -0.14, 0.35))):
        box("paper", (x, y, z + 0.001 + 0.0015 * i), (0.20, 0.29, 0.0012), pg, rot=(0, 0, a))
    box("book", (0.63, -0.16, z + 0.03), (0.26, 0.32, 0.05), plain("bk0", (0.12, 0.05, 0.03), 0.6), rot=(0, 0, 0.2), bevel=0.005)
    pew = plain("pewter", (0.30, 0.30, 0.31), 0.35, metal=0.9)
    cyl("inkwell", (0.36, 0.24, z + 0.022), 0.034, 0.044, pew, verts=40, r2=0.026)
    rod("quill", (0.36, 0.24, z + 0.03), (0.42, 0.31, z + 0.24), 0.0022, plain("quill", (0.7, 0.68, 0.62), 0.8))
    return z


def c05b_v2():
    """A shipmaster offers the chronometer; the owner looks, shakes the head and pushes it back. Staged from Hall's report."""
    D = 4.2
    import acts
    z = office()
    cap = acting.play("o_master", (*acts.CAP, 0), PI)
    ANIM[-1](1.5)
    mats = [m.name.split(".")[0] for m in cap.data.materials]
    for p in cap.data.polygons:  # breeches behind the coat tails take the coat's cloth, so that none shows through
        if p.material_index == mats.index("kersey") and p.center.y > -0.02 and p.center.z > 0.62:
            p.material_index = mats.index("broadcloth")
    acting.play("o_owner", (*acts.OWN, 0), 0)
    e, zc, rg, _ = chrono_box((0, 0, 0), 0, lid=1.92, s=0.22)
    bpy.context.view_layer.update()
    dial(e, zc, rg, s=0.22, hour=10, minute=8, sec=20)
    tick(0.22)
    # the box sits on a small sloping stand, its dial to the light and to us
    yaw, tilt, w = -0.86, 0.40, 0.23
    st = link(O.new("stand", None))
    e.parent = st
    e.location, e.rotation_euler = (0, 0, 0.012 + w / 2 * math.sin(tilt)), (tilt, 0, 0)
    h = w * math.sin(tilt)
    wd = scanned("slope", "wood_table_worn", 0.5, tint=(0.45, 0.24, 0.13), rough=0.4)
    q = w / 2 * math.cos(tilt)
    pr = mesh("wedge", [(x * w / 2, y, z) for x in (-1, 1) for y, z in ((-q, 0), (q, 0), (q, 0.010 + h), (-q, 0.010))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], [wd], smooth=False)
    pr.parent = st
    st.rotation_euler.z = yaw
    ANIM.append(lambda t: setattr(st, "location", (0, acts.BOX(t), z + 0.001)))
    flicker(O["lamp"], O["flame"])
    area("key", (-1.5, -0.1, 2.0), (0.05, 0.1, 1.15), 0.5, 30, (1.0, 0.72, 0.44))
    area("rim", (1.4, 1.2, 2.2), (0, 0.0, 1.2), 0.6, 20, (1.0, 0.66, 0.38))
    area("cool", (-1.45, 2.0, 1.95), (0, 0, 1.0), 0.9, 9, (0.45, 0.62, 1.0))
    haze((0, 0, 1.4), (8, 8, 2.8), 0.02, (1, 0.9, 0.8))
    camera((0, 0, 0), (0, 1, 0), 58, dof=2.0, fstop=5.6)
    dolly((-1.62, -1.40, 1.78), (0.110, -0.214, 1.12), (-1.55, -1.33, 1.76), (0.110, -0.214, 1.13), D, shake=0.0015)
    return D


def c04_v2():
    """The deck again, a little closer, and everyone on it is doing something."""
    D = 3.8
    living_ships()
    hdri("kloofendal_48d_partly_cloudy_puresky", 0.75, 200, tint=(1.0, 0.95, 0.88))
    sun(28, 215, 4.4, (1, 0.83, 0.62), 0.8)
    s = ship.make_ship("full", brace=0.42)
    s.name = "ship"
    dz = ship.deck_z

    def put(name, x, y, yaw, off=0.0, sp=1.0):
        return acting.play(name, (x, y, dz(y) + 0.03), yaw, off, sp, parent=s)
    put("d_lady", 0.15, -3.75, 0.15)
    put("d_tug", 0.15, -3.75, 0.15)
    put("d_run", 3.6, -2.55, -1.52)
    put("d_haul", -1.15, -3.5, 0.5)
    c = put("d_crutch", 1.75, -3.55, -0.35)
    put("d_gent", -2.1, -2.2, 1.50, 0.2)
    put("d_lady1", -2.75, -1.9, 1.50)
    put("d_sail", 3.9, -1.2, -1.35)
    for i, (n, x, y, yaw) in enumerate((("d_talk", 3.55, -3.0, 1.1), ("d_talk2", 4.3, -2.6, -1.0), ("d_talk", -3.6, -4.2, 1.6), ("d_talk2", -4.4, -4.9, 2.4), ("d_talk2", -4.8, -8.6, -1.2), ("d_talk2", 4.6, -7.6, 1.4), ("d_talk", 0.6, 0.6, 0.3), ("d_talk", 1.5, 0.9, -0.8), ("d_talk2", -3.2, 1.2, 0.7), ("d_talk", -3.9, 3.8, 0.4), ("d_talk2", 5.0, 3.4, 1.5), ("d_talk", 1.0, 5.4, 0.2))):
        put(n, x, y, yaw, i * 0.93, 0.9 + 0.05 * (i % 4))
    hemp = plain("hemp", (0.30, 0.22, 0.12), 0.9)
    R = lambda x, y, z, yw, q: Vector((x + q[0] * math.cos(yw) - q[1] * math.sin(yw), y + q[0] * math.sin(yw) + q[1] * math.cos(yw), z + q[2]))
    p = R(-1.15, -3.5, dz(-3.5), 0.5, (0, -0.36, 0))
    fall = lines("fall", [[p + Vector((0, 0, 0.05 + 0.25 * k)) for k in range(36)]], 0.013, hemp)
    fall.parent = s
    r = ring("coil", (p.x, p.y, dz(-3.5) + 0.06), 0.22, 0.026, hemp)
    r.parent = s
    ash = plain("ash", (0.34, 0.21, 0.10), 0.6)
    for a, b, w in (((-0.275, -0.06, 0.0), (-0.255, -0.02, 1.24), 0.017), ((-0.255, -0.11, 1.245), (-0.255, 0.07, 1.245), 0.022), ((-0.30, -0.03, 0.80), (-0.22, -0.03, 0.80), 0.013)):
        k = rod("crutch", a, b, w, ash, 14)
        k.parent = c
    wd = scanned("cask", "weathered_planks", 1.2, tint=(0.55, 0.40, 0.28))
    for x, y, a in ((-3.7, -8.6, 0), (-4.4, -8.2, 1), (4.7, -5.6, 2)):
        b = barrel((x, y, dz(y) + 0.5), a, wd)
        b.rotation_euler = (0, PI / 2, a)
        b.parent = s
    for x, y in ((2.9, -8.4), (-5.2, -6.2), (5.3, -2.0)):
        for k in range(5):
            r = ring("coil", (x, y, dz(y) + 0.06 + k * 0.045), 0.34 - 0.012 * k, 0.028, hemp)
            r.parent = s
    for x, y, q in ((3.3, -6.6, 0.55), (-2.7, -5.9, 0.6)):
        k = box("chest", (x, y, dz(y) + q * 0.36), (0.95, 0.5, q * 0.7), wd, rot=(0, 0, 0.3 * x), bevel=0.02)
        k.parent = s
    sea(190, 18, 1.5, 9, 5, foam=0.05, col=(0.008, 0.045, 0.06))
    water_moves((0, -4.6))
    haze((0, -300, 60), (3000, 3000, 160), 0.00022, (0.85, 0.88, 0.95))
    c = camera((0, 0, 0), (0, 1, 0), 50, dof=3.6, fstop=4.5)
    c.parent = s
    rock(s, 1.5, 0.6, 0.2, 7.5)
    z = dz(-12)
    dolly((-1.35, -7.45, z + 1.70), (0.33, -3.0, z + 1.33), (-1.05, -6.95, z + 1.66), (0.36, -3.0, z + 1.30), D)
    return D


def c10_v3():
    """Dawn, closer: six survivors, each doing one small human thing."""
    D = 4.4
    import acts
    scene_f(True, figures=False)

    def put(name, x, y, yaw, act=None):
        o = acting.play(name, (x, y, beach_z(x, y) - 0.03), yaw)
        if act:  # he walks: keep to the slope of the sand
            def f(t):
                px, py = act(t)["pos"]
                o.location.z = beach_z(x + px * math.cos(yaw) - py * math.sin(yaw), y + px * math.sin(yaw) + py * math.cos(yaw)) - 0.03
            ANIM.append(f)
    put("s_sitter", -1.30, 17.95, 0.45)
    put("s_helper", -1.30, 17.95, 0.45)
    put("s_stagger", 0.52, 20.6, -0.40, acts.stagger)
    put("s_sea", 0.40, 23.2, 0.05)
    put("s_huddle", -0.62, 16.9, 0.1)
    put("s_wipe", 1.40, 22.5, 0.2)
    drop("spar")  # the camera stands where it lay
    water_moves((-0.5, 0), 1.0)
    for i, o in enumerate([o for o in scene.objects if o.name.split(".")[0] == "swash"]):
        move(o, lambda t, i=i: (1.5 * math.sin(t * 0.75 + i * 1.5), 0.3 * t, 0.05 * math.sin(t * 0.75 + i * 1.5)))
    foam_moves((-0.25, 0.1))
    if acting.TOY:  # the faces are simple shapes: let some light into them
        area("faces", (-2.6, 13.2, 3.0), (0.2, 19.5, 0.9), 2.5, 150, (1.0, 0.80, 0.64))
    scene.camera.data.lens = 68
    dolly((-1.95, 13.0, 1.30), (0.58, 24, 1.66), (-1.84, 13.5, 1.26), (0.58, 24, 1.62), D)
    return D


def c12_v2():
    """Captain Wauchope looks round, takes out his watch, reads it, and looks up at the ships."""
    D = 4.9
    stone = harbour()
    box("parapet", (0, 2.2, 0.36), (60, 0.55, 0.72), stone, bevel=0.03)
    box("coping", (0, 2.2, 0.79), (60, 0.74, 0.14), stone, bevel=0.03)
    iron = plain("bollard", (0.035, 0.033, 0.03), 0.5, metal=0.6)
    cyl("bollard", (1.9, 0.9, 0.35), 0.17, 0.75, iron, r2=0.13)
    ball("bcap", (1.9, 0.9, 0.74), 0.19, iron, scale=(1, 1, 0.6))
    fig = acting.play("w_watch", (0, 0, 0), -1.42 if acting.TOY else -2.05)
    gold = plain("watchgold", (0.80, 0.52, 0.18), 0.22, metal=1.0)
    w = link(O.new("watch", None))
    P = [cyl("case", (0, 0, 0), 0.026, 0.011, gold, verts=64), cyl("face", (0, 0, 0.0060), 0.0195, 0.0008, plain("enamel", (0.80, 0.78, 0.72), 0.25), verts=64), ring("bow", (0, 0.034, 0), 0.007, 0.0014, gold)]
    ink = plain("ink", (0.01, 0.01, 0.012), 0.5)
    P += [box("hand", (0.004, 0.003, 0.0068), (0.0012, 0.011, 0.0004), ink, rot=(0, 0, -0.9)), box("hand", (-0.002, 0.007, 0.0069), (0.0009, 0.016, 0.0004), ink, rot=(0, 0, 0.3))]
    P += [box("mark", (math.sin(TAU * i / 12) * 0.0165, math.cos(TAU * i / 12) * 0.0165, 0.0066), (0.0011, 0.004, 0.0003), ink, rot=(0, 0, -TAU * i / 12)) for i in range(12)]
    for o in P:
        o.parent = w
    acting.carry(w, "w_watch", "L", 0.0, fig, (0.050, -0.01, 0.050), face=(0.42, -0.05, 1.50))
    ch = lines("chain", [[(0, 0, 0)] * 14], 0.0022, gold)
    ch.parent = fig
    a = Vector((-0.03, -0.155, 1.02))

    def chain(t):  # from the waistcoat to the watch, sagging
        b = w.location
        for i, p in enumerate(ch.data.splines[0].points):
            u = i / 13
            p.co = (*(a.lerp(b, u) - Vector((0, 0.012, 0.055)) * math.sin(u * PI)), 1)
        w.scale = [1.45 * min(1, max(0.001, (t - 1.15) / 0.12))] * 3  # it is in the pocket until the hand comes away
        ch.hide_render = t < 1.2
    ANIM.append(chain)
    area("cheek", (-2.6, -2.4, 2.6), (0, 0, 1.5), 1.2, 60, (1.0, 0.86, 0.68))
    camera((0, -5, 2), (0, 5, 1.5), 74, dof=2.3, fstop=4.0)
    dolly((-1.05, -2.55, 1.66), (-0.24, 0.2, 1.47), (-0.95, -2.15, 1.64), (-0.23, 0.2, 1.47), D)
    return D


def c13_v2():
    """The ball goes up hand over hand: two sailors on the halyard, a third shades his eyes to follow it."""
    D = 5.5
    c13()
    ANIM.pop()  # that clip's camera
    for o in scene.objects:
        if o.name.split(".")[0] in ("P_sea1", "P_sea3", "P_gent"):  # the still figures of the first version
            o.hide_render = True
    hal = [o for o in scene.objects if o.name.split(".")[0] == "halyard"]
    hal[1].hide_render = True
    hemp = hal[1].data.materials[0]
    R, top = Vector((0.55, -0.72, 1.30)), Vector((0.30, 0.0, 9.6))
    lines("fall", [[R.lerp(top, k / 40 * 1.16 - 0.16) for k in range(41)]], 0.013, hemp)
    for k in range(3):
        ring("coil", (0.62, -0.84, 0.05 + 0.04 * k), 0.20 - 0.01 * k, 0.018, hemp)
    for n, h in (("h_haul", (0.90, 0.43)), ("h_haul2", (-0.95, 0.30))):
        acting.play(n, (R.x - 0.5 * h[0], R.y - 0.5 * h[1], 0.02), math.atan2(h[0], -h[1]))
    acting.play("h_shade", (-1.45, -0.55, 0.02), 0.75)
    dolly((1.7, -5.3, 1.70), (0.05, 0, 2.25), (3.0, -9.4, 2.9), (0.20, 3, 5.7), D)
    scene.camera.data.lens = 39
    return D


Y07 = {"m07b": ["y_hat"], "m07d": ["y_hat2"], "m07e": ["y_hat3"], "m07f": ["y_point"], "f07a": ["y_turn"], "f07b": ["y_clap2"], "f07c": ["y_clap"], "m07a": ["y_point2"], "m07c": ["y_hat4"]}
NOW = {"now1": ["n_wave", "n_jump"], "now2": ["n_pump"], "now3": ["n_clap", "n_wave3"], "now4": ["n_point"]}


TOWN = [None]  # set while a scene is built: "i", "m" or "b", the crowd of towns.py that belongs there


def own_colours(me, legs):
    """Everyone who shares this mesh gets a top, a hat and a scarf of their own colour (and shorts, where they wear them)."""
    n = 0
    for i, m in enumerate(me.materials):
        k = m.name.split(".")[0] if m else ""
        n += k == "cloth"
        if k not in ("felt", "knitscarf", "stripe") and not (k == "cloth" and (n == 1 or legs)):
            continue
        m = me.materials[i] = m.copy()
        nt = m.node_tree
        b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        N = lambda t: nt.nodes.new("ShaderNode" + t)
        o, h, v, ml, fr = N("ObjectInfo"), N("HueSaturation"), N("MapRange"), N("Math"), N("Math")
        col = b.inputs["Base Color"]
        if col.links:
            nt.links.new(col.links[0].from_socket, h.inputs["Color"])
        else:
            h.inputs["Color"].default_value = col.default_value[:]
        ml.operation, ml.inputs[1].default_value = "MULTIPLY", 1 + 2.7 * i  # a hat need not match its coat
        fr.operation = "FRACT"
        nt.links.new(o.outputs["Random"], ml.inputs[0])
        nt.links.new(ml.outputs[0], fr.inputs[0])
        nt.links.new(fr.outputs[0], h.inputs["Hue"])
        v.inputs["To Min"].default_value, v.inputs["To Max"].default_value = 0.65, 1.25
        nt.links.new(o.outputs["Random"], v.inputs["Value"])
        nt.links.new(v.outputs["Result"], h.inputs["Value"])
        h.inputs["Saturation"].default_value = 0.72 if k == "cloth" else 0.5
        nt.links.new(h.outputs[0], col)


def townsfolk(seed=5):
    """Turn every stand-in of the crowd into someone from this town, neighbours different, each at another moment."""
    import towns
    k = TOWN[0]
    who = [n for n in towns.FOLK if n.startswith(("i" if k == "n" else k) + "_") and not (k == "n" and n == "i_cow") and not n.endswith("_self")]
    R = random.Random(seed)
    M = {n: [acting.clock(n, 0.55 * j + 0.3 * R.random(), R.uniform(0.92, 1.05), j, k == "n") for j in range(4)] for n in who}
    for n in who:
        for me in M[n]:
            own_colours(me, n in ("b_navy", "b_grey", "b_film"))  # the men in Bermuda shorts
    L = sorted((o for o in scene.objects if o.type == "MESH" and o.name.startswith("P_") and not o.hide_render), key=lambda o: o.location.y)
    bag = []
    for o in L:
        if not bag:
            bag = who * 2
            R.shuffle(bag)
        n = bag.pop()
        o.data = R.choice(M[n])
        o.rotation_euler.z += R.uniform(-0.45, 0.45)
        if acting.TOY and R.random() < (0.5 if k == "b" else 0.32):  # turned to a neighbour or to us
            o.rotation_euler.z += R.choice((-1, 1)) * R.uniform(1.5, 2.9)
        s = R.uniform(0.95, 1.05)
        o.scale = (s, s, s)
    print("TOWN", k, len(L), "people", len(who), "different", flush=True)


def town_row(spots, hug, z=0.0):
    """The nearest people: some look up at the drop, one takes a picture of herself with it, two friends turn to each other."""
    k = TOWN[0]
    A = {"i": ("i_red", "i_cow", "i_film"), "m": ("m_gold", "m_jack", "m_stripe"), "b": ("b_print", "b_coral", "b_navy")}[k]
    B = {"i": ("i_plaid", "i_teal"), "m": ("m_grand", "m_green"), "b": ("b_yel", "b_grey")}[k]
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = spots
    if k == "i":  # the camera looks further to the right here
        (x1, y1), (x3, y3) = (1.68, -10.8), (2.75, -8.6)
    if k == "b":
        x3, y3 = 1.2, -8.2
    area("faces", (x1 + 0.3, y1 - 1.3, 2.3), (x1, y1, 1.6), 0.6, 45 if acting.TOY else 14, (1.0, 0.84, 0.66))
    acting.play(A[0], (x0, y0, z), (-1.15 if k == "b" else -1.75) if acting.TOY else PI - 0.45, 0.2)
    acting.play(k + "_self", (x1, y1, z), 0.30, 0.3)
    acting.play(A[1], (x2, y2, z), PI + 0.5, 0.9)
    for n in ("_lift", "_sit"):
        acting.play(k + n, (x3, y3, z), 0.55 if acting.TOY and k == "b" else PI - 0.2, 0.4)
    acting.play(B[0], (hug[0] - 0.36, hug[1], z), PI - 1.05, 0.0)
    acting.play(B[1], (hug[0] + 0.36, hug[1] + 0.1, z), PI + 1.05, 0.5)
    if k == "b":  # the man in blazer, shorts and long socks stands clear, seen whole and half turned to us
        acting.play(A[2], (0.55, -7.2, z), 0.75, 0.0)
        for o in [o for o in scene.objects if o.name.startswith("P_") and (-10.2 < o.location.y < -7.0 and 0.0 < o.location.x < 1.9 or math.hypot(o.location.x - 0.55, o.location.y + 7.2) < 0.75)]:
            bpy.data.objects.remove(o)
    else:
        acting.play(A[2], ((x0 + x2) / 2 + 0.1, max(y0, y2) + 1.1, z), PI + 0.15, 0.0)


def front_row(spots, hug, z=0.0, yaw=PI):
    """Four people and two friends right in front of us."""
    area("frontL", (-3.4, -14.0, z + 4.4), (-0.4, -10.4, z + 1.2), 1.6, 130, (1.0, 0.76, 0.52))
    area("frontR", (3.8, -13.6, z + 4.2), (0.9, -10.4, z + 1.2), 1.6, 80, (0.66, 0.76, 1.0))
    if TOWN[0]:
        town_row(spots, hug, z)
    else:
        for (x, y), n, o in zip(spots, ("n_jump", "n_clap", "n_pump", "n_wave"), (0.3, 1.1, 0.7, 1.9)):
            acting.play(n, (x, y, z), yaw + 0.12 * math.sin(x * 7), o)
        for n in ("n_hugL", "n_hugR"):
            acting.play(n, (*hug, z), yaw, 0.5)
    for o in scene.objects:  # nobody in the crowd stands in the same place
        if o.name.startswith("P_") and ((o.location.xy - Vector(hug)).length < 0.85 or any((o.location.xy - Vector(q)).length < 0.55 for q in spots)):
            o.hide_render = True


def c18_v2():
    D = c18()
    # only those whose head and shoulders we see lift a hat; the others look up with their hands down
    cast = [o for o in scene.objects if o.name.startswith("P_") and not o.hide_render]
    k, edge = scene.camera.data.lens / (36 * 9 / 16), {}
    for t in (0, D / 2, D):
        for f in ANIM:
            f(t)
        bpy.context.view_layer.update()
        M = scene.camera.matrix_world.inverted()
        for o in cast:
            p = M @ (o.location + Vector((0, 0, 1.45)))
            if not 0.16 < 0.5 + k * p.x / -p.z < 0.84:
                edge[o.name] = o
                if -p.z < 3.0 and p.x < 0:  # a shoulder right at the lens
                    o.hide_render = True
    acting.crowd(Y07, 3, 4, cam=(0, -172))
    calm = {}
    for o in edge.values():
        w = o.name[2:].split(".")[0]
        if w not in calm:
            calm[w] = acting.clock(f"y_look{w[2:]}{w[0]}", 0.0, 1.0)
        o.data = calm[w]
    return D


def c19_v2():
    D = c19()
    townsfolk() if TOWN[0] else acting.crowd(NOW, 4, 5, cam=(1.2, -13.8))
    front_row(((1.05, -10.6), (-0.55, -10.9), (2.3, -10.2), (-1.5, -10.0)), (0.25, -9.6))
    return D


def c20_v2():
    D = c20()
    cy, G = -31.0, -21.6
    for o in list(scene.objects):  # room for the front row
        if o.name.startswith("P_") and o.location.y < cy + 7.2 and abs(o.location.x) < 2.2:
            o.hide_render = True
    if TOWN[0] == "n":
        return new_york(D, cy, G)
    acting.crowd(NOW, 4, 6, cam=(0.3, -31))
    acting.play("f_front", (0.47, cy + 4.0, G), PI - 0.05, 1.3)
    for n in ("f_lift", "f_kid"):
        acting.play(n, (-0.42, cy + 4.7, G), PI + 0.06, 0.0)
    for n in ("n_hugL", "n_hugR"):
        acting.play(n, (0.25, cy + 6.3, G), PI, 0.5)
    acting.play("n_point", (1.12, cy + 5.6, G), PI, 1.0)
    acting.play("n_clap", (-1.15, cy + 6.0, G), PI, 0.3)
    area("frontL", (-3.2, cy + 0.6, G + 4.2), (-0.3, cy + 4.6, G + 1.6), 1.6, 180, (1.0, 0.74, 0.50))
    area("frontR", (3.0, cy + 1.2, G + 4.0), (0.5, cy + 4.6, G + 1.6), 1.6, 110, (0.62, 0.74, 1.0))
    scene.camera.data.lens = 56
    dolly((0.5, cy, G + 1.0), (0, 0, -7.4), (0.15, cy + 0.6, G + 1.1), (0, 0, -8.0), D)
    return D


def new_york(D, cy, G):
    """The crowd of clip 20 as puppets: winter clothes, all sorts of people, some of them turned to each other or to us."""
    townsfolk(11)

    def put(n, x, y, yaw, off, vary):
        o = acting.play(n, (x, cy + y, G), yaw, off, 1.0, vary=vary, mix=True)
        if n != "f_front":
            own_colours(o.data, False)
    put("f_front", 0.52, 4.0, PI - 0.05, 1.3, 1)
    for n in ("i_lift", "i_sit"):  # one family: the same skin
        o = acting.play(n, (-0.50, cy + 4.9, G), PI + 0.25, 0.0)
    put("i_self", 0.02, 4.9, 0.25, 0.3, 3)
    put("i_teal", 0.95, 5.5, -1.9, 0.6, 2)
    put("i_plaid", 1.35, 5.9, 1.9, 0.2, 5)
    put("i_film", -1.15, 5.8, PI - 0.5, 0.3, 4)
    put("i_kid", 0.35, 5.9, PI - 0.3, 0.8, 7)
    for o in scene.objects:
        if o.name.startswith("P_") and any((o.location.xy - Vector(q)).length < 0.6 for q in ((0.52, cy + 4.0), (-0.5, cy + 4.9), (0.02, cy + 4.9), (0.95, cy + 5.5), (1.35, cy + 5.9), (-1.15, cy + 5.8), (0.35, cy + 5.9))):
            o.hide_render = True
    area("frontL", (-3.2, cy + 0.6, G + 4.2), (-0.3, cy + 5.0, G + 1.4), 1.6, 330, (1.0, 0.78, 0.58))
    area("frontR", (3.0, cy + 1.2, G + 4.0), (0.5, cy + 5.0, G + 1.4), 1.6, 200, (0.66, 0.76, 1.0))
    scene.camera.data.lens = 56
    dolly((0.5, cy, G + 1.0), (0, 0, -7.4), (0.15, cy + 0.6, G + 1.1), (0, 0, -8.0), D)
    return D


def town_night(keep_fronts):
    """The potato's square without the potato, the crane or the snow."""
    scene_k()
    drop("flakes", "potato", "strap", "slings", "hookblock", "boom", "cab", "snowcap", "beam1", "beam2", "beam3")
    if not keep_fronts:
        drop("front", "corn", "shopf", "smull", "awning", "wsur", "wgl", "wbar")
    O["ground"].data.materials[0] = scanned("paving", "cobblestone_embedded_asphalt", 3.0, tint=(0.42, 0.40, 0.38), bump=0.7)


def coming_down(names, hook, z0, speed, turn=0.10):
    """Everything in `names` hangs from one point and comes down slowly, turning a little."""
    g = link(O.new("load", None))
    g.location = hook
    bpy.context.view_layer.update()
    for o in names:
        mw = o.matrix_world.copy()
        o.parent = g
        o.matrix_parent_inverse = Matrix.Translation(-hook)
        o.matrix_basis = mw

    def f(t):
        g.location = hook + Vector((0, 0, z0 - speed * t))
        g.rotation_euler = (0.008 * math.sin(t * 0.7), 0.010 * math.sin(t * 0.6 + 1), turn * math.sin(t * 0.55 - 0.6))
    ANIM.append(f)


BITE = [True]


def moonpie(c, R=1.85):
    """Two round biscuits with marshmallow between, all in chocolate, a rim of bulbs; its face toward -y. No lettering."""
    bite = BITE[0]
    choc = plain("choc", (0.085, 0.030, 0.012), 0.34, emit=0.0)
    nt, b = nodes_of(choc)
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.20, 0.062, 0.018, 1), 0.55
    co, nz, bp = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "TexNoise", "Bump")]
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 2.6, 5
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.05
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    crumb = plain("biscuit", (0.50, 0.27, 0.09), 0.9)
    nodes_of(crumb)[1].inputs["Emission Color"].default_value = (0.9, 0.42, 0.12, 1)
    nodes_of(crumb)[1].inputs["Emission Strength"].default_value = 0.35
    mallow = plain("mallow", (0.86, 0.80, 0.68), 0.6)
    nodes_of(mallow)[1].inputs["Emission Color"].default_value = (1.0, 0.86, 0.62, 1)
    nodes_of(mallow)[1].inputs["Emission Strength"].default_value = 0.9
    H = R * 0.62  # whole thickness
    # edge profile: biscuit, a waist where the marshmallow bulges, biscuit
    prof = [(0.0, 0.50), (0.45, 0.50), (0.80, 0.485), (0.93, 0.44), (0.985, 0.36), (1.0, 0.27), (0.985, 0.18), (0.94, 0.145), (0.90, 0.14), (0.90, 0.0)]
    prof = prof + [(r, -z) for r, z in reversed(prof[:-1])]

    def edge(a):  # how far the pie reaches at angle a: scalloped tooth marks where a bite is gone
        if not bite:
            return R
        d = (a + 0.50 + PI) % TAU - PI
        if abs(d) > 0.56:
            return R
        k = d / 0.56
        return R * (0.50 + 0.50 * abs(k) ** 1.8 + 0.028 * abs(math.sin(k * 7.5)))
    N = 240

    def f(u, v):
        a = u * TAU
        i = min(len(prof) - 2, int(v * (len(prof) - 1)))
        q = v * (len(prof) - 1) - i
        r, z = (prof[i][j] + (prof[i + 1][j] - prof[i][j]) * q for j in (0, 1))
        e = edge(a)
        rr = min(r * R, e) if e < R else r * R
        return (c[0] + math.cos(a) * rr, c[1] - z * H * (1 + 0.02 * math.sin(a * 5)), c[2] + math.sin(a) * rr)
    P = [grid("pie", N, 54, f, [choc])]
    P.append(grid("mallowband", 200, 10, lambda u, v: (lambda a: (lambda e: (c[0] + math.cos(a) * e, c[1] - (v - 0.5) * 0.30 * H, c[2] + math.sin(a) * e))(min(edge(a), R) * (0.905 + 0.075 * math.sin(v * PI) ** 0.5 + 0.008 * math.sin(a * 23) * math.sin(v * PI))))(u * TAU), [mallow]))
    if bite:  # the bitten face shows what is inside
        for z0, z1, m in ((0.15, 0.44, crumb), (-0.15, 0.15, mallow), (-0.44, -0.15, crumb)):
            P.append(grid("inside", 60, 6, lambda u, v, z0=z0, z1=z1: (lambda a, k: (c[0] + math.cos(a) * edge(a) * k, c[1] - (z0 + (z1 - z0) * v) * H, c[2] + math.sin(a) * edge(a) * k))(-0.50 - 0.555 + 1.11 * u, 1.004 + (0.012 * math.sin(v * PI) if m is mallow else 0.006 * math.sin(u * 90 + v * 20))), [m]))
    bulb = glow("piebulb", (1.0, 0.80, 0.46), 26)
    for i in range(64):
        a = TAU * i / 64
        if edge(a) < R:
            continue
        for s in (-1, 1):
            P.append(ball("pb", (c[0] + math.cos(a) * R * 1.0, c[1] + s * H * 0.40, c[2] + math.sin(a) * R * 1.0), 0.045, bulb, seg=10))
    return P


def c19b():
    """Mobile, Alabama: the giant MoonPie comes down the side of a tall tower. Modelled from descriptions; no name or lettering."""
    D = 4.4
    town_night(True)
    # the narrow end of a plain pale slab of the 1960s, thirty-four storeys, small dark windows
    pale = plain("slab", (0.42, 0.39, 0.34), 0.9)
    y0, w, h = 5.5, 13.5, 129.0
    box("tower", (-0.6, y0 + 12, h / 2), (w, 24, h), pale)
    dk, lt = plain("twd", (0.012, 0.014, 0.02), 0.1), glow("twl", (1.0, 0.72, 0.42), 2.4)
    rt = random.Random(3)
    for f in range(34):
        for k in range(6):
            box("twin", (-0.6 + (k - 2.5) * 2.05, y0 - 0.02, 4.6 + f * 3.68), (0.85, 0.06, 1.7), lt if rt.random() < 0.2 else dk)
        box("tband", (-0.6, y0 - 0.03, 2.9 + f * 3.68), (w, 0.06, 0.07), dk)
    for x, q in ((-6.0, (0.25, 0.42, 1.0)), (-0.6, (1.0, 0.76, 0.48)), (4.8, (0.25, 0.42, 1.0))):
        spot("up", (x, y0 - 5, 0.8), (x * 0.9, y0, 22), 17000, q, 34, 0.8, 0.4)
    c = Vector((0.0, -1.6, 8.0))
    P = moonpie((0, 0, 0))
    tip = Matrix.Translation(c) @ Matrix.Rotation(-0.62, 4, "Z") @ Matrix.Rotation(-0.10, 4, "X")
    for o in P:
        o.matrix_world = tip @ o.matrix_world
    steel = plain("cable", (0.10, 0.10, 0.11), 0.4, metal=0.9)
    hook = c + Vector((0, 0, 4.2))
    P.append(lines("slings", [[tip @ Vector((x, y, 1.72)), hook] for x in (-0.75, 0.75) for y in (-0.45, 0.45)] + [[hook, hook + Vector((0, 0, 60))]], 0.035, steel))
    coming_down(P, hook, 1.7, 0.62)
    area("pielight", (-3.5, -8.5, 5.0), (0, -1.6, 7.8), 3.0, 1100, (1.0, 0.86, 0.68))
    spot("beam1", (-15, -9, 1.0), (0, -1.6, 8.3), 5200, (1, 0.80, 0.54), 26, 0.6, 0.5)
    spot("beam2", (14, -11, 1.0), (0.4, -1.6, 8.0), 5200, (0.72, 0.82, 1), 26, 0.6, 0.5)
    townsfolk() if TOWN[0] else acting.crowd(NOW, 4, 7, cam=(1.2, -13.8))
    front_row(((-0.15, -10.5), (1.65, -10.9), (-1.7, -10.3), (2.6, -10.0)), (0.85, -9.4))
    cm = [glow(f"cg{i}", q, 0.6) for i, q in enumerate(((1, 0.85, 0.5), (0.9, 0.9, 1), (0.55, 0.25, 0.8), (0.2, 0.7, 0.35)))]
    falling("confetti", 700, ((-10, 10), (-9, 14), (0, 24)), (0.3, 0.1, -1.0), 0.04, cm, wobble=1.0)
    dolly((1.3, -14.6, 1.75), (0, 2, 8.6), (0.8, -13.2, 1.75), (0, 2, 7.8), D)
    return D


def onion(c, R=1.35):
    """A Bermuda onion: a squat papery globe with ribs, a dried neck and a tuft of roots, netted in small lights."""
    skin = plain("onionskin", (0.62, 0.30, 0.10), 0.42)
    nt, b = nodes_of(skin)
    co, sep, at, wv, rp = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "Math", "TexNoise", "ValToRGB")]
    at.operation = "ARCTAN2"
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], at.inputs[0])
    nt.links.new(sep.outputs["X"], at.inputs[1])
    nt.links.new(at.outputs[0], cb.inputs["X"])
    mz = nt.nodes.new("ShaderNodeMath")
    mz.operation = "MULTIPLY"
    mz.inputs[1].default_value = 0.10
    nt.links.new(sep.outputs["Z"], mz.inputs[0])
    nt.links.new(mz.outputs[0], cb.inputs["Z"])
    wv.inputs["Scale"].default_value, wv.inputs["Detail"].default_value = 9.0, 6
    nt.links.new(cb.outputs[0], wv.inputs["Vector"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.36, (0.36, 0.13, 0.03, 1)
    e[1].position, e[1].color = 0.62, (0.88, 0.50, 0.16, 1)
    nt.links.new(wv.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.50
    b.inputs["Coat Weight"].default_value = 0.25
    # outline from the root plate to the tip of the neck: (radius, height), in units of R
    prof = [(0.02, -0.80), (0.16, -0.80), (0.42, -0.74), (0.70, -0.58), (0.90, -0.34), (1.0, -0.04), (0.96, 0.24), (0.80, 0.49), (0.56, 0.68), (0.33, 0.83), (0.19, 0.99), (0.125, 1.18), (0.095, 1.34), (0.075, 1.50), (0.03, 1.62)]

    def at_(v):
        x = v * (len(prof) - 1)
        i = min(len(prof) - 2, int(x))
        q = x - i
        p = [prof[max(0, min(len(prof) - 1, i + k))] for k in (-1, 0, 1, 2)]
        return tuple(0.5 * (2 * p[1][j] + (p[2][j] - p[0][j]) * q + (2 * p[0][j] - 5 * p[1][j] + 4 * p[2][j] - p[3][j]) * q * q + (3 * p[1][j] - p[0][j] - 3 * p[2][j] + p[3][j]) * q ** 3) for j in (0, 1))

    def pt(u, v, k=0.0):
        a = u * TAU
        r, z = at_(v)
        r *= 1 + (0.020 + 0.06 * max(0, v - 0.7)) * math.sin(a * 11 + 0.5 * math.sin(a * 2)) * min(1, 8 * v)
        bend = 0.16 * max(0, z - 0.95) ** 1.5
        return (c[0] + (math.cos(a) * (r + k) + bend) * R, c[1] + math.sin(a) * (r + k) * R, c[2] + z * R)
    P = [grid("onion", 160, 90, pt, [skin])]
    rr = random.Random(4)
    roots = []
    for i in range(70):
        a, q = rr.uniform(0, TAU), rr.uniform(0.0, 0.17)
        L = rr.uniform(0.14, 0.30)
        p0 = Vector((c[0] + math.cos(a) * q * R, c[1] + math.sin(a) * q * R, c[2] - 0.79 * R))
        d = Vector((math.cos(a) * rr.uniform(0.1, 0.7), math.sin(a) * rr.uniform(0.1, 0.7), -1))
        roots.append([p0 + d * L * R * k / 4 + Vector((0.02 * math.sin(k * 2 + i), 0.02 * math.cos(k * 1.7 + i), 0)) for k in range(5)])
    P.append(lines("roots", roots, 0.010, plain("root", (0.62, 0.50, 0.32), 0.9)))
    wire, bulbs = [], [glow("ob%d" % i, q, 15) for i, q in enumerate(((1.0, 0.78, 0.42), (1.0, 0.86, 0.60)))]
    for k in range(10):  # strings of bulbs down the ribs, from neck to root
        path = [pt((k + 0.5) / 10, 0.10 + 0.66 * q / 60, 0.012) for q in range(61)]
        wire.append(path)
        run, last = 0.12 * (k % 2), Vector(path[0])
        for q in path:
            run += (Vector(q) - last).length
            last = Vector(q)
            if run > 0.24:
                run = 0.0
                P.append(ball("ol", q, 0.026, bulbs[k % 2], seg=10))
    P.append(lines("wire", wire, 0.006, plain("gwire", (0.01, 0.05, 0.02), 0.6)))
    return P


def c19c():
    """St George's, Bermuda: the onion covered in lights comes down in front of the small town hall on the square."""
    D = 4.4
    town_night(False)
    wall = plain("terracotta", (0.62, 0.27, 0.19), 0.9)
    white, green = plain("bwhite", (0.74, 0.73, 0.70), 0.85), plain("shutter", (0.02, 0.10, 0.06), 0.6)
    pane, dark = glow("bpane", (1.0, 0.70, 0.36), 3.0), plain("bdoor", (0.10, 0.045, 0.02), 0.5)
    Y, W, H = 3.6, 12.5, 7.0

    def house(cx, y, w, h, col, floors=2, bays=3, d=8.0, door=True):
        box("hall", (cx, y + d / 2, h / 2), (w, d, h), col)
        for k in range(9):  # the stepped, limewashed roof of the islands
            f = k / 9
            box("roofstep", (cx, y + d / 2, h + 0.16 + k * 0.27), (w * (1 - 0.62 * f) + 0.5, d * (1 - 0.92 * f) + 0.5, 0.28), white, bevel=0.03)
        box("eave", (cx, y - 0.08, h - 0.12), (w + 0.3, 0.3, 0.26), white, bevel=0.03)
        for fl in range(floors):
            for b in range(bays):
                x, z = cx + w * ((b + 0.5) / bays - 0.5) * 0.92, 1.9 + fl * (h / floors)
                if door and fl == 0 and b == bays // 2:
                    box("door", (x, y - 0.05, 1.45 + 0.5), (1.5, 0.12, 2.7), dark, bevel=0.02)
                    box("surround", (x, y - 0.02, 2.05), (2.0, 0.10, 3.2), white, bevel=0.02)
                    for q in range(4):
                        box("step", (x, y - 0.35 - 0.32 * (3 - q), 0.08 + 0.15 * q), (3.2 - 0.2 * q, 0.7, 0.16), white, bevel=0.02)
                    continue
                box("sur", (x, y - 0.03, z), (1.35, 0.10, 2.0), white, bevel=0.02)
                box("pane", (x, y - 0.07, z), (1.0, 0.08, 1.65), pane)
                for m in (-0.17, 0.17):
                    box("mull", (x + m, y - 0.12, z), (0.04, 0.03, 1.65), white)
                for m in (-0.4, 0.0, 0.4):
                    box("mull", (x, y - 0.12, z + m), (1.0, 0.03, 0.04), white)
                for s in (-1, 1):
                    box("shut", (x + s * 0.95, y - 0.08, z), (0.52, 0.07, 1.8), green, bevel=0.01)
    house(0, Y, W, H, wall, bays=5, door=False)
    # the gabled porch front in the middle, a round vent under its peak, white corners, steps up to the door
    gw, gy, gh = 4.6, Y - 1.5, 7.2
    box("gable", (0, gy + 1.0, gh / 2), (gw, 2.0, gh), wall)
    mesh("peak", [(x, y, z) for y in (gy, gy + 2.6) for x, z in ((-gw / 2, gh), (gw / 2, gh), (0, gh + 1.9))], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], [wall], smooth=False)
    for s in (-1, 1):
        a, b = Vector((s * (gw / 2 + 0.25), gy - 0.1, gh - 0.12)), Vector((0, gy - 0.1, gh + 2.05))
        rod("verge", a, b, 0.13, white, 8)
        rod("gutter", a, a + Vector((0, 2.8, 0)), 0.13, white, 8)
        for k in range(18):
            box("quoin", (s * (gw / 2 - 0.12), gy - 0.02, 0.2 + k * 0.40), (0.42 if k % 2 else 0.30, 0.10, 0.36), white, bevel=0.01)
            box("quoin", (s * (W / 2 - 0.12), Y - 0.02, 0.2 + k * 0.38), (0.42 if k % 2 else 0.30, 0.10, 0.34), white, bevel=0.01)
        box("gpane", (s * 1.45, gy - 0.05, 5.1), (0.8, 0.08, 1.6), pane)
        box("gsur", (s * 1.45, gy - 0.02, 5.1), (1.1, 0.08, 1.95), white)
        for m in (-0.4, 0, 0.4):
            box("gm", (s * 1.45, gy - 0.10, 5.1 + m), (0.8, 0.03, 0.04), white)
        box("gm", (s * 1.45, gy - 0.10, 5.1), (0.04, 0.03, 1.6), white)
    cyl("vent", (0, gy - 0.04, gh + 0.55), 0.46, 0.10, white, rot=(PI / 2, 0, 0), verts=48)
    cyl("venth", (0, gy - 0.07, gh + 0.55), 0.34, 0.10, plain("ventd", (0.01, 0.01, 0.012), 0.9), rot=(PI / 2, 0, 0), verts=48)
    box("door", (0, gy - 0.05, 2.35), (1.35, 0.12, 2.6), dark, bevel=0.02)
    box("surround", (0, gy - 0.01, 2.45), (1.9, 0.10, 3.0), white, bevel=0.02)
    for q in range(6):
        box("step", (0, gy - 0.4 - 0.30 * (5 - q), 0.08 + 0.17 * q), (3.6 - 0.1 * q, 0.7, 0.18), white, bevel=0.02)
    # warm bulbs along the edges of the building
    eb = glow("edgeb", (1.0, 0.70, 0.36), 22)
    E = [((-W / 2 - 0.2, Y - 0.35, H), (-gw / 2 - 0.3, Y - 0.35, H)), ((gw / 2 + 0.3, Y - 0.35, H), (W / 2 + 0.2, Y - 0.35, H)), ((-gw / 2 - 0.25, gy - 0.28, gh - 0.1), (0, gy - 0.28, gh + 2.1)), ((gw / 2 + 0.25, gy - 0.28, gh - 0.1), (0, gy - 0.28, gh + 2.1)),
         ((-W / 2 - 0.05, Y - 0.15, 0.4), (-W / 2 - 0.05, Y - 0.15, H)), ((W / 2 + 0.05, Y - 0.15, 0.4), (W / 2 + 0.05, Y - 0.15, H)), ((-gw / 2 - 0.05, gy - 0.12, 1.2), (-gw / 2 - 0.05, gy - 0.12, gh)), ((gw / 2 + 0.05, gy - 0.12, 1.2), (gw / 2 + 0.05, gy - 0.12, gh))]
    for a, b in E:
        a, b = Vector(a), Vector(b)
        m = int((b - a).length / 0.34)
        for k in range(m + 1):
            ball("eb", a.lerp(b, k / m), 0.035, eb, seg=8)
    house(-13.8, Y + 3, 10.5, 6.4, plain("lemon", (0.72, 0.60, 0.34), 0.9), door=False)
    house(14.2, Y + 3, 11.0, 6.6, plain("aqua", (0.34, 0.56, 0.52), 0.9), door=False)
    # palms
    trunk, leaf = plain("ptrunk", (0.20, 0.16, 0.12), 0.95), plain("pleaf", (0.03, 0.10, 0.035), 0.6)
    rr = random.Random(9)
    for px, py, h in ((-4.15, 1.6, 5.4), (4.0, 1.5, 5.9), (-8.2, 3.5, 8.0), (8.6, 3.2, 8.6)):
        rod("trunk", (px, py, 0), (px + 0.3, py, h), 0.16, trunk, 12)
        top = Vector((px + 0.3, py, h))
        for k in range(17):
            a, up, L = TAU * k / 17 + rr.uniform(-0.1, 0.1), rr.uniform(0.1, 1.0), rr.uniform(1.5, 2.1)
            dr = Vector((math.cos(a), math.sin(a), 0))
            sd = Vector((-dr.y, dr.x, 0))
            grid("frond", 14, 2, lambda u, v: tuple(top + dr * L * u + Vector((0, 0, up * u * 1.6 - 2.3 * u * u)) + sd * (v - 0.5) * 0.75 * math.sin(PI * (0.08 + 0.9 * u)) + Vector((0, 0, -0.18 * abs(v - 0.5) * 2))), [leaf])
    c = Vector((0.0, -0.75, 4.6))
    P = onion(tuple(c), 1.18)
    steel = plain("cable", (0.10, 0.10, 0.11), 0.4, metal=0.9)
    hook = c + Vector((0.12, 0, 1.60 * 1.18))
    rod("pole", (0.12, gy + 0.2, gh + 0.55), (0.12, c.y - 0.25, gh + 1.75), 0.055, white, 12)
    pull = Vector((0.12, c.y, gh + 1.62))
    ball("pulley", pull, 0.10, steel)
    ln = cyl("line", (0, 0, 0), 0.016, 1.0, steel)
    coming_down(P, hook, 1.75, 0.50, 0.25)
    load = O["load"]

    def pay(t):  # the line runs out over the pulley
        a = load.location - Vector((0, 0, 0.3))
        ln.location, ln.scale = (a + pull) / 2, (1, 1, (pull - a).length)
    ANIM.append(pay)
    area("onlight", (-3.5, -7.5, 4.0), (0, -0.7, 5.4), 2.5, 420, (1.0, 0.86, 0.68))
    for x in (-13, -4.5, 4.5, 14):
        spot("wash", (x, -3.5, 0.6), (x, 4, 5.0), 1500, (1.0, 0.78, 0.55), 80, 0.8, 0.4)
    for o in list(scene.objects):  # nobody stands inside the buildings
        if o.name.startswith("P_") and not o.hide_render and o.location.y > (-1.4 if abs(o.location.x) < 4 else 1.6):
            bpy.data.objects.remove(o)
    townsfolk() if TOWN[0] else acting.crowd(NOW, 4, 8, cam=(1.2, -13.8))
    front_row(((1.95, -10.6), (0.35, -10.9), (2.9, -10.0), (-1.75, -10.2)), (-0.65, -9.5))
    dolly((1.5, -14.6, 1.75), (0, 2, 5.9), (1.0, -13.4, 1.75), (0, 2, 5.6), D)
    scene.camera.data.lens = 56
    return D


def burst(name, n, src, vel, t0, size, mat, seed=1, spread=(1.6, 1.6, 2.2), over=0.35, floor=None):
    """Water thrown up at t0: n drops from points of the box `src`, on ballistic paths, drawn as short streaks."""
    import numpy as np
    g = np.random.default_rng(seed)
    lo, hi = np.array([b[0] for b in src]), np.array([b[1] for b in src])
    p0, v0 = g.uniform(lo, hi, (n, 3)), np.array(vel) + g.normal(0, 1, (n, 3)) * np.array(spread)
    st, sz = t0 + over * g.random((n, 1)), size * np.minimum(3.0, g.lognormal(0, 0.6, (n, 1)))
    o = mesh(name, [(0, 0, 0)] * (4 * n), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], [mat], [0] * n, smooth=False)

    def f(t):
        q = np.maximum(t - st, 0)
        p = p0 + (v0 * (1 - np.exp(-0.5 * q)) / 0.5) + np.array([0, 0, -4.9]) * q * q
        v = v0 * np.exp(-0.5 * q) + np.array([0, 0, -9.8]) * q
        on = (t > st) & (p[:, 2:] > (floor if floor is not None else -1e9))
        a = (v * 0.010 + g_unit * sz) * on
        b = side * sz * 0.5 * on
        o.data.vertices.foreach_set("co", np.stack([p - a - b, p + a - b, p + a + b, p - a + b], 1).ravel())
        o.data.update()
    g_unit, side = g.normal(0, 0.5, (n, 3)), np.tile([1.0, 0.0, 0.0], (n, 1))
    ANIM.append(f)
    return o


def c10w():
    """On deck as the Arniston strikes: Charles Scott on a rope, a mother and child, men at the mast and the rail, the foremast going."""
    import acts
    D, H = 4.7, acts.HIT
    made, slack = breaking_ship()
    storm_sky(0.42, 150)
    s = ship.make_ship("reefed", brace=-0.75, wind=1.2, seed=3)
    s.location = (0, 0, -1.4)
    dz = ship.deck_z
    topple(made[0], slack, H + 0.15)

    def att(t):  # heel, pitch (radians) and lift (m): two swells, then she strikes, lurches and hangs there
        u = max(0.0, t - H)
        k = 1 - math.exp(-u * 5)
        return (math.radians(8 + 3.0 * math.sin(t * 1.6) * (1 - 0.8 * k) + 10 * k + 5 * math.exp(-u * 1.5) * math.sin(u * 7.5) + 1.2 * k * math.sin(u * 2.6)),
                math.radians(-1.5 + 1.2 * math.sin(t * 1.3) + 3.2 * k + 1.8 * math.exp(-u * 1.8) * math.sin(u * 8.5)), 0.5 * math.sin(t * 1.5) * (1 - k) + 0.75 * k + 0.35 * math.exp(-u * 2) * math.sin(u * 9))
    z0 = s.location.z

    def work(t):
        a, b, c = att(t)
        s.rotation_euler, s.location.z = (b, a, 0), z0 + c
    ANIM.append(work)

    def put(name, x, y, yaw, off=0.0, keep=0.62):
        o = acting.play(name, (x, y, dz(y) + 0.03), yaw, off, 1.0, parent=s)
        o.rotation_mode = "QUATERNION"
        ANIM.append(lambda t: setattr(o, "rotation_quaternion", (Matrix.Rotation(-keep * att(t)[0], 3, "Y") @ Matrix.Rotation(yaw, 3, "Z")).to_quaternion()))  # people lean back towards upright
        return o
    X, Y, W = 0.62, -3.95, 0.18
    put("x_scott", X, Y, W, keep=0.0)
    hemp = plain("hemp", (0.30, 0.22, 0.12), 0.8)
    q = Vector((X + 0.36 * math.sin(W), Y - 0.36 * math.cos(W), dz(Y)))
    rp = lines("fall", [[q + Vector((0, 0, 0.02 + 0.25 * k)) for k in range(36)]], 0.016, hemp)
    rp.parent = s
    put("x_mother", -0.62, -2.05, 0.35)
    put("x_child", -0.62, -2.05, 0.35)
    put("x_mast", 0.55, -0.42, -2.25)
    edge = lambda y: ship.half((y + ship.LEN / 2) / ship.LEN, ship.rail((y + ship.LEN / 2) / ship.LEN)) - 0.22 - 0.42
    for n, y, off in (("x_rail1", -1.2, 0.0), ("x_rail2", 0.4, 0.1), ("x_rail1", 3.2, 0.2), ("x_rail2", 5.0, 0.0)):
        put(n, edge(y), y, PI / 2 + 0.05, off, 0.3)
    storm_sea(seed=6, waves=8.5)
    water_moves((3.0, -1.6), 1.0)
    rain(((-7, 9), (-4.9, 9), (4, 17)), 5200, (4.2, 0.6, -10.5))
    foam = plain("spray", (0.80, 0.86, 0.88), 0.35, alpha=0.42)
    ex = edge(0) + 0.9
    for i, (t0, y0, y1, n, v) in enumerate(((H + 0.05, -1.5, 6.0, 110000, 8.2), (H + 2.05, 0.5, 9.0, 70000, 6.6))):  # over the lee rail
        burst("splash", n, ((ex, ex + 0.7), (y0, y1), (dz(0) - 0.6, dz(0) + 0.9)), (-2.3, 0.5, v), t0, 0.0042, foam, i + 3, floor=dz(0) - 0.3)
    haze((0, 150, 60), (2400, 900, 150), 0.0024, (0.60, 0.66, 0.70))
    area("break_light", (-120, 320, 170), (0, 0, 10), 90, 2.0e5, (0.85, 0.92, 1.0))
    area("sky_key", (-3.4, -9.0, dz(0) + 5.0), (X, Y, dz(Y) + 1.4), 2.4, 760, (0.74, 0.86, 1.0))
    area("rim", (3.8, 1.5, dz(0) + 5.0), (X, Y, dz(Y) + 1.4), 1.6, 260, (0.80, 0.90, 1.0))
    c = camera((0, 0, 0), (0, 1, 0), 40, dof=2.45, fstop=5.6)

    def shot(t):  # a hand-held camera on her deck: it goes with the ship but keeps half its balance
        u = ease(t / D)
        M = s.matrix_basis
        jolt = math.exp(-max(0, t - H) * 2.6) * (t > H)
        j = Vector([wob(t, i, 2.0) for i in (1, 2, 3)]) * 0.022 + Vector([math.sin((t - H) * w) for w in (31, 27, 36)]) * 0.05 * jolt
        p = M @ (Vector((-0.55, -6.55, dz(-6.5) + 1.42)).lerp(Vector((-0.30, -6.15, dz(-6.5) + 1.34)), u) + j)
        l = M @ (Vector((0.40, -3.6, dz(-3.6) + 1.62)).lerp(Vector((0.42, -3.6, dz(-3.6) + 1.58)), u) + j * 0.4)
        f = (l - p).normalized()
        up = (Vector((0, 0, 1)) * 0.72 + M.to_3x3() @ Vector((0, 0, 1)) * 0.28).normalized()
        r_ = f.cross(up).normalized()
        c.matrix_world = Matrix.Translation(p) @ Matrix((r_, r_.cross(f), -f)).transposed().to_4x4()
    ANIM.append(shot)
    return D


def c18b_v2():
    """The 1907 ball again, and this time it plainly comes down: in from the top of the picture, past the camera."""
    c18b()
    D = 3.6
    e = O["ballclose"]
    ANIM[-2] = lambda t: setattr(e, "location", (0, 33, 117.95 - 0.25 * t - 0.60 * t * ease(t / 1.0)))
    ANIM.pop()
    dolly((-1.8, 28.7, 115.2), (0.1, 33, 116.0), (-1.7, 28.85, 115.2), (0.1, 33, 115.75), D)
    return D


def c20_v3():
    """The last 7 s of clip 20 with the ball falling the whole length of its pole; it lands at 5.4 s."""
    c20_v2()
    g = O["group"]
    ANIM[0] = lambda t: setattr(g, "location", (0, 0, max(-7.1, 2.3 - 1.75 * (t - 3.5))))
    ANIM[:] = [lambda t, f=f: f(t + 3.5) for f in ANIM]
    return 7.0


def c04s():
    """Fair weather on the same deck: Charles Scott, carpenter's mate, planing a plank."""
    import acts
    c04_v2()
    ANIM.pop()  # that clip's camera
    D = 4.7
    s, dz = O["ship"], ship.deck_z
    for o in scene.objects:  # clear his place
        if o.name.split(".")[0] in ("act_d_lady", "act_d_tug", "act_d_crutch", "act_d_haul", "act_d_gent", "fall", "crutch") or (o.name.startswith("coil") and (o.location.xy - Vector((-1.0, -3.8))).length < 1.0):
            o.hide_render = True
    X, Y, W = 0.62, -3.95, 0.10
    e = link(O.new("bench", None))
    e.parent, e.location, e.rotation_euler = s, (X, Y, dz(Y) + 0.03), (0, 0, W)
    acting.play("x_plane", (X, Y, dz(Y) + 0.03), W, parent=s)
    deal, ash = scanned("deal", "weathered_planks", 0.9, tint=(2.6, 1.95, 1.25), rough=0.6), plain("beech", (0.36, 0.20, 0.085), 0.45)
    P = [box("deal", (0.02, -0.42, 0.80), (1.75, 0.22, 0.045), deal, bevel=0.003)]
    for x in (-0.62, 0.62):
        P.append(box("horse", (x, -0.42, 0.745), (0.09, 0.62, 0.065), deal, bevel=0.004))
        P += [rod("leg", (x + a * 0.02, -0.42 + b * 0.24, 0.72), (x + a * 0.16, -0.42 + b * 0.33, 0.0), 0.024, ash, 8) for a in (-1, 1) for b in (-1, 1)]
    pl = link(O.new("plane", None))
    steel = plain("iron", (0.35, 0.35, 0.36), 0.3, metal=1.0)
    Q = [box("stock", (0, 0, 0.034), (0.36, 0.066, 0.064), ash, bevel=0.004), box("wedge", (-0.02, 0, 0.082), (0.02, 0.044, 0.07), ash, rot=(0, -0.7, 0), bevel=0.003),
         box("blade", (-0.034, 0, 0.088), (0.004, 0.046, 0.10), steel, rot=(0, -0.7, 0)), box("tote", (-0.125, 0, 0.095), (0.03, 0.026, 0.085), ash, rot=(0, 0.25, 0), bevel=0.008)]
    for o in Q:
        o.parent = pl
    r = random.Random(3)
    wood = plain("shaving", (0.80, 0.60, 0.36), 0.6)
    for i in range(26):  # shavings on the plank and round his feet
        on = i < 7
        x, y, z = (r.uniform(-0.75, 0.75), r.uniform(-0.50, -0.47), 0.835) if on else (r.uniform(-0.8, 0.8), r.uniform(-0.8, -0.1), 0.012)
        R0, n, w = r.uniform(0.010, 0.022), r.uniform(1.0, 2.2), r.uniform(0.016, 0.034)
        o = grid("curl", 36, 1, lambda u, v: ((R0 + 0.006 * u) * math.cos(TAU * n * u), (v - 0.5) * w + 0.012 * u, R0 + (R0 + 0.006 * u) * math.sin(TAU * n * u)), [wood])
        o.location, o.rotation_euler = (x, y, z), (0, 0, r.uniform(0, PI))
        P.append(o)
    for o in P + [pl]:
        o.parent = e

    def work(t):
        x, z = acts.stroke(t)
        pl.location = (x, -0.42, 0.8235 + z)
    ANIM.append(work)
    z = dz(-6.5)
    k = area("scott_key", (-1.9, -6.6, z + 2.7), (X, Y, dz(Y) + 1.4), 1.6, 95, (1.0, 0.88, 0.72))
    k.parent = s
    scene.camera.data.lens, scene.camera.data.dof.focus_distance = 47, 2.75
    dolly((-0.30, -6.75, z + 1.34), (0.54, -3.95, z + 1.46), (-0.12, -6.35, z + 1.32), (0.57, -3.95, z + 1.44), D)
    return D


# the same shots with the re-baked figures: faces, breath and eyes come from acts.py
c04s_v2, c10w_v2, c10_v4, c05b_v3, c12_v3 = c04s, c10w, c10_v3, c05b_v2, c12_v2


def town(k, scene_):
    def f():
        TOWN[0] = k
        return scene_()
    return f


c19_v3, c19b_v2, c19c_v2 = town("i", c19_v2), town("m", c19b), town("b", c19c)

# the same shots again with the clay puppets of toy.py in softer, model-like sets
c04s_v3, c10w_v3, c04_v3, c05b_v4, c10_v5, c12_v4 = c04s, c10w, c04_v2, c05b_v2, c10_v3, c12_v2
c13_v3, c15_v3, c20_v4 = c13_v2, c15_v2, town("n", c20_v3)


def c18_v3():
    D = c18_v2()
    scene.camera.data.dof.focus_distance = 150  # the lit ball on the far tower stays sharp, the hats in front go soft
    return D


c19_v4, c19b_v3, c19c_v3 = c19_v3, c19b_v2, c19c_v2


# after the fact-check of the clay pictures: a black time ball, the potato lit from inside, a whole MoonPie
def black_ball(shot):
    def f():
        D = shot()
        black = plain("ballblack", (0.030, 0.026, 0.024), 0.7)
        for o in scene.objects:
            if o.name.startswith("timeball"):
                o.data.materials[0] = black
        return D
    return f


def c19_v5():
    D = c19_v3()
    b = nodes_of(bpy.data.materials["russet"])[1]
    b.inputs["Emission Strength"].default_value = 2.4
    return D


def c19b_v4():
    BITE[0] = False
    return c19b_v2()


def c19b_v5():
    D = c19b_v4()
    O["confetti"].hide_render = True  # no source shows confetti at Mobile's midnight drop
    return D


c13_v4, c15_v4 = black_ball(c13_v2), black_ball(c15_v2)
c19c_v4, c20_v5 = c19c_v3, c20_v4

# captions cover the bottom quarter of the picture: these shots are framed higher (share of the height) and wider (lens factor)
RAISE = {"c13_v4": (0.08, 1), "c15_v4": (0.17, 0.75), "c19_v5": (0.19, 1), "c19b_v4": (0.15, 1), "c19b_v5": (0.15, 1), "c19c_v4": (0.18, 1), "c20_v5": (0.18, 1)}


def framed(name):
    D = globals()[name]()
    if name in RAISE:
        up, wide = RAISE[name]
        c = scene.camera.data
        c.shift_y -= up
        c.lens *= wide
    return D


if __name__ == "__main__":
    acting.TOY = acting.TOY or args.scene in toy.SOFT
    render_clip(framed(args.scene))
