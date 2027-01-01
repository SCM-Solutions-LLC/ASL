"""Builds the two figures from the CC0 MakeHuman base mesh: an invented man (trunks, short hair) and a suited diver.
/tmp/bv/bin/python kit_src/sunken-ship-survivor/body.py <makehuman dir> <out dir>"""
import bpy, gzip, json, sys, numpy as np
MH, OUT = sys.argv[1]+"/", sys.argv[2]+"/"
def tgt(n):
    d = {}
    for l in gzip.open(MH+"t/"+n+".gz", "rt"):
        q = l.split()
        if len(q) == 4 and q[0][0].isdigit(): d[int(q[0])] = tuple(map(float, q[1:]))
    return (np.array(list(d), int), np.array(list(d.values()), float)) if d else (np.array([], int), np.zeros((0, 3)))
V, G, cur = [], {}, None
for l in open(MH+"base.obj"):
    if l.startswith("v "): V.append(tuple(map(float, l.split()[1:4])))
    elif l.startswith("g "): cur = l.split()[1]; G.setdefault(cur, [])
    elif l.startswith("f "): G[cur].append([int(p.split("/")[0])-1 for p in l.split()[1:]])
V = np.array(V)
for n, w in {"african-male-young": 1, "universal-male-young-averagemuscle-averageweight": .45, "universal-male-young-maxmuscle-averageweight": .35, "universal-male-young-averagemuscle-maxweight": .2, "prop": .4}.items():
    i, d = tgt(n); V[i] += d*w
V0 = V.copy()
blink = V.copy()
for n in ("eye-left-closure", "eye-right-closure"): i, d = tgt(n); blink[i] += d
mo = V.copy(); i, d = tgt("mouth-open-u"); mo[i] += d
S = .1                                        # decimetres -> metres; y up, facing +z
foot = V[[i for f in G["body"] for i in f]][:, 1].min()
fix = lambda P: (P-[0, foot, 0])*S
V, blink, mo = fix(V), fix(blink), fix(mo)
J = json.load(open(MH+"rig.json")); J = J.get("bones", J); W = json.load(open(MH+"w.json"))["weights"]
def joint(n): return V[sorted({i for f in G[n] for i in f})].mean(0)
def pt(q): return joint(q["cube_name"]) if q["strategy"] == "CUBE" else V[q["vertex_index"]] if q["strategy"] == "VERTEX" else V[q["vertex_indices"]].mean(0)
# keep only the bones the shots pose; everything else is folded into its nearest kept parent
keep = [n for n in J if not any(n.startswith(p) for p in ("toe", "tongue", "special", "oris", "levator", "oculi", "orbic", "temporal", "risor", "breast", "eye"))]
order = []
while len(order) < len(keep): order += [n for n in keep if n not in order and (not J[n]["parent"] or J[n]["parent"] in order)]
def up(n):
    while n not in order: n = J[n]["parent"]
    return n
bones = [{"n": n, "p": order.index(J[n]["parent"]) if J[n]["parent"] else -1, "h": [round(float(x), 5) for x in pt(J[n]["head"])], "t": [round(float(x), 5) for x in pt(J[n]["tail"])]} for n in order]
WM = np.zeros((len(V), len(order)), np.float32)
for n, q in W.items():
    if n in J:
        k = order.index(up(n))
        for i, w in q: WM[i, k] += w
eyeL, eyeR = joint("joint-l-eye"), joint("joint-r-eye"); head = joint("joint-head")
def noise(P, f, s=0):
    return (np.sin(P[:, 0]*f+s)+np.sin(P[:, 1]*f*1.13+2.1+s)+np.sin(P[:, 2]*f*.91+4.2+s))/3
def bake(name, faces, offs=None, paint=None, morphs=(), sub=1, bone=None):
    used = np.array(sorted({i for f in faces for i in f})); mp = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V[used]], [], [[mp[i] for i in f] for f in faces]); me.update()
    n = np.empty(len(used)*3); me.vertices.foreach_get("normal", n); n = n.reshape(-1, 3); base = V[used].copy()
    off = np.zeros((len(used), 3)) if offs is None else offs(base, n)
    for k, v in enumerate(base+off): me.vertices[k].co = v
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    w = WM[used] if bone is None else np.eye(len(order), dtype=np.float32)[[order.index(bone)]*len(used)]
    at = []
    chans = [w[:, k] for k in range(len(order))]+[(m[used]-V[used])[:, a] for m in morphs for a in range(3)]
    for k in range(0, len(chans), 3):      # carry weights and face shapes through the smoothing as attributes
        a = me.attributes.new(f"c{k}", "FLOAT_VECTOR", "POINT"); c = np.stack((chans[k:k+3]+[np.zeros(len(used))]*3)[:3], 1); a.data.foreach_set("vector", c.astype(np.float32).ravel())
    m = o.modifiers.new("s", "SUBSURF"); m.levels = sub; m.boundary_smooth = "PRESERVE_CORNERS"
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh(); N = len(em.vertices)
    P = np.empty(N*3); em.vertices.foreach_get("co", P); P = P.reshape(-1, 3); C = []
    for k in range(0, len(chans), 3): q = np.empty(N*3); em.attributes[f"c{k}"].data.foreach_get("vector", q); C.append(q.reshape(-1, 3))
    C = np.concatenate(C, 1)[:, :len(chans)]; nn = np.empty(N*3); em.vertices.foreach_get("normal", nn); nn = nn.reshape(-1, 3)
    em.calc_loop_triangles(); T = np.empty(len(em.loop_triangles)*3, int); em.loop_triangles.foreach_get("vertices", T)
    w = C[:, :len(order)]; top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1); tw /= tw.sum(1, keepdims=True)+1e-9
    col = paint(P, nn) if paint else np.ones((N, 3)); M = [C[:, len(order)+3*k:len(order)+3*k+3] for k in range(len(morphs))]
    if name == "man": P, M = P, M
    bpy.data.objects.remove(o); print(name, N, len(T)//3); return dict(name=name, P=P, C=col, I=top, W=tw, T=T, M=M)
hexc = lambda h: np.array([int(h[k:k+2], 16)/255 for k in (0, 2, 4)])
mix = lambda a, b, t: a*(1-t[:, None])+b*t[:, None]
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
ey = (eyeL[1]+eyeR[1])/2; ez = eyeL[2]; ex = abs(eyeL[0])
wrist = {s: joint(f"joint-{s}-hand") for s in "lr"}
def skin(P, n):
    c = np.tile(hexc("7a4c33"), (len(P), 1)); x, y, z = P.T; ax = abs(x)
    hd = y > ey-.16
    # hair: a close crop with a clean hairline; brows; lips; palms and nails a little lighter
    top = ey+.066-.02*ss(.0, .05, ax)*0; line = ey+.062-.055*ss(.045, .072, ax)
    back = z < ez-.085; hair = hd & (((y > line) & ~back) | (back & (y > ey-.055+.03*ss(ez-.13, ez-.085, z)))) & ~((ax > .078) & (y < ey+.01) & (z > ez-.13) & (z < ez-.05))
    c[hair] = hexc("1c1512")
    br = np.exp(-(((ax-ex)/.023)**4))*np.exp(-(((y-(ey+.0225-.10*(np.clip(ax-ex, 0, 1))+.0))/.0042)**4))*(z > ez-.02)*hd; br = br*ss(.011, .016, ax); c = mix(c, hexc("1c1512"), br)
    return c
def hand(P): return np.minimum(*[np.linalg.norm(P-wrist[s], axis=1) for s in "lr"])
body = G["body"]; cen = lambda f: V[f].mean(0)
# the mouth's inside and the far side of the lids are kept; teeth make the open mouth read
man = bake("man", body, offs=lambda P, n: n*np.where((P[:, 1] > ey+.066) | ((P[:, 2] < ez-.10) & (P[:, 1] > ey-.03)), .006, 0)[:, None], paint=skin, morphs=(blink, mo))
hip, kn = joint("joint-l-upper-leg"), joint("joint-l-knee"); waist = joint("joint-spine-4")[1]+.02; hem = hip[1]-.20
tights = G["helper-tights"]
def cloth(P, n):
    y = P[:, 1]; flare = ss(hip[1]+.02, hem, y); 
    return n*(.010+.016*flare)[:, None]+np.stack([np.sign(P[:, 0])*.006*flare, 0*y, 0*y], 1)+n*(noise(P, 42)*.004*(1+flare))[:, None]
trunks = bake("trunks", [f for f in tights if hem-.02 < cen(f)[1] < waist and abs(cen(f)[0]) < .28], offs=cloth, paint=lambda P, n: np.tile(hexc("2f5560"), (len(P), 1)))
tee = None
elb = {k: joint(f"joint-{k}-elbow") for k in "lr"}; sho = {k: joint(f"joint-{k}-shoulder") for k in "lr"}; nk = joint("joint-neck")[1]
def sleeve(f, end):
    c = cen(f); k = "l" if c[0] > 0 else "r"; a = elb[k]-sho[k]; return abs(c[0]) > abs(sho[k][0])-.02 and (c-sho[k])@a/(a@a) > end
def loose(P, n): d = np.tile([0, 0, 0.], (len(P), 1)); return n*(.013+.006*noise(P, 31)+.010*ss(waist+.25, waist-.06, P[:, 1]))[:, None]+d
ank = joint("joint-l-ankle")[1]; neck = joint("joint-neck")[1]
def suitoff(P, n): return n*(.012+.0035*noise(P, 38)+.003*noise(P, 75, 1))[:, None]
def suitcol(P, n):
    c = np.tile(hexc("33414a"), (len(P), 1)); x, y, z = P.T; c[(abs(x) < .012) & (z > 0) & (y > hip[1]+.12)] = hexc("59656b")
    d = np.minimum(*[np.linalg.norm(P-joint(f"joint-{s}-knee"), axis=1) for s in "lr"]); c[(d < .085) & (z > joint("joint-l-knee")[2]-.01)] = hexc("1f282e"); return c
elbow = {s: joint(f"joint-{s}-elbow") for s in "lr"}
def along(c):
    s = "l" if c[0] > 0 else "r"; a = elbow[s]-wrist[s]; return (c-wrist[s])@a/(a@a) if abs(c[0]) > .25 else 9
suit = bake("suit", [f for f in tights if cen(f)[1] < neck+.06 and along(cen(f)) > .17], offs=suitoff, paint=suitcol)
hd = lambda f: min(np.linalg.norm(cen(f)-wrist[s]) for s in "lr")
elbow = {s: joint(f"joint-{s}-elbow") for s in "lr"}
def beyond(f):
    c = cen(f); s = "l" if c[0] > 0 else "r"; a = elbow[s]-wrist[s]; return (c-wrist[s])@a/(a@a) < .30 and abs(c[0]) > .25
glove = bake("gloves", [f for f in body if beyond(f)], offs=lambda P, n: n*np.where(np.array([min((p-wrist[s])@((elbow[s]-wrist[s])/np.linalg.norm(elbow[s]-wrist[s])) for s in ("l" if p[0] > 0 else "r")) for p in P]) > .0, .023, .0035)[:, None], paint=lambda P, n: np.tile(hexc("b8893a"), (len(P), 1)))
boots = bake("boots", [f for f in body if cen(f)[1] < ank+.05], offs=lambda P, n: n*.014, paint=lambda P, n: np.tile(hexc("1f282e"), (len(P), 1)))
def eye(s):
    c = eyeL if s == "l" else eyeR; fs = G[f"helper-{s}-eye"]
    def p(P, n):
        d = P-c; d /= np.linalg.norm(d, axis=1)[:, None]; a = np.degrees(np.arccos(np.clip(d[:, 2], -1, 1))); col = np.tile(hexc("d9d2c4"), (len(P), 1)); col[a < 27] = hexc("3a2214"); col[a < 13] = hexc("0c0807"); return col
    return bake("eye"+s, fs, paint=p, sub=2, bone="head")
hipx = hip[1]
def drape(f, lo):   # cloth hangs straight across the back of the hips instead of following the body
    def g(P, n):
        o = f(P, n); Q = P+o; back = (Q[:, 2] < hips[2]) & (abs(Q[:, 0]) < .085) & (Q[:, 1] > lo) & (Q[:, 1] < waist+.10)
        for k in np.flatnonzero(back): o[k, 2] += .9*(Q[(abs(Q[:, 1]-Q[k, 1]) < .025) & back][:, 2].min()-Q[k, 2])
        return o
    return g
hips = (joint("joint-l-upper-leg")+joint("joint-r-upper-leg"))/2
tee = bake("tee", [f for f in tights if waist-.12 < cen(f)[1] < nk+.03 and not sleeve(f, .62)], offs=drape(loose, 0), paint=lambda P, n: np.tile(hexc("b9ae94"), (len(P), 1)))
pants = bake("pants", [f for f in tights if joint("joint-l-ankle")[1]+.03 < cen(f)[1] < waist and abs(cen(f)[0]) < .28], offs=drape(lambda P, n: n*(.012+.006*noise(P, 27)+.014*ss(hipx, .1, P[:, 1]))[:, None], hips[1]-.06), paint=lambda P, n: np.tile(hexc("3a4a55"), (len(P), 1)))
calm = V.copy()   # the last shot's diver smiles
for n, k in (("mouth-corner-puller", 1.0), ("mouth-angles-up", .5)): q, d = tgt(n); V[q] += d*S*k
headonly = bake("headonly", [f for f in body if cen(f)[1] > nk+.0 and abs(cen(f)[0]) < .2], paint=skin)
V[:] = calm
parts = [tee, pants, headonly, man, trunks, suit, glove, boots, eye("l"), eye("r"), bake("teeth", G["helper-upper-teeth"], bone="head", paint=lambda P, n: np.tile(hexc("d8d0c0"), (len(P), 1)))]
blob, head_, at = b"", [], 0
def put(a):
    global blob
    o = len(blob); b = a.tobytes(); blob += b+b"\0"*(-len(b) % 4); return [o, a.size]
for p in parts:
    lo, hi = p["P"].min(0), p["P"].max(0); q = np.round((p["P"]-lo)/(hi-lo)*65535).astype(np.uint16)
    w = np.round(p["W"]*255).astype(int); w[:, 0] += 255-w.sum(1)
    head_.append(dict(name=p["name"], lo=lo.tolist(), hi=hi.tolist(), pos=put(q), col=put(np.round(p["C"]*255).astype(np.uint8)), idx=put(p["T"].astype(np.uint32 if len(p["P"]) > 65535 else np.uint16)), big=len(p["P"]) > 65535, si=put(p["I"].astype(np.uint8)), sw=put(w.astype(np.uint8)), morph=[put(np.round(m*1e5).astype(np.int16)) for m in p["M"]]))
open(OUT+"body.bin", "wb").write(blob); json.dump(dict(bones=bones, parts=head_, eyes=[eyeL.tolist(), eyeR.tolist()]), open(OUT+"body.json", "w")); print(len(blob)/1e6, "MB", "height", V[body[0]].shape, V[[i for f in body for i in f]][:, 1].max())
