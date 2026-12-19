"""KFC Christmas short: stylised style-test stills (clay or toon) of scene B.

Scene B: a 1970s kindergarten Christmas party; a generic man in a Santa suit dances with a
bucket of fried chicken and the children cheer. Characters are built from rounded primitives
(big heads, dot eyes), not from scans or real people: no likeness (GUARDRAILS C4), no text,
no brand marks.

  blender -b --factory-startup --python tools/blender/kfc_style.py -- --look clay --out B-clay.jpg
  blender -b --factory-startup --python tools/blender/kfc_style.py -- --look toon --out B-toon.jpg

--look clay: Cycles, matte clay with subsurface and fingerprint bump, heavy bevels, shallow focus.
--look toon: EEVEE, 3-tone Shader-to-RGB cel shading, flat colours, Freestyle outlines.
"""
import argparse
import math
import random
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--look", choices=("clay", "toon"), required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--pct", type=int, default=100)
args = ap.parse_args(argv)
CLAY = args.look == "clay"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
UP = Vector((0, 0, 1))


# ---------------------------------------------------------------- render
def setup_render():
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, args.pct
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 92
    if CLAY:
        r.engine = "CYCLES"
        c = scene.cycles
        c.samples, c.use_denoising, c.use_adaptive_sampling = args.samples, True, True
        try:  # Metal GPU on Apple silicon, CPU otherwise
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
                try:
                    prefs.compute_device_type = kind
                except TypeError:
                    continue
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == kind
                    c.device = "GPU"
                    break
        except Exception as e:  # noqa: BLE001
            print("GPU setup skipped:", e)
        scene.view_settings.view_transform = "Standard"  # keeps the clay colours saturated
        scene.view_settings.exposure = -1.1
    else:
        for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                r.engine = eng
                break
            except TypeError:
                continue
        scene.view_settings.view_transform = "Standard"
        r.use_freestyle = True
        r.line_thickness_mode = "ABSOLUTE"
        r.line_thickness = 2.4
        ls = bpy.context.view_layer.freestyle_settings.linesets[0]
        ls.select_by_visibility = True
        ls.select_silhouette, ls.select_border, ls.select_crease = True, True, False
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("ink")
        ls.linestyle.color = (0.12, 0.07, 0.05)
        ls.linestyle.thickness = 2.4


def camera(pos, look, lens, focus=None, fstop=2.0):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", 36
    cam.data.lens, cam.data.clip_start = lens, 0.05
    cam.location = pos
    cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if focus and CLAY:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = focus
        cam.data.dof.aperture_fstop = fstop


def world(col, strength):
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength


def area(loc, look, size, energy, col=(1, 0.9, 0.78)):
    l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    l.data.size, l.data.energy, l.data.color = size, energy, col
    scene.collection.objects.link(l)
    l.location = loc
    l.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- materials
MATS = {}


def mat(col, emit=0.0):
    key = (tuple(round(c, 3) for c in col), emit)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f"m{len(MATS)}")
    m.use_fake_user = True
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if emit:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = (*col, 1)
        e.inputs[1].default_value = emit
        nt.links.new(e.outputs[0], out.inputs[0])
    elif CLAY:
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        p.inputs["Base Color"].default_value = (*col, 1)
        p.inputs["Roughness"].default_value = 0.72
        p.inputs["Subsurface Weight"].default_value = 0.25
        p.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.3)
        p.inputs["Subsurface Scale"].default_value = 0.012
        p.inputs["Sheen Weight"].default_value = 0.15
        # hand-worked clay surface: fine noise plus shallow thumb dimples
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 90, 6
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 14
        mix = nt.nodes.new("ShaderNodeMath")
        mix.operation = "MULTIPLY_ADD"
        mix.inputs[1].default_value = 0.35
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.004
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Distance"], mix.inputs[0])
        nt.links.new(nz.outputs["Fac"], mix.inputs[2])
        nt.links.new(mix.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
        nt.links.new(p.outputs[0], out.inputs[0])
    else:  # toon: light intensity -> 3 flat tones of the colour
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs[0].default_value = (1, 1, 1, 1)
        s2r = nt.nodes.new("ShaderNodeShaderToRGB")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        cr = ramp.color_ramp
        cr.interpolation = "CONSTANT"
        cr.elements[0].position, cr.elements[0].color = 0.0, (*(c * 0.55 for c in col), 1)
        cr.elements[1].position, cr.elements[1].color = 0.18, (*col, 1)
        hi = cr.elements.new(0.62)
        hi.color = (*(min(1.0, c * 1.12 + 0.04) for c in col), 1)
        e = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(d.outputs[0], s2r.inputs[0])
        nt.links.new(s2r.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], e.inputs[0])
        nt.links.new(e.outputs[0], out.inputs[0])
    MATS[key] = m
    return m


# ---------------------------------------------------------------- rounded geometry
def finish(o, m, bevel=0.0, seg=4):
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, seg, "ANGLE"
        b.harden_normals = False
    return o


def sph(loc, r, m, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    return finish(o, m)


def rbox(loc, size, m, bev=0.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    return finish(o, m, min(bev, min(size) * 0.45), 5)


def cone(loc, r1, r2, depth, m, direction=UP, verts=32, bev=0.02):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.object
    o.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    return finish(o, m, bev, 4)


def capsule(a, b, r, m):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    finish(o, m)
    sph(a, r, m)
    sph(b, r, m)


def torus(loc, R, r, m, normal=UP, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=14, location=loc)
    o = bpy.context.object
    o.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    o.scale = scale
    return finish(o, m)


def lumpy(o, amount, seed):
    t = bpy.data.textures.new(f"lump{seed}", "CLOUDS")
    t.noise_scale = 0.06
    d = o.modifiers.new("lump", "DISPLACE")
    d.texture, d.strength, d.mid_level = t, amount, 0.5
    return o


# ---------------------------------------------------------------- palette
RED = (0.72, 0.05, 0.04)
WHITE = (0.93, 0.91, 0.86)
CRUST = (0.82, 0.48, 0.13)
SKINS = [(0.93, 0.72, 0.58), (0.85, 0.6, 0.45), (0.95, 0.78, 0.65), (0.62, 0.42, 0.3)]
HAIRS = [(0.12, 0.08, 0.05), (0.3, 0.17, 0.08), (0.08, 0.06, 0.05), (0.55, 0.32, 0.12)]
SEVENTIES = [(0.95, 0.45, 0.05), (0.9, 0.68, 0.08), (0.1, 0.55, 0.55), (0.85, 0.15, 0.12),
             (0.3, 0.6, 0.9), (0.95, 0.5, 0.62), (0.4, 0.68, 0.2), (0.6, 0.35, 0.75)]
BLACK = (0.04, 0.03, 0.03)
CHEEK = (0.95, 0.45, 0.45)


def frame(loc, yaw):
    """Local axes: f forward (face direction), s sideways, up. yaw 0 faces -y (the camera)."""
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))
    s = Vector((math.cos(yaw), math.sin(yaw), 0))
    base = Vector(loc)
    return lambda x, y, z: base + s * x + f * y + UP * z, f, s


def face_to(pos, target):
    d = Vector(target) - Vector(pos)
    return math.atan2(d.x, -d.y)


# ---------------------------------------------------------------- characters
def face(W, hc, hr, skin, mouth="open"):
    """Dot eyes, button nose, rosy cheeks on a head centred at local hc with radius hr."""
    x, y, z = hc
    for s in (-1, 1):
        sph(W(x + s * 0.34 * hr, y + 0.9 * hr, z + 0.12 * hr), 0.1 * hr, mat(BLACK), scale=(1, 0.6, 1.25))
        sph(W(x + s * 0.55 * hr, y + 0.76 * hr, z - 0.17 * hr), 0.16 * hr, mat(CHEEK), scale=(1, 0.5, 0.8))
    sph(W(x, y + 0.98 * hr, z - 0.06 * hr), 0.13 * hr, mat(skin))
    if mouth == "open":
        sph(W(x, y + 0.88 * hr, z - 0.4 * hr), 0.16 * hr, mat((0.45, 0.06, 0.06)), scale=(1.2, 0.5, 0.85))
    else:
        sph(W(x, y + 0.9 * hr, z - 0.38 * hr), 0.12 * hr, mat((0.45, 0.06, 0.06)), scale=(1.5, 0.4, 0.45))


ARM_POSES = {  # hand position per side (sign s), in units of height, local (side, fwd, up)
    "cheer": lambda s: (s * 0.34, 0.06, 0.98),
    "clap": lambda s: (s * 0.035, 0.27, 0.62),
    "wave": lambda s: (s * 0.33, 0.06, 1.0) if s > 0 else (s * 0.22, 0.05, 0.3),
    "reach": lambda s: (s * 0.12, 0.34, 0.78) if s > 0 else (s * 0.22, 0.05, 0.3),
    "table": lambda s: (s * 0.1, 0.3, 0.52),
}


def kid(loc, target, i, pose="cheer", girl=False, seated=False, h=0.86):
    rng = random.Random(i)
    yaw = face_to(loc, target)
    skin, hair = SKINS[i % len(SKINS)], HAIRS[(i * 3) % len(HAIRS)]
    top = SEVENTIES[i % len(SEVENTIES)]
    bottom = SEVENTIES[(i + 3) % len(SEVENTIES)] if not girl else top
    root = Vector(loc)
    hip_z = 0.3 * h
    if seated:
        root = root + Vector((0, 0, 0.3 - hip_z))  # seat top at 0.30 m
    W, f, s = frame(root, yaw)
    # legs and shoes
    for sg in (-1, 1):
        hip = W(sg * 0.065 * h, 0, hip_z)
        if seated:
            knee = W(sg * 0.075 * h, 0.24 * h, hip_z)
            ankle = knee + Vector((0, 0, 0.06 - knee.z))
            capsule(hip, knee, 0.06 * h, mat(bottom))
            capsule(knee, ankle, 0.05 * h, mat(skin))
            sph(ankle + f * 0.04 * h - UP * 0.02, 0.055 * h, mat(BLACK), scale=(0.9, 1.4, 0.6), rot=(0, 0, yaw))
        else:
            ankle = W(sg * 0.075 * h, 0, 0.07 * h)
            capsule(hip, (hip + ankle) / 2, 0.06 * h, mat(bottom))
            capsule((hip + ankle) / 2, ankle, 0.05 * h, mat(skin))
            sph(W(sg * 0.075 * h, 0.04 * h, 0.035 * h), 0.055 * h, mat(BLACK), scale=(0.9, 1.4, 0.6), rot=(0, 0, yaw))
    # body: a dress (cone) for girls, a rounded jumper for boys
    if girl:
        cone(W(0, 0, 0.42 * h), 0.2 * h, 0.1 * h, 0.34 * h, mat(top), bev=0.02)
        sph(W(0, 0, 0.53 * h), 0.14 * h, mat(top), scale=(1, 0.85, 1))
    else:
        sph(W(0, 0, 0.45 * h), 0.165 * h, mat(top), scale=(1, 0.85, 1.15))
        torus(W(0, 0, 0.33 * h), 0.13 * h, 0.03 * h, mat(bottom), scale=(1, 0.85, 1))
    # arms
    for sg in (-1, 1):
        sh = W(sg * 0.14 * h, 0, 0.57 * h)
        hx, hy, hz = ARM_POSES[pose](sg)
        jitter = rng.uniform(-0.03, 0.03) * h
        hand = W(hx * h, hy * h, hz * h + jitter)
        capsule(sh, hand, 0.045 * h, mat(top))
        sph(hand, 0.058 * h, mat(skin))
    # head
    hr = 0.21 * h
    hc = (0, 0.01 * h, 0.8 * h)
    sph(W(*hc), hr, mat(skin))
    face(W, hc, hr, skin)
    for sg in (-1, 1):  # ears
        sph(W(sg * hr * 0.98, hc[1], hc[2] - 0.05 * h), 0.05 * h, mat(skin), scale=(0.5, 1, 1))
    # hair cap and fringe
    sph(W(0, hc[1] - 0.06 * h, hc[2] + 0.06 * h), hr * 0.98, mat(hair), scale=(1.03, 1.0, 0.95))
    sph(W(0, hc[1] + 0.12 * h, hc[2] + 0.13 * h), 0.1 * h, mat(hair), scale=(1.7, 0.6, 0.55))
    if girl:
        for sg in (-1, 1):
            sph(W(sg * hr * 1.1, hc[1] - 0.04 * h, hc[2] + 0.02 * h), 0.075 * h, mat(hair))
            sph(W(sg * hr * 0.95, hc[1] - 0.02 * h, hc[2] + 0.08 * h), 0.025 * h, mat(SEVENTIES[(i + 1) % 8]))
    return W


def santa(loc, target):
    yaw = face_to(loc, target)
    W, f, s = frame(loc, yaw)
    red, white, skin = mat(RED), mat(WHITE), (0.95, 0.74, 0.6)
    for sg in (-1, 1):
        capsule(W(sg * 0.13, 0, 0.5), W(sg * 0.15, 0.02, 0.14), 0.095, red)
        sph(W(sg * 0.15, 0.08, 0.07), 0.1, mat(BLACK), scale=(1, 1.5, 0.7), rot=(0, 0, yaw))
        torus(W(sg * 0.15, 0.02, 0.2), 0.09, 0.04, white)
    sph(W(0, 0, 0.86), 0.38, red, scale=(1, 0.92, 1.12))  # round belly
    torus(W(0, 0, 0.78), 0.37, 0.055, mat(BLACK), scale=(1, 0.93, 1))
    rbox(W(0, 0.355, 0.78), (0.15, 0.05, 0.12), mat((0.9, 0.7, 0.2)), bev=0.015, rot=(0, 0, yaw))
    capsule(W(0, 0.24, 1.2), W(0, 0.34, 0.92), 0.045, white)
    torus(W(0, 0, 0.47), 0.23, 0.07, white, scale=(1, 0.92, 1))
    # arms around the bucket at chest height
    bucket_c = W(0, 0.56, 0.84)
    for sg in (-1, 1):
        sh, el, hand = W(sg * 0.32, 0, 1.17), W(sg * 0.42, 0.26, 0.9), W(sg * 0.2, 0.56, 0.88)
        capsule(sh, el, 0.09, red)
        capsule(el, hand, 0.085, red)
        torus(hand + (el - hand).normalized() * 0.07, 0.085, 0.04, white, normal=(el - hand))
        sph(hand, 0.085, white)
    bucket(bucket_c, 0.2, 0.26)
    # head, face, beard, hat
    hr = 0.2
    hc = (0, 0.02, 1.45)
    sph(W(*hc), hr, mat(skin))
    x, y, z = hc
    for sg in (-1, 1):
        sph(W(x + sg * 0.07, y + 0.18, z + 0.03), 0.021, mat(BLACK), scale=(1, 0.6, 1.25))
        capsule(W(x + sg * 0.04, y + 0.175, z + 0.085), W(x + sg * 0.1, y + 0.16, z + 0.08), 0.014, white)
        sph(W(x + sg * 0.115, y + 0.15, z - 0.005), 0.04, mat(CHEEK), scale=(1, 0.55, 0.8))
    sph(W(x, y + 0.205, z - 0.01), 0.042, mat((0.95, 0.6, 0.5)))
    beard = [((0, 0.12, -0.17), 0.16, (1.05, 0.75, 1.1)), ((-0.12, 0.1, -0.09), 0.08, (1, 1, 1)),
             ((0.12, 0.1, -0.09), 0.08, (1, 1, 1)), ((-0.09, 0.14, -0.24), 0.09, (1, 1, 1)),
             ((0.09, 0.14, -0.24), 0.09, (1, 1, 1)), ((0, 0.16, -0.3), 0.095, (1, 1, 1)),
             ((-0.16, 0.04, -0.13), 0.07, (1, 1, 1)), ((0.16, 0.04, -0.13), 0.07, (1, 1, 1))]
    for n, ((bx, by, bz), r, sc) in enumerate(beard):
        lumpy(sph(W(x + bx, y + by, z + bz), r, white, scale=sc), 0.02, n)
    for sg in (-1, 1):
        sph(W(x + sg * 0.055, y + 0.2, z - 0.045), 0.045, white, scale=(1.5, 0.8, 0.7), rot=(0, sg * 0.3, yaw))
    tipdir = (UP * 0.8 - f * 0.45 + s * 0.3).normalized()
    hb = W(x, y - 0.02, z + 0.13)
    cone(hb + tipdir * 0.16, 0.18, 0.035, 0.34, red, direction=tipdir)
    torus(hb, 0.175, 0.05, white, normal=(UP - f * 0.2))
    sph(hb + tipdir * 0.35, 0.06, white)


def bucket(c, r, h):
    """A wide paper bucket with red-and-white stripes, heaped with golden fried chicken."""
    c = Vector(c)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r * 0.8, radius2=r, depth=h, location=c)
    o = bpy.context.object
    o.data.materials.append(mat(RED))
    o.data.materials.append(mat(WHITE))
    for i, p in enumerate(o.data.polygons):
        p.use_smooth = True
        p.material_index = i % 2 if len(p.vertices) == 4 else 1
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = 0.01, 3
    top = c + UP * h / 2
    torus(top, r, 0.015, mat(WHITE))
    rng = random.Random(7)
    crust = mat(CRUST)
    for k in range(10):
        a, rr = rng.uniform(0, math.tau), rng.uniform(0, r * 0.7)
        lumpy(sph(top + Vector((math.cos(a) * rr, math.sin(a) * rr, rng.uniform(0.01, 0.05))),
                  r * 0.3, crust, scale=(1.25, 1, 0.8)), 0.02, 100 + k)
    for a in (0.8, 2.6):  # two drumsticks poking up
        base = top + Vector((math.cos(a) * r * 0.35, math.sin(a) * r * 0.35, 0.04))
        tip = base + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.14))
        lumpy(sph((base + tip) / 2, r * 0.22, crust, scale=(1, 1, 1.4)), 0.015, 200 + int(a * 10))
        capsule(tip, tip + (tip - base).normalized() * 0.04, 0.012, mat(WHITE))
        sph(tip + (tip - base).normalized() * 0.05, 0.022, mat(WHITE))


# ---------------------------------------------------------------- set
def classroom():
    rng = random.Random(3)
    for i in range(36):  # floorboards
        tone = 0.9 + 0.1 * rng.random()
        rbox((-4 + i * 0.23, 1.0, -0.04), (0.22, 8, 0.08), mat((0.6 * tone, 0.36 * tone, 0.18 * tone)), bev=0.012)
    wall = mat((0.95, 0.86, 0.66))
    rbox((0, 1.0, 3.3), (9, 6, 0.2), mat((0.72, 0.64, 0.52)), bev=0.02)
    rbox((0, 3.55, 1.6), (9, 0.2, 3.4), wall, bev=0.02)
    rbox((-2.9, 1.0, 1.6), (0.2, 6, 3.4), wall, bev=0.02)
    rbox((0, 3.42, 0.45), (9, 0.08, 0.9), mat((0.85, 0.45, 0.15)), bev=0.03)
    rbox((0, 3.38, 0.92), (9, 0.1, 0.06), mat((0.55, 0.3, 0.12)), bev=0.025)
    # blackboard with chalk drawings (a tree, a star, a snowman), no words
    rbox((0.6, 3.42, 1.75), (2.7, 0.08, 1.2), mat((0.55, 0.32, 0.14)), bev=0.03)
    rbox((0.6, 3.38, 1.75), (2.5, 0.04, 1.02), mat((0.12, 0.3, 0.22)), bev=0.01)
    chalk = mat((0.95, 0.95, 0.9))
    for k in range(4):
        w, zz = 0.12 + 0.07 * k, 2.1 - 0.13 * k
        capsule((-0.2, 3.35, zz), (-0.2 - w, 3.35, zz - 0.12), 0.01, chalk)
        capsule((-0.2, 3.35, zz), (-0.2 + w, 3.35, zz - 0.12), 0.01, chalk)
    for k in range(5):
        a0, a1 = math.pi / 2 + k * math.tau * 2 / 5, math.pi / 2 + (k + 1) * math.tau * 2 / 5
        capsule((1.2 + 0.14 * math.cos(a0), 3.35, 1.95 + 0.14 * math.sin(a0)),
                (1.2 + 0.14 * math.cos(a1), 3.35, 1.95 + 0.14 * math.sin(a1)), 0.01, chalk)
    # children's drawings pinned up
    for k, x in enumerate((-2.3, -1.75, 2.3, 2.85)):
        rbox((x, 3.43, 1.65 + 0.08 * (k % 2)), (0.42, 0.02, 0.32), mat(SEVENTIES[(k * 2) % 8]), bev=0.005)
        sph((x - 0.1, 3.41, 1.7), 0.05, mat(SEVENTIES[(k * 2 + 3) % 8]))
    # window on the left wall
    rbox((-2.79, 1.6, 1.85), (0.04, 1.4, 1.1), mat((0.75, 0.88, 1.0), emit=1.6), bev=0.01)
    for d in ((0, 0, 0.58), (0, 0, -0.58), (0, 0.72, 0), (0, -0.72, 0)):
        rbox((-2.76, 1.6 + d[1], 1.85 + d[2]), (0.08, 0.08 if d[1] else 1.5, 1.2 if d[1] else 0.08), mat(WHITE), bev=0.02)
    # Christmas tree, back left
    fir = mat((0.1, 0.42, 0.18))
    for k in range(3):
        cone((-1.75, 2.85, 0.75 + 0.45 * k), 0.7 - 0.18 * k, 0.12, 0.7, fir, bev=0.04)
    cone((-1.75, 2.85, 0.22), 0.22, 0.26, 0.44, mat((0.75, 0.2, 0.1)), bev=0.03)
    for k in range(18):
        zz = rng.uniform(0.55, 1.75)
        rr = (2.0 - zz) * 0.42 + 0.06
        a = rng.uniform(-0.4, math.pi + 0.4)
        sph((-1.75 + rr * math.cos(a), 2.85 - rr * math.sin(a), zz), 0.055, mat(SEVENTIES[k % 8]))
    sph((-1.75, 2.85, 2.2), 0.11, mat((1.0, 0.8, 0.2)), scale=(1, 0.6, 1))
    # paper chains across the room
    for (a, b, zz) in (((-2.8, 0.2), (2.5, 3.4), 2.55), ((-2.8, 2.6), (1.0, 3.4), 2.45), ((-2.8, 1.2), (2.8, 3.4), 2.7)):
        a, b = Vector((*a, zz)), Vector((*b, zz))
        n = int((b - a).length / 0.1)
        for k in range(n):
            t = k / n
            p = a.lerp(b, t)
            p.z -= 0.45 * 4 * t * (1 - t)
            d = (b - a).normalized()
            nrm = d.cross(UP) if k % 2 else UP.copy()
            torus(p, 0.05, 0.012, mat(SEVENTIES[k % 8]), normal=nrm)


def lanterns():
    """Round paper lanterns hanging from the ceiling near the front."""
    for k, (x, y, z) in enumerate(((-0.9, 1.2, 2.45), (0.2, 0.9, 2.6), (1.3, 1.4, 2.4), (-0.2, 2.0, 2.55), (2.0, 2.2, 2.5))):
        col = SEVENTIES[(k * 3) % 8]
        capsule((x, y, z + 0.18), (x, y, 3.2), 0.006, mat(BLACK))
        sph((x, y, z), 0.17, mat(col), scale=(1, 1, 0.85))
        for zz in (-0.06, 0.06):
            torus((x, y, z + zz), 0.165, 0.008, mat(WHITE), scale=(1, 1, 1))
        cone((x, y, z + 0.165), 0.05, 0.05, 0.04, mat((0.15, 0.12, 0.1)), bev=0.005)


def table(c, size, cups):
    x, y = c
    top = mat((0.95, 0.75, 0.25))
    rbox((x, y, 0.42), (size[0], size[1], 0.06), top, bev=0.025)
    for dx in (-1, 1):
        for dy in (-1, 1):
            capsule((x + dx * (size[0] / 2 - 0.08), y + dy * (size[1] / 2 - 0.08), 0.39),
                    (x + dx * (size[0] / 2 - 0.08), y + dy * (size[1] / 2 - 0.08), 0.03), 0.03, mat((0.85, 0.35, 0.12)))
    rng = random.Random(int(x * 10))
    for k, (cx, cy) in enumerate(cups):
        cone((x + cx, y + cy, 0.5), 0.035, 0.045, 0.11, mat(SEVENTIES[(k * 3 + 1) % 8]), bev=0.006)
        px, py = x + cx + 0.13, y + cy - 0.05
        cone((px, py, 0.457), 0.06, 0.09, 0.015, mat(WHITE), bev=0.004)
        lumpy(sph((px, py, 0.49), 0.045, mat(CRUST), scale=(1.3, 1, 0.75)), 0.012, 300 + k)
        if rng.random() < 0.5:
            capsule((px + 0.02, py, 0.5), (px + 0.07, py + 0.02, 0.53), 0.01, mat(WHITE))


def stool(c, col):
    cone((c[0], c[1], 0.15), 0.13, 0.14, 0.3, mat(col), bev=0.025)


# ---------------------------------------------------------------- scene B
setup_render()
world((0.42, 0.36, 0.3), 0.3 if CLAY else 0.15)
classroom()
lanterns()
SANTA = (0.3, 2.25, 0)
santa(SANTA, (0.25, -0.6, 1.0))
st = (0.3, 2.25, 1.0)
# children standing around him, cheering, clapping, waving
standing = [((-0.55, 1.75), "cheer", False), ((1.2, 1.8), "clap", True), ((-0.45, 2.75), "wave", True),
            ((1.05, 2.75), "cheer", False), ((-1.05, 2.25), "cheer", True), ((1.65, 2.3), "wave", False),
            ((-1.55, 1.75), "reach", True)]
for i, (p, pose, girl) in enumerate(standing):
    kid((*p, 0), st, i, pose=pose, girl=girl)
# low tables in the foreground with seated children, cups and plates of chicken
table((-0.55, 0.45), (1.0, 0.5), [(-0.3, 0.08), (0.05, -0.1), (0.3, 0.1)])
table((1.05, 0.6), (0.9, 0.5), [(-0.25, -0.08), (0.15, 0.1)])
table((0.3, 0.3), (0.8, 0.4), [(-0.3, 0.06), (0.05, -0.08), (0.28, 0.08)])
for k, (hx, hy) in enumerate(((0.12, 0.42), (0.62, 0.22))):  # paper party hats on the near table
    cone((hx, hy, 0.53), 0.06, 0.005, 0.16, mat(SEVENTIES[(k + 2) % 8]), bev=0.005)
for i, (p, girl, pose) in enumerate((((-1.2, 0.5), True, "cheer"), ((-0.55, 0.92), False, "clap"),
                                     ((1.65, 0.65), True, "cheer"), ((1.0, 1.05), False, "table"))):
    stool(p, SEVENTIES[(i + 5) % 8])
    kid((*p, 0), st, 20 + i, pose=pose, girl=girl, seated=True)
# light: warm key from the window side, soft fill, a rim from behind
area((-2.4, -0.9, 2.3), (0.3, 2.0, 1.0), 3.0, 380 if CLAY else 900)
area((2.6, 0.2, 2.0), (0.3, 2.0, 1.0), 2.0, 110 if CLAY else 250, (0.9, 0.93, 1.0))
area((1.0, 3.2, 2.8), (0.3, 2.0, 1.2), 1.5, 250 if CLAY else 200)
area((0.2, -1.2, 1.2), (0.3, 2.0, 1.1), 1.5, 60 if CLAY else 120)
camera((0.25, -0.9, 0.95), (0.28, 2.25, 0.95), 44, focus=3.15, fstop=1.8)
scene.render.filepath = args.out
bpy.ops.render.render(write_still=True)
print("WROTE", args.out)
