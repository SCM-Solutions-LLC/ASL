"""Eased movement for the puppets: every frame is a new pose, feet stay where they were put down."""
import math

import numpy as np

A = np.array


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def keys(t, *ks):
    """Value at t through (time, value) keys, starting and landing softly on each."""
    if t <= ks[0][0]:
        return A(ks[0][1], float)
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b:
            return A(x, float) + (A(y, float) - A(x, float)) * ease((t - a) / (b - a))
    return A(ks[-1][1], float)


def spring(t, *ks, f=1.5, z=0.55, dt=1 / 120):
    """The same keys followed by a damped spring, so an arm carries a little past its mark and settles."""
    x = keys(-0.5, *ks)
    v, w = np.zeros_like(x), math.tau * f
    for i in range(round((t + 0.5) / dt)):
        g = keys(-0.5 + i * dt, *ks)
        v = v + (w * w * (g - x) - 2 * z * w * v) * dt
        x = x + v * dt
    return x


def wob(t, seed, rate=1.0):
    """A slow, never repeating drift between about -1 and 1."""
    return 0.6 * math.sin(t * 1.7 * rate + seed * 1.9) + 0.4 * math.sin(t * 2.9 * rate + seed * 4.3)


def blink(t, seed):
    p = 2.3 + (seed * 0.77) % 1.7
    x = (t + seed * 0.61) % p
    return math.sin(math.pi * x / 0.20) ** 2 if x < 0.20 else 0.0


def rz(a):
    return A([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])


def planted(at, yaw, k, shift, feet):
    """Body moved by `shift` over feet fixed in the world: (at for Puppet.pose, its feet)."""
    b = A(at, float) + A(shift, float)
    return b, {s: rz(-yaw) @ (A(p, float) - b) / k for s, p in feet.items()}


def stance(at, yaw, k, w=0.105):
    return {s: A(at, float) + rz(yaw) @ A([x * w * k, 0, 0]) for s, x in (("L", 1), ("R", -1))}


def walk(start, yaw, k, s, stride=0.40):
    """Feet of a walker who has covered s metres: one is always still on the floor. Returns (body, feet, toe pitch, phase)."""
    d = rz(yaw) @ A([0, -1.0, 0])
    side = rz(yaw) @ A([1.0, 0, 0])
    feet, toe = {}, {}
    for f, x, o in (("L", 1, 0.0), ("R", -1, 0.5)):
        c = s / (2 * stride) + o
        n, u = math.floor(c), c % 1
        base = (n - o) * 2 * stride + stride * 0.5
        if u < 0.5:
            p, h, r = base, 0.0, 0.0
        else:
            v = (u - 0.5) * 2
            p, h, r = base + 2 * stride * (0.5 - 0.5 * math.cos(math.pi * v)), 0.075 * math.sin(math.pi * v), 0.42 * math.sin(math.pi * min(1, v * 1.6)) * (v < 0.625)
        feet[f] = A(start, float) + d * p + side * x * 0.075 * k + A([0, 0, h])
        toe[f] = r
    ph = s / stride * math.pi
    body = A(start, float) + d * s + A([0, 0, -0.075 - 0.016 * math.cos(2 * ph)]) + side * 0.018 * math.sin(ph)
    return body, feet, toe, ph
