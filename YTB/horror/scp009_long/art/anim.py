"""The paper animator for SCP-009 RED ICE (long-form, 16:9, 1920x1080). Pieces from sets.py; the frost, readouts, steam, flames,
the clock, the molecule, the phase chart, the universes, the veins and every light are drawn live. Engine from episodes 2 to 8. Shots follow ../shotlist.txt;
times come from the narration (voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, 'out', 'sprites'); VO = os.path.join(HERE, '..', 'voice')
W, H = 1920, 1080
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, 'layout_en.json')))}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
END = LAY['END']['start']
FI, FC, FCB = 'C:/Windows/Fonts/impact.ttf', 'C:/Windows/Fonts/cour.ttf', 'C:/Windows/Fonts/courbd.ttf'
FLU, FH, FD = 'C:/Windows/Fonts/lucon.ttf', 'C:/Windows/Fonts/segoepr.ttf', 'C:/Windows/Fonts/consolab.ttf'


def W_(w, after=0.0):
    """time of the first word starting with w, after a given time"""
    return next(x[1] for x in WORDS if x[0].lower().strip('.,:;?!"').startswith(w.lower()) and x[1] >= after)


def T(w, after): return W_(w, after) - 0.05
def step(t, fps=12): return math.floor(t * fps) / fps
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def ramp(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)
def lerp3(c0, c1, x): return tuple(lerp(a, b, x) for a, b in zip(c0, c1))
def pulse(t, a, b): return ramp(t, a, b) * (1 - ramp(t, b, b + (b - a)))
def mv(c0, c1, u, d): return lerp3(c0, c1, ease(u / d))


def path(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t <= t1: return lerp3(c0, c1, ease(ramp(t, t0, t1)))
    return keys[-1][1]


def hand_held(cam, t, a=6.0):
    cx, cy, z = cam
    dx = a * (math.sin(t * 1.3) + 0.5 * math.sin(t * 3.7 + 1) + 0.25 * math.sin(t * 9.1)) / z
    dy = a * (math.sin(t * 1.1 + 2) + 0.5 * math.sin(t * 4.3) + 0.25 * math.sin(t * 8.3 + 1)) / z
    return (cx + dx, cy + dy, z)


# ---------------------------------------------------------------- pieces and camera (the engine of episodes 2-7)
_SETS = {}


def load(name):
    if name not in _SETS:
        d = os.path.join(SP, name); meta = json.load(open(os.path.join(d, 'meta.json')))
        pcs = {k: (Image.open(os.path.join(d, k + '.png')).convert('RGBA'), tuple(v)) for k, v in meta['pieces'].items()}
        _SETS[name] = (Image.open(os.path.join(d, 'plate.jpg')).convert('RGBA'), pcs, meta.get('pivots', {}), meta.get('depth', {}), meta)
    return _SETS[name]


def P(name, dx=0.0, dy=0.0, s=1.0, sx=None, sy=None, rot=0.0, pivot=None, alpha=1.0, set_=None, depth=None, blur=0):
    return dict(name=name, dx=dx, dy=dy, sx=s if sx is None else sx, sy=s if sy is None else sy, rot=rot, pivot=pivot, alpha=alpha, set=set_,
                depth=depth, blur=blur)


def clamp(cam):
    cx, cy, z = cam; z = max(z, 1.0); hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), W - hw), min(max(cy, hh), H - hh), z)


def draw(canvas, img, off, p, cam):
    cx, cy, z = cam; sx, sy, r = p['sx'], p['sy'], math.radians(p['rot']); px, py = p['pivot'] or (960, 540)
    c, s = math.cos(r), math.sin(r)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]]); M = z * A / 2.0
    b = z * (-A @ np.array([px, py]) + np.array([px + p['dx'], py + p['dy']]) - np.array([cx, cy])) + np.array([W / 2, H / 2])
    b = b + M @ np.array(off, float)
    if abs(np.linalg.det(M)) < 1e-9: return
    Mi = np.linalg.inv(M); iw, ih = img.size
    corners = np.array([[0, 0], [iw, 0], [0, ih], [iw, ih]], float) @ M.T + b
    x0, y0 = np.floor(corners.min(0)).astype(int); x1, y1 = np.ceil(corners.max(0)).astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    o = -Mi @ (b - np.array([x0, y0]))
    im = img.transform((x1 - x0, y1 - y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], o[0], Mi[1, 0], Mi[1, 1], o[1]), resample=Image.BILINEAR)
    if p['blur']: im = im.filter(ImageFilter.GaussianBlur(p['blur']))
    if p['alpha'] < 1: im.putalpha(im.getchannel('A').point(lambda v, k=p['alpha']: int(v * k)))
    canvas.alpha_composite(im, (x0, y0))


def compose(setname, cam, pieces, plate=True, bg=(0, 0, 0), free=False):
    pl, pcs, piv, dep, _ = load(setname); cam = cam if free else clamp(cam)
    cv = Image.new('RGBA', (W, H), bg + (255,))
    if plate: draw(cv, pl, (0, 0), P('plate'), cam)
    for p in pieces:
        if p is None or p.get('alpha', 1) <= 0: continue
        if callable(p.get('fn')): p['fn'](cv, cam); continue
        src = load(p['set']) if p['set'] else (pl, pcs, piv, dep)
        img, off = src[1][p['name']]
        if p['pivot'] is None: p['pivot'] = src[2].get(p['name'], (960, 540))
        d = p['depth'] if p['depth'] is not None else src[3].get(p['name'], 1.0)
        if d != 1.0: p = dict(p, dx=p['dx'] - (cam[0] - 960) * (d - 1) * 0.6, dy=p['dy'] - (cam[1] - 540) * (d - 1) * 0.6)
        draw(cv, img, off, p, cam)
    return cv


def arr(cv): return np.asarray(cv.convert('RGB'), np.float32)
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def to_screen(x, y, cam): cx, cy, z = cam; return (x - cx) * z + W / 2, (y - cy) * z + H / 2


def glow(a, x, y, r, rgb, k, cam):
    sx, sy = to_screen(x, y, cam); rr = max(1.0, r * cam[2])
    x0, x1, y0, y1 = int(max(0, sx - 3 * rr)), int(min(W, sx + 3 * rr)), int(max(0, sy - 3 * rr)), int(min(H, sy + 3 * rr))
    if x1 <= x0 or y1 <= y0: return
    g = np.exp(-((XX[y0:y1, x0:x1] - sx) ** 2 + (YY[y0:y1, x0:x1] - sy) ** 2) / (2 * rr * rr)) * k
    a[y0:y1, x0:x1] = 255 - (255 - a[y0:y1, x0:x1]) * (1 - g[..., None] * np.array(rgb, np.float32) / 255)


VIG = {}


def grade(a, t, contrast=1.08, vig=0.75, tint=(1.0, 0.97, 0.94), shake=0.0):
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    a = a * 0.9 + (lum[..., None] * np.array([1.06, 0.98, 0.84], np.float32)) * 0.1
    a = a * np.array(tint, np.float32); a = (a - 128) * contrast + 128
    if vig not in VIG:
        vv = np.hypot((XX - W / 2) / (W * 0.6), (YY - H / 2) / (H * 0.56)); VIG[vig] = (1 - vig * np.clip(vv - 0.4, 0, 1) ** 1.2)[..., None]
    a *= VIG[vig]
    a += np.random.default_rng(int(step(t, 12) * 12)).normal(0, 3.0, (H, W, 1)).astype(np.float32)
    if shake:
        r = np.random.default_rng(int(step(t, 24) * 24) + 7); dx, dy = (r.uniform(-1, 1, 2) * shake).astype(int)
        a = np.roll(np.roll(a, dy, 0), dx, 1)
    return np.clip(a, 0, 255)


def text(cv, cam, x, y, s, size, fill, font=FI, anchor='mm', alpha=1.0, rot=0):
    if alpha <= 0 or not s: return
    sx, sy = to_screen(x, y, cam); f = ImageFont.truetype(font, max(6, int(size * cam[2])))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((sx, sy), s, font=f, fill=tuple(int(v) for v in fill) + (int(255 * alpha),), anchor=anchor)
    if rot: lay = lay.rotate(rot, Image.BICUBIC, center=(sx, sy))
    cv.alpha_composite(lay)


def xfade(a0, a1, k): return a0 * (1 - k) + a1 * k


BLACK = np.zeros((H, W, 3), np.float32) + 3
WHITE = np.zeros((H, W, 3), np.float32) + 250
CAM0 = (960, 540, 1.0)


def blank(): return Image.new('RGBA', (W, H), (4, 4, 4, 255))
def slam(t, t0, dur=0.2): return ramp(t, t0, t0 + dur)


def stamp_on(cv, name, t, t0, pivot=(960, 540), cam=CAM0, s1=1.0):
    k = slam(t, t0)
    if k <= 0: return 0.0
    im, off = load('file')[1][name]
    draw(cv, im, off, P(name, s=lerp(1.6, 1.0, k) * s1, alpha=k, pivot=pivot), cam)
    return k


def hms(sec): sec = int(sec); return '%02d:%02d:%02d' % (sec // 3600, (sec // 60) % 60, sec % 60)


def words(cv, cam, items, t, size=150, y=540, col=(236, 230, 216)):
    cur = [w for t0, w in items if t >= t0]
    if cur:
        t0 = max(a for a, w in items if t >= a); k = slam(t, t0, 0.12)
        text(cv, cam, 960, y, cur[-1], size * lerp(1.3, 1.0, k), col, FI, alpha=k)


def card(t, n, title, t0, t1):
    k = ramp(t, t0, t0 + 0.5) * (1 - ramp(t, t1 - 0.5, t1)); cv = blank(); s = lerp(1.04, 1.0, ramp(t, t0, t1))
    cam = (960, 540, s)
    text(cv, cam, 960, 440, f'CHAPTER {n}', 40, (200, 40, 36), FCB)
    text(cv, cam, 960, 540, title, 120, (236, 230, 216), FI)
    d = ImageDraw.Draw(cv); L = 520 * ease(ramp(t, t0 + 0.2, t0 + 1.2)); d.rectangle((960 - L, 620, 960 + L, 626), fill=(190, 30, 30, 255))
    return grade(xfade(BLACK, arr(cv), k), t, vig=0.9)


def wobble(a, t, amp=8.0):
    out = a.copy()
    for y0 in range(0, H, 12):
        dx = int(amp * math.sin(y0 * 0.03 + t * 6)); out[y0:y0 + 12] = np.roll(a[y0:y0 + 12], dx, 1)
    return out


def lightmul(a, lights, cam, amb=0.04):
    c = clamp(cam); L = np.full((H, W), amb, np.float32)
    for x, y, r, k in lights:
        if k <= 0: continue
        sx, sy = to_screen(x, y, c); rr = max(1.0, r * c[2])
        x0, x1, y0, y1 = int(max(0, sx - 3 * rr)), int(min(W, sx + 3 * rr)), int(max(0, sy - 3 * rr)), int(min(H, sy + 3 * rr))
        if x1 <= x0 or y1 <= y0: continue
        L[y0:y1, x0:x1] += np.exp(-((XX[y0:y1, x0:x1] - sx) ** 2 + (YY[y0:y1, x0:x1] - sy) ** 2) / (2 * rr * rr)) * k
    return a * np.clip(L, 0, 1.3)[..., None]


def put_piece(cv, setname, name, cam, **kw):
    im, off = load(setname)[1][name]; draw(cv, im, off, P(name, **kw), clamp(cam))


def flick(t, f=9.0): return 0.85 + 0.15 * (math.sin(t * f) * math.sin(t * f * 0.37) > -0.3)


def bigwords(t, t0, s, col=(236, 230, 216), size=150, bg=None):
    cv = img(bg).convert('RGBA') if bg is not None else blank(); k = slam(t, t0, 0.12)
    text(cv, CAM0, 960, 540, s, size * lerp(1.3, 1.0, k), col, FI, alpha=k)
    return grade(arr(cv), t, vig=0.9, shake=5 * pulse(t, t0, t0 + 0.2))


def fn(f): return dict(fn=f, alpha=1.0)


def live_text(x, y, s, size, col, font=FD, anchor='mm', alpha=1.0):
    """a piece that writes text at world (x, y) through the camera"""
    return fn(lambda cv, cam: text(cv, clamp(cam), x, y, s, size, col, font, anchor, alpha))


COOL = np.array([0.86, 0.92, 1.0], np.float32); NIGHT = np.array([0.55, 0.62, 0.85], np.float32); SICKG = np.array([0.92, 1.0, 0.86], np.float32)
WHITE_HOT = (255, 250, 236); REDL = (255, 50, 40)



WARM = np.array([1.06, 0.94, 0.80], np.float32); ICEB = (236, 90, 110); ICEC = (255, 214, 220)


# ---------------------------------------------------------------- live frost: fern branches that grow with k (0..1)
_FROST = {}


def frost_tree(seed, x, y, ang, L, depth=5, spread=0.7, n0=1):
    """segments (x0, y0, x1, y1, b0, b1, w): b = distance from the root, 0..1"""
    g = np.random.default_rng(seed); segs = []
    def grow(x, y, a, l, d, b):
        if d == 0 or l < 6: return
        k = 3 if d > 2 else 2; px, py = x, y
        for q in range(k):
            a2 = a + g.uniform(-0.25, 0.25); nx, ny = px + math.cos(a2) * l / k, py + math.sin(a2) * l / k
            segs.append([px, py, nx, ny, b, b + l / k, d]); b += l / k; px, py = nx, ny
            for sd in (-1, 1):
                if g.uniform() < 0.8: grow(px, py, a2 + sd * spread * g.uniform(0.7, 1.2), l * g.uniform(0.38, 0.55), d - 1, b)
    for i in range(n0): grow(x, y, ang + (i - (n0 - 1) / 2) * 0.5, L, depth, 0.0)
    mx = max(s[5] for s in segs) or 1
    for s in segs: s[4] /= mx; s[5] /= mx
    return segs


def frost(key, seed, x, y, ang, L, depth=5, n0=1):
    if key not in _FROST: _FROST[key] = frost_tree(seed, x, y, ang, L, depth, n0=n0)
    return _FROST[key]


def frost_fn(trees, k, w=4.0, col=ICEB, core=ICEC, alpha=1.0):
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); d = ImageDraw.Draw(cv); A = int(255 * alpha)
        for segs in trees:
            for x0, y0, x1, y1, b0, b1, dp in segs:
                if b0 >= k: continue
                u = min(1.0, (k - b0) / max(1e-6, b1 - b0)); ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                a = to_screen(x0, y0, c); b = to_screen(ex, ey, c); ww = max(1, int(w * (0.45 + 0.14 * dp) * c[2]))
                d.line((a[0], a[1], b[0], b[1]), fill=col + (A,), width=ww + 2)
                d.line((a[0], a[1], b[0], b[1]), fill=core + (A,), width=max(1, ww // 2))
    return fn(f)


def dline(cv, cam, pts, rgb, w, a=255):
    c = clamp(cam); d = ImageDraw.Draw(cv); P_ = [to_screen(x, y, c) for x, y in pts]; d.line(P_, fill=tuple(int(v) for v in rgb) + (int(a),), width=max(1, int(w * c[2])))


def dell(cv, cam, x, y, rx, ry, rgb, a=255, outline=None, w=0):
    c = clamp(cam); d = ImageDraw.Draw(cv); sx, sy = to_screen(x, y, c); rx, ry = rx * c[2], ry * c[2]
    d.ellipse((sx - rx, sy - ry, sx + rx, sy + ry), fill=None if rgb is None else tuple(int(v) for v in rgb) + (int(a),), outline=outline, width=max(1, int(w * c[2])) if w else 0)


# ---------------------------------------------------------------- the sets as views
ICEHAND = load('icehand')[4]


def icehandv(t, cam, k=0.0, shell=0.6, awake=0.0):
    trees = [frost(f'ih{i}', 300 + i, x, y, -0.9 + 0.5 * i, 260, 5) for i, (x, y) in enumerate(ICEHAND['frost'])]
    pcs = [P('hand', dy=1.0 * math.sin(t * 0.6)), P('shell', alpha=shell), frost_fn(trees, k, 5), P('shine', alpha=0.5 * shell)]
    a = arr(compose('icehand', cam, pcs)); a = lightmul(a, [(960, 500, 700, 1.0)], cam, amb=0.3)
    return a


def icefacev(t, cam, blink=None, shell=0.5, k=0.62):
    lids = 0.0
    if blink is not None:
        for b in (blink if isinstance(blink, (list, tuple)) else [blink]): lids = max(lids, pulse(t, b, b + 0.12))
    trees = [frost(f'if{i}', 320 + i, x, y, a_, 520, 6) for i, (x, y, a_) in enumerate(((0, 0, 0.7), (1920, 0, 2.4), (0, 1080, -0.7), (1920, 1080, -2.4)))]
    pcs = [P('face'), P('lids', alpha=lids), P('shell', alpha=shell), frost_fn(trees, k, 6)]
    a = arr(compose('iceface', cam, pcs)); return lightmul(a, [(960, 480, 800, 1.0)], cam, amb=0.35)


TANKM = load('tank')[4]


def tankv(t, cam, temp=-27, units=(1, 1, 1), jets=0.0, alarm=0.0, extra=(), lane=False, tech=False, worker=None, cooler=None, night=0.0, port=1.0):
    pcs = [P('units'), P('tank'), P('readout'),
           live_text(TANKM['read'][0], TANKM['read'][1], '%d °C' % round(temp), 56, (255, 70, 60) if temp > -6 else (120, 220, 255), FD)]
    if cooler is not None: pcs.append(P('cooler', dx=cooler))
    pcs.append(P('line'))
    if lane: pcs.append(P('lane', dy=1.5 * math.sin(t * 1.1)))
    if tech: pcs.append(P('tech', dy=1.5 * math.sin(t * 1.4)))
    if worker is not None: pcs.append(P('worker', dx=worker, dy=-6 * abs(math.sin(t * 5))))
    pcs += list(extra)
    a = arr(compose('tank', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 300, 900, 1.0), (960, 900, 700, 0.5)], cam, amb=lerp(0.45, 0.16, night)) * COOL
    if night: a = a * lerp3((1, 1, 1), NIGHT, night)
    px, py, r = TANKM['port']; glow(a, px, py, r * 0.9, (255, 40, 50), 0.5 * port * (0.85 + 0.15 * math.sin(t * 1.7)), c)
    for i, (x, y) in enumerate(TANKM['leds']):
        if units[i]: glow(a, x, y, 14, (120, 210, 255), 0.9 * units[i], c); glow(a, x, y, 50, (120, 210, 255), 0.25 * units[i], c)
        else: glow(a, x, y, 10, (255, 60, 40), 0.7 * (math.sin(t * 8) > 0), c)
    if jets:
        for q in range(7): glow(a, 700 + q * 90, 300 + 60 * math.sin(t * 9 + q), 120 + 60 * jets, (240, 248, 255), 0.55 * jets, c)
        a = xfade(a, np.clip(a + 120, 0, 255), 0.35 * jets)
    if alarm: a = xfade(a, a * np.array([1.4, 0.5, 0.5], np.float32), alarm * (0.5 + 0.5 * (math.sin(t * 10) > 0)))
    return np.clip(a, 0, 255)


DESIC = load('desic')[4]


def desicv(t, cam, spin=1.0, dark=0.0, stain=1.0, extra=()):
    fx, fy, fr = DESIC['fan']; pcs = [P('fan', rot=(t * 220 * spin) % 360, pivot=(fx, fy)), P('grille'), P('sign'), P('stain', alpha=stain)] + list(extra)
    a = arr(compose('desic', cam, pcs)); a = lightmul(a, [(960, 300, 700, 1.0), (960, 900, 400, 0.4)], cam, amb=0.35)
    if dark: a = a * (1 - 0.6 * dark)
    return a


VILL = load('village')[4]


def villagev(t, cam, run=0.0):
    pcs = [P('hunter', dx=lerp(-700, 400, run), dy=-10 * abs(math.sin(t * 6)))]
    a = arr(compose('village', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 700, 1200, 0.7)], cam, amb=0.35) * NIGHT
    for x, y in VILL['windows']: glow(a, x, y, 30, (255, 190, 100), 0.6, c)
    return a


def shorev(t, cam, suits=False, heads=0.0, bodies=True):
    pcs = [P('boat'), P('bodies', alpha=float(bodies))] + ([P('suits')] if suits else [])
    a = arr(compose('shore', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 380, 1200, 1.0)], cam, amb=0.4) * np.array([0.9, 0.86, 0.95], np.float32)
    if heads:
        for x, y in load('shore')[4]['heads']: glow(a, x, y, 40, (255, 250, 220), 0.9 * heads, c); glow(a, x, y, 260, (255, 240, 200), 0.3 * heads, c)
    return a


def snowv(t, cam, temp=-40.0):
    cx, cy, r = load('snow')[4]['dial']
    def needle(cv, cam):
        ang = math.radians(-135 + (temp + 50) / 5 * 22.5); dline(cv, cam, [(cx, cy), (cx + math.sin(ang) * r * 0.78, cy - math.cos(ang) * r * 0.78)], (190, 20, 24), 8)
        dell(cv, cam, cx, cy, 16, 16, (40, 40, 40))
    a = arr(compose('snow', cam, [P('dial'), fn(needle)])); return lightmul(a, [(960, 500, 900, 1.0)], cam, amb=0.5) * COOL


BENCH = load('bench')[4]


def benchv(t, cam, flask=False, cup=False, puddle=False, crystal=0.0, lighter=False, flame=0.0, blotter=False, stain=0.0, tea_red=0.0, tea_frost=0.0, drop=None):
    pcs = []
    if blotter: pcs += [P('blotter'), P('stain', s=max(0.01, stain), pivot=(960, 850), alpha=float(stain > 0))]
    if puddle: pcs.append(P('puddle', alpha=1 - crystal))
    if crystal: pcs.append(P('crystal', alpha=crystal, s=lerp(0.6, 1.0, crystal), pivot=(960, 800)))
    if flask: pcs.append(P('flask'))
    if cup:
        pcs.append(P('cup'))
        if tea_red: pcs.append(fn(lambda cv, cam: dell(cv, cam, 960, 604, 146 * tea_red, 24 * tea_red, (196, 20, 36))))
        if tea_frost: pcs.append(frost_fn([frost('tea', 340, 960, 604, a_, 120, 4) for a_ in (0, 3.14)], tea_frost, 3))
    if drop is not None: pcs.append(fn(lambda cv, cam: dell(cv, cam, 960, drop, 12, 16, (200, 16, 32))))
    if lighter: pcs.append(P('lighter'))
    a = arr(compose('bench', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 400, 800, 1.0)], cam, amb=0.4) * COOL
    if flame:
        fx, fy = BENCH['flame']; glow(a, fx, fy - 20, 30, (255, 200, 80), 0.9 * flame * flick(t, 23), c); glow(a, fx, fy - 10, 160, (255, 160, 60), 0.3 * flame, c)
    return a


ARM = load('arm')[4]


def armv(t, cam, who='arm', drop=None, shimmer=0.0, k=0.0, crystals=0.0):
    if who == 'dclass':
        a = arr(compose('arm', cam, [P('dclass', dy=1.5 * math.sin(t * 1.3)), P('lamp')])); return lightmul(a, [(960, 500, 600, 1.0)], cam, amb=0.25)
    dx, dy = ARM['drop']; pcs = [P('arm', dy=1.5 * math.sin(t * 0.9))]
    if drop is not None: pcs.append(P('drop', dy=drop))
    trees = [frost(f'arm{i}', 360 + i, dx, dy, a_, 380, 5) for i, a_ in enumerate((0.0, 3.14, 1.4, -1.6))]
    pcs.append(frost_fn(trees, k, 5))
    if crystals: pcs.append(P('crystals', alpha=crystals, s=lerp(0.7, 1.0, crystals), pivot=(960, 660)))
    a = arr(compose('arm', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 600, 700, 1.0)], cam, amb=0.3)
    if shimmer: glow(a, dx, dy, 40, (255, 60, 70), 0.35 * shimmer * (0.8 + 0.2 * math.sin(t * 6)), c)
    return a


def filev(cam, pcs): return arr(compose('file', cam, pcs))


def pagev(t, cam, lit=(0, 0, 0), ring_k=0.0, keter_k=0.0, extra=()):
    pcs = [P('page')] + [P('on_' + n, alpha=lit[i]) for i, n in enumerate(('safe', 'euclid', 'keter'))]
    if ring_k: pcs.append(P('ring', sx=max(0.01, ease(ring_k)), pivot=(960 - 150, 470)))
    if keter_k: pcs.append(P('ring_k', sx=max(0.01, ease(keter_k)), pivot=(1200 - 150, 470)))
    return filev(cam, pcs + list(extra))


def bars_fn(t, items):
    """black bars that slide across lines: (t0, x0, y, x1)"""
    def f(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv)
        for t0, x0, y, x1 in items:
            k = ease(ramp(t, t0, t0 + 0.45))
            if k: a = to_screen(x0, y - 22, c); b = to_screen(x0 + (x1 - x0) * k, y + 22, c); d.rectangle((a[0], a[1], b[0], b[1]), fill=(14, 12, 12, 255))
    return fn(f)


def sheetv(t, cam, name, bars=(), hl=None, dy=0.0, stamps=()):
    pcs = [P(name, dy=dy), bars_fn(t, bars)]
    if hl: pcs.append(P(hl[0], alpha=0.35 * hl[1], dy=dy))
    cv = compose('file', cam, pcs); c = clamp(cam); sh = 0.0
    for nm, t0, piv in stamps:
        stamp_on(cv, nm, t, t0, cam=c, pivot=piv); sh = max(sh, pulse(t, t0, t0 + 0.25))
    return arr(cv), sh


LANEC = {'ok': 0, 'cold': 1, 'half': 2, 'ice': 3}


def lanev(t, cam, state='ok', smile=0.0, shake=0.0, rub=0.0, warm=0.0):
    sh = shake * 3 * math.sin(t * 31); pcs = [P(state, dx=sh, dy=2 * math.sin(t * 0.8))]
    if smile: pcs.append(P('smile', alpha=smile, dx=sh, dy=2 * math.sin(t * 0.8)))
    if rub: pcs.append(P('rub', alpha=rub, dy=6 * math.sin(t * 5) * rub))
    a = arr(compose('lane', cam, pcs)); a = lightmul(a, [(960, 380, 700, 1.0)], cam, amb=0.35)
    return a * (lerp3((1, 1, 1), WARM, warm) if warm else COOL)


BREAK = load('breakroom')[4]


def breakv(t, cam, lane='lane_ok', blanket=1.0, mug=0.0, give=0.0, coat=1.0, heat=0.6, morning=0.0, empty=False, ice_blanket=0.0):
    pcs = [P('poster'), P('coat', alpha=coat), P('kettle'), P('chair')]
    if not empty:
        pcs += [P(lane, dy=(1.5 * math.sin(t * 1.3) if lane == 'lane_ok' else 0)), P('blanket', alpha=blanket), P('blanket_ice', alpha=ice_blanket * 0.85)]
        if mug: pcs.append(P('mug', alpha=mug))
    else:
        pcs += [P('blanket', alpha=blanket)]                                         # the empty chair: no hands, no mug
    pcs.append(P('heater'))
    if give: pcs.append(P('give', dx=lerp(500, 0, ease(give)), dy=lerp(200, 0, ease(give))))
    a = arr(compose('breakroom', cam, pcs)); c = clamp(cam); hx, hy = BREAK['heater']
    a = lightmul(a, [(hx, hy, 700, 0.7 * heat + 0.3), (960, 300, 900, 0.6 + 0.4 * morning)], cam, amb=0.3 + 0.2 * morning) * WARM
    glow(a, hx, hy - 20, 140, (255, 130, 50), 0.45 * heat * (0.92 + 0.08 * math.sin(t * 3)), c)
    kx, ky = BREAK['kettle']; steam(a, t, kx - 100, ky - 90, 0.6 * heat, c)
    if morning: a = xfade(a, a * np.array([0.9, 0.95, 1.08], np.float32), morning)
    return np.clip(a, 0, 255)


def steam(a, t, x, y, k, c):
    if k <= 0: return
    for q in range(4):
        ph = (t * 0.6 + q * 0.25) % 1.0; glow(a, x + 20 * math.sin(t * 2 + q), y - 120 * ph, 26 + 30 * ph, (250, 250, 250), 0.25 * k * (1 - ph), c)


def mugv(t, cam, steam_k=1.0, skin=0.0, frost_k=0.0):
    pcs = [P('mug'), P('tea'), P('skin', alpha=skin), frost_fn([frost('mug', 380, 960, 366, a_, 220, 4) for a_ in (0.0, 3.14)], frost_k, 4), P('hands', dy=2 * math.sin(t * 9) * (1 - skin))]
    a = arr(compose('mug', cam, pcs)); c = clamp(cam); a = lightmul(a, [(1200, 400, 900, 1.0)], cam, amb=0.4) * WARM
    for q in range(5):
        ph = (t * 0.5 + q * 0.2) % 1.0; glow(a, 900 + q * 30 + 30 * math.sin(t * 1.5 + q), 300 - 260 * ph, 40 + 40 * ph, (250, 250, 250), 0.22 * steam_k * (1 - ph), c)
    return np.clip(a, 0, 255)


HANDS = load('hands')[4]


def handsv(t, cam, let=0.0, shimmer=0.0, k=0.0):
    pcs = [P('his')]
    pcs.append(P('hers' if let < 0.5 else 'hers_open', dx=lerp(0, 80, ease(let)), dy=2 * math.sin(t * 1.2)))
    tips = HANDS['tips']; trees = [frost(f'hd{i}', 400 + i, x + 80 * ease(let), y, a_, 200, 4) for i, ((x, y), a_) in enumerate(zip(tips, (0.0, -2.4, 2.4)))]
    pcs.append(frost_fn(trees, k, 4))
    a = arr(compose('hands', cam, pcs)); c = clamp(cam); a = lightmul(a, [(1200, 400, 900, 1.0)], cam, amb=0.35) * WARM
    if shimmer:
        for x, y in tips: glow(a, x + 80 * ease(let), y, 30, (255, 60, 70), 0.35 * shimmer * (0.8 + 0.2 * math.sin(t * 5)), c)
    return np.clip(a, 0, 255)


def glovev(t, cam, split=False, bead=0.0):
    pcs = [P('split' if split else 'glove', dy=2 * math.sin(t * 1.4)), P('bead', alpha=bead, s=lerp(0.4, 1.0, bead), pivot=tuple(load('glove')[4]['bead']), dy=2 * math.sin(t * 1.4))]
    a = arr(compose('glove', cam, pcs)); return lightmul(a, [(900, 500, 800, 1.0)], cam, amb=0.4) * np.array([1.0, 0.92, 0.92], np.float32)


CORR = load('corr')[4]


def corrv(t, cam, k=0.0, red=0.0):
    gx, gy = CORR['gap']; dx_, dy_ = CORR['drain']
    trees = [frost(f'cr{i}', 420 + i, gx + o, gy + 6, 1.57 + o / 300, dy_ - gy + 40, 5) for i, o in enumerate((-60, 0, 60))]
    a = arr(compose('corr', cam, [P('sign'), frost_fn(trees, k, 6)])); c = clamp(cam)
    a = lightmul(a, [(960, 560, 700, 0.8), (960, 800, 300, 0.6)], cam, amb=0.2)
    glow(a, gx, gy, 120, (255, 180, 100), 0.4, c)
    if red: glow(a, dx_, dy_, 80 + 400 * red, (255, 40, 50), 0.4 * red, c)
    return a


def eyev(t, cam, glass=0.35):
    a = arr(compose('eye', cam, [P('wide', dy=2 * math.sin(t * 0.7)), P('glass', alpha=glass)]))
    return lightmul(a, [(960, 500, 700, 1.0)], cam, amb=0.35) * COOL


# ---------------------------------------------------------------- pure graphics: clock, molecule, phases, universes, veins
def dark_cv(rgb=(12, 12, 14)): return Image.new('RGBA', (W, H), rgb + (255,))


def clockv(t, cam, hours=0.0, red=0.0):
    cv = dark_cv(); c = clamp(cam); d = ImageDraw.Draw(cv); cx, cy = to_screen(960, 540, c); r = 330 * c[2]
    d.ellipse((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), fill=(60, 60, 64, 255)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 236, 226, 255))
    for q in range(12):
        a = q / 12 * 2 * math.pi; d.line((cx + math.sin(a) * r * 0.82, cy - math.cos(a) * r * 0.82, cx + math.sin(a) * r * 0.95, cy - math.cos(a) * r * 0.95), fill=(30, 30, 30, 255), width=int(10 if q % 3 == 0 else 5))
    for L_, wd, a in ((0.5, 16, (hours % 12) / 12), (0.8, 9, hours % 1)):
        ang = a * 2 * math.pi; d.line((cx, cy, cx + math.sin(ang) * r * L_, cy - math.cos(ang) * r * L_), fill=(20, 20, 20, 255), width=wd)
    if red: d.pieslice((cx - r * 0.9, cy - r * 0.9, cx + r * 0.9, cy + r * 0.9), -90, -90 + 360 * (hours % 12) / 12, fill=(200, 30, 40, int(90 * red)))
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(190, 20, 24, 255))
    return arr(cv)


def moleculev(t, cam, ring=0.0):
    cv = dark_cv((16, 18, 22)); c = clamp(cam); d = ImageDraw.Draw(cv); a0 = t * 0.4
    O = to_screen(960, 540, c); ro = 150 * c[2]
    for sd in (-1, 1):
        ang = a0 + sd * 0.91; hx, hy = 960 + math.cos(ang) * 290, 540 + math.sin(ang) * 200 + 140
        H_ = to_screen(hx, hy, c); d.line((O[0], O[1], H_[0], H_[1]), fill=(200, 200, 200, 255), width=int(24 * c[2]))
        rh = 90 * c[2]; d.ellipse((H_[0] - rh, H_[1] - rh, H_[0] + rh, H_[1] + rh), fill=(236, 236, 240, 255))
    d.ellipse((O[0] - ro, O[1] - ro, O[0] + ro, O[1] + ro), fill=(210, 30, 44, 255)); d.ellipse((O[0] - ro * 0.5, O[1] - ro * 0.6, O[0] - ro * 0.1, O[1] - ro * 0.2), fill=(250, 120, 130, 255))
    text(cv, c, 960, 540, 'O', 120, (255, 236, 236), FI)
    if ring:
        L_ = ease(ring); d.arc((O[0] - ro * 1.5, O[1] - ro * 1.5, O[0] + ro * 1.5, O[1] + ro * 1.5), -90, -90 + 360 * L_, fill=(255, 220, 60, 255), width=int(10 * c[2]))
        text(cv, c, 960, 820, '[REDACTED]', 70, (255, 220, 60), FCB, alpha=ramp(ring, 0.6, 1.0))
    return arr(cv)


def formsv(t, cam, n=3, t0=0.0):
    """the three forms, all red: a droplet, an ice cube, red steam"""
    cv = dark_cv((14, 10, 12)); c = clamp(cam); d = ImageDraw.Draw(cv)
    for i, (x, lab) in enumerate(((480, 'LIQUID'), (960, 'SOLID'), (1440, 'GAS'))):
        k = ease(ramp(t, t0 + i * 0.6, t0 + i * 0.6 + 0.4)) if i < n else 0
        if not k: continue
        sx, sy = to_screen(x, 500, c); s = 140 * c[2] * lerp(0.6, 1.0, k); col = (210, 24, 40, int(255 * k))
        if i == 0: d.polygon([(sx, sy - s * 1.3), (sx - s * 0.8, sy + s * 0.2), (sx + s * 0.8, sy + s * 0.2)], fill=col); d.ellipse((sx - s * 0.8, sy - s * 0.4, sx + s * 0.8, sy + s * 0.9), fill=col)
        elif i == 1:
            d.polygon([(sx - s, sy - s * 0.5), (sx, sy - s), (sx + s, sy - s * 0.5), (sx + s, sy + s * 0.6), (sx, sy + s * 1.1), (sx - s, sy + s * 0.6)], fill=col)
            d.line((sx - s, sy - s * 0.5, sx, sy, sx + s, sy - s * 0.5), fill=(255, 170, 180, int(255 * k)), width=6); d.line((sx, sy, sx, sy + s * 1.1), fill=(255, 170, 180, int(255 * k)), width=6)
        else:
            for q in range(3):
                ph = (t * 0.4 + q / 3) % 1; d.ellipse((sx - s * 0.7 + q * 20, sy - s * ph * 1.4 - s * 0.4, sx + s * 0.5 + q * 20, sy - s * ph * 1.4 + s * 0.4), fill=(210, 40, 56, int(150 * k * (1 - ph))))
        text(cv, c, x, 760, lab, 54, (236, 230, 216), FI, alpha=k)
    return arr(cv)


def phasev(t, cam, band=None, both=True, bk=1.0):
    """two thermometers: WATER and SCP-009. y from +40 C (top) to -140 C (bottom)"""
    cv = dark_cv((16, 16, 20)); c = clamp(cam); d = ImageDraw.Draw(cv)
    def Y(v): return 160 + (40 - v) / 180 * 760
    cols = [(380 if both else None, 'WATER', [(40, 0, (90, 150, 220), 'LIQUID'), (0, -140, (200, 230, 250), 'SOLID')]),
            (1100, 'SCP-009', [(40, 0, (150, 20, 30), 'SOLID'), (0, -100, (220, 30, 48), 'LIQUID'), (-100, -140, (240, 120, 130), 'GAS')])]
    for x, lab, bands in cols:
        if x is None: continue
        for i, (v0, v1, col, name) in enumerate(bands):
            on = 1.0 if band is None or x == 380 else (1.0 if i == band else 0.28)
            a = to_screen(x, Y(v0), c); b = to_screen(x + 220, Y(v1), c); d.rectangle((a[0], a[1], b[0], b[1]), fill=tuple(int(q * on) for q in col) + (255,))
            text(cv, c, x + 110, (Y(v0) + Y(v1)) / 2, name, 40, (255, 255, 255) if on > 0.5 else (120, 120, 120), FI)
        text(cv, c, x + 110, 110, lab, 50, (236, 230, 216), FI)
    for v in (40, 0, -100, -140):
        text(cv, c, 820, Y(v), ('+' if v > 0 else '') + f'{v} °C', 34, (200, 200, 200), FCB)
        dline(cv, c, [(360 if both else 1080, Y(v)), (1340, Y(v))], (90, 90, 96), 2)
    if band is not None and bk: glow_ = None
    return arr(cv)


def universev(t, cam, leak=0.0):
    cv = dark_cv((4, 4, 8)); c = clamp(cam); d = ImageDraw.Draw(cv); r = np.random.default_rng(55)
    for _ in range(300): x, y = to_screen(r.uniform(0, W), r.uniform(0, H), c); d.point((x, y), fill=(200, 200, 220, 255))
    for x, col in ((700, (120, 170, 255)), (1220, (255, 90, 100))):
        sx, sy = to_screen(x, 540, c); rr = 270 * c[2]; d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), outline=col + (255,), width=int(6 * c[2]))
    a = arr(cv)
    glow(a, 700, 540, 260, (80, 120, 220), 0.25, c); glow(a, 1220, 540, 260, (220, 60, 70), 0.3, c)
    if leak: glow(a, 960 - 160 * leak, 540, 40 + 160 * leak, (255, 40, 50), 0.6 * leak, c)
    return a


VEINS = None


def veinsv(t, cam, k=0.0):
    global VEINS
    cv = dark_cv((60, 12, 16)); c = clamp(cam); d = ImageDraw.Draw(cv); r = np.random.default_rng(77)
    if VEINS is None:
        VEINS = []
        for i in range(7):
            y0 = r.uniform(120, 960); pts = [(-50, y0)]
            for q in range(10): pts.append((pts[-1][0] + 220, pts[-1][1] + r.uniform(-90, 90)))
            VEINS.append(pts)
    for pts in VEINS: d.line([to_screen(x, y, c) for x, y in pts], fill=(140, 30, 40, 255), width=int(40 * c[2])); d.line([to_screen(x, y, c) for x, y in pts], fill=(180, 50, 60, 255), width=int(14 * c[2]))
    trees = [frost(f'vein{i}', 440 + i, 960 + dx, 540 + dy, a_, 700, 6) for i, (dx, dy, a_) in enumerate(((0, 0, 0.0), (0, 0, 3.14), (0, 0, 1.57), (0, 0, -1.57)))]
    frost_fn(trees, k, 7)['fn'](cv, cam)
    a = arr(cv); glow(a, 960, 540, 200 + 400 * k, (255, 120, 120), 0.3 * k, c); return a


# ================================================================ COLD OPEN (c0p1 1.2-10.8, c0p2 11.8-18.9, c0p3 19.9-29.7)
def A01(t, u):                                                          # first frame: the hand in red ice; frost climbs the wrist
    return grade(icehandv(t, mv((900, 600, 1.15), (860, 640, 1.5), u, 5.7), k=lerp(0.05, 0.75, ease(ramp(t, 0.0, 5.6)))), t)


def A02(t, u):                                                          # you freeze from the inside, awake for hours: an eye blinks under the ice
    return grade(icefacev(t, mv((960, 520, 1.15), (960, 480, 1.7), u, 6.1), blink=[8.6, 10.2]), t)


def A03(t, u): return grade(tankv(t, mv((960, 560, 1.0), (960, 520, 1.15), u, 3.0)), t)                         # the file has one rule


def A04(t, u):                                                          # they are dried out until they die: DESICCATION
    t0 = T('dried', 14.8); cv = img(desicv(t, mv((960, 460, 1.05), (960, 440, 1.3), u, 2.8))).convert('RGBA'); stamp_on(cv, 'st_desic', t, t0, pivot=(960, 600))
    return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.25))


def A05(t, u): return grade(desicv(t, mv((960, 420, 2.2), (960, 420, 2.6), u, 2.3), spin=0.5, dark=0.4), t)      # it sounds cruel


def A06(t, u):                                                          # the kindest thing they can do: the warm room, the empty chair
    return grade(breakv(t, mv((960, 560, 1.0), (980, 600, 1.2), u, 4.8), empty=True, mug=1.0), t)


def A07(t, u):                                                          # this is SCP-009. Red Ice.
    bg = icefacev(t, (960, 520, 1.3)) * 0.3; cv = img(bg).convert('RGBA'); t0 = T('this', 24.6) + 0.1; stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 29.3, 29.73)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


def CH1(t, u): return card(t, 1, 'THE HUNTERS', 29.73, 32.73)


# ================================================================ CHAPTER 1 (32.7-104.4)
def B01(t, u):                                                          # November, a tribe in Alaska went looking for the hunters
    cv = img(villagev(t, mv((960, 560, 1.0), (1000, 600, 1.15), u, 10.5), run=ease(ramp(t, 33.0, 42.5)))).convert('RGBA')
    text(cv, CAM0, 120, 120, 'ALASKA.  11/05/19__', 44, (236, 230, 216), FCB, anchor='lm', alpha=ramp(t, 33.5, 34.3))
    return grade(arr(cv), t)


def B02(t, u):                                                          # the year, the village, the tribe: blacked out
    a, sh = sheetv(t, mv((960, 460, 1.3), (960, 480, 1.45), u, 5.9), 'redact', bars=[(T('year', 43) + 0.1, 868, 360, 960), (T('village', 44), 735, 430, 965), (T('tribe', 45), 690, 570, 880)])
    return grade(a, t)


def B03(t, u): return grade(shorev(t, mv((960, 560, 1.0), (1000, 580, 1.12), u, 6.1)), t)                       # they found them on the coast
def B04(t, u): return grade(shorev(t, mv((1400, 660, 1.6), (900, 740, 1.6), u, 4.7)), t)                        # the boat had wrecked; the men made it ashore
def B05(t, u): return grade(icefacev(t, mv((960, 540, 1.0), (960, 540, 1.25), u, 4.1), shell=0.62), t)          # every one of them, encased in red ice


def B06(t, u):                                                          # cause of death: internal bleeding
    a, _ = sheetv(t, mv((960, 520, 1.25), (960, 560, 1.4), u, 5.8), 'cause', hl=('hl_cause', ramp(t, 63.5, 65.0))); return grade(a, t)


def B07(t, u):                                                          # someone looked closer: the rest of the line is redacted
    a, sh = sheetv(t, mv((960, 700, 1.6), (960, 720, 1.8), u, 6.0), 'cause', bars=[(T('redacted', 70), 600, 764, 1300)]); return grade(a, t, shake=3 * sh)


def B08(t, u): return grade(snowv(t, mv((960, 520, 1.1), (960, 480, 1.4), u, 5.9), temp=lerp(-20, -45, ease(ramp(t, 74.2, 78.0)))), t)   # bitterly cold; the cold did something cruel


def B09(t, u):                                                          # it slowed the freezing down; stretched it out by hours
    return grade(icehandv(t, mv((960, 560, 1.4), (920, 580, 1.6), u, 5.1), k=lerp(0.4, 0.55, ease(u / 5.1))), t)


def B10(t, u): return grade(clockv(t, mv((960, 540, 1.0), (960, 540, 1.15), u, 2.6), hours=1 + 4 * ease(ramp(t, 82.6, 84.8)), red=1.0), t)   # by hours
def B11(t, u): return grade(icefacev(t, mv((960, 500, 1.6), (960, 480, 2.1), u, 4.8), blink=[86.6, 88.2]), t)   # so the men stayed awake, inside the ice
def B12(t, u): return grade(shorev(t, mv((960, 620, 1.2), (960, 600, 1.05), u, 6.7), suits=True, heads=ramp(t, 89.9, 91.0)), t)   # the Foundation came
def B13(t, u): return grade(shorev(t, mv((960, 470, 1.4), (1200, 470, 1.4), u, 4.5), bodies=False), t)          # where it came from, nobody knows


def B14(t, u):                                                          # the investigation is still open
    cv = compose('file', mv((960, 540, 1.05), (960, 560, 1.2), u, 3.5), [P('page')]); t0 = T('open', 102.5)
    stamp_on(cv, 'st_open', t, t0, cam=clamp(mv((960, 540, 1.05), (960, 560, 1.2), u, 3.5)), pivot=(960, 600))
    return grade(xfade(arr(cv), BLACK, ramp(t, 104.0, 104.43)), t, shake=6 * pulse(t, t0, t0 + 0.25))


def CH2(t, u): return card(t, 2, 'BACKWARDS WATER', 104.43, 107.93)


# ================================================================ CHAPTER 2 (107.9-205.8)
def C01(t, u): return grade(benchv(t, mv((960, 560, 1.1), (960, 560, 1.45), u, 5.3), flask=True), t)            # it looks like distilled water
def C02(t, u): return grade(moleculev(t, mv((960, 540, 1.0), (960, 560, 1.15), u, 8.2), ring=ramp(t, T('detail', 117), T('detail', 117) + 1.4)), t)   # one detail
def C03(t, u): return grade(formsv(t, mv((960, 540, 1.05), (960, 540, 1.0), u, 7.0), t0=121.6), t)   # bright red in every form
def C04(t, u): return grade(benchv(t, mv((960, 760, 1.6), (960, 820, 2.0), u, 6.0), blotter=True, stain=ease(ramp(t, 129.0, 133.0)), flask=True), t)   # the fastest way to see what it touched
def C05(t, u): return grade(phasev(t, mv((860, 540, 1.0), (860, 540, 1.04), u, 8.9)), t)                       # water freezes cold; SCP-009 does the opposite
def C06(t, u): return grade(phasev(t, mv((1210, 600, 1.25), (1210, 660, 1.35), u, 5.4), band=1), t)            # between zero and minus one hundred: liquid
def C07(t, u): return grade(phasev(t, mv((1210, 340, 1.35), (1210, 300, 1.5), u, 4.6), band=0), t)             # warm it above zero: it freezes solid
def C08(t, u):
    a = phasev(t, mv((1210, 860, 1.35), (1210, 880, 1.5), u, 6.1), band=2); return grade(xfade(a, BLACK, ramp(t, 159.8, 160.4)), t)   # past minus one hundred: red steam


def C09(t, u):                                                          # heat does not melt it. Heat freezes it.
    t0 = T('freezes', 162.8); fl = ramp(t, 160.6, 160.9); cr = ease(ramp(t, t0, t0 + 0.35))
    return grade(benchv(t, mv((960, 700, 1.5), (980, 740, 1.8), u, 4.7), puddle=True, crystal=cr, lighter=True, flame=fl * (1 - ramp(t, t0 + 0.6, t0 + 0.9))), t, shake=6 * pulse(t, t0, t0 + 0.2))


def C10(t, u):                                                          # it spreads: a drop in the tea, the tea turns red, then frosts
    tl_ = T('touches', 167); drop = lerp(200, 600, ease(ramp(t, 165.6, 166.4))) if t < 166.4 else None
    return grade(benchv(t, mv((960, 600, 1.6), (960, 620, 2.0), u, 6.5), cup=True, tea_red=ease(ramp(t, 166.4, 169.0)), tea_frost=ramp(t, 169.0, 171.8), drop=drop), t)


def C11(t, u): return grade(sheetv(t, mv((960, 420, 1.2), (960, 520, 1.3), u, 5.3), 'tests')[0], t)             # nobody knows how; the file lists what they tried


def C12(t, u):                                                          # ice, steam, tea, fruit juice, seawater, blood
    ts = [(T('ice', 177), 'ICE.'), (T('steam', 177.8), 'STEAM.'), (T('tea', 178.8), 'TEA.'), (T('fruit', 180), 'FRUIT JUICE.'), (T('seawater', 181.5), 'SEAWATER.'), (T('blood', 182.3), 'BLOOD.')]
    cv = img(benchv(t, (960, 600, 2.0), cup=True, tea_red=1.0) * 0.22).convert('RGBA'); words(cv, CAM0, ts, t, size=150, col=(236, 60, 70))
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x, _ in ts))


def C13(t, u):                                                          # and one more thing, expunged
    t0 = T('expunged', 186.5); a, sh = sheetv(t, mv((960, 700, 1.5), (960, 740, 1.6), u, 3.8), 'tests', bars=[(T('one', 185), 650, 764, 1000)], stamps=[('st_expunged', t0, (980, 820))])
    return grade(xfade(a, BLACK, 0), t, shake=6 * sh)


def C14(t, u):                                                          # three minutes; hours; it depends
    h = lerp(0.05, 0.05, 0) + (0.05 if t < 190.8 else 0.05 + 3 * ease(ramp(t, 190.8, 192.6)))
    return grade(clockv(t, mv((960, 540, 1.0), (960, 540, 1.2), u, 8.5), hours=h, red=1.0), t)


def C15(t, u):                                                          # another universe, where heat works differently
    a = universev(t, mv((960, 540, 1.0), (960, 540, 1.25), u, 8.3), leak=ease(ramp(t, 200.0, 205.0))); return grade(xfade(a, BLACK, ramp(t, 205.4, 205.83)), t)


def CH3(t, u): return card(t, 3, 'FOUR STAGES', 205.83, 209.33)


# ================================================================ CHAPTER 3 (209.3-291.9)
T_LAND = 221.2


def D01(t, u): return grade(armv(t, mv((960, 520, 1.0), (960, 480, 1.25), u, 5.3), who='dclass'), t)            # the way it learns most things
def D02(t, u): return grade(sheetv(t, mv((960, 480, 1.2), (960, 520, 1.35), u, 4.4), 'log')[0], t)              # it tested it on D-class prisoners


def D03(t, u):                                                          # stage one: it takes the moisture on the skin; the drop lands
    return grade(armv(t, mv((960, 620, 1.2), (980, 600, 1.6), u, 5.2), drop=(lerp(-500, 0, ease(ramp(t, 220.2, T_LAND))) if t < T_LAND else 0.0)), t, shake=3 * pulse(t, T_LAND, T_LAND + 0.15))


def D04(t, u): return grade(armv(t, mv((980, 600, 1.6), (980, 600, 2.2), u, 5.8), drop=0.0, shimmer=ease(ramp(t, 226.5, 228.5))), t)   # only one thing: a slight warming
def D05(t, u): return bigwords(t, T('a', 231.8), 'A SLIGHT WARMING.', col=(236, 120, 110), size=130, bg=armv(t, (980, 600, 2.2), drop=0.0, shimmer=1.0) * 0.25)


def D06(t, u):                                                          # stage two: a living body is warm; above zero it freezes
    t0 = T('freezes', 243.5)
    return grade(armv(t, mv((980, 600, 2.0), (980, 600, 1.5), u, 10.3), drop=0.0, shimmer=1 - ramp(t, t0, t0 + 1), k=lerp(0.0, 0.35, ease(ramp(t, t0 - 0.3, 245.3)))), t)


def D07(t, u): return grade(armv(t, mv((960, 620, 1.5), (960, 600, 1.1), u, 5.8), drop=0.0, k=lerp(0.35, 0.8, ease(u / 5.8))), t)   # frost on the skin: a minute, hours


def D08(t, u):                                                          # crystals coming out of their skin; the rest, redacted
    cv = img(armv(t, mv((960, 620, 1.3), (960, 640, 1.5), u, 7.1), drop=0.0, k=0.85, crystals=ease(ramp(t, 252.0, 254.5)))).convert('RGBA')
    t0 = T('redacted', 256.5)
    if t > t0:
        d = ImageDraw.Draw(cv); d.rectangle((420, 900, 1500, 990), fill=(14, 12, 12, 255)); text(cv, CAM0, 960, 945, 'REDACTED', 64, (220, 40, 40), FI)
    return grade(arr(cv), t, shake=4 * pulse(t, t0, t0 + 0.2))


def D09(t, u): return grade(veinsv(t, mv((960, 540, 1.0), (960, 540, 1.3), u, 10.5), k=ease(ramp(t, 260.8, 269.0)) ** 1.6), t)   # stage three: the chain reaction
def D10(t, u): return grade(armv(t, mv((960, 640, 1.5), (960, 640, 1.2), u, 5.6), drop=0.0, k=1.0, crystals=1.0), t)          # the ice closes the wounds; little blood
def D11(t, u): return grade(icefacev(t, mv((960, 480, 1.4), (960, 470, 2.0), u, 4.9), blink=[277.6, 279.0]), t)               # alive, and awake, for hours


def D12(t, u):                                                          # stage four is expunged
    a, sh = sheetv(t, mv((960, 600, 1.3), (960, 620, 1.45), u, 3.5), 'stage4', bars=[(T('expunged', 281.3), 780, 656, 1300)]); return grade(a, t, shake=4 * sh)


def D13(t, u):                                                          # testing on people was stopped
    t0 = T('stopped', 288.5); a, sh = sheetv(t, mv((960, 560, 1.15), (960, 600, 1.3), u, 8.2), 'log', stamps=[('st_disc', t0, (960, 700))])
    return grade(xfade(a, BLACK, ramp(t, 291.4, 291.87)), t, shake=6 * sh)


def CH4(t, u): return card(t, 4, 'THE FREEZER', 291.87, 295.37)


# ================================================================ CHAPTER 4 (295.4-410.9)
def E01(t, u):                                                          # its object class is Euclid
    t0 = T('euclid', 296.5); k = ramp(t, t0, t0 + 0.25)
    return grade(pagev(t, mv((960, 400, 1.3), (960, 470, 1.8), u, 3.0), lit=(0, k, 0), ring_k=ramp(t, t0 + 0.3, t0 + 1.1)), t, shake=3 * pulse(t, t0, t0 + 0.2))


def E02(t, u):                                                          # a sealed tank, two metres on every side
    def dims(cv, cam):
        k = ease(ramp(t, 301.0, 302.2))
        if k: dline(cv, cam, [(660, 900), (660 + 600 * k, 900)], (255, 220, 60), 5); dline(cv, cam, [(1290, 870), (1290, 870 - 620 * k)], (255, 220, 60), 5)
        if k >= 1: text(cv, clamp(cam), 960, 930, '2 M', 44, (255, 220, 60), FI); text(cv, clamp(cam), 1350, 560, '2 M', 44, (255, 220, 60), FI)
    return grade(tankv(t, mv((960, 520, 1.0), (960, 560, 1.15), u, 7.1), extra=[fn(dims)]), t)


def E03(t, u): return grade(tankv(t, mv((960, 470, 1.6), (960, 460, 2.6), u, 7.6)), t)                          # to stop it freezing, a freezer
def E04(t, u): return grade(tankv(t, mv((1390, 340, 2.6), (1390, 330, 3.2), u, 3.3)), t)                        # never above zero


def E05(t, u):                                                          # three units, so if one breaks, two are left
    t1 = T('breaks', 319); on = (1, 1, 1) if t < t1 else (0, 1, 1)
    return grade(tankv(t, path(t, [(316.3, (960, 540, 1.0)), (318.5, (960, 540, 1.0)), (319.5, (400, 600, 1.6))]), units=on), t)


def E06(t, u): return grade(tankv(t, mv((1390, 360, 2.2), (1390, 340, 1.8), u, 5.0), temp=-27 + 0.4 * math.sin(t * 2)), t)   # sensors watched every minute


def E07(t, u):                                                          # past minus five: it locks and floods until minus thirty
    temp = lerp(-9, -5, ease(ramp(t, 328.5, 330.8))) if t < 331.5 else lerp(-5, -30, ease(ramp(t, 332.0, 336.5)))
    return grade(tankv(t, mv((960, 520, 1.0), (960, 500, 1.15), u, 10.2), temp=temp, alarm=ramp(t, 330.8, 331.2) * (1 - ramp(t, 335.0, 336.0)), jets=ramp(t, 331.2, 332.0) * (1 - ramp(t, 336.0, 337.5))), t)


def E08(t, u): return grade(tankv(t, mv((1400, 900, 1.5), (1300, 880, 1.25), u, 9.7), cooler=lerp(0, 400, ease(ramp(t, 339.0, 343.0)))), t)   # no water within thirty metres
def E09(t, u):
    cv = img(desicv(t, mv((960, 520, 1.0), (960, 480, 1.2), u, 9.1))).convert('RGBA'); text(cv, CAM0, 960, 1010, 'QUARANTINE: 12 HOURS', 50, (240, 200, 60), FI, alpha=ramp(t, T('quarantined', 352), T('quarantined', 352) + 0.4))
    return grade(arr(cv), t)                                                                                    # dried out, quarantined twelve hours


def E10(t, u): return grade(desicv(t, mv((1160, 700, 2.2), (1160, 700, 2.8), u, 10.0), spin=1.6), t)            # any living thing infected: dried out completely


def E11(t, u):                                                          # a month later: bare rock, cold and dry
    def x(cv, cam): dell(cv, cam, 1000, 520, 18, 18, (200, 20, 24))
    return grade(filev(mv((960, 540, 1.05), (1000, 520, 1.5), u, 9.8), [P('map'), fn(x)]), t)


def E12(t, u):                                                          # closer to the water: an extinction-level event
    k = ease(ramp(t, 377.5, 383.0)); c0 = mv((1000, 520, 1.5), (960, 540, 1.0), u, 7.0)
    def flood(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv); sx, sy = to_screen(1000, 520, c); rr = 900 * k * c[2]
        d.ellipse((sx - rr, sy - rr * 0.9, sx + rr, sy + rr * 0.9), fill=(200, 20, 36, int(170 * min(1, k * 1.4))))
    cv = compose('file', c0, [P('map'), fn(flood)]); t0 = T('extinction', 380); stamp_on(cv, 'st_extinct', t, t0 + 0.3, cam=clamp(c0), pivot=(960, 560))
    return grade(arr(cv), t, shake=6 * pulse(t, t0 + 0.3, t0 + 0.55))


def E13(t, u):                                                          # someone asked for Keter
    k = ramp(t, T('keter', 385.5), T('keter', 385.5) + 0.25) * (0.7 + 0.3 * (math.sin(t * 14) > 0))
    return grade(pagev(t, mv((1100, 470, 1.6), (1150, 470, 1.9), u, 4.7), lit=(0, 1, k), ring_k=1, keter_k=ramp(t, 386.2, 387.0)), t)


def E14(t, u):                                                          # the very top: it stays Euclid
    k = ease(ramp(t, 388.4, 389.1)); t0 = T('stays', 391.2) + 0.3
    a, sh = sheetv(t, mv((960, 480, 1.1), (960, 520, 1.25), u, 5.1), 'memo', dy=lerp(700, 0, k), stamps=[('st_euclid', t0, (960, 720))]); return grade(a, t, shake=6 * sh)


def E15(t, u): return grade(sheetv(t, mv((960, 680, 1.5), (960, 720, 1.7), u, 6.7), 'memo', hl=('hl_memo', ramp(t, 393.6, 396.5)))[0], t)   # as long as the power stays on
def E16(t, u): return grade(tankv(t, mv((960, 560, 1.0), (960, 540, 1.1), u, 4.9), night=0.4), t)               # nobody goes near it: the whole plan


def E17(t, u):                                                          # the people beside it are mostly water, and warm
    a = tankv(t, mv((700, 600, 1.2), (900, 620, 1.35), u, 5.8), worker=lerp(-500, 700, ease(ramp(t, 405.0, 410.5))), night=0.3); c = clamp(mv((700, 600, 1.2), (900, 620, 1.35), u, 5.8))
    wx = 400 + lerp(-500, 700, ease(ramp(t, 405.0, 410.5))); glow(a, wx, 500, 220, (255, 150, 80), 0.35 * ramp(t, 409.0, 409.6), c)
    return grade(xfade(a, BLACK, ramp(t, 410.45, 410.89)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 410.89, 414.39)


# ================================================================ CHAPTER 5 (414.4-445.3)
def F01(t, u):
    t0 = T('not', 414.5) + 0.2; cv = compose('file', (960, 540, 1.05), [P('blank')]); stamp_on(cv, 'st_notfile', t, t0, pivot=(960, 600))
    return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.3))


def F02(t, u): return grade(tankv(t, mv((960, 560, 1.0), (960, 520, 1.3), u, 4.4), night=0.6), t)               # our story about the rule it opened with
def F03(t, u): return grade(desicv(t, mv((960, 440, 1.2), (960, 420, 1.5), u, 3.9)), t)                         # dry them out until they die
def F04(t, u): return grade(tankv(t, mv((960, 620, 1.0), (960, 600, 1.25), u, 3.6), lane=True, tech=True, night=0.2), t)   # what the file says to do with a friend
def F05(t, u): return grade(lanev(t, mv((960, 420, 1.15), (960, 400, 1.45), u, 8.4)), t)                        # Lane: years beside the tank; careful


def F06(t, u):                                                          # one night, after a test, the seam split at the wrist
    t0 = T('split', 441.5); return grade(glovev(t, mv((900, 560, 1.2), (780, 580, 1.6), u, 4.7), split=t >= t0), t, shake=5 * pulse(t, t0, t0 + 0.2))


def F07(t, u):                                                          # one drop
    a = glovev(t, mv((736, 590, 2.6), (736, 590, 3.4), u, 1.9), split=True, bead=ease(ramp(t, 444.6, 445.1))); return grade(xfade(a, BLACK, ramp(t, 445.0, 445.28)), t)


def CH6(t, u): return card(t, 6, 'SOMETHING WARM', 445.28, 448.78)


# ================================================================ CHAPTER 6 (448.8-490.6)
def G01(t, u): return grade(eyev(t, mv((960, 560, 1.15), (960, 560, 1.4), u, 2.2)), t)                          # only one person saw it
def G02(t, u): return grade(lanev(t, mv((1000, 560, 1.3), (1060, 640, 1.6), u, 2.6), state='cold', rub=1.0), t)  # the technician next to him
def G03(t, u): return grade(desicv(t, mv((960, 520, 1.0), (960, 420, 1.6), u, 6.7)), t)                         # that door with the fan
def G04(t, u): return grade(lanev(t, mv((960, 420, 1.5), (960, 410, 1.8), u, 4.3), state='cold', smile=1.0), t)  # LANE: it only feels warm. Really.
def G05(t, u): return grade(lanev(t, mv((960, 420, 1.8), (960, 420, 1.6), u, 2.2), state='cold', shake=1.0), t)  # then he started shaking
def G06(t, u): return grade(eyev(t, mv((960, 560, 1.4), (960, 560, 1.7), u, 3.5), glass=0.5), t)                 # she could not do it
def G07(t, u): return grade(desicv(t, mv((960, 420, 1.6), (960, 460, 1.1), u, 4.4), spin=0.3, dark=ease(ramp(t, 471.5, 474.5))), t)   # like meat
def G08(t, u): return grade(breakv(t, mv((960, 560, 1.0), (960, 540, 1.15), u, 2.7), blanket=0.0, coat=ease(ramp(t, 475.0, 476.5)), heat=0.3), t)   # she hid him in the break room
def G09(t, u): return grade(breakv(t, mv((1100, 700, 1.3), (1300, 800, 1.9), u, 4.9), blanket=ease(ramp(t, 477.5, 478.5)), heat=lerp(0.3, 1.0, ease(ramp(t, 479.0, 481.0)))), t)   # the heater, as high as it goes
def G10(t, u): return grade(breakv(t, mv((1050, 620, 1.6), (1000, 620, 1.8), u, 1.8), give=ramp(t, 482.4, 483.6), heat=1.0), t)   # she made him hot tea
def G11(t, u): return grade(breakv(t, mv((960, 560, 1.15), (960, 560, 1.0), u, 4.0), mug=1.0, heat=1.0), t)     # everything we would do
def G12(t, u):
    a = breakv(t, mv((1340, 840, 2.6), (1340, 840, 3.2), u, 2.4), mug=1.0, heat=1.0); return grade(xfade(a, BLACK, ramp(t, 490.2, 490.61)), t)   # you know what heat does


def CH7(t, u): return card(t, 7, 'A SLIGHT WARMTH', 490.61, 494.11)


# ================================================================ CHAPTER 7 (494.1-532.1)
def H01(t, u): return grade(lanev(t, mv((960, 420, 1.5), (960, 410, 1.8), u, 3.7), state='cold', smile=1.0, warm=1.0), t)   # LANE: it's working. I feel warm.
def H02(t, u): return grade(mugv(t, mv((960, 420, 1.3), (960, 380, 1.6), u, 1.7), steam_k=1 - ramp(t, 498.0, 499.0), skin=ease(ramp(t, 498.6, 499.6))), t)   # the tea stopped steaming


REVEAL = [(499.5, 'cold'), (500.6, 'half'), (501.6, 'half'), (502.6, 'ice')]


def H03(t, u):                                                          # the freeze, in held steps; heat feeds it
    st = 'cold'
    for t0, s in REVEAL:
        if step(t, 6) >= t0: st = s
    k = ease(ramp(step(t, 6), 499.5, 503.4))
    a = lanev(t, mv((960, 420, 1.3), (960, 400, 1.8), u, 13.0), state=st, warm=1.0)
    trees = [frost(f'rv{i}', 460 + i, x, y, a_, 300, 5) for i, (x, y, a_) in enumerate(((760, 1080, -1.3), (1160, 1080, -1.8)))]
    cv = img(a).convert('RGBA'); frost_fn(trees, 0.75 * k, 4, alpha=0.75)['fn'](cv, mv((960, 420, 1.3), (960, 400, 1.8), u, 13.0)); return grade(arr(cv), t)


def H04(t, u):                                                          # by morning he was red ice, in a warm room, by a sink full of water
    return grade(breakv(t, mv((960, 560, 1.0), (1100, 560, 1.15), u, 7.3), lane='lane_ice', mug=1.0, heat=1.0, morning=ease(ramp(t, 512.8, 515.0)), ice_blanket=1.0), t)


def H05(t, u): return grade(handsv(t, mv((960, 600, 1.1), (1000, 600, 1.3), u, 4.3), let=ease(ramp(t, 520.4, 521.8))), t)   # she had held his hand the whole time


def H06(t, u):                                                          # she noticed only when she let go: warm. A slight warming.
    a = handsv(t, mv((1150, 620, 1.4), (1160, 630, 2.1), u, 8.0), let=1.0, shimmer=ease(ramp(t, 526.9, 528.5)), k=lerp(0, 0.45, ease(ramp(t, 529.0, 532.0))))
    return grade(xfade(a, BLACK, ramp(t, 531.7, 532.05)), t)


# ================================================================ END (c8p1 535.6-556.7)
def I01(t, u): return grade(xfade(BLACK, corrv(t, mv((960, 600, 1.0), (960, 700, 1.3), u, 6.3), k=lerp(0.1, 0.4, ease(u / 6.3))), ease(ramp(t, 532.1, 533.6))), t)   # that is why the file dries them out
def I02(t, u): return grade(desicv(t, mv((960, 460, 1.2), (960, 440, 1.0), u, 3.1)), t)                         # not because the Foundation is cruel
def I03(t, u): return grade(breakv(t, mv((960, 640, 1.6), (960, 620, 1.3), u, 3.4), empty=True, mug=1.0, heat=1.0), t)   # because the rest of us are kind
def I04(t, u): return grade(breakv(t, mv((1050, 620, 1.6), (1000, 620, 1.9), u, 4.5), give=1.0, heat=1.0), t)    # anyone who loves them will try to warm them


def I05(t, u):                                                          # one warm room to start the end of the world
    a = corrv(t, mv((960, 760, 1.4), (960, 600, 1.0), u, 7.4), k=lerp(0.45, 1.0, ease(ramp(t, 549.3, 554.5))), red=ease(ramp(t, 552.0, 556.0)))
    return grade(xfade(a, BLACK, ramp(t, 556.2, 556.71)), t)


RULE_T = 557.3


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 009', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER WARM IT UP.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def TAIL(t, u):                                                         # the end screen: a dark page, the corners empty, the rule small at the bottom
    a = filev(mv((960, 600, 1.0), (960, 620, 1.08), u, 16), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, 562.0, 563.0))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 009', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'NEVER WARM IT UP.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (5.6, 'A02'), (11.7, 'A03'), (14.7, 'A04'), (17.5, 'A05'), (19.8, 'A06'), (24.6, 'A07'), (29.73, 'CH1'),
         (32.73, 'B01'), (43.2, 'B02'), (49.1, 'B03'), (55.3, 'B04'), (58.0, 'B05'), (62.1, 'B06'), (67.9, 'B07'), (73.9, 'B08'), (79.8, 'B09'),
         (82.4, 'B10'), (84.9, 'B11'), (89.7, 'B12'), (96.4, 'B13'), (100.9, 'B14'), (104.43, 'CH2'),
         (107.93, 'C01'), (113.2, 'C02'), (121.4, 'C03'), (128.4, 'C04'), (135.4, 'C05'), (144.3, 'C06'), (149.7, 'C07'), (154.3, 'C08'),
         (160.45, 'C09'), (165.2, 'C10'), (171.8, 'C11'), (177.1, 'C12'), (185.1, 'C13'), (189.0, 'C14'), (197.5, 'C15'), (205.83, 'CH3'),
         (209.33, 'D01'), (214.6, 'D02'), (219.0, 'D03'), (224.2, 'D04'), (230.0, 'D05'), (235.0, 'D06'), (245.3, 'D07'), (251.1, 'D08'),
         (259.2, 'D09'), (269.7, 'D10'), (275.3, 'D11'), (280.2, 'D12'), (283.6, 'D13'), (291.87, 'CH4'),
         (295.37, 'E01'), (298.2, 'E02'), (305.3, 'E03'), (312.9, 'E04'), (316.2, 'E05'), (322.8, 'E06'), (327.7, 'E07'), (337.9, 'E08'),
         (347.6, 'E09'), (356.7, 'E10'), (366.7, 'E11'), (376.5, 'E12'), (383.5, 'E13'), (388.2, 'E14'), (393.3, 'E15'), (400.0, 'E16'),
         (404.9, 'E17'), (410.89, 'CH5'),
         (414.39, 'F01'), (418.2, 'F02'), (422.6, 'F03'), (426.5, 'F04'), (430.1, 'F05'), (438.5, 'F06'), (443.3, 'F07'), (445.28, 'CH6'),
         (448.78, 'G01'), (451.0, 'G02'), (453.5, 'G03'), (460.2, 'G04'), (464.5, 'G05'), (466.8, 'G06'), (470.3, 'G07'), (474.7, 'G08'),
         (477.4, 'G09'), (482.3, 'G10'), (484.1, 'G11'), (488.1, 'G12'), (490.61, 'CH7'),
         (494.11, 'H01'), (497.8, 'H02'), (499.5, 'H03'), (512.5, 'H04'), (519.8, 'H05'), (524.1, 'H06'),
         (532.05, 'I01'), (538.3, 'I02'), (541.3, 'I03'), (544.7, 'I04'), (549.2, 'I05'), (556.71, 'BLK'), (557.2, 'RULE'), (561.6, 'TAIL')]
TEST_END = END + 1.0


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn_ = SHOTS[k]
    return img(globals()[fn_](t, t - a))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        i = sys.argv.index('--sheet'); a0 = float(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 0; a1 = float(sys.argv[i + 2]) if len(sys.argv) > i + 2 else TEST_END
        name = sys.argv[i + 3] if len(sys.argv) > i + 3 else 'sheet'
        ts = []
        for j, (a, _) in enumerate(SHOTS):
            b = SHOTS[j + 1][0] if j + 1 < len(SHOTS) else TEST_END
            if a0 <= a < a1: ts += [a + (b - a) * 0.3, a + (b - a) * 0.8]
        ims = [frame(t).resize((480, 270)) for t in ts]
        cols = 4; S = Image.new('RGB', (cols * 484, ((len(ims) + cols - 1) // cols) * 274))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 484, (i // cols) * 274))
        S.save(os.path.join(HERE, 'out', 'check', name + '.jpg'), quality=88); print(['%.1f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%06.2f.png' % float(s)))
