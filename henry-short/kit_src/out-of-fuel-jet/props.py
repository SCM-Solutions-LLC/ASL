"""Small real things that make the sets of version 2 look lived in: switches, screws, belts, chairs, cones, hoses. No brand names."""
import math

import numpy as np

import plane as pl
from detail import blades, concrete, crop, dark, flowers, tiny, treeline
from kit import A, box, capsule, clay, egg, glow, lamp, merge, mesh, tube

own, cyl, label, empty = pl.own, pl.cyl, pl.label, pl.empty


def steel(k=1.0):
    return clay("steelp", (0.46 * k, 0.47 * k, 0.50 * k), 0.3, 0.0)


def ink(c=(0.70, 0.68, 0.60)):
    return clay("inkp", c, 0.6, 0.0)


def screws(P, r=0.009, n=(0, -1, 0)):
    n = A(n, float)
    return mesh("screws", *merge([cyl(A(p) - n * 0.004, A(p) + n * 0.004, r, r, 14, 0.002) for p in P]), steel(0.8))


def toggles(P, tip=(0.80, 0.78, 0.70), up=0.5, n=0.035):
    """Toggle switches on a wall that faces -y."""
    m = clay("tip", tip, 0.4, 0.0)
    return [mesh("collar", *merge([cyl((x, y + 0.004, z), (x, y - 0.010, z), 0.015, 0.013, 16, 0.003) for x, y, z in P]), steel(0.7)),
            mesh("toggle", *merge([capsule((x, y - 0.008, z), (x, y - 0.008 - n, z + up * n * (1 if i % 3 else -1)), 0.0045, 0.0075, 10, 3) for i, (x, y, z) in enumerate(P)]), m)]


def knobs(P, r=0.026):
    m, w = clay("knob", (0.045, 0.048, 0.055), 0.45, 0.0), ink()
    return [mesh("knob", *merge([cyl((x, y + 0.003, z), (x, y - 0.030, z), r, r * 0.82, 20, 0.005) for x, y, z in P]), m),
            mesh("mark", *merge([capsule((x, y - 0.032, z), (x + r * 0.65 * math.cos(i * 1.7), y - 0.032, z + r * 0.65 * math.sin(i * 1.7)), 0.0028, 0.0028, 6, 2) for i, (x, y, z) in enumerate(P)]), w)]


def panel_detail(p):
    """Screws, seams, switches, knobs and small lettering on plane.Panel (its own coordinates)."""
    e, y = p.e, 0.038
    o = []
    S_ = []
    for x, z, w, h in [(sx * 0.27, z, 0.215, 0.205) for sx in (-1, 1) for z in (0.30, -0.24)]:
        S_ += [(x + a * w, -0.008, z + b * h) for a in (-1, 1) for b in (-1, 1)]
    S_ += [(x + a * 0.115, -0.003, 0.78 + b * 0.070) for x in (-0.24, 0.05, 0.34) for a in (-1, 1) for b in (-1, 1)]
    o.append(screws(S_, 0.0075))
    seam = clay("seam", (0.075, 0.088, 0.098), 0.8, 0.0)
    o.append(mesh("seams", *merge([capsule((-1.6, y, z), (1.6, y, z), 0.0045, 0.0045, 6, 2) for z in (0.565, 0.925, 1.145, 1.52, -0.52, -0.82)] + [capsule((x, y, -1.3), (x, y, 2.2), 0.0045, 0.0045, 6, 2) for x in (-0.60, 0.60)]), seam))
    o.append(screws([(x, y - 0.004, z) for x in np.arange(-0.9, 0.95, 0.15) for z in (0.60, 0.89, 1.18, 1.485, 1.56)], 0.0085))
    row = [(-0.46 + 0.115 * i, y, 1.33) for i in range(9)]
    o += toggles(row)
    o += knobs([(-0.42 + 0.21 * i, y, 1.72) for i in range(5)], 0.040)
    o += toggles([(sx * 0.68, y, z) for sx in (-1, 1) for z in np.arange(-0.4, 0.9, 0.13)])
    lit = [glow(c, 1.1) for c in ((0.95, 0.60, 0.20), (0.20, 0.80, 0.95), (0.3, 0.95, 0.4))]
    for i in range(9):
        o.append(box((-0.46 + 0.115 * i, y - 0.004, 1.435), (0.058, 0.018, 0.028), lit[(i * 5) % 3] if i not in (2, 6) else clay("off", (0.05, 0.04, 0.03), 0.4, 0.0), 0.006))
    w = ink()
    for t, x, z, s in (("LEFT", -0.24, 0.672, 0.030), ("CENTER", 0.05, 0.672, 0.030), ("RIGHT", 0.34, 0.672, 0.030), ("PUMPS", -0.23, 1.245, 0.030), ("POWER", 0.12, 1.245, 0.030), ("LIGHTS", 0.41, 1.245, 0.030), ("SPEED", -0.42, 1.625, 0.028), ("HEADING", 0.0, 1.625, 0.028), ("ALTITUDE", 0.42, 1.625, 0.028)):
        o.append(label(t, (x, y - 0.004, z), s, w, deep=0.001))
    # tick marks round the stand-by dials' bezels
    o.append(mesh("bez", *merge([tiny((x + 0.108 * math.cos(q), 0.0, -0.66 + 0.108 * math.sin(q)), 0.0035) for x in (-0.39, -0.13, 0.13, 0.39) for q in np.arange(24) * math.tau / 24]), w))
    own(e, *o)


def cockpit_detail():
    """The flight deck seen from the windscreen: padding and paper on the glare shield, switches overhead, breaker panels, a coat and a cap on the back wall."""
    pad, thread, w = clay("pad", (0.050, 0.056, 0.064), 0.75, 0.0), clay("thread", (0.20, 0.21, 0.22), 0.8, 0.0), ink()
    arc = lambda x, r=0.1375: [(x, -0.80 + r * math.cos(q), 0.80 + r * math.sin(q)) for q in np.linspace(0.3, math.pi + 0.15, 13)]  # noqa: E731
    for i, x in enumerate(np.arange(-0.96, 1.0, 0.16)):  # quilted padding
        tube(arc(x), 0.0045, clay("groove", (0.012, 0.013, 0.015), 0.9, 0.0), 6)
    mesh("stitch", *merge([capsule((x, -0.80 + 0.1385 * math.cos(q), 0.80 + 0.1385 * math.sin(q)), (x + 0.014, -0.80 + 0.1385 * math.cos(q), 0.80 + 0.1385 * math.sin(q)), 0.0024, 0.0024, 6, 2) for x in np.arange(-1.0, 1.0, 0.026) for q in (2.75, 1.0)]), thread)
    box((0, -0.931, 0.42), (2.1, 0.03, 0.50), pad, 0.015)
    mesh("ribs", *merge([capsule((x, -0.950, 0.22), (x, -0.950, 0.62), 0.007, 0.007, 8, 2) for x in np.arange(-0.98, 1.0, 0.035) if abs(x) > 0.20 and abs(abs(x) - 0.62) > 0.10]), clay("vent", (0.018, 0.020, 0.024), 0.8, 0.0))
    screws([(x, -0.948, z) for x in (-0.54, -0.70, 0.54, 0.70, -0.16, 0.16) for z in (0.24, 0.42, 0.60)], 0.010)
    box((0, -0.948, 0.44), (0.26, 0.02, 0.22), clay("plate", (0.12, 0.135, 0.15), 0.5, 0.0), 0.01)
    toggles([(-0.075 + 0.05 * i, -0.958, 0.47) for i in range(4)])
    mesh("slot", *merge([capsule((-0.09, -0.959, z), (0.09, -0.959, z), 0.004, 0.004, 6, 2) for z in (0.40, 0.375, 0.35)]), clay("groove", (0.03, 0.034, 0.04), 0.9, 0.0))
    # a folded chart and a pencil on the shield
    paper = clay("chart", (0.76, 0.73, 0.62), 0.85, 0.0)
    a = box((-0.02, -0.845, 0.944), (0.30, 0.15, 0.008), paper, 0.004, (0.28, 0.02, 0.10))
    li = [clay("chl", c, 0.8, 0.0) for c in ((0.10, 0.30, 0.55), (0.62, 0.10, 0.06), (0.35, 0.36, 0.34))]
    for i, P in enumerate(([(-0.13, -0.04), (-0.03, 0.02), (0.06, -0.01), (0.13, 0.045)], [(-0.12, 0.05), (0.02, -0.03), (0.13, -0.045)], [(-0.05, -0.065), (-0.02, 0.065)])):
        t = tube([(x, y, 0.0065) for x, y in P], 0.0025, li[i], 6)
        t.parent = a
    tube([(0.20, -0.86, 0.945), (0.32, -0.83, 0.948)], 0.0065, clay("pencil", (0.86, 0.50, 0.04), 0.5, 0.0), 8)
    # overhead: toggles and knobs hanging from the front face
    y = -0.355
    toggles([(-0.42 + 0.0765 * i, y, 2.245) for i in range(12)])
    mesh("oline", *merge([capsule((-0.47, y, z), (0.47, y, z), 0.0025, 0.0025, 6, 2) for z in (2.268, 2.322)] + [capsule((x, y, 2.245), (x, y, 2.39), 0.0025, 0.0025, 6, 2) for x in (-0.155, 0.155)]), clay("groove", (0.10, 0.11, 0.12), 0.9, 0.0))
    # back wall: framed breaker panels, a door with a handle, a coat, a cap, an extinguisher
    fr = clay("frame", (0.085, 0.10, 0.11), 0.6, 0.0)
    for s in (-1, 1):
        for z in (1.565, 1.965, 2.37):
            box((s * 0.71, 1.168, z), (0.56, 0.02, 0.012), fr, 0.004)
        for x in (0.435, 0.985):
            box((s * x, 1.168, 1.965), (0.012, 0.02, 0.82), fr, 0.004)
        mesh("ticks", *merge([capsule((s * (0.50 + 0.105 * i) - 0.018, 1.176, 1.585 + 0.115 * j), (s * (0.50 + 0.105 * i) + 0.018, 1.176, 1.585 + 0.115 * j), 0.003, 0.003, 6, 2) for i in range(5) for j in range(7)]), w)
        # seats: piping and stitched ribs, belts over the shoulder of the seat
        x = s * 0.43
        tube([(x - 0.215, 0.205, 0.66), (x - 0.215, 0.205, 1.54), (x + 0.215, 0.205, 1.54), (x + 0.215, 0.205, 0.66)], 0.010, clay("pipe", (0.045, 0.075, 0.12), 0.8, 0.0), 8)
        mesh("rib", *merge([capsule((x + d, 0.198, 0.70), (x + d, 0.198, 1.52), 0.0055, 0.0055, 6, 2) for d in (-0.13, -0.045, 0.045, 0.13)] + [capsule((x - 0.12, 0.196, z), (x + 0.12, 0.196, z), 0.0045, 0.0045, 6, 2) for z in (1.60, 1.68)]), clay("ribm", (0.055, 0.090, 0.14), 0.9, 0.0))
    d = clay("doorl", (0.16, 0.18, 0.19), 0.6, 0.0)
    for x0, x1, z0, z1 in ((-0.24, 0.24, 0.40, 1.15), (-0.24, 0.24, 1.25, 2.10)):
        tube([(x0, 1.140, z0), (x0, 1.140, z1), (x1, 1.140, z1), (x1, 1.140, z0), (x0, 1.140, z0)], 0.008, d, 8)
    mesh("doorknob", *merge([cyl((0.20, 1.14, 1.19), (0.20, 1.10, 1.19), 0.012, 0.012, 12), capsule((0.20, 1.095, 1.19), (0.13, 1.095, 1.19), 0.012, 0.010, 12, 3)]), steel())
    box((0, 1.138, 1.86), (0.24, 0.012, 0.07), clay("sign", (0.55, 0.05, 0.03), 0.5, 0.0), 0.006)
    label("CREW ONLY", (0, 1.129, 1.86), 0.034, clay("inkw", (0.85, 0.83, 0.76), 0.6, 0.0), deep=0.001)
    mesh("hook", *capsule((0.0, 1.14, 2.02), (0.0, 1.08, 2.03), 0.009, 0.009, 10, 3), steel())


def harness(p):
    """A pilot's shoulder belts, a breast pocket with a pen, buttons and a gold badge; all ride on the chest."""
    belt, buckle = clay("belt", (0.055, 0.062, 0.070), 0.7, 0.0), steel()
    B = []
    for s in (-1, 1):
        P = [(s * 0.098, 0.02, 1.262), (s * 0.092, -0.070, 1.248), (s * 0.084, -0.125, 1.19), (s * 0.072, -0.158, 1.10), (s * 0.050, -0.172, 1.00)]
        B += [capsule(a, b, 0.017, 0.017, 12, 3, 0.42, (0, 0.25, 1)) for a, b in zip(P, P[1:])]
    pl.ride(p, mesh("belts", *merge(B), belt))
    pl.ride(p, mesh("buckle", *merge([egg((s * 0.076, -0.158, 1.125), (0.021, 0.010, 0.015)) for s in (-1, 1)]), buckle))
    badge(p)
    return p


def badge(p):
    gold = clay("gold", (0.86, 0.52, 0.09), 0.35, 0.0)
    pl.ride(p, mesh("wings", *merge([egg((0.115, -0.124, 1.150), (0.010, 0.007, 0.010))] + [egg((0.115 + d, -0.124 + abs(d) * 0.30, 1.152), (0.015, 0.005, 0.005)) for d in (-0.019, 0.019)]), gold))


def seatback(x, y, col):
    """The back of an airline seat: tray, latch, pocket with a card, piping."""
    k, y0 = clay("tray", (0.52, 0.50, 0.45), 0.6, 0.0), y - 0.075
    box((x, y0, 0.86), (0.33, 0.025, 0.20), k, 0.014)
    box((x, y0 - 0.018, 0.965), (0.045, 0.02, 0.030), steel(), 0.006)
    net = clay("pocket", dark(col, 0.55), 0.9, 0.0)
    box((x + 0.05, y0 - 0.004, 0.665), (0.17, 0.010, 0.20), clay("card", (0.75, 0.73, 0.66), 0.7, 0.0), 0.004, (0, 0.06, 0))
    box((x + 0.05, y0 - 0.0105, 0.725), (0.13, 0.006, 0.030), clay("cardr", (0.05, 0.22, 0.42), 0.7, 0.0), 0.002, (0, 0.06, 0))
    box((x, y0 - 0.004, 0.585), (0.35, 0.030, 0.17), net, 0.014)
    tube([(x - 0.172, y0 - 0.018, 0.668), (x + 0.172, y0 - 0.018, 0.668)], 0.007, clay("hem", dark(col, 0.35), 0.8, 0.0), 8)
    tube([(x - 0.205, y0, 0.24), (x - 0.205, y0, 1.03), (x + 0.205, y0, 1.03), (x + 0.205, y0, 0.24)], 0.008, clay("hem", dark(col, 0.35), 0.8, 0.0), 8)


def cabin_detail(X, seat, rise=0.0):
    lamp_, w, trim = glow((1.0, 0.88, 0.68), 2.2), ink((0.25, 0.25, 0.25)), clay("trim", (0.40, 0.39, 0.36), 0.6, 0.0)
    for x in X:
        seatback(x, -0.80, seat)
        for r in range(4):  # piping and ribs on the seats that face us
            y = 0.195 + 1.05 * r
            z = rise * r
            tube([(x - 0.195, y, 0.35 + z), (x - 0.195, y, 1.25 + z), (x + 0.195, y, 1.25 + z), (x + 0.195, y, 0.35 + z)], 0.007, clay("hem", dark(seat, 0.45), 0.8, 0.0), 6)
    for s in (-1, 1):
        for i in range(6):
            y = 0.2 + 0.72 * i
            box((s * 1.195, y, 1.42), (0.02, 0.34, 0.46), trim, 0.010)  # window surround and sky
            box((s * 1.182, y, 1.42), (0.02, 0.25, 0.36), glow((0.55, 0.74, 1.0), 1.3), 0.010)
            if i % 3 == 1:
                box((s * 1.170, y, 1.52), (0.02, 0.26, 0.18), clay("shade", (0.66, 0.64, 0.58), 0.7, 0.0), 0.006)
        for i in range(5):  # locker doors: joints and latches
            y = -0.9 + 1.0 * i
            tube([(s * 0.545, y, 2.03), (s * 0.545, y, 2.42)], 0.008, clay("joint", (0.20, 0.19, 0.18), 0.8, 0.0), 6)
            box((s * 0.545, y + 0.5, 2.10), (0.018, 0.13, 0.035), steel(), 0.006)
        for r in range(4):  # lights and vents over each row
            y = -0.15 + 1.05 * r
            mesh("spot", *merge([egg((s * (0.72 + 0.13 * i), y, 2.0), (0.026, 0.026, 0.012)) for i in range(3)]), lamp_ if r % 2 == 0 else steel())
        label("%d" % 12, (s * 0.62, -0.42, 2.12), 0.055, w)
    box((0, 4.80, 2.30), (0.42, 0.05, 0.15), glow((0.85, 0.05, 0.02), 1.1), 0.02)
    label("EXIT", (0, 4.77, 2.30), 0.105, glow((1.0, 0.95, 0.85), 2.0))
    for x in np.linspace(-0.42, 0.42, 13):  # a curtain drawn back at the end
        if abs(x) > 0.20:
            mesh("curtain", *capsule((x, 4.70, 0.02), (x, 4.70, 2.12), 0.038, 0.032, 12, 3), clay("curt", (0.10, 0.16, 0.30), 0.9, 0.0))
    mesh("runner", *merge([egg((sx * 0.055, y, 0.004), (0.020, 0.060, 0.004)) for sx in (-1, 1) for y in np.arange(-1.6, 4.7, 0.17)]), clay("carp", (0.30, 0.26, 0.16), 0.95, 0.0))


def cone(x, y, k=1.0):
    o, w = clay("cone", (0.92, 0.26, 0.02), 0.6, 0.0), clay("paint", (0.80, 0.79, 0.74), 0.8, 0.0)
    box((x, y, 0.018 * k), (0.34 * k, 0.34 * k, 0.036 * k), clay("conef", (0.10, 0.10, 0.11), 0.8, 0.0), 0.008)
    mesh("cone", *capsule((x, y, 0.03 * k), (x, y, 0.46 * k), 0.125 * k, 0.030 * k, 24, 3), o)
    for a, b in ((0.17, 0.25), (0.32, 0.37)):
        r = lambda z: (0.125 - 0.095 * (z - 0.03) / 0.43 + 0.004) * k  # noqa: E731
        mesh("cband", *cyl((x, y, a * k), (x, y, b * k), r(a), r(b)), w)


def apron_detail():
    """Behind and under the wing: hangar, light mast, hose, ladder, chocks, stains, access panels."""
    dk, yl, st = clay("jetd", (0.030, 0.034, 0.042), 0.5, 0.0), clay("yell", (0.82, 0.50, 0.03), 0.7, 0.0), steel()
    # wing underside
    ln = clay("wl", (0.15, 0.16, 0.18), 0.7, 0.0)
    f = lambda x, y: (x, y, 2.42 - 0.05 * x - 0.1335)  # noqa: E731
    mesh("wl", *merge([capsule(f(x, -0.64), f(x, 1.7), 0.0055, 0.0055, 6, 2) for x in np.arange(-3.2, 3.3, 0.8)] + [capsule(f(-3.4, y), f(3.4, y), 0.0055, 0.0055, 6, 2) for y in (-0.36, 0.25)]), ln)
    mesh("wr", *merge([tiny(f(x, y), 0.008) for y in (-0.41, -0.31) for x in np.arange(-3.2, 3.2, 0.09)]), st)
    for x in (-1.75, 0.35, 1.0):
        c = f(x, -0.03)
        tube([(c[0] + 0.15 * math.cos(q), c[1] + 0.10 * math.sin(q), c[2] - 0.05 * 0.15 * math.cos(q)) for q in np.linspace(0, math.tau, 25)], 0.0055, ln, 6)
    for x0, k in ((1.55, 0.56),):
        for y, r in ((-0.30, 0.563), (0.35, 0.542), (0.85, 0.520)):
            tube([(x0 + (r + 0.002) * math.cos(q), y, 1.72 + (r + 0.002) * math.sin(q)) for q in np.linspace(0, math.tau, 61)], 0.0050, ln, 6)
    # truck: ladder, rail, hose reel, placard, lights, hubs
    mesh("rail", *merge([capsule((x, 5.75, 2.52), (x, 5.75, 2.78), 0.018, 0.018, 8, 2) for x in np.arange(-2.4, 0.7, 0.5)] + [capsule((-2.4, 5.75, 2.78), (0.6, 5.75, 2.78), 0.018, 0.018, 8, 2)]), st)
    mesh("ladder", *merge([capsule((x, 5.33, 0.9), (x, 5.45, 2.55), 0.020, 0.020, 8, 2) for x in (-0.30, 0.02)] + [capsule((-0.30, 5.33 + 0.012 * i, 1.05 + 0.2 * i), (0.02, 5.33 + 0.012 * i, 1.05 + 0.2 * i), 0.014, 0.014, 8, 2) for i in range(8)]), st)
    box((-0.86, 5.36, 2.02), (0.74, 0.03, 0.22), clay("placard", (0.80, 0.78, 0.70), 0.6, 0.0), 0.012)
    label("JET FUEL", (-0.86, 5.335, 2.02), 0.140, clay("inkr", (0.62, 0.04, 0.02), 0.5, 0.0))
    for x in (-1.9, -0.75):
        tube([(x + 0.0 * q, 6.2 - 0.83 * math.cos(q), 1.75 + 0.83 * math.sin(q)) for q in np.linspace(-1.2, 1.5, 22)], 0.018, st, 8)
    mesh("hub", *merge([cyl((x, 5.215, 0.48), (x, 5.25, 0.48), 0.24, 0.22) for x in (-2.2, -1.1, 1.7)]), st)
    mesh("nuts", *merge([egg((x + 0.13 * math.cos(q), 5.21, 0.48 + 0.13 * math.sin(q)), (0.022, 0.012, 0.022)) for x in (-2.2, -1.1, 1.7) for q in np.arange(6) * math.tau / 6]), dk)
    box((2.33, 5.42, 0.95), (0.05, 0.16, 0.12), glow((1.0, 0.85, 0.55), 1.2), 0.02)
    tube([(1.33, 5.30, 1.05), (1.33, 5.30, 2.2)], 0.007, dk, 6)
    box((1.50, 5.30, 1.32), (0.12, 0.03, 0.03), st, 0.008)
    hose = clay("hose", (0.055, 0.055, 0.062), 0.75, 0.0)
    tube([(-0.7 + 0.034 * i + 0.06 * math.sin(i * 0.9), 5.1 - 0.075 * i, 0.045) for i in range(34)], 0.048, hose, 12)
    # ground: yellow lead-in line, oil stains, chocks, cones
    box((-0.2, 2.3, 0.003), (24, 0.10, 0.006), yl, 0.002)
    box((-2.4, 4, 0.003), (0.10, 18, 0.006), yl, 0.002)
    oil = clay("oil", (0.090, 0.086, 0.082), 0.35, 0.0)
    R = np.random.default_rng(6)
    for x, y, r in ((0.35, 1.1, 0.30), (-1.4, 0.7, 0.18), (1.05, -0.9, 0.13), (-0.9, -1.2, 0.09)):
        mesh("oil", *merge([egg((x + R.normal(0, r * 0.5), y + R.normal(0, r * 0.4), 0.001), (r * R.uniform(0.3, 0.8), r * R.uniform(0.3, 0.6), 0.0025)) for _ in range(7)]), oil)
    cone(-1.55, 2.0)
    cone(2.05, 1.2)
    # far side: hangar, mast, tail of another aircraft
    hg = clay("hangar", (0.40, 0.44, 0.47), 0.7, 0.05)
    box((-5.0, 21, 2.2), (15, 5, 4.4), hg, 0.05)
    mesh("sheet", *merge([capsule((x, 18.46, 0.1), (x, 18.46, 4.3), 0.030, 0.030, 6, 2) for x in np.arange(-12.4, 2.5, 0.42)]), clay("hang2", (0.30, 0.34, 0.37), 0.7, 0.0))
    box((-5.0, 18.42, 1.6), (6.5, 0.1, 3.2), clay("hdoor", (0.12, 0.15, 0.17), 0.7, 0.0), 0.03)
    box((-5.0, 18.42, 3.9), (15.2, 0.12, 0.35), clay("jetr", (0.62, 0.035, 0.022), 0.6, 0.0), 0.03)
    tube([(5.2, 17, 0), (5.2, 17, 7.5)], 0.07, st)
    box((5.2, 16.9, 7.5), (1.3, 0.2, 0.35), glow((1.0, 0.9, 0.7), 1.5), 0.04)
    treeline(32, -20, 20, 3, 1.0, 50)


def tent_detail(e, col, k=1.0):
    """Seams, a hem, guy ropes and pegs on plane.tent, in its own coordinates."""
    w, d, h = 0.95, 1.15, 1.30
    seam, rope, peg = clay("seamt", dark(col, 0.45), 0.8, 0.0), clay("rope", (0.72, 0.68, 0.55), 0.8, 0.0), steel(0.8)
    o = [mesh("seam", *merge([capsule((s * w * 1.03, y, 0.03), (s * 0.02, y, h + 0.035), 0.010, 0.010, 8, 2) for s in (-1, 1) for y in (-d * 0.35, d * 0.35, -d, d)] + [capsule((0, -d - 0.04, h + 0.03), (0, d + 0.04, h + 0.03), 0.016, 0.016, 8, 3)]), seam)]
    G = [((0, s * d, h), (0.0, s * (d + 0.85), 0.0)) for s in (-1, 1)] + [((s * 0.5 * w, y, 0.5 * h + 0.03), (s * (w + 0.45), y * 1.1, 0.0)) for s in (-1, 1) for y in (-d * 0.7, d * 0.7)]
    o.append(mesh("guy", *merge([capsule(a, b, 0.007, 0.007, 6, 2) for a, b in G]), rope))
    o.append(mesh("peg", *merge([capsule((b[0], b[1], -0.02), (b[0] * 1.02, b[1] * 1.02, 0.09), 0.012, 0.012, 8, 2) for _, b in G]), peg))
    o.append(mesh("groundsheet", *cyl((0, 0, 0.0), (0, 0, 0.012), 0.8), clay("sheetg", dark(col, 0.3), 0.9, 0.0)))
    own(e, *o)


def chair(x, y, yaw, col):
    """A folding camp chair with a striped seat."""
    e = empty("chair", (x, y, 0))
    e.rotation_euler = (0, 0, yaw)
    st, a, b = steel(), clay("cha", col, 0.8, 0.0), clay("chb", (0.80, 0.77, 0.68), 0.8, 0.0)
    own(e, mesh("legs", *merge([capsule((s * 0.24, -0.22, 0.0), (s * 0.24, 0.24, 0.46), 0.014, 0.014, 8, 2) for s in (-1, 1)] + [capsule((s * 0.24, 0.22, 0.0), (s * 0.24, -0.22, 0.44), 0.014, 0.014, 8, 2) for s in (-1, 1)] + [capsule((s * 0.24, 0.20, 0.42), (s * 0.24, 0.32, 0.92), 0.014, 0.014, 8, 2) for s in (-1, 1)]), st))
    for i in range(5):
        own(e, box((-0.18 + 0.09 * i, 0.0, 0.43), (0.088, 0.42, 0.016), a if i % 2 else b, 0.006), box((-0.18 + 0.09 * i, 0.275, 0.72), (0.088, 0.016, 0.38), a if i % 2 else b, 0.006, (-0.22, 0, 0)))
    return e


def camp_props():
    chair(-1.62, 0.55, 0.75, (0.05, 0.28, 0.42))
    chair(1.72, 0.75, -0.75, (0.62, 0.08, 0.04))
    red, w = clay("cool", (0.62, 0.05, 0.03), 0.5, 0.0), clay("coolw", (0.80, 0.78, 0.72), 0.5, 0.0)  # an ice box, a lantern, a kettle
    box((1.28, -0.35, 0.17), (0.42, 0.28, 0.32), red, 0.04)
    box((1.28, -0.35, 0.355), (0.45, 0.31, 0.07), w, 0.025)
    tube([(1.09, -0.51, 0.27), (1.09, -0.525, 0.20), (1.47, -0.525, 0.20), (1.47, -0.51, 0.27)], 0.011, w, 8)
    mesh("lbase", *merge([cyl((-1.12, -0.45, 0.0), (-1.12, -0.45, 0.07), 0.075), cyl((-1.12, -0.45, 0.24), (-1.12, -0.45, 0.29), 0.070, 0.045)]), clay("lant", (0.05, 0.22, 0.16), 0.4, 0.0))
    mesh("lglass", *cyl((-1.12, -0.45, 0.07), (-1.12, -0.45, 0.24), 0.055), glow((1.0, 0.68, 0.28), 3.0))
    tube([(-1.12 + 0.075 * math.cos(q), -0.45, 0.27 + 0.13 * math.sin(q)) for q in np.linspace(0, math.pi, 11)], 0.005, steel(), 6)
    box((0.95, 1.35, 0.008), (1.0, 0.8, 0.016), clay("rug", (0.16, 0.30, 0.40), 0.95, 0.0), 0.004, (0, 0, 0.3))


def strip_props():
    """Racing-end clutter: rubber marks, tyre walls, straw bales, flags on a line, start lights."""
    rub = clay("rubber", (0.13, 0.127, 0.127), 0.8, 0.0)
    R = np.random.default_rng(12)
    for x in (-1.77, -0.73, 1.48, 2.52):
        for i in range(3):
            box((x + R.normal(0, 0.05), 14 + 3 * i, 0.0015 + 0.0006 * i), (0.26 - 0.05 * i, 44, 0.004), rub, 0.0015, (0, 0, R.normal(0, 0.0025)))
    ty = clay("cart", (0.028, 0.028, 0.032), 0.75, 0.0)
    for i in range(9):  # stacked tyres along the rail, every other stack white
        for z in range(3):
            c = (-3.62, 3.0 + 1.0 * i, 0.09 + 0.17 * z)
            mesh("stack", *merge([capsule((c[0] + 0.20 * math.cos(a), c[1] + 0.20 * math.sin(a), c[2]), (c[0] + 0.20 * math.cos(b), c[1] + 0.20 * math.sin(b), c[2]), 0.085, 0.085, 12, 2) for a, b in zip(np.linspace(0, math.tau, 17), np.linspace(0, math.tau, 17)[1:])]), ty if (i + z) % 2 else clay("tw", (0.74, 0.72, 0.66), 0.7, 0.0))
    straw = clay("straw", (0.62, 0.44, 0.13), 0.95, 0.0)
    for i in range(4):
        box((3.45, 4.2 + 1.35 * i, 0.24), (0.50, 1.05, 0.46), straw, 0.05, (0, 0, R.normal(0, 0.06)))
        mesh("twine", *merge([capsule((3.45 - 0.26, 4.2 + 1.35 * i + d, 0.482), (3.45 + 0.26, 4.2 + 1.35 * i + d, 0.482), 0.008, 0.008, 6, 2) for d in (-0.25, 0.25)]), clay("twine", (0.70, 0.12, 0.05), 0.8, 0.0))
    P = [(-4.6 + 0.62 * i, 13.0, 3.1 - 0.35 * math.sin(math.pi * i / 15)) for i in range(16)]
    tube(P, 0.015, clay("rope", (0.72, 0.68, 0.55), 0.8, 0.0), 6)
    for i, (x, y, z) in enumerate(P[1:-1]):
        o = mesh("flag", [(x - 0.17, y, z), (x + 0.17, y, z), (x, y, z - 0.46)], [(0, 1, 2)], clay("flag", ((0.75, 0.06, 0.03), (0.88, 0.55, 0.03), (0.05, 0.28, 0.52), (0.80, 0.78, 0.72))[i % 4], 0.7, 0.0))
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.012
    for x in (-4.6, 4.7):
        tube([(x, 13.0, 0), (x, 13.0, 3.15)], 0.05, steel())
    tube([(0.0, 5.4, 0), (0.0, 5.4, 1.75)], 0.045, clay("post", (0.06, 0.06, 0.07), 0.6, 0.0))
    for s in (-1, 1):
        for i, c in enumerate(((1.0, 0.55, 0.05), (1.0, 0.55, 0.05), (1.0, 0.55, 0.05), (0.10, 1.0, 0.25))):
            mesh("startl", *egg((s * 0.125, 5.36, 1.62 - 0.21 * i), (0.075, 0.05, 0.075)), glow(c, 2.2 if i < 3 else 0.35))


def far_country(y=62):
    """What lies past an airfield: a belt of trees, a hangar, a water tower."""
    treeline(y, -45, 45, 5, 1.5, 90)
    st, w = steel(), clay("tower", (0.66, 0.67, 0.66), 0.5, 0.05)
    x, yy = 10.5, y - 8
    mesh("legs", *merge([capsule((x + a * 1.1, yy + b * 1.1, 0), (x + a * 0.7, yy + b * 0.7, 7.0), 0.09, 0.09, 8, 2) for a in (-1, 1) for b in (-1, 1)]), st)
    mesh("tank", *merge([egg((x, yy, 8.3), (1.9, 1.9, 1.35)), cyl((x, yy, 7.2), (x, yy, 8.4), 1.88)]), w)
    h = clay("hangar", (0.42, 0.46, 0.46), 0.7, 0.05)
    mesh("hangar", *capsule((-15, y - 9, 0.2), (-6, y - 9, 0.2), 3.0, 3.0, 40, 3), h)
    box((-10.5, y - 12.05, 1.0), (4.6, 0.2, 2.4), clay("hdoor", (0.12, 0.15, 0.17), 0.7, 0.0), 0.03)


def workshop(col, board=True):
    """A hangar workshop, dim and out of focus behind the table: shelves with cans and boxes, tools on a board, a sheet of figures."""
    wood, dk = clay("shelf", (0.20, 0.10, 0.045), 0.8, 0.0), clay("tooldk", (0.10, 0.105, 0.12), 0.4, 0.0)
    R = np.random.default_rng(21)
    C = ((0.13, 0.022, 0.014), (0.17, 0.10, 0.018), (0.018, 0.065, 0.095), (0.12, 0.12, 0.115), (0.030, 0.07, 0.038))  # muted, so the table stands out
    for z in (1.98, 2.62):
        box((0, 1.98, z), (4.4, 0.34, 0.05), wood, 0.012)
        x = -2.0
        while x < 2.0:
            w = R.uniform(0.11, 0.24)
            h, c = R.uniform(0.18, 0.40), clay("can", C[R.integers(5)], 0.5, 0.0)
            if R.random() < 0.6:
                mesh("can", *merge([cyl((x + w / 2, 1.94, z + 0.026), (x + w / 2, 1.94, z + 0.026 + h), w / 2 * 0.92)]), c)
                mesh("cband", *cyl((x + w / 2, 1.94, z + 0.10), (x + w / 2, 1.94, z + 0.10 + h * 0.35), w / 2 * 0.94), clay("canl", (0.17, 0.155, 0.12), 0.7, 0.0))
            else:
                box((x + w / 2, 1.94, z + 0.026 + h / 2), (w * 0.95, 0.24, h), c, 0.012)
            x += w + R.uniform(0.015, 0.07)
    if not board:
        return
    box((-0.85, 2.13, 1.40), (1.45, 0.03, 0.80), clay("peg", (0.11, 0.075, 0.04), 0.9, 0.0), 0.01)
    mesh("holes", *merge([egg((-1.5 + 0.085 * i, 2.112, 1.07 + 0.085 * j), (0.010, 0.006, 0.010)) for i in range(16) for j in range(9)]), dk)
    T = []
    for i, x in enumerate((-1.42, -1.27, -1.13, -1.00, -0.88)):
        h = 0.46 - 0.055 * i
        T += [capsule((x, 2.09, 1.70 - h), (x, 2.09, 1.70), 0.016, 0.018, 10, 3), egg((x, 2.09, 1.70), (0.036, 0.016, 0.036)), egg((x, 2.09, 1.70 - h), (0.030, 0.016, 0.030))]
    mesh("spanners", *merge(T), steel())
    mesh("handle", *merge([capsule((-0.62, 2.08, 1.20), (-0.62, 2.08, 1.55), 0.020, 0.022, 10, 3), capsule((-0.40, 2.08, 1.36), (-0.40, 2.08, 1.50), 0.028, 0.030, 10, 3)]), clay("hred", (0.62, 0.06, 0.03), 0.5, 0.0))
    mesh("heads", *merge([capsule((-0.72, 2.08, 1.60), (-0.52, 2.08, 1.60), 0.036, 0.030, 14, 3), capsule((-0.40, 2.08, 1.16), (-0.40, 2.08, 1.36), 0.009, 0.011, 8, 2)]), steel())
    box((0.80, 2.13, 1.42), (0.62, 0.015, 0.78), clay("sheet", (0.30, 0.28, 0.22), 0.85, 0.0), 0.004)
    mesh("rows", *merge([capsule((0.53 + 0.142 * j, 2.118, 1.74 - 0.052 * i), (0.53 + 0.142 * j + 0.10 * R.uniform(0.5, 1), 2.118, 1.74 - 0.052 * i), 0.005, 0.005, 6, 2) for i in range(13) for j in range(4)]), dk)


def bench_detail(w, z, d=1.0):
    """Planks, nail heads and wear on a workbench whose top is at z."""
    g = clay("gap", (0.030, 0.014, 0.006), 0.9, 0.0)
    mesh("gaps", *merge([capsule((-w / 2 + 0.02, y, z - 0.002), (w / 2 - 0.02, y, z - 0.002), 0.005, 0.005, 6, 2) for y in (-0.26, 0.02, 0.28)] + [capsule((-w / 2 + 0.02, -d / 2 - 0.002, q), (w / 2 - 0.02, -d / 2 - 0.002, q), 0.006, 0.006, 6, 2) for q in (z - 0.10, z - 0.33)]), g)
    R = np.random.default_rng(31)
    mesh("grain", *merge([capsule((x, -d / 2 - 0.001, q), (x + R.uniform(0.1, 0.5), -d / 2 - 0.001, q + R.normal(0, 0.006)), 0.0022, 0.0015, 6, 2) for x, q in zip(R.uniform(-w / 2, w / 2 - 0.5, 60), R.uniform(z - 0.55, z - 0.02, 60))]), clay("grainm", (0.085, 0.038, 0.014), 0.9, 0.0))
    screws([(x, -d / 2 - 0.002, q) for x in np.arange(-w / 2 + 0.12, w / 2, 0.46) for q in (z - 0.05, z - 0.21, z - 0.40)], 0.011)
