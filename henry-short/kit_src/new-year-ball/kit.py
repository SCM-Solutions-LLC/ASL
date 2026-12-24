"""Shared Blender helpers for the New Year ball scenes: render setup, materials, primitives, MakeHuman people.
Taken from tools/blender/carrion_world.py on branch draft/carrion-self-experiment (own work), plus HDRI, Poly Haven
models, sea, crowds and hats below. MPFB 2.0 (GPL program) builds the people; all assets are CC0."""
import argparse
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument("--scene", required=True)
p.add_argument("--out")
p.add_argument("--samples", type=int, default=24)
p.add_argument("--pct", type=int, default=100)
p.add_argument("--cam", nargs=6, type=float, help="debug: camera pos xyz and look xyz")
p.add_argument("--clip", action="store_true", help="render every frame of a clip into the folder --out")
p.add_argument("--every", type=int, default=1, help="render every Nth frame (previews)")
p.add_argument("--first", type=int, default=0)
p.add_argument("--count", type=int, default=0, help="stop after this many frames (tests)")
p.add_argument("--at", type=float, help="render one frame at this time in seconds")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1:])

ASSETS = Path(__file__).resolve().parents[2] / "tools" / "blender" / "assets"
MH = ASSETS / "makehuman" / "data"
TAU, PI = math.tau, math.pi

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.mpfb")
from bl_ext.blender_org.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.blender_org.mpfb.services.targetservice import TargetService  # noqa: E402

scene = bpy.context.scene
FPS = 30
ANIM = []  # functions of the time in seconds, called before every frame
WATER = []  # (sea object, ocean modifier)
FLOW = []  # (noise W socket, rate): water noise that changes with time
FOAM = {}  # foam patch object name -> its Mapping node, to scroll the pattern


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
    cam.data.lens, cam.data.clip_start, cam.data.clip_end = lens, 0.02, 30000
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


def scanned(name, asset, tile, tint=(1, 1, 1), rough=None, bump=0.4, mono=False):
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
        bw = nt.nodes.new("ShaderNodeRGBToBW") if mono else None
        if mono:
            nt.links.new(d.outputs[0], bw.inputs[0])
        nt.links.new((bw or d).outputs[0], mul.inputs[6])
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
    x, y, z = (s / 2 for s in size)
    o = mesh(name, [(a, b, c) for c in (-z, z) for a, b in ((-x, -y), (x, -y), (x, y), (-x, y))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [], smooth=False)
    o.location, o.rotation_euler = center, rot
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



# ---------------------------------------------------------------- added for the New Year ball
def nodes_of(m):
    nt = m.node_tree
    return nt, next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")


def hdri(name, strength=1.0, rot=0.0, tint=(1, 1, 1), sat=1.0):
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    co, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = math.radians(rot)
    im = nt.nodes.new("ShaderNodeTexEnvironment")
    im.image = bpy.data.images.load(str(ASSETS / "hdri" / f"{name}_4k.hdr"))
    hs, mx = nt.nodes.new("ShaderNodeHueSaturation"), nt.nodes.new("ShaderNodeMix")
    hs.inputs["Saturation"].default_value = sat
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1
    mx.inputs[7].default_value = (*tint, 1)
    nt.links.new(co.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], im.inputs[0])
    nt.links.new(im.outputs[0], hs.inputs["Color"])
    nt.links.new(hs.outputs[0], mx.inputs[6])
    nt.links.new(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = strength


def sun(elev, azim, energy, col=(1, 1, 1), angle=1.0):
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = energy, col, math.radians(angle)
    o = link(bpy.data.objects.new("sun", li))
    e, a = math.radians(elev), math.radians(azim)
    aim_at(o, (0, 0, 0), (-math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), -math.sin(e)))
    return o


def model(name, loc=(0, 0, 0), size=None, rot=(0, 0, 0), only=None):
    """A Poly Haven glTF joined into one object, its base at `loc`; `size` = longest side in metres."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ASSETS / "models" / name / f"{name}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == "MESH" and (only is None or only in o.name)]
    o = join(ms, name)
    for x in new:
        try:
            if x != o:
                bpy.data.objects.remove(x)
        except ReferenceError:
            pass
    v = [c.co for c in o.data.vertices]
    lo, hi = [Vector(f(c[i] for c in v) for i in range(3)) for f in (min, max)]
    s = size / max(hi - lo) if size else 1.0
    o.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
    o.location, o.rotation_euler = loc, rot
    return o


def join(objs, name, keep=False):
    """Evaluated copies of `objs` (modifiers, pose and parents applied) as one mesh object at the origin."""
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get()
    bm, mats, uvname = bmesh.new(), [], "UVMap"
    for o in objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        if me.uv_layers:
            me.uv_layers[0].name = uvname
        idx = []
        for s in o.material_slots:
            if s.material not in mats:
                mats.append(s.material)
            idx.append(mats.index(s.material))
        n0 = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = idx[min(f.material_index, len(idx) - 1)] if idx else 0
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    out = link(bpy.data.objects.new(name, me))
    for o in [] if keep else list(objs):
        bpy.data.objects.remove(o)
    return out


def inst(o, loc, yaw=0.0, s=1.0, rot=None):
    c = link(bpy.data.objects.new(o.name, o.data))
    c.location, c.scale = loc, (s, s, s)
    c.rotation_euler = rot or (0, 0, yaw)
    return c


def mesh(name, verts, faces, mats, idx=None, smooth=True, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats if isinstance(mats, (list, tuple)) else [mats]:
        me.materials.append(m)
    if idx:
        me.polygons.foreach_set("material_index", idx)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
    if uvs:
        lay = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            lay.data[l.index].uv = uvs[l.vertex_index]
    me.update()
    return link(bpy.data.objects.new(name, me))


def grid(name, nu, nv, f, mats, uv=False, matf=None):
    """Surface f(u, v) with u, v in 0..1."""
    vs = [f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    n = nv + 1
    fs, idx = [], []
    for i in range(nu):
        for j in range(nv):
            fs.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1))
            idx.append(matf((i + 0.5) / nu, (j + 0.5) / nv) if matf else 0)
    uvs = [(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)] if uv else None
    return mesh(name, vs, fs, mats, idx, uvs=uvs)


def lines(name, segs, r, mat):
    """Many ropes in one curve object; each item is a list of points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 1
    for pts in segs:
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for a, b in zip(s.points, pts):
            a.co = (*b, 1)
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def sagged(a, b, sag, n=10):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def sea(size, res, waves, wind, repeat=1, seed=1, col=(0.006, 0.03, 0.04), foam=0.0, chop=1.1, small=0.3, rough=0.06, dirn=0.0, foam_col=(0.75, 0.8, 0.8)):
    """An Ocean-modifier sea with wave crests whitened by its foam layer. `size` in metres per tile."""
    me = bpy.data.meshes.new("sea")
    me.from_pydata([(0, 0, 0)], [], [])
    o = bpy.data.objects.new("seatile", me)
    e = link(bpy.data.objects.new("sea", None))
    c = bpy.data.collections.new("seatile")  # one simulated tile, instanced: an animated sea stays quick to rebuild
    c.objects.link(o)
    for i in range(repeat * repeat):
        q = link(bpy.data.objects.new("seainst", None), e)
        q.instance_type, q.instance_collection = "COLLECTION", c
        q.location = ((i % repeat - (repeat - 1) / 2) * size, (i // repeat - (repeat - 1) / 2) * size, 0)
    m = o.modifiers.new("ocean", "OCEAN")
    m.geometry_mode, m.repeat_x, m.repeat_y = "GENERATE", 1, 1
    m.resolution = m.viewport_resolution = res
    m.spatial_size, m.size = size, 1.0
    m.wave_scale, m.wind_velocity, m.choppiness, m.wave_scale_min = waves, wind, chop, small
    m.wave_alignment, m.wave_direction, m.damping = 0.4, dirn, 0.4
    m.random_seed, m.time = seed, 2.0
    if foam:
        m.use_foam, m.foam_layer_name, m.foam_coverage = True, "foam", foam
    w = bpy.data.materials.new("sea")
    w.use_nodes = True
    nt, b = nodes_of(w)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value = rough, 1.33
    co = nt.nodes.new("ShaderNodeTexCoord")
    co.object = e  # ripples and foam run on across the tiles
    nz, bp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.6, 8
    nz.noise_dimensions = "4D"
    FLOW.append((nz.inputs["W"], 0.55))
    WATER.append((e, m))
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.12
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if foam:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "foam"
        n2, mul, rmp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeValToRGB")
        n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value, n2.inputs["Roughness"].default_value = 1.7, 15, 0.8
        mul.operation = "MULTIPLY"
        nt.links.new(co.outputs["Object"], n2.inputs["Vector"])
        nt.links.new(at.outputs["Fac"], mul.inputs[0])
        nt.links.new(n2.outputs["Fac"], mul.inputs[1])
        rmp.color_ramp.elements[0].position, rmp.color_ramp.elements[1].position = 0.27, 0.62
        nt.links.new(mul.outputs[0], rmp.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[6].default_value, mx.inputs[7].default_value = (*col, 1), (*foam_col, 1)
        nt.links.new(rmp.outputs[0], mx.inputs["Factor"])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough, 0.8
        nt.links.new(rmp.outputs[0], rr.inputs[0])
        nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    o.data.materials.append(w)
    return e


def haze(center, size, density, col=(0.8, 0.85, 0.9), aniso=0.3, glow=0.0):
    m = bpy.data.materials.new("haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v, out = nt.nodes.new("ShaderNodeVolumePrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    v.inputs["Color"].default_value, v.inputs["Density"].default_value = (*col, 1), density
    v.inputs["Anisotropy"].default_value = aniso
    v.inputs["Emission Color"].default_value, v.inputs["Emission Strength"].default_value = (*col, 1), glow * density  # thick murk settles to `glow`, not to black
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    return box("haze", center, size, m)


def glow(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    m.use_nodes = True
    nt, b = nodes_of(m)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), strength
    b.inputs["Base Color"].default_value = (*col, 1)
    return m


def foam_patch(name, pts_f, nu, nv, density=0.5, col=(0.8, 0.84, 0.84), scale=0.5, sharp=5.0):
    """Broken white water on a surface f(u, v): noise-cut alpha that fades at the edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = nodes_of(m)
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*col, 1), 0.8
    co, uvn = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Roughness"].default_value = scale, 14, 0.72
    mp = nt.nodes.new("ShaderNodeMapping")
    nz.noise_dimensions = "4D"
    FLOW.append((nz.inputs["W"], 0.35))
    nt.links.new(co.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nt.links.new(co.outputs["UV"], uvn.inputs[0])

    def op(kind, a, c):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for s, x in zip(n.inputs, (a, c)):
            if isinstance(x, (int, float)):
                s.default_value = x
            elif x is not None:
                nt.links.new(x, s)
        return n.outputs[0]

    edge = 1.0
    for ax in (0, 1):
        t = uvn.outputs[ax]
        edge = op("MULTIPLY", edge, op("MULTIPLY", op("MULTIPLY", t, op("SUBTRACT", 1.0, t)), 4.0))
    a = op("SUBTRACT", op("ADD", nz.outputs["Fac"], op("MULTIPLY", edge, density)), 0.62)
    cl = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(op("MULTIPLY", a, sharp), cl.inputs[0])
    nt.links.new(cl.outputs[0], b.inputs["Alpha"])
    o = grid(name, nu, nv, pts_f, m, uv=True)
    FOAM[o.name] = mp
    return o


def finish(cam=None):
    if args.cam:
        c = scene.camera
        c.location = args.cam[:3]
        c.rotation_euler = (Vector(args.cam[3:]) - Vector(args.cam[:3])).to_track_quat("-Z", "Y").to_euler()
        c.data.dof.use_dof = False
    setup_render()
    scene.render.use_motion_blur = False
    if os.environ.get("CROP"):  # "left bottom right top" as fractions: only that part, for close looks at faces
        r = scene.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = map(float, os.environ["CROP"].split())
    scene.render.filepath = str(Path(args.out).resolve())
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- motion
def ease(u):
    """0..1 with a soft start and stop but no dead stretch in the middle."""
    u = max(0.0, min(1.0, u))
    return 0.35 * u + 0.65 * u * u * (3 - 2 * u)


def wob(t, seed, rate=1.0):
    """Smooth pseudo-random value in about -1..1."""
    r = random.Random(seed)
    return sum(math.sin(t * rate * r.uniform(0.6, 1.7) * TAU * 0.5 + r.uniform(0, TAU)) for _ in range(3)) / 2.2


def water_moves(vel=(0, 0), speed=1.0):
    """Waves evolve; the tiles slide by `vel` (m/s), which reads as the ship making way."""
    base = [(o, m, o.location.copy()) for o, m in WATER]

    def f(t):
        for o, m, p0 in base:
            m.time = 2.0 + t * speed
            o.location = (p0.x + vel[0] * t, p0.y + vel[1] * t, p0.z)
        for s, r in FLOW:
            s.default_value = 5 + r * t
    ANIM.append(f)


def foam_moves(vel, only=""):
    ms = [m for n, m in FOAM.items() if n.startswith(only)]

    def f(t):
        for m in ms:
            m.inputs["Location"].default_value = (-vel[0] * t, -vel[1] * t, 0)
    ANIM.append(f)


def dolly(p0, l0, p1, l1, dur, shake=0.0):
    """Eased move of the scene camera from (p0 looking at l0) to (p1 looking at l1)."""
    c = scene.camera
    p0, l0, p1, l1 = map(Vector, (p0, l0, p1, l1))

    def f(t):
        u = ease(t / dur)
        p, q = p0.lerp(p1, u), l0.lerp(l1, u)
        if shake:
            p = p + Vector((wob(t, 1), wob(t, 2), wob(t, 3))) * shake
        c.location = p
        c.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler()
    ANIM.append(f)


def orbit(center, a0, a1, r, z, look, dur):
    c = scene.camera

    def f(t):
        a = a0 + (a1 - a0) * ease(t / dur)
        p = Vector((center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, z))
        c.location, c.rotation_euler = p, (Vector(look) - p).to_track_quat("-Z", "Y").to_euler()
    ANIM.append(f)


def rock(o, roll=2.0, pitch=0.8, heave=0.3, period=7.0, phase=0.0, yaw=0.0):
    """A ship working in a seaway, about its built attitude."""
    l0, r0 = o.location.copy(), o.rotation_euler.copy()

    def f(t):
        a = TAU * t / period + phase
        o.rotation_euler = (r0.x + math.radians(pitch) * math.sin(a * 1.31 + 0.7), r0.y + math.radians(roll) * math.sin(a), r0.z + yaw * t)
        o.location.z = l0.z + heave * math.sin(a * 1.31 + 2.0)
    ANIM.append(f)


def falling(name, n, bounds, vel, size, mats, wobble=0.6, streak=None, seed=5, keep=None):
    """n small quads (rain, snow, confetti) that fall and wrap inside `bounds` ((x0,x1),(y0,y1),(z0,z1))."""
    import numpy as np
    g = np.random.default_rng(seed)
    lo, hi = np.array([b[0] for b in bounds]), np.array([b[1] for b in bounds])
    p0, ph, sp = g.uniform(lo, hi, (n, 3)), g.uniform(0, TAU, (n, 3)), g.uniform(0.75, 1.25, (n, 1))
    o = mesh(name, [(0, 0, 0)] * (4 * n), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], mats, [i % len(mats) for i in range(n)], smooth=False)
    v = np.array(vel, float)

    def f(t):
        p = p0 + v * sp * t
        p[:, 0] += wobble * np.sin(ph[:, 0] + t * 1.7) * 0.4
        p[:, 1] += wobble * np.sin(ph[:, 1] + t * 1.3) * 0.4
        p = lo + np.mod(p - lo, hi - lo)
        if streak is not None:
            a, b = np.tile(np.array(streak) * 0.5, (n, 1)) * sp, np.tile([size, 0, 0], (n, 1))
        else:
            q = ph + t * np.array([5.0, 3.6, 4.3]) * wobble
            a = np.stack([np.cos(q[:, 0]) * np.cos(q[:, 1]), np.sin(q[:, 0]) * np.cos(q[:, 1]), np.sin(q[:, 1])], 1)
            b = np.stack([-np.sin(q[:, 0]) * np.cos(q[:, 2]), np.cos(q[:, 0]) * np.cos(q[:, 2]), np.sin(q[:, 2])], 1)
            a, b = a * size, b * size * 0.55
        if keep is not None:
            a = a * keep(p)[:, None]
        o.data.vertices.foreach_set("co", np.stack([p - a - b, p + a - b, p + a + b, p - a + b], 1).ravel())
        o.data.update()
    ANIM.append(f)
    return o


def phases(objs, k=3, rate=0.35, seed=1):
    """k independently timed copies of each baked figure; the 'idle' shape key drives small movement."""
    out = []
    for i, o in enumerate(objs):
        for j in range(k):
            c = o.copy()
            c.data = o.data.copy()
            out.append(c)
            kb = c.data.shape_keys and c.data.shape_keys.key_blocks.get("idle")
            if kb:
                s = seed * 1000 + i * 17 + j
                ANIM.append(lambda t, kb=kb, s=s: setattr(kb, "value", 0.5 + 0.5 * max(-1, min(1, wob(t, s, rate)))))
    return out


def sway(o, amp=0.8, seed=0, rate=0.45):
    """Weight shifting: a small lean about the feet, which stay planted."""
    r0 = o.rotation_euler.copy()

    def f(t):
        o.rotation_euler = (r0.x + math.radians(amp) * wob(t, seed, rate), r0.y + math.radians(amp) * wob(t, seed + 1, rate), r0.z)
    ANIM.append(f)


def flicker(lamp, flame=None, amp=0.10, seed=3):
    e0, s0 = lamp.data.energy, flame.scale.copy() if flame else None

    def f(t):
        k = 1 + amp * wob(t, seed, 5.0) + amp * 0.5 * wob(t, seed + 1, 11.0)
        lamp.data.energy = e0 * k
        if flame:
            flame.scale = (s0.x * (2 - k), s0.y * (2 - k), s0.z * (1 + (k - 1) * 2.2))
    ANIM.append(f)


def toy_scenes():
    import toy
    return toy.SOFT


def render_clip(dur):
    """Still (default), one moment (--at), or every frame into a folder; finished frames are skipped, so a run can resume."""
    if os.environ.get("MINI") or args.scene in toy_scenes():  # the set as a table-top model, see toy.py
        import toy
        toy.miniature(scene, soft=float(os.environ.get("MINI") or toy.SOFT[args.scene]))
    if not args.clip and os.environ.get("TIMES"):  # several moments of one scene: OUT gets the time before its suffix
        out = args.out
        for t in os.environ["TIMES"].split():
            for f in ANIM:
                f(float(t))
            args.out = f"{Path(out).with_suffix('')}_{t}.jpg"
            finish()
        return
    if not args.clip:
        for f in ANIM:
            f(args.at or 0.0)
        return finish()
    setup_render()
    r = scene.render
    r.use_motion_blur, r.use_persistent_data = False, True
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.compression = "PNG", "RGB", 30
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    n = round(dur * FPS)
    for i in list(range(args.first, n, args.every))[:args.count or None]:
        p = out / f"{i:04d}.png"
        if p.exists() and p.stat().st_size > 10000:
            continue
        for f in ANIM:
            f(i / FPS)
        scene.cycles.seed = i if os.environ.get('SEED') == 'vary' else 7  # one noise pattern: the denoiser then stays steadier
        r.filepath = str(out / f"{i:04d}.part.png")
        bpy.ops.render.render(write_still=True)
        os.replace(r.filepath, p)
        print("FRAME", i, "of", n, flush=True)
    if not args.count:
        (out / "DONE").write_text(str(n))
