"""Maya lowland forest and the lidar survey: two clips the Remotion cut (src/shorts/maya-city-valeriana) plays.

Not part of `npm run setup`: run tools/blender/fetch_assets.sh once, then with an installed Blender 5.3:
  blender -b --factory-startup --python tools/blender/maya_survey.py -- --clip flight --out /tmp/m/flight
  ffmpeg -framerate 30 -i /tmp/m/flight/%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p public/3d/maya-flight.mp4
--only N [N ...] renders stills (to check a look); --width 540 for quick tests; --save FILE keeps the .blend.

Clips (1080x1920, 30 fps):
- flight (420 frames): a low aerial over unbroken semi-evergreen lowland forest at morning; a twin-engine
  survey plane (generic, no markings) flies away from the camera; at 4.3 s a green scanning laser sweeps
  side to side from its belly and leaves hit points on the leaves; from 6.7 s the camera rises and pulls
  back so the scanned swath reads as a long stripe of points, coloured by height above the ground.
- through (255 frames): close over the canopy, beams come down; some pass through gaps and leave points
  on the forest floor; from 3.8 s a sweep turns the trees into points and strips them away, leaving the
  bare ground as a grey hillshade with a few low, rounded mounds. The terrain is generic: no buildings.

The hit points are real ray casts against the tree meshes (and the ground where a ray misses every tree),
so points sit on leaves and only rays through gaps reach the floor. Scan rate, plane height and swath are
illustrative, not a real survey's parameters (A6: noted in the SOURCES block, not on screen).

Assets, all Poly Haven, CC0 (polyhaven.com/license), fetched by tools/blender/fetch_assets.sh into
tools/blender/assets/ (git-ignored):
- island_tree_01  https://polyhaven.com/a/island_tree_01  (Rob Tuytel, Rico Cilliers) 1K .blend
- island_tree_02  https://polyhaven.com/a/island_tree_02  (Rob Tuytel, Rico Cilliers) 1K .blend
- island_tree_03  https://polyhaven.com/a/island_tree_03  (Rob Tuytel, Rico Cilliers) 1K .blend
- tree_small_02   https://polyhaven.com/a/tree_small_02   (Rico Cilliers) 1K .blend
- shrub_02        https://polyhaven.com/a/shrub_02        (Rico Cilliers) 1K .blend
- forest_leaves_02 https://polyhaven.com/a/forest_leaves_02 (texture, 2K JPG)
- kloofendal_misty_morning_puresky https://polyhaven.com/a/kloofendal_misty_morning_puresky (HDRI, 4K)
Files come from https://dl.polyhaven.org/file/ph-assets/ (Models/blend/1k/<id>/, Textures/jpg/2k/<id>/,
HDRIs/hdr/4k/). Everything else (terrain, plane, laser, mist, points) is procedural, own work.
"""
import argparse
import math
import random
import re
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree

p = argparse.ArgumentParser()
p.add_argument("--clip", required=True, choices=["flight", "through", "hook", "reveal", "city", "named", "thumb"])
p.add_argument("--state", choices=["day", "ruin"], default="day", help="named: the city in its day, or today")
p.add_argument("--overlay", action="store_true", help="hook: render only the glowing outline, on transparent film")
p.add_argument("--aspect", choices=["v", "h"], default="v", help="thumb: vertical 9:16 or horizontal 16:9")
p.add_argument("--out", required=True)
p.add_argument("--width", type=int, default=1080)
p.add_argument("--samples", type=int, default=48)
p.add_argument("--look", default="v8", choices=["v7", "v8"], help="v8: lower warmer sun, more haze, weathered stucco (the depth and texture pass)")
p.add_argument("--only", type=int, nargs="*", help="render just these frames (stills for checking)")
p.add_argument("--cpu", action="store_true")
p.add_argument("--engine", choices=["cycles", "eevee"], default="cycles")
p.add_argument("--save", help="also save the built scene to this .blend")
p.add_argument("--people", choices=["v8", "still", "walk"], default="v8", help="v8: walkers and swaying figures; still: a frozen moment, nobody moves along or turns on the ground; walk: real steps and gestures (make_people.py --move)")
p.add_argument("--cam", type=float, nargs="+", help="motion tests: hold the camera at its place on this frame, or at x y z, looking at x y z")
p.add_argument("--motion", action="store_true", help="city/named: print camera speeds and tag-window visibility, render nothing")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else None)

T0 = time.time()
FPS = 30
V8 = args.look == "v8"
CLIP = args.clip
NAMED_CITY_BEATS = [720, 762, 804, 843, 862, 880, 898, 916, 934, 952, 970, 988, 1006, 1024, 1042, 1060, 1078, 1096, 1114, 1132, 1150, 1168]  # clip frames (VO v6)
LEN = {"flight": 420, "through": 255, "hook": 540, "reveal": 480, "city": 737, "named": 1199, "thumb": 1}[CLIP]
ASSETS = Path(__file__).resolve().parent / "assets"
rng = random.Random(11)
nrng = np.random.default_rng(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, LEN


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


def link(o, coll=None):
    (coll or scene.collection).objects.link(o)
    return o


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- terrain
# Through: a few low rounded mounds near the scene centre (generic relief, not buildings).
MOUNDS = [(-14, 22, 4.0, 15), (26, 48, 2.9, 11), (40, 6, 4.7, 19), (-36, 62, 2.3, 10), (8, 80, 3.4, 14)] if CLIP == "through" else []


def ground_z(x, y):
    h = 16.0 * noise.fractal(Vector((x * 0.0011, y * 0.0011, 0.37)), 0.7, 2.0, 4, noise_basis="PERLIN_NEW")
    h += 2.5 * noise.noise(Vector((x * 0.007, y * 0.007, 1.9)), noise_basis="PERLIN_NEW")
    h += 0.35 * noise.noise(Vector((x * 0.09, y * 0.09, 4.1)), noise_basis="PERLIN_NEW")  # micro relief for the hillshade
    for mx, my, mh, mr in MOUNDS:
        d2 = ((x - mx) ** 2 + (y - my) ** 2) / (mr * mr)
        if d2 < 9:
            h += mh * math.exp(-d2)
    return h


def grid_mesh(name, x0, x1, y0, y1, step, z_off=0.0, hole=None):
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    xs = np.linspace(x0, x1, nx)
    ys = np.linspace(y0, y1, ny)
    verts = [(x, y, ground_z(x, y) + z_off) for y in ys for x in xs]
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if hole:
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if hole[0] < cx < hole[1] and hole[2] < cy < hole[3]:
                    continue
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    return link(bpy.data.objects.new(name, me))


# ---------------------------------------------------------------- node helpers


def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def math_node(nt, op, a, b=None, clamp=False):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    m.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


def set_interp(idblock, kind):
    for fc in fcurves(idblock):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    out = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    return m, m.node_tree, out


# ---------------------------------------------------------------- the sweep (through)
# u: position along SWEEP_AXIS; the front moves +u, and what it has passed is stripped.
# Through now fades the whole canopy at once (axis 0): "Passed" is simply how far the fade has run.
SWEEP_AXIS = Vector((0, 0, 0))
F_SWEEP0, F_SWEEP1 = 130, 200
U0, U1 = -10.0, 34.0


def front_at(f):
    return lerp(U0, U1, smooth((f - F_SWEEP0) / (F_SWEEP1 - F_SWEEP0)))


sweep_group = None


def make_sweep_group():
    """Node group: Vis (1 = still standing), Passed (metres the front is past this point)."""
    g = bpy.data.node_groups.new("sweep", "ShaderNodeTree")
    g.interface.new_socket("Vis", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Passed", in_out="OUTPUT", socket_type="NodeSocketFloat")
    go = g.nodes.new("NodeGroupOutput")
    geo = g.nodes.new("ShaderNodeNewGeometry")
    dot = g.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = SWEEP_AXIS
    g.links.new(geo.outputs["Position"], dot.inputs[0])
    front = g.nodes.new("ShaderNodeValue")
    front.name = "front"
    for f in range(F_SWEEP0 - 1, F_SWEEP1 + 2):
        front.outputs[0].default_value = front_at(f)
        front.outputs[0].keyframe_insert("default_value", frame=f)
    set_interp(g, "LINEAR")
    nz = g.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.9
    nz.inputs["Detail"].default_value = 3.0
    g.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    passed = math_node(g, "SUBTRACT", front.outputs[0], dot.outputs["Value"])
    jitter = math_node(g, "MULTIPLY", math_node(g, "SUBTRACT", nz.outputs["Fac"], 0.5), 14.0)
    vis = math_node(g, "LESS_THAN", math_node(g, "ADD", passed, jitter), 0.0)
    g.links.new(vis, go.inputs["Vis"])
    g.links.new(passed, go.inputs["Passed"])
    return g


if CLIP == "through":
    sweep_group = make_sweep_group()


def sweep_node(nt):
    n = nt.nodes.new("ShaderNodeGroup")
    n.node_tree = sweep_group
    return n


def add_dissolve(mat):
    """Wrap a material so the sweep cuts it away (stochastically at the front)."""
    nt = mat.node_tree
    outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
    out = next((n for n in outs if n.is_active_output), outs[0])
    if not out.inputs["Surface"].links:
        return
    src = out.inputs["Surface"].links[0].from_socket
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    sw = sweep_node(nt)
    nt.links.new(sw.outputs["Vis"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(src, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def add_leaf_variation(mat):
    """Per-tree hue / saturation / value jitter on the leaf colour, so the canopy is not one green."""
    nt = mat.node_tree
    target = None
    for n in nt.nodes:
        if n.type == "GROUP" and "Diffuse" in n.inputs and n.inputs["Diffuse"].links:
            target = n.inputs["Diffuse"]
        elif n.type == "BSDF_PRINCIPLED" and n.inputs["Base Color"].links:
            target = target or n.inputs["Base Color"]
    if target is None:
        return
    src = target.links[0].from_socket
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    r = oi.outputs["Random"]
    nt.links.new(math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", r, 0.5), 0.06), 0.59), hsv.inputs["Hue"])
    r2 = math_node(nt, "FRACT", math_node(nt, "MULTIPLY", r, 7.31))
    nt.links.new(math_node(nt, "ADD", math_node(nt, "MULTIPLY", r2, 0.4), 1.15), hsv.inputs["Saturation"])
    r3 = math_node(nt, "FRACT", math_node(nt, "MULTIPLY", r, 13.7))
    nt.links.new(math_node(nt, "ADD", math_node(nt, "MULTIPLY", r3, 0.5), 0.55), hsv.inputs["Value"])
    nt.links.new(src, hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], target)


# ---------------------------------------------------------------- tree assets
TREE_SPECS = [  # (blend id, object, share of trees, crown width range in m, height stretch)
    ("island_tree_01", "island_tree_01_LOD1", 0.32, (14, 24), (1.0, 1.25)),
    ("island_tree_02", "island_tree_02_LOD1", 0.22, (13, 21), (1.15, 1.5)),
    ("island_tree_03", "island_tree_03_LOD1", 0.22, (12, 19), (1.2, 1.6)),
    ("tree_small_02", "tree_small_02_LOD1", 0.24, (11, 17), (1.0, 1.25)),
]


def append_object(blend_id, obj_name):
    path = ASSETS / "models" / blend_id / f"{blend_id}_1k.blend"
    if not path.exists():
        sys.exit(f"missing {path}: run tools/blender/fetch_assets.sh first")
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [obj_name]
    o = dst.objects[0]
    tex = ASSETS / "models" / blend_id / "textures"
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                img = n.image
                if Path(bpy.path.abspath(img.filepath)).exists():
                    continue
                stem = Path(img.filepath or img.name).stem
                for cand in (stem, stem + "_1k"):
                    hit = list(tex.glob(cand + ".*"))
                    if hit:
                        img.filepath = str(hit[0])
                        img.reload()
                        break
                else:
                    print("WARNING texture not found:", img.filepath)
    return o


protos_coll = bpy.data.collections.new("tree_protos")
PROTOS = []
for i, (bid, oname, share, wr, hs) in enumerate(TREE_SPECS):
    o = append_object(bid, oname)
    o.name = f"t{i}_{bid}"
    o.location = (0, 0, 0)
    protos_coll.objects.link(o)
    PROTOS.append(o)
    for m in o.data.materials:
        if "leaves" in m.name:
            add_leaf_variation(m)
        if CLIP == "through":
            add_dissolve(m)
log("trees appended")

# Local ray-cast structures per prototype.
PROTO_BVH, PROTO_W, PROTO_TRIS = [], [], []
for o in PROTOS:
    me = o.data
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    PROTO_BVH.append(BVHTree.FromPolygons(co.tolist(), tri.tolist(), all_triangles=True))
    PROTO_W.append(max(o.dimensions.x, o.dimensions.y))
    PROTO_TRIS.append(co[tri].mean(axis=1))  # triangle centres, for the dissolve point clouds
log("BVH built", [tuple(round(x,2) for x in o.dimensions) for o in PROTOS], [tuple(round(x,2) for x in o.scale) for o in PROTOS], PROTO_W)


# ---------------------------------------------------------------- forest placement
class Tree:
    __slots__ = ("pos", "tid", "rot", "scl", "r", "top", "M", "Minv")


def place_forest(x0, x1, y0, y1, spacing, clear=()):
    trees = []
    shares = np.cumsum([s[2] for s in TREE_SPECS])
    y = y0
    row = 0
    while y < y1:
        x = x0 + (spacing * 0.5 if row % 2 else 0)
        while x < x1:
            px = x + rng.uniform(-0.45, 0.45) * spacing
            py = y + rng.uniform(-0.45, 0.45) * spacing
            x += spacing
            if any((px - cx) ** 2 + (py - cy) ** 2 < cr * cr for cx, cy, cr in clear):
                continue
            t = Tree()
            t.tid = min(int(np.searchsorted(shares, rng.random() * shares[-1])), len(TREE_SPECS) - 1)
            spec = TREE_SPECS[t.tid]
            w = rng.uniform(*spec[3])
            s = w / PROTO_W[t.tid]
            sz = s * rng.uniform(*spec[4])
            t.scl = (s, s, sz)
            t.rot = rng.uniform(0, 2 * math.pi)
            t.pos = Vector((px, py, ground_z(px, py) - 0.3))
            t.r = w * 0.55
            t.top = t.pos.z + PROTOS[t.tid].dimensions.z * sz
            t.M = Matrix.Translation(t.pos) @ Matrix.Rotation(t.rot, 4, "Z") @ Matrix.Diagonal((*t.scl, 1))
            t.Minv = t.M.inverted()
            trees.append(t)
        y += spacing * 0.87
        row += 1
    return trees


def instancer(name, items, coll, sweep=False):
    me = bpy.data.meshes.new(name + "_pts")
    me.vertices.add(len(items))
    me.vertices.foreach_set("co", np.array([tuple(t.pos) for t in items], np.float32).ravel())
    a = me.attributes.new("tid", "INT", "POINT")
    a.data.foreach_set("value", [t.tid for t in items])
    a = me.attributes.new("rot", "FLOAT", "POINT")
    a.data.foreach_set("value", [t.rot for t in items])
    a = me.attributes.new("scl", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.array([t.scl for t in items], np.float32).ravel())
    me.update()
    host = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    ci = ng.nodes.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = ng.nodes.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True

    def named(n, dt):
        na = ng.nodes.new("GeometryNodeInputNamedAttribute")
        na.data_type = dt
        na.inputs["Name"].default_value = n
        return na.outputs["Attribute"]

    cmb = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(named("rot", "FLOAT"), cmb.inputs["Z"])
    e2r = ng.nodes.new("FunctionNodeEulerToRotation")
    ng.links.new(cmb.outputs[0], e2r.inputs[0])
    pts = gi.outputs[0]
    if sweep:
        # Instances the sweep front has fully passed are removed (a fully transparent crown is dozens of
        # transparent layers deep, and rays that run out of transparent bounces come back black).
        fv = ng.nodes.new("ShaderNodeValue")
        for f in range(F_SWEEP0 - 1, F_SWEEP1 + 2):
            fv.outputs[0].default_value = front_at(f)
            fv.outputs[0].keyframe_insert("default_value", frame=f)
        set_interp(ng, "LINEAR")
        pos = ng.nodes.new("GeometryNodeInputPosition")
        sep = ng.nodes.new("ShaderNodeSeparateXYZ")
        ng.links.new(pos.outputs[0], sep.inputs[0])
        gone = ng.nodes.new("FunctionNodeCompare")
        gone.data_type = "FLOAT"
        gone.operation = "GREATER_THAN"
        sub = ng.nodes.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        ng.links.new(fv.outputs[0], sub.inputs[0])
        sub.inputs[1].default_value = 0.0  # global fade, no position term
        ng.links.new(sub.outputs[0], gone.inputs["A"])
        gone.inputs["B"].default_value = 26.0
        dele = ng.nodes.new("GeometryNodeDeleteGeometry")
        ng.links.new(pts, dele.inputs["Geometry"])
        ng.links.new(gone.outputs[0], dele.inputs["Selection"])
        pts = dele.outputs[0]
    ng.links.new(pts, iop.inputs["Points"])
    ng.links.new(ci.outputs[0], iop.inputs["Instance"])
    ng.links.new(named("tid", "INT"), iop.inputs["Instance Index"])
    ng.links.new(e2r.outputs[0], iop.inputs["Rotation"])
    ng.links.new(named("scl", "FLOAT_VECTOR"), iop.inputs["Scale"])
    ng.links.new(iop.outputs["Instances"], go.inputs[0])
    host.modifiers.new(name, "NODES").node_group = ng
    return host


CELL = 20.0


def build_grid(trees):
    g = {}
    for i, t in enumerate(trees):
        g.setdefault((int(t.pos.x // CELL), int(t.pos.y // CELL)), []).append(i)
    return g


def cast(origin, d, trees, grid):
    """First hit of a ray from high above against tree meshes, else the ground. Returns (point, on_tree)."""
    d = d.normalized()
    tg = (origin.z - 0.0) / -d.z
    zg = ground_z(origin.x + d.x * tg, origin.y + d.y * tg)
    t_top = (origin.z - (zg + 60)) / -d.z
    t_bot = (origin.z - (zg - 25)) / -d.z
    a = origin + d * t_top
    b = origin + d * t_bot
    cand = set()
    n = max(2, int((b.xy - a.xy).length / 8) + 2)
    for k in range(n):
        q = a.lerp(b, k / (n - 1))
        cx, cy = int(q.x // CELL), int(q.y // CELL)
        for ix in (cx - 1, cx, cx + 1):
            for iy in (cy - 1, cy, cy + 1):
                cand.update(grid.get((ix, iy), ()))
    best, best_d = None, 1e18
    seg = b.xy - a.xy
    sl2 = max(seg.length_squared, 1e-9)
    for i in cand:
        t = trees[i]
        w = t.pos.xy - a.xy
        u = max(0.0, min(1.0, w.dot(seg) / sl2))
        if (a.xy + seg * u - t.pos.xy).length > t.r + 1.0:
            continue
        lo = t.Minv @ origin
        ld = t.Minv.to_3x3() @ d
        hit, _, _, _ = PROTO_BVH[t.tid].ray_cast(lo, ld.normalized())
        if hit is None:
            continue
        wp = t.M @ hit
        dist = (wp - origin).length
        if dist < best_d:
            best, best_d = wp, dist
    if best is not None:
        return best, True
    lo_t, hi_t = t_top, t_bot  # bisect the ground crossing
    for _ in range(28):
        mid = (lo_t + hi_t) / 2
        q = origin + d * mid
        if q.z > ground_z(q.x, q.y):
            lo_t = mid
        else:
            hi_t = mid
    return origin + d * hi_t, False


# ---------------------------------------------------------------- materials
def ground_material():
    m, nt, out = new_mat("ground")
    tc = node(nt, "ShaderNodeTexCoord")
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 3.0, 1 / 3.0, 1 / 3.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    imgs = {}
    for k, fn in [("diff", "diffuse"), ("nor", "nor_gl"), ("rough", "rough")]:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(ASSETS / "forest_leaves_02" / f"forest_leaves_02_{fn}_2k.jpg"))
        if k != "diff":
            t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"
        t.projection_blend = 0.3
        nt.links.new(mp.outputs[0], t.inputs["Vector"])
        imgs[k] = t
    bs = node(nt, "ShaderNodeBsdfPrincipled")
    nm = node(nt, "ShaderNodeNormalMap")
    nt.links.new(imgs["nor"].outputs["Color"], nm.inputs["Color"])
    nt.links.new(imgs["diff"].outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(imgs["rough"].outputs["Color"], bs.inputs["Roughness"])
    nt.links.new(nm.outputs[0], bs.inputs["Normal"])
    shader = bs.outputs[0]
    if CLIP == "through":
        # The ground darkens as the canopy fades, so the point cloud dominates.
        hs = node(nt, "ShaderNodeEmission", Color=(0.0, 0.0, 0.0, 1), Strength=0.0)
        sw = sweep_node(nt)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = 2.0
        mr.inputs["From Max"].default_value = 16.0
        nt.links.new(sw.outputs["Passed"], mr.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mr.outputs[0], mix.inputs[0])
        nt.links.new(shader, mix.inputs[1])
        nt.links.new(hs.outputs[0], mix.inputs[2])
        shader = mix.outputs[0]
    nt.links.new(shader, out.inputs["Surface"])
    return m


def far_canopy_material():
    """Beyond the modelled trees: crown-sized cells with bump, fading into the haze."""
    m, nt, out = new_mat("far_canopy")
    tc = node(nt, "ShaderNodeTexCoord")
    vor = node(nt, "ShaderNodeTexVoronoi", Scale=1 / 13.0)
    vor.feature = "SMOOTH_F1"
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nz = node(nt, "ShaderNodeTexNoise", Scale=1 / 60.0, Detail=4.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.25, (0.018, 0.04, 0.012, 1)
    els[1].position, els[1].color = 0.75, (0.07, 0.1, 0.03, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    dark = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", vor.outputs["Distance"], 0.9))
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.blend_type = "MULTIPLY"
    col.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], col.inputs["A"])
    nt.links.new(dark, col.inputs["B"])
    bump = node(nt, "ShaderNodeBump", Strength=0.9, Distance=2.0)
    nt.links.new(math_node(nt, "SUBTRACT", 1.0, vor.outputs["Distance"]), bump.inputs["Height"])
    bs = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.85)
    nt.links.new(col.outputs["Result"], bs.inputs["Base Color"])
    nt.links.new(bump.outputs[0], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    if CLIP == "through":
        add_dissolve(m)
    return m


def point_material(through_cloud=False):
    """Lidar returns: emission coloured by height above the ground ('h'), flaring when new ('birth')."""
    m, nt, out = new_mat("points_cloud" if through_cloud else "points")
    h = nt.nodes.new("ShaderNodeAttribute")
    h.attribute_name = "h"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    stops = [(0.0, (0.15, 0.05, 0.85)), (0.12, (0.0, 0.45, 1.0)), (0.35, (0.0, 0.95, 0.55)),
             (0.6, (0.95, 0.95, 0.05)), (0.8, (1.0, 0.45, 0.0)), (1.0, (1.0, 0.08, 0.05))]
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, c in stops[1:-1]:
        e = els.new(pos)
        e.color = (*c, 1)
    nt.links.new(math_node(nt, "DIVIDE", h.outputs["Fac"], 32.0), ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    if through_cloud:
        # Tree points: appear as the front passes, flare, then fade away behind it.
        sw = sweep_node(nt)
        passed = sw.outputs["Passed"]
        flare = math_node(nt, "EXPONENT", math_node(nt, "DIVIDE", math_node(nt, "MULTIPLY", passed, -1.0), 5.0))
        strength = math_node(nt, "ADD", math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", flare, 9.0), 9.0), 1.6)
        alive = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", passed, -2.0),
                          math_node(nt, "LESS_THAN", passed, 30.0))
        nt.links.new(strength, em.inputs["Strength"])
        nt.links.new(alive, mix.inputs[0])
    else:
        birth = nt.nodes.new("ShaderNodeAttribute")
        birth.attribute_name = "birth"
        fr = nt.nodes.new("ShaderNodeValue")
        fr.name = "frame"
        for f in (1, LEN):
            fr.outputs[0].default_value = f
            fr.outputs[0].keyframe_insert("default_value", frame=f)
        set_interp(nt, "LINEAR")
        age = math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", fr.outputs[0], birth.outputs["Fac"]), 0.0)
        flare = math_node(nt, "EXPONENT", math_node(nt, "DIVIDE", math_node(nt, "MULTIPLY", age, -1.0), 5.0))
        strength = math_node(nt, "ADD", math_node(nt, "MULTIPLY", flare, 14.0), 2.2)
        nt.links.new(strength, em.inputs["Strength"])
        mix.inputs[0].default_value = 1.0
        if CLIP == "through":  # at the end the cloud settles to the grey of the dataset (the reveal's opening)
            g = nt.nodes.new("ShaderNodeValue")
            for f, val in ((1, 0.0), (222, 0.0), (LEN, 1.0)):
                g.outputs[0].default_value = val
                g.outputs[0].keyframe_insert("default_value", frame=f)
            set_interp(nt, "LINEAR")
            gm_ = nt.nodes.new("ShaderNodeMix")
            gm_.data_type = "RGBA"
            nt.links.new(g.outputs[0], gm_.inputs["Factor"])
            nt.links.new(ramp.outputs["Color"], gm_.inputs[6])
            gm_.inputs[7].default_value = (0.82, 0.86, 0.9, 1)
            nt.links.new(gm_.outputs[2], em.inputs["Color"])
            nt.links.new(math_node(nt, "MULTIPLY", strength, math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", g.outputs[0], 0.55))), em.inputs["Strength"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def point_cloud(name, pts, hs, births, mat, radius_keys):
    """Points as a mesh, turned into a Cycles point cloud by geometry nodes; a point shows from its
    birth frame on; radius animated by (frame, radius) keys."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(pts))
    me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    a = me.attributes.new("h", "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(hs, np.float32))
    a = me.attributes.new("birth", "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(births, np.float32))
    me.update()
    o = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    m2p = ng.nodes.new("GeometryNodeMeshToPoints")
    st = ng.nodes.new("GeometryNodeInputSceneTime")
    na = ng.nodes.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT"
    na.inputs["Name"].default_value = "birth"
    cmp = ng.nodes.new("FunctionNodeCompare")
    cmp.data_type = "FLOAT"
    cmp.operation = "GREATER_THAN"
    ng.links.new(na.outputs["Attribute"], cmp.inputs[0])
    ng.links.new(st.outputs["Frame"], cmp.inputs[1])
    dele = ng.nodes.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    rad = ng.nodes.new("ShaderNodeValue")
    for f, r in radius_keys:
        rad.outputs[0].default_value = r
        rad.outputs[0].keyframe_insert("default_value", frame=f)
    set_interp(ng, "LINEAR")
    sm = ng.nodes.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = mat
    ng.links.new(gi.outputs[0], m2p.inputs["Mesh"])
    ng.links.new(rad.outputs[0], m2p.inputs["Radius"])
    ng.links.new(m2p.outputs[0], dele.inputs["Geometry"])
    ng.links.new(cmp.outputs[0], dele.inputs["Selection"])
    ng.links.new(dele.outputs[0], sm.inputs["Geometry"])
    ng.links.new(sm.outputs[0], go.inputs[0])
    o.modifiers.new(name, "NODES").node_group = ng
    return o


def beam_material():
    m, nt, out = new_mat("beam")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    em = node(nt, "ShaderNodeEmission", Color=(0.05, 1.0, 0.12, 1))
    nt.links.new(math_node(nt, "MULTIPLY", oi.outputs["Alpha"], 9.0), em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(tr.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def beams(n, mat, radius):
    me = bpy.data.meshes.new("beam")
    seg = 8
    verts = [(math.cos(2 * math.pi * i / seg), math.sin(2 * math.pi * i / seg), z) for z in (0.0, 1.0) for i in range(seg)]
    faces = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    obs = []
    for i in range(n):
        o = link(bpy.data.objects.new(f"beam{i}", me))
        o.rotation_mode = "QUATERNION"
        o.visible_shadow = False
        o.visible_diffuse = False
        o.visible_glossy = False
        o.visible_transmission = False
        o.visible_volume_scatter = False
        o["r"] = radius
        obs.append(o)
    return obs


def key_beam(o, f, a, b, weight):
    d = b - a
    L = d.length
    o.location = a
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()) if L > 0 else Quaternion()
    r = o["r"] if weight > 0 else 0.0
    o.scale = (r, r, L if weight > 0 else 0.0)
    o.color = (1, 1, 1, weight)
    for path in ("location", "rotation_quaternion", "scale", "color"):
        o.keyframe_insert(path, frame=f)


# ---------------------------------------------------------------- survey plane
def plane_materials():
    def pr(name, col, rough, coat=0.0):
        m, nt, out = new_mat(name)
        bs = node(nt, "ShaderNodeBsdfPrincipled", Roughness=rough)
        bs.inputs["Base Color"].default_value = (*col, 1)
        bs.inputs["Coat Weight"].default_value = coat
        nt.links.new(bs.outputs[0], out.inputs["Surface"])
        return m

    paint = pr("paint", (0.82, 0.82, 0.8), 0.28, coat=0.4)
    stripe = pr("stripe", (0.025, 0.07, 0.26), 0.3, coat=0.4)
    glass = pr("glass", (0.01, 0.012, 0.015), 0.06, coat=1.0)
    dark = pr("dark", (0.03, 0.03, 0.03), 0.5)
    m, nt, out = new_mat("prop")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    bs = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.5)
    bs.inputs["Base Color"].default_value = (0.04, 0.04, 0.04, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, grad.outputs["Fac"]), 0.35), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(bs.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return paint, stripe, glass, dark, m


def loft(name, stations, segs, matfn, mats):
    """Closed body from elliptical rings along y: stations are (y, half-width, half-height, centre z)."""
    verts, faces, fmat = [], [], []
    for (s, rw, rh, zc) in stations:
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((rw * math.cos(a), s, zc + rh * math.sin(a)))
    n = len(stations)
    for j in range(n - 1):
        for k in range(segs):
            a0 = j * segs + k
            a1 = j * segs + (k + 1) % segs
            faces.append((a0, a1, a1 + segs, a0 + segs))
            fmat.append(matfn((stations[j][0] + stations[j + 1][0]) / 2, 2 * math.pi * (k + 0.5) / segs))
    for end, idx in ((0, 0), (n - 1, (n - 1) * segs)):
        c = len(verts)
        s, rw, rh, zc = stations[end]
        verts.append((0, s, zc))
        for k in range(segs):
            f = (idx + k, idx + (k + 1) % segs, c)
            faces.append(f if end else f[::-1])
            fmat.append(matfn(s, 0.0))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", fmat)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    o.modifiers.new("sub", "SUBSURF").levels = 2
    o.modifiers["sub"].render_levels = 2
    return o


def airfoil_surface(name, sections, mat, n=12, vertical=False):
    """Lofted wing: sections are (span position, leading-edge y, chord, thickness ratio, height)."""
    prof = [(1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    ring = [(x, 1) for x in prof] + [(x, -1) for x in prof[-2:0:-1]]
    m = len(ring)
    verts, faces = [], []
    for (sp, le, ch, th, h) in sections:
        for x, sgn in ring:
            yt = 5 * th * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4)
            yy = le - x * ch
            zz = sgn * yt * ch
            verts.append((zz, yy, sp) if vertical else (sp, yy, h + zz))
    for j in range(len(sections) - 1):
        for k in range(m):
            a0, a1 = j * m + k, j * m + (k + 1) % m
            faces.append((a0, a1, a1 + m, a0 + m))
    faces.append(tuple(range(m))[::-1])
    faces.append(tuple(range((len(sections) - 1) * m, len(sections) * m)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    o.modifiers.new("sub", "SUBSURF").levels = 1
    return o


def build_plane():
    paint, stripe, glass, dark, prop = plane_materials()
    root = link(bpy.data.objects.new("plane", None))
    parts = []
    st = [(-5.6, 0.08, 0.16, 0.62), (-4.8, 0.24, 0.34, 0.42), (-3.6, 0.46, 0.58, 0.2), (-2.2, 0.66, 0.8, 0.04),
          (-1.0, 0.74, 0.87, 0.0), (1.0, 0.75, 0.88, 0.0), (2.6, 0.72, 0.85, 0.0), (3.6, 0.6, 0.7, -0.06),
          (4.5, 0.42, 0.48, -0.12), (5.15, 0.22, 0.25, -0.16), (5.45, 0.06, 0.07, -0.17)]
    dense = []
    for i in range(len(st) - 1):
        a, b = st[i], st[i + 1]
        k = max(2, int((b[0] - a[0]) / 0.25))
        for j in range(k):
            dense.append(tuple(lerp(a[q], b[q], j / k) for q in range(4)))
    dense.append(st[-1])

    def fus_mat(y, a):
        deg = math.degrees(a) % 360
        if 3.0 < y < 4.25 and 35 < deg < 145:
            return 2  # windscreen
        if -1.9 < y < 2.5 and (18 < deg < 38 or 142 < deg < 162) and ((y + 1.9) / 0.78) % 1 < 0.62:
            return 2  # cabin windows
        if -4.6 < y < 4.9 and (deg > 345 or deg < 4 or 176 < deg < 195):
            return 1  # stripe
        return 0

    parts.append(loft("fuselage", dense, 40, fus_mat, [paint, stripe, glass]))
    wing = [(-6.6, 1.2, 1.05, 0.12, 1.08), (-2.5, 1.38, 1.5, 0.14, 0.96), (0.0, 1.45, 1.75, 0.15, 0.92),
            (2.5, 1.38, 1.5, 0.14, 0.96), (6.6, 1.2, 1.05, 0.12, 1.08)]
    parts.append(airfoil_surface("wing", wing, paint))
    stab = [(-2.5, -4.5, 0.65, 0.1, 0.62), (0.0, -4.35, 1.05, 0.11, 0.6), (2.5, -4.5, 0.65, 0.1, 0.62)]
    parts.append(airfoil_surface("stab", stab, paint))
    fin = [(0.5, -4.0, 1.6, 0.11, 0.0), (2.45, -4.75, 0.95, 0.1, 0.0)]
    parts.append(airfoil_surface("fin", fin, paint, vertical=True))
    for side in (-1, 1):
        ns = [(-1.2, 0.08, 0.1, 0.0), (-0.6, 0.27, 0.3, 0.0), (0.4, 0.36, 0.38, 0.0), (1.9, 0.36, 0.38, 0.0),
              (2.35, 0.3, 0.32, 0.0), (2.5, 0.2, 0.2, 0.0), (2.62, 0.05, 0.05, 0.0)]
        nac = loft(f"nacelle{side}", ns, 24, lambda y, a: 1 if y > 2.3 else 0, [paint, stripe])
        nac.location = (side * 2.5, 0, 0.62)
        parts.append(nac)
        me = bpy.data.meshes.new(f"prop{side}")
        seg = 48
        me.from_pydata([(math.cos(2 * math.pi * i / seg), 0, math.sin(2 * math.pi * i / seg)) for i in range(seg)], [], [tuple(range(seg))])
        me.materials.append(prop)
        disc = bpy.data.objects.new(f"prop{side}", me)
        disc.location = (side * 2.5, 2.48, 0.62)
        disc.visible_shadow = False
        parts.append(disc)
    me = bpy.data.meshes.new("port")
    seg = 24
    me.from_pydata([(0.16 * math.cos(2 * math.pi * i / seg), 0.16 * math.sin(2 * math.pi * i / seg), 0) for i in range(seg)], [], [tuple(range(seg))])
    me.materials.append(dark)
    port = bpy.data.objects.new("port", me)
    port.location = (0, 0.3, -0.875)
    parts.append(port)
    for o in parts:
        link(o)
        o.parent = root
    return root


PORT = Vector((0, 0.3, -0.9))


def key_cam(cam, f, frm, to):
    cam.location = frm
    cam.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)


def mist_layer(name, z, extent, opacity, scale):
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=1.5, Roughness=0.5)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.42
    mr.inputs["From Max"].default_value = 0.85
    mr.inputs["To Max"].default_value = opacity
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    df = node(nt, "ShaderNodeBsdfTranslucent", Color=(0.85, 0.9, 1.0, 1))
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(df.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    me = bpy.data.meshes.new(name)
    sx, sy, cx, cy = extent
    me.from_pydata([(cx - sx, cy - sy, z), (cx + sx, cy - sy, z), (cx + sx, cy + sy, z), (cx - sx, cy + sy, z)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    o.visible_shadow = False
    return o


def world_and_light(sun_az, sun_el, haze, energy=7.5, color=(1.0, 0.82, 0.6), sky_cols=((1.0, 0.9, 0.78), (0.42, 0.58, 0.85)), haze_col=(0.88, 0.9, 0.95), cloud_sky=None):
    w = bpy.data.worlds.new("world")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(sun_az - 90))
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / "kloofendal_misty_morning_puresky_4k.hdr"))
    bg = node(nt, "ShaderNodeBackground", Strength=0.5)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    # What the camera sees of the sky: a smooth morning gradient (the HDRI lights the scene).
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    sky = nt.nodes.new("ShaderNodeValToRGB")
    els = sky.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*sky_cols[0], 1)
    els[1].position, els[1].color = 0.45, (*sky_cols[1], 1)
    nt.links.new(math_node(nt, "POWER", math_node(nt, "MAXIMUM", sep.outputs["Z"], 0.0), 0.6), sky.inputs["Fac"])
    skyb = node(nt, "ShaderNodeBackground", Strength=1.6)
    nt.links.new(sky.outputs["Color"], skyb.inputs["Color"])
    if cloud_sky:  # a photographed golden-hour sky with soft clouds, seen by the camera and lighting the scene
        env2 = nt.nodes.new("ShaderNodeTexEnvironment")
        env2.image = bpy.data.images.load(str(ASSETS / cloud_sky))
        nt.links.new(mp.outputs[0], env2.inputs["Vector"])
        nt.links.new(env2.outputs["Color"], skyb.inputs["Color"])
        nt.links.new(env2.outputs["Color"], bg.inputs["Color"])
        skyb.inputs["Strength"].default_value = 1.0
        bg.inputs["Strength"].default_value = 0.6
    lp = nt.nodes.new("ShaderNodeLightPath")
    mixw = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mixw.inputs[0])
    nt.links.new(bg.outputs[0], mixw.inputs[1])
    nt.links.new(skyb.outputs[0], mixw.inputs[2])
    nt.links.new(mixw.outputs[0], out.inputs["Surface"])
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = energy
    sun.angle = math.radians(1.2)
    sun.color = color
    so = link(bpy.data.objects.new("sun", sun))
    d = Vector((math.cos(math.radians(sun_el)) * math.cos(math.radians(sun_az)),
                math.cos(math.radians(sun_el)) * math.sin(math.radians(sun_az)),
                math.sin(math.radians(sun_el))))
    so.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    # Aerial haze: one homogeneous volume around everything (cheap in Cycles), forward-scattering.
    m, mnt, mout = new_mat("haze")
    vol = node(mnt, "ShaderNodeVolumePrincipled", Density=haze, Anisotropy=0.55)
    vol.inputs["Color"].default_value = (*haze_col, 1)
    mnt.links.new(vol.outputs[0], mout.inputs["Volume"])
    me = bpy.data.meshes.new("haze")
    x0, x1, y0, y1, z0, z1 = -200000, 200000, -200000, 200000, -100, (450 if cloud_sky else 1400)  # low haze lets the clouds show
    me.from_pydata([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [],
                   [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    me.materials.append(m)
    hz = link(bpy.data.objects.new("haze", me))
    hz.visible_shadow = False


cam_data = bpy.data.cameras.new("cam")
cam = link(bpy.data.objects.new("cam", cam_data))
scene.camera = cam
cam_data.clip_start = 0.5
cam_data.clip_end = 1000000
cam_data.lens = 24

beam_m = beam_material()
pt_m = point_material()

# ================================================================= flight
if CLIP == "flight":
    V, Y0, ZP = 52.0, -120.0, 100.0  # low enough that the swath reads as right under the plane
    F_ON = 130  # 4.3 s

    def plane_pos(fr):
        t = (fr - 1) / FPS
        return Vector((2.0 * math.sin(t * 0.25), Y0 + V * t, ZP + 1.5 * math.sin(t * 0.6)))

    X0, X1, YA, YB = -1800, 1800, -650, 4200
    trees = place_forest(X0, X1, YA, YB, 9.5)
    log(len(trees), "trees")
    grid = build_grid(trees)
    instancer("forest", trees, protos_coll)
    gm = ground_material()
    g = grid_mesh("ground_in", X0 - 20, X1 + 20, YA - 20, YB + 20, 10.0)
    g.data.materials.append(gm)
    fcm = far_canopy_material()
    fc = grid_mesh("far_canopy", -6000, 6000, -4000, 9000, 30.0, z_off=17.0, hole=(X0 + 40, X1 - 40, YA + 40, YB - 40))
    fc.data.materials.append(fcm)
    fc2 = grid_mesh("far_canopy2", -150000, 150000, -150000, 150000, 1000.0, z_off=14.0, hole=(-5500, 5500, -3500, 8500))
    fc2.location.z = 3.0
    fc2.data.materials.append(fcm)
    under = grid_mesh("under_canopy", X0, X1, YA, YB, 10.0, z_off=9.0)  # dark foliage seen through crown gaps
    under.data.materials.append(fcm)
    tops = sorted(t.top for t in trees)
    zm = tops[len(tops) // 12]
    for i, (dz, op, sc) in enumerate([(1.5, 0.32, 0.0025)]):
        mist_layer(f"mist{i}", zm + dz, (7000, 9000, 0, 2500), op, sc)
    world_and_light(sun_az=50, sun_el=10, haze=0.00011, energy=7.0, color=(1.0, 0.66, 0.42),
                    sky_cols=((1.0, 0.74, 0.52), (0.42, 0.52, 0.75)), haze_col=(1.0, 0.86, 0.72))  # low warm morning sun

    pl = build_plane()
    for f in range(1, LEN + 1):
        pl.location = plane_pos(f)
        pl.rotation_euler = (0, math.radians(1.5 * math.sin(f / 50)), 0)
        pl.keyframe_insert("location", frame=f)
        pl.keyframe_insert("rotation_euler", frame=f)

    # Scanner: fast across-track zigzag, +-34 degrees, pointing down; a fan of beams; points fill the swath.
    TH, FS = math.radians(34), 5.0

    def tri(t):
        return 4 * abs((t * FS) % 1 - 0.5) - 1

    K = 5
    bms = beams(K, beam_m, 0.07)
    pts, hs, births = [], [], []
    RAYS = 300
    for f in range(1, LEN + 1):
        if f < F_ON:
            for b in bms:
                key_beam(b, f, Vector(), Vector((0, 0, 1)), 0.0)
            continue
        for k in range(RAYS):
            tau = f - 1 + k / RAYS
            t = (tau - 1) / FPS
            P = plane_pos(tau) + PORT
            fill = k % 3 != 0  # two of three returns from interleaved passes, filling the swath
            th = TH * (rng.uniform(-1, 1) if fill else tri(t))
            if fill:
                P = P + Vector((0, rng.uniform(-V / (2 * FS) * 1.5, 0), 0))
            d = Vector((math.sin(th), 0.0, -math.cos(th)))
            hit, _ = cast(P, d, trees, grid)
            pts.append(tuple(hit))
            hs.append(hit.z - ground_z(hit.x, hit.y))
            births.append(tau if not fill else tau + rng.uniform(0, 4))
        P = plane_pos(f) + PORT
        for i, b in enumerate(bms):
            th = TH * tri((f - 1 - i / (8 * K)) / FPS)
            hit, _ = cast(P, Vector((math.sin(th), 0.0, -math.cos(th))), trees, grid)
            key_beam(b, f, P, hit, (1 - i / K) ** 1.5)
        if f % 30 == 0:
            log("scan frame", f, len(pts))
    for b in bms:
        set_interp(b, "CONSTANT")
    log("tree hits", sum(1 for h in hs if h > 2), "of", len(hs), "tops", tops[0], tops[len(tops)//2], tops[-1], "zm", zm)
    point_cloud("returns", pts, hs, births, pt_m, [(F_ON, 0.12), (200, 0.14), (320, 0.32), (LEN, 0.4)])

    # Camera: low behind the plane, rising to a chase; from 6.7 s up and back to the wide view of the swath.
    F_WIDE0, F_WIDE1 = 201, 395
    # low and to the side, looking along the track toward the sun: the beam reads vertical and lands under the plane,
    # and the strip runs back out of frame to where the scan began
    wide_from, wide_to = Vector((-330, -170, 35)), Vector((10, 5, -55))  # relative to the plane
    for f in range(1, LEN + 1):
        P = plane_pos(f)
        t = (f - 1) / FPS
        rise = smooth(t / 4.2)
        back = lerp(90, 58, rise) + 3.0 * max(0, t - 4.0)
        frm = P + Vector((lerp(30, 20, rise), -back + V * 0.35 * t * (1 - rise), lerp(-12, 22, rise)))
        to = P + Vector((0, lerp(60, 30, rise), lerp(-75, -38, rise)))
        w = smooth((f - F_WIDE0) / (F_WIDE1 - F_WIDE0))
        Pf = Vector((0.0, P.y, ZP))  # follow the plane along the track (not its small wobbles)
        key_cam(cam, f, frm.lerp(Pf + wide_from, w), to.lerp(Pf + wide_to, w))

# ================================================================= through
elif CLIP == "through":
    GAP = (6.0, 34.0, 7.5)  # a clearing in the canopy near the frame centre
    trees = place_forest(-420, 420, -260, 520, 12.0, clear=[GAP])
    log(len(trees), "trees")
    grid = build_grid(trees)
    instancer("forest", trees, protos_coll, sweep=True)
    # Understory shrubs (not ray-cast: low and mostly hidden).
    shrub_coll = bpy.data.collections.new("shrub_protos")
    for i, nm in enumerate(["shrub_02_a_LOD1", "shrub_02_b_LOD1", "shrub_02_c_LOD1"]):
        o = append_object("shrub_02", nm)
        o.name = f"s{i}"
        o.location = (0, 0, 0)
        shrub_coll.objects.link(o)
        for m in o.data.materials:
            add_dissolve(m)
    shrubs = []
    for _ in range(2600):
        s = Tree()
        x, y = rng.uniform(-130, 150), rng.uniform(-60, 200)
        s.pos = Vector((x, y, ground_z(x, y) - 0.1))
        s.tid = rng.randrange(3)
        s.rot = rng.uniform(0, 6.3)
        k = rng.uniform(1.3, 2.6)
        s.scl = (k, k, k * rng.uniform(0.8, 1.3))
        shrubs.append(s)
    instancer("understory", shrubs, shrub_coll, sweep=True)
    gm = ground_material()
    fine = grid_mesh("ground_fine", -150, 170, -80, 230, 0.5)
    fine.data.materials.append(gm)
    coarse = grid_mesh("ground_coarse", -2000, 2000, -1500, 3000, 8.0, hole=(-148, 168, -78, 228))
    coarse.data.materials.append(gm)
    fc = grid_mesh("far_canopy", -6000, 6000, -4000, 9000, 30.0, z_off=22.0, hole=(-405, 405, -245, 505))
    fc.data.materials.append(far_canopy_material())
    world_and_light(sun_az=150, sun_el=12, haze=0.00045, energy=7.0, color=(1.0, 0.66, 0.42),
                    sky_cols=((1.0, 0.74, 0.52), (0.42, 0.52, 0.75)), haze_col=(1.0, 0.86, 0.72))
    hz = next(n for n in bpy.data.materials["haze"].node_tree.nodes if n.type == "PRINCIPLED_VOLUME")
    for f, val in ((150, 0.00045), (205, 0.00002)):  # the air clears as the canopy fades
        hz.inputs["Density"].default_value = val
        hz.inputs["Density"].keyframe_insert("default_value", frame=f)
    # As the leaves go the daylight goes too: the scene becomes the dataset, glowing points in the dark.
    wnt_ = scene.world.node_tree
    sund = bpy.data.objects["sun"].data
    bgs = [n for n in wnt_.nodes if n.type == "BACKGROUND"]
    for f, k in ((150, 1.0), (215, 0.0)):
        for n in bgs:
            base = n.get("base", n.inputs["Strength"].default_value)
            n["base"] = base
            n.inputs["Strength"].default_value = base * max(k, 0.004)
            n.inputs["Strength"].keyframe_insert("default_value", frame=f)
        sund.energy = 7.0 * k
        sund.keyframe_insert("energy", frame=f)

    # Camera: just above the canopy looking out, pushing toward the clearing; then tilting down and
    # rising over the bare earth.
    gz = ground_z(GAP[0], GAP[1])
    poses = [(1, Vector((2, -38, gz + 34)), Vector((8, 40, gz + 6))),
             (84, Vector((4, -22, gz + 30)), Vector((7, 34, gz))),
             (125, Vector((4, -20, gz + 33)), Vector((8, 34, gz - 2))),
             (190, Vector((6, -6, gz + 44)), Vector((12, 60, gz))),  # slow drift over the canopy
             (LEN, Vector((-90, -190, gz + 240)), Vector((20, 80, gz)))]  # rise to a high oblique over the cloud
    for f in range(1, LEN + 1):
        for (fa, pa, ta), (fb, pb, tb) in zip(poses, poses[1:]):
            if fa <= f <= fb:
                key_cam(cam, f, pa.lerp(pb, smooth((f - fa) / (fb - fa))), ta.lerp(tb, smooth((f - fa) / (fb - fa))))
                break

    # Scanner high above and to the left, sweeping across the view; returns accumulate.
    S0 = Vector((-260, 120, gz + 420))
    F_BEAM_END = 200
    K = 5
    bms = beams(K, beam_m, 0.035)
    pts, hs, births = [], [], []
    for f in range(1, LEN + 1):
        S = S0 + Vector((1.6 * f, 0, 0))
        frame_hits = []
        if f <= F_BEAM_END:
            for k in range(140):
                tau = f - 1 + k / 140
                ph = (tau / 9.0) % 2
                sx = ph if ph < 1 else 2 - ph  # zigzag 0..1 across the view
                tx = lerp(-45, 70, sx) + rng.uniform(-6, 6)
                ty = rng.uniform(-10, 95)
                if 51 <= f <= 90 and rng.random() < 0.35:  # 1.7-3 s: rays aimed through the clearing
                    a, r = rng.uniform(0, 6.3), GAP[2] * math.sqrt(rng.random())
                    tx, ty = GAP[0] + r * math.cos(a), GAP[1] + r * math.sin(a)
                tgt = Vector((tx, ty, ground_z(tx, ty)))
                hit, on_tree = cast(S, tgt - S, trees, grid)
                pts.append(tuple(hit))
                hs.append(hit.z - ground_z(hit.x, hit.y))
                births.append(tau)
                frame_hits.append((hit, on_tree))
        for i, b in enumerate(bms):
            if frame_hits:
                pick = frame_hits[(i * 37 + f * 11) % len(frame_hits)]
                if 51 <= f <= 90 and i < 2:  # show the rays that reached the floor
                    grounds = [h for h in frame_hits if not h[1]]
                    if grounds:
                        pick = grounds[(i + f) % len(grounds)]
                fade = 1 - smooth((f - (F_BEAM_END - 12)) / 12)
                key_beam(b, f, S, pick[0], (1 - i / (K + 1)) * fade)
            else:
                key_beam(b, f, S, S + Vector((0, 0, -1)), 0.0)
    for b in bms:
        set_interp(b, "CONSTANT")
    log("returns", len(pts), "ground", sum(1 for h in hs if h < 1.2))
    point_cloud("returns", pts, hs, births, pt_m, [(1, 0.06), (190, 0.08), (LEN, 0.2)])

    # The dataset builds up: points of every tree's surfaces and of the ground, born across the scan
    # (nearest first), so by ~6.5 s the cloud carries the picture.
    cp, ch, cb = [], [], []
    for t in trees:
        near = -110 < t.pos.x < 170 and -70 < t.pos.y < 210
        tc = PROTO_TRIS[t.tid]
        loc = tc[nrng.integers(0, len(tc), 900 if near else 260)]
        M = np.array(t.M, np.float32)
        wpos = loc @ M[:3, :3].T + M[:3, 3]
        cp.append(wpos)
        ch.append(wpos[:, 2] - t.pos.z)
        d = math.hypot(t.pos.x - 8, t.pos.y - 30)
        cb.append(100 + 85 * min(d / 520, 1) * 0.7 + nrng.uniform(0, 85 * 0.3, len(wpos)))
    gx, gy = np.meshgrid(np.arange(-420, 420, 1.6), np.arange(-260, 520, 1.6))
    gx = gx.ravel() + nrng.uniform(-0.8, 0.8, gx.size)
    gy = gy.ravel() + nrng.uniform(-0.8, 0.8, gy.size)
    gzs = np.array([ground_z(x, y) for x, y in zip(gx, gy)], np.float32)
    cp.append(np.stack([gx, gy, gzs + 0.1], 1).astype(np.float32))
    ch.append(np.zeros(gx.size, np.float32))
    cb.append(110 + 80 * np.minimum(np.hypot(gx - 8, gy - 30) / 520, 1) * 0.7 + nrng.uniform(0, 24, gx.size))
    cp, ch, cb = np.concatenate(cp), np.concatenate(ch), np.concatenate(cb)
    log("tree cloud", len(cp))
    point_cloud("tree_cloud", cp, ch, cb, point_material(), [(1, 0.05), (190, 0.06), (LEN, 0.2)])

# ================================================================= the city (hook, reveal, city, named, thumb)
else:
    # The layout plan: fig4-core-clean.jpg, the paper's hillshade of the Valeriana core (CC BY 4.0).
    # 1 px = 0.48 m. World origin on the large pyramid (px 648, 378); +x east, +y north.
    # Heights, building forms and the road are illustrative; only the footprints come from the plan.
    FIG4 = Path(__file__).resolve().parents[2] / "public" / "img" / "maya-city-valeriana" / "fig4-core-clean.jpg"
    SPX = 0.48
    PU, PV = 648, 378
    fimg = bpy.data.images.load(str(FIG4))
    IW, IH = fimg.size
    rgb = np.array(fimg.pixels[:], np.float32).reshape(IH, IW, 4)[::-1, :, :3]  # row 0 = top of the picture

    def px2w(u, v):
        return (u - PU) * SPX, (PV - v) * SPX

    def blur(a, r):
        """Three box passes (about a Gaussian of sigma r)."""
        for _ in range(3):
            for ax in (0, 1):
                pad = [(r + 1, r) if i == ax else (0, 0) for i in range(2)]
                c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax)
                n = c.shape[ax]
                a = (np.take(c, np.arange(2 * r + 1, n), axis=ax) - np.take(c, np.arange(0, n - 2 * r - 1), axis=ax)) / (2 * r + 1)
        return a

    def norm(a, lo=5, hi=95):
        p0, p1 = np.percentile(a, [lo, hi])
        return np.clip((a - p0) / (p1 - p0), 0, 1)

    L = rgb.mean(-1)
    sat = rgb.max(-1) - rgb.min(-1)
    teal = np.clip(rgb[..., 2] - rgb[..., 0], 0, None)
    vv, uu = np.mgrid[0:IH, 0:IW]

    # Terrain: hills read darker in the shaded relief, valleys teal. Gentle and approximate.
    T = 15.0 * norm(blur(1.0 - L, 40)) - 4.0 * norm(blur(teal, 10), 50, 99.5)
    T_scan = T.copy()  # the figure's own relief, before the hand-cut stream bed
    for (u0, v0), (u1, v1) in zip([(430, 300), (418, 460), (396, 560)], [(418, 460), (396, 560), (378, 720)]):
        # the seasonal stream the dam crosses
        t = np.clip(((uu - u0) * (u1 - u0) + (vv - v0) * (v1 - v0)) / ((u1 - u0) ** 2 + (v1 - v0) ** 2), 0, 1)
        d2 = ((uu - (u0 + t * (u1 - u0))) ** 2 + (vv - (v0 + t * (v1 - v0))) ** 2) * SPX * SPX
        T -= 7.0 * np.exp(-d2 / (2 * 20.0 ** 2))

    # Structures: the saturated red-orange raised shapes, as connected components.
    mask = sat > 0.40
    lab = np.zeros(mask.shape, np.int32)
    comps = []
    for y0, x0 in zip(*[a.tolist() for a in np.nonzero(mask)]):
        if lab[y0, x0]:
            continue
        k = len(comps) + 1
        stack, pix = [(y0, x0)], []
        lab[y0, x0] = k
        while stack:
            y, x = stack.pop()
            pix.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < IH and 0 <= xx < IW and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = k
                    stack.append((yy, xx))
        comps.append(np.array(pix))
    # Modelled by hand below, each on a mound or footprint visible in the plan: the central temple's mound at the
    # head of the plaza, the ballcourt, the E-group's west mound and east platform, the dam.
    MONUMENTS = [(890, 340), (917, 568), (1275, 310), (1410, 320), (396, 560)]
    # The two square compounds: range buildings round a flat, empty court (centre px, width and depth in m, angle in
    # degrees), fitted to the plan's red outlines. Their courts hold no mound.
    QUADS = [(662, 383, 85.4, 91.4, -25.5), (394, 290, 65.0, 70.0, -20.0)]

    def near_monument(u, v, r_px=55):
        return any((u - mu) ** 2 + (v - mv) ** 2 < r_px * r_px for mu, mv in MONUMENTS)

    def in_quad(u, v, pad_m=6.0):
        for qu, qv, qw, qh, qa in QUADS:
            dx, dy = (u - qu) * SPX, (qv - v) * SPX
            ca, sa = math.cos(math.radians(qa)), math.sin(math.radians(qa))
            if abs(dx * ca + dy * sa) < qw / 2 + pad_m and abs(-dx * sa + dy * ca) < qh / 2 + pad_m:
                return True
        return False

    Hs = np.zeros(mask.shape, np.float32)  # platform heights
    FEATS = []  # (kind, u, v, angle, length m, width m, platform height)
    for k, pix in enumerate(comps, 1):
        n = len(pix)
        if n < 25:
            continue
        y0, x0 = pix.min(0)
        y1, x1 = pix.max(0) + 1
        sub = lab[y0:y1, x0:x1] == k
        # fill closed outlines, unless the inside is a courtyard (much larger than the outline)
        outside = np.zeros_like(sub)
        h_, w_ = sub.shape
        st = [p for p in ([(y, 0) for y in range(h_)] + [(y, w_ - 1) for y in range(h_)] + [(0, x) for x in range(w_)] + [(h_ - 1, x) for x in range(w_)]) if not sub[p]]
        for p in st:
            outside[p] = True
        while st:
            y, x = st.pop()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h_ and 0 <= xx < w_ and not sub[yy, xx] and not outside[yy, xx]:
                    outside[yy, xx] = True
                    st.append((yy, xx))
        filled = ~outside
        if filled.sum() > 2.6 * n:
            filled = sub
        area = filled.sum() * SPX * SPX
        h = float(np.clip(0.8 + math.sqrt(area) / 9.0, 0.8, 3.6))
        blk = Hs[y0:y1, x0:x1]
        blk[filled] = np.maximum(blk[filled], h)
        cy, cx = pix.mean(0)
        if near_monument(cx, cy, 60) or in_quad(cx, cy):  # the monuments and the two compounds are modelled by hand
            continue
        ev, evec = np.linalg.eigh(np.cov((pix - pix.mean(0)).T))
        ang = math.atan2(-evec[0, 1], evec[1, 1])  # long axis as a world angle (image v grows south)
        rel = (pix - pix.mean(0)) * SPX
        a_long = rel @ np.array([evec[0, 1], evec[1, 1]])
        a_short = rel @ np.array([evec[0, 0], evec[1, 0]])
        ln = float(np.percentile(a_long, 98) - np.percentile(a_long, 2)) + 1.0
        wd = float(np.percentile(a_short, 98) - np.percentile(a_short, 2)) + 1.0
        if ln < 4.0 or wd < 2.5:
            continue
        ring = filled is sub and wd > 12
        FEATS.append(("ring" if ring else "solid", cx, cy, ang, ln, wd, h, min(max(n * SPX * SPX / (2 * (ln + wd)), 3.0), 9.0)))
    log("fig4 components", len(comps), "features", len(FEATS))

    # Plazas, traced by hand from the pale flats of the plan: the courts of the two compounds and the broad
    # causeway joining them, the broad raised terrace running east, the central plaza and its south arm, the E-group court
    # and the ballcourt alley.
    # Each is levelled to its own mean height and plastered.
    plaza = np.zeros(mask.shape, np.float32)
    flat = np.zeros(mask.shape, np.float32)
    for (u0, v0, u1, v1) in [(455, 305, 570, 335), (700, 262, 1240, 345), (830, 250, 1000, 340), (885, 340, 945, 470),
                             (1285, 280, 1360, 380), (903, 535, 931, 600)]:
        plaza[v0:v1, u0:u1] = 1.0
        flat[v0:v1, u0:u1] = float(np.mean(T[v0:v1, u0:u1])) + (1.2 if (u0, v0) == (700, 262) else 0.4)  # the east terrace stands raised
    for qu, qv, qw, qh, qa in QUADS:  # each compound stands on one level platform: level its whole footprint
        dx_, dy_ = (uu - qu) * SPX, (qv - vv) * SPX
        ca_, sa_ = math.cos(math.radians(qa)), math.sin(math.radians(qa))
        inq = (np.abs(dx_ * ca_ + dy_ * sa_) < qw / 2 + 3) & (np.abs(-dx_ * sa_ + dy_ * ca_) < qh / 2 + 3)
        plaza[inq] = 1.0
        flat[inq] = float(np.mean(T[inq])) + 0.4
    level = float(np.mean(T[285:430, 760:1250]))
    plaza = blur(plaza, 1)
    flat = blur(flat, 1)
    Tf = T * (1 - plaza) + flat * np.where(plaza > 0.01, 1.0, 0.0) * plaza / np.maximum(blur((flat > 0).astype(np.float32), 1), 1e-3)

    def bump(field, u, v, h, su, sv, power=2.0):
        field += h * np.exp(-(np.abs((uu - u) * SPX / su) ** power + np.abs((vv - v) * SPX / sv) ** power))

    def down(a):  # to a 0.96 m grid
        return a[: IH // 2 * 2, : IW // 2 * 2].reshape(IH // 2, 2, IW // 2, 2).mean((1, 3))

    H_day = down(Tf)
    ruinf = Tf + 0.75 * blur(Hs, 4)  # the scan as it is: only relief taken from the plan itself, no added mounds
    H_ruin = down(ruinf)
    H_scan = down(T_scan + 0.75 * blur(Hs, 4))  # the reveal's "real scan": brightness relief only, nothing traced by hand
    PLASTER = np.clip(down(plaza), 0, 1)
    WORN = np.clip(down(blur((Hs > 0).astype(np.float32) + plaza, 6)) * 1.3 - PLASTER - 0.15, 0, 1)  # trampled earth, paths
    GH, GW = H_day.shape
    GS = SPX * 2
    GX0, GY1 = px2w(0, 0)  # world position of the plan's top-left corner
    if V8:  # bare trodden earth on the reservoir's banks, where people come down to fill jars
        _dx, _dy = px2w(396, 560)
        _wl = float(H_day[int((GY1 - _dy) / GS), int((_dx - GX0) / GS)]) + 3.3  # the water level the dam below sets (crest - 1.2)
        _jj, _ii = np.mgrid[0:GH, 0:GW]
        _wx, _wy = GX0 + (_ii + 0.5) * GS, GY1 - (_jj + 0.5) * GS
        _bank = (np.abs(_wx - _dx) < 70) & (_wy > _dy + 2) & (_wy < _dy + 160) & (H_day > _wl - 0.3) & (H_day < _wl + 0.9)
        WORN = np.where(_bank, 1.0, WORN)
        # a trodden path down the east bank to the water, where the jar-fillers stand: follow the slope down from the top
        _j, _i = int((GY1 - (-50.0)) / GS), int((-84.0 - GX0) / GS)
        for _ in range(80):
            WORN[max(_j - 1, 0):_j + 2, max(_i - 1, 0):_i + 2] = 1.0
            if H_day[_j, _i] < _wl + 0.2:
                break
            nb = [(H_day[_j + dj, _i + di], _j + dj, _i + di) for dj in (-1, 0, 1) for di in (-1, 0, 1) if (dj or di)]
            _j, _i = min(nb)[1:]

    STATE = args.state if CLIP == "named" else {"hook": "ruin", "reveal": "ruin", "city": "day", "thumb": "day"}[CLIP]
    H_now = H_day if STATE == "day" else H_ruin

    def grid_sample(Hg, x, y):
        gx = (x - GX0) / GS - 0.5
        gy = (GY1 - y) / GS - 0.5
        cx, cy = min(max(gx, 0.0), GW - 1.001), min(max(gy, 0.0), GH - 1.001)
        i, j = int(cx), int(cy)
        fx, fy = cx - i, cy - j
        h = (Hg[j, i] * (1 - fx) * (1 - fy) + Hg[j, i + 1] * fx * (1 - fy) + Hg[j + 1, i] * (1 - fx) * fy + Hg[j + 1, i + 1] * fx * fy)
        # beyond the plan: blend into gentle noise relief
        ox = max(0.0, -gx, gx - (GW - 1)) * GS
        oy = max(0.0, -gy, gy - (GH - 1)) * GS
        w = smooth(math.hypot(ox, oy) / 150.0)
        if w <= 0:
            return float(h)
        far = level + 10.0 * noise.fractal(Vector((x * 0.0013, y * 0.0013, 0.37)), 0.7, 2.0, 4, noise_basis="PERLIN_NEW")
        return float(h * (1 - w) + far * w)

    def city_ground(x, y):
        return grid_sample(H_now, x, y)

    ground_z = city_ground  # trees, the outer ground and everything placed follow the plan's relief

    def plan_mesh(name, Hg, Hg2=None):
        """One vertex per plan cell, with the plan's UVs, a plaster mask and (optionally) a second shape."""
        X, Y = np.meshgrid(GX0 + (np.arange(GW) + 0.5) * GS, GY1 - (np.arange(GH) + 0.5) * GS)
        co = np.stack([X, Y, Hg], -1).reshape(-1, 3).astype(np.float32)
        idx = np.arange(GH * GW).reshape(GH, GW)
        q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(co))
        me.vertices.foreach_set("co", co.ravel())
        me.loops.add(q.size)
        me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
        me.polygons.add(len(q))
        me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
        me.update(calc_edges=True)
        UV = np.stack(np.meshgrid((np.arange(GW) + 0.5) / GW, 1 - (np.arange(GH) + 0.5) / GH), -1).reshape(-1, 2)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", UV[q.ravel()].ravel().astype(np.float32))
        me.attributes.new("plaster", "FLOAT", "POINT").data.foreach_set("value", PLASTER.ravel().astype(np.float32))
        me.attributes.new("worn", "FLOAT", "POINT").data.foreach_set("value", WORN.ravel().astype(np.float32))
        me.shade_smooth()
        o = link(bpy.data.objects.new(name, me))
        if Hg2 is not None:
            o.shape_key_add(name="ruin")
            co2 = co.copy()
            co2[:, 2] = Hg2.ravel()
            o.shape_key_add(name="day").data.foreach_set("co", co2.ravel())
        return o

    # ---- materials of the living city
    def pbr(name, col, rough=0.8, noise_amt=0.0, bump_amt=0.0, scale=0.6):
        m, nt, out = new_mat(name)
        bs = node(nt, "ShaderNodeBsdfPrincipled", Roughness=rough)
        bs.inputs["Base Color"].default_value = (*col, 1)
        if noise_amt:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nz = node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=6.0)
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = (*[c * (1 - noise_amt) for c in col], 1)
            mix.inputs["B"].default_value = (*col, 1)
            nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
            if bump_amt:
                bp = node(nt, "ShaderNodeBump", Strength=bump_amt, Distance=0.05)
                nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs[0], bs.inputs["Normal"])
        nt.links.new(bs.outputs[0], out.inputs["Surface"])
        return m

    def scanmap(nt, vec, tid, mp, data=False):
        """One Poly Haven scan map, box-projected (the buildings have no UVs)."""
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(ASSETS / tid / f"{tid}_{mp}_2k.jpg"), check_existing=True)
        if data:
            t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"
        t.projection_blend = 0.3
        nt.links.new(vec, t.inputs["Vector"])
        if not V8:
            return t.outputs["Color"]
        # break the tiling: a second lookup, turned and rescaled, blended in by a slow noise
        t2 = nt.nodes.new("ShaderNodeTexImage")
        t2.image, t2.projection, t2.projection_blend = t.image, "BOX", 0.3
        rot = nt.nodes.new("ShaderNodeVectorRotate")
        rot.rotation_type = "Z_AXIS"
        rot.inputs["Angle"].default_value = 0.83
        sc_ = nt.nodes.new("ShaderNodeVectorMath")
        sc_.operation = "MULTIPLY_ADD"
        sc_.inputs[1].default_value = (0.73, 0.73, 0.73)
        sc_.inputs[2].default_value = (0.37, 0.61, 0.0)
        nt.links.new(vec, rot.inputs["Vector"])
        nt.links.new(rot.outputs[0], sc_.inputs[0])
        nt.links.new(sc_.outputs[0], t2.inputs["Vector"])
        bn = node(nt, "ShaderNodeTexNoise", Scale=0.45, Detail=2.0)
        nt.links.new(vec, bn.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.4, 0.6
        nt.links.new(bn.outputs["Fac"], mr.inputs["Value"])
        mx_ = nt.nodes.new("ShaderNodeMix")
        mx_.data_type = "RGBA"
        nt.links.new(mr.outputs[0], mx_.inputs["Factor"])
        nt.links.new(t.outputs["Color"], mx_.inputs["A"])
        nt.links.new(t2.outputs["Color"], mx_.inputs["B"])
        return mx_.outputs["Result"]

    def scan_mat(name, tid, size, tint=(1, 1, 1), bump=0.4, red=None, dirt=0.5, edge_wear=0.0):
        """Lime plaster, thatch or wood from a scan: tinted, with noise-driven dirt and weathering and a little
        crevice grime. red: (scan id, coverage) for worn, uneven red paint over the plaster."""
        m, nt, out = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vec = nt.nodes.new("ShaderNodeVectorMath")
        vec.operation = "SCALE"
        nt.links.new(tc.outputs["Object"], vec.inputs[0])
        vec.inputs["Scale"].default_value = 1.0 / size
        v = vec.outputs[0]
        bs = node(nt, "ShaderNodeBsdfPrincipled")
        col = nt.nodes.new("ShaderNodeMix")
        col.data_type = "RGBA"
        col.blend_type = "MULTIPLY"
        col.inputs["Factor"].default_value = 1.0
        nt.links.new(scanmap(nt, v, tid, "diff"), col.inputs["A"])
        col.inputs["B"].default_value = (*tint, 1)
        c = col.outputs["Result"]
        if red:
            rid, cover = red
            vr = nt.nodes.new("ShaderNodeVectorMath")
            vr.operation = "SCALE"
            nt.links.new(tc.outputs["Object"], vr.inputs[0])
            vr.inputs["Scale"].default_value = 1.0 / 1.6
            nzr = node(nt, "ShaderNodeTexNoise", Scale=0.22, Detail=14.0, Roughness=0.72)
            nt.links.new(tc.outputs["Object"], nzr.inputs["Vector"])
            rr = nt.nodes.new("ShaderNodeMapRange")
            thr = 0.5 + (0.5 - cover) * 0.4  # noise is ~N(0.5, 0.1): paint where it runs above thr
            rr.inputs["From Min"].default_value = thr
            rr.inputs["From Max"].default_value = thr + 0.03
            if edge_wear:  # paint rubbed off the exposed edges (convex corners read as 'inside' occlusion)
                aoi = nt.nodes.new("ShaderNodeAmbientOcclusion")
                aoi.inside = True
                aoi.samples = 4
                aoi.inputs["Distance"].default_value = 0.12
                nt.links.new(math_node(nt, "SUBTRACT", nzr.outputs["Fac"], math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, aoi.outputs["AO"]), edge_wear)), rr.inputs["Value"])
            else:
                nt.links.new(nzr.outputs["Fac"], rr.inputs["Value"])
            rm = nt.nodes.new("ShaderNodeMix")
            rm.data_type = "RGBA"
            nt.links.new(rr.outputs[0], rm.inputs["Factor"])
            nt.links.new(c, rm.inputs["A"])
            nt.links.new(scanmap(nt, vr.outputs[0], rid, "diff"), rm.inputs["B"])
            c = rm.outputs["Result"]
        if dirt:
            nz = node(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=8.0, Roughness=0.6)
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 4
            ao.inputs["Distance"].default_value = 1.2
            dm = math_node(nt, "MAXIMUM", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.42), 2.2 * dirt),
                           math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, ao.outputs["AO"]), 0.8))
            dmix = nt.nodes.new("ShaderNodeMix")
            dmix.data_type = "RGBA"
            dmix.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", dm, 0.0), 0.75), dmix.inputs["Factor"])
            nt.links.new(c, dmix.inputs["A"])
            dmix.inputs["B"].default_value = (0.42, 0.36, 0.28, 1)
            c = dmix.outputs["Result"]
        if V8 and tid == "white_stucco":  # rain streaks down the walls, damp and a little moss where walls meet the ground
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            sn = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Normal"], sn.inputs[0])
            wall = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "ABSOLUTE", sn.outputs["Z"]), clamp=True)
            mp_ = nt.nodes.new("ShaderNodeMapping")
            mp_.inputs["Scale"].default_value = (1.4, 1.4, 0.3)  # faint vertical streaks
            nt.links.new(geo.outputs["Position"], mp_.inputs["Vector"])
            sk_ = node(nt, "ShaderNodeTexNoise", Scale=1.6, Detail=3.0)
            nt.links.new(mp_.outputs[0], sk_.inputs["Vector"])
            sp_ = node(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=2.0)  # only in some patches, so they never line up like planks
            nt.links.new(tc.outputs["Object"], sp_.inputs["Vector"])
            patch_ = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sp_.outputs["Fac"], 0.5, clamp=True), 3.0)
            streak = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sk_.outputs["Fac"], 0.5, clamp=True), 1.6), wall), patch_)
            un = node(nt, "ShaderNodeTexNoise", Scale=0.18, Detail=5.0)  # uneven plaster: broad lighter and darker patches
            nt.links.new(tc.outputs["Object"], un.inputs["Vector"])
            umix = nt.nodes.new("ShaderNodeMix")
            umix.data_type = "RGBA"
            umix.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", un.outputs["Fac"], 0.35, clamp=True), 2.2), umix.inputs["Factor"])
            nt.links.new(c, umix.inputs["A"])
            umix.inputs["B"].default_value = (0.72, 0.66, 0.58, 1)
            c = umix.outputs["Result"]
            # chipped edges: the plaster gone from exposed corners, the stone beneath showing
            aoe = nt.nodes.new("ShaderNodeAmbientOcclusion")
            aoe.inside = True
            aoe.samples = 4
            aoe.inputs["Distance"].default_value = 0.15
            cn = node(nt, "ShaderNodeTexNoise", Scale=2.5, Detail=8.0)
            nt.links.new(tc.outputs["Object"], cn.inputs["Vector"])
            chip = math_node(nt, "GREATER_THAN", math_node(nt, "ADD", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, aoe.outputs["AO"]), 1.6), cn.outputs["Fac"]), 1.05)
            cmix = nt.nodes.new("ShaderNodeMix")
            cmix.data_type = "RGBA"
            nt.links.new(chip, cmix.inputs["Factor"])
            nt.links.new(c, cmix.inputs["A"])
            stv = nt.nodes.new("ShaderNodeVectorMath")
            stv.operation = "SCALE"
            nt.links.new(tc.outputs["Object"], stv.inputs[0])
            stv.inputs["Scale"].default_value = 1.0 / 1.5
            stone = nt.nodes.new("ShaderNodeMix")
            stone.data_type = "RGBA"
            stone.blend_type = "MULTIPLY"
            stone.inputs["Factor"].default_value = 1.0
            nt.links.new(scanmap(nt, stv.outputs[0], "rock_face_03", "diff"), stone.inputs["A"])
            stone.inputs["B"].default_value = (0.95, 0.88, 0.75, 1)
            nt.links.new(stone.outputs["Result"], cmix.inputs["B"])
            c = cmix.outputs["Result"]
            # darker lower courses: rising damp
            gz = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["Generated"], gz.inputs[0])
            low = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", gz.outputs["Z"], 6.0), clamp=True)
            lmix = nt.nodes.new("ShaderNodeMix")
            lmix.data_type = "RGBA"
            lmix.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MULTIPLY", low, 0.55), lmix.inputs["Factor"])
            nt.links.new(c, lmix.inputs["A"])
            lmix.inputs["B"].default_value = (0.55, 0.5, 0.4, 1)
            c = lmix.outputs["Result"]
            smix = nt.nodes.new("ShaderNodeMix")
            smix.data_type = "RGBA"
            smix.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MINIMUM", streak, 0.4), smix.inputs["Factor"])
            nt.links.new(c, smix.inputs["A"])
            smix.inputs["B"].default_value = (0.4, 0.36, 0.3, 1)
            ao2 = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao2.samples = 4
            ao2.inputs["Distance"].default_value = 2.5
            damp = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, ao2.outputs["AO"]), 1.1)
            mz = node(nt, "ShaderNodeTexNoise", Scale=1.2, Detail=6.0)
            nt.links.new(tc.outputs["Object"], mz.inputs["Vector"])
            dmix2 = nt.nodes.new("ShaderNodeMix")
            dmix2.data_type = "RGBA"
            dmix2.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", damp, mz.outputs["Fac"]), 0.7), dmix2.inputs["Factor"])
            nt.links.new(smix.outputs["Result"], dmix2.inputs["A"])
            dmix2.inputs["B"].default_value = (0.36, 0.38, 0.24, 1)  # greenish: damp, a little moss
            c = dmix2.outputs["Result"]
        nt.links.new(c, bs.inputs["Base Color"])
        nt.links.new(scanmap(nt, v, tid, "rough", True), bs.inputs["Roughness"])
        bp = node(nt, "ShaderNodeBump", Strength=bump, Distance=0.04)
        nt.links.new(scanmap(nt, v, tid, "disp", True), bp.inputs["Height"])
        nt.links.new(bp.outputs[0], bs.inputs["Normal"])
        nt.links.new(bs.outputs[0], out.inputs["Surface"])
        return m

    M_PLASTER = scan_mat("plaster", "white_stucco", 2.5, (0.76, 0.7, 0.6), 0.45, dirt=0.8)
    M_RED = scan_mat("red_paint", "white_stucco", 2.5, (0.76, 0.7, 0.6), 0.45, red=("red_plaster_weathered", 0.97), dirt=0.8, edge_wear=1.2)  # worn red trim
    M_WASH = scan_mat("red_wash", "white_stucco", 3.0, (0.8, 0.7, 0.6), 0.45, red=("red_plaster_weathered", 0.97), dirt=0.9, edge_wear=1.2)  # evenly red, worn at the edges
    M_THATCH = scan_mat("thatch", "thatch_roof_angled", 1.6, (1.6, 1.3, 0.85), 1.2, dirt=0.25)
    M_WOOD = scan_mat("wood", "bark_brown_01", 0.8, (0.7, 0.6, 0.5), 0.8, dirt=0.2)
    M_DARK = pbr("doorway", (0.02, 0.018, 0.015), 0.9)
    # red paint on thin overlays (dados, door frames): no edge-wear term, whose inside-AO reads an overlay as all edge
    M_DADO = scan_mat("red_dado", "white_stucco", 3.0, (0.8, 0.7, 0.6), 0.45, red=("red_plaster_weathered", 0.9), dirt=0.9)
    # court floors: warmer, darker plaster with worn patches, drainage stains and a few cracks, so it never blows out
    M_COURT = scan_mat("court_floor", "white_stucco", 3.0, (0.6, 0.52, 0.41), 0.45, dirt=1.6)
    cnt = M_COURT.node_tree
    cbs = next(n for n in cnt.nodes if n.type == "BSDF_PRINCIPLED")
    ctc = cnt.nodes.new("ShaderNodeTexCoord")
    vor = node(cnt, "ShaderNodeTexVoronoi", Scale=0.04)
    vor.feature = "DISTANCE_TO_EDGE"
    cnt.links.new(ctc.outputs["Object"], vor.inputs["Vector"])
    crk = cnt.nodes.new("ShaderNodeMapRange")  # thin dark lines where Voronoi cells meet
    crk.inputs["From Min"].default_value, crk.inputs["From Max"].default_value = 0.0, 0.005
    crk.inputs["To Min"].default_value, crk.inputs["To Max"].default_value = 0.72, 1.0
    cnt.links.new(vor.outputs["Distance"], crk.inputs["Value"])
    cmul = cnt.nodes.new("ShaderNodeMix")
    cmul.data_type = "RGBA"
    cmul.blend_type = "MULTIPLY"
    cmul.inputs["Factor"].default_value = 1.0
    cnt.links.new(cbs.inputs["Base Color"].links[0].from_socket, cmul.inputs["A"])
    cnt.links.new(crk.outputs["Result"], cmul.inputs["B"])
    cnt.links.new(cmul.outputs["Result"], cbs.inputs["Base Color"])
    M_STONE = pbr("ruin_stone", (0.55, 0.53, 0.47), 0.9, 0.5, 0.6, 2.0)
    M_EARTH = pbr("earthwork", (0.38, 0.33, 0.24), 0.95, 0.3, 0.3, 1.0)
    M_WATER, nt, out = new_mat("water")
    bs = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.04)
    bs.inputs["Base Color"].default_value = (0.015, 0.04, 0.035, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wn = node(nt, "ShaderNodeTexNoise", Scale=0.15, Detail=3.0)
    nt.links.new(tc.outputs["Object"], wn.inputs["Vector"])
    bp = node(nt, "ShaderNodeBump", Strength=0.08)
    nt.links.new(wn.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])

    def city_ground_material(reveal=False):
        """Dry grass and bare earth, plastered where the plan has platforms and plazas. reveal: black,
        then the plan image as the ground, then this."""
        m, nt, out = new_mat("ground_reveal" if reveal else "ground_day")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = node(nt, "ShaderNodeTexNoise", Scale=0.04, Detail=6.0)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nz2 = node(nt, "ShaderNodeTexNoise", Scale=0.8, Detail=4.0)
        nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        e = cr.color_ramp.elements
        e[0].position, e[0].color = 0.4, (0.075, 0.12, 0.03, 1)
        e[1].position, e[1].color = 0.75, (0.25, 0.19, 0.11, 1)
        nt.links.new(math_node(nt, "ADD", math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.8), math_node(nt, "MULTIPLY", nz2.outputs["Fac"], 0.3)), cr.inputs["Fac"])
        grass = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.95)
        fine = node(nt, "ShaderNodeTexNoise", Scale=4.0, Detail=8.0)  # tufts and ruts, for close views
        nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
        gv = nt.nodes.new("ShaderNodeVectorMath")
        gv.operation = "SCALE"
        nt.links.new(tc.outputs["Object"], gv.inputs[0])
        gv.inputs["Scale"].default_value = 1.0 / 2.2
        ev = nt.nodes.new("ShaderNodeVectorMath")
        ev.operation = "SCALE"
        nt.links.new(tc.outputs["Object"], ev.inputs[0])
        ev.inputs["Scale"].default_value = 1.0 / 2.6
        # grass scan, tinted by the large-scale variation; worn bare earth along paths and around platforms
        gt = nt.nodes.new("ShaderNodeMix")
        gt.data_type = "RGBA"
        gt.blend_type = "MULTIPLY"
        gt.inputs["Factor"].default_value = 1.0
        nt.links.new(scanmap(nt, gv.outputs[0], "grass_ground", "diff"), gt.inputs["A"])
        gtint = nt.nodes.new("ShaderNodeMix")
        gtint.data_type = "RGBA"
        nt.links.new(cr.outputs["Color"], gtint.inputs["B"])
        gtint.inputs["A"].default_value = (0.9, 0.85, 0.6, 1)
        gtint.inputs["Factor"].default_value = 0.0
        gt.inputs["B"].default_value = (0.82, 1.02, 0.6, 1)
        wa = nt.nodes.new("ShaderNodeAttribute")
        wa.attribute_name = "worn"
        wr = nt.nodes.new("ShaderNodeMapRange")
        wr.inputs["From Min"].default_value = 0.68
        wr.inputs["From Max"].default_value = 0.88
        nt.links.new(math_node(nt, "ADD", wa.outputs["Fac"], math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz2.outputs["Fac"], 0.5), 0.8)), wr.inputs["Value"])
        ge = nt.nodes.new("ShaderNodeMix")
        ge.data_type = "RGBA"
        nt.links.new(wr.outputs[0], ge.inputs["Factor"])
        nt.links.new(gt.outputs["Result"], ge.inputs["A"])
        etint = nt.nodes.new("ShaderNodeMix")
        etint.data_type = "RGBA"
        etint.blend_type = "MULTIPLY"
        etint.inputs["Factor"].default_value = 1.0
        nt.links.new(scanmap(nt, ev.outputs[0], "dry_ground_01", "diff"), etint.inputs["A"])
        etint.inputs["B"].default_value = (0.95, 0.78, 0.58, 1)
        nt.links.new(etint.outputs["Result"], ge.inputs["B"])
        if V8:  # tonal variation: broad drier, yellower patches through the grass
            dn = node(nt, "ShaderNodeTexNoise", Scale=0.035, Detail=3.0)
            nt.links.new(tc.outputs["Object"], dn.inputs["Vector"])
            dry = nt.nodes.new("ShaderNodeMix")
            dry.data_type = "RGBA"
            dry.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", dn.outputs["Fac"], 0.45, clamp=True), 3.0), dry.inputs["Factor"])
            nt.links.new(ge.outputs["Result"], dry.inputs["A"])
            dry.inputs["B"].default_value = (1.35, 1.15, 0.7, 1)
            nt.links.new(dry.outputs["Result"], grass.inputs["Base Color"])
        else:
            nt.links.new(ge.outputs["Result"], grass.inputs["Base Color"])
        gh = nt.nodes.new("ShaderNodeMix")
        nt.links.new(wr.outputs[0], gh.inputs["Factor"])
        nt.links.new(scanmap(nt, gv.outputs[0], "grass_ground", "disp", True), gh.inputs["A"])
        nt.links.new(scanmap(nt, ev.outputs[0], "dry_ground_01", "disp", True), gh.inputs["B"])
        gb = node(nt, "ShaderNodeBump", Strength=0.9, Distance=0.12)
        nt.links.new(math_node(nt, "ADD", gh.outputs["Result"], math_node(nt, "MULTIPLY", fine.outputs["Fac"], 0.3)), gb.inputs["Height"])
        nt.links.new(gb.outputs[0], grass.inputs["Normal"])
        # plaza plaster: a cracked lime-plaster scan, weathered, with grass creeping in at the edges
        pl = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.85)
        pv = nt.nodes.new("ShaderNodeVectorMath")
        pv.operation = "SCALE"
        nt.links.new(tc.outputs["Object"], pv.inputs[0])
        pv.inputs["Scale"].default_value = 1.0 / 3.0
        pcol = nt.nodes.new("ShaderNodeMix")
        pcol.data_type = "RGBA"
        pcol.blend_type = "MULTIPLY"
        nt.links.new(scanmap(nt, pv.outputs[0], "worn_cracked_plaster", "diff"), pcol.inputs["A"])
        pcol.inputs["B"].default_value = (1.35, 1.25, 1.08, 1)
        pcol.inputs["Factor"].default_value = 1.0
        pdm = nt.nodes.new("ShaderNodeMix")
        pdm.data_type = "RGBA"
        pdm.blend_type = "MULTIPLY"
        nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", nz2.outputs["Fac"], 0.45), 0.0), 1.6), pdm.inputs["Factor"])
        nt.links.new(pcol.outputs["Result"], pdm.inputs["A"])
        pdm.inputs["B"].default_value = (0.55, 0.48, 0.38, 1)
        if V8:  # damp patches and a few shallow puddles on the plaster
            wn = node(nt, "ShaderNodeTexNoise", Scale=0.09, Detail=3.0)
            nt.links.new(tc.outputs["Object"], wn.inputs["Vector"])
            damp_ = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", wn.outputs["Fac"], 0.55, clamp=True), 5.0)
            pud = math_node(nt, "GREATER_THAN", wn.outputs["Fac"], 0.7)
            wm = nt.nodes.new("ShaderNodeMix")
            wm.data_type = "RGBA"
            wm.blend_type = "MULTIPLY"
            nt.links.new(math_node(nt, "MINIMUM", math_node(nt, "ADD", math_node(nt, "MULTIPLY", damp_, 0.5), math_node(nt, "MULTIPLY", pud, 0.4)), 0.85), wm.inputs["Factor"])
            nt.links.new(pdm.outputs["Result"], wm.inputs["A"])
            wm.inputs["B"].default_value = (0.42, 0.38, 0.32, 1)
            nt.links.new(wm.outputs["Result"], pl.inputs["Base Color"])
            rmx = nt.nodes.new("ShaderNodeMix")
            nt.links.new(pud, rmx.inputs["Factor"])
            nt.links.new(scanmap(nt, pv.outputs[0], "worn_cracked_plaster", "rough", True), rmx.inputs["A"])
            rmx.inputs["B"].default_value = 0.04
            nt.links.new(rmx.outputs["Result"], pl.inputs["Roughness"])
        else:
            nt.links.new(pdm.outputs["Result"], pl.inputs["Base Color"])
            nt.links.new(scanmap(nt, pv.outputs[0], "worn_cracked_plaster", "rough", True), pl.inputs["Roughness"])
        pbp = node(nt, "ShaderNodeBump", Strength=0.6, Distance=0.03)
        nt.links.new(scanmap(nt, pv.outputs[0], "worn_cracked_plaster", "disp", True), pbp.inputs["Height"])
        nt.links.new(pbp.outputs[0], pl.inputs["Normal"])
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "plaster"
        edge = nt.nodes.new("ShaderNodeMapRange")  # ragged plaza edges: grass breaks through
        edge.inputs["From Min"].default_value = 0.35
        edge.inputs["From Max"].default_value = 0.75
        nt.links.new(math_node(nt, "ADD", at.outputs["Fac"], math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", fine.outputs["Fac"], 0.5), 0.9)), edge.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(edge.outputs[0], mx.inputs[0])
        nt.links.new(grass.outputs[0], mx.inputs[1])
        nt.links.new(pl.outputs[0], mx.inputs[2])
        if not reveal:
            nt.links.new(mx.outputs[0], out.inputs["Surface"])
            return m
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = fimg
        tex.extension = "EXTEND"
        uvn = nt.nodes.new("ShaderNodeUVMap")
        nt.links.new(uvn.outputs[0], tex.inputs["Vector"])
        scan = node(nt, "ShaderNodeBsdfDiffuse", Roughness=1.0)
        nt.links.new(tex.outputs["Color"], scan.inputs["Color"])
        sem = node(nt, "ShaderNodeEmission", Strength=0.08)  # a little glow; the sun shades the relief
        nt.links.new(tex.outputs["Color"], sem.inputs["Color"])
        sadd = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(scan.outputs[0], sadd.inputs[0])
        nt.links.new(sem.outputs[0], sadd.inputs[1])
        blk = node(nt, "ShaderNodeEmission", Strength=0.0)
        f1, f2 = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
        for v_, keys in ((f1, [(1, 0), (204, 0), (235, 1)]), (f2, [(1, 0), (332, 0), (376, 1)])):
            for f, val in keys:
                v_.outputs[0].default_value = val
                v_.outputs[0].keyframe_insert("default_value", frame=f)
        set_interp(nt, "LINEAR")
        m1, m2 = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(f1.outputs[0], m1.inputs[0])
        nt.links.new(blk.outputs[0], m1.inputs[1])
        nt.links.new(sadd.outputs[0], m1.inputs[2])
        nt.links.new(f2.outputs[0], m2.inputs[0])
        nt.links.new(m1.outputs[0], m2.inputs[1])
        nt.links.new(mx.outputs[0], m2.inputs[2])
        nt.links.new(m2.outputs[0], out.inputs["Surface"])
        return m

    # ---- architecture
    class MB:
        """Tiny mesh builder: boxes, frusta and hipped roofs, each with a material index."""

        def __init__(self):
            self.v, self.f, self.m = [], [], []

        def frustum(self, cx, cy, z0, w0, d0, z1, w1, d1, mi=0, ang=0.0):
            ca, sa = math.cos(ang), math.sin(ang)
            base = len(self.v)
            for z, w, d in ((z0, w0, d0), (z1, w1, d1)):
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    lx, ly = sx * w / 2, sy * d / 2
                    self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z))
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                self.f.append(tuple(base + i for i in f))
                self.m.append(mi)

        def box(self, cx, cy, z0, w, d, h, mi=0, ang=0.0):
            self.frustum(cx, cy, z0, w, d, z0 + h, w, d, mi, ang)

        def roof(self, cx, cy, z0, w, d, h, mi, ang=0.0):
            ca, sa = math.cos(ang), math.sin(ang)
            base = len(self.v)
            for lx, ly, lz in [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w * 0.22, 0, h), (w * 0.22, 0, h)]:
                self.v.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz))
            for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)):
                self.f.append(tuple(base + i for i in f))
                self.m.append(mi)

        def obj(self, name, mats, bevel=0.0):
            me = bpy.data.meshes.new(name)
            me.from_pydata(self.v, [], self.f)
            for mm in mats:
                me.materials.append(mm)
            me.polygons.foreach_set("material_index", self.m)
            o = link(bpy.data.objects.new(name, me))
            if bevel:
                bv = o.modifiers.new("bevel", "BEVEL")
                bv.width = bevel
                bv.segments = 2
                bv.limit_method = "ANGLE"
                bv.harden_normals = False
            return o

    MATS = [M_PLASTER, M_RED, M_THATCH, M_DARK, M_WASH, M_WOOD]
    OUTLINES = []  # polylines tracing the large pyramid, for the hook's glowing outline

    def stepped_pyramid(name, u, v, base, top, height, tiers, stairs=("e",), temple=True):
        x, y = px2w(u, v)
        z0 = min(grid_sample(H_day, x + dx, y + dy) for dx in (-base / 2, base / 2) for dy in (-base / 2, base / 2)) - 0.5
        mb = MB()
        th = height / tiers
        corners = []
        for i in range(tiers):
            w0 = lerp(base, top, i / tiers)
            w1 = lerp(base, top, (i + 1) / tiers)
            za, zb = z0 + i * th, z0 + (i + 1) * th
            # talud-tablero: a sloping talud, then a vertical tablero panel framed by projecting mouldings
            wt = w1 + (w0 - w1) * 0.3
            zt_ = za + th * 0.42
            mb.frustum(x, y, za, w0, w0, zt_, wt, wt, mi=4)  # talud
            mb.box(x, y, zt_, wt + 0.5, wt + 0.5, th * 0.1, mi=0)  # lower frame
            mb.box(x, y, zt_ + th * 0.1, wt - 0.15, wt - 0.15, th * 0.36, mi=1)  # recessed panel
            mb.box(x, y, zt_ + th * 0.46, wt + 0.6, wt + 0.6, th * 0.12, mi=0)  # cornice
            corners.append((za, w0))
        corners.append((z0 + height, top))
        zt = z0 + height
        for s in stairs:
            ang = {"e": 0.0, "n": math.pi / 2, "w": math.pi, "s": -math.pi / 2}[s]
            sw = base * 0.24
            nsteps = tiers * 7
            run = (base - top) / 2 + 2.0
            ca_, sa_ = math.cos(ang), math.sin(ang)
            for k in range(nsteps):  # one block per step: tread and riser
                t0 = k / nsteps
                r = top / 2 + run * (1 - t0)
                mb.box(x + ca_ * r / 2, y + sa_ * r / 2, z0, r, sw, height * (t0 + 1 / nsteps), mi=0, ang=ang)
                for side in (-1, 1):  # alfardas: the raised balustrades either side of the stair
                    ox, oy = -sa_ * side * (sw / 2 + 0.55), ca_ * side * (sw / 2 + 0.55)
                    mb.box(x + ca_ * r / 2 + ox, y + sa_ * r / 2 + oy, z0, r, 1.1, height * (t0 + 1 / nsteps) + 0.45, mi=4, ang=ang)
        if temple:
            tw, td = top * 0.82, top * 0.62
            fa = {"e": 0.0, "n": math.pi / 2, "w": math.pi, "s": -math.pi / 2}[stairs[0]]  # the temple faces the first stair
            fc, fs = math.cos(fa), math.sin(fa)

            def at(ax, ay):  # temple-local (ax toward the stair, ay across) to world
                return x + fc * ax - fs * ay, y + fs * ax + fc * ay
            mb.box(x, y, zt, tw + 0.6, td + 0.6, 0.6, ang=fa)
            mb.box(x, y, zt + 0.6, tw, td, 3.4, mi=1, ang=fa)
            for dy_ in (-td * 0.28, 0.0, td * 0.28):  # three doorways facing the stair, with jambs and lintel
                mb.box(*at(tw / 2 + 0.01, dy_), zt + 0.6, 0.3, 1.3, 2.3, mi=3, ang=fa)
                for j in (-0.8, 0.8):
                    mb.box(*at(tw / 2 + 0.12, dy_ + j), zt + 0.6, 0.35, 0.3, 2.5, mi=0, ang=fa)
                mb.box(*at(tw / 2 + 0.12, dy_), zt + 2.9, 0.4, 1.9, 0.35, mi=5, ang=fa)  # wooden lintel
            mb.box(x, y, zt + 4.0, tw + 0.5, td + 0.5, 0.5, ang=fa)
            mb.frustum(x, y, zt + 4.5, td * 0.8, tw * 0.25, zt + 7.8, td * 0.55, tw * 0.15, mi=1, ang=fa + math.pi / 2)  # roof comb
            corners.append((zt + 4.5, max(tw, td)))
        if name == "pyr":  # the hook's outline: a complete stepped pyramid, stair on the side facing the hook camera (-x)
            def ring(z, w, d=None):
                d = w if d is None else d
                return [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z), (x - w / 2, y - d / 2, z)]
            prof = []  # (z, half-width) up one corner: sloping talud to the tier's top, then the step in
            for i in range(tiers):
                w0, w1 = lerp(base, top, i / tiers), lerp(base, top, (i + 1) / tiers)
                wt = w1 + (w0 - w1) * 0.3
                za, zb = z0 + i * th, z0 + (i + 1) * th
                prof += [(za, w0), (zb, wt), (zb, w1)]
                OUTLINES.append(ring(za, w0))
                OUTLINES.append(ring(zb, wt))
            OUTLINES.append(ring(zt, top))
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # the four corner edges, stepping up every tier
                OUTLINES.append([(x + sx * w / 2, y + sy * w / 2, z) for z, w in prof])
            sw = base * 0.24  # central stair: two side lines and the treads
            for side in (-1, 1):
                OUTLINES.append([(x - base / 2 - 2.0, y + side * sw / 2, z0), (x - top / 2, y + side * sw / 2, zt)])
            for k in range(1, tiers * 4):
                t_ = k / (tiers * 4)
                xx = lerp(x - base / 2 - 2.0, x - top / 2, t_)
                OUTLINES.append([(xx, y - sw / 2, lerp(z0, zt, t_)), (xx, y + sw / 2, lerp(z0, zt, t_))])
            if temple:  # temple box, its doorway facing the stair, and the roof comb
                tw, td = top * 0.82, top * 0.62
                OUTLINES.append(ring(zt + 0.6, tw, td))
                OUTLINES.append(ring(zt + 4.5, tw, td))
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    OUTLINES.append([(x + sx * tw / 2, y + sy * td / 2, zt + 0.6), (x + sx * tw / 2, y + sy * td / 2, zt + 4.5)])
                xf = x - tw / 2
                OUTLINES.append([(xf, y - 0.9, zt + 0.6), (xf, y - 0.9, zt + 3.0), (xf, y + 0.9, zt + 3.0), (xf, y + 0.9, zt + 0.6)])
                cw0, cw1 = td * 0.8, td * 0.55
                OUTLINES.append([(x, y - cw0 / 2, zt + 4.5), (x, y - cw1 / 2, zt + 7.8), (x, y + cw1 / 2, zt + 7.8), (x, y + cw0 / 2, zt + 4.5)])
        return mb.obj(name, MATS, bevel=0.03)

    BUILDINGS = []

    def build_city_day():
        # The two compounds: four long range buildings on a raised platform round an open plastered court.
        # Each wing: a stepped platform, a red-painted masonry range with doorways to the court, a cornice and a flat
        # cream plaster roof, steps down into the court, narrow gaps at the corners; one broad stairway up from the
        # causeway side.
        mb = MB()
        for qi, (qu, qv, qw, qh, qa) in enumerate(QUADS):
            x, y = px2w(qu, qv)
            a = math.radians(qa)
            ca, sa = math.cos(a), math.sin(a)
            wall = 12.0 if qw > 80 else 10.0
            zq = min(grid_sample(H_day, x + ca * sx * qw / 2 - sa * sy * qh / 2, y + sa * sx * qw / 2 + ca * sy * qh / 2)
                     for sx in (-1, 1) for sy in (-1, 1)) - 0.4
            mb.frustum(x, y, zq, qw + 2.0, qh + 2.0, zq + 0.8, qw + 0.8, qh + 0.8, ang=a)  # the platform, in two steps
            mb.frustum(x, y, zq + 0.8, qw + 0.4, qh + 0.4, zq + 1.6, qw, qh, ang=a)
            zq += 1.6
            mb.box(x, y, zq, qw - 2 * wall + 1.0, qh - 2 * wall + 1.0, 0.04, mi=6, ang=a)  # the court floor
            stair_side = -1 if qi == 0 else 1  # the side toward the causeway: west on the big compound, east on the west one
            for (ox, oy, L_, W_, a_) in ((0, qh / 2 - wall / 2, qw, wall, a), (0, -qh / 2 + wall / 2, qw, wall, a),
                                          (qw / 2 - wall / 2, 0, qh - 2 * wall, wall, a + math.pi / 2), (-qw / 2 + wall / 2, 0, qh - 2 * wall, wall, a + math.pi / 2)):
                cx_, cy_ = x + ca * ox - sa * oy, y + sa * ox + ca * oy
                ua, ub = math.cos(a_), math.sin(a_)
                na, nb = -ub, ua
                inw = 1.0 if na * (x - cx_) + nb * (y - cy_) > 0 else -1.0  # local +v toward the court

                def P(lu, lv):
                    return cx_ + ua * lu + na * lv * inw, cy_ + ub * lu + nb * lv * inw
                Lw = L_ - 3.0  # leaves a gap at each corner
                hp = 2.2
                mb.box(cx_, cy_, zq, Lw, W_, hp * 0.5, ang=a_)  # stepped platform
                mb.frustum(cx_, cy_, zq + hp * 0.5, Lw - 0.6, W_ - 0.6, zq + hp, Lw - 1.4, W_ - 1.4, ang=a_)
                for k in range(3):  # steps down into the court
                    mb.box(*P(0, W_ / 2 + 0.35 + 0.7 * k), zq, Lw - 4.0, 0.72, hp * (3 - k) / 4, ang=a_)
                zb = zq + hp
                bw = W_ - 4.5
                outer = abs(ox) > 1 and (1 if ox > 0 else -1) == stair_side
                segs = [(-Lw / 2 + 1.0, -3.0), (3.0, Lw / 2 - 1.0)] if outer else [(-Lw / 2 + 1.0, Lw / 2 - 1.0)]
                for s0, s1 in segs:  # the range (split by a passage above the stairway)
                    lc, ln_ = (s0 + s1) / 2, s1 - s0
                    bx_, by_ = P(lc, 0)
                    mb.box(bx_, by_, zb, ln_, bw, 2.7, mi=0, ang=a_)  # stucco walls
                    mb.box(bx_, by_, zb, ln_ + 0.04, bw + 0.04, 0.85, mi=7, ang=a_)  # worn red dado
                    mb.box(bx_, by_, zb + 2.7, ln_ + 0.4, bw + 0.4, 0.3, mi=0, ang=a_)  # medial moulding
                    mb.frustum(bx_, by_, zb + 3.0, ln_ + 0.1, bw + 0.1, zb + 3.9, ln_ - 0.5, bw - 0.7, mi=0, ang=a_)  # sloping upper zone
                    mb.box(bx_, by_, zb + 3.9, ln_ + 0.2, bw + 0.2, 0.3, mi=0, ang=a_)  # cornice
                    mb.box(bx_, by_, zb + 4.2, ln_ - 0.2, bw - 0.4, 0.12, mi=6, ang=a_)  # weathered roof plaster
                    nd = max(1, int(ln_ / 7.0))
                    for k in range(nd):  # tall doorways from the floor, framed in red, one every ~7 m, both faces
                        lu = s0 + (k + 0.5) * ln_ / nd
                        for side in (1, -1):
                            mb.box(*P(lu, side * (bw / 2 + 0.01)), zb, 2.0, 0.06, 2.5, mi=7, ang=a_)
                            mb.box(*P(lu, side * (bw / 2 + 0.03)), zb, 1.4, 0.08, 2.2, mi=3, ang=a_)
                if outer:  # broad stairway up the outer face, from the ground to the range
                    z_g = zq - 1.6
                    n_ = 12
                    for k in range(n_):
                        t_ = (k + 1) / n_
                        dl = W_ / 2 + 7.0 * (1 - t_) + 0.5
                        mb.box(*P(0, -dl / 2 - 0.1), z_g, 12.0, dl, (zb - z_g) * t_, ang=a_)
        BUILDINGS.append(mb.obj("court", MATS + [M_COURT, M_DADO], bevel=0.03))
        # The central temple, on the mound at the head of the plaza north of the ballcourt, its stair to the plaza.
        BUILDINGS.append(stepped_pyramid("temple", 890, 340, 28.0, 9.0, 16.0, 5, stairs=("s",)))
        x, y = px2w(890, 340)
        stele_m = scan_mat("stele", "rock_face_03", 1.2, (0.78, 0.74, 0.66), 0.6, dirt=0.6)
        snt = stele_m.node_tree  # carved relief: a banded glyph pattern pressed into the stone
        bsn = next(n for n in snt.nodes if n.type == "BSDF_PRINCIPLED")
        brick = node(snt, "ShaderNodeTexBrick", Scale=1.0)
        stc = snt.nodes.new("ShaderNodeTexCoord")
        sv = snt.nodes.new("ShaderNodeVectorMath")
        sv.operation = "SCALE"
        snt.links.new(stc.outputs["Object"], sv.inputs[0])
        sv.inputs["Scale"].default_value = 2.2
        snt.links.new(sv.outputs[0], brick.inputs["Vector"])
        sb = node(snt, "ShaderNodeBump", Strength=0.8, Distance=0.03)
        snt.links.new(brick.outputs["Fac"], sb.inputs["Height"])
        snt.links.new(bsn.inputs["Normal"].links[0].from_socket, sb.inputs["Normal"])
        snt.links.new(sb.outputs[0], bsn.inputs["Normal"])
        mb = MB()
        zg = grid_sample(H_day, x, y - 24)  # stelae and an altar on the plaza in front of the temple's stair
        for (sx_, sy_) in ((23.0, -8.5), (23.0, 8.5), (28.0, -4.0), (28.0, 4.0)):
            mb.box(x + sy_, y - sx_, zg - 0.2, 1.5, 0.6, 3.8)
            mb.box(x + sy_, y - sx_, zg - 0.2, 2.1, 1.3, 0.4)  # base slab
        BUILDINGS.append(mb.obj("stelae", [stele_m], bevel=0.04))
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.3, depth=0.9, location=(x, y - 25.5, zg + 0.25))
        alt = bpy.context.active_object
        alt.name = "altar"
        alt.data.materials.append(stele_m)
        bv_ = alt.modifiers.new("bevel", "BEVEL")
        bv_.width, bv_.segments = 0.06, 2
        alt.data.transform(Matrix.Translation(alt.location))  # origin at world zero, like the rest: the reveal's 0.001 z-scale then sinks it below the ground
        alt.location = (0, 0, 0)
        BUILDINGS.append(alt)
        # The E-group's west pyramid, on the big steep mound, its stair and temple facing the long east platform.
        BUILDINGS.append(stepped_pyramid("egpyr", 1275, 310, 35.0, 11.0, 20.0, 5, stairs=("e",)))
        # E-group: the long east platform on the east arm of the C, with three small temples; the C's low north and
        # south arms close the open court between it and the pyramid
        x, y = px2w(1410, 320)
        z0 = grid_sample(H_day, x, y) - 0.4
        mb = MB()
        for (u_, v_, L_) in ((1360, 245, 50.0), (1360, 400, 50.0)):
            ax, ay = px2w(u_, v_)
            az = grid_sample(H_day, ax, ay) - 0.4
            mb.frustum(ax, ay, az, L_, 10, az + 2.2, L_ - 1.6, 8.4)
        mb.frustum(x, y, z0, 14, 58, z0 + 3.5, 12, 56)
        for dy in (-20, 0, 20):
            mb.box(x, y + dy, z0 + 3.5, 6, 10 if dy == 0 else 8, 3.0, mi=1)
            mb.box(x, y + dy, z0 + 6.5, 6.5, 10.5 if dy == 0 else 8.5, 0.4)
        BUILDINGS.append(mb.obj("egplat", MATS, bevel=0.03))
        # ballcourt: two parallel north-south mounds with sloping benches
        x, y = px2w(917, 568)
        z0 = grid_sample(H_day, x, y) - 0.3
        mb = MB()
        L = 30.0
        mb.box(x, y, z0 - 0.1, 9.0, L + 6, 0.45 if V8 else 0.25)  # plastered alley floor, end zones open
        for side in (-1, 1):
            if V8:  # the outer faces finished like the other ranges: red dado, moulding, a stair up to the top
                mb.box(x + side * 16.45, y, z0 - 0.2, 0.12, L, 0.9, mi=1)
                mb.box(x + side * 13.05, y, z0 + 3.9, 0.12, L, 0.6, mi=4)
                mb.box(x + side * 12.75, y, z0 + 6.6, 0.12, L - 8.2, 0.7, mi=4)
                for st in range(8):  # a steep stair on the outer side, from the platform up to the wall top, mid-length
                    mb.box(x + side * (13.0 + (st + 0.5) * 0.4), y, z0 + 0.9, 0.4, 4.0, 4.35 - st * 0.55, mi=0)
            # each range: low base, a sloped plastered bench facing the alley, a vertical wall, then a building
            mb.box(x + side * 10.5, y, z0 - 0.2, 12.0, L, 1.1)  # base platform
            mb.frustum(x + side * 6.2, y, z0 + 0.9, 3.4, L, z0 + 2.7, 0.6, L)  # sloped bench (alley side)
            mb.box(x + side * 6.0, y, z0 + 0.9, 0.5, L, 0.25, mi=1)  # thin red band along the bench foot
            mb.box(x + side * 10.0, y, z0 + 0.9, 6.0, L, 4.0, mi=4 if V8 else 0)  # vertical wall behind the bench (v8: red, like the other ranges)
            mb.box(x + side * 10.0, y, z0 + 4.9, 6.4, L + 0.4, 0.35)  # wall top moulding
            mb.box(x + side * 10.6, y, z0 + 5.25, 4.2, L - 8, 2.5)  # low building on top
            mb.box(x + side * 10.6, y, z0 + 7.5, 4.45, L - 7.7, 0.22, mi=1)  # thin red band under the roof
            mb.box(x + side * 10.6, y, z0 + 7.72, 4.9, L - 7.2, 0.4)  # plaster roof slab
            for k in range(4):  # doorways facing the alley
                mb.box(x + side * (10.6 - 2.11), y + (k - 1.5) * 5.0, z0 + 5.25, 0.06, 1.2, 1.9, mi=3)
        BUILDINGS.append(mb.obj("ball", MATS, bevel=0.03))
        # dam across the stream, with the reservoir behind it (north)
        x, y = px2w(396, 560)
        z0 = grid_sample(H_day, x, y)
        crest = z0 + 4.5
        mb = MB()
        mb.frustum(x, y, z0 - 2, 56, 16, crest, 50, 5)
        if V8:  # rough coursed limestone, worn plaster in patches, a damp line at the water
            dm_ = scan_mat("dam_stone", "sandstone_blocks_05", 2.2, (0.95, 0.9, 0.8), 0.7, dirt=0.7)
            dnt = dm_.node_tree
            bsd = next(n for n in dnt.nodes if n.type == "BSDF_PRINCIPLED")
            lk = bsd.inputs["Base Color"].links[0]
            src_ = lk.from_socket
            dnt.links.remove(lk)
            dtc = dnt.nodes.new("ShaderNodeTexCoord")
            dsz = dnt.nodes.new("ShaderNodeSeparateXYZ")
            dnt.links.new(dtc.outputs["Object"], dsz.inputs[0])
            pn = node(dnt, "ShaderNodeTexNoise", Scale=0.25, Detail=4.0)
            dnt.links.new(dtc.outputs["Object"], pn.inputs["Vector"])
            pmx = dnt.nodes.new("ShaderNodeMix")
            pmx.data_type = "RGBA"
            dnt.links.new(math_node(dnt, "MULTIPLY", math_node(dnt, "SUBTRACT", pn.outputs["Fac"], 0.55, clamp=True), 4.0), pmx.inputs["Factor"])
            dnt.links.new(src_, pmx.inputs["A"])
            pmx.inputs["B"].default_value = (0.7, 0.66, 0.58, 1)  # remnant plaster
            wet = dnt.nodes.new("ShaderNodeMix")
            wet.data_type = "RGBA"
            wet.blend_type = "MULTIPLY"
            dnt.links.new(math_node(dnt, "LESS_THAN", dsz.outputs["Z"], crest - 1.2 - z0 + 0.35), wet.inputs["Factor"])  # object z: base at z0 - 2
            dnt.links.new(pmx.outputs["Result"], wet.inputs["A"])
            wet.inputs["B"].default_value = (0.45, 0.42, 0.36, 1)
            dnt.links.new(wet.outputs["Result"], bsd.inputs["Base Color"])
            mb2 = MB()
            mb2.frustum(0, 0, -2, 56, 16, crest - z0, 50, 5)
            do_ = mb2.obj("dam", [dm_])
            do_.location = (x, y, z0)
            BUILDINGS.append(do_)
        else:
            BUILDINGS.append(mb.obj("dam", [M_EARTH]))
        wme = bpy.data.meshes.new("reservoir")
        wl = crest - 1.2
        wme.from_pydata([(x - 70, y + 2, wl), (x + 70, y + 2, wl), (x + 70, y + 160, wl), (x - 70, y + 160, wl)], [], [(0, 1, 2, 3)])
        wme.materials.append(M_WATER)
        link(bpy.data.objects.new("reservoir", wme))
        if V8:  # reeds in the shallows along the east bank
            rb = MB()
            rr = np.random.default_rng(5)
            for _ in range(9000):
                qx, qy = rr.uniform(x + 5, x + 40), rr.uniform(y + 4, y + 60)
                gz = grid_sample(H_day, qx, qy)
                if not (wl - 0.7 < gz < wl - 0.02):
                    continue
                for b_ in range(rr.integers(3, 7)):
                    h_ = rr.uniform(0.9, 1.8)
                    bx_, by_ = qx + rr.uniform(-0.25, 0.25), qy + rr.uniform(-0.25, 0.25)
                    rb.frustum(bx_, by_, gz, 0.04, 0.04, wl + h_, 0.008, 0.008, ang=rr.uniform(0, 3.1))
            reed_m = pbr("reeds", (0.2, 0.24, 0.08), 0.8)
            if rb.v:
                link_o = rb.obj("reeds", [reed_m])
        # platforms, range buildings and houses traced from the plan (one object, to keep the scene light)
        mb = MB()

        def house(x, y, z, ang, ln, wd):
            nx, ny = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
            rh = 2.7
            if V8:  # a small platform gets a squat hut, never a tall narrow tower of thatch
                ln, wd = max(ln, 3.8), max(wd, 3.2)
                rh = min(2.7, 0.45 * min(ln, wd) + 0.6)
            mb.box(x, y, z, ln, wd, 2.2, ang=ang)
            mb.box(x + nx * wd * 0.501, y + ny * wd * 0.501, z, 0.9, 0.05, 1.7, mi=3, ang=ang)
            mb.roof(x, y, z + 2.2, ln + 1.1, wd + 1.1, rh, mi=2, ang=ang)
            mb.roof(x, y, z + 2.05, ln + 1.25, wd + 1.25, 0.35, mi=2, ang=ang)  # thick thatch eave
            ca_, sa_ = math.cos(ang), math.sin(ang)
            for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # wooden posts at the eave corners
                lx, ly = sx_ * (ln / 2 + 0.4), sy_ * (wd / 2 + 0.4)
                mb.box(x + lx * ca_ - ly * sa_, y + lx * sa_ + ly * ca_, z, 0.16, 0.16, 2.2, mi=5, ang=ang)

        def rng_bldg(x, y, z, ang, ln, wd):
            nx, ny = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
            mb.box(x, y, z, ln, wd, 3.0, ang=ang)
            mb.box(x, y, z + 3.0, ln + 0.4, wd + 0.4, 0.5, mi=1, ang=ang)
            nd = max(1, int(ln / 5))
            for k in range(nd):
                t = (k + 0.5) / nd - 0.5
                mb.box(x + math.cos(ang) * t * ln + nx * wd / 2, y + math.sin(ang) * t * ln + ny * wd / 2, z, 1.1, 0.06, 2.0, mi=3, ang=ang)

        for kind, u, v, ang, ln, wd, h, thick in FEATS:
            x, y = px2w(u, v)
            ca, sa = math.cos(ang), math.sin(ang)
            nx, ny = -sa, ca
            if kind == "ring":  # a courtyard group: four long mounds around an open patio
                for (ox, oy, L_, W_, a_) in ((0, wd / 2 - thick / 2, ln, thick, ang), (0, -wd / 2 + thick / 2, ln, thick, ang),
                                              (ln / 2 - thick / 2, 0, wd - 2 * thick, thick, ang + math.pi / 2), (-ln / 2 + thick / 2, 0, wd - 2 * thick, thick, ang + math.pi / 2)):
                    px_, py_ = x + ca * ox + nx * oy, y + sa * ox + ny * oy
                    z = grid_sample(H_day, px_, py_) - 0.3
                    mb.frustum(px_, py_, z, L_, W_, z + h, L_ - 1.2, W_ - 1.2, ang=a_)
                    if L_ > 9:
                        rng_bldg(px_, py_, z + h, a_, L_ - 3.0, max(W_ - 3.0, 2.5))
                    else:
                        house(px_, py_, z + h, a_, min(L_ - 2, 6), max(W_ - 2.5, 2.5))
                continue
            z = min(grid_sample(H_day, x + ca * s1 * ln / 2 + nx * s2 * wd / 2, y + sa * s1 * ln / 2 + ny * s2 * wd / 2) for s1 in (-1, 1) for s2 in (-1, 1)) - 0.3
            mb.frustum(x, y, z, ln, wd, z + h + 0.3, ln - 1.0, wd - 1.0, ang=ang)  # plastered platform
            zt = z + h + 0.3
            if ln > 16 and wd < 9:
                rng_bldg(x, y, zt, ang, ln - 3.0, max(wd - 3.0, 2.5))
            else:  # one or more thatched houses along the platform
                nh = max(1, min(4, int(ln / 7)))
                for k in range(nh):
                    t = (k + 0.5) / nh - 0.5
                    hl = min(ln / nh - 1.5, 7.0)
                    if hl < 2.5:
                        continue
                    house(x + ca * t * ln, y + sa * t * ln, zt, ang, hl, min(wd - 2.0, 4.5))
        BUILDINGS.append(mb.obj("houses", MATS, bevel=0.03))

    def maize(fields, irregular=False):
        """Maize as instanced plants (a stalk, strap leaves and a tassel), in rows."""
        mb = MB()
        mb.box(0, 0, 0, 0.05, 0.05, 2.1)
        for k in range(7):
            a = k * 2.4
            z = 0.4 + k * 0.22
            mb.frustum(math.cos(a) * 0.35, math.sin(a) * 0.35, z, 0.7, 0.07, z + 0.12, 0.6, 0.02, ang=a)
        mb.box(0, 0, 2.1, 0.03, 0.03, 0.3, mi=1)
        leaf = pbr("maize_leaf", (0.13, 0.24, 0.05), 0.7, 0.3)
        lnt = leaf.node_tree  # per-plant colour, from deep green to dry yellow-green, so a field never reads as a flat sheet
        lbs = next(n for n in lnt.nodes if n.type == "BSDF_PRINCIPLED")
        oi = lnt.nodes.new("ShaderNodeObjectInfo")
        ramp = lnt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.07, 0.15, 0.03, 1)
        ramp.color_ramp.elements[1].color = (0.32, 0.31, 0.11, 1)
        lnt.links.new(oi.outputs["Random"], ramp.inputs["Fac"])
        lnt.links.new(ramp.outputs["Color"], lbs.inputs["Base Color"])
        o = mb.obj("maize_plant", [leaf, pbr("tassel", (0.6, 0.5, 0.25), 0.8)])
        scene.collection.objects.unlink(o)
        coll = bpy.data.collections.new("maize_protos")
        coll.objects.link(o)
        items = []
        for fi, (u0, v0, u1, v1) in enumerate(fields):
            (x0, y1), (x1, y0) = px2w(u0, v0), px2w(u1, v1)
            fcx, fcy, fa, fb = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
            for gx in np.arange(x0, x1, 0.95):
                for r_, gy in enumerate(np.arange(y0, y1, 0.8)):
                    if r_ % 9 == 8 or rng.random() < 0.12:  # footpaths between plots, and gaps
                        continue
                    if irregular:  # a hand-cleared plot: a lumpy oval, not a rectangle
                        ang_ = math.atan2((gy - fcy) / fb, (gx - fcx) / fa)
                        edge = 0.82 + 0.1 * math.sin(3 * ang_ + fi * 1.7) + 0.06 * math.sin(7 * ang_ + fi)
                        if ((gx - fcx) / fa) ** 2 + ((gy - fcy) / fb) ** 2 > edge * edge:
                            continue
                    s = Tree()
                    px_, py_ = gx + rng.uniform(-0.15, 0.15), gy + rng.uniform(-0.15, 0.15)
                    s.pos = Vector((px_, py_, grid_sample(H_now, px_, py_) - 0.05))
                    s.tid, s.rot = 0, rng.uniform(0, 6.3)
                    k = rng.uniform(0.55, 1.15)
                    s.scl = (k, k, k)
                    items.append(s)
        return instancer("maize", items, coll)

    def ground_cover(show_from=None):
        """Grass clumps over the open ground and low shrubs along platform edges and in the groves."""
        rs = np.random.default_rng(11)
        me = bpy.data.meshes.new("clump")
        vs, fs = [], []
        for i in range(90):
            a = rs.uniform(0, 6.283)
            r0 = rs.uniform(0, 0.28)
            h = rs.uniform(0.18, 0.6)
            lean = rs.uniform(0.15, 0.45) * h
            bx_, by_ = r0 * math.cos(a), r0 * math.sin(a)
            px_, py_ = -math.sin(a) * 0.03, math.cos(a) * 0.03
            k = len(vs)
            vs += [(bx_ - px_, by_ - py_, 0), (bx_ + px_, by_ + py_, 0), (bx_ + lean * math.cos(a), by_ + lean * math.sin(a), h)]
            fs.append((k, k + 1, k + 2))
        me.from_pydata(vs, [], fs)
        rme = bpy.data.meshes.new("rosette")  # a low broad-leaved ground-cover plant
        rv, rf = [], []
        for i in range(7):
            a = i * 0.9 + rs.uniform(-0.2, 0.2)
            L_, W_ = rs.uniform(0.18, 0.3), rs.uniform(0.05, 0.08)
            ca, sa = math.cos(a), math.sin(a)
            k = len(rv)
            rv += [(0, 0, 0.02), (ca * L_ * 0.5 - sa * W_, sa * L_ * 0.5 + ca * W_, 0.07), (ca * L_, sa * L_, 0.05), (ca * L_ * 0.5 + sa * W_, sa * L_ * 0.5 - ca * W_, 0.07)]
            rf.append((k, k + 1, k + 2, k + 3))
        rme.from_pydata(rv, [], rf)
        gm_, gnt, gout = new_mat("grass_blades")
        oi = gnt.nodes.new("ShaderNodeObjectInfo")
        gr = gnt.nodes.new("ShaderNodeValToRGB")
        ge_ = gr.color_ramp.elements
        ge_[0].color, ge_[1].color = (0.07, 0.13, 0.03, 1), (0.28, 0.27, 0.1, 1)
        gnt.links.new(oi.outputs["Random"], gr.inputs["Fac"])
        gbs = node(gnt, "ShaderNodeBsdfPrincipled", Roughness=0.7)
        gnt.links.new(gr.outputs["Color"], gbs.inputs["Base Color"])
        gbs.inputs["Subsurface Weight"].default_value = 0.0
        gnt.links.new(gbs.outputs[0], gout.inputs["Surface"])
        me.materials.append(gm_)
        rm_, rnt, rout = new_mat("groundcover")
        rbs = node(rnt, "ShaderNodeBsdfPrincipled", Roughness=0.55)
        roi = rnt.nodes.new("ShaderNodeObjectInfo")
        rr_ = rnt.nodes.new("ShaderNodeValToRGB")
        rr_.color_ramp.elements[0].color, rr_.color_ramp.elements[1].color = (0.03, 0.09, 0.02, 1), (0.12, 0.2, 0.05, 1)
        rnt.links.new(roi.outputs["Random"], rr_.inputs["Fac"])
        rnt.links.new(rr_.outputs["Color"], rbs.inputs["Base Color"])
        rnt.links.new(rbs.outputs[0], rout.inputs["Surface"])
        rme.materials.append(rm_)
        cc = bpy.data.collections.new("clump_protos")
        cc.objects.link(bpy.data.objects.new("clump_a", me))
        cc.objects.link(bpy.data.objects.new("clump_b", rme))
        items = []
        n_try = 1300000
        xs = rs.uniform(GX0, GX0 + GW * GS, n_try)
        ys = rs.uniform(GY1 - GH * GS, GY1, n_try)
        for x, y in zip(xs, ys):
            gi, gj = int((x - GX0) / GS), int((GY1 - y) / GS)
            if not (0 <= gi < GW and 0 <= gj < GH) or PLASTER[gj, gi] > 0.12 or not in_city(x, y):
                continue
            if WORN[gj, gi] > 0.75 and rs.random() < 0.85:
                continue
            if V8 and (x + 95) ** 2 + (y + 58) ** 2 < 34 ** 2:  # the reservoir bank before the lens: short grazed grass, no big clumps
                continue
            t = Tree()
            t.pos = Vector((x, y, grid_sample(H_day, x, y) - 0.03))
            t.tid, t.rot = (1 if rs.random() < 0.35 else 0), rs.uniform(0, 6.3)
            k = rs.uniform(0.7, 1.5)
            t.scl = (k, k, k * rs.uniform(0.8, 1.2))
            items.append(t)
        log("grass clumps", len(items))
        gi_ = instancer("grass", items, cc)
        sc = bpy.data.collections.new("shrub_protos")
        for i, nm in enumerate(["shrub_02_a_LOD1", "shrub_02_b_LOD1", "shrub_02_c_LOD1"]):
            o = append_object("shrub_02", nm)
            o.name = f"cs{i}"
            o.location = (0, 0, 0)
            sc.objects.link(o)
        sh = []
        xs = rs.uniform(GX0, GX0 + GW * GS, 60000)
        ys = rs.uniform(GY1 - GH * GS, GY1, 60000)
        for x, y in zip(xs, ys):
            gi, gj = int((x - GX0) / GS), int((GY1 - y) / GS)
            if not (0 <= gi < GW and 0 <= gj < GH) or PLASTER[gj, gi] > 0.05 or not in_city(x, y):
                continue
            edge_ = 0.12 < WORN[gj, gi] < 0.5
            gro = noise.noise(Vector((x * 0.012, y * 0.012, 7.3)), noise_basis="PERLIN_NEW") > 0.12
            if not ((edge_ and rs.random() < 0.25) or (gro and rs.random() < 0.3)):
                continue
            if min(math.hypot(x - mx_, y - my_) for mx_, my_ in [px2w(*m_) for m_ in MONUMENTS[:1]]) < 40:
                continue
            t = Tree()
            t.pos = Vector((x, y, grid_sample(H_day, x, y) - 0.1))
            t.tid, t.rot = int(rs.integers(0, 3)), rs.uniform(0, 6.3)
            k = rs.uniform(1.0, 2.2)
            t.scl = (k, k, k * rs.uniform(0.8, 1.2))
            sh.append(t)
        log("shrubs", len(sh))
        so = instancer("shrubs", sh, sc)
        if show_from:
            for o in (gi_, so):
                for f, hid in ((1, True), (show_from - 1, True), (show_from, False)):
                    o.hide_render = hid
                    o.keyframe_insert("hide_render", frame=f)

    def add_life():
        """Thin hearth smoke over a few houses, and black vultures soaring high over the city."""
        m, nt, out = new_mat("smoke")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 0.35)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        for f, z in ((1, 0.0), (LEN, -LEN * 0.04)):  # the smoke rises
            mp.inputs["Location"].default_value = (0, 0, z)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        set_interp(nt, "LINEAR")
        nz = node(nt, "ShaderNodeTexNoise", Scale=0.6, Detail=4.0)
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        gen = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], gen.inputs[0])
        rad = nt.nodes.new("ShaderNodeVectorMath")  # distance from the plume's axis, 0..1
        rad.operation = "LENGTH"
        if V8:  # the box is twice as wide in x: the axis drifts downwind as it rises
            cx = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", gen.outputs["X"], math_node(nt, "ADD", 0.25, math_node(nt, "MULTIPLY", math_node(nt, "POWER", gen.outputs["Z"], 1.6), 0.45))), 4.0)
        else:
            cx = math_node(nt, "SUBTRACT", math_node(nt, "MULTIPLY", gen.outputs["X"], 2.0), 1.0)
        cy = math_node(nt, "SUBTRACT", math_node(nt, "MULTIPLY", gen.outputs["Y"], 2.0), 1.0)
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(cx, cmb.inputs["X"])
        nt.links.new(cy, cmb.inputs["Y"])
        nt.links.new(cmb.outputs[0], rad.inputs[0])
        width = math_node(nt, "ADD", 0.25, math_node(nt, "MULTIPLY", gen.outputs["Z"], 0.7))  # widens as it rises
        core = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "DIVIDE", rad.outputs["Value"], width), clamp=True)
        fade = math_node(nt, "SUBTRACT", 1.0, gen.outputs["Z"], clamp=True)
        if V8:
            fade = math_node(nt, "POWER", fade, 2.2)  # thins out quickly
        dens = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", core, fade),
                         math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.35, clamp=True), 1.8 if V8 else 1.2))
        vol = node(nt, "ShaderNodeVolumePrincipled", Color=(0.75, 0.74, 0.72, 1))
        nt.links.new(dens, vol.inputs["Density"])
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
        houses = [f_ for f_ in FEATS if f_[0] == "solid" and f_[4] < 16]
        fm, fnt, fout = new_mat("hearth")
        fem = node(fnt, "ShaderNodeEmission", Color=(1.0, 0.42, 0.1, 1), Strength=40.0)
        fnt.links.new(fem.outputs[0], fout.inputs["Surface"])
        nsm = 28 if V8 else 16
        for k, (_, u, v, *_r) in enumerate(houses[:: max(1, len(houses) // nsm)][:nsm]):
            x, y = px2w(u, v)
            x, y = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.35, location=(x, y, grid_sample(H_day, x, y) + 0.2))
            fo_ = bpy.context.active_object
            fo_.name = f"hearth{k}"
            fo_.scale = (1, 1, 0.6)
            fo_.data.materials.append(fm)
            z = grid_sample(H_day, x, y) + 0.5
            me = bpy.data.meshes.new(f"smoke{k}")
            w, h = 7.0, 30.0
            me.from_pydata([((a * w / 2 + (w if a > 0 else 0)) if V8 else a * w / 2, b * w / 2, c * h) for c in (0, 1) for b in (-1, 1) for a in (-1, 1)], [],
                           [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
            me.materials.append(m)
            o = link(bpy.data.objects.new(f"smoke{k}", me))
            o.scale = (0.7, 0.7, 1.0)
            o.location = (x, y, z)
            o.rotation_euler = (0.0, 0.18, rng.uniform(0, 6.3))  # leaning with a light breeze
            if V8:
                o.rotation_euler = (0.0, 0.08, 0.6 + rng.uniform(-0.25, 0.25))  # one breeze for the whole town
            o.visible_shadow = False
        bm, bnt, bout = new_mat("bird")
        bs = node(bnt, "ShaderNodeBsdfPrincipled", Roughness=0.8)
        bs.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
        bnt.links.new(bs.outputs[0], bout.inputs["Surface"])
        for k in range(7):
            me = bpy.data.meshes.new(f"bird{k}")
            me.from_pydata([(0, 0.35, 0), (0, -0.3, 0), (-0.85, -0.05, 0.12), (0.85, -0.05, 0.12), (-1.6, -0.15, 0.05), (1.6, -0.15, 0.05)], [],
                           [(0, 2, 1), (0, 1, 3), (2, 4, 1), (3, 1, 5)])
            me.materials.append(bm)
            o = link(bpy.data.objects.new(f"bird{k}", me))
            cxb, cyb = rng.uniform(-60, 300), rng.uniform(-260, 60)
            r, zb, w0, ph = rng.uniform(25, 55), grid_sample(H_day, 0, 0) + rng.uniform(70, 110), rng.choice((-1, 1)) * rng.uniform(0.12, 0.2), rng.uniform(0, 6.3)
            for f in range(1, LEN + 1, 3):
                a = ph + w0 * f / 30 * 2.0
                o.location = (cxb + r * math.cos(a), cyb + r * math.sin(a), zb + 2.0 * math.sin(f / 40 + k))
                o.rotation_euler = (0.0, -0.35 * math.copysign(1, w0), a + math.copysign(math.pi / 2, w0) - math.pi / 2)
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)

    def add_cars():
        """Modern traffic on the highway at about 80 km/h, both ways, right-hand lanes: cars, a pickup, a bus.
        Offsets are chosen so a vehicle is in shot most of the time the road is."""
        import bisect
        from bpy_extras.object_utils import world_to_camera_view
        acc = [0.0]
        for i in range(1, len(ROAD)):
            acc.append(acc[-1] + (ROAD[i] - ROAD[i - 1]).length)
        tot = acc[-1]

        def at(s, side):  # point, heading and surface height on a lane (side -1: eastbound's right lane)
            s = min(max(s, 0.0), tot - 0.01)
            i = max(1, bisect.bisect_right(acc, s))
            t = (s - acc[i - 1]) / (acc[i] - acc[i - 1])
            q = ROAD[i - 1].lerp(ROAD[i], t)
            d = (ROAD[i] - ROAD[i - 1]).normalized()
            nrm = Vector((-d.y, d.x, 0))
            zl = max(ground_z(q.x, q.y), ground_z(q.x - nrm.x * 5.2, q.y - nrm.y * 5.2)) + 0.35
            zr = max(ground_z(q.x, q.y), ground_z(q.x + nrm.x * 5.2, q.y + nrm.y * 5.2)) + 0.35
            p_ = q + nrm * (2.6 * side)
            return Vector((p_.x, p_.y, lerp(zl, zr, (2.6 * side + 5.2) / 10.4))), d

        def body_mat(name, col, metal=0.6):
            m, nt, out = new_mat(name)
            b = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.4 if V8 else 0.28, Metallic=metal * (0.6 if V8 else 1))
            b.inputs["Base Color"].default_value = (*col, 1)
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.25 if V8 else 0.6
            nt.links.new(b.outputs[0], out.inputs["Surface"])
            return m
        glass = body_mat("car_glass", (0.008, 0.009, 0.011) if V8 else (0.02, 0.025, 0.03), 0.0)
        tyre = body_mat("tyre", (0.02, 0.02, 0.02), 0.0)
        hub = body_mat("hub", (0.6, 0.6, 0.62), 0.9)
        def lamp(name, col, strength):
            m, nt, out = new_mat(name)
            e = node(nt, "ShaderNodeEmission", Strength=strength)
            e.inputs["Color"].default_value = (*col, 1)
            b = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.2)
            b.inputs["Base Color"].default_value = (*col, 1)
            a = nt.nodes.new("ShaderNodeAddShader")
            nt.links.new(b.outputs[0], a.inputs[0])
            nt.links.new(e.outputs[0], a.inputs[1])
            nt.links.new(a.outputs[0], out.inputs["Surface"])
            return m
        head_m, tail_m, trim = lamp("headlamp", (1.0, 0.95, 0.85), 0.5 if V8 else 3.0), lamp("taillamp", (0.7, 0.02, 0.01), 0.35 if V8 else 2.0), body_mat("trim", (0.015, 0.015, 0.015), 0.0)  # v8 lamps dim: daytime
        # side profiles: (x along the length, roof/deck height) from the back to the front, plus beltline height and width
        PROF = {
            "sedan": ([(-2.35, 0.78), (-2.25, 0.95), (-1.65, 1.0), (-1.25, 1.06), (-0.55, 1.43), (0.3, 1.46), (1.15, 1.02), (1.8, 0.92), (2.3, 0.8), (2.38, 0.62)], 0.98, 1.82, 0.32),
            "hatch": ([(-2.0, 0.8), (-1.95, 1.05), (-1.8, 1.42), (-1.2, 1.5), (0.25, 1.48), (1.05, 1.0), (1.6, 0.88), (2.0, 0.66)], 0.98, 1.76, 0.31),
            "pickup": ([(-2.7, 0.75), (-2.65, 1.12), (-0.55, 1.12), (-0.5, 1.12), (-0.35, 1.8), (0.75, 1.82), (1.35, 1.25), (2.2, 1.12), (2.62, 0.95), (2.7, 0.7)], 1.15, 1.95, 0.38),
            "bus": ([(-5.75, 0.6), (-5.7, 3.05), (-5.4, 3.2), (5.3, 3.2), (5.65, 2.95), (5.75, 0.6)], 1.25, 2.5, 0.5)}

        def vehicle(name, kind, col):
            prof, belt, W, wr = PROF[kind]
            L = prof[-1][0] - prof[0][0]
            n_ring = 24
            xs = np.linspace(prof[0][0], prof[-1][0], 26 if kind != "bus" else 40)
            ptx, ptz = [p_[0] for p_ in prof], [p_[1] for p_ in prof]
            vs, fs, mi = [], [], []
            for x_ in xs:
                top = float(np.interp(x_, ptx, ptz))
                end = min(x_ - xs[0], xs[-1] - x_)
                w = W * (0.9 + 0.1 * min(1.0, end / 0.35))
                zb = wr * 0.75 + (0.08 if end < 0.3 else 0.0)
                for k in range(n_ring):
                    a = k / n_ring * math.tau
                    cy, sz = math.cos(a), math.sin(a)
                    yy = (w / 2) * math.copysign(abs(cy) ** 0.5, cy)
                    zz = (zb + top) / 2 + (top - zb) / 2 * math.copysign(abs(sz) ** 0.5, sz)
                    if zz > belt:  # the cabin leans in above the beltline
                        yy *= 1.0 - 0.22 * min(1.0, (zz - belt) / max(0.2, top - belt))
                    vs.append((x_, yy, zz))
            nx = len(xs)
            for i in range(nx - 1):
                for k in range(n_ring):
                    a0, a1 = i * n_ring + k, i * n_ring + (k + 1) % n_ring
                    fs.append((a0, a1, a1 + n_ring, a0 + n_ring))
                    cz = (vs[a0][2] + vs[a1 + n_ring][2]) / 2
                    top = float(np.interp(vs[a0][0], ptx, ptz))
                    if kind == "bus":
                        glass_ = belt + 0.35 < cz < top - 0.35
                    elif kind == "pickup":
                        glass_ = belt + 0.05 < cz < top - 0.07 and -0.45 < vs[a0][0] < 1.3
                    else:
                        glass_ = belt + 0.04 < cz < top - 0.07
                    mi.append(1 if glass_ else 0)
            fs.append(tuple(range(n_ring))[::-1])
            mi.append(0)
            fs.append(tuple(range((nx - 1) * n_ring, nx * n_ring)))
            mi.append(0)
            me = bpy.data.meshes.new(name)
            me.from_pydata(vs, [], fs)
            for mm in (body_mat(name + "_paint", col), glass):
                me.materials.append(mm)
            me.polygons.foreach_set("material_index", mi)
            for p_ in me.polygons:
                p_.use_smooth = True
            o = link(bpy.data.objects.new(name, me))
            sub = o.modifiers.new("smooth", "SUBSURF")
            sub.levels = sub.render_levels = 1
            parts = MB()  # lamps, a dark sill, door seams, arches (the dark wells round each wheel)
            xf, xr = prof[-1][0], prof[0][0]
            zl = float(np.interp(xf - 0.1, ptx, ptz)) - 0.12
            for sy in (-1, 1):
                parts.box(xf - 0.04, sy * (W / 2 - 0.3), zl - 0.07, 0.1, 0.42, 0.12, mi=0)
                parts.box(xr + 0.04, sy * (W / 2 - 0.25), float(np.interp(xr + 0.1, ptx, ptz)) - 0.22, 0.1, 0.38, 0.14, mi=1)
                parts.box(0, sy * (W / 2 - 0.01), wr * 0.78, L * 0.62, 0.04, 0.08, mi=2)
            if V8:  # a dark underside down to the road: the contact shadow the low sun alone does not give
                parts.box(0, 0, 0.03, L * 0.86, W * 0.9, wr * 1.1, mi=2)
                if kind != "bus":
                    for dx in ((-0.15, 1.0) if kind != "hatch" else (0.95,)):
                        parts.box(dx, sy * (W / 2 - 0.015), wr * 0.9, 0.012, 0.03, belt - wr * 0.9, mi=2)
            po = parts.obj(name + "_parts", [head_m, tail_m, trim])
            po.parent = o
            wheels = []
            axles = (xf - wr * 2.6, xr + wr * 2.8) if kind != "bus" else (xf - 2.4, xr + 2.9)
            for wx in axles:
                for wy in (-W / 2 + 0.2, W / 2 - 0.2):
                    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=wr * 1.12, depth=0.3, location=(wx, wy * 0.99, wr), rotation=(math.pi / 2, 0, 0))
                    well = bpy.context.object  # the arch: a dark well a little larger than the tyre
                    well.data.materials.append(trim)
                    well.parent = o
                    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=wr, depth=0.24, location=(wx, wy * 1.04, wr), rotation=(math.pi / 2, 0, 0))
                    w = bpy.context.object
                    w.data.materials.append(tyre)
                    bv = w.modifiers.new("b", "BEVEL")
                    bv.width, bv.segments = 0.05, 2
                    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=wr * 0.6, depth=0.26, location=(wx + wr * 0.12, wy * 1.04, wr), rotation=(math.pi / 2, 0, 0))
                    h_ = bpy.context.object  # an off-centre hub, so the turning shows
                    h_.data.materials.append(hub)
                    h_.parent = w
                    h_.matrix_parent_inverse = w.matrix_world.inverted()
                    w.parent = o
                    wheels.append(w)
            return o, wheels, wr, L

        v = 80 / 3.6 / FPS  # metres per frame
        beats = list(range(262, 561, 6))
        cam_ = scene.camera
        views = {}
        for f in beats:
            scene.frame_set(f)
            views[f] = cam_.matrix_world.copy()
        dg = bpy.context.evaluated_depsgraph_get()

        def inview(side, s0):  # in frame, within 220 m and not hidden by the trees
            hits = set()
            for f in beats:
                s = s0 + (v * f if side < 0 else -v * f)
                p_, _ = at(s, side)
                p_ = p_ + Vector((0, 0, 0.9))
                cam_.matrix_world = views[f]
                c_ = world_to_camera_view(scene, cam_, p_)
                if 0.04 < c_.x < 0.96 and 0.04 < c_.y < 0.96 and 0 < c_.z < 220:
                    o_ = views[f].translation
                    hit, loc, *_ = scene.ray_cast(dg, o_, (p_ - o_).normalized(), distance=(p_ - o_).length - 1.0)
                    if not hit:
                        hits.add(f)
            return hits
        cand = [(side, s0, inview(side, s0)) for side in (-1, 1) for s0 in np.arange(0.0, tot, 6.0)]
        chosen, covered = [], set()
        W = {f for f in beats if 298 <= f <= 365}  # v8: the low pass beside the road
        for n_ in range(7):  # greedy: each vehicle adds the most frames not yet covered, spaced from the others
            win = V8 and n_ < 3  # the first three (red hatch, pickup, white sedan) are placed to pass during the low pass
            best = max((c_ for c_ in cand if all(abs(c_[1] - o_[1]) > 60 or c_[0] != o_[0] for o_ in chosen)),
                       key=(lambda c_: len((c_[2] & W) - covered) + 0.1 * len(c_[2] & W)) if win else (lambda c_: len(c_[2] - covered) + 0.1 * len(c_[2])))
            chosen.append(best)
            covered |= best[2]
        log("car frames:", sorted(covered))
        if V8:
            log("low-pass frames per vehicle:", [sorted(c_[2] & W) for c_ in chosen[:3]])
        log(f"cars: {len(covered)}/{len(beats)} beat frames with a vehicle in shot")
        kinds = [("sedan", (0.85, 0.85, 0.84)), ("pickup", (0.45, 0.04, 0.03)), ("bus", (0.82, 0.78, 0.66)),
                 ("hatch", (0.5, 0.05, 0.04)), ("sedan", (0.06, 0.065, 0.07)), ("hatch", (0.55, 0.56, 0.58)), ("sedan", (0.2, 0.21, 0.23))]
        if V8:
            kinds = [("hatch", (0.2, 0.045, 0.035)), ("pickup", (0.06, 0.1, 0.16)), ("sedan", (0.6, 0.6, 0.58)), ("bus", (0.55, 0.52, 0.45)),
                     ("sedan", (0.05, 0.052, 0.055)), ("hatch", (0.4, 0.41, 0.42)), ("sedan", (0.17, 0.175, 0.18))]  # everyday road paint, not toy colours
        for k, ((side, s0, _), (kind, col)) in enumerate(zip(chosen, kinds)):
            o, wheels, wr, L = vehicle(f"car{k}", kind, col)
            for f in range(1, LEN + 1, 3):
                s = s0 + (v * f if side < 0 else -v * f)
                p_, d = at(s, side)
                if side > 0:
                    d = -d
                o.location = p_
                o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
                for w in wheels:
                    w.rotation_euler.y = -v * f / wr
                    w.keyframe_insert("rotation_euler", index=1, frame=f)
            set_interp(o, "LINEAR")
            for w in wheels:
                set_interp(w, "LINEAR")

    def add_people(grow=None, fade=None):
        """Townspeople at work, after the Calakmul 'painted pyramid' murals (Carrasco Vargas et al. 2009): a small
        market in the main plaza, porters with loads on a forehead strap, walkers on the plazas and the causeway,
        ballplayers, people filling jars at the reservoir, people by the house hearths. MakeHuman bodies posed and
        dressed by make_people.py (--set maya). With --people still nobody walks, turns or drifts: buyers stand at the
        stalls, others in twos and threes where the walkers' routes ran, a loaded porter waits at the reservoir, and the
        ballplayers crouch ready with the ball on the floor between them. --people walk keeps those places, gives everyone
        a looping action of their own (baked as shape keys), and sends walkers and porters through the gaps. grow: (f0, f1) frames over which they rise with the buildings."""
        with bpy.data.libraries.load(str(ASSETS / ("maya_people_move.blend" if args.people == "walk" else "maya_people.blend"))) as (src, dst):
            dst.objects = list(src.objects)
        P = {o.name: o for o in dst.objects}
        prng = random.Random(23)

        def prop_cloth(name, col):
            m, nt, out = new_mat(name)
            b = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.9)
            b.inputs["Base Color"].default_value = (*col, 1)
            b.inputs["Sheen Weight"].default_value = 0.3
            nt.links.new(b.outputs[0], out.inputs["Surface"])
            return m
        pcoll = bpy.data.collections.new("people")
        scene.collection.children.link(pcoll)
        scene.frame_set(LEN)  # buildings risen, ground levelled
        solid = [o for o in BUILDINGS + [bpy.data.objects.get("plan_ground")] if o is not None]
        keep = {o.name: o.hide_viewport for o in scene.objects}
        for o in scene.objects:
            o.hide_viewport = o not in solid
        dg = bpy.context.evaluated_depsgraph_get()

        def ground(x, y, what=False):
            hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, Vector((x, y, 400.0)), Vector((0, 0, -1)))
            z = loc.z if hit else grid_sample(H_day, x, y)
            return (z, ob.name if hit else "") if what else z

        from bpy_extras.object_utils import world_to_camera_view
        cam_ = scene.camera
        views = {}

        def seen(x, y, z, frames, dmax=110.0, m=0.06):
            """Inside the frame (with a margin) and within dmax of the camera on any of these frames."""
            for f in frames:
                if f not in views:
                    scene.frame_set(f)
                    views[f] = (cam_.matrix_world.copy(), cam_.data.lens)
                mw, lens = views[f]
                cam_.matrix_world, cam_.data.lens = mw, lens
                p_ = Vector((x, y, z + 0.8))
                c_ = world_to_camera_view(scene, cam_, p_)
                if m < c_.x < 1 - m and m < c_.y < 1 - m and 0 < c_.z < dmax:
                    return True
            return False

        def pick(cands, n, gap, centre=None, radius=1e9):
            out = []
            for c_ in cands:
                if centre and (c_[0] - centre[0]) ** 2 + (c_[1] - centre[1]) ** 2 > radius ** 2:
                    continue
                if all((c_[0] - o_[0]) ** 2 + (c_[1] - o_[1]) ** 2 > gap ** 2 for o_ in out):
                    out.append(c_)
                if len(out) >= n:
                    break
            return out

        def roofy(x, y):
            """On a roof, a wall top or up the temple: more than a house platform above the terrain."""
            return ground(x, y) - grid_sample(H_day, x, y) > 4.2

        def flat(x, y, r=0.35, tol=0.12):  # level enough to stand on (not a stair, a wall top or a building edge)
            zs = [ground(x + dx, y + dy) for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))]
            return max(zs) - min(zs) < tol and not roofy(x, y), zs[0]

        CLOTHS = [None, None, None] + [prop_cloth(n_, c_) for n_, c_ in (("cloth_cream", (0.66, 0.6, 0.47)), ("cloth_tan", (0.45, 0.36, 0.24)),
                  ("cloth_ochre", (0.55, 0.36, 0.1)), ("cloth_red", (0.42, 0.09, 0.05)), ("cloth_blue", (0.13, 0.26, 0.36)), ("cloth_brown", (0.3, 0.2, 0.12)))]

        def dress(o, cloth):
            """Re-dye the undyed linen of one figure (an object-level material, so the shared body is untouched)."""
            if cloth is None:
                return
            for i_, sl in enumerate(o.material_slots):
                if sl.material and sl.material.name.startswith("linen"):
                    sl.link = "OBJECT"
                    sl.material = cloth

        def put(name, x, y, z, yaw, cloth="random"):
            if WALK:  # each with a mesh, and so a moment in the loop, of their own
                name = re.sub(r"^porter(\d)_\d$", r"porterstand\1", re.sub(r"^ball(\d)_(\d)$", lambda m_: f"ball{2 * int(m_[1]) + int(m_[2])}", name))
            o = link(bpy.data.objects.new(name, P[name].data.copy() if WALK else P[name].data), pcoll)
            if WALK:
                key, me_ = o.data.shape_keys, o.data
                f0_ = -prng.uniform(0, me_["frames"])
                for f, v_ in ((f0_, me_["t0"]), (f0_ + me_["frames"], me_["t1"])):
                    key.eval_time = v_
                    key.keyframe_insert("eval_time", frame=f)
                set_interp(key, "LINEAR")
                for fc in fcurves(key):
                    fc.modifiers.new("CYCLES")
            o.location, o.rotation_euler.z = (x, y, z), yaw
            if V8:
                dress(o, prng.choice(CLOTHS) if cloth == "random" else cloth)
            return o

        WALK = args.people == "walk"
        STILL = args.people == "still" or WALK  # the same places; with walk, the walkers are added at the end
        stood = []  # where the frozen figures stand, so no two share a spot

        def still(name, x, y, yaw, sway=0.04, tol=0.12):
            ok, z = flat(x, y, tol=tol)
            if not ok:
                return None
            if STILL and any(math.hypot(x - a_, y - b_) < 0.75 for a_, b_ in stood):
                return None
            o = put(name, x, y, z, yaw)
            if STILL:
                stood.append((x, y))
                return o
            ph = prng.uniform(0, 6.3)
            for f in range(1, LEN + 1, 40):  # a slight shift of weight now and then
                o.rotation_euler.z = yaw + sway * math.sin(f / 70 + ph)
                o.keyframe_insert("rotation_euler", index=2, frame=f)
            return o

        def face(x, y, tx, ty):
            """The yaw that turns a figure at (x, y) toward (tx, ty); figures face +y."""
            return math.atan2(ty - y, tx - x) - math.pi / 2

        TALK = [("stander1", "stander0"), ("stander4", "stander7"), ("stander8", "stander2"), ("stander3", "stander6"), ("stander4", "porter0_1"), ("stander1", "porter3_1"), ("stander8", "porter1_1")]

        def group(x, y, n=2, names=None, tol=0.12):
            """Two or three people standing in conversation round (x, y), each turned to the middle."""
            a0 = prng.uniform(0, math.tau)
            who = list(names or prng.choice(TALK))
            if len(who) < n:
                who.append(prng.choice(["stander0", "stander7", "stander9", "porter4_1"]))
            at_ = [(x + 0.62 * math.cos(a), y + 0.62 * math.sin(a)) for a in (a0 + k * math.tau / n + prng.uniform(-0.2, 0.2) for k in range(n))]
            if not all(flat(*q, tol=tol)[0] and all(math.hypot(q[0] - a_, q[1] - b_) >= 0.75 for a_, b_ in stood) for q in at_):
                return False  # all of them or nobody: no one left talking to the air
            for k, (gx, gy) in enumerate(at_):
                still(who[k], gx, gy, face(gx, gy, x, y) + prng.uniform(-0.2, 0.2), tol=tol)
            return True

        def walker(body, pts, s0, speed=1.3 / FPS, stride=1.5):
            """One figure along a polyline, four poses per stride (step, pass, other step, pass), each its own object
            shown in turn. A walker that reaches the end turns round."""
            P2 = [Vector((x, y)) for x, y in pts]
            seg = [(P2[i + 1] - P2[i]).length for i in range(len(P2) - 1)]
            tot = sum(seg)
            phases = [f"{body}_{i}" for i in range(4)]
            if any(roofy(*(Vector(pts[i_]).lerp(Vector(pts[i_ + 1]), t_))) for i_ in range(len(pts) - 1) for t_ in np.linspace(0, 1, 25)):
                return []  # a route over a roof or up the temple: nobody walks there
            cl_ = prng.choice(CLOTHS)
            obs = [put(n, *pts[0], 0, 0, cloth=cl_) for n in phases]
            last = None
            for f in range(1, LEN + 1, 2):
                s = (s0 + speed * f) % (2 * tot)
                back = s > tot
                s = 2 * tot - s if back else s
                i, acc = 0, 0.0
                while i < len(seg) - 1 and acc + seg[i] < s:
                    acc += seg[i]
                    i += 1
                d = (P2[i + 1] - P2[i]).normalized() * (-1 if back else 1)
                q = P2[i].lerp(P2[i + 1], (s - acc) / seg[i])
                z = ground(q.x, q.y)
                yaw = math.atan2(d.y, d.x) - math.pi / 2  # figures face +y
                ph = int((speed * f) / (stride / 4)) % 4
                for k, o in enumerate(obs):
                    o.location = (q.x, q.y, z)
                    o.rotation_euler.z = yaw
                    o.keyframe_insert("location", frame=f)
                    o.keyframe_insert("rotation_euler", index=2, frame=f)
                    if ph != last:
                        o.hide_render = o.hide_viewport = k != ph
                        o.keyframe_insert("hide_render", frame=f)
                        o.keyframe_insert("hide_viewport", frame=f)
                last = ph
            for o in obs:
                set_interp(o, "LINEAR")
                for fc in fcurves(o):
                    if fc.data_path.startswith("hide"):
                        for kp in fc.keyframe_points:
                            kp.interpolation = "CONSTANT"
            return obs

        def prop_mat(name, col, rough=0.8):
            m, nt, out = new_mat(name)
            b = node(nt, "ShaderNodeBsdfPrincipled", Roughness=rough)
            b.inputs["Base Color"].default_value = (*col, 1)
            nz = node(nt, "ShaderNodeTexNoise", Scale=30.0, Detail=6.0)
            bp = node(nt, "ShaderNodeBump", Strength=0.3, Distance=0.01)
            nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs[0], b.inputs["Normal"])
            nt.links.new(b.outputs[0], out.inputs["Surface"])
            return m
        M_POT, M_MAT, M_MAIZE, M_AWN = (prop_mat("pot", (0.42, 0.2, 0.1)), prop_mat("mat", (0.55, 0.43, 0.24), 0.9),
                                        prop_mat("maize_cobs", (0.72, 0.52, 0.12), 0.7), prop_mat("awning", (0.8, 0.75, 0.62), 0.9))
        props = MB()

        round_ = {"pot": [], "basket": [], "vessel": []}  # (x, y, z, size): turned shapes, instanced below

        def pot(x, y, z, r=0.22, h=0.32):
            round_["pot"].append((x, y, z, r / 0.22, h / 0.32))

        def stall(x, y, yaw, awning, seller=None, vessels=False):
            ok, z = flat(x, y, 1.0)
            if not ok:
                return False
            c, s_ = math.cos(yaw), math.sin(yaw)
            props.box(x, y, z, 1.6, 1.2, 0.02, mi=1, ang=yaw)  # a mat
            for k in range(prng.randint(2, 4)):  # pots and baskets of maize on it
                ox, oy = prng.uniform(-0.6, 0.6), prng.uniform(-0.35, 0.35)
                px_, py_ = x + c * ox - s_ * oy, y + s_ * ox + c * oy
                if vessels and k == 0:  # tall cylinder vessels standing in a basket
                    round_["basket"].append((px_, py_, z + 0.02, 1.0, 0.6))
                    for vx, vy in ((-0.08, -0.06), (0.09, -0.05), (0.0, 0.09), (0.12, 0.08)):
                        round_["vessel"].append((px_ + vx, py_ + vy, z + 0.06, 1.0, 1.0))
                elif k % 2:
                    pot(px_, py_, z + 0.02)
                else:
                    round_["basket"].append((px_, py_, z + 0.02, 1.0, 1.0))
            if awning and V8:  # a low palm-thatch shade on four sturdy poles, a little uneven
                hs_ = []
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    ax, ay = x + c * sx * 1.1 - s_ * sy * 0.9, y + s_ * sx * 1.1 + c * sy * 0.9
                    h_ = 2.05 + prng.uniform(-0.12, 0.12)
                    hs_.append(h_)
                    props.box(ax, ay, z, 0.11, 0.11, h_, mi=5, ang=yaw + prng.uniform(-0.3, 0.3))
                props.roof(x, y, z + min(hs_) - 0.05, 2.7 + prng.uniform(-0.15, 0.15), 2.3 + prng.uniform(-0.1, 0.1), 0.45, mi=4, ang=yaw + prng.uniform(-0.06, 0.06))
            elif awning:  # a cloth on four poles
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    ax, ay = x + c * sx * 1.1 - s_ * sy * 0.9, y + s_ * sx * 1.1 + c * sy * 0.9
                    props.box(ax, ay, z, 0.06, 0.06, 2.1 + 0.15 * sy, mi=1)
                props.box(x, y, z + 2.15, 2.4, 2.0, 0.03, mi=3, ang=yaw)
            sp = put(seller or prng.choice(["seller0", "seller1", "seller2", "seller3"]), x - s_ * 0.85, y + c * 0.85, z, yaw + math.pi)  # behind the mat, facing out
            return True

        # ---- the market: on the open plaza in front of the temple stair (the south arm), between the camera and the
        # temple, so the nearest stalls and people are the closest things to the lens on the temple beat
        MKT = (1,) if CLIP == "thumb" else (180, 210, 240)  # camera frames the market is laid out for
        cands = []
        X_, Y_ = (((124.0, 142.0), (-40.0, -6.0)) if args.aspect == "h" else ((114.0, 142.0), (-44.0, -6.0))) if CLIP == "thumb" else ((114.0, 142.0), (-44.0, -6.0))  # thumb: the whole plaza in its frame
        for xx in np.arange(*X_, 1.2):
            for yy in np.arange(*Y_, 1.2):
                z_, ob_ = ground(xx, yy, True)
                if ob_ == "plan_ground" and flat(xx, yy, 0.9)[0] and seen(xx, yy, z_, MKT, 90, 0.12 if CLIP == "thumb" else 0.03):
                    cands.append((float(xx), float(yy)))
        prng.shuffle(cands)
        log(len(cands), "market spots in view")
        cam_xy = [(views[f][0].translation.x, views[f][0].translation.y) for f in MKT]
        near = lambda c_: min((c_[0] - q[0]) ** 2 + (c_[1] - q[1]) ** 2 for q in cam_xy)
        cands.sort(key=near)  # nearest the camera first
        n_st = 0
        sellers = ["seller4", "pourer0", "seller0", "pourer1", "seller1", "seller3", "seller2", "seller5"]
        spots = pick(cands, 14, 4.0)
        yaws = []
        for k, (x, y) in enumerate(spots):
            yaws.append(prng.choice((0.0, math.pi / 2, math.pi, -math.pi / 2)) + prng.uniform(-0.2, 0.2))
            ok_ = stall(x, y, yaws[-1], awning=k % 3 == 1, seller=sellers[k % len(sellers)], vessels=k in (0, 5))
            n_st += ok_
        taken = list(spots)
        crowd = [c_ for c_ in cands if all((c_[0] - t_[0]) ** 2 + (c_[1] - t_[1]) ** 2 > 2.2 ** 2 for t_ in taken)]
        buyers = ["drinker0", "drinker1"] + [f"stander{i}" for i in range(10)]
        if STILL:  # buyers stand at the front of a mat, turned to the seller; the rest talk in twos and threes
            lone = ["stander3", "stander4", "stander0", "stander5", "stander1", "stander7", "stander8", "porter0_1", "stander2"]
            for k, ((x, y), w_) in enumerate(zip(spots, yaws)):
                for j in range(1 + (k % 3 == 0)):
                    ox, oy = (-0.45, 0.45)[j] if k % 3 == 0 else prng.uniform(-0.3, 0.3), -1.5 - prng.uniform(0, 0.25)
                    bx_, by_ = x + math.cos(w_) * ox - math.sin(w_) * oy, y + math.sin(w_) * ox + math.cos(w_) * oy
                    still(lone[(2 * k + j) % len(lone)], bx_, by_, w_ + 0.35 * ox + prng.uniform(-0.15, 0.15))
            free = [c_ for c_ in crowd if all(math.hypot(c_[0] - a_, c_[1] - b_) > 2.0 for a_, b_ in stood)]
            for j, (x, y) in enumerate(pick(free, 7, 3.4)):
                group(x, y, 3 if j % 3 == 2 else 2, names=TALK[j % len(TALK)])
        for j, (x, y) in enumerate([] if STILL else pick(crowd, 26, 1.7)):  # buyers standing about, some drinking from bowls
            still(buyers[j % len(buyers)], x + prng.uniform(-0.4, 0.4), y + prng.uniform(-0.4, 0.4), prng.uniform(0, 6.3))
        # ---- walkers and porters: through the market's foreground, across the plaza, the causeway, the E-group court
        routes = [([(104, -46), (150, -38)], 2, True), ([(150, -28), (108, -44)], 2, True), ([(121, -50), (133, -10)], 1, True),
                  ([px2w(830, 270), px2w(1000, 300)], 2, False), ([px2w(440, 322), px2w(585, 318)], 6, False), ([px2w(470, 314), px2w(560, 326)], 3, False),
                  ([px2w(1290, 300), px2w(1355, 360)], 3, False), ([px2w(1270, 380), px2w(1360, 350)], 2, False), ([px2w(1000, 320), px2w(1290, 330)], 3, False),
                  ([px2w(700, 420), px2w(890, 480)], 2, False), ([px2w(400, 520), px2w(560, 430)], 2, False)]
        walkers_ = [f"walker{b}" for b in range(8)]
        porters_ = [f"porter{b}" for b in range(5)]
        nw = 0
        if STILL:  # nobody walks: small groups stand where the routes ran
            for r_, n_, porter in routes[3:]:  # the market has its own crowd
                for k in range(max(1, n_ // 2)):
                    t_ = (k + prng.uniform(0.35, 0.65)) / max(1, n_ // 2)
                    q_ = Vector(r_[0]).lerp(Vector(r_[1]), t_)
                    any(group(q_.x + prng.uniform(-4, 4) * (i_ > 0), q_.y + prng.uniform(-4, 4) * (i_ > 0), 3 if k % 2 else 2, tol=0.2) for i_ in range(12))
            go_, routes = routes, []
        for r_, n_, porter in routes:
            L = sum((Vector(r_[i + 1]) - Vector(r_[i])).length for i in range(len(r_) - 1))
            for k in range(n_):
                walker(porters_[nw % 5] if porter or k % 3 == 2 else walkers_[nw % 8], r_, L * (k + prng.uniform(0.1, 0.9)) * 2 / n_)
                nw += 1
        # ---- ballplayers and onlookers
        bx, by = px2w(917, 568)
        bz = ground(bx, by)
        players = [("ball0_0", -1.3, 5.0, math.pi - 1.1), ("ball1_0", 1.9, 2.6, math.pi + 0.9), ("ball0_1", 1.2, -6.5, 0.15), ("ball1_1", -1.6, -9.8, -0.2)]
        if STILL:  # two against two, all crouched and ready before play, the ball on the floor between them
            players = [(nm, ox, oy, face(ox, oy, 0.1, -0.8) + tw) for nm, ox, oy, tw in
                       (("ball0_1", -1.5, 4.4, 0.12), ("ball1_1", 1.7, 3.3, -0.1), ("ball1_1", -1.4, -5.6, 0.1), ("ball0_1", 1.5, -6.6, -0.12))]
        for k, (nm, ox, oy, yaw) in enumerate(players):  # v8: a hip strike, a turn, two crouched and ready; a slight sway of weight
            o1 = put(nm, bx + ox, by + oy, bz, yaw, cloth=None)
            if STILL:
                continue
            for f in range(1, LEN + 1, 6):
                o1.location.x = bx + ox + 0.25 * math.sin(f / 19 + k)
                o1.keyframe_insert("location", index=0, frame=f)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(bx, by, bz + 0.5))
        ball = bpy.context.object
        ball.name = "ball"
        ball.data.materials.append(prop_mat("rubber", (0.04, 0.035, 0.03), 0.5))
        STRIKE = [(338, (bx + 0.3, by - 5.0, bz + 1.9)), (350, (bx - 0.5, by + 1.5, bz + 1.5)), (358, (bx - 0.95, by + 4.4, bz + 0.95)),
                  (362, (bx - 0.85, by + 4.0, bz + 1.1)), (376, (bx - 0.3, by - 3.0, bz + 2.0)), (392, (bx, by - 8.0, bz + 0.25))]
        if STILL:
            ball.location = (bx + 0.1, by - 0.8, bz + 0.13)
            STRIKE = []
        for f in range(1, 1 if STILL else LEN + 1, 3):  # back and forth down the alley, bouncing off hips and the floor
            if STRIKE[0][0] - 3 < f < STRIKE[-1][0] + 3:
                continue
            t = (f % 60) / 60
            leg = (f // 60) % 2
            y0_, y1_ = (by + 7.5, by - 8.0) if leg == 0 else (by - 8.0, by + 7.5)
            ball.location = (bx + 0.4 * math.sin(f / 17), lerp(y0_, y1_, t), bz + 0.15 + 2.2 * abs(math.sin(t * math.pi * 2)) * (1 - 0.3 * t))
            ball.keyframe_insert("location", frame=f)
        for f, loc in STRIKE:  # at the hold: struck off the lunging player's hip, at hip-to-chest height
            ball.location = loc
            ball.keyframe_insert("location", frame=f)
        set_interp(ball, "LINEAR")
        watchers = ["onlook0", "onlook1", "seller2", "onlook2", "stander1", "seller4", "stander4", "onlook0"]
        for k in range(10):  # onlookers at the open ends of the alley and along its edges
            end = 1 if k % 2 else -1
            ox, oy = (prng.uniform(-3.8, 3.8), -prng.uniform(17.5, 20.5)) if k < 6 else (end * 3.6, prng.uniform(-14, 4))  # the far end zone
            if V8 and k < len(watchers):
                still(watchers[k], bx + ox, by + oy, math.atan2(-oy, -ox) - math.pi / 2)
            else:
                still(prng.choice(["stander0", "stander1", "stander3", "stander4", "drinker1"]), bx + ox, by + oy, math.atan2(-oy, -ox) - math.pi / 2)
        # ---- the reservoir edge: filling jars, carrying them away
        (rx, ry) = px2w(396, 560)
        wl = bpy.data.objects["reservoir"].data.vertices[0].co.z
        shore = []  # the east bank, below the reservoir beat's camera: near enough to read (~100-150 px tall)
        c470 = views[470][0].translation if 470 in views else None
        seen(0, 0, 0, (470,))
        c470 = views[470][0].translation
        for xx in np.arange(-112.0, -84.0, 0.6):
            for yy in np.arange(-80.0, -36.0, 0.6):
                g_ = ground(xx, yy)
                d_ = math.hypot(xx - c470.x, yy - c470.y)
                if wl + 0.12 < g_ < wl + 2.6 and 11.0 < d_ < 22.0 and seen(xx, yy, g_, (430, 470, 510), 30, 0.08):
                    shore.append((float(xx), float(yy), g_ - wl))
        shore.sort(key=lambda q: q[2])  # the water's edge first
        log("shore points:", len(shore), "water at", round(wl, 2))
        near_ = lambda q: (q[0] - c470.x) ** 2 + (q[1] - c470.y) ** 2
        edge_ = pick(sorted([q[:2] for q in shore if q[2] < 0.9], key=near_), 5, 2.0)
        bank_ = pick(sorted([q[:2] for q in shore if q[2] > 1.0], key=near_), 4, 2.5)
        fillers = ["stander0", "stander3", "stander6" if STILL else "pourer0", "stander7", "stander2" if STILL else "drinker1", "stander9"]
        for j, (xx, yy) in enumerate(edge_):  # at the water's edge, jars beside them
            still(fillers[j], xx, yy, math.atan2(-80 - yy, -113 - xx) - math.pi / 2 + prng.uniform(-0.5, 0.5), tol=0.3)
            pot(xx - 0.6, yy + 0.3, ground(xx - 0.6, yy + 0.3), 0.18, 0.4)
            pot(xx - 0.3, yy - 0.5, ground(xx - 0.3, yy - 0.5), 0.15, 0.34)
        if V8:  # a few low shrubs and stones on the bank around them
            sh_ = [o_ for o_ in bpy.data.objects if o_.name.startswith(("cs0", "cs1", "cs2"))]
            st_m = bpy.data.materials.get("dam_stone")
            for j in range(26):
                xx, yy = prng.uniform(-104, -84), prng.uniform(-75, -40)
                if math.hypot(xx - c470.x, yy - c470.y) < 6 or any(math.hypot(xx - a_, yy - b_) < 2.5 for a_, b_ in edge_ + bank_):
                    continue
                g_ = ground(xx, yy)
                if g_ < wl + 0.3:
                    continue
                if j % 3 == 0 or not sh_:
                    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(xx, yy, g_ - 0.05))
                    st = bpy.context.object
                    k_ = prng.uniform(0.15, 0.45)
                    st.scale = (k_ * prng.uniform(0.9, 1.6), k_ * prng.uniform(0.8, 1.3), k_ * 0.6)
                    st.rotation_euler.z = prng.uniform(0, 6.3)
                    if st_m:
                        st.data.materials.append(st_m)
                    for c__ in list(st.users_collection):
                        c__.objects.unlink(st)
                    pcoll.objects.link(st)
                else:
                    o_ = link(bpy.data.objects.new("bank_shrub", sh_[j % len(sh_)].data), pcoll)
                    k_ = prng.uniform(0.35, 0.7)
                    o_.location, o_.scale, o_.rotation_euler.z = (xx, yy, g_ - 0.1), (k_, k_, k_ * 0.8), prng.uniform(0, 6.3)
        for j, (xx, yy) in enumerate(bank_):  # porters carrying full jars up the bank (on the back, by the forehead strap)
            if STILL:  # loaded and waiting, or standing with a friend
                if j < 1:
                    still("porter2_1", xx, yy, face(xx, yy, *(edge_[j] if edge_ else (xx, yy + 1))) + 0.5, tol=0.4)
                elif j == 2:
                    group(xx, yy, 2, names=("stander4", "stander0"), tol=0.4)
                continue
            walker(["porter1", "porter2", "porter1", "porter2"][j], [(xx - 3.0, yy - 2.0), (xx + 6.0, yy + 4.0)], 3.0 * j)
        # ---- at the houses: people by the hearth, pots and a woodpile
        houses = [f_ for f_ in FEATS if f_[0] == "solid" and f_[4] < 16]
        for k, (_, u, v, *_r) in enumerate(houses[:: max(1, len(houses) // 24)][:24]):
            x, y = px2w(u, v)
            x, y = x + prng.uniform(-6, 6), y + prng.uniform(-6, 6)
            ok, z = flat(x, y, 0.8)
            if not ok:
                continue
            pot(x + 1.2, y + 0.4, z)
            pot(x + 1.5, y - 0.3, z, 0.16, 0.26)
            for j in range(5):  # stacked firewood
                props.box(x - 1.6, y + 0.8 + j * 0.0, z + j * 0.12, 1.2, 0.5 - j * 0.06, 0.11, mi=1, ang=0.3)
            if k % 2 == 0:
                still(prng.choice(["seller0", "seller1", "seller3"]), x + 0.9, y - 1.1, prng.uniform(0, 6.3))
            if k % 3 == 0:
                still(prng.choice(["stander1", "stander2", "stander4"]), x - 0.5, y - 1.8, prng.uniform(0, 6.3))
        if WALK:
            blocks = [(x, y, 1.45) for x, y in spots] + [(x, y, 0.45) for x, y in stood] + [(q[0], q[1], 0.45) for l_ in round_.values() for q in l_]
            blocks += [(t.pos.x, t.pos.y, 1.0) for t in globals().get("trees", []) if in_city(t.pos.x, t.pos.y)]
            tracks, OFF = [], 0.35
            free_ = {}

            def clear(x, y, z0):
                """The ground height if a walker coming from height z0 fits here, else None."""
                k_ = (round(x * 5), round(y * 5))
                if k_ not in free_:
                    ok_, z_ = flat(x, y, 0.4, 0.2)
                    free_[k_] = z_ if ok_ and all(math.hypot(x - a_, y - b_) > r_ + OFF for a_, b_, r_ in blocks) else None
                z_ = free_[k_]
                return z_ if z_ is not None and (z0 is None or abs(z_ - z0) < 0.12) else None

            def plan(a, b, length):
                """A path from near a toward b and back, steered round what stands in the way in curves no tighter than
                2.8 m: (x, y, heading) every 0.1 m, or None if it runs into a corner."""
                x, y = a
                goal, h, turn_ = Vector(b), math.atan2(b[1] - a[1], b[0] - a[0]), 0.0
                z = clear(x, y, None)
                if z is None:
                    return None
                out = [(x, y, h)]
                while len(out) * 0.1 < length:
                    if (goal - Vector((x, y))).length < 3.0:
                        goal = Vector(a) if goal == Vector(b) else Vector(b)
                    best = None
                    for c_ in np.linspace(-0.36, 0.36, 13):
                        px_, py_, ph_, pz_, far = x, y, h, z, 0.0
                        while far < 4.5:
                            ph_ += c_ * 0.3 * (far < 2.4)
                            px_, py_ = px_ + 0.3 * math.cos(ph_), py_ + 0.3 * math.sin(ph_)
                            q_ = clear(px_, py_, pz_)
                            if q_ is None:
                                break
                            pz_, far = q_, far + 0.3
                        off_ = abs((math.atan2(goal.y - py_, goal.x - px_) - ph_ + math.pi) % math.tau - math.pi)
                        sc = min(far, 4.5) * 2.0 - 0.7 * off_ - 1.2 * abs(c_ - turn_) - 0.4 * abs(c_)
                        if best is None or sc > best[0]:
                            best = (sc, c_, far)
                    if best[2] < 0.9:
                        return None
                    for _ in range(3):
                        turn_ += max(-0.06, min(0.06, best[1] - turn_))  # into and out of a curve gradually
                        h += turn_ * 0.1
                        x, y = x + 0.1 * math.cos(h), y + 0.1 * math.sin(h)
                        z_ = clear(x, y, z)
                        if z_ is None:
                            return None
                        z = z_
                        out.append((x, y, h))
                return out

            def send(body, r_, tries=150):
                me_ = P[body].data
                v_ = me_["stride"] / me_["frames"]  # exactly the ground one stride covers
                for _ in range(tries):
                    a, b = (Vector(r_[0]), Vector(r_[1])) if prng.random() < 0.5 else (Vector(r_[1]), Vector(r_[0]))
                    side = (b - a).normalized().orthogonal() * prng.uniform(-3.0, 3.0)
                    st_ = a.lerp(b, prng.uniform(0.0, 0.85)) + side
                    path = plan(tuple(st_), tuple(b + side), v_ * LEN + 0.5)
                    if path is None:
                        continue
                    at_ = [path[min(len(path) - 1, int(v_ * f / 0.1))][:2] for f in range(0, LEN + 1, 4)]
                    if all(min(math.hypot(p_[0] - q_[0], p_[1] - q_[1]) for p_, q_ in zip(at_, t_)) > 1.0 for t_ in tracks):
                        break
                else:
                    return None
                tracks.append(at_)
                zs_ = np.array([ground(q_[0], q_[1]) for q_ in path])
                zs_ = np.convolve(np.pad(zs_, 4, mode="edge"), np.ones(9) / 9, mode="valid")
                o = put(body, 0, 0, 0, 0)
                o.name = f"go_{o.name}"
                s_ = np.arange(LEN + 1) * v_ / 0.1
                co_ = [np.interp(s_, np.arange(len(path)), c_) for c_ in ([q_[0] for q_ in path], [q_[1] for q_ in path], zs_, np.unwrap([q_[2] for q_ in path]) - math.pi / 2)]
                for f in range(1, LEN + 1, 3 if LEN > 1 else 1):
                    o.location, o.rotation_euler.z = [c_[f] for c_ in co_[:3]], co_[3][f]
                    o.keyframe_insert("location", frame=f)
                    o.keyframe_insert("rotation_euler", index=2, frame=f)
                set_interp(o, "LINEAR")
                return o
            for (r_, n_, porter), more in zip(go_, (2, 2, 2) + (0,) * 20):
                for k in range(n_ + more):
                    nw += send(porters_[nw % 5] if (porter and k < n_) or k % 3 == 2 else walkers_[nw % 8], r_) is not None
        def turned(name, prof, mats, segs=20):
            vs, fs = [], []
            n = len(prof)
            for k in range(segs):
                a = k / segs * math.tau
                vs += [(r * math.cos(a), r * math.sin(a), z) for r, z, _ in prof]
            for k in range(segs):
                for q in range(n - 1):
                    a0, a1 = k * n + q, ((k + 1) % segs) * n + q
                    fs.append((a0, a1, a1 + 1, a0 + 1))
            me = bpy.data.meshes.new(name)
            me.from_pydata(vs, [], fs)
            for mm in mats:
                me.materials.append(mm)
            me.polygons.foreach_set("material_index", [prof[i % n][2] if (i % n) < n - 1 else 0 for i in range(len(fs))])
            for p_ in me.polygons:
                p_.use_smooth = True
            return me
        meshes = {"pot": turned("pot", [(0.001, 0.0, 0), (0.15, 0.01, 0), (0.26, 0.14, 0), (0.24, 0.26, 0), (0.13, 0.32, 0), (0.12, 0.36, 0), (0.09, 0.35, 0), (0.001, 0.2, 0)], [M_POT]),
                  "vessel": turned("vessel", [(0.001, 0.0, 0), (0.06, 0.0, 0), (0.065, 0.24, 0), (0.07, 0.26, 0), (0.055, 0.26, 0), (0.05, 0.05, 0)], [M_POT]),
                  "basket": turned("basket", [(0.001, 0.0, 0), (0.2, 0.0, 0), (0.26, 0.17, 0), (0.24, 0.19, 1), (0.16, 0.27, 1), (0.001, 0.29, 1)], [M_MAT, M_MAIZE])}
        for kind, lst in round_.items():
            for j, (x, y, z, sr, sh) in enumerate(lst):
                o = link(bpy.data.objects.new(f"{kind}{j}", meshes[kind]), pcoll)
                o.location, o.scale, o.rotation_euler.z = (x, y, z), (sr, sr, sh), prng.uniform(0, 6.3)
        po = props.obj("people_props", [M_POT, M_MAT, M_MAIZE, M_AWN, M_THATCH, M_WOOD], bevel=0.02)
        po.users_collection[0].objects.unlink(po)
        pcoll.objects.link(po)
        for o in scene.objects:
            if o.name in keep:
                o.hide_viewport = keep[o.name]
        if CLIP == "thumb":  # keep the headline areas clear: only figures the thumbnail shows whole, where no text sits
            scene.frame_set(1)
            lo_y, lo_x = (0.26, 0.04) if args.aspect == "v" else (0.05, 0.5)
            for o in list(pcoll.objects):
                c_ = world_to_camera_view(scene, cam_, o.matrix_world.translation)
                if o.type == "MESH" and o.data.get("frames") is not None and (c_.y < lo_y or not lo_x < c_.x < 0.97):
                    bpy.data.objects.remove(o)
        log(len(pcoll.objects), "people objects,", n_st, "stalls,", nw, "walkers")
        if STILL:
            assert not any(fc.data_path in ("location", "rotation_euler") for o in list(pcoll.objects) + [ball] if not o.name.startswith("go_") for fc in fcurves(o)), "a still figure is keyed to move"
        if fade:  # appear only once the buildings stand: every material of theirs fades in from transparent
            fobs = list(pcoll.objects) + [o_ for o_ in (bpy.data.objects.get("people_props"), bpy.data.objects.get("ball")) if o_]
            copies = {}
            for o in fobs:
                for sl in o.material_slots:
                    m0 = sl.material
                    if m0 is None:
                        continue
                    if m0 not in copies:
                        m1 = m0.copy()  # a copy, so the buildings sharing thatch or wood never fade
                        nt_ = m1.node_tree
                        out_ = next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL")
                        if out_.inputs["Surface"].links:
                            src_ = out_.inputs["Surface"].links[0].from_socket
                            val = nt_.nodes.new("ShaderNodeValue")
                            for f, a_ in ((1, 0.0), (fade[0], 0.0), (fade[1], 1.0)):
                                val.outputs[0].default_value = a_
                                val.outputs[0].keyframe_insert("default_value", frame=f)
                            tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent")
                            mx_ = nt_.nodes.new("ShaderNodeMixShader")
                            nt_.links.new(val.outputs[0], mx_.inputs[0])
                            nt_.links.new(tr_.outputs[0], mx_.inputs[1])
                            nt_.links.new(src_, mx_.inputs[2])
                            nt_.links.new(mx_.outputs[0], out_.inputs["Surface"])
                            set_interp(nt_, "LINEAR")
                        copies[m0] = m1
                    sl.material = copies[m0]
            for o in fobs:  # and out of every render until the fade starts (walkers keep their own step toggles)
                ad_ = o.animation_data
                if ad_ and ad_.action and any(fc.data_path == "hide_render" for fc in fcurves(o)):
                    continue
                for f, h_ in ((1, True), (fade[0] - 1, True), (fade[0], False)):
                    o.hide_render = h_
                    o.keyframe_insert("hide_render", frame=f)
        if grow:  # rise with the buildings in the reveal
            for o in list(pcoll.objects):
                for f, s in ((1, 0.001), (grow[0], 0.001), (grow[1], 1.0)):
                    o.scale = (1, 1, s)
                    o.keyframe_insert("scale", frame=f)

    FIELDS = [(1180, 640, 1330, 760), (1350, 700, 1480, 850), (60, 700, 200, 830), (1500, 920, 1640, 1040), (240, 1010, 390, 1110)]

    # ---- the scene for this state
    PW, PH = GW * GS, GH * GS
    ex0, ex1, ey0, ey1 = GX0 - 300, GX0 + PW + 300, GY1 - PH - 300, GY1 + 300
    CX, CY = GX0 + PW / 2, GY1 - PH / 2

    def in_city(x, y):
        return ((x - CX) / (PW / 2 + 30)) ** 2 + ((y - CY) / (PH / 2 + 30)) ** 2 < 1.0

    def city_keys(pz):
        """City clip: slow holds on each feature, ~20-frame moves between them (Blender frames = clip frame + 1)."""
        (bx, by), (dx, dy), (ex, ey) = px2w(917, 568), px2w(396, 560), px2w(1320, 322)

        def orbit(cx, cy, r, z, a0, a1, tz, f0, f1, n=3):  # a slow arc of a few metres round (cx, cy)
            return [(round(f0 + (f1 - f0) * k / (n - 1)),
                     (cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / (n - 1))), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / (n - 1))), z),
                     (cx, cy, tz)) for k in range(n)]
        # clip-local frames (VO v6b, 737 frames); each structure is held nearly still for 2 s or more
        keys = [(1, (-35, -85, 58), (110, 14, pz + 2)), (148, (-75, -300, 200), (120, -10, pz))]  # from the reveal's last pose, easing out over the whole city
        (tx, ty), (wx, wy), (qx, qy) = px2w(890, 340), px2w(394, 290), px2w(662, 383)
        if V8:  # lower and closer at each stop, so the townspeople read
            g = lambda x, y: grid_sample(H_day, x, y)
            keys += orbit(127.0, 18.0, 70, g(126, -50) + 9, -101.0, -82.0, g(126, 0) + 5, 172, 238)  # the market in front of the temple stair
            keys += [(251, (150, -38, pz + 85), (-62, 24, pz)),  # high and east: the big compound in front, the causeway, the west compound beyond
                     (301, (138, -48, pz + 78), (-48, 18, pz))]
            keys += [(332, (129.3, -75.5, g(bx, by) + 2.7), (bx - 0.3, by - 10, g(bx, by) + 1.3)),  # low at the north end, the players filling the alley
                     (393, (128.6, -76.3, g(bx, by) + 2.5), (bx - 0.2, by - 11, g(bx, by) + 1.3))]
            wl_ = g(-121, -87.4) + 3.3
            keys += [(405, (-89.0, -42.0, max(g(-89, -42), wl_) + 2.4), (-119, -82, wl_ + 1.2)),  # low on the east bank: the jar-fillers, the water and the dam behind
                     (517, (-90.0, -44.0, max(g(-90, -44), wl_) + 2.2), (-120, -83, wl_ + 1.2))]
            keys += orbit(ex, ey, 80, g(ex, ey) + 36, -126.0, -98.0, g(ex, ey) + 2, 539, 702, n=4)
        else:
            keys += orbit(tx, ty, 68, 40, -150.0, -125.0, pz + 8, 172, 242)  # central temple, from the south-west ("temple pyramids" ~172)
            keys += [(264, (40, -95, 62), (wx, wy, pz)), (308, (-5, -85, 56), (qx, qy, pz))]  # from the west compound along the causeway to the big one
            keys += [(332, (126, -38, 40), (bx, by - 4, pz - 2)), (392, (124, -45, 38), (bx, by - 6, pz - 2))]  # ballcourt, down its alley: a 2 s hold ("a ballcourt" ~335)
            keys += [(418, (-72, -150, 34), (dx - 8, dy + 34, pz - 6)), (516, (-80, -152, 32), (dx - 12, dy + 36, pz - 6))]  # reservoir behind the dam (~398)
            keys += orbit(ex, ey, 125, 82, -128.0, -96.0, pz + 2, 546, 702, n=4)  # E-group: west pyramid facing the long east platform
        keys += [(LEN, (180, -330, 250), (150, -40, pz))]  # ease up and wider, toward the named clip's orbit
        return keys

    def smooth_path(path, sp=4.0, sd=4.0):
        """v8: Gaussian-smooth the positions and look directions frame to frame, so the turns between stops spread
        into the holds on either side instead of whipping round in a few frames. Frame 1 (the reveal's last pose) and
        the last frame (the named clip's first) are pinned."""
        P_ = np.array([tuple(q) for _, q, _ in path])
        T_ = np.array([tuple(t) for _, _, t in path])
        D_ = T_ - P_
        L_ = np.linalg.norm(D_, axis=1)
        U_ = D_ / L_[:, None]

        def g(a, sg):
            r = int(3 * sg)
            k = np.exp(-0.5 * (np.arange(-r, r + 1) / sg) ** 2)
            k /= k.sum()
            pad = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
            return np.stack([np.convolve(pad[:, c], k, mode="valid") for c in range(a.shape[1])], 1)
        Ps, Us, Ls = g(P_, sp), g(U_, sd), g(L_[:, None], sd)[:, 0]
        Us /= np.linalg.norm(Us, axis=1)[:, None]
        n_ = len(path)
        w = np.clip(np.minimum(np.arange(n_), n_ - 1 - np.arange(n_)) / 12.0, 0, 1)[:, None]  # pin both ends
        Pf = P_ * (1 - w) + Ps * w
        Uf = U_ * (1 - w) + Us * w
        Uf /= np.linalg.norm(Uf, axis=1)[:, None]
        Lf = L_ * (1 - w[:, 0]) + Ls * w[:, 0]
        return [(f, Vector(Pf[i]), Vector(Pf[i] + Uf[i] * Lf[i])) for i, (f, _, _) in enumerate(path)]

    def eased_path(keys):
        """Per-frame (position, target): smoothstep between keys, so every key is a gentle stop, never a whip."""
        out = []
        for f in range(1, LEN + 1):
            i = next((j for j in range(len(keys) - 1) if keys[j][0] <= f <= keys[j + 1][0]), len(keys) - 2)
            (f0, p0, t0), (f1, p1, t1) = keys[i], keys[i + 1]
            u = min(1.0, max(0.0, (f - f0) / (f1 - f0)))
            u = u * u * (3 - 2 * u)
            p_ = Vector(p0).lerp(Vector(p1), u)
            d_ = (Vector(p1).xy - Vector(p0).xy).length
            if V8 and d_ > 60:  # long moves between low stops arc up and over the buildings
                p_.z += min(45.0, 0.25 * d_) * math.sin(math.pi * u)
            out.append((f, p_, Vector(t0).lerp(Vector(t1), u)))
        return out

    ROAD, CLEARINGS = [], []
    if CLIP == "named" and STATE == "ruin":
        # A generic modern two-lane road about 3 km south of the centre (placement illustrative), low mounds right
        # beside it, and farm clearings near a town edge.
        ctrl = [Vector((-1500, -3080, 0)), Vector((-600, -2990, 0)), Vector((250, -2960, 0)), Vector((1100, -3010, 0)), Vector((2500, -2950, 0))]
        for i in range(len(ctrl) - 1):
            p0, p1, p2, p3 = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, len(ctrl) - 1)]
            for k in range(60):
                t = k / 60
                ROAD.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        ROAD.append(ctrl[-1])
        ROAD_MOUNDS = [(150, -2932, 9, 2.6), (182, -2926, 12, 3.4), (214, -2935, 7, 1.8), (238, -2986, 8, 2.2), (262, -2990, 11, 3.0), (120, -2990, 7, 1.6)]
        CLEARINGS = [(330, -2900, 38), (420, -2885, 30), (520, -2905, 34), (380, -3040, 32), (480, -3055, 28), (600, -2895, 26),
                     (190, -2945, 30), (240, -2992, 26), (680, -3030, 40), (760, -2915, 34), (840, -3040, 30)]
    if CLIP == "hook":
        CLEARINGS = [(*px2w(1273, 310), 6.5)]  # weathered stone showing on the E-group mound

    ROAD_XY = np.array([(q.x, q.y) for q in ROAD], np.float32) if ROAD else None

    def road_dist(x, y):
        return float(np.sqrt(((ROAD_XY - (x, y)) ** 2).sum(1)).min())

    def road_far(trees_, pad=9.0):  # drop trees on the road (vectorised: the drift's forest is large)
        if not ROAD:
            return trees_
        txy = np.array([(t.pos.x, t.pos.y) for t in trees_], np.float32)
        keep = np.ones(len(trees_), bool)
        for i0 in range(0, len(ROAD_XY), 40):
            seg = ROAD_XY[i0:i0 + 41]
            keep &= np.sqrt(((txy[:, None, :] - seg[None, :, :]) ** 2).sum(-1)).min(1) > pad + np.array([t.r * 0.5 for t in trees_])
        return [t for t, k in zip(trees_, keep) if k]

    fcm = far_canopy_material()
    # named, today: modelled forest runs south under the closing drift (camera ends near y -1800 looking to y -4100)
    BAND = (min(ex0 - 600, -1700), max(ex1 + 600, 2700), -9000, ey0 - 300) if CLIP == "named" and STATE == "ruin" else None
    hole = (BAND[0] + 40, BAND[1] - 40, BAND[2] + 40, ey1 + 260) if BAND else (ex0 - 260, ex1 + 260, ey0 - 260, ey1 + 260)
    fc = grid_mesh("far_canopy", -6000, 6000, min(-6000, BAND[2] - 500) if BAND else -6000, 6000, 30.0, z_off=17.0, hole=hole)
    fc.data.materials.append(fcm)
    fc2 = grid_mesh("far_canopy2", -150000, 150000, -150000, 150000, 1000.0, z_off=17.0, hole=(-5500, 5500, (BAND[2] - 400) if BAND else -5500, 5500))
    fc2.location.z = 3.0
    fc2.data.materials.append(fcm)
    day_mat = city_ground_material()
    trees = []
    if CLIP != "reveal":
        g_in = plan_mesh("plan_ground", H_now)
        g_in.data.materials.append(day_mat if STATE == "day" else ground_material())
        g_out = grid_mesh("outer_ground", -2500, 2800, -2300, 2000, 8.0, hole=(GX0 + 16, GX0 + PW - 16, GY1 - PH + 16, GY1 - 16))
        g_out.location.z = -0.4
        g_out.data.materials.append(g_in.data.materials[0])
        fx0, fx1, fy0, fy1 = ex0 - 300, ex1 + 300, ey0 - 300, ey1 + 300
        trees = place_forest(fx0, fx1, fy0, fy1, 9.5, clear=CLEARINGS)
        if STATE == "day":
            busy = blur((Hs > 0).astype(np.float32), 6) + plaza

            def open_ground(x, y):
                u, v = int(x / SPX + PU), int(PV - y / SPX)
                return 0 <= u < IW and 0 <= v < IH and busy[v, u] < 0.05

            mons = [px2w(*m_) for m_ in MONUMENTS]

            def grove(x, y):  # clustered groves: dense where a slow noise runs high
                n_ = noise.noise(Vector((x * 0.012, y * 0.012, 7.3)), noise_basis="PERLIN_NEW")
                return 0.75 if n_ > 0.12 else 0.04

            trees = [t for t in trees if not in_city(t.pos.x, t.pos.y) or (rng.random() < grove(t.pos.x, t.pos.y) and open_ground(t.pos.x, t.pos.y)
                                                                         and min((t.pos.x - mx_) ** 2 + (t.pos.y - my_) ** 2 for mx_, my_ in mons) > 60 ** 2)]
            for t in trees:
                if in_city(t.pos.x, t.pos.y):
                    t.scl = tuple(c * 1.25 for c in t.scl)
                    t.top = t.pos.z + (t.top - t.pos.z) * 1.25
            if CLIP == "city":  # nothing right in front of the lens (no trees, no shadows thrown across the foreground)
                path = np.array([(q.x, q.y) for _, q, _ in eased_path(city_keys(0.0))[::4]], np.float32)
                txy = np.array([(t.pos.x, t.pos.y) for t in trees], np.float32)
                near = np.sqrt(((txy[:, None, :] - path[None, :, :]) ** 2).sum(-1)).min(1)
                trees = [t for t, d_ in zip(trees, near) if d_ > 75]
        if CLIP == "thumb":
            trees = [t for t in trees if (t.pos.x + 100) ** 2 + (t.pos.y + 90) ** 2 > 70 ** 2]
        for t in trees:  # scrubby growth on the rubble of the mounds: smaller trees
            rr = math.hypot(t.pos.x, t.pos.y)
            if rr < 18:
                k = lerp(0.45, 1.0, smooth((rr - 5) / 13))
                t.scl = tuple(c * k for c in t.scl)
                t.top = t.pos.z + (t.top - t.pos.z) * k
        if ROAD:
            trees = road_far(trees)
        if STATE == "ruin" and not ROAD:
            under = grid_mesh("under_canopy", fx0, fx1, fy0, fy1, 10.0, z_off=9.0, hole=(-34, 34, -34, 34))  # not over the big mound
            under.data.materials.append(fcm)
        if BAND:
            trees += road_far(place_forest(*BAND, 11.0, clear=CLEARINGS + [(x_, y_, r_ * 1.6) for x_, y_, r_, _ in ROAD_MOUNDS]))
            trees += place_forest(BAND[0], fx0, BAND[3], ey1 + 300, 11.0) + place_forest(fx1, BAND[1], BAND[3], ey1 + 300, 11.0)  # flanks
            RG = (-1600, 2700, -3300, -2700)  # open ground under the road strip, its mounds and clearings
            band_under = grid_mesh("band_under", *BAND, 20.0, z_off=8.0, hole=RG)  # fills gaps between crowns
            band_under.data.materials.append(fcm)
            rg = grid_mesh("road_ground", *RG, 5.0)
            rg.location.z = -0.3
            rg.data.materials.append(day_mat if V8 else g_in.data.materials[0])  # v8: grass and worn earth, untiled
            if V8:  # dry, worn patches and a footworn track along the verge, so the ground is not a flat carpet
                wv = []
                for vt in rg.data.vertices:
                    co_ = rg.matrix_world @ vt.co
                    w_ = 0.55 + 0.5 * noise.noise(Vector((co_.x * 0.03, co_.y * 0.03, 3.1)))
                    dq = road_dist(co_.x, co_.y)
                    if 12.0 < dq < 14.5:
                        w_ = max(w_, 0.95)
                    wv.append(float(w_))
                rg.data.attributes.new("worn", "FLOAT", "POINT").data.foreach_set("value", wv)
            for k, (mx, my, mr, mh) in enumerate(ROAD_MOUNDS):  # low, grassed-over mounds right beside the road
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(mx, my, ground_z(mx, my) - 0.4))
                mo = bpy.context.object
                mo.name = f"road_mound{k}"
                mo.scale = (mr, mr * 0.8, mh)
                mo.rotation_euler.z = k * 0.7
                bpy.ops.object.shade_smooth()
                mo.data.materials.append(day_mat if V8 else g_in.data.materials[0])
            hm = bpy.data.materials.new("house")
            hm.use_nodes = True
            hb = next(n for n in hm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            hb.inputs["Base Color"].default_value = (0.62, 0.58, 0.5, 1)
            hb.inputs["Roughness"].default_value = 0.9
            rm = bpy.data.materials.new("tin_roof")
            rm.use_nodes = True
            rb = next(n for n in rm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            rb.inputs["Base Color"].default_value = (0.45, 0.47, 0.48, 1)
            rb.inputs["Metallic"].default_value = 0.6
            rb.inputs["Roughness"].default_value = 0.45
            hr = np.random.default_rng(5)
            for k in range(16):  # the town edge: simple modern houses along the road's east stretch
                hx = 900 + k * 38 + hr.uniform(-8, 8)
                hy = -2968 + (1 if k % 2 else -1) * hr.uniform(18, 30)
                w_, d_ = hr.uniform(6, 10), hr.uniform(7, 12)
                hz = ground_z(hx, hy)
                bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, hz + 1.5))
                ho = bpy.context.object
                ho.scale = (w_, d_, 3.0)
                ho.rotation_euler.z = hr.uniform(-0.15, 0.15)
                ho.data.materials.append(hm)
                bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, hz + 3.1))
                ro = bpy.context.object
                ro.scale = (w_ + 0.8, d_ + 0.8, 0.2)
                ro.rotation_euler.z = ho.rotation_euler.z
                ro.data.materials.append(rm)
        log(len(trees), "trees")
        instancer("forest", trees, protos_coll)
    if STATE == "day" and CLIP not in ("reveal",):
        build_city_day()
        maize(FIELDS)
        ground_cover()
        if CLIP in ("city", "named"):
            add_life()
    if CLIP == "named" and STATE == "ruin":
        # Imagined cities (generic shapes, not real sites): white outlines that draw on one after another over the
        # forest during the closing drift, in the hook's line style. NAMED_CITY_BEATS = clip frames each one starts.
        crng = np.random.default_rng(11)

        def cam_at(f):  # the drift's camera and look target, linear between its keys (760 and LEN)
            t = min(1.0, max(0.0, (f - 760) / (LEN - 760)))
            return Vector((lerp(500, 560, t), lerp(-3150, -3900, t))), Vector((lerp(600, 680, t), lerp(-5600, -6400, t)))

        def city_lines(cx, cy, sc):
            L = []
            def rect(x, y, w, d, z):
                return [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z), (x - w / 2, y - d / 2, z)]
            groups = [(0.0, 0.0)] + [(crng.uniform(-1, 1) * 110 * sc, crng.uniform(-1, 1) * 110 * sc) for _ in range(crng.integers(1, 3))]
            for gi, (gx, gy) in enumerate(groups):
                x, y = cx + gx, cy + gy
                z0 = ground_z(x, y) + 28.0  # just above the canopy
                b, tiers = (crng.uniform(40, 55) if gi == 0 else crng.uniform(22, 32)) * sc, int(crng.integers(3, 6))
                h = b * 0.75
                ws = [lerp(b, b * 0.3, i / tiers) for i in range(tiers + 1)]
                for i, w in enumerate(ws):
                    L.append(rect(x, y, w, w, z0 + h * i / tiers))
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    L.append([(x + sx * w / 2, y + sy * w / 2, z0 + h * i / tiers) for i, w in enumerate(ws)])
                for _ in range(int(crng.integers(1, 3))):  # plazas and platforms round the pyramid
                    a = crng.uniform(0, 6.28)
                    r = b * crng.uniform(1.2, 2.0)
                    L.append(rect(x + math.cos(a) * r, y + math.sin(a) * r, b * crng.uniform(0.9, 1.8), b * crng.uniform(0.6, 1.2), z0))
            for (ax, ay), (bx_, by_) in zip(groups, groups[1:]):  # causeways between the groups
                L.append([(cx + ax, cy + ay, ground_z(cx + ax, cy + ay) + 28.0), (cx + bx_, cy + by_, ground_z(cx + bx_, cy + by_) + 28.0)])
            return L

        placed = []
        for k, fb in enumerate(NAMED_CITY_BEATS):
            c, tg = cam_at(max(fb + 30, 790))
            d0 = (tg - c).normalized()
            for _try in range(60):  # spread out: none on top of another
                ang = math.radians(crng.uniform(-15, 15))
                d = Vector((d0.x * math.cos(ang) - d0.y * math.sin(ang), d0.x * math.sin(ang) + d0.y * math.cos(ang)))
                dist = crng.uniform(900, 2200) if k < 8 else crng.uniform(800, 3000)
                p_ = c + d * dist
                if all((p_ - q).length > 0.3 * dist for q in placed):
                    break
            placed.append(p_)
            cu = bpy.data.curves.new(f"lost_city{k}", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = dist * 0.0005  # about the same on-screen weight near and far
            for line in city_lines(p_.x, p_.y, dist / 1200):
                sp = cu.splines.new("POLY")
                sp.points.add(len(line) - 1)
                for i_, q in enumerate(line):
                    sp.points[i_].co = (*q, 1)
            for f, val in [(fb, 0.0), (fb + 30, 1.0)]:  # draws on over about 1 s
                cu.bevel_factor_end = val
                cu.keyframe_insert("bevel_factor_end", frame=f)
            m, nt, out = new_mat(f"lost_glow{k}")
            em = node(nt, "ShaderNodeEmission", Color=(1.0, 0.86, 0.6, 1))
            sv = nt.nodes.new("ShaderNodeValue")
            for f, val in [(1, 0.0), (fb, 0.0), (fb + 12, 6.0), (fb + 45, 2.2)]:  # then stays faintly lit
                sv.outputs[0].default_value = val
                sv.outputs[0].keyframe_insert("default_value", frame=f)
            set_interp(nt, "LINEAR")
            nt.links.new(sv.outputs[0], em.inputs["Strength"])
            nt.links.new(em.outputs[0], out.inputs["Surface"])
            cu.materials.append(m)
            o = link(bpy.data.objects.new(f"lost_city{k}", cu))
            o.visible_shadow = False
            o.visible_diffuse = False
            o.visible_glossy = False

    if ROAD:
        vs, fs = [], []
        for i, q in enumerate(ROAD):
            d = (ROAD[min(i + 1, len(ROAD) - 1)] - ROAD[max(i - 1, 0)]).normalized()
            nrm = Vector((-d.y, d.x, 0))
            zc_ = ground_z(q.x, q.y)
            for s in (-5.2, 5.2):
                vs.append((q.x + nrm.x * s, q.y + nrm.y * s, max(zc_, ground_z(q.x + nrm.x * s, q.y + nrm.y * s)) + 0.35))
            if i:
                a = 2 * (i - 1)
                fs.append((a, a + 1, a + 3, a + 2))
        me = bpy.data.meshes.new("road")
        me.from_pydata(vs, [], fs)
        uv = me.uv_layers.new()
        acc = [0.0]
        for i in range(1, len(ROAD)):
            acc.append(acc[-1] + (ROAD[i] - ROAD[i - 1]).length)
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uv.data[li].uv = (vi % 2, acc[vi // 2] / 10.4)  # v in road widths
        m, nt, out = new_mat("asphalt")
        uvn = nt.nodes.new("ShaderNodeUVMap")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uvn.outputs[0], sep.inputs[0])
        off = math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", sep.outputs["X"], 0.5))
        centre = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", off, 0.012), math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "DIVIDE", sep.outputs["Y"], 0.9)), 0.4))
        edge = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", off, 0.452), math_node(nt, "LESS_THAN", off, 0.468))
        nz = node(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=4.0)
        tco = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tco.outputs["Object"], nz.inputs["Vector"])
        cm = nt.nodes.new("ShaderNodeMix")
        cm.data_type = "RGBA"
        cm.inputs["A"].default_value = (0.045, 0.045, 0.045, 1)
        cm.inputs["B"].default_value = (0.09, 0.088, 0.085, 1)
        nt.links.new(nz.outputs["Fac"], cm.inputs["Factor"])
        cm2 = nt.nodes.new("ShaderNodeMix")
        cm2.data_type = "RGBA"
        nt.links.new(cm.outputs["Result"], cm2.inputs["A"])
        cm2.inputs["B"].default_value = (0.75, 0.6, 0.12, 1)
        nt.links.new(centre, cm2.inputs["Factor"])
        cm3 = nt.nodes.new("ShaderNodeMix")
        cm3.data_type = "RGBA"
        nt.links.new(cm2.outputs["Result"], cm3.inputs["A"])
        cm3.inputs["B"].default_value = (0.8, 0.8, 0.78, 1)
        nt.links.new(edge, cm3.inputs["Factor"])
        bs = node(nt, "ShaderNodeBsdfPrincipled", Roughness=0.75)
        nt.links.new(cm3.outputs["Result"], bs.inputs["Base Color"])
        nt.links.new(bs.outputs[0], out.inputs["Surface"])
        me.materials.append(m)
        link(bpy.data.objects.new("road", me))
        if V8:  # gravel shoulders, then a grass verge with roadside scrub; the mounds overgrown with grass, shrubs, saplings
            vs, fs = [], []
            RF = [ROAD[j].lerp(ROAD[j + 1], k_ / 6) for j in range(len(ROAD) - 1) for k_ in range(6)] + [ROAD[-1]]  # ~2.5 m steps, for a ragged edge
            rag = np.convolve(np.random.default_rng(29).uniform(-1, 1, (2, len(RF) + 4)).ravel(), np.array([1, 2, 3, 2, 1]) / 9, "same")  # smooth wobble
            for i, q in enumerate(RF):
                d = (RF[min(i + 1, len(RF) - 1)] - RF[max(i - 1, 0)]).normalized()
                nrm = Vector((-d.y, d.x, 0))
                for s_ in (-7.6, -6.0, -5.15, 5.15, 6.0, 7.6):  # road edge, gravel, then down into the grass: no vertical side
                    sg = math.copysign(1, s_)
                    if abs(s_) > 7:  # a ragged outer edge, grass creeping in
                        s_ = sg * (7.3 + 1.3 * rag[i + (len(RF) + 4) * (sg > 0)])
                    edge_z = max(ground_z(q.x, q.y), ground_z(q.x + nrm.x * 5.2 * sg, q.y + nrm.y * 5.2 * sg)) + 0.35
                    if abs(s_) > 6.5:
                        zz = ground_z(q.x + nrm.x * s_, q.y + nrm.y * s_) - 0.08
                    else:
                        zz = edge_z - (0.14 if abs(s_) > 5.5 else 0.02)
                    vs.append((q.x + nrm.x * s_, q.y + nrm.y * s_, zz))
                if i:
                    a = 6 * (i - 1)
                    fs += [(a, a + 1, a + 7, a + 6), (a + 1, a + 2, a + 8, a + 7), (a + 3, a + 4, a + 10, a + 9), (a + 4, a + 5, a + 11, a + 10)]
            sme = bpy.data.meshes.new("shoulders")
            sme.from_pydata(vs, [], fs)
            gm = scan_mat("gravel", "sandy_gravel_02", 1.4, (0.75, 0.74, 0.72), 0.5, dirt=0.4)
            gb = next(n_ for n_ in gm.node_tree.nodes if n_.type == "BSDF_PRINCIPLED")
            if gb.inputs["Base Color"].links:  # grey-tan, not the scan's orange
                src_ = gb.inputs["Base Color"].links[0].from_socket
                hs = node(gm.node_tree, "ShaderNodeHueSaturation", Saturation=0.5)
                gm.node_tree.links.new(src_, hs.inputs["Color"])
                gm.node_tree.links.new(hs.outputs[0], gb.inputs["Base Color"])
            sme.materials.append(gm)
            link(bpy.data.objects.new("shoulders", sme))
            sprot = [append_object("shrub_02", nm) for nm in ("shrub_02_a_LOD1", "shrub_02_b_LOD1", "shrub_02_c_LOD1")]
            for o_ in sprot:
                o_.location = (0, 0, -1000)
            hr2 = np.random.default_rng(17)

            def plant(src, x, y, z, sc_):
                o_ = link(bpy.data.objects.new("scrub", src.data))
                o_.location, o_.rotation_euler.z = (x, y, z), hr2.uniform(0, 6.3)
                o_.scale = (sc_, sc_, sc_ * hr2.uniform(0.8, 1.2))
            for i in range(0, len(ROAD), 2):  # scrub along both verges
                q = ROAD[i]
                if not (-600 < q.x < 1400):
                    continue
                d = (ROAD[min(i + 1, len(ROAD) - 1)] - ROAD[max(i - 1, 0)]).normalized()
                nrm = Vector((-d.y, d.x, 0))
                for sd in (-1, 1):
                    if hr2.random() < 0.55:
                        off = sd * hr2.uniform(8.5, 16)
                        x, y = q.x + nrm.x * off + hr2.uniform(-2, 2), q.y + nrm.y * off + hr2.uniform(-2, 2)
                        plant(sprot[hr2.integers(3)], x, y, ground_z(x, y) - 0.2, hr2.uniform(0.8, 1.6))
            for (mx, my, mr, mh) in ROAD_MOUNDS:  # shrubs and saplings on the mounds
                for _ in range(int(mr * 2.2)):
                    a, rr = hr2.uniform(0, 6.3), mr * math.sqrt(hr2.uniform(0, 0.8))
                    x, y = mx + rr * math.cos(a), my + rr * 0.8 * math.sin(a)
                    zt = ground_z(mx, my) - 0.4 + mh * math.sqrt(max(0.0, 1 - (rr / mr) ** 2)) - 0.1
                    if hr2.random() < 0.3:
                        o_ = link(bpy.data.objects.new("sapling", PROTOS[3].data))
                        o_.location, o_.rotation_euler.z = (x, y, zt - 0.2), hr2.uniform(0, 6.3)
                        k_ = hr2.uniform(3.5, 6.0) / PROTOS[3].dimensions.z
                        o_.scale = (k_, k_, k_)
                    else:
                        plant(sprot[hr2.integers(3)], x, y, zt, hr2.uniform(0.7, 1.3))
        fl = []
        for cx, cy, r in CLEARINGS:
            u0, v0 = cx / SPX + PU - r / SPX * 0.6, PV - cy / SPX - r / SPX * 0.5
            fl.append((u0, v0, u0 + r / SPX * 1.2, v0 + r / SPX))
        if not V8:  # v8: the rows read as wire fencing from the road; the clearings stay as open ground
            maize(fl, irregular=True)

    # ---- per-clip light, camera and extras
    def cam_keys(keys):
        """Catmull-Rom through (frame, position, target) keys, keyed on every frame."""
        fr = [k[0] for k in keys]
        for f in range(1, LEN + 1):
            i = next((j for j in range(len(keys) - 1) if fr[j] <= f <= fr[j + 1]), len(keys) - 2)
            t = min(1.0, max(0.0, (f - fr[i]) / (fr[i + 1] - fr[i])))
            res = []
            for c in (1, 2):
                p0, p1, p2, p3 = (Vector(keys[max(i - 1, 0)][c]), Vector(keys[i][c]), Vector(keys[i + 1][c]), Vector(keys[min(i + 2, len(keys) - 1)][c]))
                res.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            key_cam(cam, f, res[0], res[1])
            cam_data.dof.focus_distance = (res[1] - res[0]).length
            cam_data.dof.keyframe_insert("focus_distance", frame=f)
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = 8.0  # light: frames stay sharp, only very close foreground softens

    pz = grid_sample(H_day, 0, 0)  # the foot of the large pyramid
    if CLIP == "hook":
        world_and_light(sun_az=95, sun_el=5, haze=0.0005, energy=5.0, color=(1.0, 0.62, 0.42), sky_cols=((1.0, 0.72, 0.55), (0.45, 0.5, 0.68)), haze_col=(1.0, 0.88, 0.8))
        tops = sorted(t.top for t in trees)
        zc = tops[len(tops) // 2]
        for i, (dz, op, sc) in enumerate([(-1.0, 0.6, 0.004), (3.0, 0.45, 0.006), (8.0, 0.25, 0.01)]):
            mist_layer(f"mist{i}", zc + dz, (3000, 3000, 0, 0), op, sc)
        hx, hy = px2w(1273, 310)  # the E-group's west mound, which the scan really shows
        gz = grid_sample(H_ruin, hx, hy)
        ptop = gz + 30.0  # framing reference: camera and outline sit as they did in the first cut (08a9c0f)
        mb = MB()  # what shows of the temple on the mound today: broken stone walls and rubble
        for (ox, oy, w, d, h, a) in [(0, 2.4, 6.5, 1.0, 6.2, 0.0), (0, -2.4, 4.0, 1.0, 4.6, 0.0), (-3.0, 0, 1.0, 5.8, 5.4, 0.0),
                                     (3.0, 1.4, 1.0, 2.8, 5.9, 0.0), (1.2, -2.6, 2.0, 1.0, 2.4, 0.4)]:
            mb.box(hx + ox, hy + oy, gz - 1.0, w, d, h + 1.0, ang=a)
        mb.box(hx - 0.6, hy + 0.9, gz + 4.6, 5.2, 2.0, 0.6)  # a fallen roof slab still resting on the walls
        for k in range(18):
            a = rng.uniform(0, 6.3)
            r = rng.uniform(3.5, 7.5)
            zz = grid_sample(H_ruin, hx + math.cos(a) * r, hy + math.sin(a) * r)
            mb.box(hx + math.cos(a) * r, hy + math.sin(a) * r, zz - 0.6, rng.uniform(0.8, 2.2), rng.uniform(0.6, 1.4), rng.uniform(0.6, 1.4), ang=a)
        cam_keys([(1, (hx - 340, hy - 40, zc + 30), (hx, hy, ptop - 4)), (270, (hx - 220, hy - 26, zc + 24), (hx, hy, ptop - 4)), (LEN, (hx - 125, hy - 14, zc + 18), (hx, hy, ptop - 3))])
        cam_data.lens = 35
        ghost = stepped_pyramid("pyr", 1273, 310, 34.0, 11.0, 22.0, 6)  # only its outline is used
        ghost.hide_render = True
        if args.overlay:
            # The glowing trace of the pyramid's shape, rendered alone; the edit screens it over the hook.
            cu = bpy.data.curves.new("outline", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = 0.12
            for line in OUTLINES:
                sp = cu.splines.new("POLY")
                sp.points.add(len(line) - 1)
                for i_, q in enumerate(line):
                    sp.points[i_].co = (*q, 1)
            m, nt, out = new_mat("glow")
            em = node(nt, "ShaderNodeEmission", Color=(1.0, 0.86, 0.6, 1))
            sv = nt.nodes.new("ShaderNodeValue")
            for f, val in [(1, 0), (279, 0), (300, 6), (350, 6), (400, 0)]:
                sv.outputs[0].default_value = val
                sv.outputs[0].keyframe_insert("default_value", frame=f)
            set_interp(nt, "LINEAR")
            nt.links.new(sv.outputs[0], em.inputs["Strength"])
            nt.links.new(em.outputs[0], out.inputs["Surface"])
            cu.materials.append(m)
            ol = link(bpy.data.objects.new("outline", cu))
            ol.location.z = (ptop + 9.3) - max(q[2] for line in OUTLINES for q in line)  # temple top on the visible summit
            for f, val in [(279, 0.0), (315, 1.0)]:  # complete by 10.5 s
                cu.bevel_factor_end = val
                cu.keyframe_insert("bevel_factor_end", frame=f)
            for o in scene.objects:
                if o not in (ol, cam):
                    o.hide_render = True
            scene.render.film_transparent = True
    elif CLIP == "reveal":
        world_and_light(sun_az=120, sun_el=15 if V8 else 22, haze=0.00014 if V8 else 0.00006, energy=0.0, color=(1.0, 0.8, 0.6) if V8 else (1.0, 0.9, 0.78), cloud_sky="evening_road_01_puresky_4k.hdr")  # low, raking
        sun = bpy.data.objects["sun"].data
        for f, val in [(1, 0.0), (204, 0.0), (235, 4.5), (306, 6.0), (376, 7.0)]:
            sun.energy = val
            sun.keyframe_insert("energy", frame=f)
        set_interp(sun, "LINEAR")
        wnt = scene.world.node_tree
        mixw = next(n for n in wnt.nodes if n.type == "MIX_SHADER")
        wv = wnt.nodes.new("ShaderNodeValue")
        for f, val in [(1, 0.0), (204, 0.0), (276, 0.35), (376, 1.0)]:
            wv.outputs[0].default_value = val
            wv.outputs[0].keyframe_insert("default_value", frame=f)
        set_interp(wnt, "LINEAR")
        dim = wnt.nodes.new("ShaderNodeMixShader")
        blk = node(wnt, "ShaderNodeBackground", Color=(0.006, 0.007, 0.009, 1))
        wnt.links.new(wv.outputs[0], dim.inputs[0])
        wnt.links.new(blk.outputs[0], dim.inputs[1])
        wnt.links.new(mixw.outputs[0], dim.inputs[2])
        wnt.links.new(dim.outputs[0], next(n for n in wnt.nodes if n.type == "OUTPUT_WORLD").inputs["Surface"])
        g_in = plan_mesh("plan_ground", H_scan, H_day)
        g_in.data.materials.append(city_ground_material(reveal=True))
        sk = g_in.data.shape_keys.key_blocks["day"]
        for f, val in [(1, 0.0), (332, 0.0), (376, 1.0)]:  # nothing levelled or built before 332
            sk.value = val
            sk.keyframe_insert("value", frame=f)
        g_out = grid_mesh("outer_ground", -2500, 2800, -2300, 2000, 8.0, hole=(GX0 + 16, GX0 + PW - 16, GY1 - PH + 16, GY1 - 16))
        g_out.location.z = -0.4
        g_out.data.materials.append(day_mat)
        build_city_day()
        maize(FIELDS)
        ground_cover(show_from=366)
        for o in BUILDINGS + [bpy.data.objects["reservoir"], bpy.data.objects["maize"]]:
            f0 = 332 if o.name in ("temple", "egpyr", "altar") else 332 + int(rng.uniform(0, 32))
            o.scale = (1, 1, 0.001)
            o.keyframe_insert("scale", frame=f0)
            o.scale = (1, 1, 1)
            o.keyframe_insert("scale", frame=f0 + 34)
        # The raw dataset: grey points of the canopy (sampled from tree surfaces) and of the ground.
        # the forest around the city (unlit until the sun comes up), and the plan's own forest, as points
        allt = place_forest(ex0 - 300, ex1 + 300, ey0 - 300, ey1 + 300, 9.5)
        around = [t for t in allt if not in_city(t.pos.x, t.pos.y)]
        fo = instancer("forest", around, protos_coll)
        for f, hid in ((1, True), (235, True), (236, False)):  # shown once its points have drained away
            fo.hide_render = hid
            fo.keyframe_insert("hide_render", frame=f)
        ptrees = [t for t in allt if GX0 - 500 < t.pos.x < GX0 + PW + 500 and GY1 - PH - 500 < t.pos.y < GY1 + 500]
        cp, ch = [], []
        for t in ptrees:
            tc_ = PROTO_TRIS[t.tid]
            Mx = np.array(t.M, np.float32)
            wpos = tc_[nrng.integers(0, len(tc_), 110)] @ Mx[:3, :3].T + Mx[:3, 3]
            cp.append(wpos)
            ch.append(wpos[:, 2] - t.pos.z)
        cp, ch = np.concatenate(cp), np.concatenate(ch)
        log("dataset points", len(cp))
        m, nt, out = new_mat("dataset")
        h = nt.nodes.new("ShaderNodeAttribute")
        h.attribute_name = "h"
        em = node(nt, "ShaderNodeEmission", Color=(0.82, 0.86, 0.9, 1))
        nt.links.new(math_node(nt, "ADD", 0.45, math_node(nt, "MULTIPLY", h.outputs["Fac"], 0.03)), em.inputs["Strength"])
        lv = nt.nodes.new("ShaderNodeValue")  # drain level (m above ground): the canopy empties top-down
        for f, val in [(1, 60), (204, 60), (229, -1), (235, -3)]:  # all points gone by 236
            lv.outputs[0].default_value = val
            lv.outputs[0].keyframe_insert("default_value", frame=f)
        set_interp(nt, "LINEAR")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(math_node(nt, "LESS_THAN", h.outputs["Fac"], lv.outputs[0]), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        dso = point_cloud("dataset", cp, ch, np.zeros(len(cp)), m, [(1, 0.22), (LEN, 0.22)])
        for vis in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
            setattr(dso, vis, False)  # seen by the camera only; lights nothing
        cam_keys([(1, (-200, -300, 620), (40, -40, 0)), (204, (-100, -300, 520), (100, -40, 0)),
                  (276, (-170, -250, 210), (70, -10, pz)), (330, (-60, -205, 150), (85, 5, pz)),
                  (LEN, (-35, -85, 58), (110, 14, pz + 2))])  # oblique and descending; ends on the central temple, big compound lower left
        cam_data.lens = 30
        for f, val in [(330, 30.0), (LEN, 42.0)]:  # a slow zoom in at the end brings the temple up without leaving the compound
            cam_data.lens = val
            cam_data.keyframe_insert("lens", frame=f)
    elif CLIP == "city":
        if V8:  # mist lying between the tree lines around the city, never over it
            tops = sorted(t.top for t in trees if not in_city(t.pos.x, t.pos.y)) or [pz + 20]
            zc = tops[len(tops) // 2]
            bx0, bx1, by0, by1 = ex0 - 100, ex1 + 100, ey0 - 100, ey1 + 100
            for i, (dz, op, sc) in enumerate([(-4.0, 0.5, 0.006), (1.0, 0.35, 0.009)]):
                for j, (x0, x1, y0, y1) in enumerate([(bx0 - 4000, bx1 + 4000, by1, by1 + 4000), (bx0 - 4000, bx1 + 4000, by0 - 4000, by0),
                                                      (bx0 - 4000, bx0, by0, by1), (bx1, bx1 + 4000, by0, by1)]):
                    mist_layer(f"mist{i}_{j}", zc + dz, ((x1 - x0) / 2, (y1 - y0) / 2, (x0 + x1) / 2, (y0 + y1) / 2), op, sc)
        world_and_light(sun_az=135, sun_el=15 if V8 else 24, haze=0.00015 if V8 else 0.00008, energy=9.0 if V8 else 8.5, color=(1.0, 0.78, 0.56) if V8 else (1.0, 0.84, 0.64), sky_cols=((1.0, 0.86, 0.7), (0.34, 0.5, 0.82)), haze_col=(1.0, 0.9, 0.78), cloud_sky="evening_road_01_puresky_4k.hdr")
        for f, q, tg in (smooth_path(eased_path(city_keys(pz))) if V8 else eased_path(city_keys(pz))):
            key_cam(cam, f, q, tg)
            cam_data.dof.focus_distance = (tg - q).length
            cam_data.dof.keyframe_insert("focus_distance", frame=f)
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = 8.0
        for f, val in [(1, 42.0), (148, 28.0)]:  # opens on the reveal's last frame (42 mm), easing back to 28 mm
            cam_data.lens = val
            cam_data.keyframe_insert("lens", frame=f)
    elif CLIP == "named":
        world_and_light(sun_az=245, sun_el=9, haze=0.00006, energy=8.0, color=(1.0, 0.6, 0.32), sky_cols=((1.0, 0.68, 0.42), (0.36, 0.48, 0.76)), haze_col=(1.0, 0.82, 0.62), cloud_sky="evening_road_01_puresky_4k.hdr")
        keys = []
        for f in range(1, 70, 8):  # wide orbit of the whole city
            a = math.radians(-120 + (f - 1) * 0.45)
            keys.append((f, (150 + 520 * math.cos(a), -110 + 520 * math.sin(a), 300), (150, -110, pz)))
        gr = ground_z(200, -2960)
        keys += [(72, (150 + 520 * math.cos(math.radians(-88.05)), -110 + 520 * math.sin(math.radians(-88.05)), 300), (150, -110, pz)),
                 (110, (215, -610, 285), (760, -880, pz)),  # today: forest over the mounds, turning (by yaw) toward the south
                 (150, (175, -680, 255), (160, -1750, pz)),
                 (215, (160, -1500, 190), (170, -2700, gr)),  # crossing the forest from the centre toward the road
                 (262, (175, -2620, 120), (195, -2960, gr)),  # the road appears ("highway" at 248)
                 *([(298, (188, -2908, gr + 28), (212, -2966, gr + 1)),  # v8: low in the clearing, a mound beside the road, cars passing close
                    (365, (196, -2906, gr + 27), (222, -2967, gr + 1))] if V8 else
                   [(300, (150, -2880, 48), (200, -2955, gr))]),  # low mounds right beside the road (at 269)
                 (420, (300, -2850, 60), (420, -2960, gr)),  # farm clearings among the mounds
                 (540, (470, -2840, 80), (640, -2975, gr)),  # toward the town edge
                 (650, (480, -2950, 260), (560, -4600, gr)),  # rise over the forest ("So would scientists go?" at 548)
                 (760, (500, -3150, 600), (600, -5600, gr)),
                 (LEN, (560, -3900, 600), (680, -6400, gr))]  # slow drift; imagined cities light up across the forest
        cam_keys(keys)
        cam_data.lens = 28
    elif CLIP == "thumb":
        world_and_light(sun_az=245, sun_el=10, haze=0.0001, energy=8.0, color=(1.0, 0.6, 0.32), sky_cols=((1.0, 0.68, 0.42), (0.36, 0.48, 0.76)), haze_col=(1.0, 0.82, 0.62), cloud_sky="evening_road_01_puresky_4k.hdr")
        gq = grid_sample(H_day, 128, -20)  # the market plaza at the foot of the temple stair
        scene.render.resolution_x, scene.render.resolution_y = args.width, args.width * 9 // 16 if args.aspect == "h" else args.width * 16 // 9  # set now: people are placed by what this frame shows
        if args.aspect == "v":
            key_cam(cam, 1, (126.0, -50.0, gq + 2.5), (116, 25, gq + 16))  # low and close, as in the video's market shot
            cam_data.lens = 26
        else:
            key_cam(cam, 1, (134.0, -58.0, gq + 3.5), (100.6, 12.6, gq + 9.5))  # temple and market in the right half
            cam_data.lens = 39
    if args.motion and CLIP in ("city", "named"):
        from bpy_extras.object_utils import world_to_camera_view
        prev, rows = None, []
        for f in range(1, LEN + 1):
            scene.frame_set(f)
            m_ = cam.matrix_world.copy()
            if prev is not None:
                v_ = (m_.translation - prev.translation).length * FPS
                c_ = max(-1.0, min(1.0, m_.col[2].xyz.dot(prev.col[2].xyz)))
                rows.append((f, v_, math.degrees(math.acos(c_)) * FPS))
            prev = m_
        seg = [r for r in rows if CLIP == "city" or 262 <= r[0] <= 420]
        pv, pw = max(seg, key=lambda r: r[1]), max(seg, key=lambda r: r[2])
        log(f"MOTION peak speed {pv[1]:.0f} m/s at {pv[0]}; peak turn {pw[2]:.1f} deg/s at {pw[0]}; frames over 25 deg/s: {sum(r[2] > 25 for r in seg)}")
        log("MOTION turn by 30-frame block:", [round(max(r[2] for r in seg if b_ <= r[0] < b_ + 30)) for b_ in range(seg[0][0], seg[-1][0], 30)])
        if CLIP == "city":
            (bx_, by_), (ex_, ey_) = px2w(917, 568), px2w(1320, 322)
            TAGS = [("temple", 172, 240, [(116.6, 18.2, pz + 6)]), ("plazas", 248, 304, [(6.7, -2.4, pz + 2), (-122, 42, pz + 2)]),
                    ("ballcourt", 330, 390, [(bx_, by_, pz)]), ("reservoir", 408, 514, [(-121, -87.4, pz - 2), (-112, -60, pz - 3)]),
                    ("E-group", 536, 700, [(ex_, ey_, pz + 2)])]
            for nm_, f0_, f1_, pts_ in TAGS:
                miss = []
                for f in range(f0_, f1_ + 1):
                    scene.frame_set(f)
                    for q_ in pts_:
                        c_ = world_to_camera_view(scene, cam, Vector(q_))
                        if not (0.0 < c_.x < 1.0 and 0.0 < c_.y < 1.0 and c_.z > 0):
                            miss.append(f)
                            break
                log(f"MOTION tag {nm_} {f0_}-{f1_}: {'in view throughout' if not miss else 'out of view at ' + str(miss[:12]) + (' ...' if len(miss) > 12 else '') + f' ({len(miss)} frames)'}")
            for f in (408, 440, 470, 500, 514):
                scene.frame_set(f)
                ok_ = [0.0 < c_.x < 1.0 and 0.0 < c_.y < 1.0 and c_.z > 0 for c_ in (world_to_camera_view(scene, cam, Vector(q_)) for q_ in TAGS[3][3])]
                log(f"MOTION reservoir frame {f}: dam {'in' if ok_[0] else 'OUT'}, water {'in' if ok_[1] else 'OUT'}")
        sys.exit(0)
    if CLIP == "reveal":  # placed once the camera is keyed: they go where each beat looks
        if V8:  # v8: nobody rises out of the ground; they fade in once the buildings stand (all up by 398)
            add_people(fade=(440, 476))
        else:
            add_people(grow=(366, 398))
    elif STATE == "day" and CLIP in ("city", "named") or CLIP == "thumb":
        add_people()
    if CLIP == "named" and STATE == "ruin" and ROAD:
        add_cars()

if args.cam:
    if len(args.cam) == 1:
        scene.frame_set(int(args.cam[0]))
        held = scene.camera.matrix_world.copy()
    else:
        held = Matrix.Translation(args.cam[:3]) @ (Vector(args.cam[3:6]) - Vector(args.cam[:3])).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    lens_ = scene.camera.data.lens
    scene.camera.animation_data_clear()
    scene.camera.data.animation_data_clear()
    scene.camera.constraints.clear()
    scene.camera.parent = None
    scene.camera.matrix_world, scene.camera.data.lens = held, lens_

# ---------------------------------------------------------------- render
if args.engine == "eevee":
    scene.render.engine = "BLENDER_EEVEE"
    ee = scene.eevee
    ee.taa_render_samples = 32
    ee.use_raytracing = True
    ee.ray_tracing_method = "SCREEN"
    ee.use_fast_gi = True
    ee.use_shadows = True
    ee.shadow_ray_count = 2
    ee.shadow_step_count = 6
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = "4"
    ee.volumetric_end = 6000.0
    ee.use_volume_custom_range = True
    scene.render.use_motion_blur = True
scene.render.engine = "CYCLES" if args.engine == "cycles" else scene.render.engine
if not args.cpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == "METAL"
    scene.cycles.device = "GPU"
scene.cycles.samples = args.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.02
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.volume_bounces = 1
scene.cycles.transparent_max_bounces = 24
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.use_persistent_data = True
scene.render.resolution_x = args.width
scene.render.resolution_y = args.width * 9 // 16 if CLIP == "thumb" and args.aspect == "h" else args.width * 16 // 9
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = {"city": 0.0, "reveal": 0.0, "named": 0.45, "thumb": 0.45}.get(CLIP, 0.6)
except TypeError:
    pass
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=args.save)
log("scene built")

if args.only is not None:
    for f in args.only:
        t = time.time()
        scene.frame_set(f)
        scene.render.filepath = f"{args.out}/{f:04d}.png"
        bpy.ops.render.render(write_still=True)
        log(f"frame {f} in {time.time() - t:.1f}s")
else:
    scene.render.filepath = f"{args.out}/"
    bpy.ops.render.render(animation=True)
log("done")
