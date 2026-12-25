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


class Trek:
    """Walk D metres in W seconds, stop with both feet side by side, then turn on the spot by small steps.
    Every footfall is planned, so a shoe is either still or in one eased swing, and the body never jumps."""

    def __init__(self, start, yaw, D, W, k=1.0, turn=0.0, turn_at=0.1, stride=0.42, w=0.095):
        self.a, self.yaw, self.D, self.W, self.turn, self.t1 = A(start, float), yaw, D, W, turn, W + turn_at
        d, side = rz(yaw) @ A([0, -1.0, 0]), rz(yaw) @ A([1.0, 0, 0])
        n = max(2, round(D / stride))
        self.d, L = d, D / n
        self.T = T = W / (n + 0.6)
        self.v = L / T
        P = lambda s, x: self.a + d * s + side * x * w * k  # noqa: E731
        self.now = {"L": P(-0.15 * L, 1), "R": P(-1.0 * L, -1)}
        self.steps = [("RL"[i % 2], i * T, T, P(min(D, (i + 1) * L), -1 if i % 2 == 0 else 1), 0.07) for i in range(n + 1)]
        if turn:
            f = self.steps[-1][0]
            end = self.a + d * D
            for j in range(4):
                f = "L" if f == "R" else "R"
                y = yaw + turn * min(1.0, (j + 1) / 3)
                self.steps.append((f, self.t1 + 0.16 * j, 0.22, end + rz(y) @ A([(1 if f == "L" else -1) * w * k, 0, 0]), 0.03))

    def at(self, t):
        """(body position, yaw, feet in the world, toe pitch, arm swing -1 to 1)"""
        h = 0.07
        s = self.D - h * math.log1p(math.exp(min(60, (self.D - self.v * t) / h))) if self.D - self.v * t < 50 * h else self.v * t
        feet, toe = dict(self.now), {"L": 0.0, "R": 0.0}
        for f, t0, T, p, up in self.steps:
            u = (t - t0) / T
            if u >= 1:
                feet[f] = p
            elif u > 0:
                feet[f] = feet[f] + (p - feet[f]) * ease(u) + A([0, 0, up * math.sin(math.pi * u) ** 2])
                toe[f] = 5.0 * up * math.sin(math.pi * u) ** 2
        env = 1 - ease((t - self.W + self.T) / (1.6 * self.T))
        ph = math.pi * t / self.T
        body = self.a + self.d * s + A([0, 0, env * (-0.020 - 0.006 * math.cos(2 * ph))])
        return body, self.yaw + self.turn * ease((t - self.t1) / 0.70), feet, toe, env * math.cos(ph)
