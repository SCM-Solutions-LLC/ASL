"""Carrión short (Lima, 1885): Blender style test, three scenes, a still and a 4-second camera move each.

  blender -b --factory-startup --python tools/blender/carrion_world.py -- --scene 1 --out OUT.jpg [--frames DIR]

Scenes: 1 a hospital ward in late-afternoon light, a young man in a dark suit by a bed where a teenage
boy sits, a small lancet in his hand (slow push-in); 2 symbolic inoculation, no wound: a bare forearm on a
table, a friend's hand holding a lancet near it, an inkwell and an open notebook (shallow focus);
3 night, oil-lamp light, the young man lying pale in bed while a friend writes in the notebook (slow dolly).

Look and tooling: the KFC/Andrée Blender tests (AgX view, plain-shaded props, Cycles + denoise). People are
MakeHuman bodies, clothes, hair and skins (MPFB 2.0, GPL program; assets CC0, fetched by fetch_assets.sh).
Nobody is a portrait: faces are MakeHuman's generic sliders. No text anywhere in frame. The bottom fifth
of every frame is kept for captions.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument("--scene", required=True, help="1, 2, 3 (the test shots) or a shot name such as 01-plea")
p.add_argument("--out", required=True)
p.add_argument("--samples", type=int, default=24)
p.add_argument("--pct", type=int, default=100, help="resolution percentage (25 for a quick look)")
p.add_argument("--frames", help="also render the 4-second camera move as JPEG frames into this folder")
p.add_argument("--frame-samples", type=int, default=24, help="Cycles samples per clip frame")
p.add_argument("--overview", nargs=6, type=float, help="debug: camera pos xyz and look xyz")
p.add_argument("--still-frame", type=int, help="frame for the still (default: the last)")
p.add_argument("--only", type=int, nargs=2, help="render only clip frames A..B (inclusive)")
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
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.5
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


def lumpy(o, size=0.02, strength=0.012):
    d = o.modifiers.new("lumps", "DISPLACE")
    tx = bpy.data.textures.new("lumps", "CLOUDS")
    tx.noise_scale = size
    d.texture, d.strength = tx, strength
    return o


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


def hair_dye(obj, col):
    """Dye MakeHuman hair: its strand texture times a dark colour, so strands and soft edges stay (no helmet)."""
    for slot in obj.material_slots:
        m = slot.material.copy()
        slot.material = m
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
        if src is None:
            b.inputs["Base Color"].default_value = (*col, 1)
            continue
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(src, bw.inputs[0])
        mx = nt.nodes.new("ShaderNodeMath")
        mx.operation = "MULTIPLY"
        nt.links.new(bw.outputs[0], mx.inputs[0])
        mx.inputs[1].default_value = 9.0  # the strand texture's mean brightness is about 1/9: this lands near col
        tint_ = nt.nodes.new("ShaderNodeMix")
        tint_.data_type, tint_.blend_type = "RGBA", "MULTIPLY"
        tint_.inputs["Factor"].default_value = 1.0
        nt.links.new(mx.outputs[0], tint_.inputs[6])
        tint_.inputs[7].default_value = (*col, 1)
        nt.links.new(tint_.outputs[2], b.inputs["Base Color"])


def bone_world(rig, name, tail=True):
    pb = rig.pose.bones[name]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


def hand(rig, side):
    return bone_world(rig, f"wrist.{side}")


DARK_HAIR = [(0.012, 0.01, 0.009), (0.025, 0.018, 0.013), (0.04, 0.028, 0.02)]
LIMA_SKIN = [(0.9, 0.76, 0.62), (0.82, 0.64, 0.5), (0.72, 0.54, 0.4), (0.94, 0.84, 0.72), (0.78, 0.6, 0.45)]
CARRION_SKIN = (0.8, 0.63, 0.49)  # warm light-brown mestizo; the one Carrión in every shot


def person(loc, yaw=0.0, *, sex="m", age="middle", pose_name="stand", clothes=("male_casualsuit02",), shoes="shoes01",
           hair="short02", tint=None, seed=None, child=False, height=None, weight=None, look=0.0, tilt=0.0, age_value=None, race=None, skin=None,
           tone=None):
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
    md["race"] = race or {"asian": 0.45, "caucasian": 0.45, "african": 0.1}  # generic Lima mestizo mix, not a likeness
    bm = HumanService.create_human(scale=0.1, macro_detail_dict=md)
    skin = skin or SKIN[(sex, "young" if child else age)]
    HumanService.set_character_skin(str(MH / "skins" / skin / f"{skin}.mhmat"), bm, skin_type="GAMEENGINE", material_instances=False)
    for slot in bm.material_slots:  # skin, not rubber: a little light scattering under the surface
        b = next((n for n in slot.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if slot.material and slot.material.node_tree else None
        if b is not None and "Subsurface Weight" in b.inputs:
            b.inputs["Subsurface Weight"].default_value = 0.18
            b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
            b.inputs["Subsurface Scale"].default_value = 0.012
            b.inputs["Roughness"].default_value = 0.48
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
            (hair_dye if k == hair else recolor)(o, tint[k])
    if hair in objs and not (tint and hair in tint):  # Lima, 1885: black to dark-brown hair unless told otherwise
        hair_dye(objs[hair], r.choice(DARK_HAIR))
    for slot in objs[hair].material_slots if hair in objs else ():  # hair: no cloth sheen, which greys black hair under lamps
        b = next((n for n in slot.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is not None:
            b.inputs["Roughness"].default_value = 0.5
            if "Sheen Weight" in b.inputs:
                b.inputs["Sheen Weight"].default_value = 0.0
    pale(bm, tone=tone or r.choice(LIMA_SKIN))  # mestizo and criollo skin tones over the light base skin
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



# ---------------------------------------------------------------- hands (from make_people.py)
def flat(rig, side, up=False):
    """Roll the forearm until the hand lies flat: palm down, or palm up with `up` (the inner forearm showing)."""
    pb = rig.pose.bones
    other = "R" if side == "L" else "L"
    out = pb[f"wrist.{side}"].head - pb[f"wrist.{other}"].head
    out.z = 0
    out.normalize()
    sign = 1.0 if up else -1.0  # MakeHuman arms here face -y: palm up wants the little finger inward

    def score():
        across = pb[f"finger5-1.{side}"].head - pb[f"finger2-1.{side}"].head
        return sign * across.dot(out) - abs(across.z)

    bones = [b for b in (f"lowerarm02.{side}", f"wrist.{side}") if b in pb]  # spread the roll: no candy-wrapped wrist
    axis = (pb[f"wrist.{side}"].tail - pb[f"lowerarm01.{side}"].head).normalized()
    start = {b: pb[b].matrix.copy() for b in bones}

    def apply(a):
        for b in bones:
            pb[b].matrix = start[b]
        bpy.context.view_layer.update()
        for b in bones:
            turn(rig, b, axis, a / len(bones))

    best = (-9.0, 0.0)
    for k in range(32):
        apply(k * TAU / 32 - PI)
        best = max(best, (score(), k * TAU / 32 - PI))
    apply(best[1])


def pinch(rig, side):
    """Close the thumb onto the forefinger, as on a pen."""
    pb = rig.pose.bones
    for _ in range(2):
        for j, most in ((1, 0.3), (2, 0.4), (3, 0.3)):
            thumb = pb[f"finger1-{j}.{side}"]
            along = (thumb.tail - thumb.head).normalized()
            to = pb[f"finger2-3.{side}"].tail - thumb.tail
            axis = along.cross(to)
            if axis.length > 1e-6:
                turn(rig, f"finger1-{j}.{side}", axis.normalized(), min(most, along.angle(to)))


def curl(rig, side, angle):
    """Close the four fingers of one hand by `angle` radians at each joint (one angle, or one per finger)."""
    pb = rig.pose.bones
    axis = (pb[f"finger5-1.{side}"].head - pb[f"finger2-1.{side}"].head).normalized()
    thumb, tip = pb[f"finger1-3.{side}"], pb[f"finger3-3.{side}"]
    before = (tip.tail - thumb.tail).length
    saved = pb[f"finger3-1.{side}"].matrix_basis.copy()
    turn(rig, f"finger3-1.{side}", axis, 0.4)
    sign = 1.0 if (tip.tail - thumb.tail).length < before else -1.0
    pb[f"finger3-1.{side}"].matrix_basis = saved
    bpy.context.view_layer.update()
    each = angle if isinstance(angle, tuple) else (angle,) * 4
    for f, a in zip((2, 3, 4, 5), each):
        for j in (1, 2, 3):
            turn(rig, f"finger{f}-{j}.{side}", axis, sign * a * (0.8 if j == 1 else 1.0))


def grip(rig, side):
    """Hold a small instrument between thumb and forefinger; the other fingers tucked."""
    curl(rig, side, (0.35, 0.7, 0.85, 0.95))
    pinch(rig, side)
    pb = rig.pose.bones
    a, b = rig.matrix_world @ pb[f"finger2-3.{side}"].tail, rig.matrix_world @ pb[f"finger1-3.{side}"].tail
    return (a + b) / 2


POSES.update({
    "lancet": {"upperarm01.L": (0.16, 0.04, -1), "lowerarm01.L": (0.1, 0.22, -1), "upperarm01.R": (0.14, 0.3, -1), "lowerarm01.R": (-0.25, 0.95, 0.3),
               "upperleg01.L": (0.07, 0.03, -1), "upperleg01.R": (0.05, -0.03, -1), "nod": 0.25},
    "sit_bed": {"upperarm01.L": (0.16, 0.3, -1), "lowerarm01.L": (-0.08, 1, -0.45), "upperarm01.R": (0.16, 0.3, -1), "lowerarm01.R": (-0.08, 1, -0.45),
                "upperleg01.L": (0.12, 1, -0.08), "lowerleg01.L": (0.02, 0.15, -1), "upperleg01.R": (0.1, 1, -0.08), "lowerleg01.R": (0.0, 0.05, -1), "nod": 0.15},
    "rest_arm": {"upperarm01.L": (0.3, 0.75, -0.6), "lowerarm01.L": (-0.35, 1, -0.02), "upperarm01.R": (0.14, 0.05, -1), "lowerarm01.R": (0.06, 0.25, -1),
                 "upperleg01.L": (0.12, 1, -0.05), "lowerleg01.L": (0.0, 0.1, -1), "upperleg01.R": (0.12, 1, -0.05), "lowerleg01.R": (0.0, 0.1, -1)},
    "reach": {"upperarm01.R": (0.1, 0.8, -0.55), "lowerarm01.R": (-0.35, 1, -0.25), "upperarm01.L": (0.15, 0.1, -1), "lowerarm01.L": (0.05, 0.3, -1),
              "upperleg01.L": (0.07, 0.03, -1), "upperleg01.R": (0.05, -0.03, -1), "lean": 0.25},
    "lie": {"upperarm01.L": (0.04, 0.03, -1), "lowerarm01.L": (-0.03, 0.12, -1), "upperarm01.R": (0.04, 0.03, -1), "lowerarm01.R": (-0.03, 0.14, -1),
            "upperleg01.L": (0.04, 0.0, -1), "upperleg01.R": (0.04, 0.0, -1), "nod": -0.25},
    "write": {"upperarm01.L": (0.16, 0.5, -1), "lowerarm01.L": (-0.35, 1, -0.28), "upperarm01.R": (0.14, 0.55, -1), "lowerarm01.R": (-0.5, 1, -0.3),
              "upperleg01.L": (0.14, 1, -0.04), "lowerleg01.L": (0.0, 0.1, -1), "upperleg01.R": (0.14, 1, -0.04), "lowerleg01.R": (0.0, 0.1, -1), "lean": 0.16, "nod": 0.45},
})


def sit_at(rig, z):
    """Lower or raise a seated figure so its hips rest at height z."""
    rig.location.z += z - bone_world(rig, "upperleg01.L", tail=False).z
    bpy.context.view_layer.update()


def pale(bm, tone=(1.0, 0.9, 0.66)):
    """Sallow, faintly yellow skin (illness), multiplied over the MakeHuman skin."""
    for slot in bm.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        m = m.copy()
        slot.material = m
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None or not b.inputs["Base Color"].links:
            continue
        src = b.inputs["Base Color"].links[0].from_socket
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        nt.links.new(src, mx.inputs[6])
        mx.inputs[7].default_value = (*tone, 1)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])


def posed_points(obj):
    """World positions of every vertex of `obj` as posed, with its MASK modifiers switched off for the read."""
    masks = [m for m in obj.modifiers if m.type == "MASK" and m.show_viewport]
    for m in masks:
        m.show_viewport = False
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices] if len(me.vertices) == len(obj.data.vertices) else None
    ev.to_mesh_clear()
    for m in masks:
        m.show_viewport = True
    return pts


def roll_sleeve(rig, bm, cloth, side, col, upper=False):
    """Bare the arm: cut the sleeve on a clean ring across the arm (just below the shoulder if `upper`, else just
    below the elbow), show the arm under it, and roll a cuff over the cut edge so no hole or ragged edge shows."""
    bone = f"upperarm01.{side}" if upper else f"lowerarm01.{side}"
    j = bone_world(rig, bone, tail=False)
    d = (bone_world(rig, bone) - j).normalized()
    at, reach = (0.075, 0.072) if upper else (0.06, 0.07)  # cut plane along the arm; radius that counts as "arm"

    def on_arm(p):
        v = p - j
        along = v.dot(d)
        return along > at and (v - along * d).length < reach

    def near_cut(p):  # body skin around the cut and the armpit, kept so nothing shows through
        v = p - j
        along = v.dot(d)
        return along > at - 0.03 and (v - along * d).length < reach
    pts = posed_points(cloth)
    if pts is None:  # topology changed by a modifier: fall back to the bone weights
        pre = ("upperarm", "lowerarm", "wrist", "finger", "metacarpal") if upper else ("lowerarm", "wrist", "finger", "metacarpal")
        names = {g.index for g in cloth.vertex_groups if g.name.startswith(pre) and g.name.endswith(f".{side}")}
        gone = {v.index for v in cloth.data.vertices if any(g.group in names and g.weight > 0.35 for g in v.groups)}
    else:
        below = {g.index for g in cloth.vertex_groups if g.name.startswith(("lowerarm", "wrist", "finger", "metacarpal")) and g.name.endswith(f".{side}")}
        gone = {i for i, p in enumerate(pts) if on_arm(p)}
        if upper:  # past the elbow the forearm bends off the upper-arm axis: take that sleeve by its bone weights
            gone |= {v.index for v in cloth.data.vertices if any(g.group in below and g.weight > 0.2 for g in v.groups)}
    cut = cloth.vertex_groups.new(name="rolled")
    cut.add(sorted(gone), 1.0, "REPLACE")
    m = cloth.modifiers.new("rolled", "MASK")
    m.vertex_group, m.invert_vertex_group = "rolled", True
    bpts = posed_points(bm)
    if bpts is not None:
        keep = [i for i, p in enumerate(bpts) if near_cut(p) or on_arm(p)]
        bbelow = {g.index for g in bm.vertex_groups if g.name.startswith(("lowerarm", "wrist", "finger", "metacarpal")) and g.name.endswith(f".{side}")}
        keep += [v.index for v in bm.data.vertices if any(g.group in bbelow and g.weight > 0.2 for g in v.groups)]  # the whole bare forearm
    else:
        bnames = {g.index for g in bm.vertex_groups if g.name.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) and g.name.endswith(f".{side}")}
        keep = [v.index for v in bm.data.vertices if any(g.group in bnames and g.weight > 0.2 for g in v.groups)]
    for g in bm.vertex_groups:
        if g.name.startswith("Delete."):
            g.remove(keep)
    rim = [pts[i] for e in cloth.data.edges if (e.vertices[0] in gone) != (e.vertices[1] in gone)
           for i in e.vertices if i not in gone] if pts else []
    c = j + d * at
    R = (0.07 if upper else 0.05)
    if len(rim) > 6:
        r_ = sorted(((p - c) - (p - c).dot(d) * d).length for p in rim)
        R = min(max(r_[len(r_) // 2], 0.045), 0.09)  # on the cut edge itself (median radius), so the roll covers it
    t = 0.019 if upper else 0.015
    o = ring("cuff", c, R, t, plain("cuff", col, 0.85, sheen=0.4))
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.scale = (1, 1, 0.9)  # a roll of cloth, slightly flattened
    lumpy(o, 0.02, 0.003)
    band = cyl("cuffband", c - d * 0.004, R - t * 0.4, 0.022, plain("cuff", col, 0.85, sheen=0.4), verts=32)  # fills any gap to the arm; its
    band.rotation_euler = d.to_track_quat("Z", "Y").to_euler()  # end caps sit inside the arm, where nothing sees them


# ---------------------------------------------------------------- the ward
IRON = (0.05, 0.05, 0.048)


def iron_bed(cx, cy, head=-1, made=True, linen_col=(0.88, 0.85, 0.78), blanket_col=(0.42, 0.36, 0.3), blanket=True):
    """A 19th-century iron hospital bed, 2 m long along x, its head toward x = head side; mattress top at 0.62 m."""
    emp = link(bpy.data.objects.new("bed", None))
    emp.location = (cx, cy, 0)
    emp.rotation_euler.z = 0 if head < 0 else PI  # local -x is the head
    iron = plain("iron", IRON, 0.35, metal=0.7)
    linen = scanned("linen", "rough_linen", 0.4, tint=linen_col, rough=0.9, bump=0.5)
    parts = []
    L, W = 1.0, 0.45
    for x, hgt in ((-L, 1.2), (L, 0.92)):
        for y in (-W, W):
            parts.append(rod("post", (x, y, 0), (x, y, hgt), 0.017, iron))
            parts.append(ball("knob", (x, y, hgt + 0.01), 0.026, iron, seg=10))
        for z in (0.45, hgt - 0.06):
            parts.append(rod("rail", (x, -W, z), (x, W, z), 0.012, iron))
        for k in range(1, 8):
            y = -W + 2 * W * k / 8
            parts.append(rod("spindle", (x, y, 0.45), (x, y, hgt - 0.06), 0.007, iron, verts=6))
    for y in (-W, W):
        parts.append(rod("siderail", (-L, y, 0.45), (L, y, 0.45), 0.014, iron))
    parts.append(lumpy(box("mattress", (0, 0, 0.535), (1.96, 0.86, 0.17), linen, bevel=0.06), 0.15, 0.01))
    parts.append(lumpy(ball("pillow", (-L + 0.25, 0, 0.67), 0.3, linen, scale=(0.72, 1.3, 0.3), seg=20), 0.08, 0.012))
    if blanket:
        wool = scanned("blanket", "rough_linen", 0.25, tint=blanket_col, rough=0.95, bump=0.8)
        b = lumpy(box("blanket", (0.28, 0, 0.63), (1.5, 0.94, 0.045), wool, bevel=0.02), 0.1, 0.01)
        parts.append(b)
        for y in (-1, 1):  # the sides hang down over the mattress
            parts.append(box("drop", (0.28, y * 0.48, 0.52), (1.5, 0.02, 0.24), wool, bevel=0.008))
        parts.append(box("turndown", (-0.44, 0, 0.66), (0.16, 0.95, 0.03), linen, bevel=0.012))
    for o in parts:
        o.parent = emp
    return emp


def ward(night=False, bare=None):
    """A long whitewashed ward: tall windows down the left wall (x = -3.2), iron beds down both sides."""
    Lx, Rx, Y0, Y1, H = -3.2, 3.2, -6.0, 17.0, 5.4
    mid = (Y0 + Y1) / 2
    box("floor", (0, mid, -0.05), (Rx - Lx, Y1 - Y0, 0.1), planks("floor", (0.3, 0.19, 0.11), width=0.16, rough=0.55))
    wall = scanned("wall", "white_stucco", 1.2, tint=(0.95, 0.88, 0.74), rough=0.92, bump=0.15)
    dado = plain("dado", (0.2, 0.26, 0.22), 0.6)
    box("ceiling", (0, mid, H + 0.1), (Rx - Lx + 1, Y1 - Y0, 0.2), wall)
    box("rightwall", (Rx + 0.1, mid, H / 2), (0.2, Y1 - Y0, H), wall)
    box("rightdado", (Rx - 0.005, mid, 0.55), (0.02, Y1 - Y0, 1.1), dado)
    box("endwall", (0, Y1 + 0.1, H / 2), (Rx - Lx + 1, 0.2, H), wall)
    box("backwall", (0, Y0 - 0.1, H / 2), (Rx - Lx + 1, 0.2, H), wall)
    for x in range(-2, 3, 2):  # ceiling beams
        box("beam", (x * 1.4, mid, H - 0.12), (0.22, Y1 - Y0, 0.25), wall)
    # left wall: tall windows with deep reveals
    T, sill, top = 0.45, 0.95, 4.1
    wy = [-2.3 + 2.6 * k for k in range(7)]
    ww = 1.15
    xw = Lx - T / 2
    box("under", (xw, mid, sill / 2), (T, Y1 - Y0, sill), wall)
    box("over", (xw, mid, (top + H) / 2), (T, Y1 - Y0, H - top), wall)
    box("leftdado", (Lx + 0.005, mid, 0.55), (0.02, Y1 - Y0, 1.1), dado)
    edges = [Y0] + [e for y in wy for e in (y - ww / 2, y + ww / 2)] + [Y1]
    for a, b in zip(edges[::2], edges[1::2]):
        box("pier", (xw, (a + b) / 2, (sill + top) / 2), (T, b - a, top - sill), wall)
    frame = plain("frame", (0.82, 0.8, 0.72), 0.5)
    for y in wy:
        for dy in (-ww / 2 + 0.03, 0.0, ww / 2 - 0.03):
            box("mullion", (Lx - T * 0.6, y + dy, (sill + top) / 2), (0.06, 0.05, top - sill), frame)
        for z in (sill + 0.03, sill + 0.8, sill + 1.6, sill + 2.4, top - 0.03):
            box("transom", (Lx - T * 0.6, y, z), (0.06, ww, 0.05), frame)
    if night:
        world((0.02, 0.035, 0.07), 0.25)
        sun = bpy.data.lights.new("moon", "SUN")
        sun.energy, sun.color, sun.angle = 0.35, (0.6, 0.72, 1.0), math.radians(1.0)
    else:
        world((1.0, 0.74, 0.48), 2.2)  # warm evening sky beyond the windows
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy, sun.color, sun.angle = 9.0, (1.0, 0.7, 0.44), math.radians(0.8)
    so = link(bpy.data.objects.new("sun", sun))
    d = Vector((0.86, -0.3, -0.42)).normalized()
    so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    beds = []
    for y in [-1.0 + 2.6 * k for k in range(6)]:
        beds.append(iron_bed(Lx + 1.05, y, head=-1, blanket=bare is None or abs(y - bare) > 0.1))
        beds.append(iron_bed(Rx - 1.05, y, head=+1))
    return beds, (Lx, Rx, H, mid, Y1 - Y0)


def dust(Lx, Rx, H, mid, span, density=0.018):
    """Faint haze so the sun draws beams through the windows."""
    m = bpy.data.materials.new("haze")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (1.0, 0.95, 0.88, 1)
    v.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    box("haze", (0, mid, H / 2), (Rx - Lx - 0.1, span - 0.2, H - 0.05), m)


def motes(center, size, n=260, seed=5):
    """Dust specks hanging in the light: one mesh, drifting slowly over the clip."""
    import bmesh
    r = random.Random(seed)
    bmh = bmesh.new()
    for _ in range(n):
        p = Vector((r.uniform(-1, 1) * size[0], r.uniform(-1, 1) * size[1], r.uniform(-1, 1) * size[2]))
        bmesh.ops.create_icosphere(bmh, subdivisions=1, radius=r.uniform(0.0008, 0.002), matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new("motes")
    bmh.to_mesh(me)
    o = link(bpy.data.objects.new("motes", me))
    o.data.materials.append(plain("mote", (1, 0.95, 0.85), 0.4))  # lit only where the sun catches them
    o.location = center
    o.keyframe_insert("location", frame=1)
    o.location = Vector(center) + Vector((0.06, 0.03, -0.05))
    o.rotation_euler.z = 0.03
    o.keyframe_insert("location", frame=CLIP)
    o.keyframe_insert("rotation_euler", frame=CLIP)
    return o


def lancet(a, b, mat_blade=None):
    """A 19th-century lancet: a short bright blade and a pale bone handle, from grip a toward tip b."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    steel = mat_blade or plain("steel", (0.85, 0.86, 0.88), 0.12, metal=1.0)
    bone_ = plain("bonehandle", (0.85, 0.8, 0.68), 0.45)
    h = rod("handle", a - d * 0.05, a + d * 0.012, 0.0045, bone_, verts=10)
    h.scale = (1.0, 0.45, 1.0)
    bl = rod("blade", a + d * 0.012, b, 0.0028, steel, verts=8)
    bl.scale = (1.0, 0.35, 1.0)
    return h, bl


def notebook(center, yaw, w=0.34, d=0.24, open_=True, tilt=0.0):
    """An open notebook, cream pages with faint ruled lines and illegible ink marks (no readable text)."""
    m = bpy.data.materials.new("page")
    m.use_fake_user = True
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.8
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", 1 / 0.009  # a ruled line every 9 mm
    nt.links.new(sep.outputs[1], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    ln = nt.nodes.new("ShaderNodeMath")
    ln.operation, ln.inputs[1].default_value = "LESS_THAN", 0.08
    nt.links.new(fr.outputs[0], ln.inputs[0])
    # ink: wavy noise strokes sitting on the lines, broken into word-like runs
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260
    nz.inputs["Detail"].default_value = 2
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMath")
    st.operation, st.inputs[1].default_value = "GREATER_THAN", 0.62
    nt.links.new(nz.outputs["Fac"], st.inputs[0])
    band = nt.nodes.new("ShaderNodeMath")
    band.operation, band.inputs[1].default_value = "LESS_THAN", 0.45
    nt.links.new(fr.outputs[0], band.inputs[0])
    ink = nt.nodes.new("ShaderNodeMath")
    ink.operation = "MULTIPLY"
    nt.links.new(st.outputs[0], ink.inputs[0])
    nt.links.new(band.outputs[0], ink.inputs[1])
    c1 = nt.nodes.new("ShaderNodeMix")
    c1.data_type = "RGBA"
    nt.links.new(ln.outputs[0], c1.inputs["Factor"])
    c1.inputs[6].default_value = (0.86, 0.8, 0.66, 1)
    c1.inputs[7].default_value = (0.62, 0.66, 0.72, 1)
    c2 = nt.nodes.new("ShaderNodeMix")
    c2.data_type = "RGBA"
    nt.links.new(ink.outputs[0], c2.inputs["Factor"])
    nt.links.new(c1.outputs[2], c2.inputs[6])
    c2.inputs[7].default_value = (0.05, 0.04, 0.05, 1)
    nt.links.new(c2.outputs[2], b.inputs["Base Color"])
    emp = link(bpy.data.objects.new("notebook", None))
    emp.location = center
    emp.rotation_euler = (tilt, 0, yaw)
    cover = plain("cover", (0.22, 0.08, 0.05), 0.5)
    parts = [box("cover", (0, 0, -0.004), (w + 0.012, d + 0.012, 0.006), cover)]
    for s in ((-1, 1) if open_ else (0,)):
        pg = box("pages", (s * w / 4, 0, 0.004), (w / 2 - 0.006 if open_ else w, d, 0.01), m, rot=(0, -s * 0.05, 0))
        parts.append(pg)
    for o in parts:
        o.parent = emp
    return emp


def inkwell(loc):
    glass = plain("inkglass", (0.1, 0.13, 0.12), 0.08, transmission=0.0)
    cyl("inkwell", loc, 0.035, 0.05, glass, verts=24)
    cyl("inkneck", Vector(loc) + Vector((0, 0, 0.035)), 0.016, 0.02, glass, verts=16)
    cyl("ink", Vector(loc) + Vector((0, 0, 0.046)), 0.012, 0.002, plain("ink", (0.01, 0.01, 0.02), 0.05), verts=16)


def oil_lamp(loc, power=55.0):
    """A small brass oil lamp with a glass chimney; the flame lights the room."""
    loc = Vector(loc)
    brass = plain("brass", (0.75, 0.52, 0.22), 0.3, metal=1.0)
    cyl("lampbase", loc + Vector((0, 0, 0.012)), 0.07, 0.024, brass, verts=24)
    cyl("lampfont", loc + Vector((0, 0, 0.075)), 0.06, 0.1, brass, verts=24, r2=0.035)
    cyl("lampcollar", loc + Vector((0, 0, 0.135)), 0.04, 0.025, brass, verts=20)
    ch = plain("chimney", (1.0, 0.92, 0.8), 0.05, emit=0.6, ecol=(1.0, 0.7, 0.35), alpha=0.25)
    cyl("chimney", loc + Vector((0, 0, 0.22)), 0.035, 0.16, ch, verts=24, r2=0.022)
    f = ball("flame", loc + Vector((0, 0, 0.19)), 0.011, plain("flame", (1, 0.7, 0.3), 0.5, emit=60, ecol=(1.0, 0.62, 0.25)), scale=(1, 1, 2.4), seg=10)
    point("lampflame", loc + Vector((0, 0, 0.2)), power, (1.0, 0.62, 0.3), r=0.07)  # a little soft: no hard blob shadows on the walls
    bpy.data.objects["chimney"].visible_shadow = False
    return f


def chair(loc, yaw):
    wood = planks("chairwood", (0.3, 0.17, 0.08), width=0.4, rough=0.4)
    emp = link(bpy.data.objects.new("chair", None))
    emp.location, emp.rotation_euler.z = loc, yaw
    parts = [box("seat", (0, 0, 0.45), (0.44, 0.42, 0.035), wood, bevel=0.005)]
    for x in (-0.19, 0.19):
        for y in (-0.18, 0.18):
            parts.append(box("leg", (x, y, 0.22), (0.035, 0.035, 0.44), wood))
        parts.append(box("backpost", (x, 0.19, 0.7), (0.035, 0.035, 0.5), wood))
    parts.append(box("backrail", (0, 0.19, 0.88), (0.42, 0.025, 0.09), wood))
    for o in parts:
        o.parent = emp


def table(center, size, top_z=0.76):
    wood = planks("tablewood", (0.36, 0.21, 0.1), width=0.18, rough=0.38)
    cx, cy = center
    box("tabletop", (cx, cy, top_z - 0.02), (size[0], size[1], 0.04), wood, bevel=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("tableleg", (cx + sx * (size[0] / 2 - 0.06), cy + sy * (size[1] / 2 - 0.06), (top_z - 0.04) / 2), (0.05, 0.05, top_z - 0.04), wood)


# ---------------------------------------------------------------- scenes
CLIP = {"1": 150, "2": 240, "3": 180, **{"01-plea": 300, "03-railway": 180, "04-warts": 150, "05-suspicion": 135, "06-prep": 210, "08-writing": 105, "09-fever": 195, "11-caught": 135, "12-transfusion": 180, "13-empty-bed": 120, "14-evidence": 210, "15a-clerk": 135, "15b-crowd": 135, "16-today": 255, "17-lancet": 120}}[args.scene]  # frames at 30 fps
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, CLIP
SUIT = (0.045, 0.04, 0.045)


def move(cam, a, b):
    """Key the camera from pose a (pos, look) at frame 1 to pose b at the last frame; Blender eases both ends."""
    for f, (pos, look) in ((1, a), (CLIP, b)):
        aim_at(cam, pos, look)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves(cam):  # Bezier ease in and out, plus a tiny drift so the frame never feels locked
        for kp in fc.keyframe_points:
            kp.interpolation, kp.easing = "BEZIER", "AUTO"
        n = fc.modifiers.new("NOISE")
        n.scale, n.strength = 90.0, 0.006 if fc.data_path == "location" else 0.0012


# ---------------------------------------------------------------- animation helpers
def fcurves(idblock):
    """Every F-curve of an ID's action (Blender 5 keeps them in layered channel bags)."""
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


def key(rig, f):
    """Key every pose bone's rotation and location at frame f (the pose as it stands now)."""
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_euler", frame=f)
        pb.keyframe_insert("location", frame=f)


def wave(rig, bone, index, amp, period, phase=0.0):
    """A sine added to one rotation channel of a keyed bone: breathing, a writing hand."""
    for fc in fcurves(rig):
        if fc.data_path == f'pose.bones["{bone}"].rotation_euler' and fc.array_index == index:
            m = fc.modifiers.new("FNGENERATOR")
            m.function_type, m.amplitude, m.phase_multiplier = "SIN", amp, TAU / period
            m.phase_offset = phase
            return


def flicker(light, base, amount):
    light.energy = base
    light.keyframe_insert("energy", frame=1)
    for fc in fcurves(light):
        n = fc.modifiers.new("NOISE")
        n.scale, n.strength = 4.0, amount


def idle(rig, seed):
    """Nobody is frozen: breathing (chest and shoulders, a 3-4 s cycle) and slow small head turns.
    The rig must already be keyed (key())."""
    r = random.Random(seed)
    period = r.uniform(95, 120)
    ph = r.uniform(0, TAU)
    wave(rig, "spine03", 0, 0.014, period, ph)
    wave(rig, "spine04", 0, 0.01, period, ph)
    for side in "LR":
        for b in (f"shoulder01.{side}", f"clavicle.{side}"):
            if b in rig.pose.bones:
                wave(rig, b, 0, 0.012, period, ph + 0.4)
    wave(rig, "neck01", 2, 0.025, r.uniform(170, 230), r.uniform(0, TAU))
    wave(rig, "head", 0, 0.012, r.uniform(140, 200), r.uniform(0, TAU))


def stick(obj, rig, bone):
    """Parent a prop to a bone, keeping where it is now: it follows the hand from here on."""
    mw = obj.matrix_world.copy()
    obj.parent, obj.parent_type, obj.parent_bone = rig, "BONE", bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def drape(targets, x0, x1, y0, y1, top, offset=0.06, step=0.02, hang=0.16):
    """A blanket as a heightfield: dropped from above onto the body and the mattress, smoothed, the
    sides hanging over the mattress edges. Built once at frame 1."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [(BVHTree.FromObject(o, dg), o.matrix_world.copy()) for o in targets]  # trees are in object space
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0 + 2 * hang) / step) + 1
    Z = [[top] * ny for _ in range(nx)]
    floor_ = [[top] * ny for _ in range(nx)]
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * step, y0 - hang + j * step
            out_ = max(y0 - y, y - y1, 0.0)
            z = top - out_ * 1.6 if out_ > 0 else top
            for t, mw in trees:
                inv = mw.inverted()
                hit = t.ray_cast(inv @ Vector((x, y, 2.5)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
                if hit[0] is not None:
                    z = max(z, (mw @ hit[0]).z + offset)
            Z[i][j] = floor_[i][j] = z
    for _ in range(6):  # cloth bridges the gaps between the arms and the body
        N = [row[:] for row in Z]
        for i in range(1, nx - 1):
            for j in range(1, ny - 1):
                avg = (Z[i - 1][j] + Z[i + 1][j] + Z[i][j - 1] + Z[i][j + 1]) / 4
                N[i][j] = max(floor_[i][j], 0.5 * Z[i][j] + 0.5 * avg)
        Z = N
    verts = []
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * step, y0 - hang + j * step
            out_ = max(y0 - y, y - y1, 0.0) / hang  # 0 on the mattress, 1 at the hem
            fold = (math.sin(x * 26.0) * 0.6 + math.sin(x * 11.0 + 1.3) * 0.4) * 0.025 * out_  # soft folds where it hangs
            verts.append((x, y + (fold if y > y1 else -fold), Z[i][j]))
    faces = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    me = bpy.data.meshes.new("blanket")
    me.from_pydata(verts, [], faces)
    me.update()
    o = link(bpy.data.objects.new("blanket", me))
    for poly in me.polygons:
        poly.use_smooth = True
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.012
    lumpy(o, 0.15, 0.008)
    return o


# ---------------------------------------------------------------- scenes
FRIEND_SUIT = (0.12, 0.08, 0.05)  # the friend's brown suit, the same in every shot


def carrion(loc, yaw, pose_name, shirt=False, **kw):
    """Daniel Carrión as a generic figure (no likeness): the same body, face sliders, hair and clothes everywhere."""
    if shirt:
        return person(loc, yaw, age="young", age_value=0.46, pose_name=pose_name, clothes=("male_casualsuit01",), shoes=kw.pop("shoes", None),
                      hair="short02", tint={"male_casualsuit01": (0.88, 0.86, 0.8), "short02": CARRION_HAIR}, seed=28, height=0.45, weight=0.35,
                      race=CARRION_RACE, tone=CARRION_SKIN, **kw)
    return person(loc, yaw, age="young", age_value=0.46, pose_name=pose_name, clothes=("male_elegantsuit01",), shoes=kw.pop("shoes", "shoes02"),
                  hair="short02", tint={"male_elegantsuit01": SUIT, "short02": CARRION_HAIR}, seed=28, height=0.45, weight=0.35,
                  race=CARRION_RACE, tone=CARRION_SKIN, **kw)


CARRION_HAIR = (0.012, 0.01, 0.009)
CARRION_RACE = {"asian": 0.6, "caucasian": 0.3, "african": 0.1}  # MakeHuman's "asian" slider stands in for Andean features


def friend(loc, yaw, pose_name, **kw):
    return person(loc, yaw, age="young", age_value=0.5, pose_name=pose_name, clothes=("male_elegantsuit01",), shoes=kw.pop("shoes", "shoes02"),
                  hair="short03", tint={"male_elegantsuit01": FRIEND_SUIT}, seed=41, **kw)


def ease_keys(idblock):
    for fc in fcurves(idblock):
        for kp in fc.keyframe_points:
            kp.interpolation, kp.easing = "BEZIER", "AUTO"


def rest_on(rig, body_objs, z):
    """Lower a lying figure until the lowest point of its evaluated body touches height z."""
    dg = bpy.context.evaluated_depsgraph_get()
    low = 9.0
    for o in body_objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        low = min(low, min((ev.matrix_world @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    rig.location.z += z - low
    bpy.context.view_layer.update()


def scene_1():
    """The ward, 1885: late-afternoon sun through tall windows, dust in the beams; a young man in a dark
    suit raises a small lancet beside a bed where a teenage boy sits and looks up at him. Slow dolly in."""
    beds, (Lx, Rx, H, mid, span) = ward()
    dust(Lx, Rx, H, mid, span)
    motes((-1.4, 0.4, 1.5), (0.8, 0.9, 0.6), n=140)
    bed_y = -1.0 + 2.6  # the boy's bed: left side, the second from the camera
    boy, bbm, _ = person((-2.05, bed_y - 0.3, 0), -0.25, age="young", age_value=0.26, pose_name="sit_bed", clothes=("male_casualsuit01",),
                         shoes=None, hair="short04", tint={"male_casualsuit01": (0.82, 0.78, 0.68)}, seed=14, height=0.3, look=-0.45)
    sit_at(boy, 0.66)
    man, mbm, mobjs = carrion((-0.8, bed_y + 0.25, 0), -1.1, "lancet")
    g = grip(man, "R")
    to_boy = (bone_world(boy, "head") - g).normalized()
    for o in lancet(g - to_boy * 0.01 + Vector((0, 0, 0.005)), g + to_boy * 0.05 + Vector((0, 0, 0.014))):
        stick(o, man, "wrist.R")
    # the gesture: the hand starts lower and rises (eased); the boy starts looking at his knees and looks up
    key(man, CLIP - 20)
    key(boy, CLIP - 10)
    turn(man, "upperarm01.R", (1, 0, 0), 0.32)
    turn(man, "lowerarm01.R", (1, 0, 0), 0.38)
    turn(man, "head", (1, 0, 0), 0.12)
    key(man, 1)
    key(man, 25)
    turn(boy, "neck01", (0, 0, 1), 0.3)
    turn(boy, "head", (1, 0, 0), -0.35 * FWD)
    key(boy, 1)
    key(boy, 40)
    for r, sd in ((man, 3), (boy, 9)):
        ease_keys(r)
        idle(r, sd)
    area("fill", (1.2, -1.5, 2.0), (-1.4, bed_y, 1.2), 3.0, 60, (1.0, 0.85, 0.7))
    # low eye level, 40 mm, dollying in along the row of beds
    look0, look1 = (-1.42, bed_y - 0.05, 1.02), (-1.45, bed_y, 1.04)
    p0, p1 = (-0.6, -1.4, 1.42), (-0.8, -0.6, 1.4)
    cam = camera(p0, look0, 40)
    move(cam, (p0, look0), (p1, look1))


def scene_2():
    """The inoculation, told with objects: his shirt sleeve rolled to the shoulder, a friend's hand in a pencil
    grip bringing a lancet to the upper arm; the notebook and inkwell on the table. Shallow focus. No wound, no blood."""
    world((0.9, 0.7, 0.5), 0.2)
    box("floor", (0, 0, -0.05), (12, 12, 0.1), planks("floor", (0.3, 0.19, 0.11), width=0.16, rough=0.55))
    wall = scanned("wall", "white_stucco", 1.2, tint=(0.95, 0.88, 0.74), rough=0.92, bump=0.15)
    box("backwall", (0, 2.6, 2.5), (12, 0.2, 5), wall)
    box("sidewall", (3.0, 0, 2.5), (0.2, 12, 5), wall)
    T = 0.76
    table((0, 0.55), (1.3, 0.8), T)
    chair((0, -0.05, 0), PI)
    # Carrión seated, facing +y (his left side toward -x), forearm on the table
    man, mbm, mobjs = carrion((0, 0.0, 0), PI, "rest_arm", shirt=True)
    sit_at(man, 0.5)
    roll_sleeve(man, mbm, mobjs["male_casualsuit01"], "L", (0.88, 0.86, 0.8), upper=True)
    sh = bone_world(man, "upperarm01.L", tail=False)
    el = bone_world(man, "upperarm01.L")
    d = (el - sh).normalized()
    out = Vector((sh.x - bone_world(man, "spine03").x, 0, 0)).normalized()  # away from his body
    target = sh + d * 0.085 + out * 0.045  # the deltoid's outer face
    # the friend standing behind his left shoulder, reaching in
    fr, fbm, fobjs = friend((-0.55, -0.45, 0), PI * 0.75, "reach")
    g = grip(fr, "R")
    lift = Vector((-0.02, -0.04, 0.03))
    fr.location += target + out * 0.06 + lift - g  # the body is placed once; only the arm moves
    bpy.context.view_layer.update()
    g = (bone_world(fr, "finger2-3.R") + bone_world(fr, "finger1-3.R")) / 2
    for o in lancet(g, target + out * 0.004):
        stick(o, fr, "wrist.R")
    # the arm: hovering at frame 1, brought in until the point just meets the skin, held
    key(fr, CLIP - 60)
    turn(fr, "upperarm01.R", (0, 0, 1), 0.12)
    turn(fr, "lowerarm01.R", (1, 0, 0), -0.15)
    key(fr, 1)
    key(fr, 30)
    ease_keys(fr)
    key(man, 1)
    idle(man, 5)
    idle(fr, 11)
    nb_c = Vector((0.12, 0.45, T + 0.008))
    notebook(tuple(nb_c), 0.2)
    inkwell((0.42, 0.38, T + 0.025))
    rod("pen", (0.45, 0.33, T + 0.06), (0.58, 0.2, T + 0.005), 0.004, plain("penholder", (0.08, 0.05, 0.03), 0.4), verts=8)
    area("window", (-2.4, 1.4, 2.2), (0, 0.2, 1.1), 2.5, 520, (1.0, 0.78, 0.52), sy=1.6)
    area("fill", (-1.2, -1.6, 1.6), (0, 0.0, 1.1), 1.5, 50, (1.0, 0.88, 0.75))
    look = target + Vector((0, 0.02, -0.03))
    p0 = target + Vector((-0.75, 0.55, 0.2))
    p1 = target + Vector((-0.58, 0.42, 0.14))
    cam = camera(tuple(p0), tuple(look), 55, dof=(look - p0).length, fstop=2.0)
    move(cam, (tuple(p0), tuple(look)), (tuple(p1), tuple(look)))
    fc = cam.data.dof
    fc.focus_distance = (look - p0).length
    fc.keyframe_insert("focus_distance", frame=1)
    fc.focus_distance = (look - p1).length
    fc.keyframe_insert("focus_distance", frame=CLIP)


def scene_3():
    """Night, oil-lamp light: Carrión lies pale in bed and turns his head toward his friend, who sits beside the
    pillow writing in the notebook on his knee. Side-on at mattress height, 50 mm."""
    man, mbm, mobjs, bed_y, Lx = sickbed()
    pale(mbm)
    key(man, 1)
    key(man, 50)
    turn(man, "neck01", (0, 0, 1), -0.14)  # a slight turn toward his friend
    turn(man, "head", (0, 0, 1), -0.08)
    key(man, CLIP - 30)
    ease_keys(man)
    idle(man, 7)
    head = bone_world(man, "head")
    cx, cy = head.x + 0.48, bed_y + 0.74  # the friend's chair by the pillow, on the camera's side of the bed
    chair((cx, cy, 0), PI)
    fr, fbm, fobjs = friend((cx, cy - 0.02, 0), 0.0, "write")
    sit_at(fr, 0.5)
    flat(fr, "L")
    g = grip(fr, "R")
    wl = bone_world(fr, "wrist.L", tail=False)
    page_z = max(min(wl.z, g.z) - 0.03, 0.715)  # on the blanket at the bed's edge, his writing surface
    nb_c = (wl + g) / 2
    nb = notebook((nb_c.x, nb_c.y, page_z), 0.1)
    stick(nb, fr, "wrist.L")
    pen = rod("pen", g + Vector((0.01, 0.025, 0.08)), Vector((g.x, g.y - 0.008, page_z + 0.012)), 0.0035, plain("penholder", (0.08, 0.05, 0.03), 0.4), verts=8)
    stick(pen, fr, "wrist.R")
    fh = bone_world(fr, "head")
    point("facefill", (fh.x - 0.25, bed_y + 0.35, fh.z + 0.1), 10, (1.0, 0.7, 0.42), r=0.15)  # lamp light on his face
    key(fr, 1)  # writing: along the line and back for the next, small letter strokes on top
    for f in range(1, CLIP + 1, 45):
        turn(fr, "lowerarm01.R", (0, 0, 1), -0.09)
        key(fr, f + 38)
        turn(fr, "lowerarm01.R", (0, 0, 1), 0.09)
        key(fr, f + 44)
    ease_keys(fr)
    wave(fr, "wrist.R", 0, 0.07, 7, 0.8)
    wave(fr, "wrist.R", 2, 0.04, 11, 0.2)
    idle(fr, 13)
    inkwell((BEDSIDE[0].x + 0.08, BEDSIDE[0].y + 0.06, 0.72))
    area("warmfill", (cx - 0.2, bed_y - 1.6, 1.1), (cx - 0.25, bed_y + 0.3, 0.85), 0.8, 8, (1.0, 0.72, 0.45))
    look0, look1 = (head.x + 0.25, bed_y + 0.28, 0.82), (head.x + 0.23, bed_y + 0.3, 0.83)
    p0, p1 = (head.x + 1.7, bed_y + 0.95, 1.55), (head.x + 1.55, bed_y + 0.88, 1.5)  # from the foot end: both faces in profile to three-quarter
    cam = camera(p0, look0, 50)
    move(cam, (p0, look0), (p1, look1))


# ---------------------------------------------------------------- more poses
POSES.update({
    "plead": {"upperarm01.L": (0.25, 0.45, -0.85), "lowerarm01.L": (-0.15, 0.95, 0.25), "upperarm01.R": (0.25, 0.45, -0.85), "lowerarm01.R": (-0.1, 0.95, 0.3),
              "upperleg01.L": (0.07, 0.05, -1), "upperleg01.R": (0.05, -0.04, -1), "lean": 0.08},
    "arms_folded": {"upperarm01.L": (0.15, 0.3, -1), "lowerarm01.L": (-1, 0.35, 0.15), "upperarm01.R": (0.15, 0.32, -1), "lowerarm01.R": (-1, 0.3, 0.2),
                    "upperleg01.L": (0.08, 0.02, -1), "upperleg01.R": (0.05, -0.03, -1)},
    "dig": {"upperarm01.L": (0.1, 0.6, -0.65), "lowerarm01.L": (-0.15, 0.8, 0.2), "upperarm01.R": (0.1, 0.55, -0.7), "lowerarm01.R": (-0.2, 0.8, 0.15),
            "upperleg01.L": (0.06, 0.3, -1), "lowerleg01.L": (0, 0.05, -1), "upperleg01.R": (0.05, -0.2, -1), "lean": 0.35},
    "shoulder_load": {"upperarm01.L": (0.12, 0.1, -1), "lowerarm01.L": (0.05, 0.3, -1), "upperarm01.R": (0.5, 0.1, 0.4), "lowerarm01.R": (-0.6, 0.2, 0.7),
                      "upperleg01.L": (0.03, 0.3, -1), "lowerleg01.L": (0, 0.15, -1), "upperleg01.R": (0.03, -0.22, -1), "lowerleg01.R": (0, -0.5, -1)},
    "roll_sleeve": {"upperarm01.L": (0.25, 0.55, -0.75), "lowerarm01.L": (-0.1, 1, 0.05), "upperarm01.R": (0.12, 0.55, -0.85), "lowerarm01.R": (-0.85, 0.6, 0.1),
                    "upperleg01.L": (0.12, 1, -0.05), "lowerleg01.L": (0.0, 0.1, -1), "upperleg01.R": (0.12, 1, -0.05), "lowerleg01.R": (0.0, 0.1, -1), "nod": 0.35},
    "newspaper": {"upperarm01.L": (0.2, 0.5, -0.85), "lowerarm01.L": (-0.3, 0.9, 0.35), "upperarm01.R": (0.2, 0.5, -0.85), "lowerarm01.R": (-0.3, 0.9, 0.35),
                  "upperleg01.L": (0.07, 0.03, -1), "upperleg01.R": (0.05, -0.03, -1), "nod": 0.4},
    "stamp": {"upperarm01.L": (0.2, 0.4, -1), "lowerarm01.L": (-0.3, 1, -0.2), "upperarm01.R": (0.15, 0.6, -0.75), "lowerarm01.R": (-0.15, 0.85, 0.3),
              "upperleg01.L": (0.12, 1, -0.05), "lowerleg01.L": (0.0, 0.1, -1), "upperleg01.R": (0.12, 1, -0.05), "lowerleg01.R": (0.0, 0.1, -1), "lean": 0.12, "nod": 0.4},
})


# ---------------------------------------------------------------- more people
def friend2(loc, yaw, pose_name, **kw):
    """The second friend: grey suit, lighter build, the same in every shot."""
    return person(loc, yaw, age="young", age_value=0.48, pose_name=pose_name, clothes=("male_elegantsuit01",), shoes=kw.pop("shoes", "shoes02"),
                  hair="short01", tint={"male_elegantsuit01": (0.2, 0.2, 0.22)}, seed=57, weight=0.3, **kw)


ELDER_LOOK = {61: ((0.42, 0.4, 0.38), "beard"), 73: ((0.58, 0.56, 0.53), "moustache"), 77: ((0.34, 0.32, 0.3), "moustache"),
              101: ((0.4, 0.38, 0.36), "moustache")}


def elder(loc, yaw, pose_name, seed, suit=(0.07, 0.07, 0.08), **kw):
    """A senior 1880s doctor or official: grey or white hair, beard or moustache, dark frock-coat suit."""
    hc, style = ELDER_LOOK.get(seed, ((0.55, 0.53, 0.5), "moustache"))
    rig, bm, objs = person(loc, yaw, age="old", pose_name=pose_name, clothes=("male_elegantsuit01",), shoes=kw.pop("shoes", "shoes02"),
                           hair="short01", tint={"male_elegantsuit01": suit, "short01": hc}, seed=seed, weight=0.55, **kw)
    facial_hair(rig, objs, style, hc)
    return rig, bm, objs


def facial_hair(rig, objs, style, col):
    """A period beard, moustache or sideburns, modelled as soft lumps and stuck to the head bone (moves with it)."""
    e, f, up = face_frame(rig, objs)
    side = f.cross(up)
    fur = plain("whiskers", tuple(c * 0.55 for c in col), 0.9, sheen=0.25)
    face = Matrix((side, f, up)).transposed()  # lumps are shaped in face axes (x across, y forward, z up), whatever the yaw
    parts = []
    for s_ in (-1, 1):  # moustache lobes under the nose
        mo = ball("moustache", e - up * 0.066 + f * 0.082 + side * s_ * 0.019, 0.016, fur, scale=(1.4, 0.6, 0.5), seg=12)
        mo.rotation_euler = (face @ Matrix.Rotation(s_ * 0.3, 3, "Y")).to_euler()
        parts.append(mo)
    if style == "beard":
        parts.append(lumpy(ball("beard", e - up * 0.14 + f * 0.04, 0.055, fur, scale=(0.95, 0.68, 1.0), seg=20), 0.02, 0.006))
    if style in ("beard", "sideburns"):
        for s_ in (-1, 1):
            parts.append(ball("sideburn", e - up * 0.06 + f * 0.0 + side * s_ * 0.068, 0.026, fur, scale=(0.6, 0.9, 1.5), seg=12))
    if style == "sideburns":  # mutton-chop sideburns only: drop the moustache lobes
        for o in parts[:2]:
            bpy.data.objects.remove(o)
        parts = parts[2:]
    for o in parts[2 if style != "sideburns" else 0:]:
        o.rotation_euler = face.to_euler()
    for o in parts:
        stick(o, rig, "head")


def shake_head(rig, f0, f1, amp=0.22, period=14):
    """'No': the head turns side to side between frames f0 and f1."""
    key(rig, 1)
    key(rig, f0)
    sgn = 1
    for f in range(f0 + period // 2, f1, period):
        turn(rig, "neck01", (0, 0, 1), sgn * amp)
        key(rig, f)
        turn(rig, "neck01", (0, 0, 1), -sgn * amp)
        sgn = -sgn
    key(rig, f1)


def jaundice(bm, f0, f1, sweat=True):
    """Skin turning faintly yellow between frames f0 and f1, with a sweat sheen (keyed on the skin shader)."""
    for slot in bm.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        m = m.copy()
        slot.material = m
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None or not b.inputs["Base Color"].links:
            continue
        src = b.inputs["Base Color"].links[0].from_socket
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        nt.links.new(src, mx.inputs[6])
        mx.inputs[7].default_value = (1.0, 0.86, 0.52, 1)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        mx.inputs["Factor"].default_value = 0.15
        mx.inputs["Factor"].keyframe_insert("default_value", frame=f0)
        mx.inputs["Factor"].default_value = 0.85
        mx.inputs["Factor"].keyframe_insert("default_value", frame=f1)
        if sweat:
            b.inputs["Roughness"].default_value = 0.3
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.35
                b.inputs["Coat Roughness"].default_value = 0.15


def shiver(rig):
    """Fever chills: quick small tremors in the trunk, shoulders and head."""
    r = random.Random(5)
    for bone, i, a, p in (("spine03", 0, 0.008, 4.5), ("spine04", 2, 0.006, 5.5), ("neck01", 2, 0.012, 3.8), ("shoulder01.L", 0, 0.01, 5.0),
                          ("shoulder01.R", 0, 0.01, 4.2)):
        if bone in rig.pose.bones:
            wave(rig, bone, i, a, p, r.uniform(0, TAU))


# ---------------------------------------------------------------- more props and sets
def room(w, d, h, wall_tint=(0.95, 0.88, 0.74), window=None, dado_col=(0.22, 0.27, 0.23)):
    """A plain whitewashed room centred on the origin: floor boards, a painted dado. `window` = (x, z, width,
    height): an opening in the back wall (y = d/2) onto the sky."""
    box("floor", (0, 0, -0.05), (w + 2, d + 2, 0.1), planks("floor", (0.3, 0.19, 0.11), width=0.16, rough=0.55))
    wall = scanned("wall", "white_stucco", 1.2, tint=wall_tint, rough=0.92, bump=0.15)
    box("ceiling", (0, 0, h + 0.1), (w + 2, d + 2, 0.2), wall)
    dado = plain("dado", dado_col, 0.6)
    for sx in (-1, 1):
        box("sidewall", (sx * (w / 2 + 0.1), 0, h / 2), (0.2, d + 2, h), wall)
        box("sidedado", (sx * (w / 2 - 0.005), 0, 0.5), (0.01, d, 1.0), dado)
    box("frontwall", (0, -d / 2 - 0.1, h / 2), (w + 2, 0.2, h), wall)
    yb = d / 2 + 0.1
    if window:
        x, z, ww, wh = window
        lw = x - ww / 2 + w / 2 + 1
        rw = w / 2 + 1 - x - ww / 2
        box("bw_l", (-w / 2 - 1 + lw / 2, yb, h / 2), (lw, 0.2, h), wall)
        box("bw_r", (w / 2 + 1 - rw / 2, yb, h / 2), (rw, 0.2, h), wall)
        box("bw_b", (x, yb, (z - wh / 2) / 2), (ww, 0.2, z - wh / 2), wall)
        box("bw_t", (x, yb, (z + wh / 2 + h) / 2), (ww, 0.2, h - z - wh / 2), wall)
        frame = plain("frame", (0.82, 0.8, 0.72), 0.5)
        for dx in (-ww / 2, 0, ww / 2):
            box("mullion", (x + dx, yb, z), (0.05, 0.08, wh), frame)
        for dz in (-wh / 2, 0, wh / 2):
            box("transom", (x, yb, z + dz), (ww, 0.08, 0.05), frame)
    else:
        box("backwall", (0, yb, h / 2), (w + 2, 0.2, h), wall)
    box("backdado", (0, d / 2 - 0.005, 0.5), (w, 0.01, 1.0), dado)


def framed(loc, yaw, w, h, kind="diploma", seed=1):
    """A framed diploma or anatomical chart: parchment with illegible ruled marks or a faint figure. No text."""
    r = random.Random(seed)
    emp = link(bpy.data.objects.new("frame", None))
    emp.location, emp.rotation_euler.z = loc, yaw
    wood = plain("framewood", (0.12, 0.06, 0.03), 0.4)
    parch = plain("parchment", (0.86, 0.79, 0.62), 0.85)
    ink = plain("chartink", (0.3, 0.16, 0.09), 0.8)
    parts = [box("fr", (0, 0, 0), (w, 0.03, h), wood, bevel=0.006), box("pa", (0, -0.017, 0), (w - 0.06, 0.004, h - 0.06), parch)]
    if kind == "diploma":
        parts.append(box("seal", (w * 0.25, -0.02, -h * 0.28), (0.05, 0.004, 0.05), plain("seal", (0.55, 0.06, 0.05), 0.5)))
        for k in range(5):  # ruled lines of illegible script
            parts.append(box("line", (r.uniform(-0.02, 0.02), -0.02, h * 0.25 - k * h * 0.11), (w * r.uniform(0.45, 0.7), 0.002, 0.006), ink))
    else:  # an anatomical figure: head, spine, ribs, limbs, drawn in brown ink
        z0 = -h * 0.3
        parts.append(ball("ah", (0, -0.02, z0 + h * 0.62), w * 0.07, ink, scale=(1, 0.05, 1.2), seg=12))
        parts.append(box("asp", (0, -0.02, z0 + h * 0.36), (0.012, 0.002, h * 0.42), ink))
        for k in range(6):
            parts.append(box("arib", (0, -0.02, z0 + h * (0.5 - k * 0.035)), (w * (0.22 - k * 0.012), 0.002, 0.008), ink))
        for s_ in (-1, 1):
            parts.append(box("aleg", (s_ * w * 0.06, -0.02, z0 - h * 0.05), (0.01, 0.002, h * 0.36), ink))
            parts.append(box("aarm", (s_ * w * 0.16, -0.02, z0 + h * 0.36), (0.01, 0.002, h * 0.3), ink))
    for o in parts:
        o.parent = emp
    return emp


def jar_shelf(loc, yaw, w=1.0, seed=5):
    """A wall shelf of apothecary jars and a few books."""
    r = random.Random(seed)
    emp = link(bpy.data.objects.new("jarshelf", None))
    emp.location, emp.rotation_euler.z = loc, yaw
    wood = planks("shelfwood", (0.25, 0.14, 0.07), width=0.4, rough=0.45)
    glass = plain("jarglass", (0.92, 0.95, 0.93), 0.05, transmission=1.0)
    liquids = [(0.55, 0.3, 0.05), (0.15, 0.3, 0.12), (0.5, 0.42, 0.25), (0.35, 0.08, 0.05)]
    parts = [box("shelfboard", (0, 0, 0), (w, 0.22, 0.025), wood)]
    x = -w / 2 + 0.06
    while x < w / 2 - 0.08:
        if r.random() < 0.7:
            rr, hh = r.uniform(0.03, 0.05), r.uniform(0.1, 0.2)
            parts.append(cyl("jar", (x, 0, 0.012 + hh / 2), rr, hh, glass, verts=16))
            parts.append(cyl("liquid", (x, 0, 0.012 + hh * 0.35), rr * 0.9, hh * 0.6, plain("liquid", r.choice(liquids), 0.2), verts=16))
            parts.append(cyl("lid", (x, 0, 0.012 + hh + 0.01), rr * 1.05, 0.02, plain("cork", (0.45, 0.32, 0.18), 0.8), verts=16))
            x += rr * 2 + 0.03
        else:
            bw = r.uniform(0.03, 0.05)
            parts.append(box("book", (x, 0, 0.14), (bw, 0.18, 0.25), plain("spine", r.choice([(0.35, 0.08, 0.06), (0.1, 0.18, 0.12), (0.3, 0.22, 0.1)]), 0.7)))
            x += bw + 0.005
    for o in parts:
        o.parent = emp
    return emp


def glass_cabinet(loc, yaw, w=0.9, h=1.9, seed=7):
    """A glass-fronted medicine cabinet with jars and bottles on its shelves."""
    emp = link(bpy.data.objects.new("cabinet", None))
    emp.location, emp.rotation_euler.z = loc, yaw
    wood = planks("cabwood", (0.22, 0.12, 0.06), width=0.5, rough=0.4)
    glass = plain("cabglass", (0.95, 0.97, 0.98), 0.02, transmission=1.0)
    d = 0.38
    parts = [box("cb", (0, 0.17, h / 2), (w, 0.03, h), wood), box("ctop", (0, 0, h), (w + 0.04, d + 0.04, 0.04), wood),
             box("cbase", (0, 0, 0.1), (w, d, 0.2), wood)]
    for s_ in (-1, 1):
        parts.append(box("cside", (s_ * w / 2, 0, h / 2), (0.03, d, h), wood))
        parts.append(box("cdoor", (s_ * w / 4, -d / 2, h / 2 + 0.1), (w / 2 - 0.02, 0.006, h - 0.25), glass))
        parts.append(box("cstile", (s_ * w / 4, -d / 2 - 0.006, h / 2 + 0.1), (w / 2 - 0.02, 0.01, 0.03), wood))
    parts.append(box("cmid", (0, -d / 2 - 0.006, h / 2 + 0.1), (0.03, 0.012, h - 0.25), wood))
    for k, z in enumerate((0.55, 1.0, 1.45)):
        parts.append(box("cshelf", (0, 0, z - 0.012), (w - 0.04, d - 0.04, 0.02), wood))
        js = jar_shelf((0, 0, z), 0.0, w=w - 0.1, seed=seed + k)
        js.parent = emp
        js.location = (0, 0, z)
    for o in parts:
        o.parent = emp
    return emp


def curtains(x, y, z, ww, wh, col=(0.38, 0.12, 0.08)):
    """Heavy period curtains pulled to the sides of a window, with a valance."""
    cloth = scanned("curtain", "rough_linen", 0.5, tint=col, rough=0.95, bump=0.8)
    for s_ in (-1, 1):
        c = box("curtain", (x + s_ * (ww / 2 + 0.12), y - 0.08, z), (0.3, 0.08, wh + 0.5), cloth, bevel=0.02)
        lumpy(c, 0.06, 0.05)
    box("valance", (x, y - 0.1, z + wh / 2 + 0.2), (ww + 0.6, 0.06, 0.25), cloth, bevel=0.01)


def desk_papers(c, seed=2):
    """Loose papers, a stack, a pen on a desk top at c (x, y, z)."""
    r = random.Random(seed)
    paper = plain("paper", (0.9, 0.87, 0.78), 0.8)
    c = Vector(c)
    for j in range(r.randint(5, 9)):
        box("paper", c + Vector((0, 0, 0.002 + 0.003 * j)), (0.21, 0.29, 0.002), paper, rot=(0, 0, r.uniform(-0.15, 0.15)))
    for k in range(2):
        box("loose", c + Vector((0.28 + 0.1 * k, -0.05 * k, 0.002)), (0.21, 0.29, 0.002), paper, rot=(0, 0, r.uniform(-0.6, 0.6)))


def dress(w, d, h, seed=1, window=None, cabinet=True, chart=True):
    """Period dressing for a plain room from room(): diplomas on the back wall, an anatomical chart and a jar shelf
    on the left wall, a glass medicine cabinet on the right, curtains at the window. Nothing has text."""
    by, lx, rx = d / 2 - 0.02, -w / 2 + 0.02, w / 2 - 0.02
    wx = window[0] if window else 99
    for k, x in enumerate((-w * 0.34, -w * 0.2, -w * 0.04, w * 0.12, w * 0.28)):
        if abs(x - wx) > (window[2] / 2 + 0.45 if window else 0):
            framed((x, by, 1.8 + 0.14 * (k % 2)), 0.0, 0.5, 0.38, "diploma", seed + k)
    if not window or abs(w * 0.36 - wx) > window[2] / 2 + 0.5:
        framed((w * 0.4, by, 1.75), 0.0, 0.55, 0.85, "chart", seed + 8)
    for k, x in enumerate((-w * 0.25, 0.0, w * 0.25)):  # the front wall too, for cameras that look that way
        framed((x, -by, 1.75 + 0.12 * (k % 2)), PI, 0.5, 0.38 if k != 1 else 0.7, "diploma" if k != 1 else "chart", seed + 20 + k)
    if chart:
        framed((lx, -d * 0.1, 1.6), PI / 2, 0.55, 0.85, "chart", seed + 9)  # yaw +90: faces +x, into the room
    if not cabinet:
        framed((rx, -d * 0.15, 1.7), -PI / 2, 0.6, 0.45, "diploma", seed + 12)
        jar_shelf((rx - 0.11, d * 0.1, 1.4), -PI / 2, w=1.0, seed=seed + 13)
    jar_shelf((lx + 0.11, d * 0.22, 1.45), PI / 2, w=1.1, seed=seed + 3)
    if cabinet:
        glass_cabinet((rx - 0.2, d * 0.25, 0), -PI / 2, seed=seed + 5)
    if window:
        x, z, ww, wh = window
        curtains(x, d / 2, z, ww, wh)


def bookshelf(loc, yaw, w=1.2, h=2.0, seed=3):
    """Shelves of plain cloth-bound books: coloured spines, no titles."""
    r = random.Random(seed)
    wood = planks("shelfwood", (0.25, 0.14, 0.07), width=0.4, rough=0.45)
    emp = link(bpy.data.objects.new("shelf", None))
    emp.location, emp.rotation_euler.z = loc, yaw
    parts = [box("back", (0, 0.15, h / 2), (w, 0.02, h), wood)]
    for sx in (-1, 1):
        parts.append(box("side", (sx * w / 2, 0, h / 2), (0.03, 0.32, h), wood))
    cols = [(0.35, 0.08, 0.06), (0.1, 0.18, 0.12), (0.12, 0.1, 0.2), (0.3, 0.22, 0.1), (0.18, 0.06, 0.05), (0.08, 0.08, 0.08)]
    for k in range(5):
        z = 0.05 + k * h / 5
        parts.append(box("board", (0, 0, z), (w, 0.32, 0.025), wood))
        x = -w / 2 + 0.03
        while x < w / 2 - 0.06:
            bw, bh = r.uniform(0.025, 0.055), r.uniform(0.22, 0.32)
            parts.append(box("book", (x + bw / 2, -0.01, z + 0.013 + bh / 2), (bw, 0.24, bh), plain("spine", r.choice(cols), 0.7)))
            x += bw + 0.003
    for o in parts:
        o.parent = emp
    return emp


def casebook(center, yaw, cover):
    """An open hospital case book: a larger notebook in a different cloth cover."""
    e = notebook(center, yaw, w=0.42, d=0.3)
    for c in e.children:
        if c.name.startswith("cover"):
            c.data.materials[0] = plain("casecover", cover, 0.6)
    return e


def closed_book(center, yaw, cover=(0.22, 0.08, 0.05), size=(0.18, 0.24, 0.025)):
    o = box("closedbook", center, size, plain("closedcover", cover, 0.5), rot=(0, 0, yaw), bevel=0.003)
    box("closedpages", center, (size[0] - 0.008, size[1] + 0.002, size[2] - 0.006), plain("pageedge", (0.85, 0.8, 0.68), 0.8), rot=(0, 0, yaw))
    return o


def tray(loc, with_lancet=True):
    """An enamel instrument tray: a lancet and a small glass dish."""
    loc = Vector(loc)
    enamel = plain("enamel", (0.86, 0.86, 0.82), 0.25)
    box("tray", loc + Vector((0, 0, 0.008)), (0.3, 0.2, 0.012), enamel, bevel=0.004)
    for sx in (-1, 1):
        box("traylip", loc + Vector((sx * 0.15, 0, 0.018)), (0.01, 0.2, 0.02), enamel)
        box("traylip", loc + Vector((0, sx * 0.1, 0.018)), (0.3, 0.01, 0.02), enamel)
    glass = plain("dishglass", (0.95, 0.97, 1.0), 0.03, transmission=1.0)
    cyl("dish", loc + Vector((0.07, 0.02, 0.026)), 0.045, 0.018, glass, verts=32)
    if with_lancet:
        lancet(loc + Vector((-0.1, -0.03, 0.02)), loc + Vector((0.02, 0.01, 0.02)))


def newspaper(rig, w=0.38, h=0.28):
    """A broadsheet held in both hands: grey bands, no legible text."""
    l, r_ = hand(rig, "L"), hand(rig, "R")
    c = (l + r_) / 2 + Vector((0, 0, 0.06))
    m = bpy.data.materials.new("newsprint")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    co = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 30
    nt.links.new(co.outputs["Object"], wv.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (0.82, 0.8, 0.72, 1)
    mx.inputs[7].default_value = (0.55, 0.54, 0.5, 1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    across = l - r_
    yaw = math.atan2(across.y, across.x)
    o = box("newspaper", c, (max(w, across.length + 0.06), 0.004, h), m, rot=(0.25, 0, yaw))
    stick(o, rig, "wrist.R")
    return o


def portrait_silhouette(loc, yaw):
    """A framed portrait that is only a dark silhouette: no face, no likeness."""
    emp = link(bpy.data.objects.new("portrait", None))
    emp.location, emp.rotation_euler.z = loc, yaw
    gold = plain("frame_gilt", (0.7, 0.52, 0.22), 0.35, metal=1.0)
    parts = [box("pframe", (0, 0, 0), (0.34, 0.03, 0.44), gold, bevel=0.01),
             box("pmat", (0, -0.016, 0), (0.28, 0.004, 0.38), plain("pmat", (0.85, 0.82, 0.74), 0.8))]
    sil = plain("silhouette", (0.06, 0.05, 0.05), 0.7)
    parts.append(ball("phead", (0, -0.02, 0.06), 0.065, sil, scale=(0.85, 0.1, 1.1), seg=20))
    parts.append(ball("pshoulders", (0, -0.02, -0.13), 0.13, sil, scale=(1.0, 0.1, 0.55), seg=20))
    for o in parts:
        o.parent = emp
    return emp


def peru_flag(loc, h=0.32, yaw=0.0):
    """A small desk flag of Peru: vertical red, white, red bands (the plain civil flag, no coat of arms)."""
    loc = Vector(loc)
    metal = plain("flagpole", (0.75, 0.75, 0.75), 0.25, metal=1.0)
    cyl("flagbase", loc + Vector((0, 0, 0.008)), 0.035, 0.016, metal, verts=20)
    rod("flagpole", loc, loc + Vector((0, 0, h)), 0.003, metal)
    red, wht = plain("flagred", (0.78, 0.04, 0.06), 0.7), plain("flagwhite", (0.95, 0.95, 0.93), 0.7)
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    for k, m in enumerate((red, wht, red)):
        box("flagband", loc + d * (0.03 + 0.06 * k) + Vector((0, 0, h - 0.06)), (0.06, 0.003, 0.12), m, rot=(0, 0, yaw))


def candle(loc, power=6.0):
    loc = Vector(loc)
    cyl("candle", loc + Vector((0, 0, 0.06)), 0.022, 0.12, plain("wax", (0.95, 0.92, 0.84), 0.5, sheen=0.3), verts=20)
    ball("cflame", loc + Vector((0, 0, 0.135)), 0.007, plain("cflame", (1, 0.7, 0.3), 0.5, emit=40, ecol=(1.0, 0.65, 0.3)), scale=(1, 1, 2.2), seg=10)
    li = point("candleflame", loc + Vector((0, 0, 0.14)), power, (1.0, 0.65, 0.3), r=0.01)
    flicker(li.data, power, power * 0.15)


def terrain(size=900):
    """An Andean valley: steep slopes either side of a river floor, rock and dry ground."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=320, y_subdivisions=320, size=size)
    g = bpy.context.active_object
    g.name = "valley"
    for v in g.data.vertices:
        x, y = v.co.x, v.co.y
        across = abs(x + 0.08 * y)  # the valley runs roughly along y
        v.co.z = 0.0018 * across ** 2 + 8 * math.sin(y * 0.03 + 1.3) + 5 * math.sin(x * 0.05 + y * 0.02)
    d = g.modifiers.new("rough", "DISPLACE")
    tx = bpy.data.textures.new("ridges", "CLOUDS")
    tx.noise_scale, tx.noise_depth = 18.0, 4
    d.texture, d.strength = tx, 9.0
    bpy.ops.object.shade_smooth()
    g.data.materials.append(scanned("rock", "rock_face_03", 30.0, tint=(0.75, 0.66, 0.55), bump=0.6))
    return g


def ground_z(obj, x, y):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    t = BVHTree.FromObject(obj, dg)
    inv = obj.matrix_world.inverted()
    hit = t.ray_cast(inv @ Vector((x, y, 500)), Vector((0, 0, -1)))
    return (obj.matrix_world @ hit[0]).z if hit[0] is not None else 0.0


def tent(loc, yaw, w=2.4, d=3.0, h=1.8, col=(0.78, 0.72, 0.58)):
    me = bpy.data.meshes.new("tent")
    v = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (0, -d / 2, h), (-w / 2, d / 2, 0), (w / 2, d / 2, 0), (0, d / 2, h)]
    me.from_pydata(v, [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)])
    o = link(bpy.data.objects.new("tent", me))
    o.location, o.rotation_euler.z = loc, yaw
    o.data.materials.append(scanned("canvas", "rough_linen", 0.6, tint=col, rough=0.9, bump=0.6))
    return o


def small_room_evening():
    room(4, 4, 3.2, window=(1.0, 1.8, 1.0, 1.6))
    dress(4, 4, 3.2, seed=31, window=(1.0, 1.8, 1.0, 1.6), cabinet=False)  # a student's room: certificates, a chart, a shelf
    world((0.25, 0.3, 0.5), 0.5)  # dusk beyond the window
    table((0, 0.5), (1.2, 0.75), 0.76)
    oil_lamp((0.4, 0.75, 0.76), power=120)
    flicker(bpy.data.objects["lampflame"].data, 120, 15)
    scene.view_settings.exposure = 0.9


def doctors_desk():
    room(5, 5, 3.6)
    dress(5, 5, 3.6, seed=21)
    world((0.02, 0.03, 0.06), 0.2)
    table((0, 0.4), (1.5, 0.8), 0.76)
    casebook((-0.26, 0.38, 0.77), 0.05, (0.15, 0.2, 0.3))
    casebook((0.26, 0.36, 0.77), -0.05, (0.3, 0.12, 0.08))
    oil_lamp((0.58, 0.62, 0.76), power=110)
    flicker(bpy.data.objects["lampflame"].data, 110, 14)
    bookshelf((-1.4, 2.3, 0), 0.0, seed=8)
    scene.view_settings.exposure = 0.8


BEDSIDE = [None]


def sickbed(blanket_to=0.12, night=True, patient=False):
    """The ward, Carrión in bed under a draped blanket, the bedside table and lamp. Returns (rig, body, objs, bed_y, Lx)."""
    bed_y = -1.0 + 2.6
    beds, (Lx, Rx, H, mid, span) = ward(night=night, bare=bed_y)
    if patient:  # the teenage patient from the ward shot
        man, mbm, mobjs = person((0, 0, 0), 0.0, age="young", age_value=0.3, pose_name="lie", clothes=("male_casualsuit01",), shoes=None,
                                 hair="short04", tint={"male_casualsuit01": (0.82, 0.78, 0.68)}, seed=14, height=0.3)
    else:
        man, mbm, mobjs = carrion((0, 0, 0), 0.0, "lie", shirt=True)
    man.rotation_euler = (-PI / 2, 0, PI / 2)
    man.location = (Lx + 1.05 + 0.95, bed_y, 0.8)
    bpy.context.view_layer.update()
    rest_on(man, [mbm], 0.618)
    if not patient:  # raise his head on a second pillow: chin down, face turned three-quarter to the camera side
        c_ = man.matrix_world.translation.copy()  # rolled a little onto his side, face toward the near side of the bed
        man.matrix_world = Matrix.Translation(c_) @ Matrix.Rotation(-0.45, 4, "X") @ Matrix.Translation(-c_) @ man.matrix_world
        bpy.context.view_layer.update()
        rest_on(man, [mbm], 0.618)
        for ob in (mbm, mobjs["male_casualsuit01"]):  # forearms and hands lie under the blanket: drop them so none pokes through
            grp = {g.index for g in ob.vertex_groups if g.name.startswith(("lowerarm", "wrist", "finger", "metacarpal"))}
            hid = ob.vertex_groups.new(name="underblanket")
            hid.add([v.index for v in ob.data.vertices if any(g.group in grp and g.weight > 0.1 for g in v.groups)], 1.0, "REPLACE")
            mk = ob.modifiers.new("underblanket", "MASK")
            mk.vertex_group, mk.invert_vertex_group = "underblanket", True
        h = bone_world(man, "head", tail=False)
        lumpy(ball("pillow2", (h.x - 0.06, bed_y, 0.69), 0.24, scanned("linen", "rough_linen", 0.4, tint=(0.88, 0.85, 0.78), rough=0.9, bump=0.5),
                   scale=(0.75, 1.25, 0.42), seg=20), 0.08, 0.01)
    shoulder = bone_world(man, "upperarm01.L", tail=False)
    drape([mbm, mobjs["male_casualsuit01"]], shoulder.x + blanket_to, Lx + 1.05 + 0.98, bed_y - 0.44, bed_y + 0.44, 0.64,
          ).data.materials.append(scanned("blanket2", "rough_linen", 0.25, tint=(0.74, 0.71, 0.65), rough=0.95, bump=0.8))
    if not patient:  # everything of him the blanket covers is dropped, so no shirt or skin can poke through the cloth
        x_cut = shoulder.x + blanket_to + 0.02
        for ob in (mbm, mobjs["male_casualsuit01"]):
            pts = posed_points(ob)
            if pts is None:
                continue
            hid = ob.vertex_groups.new(name="covered")
            hid.add([i for i, p in enumerate(pts) if p.x > x_cut], 1.0, "REPLACE")
            mk = ob.modifiers.new("covered", "MASK")
            mk.vertex_group, mk.invert_vertex_group = "covered", True
    head = bone_world(man, "head")
    BEDSIDE[0] = Vector((head.x - 0.1, bed_y + 0.74, 0.7))  # the lamp table, beside his pillow
    table(tuple(BEDSIDE[0].xy), (0.34, 0.34), 0.7)
    oil_lamp((BEDSIDE[0].x, BEDSIDE[0].y + 0.04, 0.7), power=140 if night else 30)
    flicker(bpy.data.objects["lampflame"].data, 140 if night else 30, 22 if night else 5)
    if night:
        scene.view_settings.exposure = 1.0
        area("moonfill", (Lx + 0.3, bed_y - 2.5, 3.0), (Lx + 1.2, bed_y, 0.8), 2.0, 6, (0.55, 0.65, 1.0))
    return man, mbm, mobjs, bed_y, Lx


def dof_push(cam, c, p0, p1):
    cam.data.dof.use_dof = True
    for f, p in ((1, p0), (CLIP, p1)):
        cam.data.dof.focus_distance = (Vector(c) - Vector(p)).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)


# ---------------------------------------------------------------- the remaining shots
def shot_plea():
    """01: an office in the Lima medical school, 1885. Carrión stands across the desk from two senior doctors,
    seated, and pleads; at about 6.5 s they refuse (head shakes, one turns back to his papers); he turns from
    them, set on it. The camera starts over his shoulder on the doctors and ends on his three-quarter face."""
    win = (-1.3, 1.9, 1.2, 2.0)
    room(5.0, 5.0, 3.6, window=win)
    dress(5.0, 5.0, 3.6, seed=11, window=win)
    world((1.0, 0.78, 0.55), 0.5)
    table((0.4, 1.55), (1.9, 0.8), 0.76)
    casebook((0.15, 1.5, 0.77), 0.1, (0.15, 0.2, 0.3))
    desk_papers((0.75, 1.6, 0.76), seed=3)
    inkwell((0.95, 1.75, 0.785))
    for x in (-0.2, 1.0):
        chair((x, 2.15, 0), PI)
    sup2, _, _ = elder((-0.2, 2.12, 0), 0.0, "sit_desk", 73, suit=(0.1, 0.09, 0.08))  # turns back to his papers
    sup1, _, _ = elder((1.0, 2.12, 0), 0.0, "sit_desk", 61)  # shakes his head, in clear view right of Carrión
    for r_ in (sup1, sup2):
        sit_at(r_, 0.5)
    man, mbm, mobjs = carrion((0.5, 0.72, 0), PI, "plead")
    key(man, 1)
    for f, a in ((40, 0.06), (70, -0.06), (100, 0.05), (130, -0.05), (160, 0.04)):  # small emphatic beats of the hands
        turn(man, "lowerarm01.R", (1, 0, 0), a)
        turn(man, "lowerarm01.L", (1, 0, 0), a)
        key(man, f)
    key(man, 236)
    for n in ("upperarm01.L", "upperarm01.R"):  # after the refusal: arms drop
        turn(man, n, (1, 0, 0), 0.6)
    key(man, 250)
    # he turns his back on them, toward us, in two real steps (a foot lifts on each part of the turn)
    yaw0, yaw2 = PI, 0.46
    for f, y_, leg in ((250, yaw0, None), (268, (yaw0 + yaw2) / 2, "upperleg01.R"), (286, yaw2, "upperleg01.L")):
        if leg:
            mid = f - 9
            turn(man, leg, (1, 0, 0), -0.35)
            key(man, mid)
            turn(man, leg, (1, 0, 0), 0.35)
            key(man, f)
        man.rotation_euler.z = y_
        man.keyframe_insert("rotation_euler", index=2, frame=f)
    key(man, CLIP)
    ease_keys(man)
    idle(man, 21)
    shake_head(sup1, 192, 246)  # "They refused" lands at ~6.2 s: the refusal plays from 6.4 to 8.2 s
    key(sup2, 1)
    key(sup2, 196)
    turn(sup2, "neck01", (0, 0, 1), 0.18)  # a short shake, then he turns back to his papers
    key(sup2, 206)
    turn(sup2, "neck01", (0, 0, 1), -0.36)
    key(sup2, 216)
    turn(sup2, "neck01", (0, 0, 1), 0.18)
    key(sup2, 226)
    turn(sup2, "spine05", (1, 0, 0), 0.2)
    turn(sup2, "head", (1, 0, 0), 0.3)
    key(sup2, 250)
    key(sup2, CLIP)
    for r_, sd in ((sup1, 22), (sup2, 23)):
        ease_keys(r_)
        idle(r_, sd)
    area("windowkey", (win[0] - 0.2, 3.4, 2.2), (0.4, 1.4, 1.2), 1.6, 260, (1.0, 0.8, 0.55))
    area("sidewindow", (-2.2, 0.4, 2.0), (0.4, 1.4, 1.2), 1.2, 140, (1.0, 0.82, 0.6))
    area("bounce", (1.8, -1.2, 1.6), (0.5, 1.0, 1.3), 1.5, 25, (1.0, 0.9, 0.8))
    scene.view_settings.exposure = 0.6
    scene.frame_set(CLIP)
    face = bone_world(man, "head")
    scene.frame_set(1)
    d_end = Vector((math.sin(0.46), -math.cos(0.46), 0))  # the way he faces at the end
    p0, l0 = (2.0, -0.7, 1.3), (0.45, 2.0, 1.18)  # both doctors clear of Carrión at the start
    p1 = face + d_end * 0.85 + d_end.cross(Vector((0, 0, 1))) * 0.22 - Vector((0, 0, 0.12))
    p1, l1 = tuple(p1), tuple(face - Vector((0, 0, 0.06)))
    cam = camera(p0, l0, 38, dof=(Vector(l0) - Vector(p0)).length, fstop=2.8)
    move(cam, (p0, l0), (p1, l1))
    cam.data.dof.keyframe_insert("focus_distance", frame=1)
    cam.data.dof.focus_distance = (Vector(l1) - Vector(p1)).length
    cam.data.dof.keyframe_insert("focus_distance", frame=CLIP)


def shot_railway():
    """03: an Andean valley, a railway being built along the slope: a cut track bed, a timber trestle over a
    side gully, workers with tools, tents. Slow aerial drift in late-afternoon light."""
    world(None, 1.0, sky=(14, 250))
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 4.0, (1.0, 0.78, 0.55), math.radians(0.6)
    so = link(bpy.data.objects.new("sun", sun))
    so.rotation_euler = Vector((0.5, 0.82, -0.28)).normalized().to_track_quat("-Z", "Y").to_euler()
    g = terrain()
    bed_m = scanned("trackbed", "dry_ground_01", 2.0, tint=(1.0, 0.9, 0.75))
    wood = planks("sleepers", (0.3, 0.2, 0.12), width=0.3, rough=0.7)
    iron = plain("rail", (0.2, 0.18, 0.16), 0.4, metal=0.8)
    pts = []
    for k in range(41):
        y = -60 + 3 * k
        x = 30 + 4 * math.sin(y * 0.04)
        pts.append(Vector((x, y, ground_z(g, x, y) + 0.4)))
    for k in range(1, len(pts)):  # a level-ish grade: smooth the bed heights
        pts[k].z = 0.7 * pts[k - 1].z + 0.3 * pts[k].z
    for q in pts:  # never below the slope: the bed is cut into it or built up on it
        q.z = max(q.z, ground_z(g, q.x, q.y) + 0.35)
    for a, b in zip(pts, pts[1:]):
        d = b - a
        yaw = math.atan2(d.y, d.x) - PI / 2
        box("bed", (a + b) / 2 - Vector((0, 0, 1.0)), (5.0, d.length + 0.1, 2.2), bed_m, rot=(math.atan2(d.z, d.xy.length), 0, yaw))
    for a, b in zip(pts[:26], pts[1:27]):  # sleepers and rails on the finished part; beyond, bare earth
        d = b - a
        yaw = math.atan2(d.y, d.x) - PI / 2
        for t in (0.0, 0.33, 0.66):
            box("sleeper", a.lerp(b, t) + Vector((0, 0, 0.12)), (2.4, 0.22, 0.14), wood, rot=(0, 0, yaw))
        side = Vector((math.cos(yaw), math.sin(yaw), 0))
        for s in (-0.72, 0.72):
            rod("rail", a + side * s + Vector((0, 0, 0.24)), b + side * s + Vector((0, 0, 0.24)), 0.06, iron, verts=6)
    timber = planks("timber", (0.32, 0.22, 0.13), width=0.25, rough=0.75)
    for k in range(7):  # a timber trestle where the line crosses a side gully
        y = 3 * k
        x = 30 + 4 * math.sin(y * 0.04)
        top = min(pts, key=lambda q: abs(q.y - y)).z
        gz = ground_z(g, x, y) - 6
        for s in (-1, 1):
            rod("trestle", (x + s * 1.3, y, gz), (x + s * 0.8, y, top), 0.18, timber, verts=6)
        rod("brace", (x - 2.2, y, gz + 2), (x + 2.2, y, top - 1), 0.12, timber, verts=6)
    for k, y in enumerate((-12, -7, -2)):  # the camp, pitched on the levelled bed ahead of the rails
        q = min(pts, key=lambda q: abs(q.y - y))
        tent((q.x + 0.6, q.y, q.z + 0.1), 0.1 * k, w=1.8, d=2.4, h=1.4)
    poses = ["dig", "shoulder_load", "dig", "stand", "dig", "carry_r"]
    crew = []
    for k, p_ in enumerate(poses):
        y = -38 + 6 * k
        x = 30 + 4 * math.sin(y * 0.04) + (1 if k % 2 else -1)
        z = min(pts, key=lambda q: abs(q.y - y)).z - 0.05
        crew.append(Vector((x, y, z)))
        rig, _, _ = person((x, y, z), 0.4 * k, age=["young", "middle"][k % 2], pose_name=p_, clothes=("male_worksuit01",), shoes="shoes03",
                           hair="short04", tint={"male_worksuit01": [(0.55, 0.45, 0.32), (0.35, 0.3, 0.26), (0.62, 0.58, 0.5)][k % 3]}, seed=200 + k)
        key(rig, 1)
        if p_ == "dig":  # a pick: the swing down and back, staggered between workers
            w = hand(rig, "R")
            pick = rod("pick", w + Vector((0, 0, 0.5)), w - Vector((0, 0, 0.6)), 0.025, timber)
            stick(pick, rig, "wrist.R")
            for f in range(10 + 7 * k, CLIP, 50):
                turn(rig, "spine03", (1, 0, 0), 0.25)
                key(rig, f + 18)
                turn(rig, "spine03", (1, 0, 0), -0.25)
                key(rig, f + 40)
            ease_keys(rig)
        idle(rig, 300 + k)
    t0 = min(pts, key=lambda q: abs(q.y + 22))
    t1 = min(pts, key=lambda q: abs(q.y + 16))
    w = (crew[1] + crew[2]) / 2  # the end of the move: one gang close enough to read
    l0, l1 = tuple(t0), tuple(w + Vector((0, 0, 1.0)))
    p0 = (14, -66, 0)  # high, up the valley floor, looking along the line
    p0 = (p0[0], p0[1], max(ground_z(g, p0[0], p0[1]), t0.z) + 11)  # always well above the ground under it
    p1 = w + Vector((-3.0, -6.0, 0))
    p1 = (p1.x, p1.y, max(ground_z(g, p1.x, p1.y) + 1.6, w.z + 1.7))
    cam = camera(p0, l0, 32)
    cam.data.clip_end = 3000
    move(cam, (p0, l0), (p1, l1))


def warts_on(rig, bm, side="L", n=7, seed=9):
    """Raised bright-red nodules on the forearm (verruga peruana, stylised: smooth and glossy, no sores)."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    t = BVHTree.FromObject(bm, dg)
    inv = bm.matrix_world.inverted()
    el, wr = bone_world(rig, f"lowerarm01.{side}", False), bone_world(rig, f"wrist.{side}", False)
    r = random.Random(seed)
    red = plain("verruga", (0.62, 0.05, 0.05), 0.22, sheen=0.2)
    for _ in range(n):
        q = el.lerp(wr, r.uniform(0.2, 0.85)) + Vector((r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03), 0.06))
        hit = t.find_nearest(inv @ q)
        if hit[0] is None:
            continue
        p_ = bm.matrix_world @ hit[0]
        nrm = (bm.matrix_world.to_3x3() @ hit[1]).normalized()
        rad = r.uniform(0.0035, 0.008)
        o = ball("wart", p_ + nrm * rad * 0.3, rad, red, scale=(1, 1, 0.75), seg=14)
        o.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
        stick(o, rig, f"lowerarm01.{side}")


def shot_warts():
    """04: close on a patient's forearm lying on the hospital blanket: a few bright red raised bumps. Slow push."""
    rig, bm, objs, bed_y, Lx = sickbed(night=False, blanket_to=0.5, patient=True)
    roll_sleeve(rig, bm, objs["male_casualsuit01"], "R", (0.82, 0.78, 0.68))
    for n in ("cuff", "cuffband"):  # close up, the rolled cuff reads as a ring; the bare forearm is enough
        bpy.data.objects[n].hide_render = True
    warts_on(rig, bm, side="R", n=11)
    key(rig, 1)
    idle(rig, 31)
    el, wr = bone_world(rig, "lowerarm01.R", False), bone_world(rig, "wrist.R", False)
    c = el.lerp(wr, 0.5)
    p0, p1 = c + Vector((0.12, -0.28, 0.5)), c + Vector((0.08, -0.18, 0.34))
    cam = camera(tuple(p0), tuple(c), 55, dof=(c - p0).length, fstop=2.4)
    move(cam, (tuple(p0), tuple(c)), (tuple(p1), tuple(c)))
    dof_push(cam, c, p0, p1)


def shot_suspicion():
    """05: two senior doctors at a desk by lamplight, turned toward each other over two open case books: one
    leans in and points at a page, the other leans to look; they exchange a look. Camera three-quarter from the side."""
    doctors_desk()
    chair((-0.38, 1.0, 0), PI)
    chair((0.42, 1.0, 0), PI)
    d1, _, _ = elder((-0.38, 0.98, 0), 0.55, "sit_desk", 61)
    d2, _, _ = elder((0.42, 0.98, 0), -0.55, "sit_desk", 73, suit=(0.1, 0.09, 0.08))
    for r_ in (d1, d2):
        sit_at(r_, 0.5)
    key(d2, 1)
    key(d2, 12)
    turn(d2, "spine05", (1, 0, 0), 0.25)  # leans in and points at the page
    turn(d2, "upperarm01.R", (1, 0, 0), -0.35)
    key(d2, 45)
    key(d2, 95)
    turn(d2, "neck01", (0, 0, 1), -0.3)  # looks up at his colleague
    key(d2, 112)
    key(d2, CLIP)
    ease_keys(d2)
    key(d1, 1)
    key(d1, 30)
    turn(d1, "spine05", (1, 0, 0), 0.2)  # leans to look
    turn(d1, "head", (1, 0, 0), 0.15)
    key(d1, 62)
    key(d1, 96)
    turn(d1, "neck01", (0, 0, 1), 0.3)  # and meets his eye
    turn(d1, "head", (1, 0, 0), -0.15)
    key(d1, 114)
    key(d1, CLIP)
    ease_keys(d1)
    idle(d1, 41)
    idle(d2, 42)
    area("fill", (1.6, -0.6, 1.8), (0, 0.6, 1.0), 1.0, 12, (1.0, 0.75, 0.5))
    p0, l0 = (1.45, -0.75, 1.38), (0.0, 0.6, 0.98)
    p1, l1 = (1.2, -0.55, 1.33), (0.0, 0.62, 0.98)
    cam = camera(p0, l0, 42)
    move(cam, (p0, l0), (p1, l1))


def shot_prep():
    """06: evening, a small room, a lamp, a tray with the lancet and a glass dish. Carrión rolls up his sleeve;
    his two friends stand beside him, hesitant."""
    small_room_evening()
    tray((-0.1, 0.55, 0.76))
    notebook((0.15, 0.35, 0.765), 0.2)
    chair((0, -0.1, 0), PI)
    man, mbm, mobjs = carrion((0, -0.05, 0), PI, "roll_sleeve", shirt=True)
    sit_at(man, 0.5)
    roll_sleeve(man, mbm, mobjs["male_casualsuit01"], "L", (0.88, 0.86, 0.8))
    cuff = bpy.data.objects["cuff"]
    bpy.data.objects["cuffband"].hide_render = True  # the cuff is worked up the arm here; the fixed band would stay behind
    el, wr = bone_world(man, "lowerarm01.L", False), bone_world(man, "wrist.L", False)
    up = cuff.location.copy()
    cuff.location = up + (wr - el) * 0.35  # starts lower on the forearm and is worked up to the elbow
    cuff.keyframe_insert("location", frame=1)
    cuff.location = up
    cuff.keyframe_insert("location", frame=170)
    key(man, 1)
    for f, a in ((40, 0.1), (80, -0.1), (120, 0.1), (160, -0.1)):  # his right hand works at the cuff
        turn(man, "lowerarm01.R", (0, 0, 1), a)
        key(man, f)
    ease_keys(man)
    ease_keys(cuff)
    idle(man, 51)
    f1, _, _ = friend((-0.75, 0.15, 0), PI - 0.6, "arms_folded")
    f2, _, _ = friend2((0.8, 0.3, 0), PI + 0.7, "pockets")
    for r_, sd, a in ((f1, 52, 0.25), (f2, 53, -0.3)):  # glances at each other, uneasy
        key(r_, 1)
        turn(r_, "neck01", (0, 0, 1), a)
        key(r_, 90)
        turn(r_, "neck01", (0, 0, 1), -a)
        key(r_, 170)
        ease_keys(r_)
        idle(r_, sd)
    p0, l0 = (0.25, 1.82, 1.5), (0, 0.1, 1.0)  # inside the back wall (y = 2)
    p1, l1 = (0.15, 1.7, 1.42), (0, 0.05, 0.98)
    cam = camera(p0, l0, 35)
    move(cam, (p0, l0), (p1, l1))


def shot_writing():
    """08: Carrión alone at a desk by lamplight, writing in his notebook."""
    small_room_evening()
    chair((0, -0.05, 0), PI)
    man, mbm, mobjs = carrion((0, 0.0, 0), PI, "write")
    sit_at(man, 0.5)
    flat(man, "L")
    g = grip(man, "R")
    wl = bone_world(man, "wrist.L", tail=False)
    page_z = 0.77
    nb_c = (wl + g) / 2
    notebook((nb_c.x, nb_c.y, page_z), PI)
    pen = rod("pen", g + Vector((0.01, -0.025, 0.08)), Vector((g.x, g.y + 0.008, page_z + 0.012)), 0.0035, plain("penholder", (0.08, 0.05, 0.03), 0.4), verts=8)
    stick(pen, man, "wrist.R")
    key(man, 1)
    for f in range(1, CLIP + 1, 40):  # along the line, then back for the next
        turn(man, "lowerarm01.R", (0, 0, 1), -0.08)
        key(man, f + 34)
        turn(man, "lowerarm01.R", (0, 0, 1), 0.08)
        key(man, f + 39)
    ease_keys(man)
    wave(man, "wrist.R", 0, 0.07, 7, 0.8)
    wave(man, "wrist.R", 2, 0.04, 11, 0.2)
    idle(man, 61)
    p0, l0 = (-0.9, 1.3, 1.35), (0, 0.25, 0.95)
    p1, l1 = (-0.75, 1.1, 1.3), (0, 0.25, 0.93)
    cam = camera(p0, l0, 40)
    move(cam, (p0, l0), (p1, l1))


def shot_fever():
    """09: Carrión in bed shivering under the blanket, sweat on his skin, which turns faintly yellow over the shot."""
    man, mbm, _, bed_y, Lx = sickbed(blanket_to=-0.02)
    jaundice(mbm, 1, CLIP)
    turn(man, "neck01", (0, 0, 1), 0.5)  # face turned three-quarter toward the camera
    turn(man, "head", (0, 0, 1), 0.3)
    key(man, 1)
    idle(man, 71)
    shiver(man)
    head = bone_world(man, "head", tail=False).lerp(bone_world(man, "head"), 0.45)  # middle of the face
    p0, p1 = head + Vector((0.55, 0.85, 0.42)), head + Vector((0.42, 0.66, 0.34))  # from his face side and above, so the pillows foreshorten
    cam = camera(tuple(p0), tuple(head), 55, dof=(head - p0).length, fstop=2.8)
    move(cam, (tuple(p0), tuple(head)), (tuple(p1), tuple(head)))
    dof_push(cam, head, p0, p1)


def shot_caught():
    """11: slow push on the notebook open on the bedside table, the lamp flickering; his hand resting weakly
    on the bed behind, out of focus."""
    man, mbm, _, bed_y, Lx = sickbed()
    pale(mbm)
    for n in ("lampbase", "lampfont", "lampcollar", "chimney", "flame", "lampflame"):  # lamp to the table's far corner
        bpy.data.objects[n].location += Vector((0.17, 0.15, 0))
    chm = bpy.data.objects["chimney"].active_material
    next(n for n in chm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 0.12
    lamp = bpy.data.objects["lampflame"].data  # dimmer for this close-up, so the pages keep their ink
    for fc in fcurves(lamp):
        fc.keyframe_points[0].co[1] = 20
        fc.modifiers[0].strength = 6
    c = BEDSIDE[0] + Vector((-0.02, -0.06, 0.01))
    notebook((c.x, c.y, 0.705), 0.3, w=0.27, d=0.19)
    key(man, 1)
    idle(man, 81)
    p0, p1 = c + Vector((-0.08, -0.46, 0.4)), c + Vector((-0.05, -0.34, 0.3))
    cam = camera(tuple(p0), tuple(c), 50, dof=(c - p0).length, fstop=2.2)
    move(cam, (tuple(p0), tuple(c)), (tuple(p1), tuple(c)))
    dof_push(cam, c, p0, p1)


def transfusion_kit(loc):
    """1880s transfusion apparatus on a tray: a glass cylinder, rubber tubing, a needle. All empty."""
    loc = Vector(loc)
    tray(loc, with_lancet=False)
    glass = plain("tglass", (0.95, 0.97, 1.0), 0.03, transmission=1.0)
    cyl("cylinder", loc + Vector((-0.07, 0.0, 0.1)), 0.03, 0.17, glass, verts=32)
    brass = plain("brass", (0.75, 0.52, 0.22), 0.3, metal=1.0)
    cyl("cap", loc + Vector((-0.07, 0.0, 0.19)), 0.033, 0.015, brass, verts=24)
    rubber = plain("rubber", (0.45, 0.25, 0.12), 0.5)
    prev = loc + Vector((-0.07, 0.0, 0.02))
    for k in range(1, 9):
        t = k / 8
        q = loc + Vector((-0.07 + 0.18 * t, 0.06 * math.sin(t * PI * 1.5), 0.022))
        rod("tube", prev, q, 0.004, rubber, verts=6)
        prev = q
    rod("needle", prev, prev + Vector((0.04, 0.0, 0.0)), 0.0008, plain("steel", (0.85, 0.86, 0.88), 0.12, metal=1.0), verts=6)


def shot_transfusion():
    """12: doctors around the bed conferring; on a stand, the glass transfusion apparatus. No blood."""
    man, mbm, _, bed_y, Lx = sickbed(night=False)
    pale(mbm)
    key(man, 1)
    idle(man, 91)
    stand_c = (Lx + 1.6, bed_y - 0.65)
    table(stand_c, (0.5, 0.4), 0.85)
    transfusion_kit((stand_c[0], stand_c[1], 0.85))
    docs = [elder((Lx + 1.25, bed_y + 0.78, 0), 0.4, "talk", 61), elder((Lx + 1.95, bed_y + 0.74, 0), -0.45, "arms_folded", 73),
            elder((Lx + 2.6, bed_y - 0.05, 0), -1.15, "stand", 77, suit=(0.15, 0.15, 0.16))]
    for k, (r_, _, _) in enumerate(docs):
        a = [0.3, -0.25, 0.2][k]
        key(r_, 1)
        turn(r_, "neck01", (0, 0, 1), a)
        key(r_, 60 + 15 * k)
        turn(r_, "neck01", (0, 0, 1), -a)
        key(r_, 140)
        ease_keys(r_)
        idle(r_, 92 + k)
    l0, l1 = (Lx + 1.85, bed_y - 0.2, 0.95), (Lx + 1.9, bed_y - 0.15, 0.97)
    p0, p1 = (stand_c[0] + 0.15, stand_c[1] - 1.0, 1.35), (stand_c[0] + 0.3, stand_c[1] - 0.85, 1.32)
    cam = camera(p0, l0, 30)
    move(cam, (p0, l0), (p1, l1))


def shot_empty_bed():
    """13: the same bed, made up and empty, morning light through the window. Still, slow push."""
    bed_y = -1.0 + 2.6
    beds, (Lx, Rx, H, mid, span) = ward()
    sun = bpy.data.objects["sun"]
    sun.data.color, sun.data.energy = (1.0, 0.93, 0.82), 7.0
    sun.rotation_euler = Vector((0.75, 0.35, -0.56)).normalized().to_track_quat("-Z", "Y").to_euler()
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.85, 0.9, 1.0, 1)
    dust(Lx, Rx, H, mid, span, density=0.01)
    look = (Lx + 1.05, bed_y, 0.6)
    p0, p1 = (Lx + 2.6, bed_y - 2.4, 1.4), (Lx + 2.25, bed_y - 1.75, 1.3)
    cam = camera(p0, look, 40)
    move(cam, (p0, look), (p1, look))


def shot_evidence():
    """14: the notebook, closed, on a desk beside the two case books from shot 05; the camera arcs slowly."""
    doctors_desk()
    closed_book((0.0, 0.18, 0.79), 0.15)
    c = Vector((0, 0.35, 0.78))
    cam = camera((0, -1, 1.3), tuple(c), 40)
    for f, a in ((1, -1.95), (CLIP, -1.35)):
        aim_at(cam, c + Vector((0.95 * math.cos(a), 0.95 * math.sin(a), 0.55)), c)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves(cam):
        n = fc.modifiers.new("NOISE")
        n.scale, n.strength = 90.0, 0.004 if fc.data_path == "location" else 0.0008


def shot_clerk():
    """15a: a courthouse office, 1885: a clerk stamps a document; papers stacked on the desk."""
    room(5, 5, 3.8, window=(-0.9, 2.0, 1.2, 2.2))
    dress(5, 5, 3.8, seed=41, window=(-0.9, 2.0, 1.2, 2.2), cabinet=False)  # a records office: certificates, a chart, shelves
    world((1.0, 0.85, 0.65), 1.4)
    table((0, 0.45), (1.6, 0.8), 0.76)
    paper = plain("paper", (0.9, 0.87, 0.78), 0.8)
    r = random.Random(3)
    for k in range(3):
        for j in range(r.randint(6, 14)):
            box("paper", (0.45 + 0.02 * k, 0.4 + 0.03 * k, 0.765 + 0.004 * j), (0.21, 0.29, 0.003), paper, rot=(0, 0, r.uniform(-0.08, 0.08)))
    box("document", (-0.05, 0.32, 0.763), (0.21, 0.29, 0.002), paper, rot=(0, 0, 0.1))
    bookshelf((1.6, 2.2, 0), 0.0, seed=12)
    chair((0, 1.05, 0), 0.0)
    clerk, _, _ = elder((0, 1.0, 0), 0.0, "stamp", 101, suit=(0.12, 0.11, 0.1))
    sit_at(clerk, 0.5)
    w = hand(clerk, "R")
    stampo = cyl("stamp", w + Vector((0, 0, -0.06)), 0.025, 0.07, plain("stampwood", (0.3, 0.18, 0.08), 0.5), verts=16)
    stick(stampo, clerk, "wrist.R")
    key(clerk, 1)
    for f0 in (30, 95):  # lift, then down onto the page, twice
        key(clerk, f0)
        turn(clerk, "upperarm01.R", (1, 0, 0), -0.25)
        key(clerk, f0 + 22)
        turn(clerk, "upperarm01.R", (1, 0, 0), 0.25)
        key(clerk, f0 + 34)
    ease_keys(clerk)
    idle(clerk, 102)
    area("window", (-0.9, 3.2, 2.2), (0, 0.5, 0.9), 1.5, 260, (1.0, 0.85, 0.65))
    area("fill", (1.5, -1.5, 2.0), (0, 0.5, 1.0), 2.0, 80, (1.0, 0.9, 0.8))
    p0, l0 = (0.6, -0.9, 1.45), (0.0, 0.45, 0.85)
    p1, l1 = (0.45, -0.55, 1.35), (0.0, 0.45, 0.82)
    cam = camera(p0, l0, 40)
    move(cam, (p0, l0), (p1, l1))


def shot_crowd():
    """15b: a Lima street, 1885: people in period clothes reading newspapers; some shake their heads."""
    world(None, 1.0, sky=(30, 220))
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 4.5, (1.0, 0.88, 0.7), math.radians(0.8)
    so = link(bpy.data.objects.new("sun", sun))
    so.rotation_euler = Vector((0.4, 0.55, -0.73)).normalized().to_track_quat("-Z", "Y").to_euler()
    box("street", (0, 0, -0.05), (40, 40, 0.1), scanned("street", "dry_ground_01", 2.0, tint=(0.9, 0.8, 0.68)))
    walls = [(0.92, 0.82, 0.66), (0.82, 0.68, 0.58), (0.88, 0.88, 0.82)]
    for k, x in enumerate((-6, -1, 4)):
        box("facade", (x, 4.5, 4), (5, 0.4, 8), scanned("facade", "white_stucco", 1.5, tint=walls[k], bump=0.2))
        for wx in (-1.3, 1.3):
            for z in (2.0, 5.4):
                box("shutter", (x + wx, 4.28, z), (1.0, 0.06, 1.8), plain("shutter", (0.15, 0.25, 0.2), 0.6))
        box("balcony", (x, 3.9, 4.2), (3.6, 0.9, 0.12), plain("balcony", (0.25, 0.16, 0.08), 0.6))
    box("pavement", (0, 3.5, 0.06), (20, 1.6, 0.12), plain("pavement", (0.55, 0.5, 0.44), 0.85))
    people = [((-1.8, 1.1), 0.5, "m"), ((-0.9, 2.3), -0.4, "m"), ((0.2, 0.9), 0.9, "f"), ((1.0, 2.0), -0.2, "m"), ((1.7, 1.3), -0.9, "m"),
              ((-2.6, 2.7), 0.3, "f"), ((2.6, 2.6), -0.5, "m")]
    for k, ((x, y), yaw, sex) in enumerate(people):
        cl = "female_elegantsuit01" if sex == "f" else ["male_elegantsuit01", "male_worksuit01"][k % 2]
        hat = ("fedora01",) if sex == "m" and k % 2 == 0 else ()
        reading = k % 3 != 2
        rig, _, objs = person((x, y, 0), yaw, sex=sex, age=["young", "middle", "old"][k % 3], pose_name="newspaper" if reading else "talk",
                              clothes=(cl, *hat), shoes="shoes05" if sex == "f" else "shoes02", hair="bob02" if sex == "f" else "short0%d" % (1 + k % 4),
                              tint={cl: [(0.1, 0.09, 0.08), (0.3, 0.24, 0.18), (0.18, 0.16, 0.2)][k % 3], "fedora01": (0.08, 0.07, 0.06)}, seed=400 + k)
        if reading:
            newspaper(rig)
        if k in (1, 4):
            shake_head(rig, 30 + 10 * k, 100 + 10 * k, amp=0.14, period=16)
        else:
            key(rig, 1)
        ease_keys(rig)
        idle(rig, 410 + k)
    scene.view_settings.exposure = -0.8
    p0, l0 = (2.6, -3.2, 1.55), (-0.3, 2.1, 1.3)
    p1, l1 = (2.1, -2.5, 1.5), (-0.4, 2.1, 1.3)
    cam = camera(p0, l0, 40)
    move(cam, (p0, l0), (p1, l1))


def shot_today():
    """16: a bright present-day hospital corridor in Peru: a small Peruvian flag, a lit candle, a framed portrait
    that is only a silhouette. Slow dolly."""
    world((0.9, 0.95, 1.0), 0.6)
    white = plain("modernwall", (0.9, 0.92, 0.93), 0.6)
    box("floor", (0, 6, -0.05), (3, 20, 0.1), plain("vinyl", (0.72, 0.76, 0.78), 0.18))
    box("ceiling", (0, 6, 3.0), (3, 20, 0.1), white)
    for sx in (-1, 1):
        box("wall", (sx * 1.5, 6, 1.5), (0.1, 20, 3), white)
        box("rail", (sx * 1.44, 6, 0.9), (0.04, 20, 0.08), plain("handrail", (0.2, 0.45, 0.55), 0.3))
    for y in range(0, 16, 3):
        box("panel", (0, y, 2.94), (0.6, 1.2, 0.02), plain("ceilinglight", (1, 1, 1), 0.3, emit=6.0))
        area("ceilinglamp", (0, y, 2.9), (0, y, 0), 0.8, 60, (1.0, 0.98, 0.95))
    box("console", (-1.25, 2.0, 0.42), (0.4, 0.9, 0.84), plain("console", (0.6, 0.45, 0.3), 0.4))
    portrait_silhouette((-1.43, 2.0, 1.55), PI / 2)
    peru_flag((-1.2, 1.75, 0.84), yaw=PI / 2)
    candle((-1.22, 2.25, 0.84))
    for y in (4.5, 8.0, 11.5):
        box("door", (1.44, y, 1.05), (0.04, 1.0, 2.1), plain("door", (0.35, 0.55, 0.65), 0.4))
    scene.view_settings.exposure = -1.6
    look0, look1 = (-1.35, 2.0, 1.2), (-1.35, 2.02, 1.22)
    p0, p1 = (-0.15, 0.55, 1.45), (-0.45, 1.05, 1.4)
    cam = camera(p0, look0, 35)
    move(cam, (p0, look0), (p1, look1))


def shot_lancet():
    """17: the lancet on its tray under lamp light; a very slow push-in."""
    small_room_evening()
    tray((0, 0.5, 0.76))
    c = Vector((-0.04, 0.48, 0.79))
    p0, p1 = c + Vector((0.3, -0.48, 0.28)), c + Vector((0.22, -0.36, 0.21))
    cam = camera(tuple(p0), tuple(c), 70, dof=(c - p0).length, fstop=2.2)
    move(cam, (tuple(p0), tuple(c)), (tuple(p1), tuple(c)))
    dof_push(cam, c, p0, p1)


SHOTS = {  # name: (builder, frames at 30 fps)
    "01-plea": (shot_plea, 300), "03-railway": (shot_railway, 180), "04-warts": (shot_warts, 150), "05-suspicion": (shot_suspicion, 135),
    "06-prep": (shot_prep, 210), "08-writing": (shot_writing, 105), "09-fever": (shot_fever, 195), "11-caught": (shot_caught, 135),
    "12-transfusion": (shot_transfusion, 180), "13-empty-bed": (shot_empty_bed, 120), "14-evidence": (shot_evidence, 210),
    "15a-clerk": (shot_clerk, 135), "15b-crowd": (shot_crowd, 135), "16-today": (shot_today, 255), "17-lancet": (shot_lancet, 120),
}


setup_render()
{"1": scene_1, "2": scene_2, "3": scene_3, **{k: v[0] for k, v in SHOTS.items()}}[args.scene]()
assert args.scene not in SHOTS or SHOTS[args.scene][1] == CLIP
if args.overview:
    o = args.overview
    for c in [c for c in bpy.data.objects if c.type == "CAMERA"]:
        c.animation_data_clear()
        c.data.dof.use_dof = False
        aim_at(c, o[:3], o[3:])
        c.data.lens = 24
scene.cycles.seed = 7  # one noise pattern for every frame: no boiling grain in the clips
out = Path(args.out).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
scene.frame_set(args.still_frame or CLIP)
scene.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
print("WROTE", out)
if args.frames:
    scene.render.use_persistent_data = True
    scene.cycles.samples = args.frame_samples
    d = Path(args.frames).resolve()
    d.mkdir(parents=True, exist_ok=True)
    a, b = args.only or (1, CLIP)
    for f in range(a, b + 1):
        fp = d / f"f_{f:04d}.jpg"
        if fp.exists():
            continue  # resume after an interruption
        scene.frame_set(f)
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
