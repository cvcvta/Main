"""Instruments and helpers shared by the scores (tools/soundtrack.py, tools/score.py). Everything is synthesized in numpy."""
import numpy as np
from scipy import signal

SR = 48000
rng = np.random.default_rng(11)


# ------------------------------------------------------------------ basics
def tt(d):
    return np.arange(int(d * SR)) / SR


def midi(m):
    return 440.0 * 2 ** ((np.asarray(m, dtype=float) - 69) / 12)


def fades(x, a=0.002, r=0.01):
    n = len(x)
    env = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        env[:na] = np.linspace(0, 1, na)
    if nr:
        env[-nr:] *= np.linspace(1, 0, nr)
    return x * env if x.ndim == 1 else x * env[:, None]


def butter(x, f, kind, order=2):
    if isinstance(f, (list, tuple)):
        wn = [min(0.99, v / (SR / 2)) for v in f]
    else:
        wn = min(0.99, f / (SR / 2))
    bb, a = signal.butter(order, wn, kind)
    return signal.lfilter(bb, a, x, axis=0)


def lp(x, f, o=2): return butter(x, f, "low", o)
def hp(x, f, o=2): return butter(x, f, "high", o)
def bp(x, f1, f2, o=2): return butter(x, [f1, f2], "band", o)


def biquad(kind, f, q):
    w = 2 * np.pi * min(f, SR * 0.45) / SR
    c, al = np.cos(w), np.sin(w) / (2 * q)
    if kind == "bp":
        bb = [al, 0, -al]
    elif kind == "hp":
        bb = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    else:
        bb = [(1 - c) / 2, 1 - c, (1 - c) / 2]
    a = [1 + al, -2 * c, 1 - al]
    return np.array(bb) / a[0], np.array(a) / a[0]


def sweep(x, f0, f1, q=1.2, kind="bp", block=128, curve=None):
    """Time-varying biquad, block-wise with carried state. curve(p) -> 0..1 maps progress."""
    n = len(x)
    y = np.zeros(n)
    zi = np.zeros(2)
    for s in range(0, n, block):
        p = s / max(1, n - 1)
        if curve:
            p = curve(p)
        f = f0 * (f1 / f0) ** p
        bb, a = biquad(kind, f, q)
        y[s:s + block], zi = signal.lfilter(bb, a, x[s:s + block], zi=zi)
    return y


def saw(freq, d, phase=0.0):
    n = int(d * SR)
    f = np.full(n, float(freq)) if np.ndim(freq) == 0 else np.asarray(freq, dtype=float)[:n]
    dt = f / SR
    ph = (phase + np.cumsum(dt)) % 1.0
    y = 2 * ph - 1
    m = ph < dt
    t1 = ph[m] / dt[m]
    y[m] -= t1 + t1 - t1 * t1 - 1
    m = ph > 1 - dt
    t2 = (ph[m] - 1) / dt[m]
    y[m] -= t2 * t2 + t2 + t2 + 1
    return y


def sine(freq, d, phase=0.0):
    n = int(d * SR)
    f = np.full(n, float(freq)) if np.ndim(freq) == 0 else np.asarray(freq, dtype=float)[:n]
    return np.sin(2 * np.pi * np.cumsum(f) / SR + phase)


def over(*xs):
    """Sum signals of different lengths."""
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[: len(x)] += x
    return out


def pan2(x, p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2)


def pan_move(x, p0, p1):
    p = np.linspace(p0, p1, len(x))
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2)


class Bus:
    def __init__(self, n):
        self.x = np.zeros((n + 5 * SR, 2))

    def add(self, t, sig, gain=1.0, pan=0.0):
        st = pan2(sig, pan) if sig.ndim == 1 else sig
        i = int(round(t * SR))
        if i < 0:
            st, i = st[-i:], 0
        n = min(len(st), len(self.x) - i)
        if n > 0:
            self.x[i:i + n] += st[:n] * gain




# ------------------------------------------------------------------ instruments
def kick(punch=1.0, d=0.42, tone=52):
    t = tt(d)
    f = tone + 95 * np.exp(-t * 30) + 70 * np.exp(-t * 240)
    body = sine(f, d) * np.exp(-t * 9)
    click = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 600) * 0.12
    return fades(np.tanh((body + click) * 1.4 * punch) * 0.9, 0.0005, 0.02)


def clap(d=0.35, bright=1.0):
    t = tt(d)
    env = np.zeros_like(t)
    for k, o in enumerate((0, 0.009, 0.018, 0.028)):
        env += (t >= o) * np.exp(-np.maximum(t - o, 0) * 160) * (0.75 if k < 3 else 1)
    env += (t >= 0.028) * np.exp(-np.maximum(t - 0.028, 0) * 18) * 0.3
    return fades(bp(rng.standard_normal(len(t)), 900, 2600 * bright) * env * 0.85, 0.0005)


def hat(open_=False, amp=0.5):
    d = 0.28 if open_ else 0.05
    t = tt(d)
    x = hp(rng.standard_normal(len(t)), 7500, 4) * np.exp(-t * (14 if open_ else 90))
    return fades(x * amp, 0.0003)


def shaker(d=0.07):
    t = tt(d)
    env = np.minimum(1, t / 0.012) * np.exp(-t * 55)
    return fades(bp(rng.standard_normal(len(t)), 5000, 11000) * env * 0.4, 0.001)


def crash(d=2.6, amp=0.28):
    t = tt(d)
    n = rng.standard_normal((len(t), 2))
    x = hp(n, 4500, 2) * np.exp(-t * 1.5)[:, None] + bp(n, 6500, 12000) * np.exp(-t * 3)[:, None] * 0.5
    return fades(x * amp, 0.001, 0.3)


def bass(m, d, vel=1.0):
    t = tt(d)
    f = float(midi(m))
    x = np.sin(2 * np.pi * f * t) * 0.7 + lp(saw(f, d), 520, 2) * 0.35
    env = np.minimum(1, t / 0.006) * (0.45 + 0.55 * np.exp(-t * 5))
    return fades(np.tanh(x * 1.3) * env * vel, 0.002, 0.03)


def epiano(m, d=0.9, vel=1.0):
    """FM electric piano: body + tine."""
    t = tt(d)
    f = float(midi(m))
    mod = np.sin(2 * np.pi * f * t) * (1.6 * np.exp(-t * 4) + 0.25)
    body = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.6)
    tine = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 40) * 0.12
    return fades((body + tine) * 0.3 * vel, 0.002, 0.08)


def pluck(m, d=0.5, bright=3000, decay=8.0):
    """Marimba-ish: sine + soft triangle partial + short mallet transient."""
    t = tt(d)
    f = float(midi(m))
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30) + 0.2 * np.sin(2 * np.pi * f * 2 * t)
    x = x * np.exp(-t * decay)
    x += lp(rng.standard_normal(len(t)), bright) * np.exp(-t * 300) * 0.15
    return fades(x * 0.35, 0.001, 0.03)


def pad(notes, d, cutoff=1800, detune=0.12, voices=5, attack=0.4, release=0.5, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((int(d * SR), 2))
    for m in notes:
        for v in range(voices):
            off = (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune
            s = saw(float(midi(m + off)), d, r.random())
            out += pan2(s, ((v / (voices - 1)) * 2 - 1) * 0.8) / (voices * len(notes) ** 0.5)
    out = lp(out, cutoff, 2)
    t = tt(d)
    env = np.minimum(1, t / attack) * np.minimum(1, np.maximum(0, (d - t) / release))
    return out * env[:, None]


def bell(m, d=1.6, index=2.2, ratio=3.5, decay=3.0, amp=0.3):
    t = tt(d)
    f = float(midi(m))
    mod = np.sin(2 * np.pi * f * ratio * t) * index * np.exp(-t * 6)
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * decay)
    return fades(x * amp, 0.001, 0.05)


def blip(f, d=0.08, decay=55, fm=0.0):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t + fm * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 40))
    return fades(x * np.exp(-t * decay) * 0.5, 0.0005, 0.006)


def tick(f=4200, d=0.025, amp=0.8):
    t = tt(d)
    return fades(bp(rng.standard_normal(len(t)), f * 0.7, min(f * 1.4, 20000)) * np.exp(-t * 280) * amp, 0.0002, 0.003)


def thock(f0=190, d=0.14):
    t = tt(d)
    body = sine(f0 * (1 + 0.8 * np.exp(-t * 60)), d) * np.exp(-t * 32)
    click = bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 400) * 0.35
    return fades((body + click) * 0.7, 0.0003, 0.01)


def whoosh(d, f0, f1, q=1.0, shape="bell", gain=1.0):
    t = tt(d)
    x = sweep(rng.standard_normal(len(t)), f0, f1, q)
    p = t / d
    env = {"bell": np.sin(np.pi * p) ** 2, "rise": p ** 2.4, "fall": (1 - p) ** 1.8, "late": np.sin(np.pi * p ** 0.6) ** 2}[shape]
    return fades(x * env * gain * 0.55, 0.002, 0.02)


def zipper(d, f0=2400, f1=4200, rate=55):
    t = tt(d)
    n = sweep(rng.standard_normal(len(t)), f0, f1, 2.2)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t * (1 + 0.6 * t / d)))
    env = np.sin(np.pi * t / d) ** 0.8
    return fades(n * am * env * 0.5, 0.002, 0.01)


def ks_pluck(f, d=1.2, damp=0.996):
    """Karplus-Strong string with a downward bend (the thread pulled taut)."""
    n = int(d * SR)
    period = int(SR / f)
    buf = rng.uniform(-1, 1, period)
    out = np.zeros(n)
    for i in range(n):
        j = i % period
        out[i] = buf[j]
        buf[j] = damp * 0.5 * (buf[j] + buf[(j + 1) % period])
    return fades(lp(out, 2400) * 0.6, 0.001, 0.2)


def impact(d=2.6, root=35):
    t = tt(d)
    f = 30 + 60 * np.exp(-t * 7)
    boom = sine(f, d) * np.exp(-t * 1.6)
    crack = lp(rng.standard_normal(len(t)), 3200) * np.exp(-t * 26) * 0.75
    body = lp(saw(float(midi(root)), d) + saw(float(midi(root + 7)), d, 0.3) + saw(float(midi(root + 13)), d, 0.6), 650) * np.exp(-t * 2.4) * 0.32
    return fades(np.tanh((boom * 1.3 + crack + body) * 1.2) * 0.95, 0.0005, 0.3)


def shimmer(d=1.0, notes=(86, 90, 93, 97, 98, 102), seed=3, amp=0.12):
    r = np.random.default_rng(seed)
    out = np.zeros(int(d * SR))
    for k, m in enumerate(notes):
        o = int(r.uniform(0, 0.12) * SR)
        x = bell(m, d - o / SR, 1.4, 2.0, 5.0 + r.uniform(0, 3), 1.0)
        out[o:o + len(x)] += x
    return out * amp


def make_ir(rt60=1.9, d=2.6, seed=5):
    r = np.random.default_rng(seed)
    t = tt(d)
    ir = r.standard_normal((len(t), 2)) * np.exp(-6.91 * t / rt60)[:, None]
    ir = lp(ir, 6000, 2)
    ir[: int(0.01 * SR)] = 0
    for dly, g in ((0.011, 0.5), (0.019, 0.42), (0.027, 0.35), (0.041, 0.28), (0.058, 0.2)):
        ir[int(dly * SR)] += g * r.choice([-1, 1], 2)
    return ir / np.sqrt((ir ** 2).sum() / 2)


