"""KFC Japan Christmas short (Dec 23): Blender style-test stills, one scene per run.

  blender -b --factory-startup --python tools/blender/kfc_christmas.py -- --scene A --out review/kfc-christmas-blender-stills/A.jpg

Scenes: A night, 1970, a new fried-chicken shop in Nagoya, almost empty; B a 1970s kindergarten
Christmas party, a man in a Santa suit with a bucket of chicken; C a 1970s TV interview; D today,
a queue at dusk outside a fried-chicken shop with Christmas lights.

Look: the Andree Blender test's AgX view and plain-shaded props, rendered in Cycles. People are
MakeHuman bodies with MakeHuman clothes, hair and skins (MPFB 2.0, GPL program; assets CC0, fetched
by tools/blender/fetch_assets.sh). Nobody is a portrait: faces are MakeHuman's generic sliders (C4).
No brand marks anywhere: a plain red-and-white striped awning and a generic "FRIED CHICKEN" sign.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument("--scene", required=True, choices="ABCD")
p.add_argument("--out", required=True)
p.add_argument("--samples", type=int, default=24)
p.add_argument("--pct", type=int, default=100, help="resolution percentage (25 for a quick look)")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
MH = ASSETS / "makehuman" / "data"
TAU, PI = math.tau, math.pi

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.mpfb")
from bl_ext.blender_org.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.blender_org.mpfb.services.targetservice import TargetService  # noqa: E402

scene = bpy.context.scene


# ---------------------------------------------------------------- render
def setup_render():
    r = scene.render
    try:
        r.engine = "CYCLES"
    except TypeError as e:
        sys.exit(f"Cycles not available: {e}")
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, args.pct
    c = scene.cycles
    c.samples = args.samples
    c.use_denoising = True
    c.use_adaptive_sampling = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 8, 3, 3, 16
    try:  # GPU when the machine has one (Metal on Apple silicon); CPU otherwise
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
                print("render device:", kind)
                break
    except Exception as e:  # noqa: BLE001
        print("GPU setup skipped:", e)
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 92


def camera(pos, look, lens, dof=None, fstop=2.8):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", 36
    cam.data.lens, cam.data.clip_start, cam.data.clip_end = lens, 0.05, 2000
    cam.location = pos
    d = Vector(look) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if dof:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = dof
        cam.data.dof.aperture_fstop = fstop
    return cam


def world(color, strength, sky=None):
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    if sky:
        sk = nt.nodes.new("ShaderNodeTexSky")
        for t in ("MULTIPLE_SCATTERING", "NISHITA"):
            try:
                sk.sky_type = t
                break
            except TypeError:
                continue
        sk.sun_elevation, sk.sun_rotation = math.radians(sky[0]), math.radians(sky[1])
        sk.sun_disc = False
        nt.links.new(sk.outputs[0], bg.inputs[0])
    else:
        bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength


# ---------------------------------------------------------------- materials
MATS = {}


def plain(name, col, rough=0.6, metal=0.0, emit=0.0, ecol=None, sheen=0.0, alpha=1.0, transmission=0.0):
    key = (name, col, rough, metal, emit, ecol, sheen, alpha, transmission)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_fake_user = True  # MPFB purges orphan materials while it builds people
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*(ecol or col), 1)
        b.inputs["Emission Strength"].default_value = emit
    if sheen and "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
        b.inputs["IOR"].default_value = 1.45
    MATS[key] = m
    return m


def scanned(name, asset, tile, tint=(1, 1, 1), rough=None, bump=0.4):
    """A Poly Haven scan, box-projected in object space, multiplied by `tint`."""
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile,) * 3
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])

    def tex(kind):
        f = ASSETS / asset / f"{asset}_{kind}_2k.jpg"
        if not f.exists():
            return None
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(f), check_existing=True)
        if kind != "diff":
            t.image.colorspace_settings.name = "Non-Color"
        t.projection, t.projection_blend = "BOX", 0.3
        nt.links.new(mp.outputs[0], t.inputs["Vector"])
        return t

    d = tex("diff")
    if d:
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(d.outputs[0], mul.inputs[6])
        mul.inputs[7].default_value = (*tint, 1)
        nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*tint, 1)
    rt = tex("rough")
    if rough is not None or not rt:
        b.inputs["Roughness"].default_value = rough if rough is not None else 0.8
    else:
        nt.links.new(rt.outputs[0], b.inputs["Roughness"])
    n = tex("nor_gl")
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def stripes(name, a, b_col, n, axis="X", width=None, rough=0.7, radial=False):
    """Alternating stripes: along an object axis (an awning), or around Z (a bucket)."""
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    m.use_nodes = True
    nt = m.node_tree
    b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    if radial:
        at = nt.nodes.new("ShaderNodeMath")
        at.operation = "ARCTAN2"
        nt.links.new(sep.outputs[1], at.inputs[0])
        nt.links.new(sep.outputs[0], at.inputs[1])
        val, scale = at.outputs[0], n / TAU
    else:
        val, scale = sep.outputs["XYZ".index(axis)], 1 / width
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = scale
    nt.links.new(val, mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "GREATER_THAN"
    st.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], st.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(st.outputs[0], mx.inputs["Factor"])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*a, 1), (*b_col, 1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def planks(name, col, width=0.14, rough=0.45):
    """Wooden boards: a wave texture for grain, darker seams between boards."""
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    m.use_nodes = True
    nt = m.node_tree
    b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    co = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type, w.bands_direction = "BANDS", "Y"
    w.inputs["Scale"].default_value = 2.5
    w.inputs["Distortion"].default_value = 6
    w.inputs["Detail"].default_value = 3
    nt.links.new(co.outputs["Object"], w.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", 1 / width
    nt.links.new(sep.outputs[0], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    seam = nt.nodes.new("ShaderNodeMath")
    seam.operation, seam.inputs[1].default_value = "LESS_THAN", 0.04
    nt.links.new(fr.outputs[0], seam.inputs[0])
    c1 = nt.nodes.new("ShaderNodeMix")
    c1.data_type = "RGBA"
    nt.links.new(w.outputs["Fac"], c1.inputs["Factor"])
    c1.inputs[6].default_value = (*col, 1)
    c1.inputs[7].default_value = (*[x * 0.72 for x in col], 1)
    c2 = nt.nodes.new("ShaderNodeMix")
    c2.data_type = "RGBA"
    nt.links.new(seam.outputs[0], c2.inputs["Factor"])
    nt.links.new(c1.outputs[2], c2.inputs[6])
    c2.inputs[7].default_value = (*[x * 0.3 for x in col], 1)
    nt.links.new(c2.outputs[2], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- geometry
def link(o, parent=None):
    scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def box(name, center, size, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 2
    o.data.materials.append(mat)
    return o


def cyl(name, center, r, h, mat, rot=(0, 0, 0), verts=24, r2=None, smooth=True):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=center, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=center, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if smooth:
        bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def ball(name, center, r, mat, scale=(1, 1, 1), seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(4, seg // 2), radius=r, location=center)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def rod(name, a, b, r, mat, verts=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cyl(name, (a + b) / 2, r, d.length, mat, verts=verts)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def ring(name, loc, R, r, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=24, minor_segments=8)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def text(name, s, loc, size, mat, rot=(PI / 2, 0, 0), depth=0.02):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.size, cu.extrude = size, depth
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    o = link(bpy.data.objects.new(name, cu))
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(mat)
    return o


def aim_at(o, loc, look):
    o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def area(name, loc, look, size, energy, col=(1, 1, 1), sy=None):
    li = bpy.data.lights.new(name, "AREA")
    li.energy, li.color, li.size = energy, col, size
    if sy:
        li.shape, li.size_y = "RECTANGLE", sy
    o = link(bpy.data.objects.new(name, li))
    aim_at(o, loc, look)
    return o


def point(name, loc, energy, col=(1, 1, 1), r=0.05):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, col, r
    o = link(bpy.data.objects.new(name, li))
    o.location = loc
    return o


def spot(name, loc, look, energy, col=(1, 1, 1), angle=40, blend=0.4, r=0.1):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = energy, col, math.radians(angle), blend, r
    o = link(bpy.data.objects.new(name, li))
    aim_at(o, loc, look)
    return o


def string_lights(a, b, sag, n, cols, energy=2.0, r=0.018):
    """Christmas lights hung between two points: emissive bulbs along a sagging wire."""
    a, b = Vector(a), Vector(b)
    pts = []
    for i in range(n + 1):
        t = i / n
        q = a.lerp(b, t)
        q.z -= sag * 4 * t * (1 - t)
        pts.append(q)
    wm = plain("wire", (0.02, 0.02, 0.02), 0.5)
    for p0, p1 in zip(pts, pts[1:]):
        rod("wire", p0, p1, 0.003, wm, verts=4)
    for i, q in enumerate(pts[1:-1]):
        c = cols[i % len(cols)]
        ball("bulb", q - Vector((0, 0, 0.02)), r, plain("bulb", c, 0.3, emit=energy, ecol=c), seg=8)


def lumpy(o, size=0.02, strength=0.012):
    d = o.modifiers.new("lumps", "DISPLACE")
    tx = bpy.data.textures.new("lumps", "CLOUDS")
    tx.noise_scale = size
    d.texture, d.strength = tx, strength
    return o


def bucket(loc, h=0.2, r=0.14, filled=True):
    """A generic red-and-white striped paper bucket of fried chicken (no logo): wide, golden pieces heaped on top."""
    m = stripes("bucket", (0.66, 0.03, 0.03), (0.94, 0.92, 0.88), 14, radial=True, rough=0.5)
    o = cyl("bucket", (loc[0], loc[1], loc[2] + h / 2), r * 0.8, h, m, verts=40, r2=r)
    ring("rim", (loc[0], loc[1], loc[2] + h), r, 0.008, plain("rim", (0.95, 0.94, 0.9), 0.5))
    if filled:
        crust = plain("crust", (0.6, 0.33, 0.07), 0.55)
        bone_m = plain("bone", (0.92, 0.86, 0.72), 0.5)
        rng = random.Random(int(loc[0] * 100 + loc[1] * 10))
        for i in range(11):
            a = rng.uniform(0, TAU)
            rr = rng.uniform(0, r * 0.7) if i > 2 else r * 0.15
            z = loc[2] + h + 0.015 + (0.05 if i < 3 else rng.uniform(0, 0.025))
            c = Vector((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), z))
            if i % 3 == 0:  # a drumstick, its bone end sticking up
                piece = ball("drum", c, 0.05, crust, scale=(1.25, 0.85, 0.8), seg=14)
                tip = c + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.05))
                rod("drumbone", c, tip, 0.011, bone_m, verts=8)
                ball("knuckle", tip, 0.016, bone_m, seg=8)
            else:
                piece = ball("piece", c, 0.052, crust, scale=(1.2, 1.0, 0.75), seg=14)
            piece.rotation_euler = (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), a)
            lumpy(piece, 0.012, 0.012)
    return o


def bag(loc, yaw=0.0):
    """A plain white paper carrier bag with a red band (no logo)."""
    c = Vector(loc)
    paper = plain("paperbag", (0.93, 0.91, 0.86), 0.8)
    box("bag", c + Vector((0, 0, 0.15)), (0.26, 0.13, 0.3), paper, rot=(0, 0, yaw))
    box("bagband", c + Vector((0, 0, 0.2)), (0.265, 0.135, 0.06), plain("bagred", (0.66, 0.03, 0.03), 0.6), rot=(0, 0, yaw))
    ring("baghandle", c + Vector((0, 0, 0.32)), 0.06, 0.006, paper, rot=(PI / 2, 0, yaw))


# ---------------------------------------------------------------- people
POSES = {  # bone -> direction as (out to the figure's own side, forward, up); sides given separately
    "stand": {"upperarm01.L": (0.16, 0.04, -1), "lowerarm01.L": (0.1, 0.22, -1), "upperarm01.R": (0.14, -0.02, -1), "lowerarm01.R": (0.07, 0.18, -1), "upperleg01.L": (0.06, 0.03, -1), "upperleg01.R": (0.05, -0.02, -1)},
    "pockets": {"upperarm01.L": (0.2, 0.0, -1), "lowerarm01.L": (-0.15, 0.45, -1), "upperarm01.R": (0.22, -0.02, -1), "lowerarm01.R": (-0.12, 0.42, -1), "upperleg01.L": (0.07, 0.02, -1), "upperleg01.R": (0.05, -0.03, -1)},
    "walk": {"upperarm01.L": (0.12, -0.3, -1), "lowerarm01.L": (0.06, 0.05, -1), "upperarm01.R": (0.12, 0.3, -1), "lowerarm01.R": (0.02, 0.55, -1), "upperleg01.L": (0.03, 0.36, -1), "lowerleg01.L": (0.0, 0.2, -1), "upperleg01.R": (0.03, -0.26, -1), "lowerleg01.R": (0.0, -0.62, -1)},
    "walk2": {"upperarm01.L": (0.12, 0.3, -1), "lowerarm01.L": (0.02, 0.5, -1), "upperarm01.R": (0.12, -0.28, -1), "lowerarm01.R": (0.06, 0.05, -1), "upperleg01.L": (0.03, -0.24, -1), "lowerleg01.L": (0.0, -0.6, -1), "upperleg01.R": (0.03, 0.34, -1), "lowerleg01.R": (0.0, 0.2, -1)},
    "counter": {"upperarm01.L": (0.2, 0.35, -1), "lowerarm01.L": (-0.15, 1, -0.25), "upperarm01.R": (0.2, 0.35, -1), "lowerarm01.R": (-0.15, 1, -0.25), "upperleg01.L": (0.07, 0.02, -1), "upperleg01.R": (0.05, -0.02, -1), "lean": 0.12, "nod": 0.25},
    "dance": {"upperarm01.R": (0.55, 0.25, 0.75), "lowerarm01.R": (0.05, 0.15, 1), "upperarm01.L": (0.85, 0.15, -0.35), "lowerarm01.L": (0.75, 0.45, 0.35), "upperleg01.L": (0.12, 0.3, -1), "lowerleg01.L": (0.0, -0.15, -1), "upperleg01.R": (0.1, -0.05, -1), "head": 0.25},
    "cheer": {"upperarm01.L": (0.45, 0.2, 0.85), "lowerarm01.L": (0.15, 0.1, 1), "upperarm01.R": (0.5, 0.15, 0.8), "lowerarm01.R": (0.2, 0.15, 1), "upperleg01.L": (0.08, 0.02, -1), "upperleg01.R": (0.06, -0.02, -1), "nod": -0.35},
    "cheer1": {"upperarm01.L": (0.15, 0.05, -1), "lowerarm01.L": (0.1, 0.25, -1), "upperarm01.R": (0.45, 0.25, 0.85), "lowerarm01.R": (0.1, 0.15, 1), "upperleg01.L": (0.08, 0.05, -1), "upperleg01.R": (0.05, -0.05, -1), "nod": -0.3},
    "clap": {"upperarm01.L": (0.12, 0.45, -0.85), "lowerarm01.L": (-0.7, 0.75, 0.35), "upperarm01.R": (0.12, 0.45, -0.85), "lowerarm01.R": (-0.7, 0.75, 0.35), "upperleg01.L": (0.07, 0.02, -1), "upperleg01.R": (0.05, -0.02, -1), "nod": -0.3},
    "sit_desk": {"upperarm01.L": (0.18, 0.4, -1), "lowerarm01.L": (-0.25, 1, -0.05), "upperarm01.R": (0.18, 0.4, -1), "lowerarm01.R": (-0.3, 1, 0.05), "upperleg01.L": (0.14, 1, -0.04), "lowerleg01.L": (0.0, 0.1, -1), "upperleg01.R": (0.14, 1, -0.04), "lowerleg01.R": (0.0, 0.1, -1), "head": -0.1},
    "mic": {"upperarm01.R": (0.15, 0.55, -0.75), "lowerarm01.R": (-0.25, 0.85, 0.5), "upperarm01.L": (0.14, 0.1, -1), "lowerarm01.L": (-0.05, 0.6, -0.6), "upperleg01.L": (0.07, 0.04, -1), "upperleg01.R": (0.05, -0.04, -1)},
    "operate": {"upperarm01.L": (0.15, 0.6, -0.7), "lowerarm01.L": (-0.1, 1, 0.15), "upperarm01.R": (0.15, 0.6, -0.7), "lowerarm01.R": (-0.05, 1, 0.2), "upperleg01.L": (0.07, 0.15, -1), "upperleg01.R": (0.05, -0.1, -1), "lean": 0.18},
    "carry_r": {"upperarm01.R": (0.1, 0.0, -1), "lowerarm01.R": (0.08, 0.08, -1), "upperarm01.L": (0.16, 0.06, -1), "lowerarm01.L": (0.05, 0.3, -1), "upperleg01.L": (0.06, 0.03, -1), "upperleg01.R": (0.05, -0.02, -1)},
    "hug": {"upperarm01.L": (0.15, 0.45, -0.9), "lowerarm01.L": (-0.75, 0.6, 0.1), "upperarm01.R": (0.15, 0.45, -0.9), "lowerarm01.R": (-0.75, 0.6, 0.1), "upperleg01.L": (0.07, 0.02, -1), "upperleg01.R": (0.05, -0.02, -1)},
    "phone": {"upperarm01.L": (0.16, 0.04, -1), "lowerarm01.L": (0.1, 0.22, -1), "upperarm01.R": (0.12, 0.35, -0.95), "lowerarm01.R": (-0.25, 0.8, 0.45), "upperleg01.L": (0.06, 0.03, -1), "upperleg01.R": (0.05, -0.02, -1), "nod": 0.5},
}


POSES.update({
    "talk": {"upperarm01.L": (0.2, 0.15, -1), "lowerarm01.L": (0.15, 0.9, 0.1), "upperarm01.R": (0.14, 0.0, -1), "lowerarm01.R": (0.06, 0.2, -1), "upperleg01.L": (0.08, 0.02, -1), "upperleg01.R": (0.04, -0.02, -1)},
    "talk2": {"upperarm01.R": (0.22, 0.2, -1), "lowerarm01.R": (0.1, 0.85, 0.25), "upperarm01.L": (0.2, 0.0, -1), "lowerarm01.L": (-0.15, 0.45, -1), "upperleg01.L": (0.05, -0.03, -1), "upperleg01.R": (0.09, 0.04, -1)},
    "santa": {"upperarm01.R": (0.5, 0.25, 0.8), "lowerarm01.R": (0.1, 0.25, 1), "upperarm01.L": (0.85, 0.2, -0.15), "lowerarm01.L": (0.45, 0.35, 0.85), "upperleg01.L": (0.14, 0.25, -1), "lowerleg01.L": (0.0, -0.12, -1), "upperleg01.R": (0.1, -0.06, -1), "head": 0.15},
    "sit_kid": {"upperarm01.L": (0.15, 0.4, -1), "lowerarm01.L": (-0.25, 1, 0.05), "upperarm01.R": (0.15, 0.5, -0.9), "lowerarm01.R": (-0.1, 0.7, 0.7), "upperleg01.L": (0.12, 1, -0.05), "lowerleg01.L": (0.0, 0.1, -1), "upperleg01.R": (0.12, 1, -0.05), "lowerleg01.R": (0.0, 0.1, -1), "nod": -0.2},
    "wave_kid": {"upperarm01.R": (0.55, 0.2, 0.8), "lowerarm01.R": (0.35, 0.1, 1), "upperarm01.L": (0.2, 0.1, -1), "lowerarm01.L": (0.1, 0.3, -1), "upperleg01.L": (0.12, 0.08, -1), "upperleg01.R": (0.04, -0.05, -1), "nod": -0.3},
    "jump_kid": {"upperarm01.L": (0.6, 0.1, 0.75), "lowerarm01.L": (0.3, 0.05, 1), "upperarm01.R": (0.6, 0.1, 0.75), "lowerarm01.R": (0.3, 0.05, 1), "upperleg01.L": (0.08, 0.35, -1), "lowerleg01.L": (0.0, -0.3, -1), "upperleg01.R": (0.08, 0.1, -1), "nod": -0.35},
    "walk_umbrella": {"upperarm01.L": (0.12, -0.3, -1), "lowerarm01.L": (0.06, 0.05, -1), "upperarm01.R": (0.14, 0.15, -1), "lowerarm01.R": (0.05, 0.25, -1), "upperleg01.L": (0.03, 0.36, -1), "lowerleg01.L": (0.0, 0.2, -1), "upperleg01.R": (0.03, -0.26, -1), "lowerleg01.R": (0.0, -0.62, -1)},
})


def aim(rig, name, direction):
    pb = rig.pose.bones[name]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(direction).normalized())
    pb.matrix = Matrix.Translation(pb.head) @ q.to_matrix().to_4x4() @ pb.matrix.to_3x3().to_4x4()
    bpy.context.view_layer.update()


def turn(rig, name, axis, angle):
    pb = rig.pose.bones[name]
    rot = Matrix.Rotation(angle, 4, Vector(axis)) @ pb.matrix.to_3x3().to_4x4()
    pb.matrix = Matrix.Translation(pb.head) @ rot
    bpy.context.view_layer.update()


FWD = -1.0  # MakeHuman bodies face -y in armature space


def pose(rig, name):
    spec = POSES[name]
    for part in ("upperleg01", "lowerleg01", "upperarm01", "lowerarm01"):
        for side, sx in ((".L", 1), (".R", -1)):
            d = spec.get(part + side)
            if d is None and part == "lowerleg01":
                d = (0.0, 0.0, -1.0)
            if d is not None:
                aim(rig, part + side, (d[0] * sx, d[1] * FWD, d[2]))
    if "lean" in spec:
        turn(rig, "spine05", (1, 0, 0), -spec["lean"] * FWD)
        turn(rig, "head", (1, 0, 0), spec["lean"] * 0.6 * FWD)
    if "head" in spec:
        turn(rig, "neck01", (0, 0, 1), spec["head"])
    if "nod" in spec:
        turn(rig, "neck01", (1, 0, 0), -spec["nod"] * 0.5 * FWD)
        turn(rig, "head", (1, 0, 0), -spec["nod"] * 0.5 * FWD)


SKIN = {("m", "young"): "young_asian_male", ("m", "middle"): "middleage_asian_male", ("m", "old"): "old_asian_male",
        ("f", "young"): "young_asian_female", ("f", "middle"): "middleage_asian_female", ("f", "old"): "old_asian_female"}
N_PEOPLE = [0]


def recolor(obj, col, amount=1.0):
    """Dye a MakeHuman garment a flat cloth colour. The diffuse texture is dropped, not tinted: several
    carry the MakeHuman logo and stripes (a brand mark, A6/E2). Fabric noise and the normal map keep folds."""
    for slot in obj.material_slots:
        m = slot.material.copy()
        slot.material = m
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        for l in list(b.inputs["Base Color"].links):
            nt.links.remove(l)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 180.0
        nz.inputs["Detail"].default_value = 4.0
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
        mx.inputs[6].default_value = (*[c * 0.8 for c in col], 1)
        mx.inputs[7].default_value = (*[min(1.0, c * 1.1) for c in col], 1)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
        if "Sheen Weight" in b.inputs:
            b.inputs["Sheen Weight"].default_value = 0.3


def bone_world(rig, name, tail=True):
    pb = rig.pose.bones[name]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


def hand(rig, side):
    return bone_world(rig, f"wrist.{side}")


def person(loc, yaw=0.0, *, sex="m", age="middle", pose_name="stand", clothes=("male_casualsuit02",), shoes="shoes01",
           hair="short02", tint=None, seed=None, child=False, height=None, weight=None, look=0.0, tilt=0.0, age_value=None):
    """A posed, clothed MakeHuman figure, feet at `loc`. yaw 0 faces -y (toward a camera on -y).
    `look` turns the head (radians, + to the figure's left), `tilt` nods it (+ down)."""
    N_PEOPLE[0] += 1
    n = N_PEOPLE[0]
    r = random.Random(seed if seed is not None else n * 7919)
    md = TargetService.get_default_macro_info_dict()
    a = {"young": r.uniform(0.38, 0.47), "middle": r.uniform(0.5, 0.62), "old": r.uniform(0.75, 0.88)}[age]
    if child:
        a = r.uniform(0.05, 0.08)  # four to six years old
    if age_value is not None:
        a = age_value
    md.update(gender=1.0 if sex == "m" else 0.0, age=a, muscle=r.uniform(0.4, 0.6),
              weight=weight if weight is not None else r.uniform(0.35, 0.6),
              height=height if height is not None else r.uniform(0.35, 0.6), proportions=r.uniform(0.4, 0.6))
    md["race"] = {"asian": 0.88, "caucasian": 0.08, "african": 0.04}
    bm = HumanService.create_human(scale=0.1, macro_detail_dict=md)
    skin = SKIN[(sex, "young" if child else age)]
    HumanService.set_character_skin(str(MH / "skins" / skin / f"{skin}.mhmat"), bm, skin_type="GAMEENGINE", material_instances=False)
    rig = HumanService.add_builtin_rig(bm, "default")
    brow = f"eyebrow00{n % 9 + 1}"
    parts = [("eyes/low-poly/low-poly.mhclo", "Eyes"), (f"eyebrows/{brow}/{brow}.mhclo", "Eyebrows")]
    if hair:
        parts.append((f"hair/{hair}/{hair}.mhclo", "Hair"))
    parts += [(f"clothes/{c}/{c}.mhclo", "Clothes") for c in clothes]
    if shoes:
        parts.append((f"clothes/{shoes}/{shoes}.mhclo", "Clothes"))
    objs = {}
    for f, t in parts:
        try:
            objs[Path(f).stem] = HumanService.add_mhclo_asset(str(MH / f), bm, asset_type=t, subdiv_levels=0)
        except Exception as e:  # noqa: BLE001
            print("asset skipped:", f, e)
    for k, o in objs.items():
        if tint and k in tint:
            recolor(o, tint[k])
    pose(rig, pose_name)
    if look:
        turn(rig, "neck01", (0, 0, 1), look * 0.5)
        turn(rig, "head", (0, 0, 1), look * 0.5)
    if tilt:
        turn(rig, "head", (1, 0, 0), -tilt * FWD)
    if child:  # a small child's head is large for the body
        rig.pose.bones["head"].scale = (1.22, 1.22, 1.22)
    rig.location = loc
    rig.rotation_euler.z = yaw
    bpy.context.view_layer.update()
    return rig, bm, objs


def eyes_at(objs):
    """World centre of the eyes, from the evaluated (posed) eye mesh."""
    o = objs["low-poly"]
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    c = sum((o.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    o.evaluated_get(dg).to_mesh_clear()
    return c


def face_frame(rig, objs):
    """(eyes centre, forward unit vector, up) for placing beards and hats on a posed head."""
    e = eyes_at(objs)
    h = bone_world(rig, "head", tail=False)
    f = e - h
    f.z = 0
    return e, f.normalized(), Vector((0, 0, 1))


def beanie(rig, objs, col, pom=None):
    e, f, up = face_frame(rig, objs)
    top = bone_world(rig, "head")
    c = (top + e) / 2 + up * 0.05 - f * 0.02
    m = plain("beanie", col, 0.95, sheen=0.5)
    lumpy(ball("beanie", c, 0.103, m, scale=(1.0, 1.05, 0.82), seg=20), 0.02, 0.006)
    ring("beaniecuff", c - up * 0.035, 0.098, 0.018, m)
    if pom:
        ball("pom", c + up * 0.085, 0.03, plain("pom", pom, 1.0, sheen=1.0), seg=10)


# ---------------------------------------------------------------- shared props
RED, WHITE = (0.62, 0.04, 0.03), (0.9, 0.88, 0.84)


def awning(x0, x1, y, z, depth, drop):
    """A plain red-and-white striped awning, sloping out from the wall at y toward -y."""
    m = stripes("awning", RED, WHITE, 0, axis="X", width=0.25, rough=0.75)
    verts = [(x0, y, z), (x1, y, z), (x1, y - depth, z - drop), (x0, y - depth, z - drop),
             (x0, y - depth, z - drop - 0.28), (x1, y - depth, z - drop - 0.28)]
    me = bpy.data.meshes.new("awning")
    me.from_pydata(verts, [], [(0, 1, 2, 3), (3, 2, 5, 4)])
    o = link(bpy.data.objects.new("awning", me))
    o.modifiers.new("thick", "SOLIDIFY").thickness = 0.02
    o.data.materials.append(m)
    for i in range(int((x1 - x0) / 0.25)):  # scalloped valance
        ball("scallop", (x0 + 0.125 + i * 0.25, y - depth, z - drop - 0.28), 0.125, m, scale=(1, 0.08, 0.5), seg=12)
    return o


def sign(text_s, center, w, h, lit=6.0, letter=RED):
    """A plain lit box sign with generic block letters (no brand marks)."""
    box("signbox", center, (w, 0.18, h), plain("signface", (0.95, 0.94, 0.9), 0.4, emit=lit, ecol=(1, 0.96, 0.88)), bevel=0.02)
    text("signtext", text_s, (center[0], center[1] - 0.1, center[2]), h * 0.55, plain("letters", letter, 0.4), depth=0.015)


def pole(loc, h=9.0):
    """A concrete utility pole with a crossarm and transformer, common on Japanese streets."""
    cyl("pole", (loc[0], loc[1], h / 2), 0.15, h, plain("concrete", (0.42, 0.41, 0.39), 0.85), r2=0.11, verts=16)
    box("crossarm", (loc[0], loc[1], h - 0.6), (1.6, 0.1, 0.1), plain("steel", (0.2, 0.2, 0.2), 0.5, metal=0.6))
    cyl("transformer", (loc[0] + 0.3, loc[1] + 0.25, h - 1.7), 0.22, 0.8, plain("tgrey", (0.35, 0.37, 0.38), 0.5, metal=0.3), verts=16)


def wires(points_a, points_b, sag=0.6):
    wm = plain("wire", (0.02, 0.02, 0.02), 0.5)
    for a, b in zip(points_a, points_b):
        a, b = Vector(a), Vector(b)
        prev = a
        for i in range(1, 13):
            t = i / 12
            q = a.lerp(b, t)
            q.z -= sag * 4 * t * (1 - t)
            rod("wire", prev, q, 0.008, wm, verts=4)
            prev = q


# ---------------------------------------------------------------- scenes
def scene_a():
    """Night, 1970: a new fried-chicken shop in Nagoya, almost empty; passers-by do not look in."""
    world((0.012, 0.018, 0.04), 1.0)
    box("road", (0, -6, -0.05), (60, 20, 0.1), scanned("asphalt", "dry_ground_01", 6.0, tint=(0.13, 0.13, 0.14), rough=0.22, bump=0.25))
    box("sidewalk", (0, 1.2, 0.06), (60, 3.0, 0.12), scanned("pavement", "worn_cracked_plaster", 1.5, tint=(0.45, 0.44, 0.42), rough=0.35))
    box("kerb", (0, -0.3, 0.06), (60, 0.2, 0.14), plain("kerbstone", (0.45, 0.44, 0.42), 0.8))
    wall = scanned("shopwall", "white_stucco", 2.0, tint=(0.95, 0.93, 0.88))
    box("shop_back", (0, 6.6, 2.0), (7.2, 0.2, 4.0), wall)
    box("shop_l", (-3.6, 4.65, 2.0), (0.2, 4.1, 4.0), wall)
    box("shop_r", (3.6, 4.65, 2.0), (0.2, 4.1, 4.0), wall)
    box("shop_roof", (0, 4.65, 4.05), (7.4, 4.3, 0.2), plain("roofslab", (0.3, 0.3, 0.3), 0.8))
    box("fascia", (0, 2.6, 3.6), (7.4, 0.25, 0.9), wall)
    box("plinth", (0, 2.65, 0.25), (7.2, 0.3, 0.5), plain("tile", (0.55, 0.08, 0.06), 0.4))
    glass = plain("glass", (0.9, 0.95, 0.95), 0.02, transmission=1.0)
    alu = plain("alu", (0.75, 0.75, 0.72), 0.3, metal=0.9)
    for x in (-1.75, 1.6):
        box("mullion", (x, 2.62, 1.8), (0.06, 0.08, 2.6), alu)
    box("glassfront", (0, 2.6, 1.85), (7.0, 0.02, 2.5), glass)
    box("doorframe", (2.4, 2.58, 1.55), (1.0, 0.05, 2.1), alu)
    box("doorglass", (2.4, 2.55, 1.55), (0.85, 0.03, 1.95), glass)
    box("floor", (0, 4.65, 0.01), (7.0, 4.0, 0.02), stripes("tiles", (0.85, 0.83, 0.78), (0.6, 0.12, 0.1), 0, axis="X", width=0.3, rough=0.3))
    # the counter now stands near the window, so the manager behind it is seen from the street
    box("counter", (-0.3, 3.75, 0.475), (3.2, 0.6, 0.95), plain("countertop", (0.85, 0.82, 0.75), 0.35), bevel=0.02)
    box("counterfront", (-0.3, 3.44, 0.43), (3.2, 0.04, 0.78), stripes("cfront", RED, WHITE, 0, axis="X", width=0.25))
    box("warmer", (-1.3, 3.8, 1.15), (0.8, 0.45, 0.4), plain("warmerglass", (1, 0.85, 0.6), 0.1, emit=2.0, ecol=(1, 0.7, 0.4)))
    for i in range(4):
        ball("piece", (-1.55 + i * 0.17, 3.8, 1.01), 0.05, plain("crust", (0.6, 0.33, 0.07), 0.55), scale=(1.2, 1, 0.7), seg=12)
    box("register", (0.7, 3.8, 1.07), (0.35, 0.35, 0.25), plain("register", (0.2, 0.2, 0.2), 0.4, metal=0.4))
    bucket((0.2, 3.75, 0.95), h=0.17, r=0.12)
    box("menuboard", (-0.4, 6.45, 2.4), (4.4, 0.06, 0.9), plain("menu", (0.95, 0.93, 0.88), 0.4, emit=1.5, ecol=(1, 0.97, 0.9)))
    for i in range(5):
        ball("menupic", (-2.0 + i * 0.8, 6.4, 2.4), 0.18, plain("menupic", (0.6, 0.3, 0.1), 0.6), scale=(1.4, 0.2, 1))
    for (x, y) in ((-2.7, 3.4), (-2.7, 5.2), (2.0, 5.4)):  # empty tables
        cyl("stool", (x, y, 0.35), 0.18, 0.7, plain("stool", RED, 0.4), verts=16)
        cyl("table", (x, y, 0.75), 0.4, 0.04, plain("tabletop", (0.92, 0.9, 0.85), 0.3), verts=24)
    for x in (-2.2, 0, 2.2):
        box("tube", (x, 4.6, 3.88), (1.2, 0.12, 0.05), plain("fluor", (1, 1, 1), 0.2, emit=12, ecol=(0.92, 0.98, 1)))
    area("shoplight", (0, 4.6, 3.8), (0, 4.6, 0), 6.5, 420, (0.92, 0.98, 1), sy=3.6)
    area("facefill", (-0.3, 3.0, 2.3), (-0.3, 4.3, 1.5), 1.0, 60, (1, 0.92, 0.82))
    awning(-3.7, 3.7, 2.55, 3.15, 1.1, 0.5)
    sign("FRIED CHICKEN", (-0.6, 2.4, 3.65), 4.6, 0.75)
    box("nb_l", (-8.0, 5.0, 3.0), (8.4, 4.0, 6.0), scanned("nbwall", "worn_cracked_plaster", 2.0, tint=(0.6, 0.58, 0.54)))
    sh = plain("shutter", (0.45, 0.46, 0.46), 0.5, metal=0.6)
    for i in range(26):
        box("shutterslat", (-7.5, 2.98, 0.2 + i * 0.1), (5.0, 0.04, 0.06), sh)
    box("nb_r", (8.0, 5.4, 2.6), (8.4, 4.8, 5.2), planks("woodwall", (0.2, 0.13, 0.08), width=0.18, rough=0.8))
    box("nb_r_win", (6.2, 2.98, 2.2), (1.6, 0.05, 1.0), plain("paperwin", (1, 0.85, 0.6), 0.6, emit=0.8, ecol=(1, 0.7, 0.4)))
    box("nb_r_roof", (8.0, 4.0, 5.4), (8.8, 5.4, 0.3), plain("kawara", (0.12, 0.13, 0.15), 0.5), rot=(0.25, 0, 0))
    pole((-4.6, 0.1, 0))
    pole((9.5, 0.1, 0))
    wires([(-5.4, 0.1, 8.4), (-3.8, 0.1, 8.4), (-4.6, 0.1, 7.3)], [(10.3, 0.1, 8.4), (8.7, 0.1, 8.4), (9.5, 0.1, 7.3)], sag=0.8)
    lamp = plain("lampmetal", (0.25, 0.26, 0.27), 0.5, metal=0.7)
    rod("lamp_arm", (-4.55, 0.1, 5.6), (-3.6, -0.8, 5.9), 0.04, lamp)
    box("lamp_head", (-3.6, -0.85, 5.85), (0.5, 0.25, 0.12), lamp)
    box("lamp_glow", (-3.6, -0.85, 5.78), (0.42, 0.18, 0.02), plain("lampglow", (1, 0.8, 0.5), 0.2, emit=25, ecol=(1, 0.72, 0.42)))
    spot("streetlamp", (-3.6, -0.85, 5.7), (-3.0, -0.5, 0), 1400, (1, 0.72, 0.42), angle=95, blend=0.8, r=0.2)
    bk = plain("bike", (0.08, 0.2, 0.12), 0.4, metal=0.5)
    tyre = plain("tyre", (0.02, 0.02, 0.02), 0.7)
    for x in (-6.4, -5.4):
        ring("wheel", (x, 2.7, 0.45), 0.33, 0.02, tyre, rot=(PI / 2, 0, 0))
    rod("bikeframe", (-6.4, 2.7, 0.45), (-5.8, 2.7, 0.85), 0.02, bk)
    rod("bikeframe", (-5.4, 2.7, 0.45), (-5.8, 2.7, 0.85), 0.02, bk)
    # a wide sheet of rainwater on the road in front of the camera: it mirrors the lit sign and shop
    water = plain("puddle", (0.015, 0.015, 0.02), 0.07, metal=0.1)
    for (x, y, sx, sy) in ((-0.3, 0.75, 1.7, 0.5), (1.0, 0.25, 0.8, 0.22), (-1.6, 0.2, 0.7, 0.2)):
        lumpy(ball("puddle", (x, y, 0.121), 1.0, water, scale=(sx, sy, 0.004), seg=48), 0.15, 0.0)
    # the lone manager behind the counter, leaning on it, looking out at the street
    rig, _, objs = person((-0.45, 4.2, 0), 0.0, sex="m", age="young", pose_name="counter", height=0.6,
                          clothes=("male_worksuit01",), tint={"male_worksuit01": (0.92, 0.92, 0.9)}, look=0.15, tilt=-0.15)
    e, f, up = face_frame(rig, objs)
    box("papercap", e + up * 0.1 - f * 0.02, (0.2, 0.17, 0.07), plain("cap", (0.95, 0.95, 0.95), 0.6))
    # passers-by, eyes ahead: a man with a closed umbrella close in front, two further along
    rig1, _, _ = person((-1.45, 1.15, 0.12), PI / 2 + 0.05, sex="m", age="middle", pose_name="walk_umbrella", clothes=("male_elegantsuit01",),
                        hair="short04", tint={"male_elegantsuit01": (0.16, 0.15, 0.14)}, look=-0.1)
    w = hand(rig1, "R")
    rod("umbrella", w + Vector((0.25, 0, -0.75)), w + Vector((-0.05, 0, 0.05)), 0.02, plain("brolly", (0.05, 0.06, 0.08), 0.5))
    person((1.5, 1.6, 0.12), -PI / 2 + 0.1, sex="m", age="young", pose_name="walk2", clothes=("male_casualsuit03",), hair="short03",
           tint={"male_casualsuit03": (0.15, 0.18, 0.24)}, look=0.2)
    person((3.3, 1.1, 0.12), -PI / 2, sex="f", age="young", pose_name="walk", clothes=("female_elegantsuit01",), shoes="shoes05",
           hair="bob01", tint={"female_elegantsuit01": (0.45, 0.2, 0.15)}, look=-0.3)
    camera((-0.25, -1.1, 1.0), (-0.35, 3.0, 1.6), 30, dof=5.3, fstop=5.6)


def santa(loc, yaw):
    """A generic man in a Santa suit: round belly, beard and moustache below a visible face, hat on his head."""
    red = plain("santa", (0.45, 0.01, 0.01), 0.75, sheen=0.5)
    fur = plain("fur", (0.96, 0.96, 0.94), 1.0, sheen=1.0)
    rig, bm, objs = person(loc, yaw, sex="m", age="middle", pose_name="santa", clothes=("male_elegantsuit01",), shoes="shoes06",
                           hair="short02", weight=0.9, height=0.45, look=-0.2, tilt=-0.05)
    for k, o in objs.items():
        if "suit" in k:
            o.data.materials.clear()
            o.data.materials.append(red)
        if "shoes" in k:
            o.data.materials.clear()
            o.data.materials.append(plain("boots", (0.02, 0.02, 0.02), 0.3))
        if k == "short02":
            o.hide_render = True  # the hat covers his hair
    e, f, up = face_frame(rig, objs)
    side = f.cross(up)
    # beard: from the cheeks down over the chin, leaving eyes, nose and upper cheeks bare
    lumpy(ball("beard", e - up * 0.135 + f * 0.035, 0.08, fur, scale=(1.0, 0.75, 1.15), seg=24), 0.025, 0.012)
    for s in (-1, 1):  # moustache lobes under the nose
        mo = ball("moustache", e - up * 0.068 + f * 0.088 + side * s * 0.022, 0.026, fur, scale=(1.3, 0.7, 0.6), seg=12)
        mo.rotation_euler = (0, s * 0.35, 0)
        ball("cheekfluff", e - up * 0.075 + f * 0.03 + side * s * 0.065, 0.035, fur, seg=12)
    # hat: a fur band round the brow, the red cone flopping back and to one side, a bobble at the tip
    band_c = e + up * 0.055 - f * 0.02
    ring("hatband", band_c, 0.095, 0.022, fur, rot=(0.12, 0, 0))
    cone = cyl("hat", band_c + up * 0.12 - f * 0.05, 0.1, 0.26, red, r2=0.02, verts=24)
    cone.rotation_euler = (up - f * 0.45 + side * 0.25).normalized().to_track_quat("Z", "Y").to_euler()
    tip = band_c + (up - f * 0.45 + side * 0.25).normalized() * 0.25
    ball("bobble", tip - up * 0.04, 0.035, fur, seg=12)
    # belly, belt, jacket hem and cuffs
    sp = bone_world(rig, "spine03", tail=False)
    belly = ball("belly", sp + f * 0.07 - up * 0.02, 0.2, red, scale=(1.05, 0.85, 1.0), seg=24)
    belt = cyl("belt", sp - up * 0.04 + f * 0.04, 0.215, 0.07, plain("belt", (0.02, 0.02, 0.02), 0.3), verts=32)
    belt.scale = (1.06, 0.95, 1)
    box("buckle", sp - up * 0.04 + f * 0.245, (0.1, 0.02, 0.08), plain("brass", (0.85, 0.65, 0.2), 0.3, metal=1.0))
    rod("placket", sp + up * 0.3 + f * 0.13, sp - up * 0.22 + f * 0.2, 0.02, fur)
    for s in "LR":
        w = hand(rig, s)
        el = bone_world(rig, f"lowerarm01.{s}", tail=False)
        cuff = cyl("cuff", w + (el - w).normalized() * 0.04, 0.052, 0.06, fur, verts=16)
        cuff.rotation_euler = (el - w).to_track_quat("Z", "Y").to_euler()
    return rig, objs


def scene_b():
    """A 1970s kindergarten classroom at a Christmas party: a man in a Santa suit, a bucket of chicken."""
    world((0.6, 0.7, 0.9), 0.35)
    box("floor", (0, 0, -0.05), (12, 12, 0.1), planks("floorboards", (0.42, 0.26, 0.13), width=0.12, rough=0.4))
    wall = scanned("classwall", "white_stucco", 2.0, tint=(0.93, 0.88, 0.76))
    box("backwall", (0, 4.5, 1.6), (12, 0.2, 3.2), wall)
    box("leftwall", (-4.2, 0, 1.6), (0.2, 12, 3.2), wall)
    box("ceiling", (0, 0, 3.2), (12, 12, 0.1), plain("ceiling", (0.88, 0.85, 0.78), 0.9))
    box("wainscot", (0, 4.38, 0.45), (12, 0.06, 0.9), planks("wainscot", (0.5, 0.33, 0.18), width=0.1, rough=0.5))
    frame = plain("frame", (0.9, 0.9, 0.86), 0.5)
    for y in (-1.5, 1.0, 3.3):
        box("window", (-4.12, y, 1.85), (0.04, 1.8, 1.4), plain("sky", (0.85, 0.92, 1), 0.2, emit=1.5, ecol=(0.85, 0.92, 1)))
        box("winframe_h", (-4.08, y, 1.85), (0.06, 1.8, 0.05), frame)
        box("winframe_v", (-4.08, y, 1.85), (0.06, 0.05, 1.4), frame)
        area("window", (-3.9, y, 1.85), (2, y + 0.5, 0.5), 1.8, 200, (0.88, 0.93, 1), sy=1.4)
    box("blackboard", (1.0, 4.36, 1.7), (3.6, 0.05, 1.2), plain("board", (0.08, 0.2, 0.14), 0.7))
    box("chalkrail", (1.0, 4.3, 1.08), (3.6, 0.1, 0.04), plain("rail", (0.5, 0.35, 0.2), 0.6))
    chalk = plain("chalk", (0.9, 0.9, 0.85), 0.9, emit=0.15)
    for i in range(5):
        h = 0.18 + i * 0.08
        rod("chalktree", (2.0 - h, 4.32, 1.95 - i * 0.12), (2.0 + h, 4.32, 1.95 - i * 0.12), 0.008, chalk, verts=4)
    for k in range(5):
        a0, a1 = PI / 2 + k * TAU * 2 / 5, PI / 2 + (k + 1) * TAU * 2 / 5
        rod("chalkstar", (-0.2 + 0.15 * math.cos(a0), 4.32, 1.9 + 0.15 * math.sin(a0)), (-0.2 + 0.15 * math.cos(a1), 4.32, 1.9 + 0.15 * math.sin(a1)), 0.007, chalk, verts=4)
    # children's drawings pinned along the wall, paper chains overhead
    cols = [(0.85, 0.12, 0.08), (0.1, 0.5, 0.2), (0.95, 0.7, 0.05), (0.15, 0.3, 0.75), (0.95, 0.45, 0.05)]
    for i in range(7):
        box("drawing", (-3.3 + i * 0.55 if i < 3 else 3.2 + (i - 3) * 0.55, 4.37, 1.55 + 0.1 * (i % 2)), (0.4, 0.01, 0.3), plain("drawing", cols[i % 5], 0.8))
    papers = [plain("paper", c, 0.8) for c in cols]
    for (a, b) in (((-4.1, -1, 2.95), (4, 4.3, 2.95)), ((-4.1, 2.2, 2.95), (3, 4.3, 2.95)), ((-4.1, 0.5, 3.0), (4, 1.8, 3.0))):
        a, b = Vector(a), Vector(b)
        n = int((b - a).length / 0.09)
        for i in range(n):
            t = i / n
            q = a.lerp(b, t)
            q.z -= 0.55 * 4 * t * (1 - t)
            ring("chain", q, 0.045, 0.008, papers[i % 5], rot=(PI / 2 * (i % 2), 0, math.atan2(b.y - a.y, b.x - a.x)))
    tree = plain("fir", (0.04, 0.18, 0.06), 0.8)
    for i in range(4):
        cyl("fir", (-2.6, 3.6, 0.75 + i * 0.38), 0.7 - i * 0.15, 0.6, tree, r2=0.05, verts=20)
    cyl("pot", (-2.6, 3.6, 0.25), 0.25, 0.5, plain("pot", (0.6, 0.1, 0.08), 0.5), verts=16)
    rng = random.Random(3)
    for i in range(26):
        z = rng.uniform(0.8, 2.0)
        rr = (2.2 - z) * 0.38 + 0.05
        a = rng.uniform(-0.3, PI + 0.6)
        ball("ornament", (-2.6 + rr * math.cos(a), 3.6 - rr * math.sin(a), z), 0.04, plain("orn", cols[i % 5], 0.15, metal=0.6), seg=10)
    ball("treestar", (-2.6, 3.6, 2.35), 0.08, plain("star", (1, 0.85, 0.2), 0.2, emit=4), seg=10)
    for x in (-2, 0.5, 3):
        box("tube", (x, 1.0, 3.12), (1.2, 0.1, 0.05), plain("fluor", (1, 1, 1), 0.2, emit=6, ecol=(1, 0.95, 0.85)))
    area("ceiling", (0.5, 1.0, 3.05), (0.5, 1.0, 0), 5.0, 140, (1, 0.88, 0.72), sy=4.0)
    area("santafill", (0.3, 0.2, 1.8), (0.3, 2.2, 1.4), 1.5, 120, (1, 0.9, 0.78))
    # Santa, dancing, the bucket held up high
    rig, objs = santa((0.35, 2.4, 0), 0.15)
    wr = hand(rig, "R")
    bucket((wr.x, wr.y, wr.z - 0.02), h=0.19, r=0.14)
    # low tables in front with paper cups and paper plates of chicken; small chairs
    wood = plain("kidtable", (0.78, 0.58, 0.32), 0.5)
    cups = [plain("cup", c, 0.6) for c in cols]
    chair = plain("kidchair", (0.85, 0.35, 0.05), 0.5)
    for (x, y) in ((-0.95, 0.95), (1.55, 1.0)):
        box("table", (x, y, 0.46), (1.3, 0.6, 0.04), wood, bevel=0.01)
        for dx in (-0.55, 0.55):
            for dy in (-0.24, 0.24):
                box("leg", (x + dx, y + dy, 0.22), (0.04, 0.04, 0.44), wood)
        for k in range(4):
            cyl("cup", (x - 0.45 + k * 0.3, y + 0.12, 0.53), 0.03, 0.09, cups[k], verts=14, r2=0.036)
            cyl("plate", (x - 0.4 + k * 0.3, y - 0.12, 0.485), 0.075, 0.01, plain("plate", (0.97, 0.96, 0.93), 0.4), verts=20)
            if k % 2 == 0:
                lumpy(ball("piece", (x - 0.4 + k * 0.3, y - 0.12, 0.51), 0.04, plain("crust", (0.6, 0.33, 0.07), 0.55), scale=(1.2, 1, 0.7), seg=12))
    seated = [((-1.65, 0.95), -PI / 2 - 0.5, "f"), ((-0.25, 0.95), PI / 2 + 0.5, "m"), ((2.25, 1.0), PI / 2 + 0.6, "f")]
    standing = [((-0.85, 2.05), "jump_kid", "m"), ((1.25, 2.0), "cheer", "f"), ((-0.45, 2.95), "wave_kid", "f"), ((1.1, 3.0), "clap", "m"),
                ((-1.6, 2.4), "cheer1", "f"), ((1.85, 2.55), "wave_kid", "m")]
    palette = [(0.9, 0.38, 0.04), (0.08, 0.45, 0.5), (0.8, 0.1, 0.08), (0.85, 0.62, 0.05), (0.2, 0.42, 0.85), (0.9, 0.45, 0.6), (0.45, 0.25, 0.1)]

    def kid(i, x, y, yaw, ps, sx):
        c = "female_casualsuit01" if sx == "f" else "male_casualsuit02"
        hair = ["bob01", "ponytail01"][i % 2] if sx == "f" else ["short02", "short04"][i % 2]
        return person((x, y, 0), yaw, sex=sx, child=True, pose_name=ps, clothes=(c,), shoes="shoes03", hair=hair,
                      tint={c: palette[i % len(palette)]}, seed=100 + i, look=0.0)

    for i, ((x, y), yaw, sx) in enumerate(seated):
        box("seat", (x, y, 0.26), (0.32, 0.32, 0.04), chair)
        rk, _, _ = kid(i, x, y, yaw, "sit_kid", sx)
        hip = bone_world(rk, "upperleg01.L", tail=False)
        rk.location.z += 0.33 - hip.z
        bpy.context.view_layer.update()
    for j, ((x, y), ps, sx) in enumerate(standing):
        i = j + 3
        yaw = math.atan2(-(0.35 - x), (2.4 - y)) + PI  # face Santa
        kid(i, x, y, yaw, ps, sx)
    camera((0.15, -0.75, 0.82), (0.3, 2.4, 1.15), 28, dof=3.2, fstop=4.0)


def scene_c():
    """A 1970s TV interview: the same man, in a suit, at a desk facing a studio camera and a reporter."""
    world((0.0, 0.0, 0.0), 0.0)
    box("floor", (0, 0, -0.05), (20, 20, 0.1), plain("studiofloor", (0.16, 0.11, 0.08), 0.4))
    for i in range(9):  # a curved flat in warm 1970s orange-brown, alternate panels lighter
        a = -0.6 + i * 0.15
        col = (0.42, 0.2, 0.07) if i % 2 else (0.5, 0.27, 0.1)
        box("panel", (math.sin(a) * 5, 5.0 - (1 - math.cos(a)) * 5, 2.0), (0.8, 0.06, 4.0), plain("backdrop", col, 0.8), rot=(0, 0, -a))
    desk = planks("desk", (0.36, 0.2, 0.09), width=0.3, rough=0.35)
    box("desktop", (0, 2.4, 0.74), (1.8, 0.8, 0.05), desk, bevel=0.01)
    box("deskfront", (0, 2.02, 0.4), (1.8, 0.04, 0.68), desk)
    for x in (-0.88, 0.88):
        box("deskside", (x, 2.4, 0.4), (0.04, 0.8, 0.68), desk)
    leather = plain("leather", (0.12, 0.06, 0.03), 0.4)
    box("chairback", (0, 3.2, 0.85), (0.55, 0.08, 0.8), leather)
    box("chairseat", (0, 2.9, 0.46), (0.55, 0.55, 0.1), leather)
    chrome = plain("chrome", (0.8, 0.8, 0.8), 0.15, metal=1.0)
    cyl("deskmic", (0.25, 2.2, 0.8), 0.02, 0.08, chrome, verts=12)
    ball("deskmichead", (0.25, 2.2, 0.88), 0.03, plain("mesh", (0.2, 0.2, 0.2), 0.4, metal=0.5), seg=10)
    cyl("glass", (-0.5, 2.3, 0.82), 0.035, 0.12, plain("waterglass", (0.9, 0.95, 1), 0.02, transmission=1.0), verts=16)
    box("papers", (-0.2, 2.35, 0.775), (0.3, 0.22, 0.01), plain("paper", (0.95, 0.94, 0.9), 0.7), rot=(0, 0, 0.2))
    rig, _, _ = person((0, 2.85, 0.0), 0.0, sex="m", age="middle", pose_name="sit_desk", clothes=("male_elegantsuit01",),
                       hair="short02", tint={"male_elegantsuit01": (0.13, 0.12, 0.14)}, look=0.35)
    hip = bone_world(rig, "upperleg01.L", tail=False)
    rig.location.z += 0.55 - hip.z
    bpy.context.view_layer.update()
    rig2, _, _ = person((-1.05, 2.3, 0), PI / 2 + 0.3, sex="f", age="young", pose_name="mic", clothes=("female_elegantsuit01",),
                        shoes="shoes05", hair="ponytail01", tint={"female_elegantsuit01": (0.6, 0.38, 0.18)}, look=0.1)
    wr = hand(rig2, "R")
    toward = (bone_world(rig, "head") - wr).normalized()
    tip = wr + toward * 0.2 + Vector((0, 0, 0.04))
    rod("mic", wr, tip, 0.017, chrome)
    ball("michead", tip, 0.032, plain("micmesh", (0.15, 0.15, 0.15), 0.4, metal=0.4), seg=12)
    cable = plain("cable", (0.02, 0.02, 0.02), 0.4)
    prev = wr
    for q in [(-1.1, 2.15, 0.6), (-1.3, 1.9, 0.05), (-1.5, 1.0, 0.01), (-2.2, -0.5, 0.01)]:
        rod("cable", prev, q, 0.008, cable, verts=6)
        prev = Vector(q)
    # the studio camera on its pedestal, its operator behind it: they fill the lower right foreground
    cam_grey = plain("camgrey", (0.5, 0.48, 0.44), 0.45, metal=0.2)
    base = Vector((0.7, 0.3, 0))
    yaw = math.atan2(-(0.0 - base.x), (2.6 - base.y))
    R = Matrix.Rotation(yaw, 3, "Z")
    cyl("ped", base + Vector((0, 0, 0.6)), 0.12, 1.2, cam_grey, verts=16)
    rubber = plain("rubber", (0.03, 0.03, 0.03), 0.6)
    for k in range(3):
        a = k * TAU / 3 + 0.3
        foot = base + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.05))
        rod("pedleg", base + Vector((0, 0, 0.12)), foot, 0.035, cam_grey)
        cyl("caster", foot, 0.05, 0.05, rubber, verts=12)
    box("cambody", base + R @ Vector((0, 0.0, 1.4)), (0.42, 0.75, 0.45), cam_grey, rot=(0, 0, yaw), bevel=0.03)
    lens = cyl("lens", base + R @ Vector((0, 0.52, 1.4)), 0.11, 0.35, plain("lensbarrel", (0.05, 0.05, 0.05), 0.3, metal=0.3), verts=24)
    lens.rotation_euler = (PI / 2, 0, yaw + PI)
    box("viewfinder", base + R @ Vector((0, -0.2, 1.75)), (0.32, 0.3, 0.22), plain("vf", (0.15, 0.15, 0.16), 0.4), rot=(0, 0, yaw))
    box("vfscreen", base + R @ Vector((0, -0.351, 1.75)), (0.24, 0.005, 0.16), plain("vfscreen", (0.6, 0.65, 0.6), 0.2, emit=1.5), rot=(0, 0, yaw))
    box("tally", base + R @ Vector((0, 0.3, 1.66)), (0.06, 0.02, 0.04), plain("tally", (1, 0.05, 0.02), 0.3, emit=20, ecol=(1, 0.05, 0.02)), rot=(0, 0, yaw))
    for s in (-1, 1):
        rod("panbar", base + R @ Vector((0.15 * s, -0.35, 1.25)), base + R @ Vector((0.3 * s, -0.75, 1.15)), 0.018, cam_grey)
    op = base + R @ Vector((0.05, -0.95, 0))
    rig3, _, objs3 = person((op.x, op.y, 0), yaw + PI, sex="m", age="young", pose_name="operate", clothes=("male_casualsuit04",),
                            hair="short03", tint={"male_casualsuit04": (0.42, 0.3, 0.18)})
    e, f, up = face_frame(rig3, objs3)
    side = f.cross(up)
    ring("phones", e + up * 0.06 - f * 0.04, 0.1, 0.012, plain("phones", (0.05, 0.05, 0.05), 0.4), rot=(0, PI / 2, yaw))
    for s in (-1, 1):
        cyl("earcup", e - f * 0.04 + side * s * 0.085, 0.04, 0.03, plain("phones", (0.05, 0.05, 0.05), 0.4), verts=16).rotation_euler = side.to_track_quat("Z", "Y").to_euler()
    lamp_m = plain("lamphouse", (0.08, 0.08, 0.08), 0.5, metal=0.4)
    for (x, y, z, look, e_, col) in ((-2.4, 0.8, 2.8, (0, 2.6, 1.2), 2400, (1, 0.82, 0.58)), (2.6, 1.4, 2.6, (0, 2.6, 1.1), 700, (1, 0.9, 0.75)),
                                     (1.6, 4.4, 3.0, (0, 2.6, 1.3), 1400, (1, 0.88, 0.7))):
        cyl("stand", (x, y, z / 2), 0.025, z, lamp_m, verts=8)
        for k in range(3):
            a = k * TAU / 3
            rod("standleg", (x, y, 0.4), (x + 0.4 * math.cos(a), y + 0.4 * math.sin(a), 0.0), 0.018, lamp_m)
        dvec = (Vector(look) - Vector((x, y, z))).normalized()
        h = cyl("lamphouse", Vector((x, y, z + 0.2)), 0.18, 0.35, lamp_m, verts=20)
        h.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler()
        g = ball("lens", Vector((x, y, z + 0.2)) + dvec * 0.18, 0.15, plain("fresnel", col, 0.1, emit=30, ecol=col), scale=(1, 1, 0.25), seg=16)
        g.rotation_euler = h.rotation_euler
        spot("studio", Vector((x, y, z + 0.2)) + dvec * 0.25, look, e_, col, angle=45, blend=0.5, r=0.15)
    for x in (-3, -1, 1, 3):
        rod("grid", (x, -2, 4.6), (x, 6, 4.6), 0.03, lamp_m)
        for y in (0, 3):
            cyl("hanglamp", (x, y, 4.3), 0.15, 0.3, lamp_m, verts=16)
    area("bounce", (0, 0, 4.0), (0, 2, 0), 4.0, 120, (1, 0.85, 0.65))
    for k, (cx, cy) in enumerate(((1.25, 0.95), (0.95, 1.25))):
        for j in range(5):
            ring("coil", (cx + 0.01 * j, cy, 0.012 + 0.014 * j), 0.22 - 0.012 * j, 0.008, cable, rot=(0, 0, 0.2 * j))
    area("opfill", (1.8, -1.5, 2.0), (0.9, -0.5, 1.3), 1.5, 60, (1, 0.85, 0.65))
    cpos = base + R @ Vector((1.15, -1.35, 1.1))
    camera(tuple(cpos), (-0.35, 2.6, 1.15), 44, dof=(Vector((-0.3, 2.6, 1.1)) - cpos).length, fstop=4.0)


def scene_d():
    """Today, dusk: a long orderly queue in winter coats outside a fried-chicken shop with Christmas lights."""
    world(None, 0.5, sky=(-1.5, 245))
    box("road", (0, -8, -0.05), (80, 16, 0.1), plain("asphalt", (0.07, 0.07, 0.075), 0.55))
    box("sidewalk", (0, 2.0, 0.06), (80, 4.0, 0.12), stripes("pavers", (0.55, 0.53, 0.5), (0.48, 0.46, 0.44), 0, axis="X", width=0.3, rough=0.7))
    box("kerb", (0, -0.05, 0.07), (80, 0.2, 0.14), plain("kerbstone", (0.5, 0.5, 0.48), 0.7))
    box("shopwall", (0, 6.6, 3.0), (9, 0.3, 6.0), plain("panel", (0.85, 0.84, 0.8), 0.4))
    box("upper", (0, 4.15, 4.4), (9, 0.3, 3.2), scanned("upperwall", "white_stucco", 2.0, tint=(0.9, 0.88, 0.84)))
    box("glassfront", (0, 4.1, 1.45), (8.6, 0.03, 2.7), plain("glass", (0.9, 0.95, 0.95), 0.02, transmission=1.0))
    for x in (-4.3, -2.2, 0, 2.2, 4.3):
        box("mullion", (x, 4.1, 1.45), (0.07, 0.1, 2.7), plain("darkframe", (0.1, 0.1, 0.1), 0.3, metal=0.6))
    box("inside", (0, 6.3, 1.5), (8.6, 0.1, 3.0), plain("interior", (1, 0.85, 0.65), 0.6, emit=2.0, ecol=(1, 0.82, 0.6)))
    box("counter", (0, 5.6, 0.55), (6, 0.6, 1.1), stripes("cfront", RED, WHITE, 0, axis="X", width=0.3))
    area("shopglow", (0, 5.5, 2.9), (0, 3, 0), 7.0, 700, (1, 0.86, 0.66), sy=2.0)
    box("shopfloor", (0, 5.1, 0.02), (8.6, 2.0, 0.02), plain("shoptile", (0.85, 0.82, 0.76), 0.25))
    awning(-4.5, 4.5, 4.0, 3.3, 1.3, 0.55)
    # the main sign, turned a little toward the street so it reads from the queue's front
    sgn = sign("FRIED CHICKEN", (-0.9, 3.05, 4.55), 5.2, 0.9)
    for o in [x for x in bpy.data.objects if x.name.startswith(("signbox", "signtext"))]:
        o.rotation_euler.z += 0.5
        o.location.x += 0.0
    lightcols = [(1, 0.2, 0.15), (1, 0.8, 0.3), (0.2, 1, 0.35), (0.3, 0.5, 1), (1, 0.95, 0.85)]
    string_lights((-4.5, 2.68, 2.48), (4.5, 2.68, 2.48), 0.12, 40, lightcols, energy=10)
    string_lights((-4.5, 3.85, 5.25), (4.5, 3.85, 5.25), 0.25, 40, lightcols[2:] + lightcols[:2], energy=10)
    string_lights((-4.5, 2.68, 2.48), (-4.5, 3.9, 5.2), 0.05, 12, lightcols, energy=10)
    # a decorated tree by the door, near the camera
    tree = plain("fir", (0.03, 0.15, 0.05), 0.8)
    tx, ty = 1.0, 3.5
    cyl("treepot", (tx, ty, 0.32), 0.3, 0.4, plain("pot", (0.55, 0.08, 0.06), 0.4), verts=20)
    for i in range(5):
        cyl("fir", (tx, ty, 0.75 + i * 0.36), 0.62 - i * 0.11, 0.62, tree, r2=0.04, verts=20)
    rng = random.Random(9)
    for i in range(46):
        z = rng.uniform(0.6, 2.3)
        rr = (2.55 - z) * 0.32 + 0.04
        a = rng.uniform(0, TAU)
        c = lightcols[i % 5]
        ball("treelight", (tx + rr * math.cos(a), ty + rr * math.sin(a), z), 0.022, plain("tl", c, 0.3, emit=12, ecol=c), seg=8)
    ball("treestar", (tx, ty, 2.72), 0.09, plain("star", (1, 0.85, 0.3), 0.2, emit=12), seg=10)
    for (x, w, h, col) in ((-10, 11, 9, (0.85, 0.8, 0.74)), (10.5, 12, 11, (0.7, 0.72, 0.75)), (-24, 16, 14, (0.9, 0.88, 0.84))):
        box("bldg", (x, 6.0, h / 2), (w, 4, h), scanned("bldg", "white_stucco", 3.0, tint=col))
        for row in range(int(h / 3) - 1):
            for ci in range(int(w / 2.5)):
                if (row + ci) % 3:
                    box("win", (x - w / 2 + 1.2 + ci * 2.5, 3.98, 3.4 + row * 3), (1.4, 0.04, 1.2),
                        plain("win", (1, 0.85, 0.6), 0.3, emit=1.6 if (row * 7 + ci) % 4 else 0.0, ecol=(1, 0.8, 0.55)))
    box("vending", (-6.2, 3.5, 0.95), (0.95, 0.75, 1.9), plain("vend", (0.9, 0.9, 0.92), 0.3), bevel=0.02)
    box("vendglow", (-6.2, 3.11, 1.2), (0.8, 0.02, 0.9), plain("vendlit", (0.9, 0.95, 1), 0.2, emit=5, ecol=(0.9, 0.95, 1)))
    rod("lamp_arm", (-7.45, 0.2, 5.6), (-6.5, -0.7, 5.9), 0.04, plain("lampmetal", (0.25, 0.26, 0.27), 0.5, metal=0.7))
    cyl("lamppost", (-7.45, 0.2, 2.8), 0.07, 5.6, plain("lampmetal", (0.25, 0.26, 0.27), 0.5, metal=0.7), verts=12)
    box("lamp_glow", (-6.5, -0.75, 5.82), (0.42, 0.18, 0.04), plain("lampglow", (1, 0.95, 0.9), 0.2, emit=20))
    spot("streetlamp", (-6.5, -0.75, 5.7), (-6, 0.5, 0), 800, (1, 0.95, 0.88), angle=95, blend=0.8, r=0.2)
    area("queuefill", (0.5, -1.5, 2.5), (-2.5, 2.5, 1.3), 3.0, 250, (1, 0.85, 0.7))
    # the queue: from the door back along the shopfront; coats in many colours, hats, scarves, buckets, bags, phones
    coats = [(0.6, 0.45, 0.28), (0.6, 0.08, 0.06), (0.1, 0.14, 0.32), (0.12, 0.32, 0.18), (0.72, 0.52, 0.1), (0.42, 0.42, 0.45),
             (0.42, 0.06, 0.12), (0.85, 0.8, 0.68), (0.06, 0.36, 0.4), (0.25, 0.18, 0.12)]
    knits = [(0.75, 0.08, 0.08), (0.9, 0.86, 0.78), (0.15, 0.32, 0.6), (0.85, 0.6, 0.1), (0.2, 0.5, 0.3)]
    scarves = [plain("scarf", c, 0.95, sheen=0.5) for c in knits]
    q = [(-0.25, 2.95), (-1.0, 2.8), (-1.75, 2.95), (-2.5, 2.75), (-3.2, 2.85), (-3.9, 2.7), (-4.6, 2.8), (-5.3, 2.65), (-6.0, 2.7),
         (-6.7, 2.6), (-7.4, 2.65), (-8.1, 2.55), (-8.8, 2.6), (-9.5, 2.5)]
    ms = ["male_casualsuit02", "male_casualsuit05", "male_elegantsuit01", "male_casualsuit03", "male_worksuit01"]
    fs = ["female_casualsuit01", "female_elegantsuit01"]  # not casualsuit02: shorts
    hairs_m, hairs_f = ["short02", "short03", "short04", "short01"], ["bob01", "long01", "ponytail01", "bob02"]
    plan = ["bucket", "talk", "phone", "talk2", "bag", "hug", "pockets", "talk", "phone", "stand", "bucket", "talk2", "stand", "pockets"]
    looks = [0.0, 0.7, 0.0, -0.6, 0.3, 0.0, -0.2, 0.6, 0.0, -0.4, 0.2, 0.5, -0.3, 0.0]
    for i, (x, y) in enumerate(q):
        sex = "f" if i % 3 == 1 else "m"
        act = plan[i]
        ps = {"bucket": "carry_r", "bag": "carry_r", "phone": "phone", "hug": "hug"}.get(act, act)
        age = ["young", "middle", "old", "young", "middle"][i % 5]
        c = fs[i % len(fs)] if sex == "f" else ms[i % len(ms)]
        child = i == 9
        rig, _, objs = person((x, y, 0.12), PI / 2 + 0.15 * math.sin(i * 1.7) - (0.25 if i < 3 else 0.0), sex=sex, age=age, pose_name=ps,
                              clothes=(c,), shoes="shoes02" if sex == "m" else "shoes05", hair=(hairs_f if sex == "f" else hairs_m)[i % 4],
                              tint={c: coats[i % len(coats)]}, seed=300 + i, child=child, look=looks[i], tilt=0.35 if act == "phone" else 0.0)
        neck = bone_world(rig, "neck01", tail=False)
        lumpy(cyl("scarf", neck + Vector((0, 0, -0.01)), 0.05 if child else 0.078, 0.09, scarves[i % 5], verts=16), 0.03, 0.015)
        if i % 3 != 1:
            beanie(rig, objs, knits[(i + 2) % 5], pom=knits[i % 5] if i % 2 else None)
        if act == "bucket":
            w = hand(rig, "R")
            bucket((w.x, w.y, w.z - 0.2), h=0.18, r=0.13)
        if act == "bag":
            w = hand(rig, "R")
            bag((w.x, w.y, w.z - 0.36), PI / 2)
        if act == "hug":
            mid = (hand(rig, "L") + hand(rig, "R")) / 2
            bucket((mid.x, mid.y, mid.z - 0.1), h=0.18, r=0.13)
        if act == "phone":
            w = hand(rig, "R")
            box("phone", w + Vector((0, 0, 0.06)), (0.07, 0.01, 0.14), plain("phonescreen", (0.6, 0.75, 1), 0.2, emit=2.5), rot=(0.6, 0, 0))
    # just served: someone walking past the camera with a bucket and a bag
    rig, _, objs = person((0.35, 0.7, 0.12), -0.9, sex="f", age="young", pose_name="hug", clothes=("female_elegantsuit01",),
                          shoes="shoes05", hair="long01", tint={"female_elegantsuit01": (0.85, 0.8, 0.68)}, look=0.3)
    mid = (hand(rig, "L") + hand(rig, "R")) / 2
    bucket((mid.x, mid.y, mid.z - 0.1), h=0.18, r=0.13)
    lumpy(cyl("scarf", bone_world(rig, "neck01", tail=False) - Vector((0, 0, 0.01)), 0.078, 0.09, scarves[0], verts=16), 0.03, 0.015)
    camera((1.4, -0.35, 0.95), (-2.4, 3.2, 1.85), 24, dof=3.4, fstop=4.0)


setup_render()
{"A": scene_a, "B": scene_b, "C": scene_c, "D": scene_d}[args.scene]()
out = Path(args.out).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
scene.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
print("WROTE", out)
