"""SCP-007's planet, painted live: a turning globe with oceans, two continents, moving clouds, a day/night side,
city lights that come on, and a war that burns one continent dark.
    planet_img(diam, rot, t, lights=0..1, burn=0..1, signal=0..1) -> RGBA uint8 (diam x diam)"""
import math
import numpy as np
from PIL import Image

TW, TH = 1024, 512
rng = np.random.default_rng(7007)


def _noise(oct_=5, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((TH, TW), np.float32)
    for o in range(oct_):
        gw, gh = 4 * 2 ** o, 2 * 2 ** o
        g = r.random((gh + 1, gw)).astype(np.float32); g = np.concatenate([g, g[:, :1]], 1)            # wraps east-west
        im = Image.fromarray(g).resize((TW + TW // gw, TH), Image.BICUBIC)
        out += np.asarray(im)[:, :TW] / 2 ** o
    w = 0.5 - 0.5 * np.cos(np.linspace(0, 2 * math.pi, TW, endpoint=False))[None, :]                   # hide the east-west seam
    out = out * w + np.roll(out, TW // 2, 1) * (1 - w)
    out -= out.min(); out /= out.max()
    return np.clip((out - 0.5) * 1.6 + 0.5, 0, 1)


H_ = _noise(6, 1)
lat = np.linspace(-1, 1, TH)[:, None]
_HL = H_ - 0.08 * np.abs(lat) ** 2; SEA = np.percentile(_HL, 60); LAND = _HL > SEA                         # two odd continents
LON = np.linspace(0, 2 * math.pi, TW, endpoint=False)[None, :] * np.ones((TH, 1))
COAST = np.clip(1 - np.abs(_HL - SEA) * 12, 0, 1)
base = np.zeros((TH, TW, 3), np.float32)
deep, shallow = np.array([18, 50, 120], np.float32), np.array([40, 110, 170], np.float32)
base[:] = deep + (shallow - deep) * np.clip((_HL - SEA + 0.25) / 0.25, 0, 1)[..., None]
green, brown = np.array([70, 120, 60], np.float32), np.array([150, 130, 80], np.float32)
landc = green + (brown - green) * np.clip((_HL - SEA - 0.12) * 6, 0, 1)[..., None]
base = np.where(LAND[..., None], landc, base)
ice = np.clip((np.abs(lat) - 0.85) * 8, 0, 1)
base = base + (np.array([235, 240, 245], np.float32) - base) * ice[..., None]
CLOUD = _noise(6, 2)
# the cities: points on land, crowded on coasts
city = np.zeros((TH, TW), np.float32)
ys, xs = np.nonzero(LAND & (np.abs(lat) < 0.75))
pick = rng.choice(len(ys), 2600, replace=False, p=(0.2 + COAST[ys, xs] * 3) / (0.2 + COAST[ys, xs] * 3).sum())
city[ys[pick], xs[pick]] = rng.uniform(0.5, 1.0, len(pick))
city = np.asarray(Image.fromarray(city).resize((TW // 2, TH // 2), Image.BILINEAR).resize((TW, TH), Image.BILINEAR)) * 3.0
city = np.clip(city * 1.5, 0, 1)
# the war: one continent (the one around lon 0.3 turns) burns, sweeping east
_lab = LAND.astype(np.uint8)
BURN_LON0, BURN_SPAN = 0.15 * 2 * math.pi, 0.45 * 2 * math.pi
burn_zone = LAND & (LON > BURN_LON0) & (LON < BURN_LON0 + BURN_SPAN)
burn_pos = np.clip((LON - BURN_LON0) / BURN_SPAN, 0, 1)
FIRE = (rng.random((TH, TW)) < 0.004) & burn_zone

_GRID = {}


def _grid(d):
    if d not in _GRID:
        y, x = np.mgrid[0:d, 0:d].astype(np.float32); x = (x + 0.5) / d * 2 - 1; y = (y + 0.5) / d * 2 - 1
        r2 = x * x + y * y; inside = r2 <= 1; z = np.sqrt(np.clip(1 - r2, 0, 1))
        la = np.arcsin(np.clip(y, -1, 1)); lo = np.arctan2(x, z)
        L = np.array([-0.55, -0.45, 0.7]); L /= np.linalg.norm(L)
        sun = x * L[0] + y * L[1] + z * L[2]
        rim = np.clip((np.sqrt(r2) - 0.9) / 0.1, 0, 1) ** 2 * inside
        halo = np.clip(1 - (np.sqrt(r2) - 1) / 0.035, 0, 1) ** 2 * (r2 > 1)
        _GRID[d] = (inside, la, lo, sun, rim, halo, np.sqrt(r2))
    return _GRID[d]


def planet_img(d, rot, t, lights=0.0, burn=0.0, signal=0.0, day=1.0):
    """d: diameter in px. rot: radians. lights: how lit their cities are. burn: how far the war has spread (0..1).
    signal: how strongly the lit cities blink together. day: 1 = sunlit half, lower = more of it in night."""
    inside, la, lo, sun, rim, halo, rr = _grid(d)
    ty = ((la / math.pi + 0.5) * (TH - 1)).astype(np.int32)
    tx = (((lo + rot) / (2 * math.pi)) % 1.0 * TW).astype(np.int32) % TW
    col = base[ty, tx].copy()
    # the war: burnt land goes black-brown; a front of fires
    if burn > 0:
        bz = burn_zone[ty, tx] & (burn_pos[ty, tx] <= burn)
        col = np.where(bz[..., None], col * 0.08 + np.array([18, 10, 8], np.float32), col)
        front = burn_zone[ty, tx] & (np.abs(burn_pos[ty, tx] - burn) < 0.025) & (burn < 1)
        flick = 0.6 + 0.4 * math.sin(t * 23)
        col = np.where(front[..., None], col + np.array([255, 90, 20], np.float32) * 0.45 * flick, col)
        fi = FIRE[ty, tx] & bz
        col = np.where(fi[..., None], np.array([255, 120, 40], np.float32) * (0.5 + 0.5 * math.sin(t * 17)), col)
    cx = (((lo + rot * 1.35 + t * 0.05) / (2 * math.pi)) % 1.0 * TW).astype(np.int32) % TW
    cl = np.clip((CLOUD[ty, cx] - 0.55) * 3.2, 0, 1)
    if burn > 0: cl = np.maximum(cl, (burn_zone[ty, tx] & (burn_pos[ty, tx] <= burn)) * 0.25)          # smoke
    col = col + (np.array([245, 245, 250], np.float32) - col) * cl[..., None] * 0.85
    shade = np.clip(sun * 1.25 * day + 0.1 + (day - 1) * 0.6, 0.04, 1.15)
    col = col * shade[..., None]
    night = np.clip(0.35 - sun * 1.4 * day, 0, 1)
    if lights > 0:
        cv = city[ty, tx] * lights * (1 - cl * 0.7)
        if burn > 0: cv = cv * (1 - (burn_zone[ty, tx] & (burn_pos[ty, tx] <= burn)))
        if signal > 0: cv = cv * (1 - signal + signal * (0.5 + 0.5 * math.copysign(1, math.sin(t * 9))))
        col = col + np.array([255, 205, 120], np.float32) * (cv * (0.35 + night * 2.6))[..., None]
    col = col + np.array([120, 180, 255], np.float32) * (rim * 0.55)[..., None]                              # the thin glowing air
    out = np.zeros((d, d, 4), np.float32)
    out[..., :3] = np.clip(col, 0, 255); out[..., 3] = inside * 255
    hal = halo * 0.6
    out[..., :3] = np.where((hal > 0)[..., None], np.array([120, 180, 255], np.float32), out[..., :3]); out[..., 3] = np.maximum(out[..., 3], hal * 110)
    return out.astype(np.uint8)


def paste(a, img, sx, sy, alpha=1.0):
    """composite an RGBA planet onto a float RGB frame a (H, W, 3), centred at screen (sx, sy)"""
    d = img.shape[0]; H, W = a.shape[:2]
    x0, y0 = int(round(sx - d / 2)), int(round(sy - d / 2))
    ax0, ay0, ax1, ay1 = max(x0, 0), max(y0, 0), min(x0 + d, W), min(y0 + d, H)
    if ax1 <= ax0 or ay1 <= ay0: return
    p = img[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0].astype(np.float32)
    k = p[..., 3:4] / 255 * alpha
    a[ay0:ay1, ax0:ax1] = a[ay0:ay1, ax0:ax1] * (1 - k) + p[..., :3] * k


if __name__ == '__main__':
    import sys, os
    ims = [planet_img(500, r, 3.0, lights=l, burn=b, day=dy) for r, l, b, dy in ((0.3, 0, 0, 1), (2.0, 1, 0, 0.75), (2.4, 1, 0.5, 0.75), (2.4, 1, 1, 0.75))]
    S = Image.new('RGB', (2000, 500))
    for i, im in enumerate(ims): S.paste(Image.fromarray(im[..., :3]), (i * 500, 0))
    S.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'planet_test.jpg'))
