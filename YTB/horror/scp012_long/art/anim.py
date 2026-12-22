"""The paper animator for SCP-012 A BAD COMPOSITION (long-form, 16:9, 1920x1080). Pieces from sets.py; rain, lightning, torch beams,
the reaching hand, the infrared look and the monitor screens are drawn live. Engine from episodes 2 to 11.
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



# ================================================================ SCP-012: the views
TOMBM = load('tomb')[4]; SCOREM = load('score')[4]; VAULTM = load('vault')[4]; MONM = load('monitor')[4]; CELLM = load('cell')[4]
IRC = np.array([0.55, 1.0, 0.62], np.float32)
CUR_D = 4.0
PGX0, PGY0, PGX1, PGY1 = SCOREM['pg']; SY0, SGAP = SCOREM['sy0'], SCOREM['sgap']


def M(c0, c1, u): return lerp3(c0, c1, ease(u / max(CUR_D, 0.1)))
def S_(i): return SY0 + i * SGAP


def ir(a, k=1.0):
    """night vision: brightness kept, turned grey-green, a little noise"""
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32); lum = np.clip((lum - 10) * 1.5, 0, 255)
    g = lum[..., None] * IRC
    return xfade(a, g, k)


def rain_fn(t, n=160, k=1.0, col=(170, 180, 200)):
    def f(cv, cam):
        d = ImageDraw.Draw(cv)
        for q in range(n):
            ph = (t * (1.6 + (q % 5) * 0.2) + q * 0.0613) % 1.0; x = (q * 173) % 2000 - 40 - ph * 120; y = ph * 1200 - 60
            d.line((x, y, x - 14, y + 46), fill=col + (int(110 * k),), width=2)
    return fn(f)


def lightning(t, times, a):
    """white strike flashes at the given times: returns (array, brightness)"""
    k = max([math.exp(-(t - t0) * 7) * (1 if (t - t0) < 0.08 or (t - t0) > 0.16 else 0.3) for t0 in times if t >= t0] or [0.0])
    return k


def bolt_fn(t, t0, x0, y0, x1, y1, seed=1):
    def f(cv, cam):
        if not (t0 <= t < t0 + 0.25): return
        g = np.random.default_rng(seed); pts = [(x0, y0)]
        for q in range(1, 9): u = q / 8; pts.append((lerp(x0, x1, u) + g.uniform(-50, 50) * (1 - abs(2 * u - 1)), lerp(y0, y1, u)))
        dline(cv, cam, pts, (250, 250, 255), 6); dline(cv, cam, pts, (200, 210, 255), 14, 90)
    return fn(f)


def beam_fn(x0, y0, x1, y1, w0=8, w1=90, k=1.0, col=(255, 240, 200)):
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        P_ = [to_screen(x0 + nx * w0, y0 + ny * w0, c), to_screen(x1 + nx * w1, y1 + ny * w1, c), to_screen(x1 - nx * w1, y1 - ny * w1, c), to_screen(x0 - nx * w0, y0 - ny * w0, c)]
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(P_, fill=col + (int(60 * k),))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    return fn(f)


def hand_fn(x, y, ang=0.0, k=1.0, s=1.0, tip=True):
    """a bare forearm and hand reaching up to (x, y); the fingertip red"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); d = ImageDraw.Draw(cv); a = math.radians(ang); dx, dy = math.sin(a), -math.cos(a)
        bx, by = x - dx * 700 * s, y - dy * 700 * s; nx, ny = -dy, dx
        arm = [(bx + nx * 46 * s, by + ny * 46 * s), (x + nx * 26 * s - dx * 60 * s, y + ny * 26 * s - dy * 60 * s), (x - nx * 26 * s - dx * 60 * s, y - ny * 26 * s - dy * 60 * s), (bx - nx * 46 * s, by - ny * 46 * s)]
        d.polygon([to_screen(px, py, c) for px, py in arm], fill=(200, 160, 132, int(255 * k)))
        for q, (o, L_) in enumerate(((-18, 70), (-6, 86), (6, 80), (18, 66))):
            fx0, fy0 = x + nx * o * s - dx * 60 * s, y + ny * o * s - dy * 60 * s; fx1, fy1 = fx0 + dx * L_ * s, fy0 + dy * L_ * s
            d.line([to_screen(fx0, fy0, c), to_screen(fx1, fy1, c)], fill=(200, 160, 132, int(255 * k)), width=max(1, int(13 * s * c[2])))
            if tip and q == 1: sx, sy = to_screen(fx1, fy1, c); r = 7 * s * c[2]; d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(140, 16, 20, int(255 * k)))
    return fn(f)


def stormv(t, cam, pcs=('chapel', 'ground'), strikes=(), rain=1.0, day=0.0, fx=()):
    a = arr(compose('storm', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx) + ([rain_fn(t, k=rain)] if rain else [])))
    k = lightning(t, strikes, a)
    a = a * lerp3(np.array([0.7, 0.76, 0.95], np.float32), np.array([1.1, 1.08, 1.04], np.float32), day)
    return np.clip(xfade(a, a * 2.4 + 40, k), 0, 255)


def digv(t, cam, pcs=('workers',), fx=()):
    return arr(compose('dig', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx))) * np.array([1.0, 1.0, 1.02], np.float32)


def tombv(t, cam, pcs=('page',), lights=(), amb=0.12, strikes=(), fx=(), beams=()):
    a = arr(compose('tomb', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(beams) + list(fx)))
    k = lightning(t, strikes, a)
    lit = lightmul(a, list(lights), cam, amb=amb) * np.array([1.04, 0.98, 0.9], np.float32)
    return np.clip(xfade(lit, a * 1.5 * np.array([0.9, 0.95, 1.1], np.float32), k), 0, 255)


def campv(t, cam, lit=1.0, fx=()):
    pcs = [P('tent'), P('lit', alpha=lit), P('shadow', alpha=lit, dy=2 * math.sin(t * 14) * lit)] + list(fx) + [rain_fn(t)]
    a = arr(compose('camp', cam, pcs)); c = clamp(cam)
    if lit: glow(a, 980, 640, 260, (255, 200, 120), 0.25 * lit, c)
    return np.clip(a, 0, 255)


def scorev(t, cam, n=11, extra=(), empty=None, fill=None, glass=False, mag=None, light=None, amb=1.0, newnote=0.0, tube=False):
    pcs = [P('page')] + [P('st%d' % i) for i in range(11, n)]
    if empty is not None: pcs.append(P('emp%d' % empty))
    if fill is not None: pcs.append(P('st%d' % fill[0], alpha=fill[1]))
    if newnote: pcs.append(P('newnote', alpha=newnote))
    if glass: pcs.append(P('glass'))
    if mag: pcs.append(P('mag', dx=mag[0], dy=mag[1]))
    if tube: pcs.append(P('tube'))
    a = arr(compose('score', cam, pcs + list(extra)))
    if light: a = lightmul(a, light, cam, amb=amb)
    return np.clip(a, 0, 255)


def cellv(t, cam, pcs=('lamp', 'res', 'empty'), flicker=0.0, fx=()):
    a = arr(compose('cell', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx)))
    fl = 1.0 - flicker * (0.6 * (math.sin(t * 31) * math.sin(t * 7.3) > 0.2))
    a = lightmul(a, [(960, 500, 600, 1.0 * fl), (500, 300, 400, 0.25)], cam, amb=0.45 * (0.6 + 0.4 * fl))
    return np.clip(a * np.array([1.0, 1.0, 1.04], np.float32), 0, 255)


def hallv(t, cam, pcs=('chairs',), spots=None, wob=0.0, amb=0.55, fx=()):
    a = arr(compose('hall', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx)))
    L = spots if spots is not None else [(960, 600, 800, 0.9)]
    a = lightmul(a, L, cam, amb=amb) * np.array([1.06, 0.98, 0.9], np.float32)
    if wob: a = wobble(a, t, wob)
    return np.clip(a, 0, 255)


def vaultv(t, cam, pcs=('box',), irk=1.0, light=None, sway=0.0, fx=(), alarm=0.0):
    cx, cy = VAULTM['box'][0], 70; r = 1.4 * math.sin(t * 0.9) * sway
    pp = [P(n, rot=r, pivot=(cx, cy)) if n in ('box', 'box_open') else (P(n) if isinstance(n, str) else n) for n in pcs] + list(fx)
    a = arr(compose('vault', cam, pp))
    if light: a = lightmul(a, light, cam, amb=0.35)
    a = ir(a * 0.8 + 10, irk)
    if alarm: a = a * lerp3((1, 1, 1), (1.3, 0.55, 0.5), alarm * (0.5 + 0.5 * (math.sin(t * 9) > 0)))
    return np.clip(a, 0, 255)


def screen_img(arr_src, w, h, irk=1.0):
    im = img(ir(arr_src, irk)).resize((w, h), Image.BILINEAR); a = np.asarray(im, np.float32)
    a[::4] *= 0.82
    return a


def monitorv(t, cam, pcs=('sand',), screen=None, irk=1.0):
    """the monitoring room; screen is a full-frame array drawn into the monitor"""
    world = compose('monitor', CAM0, []); x0, y0, x1, y1 = MONM['scr']
    if screen is not None: world.paste(img(screen_img(screen, x1 - x0, y1 - y0, irk)).convert('RGBA'), (x0, y0))
    for n in pcs:
        p = P(n) if isinstance(n, str) else n; im, off = load('monitor')[1][p['name']]; p['pivot'] = p['pivot'] or (960, 540); draw(world, im, off, p, CAM0)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 255)); draw(cv, world.resize((2 * W, 2 * H), Image.BILINEAR), (0, 0), P('w'), clamp(cam))
    a = arr(cv)
    if screen is not None: glow(a, (x0 + x1) / 2, (y0 + y1) / 2, 420, (120, 255, 150), 0.12, clamp(cam))
    return np.clip(a, 0, 255)


def bigcap(cv, s, t, t0, x=120, y=120, size=44):
    text(cv, CAM0, x, y, s, size, (236, 230, 216), FCB, anchor='lm', alpha=ramp(t, t0, t0 + 0.6))


def capped(a, s, t, t0, **kw):
    cv = img(a).convert('RGBA'); bigcap(cv, s, t, t0, **kw); return arr(cv)


# ---------------------------------------------------------------- handy
LED = TOMBM['ledge']; MAE = TOMBM['maestro']; BX = VAULTM['box']
PAGE_W = (960, 545, 1.0)


def page_lines_light(n):                                                # light pools down the page
    return [(960, S_(i), 260, 0.5) for i in range(0, n, 3)]


# ================================================================ COLD OPEN
def A01(t, u):                                                          # first frame: the page in a beam, a hand reaches for it
    hy = lerp(1150, S_(6) + 30, ease(ramp(t, 0.0, 5.4)))
    a = scorev(t, M((960, 420, 1.5), (960, 360, 1.9), u), extra=[hand_fn(1000, hy, -8, 1.0, 1.4)], light=[(960, 360, 380, 1.3)], amb=0.04)
    return grade(a, t)


def A02(t, u):                                                          # everyone who has tried has been hurt: a new red note appears
    return grade(scorev(t, M((PGX1 - 140, S_(2) + 20, 3.4), (PGX1 - 120, S_(2) + 10, 4.2), u), newnote=ramp(t, 8.9, 9.3), light=[(PGX1 - 100, S_(2), 300, 1.2)], amb=0.1), t)


def A03(t, u):                                                          # the ones who finished a part did not survive it: stands tip one by one
    tt = [11.0 + i * 0.45 for i in range(5)]
    pcs = ['chairs'] + [P('stand%d' % i, alpha=float(t < tt[i])) for i in range(5)] + [P('tip%d' % i, alpha=float(t >= tt[i])) for i in range(5)]
    return grade(hallv(t, M((960, 640, 1.15), (960, 660, 1.25), u), pcs, spots=[(960, 700, 700, 0.6)], amb=0.18), t, shake=2 * max(pulse(t, x, x + 0.15) for x in tt))


def A04(t, u):                                                          # every one of them said the same thing: impossible to complete
    a, _ = sheetv(t, M((960, 560, 1.2), (960, 760, 1.5), u), 'report', extra=[write_fn(800, 790, 'impossible to complete', ramp(t, 16.7, 18.6), 44, (40, 30, 30))]); return grade(a, t)


def A05(t, u): return grade(vaultv(t, M((960, 420, 1.1), (960, 360, 1.5), u), ['box'], sway=1.0), t)                          # by the end of this file, you will know why


def A06(t, u):                                                          # this is SCP-012. A Bad Composition.
    bg = scorev(t, (960, 500, 1.3), light=[(960, 400, 500, 1.0)], amb=0.05) * 0.3; cv = img(bg).convert('RGBA'); t0 = 25.9; stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 27.8, 28.3)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


def CH1(t, u): return card(t, 1, 'THE STORM', 28.3, 30.76)


# ================================================================ CHAPTER 1
ST1 = [31.7, 34.9, 35.7, 39.3]


def B01(t, u): return grade(stormv(t, M((1000, 560, 1.0), (1150, 520, 1.2), u), strikes=ST1, fx=[bolt_fn(t, 34.9, 600, 0, 700, 560, 3)]), t)                  # a storm in northern Italy
def B02(t, u):                                                          # a hillside had split open
    ts = 39.3; gr = 'ground' if t < ts else 'cave'
    return grade(stormv(t, M((1200, 560, 1.3), (1250, 600, 1.6), u), ['chapel', gr], strikes=ST1, fx=[bolt_fn(t, ts, 1180, 0, 1240, 380, 5)]), t, shake=8 * pulse(t, ts, ts + 0.3))


def B03(t, u): return grade(stormv(t, M((1250, 640, 2.0), (1250, 660, 3.0), u), ['chapel', 'cave'], strikes=[42.4]), t)       # an old tomb that nobody knew was there


def B04(t, u):                                                          # an archaeologist named K.M. Sandoval
    a = digv(t, M((980, 540, 1.6), (980, 600, 1.9), u), ['workers', P('sandoval', dy=lerp(-40, 30, ease(u / CUR_D)))]); return grade(capped(a, 'K.M. SANDOVAL', t, 46.6, y=1000, size=56), t)


TIPS = TOMBM['tips']


def B05(t, u):                                                          # a salvage team from Site 19 went down
    bm = [beam_fn(TIPS[0][0], TIPS[0][1], 800, 300 + 60 * math.sin(t), k=1), beam_fn(TIPS[1][0], TIPS[1][1], 1100, 360, k=1), beam_fn(TIPS[2][0], TIPS[2][1], 1300, 200 + 50 * math.sin(t * 0.8), k=1)]
    a = tombv(t, M((960, 600, 1.0), (960, 580, 1.1), u), ['workers'], lights=[(800, 340, 200, 0.8), (1100, 380, 200, 0.8), (1300, 240, 200, 0.7), (960, 900, 900, 0.15)], beams=bm)
    return grade(capped(a, 'SITE 19 SALVAGE TEAM', t, 51.0), t)


def B06(t, u):                                                          # they were the first to find it: a beam finds the page
    bx = lerp(700, LED[0], ease(ramp(t, 54.6, 56.4)))
    a = tombv(t, M((960, 520, 1.3), (960, LED[1], 2.4), u), ['page'], lights=[(bx, LED[1], 160, 1.1)], beams=[beam_fn(500, 900, bx, LED[1], 6, 70)]); return grade(a, t)


def B07(t, u):                                                          # at the top, a title. On Mount Golgotha.
    return grade(scorev(t, M((960, 260, 2.0), (960, 140, 2.8), u), light=[(960, 140, 360, 1.2)], amb=0.15), t)


T2 = TOMBM['tips2']


def B08(t, u):                                                          # two of the men stood looking at it for a long time
    a = tombv(t, M((960, 600, 1.2), (960, 520, 1.45), u), ['page', 'two'], lights=[(LED[0], LED[1], 180, 1.1), (960, 760, 400, 0.4)],
              beams=[beam_fn(T2[0][0], T2[0][1], LED[0] - 20, LED[1]), beam_fn(T2[1][0], T2[1][1], LED[0] + 20, LED[1])]); return grade(a, t)


def B09(t, u): return grade(campv(t, M((980, 620, 1.3), (980, 640, 1.6), u)), t)                                                  # that night, both of them tried to finish the music


def B10(t, u):                                                          # their own blood: red notes, close
    return grade(scorev(t, M((800, S_(5), 3.0), (1000, S_(5) + 10, 3.4), u), light=[(900, S_(5), 400, 1.1)], amb=0.1), t)


def B11(t, u):                                                          # they nearly died; both gone insane: the light goes out
    a = campv(t, M((980, 640, 1.6), (980, 600, 1.3), u), lit=1.0 - ramp(t, 84.7, 84.9)); return grade(xfade(a, BLACK, ramp(t, 88.0, 88.81)), t)


def CH2(t, u): return card(t, 2, 'RED INK', 88.81, 92.31)


# ================================================================ CHAPTER 2
def C01(t, u):                                                          # the Foundation took the page: under glass, labels
    a = scorev(t, M((960, 545, 1.0), (960, 545, 1.08), u), glass=True, light=[(960, 500, 700, 1.2)], amb=0.2); cv = img(a).convert('RGBA')
    text(cv, CAM0, 1640, 440, 'HANDWRITTEN', 40, (236, 230, 216), FCB, alpha=ramp(t, 95.2, 95.6)); text(cv, CAM0, 1640, 490, 'SCORE', 40, (236, 230, 216), FCB, alpha=ramp(t, 95.6, 96.0))
    text(cv, CAM0, 280, 560, '"ON MOUNT', 34, (200, 40, 36), FCB, alpha=ramp(t, 93.0, 93.4)); text(cv, CAM0, 280, 604, 'GOLGOTHA"', 34, (200, 40, 36), FCB, alpha=ramp(t, 93.0, 93.4))
    return grade(arr(cv), t)


def C02(t, u):                                                          # only a piece; a larger set that is not finished
    a = scorev(t, M((960, 560, 1.6), (960, 860, 2.2), u), light=[(960, 900, 500, 1.0)], amb=0.2)
    return grade(capped(a, 'INCOMPLETE', t, 106.5, x=1500, y=980, size=56), t)


def C03(t, u):                                                          # red and black ink, under the magnifier
    mx = lerp(-60, 80, ease(u / CUR_D)); return grade(scorev(t, M((900, 420, 1.6), (960, 440, 1.9), u), mag=(mx, 0), light=[(900 + mx, 420, 360, 1.2)], amb=0.25), t)


def C04(t, u):                                                          # it was not. The ink is human blood.
    a = scorev(t, M((960, 560, 1.2), (960, 640, 1.5), u), tube=True, light=[(960, 600, 500, 1.2)], amb=0.15); cv = img(a).convert('RGBA')
    k = slam(t, 122.9, 0.15); text(cv, CAM0, 960, 160, 'HUMAN BLOOD', 110 * lerp(1.3, 1.0, k), (220, 36, 36), FI, alpha=k)
    return grade(arr(cv), t, shake=5 * pulse(t, 122.9, 123.1))


def C05(t, u):                                                          # not from one person; from many different people
    rows = ['SUBJECT A', 'SUBJECT B', 'SUBJECT C', 'SUBJECT D', 'SUBJECT E', 'SUBJECT F']
    ex = [write_fn(840, 620, 'HUMAN BLOOD', 1.0, 40, (200, 20, 24), FCB)] + [write_fn(620 + (i % 2) * 360, 700 + (i // 2) * 60, rows[i], ramp(t, 127.9 + i * 0.25, 128.2 + i * 0.25), 32, (40, 36, 34), FCB) for i in range(6)]
    a, _ = sheetv(t, M((960, 520, 1.15), (960, 640, 1.4), u), 'result', extra=ex); return grade(a, t)


def C06(t, u):                                                          # every part written by someone different: the hands change line to line
    y = lerp(S_(1), S_(9), ease(u / CUR_D)); a = scorev(t, (960, y, 2.6), light=[(960, y, 500, 1.2)], amb=0.2); return grade(xfade(a, BLACK, ramp(t, 136.2, 136.63)), t)


def CH3(t, u): return card(t, 3, 'THE TESTS', 136.63, 140.13)


# ================================================================ CHAPTER 3
def D01(t, u):                                                          # test subjects were let in to see it
    ts = 145.4; pcs = ['lamp', 'res', P('door_open', alpha=float(t >= ts - 0.6))] + ([P('sub_walk')] if t < ts + 0.6 else []) + [P('sub_sit') if t >= ts + 0.6 else P('empty')]
    return grade(cellv(t, M((960, 560, 1.0), (980, 560, 1.06), u), pcs), t)


def D02(t, u):                                                          # every one of them did the same thing: he leans in
    pc = held(t, [(0, 'sub_sit'), (148.6, 'sub_lean')], fps=4); return grade(cellv(t, M((960, 600, 1.4), (960, 640, 1.9), u), ['lamp', pc], flicker=ramp(t, 148.6, 149.4)), t)


def D03(t, u):                                                          # they hurt themselves to get blood: the window, one looks away
    rs = held(t, [(0, 'res'), (151.0, 'res_away')]); return grade(cellv(t, M((500, 300, 2.6), (500, 300, 2.9), u), ['lamp', rs, 'sub_lean'], flicker=0.6), t)


def D04(t, u):                                                          # then came psychosis, and massive injuries: the lamp stutters, the room red
    a = cellv(t, M((960, 400, 1.3), (960, 300, 1.6), u), ['lamp', 'res_away', 'sub_lean'], flicker=1.0)
    return grade(a * lerp3((1, 1, 1), (1.2, 0.6, 0.55), ramp(t, 157.2, 158.0)), t, shake=3 * pulse(t, 157.3, 157.5))


def D05(t, u):                                                          # a few managed to finish one section: SECTION COMPLETE
    t0 = 163.4; a, sh = sheetv(t, M((960, 520, 1.15), (960, 540, 1.3), u), 'report', stamps=[('st_done', t0, (960, 560))]); return grade(a, t, shake=5 * sh)


def D06(t, u): return grade(cellv(t, M((960, 600, 1.2), (960, 640, 1.5), u), ['lamp', 'res', 'empty'], flicker=0.2), t)          # none of them survived it


def D07(t, u):                                                          # they all said the same thing: impossible to complete
    a, _ = sheetv(t, M((960, 600, 1.3), (960, 760, 1.6), u), 'report', extra=[write_fn(800, 790, 'impossible to complete', ramp(t, 176.3, 178.1), 44, (40, 30, 30))]); return grade(a, t)


def D08(t, u):                                                          # someone tried to play it: the conductor lifts his baton
    cd = held(t, [(0, 'cond_dn'), (180.3, 'cond_up')]); pcs = ['chairs'] + ['stand%d' % i for i in range(5)] + ['musicians', cd]
    return grade(hallv(t, M((960, 600, 1.0), (960, 560, 1.1), u), pcs), t)


def D09(t, u):                                                          # a disagreeable cacophony: the baton falls, it all clashes
    cd = held(t, [(0, 'cond_up'), (182.4, 'cond_dn')]); pcs = ['chairs'] + ['stand%d' % i for i in range(5)] + ['musicians', cd]
    j = [P('musicians', dx=0)] if False else []
    a = hallv(t, M((960, 560, 1.1), (900, 520, 1.5), u), pcs, wob=lerp(0, 10, ramp(t, 182.5, 185.5)))
    return grade(xfade(a, BLACK, ramp(t, 195.3, 195.83)), t, shake=3 * ramp(t, 184.3, 186) * (1 - ramp(t, 190, 194)))


def CH4(t, u): return card(t, 4, 'THE DARK ROOM', 195.83, 199.33)


# ================================================================ CHAPTER 4
def E01(t, u):                                                          # object class Euclid
    te = 200.9; a = pagev(t, M((960, 420, 1.15), (960, 470, 1.4), u), lit=(0, ramp(t, te, te + 0.3), 0), ring_k=ramp(t, te, te + 0.6))
    return grade(a, t)


def E02(t, u):                                                          # a dark room, all the time; only through infrared
    k = ramp(t, 208.6, 209.3); a = vaultv(t, M((960, 560, 1.0), (960, 520, 1.1), u), ['box'], irk=k) * lerp(0.25, 1.0, k)
    cv = img(a).convert('RGBA'); t0 = 208.9; stamp_on(cv, 'st_ir', t, t0, cam=CAM0, s1=0.6, pivot=(1500, 900))
    return grade(arr(cv), t, shake=4 * pulse(t, t0, t0 + 0.2))


def E03(t, u):                                                          # anyone who sees it in other light is taken out at once
    to = 213.8; pcs = ['box', 'door'] + (['guard'] if t < to else ['orderlies'])
    a = vaultv(t, M((700, 560, 1.2), (560, 600, 1.35), u), pcs, irk=0.0, light=[(300, 600, 500, 1.0), (BX[0], BX[1], 200, 0.8 if t < to else 0)], fx=[beam_fn(360, 520, BX[0], BX[1], 6, 80, k=float(t < to))], alarm=ramp(t, to - 0.3, to))
    return grade(a, t)


def E04(t, u): return grade(vaultv(t, M((960, 380, 2.2), (960, 340, 2.6), u), ['box'], sway=0.6), t)                              # sealed inside an iron-shielded box


def E05(t, u):                                                          # hangs from the ceiling, two and a half metres from the floor, every wall
    a = vaultv(t, M((960, 560, 1.0), (960, 540, 1.04), u), ['box', P('measure', alpha=ramp(t, 226.5, 227.4))]); cv = img(a).convert('RGBA')
    k = ramp(t, 227.0, 227.4); text(cv, CAM0, 1030, 680, '2.5 M', 54, (236, 230, 120), FI, alpha=k); text(cv, CAM0, 500, 300, '2.5 M', 40, (236, 230, 120), FI, alpha=ramp(t, 229.9, 230.3))
    text(cv, CAM0, 1450, 300, '2.5 M', 40, (236, 230, 120), FI, alpha=ramp(t, 230.0, 230.4)); return grade(arr(cv), t)


def E06(t, u): return grade(vaultv(t, M((960, 330, 2.0), (960, 330, 2.4), u), ['box'], sway=1.2), t)                              # too high to reach, too far to touch


def E07(t, u):                                                          # and there the file stops; no dates, no logs, no word
    return grade(filev(M((960, 540, 1.1), (960, 540, 1.2), u), [P('blank')]), t)


def E08(t, u):                                                          # no word on why it can never be finished
    a = vaultv(t, M((960, 420, 1.3), (960, 300, 1.8), u), ['box'], sway=1.0); return grade(xfade(a, BLACK, ramp(t, 253.1, 253.63)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 253.63, 257.13)


# ================================================================ CHAPTER 5
def F01(t, u):                                                          # from here on, this is not in the file
    cv = img(filev(M((960, 540, 1.0), (960, 540, 1.1), u), [P('blank')])).convert('RGBA'); t0 = 258.8; stamp_on(cv, 'st_notfile', t, t0)
    return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.2))


def F02(t, u): return grade(digv(t, M((980, 420, 2.4), (980, 440, 2.8), u), ['sandoval']), t)                                      # our story about the archaeologist who found it


def F03(t, u):                                                          # Sandoval never went mad: her lantern in the tomb
    a = tombv(t, M((700, 600, 1.3), (760, 580, 1.5), u), ['sand_lamp'], lights=[(682, 610, 260, 1.2)], amb=0.05); return grade(a, t)


def F04(t, u):                                                          # the lamp went out; she saw the page in a flash of lightning
    off = ramp(t, 276.4, 276.6); a = tombv(t, M((800, 560, 1.2), (900, 520, 1.5), u), ['page', 'sand_lamp'], lights=[(682, 610, 260, 1.2 * (1 - off))], amb=0.08, strikes=[280.1])
    return grade(a, t)


def F05(t, u):                                                          # long enough to count the parts: eleven lines
    k = lightning(t, [282.3, 285.0, 287.4], None)
    a = scorev(t, M((960, 545, 1.0), (960, 500, 1.15), u), light=[(960, 500, 900, 1.3 * k)], amb=0.12); cv = img(a).convert('RGBA')
    kk = slam(t, 283.9, 0.15); text(cv, CAM0, 1650, 540, '11', 200 * lerp(1.3, 1.0, kk), (236, 230, 216), FI, alpha=kk)
    return grade(arr(cv), t)


def F06(t, u):                                                          # and the graves around it. Eleven. Around one in the middle
    st = [289.4, 291.9, 294.5, 296.8]
    a = tombv(t, M((960, 520, 1.0), (960, 560, 1.1) if t < 294.5 else (960, 620, 1.6), u), ['graves', 'page'], amb=0.15, strikes=st); return grade(a, t)


def F07(t, u): return grade(tombv(t, M((MAE[0], MAE[1], 2.6), (MAE[0], MAE[1], 3.0), u), ['graves', 'page'], amb=0.18, strikes=[299.0, 300.0]), t)   # Maestro.


def F08(t, u):                                                          # she climbed out without looking back; told herself she had miscounted
    dx = lerp(0, -260, ease(u / CUR_D)); a = tombv(t, M((520, 600, 1.3), (420, 600, 1.4), u), [P('sand_back', dx=dx)], amb=0.1, strikes=[303.0, 307.4])
    return grade(xfade(a, BLACK, ramp(t, 311.4, 311.96)), t)


def CH6(t, u): return card(t, 6, 'THIRTEEN', 311.96, 315.46)


# ================================================================ CHAPTER 6
def ScoreScr(t, n=11, empty=None, fill=None, cam=(960, 545, 1.0), light=None):
    return scorev(t, cam, n=n, empty=empty, fill=fill, light=light, amb=0.8)


def SIR(t, *a, **k): return ir(ScoreScr(t, *a, **k)) * 1.05


def G01(t, u):                                                          # years later, she watched the page on the infrared feed
    a = monitorv(t, M((960, 540, 1.0), (960, 480, 1.15), u), ['sand'], screen=vaultv(t, (960, 300, 2.4), ['box_open'], irk=0.0))
    return grade(capped(a, 'YEARS LATER', t, 315.6), t)


def G02(t, u):                                                          # she counted the lines of music; then again
    y = lerp(S_(0), S_(12), (u * 0.45) % 1.0)
    a = monitorv(t, M((960, 380, 1.9), (960, 380, 2.1), u), [], screen=ScoreScr(t, 13, cam=(960, 545, 1.0), light=[(960, y, 160, 0.6)])); return grade(a, t)


def G03(t, u):                                                          # there were eleven. Now there were thirteen.
    n = 11 if t < 331.3 else (12 if t < 331.6 else 13)
    return grade(SIR(t, n, cam=M((960, 520, 1.25), (960, 640, 1.6), u)), t, shake=4 * pulse(t, 331.3, 331.5))


def G04(t, u):                                                          # two more hands: the two men from the salvage team
    pcs = [P('blank'), P('ph_a', dx=lerp(-900, 0, ease(ramp(t, 334.0, 334.6)))), P('ph_b', dx=lerp(900, 0, ease(ramp(t, 335.4, 336.0))))]
    return grade(filev(M((960, 540, 1.0), (960, 540, 1.08), u), pcs), t)


def G05(t, u):                                                          # one new line for every test subject who ever finished a section
    pcs = [P('blank')] + [P('bl%d' % i, dy=lerp(700, 0, ease(ramp(t, 341.2 + i * 0.5, 341.7 + i * 0.5)))) for i in range(4)]
    return grade(filev(M((960, 560, 1.0), (960, 600, 1.1), u), pcs), t)


def G05b(t, u):
    n = 13 + int(min(4, max(0, (t - 343.3) / 0.6 + 1)))
    return grade(SIR(t, n, cam=M((960, 720, 1.4), (960, 800, 1.6), u)), t)


def G06(t, u):                                                          # every part written alone, in the dark, by someone who never heard the others
    i = int((t - 347.7) / 1.8) % 4; sp = [(CHX_[j], 640, 200, 1.1 if j == i else 0.12) for j in range(4)]
    a = hallv(t, M((900, 600, 1.05), (900, 620, 1.15), u), ['chairs', 'musicians'] + ['stand%d' % k for k in range(5)], spots=sp, amb=0.04, wob=2.0)
    return grade(a, t)


def G07(t, u):                                                          # it isn't unfinished. It's growing.
    a = monitorv(t, M((900, 500, 1.6), (900, 470, 1.85), u), ['sand_point'], screen=ScoreScr(t, 17)); return grade(xfade(a, BLACK, ramp(t, 361.3, 361.72)), t)


def CH7(t, u): return card(t, 7, 'THE EMPTY LINE', 361.72, 365.22)


# ================================================================ CHAPTER 7
def H01(t, u):                                                          # at the very bottom of the page, one more line. Empty.
    return grade(SIR(t, 17, empty=17, cam=M((960, 820, 1.4), (960, S_(17), 2.4), u)), t)


def H02(t, u):                                                          # a subject filled it in; a new empty line the next morning
    k = ramp(t, 372.4, 373.6); nx = t >= 374.0
    a = SIR(t, 17, empty=18 if nx else 17, fill=(17, k), cam=M((960, S_(17), 2.4), (960, S_(18) - 10, 2.4), u))
    if 373.6 <= t < 374.0: a = a * 0.15
    return grade(capped(a, 'NEXT MORNING', t, 374.0) if nx and t < 377 else a, t)


def H03(t, u):                                                          # the last part always belongs to whoever is looking at it
    return grade(SIR(t, 18, empty=18, cam=M((960, S_(18), 3.0), (960, S_(18), 4.2), u)), t)


def H04(t, u):                                                          # the Maestro did not write a piece of music: the graves
    return grade(tombv(t, M((960, 520, 1.0), (960, 480, 1.1), u), ['graves', 'page'], amb=0.16, strikes=[388.8, 390.4]), t)


def H05(t, u):                                                          # he started a choir; it is still taking members
    return grade(SIR(t, 18, empty=18, cam=M((960, 545, 1.0), (960, 545, 1.06), u)), t)


def H06(t, u):                                                          # why the box hangs so high: to keep us from getting to it
    return grade(vaultv(t, M((960, 560, 1.0), (960, 480, 1.25), u), ['box', P('measure', alpha=0.6)], sway=0.6), t)


def H07(t, u):                                                          # on her last night, the guard saw her on the camera
    dx = lerp(-600, 0, ease(ramp(t, 406.5, 409.5)))
    return grade(vaultv(t, M((960, 600, 1.0), (960, 560, 1.15), u), ['box', P('sand_up', dx=dx)]), t)


def H08(t, u):                                                          # the guard room: on the monitor, her, under the box, looking up
    return grade(monitorv(t, M((960, 540, 1.0), (960, 420, 1.6), u), ['guard'], screen=vaultv(t, (960, 560, 1.0), ['box', 'sand_up'], irk=0.0)), t)


def H09(t, u):                                                          # the hum; she was humming, quietly
    pc = held(t, [(0, 'sand_up'), (421.5, 'sand_reach')], fps=4)
    return grade(monitorv(t, M((960, 380, 1.9), (960, 380, 2.3), u), [], screen=vaultv(t, (960, 500, 1.3), ['box', pc], irk=0.0)), t)


def H10(t, u):                                                          # it did not match the other thirteen parts; it was not supposed to
    a = vaultv(t, M((1000, 420, 2.4), (980, 380, 3.0), u), ['box', 'sand_reach']); return grade(xfade(a, BLACK, ramp(t, 432.5, 433.2)), t)


# ================================================================ END
def I01(t, u): return grade(xfade(BLACK, stormv(t, M((1250, 600, 1.5), (1250, 620, 1.7), u), ['chapel', 'cave'], rain=0.0, day=0.5), ramp(t, 433.2, 435.5)), t)   # the file never says what happened to her
def I02(t, u): return grade(scorev(t, M((960, 545, 1.0), (960, 400, 1.4), u), n=18, empty=18, light=[(960, 500, 700, 1.1)], amb=0.15), t)          # the blood of many people
def I03(t, u): return grade(hallv(t, M((960, 600, 1.0), (960, 600, 1.1), u), ['chairs', 'musicians'] + ['stand%d' % k for k in range(5)], spots=[(CHX_[j], 640, 200, 0.8) for j in range(4)], amb=0.06, wob=3.0), t)   # each part ignores the others


def I04(t, u):                                                          # the box must hang where no one can reach it
    a = vaultv(t, M((960, 560, 1.0), (960, 330, 1.8), u), ['box'], sway=1.0); return grade(xfade(a, BLACK, ramp(t, 457.4, 457.9)), t)


RULE_T = 458.5


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 012', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'KEEP IT IN THE DARK.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, 462.6, 463.6))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 012', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'KEEP IT IN THE DARK.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


CHX_ = load('hall')[4]['chx']

# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (6.9, 'A02'), (10.4, 'A03'), (13.7, 'A04'), (19.0, 'A05'), (22.3, 'A06'), (28.3, 'CH1'),
         (30.76, 'B01'), (37.2, 'B02'), (40.5, 'B03'), (45.1, 'B04'), (50.2, 'B05'), (54.5, 'B06'), (62.8, 'B07'), (68.0, 'B08'), (72.1, 'B09'),
         (79.4, 'B10'), (82.3, 'B11'), (88.81, 'CH2'),
         (92.31, 'C01'), (98.7, 'C02'), (108.4, 'C03'), (119.5, 'C04'), (125.7, 'C05'), (130.8, 'C06'), (136.63, 'CH3'),
         (140.13, 'D01'), (147.2, 'D02'), (150.5, 'D03'), (156.6, 'D04'), (161.5, 'D05'), (165.3, 'D06'), (171.5, 'D07'), (179.5, 'D08'), (182.0, 'D09'),
         (195.83, 'CH4'),
         (199.33, 'E01'), (202.7, 'E02'), (210.9, 'E03'), (219.5, 'E04'), (224.0, 'E05'), (233.6, 'E06'), (238.2, 'E07'), (250.7, 'E08'), (253.63, 'CH5'),
         (257.13, 'F01'), (261.0, 'F02'), (265.6, 'F03'), (274.5, 'F04'), (282.2, 'F05'), (289.2, 'F06'), (299.0, 'F07'), (301.2, 'F08'), (311.96, 'CH6'),
         (315.46, 'G01'), (323.8, 'G02'), (328.4, 'G03'), (333.2, 'G04'), (340.8, 'G05'), (343.2, 'G05b'), (347.6, 'G06'), (359.2, 'G07'), (361.72, 'CH7'),
         (365.22, 'H01'), (371.8, 'H02'), (381.5, 'H03'), (388.6, 'H04'), (391.7, 'H05'), (397.7, 'H06'), (406.4, 'H07'), (408.5, 'H08'), (415.3, 'H09'),
         (427.5, 'H10'),
         (433.2, 'I01'), (441.1, 'I02'), (446.0, 'I03'), (453.8, 'I04'), (457.9, 'BLK'), (458.4, 'RULE'), (462.4, 'TAIL')]
TEST_END = END + 1.0
DUR = {n: (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END) - a for i, (a, n) in enumerate(SHOTS)}


def frame(t):
    global CUR_D
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn_ = SHOTS[k]; CUR_D = DUR[fn_]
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
