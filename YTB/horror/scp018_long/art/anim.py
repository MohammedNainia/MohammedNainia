"""The paper animator for SCP-018 SUPER BALL (long-form, 16:9, 1920x1080). Pieces from sets.py; the ball, its red line, dents,
water, sand, the blue plan, numbers and all light are drawn live. Engine from episodes 2 to 17.
Shots follow ../shotlist.txt; times come from the narration (voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)
    py anim.py --events        ->  ../events.json: the times of every bounce, splash, slam and stamp, for the sound mix"""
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




# ================================================================ SCP-018: the views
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


# ================================================================ SCP-018: things drawn live
RB, RBD, RBL = (214, 40, 38), (120, 16, 20), (255, 150, 140); PAPERC = (238, 226, 206); INK = (40, 36, 34); PLW = (226, 238, 250); PLR = (255, 96, 86)
NITE = (.62, .68, .92)


def lay_line(cv, pts, rgb, w, a):
    if len(pts) < 2 or a <= 0: return
    l = Image.new('RGBA', (W, H), tuple(rgb) + (0,)); ImageDraw.Draw(l).line(pts, fill=tuple(rgb) + (int(a),), width=max(1, int(w)), joint='curve'); cv.alpha_composite(l)


def where(t, K):
    """K: [(time, x, y, apex)]: the ball touches something at each time. apex: how high the arc after it rises, 'f' = a fall from rest"""
    if t <= K[0][0]: return K[0][1:3]
    for a, b in zip(K, K[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); x = lerp(a[1], b[1], u)
            return (x, lerp(a[2], b[2], u * u)) if a[3] == 'f' else (x, lerp(a[2], b[2], u) - 4 * a[3] * u * (1 - u))
    return K[-1][1:3]


def ball_art(cv, cam, x, y, r, sq=1.0, rot=0.0):
    c = clamp(cam); dell(cv, cam, x, y, r * 1.13 / sq ** .5 + 1.5, r * 1.13 * sq + 1.5, PAPERC); dell(cv, cam, x, y, r * 1.06 / sq ** .5, r * 1.06 * sq, RBD); dell(cv, cam, x, y, r / sq ** .5, r * sq, RB)
    pts = [(x + math.cos(rot) * q * r * .9 - math.sin(rot) * .28 * r * (1 - q * q), y + math.sin(rot) * q * r * .9 * sq + math.cos(rot) * .28 * r * (1 - q * q)) for q in np.linspace(-1, 1, 9)]; dline(cv, cam, pts, (176, 28, 28), max(1.2, r * .09)); dell(cv, cam, x - r * .34, y - r * .38 * sq, r * .24, r * .17, RBL)


def ball_fn(t, K, r=24, trail=.3, keep=0.0, show=True, dust=True, w=.55, ka=110):
    """the ball on its path, a red line behind it (trail seconds), a thin older line (keep seconds)"""
    def f(cv, cam):
        c = clamp(cam); t0 = K[0][0]
        def line(sec, ww, a):
            s0 = max(t0, t - sec); s1 = min(t, K[-1][0])
            if s1 <= s0: return
            ts = sorted(set(list(np.linspace(s0, s1, max(3, int((s1 - s0) * 90)))) + [k[0] for k in K if s0 < k[0] < s1])); lay_line(cv, [to_screen(*where(q, K), c) for q in ts], RB, ww * c[2], a)
        if keep: line(keep, r * .22, ka)
        if trail: line(trail, r * w * 1.5, 90); line(trail * .5, r * w, 210)
        if dust:
            for k in K[1:]:
                u = (t - k[0]) / .22
                if 0 <= u < 1 and k[3] != 0.0001: [dline(cv, cam, [(k[1] + math.cos(q) * r * (1.2 + u * 1.6), k[2] + math.sin(q) * r * (1.2 + u * 1.6)), (k[1] + math.cos(q) * r * (1.6 + u * 3), k[2] + math.sin(q) * r * (1.6 + u * 3))], (255, 240, 214), r * .16 * (1 - u) + .5) for q in np.arange(.2, 6.28, .785)]
        if show: x, y = where(t, K); m = min([abs(t - k[0]) for k in K[1:]] or [9]); ball_art(cv, cam, x, y, r, lerp(.62, 1.0, min(1, m / .05)) if len(K) > 1 else 1.0, t * 7 if K[0][0] < t < K[-1][0] else .4)
    return fn(f)


def rico(box, t0, d0, q, n, seed, start=None, dmin=.012):
    """a ball loose in a room: n hits on the walls, every gap q times the last"""
    x0, y0, x1, y1 = box; g = np.random.default_rng(seed); K = [(t0,) + (start or (lerp(x0, x1, .5), y1)) + (0,)]; t = t0; d = d0; side = 3
    for i in range(n):
        t += max(d, dmin); d *= q; side = int(g.choice([s for s in range(4) if s != side])); u = g.uniform(.12, .88)
        K.append((t,) + ((x0, lerp(y0, y1, u)), (lerp(x0, x1, u), y0), (x1, lerp(y0, y1, u)), (lerp(x0, x1, u), y1))[side] + (0,))
    return K


def dent_fn(t, items, r=26, col=(52, 58, 64), hi=(196, 204, 210)):
    """round dents that appear at their times"""
    def f(cv, cam):
        for t0, x, y in items:
            if t >= t0: k = slam(t, t0, .06); dell(cv, cam, x, y, r * 1.25 * k, r * 1.25 * k, hi); dell(cv, cam, x + r * .1, y + r * .1, r * 1.05 * k, r * 1.05 * k, col); dell(cv, cam, x + r * .3, y + r * .35, r * .55 * k, r * .5 * k, tuple(min(255, v + 34) for v in col))
    return fn(f)


def splash_fn(t, t0, x, y, r=1.0, col=(226, 240, 248)):
    """a crown of water and rings"""
    def f(cv, cam):
        u = t - t0
        if u < 0: return
        c = clamp(cam)
        for i in range(4):
            v = u - i * .28
            if 0 < v < 3: sx, sy = to_screen(x, y, c); R_ = (30 + v * 190) * r * c[2]; l = Image.new('RGBA', (W, H), col + (0,)); ImageDraw.Draw(l).ellipse((sx - R_, sy - R_ * .2, sx + R_, sy + R_ * .2), outline=col + (int(200 * (1 - v / 3)),), width=max(2, int(6 * r * c[2] * (1 - v / 3)))); cv.alpha_composite(l)
        if u < 1.1:
            g = np.random.default_rng(5)
            for i in range(26): a = g.uniform(-1, 1); v = g.uniform(300, 760) * r; px = x + a * 260 * r * u; py = y - v * u + 900 * r * u * u; q = g.uniform(5, 15) * r; (dell(cv, cam, px, py, q, q * 1.3, col) if py < y + 8 else None)
            h = 300 * r * math.sin(min(1, u / .7) * math.pi); (poly_fn([(x - 60 * r, y), (x - 20 * r, y - h * .7), (x, y - h), (x + 20 * r, y - h * .7), (x + 60 * r, y)], col, 230)['fn'](cv, cam) if h > 4 else None)
    return fn(f)


def seg_fn(pts, k=1.0, rgb=PLW, w=7, dash=0):
    """a drawn line, k of it finished"""
    def f(cv, cam):
        if k <= 0: return
        L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L) * min(1, k); out = [pts[0]]
        for (a, b), l in zip(zip(pts, pts[1:]), L):
            if tot <= 0: break
            q = min(1, tot / max(l, 1e-6)); out.append((lerp(a[0], b[0], q), lerp(a[1], b[1], q))); tot -= l
        if dash: [dline(cv, cam, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)], rgb, w) for a, b in zip(out, out[1:])]
        else: dline(cv, cam, out, rgb, w)
    return fn(f)


def rectp(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
def arcp(x0, x1, y, h, n=26): return [(lerp(x0, x1, u), y - 4 * h * u * (1 - u)) for u in np.linspace(0, 1, n)]
def pball(x, y, r=26): return fn(lambda cv, cam: ball_art(cv, cam, x, y, r))
def lt(x, y, s, size, col=PLW, font=FI, alpha=1.0, anchor='mm'): return live_text(x, y, s, size, col, font, anchor, alpha)
def wind_fn(t, x0, y0, x1, y1, n=16, seed=4, col=(210, 226, 244), a=120, v=700):
    def f(cv, cam):
        g = np.random.default_rng(seed); c = clamp(cam)
        for i in range(n): L = g.uniform(60, 190); x = x0 + (g.uniform(0, x1 - x0) - t * v * g.uniform(.6, 1.2)) % (x1 - x0); y = g.uniform(y0, y1); lay_line(cv, [to_screen(x, y, c), to_screen(x + L, y + 4, c)], col, 4 * c[2], a)
    return fn(f)


def shafts(a, pts, cam, ang=.5, k=.3, L=900, r=17, col=(206, 220, 255)):
    """thin beams of light through round holes"""
    l = Image.new('RGBA', (W, H), col + (0,)); d = ImageDraw.Draw(l); c = clamp(cam)
    for i, (x, y) in enumerate(pts): q = ang + .1 * math.sin(i * 2.1); u, v = math.cos(q), math.sin(q); d.polygon([to_screen(*p, c) for p in ((x - v * r, y + u * r), (x + v * r, y - u * r), (x + u * L + v * r * 1.7, y + v * L - u * r * 1.7), (x + u * L - v * r * 1.7, y + v * L + u * r * 1.7))], fill=col + (int(255 * k),))
    m = np.asarray(l.filter(ImageFilter.GaussianBlur(5 * c[2])).getchannel('A'), np.float32)[..., None] / 255; return 255 - (255 - a) * (1 - m * np.array(col, np.float32) / 255)


def tag(a, s, t, t0, col=(255, 236, 206)):
    k = slam(t, t0, .12)
    if k <= 0: return a
    cv = img(a).convert('RGBA'); f = ImageFont.truetype(FI, 130); w = f.getlength(s); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((90, 70, 150 + w, 240), fill=(10, 8, 8, int(190 * k))); cv.alpha_composite(lay); text(cv, CAM0, 120 + w / 2, 152, s, 130 * lerp(1.35, 1, k), col, FI, alpha=k); return arr(cv)


# ================================================================ the views
TABLE, FLOOR = 610, 890; BX = 978                                        # the bench top, the workshop floor, the ball on the edge
def shopv(t, cam, man='stand', pcs=(), ring=False, boot=True, front=()):
    j = 5 * math.sin(t * 60) if ring and (t % 1.0) < .62 else 0
    cv = compose('shop', cam, pp([P('bench'), 'boot' if boot else None, 'pbase', P('pset', dy=-abs(j), rot=j * .5, pivot=(1150, 560)), 'lamp', man] + list(pcs))); a = arr(cv); c = clamp(cam); a = lightmul(a, [(960, 360, 520, .95), (1250, 560, 420, .35), (405, 340, 200, .2)], cam, .28); glow(a, 960, 240, 70, (255, 226, 160), .8, c); return a
def warev(t, cam, men=('w0', 'l0', 'l1'), pcs=(), hole=False, dust=0.0):
    cv = compose('ware', cam, pp((['hole'] if hole else []) + list(men) + list(pcs))); a = arr(cv)
    if hole: a = lightmul(a, [(960, 540, 900, .55), (960, 900, 260, .5)], cam, .3); a = shafts(a, [(964, 76)], cam, 1.57, .34, 940, 40, (255, 246, 214))
    return a
def streetv(t, cam, men=('v0', 'v1'), pcs=(), smash=False): return arr(compose('street', cam, pp(['sign'] + list(men) + ['car'] + (['smash'] if smash else []) + list(pcs))))
def simple(s, cam, pcs=()): return arr(compose(s, cam, pp(pcs)))
def clawv(t, cam, k=1.0, ball=True, drop=0.0):
    o = (1 - k) * 34; bl = pball(960, 578, 178) if ball else None
    a = arr(compose('claw', cam, pp([bl, P('j0', rot=o), P('j1', rot=-o), 'arm', fn(lambda cv, cm: dell(cv, cm, 1118, 868 + max(0, drop - .5) ** 2 * 900, 13, 13 + min(1, drop * 2) * 12, (150, 186, 128))) if drop > 0 else None]))); glow(a, 830, 360, 330, (255, 246, 226), .16, clamp(cam)); return a
def tankv(t, cam, d=None, tiny=True, extra=()):
    return arr(compose('tank', cam, pp(['box', 'tiny' if tiny else None] + ([P('d0', dy=d), P('d1', dy=d + 40)] if d is not None else []) + ['veil'] + list(extra))))
def slamv(t, cam, k=1.0, dents=(), sign=True, dark_=0.0):
    a = arr(compose('slamd', cam, pp(['sign' if sign else None, P('leaf', sx=max(.02, k), pivot=(700, 540)), dent_fn(t, dents) if dents else None]))); return a
def hangarv(t, cam, men=('h', 'n'), pcs=(), stand=True, night=0.0, bags=True):
    a = arr(compose('hangar', cam, pp(list(men) + ['bags' if bags else None, 'stand' if stand else None] + list(pcs))))
    if night: a = a * lerp3((1, 1, 1), (.34, .4, .62), night); [glow(a, x, 375, 70, (150, 180, 255), .3 * night, clamp(cam)) for x in (450, 650, 1270, 1470)]
    return a
def bunkv(t, cam, h, n, bags=True, sh=0): return arr(compose('bunk', cam, pp([h, n, 'bags' if bags else None])))
def screenv(t, cam, s, col=(130, 255, 170), old=()):
    def scan(cv, cm):
        c = clamp(cm); d = ImageDraw.Draw(cv); [d.line([to_screen(344, y, c), to_screen(1576, y, c)], fill=(24, 44, 38, 255), width=2) for y in range(200, 850, 16)]
    a = arr(compose('screen', cam, [fn(scan), lt(960, 500, s, 330, col), lt(960, 740, 'KM/H', 90, tuple(int(v * .7) for v in col), FCB)] + [lt(430 + i * 200, 262, o, 60, (70, 150, 100), FCB) for i, o in enumerate(old)])); glow(a, 960, 520, 420, (90, 220, 140), .2, clamp(cam)); return a
def officev(t, cam, who='think', pcs=(), ph=True):
    a = arr(compose('office', cam, pp([who, 'desk', 'pb', 'ps' if ph else None] + list(pcs)))); a = lightmul(a, [(1130, 660, 420, 1.0), (415, 300, 260, .25)], cam, .34); glow(a, 1250, 560, 60, (255, 226, 160), .8, clamp(cam)); return a
def notev(t, cam, pcs=()): return lightmul(simple('note', cam, pcs), [(960, 520, 620, .75)], cam, .4)
def closev(t, cam, face, tint_=(1, 1, 1), pcs=(), dx=0): return tint(simple('close', cam, [P(face, dx=dx, dy=1.6 * math.sin(t * 2.1))] + list(pcs)), tint_)
def corrv(t, cam, men=(), door=1.0, pcs=(), alarm=True, dents=()):
    a = arr(compose('corr', cam, pp([P('leaf', sx=max(.03, door), pivot=(196, 540)), dent_fn(t, dents, 20) if dents else None] + list(men) + list(pcs)))); k = .5 + .5 * math.sin(t * 5) if alarm else 0; a = lightmul(a, [(1130, 200, 560, .5 + .35 * k), (600, 500, 520, .4)], cam, .34); a = a * np.array([1.06, .86, .84], np.float32) if alarm else a; glow(a, 1130, 160, 90, (255, 70, 50), .35 + .5 * k, clamp(cam)); return a
def planv(t, cam, pcs): return simple('plan', cam, pcs)
def gymv(t, cam, pcs): return simple('gym', cam, pcs)
def storev(t, cam, down=(0, 0, 0), pcs=()):
    a = arr(compose('store', cam, pp([P('b%d' % i, sy=1 - d * .7, sx=1 + d * .1, pivot=((395, 870, 1285)[i], 940)) for i, d in enumerate(down)] + list(pcs)))); return a * np.array([1.0, .9, .86], np.float32)
def sand_fn(t, ts, xs, seed=9):
    def f(cv, cam):
        for i, (t0, x) in enumerate(zip(ts, xs)):
            u = t - t0
            if 0 <= u < 1.3:
                g = np.random.default_rng(seed + i)
                for _ in range(40): a = g.uniform(-3.0, -.14); v = g.uniform(160, 620); q = g.uniform(3, 9); dell(cv, cam, x + math.cos(a) * v * u, 700 + math.sin(a) * v * u + 620 * u * u, q, q, (214, 188, 134))
    return fn(f)


def cracks(t, t0, x, y, n=9, L=150, col=(40, 34, 32), seed=1):
    k = ramp(t, t0, t0 + .12); g = np.random.default_rng(seed); out = []
    for i in range(n): a = i * 6.28 / n + g.uniform(-.2, .2); l = L * g.uniform(.6, 1.2); m = (x + math.cos(a) * l * .5 + g.uniform(-12, 12), y + math.sin(a) * l * .5 + g.uniform(-12, 12)); out.append(seg_fn([(x, y), m, (x + math.cos(a) * l, y + math.sin(a) * l)], k, col, 5))
    return out


# ================================================================ COLD OPEN
RING = lambda t: True
ev('ring', .1); ev('ring', 1.1)
def A01(t, u): return grade(shopv(t, M((960, 540, 1.0), (1040, 560, 1.18), u), 'reach', [pball(BX, TABLE - 24)], ring=True), t)       # a man reaches for a ringing phone
TIP = ev('tip', 4.0)
def sleeve(t, k): return [P('arm', dx=lerp(-34, 2, k), dy=2 * math.sin(t * 6))]
def A02(t, u): return grade(shopv(t, M((1010, 590, 2.2), (985, 585, 3.3), u), None, [pball(BX + 2 * math.sin(t * 20) * ramp(u, .6, 1), TABLE - 25, 25)] + sleeve(t, ease(u / CUR_D)), ring=True), t)       # a red ball on the edge of the bench
def A03(t, u): return grade(closev(t, M((960, 560, 1.5), (960, 540, 1.75), u), 'h_side', (1.02, .92, .78)), t, vig=.9)
HIT1 = ev('tok1', T('meter', 7.4)); K0 = [(5.2, BX - 60, TABLE - 25, 'f'), (HIT1, BX - 100, FLOOR - 25, 0)]
def A04(t, u): k = u / CUR_D; return grade(shopv(t, M((900, 660, 2.6), (890, 720, 3.0), u), None, [pball(BX - 40 - 20 * k, lerp(TABLE - 10, TABLE + 150, k * k), 25)]), t, vig=.9)      # it falls, slowly
TWO = tw('two', 9.0); HIT2 = ev('tok2', 10.25); FOUR = tw('four', 10.4); HIT3 = ev('tok2', 11.05); EIGHT = tw('eight', 11)
KA = [(6.6, BX - 60, TABLE - 25, 'f'), (HIT1, BX - 90, FLOOR - 25, 455), (HIT2, BX - 260, FLOOR - 25, 660), (HIT3, BX - 420, FLOOR - 25, 0)]
def mark(t, t0, y, s, x=1760): return lt(x, y, s, 74, (255, 236, 206), alpha=ramp(t, t0, t0 + .15))
def A05(t, u): return grade(tag(shopv(t, M((880, 600, 1.25), (840, 520, 1.1), u), None, [ball_fn(t, KA, 25, .5, 9)]), '2 M' if t >= TWO else '1 M', t, TWO if t >= TWO else HIT1 - .3), t, shake=4 * pulse(t, HIT1, HIT1 + .15))
KB = rico((190, 120, 1730, 868), HIT3, .42, .82, 60, 5, (BX - 420, FLOOR - 25), .014); [ev('tok3', k[0]) for k in KB[1:12]]
def A06(t, u): return grade(tag(shopv(t, M((840, 520, 1.0), (900, 500, 1.06), u), None, [ball_fn(t, KA[:3] + KB, 25, .4, 9)]), '4 M', t, FOUR), t, shake=6 * pulse(t, HIT2, HIT2 + .15))
def A07(t, u): k = ease(ramp(t, 12.2, 13.1)); a = tag(shopv(t, M((900, 500, 1.06), (960, 540, 1.3), u), None, [ball_fn(t, KB, 25, .25, 9, ka=190)]), '8 M!', t, EIGHT); return grade(xfade(a, WHITE, k ** 1.5), t, shake=12 * ramp(t, 11.6, 12.8))
ev('riser', 11.7)
KC = rico((120, 90, 1800, 990), 13.3, .62, .84, 26, 8, (300, 990)); [ev('tok2' if k[0] < 15 else 'tok3', k[0]) for k in KC[1:9]]
def A08(t, u): return grade(gymv(t, CAM0, [ball_fn(t, KC, 46, .22, 9)]), t, shake=4 * hits(t, [k[0] for k in KC[1:9]], .08))       # every time it touches something, it gets faster
CLP = ev('clamp', T('never', 16)); 
def A09(t, u): return grade(clawv(t, M((960, 560, 1.35), (960, 570, 1.8), u), ease(ramp(t, CLP - .18, CLP))), t, vig=.95, shake=6 * pulse(t, CLP, CLP + .2))
def A10(t, u): return grade(filev(M((960, 540, 1.0), (960, 400, 1.35), u), [P('blank')]), t)
SL0 = ev('slam', T('door', 22.3))
def A11(t, u): return grade(slamv(t, M((960, 540, 1.0), (960, 560, 1.25), u), 1 - .97 * (1 - ramp(t, SL0 - .22, SL0)) if t > 20.6 else .03), t, shake=14 * pulse(t, SL0, SL0 + .25))
def ul(t, x0, x1, y, t0, d=.5): return seg_fn([(x0, y), (lerp(x0, x1, .5), y + 4), (x1, y - 3)], ramp(t, t0, t0 + d), (206, 36, 34), 7)
def A12(t, u): return grade(filev(M((960, 560, 1.2), (850, 560, 1.75), u), [P('rule'), ul(t, 640, 1120, 582, tw('exactly', 25))]), t)
ST0 = ev('stamp', T('SCP', 27.8))
def A13(t, u): a, s = sheetv(t, M((960, 540, 1.0), (960, 540, 1.12), u), 'blank', stamps=[('st_title', ST0, (960, 540))]); return grade(a, t, shake=10 * s)
T_CH1, CH1 = chcard(1, 'ONE METER')

# ================================================================ 1 ONE METER
def B01(t, u): return grade(warev(t, M((960, 420, 1.0), (960, 640, 1.3), u), ('l0', 'w0', 'l1')), t)
def B02(t, u): return grade(warev(t, M((700, 780, 1.9), (900, 780, 2.1), u), ('l0', 'w0', 'l1')), t)
ev('rustle', 38.2)
def toysv(t, cam, k, ball=True): h = P('hand', dy=lerp(-560, 60, k)); return simple('toys', cam, ['back', 'junk', h, pball(958, 610 - 0, 58) if ball else None, 'front'] if not callable(ball) else ['back', 'junk', h, 'front'])
def B03(t, u): return grade(toysv(t, M((960, 540, 1.0), (960, 560, 1.12), u), ease(u / 1.9)), t)
def B04(t, u):                                                          # a red rubber ball
    k = ease(ramp(u, .2, 1.5)); return grade(simple('toys', M((960, 600, 1.35), (970, 420, 1.9), u), ['back', 'junk', pball(958, 610 - 300 * k, 58), P('hand', dy=60 - 300 * k), 'front']), t)
SIX = ev('tick', T('Six', 42))
def B05(t, u): x = 900; return grade(filev(M((900, 620, 1.35), (900, 650, 1.6), u), [P('meas'), pball(660 + 240, 760 - 120, 120), seg_fn([(780, 480), (1020, 480)], ramp(t, SIX + .3, SIX + .7), INK, 5), lt(900, 440, '6 CM', 66, (196, 30, 30), alpha=ramp(t, SIX + .4, SIX + .6))]), t)
NS = ev('boom', T('nineteen', 45)); KD = [(43.8 + i * .55, 260 + i * 200, 900, 300) for i in range(9)]; [ev('tok1', k[0]) for k in KD[1:7]]
def B06(t, u): return grade(label(gymv(t, CAM0, [ball_fn(t, KD, 44, .3, 9)]), '1969', t, NS, y=420, size=230), t)
def B07(t, u): return grade(closev(t, M((960, 560, 1.45), (960, 545, 1.65), u), 'w_smile', (1.0, .94, .84), [pball(1190, 830, 62)]), t)
HX, HY, GR = 962, 742, 978
W1 = ev('tok1', T('meter', 51)); W2 = ev('tok2', 53.72); W4 = ev('tok2', 54.85); W8 = ev('tok2', 56.35); W9 = ev('tok2', 57.75); W10 = ev('tok2', 59.1); W16 = ev('tok3', 60.75); ROOF = ev('crash', T('roof', 63))
KW = [(T('drops', 49), HX, HY, 'f'), (W1, HX, GR, 330), (W2, HX + 6, GR, 520), (W4, HX - 8, GR, 760), (W8, HX + 10, GR, 780), (W9, HX - 6, GR, 790), (W10, HX, GR, 800), (W16, HX, GR, 0), (ROOF, HX + 2, 72, 0), (ROOF + .25, HX + 4, -700, 0)]
def B08(t, u): return grade(warev(t, M((900, 760, 2.3), (930, 820, 2.3), u), pcs=[ball_fn(t, KW, 15, .3)]), t)       # he drops it
def B09(t, u): k = tw('two', 52.6); return grade(tag(warev(t, M((930, 760, 1.7), (940, 700, 1.5), u), ('w0u', 'l0', 'l1'), [ball_fn(t, KW, 15, .5, 5)]), '2 M' if t >= k else '1 M', t, k if t >= k else W1), t)
def B10(t, u): k = tw('eight', 55); return grade(tag(warev(t, M((950, 600, 1.4), (950, 480, 1.05), u), ('w0u', 'l0', 'l1'), [ball_fn(t, KW, 16, .5, 5)]), '8 M' if t >= k else '4 M', t, k if t >= k else tw('four', 54)), t, shake=4 * hits(t, [W4]))
ev('laugh', 56.9)
def B11(t, u): return grade(closev(t, M((960, 560, 1.4), (960, 545, 1.55), u), 'w_grin', (1.0, .94, .84), [ball_fn(t, [(56.3, 1330, 1050, 0), (56.7, 1330, -60, 0), (57.4, 1330, 1050, 0), (57.75, 1330, -60, 0), (58.4, 1330, 1050, 0)], 60, .3)]), t)
def B12(t, u): return grade(warev(t, M((950, 560, 1.12), (950, 540, 1.2), u), pcs=[ball_fn(t, KW, 16, .5, 3)]), t, shake=5 * hits(t, [W10, W9]))
def B13(t, u): return grade(tag(warev(t, path(t, [(60.1, (950, 700, 1.6)), (61.2, (950, 640, 1.5)), (ROOF - .1, (960, 260, 1.9)), (ROOF + .5, (960, 260, 2.0))]), ('w0u', 'u0', 'u1'), [ball_fn(t, KW, 17, .8, 3)] + (cracks(t, ROOF, 962, 76, L=110) if t > ROOF else [])), '16 M', t, tw('sixteen', 60)), t, shake=18 * pulse(t, ROOF, ROOF + .3))
def tiles(t, t0):
    def f(cv, cam):
        g = np.random.default_rng(3); u = t - t0
        for i in range(16): x = 962 + g.uniform(-1, 1) * 150 * u + g.uniform(-30, 30); y = min(980 + g.uniform(-8, 8), 90 + 620 * u * u + g.uniform(0, 60)); r = g.uniform(8, 18); q = t * g.uniform(2, 6) if y < 970 else i; dline(cv, cam, [(x - r * math.cos(q), y - r * math.sin(q)), (x + r * math.cos(q), y + r * math.sin(q))], (150, 84, 66), 9)
    return fn(f)
def B14(t, u): return grade(warev(t, M((960, 540, 1.0), (960, 600, 1.12), u), ('w0u', 'u0', 'u1'), [tiles(t, ROOF)], hole=True), t)     # nobody is laughing
KG = [(65.2, 300, 330, 'f'), (65.9, 340, 880, 330), (66.75, 620, 880, 200), (67.4, 860, 880, 118), (67.9, 1050, 880, 62), (68.3, 1200, 880, 30), (68.6, 1310, 880, 12), (68.8, 1390, 880, 0)]; [ev('tock', k[0]) for k in KG[1:6]]
def grey_ball(t, K, r=40):
    def f(cv, cam): x, y = where(t, K); lay_line(cv, [to_screen(*where(q, K), clamp(cam)) for q in np.linspace(K[0][0], max(K[0][0] + .01, min(t, K[-1][0])), 120)], (90, 96, 110), 6, 170); dell(cv, cam, x, y, r * 1.1, r * 1.1, PAPERC); dell(cv, cam, x, y, r, r, (112, 120, 136)); dell(cv, cam, x - r * .3, y - r * .35, r * .25, r * .18, (190, 196, 208))
    return fn(f)
GND = seg_fn([(100, 922), (1820, 922)], 1, (120, 108, 92), 6)
def B15(t, u): return grade(gymv(t, M((900, 560, 1.12), (960, 540, 1.0), u), [GND, seg_fn([(200, 330), (1700, 330)], ramp(t, 68, 69.2), (150, 138, 118), 4), grey_ball(t, KG)]), t)       # every ball you've ever dropped comes back lower
GX = [(620, 760, 420), (760, 880, 270), (880, 980, 165), (980, 1060, 95), (1060, 1125, 52), (1125, 1175, 26)]
def B16(t, u): k = u / CUR_D * 1.25 * 6; return grade(filev(M((960, 560, 1.2), (960, 560, 1.35), u), [P('graph')] + [seg_fn(arcp(a, b, 855, h), k - i, (96, 104, 124), 8) for i, (a, b, h) in enumerate(GX)] + [lt(1180, 700, 'A NORMAL BALL', 36, (96, 104, 124), alpha=ramp(u, .3, .7))]), t)
GN = ev('whoosh', T('gains', 75))
def B17(t, u): k = ramp(t, tw('This', 74.5), 76.4) * 4.2; return grade(filev(M((960, 560, 1.35), (960, 470, 1.15), u), [P('graph')] + [seg_fn(arcp(a, b, 855, h), 9, (150, 156, 170), 6) for a, b, h in GX] + [seg_fn(arcp(a, b, 855, h), k - i, RB, 11) for i, (a, b, h) in enumerate(((620, 700, 70), (700, 810, 160), (810, 960, 360), (960, 1200, 1100)))]), t)
P1 = ev('tok1', T('one', 76.8)); P2_ = ev('tok2', T('two', 78.5))
def B18(t, u): r = lambda t0: 90 * lerp(1.5, 1, slam(t, t0)); return grade(gymv(t, CAM0, ([pball(560, 520, r(P1)), lt(560, 780, 'IN: 1', 100, INK)] if t >= P1 else []) + ([lt(900, 520, '>', 160, INK), pball(1230, 520, r(P2_)), pball(1480, 520, r(P2_)), lt(1355, 780, 'OUT: 2', 100, (196, 30, 30))] if t >= P2_ else [])), t)
def B19(t, u): return grade(filev(M((960, 500, 1.15), (900, 520, 1.6), u), [P('toy'), ul(t, 575, 1140, 565, T('pleasant', 82))]), t)
T_CH2, CH2 = chcard(2, 'FIVE PEOPLE')

# ================================================================ 2 FIVE PEOPLE
CR = ev('zip', 86.9); GLS = ev('glass', 95.3)
KS = [(CR, -200, 300, 0), (CR + .14, 1000, 860, 0), (CR + .3, 2100, 250, 0)]; ev('tok3', CR + .14)
def C01(t, u): return grade(streetv(t, M((960, 540, 1.0), (980, 580, 1.12), u), ('v0', 'v0') if 0 else ('v0b',), [ball_fn(t, KS, 24, .16, .9)] if t > CR else []), t)
def C02(t, u): return grade(filev(M((900, 480, 1.4), (900, 470, 1.55), u), [P('proj'), ul(t, 575, 1140, 420, tw('toy', 88), .3)]), t)
DP = ev('thud', T('dangerous', 90)); 
def C03(t, u): return grade(filev(M((900, 580, 1.55), (900, 600, 1.85), u), [P('proj'), ul(t, 575, 1140, 592, DP + .1, .6)]), t)
KH = [(92.2 + i * .34, (-100, 520, 1150, 1700, 2100, 1500, 800, 200, -200)[i], (500, 880, 300, 880, 200, 880, 260, 880, 400)[i], 0) for i in range(9)]; [ev('tok3', k[0]) for k in KH[1:7]]
def C04(t, u): return grade(label(streetv(t, M((900, 560, 1.15), (1020, 540, 1.05), u), (), [ball_fn(t, KH, 24, .22, 3)]), '100+ KM/H', t, tw('hundred', 92.8), y=960, size=130), t, shake=5 * hits(t, [k[0] for k in KH[1:7]], .1))
KV = [(GLS - .15, 2000, 500, 0), (GLS, 1300, 760, 0), (GLS + .12, 700, 880, 0), (GLS + .3, -200, 200, 0)]; ev('alarm_car', GLS + .4)
def shards(t, t0, x, y, col=(206, 226, 236), n=22):
    def f(cv, cam):
        u = t - t0; g = np.random.default_rng(4)
        if 0 < u < 1.4:
            for _ in range(n): a = g.uniform(-3.1, 0); v = g.uniform(150, 560); px, py = x + math.cos(a) * v * u, y + math.sin(a) * v * u + 560 * u * u; r = g.uniform(6, 16); q = g.uniform(0, 6) + u * 7; dline(cv, cam, [(px, py), (px + r * math.cos(q), py + r * math.sin(q))], col, 6)
    return fn(f)
def C05(t, u): return grade(streetv(t, M((1250, 740, 1.7), (1280, 740, 1.95), u), (), [ball_fn(t, KV, 20, .16, .8), shards(t, GLS, 1300, 750)], smash=t >= GLS), t, shake=12 * pulse(t, GLS, GLS + .25))
RD = ev('tok3', T('road', 97.1)); WL = ev('tok3', T('wall', 98)); RF = ev('tile', T('roof', 98.9)); RA = ev('tok3', T('road', 99.7))
def hitshot(t, s, cam, t0, x, y, frm, to, pcs=(), men=(), L=150): return simple(s, cam, list(pcs) + [dent_fn(t, [(t0, x, y)], 24, (40, 34, 32), (120, 100, 90))] + cracks(t, t0, x, y, L=L) + [ball_fn(t, [(t0 - .22, *frm, 0), (t0, x, y, 0), (t0 + .22, *to, 0)], 30, .2, .5)]) if t >= t0 else simple(s, cam, list(pcs) + [ball_fn(t, [(t0 - .22, *frm, 0), (t0, x, y, 0), (t0 + .22, *to, 0)], 30, .2, .5, show=t > t0 - .22)])
def C06(t, u): return grade(hitshot(t, 'street', (900, 860, 2.1), RD, 900, 950, (300, 400), (1500, 400)), t, shake=12 * pulse(t, RD, RD + .2))
def C07(t, u): return grade(hitshot(t, 'brick', (960, 540, 1.2), WL, 1000, 500, (300, 1100), (400, -100)), t, shake=12 * pulse(t, WL, WL + .2))
def C08(t, u): return grade(hitshot(t, 'roofs', (820, 760, 1.7), RF, 860, 808, (300, 300), (1500, 300), L=60), t, shake=12 * pulse(t, RF, RF + .2))
def C09(t, u): return grade(hitshot(t, 'street', (1100, 880, 2.4), RA, 1100, 960, (1700, 400), (500, 400)), t, shake=12 * pulse(t, RA, RA + .2))
_g = np.random.default_rng(18); MAPP = [(330, 240)] + [(int(_g.uniform(200, 1440)), int(_g.uniform(110, 990))) for _ in range(70)] + [(1640, 300)]
def mapv(t, cam, n, extra=(), dim=1.0): 
    i = int(n); q = n - i; pts = MAPP[:i + 1] + ([(lerp(MAPP[i][0], MAPP[i + 1][0], q), lerp(MAPP[i][1], MAPP[i + 1][1], q))] if i + 1 < len(MAPP) else [])
    return simple('citymap', cam, [fn(lambda cv, cm: lay_line(cv, [to_screen(*p, clamp(cm)) for p in pts], RB, 5 * cm[2], 220)), fn(lambda cv, cm: [dell(cv, cm, *p, 8, 8, RBD) for p in pts[:-1]]), pball(*pts[-1], 17)] + list(extra)) * dim
def C10(t, u): return grade(mapv(t, M((960, 540, 1.0), (900, 500, 1.2), u), u * 4.4), t)
[ev('tick', 101 + i * .23) for i in range(10)]
CT = ev('zip', 103.85)
def C11(t, u): return grade(streetv(t, M((680, 700, 1.7), (680, 680, 1.9), u), ('v1',), [ball_fn(t, [(CT - .1, -200, 700, 0), (CT, 660, 505, 0), (CT + .1, 1700, 300, 0)], 22, .14, .6)] if t > CT - .1 else []), t)       # you can't catch it
def C12(t, u): return grade(mapv(t, M((900, 500, 1.6), (760, 560, 1.9), u), 10 + u * 7), t)          # it never slows down
HR = ev('zip', 109.75); ev('tok3', HR + .02)
def C13(t, u): return grade(streetv(t, M((360, 640, 1.8), (380, 620, 2.0), u), ('v0' if t < HR + .25 else 'v0b',), [ball_fn(t, [(HR - .1, 2000, 300, 0), (HR, 470, 560, 0), (HR + .1, -900, 800, 0)], 24, .14, .7)] if t > HR - .1 else []), t, shake=8 * pulse(t, HR, HR + .2))
FV = ev('chalk', T('Five', 111.5) - .05)
FIVE = [[(1080, 330), (860, 330), (850, 520)], [(850, 520), (930, 480), (1040, 500), (1100, 600), (1070, 720), (960, 780), (850, 740)]]
def C14(t, u): k = ramp(t, FV, FV + .7) * 2; return grade(simple('brick', M((960, 540, 1.1), (960, 540, 1.35), u), [seg_fn(FIVE[0], k, (238, 234, 222), 34), seg_fn(FIVE[1], k - 1, (238, 234, 222), 34)]), t, vig=.9)
def C15(t, u): return grade(filev(M((960, 300, 1.6), (960, 540, 1.05), u), [P('blank')]), t)
def C16(t, u): return grade(filev(M((900, 500, 1.35), (900, 540, 1.5), u), [P('hurt')] + [ul(t, 575, 575 + n, y, 118.9 + i * .75, .3) for i, (n, y) in enumerate(((270, 420), (140, 498), (360, 576)))]), t)
[ev('scratch', 118.9 + i * .75) for i in range(3)]
NN = ev('stamp', T('bother', 123.3))
def C17(t, u): return grade(filev(M((900, 620, 1.6), (880, 680, 2.0), u), [P('hurt')] + [ul(t, 575, 575 + n, y, 0) for n, y in ((270, 420), (140, 498), (360, 576))] + [seg_fn(ell_(705, 732, 205, 56), ramp(t, NN, NN + .5), (206, 36, 34), 7)]), t)
def ell_(x, y, a, b, n=40): return [(x + a * math.cos(q), y + b * math.sin(q)) for q in np.linspace(-2, 4.4, n)]
Z3 = ev('zip', 125.05)
def C18(t, u): return grade(streetv(t, M((800, 620, 1.2), (760, 640, 1.35), u), ('v0b', 'v1'), [ball_fn(t, [(Z3 - .1, 2100, 200, 0), (Z3, 900, 500, 0), (Z3 + .04, 500, 700, 0), (Z3 + .15, -400, 300, 0)], 24, .14, .8)] if t > Z3 - .1 else []), t)
def C19(t, u): return grade(streetv(t, M((500, 660, 1.6), (500, 640, 1.8), u), ('v0' if int(u * 1.6) % 2 else 'v0b', P('v1', alpha=1)), [lt(330, 410, '?', 90, (255, 236, 206), alpha=ramp(t, 127.0, 127.2)), lt(660, 440, '?', 90, (255, 236, 206), alpha=ramp(t, 127.7, 127.9))]), t)
def daycol(ph): k = .5 + .5 * math.cos(ph); return lerp3((.32, .38, .66), (1, 1, 1), k)
KR = [(129 + i * .5, 100 + (i * 430) % 1800, 840 - 60 * math.sin(i * 2), 420) for i in range(12)]; [ev('tok1', k[0]) for k in KR[1:8]]
def C20(t, u): return grade(tint(simple('roofs', M((960, 540, 1.0), (960, 520, 1.08), u), [ball_fn(t, KR, 17, .3, .8)]), daycol(u / CUR_D * 9.4)), t)       # the sun goes down, comes up, goes down
def C21(t, u): n = 1 + int(u / CUR_D * 5); return grade(label(mapv(t, M((960, 540, 1.0), (1120, 480, 1.15), u), 24 + u / CUR_D * 44) * np.array(daycol(u * 5.5), np.float32), 'DAY %d' % n, t, 133 + (n - 1) * CUR_D / 5, y=950, size=110), t)
LK = ev('splash', T('city', 137.5))
def C22(t, u): return grade(simple('lake', M((900, 520, 1.0), (960, 640, 1.2), u), [ball_fn(t, [(134.9, 200, 300, 260), (LK, 960, 760, 0)], 19, .5, 3, show=t < LK), splash_fn(t, LK, 960, 765, 1.1)]), t, shake=6 * pulse(t, LK, LK + .25))
def bub(t, x, y, n=9):
    def f(cv, cam):
        for i in range(n): u = (t * .5 + i / n) % 1; dell(cv, cam, x + 26 * math.sin(i * 2 + t * 3), y - 40 - u * 330, 4 + i % 4 * 3, 4 + i % 4 * 3, (196, 226, 236), a=int(190 * (1 - u)))
    return fn(f)
def C23(t, u): y = lerp(150, 700, ease(u / 5.8)); return grade(simple('under', M((960, 300, 1.4), (960, 620, 1.4), u), [bub(t, 960, y), pball(960 + 26 * math.sin(t * 1.3), y, 34)]), t, vig=.9)
BT = ev('thud_soft', 142.3)
def C24(t, u): return grade(simple('under', M((960, 860, 1.8), (960, 850, 2.4), u), [fn(lambda cv, cm: [dell(cv, cm, 960 + s * (40 + u * 60), 950 - u * 14, 60, 22, (110, 114, 104), a=int(150 * max(0, 1 - u / 2.4))) for s in (-1, 1)]), pball(960, 925, 34)]), t, vig=.95)
T_CH3, CH3 = chcard(3, 'THE BOX')

# ================================================================ 3 THE BOX
def D01(t, u): return grade(planv(t, M((960, 540, 2.2), (960, 540, 1.7), u), [pball(960, 540, 46)]), t)
CM = ev('clamp', T('clamp', 150.1))
def D02(t, u): return grade(clawv(t, M((960, 540, 1.15), (960, 560, 1.4), u), ease(ramp(t, CM - .15, CM))), t, vig=.9, shake=7 * pulse(t, CM, CM + .2))
BXT = ev('thud', T('box', 153.6)); ONE = ev('tick', T('one', 154.6)); PAD = ev('rustle', T('padding', 156.2)); TNK = ev('thud', T('tank', 159.4)); GO = ev('goo', T('filled', 163)); TEN = ev('tick', T('ten', 160.3))
def clampd(k=1): return [seg_fn([(930, 470), (898, 500), (898, 580), (930, 612)], k), seg_fn([(990, 470), (1022, 500), (1022, 580), (990, 612)], k), pball(960, 540, 34)]
def boxd(t, k, pad): return [poly_fn(rectp(782, 362, 1138, 718), (206, 190, 150), int(120 * pad)), seg_fn(rectp(770, 350, 1150, 730), k, PLW, 10)] + [seg_fn([(x, 366), (x + 14, 400), (x, 434)], pad, (236, 222, 184), 4) for x in range(800, 1130, 40)] + [seg_fn([(x, 646), (x + 14, 680), (x, 714)], pad, (236, 222, 184), 4) for x in range(800, 1130, 40)]
def D03(t, u): return grade(planv(t, M((960, 540, 1.9), (960, 560, 1.45), u), boxd(t, ramp(t, BXT, BXT + .5), ramp(t, PAD, PAD + .5)) + clampd() + [seg_fn([(770, 790), (1150, 790)], ramp(t, ONE, ONE + .3), PLW, 5), lt(960, 840, '1 M', 60, alpha=ramp(t, ONE + .2, ONE + .4))]), t)
def D04(t, u):
    z = lambda x, y: (960 + (x - 960) * .22, 560 + (y - 540) * .22); g = ramp(t, GO, GO + 1.4); k = ramp(t, TNK, TNK + .7); lv = lerp(960, 170, g); wob = [(q, lv + 7 * math.sin(q * .03 + t * 5)) for q in range(560, 1361, 40)]
    return grade(planv(t, M((960, 560, 1.75), (960, 560, 1.0), u), ([poly_fn(wob + [(1360, 960), (560, 960)], (150, 186, 128), 200)] if g > 0 else []) + [seg_fn([(550, 130), (550, 970), (1370, 970), (1370, 130)], k, PLW, 11), seg_fn(rectp(*z(770, 350), *z(1150, 730)), 1, PLW, 6), pball(*z(960, 540), 9), lt(960, 1030, '10 M', 70, alpha=ramp(t, TEN, TEN + .2)), lt(1470, 560, '10 M', 70, alpha=ramp(t, TEN + 1.3, TEN + 1.5))]), t)
def D05(t, u): return grade(tankv(t, M((960, 420, 1.5), (960, 540, 1.0), u)), t)
def D06(t, u): a = tw('armor', 169); b = tw('mask', 170.5); return grade(planv(t, M((960, 540, 1.05), (960, 500, 1.25), u), [P('d0', set_='tank', s=2.7, pivot=(700, 330), dx=260, dy=230), seg_fn([(1300, 470), (1060, 500)], ramp(t, a, a + .2), PLW, 6), lt(1470, 460, 'PLATES', 80, alpha=ramp(t, a, a + .15)), seg_fn([(640, 290), (880, 300)], ramp(t, b, b + .2), PLW, 6), lt(500, 290, 'MASK', 80, alpha=ramp(t, b, b + .15))]), t)
def D07(t, u): return grade(tankv(t, M((950, 300, 1.7), (950, 460, 1.35), u), lerp(-330, 90, ease(ramp(t, 170.9, 174.0)))), t)
ev('crank', 171.8); ev('goo', 172.8)
def D08(t, u): return grade(tankv(t, M((960, 600, 2.4), (300, 180, 2.4), u) if 0 else M((960, 610, 2.6), (960, 560, 1.15), u), 110), t)
OUT = ev('clang', T('out', 178.6))
def D09(t, u): return grade(clawv(t, M((960, 560, 1.4), (960, 560, 1.15), u), 1 - ease(ramp(t, OUT - .1, OUT + .1)), t < OUT + .08), t, vig=.95, shake=6 * pulse(t, OUT, OUT + .2))
G1, G2, G3 = ev('type', T('Get', 183.2)), ev('type', T('close', 184.6)), ev('type', T('wait', 187.4))
def D10(t, u): y = 440 if t < G2 else 550 if t < G3 else 660; return grade(filev(path(t, [(180.1, (960, 420, 1.1)), (183.2, (880, 470, 1.6)), (184.6, (880, 500, 1.6)), (185.2, (880, 560, 1.75)), (187.4, (880, 590, 1.75)), (188.2, (880, 640, 1.8))]), [P('rule'), ul(t, 575, 1170, 472, G1), ul(t, 575, 1100, 582, G2), ul(t, 575, 1060, 692, G3)]), t)
SL1 = ev('slam', 189.05)
def D11(t, u): return grade(slamv(t, M((960, 540, 1.0), (1000, 520, 1.15), u), max(.03, ramp(t, SL1 - .2, SL1))), t, shake=16 * pulse(t, SL1, SL1 + .3))
WR = ev('boom', T('wrong', 193.6))
def D12(t, u): a = slamv(t, M((1300, 500, 1.4), (1535, 475, 2.5), u)); k = ramp(t, WR - .1, WR + .2); return grade(a * (1 - k * np.array([.1, .55, .6], np.float32)), t, vig=.95)
T_CH4, CH4 = chcard(4, 'THE BOOT')

# ================================================================ 4 THE BOOT
def letters(t, cam, lift=0): return filev(cam, [P('l3', dx=430, dy=60, rot=9, s=.7), P('l2', dx=-420, dy=40, rot=-8, s=.7), P('l1', dy=-20 - lift * 30, rot=1, s=.74 + lift * .1)])
L1, L2, L3 = ev('paper', 199.4), ev('paper', 199.75), ev('paper', 200.1)
def E01(t, u): return grade(filev(M((960, 540, 1.2), (960, 540, 1.05), u), [P('blank')]), t)
def E02(t, u): fall = lambda t0: lerp(-900, 0, ease(ramp(t, t0 - .25, t0 + .05))); return grade(filev(M((960, 540, 1.0), (960, 540, 1.15), u), [P('l3', dx=430, dy=60 + fall(L1), rot=9, s=.7), P('l2', dx=-420, dy=40 + fall(L2), rot=-8, s=.7), P('l1', dy=-20 + fall(L3), rot=1, s=.74)]), t)
def E03(t, u): return grade(filev(M((960, 400, 1.1), (860, 330, 1.5), u), [P('l1')]), t)
def E04(t, u): return grade(planv(t, M((960, 560, 1.0), (960, 600, 1.3), u), [P('r1', set_='jungle', dx=60)] + [seg_fn([(1240, 300), (1090, 420)], ramp(u, .3, .6), PLW, 5), lt(1400, 290, 'ARMOR', 74, alpha=ramp(u, .4, .6))]), t)
TWI = ev('tok2', T('twice', 208.9)); KE = [(207.3, 700, 300, 'f'), (208.3, 700, 878, 330), (TWI + .35, 1000, 878, 760), (TWI + 1.6, 1400, 878, 0)]; ev('tok1', 208.3); ev('tok2', TWI + .35)
def E05(t, u): return grade(gymv(t, CAM0, [GND, ball_fn(t, KE, 44, .4, 5)]), t)
INB = ev('clang', T('boot', 212.7))
def rigv(t, cam, openb=True, pcs=(), crack=False, hum=0): d = hum * math.sin(t * 90) * 3; return simple('rig', cam, ['stand', P('open' if openb else 'shut', dx=d), P('crack', dx=d) if crack else None] + list(pcs))
def E06(t, u): k = ease(ramp(t, 210.9, INB)); return grade(rigv(t, M((960, 500, 1.1), (900, 520, 1.6), u), t < INB + .05, [pball(lerp(300, 866, k), lerp(200, 540, k), 46)] if t < INB + .05 else []), t, shake=6 * pulse(t, INB, INB + .2))
JP = ev('whoosh', 213.9)
def E07(t, u): k = ramp(t, JP, JP + 2.1); return grade(simple('roofs', M((960, 540, 1.0), (960, 500, 1.08), u), [seg_fn(arcp(330, 1560, 800, 560), k, PAPERC, 7, dash=1), P('fly', set_='sky', s=.42, dx=lerp(330, 1560, k) - 960, dy=800 - 4 * 560 * k * (1 - k) - 560)]), t)
HK = ev('boom', T('helluva', 219.4))
def E08(t, u): return grade(label(filev(M((860, 560, 1.3), (840, 700, 1.7), u), [P('l1')]), '"HELLUVA KICK"', t, HK, y=880, size=170), t, shake=8 * pulse(t, HK, HK + .25))
OK = ev('stamp', T('it', 221.9))
def E09(t, u): a, s = sheetv(t, M((960, 560, 1.15), (960, 560, 1.25), u), 'l1', stamps=[('st_ok', OK, (1080, 760))]); return grade(a, t, shake=12 * s)
def E10(t, u): i = int(step(t, 7) * 7) % 2; k = u / CUR_D; return grade(simple('jungle', (lerp(760, 1160, k), 600, 1.25), [P('r%d' % i, dx=lerp(-260, 330, k), dy=-14 * i)]), t)       # an agent in armor, running through a jungle
[ev('step', 222.6 + i * .286) for i in range(13)]
MF = ev('alarm', T('malfunction', 226.5)); BM = ev('boom_big', T('launched', 228.1))
def E11(t, u):
    b = ramp(t, MF, BM); k = max(0, t - BM); a = simple('jungle', path(t, [(226.3, (1040, 860, 2.4)), (BM, (1040, 880, 3.0)), (BM + .4, (1000, 540, 1.0))]), [P('r1', dx=80, dy=-k * k * 5200), poly_fn([(1000, 985 - k * k * 5200), (1090, 985 - k * k * 5200), (1150, 1180 - k * k * 3000), (940, 1180 - k * k * 3000)], (255, 220, 140), int(230 * pulse(t, BM, BM + .3)))]); cam = clamp((1040, 880, 2.6))
    if t < BM: [glow(a, x, 965, 40, (255, 60, 40), .8 * (int(t * 8) % 2), cam) for x in (1000, 1110)]
    return grade(xfade(a, WHITE, .8 * pulse(t, BM, BM + .08)), t, shake=22 * pulse(t, BM, BM + .5))
MI = tw('mile', 229.6)
def E12(t, u): v = u * 900; return grade(label(simple('sky', M((960, 540, 1.0), (960, 540, 1.1), u), [P('c%d' % i, dy=((v * (1 + i * .2) + i * 500) % 1500) - 1000 + 200, dx=(-200, 200, 0)[i]) for i in range(3)] + [P('fly', s=lerp(1.0, .35, ease(u / CUR_D)), rot=20 * math.sin(t * 3)), wind_fn(t, 0, 0, 1920, 1080, 0)]), '1.6 KM UP', t, MI, y=950, size=130), t)
LK2 = ev('splash_big', T('lake', 232.4))
def E13(t, u): k = ramp(t, 231.6, LK2); return grade(simple('sky', path(t, [(231.7, (960, 500, 1.0)), (LK2, (1060, 900, 2.2)), (LK2 + 1, (1060, 900, 2.4))]), ['ground', P('fly', s=lerp(.5, .16, k), dx=lerp(0, 100, k), dy=lerp(-500, 400, k * k), rot=170, pivot=(960, 600)) if t < LK2 else None, splash_fn(t, LK2, 1060, 1010, .6)]), t, shake=14 * pulse(t, LK2, LK2 + .3))
SF = ev('crack', T('not', 235))
def E14(t, u): return grade(simple('lake', M((960, 700, 1.2), (960, 740, 1.5), u), [splash_fn(t, LK2, 960, 765, 1.0)] + cracks(t, SF, 960, 765, 13, 420, (226, 236, 246))), t, vig=.9, shake=8 * pulse(t, SF, SF + .2))
LI = [237.6, 238.2, 239.3, 239.9]; [ev('type', x) for x in LI]
def E15(t, u): return grade(filev(M((900, 440, 1.35), (900, 580, 1.6), u), [P('l2')] + [ul(t, 575, 1240, 452 + i * 84, x, .3) for i, x in enumerate(LI)]), t)
def E16(t, u): return grade(filev(M((960, 540, 1.2), (960, 540, 1.0), u), [P('l2')] + [ul(t, 575, 1240, 452 + i * 84, 0) for i in range(4)]) * lerp(1, .35, ramp(u, .3, 2)), t)
L33 = ev('paper', T('third', 243.4))
def boot_doodle(k): return [seg_fn([(1180, 660), (1180, 780), (1330, 780), (1330, 740), (1260, 715), (1255, 660), (1180, 660)], k * 1.5, (60, 80, 140), 6), seg_fn([(1202, 740), (1216, 752), (1234, 740)], k * 3 - 2, (60, 80, 140), 5), fn(lambda cv, cm: [dell(cv, cm, x, 706, 5, 6, (60, 80, 140)) for x in (1206, 1230)] if k > .7 else None)]
def E17(t, u): return grade(filev(M((960, 500, 1.05), (900, 460, 1.3), u), [P('l3', dy=lerp(900, 0, ease(ramp(t, L33 - .3, L33 + .1))))] + boot_doodle(ramp(t, 245.9, 247.2))), t)
FX = ev('ding', T('fixed', 249.8))
def E18(t, u): return grade(filev(M((800, 450, 1.5), (760, 470, 2.0), u), [P('l3'), ul(t, 575, 880, 548, FX, .3)] + boot_doodle(1)), t)
def E19(t, u): return grade(filev(M((900, 640, 1.6), (900, 680, 1.9), u), [P('l3'), ul(t, 575, 1050, 816, T('ideas', 252.9), .4)] + boot_doodle(1)), t)
def E20(t, u): return grade(letters(t, M((960, 540, 1.3), (960, 540, 1.0), u)) * lerp(1, .3, ramp(u, .8, 4.2)), t, vig=.95)
T_CH5, CH5 = chcard(5, 'THE LONG BOUNCE')

# ================================================================ 5 THE LONG BOUNCE
OU = ev('stamp', T('story', 261.7))
def F01(t, u): a, s = sheetv(t, M((960, 540, 1.0), (960, 560, 1.2), u), 'ours', stamps=[('st_ours', OU, (960, 600))]); return grade(a, t, shake=10 * s)
def name(a, s, t, t0): return capped(a, s, t, t0, x=130, y=960, size=64, font=FI)
def F02(t, u): return grade(name(closev(t, M((960, 560, 1.4), (960, 545, 1.6), u), 'h_smile'), 'DOCTOR HALE', t, tw('Doctor', 266)), t)
SX = ev('thud', T('sixty', 270.1))
def F03(t, u): k = ramp(t, SX, SX + .7); return grade(hangarv(t, M((700, 860, 2.0), (960, 540, 1.0), u), pcs=[seg_fn([(1700, 890), (1700, 130)], k, (255, 236, 206), 6), lt(1590, 500, '60 M', 90, (255, 236, 206), alpha=ramp(t, SX + .2, SX + .4))]), t)
def F04(t, u): return grade(hangarv(t, M((960, 700, 1.3), (960, 900, 2.2), u)), t)
def F05(t, u): return grade(simple('lake', M((960, 640, 1.1), (960, 700, 1.4), u), [splash_fn(t, 275.2, 960, 765, .9)]), t)
ev('splash_far', 275.2)
def F06(t, u): return grade(rigv(t, M((1000, 500, 1.4), (900, 520, 1.3), u), True, [pball(866, 540, 40), P('stand', set_='shop', sx=-1, dx=880, dy=100, pivot=(700, 540))]), t)
def F07(t, u): return grade(name(closev(t, M((960, 560, 1.4), (960, 545, 1.55), u), 'n_down'), 'NADIA', t, tw('Nadia', 280.4)), t)
CK5 = ev('crack', T('cracked', 284.8)); ev('hum', 283.0)
def F08(t, u): return grade(rigv(t, M((960, 520, 1.1), (900, 540, 1.7), u), t >= CK5, [pball(866, 540, 40)] if t >= CK5 else [], t >= CK5, hum=ramp(t, 282.8, 284.8) * (t < CK5)), t, shake=16 * pulse(t, CK5, CK5 + .3))
FL5 = ev('tok2', T('out', 287.2))
def F09(t, u): return grade(rigv(t, M((880, 640, 1.5), (840, 760, 1.6), u), True, [ball_fn(t, [(286.5, 866, 560, 'f'), (FL5, 800, 960, 0), (FL5 + .3, 700, 100, 0)], 40, .25)], True), t)
_kh = [288.6, 289.7, 290.9, 292.3, 293.8, 295.5, 297.3, 299.2, 301.1, 303.0, 304.9, 306.4, 308.3]; KHH = [(FL5, 1380, 900, 100)] + [(x, 960 + 560 * math.sin(i * 1.7 + 1), 905, min(560, 150 + i * 95)) for i, x in enumerate(_kh)]
POOL = ev('splash', T('pool', 308.3)); KHH[-1] = (POOL, 960, 950, 0); [ev('tok3' if i < 5 else 'tok_far', x) for i, x in enumerate(_kh[:-1])]
def F10(t, u): return grade(bunkv(t, M((960, 620, 1.05), (960, 640, 1.15), u), 'h_low', 'n_up'), t, shake=8 * hits(t, _kh, .15))
SP_ = [(0, '0'), (T('Sixty', 293), '60'), (T('Ninety', 294.6), '90'), (T('hundred', 295.2), '120'), (T('hundred', 296.8), '140'), (T('hundred', 298.4), '140'), (T('again', 299.8), '140')]; [ev('beep', x) for x, _ in SP_[1:]]
def F11(t, u): return grade(bunkv(t, M((1200, 640, 1.4), (1300, 640, 1.7), u), 'h_low', 'n_scr'), t)
def F12(t, u): s = held(t, SP_, 24); return grade(screenv(t, M((960, 540, 1.0), (960, 530, 1.12), u), s), t)
def F13(t, u): return grade(hangarv(t, M((960, 540, 1.0), (960, 520, 1.05), u), pcs=[ball_fn(t, KHH, 17, .5, 5)]), t)
def F14(t, u): s = held(t, SP_, 24); return grade(screenv(t, M((960, 530, 1.12), (960, 510, 1.35), u), s, (255, 196, 90), ['140'] * (0 if t < SP_[5][0] else 1 if t < SP_[6][0] else 2)), t)
def F15(t, u): return grade(bunkv(t, M((1200, 640, 1.5), (1280, 620, 1.75), u), 'h_up', 'n_what'), t)
def F16(t, u): return grade(hangarv(t, M((960, 540, 1.05), (960, 540, 1.0), u), pcs=[seg_fn([(100, 345), (1820, 345)], ramp(t, 303.8, 304.8), (255, 236, 206), 5, dash=0), ball_fn(t, KHH, 17, .5, 12)]), t)
def F17(t, u): return grade(hangarv(t, path(t, [(306.2, (960, 540, 1.0)), (308.0, (960, 640, 1.2)), (POOL + .8, (960, 780, 1.6))]), pcs=[ball_fn(t, KHH, 17, .5, 22, show=t < POOL), splash_fn(t, POOL, 960, 955, .7)]), t, shake=8 * pulse(t, POOL, POOL + .3))
ev('laugh_man', 310.3)
def F18(t, u): return grade(bunkv(t, M((760, 600, 1.15), (700, 560, 1.35), u), P('h_joy', dy=-26 * abs(math.sin(t * 7))), 'n_h'), t)
def F19(t, u): return grade(closev(t, M((960, 560, 1.5), (960, 545, 1.7), u), 'h_grin'), t)
def F20(t, u): return grade(closev(t, M((960, 560, 1.55), (960, 550, 1.7), u), 'n_side'), t)
def F21(t, u): return grade(bunkv(t, M((960, 600, 1.05), (940, 580, 1.2), u), 'h_say', 'n_h', bags=False), t)
def F22(t, u): return grade(closev(t, M((960, 560, 1.45), (960, 550, 1.6), u), 'h_smile'), t)
def F23(t, u): k = u / CUR_D; return grade(hangarv(t, M((560, 860, 2.4), (400, 860, 2.6), u), (P('h', dx=lerp(0, -230, k), dy=-4 * abs(math.sin(t * 8))), 'n'), bags=False, stand=False), t)
ev('whistle', 323.6)
def F24(t, u): return grade(closev(t, M((1130, 840, 2.0), (1120, 850, 2.6), u), 'h_side', (.9, .88, .9), [pball(1090, 990, 46), poly_fn([(1020, 1000), (1160, 1000), (1156, 1100), (1024, 1100)], (182, 188, 192))]), t)       # the most dangerous ball in the world, in his coat pocket
def F25(t, u): return grade(hangarv(t, M((960, 760, 1.5), (960, 560, 1.0), u), (P('ndark', dx=-340),), stand=False, bags=False, night=ramp(u, 0, 1.6) * .8), t)
def F26(t, u): return grade(mapv(t, M((960, 540, 1.05), (960, 540, 1.2), u), 30 + u * 11), t)
WHY = ev('write', T('what', 334.7))
def F27(t, u): k = ramp(t, WHY, WHY + 1.3); return grade(notev(t, M((900, 540, 1.1), (900, 520, 1.35), u), [lt(660, 480, 'WHY?'[:int(k * 4.01)], 260, (40, 50, 90), FH, anchor='lm'), P('pen', dx=lerp(-260, 400, k), dy=30 * math.sin(k * 25))]), t)
T_CH6, CH6 = chcard(6, 'THREE SECONDS')

# ================================================================ 6 THREE SECONDS
def G01(t, u): return grade(officev(t, M((960, 540, 1.0), (980, 580, 1.2), u)), t)
NUM = [('1 M', '2 M'), ('2 M', '4 M'), ('4 M', '8 M'), ('8 M', '16 M'), ('16 M', '?')]
def G02(t, u): return grade(notev(t, M((900, 440, 1.2), (900, 540, 1.35), u), [lt(520, 250 + i * 124, a, 76, (40, 50, 90), FH, alpha=ramp(t, 341.4 + i * .28, 341.6 + i * .28), anchor='lm') for i, (a, b) in enumerate(NUM)] + [lt(960, 250 + i * 124, b, 76, (196, 40, 40) if b == '?' else (40, 50, 90), FH, alpha=ramp(t, 341.6 + i * .28, 341.8 + i * .28), anchor='lm') for i, (a, b) in enumerate(NUM)] + [seg_fn([(720, 250 + i * 124), (900, 250 + i * 124)], ramp(t, 341.5 + i * .28, 341.7 + i * .28), (40, 50, 90), 6) for i in range(5)]), t)
[ev('scratch', 341.5 + i * .28) for i in range(5)]
PGS = ev('paper', T('slides', 346.3))
def G03(t, u): k = ramp(t, PGS, PGS + .5); return grade(officev(t, M((900, 640, 1.3), (840, 660, 1.6), u), 'look' if 0 else 'think', [P('page', s=.62, dx=lerp(-190, -420, ease(k)), dy=lerp(170, 176, k) + 60 * k * k, rot=lerp(-3, -14, k))]), t)
def G04(t, u): k = u / CUR_D; return grade(officev(t, M((740, 620, 1.3), (740, 680, 1.35), u), 'look', [P('page', s=.8, dx=-330 + 170 * math.sin(u * 2.7), dy=lerp(140, 440, k) - 40 * abs(math.sin(u * 2.7)), rot=-22 * math.cos(u * 2.7))]), t)
def G05(t, u): return grade(closev(t, M((960, 560, 1.6), (960, 540, 1.9), u), 'n_up', (.86, .86, 1.0)), t, vig=.95)
AIR = ev('boom', T('air', 355))
def G06(t, u): return grade(label(closev(t, M((960, 540, 1.9), (960, 540, 2.0), u), 'n_fear', (.86, .86, 1.0)), 'THE AIR', t, AIR, y=880, size=190), t, shake=6 * pulse(t, AIR, AIR + .2))
ARCH = [(960 + 700 * math.cos(a), 940 - 820 * math.sin(a) ** .7) for a in np.linspace(3.1, .04, 50)]; ARCH = [(260, 940)] + ARCH + [(1660, 940)]
def arch(k=1.0, w=9): return [seg_fn([(180, 940), (1740, 940)], 1, PLW, w), seg_fn(ARCH, k, PLW, w)]
def drag_arc(k, x0=430, x1=1490, h=640, y=915):
    pts = arcp(x0, x1, y, h, 60); n = int(len(pts) * min(1, k)); return [seg_fn(pts[i:i + 2], 1, tuple(int(v) for v in lerp3((255, 70, 60), (190, 200, 230), i / 60)), lerp(26, 5, i / 60)) for i in range(max(0, n - 1))] + [pball(*pts[max(0, min(n, 60) - 1)], 22)]
ev('tok2', 357.3); ev('tok1', 360.2)
def G07(t, u): k = ramp(t, 357.3, 360.3); return grade(planv(t, M((960, 540, 1.0), (960, 520, 1.08), u), arch(ramp(u, 0, .9)) + drag_arc(k) + [seg_fn([(1610, 915), (1610, 275)], ramp(t, 357.9, 358.6), PLW, 5), lt(1700, 560, '50 M', 66, alpha=ramp(t, 358, 358.3))]), t)
def G08(t, u): return grade(planv(t, M((800, 400, 1.35), (1080, 380, 1.45), u), arch() + drag_arc(ramp(u, 0, CUR_D * .95)) + [wind_fn(t, 200, 150, 1750, 880, 26)]), t)
ev('wind', 360.9)
def G09(t, u): s = '+100%' if t < T('lost', 365.3) else '0%'; return grade(label(planv(t, M((1200, 700, 1.4), (1300, 720, 1.6), u), arch() + drag_arc(1.0)), 'LOST EVERYTHING', t, T('everything', 365.6), y=940, size=110), t)
LIM = ev('thud', T('limit', 368.3))
def G10(t, u): return grade(label(planv(t, M((960, 540, 1.15), (960, 540, 1.0), u), arch() + [seg_fn(arcp(430, 1490, 915, 640), 1, PLR, 8)]), '140 KM/H', t, LIM, y=640, size=170), t)
RM = ev('boom', T('room', 371.5))
def G11(t, u): k = ramp(t, RM - .1, RM + .1); return grade(planv(t, M((960, 540, 1.0), (960, 540, 1.06), u), [poly_fn(ARCH, (90, 150, 220), int(110 * k))] + arch(1, lerp(9, 20, k)) + [pball(960, 912, 24)]), t, shake=5 * pulse(t, RM, RM + .2))
SBX = (760, 400, 1160, 800); KSM = rico((784, 424, 1136, 776), 374.2, .42, .9, 90, 11, (960, 776), .03); [ev('tok1', k[0]) for k in KSM[1:18:2]]
def G12(t, u): return grade(planv(t, M((960, 600, 1.0), (960, 600, 1.5), u), [seg_fn(rectp(*SBX), ramp(u, 0, .6), PLW, 11)] + ([ball_fn(t, KSM, 16, .2, .8)] if t > 374.2 else [pball(960, 776, 16)])), t)
NL = ev('boom', T('no', 378.7))
def G13(t, u): v = int(140 * 1.32 ** (max(0, t - 378.2) * 5.2)); return grade(label(planv(t, M((960, 600, 1.5), (960, 600, 1.8), u), [seg_fn(rectp(*SBX), 1, PLR, 12), ball_fn(t, KSM, 16, .3, 1.4, ka=170)]), '%d KM/H' % min(v, 1235), t, 378.5, y=960, size=120), t, shake=6 * ramp(u, .3, 1.6))
def G14(t, u): return grade(closev(t, M((960, 560, 1.5), (960, 540, 1.9), u), 'n_fear', (.8, .82, 1.0)), t, vig=.95)
FM = ev('thud', T('four', 383.2))
def G15(t, u): return grade(shopv(t, M((960, 540, 1.1), (960, 540, 1.0), u), 'stand', [pball(BX, TABLE - 24), seg_fn([(170, 940), (1750, 940)], ramp(t, FM, FM + .4), (255, 236, 206), 6), lt(960, 1000, '4 M', 90, (255, 236, 206), alpha=ramp(t, FM + .1, FM + .3))]), t)
ev('click', 385.4)
def recv(): return P('receiver', depth=1.0)
def G16(t, u): return grade(closev(t, M((1060, 580, 1.25), (1060, 570, 1.4), u), 'n_side', (.82, .84, 1.0), [recv()]), t)
[ev('ring', x) for x in (386.6, 387.6, 388.6, 389.6)]
def G17(t, u): return grade(shopv(t, M((1200, 520, 1.5), (1130, 530, 1.8), u), None, [pball(BX, TABLE - 24)], ring=True), t)
def G18(t, u): return grade(shopv(t, M((900, 500, 1.25), (960, 520, 1.45), u), 'stand' if t < 390.6 else 'reach', [pball(BX, TABLE - 24)], ring=t < 391.6), t)
TCH = ev('tip', T('touches', 393.1))
def G19(t, u): k = ease(ramp(t, 392.5, 394.0)); x = BX - max(0, t - 393.6) * 9; return grade(shopv(t, M((1000, 590, 2.6), (980, 590, 4.0), u), None, [pball(BX + 6 * k * math.sin(t * 9), TABLE - 25, 25)] + sleeve(t, k * 1.1)), t, vig=.95)
def G20(t, u):                                                          # split picture: her, and the ball
    L_ = closev(t, (1135, 580, 1.35), 'n_fear', (.82, .84, 1.0), [P('receiver', depth=1.0, dx=-180)], dx=-180); r = ramp(t, 397.9, 398.8); R_ = shopv(t, (BX, 720, 2.0), None, [pball(BX - 40 - 30 * r, lerp(TABLE - 25, FLOOR - 25, r * r), 25)] if t > 397.6 else [pball(BX, TABLE - 25, 25)]); m = 960; a = L_.copy(); a[:, m:] = R_[:, m - 480:m + 480]; a[:, m - 7:m + 7] = np.array([238, 226, 206]); return grade(a, t)
T1, T2, T3 = S_('c6p6'), S_('c6p7'), S_('c6p8'); ev('tok1', 398.82); _d = .42; _x = 398.82; KN = []
while len(KN) < 13: _x += _d; _d *= .83; KN.append(_x)
[ev('tok2' if i < 5 else 'tok3', x) for i, x in enumerate(KN)]; ev('riser', 400.9); SNAP = ev('crack_big', 402.42); ev('linehum', 402.7)
def threev(t, u, z0, z1, n, s): k = hits(t, KN, .07); a = closev(t, M((1010, 560, z0), (1010, 556, z1), u), 'n_fear', (lerp(.55, 1.0, k), lerp(.56, .62, k), lerp(.8, .62, k)), [recv()]); return grade(label(a, s, t, n, y=890, size=230, col=(255, 90, 80)), t, vig=1.0, shake=10 * k)
def G21(t, u): return threev(t, u, 1.35, 1.4, T1, '1')
def G22(t, u): return threev(t, u, 1.6, 1.68, T2, '2')
def G23(t, u): return threev(t, u, 1.95, 2.1, T3, '3') if t < SNAP else grade(closev(t, (1010, 556, 2.1), 'n_fear', (.3, .32, .5), [recv()]), t, vig=1.1, shake=20 * pulse(t, SNAP, SNAP + .15))
KF = rico((560, 170, 1360, 910), 403.5, .3, .86, 14, 21, (960, 910), .05); [ev('tick', k[0]) for k in KF[1:]]
def G24(t, u): n = sum(t >= k[0] for k in KF[1:]); return grade(planv(t, M((960, 540, 1.0), (960, 540, 1.1), u), [seg_fn(rectp(536, 146, 1384, 934), 1, PLW, 12), ball_fn(t, KF, 24, .2, 9, ka=220), lt(960, 540, str(max(1, n)), 420, PLW, alpha=.9)]), t)
SO = ev('boom', T('speed', 408.6))
def G25(t, u): return grade(label(planv(t, M((960, 540, 1.1), (960, 540, 1.25), u), [seg_fn(rectp(536, 146, 1384, 934), 1, PLR, 14), ball_fn(405.4, KF, 24, 0, 9, show=False, ka=230)]), '1,235 KM/H', t, SO, size=200, y=540), t, shake=8 * pulse(t, SO, SO + .3))
T_CH7, CH7 = chcard(7, 'CLOSE THE DOOR')

# ================================================================ 7 CLOSE THE DOOR
def runn(t, dx, dy=0): return P('n_run%d' % (int(step(t, 7) * 7) % 2), dx=dx, dy=dy)
[ev('step', 411.4 + i * .286) for i in range(6)]; ev('alarm', 411.45)
def H01(t, u): k = u / CUR_D; return grade(corrv(t, (lerp(1500, 1000, k), 620, 1.45), [runn(t, lerp(560, -120, k))]), t, shake=3)
PCH = ev('crash', T('punched', 414.2)); STB = (150, 90, 1480, 900)
def SK(t0, d, n, sd): return rico((170, 110, 1470, 880), t0, d, .97, n, sd, (240, 340), .05)
KP = SK(PCH, .24, 40, 31); [ev('tok3', k[0]) for k in KP[1:16]]
def H02(t, u): return grade(storev(t, M((420, 420, 1.6), (820, 520, 1.05), u), pcs=(cracks(t, PCH, 240, 340, L=170) + [ball_fn(t, KP, 26, .16, 1.0), sand_fn(t, [416.8, 417.4], [900, 400])]) if t >= PCH else [poly_fn([(160, 240), (320, 240), (320, 430), (160, 430)], (100, 98, 104))]), t, shake=14 * pulse(t, PCH, PCH + .3))
D1 = [(423.0, 300, 470), (425.2, 520, 640), (426.6, 330, 700)]; [ev('dent', x[0]) for x in D1]
def H03(t, u): return grade(corrv(t, M((620, 560, 1.25), (520, 580, 1.5), u), ['o_hold'], dents=D1), t)
def H04(t, u): return grade(name(closev(t, M((960, 560, 1.35), (960, 550, 1.5), u), 'o_fear', (1.05, .84, .8)), 'OWEN', t, tw('Owen', 421.8)), t, shake=8 * pulse(t, 423.0, 423.15))
def H05(t, u): return grade(slamv(t, M((960, 610, 1.9), (960, 610, 2.2), u), 1, [(425.2, 800, 430), (426.6, 1090, 760)]) * np.array([1.05, .82, .8], np.float32), t, shake=8 * hits(t, [425.2, 426.6]))
def H06(t, u): return grade(closev(t, M((960, 560, 1.5), (960, 545, 1.65), u), 'o_fear', (1.05, .84, .8)), t)
def H07(t, u): return grade(corrv(t, M((880, 600, 1.35), (900, 600, 1.45), u), ['o_turn', 'n_say'], dents=D1), t)
def H08(t, u): return grade(closev(t, M((960, 560, 1.5), (960, 550, 1.6), u), 'o_side', (1.05, .84, .8)), t)
def H09(t, u): return grade(closev(t, M((960, 560, 1.5), (960, 545, 1.7), u), 'n_stern', (1.05, .84, .8)), t)
KQ = SK(435.3, .3, 60, 33); [ev('tok3', k[0]) for k in KQ[1:40:2]]; BD = [(438.4, 900), (440.3, 380), (442.2, 1290)]; [ev('sand', x) for x, _ in BD]
def H10(t, u): return grade(label(storev(t, M((960, 540, 1.0), (900, 560, 1.12), u), pcs=[ball_fn(t, KQ, 26, .16, .9)]), '5 M', t, T('five', 435.4), y=960, size=130), t, shake=5)
def H11(t, u): dn = [ease(ramp(t, x, x + .9)) for x in (440.2, 438.3, 442.1)]; return grade(storev(t, M((900, 560, 1.12), (900, 640, 1.3), u), dn, [sand_fn(t, [x for x, _ in BD], [x for _, x in BD]), ball_fn(t, KQ, 26, .14, .7)]), t, shake=7)
DT = []; _x = 443.5; _d = .62; _g = np.random.default_rng(12)
while _x < 449: DT.append((_x, float(_g.uniform(770, 1150)), float(_g.uniform(260, 880)))); _x += _d; _d = max(.09, _d * .87)
[ev('dent', x[0]) for x in DT[:18]]
def H12(t, u): return grade(slamv(t, M((960, 540, 1.1), (960, 560, 1.45), u), 1, DT) * np.array([1.05, .82, .8], np.float32), t, shake=9 * hits(t, [d[0] for d in DT], .08))
def H13(t, u): return grade(corrv(t, M((620, 560, 1.4), (1500, 520, 1.5), u), ['o_hold', 'n_say'], dents=D1), t)       # at the other end of the corridor, wide open, is the hangar
def H14(t, u): return grade(corrv(t, M((1060, 600, 1.4), (1120, 580, 1.5), u), ['o_turn', 'n_point'], dents=D1), t)
def H15(t, u): return grade(label(hangarv(t, M((960, 700, 1.3), (960, 540, 1.0), u), (), [seg_fn([(960, 900), (960, 90)], ramp(t, 455.6, 456.6), (190, 214, 255), 6)], False, .85, False), '60 M OF AIR', t, T('sixty', 455.6), y=960, size=120), t)
def H16(t, u): return grade(closev(t, M((960, 560, 1.7), (960, 540, 2.0), u), 'n_fear', (1.1, .8, .76)), t, shake=3)
def H17(t, u): return grade(closev(t, M((960, 560, 1.4), (960, 550, 1.6), u), 'o_side', (1.05, .82, .78)), t, shake=6 * hits(t, [459.9, 460.7]))
[ev('dent', x) for x in (459.9, 460.7, 462.3, 463.7, 465.0, 466.2, 467.3, 468.2, 469.0, 469.6, 470.1, 470.5)]
def H18(t, u): return grade(slamv(t, M((1400, 500, 1.6), (1535, 500, 2.4), u)) * np.array([1.05, .82, .8], np.float32), t, shake=6 * hits(t, [462.3, 463.7, 465.0]))
def H19(t, u): return grade(closev(t, M((960, 560, 1.6), (960, 545, 1.8), u), 'o_rule', (1.05, .82, .78)), t, shake=6 * hits(t, [465.0, 466.2]))
def H20(t, u): return grade(corrv(t, M((860, 580, 1.3), (760, 560, 1.6), u), ['o_turn', 'n_say'], dents=D1), t, shake=7 * hits(t, [467.3, 468.2, 469.0, 469.6, 470.1]))
WHL = ev('creak', 470.75); OPN = ev('door_open', T('opens', 471.0)); PASS = ev('zip_big', 472.05)
def lie(n, x, y=860, r=90): return P(n, dx=x - 960, dy=y - 760, rot=r, pivot=(960, 760), s=.95)
def H21(t, u): k = 1 - ramp(t, OPN, OPN + .5) * .96; return grade(corrv(t, M((620, 580, 1.3), (760, 600, 1.15), u), ['o_hold'] if t < OPN + .35 else [], k, [lie('o_lie', 900, 930), lie('n_lie', 1250, 1000, -90)] if t >= OPN + .35 else ['n_say'], dents=D1 if t < OPN else ()), t, shake=5)
def H22(t, u): z = [ball_fn(t, [(PASS + .6, 300, 420, 0), (PASS + .68, 1900, 330, 0)], 24, .3, .8, show=False)]; return grade(corrv(t, M((960, 640, 1.2), (1000, 680, 1.3), u), [lie('o_lie', 760, 930), lie('n_lie', 1160, 1000, -90)], .04, z + [seg_fn([(-50, 440), (1960, 330)], ramp(t, PASS + .62, PASS + .7) if t < PASS + 1.1 else 0, (255, 90, 80), lerp(26, 2, ramp(t, PASS + .7, PASS + 1.1)))]), t, shake=16 * pulse(t, PASS + .6, PASS + .8))
def H23(t, u): return grade(corrv(t, M((960, 880, 1.8), (1000, 900, 2.0), u), [lie('o_lie', 760, 930), lie('n_lie', 1160, 1000, -90)], .04, alarm=False) * np.array([.55, .6, .85], np.float32), t, vig=1.0)
KZ = [(474.6, 1700, 905, 300), (475.4, 500, 905, 420), (476.2, 1300, 905, 440), (477.1, 700, 905, 460), (478.1, 1350, 905, 480), (479.15, 620, 905, 500), (480.2, 1300, 905, 520), (481.3, 700, 905, 560), (482.2, 1250, 905, 640), (485.1, 640, 905, 690), (489.45, 960, 950, 0)]; [ev('tok_far', k[0]) for k in KZ[:-1]]; SPZ = ev('splash', 489.45)
CNT = lambda t: '1' if t < 482 else '3' if t < 483.2 else '5'
def H24(t, u): return grade(label(hangarv(t, M((960, 560, 1.05), (960, 540, 1.0), u), (), [ball_fn(t, KZ, 17, .5, 6)], False, .8, False), '1 SECOND', t, tw('One', 480), y=1000, size=90), t)
def H25(t, u): return grade(label(closev(t, M((960, 560, 1.7), (960, 550, 1.85), u), 'o_shut' if t < 483.2 else 'n_up', (.55, .6, .85)), CNT(t) + ' SECONDS', t, tw('three', 482) if t < 483.2 else tw('five', 483.3), y=900, size=120), t, vig=1.0)
def H26(t, u): return grade(hangarv(t, M((960, 500, 1.15), (960, 480, 1.05), u), (), [ball_fn(t, KZ, 17, .5, 6), wind_fn(t, 200, 100, 1750, 700, 14, a=60)], False, .8, False), t)
def H27(t, u): return grade(hangarv(t, path(t, [(487.2, (960, 540, 1.0)), (489.2, (960, 760, 1.5)), (490.3, (960, 800, 1.6))]), (), [ball_fn(t, KZ, 17, .5, 4, show=t < SPZ), splash_fn(t, SPZ, 960, 955, .7)], False, lerp(.75, .4, ramp(t, 487, 490)), False), t, shake=6 * pulse(t, SPZ, SPZ + .3))
HOLES = load('shopw')[4]['holes']
def shopwv(t, cam, pcs=()): a = arr(compose('shopw', cam, ['bench'] if 0 else [P('bench'), P('swing', rot=5 * math.sin(t * 1.7))] + list(pcs))); a = a * np.array([.42, .47, .66], np.float32); a = shafts(a, HOLES[::4], cam, .62, .26, 1000, 13); return a
def H28(t, u): return grade(shopwv(t, M((960, 540, 1.35), (960, 540, 1.0), u)), t)
def H29(t, u): return grade(shopwv(t, M((560, 420, 1.9), (900, 520, 2.1), u)), t)
ev('creak', 495.9); ev('linehum', 495.6)
def H30(t, u): return grade(shopwv(t, M((960, 520, 2.4), (950, 520, 3.2), u)), t)
SXC = ev('tick', T('six', 500.1))
def H31(t, u):
    a = gymv(t, CAM0, [fn(lambda cv, cm: (dell(cv, cm, 960, 480, 262, 262, (120, 92, 70)), dell(cv, cm, 960, 480, 244, 244, (16, 18, 28))))]) * np.array([.5, .42, .4], np.float32); glow(a, 960, 480, 130, (190, 210, 255), .85, CAM0); cv = img(a).convert('RGBA'); seg_fn([(716, 820), (1204, 820)], ramp(t, SXC, SXC + .4), (255, 236, 206), 8)['fn'](cv, CAM0); text(cv, CAM0, 960, 910, '6 CM', 130, (255, 236, 206), alpha=ramp(t, SXC + .1, SXC + .3)); return grade(arr(cv), t, vig=.9)

# ================================================================ END
def I01(t, u): return grade(xfade(BLACK, tankv(t, M((960, 540, 1.0), (960, 560, 1.3), u)), ramp(u, 0, .5)), t)
def I00(t, u): return grade(gymv(t, M((960, 540, 1.0), (960, 520, 1.1), u), [GND, P('stand', set_='shop', dx=-260, dy=20), P('n_say', set_='corr', dx=-60, dy=-90, sx=-1, pivot=(1080, 540)), P('o_turn', set_='corr', dx=790, dy=-88)]), t)
def I02(t, u): return grade(clawv(t, M((960, 560, 1.1), (960, 560, 1.25), u)), t, vig=.9)
def I03(t, u): return grade(rigv(t, M((960, 500, 1.1), (960, 500, 1.2), u), False), t)
def I04(t, u): return grade(filev(M((960, 540, 1.15), (880, 560, 1.65), u), [P('rule'), ul(t, 575, 1100, 582, T('rule', 510.6))]), t)
SL9 = ev('slam', T('room', 513.8))
def I05(t, u): return grade(slamv(t, M((960, 540, 1.05), (960, 560, 1.25), u), max(.03, ramp(t, SL9 - .2, SL9))), t, shake=12 * pulse(t, SL9, SL9 + .25))
KI = rico((784, 424, 1136, 776), 517.7, .4, .88, 60, 41, (960, 776), .035); [ev('tok1', k[0]) for k in KI[1:14]]
def I06(t, u): m = [fn(lambda cv, cm: (dell(cv, cm, 860, 690, 22, 24, PLW), dline(cv, cm, [(860, 714), (860, 754)], PLW, 12), dline(cv, cm, [(832, 726), (888, 726)], PLW, 8), dline(cv, cm, [(860, 752), (846, 788)], PLW, 9), dline(cv, cm, [(860, 752), (874, 788)], PLW, 9)))]; return grade(planv(t, M((960, 600, 1.2), (960, 600, 1.8), u), [seg_fn(rectp(*SBX), 1, PLW if t < 518.6 else PLR, 11)] + m + ([ball_fn(t, KI, 16, .2, .9)] if t >= 517.7 else [])), t, shake=3 * (t > 518.4))
DRP = ev('drip', 522.6)
def I07(t, u): return grade(fadeout(clawv(t, M((960, 580, 1.5), (960, 600, 2.1), u), drop=max(0, t - DRP + .5)), t, 'c8p2', .4), t, vig=.95)
RULE_T = ev('stamp', E_('c8p2') + .75); R1, R2 = 'RULE 018', 'NEVER LET IT TOUCH THE FLOOR.'


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k: text(cv, CAM0, 960, 480, R1, 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k); text(cv, CAM0, 960, 610, R2, 78, (236, 230, 216), FI, alpha=ramp(t, RULE_T + .5, RULE_T + .8))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


TAIL_T = S_('c9p1') - 0.3; [ev('tok_far', E_('c9p1') + x) for x in (3.0, 4.4, 6.4, 9.2)]


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, TAIL_T + 0.1, TAIL_T + 1.1))
    text(cv, CAM0, 960, lerp(480, 930, k), R1, lerp(120, 44, k), (220, 36, 36), FI); text(cv, CAM0, 960, lerp(610, 980, k), R2, lerp(78, 30, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
CUTS = """0 A01|1.62 A02|3.0 A03|5.4 A04|7.0 A05|10.35 A06|11.5 A07|13.2 A08|16.1 A09|18.05 A10|20.15 A11|23.55 A12|26.65 A13|ch CH1
32.1 B01|35.2 B02|37.65 B03|39.95 B04|42.2 B05|43.85 B06|47.3 B07|48.95 B08|50.6 B09|54.1 B10|56.4 B11|57.95 B12|60.1 B13|63.95 B14|64.85 B15|70.2 B16|74.75 B17|76.4 B18|79.7 B19|ch CH2
85.53 C01|87.2 C02|89.5 C03|91.9 C04|94.45 C05|97.0 C06|97.95 C07|98.75 C08|99.65 C09|100.75 C10|103.25 C11|105.0 C12|107.95 C13|111.45 C14|114.85 C15|118.1 C16|122.4 C17|124.15 C18|126.75 C19|129.1 C20|133.0 C21|134.85 C22|138.5 C23|142.2 C24|ch CH3
145.84 D01|149.35 D02|152.3 D03|158.1 D04|164.35 D05|166.9 D06|170.8 D07|173.75 D08|177.8 D09|180.05 D10|188.75 D11|191.3 D12|ch CH4
196.18 E01|199.1 E02|201.95 E03|205.85 E04|207.3 E05|210.35 E06|213.65 E07|216.5 E08|221.1 E09|222.5 E10|226.25 E11|228.95 E12|231.7 E13|233.45 E14|236.7 E15|241.0 E16|243.1 E17|248.2 E18|250.95 E19|254.15 E20|ch CH5
260.18 F01|264.35 F02|267.25 F03|271.95 F04|274.65 F05|278.55 F06|280.4 F07|282.25 F08|286.35 F09|288.1 F10|290.6 F11|291.95 F13|293.05 F12|296.65 F14|301.05 F15|303.05 F16|306.2 F17|309.35 F18|312.95 F19|315.05 F20|316.6 F21|320.85 F22|323.25 F23|324.75 F24|328.6 F25|331.0 F26|334.6 F27|ch CH6
338.22 G01|341.4 G02|345.5 G03|349.35 G04|353.05 G05|354.65 G06|356.05 G07|360.75 G08|364.15 G09|367.5 G10|369.45 G11|372.6 G12|378.5 G13|380.05 G14|382.4 G15|385.05 G16|386.45 G17|389.5 G18|392.45 G19|394.8 G20|399.0 G21|400.3 G22|401.48 G23|403.45 G24|405.65 G25|ch CH7
411.45 H01|412.65 H02|418.85 H03|420.95 H04|425.1 H05|428.0 H06|431.0 H07|433.05 H08|434.1 H09|435.35 H10|438.4 H11|443.35 H12|448.75 H13|452.4 H14|455.05 H15|457.85 H16|459.25 H17|461.65 H18|464.4 H19|466.95 H20|470.6 H21|472.6 H22|476.0 H23|480.05 H24|482.05 H25|484.55 H26|487.25 H27|490.2 H28|493.85 H29|495.85 H30|497.1 H31
502.95 I00|505.9 I02|506.85 I03|507.75 I04|511.1 I01|513.2 I05|515.7 I06|519.95 I07|524.1 BLK|524.45 RULE|526.73 TAIL"""
SHOTS = []
for c in CUTS.replace('\n', '|').split('|'): a, n = c.split(); SHOTS.append((round(globals()['T_' + n] if a == 'ch' else float(a), 2), n))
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
