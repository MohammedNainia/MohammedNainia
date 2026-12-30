"""The paper animator for SCP-017 SHADOW PERSON (long-form, 16:9, 1920x1080). Pieces from sets.py; shadows, smoke, folding cloth,
beams, lamps, the blue plan and all light are drawn live. Engine from episodes 2 to 16.
Shots follow ../shotlist.txt; times come from the narration (voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)
    py anim.py --events        ->  ../events.json: the times of every leap, lamp, click and stamp, for the sound mix"""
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




# ================================================================ SCP-017: the views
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


# ================================================================ SCP-017: things drawn live
SMK = (17, 16, 21); LAMPS = [(590, 300), (775, 300), (1145, 300), (1330, 300), (590, 660), (775, 660), (1145, 660), (1330, 660), (250, 330), (250, 700), (1670, 330), (1670, 700), (620, 96), (960, 110), (1300, 96), (560, 930), (960, 960), (1360, 930)]
KIDP, HUTP, MASTP = (1300, 420), (560, 780), (700, 300); A0 = math.atan2(KIDP[1] - HUTP[1], KIDP[0] - HUTP[0]); AM = math.atan2(KIDP[1] - MASTP[1], KIDP[0] - MASTP[0])


def poly_fn(pts, rgb, a=255, blur=0):
    """a flat paper shape at world points; blur for shadows"""
    def f(cv, cam):
        if a <= 0: return
        c = clamp(cam); lay = Image.new('RGBA', (W, H), tuple(rgb) + (0,)); ImageDraw.Draw(lay).polygon([to_screen(x, y, c) for x, y in pts], fill=tuple(int(v) for v in rgb) + (int(a),)); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * c[2])) if blur else lay)
    return fn(f)


def wisps_fn(t, x, y, h, n=7, k=1.0, seed=3):
    """thin smoke curling off the child (feet at x, y; h tall)"""
    def f(cv, cam):
        c = clamp(cam); lay = Image.new('RGBA', (W, H), SMK + (0,)); d = ImageDraw.Draw(lay); tt = step(t, 12); g = np.random.default_rng(seed)
        for i in range(n):
            sp = g.uniform(.16, .3); ph = g.uniform(0, 1); u = (tt * sp + ph) % 1; sx = x + g.uniform(-.16, .16) * h; sy = y - g.uniform(.5, .98) * h
            for q in range(9):
                v = q / 8; px = sx + math.sin(v * 4 + tt * 1.6 + i * 2) * h * .045 * (1 + v) + (sx - x) * v * .5; py = sy - (u * .16 + v * .15) * h; r = h * .024 * (1 - v * .75) * (1 - u * .5); a, b = to_screen(px, py, c); rr = r * c[2]; d.ellipse((a - rr, b - rr, a + rr, b + rr), fill=SMK + (int(120 * k * (1 - u) * (1 - v * .7)),))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(max(1, h * .006 * c[2]))))
    return fn(f)


def kid(t, x, y, h, turn=False, alpha=1.0, sx=1.0, sy=1.0, rot=0, wisps=True):
    """the thing: feet at (x, y), h tall. turn: the round head leans to the left"""
    s = h / 815; k = P(('t' if turn else 'k') + str(int(step(t, 6) * 6) % 3), dx=x - 960, dy=y - 980, sx=s * sx, sy=s * sy, rot=rot, pivot=(960, 980), alpha=alpha, set_='kid', depth=1.0)
    return ([wisps_fn(t, x, y, h)] if wisps and alpha > .5 else []) + [k]


def openc(t, x, y, r, sx=1.0, sy=1.0, rot=0, alpha=1.0): s = r / 450; return P('open%d' % (int(step(t, 12) * 12) % 3), dx=x - 960, dy=y - 540, sx=s * sx, sy=s * sy, rot=rot, pivot=(960, 540), set_='kid', depth=1.0, alpha=alpha)
def bundle(t, x, y, w, h): return P('bun%d' % (int(step(t, 6) * 6) % 2), dx=x - 960, dy=y - 980, sx=w / 800, sy=h / 800, pivot=(960, 980), set_='kid', depth=1.0)


def wrap_fn(t, x, y, w, h, k, col=SMK):
    """black cloth folding up round a thing of w x h whose foot is at (x, y): four corners, one after another"""
    def f(cv, cam):
        for i, (x0, x1, lx) in enumerate(((-.62, .02, -.95), (.62, -.02, .95), (-.5, .3, -.5), (.5, -.3, .5))):
            q = ease(min(1, max(0, k * 1.9 - i * .28))); tip = (x + lerp(lx * w * 1.0, x1 * w * .25, q), y - lerp(.0, 1.12, q) * h - math.sin(q * 3.14) * h * .25); wv = 8 * math.sin(step(t, 12) * 9 + i)
            pts = [(x + x0 * w * 1.02, y + 8), (x + x0 * w * (1.1 - .15 * q), y - .42 * h * q), ((x + x0 * w * .8 + tip[0]) / 2 + wv, y - .86 * h * q), tip, (x + (x0 + x1) * w * .3 - x0 * w * .18, y - .66 * h * q), (x - x0 * w * .5, y - .18 * h * q), (x - x0 * w * .55, y + 8)]
            from_ = []; n = len(pts)
            for j in range(n):
                p0, p1, p2, p3 = pts[j - 1], pts[j], pts[(j + 1) % n], pts[(j + 2) % n]
                for u in np.linspace(0, 1, 6, endpoint=False): from_.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
            c = clamp(cam); d = ImageDraw.Draw(cv); S = [to_screen(a, b, c) for a, b in from_]; d.polygon(S, fill=col + (255,)); d.line(S + S[:1], fill=(74, 72, 86, 255), width=max(1, int(2.4 * c[2])))
            for e in (.3, .55, .8): dline(cv, cam, [(x + x0 * w * e, y - 4), (lerp(x + x0 * w * e, tip[0], .55), lerp(y, tip[1], .5)), (lerp(x + x0 * w * e, tip[0], .86), lerp(y, tip[1], .84))], (44, 42, 52), 6)
    return fn(f)


def lamps_glow(a, cam, pts, r=62, k=.75, off=(), col=(255, 253, 244), t=0.0):
    c = clamp(cam)
    for i, (x, y) in enumerate(pts):
        if i not in off: glow(a, x, y, r, col, k, c)
    return a


def lampoff_fn(pts, off, r=34):
    def f(cv, cam):
        for i in off: x, y = pts[i]; dell(cv, cam, x, y, r + 1, r + 1, (74, 78, 80)); dell(cv, cam, x - r * .3, y - r * .3, r * .3, r * .2, (128, 132, 134))
    return fn(f)


def beams_fn(pts, x, y, k=1.0, w=34, col=(255, 250, 214), a=46):
    """a soft beam of light from every lamp to the box"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); lay = Image.new('RGBA', (W, H), tuple(col) + (0,))
        for lx, ly in pts:
            l = Image.new('RGBA', (W, H), tuple(col) + (0,)); L = math.dist((x, y), (lx, ly)) or 1; n = (-(y - ly) / L, (x - lx) / L); ex, ey = lerp(lx, x, k), lerp(ly, y, k)
            ImageDraw.Draw(l).polygon([to_screen(lx + n[0] * w * .5, ly + n[1] * w * .5, c), to_screen(lx - n[0] * w * .5, ly - n[1] * w * .5, c), to_screen(ex - n[0] * w * 1.7, ey - n[1] * w * 1.7, c), to_screen(ex + n[0] * w * 1.7, ey + n[1] * w * 1.7, c)], fill=tuple(col) + (a,)); lay = Image.alpha_composite(lay, l)
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
    return fn(f)


WG = dict(vig=.42, tint=(1.0, 1.0, .985), contrast=1.05)               # the grade of the white room: no dark corners


def roomv(t, cam, front=(), back=(), kd=True, turn=False, off=(), fx=(), dim=0.0, kfx=None):
    """the white room. kd: the child in its box; off: dead lamps; dim 0..1: all light going"""
    ks = kfx if kfx is not None else (kid(t, 950, 684, 272, turn) if kd else [])
    cv = compose('room', cam, [lampoff_fn(LAMPS, off)] + pp(list(back)) + ks + [P('box')] + list(fx) + pp(list(front))); a = lamps_glow(arr(cv), cam, LAMPS, 58, .7 * (1 - dim), off)
    return np.clip(a * (1 - .9 * dim), 0, 255)


def glassv(t, cam, ks, front=(), k=.7, back=()):
    a = arr(compose('glass', cam, pp(list(back)) + ks + [P('pane')] + pp(list(front)))); return np.clip(lamps_glow(a, cam, [(160, 520), (1760, 520), (160, 60), (1760, 60), (160, 980), (1760, 980), (640, 40), (1280, 40)], 120, k), 0, 255)


def controlv(t, cam, red=(), who='op', blink=True):
    G_ = load('control')[4]['grid']
    def lights(cv, cam_):
        for i, (x, y) in enumerate(G_):
            if i in red: on = not blink or int(step(t, 6) * 5) % 2 == 0; dell(cv, cam_, x, y, 18, 18, (255, 54, 40) if on else (120, 24, 20))
            else: dell(cv, cam_, x, y, 15, 15, (96, 226, 134))
    a = lightmul(arr(compose('control', cam, [fn(lights)] + ([P('chairb')] if who == 'op' else []) + ([P(who)] if who else []) + [P('desk')])), [(960, 380, 620, .8)], cam, amb=.4)
    for i, (x, y) in enumerate(G_):
        if i in red: glow(a, x, y, 70, (255, 60, 40), .75, clamp(cam))
        elif i % 2 == 0: glow(a, x, y, 26, (90, 240, 140), .3, clamp(cam))
    return np.clip(a, 0, 255)


def bulbv(t, cam, on=1.0):
    a = arr(compose('bulb', cam, [P('off'), P('on', alpha=on), P('grille')])); 
    if on > .05: glow(a, 960, 540, 420, (255, 250, 226), .62 * on, clamp(cam))
    return np.clip(a * (.5 + .5 * on), 0, 255)


def flicker(t, t0, d=.9): return 1.0 if not t0 <= t < t0 + d else (0.12 if math.sin((t - t0) * 47) * math.sin((t - t0) * 19) > -.1 else .85)


def ctop(cx, cy, z): return (cx, cy, z)


def ray(p, a, l): return (p[0] + math.cos(a) * l, p[1] + math.sin(a) * l)


def longsh(p, a, l, w0, w1, col=(66, 82, 132), al=150, off=0): 
    n = (-math.sin(a), math.cos(a)); q = ray(p, a, off); e = ray(p, a, l); return poly_fn([(q[0] + n[0] * w0, q[1] + n[1] * w0), (e[0] + n[0] * w1, e[1] + n[1] * w1), (e[0] - n[0] * w1, e[1] - n[1] * w1), (q[0] - n[0] * w0, q[1] - n[1] * w0)], col, al, 2.2)


def icev(t, cam, ang=None, hut=True, mast=True, kd=True, hl=600, pcs=(), prints=False, kfx=None, holes=False, fx=(), after=()):
    """the station from above. ang: the way every shadow points; hl: how long the hut's shadow is"""
    ang = A0 if ang is None else ang; L = []
    if hut: L += [longsh(HUTP, ang, hl, 70, 70), longsh(ray(HUTP, ang + 1.57, -30), ang, hl + 44, 14, 14)]
    if mast: L += [longsh(MASTP, ang, 1700, 12, 7)]
    if kd: L += []
    L += list(fx) + [P('holes')] * holes + [P('prints')] * prints + [P('mast')] * mast + [P('hut')] * hut + pp(list(pcs)) + (kfx if kfx is not None else [P('kid%d' % (int(step(t, 6) * 6) % 2), s=1.25, pivot=KIDP)] if kd else []) + list(after)
    return np.clip(arr(compose('topice', cam, L)) * np.array([1.02, .97, .92], np.float32), 0, 255)


def arcv(t, cam, pcs=(), sun=(300, 520), glow_k=.6, tn=(1, 1, 1)):
    a = arr(compose('arctic', cam, [P('sun', dx=sun[0] - 300, dy=sun[1] - 520)] * (sun is not None) + pp(list(pcs))))
    if sun is not None: glow(a, sun[0], sun[1], 190, (255, 200, 110), glow_k, clamp(cam))
    return np.clip(tint(a, tn), 0, 255)


def sh_side(x, y, l, w, d=1, al=130): return poly_fn([(x - 6 * d, y - w * .25), (x + d * l, y - w * .5 + 6), (x + d * l * 1.02, y), (x + d * l, y + w * .5), (x - 6 * d, y + w * .25)], (70, 84, 134), al, 2.5)


def runsh(k, al=170):
    """his own shadow, thrown ahead of him: feet at (960, 1060), the head at the child's feet when k = 1"""
    y = lambda v: 1062 - 596 * (1 - (1 - v * k) ** 1.7) / 1.0 if k else 1062
    pts = [(-46, 0), (-58, .3), (-50, .52), (-74, .56), (-60, .8), (-22, .84), (-15, .87), (-24, .93), (-13, 1.0), (13, 1.0), (24, .93), (15, .87), (22, .84), (60, .8), (74, .56), (50, .52), (58, .3), (46, 0)]
    sc_ = lambda v: 1.5 * (1 - .86 * (1 - (1 - v * k) ** 1.7)); TX, KX = 640, 1190; return poly_fn([(lerp(TX, KX, (1062 - y(v)) / 596) + a * sc_(v), y(v)) for a, v in pts], (70, 80, 128), al, 2.0)


def closev(t, cam, nm, col=(1, 1, 1), snow=False, amb=.62, dy=0, dx=0, extra=(), lp=(960, 480, 560, .6)):
    a = arr(compose('snowc' if snow else 'close', cam, [P(nm, dy=dy, dx=dx, pivot=(960, 1000), set_='close')] + list(extra))); return np.clip(tint(lightmul(a, [lp], cam, amb=amb), col), 0, 255)


def tentv(t, cam, i='ing', d='doc', pcs=()): return np.clip(lightmul(arr(compose('tent', cam, pp([i, d, 'table']) + list(pcs))), [(960, 780, 460, .75 * flick(t)), (960, 480, 380, .35)], cam, amb=.42) * WARM, 0, 255)


def spacev(t, cam, cone=1.0, pcs=(), night=1.0, rot=0.0):
    ex, ey, er = 1160, 540, 150; L = 1500 * cone
    f = [poly_fn([(ex, ey - er), (ex + L, ey - er * (1 - .5 * cone)), (ex + L, ey + er * (1 - .5 * cone)), (ex, ey + er)], (3, 3, 7), 236, 3)] if cone > 0 else []
    a = arr(compose('space', cam, [P('sun', rot=.8 * math.sin(rot * .5), s=1.05, pivot=(-140, 540))] + f + [P('earth')] + [P('night', alpha=night)] + pp(list(pcs)))); glow(a, -140, 540, 640, (255, 190, 90), .5, clamp(cam)); return np.clip(a, 0, 255)


def cubev(t, cam, k=1.0, pcs=()):
    a = arr(compose('cube', cam, ['cube' and P('cube'), P('slit', alpha=k)] + pp(list(pcs)) + [P('fence')])); [glow(a, 910, y, 60, (255, 250, 226), .5 * k, clamp(cam)) for y in (650, 760, 876)]; return np.clip(a, 0, 255)


PLW = (222, 236, 250)
PLL = [(560, 330), (560, 540), (560, 750), (1360, 330), (1360, 540), (1360, 750), (740, 150), (960, 150), (1180, 150), (740, 930), (960, 930), (1180, 930)]


def dash(cv, cam, a, b, k, w=4, col=PLW, n=22, al=255):
    if k <= 0: return
    for i in range(n):
        u0, u1 = i / n, (i + .6) / n
        if u0 < k: u1 = min(u1, k); dline(cv, cam, [(lerp(a[0], b[0], u0), lerp(a[1], b[1], u0)), (lerp(a[0], b[0], u1), lerp(a[1], b[1], u1))], col, w, al)


def seg(cv, cam, pts, k, w=6, col=PLW):
    """a line that draws itself along its points"""
    Ls = [math.dist(p, q) for p, q in zip(pts, pts[1:])]; T_ = sum(Ls) * min(1, max(0, k)); out = [pts[0]]
    for p, q, l in zip(pts, pts[1:], Ls):
        if T_ <= 0: break
        u = min(1, T_ / l); out.append((lerp(p[0], q[0], u), lerp(p[1], q[1], u))); T_ -= l
    if len(out) > 1 and k > 0: dline(cv, cam, out, col, w)


def planv(t, cam, room=1.0, cage=0.0, wires=0.0, dim=0.0, lamps=(), rays=0.0, kd=0.0, blockk=0.0, crossk=0.0, extra=()):
    def f(cv, cam_):
        c = clamp(cam_); seg(cv, cam_, [(540, 130), (1380, 130), (1380, 950), (540, 950), (540, 130)], room, 9); seg(cv, cam_, [(520, 110), (1400, 110), (1400, 970), (520, 970), (520, 110)], room, 4)
        for i, (x, y) in enumerate(PLL):
            q = lamps[i] if i < len(lamps) else 0
            if q > 0:
                if rays: dash(cv, cam_, (x, y), (960, 560), rays * .84, 3, (255, 236, 150), 26, 220)
                s = lerp(2.2, 1, ease(q)); dell(cv, cam_, x, y, 26 * s, 26 * s, (255, 232, 140), a=255 * q); dell(cv, cam_, x, y, 14 * s, 14 * s, (255, 252, 226), a=255 * q)
        if wires: [seg(cv, cam_, [(960 + sx * 120, 135), (960 + sx * 84, 455)], wires, 4) for sx in (-1, 1)]
        if cage: seg(cv, cam_, [(856, 456), (1064, 456), (1064, 664), (856, 664), (856, 456)], cage, 8); seg(cv, cam_, [(856, 456), (884, 432), (1092, 432), (1092, 640), (1064, 664)], cage, 5); seg(cv, cam_, [(1064, 456), (1092, 432)], cage, 5)
        if dim > 0: seg(cv, cam_, [(856, 700), (1064, 700)], dim, 4); [seg(cv, cam_, [(x, 688), (x, 712)], dim, 4) for x in (856, 1064)]; text(cv, c, 960, 734, '1 M', 38, PLW, FCB, alpha=dim)
        if dim > 1: seg(cv, cam_, [(1078, 690), (1118, 654)], dim - 1, 4); text(cv, c, 1150, 690, '0.5 M', 34, PLW, FCB, alpha=dim - 1)
        if blockk: dell(cv, cam_, 700, 540, 40, 66, (236, 190, 120), a=255 * blockk)
        if crossk: seg(cv, cam_, [(640, 470), (760, 610)], crossk * 2, 14, (235, 70, 56)); seg(cv, cam_, [(760, 470), (640, 610)], crossk * 2 - 1, 14, (235, 70, 56))
    pcs = [fn(f)]
    if blockk: pcs = [poly_fn([(600, 540), (700, 480), (870, 420), (870, 690), (700, 600)], (10, 20, 44), 150 * blockk, 3)] + pcs
    return np.clip(arr(compose('plan', cam, pcs + (kid(t, 960, 656, 166, alpha=kd, wisps=False) if kd else []) + list(extra))), 0, 255)


def white(t, a, t0, d=.5, k=1.0): q = (1 - ramp(t, t0 + .06, t0 + d)) if t >= t0 else 0; return xfade(a, WHITE, q * k)


# ================================================================ COLD OPEN
STEP = tw('one', 4.0); LEAP = ev('leap', tw('nothing', 6.3) + .15); GONE = LEAP + .34


def mansh(k, al=120):
    """the man's shadow: across the floor, then up and over the glass"""
    x = lerp(470, 1000, k); return [poly_fn([(420, 1000), (480, 1012), (min(x, 830), lerp(1006, 720, min(1, k * 1.5))), (min(x, 800), lerp(986, 690, min(1, k * 1.5)))], (92, 100, 112), al, 5)] + ([poly_fn([(806, 688), (806, lerp(688, 380, (k - .6) / .4)), (lerp(806, 960, (k - .6) / .4), lerp(688, 400, (k - .6) / .4)), (lerp(806, 1010, (k - .6) / .4), 688)], (92, 100, 112), al + 20, 6)] if k > .6 else [])


def A01(t, u):                                                          # a man in a silver suit changes a lamp; behind him, in the box, a small black shape
    return grade(roomv(t, hand_held(M((820, 500, 1.12), (800, 490, 1.25), u), t, 4), [P('ladder'), P('man', rot=.8 * math.sin(t * 3), pivot=(440, 800))], turn=True, off=(12,)), t, **WG)


def A02(t, u):                                                          # one step to the left: his shadow slides over the glass
    k = ease(ramp(t, STEP, LEAP - .1)); return grade(roomv(t, hand_held(M((800, 490, 1.25), (800, 500, 1.25), u), t, 6), ['ladder', 'man2' if t > STEP else 'man'], turn=True, off=(12,), fx=mansh(k)), t, **WG)


def A03(t, u):                                                          # it leaps. three fast frames. white
    cam = (800, 500, 1.25)
    if t < LEAP: a = roomv(t, cam, ['ladder', 'man2'], turn=True, off=(12,), fx=mansh(1))
    elif t < LEAP + .12: a = roomv(t, cam, ['ladder', 'man2'], off=(12,), kfx=[openc(t, 860, 520, 150, 1.5, .9, -14)])
    elif t < LEAP + .24: a = roomv(t, cam, ['ladder', 'man2', openc(t, 560, 520, 330)], off=(12,), kd=False)
    else: a = roomv(t, cam, ['ladder', bundle(t, 440, 800, 420, 660)], off=(12,), kd=False)
    return grade(white(t, a, LEAP + .36, 1.9) if t >= LEAP + .36 else a, t, shake=10 * pulse(t, LEAP, LEAP + .3), **WG) if t < LEAP + .36 else grade(xfade(WHITE, roomv(t, M((780, 620, 1.2), (780, 640, 1.3), u), ['ladder_f', 'deadlamp'], off=(12,), turn=True), ease(ramp(t, LEAP + .9, LEAP + 2.0))), t, **WG)


ev('clatter', LEAP + .55)


def A04(t, u): return grade(roomv(t, path(u, [(0, (520, 900, 1.9)), (CUR_D * .5, (560, 900, 2.1)), (CUR_D, (840, 660, 1.6))]), ['ladder_f', 'deadlamp'], off=(12,), turn=True), t, **WG)   # the ladder, the lamp on the floor; the shape back in its box
def A05(t, u): return grade(glassv(t, M((960, 560, 1.0), (960, 480, 1.5), u), kid(t, 960, 1000, 640)), t, **WG)      # it looks like a small child made of smoke
TCH = tw('touches', 18.8); TAK = ev('take', tw('takes', 20.2))


def A06(t, u):                                                          # a shadow falls across the glass, and it turns its head
    k = ease(ramp(t, TCH - .5, TAK)); x = lerp(1900, 1010, k); s = poly_fn([(x, 1080), (x + 20, 560), (x + 120, 400), (x + 60, 330), (x + 70, 190), (x + 180, 130), (x + 300, 200), (x + 300, 330), (x + 250, 400), (x + 900, 560), (x + 900, 1080)], (58, 64, 78), 170, 9)
    a = glassv(t, M((960, 500, 1.35), (960, 460, 1.55), u), kid(t, 960, 1000, 640) if t < TAK else [openc(t, 960, 520, lerp(260, 1100, ease(ramp(t, TAK, TAK + .3))))], [s] if t < TAK else []); return grade(a, t, shake=6 * pulse(t, TAK, TAK + .3), **WG)


FL1 = ev('flicker', tw('light', 23.7) + .1)


def A07(t, u): return grade(roomv(t, M((960, 540, 1.0), (960, 520, 1.25), u), off=(3,) if flicker(t, FL1, .8) < .5 else (), back=[beams_fn(LAMPS, 960, 520, ease(ramp(u, .1, 1.6)), 26, a=60)]), t, **WG)   # surrounded by light
FL2 = ev('flicker', tw('lights', 27.2))
def A08(t, u): return grade(bulbv(t, M((960, 540, 1.0), (960, 540, 1.35), u), flicker(t, FL2, 1.1)), t, vig=.6)          # those lights can never go out
def A09(t, u): return grade(cubev(t, M((960, 660, 1.7), (960, 600, 1.0), u)), t)                         # and it is not to save the people in that building
TT = ev('stamp', tw('SCP-017', 32))


def A10(t, u):
    cam = M((960, 540, 1.3), (960, 540, 1.38), u); cv = img(filev(cam, [P('blank')])).convert('RGBA'); stamp_on(cv, 'st_title', t, TT, (960, 540), cam, .62); return grade(capped(arr(cv), 'OBJECT CLASS: KETER', t, TT + 1.0, y=1000, size=48), t, shake=10 * pulse(t, TT, TT + .2))


T_CH1, CH1 = chcard(1, 'ONE LAMP'); T_CH2, CH2 = chcard(2, 'THE CHILD'); T_CH3, CH3 = chcard(3, 'WHAT IT DOES'); T_CH4, CH4 = chcard(4, 'THE BOX OF LIGHT'); T_CH5, CH5 = chcard(5, 'THE LONG SHADOW'); T_CH6, CH6 = chcard(6, 'THE CLOCK HAND'); T_CH7, CH7 = chcard(7, 'THE BIGGEST SHADOW')
# ================================================================ 1 ONE LAMP
RL = 44; RED1 = ev('alarm', tw('red', 40.7))
def B01(t, u): return grade(controlv(t, path(u, [(0, (960, 540, 1.0)), (RED1 - 37.9, (960, 480, 1.1)), (CUR_D, (1356, 326, 2.0))]), (RL,) if t >= RED1 else ()), t)      # one small light turns red
BRN = ev('burn', tw('burned', 42.7))


def B02(t, u):                                                          # a lamp has burned out
    on = 1.0 if t < BRN - .5 else flicker(t, BRN - .5, .5) if t < BRN else 0.0; return grade(bulbv(t, M((960, 540, 1.1), (960, 540, 1.3), u), on), t, vig=.7)


def B03(t, u):                                                          # hands check the dials: generator 1, generator 2
    def needles(cv, cam):
        for x, v in ((570, .93), (1350, .9)): a = lerp(2.5, 6.92, v + .012 * math.sin(t * 5 + x)); dline(cv, cam, [(x, 500), (x + math.cos(a) * 176, 500 + math.sin(a) * 176)], (190, 30, 30), 11); dell(cv, cam, x, 500, 20, 20, (40, 36, 34))
    q = ease(ramp(u, 1.4, 2.0)); return grade(lightmul(arr(compose('dials', M((960, 540, 1.0), (960, 560, 1.12), u), [P('l0'), P('l1'), fn(needles), P('hand', dx=780 * q + 5 * math.sin(t * 4), dy=6 * math.sin(t * 3))])), [(960, 480, 700, .7)], CAM0, amb=.5), t)


CAL = ev('phone', tw('call', 48.4))


def B04(t, u):                                                          # the red phone, at once
    k = 1 - ease(ramp(t, CAL - .7, CAL)); up = ease(ramp(t, CAL + .15, CAL + .7)); return grade(lightmul(arr(compose('phone', M((960, 580, 1.0), (960, 540, 1.25), u), [P('base'), P('set_', dy=-190 * up, rot=-6 * up), P('hand', dx=260 * k, dy=-420 * k - 190 * up)])), [(960, 540, 620, .8)], CAM0, amb=.4), t, shake=3 * pulse(t, CAL, CAL + .15))


def B05(t, u): return grade(lightmul(doorv(t, M((960, 560, 1.0), (960, 560, 1.15), u), 0.0), [(960, 560, 900, .3)], CAM0, amb=.8), t)       # somebody has to go in
def doorv(t, cam, k, who=None, whokw=None):
    """the steel door; k 0..1: how far it has slid open; the white behind it"""
    cv = compose('sdoor', cam, [P('leaf', dx=-560 * k)] + ([P(who, **(whokw or {}))] if who else [])); a = arr(cv); c = clamp(cam); glow(a, 960, 236, 120, (255, 252, 236), .5, c); [glow(a, 960 + d * 150, 236, 70, (255, 252, 236), .5, c) for d in (-1, 1)]
    if k > 0: glow(a, 960, 580, 330 * (0.4 + .8 * k), (255, 253, 244), .5 * k, c)
    return np.clip(a, 0, 255)


GLT = [ev('shine', x) for x in (tw('suit', 53.8), tw('mirror', 57.2))]


def B06(t, u):                                                          # a suit like a mirror cut into the shape of a person
    a = arr(compose('suit', M((960, 560, 1.0), (960, 400, 1.7), u), [P('hook'), P('suit')])); a = lightmul(a, [(960, 480, 460, .45)], CAM0, amb=.42); c = clamp(M((960, 560, 1.0), (960, 400, 1.7), u))
    for x in GLT:
        if x <= t < x + .7: q = (t - x) / .7; glow(a, lerp(860, 1060, q), lerp(200, 800, q), 60, (255, 255, 255), .85 * math.sin(q * 3.14), c)
    return grade(np.clip(a, 0, 255), t)


def B07(t, u): return grade(doorv(t, M((960, 600, 1.05), (960, 540, 1.3), u), 0.0, 'back'), t)             # at the steel door, one warning
WRN = ev('buzz', tw('front', 61.8))


def topv(t, cam, pcs=(), off=(), fx=(), turn=0, bm=0.0, kd=True):
    L = load('top')[4]['lamps']; a = arr(compose('top', cam, [lampoff_fn(L, off, 25)] + ([beams_fn(L, 960, 540, bm, 24, col=(255, 226, 130), a=84)] if bm else []) + list(fx) + ([P('kid%d' % (int(step(t, 6) * 6) % 2))] if kd else []) + [P('box')] + pp(list(pcs)))); return np.clip(lamps_glow(a, cam, L, 44, .7, off), 0, 255)


def fig(x, y, rot=0, s=1.0): return P('fig', dx=x - 960, dy=y - 540, rot=rot, s=s, pivot=(960, 540))


def B08(t, u):                                                          # never step in front of a lamp that still works
    L = load('top')[4]['lamps'][8]; k = ease(ramp(t, WRN - .5, WRN + .3)); y = lerp(860, 552, k); sh = [poly_fn([(700, 530), (700, 574), (lerp(700, 1030, ramp(t, WRN + .1, WRN + .5)), 640), (lerp(700, 1030, ramp(t, WRN + .1, WRN + .5)), 470)], (60, 66, 82), 170, 4)] if t > WRN + .05 else []
    a = topv(t, M((900, 540, 1.15), (860, 540, 1.6), u), [fig(690, y, 90, 1.2)], fx=sh); cv = img(a).convert('RGBA'); c = clamp(M((900, 540, 1.15), (860, 540, 1.6), u)); q = slam(t, tw('still', 63.2))
    if q: seg(cv, c, [(620, 470), (770, 620)], q * 2, 13, (220, 40, 36)); seg(cv, c, [(770, 470), (620, 620)], q * 2 - 1, 13, (220, 40, 36))
    return grade(arr(cv), t, vig=.5)


DOP = ev('door', 66.4)
def B09(t, u): k = ease(ramp(t, DOP, DOP + 1.3)); return grade(doorv(t, M((960, 580, 1.1), (960, 560, 1.45), u), k, 'in' if t > DOP + 1 else 'back', dict(dy=-20 * ramp(t, DOP + 1, DOP + 3))), t)     # the door opens. white
def B10(t, u): f = int(step(t, 3) * 3) % 2; return grade(roomv(t, M((760, 580, 1.2), (740, 580, 1.4), u), back=[P('walk%d' % (f + 1), dx=lerp(-150, 0, u / CUR_D), dy=0)], off=(2,), turn=True), t, **WG)   # sideways, along the wall
def B11(t, u):                                                          # from above: a tiny figure goes round the edge
    keys = [(0, (560, 960)), (2.4, (560, 300)), (3.0, (600, 116)), (6.2, (1240, 116)), (7.4, (1330, 190))]; p = path(u, [(a, b + (0,)) for a, b in keys]); return grade(topv(t, M((960, 540, 1.02), (1000, 480, 1.25), u), [fig(p[0], p[1], 90 if u < 2.7 else 0, 1.1)], off=(14,)), t, vig=.5)


CLK = ev('lampclick', tw('lamp', 80.1) + .3)
def B12(t, u): return grade(roomv(t, M((1100, 480, 1.5), (1000, 500, 1.6), u), off=(3,) if t < CLK else (), turn=t < CLK + .8), t, **WG)      # the new lamp clicks on; the head turns back


# ================================================================ 2 THE CHILD
def C01(t, u):                                                          # the outline and the ruler: 80 cm
    k = tw('eighty', 85.7); cv = img(filev(M((960, 540, 1.05), (980, 560, 1.3), u), [P('ruler')])).convert('RGBA'); return grade(capped(arr(cv), '80 CM', t, k, y=960, x=130, size=80), t)
FA, FL_, FH_ = tw('arms', 92.5), tw('legs', 93.4), tw('head', 94.4); [ev('fill', x) for x in (FA, FL_, FH_)]
def C02(t, u): return grade(filev(M((940, 560, 1.3), (900, 560, 1.6), u), [P('ruler')] + [P(n, alpha=ease(ramp(t, x, x + .5))) for n, x in (('f_arms', FA), ('f_legs', FL_), ('f_head', FH_))]), t)     # it fills with smoke


def headv(t, cam, fx=(), sc=1.0): return np.clip(lamps_glow(arr(compose('glass', cam, [P('head%d' % (int(step(t, 6) * 6) % 3), set_='kid', s=sc, pivot=(960, 560), depth=1.0)] + list(fx))), cam, [(160, 520), (1760, 520), (160, 60), (1760, 60), (160, 980), (1760, 980)], 120, .6), 0, 255)
def C03(t, u): return grade(headv(t, M((960, 560, 1.0), (960, 560, 1.9), u)), t, vig=.55)                  # no eyes. no mouth
def C04(t, u):                                                          # a lens to the glass: only more smoke
    k = 1 - ease(ramp(u, 0, .8)); dx = 500 * k + 6 * math.sin(t * 1.7); dy = 260 * k + 5 * math.sin(t * 2.3)
    def big(cv, cam):
        im, off = load('kid')[1]['head%d' % (int(step(t, 6) * 6) % 3)]; sub = Image.new('RGBA', (W, H), (228, 232, 232, 255)); draw(sub, im, off, P('head', s=.62, dx=dx + 30, dy=dy - 60, pivot=(960, 560)), clamp(cam)); m = Image.new('L', (W, H), 0); c = clamp(cam); x, y = to_screen(990 + dx, 450 + dy, c); r = 186 * c[2]; ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=255); cv.paste(sub, (0, 0), m)
    return grade(glassv(t, M((960, 540, 1.05), (960, 500, 1.3), u), kid(t, 960, 1000, 640), [fn(big), P('lens', dx=dx, dy=dy), P('lens_h', dx=dx, dy=dy)]), t, **WG)
def C05(t, u): return grade(glassv(t, M((960, 560, 1.5), (960, 540, 1.05), u), kid(t, 960, 1000, 640, turn=u > 2.6)), t, **WG)       # wrapped around what?
PEEL = [ev('paper', tw('tried', 111.8) + i * .85) for i in range(6)]


def C06(t, u):                                                          # layers of black paper peel away. under each one is another
    n = 7; L = []
    for i in range(n, -1, -1):
        q = ease(ramp(t, PEEL[i], PEEL[i] + .75)) if i < 6 else 0
        if q >= 1: continue
        g = 14 + (i % 3) * 13; s = 1 - i * .035; x0, y0 = 960 + q * 1100 * (1 if i % 2 else -1), 540 - q * 160; r = math.radians((-4 + i * 3.1) + q * 50 * (1 if i % 2 else -1)); w, h = 330 * s, 420 * s
        P_ = [(x0 + math.cos(r) * a - math.sin(r) * b, y0 + math.sin(r) * a + math.cos(r) * b) for a, b in ((-w, -h), (-w * .1, -h * 1.03), (w, -h * .97), (w * 1.02, h * .1), (w, h), (0, h * .98), (-w * 1.03, h), (-w * .98, 0))]
        L += [poly_fn([(a + 9, b + 13) for a, b in P_], (120, 126, 130), 120, 8), poly_fn(P_, (g, g - 1, g + 5), 255), fn(lambda cv, cam, P_=P_: dline(cv, cam, P_ + P_[:1], (92, 90, 104), 3))]
    return grade(arr(compose('kid', M((960, 540, 1.0), (960, 540, 1.3), u), L)), t, vig=.5)


RUL = tw('say', 119.1)


def C07(t, u):                                                          # the file line, typed
    s1, s2, s3 = 'The possibility that something', 'is underneath has not been', 'ruled out.'; n = max(0, int((t - 118.6) * 17)); [None]
    def f(cv, cam):
        c = clamp(cam); m = n
        for i, s in enumerate((s1, s2, s3)): q = s[:max(0, m)]; m -= len(s); text(cv, c, 580, 560 + i * 74, q, 41, (30, 26, 24), FCB, 'lm')
    a = filev(M((960, 560, 1.15), (960, 620, 1.45), u), [P('typed'), fn(f)]); k = ramp(t, tw('ruled', 122.3), tw('ruled', 122.3) + .5)
    cam = M((960, 560, 1.15), (960, 620, 1.45), u); cv = img(a).convert('RGBA'); 
    if k: seg(cv, cam, [(576, 744), (840, 744)], k, 9, (200, 30, 30))
    return grade(arr(cv), t)
[ev('type', 118.7 + i * .35) for i in range(12)]


# ================================================================ 3 WHAT IT DOES
def D01(t, u): return grade(roomv(t, M((960, 540, 1.3), (960, 530, 1.9), u), back=[beams_fn(LAMPS, 960, 520, 1, 26, a=50)]), t, **WG)       # in the light, nothing at all
SHF = tw('falls', 131.9); LP2 = ev('leap', tw('leaps', 134.3))


def pencv(t, cam, k, kfx=None, pc='pencil', y=0): return glassv(t, cam, kid(t, 930, 1000, 620, turn=k > .2) if kfx is None else kfx, ([poly_fn([(1236, 420), (1250, 420), (lerp(1236, 1010, k), lerp(420, 960, k)), (lerp(1236, 960, k), lerp(420, 940, k))], (70, 78, 92), 170, 5)] if k > 0 else []) + [P(pc, dy=y)])
def D02(t, u): return grade(pencv(t, M((1000, 540, 1.0), (1040, 520, 1.25), u), ease(ramp(t, SHF - .1, SHF + 1.4)), y=-560 * (1 - ease(ramp(u, 0, 1.0))) + 60), t, **WG)       # a pencil on a string; its shadow slides down the glass


def D03(t, u):                                                          # three fast frames
    cam = (1040, 520, 1.25); q = t - LP2
    if q < 0: a = pencv(t, cam, 1, y=60)
    elif q < .13: a = pencv(t, cam, 0, [openc(t, 1080, 620, 260, 1.0, 1.2, 30)], y=60)
    elif q < .27: a = pencv(t, cam, 0, [], y=60); a = glassv(t, cam, [], [P('pencil', dy=60), openc(t, 1250, 500, 300)])
    elif q < .42: a = glassv(t, cam, [], [P('string', dy=60), bundle(t, 1250, 700, 220, 360)])
    else: a = glassv(t, cam, kid(t, 930, 1000, 620), [P('string', dy=60, rot=7 * math.exp(-(q - .4) * .8) * math.sin(q * 5), pivot=(1250, -60))])
    return grade(a, t, shake=9 * pulse(t, LP2, LP2 + .3), **WG)


DSH, DTH = tw('shadow', 136.6), tw('thing', 139)


def D04(t, u):                                                          # not the shadow: the thing that made it
    cam = M((1000, 560, 1.0), (1060, 540, 1.12), u); a = pencv(t, cam, 1, y=60); cv = img(a).convert('RGBA'); k1 = ramp(t, 137.55, 137.9); k2 = ease(ramp(t, DTH, DTH + .5)); c = clamp(cam)
    if k1: seg(cv, c, [(1010, 620), (1170, 800)], k1 * 2, 15, (214, 40, 36)); seg(cv, c, [(1170, 620), (1010, 800)], k1 * 2 - 1, 15, (214, 40, 36)); text(cv, c, 1280, 800, 'THE SHADOW', 58, (214, 40, 36), FI, 'lm', alpha=k1)
    if k2: seg(cv, c, [(1250 + math.cos(q) * 110, 510 + math.sin(q) * 200) for q in np.linspace(-1.5, 4.9, 40)], k2, 13, (30, 130, 70)); text(cv, c, 1390, 500, 'THE THING', 58, (30, 130, 70), FI, 'lm', alpha=ramp(t, DTH + .3, DTH + .6))
    return grade(arr(cv), t, **WG)
[ev('mark', x) for x in (137.6, DTH)]


WR = tw('opens', 141.7); CLS = tw('closes', 142.9); BIG = tw('big', 147.7)
for _x in (WR, CLS, tw('around', 143.4), tw('completely', 144.4)): ev('fold', _x)


def chairv(t, cam, pcs): return np.clip(lamps_glow(arr(compose('chair', cam, pp(list(pcs)))), cam, [(150, 260), (640, 260), (1280, 260), (1770, 260)], 110, .6), 0, 255)
def D05(t, u):                                                          # the cloth folds round a chair, corner by corner
    k = ramp(t, CLS - .3, CLS + 2.4); op = 1 - ramp(t, CLS - .3, CLS); pre = [openc(t, 950, 900, lerp(80, 420, ease(ramp(t, WR - .1, WR + .8))), 1.25, .34, alpha=1)] if k < .06 else []
    return grade(chairv(t, M((960, 600, 1.05), (960, 620, 1.2), u), pre + ['chair'] + ([wrap_fn(t, 950, 990, 540, 800, k)] if k > 0 else [])), t, **WG)
def D06(t, u):                                                          # for a moment, it is as big as whatever it caught
    b = 1 + .015 * math.sin(t * 6); return grade(chairv(t, M((960, 620, 1.2), (960, 620, 1.05), u), [bundle(t, 950, 992, 600 * b, 790 / b)]), t, **WG)
SHK = tw('goes', 150.6)
def D07(t, u):                                                          # and it shrinks, back to a child's size
    k = held(t, [(0, 0), (SHK + .1, .25), (SHK + .45, .5), (SHK + .8, .72), (SHK + 1.15, 1)], 12); return grade(chairv(t, M((960, 640, 1.05), (960, 740, 1.45), u), [bundle(t, 950, 992, lerp(600, 230, k), lerp(790, 380, k))] if k < 1 else kid(t, 950, 992, 360)), t, **WG)
[ev('fold', SHK + x) for x in (.1, .45, .8, 1.15)]
def D08(t, u): return grade(chairv(t, M((960, 700, 1.3), (960, 900, 2.0), u), []), t, **WG)                  # no pieces. no dust
QM = ev('mark', tw('ever', 165.9))


def D09(t, u):                                                          # pencil, chair, man, truck... and a question mark
    cam = M((560, 560, 1.7), (1120, 570, 1.25), min(CUR_D, u * 1.25)); cv = compose('file', cam, [P('sils')]); k = slam(t, QM); text(cv, clamp(cam), 1590, 630, '?', 330 * lerp(1.5, 1, k), (196, 26, 30), FI, alpha=k); return grade(arr(cv), t, shake=5 * pulse(t, QM, QM + .15))
def D10(t, u): return grade(fadeout(glassv(t, M((960, 420, 1.7), (960, 380, 2.2), u), kid(t, 960, 1000, 640)), t, 'c3p7', .4), t, **WG)       # remember that


# ================================================================ 4 THE BOX OF LIGHT
def E01(t, u): return grade(planv(t, M((960, 540, 1.0), (960, 540, 1.12), u), room=ramp(u, .1, 2.6), kd=ease(ramp(t, tw('something', 174.3), 174.9))), t)     # how do you lock up something that eats whatever blocks the light?
NTH = ev('mark', tw('nothing', 178.6))
def E02(t, u): return grade(planv(t, M((960, 540, 1.12), (880, 540, 1.3), u), kd=1, lamps=[0, 1], blockk=1 - .75 * ramp(t, NTH + .5, NTH + .9), crossk=ramp(t, NTH, NTH + .4)), t)       # you make sure that nothing does
CG_, WD, WI = tw('acrylic', 181.8), tw('meter', 183.5), tw('hangs', 186.6)
def E03(t, u): return grade(planv(t, path(u, [(0, (960, 560, 1.3)), (CUR_D * .5, (960, 560, 1.7)), (CUR_D, (960, 480, 1.1))]), cage=ramp(t, 180.9, CG_ + .5), kd=1, dim=ramp(t, WD, WD + .5) + ramp(t, tw('half', 184.7), 185.3), wires=ramp(t, WI, WI + .7)), t)     # the cage
LTS = [tw('walls', 193.1) + i * .07 for i in range(6)] + [tw('ceiling', 194.3) + i * .1 for i in range(3)] + [tw('floor', 195.5) + i * .1 for i in range(3)]; [ev('lampclick', LTS[i]) for i in (0, 3, 6, 9)]
PNT = ev('hum', tw('point', 197.4))
def E04(t, u): return grade(planv(t, M((960, 540, 1.0), (960, 540, 1.08), u), cage=1, wires=1, kd=1, dim=0, lamps=[ramp(t, x, x + .25) for x in LTS], rays=ease(ramp(t, PNT, PNT + .9))), t)     # lamps on every side, all pointing at the cage
def E05(t, u): return grade(roomv(t, M((960, 540, 1.2), (960, 520, 1.7), u), back=[beams_fn(LAMPS, 960, 520, 1, 30, a=60 + int(14 * math.sin(t * 3)))]), t, **WG)       # never a dark side
HL = [ev('lampclick', x) for x in (tw('One', 206), tw('lamps', 209.6), tw('all', 210), tw('around', 210.5), tw('it', 210.9))]


def handv(t, cam):
    L = [i for i, x in enumerate(HL) if t >= x]; P0 = [(180, 860), (1740, 860), (180, 200), (1740, 200), (960, 60)]; n = len(L); al = {0: 0, 1: .8, 2: .45, 3: .25, 4: .12, 5: 0.0}[n]; sh = []
    for i in L:
        x, y = P0[i]; sh.append(P('shade', dx=(960 - x) * .2, dy=(540 - y) * .16 - 10, s=1.06, pivot=(960, 900), alpha=al, blur=5))
    if t >= tw('disappears', 212.3): sh = []
    a = arr(compose('handw', cam, sh + [P('hand')] + [P('l%d' % i) for i in L])); am = [.28, .62, .78, .88, .95, 1.03][n]; a = lightmul(a, [(P0[i][0], P0[i][1], 460, .5) for i in L], cam, amb=am); [glow(a, P0[i][0], P0[i][1], 110, (255, 246, 214), .6, clamp(cam)) for i in L]; return np.clip(a, 0, 255)
def E06(t, u): return grade(handv(t, M((960, 560, 1.0), (980, 560, 1.12), u)), t, vig=.5)                    # one lamp: a shadow
def E07(t, u): return grade(handv(t, M((980, 560, 1.12), (960, 540, 1.0), u)), t, vig=.5)                    # lamps all around: no shadow
GEN = ev('generator', tw('generators', 216.2))


def gensv(t, cam, on, who=None):
    def nd(cv, cam_):
        for i, (x, y) in enumerate(((720, 610), (1520, 610))): a = 2.6 if not on[i] else 5.6 + .06 * math.sin(t * 21); dline(cv, cam_, [(x, y), (x + math.cos(a) * 42, y + math.sin(a) * 42)], (190, 30, 30), 6); dell(cv, cam_, x + 60, y + 110, 12, 12, (90, 230, 120) if on[i] else (70, 40, 36))
    j = 2 * math.sin(t * 60); a = arr(compose('gens', cam, [P('g0', dx=j * on[0]), P('g1', dx=j * on[1]), fn(nd)] + ([P(who)] if who else []))); return np.clip(lightmul(a, [(960, 300, 760, .7)], cam, amb=.4), 0, 255)
def E08(t, u): return grade(gensv(t, M((960, 600, 1.0), (640, 640, 1.4), u), (t >= GEN, False)), t)            # there are generators
def E09(t, u): return grade(gensv(t, M((960, 560, 1.2), (960, 460, 1.6), u), (True, False), 'watch' if int(u / 1.2) % 2 == 0 else 'watch2'), t)     # somebody watches them, all the time
KT = ev('stamp', tw('Keter', 222.7))


def E10(t, u):
    cam = M((960, 560, 1.1), (960, 640, 1.3), u); cv = compose('file', cam, [P('page')] + ([P('on_keter')] if t >= KT else [])); stamp_on(cv, 'st_keter', t, KT, (960, 760), cam); return grade(arr(cv), t, shake=9 * pulse(t, KT, KT + .2))
def E11(t, u): return grade(cubev(t, M((960, 640, 1.0), (930, 700, 1.7), u)), t)                          # a small concrete cube
def E12(t, u): return grade(roomv(t, M((960, 520, 1.9), (960, 500, 2.4), u)), t, **WG)                   # the file never says that it tried to leave
PCT = ev('powercut', tw('cut', 241.9))
def E13(t, u): return grade(roomv(t, M((960, 540, 1.3), (960, 540, 1.0), u), dim=0 if t < PCT else .985, off=(3, 9) if flicker(t, 240.3, .7) < .5 else ()), t, vig=.5)      # so why are they this afraid of a power cut?


# ================================================================ 5 THE LONG SHADOW
def F01(t, u):                                                          # the file never says where they found it
    k = ramp(u, .4, 2.6); cam = M((960, 500, 1.15), (900, 420, 1.5), u); a = filev(cam, [P('nowhere')]); cv = img(a).convert('RGBA'); 
    if int(t * 2.4) % 2 == 0: text(cv, clamp(cam), 820, 340, '_', 44, (40, 36, 34), FCB, 'lm')
    return grade(lightmul(arr(cv), [(860, 380, 460, .8 * k)], cam, amb=1 - .8 * k), t)
OUR = ev('stamp', tw('our', 251.3))
def F02(t, u):
    cam = M((960, 560, 1.1), (960, 580, 1.2), u); cv = compose('file', cam, [P('nowhere')]); stamp_on(cv, 'st_ours', t, OUR, (960, 640), cam); return grade(arr(cv) * .8, t, shake=8 * pulse(t, OUR, OUR + .2))
def F03(t, u): return grade(capped(arcv(t, M((960, 540, 1.0), (900, 560, 1.18), u), ['mast', 'hut']), '78 DEGREES NORTH, AUGUST', t, 255.2, size=52), t)     # a weather station near the top of the world


def F04(t, u):                                                          # the sun never sets. it goes round the sky in a circle
    q = ramp(t, tw('goes', 262.1) - .6, 266.4); x = lerp(300, 1720, q); y = 500 - 40 * math.sin(q * 3.14); d = -1 if x > 960 else 1; ld = lambda x0: (x0 - x) / 700
    def path_(cv, cam): dash(cv, cam, (180, 500), (1760, 500), ramp(t, 260.6, 262), 3, (255, 236, 190), 40, 170)
    return grade(arcv(t, M((960, 540, 1.0), (960, 520, 1.08), u), [fn(path_), poly_fn([(980, 758), (1020, 758), (1000 + 900 * ld(1000), 800), (1000 + 900 * ld(1000), 792)], (70, 84, 134), 120, 2), poly_fn([(420, 762), (770, 762), (600 + 420 * ld(600) + 160, 850), (600 + 420 * ld(600) - 160, 850)], (70, 84, 134), 120, 3), 'mast', 'hut'], sun=(x, y)), t)
def winv(t, cam, a_, b_): return np.clip(lightmul(arr(compose('win', cam, [P(a_), P(b_)])), [(960, 400, 640, .55)], cam, amb=.62) * WARM, 0, 255)
def F05(t, u): return grade(winv(t, path(u, [(0, (960, 560, 1.0)), (1.6, (560, 520, 1.5)), (CUR_D, (1360, 520, 1.5))]), 'ing', 'tom'), t)          # two people: Ingrid, and Tomas
def F06(t, u): return grade(winv(t, M((1000, 540, 1.1), (1080, 480, 1.6), u), 'ing', 'tom_l'), t)             # Tomas looks out of the window


def F07(t, u):                                                          # through the window: a child, out there
    cam = M((960, 540, 1.0), (1240, 600, 1.7), u); a = arr(compose('arctic', cam, [P('sun', dx=-90)] + [sh_side(1400, 742, 260, 26)] + kid(t, 1400, 744, 84) + [P('frame', set_='win', depth=1.35)])); glow(a, 210, 520, 190, (255, 200, 110), .6, clamp(cam)); return grade(a, t)
RN = int
def F08(t, u):                                                          # he takes a blanket, and he runs
    f = int(step(t, 6) * 6) % 2; q = u / CUR_D; x = lerp(640, 1080, ease(q)); return grade(arcv(t, M((800, 640, 1.3), (1000, 660, 1.5), u), [sh_side(x, 858, 620, 40)] + ['hut'] + [P('tom' if f else 'tom2', dx=x - 960, dy=-8 * f)]), t)
[ev('step', 278.6 + i * .33) for i in range(24)]
def F09(t, u): f = int(step(t, 6) * 6) % 2; q = u / CUR_D; x = lerp(860, 1060, q); return grade(arcv(t, M((640, 620, 1.15), (760, 620, 1.05), u), [sh_side(x, 858, 660, 40)] + ['hut'] + kid(t, 1740, 800, 100) + [P('tom' if f else 'tom2', dx=x - 960, dy=-8 * f)]), t)       # the sun is low behind him
TIP = ev('touch', tw('first', 284.8) + .25); LP3 = ev('leap', TIP + .75)


def runv(t, cam, pcs): a = arr(compose('run', cam, pp(list(pcs)))); return np.clip(a * np.array([1.05, .97, .88], np.float32), 0, 255)
def F10(t, u):                                                          # his shadow gets there first
    f = int(step(t, 6) * 6) % 2; k = lerp(.62, 1.0, ease(ramp(t, 283.6, TIP))); cam = M((930, 620, 1.08), (960, 590, 1.25), u); q = t - LP3
    if q < 0: a = runv(t, cam, [runsh(k)] + kid(t, 1190, 476, 104, wisps=False) + [P('tom%d' % (0 if t > TIP else f), dx=-320, dy=-7 * f * (t < TIP))])
    elif q < .13: a = runv(t, cam, [runsh(1, 90), openc(t, 1010, 560, 170, 1.4, 1.0, -20), P('tom0', dx=-320)])
    elif q < .27: a = runv(t, cam, [P('tom0', dx=-320), openc(t, 640, 700, 420)])
    elif q < .4: a = runv(t, cam, [bundle(t, 640, 1090, 400, 640)])
    else: a = runv(t, cam, [P('prints', dx=-320)] + kid(t, 1190, 476, 104, wisps=False))
    return grade(a, t, shake=9 * pulse(t, LP3, LP3 + .3))


HW, STP = tw('halfway', 290), tw('stop', 292.1)
def F11(t, u): return grade(icev(t, M((560, 760, 1.6), (820, 660, 1.9), u), prints=True, hl=0), t, vig=.6)         # his footprints. they go halfway
def F12(t, u): return grade(icev(t, M((880, 640, 2.0), (985, 575, 3.2), u), prints=True, hl=0), t, vig=.7)           # then they stop
def porchv(t, cam, nm, k=1.0): return np.clip(lightmul(arr(compose('porch', cam, [P(nm)])), [(960, 480, 560, .75 * k), (350, 430, 260, .4)], cam, amb=.42), 0, 255)
def F13(t, u): return grade(porchv(t, M((960, 560, 1.0), (960, 440, 1.7), u), 'ing'), t)                     # she stays in the doorway
def F14(t, u):                                                          # the hut has a long shadow too. it stops a few steps short
    k = ease(ramp(t, 299.0, 301.6)); cam = path(u, [(0, (640, 740, 1.4)), (CUR_D * .55, (960, 600, 1.15)), (CUR_D, (1220, 470, 2.2))]); a = icev(t, cam, hl=lerp(110, 690, k), mast=False); 
    return grade(a, t, vig=.6)


# ================================================================ 6 THE CLOCK HAND
def G01(t, u): return grade(arcv(t, M((1150, 640, 1.5), (1180, 660, 1.9), u), [sh_side(1200, 846, 700, 60)] + ['hut'] + kid(t, 1200, 850, 200), sun=(330, 520)), t)     # it stands there, and it does not move
CLH = tw('clock', 321.2)


def G02(t, u):                                                          # the shadow of the radio mast goes round, like the hand of a clock
    q = ramp(t, 314.0, 322.6); an = lerp(A0, AM - .13, q); k = ramp(t, tw('hand', 320.5) - .4, CLH)
    def dial(cv, cam):
        if k: [dline(cv, cam, [ray(MASTP, a, 560), ray(MASTP, a, 610 if i % 3 else 640)], (60, 70, 110), 12 if i % 3 == 0 else 6, 200 * k) for i, a in enumerate(np.arange(0, 6.28, .5236))]
    return grade(icev(t, M((960, 540, 1.0), (900, 440, 1.18), u), an, prints=True, fx=[fn(dial)]), t, vig=.6)
[ev('tick', x) for x in np.arange(316.5, 325, 1.0)]
TCM = ev('touch', 325.7); LP4 = ev('leap', TCM + .45)
def G03(t, u): return grade(icev(t, M((1180, 420, 1.7), (1270, 425, 3.0), u), lerp(AM - .13, AM - .012, ease(ramp(t, 322.4, TCM))), prints=False), t, vig=.7)         # closer to the child


def G04(t, u):                                                          # twenty metres of steel, gone
    q = t - LP4; cam = (1040, 520, 1.12)
    if q < 0: p = ['mast', 'hut'] + kid(t, 1480, 800, 120)
    elif q < .14: p = ['mast', 'hut', openc(t, 1300, 640, 200, 1.6, .9, -30)]
    elif q < .3: p = ['mast', 'hut', openc(t, 1000, 400, 440, .8, 1.15)]
    elif q < .46: p = ['hut', bundle(t, 1000, 770, 330, 780)]
    else: p = ['hut'] + kid(t, 1480, 800, 120)
    return grade(arcv(t, cam, p), t, shake=11 * pulse(t, LP4, LP4 + .4))


def G05(t, u): return grade(icev(t, M((700, 300, 3.0), (760, 340, 2.2), u), AM, mast=False, holes=True), t, vig=.7)   # four clean holes
def G06(t, u): return grade(closev(t, M((960, 500, 1.15), (960, 460, 1.5), u), 'i_side' if t < 333.9 else 'i_fear', (1.0, .97, .95), True, .66), t)      # and now she understands it
def G07(t, u): return grade(arcv(t, M((700, 560, 1.4), (560, 560, 1.9), u), ['hut', P('ing', dx=60, dy=-90, s=.55, pivot=(960, 1010))], sun=(330, lerp(480, 560, ease(ramp(t, 336.2, 338.3))))), t)   # every night, the sun sinks a little lower


def G08(t, u):                                                          # every night, the shadows get a little longer
    k = held(t, [(0, 0), (tw('get', 340.3), 1), (tw('little', 340.8), 2), (tw('longer', 341), 3)], 12); return grade(icev(t, M((860, 620, 1.2), (960, 580, 1.35), u), A0, mast=False, holes=True, hl=[560, 610, 655, 700][int(k)]), t, vig=.6)
[ev('tick', tw(w, a)) for w, a in (('get', 340.3), ('little', 340.8), ('longer', 341))]
LNG = tw('long', 345.6)
def G09(t, u): return grade(icev(t, M((1000, 580, 1.3), (1200, 480, 2.0), u), A0, mast=False, holes=True, hl=lerp(700, 850, ease(ramp(t, 344.0, LNG + .5)))), t, vig=.65)      # tomorrow, it will be long enough
def G10(t, u): k = ramp(u, .3, 2.2); return grade(porchv(t, M((960, 520, 1.2), (960, 420, 1.9), u), 'ing2', 1 - .3 * k) * (1 - .25 * k), t)              # and she is inside it


def G11(t, u):                                                          # out on the ice, with a radio, her shadow pointing away
    return grade(arcv(t, M((900, 600, 1.15), (960, 560, 1.4), u), [sh_side(966, 1000, 1100, 70)] + kid(t, 420, 800, 110) + [P('ing_r', dy=3 * math.sin(t * 2))], sun=(200, 530)), t)
LP5 = ev('leap_big', 356.75)


def G12(t, u):                                                          # behind her, the cloth opens as wide as a house, and folds
    q = t - LP5; cam = M((760, 600, 1.2), (720, 600, 1.35), u)
    if q < 0: p = ['hut'] + kid(t, 1060, 800, 110)
    elif q < .16: p = ['hut', openc(t, 800, 680, 260, 1.2, .8, -10)]
    elif q < .36: p = ['hut', openc(t, 600, 600, 430, 1.1, .8)]
    elif q < 1.3: p = (['hut'] if q < .9 else []) + [wrap_fn(t, 600, 780, 470, 400, .35 + (q - .36) * .8)]
    elif q < 1.7: k = held(q, [(0, 0), (1.4, .4), (1.55, .75)], 24); p = [bundle(t, lerp(600, 800, k), lerp(784, 794, k), lerp(480, 120, k), lerp(400, 140, k))]
    else: p = kid(t, 1060, 800, 110)
    return grade(arcv(t, cam, p, glow_k=.2), t, shake=10 * pulse(t, LP5, LP5 + .5))
[ev('fold', LP5 + x) for x in (.5, .9, 1.4)]
ev('heli', 358.2)


def G13(t, u):                                                          # when the helicopters come, there is no station
    def rot_(x, y): return fn(lambda cv, cam: dline(cv, cam, [(x - 240 * math.cos(t * 40), y), (x + 240 * math.cos(t * 40), y)], (40, 44, 42), 7, 210))
    d1 = lerp(900, 60, ease(ramp(u, 0, 2.6))); d2 = d1 - 620; b = 9 * math.sin(t * 3); return grade(arcv(t, M((960, 520, 1.0), (960, 540, 1.1), u), [P('heli', dx=d1, dy=b), rot_(920 + d1, 168 + b), P('heli', dx=d2 * 1.0 - 60, dy=100 - b, s=.62, pivot=(920, 250))]), t)


def G14(t, u):                                                          # one woman on the ice, turning slowly with the sun
    an = A0 + .15 + u * .23; p = ray(KIDP, an, 330); return grade(icev(t, M((1280, 440, 1.5), (1300, 450, 1.75), u), an, hut=False, mast=False, holes=True, fx=[longsh(p, an, 420, 11, 13)], pcs=[P('ing', dx=p[0] - 960, dy=p[1] - 540, rot=math.degrees(an) + 90, s=1.25, pivot=(960, 540))]), t, vig=.6)


PO = [(500, 880, 1.15), (700, 760, .8), (960, 725, .7), (1220, 760, .8), (1420, 880, 1.15)]
SET_ = [ev('lampclick', tw('lamps', 366.5) + i * .55) for i in range(5)]


def ringv(t, cam, on, men=True, pcs=()):
    o = [i for i in range(5) if t >= on[i]]; a = arcv(t, cam, ['po%d' % i for i in (1, 2, 3) if i in o] + kid(t, 960, 860, 130) + ['po%d' % i for i in (0, 4) if i in o] + ([P('sil0', dx=-190), P('sil1', dx=190)] if men else []) + list(pcs), tn=(.94, .93, .97)); [glow(a, PO[i][0], PO[i][1] - 270 * PO[i][2], 80 * PO[i][2], (255, 252, 230), .85, clamp(cam)) for i in o]
    if len(o) == 5: glow(a, 960, 800, 260, (255, 252, 236), .1, clamp(cam))
    return np.clip(a, 0, 255)
def G15(t, u): return grade(ringv(t, M((960, 620, 1.05), (960, 680, 1.3), u), SET_), t)                  # they put lamps around it
def G16(t, u):                                                          # for the first time, everybody feels safe
    a = icev(t, M((1300, 420, 2.4), (1260, 470, 1.5), u), hut=False, mast=False, holes=True, pcs=['po%d' % i for i in range(12)]); [glow(a, KIDP[0] + math.cos(i * .5236) * 190, KIDP[1] + math.sin(i * .5236) * 190, 46, (255, 252, 230), .6, clamp(M((1300, 420, 2.4), (1260, 470, 1.5), u))) for i in range(12)]; return grade(fadeout(np.clip(a * .9, 0, 255), t, 'c6p6', .4), t, vig=.6)


# ================================================================ 7 THE BIGGEST SHADOW
def H01(t, u): return grade(tentv(t, M((960, 560, 1.0), (1040, 560, 1.15), u)), t)                       # a doctor writes down everything she saw
WL = [(tw('mast', 381.3), 'The mast.'), (tw('hut', 382.4), 'The hut.'), (tw('Tomas', 383.8), 'Tomas.')]; [ev('pen', x[0]) for x in WL]


def H02(t, u):                                                          # the mast. the hut. Tomas
    i = sum(t >= x[0] for x in WL) - 1; k = ramp(t, WL[max(0, i)][0], WL[max(0, i)][0] + .6); y = 362 + max(0, i) * 110
    L = [write_fn(610, 362 + j * 110, s, ramp(t, x, x + .6), 62) for j, (x, s) in enumerate(WL)]
    return grade(np.clip(lightmul(arr(compose('form', path(u, [(0, (850, 464, 1.6)), (1.05, (850, 466, 1.6)), (1.5, (850, 560, 1.6)), (2.4, (850, 570, 1.6)), (3.0, (850, 640, 1.6))]), [P('page')] + L + [P('pen', dx=lerp(-440, -190, k) + 5 * math.sin(t * 30) * (0 < k < 1), dy=y - 640)])), [(860, 480, 620, .7)], CAM0, amb=.45) * WARM, 0, 255), t)
def cl(t, u, nm, c0=(960, 500, 1.15), c1=(960, 480, 1.35), **k): return closev(t, M(c0, c1, u), nm, tuple(WARM), amb=.5, **k)
def H03(t, u): return grade(cl(t, u, 'i_calm'), t)                                                      # one question. how long until you take it away?
def H04(t, u): return grade(cl(t, u, 'd_tired'), t)                                                     # two weeks, maybe
def H05(t, u): return grade(tentv(t, M((960, 560, 1.4), (960, 520, 2.6), u), 'ing2', 'doc_l'), t)           # you have eleven days: the sun is touching the hills
def H06(t, u): return grade(cl(t, u, 'd_smile'), t)                                                     # until what?
def H07(t, u): return grade(cl(t, u, 'i_up', (960, 480, 1.4), (960, 460, 1.6)), t)                       # until the first night
HSH = ev('hand', tw('falls', 405.6))


def H08(t, u):                                                          # her hand, and its shadow on the paper
    k = ease(ramp(t, HSH - 1.6, HSH + .5)); a = arr(compose('form', M((960, 520, 1.05), (960, 560, 1.25), u), [P('page')] + [live_text(610, 362 + j * 110, s, 62, (40, 50, 90), FH, 'lm') for j, (x, s) in enumerate(WL)] + [P('hsh', dx=lerp(-820, 0, k), dy=lerp(420, 0, k), rot=lerp(-14, 0, k), pivot=(700, 850), alpha=.74, blur=7)])); return grade(np.clip(lightmul(a, [(500, 760, 760, .8 * flick(t, 5))], CAM0, amb=.42) * WARM, 0, 255), t)


NGT = tw('night', 408.8)
def H09(t, u):                                                          # what do you think night is? his smile goes
    nm = 'd_smile' if t < NGT + .3 else 'd_flat' if t < NGT + 1.2 else 'd_fear'; k = ramp(t, NGT, 411.6); return grade(cl(t, u, nm, (960, 500, 1.2), (960, 480, 1.75), lp=(960, 480, lerp(560, 330, k), .7)), t)


def H10(t, u): return grade(spacev(t, M((560, 540, 1.3), (700, 540, 1.0), u), cone=0, night=0, rot=t * 1.2), t)      # night is not the sky going dark. the sun is still shining
WAY = ev('boom', tw('way', 419.3))
def H11(t, u): k = ease(ramp(t, 417.6, WAY)); return grade(spacev(t, M((760, 540, 1.0), (1160, 540, 2.2), u), cone=0, night=k, rot=t * 1.2), t)      # there is just something in the way
CON = ev('boom', tw('shadow', 422.3))
def H12(t, u): k = ease(ramp(t, CON - .3, CON + 1.6)); return grade(spacev(t, path(u, [(0, (1160, 540, 2.2)), (CUR_D * .55, (1240, 540, 1.15)), (CUR_D, (960, 540, 1.0))]), cone=k, rot=t * 1.2), t)      # night is the shadow of the Earth


def H13(t, u):                                                          # the dark edge crosses the ice, toward the ring
    k = u / CUR_D; cam = M((1180, 470, 1.35), (1290, 430, 1.9), u); x = lerp(2100, 1360, ease(k)); a = icev(t, cam, hut=False, mast=False, holes=True, pcs=['po%d' % i for i in range(12)]); c = clamp(cam); sx, _ = to_screen(x, 0, c); m = 1 / (1 + np.exp(-(XX - sx + 40 * np.sin(YY * .006)) / 16)); a = a * (1 - m[..., None] * np.array([.93, .91, .82], np.float32)); [glow(a, KIDP[0] + math.cos(i * .5236) * 190, KIDP[1] + math.sin(i * .5236) * 190, 46, (255, 252, 230), .7, c) for i in range(12)]; return grade(np.clip(a, 0, 255), t, vig=.6)


FOL = ev('leap_big', tw('thing', 434.6))


def H14(t, u):                                                          # it jumps at the thing that made it
    k = ramp(t, FOL, FOL + 2.6) * .52; cam = M((1240, 540, 1.25), (1180, 540, 1.75), u); return grade(spacev(t, cam, cone=1, pcs=[wrap_fn(t, 1160, 712, 330, 340, k, (5, 5, 9))] if k > 0 else [], rot=t * 1.2), t, shake=3 * pulse(t, FOL, FOL + .4))
def H15(t, u): return grade(roomv(t, M((960, 520, 1.5), (960, 500, 2.5), u)), t, **WG)                    # it never found a limit. we only hope that there is one
RD2 = ev('alarm', 445.0)
def H16(t, u): return grade(controlv(t, M((960, 500, 1.0), (1040, 480, 1.3), u), (RL + 5,) if t >= RD2 else (), 'op' if t < RD2 + .7 else 'op_up'), t)       # one turns red. a hand is already on the phone
def H17(t, u): return grade(cubev(t, M((910, 720, 1.8), (960, 620, 1.05), u)), t)                          # they are not guarding the people in that building
def H18(t, u): return grade(fadeout(spacev(t, M((1160, 540, 2.4), (960, 540, 1.0), u), cone=1, rot=t * 1.2), t, 'c7p6', 2.3), t)     # they are guarding everything it stands on


# ================================================================ END
def I01(t, u): return grade(xfade(BLACK, topv(t, M((960, 540, 1.6), (960, 540, 1.0), u)), ramp(u, 0, .8)), t, vig=.55)     # the white room, from far above
def I02(t, u): return grade(topv(t, M((960, 540, 1.0), (960, 540, 1.7), u), bm=ease(ramp(t, tw('every', 469.5), 471.2))), t, vig=.5)          # in the light, from every angle, all the time
FL3 = ev('flicker', tw('if', 474.7))
def I03(t, u): return grade(bulbv(t, M((960, 540, 1.0), (960, 540, 1.4), u), flicker(t, FL3, 1.3) if t < E_('c8p2') + .55 else 0.0), t, vig=.6)       # one flickers, and holds
ev('powercut', E_('c8p2') + .55)
RULE_T = ev('stamp', E_('c8p2') + 1.9); R1, R2 = 'RULE 017', 'NEVER LET A SHADOW TOUCH IT.'


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k: text(cv, CAM0, 960, 480, R1, 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k); text(cv, CAM0, 960, 610, R2, 78, (236, 230, 216), FI, alpha=ramp(t, RULE_T + .7, RULE_T + 1.0))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


TAIL_T = S_('c9p1') - 0.6; ev('buzz_far', E_('c9p1') + 4.0); ev('click_far', E_('c9p1') + 8.0)


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, TAIL_T + 0.1, TAIL_T + 1.1))
    text(cv, CAM0, 960, lerp(480, 930, k), R1, lerp(120, 44, k), (220, 36, 36), FI); text(cv, CAM0, 960, lerp(610, 980, k), R2, lerp(78, 30, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
_t = lambda x: round(x, 2)
s_ = lambda n, d=0.1: _t(S_(n) - d)
w_ = lambda w, a, d=0.1: _t(tw(w, a) - d)
SHOTS = [(0.0, 'A01'), (w_('If', 3.4), 'A02'), (w_('there', 5.7), 'A03'), (s_('c0p2'), 'A04'), (s_('c0p3'), 'A05'), (w_('And', 17.7), 'A06'), (s_('c0p4'), 'A07'), (w_('By', 24.6), 'A08'), (w_('And', 28.6), 'A09'), (w_('This', 31.8, .3), 'A10'), (_t(T_CH1), 'CH1'),
         (s_('c1p1', 0), 'B01'), (w_('A', 41.8), 'B02'), (s_('c1p2'), 'B03'), (w_('Here', 47.2), 'B04'), (s_('c1p3'), 'B05'), (w_('First', 52.5), 'B06'), (s_('c1p4'), 'B07'), (w_('Do', 60.4), 'B08'), (s_('c1p5'), 'B09'), (w_('To', 69.5), 'B10'), (s_('c1p6'), 'B11'), (s_('c1p7'), 'B12'), (_t(T_CH2), 'CH2'),
         (s_('c2p1', 0), 'C01'), (s_('c2p2'), 'C02'), (s_('c2p3'), 'C03'), (s_('c2p4'), 'C04'), (w_('And', 106.4), 'C05'), (s_('c2p5'), 'C06'), (s_('c2p6'), 'C07'), (_t(T_CH3), 'CH3'),
         (s_('c3p1', 0), 'D01'), (s_('c3p2'), 'D02'), (s_('c3p3', 0), 'D03'), (w_('It', 137.4), 'D04'), (s_('c3p4'), 'D05'), (w_('For', 145.8), 'D06'), (s_('c3p5'), 'D07'), (s_('c3p6'), 'D08'), (s_('c3p7'), 'D09'), (w_('Remember', 168.5), 'D10'), (_t(T_CH4), 'CH4'),
         (s_('c4p1', 0), 'E01'), (w_('You', 177.2), 'E02'), (s_('c4p2'), 'E03'), (s_('c4p3'), 'E04'), (s_('c4p4'), 'E05'), (s_('c4p5'), 'E06'), (w_('Put', 209.3), 'E07'), (s_('c4p6'), 'E08'), (w_('And', 217.4), 'E09'), (s_('c4p7'), 'E10'), (s_('c4p8'), 'E11'), (w_('The', 235.8), 'E12'), (w_('So', 238.8), 'E13'), (_t(T_CH5 + .5), 'CH5'),
         (s_('c5p1', 0), 'F01'), (w_('So', 248.5), 'F02'), (s_('c5p2'), 'F03'), (w_('In', 258.5), 'F04'), (s_('c5p3'), 'F05'), (s_('c5p4'), 'F06'), (s_('c5t1', .15), 'F07'), (s_('c5p5'), 'F08'), (w_('The', 281), 'F09'), (w_('His', 283.5), 'F10'), (s_('c5p6'), 'F11'), (w_('Then', 291.4), 'F12'), (s_('c5p7'), 'F13'), (w_('The', 298.4), 'F14'), (_t(T_CH6), 'CH6'),
         (s_('c6p1', 0), 'G01'), (w_('But', 311.4), 'G02'), (s_('c6p2'), 'G03'), (_t(LP4 - .25), 'G04'), (w_('Gone', 329), 'G05'), (s_('c6p4'), 'G06'), (w_('Every', 335.1), 'G07'), (w_('Every', 338.7), 'G08'), (w_('Tomorrow', 342.8), 'G09'), (w_('And', 347.5), 'G10'), (s_('c6i1', .15), 'G11'), (_t(356.45), 'G12'), (_t(358.95), 'G13'), (w_('There', 361.6), 'G14'), (s_('c6p6'), 'G15'), (w_('For', 371.2), 'G16'), (_t(T_CH7 + .3), 'CH7'),
         (s_('c7p1', 0), 'H01'), (w_('The', 381.2), 'H02'), (w_('Then', 384.6), 'H03'), (s_('c7d1', .15), 'H04'), (s_('c7i2', .2), 'H05'), (s_('c7d2', .2), 'H06'), (s_('c7i3', .2), 'H07'), (s_('c7p2'), 'H08'), (s_('c7i4', .2), 'H09'), (s_('c7p3'), 'H10'), (w_('There', 417.5), 'H11'), (w_('Night', 420.9), 'H12'), (s_('c7p4'), 'H13'), (w_('It', 433.1), 'H14'), (s_('c7p5'), 'H15'), (s_('c7p6'), 'H16'), (w_('They', 449.1), 'H17'), (w_('They', 452.3), 'H18'),
         (_t(S_('c8p1') - .7), 'I01'), (w_('The', 465.7), 'I02'), (s_('c8p2'), 'I03'), (_t(E_('c8p2') + 1.1), 'BLK'), (_t(RULE_T - 0.1), 'RULE'), (_t(TAIL_T), 'TAIL')]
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
