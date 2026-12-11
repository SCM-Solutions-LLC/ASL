"""(3200) Phaethon in 3D: Cycles clips for the Geminids short (src/shorts/geminids), replacing the low-poly rock.

Not part of `npm run setup`: run it with an installed Blender 5.3 (Metal GPU).
  blender -b --factory-startup --python tools/blender/phaethon.py -- --scene A --out /tmp/p/A
  blender -b --factory-startup --python tools/blender/phaethon.py -- --scene A --out /tmp/p/A --only 143
Film grain is added in ffmpeg, so stills and clips match:
  ffmpeg -framerate 30 -i /tmp/p/A/%04d.png -vf noise=alls=5:allf=t -c:v libx264 -crf 18 -pix_fmt yuv420p public/3d/phaethon-A.mp4
  ffmpeg -i /tmp/p/A/0143.png -vf noise=alls=5 -q:v 2 review/geminids-blender-stills/A.jpg

Scenes (1080x1920, 30 fps, 285 frames = 9.5 s; subject in the middle 60% of the height, top 20% kept calm
for the headline box; slow, steady camera moves only):
- A  hero: Phaethon turning slowly, hard sunlight from the left, slow push-in.
- B  heat: very close to the Sun: warm light and a warm sky glow on the Sun side, the sunlit face glowing
     dull red-orange (~700 C); the night side stays black. A heat-haze
     shimmer, if wanted, is a post effect (not done here).
- C  cracks: skimming low over the surface; thin cracks open with a faint glow inside, grains and dust
     lift off slowly.
- D1 tail-dust: wide; a short, faint, pale grey dust tail pointing straight away from the Sun.
- D2 tail-sodium: same framing; the tail is a soft glowing yellow-orange gas (sodium emission, no dust).
- E  breakup: a larger, different parent body breaks into several big fragments inside an expanding dust
     cloud; one rounder fragment, blue-grey like Phaethon, is left. No fire, no flash.
- F  flyby: a generic spacecraft (boxy bus, two solar wings, dish, no markings) passes in the
     foreground with Phaethon large behind it.

What is measured and what is not: Phaethon is ~5 km across, roughly spheroidal with an equatorial ridge
(Arecibo radar), dark and bluish (B-type). Craters, boulders, cracks, tail length and density, the
breakup and the spacecraft are illustrative. Sizes in D/E/F are not to scale.

Everything is procedural (own work): no downloaded models, textures or HDRIs.
"""
import argparse
import math
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Vector

p = argparse.ArgumentParser()
p.add_argument("--scene", required=True, choices=["A", "B", "C", "D1", "D2", "E", "F"])
p.add_argument("--out", required=True)
p.add_argument("--width", type=int, default=1080)
p.add_argument("--samples", type=int, default=32)
p.add_argument("--only", type=int, nargs="*", help="render just these frames (stills); default: the whole clip")
p.add_argument("--cpu", action="store_true")
p.add_argument("--save", help="also save the built scene as this .blend")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else None)

FPS, LEN = 30, 285
S = args.scene
t0 = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, LEN


def node(nt, kind, loc=(0, 0), **inputs):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def link(nt, a, b):
    nt.links.new(a, b)


def mnode(nt, op, a=None, b=None, loc=(0, 0)):
    """Math node; a and b are numbers or sockets. Returns the output socket."""
    n = node(nt, "ShaderNodeMath", loc)
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            link(nt, v, n.inputs[i])
    return n.outputs[0]


def frame_driver(sock, expr):
    sock.driver_add("default_value").driver.expression = expr


# ---------------------------------------------------------------- shapes


def rand_dirs(rng, n):
    v = rng.normal(size=(n, 3))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def crater_profile(x, a, f):
    """Height change at x = distance / crater radius: bowl with a flattened floor, raised rim."""
    depth, rim = 0.16 * a * f, 0.045 * a * f
    bowl = np.where(x < 1, depth * (x * x - 1) * (1 - 0.35 * np.exp(-((x / 0.35) ** 2))), 0.0)
    return bowl + rim * np.exp(-(((x - 1) / 0.22) ** 2))


class RockShape:
    """Radius as a function of direction: a spheroid with an optional equatorial ridge, low-frequency
    lumps, and craters with a power-law size distribution (many small, few large)."""

    def __init__(self, seed, ncraters=2600, amin=0.008, amax=0.34, ridge=0.04, lumps=0.025, squash=0.93):
        rng = np.random.default_rng(seed)
        self.ridge, self.squash = ridge, squash
        self.lump_v = rand_dirs(rng, 14)
        self.lump_f = rng.uniform(1.2, 4.5, 14)
        self.lump_a = lumps * rng.uniform(0.3, 1.0, 14) / self.lump_f ** 0.6
        self.lump_p = rng.uniform(0, 2 * math.pi, 14)
        u = rng.random(ncraters)
        self.cr_c = rand_dirs(rng, ncraters)
        self.cr_a = amin / np.sqrt(1 - u * (1 - (amin / amax) ** 2))  # N(>a) ~ a^-2
        self.cr_f = rng.uniform(0.25, 1.0, ncraters)  # degraded (old) .. fresh

    def radius(self, P):
        z = P[:, 2]
        r = 1.0 + self.ridge * np.exp(-((z / 0.15) ** 2)) - 0.04 * z * z
        r += (self.lump_a * np.cos(P @ self.lump_v.T * self.lump_f + self.lump_p)).sum(1)
        for c, a, f in zip(self.cr_c, self.cr_a, self.cr_f):
            cosd = P @ c
            idx = np.nonzero(cosd > math.cos(1.7 * a))[0]
            if idx.size:
                r[idx] += crater_profile(np.arccos(np.clip(cosd[idx], -1, 1)) / a, a, f)
        return r


def icosphere_mesh(name, subdiv):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    return me


def link_obj(name, data):
    o = bpy.data.objects.new(name, data)
    scene.collection.objects.link(o)
    return o


def rock(name, shape, subdiv, scale=(1, 1, 1), mat=None, loc=(0, 0, 0)):
    me = icosphere_mesh(name, subdiv)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    P = co.reshape(-1, 3)
    P /= np.linalg.norm(P, axis=1, keepdims=True)
    Q = P * shape.radius(P)[:, None] * np.array([1, 1, shape.squash]) * np.array(scale)
    me.vertices.foreach_set("co", Q.ravel())
    me.update()
    me.shade_smooth()
    if mat:
        me.materials.append(mat)
    o = link_obj(name, me)
    o.location = loc
    return o


def pebble_mesh(name, seed, subdiv=3, rough=0.25, mat=None):
    """Small irregular stone for boulders, grains and debris."""
    me = icosphere_mesh(name, subdiv)
    rng = np.random.default_rng(seed)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    P = co.reshape(-1, 3)
    v = rand_dirs(rng, 6)
    f = rng.uniform(1.0, 3.0, 6)
    r = 1 + rough * (np.cos(P @ v.T * f + rng.uniform(0, 6, 6)) / f).sum(1)
    P *= r[:, None] * rng.uniform(0.6, 1.0, 3)
    me.vertices.foreach_set("co", P.ravel())
    me.update()
    me.shade_smooth()
    if mat:
        me.materials.append(mat)
    return me


def power_sizes(rng, n, smin, smax):
    return smin / np.sqrt(1 - rng.random(n) * (1 - (smin / smax) ** 2))


def scatter_boulders(body, shape, mat, n, seed, smin=0.004, smax=0.02):
    """Boulders half-sunk into a RockShape body, parented to it."""
    rng = np.random.default_rng(seed)
    meshes = [pebble_mesh(f"boulder{i}", seed + i, mat=mat) for i in range(6)]
    D = rand_dirs(rng, n)
    R = shape.radius(D)
    sizes = power_sizes(rng, n, smin, smax)
    for i in range(n):
        o = link_obj("boulder", meshes[i % 6])
        o.location = Vector(D[i] * R[i] * np.array([1, 1, shape.squash])) * (1 - 0.35 * sizes[i])
        o.scale = (sizes[i],) * 3
        o.rotation_euler = Euler(rng.uniform(0, 6.3, 3))
        o.parent = body


# ---------------------------------------------------------------- materials


def rock_material(name, tint=(0.044, 0.055, 0.078), heat_dir=None, heat=0.0):
    """Dark blue-grey regolith: albedo variation, fine-grain bump, pebbly voronoi bump.
    heat_dir: unit vector toward the Sun; faces turned to it glow dull red-orange."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (1200, 0))
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", (900, 0), Roughness=0.93)
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    link(nt, bsdf.outputs[0], out.inputs["Surface"])
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    alb = node(nt, "ShaderNodeTexNoise", (-900, 300), Scale=3.0, Detail=8.0, Roughness=0.6)
    link(nt, tc.outputs["Object"], alb.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (-650, 300))
    e0, e1 = ramp.color_ramp.elements
    e0.position, e0.color = 0.35, (tint[0] * 0.7, tint[1] * 0.7, tint[2] * 0.72, 1)
    e1.position, e1.color = 0.7, (tint[0] * 1.35, tint[1] * 1.3, tint[2] * 1.25, 1)
    link(nt, alb.outputs["Fac"], ramp.inputs["Fac"])
    link(nt, ramp.outputs["Color"], bsdf.inputs["Base Color"])
    grain = node(nt, "ShaderNodeTexNoise", (-900, -50), Scale=220.0, Detail=10.0, Roughness=0.75)
    pebb = node(nt, "ShaderNodeTexVoronoi", (-900, -300), Scale=70.0)
    pebb.feature = "SMOOTH_F1"
    for t in (grain, pebb):
        link(nt, tc.outputs["Object"], t.inputs["Vector"])
    h = mnode(nt, "ADD", grain.outputs["Fac"], mnode(nt, "MULTIPLY", pebb.outputs["Distance"], 0.8))
    bump = node(nt, "ShaderNodeBump", (500, -200), Strength=0.8, Distance=0.004)
    link(nt, h, bump.inputs["Height"])
    link(nt, bump.outputs["Normal"], bsdf.inputs["Normal"])
    if heat_dir is not None:
        geo = node(nt, "ShaderNodeNewGeometry", (-900, -600))
        dot = node(nt, "ShaderNodeVectorMath", (-650, -600))
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = heat_dir
        link(nt, geo.outputs["Normal"], dot.inputs[0])
        lit = mnode(nt, "POWER", mnode(nt, "MAXIMUM", dot.outputs["Value"], 0.0), 1.6)
        var = mnode(nt, "ADD", mnode(nt, "MULTIPLY", alb.outputs["Fac"], 0.8), 0.6)
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.27, 0.05, 1)  # dull red-orange, ~700 C
        link(nt, mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", lit, var), heat), bsdf.inputs["Emission Strength"])
    return m


def principled(name, color, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m, b


def volume_material(name, color, density, field, emission=0.0, emit_color=(1, 1, 1), aniso=0.5):
    """field(nt) -> socket in 0..1 shaping density (and emission) inside the object."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (900, 0))
    v = node(nt, "ShaderNodeVolumePrincipled", (600, 0))
    v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Anisotropy"].default_value = aniso
    v.inputs["Emission Color"].default_value = (*emit_color, 1)
    f = field(nt)
    link(nt, mnode(nt, "MULTIPLY", f, density), v.inputs["Density"])
    if emission:
        link(nt, mnode(nt, "MULTIPLY", f, emission), v.inputs["Emission Strength"])
    link(nt, v.outputs[0], out.inputs["Volume"])
    return m


# ---------------------------------------------------------------- world, lights, camera


def world(star_gain=1.0, sun_glow=None):
    """Sparse procedural star field: voronoi cell centres as points, each with its own brightness and a
    slight warm/cool tint; most are faint. sun_glow=(direction toward Sun, strength): warm sky glow."""
    w = bpy.data.worlds.new("space")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputWorld", (1200, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0))
    vor = node(nt, "ShaderNodeTexVoronoi", (-650, 0), Scale=190.0, Randomness=1.0)
    link(nt, tc.outputs["Generated"], vor.inputs["Vector"])
    core = node(nt, "ShaderNodeMapRange", (-400, 0))
    core.inputs["From Max"].default_value = 0.022
    core.inputs["To Min"].default_value = 1.0
    core.inputs["To Max"].default_value = 0.0
    link(nt, vor.outputs["Distance"], core.inputs["Value"])
    pt = mnode(nt, "POWER", core.outputs["Result"], 7.0)
    sep = node(nt, "ShaderNodeSeparateColor", (-400, -250))
    link(nt, vor.outputs["Color"], sep.inputs[0])
    bright = mnode(nt, "POWER", sep.outputs[0], 9.0)  # most cells faint, a few bright
    s = mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", pt, bright), 9.0 * star_gain)
    tint = node(nt, "ShaderNodeMix", (0, -300))
    tint.data_type = "RGBA"
    tint.inputs["A"].default_value = (1.0, 0.86, 0.72, 1)
    tint.inputs["B"].default_value = (0.78, 0.86, 1.0, 1)
    link(nt, sep.outputs[1], tint.inputs["Factor"])
    bg = node(nt, "ShaderNodeBackground", (300, 0))
    link(nt, tint.outputs["Result"], bg.inputs["Color"])
    link(nt, s, bg.inputs["Strength"])
    last = bg.outputs[0]
    if sun_glow:
        d, k = sun_glow
        dot = node(nt, "ShaderNodeVectorMath", (0, 300))
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = d
        link(nt, tc.outputs["Generated"], dot.inputs[0])
        g = mnode(nt, "POWER", mnode(nt, "MAXIMUM", dot.outputs["Value"], 0.0), 6.0)
        gb = node(nt, "ShaderNodeBackground", (400, 300))
        gb.inputs["Color"].default_value = (1.0, 0.55, 0.22, 1)
        link(nt, mnode(nt, "MULTIPLY", g, k), gb.inputs["Strength"])
        add = node(nt, "ShaderNodeAddShader", (700, 0))
        link(nt, last, add.inputs[0])
        link(nt, gb.outputs[0], add.inputs[1])
        last = add.outputs[0]
    link(nt, last, out.inputs["Surface"])


def sun(name, toward, strength, color=(1.0, 0.97, 0.92), angle_deg=0.53):
    """toward: direction from the scene to the light."""
    L = bpy.data.lights.new(name, "SUN")
    L.energy = strength
    L.color = color
    L.angle = math.radians(angle_deg)
    o = link_obj(name, L)
    o.rotation_euler = (-Vector(toward)).to_track_quat("-Z", "Y").to_euler()
    return o


def rim_light(toward=(0.7, 0.9, 0.35), strength=0.6):
    return sun("rim", Vector(toward).normalized(), strength, color=(0.75, 0.85, 1.0), angle_deg=2.0)


def camera(lens, focus, fstop=8.0):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start = 0.001
    cd.clip_end = 10000.0
    cd.shift_y = 0.03  # subject a touch below centre: the top 20% carries the headline box
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    if isinstance(focus, bpy.types.Object):
        cd.dof.focus_object = focus
    else:
        cd.dof.focus_distance = focus
    cam = link_obj("cam", cd)
    scene.camera = cam
    return cam


def key(o, prop, f, value):
    setattr(o, prop, value)
    o.keyframe_insert(prop, frame=f)


def key_cam(cam, f, frm, to):
    key(cam, "location", f, Vector(frm))
    key(cam, "rotation_euler", f, (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler())


def interp(o, mode="LINEAR", scale_mode=None):
    """Set keyframe interpolation (Blender's default Bezier eases in and out, kept for cameras)."""
    ad = o.animation_data
    for fc in getattr(ad.action, "fcurves", []) if ad and ad.action else []:
        for k in fc.keyframe_points:
            k.interpolation = scale_mode if (scale_mode and fc.data_path == "scale") else mode


# ---------------------------------------------------------------- Phaethon

SUN_L = Vector((-1.0, 0.1, 0.3)).normalized()  # toward the Sun: from the left, a little behind and above


def phaethon(mat, subdiv=9, boulders=260):
    shape = RockShape(seed=3200)
    o = rock("phaethon", shape, subdiv, mat=mat)
    o.rotation_euler = (math.radians(12), math.radians(-8), 0)
    if boulders:
        scatter_boulders(o, shape, mat, boulders, seed=11)
    return o


def spin(o, degrees):
    e = o.rotation_euler.copy()
    key(o, "rotation_euler", 1, e)
    e.z += math.radians(degrees)
    key(o, "rotation_euler", LEN, e)
    interp(o)


# ---------------------------------------------------------------- scenes

if S == "A":
    world()
    sun("sun", SUN_L, 8.0)
    rim_light()
    spin(phaethon(rock_material("regolith")), 30)
    cam = camera(50, 5.4)
    key_cam(cam, 1, (0.4, -7.2, 0.9), (0, 0, 0.05))
    key_cam(cam, LEN, (0.3, -5.9, 0.7), (0, 0, 0.05))

elif S == "B":
    toward = Vector((-1.0, -0.2, 0.15)).normalized()
    world(star_gain=0.5, sun_glow=(toward, 0.35))
    sun("sun", toward, 5.0, color=(1.0, 0.9, 0.8), angle_deg=4.0)  # big, close Sun: softer shadow edge
    rim_light(strength=0.25)
    ph = phaethon(rock_material("hot_regolith", heat_dir=tuple(toward), heat=1.4))
    spin(ph, 20)
    cam = camera(50, 5.0)
    key_cam(cam, 1, (0.9, -6.6, 0.6), (0, 0, 0.05))
    key_cam(cam, LEN, (0.7, -6.0, 0.55), (0, 0, 0.05))

elif S == "C":
    # A patch of surface, 1 unit ~ 25 m, gently curved so the horizon falls away.
    world(star_gain=0.8)
    sun("sun", Vector((-1.0, 0.35, 0.2)).normalized(), 7.0)  # low, grazing: long shadows
    rim_light((0.4, 1.0, 0.3), 0.15)
    me = bpy.data.meshes.new("ground")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=820, y_segments=820, size=5.0)
    bm.to_mesh(me)
    bm.free()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    V = co.reshape(-1, 3)
    rng = np.random.default_rng(42)
    x, y = V[:, 0], V[:, 1] + 1.0

    def curve(px, py):
        return -(px * px + (py + 3.5) ** 2) / 80.0

    z = curve(x, y)
    for _ in range(10):
        f = rng.uniform(0.6, 3.0)
        th = rng.uniform(0, math.pi)
        z += 0.03 / f * np.cos(f * (x * math.cos(th) + y * math.sin(th)) + rng.uniform(0, 6))
    n = 700
    a = power_sizes(rng, n, 0.03, 1.2)
    cx, cy, fr = rng.uniform(-5, 5, n), rng.uniform(-4, 6, n), rng.uniform(0.3, 1.0, n)
    for k in range(n):
        d = np.hypot(x - cx[k], y - cy[k]) / a[k]
        m = d < 1.7
        if m.any():
            z[m] += crater_profile(d[m], a[k], fr[k])
    V[:, 1], V[:, 2] = y, z
    me.vertices.foreach_set("co", V.ravel())
    me.update()
    me.shade_smooth()
    link_obj("ground", me)
    mat = rock_material("regolith_close")
    # cracks: voronoi cell edges (jagged by a noise warp) in one region, opening over the clip
    nt = mat.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    tc = next(nd for nd in nt.nodes if nd.type == "TEX_COORD")
    warp = node(nt, "ShaderNodeTexNoise", (-1100, -900), Scale=6.0, Detail=6.0)
    link(nt, tc.outputs["Object"], warp.inputs["Vector"])
    wv = node(nt, "ShaderNodeVectorMath", (-850, -900))
    wv.operation = "SCALE"
    wv.inputs["Scale"].default_value = 0.08
    link(nt, warp.outputs["Color"], wv.inputs[0])
    wadd = node(nt, "ShaderNodeVectorMath", (-650, -900))
    link(nt, tc.outputs["Object"], wadd.inputs[0])
    link(nt, wv.outputs[0], wadd.inputs[1])
    cell = node(nt, "ShaderNodeTexVoronoi", (-450, -900), Scale=3.5)
    cell.feature = "DISTANCE_TO_EDGE"
    link(nt, wadd.outputs[0], cell.inputs["Vector"])
    width = node(nt, "ShaderNodeValue", (-450, -1150))
    frame_driver(width.outputs[0], f"0.0006 + 0.0028 * min(max((frame - 20) / {LEN - 40}, 0), 1)")
    crack = node(nt, "ShaderNodeMapRange", (-200, -900))
    crack.interpolation_type = "SMOOTHSTEP"
    crack.inputs["To Min"].default_value = 1.0
    crack.inputs["To Max"].default_value = 0.0
    link(nt, cell.outputs["Distance"], crack.inputs["Value"])
    link(nt, width.outputs[0], crack.inputs["From Max"])
    reg = node(nt, "ShaderNodeVectorMath", (-450, -1350))
    reg.operation = "DISTANCE"
    reg.inputs[1].default_value = (0.05, -2.25, 0.0)  # cracked patch just ahead of the camera
    link(nt, tc.outputs["Object"], reg.inputs[0])
    regm = node(nt, "ShaderNodeMapRange", (-200, -1350))
    regm.inputs["From Min"].default_value = 0.5
    regm.inputs["From Max"].default_value = 0.15
    link(nt, reg.outputs["Value"], regm.inputs["Value"])
    cm = mnode(nt, "MULTIPLY", crack.outputs["Result"], regm.outputs["Result"])
    bb = node(nt, "ShaderNodeBlackbody", (300, -1150), Temperature=1150.0)
    link(nt, bb.outputs[0], bsdf.inputs["Emission Color"])
    link(nt, mnode(nt, "MULTIPLY", cm, 0.6), bsdf.inputs["Emission Strength"])
    bump = next(nd for nd in nt.nodes if nd.type == "BUMP")
    hgt = bump.inputs["Height"].links[0].from_socket
    link(nt, mnode(nt, "SUBTRACT", hgt, mnode(nt, "MULTIPLY", cm, 3.0)), bump.inputs["Height"])
    me.materials.append(mat)
    stones = [pebble_mesh(f"stone{i}", 100 + i, mat=mat) for i in range(8)]
    for i, sz in enumerate(power_sizes(rng, 500, 0.008, 0.09)):
        px, py = rng.uniform(-3, 3), rng.uniform(-3.2, 4)
        o = link_obj("stone", stones[i % 8])
        o.location = (px, py, curve(px, py))
        o.scale = (sz, sz, sz * 0.7)
        o.rotation_euler = Euler(rng.uniform(0, 6.3, 3))
    # grains and dust lifting slowly off the cracked patch in the foreground
    dustm, _ = principled("dust", (0.35, 0.36, 0.38), rough=0.9)
    grain_meshes = [pebble_mesh(f"grain{i}", 300 + i, subdiv=2, mat=mat) for i in range(5)]
    dust_mesh = pebble_mesh("dustbit", 400, subdiv=1, rough=0.1, mat=dustm)
    for i in range(260):
        big = i < 45
        o = link_obj("grain" if big else "dust", grain_meshes[i % 5] if big else dust_mesh)
        px, py = rng.uniform(-0.55, 0.55), rng.uniform(-2.75, -1.7)
        pz = curve(px, py)
        o.scale = (rng.uniform(0.006, 0.014) if big else rng.uniform(0.0015, 0.003),) * 3
        start = int(rng.uniform(1, LEN * 0.6))
        rise = rng.uniform(0.02, 0.06) if big else rng.uniform(0.04, 0.14)
        drift = Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.05), rise * (LEN - start) / LEN))
        key(o, "location", 1, Vector((px, py, pz - 0.01)))
        key(o, "location", start, Vector((px, py, pz - 0.01)))
        key(o, "location", LEN, Vector((px, py, pz)) + drift)
        key(o, "rotation_euler", 1, Euler(rng.uniform(0, 6.3, 3)))
        key(o, "rotation_euler", LEN, Euler(rng.uniform(0, 6.3, 3)))
        interp(o)
    cam = camera(35, 1.1)
    key_cam(cam, 1, (-0.05, -3.35, 0.2), (0.05, -2.0, -0.12))
    key_cam(cam, LEN, (0.05, -3.1, 0.18), (0.1, -1.8, -0.12))

elif S in ("D1", "D2"):
    # Wide: Sun to the upper left, tail down and away from it.
    toward = Vector((-0.55, -0.15, 0.82)).normalized()
    world()
    sun("sun", toward, 6.0)
    rim_light(strength=0.3)
    spin(phaethon(rock_material("regolith"), subdiv=8, boulders=0), 15)
    L = 9.0
    axis = -toward
    me = bpy.data.meshes.new("tail")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1.3, radius2=3.6, depth=L)
    bm.to_mesh(me)
    bm.free()
    tail = link_obj("tail", me)
    tail.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    tail.location = axis * (L / 2 - 0.4)
    tail.visible_shadow = False

    def tail_field(nt, wisp=0.6):
        tc = node(nt, "ShaderNodeTexCoord", (-1100, 0))
        sep = node(nt, "ShaderNodeSeparateXYZ", (-900, 0))
        link(nt, tc.outputs["Object"], sep.inputs[0])
        t = mnode(nt, "MAXIMUM", mnode(nt, "MINIMUM", mnode(nt, "ADD", mnode(nt, "DIVIDE", sep.outputs["Z"], L), 0.5), 1.0), 0.0)
        rr = mnode(nt, "SQRT", mnode(nt, "ADD", mnode(nt, "MULTIPLY", sep.outputs["X"], sep.outputs["X"]),
                                     mnode(nt, "MULTIPLY", sep.outputs["Y"], sep.outputs["Y"])))
        width = mnode(nt, "ADD", 0.45, mnode(nt, "MULTIPLY", t, 2.6))  # widening fan
        rad = mnode(nt, "POWER", mnode(nt, "MAXIMUM", mnode(nt, "SUBTRACT", 1.0, mnode(nt, "DIVIDE", rr, width)), 0.0), 2.0)
        along = mnode(nt, "POWER", mnode(nt, "SUBTRACT", 1.0, t), 1.8)
        head = mnode(nt, "MINIMUM", mnode(nt, "MULTIPLY", t, 14.0), 1.0)  # starts just behind the rock
        nz = node(nt, "ShaderNodeTexNoise", (-700, -400), Scale=1.4, Detail=4.0)
        link(nt, tc.outputs["Object"], nz.inputs["Vector"])
        w = mnode(nt, "ADD", 1.0 - wisp, mnode(nt, "MULTIPLY", nz.outputs["Fac"], wisp * 1.6))
        return mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", rad, along), head), w)

    if S == "D1":  # dust: scatters sunlight, pale grey, faint
        vm = volume_material("dust_tail", (0.78, 0.78, 0.8), 0.7, tail_field, emission=0.05,
                             emit_color=(0.8, 0.8, 0.82), aniso=0.55)
    else:  # sodium: glows by itself (589 nm), almost no scattering
        vm = volume_material("sodium_tail", (1.0, 0.75, 0.25), 0.0005, lambda nt: tail_field(nt, 0.35),
                             emission=0.75, emit_color=(1.0, 0.68, 0.16), aniso=0.0)
    me.materials.append(vm)
    target = axis * 3.2
    cam = camera(50, 21.0)
    key_cam(cam, 1, target + Vector((1.5, -21.0, 1.0)), target)
    key_cam(cam, LEN, target + Vector((1.2, -20.0, 0.9)), target)

elif S == "E":
    # A larger, lumpier, browner parent body: one piece until BREAK, then it comes apart.
    world()
    sun("sun", SUN_L, 6.0)
    rim_light()
    BREAK = 60
    parent_mat = rock_material("parent", tint=(0.068, 0.064, 0.060))
    ph_mat = rock_material("regolith")
    rng = np.random.default_rng(9)
    whole = rock("parent", RockShape(seed=77, lumps=0.09, ridge=0.0, squash=0.85), 8, scale=(2.0, 1.25, 1.15), mat=parent_mat)
    whole.rotation_euler = (0.2, 0.1, 0.3)
    key(whole, "scale", BREAK, Vector((1, 1, 1)))
    key(whole, "scale", BREAK + 1, Vector((0, 0, 0)))  # gone the frame the fragments take over
    interp(whole, "CONSTANT")
    # (centre inside the parent, size, seed, material, squash); seed 3200 is the Phaethon-like fragment
    pieces = [((-0.95, 0.15, 0.1), 0.85, 3200, ph_mat, 0.97),
              ((0.85, -0.1, 0.25), 0.75, 21, parent_mat, 0.8),
              ((0.3, 0.35, -0.6), 0.6, 22, parent_mat, 0.75),
              ((0.25, -0.5, 0.65), 0.55, 23, parent_mat, 0.8),
              ((-0.2, 0.6, 0.55), 0.5, 24, parent_mat, 0.7),
              ((1.6, 0.3, -0.3), 0.45, 25, parent_mat, 0.75),
              ((-0.3, -0.45, -0.55), 0.5, 26, parent_mat, 0.8)]
    for c, r, seed, mat, squash in pieces:
        ph_like = seed == 3200
        shape = RockShape(seed=seed, ncraters=2600 if ph_like else 700, amax=0.34 if ph_like else 0.18, lumps=0.025 if ph_like else 0.13,
                          ridge=0.04 if ph_like else 0.0, squash=squash)
        o = rock(f"frag{seed}", shape, 8 if ph_like else 7, scale=(r, r * rng.uniform(0.8, 1.0), r), mat=mat)
        c = Vector(c)
        c.rotate(whole.rotation_euler)
        drift = Vector((-0.35, -0.15, 0.05)) if ph_like else c.normalized() * rng.uniform(0.45, 0.8)
        key(o, "scale", 1, Vector((0, 0, 0)))
        key(o, "scale", BREAK + 1, Vector((1, 1, 1)))
        key(o, "location", BREAK, c)
        key(o, "location", LEN, c + drift * 2.4)
        rot = Euler(rng.uniform(0, 6.3, 3))
        key(o, "rotation_euler", BREAK, rot)
        key(o, "rotation_euler", LEN, Euler([v + rng.uniform(-0.45, 0.45) for v in rot]))
        interp(o, "LINEAR", "CONSTANT")
    stones = [pebble_mesh(f"deb{i}", 500 + i, mat=parent_mat) for i in range(6)]
    for i in range(160):
        o = link_obj("debris", stones[i % 6])
        d = Vector(rand_dirs(rng, 1)[0])
        start = Vector((d.x * 1.6, d.y * 1.0, d.z * 0.9))
        sz = rng.uniform(0.02, 0.09)
        key(o, "scale", 1, Vector((0, 0, 0)))
        key(o, "scale", BREAK + 1, Vector((sz, sz, sz)))
        key(o, "location", BREAK, start)
        key(o, "location", LEN, start + d * rng.uniform(1.2, 3.8))
        key(o, "rotation_euler", BREAK, Euler(rng.uniform(0, 6.3, 3)))
        key(o, "rotation_euler", LEN, Euler(rng.uniform(0, 6.3, 3)))
        interp(o, "LINEAR", "CONSTANT")
    # expanding dust cloud, thinning as it grows
    cloud = link_obj("cloud", icosphere_mesh("cloud", 4))

    def cloud_field(nt):
        tc = node(nt, "ShaderNodeTexCoord", (-1100, 0))
        ln = node(nt, "ShaderNodeVectorMath", (-900, 0))
        ln.operation = "LENGTH"
        link(nt, tc.outputs["Object"], ln.inputs[0])
        ball = mnode(nt, "POWER", mnode(nt, "MAXIMUM", mnode(nt, "SUBTRACT", 1.0, ln.outputs["Value"]), 0.0), 1.3)
        nz = node(nt, "ShaderNodeTexNoise", (-900, -300), Scale=2.5, Detail=6.0, Roughness=0.6)
        link(nt, tc.outputs["Object"], nz.inputs["Vector"])
        lumpy = mnode(nt, "POWER", nz.outputs["Fac"], 2.2)
        thin = node(nt, "ShaderNodeValue", (-900, -500))
        frame_driver(thin.outputs[0], f"0 if frame <= {BREAK} else 1.0 / (1 + ((frame - {BREAK}) / 45.0) ** 2)")
        return mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", ball, lumpy), thin.outputs[0])

    cloud.data.materials.append(volume_material("dust_cloud", (0.7, 0.68, 0.66), 4.0, cloud_field, aniso=0.45))
    key(cloud, "scale", BREAK, Vector((2.0, 1.4, 1.3)))
    key(cloud, "scale", LEN, Vector((5.6, 4.8, 4.6)))
    cam = camera(50, 11.0)
    key_cam(cam, 1, (0.8, -11.6, 1.2), (-0.3, 0, 0.1))
    key_cam(cam, LEN, (0.5, -12.4, 1.1), (-0.4, 0, 0.1))

elif S == "F":
    world()
    sun("sun", SUN_L, 6.0)
    rim_light()
    spin(phaethon(rock_material("regolith")), 10)
    # generic spacecraft, ~0.38 units across with wings, no markings
    gold, b = principled("mli", (0.95, 0.66, 0.26), metal=1.0, rough=0.28)  # crinkled gold foil
    nt = gold.node_tree
    nz = node(nt, "ShaderNodeTexNoise", (-600, -300), Scale=60.0, Detail=4.0)
    vor = node(nt, "ShaderNodeTexVoronoi", (-600, -550), Scale=25.0)
    bp = node(nt, "ShaderNodeBump", (-300, -300), Strength=0.6, Distance=0.002)
    link(nt, mnode(nt, "ADD", nz.outputs["Fac"], vor.outputs["Distance"]), bp.inputs["Height"])
    link(nt, bp.outputs["Normal"], b.inputs["Normal"])
    cells, b = principled("cells", (0.05, 0.09, 0.25), metal=0.2, rough=0.3)
    br = node(cells.node_tree, "ShaderNodeTexBrick", (-500, 0), Scale=14.0, Color1=(0.05, 0.09, 0.25, 1),
              Color2=(0.06, 0.1, 0.28, 1), Mortar=(0.55, 0.56, 0.6, 1))
    br.inputs["Mortar Size"].default_value = 0.015
    br.offset = 0.0
    link(cells.node_tree, br.outputs["Color"], b.inputs["Base Color"])
    white, _ = principled("white", (0.8, 0.8, 0.78), rough=0.45)
    grey, _ = principled("grey", (0.35, 0.35, 0.37), metal=0.8, rough=0.35)
    craft = link_obj("craft", None)

    def part(op, mat, loc, scale, rot=(0, 0, 0)):
        op()
        o = bpy.context.object
        o.location, o.scale, o.rotation_euler = loc, scale, rot
        o.data.materials.append(mat)
        o.parent = craft
        bpy.ops.object.shade_smooth()
        return o

    part(lambda: bpy.ops.mesh.primitive_cube_add(size=1), gold, (0, 0, 0), (0.05, 0.045, 0.045))
    bpy.context.object.modifiers.new("bevel", "BEVEL").width = 0.08
    for sgn in (-1, 1):
        part(lambda: bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1), grey, (sgn * 0.045, 0, 0), (0.002, 0.002, 0.03), (0, math.pi / 2, 0))
        part(lambda: bpy.ops.mesh.primitive_cube_add(size=1), cells, (sgn * 0.135, 0, 0), (0.15, 0.05, 0.002))
    part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24), white, (0, 0, 0.042), (0.034, 0.034, 0.01))
    part(lambda: bpy.ops.mesh.primitive_cone_add(radius1=1, depth=1), grey, (0, 0, 0.058), (0.003, 0.003, 0.02))
    part(lambda: bpy.ops.mesh.primitive_cone_add(radius1=1, depth=1), grey, (0, 0, -0.03), (0.01, 0.01, 0.015), (math.pi, 0, 0))
    camp, tgt = Vector((0.2, -4.3, 0.45)), Vector((0.0, 0.0, 0.1))
    fwd = (tgt - camp).normalized()
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    near = camp + fwd * 0.95
    key(craft, "location", 1, near - side * 0.42 + Vector((0, 0, -0.06)))
    key(craft, "location", LEN, near + side * 0.42 + Vector((0, 0, 0.02)))
    key(craft, "rotation_euler", 1, Euler((0.5, 0.25, 0.3)))
    key(craft, "rotation_euler", LEN, Euler((0.62, 0.35, 0.55)))
    interp(craft)
    cam = camera(35, craft)
    key_cam(cam, 1, camp, tgt)
    key_cam(cam, LEN, camp + Vector((0.05, 0.1, 0.0)), tgt)

# ---------------------------------------------------------------- render
scene.render.engine = "CYCLES"
if not args.cpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == "METAL"
    scene.cycles.device = "GPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except TypeError:
    pass
scene.cycles.max_bounces = 4
scene.cycles.volume_bounces = 1
scene.cycles.volume_step_rate = 1.5
scene.render.use_persistent_data = True
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5
scene.render.resolution_x = args.width
scene.render.resolution_y = args.width * 16 // 9
try:
    if S == "B":  # AgX bleaches the dull-red glow toward tan; Standard keeps it saturated
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "Medium High Contrast"
    else:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
print(f"[phaethon] scene {S} built in {time.time() - t0:.1f}s", flush=True)
if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=args.save)

if args.only:
    for f in args.only:
        t1 = time.time()
        scene.frame_set(f)
        scene.render.filepath = f"{args.out}/{f:04d}.png"
        bpy.ops.render.render(write_still=True)
        print(f"[phaethon] scene {S} frame {f}: {time.time() - t1:.1f}s", flush=True)
else:
    t1 = time.time()
    scene.render.filepath = f"{args.out}/"
    bpy.ops.render.render(animation=True)
    print(f"[phaethon] scene {S}: {(time.time() - t1) / LEN:.1f}s per frame", flush=True)
