"""The world the phone lies in: a linen duvet at night, built from code (no photos).

    python3 tools/ground.py   -> film/plates/duvet_moon.jpg   fabric lit by faint window light (top left)
                                 film/plates/duvet_phone.jpg  fabric lit by the phone screen (grayscale, tinted live in CSS)

World plate: 3000 x 1800 CSS px, rendered at 1.5x (4500 x 2700) so camera push-ins keep some weave.
The phone lies at the plate centre, rotated PHONE_ROT degrees (must match film/film.js).
"""
import numpy as np
from PIL import Image
from scipy import ndimage

DENS = 1.5
WW, WH = 3000, 1800
W, H = int(WW * DENS), int(WH * DENS)
PHONE = dict(cx=WW / 2, cy=WH / 2, w=393, h=852, rot=-7.0)  # world px; keep in sync with film.js
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def blur_noise(sigma, amp=1.0, seed=0):
    r = np.random.default_rng(seed)
    n = r.standard_normal((H // 4, W // 4)).astype(np.float32)
    n = ndimage.gaussian_filter(n, sigma / 4)
    n = ndimage.zoom(n, 4, order=3)[:H, :W]
    return n / (n.std() + 1e-9) * amp


# ---------------------------------------------------------------- height field: soft folds, creases, a pillow (no pebbles:
# fabric relief is large and smooth; the weave lives in the albedo)
h = 1.2 * blur_noise(300 * DENS, 1.0, 1) + 0.4 * blur_noise(120 * DENS, 1.0, 2)
for i in range(11):
    cx, cy = rng.uniform(-0.1, 1.1) * W, rng.uniform(-0.1, 1.1) * H
    th = rng.uniform(0, np.pi)
    L = rng.uniform(1000, 2800) * DENS
    w = rng.uniform(60, 190) * DENS
    a = rng.uniform(1.4, 3.2) * rng.choice([-1, 1], p=[0.35, 0.65])
    dx, dy = xx - cx, yy - cy
    u = dx * np.cos(th) + dy * np.sin(th)
    v = -dx * np.sin(th) + dy * np.cos(th)
    taper = np.clip(1 - (u / (L / 2)) ** 2, 0, 1) ** 1.2
    bend = 0.00012 / DENS * u ** 2 * rng.uniform(-1, 1)  # folds curve a little
    h += a * np.exp(-((v - bend) ** 2) / (2 * w ** 2)) * taper
for i in range(6):  # a few sharper creases where the duvet folds over itself
    cx, cy = rng.uniform(0, W), rng.uniform(0, H)
    th = rng.uniform(0, np.pi)
    L = rng.uniform(500, 1300) * DENS
    w = rng.uniform(10, 22) * DENS
    dx, dy = xx - cx, yy - cy
    u = dx * np.cos(th) + dy * np.sin(th)
    v = -dx * np.sin(th) + dy * np.cos(th)
    taper = np.clip(1 - (u / (L / 2)) ** 2, 0, 1) ** 2
    h -= 0.55 * np.exp(-(v ** 2) / (2 * w ** 2)) * taper
# mid-scale wrinkles: what makes it read as cotton rather than satin
def aniso_noise(sx, sy, seed):
    r = np.random.default_rng(seed)
    n = r.standard_normal((H // 2, W // 2)).astype(np.float32)
    n = ndimage.gaussian_filter(n, (sy / 2, sx / 2))
    n = ndimage.zoom(n, 2, order=1)[:H, :W]
    return n / (n.std() + 1e-9)


h += 0.07 * aniso_noise(46 * DENS, 15 * DENS, 8) + 0.035 * aniso_noise(14 * DENS, 30 * DENS, 9)
# pillow: a big raised soft shape off the top-left corner
pc = np.array([-140.0, -300.0]) * DENS
d = np.hypot((xx - pc[0]) / 1.3, yy - pc[1]) / (820 * DENS)
h += 9.0 * np.clip(1 - d ** 2, 0, 1) ** 1.4
# the phone presses a shallow dip into the duvet
pr = np.radians(PHONE['rot'])
px, py = PHONE['cx'] * DENS, PHONE['cy'] * DENS
u = (xx - px) * np.cos(pr) + (yy - py) * np.sin(pr)
v = -(xx - px) * np.sin(pr) + (yy - py) * np.cos(pr)
inside = np.exp(-np.clip(np.abs(u) - PHONE['w'] * DENS / 2, 0, None) ** 2 / (2 * (70 * DENS) ** 2)) * np.exp(-np.clip(np.abs(v) - PHONE['h'] * DENS / 2, 0, None) ** 2 / (2 * (70 * DENS) ** 2))
h -= 0.9 * inside

k = 30.0  # bumpiness
gy, gx = np.gradient(h)
nx, ny, nz = -k * gx, -k * gy, np.ones_like(h)
nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
nx, ny, nz = nx / nl, ny / nl, nz / nl

# ---------------------------------------------------------------- albedo: light linen, weave, slubs
period = 4.4 * DENS
warp = blur_noise(30 * DENS, 0.9, 4)
weave = 0.5 * (np.sin(2 * np.pi * (xx + warp) / period) * np.sin(2 * np.pi * (yy - warp) / period))
row = ndimage.gaussian_filter1d(rng.standard_normal(H), 1.2)[:, None]
col = ndimage.gaussian_filter1d(rng.standard_normal(W), 1.2)[None, :]
slub = 0.5 * (row * blur_noise(160 * DENS, 1, 5) + col * blur_noise(160 * DENS, 1, 6))
alb = 0.8 * (1 + 0.06 * weave + 0.04 * slub)

# ---------------------------------------------------------------- light 1: faint moonlight from a window, top left
L1 = np.array([-0.55, -0.42, 0.72]); L1 /= np.linalg.norm(L1)
lam1 = np.clip(nx * L1[0] + ny * L1[1] + nz * L1[2], 0, 1)
win = np.clip(1.15 - np.hypot(xx / W - 0.05, yy / H - 0.0) / 1.25, 0, 1) ** 1.6
moon = alb * (0.18 + 0.82 * lam1 ** 1.3) * win

# ---------------------------------------------------------------- light 2: the phone screen (an area light just above the duvet)
lit = np.zeros_like(h)
hz = h * 9.0  # height in px for the light vector
for gu in np.linspace(-0.42, 0.42, 4):
    for gv in np.linspace(-0.46, 0.46, 7):
        sx = px + (gu * PHONE['w'] * DENS) * np.cos(pr) - (gv * PHONE['h'] * DENS) * np.sin(pr)
        sy = py + (gu * PHONE['w'] * DENS) * np.sin(pr) + (gv * PHONE['h'] * DENS) * np.cos(pr)
        sz = 28.0 * DENS
        vx, vy, vz = sx - xx, sy - yy, sz - hz
        dd = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2) + 1e-6
        lam = np.clip((nx * vx + ny * vy + nz * vz) / dd, 0, 1)
        lit += lam * 1.0 / (1 + (dd / (190 * DENS)) ** 2.2)
lit *= alb
lit /= np.percentile(lit[inside < 0.5], 99.7)
lit = np.clip(lit, 0, 1)


def save(a, name, gamma=1 / 2.2):
    im = Image.fromarray((np.clip(a, 0, 1) ** gamma * 255).astype(np.uint8), 'L')
    im.save(f'film/plates/{name}', quality=88, optimize=True)


save(moon / max(moon.max(), 1e-6), 'duvet_moon.jpg')
save(lit, 'duvet_phone.jpg')
print('plates', W, 'x', H)
