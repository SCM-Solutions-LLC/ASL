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
        body = self.a + self.d * s + A([0, 0, env * (-0.045 - 0.014 * math.cos(2 * ph))])
        return body, self.yaw + self.turn * ease((t - self.t1) / 0.70), feet, toe, env * math.cos(ph)


class Walk:
    """A walk like a person's: the leg is straight when it takes the weight, the heel lands first, the foot rolls and pushes off from the toes, and the hips are as high as the legs allow.
    He arrives at D metres and stands with both feet side by side at W seconds, then turns on the spot in two steps. Same answers as Trek.at."""
    HIP, REACH, BALL, HEEL = 0.720, 0.643, 0.10, 0.07  # thigh joint above the floor, longest leg, and the points of the sole it rolls over (all before size)

    def __init__(self, start, yaw, D, W, k=1.0, turn=0.0, L=0.45, T=0.55, w=0.080):
        self.a, self.yaw, self.D, self.W, self.k, self.turn, self.L, self.T, self.w = A(start, float), yaw, D, W, k, turn, L, T, w
        self.n = n = math.ceil(W / T) + 2
        # landings: (time, distance, length of the swing that led there); the last one only draws level
        self.land = {"L": [], "R": []}
        for i in range(-2, n + 1):
            self.land["L" if (n - i) % 2 else "R"].append((W - T - (n - i) * T, D - (n - i) * L, 2 * L))
        self.land["L"].append((W, D, L))

    def _foot(self, f, t):
        """(distance along the path, height, pitch) of the middle of the sole"""
        N, T, k = self.land[f], self.T, self.k

        def roll(p, q):  # the sole tipped by q about the ball (heel up) or the heel (toes up)
            b = self.BALL if q > 0 else -self.HEEL
            return p + b * k * (1 - math.cos(q)), abs(b) * k * math.sin(abs(q)), q
        i = max((j for j, x in enumerate(N) if x[0] <= t), default=0)
        t0, p, l0 = N[i]
        down = -0.30 * min(1.0, l0 / (2 * self.L)) ** 2 * (1 - ease((t - t0) / (0.24 * T)))
        if i + 1 == len(N):
            return roll(p, down)
        t1, p1, l1 = N[i + 1]
        off, push = t1 - 0.84 * T, 0.80
        if t < off:
            return roll(p, down + push * max(0.0, 1 - (off - t) / (0.62 * T)) ** 1.7)
        u = (t - off) / (t1 - off)
        x0, z0, _ = roll(p, push)
        x1, z1, q1 = roll(p1, -0.30 * (l1 / (2 * self.L)) ** 2)
        s = u * u * (3 - 2 * u)
        r = ease(min(1.0, u / 0.85))
        return x0 + (x1 - x0) * s, z0 + (z1 - z0) * s + 0.030 * k * math.sin(math.pi * u) ** 2, push + (q1 - push) * r

    def _along(self, t):
        v, h = self.L / self.T, 0.06
        x = v * (t - self.W + self.T / 2)
        return self.D + (x if x < -30 * h else -h * math.log1p(math.exp(min(60.0, -x / h))))

    def _hips(self, t):
        """How far the hips drop from standing so that both legs reach their feet."""
        s, z = self._along(t), []
        for f in "LR":
            x, h, q = self._foot(f, t)
            x, h = x - 0.075 * self.k * math.sin(q), h + 0.075 * self.k * math.cos(q)
            r = self.REACH * self.k
            z.append(h + math.sqrt(max(0.01, r * r - (x - s) ** 2)))
        return min(z + [(0.075 + self.REACH) * self.k]) - self.HIP * self.k

    def at(self, t):
        d, side = rz(self.yaw) @ A([0, -1.0, 0]), rz(self.yaw) @ A([1.0, 0, 0])
        g = np.linspace(-1, 1, 13)
        c = np.cos(g * math.pi / 2) ** 2
        drop = sum(ci * self._hips(t + 0.13 * gi) for gi, ci in zip(g, c)) / c.sum() + 0.010 * (1 - ease((t - self.W) / 0.8))  # play lowers everyone by about as much
        env = 1 - ease((t - self.W + self.T) / (1.2 * self.T))
        ph = math.pi * (t - self.W) / self.T  # 0 when the left foot lands
        body = self.a + d * self._along(t) + A([0, 0, drop]) - side * 0.016 * self.k * env * math.sin(ph)
        feet, toe = {}, {}
        for f, x in (("L", 1), ("R", -1)):
            p, h, q = self._foot(f, t)
            feet[f], toe[f] = self.a + d * p + side * x * self.w * self.k + A([0, 0, h]), q
        if self.turn:
            end = self.a + d * self.D
            for j, f in enumerate("RL" if self.turn < 0 else "LR"):
                u = (t - self.W - 0.12 - 0.36 * j) / 0.40
                if u > 0:
                    to = end + rz(self.yaw + self.turn) @ A([(1 if f == "L" else -1) * 0.105 * self.k, 0, 0])
                    feet[f] = feet[f] + (to - feet[f]) * ease(u) + A([0, 0, 0.035 * math.sin(math.pi * min(1.0, u)) ** 2])
        return body, self.yaw + self.turn * ease((t - self.W - 0.10) / 0.80), feet, toe, 1.5 * env * math.cos(ph)
