"""The clay tools: renderer, camera, lamps, slabs, tubes and rooms. They come from the safety-elevator and accelerator-head shorts."""
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from head import RF, SIZE, clay, surf  # noqa: E402
from motion import Trek, blink, keys, planted, rz, spring, stance, wob  # noqa: E402
from puppet import A, REST, Puppet, capsule, egg, fuse, lump, merge, mesh, pen_hand, rot  # noqa: E402

FPS = 30
S = bpy.context.scene


def setup(pct=100, samples=48):
    r, c = S.render, S.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
    if os.environ.get("THREADS"):  # several shots at once on one processor: one thread each wastes the least
        r.threads_mode, r.threads = "FIXED", int(os.environ["THREADS"])
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 94
    c.device, c.samples, c.use_adaptive_sampling = "CPU", samples, True
    if sys.platform == "darwin":  # a Mac renders on its own graphics chip
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "METAL"
        p.refresh_devices()
        for d in p.devices:
            d.use = d.type == "METAL"
        c.device = "GPU"
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    if samples <= 4 and sys.platform != "darwin":  # quick drafts on a processor
        c.denoising_prefilter = "FAST"
        c.use_adaptive_sampling, c.denoising_quality = False, "BALANCED"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 3, 2, 1, 1
    c.adaptive_threshold, r.use_persistent_data = 0.05, True
    c.sample_clamp_indirect = 4
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"


def camera(pos, look, lens, fstop, focus):
    o = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    S.collection.objects.link(o)
    S.camera = o
    o.location, o.rotation_euler = pos, (V(look) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    o.data.sensor_fit, o.data.sensor_width, o.data.lens = "HORIZONTAL", 24, lens
    o.data.dof.use_dof, o.data.dof.aperture_fstop = True, fstop
    o.data.dof.focus_distance = (V(focus) - V(pos)).length
    return o


def world(col, k):
    w = S.world = bpy.data.worlds.new("w")
    if not w.node_tree:
        w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value, b.inputs[1].default_value = (*col, 1), k


def lamp(kind, loc, energy, col, size=0.5, look=None, angle=None):
    o = bpy.data.objects.new(kind, bpy.data.lights.new(kind, kind))
    S.collection.objects.link(o)
    o.location, o.data.energy, o.data.color = loc, energy, col
    if kind == "AREA":
        o.data.size, o.visible_camera = size, False
    else:
        o.data.shadow_soft_size = size
    if angle:
        o.data.spot_size, o.data.spot_blend = math.radians(angle), 0.6
    if look is not None:
        o.rotation_euler = (V(look) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def glow(col, k):
    m = bpy.data.materials.new("glow")
    m.node_tree or setattr(m, "use_nodes", True)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


def box(c, size, m, bev=0.02, rot=(0, 0, 0), n=None):
    """A slab of clay: rounded edges that are not quite straight."""
    h = A(size, float) / 2
    r = min(max(bev, 0.016), h.min() * 0.9)
    k = [max(3, min(26, int(v / 0.055) + 2)) for v in size]
    VV, F = [], []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        tu, tw = (np.concatenate([[-1], np.linspace(-1 + r / h[q], 1 - r / h[q], k[q]), [1]]) for q in (u, w))
        for sg in (-1, 1):
            o = len(VV)
            for i in tu:
                for j in tw:
                    p = np.zeros(3)
                    p[ax], p[u], p[w] = sg * h[ax], i * h[u], j * h[w]
                    q = np.clip(p, -(h - r), h - r)
                    d = p - q
                    VV.append(q + d / max(1e-9, np.linalg.norm(d)) * r)
            M = len(tw)
            F += [(o + i * M + j, o + (i + 1) * M + j, o + (i + 1) * M + j + 1, o + i * M + j + 1)[::sg] for i in range(len(tu) - 1) for j in range(M - 1)]
    VV = lump(A(VV) + A(c) * 0, min(0.010, h.min() * 0.16), 5, float(np.sum(A(c)) * 1.3)) if max(size) < 6 else A(VV)
    o = mesh("box", VV, F, m)
    o.location, o.rotation_euler = c, rot
    return o


def tube(pts, r, m, n=12):
    return mesh("tube", *merge([capsule(a, b, r, r, n, 3) for a, b in zip(pts, pts[1:])]), m)


def co(o, P):
    o.data.vertices.foreach_set("co", np.ascontiguousarray(P, np.float32).ravel())
    o.data.update()


def room(wallc, floorc, y=1.5, light=1.0, warm=(1.0, 0.84, 0.64)):
    wall, floor, skirt = clay("wall", wallc, 0.85, 0.3, far=True), clay("floor", floorc, 0.75, 0.3, far=True), clay("skirt", tuple(c * 0.45 for c in wallc), 0.7, 0.3, far=True)
    box((0, y + 0.08, 2.2), (12, 0.16, 5.0), wall)
    box((0, 0, -0.06), (12, 9, 0.12), floor)
    box((0, y - 0.03, 0.55), (12, 0.08, 1.1), skirt, 0.03)
    world((0.6, 0.68, 0.8), 0.32 * light)
    lamp("AREA", (-2.4, -3.6, 3.8), 270 * light, warm, 1.8, (0, 0, 1.3))
    lamp("AREA", (2.6, -2.2, 2.6), 85 * light, (0.55, 0.75, 1.0), 1.6, (0, 0, 1.3))
