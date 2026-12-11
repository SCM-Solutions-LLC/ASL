"""(3200) Phaethon in 3D: Cycles clips for the Geminids short (src/shorts/geminids), replacing the low-poly rock.

Not part of `npm run setup`: run it with an installed Blender 5.3 (Metal GPU).
  blender -b --factory-startup --python tools/blender/phaethon.py -- --scene A --out /tmp/p/A
  blender -b --factory-startup --python tools/blender/phaethon.py -- --scene A --out /tmp/p/A --only 143
Film grain is added in ffmpeg, so stills and clips match:
  ffmpeg -framerate 30 -i /tmp/p/A/%04d.png -vf noise=alls=5:allf=t -c:v libx264 -crf 20 -pix_fmt yuv420p -an public/3d/geminids-A.mp4
  ffmpeg -i /tmp/p/A/0143.png -vf noise=alls=5 -q:v 2 review/geminids-blender-stills/A.jpg

Scenes (1080x1920, 30 fps, 285 frames = 9.5 s). The subject sits around 45-50% of the frame height and
stays out of the top 20% (headline box) and bottom 25% (platform captions). Slow, steady camera moves.
- A  hero: Phaethon turning slowly, hard sunlight from the left, cool rim on the night side, slow push-in.
- B  heat: very close to the Sun: dark rock, the sunlit face glowing like hot iron (~700 C: deep red at
     the terminator to orange-red under the Sun, strongest in crater floors), intense warm-white
     sunlight and a soft glare from the off-frame Sun. Night side black.
- C  cracks: low over the hot, dull-glowing surface (as in B); dark, sharp fissures open and lengthen,
     small puffs of dust and grains jump off along them and drift away from the Sun, backlit.
- D1 tail-dust: a thin, straight, faint pale grey wisp, ~3.5 rock diameters long, straight away from the Sun.
- D2 tail-sodium: the same shape as a soft yellow-orange sodium glow, a little brighter, with a faint
     glow hugging the sunward limb. Both D scenes give the rock a weak heat tint (near the Sun).
- E  breakup: a larger, different parent body (browner) is intact for 1.5 s, then comes apart into
     angular fractured blocks (dark weathered outside, lighter fresh inside faces), gravel and a thin
     side-lit dust cloud, drifting apart slowly. The blue-grey, rounder piece is the Phaethon-like one.
     No fire, no flash.
- F  flyby: a generic spacecraft (gold-foil bus, two solar wings, dish, no markings) crosses the
     foreground steadily, rim-lit, with Phaethon large behind it, lit as in A.

What is measured and what is not: Phaethon is ~5 km across, roughly spheroidal with an equatorial ridge
(Arecibo radar), dark and bluish (B-type), and reaches ~700 C near the Sun. Craters, boulders, cracks,
tail size and brightness, the breakup and the spacecraft are illustrative. Sizes are not to scale.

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
HOT = S in ("B", "C", "D1", "D2")  # glowing scenes use the Standard view (AgX bleaches dull red toward tan)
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


def mnode(nt, op, a=None, b=None):
    """Math node; a and b are numbers or sockets. Returns the output socket."""
    n = node(nt, "ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            link(nt, v, n.inputs[i])
    return n.outputs[0]


def vdot(nt, sock, vec):
    d = node(nt, "ShaderNodeVectorMath")
    d.operation = "DOT_PRODUCT"
    d.inputs[1].default_value = tuple(vec)
    link(nt, sock, d.inputs[0])
    return d.outputs["Value"]


def maprange(nt, sock, a, b, c=0.0, d=1.0, smooth=False):
    m = node(nt, "ShaderNodeMapRange")
    if smooth:
        m.interpolation_type = "SMOOTHSTEP"
    for k, v in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
        if isinstance(v, (int, float)):
            m.inputs[k].default_value = v
        else:
            link(nt, v, m.inputs[k])
    link(nt, sock, m.inputs["Value"])
    return m.outputs["Result"]


def frame_driver(sock, expr):
    sock.driver_add("default_value").driver.expression = expr


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


# ---------------------------------------------------------------- shapes


def rand_dirs(rng, n):
    v = rng.normal(size=(n, 3))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def power_sizes(rng, n, smin, smax):
    """Sizes with N(>s) ~ s^-2: many small, few large."""
    return smin / np.sqrt(1 - rng.random(n) * (1 - (smin / smax) ** 2))


def crater_profile(x, a, depth_k, rim_k, peak):
    """Height change at x = distance / crater radius: bowl with a flattened floor, raised rim, and a
    central peak on the larger ones."""
    depth, rim = depth_k * a, rim_k * a
    bowl = np.where(x < 1, depth * (x * x - 1) * (1 - 0.35 * np.exp(-((x / 0.35) ** 2))), 0.0)
    h = bowl + rim * np.exp(-(((x - 1) / 0.22) ** 2))
    if peak:
        h += 0.35 * depth * np.exp(-((x / 0.18) ** 2))
    return h


class RockShape:
    """Radius as a function of direction: a spheroid with an optional equatorial ridge, low-frequency
    lumps, and craters of many sizes, depths and states (fresh, degraded, overlapping)."""

    def __init__(self, seed, ncraters=5000, amin=0.005, amax=0.3, ridge=0.04, lumps=0.025, squash=0.93):
        rng = np.random.default_rng(seed)
        self.ridge, self.squash = ridge, squash
        self.lump_v = rand_dirs(rng, 14)
        self.lump_f = rng.uniform(1.2, 4.5, 14)
        self.lump_a = lumps * rng.uniform(0.3, 1.0, 14) / self.lump_f ** 0.6
        self.lump_p = rng.uniform(0, 2 * math.pi, 14)
        self.cr_c = rand_dirs(rng, ncraters)
        self.cr_a = power_sizes(rng, ncraters, amin, amax)
        fresh = rng.uniform(0.2, 1.0, ncraters) ** 0.7  # old craters: shallow, soft rims
        self.cr_d = rng.uniform(0.1, 0.24, ncraters) * fresh
        self.cr_r = rng.uniform(0.015, 0.07, ncraters) * fresh

    def radius(self, P):
        z = P[:, 2]
        r = 1.0 + self.ridge * np.exp(-((z / 0.15) ** 2)) - 0.04 * z * z
        r += (self.lump_a * np.cos(P @ self.lump_v.T * self.lump_f + self.lump_p)).sum(1)
        # biggest first, so small fresh craters cut into the rims of older big ones
        for i in np.argsort(-self.cr_a):
            a = self.cr_a[i]
            cosd = P @ self.cr_c[i]
            idx = np.nonzero(cosd > math.cos(1.7 * a))[0]
            if idx.size:
                x = np.arccos(np.clip(cosd[idx], -1, 1)) / a
                r[idx] += crater_profile(x, a, self.cr_d[i], self.cr_r[i], a > 0.09)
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


def noise3(rng, n=20, fmin=3.0, fmax=60.0):
    """Cheap multi-scale noise field: a sum of random plane waves, amplitude ~1/f."""
    v = rand_dirs(rng, n)
    f = np.exp(rng.uniform(math.log(fmin), math.log(fmax), n))
    ph = rng.uniform(0, 2 * math.pi, n)
    return lambda P: (np.cos(P @ v.T * f + ph) / f).sum(1) * fmin


def pebble_mesh(name, seed, subdiv=3, rough=0.25, mat=None, angular=0.0):
    """Small irregular stone; angular > 0 flattens it into facets (broken gravel)."""
    me = icosphere_mesh(name, subdiv)
    rng = np.random.default_rng(seed)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    P = co.reshape(-1, 3)
    v = rand_dirs(rng, 6)
    f = rng.uniform(1.0, 3.0, 6)
    r = 1 + rough * (np.cos(P @ v.T * f + rng.uniform(0, 6, 6)) / f).sum(1)
    if angular:
        planes = rand_dirs(rng, 9)
        cut = np.min(np.where(P @ planes.T > 0, 0.75 / np.maximum(P @ planes.T, 1e-3), 9), axis=1)
        r = np.minimum(r, cut)
    P *= r[:, None] * rng.uniform(0.6, 1.0, 3)
    me.vertices.foreach_set("co", P.ravel())
    me.update()
    if not angular:
        me.shade_smooth()
    if mat:
        me.materials.append(mat)
    return me


def scatter_boulders(body, shape, mat, n, seed, smin=0.005, smax=0.032):
    """Boulders a third sunk into a RockShape body, parented to it."""
    rng = np.random.default_rng(seed)
    meshes = [pebble_mesh(f"boulder{i}", seed + i, mat=mat, rough=0.35) for i in range(8)]
    D = rand_dirs(rng, n)
    R = shape.radius(D)
    sizes = power_sizes(rng, n, smin, smax)
    for i in range(n):
        o = link_obj("boulder", meshes[i % 8])
        o.location = Vector(D[i] * R[i] * np.array([1, 1, shape.squash])) * (1 - 0.3 * sizes[i])
        o.scale = (sizes[i], sizes[i], sizes[i] * 0.75)
        o.rotation_euler = (Vector(D[i])).to_track_quat("Z", "Y").to_euler()
        o.rotation_euler.rotate_axis("Z", rng.uniform(0, 6.3))
        o.parent = body


# ---------------------------------------------------------------- materials


def heat_emission(nt, bsdf, lit, heat, cavity=True):
    """Hot-iron glow on lit faces (~700 C): deep red where barely lit, orange-red where the Sun is
    overhead, stronger in concave crater floors (pointiness < 0.5)."""
    ramp = node(nt, "ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.22, 0.008, 0.0, 1)
    els[1].position, els[1].color = 1.0, (1.0, 0.2, 0.025, 1)
    mid = els.new(0.5)
    mid.color = (0.65, 0.05, 0.004, 1)
    link(nt, lit, ramp.inputs["Fac"])
    link(nt, ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    s = mnode(nt, "MULTIPLY", mnode(nt, "POWER", lit, 1.3), heat)
    if cavity:
        geo = node(nt, "ShaderNodeNewGeometry")
        s = mnode(nt, "MULTIPLY", s, maprange(nt, geo.outputs["Pointiness"], 0.47, 0.53, 1.8, 0.55))
    return s


def rock_material(name, tint=(0.044, 0.055, 0.078), heat_dir=None, heat=0.0):
    """Dark blue-grey regolith: albedo patches, pebbly and fine-grain bump. heat_dir: unit vector
    toward the Sun; faces turned to it glow (see heat_emission)."""
    m, nt = new_mat(name)
    out = node(nt, "ShaderNodeOutputMaterial")
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.93)
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    link(nt, bsdf.outputs[0], out.inputs["Surface"])
    tc = node(nt, "ShaderNodeTexCoord")
    alb = node(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=10.0, Roughness=0.62)
    fine = node(nt, "ShaderNodeTexNoise", Scale=40.0, Detail=6.0, Roughness=0.6)
    for t in (alb, fine):
        link(nt, tc.outputs["Object"], t.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB")
    e0, e1 = ramp.color_ramp.elements
    e0.position, e0.color = 0.3, (tint[0] * 0.55, tint[1] * 0.55, tint[2] * 0.58, 1)
    e1.position, e1.color = 0.72, (tint[0] * 1.5, tint[1] * 1.45, tint[2] * 1.38, 1)
    link(nt, mnode(nt, "ADD", mnode(nt, "MULTIPLY", alb.outputs["Fac"], 0.75), mnode(nt, "MULTIPLY", fine.outputs["Fac"], 0.25)), ramp.inputs["Fac"])
    link(nt, ramp.outputs["Color"], bsdf.inputs["Base Color"])
    grain = node(nt, "ShaderNodeTexNoise", Scale=260.0, Detail=12.0, Roughness=0.75)
    pebb = node(nt, "ShaderNodeTexVoronoi", Scale=85.0)
    pebb.feature = "SMOOTH_F1"
    for t in (grain, pebb):
        link(nt, tc.outputs["Object"], t.inputs["Vector"])
    h = mnode(nt, "ADD", mnode(nt, "ADD", grain.outputs["Fac"], mnode(nt, "MULTIPLY", pebb.outputs["Distance"], 0.9)),
              mnode(nt, "MULTIPLY", fine.outputs["Fac"], 1.2))
    bump = node(nt, "ShaderNodeBump", Strength=1.0, Distance=0.004)
    link(nt, h, bump.inputs["Height"])
    link(nt, bump.outputs["Normal"], bsdf.inputs["Normal"])
    if heat_dir is not None:
        geo = node(nt, "ShaderNodeNewGeometry")
        lit = mnode(nt, "MAXIMUM", vdot(nt, geo.outputs["Normal"], heat_dir), 0.0)
        var = mnode(nt, "ADD", mnode(nt, "MULTIPLY", alb.outputs["Fac"], 0.8), 0.6)
        link(nt, mnode(nt, "MULTIPLY", heat_emission(nt, bsdf, lit, heat), var), bsdf.inputs["Emission Strength"])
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
    m, nt = new_mat(name)
    out = node(nt, "ShaderNodeOutputMaterial")
    v = node(nt, "ShaderNodeVolumePrincipled")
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


def world(sun_glow=None):
    """Star field: a few hundred sharp points of mixed brightness and slight warm/cool tint, a faint
    Milky Way band with dark lanes. sun_glow=(direction toward Sun, strength): warm sky glow."""
    w = bpy.data.worlds.new("space")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputWorld")
    tc = node(nt, "ShaderNodeTexCoord")
    dirn = tc.outputs["Generated"]
    pole = Vector((0.62, 0.12, 0.78)).normalized()
    band = mnode(nt, "EXPONENT", mnode(nt, "MULTIPLY", mnode(nt, "POWER", mnode(nt, "ABSOLUTE", vdot(nt, dirn, pole)), 2.0), -1 / 0.045))
    shades = []
    for scale, keep, gain in ((70.0, 0.86, 160.0), (170.0, 0.9, 50.0)):  # sparse bright stars, denser faint ones
        vor = node(nt, "ShaderNodeTexVoronoi", Scale=scale, Randomness=1.0)
        link(nt, dirn, vor.inputs["Vector"])
        sep = node(nt, "ShaderNodeSeparateColor")
        link(nt, vor.outputs["Color"], sep.inputs[0])
        core = maprange(nt, vor.outputs["Distance"], 0.0, 0.03, 1.0, 0.0)
        pt = mnode(nt, "POWER", core, 4.0)
        # a cell holds a star if its random value is above `keep` (more of them inside the band)
        thresh = mnode(nt, "SUBTRACT", keep, mnode(nt, "MULTIPLY", band, 0.08))
        on = mnode(nt, "GREATER_THAN", sep.outputs[0], thresh)
        mag = mnode(nt, "POWER", sep.outputs[1], 2.5)  # brightness spread: most faint, a few bright
        s = mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", pt, on), mnode(nt, "ADD", mag, 0.08)), gain)
        tint = node(nt, "ShaderNodeMix")
        tint.data_type = "RGBA"
        tint.inputs["A"].default_value = (1.0, 0.84, 0.68, 1)
        tint.inputs["B"].default_value = (0.75, 0.85, 1.0, 1)
        link(nt, sep.outputs[2], tint.inputs["Factor"])
        bg = node(nt, "ShaderNodeBackground")
        link(nt, tint.outputs["Result"], bg.inputs["Color"])
        link(nt, s, bg.inputs["Strength"])
        shades.append(bg.outputs[0])
    # Milky Way: soft band, mottled, with dark lanes
    mw = node(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=8.0, Roughness=0.65)
    lane = node(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=4.0)
    for t in (mw, lane):
        link(nt, dirn, t.inputs["Vector"])
    lanes = maprange(nt, lane.outputs["Fac"], 0.45, 0.6, 0.25, 1.0)
    mws = mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", band, mnode(nt, "POWER", mw.outputs["Fac"], 3.0)), lanes), 0.018)
    mbg = node(nt, "ShaderNodeBackground")
    mbg.inputs["Color"].default_value = (0.78, 0.82, 0.95, 1)
    link(nt, mws, mbg.inputs["Strength"])
    shades.append(mbg.outputs[0])
    if sun_glow:
        d, k = sun_glow
        g = mnode(nt, "POWER", mnode(nt, "MAXIMUM", vdot(nt, dirn, d), 0.0), 5.0)
        gb = node(nt, "ShaderNodeBackground")
        gb.inputs["Color"].default_value = (1.0, 0.62, 0.32, 1)
        link(nt, mnode(nt, "MULTIPLY", g, k), gb.inputs["Strength"])
        shades.append(gb.outputs[0])
    last = shades[0]
    for sh in shades[1:]:
        add = node(nt, "ShaderNodeAddShader")
        link(nt, last, add.inputs[0])
        link(nt, sh, add.inputs[1])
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


def cool_lights(rim=1.1, fill=0.04):
    """Cool rim from behind-right (outlines the night side against the stars) and a very weak fill."""
    sun("rim", Vector((0.75, 0.95, 0.3)).normalized(), rim, color=(0.7, 0.82, 1.0), angle_deg=3.0)
    sun("fill", Vector((0.6, -0.8, -0.1)).normalized(), fill, color=(0.6, 0.72, 1.0), angle_deg=20.0)


def camera(lens, focus, fstop=8.0):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start = 0.001
    cd.clip_end = 10000.0
    cd.shift_y = -0.025  # aim point sits at ~47% of the height (top 20% headline, bottom 25% captions)
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    if isinstance(focus, bpy.types.Object):
        cd.dof.focus_object = focus
    else:
        cd.dof.focus_distance = focus
    cam = link_obj("cam", cd)
    scene.camera = cam
    return cam


def glare(cam, x, y, strength, color=(1.0, 0.75, 0.5), radius=0.03):
    """Soft glare from an off-frame Sun: an emissive gradient on a card just in front of the lens,
    seen only by the camera (DOF blurs it further). x, y: centre on the card, in card units
    (the frame at this distance is about 0.04 wide, 0.072 tall at 50 mm)."""
    me = bpy.data.meshes.new("glare")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.12)
    bm.to_mesh(me)
    bm.free()
    o = link_obj("glare", me)
    o.parent = cam
    o.location = (0, 0, -0.1)
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(o, a, False)
    m, nt = new_mat("glare")
    out = node(nt, "ShaderNodeOutputMaterial")
    tc = node(nt, "ShaderNodeTexCoord")
    dist = node(nt, "ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (x, y, 0)
    link(nt, tc.outputs["Object"], dist.inputs[0])
    fall = mnode(nt, "EXPONENT", mnode(nt, "DIVIDE", dist.outputs["Value"], -radius))
    em = node(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    link(nt, mnode(nt, "MULTIPLY", fall, strength), em.inputs["Strength"])
    tr = node(nt, "ShaderNodeBsdfTransparent")
    add = node(nt, "ShaderNodeAddShader")
    link(nt, tr.outputs[0], add.inputs[0])
    link(nt, em.outputs[0], add.inputs[1])
    link(nt, add.outputs[0], out.inputs["Surface"])
    me.materials.append(m)


def key(o, prop, f, value):
    setattr(o, prop, value)
    o.keyframe_insert(prop, frame=f)


def key_cam(cam, f, frm, to):
    key(cam, "location", f, Vector(frm))
    key(cam, "rotation_euler", f, (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler())


def interp(o, mode="LINEAR", scale_mode=None):
    """Set keyframe interpolation (Blender's default Bezier eases in and out; kept for cameras)."""
    ad = o.animation_data
    for fc in getattr(ad.action, "fcurves", []) if ad and ad.action else []:
        for k in fc.keyframe_points:
            k.interpolation = scale_mode if (scale_mode and fc.data_path == "scale") else mode


# ---------------------------------------------------------------- Phaethon

SUN_L = Vector((-1.0, 0.1, 0.3)).normalized()  # toward the Sun: from the left, a little behind and above


def phaethon(mat, subdiv=9, boulders=700):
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
    cool_lights()
    spin(phaethon(rock_material("regolith")), 30)
    cam = camera(50, 5.4)
    key_cam(cam, 1, (0.4, -7.2, 0.9), (0, 0, 0.0))
    key_cam(cam, LEN, (0.3, -6.0, 0.7), (0, 0, 0.0))

elif S == "B":
    toward = Vector((-1.0, -0.2, 0.15)).normalized()
    world(sun_glow=(toward, 0.12))
    sun("sun", toward, 3.5, color=(1.0, 0.95, 0.86), angle_deg=4.0)  # big, close Sun: softer shadow edge
    cool_lights(rim=0.5)
    spin(phaethon(rock_material("hot_regolith", heat_dir=tuple(toward), heat=2.2)), 20)
    cam = camera(50, 5.0)
    key_cam(cam, 1, (0.9, -6.6, 0.6), (0, 0, 0.0))
    key_cam(cam, LEN, (0.7, -6.0, 0.55), (0, 0, 0.0))
    glare(cam, -0.03, 0.012, 0.22, radius=0.018)

elif S == "C":
    # A patch of surface, 1 unit ~ 25 m, gently curved so the horizon falls away. The Sun is low and
    # ahead-left, off frame: the dust is backlit. The whole sunlit ground glows dull red as in B.
    toward = Vector((-1.0, 0.75, 0.16)).normalized()
    away = Vector((-toward.x, -toward.y, 0)).normalized()
    world(sun_glow=(toward, 0.08))
    sun("sun", toward, 3.0, color=(1.0, 0.95, 0.86), angle_deg=4.0)
    cool_lights(rim=0.2)
    rng = np.random.default_rng(42)
    ncr = 700
    cr_a = power_sizes(rng, ncr, 0.03, 1.2)
    cr_x, cr_y = rng.uniform(-5, 5, ncr), rng.uniform(-4, 6, ncr)
    cr_d, cr_r = rng.uniform(0.08, 0.22, ncr), rng.uniform(0.02, 0.07, ncr)
    waves = [(rng.uniform(0.6, 3.0), rng.uniform(0, math.pi), rng.uniform(0, 6)) for _ in range(10)]

    def ground_h(x, y):
        z = -(x * x + (y + 3.5) ** 2) / 80.0
        for f, th, ph in waves:
            z = z + 0.03 / f * np.cos(f * (x * math.cos(th) + y * math.sin(th)) + ph)
        for k in range(ncr):
            d = np.hypot(x - cr_x[k], y - cr_y[k]) / cr_a[k]
            m = d < 1.7
            if np.any(m):
                z[m] += crater_profile(d[m], cr_a[k], cr_d[k], cr_r[k], False)
        return z

    me = bpy.data.meshes.new("ground")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=820, y_segments=820, size=5.0)
    bm.to_mesh(me)
    bm.free()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    V = co.reshape(-1, 3)
    V[:, 1] += 1.0
    V[:, 2] = ground_h(V[:, 0], V[:, 1])
    me.vertices.foreach_set("co", V.ravel())
    me.update()
    me.shade_smooth()
    link_obj("ground", me)

    # Crack map (numpy, baked into a float image): R = distance to the nearest crack line (two
    # levels of warped Voronoi cells), G = when that spot cracks (0..1, spreading outward from a
    # start point with some noise; 1 = never). The shader opens a crack where progress > G.
    N, W = 2048, 2.4
    X0, Y0 = -1.15, -3.3
    CX, CY = 0.05, -2.15
    gx = X0 + (np.arange(N) + 0.5) / N * W
    gy = Y0 + (np.arange(N) + 0.5) / N * W
    rng2 = np.random.default_rng(5)

    def jittered(cell):
        n = int(W / cell) + 3
        g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) - 1 + rng2.uniform(0.1, 0.9, (n * n, 2))) * cell
        return (g + [X0, Y0]).astype(np.float32)

    seeds1, seeds2 = jittered(0.32), jittered(0.11)
    wv = [(rng2.normal(size=2), rng2.uniform(0, 6), a, f) for a, f in ((0.012, 18), (0.006, 45), (0.003, 110), (0.0015, 260))]
    R = np.empty((N, N), np.float32)
    for r0 in range(0, N, 32):
        yy, xx = np.meshgrid(gy[r0:r0 + 32], gx, indexing="ij")
        pts = np.stack([xx.ravel(), yy.ravel()], 1).astype(np.float32)
        warp = np.zeros_like(pts)
        for v, ph, a, f in wv:
            warp[:, 0] += a * np.sin(f * (pts @ v) + ph)
            warp[:, 1] += a * np.cos(f * (pts @ v[::-1]) + ph * 1.7)
        q = pts + warp
        e = []
        for sd in (seeds1, seeds2):
            d = np.sqrt(((q[:, None, :] - sd[None, :, :]) ** 2).sum(-1))
            two = np.partition(d, 1, axis=1)[:, :2]
            e.append((two[:, 1] - two[:, 0]) * 0.5)
        R[r0:r0 + 32] = np.minimum(e[0], e[1] * 2.2).reshape(-1, N)  # fine cracks read thinner
    yy, xx = np.meshgrid(gy, gx, indexing="ij")
    rad = np.hypot(xx - CX, (yy - CY) * 1.3)
    G = np.clip(rad / 0.95 + 0.12 * np.sin(9 * xx + 2) * np.cos(7 * yy), 0, 1).astype(np.float32)
    G[rad > 0.95] = 1.0
    img = bpy.data.images.new("cracks", N, N, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    px = np.zeros((N, N, 4), np.float32)
    px[..., 0] = np.minimum(R / 0.05, 1.0)
    px[..., 1] = G
    px[..., 3] = 1
    img.pixels.foreach_set(px.ravel())
    img.pack()

    mat = rock_material("hot_ground", heat_dir=(0, 0, 1), heat=0.16)
    nt = mat.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    tc = next(nd for nd in nt.nodes if nd.type == "TEX_COORD")
    uv = node(nt, "ShaderNodeMapping")
    uv.vector_type = "POINT"
    uv.inputs["Location"].default_value = (-X0 / W, -Y0 / W, 0)
    uv.inputs["Scale"].default_value = (1 / W, 1 / W, 1)
    link(nt, tc.outputs["Object"], uv.inputs["Vector"])
    tex = node(nt, "ShaderNodeTexImage")
    tex.image = img
    tex.extension = "EXTEND"
    tex.interpolation = "Cubic"
    link(nt, uv.outputs[0], tex.inputs["Vector"])
    sep = node(nt, "ShaderNodeSeparateColor")
    link(nt, tex.outputs["Color"], sep.inputs[0])
    prog = node(nt, "ShaderNodeValue")
    frame_driver(prog.outputs[0], f"min(max((frame - 12) / {LEN - 60}, 0), 1) * 1.15")
    opened = maprange(nt, mnode(nt, "SUBTRACT", prog.outputs[0], sep.outputs[1]), 0.0, 0.25, 0.0, 1.0, smooth=True)
    width = mnode(nt, "MULTIPLY", opened, 0.0045 / 0.05)  # crack half-width, in R units
    crack = maprange(nt, sep.outputs[0], mnode(nt, "MULTIPLY", width, 0.35), width, 1.0, 0.0, smooth=True)
    crack = mnode(nt, "MULTIPLY", crack, mnode(nt, "GREATER_THAN", opened, 0.01))
    # dark fissure: black base colour, no glow, cut into the bump
    dark = node(nt, "ShaderNodeMix")
    dark.data_type = "RGBA"
    link(nt, crack, dark.inputs["Factor"])
    link(nt, bsdf.inputs["Base Color"].links[0].from_socket, dark.inputs["A"])
    dark.inputs["B"].default_value = (0.0, 0.0, 0.0, 1)
    link(nt, dark.outputs["Result"], bsdf.inputs["Base Color"])
    em = bsdf.inputs["Emission Strength"].links[0].from_socket
    link(nt, mnode(nt, "MULTIPLY", em, mnode(nt, "SUBTRACT", 1.0, crack)), bsdf.inputs["Emission Strength"])
    bump = next(nd for nd in nt.nodes if nd.type == "BUMP")
    hgt = bump.inputs["Height"].links[0].from_socket
    link(nt, mnode(nt, "SUBTRACT", hgt, mnode(nt, "MULTIPLY", crack, 4.0)), bump.inputs["Height"])
    me.materials.append(mat)

    # a few stones, sitting in the ground (not hovering)
    stones = [pebble_mesh(f"stone{i}", 100 + i, mat=mat, rough=0.35) for i in range(8)]
    sz = power_sizes(rng, 220, 0.01, 0.09)
    sx, sy = rng.uniform(-3, 3, 220), rng.uniform(-3.2, 4, 220)
    sh = ground_h(sx, sy)
    for i in range(220):
        o = link_obj("stone", stones[i % 8])
        o.location = (sx[i], sy[i], sh[i] - 0.25 * sz[i])
        o.scale = (sz[i], sz[i], sz[i] * 0.6)
        o.rotation_euler = (0, 0, rng.uniform(0, 6.3))

    # grains and dust puffs jumping off along the cracks as they open, drifting away from the Sun
    edge = np.argwhere((R < 0.002) & (G < 0.85))
    pick = edge[rng.choice(len(edge), 170, replace=False)]
    grain_meshes = [pebble_mesh(f"grain{i}", 300 + i, subdiv=2, mat=mat, rough=0.4) for i in range(6)]
    pm, pnt = new_mat("puff")
    pout = node(pnt, "ShaderNodeOutputMaterial")
    pv = node(pnt, "ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.85, 0.8, 0.75, 1)
    pv.inputs["Anisotropy"].default_value = 0.75  # strong forward scattering: bright when backlit
    ptc = node(pnt, "ShaderNodeTexCoord")
    pl = node(pnt, "ShaderNodeVectorMath")
    pl.operation = "LENGTH"
    link(pnt, ptc.outputs["Object"], pl.inputs[0])
    pnz = node(pnt, "ShaderNodeTexNoise", Scale=3.0, Detail=4.0)
    link(pnt, ptc.outputs["Object"], pnz.inputs["Vector"])
    fade = node(pnt, "ShaderNodeAttribute")
    fade.attribute_type = "OBJECT"
    fade.attribute_name = "fade"
    ball = mnode(pnt, "POWER", mnode(pnt, "MAXIMUM", mnode(pnt, "SUBTRACT", 1.0, pl.outputs["Value"]), 0.0), 1.5)
    link(pnt, mnode(pnt, "MULTIPLY", mnode(pnt, "MULTIPLY", mnode(pnt, "MULTIPLY", ball, pnz.outputs["Fac"]), fade.outputs["Fac"]), 60.0), pv.inputs["Density"])
    link(pnt, pv.outputs[0], pout.inputs["Volume"])
    puff_mesh = icosphere_mesh("puff", 3)
    puff_mesh.materials.append(pm)
    prog_at = lambda g: 12 + g / 1.15 * (LEN - 60)  # frame at which progress reaches g
    for i, (iy, ix) in enumerate(pick):
        x, y = gx[ix], gy[iy]
        z = float(ground_h(np.array([x]), np.array([y]))[0])
        start = int(prog_at(G[iy, ix]) + rng.uniform(4, 30))
        if start > LEN - 10:
            continue
        vel = away * rng.uniform(0.03, 0.09) + Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), rng.uniform(0.04, 0.12)))
        span = (LEN - start) / FPS
        if i % 5 == 0:  # dust puff
            o = link_obj("puff", puff_mesh)
            o.visible_shadow = False
            o["fade"] = 0.0
            o.keyframe_insert('["fade"]', frame=start)
            o["fade"] = 1.0
            o.keyframe_insert('["fade"]', frame=start + 8)
            o["fade"] = 0.0
            o.keyframe_insert('["fade"]', frame=min(start + 110, LEN))
            key(o, "scale", start, Vector((0.01, 0.01, 0.008)))
            key(o, "scale", min(start + 110, LEN), Vector((0.11, 0.11, 0.07)))
            key(o, "location", start, Vector((x, y, z + 0.005)))
            key(o, "location", LEN, Vector((x, y, z + 0.03)) + vel * span * 0.6)
        else:  # grain
            o = link_obj("grain", grain_meshes[i % 6])
            s = rng.uniform(0.0025, 0.009)
            o.scale = (s, s, s)
            key(o, "location", 1, Vector((x, y, z - 0.004)))
            key(o, "location", start, Vector((x, y, z - 0.004)))
            key(o, "location", LEN, Vector((x, y, z)) + vel * span)
            key(o, "rotation_euler", start, Euler(rng.uniform(0, 6.3, 3)))
            key(o, "rotation_euler", LEN, Euler(rng.uniform(0, 6.3, 3)))
        interp(o)
    cam = camera(35, 1.15)
    key_cam(cam, 1, (-0.05, -3.4, 0.24), (0.05, -2.1, -0.08))
    key_cam(cam, LEN, (0.05, -3.2, 0.22), (0.08, -1.95, -0.08))
    glare(cam, -0.045, 0.03, 0.15, radius=0.02)

elif S in ("D1", "D2"):
    # Tail axis: to the right, away from the camera, slightly down. The Sun is the other way.
    axis = Vector((0.72, 0.42, -0.38)).normalized()
    toward = -axis
    world(sun_glow=(toward, 0.15))
    sun("sun", toward, 6.0, color=(1.0, 0.95, 0.86))
    cool_lights()
    ph = phaethon(rock_material("warm_regolith", heat_dir=tuple(toward), heat=0.12), subdiv=8, boulders=300)
    spin(ph, 15)
    L = 7.0  # ~3.5 rock diameters
    me = bpy.data.meshes.new("tail")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1.4, radius2=2.4, depth=L)
    bm.to_mesh(me)
    bm.free()
    tail = link_obj("tail", me)
    tail.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    tail.location = axis * (L / 2)
    tail.visible_shadow = False

    def tail_field(nt, wisp):
        tc = node(nt, "ShaderNodeTexCoord")
        sep = node(nt, "ShaderNodeSeparateXYZ")
        link(nt, tc.outputs["Object"], sep.inputs[0])
        t = mnode(nt, "MAXIMUM", mnode(nt, "MINIMUM", mnode(nt, "ADD", mnode(nt, "DIVIDE", sep.outputs["Z"], L), 0.5), 1.0), 0.0)
        r2 = mnode(nt, "ADD", mnode(nt, "MULTIPLY", sep.outputs["X"], sep.outputs["X"]), mnode(nt, "MULTIPLY", sep.outputs["Y"], sep.outputs["Y"]))
        width = mnode(nt, "ADD", 0.42, mnode(nt, "MULTIPLY", t, 0.4))  # widens only slightly
        radial = mnode(nt, "EXPONENT", mnode(nt, "MULTIPLY", mnode(nt, "DIVIDE", r2, mnode(nt, "MULTIPLY", width, width)), -2.0))
        along = mnode(nt, "POWER", mnode(nt, "SUBTRACT", 1.0, t), 1.6)
        head = maprange(nt, t, 0.1, 0.22, 0.0, 1.0, smooth=True)  # starts just behind the rock
        nz = node(nt, "ShaderNodeTexNoise", Scale=1.2, Detail=3.0)
        link(nt, tc.outputs["Object"], nz.inputs["Vector"])
        w = mnode(nt, "ADD", 1.0 - wisp, mnode(nt, "MULTIPLY", nz.outputs["Fac"], wisp * 1.6))
        return mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", radial, along), head), w)

    if S == "D1":  # dust: scatters sunlight, pale grey-white, faint
        vm = volume_material("dust_tail", (0.86, 0.86, 0.88), 0.5, lambda nt: tail_field(nt, 0.4),
                             emission=0.03, emit_color=(0.85, 0.86, 0.9), aniso=0.5)
    else:  # sodium: glows by itself (589 nm), barely scatters
        vm = volume_material("sodium_tail", (1.0, 0.75, 0.25), 0.0005, lambda nt: tail_field(nt, 0.25),
                             emission=0.9, emit_color=(1.0, 0.66, 0.15), aniso=0.0)
        # faint sodium glow hugging the sunward limb
        halo = link_obj("halo", icosphere_mesh("halo", 4))
        halo.scale = (1.3, 1.3, 1.25)
        halo.visible_shadow = False

        def limb(nt):
            tc = node(nt, "ShaderNodeTexCoord")
            ln = node(nt, "ShaderNodeVectorMath")
            ln.operation = "LENGTH"
            link(nt, tc.outputs["Object"], ln.inputs[0])
            nrm = node(nt, "ShaderNodeVectorMath")
            nrm.operation = "NORMALIZE"
            link(nt, tc.outputs["Object"], nrm.inputs[0])
            side = mnode(nt, "POWER", mnode(nt, "MAXIMUM", vdot(nt, nrm.outputs["Vector"], toward), 0.0), 1.5)
            shell = maprange(nt, ln.outputs["Value"], 1.0, 0.72, 0.0, 1.0, smooth=True)
            return mnode(nt, "MULTIPLY", side, shell)

        halo.data.materials.append(volume_material("sodium_limb", (1, 0.75, 0.25), 0.0005, limb, emission=0.22,
                                                   emit_color=(1.0, 0.66, 0.15), aniso=0.0))
    me.materials.append(vm)
    target = axis * 2.6
    cam = camera(50, 19.0)
    key_cam(cam, 1, target + Vector((0.6, -19.0, 0.9)), target)
    key_cam(cam, LEN, target + Vector((0.45, -18.2, 0.8)), target)

elif S == "E":
    # Parent body: a browner, elongated rock cut into Voronoi cells; each cell is the convex hull of
    # sample points inside it, subdivided and roughened, so the pieces fit together into one body.
    world()
    sun("sun", SUN_L, 8.0)
    cool_lights()
    BREAK = 45
    outer = rock_material("weathered", tint=(0.066, 0.061, 0.056))
    inner = rock_material("fresh", tint=(0.125, 0.12, 0.115))
    ph_out, ph_in = rock_material("regolith"), rock_material("ph_fresh", tint=(0.09, 0.1, 0.12))
    rng = np.random.default_rng(9)
    AX = np.array([2.0, 1.3, 1.15])
    pts = rng.uniform(-1, 1, (260000, 3))
    pts = pts[(pts ** 2).sum(1) < 1]
    surf = rand_dirs(rng, 60000)
    lumpy = noise3(np.random.default_rng(3), n=24, fmin=1.5, fmax=14)
    surf *= (1 + 0.06 * lumpy(surf))[:, None]
    pts = np.vstack([pts, surf]) * AX
    nseed = 14
    seeds = rng.uniform(-0.75, 0.75, (nseed, 3)) * AX
    seeds[0] = (-1.3, 0.1, 0.05)  # the Phaethon-like piece, at the -x end
    weight = rng.uniform(0.0, 0.5, nseed)
    weight[0] = 0.9
    owner = np.argmin(((pts[:, None, :] - seeds[None]) ** 2).sum(-1) - weight[None], axis=1)
    rough = noise3(np.random.default_rng(4), n=24, fmin=6, fmax=90)
    frags = []
    for i in range(nseed):
        cp = pts[owner == i]
        if len(cp) < 50:
            continue
        cen = cp.mean(0)
        bm = bmesh.new()
        vs = [bm.verts.new(Vector(c - cen)) for c in cp]
        res = bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.delete(bm, geom=list(set(res["geom_interior"]) | set(res["geom_unused"])), context="VERTS")
        for f in bm.faces:
            c = (f.calc_center_median() + Vector(cen))
            f.material_index = 0 if ((np.array(c) / AX) ** 2).sum() > 0.8 else 1
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        me = bpy.data.meshes.new(f"frag{i}")
        bm.to_mesh(me)
        bm.free()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        P = co.reshape(-1, 3)
        nrm = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("normal", nrm)
        nrm = nrm.reshape(-1, 3)
        if i == 0:  # round it off: Phaethon is a rounded body
            rmean = np.linalg.norm(P, axis=1).mean()
            P = P * 0.35 + P / np.linalg.norm(P, axis=1, keepdims=True) * rmean * 0.65
        P += nrm * (rough(P + cen) * 0.018)[:, None]
        me.vertices.foreach_set("co", P.ravel())
        me.update()
        for mt in ((ph_out, ph_in) if i == 0 else (outer, inner)):
            me.materials.append(mt)
        if i == 0:
            me.shade_smooth()
        o = link_obj(f"frag{i}", me)
        frags.append((o, Vector(cen), i))
    centroid = Vector(np.mean([np.array(c) for _, c, _ in frags], 0))
    for o, cen, i in frags:
        out = (cen - centroid)
        drift = Vector((-0.25, -0.1, 0.05)) if i == 0 else out.normalized() * (0.18 + 0.12 * out.length) + Vector(rng.uniform(-0.05, 0.05, 3))
        key(o, "location", 1, cen)
        key(o, "location", BREAK, cen)
        key(o, "location", LEN, cen + drift * 6.0)
        key(o, "scale", 1, Vector((1.02, 1.02, 1.02)))  # closes the seams while it is one body
        key(o, "scale", BREAK, Vector((1.02, 1.02, 1.02)))
        key(o, "scale", BREAK + 1, Vector((1, 1, 1)))
        key(o, "rotation_euler", BREAK, Euler((0, 0, 0)))
        key(o, "rotation_euler", LEN, Euler(rng.uniform(-0.3, 0.3, 3)))
        interp(o, "LINEAR", "CONSTANT")
    # gravel and small blocks, released at the break from inside the body
    gravel = [pebble_mesh(f"gravel{i}", 500 + i, subdiv=2, rough=0.5, mat=(inner if i % 2 else outer), angular=1.0) for i in range(10)]
    for i in range(320):
        o = link_obj("gravel", gravel[i % 10])
        d = Vector(rand_dirs(rng, 1)[0])
        start = Vector(np.array(d) * AX * rng.uniform(0.5, 1.0))
        sz = float(power_sizes(rng, 1, 0.012, 0.16)[0])
        key(o, "scale", 1, Vector((0, 0, 0)))
        key(o, "scale", BREAK + 1, Vector((sz, sz, sz)))
        key(o, "location", BREAK, start)
        key(o, "location", LEN, start + d * rng.uniform(0.6, 2.4))
        key(o, "rotation_euler", BREAK, Euler(rng.uniform(0, 6.3, 3)))
        key(o, "rotation_euler", LEN, Euler(rng.uniform(0, 6.3, 3)))
        interp(o, "LINEAR", "CONSTANT")
    # thin expanding dust cloud, lit from the side
    cloud = link_obj("cloud", icosphere_mesh("cloud", 4))

    def cloud_field(nt):
        tc = node(nt, "ShaderNodeTexCoord")
        ln = node(nt, "ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        link(nt, tc.outputs["Object"], ln.inputs[0])
        ball = mnode(nt, "POWER", mnode(nt, "MAXIMUM", mnode(nt, "SUBTRACT", 1.0, ln.outputs["Value"]), 0.0), 2.2)
        nz = node(nt, "ShaderNodeTexNoise", Scale=2.5, Detail=8.0, Roughness=0.6)
        link(nt, tc.outputs["Object"], nz.inputs["Vector"])
        lumpy_ = mnode(nt, "POWER", nz.outputs["Fac"], 2.5)
        thin = node(nt, "ShaderNodeValue")
        frame_driver(thin.outputs[0], f"0 if frame <= {BREAK} else min((frame - {BREAK}) / 12.0, 1) / (1 + ((frame - {BREAK}) / 60.0) ** 2)")
        return mnode(nt, "MULTIPLY", mnode(nt, "MULTIPLY", ball, lumpy_), thin.outputs[0])

    cloud.data.materials.append(volume_material("dust_cloud", (0.75, 0.72, 0.68), 3.0, cloud_field, aniso=0.4))
    key(cloud, "scale", BREAK, Vector((2.3, 1.6, 1.5)))
    key(cloud, "scale", LEN, Vector((4.6, 3.8, 3.4)))
    cam = camera(50, 12.0)
    key_cam(cam, 1, (0.8, -12.0, 1.2), (0, 0, 0))
    key_cam(cam, LEN, (0.6, -13.2, 1.1), (-0.1, 0, 0))

elif S == "F":
    world()
    sun("sun", SUN_L, 8.0)
    cool_lights(rim=1.6)
    spin(phaethon(rock_material("regolith")), 10)
    gold, b = principled("mli", (0.95, 0.66, 0.26), metal=1.0, rough=0.3)  # crinkled gold foil
    nt = gold.node_tree
    nz = node(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=4.0)
    vor = node(nt, "ShaderNodeTexVoronoi", Scale=25.0)
    bp = node(nt, "ShaderNodeBump", Strength=0.6, Distance=0.002)
    link(nt, mnode(nt, "ADD", nz.outputs["Fac"], vor.outputs["Distance"]), bp.inputs["Height"])
    link(nt, bp.outputs["Normal"], b.inputs["Normal"])
    cells, b = principled("cells", (0.06, 0.1, 0.28), metal=0.25, rough=0.3)
    br = node(cells.node_tree, "ShaderNodeTexBrick", Scale=12.0, Color1=(0.06, 0.1, 0.28, 1),
              Color2=(0.07, 0.11, 0.3, 1), Mortar=(0.6, 0.62, 0.66, 1))
    br.inputs["Mortar Size"].default_value = 0.012
    br.offset = 0.0
    link(cells.node_tree, br.outputs["Color"], b.inputs["Base Color"])
    white, _ = principled("white", (0.82, 0.82, 0.8), rough=0.45)
    grey, _ = principled("grey", (0.4, 0.4, 0.42), metal=0.8, rough=0.35)
    craft = link_obj("craft", None)

    def part(op, mat, loc, scale, rot=(0, 0, 0)):
        op()
        o = bpy.context.object
        o.location, o.scale, o.rotation_euler = loc, scale, rot
        o.data.materials.append(mat)
        o.parent = craft
        bpy.ops.object.shade_smooth()
        return o

    part(lambda: bpy.ops.mesh.primitive_cube_add(size=1), gold, (0, 0, 0), (0.09, 0.08, 0.08))
    bpy.context.object.modifiers.new("bevel", "BEVEL").width = 0.06
    for sgn in (-1, 1):
        part(lambda: bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1), grey, (sgn * 0.07, 0, 0), (0.003, 0.003, 0.05), (0, math.pi / 2, 0))
        part(lambda: bpy.ops.mesh.primitive_cube_add(size=1), cells, (sgn * 0.17, 0, 0), (0.15, 0.065, 0.003))
    part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24), white, (0, 0, 0.07), (0.055, 0.055, 0.016))
    part(lambda: bpy.ops.mesh.primitive_cone_add(radius1=1, depth=1), grey, (0, 0, 0.095), (0.005, 0.005, 0.03))
    part(lambda: bpy.ops.mesh.primitive_cone_add(radius1=1, depth=1), grey, (0, 0, -0.052), (0.016, 0.016, 0.025), (math.pi, 0, 0))
    camp, tgt = Vector((0.2, -4.3, 0.45)), Vector((0.0, 0.0, 0.1))
    fwd = (tgt - camp).normalized()
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    near = camp + fwd * 1.05
    key(craft, "location", 1, near - side * 0.4 + Vector((0, 0, -0.03)))
    key(craft, "location", LEN, near + side * 0.4 + Vector((0, 0, 0.02)))
    key(craft, "rotation_euler", 1, Euler((0.45, 0.2, 0.25)))
    key(craft, "rotation_euler", LEN, Euler((0.55, 0.3, 0.45)))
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
    if HOT:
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
