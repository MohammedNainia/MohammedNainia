"""The paper animator for SCP-015 THE PIPE NIGHTMARE (long-form, 16:9, 1920x1080). Pieces from sets.py; jets, torch light, the
street map lines, the screen dots and the knock pattern are drawn live. Engine from episodes 2 to 14.
Shots follow ../shotlist.txt; times come from the narration (voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)
    py anim.py --events        ->  ../events.json: the times of every knock, burst, stamp and blackout, for the sound mix"""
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




# ================================================================ SCP-015: the views
S_ = lambda n: LAY[n]['start']; E_ = lambda n: LAY[n]['end']
CUR_D = 4.0
MAPB = load('file')[4]['mapb']; SCR = load('control')[4]['scr']; HOLE = load('cellar')[4]['hole']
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


def jet(x, y, t, t0, t1, col, ang=90, spread=26, speed=900, n=130, kind='drop', size=9, seed=1):
    """a burst: things thrown out of a pipe between t0 and t1 (they keep falling after it stops)"""
    def f(cv, cam):
        if t < t0: return
        g = np.random.default_rng(seed); c = clamp(cam); d = ImageDraw.Draw(cv); tt = step(t, 24)
        for i in range(n):
            life = g.uniform(0.5, 0.95); ph = g.uniform(0, life); a = math.radians(ang + g.normal(0, spread / 2.2)); v = speed * g.uniform(0.6, 1.15); r = size * g.uniform(0.5, 1.4); sp = g.uniform(-9, 9); shade = g.uniform(0.75, 1.2)
            k = math.floor((tt - t0 + ph) / life); q = (tt - t0 + ph) - k * life; born = tt - q
            if born < t0 or born > t1: continue
            px, py = x + math.cos(a) * v * q, y + math.sin(a) * v * q + 700 * q * q; sx, sy = to_screen(px, py, c); R_ = r * c[2]
            if not (-60 < sx < W + 60 and -60 < sy < H + 60): continue
            rgb = tuple(int(min(255, u * shade)) for u in col); vx, vy = math.cos(a) * v, math.sin(a) * v + 1400 * q; L = math.hypot(vx, vy) or 1; ux, uy = vx / L, vy / L
            if kind == 'drop': d.line([(sx - ux * R_ * 3.4, sy - uy * R_ * 3.4), (sx, sy)], fill=rgb + (235,), width=max(1, int(R_ * 1.3))); d.ellipse((sx - R_ * .7, sy - R_ * .7, sx + R_ * .7, sy + R_ * .7), fill=rgb + (255,))
            elif kind == 'ball': d.ellipse((sx - R_, sy - R_, sx + R_, sy + R_), fill=rgb + (255,), outline=(60, 62, 70, 255)); d.ellipse((sx - R_ * .5, sy - R_ * .6, sx, sy - R_ * .1), fill=(250, 250, 255, 255))
            elif kind == 'shard':
                b = sp * tt; d.polygon([(sx + math.cos(b) * R_ * 1.8, sy + math.sin(b) * R_ * 1.8), (sx + math.cos(b + 2.3) * R_, sy + math.sin(b + 2.3) * R_), (sx + math.cos(b + 4) * R_ * .9, sy + math.sin(b + 4) * R_ * .9)], fill=rgb + (235,), outline=(240, 250, 255, 255))
            elif kind == 'rat':
                d.line([(sx - ux * R_ * 5, sy - uy * R_ * 5 + R_), (sx - ux * R_ * 1.5, sy - uy * R_ * 1.5)], fill=(190, 140, 136, 255), width=max(1, int(R_ * .3))); d.ellipse((sx - R_ * 2, sy - R_ * 1.1, sx + R_ * 1.6, sy + R_ * 1.1), fill=rgb + (255,), outline=(24, 20, 20, 255))
                hx = sx + ux * R_ * 1.8; hy = sy + uy * R_ * 1.4; d.ellipse((hx - R_ * .9, hy - R_ * .75, hx + R_ * .9, hy + R_ * .75), fill=rgb + (255,), outline=(24, 20, 20, 255)); d.ellipse((hx - R_ * .8, hy - R_ * 1.3, hx, hy - R_ * .5), fill=(190, 140, 136, 255)); d.ellipse((hx, hy - R_ * .3, hx + R_ * .3, hy), fill=(220, 40, 30, 255))
            elif kind == 'bug':
                for s_ in (-1, 0, 1):
                    for m_ in (-1, 1): d.line([(sx + s_ * R_ * .7, sy), (sx + s_ * R_ * 1.3, sy + m_ * R_ * (1.5 + .3 * math.sin(tt * 40 + i)))], fill=(20, 16, 14, 255), width=max(1, int(R_ * .2)))
                d.ellipse((sx - R_ * 1.4, sy - R_ * .7, sx + R_ * 1.4, sy + R_ * .7), fill=rgb + (255,), outline=(16, 12, 12, 255))
            elif kind == 'coil':
                pts = [(sx + math.cos(sp + w_ * .5) * R_ * (1 + w_ * .25), sy + math.sin(sp + w_ * 1.1) * R_ * 1.3) for w_ in range(9)]; d.line(pts, fill=(70, 20, 24, 255), width=max(2, int(R_ * 1.1)), joint='curve'); d.line(pts, fill=rgb + (255,), width=max(1, int(R_ * .7)), joint='curve')
    return fn(f)


def beam(x0, y0, x1, y1, w=150, k=0.22):
    """a torch or headlamp beam: a soft wedge of light"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); a, b = to_screen(x0, y0, c), to_screen(x1, y1, c); L = math.dist(a, b) or 1; n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); W_h = w * c[2]
        lay = Image.new('RGBA', (W, H), (255, 244, 206, 0)); d = ImageDraw.Draw(lay)
        for i in range(4): q = W_h * (1 - i * 0.2); d.polygon([a, (b[0] + n[0] * q, b[1] + n[1] * q), (b[0] - n[0] * q, b[1] - n[1] * q)], fill=(255, 244, 206, int(255 * k * (i + 1) / 4)))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    return fn(f)


def drip(x, y, t, col=(120, 60, 34), per=1.3, fall=260):
    def f(cv, cam):
        q = (step(t, 24) % per) / per
        if q < 0.3: dell(cv, cam, x, y + 4, 5 + 6 * q, 5 + 16 * q, col)
        else: z = (q - 0.3) / 0.7; dell(cv, cam, x, y + fall * z * z, 7, 12, col, a=255 if z < 0.9 else 90)
    return fn(f)


def streetv(t, cam, pcs=(), torch=None, amb=0.42, k=1.0):
    a = arr(compose('street', cam, pp(list(pcs)))); L = [(1320, 560, 420, 0.35), (300, 520, 420, 0.3)]
    if torch: L.append((torch[0], torch[1], torch[2] if len(torch) > 2 else 190, 1.0 * k))
    return np.clip(tint(lightmul(a, L, cam, amb=amb), (0.92, 0.97, 1.08)), 0, 255)


def warev(t, cam, pcs=(), night=0.0, amb=0.8, fx=()):
    a = arr(compose('ware', cam, pp(list(pcs)) + list(fx)))
    if night: a = xfade(a, lightmul(a, [(960, 640, 340, 0.7)], cam, amb=0.24) * COOL, night)
    return np.clip(a * amb * 1.2, 0, 255)


def mazev(t, cam, pcs=(), lights=((960, 600, 620, 0.9),), amb=0.22, fx=(), front=True, tnt=(1.0, 0.98, 0.94)):
    a = arr(compose('maze', cam, pp(list(pcs)) + list(fx) + ([P('front', depth=1.5)] if front else [])))
    return np.clip(tint(lightmul(a, lights, cam, amb=amb), tnt), 0, 255)


def matv(t, cam, pcs, amb=0.5, fx=()):
    return np.clip(lightmul(arr(compose('mat', cam, pp(list(pcs)) + list(fx))), [(960, 520, 760, 0.75)], cam, amb=amb), 0, 255)


def fleshv(t, cam, pcs, amb=0.25, key=(900, 520, 560, 0.95), grey=0.0, breathe=0.0, fx=()):
    q = 1 + 0.018 * breathe * math.sin(t * 1.9); L = [P(n, sy=q, sx=1.0, pivot=(960, 560)) if n == 'pipe' else P(n, sx=q, sy=1.0, pivot=(1180, 560)) if n in ('up', 'up2') else n for n in pcs]
    a = lightmul(arr(compose('flesh', cam, pp(L) + list(fx))), [key], cam, amb=amb)
    if grey: lum = a @ np.array([0.3, 0.59, 0.11], np.float32); a = xfade(a, lum[..., None] * np.array([0.86, 0.88, 0.92], np.float32), grey)
    return np.clip(a, 0, 255)


def cellarv(t, cam, pcs=(), torch=None, amb=0.2, fx=(), night=0.0):
    L = [(torch[0], torch[1], torch[2] if len(torch) > 2 else 260, 1.05)] if torch else [(960, 460, 900, 0.6)]
    a = lightmul(arr(compose('cellar', cam, pp(list(pcs)) + list(fx))), L, cam, amb=amb)
    return np.clip(xfade(a, a * NIGHT, night), 0, 255)


def controlv(t, cam, pcs=(), fx=(), amb=0.5):
    a = arr(compose('control', cam, pp(list(fx) + list(pcs)))); return np.clip(tint(lightmul(a, [(980, 380, 560, 0.8), (1590, 640, 300, 0.4)], cam, amb=amb), (0.94, 1.02, 1.0)), 0, 255)


def dots_fn(t, x, n=3, dead=None, label='', wall=True, over=False):
    """the screen: the building's outline, the three GPS dots x metres in, the distance"""
    def f(cv, cam):
        x0, y0, x1, y1 = SCR; g = (70, 200, 120); m = lambda v: x0 + 90 + v * 5.6
        for q in range(x0 + 40, x1, 80): dline(cv, cam, [(q, y0 + 6), (q, y1 - 6)], (18, 54, 38), 1.5)
        for q in range(y0 + 40, y1, 80): dline(cv, cam, [(x0 + 6, q), (x1 - 6, q)], (18, 54, 38), 1.5)
        if wall: dline(cv, cam, [(m(0), 260), (m(60), 260), (m(60), 500), (m(0), 500), (m(0), 260)], (230, 190, 80) if over else g, 5); text(cv, clamp(cam), m(30), 535, 'WAREHOUSE  60 M', 26, (230, 190, 80) if over else g, FD)
        for i in range(n):
            xx, yy = m(x - i * 7), 380 + (i % 2) * 18 - 6
            if dead is not None and i == 1:
                if t > dead: k = max(0, 1 - (t - dead) * 2.5); dell(cv, cam, xx, yy, 16 + 60 * (1 - k), 16 + 60 * (1 - k), None, outline=(255, 70, 50, int(255 * k)), w=5); continue
            on = 0.75 + 0.25 * math.sin(t * 7 + i); dell(cv, cam, xx, yy, 12, 12, tuple(int(v * on) for v in (150, 255, 170))); dell(cv, cam, xx, yy, 22, 22, None, outline=(90, 220, 130, 150), w=2)
        if label: text(cv, clamp(cam), 980, 190, label, 64, (150, 255, 170), FD)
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


# ================================================================ COLD OPEN
FREEZE = ev('torch', 2.7)


def A01(t, u):                                                          # a pipe slides toward the storm drain; the light hits it; it stops dead
    i = min(9, int(step(t, 8) / FREEZE * 9)) if t < FREEZE else 9; x = lerp(1000, 640, i / 9)
    lit = ramp(t, FREEZE - 0.12, FREEZE + 0.04)
    a = streetv(t, hand_held(M((760, 860, 1.75), (690, 880, 2.05), u), t, 4), ['c%02d' % i], torch=(x, 890, 210), amb=0.34, k=lit)
    return grade(a, t, shake=3 * pulse(t, FREEZE, FREEZE + 0.15))


def A02(t, u):                                                          # the beam follows it back to the warehouse
    p = path(u, [(0, (680, 890, 2.0)), (CUR_D * 0.75, (1300, 560, 1.7)), (CUR_D, (1320, 520, 1.8))])
    return grade(streetv(t, p, ['c09'], torch=(p[0], p[1], 260), amb=0.36), t)


def A03(t, u):                                                          # more than a hundred and ninety kilometers of them
    a = mazev(t, M((960, 540, 1.0), (1040, 520, 1.35), u), ['sh_a'], fx=[drip(1520, 1000, t, (90, 60, 40), 1.1, 60)])
    return grade(capped(a, '190 KM OF PIPE', t, tw('hundred', S_('c0p2')), size=52), t)


GROW0 = ev('blackout', tw('nobody', S_('c0p2')) + 0.55)


def A04(t, u):                                                          # and when nobody is looking, they grow
    moved = t >= GROW0; a = mazev(t, M((1300, 520, 1.5), (1300, 540, 1.6), u), ['sh_b' if moved else 'sh_a'] + (['leak'] if moved else []))
    return grade(blackout(a, t, GROW0), t)


def A05(t, u): return grade(filev(M((960, 400, 1.2), (960, 700, 1.4), u), [P('wallm')]) * 0.85, t)          # eleven dead, twenty missing


BANG0 = [ev('bang_far', tw('something', S_('c0p3')) + 0.5 + i * 0.5) for i in range(3)]


def A06(t, u):                                                          # something is still banging on the pipes
    return grade(mazev(t, M((960, 560, 1.1), (950, 420, 1.8), u), ['over'], lights=((950, 420, 420, 0.75),), amb=0.12), t, shake=6 * hits(t, BANG0))


def A07(t, u):                                                          # by the end of this file, you will know who
    return grade(mazev(t, M((950, 380, 2.0), (950, 352, 5.0), u), ['over'], lights=((950, 380, 300, 0.7),), amb=0.08, front=False), t)


TT = ev('stamp', tw('SCP', S_('c0p3') + 6) - 0.05)


def A08(t, u):                                                          # this is SCP-015
    cv = img(mazev(t, (960, 540, 1.1), ['sh_a']) * 0.35).convert('RGBA'); stamp_on(cv, 'st_title', t, TT)
    return grade(xfade(arr(cv), BLACK, ramp(t, T_CH1 - 0.45, T_CH1)), t, vig=0.9, shake=7 * pulse(t, TT, TT + 0.3))


T_CH1, CH1 = chcard(1, 'THE CELLAR')


# ================================================================ CHAPTER 1
def kitv(t, cam, pcs, amb=0.95): return np.clip(arr(compose('kitchen', cam, pp(list(pcs)))) * amb, 0, 255)


BLK_T = ev('gush', tw('black', S_('c1p2')) - 0.15); DROP_T = ev('glass', tw('warm', S_('c1p2')) + 0.1)


def B01(t, u): return grade(kitv(t, M((1000, 520, 1.5), (1010, 560, 2.2), u), ['water', 'mum']), t)          # it starts with the water


def B02(t, u):                                                          # what comes out is black, and warm
    if t < BLK_T: p = ['water', 'mum']
    elif t < DROP_T: p = ['black', 'mum_black']
    else: p = ['black', 'spill', 'shards', 'mum_back']
    c = path(t, [(S_('c1p2'), (980, 540, 1.0)), (BLK_T - 0.3, (980, 540, 1.1)), (BLK_T + 0.5, (980, 560, 1.7)), (DROP_T, (980, 560, 1.75)), (DROP_T + 0.4, (900, 700, 1.25))])
    a = kitv(t, c, p); return grade(capped(a, '[REDACTED]. HOUSE 1 OF 11.', t, S_('c1p2') + 0.2, t1=BLK_T - 0.5), t, shake=4 * pulse(t, DROP_T, DROP_T + 0.2))


def B03(t, u):                                                          # the father goes down to the cellar
    s = 4 * math.sin(t * 5); return grade(cellarv(t, M((620, 520, 1.2), (760, 520, 1.3), u), [P('dad_stairs', dx=60 * u / CUR_D, dy=s)], torch=(620 + 500 * u / CUR_D, 460, 260), amb=0.34, fx=[beam(480 + 60 * u / CUR_D, 410, 760 + 460 * u / CUR_D, 460, 150, 0.12)]), t)


def B04(t, u):                                                          # and he finds one he has never seen before
    k = ease(ramp(t, S_('c1p4') + 0.2, tw('never', S_('c1p4')) + 0.3)); x = lerp(960, 1420, k); y = lerp(560, 450, k)
    return grade(cellarv(t, M((1000, 540, 1.0), (1120, 520, 1.2), u), ['crack1', 'p1', 'rubble', 'dad'], torch=(x, y, 230), amb=0.34, fx=[beam(850, 455, x, y, 130, 0.13)]), t)


def B05(t, u):                                                          # straight out of the wall, from the direction of the old warehouse
    return grade(cellarv(t, M((1440, 450, 2.0), (1430, 445, 2.8), u), ['crack1', 'p1'], torch=(1430, 445, 220), amb=0.14), t)


NEXT_T = ev('blackout', tw('next', S_('c1p5')) - 0.15); LONG_T = ev('scrape', tw('longer', S_('c1p5')) - 0.1)


def B06(t, u):                                                          # and the next morning, it is longer
    pc = ['crack1', 'p1'] if t < NEXT_T else ['crack2', 'p2'] if t < LONG_T else ['crack2', 'p3', 'rubble']
    return grade(blackout(cellarv(t, M((1330, 480, 1.4), (1300, 520, 1.5), u), pc, torch=(1330, 480, 340)), t, NEXT_T, 0.5), t, shake=5 * pulse(t, LONG_T, LONG_T + 0.3))


ELEV = tw('Eleven', S_('c1p6'))


def net_fn(t, t0, t1):
    """pipes under the street, from the warehouse to each of the eleven buildings"""
    def f(cv, cam):
        for i, (x, y) in enumerate(MAPB):
            a = t0 + (t1 - t0) * i / 11; k = ease(ramp(t, a, a + (t1 - t0) * 0.45))
            if k <= 0: continue
            x0 = min(max(x, 880), 1040); y0 = 470 if y < 470 else 650 if y > 650 else y
            if 470 <= y <= 650: P_ = [(850 if x < 960 else 1070, y), (x, y)]
            else: ym = (y0 + y) / 2; P_ = [(x0, y0), (x0, ym), (x, ym), (x, y)]
            L = [math.dist(p, q) for p, q in zip(P_, P_[1:])]; want = sum(L) * k; Q = [P_[0]]
            for (p, q), l in zip(zip(P_, P_[1:]), L):
                if want >= l: Q.append(q); want -= l
                else: z = want / max(l, 1e-6); Q.append((p[0] + (q[0] - p[0]) * z, p[1] + (q[1] - p[1]) * z)); break
            dline(cv, cam, Q, (60, 20, 18), 15); dline(cv, cam, Q, (196, 60, 46), 9)
            if k >= 1: c = clamp(cam); p0 = to_screen(x - 44, y - 34, c); p1 = to_screen(x + 44, y + 34, c); ImageDraw.Draw(cv).rectangle((p0[0], p0[1], p1[0], p1[1]), fill=(196, 40, 34, 255), outline=(70, 14, 12, 255), width=4)
    return fn(f)


def B07(t, u):                                                          # under the street, the pipes were reaching out: eleven buildings
    c0 = tw('Under', S_('c1p6')); a = filev(M((960, 560, 1.7), (960, 545, 1.15), min(u, CUR_D * 0.7) / 0.7), [P('map'), net_fn(t, c0, tw('houses', ELEV) + 0.6), P('mapware')])
    return grade(capped(a, '11 BUILDINGS', t, ELEV, size=56), t)


def B08(t, u):                                                          # that is when the Foundation came
    return grade(fadeout(streetv(t, M((960, 700, 1.05), (900, 720, 1.25), u), ['c11', 'cars', 'agents', 'tape'], torch=(1320, 560, 460), amb=0.55), t, 'c1p7'), t)


T_CH2, CH2 = chcard(2, "WHAT IT'S MADE OF")


# ================================================================ CHAPTER 2
OPEN_T = ev('door', tw('there', S_('c2p1')) - 0.1)


def C01(t, u): return grade(warev(t, M((960, 560, 1.15), (960, 640, 3.0), u), ['open'] if t >= OPEN_T else []), t)        # there are only pipes


def C02(t, u):                                                          # more than a hundred and ninety kilometers of pipe
    c0 = tw('More', S_('c2p2')); n = int(190 * ease(ramp(t, c0, c0 + 2.2)))
    a = mazev(t, M((500, 500, 1.6), (960, 540, 1.0), u), ['sh_a'], amb=0.35); return grade(label(a, f'{n} KM', t, c0, size=120), t)


WIDE_T = tw('wide', S_('c2p3'))


def C03(t, u):                                                          # as thin as a finger; wide enough to crawl through
    if t < WIDE_T - 0.45: return grade(matv(t, M((520, 560, 1.3), (520, 560, 1.45), u), ['thin', 'finger']), t)
    return grade(matv(t, M((1200, 560, 1.0), (1360, 540, 1.35), u), ['wide', 'crawl']), t)


RUST_T = tw('rusted', S_('c2p4'))


def C04(t, u):                                                          # brand new; rusted through, and leaking
    y = 340 if t < RUST_T - 0.5 else 740
    return grade(matv(t, M((900, y, 1.4), (980, y + 20, 1.55), u), ['newp', 'rusted'], fx=[drip(960, 846, t, (110, 56, 30), 0.9, 260)]), t)


C5 = [(S_('c2p5'), None)] + [(tw(w, tw('of', S_('c2p5'))) - 0.05, n) for w, n in (('Steel', 'steel'), ('Wood', 'wood'), ('Glass', 'glass'), ('Granite', 'granite'))]
for a_, n_ in C5[1:]: ev('tap', a_)


def matcard(t, items, u, col=(236, 230, 216)):
    t0, n = [x for x in items if t >= x[0] - 1e-6][-1]; nm = {'ash': 'PRESSED ASH', 'flesh': 'HUMAN FLESH'}.get(n, n.upper())
    return grade(label(matv(t, (900 + 40 * (t - t0), 480, 1.12 + 0.03 * (t - t0)), [n]), nm, t, t0, y=860, col=col), t, shake=3 * pulse(t, t0, t0 + 0.12))


def C05(t, u):                                                          # the Foundation tested what they are made of
    if t < C5[1][0]: return grade(mazev(t, M((820, 640, 1.3), (900, 600, 1.5), u), ['res'], amb=0.35), t)
    return matcard(t, C5[1:], u)


C6 = [(S_('c2p6') - 0.3, 'ash'), (ev('tap', tw('Bone', S_('c2p6')) - 0.05), 'bone')]
def C06(t, u): return matcard(t, C6, u)                                 # pressed ash; bone


FL_T = ev('flesh', S_('c2p7') - 0.05)


def C07(t, u):                                                          # human flesh: we see it first, then the word
    a = fleshv(t, M((760, 540, 1.1), (900, 540, 1.35), u), ['pipe', P('hand_lab', dy=60 * (1 - ease(u / 0.8)))], breathe=1.0, amb=0.35)
    return grade(label(a, 'HUMAN FLESH', t, FL_T, y=150, size=130, col=(230, 60, 50)), t, shake=3 * pulse(t, FL_T, FL_T + 0.2))


XS = [ev('strike', tw(w, tw('plumber', S_('c2p8'))) + 0.05) for w in ('lead', 'copper', 'plastic')]


def C08(t, u):                                                          # no lead, no copper, no plastic
    cv = matv(t, M((960, 540, 1.0), (960, 540, 1.12), u), ['normal'] + ['x%d' % i for i in range(3) if t >= XS[i]])
    a = img(cv).convert('RGBA')
    for i, (y, s) in enumerate(((270, 'LEAD'), (520, 'COPPER'), (770, 'PLASTIC'))): text(a, M((960, 540, 1.0), (960, 540, 1.12), u), 260, y, s, 54, (236, 230, 216), FI, alpha=ramp(t, S_('c2p8') + 1.5, S_('c2p8') + 2))
    return grade(arr(a), t, shake=4 * hits(t, XS))


def C09(t, u): return grade(mazev(t, M((960, 540, 1.6), (960, 540, 1.0), u), ['res'], amb=0.25), t)                 # whoever built this, it wasn't a plumber


GROW1 = ev('blackout', tw('only', S_('c2p9')) - 0.3)


def C10(t, u):                                                          # it only grows when no one is watching
    m = t >= GROW1; a = mazev(t, M((1260, 540, 1.3), (1260, 540, 1.45), u), ['sh_b', 'leak'] if m else ['sh_a'])
    return grade(fadeout(blackout(a, t, GROW1, 0.45), t, 'c2p9'), t)


T_CH3, CH3 = chcard(3, 'NO TOOLS')


# ================================================================ CHAPTER 3
LK = (1180, 772); WAT = (120, 74, 44)
def D01(t, u): return grade(mazev(t, M((1040, 620, 1.15), (1080, 600, 1.5), u), ['leak', 'worker'], amb=0.35, fx=[drip(LK[0], LK[1], t, WAT, 0.8, 200)]), t)     # he brought a wrench


ev('groan', S_('c3p2') - 0.7)


def D02(t, u):                                                          # SCP-015 does not like tools
    j = 5 * math.sin(t * 46) * ramp(t, S_('c3p2') - 0.6, S_('c3p2') + 0.4)
    return grade(mazev(t, M((1220, 640, 2.2), (1200, 680, 2.8), u), [P('leak', dx=j, dy=j * 0.4)], amb=0.35, front=False), t, shake=2)


B1 = ev('burst', tw('sets', S_('c3p3'))); B2 = ev('burst', tw('burst', S_('c3p3')) - 0.1); STOP2 = tw('stop', B2)
def warn(t, t0): return ramp(t, t0 - 0.6, t0) * 6 * math.sin(t * 50)


def flinch(t, t0): return 'worker_hit' if t < t0 + 0.4 else P('worker_hit2', dx=5 * math.sin(step(t, 12) * 31), dy=3 * math.sin(step(t, 12) * 23))
def runner(t): return 'worker_run' if int(t * 5.5) % 2 else 'worker_run2'


def D03(t, u):                                                          # anyone who carries a tool, breaks it, fixes it, sets it off
    p = 'worker' if t < B1 else flinch(t, B1)
    return grade(mazev(t, M((1040, 600, 1.3), (1020, 640, 1.5), u), [P('leak', dx=warn(t, B1) if t < B1 else 0), p], amb=0.35, fx=[jet(LK[0], LK[1], t, B1, B1 + 9, WAT, ang=170, spread=30, speed=950, size=11)]), t, shake=8 * pulse(t, B1, B1 + 0.5))


def D04(t, u):                                                          # the pipes near them burst, spray them, then stop
    js = [jet(LK[0], LK[1], t, B2, STOP2, WAT, 165, 30, 950, size=11, seed=3), jet(420, 420, t, B2 + 0.4, STOP2, (90, 110, 120), 20, 26, 900, size=9, seed=4), jet(1420, 260, t, B2 + 0.7, STOP2, WAT, 140, 26, 900, size=10, seed=5)]
    return grade(mazev(t, M((940, 560, 1.0), (920, 600, 1.15), u), ['leak', flinch(t, B1)], amb=0.35, fx=js), t, shake=7 * pulse(t, B2, B2 + 0.6) + 2 * (B2 < t < STOP2))


STUFF = [(tw('Oil', S_('c3p4')), 'OIL', (30, 22, 18), 'drop', 7, 420), (tw('Mercury', S_('c3p4')), 'MERCURY', (176, 182, 194), 'ball', 12, 110), (tw('Rats', S_('c3p4')), 'RATS', (104, 92, 86), 'rat', 17, 34),
         (S_('c3p5') - 0.1, 'AN UNKNOWN INSECT', (70, 60, 24), 'bug', 13, 70), (tw('Ground', S_('c3p5')), 'GROUND GLASS', (190, 220, 226), 'shard', 11, 150), (tw('Sea', S_('c3p5')), 'SEA WATER', (70, 130, 160), 'drop', 7, 420),
         (S_('c3p6') - 0.1, 'ENTRAILS', (150, 48, 50), 'coil', 17, 44), (tw('Molten', S_('c3p6')), 'MOLTEN IRON', (255, 140, 30), 'drop', 7, 420)]
for x_ in STUFF: ev('burst', x_[0])


def D05(t, u):                                                          # oil, mercury, rats ... molten iron
    c = (1180, 860, 1.9); cur = [i for i, x in enumerate(STUFF) if t >= x[0]]
    if not cur: return grade(mazev(t, c, ['leak'], amb=0.4, front=False, fx=[drip(LK[0], LK[1], t, WAT, 0.6, 200)]), t)
    i = cur[-1]; t0, nm, col, kd, sz, n = STUFF[i]; hot = nm == 'MOLTEN IRON'
    a = mazev(t, (c[0], c[1], c[2] + 0.05 * (t - t0)), ['leak'], amb=0.4, front=False, fx=[jet(LK[0], LK[1], t, t0, t0 + 9, col, 90, 44, 560, n=n, kind=kd, size=sz, seed=20 + i)])
    if hot: glow(a, LK[0], LK[1] + 90, 170, (255, 120, 20), 0.75, clamp(c))
    return grade(label(a, nm, t, t0, y=140, size=110, col=(255, 170, 60) if hot else (236, 230, 216)), t, shake=6 * pulse(t, t0, t0 + 0.2))


CHASE = [ev('burst', S_('c3p7') + 1.6 + i * 1.15) for i in range(4)]


def D06(t, u):                                                          # the pipes keep bursting around that person
    x = lerp(700, -160, ramp(t, S_('c3p7') + 0.8, E_('c3p7') + 0.3)); bob = 10 * abs(math.sin(t * 9))
    js = [jet(1500 - i * 270, 300 + (i % 2) * 160, t, b, b + 2.2, (WAT, (90, 110, 120), (30, 22, 18), (150, 60, 40))[i], 125, 26, 950, size=11, seed=30 + i) for i, b in enumerate(CHASE)]
    return grade(mazev(t, M((1040, 560, 1.15), (760, 580, 1.15), u), ['leak', P(runner(t), dx=x, dy=-bob)], amb=0.35, fx=js), t, shake=6 * hits(t, CHASE, 0.3))


def D07(t, u):                                                          # until they get out
    k = u / CUR_D; a = mazev(t, M((460, 640, 1.6), (380, 640, 2.0), u), ['exit', P(runner(t), dx=lerp(60, -330, k), dy=-8 * abs(math.sin(t * 9)), s=lerp(1, 0.86, k), pivot=(620, 980), alpha=1 - ramp(k, 0.75, 0.95))], lights=((280, 640, 520, 1.3),), front=False)
    glow(a, 275, 640, 260, (255, 246, 214), 0.5, clamp(M((460, 640, 1.6), (380, 640, 2.0), u))); return grade(a, t)


def D08(t, u):                                                          # or until they die
    return grade(fadeout(mazev(t, M((980, 900, 1.6), (1000, 960, 2.2), u), ['wrench'], lights=((980, 980, 330, 0.8),), amb=0.07, front=False), t, 'c3p9'), t)


T_CH4, CH4 = chcard(4, 'EUCLID')


# ================================================================ CHAPTER 4
EU_T = ev('stamp', tw('Euclid', S_('c4p1')) - 0.05)


def E01(t, u):                                                          # the Foundation calls it Euclid
    cv = img(filev(M((960, 500, 1.1), (960, 480, 1.5), u), [P('page'), P('on_euclid', alpha=ramp(t, EU_T, EU_T + 0.15)), P('ring', alpha=ramp(t, EU_T + 0.4, EU_T + 0.7))]))
    return grade(arr(cv), t, shake=4 * pulse(t, EU_T, EU_T + 0.2))


CUT_T = ev('saw', S_('c4p2') + 0.2)


def E02(t, u):                                                          # they cut it back from all eleven buildings
    k = ramp(t, tw('buildings', S_('c4p2')), E_('c4p2') - 0.3); js = 3 * math.sin(t * 60) * (k < 0.05)
    sp = [jet(x, y, t, CUT_T, tw('buildings', S_('c4p2')), (255, 200, 90), a, 50, 600, 60, size=4, seed=s) for x, y, a, s in ((210, 690, -140, 41), (1720, 640, -40, 42))]
    a = compose('ware', (960, 560, 1.04 + 0.05 * u / CUR_D), [P('arms', dx=0, alpha=1 - k)] + ([P('stubs')] if k > 0.5 else []) + [P('saws', dy=js)] + sp)
    return grade(arr(a) * 0.95, t)


def E03(t, u):                                                          # it cannot be moved; a gap of at least two meters all the way around
    t0 = tw('gap', S_('c4p3')); return grade(filev(M((960, 560, 1.4), (960, 545, 1.15), u), [P('plan'), P('gap', alpha=ramp(t, t0, t0 + 0.5))]), t)


def E04(t, u):                                                          # nothing is allowed to touch the building
    return grade(warev(t, M((700, 640, 1.25), (1060, 640, 1.25), u), ['stubs', 'sign', P('guard', dx=280 * u / CUR_D, dy=-5 * abs(math.sin(t * 4)))]), t)


CAP_T = ev('clamp', tw('capped', S_('c4p4')))


def E05(t, u):                                                          # when a new pipe pokes out, it is capped and sealed at once
    k = slam(t, CAP_T); up = 110 * (1 - ease(ramp(t, S_('c4p4') - 0.1, S_('c4p4') + 1.3)))
    return grade(warev(t, M((790, 880, 2.2), (800, 890, 2.6), u), [P('nose', dy=up), P('cap', dx=60 * (1 - k), alpha=k), 'guard']), t, shake=5 * pulse(t, CAP_T, CAP_T + 0.2))


def E06(t, u): return grade(filev(path(u, [(0, (960, 340, 1.7)), (CUR_D, (960, 860, 1.7))]), [P('log')]), t)           # the spot is written in a log; the log is long


def E07(t, u): return grade(warev(t, M((960, 660, 1.2), (900, 740, 1.6), u), ['open', 'team']), t)                # only in teams of three


SG = [ev('stamp', tw(w, S_('c4p7'))) for w in ('tools', 'violence', 'repairs')]


def E08(t, u): return grade(filev(M((960, 540, 1.0), (960, 560, 1.15), u), [P('sign')] + [P('s%d' % i, s=lerp(1.25, 1, slam(t, SG[i])), pivot=(960, 340 + i * 210), alpha=slam(t, SG[i])) for i in range(3)]), t, shake=5 * hits(t, SG))


def E09(t, u): return grade(mazev(t, M((1240, 640, 1.8), (1200, 700, 2.1), u), ['leak'], amb=0.3, front=False, fx=[drip(LK[0], LK[1], t, WAT, 0.7, 200)]), t)   # not one leak is ever fixed


def E10(t, u):                                                          # eleven dead; twenty still missing
    c = path(t, [(S_('c4p8') - 0.1, (960, 380, 1.5)), (tw('Twenty', S_('c4p8')) - 0.5, (960, 400, 1.55)), (tw('Twenty', S_('c4p8')) + 0.6, (960, 740, 1.5)), (E_('c4p8') + 1, (960, 740, 1.6))])
    return grade(filev(c, [P('wallm')]) * 0.9, t)


BANG4 = [ev('bang_far', tw('banging', S_('c4p9')) + i * 0.55) for i in range(3)]; ev('scream_far', tw('screaming', S_('c4p9')))


def E11(t, u): return grade(fadeout(warev(t, M((960, 600, 1.2), (960, 640, 2.2), u), ['sign'], night=1.0), t, 'c4p9'), t, shake=4 * hits(t, BANG4))


T_CH5, CH5 = chcard(5, 'THE TEAM OF THREE')


# ================================================================ CHAPTER 5
OUR_T = ev('stamp', tw('our', S_('c5p1')))


def F01(t, u):                                                          # from here on, this is our story
    cv = img(filev((960, 560, 1.0), [P('blank')]) * 0.8).convert('RGBA'); stamp_on(cv, 'st_notfile', t, OUR_T)
    return grade(arr(cv), t, shake=5 * pulse(t, OUR_T, OUR_T + 0.25))


HL = ((700, 520, 330, 0.8), (1000, 520, 330, 0.6), (1220, 540, 300, 0.5))
def F02(t, u): return grade(warev(t, M((960, 620, 1.1), (900, 720, 1.7), u), ['open', 'sign', P('team', s=lerp(1.0, 0.7, u / CUR_D), dy=-3 * abs(math.sin(t * 6)), pivot=(960, 760))], night=0.75), t)      # a team of three goes in


def F03(t, u):                                                          # "Line's tight. We're moving."
    return grade(mazev(t, hand_held(M((960, 580, 1.1), (900, 560, 1.35), u), t, 5), [P('team', dx=-60 * u / CUR_D, dy=-4 * abs(math.sin(t * 5)))], lights=HL, amb=0.16, fx=[beam(590, 390, 120, 470, 170, 0.12)]), t)


DM = [(S_('c5p3') - 0.1, 20), (tw('Thirty', S_('c5p3')), 30), (tw('Fifty', S_('c5p3')), 50), (tw('hundred', S_('c5p3')), 100)]
for a_, _ in DM[1:]: ev('beep', a_)
SIX_T = tw('warehouse', S_('c5p3'))


def F04(t, u):                                                          # thirty meters; fifty; a hundred; the warehouse is only sixty meters long
    x = DM[0][1]
    for (a, m0), (b, m1) in zip(DM, DM[1:]): x = lerp(m0, m1, ease(ramp(t, b - 0.35, b + 0.15))) if t > b - 0.35 else x
    return grade(controlv(t, M((960, 480, 1.05), (980, 390, 1.7), u), ['tech'] if u < CUR_D * 0.45 else [], fx=[dots_fn(t, x, label=f'{int(round(x))} M', over=t >= SIX_T)]), t, shake=3 * pulse(t, SIX_T, SIX_T + 0.2))


def F05(t, u):                                                          # "Some of these aren't metal anymore."
    if t < tw('Some', S_('c5l2')) - 0.3: return grade(mazev(t, hand_held(M((1100, 560, 1.5), (900, 540, 1.3), u), t, 6), ['team'], lights=HL, amb=0.12), t)
    def dk(cv, cam):                                                    # something dark goes by inside the glass
        x = 300 + 900 * ramp(t, tw('Some', S_('c5l2')), E_('c5l2') + 0.4)
        for q in range(7): dell(cv, cam, x - q * 46, 505 + 8 * math.sin(t * 7 + q), 40 - q * 4, 30 - q * 3, (24, 12, 16), a=225)
        dell(cv, cam, x + 18, 497, 6, 6, (230, 220, 190))
    return grade(matv(t, M((800, 480, 1.4), (1000, 480, 1.6), u), ['glass'], amb=0.18, fx=[fn(dk)]), t)


SLK = ev('slack', tw('slack', S_('c5p4')) - 0.1)


def F06(t, u):                                                          # then the line goes slack
    def rp(cv, cam):
        s = lerp(20, 260, ease(ramp(t, SLK - 0.1, SLK + 0.5))); P_ = [(lerp(880, 1960, q), lerp(770, 720, q) + 4 * s * q * (1 - q)) for q in np.linspace(0, 1, 30)]
        dline(cv, cam, P_, (24, 19, 20), 17); dline(cv, cam, P_, (232, 200, 70), 12)
    return grade(mazev(t, M((1000, 600, 1.2), (1060, 660, 1.35), u), ['third'], lights=((880, 520, 420, 0.9), (1400, 760, 420, 0.5)), amb=0.12, fx=[fn(rp)], front=False), t)


def F07(t, u):                                                          # the rope now ends in a wall of pipe, sealed
    return grade(mazev(t, M((1200, 640, 1.1), (1400, 690, 2.5), u), ['wall', 'third'], lights=((1300, 640, 480, 1.0),), amb=0.13, front=False), t)


def F08(t, u):                                                          # "Control, we've lost the line. Control?"
    fl = flick(t, 11); a = mazev(t, hand_held(M((950, 520, 1.3), (950, 480, 1.7), u), t, 8), ['team_af'], lights=tuple((x, y, r, k * fl) for x, y, r, k in ((700, 500, 280, 0.9), (950, 500, 280, 0.9), (1200, 500, 280, 0.9))), amb=0.05)
    return grade(fadeout(a, t, 'c5l3'), t)


T_CH6, CH6 = chcard(6, 'THE BANGING')


# ================================================================ CHAPTER 6
ev('static', S_('c6p1')); PAT6 = [ev('bang_radio', x) for x in pattern(E_('c6p1') - 0.55, 0.4, 0.6)]


def spk_fn(t, ts):
    def f(cv, cam):
        k = hits(t, ts, 0.12)
        if k < 0.05: return
        for q in range(3): dell(cv, cam, 1590, 680, 92 + 24 * q + 20 * k, 92 + 24 * q + 20 * k, None, outline=(236, 230, 216, int(150 * k)), w=4)
    return fn(f)


def G01(t, u):                                                          # the radio stops working; the banging starts
    return grade(controlv(t, M((1300, 560, 1.4), (1590, 670, 2.6), u), [], fx=[spk_fn(t, PAT6)]), t, shake=6 * hits(t, PAT6))


_b = [w for w in WORDS if w[0].lower().strip('.,') == 'bang' and S_('c6p2') < w[1] < E_('c6p2')]; BW = [w[1] for w in _b]
PAT7 = [ev('bang_radio', x) for x in pattern(E_('c6p2') - 2.0, 0.34, 0.5)]


def G02(t, u):                                                          # bang bang bang, pause, bang bang: written down
    a = controlv(t, M((1300, 560, 1.15), (1320, 600, 1.35), u), ['tech_l'], fx=[spk_fn(t, PAT7), dots_fn(t, 100, label='')]); cv = img(a).convert('RGBA'); n = sum(t >= b for b in BW)
    if n: d = ImageDraw.Draw(cv); d.rounded_rectangle((90, 760, 760, 1000), 16, fill=(236, 230, 214, 255), outline=(60, 50, 44, 255), width=5)
    for i in range(n): x = 180 + i * 80 + (90 if i >= 3 else 0); ImageDraw.Draw(cv).line([(x, 820), (x + 8, 940)], fill=(30, 34, 80, 255), width=16)
    return grade(arr(cv), t, shake=3 * hits(t, BW + PAT7))


def G03(t, u):                                                          # he puts his hand on a pipe: it is warm, and moving, like something breathing
    dy = 420 * (1 - ease(ramp(t, S_('c6p3') + 0.4, S_('c6p3') + 1.6)))
    return grade(fleshv(t, M((820, 600, 1.2), (780, 580, 1.6), u), ['pipe', P('hand', dy=dy)], grey=0.92, breathe=1.6, amb=0.12, key=(760, 540, 380, 0.75)), t)


def G04(t, u): return grade(fleshv(t, M((620, 520, 1.3), (600, 500, 1.45), u), ['up', P('ear', dx=150 * ease(u / 1.2))], grey=0.75, amb=0.14, key=(640, 480, 420, 0.95)), t)     # "There's something in this one."


KN = [ev('knock', tw('three', S_('c6p4')) + i * 0.36) for i in range(3)]; KB = [ev('knock_back', E_('c6p4') + 0.35 + i * 0.42) for i in range(3)]


def G05(t, u):                                                          # he knocks three times; and from inside the pipe, something knocks back
    k = hits(t, KN, 0.1); b = hits(t, KB, 0.12); away = 260 * ease(ramp(t, KN[-1] + 0.4, KN[-1] + 1.4))
    a = fleshv(t, M((900, 580, 1.15), (1000, 560, 1.5), u), ['pipe', P('press_s', alpha=0.55 * b), P('fist', dy=-46 * k + away, dx=-0.4 * away)], grey=0.75, breathe=0.5, amb=0.13, key=(900, 540, 420, 0.85))
    return grade(a, t, shake=4 * k + 11 * b)


REV = ev('flesh', S_('c6p5') - 0.05)


def G06(t, u):                                                          # it is one of the flesh pipes: the colour comes back
    return grade(fleshv(t, M((1000, 560, 1.5), (960, 560, 1.0), u), ['pipe'], grey=0.75 * (1 - ramp(t, REV + 0.3, REV + 1.2)), breathe=1.6, amb=0.2, key=(960, 540, 620, 1.0)), t)


FLOOD = ev('burst_big', E_('c6l2') + 0.15)


def G07(t, u):                                                          # "No! No tools!"
    return grade(mazev(t, hand_held(M((1020, 600, 1.2), (1060, 560, 1.4), u), t, 10), ['knife', 'stop'], lights=((760, 500, 330, 0.95), (1080, 500, 330, 0.95), (1400, 520, 260, 0.7)), amb=0.1), t, shake=3)


def G08(t, u):                                                          # too late: sea water floods the passage
    k = ramp(t, FLOOD + 0.6, FLOOD + 2.2); js = [jet(950, 360, t, FLOOD, FLOOD + 9, (90, 150, 176), 90, 60, 800, 480, size=8, seed=51), jet(700, 380, t, FLOOD + 0.3, FLOOD + 9, (70, 130, 160), 70, 50, 760, 300, size=7, seed=52)]
    def fl(cv, cam):
        y = lerp(1100, 560, ease(k)); P_ = [(x, y + 22 * math.sin(x * 0.012 + t * 6)) for x in range(-20, 1960, 40)]; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c = clamp(cam)
        ImageDraw.Draw(lay).polygon([to_screen(*p, c) for p in P_] + [(W, H), (0, H)], fill=(40, 84, 104, 215)); ImageDraw.Draw(lay).line([to_screen(*p, c) for p in P_], fill=(190, 220, 230, 230), width=9); cv.alpha_composite(lay)
    a = mazev(t, hand_held((950, 560, 1.15), t, 26), ['over', P('team_af', rot=-7 * k, dx=-60 * k, dy=70 * k)], lights=((950, 420, 520, 1.0 * flick(t, 13)),), amb=0.12, fx=js + [fn(fl)], tnt=(0.9, 0.98, 1.05))
    return grade(xfade(a, BLACK, ramp(t, S_('c6p6') - 0.45, S_('c6p6') - 0.15)), t, shake=12 * pulse(t, FLOOD, FLOOD + 0.5) + 4)


DEAD = ev('dot_out', tw('goes', S_('c6p6')) + 0.1)


def G09(t, u):                                                          # in the control room, one dot goes out
    return grade(fadeout(controlv(t, M((980, 420, 1.3), (1060, 390, 2.0), u), [], fx=[dots_fn(t, 104, dead=DEAD, label='104 M', over=True)], amb=0.35), t, 'c6p6'), t)


T_CH7, CH7 = chcard(7, 'WHO IS BANGING')


# ================================================================ CHAPTER 7
def H01(t, u): return grade(mazev(t, M((900, 560, 1.1), (900, 540, 1.4), u), ['pair'], lights=((760, 500, 300, 0.95), (1040, 500, 300, 0.95)), amb=0.06), t)        # in our story, this is the answer


K7 = [ev('knock_back', x) for x in pattern(tw('knocking', S_('c7p2')) - 0.2, 0.4, 0.55)]


def H02(t, u): return grade(fleshv(t, M((760, 540, 1.1), (820, 520, 1.6), u), ['up', P('ear', dx=lerp(60, 235, ease(u / 1.6)), rot=9 * ease(u / 1.6), pivot=(560, 1080))], breathe=1.2, amb=0.13, key=(820, 480, 480, 0.95)), t, shake=4 * hits(t, K7))   # he presses his ear to the pipe


def H03(t, u):                                                          # the voice: a face, only just there under the skin
    k = ease(ramp(t, S_('c7v1') - 0.6, E_('c7v1'))); return grade(fleshv(t, M((1180, 540, 1.6), (1180, 540, 2.3), u), ['up2', P('face', alpha=0.4 * k)], breathe=1.5, amb=0.12, key=(1180, 540, 300, 0.75)), t)


def H04(t, u):                                                          # he knows that voice: a man from the memorial wall
    tb = tw('belongs', S_('c7p3')) - 0.2
    if t < tb: return grade(fleshv(t, M((600, 520, 1.5), (580, 480, 1.9), u), ['up', P('ear_af', dx=40)], amb=0.14, key=(620, 480, 420, 1.0)), t)
    return grade(filev(path(t, [(tb, (960, 460, 1.2)), (E_('c7p3'), (700, 700, 2.2))]), [P('wallm')]) * 0.85, t)


def flockv(t, cam, faces=0.0, amb=0.28, key=(960, 560, 620, 0.85)): return np.clip(lightmul(arr(compose('flock', cam, [P('faces', alpha=faces)] if faces else [])), [key], cam, amb=amb), 0, 255)


def H05(t, u):                                                          # the missing were never lost: dozens of pale pipes
    return grade(flockv(t, path(u, [(0, (560, 716, 3.2)), (CUR_D, (960, 540, 1.0))]), key=(lerp(560, 960, u / CUR_D), lerp(716, 560, u / CUR_D), lerp(260, 640, u / CUR_D), 0.9), amb=0.16), t)


THAT = tw('That', S_('c7p5')); WHO = tw('That', THAT + 0.5)
PUSH = ev('stretch', S_('c7p5') + 0.6)


def H06(t, u):                                                          # it makes them part of itself: a hand pressed out from inside
    k = ease(ramp(t, PUSH, PUSH + 3.0)); return grade(fleshv(t, M((1100, 580, 1.2), (1160, 540, 1.7), u), ['pipe', P('press_s', alpha=k), P('press', alpha=0.9 * k, dy=20 * (1 - k))], breathe=1.4, amb=0.16, key=(1140, 540, 460, 0.95)), t)


def H07(t, u): return grade(flockv(t, M((900, 640, 1.25), (900, 640, 1.5), u), faces=ease(ramp(t, THAT, THAT + 1.6))), t)          # that is what the flesh pipes are


BW2 = [ev('knock_back', WHO + 0.9 + i * 0.45) for i in range(3)]


def H08(t, u): return grade(fleshv(t, M((1180, 540, 1.7), (1180, 540, 2.5), u), ['up2', P('face', alpha=0.95 * ease(ramp(u, 0, 0.9)))], breathe=1.5, amb=0.1, key=(1180, 520, 320, 0.95)), t, shake=6 * hits(t, BW2))   # that is who is banging


NOR = ev('stamp', tw('repairs', S_('c7p6')))
def H09(t, u):                                                          # and it explains the last rule: no repairs
    return grade(filev(M((960, 540, 1.0), (960, 740, 1.7), u), [P('sign'), P('s0', alpha=0.45), P('s1', alpha=0.45), P('s2', s=lerp(1.25, 1, slam(t, NOR)) if t >= NOR else 1.0, pivot=(960, 760), alpha=max(0.45, slam(t, NOR)))]), t, shake=5 * pulse(t, NOR, NOR + 0.2))


def H10(t, u):                                                          # every pipe in there was once someone who came in to fix something
    return grade(mazev(t, M((1000, 900, 2.2), (980, 620, 1.15), u), ['leak', 'wrench'], lights=((980, 820, 480, 0.85),), amb=0.14, front=False, fx=[drip(LK[0], LK[1], t, WAT, 0.9, 200)]), t)


OUT1 = ev('lamp_out', tw('never', S_('c7p8')) + 0.1); OUT2 = ev('lamp_out', tw('out', OUT1) + 0.35); INF = tw('In', S_('c7p8') + 1) - 0.1
TW2 = [ev('strike', E_('c7p8') - 0.75), ev('strike', E_('c7p8') - 0.3)]


def H11(t, u):                                                          # the two lights go out; the wall gets two more lines
    if t < INF:
        a = mazev(t, (900, 560, 1.0), ['pair'], lights=((760, 480, 130, 1.0 * (t < OUT1)), (1040, 480, 130, 1.0 * (t < OUT2))), amb=0.012); return grade(a, t)
    return grade(filev(M((960, 700, 1.25), (960, 830, 1.8), u), [P('wallm')] + [P('more%d' % i, alpha=slam(t, TW2[i])) for i in range(2)]) * 0.85, t, shake=3 * hits(t, TW2))


THREE = tw('Three', S_('c7p9')); K9 = [ev('knock_pipe', x) for x in [THREE + i * 0.3 for i in range(3)] + [tw('Then', THREE) + 0.1, tw('Then', THREE) + 0.4]]
K10 = [ev('knock_pipe', x) for x in pattern(E_('c7p9') + 0.7, 0.45, 0.8)]


def H12(t, u):                                                          # in a sealed cellar, a pipe is still knocking
    k = hits(t, K9 + K10, 0.12); a = cellarv(t, M((960, 520, 1.0), (1230, 450, 2.4), u), ['crack2', P('p2', dx=-5 * k), P('capped', dx=-5 * k), 'rubble'], torch=(1250, 450, 330), amb=0.13, night=0.6)
    return grade(xfade(a, BLACK, ramp(t, K10[-1] + 0.7, K10[-1] + 1.3)), t, shake=7 * k)


# ================================================================ END
def I01(t, u):                                                          # the file never says who is banging, and never says where the missing went
    return grade(xfade(BLACK, streetv(t, M((960, 560, 1.0), (1200, 520, 1.35), u), ['c11'], amb=0.5), ramp(u, 0, 0.9)), t)


GROW2 = ev('blackout', tw('nobody', S_('c8p1')))


def I02(t, u):                                                          # what it does say: they grow when nobody watches
    a = mazev(t, M((1260, 540, 1.2), (1260, 540, 1.4), u), ['sh_b', 'leak'] if t >= GROW2 else ['sh_a']); return grade(blackout(a, t, GROW2, 0.4), t)


def I03(t, u): return grade(fleshv(t, M((960, 560, 1.4), (960, 560, 1.0), u), ['pipe'], breathe=1.5, amb=0.25), t)       # some of them are made of human flesh


def I04(t, u):                                                          # twenty people went in, and never came out
    return grade(xfade(warev(t, M((960, 600, 1.3), (960, 660, 2.4), u), ['open', 'sign'], night=1.0), BLACK, ramp(t, E_('c8p2') + 0.3, E_('c8p2') + 1.2)), t)


RULE_T = ev('stamp', E_('c8p2') + 1.7); R1, R2 = 'RULE 015', "IF A PIPE KNOCKS, DON'T KNOCK BACK."


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k: text(cv, CAM0, 960, 480, R1, 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k); text(cv, CAM0, 960, 610, R2, 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 0.9, RULE_T + 1.2))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


TAIL_T = S_('c9p1') - 0.6; ev('knock_far', E_('c9p1') + 6.0)


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, TAIL_T + 0.1, TAIL_T + 1.1))
    text(cv, CAM0, 960, lerp(480, 930, k), R1, lerp(120, 44, k), (220, 36, 36), FI); text(cv, CAM0, 960, lerp(610, 980, k), R2, lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
_t = lambda x: round(x, 2)
s_ = lambda n, d=0.1: _t(S_(n) - d)
SHOTS = [(0.0, 'A01'), (s_('c0p2'), 'A02'), (_t(tw('More', S_('c0p2')) - 0.1), 'A03'), (_t(tw('nobody', S_('c0p2')) - 0.55), 'A04'), (s_('c0p3'), 'A05'), (_t(tw('And', S_('c0p3')) - 0.1), 'A06'), (_t(tw('By', S_('c0p3')) - 0.1), 'A07'), (_t(TT - 0.45), 'A08'), (_t(T_CH1), 'CH1'),
         (s_('c1p1', 0), 'B01'), (s_('c1p2'), 'B02'), (s_('c1p3'), 'B03'), (s_('c1p4'), 'B04'), (_t(tw('It', S_('c1p4')) - 0.1), 'B05'), (s_('c1p5'), 'B06'), (s_('c1p6'), 'B07'), (s_('c1p7', 0.3), 'B08'), (_t(T_CH2), 'CH2'),
         (s_('c2p1', 0), 'C01'), (s_('c2p2'), 'C02'), (s_('c2p3'), 'C03'), (s_('c2p4'), 'C04'), (s_('c2p5'), 'C05'), (s_('c2p6', 0.3), 'C06'), (s_('c2p7', 1.0), 'C07'), (s_('c2p8'), 'C08'), (_t(tw('Whoever', S_('c2p8')) - 0.1), 'C09'), (s_('c2p9', 0.5), 'C10'), (_t(T_CH3), 'CH3'),
         (s_('c3p1', 0), 'D01'), (s_('c3p2', 0.8), 'D02'), (s_('c3p3'), 'D03'), (_t(tw('The', B1) - 0.1), 'D04'), (s_('c3p4'), 'D05'), (s_('c3p7'), 'D06'), (s_('c3p8', 0.6), 'D07'), (s_('c3p9', 0.8), 'D08'), (_t(T_CH4), 'CH4'),
         (s_('c4p1', 0), 'E01'), (s_('c4p2'), 'E02'), (s_('c4p3'), 'E03'), (_t(tw('Nothing', S_('c4p3')) - 0.1), 'E04'), (s_('c4p4'), 'E05'), (_t(tw('spot', S_('c4p4')) - 0.2), 'E06'), (s_('c4p6'), 'E07'), (s_('c4p7'), 'E08'), (_t(tw('Not', SG[2]) - 0.1), 'E09'), (s_('c4p8'), 'E10'), (s_('c4p9', 0.6), 'E11'), (_t(T_CH5), 'CH5'),
         (s_('c5p1', 0), 'F01'), (s_('c5p2'), 'F02'), (s_('c5l1', 0.4), 'F03'), (s_('c5p3'), 'F04'), (s_('c5l2', 0.5), 'F05'), (s_('c5p4', 0.6), 'F06'), (s_('c5p5'), 'F07'), (s_('c5l3', 0.6), 'F08'), (_t(T_CH6), 'CH6'),
         (s_('c6p1', 0), 'G01'), (s_('c6p2', 0.6), 'G02'), (s_('c6p3'), 'G03'), (s_('c6l1', 0.5), 'G04'), (s_('c6p4', 0.5), 'G05'), (s_('c6p5', 0.15), 'G06'), (s_('c6l2', 0.6), 'G07'), (_t(FLOOD - 0.05), 'G08'), (s_('c6p6', 0.15), 'G09'), (_t(T_CH7), 'CH7'),
         (s_('c7p1', 0), 'H01'), (s_('c7p2', 0.5), 'H02'), (s_('c7v1', 1.0), 'H03'), (s_('c7p3', 0.8), 'H04'), (s_('c7p4', 0.6), 'H05'), (s_('c7p5'), 'H06'), (_t(THAT - 0.1), 'H07'), (_t(WHO - 0.1), 'H08'), (s_('c7p6', 0.5), 'H09'), (s_('c7p7', 0.4), 'H10'), (s_('c7p8', 0.6), 'H11'), (s_('c7p9', 0.7), 'H12'),
         (_t(S_('c8p1') - 0.5), 'I01'), (_t(tw('What', S_('c8p1')) - 0.1), 'I02'), (_t(tw('That', tw('watches', S_('c8p1'))) - 0.1), 'I03'), (s_('c8p2'), 'I04'), (_t(E_('c8p2') + 1.2), 'BLK'), (_t(RULE_T - 0.1), 'RULE'), (_t(TAIL_T), 'TAIL')]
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
