"""KFC Christmas short: stylised style-test stills (clay or toon) of scene B.

Scene B: a 1970s kindergarten Christmas party; a generic man in a Santa suit dances with a
bucket of fried chicken and the children cheer. Characters are built from rounded primitives
(big heads, dot eyes), not from scans or real people: no likeness (GUARDRAILS C4), no text,
no brand marks.

  blender -b --factory-startup --python tools/blender/kfc_style.py -- --look clay --out B-clay.jpg
  blender -b --factory-startup --python tools/blender/kfc_style.py -- --look toon --out B-toon.jpg

The short's animated shots (16 of them, cut on the VO's sentence starts; see SHOTS at the end):

  blender -b --factory-startup --python tools/blender/kfc_style.py -- --engine eevee --samples 24 --fps 30 \
      --shot 3 --out /tmp/kfc/s03            # frames 0001.jpg...; ffmpeg them to public/3d/kfc-s03.mp4
  ... --shot 3 --out /tmp/chk --pct 50 --only 1 120   # just these frames, as stills to check

--look clay: Cycles, matte clay with subsurface and fingerprint bump, heavy bevels, shallow focus.
--engine eevee: the same clay materials in EEVEE, about 1.5-2 s a frame: the animation uses it.
--look toon: EEVEE, 3-tone Shader-to-RGB cel shading, flat colours, Freestyle outlines.
"""
import argparse
import math
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--look", choices=("clay", "toon"), default="clay")
ap.add_argument("--scene", choices=("A", "B", "C", "D"), default="B")
ap.add_argument("--out", required=True)
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--engine", choices=("cycles", "eevee"), default="cycles", help="renderer for the clay look")
ap.add_argument("--shot", type=int, help="render this shot of the short as a frame sequence (see SHOTS)")
ap.add_argument("--fps", type=int, default=15, help="shot frame rate: 15 is clay animation on twos")
ap.add_argument("--only", type=int, nargs="*", help="with --shot: render just these frames, as stills to check")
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
    if CLAY and args.engine == "eevee":
        for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                r.engine = eng
                break
            except TypeError:
                continue
        e = scene.eevee
        e.taa_render_samples = args.samples
        for k, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8),
                     ("use_gtao", True), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
            try:
                setattr(e, k, v)
            except (AttributeError, TypeError):
                pass
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.exposure = -1.1
    elif CLAY:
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
    return cam


def world(col, strength):
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength


def area(loc, look, size, energy, col=(1, 0.9, 0.78), spread=None):
    l = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    l.data.size, l.data.energy, l.data.color = size, energy, col
    l.visible_camera = False
    if spread:
        l.data.spread = math.radians(spread)
    scene.collection.objects.link(l)
    l.location = loc
    l.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- materials
MATS = {}


def mat(col, emit=0.0, rough=None):
    key = (tuple(round(c, 3) for c in col), emit, rough)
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
        p.inputs["Roughness"].default_value = 0.72 if rough is None else rough
        p.inputs["Subsurface Weight"].default_value = 0.25 if rough is None else 0.0
        p.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.3)
        p.inputs["Subsurface Scale"].default_value = 0.012
        p.inputs["Sheen Weight"].default_value = 0.15
        nt.links.new(p.outputs[0], out.inputs[0])
        if rough is not None:  # wet or glassy surfaces stay smooth
            MATS[key] = m
            return m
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


# ---------------------------------------------------------------- groups for animation
PEOPLE, KIDS = [], []  # every figure built, for the shots' animation


def snap():
    return {o.name for o in bpy.data.objects}


def adopt(before, pivot, name="grp"):
    """Parent every top-level object made since `before` to a new empty at `pivot` (a joint)."""
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.location = Vector(pivot)
    e.empty_display_size = 0.1
    inv = Matrix.Translation(Vector(pivot)).inverted()
    for o in list(bpy.data.objects):
        if o.name not in before and o.parent is None and o is not e:
            o.parent = e
            o.matrix_parent_inverse = inv
    e.rotation_mode = "QUATERNION"
    e["pivot"] = tuple(pivot)
    return e


def grab(before, e):
    """Parent everything made since `before` to the group e (a prop in a hand moves with the arm)."""
    inv = Matrix.Translation(Vector(e["pivot"])).inverted()
    for o in list(bpy.data.objects):
        if o.name not in before and o.parent is None and o is not e and o.type != "CAMERA" and o.type != "LIGHT":
            o.parent = e
            o.matrix_parent_inverse = inv


def turn(e, *rots):
    """Set an empty's rotation from (axis, angle) pairs, applied left to right."""
    q = Quaternion()
    for axis, ang in rots:
        q = q @ Quaternion(Vector(axis), ang)
    e.rotation_quaternion = q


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


def kid(loc, target, i, pose="cheer", girl=False, seated=False, h=0.86, skin=None, hair=None, top=None):
    b_all = snap()
    rng = random.Random(i)
    yaw = face_to(loc, target)
    skin = skin or SKINS[i % len(SKINS)]
    hair = hair or HAIRS[(i * 3) % len(HAIRS)]
    top = top or SEVENTIES[i % len(SEVENTIES)]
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
    arms = {}
    for sg in (-1, 1):
        b = snap()
        sh = W(sg * 0.14 * h, 0, 0.57 * h)
        hx, hy, hz = ARM_POSES[pose](sg)
        jitter = rng.uniform(-0.03, 0.03) * h
        hand = W(hx * h, hy * h, hz * h + jitter)
        capsule(sh, hand, 0.045 * h, mat(top))
        sph(hand, 0.058 * h, mat(skin))
        arms[sg] = adopt(b, sh, "arm")
    # head
    bh = snap()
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
    head = adopt(bh, W(0, 0, 0.62 * h), "head")
    d = {"root": adopt(b_all, Vector(loc), "kid"), "headg": head, "arms": arms, "f": f, "side": s, "yaw": yaw,
         "seated": seated, "pose": pose}
    KIDS.append(d)
    return d


def santa(loc, target):
    b_all = snap()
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
    bh = snap()
    hr = 0.2
    hc = (0, 0.02, 1.45)
    sph(W(*hc), hr, mat(skin))
    x, y, z = hc
    adult_face(W, hc, hr, "jolly", skin, yaw, WHITE, mouth=False)
    glasses(W, hc, hr, f)
    beard = [((0, 0.12, -0.17), 0.16, (1.05, 0.75, 1.1)), ((-0.12, 0.1, -0.09), 0.08, (1, 1, 1)),
             ((0.12, 0.1, -0.09), 0.08, (1, 1, 1)), ((-0.09, 0.14, -0.24), 0.09, (1, 1, 1)),
             ((0.09, 0.14, -0.24), 0.09, (1, 1, 1)), ((0, 0.16, -0.3), 0.095, (1, 1, 1)),
             ((-0.16, 0.04, -0.13), 0.07, (1, 1, 1)), ((0.16, 0.04, -0.13), 0.07, (1, 1, 1))]
    for n, ((bx, by, bz), r, sc) in enumerate(beard):
        lumpy(sph(W(x + bx, y + by, z + bz), r, white, scale=sc), 0.02, n)
    for sg in (-1, 1):
        sph(W(x + sg * 0.055, y + 0.2, z - 0.045), 0.045, white, scale=(1.5, 0.8, 0.7), rot=(0, sg * 0.3, yaw))
    sph(W(x, y + 0.237, z - 0.1), 0.042, mat((0.45, 0.06, 0.06)), scale=(1.4, 0.5, 0.75), rot=(0, 0, yaw))  # laughing mouth
    tipdir = (UP * 0.8 - f * 0.45 + s * 0.3).normalized()
    hb = W(x, y - 0.02, z + 0.13)
    cone(hb + tipdir * 0.16, 0.18, 0.035, 0.34, red, direction=tipdir)
    torus(hb, 0.175, 0.05, white, normal=(UP - f * 0.2))
    sph(hb + tipdir * 0.35, 0.06, white)
    head = adopt(bh, W(0, 0, 1.25), "head")
    return {"root": adopt(b_all, Vector(loc), "santa"), "headg": head, "f": f, "side": s, "yaw": yaw}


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


def text3d(body, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.025):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth = body, size, extrude, 0.006
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(m)
    o = bpy.data.objects.new("txt", cu)
    scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return o


def chain(pts, r, m):
    for a, b in zip(pts, pts[1:]):
        capsule(a, b, r, m)


def hp(W, hc, hr, x, z, out=0.0):
    """A point on the front of a head of radius hr centred at (local) hc."""
    y = math.sqrt(max(hr * hr - x * x - z * z, 0.0)) + out
    return W(hc[0] + x, hc[1] + y, hc[2] + z)


BROWS = {"guilty": (0.52, 0.38), "smile": (0.42, 0.40), "jolly": (0.56, 0.48), "glum": (0.54, 0.36), "neutral": (0.42, 0.42)}
TS = [i / 3 - 1 for i in range(7)]  # -1..1


def adult_face(W, hc, hr, mood, skin, yaw, brow_col, mouth=True):
    ex, ez = 0.34 * hr, 0.14 * hr
    dark = mat(BLACK)
    for sg in (-1, 1):
        if mood == "jolly":  # eyes squeezed shut with laughing
            chain([hp(W, hc, hr, sg * ex + t * 0.13 * hr, ez + 0.07 * hr * (1 - t * t), 0.004) for t in TS], 0.05 * hr, dark)
        else:
            sph(hp(W, hc, hr, sg * ex, ez, -0.006), 0.11 * hr, dark, scale=(1, 0.6, 1.25), rot=(0, 0, yaw))
        bi, bo = BROWS.get(mood, BROWS["neutral"])
        if mood == "uneasy":
            bi, bo = (0.44, 0.42) if sg < 0 else (0.46, 0.62)
        arch = 0.06 * hr if mood == "jolly" else 0.0
        chain([hp(W, hc, hr, sg * 0.14 * hr, bi * hr, 0.006), hp(W, hc, hr, sg * 0.33 * hr, (bi + bo) / 2 * hr + arch, 0.008),
               hp(W, hc, hr, sg * 0.52 * hr, bo * hr, 0.004)], 0.05 * hr, mat(brow_col))
        sph(hp(W, hc, hr, sg * 0.56 * hr, -0.1 * hr, -0.04 * hr), 0.18 * hr, mat(CHEEK), scale=(1, 0.5, 0.8), rot=(0, 0, yaw))
    sph(hp(W, hc, hr, 0, -0.04 * hr, -0.06 * hr), 0.18 * hr, mat(tuple(min(1.0, c * 1.04) for c in skin)))
    if not mouth:
        return
    zm, lip = -0.44 * hr, mat((0.4, 0.08, 0.07))
    if mood == "smile":
        chain([hp(W, hc, hr, t * 0.3 * hr, zm + 0.13 * hr * t * t, 0.002) for t in TS], 0.045 * hr, lip)
    elif mood == "guilty":  # a small, lopsided smile
        chain([hp(W, hc, hr, t * 0.22 * hr, zm + 0.07 * hr * t * t + 0.03 * hr * t, 0.002) for t in TS], 0.045 * hr, lip)
    elif mood == "glum":
        chain([hp(W, hc, hr, t * 0.24 * hr, zm + 0.04 * hr - 0.09 * hr * t * t, 0.002) for t in TS], 0.045 * hr, lip)
    elif mood == "uneasy":
        chain([hp(W, hc, hr, t * 0.28 * hr, zm + 0.05 * hr * math.sin(t * math.pi * 1.5), 0.002) for t in TS], 0.045 * hr, lip)
    elif mood == "neutral":
        chain([hp(W, hc, hr, t * 0.18 * hr, zm, 0.002) for t in TS], 0.045 * hr, lip)
    else:  # open, laughing
        sph(hp(W, hc, hr, 0, zm, -0.03 * hr), 0.2 * hr, lip, scale=(1.3, 0.45, 0.75), rot=(0, 0, yaw))


def glasses(W, hc, hr, f):
    """Round glasses: the manager wears them in every scene, so viewers know him again."""
    fm = mat((0.18, 0.1, 0.06))
    ex, ez = 0.34 * hr, 0.14 * hr
    for sg in (-1, 1):
        torus(hp(W, hc, hr, sg * ex, ez, 0.05 * hr), 0.22 * hr, 0.03 * hr, fm, normal=f)
        capsule(hp(W, hc, hr, sg * (ex + 0.22 * hr), ez, 0.03 * hr), W(hc[0] + sg * 0.95 * hr, hc[1] - 0.1 * hr, hc[2] + ez), 0.025 * hr, fm)
    capsule(hp(W, hc, hr, -ex + 0.22 * hr, ez + 0.03 * hr, 0.07 * hr), hp(W, hc, hr, ex - 0.22 * hr, ez + 0.03 * hr, 0.07 * hr), 0.025 * hr, fm)


ADULT_POSES = {  # hand position per side sg (+1 right), local metres (side, forward, up)
    "stand": lambda sg: (sg * 0.3, 0.03, 0.6),
    "pockets": lambda sg: (sg * 0.27, 0.08, 0.74),
    "hug": lambda sg: (sg * 0.17, 0.34, 0.84),
    "phone": lambda sg: (sg * 0.07, 0.34, 1.08),
    "talk": lambda sg: (0.34, 0.3, 1.02) if sg > 0 else (-0.3, 0.03, 0.6),
    "wave": lambda sg: (0.42, 0.06, 1.6) if sg > 0 else (-0.3, 0.03, 0.6),
    "chin": lambda sg: (0.03, 0.2, 1.21) if sg > 0 else (-0.22, 0.42, 1.03),
    "desk": lambda sg: (sg * 0.2, 0.42, 0.84),
    "mic": lambda sg: (0.1, 0.52, 1.2) if sg > 0 else (-0.3, 0.03, 0.6),
    "bag": lambda sg: (0.34, 0.04, 0.58) if sg > 0 else (-0.3, 0.03, 0.6),
    "walk": lambda sg: (sg * 0.31, 0.16 * sg, 0.62),
}


def adult(loc, look_at, top, *, bottom=(0.2, 0.2, 0.25), skin=SKINS[0], hair="short", hair_col=HAIRS[0], pose="stand",
          mood="smile", hat=None, hat_col=WHITE, pom=None, scarf=None, specs=False, coat=False, apron=None, tie=None,
          seated=False, walk=False, k=1.0, gloves=None):
    """A stylised clay adult about 1.7 m tall (times k). Returns hands, head and axes for props."""
    b_all = snap()
    yaw = face_to(loc, look_at)
    Wb, f, side = frame(loc, yaw)
    W = lambda x, y, z: Wb(x * k, y * k, z * k)  # noqa: E731
    top_m, bot_m, skin_m = mat(top), mat(bottom), mat(skin)
    for sg in (-1, 1):
        hip = W(sg * 0.1, 0, 0.52)
        if seated:
            knee, ankle = W(sg * 0.11, 0.42, 0.52), W(sg * 0.12, 0.45, 0.09)
            capsule(hip, knee, 0.075 * k, bot_m)
            capsule(knee, ankle, 0.068 * k, bot_m)
        else:
            ankle = W(sg * 0.11, -0.13 * sg if walk else 0.0, 0.09)
            capsule(hip, ankle, 0.072 * k, bot_m)
        sph(ankle + f * 0.05 * k - UP * 0.04 * k, 0.075 * k, mat((0.12, 0.08, 0.06)), scale=(0.9, 1.6, 0.6), rot=(0, 0, yaw))

    def front(z):  # torso front surface (local y) at height z
        return 0.2 * math.sqrt(max(0.0, 1 - ((z - 0.87) / 0.345) ** 2))

    sph(W(0, 0, 0.87), 0.25 * k, top_m, scale=(1, 0.8, 1.38), rot=(0, 0, yaw))
    if coat:
        cone(W(0, 0, 0.62), 0.3 * k, 0.22 * k, 0.42 * k, top_m, bev=0.03)
        for zz in (0.72, 0.9, 1.06):
            sph(W(0, front(zz) + 0.005, zz), 0.022 * k, mat(tuple(c * 0.5 for c in top)))
    if apron:
        sph(W(0, 0.07, 0.82), 0.24 * k, mat(apron), scale=(0.92, 0.62, 1.2), rot=(0, 0, yaw))
    if tie:
        sph(W(0, front(1.08) - 0.03, 1.08), 0.075 * k, mat(WHITE), scale=(0.8, 0.4, 1.35), rot=(0, 0, yaw))
        capsule(W(0, front(1.08) + 0.01, 1.1), W(0, front(0.86) + 0.012, 0.84), 0.024 * k, mat(tie))
        for sg in (-1, 1):
            sph(W(sg * 0.09, front(1.0) - 0.01, 1.0), 0.075 * k, mat(tuple(c * 0.75 for c in top)),
                scale=(0.6, 0.3, 1.6), rot=(0, sg * 0.35, yaw))
    hands, arms = {}, {}
    for sg in (-1, 1):
        b = snap()
        sh = W(sg * 0.22, 0, 1.1)
        hand = W(*ADULT_POSES[pose](sg))
        mid = (sh + hand) / 2 + side * sg * 0.07 * k - UP * 0.04 * k
        if pose == "chin" and sg > 0:
            mid = W(0.17, 0.4, 1.02)
        capsule(sh, mid, 0.062 * k, top_m)
        capsule(mid, hand, 0.058 * k, top_m)
        sph(hand, 0.064 * k, mat(gloves) if gloves else skin_m)
        hands[sg] = hand
        arms[sg] = adopt(b, sh, "arm")
    if scarf:
        torus(W(0, 0, 1.22), 0.15 * k, 0.055 * k, mat(scarf), scale=(1, 0.92, 1))
        capsule(W(0.07, 0.13, 1.18), W(0.1, 0.17, 0.95), 0.045 * k, mat(scarf))
    bh = snap()
    hr = 0.19 * k
    hc = (0, 0.01 * k, 1.42 * k)
    sph(Wb(*hc), hr, skin_m, scale=(1, 0.96, 1.04), rot=(0, 0, yaw))
    for sg in (-1, 1):
        sph(Wb(sg * hr * 0.97, hc[1], hc[2] - 0.02 * k), 0.045 * k, skin_m, scale=(0.5, 1, 1.1), rot=(0, 0, yaw))
    adult_face(Wb, hc, hr, mood, skin, yaw, hair_col)
    if specs:
        glasses(Wb, hc, hr, f)
    L = lambda x, y, z: Wb(hc[0] + x * k, hc[1] + y * k, hc[2] + z * k)  # noqa: E731
    hm = mat(hair_col)
    if hat == "beanie":
        sph(L(0, -0.06, 0.1), hr * 1.03, mat(hat_col), scale=(1, 1, 0.75))
        torus(L(0, -0.02, 0.12), 0.175 * k, 0.04 * k, mat(hat_col))
        if pom:
            sph(L(0, -0.06, 0.26), 0.06 * k, mat(pom))
    else:
        if hair != "bald":
            sph(L(0, -0.05, 0.05), hr * 0.99, hm, scale=(1.03, 1.03, 0.92))
            sph(L(0.04 if hair == "side" else 0, 0.11, 0.12), 0.085 * k, hm, scale=(1.8, 0.6, 0.55),
                rot=(0, 0.25 if hair == "side" else 0, yaw))
        if hair == "bob":
            for sg in (-1, 1):
                sph(L(sg * 0.16, -0.02, -0.05), 0.1 * k, hm, scale=(0.6, 1.1, 1.3), rot=(0, 0, yaw))
        if hair == "bun":
            sph(L(0, -0.1, 0.17), 0.08 * k, hm)
        if hat == "cap":  # the shop's white paper cap
            rbox(L(0, -0.01, 0.2), (0.22 * k, 0.2 * k, 0.08 * k), mat(WHITE), bev=0.03, rot=(0, 0, yaw))
    if hat == "habit":  # a nun's white coif and black veil, open at the face
        sph(L(0, -0.07, 0.02), hr * 1.12, mat(WHITE), scale=(1.05, 1.0, 1.08))
        sph(L(0, -0.12, 0.04), hr * 1.18, mat((0.07, 0.07, 0.09)), scale=(1.06, 1.0, 1.1))
        cone(L(0, -0.12, -0.2), 0.2 * k, 0.17 * k, 0.4 * k, mat((0.07, 0.07, 0.09)), bev=0.03)
        torus(L(0, 0.02, -0.2), 0.14 * k, 0.035 * k, mat(WHITE), scale=(1, 0.9, 1))
    head = adopt(bh, W(0, 0, 1.24), "head")
    root = adopt(b_all, Vector(loc), "person")
    d = {"hands": hands, "f": f, "side": side, "head": Wb(*hc), "hr": hr, "yaw": yaw, "root": root, "headg": head, "arms": arms}
    PEOPLE.append(d)
    return d


def bag(loc, yaw, k=1.0):
    """A white paper carrier bag with a red band."""
    loc = Vector(loc)
    rbox(loc, (0.26 * k, 0.14 * k, 0.3 * k), mat(WHITE), bev=0.02, rot=(0, 0, yaw))
    rbox(loc + UP * 0.04 * k, (0.27 * k, 0.15 * k, 0.07 * k), mat(RED), bev=0.01, rot=(0, 0, yaw))
    torus(loc + UP * 0.17 * k, 0.07 * k, 0.008 * k, mat(WHITE), normal=Vector((math.sin(yaw), -math.cos(yaw), 0)))


def props(p, what):
    h, f = p["hands"], p["f"]
    if what == "bucket":
        bucket((h[1] + h[-1]) / 2 - UP * 0.04, 0.13, 0.17)
    elif what == "bag":
        bag(h[1] - UP * 0.2, p["yaw"])
    elif what == "phone":
        mid = (h[1] + h[-1]) / 2 + UP * 0.05
        rbox(mid, (0.08, 0.014, 0.15), mat((0.08, 0.08, 0.1)), bev=0.01, rot=(0.5, 0, p["yaw"]))
        rbox(mid - f * 0.01, (0.07, 0.01, 0.13), mat((0.55, 0.75, 1.0), emit=2.0), bev=0.005, rot=(0.5, 0, p["yaw"]))


# ---------------------------------------------------------------- street, shop, studio
def street(night=True, x0=-7.0, n=24):
    rbox((0, -3.0, -0.06), (40, 6.0, 0.12), mat((0.1, 0.11, 0.14) if night else (0.24, 0.24, 0.27)), bev=0.01)
    rng = random.Random(11)
    for i in range(n):
        for j in range(5):
            t = 0.92 + 0.08 * rng.random()
            base = ((0.5, 0.5, 0.5) if args.engine == "cycles" else (0.2, 0.21, 0.24)) if night else (0.66, 0.64, 0.62)
            rbox((x0 + i * 0.6, 0.25 + j * 0.6, 0.05), (0.58, 0.58, 0.12), mat(tuple(c * t for c in base)), bev=0.02)
    rbox((0, -0.08, 0.06), (40, 0.2, 0.16), mat((0.62, 0.6, 0.58)), bev=0.04)


def shop(cx, yf, width=4.4, night=True, festive=False, props=True):
    x0, x1 = cx - width / 2, cx + width / 2
    wall, alu = mat((0.93, 0.9, 0.84)), mat((0.62, 0.62, 0.6))
    dx = x1 - 1.3  # divider between the shop window and the open door
    rbox((x0 + 0.15, yf, 1.5), (0.3, 0.3, 3.0), wall)
    rbox((x1 - 0.15, yf, 1.5), (0.3, 0.3, 3.0), wall)
    rbox((cx, yf, 2.78), (width, 0.32, 0.5), wall)
    rbox(((x0 + dx) / 2, yf, 0.22), (dx - x0, 0.34, 0.44), mat(RED))
    rbox((dx, yf, 1.4), (0.12, 0.14, 2.6), alu, bev=0.02)
    rbox(((x0 + dx) / 2, yf - 0.02, 0.47), (dx - x0 - 0.3, 0.12, 0.08), alu, bev=0.02)
    inner = mat((0.8, 0.78, 0.72))
    rbox((cx, yf + 1.3, 0.02), (width - 0.3, 2.6, 0.04), mat((0.88, 0.84, 0.76)), bev=0.01)
    rbox((cx, yf + 2.6, 1.5), (width, 0.12, 3.0), inner)
    for xx in (x0 + 0.1, x1 - 0.1):
        rbox((xx, yf + 1.3, 1.5), (0.12, 2.6, 3.0), inner)
    rbox((cx, yf + 1.3, 3.0), (width, 2.6, 0.1), inner)
    for xx in (cx - 1.0, cx + 1.0):
        capsule((xx - 0.5, yf + 1.4, 2.9), (xx + 0.5, yf + 1.4, 2.9), 0.035, mat((1, 1, 0.95), emit=2))
    rbox((cx - 0.4, yf + 2.52, 2.2), (2.2, 0.05, 0.6), mat((0.98, 0.95, 0.85), emit=0.6))
    for kk in range(4):  # pictures of chicken on the menu board
        lumpy(sph((cx - 1.15 + kk * 0.5, yf + 2.47, 2.2), 0.12, mat(CRUST), scale=(1.3, 0.5, 1)), 0.02, 400 + kk)
    c0, c1 = x0 + 0.5, dx - 0.2
    rbox(((c0 + c1) / 2, yf + 0.78, 1.0), (c1 - c0 + 0.1, 0.62, 0.08), mat((0.9, 0.88, 0.82)), bev=0.03)
    rbox(((c0 + c1) / 2, yf + 0.82, 0.5), (c1 - c0, 0.5, 0.92), mat(WHITE), bev=0.02)
    n = int((c1 - c0) / 0.2)
    for kk in range(n):
        rbox((c0 + 0.1 + kk * (c1 - c0 - 0.2) / (n - 1), yf + 0.55, 0.5), (0.2, 0.05, 0.9), mat(RED if kk % 2 else WHITE), bev=0.01)
    if props:
        rbox((c0 + 0.45, yf + 0.85, 1.22), (0.7, 0.4, 0.36), mat((1, 0.8, 0.5), emit=1.2), bev=0.03)
        rbox((c1 - 0.25, yf + 0.88, 1.16), (0.3, 0.3, 0.24), mat((0.3, 0.3, 0.32)), bev=0.03)
        bucket((c1 - 0.75, yf + 0.8, 1.12), 0.11, 0.15)
    area((cx, yf + 1.3, 2.8), (cx, yf + 1.3, 0), 2.5, 130 if night else 200, (1, 0.86, 0.66))
    # awning: red and white stripes with a scalloped edge
    a = math.atan2(0.5, 1.1)
    n = int(width / 0.3) + 1
    for kk in range(n):
        xx = x0 + 0.15 + kk * (width - 0.3) / (n - 1)
        cm = mat(RED if kk % 2 else WHITE)
        rbox((xx, yf - 0.55, 2.5), (width / n + 0.01, 1.2, 0.05), cm, bev=0.02, rot=(a, 0, 0))
        sph((xx, yf - 1.12, 2.22), width / n * 0.55, cm, scale=(1, 0.35, 0.8))
    rbox((cx, yf - 0.1, 3.38), (3.2, 0.28, 0.62), mat((1, 0.97, 0.9), emit=1.4 if night else 1.1), bev=0.06)
    text3d("FRIED CHICKEN", (cx, yf - 0.25, 3.35), 0.36, mat((0.9, 0.08, 0.05), emit=2.5))
    if festive:
        cols = [(1, 0.25, 0.15), (1, 0.85, 0.3), (0.3, 1, 0.4), (0.35, 0.55, 1)]
        for kk in range(int(width / 0.14)):
            sph((x0 + 0.07 + kk * 0.14, yf - 1.17, 2.1 + 0.03 * math.sin(kk)), 0.032, mat(cols[kk % 4], emit=10))
        for kk in range(int(3.2 / 0.14)):
            sph((cx - 1.55 + kk * 0.14, yf - 0.27, 3.03), 0.028, mat(cols[(kk + 1) % 4], emit=10))
        for xx in (x0 + 0.02, x1 - 0.02):
            for kk in range(14):
                sph((xx, yf - 0.18, 0.4 + kk * 0.13), 0.028, mat(cols[kk % 4], emit=10))
    return x0, x1, dx


def pole(x, y, h=7.0, lamp=False):
    wood = mat((0.42, 0.36, 0.3))
    capsule((x, y, 0), (x, y, h), 0.11, wood)
    rbox((x, y, h - 0.6), (1.4, 0.12, 0.12), wood, bev=0.03)
    cone((x + 0.35, y + 0.15, h - 1.3), 0.2, 0.2, 0.5, mat((0.5, 0.52, 0.5)), bev=0.04)
    tops = [(x - 0.6, y, h - 0.48), (x, y, h - 0.48), (x + 0.6, y, h - 0.48)]
    for t in tops:
        sph(t, 0.05, mat(WHITE))
    if lamp:
        capsule((x, y, h - 2.0), (x, y - 1.0, h - 1.85), 0.04, mat((0.3, 0.3, 0.32)))
        sph((x, y - 1.1, h - 1.9), 0.16, mat((0.85, 0.92, 1.0), emit=6), scale=(1.3, 1.3, 0.5))
        area((x, y - 1.1, h - 2.05), (x, y - 1.1, 0), 0.5, 900, (0.7, 0.82, 1.0))
    return tops


def wire(a, b, sag, m, n=24):
    a, b = Vector(a), Vector(b)
    pts = []
    for kk in range(n + 1):
        t = kk / n
        p = a.lerp(b, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    chain(pts, 0.012, m)


def tree(x, y, s=1.0):
    fir = mat((0.1, 0.42, 0.18))
    cone((x, y, 0.3 * s), 0.25 * s, 0.28 * s, 0.4 * s, mat((0.75, 0.2, 0.1)), bev=0.03)
    for k in range(3):
        cone((x, y, (0.8 + 0.45 * k) * s), (0.62 - 0.16 * k) * s, 0.1 * s, 0.7 * s, fir, bev=0.04)
    rng = random.Random(int(x * 100))
    cols = [(1, 0.25, 0.15), (1, 0.85, 0.3), (0.3, 1, 0.4), (0.35, 0.55, 1)]
    for k in range(28):
        zz = rng.uniform(0.6, 1.85)
        rr = ((2.0 - zz) * 0.38 + 0.08) * s
        a = rng.uniform(0, math.tau)
        sph((x + rr * math.cos(a), y + rr * math.sin(a), zz * s), 0.035 * s,
            mat(cols[k % 4], emit=8) if k % 2 else mat(SEVENTIES[k % 8]))
    sph((x, y, 2.2 * s), 0.1 * s, mat((1.0, 0.85, 0.3), emit=6), scale=(1, 0.6, 1))


def studio_lamp(base, target, energy, col=(1, 0.85, 0.62), h=2.3):
    lm = mat((0.15, 0.15, 0.16))
    b = Vector((base[0], base[1], 0))
    capsule(b + UP * 0.35, b + UP * h, 0.03, lm)
    for kk in range(3):
        a = kk * math.tau / 3
        capsule(b + UP * 0.35, b + Vector((0.4 * math.cos(a), 0.4 * math.sin(a), 0.02)), 0.022, lm)
    head = b + UP * (h + 0.15)
    d = (Vector(target) - head).normalized()
    cone(head, 0.2, 0.2, 0.36, lm, direction=d, bev=0.03)
    cone(head + d * 0.19, 0.17, 0.17, 0.02, mat(col, emit=10), direction=d, bev=0.005)
    area(head + d * 0.3, target, 0.4, energy, col)


# ---------------------------------------------------------------- scenes
def scene_a(manager=True, walkers=True, festive=False, mood="glum", pose="chin"):
    """1970, night: the new shop in Nagoya, lit and nearly empty; the manager waits; nobody looks in."""
    world((0.02, 0.03, 0.07), 1.0)
    street(night=True)
    YF = 2.85
    shop(0.0, YF, night=True, festive=festive)
    rbox((-4.3, YF + 0.9, 2.0), (4.0, 2.0, 4.0), mat((0.42, 0.42, 0.45)))
    for kk in range(24):
        rbox((-4.0, YF - 0.12, 0.15 + kk * 0.1), (3.0, 0.07, 0.08), mat((0.56, 0.57, 0.6)), bev=0.03)
    rbox((4.5, YF + 0.9, 1.6), (4.4, 2.0, 3.2), mat((0.36, 0.22, 0.12)))
    rbox((4.5, YF + 0.5, 3.4), (4.8, 2.8, 0.18), mat((0.16, 0.17, 0.2)), rot=(0.35, 0, 0))
    rbox((3.9, YF - 0.12, 1.5), (1.4, 0.06, 1.0), mat((1.0, 0.82, 0.55), emit=1.5), bev=0.01)
    wood = mat((0.25, 0.15, 0.08))
    for kk in range(1, 4):
        rbox((3.2 + kk * 0.35, YF - 0.16, 1.5), (0.03, 0.03, 1.0), wood)
    rbox((3.9, YF - 0.16, 1.5), (1.4, 0.03, 0.03), wood)
    tops = pole(1.9, -0.3, lamp=True)
    wm = mat(BLACK)
    for t in tops:
        wire(t, (t[0] - 12, t[1] + 0.6, t[2] + 0.3), 1.1, wm)
        wire(t, (t[0] + 9, t[1] - 0.4, t[2] - 0.2), 0.9, wm)
    wire(tops[0], (-1.6, YF, 3.0), 0.4, wm)
    wet = mat((0.03, 0.035, 0.05), rough=0.04)
    for (x, y, sx, sy) in ((-0.3, 0.85, 0.8, 0.3), (0.35, 1.9, 0.45, 0.16), (-1.0, 1.8, 0.4, 0.15)):
        sph((x, y, 0.115 if y > 0 else 0.0), 1.0, wet, scale=(sx, sy, 0.006))
    # the manager, alone behind the counter, chin in his hand
    mgr = None
    if manager:
        mgr = adult((-0.65, YF + 1.2, 0), (-0.4, -2, 1.3), WHITE, hair="side", pose=pose, mood=mood, hat="cap",
                    specs=True, apron=RED)
    out = {"YF": YF, "mgr": mgr}
    if not walkers:
        lights_a(YF)
        camera((-0.15, -0.05, 0.8), (-0.45, YF + 1.1, 1.75), 32, focus=4.1, fstop=4.0)
        return out
    # passers-by, eyes on the way ahead
    p = adult((-0.95, 1.05, 0.11), (3, 1.05, 1.3), (0.12, 0.16, 0.32), bottom=(0.15, 0.15, 0.18), hair_col=HAIRS[2],
              pose="walk", walk=True, mood="neutral", coat=True)
    hnd = p["hands"][1]
    torus(hnd, 0.035, 0.01, mat((0.3, 0.15, 0.08)), normal=p["side"])
    cone(hnd - UP * 0.42, 0.05, 0.012, 0.72, mat((0.1, 0.1, 0.14)), direction=-UP, bev=0.01)
    w2 = adult((0.55, 1.45, 0.11), (-3, 1.4, 1.3), (0.38, 0.28, 0.2), skin=SKINS[2], hair="bob", hair_col=HAIRS[1],
               pose="walk", walk=True, mood="smile", coat=True, scarf=(0.6, 0.15, 0.2))
    w3 = adult((1.15, 1.75, 0.11), (-3, 1.7, 1.3), (0.24, 0.3, 0.24), skin=SKINS[1], hair_col=HAIRS[0],
               pose="pockets", walk=True, mood="smile", coat=True)
    turn(w2["headg"], (UP, -0.6))  # the couple talk to each other, not to the shop or the camera
    turn(w3["headg"], (UP, 0.55))
    lights_a(YF)
    camera((-0.15, -0.05, 0.8), (-0.45, YF + 1.1, 1.75), 32, focus=4.1, fstop=4.0)
    return out


def lights_a(YF):
    area((-3.5, -4.0, 6.0), (0, 2, 0), 6.0, 160 if args.engine == "cycles" else 70, (0.55, 0.65, 1.0))
    area((-0.6, YF - 0.4, 2.2), (-0.6, YF - 2.2, 0), 2.0, 60, (1, 0.8, 0.55))
    area((-0.65, YF + 0.3, 1.6), (-0.65, YF + 1.2, 1.4), 0.6, 25, (1, 0.9, 0.8))  # small fill on his face


def scene_c():
    """A 1970s TV studio: the manager, in a suit, is asked about Christmas in the West."""
    world((0.02, 0.018, 0.015), 1.0)
    rbox((0, 1.5, -0.05), (12, 10, 0.1), mat((0.28, 0.18, 0.12)), bev=0.01)
    for kk in range(15):
        a = -1.05 + kk * 0.15
        col = (0.88, 0.48, 0.12) if kk % 2 else (0.66, 0.32, 0.1)
        rbox((3.0 * math.sin(a), 1.4 + 3.0 * math.cos(a), 1.7), (0.47, 0.12, 3.4), mat(col), bev=0.04, rot=(0, 0, -a))
    for r, c in ((0.75, (0.95, 0.75, 0.2)), (0.55, (0.95, 0.9, 0.75)), (0.35, (0.95, 0.75, 0.2))):
        torus((0.2, 4.28, 2.15), r, 0.06, mat(c), normal=(0, 1, 0))
    desk = mat((0.55, 0.32, 0.15))
    rbox((0.25, 2.45, 0.4), (1.7, 0.75, 0.8), desk, bev=0.06)
    rbox((0.25, 2.45, 0.83), (1.85, 0.85, 0.06), mat((0.7, 0.44, 0.22)), bev=0.03)
    rbox((0.25, 2.06, 0.5), (1.4, 0.04, 0.12), mat((0.9, 0.55, 0.12)), bev=0.02)
    cone((-0.3, 2.3, 0.92), 0.035, 0.04, 0.12, mat((0.75, 0.88, 0.95), rough=0.05), bev=0.006)
    rbox((0.05, 2.35, 0.865), (0.3, 0.22, 0.01), mat(WHITE), bev=0.003, rot=(0, 0, 0.2))
    leather = mat((0.25, 0.12, 0.06))
    rbox((0.35, 3.25, 0.95), (0.62, 0.14, 1.0), leather, bev=0.06)
    p = adult((0.35, 2.95, 0), (-0.55, 0.6, 1.2), (0.42, 0.26, 0.14), bottom=(0.38, 0.23, 0.12), hair="side",
              pose="desk", mood="uneasy", specs=True, tie=(0.9, 0.5, 0.1), seated=True)
    head, hr = p["head"], p["hr"]
    b0 = snap()
    sph(head + p["side"] * 0.85 * hr + UP * 0.45 * hr + p["f"] * 0.35 * hr, 0.13 * hr, mat((0.6, 0.85, 1.0), rough=0.05),
        scale=(1, 0.8, 1.5))  # a bead of sweat
    grab(b0, p["headg"])
    # the reporter: a 1970s man in a tan jacket and wide tie, beside the desk, seen three-quarters
    r = adult((-0.85, 3.05, 0), (0.35, 2.1, 1.42), (0.62, 0.45, 0.22), bottom=(0.3, 0.22, 0.14), skin=SKINS[1],
              hair="bob", hair_col=HAIRS[1], pose="mic", mood="smile", coat=True, tie=(0.7, 0.18, 0.08))
    hand = r["hands"][1]
    d = (head - hand).normalized()
    b0 = snap()
    capsule(hand, hand + d * 0.16, 0.017, mat((0.12, 0.12, 0.13)))
    sph(hand + d * 0.21, 0.042, mat((0.62, 0.62, 0.64)))
    grab(b0, r["arms"][1])
    # the studio camera, close in the foreground
    gm, dm = mat((0.58, 0.55, 0.5)), mat((0.12, 0.12, 0.13))
    b = Vector((0.5, 0.4, 0))
    W, f, side = frame(b, face_to(b, (0.35, 2.9, 0)))
    capsule(W(0, 0, 0.18), W(0, 0, 1.08), 0.09, gm)
    for kk in range(3):
        a = kk * math.tau / 3 + 0.4
        foot = b + Vector((0.5 * math.cos(a), 0.5 * math.sin(a), 0.07))
        capsule(W(0, 0, 0.18), foot, 0.04, gm)
        sph(foot, 0.07, dm)
    yaw = face_to(b, (0.35, 2.9, 0))
    rbox(W(0, 0, 1.32), (0.5, 0.78, 0.5), gm, bev=0.08, rot=(0, 0, yaw))
    rbox(W(0, -0.08, 1.66), (0.42, 0.46, 0.2), dm, bev=0.05, rot=(0, 0, yaw))
    cone(W(0, 0.5, 1.32), 0.16, 0.14, 0.32, dm, direction=f, bev=0.02)
    sph(W(0, 0.66, 1.32), 0.11, mat((0.2, 0.25, 0.35), rough=0.05), scale=(1, 0.4, 1), rot=(0, 0, yaw))
    sph(W(0.14, 0.4, 1.58), 0.03, mat((1, 0.1, 0.05), emit=12))
    for sg in (-1, 1):
        capsule(W(sg * 0.22, -0.38, 1.25), W(sg * 0.34, -0.72, 1.12), 0.028, gm)
    cable = mat((0.05, 0.05, 0.05))
    for (cx, cy) in ((-0.55, 0.3), (-0.1, -0.15)):
        for j in range(4):
            torus((cx, cy, 0.015 + 0.02 * j), 0.24 - 0.015 * j, 0.012, cable)
    studio_lamp((-1.9, 0.9), (0.2, 2.6, 1.1), 260)
    studio_lamp((2.2, 1.7), (0.2, 2.6, 1.1), 110, h=2.0)
    studio_lamp((1.7, 3.6), (0.2, 2.4, 1.3), 140, (1, 0.75, 0.45), h=2.6)
    lm = mat((0.15, 0.15, 0.16))
    for x in (-1.5, 0.0, 1.5):
        capsule((x, -1.0, 3.6), (x, 4.0, 3.6), 0.03, lm)
        cone((x, 1.8, 3.35), 0.13, 0.13, 0.3, lm, direction=UP)
    area((0.0, -1.5, 3.0), (0.2, 2.5, 1.0), 3.0, 50, (1, 0.85, 0.7))
    camera((-0.75, -1.35, 1.2), (0.1, 2.6, 1.05), 36, focus=4.2, fstop=2.8)
    return {"mgr": p, "rep": r}


def scene_d(long=False):
    """Today, dusk: a long cheerful queue outside a fried-chicken shop with Christmas lights."""
    world((0.3, 0.27, 0.5), 0.7)
    street(night=False, x0=-16.0 if long else -7.0, n=40 if long else 24)
    YF = 2.85
    x0, x1, dx = shop(0.0, YF, night=False, festive=True)
    blocks = [(-4.6, 4.6, 7.0, (0.78, 0.74, 0.7)), (4.7, 4.6, 9.0, (0.6, 0.63, 0.7))]
    if long:
        blocks += [(-9.3, 4.6, 10.0, (0.7, 0.62, 0.58)), (-14.0, 4.6, 8.0, (0.66, 0.7, 0.72))]
    for (x, w, h, col) in blocks:
        rbox((x, YF + 1.0, h / 2), (w, 2.2, h), mat(col), bev=0.05)
        for row in range(int(h / 1.6)):
            for c in range(int(w / 1.1)):
                lit = (row * 3 + c) % 4 != 0
                rbox((x - w / 2 + 0.6 + c * 1.1, YF - 0.12, 1.2 + row * 1.6), (0.7, 0.06, 0.8),
                     mat((1.0, 0.82, 0.55), emit=1.8) if lit else mat((0.3, 0.33, 0.4)), bev=0.02)
    tree(-0.9, YF - 0.35, 1.15)
    coats = [(0.72, 0.52, 0.3), (0.75, 0.12, 0.1), (0.12, 0.18, 0.38), (0.15, 0.4, 0.22), (0.85, 0.65, 0.15),
             (0.5, 0.5, 0.52), (0.5, 0.1, 0.18), (0.9, 0.85, 0.72), (0.1, 0.45, 0.5), (0.9, 0.55, 0.6)]
    knits = [(0.8, 0.1, 0.08), (0.95, 0.93, 0.88), (0.2, 0.35, 0.7), (0.9, 0.7, 0.15), (0.2, 0.55, 0.3)]
    poses = ["bucket", "talk", "phone", "bag", "pockets", "bucket", "talk", "phone", "stand", "bucket", "pockets", "talk"]
    if long:
        poses += ["phone", "talk", "pockets", "bag", "stand", "talk", "phone", "pockets", "talk", "stand", "phone", "pockets"]
    door = (x1 - 0.72, YF - 0.3, 1.4)
    cam = (2.0, -0.5, 0.85)
    for i, what in enumerate(poses):
        x, y = 0.75 - i * 0.62, 2.0 + 0.12 * math.sin(i * 1.7)
        look = (cam[0], cam[1], 1.4) if what == "talk" else (door[0] + 2, door[1] - 0.3 + 0.2 * math.sin(i), 1.4)
        beanie = i % 2 == 0
        p = adult((x, y, 0.11), look, coats[i % 10], bottom=(0.2, 0.2, 0.26), skin=SKINS[i % 4],
                  hair=["short", "bob", "side", "bun"][i % 4], hair_col=HAIRS[i % 4],
                  pose="hug" if what == "bucket" else ("stand" if what == "stand" else what), mood="smile" if i % 3 else "open",
                  hat="beanie" if beanie else None, hat_col=knits[i % 5], pom=knits[(i + 2) % 5] if beanie else None,
                  scarf=knits[(i + 1) % 5] if i % 3 != 2 else None, coat=True, k=0.95 + 0.06 * ((i * 7) % 3) / 2)
        if what in ("bucket", "bag", "phone"):
            props(p, what)
    for (x, y, i) in ((-0.55, 1.55, 3), (-2.45, 1.6, 5)):
        kid((x, y, 0.11), door, i, pose="reach", girl=i % 2 == 1)
    p = adult((1.4, 0.95, 0.11), cam, (0.9, 0.85, 0.72), bottom=(0.25, 0.2, 0.2), skin=SKINS[1], hair="bob",
              hair_col=HAIRS[2], pose="hug", mood="open", hat="beanie", hat_col=knits[0], pom=knits[1], scarf=knits[3], coat=True)
    props(p, "bucket")
    kid((0.95, 0.7, 0.11), cam, 6, pose="cheer", girl=False)
    area((-6.0, -3.0, 3.0), (0, 2, 1), 4.0, 600, (1.0, 0.62, 0.38))
    area((1.0, -3.0, 5.0), (0, 2, 1), 5.0, 250, (0.7, 0.76, 1.0))
    camera(cam, (-0.5, 2.4, 1.6), 30, focus=2.0, fstop=4.0)
    return {"YF": YF, "woman": p}


# ---------------------------------------------------------------- set
def classroom():
    rng = random.Random(3)
    for i in range(36):  # floorboards
        tone = 0.9 + 0.1 * rng.random()
        rbox((-4 + i * 0.23, 1.0, -0.04), (0.22, 8, 0.08), mat((0.6 * tone, 0.36 * tone, 0.18 * tone)), bev=0.012)
    wall = mat((0.95, 0.86, 0.66))
    rbox((0, 1.0, 3.3), (9, 6, 0.2), mat((0.6, 0.52, 0.42)), bev=0.02)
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


def scene_b():
    """1970s kindergarten party: the manager, as Santa, with a bucket of chicken; children cheer."""
    world((0.42, 0.36, 0.3), 0.3 if CLAY else 0.15)
    classroom()
    lanterns()
    SANTA = (0.3, 2.25, 0)
    sn = santa(SANTA, (0.25, -0.6, 1.0))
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
    area((1.0, 3.2, 2.8), (0.3, 2.0, 1.2), 1.5, 250 if CLAY else 200, spread=50)
    area((0.2, -1.2, 1.2), (0.3, 2.0, 1.1), 1.5, 60 if CLAY else 120)
    camera((0.25, -0.9, 0.95), (0.28, 2.25, 0.95), 44, focus=3.15, fstop=1.8)
    return {"santa": sn}


# ---------------------------------------------------------------- extra sets for the short
def turkey(c, k=1.0):
    """A roast turkey on a white platter (the Christmas dinner the West eats)."""
    c = Vector(c)
    cone(c + UP * 0.012 * k, 0.3 * k, 0.26 * k, 0.025 * k, mat(WHITE), bev=0.01)
    roast = mat((0.5, 0.22, 0.06))
    lumpy(sph(c + UP * 0.13 * k, 0.17 * k, roast, scale=(1.35, 1.0, 0.8)), 0.012 * k, 61)
    for sg in (-1, 1):
        base = c + Vector((0.12 * k, sg * 0.1 * k, 0.12 * k))
        tip = base + Vector((0.14 * k, sg * 0.04 * k, 0.05 * k))
        lumpy(sph((base + tip) / 2, 0.065 * k, roast, scale=(1.5, 1, 1)), 0.008 * k, 62 + sg)
        capsule(tip, tip + Vector((0.05 * k, 0, 0.01 * k)), 0.012 * k, mat(WHITE))
        sph(tip + Vector((0.06 * k, 0, 0.012 * k)), 0.026 * k, mat(WHITE), scale=(0.7, 1, 1))
    rng = random.Random(9)
    for kk in range(9):  # greens and cherry tomatoes round the platter
        a = kk * math.tau / 9 + 0.2
        col = (0.85, 0.12, 0.08) if kk % 3 == 0 else (0.25, 0.55, 0.18)
        sph(c + Vector((0.24 * k * math.cos(a), 0.21 * k * math.sin(a), 0.04 * k)), 0.035 * k * rng.uniform(0.8, 1.2), mat(col))


def bubble(c, toward, k=1.0):
    """A thought bubble with a small roast turkey in it. Returns the group, scaled from its centre."""
    b0 = snap()
    c, toward = Vector(c), Vector(toward)
    cloud = mat((0.97, 0.96, 0.94))
    rng = random.Random(5)
    for kk in range(9):
        a = kk * math.tau / 9
        off = Vector((math.cos(a) * 0.17, 0, math.sin(a) * 0.12)) * k
        sph(c + off, (0.09 + 0.03 * rng.random()) * k, cloud)
    sph(c, 0.19 * k, cloud, scale=(1.2, 0.5, 0.9))
    d = (toward - c).normalized()
    turkey(c + d * 0.12 * k - UP * 0.07 * k, 0.55 * k)
    for t, r in ((0.55, 0.04), (0.8, 0.028)):  # the trail of dots down to his head
        sph(c + Vector((0.12 * k, 0, -t * 0.42 * k)), r * k, cloud)
    return adopt(b0, c, "bubble")


def mini_tree(c, s):
    c = Vector(c)
    fir = mat((0.1, 0.42, 0.18))
    cone(c + UP * 0.05 * s, 0.06 * s, 0.07 * s, 0.1 * s, mat((0.75, 0.2, 0.1)), bev=0.01)
    for kk in range(3):
        cone(c + UP * (0.2 + 0.13 * kk) * s, (0.2 - 0.05 * kk) * s, 0.03 * s, 0.2 * s, fir, bev=0.015)
    cols = [(1, 0.25, 0.15), (1, 0.85, 0.3), (0.3, 1, 0.4), (0.35, 0.55, 1)]
    for kk in range(10):
        a, zz = kk * 2.4, 0.15 + 0.03 * kk
        rr = (0.5 - zz) * 0.38 * s
        sph(c + Vector((rr * math.cos(a), rr * math.sin(a), zz * s)), 0.014 * s, mat(cols[kk % 4], emit=8))
    sph(c + UP * 0.52 * s, 0.03 * s, mat((1, 0.85, 0.3), emit=6))


def counter_set():
    """Inside the shop, from behind the counter, decorated for Christmas: a turkey and a bucket."""
    world((0.4, 0.42, 0.5), 0.6)
    street(night=False)
    YF = 2.85
    shop(0.0, YF, night=False, festive=True, props=False)
    rbox((-4.3, YF + 0.9, 2.0), (4.0, 2.0, 4.0), mat((0.7, 0.68, 0.66)))
    rbox((4.5, YF + 0.9, 1.6), (4.4, 2.0, 3.2), mat((0.5, 0.33, 0.2)))
    cols = [(1, 0.25, 0.15), (1, 0.85, 0.3), (0.3, 1, 0.4), (0.35, 0.55, 1)]
    a, b = Vector((-2.0, YF + 0.25, 2.45)), Vector((0.8, YF + 0.25, 2.45))
    for kk in range(40):  # a garland along the top of the window, inside
        t = kk / 39
        p = a.lerp(b, t)
        p.z -= 0.12 * abs(math.sin(t * math.pi * 3))
        sph(p, 0.05, mat((0.12, 0.4, 0.16)))
        if kk % 2:
            sph(p - UP * 0.04 + Vector((0, 0.03, 0)), 0.02, mat(cols[kk % 4], emit=8))
    mini_tree((0.1, YF + 0.75, 1.04), 0.75)
    for kk in range(7):  # holly along the counter edge
        x = -1.6 + kk * 0.34
        for j in (-1, 1):
            sph((x + j * 0.03, YF + 1.06, 1.06), 0.03, mat((0.12, 0.4, 0.16)), scale=(1.6, 0.6, 0.5))
        sph((x, YF + 1.08, 1.07), 0.017, mat((0.85, 0.08, 0.06)))
    # under the counter, on the staff side: shelves of paper carrier bags ready for orders
    for z in (0.32, 0.68):
        rbox((-0.45, YF + 1.2, z - 0.02), (2.3, 0.3, 0.04), mat((0.55, 0.36, 0.2)), bev=0.01)
        for kk in range(7):
            bag((-1.35 + kk * 0.3, YF + 1.2, z + 0.15), 0.0, k=0.9)
    b0 = snap()
    turkey((-0.78, YF + 0.8, 1.045), 0.9)
    tk = adopt(b0, (-0.78, YF + 0.8, 1.045), "turkey")
    b0 = snap()
    bucket((-0.12, YF + 0.82, 1.045 + 0.08), 0.12, 0.16)
    bk = adopt(b0, (-0.12, YF + 0.82, 1.045), "bucket")
    area((-0.4, YF + 1.9, 2.7), (-0.45, YF + 0.8, 1.0), 2.0, 160, (1, 0.88, 0.7))
    area((-2.5, YF - 2.5, 3.0), (-0.4, YF + 0.8, 1.0), 4.0, 300, (0.85, 0.9, 1.0))
    camera((-0.45, YF + 1.85, 1.55), (-0.45, YF + 0.8, 1.1), 30, focus=1.15, fstop=2.8)
    return {"YF": YF, "turkey": tk, "bucket": bk}


def cu_set():
    """Years later: the manager close up, against warm out-of-focus Christmas lights."""
    world((0.03, 0.025, 0.02), 1.0)
    rbox((0, 2.0, -0.05), (10, 10, 0.1), mat((0.3, 0.2, 0.14)))
    rbox((0, 6.0, 2.0), (10, 0.2, 4.0), mat((0.28, 0.18, 0.12)))
    rng = random.Random(21)
    cols = [(1, 0.6, 0.25), (1, 0.82, 0.45), (1, 0.4, 0.3), (0.9, 0.75, 0.5)]
    for kk in range(40):
        sph((rng.uniform(-2.2, 2.2), rng.uniform(4.6, 5.8), rng.uniform(0.6, 2.6)), 0.04, mat(cols[kk % 4], emit=12))
    rbox((0.15, 3.3, 0.95), (0.62, 0.14, 1.0), mat((0.25, 0.12, 0.06)), bev=0.06)
    p = adult((0.15, 2.95, 0), (0.05, 0, 1.4), (0.42, 0.26, 0.14), bottom=(0.38, 0.23, 0.12), hair="side",
              pose="desk", mood="guilty", specs=True, tie=(0.9, 0.5, 0.1), seated=True)
    area((-1.4, 1.6, 2.2), (0.15, 2.95, 1.4), 1.2, 70, (1, 0.85, 0.65))
    area((1.4, 2.2, 1.7), (0.15, 2.95, 1.4), 1.0, 22, (0.85, 0.9, 1.0))
    area((0.6, 4.0, 2.3), (0.15, 2.95, 1.5), 0.8, 40, (1, 0.7, 0.4))
    camera((0.1, 1.55, 1.46), (0.15, 2.95, 1.42), 60, focus=1.4, fstop=1.6)
    return {"mgr": p}


FAIR, PINK = (0.97, 0.82, 0.72), (0.95, 0.76, 0.68)
BLOND, AUBURN = (0.78, 0.6, 0.3), (0.55, 0.22, 0.08)


def family(base, look, bucket_too=False, moods=("glum", "glum")):
    """A generic foreign family of three in 1970s clothes (no likeness): father, mother, son."""
    x, y = base
    dad = adult((x, y, 0.0), look, (0.45, 0.32, 0.18), bottom=(0.32, 0.25, 0.16), skin=FAIR, hair="side",
                hair_col=BLOND, pose="hug" if bucket_too else "stand", mood=moods[0], coat=True, k=1.05)
    mum = adult((x + 0.55, y + 0.35, 0.0), look, (0.2, 0.45, 0.42), bottom=(0.55, 0.35, 0.2), skin=PINK, hair="bob",
                hair_col=AUBURN, pose="stand" if bucket_too else "talk", mood=moods[1], scarf=(0.85, 0.55, 0.15), coat=True)
    son = kid((x + 0.45, y - 0.45, 0.0), look, 2, pose="cheer" if bucket_too else "reach", skin=FAIR, hair=BLOND,
              top=(0.85, 0.15, 0.12))
    if bucket_too:
        props(dad, "bucket")
    return dad, mum, son


def grocery_set():
    """A small 1970s Japanese grocery: full shelves, and one shelf where the turkeys should be, empty."""
    world((0.3, 0.28, 0.25), 0.5)
    rng = random.Random(31)
    for i in range(30):
        tone = 0.9 + 0.1 * rng.random()
        rbox((-3 + i * 0.25, 2.0, -0.04), (0.24, 8, 0.08), mat((0.55 * tone, 0.4 * tone, 0.26 * tone)), bev=0.012)
    wall = mat((0.92, 0.88, 0.76))
    rbox((0, 4.2, 1.6), (8, 0.2, 3.4), wall)
    rbox((2.15, 2.0, 1.6), (0.2, 8, 3.4), wall)
    rbox((0, 2.0, 3.25), (8, 8, 0.1), mat((0.6, 0.55, 0.45)))
    wood = mat((0.52, 0.32, 0.16))
    goods = [(0.9, 0.2, 0.1), (0.95, 0.75, 0.2), (0.2, 0.5, 0.75), (0.25, 0.6, 0.3), (0.95, 0.95, 0.9), (0.8, 0.45, 0.15)]
    rbox((1.95, 2.2, 1.1), (0.42, 3.2, 2.2), mat((0.42, 0.26, 0.13)))  # shelves along the right wall
    for z in (0.35, 0.8, 1.25, 1.7):
        rbox((1.72, 2.2, z), (0.46, 3.2, 0.05), wood, bev=0.01)
        yy = 0.7
        while yy < 3.7:
            empty = 1.55 < yy < 2.75 and z in (0.8, 1.25)
            w = rng.uniform(0.1, 0.18)
            if not empty:
                g = goods[rng.randrange(len(goods))]
                if rng.random() < 0.5:
                    capsule((1.72, yy, z + 0.03), (1.72, yy, z + 0.2), w * 0.45, mat(g))
                else:
                    rbox((1.72, yy, z + 0.13), (0.24, w, 0.22), mat(g), bev=0.01)
            yy += w + 0.03
    rbox((1.7, 2.1, 0.84), (0.2, 0.15, 0.01), mat(WHITE), bev=0.002, rot=(0, 0, 0.4))  # one scrap of paper, nothing else
    # back wall: a doorway with a noren curtain, a paper lantern
    rbox((-0.6, 4.08, 1.0), (1.2, 0.05, 2.0), mat((0.2, 0.15, 0.12)))
    for kk in range(3):
        rbox((-1.0 + kk * 0.4, 4.0, 1.7), (0.37, 0.02, 0.6), mat((0.12, 0.2, 0.45)), bev=0.005)
    capsule((0.8, 3.6, 2.6), (0.8, 3.6, 3.2), 0.006, mat(BLACK))
    sph((0.8, 3.6, 2.45), 0.18, mat((0.95, 0.3, 0.15), emit=1.5), scale=(1, 1, 1.25))
    rbox((-1.6, 2.6, 0.45), (0.9, 0.5, 0.9), wood, bev=0.03)  # a low counter with a scale
    cone((-1.7, 2.6, 1.0), 0.12, 0.12, 0.08, mat((0.85, 0.85, 0.82)), bev=0.01)
    dad, mum, son = family((0.4, 2.05), (1.75, 1.0, 1.4))
    area((-1.5, 0.0, 2.8), (0.6, 2.2, 1.2), 3.0, 260, (1, 0.88, 0.7))
    area((1.0, 1.5, 3.0), (1.0, 2.2, 0.5), 1.5, 90, (1, 0.92, 0.8))
    area((0.5, -1.0, 1.6), (0.6, 2.2, 1.3), 2.0, 40, (0.85, 0.9, 1.0))
    camera((1.3, -0.2, 1.5), (0.75, 2.3, 1.3), 30, focus=2.4, fstop=2.8)
    return {"dad": dad, "mum": mum, "son": son}


def family_shop():
    """Outside the shop by day: the foreign family, smiling, with a bucket of fried chicken."""
    world((0.6, 0.7, 0.85), 0.8)
    street(night=False)
    YF = 2.85
    shop(0.0, YF, night=False)
    rbox((-4.3, YF + 0.9, 2.0), (4.0, 2.0, 4.0), mat((0.72, 0.7, 0.66)))
    rbox((4.5, YF + 0.9, 1.6), (4.4, 2.0, 3.2), mat((0.5, 0.33, 0.2)))
    cam = (0.75, -1.3, 1.35)
    dad, mum, son = family((0.3, 1.3), cam, bucket_too=True, moods=("smile", "open"))
    area((-5.0, -4.0, 6.0), (0, 2, 0), 5.0, 700, (1.0, 0.92, 0.8))
    area((3.0, -3.0, 3.0), (0, 2, 1), 4.0, 200, (0.75, 0.82, 1.0))
    camera(cam, (0.65, 1.5, 1.3), 34, focus=2.7, fstop=2.8)
    return {"dad": dad, "mum": mum, "son": son}


# ---------------------------------------------------------------- animation
FPS = args.fps


def fr(t):
    return 1 + round(t * FPS)


def ss(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def Q(*pairs):
    q = Quaternion()
    for axis, ang in pairs:
        q = q @ Quaternion(Vector(axis), ang)
    return q


def move(keys, focus=None):
    """Camera keys: (t, pos, look, lens[, focus point]). Bezier between keys, so every move eases in and out."""
    cam = scene.camera
    cam.rotation_mode = "QUATERNION"
    prev = None
    for k in keys:
        t, pos, look, lens = k[:4]
        foc = k[4] if len(k) > 4 else focus
        q = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y")
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q
        cam.location, cam.rotation_quaternion, cam.data.lens = pos, q, lens
        cam.keyframe_insert("location", frame=fr(t))
        cam.keyframe_insert("rotation_quaternion", frame=fr(t))
        cam.data.keyframe_insert("lens", frame=fr(t))
        if foc is not None and cam.data.dof.use_dof:
            cam.data.dof.focus_distance = (Vector(foc) - Vector(pos)).length
            cam.data.dof.keyframe_insert("focus_distance", frame=fr(t))


def anim(e, t0, t1, rotf=None, locf=None, scalef=None):
    """Key e every frame from t0 to t1: rotf(t) a Quaternion, locf(t) an offset from where it was built."""
    base = e.location.copy()
    for f in range(fr(t0), fr(t1) + 1):
        t = (f - 1) / FPS
        if rotf:
            e.rotation_quaternion = rotf(t)
            e.keyframe_insert("rotation_quaternion", frame=f)
        if locf:
            e.location = base + locf(t)
            e.keyframe_insert("location", frame=f)
        if scalef:
            v = scalef(t)
            e.scale = (v, v, v)
            e.keyframe_insert("scale", frame=f)
    e.location = base


def idle(people, T, amp=0.07):
    """People breathe and glance about a little, each at their own pace."""
    for i, p in enumerate(people):
        ph, hz = i * 1.7, 0.25 + 0.05 * (i % 3)
        anim(p["headg"], 0, T, rotf=lambda t, ph=ph, hz=hz, p=p: Q((UP, amp * math.sin(math.tau * hz * t + ph)),
                                                                      (p["side"], 0.03 * math.sin(math.tau * hz * 0.7 * t + ph))))


def cheer(kids, T, amp=0.35, hz=1.6, bounce=0.03):
    for i, k in enumerate(kids):
        ph = i * 1.3
        for sg, arm in k["arms"].items():
            if k["pose"] == "clap":
                anim(arm, 0, T, rotf=lambda t, sg=sg, ph=ph: Q((UP, sg * 0.25 * (1 + math.sin(math.tau * hz * 1.5 * t + ph)) / 2)))
            else:
                anim(arm, 0, T, rotf=lambda t, sg=sg, ph=ph, f=k["f"]: Q((f, sg * amp * math.sin(math.tau * hz * t + ph))))
        if not k["seated"]:
            anim(k["root"], 0, T, locf=lambda t, ph=ph: UP * bounce * abs(math.sin(math.pi * hz * t + ph)))


def walk(p, t0, t1, a, b, T, hz=1.8):
    """Slide a figure from a to b with a walking bob (clay figures waddle; the legs stay put)."""
    a, b = Vector(a), Vector(b)

    def on(t):
        return 1.0 if t0 <= t <= t1 else 0.0
    anim(p["root"], 0, T, locf=lambda t: a + (b - a) * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
         + UP * 0.03 * abs(math.sin(math.pi * hz * t)) * on(t),
         rotf=lambda t: Q((p["f"], 0.04 * math.sin(math.pi * hz * t) * on(t))))


# ---------------------------------------------------------------- the shots, cut on the sentence starts
TAIL = 0.6  # seconds rendered past each cut, for the dissolves


def shot1():  # "In Japan, Christmas dinner ... booked weeks ahead": along the queue to a striped bucket
    T = 6.34
    scene_d()
    idle(PEOPLE, T + TAIL)
    cheer([k for k in KIDS if k["pose"] == "cheer"], T + TAIL, amp=0.3)
    move([(0, (-2.4, -0.3, 1.05), (-2.6, 2.1, 1.35), 32, (-2.6, 2.0, 1.4)),
          (3.2, (-0.2, -0.5, 1.0), (-0.6, 2.0, 1.35), 32, (-0.4, 2.0, 1.4)),
          (T + TAIL, (1.95, -0.4, 1.15), (1.5, 0.68, 1.12), 40, (1.52, 0.65, 0.95))])
    return T


def shot2():  # "And the man who helped start it ... still regrets": slow push to his uneasy face
    T = 5.92
    c = scene_c()
    m, r = c["mgr"], c["rep"]
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, -0.12 * ss(t, 1.0, 2.5) + 0.1 * ss(t, 3.5, 5.0)),
                                                   (m["side"], -0.05 * ss(t, 2.0, 3.5))))
    idle([r], T + TAIL, amp=0.04)
    head = m["head"]
    move([(0, (-0.9, -1.0, 1.25), (0.15, 2.7, 1.2), 34, head),
          (T + TAIL, (-0.05, 0.95, 1.42), (0.33, 2.92, 1.42), 55, head)])
    return T


def street_walkers(T, ys=(1.05, 1.55, 1.85), speed=0.55, t0=0.0):
    """One man with an umbrella walking right; a couple walking left, talking to each other."""
    w1 = adult((-3.2, ys[0], 0.11), (10, ys[0], 1.3), (0.12, 0.16, 0.32), bottom=(0.15, 0.15, 0.18), hair_col=HAIRS[2],
               pose="walk", walk=True, mood="neutral", coat=True)
    b0 = snap()
    hnd = w1["hands"][1]
    torus(hnd, 0.035, 0.01, mat((0.3, 0.15, 0.08)), normal=w1["side"])
    cone(hnd - UP * 0.42, 0.05, 0.012, 0.72, mat((0.1, 0.1, 0.14)), direction=-UP, bev=0.01)
    grab(b0, w1["root"])
    w2 = adult((3.4, ys[1], 0.11), (-10, ys[1], 1.3), (0.38, 0.28, 0.2), skin=SKINS[2], hair="bob", hair_col=HAIRS[1],
               pose="walk", walk=True, mood="smile", coat=True, scarf=(0.6, 0.15, 0.2))
    w3 = adult((3.75, ys[2], 0.11), (-10, ys[2], 1.3), (0.24, 0.3, 0.24), skin=SKINS[1], hair_col=HAIRS[0],
               pose="pockets", walk=True, mood="smile", coat=True)
    dist = speed * (T + TAIL)
    walk(w1, t0, T + TAIL, (0, 0, 0), (dist, 0, 0), T + TAIL)
    walk(w2, t0, T + TAIL, (0, 0, 0), (-dist, 0, 0), T + TAIL, hz=1.6)
    walk(w3, t0, T + TAIL, (0, 0, 0), (-dist, 0, 0), T + TAIL, hz=1.6)
    anim(w2["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, -0.6 + 0.08 * math.sin(2 * t))))  # turned to her partner
    anim(w3["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, 0.55 + 0.08 * math.sin(2.3 * t))))
    return w1, w2, w3


def shot3():  # "It's 1970. Takeshi Okawara is running ... first shop, in Nagoya": down from the wires to the window
    T = 7.6
    a = scene_a(walkers=False)
    street_walkers(T)
    m = a["mgr"]
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, 0.05 * math.sin(0.6 * t))))
    move([(0, (0.6, -2.8, 3.4), (-0.1, 2.8, 2.6), 26, (0, 2.8, 2.6)),
          (T + TAIL, (-0.2, -0.1, 1.0), (-0.45, 3.95, 1.6), 32, (-0.65, 4.05, 1.42))])
    return T


def shot4():  # "And almost nobody is buying": people walk past; in to the glum manager
    T = 2.32
    a = scene_a(walkers=False)
    w1 = adult((-1.6, 2.2, 0.11), (10, 2.2, 1.3), (0.5, 0.15, 0.12), bottom=(0.2, 0.2, 0.24), skin=SKINS[0],
               hair_col=HAIRS[0], pose="walk", walk=True, mood="neutral", coat=True, scarf=(0.9, 0.8, 0.6))
    w2 = adult((1.4, 2.5, 0.11), (-10, 2.5, 1.3), (0.15, 0.3, 0.25), skin=SKINS[1], hair="bun", hair_col=HAIRS[2],
               pose="bag", walk=True, mood="neutral", coat=True)
    walk(w1, 0, T + TAIL, (0, 0, 0), (3.0, 0, 0), T + TAIL)
    walk(w2, 0, T + TAIL, (0, 0, 0), (-3.6, 0, 0), T + TAIL)
    m = a["mgr"]
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q((m["side"], -0.1 * ss(t, 0.5, 2.2))))  # a slow sigh
    move([(0, (-0.35, 0.25, 1.15), (-0.55, 4.0, 1.5), 34, (-0.65, 4.05, 1.42)),
          (T + TAIL, (-0.6, 1.15, 1.4), (-0.65, 4.05, 1.42), 55, (-0.65, 4.05, 1.42))])
    return T


def shot5():  # "Then, as Okawara tells it, a nun asks him ...": at the shop door
    T = 6.16
    a = scene_a(manager=False, walkers=False)
    YF = a["YF"]
    nun = adult((0.75, YF - 0.6, 0.11), (1.6, YF - 0.9, 1.4), (0.07, 0.07, 0.09), bottom=(0.07, 0.07, 0.09),
                skin=SKINS[0], hair="bald", pose="talk", mood="smile", hat="habit")
    mgr = adult((1.55, YF - 0.45, 0.11), (0.7, YF - 0.85, 1.4), WHITE, hair="side", pose="stand", mood="smile",
                hat="cap", specs=True, apron=RED)
    anim(nun["arms"][1], 0, T + TAIL, rotf=lambda t: Q((nun["side"], 0.15 * math.sin(2.2 * t)), (UP, 0.1 * math.sin(1.4 * t))))
    anim(nun["headg"], 0, T + TAIL, rotf=lambda t: Q((nun["side"], 0.05 * math.sin(2.6 * t)), (UP, 0.06 * math.sin(0.9 * t))))
    anim(mgr["headg"], 0, T + TAIL, rotf=lambda t: Q((mgr["side"], -0.07 * abs(math.sin(2.4 * t)) * ss(t, 2.0, 2.6))))
    area((1.1, YF + 0.4, 2.0), (1.1, YF - 0.6, 1.4), 1.2, 45, (1, 0.85, 0.65))  # warm spill from the doorway
    area((1.1, 0.0, 1.6), (1.1, YF - 0.6, 1.45), 1.5, 25, (1, 0.9, 0.8))
    mid = (1.15, YF - 0.55, 1.45)
    move([(0, (0.95, 0.35, 1.45), mid, 32, mid), (T + TAIL, (1.35, 0.95, 1.45), mid, 38, mid)])
    return T


def santa_dance(T, big=False):
    b = scene_b()
    s = b["santa"]
    hz = 1.4
    anim(s["root"], 0, T + TAIL,
         locf=lambda t: Vector((0.18 * math.sin(math.tau * 0.35 * t), 0, 0.06 * abs(math.sin(math.pi * hz * t)))),
         rotf=lambda t: Q((UP, 0.3 * math.sin(math.tau * 0.35 * t)), (s["f"], 0.09 * math.sin(math.pi * hz * t))))
    anim(s["headg"], 0, T + TAIL, rotf=lambda t: Q((s["f"], -0.08 * math.sin(math.pi * hz * t + 0.5))))
    cheer(KIDS, T + TAIL, amp=0.45 if big else 0.3, hz=1.8 if big else 1.5, bounce=0.05 if big else 0.025)
    return b


def shot6():  # "So he dresses up as Santa, and dances ...": Santa bounces with the bucket; push in
    T = 5.36 + 0.6  # longer: the end split reuses it
    santa_dance(T)
    move([(0, (0.25, -0.9, 0.95), (0.28, 2.25, 0.95), 44, (0.3, 2.25, 1.0)),
          (T + TAIL, (0.3, 0.05, 1.05), (0.3, 2.25, 1.05), 44, (0.3, 2.25, 1.05))])
    return T


def shot7():  # "The party is a hit": high and wide, the whole room cheering
    T = 2.08
    santa_dance(T, big=True)
    move([(0, (1.5, -0.4, 1.75), (0.25, 2.2, 0.85), 26, (0.3, 2.25, 1.0)),
          (T + TAIL, (1.2, -0.75, 1.85), (0.25, 2.2, 0.85), 24, (0.3, 2.25, 1.0))])
    return T


def shot8():  # "... Japan's answer to the American Christmas turkey": the turkey slides away, the bucket comes forward
    T = 4.68
    c = counter_set()
    YF = c["YF"]
    anim(c["turkey"], 0, T + TAIL, locf=lambda t: Vector((-1.6 * ss(t, 1.2, 2.8), -0.05 * ss(t, 1.2, 2.8), 0)),
         rotf=lambda t: Q((UP, 0.4 * ss(t, 1.2, 2.8))))
    anim(c["bucket"], 0, T + TAIL, locf=lambda t: Vector((-0.33 * ss(t, 2.0, 3.6), 0.16 * ss(t, 2.0, 3.6), 0)),
         scalef=lambda t: 1 + 0.3 * ss(t, 2.0, 3.6) + 0.04 * math.sin(math.tau * 2 * t) * ss(t, 3.6, 3.8))
    move([(0, (-0.45, YF + 1.7, 1.26), (-0.45, YF + 0.4, 1.16), 30, (-0.45, YF + 0.8, 1.1)),
          (T + TAIL, (-0.45, YF + 1.55, 1.25), (-0.45, YF + 0.5, 1.17), 36, (-0.45, YF + 0.95, 1.15))])
    return T


def shot9():  # "Word spreads ... asks him a question. Is fried chicken really ...?": the reporter leans in
    T = 8.76
    c = scene_c()
    m, r = c["mgr"], c["rep"]
    q = 45.04 - 40.46
    anim(r["root"], 0, T + TAIL, rotf=lambda t: Q((r["side"], -0.1 * ss(t, q - 0.3, q + 0.6))))
    anim(r["arms"][1], 0, T + TAIL, rotf=lambda t: Q((r["side"], 0.12 * ss(t, q - 0.3, q + 0.6))))
    anim(r["headg"], 0, T + TAIL, rotf=lambda t: Q((r["side"], 0.04 * math.sin(2.5 * t))))
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q((m["side"], 0.08 * ss(t, q, q + 0.8)), (UP, 0.05 * math.sin(0.8 * t))))
    move([(0, (-1.75, 0.3, 1.45), (-0.25, 2.95, 1.3), 30, (-0.3, 2.95, 1.35)),
          (T + TAIL, (-1.35, 0.95, 1.4), (-0.2, 2.95, 1.35), 34, (-0.3, 2.95, 1.35))])
    return T


def shot10():  # "He knows the real answer is turkey. But he says yes.": eyes dart, a turkey in his head, a nod
    T = 4.8
    c = scene_c()
    m = c["mgr"]
    yes = 53.29 - 49.22
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q(
        (UP, 0.22 * (ss(t, 0.2, 0.45) - 2 * ss(t, 0.7, 1.0) + ss(t, 1.3, 1.6))),
        (m["side"], -0.22 * (ss(t, yes - 0.35, yes - 0.1) - ss(t, yes + 0.1, yes + 0.35))
         - 0.12 * (ss(t, yes + 0.4, yes + 0.6) - ss(t, yes + 0.7, yes + 0.9)))))
    head = m["head"]
    bb = bubble(head + Vector((-0.3, -0.05, 0.45)), (-0.05, 1.3, 1.5), k=0.9)
    anim(bb, 0, T + TAIL, scalef=lambda t: max(0.001, ss(t, 0.6, 1.1) - ss(t, 2.7, 3.1)))
    move([(0, (0.0, 1.35, 1.5), (0.22, 2.95, 1.55), 48, head), (T + TAIL, (0.05, 1.5, 1.5), (0.24, 2.95, 1.53), 54, head)])
    return T


def shot11():  # "Years later, he put it simply. It was a lie.": close up, a small guilty smile
    T = 4.56
    c = cu_set()
    m = c["mgr"]
    lie = 57.45 - 54.02
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q((m["side"], -0.1 * ss(t, lie - 0.4, lie + 0.4)), (UP, 0.04 * math.sin(0.7 * t))))
    head = m["head"]
    move([(0, (0.1, 1.5, 1.47), (0.15, 2.95, 1.43), 58, head), (T + TAIL, (0.12, 1.85, 1.45), (0.15, 2.95, 1.42), 66, head)])
    return T


def shot12():  # "In December 1974 ... first Christmas campaign. And the idea sticks.": the shop dressed up; a queue forms
    T = 8.72
    a = scene_a(walkers=False, festive=True, mood="smile", pose="stand")
    coats = [(0.12, 0.16, 0.32), (0.55, 0.3, 0.12), (0.3, 0.35, 0.2), (0.6, 0.12, 0.1), (0.25, 0.25, 0.28), (0.45, 0.4, 0.3)]
    for i in range(6):
        spot = Vector((1.45 + i * 0.6, 1.6 + 0.08 * math.sin(i * 2.1), 0.11))
        start = spot + Vector((4.5 + i * 0.9, 0, 0))
        p = adult(tuple(start), (spot.x - 5, spot.y + 0.4, 1.4), coats[i], bottom=(0.18, 0.18, 0.2), skin=SKINS[i % 4],
                  hair=["short", "bob", "side", "bun"][i % 4], hair_col=HAIRS[i % 4], pose="pockets" if i % 2 else "stand",
                  walk=True, mood="smile", coat=True, scarf=SEVENTIES[(i * 3) % 8] if i % 2 == 0 else None)
        t0 = 0.4 + i * 0.9
        walk(p, t0, t0 + 2.6 + i * 0.25, (0, 0, 0), tuple(spot - start), T + TAIL)
    m = a["mgr"]
    anim(m["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, -0.15 * ss(t, 2, 4)), (m["side"], 0.03 * math.sin(t))))
    move([(0, (-0.8, 0.2, 1.55), (1.0, 2.4, 1.7), 26, (1.2, 2.2, 1.5)),
          (T + TAIL, (0.6, 0.2, 1.6), (2.6, 1.8, 1.4), 26, (2.4, 1.7, 1.4))])
    return T


def shot13():  # "In 2023 ... seven billion yen in just three days": crane up to show how long the queue is
    T = 7.68
    scene_d(long=True)
    idle(PEOPLE, T + TAIL)
    cheer([k for k in KIDS if k["pose"] == "cheer"], T + TAIL, amp=0.3)
    move([(0, (1.6, -0.7, 0.95), (-0.6, 2.1, 1.4), 30, (-0.6, 2.1, 1.4)),
          (T + TAIL, (1.8, -3.2, 4.2), (-3.5, 2.2, 0.8), 24, (-3.0, 2.0, 0.8))])
    return T


def shot14():  # "But KFC Japan tells the story another way too. In that version, foreigners ... couldn't find a turkey"
    T = 7.52
    g = grocery_set()
    dad, mum, son = g["dad"], g["mum"], g["son"]
    shrug = 81.31 - 74.98
    for sg, arm in dad["arms"].items():
        anim(arm, 0, T + TAIL, rotf=lambda t, sg=sg: Q((dad["f"], sg * 0.45 * (ss(t, shrug, shrug + 0.4) - ss(t, shrug + 1.0, shrug + 1.4)))))
    anim(dad["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, 0.25 * ss(t, 0.5, 1.5) - 0.55 * ss(t, 3.5, 4.3))))
    anim(mum["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, 0.2 * ss(t, 1.0, 2.0) + 0.4 * ss(t, 4.0, 4.8))))
    anim(son["headg"], 0, T + TAIL, rotf=lambda t: Q((UP, 0.3 * math.sin(0.9 * t))))
    move([(0, (1.3, -0.4, 1.5), (0.75, 2.3, 1.3), 30, (0.6, 2.1, 1.35)),
          (T + TAIL, (1.25, 0.15, 1.5), (0.75, 2.3, 1.3), 33, (0.6, 2.1, 1.35))])
    return T


def shot15():  # "... so they bought its fried chicken instead." (and held, for the closing split)
    T = 2.8 + 10.2  # held: the closing split plays it on to the end card
    f = family_shop()
    dad, mum, son = f["dad"], f["mum"], f["son"]
    cheer([son], T + TAIL, amp=0.35, hz=1.6, bounce=0.04)
    anim(dad["root"], 0, T + TAIL, locf=lambda t: UP * 0.015 * abs(math.sin(1.8 * t)))
    idle([mum], T + TAIL, amp=0.08)
    move([(0, (0.75, -1.3, 1.35), (0.65, 1.5, 1.3), 34, (0.6, 1.3, 1.3)),
          (T + TAIL, (0.72, -0.5, 1.35), (0.65, 1.5, 1.28), 36, (0.6, 1.3, 1.3))])
    return T


def shot16():  # the closing split's other half: Santa dancing with the bucket, framed for a half-height crop
    T = 10.2
    santa_dance(T)
    move([(0, (0.3, 0.55, 1.12), (0.3, 2.25, 1.12), 40, (0.3, 2.25, 1.1)),
          (T + TAIL, (0.3, 0.75, 1.12), (0.3, 2.25, 1.12), 40, (0.3, 2.25, 1.1))])
    return T


SHOTS = {16: shot16, 1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8, 9: shot9, 10: shot10,
         11: shot11, 12: shot12, 13: shot13, 14: shot14, 15: shot15}

setup_render()
if args.shot:
    T = SHOTS[args.shot]()
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, fr(T + TAIL)
    scene.render.use_persistent_data = True
    if args.only:
        for f in args.only:
            scene.frame_set(f)
            scene.render.filepath = f"{args.out}/check-{f:04d}.jpg"
            bpy.ops.render.render(write_still=True)
    else:
        scene.render.filepath = f"{args.out}/"
        bpy.ops.render.render(animation=True)
    print("SHOT", args.shot, "frames", scene.frame_end)
else:
    {"A": scene_a, "B": scene_b, "C": scene_c, "D": scene_d}[args.scene]()
    scene.render.filepath = args.out
    bpy.ops.render.render(write_still=True)
    print("WROTE", args.out)
