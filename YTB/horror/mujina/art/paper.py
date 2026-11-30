"""Paper cut-out painter for "Mujina" (Yami Shibai look), numpy + Pillow only.
Works at 2x and downsamples. A Layer is one cut card: smooth filled shapes, watercolour wash with pooled edges,
soft shading and light, pencil hatching, tapered ink lines; put() lays it on the canvas with a thin paper rim and a
drop shadow."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, SS = 1080, 1920, 2
WS, HS = W * SS, H * SS
INK = (24, 19, 20)


def R(s): return np.random.default_rng(s)


def noise(scale, seed):
    small = R(seed).random((max(2, HS // scale), max(2, WS // scale)))
    return np.asarray(Image.fromarray((small * 255).astype('uint8')).resize((WS, HS), Image.BICUBIC), np.float32) / 255


def cr(pts, closed=True, n=10):
    """Catmull-Rom spline through the points."""
    P = list(pts); m = len(P); out = []
    if m < 3: return P
    for i in (range(m) if closed else range(m - 1)):
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]; p1 = P[i]
        p2 = P[(i + 1) % m] if closed else P[i + 1]; p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed: out.append(P[-1])
    return out


def dense(P, step=0.6):
    out = [P[0]]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return out


def sc(P): return [(x * SS, y * SS) for x, y in P]


class Layer:
    def __init__(s, seed):
        s.seed = seed
        s.im = Image.new('RGB', (WS, HS), (0, 0, 0)); s.d = ImageDraw.Draw(s.im)
        s.a = Image.new('L', (WS, HS), 0); s.da = ImageDraw.Draw(s.a)
        s.ink = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); s.di = ImageDraw.Draw(s.ink)
        s.ops = []

    # shapes
    def fill(s, pts, rgb, smooth=True, n=10):
        P = sc(cr(pts, True, n) if smooth else pts); s.d.polygon(P, fill=tuple(rgb)); s.da.polygon(P, fill=255)

    def oval(s, cx, cy, rx, ry, rgb):
        b = ((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS); s.d.ellipse(b, fill=tuple(rgb)); s.da.ellipse(b, fill=255)

    def capsule(s, a, b, r0, r1, rgb):                            # a finger, a limb
        (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        P = [(x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1)]
        P += [(x1 + r1 * math.cos(t), y1 + r1 * math.sin(t)) for t in
              [math.atan2(ny, nx) - math.pi * k / 8 for k in range(1, 8)]]
        P += [(x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0)]
        s.fill(P, rgb, smooth=False); s.oval(x0, y0, r0, r0, rgb)

    # masks for shading
    def _mask(s, pts=None, blur=20, oval=None, smooth=True):
        m = Image.new('L', (WS, HS), 0); dm = ImageDraw.Draw(m)
        if oval:
            cx, cy, rx, ry = oval; dm.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS), fill=255)
        else: dm.polygon(sc(cr(pts) if smooth else pts), fill=255)
        if blur: m = m.filter(ImageFilter.GaussianBlur(blur * SS))
        return np.asarray(m, np.float32) / 255

    def shade(s, pts=None, k=(0.6, 0.6, 0.72), blur=20, oval=None, smooth=True):
        s.ops.append(('mul', s._mask(pts, blur, oval, smooth), k))

    def light(s, pts=None, k=(1.16, 1.12, 1.06), blur=24, oval=None):
        s.ops.append(('mul', s._mask(pts, blur, oval), k))

    def vgrad(s, y0, y1, k0, k1):                                  # vertical light gradient (k is a scalar or rgb)
        t = np.clip((np.arange(HS, dtype=np.float32) / SS - y0) / (y1 - y0), 0, 1)[:, None] * np.ones((1, WS), np.float32)
        s.ops.append(('grad', t, (np.array(k0, np.float32), np.array(k1, np.float32))))

    def hatch(s, pts=None, oval=None, angle=-0.9, gap=7, w=1.3, rgb=INK, strength=0.3, blur=14, seed=0):
        m = s._mask(pts, blur, oval); ys, xs = np.nonzero(m > 0.02)
        if not len(xs): return
        tmp = Image.new('L', (WS, HS), 0); dt = ImageDraw.Draw(tmp); r = R(s.seed * 31 + seed)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); L = math.hypot(x1 - x0, y1 - y0)
        dx, dy = math.cos(angle), math.sin(angle); nx, ny = -dy, dx; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        k = -L / 2
        while k < L / 2:
            ox, oy = cx + nx * k, cy + ny * k; j = r.normal(0, 0.15)
            dt.line((ox - dx * L / 2, oy - dy * L / 2 + j * 20, ox + dx * L / 2, oy + dy * L / 2), fill=int(r.uniform(150, 255)),
                    width=max(1, int(w * SS)))
            k += gap * SS * r.uniform(0.8, 1.2)
        s.ops.append(('mix', np.asarray(tmp, np.float32) / 255 * m * strength, np.array(rgb, np.float32)))

    # ink
    def stroke(s, pts, w=3.0, rgb=INK, smooth=True, taper=True, n=10):
        P = dense(cr(pts, False, n) if (smooth and len(pts) > 2) else list(pts), step=max(0.4, w * 0.25)); L = len(P)
        for i, (x, y) in enumerate(P):
            t = i / max(1, L - 1); ww = w * (0.3 + 0.7 * math.sin(math.pi * t) ** 0.5) if taper else w; r = ww * SS / 2
            s.di.ellipse((x * SS - r, y * SS - r, x * SS + r, y * SS + r), fill=tuple(rgb) + (255,))

    def dot(s, x, y, r, rgb=INK):
        s.di.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=tuple(rgb) + (255,))


def put(cv, lay, rim=2.4, rim_rgb=(150, 145, 134), shadow=(5, 8), shadow_k=0.55, wash=0.06, pool=0.26, cut=True):
    a = np.asarray(lay.a, np.float32) / 255
    rgb = np.asarray(lay.im, np.float32)
    f = 1 + (noise(160, lay.seed) - 0.5) * wash * 2 + (noise(36, lay.seed + 1) - 0.5) * wash * 0.8 \
        + (R(lay.seed + 2).random((HS, WS)).astype(np.float32) - 0.5) * 0.03
    inner = np.asarray(lay.a.filter(ImageFilter.GaussianBlur(6 * SS)), np.float32) / 255
    f *= 1 - pool * np.clip((a - inner) * 2.2, 0, 1)                 # watercolour pooling at the edges
    rgb *= f[..., None]
    for kind, m, k in lay.ops:
        if kind == 'mul': rgb *= 1 - m[..., None] * (1 - np.array(k, np.float32))
        elif kind == 'mix': rgb = rgb * (1 - m[..., None]) + k * m[..., None]
        elif kind == 'grad': rgb *= (k[0] * (1 - m[..., None]) + k[1] * m[..., None]) if k[0].ndim else (k[0] * (1 - m) + k[1] * m)[..., None]
    ia = np.asarray(lay.ink.getchannel('A'), np.float32) / 255
    rgb = rgb * (1 - ia[..., None]) + np.asarray(lay.ink.convert('RGB'), np.float32) * ia[..., None]
    a = np.maximum(a, ia)
    if cut:
        A = Image.fromarray((a * 255).astype('uint8'))
        big = np.asarray(A.filter(ImageFilter.GaussianBlur(rim * SS)), np.float32) / 255
        big = np.clip((big + (noise(5, lay.seed + 3) - 0.5) * 0.12 - 0.06) * 12, 0, 1)
        big = np.maximum(big, a)
        if shadow:
            sh = np.asarray(Image.fromarray((big * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6 * SS)), np.float32) / 255
            sh = np.roll(np.roll(sh, shadow[1] * SS, 0), shadow[0] * SS, 1)
            cv *= (1 - sh * shadow_k)[..., None]
        rimc = np.array(rim_rgb, np.float32) * (0.92 + 0.08 * noise(8, lay.seed + 4))[..., None]
        cv[:] = cv * (1 - big[..., None]) + rimc * big[..., None]
    cv[:] = cv * (1 - a[..., None]) + rgb * a[..., None]


def background(top, bot, seed, blotch=0.18):
    t = np.linspace(0, 1, HS, dtype=np.float32)[:, None, None]
    cv = (np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t) * np.ones((1, WS, 1), np.float32)
    cv *= (1 + (noise(90, seed) - 0.5) * blotch * 2 + (noise(20, seed + 1) - 0.5) * blotch * 0.6)[..., None]
    return cv


def glow(cv, cx, cy, r, rgb, strength=0.5):
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    g = np.exp(-((xx - cx * SS) ** 2 + (yy - cy * SS) ** 2) / (2 * (r * SS) ** 2)) * strength
    cv[:] = 255 - (255 - cv) * (1 - g[..., None] * np.array(rgb, np.float32) / 255)


def finish(cv, path, vig=0.7, sepia=0.12, contrast=1.06):
    im = Image.fromarray(np.clip(cv, 0, 255).astype('uint8')).resize((W, H), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    a = a * (1 - sepia) + (lum[..., None] * np.array([1.06, 0.98, 0.84], np.float32)) * sepia
    a = (a - 128) * contrast + 128
    yy, xx = np.mgrid[0:H, 0:W]; v = np.hypot((xx - W / 2) / (W * 0.6), (yy - H / 2) / (H * 0.56))
    a *= (1 - vig * np.clip(v - 0.4, 0, 1) ** 1.2)[..., None]
    a += R(5).normal(0, 2.5, (H, W, 1))
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); im.save(path); return im


def sprite(lay, rim=2.4, rim_rgb=(150, 145, 134), shadow=(5, 8), shadow_k=0.55, wash=0.06, pool=0.26, cut=True):
    """The same card as put(), but on a transparent sheet at 2x: returns (RGBA image cropped to the card, (ox, oy) in 2x px).
    The drop shadow and the paper rim are part of the sprite, so a moving piece carries its own shadow."""
    a = np.asarray(lay.a, np.float32) / 255
    rgb = np.asarray(lay.im, np.float32)
    f = 1 + (noise(160, lay.seed) - 0.5) * wash * 2 + (noise(36, lay.seed + 1) - 0.5) * wash * 0.8 \
        + (R(lay.seed + 2).random((HS, WS)).astype(np.float32) - 0.5) * 0.03
    inner = np.asarray(lay.a.filter(ImageFilter.GaussianBlur(6 * SS)), np.float32) / 255
    f *= 1 - pool * np.clip((a - inner) * 2.2, 0, 1)
    rgb *= f[..., None]
    for kind, m, k in lay.ops:
        if kind == 'mul': rgb *= 1 - m[..., None] * (1 - np.array(k, np.float32))
        elif kind == 'mix': rgb = rgb * (1 - m[..., None]) + k * m[..., None]
        elif kind == 'grad': rgb *= (k[0] * (1 - m[..., None]) + k[1] * m[..., None]) if k[0].ndim else (k[0] * (1 - m) + k[1] * m)[..., None]
    ia = np.asarray(lay.ink.getchannel('A'), np.float32) / 255
    rgb = rgb * (1 - ia[..., None]) + np.asarray(lay.ink.convert('RGB'), np.float32) * ia[..., None]
    a = np.maximum(a, ia)
    C = np.zeros((HS, WS, 3), np.float32); Al = np.zeros((HS, WS), np.float32)   # premultiplied, bottom to top
    if cut:
        A = Image.fromarray((a * 255).astype('uint8'))
        big = np.asarray(A.filter(ImageFilter.GaussianBlur(rim * SS)), np.float32) / 255
        big = np.clip((big + (noise(5, lay.seed + 3) - 0.5) * 0.12 - 0.06) * 12, 0, 1)
        big = np.maximum(big, a)
        if shadow:
            sh = np.asarray(Image.fromarray((big * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6 * SS)), np.float32) / 255
            dx, dy = shadow[0] * SS, shadow[1] * SS                  # shift without wrapping round the edges
            Al = np.zeros_like(sh); Al[dy:, dx:] = sh[:HS - dy, :WS - dx]; Al *= shadow_k
        rimc = np.array(rim_rgb, np.float32) * (0.92 + 0.08 * noise(8, lay.seed + 4))[..., None]
        C = rimc * big[..., None] + C * (1 - big[..., None]); Al = big + Al * (1 - big)
    C = np.clip(rgb, 0, 255) * a[..., None] + C * (1 - a[..., None]); Al = a + Al * (1 - a)
    out = np.dstack([C / np.maximum(Al, 1e-4)[..., None], Al * 255])
    ys, xs = np.nonzero(Al > 1 / 255)
    if not len(xs): return Image.new('RGBA', (1, 1)), (0, 0)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return Image.fromarray(np.clip(out[y0:y1, x0:x1], 0, 255).astype('uint8'), 'RGBA'), (int(x0), int(y0))
