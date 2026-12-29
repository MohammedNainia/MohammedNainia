"""The paper animator for SCP-016 THE SENTIENT MICRO-ORGANISM (long-form, 16:9, 1920x1080). Pieces from sets.py; water, bubbles, red
threads, mist, clocks, the thread on the cable and all light are drawn live. Engine from episodes 2 to 15.
Shots follow ../shotlist.txt; times come from the narration (voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)
    py anim.py --events        ->  ../events.json: the times of every cough, slam, stamp and flash, for the sound mix"""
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


def stamp_on(cv, name, t, t0, pivot=(960, 540), cam=CAM0, s1=1.0, dy_=0):
    k = slam(t, t0)
    if k <= 0: return 0.0
    im, off = load('file')[1][name]
    draw(cv, im, off, P(name, s=lerp(1.6, 1.0, k) * s1, alpha=k, pivot=pivot, dy=dy_), cam)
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
    c = clamp(cam); sx, sy = to_screen(x, y, c); rx, ry = rx * c[2], ry * c[2]
    if a < 255 and rgb is not None:                                      # a see-through dot goes on its own small sheet
        x0, y0 = int(max(0, sx - rx - 4)), int(max(0, sy - ry - 4)); x1, y1 = int(min(W, sx + rx + 4)), int(min(H, sy + ry + 4))
        if x1 <= x0 or y1 <= y0 or a <= 0: return
        l = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)); ImageDraw.Draw(l).ellipse((sx - rx - x0, sy - ry - y0, sx + rx - x0, sy + ry - y0), fill=tuple(int(v) for v in rgb) + (int(a),), outline=outline, width=max(1, int(w * c[2])) if w else 0); cv.alpha_composite(l, (x0, y0)); return
    d = ImageDraw.Draw(cv)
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


def stamp_on(cv, name, t, t0, pivot=(960, 540), cam=CAM0, s1=1.0, dy_=0):
    k = slam(t, t0)
    if k <= 0: return 0.0
    im, off = load('file')[1][name]
    draw(cv, im, off, P(name, s=lerp(1.6, 1.0, k) * s1, alpha=k, pivot=pivot, dy=dy_), cam)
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




# ================================================================ SCP-016: the views
S_ = lambda n: LAY[n]['start']; E_ = lambda n: LAY[n]['end']
CUR_D = 4.0
CHS = {}
for n in LAY:
    if n != 'END': CHS.setdefault(LAY[n]['chapter'], []).append(n)
EVENTS = []


def ev(kind, t): EVENTS.append([kind, round(t, 2)]); return t
def M(c0, c1, u): return lerp3(c0, c1, ease(u / max(CUR_D, 0.1)))
def pp(names): return [P(n) if isinstance(n, str) else n for n in names if n]
def tw(w, after): return W_(w, after)
def hits(t, ts, d=0.16): return max([pulse(t, x, x + d) for x in ts] + [0.0])
def pattern(t0, gap=0.42, pause=0.75): return [t0, t0 + gap, t0 + 2 * gap, t0 + 2 * gap + pause, t0 + 3 * gap + pause]      # bang bang bang, pause, bang bang


def tint(a, c): return a * np.array(c, np.float32)


def beam(x0, y0, x1, y1, w=150, k=0.22):
    """a torch or headlamp beam: a soft wedge of light"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); a, b = to_screen(x0, y0, c), to_screen(x1, y1, c); L = math.dist(a, b) or 1; n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); W_h = w * c[2]
        lay = Image.new('RGBA', (W, H), (255, 244, 206, 0)); d = ImageDraw.Draw(lay)
        for i in range(4): q = W_h * (1 - i * 0.2); d.polygon([a, (b[0] + n[0] * q, b[1] + n[1] * q), (b[0] - n[0] * q, b[1] - n[1] * q)], fill=(255, 244, 206, int(255 * k * (i + 1) / 4)))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    return fn(f)


def capped(a, s, t, t0, x=120, y=1000, size=44, t1=None, col=(236, 230, 216), font=FCB):
    cv = img(a).convert('RGBA'); k = ramp(t, t0, t0 + 0.4) * (1 - (ramp(t, t1, t1 + 0.4) if t1 else 0))
    if k > 0: d = ImageFont.truetype(font, size).getlength(s); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((x - 18, y - size * 0.75, x + d + 18, y + size * 0.75), fill=(10, 8, 8, int(170 * k))); cv.alpha_composite(lay)
    text(cv, CAM0, x, y, s, size, col, font, anchor='lm', alpha=k); return arr(cv)


def label(a, s, t, t0, y=880, size=130, col=(236, 230, 216), x=960):
    """a big word that slams in, over a dark band"""
    k = slam(t, t0, 0.13)
    if k <= 0: return a
    a = a.copy(); y0, y1 = int(y - size * 0.72), int(y + size * 0.72); a[y0:y1] *= 1 - 0.72 * k
    cv = img(a).convert('RGBA'); text(cv, CAM0, x, y, s, size * lerp(1.35, 1.0, k), col, FI, alpha=k); return arr(cv)


def blackout(a, t, t0, d=0.34): return a * (0.02 if t0 <= t < t0 + d else 1.0)
def fadeout(a, t, n, d=0.35): return xfade(a, BLACK, ramp(t, E_(n) - 0.05, E_(n) + d))


def chcard(n, title):
    t0 = E_(CHS[n - 1][-1]) + (0.15 if n == 1 else 0.3); t1 = S_(CHS[n][0]) + (0.1 if n == 1 else 0.0)
    return t0, (lambda t, u: card(t, n, title, t0, t1))


# ================================================================ SCP-016: things drawn live
RDT = (196, 26, 32); WATC = (28, 74, 92)


def water_fn(y, t, a=135, deep=True, light=(960, 0)):
    """black-blue water from height y down, a moving lip of light on top"""
    def f(cv, cam):
        c = clamp(cam); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); tt = step(t, 12)
        top = [(x, y + 7 * math.sin(x * 0.012 + tt * 2.2) + 4 * math.sin(x * 0.031 - tt * 3.1)) for x in range(-60, 1990, 30)]; q = [to_screen(px, py, c) for px, py in top]
        d.polygon(q + [(W + 200, H + 200), (-200, H + 200)], fill=WATC + (a,)); d.line(q, fill=(170, 214, 224, 200), width=max(2, int(6 * c[2])))
        cv.alpha_composite(lay); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(5):
            x0 = 300 + i * 330 + 40 * math.sin(tt * .7 + i); d.polygon([to_screen(x0, y + 12, c), to_screen(x0 + 80, y + 12, c), to_screen(x0 + 190 + 30 * math.sin(tt + i), y + 900, c), to_screen(x0 + 60, y + 900, c)], fill=(150, 200, 212, 26))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9)))
    return fn(f)


def bubbles_fn(x, y, t, t0=0.0, n=26, wide=60, top=-40, seed=3, k=1.0):
    def f(cv, cam):
        if t < t0: return
        g = np.random.default_rng(seed); tt = step(t, 24)
        for i in range(n):
            life = g.uniform(1.0, 2.2); ph = g.uniform(0, life); r = g.uniform(4, 15) * k; q = (tt - t0 + ph) % life; bx = x + g.uniform(-wide, wide) + 14 * math.sin(tt * 4 + i); by = y - (y - top) * (q / life) ** 1.2
            if tt - q < t0 - 0.01: continue
            dell(cv, cam, bx, by, r, r, (150, 200, 212), a=70, outline=(214, 238, 244, 220), w=2.2)
    return fn(f)


def threads_fn(t, cx, cy, R, n=26, reach=1.0, look=0.0, seed=5, w=7, alpha=255, still=None, col=RDT):
    """the red threads. reach: how long; look 0..1: every tip turns toward the camera (a dark dot in a red ring); still: the time they freeze"""
    def f(cv, cam):
        g = np.random.default_rng(seed); tt = step(min(t, still) if still else t, 12)
        for i in range(n):
            a0 = i * 6.2832 / n + g.uniform(-.15, .15); L = R * reach * g.uniform(.55, 1.0); ph = g.uniform(0, 6.28); sp = g.uniform(.7, 1.5); pts = []
            for q in range(15):
                u = q / 14; a = a0 + .5 * math.sin(u * 4.2 + ph + tt * sp) * u * (1 - .6 * look); r = R * .05 + L * u * (1 - .35 * look * u); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r - 26 * look * u * u))
            for j in range(3): dline(cv, cam, pts[j * 5:j * 5 + 6 if j < 2 else None], col, w * (1.0 - .27 * j), a=alpha)
            ex, ey = pts[-1]; rr = w * (.5 + 1.5 * look); dell(cv, cam, ex, ey, rr, rr, col, a=alpha)
            if look > .3: dell(cv, cam, ex, ey, rr * .5, rr * .5, (30, 4, 8), a=alpha)
        dell(cv, cam, cx, cy, R * .09, R * .08, col, a=alpha)
    return fn(f)


def mist_fn(t, t0, x, y, vx=120, spread=260, n=120, size=6, seed=4, dur=4.0, a=210, up=20, col=RDT):
    """fine red dots thrown out by a cough at t0; they hang and drift"""
    def f(cv, cam):
        if not t0 <= t < t0 + dur: return
        g = np.random.default_rng(seed); q = step(t - t0, 12); k = 1 - math.exp(-q * 3.2); fa = 1 - ramp(q, dur * .6, dur)
        for i in range(n):
            ang = g.uniform(0, 6.28); r = spread * math.sqrt(g.random()); px = x + (g.uniform(.3, 1.3) * vx * 2.2 + math.cos(ang) * r) * k + 10 * math.sin(q * 1.3 + i) + vx * .12 * q; py = y + (math.sin(ang) * r * .6) * k - up * q + 8 * math.sin(q * 1.7 + i * 2); s = size * g.uniform(.4, 1.2); dell(cv, cam, px, py, s, s, col, a=a * fa)
    return fn(f)


def dot_fn(t, x, y, rate=1.0, r=16, k=1.0):
    """the red dot in the chest, with a beat"""
    def f(cv, cam):
        b = max(0, math.sin(t * rate * 6.2832)) ** 4; q = (t * rate) % 1; dell(cv, cam, x, y, r + 60 * q, r + 60 * q, None, outline=(214, 40, 44, int(150 * (1 - q) * k)), w=4); dell(cv, cam, x, y, r * (1 + .35 * b), r * (1 + .35 * b), RDT, a=255 * k)
    return fn(f)


def clockbox(a, s, t, x=960, y=120, size=110, on=True, col=(255, 60, 44), k=1.0):
    """a red digital clock on a black plate, over the picture"""
    if k <= 0: return a
    cv = img(a).convert('RGBA'); w = size * (.28 * len(s) + .35); d = ImageDraw.Draw(cv); d.rounded_rectangle((x - w, y - size * .66, x + w, y + size * .66), 14, fill=(10, 6, 6, int(235 * k)), outline=(90, 94, 98, int(255 * k)), width=6); text(cv, CAM0, x, y + 4, s, size, col if on else (70, 16, 14), FD, alpha=k); return arr(cv)


def flash(a, t, ts, d=0.14, col=(255, 250, 236), k=.85):
    f = max([1 - ramp(t, x, x + d) if x <= t else 0 for x in ts] + [0]); return xfade(a, np.zeros_like(a) + np.array(col, np.float32), f * k) if f else a


def cellv(t, cam, pcs=(), level=None, fx=(), amb=.75, wet=True, after=()):
    a = arr(compose('cell', cam, pp(list(pcs)) + list(fx) + ([water_fn(level, t)] if level is not None else []) + pp(list(after)))); a = lightmul(a, [(960, 40, 620, .75)], cam, amb=amb * .7)
    return np.clip(tint(a, (.84, .98, 1.08) if level is not None and wet else (.98, 1.0, 1.02)), 0, 255)


def labv(t, cam, pcs=(), red=0.0, dark=0.0, fx=(), t0=0.0):
    a = arr(compose('lab', cam, pp(list(pcs)) + list(fx)))
    if dark: a = xfade(a, lightmul(a, [(960, 640, 520, .5)], cam, amb=.14) * NIGHT, dark)
    if red:
        sw = 960 + 900 * math.sin(t * 2.6); r = lightmul(a, [(sw, 420, 460, .9)], cam, amb=.46) * np.array([1.35, .42, .38], np.float32); a = xfade(a, r, red)
    return np.clip(a, 0, 255)


def shapev(t, cam, nm, dx=0, dy=0, rot=0, k=1.0, piv=(960, 1000), red=1.0, fx=()):
    """a black paper shape against a turning red light"""
    a = arr(compose('lab', cam, [P(nm, dx=dx, dy=dy, rot=rot, pivot=piv, alpha=k)] + list(fx))); q = .75 + .25 * math.sin(t * 5.2); return np.clip(lightmul(a, [(960, 480, 760, 1.0 * q)], cam, amb=.3) * np.array([1.5, .36, .32], np.float32), 0, 255)


def closev(t, cam, nm, col=(1, 1, 1), amb=.62, fx=(), dy=0, rot=0, extra=()):
    a = lightmul(arr(compose('close', cam, [P(nm, dy=dy, rot=rot, pivot=(960, 1000))] + list(extra) + list(fx))), [(960, 480, 560, .6)], cam, amb=amb); return np.clip(tint(a, col), 0, 255)


def rowv(t, cam, mid='mid', dy=0): return np.clip(arr(compose('row', cam, [P('all'), P(mid, dy=dy), P('frame', depth=1.25)])), 0, 255)
def frozenv(t, cam): return np.clip(lightmul(arr(compose('frozen', cam, [P('stand'), P('sign')])), [(960, 560, 640, .75)], cam, amb=.36) * COOL, 0, 255)


def dishv(t, cam, reach=.7, look=0.0, still=None, amb=.5):
    return np.clip(lightmul(arr(compose('dish', cam, [threads_fn(t, 960, 540, 390, 30, reach, look, still=still, w=8), P('glint')])), [(960, 540, 520, .6)], cam, amb=amb) * COOL, 0, 255)


def bodyv(t, cam, red=(0.0, 0.0), white=1.0, fx=(), dy=0, grey=0.0):
    """the figure on the file page. red = (from, to): the band of its height that is red, 0 head to 1 feet"""
    pcs = [P('body')] + ([P('white', alpha=white)] if white else [])
    def band_(cv, cam_):
        if red[1] <= red[0]: return
        im, off = load('file')[1]['red']; h = im.height; y0, y1 = int(h * red[0]), int(h * red[1])
        if y1 - y0 < 2: return
        draw(cv, im.crop((0, y0, im.width, y1)), (off[0], off[1] + y0), P('red'), clamp(cam_))
    return filev(cam, pcs + [fn(band_)] + list(fx))


def campv(t, cam, pcs=(), night=0.0, wins=(), fx=()):
    a = arr(compose('camp', cam, [P('win%d' % i, alpha=0) for i in range(0)] + pp(list(pcs)) + list(fx)))
    if night:
        hs = load('camp')[4]['huts']; base = arr(compose('camp', cam, [P('win%d' % i) for i in wins] + pp(list(pcs)) + list(fx))); a = lightmul(base * np.array([.8, .86, 1.1], np.float32), [(hs[i][0] + 66, hs[i][1] + 90, 110, 1.0) for i in wins], cam, amb=.4)
    return np.clip(a, 0, 255)


def shaftv(t, cam, who, sw=1.0, th=0.0, tm='00:30', dy=0, amb=.42):
    """the box on its cable; th 0..1: how much white thread is wound round the cable"""
    ro = sw * 1.4 * math.sin(t * 1.3); K = lambda n, **k: P(n, rot=ro, pivot=(960, -40), **k); a_ = math.radians(ro)
    def rp(x, y): return (960 + (x - 960) * math.cos(a_) - (y + 40) * math.sin(a_), -40 + (x - 960) * math.sin(a_) + (y + 40) * math.cos(a_))
    def thread(cv, cam_):
        if th <= 0: return
        q = min(1, th * 5); s0 = rp(1140, 470); e = rp(966, 330); m = ((s0[0] + e[0]) / 2 + 90, (s0[1] + e[1]) / 2 - 90); pts = [((1 - u) ** 2 * s0[0] + 2 * u * (1 - u) * m[0] + u * u * e[0], (1 - u) ** 2 * s0[1] + 2 * u * (1 - u) * m[1] + u * u * e[1]) for u in np.linspace(0, q, 14)]; dline(cv, cam_, pts, (244, 244, 238), 6)
        for i in range(int(26 * max(0, th - .2) / .8)): y = 380 - i * 8; dline(cv, cam_, [rp(944, y), rp(976, y - 9)], (244, 244, 238) if i % 2 else (212, 216, 214), 8)
        if th > .5:
            for i in range(int(10 * (th - .5) * 2)): dline(cv, cam_, [rp(960, 390), rp(730 + i * 50, 404)], (240, 242, 238), 4)
    pcs = [K('glassb'), K(who, dy=dy), K('cable'), K('frame'), K('timer'), fn(thread), fn(lambda cv, cam_: text(cv, clamp(cam_), *rp(960, 946), tm, 58, (255, 60, 44), FD, rot=-ro))]
    return np.clip(lightmul(arr(compose('shaft', cam, pcs)), [(960, 640, 420, .95)], cam, amb=amb), 0, 255)


def eyev(t, cam, nm, k=0.0, look=0.0, still=None, col=(1, 1, 1), n=9, a=150, reach=1.0):
    return np.clip(tint(arr(compose('eye', cam, [P(nm), threads_fn(t, 960, 540, 120 if nm == 'wide' else 92 if nm == 'calm' else 40, n, reach, look, w=5, alpha=int(a * k), still=still)] if k else [P(nm)])), col), 0, 255)


def bob(t, a=9, f=1.0): return a * math.sin(step(t, 12) * 1.7 * f)
def cough_at(*ts): return [ev('cough', x) for x in ts]


# ================================================================ COLD OPEN
UNDER = ev('splash', tw('drown', 0) + .15); SLIT = ev('slit', tw('wants', 3)); OPEN_ = tw('live', 3); GEN = 'c0p1'


def A01(t, u):                                                          # a man up to his chin in black water, his face at the light. it closes over him
    lv = lerp(330, -90, ease(ramp(t, 0.0, UNDER + .55))); b = bob(t, 7)
    return grade(cellv(t, hand_held(M((960, 330, 1.55), (960, 250, 2.0), u), t, 5), [P('up', dy=b - 10)], level=lv, fx=[bubbles_fn(960, 190, t, UNDER + .1, 22, 50)], amb=.8), t)


def A02(t, u):                                                          # on his neck, slits open
    nm = 'smooth' if t < SLIT else 'slits' if t < OPEN_ else ('open' if int(step(t, 3) * 3) % 2 == 0 else 'slits'); k = pulse(t, SLIT, SLIT + .15)
    a = arr(compose('neck', M((960, 520, 1.1), (960, 560, 1.5), u), [P(nm), bubbles_fn(745, 560, t, OPEN_, 12, 40, 0, k=1.6), bubbles_fn(1175, 560, t, OPEN_, 12, 40, 0, seed=9, k=1.6), water_fn(-400, t, 70)]))
    return grade(tint(lightmul(a, [(960, 420, 560, .7)], CAM0, amb=.45), (.84, .98, 1.1)), t, shake=5 * k)


def A03(t, u):                                                          # it gives him gills
    return grade(cellv(t, M((960, 560, 1.1), (960, 470, 1.6), u), [P('gill', dy=-60 + bob(t, 14))], level=-300, fx=[bubbles_fn(960, 400, t, 0, 26, 70, seed=6)]), t)


def A04(t, u): return grade(frozenv(t, M((960, 540, 1.0), (960, 640, 2.0), u)), t)                         # a dish in a frozen room
def A05(t, u): return grade(dishv(t, M((960, 540, 1.1), (960, 540, 1.8), u), reach=lerp(.45, 1.1, ease(u / CUR_D)), look=ramp(u, CUR_D * .5, CUR_D)), t)   # the threads reach
CHG = [ev('crack', x) for x in (tw('rebuilds', 14), tw('your', 14.8), tw('body', 15))]


def handsv(t, cam, keys):
    nm = held(t, keys, 12); return np.clip(lightmul(arr(compose('hands', cam, [P(nm, dx=2 * math.sin(t * 31), rot=.5 * math.sin(t * 23), pivot=(960, 1080))])), [(960, 560, 640, .7)], cam, amb=.42), 0, 255)


def A06(t, u): return grade(handsv(t, M((960, 560, 1.0), (960, 540, 1.2), u), [(0, 'normal'), (CHG[0], 'web'), (CHG[1], 'bone'), (CHG[2], 'claw')]), t, shake=9 * hits(t, CHG))
GT = [ev('slam', tw('loose', 16.8) + i * .42) for i in range(7)]


def sitev(t, cam, ts=(), red=0.0):
    G_ = load('site')[4]['gates']
    def gates(cv, cam_):
        for i, (x, y0, y1, hz) in enumerate(G_):
            on = i < len(ts) and t >= ts[i]; c = (230, 44, 36) if on else (90, 220, 130)
            if hz: w = 26 * (1 if on else .35); dline(cv, cam_, [(x - 26, y0), (x - 26 + 2 * w, y0)], c, 12)
            else: h = (y1 - y0) * (1 if on else .3); dline(cv, cam_, [(x, y0 - 6), (x, y0 - 6 + h + 12)], c, 12)
    a = arr(compose('site', cam, [fn(gates)])); L = [(x, (y0 + (y1 or y0)) / 2, 90, 1.0) for i, (x, y0, y1, h) in enumerate(G_)]
    a = lightmul(a * 1.5, L, cam, amb=.62 + .1 * red)
    return np.clip(a * np.array([1 + .5 * red, 1 - .45 * red, 1 - .45 * red], np.float32), 0, 255)


def A07(t, u):                                                          # forty-eight hours; every door slams shut
    a = sitev(t, M((960, 540, 1.0), (960, 540, 1.25), u), GT, red=.5 * ramp(t, GT[0], GT[-1])); h = tw('forty', 17); return grade(clockbox(a, hms(48 * 3600 - max(0, (t - h)) * 60), t, 960, 960, 120, k=slam(t, h)), t, shake=6 * hits(t, GT))


def A08(t, u):                                                          # a nuclear bomb
    cam = M((960, 600, 1.1), (900, 600, 1.7), u); q = .5 + .5 * (math.sin(t * 7) > 0)
    return grade(lightmul(arr(compose('bomb', cam, [live_text(1165, 480, '48:00:00', 62, (255, 60, 44))])), [(860, 580, 460, .9), (1050, 700, 90, .5 * q)], cam, amb=.36), t)


def A09(t, u):                                                          # with its own people still inside
    q = .7 + .3 * math.sin(t * 6); cam = M((960, 760, 1.5), (960, 700, 1.1), u); return grade(np.clip(arr(compose('crowd', cam, [P('many'), P('one')])) * np.array([1.25, .5, .46], np.float32) * q, 0, 255), t)


def A10(t, u): return grade(rowv(t, M((960, 560, 1.0), (960, 560, 1.06), u)), t)                             # even the healthy ones
def A11(t, u): return grade(rowv(t, path(u, [(0, (420, 440, 1.75)), (CUR_D * .62, (1300, 440, 1.75)), (CUR_D, (841, 420, 2.3))])), t)      # by the end you will know why
TT = ev('stamp', tw('SCP-016', 31.5))


def A12(t, u):
    cam = M((960, 540, 1.38), (960, 540, 1.45), u); cv = img(filev(cam, [P('blank')])).convert('RGBA'); stamp_on(cv, 'st_title', t, TT, (960, 540), cam, .6); return grade(capped(arr(cv), 'OBJECT CLASS: KETER', t, TT + 1.0, y=1000, size=48), t, shake=10 * pulse(t, TT, TT + .2))
T_CH1, CH1 = chcard(1, 'THE MINE'); T_CH2, CH2 = chcard(2, 'JUST A COLD'); T_CH3, CH3 = chcard(3, 'WHEN YOU ARE AFRAID'); T_CH4, CH4 = chcard(4, 'FIVE PEOPLE'); T_CH5, CH5 = chcard(5, 'THE BOX'); T_CH6, CH6 = chcard(6, 'FORTY-EIGHT HOURS'); T_CH7, CH7 = chcard(7, 'THE HEALTHY ONE')
# ================================================================ 1 THE MINE
PK = [ev('pick', 38.35), ev('pick', 39.35)]; HURT = ev('hurt', tw('hurts', 39))


def minev(t, cam, pcs): sw = 6 * math.sin(t * 1.1); return np.clip(lightmul(arr(compose('mine', cam, pp(list(pcs)) + [P('lamp', rot=sw, pivot=(700, 170))])), [(700 - sw * 2, 320, 420, .9 * flick(t)), (940, 480, 420, .6)], cam, amb=.24) * WARM, 0, 255)


def B01(t, u):                                                          # a miner swings a pick, and it slips
    nm = held(t, [(0, 'up'), (PK[0] - .04, 'down'), (38.75, 'up'), (PK[1] - .04, 'down'), (39.65, 'up'), (HURT, 'hurt')], 12); return grade(minev(t, M((960, 600, 1.05), (980, 520, 1.6), u), [nm]), t, shake=7 * hits(t, PK + [HURT]))


def cutv(t, cam, th=0.0):
    def curl(cv, cam_):
        if th <= 0: return
        for i, (x, y) in enumerate(((880, 512), (950, 538), (1010, 528), (1080, 545), (1120, 556))):
            pts = []; L = 95 * min(1, max(0, th * 1.6 - i * .12))
            for q in range(10): v = q / 9; pts.append((x + 26 * math.sin(v * 5 + step(t, 12) * 1.6 + i) * v, y - L * v * (1 if i % 2 else -1)))
            if L > 3: dline(cv, cam_, pts, RDT, 5)
    return np.clip(lightmul(arr(compose('cut', cam, [P('hand'), P('line'), fn(curl)])), [(980, 540, 480, .95 * flick(t))], cam, amb=.26) * WARM, 0, 255)


def B02(t, u): return grade(cutv(t, M((960, 540, 1.0), (980, 540, 1.7), u)), t)                              # a small cut; coal dust gets into it
def B03(t, u): return grade(cutv(t, M((980, 540, 1.9), (1000, 530, 2.7), u), th=ramp(u, .5, CUR_D)), t)      # something was asleep in that coal
CG1 = cough_at(tw('cough', 50) + .5, tw('days', 52) + .1, tw('after', 52) + .4, tw('whole', 54) - .1, tw('camp', 54) + .45); WON = [2, 1, 3, 0, 4]


def B04(t, u):                                                          # one hut coughs, then all of them
    n = [WON[i] for i in range(5) if i == 0 or t >= CG1[i] - .15]; a = campv(t, M((960, 640, 1.35), (960, 620, 1.0), u), night=1, wins=n)
    cv = img(a).convert('RGBA'); H_ = load('camp')[4]['huts']; cam = clamp(M((960, 640, 1.35), (960, 620, 1.0), u))
    for i, t0 in enumerate(CG1): x, y, w = H_[WON[i]]; k = pulse(t, t0, t0 + .28); text(cv, cam, x + w / 2, y - 120 - 24 * ramp(t, t0, t0 + .6), '*cough*', 44, (236, 230, 216), FH, alpha=k)
    return grade(arr(cv), t)


def B05(t, u):                                                          # the government sends a crisis team
    k = 1 - ease(ramp(u, 0, 1.5)); q = ease(ramp(u, 1.7, 2.7)); return grade(campv(t, M((960, 640, 1.0), (960, 680, 1.35), u), [P('vans', dx=-900 * k, alpha=1), P('docs', dy=60 * (1 - q), alpha=q)]) * .92, t)


CG2 = cough_at(tw('crisis', 61) + .1, tw('catches', 61.5), tw('too', 62) + .2)


def B06(t, u):                                                          # the crisis team catches it too
    j = lambda i: 14 * pulse(t, CG2[i], CG2[i] + .16); return grade(arr(compose('tent', M((960, 600, 1.1), (960, 560, 1.4), u), [P(n, dy=j(i), rot=.25 * j(i), pivot=(960, 1000)) for i, n in enumerate('abc')])) * .85, t, shake=2 * hits(t, CG2))


ev('truck', 63.8)


def B07(t, u):                                                          # then the Foundation arrives
    k = 1 - ease(ramp(u, 0, 1.0)); q = ease(ramp(u, .9, 1.6)); return grade(campv(t, M((960, 640, 1.0), (960, 700, 1.3), u), [P('trucks', dx=-900 * k), P('suits', dy=80 * (1 - q), alpha=q)]) * np.array([.62, .7, .86], np.float32), t)


def B08(t, u): return grade(campv(t, M((960, 600, 1.35), (965, 470, 2.1), u), ['trucks', 'suits']) * np.array([.62, .7, .86], np.float32), t)   # they do not try to cure anyone
OFF = [ev('lamp_out', x) for x in (tw('everyone', 68), tw('who', 69), tw('was', 69), tw('infected', 69) + .3)]


def B09(t, u):                                                          # the lights go out, one is left
    n = [w for i, w in enumerate((0, 4, 1, 3)) if t < OFF[i]] + [2]; z = M((960, 620, 1.0), (850, 600, 1.8), u); return grade(campv(t, z, night=1, wins=n), t)


def B10(t, u):                                                          # Patient Zero
    a = np.clip(arr(compose('zero', M((960, 540, 1.0), (1040, 440, 1.7), u), ['man', 'frame'] and [P('man', dy=bob(t, 3)), P('frame', depth=1.2)])), 0, 255); return grade(capped(a, 'PATIENT ZERO', t, tw('Patient', 77), size=60), t)


BOOM = ev('explosion', tw('blow', 80) + .35)


def B11(t, u):                                                          # and then they blow up the mine
    q = t - BOOM; cam = M((960, 600, 1.0), (960, 620, 1.2), u); pcs = [P('mouth', alpha=1 if q < .1 else 0), P('rubble', alpha=1 if q >= .1 else 0, dy=-40 * (1 - ramp(q, .1, .45)))]
    def dust(cv, cam_):
        if q < 0: return
        g = np.random.default_rng(3)
        for i in range(60): a = g.uniform(math.pi, 6.28); v = g.uniform(100, 620); r = g.uniform(40, 130) * (.4 + q); dell(cv, cam_, 960 + math.cos(a) * v * (1 - math.exp(-q * 2)), 760 + math.sin(a) * v * .7 * (1 - math.exp(-q * 2)), r, r * .8, (150, 138, 124), a=150 * (1 - ramp(q, .6, 2.6)))
    return grade(flash(arr(compose('hill', cam, pcs + [fn(dust)])) * np.array([.8, .84, .95], np.float32), t, [BOOM], .5, (255, 220, 150), 1.0), t, shake=22 * (1 - ramp(q, 0, 1.2)) * (q > 0))


# ================================================================ 2 JUST A COLD
def C01(t, u): return grade(bodyv(t, M((960, 540, 1.0), (960, 420, 1.35), u), fx=[dot_fn(t, 960, 400, .8, k=ramp(u, .3, .8))]), t)   # what it does when nobody is in danger
PG = [ev('page', tw('two', 92) - .1 + i * .13) for i in range(9)]


def C02(t, u):                                                          # maybe one day. maybe two years
    pcs = [P('cal2'), fn(lambda cv, cam: text(cv, clamp(cam), 960, 370, '', 40, (0, 0, 0)))]
    for i in reversed(range(9)):
        q = ramp(t, PG[i], PG[i] + .5); 
        if q < 1: pcs.append(P('cal' if i == 0 else 'cal2', dx=(-1) ** i * 900 * q * q, dy=-300 * q + 1500 * q * q, rot=(-1) ** i * 50 * q, pivot=(960, 550)))
    return grade(filev(M((960, 540, 1.05), (960, 540, 1.25), u), pcs), t)


def C03(t, u):                                                          # it depends on how many people are nearby
    r = lerp(.8, 3.2, ease(ramp(u, 1.0, CUR_D))); q = ease(ramp(u, .6, 2.0)); return grade(arr(compose('crowd', M((960, 640, 1.5), (960, 620, 1.05), u), [P('many', alpha=q), P('one'), dot_fn_i(t, u, 960, 610)])), t)


def dot_fn_i(t, u, x, y): ph = .8 * u + .55 * max(0, u - 1.0) ** 2; return dot_fn(ph, x, y, 1.0, r=13)
def C04(t, u): return grade(np.clip(lightmul(arr(compose('crowd', M((960, 640, 1.0), (960, 700, 1.5), u), [P('alone'), dot_fn(t, 960, 690, .45, r=11)])), [(960, 760, 260, 1.0)], M((960, 640, 1.0), (960, 700, 1.5), u), amb=.25), 0, 255), t)      # it can tell if you are alone
def C05(t, u): k = ease(ramp(u, 0, .35)); return grade(filev(M((960, 540, 1.0), (960, 560, 1.15), u), [P('poster', dy=-700 * (1 - k), rot=5 * (1 - k))]), t)
CG3 = cough_at(tw('cough', 105))


def C06(t, u):                                                          # itchy eyes, a runny nose, a cough, aches
    nm = held(t, [(0, 'sick'), (tw('runny', 103) - .1, 'tissue'), (CG3[0] - .05, 'cough'), (CG3[0] + .5, 'sick')], 12); return grade(closev(t, M((960, 500, 1.1), (960, 480, 1.5), u), nm, (.97, 1.0, .97), amb=.54, dy=16 * pulse(t, CG3[0], CG3[0] + .15)), t)


def C07(t, u):                                                          # a little blood in the lungs
    k = ramp(u, .7, CUR_D)
    def m(cv, cam):
        g = np.random.default_rng(8)
        for i in range(int(90 * k)): s = g.choice((-1, 1)); dell(cv, cam, 960 + s * g.uniform(22, 70) + 2 * math.sin(t * 3 + i), g.uniform(360, 505), 3.5, 3.5, RDT, a=200)
    return grade(bodyv(t, M((960, 480, 1.4), (960, 420, 2.5), u), fx=[P('lungs'), fn(m)]), t)


CG4 = cough_at(tw('cough', 111))


def C08(t, u):                                                          # every cough fills the air; it hangs there for minutes
    q = CG4[0]; af = t > q + 1.0; a = arr(compose('lift', M((960, 540, 1.0), (960, 470, 1.35), u), [P('l2' if af else 'l'), P('r2' if af else 'r'), P('c', dy=16 * pulse(t, q, q + .16)), mist_fn(t, q, 960, 345, 170, 330, 150, 6, 5, 6), mist_fn(t, q, 960, 345, -170, 330, 150, 6, 6, 6)])); return grade(a * .92, t)


def C09(t, u):                                                          # on a door handle, for six hours
    q = ease(ramp(u, .1, .5)) * (1 - ease(ramp(u, 1.3, 1.9)))
    def germs(cv, cam):
        if u < 1.2: return
        g = np.random.default_rng(12)
        for i in range(46): r = g.uniform(3, 8) * (1 + .25 * math.sin(t * 5 + i)); dell(cv, cam, g.uniform(815, 1190), g.uniform(444, 496), r, r, RDT, a=225)
    a = arr(compose('handle', M((960, 540, 1.0), (1000, 480, 1.7), u), [fn(germs), P('hand', dy=700 * (1 - q), dx=-200 * (1 - q))])); return grade(clockbox(a, hms(6 * 3600 - max(0, u - 1.4) * 5400), t, 1560, 940, 90, k=ramp(u, 1.4, 1.7)), t)


FILL = tw('blood', 121); THROW = ev('burst', tw('Hard', 124))


def C10(t, u):                                                          # the last stage: the paper turns red from the head down
    k = ease(ramp(t, FILL, THROW - .2)); q = t - THROW
    def spray(cv, cam):
        if q < 0: return
        g = np.random.default_rng(21); z = 1 - math.exp(-q * 2.4)
        for i in range(170): s = g.uniform(3, 13); an = g.uniform(-.5, .5); v = g.uniform(150, 1000); d_ = g.choice((-1, 1)); dell(cv, cam, 960 + d_ * math.cos(an) * v * z, 380 + math.sin(an) * v * z + 60 * q, s, s, RDT, a=235)
    return grade(bodyv(t, M((960, 540, 1.3), (960, 540, 1.0), u), red=(0, k), fx=[fn(spray)]), t, shake=5 * pulse(t, THROW, THROW + .3))


LIV = tw('But', 129)


def C11(t, u):                                                          # most die there; if somebody lives, the dot is still there
    a = bodyv(t, M((960, 540, 1.0), (960, 440, 1.5), u), red=(0, 1) if t < LIV else (0, 0), fx=[dot_fn(t, 960, 400, .5, k=ramp(t, tw('not', 131), tw('cured', 132)))]); return grade(a * (lerp(1, .35, ramp(u, .3, 1.6)) if t < LIV else lerp(.35, 1, ramp(t, LIV, LIV + .4))), t)


def C12(t, u): return grade(bodyv(t, M((960, 430, 1.6), (960, 400, 3.0), u), fx=[dot_fn(t, 960, 400, .3, r=13)]) * lerp(1, .5, ramp(u, 0, CUR_D)), t)     # it waits again


# ================================================================ 3 WHEN YOU ARE AFRAID
OPN = ev('creak', tw('terrible', 142))


def D01(t, u):                                                          # the door marked AFRAID opens by itself
    k = ease(ramp(t, OPN, OPN + 1.3)); return grade(np.clip(lightmul(arr(compose('doors', M((960, 540, 1.0), (1250, 540, 1.5), u), [P('shut', sx=max(.12, 1 - .88 * k), pivot=(1520, 580)), P('calm'), P('afraid')])), [(580, 520, 380, .7), (1340, 520, 380, .8)], M((960, 540, 1.0), (1250, 540, 1.5), u), amb=.35), 0, 255), t)


STP = ev('stop', tw('stops', 146))


def D02(t, u): return grade(dishv(t, M((960, 540, 1.0), (960, 540, 1.25), u), reach=.95, still=STP), t)      # SCP-016 stops spreading
def D03(t, u): return grade(dishv(t, M((960, 540, 1.25), (960, 520, 2.0), u), reach=.95, look=ease(ramp(u, .2, 1.4)), still=STP), t)    # and turns, as if listening


def dnav(t, cam, k):
    def f(cv, cam_):
        g = np.random.default_rng(2); ph = step(t, 12) * .9; N = 34; pt = lambda i, s: (120 + i * 52, 540 + s * 190 * math.sin(i * .42 + ph)); de = lambda i: math.cos(i * .42 + ph)
        for i in range(N):
            a, b = pt(i, 1), pt(i, -1); new = i < k * N; c = (206, 44, 48) if new else ((226, 216, 190), (150, 176, 182), (206, 180, 130))[i % 3]; dline(cv, cam_, [(a[0] + 5, a[1] + 8), (b[0] + 5, b[1] + 8)], (8, 8, 12), 18); dline(cv, cam_, [a, b], c, 16)
        for s in (1, -1):
            pts = [pt(i / 3, s) for i in range(N * 3)]; dline(cv, cam_, [(x + 6, y + 9) for x, y in pts], (8, 8, 12), 30); dline(cv, cam_, pts, (236, 230, 214) if s > 0 else (206, 200, 186), 26)
            cut = [p for i, p in enumerate(pts) if i / 3 < k * N]; len(cut) > 1 and dline(cv, cam_, cut, (200, 36, 42) if s > 0 else (160, 26, 34), 26)
        x = 120 + k * N * 52                                              # small red hands folding it
        for s in (1, -1): y = pt(k * N, s)[1]; o = 12 * math.sin(t * 14); [dline(cv, cam_, [(x, y + s * 70), (x + q * 16 + 6, y + s * (12 + o * (q % 2)))], RDT, 10) for q in (-2, -1, 0, 1, 2)]; dell(cv, cam_, x, y + s * 84, 28, 28, RDT); dline(cv, cam_, [(x, y + s * 90), (x + 30, y + s * 500)], RDT, 26)
    return np.clip(lightmul(arr(compose('crowd', cam, [fn(f)])), [(960, 540, 700, .8)], cam, amb=.35), 0, 255)


def D04(t, u): return grade(dnav(t, M((700, 540, 1.3), (1150, 540, 1.3), u), lerp(.05, .8, u / CUR_D)), t)   # it rewrites the body it is living in
def D05(t, u): return grade(closev(t, M((960, 560, 1.0), (960, 480, 1.6), u), 'fear', (.9, .94, 1.04), fx=[threads_fn(t, 960, 900, 420, 22, ease(ramp(u, 0, CUR_D)), 0, w=6, alpha=190)]), t)      # to get out of whatever is killing it
CH_ = [ev('crack', x) for x in (tw('changes', 157), tw('big', 158), tw('something', 161), tw('completely', 161.8))]


def D06(t, u):
    a = handsv(t, M((960, 560, 1.0), (960, 520, 1.15), u), [(0, 'normal'), (CH_[0], 'web'), (CH_[1], 'bone'), (CH_[2], 'web'), (CH_[3], 'claw')]); w = tw('two', 159); a = label(a, '24 HOURS', t, tw('one', 156), 960, 110) if t < w else label(a, '2 WEEKS', t, w, 960, 110); return grade(a, t, shake=8 * hits(t, CH_))


def D07(t, u): return grade(np.clip(arr(compose('beds', M((500, 640, 1.4), (1400, 640, 1.4), u), [])) * NIGHT * 1.15, 0, 255), t)      # most do not live through it
NAR = tw('aggressive', 167)


def D08(t, u): return grade(eyev(t, M((960, 540, 1.0), (960, 540, 1.35), u), 'wide' if t < NAR else 'narrow', col=(1.0, .92, .88)), t, shake=4 * pulse(t, NAR, NAR + .2))
def D09(t, u): return grade(shapev(t, M((1240, 460, 1.6), (1220, 360, 2.3), u), 'split', rot=1.5 * math.sin(t * 9)), t)                   # like rabies
REM = ev('hit', tw('Remember', 174))


def D10(t, u): return bigwords(t, REM, 'REMEMBER THIS ONE.', size=130) if t >= REM - .05 else grade(bodyv(t, M((960, 540, 1.1), (960, 480, 1.3), u), red=(0, 1)), t)
DR = tw('stop', 178)


def D11(t, u):                                                          # the red drains out of the figure
    k = ease(ramp(t, DR, tw('stops', 181) + .3)); return grade(bodyv(t, M((960, 540, 1.0), (960, 440, 1.4), u), red=(k, 1)), t)


CG5 = cough_at(tw('still', 185), tw('gets', 186), tw('disease', 186.5) + .1)


def D12(t, u):                                                          # but everyone they infect gets the full disease
    s = t >= tw('infect', 184) + .2; return grade(arr(compose('crowd', M((960, 700, 1.7), (960, 620, 1.05), u), [P('coughs' if s else 'many', dy=8 * hits(t, CG5)), P('clean'), mist_fn(t, tw('infect', 184), 960, 520, 0, 760, 220, 5, 7, 5)])), t)


# ================================================================ 4 FIVE PEOPLE
def hallv(t, cam, pcs=(), amb=.7, spot=None): return np.clip(lightmul(arr(compose('hall', cam, pp(['n%d' % i for i in range(1, 6)] + list(pcs)))), [(spot, 540, 210, .95)] if spot else [(960, 460, 800, .55)], cam, amb=.24 if spot else amb), 0, 255)
FV = [ev('step', tw('five', 193) - .3 + i * .16) for i in range(5)]


def E01(t, u): k = ease(ramp(t, FV[0], FV[0] + .5)); return grade(hallv(t, M((960, 560, 1.0), (960, 520, 1.08), u), [P('five', dy=60 * (1 - k), alpha=k)]), t)
LOCK = ev('slam', tw('locked', 198))


def E02(t, u): return grade(hallv(t, M((960, 560, 1.05), (500, 580, 1.35), u), [P('wet1', alpha=ramp(t, LOCK, LOCK + 1))], spot=192), t, shake=6 * pulse(t, LOCK, LOCK + .2))      # number one, locked in a room
def E03(t, u): return grade(cellv(t, M((960, 560, 1.0), (960, 520, 1.25), u), [P('afraid', dy=bob(t, 4))], level=lerp(900, 430, u / CUR_D)), t)                         # the room slowly fills
def E04(t, u): return grade(cellv(t, M((960, 520, 1.3), (960, 430, 1.9), u), [P('gill', dy=-70 + bob(t, 14))], level=-300, fx=[bubbles_fn(960, 385, t, 0, 24, 70, seed=6)]), t)     # he grew gills
SON = [ev('sonar', tw('see', 212) + i * .75) for i in range(4)]


def E05(t, u):                                                          # fins; no eyes; he sees with sound
    x = 90 * math.sin(step(t, 12) * .8); r = 5 * math.sin(step(t, 12) * .8 + 1)
    def rings(cv, cam):
        for s0 in SON:
            q = t - s0
            if 0 <= q < 1.5: [dell(cv, cam, 960 + x, 400, 60 + 620 * q - j * 40, 60 + 620 * q - j * 40, None, outline=(150, 226, 236, int(220 * (1 - q / 1.5))), w=6) for j in range(2) if 60 + 620 * q - j * 40 > 0]
    return grade(cellv(t, M((960, 560, 1.15), (960, 500, 1.35), u), [P('fins', dx=x, dy=-5 + bob(t, 16), rot=r, pivot=(960, 500))], level=-300, fx=[bubbles_fn(960 + x, 360, t, 0, 12, 40, seed=7), fn(rings)]), t)


DRN = ev('drain', S_('c4p4')); OUTL = ev('lamp_out', E_('c4p4') + .2)


def E06(t, u):                                                          # they drained the room. the light goes off
    lv = lerp(-100, 1000, ease(ramp(t, DRN - .1, DRN + 1.15))); y = max(-60, min(0, lv - 700)); pc = [P('fins', dy=-60 + max(0, lv + 100) * .12, alpha=1 - ramp(lv, 300, 480)), P('shape', alpha=ramp(lv, 380, 560))]
    a = cellv(t, M((960, 540, 1.0), (960, 640, 1.25), u), pc, level=lv if lv < 960 else None); return grade(a * (1 if t < OUTL else .06), t)


def E07(t, u): return grade(cellv(t, M((960, 540, 1.0), (1140, 480, 1.4), u), ['fight1' if int(step(t, 4) * 4) % 3 else 'fight2'], level=lerp(760, 200, ease(u / CUR_D)), fx=[]), t) if t >= tw('But', 220.5) - .1 else grade(hallv(t, (738, 560, 1.3), spot=576), t)
PNC = [ev('punch', x) for x in (tw('tried', 225), tw('punch', 226), tw('way', 226.5), tw('steel', 227))]


def doorv(t, cam, n, inside=True, lv=0.0, lit=1.0):
    k = hits(t, PNC, .1); a = arr(compose('door', cam, ([P('inside', dy=4 * math.sin(t * 5))] if inside else []) + [P('dent%d' % i) for i in range(n)])); return np.clip(lightmul(a, [(960, 420, 560, .8 * lit)], cam, amb=.35), 0, 255), k


def E08(t, u): a, k = doorv(t, M((960, 540, 1.0), (960, 560, 1.4), u), sum(t >= x for x in PNC)); return grade(a, t, shake=16 * k)      # he tried to punch through a steel door
def E09(t, u): a, k = doorv(t, M((960, 500, 1.4), (960, 360, 2.2), u), 4, inside=False, lit=lerp(1, .3, u / CUR_D)); return grade(a, t)   # he drowned


N1, N2, N3 = tw('Same', 234), tw('two', 235.5), tw('Interesting', 237); ev('write', N1); ev('write', N2); ev('write', N3)


def E10(t, u):
    a = filev(M((960, 540, 1.1), (960, 540, 1.35), u), [P('note'), write_fn(610, 380, 'Same situation,', ramp(t, N1, N1 + 1.0), 54), write_fn(610, 470, 'two different responses.', ramp(t, N2, N2 + 1.3), 54), write_fn(610, 650, 'Interesting.', ramp(t, N3, N3 + .8), 64, (150, 30, 30))]); return grade(a, t)


def E11(t, u): return grade(cellv(t, M((960, 560, 1.1), (960, 380, 2.0), u), ['eng'], level=lerp(760, 640, u / CUR_D)), t)               # number three, very still
ORGP = tw('chamber', 248)


def organv(t, cam, sw=1.0, extra=()):
    im, off = load('file')[1]['organ']
    def f(cv, cam_):
        if sw <= 1.001: return
        q = 2; bx = (int((900) * 2 - off[0]), int(195 * 2 - off[1]), int(1330 * 2 - off[0]), int(790 * 2 - off[1])); cr = im.crop(bx); m = Image.new('L', cr.size, 0); ImageDraw.Draw(m).ellipse((40, 240, cr.width - 20, cr.height - 2), fill=255); m = m.filter(ImageFilter.GaussianBlur(12)); cr.putalpha(m); draw(cv, cr, (900 * 2, 195 * 2), P('organ', s=sw, pivot=(1115, 560)), clamp(cam_))
    return filev(cam, [P('organ'), fn(f)] + list(extra))


def E12(t, u): k = ramp(t, tw('swelling', 253) - 1.0, tw('swelling', 253) + .8); return grade(organv(t, M((820, 520, 1.1), (1080, 540, 1.55), u), 1 + .12 * k + .015 * math.sin(t * 7) * k), t)
SHOT_ = ev('shot', tw('wait', 259) + .35)


def E13(t, u):                                                          # somebody understood. the guards did not wait
    b = tw('understood', 256); a = cellv(t, M((960, 620, 1.0), (1000, 560, 1.2), u), ['eng_big'], level=640, after=[P('frame'), P('guards'), P('guard_b', dx=60 * ease(ramp(t, b, b + .5)))]); return grade(flash(a, t, [SHOT_], .3) * (1 if t < SHOT_ + .1 else .25), t, shake=12 * pulse(t, SHOT_, SHOT_ + .12))


LB = [ev('stamp', tw('explosive', 262)), ev('stamp', tw('gas', 263))]


def E14(t, u):                                                          # acetylene. oxygen. he was turning into a bomb
    ex = [P(n, s=lerp(1.5, 1, slam(t, x)), alpha=slam(t, x), pivot=(1120, 829)) for n, x in (('l_ac', LB[0]), ('l_ox', LB[1])) if t < tw('bomb', 266)]; a = organv(t, M((1060, 560, 1.4), (1100, 600, 1.75), u), 1.12 + .03 * math.sin(t * 9), ex); return grade(label(a, 'A BOMB.', t, tw('bomb', 266), 900, 150, (240, 60, 44)), t, shake=5 * hits(t, LB))


TR = [ev('step', x) for x in (tw('One', 268), tw('One', 270), tw('One', 271.5))]


def threev(t, cam, ks, dim=(1, 1, 1)):
    pc = [P(n, set_='cell', dx=dx, dy=dy, alpha=k, s=s, pivot=(960, 1000)) for (n, dx, dy, s), k in zip((('fins', -600, 0, .9), ('fight1', -170, 20, 1.0), ('eng_big', 600, 20, 1.0)), ks) if k > 0]; return np.clip(lightmul(arr(compose('crowd', cam, pc)), [(x, 560, 260, 1.0 * k) for x, k in zip((360, 960, 1560), ks)], cam, amb=.3), 0, 255)


def E15(t, u): return grade(threev(t, M((960, 560, 1.0), (960, 540, 1.08), u), [slam(t, x) for x in TR]), t)   # its own way out


# ================================================================ 5 THE BOX
def cotv(t, cam, man=1.0, wings=0.0, amb=.85):
    def hands_(cv, cam_): a = -math.pi / 2 + t * .5; b = a / 12 + 1; dline(cv, cam_, [(1560, 240), (1560 + 62 * math.cos(math.floor(t) * .1047 * 6), 240 + 62 * math.sin(math.floor(t) * .1047 * 6))], (190, 40, 36), 4); dline(cv, cam_, [(1560, 240), (1560 + 40 * math.cos(b), 240 + 40 * math.sin(b))], (30, 30, 32), 7)
    pc = [fn(hands_)] + ([P('wings', alpha=wings, s=.9 + .1 * wings, pivot=(960, 440))] if wings > 0 else []) + ([P('man', alpha=man)] if man else []); return np.clip(arr(compose('cot', cam, pc)) * amb, 0, 255)


def F01(t, u): k = .5 + .5 * math.sin(t * 2.4 - 1); return grade(cotv(t, M((960, 540, 1.0), (960, 480, 1.3), u), 1, ramp(t, tw('growing', 282), tw('wings', 282) + .3) * (.45 + .55 * k)), t)     # number four thought about wings
def F02(t, u): d = tw('died', 288); return grade(cotv(t, M((960, 560, 1.25), (960, 620, 1.05), u), 1 - ramp(t, d, d + .4), .5 * (1 - ramp(u, 0, .5)), lerp(.85, .5, u / CUR_D)), t)        # nothing grew
def F03(t, u): return grade(shaftv(t, M((960, 300, 1.7), (960, 600, 1.15), u), 'rest'), t)
DEP = tw('three', 297)


def F04(t, u): a = shaftv(t, M((960, 640, 1.7), (960, 560, 1.0), u), 'five'); return grade(capped(a, '300 M TO THE BOTTOM', t, DEP, size=52, t1=tw('timer', 300)), t)
def cd(t, end, n): s = max(0, math.ceil(n - (n - 0) * 0 - 0 - 0)) if False else max(0, int(math.ceil(end - t))); return '00:%02d' % s
TK = [ev('tick', 302.5 + i) for i in range(4)]


def F05(t, u): return grade(shaftv(t, M((960, 820, 2.0), (960, 900, 3.2), u), 'five', tm='00:%02d' % (30 - int(u)), sw=.4), t)           # at zero, the box would drop
GRW = ev('tentacle', tw('tentacle', 309))


def F06(t, u):                                                          # a thin tentacle grows out of his wrist and through the air hole
    k = ease(ramp(t, GRW - .3, tw('hole', 311) + .3)); lump = pulse(t, tw('wings', 307), GRW)
    def f(cv, cam):
        if lump > 0 and k <= 0: dell(cv, cam, 760, 512, 34 * lump + 4, 16 * lump + 3, (214, 160, 128))
        if k <= 0: return
        K = [(760, 508), (830, 330), (1010, 250), (1190, 330), (1330, 372), (1440, 330), (1580, 230), (1760, 120)]; tt = step(t, 12); pts = []
        n = 60
        for i in range(int(n * k) + 2):
            u_ = min(i / n, 1) * (len(K) - 1); j = min(int(u_), len(K) - 2); v = u_ - j; g = lambda q: K[max(0, min(len(K) - 1, q))]; p0, p1, p2, p3 = g(j - 1), g(j), g(j + 1), g(j + 2); pts.append(tuple(.5 * (2 * p1[c] + (p2[c] - p0[c]) * v + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * v * v + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * v ** 3) + 6 * math.sin(tt * 4 + i * .3) * (i / n) * (abs(p1[0] - 1400) > 60) for c in (0, 1)))
        N = len(pts)
        for col, ex in (((40, 24, 24), 5), ((226, 196, 180), 0)):
            for i in range(N - 1): w = 13 - 8 * i / n + ex; dline(cv, cam, [pts[i], pts[i + 1]], col, w * 1.5); dell(cv, cam, *pts[i + 1], w * .75, w * .75, col)
        dell(cv, cam, 760, 510, 24, 11, (150, 90, 80))
    a = lightmul(arr(compose('wrist', M((820, 540, 1.1), (1130, 420, 1.35), u), [P('arm', dy=2 * math.sin(t * 13) * (k > 0)), P('wall'), P('hole'), fn(f)])), [(900, 480, 560, .9)], CAM0, amb=.42); return grade(np.clip(a, 0, 255), t)


SP0, SP1 = tw('spun', 312), tw('cable', 317); ev('silk', SP0)


def F07(t, u): k = ramp(t, SP0 - .1, SP1 + .4); return grade(shaftv(t, M((1000, 420, 1.7), (960, 420, 1.35), u), 'reach', th=max(.01, k), tm='00:12', sw=lerp(1, .15, k)), t)      # he ties the box to the cable
def F08(t, u): return grade(shaftv(t, M((960, 560, 1.4), (955, 580, 2.6), u), 'rest', th=1, tm=cd(t, tw('bomb', 330), 0), sw=.1), t)          # it had looked at the problem, and solved it
ZER = ev('explosion', E_('c5p7') + .05); [ev('beep', ZER - i) for i in (1, 2, 3, 4, 5)]


def F09(t, u):                                                          # it was for a bomb
    a = shaftv(t, M((960, 820, 2.2), (960, 930, 4.2), u), 'rest', th=1, tm=cd(t, ZER, 0), sw=.05); return grade(xfade(a, WHITE, 1.0) if t >= ZER else a, t, vig=.2 if t >= ZER else .75)


# ================================================================ 6 FORTY-EIGHT HOURS
OUR = ev('stamp', tw('our', 336))


def G01(t, u): a, sh = sheetv(t, M((960, 540, 1.0), (960, 560, 1.12), u), 'blank', stamps=[('st_ours', OUR, (960, 560))]); return grade(a * lerp(.95, .6, ramp(u, 1, CUR_D)), t, shake=8 * sh)
RL = ['1. SHUT EVERY DOOR.', '2. START THE 48-HOUR CLOCK.', '3. NOBODY WITH SYMPTOMS LEAVES.', '4. AT ZERO, USE THE BOMB.', '5. NOBODY IS EVACUATED.']


def G02(t, u): return grade(filev(M((960, 480, 1.15), (960, 540, 1.3), u), [P('rules')] + [write_fn(590, 330 + i * 90, s, ramp(t, 338.5 + i * .5, 339.1 + i * .5), 40, (40, 36, 34), FCB) for i, s in enumerate(RL)]) * .92, t)
DROP = tw('drops', 343); SMA = ev('glass', DROP + .62)


def G03(t, u):                                                          # somebody drops a glass
    q = ramp(t, DROP, SMA); g = [P('glass', dy=360 * q * q, rot=140 * q, pivot=(1052, 600))] if t < SMA else ['shards']; return grade(labv(t, M((960, 600, 1.1), (1020, 660, 1.45), u), ['tech' if t < DROP + .25 else 'tech_af'] + g), t, shake=6 * pulse(t, SMA, SMA + .12))


SL2 = [ev('slam', tw('sealed', 346)), ev('alarm', tw('with', 346.8))]; CK = ev('clock', tw('clock', 349))


def G04(t, u):                                                          # sealed; thirty people; the clock starts
    a = labv(t, M((1100, 560, 1.3), (960, 580, 1.0), u), ['others'], red=ramp(t, SL2[0], SL2[0] + .2)); return grade(clockbox(a, hms(48 * 3600 - max(0, t - CK - .3)), t, 960, 950, 130, k=slam(t, CK)), t, shake=9 * pulse(t, SL2[0], SL2[0] + .2))


def G05(t, u): a = labv(t, M((960, 600, 1.1), (960, 640, 1.9), u), ['nora'], red=.35, dark=.35); return grade(capped(a, 'NORA, NURSE', t, tw('Nora', 352), size=52), t)
def G06(t, u): return grade(closev(t, M((960, 520, 1.1), (960, 480, 1.4), u), 'n_rub', (1.05, .86, .84), rot=.8 * math.sin(step(t, 8) * 9)), t)     # her eyes begin to itch
def G07(t, u): return grade(closev(t, M((960, 500, 1.3), (960, 480, 1.7), u), 'n_tired', (1.05, .86, .84), dy=bob(t, 3)), t)                    # it's only dust


def G08(t, u):                                                          # the voice from the speaker
    v = abs(math.sin(t * 21)) * abs(math.sin(t * 6.3))
    def rings(cv, cam): [dell(cv, cam, 820, 165, r + 6 * v, r + 6 * v, None, outline=(236, 90, 70, int(170 * v)), w=3) for r in (60, 84, 108)]
    return grade(labv(t, M((860, 260, 1.7), (820, 180, 3.0), u), ['nora'], red=.6, fx=[fn(rings)]), t)


SCR_ = ev('scream', tw('change', 373.6) + .1)


def G09(t, u): a = labv(t, M((960, 600, 1.0), (560, 520, 1.6), u), ['others'], red=.7); return grade(clockbox(a, hms(31 * 3600 - u), t, 960, 950, 120), t)      # everybody is afraid
def G10(t, u): k = ramp(t, tw('start', 373), SCR_); return grade(shapev(t, M((1240, 560, 1.1), (1240, 460, 1.7), u), 'split', rot=2 * math.sin(t * 17) * k, dy=20 * (1 - k)), t, shake=5 * k)   # they start to change
SCT = [ev('claw', x) for x in (tw('claws', 376), tw('door', 377))]


def G11(t, u):                                                          # claws, for the door
    k = hits(t, SCT, .2)
    def marks(cv, cam): n = sum(t >= x for x in SCT); [dline(cv, cam, [(1560 + j * 90 + q * 22, 520 + j * 30), (1500 + j * 90 + q * 22, 690 + j * 30)], (222, 226, 230), 6) for j in range(n) for q in range(4)]
    return grade(shapev(t, M((1200, 560, 1.1), (1420, 540, 1.6), u), 'claws', dx=60 * k, rot=4 * k, fx=[fn(marks)]), t, shake=6 * k)


def G12(t, u):
    k = ease(ramp(u, .5, CUR_D))
    def thin(cv, cam):                                                    # what has passed the vent is gone
        im, off = load('lab')[1]['thin']; dy = lerp(70, -560, k); top = int(max(0, (165 - dy) * 2 - off[1]))
        if top < im.height - 4: draw(cv, im.crop((0, top, im.width, im.height)), (off[0] + 6 * math.sin(t * 7), off[1] + top), P('thin', dy=dy), clamp(cam))
    return grade(shapev(t, M((1100, 600, 1.1), (1100, 330, 1.7), u), 'thin', k=0, fx=[fn(thin)]), t)       # thin enough for the vent
FL = [ev('shot', x) for x in (tw('stop', 383), tw('them', 383), tw('one', 383.8), tw('one', 384.2) + .1)]


def G13(t, u):                                                          # the soldiers stop them, one by one
    f = max([1 - ramp(t, x, x + .16) if t >= x else 0 for x in FL] + [0]); cam = M((1300, 600, 1.1), (1200, 580, 1.35), u); a = labv(t, cam, ['suits'], red=.8); return grade(np.clip(a + f * 150 * np.exp(-((XX - 300) ** 2 + (YY - 600) ** 2) / 600000)[..., None], 0, 255), t, shake=6 * f)


def G14(t, u):                                                          # that is easy. you can see them
    cam = M((1150, 560, 1.1), (1150, 470, 1.5), u); return grade(xfade(shapev(t, cam, 'claws'), labv(t, cam, [], dark=1.0), ramp(u, CUR_D * .55, CUR_D * .8)), t)


def G15(t, u): b = 10 * pulse(t, MUF, MUF + .15); return grade(closev(t, M((960, 540, 1.1), (960, 500, 1.4), u), 'n_hush', (.82, .84, 1.0), amb=.4, dy=b), t)
MUF = ev('cough_muffled', tw('fight', 390) + .45)
def G16(t, u): return grade(closev(t, M((1040, 640, 1.2), (1390, 740, 2.0), u), 'n_tired', (.85, .85, .98), amb=.5, extra=[P('photo', dy=30 * (1 - ease(ramp(u, 0, .4))))]), t)     # she wants one thing
def G17(t, u): return grade(closev(t, M((960, 500, 1.6), (960, 480, 2.0), u), 'n_tired', (.85, .86, 1.0), amb=.45, dy=bob(t, 3)), t)              # I just want to go home
LST = ev('stop', tw('want', 400.4))


def G18(t, u): return grade(eyev(t, M((960, 540, 1.15), (960, 540, 2.3), u), 'wide', k=ramp(u, .1, .8), look=ease(ramp(t, LST + .1, LST + 1.1)), still=LST, col=(.88, .88, 1.0), a=235, n=13), t)     # the threads stop, and turn


# ================================================================ 7 THE HEALTHY ONE
WK = tw('wakes', 406)


def wardv(t, cam, pcs, fx=(), amb=.92): return np.clip(lightmul(arr(compose('ward', cam, pp(list(pcs)) + list(fx))), [(1100, 520, 760, .35)], cam, amb=amb * .8) * np.array([1.06, 1.0, .92], np.float32), 0, 255)
def H01(t, u): return grade(wardv(t, M((960, 540, 1.0), (760, 520, 1.8), u), ['asleep' if t < WK + .15 else 'awake']), t)                     # her cold is gone
def H02(t, u): return grade(wardv(t, M((900, 540, 1.1), (860, 480, 1.6), u), ['awake', P('s2', dx=110), P('s1', dx=130)], [beam(1030, 545, 740, 480, 80, .4)]), t)   # they check her eyes, her lungs
VB = [ev('clink', tw('take', 413)), ev('clink', tw('twice', 414))]


def H03(t, u): return grade(wardv(t, M((960, 560, 1.3), (985, 560, 1.6), u), ['vials']), t)
CLN = ev('stamp', tw('clean', 416.7))


def H04(t, u):                                                          # she's clean
    cv = img(closev(t, M((960, 500, 1.2), (960, 490, 1.35), u), 'n_clean', (1.0, .99, .97), amb=.56)).convert('RGBA'); stamp_on(cv, 'st_clean', t, CLN, (960, 560), (960, 540, 1.0), dy_=300); return grade(arr(cv), t, shake=8 * pulse(t, CLN, CLN + .2))


CST = ev('clock_stop', tw('stops', 421))


def H05(t, u):                                                          # the clock stops with two hours left
    a = labv(t, M((960, 600, 1.0), (960, 560, 1.2), u), ['suits'], dark=.8); s = 2 * 3600 + 14 * 60 + max(0, math.ceil(CST - t)); return grade(clockbox(a, hms(s), t, 960, 540, 190, on=t < CST or int((t - CST) * 2.5) % 2 == 0 or t > CST + 2, k=ramp(u, 0, .3)), t)


CRX = [ev('pen', 427.3 + i * .05) for i in range(1)]


def H06(t, u):                                                          # they watch her for a month
    def x_(cv, cam):
        for i in range(min(28, int(max(0, t - 427.2) * 19))): x = 645 + (i % 7) * 106; y = 385 + (i // 7) * 116; dline(cv, cam, [(x - 30, y - 30), (x + 30, y + 30)], (190, 30, 30), 8); dline(cv, cam, [(x + 30, y - 30), (x - 30, y + 30)], (190, 30, 30), 8)
    return grade(filev(M((960, 540, 1.05), (960, 560, 1.2), u), [P('month'), fn(x_)]), t)


def H07(t, u): return grade(wardv(t, M((960, 540, 1.0), (980, 500, 1.35), u), ['wave' if int(step(t, 4) * 4) % 2 else 'wave2', P('frame', set_='zero', depth=1.2)]), t)       # she never coughs once
RUN = tw('let', 431); HUG = ev('hug', tw('home', 431.8) + .45); ev('door', RUN - .2)


def H08(t, u):                                                          # so they let her go home
    q = ease(ramp(t, RUN, HUG)); 
    pc = ['hug'] if t >= HUG else ['nora', P('girl', alpha=1) if q < .3 else P('girl2', dx=lerp(120, -60, (q - .3) / .7), dy=-18 * abs(math.sin(t * 13)))]; return grade(arr(compose('home', M((960, 560, 1.0), (940, 600, 1.35), u), pp(pc))) * .96, t)


def H09(t, u): return grade(threev(t, M((760, 560, 1.15), (1160, 560, 1.15), u), [1, .25, 1]), t)          # now think about the prisoners
def H10(t, u): return grade(xfade(arr(compose('home', M((930, 560, 1.7), (921, 452, 4.6), u), ['hug'] and [P('hug')])), BLACK, .28 * ramp(u, 1, CUR_D)), t)   # somebody who only needs to walk out of the door
def H11(t, u): return grade(eyev(t, M((960, 540, 1.2), (960, 540, 2.6), u), 'calm', k=ramp(u, .5, 1.0), look=ramp(u, 1.6, 2.6), a=255, n=7, reach=ease(ramp(u, .4, 2.2))), t)               # it would make her look healthy


CL1, GL1, BU1 = tw('Claws', 455), tw('Gills', 456.8), tw('But', 459); ev('shot', tw('shot', 455.8)); ev('drain', tw('drained', 457))


def H12(t, u): return grade(rowv(t, M((960, 560, 1.0), (960, 540, 1.12), u), 'nora'), t)                      # that is why nobody is allowed to leave
def H13(t, u): s = tw('shot', 455.8); return grade(flash(shapev(t, M((1200, 520, 1.1), (1250, 500, 1.3), u), 'claws', dx=20 * math.sin(t * 3)), t, [s], .3) * (1 if t < s + .15 else .3), t)
def H14(t, u): lv = lerp(150, 940, ease(ramp(t, tw('can', 457), tw('drained', 457) + .8))); return grade(cellv(t, M((960, 540, 1.05), (960, 560, 1.15), u), [P('gill', dy=-50 * (1 - ramp(lv, 300, 900)))], level=lv), t)
def H15(t, u): return grade(rowv(t, M((900, 520, 1.15), (841, 420, 3.0), u), 'nora', dy=0), t)                  # a clean test, and a normal face
SNZ = ev('sneeze', tw('cold', 469) + .45)


def tablev(t, cam, pcs): return np.clip(lightmul(arr(compose('table', cam, pp(list(pcs) + ['table']))), [(1200, 440, 900, .4)], cam, amb=.7) * WARM, 0, 255)
def H16(t, u): return grade(tablev(t, M((960, 560, 1.0), (900, 680, 1.4), u), [P('nora', dx=150), 'girl' if t < tw('girl', 468) else 'girl_rub']), t, shake=2 * pulse(t, SNZ, SNZ + .1))        # the little girl has a cold
def H17(t, u): return grade(closev(t, M((960, 520, 1.15), (960, 490, 1.4), u), 'g_rub' if u < 1.4 else 'g_sick', (1.02, .97, .9), amb=.56), t)    # Mama? my eyes are itchy
def H18(t, u): return grade(tablev(t, M((960, 640, 1.3), (980, 620, 1.65), u), ['girl', P('nora_t', dy=-48)]), t)       # it's only dust, sweetheart
def H19(t, u): return grade(xfade(closev(t, M((960, 500, 1.3), (960, 470, 2.2), u), 'n_smile', (1.03, .97, .88), amb=.5), BLACK, ramp(t, E_('c7n1') + .5, E_('c7n1') + 2.2)), t)     # she has been smiling the whole time


# ================================================================ END
def I01(t, u): return grade(xfade(BLACK, frozenv(t, M((960, 540, 1.0), (960, 640, 1.8), u)), ramp(u, 0, .9)), t)
L1, L2, L3 = tw('stop', 490), tw('still', 492), tw('nobody', 496)


def I02(t, u):
    a = dishv(t, M((960, 540, 1.0), (960, 540, 1.2), u), reach=.8, still=481.0, amb=.35); a = capped(a, '1. THEY STOP BLEEDING.', t, L1, y=880, size=48); return grade(capped(a, '2. THEY STILL SPREAD IT.', t, L2, y=970, size=48), t)


SG2 = [ev('slam', tw('outbreak', 495) + i * .3) for i in range(7)]; NOB = ev('stamp', tw('nobody', 496) + .1)


def I03(t, u):
    return grade(label(sitev(t, M((960, 540, 1.05), (960, 540, 1.3), u), SG2, red=.6), 'NOBODY IS EVACUATED.', t, NOB, 540, 130, (240, 60, 44)), t, shake=5 * hits(t, SG2))


def I04(t, u): return grade(xfade(dishv(t, M((960, 540, 1.3), (960, 520, 2.6), u), reach=1.0, look=ease(ramp(u, .1, 1.1)), still=501.0), BLACK, ramp(t, E_('c8p2') + .4, E_('c8p2') + 1.2)), t)     # now you know why


RULE_T = ev('stamp', E_('c8p2') + 1.7); R1, R2 = 'RULE 016', 'NEVER CORNER IT.'


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k: text(cv, CAM0, 960, 480, R1, 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k); text(cv, CAM0, 960, 610, R2, 78, (236, 230, 216), FI, alpha=ramp(t, RULE_T + .9, RULE_T + 1.2))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


TAIL_T = S_('c9p1') - 0.6; ev('sneeze_far', E_('c9p1') + 6.0)


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, TAIL_T + 0.1, TAIL_T + 1.1))
    text(cv, CAM0, 960, lerp(480, 930, k), R1, lerp(120, 44, k), (220, 36, 36), FI); text(cv, CAM0, 960, lerp(610, 980, k), R2, lerp(78, 30, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
_t = lambda x: round(x, 2)
s_ = lambda n, d=0.1: _t(S_(n) - d)
w_ = lambda w, a, d=0.1: _t(tw(w, a) - d)
SHOTS = [(0.0, 'A01'), (w_('But', 3), 'A02'), (s_('c0p2'), 'A03'), (s_('c0p3'), 'A04'), (w_('But', 12.5), 'A05'), (w_('rebuilds', 14, .2), 'A06'), (s_('c0p4'), 'A07'), (w_('Then', 20), 'A08'), (w_('with', 22), 'A09'), (w_('Even', 24.5), 'A10'), (s_('c0p5'), 'A11'), (w_('This', 31, .3), 'A12'), (_t(T_CH1), 'CH1'),
         (s_('c1p1', 0), 'B01'), (s_('c1p2'), 'B02'), (w_('But', 46), 'B03'), (s_('c1p3'), 'B04'), (s_('c1p4'), 'B05'), (s_('c1p5'), 'B06'), (s_('c1p6'), 'B07'), (w_('They', 66), 'B08'), (w_('Of', 68.5), 'B09'), (s_('c1p7'), 'B10'), (s_('c1p8', .15), 'B11'), (_t(T_CH2), 'CH2'),
         (s_('c2p1', 0), 'C01'), (s_('c2p2'), 'C02'), (w_('The', 93.5), 'C03'), (s_('c2p3', .15), 'C04'), (s_('c2p4'), 'C05'), (w_('Itchy', 102), 'C06'), (s_('c2p5'), 'C07'), (w_('Just', 109.8), 'C08'), (w_('On', 115.3), 'C09'), (s_('c2p7'), 'C10'), (s_('c2p8'), 'C11'), (w_('It', 133.5), 'C12'), (_t(T_CH3), 'CH3'),
         (s_('c3p1', 0), 'D01'), (w_('SCP-016', 143.5), 'D02'), (w_('It', 148.4), 'D03'), (s_('c3p2'), 'D04'), (w_('to', 153.6), 'D05'), (s_('c3p3'), 'D06'), (s_('c3p4'), 'D07'), (s_('c3p5'), 'D08'), (w_('Like', 169), 'D09'), (s_('c3p6'), 'D10'), (w_('The', 176.9), 'D11'), (w_('But', 183.5), 'D12'), (_t(T_CH4), 'CH4'),
         (s_('c4p1', 0), 'E01'), (s_('c4p2'), 'E02'), (w_('and', 199.5), 'E03'), (s_('c4p3'), 'E04'), (w_('His', 207.3), 'E05'), (s_('c4p4', .15), 'E06'), (s_('c4p5'), 'E07'), (w_('and', 225.3), 'E08'), (s_('c4p6', .15), 'E09'), (s_('c4p7'), 'E10'), (s_('c4p8'), 'E11'), (s_('c4p9'), 'E12'), (s_('c4p10', .15), 'E13'), (s_('c4p11', .15), 'E14'), (s_('c4p12', .15), 'E15'), (_t(T_CH5), 'CH5'),
         (s_('c5p1', 0), 'F01'), (s_('c5p2'), 'F02'), (s_('c5p3'), 'F03'), (w_('But', 295), 'F04'), (w_('They', 302.3), 'F05'), (s_('c5p4', .15), 'F06'), (w_('and', 312, 0), 'F07'), (s_('c5p6'), 'F08'), (s_('c5p7', .15), 'F09'), (_t(T_CH6 + .25), 'CH6'),
         (s_('c6p1', 0), 'G01'), (w_('The', 338.2), 'G02'), (s_('c6p2'), 'G03'), (w_('The', 345.5), 'G04'), (s_('c6p3'), 'G05'), (w_('her', 354.5), 'G06'), (s_('c6n1'), 'G07'), (s_('c6s1', .2), 'G08'), (s_('c6p4'), 'G09'), (w_('So', 372), 'G10'), (s_('c6p5'), 'G11'), (w_('One', 378), 'G12'), (s_('c6p6'), 'G13'), (w_('That', 385.4), 'G14'), (s_('c6p7'), 'G15'), (w_('She', 393.4), 'G16'), (s_('c6n2'), 'G17'), (_t(399.2), 'G18'), (_t(T_CH7 + .5), 'CH7'),
         (s_('c7p1', 0), 'H01'), (s_('c7p2'), 'H02'), (w_('They', 413.4), 'H03'), (s_('c7s1', .3), 'H04'), (s_('c7p3'), 'H05'), (s_('c7p4'), 'H06'), (w_('She', 428.7), 'H07'), (w_('So', 430.6), 'H08'), (s_('c7p5'), 'H09'), (s_('c7p6'), 'H10'), (s_('c7p7', .4), 'H11'), (s_('c7p8', .15), 'H12'), (w_('Claws', 455), 'H13'), (w_('Gills', 456.8), 'H14'), (w_('But', 459.3), 'H15'), (s_('c7p9'), 'H16'), (s_('c7g1', .15), 'H17'), (s_('c7n1', .5), 'H18'), (w_("It's", 477, .1), 'H19'),
         (_t(S_('c8p1') - .5), 'I01'), (w_('What', 487), 'I02'), (w_('and', 494.3), 'I03'), (s_('c8p2'), 'I04'), (_t(E_('c8p2') + 1.2), 'BLK'), (_t(RULE_T - 0.1), 'RULE'), (_t(TAIL_T), 'TAIL')]
assert all(a[0] < b[0] for a, b in zip(SHOTS, SHOTS[1:])), [(a, b) for a, b in zip(SHOTS, SHOTS[1:]) if a[0] >= b[0]]
TEST_END = END + 1.0
DUR = {n: (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END) - a for i, (a, n) in enumerate(SHOTS)}


def frame(t):
    global CUR_D
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn_ = SHOTS[k]; CUR_D = DUR[fn_]
    return img(globals()[fn_](t, t - a))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--events' in sys.argv: json.dump(EVENTS, open(os.path.join(HERE, '..', 'events.json'), 'w'), indent=0); print(len(EVENTS), 'events')
    elif '--list' in sys.argv:
        for a, n in SHOTS: print(f'{a:7.2f} {n} {DUR[n]:.2f}')
    elif '--sheet' in sys.argv:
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
