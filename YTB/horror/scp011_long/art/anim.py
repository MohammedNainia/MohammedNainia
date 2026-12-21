"""The paper animator for SCP-011 THE STONE SOLDIER (long-form, 16:9, 1920x1080). Pieces from sets.py; muzzle flashes, granite dust,
feathers, falling birds, snow, the fire, window light and the phone's ring are drawn live. Engine from episodes 2 to 10.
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



# ================================================================ SCP-011: the views
GRN = load('green')[4]; FACEM = load('face')[4]; HOUSEM = load('house')[4]; ROOMM = load('room')[4]; KITM = load('kitchen')[4]
DUSK = np.array([1.04, 0.95, 0.9], np.float32); DAY = np.array([1.1, 1.08, 1.04], np.float32); MORN = np.array([1.06, 1.04, 1.08], np.float32)
FIREC = (255, 170, 90); WINC = (255, 200, 120)
CUR_D = 4.0


def M(c0, c1, u): return lerp3(c0, c1, ease(u / max(CUR_D, 0.1)))


def flash(a, x, y, t, t0, cam, big=1.0):
    """a muzzle flash at (x, y) fired at t0"""
    if t < t0: return a
    k = math.exp(-(t - t0) * 9); c = clamp(cam)
    glow(a, x, y, 30 * big, WHITE_HOT, 1.0 * k, c); glow(a, x, y, 260 * big, (255, 220, 160), 0.45 * k, c)
    return a


def puff_fn(x, y, t, t0, s=1.0, col=(200, 196, 188)):
    """grey granite dust puffing out from (x, y) after t0"""
    def f(cv, cam):
        if t < t0: return
        u = t - t0; c = clamp(cam); d = ImageDraw.Draw(cv); g = np.random.default_rng(int(t0 * 100))
        for q in range(14):
            a = g.uniform(0, 2 * math.pi); r = (20 + g.uniform(20, 70) * min(1, u * 2.5)) * s; px, py = x + math.cos(a) * r, y + math.sin(a) * r * 0.7 - u * 20 * s
            rr = (10 + 26 * min(1, u * 1.5)) * s * c[2]; al = int(150 * max(0, 1 - u / 1.6))
            if al <= 0: continue
            sx, sy = to_screen(px, py, c); d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=col + (al,))
    return fn(f)


def dust_fn(x, y, t, k=1.0, w=30):
    """fine dust trickling down from (x, y)"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); d = ImageDraw.Draw(cv)
        for q in range(24):
            ph = (t * 0.8 + q * 0.137) % 1.0; px = x + ((q * 37) % w) - w / 2; py = y + ph * 220
            sx, sy = to_screen(px, py, c); r = max(1, 2.2 * c[2]); d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(200, 196, 186, int(200 * k * (1 - ph))))
    return fn(f)


def feathers_fn(x, y, t, t0):
    def f(cv, cam):
        if t < t0: return
        u = t - t0; c = clamp(cam); d = ImageDraw.Draw(cv); g = np.random.default_rng(int(t0 * 10))
        for q in range(9):
            px = x + g.uniform(-60, 60) + 30 * math.sin(u * 2 + q); py = y + g.uniform(-20, 20) + u * g.uniform(60, 110)
            sx, sy = to_screen(px, py, c); r = 7 * c[2]; d.ellipse((sx - r * 1.6, sy - r * 0.6, sx + r * 1.6, sy + r * 0.6), fill=(230, 230, 236, int(230 * max(0, 1 - u / 4))))
    return fn(f)


def snow_fn(t, n=90, k=1.0):
    def f(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv)
        for q in range(n):
            ph = (t * (0.05 + (q % 7) * 0.01) + q * 0.0731) % 1.0; px = (q * 211) % 1920 + 30 * math.sin(t * 0.8 + q); py = ph * 1180 - 50
            sx, sy = to_screen(px, py, c); r = (2 + q % 3) * c[2] * 0.8; d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(240, 244, 255, int(200 * k)))
    return fn(f)


def fall(t, t0, x0, y0, y1, dur=0.9):
    """a shot bird: held until t0, then drops in an arc"""
    if t < t0: return dict(dx=0, dy=0, rot=0)
    u = min(1, (t - t0) / dur); return dict(dx=40 * u, dy=(y1 - y0) * u * u, rot=160 * u)


def layer_of(setname, cam, pieces):
    """pieces of a set on a transparent sheet: (rgb array, alpha array)"""
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pl, pcs, piv, dep, _ = load(setname); cam = clamp(cam)
    for p in pieces:
        if p is None or p.get('alpha', 1) <= 0: continue
        if callable(p.get('fn')): p['fn'](cv, cam); continue
        src = load(p['set']) if p['set'] else (pl, pcs, piv, dep)
        im, off = src[1][p['name']]
        if p['pivot'] is None: p['pivot'] = src[2].get(p['name'], (960, 540))
        draw(cv, im, off, p, cam)
    a = np.asarray(cv, np.float32); return a[..., :3], a[..., 3:] / 255


def greenv(t, cam, pcs=('stand',), night=0.0, day=0.0, wins=0.0, ped=True, fx=(), flashes=()):
    pp = ([P('ped')] if ped else []) + [P(n) if isinstance(n, str) else n for n in pcs] + list(fx)
    base = arr(compose('green', cam, [])); c = clamp(cam)
    tint = lerp3(lerp3(DUSK, DAY, day), NIGHT * 0.8, night); L = [(960, 300, 700, 0.5 * night), (960, 900, 900, 0.3)]
    def lit(a):
        a = a * tint
        return lightmul(a, L, cam, amb=lerp(1.0, 0.45, night)) if night else a
    base = lit(base); n = len(GRN['windows'])
    for i, (x, y) in enumerate(GRN['windows']):
        k = wins[i] if isinstance(wins, (list, tuple)) else min(1, max(0, wins * n - i))
        if k: glow(base, x, y, 22, WINC, 0.9 * k, c); glow(base, x, y, 90, WINC, 0.25 * k, c)
    rgb, al = layer_of('green', cam, pp)
    a = base * (1 - al) + lit(rgb) * al
    for x, y, t0 in flashes: flash(a, x, y, t, t0, cam)
    return np.clip(a, 0, 255)


def facev(t, cam, mood='still', look=(0.0, 0.0), blink=(), mouth=0.0, splat=0.0, night=0.0, fx=()):
    lids = max([pulse(t, b, b + 0.12) for b in blink] or [0.0])
    pcs = [P(mood), P('irises', dx=22 * look[0], dy=8 * look[1]), P('lids', alpha=lids), P('mouth', alpha=mouth), P('splat', alpha=splat)] + list(fx)
    a = arr(compose('face', cam, pcs)); a = lightmul(a, [(760, 300, 800, 1.0)], cam, amb=0.45)
    return np.clip(a * lerp3(DUSK, NIGHT, night), 0, 255)


def townv(t, cam):
    a = arr(compose('town', cam, [P('leaves', dx=20 * math.sin(t * 0.4), dy=(t * 25) % 60 - 30)])); return a * np.array([1.04, 1.0, 0.96], np.float32)


def museumv(t, cam, pcs=('soldier',), fx=(), flashes=()):
    a = arr(compose('museum', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx)))
    a = lightmul(a, [(960, 300, 600, 1.2)], cam, amb=0.25)
    for x, y, t0 in flashes: flash(a, x, y, t, t0, cam, 1.4)
    return np.clip(a, 0, 255)


def housev(t, cam, pcs=('house', 'curtains'), win=1.0, morning=0.0, lamp=1.0, snow=1.0, fx=(), flashes=()):
    pp = [P(n) if isinstance(n, str) else n for n in pcs] + list(fx) + ([snow_fn(t, k=snow)] if snow else [])
    a = arr(compose('house', cam, pp)); c = clamp(cam); wx0, wy0, wx1, wy1 = HOUSEM['win']
    an = lightmul(a, [((wx0 + wx1) / 2, wy1 + 100, 420, 0.5 * win), (HOUSEM['lamp'][0], HOUSEM['lamp'][1] + 150, 380, 0.6 * lamp), (960, 300, 1400, 0.25)], cam, amb=0.5)
    an = an * np.array([0.8, 0.86, 1.04], np.float32)
    a = xfade(an, a * MORN, morning)
    if win: glow(a, (wx0 + wx1) / 2, (wy0 + wy1) / 2, 160, WINC, 0.35 * win, c)
    if lamp: glow(a, *HOUSEM['lamp'], 20, (255, 230, 170), 0.8 * lamp, c); glow(a, HOUSEM['lamp'][0], HOUSEM['lamp'][1] + 120, 220, (255, 220, 150), 0.18 * lamp, c)
    for x, y, t0 in flashes: flash(a, x, y, t, t0, cam, 1.6)
    return np.clip(a, 0, 255)


def roomv(t, cam, pcs=('chair', 'read'), fire=1.0, morning=0.0, fx=()):
    a = arr(compose('room', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx))); c = clamp(cam)
    fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 5.1 + 1)
    a = lightmul(a, [(1500, 700, 700, 1.0 * fire * fl), (900, 500, 1200, 0.5 + 0.4 * morning)], cam, amb=0.35)
    a = a * lerp3(np.array([1.08, 0.96, 0.82], np.float32), MORN, morning)
    glow(a, *ROOMM['fire'], 90, FIREC, 0.7 * fire * fl, c)
    return np.clip(a, 0, 255)


def kitchenv(t, cam, pcs=(), ring=0.0, fx=()):
    a = arr(compose('kitchen', cam, [P(n) if isinstance(n, str) else n for n in pcs] + list(fx))); c = clamp(cam)
    a = lightmul(a, [(700, 300, 900, 0.9), (1500, 600, 500, 0.2)], cam, amb=0.5) * np.array([1.06, 1.0, 0.92], np.float32)
    if ring: glow(a, *KITM['phone'], 70, (255, 240, 200), 0.6 * ring * (0.5 + 0.5 * (math.sin(t * 40) > 0)), c)
    return np.clip(a, 0, 255)


def ellenv(t, cam, mood='smile', look=(0.0, 0.0), blink=(), night=0.0, warm=1.0):
    lids = max([pulse(t, b, b + 0.12) for b in blink] or [0.0]); by = 1.5 * math.sin(t * 0.7)
    pcs = [P(mood, dy=by), P('irises', dx=14 * look[0], dy=by + 6 * look[1]), P('lids', alpha=lids, dy=by)]
    a = arr(compose('ellen', cam, pcs)); a = lightmul(a, [(1100, 300, 800, 1.0)], cam, amb=0.35)
    return np.clip(a * lerp3(lerp3((1, 1, 1), np.array([1.08, 0.96, 0.82], np.float32), warm), NIGHT, night), 0, 255)


def calv(t, cam, name, tear=None):
    """a calendar page; tear=t0 rips the page before it away"""
    pcs = [P(name)]; cv = compose('file', cam, pcs)
    if tear is not None and t < tear + 0.6:
        im, off = load('file')[1]['cal_mar' if name != 'cal_mar' else 'cal_sep']; u = ease(ramp(t, tear, tear + 0.6))
        draw(cv, im, off, P('x', dx=-200 * u, dy=-700 * u, rot=-25 * u, pivot=(960, 200)), clamp(cam))
    return arr(cv)


def bigcap(cv, s, t, t0, x=120, y=120, size=44):
    text(cv, CAM0, x, y, s, size, (236, 230, 216), FCB, anchor='lm', alpha=ramp(t, t0, t0 + 0.6))


# ---------------------------------------------------------------- handy positions
HX, HY = GRN['head']; MUP = GRN['muzzle_up']; MST = GRN['muzzle_st']
PGX, PGY = 960, 300                                                     # where the flying pigeon piece sits
WIDE = (960, 540, 1.0); MED = (960, 400, 1.7); UPPER = (960, 280, 2.6)


# ================================================================ COLD OPEN
T_SHOT0 = 2.4


def A01(t, u):                                                          # first frame: eyes slide, the musket snaps up, a bird drops
    pose = held(t, [(0, 'stand'), (1.0, 'stand_r'), (T_SHOT0 - 0.25, 'up')])
    b = fall(t, T_SHOT0, PGX, PGY, 1000)
    fx = [P('pg_fly', dx=-260 + b['dx'], dy=-120 + b['dy'], rot=b['rot']), puff_fn(*MUP, t, T_SHOT0, 0.8), feathers_fn(700, 180, t, T_SHOT0 + 0.05)]
    return grade(greenv(t, M((960, 330, 2.2), (960, 380, 1.8), u), [pose] + fx[:1], fx=fx[1:], flashes=[(MUP[0], MUP[1], T_SHOT0)]), t, shake=7 * pulse(t, T_SHOT0, T_SHOT0 + 0.2))


def A02(t, u): return grade(facev(t, M((960, 520, 1.15), (960, 500, 1.45), u), 'narrow', look=(0.9, 0.1)), t)                  # and it has fired on people


def A03(t, u):                                                          # every night, after sundown, two people climb up and scrub it clean
    return grade(greenv(t, M((960, 600, 1.0), (960, 620, 1.12), u), ['stand', 'cleaners'], night=1.0, wins=0.6), t)


def A04(t, u): return grade(greenv(t, M((1000, 520, 1.5), (1060, 500, 1.7), u), ['stand_l', 'ladder'], night=1.0, wins=0.6), t)   # never one. Always two.


def A05(t, u):                                                          # for years, it shot every bird that landed on it
    return grade(facev(t, M((960, 500, 1.1), (960, 560, 1.35), u), 'still', look=(-0.4, 0), splat=1.0), t)


def A06(t, u):                                                          # then, in 2001, it stopped: the dead birds fade one by one
    t0 = T('stopped', 19); fx = [P('dead%d' % i, alpha=1 - ramp(t, t0 + i * 0.35, t0 + i * 0.35 + 0.5)) for i in range(6)]
    return grade(greenv(t, M((960, 700, 1.25), (960, 680, 1.35), u), ['stand'] + fx), t)


def A07(t, u):                                                          # by the end of this file, you will know what it aims at now
    return grade(greenv(t, M((1100, 330, 2.0), (1180, 330, 2.8), u), ['street'], night=0.4), t)


def A08(t, u):                                                          # this is SCP-011. The Stone Soldier.
    bg = greenv(t, (960, 400, 1.6), ['stand_n'], night=0.6) * 0.25; cv = img(bg).convert('RGBA'); t0 = T('Stone', 30); stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 32.9, 33.24)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


def CH1(t, u): return card(t, 1, 'THE FIRST SHOT', 33.24, 36.24)


# ================================================================ CHAPTER 1
def B01(t, u): return grade(calv(t, M((960, 480, 1.3), (960, 480, 1.45), u), 'cal_mar'), t)                                    # on the twelfth of March, 1995


def B02(t, u):                                                          # a resident of Woodstock, Vermont
    cv = img(townv(t, M((960, 560, 1.05), (900, 540, 1.2), u))).convert('RGBA'); bigcap(cv, 'WOODSTOCK, VERMONT', t, T('Woodstock', 38)); return grade(arr(cv), t)


def B03(t, u):                                                          # walked past the war memorial on the town green
    return grade(greenv(t, M((960, 560, 1.0), (960, 520, 1.15), u), ['stand', P('care_lo', dx=lerp(-500, 600, u / CUR_D))], day=1.0), t)


def B04(t, u): return grade(greenv(t, M((960, 700, 1.5), (960, 300, 2.2), u), ['stand'], day=1.0), t)                          # a young soldier, carved in granite
def B05(t, u): return grade(greenv(t, M((960, 520, 1.25), (960, 560, 1.05), u), ['stand'], day=1.0), t)                         # standing on his pedestal, a hundred years


def B06(t, u):                                                          # the resident reported that his eyes had moved
    lk = path(t, [(54.0, (0.0, 0.0)), (55.2, (0.0, 0.0)), (56.2, (1.0, 0.1))])
    return grade(facev(t, M((960, 560, 1.6), (960, 560, 2.0), u), 'still', look=lk[:2]), t)


def B07(t, u): return grade(calv(t, M((960, 480, 1.3), (960, 480, 1.45), u), 'cal_sep', tear=57.95), t)                         # six months later
def B08(t, u):                                                          # the statue fired its musket for the first time
    t0 = T('first', 60) - 0.3; pose = held(t, [(0, 'stand'), (t0 - 0.2, 'up')])
    return grade(greenv(t, M((960, 420, 1.4), (900, 380, 1.6), u), [pose], fx=[puff_fn(*MUP, t, t0, 0.8)], flashes=[(MUP[0], MUP[1], t0)]), t, shake=7 * pulse(t, t0, t0 + 0.2))


def B09(t, u): return grade(greenv(t, M((960, 600, 1.15), (960, 600, 1.0), u), ['up'], night=0.5, wins=ramp(t, 63.6, 66.0)), t)    # the whole street heard it


def B10(t, u):                                                          # it sounded like a real gun
    t0 = T('real', 65) - 0.1; return grade(museumv(t, M((700, 300, 1.6), (720, 300, 1.8), u), ['arm_up'], flashes=[(960 - 0.72 * 1250 * 0.52 + 20, 1010 - 1310 * 0.52 + 70 * 0.52 - 0.69 * 1250 * 0.52, t0)]), t, shake=6 * pulse(t, t0, t0 + 0.2))


def B11(t, u): return grade(greenv(t, M((700, 640, 1.5), (600, 640, 1.6), u), ['up', 'care_lo', P('carew', dx=-700)], night=0.5, wins=1.0), t)   # people came out onto their porches
def B12(t, u): return grade(greenv(t, M((960, 560, 1.0), (960, 560, 1.06), u), ['stand'], night=0.5, wins=1.0), t)               # nobody was holding a gun
def B13(t, u): return grade(facev(t, M((960, 560, 1.0), (960, 540, 1.25), u), 'still', night=0.4), t)                          # the soldier stood exactly as he always had
def B14(t, u): return grade(calv(t, M((960, 480, 1.3), (960, 480, 1.45), u), 'cal_oct', tear=76.09), t)                        # a few days after that


def B15(t, u):                                                          # it found something to aim at: a pigeon lands on the cap
    land = T('found', 77) - 0.6; pose = held(t, [(0, 'stand'), (land + 0.8, 'look_r')])
    pg = P('pg_cap', dy=-300 * (1 - ease(ramp(t, land - 0.8, land))), alpha=ramp(t, land - 0.8, land - 0.7))
    return grade(greenv(t, M((960, 300, 2.4), (980, 260, 2.8), u), [pose, pg]), t)


def B16(t, u):                                                          # it began shooting birds out of the sky
    t1, t2 = 81.9, 83.0
    pose = held(t, [(0, 'stand'), (t1 - 0.2, 'up')]); b1 = fall(t, t1, PGX, PGY, 1000); b2 = fall(t, t2, PGX, PGY, 1000)
    fx = [P('pg_fly', dx=-300 + b1['dx'], dy=-160 + b1['dy'], rot=b1['rot']), P('pg_fly', dx=-120 + b2['dx'], dy=-200 + b2['dy'], rot=b2['rot']),
          feathers_fn(660, 140, t, t1), feathers_fn(840, 100, t, t2)]
    a = greenv(t, M((960, 400, 1.3), (960, 420, 1.2), u), [pose] + fx[:2], fx=fx[2:] + [puff_fn(*MUP, t, t1, 0.7), puff_fn(*MUP, t, t2, 0.7)], flashes=[(MUP[0], MUP[1], t1), (MUP[0], MUP[1], t2)])
    return grade(xfade(a, BLACK, ramp(t, 83.6, 83.97)), t, shake=7 * max(pulse(t, t1, t1 + 0.2), pulse(t, t2, t2 + 0.2)))


def CH2(t, u): return card(t, 2, 'STONE GUN', 83.97, 87.47)


# ================================================================ CHAPTER 2
def C01(t, u):                                                          # a Civil War memorial, carved from granite quarried near the town
    cv = img(museumv(t, M((960, 560, 1.0), (960, 540, 1.12), u))).convert('RGBA')
    text(cv, CAM0, 1500, 420, 'GRANITE', 64, (236, 230, 216), FI, alpha=ramp(t, T('granite', 89), T('granite', 89) + 0.4))
    text(cv, CAM0, 1500, 500, 'LOCAL QUARRY', 40, (200, 40, 36), FCB, alpha=ramp(t, T('quarried', 90), T('quarried', 90) + 0.4))
    return grade(arr(cv), t)


def C02(t, u): return grade(museumv(t, M((800, 420, 1.8), (820, 640, 2.0), u)), t)                                             # a young man in uniform, a musket at his side


def C03(t, u):                                                          # when it moves: a soft grinding, like stone on stone
    pose = held(t, [(0, 'soldier'), (101.4, 'arm_up')], fps=4)
    return grade(museumv(t, M((960, 520, 1.15), (900, 440, 1.35), u), [pose], fx=[dust_fn(820, 380, t, ramp(t, 101.4, 102.0))]), t, shake=2 * pulse(t, 101.4, 101.6))


def C04(t, u): return grade(museumv(t, M((800, 330, 2.6), (780, 320, 3.0), u), ['arm_up'], fx=[dust_fn(830, 360, t, 1.0)]), t)    # nothing cracks, nothing breaks


def C05(t, u):                                                          # the musket is stone; granite bullets, granite powder
    tb, tp = T('Granite', 118), T('powder', 120)
    pcs = ['cut', P('ball', alpha=ramp(t, tb, tb + 0.3)), P('powder', alpha=ramp(t, tp - 0.4, tp))]
    cv = img(museumv(t, M((960, 520, 1.0), (520, 520, 1.6), u), pcs)).convert('RGBA')
    text(cv, CAM0, 960, 860, 'STONE', 70, (236, 230, 216), FI, alpha=ramp(t, T('stone', 112), T('stone', 112) + 0.3) * (1 - ramp(t, tb - 0.4, tb)))
    return grade(arr(cv), t)


def C06(t, u):                                                          # and yet, when it fires, it sounds exactly like a real gun
    t0 = T('real', 124) - 0.1; return grade(museumv(t, M((960, 540, 1.0), (840, 420, 1.4), u), ['arm_up'], flashes=[(960 - 0.72 * 1250 * 0.52 + 20, 1010 - 1310 * 0.52 + 70 * 0.52 - 0.69 * 1250 * 0.52, t0)]), t, shake=8 * pulse(t, t0, t0 + 0.25))


def C07(t, u):                                                          # the musket is never damaged; the bullets are real enough to kill
    t0 = T('kill', 132) - 0.15; u2 = ramp(t, t0 - 0.25, t0)
    fx = [P('hole', alpha=float(t >= t0)), P('ball', dx=lerp(-600, 560, u2), dy=lerp(300, -245, u2), alpha=float(t0 - 0.25 <= t < t0))]
    return grade(museumv(t, M((960, 400, 1.3), (990, 300, 1.8), u), ['vane'] + fx), t, shake=6 * pulse(t, t0, t0 + 0.2))


def C08(t, u):                                                          # it shoots at birds that land on it, and at birds that leave a mess
    l1, l2 = 135.0, T('mess', 137) - 0.4
    p1 = P('pg_cap', dy=-300 * (1 - ease(ramp(t, l1 - 0.7, l1))), alpha=ramp(t, l1 - 0.7, l1 - 0.6)); p2 = P('pg_sh', dx=200 * (1 - ease(ramp(t, l2 - 0.7, l2))), dy=-200 * (1 - ease(ramp(t, l2 - 0.7, l2))), alpha=ramp(t, l2 - 0.7, l2 - 0.6))
    return grade(greenv(t, M((960, 260, 2.6), (960, 300, 2.3), u), ['stand', p1, p2, P('splat', alpha=ramp(t, l2 + 0.6, l2 + 1.0))], day=0.6), t)


def C09(t, u): return grade(greenv(t, M((960, 320, 2.2), (960, 280, 2.8), u), ['stand', P('splat')], day=0.6), t)               # some of the mess gets through anyway


def C10(t, u):                                                          # the statue becomes distressed
    mood = held(t, [(0, 'still'), (T('distressed', 145) - 0.2, 'narrow')]); return grade(facev(t, M((960, 540, 1.1), (960, 520, 1.5), u), mood, look=(0.2, 0), splat=1.0), t)


def C11(t, u):                                                          # and on some rare occasions, it has fired at people
    pose = held(t, [(0, 'stand_n'), (150.6, 'street')], fps=4)
    a = greenv(t, M((960, 340, 2.0), (1080, 340, 2.6), u), [pose, P('splat')], night=0.3); return grade(xfade(a, BLACK, ramp(t, 153.1, 153.5)), t)


def CH3(t, u): return card(t, 3, 'CLEAN IT AT NIGHT', 153.5, 157.0)


# ================================================================ CHAPTER 3
def D01(t, u):                                                          # registered January 1996; object class Safe
    ts = T('Safe', 162) - 0.1; cv = img(pagev(t, M((960, 420, 1.15), (900, 470, 1.4), u), lit=(ramp(t, ts, ts + 0.3), 0, 0), ring_k=ramp(t, ts, ts + 0.6))).convert('RGBA')
    t0 = T('January', 157) - 0.1; stamp_on(cv, 'st_date', t, t0, pivot=(1000, 800), cam=clamp(M((960, 420, 1.15), (900, 470, 1.4), u)))
    return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.2))


def D02(t, u): return grade(greenv(t, M((960, 560, 1.0), (960, 500, 1.2), u), ['stand_n'], night=0.6, wins=0.4), t)             # how do you contain a statue that shoots anything that dirties it?


def D03(t, u):                                                          # you keep it clean: the mess fades
    return grade(greenv(t, M((960, 300, 2.4), (960, 300, 2.6), u), ['stand', P('splat', alpha=1 - ramp(t, 171.0, 173.5))], night=0.7), t)


def D04(t, u): return grade(greenv(t, M((1000, 480, 1.4), (1060, 460, 1.6), u), ['stand', 'ladder'], night=1.0, wins=0.5), t)   # every single day, the statue and the ground


def D05(t, u):                                                          # thirty minutes after sundown: the dusk drains away
    return grade(greenv(t, M((1300, 560, 1.4), (1400, 560, 1.6), u), ['stand'], night=ramp(t, 180.3, 183.6), wins=ramp(t, 181, 183.6)), t)


def D06(t, u): return grade(greenv(t, M((960, 640, 1.2), (960, 620, 1.05), u), ['stand', 'cleaners'], night=1.0, wins=0.5), t)   # always two people; never alone


def D07(t, u):                                                          # they write down anything unusual
    a, _ = sheetv(t, M((960, 500, 1.2), (900, 620, 1.5), u), 'clip', extra=[write_fn(706, 730, 'head turned. 9:42pm', ramp(t, 191.5, 194.0), 40)]); return grade(a, t)


def D08(t, u):                                                          # if it cannot be cleaned for more than two days
    def x_(cv, cam):
        for i, t0 in enumerate((197.4, 198.4)):
            k = ease(ramp(t, t0, t0 + 0.35)); x = 540 + (i + 2) * 140
            if k: dline(cv, cam, [(x - 50, 420), (x - 50 + 100 * k, 420 + 120 * k)], (200, 20, 24), 9); dline(cv, cam, [(x + 50, 420), (x + 50 - 100 * k, 420 + 120 * k)], (200, 20, 24), 9)
    a, _ = sheetv(t, M((960, 520, 1.3), (960, 500, 1.45), u), 'week', extra=[fn(x_)]); return grade(a, t)


def D09(t, u): return grade(greenv(t, M((960, 560, 1.15), (960, 560, 1.0), u), ['stand', 'splat'], night=0.9, wins=[0.0] * 10), t)   # the people of Woodstock are told to stay away
def D10(t, u): return grade(greenv(t, M((960, 600, 1.0), (960, 640, 1.0), u), ['stand'], night=1.0, wins=0.3), t)              # keep it clean, and keep your distance


def D11(t, u):                                                          # but the soldier was not done changing
    lk = path(t, [(209.2, (0.0, 0.0)), (210.2, (0.0, 0.0)), (210.8, (1.0, 0.0))])
    a = facev(t, M((960, 560, 1.4), (960, 560, 1.8), u), 'still', look=lk[:2], night=0.6); return grade(xfade(a, BLACK, ramp(t, 211.1, 211.45)), t)


def CH4(t, u): return card(t, 4, 'GOOD SHOT', 211.45, 214.95)


# ================================================================ CHAPTER 4
def E01(t, u):                                                          # a second document; a timeline; like something waking up
    a, _ = sheetv(t, M((960, 400, 1.2), (960, 560, 1.35), u), 'doc', hl=('hl_doc', ramp(t, T('waking', 220) - 0.3, T('waking', 220) + 0.3))); return grade(a, t)


def E02(t, u):                                                          # in 1997, moving casually, looking around
    pose = held(t, [(0, 'stand'), (224.6, 'stand_l'), (225.8, 'look_r'), (227.2, 'stand')], fps=4)
    cv = img(greenv(t, M((960, 330, 2.0), (960, 320, 2.3), u), [pose], day=1.0)).convert('RGBA'); bigcap(cv, '1997', t, 223.6); return grade(arr(cv), t)


def E03(t, u): return grade(calv(t, M((960, 480, 1.3), (960, 480, 1.45), u), 'cal_may'), t)                                    # in May 2000


def E04(t, u):                                                          # after a shot, a caretaker shouted up: Good shot!
    t0 = T('shot', 231) - 0.2; tg = T('Good', 235)
    pose = held(t, [(0, 'stand'), (t0 - 0.2, 'up'), (t0 + 1.2, 'stand')]); man = held(t, [(0, 'care_lo'), (tg - 0.3, 'care')])
    b = fall(t, t0, PGX, PGY, 1000)
    return grade(greenv(t, M((800, 520, 1.25), (760, 560, 1.4), u), [pose, man, P('pg_fly', dx=-260 + b['dx'], dy=-120 + b['dy'], rot=b['rot'])], fx=[puff_fn(*MUP, t, t0, 0.7)], flashes=[(MUP[0], MUP[1], t0)]), t, shake=6 * pulse(t, t0, t0 + 0.2))


def E05(t, u):                                                          # SOLDIER: Thank you.
    mo = max(pulse(t, 237.1, 237.25), pulse(t, 237.4, 237.55)) if t < 237.7 else 0.0
    return grade(facev(t, M((960, 600, 1.6), (960, 640, 1.9), u), 'still', look=(-0.5, 0.2), mouth=min(1, mo * 1.5)), t)


def E06(t, u): return grade(facev(t, M((960, 640, 1.9), (960, 560, 1.3), u), 'still', look=(-0.5, 0.2), blink=[240.3]), t)    # the voice sounded very human; the first time it spoke


def E07(t, u): return grade(greenv(t, M((1000, 360, 1.6), (1060, 380, 1.8), u), ['lean', 'carew'], night=0.4, wins=0.5), t)    # a whole conversation with a caretaker


def E08(t, u):                                                          # a woman; her name is blacked out
    a, _ = sheetv(t, M((960, 500, 1.2), (960, 560, 1.4), u), 'memo', bars=[(T('blacked', 252.5) - 0.1, 840, 667, 1260)]); return grade(a, t)


def E09(t, u):                                                          # that same year, it stopped shooting birds
    cv = img(greenv(t, M((960, 300, 2.2), (960, 320, 2.0), u), ['stand', 'pg_cap', 'pg_sh', 'pg_ped'], day=1.0)).convert('RGBA'); bigcap(cv, '2001', t, 254.8); return grade(arr(cv), t)


def E10(t, u): return grade(calv(t, M((960, 480, 1.3), (960, 480, 1.45), u), 'cal_feb', tear=258.21), t)                       # in February 2002


def E11(t, u):                                                          # she asked it to step down from its pedestal. It did.
    td = T('did', 264) - 0.3; pose = held(t, [(0, 'stand_r'), (td, 'grass')], fps=4)
    return grade(greenv(t, M((1060, 560, 1.15), (1120, 600, 1.3), u), [pose, P('ellen_h', dx=300)], night=0.8, wins=0.6), t, shake=3 * pulse(t, td, td + 0.2))


def E12(t, u):                                                          # self-aware as a person; the rules were dropped; given into her custody
    t0 = T('rules', 271) - 0.1; t1 = T('custody', 273) - 0.2
    a, sh = sheetv(t, M((960, 520, 1.15), (960, 540, 1.3), u), 'doc', stamps=[('st_null', t0, (960, 540)), ('st_custody', t1, (960, 760))]); return grade(a, t, shake=5 * sh)


def E13(t, u): return grade(sheetv(t, M((960, 440, 1.2), (960, 380, 1.5), u), 'memo', bars=[(0, 840, 667, 1260)])[0], t)        # she reported that it had fallen in love with her


def E14(t, u):                                                          # an intelligence test. An IQ of 133.
    k = ramp(t, T('133', 287), T('133', 287) + 0.6)
    a, _ = sheetv(t, M((960, 520, 1.2), (980, 700, 1.6), u), 'iq', extra=[write_fn(820, 780, '133', k * 3, 70, (200, 20, 24)), P('ring_iq', alpha=ramp(t, T('133', 287) + 0.5, T('133', 287) + 0.9))]); return grade(a, t)


def E15(t, u):                                                          # and there the file stops
    return grade(xfade(filev(M((960, 540, 1.1), (960, 540, 1.2), u), [P('blank')]), BLACK, ramp(t, 293.4, 294.2) * 0.6), t)


def E16(t, u):                                                          # no word on where the soldier lives now, or what became of the woman
    a = greenv(t, M((960, 560, 1.0), (960, 420, 1.5), u), [], night=0.8, wins=0.3); return grade(xfade(a, BLACK, ramp(t, 299.1, 299.51)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 299.51, 303.01)


# ================================================================ CHAPTER 5
def F01(t, u):                                                          # from here on, this is not in the file
    cv = img(filev(M((960, 540, 1.0), (960, 540, 1.1), u), [P('blank')])).convert('RGBA'); t0 = T('not', 304) - 0.1; stamp_on(cv, 'st_notfile', t, t0)
    return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.2))


def F02(t, u): return grade(xfade(BLACK, housev(t, M((960, 560, 1.0), (960, 540, 1.1), u)), ramp(t, 306.4, 307.4)), t)          # our story about the woman whose name is blacked out
def F03(t, u): return grade(ellenv(t, M((960, 440, 1.3), (960, 430, 1.5), u), 'smile', look=(0.4, 0), blink=[312.6]), t)      # we will call her Ellen


def F04(t, u): return grade(roomv(t, M((1000, 600, 1.0), (1060, 620, 1.12), u), ['chair', 'read', 'ellen']), t)                # the soldier lived in her house now
def F05(t, u): return grade(roomv(t, M((1180, 560, 2.0), (1180, 600, 2.3), u), ['chair', 'read'], fx=[]), t)                  # he read her books
def F06(t, u): return grade(roomv(t, M((1000, 600, 1.3), (1150, 620, 1.3), u), ['chair', 'read', 'ellen']), t)                # he asked her questions late into the night
def F07(t, u): return grade(facev(t, M((960, 560, 1.1), (960, 560, 1.3), u), 'still', look=(-0.6, 0.3), blink=[323.4]) * np.array([1.06, 0.98, 0.9], np.float32), t)   # gentle; clever


def F08(t, u):                                                          # a hundred and forty years old, and he had only just woken up
    cv = img(museumv(t, M((960, 520, 1.0), (960, 400, 1.3), u))).convert('RGBA')
    text(cv, CAM0, 1500, 480, '1861', 70, (236, 230, 216), FI, alpha=ramp(t, 325.0, 325.5) * (1 - ramp(t, 326.6, 327.0)))
    text(cv, CAM0, 1500, 480, '140 YEARS', 70, (236, 230, 216), FI, alpha=ramp(t, 327.0, 327.4))
    return grade(arr(cv), t)


def F09(t, u): return grade(roomv(t, M((780, 430, 1.8), (780, 420, 2.2), u), ['chair', 'window'], fire=0.2, morning=1.0), t)    # in the mornings he stood at the window, perfectly still
def F10(t, u): return grade(housev(t, M((800, 600, 1.6), (800, 600, 1.9), u), ['house', 'silh', 'curtains'], win=1.0), t)       # the neighbours thought she had bought a garden statue


def F11(t, u):                                                          # and he watched everything she did
    pose = held(t, [(0, 'door'), (343.2, 'door_turn')], fps=4)
    a = kitchenv(t, M((960, 560, 1.0), (1100, 580, 1.15), u), ['sink', pose]); return grade(xfade(a, BLACK, ramp(t, 344.5, 344.82)), t)


def CH6(t, u): return card(t, 6, 'THE PHONE CALL', 344.82, 348.32)


# ================================================================ CHAPTER 6
def G01(t, u):                                                          # one evening the phone rang: Ellen answers
    ta = T('phone', 349) + 0.6; who = held(t, [(0, P('sink')), (ta, P('phone'))])
    return grade(kitchenv(t, M((800, 500, 1.3), (900, 460, 1.5), u), [who], ring=float(t < ta)), t, shake=2 * float(t < ta) * (math.sin(t * 60) > 0))


def G02(t, u): return grade(ellenv(t, M((960, 440, 1.4), (960, 430, 1.6), u), 'smile', look=(-0.6, 0.1), blink=[352.4]), t)   # Daniel, from the next town over; dinner
def G03(t, u): return grade(kitchenv(t, M((1180, 520, 1.15), (1250, 540, 1.3), u), ['phone', 'door']), t)                     # Ellen said yes.


def G04(t, u):                                                          # SOLDIER: Who is he?
    return grade(facev(t, M((960, 560, 1.7), (960, 560, 2.1), u), 'narrow', look=(-0.8, 0.1), mouth=pulse(t, 359.05, 359.25) + pulse(t, 359.4, 359.6), night=0.2), t)


def G05(t, u):                                                          # she told him it was nothing. Just dinner.
    return grade(kitchenv(t, M((1100, 560, 1.15), (1160, 560, 1.25), u), ['laugh', 'door_n'], fx=[dust_fn(1390, 640, t, ramp(t, 362.3, 362.8), 16)]), t)


def G06(t, u): return grade(roomv(t, M((1000, 600, 1.0), (1180, 580, 1.4), u), ['chair', 'still']), t)                         # he went back to his chair by the fire
def G07(t, u): return grade(roomv(t, M((1180, 520, 2.4), (1180, 520, 2.6), u), ['chair', 'still']), t)                         # all evening he did not turn a single page


def G08(t, u):                                                          # that night, she wrote one line in her log
    a, _ = sheetv(t, M((960, 480, 1.2), (960, 420, 1.45), u), 'log', extra=[write_fn(700, 410, "He doesn't like the phone.", ramp(t, 373.2, 375.6), 48)]); return grade(a, t)


def G09(t, u):                                                          # and for the first time in years, she remembered the birds
    to = 378.6; tf = 379.4
    pcs = ['house', 'curtains', P('ajar', alpha=float(t >= to))] + ([P('bird')] if t < tf else [P('bird_fly', dx=200 * ramp(t, tf, tf + 1.2), dy=-400 * ramp(t, tf, tf + 1.2))])
    a = housev(t, M((1260, 700, 2.2), (1260, 690, 2.5), u), pcs); return grade(xfade(a, BLACK, ramp(t, 380.9, 381.27)), t)


def CH7(t, u): return card(t, 7, 'THE LAST BIRD', 381.27, 384.77)


# ================================================================ CHAPTER 7
def H01(t, u): return grade(housev(t, M((1100, 700, 1.4), (1100, 660, 1.5), u), ['house', 'curtains', P('walk', dy=lerp(60, -40, u / CUR_D), s=lerp(1.0, 0.96, u / CUR_D))]), t)   # Daniel walked her home after dinner
def H02(t, u): return grade(housev(t, M((800, 610, 2.6), (800, 610, 3.0), u), ['house', 'chair', 'curtains']), t)              # the curtain was open; the chair by the fire was empty
def H03(t, u): return grade(housev(t, M((1110, 640, 2.4), (1100, 640, 2.8), u), ['house', 'curtains', 'kiss']), t)             # he leaned in to kiss her goodnight


T_BANG = 398.95


def H04(t, u):                                                          # the shot: a flash in the window, then black and silence
    a = housev(t, (1000, 640, 1.8), ['house', 'curtains', 'kiss'], flashes=[(830, 600, T_BANG)])
    a = xfade(a, WHITE, pulse(t, T_BANG, T_BANG + 0.06) * 0.8)
    return grade(xfade(a, BLACK, ramp(t, T_BANG + 0.25, T_BANG + 0.3)), t, shake=12 * pulse(t, T_BANG, T_BANG + 0.25))


def H05(t, u):                                                          # the porch: the hat in the snow, the hole in the glass, dust drifting
    a = housev(t, M((1000, 760, 1.4), (1000, 740, 1.55), u), ['house', 'curtains', 'crack', 'hat', 'frozen'], fx=[dust_fn(1070, 560, t, 1.0, 60)]); return grade(xfade(BLACK, a, ramp(t, 400.1, 400.5)), t)


def H06(t, u): return grade(housev(t, M((1100, 700, 2.4), (1130, 700, 2.8), u), ['house', 'curtains', 'crack', 'door', 'hat']), t)   # SOLDIER: He was going to land on you.
def H07(t, u): return grade(ellenv(t, M((960, 420, 1.3), (960, 400, 1.6), u), 'dust', look=(0.8, 0), night=0.5, warm=0.0), t)       # Ellen finally understood


def H08(t, u):                                                          # he had not stopped protecting what was his
    return grade(greenv(t, M((960, 330, 2.0), (960, 360, 1.8), u), ['up'], night=0.6, fx=[feathers_fn(700, 150, t, 409.8)], flashes=[(MUP[0], MUP[1], 409.8)]), t, shake=5 * pulse(t, 409.8, 410.0))


def H09(t, u): return grade(facev(t, M((960, 560, 1.4), (960, 540, 1.8), u), 'narrow', look=(0.9, 0.2), night=0.5), t)          # he had found something new to protect
def H10(t, u): return grade(ellenv(t, M((960, 420, 1.5), (960, 420, 1.8), u), 'dust', look=(0.0, 0), night=0.5, warm=0.0, blink=[415.9]), t)   # Her.
def H11(t, u): return grade(housev(t, M((1100, 700, 1.6), (1060, 700, 1.4), u), ['house', 'curtains', 'crack', 'door', 'frozen']), t)    # anything that came near her was just another bird
def H12(t, u): return grade(housev(t, M((1050, 720, 1.8), (1000, 720, 1.6), u), ['house', 'silh', 'curtains', 'scrub'], morning=1.0, lamp=0.0, snow=0.3), t)   # now, every night, she cleans up after him


def H13(t, u):                                                          # nobody comes close enough to get her dirty
    cx = lerp(900, 0, ease(ramp(t, 426.8, 429.0))) + lerp(0, -900, ease(ramp(t, 429.4, 431.0)))
    a = housev(t, M((1300, 760, 1.2), (1300, 760, 1.3), u), ['house', 'silh', 'curtains', 'wave', P('car', dx=cx)], morning=1.0, lamp=0.0, snow=0.3)
    return grade(xfade(a, BLACK, ramp(t, 430.9, 431.27)), t)


# ================================================================ END
def I01(t, u):                                                          # the file never says what happened to her. That part was ours.
    land = 435.6; pg = P('pg_ped', dy=-300 * (1 - ease(ramp(t, land - 0.8, land))), alpha=ramp(t, land - 0.8, land - 0.7))
    a = greenv(t, M((960, 560, 1.0), (960, 560, 1.12), u), [pg]); return grade(xfade(BLACK, a, ramp(t, 431.27, 433.5)), t)


def I02(t, u): return grade(greenv(t, M((1150, 560, 1.2), (1200, 580, 1.35), u), ['grass', P('ellen_h', dx=300)], night=0.8, wins=0.5), t)   # he stepped down when she asked him to, and he loves her
def I03(t, u): return grade(greenv(t, M((960, 380, 1.6), (960, 400, 1.4), u), ['up'], night=0.5, flashes=[(MUP[0], MUP[1], 447.6)], fx=[feathers_fn(700, 150, t, 447.6)]), t, shake=5 * pulse(t, 447.6, 447.8))   # what he does to things that land where they shouldn't


def I04(t, u):                                                          # somewhere in Woodstock, someone still cleans up after him every night. Never alone.
    a = housev(t, M((960, 600, 1.0), (800, 600, 1.8), u), ['house', 'silh', 'curtains']); return grade(xfade(a, BLACK, ramp(t, 458.4, 458.92)), t)


RULE_T = 459.4


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 011', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'KEEP IT CLEAN.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, 463.6, 464.6))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 011', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'KEEP IT CLEAN.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (T('And', 4.5) - 0.1, 'A02'), (7.4, 'A03'), (T('Never', 12) - 0.2, 'A04'), (15.8, 'A05'), (T('Then', 19) - 0.2, 'A06'), (22.9, 'A07'),
         (T('This', 27) - 0.2, 'A08'), (33.24, 'CH1'),
         (36.24, 'B01'), (T('resident', 39) - 0.2, 'B02'), (T('walked', 41) - 0.2, 'B03'), (44.6, 'B04'), (T('standing', 48) - 0.2, 'B05'), (53.6, 'B06'),
         (57.95, 'B07'), (T('statue', 59) - 0.2, 'B08'), (63.0, 'B09'), (T('It', 65) - 0.15, 'B10'), (T('People', 67) - 0.2, 'B11'), (T('Nobody', 69.5) - 0.2, 'B12'),
         (T('The', 72.3) - 0.15, 'B13'), (76.09, 'B14'), (T('it', 77.5) - 0.3, 'B15'), (81.0, 'B16'), (83.97, 'CH2'),
         (87.47, 'C01'), (T('A', 94.8) - 0.15, 'C02'), (99.4, 'C03'), (T('But', 105.5) - 0.15, 'C04'), (110.0, 'C05'), (T('And', 122) - 0.15, 'C06'),
         (128.0, 'C07'), (134.0, 'C08'), (T('Some', 140) - 0.15, 'C09'), (T('And', 142.9) - 0.15, 'C10'), (149.3, 'C11'), (153.5, 'CH3'),
         (157.0, 'D01'), (164.3, 'D02'), (169.8, 'D03'), (T('Every', 175.4) - 0.15, 'D04'), (T('The', 180) - 0.15, 'D05'), (184.6, 'D06'), (190.1, 'D07'),
         (195.9, 'D08'), (T('people', 199) - 0.3, 'D09'), (204.0, 'D10'), (T('But', 209) - 0.15, 'D11'), (211.45, 'CH4'),
         (214.95, 'E01'), (223.3, 'E02'), (229.2, 'E03'), (T('after', 230.5) - 0.2, 'E04'), (236.6, 'E05'), (238.5, 'E06'), (244.85, 'E07'), (T('A', 250.2) - 0.15, 'E08'),
         (254.5, 'E09'), (258.0, 'E10'), (T('she', 260) - 0.3, 'E11'), (265.9, 'E12'), (275.9, 'E13'), (281.3, 'E14'), (T('And', 291.8) - 0.15, 'E15'),
         (T('No', 294) - 0.15, 'E16'), (299.51, 'CH5'),
         (303.01, 'F01'), (T('This', 306.3) - 0.2, 'F02'), (T('We', 311) - 0.15, 'F03'), (313.9, 'F04'), (T('He', 316.7) - 0.15, 'F05'), (T('He', 318.3) - 0.15, 'F06'),
         (T('He', 320.9) - 0.15, 'F07'), (T('He', 324.3) - 0.15, 'F08'), (T('In', 329.5) - 0.15, 'F09'), (T('The', 336.9) - 0.15, 'F10'), (342.2, 'F11'), (344.82, 'CH6'),
         (348.32, 'G01'), (T('A', 350.7) - 0.15, 'G02'), (356.7, 'G03'), (358.5, 'G04'), (360.4, 'G05'), (T('He', 363.9) - 0.15, 'G06'), (T('all', 367) - 0.2, 'G07'),
         (372.4, 'G08'), (376.5, 'G09'), (381.27, 'CH7'),
         (384.77, 'H01'), (T('All', 388.7) - 0.15, 'H02'), (396.8, 'H03'), (T_BANG - 0.15, 'H04'), (400.1, 'H05'), (400.9, 'H06'), (404.6, 'H07'), (T('He', 409.6) - 0.15, 'H08'),
         (T('He', 412.7) - 0.15, 'H09'), (T('Her', 414.6) - 0.15, 'H10'), (T('And', 416.9) - 0.15, 'H11'), (422.5, 'H12'), (426.3, 'H13'),
         (431.27, 'I01'), (T('What', 439.5) - 0.15, 'I02'), (T('And', 445.7) - 0.15, 'I03'), (450.5, 'I04'), (458.92, 'BLK'), (459.3, 'RULE'), (463.0, 'TAIL')]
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
