"""The paper animator for SCP-010 COLLARS OF CONTROL (long-form, 16:9, 1920x1080). Pieces from sets.py; screen static, the tuner
needle, LEDs, torches, the bulb, tag lights, the heart line, the shape and the delay bars are drawn live. Engine from episodes 2 to 9.
Shots follow ../shotlist.txt; times come from the narration (voice/layout_en.json, words_en.json).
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



WARM = np.array([1.06, 0.94, 0.80], np.float32); BULBC = np.array([1.08, 0.96, 0.78], np.float32); CRT = (170, 210, 255)


def held(t, keys, fps=6):
    """the value of the last key whose time has passed, read on held steps (stop-motion)"""
    tt = step(t, fps); v = keys[0][1]
    for t0, x in keys:
        if tt >= t0: v = x
    return v


# ---------------------------------------------------------------- the sets as views
NECKM = load('neck')[4]


def neckv(t, cam, close=0.0, t_shut=None):
    pcs = [P('neck', dy=1.5 * math.sin(t * 0.9))]
    if close < 1:
        off = lerp(560, 0, ease(close)); pcs += [P('half_l', dx=-off), P('half_r', dx=off)]
    else:
        sw = 0.0 if t_shut is None else 26 * math.exp(-(t - t_shut) * 1.6) * math.sin((t - t_shut) * 7)
        pcs += [P('shut'), P('tag', rot=sw)]
    a = arr(compose('neck', cam, pcs)); return lightmul(a, [(900, 300, 900, 1.0)], cam, amb=0.35)


RUTHM = load('ruth')[4]


def ruthv(t, cam, mood='still', look=(0.0, 0.0), blink=(), warm=0.0):
    lids = max([pulse(t, b, b + 0.12) for b in blink] or [0.0]); by = 1.5 * math.sin(t * 0.7)
    pcs = [P(mood, dy=by), P('irises', dx=14 * look[0], dy=by + 6 * look[1]), P('lids', alpha=lids, dy=by)]
    a = arr(compose('ruth', cam, pcs)); a = lightmul(a, [(1100, 300, 800, 1.0)], cam, amb=0.3)
    return a * (lerp3((1, 1, 1), BULBC, 0.6 + 0.4 * warm))


def puppetv(t, cam, pose='down', strings=0.0):
    a = arr(compose('puppet', cam, [P('strings', alpha=strings), P(pose, dy=1.5 * math.sin(t * 1.1))]))
    return lightmul(a, [(960, 560, 520, 1.1)], cam, amb=0.12)


TOWNM = load('town')[4]


def townv(t, cam, board=False):
    pcs = [P('pole'), P('poster', rot=3 * math.sin(t * 2.1) + 1.5 * math.sin(t * 5.3))] + ([P('board')] if board else [])
    a = arr(compose('town', cam, pcs)); c = clamp(cam); a = lightmul(a, [(1240, 500, 700, 0.8)], cam, amb=0.35) * NIGHT
    for x, y in TOWNM['lamps']: glow(a, x, y, 26, (255, 200, 120), 0.7, c); glow(a, x, y + 200, 220, (255, 190, 110), 0.15, c)
    return np.clip(a, 0, 255)


FARMM = load('farm')[4]


def cone(cv, cam, x, y, ang, L, w, k):
    """a torch beam: a soft cone from (x, y) pointing at ang (radians, 0 = right)"""
    if k <= 0: return
    c = clamp(cam); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, f in enumerate((1.0, 0.7, 0.45)):
        a1, a2 = ang - w * f, ang + w * f
        pts = [to_screen(x, y, c), to_screen(x + math.cos(a1) * L, y + math.sin(a1) * L, c), to_screen(x + math.cos(a2) * L, y + math.sin(a2) * L, c)]
        d.polygon(pts, fill=(255, 246, 210, int(36 * k)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))


def farmv(t, cam, cars=0.0, beams=0.0):
    pcs = [P('house'), P('cars', dx=lerp(-1400, 0, ease(cars)))]
    cv = compose('farm', cam, pcs)
    if beams:
        cone(cv, cam, 525, 840, -1.0 + 0.08 * math.sin(t * 1.3), 700, 0.16, beams); cone(cv, cam, 1365, 860, -2.2 + 0.1 * math.sin(t * 1.1 + 1), 700, 0.16, beams)
    a = arr(cv); c = clamp(cam); a = lightmul(a, [(960, 500, 900, 0.7)], cam, amb=0.4) * NIGHT
    wx, wy = FARMM['window']; glow(a, wx, wy, 60, (255, 200, 110), 0.5, c)
    return np.clip(a, 0, 255)


BASEM = load('basement')[4]
TAGN = (3, 4, 5, 6)


def tags_fn(lit=(), show=(0, 1, 2, 3), size=13):
    def f(cv, cam):
        c = clamp(cam)
        for i in show:
            x, y = BASEM['tags'][i]; on = i in lit
            text(cv, c, x, y + 1, str(TAGN[i]), size, (255, 236, 160) if on else (40, 38, 34), FI)
    return fn(f)


def basev(t, cam, pcs=(), bulb=1.0, torches=(), night=0.0, swing=0.0, morning=0.0, lit=(), tags=None):
    bx, by = BASEM['bulb']; bx2 = bx + swing * 120 * math.sin(t * 2.4)
    pp = [P(n) if isinstance(n, str) else n for n in pcs]
    if tags is not None: pp.append(tags_fn(lit, tags))
    a = arr(compose('basement', cam, pp)); c = clamp(cam)
    fl = flick(t, 11) if bulb > 0 else 0
    L = [(bx2, by + 300, 900, 1.0 * bulb * fl), (960, 900, 800, 0.35 * bulb)] + [(x, y, r * 1.5, k * 1.3) for x, y, r, k in torches] + [(960, 500, 1400, 0.8 * morning)]
    a = lightmul(a, L, cam, amb=lerp(0.18, 0.08, night) if bulb > 0 else 0.1 + 0.2 * morning)
    a = a * (lerp3((1, 1, 1), BULBC, bulb) if bulb else (lerp3(COOL, (0.95, 0.97, 1.02), morning)))
    if night: a = a * lerp3((1, 1, 1), np.array([0.8, 0.82, 0.95], np.float32), night)
    if bulb: glow(a, bx2, by, 26, (255, 230, 170), 0.9 * bulb * fl, c); glow(a, bx2, by, 140, (255, 210, 140), 0.25 * bulb, c)
    return np.clip(a, 0, 255)


def torch_path(t, t0, x0, y0, x1, y1, d, r=260, k=1.1):
    u = ease(ramp(t, t0, t0 + d)); return [(lerp(x0, x1, u) + 20 * math.sin(t * 1.7), lerp(y0, y1, u) + 14 * math.sin(t * 2.3), r, k)]


REM = load('remote')[4]


def screen_fn(t, k=1.0, sig=0.0, nums=None):
    sx, sy, sr = REM['screen']
    def f(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv); r = np.random.default_rng(int(step(t, 12) * 12) + 3)
        for q in range(26):
            y = sy - sr * 0.86 + q * sr * 1.72 / 26; hw = math.sqrt(max(0, sr * sr * 0.8 - (y - sy) ** 2))
            if hw < 4: continue
            a = to_screen(sx - hw + r.uniform(0, 20), y, c); b = to_screen(sx + hw - r.uniform(0, 20), y, c)
            d.line((a[0], a[1], b[0], b[1]), fill=CRT + (int(r.uniform(20, 90) * k),), width=max(1, int(3 * c[2])))
        if sig:
            pts = [to_screen(sx - sr * 0.8 + i * sr * 1.6 / 40, sy + sig * 40 * math.sin(i * 0.6 + t * 9) * math.exp(-((i - 20) / 14) ** 2), c) for i in range(41)]
            d.line(pts, fill=(220, 240, 255, int(230 * k)), width=max(2, int(5 * c[2])))
        if nums: text(cv, c, sx, sy, nums, 90 if len(nums) <= 2 else 40, (220, 240, 255), FI, alpha=k)
    return fn(f)


def needle_fn(u):
    wx0, wy0, wx1, wy1 = REM['window']
    def f(cv, cam): x = lerp(wx0 + 24, wx1 - 24, u); dline(cv, cam, [(x, wy0 + 8), (x, wy1 - 8)], (200, 30, 26), 5)
    return fn(f)


def btn_fn(idx, k):
    def f(cv, cam):
        if k <= 0 or idx is None: return
        bx, by, bw, bh = REM['buttons'][idx]; c = clamp(cam); d = ImageDraw.Draw(cv)
        a = to_screen(bx - bw, by - bh + 3, c); b = to_screen(bx + bw, by + bh + 3, c); d.rectangle((a[0], a[1], b[0], b[1]), fill=(255, 220, 140, int(140 * k)))
    return fn(f)


def btn_xy(idx): bx, by, bw, bh = REM['buttons'][idx]; return bx, by


def remotev(t, cam, dial=0.0, hand=None, at=None, press=0.0, idx=None, k_screen=1.0, sig=0.0, needle=0.35, nums=None, shake=0.0):
    pcs = [P('box'), screen_fn(t, k_screen, sig, nums), needle_fn(needle), P('dial', rot=dial), btn_fn(idx, press)]
    if hand:
        tx, ty = REM['thumbtip'] if hand == 'thumb' else REM['tip']
        if at is None: at = (tx + 260, ty + 160)
        sh = shake * 6 * math.sin(t * 37)
        pcs.append(P(hand, dx=at[0] - tx + sh, dy=at[1] - ty + 8 * press + 3 * math.sin(t * 1.3)))
    a = arr(compose('remote', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 420, 900, 1.0)], cam, amb=0.35)
    sx, sy, sr = REM['screen']; glow(a, sx, sy, sr * 0.8, (120, 170, 255), 0.25 * k_screen * (0.9 + 0.1 * math.sin(t * 13)), c)
    if idx is not None and press: bx, by = btn_xy(idx); glow(a, bx, by, 40, (255, 210, 120), 0.4 * press, c)
    return np.clip(a, 0, 255)


COLM = load('collars')[4]


def collarsv(t, cam, show=(2, 3, 4, 5, 6, 7), lit=(), c8=False, cut=0.0, dark=0.0):
    pcs = [P(f'c{n}') for n in show]
    if c8: pcs.append(P('c8'))
    if cut: pcs.append(P('cut', alpha=cut))
    a = arr(compose('collars', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 360, 700, 1.1)], cam, amb=0.15)
    for n in lit: glow(a, COLM['cx'][n - 2], 680, 46, (255, 220, 140), 0.55, c)
    return a * (1 - 0.6 * dark)


def stampv(t, cam, logo=1.0):
    a = arr(compose('stamp', cam, [P('logo', alpha=logo), P('label')])); return lightmul(a, [(700, 300, 1000, 1.0)], cam, amb=0.3)


DCM = load('dclass')[4]


def dclassv(t, cam, who='sit', gloves=0.0, shake=0.0):
    sh = shake * 5 * math.sin(t * 33)
    pcs = [P('stool')] if who.startswith('sit') else []
    pcs.append(P(who, dx=sh, dy=1.5 * math.sin(t * 1.2)))
    if gloves: pcs.append(P('gloves', dy=lerp(-500, 0, ease(gloves))))
    a = arr(compose('dclass', cam, pcs)); return lightmul(a, [(960, 300, 900, 1.0)], cam, amb=0.45) * COOL


LABM = load('lab')[4]


def labv(t, cam, pcs=('c2',), leds=(0, 0), tw=None, carry=None, flash=0.0):
    pp = [P(n) for n in pcs]
    if tw is not None:
        tx, ty = LABM['tip']
        if carry: pp.append(P(carry, dx=tw[0] - tx, dy=tw[1] - ty))
        pp.append(P('tweezers', dx=tw[0] - tx, dy=tw[1] - ty))
    a = arr(compose('lab', cam, pp)); c = clamp(cam)
    a = lightmul(a, [(960, 400, 1000, 1.0)], cam, amb=0.5) * COOL
    for (x, y), on in zip(LABM['leds'], leds):
        if on: glow(a, x, y, 12, (120, 255, 140), 0.9 * on, c); glow(a, x, y, 60, (120, 255, 140), 0.3 * on, c)
        else: glow(a, x, y, 8, (60, 60, 60), 0.5, c)
    if flash: a = xfade(a, WHITE, 0.7 * flash)
    return a


def lockersv(t, cam):
    a = arr(compose('lockers', cam, [P('numbers'), P('locks'), P('sign')])); return lightmul(a, [(960, 400, 1000, 1.0)], cam, amb=0.45) * COOL


def logov(t, cam, which='plain'):
    a = arr(compose('logo', cam, [P(which)])); return lightmul(a, [(960, 400, 900, 1.1)], cam, amb=0.3)


def eyev(t, cam, glass=0.0, sweat=0.0, shake=0.0):
    a = arr(compose('eye', cam, [P('wide', dx=shake * 6 * math.sin(t * 29), dy=2 * math.sin(t * 0.7)), P('glass', alpha=glass)])); c = clamp(cam)
    a = lightmul(a, [(960, 500, 700, 1.0)], cam, amb=0.35) * COOL
    for q in range(int(6 * sweat)):
        ph = (t * 0.5 + q * 0.37) % 1; glow(a, 300 + q * 260, 200 + ph * 500, 14, (240, 250, 255), 0.6 * sweat, c)
    return a


# ---------------------------------------------------------------- sheets
def filev(cam, pcs): return arr(compose('file', cam, pcs))


def pagev(t, cam, lit=(0, 0, 0), ring_k=0.0, extra=()):
    pcs = [P('page')] + [P('on_' + n, alpha=lit[i]) for i, n in enumerate(('safe', 'euclid', 'keter'))]
    if ring_k: pcs.append(P('ring', sx=max(0.01, ease(ring_k)), pivot=(720 - 150, 470)))
    return filev(cam, pcs + list(extra))


def bars_fn(t, items):
    def f(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv)
        for t0, x0, y, x1 in items:
            k = ease(ramp(t, t0, t0 + 0.45))
            if k: a = to_screen(x0, y - 22, c); b = to_screen(x0 + (x1 - x0) * k, y + 22, c); d.rectangle((a[0], a[1], b[0], b[1]), fill=(14, 12, 12, 255))
    return fn(f)


def stamp_on(cv, name, t, t0, pivot=(960, 540), cam=CAM0, s1=1.0):
    k = slam(t, t0)
    if k <= 0: return 0.0
    im, off = load('file')[1][name]
    draw(cv, im, off, P(name, s=lerp(1.6, 1.0, k) * s1, alpha=k, pivot=pivot), cam)
    return k


def sheetv(t, cam, name, bars=(), hl=None, dy=0.0, stamps=(), extra=()):
    pcs = [P(name, dy=dy), bars_fn(t, bars)] + list(extra)
    if hl: pcs.append(P(hl[0], alpha=0.35 * hl[1], dy=dy))
    cv = compose('file', cam, pcs); c = clamp(cam); sh = 0.0
    for nm, t0, piv in stamps:
        stamp_on(cv, nm, t, t0, cam=c, pivot=piv); sh = max(sh, pulse(t, t0, t0 + 0.25))
    return arr(cv), sh


def write_fn(x, y, s, k, size=44, col=(40, 50, 90), font=FH):
    n = int(len(s) * min(1, max(0, k)))
    return live_text(x, y, s[:n], size, col, font, anchor='lm') if n else fn(lambda cv, cam: None)


# ---------------------------------------------------------------- pure graphics
def dark_cv(rgb=(12, 12, 14)): return Image.new('RGBA', (W, H), rgb + (255,))


def ecgv(t, cam, rate=1.0):
    """a heart line scrolling right to left; rate 1 = calm, 2.4 = racing"""
    cv = dark_cv((8, 14, 12)); c = clamp(cam); d = ImageDraw.Draw(cv)
    for q in range(0, W, 80): d.line((q, 0, q, H), fill=(20, 40, 30, 255), width=1)
    for q in range(0, H, 80): d.line((0, q, W, q), fill=(20, 40, 30, 255), width=1)
    pts = []
    for i in range(0, 1960, 6):
        ph = ((i / 1920) * 4 * rate - t * rate * 1.2) % 1
        v = -260 * math.exp(-((ph - 0.5) / 0.012) ** 2) + 90 * math.exp(-((ph - 0.54) / 0.02) ** 2) - 40 * math.exp(-((ph - 0.75) / 0.05) ** 2)
        pts.append(to_screen(i, 560 + v, c))
    d.line(pts, fill=(90, 255, 150, 255), width=max(2, int(5 * c[2])))
    a = arr(cv); text_ = Image.fromarray(np.uint8(a)).convert('RGBA'); text(text_, c, 1700, 140, '%d BPM' % int(64 * rate), 54, (90, 255, 150), FD)
    return arr(text_)


def shapev(t, cam, morph=0.0, code=0.0, unknown=0.0):
    """a silhouette on a lit screen that stretches and bends; lines of code in no known language"""
    cv = dark_cv((10, 10, 12)); c = clamp(cam); d = ImageDraw.Draw(cv)
    a0 = to_screen(560, 160, c); a1 = to_screen(1360, 920, c); d.rectangle((a0[0], a0[1], a1[0], a1[1]), fill=(200, 220, 230, 255))
    m = morph; pts = []
    base = [(0, -300), (60, -250), (70, -170), (160, -140), (220, 40), (170, 60), (110, -60), (100, 320), (30, 320), (0, 100), (-30, 320), (-100, 320), (-110, -60), (-170, 60), (-220, 40), (-160, -140), (-70, -170), (-60, -250)]
    for i, (u, v) in enumerate(base):
        w = math.sin(i * 1.7 + t * 1.5) * 60 * m; u2 = u * (1 + 0.8 * m * math.sin(i * 0.9)) + w; v2 = v * (1 + 0.35 * m * math.cos(i * 1.3)) - 40 * m * (v < 0)
        pts.append(to_screen(960 + u2, 560 + v2, c))
    d.polygon(pts, fill=(20, 20, 24, 255))
    hx, hy = to_screen(960 + 40 * m * math.sin(t), 190 - 60 * m, c); rx, ry = 70 * (1 + 0.5 * m) * c[2], 84 * (1 - 0.2 * m) * c[2]
    d.ellipse((hx - rx, hy - ry, hx + rx, hy + ry), fill=(20, 20, 24, 255))
    if code:
        r = np.random.default_rng(9); glyphs = 'ʘϞ⟟ΞΨЖϟʭ⊿⋔⌬⍟⏃⏚⍜ɸ'
        for q in range(9):
            s = ''.join(r.choice(list(glyphs)) for _ in range(18)); n = int(len(s) * min(1, max(0, code * 9 - q)))
            text(cv, c, 1420, 200 + q * 80, s[:n], 40, (120, 255, 160), 'C:/Windows/Fonts/seguisym.ttf', anchor='lm')
    if unknown: text(cv, c, 1650, 600, '?', 260 * lerp(1.4, 1.0, ramp(unknown, 0, 0.3)), (255, 220, 60), FI, alpha=ramp(unknown, 0, 0.3))
    return arr(cv)


def delayv(t, cam, k=0.0):
    """COMMAND -> BODY: the delay bar shrinks by 12%"""
    cv = dark_cv((14, 14, 16)); c = clamp(cam); d = ImageDraw.Draw(cv)
    text(cv, c, 960, 220, 'TIME FROM COMMAND TO MOVEMENT', 54, (236, 230, 216), FI)
    for i, (lab, L, col) in enumerate((('OLD PART', 1.0, (150, 150, 156)), ('NEW PART', lerp(1.0, 0.88, ease(k)), (220, 60, 50)))):
        y = 440 + i * 220; a = to_screen(420, y - 40, c); b = to_screen(420 + 1080 * L, y + 40, c); d.rectangle((a[0], a[1], b[0], b[1]), fill=col + (255,))
        text(cv, c, 400, y, lab, 40, (236, 230, 216), FCB, anchor='rm')
    text(cv, c, 1560, 660, '-12%', 90, (255, 220, 60), FI, alpha=ramp(k, 0.8, 1.0))
    return arr(cv)


# ================================================================ COLD OPEN (c0p1 1.2-12.6, c0p2 13.6-20.9, c0p3 21.9-32.2)
T_LOCK = T('locked', 1.0) + 0.15


def A01(t, u):                                                          # first frame: the collar closes on her neck; tag 4 swings
    cl = ease(ramp(t, 0.0, T_LOCK)) if t < T_LOCK else 1.0
    return grade(neckv(t, mv((960, 600, 1.0), (960, 640, 1.25), u, 6.6), close=cl, t_shut=T_LOCK if t >= T_LOCK else None), t, shake=8 * pulse(t, T_LOCK, T_LOCK + 0.2))


def A02(t, u):                                                          # your hands: her hand rises on its own
    pose = held(t, [(0, 'down'), (T('hands', 6.5) + 0.25, 'up')]); return grade(puppetv(t, mv((960, 520, 1.3), (900, 480, 1.5), u, 1.1), pose, strings=0.0), t)


def A03(t, u): return grade(puppetv(t, mv((960, 820, 1.7), (960, 800, 1.9), u, 1.0), held(t, [(0, 'up'), (7.9, 'step')])), t)   # your legs
def A04(t, u): return grade(ruthv(t, mv((960, 430, 1.35), (960, 430, 1.6), u, 1.3), 'afraid', look=(-0.6, 0)), t)              # your face


def A05(t, u):                                                          # you stay awake, and you watch them move
    lk = path(t, [(10.0, (0.0, 0.0)), (11.0, (-0.9, 0.9)), (12.2, (-0.9, 0.9)), (12.8, (0.9, 0.9))])
    return grade(ruthv(t, mv((960, 420, 1.6), (960, 410, 2.1), u, 3.6), 'still', look=lk[:2], blink=[11.6]), t)


def A06(t, u):                                                          # a basement full of bodies; a mass suicide
    tr = torch_path(t, 13.6, 300, 980, 1300, 1000, 4.0, 300)
    return grade(basev(t, mv((900, 860, 1.2), (1000, 880, 1.35), u, 4.6), ['sheets', 'scratch', 'bench', 'remote_b'], bulb=0.0, torches=tr), t)


def A07(t, u):                                                          # but every one of them had fought first
    return grade(basev(t, mv((760, 950, 2.2), (800, 960, 2.6), u, 3.7), ['sheets', 'scratch', 'chair_down'], bulb=0.0, torches=[(800 + 30 * math.sin(t), 960, 260, 1.2)]), t, shake=4 * pulse(t, 18.3, 18.5))


def A08(t, u):                                                          # whose hand was on the remote
    return grade(remotev(t, mv((960, 600, 1.15), (960, 680, 1.5), u, 4.6), hand='finger', at=(btn_xy(53)[0] + 10, btn_xy(53)[1] - 70 + 20 * math.sin(t * 1.2))), t)


def A09(t, u):                                                          # this is SCP-010. Collars of Control.
    bg = remotev(t, (960, 600, 1.2), k_screen=0.6) * 0.25; cv = img(bg).convert('RGBA'); t0 = T('collars', 28.5); stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 31.8, 32.19)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


def CH1(t, u): return card(t, 1, 'THE BASEMENT', 32.19, 35.19)


# ================================================================ CHAPTER 1 (35.2-93.9)
def B01(t, u):                                                          # someone going missing, a small town in the Midwest
    cv = img(townv(t, mv((1240, 520, 1.15), (1240, 500, 1.45), u, 6.4))).convert('RGBA')
    text(cv, CAM0, 120, 120, 'MIDWEST, USA', 44, (236, 230, 216), FCB, anchor='lm', alpha=ramp(t, 36.0, 36.8))
    return grade(arr(cv), t)


def B02(t, u):                                                          # no date, and no names
    a, sh = sheetv(t, mv((960, 520, 1.2), (960, 560, 1.35), u, 4.1), 'nodate', bars=[(T('date', 42) - 0.1, 760, 556, 1240), (T('names', 43), 780, 700, 1260)]); return grade(a, t, shake=3 * sh)


def B03(t, u): return grade(farmv(t, mv((960, 600, 1.0), (960, 580, 1.12), u, 4.0), cars=ramp(t, 45.8, 48.8)), t)              # a man who lived alone
def B04(t, u): return grade(farmv(t, mv((960, 560, 1.12), (960, 500, 1.45), u, 2.7), cars=1.0, beams=ramp(t, 49.8, 50.4)), t)  # the police raided his house


def B05(t, u):                                                          # the trouble was in the basement: torches on the stairs
    tr = torch_path(t, 52.4, 560, 160, 300, 760, 2.2, 240, 1.2)
    return grade(basev(t, mv((420, 520, 1.5), (380, 640, 1.6), u, 3.2), [], bulb=0.0, torches=tr), t)


def B06(t, u):                                                          # several bodies
    tr = torch_path(t, 55.6, 260, 990, 1100, 1000, 2.4, 260)
    return grade(basev(t, mv((800, 940, 1.6), (820, 900, 1.3), u, 2.5), ['sheets'], bulb=0.0, torches=tr), t)


def B07(t, u):                                                          # one of them was the man himself
    tr = [(1440 + 10 * math.sin(t), 990, 200, 1.4)]
    return grade(basev(t, mv((1300, 960, 1.8), (1420, 980, 2.2), u, 3.1), ['sheets'], bulb=0.0, torches=tr), t)


def B08(t, u): return grade(townv(t, mv((700, 450, 1.4), (1200, 500, 1.4), u, 4.2), board=True), t)                           # people from the towns around it
def B09(t, u): return grade(townv(t, mv((870, 420, 2.0), (870, 400, 2.4), u, 3.4), board=True), t)                            # all reported missing


def B10(t, u):                                                          # it looked like a mass suicide; except for one thing
    k = ramp(t, 69.0, 71.0); ul = ease(ramp(t, 73.0, 73.6))
    def under(cv, cam):
        if ul: dline(cv, cam, [(760, 538), (760 + 420 * ul, 538)], (200, 30, 30), 6); dell(cv, cam, 1132, 500, 50 * ul, 54 * ul, None, outline=(200, 30, 30, 255), w=5)
    a, _ = sheetv(t, mv((960, 420, 1.3), (960, 480, 1.5), u, 6.3), 'notebook', extra=[write_fn(760, 500, 'Mass suicide?', k, 48), fn(under)])
    return grade(a, t)


def B11(t, u):                                                          # signs of a significant struggle
    return grade(basev(t, mv((900, 940, 1.8), (720, 960, 2.0), u, 5.2), ['scratch', 'chair_down'], bulb=0.0, torches=[(860 + 120 * math.sin(t * 0.6), 960, 300, 1.2)]), t)


def B12(t, u): return grade(basev(t, mv((900, 880, 1.2), (900, 900, 1.4), u, 4.8), ['sheets', 'scratch'], bulb=0.0, torches=[(900, 980, 520, 0.6)]), t)   # people who choose to die together


def B13(t, u):                                                          # six iron collars, and one remote control
    tr = torch_path(t, 85.1, 1100, 700, 1560, 580, 3.0, 260, 1.3)
    a = basev(t, mv((1300, 640, 1.4), (1520, 600, 2.0), u, 8.9), ['bench', 'collars6', 'remote_b'], bulb=0.0, torches=tr); return grade(xfade(a, BLACK, ramp(t, 93.5, 93.94)), t)


def CH2(t, u): return card(t, 2, 'SIX COLLARS, ONE REMOTE', 93.94, 97.44)


# ================================================================ CHAPTER 2 (97.4-174.1)
def C01(t, u): return grade(collarsv(t, mv((960, 580, 1.0), (960, 600, 1.15), u, 6.5)), t)                                   # six collars of cast iron
def C02(t, u): return grade(collarsv(t, mv((420, 600, 1.6), (1500, 600, 1.6), u, 2.2)), t)                                   # they look identical
def C03(t, u): return grade(collarsv(t, mv((COLM['cx'][2], 650, 2.4), (COLM['cx'][2], 660, 2.9), u, 3.5)), t)                # each one a numbered tag


def C04(t, u):                                                          # intricate parts; tiny batteries, five millimetres, a hundred volts
    def labs(cv, cam):
        c = clamp(cam); bx, by = COLM['battery']
        text(cv, c, bx, by - 110, '5 MM', 44, (255, 220, 60), FI, alpha=ramp(t, T('five', 113), T('five', 113) + 0.3))
        text(cv, c, bx, by + 100, '100 V', 44, (255, 220, 60), FI, alpha=ramp(t, T('hundred', 115), T('hundred', 115) + 0.3))
    cv = compose('collars', mv((960, 540, 1.0), (1060, 560, 1.35), u, 10.3), [P('cut', alpha=ease(ramp(t, 109.7, 110.6))), fn(labs)])
    a = lightmul(arr(cv), [(960, 360, 800, 1.1)], mv((960, 540, 1.0), (1060, 560, 1.35), u, 10.3), amb=0.2); return grade(a, t)


def C05(t, u):                                                          # they can be recharged
    cam = mv((1180, 580, 2.6), (1180, 580, 3.0), u, 2.3); bx, by = COLM['battery']
    def bars(cv, c_):
        n = int(5 * ramp(t, 120.0, 121.8)) + 1
        for q in range(5): dell(cv, c_, bx - 60 + q * 30, by - 80, 10, 14, (90, 255, 140) if q < n else (60, 60, 60))
    a = arr(compose('collars', cam, [P('cut'), fn(bars)])); return grade(lightmul(a, [(1180, 500, 400, 1.1)], cam, amb=0.3), t)


def C06(t, u): return grade(remotev(t, mv((960, 560, 1.0), (960, 540, 1.12), u, 7.7)), t)                                    # the remote: a heavy black box


def C07(t, u):                                                          # a small blue and white screen, a tuning dial, a hundred buttons
    cam = path(t, [(129.9, (580, 380, 2.2)), (T('tuning', 131) - 0.4, (580, 380, 2.3)), (T('tuning', 131) + 0.4, (1340, 380, 2.2)), (T('more', 133) - 0.3, (1340, 380, 2.3)), (T('more', 133) + 0.6, (960, 740, 1.4))])
    return grade(remotev(t, cam, dial=10 * math.sin(t * 0.8)), t)


def C08(t, u): return grade(remotev(t, mv((960, 740, 1.8), (960, 740, 2.2), u, 2.4)), t)                                     # none of them are labelled


def C09(t, u):                                                          # every collar listens on its own frequency
    return grade(remotev(t, mv((1100, 380, 1.7), (1200, 380, 2.0), u, 3.1), dial=lerp(0, 220, ease(ramp(t, 140.0, 142.8))), needle=lerp(0.2, 0.8, ease(ramp(t, 140.0, 142.8))), sig=0.6), t)


def C10(t, u):                                                          # all six found by trial and error
    lit = [n for i, n in enumerate((2, 3, 4, 5, 6, 7)) if t >= 143.4 + i * 0.6]
    return grade(collarsv(t, mv((960, 600, 1.05), (960, 620, 1.15), u, 4.3), lit=lit), t)


def C11(t, u):                                                          # turning a dial, pressing buttons, and watching who moved
    p1, p2 = T('pressing', 148), T('watching', 149)
    idx = 40 if t < p2 else 77; pr = max(pulse(t, p1, p1 + 0.15), pulse(t, p2, p2 + 0.15))
    return grade(remotev(t, mv((960, 600, 1.3), (960, 640, 1.5), u, 4.9), dial=lerp(0, 90, ease(ramp(t, 147.3, 148.4))), hand='finger', at=btn_xy(idx), press=pr, idx=idx), t)


def C12(t, u): return grade(stampv(t, mv((960, 760, 1.6), (960, 760, 1.9), u, 5.1)), t)                                      # a label in Russian
def C13(t, u): return grade(stampv(t, mv((960, 420, 1.3), (1100, 420, 1.8), u, 3.6)), t)                                     # workers, building a pyramid


def C14(t, u):                                                          # no company and no agency uses that logo
    cam = mv((960, 560, 1.05), (960, 560, 1.2), u, 8.0); cv = img(stampv(t, cam)).convert('RGBA'); t0 = T('words', 166) + 0.2
    stamp_on(cv, 'st_nomatch', t, t0, cam=clamp(cam), pivot=(960, 760)); return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.25))


def C15(t, u):                                                          # nobody knows who made them, or what for
    a = collarsv(t, mv((960, 580, 1.2), (960, 580, 1.0), u, 5.2), dark=0.3 + 0.4 * ramp(t, 171, 173.5)); return grade(xfade(a, BLACK, ramp(t, 173.6, 174.08)), t)


def CH3(t, u): return card(t, 3, 'PUPPET', 174.08, 177.58)


# ================================================================ CHAPTER 3 (177.6-240.7)
T_CLICK = T('lock', 180) + 0.1
FACE = (960, 300)


def D01(t, u): return grade(dclassv(t, mv((960, 560, 1.0), (960, 520, 1.15), u, 1.8), 'sit'), t)                            # this is what it does


def D02(t, u):                                                          # put a collar round a person's neck and lock it
    who = 'sit' if t < T_CLICK else 'sit_c'; gl = ramp(t, 179.4, T_CLICK) * (1 - ramp(t, T_CLICK + 0.3, T_CLICK + 1.2))
    return grade(dclassv(t, mv((960, 420, 1.5), (960, 400, 1.8), u, 2.6), who, gloves=gl), t, shake=6 * pulse(t, T_CLICK, T_CLICK + 0.2))


def D03(t, u):                                                          # whoever holds the remote controls their every movement
    t0 = T('controls', 183) ; return grade(remotev(t, mv((960, 640, 1.3), (960, 660, 1.6), u, 4.0), hand='finger', at=btn_xy(30), press=pulse(t, t0, t0 + 0.2), idx=30), t)


def D04(t, u):                                                          # not their thoughts. Their body.
    who = held(t, [(0, 'stand'), (T('their', 189.6), 'arm')]); return grade(dclassv(t, mv((960, 560, 1.0), (960, 520, 1.12), u, 3.6), who), t)


def D05(t, u):                                                          # the person inside is still there, still watching his own hands
    cam = path(t, [(191.4, (960, 300, 2.4)), (T('watching', 196), (960, 300, 2.6)), (T('watching', 196) + 1.2, (760, 180, 1.9))])
    return grade(dclassv(t, cam, 'arm'), t)


def D06(t, u): t0 = T('more', 200); return grade(remotev(t, mv((960, 660, 1.5), (960, 660, 1.7), u, 2.3), hand='finger', at=btn_xy(66), press=pulse(t, t0, t0 + 0.2), idx=66), t)   # more than move them


def D07(t, u):                                                          # switch on the body's fear, the rush of adrenaline. Or switch it off.
    off = ramp(t, T('or', 206.4), T('or', 206.4) + 0.8)
    return grade(eyev(t, mv((960, 560, 1.1), (960, 560, 1.4), u, 7.3), sweat=1 - off, shake=1 - off), t, shake=3 * (1 - off) * (math.sin(t * 40) > 0))


def D08(t, u):                                                          # heart race, hands shake. Or stop it.
    r = lerp(1.0, 2.5, ease(ramp(t, 209.5, 212.5))); r = lerp(r, 1.0, ease(ramp(t, 214.0, 215.5))); return grade(ecgv(t, (960, 540, 1.0), r), t)


def D09(t, u): return grade(shapev(t, mv((960, 540, 1.0), (960, 540, 1.1), u, 2.5), morph=ease(ramp(t, 216.8, 218.6))), t)  # it can change their shape
def D10(t, u): return grade(shapev(t, mv((960, 540, 1.1), (1180, 540, 1.2), u, 7.2), morph=0.8 + 0.2 * math.sin(t * 0.7), code=ramp(t, 220.5, 225.0)), t)   # its programming language
def D11(t, u): return grade(shapev(t, mv((1180, 540, 1.2), (1300, 540, 1.3), u, 2.8), morph=0.9, code=1.0, unknown=ramp(t, 226.3, 227.3)), t)   # nobody knows that language


def D12(t, u):                                                          # over a hundred buttons. No labels. No manual.
    ts = [(T('over', 228.8), 'OVER 100 BUTTONS.'), (T('no', 231.2), 'NO LABELS.'), (T('no', 232.7), 'NO MANUAL.')]
    cv = img(remotev(t, (960, 740, 1.6)) * 0.22).convert('RGBA'); words(cv, CAM0, ts, t, size=140)
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x, _ in ts))


def D13(t, u): return grade(remotev(t, mv((btn_xy(52)[0], btn_xy(52)[1], 2.0), (btn_xy(52)[0], btn_xy(52)[1], 2.6), u, 2.5), hand='finger', at=(btn_xy(52)[0], btn_xy(52)[1] - 40 + 10 * math.sin(t * 2))), t)   # every press is a guess


def D14(t, u):                                                          # and the guess happens to somebody else's body
    t0 = T('happens', 237.5); who = 'stand' if t < t0 else 'jerk'
    a = dclassv(t, mv((960, 560, 1.15), (960, 540, 1.0), u, 3.6), who, shake=pulse(t, t0, t0 + 0.4)); return grade(xfade(a, BLACK, ramp(t, 240.2, 240.68)), t, shake=6 * pulse(t, t0, t0 + 0.2))


def CH4(t, u): return card(t, 4, 'THE PARTS NOBODY CAN COPY', 240.68, 244.18)


# ================================================================ CHAPTER 4 (244.2-341.2)
def E01(t, u):                                                          # its object class is Safe
    t0 = T('safe', 245); k = ramp(t, t0, t0 + 0.25)
    return grade(pagev(t, mv((960, 400, 1.3), (840, 470, 1.8), u, 3.1), lit=(k, 0, 0), ring_k=ramp(t, t0 + 0.3, t0 + 1.1)), t, shake=3 * pulse(t, t0, t0 + 0.2))


def E02(t, u): return grade(lockersv(t, mv((960, 520, 1.0), (960, 500, 1.1), u, 5.2)), t)                                    # Site-19, numbered locked boxes
def E03(t, u): return grade(lockersv(t, mv((640, 330, 2.2), (980, 400, 2.2), u, 2.0)), t)                                    # only out for testing
def E04(t, u): return grade(dclassv(t, mv((960, 520, 1.0), (960, 480, 1.2), u, 4.6), 'stand'), t)                           # no one may wear them, except test subjects
def E05(t, u): return grade(labv(t, mv((960, 540, 1.0), (700, 560, 1.4), u, 6.9), ('c2',)), t)                              # how they work; they took one apart


def E06(t, u):                                                          # piece by piece, labelled, photographed; put back together; it still worked
    tb = T('put', 272); parts = ramp(t, 266.0, 267.0) * (1 - ramp(t, tb, tb + 1.0)); led = float(t >= T('still', 276) + 0.2)
    pcs = (['parts'] if parts > 0.5 else []) + (['c2'] if parts < 0.5 else [])
    fl = max(pulse(t, x, x + 0.08) for x in (268.2, 269.6, 270.9))
    return grade(labv(t, mv((960, 560, 1.0), (760, 560, 1.15), u, 12.3), pcs, leds=(led, 0), flash=fl), t)


def E07(t, u):                                                          # so they built a copy: collar number eight
    return grade(labv(t, mv((960, 560, 1.0), (1100, 560, 1.15), u, 4.2), ('c2', 'c8'), leds=(1, 0)), t)


def E08(t, u):                                                          # every part the same, the closest match they could find
    def lab_(cv, cam): text(cv, clamp(cam), 1300, 380, 'CLOSEST MATCH', 40, (200, 40, 36), FCB, alpha=ramp(t, 284.5, 285.2))
    cam = mv((1300, 540, 1.6), (1300, 540, 1.9), u, 6.2); a = arr(compose('lab', cam, [P('c2'), P('c8'), fn(lab_)]))
    a = lightmul(a, [(960, 400, 1000, 1.0)], cam, amb=0.5) * COOL; return grade(a, t)


def E09(t, u): return grade(labv(t, mv((1300, 520, 1.9), (1420, 500, 2.4), u, 3.1), ('c2', 'c8'), leds=(1, 0)), t)          # it did nothing


def E10(t, u):                                                          # those strange parts, from collar two into collar eight
    tw = path(t, [(291.9, (760, 600, 0)), (293.0, (700, 520, 0)), (295.6, (1360, 520, 0)), (296.5, (1400, 560, 0))])
    return grade(labv(t, mv((960, 560, 1.1), (1050, 560, 1.2), u, 5.0), ('c2', 'c8'), leds=(1, 0), tw=tw[:2], carry='part'), t)


def E11(t, u):                                                          # collar two died. Collar eight woke up.
    return grade(labv(t, mv((960, 540, 1.05), (960, 540, 1.15), u, 5.0), ('c2', 'c8'), leds=(float(t < T('died', 297.5) + 0.2), float(t >= T('woke', 300) + 0.1))), t)


def E12(t, u):                                                          # a handful of parts nobody on Earth can make
    cam = mv((1020, 570, 2.6), (1020, 570, 3.4), u, 6.1)
    def ring_(cv, c_): k = ease(ramp(t, 303.5, 304.5)); dell(cv, c_, 1020, 570, 90 * k + 1, 90 * k + 1, None, outline=(200, 30, 30, 255), w=5)
    a = arr(compose('lab', cam, [P('part'), fn(ring_)])); return grade(lightmul(a, [(1020, 520, 400, 1.1)], cam, amb=0.45) * COOL, t)


def E13(t, u):                                                          # they replaced a damaged transistor
    tw = path(t, [(308.0, (1500, 300, 0)), (310.5, (1360, 520, 0)), (311.6, (1360, 520, 0)), (313.0, (1500, 300, 0))])
    return grade(labv(t, mv((1300, 520, 1.6), (1320, 520, 1.9), u, 5.2), ('c8',), leds=(0, 1), tw=tw[:2], carry='transistor' if t < 311.6 else None), t)


def E14(t, u): return grade(delayv(t, (960, 540, 1.0), k=ramp(t, 314.2, 317.0)), t)                                         # commands reached the body twelve percent faster
def E15(t, u): return grade(labv(t, mv((1300, 540, 1.4), (1300, 520, 2.0), u, 4.2), ('c8',), leds=(0, 1)), t)              # they did not try to break it. They repaired it.


def E16(t, u):                                                          # one doctor, whose name is blacked out, left a note
    k = ease(ramp(t, 322.8, 323.6)); t0 = T('blacked', 324.5)
    a, sh = sheetv(t, mv((960, 520, 1.05), (960, 560, 1.2), u, 5.9), 'note', dy=lerp(700, 0, k), bars=[(t0, 690, 794, 1000)]); return grade(a, t, shake=3 * sh)


def E17(t, u):                                                          # works best at one job: unskilled labour
    a, _ = sheetv(t, mv((960, 420, 1.4), (960, 460, 1.6), u, 8.3), 'note', bars=[(0, 690, 794, 1000)], hl=('hl_note', ramp(t, T('making', 336) - 0.4, T('making', 336) + 0.6))); return grade(a, t)


def E18(t, u): return bigwords(t, T('making', 336.5), 'UNSKILLED LABOUR.', col=(236, 230, 216), size=130, bg=logov(t, (960, 560, 1.0)) * 0.25)   # making unskilled labour


def E19(t, u):                                                          # the logo is apt
    a = logov(t, mv((960, 560, 1.0), (1240, 600, 1.6), u, 1.7)); return grade(xfade(a, BLACK, ramp(t, 340.8, 341.23)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 341.23, 344.73)


# ================================================================ CHAPTER 5 (344.7-387.1)
def carry_pcs(t, dx=0.0): return [P('carry_a' if int(round(step(t, 2) * 2)) % 2 == 0 else 'carry_b', dx=dx)]


def F01(t, u):
    t0 = T('not', 344.9) + 0.2; cv = compose('file', (960, 540, 1.05), [P('blank')]); stamp_on(cv, 'st_notfile', t, t0, pivot=(960, 600))
    return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.3))


def F02(t, u):                                                          # our story: the basement, workers in step
    return grade(basev(t, mv((760, 620, 1.1), (880, 640, 1.25), u, 7.3), ['bench', 'spare', 'remote_b'] + carry_pcs(t, lerp(-60, 60, u / 7.3))), t)


def F03(t, u): return grade(basev(t, mv((1300, 600, 1.3), (1360, 600, 1.5), u, 4.3), carry_pcs(t, -100) + ['bench', 'spare', 'remote_b', 'man_back']), t)   # that is what he wanted


def F04(t, u):                                                          # four missing people, four collars
    lit = [i for i in range(4) if t >= T('four', 362.5) + 0.25 * i]
    return grade(basev(t, mv((600, 560, 1.3), (600, 520, 1.5), u, 3.4), ['bench', 'remote_b', 'row'], tags=(0, 1, 2, 3), lit=lit), t)


def F05(t, u): return grade(basev(t, mv((1400, 600, 2.2), (1420, 590, 2.6), u, 2.7), ['bench', 'spare', 'remote_b']), t)    # two spare on the bench


def F06(t, u):                                                          # stone all day; a row all night
    k = ease(ramp(t, 369.4, 370.4)); c = mv((700, 600, 1.15), (640, 580, 1.25), u, 5.0)
    a0 = basev(t, c, carry_pcs(t) + ['bench', 'spare', 'remote_b']); a1 = basev(t, c, ['bench', 'spare', 'remote_b', 'row'], bulb=0.6, night=1.0)
    return grade(xfade(a0, a1, k), t)


def F07(t, u): return grade(ruthv(t, mv((960, 420, 1.5), (960, 410, 1.9), u, 3.2), 'still', look=path(t, [(372.0, (0.0, 0.0)), (373.4, (0.0, 0.0)), (374.0, (0.8, 0.2))])[:2], blink=[372.6]), t)   # awake for every minute


def F08(t, u):                                                          # Ruth, a nurse from the next town, three weeks
    cam = path(t, [(375.2, (960, 760, 1.5)), (377.4, (1180, 820, 2.0)), (379.2, (960, 460, 1.3))])
    cv = img(ruthv(t, cam, 'still', look=(0.7, 0.1))).convert('RGBA'); text(cv, CAM0, 160, 980, 'RUTH', 50, (236, 230, 216), FCB, anchor='lm', alpha=ramp(t, 376.0, 376.6))
    return grade(arr(cv), t)


def F09(t, u): return grade(basev(t, mv((900, 560, 1.15), (1300, 560, 1.4), u, 2.9), ['row', 'bench', 'spare', 'remote_b', 'man_back'], bulb=0.8), t)   # she was watching how he used it


def F10(t, u):                                                          # which dial; which buttons; in what order
    t1, t2, t3 = T('which', 383.5), T('which', 384.9), T('in', 386)
    seq = [(t2, 14), (t2 + 0.35, 51), (t3, 88), (t3 + 0.3, 3)]; idx = None; pr = 0.0
    for t0, i in seq:
        if t >= t0: idx = i; pr = pulse(t, t0, t0 + 0.12) + 0.4
    at = btn_xy(idx) if idx is not None else (1280, 520)
    a = remotev(t, mv((1100, 520, 1.3), (960, 640, 1.5), u, 3.5), dial=lerp(0, 120, ease(ramp(t, t1, t1 + 0.8))), hand='finger', at=at, press=min(1, pr), idx=idx)
    return grade(xfade(a, BLACK, ramp(t, 386.7, 387.08)), t)


def CH6(t, u): return card(t, 6, 'THE SPARE COLLAR', 387.08, 390.58)


# ================================================================ CHAPTER 6 (390.6-424.1)
def G01(t, u):                                                          # every night, a button that let them sit down
    row = held(t, [(0, 'row'), (T('sit', 394) + 0.2, 'row_sit')]); tags = (0, 1, 2, 3) if row == 'row' else None
    return grade(basev(t, mv((900, 600, 1.0), (800, 640, 1.15), u, 5.2), [row, 'bench', 'spare', 'remote_b', 'man_back'], bulb=0.7, night=1.0), t)


def G02(t, u): return grade(basev(t, mv((1000, 640, 1.05), (1200, 640, 1.3), u, 4.6), ['row_sit', 'bench', 'spare', 'man_sleep'], bulb=0.7, night=1.0), t)   # he fell asleep first
def G03(t, u): return grade(ruthv(t, mv((960, 430, 1.6), (960, 430, 1.9), u, 3.8), 'still', look=path(t, [(400.4, (0.0, 0.0)), (401.4, (0.9, 0.0)), (402.4, (0.9, 0.0)), (403.0, (0.0, -0.5))])[:2], blink=[401.9]), t)   # the collars went quiet


def G04(t, u):                                                          # Ruth picked up one of the spare collars
    sp = 'spare' if t < 405.2 else 'spare1'
    return grade(basev(t, mv((1300, 640, 1.6), (1460, 620, 1.8), u, 3.0), ['row_sit3', 'bench', sp, 'man_sleep', 'ruth_up'], bulb=0.7, night=1.0), t)


def G05(t, u):                                                          # and she locked it around his neck
    t0 = T('neck', 408.2); who = 'man_sleep' if t < t0 else 'man_c'
    return grade(basev(t, mv((1250, 560, 2.2), (1250, 560, 2.6), u, 2.8), ['bench', 'spare1', who], bulb=0.7, night=1.0), t, shake=7 * pulse(t, t0, t0 + 0.2))


def G06(t, u):                                                          # RUTH: Sit down. (he lunges; she presses; he freezes)
    t0 = 410.1; who = 'man_lunge'
    return grade(basev(t, mv((1450, 600, 1.6), (1450, 600, 1.75), u, 1.9), ['bench', 'spare1', 'remote_b', who, 'ruth_remote'], bulb=0.7, night=1.0), t, shake=5 * pulse(t, t0, t0 + 0.2))


def G07(t, u): return grade(basev(t, mv((1100, 600, 1.15), (1300, 600, 1.35), u, 5.1), ['row_sit3', 'bench', 'spare1', 'man_c', 'ruth_remote'], bulb=0.7, night=1.0), t)   # someone else held the remote


def G08(t, u):                                                          # find the button that let them go
    x = 1200 - 500 * ease(ramp(t, 417.5, 421.0)); return grade(remotev(t, mv((960, 620, 1.3), (960, 700, 1.6), u, 5.5), hand='ruthfinger', at=(x, 800 + 30 * math.sin(t * 1.4))), t)


def G09(t, u): return grade(ruthv(t, mv((960, 430, 1.5), (960, 420, 1.8), u, 1.7), 'set', look=(0.6, 0.1)), t)            # RUTH: Hold on. I'll get us out.


def CH7(t, u): return card(t, 7, 'THE WRONG BUTTON', 424.13, 427.63)


# ================================================================ CHAPTER 7 (427.6-482.6)
def H01(t, u): t0 = T('pressed', 428); return grade(remotev(t, mv((960, 640, 1.4), (960, 660, 1.6), u, 2.1), hand='ruthfinger', at=btn_xy(27), press=pulse(t, t0, t0 + 0.2), idx=27), t)   # she pressed a button
def H02(t, u): t0 = T('jerked', 430.5); return grade(basev(t, mv((700, 560, 1.4), (700, 540, 1.55), u, 2.5), ['row3' if t < t0 else 'row3_jerk', 'bench'], bulb=0.7, night=1.0), t, shake=5 * pulse(t, t0, t0 + 0.2))   # someone's arm jerked up
def H03(t, u): t0 = T('another', 432.5); return grade(remotev(t, mv((960, 640, 1.5), (960, 640, 1.7), u, 1.9), hand='ruthfinger', at=btn_xy(70), press=pulse(t, t0, t0 + 0.2), idx=70), t)   # she pressed another
def H04(t, u): t0 = T('screamed', 434.4); return grade(basev(t, mv((560, 520, 1.6), (560, 520, 1.9), u, 2.3), ['row3_scream', 'bench'], bulb=0.7, night=1.0), t, shake=9 * pulse(t, t0, t0 + 0.4))   # someone screamed


def H05(t, u):                                                          # every press was a guess; every guess happened to somebody else
    n = '%d' % (3 + int(step(t, 3) * 3) % 5); return grade(remotev(t, mv((900, 420, 1.3), (900, 460, 1.5), u, 6.6), dial=t * 160, needle=0.5 + 0.4 * math.sin(t * 2.2), nums=n, sig=0.4), t)


def H06(t, u):                                                          # every time she turned the dial, she let go of him
    who = held(t, [(443.0, 'man_c'), (444.6, 'man_reach'), (445.6, 'man_c'), (446.3, 'man_reach')], fps=6)
    return grade(basev(t, mv((1450, 600, 1.5), (1420, 600, 1.7), u, 5.3), ['bench', 'spare1', who, 'ruth_remote'], bulb=0.7, night=1.0, swing=0.3), t)


def H07(t, u):                                                          # so they fought, over the remote: the struggle in held steps
    f = held(t, [(448.3, 'fight_a'), (449.4, 'fight_b'), (450.3, 'fight_c'), (451.4, 'fight_a'), (452.6, 'fight_b'), (453.7, 'fight_c'), (455.0, 'fight_b'), (456.2, 'fight_a'), (457.4, 'fight_c')], fps=6)
    ch = 'chair' if t < 452.0 else 'chair_down'
    return grade(basev(t, hand_held(mv((1000, 620, 1.2), (1000, 640, 1.35), u, 10.2), t, 10), ['bench', ch, f], bulb=0.8, night=0.6, swing=1.0), t, shake=3 * (math.sin(t * 17) > 0.6))


def H08(t, u): return grade(basev(t, mv((760, 950, 2.2), (800, 960, 2.5), u, 3.7), ['scratch', 'chair_down'], bulb=0.7, night=1.0, swing=0.6), t)   # the struggle the police found


def H09(t, u):                                                          # with the last of her strength, a button that reached every collar at once
    t0 = T('every', 465.5); a = remotev(t, mv((960, 560, 1.15), (960, 600, 1.4), u, 5.0), hand='thumb', at=btn_xy(64), press=float(t >= t0), idx=64, shake=1 - ramp(t, t0, t0 + 0.3),
                                         nums='3 4 5 6 7' if t >= t0 else None)
    return grade(a, t, shake=6 * pulse(t, t0, t0 + 0.25))


def H10(t, u): return grade(BLACK.copy(), t)                                                                                # silence, black


def H11(t, u): return grade(xfade(BLACK, remotev(t, mv((580, 380, 2.4), (580, 380, 2.7), u, 3.8), k_screen=0.5) * 0.55, ramp(t, 469.2, 470.4)), t)   # nobody knows what she meant it to do


def H12(t, u): return grade(basev(t, mv((900, 900, 1.15), (900, 920, 1.3), u, 3.3), ['sheets', 'scratch', 'chair_down', 'floorhand'], bulb=0.0, morning=1.0), t)   # the morning: the remote in her hand
def H13(t, u):
    a = basev(t, mv((960, 960, 2.0), (1030, 950, 2.8), u, 6.2), ['sheets', 'floorhand'], bulb=0.0, morning=1.0); return grade(xfade(a, BLACK, ramp(t, 482.2, 482.6)), t)   # her finger was the last one on the buttons


# ================================================================ END (c8p1 486.1-508.1, c8p2 509.1-513.1)
def I01(t, u): return grade(xfade(BLACK, basev(t, mv((900, 600, 1.0), (900, 620, 1.15), u, 10.4), ['bench', 'chair_down', 'scratch'], bulb=0.4, night=1.0), ease(ramp(t, 482.6, 485.0))), t)   # the file never says who held the remote
def I02(t, u): return grade(lockersv(t, mv((960, 540, 1.0), (960, 520, 1.12), u, 4.1)), t)                                  # where it is now
def I03(t, u): return grade(lockersv(t, mv((800, 400, 2.0), (800, 400, 2.5), u, 3.6)), t)                                   # in a locked box, at Site Nineteen


def I04(t, u):                                                          # repaired. Twelve percent faster.
    ts = [(T('repaired', 500.5), 'REPAIRED.'), (T('twelve', 501), '12% FASTER.')]
    cv = img(lockersv(t, (800, 400, 2.5)) * 0.22).convert('RGBA'); words(cv, CAM0, ts, t, size=150)
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x, _ in ts))


def I05(t, u):                                                          # a doctor wrote that it works best for making workers
    ex = [write_fn(760, 360, 'SCP-010-3', ramp(t, 504.0, 504.8), 34, (40, 36, 34), FCB), write_fn(840, 440, 'D-class', ramp(t, 505.0, 505.7), 34, (40, 36, 34), FCB),
          write_fn(720, 520, 'LABOUR', ramp(t, T('workers', 507) - 0.2, T('workers', 507) + 0.4), 34, (200, 30, 30), FCB)]
    a, _ = sheetv(t, mv((960, 500, 1.2), (960, 480, 1.4), u, 5.4), 'log', extra=ex); return grade(a, t)


def I06(t, u):                                                          # whoever holds the remote is always at the top of the pyramid
    a = logov(t, mv((960, 600, 1.0), (960, 260, 2.2), u, 4.0), 'top'); return grade(xfade(a, BLACK, ramp(t, 512.6, 513.06)), t)


RULE_T = 513.5


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 010', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER LET IT CLOSE.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(mv((960, 600, 1.0), (960, 620, 1.08), u, 16), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, 517.5, 518.5))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 010', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'NEVER LET IT CLOSE.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (6.6, 'A02'), (7.7, 'A03'), (8.7, 'A04'), (10.0, 'A05'), (13.6, 'A06'), (18.2, 'A07'), (21.86, 'A08'), (26.5, 'A09'), (32.19, 'CH1'),
         (35.19, 'B01'), (41.6, 'B02'), (45.71, 'B03'), (49.7, 'B04'), (52.38, 'B05'), (55.62, 'B06'), (58.1, 'B07'), (61.2, 'B08'), (65.4, 'B09'),
         (68.74, 'B10'), (75.0, 'B11'), (80.25, 'B12'), (85.07, 'B13'), (93.94, 'CH2'),
         (97.44, 'C01'), (103.9, 'C02'), (106.1, 'C03'), (109.62, 'C04'), (119.9, 'C05'), (122.24, 'C06'), (129.9, 'C07'), (137.6, 'C08'), (139.94, 'C09'),
         (143.0, 'C10'), (147.3, 'C11'), (152.2, 'C12'), (157.3, 'C13'), (160.9, 'C14'), (168.9, 'C15'), (174.08, 'CH3'),
         (177.58, 'D01'), (179.4, 'D02'), (T('whoever', 182) - 0.1, 'D03'), (187.79, 'D04'), (191.4, 'D05'), (199.43, 'D06'), (201.7, 'D07'), (209.0, 'D08'),
         (216.36, 'D09'), (218.9, 'D10'), (226.14, 'D11'), (228.9, 'D12'), (234.65, 'D13'), (237.1, 'D14'), (240.68, 'CH4'),
         (244.18, 'E01'), (247.32, 'E02'), (252.5, 'E03'), (254.5, 'E04'), (259.08, 'E05'), (266.0, 'E06'), (278.35, 'E07'), (282.6, 'E08'), (288.8, 'E09'),
         (291.88, 'E10'), (296.9, 'E11'), (301.9, 'E12'), (308.02, 'E13'), (313.2, 'E14'), (318.4, 'E15'), (322.6, 'E16'), (328.5, 'E17'), (336.8, 'E18'),
         (339.5, 'E19'), (341.23, 'CH5'),
         (344.73, 'F01'), (349.3, 'F02'), (356.6, 'F03'), (360.86, 'F04'), (364.3, 'F05'), (367.0, 'F06'), (372.0, 'F07'), (375.22, 'F08'), (380.7, 'F09'),
         (383.6, 'F10'), (387.08, 'CH6'),
         (390.58, 'G01'), (395.8, 'G02'), (400.35, 'G03'), (404.15, 'G04'), (407.13, 'G05'), (409.94, 'G06'), (411.88, 'G07'), (416.96, 'G08'), (422.41, 'G09'),
         (424.13, 'CH7'),
         (427.63, 'H01'), (429.7, 'H02'), (432.2, 'H03'), (434.1, 'H04'), (436.41, 'H05'), (443.01, 'H06'), (448.27, 'H07'), (458.4, 'H08'), (462.05, 'H09'),
         (467.05, 'H10'), (469.25, 'H11'), (473.07, 'H12'), (476.4, 'H13'),
         (482.6, 'I01'), (493.0, 'I02'), (497.1, 'I03'), (500.7, 'I04'), (503.7, 'I05'), (509.08, 'I06'), (513.06, 'BLK'), (513.4, 'RULE'), (517.0, 'TAIL')]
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
