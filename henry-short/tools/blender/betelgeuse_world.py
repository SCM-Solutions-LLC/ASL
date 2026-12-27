"""Betelgeuse in 3D: short clips the Remotion cut (src/shorts/betelgeuse) plays inside its shots.
Each clip stands alone and is not tied to the voice-over, so a script edit does not force a re-render.

Not part of `npm run setup`: run it with an installed Blender 5.3.
  blender -b --factory-startup --python tools/blender/betelgeuse_world.py -- --clip hero --out /tmp/b/hero
  ffmpeg -framerate 30 -i /tmp/b/hero/%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p public/3d/betelgeuse-hero.mp4
Clips: surface, hero, dusty, burst, scale, orbit, nova, chase, away. --only N renders one still (frame N)
to check a look. --track FILE (scale only) writes where the Sun is on screen each frame, and renders nothing.

Everything is procedural (own work): no downloaded models or textures. What it may show is set by
script/betelgeuse.txt SOURCES and review/betelgeuse.a6.md (A6):
- dusty: the dust darkens the southern part of the disc only (NASA20 "about a quarter"; M21 "southern
  hemisphere"); the convection pattern is illustrative.
- burst: hot material leaves the southeast limb and cools from gold to dark (NASA20); sizes illustrative.
- scale: the Sun is drawn at 1/750 of Betelgeuse's radius (J20) and the camera pulls back between them.
- orbit, chase: the companion's orbit is schematic, inside the glowing outer atmosphere (NASA26), with a
  trailing wake; the companion is drawn far larger than it would be, so it can be seen.
- nova: an imagined supernova (the short labels it so); nothing about it is measured.
- away: flying back from the star through a field of stars, for the light's long trip to Earth.
"""
import argparse
import math
import random
import sys

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument("--clip", required=True, choices=["surface", "hero", "dusty", "burst", "scale", "orbit", "nova", "chase", "away"])
p.add_argument("--out", required=True)
p.add_argument("--width", type=int, default=1080)
p.add_argument("--samples", type=int, default=24)
p.add_argument("--only", type=int, nargs="*", help="render just these frames (stills for checking)")
p.add_argument("--cpu", action="store_true")
p.add_argument("--track", help="scale: write the Sun's screen position per frame to this JSON file, render nothing")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else None)

FPS = 30
LEN = {"surface": 150, "hero": 240, "dusty": 150, "burst": 210, "scale": 180, "orbit": 210, "nova": 150, "chase": 150, "away": 150}[args.clip]
rng = random.Random(7)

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


# ---------------------------------------------------------------- materials


def star_material(name, w_speed=0.004, scale=1.7, hot=False):
    """Emission surface: boiling convection cells (4D noise animated through W) over a granulation
    layer, coloured dark red to yellow-white, with limb darkening toward the edge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (900, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0))
    big = node(nt, "ShaderNodeTexNoise", (-650, 120), Scale=scale, Detail=10.0, Roughness=0.68)
    big.noise_dimensions = "4D"
    small = node(nt, "ShaderNodeTexVoronoi", (-650, -160), Scale=scale * 3.2)
    small.voronoi_dimensions = "4D"
    small.feature = "SMOOTH_F1"
    for n_ in (big, small):
        nt.links.new(tc.outputs["Object"], n_.inputs["Vector"])
        w = n_.inputs["W"]
        w.default_value = 0.0
        fc = w.driver_add("default_value")
        fc.driver.expression = f"frame*{w_speed}"
    mix = node(nt, "ShaderNodeMath", (-400, 0))
    mix.operation = "MULTIPLY_ADD"
    nt.links.new(big.outputs["Fac"], mix.inputs[0])
    mix.inputs[1].default_value = 0.8
    sm = node(nt, "ShaderNodeMath", (-520, -160))
    sm.operation = "MULTIPLY"
    sm.inputs[1].default_value = 0.3
    nt.links.new(small.outputs["Distance"], sm.inputs[0])
    nt.links.new(sm.outputs[0], mix.inputs[2])
    ramp = node(nt, "ShaderNodeValToRGB", (-180, 0))
    els = ramp.color_ramp.elements
    # hot: the Sun, yellow-white; otherwise the red supergiant.
    pal = (
        [(0.3, (0.55, 0.22, 0.02, 1)), (0.78, (1.0, 0.95, 0.78, 1)), (0.46, (0.95, 0.5, 0.08, 1)), (0.6, (1.0, 0.78, 0.3, 1))]
        if hot
        else [(0.3, (0.1, 0.008, 0.0, 1)), (0.78, (1.0, 0.68, 0.28, 1)), (0.46, (0.62, 0.09, 0.005, 1)), (0.6, (1.0, 0.32, 0.03, 1))]
    )
    els[0].position, els[0].color = pal[0]
    els[1].position, els[1].color = pal[1]
    for pos, col in pal[2:]:
        e = els.new(pos)
        e.color = col
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    lw = node(nt, "ShaderNodeLayerWeight", (-180, -260), Blend=0.25)
    limb = node(nt, "ShaderNodeMapRange", (60, -260))
    limb.inputs["From Min"].default_value = 0.0
    limb.inputs["From Max"].default_value = 1.0
    limb.inputs["To Min"].default_value = 1.0
    limb.inputs["To Max"].default_value = 0.18
    nt.links.new(lw.outputs["Facing"], limb.inputs["Value"])
    strength = node(nt, "ShaderNodeMath", (300, -200))
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 1.7
    nt.links.new(limb.outputs["Result"], strength.inputs[0])
    em = node(nt, "ShaderNodeEmission", (560, 0))
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(strength.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def glow_material(name, color=(1.0, 0.35, 0.08), strength=0.9, falloff=2.2):
    """Emission-only volume for the extended outer atmosphere: brightest near the star, fading out."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (600, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-600, 0))
    grad = node(nt, "ShaderNodeTexGradient", (-380, 0))
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    pw = node(nt, "ShaderNodeMath", (-160, 0))
    pw.operation = "POWER"
    pw.inputs[1].default_value = falloff
    nt.links.new(grad.outputs["Fac"], pw.inputs[0])
    mul = node(nt, "ShaderNodeMath", (40, 0))
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength
    nt.links.new(pw.outputs[0], mul.inputs[0])
    vol = node(nt, "ShaderNodeVolumePrincipled", (300, 0), Density=0.0)
    vol.inputs["Emission Color"].default_value = (*color, 1)
    nt.links.new(mul.outputs[0], vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


def dust_material():
    """Absorbing dark volume, wispy: the dust cloud in front of the southern part of the star."""
    m = bpy.data.materials.new("dust")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (600, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-700, 0))
    noise = node(nt, "ShaderNodeTexNoise", (-480, 0), Scale=2.5, Detail=5.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    grad = node(nt, "ShaderNodeTexGradient", (-480, -220))
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    a = node(nt, "ShaderNodeMath", (-240, 0))
    a.operation = "MULTIPLY"
    nt.links.new(noise.outputs["Fac"], a.inputs[0])
    nt.links.new(grad.outputs["Fac"], a.inputs[1])
    d = node(nt, "ShaderNodeMath", (-40, 0))
    d.operation = "MULTIPLY"
    d.inputs[1].default_value = 22.0
    nt.links.new(a.outputs[0], d.inputs[0])
    vol = node(nt, "ShaderNodeVolumePrincipled", (300, 0))
    vol.inputs["Color"].default_value = (0.08, 0.04, 0.03, 1)
    vol.inputs["Absorption Color"].default_value = (0.02, 0.01, 0.01, 1)
    nt.links.new(d.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


def puff_material():
    """Soft volume puff: glows in the object's colour (alpha = strength) while hot, and absorbs light
    as it cools, so the cooled dust darkens what is behind it."""
    m = bpy.data.materials.new("puff")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (700, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-700, 0))
    oi = node(nt, "ShaderNodeObjectInfo", (-700, -250))
    grad = node(nt, "ShaderNodeTexGradient", (-480, 0))
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    sq = node(nt, "ShaderNodeMath", (-280, 0))
    sq.operation = "POWER"
    sq.inputs[1].default_value = 2.0
    nt.links.new(grad.outputs["Fac"], sq.inputs[0])
    em = node(nt, "ShaderNodeMath", (-80, 60))
    em.operation = "MULTIPLY"
    nt.links.new(sq.outputs[0], em.inputs[0])
    nt.links.new(oi.outputs["Alpha"], em.inputs[1])
    cool = node(nt, "ShaderNodeMapRange", (-280, -250))
    cool.inputs["From Min"].default_value = 0.0
    cool.inputs["From Max"].default_value = 1.5
    cool.inputs["To Min"].default_value = 30.0
    cool.inputs["To Max"].default_value = 0.0
    nt.links.new(oi.outputs["Alpha"], cool.inputs["Value"])
    den = node(nt, "ShaderNodeMath", (-80, -160))
    den.operation = "MULTIPLY"
    nt.links.new(sq.outputs[0], den.inputs[0])
    nt.links.new(cool.outputs["Result"], den.inputs[1])
    vol = node(nt, "ShaderNodeVolumePrincipled", (300, 0))
    vol.inputs["Color"].default_value = (0.05, 0.025, 0.02, 1)
    vol.inputs["Absorption Color"].default_value = (0.02, 0.01, 0.01, 1)
    nt.links.new(oi.outputs["Color"], vol.inputs["Emission Color"])
    nt.links.new(em.outputs[0], vol.inputs["Emission Strength"])
    nt.links.new(den.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


def flat_emission(name, color, strength=1.0, alpha=1.0, use_object_color=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (600, 0))
    em = node(nt, "ShaderNodeEmission", (100, 0), Strength=strength)
    em.inputs["Color"].default_value = (*color, 1)
    if use_object_color:
        oi = node(nt, "ShaderNodeObjectInfo", (-200, 0))
        nt.links.new(oi.outputs["Color"], em.inputs["Color"])
        nt.links.new(oi.outputs["Alpha"], em.inputs["Strength"])
    if alpha < 1.0:
        tr = node(nt, "ShaderNodeBsdfTransparent", (100, -160))
        mx = node(nt, "ShaderNodeMixShader", (380, 0))
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def nova_material(name, shell=True):
    """Emission-only volume in the object's colour (alpha = strength). shell: a thin filamentary
    shell near the surface, from noise. Otherwise a soft glow brightest at the centre (the flash)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (900, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0))
    oi = node(nt, "ShaderNodeObjectInfo", (-900, -300))
    grad = node(nt, "ShaderNodeTexGradient", (-680, 0))
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    if shell:
        # 1 at a tenth of the radius in from the surface, 0 by 0.09 either side of it.
        d = node(nt, "ShaderNodeMath", (-480, 0))
        d.operation = "SUBTRACT"
        d.inputs[1].default_value = 0.1
        nt.links.new(grad.outputs["Fac"], d.inputs[0])
        ab = node(nt, "ShaderNodeMath", (-340, 0))
        ab.operation = "ABSOLUTE"
        nt.links.new(d.outputs[0], ab.inputs[0])
        shape = node(nt, "ShaderNodeMapRange", (-200, 0))
        shape.inputs["From Min"].default_value = 0.0
        shape.inputs["From Max"].default_value = 0.09
        shape.inputs["To Min"].default_value = 1.0
        shape.inputs["To Max"].default_value = 0.0
        nt.links.new(ab.outputs[0], shape.inputs["Value"])
        noise = node(nt, "ShaderNodeTexNoise", (-480, -220), Scale=3.5, Detail=12.0, Roughness=0.72)
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        mask = node(nt, "ShaderNodeMapRange", (-200, -220))
        mask.inputs["From Min"].default_value = 0.55
        mask.inputs["From Max"].default_value = 0.75
        nt.links.new(noise.outputs["Fac"], mask.inputs["Value"])
        both = node(nt, "ShaderNodeMath", (0, 0))
        both.operation = "MULTIPLY"
        nt.links.new(shape.outputs["Result"], both.inputs[0])
        nt.links.new(mask.outputs["Result"], both.inputs[1])
        level = both
    else:
        level = node(nt, "ShaderNodeMath", (-480, 0))
        level.operation = "POWER"
        level.inputs[1].default_value = 2.5
        nt.links.new(grad.outputs["Fac"], level.inputs[0])
    k = node(nt, "ShaderNodeMath", (200, 0))
    k.operation = "MULTIPLY"
    nt.links.new(level.outputs[0], k.inputs[0])
    nt.links.new(oi.outputs["Alpha"], k.inputs[1])
    vol = node(nt, "ShaderNodeVolumePrincipled", (450, 0), Density=0.0)
    nt.links.new(oi.outputs["Color"], vol.inputs["Emission Color"])
    nt.links.new(k.outputs[0], vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


# ---------------------------------------------------------------- objects


def sphere(name, r, loc=(0, 0, 0), mat=None, segs=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (r, r, r)
    bpy.ops.object.shade_smooth()
    if mat:
        o.data.materials.append(mat)
    return o


def star(r=1.0, loc=(0, 0, 0), atmos=1.0, w_speed=0.004):
    s = sphere("betelgeuse", r, loc, star_material("star", w_speed=w_speed))
    s.rotation_euler = (0.2, 0.1, 0.0)
    if atmos > 0:
        sphere("atmosphere", r * 2.6, loc, glow_material("atmos", strength=0.22 * atmos, falloff=3.2), segs=48)
        sphere("halo", r * 1.35, loc, glow_material("halo", color=(1.0, 0.45, 0.12), strength=0.9 * atmos, falloff=4.0), segs=48)
    return s


def world_stars():
    w = bpy.data.worlds.new("space")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputWorld", (600, 0))
    tc = node(nt, "ShaderNodeTexCoord", (-600, 0))
    vor = node(nt, "ShaderNodeTexVoronoi", (-380, 0), Scale=260.0, Randomness=1.0)
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    mr = node(nt, "ShaderNodeMapRange", (-160, 0))
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.035
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    pw = node(nt, "ShaderNodeMath", (40, 0))
    pw.operation = "POWER"
    pw.inputs[1].default_value = 6.0
    nt.links.new(mr.outputs["Result"], pw.inputs[0])
    bg = node(nt, "ShaderNodeBackground", (300, 0))
    bg.inputs["Color"].default_value = (0.85, 0.88, 1.0, 1)
    mul = node(nt, "ShaderNodeMath", (160, -120))
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 2.2
    nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], bg.inputs["Strength"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


def camera(lens=50.0):
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = lens
    cam_data.clip_start = 0.001
    cam_data.clip_end = 100000.0
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def look(cam, frm, to):
    cam.location = Vector(frm)
    d = Vector(to) - Vector(frm)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def key_cam(cam, f, frm, to):
    look(cam, frm, to)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)


def ease(t):
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- clips

world_stars()
cam = camera()

if args.clip == "surface":
    # Skimming low over the boiling surface, the limb curving away under a glowing sky.
    star(1.0, atmos=1.2, w_speed=0.006)
    cam.data.lens = 28
    for f in range(1, LEN + 1, 4):
        t = (f - 1) / (LEN - 1)
        a = math.radians(lerp(-22, 10, t))
        frm = (math.sin(a) * 1.22, -math.cos(a) * 1.22, 0.32)
        to = (math.sin(a + 0.6) * 0.9, -math.cos(a + 0.6) * 0.9, 0.62)
        key_cam(cam, f, frm, to)

elif args.clip in ("hero", "dusty"):
    # The whole star, a slow push in.
    s = star(1.0, atmos=1.0)
    s.keyframe_insert("rotation_euler", frame=1)
    s.rotation_euler.z += math.radians(12)
    s.keyframe_insert("rotation_euler", frame=LEN)
    key_cam(cam, 1, (0, -6.6, 0.25), (0, 0, 0))
    key_cam(cam, LEN, (0, -5.6, 0.2), (0, 0, 0))
    if args.clip == "dusty":
        # In front of the southern part only (camera on -Y, so "south" is -Z, toward -X for "southeast").
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(-0.12, -1.25, -0.55))
        d = bpy.context.object
        d.name = "dust"
        d.scale = (0.95, 0.35, 0.55)
        d.data.materials.append(dust_material())

elif args.clip == "burst":
    # Close on the southeast limb: hot gas bursts out, drifts, cools from gold to dark.
    star(1.0, atmos=0.8)
    cam.data.lens = 35
    key_cam(cam, 1, (-0.3, -3.2, -0.5), (-0.8, -0.35, -0.85))  # the plume centred, the limb upper right
    key_cam(cam, LEN, (-0.4, -3.4, -0.65), (-1.1, -0.65, -1.2))
    origin = Vector((-0.62, -0.35, -0.7)).normalized() * 1.0
    mat = puff_material()
    for i in range(160):
        b = sphere(f"blob{i}", rng.uniform(0.03, 0.09), tuple(origin), mat, segs=16)
        direction = (origin + Vector((rng.gauss(0, 0.35), rng.gauss(-0.2, 0.35), rng.gauss(0, 0.35)))).normalized()
        speed = rng.uniform(0.25, 0.75)
        t0 = rng.randint(1, 90)  # launches spread out, so the gas keeps coming for most of the clip
        for f in (1, t0, LEN):
            k = max(0, f - t0) / FPS
            b.location = origin + direction * speed * k
            heat = max(0.0, 1.0 - k / 3.4)
            # Object colour drives the emission colour; its alpha drives the strength (0 before launch).
            b.color = (1.0, lerp(0.25, 0.7, heat), lerp(0.05, 0.3, heat), lerp(0.0, 9.0, heat) if f >= t0 else 9.0)
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("color", frame=f)

elif args.clip == "scale":
    # The Sun holds one spot on screen while the camera pulls back from it, until Betelgeuse fills the
    # frame below it. The Sun is at 1/750 of Betelgeuse's radius, just off its limb. Remotion marks it
    # from --track once it is too small to see.
    R = 750.0
    cam.data.lens = 24
    star_sun = sphere("sun", 1.0, (0, 0, 0), star_material("sun", w_speed=0.01, scale=5.0, hot=True))
    star(R, loc=(0, 0, -1.15 * R), atmos=0.0)
    for f in range(1, LEN + 1):
        t = (f - 1) / (LEN - 1)
        e = ease(min(1.0, max(0.0, (t - 0.06) / 0.8)))
        dist = math.exp(lerp(math.log(4.5), math.log(2.8 * R), e))
        up = math.radians(lerp(0, 18, ease(min(1.0, max(0.0, (t - 0.12) / 0.6)))))
        key_cam(cam, f, (0, -dist, 0), (0, 0, -dist * math.tan(up)))
    if args.track:
        import json
        from bpy_extras.object_utils import world_to_camera_view

        scene.render.resolution_x, scene.render.resolution_y = 720, 1280
        half = math.atan(18.0 / cam.data.lens)  # sensor fit: the 36 mm sensor spans the long (vertical) side
        rows = []
        for f in range(1, LEN + 1):
            scene.frame_set(f)
            p = world_to_camera_view(scene, cam, Vector((0, 0, 0)))
            d = (cam.matrix_world.translation - Vector((0, 0, 0))).length
            r = math.tan(math.asin(1.0 / d)) / math.tan(half) / 2  # Sun radius as a fraction of frame height
            rows.append([round(p.x, 5), round(1 - p.y, 5), round(r, 6)])
        with open(args.track, "w") as fh:
            json.dump(rows, fh)
        sys.exit(0)

elif args.clip in ("orbit", "chase"):
    # orbit: seen from above at a slant, the companion circling inside the outer atmosphere, a wake
    # behind it. chase: the same, the camera riding just behind the companion.
    star(1.0, atmos=1.3)
    comp_mat = flat_emission("comp", (0.75, 0.85, 1.0), strength=12.0)
    cam.data.lens = 28
    comp = sphere("siwarha", 0.05, (1.9, 0, 0), comp_mat, segs=24)
    halo = sphere("siwarha-glow", 0.16, (1.9, 0, 0), glow_material("comp-glow", color=(0.6, 0.75, 1.0), strength=6.0, falloff=2.0), segs=24)
    wake_mat = glow_material("wake", color=(0.85, 0.16, 0.04), strength=1.1, falloff=2.0)
    N = 40
    wake = [sphere(f"wake{i}", 0.04 + i * 0.0055, (0, 0, 0), wake_mat, segs=16) for i in range(N)]
    for f in range(1, LEN + 1, 2):
        th = math.radians(200 - 0.45 * f)  # clockwise seen from above
        pos = (1.9 * math.cos(th), 1.9 * math.sin(th), 0)
        for o in (comp, halo):
            o.location = pos
            o.keyframe_insert("location", frame=f)
        for i, w in enumerate(wake):
            a = th + math.radians(4 + i * 3.2)
            rr = 1.9 + i * 0.018
            w.location = (rr * math.cos(a), rr * math.sin(a), 0)
            w.keyframe_insert("location", frame=f)
        if args.clip == "chase":
            # Just ahead of the companion and outside its path, looking back at it: the star behind it,
            # the wake trailing off.
            ahead = th - math.radians(24)
            frm = (2.5 * math.cos(ahead), 2.5 * math.sin(ahead), 0.3)
            to = (1.82 * math.cos(th), 1.82 * math.sin(th), -0.03)  # the companion near the frame centre
            key_cam(cam, f, frm, to)
    if args.clip == "orbit":
        key_cam(cam, 1, (0.0, -4.4, 7.0), (0, 0, 0))  # far enough that the whole orbit and wake stay in a 9:16 frame
        key_cam(cam, LEN, (0.3, -4.0, 6.4), (0, 0, 0))
    else:
        cam.data.lens = 22

elif args.clip == "nova":
    # Imagined: the star flares, then a shell of hot gas blows outward and the core blazes white.
    star(1.0, atmos=1.0)
    key_cam(cam, 1, (0, -7.0, 0.2), (0, 0, 0))
    key_cam(cam, LEN, (0, -9.5, 0.3), (0, 0, 0))
    T0 = 36
    core = sphere("flash", 1.0, (0, 0, 0), nova_material("flash", shell=False), segs=48)
    shells = [sphere(f"shell{i}", 1.0, (0, 0, 0), nova_material(f"shell{i}"), segs=48) for i in range(2)]
    for o, (f, sc, col) in [
        (core, x)
        for x in [
            (1, 1.5, (1.0, 0.9, 0.7, 0.0)),
            (T0, 1.5, (1.0, 0.9, 0.7, 0.0)),
            (T0 + 6, 2.2, (0.85, 0.92, 1.0, 2.6)),
            (T0 + 30, 2.0, (1.0, 0.8, 0.55, 0.9)),
            (LEN, 1.8, (1.0, 0.6, 0.3, 0.4)),
        ]
    ]:
        o.scale = (sc, sc, sc)
        o.color = col
        o.keyframe_insert("scale", frame=f)
        o.keyframe_insert("color", frame=f)
    for i, sh in enumerate(shells):
        sh.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        t1 = T0 + 3 + 5 * i
        for f, sc, col in [
            (1, 1.0, (0.8, 0.9, 1.0, 0.0)),
            (t1, 1.0, (0.8, 0.9, 1.0, 0.0)),
            (t1 + 10, 1.5 + 0.2 * i, (0.75, 0.88, 1.0, 3.5)),
            (t1 + 45, 2.4 + 0.3 * i, (1.0, 0.62, 0.32, 1.8)),
            (LEN, 3.0 + 0.4 * i, (0.95, 0.38, 0.15, 0.8)),
        ]:
            sh.scale = (sc, sc, sc)
            sh.color = col
            sh.keyframe_insert("scale", frame=f)
            sh.keyframe_insert("color", frame=f)

elif args.clip == "away":
    # Flying back from the star, faster and faster, through stars that streak past: the light's trip.
    star(1.0, atmos=1.0)
    star_mat = flat_emission("starlet", (0.9, 0.93, 1.0), strength=3.0)
    for i in range(1400):
        y = -math.exp(rng.uniform(math.log(6), math.log(5000)))
        rr = abs(y) * rng.uniform(0.08, 0.7)
        a = rng.uniform(0, 2 * math.pi)
        sphere(f"s{i}", abs(y) * rng.uniform(0.0004, 0.0012), (rr * math.cos(a), y, rr * math.sin(a)), star_mat, segs=8)
    for f in range(1, LEN + 1, 2):
        t = (f - 1) / (LEN - 1)
        d = math.exp(lerp(math.log(4.0), math.log(6000.0), t ** 1.6))
        key_cam(cam, f, (0, -d, 0.02 * d), (0, 0, 0))
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.6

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
scene.cycles.max_bounces = 2
scene.cycles.volume_step_rate = 2.0
scene.render.use_persistent_data = True
scene.render.resolution_x = args.width
scene.render.resolution_y = args.width * 16 // 9
try:
    scene.view_settings.view_transform = "Standard"  # AgX washes bright emission out to cream
except TypeError:
    pass
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

if args.only:
    for f in args.only:
        scene.frame_set(f)
        scene.render.filepath = f"{args.out}/{f:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = f"{args.out}/"
    bpy.ops.render.render(animation=True)
