"""The paper animator for SCP-019 THE MONSTER POT (long-form, 16:9, 1920x1080). Pieces from sets.py; fire, frost, clock hands, steam,
sound waves, the blue plan, numbers and all light are drawn live. Engine from episodes 2 to 18.
Shots follow ../shotlist.txt; times come from the narration (voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)
    py anim.py --events        ->  ../events.json: the times of every clack, fire, scrape and stamp, for the sound mix"""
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




# ================================================================ SCP-019: helpers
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


def poly_fn(pts, rgb, a=255, blur=0):
    """a flat paper shape at world points; blur for shadows"""
    def f(cv, cam):
        if a <= 0: return
        c = clamp(cam); lay = Image.new('RGBA', (W, H), tuple(rgb) + (0,)); ImageDraw.Draw(lay).polygon([to_screen(x, y, c) for x, y in pts], fill=tuple(int(v) for v in rgb) + (int(a),)); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * c[2])) if blur else lay)
    return fn(f)


# ================================================================ SCP-019: things drawn live
INK = (40, 36, 34); PLW = (226, 238, 250); PLR = (255, 96, 86); GRK = 'C:/Windows/Fonts/segoeuib.ttf'; WARMT = (255, 236, 206)
NITE = (.56, .64, .9); COLD = (.9, .97, 1.08)


def lay_line(cv, pts, rgb, w, a):
    if len(pts) < 2 or a <= 0: return
    l = Image.new('RGBA', (W, H), tuple(rgb) + (0,)); ImageDraw.Draw(l).line(pts, fill=tuple(rgb) + (int(a),), width=max(1, int(w)), joint='curve'); cv.alpha_composite(l)


def seg_fn(pts, k=1.0, rgb=PLW, w=7):
    """a drawn line, k of it finished"""
    def f(cv, cam):
        if k <= 0: return
        L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L) * min(1, k); out = [pts[0]]
        for (a, b), l in zip(zip(pts, pts[1:]), L):
            if tot <= 0: break
            q = min(1, tot / max(l, 1e-6)); out.append((lerp(a[0], b[0], q), lerp(a[1], b[1], q))); tot -= l
        dline(cv, cam, out, rgb, w)
    return fn(f)


def rectp(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
def lt(x, y, s, size, col=PLW, font=FI, alpha=1.0, anchor='mm'): return live_text(x, y, s, size, col, font, anchor, alpha)
def ul(t, x0, x1, y, t0, d=.5): return seg_fn([(x0, y), (lerp(x0, x1, .5), y + 4), (x1, y - 3)], ramp(t, t0, t0 + d), (206, 36, 34), 7)


def tag(a, s, t, t0, col=WARMT):
    k = slam(t, t0, .12)
    if k <= 0: return a
    cv = img(a).convert('RGBA'); f = ImageFont.truetype(FI, 120); w = f.getlength(s); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((90, 70, 150 + w, 230), fill=(10, 8, 8, int(190 * k))); cv.alpha_composite(lay); text(cv, CAM0, 120 + w / 2, 147, s, 120 * lerp(1.35, 1, k), col, FI, alpha=k); return arr(cv)


def C(nm, x, y, s=1.0, a=1.0, flip=False, rot=0.0): return P(nm, set_='crea', dx=x - 960, dy=y - 900, sx=-s if flip else s, sy=s, alpha=a, pivot=(960, 900), rot=rot)
def walk(t, x, y, s=1.0, a=1.0, flip=False, f=7): i = int(t * f) % 2; return C('r%d' % i, x, y - 5 * i, s, a, flip)


def clock_fn(x, y, r, h, m, s=None, red=False):
    def f(cv, cam):
        dell(cv, cam, x + r * .05, y + r * .07, r * 1.08, r * 1.08, (20, 20, 26), 110); dell(cv, cam, x, y, r * 1.08, r * 1.08, (58, 62, 70)); dell(cv, cam, x, y, r, r, (236, 230, 214))
        for i in range(60 if r > 150 else 12):
            n = 60 if r > 150 else 12; a = i * 2 * math.pi / n; b = .84 if i % (n // 12) == 0 else .92; dline(cv, cam, [(x + math.sin(a) * r * b, y - math.cos(a) * r * b), (x + math.sin(a) * r * .97, y - math.cos(a) * r * .97)], INK, r * (.035 if b < .9 else .012))
        if r > 150: [text(cv, clamp(cam), x + math.sin(i * math.pi / 6) * r * .7, y - math.cos(i * math.pi / 6) * r * .7, str(i or 12), r * .2, INK, FI) for i in range(12)]
        a = (h % 12 + m / 60) * math.pi / 6; dline(cv, cam, [(x, y), (x + math.sin(a) * r * .5, y - math.cos(a) * r * .5)], INK, r * .075); a = m * math.pi / 30; dline(cv, cam, [(x, y), (x + math.sin(a) * r * .8, y - math.cos(a) * r * .8)], INK, r * .05)
        if s is not None: a = s * math.pi / 30; dline(cv, cam, [(x - math.sin(a) * r * .15, y + math.cos(a) * r * .15), (x + math.sin(a) * r * .88, y - math.cos(a) * r * .88)], (206, 40, 36), r * .02)
        dell(cv, cam, x, y, r * .06, r * .06, (206, 40, 36))
    return fn(f)


def clockv(t, h, tc, cam=(960, 540, 1.0), pcs=()):
    """the wall clock close: one minute to h, and the big hand drops on the hour at tc"""
    k = ramp(t, tc - .05, tc + .03); m = 59 + k; jig = .5 * math.sin(t * 60) * (1 - ramp(t, tc, tc + .35)) * (t > tc); hh = (h - 1) % 12
    a = arr(compose('clockw', cam, [clock_fn(960, 540, 400, hh, m + jig, int((t - tc) % 60))] + list(pcs))); return lightmul(a * np.array(COLD, np.float32), [(960, 500, 620, .95)], cam, .3)


def fire_fn(t, k, x0=-60, x1=1980, y=1100, h=900, n=26, seed=3):
    """flames from the floor up; k 0..1"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); tt = step(t, 16); g = np.random.default_rng(seed); lay = Image.new('RGBA', (W, H), (255, 120, 30, 0)); d = ImageDraw.Draw(lay)
        for q, (col, a, hk) in enumerate((((206, 52, 24), 200, 1.0), ((244, 120, 32), 215, .78), ((255, 190, 70), 225, .52), ((255, 242, 190), 220, .28))):
            for i in range(n):
                x = lerp(x0, x1, (i + g.random()) / n); w = (x1 - x0) / n * g.uniform(1.0, 1.9); hh = h * hk * k * g.uniform(.55, 1.15) * (.8 + .3 * math.sin(tt * (7 + i % 5) + i * 2.3)); sw = w * .5 * math.sin(tt * 5 + i * 1.7)
                P_ = [(x - w, y), (x - w * .8, y - hh * .4), (x - w * .25 + sw * .5, y - hh * .7), (x + sw, y - hh), (x + w * .35 + sw * .4, y - hh * .6), (x + w * .8, y - hh * .35), (x + w, y)]; d.polygon([to_screen(*p, c) for p in P_], fill=col + (a,))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    return fn(f)


def frost_fn(t, n=70, seed=5, v=16, a=170):
    def f(cv, cam):
        g = np.random.default_rng(seed)
        for i in range(n): x = (g.uniform(0, 1920) + 24 * math.sin(t * .6 + i)) % 1920; y = (g.uniform(0, 1080) + t * v * g.uniform(.5, 1.6)) % 1080; r = g.uniform(1.6, 4.2); dell(cv, cam, x, y, r, r, (232, 242, 250), a)
    return fn(f)


def steam_fn(t, x, y, s=1.0, a=90):
    def f(cv, cam):
        for i in range(3):
            c = clamp(cam); pts = [to_screen(x + (i - 1) * 16 * s + math.sin(q * 5 + t * 2.4 + i * 2) * 11 * s * q, y - q * 120 * s, c) for q in np.linspace(0, 1, 14)]; lay_line(cv, pts, (236, 236, 240), 7 * s * c[2], a)
    return fn(f)


def smoke_fn(t, t0, n=14, col=(60, 60, 66), a=120):
    def f(cv, cam):
        g = np.random.default_rng(8); u = t - t0
        for i in range(n): x = g.uniform(200, 1720); y = 1000 - (u * g.uniform(60, 190) + g.uniform(0, 300)); dell(cv, cam, x + 30 * math.sin(t + i), y, g.uniform(50, 130), g.uniform(30, 80), col, max(0, a * (1 - u / 5)))
    return fn(f)


def scratch_fn(t, items, col=(226, 232, 238), w=8):
    """three claw lines at each (time, x, y, size)"""
    def f(cv, cam):
        for t0, x, y, s in items:
            k = ramp(t, t0, t0 + .12)
            if k: [dline(cv, cam, [(x + q * 34 * s, y), (x + (q * 34 - 50 * k) * s, y + 190 * s * k)], col, w * s) for q in (-1, 0, 1)]
    return fn(f)


def wave_fn(t, x0, x1, y, h, rgb=(140, 255, 190), seed=1, k=1.0, w=6, v=.0):
    """a voice as a line; the same seed is the same voice"""
    def f(cv, cam):
        c = clamp(cam); g = np.random.default_rng(seed); F = [(g.uniform(.03, .22), g.uniform(0, 6.3), g.uniform(.3, 1)) for _ in range(7)]; E_x = [(g.uniform(0, 1), g.uniform(.05, .14), g.uniform(.5, 1)) for _ in range(6)]; n = 220; pts = []
        for i in range(int(n * min(1, k))): u = i / n; x = lerp(x0, x1, u); e = sum(z * math.exp(-((u - m) / s) ** 2) for m, s, z in E_x); pts.append(to_screen(x, y + h * min(1, e) * .5 * sum(b * math.sin(i * a * 6 + p + t * v) for a, p, b in F) / 2, c))
        lay_line(cv, pts, rgb, w * c[2], 255)
    return fn(f)


def thermo_fn(t, x, y, h, v, lo=-10, hi=100, col=(214, 50, 44)):
    """a thermometer, v between lo and hi"""
    def f(cv, cam):
        dline(cv, cam, [(x, y), (x, y - h)], (240, 240, 236), 74); dell(cv, cam, x, y - h, 37, 37, (240, 240, 236)); dell(cv, cam, x, y + 20, 72, 72, (240, 240, 236)); dline(cv, cam, [(x, y), (x, y - h)], (196, 204, 210), 34); dell(cv, cam, x, y + 20, 54, 54, col); k = min(1, max(0, (v - lo) / (hi - lo))); dline(cv, cam, [(x, y), (x, y - h * k)], col, 34)
        for i in range(9): dline(cv, cam, [(x + 44, y - h * i / 8), (x + (84 if i % 2 == 0 else 66), y - h * i / 8)], (240, 240, 236), 6)
    return fn(f)


def count_fn(t, t0, n, x0, y0, x1, y1, cols, s=.3, rate=.05, a=1.0):
    """little creatures that pop in, one after another"""
    out = []; rows = math.ceil(n / cols)
    for i in range(n):
        if t >= t0 + i * rate: x = lerp(x0, x1, (i % cols + .5) / cols); y = lerp(y0, y1, (i // cols + 1) / rows); k = ramp(t, t0 + i * rate, t0 + i * rate + .1); out.append(C(('st', 'st1')[(i + int(t * 4)) % 2], x, y, s * lerp(.6, 1, k), a))
    return out


def rndg(t, pts, rgb=(30, 26, 26)):
    """small dark winged things flying out of the jar"""
    def f(cv, cam):
        g = np.random.default_rng(12); t0, n, x, y = pts; c = clamp(cam); d = ImageDraw.Draw(cv)
        for i in range(n):
            u = t - t0 - i * .05
            if u < 0 or u > 4: continue
            a = g.uniform(-2.9, -.25); v = g.uniform(260, 620); px = x + math.cos(a) * v * u + 30 * math.sin(t * 7 + i); py = y + math.sin(a) * v * u * .8; s = g.uniform(14, 40) * min(1, u * 3 + .3); fl = math.sin(t * 22 + i) * s * .8
            d.polygon([to_screen(*p, c) for p in ((px - s * 1.6, py - fl), (px - s * .5, py + s * .1), (px, py - s * .2), (px + s * .5, py + s * .1), (px + s * 1.6, py - fl), (px + s * .3, py + s * .6), (px - s * .3, py + s * .6))], fill=rgb + (255,))
    return fn(f)


# ================================================================ the views
LIP = 330                                                    # the lip of the jar in the room
def roomv(t, cam, mid=(), front=(), fire=0.0, hm=(3, 0), ladder=False, jar=(0, 0, 0), dark_=0.0, ground=None, frost=True, back=(), glowin=0.0):
    """mid: inside the jar, between the hole and the front; front: in the room. jar: dx, dy, lean in degrees"""
    jx, jy, jr = jar; jp = dict(dx=jx, dy=jy, rot=jr, pivot=(1140, 950)); md = [dict(m, dx=m['dx'] + jx, dy=m['dy'] + jy) if isinstance(m, dict) and 'dx' in m else m for m in mid]
    pcs = [clock_fn(460, 200, 92, *hm)] + list(back) + [P('jback', **jp)] + md + [P('jar', **jp)] + ([P('ladder')] if ladder else []) + list(front) + [fire_fn(t, fire)] + ([frost_fn(t)] if frost and fire < .05 else [])
    a = arr(compose('room', cam, pp(pcs))); c = clamp(cam)
    if glowin: glow(a, 960, LIP - 10, 150, (255, 226, 150), glowin, c)
    if fire > .02: q = min(1, fire); a = a * np.array([1.0 + .16 * q, 1 - .1 * q, 1 - .4 * q], np.float32); glow(a, 960, 900, 560, (255, 150, 50), .5 * min(1, fire) * flick(t), c)
    else: a = a * np.array(COLD, np.float32)
    if dark_: a = lightmul(a, [(960, 420, 420, .5)], cam, .34) if dark_ >= 1 else a * lerp3((1, 1, 1), (.42, .5, .74), dark_)
    return a


ROOMK = {}
def in_glass(room):
    """the jar room, seen through the window of the watching room"""
    im = img(room).convert('RGBA'); k = 1260 / 960
    def f(cv, cam): draw(cv, im, (0, 0), P('room', sx=k, sy=k, pivot=(0, 0), dx=330, dy=70), clamp(cam)); [poly_fn([(x, 70), (x + 120, 70), (x - 180, 779), (x - 300, 779)], (230, 240, 255), 13)['fn'](cv, cam) for x in (900, 1120)]
    return fn(f)


def watchv(t, cam, who=(), room=None, desk=('cup', 'mic'), pcs=(), chair=False, hm=(3, 0), night=.25, kw={}):
    if room is None: room = roomv(t, CAM0, hm=hm, **kw)
    cv = compose('watch', cam, pp([in_glass(room), 'frame', clock_fn(1750, 230, 92, *hm), 'chair' if chair else None] + list(who) + ['desk'] + list(desk) + list(pcs))); a = arr(cv); c = clamp(cam)
    a = lightmul(a, [(960, 420, 620, .8), (500, 700, 380, .25), (1480, 700, 380, .25)], cam, .42) if night else a; return a


def rimv(t, cam, man='b_in', beam_=True, glowin=0.0, mid=(), front=(), dy=-95, lad=True, dark_=True):
    a = arr(compose('rim', cam, pp([P('ladder') if lad else None, P('jback')] + list(mid) + [P('jar'), P(man, dy=dy + 2 * math.sin(t * 2)) if man else None] + list(front) + [beam(930, 590, 1240, 760, 150, .2) if beam_ and man else None, frost_fn(t, 60)]))); c = clamp(cam)
    if glowin: glow(a, 1180, 585, 260, (255, 224, 140), glowin, c)
    return lightmul(a, [(700, 420, 460, .75), (1180, 600, 420, .45)], cam, .36) if dark_ else a


def topv(t, cam, glowin=0.0, pcs=(), r=26, mute=1.0):
    a = arr(compose('top', cam, pp(list(pcs) + [frost_fn(t, 40)]))) * mute
    if glowin: glow(a, 960 + 3 * math.sin(t), 540, r * 3, (255, 214, 120), .75 * glowin, clamp(cam)); glow(a, 960, 540, r, (255, 246, 214), glowin * flick(t, 5), clamp(cam))
    return lightmul(a, [(960, 540, 700, .9)], cam, .3)


def penv(t, cam, cr=None, drop=0.0, lag=0): i = int(t * 2) % 2; return arr(compose('pen', cam, pp([P('bowl'), cr] + [P('ch%d%d' % (q, (int(t * (1.3 + q * .4)) + lag) % 2)) for q in range(3)] + [P('bars', dy=-drop), P('rec')])))
def tapev(t, cam, seed=1, sp=1.0, old=False, pcs=(), wk=1.0):
    a = arr(compose('tape', cam, pp([P('box'), P('reel', dx=-360, dy=-170, s=.95, rot=t * 90 * sp, pivot=(960, 540)), P('reel', dx=360, dy=-170, s=.95, rot=t * 90 * sp, pivot=(960, 540)), wave_fn(t, 815, 1105, 625, 90, (120, 255, 170), seed, 1, 5, 9 * sp)] + list(pcs)))); return lightmul(a * (np.array([1.04, .93, .78], np.float32) if old else 1), [(960, 480, 620, .95)], cam, .3)
def simple(s, cam, pcs=()): return arr(compose(s, cam, pp(pcs)))
def closev(t, cam, face, tint_=(1, 1, 1), pcs=(), dx=0): return tint(simple('close', cam, [P(face, dx=dx, dy=1.6 * math.sin(t * 2.1))] + list(pcs)), tint_)
def planv(t, cam, pcs): return simple('plan', cam, pcs)
def gymv(t, cam, pcs): return simple('gym', cam, pcs)
def talk(t, k='f', f=7): return k + '012'[(0, 1, 0, 2, 1, 1, 2, 0)[int(t * f) % 8] if k == 'm' else (0, 1, 0, 1, 1, 0)[int(t * f) % 6]]
def facev(t, cam, k='f', tint_=(.9, .96, 1.05), pcs=(), a=1.0): return lightmul(tint(simple('facec', cam, [P(talk(t, k), dy=3 * math.sin(t * 5), alpha=a)] + list(pcs)), tint_), [(900, 440, 420, 1.0)], cam, .25)
def glassv(t, cam, f=6, mute=1.0, still=False, plain=False): return simple('glass', cam, [P('mob%d' % (3 + int(t * f) % 2 if plain else 0 if still else int(t * f) % 3))]) * mute
def letters(t, x, y, n=9, seed=2, col=(200, 214, 226), set_='αβγδεζηθικλμνξοπρστυφχψω'):
    """Greek letters that drift out of a mouth"""
    g = np.random.default_rng(seed); out = []
    for i in range(n): u = (t * .42 + i / n) % 1; a = g.uniform(-.55, .55) + (0 if i % 2 else math.pi); out.append(lt(x + math.cos(a) * (150 + 560 * u), y + math.sin(a) * 430 * u - 160 * u, set_[int(g.integers(len(set_)))], 60 + 50 * u, col, GRK, min(1, 3 * u) * (1 - u) * .9))
    return out


SHOTS = []
def shot(t0, name, f): SHOTS.append((round(t0, 2), name)); globals()[name] = f
def ch(n, title): a, f = chcard(n, title); shot(a, 'CH%d' % n, f); ev('card', a + .1)
CLM = lambda y0, x=960, s=1.0, a=1.0, nm='cl': P(nm, set_='crea', dx=x - 960, dy=y0 - 700, s=s, pivot=(960, 700), alpha=a)      # climbing: its hands at height y0


def climb(t, t0, d=1.3, x=960, s=1.0, a=1.0):
    """out of the hole: up behind the front of the jar, then hanging on the lip"""
    k = ease(ramp(t, t0, t0 + d)); return CLM(lerp(LIP + 250, LIP + 26, k) + 5 * math.sin(t * 9) * (k < 1), x + 10 * math.sin(t * 5) * (k < 1), s, a)


def leapdown(t, t0, x1=1380, y1=960, d=.55, s=1.0, a=1.0):
    u = ramp(t, t0, t0 + d); x = lerp(960, x1, u); y = lerp(LIP + 140, y1, u) - 4 * 190 * u * (1 - u); return C('lp', x, y, s, a, rot=lerp(-10, 14, u)) if u < 1 else walk(t, x1 + 20 * math.sin(t * 2), y1, s, a, x1 < 960)


def pour(t, t0, n=34, seed=3, s=1.0, side=0):
    """a grey wave over the lip: many of them, falling both ways, then on the floor. Returns (inside, outside)"""
    g = np.random.default_rng(seed); I, O = [], []
    for i in range(n):
        q = t0 + i * 2.2 / n + g.uniform(0, .1); sd = side or (-1 if i % 2 else 1); x0 = 960 + g.uniform(-170, 170); x1 = 960 + sd * g.uniform(330, 900); y1 = g.uniform(870, 1075); z = s * lerp(.9, 1.35, (y1 - 870) / 205); u = t - q
        if u < 0: continue
        if u < .28: I.append(CLM(lerp(LIP + 180, LIP + 10, u / .28), x0, s)); continue
        v = (u - .28) / .6
        if v < 1: O.append((y1 - 300, C('lp', lerp(x0, x1, v), lerp(LIP + 60, y1, v) - 300 * v * (1 - v), z, rot=sd * 200 * v * (i % 3 == 0) + sd * 14)))
        else: O.append((y1, walk(t + i * .13, x1 + sd * 60 * min(1, v - 1), y1, z, 1, sd < 0) if i % 3 else C(('st', 'st2')[int(t * 5 + i) % 2], x1, y1, z)))
    return I, [p for _, p in sorted(O, key=lambda z: z[0])]


def copyrow(t, t0, n=7, rate=.4, fade=True, moon=False):
    """a copy of a copy of a copy: each one thinner than the last"""
    out = []
    for i in range(n):
        k = ramp(t, t0 + i * rate, t0 + i * rate + .18)
        if k: out.append(C('st' if (i + int(t * 3)) % 2 else 'st1', 250 + i * 240, 830, 1.55 * lerp(.8, 1, k), (1 - i / (n + .0) * .96 if fade else 1) * k))
    return out


# ================================================================ COLD OPEN
ev('creak', .2)
shot(0, 'A01', lambda t, u: grade(rimv(t, M((760, 480, 1.0), (880, 520, 1.25), u)), t, vig=.9))
shot(1.6, 'A02', lambda t, u: grade(roomv(t, M((860, 520, 1.15), (900, 440, 1.45), u), front=[P('boyd_in')], ladder=True, dark_=1, hm=(3, 52)), t, vig=.9))
shot(2.85, 'A03', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 540, 1.85), u), 'b_down', (.72, .74, .86)), t, vig=1.0))
CL0 = ev('clack', 5.15)
shot(4.75, 'A04', lambda t, u: grade(clockv(t, 3, CL0, M((960, 540, 1.0), (960, 540, 1.3), u)), t, shake=9 * pulse(t, CL0, CL0 + .2)))
ev('scrape', 7.5)
shot(6.85, 'A05', lambda t, u: grade(roomv(t, M((960, 480, 1.25), (960, 400, 1.7), u), mid=[climb(t, 7.2, 1.0)]), t))
TH0 = ev('growl', 8.5)
shot(8.4, 'A06', lambda t, u: grade(facev(t, M((960, 520, 1.1), (960, 560, 1.7), u), a=1) if t > 8.95 else roomv(t, M((960, 400, 1.9), (960, 380, 2.2), u), mid=[climb(t, 7.2, 1.0)]), t, shake=7 * pulse(t, 8.95, 9.1)))
[ev('pop', 9.4 + i * .12) for i in range(10)]
shot(9.32, 'A07', lambda t, u: grade(label(gymv(t, M((960, 560, 1.0), (960, 540, 1.1), u), count_fn(t, 9.35, 40, 120, 90, 1800, 900, 10, .68, .032)), 'NEVER MISSED ONE', t, tw('missed', 9.9), y=985, size=110), t))
shot(10.92, 'A08', lambda t, u: grade(topv(t, M((960, 540, 1.0), (960, 540, 1.5), u), mute=.8), t, vig=.95))
shot(12.72, 'A09', lambda t, u: grade(rimv(t, M((700, 420, 1.6), (680, 400, 1.9), u), 'b_smile'), t, vig=.95))
ev('mumble', 14.7)
shot(14.5, 'A10', lambda t, u: grade(facev(t, M((960, 540, 1.0), (960, 560, 1.25), u)), t))
shot(16.3, 'A11', lambda t, u: grade(facev(t, M((960, 600, 1.9), (960, 620, 2.2), u), pcs=letters(t, 960, 690, 14)), t))
shot(18.3, 'A12', lambda t, u: grade(tapev(t, M((960, 560, 1.1), (960, 610, 1.9), u)), t))
shot(20.6, 'A13', lambda t, u: grade(closev(t, M((960, 540, 1.4), (960, 520, 1.75), u), 'i_fearon', (.8, .84, .98)), t, vig=.95))
ST0 = ev('stamp', T('SCP', 23.3))
def A14(t, u): a, s = sheetv(t, M((960, 540, 1.0), (960, 540, 1.12), u), 'blank', stamps=[('st_title', ST0, (960, 540))]); return grade(a, t, shake=10 * s)
shot(22.85, 'A14', A14)

# ================================================================ 1 ONE AN HOUR
ch(1, 'ONE AN HOUR')
CL1 = ev('clack', 37.72); [ev('tick', 27.6 + i) for i in range(4)]
shot(27.35, 'B01', lambda t, u: grade(simple('clockw', M((960, 540, 1.1), (960, 540, 1.25), u), [clock_fn(960, 540, 400, 2, 58, 31 + math.floor(t - 27.35))]) * np.array(COLD, np.float32), t))
shot(28.65, 'B02', lambda t, u: grade(roomv(t, M((560, 330, 1.8), (960, 540, 1.0), u), hm=(2, 59)), t))
shot(31.95, 'B03', lambda t, u: grade(roomv(t, M((1380, 600, 1.7), (1120, 560, 1.35), u), hm=(2, 59), front=[seg_fn([(1180, 384), (1700, 384)], ramp(t, 33.6, 34.0), (255, 220, 120), 6), seg_fn([(700, 330), (1700, 330)], ramp(t, 33.1, 33.5), (255, 110, 90), 6)]), t))
shot(34.65, 'B04', lambda t, u: grade(simple('band_', M((620, 560, 1.35), (1500, 580, 1.35), u)), t))
shot(37.25, 'B05', lambda t, u: grade(clockv(t, 3, CL1, M((960, 540, 1.15), (960, 540, 1.3), u)), t, shake=10 * pulse(t, CL1, CL1 + .2)))
SC1 = ev('scrape', 38.95)
shot(38.3, 'B06', lambda t, u: grade(roomv(t, M((960, 420, 1.5), (960, 360, 2.1), u), mid=[climb(t, 39.2, 1.1)]), t))
ev('thud', 41.45)
shot(40.85, 'B07', lambda t, u: grade(gymv(t, M((960, 560, 1.0), (960, 560, 1.1), u), [seg_fn([(300, 930), (1620, 930)], 1, INK, 8), P('m_walk', set_='agora', alpha=0), C('st', 1180, 930, 1.55), P('boyd_w', set_='room', dx=250, dy=-80, s=1.5, pivot=(470, 1010))]), t))
shot(42.9, 'B08', lambda t, u: grade(facev(t, M((960, 540, 1.15), (930, 520, 1.5), u)), t))
shot(45.2, 'B09', lambda t, u: grade(watchv(t, M((960, 540, 1.0), (700, 480, 1.5), u), ['g_cup'], desk=(), kw=dict(front=[C('st', 1000 + 0 * t, 1020, 1.25)])), t))
LP1 = ev('growl', 47.95); HT1 = ev('glass_hit', T('him', 49.0) + .32)
def B10(t, u): k = ramp(t, 48.15, HT1) ** 2; return grade(roomv(t, CAM0, front=[C('lp', 960, lerp(980, 1330, k), lerp(1.2, 4.3, k)) if t > 48.15 else C('st2', 960, 980, 1.25)]), t, shake=3)
shot(48.0, 'B10', B10)
def crack_fn(x, y, k=1.0, seed=3):
    def f(cv, cam):
        g = np.random.default_rng(seed)
        for i in range(9):
            a = i * .7 + g.uniform(-.2, .2); p = [(x, y)]
            for j in range(4): a += g.uniform(-.35, .35); p.append((p[-1][0] + math.cos(a) * 80 * k, p[-1][1] + math.sin(a) * 80 * k))
            dline(cv, cam, p, (240, 248, 252), 5)
    return fn(f)
shot(HT1, 'B11', lambda t, u: grade(roomv(t, CAM0, front=[C('lp', 960 + 2 * math.sin(t * 30), 1330 + 90 * ramp(t, HT1 + .3, 50.5), 4.3), crack_fn(820, 420)]), t, shake=26 * pulse(t, HT1, HT1 + .25)))
shot(50.45, 'B12', lambda t, u: grade(watchv(t, M((560, 470, 1.9), (540, 460, 2.1), u), ['g_cup'], desk=(), pcs=[steam_fn(t, 535, 640, .6)], kw=dict(front=[C('st2', 800, 1020, 1.25)])), t))
PR1 = ev('button', T('button', 52.9) + .15); WH1 = ev('fire', PR1 + .28)
def buttonv(t, cam, tp, hand='hand', back=0.0, cup=True, lit=0.0):
    k = pulse(t, tp - .14, tp) if tp else 0; d = 46 * ramp(t, tp - .06, tp + .02) * (1 - ramp(t, tp + .35, tp + .5)) if tp else 0; hy = -190 + 190 * ramp(t, tp - .3, tp) + d if tp else -160; a = simple('button', cam, [P('but', dy=d * .8), P(hand, dx=back * 420, dy=hy - back * 360) if hand else None, P('cup') if cup else None]); return lightmul(a, [(960, 620, 620, .9)], cam, .4)
shot(52.3, 'B13', lambda t, u: grade(buttonv(t, M((960, 600, 1.15), (960, 640, 1.4), u), PR1), t, shake=7 * pulse(t, PR1, PR1 + .12)))
shot(WH1, 'B14', lambda t, u: grade(roomv(t, M((960, 600, 1.1), (960, 540, 1.0), u), fire=1.45 * ramp(t, WH1 - .12, WH1 + .25), front=[C('st2', 620, 1000, 1.25, 1 - ramp(t, 54.6, 55.2))]), t, shake=14 * pulse(t, WH1, WH1 + .7) + 3))
shot(55.55, 'B15', lambda t, u: grade(roomv(t, M((960, 540, 1.0), (960, 520, 1.1), u), front=[smoke_fn(t, 54.9)], frost=False) * .8, t))
shot(57.45, 'B16', lambda t, u: grade(tag(watchv(t, M((900, 520, 1.1), (760, 500, 1.35), u), ['g_cup'], desk=(), pcs=[steam_fn(t, 535, 640, .6)], hm=(3, 1)), '%d:%02d' % (58 if t > 58.3 else 59, 59 - int((t - 58.3) % 60) if t > 58.3 else 0), t, 57.75), t))
def planroom(t, k0): return [seg_fn(rectp(420, 200, 1300, 880), ramp(t, 61.7, 62.5), PLW, 10), seg_fn([(640, 880), (700, 940), (1020, 940), (1080, 880)], ramp(t, 62.8, 63.3), PLR, 9), fire_fn(t, ramp(t, 63.1, 63.5) * .8, 660, 1060, 880, 170, 9), seg_fn([(1300, 380), (1300, 700)], ramp(t, 64.0, 64.4), (150, 220, 255), 30), seg_fn([(760, 880), (700, 660), (780, 560), (950, 560), (1030, 660), (970, 880)], ramp(t, 62.2, 62.8), (236, 160, 110), 9)] + ([fn(lambda cv, cm: (dell(cv, cm, 1460, 520, 40, 44, PLW), dline(cv, cm, [(1460, 560), (1460, 740)], PLW, 20), dline(cv, cm, [(1460, 600), (1360, 680)], PLW, 13), dline(cv, cm, [(1460, 600), (1530, 700)], PLW, 13), dline(cv, cm, [(1460, 736), (1420, 880)], PLW, 14), dline(cv, cm, [(1460, 736), (1500, 880)], PLW, 14)))] if t > 64.8 else [])
shot(60.6, 'B17', lambda t, u: grade(label(planv(t, M((960, 560, 1.0), (980, 560, 1.15), u), planroom(t, 0)), 'ALWAYS', t, tw('always', 66.5), y=985, size=120), t))
[ev('pen', x) for x in (61.7, 62.8, 64.0)]
SHT = ev('shot', T('gun', 71.1) + .25)
shot(67.7, 'B18', lambda t, u: grade(gymv(t, M((960, 560, 1.0), (960, 560, 1.15), u), [seg_fn([(300, 930), (1620, 930)], 1, INK, 8), C('st1' if t < SHT else 'dd', 960, 930, 1.9), fn(lambda cv, cm: [dell(cv, cm, 960, 480, 190, 190, None, outline=(206, 36, 34, 255), w=9), dline(cv, cm, [(720, 480), (1200, 480)], (206, 36, 34), 6), dline(cv, cm, [(960, 240), (960, 720)], (206, 36, 34), 6)] if 70.9 < t < SHT + .1 else None)]), t, shake=8 * pulse(t, SHT, SHT + .15)))
ev('growl', 72.3)
shot(72.15, 'B19', lambda t, u: grade(facev(t, M((960, 560, 1.3), (960, 640, 2.0), u), 'f', (1.0, .9, .9)) if int(t * 9) % 2 else lightmul(simple('facec', M((960, 560, 1.3), (960, 640, 2.0), u), [P('f2')]), [(900, 440, 420, 1.0)], CAM0, .3), t, shake=5))
SCR = [ev('claw', 73.35), ev('claw', 73.7)]
shot(73.25, 'B20', lambda t, u: grade(roomv(t, CAM0, front=[C('lp', 1000, 1150, 2.6), scratch_fn(t, [(SCR[0], 760, 260, 2.2), (SCR[1], 1260, 320, 2.2)])]), t, shake=8 * hits(t, SCR)))
ev('scrape', 74.5)
shot(74.25, 'B21', lambda t, u: grade(fadeout(roomv(t, M((960, 400, 1.5), (960, 380, 1.75), u), mid=[climb(t, 74.1, .5, 830), climb(t, 74.6, .5, 1090), climb(t, 75.0, .5, 960)]), t, 'c1p4'), t))

# ================================================================ 2 DON'T TIP IT
ch(2, "DON'T TIP IT")
HM = [ev('clang', 78.9), ev('clang', 84.05)]
def hamr(t, t0): k = ramp(t, t0 - .7, t0 - .14) - ramp(t, t0 - .14, t0); return lerp(0, -46, k)
def hammerv(t, cam, t0): return roomv(t, cam, front=[P('hammer', rot=hamr(t, t0), pivot=(330, 860)), fn(lambda cv, cm: [dline(cv, cm, [(970 + math.cos(a) * 70 * (1 + v * 2), 540 + math.sin(a) * 70 * (1 + v * 2)), (970 + math.cos(a) * 130 * (1 + v * 2), 540 + math.sin(a) * 130 * (1 + v * 2))], (255, 244, 210), 9 * (1 - v)) for v in [(t - t0) / .35] for a in np.arange(0, 6.2, .7)] if 0 <= t - t0 < .35 else None)])
shot(77.4, 'C01', lambda t, u: grade(hammerv(t, M((900, 560, 1.15), (920, 560, 1.3), u), HM[0]), t, shake=16 * pulse(t, HM[0], HM[0] + .2)))
SNO = ev('stamp', T('Nobody', 86.0) + .1)
def C02(t, u): a, s = sheetv(t, M((960, 540, 1.15), (900, 620, 1.5), u), 'order', stamps=[('st_no', SNO, (1020, 820))], extra=[ul(t, 575, 890, 690, T('destroy', 84.9))]); return grade(a, t, shake=8 * s)
shot(80.45, 'C02', C02)
ev('clang', 87.95)
shot(87.2, 'C03', lambda t, u: grade(simple('band_', M((700, 560, 1.7), (900, 560, 1.9), u), [fn(lambda cv, cm: [dline(cv, cm, [(900 + math.cos(a) * r, 560 + math.sin(a) * r), (900 + math.cos(a) * (r + 60), 560 + math.sin(a) * (r + 60))], (255, 244, 210), 8) for r in [40 + 260 * (t - 87.95)] for a in np.arange(0, 6.2, .6)] if 0 < t - 87.95 < .3 else None)]), t, shake=14 * pulse(t, 87.95, 88.1)))
shot(88.9, 'C04', lambda t, u: grade(filev(M((960, 540, 1.1), (900, 540, 1.35), u), [P('faster'), ul(t, 725, 1195, 316, 89.9)]), t))
ev('growl', 92.0); ev('scrape', 92.3); ev('scrape', 94.4); ev('scrape', 98.1)
shot(90.85, 'C05', lambda t, u: grade(label(roomv(t, M((960, 480, 1.2), (960, 440, 1.4), u), mid=[climb(t, 91.9 + i * .3, .4, x) for i, x in enumerate((840, 1080, 960))], front=[P('hammer', dx=-130, rot=-18 + 6 * math.sin(t * 9), pivot=(330, 860))]), 'THREATEN IT', t, tw('threaten', 91), y=980, size=110), t, shake=3 * (t > 91.9)))
shot(93.15, 'C06', lambda t, u: grade(label(roomv(t, M((960, 480, 1.1), (960, 460, 1.3), u), mid=[climb(t, 94.3 + i * .22, .4, x) for i, x in enumerate((1060, 860, 960))], jar=(60 * ramp(t, 93.5, 94.2) + 5 * math.sin(t * 24) * (t > 93.5), 0, 0)), 'MOVE IT', t, tw('move', 93.5), y=980, size=110), t, shake=4 * (t > 93.5)))
HOT = lambda t: path(t, [(95.6, (0, 0, 0)), (96.6, (95, 0, 0)), (96.9, (95, 0, 0)), (97.5, (-9, 0, 0))])[0]
def C07(t, u):
    h = HOT(t); a = roomv(t, M((1000, 520, 1.0), (1000, 500, 1.15), u), mid=[climb(t, 96.6 + i * .24, .35, x) for i, x in enumerate((880, 1040, 960, 1110, 810))], front=[thermo_fn(t, 1560, 800, 560, h, -10, 100, (214, 50, 44) if h > 0 else (60, 130, 220))]); a = a * np.array((1.2, .9, .76) if h > 20 else (.78, .92, 1.16), np.float32); return grade(a, t, shake=3 * (t > 97))
shot(95.4, 'C07', C07)
ev('dial', 100.6)
def zero(t, cam): v = path(t, [(99.2, (34, 0, 0)), (100.7, (0, 0, 0))])[0]; return planv(t, cam, [thermo_fn(t, 760, 800, 560, v, -50, 50, (60, 130, 220) if v < 6 else (214, 50, 44)), lt(1180, 520, '%d°' % round(v), 330, WARMT)])
shot(99.15, 'C08', lambda t, u: grade(zero(t, M((960, 540, 1.0), (1000, 530, 1.2), u)), t))
shot(101.35, 'C09', lambda t, u: grade(roomv(t, M((960, 540, 1.0), (960, 520, 1.3), u)), t))
CL2 = ev('clack', 106.0)
shot(105.3, 'C10', lambda t, u: grade(label(clockv(t, 4, CL2, M((960, 560, 1.0), (960, 560, 1.1), u)), 'ONE AN HOUR', t, tw('an', 106.5), y=960, size=130), t, shake=8 * pulse(t, CL2, CL2 + .2)))
shot(107.75, 'C11', lambda t, u: grade(topv(t, M((960, 540, 1.0), (960, 540, 1.3), u)), t))
shot(111.55, 'C12', lambda t, u: grade(topv(t, M((960, 540, 1.5), (960, 540, 2.9), u)), t, vig=.95))
TIPT = ev('grind', 113.95); ROAR1 = ev('flood', 118.95)
def tipv(t, cam, lean, t0, n=30): I, O = pour(t, t0, n); return roomv(t, cam, mid=I, front=O, jar=(0, 0, lean))
shot(113.45, 'C13', lambda t, u: grade(tipv(t, M((1000, 500, 1.15), (1000, 520, 1.0), u), 10 * ease(ramp(t, TIPT, 115.3)), 115.4, 24), t, shake=5 * ramp(t, 115.4, 116)))
def rimfull(t, n=9, y=LIP): return [CLM(y + 26 + 9 * math.sin(t * 8 + i * 2), 960 + (i - (n - 1) / 2) * 400 / n, 1) for i in range(n)]
shot(116.85, 'C14', lambda t, u: grade(topv(t, M((960, 540, 1.1), (960, 540, 1.35), u), pcs=[P('hands', rot=5 * math.sin(t * 6), pivot=(960, 540)), P('hands', rot=40 + 4 * math.sin(t * 7 + 1), s=.72, pivot=(960, 540))]), t, shake=3))
shot(118.5, 'C15', lambda t, u: grade(tipv(t, M((960, 560, 1.0), (960, 560, 1.15), u), 12, 116.4, 46), t, shake=15 * ramp(t, 118.8, 119) * (1 - ramp(t, 119.5, 119.8)) + 3))
DROPT = ev('coin', 121.0)
shot(119.75, 'C16', lambda t, u: grade(topv(t, M((960, 540, 1.3), (960, 540, 1.6), u), pcs=[fn(lambda cv, cm: (lambda k: (dell(cv, cm, 960, 520 + 20 * k, 92 * (1 - k * .86), 92 * (1 - k * .86) * abs(math.cos(t * 9)) + 4, (236, 190, 80)), dell(cv, cm, 960, 520 + 20 * k, 66 * (1 - k * .86), 66 * (1 - k * .86) * abs(math.cos(t * 9)) + 2, (206, 156, 50))))(ease(ramp(t, 120.0, 121.5))) if t < 121.5 else None)]), t, vig=.95))
FLW = ev('boom', T('Flood', 124.3) + .05)
shot(121.75, 'C17', lambda t, u: grade(filev(M((960, 540, 1.1), (800, 540, 2.2), u), [P('blank'), lt(960, 290, 'IF AN OBJECT IS DROPPED INSIDE', 30, (96, 90, 82), FCB)] + ([P('flood'), ul(t, 575, 860, 600, FLW + .25, .2)] if t >= FLW else [])), t, shake=12 * pulse(t, FLW, FLW + .25)))
shot(125.7, 'C18', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 545, 1.7), u), 'g_norm'), t))
shot(128.95, 'C19', lambda t, u: grade(simple('vase', M((900, 560, 1.35), (900, 540, 1.1), u), ['jar', 'shut']), t))
OPL = ev('lid', 132.3); ev('swarm', 132.5)
shot(132.15, 'C20', lambda t, u: grade(simple('vase', M((900, 540, 1.1), (1000, 540, 1.0), u), ['jar', 'open', rndg(t, (132.3, 70, 1100, 470))]) * lerp(1, .74, ramp(t, 133, 136)), t, shake=3))
NOB = ev('stamp', T('never', 140.4) + .1)
shot(137.6, 'C21', lambda t, u: grade(label(gymv(t, M((960, 560, 1.0), (960, 560, 1.12), u), ['box', seg_fn([(600, 260), (1320, 860)], ramp(t, NOB, NOB + .15), (206, 36, 34), 30), seg_fn([(1320, 260), (600, 860)], ramp(t, NOB + .12, NOB + .28), (206, 36, 34), 30)]), "PANDORA'S BOX", t, 137.75, y=980, size=100), t, shake=7 * pulse(t, NOB, NOB + .2)))
shot(141.95, 'C22', lambda t, u: grade(filev(M((960, 540, 1.1), (960, 560, 1.3), u), [P('blank'), lt(960, 330, '500 YEARS AGO', 40, (150, 50, 44), FCB, ramp(t, 143.3, 143.6)), write_fn(640, 480, 'pithos   =', ramp(t, 142.1, 142.7), 90), write_fn(1120, 480, 'box', ramp(t, 142.8, 143.1), 90, (40, 50, 90)), seg_fn([(1100, 480), (1290, 470)], ramp(t, 145.9, 146.1), (206, 36, 34), 12), write_fn(1120, 620, 'JAR', ramp(t, 146.3, 146.7), 110, (190, 40, 36))]), t)); ev('pen', 142.1); ev('pen', 146.3)
shot(147.1, 'C23', lambda t, u: grade(label(roomv(t, M((960, 640, 1.4), (960, 540, 1.0), u)), 'A BIG ONE', t, 147.35, y=990, size=100), t))
shot(148.35, 'C24', lambda t, u: grade(simple('vase', M((1000, 480, 1.3), (1060, 520, 1.5), u), ['jar', 'open', rndg(t, (147.3, 60, 1100, 470))]) * .74, t, shake=2))
def hopev(t, cam, k): a = simple('vase', cam, ['jar', 'open', fn(lambda cv, cm: dell(cv, cm, 1100, 838, 15, 15, (255, 240, 190)) if k > .05 else None)]) * .5; glow(a, 1100, 838, 95, (255, 214, 110), .95 * k * flick(t, 4), clamp(cam)); return a
HOP = ev('chime', T('hope', 152.9))
shot(150.55, 'C25', lambda t, u: grade(label(hopev(t, M((1060, 700, 1.5), (1100, 800, 2.3), u), ramp(t, 151.2, 152.2)), 'HOPE', t, HOP, y=900, size=150, col=(255, 226, 150)), t, vig=.95))
shot(153.85, 'C26', lambda t, u: grade(fadeout(roomv(t, M((960, 540, 1.1), (960, 480, 1.3), u), dark_=1, glowin=.35), t, 'c2p6'), t, vig=.95))

# ================================================================ 3 TWO DAYS
ch(3, 'TWO DAYS')
shot(156.2, 'D01', lambda t, u: grade(buttonv(t, M((960, 560, 1.1), (960, 600, 1.25), u), 0, 'hand', ease(ramp(t, 157.0, 157.9))), t))
CAGE = ev('cage', 161.3)
def caught(t): return C('st' if t < 161 or int(t * 6) % 2 else 'st2', 900, 900, 1.9)
shot(158.25, 'D02', lambda t, u: grade(facev(t, M((960, 540, 1.0), (930, 480, 1.3), u)), t))
shot(160.85, 'D03', lambda t, u: grade(penv(t, M((960, 560, 1.1), (960, 540, 1.0), u), caught(t), 1100 * (1 - ramp(t, 161.0, CAGE))), t, shake=14 * pulse(t, CAGE, CAGE + .2)))
ev('cluck', 164.8); ev('cluck', 165.5); ev('cluck', 199.5)
shot(163.35, 'D04', lambda t, u: grade(penv(t, M((700, 800, 1.9), (1230, 780, 1.9), u), caught(t)), t))
shot(165.75, 'D05', lambda t, u: grade(penv(t, M((1000, 640, 1.3), (1000, 660, 1.45), u), C('st1', 900, 900, 1.9), lag=1), t))
shot(167.72, 'D06', lambda t, u: grade(filev(M((960, 540, 1.15), (900, 520, 1.45), u), [P('sound')]), t)); ev('mumble', 170.4)
shot(170.2, 'D07', lambda t, u: grade(penv(t, M((900, 560, 1.9), (900, 540, 2.3), u), C('st1' if int(t * 7) % 2 else 'st', 900, 900, 1.9)), t))
shot(172.95, 'D08', lambda t, u: grade(facev(t, M((960, 620, 1.7), (960, 640, 2.2), u), pcs=letters(t, 960, 690, 10, 5)), t))
shot(177.25, 'D09', lambda t, u: grade(tapev(t, M((960, 400, 1.3), (960, 560, 1.15), u), pcs=letters(t, 960, 640, 10, 9) if t > 180.6 else ()), t)); ev('tapeclick', 177.3)
shot(182.1, 'D10', lambda t, u: grade(filev(M((960, 560, 1.15), (960, 590, 1.25), u), [P('sound'), seg_fn([(575, 766), (1130, 762)], ramp(t, 183.3, 183.5), (206, 36, 34), 9), lt(960, 890, 'MEANS NOTHING', 100, (206, 36, 34), FI, slam(t, 184.0))]), t)); ev('stamp', 184.0)
ev('parrot', 185.35)
shot(185.1, 'D11', lambda t, u: grade(gymv(t, M((960, 560, 1.1), (980, 480, 1.5), u), [P('parrot', rot=2 * math.sin(t * 5), pivot=(960, 830)), P('beak', dy=14 * (int(t * 9) % 2) * (t > 185.35), rot=2 * math.sin(t * 5), pivot=(960, 830))]), t))
shot(186.85, 'D12', lambda t, u: grade(label(penv(t, M((960, 620, 1.3), (900, 760, 1.7), u), C('dd', 740, 905, 1.7) if t > 188.2 else C('st1', 900, 900, 1.9)), 'DEAD', t, T('dead', 188.6), y=985, size=110), t, shake=4 * pulse(t, 188.2, 188.35))); ev('thud', 188.25)
OUTL = [(960, 215), (1030, 250), (1046, 330), (1000, 400), (1010, 430), (1090, 455), (1150, 600), (1130, 730), (1100, 735), (1100, 610), (1060, 540), (1050, 690), (1046, 900), (1000, 905), (970, 740), (950, 740), (920, 905), (874, 900), (870, 690), (860, 540), (820, 610), (820, 735), (790, 730), (770, 600), (830, 455), (910, 430), (920, 400), (874, 330), (890, 250), (960, 215)]
def examv(t, cam, out=1.0, bones=0.0, lungs=0.0, stom=0.0):
    p = [P('exam'), lt(960, 165, 'EXAMINATION', 38, (96, 90, 82), FCB), seg_fn(OUTL, out, (70, 90, 130), 9)]; b = (190, 184, 170)
    for i, (a, c_) in enumerate((((960, 440), (958, 500)), ((975, 530), (962, 590)), ((935, 620), (948, 660)), ((880, 480), (940, 500)), ((1040, 470), (1000, 520)), ((1100, 520), (1116, 590)), ((905, 740), (898, 800)), ((1020, 720), (1030, 770)), ((1012, 800), (1020, 870)))): p.append(seg_fn([a, c_], ramp(bones, i / 9, (i + 1) / 9), (150, 120, 84), 15))
    if lungs: p += [fn(lambda cv, cm: [dell(cv, cm, 960 + s_ * 42, 530, 24 + 3 * math.sin(t * 2), 40, (214, 130, 130), 220 * lungs) for s_ in (-1, 1)])]
    if stom: p += [fn(lambda cv, cm: [dell(cv, cm, 960 + math.cos(a) * 50, 640 + math.sin(a) * 36, 5, 5, (206, 36, 34), 255 * stom) for a in np.arange(0, 6.2, .42)]), lt(1240, 640, 'EMPTY', 56, (206, 36, 34), FI, stom), seg_fn([(1150, 640), (1020, 640)], stom, (206, 36, 34), 5)]
    return filev(cam, p)
shot(189.3, 'D13', lambda t, u: grade(examv(t, M((960, 540, 1.1), (960, 560, 1.25), u), ramp(t, 189.4, 191.2)), t)); ev('pen', 189.5)
shot(192.9, 'D14', lambda t, u: grade(examv(t, M((960, 560, 1.4), (960, 580, 1.6), u), bones=ramp(t, 193.0, 194.3)), t)); ev('bones', 193.2)
shot(194.95, 'D15', lambda t, u: grade(examv(t, M((960, 540, 1.9), (960, 530, 2.1), u), bones=1, lungs=ramp(t, 195.0, 195.4)), t))
shot(197.1, 'D16', lambda t, u: grade(examv(t, M((1000, 600, 1.8), (1040, 620, 2.0), u), bones=1, lungs=1, stom=ramp(t, 197.9, 198.2)), t))
shot(199.3, 'D17', lambda t, u: grade(penv(t, M((1240, 820, 2.0), (1240, 810, 2.3), u), None), t))
def sketch(t): g = np.random.default_rng(4); return [seg_fn([((x - 960) * 1.3 + 960 + g.uniform(-16, 16), (y - 560) * 1.05 + 560 + g.uniform(-16, 16)) for x, y in OUTL[a:b]], ramp(t, 201.8 + i * .55, 202.3 + i * .55), (70, 80, 110), 8) for i, (a, b) in enumerate(((0, 7), (6, 13), (13, 18), (26, 30), (21, 24)))] + [lt(860, 330, '', 10), fn(lambda cv, cm: (dell(cv, cm, 925, 320, 12, 15, (60, 60, 80)), dell(cv, cm, 1000, 326, 12, 15, (60, 60, 80))) if t > 203.5 else None), lt(1400, 500, '?', 260, (206, 36, 34), FI, ramp(t, 205.0, 205.3))]
shot(201.6, 'D18', lambda t, u: grade(gymv(t, M((1000, 560, 1.05), (1000, 540, 1.2), u), sketch(t)), t)); ev('pen', 201.9); ev('pen', 203.5)
shot(207.2, 'D19', lambda t, u: grade(filev(M((960, 560, 1.1), (900, 590, 1.55), u), [P('note'), ul(t, 575, 1180, 615, T('intended', 211.4)), ul(t, 575, 1210, 735, T('for', 212.4))]), t))
shot(213.75, 'D20', lambda t, u: grade(fadeout(facev(t, M((960, 560, 1.1), (960, 440, 2.3), u), 'f', (.7, .76, .9)), t, 'c3p5'), t, vig=1.0))

# ================================================================ 4 THE FIRE STOPS WORKING
ch(4, 'THE FIRE STOPS WORKING')
shot(219.65, 'E01', lambda t, u: grade(filev(M((960, 480, 1.15), (900, 700, 1.5), u), [P('last')]), t))
def camv(t, a):
    """a camera screen: lines, corners, a red dot"""
    a = a * np.array([.62, .84, .74], np.float32) * (.9 + .1 * (YY.astype(int) // 3 % 2))[..., None]; cv = img(a).convert('RGBA'); d = ImageDraw.Draw(cv)
    for x, y, sx, sy in ((70, 60, 1, 1), (1850, 60, -1, 1), (70, 1020, 1, -1), (1850, 1020, -1, -1)): d.line([(x + 110 * sx, y), (x, y), (x, y + 80 * sy)], fill=(220, 240, 230, 255), width=6)
    if int(t * 2) % 2: d.ellipse((120, 100, 156, 136), fill=(230, 50, 44, 255))
    text(cv, CAM0, 180, 118, 'CAM 2', 46, (220, 240, 230), FCB, 'lm'); return arr(cv)
GX = (1410, 985)
def ghost(t, a): return C('st1' if int(t * 3) % 3 else 'st', GX[0], GX[1], 1.5, a)
shot(223.45, 'E02', lambda t, u: grade(camv(t, roomv(t, M((960, 540, 1.0), (1160, 640, 1.3), u), hm=(4, 20), front=[ghost(t, .22 * ramp(t, 225.4, 226.3))])), t))
shot(227.2, 'E03', lambda t, u: grade(camv(t, roomv(t, M((1390, 780, 1.7), (1400, 770, 2.1), u), hm=(4, 20), front=[ghost(t, .4)])), t))
CW = [(229.6, 1740, 300, 1.3), (230.1, 1400, 110, 1.1), (230.9, 1840, 480, 1.4), (231.3, 1260, 90, 1.1), (231.7, 1760, 560, 1.0), (232.1, 1600, 120, 1.2)]; [ev('claw', c[0]) for c in CW]
shot(228.95, 'E04', lambda t, u: grade(roomv(t, M((1560, 520, 1.6), (1480, 500, 1.4), u), hm=(9, 20), back=[scratch_fn(t, CW, (60, 66, 74), 9), C('lp', 1770 + 30 * math.sin(t * 6), 830, 1.35, .5)]), t))
WH2 = ev('fire', 233.3)
def outfire(t, n=4): return [walk(t + i * .2, lerp(820 + i * 90, 300 + i * 420, ease(ramp(t, 234.2, 236.6))), 930 + (i % 2) * 80, 1.0 + .35 * ramp(t, 234.2, 236.6) + .1 * (i % 2), min(1, .8), i < 2) for i in range(n)]
def E05(t, u): a = roomv(t, M((960, 560, 1.15), (960, 560, 1.0), u), fire=ramp(t, WH2 - .1, WH2 + .3) * .8, front=()); k = ramp(t, 234.0, 234.8); cv = compose('room', CAM0, outfire(t), plate=False); m = np.asarray(Image.new('L', (1, 1))); im = draw_over(a, outfire(t), M((960, 560, 1.15), (960, 560, 1.0), u), k); return grade(im, t, shake=12 * pulse(t, WH2, WH2 + .6) + 2)
def draw_over(a, pcs, cam, k=1.0):
    cv = img(a).convert('RGBA')
    for p in pcs: im, off = load(p['set'])[1][p['name']]; draw(cv, im, off, dict(p, alpha=p['alpha'] * k), clamp(cam))
    return arr(cv)
shot(233.1, 'E05', E05)
shot(236.7, 'E06', lambda t, u: grade(filev(M((900, 500, 1.4), (880, 520, 1.7), u), [P('last'), ul(t, 575, 890, 498, T('nearly', 238.5)), ul(t, 575, 1030, 574, 239.2)]), t))
def E07(t, u): a = facev(t, M((960, 540, 1.2), (960, 560, 1.4), u), 'f', (1.15, .85, .6)); cv = img(a).convert('RGBA'); fire_fn(t, .55, h=760)['fn'](cv, CAM0); return grade(arr(cv), t, shake=2)
shot(240.35, 'E07', E07); ev('fire_low', 240.4)
def tubv(t, cam): return planv(t, cam, [seg_fn([(520, 520), (560, 840), (1360, 840), (1400, 520)], ramp(t, 242.7, 243.7), PLW, 14), fn(lambda cv, cm: [poly_fn([(540, 600 + 8 * math.sin(t * 3)), (1385, 600 - 8 * math.sin(t * 3)), (1356, 834), (564, 834)], (150, 220, 90), 220)['fn'](cv, cm), [dell(cv, cm, 620 + (i * 97) % 700, 820 - (t * 130 + i * 53) % 210, 9 + i % 4 * 4, 9 + i % 4 * 4, (206, 250, 150)) for i in range(18)]] if t > 244.3 else None), lt(960, 400, 'ACID', 170, (190, 250, 130), FI, slam(t, T('acid', 244.5)))])
shot(242.0, 'E08', lambda t, u: grade(tubv(t, M((960, 560, 1.0), (960, 560, 1.15), u)), t)); ev('bubbles', 244.4)
shot(246.15, 'E09', lambda t, u: grade(filev(M((960, 560, 1.2), (880, 600, 1.9), u), [P('faster'), ul(t, 575, 760, 660, T('Heat', 247.7))]), t))
PRS = [ev('button', 254.8 + i * .42) for i in range(3)]
def press3(t, u): i = max([k for k in range(3) if t >= PRS[k] - .2] or [0]); return grade(buttonv(t, M((960, 600, 1.2), (960, 630, 1.45), u), PRS[i] if t > 254.5 else 0), t, shake=5 * hits(t, PRS))
shot(251.95, 'E10', lambda t, u: grade(watchv(t, M((760, 520, 1.3), (700, 500, 1.5), u), ['g_tired'], desk=(), kw=dict(fire=.9 * (math.sin(t * 2.2) > -.2))), t))
shot(254.4, 'E11', press3)
def E12(t, u): a = roomv(t, M((960, 620, 1.2), (960, 540, 1.0), u), fire=.34, mid=[climb(t, 256.6 + i * .22, .4, x) for i, x in enumerate((860, 1060, 960, 800, 1120))], front=[thermo_fn(t, 1620, 820, 560, lerp(10, 98, ramp(t, 256.4, 258)), 0, 100)]); return grade(a * np.array([1.15, .86, .72], np.float32), t)
shot(256.4, 'E12', E12); ev('fire', 256.5)
shot(258.6, 'E13', lambda t, u: grade(filev(M((900, 760, 1.5), (900, 820, 1.9), u), [P('last'), ul(t, 575, 950, 882, 259.2)]), t))
shot(260.45, 'E14', lambda t, u: grade(fadeout(roomv(t, M((960, 420, 1.4), (960, 380, 1.9), u), mid=[climb(t, 260.9, 1.0, a=.55)], dark_=.5), t, 'c4p4'), t)); ev('scrape', 260.9); ev('mumble', 263.0)

# ================================================================ 5 THE SAME VOICE
ch(5, 'THE SAME VOICE')
STO = ev('stamp', T('our', 268.4))
def F01(t, u): a, s = sheetv(t, M((960, 540, 1.1), (960, 560, 1.3), u), 'ours', stamps=[('st_ours', STO, (960, 600))]); return grade(a, t, shake=8 * s)
shot(266.9, 'F01', F01)
NW = dict(hm=(9, 52))
shot(269.8, 'F02', lambda t, u: grade(watchv(t, M((960, 540, 1.0), (1180, 480, 1.35), u), ['b_cup', P('i_arr', dx=lerp(500, 0, ease(ramp(t, 269.9, 271.2))))], **NW), t))
shot(273.0, 'F03', lambda t, u: grade(closev(t, M((960, 560, 1.4), (960, 545, 1.6), u), 'i_smile', pcs=letters(t, 960, 640, 9, 3, (236, 220, 170)) if t > 274.9 else ()), t))
shot(278.0, 'F04', lambda t, u: grade(watchv(t, M((1200, 480, 1.4), (1260, 470, 1.6), u), ['b_cup', 'i_mic'], **NW), t))
shot(280.4, 'F05', lambda t, u: grade(closev(t, M((960, 560, 1.45), (960, 545, 1.6), u), 'b_norm'), t))
def tally(t, cam, t0): return gymv(t, cam, [seg_fn([(360 + (i // 5) * 430 + (i % 5) * 76, 330), (350 + (i // 5) * 430 + (i % 5) * 76, 660)] if i % 5 < 4 else [(310 + (i // 5) * 430, 610), (640 + (i // 5) * 430, 380)], ramp(t, t0 + i * .09, t0 + i * .09 + .08), INK, 16) for i in range(11)] + [lt(960, 860, '11 YEARS', 150, (190, 40, 36), FI, slam(t, t0 + .95))])
shot(282.45, 'F06', lambda t, u: grade(tally(t, M((960, 560, 1.0), (960, 560, 1.1), u), 282.6), t)); [ev('pen', 282.6 + i * .27) for i in range(4)]
shot(284.55, 'F07', lambda t, u: grade(watchv(t, M((700, 480, 1.4), (620, 460, 1.6), u), ['b_say', 'i_hear'], desk=('mic',), **NW), t))
shot(286.8, 'F08', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 545, 1.75), u), 'i_norm'), t))
CL3 = ev('clack', 289.1)
shot(288.65, 'F09', lambda t, u: grade(clockv(t, 10, CL3, M((960, 540, 1.05), (960, 540, 1.2), u)), t, shake=9 * pulse(t, CL3, CL3 + .2)))
shot(290.4, 'F10', lambda t, u: grade(watchv(t, M((960, 420, 1.4), (960, 400, 1.7), u), ['b_wait', 'i_hear'], room=roomv(t, (960, 440, 1.25), mid=[climb(t, 290.5, 1.1, a=.72)], hm=(10, 0)), hm=(10, 0)), t)); ev('scrape', 290.5)
shot(293.3, 'F11', lambda t, u: grade(buttonv(t, M((960, 560, 1.1), (960, 580, 1.3), u), 0, 'handb', .1 + .5 * ease(ramp(t, 293.9, 294.8)), cup=False), t))
shot(295.1, 'F12', lambda t, u: grade(watchv(t, M((1230, 560, 1.6), (1180, 600, 2.1), u), ['i_mic'], hm=(10, 0), kw=dict(front=[C('st1', 960, 1010, 1.25, .7)])), t)); ev('dial', 296.3)
shot(297.3, 'F13', lambda t, u: grade(facev(t, M((960, 560, 1.3), (960, 660, 2.3), u), a=.75), t)); ev('mumble', 297.5)
PEN = T('Pente', 300.6)
def grword(t, a, s, t0, col=WARMT): k = slam(t, t0, .14); cv = img(a * (1 - .45 * k)).convert('RGBA'); text(cv, CAM0, 960, 860, s, 190 * lerp(1.3, 1, k), col, GRK, alpha=k); return arr(cv)
shot(300.3, 'F14', lambda t, u: grade(grword(t, facev(t, (960, 660, 2.3), a=.75), 'ΠΕΝΤΕ', PEN), t))
shot(301.75, 'F15', lambda t, u: grade(roomv(t, M((960, 680, 1.4), (960, 660, 1.6), u), hm=(10, 1), front=[C('st1', 960, 1010, 1.4, .7 * (1 - ease(ramp(t, 302.2, 303.9)))), fn(lambda cv, cm: [dell(cv, cm, 960 + 90 * math.sin(i * 2.4 + t), 820 - 200 * ramp(t, 302.2, 304.2) + 60 * math.cos(i * 1.7), 50, 30, (226, 234, 242), 60 * pulse(t, 302.4, 303.3)) for i in range(7)])]), t)); ev('breath', 302.4)
PENT = [(960 + math.sin(i * 2 * math.pi / 5) * 300, 500 - math.cos(i * 2 * math.pi / 5) * 300) for i in range(6)]
shot(304.5, 'F16', lambda t, u: grade(gymv(t, M((960, 540, 1.0), (960, 530, 1.15), u), [seg_fn(PENT, ramp(t, 305.0, 306.3), (190, 40, 36), 18), lt(960, 870, 'PENTAGON', 120, INK, FI, ramp(t, 306.0, 306.2) * (t < 307.2)), lt(960, 515, '5', 330 * lerp(1.3, 1, slam(t, T('five', 307.2))), INK, FI, slam(t, T('five', 307.2))), lt(960, 870, 'PENTE', 120, INK, FI, 1.0 * (t >= 307.2))]), t)); ev('pen', 305.0)
def bignum(a, n, t, tn): k = slam(t, tn, .14); cv = img(a).convert('RGBA'); text(cv, CAM0, 1610, 330, n, 430 * lerp(1.4, 1, k), (255, 220, 130), FI, alpha=k); return arr(cv)
def numv(t, cam, h, n, tn, a=.6): return bignum(roomv(t, cam, mid=[climb(t, tn - 1.3, .7, a=a)], hm=(h, 0), dark_=.35), n, t, tn)
CL4 = ev('clack', 308.6); CL5 = ev('clack', 310.85); ev('scrape', 309.2)
shot(308.4, 'F17', lambda t, u: grade(numv(t, M((860, 420, 1.4), (900, 380, 1.55), u), 11, '4', T('four', 309.7)), t, shake=5 * pulse(t, CL4, CL4 + .2)))
shot(310.6, 'F18', lambda t, u: grade(numv(t, M((900, 400, 1.55), (920, 370, 1.7), u), 12, '3', T('three', 311.5), .5), t, shake=5 * pulse(t, CL5, CL5 + .2)))
shot(311.9, 'F19', lambda t, u: grade(filev(M((960, 540, 1.2), (960, 560, 1.35), u), [P('ours')] + [lt(700 + i * 130, 560, s_, 190, INK if i < 3 else (196, 176, 160), FH, ramp(t, 311.95 + i * .2, 312.15 + i * .2)) for i, s_ in enumerate('54321')] + [ul(t, 660, 1020, 700, 312.9)]), t)); ev('pen', 311.95)
shot(313.6, 'F20', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 545, 1.7), u), 'b_white'), t))
shot(315.05, 'F21', lambda t, u: grade(label(gymv(t, M((960, 560, 1.3), (960, 540, 1.0), u), count_fn(t, 315.05, 160, 40, 20, 1880, 1060, 20, .44, .01)), 'ALMOST 100,000', t, tw('almost', 315.7), y=540, size=150), t))
shot(318.05, 'F22', lambda t, u: grade(watchv(t, M((600, 480, 1.5), (560, 460, 1.8), u), ['b_white', 'i_hear'], hm=(12, 2)), t))
shot(320.6, 'F23', lambda t, u: grade(simple('shelf', M((500, 400, 1.5), (960, 560, 1.15), u), [P('old', dy=600 * (1 - ease(ramp(t, 321.3, 322.0))))]), t)); ev('box', 321.8)
shot(324.15, 'F24', lambda t, u: grade(label(tapev(t, M((960, 560, 1.2), (960, 600, 1.5), u), old=True), '96,000', t, T('Ninety', 324.1), y=900, size=190), t)); ev('tapeclick', 324.15)
MTH = [('1 an hour', 327.1, 300), ('x 24 hours', 327.5, 420), ('x 365 days', 327.9, 540), ('x 11 years', 328.3, 660), ('= 96,360', 329.55, 820)]
shot(326.95, 'F25', lambda t, u: grade(filev(M((960, 540, 1.1), (960, 600, 1.25), u), [P('ours')] + [write_fn(640, y, s_, ramp(t, t0, t0 + .35), 66 if i < 4 else 92, (40, 50, 90) if i < 4 else (190, 40, 36)) for i, (s_, t0, y) in enumerate(MTH)]), t)); ev('pen', 327.1); ev('pen', 328.3); ev('ding', 329.7)
shot(330.65, 'F26', lambda t, u: grade(watchv(t, M((1280, 480, 1.5), (1320, 460, 1.8), u), ['i_wide' if t < 331.9 else 'i_off'], hm=(12, 20)), t))
def two(t, cam, k=0.0): return planv(t, cam, [wave_fn(t, 260, 1660, lerp(360, 540, k), 210, (150, 230, 255), 21, ramp(t, 333.5, 334.3), 8), wave_fn(t, 260, 1660, lerp(740, 540, k), 210, (255, 190, 110), 21, ramp(t, 333.9, 334.7), 8), lt(270, 190, 'TONIGHT', 54, (150, 230, 255), FCB, 1 - k, 'lm'), lt(270, 910, '11 YEARS AGO', 54, (255, 190, 110), FCB, 1 - k, 'lm'), lt(960, 860, 'SAME VOICE', 150, WARMT, FI, slam(t, 336.9))])
shot(333.35, 'F27', lambda t, u: grade(two(t, M((960, 540, 1.0), (960, 560, 1.1), u), ease(ramp(t, 336.2, 336.8))), t)); ev('hum', 336.8)
shot(337.3, 'F28', lambda t, u: grade(fadeout(closev(t, M((960, 560, 1.5), (960, 530, 1.9), u), 'i_fear', (.9, .9, 1)), t, 'c5i2'), t, vig=.95))

# ================================================================ 6 EMPTY
ch(6, 'EMPTY')
ev('clack', 340.6)
shot(340.4, 'G01', lambda t, u: grade(numv(t, M((860, 420, 1.4), (900, 380, 1.5), u), 1, '2', T('Two', 341.2), .4), t))
CL6 = ev('clack', 342.3)
shot(342.2, 'G02', lambda t, u: grade(roomv(t, M((960, 420, 1.4), (960, 400, 1.6), u), mid=[climb(t, 343.3, 1.0, a=.28)], hm=(2, 0), dark_=.4), t, shake=5 * pulse(t, CL6, CL6 + .2)))
shot(345.0, 'G03', lambda t, u: grade(roomv(t, M((1060, 560, 1.4), (1160, 620, 1.5), u), hm=(2, 0), dark_=.4, front=[C('lp', lerp(960, 1290, ramp(t, 345.2, 347.4)), lerp(470, 800, ramp(t, 345.2, 347.4) ** 1.4), 1.2, .28 * (1 - ramp(t, 346.0, 347.3)))]), t)); ev('breath', 346.2)
shot(348.5, 'G04', lambda t, u: grade(bignum(closev(t, M((960, 560, 1.4), (960, 545, 1.6), u), 'i_listen', (.84, .88, 1.0)), '1', t, T('One', 350.7)), t))
CL7 = ev('clack', 352.35)
shot(351.45, 'G05', lambda t, u: grade(clockv(t, 3, CL7, M((960, 540, 1.1), (960, 540, 1.35), u)), t, shake=9 * pulse(t, CL7, CL7 + .2)))
shot(353.25, 'G06', lambda t, u: grade(watchv(t, M((960, 520, 1.1), (960, 480, 1.3), u), ['b_wait', 'i_wide'], hm=(3, 0), kw=dict(dark_=.4)), t))
shot(355.15, 'G07', lambda t, u: grade(roomv(t, M((960, 380, 1.7), (960, 340, 2.9), u), dark_=.5), t, vig=.95))
shot(357.85, 'G08', lambda t, u: grade(watchv(t, M((960, 460, 1.3), (960, 440, 1.4), u), ['b_wait', 'i_wide'], hm=(3, 0), kw=dict(dark_=.4)), t))
def spin(t, a, b, t0, t1): m = lerp(a, b, ease(ramp(t, t0, t1))); return simple('clockw', CAM0, [clock_fn(960, 540, 400, 3, m, (t * 200) % 60)]) * np.array(COLD, np.float32)
shot(358.85, 'G09', lambda t, u: grade(spin(t, 0, 10, 359.0, 359.9), t)); ev('ticks', 359.0); ev('ticks', 360.9)
shot(360.65, 'G10', lambda t, u: grade(spin(t, 10, 30, 360.8, 361.8), t))
shot(362.55, 'G11', lambda t, u: grade(closev(t, M((960, 560, 1.4), (960, 550, 1.55), u), 'b_laugh', dx=8 * math.sin(t * 14)), t))
shot(364.3, 'G12', lambda t, u: grade(closev(t, M((960, 560, 1.55), (960, 550, 1.75), u), 'b_cry', pcs=[P('tear', dy=60 * ((t - 364.3) * .6 % 1), alpha=1 - ((t - 364.3) * .6 % 1))]), t))
shot(367.5, 'G13', lambda t, u: grade(tally(t, M((960, 560, 1.1), (960, 560, 1.0), u), 366.3), t))
shot(369.55, 'G14', lambda t, u: grade(topv(t, M((960, 540, 1.3), (960, 540, 1.0), u)), t))
OVR = ev('boom', T('over', 371.8))
shot(371.3, 'G15', lambda t, u: grade(label(watchv(t, M((640, 480, 1.3), (600, 470, 1.45), u), ['b_laugh', 'i_look'], hm=(3, 32)), "IT'S OVER!", t, OVR, y=930, size=150), t))
shot(372.85, 'G16', lambda t, u: grade(watchv(t, M((1300, 520, 1.5), (1380, 560, 1.8), u), ['i_look'], hm=(3, 33)), t))
def manywaves(t, cam): return planv(t, cam, [wave_fn(t, 200, 1720, 150 + i * 112, 130, (150, 230, 255) if i % 2 else (255, 190, 110), 21, ramp(t, 375.3 + i * .32, 375.7 + i * .32), 5) for i in range(8)])
shot(375.2, 'G17', lambda t, u: grade(manywaves(t, M((960, 540, 1.0), (960, 540, 1.12), u)), t))
shot(380.1, 'G18', lambda t, u: grade(closev(t, M((960, 560, 1.4), (960, 540, 1.6), u), 'i_up', (.9, .92, 1)), t))
shot(382.65, 'G19', lambda t, u: grade(examv(t, M((1000, 620, 1.7), (960, 580, 1.3), u), bones=1, lungs=1, stom=1), t))
shot(385.3, 'G20', lambda t, u: grade(roomv(t, M((1390, 740, 1.5), (1390, 760, 1.9), u), front=[ghost(t, .3)], hm=(2, 0), dark_=.3), t))
CPY = lambda t, t0: gymv(t, CAM0, [seg_fn([(60, 830), (1860, 830)], 1, INK, 7)] + copyrow(t, t0, 7, .36))
[ev('pop', 388.7 + i * .36) for i in range(7)]
shot(388.6, 'G21', lambda t, u: grade(CPY(t, 388.65), t))
shot(391.6, 'G22', lambda t, u: grade(glassv(t, M((960, 540, 1.3), (960, 540, 1.0), u), 2, plain=True), t))
ONE = ev('boom', T('one', 393.3))
def G23(t, u): a = glassv(t, CAM0, 2, plain=True); a = lightmul(a, [(960, 620, 250 - 60 * ramp(t, 393.2, 394), 1.1)], CAM0, .03); return grade(label(a, 'ONE MAN', t, T('man', 393.7), y=960, size=140), t, vig=1.0)
shot(393.15, 'G23', G23)
def agorav(t, cam, man=True, pcs=(), lampk=1.0, mx=0, lean=0):
    ps = [P('jback')] + [P('jar')] + ([P('crate', dy=-10)] if man == 'in' or pcs else []) + ([P('m_walk', dx=mx, dy=-5 * abs(math.sin(t * 5)))] if man is True else [P('m_in', dy=-60 - 20 * lean, dx=10 + lean * 40, rot=lean * 13, pivot=(690, 900))] if man == 'in' else []) + list(pcs); a = arr(compose('agora', cam, pp(ps))) * np.array([.8, .84, 1.0], np.float32); lx, ly = (710 + mx, 725) if man is True else (900 + lean * 60, 540 + lean * 90); glow(a, lx, ly, 150, (255, 190, 90), .5 * lampk * flick(t, 7), clamp(cam)); return a
shot(394.8, 'G24', lambda t, u: grade(agorav(t, M((860, 560, 1.0), (880, 580, 1.15), u), True, mx=lerp(-460, 60, ramp(t, 394.8, 396.5))), t)); ev('steps', 394.9)
shot(396.5, 'G25', lambda t, u: grade(agorav(t, M((860, 560, 1.2), (920, 480, 1.6), u), 'in', lean=ease(ramp(t, 396.9, 398.3))), t))
ev('whoosh', 399.2)
shot(398.7, 'G26', lambda t, u: grade(agorav(t, M((860, 600, 1.2), (780, 760, 1.6), u), None, pcs=[P('sandals', dy=-40, dx=55)], lampk=0), t, vig=.95))
shot(400.8, 'G27', lambda t, u: grade(gymv(t, CAM0, [seg_fn([(60, 830), (1860, 830)], 1, INK, 7)] + copyrow(t, 400.9, 7, .3)) * np.array([.9, .92, 1], np.float32), t)); [ev('pop', 400.9 + i * .3) for i in range(7)]
shot(403.1, 'G28', lambda t, u: grade(topv(t, M((960, 540, 1.4), (960, 540, 1.8), u), mute=.8), t))
shot(404.8, 'G29', lambda t, u: grade(closev(t, M((960, 560, 1.5), (900, 550, 1.6), u), 'i_side', (.94, .94, 1)), t))
shot(406.8, 'G30', lambda t, u: grade(fadeout(watchv(t, M((700, 520, 1.3), (560, 640, 1.9), u), [], chair=True, hm=(3, 40), pcs=[steam_fn(t, 700, 735, .8)], kw=dict(ladder=True, dark_=.3)), t, 'c6p6'), t)); ev('hit', T('empty', 407.7))

# ================================================================ 7 THE BOTTOM
ch(7, 'THE BOTTOM')
HK = dict(hm=(3, 41))
shot(409.75, 'H01', lambda t, u: grade(watchv(t, M((960, 540, 1.1), (880, 380, 1.9), u), ['i_back'], room=roomv(t, CAM0, ladder=True, front=[P('boyd_l', dy=-90)], dark_=.3, **HK), **HK), t))
MIC = ev('feedback', T('hits', 412.0) + .05)
shot(411.85, 'H02', lambda t, u: grade(watchv(t, M((1240, 560, 1.7), (1200, 560, 2.0), u), ['i_shout'], **HK), t, shake=12 * pulse(t, MIC, MIC + .3) + 3 * (t > 413.8)))
shot(415.3, 'H03', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 550, 1.8), u), 'i_fear'), t, shake=2))
shot(416.75, 'H04', lambda t, u: grade(roomv(t, M((860, 420, 1.6), (880, 380, 1.9), u), ladder=True, front=[P('boyd_in', dy=-60)], dark_=.5, **HK), t))
shot(417.95, 'H05', lambda t, u: grade(rimv(t, M((560, 400, 1.6), (540, 390, 1.8), u), 'b_back', False), t))
shot(420.0, 'H06', lambda t, u: grade(rimv(t, M((820, 500, 1.1), (960, 560, 1.4), u), 'b_smile'), t))
shot(421.5, 'H07', lambda t, u: grade(closev(t, M((960, 560, 1.6), (960, 540, 2.0), u), 'i_fear', (.72, .78, .95)), t, vig=1.0))
shot(423.5, 'H08', lambda t, u: grade(label(topv(t, M((960, 540, 1.3), (960, 540, 1.9), u)), 'NOBODY CAN', t, tw('nobody', 423.7), y=940, size=120), t))
shot(425.7, 'H09', lambda t, u: grade(filev(M((960, 540, 1.2), (900, 600, 1.6), u), [P('blank'), lt(580, 380, 'Looked inside. Saw:', 46, INK, FCB, 1, 'lm')] + [lt(620, 480 + i * 84, s_, 46, INK, FCB, ramp(t, t0, t0 + .12), 'lm') for i, (s_, t0) in enumerate((('Dark hole.', 427.2), ('Dark hole.', 427.8), ('Dark hole.', 428.4), ('Nothing else.', 429.9)))]), t)); [ev('type', x) for x in (427.2, 427.8, 428.4, 429.9)]
shot(431.6, 'H10', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 545, 1.8), u), 'b_down', lerp3((.62, .66, .8), (1.1, .96, .72), ramp(t, 433.4, 434.8))), t, vig=1.0))
shot(434.0, 'H11', lambda t, u: grade(topv(t, M((960, 540, 1.5), (960, 540, 2.6), u), glowin=ramp(t, 434.1, 434.8), r=16), t, vig=.95)); ev('chime', 434.45)
shot(435.5, 'H12', lambda t, u: grade(label(hopev(t, M((1060, 720, 1.6), (1100, 810, 2.4), u), 1), 'HOPE', t, T('hope', 438.3), y=900, size=150, col=(255, 226, 150)), t, vig=.95)); ev('boom', 438.4)
shot(439.3, 'H13', lambda t, u: grade(rimv(t, M((900, 540, 1.1), (1000, 560, 1.35), u), 'b_smile', False, glowin=.75 + .1 * math.sin(t * 2)), t, vig=.95))
shot(442.55, 'H14', lambda t, u: grade(topv(t, M((960, 540, 2.6), (960, 540, 4.2), u), glowin=1, r=22), t, vig=.95))
ev('creak', 444.95)
def ladrock(t): return 5 * math.sin((t - 444.8) * 7) * ramp(t, 444.9, 445.2)
shot(444.75, 'H15', lambda t, u: grade(roomv(t, M((860, 480, 1.3), (880, 460, 1.5), u), front=[P('ladder', rot=ladrock(t), pivot=(600, 1000)), P('boyd_in', dy=-60, rot=ladrock(t) + 20 * ramp(t, 445.6, 446.2), dx=50 * ramp(t, 445.6, 446.2), pivot=(700, 800))], dark_=.5, glowin=.3, **HK), t))
TOR = ev('torch', 448.0); ev('whoosh', 446.3)
def H16(t, u): k = ramp(t, 447.2, TOR); y = lerp(250, 1000, k * k); a = roomv(t, M((800, 560, 1.2), (760, 640, 1.35), u), front=[P('ladder', rot=3 * math.sin((t - 446) * 6) * (1 - ramp(t, 446.2, 447.8)), pivot=(600, 1000)), P('torch', set_='rim', dx=520 - 960 + 120 * (1 - k) + 110 * ramp(t, TOR, TOR + .5), dy=y - 540, rot=500 * k + 40 * ramp(t, TOR, TOR + .5), s=.95, pivot=(960, 540)) if t > 447.2 else None], dark_=.6, **HK); return grade(a, t, shake=6 * pulse(t, TOR, TOR + .12))
shot(446.25, 'H16', H16)
shot(448.65, 'H17', lambda t, u: grade(watchv(t, M((960, 520, 1.1), (960, 500, 1.2), u), ['i_back'], room=roomv(t, CAM0, ladder=True, dark_=.5, **HK), **HK), t))
ev('rumble', 450.5)
def H18(t, u): k = ramp(t, 450.5, 452.4); g = np.random.default_rng(6); drops = fn(lambda cv, cm: [dell(cv, cm, g.uniform(0, 1920), (g.uniform(0, 600) + (t - 450.5) * g.uniform(500, 900)) % 1100, g.uniform(8, 26), g.uniform(6, 16), (196, 212, 224)) for _ in range(40)] if t > 450.7 else None); return grade(roomv(t, M((960, 600, 1.15), (960, 560, 1.05), u), front=[P('ladder', rot=2.5 * math.sin(t * 30) * k, pivot=(600, 1000)), drops], jar=(4 * math.sin(t * 41) * k, 0, 0), dark_=.4, **HK), t, shake=4 + 12 * k)
shot(450.35, 'H18', H18)
FL2 = ev('boom', T('Flood', 453.6) + .05)
shot(452.3, 'H19', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 540, 1.9), u), 'i_fear', (.9, .86, .9)), t, shake=6))
shot(FL2, 'H20', lambda t, u: grade(filev(M((860, 540, 2.0), (760, 550, 3.0), u), [P('flood'), ul(t, 575, 860, 600, FL2 - .5, .1)]), t, shake=16 * pulse(t, FL2, FL2 + .25) + 4))
RO2 = ev('flood', 455.05); ROAR = 454.95
def bigpour(t, cam, n=60): I, O = pour(t, ROAR - .2, n, 7); return roomv(t, cam, mid=I + rimfull(t, 7), front=[P('ladder', rot=-70 * ramp(t, 455.3, 455.9) ** 2, pivot=(600, 1000))] + O, dark_=.25, **HK)
shot(454.95, 'H21', lambda t, u: grade(bigpour(t, M((960, 480, 1.35), (960, 540, 1.0), u)), t, shake=18 * (1 - ramp(t, 455.9, 456.6)) + 4))
def H22(t, u): a = topv(t, M((960, 540, 1.3), (960, 540, 1.0), u), pcs=[P('hands', rot=t * 30, pivot=(960, 540)), P('hands', rot=-t * 24 + 30, s=1.25, pivot=(960, 540)), P('hands', rot=t * 20 + 70, s=.7, pivot=(960, 540))]); return grade(a, t, shake=6)
shot(457.9, 'H22', H22)
shot(459.05, 'H23', lambda t, u: grade(facev(t, M((960, 540, 1.1), (960, 560, 1.4), u), 'm', (1, 1, 1.06)), t, shake=3))
def fillv(t, k):
    """the window filling up: the crowd rises behind the glass"""
    a = roomv(t, CAM0, dark_=.4, **HK); cv = img(a).convert('RGBA'); im, off = load('glass')[1]['mob%d' % (int(t * 6) % 3)]; draw(cv, im, off, P('m', dy=lerp(900, 0, k)), CAM0); draw(cv, im, off, P('m', dy=lerp(1300, 130, k), sx=-1.2, sy=1.2, pivot=(960, 1080)), CAM0); return arr(cv)
shot(461.0, 'H24', lambda t, u: grade(watchv(t, M((960, 540, 1.0), (960, 500, 1.15), u), ['i_back'], room=fillv(t, ease(ramp(t, 461.0, 463.0))), **HK), t, shake=7 * (1 - ramp(t, 463, 464)) + 2)); ev('thuds', 461.3)
shot(463.7, 'H25', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 545, 1.7), u), 'i_shut', (.8, .82, .95), dx=3 * math.sin(t * 24)), t))
shot(465.4, 'H26', lambda t, u: grade(glassv(t, M((960, 560, 1.25), (960, 600, 1.05), u), still=True, mute=.9), t, vig=.95))
shot(468.5, 'H27', lambda t, u: grade(glassv(t, M((700, 820, 2.0), (1300, 800, 2.3), u), 8), t, vig=.95)); ev('mumble_many', 468.6)
SWI = ev('switch', 475.05)
def switchv(t, cam): return lightmul(simple('button', (1480, 620, 2.2), ['swb', fn(lambda cv, cm: (dline(cv, cm, [(1480, 620), (1480, 530 if t >= SWI else 710)], (236, 230, 214), 44), dell(cv, cm, 1480, 620, 34, 34, (150, 156, 164)), dell(cv, cm, 1480, 800, 18, 18, (90, 230, 120) if t >= SWI else (90, 40, 40)))), lt(1480, 450, 'SPEAKER', 34, (236, 230, 214), FCB)]), [(1480, 620, 300, 1.0)], (1480, 620, 2.2), .25)
shot(471.45, 'H28', lambda t, u: grade(watchv(t, M((1280, 480, 1.3), (1360, 500, 1.6), u), ['i_sw'], room=fillv(t, 1), **HK), t))
shot(472.85, 'H29', lambda t, u: grade(closev(t, M((960, 560, 1.5), (960, 545, 1.75), u), 'i_fear', (.8, .82, .95)), t, vig=.95))
shot(474.75, 'H30', lambda t, u: grade(switchv(t, CAM0), t, shake=6 * pulse(t, SWI, SWI + .1)))
def numw(a, s, t, t0, y=930, size=170): return label(a, s, t, t0, y=y, size=size, col=(255, 226, 150))
shot(475.68, 'H31', lambda t, u: grade(numw(glassv(t, M((960, 560, 1.0), (960, 600, 1.15), u), 8), '20,000,000', t, T('Twenty', 475.6)), t, shake=3)); ev('voices', 475.7)
shot(477.05, 'H32', lambda t, u: grade(facev(t, M((960, 560, 1.1), (960, 620, 1.7), u), 'm', (1, 1, 1.06)), t, shake=2))
shot(480.9, 'H33', lambda t, u: grade(numw(glassv(t, M((960, 700, 1.5), (960, 560, 1.0), u), 8), '19,999,999', t, 481.1), t, shake=4))
shot(483.3, 'H34', lambda t, u: grade(fadeout(closev(t, M((960, 540, 1.9), (960, 520, 2.2), u), 'i_fear', (.66, .7, .86)), t, 'c7b3', .5), t, vig=1.0))

# ================================================================ END
shot(485.5, 'I01', lambda t, u: grade(xfade(BLACK, label(watchv(t, M((960, 520, 1.1), (960, 500, 1.2), u), ['b_say', 'i_arr'], hm=(9, 52)), 'OURS', t, T('ours', 486.9), y=930, size=130), ramp(u, 0, .4)), t))
shot(487.85, 'I02', lambda t, u: grade(roomv(t, M((960, 560, 1.3), (960, 540, 1.15), u)), t))
shot(488.9, 'I03', lambda t, u: grade(roomv(t, CAM0, fire=ramp(t, 488.9, 489.2)), t, shake=4)); ev('fire', 488.95)
shot(489.75, 'I04', lambda t, u: grade(facev(t, M((960, 600, 1.6), (960, 620, 1.9), u)), t)); ev('mumble', 489.8)
shot(491.05, 'I05', lambda t, u: grade(examv(t, M((960, 560, 1.2), (960, 580, 1.4), u), bones=1, lungs=1, stom=1), t))
shot(493.45, 'I06', lambda t, u: grade(filev(M((960, 540, 1.1), (900, 760, 1.5), u), [P('last')]), t))
shot(494.8, 'I07', lambda t, u: grade(roomv(t, M((960, 540, 1.0), (960, 420, 1.5), u), mid=[climb(t, 497.3, 1.0)], hm=(5, 0), dark_=.5), t)); ev('scrape', 497.3)
def I08(t, u): n = int(20_000_000 * (1 - ramp(t, 499.0, 502.6) ** 2)); a = roomv(t, M((960, 480, 1.3), (960, 440, 1.5), u), hm=((t * 9) % 12, (t * 540) % 60), dark_=.6); return grade(label(label(a, f'{n:,}', t, 499.0, y=300, size=150, col=(255, 226, 150)), '2,300 YEARS', t, T('two', 500.5), y=950, size=150), t)
shot(498.85, 'I08', I08); ev('ticks', 499.0); ev('ticks', 500.9)
shot(503.0, 'I09', lambda t, u: grade(simple('band_', M((1500, 560, 1.35), (970, 560, 1.75), u), ['boyd']) * lerp(1, .8, ramp(t, 503, 506)), t, vig=.95))
shot(506.8, 'I10', lambda t, u: grade(closev(t, M((960, 560, 1.4), (960, 545, 1.6), u), 'n_tired', (.94, .94, 1)), t))
shot(509.8, 'I11', lambda t, u: grade(fadeout(roomv(t, M((800, 560, 1.15), (880, 460, 1.4), u), front=[P('ladder', dx=lerp(-420, 0, ease(ramp(t, 509.9, 510.9))))], dark_=.55, glowin=.3), t, 'c8p2', .4), t, vig=.95)); ev('ladder', 510.9)
shot(511.6, 'BLK', lambda t, u: grade(BLACK.copy(), t))
RULE_T = ev('stamp', 512.0); R1, R2 = 'RULE 019', "IF IT GOES QUIET, DON'T LOOK IN."
def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k: text(cv, CAM0, 960, 480, R1, 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k); text(cv, CAM0, 960, 610, R2, 78, (236, 230, 216), FI, alpha=ramp(t, RULE_T + .4, RULE_T + .7))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))
shot(511.85, 'RULE', RULE)
TAIL_T = S_('c9p1') - .1; [ev('tick_far', E_('c9p1') + x) for x in (2.5, 5.5, 8.5)]
def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, TAIL_T + 0.1, TAIL_T + 1.1))
    text(cv, CAM0, 960, lerp(480, 930, k), R1, lerp(120, 44, k), (220, 36, 36), FI); text(cv, CAM0, 960, lerp(610, 980, k), R2, lerp(78, 30, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)
shot(TAIL_T, 'TAIL', TAIL)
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
