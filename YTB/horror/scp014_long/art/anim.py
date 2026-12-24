"""The paper animator for SCP-014 THE CONCRETE MAN (long-form, 16:9, 1920x1080). Pieces from sets.py; smoke, lamp light, the
recorder reels, the handwriting, the phone screen and the split frame are drawn live. Engine from episodes 2 to 13.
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




# ================================================================ SCP-014: the views
CELLM = load('cell')[4]; WARDM = load('ward')[4]; WINM = load('window')[4]; FACEM = load('face')[4]
CUR_D = 4.0
GRM = CELLM['gramo']; CAMDOT = CELLM['cam']; WINC = CELLM['win']; WARDW = WARDM['win']; WGR = WARDM['gramo']
S_ = lambda n: LAY[n]['start']; E_ = lambda n: LAY[n]['end']
TAKES = [n for n in LAY if n != 'END']
CHS = {}
for n in TAKES: CHS.setdefault(LAY[n]['chapter'], []).append(n)


def M(c0, c1, u): return lerp3(c0, c1, ease(u / max(CUR_D, 0.1)))
def pp(names): return [P(n) if isinstance(n, str) else n for n in names]
def tw(w, after): return W_(w, after)


def record_fn(x, y, t, rx=70, ry=12, k=1.0):
    """the record turning: a pale glint going round"""
    def f(cv, cam):
        if k <= 0: return
        a = t * 5.5
        dline(cv, cam, [(x, y), (x + math.cos(a) * rx * 0.9, y + math.sin(a) * ry * 0.9)], (150, 146, 140), 3)
    return fn(f)


def rain_fn(t, k=1.0, seed=3, n=260):
    def f(cv, cam):
        if k <= 0: return
        g = np.random.default_rng(seed); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        xs = g.uniform(0, W, n); ys = g.uniform(0, H, n); sp = g.uniform(900, 1400, n)
        for x, y, v in zip(xs, ys, sp):
            yy = (y + t * v) % (H + 80) - 40; xx = (x + t * v * 0.18) % W
            d.line([(xx, yy), (xx + 6, yy + 34)], fill=(190, 200, 220, int(90 * k)), width=2)
        cv.alpha_composite(lay)
    return fn(f)


def camdot_fn(t, k=1.0):
    def f(cv, cam):
        if k > 0 and (t * 1.2) % 1.0 < 0.55: dell(cv, cam, CAMDOT[0] - 70, CAMDOT[1] - 12, 7, 7, (240, 40, 30), a=int(255 * k))
    return fn(f)


def jet_fn(t, t0, k=1.0):
    """a jet trail crossing the sky: something from a year he must never hear about"""
    def f(cv, cam):
        u = ramp(t, t0, t0 + 6.0)
        if u <= 0: return
        x1 = lerp(1500, 520, u); y1 = 230 + (1500 - x1) * 0.08
        dline(cv, cam, [(1500, 230), (x1, y1)], (250, 250, 252), 8, a=int(200 * k)); dell(cv, cam, x1, y1, 6, 4, (230, 232, 236), a=int(255 * k))
    return fn(f)


def cellv(t, cam, pcs=('rob',), amb=0.55, lamp=0.0, fx=(), dot=True, gram=False):
    extra = [record_fn(GRM[0], GRM[1], t)] if gram else []
    a = arr(compose('cell', cam, pp(list(pcs)) + extra + list(fx) + ([camdot_fn(t)] if dot else [])))
    L = [((WINC[0] + WINC[2]) / 2, (WINC[1] + WINC[3]) / 2, 900, 0.8)]
    if lamp: L.append((CELLM['chair'][0] + 120, 300, 520, 1.2 * lamp))
    return np.clip(lightmul(a, L, cam, amb=amb) * np.array([0.97, 1.0, 1.04], np.float32), 0, 255)


def facev(t, cam, pcs=('f',), amb=0.42, key=1.0, cold=0.0):
    a = arr(compose('face', cam, pp(list(pcs))))
    a = lightmul(a, [(760, 300, 700, 0.85 * key), (960, 700, 700, 0.25)], cam, amb=amb) * np.array([1.02, 1.0, 0.97], np.float32)
    if cold: lum = a @ np.array([0.3, 0.59, 0.11], np.float32); a = xfade(a, lum[..., None] * np.array([0.92, 0.96, 1.04], np.float32), cold)
    return np.clip(a, 0, 255)


def handsv(t, cam, pcs=('hand',), amb=0.3):
    a = arr(compose('hands', cam, pp(list(pcs)))); return np.clip(lightmul(a, [(900, 500, 700, 0.85)], cam, amb=amb), 0, 255)


def asylv(t, cam, pcs=(), rain=1.0, day=False, amb=0.5):
    a = arr(compose('asylum', cam, pp(list(pcs)) + [rain_fn(t, rain)]))
    if day: return np.clip(a * np.array([1.35, 1.3, 1.2], np.float32), 0, 255)
    return np.clip(lightmul(a, [(960, 500, 900, 0.7)], cam, amb=amb) * np.array([0.82, 0.88, 1.05], np.float32), 0, 255)


def wardv(t, cam, pcs=(), amb=0.45, morning=0.0, night=0.0, fx=(), gram=False):
    extra = [record_fn(WGR[0], WGR[1], t, 52, 9)] if gram else []
    a = arr(compose('ward', cam, pp(list(pcs)) + extra + list(fx)))
    wx, wy = (WARDW[0] + WARDW[2]) / 2, (WARDW[1] + WARDW[3]) / 2
    a = lightmul(a, [(wx, wy + 200, 900, 0.7 + 0.6 * morning), (700, 400, 900, 0.4)], cam, amb=amb)
    if morning: a = a * np.array([1.06, 1.02, 0.92], np.float32)
    if night: a = xfade(a, a * NIGHT, night)
    return np.clip(a, 0, 255)


def windowv(t, cam, tree='summer', refl=0.0, fx=()):
    pcs = ([tree] if tree else []) + list(fx) + ([P('refl', alpha=refl)] if refl else []) + ['frame']
    return arr(compose('window', cam, pp(pcs)))


def capped(a, s, t, t0, x=120, y=120, size=44, t1=None):
    cv = img(a).convert('RGBA'); k = ramp(t, t0, t0 + 0.6) * (1 - (ramp(t, t1, t1 + 0.5) if t1 else 0))
    text(cv, CAM0, x, y, s, size, (236, 230, 216), FCB, anchor='lm', alpha=k); return arr(cv)


def talk(t, a, b, fps=7):
    """mouth flaps while he speaks (held steps)"""
    return a if int(round(step(t, fps) * fps)) % 2 == 0 else b


def chcard(n, title):
    t0 = E_(CHS[n - 1][-1]) + (0.15 if n == 1 else 0.0); t1 = S_(CHS[n][0]) + (0.1 if n == 1 else 0.0)
    return t0, (lambda t, u: card(t, n, title, t0, t1))


# ================================================================ COLD OPEN
def A01(t, u):                                                          # believe something hard enough: grey creeping over his fingers
    g1 = ramp(t, 0.6, 2.6); g2 = ramp(t, 2.8, 4.8)
    return grade(handsv(t, M((1000, 600, 1.5), (900, 560, 1.9), u), ['hand', P('g1', alpha=g1), P('g2', alpha=g2)]), t)


def A02(t, u):                                                          # he believed he was turning into concrete. He was right.
    rt = tw('right', 8); pc = 'f_down' if t < rt - 0.6 else 'f'
    return grade(facev(t, M((960, 520, 1.3), (960, 470, 1.6), u), [pc, P('cr1', alpha=ramp(t, rt, rt + 0.3))]), t, shake=4 * pulse(t, rt, rt + 0.2))


def A03(t, u):                                                          # he cannot move, eat, die
    return grade(cellv(t, M((900, 560, 1.0), (880, 450, 1.5), u), ['gramo', 'rob_g1'], amb=0.5), t)


def A04(t, u):                                                          # the Foundation keeps him calm with music
    return grade(cellv(t, M((GRM[0] + 40, GRM[1] - 150, 1.8), (GRM[0], GRM[1] - 140, 2.1), u), ['gramo', 'rob'], gram=True), t)


def A05(t, u):                                                          # one rule nobody explains: no music after 1937
    t0 = tw('1937', 18)
    return grade(filev(M((960, 600, 1.05), (960, 700, 1.3), u), [P('proc'), P('underline', alpha=ramp(t, t0, t0 + 0.4))]), t)


def A06(t, u):                                                          # by the end of this file, you will know why
    return grade(facev(t, M((960, 470, 1.5), (960, 440, 2.3), u), ['f'], key=0.9), t)


def A07(t, u):                                                          # this is SCP-014. The Concrete Man.
    t0 = tw('SCP', 24) - 0.05
    bg = facev(t, (960, 470, 1.4), ['f_shut', P('grey_f', alpha=0.7)]) * 0.3; cv = img(bg).convert('RGBA'); stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, T_CH1 - 0.45, T_CH1)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


T_CH1, CH1 = chcard(1, 'THE ASYLUM')


# ================================================================ CHAPTER 1
def B01(t, u):                                                          # 1915: two orderlies carry a young man up the steps
    a = asylv(t, M((960, 560, 1.0), (960, 720, 1.9), u), ['lit', 'drag'], rain=1.0)
    return grade(capped(a, 'NORWICH ASYLUM, CONNECTICUT, 1915', t, S_('c1p1') + 0.3, y=1000, size=44, t1=S_('c1p1') + 5), t)


def B02(t, u):                                                          # "I'm turning to stone! It's in my hands!"
    pc = talk(t, 'f_wide_talk', 'f_wide')
    return grade(facev(t, hand_held(M((960, 470, 1.5), (960, 480, 1.7), u), t, 8), [pc]), t, shake=3 * pulse(t, S_('c1r1'), S_('c1r1') + 0.2))


def B03(t, u):                                                          # the doctor wrote two words: delusional insanity
    t0 = tw('Delusional', 50); k = ramp(t, t0, t0 + 1.6)
    return grade(filev(M((960, 560, 1.1), (960, 640, 1.3), u), [P('ledger'), write_fn(820, 682, 'Delusional insanity', k, 42, (40, 40, 60))]), t)


def B04(t, u):                                                          # cursed to live forever; turning into concrete: dust on his fingertips
    return grade(wardv(t, M((900, 600, 1.4), (900, 500, 2.4), u), ['rob_bed'], amb=0.35, night=0.5), t)


def B05(t, u):                                                          # nobody believed him
    return grade(wardv(t, M((900, 760, 1.25), (900, 740, 1.4), u), ['beds', 'sleepers'], amb=0.3, night=0.8), t)


def B06(t, u):                                                          # every morning he was sitting a little more still
    a = wardv(t, M((1180, 560, 1.6), (1180, 520, 2.0), u), ['rob_chair'], morning=1.0, amb=0.5)
    return grade(xfade(a, BLACK, ramp(t, E_('c1p5') - 0.2, E_('c1p5') + 0.3)), t)


T_CH2, CH2 = chcard(2, "THE PATIENT WHO DIDN'T AGE")


# ================================================================ CHAPTER 2
def C01(t, u):                                                          # the years went by; nurses older; doctors retired
    c0 = S_('c2p1'); cal = held(t, [(c0, 'cal16'), (c0 + 1.1, 'cal19'), (c0 + 2.2, 'cal24'), (c0 + 3.3, 'cal31')], fps=4)
    nurse = 'nurse_y' if t < tw('nurses', c0) + 0.4 else 'nurse_o'
    return grade(wardv(t, M((900, 560, 1.0), (980, 540, 1.1), u), [cal, 'rob_chair', nurse], amb=0.5), t)


def C02(t, u): return grade(facev(t, M((960, 470, 1.6), (960, 470, 1.75), u), ['f']), t)                # Robert did not


def C03(t, u):                                                          # he stopped eating, stopped drinking: the tray, untouched
    gone = t >= tw('drinking', 80)
    return grade(wardv(t, M((1000, 640, 1.5), (1040, 620, 1.7), u), ['rob_chair', 'table', 'food'] + ([] if gone else ['nurse_y']), amb=0.5), t)


def C04(t, u):                                                          # first his legs went still; then his arms
    return grade(handsv(t, M((900, 600, 1.2), (980, 600, 1.4), u), ['hand', P('g1', alpha=ramp(t, tw('arms', 84), tw('arms', 84) + 1.0))]), t)


def C05(t, u):                                                          # only his eyes, and his voice
    c0 = S_('c2p4'); pc = held(t, [(c0, 'f'), (c0 + 1.2, 'f_win'), (c0 + 2.2, 'f'), (tw('voice', c0), 'f_half')], fps=4)
    return grade(facev(t, M((960, 460, 2.0), (960, 450, 2.3), u), [pc]), t)


def C06(t, u):                                                          # 1937: the asylum closed its doors
    tc = tw('closed', S_('c2p5')); pcs = (['closed'] if t >= tc else []) + [P('leave', dx=-300 * ramp(t, tc, E_('c2p5')))]
    return grade(asylv(t, M((800, 640, 1.2), (900, 700, 1.3), u), pcs, rain=0.0, day=True), t, shake=3 * pulse(t, tc, tc + 0.2))


def C07(t, u):                                                          # decades later, a rumour
    return grade(filev(M((960, 400, 1.3), (960, 560, 1.15), u), [P('news')]), t)


def C08(t, u):                                                          # they went to look; the year is still blacked out; they took him
    tb = tw('blacked', S_('c2p7')); a = asylv(t, M((700, 700, 1.3), (520, 760, 1.6), u), ['broken', 'car'], rain=0.0, day=True)
    cv = img(a).convert('RGBA'); stamp_on(cv, 'st_redacted', t, tb)
    return grade(xfade(arr(cv), BLACK, ramp(t, E_('c2p7') - 0.2, E_('c2p7') + 0.3)), t, shake=5 * pulse(t, tb, tb + 0.25))


T_CH3, CH3 = chcard(3, 'CONCRETE')


# ================================================================ CHAPTER 3
def D01(t, u): return grade(cellv(t, M((900, 560, 1.0), (900, 520, 1.2), u), ['lamp', 'rob_us', 'docs'], lamp=1.0, amb=0.4), t)    # nothing that should be alive


def D02(t, u):                                                          # he does not eat, drink, sweat; no energy at all
    c0 = S_('c3p2'); xs = [(tw('eat', c0), 0), (tw('drink', c0), 1), (tw('sweat', c0), 2), (tw('energy', c0), 3)]
    items = [P('clip')] + [write_fn(900, 340 + i * 90, 'NONE', ramp(t, t0, t0 + 0.4), 50, (190, 30, 30), FCB) for t0, i in xs]
    return grade(filev(M((960, 540, 1.15), (960, 600, 1.3), u), items), t)


def D03(t, u):                                                          # he does not even breathe: the mirror under his nose stays clear
    return grade(cellv(t, M((960, 400, 2.6), (940, 390, 3.0), u), ['lamp', 'rob_us', 'doc_mirror'], lamp=1.0, amb=0.4), t)


def D04(t, u):                                                          # decades in one position; his body is perfect, like a statue
    c0 = S_('c3p4'); a = cellv(t, M((900, 560, 1.4), (880, 520, 2.2), u), ['lamp', 'rob_us'] + (['doc_sleeve'] if t < tw('perfect', c0) else []), lamp=1.0, amb=0.4)
    return grade(a, t)


def D05(t, u):                                                          # he looks thirty; the same face he had in 1915
    a = facev(t, M((960, 470, 1.4), (960, 470, 1.6), u), ['f']); t0 = tw('1915', S_('c3p5'))
    return grade(capped(a, 'COMMITTED 1915.  STILL 30.', t, t0, y=1000, size=48), t)


def D06(t, u):                                                          # inside that still body, he is awake
    c0 = S_('c3p6'); tr = tw('remembers', c0)
    pc = held(t, [(c0, 'f'), (tw('thinks', c0), 'f_win'), (tw('listens', c0), 'f'), (tr, 'f_down'), (tw('awake', tr), 'f')], fps=4)
    a = facev(t, M((960, 460, 1.6), (960, 452, 3.0), u), [pc])
    return grade(xfade(a, BLACK, ramp(t, E_('c3p6') - 0.2, E_('c3p6') + 0.3)), t)


T_CH4, CH4 = chcard(4, 'SAFE')


# ================================================================ CHAPTER 4
def E01(t, u):                                                          # the Foundation calls him Safe
    t0 = tw('Safe', S_('c4p1'))
    return grade(filev(M((960, 470, 1.25), (840, 470, 1.5), u), [P('page'), P('photo'), P('on_safe', alpha=ramp(t, t0, t0 + 0.2)), P('ring', alpha=ramp(t, t0 + 0.3, t0 + 0.6))]), t)


def E02(t, u): return grade(cellv(t, M((1100, 500, 1.0), (1150, 440, 1.25), u), ['gramo', 'cal', 'rob']), t)       # a chair with arms, facing a window


def E03(t, u): return grade(cellv(t, M((CAMDOT[0] - 40, CAMDOT[1] + 40, 3.0), (CAMDOT[0] - 60, CAMDOT[1] + 30, 3.4), u), ['rob']), t)   # a camera on him at all times


def E04(t, u): return grade(cellv(t, M((GRM[0], GRM[1] - 150, 1.7), (GRM[0] + 60, GRM[1] - 140, 2.0), u), ['gramo', 'rob'], gram=True), t)   # and music


def E05(t, u):                                                          # but never anything written after 1937
    t0 = tw('1937', S_('c4p5')); return grade(filev(M((960, 760, 1.6), (960, 790, 1.8), u), [P('proc'), P('underline', alpha=ramp(t, t0, t0 + 0.4))]), t)


def E06(t, u): return grade(cellv(t, M((1100, 560, 1.1), (1080, 520, 1.3), u), ['gramo', 'rob_us', 'res'], gram=True), t)       # he talks like anyone else


def E07(t, u): return grade(facev(t, M((960, 470, 1.5), (960, 460, 1.65), u), [talk(t, 'f_talk', 'f_half')], key=1.1), t)       # "a good one; they played it on Sundays"


def E08(t, u): return grade(cellv(t, M((680, 400, 1.6), (820, 420, 1.6), u), ['cal', 'rob_us']), t)                           # for him it is still before the gates closed


def E09(t, u):                                                          # one doctor wrote: a sane, well-adjusted man who cannot move
    a = filev(M((960, 520, 1.15), (960, 600, 1.3), u), [P('note')])
    return grade(xfade(a, BLACK, ramp(t, E_('c4p8') - 0.2, E_('c4p8') + 0.3)), t)


T_CH5, CH5 = chcard(5, "WHAT THE FILE DOESN'T SAY")


# ================================================================ CHAPTER 5
def F01(t, u):                                                          # from here on, this is our story
    t0 = tw('our', S_('c5p1')); cv = img(filev((960, 560, 1.0), [P('blank')]) * 0.8).convert('RGBA'); stamp_on(cv, 'st_notfile', t, t0)
    return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.25))


def F02(t, u): return grade(filev(M((960, 500, 1.1), (900, 560, 1.4), u), [P('transfer')]), t)                     # moved in 1937: how do you move a man made of concrete


def F03(t, u):                                                          # four men, then six; they could not lift him
    c0 = S_('c5p3'); j = 6 * math.sin(t * 40) * (t > tw('Four', c0))
    return grade(wardv(t, M((1180, 620, 1.3), (1180, 640, 1.5), u), ['rob_chair', P('lift', dx=j)], amb=0.45), t, shake=2 * (t > tw('lift', c0)))


def F04(t, u): return grade(wardv(t, M((900, 600, 1.1), (900, 600, 1.25), u), ['rob_chair', 'clerk'], amb=0.45), t)           # so a clerk did the easy thing


def F05(t, u):                                                          # he wrote: transferred
    t0 = tw('transferred', S_('c5p4')) - 0.3
    return grade(filev(M((900, 520, 1.5), (900, 520, 1.7), u), [P('transfer'), P('tick', alpha=ramp(t, t0, t0 + 0.3))]), t)


def F06(t, u):                                                          # and they locked the door
    t0 = tw('locked', S_('c5p5')); a = wardv(t, M((270, 560, 1.8), (270, 560, 2.1), u), [], amb=0.4)
    return grade(xfade(a, a * 0.25, ramp(t, t0, t0 + 0.4)), t, shake=8 * pulse(t, t0, t0 + 0.2))


def F07(t, u):                                                          # "Hello? I'm still here. Hello?"
    return grade(wardv(t, M((1180, 560, 1.2), (1180, 470, 2.6), u), ['rob_chair_us', 'dark'], amb=0.15, night=1.0), t)


T_CH6, CH6 = chcard(6, 'THE EMPTY BUILDING')


# ================================================================ CHAPTER 6
def G01(t, u): return grade(asylv(t, M((960, 560, 1.0), (960, 520, 1.15), u), ['broken'], rain=0.6), t)                   # the building stood empty. Nobody came.


def G02(t, u):                                                          # someone left a gramophone on the windowsill: the last record of 1937
    return grade(wardv(t, M((WGR[0], WGR[1] - 60, 2.6), (WGR[0] - 30, WGR[1] - 40, 3.0), u), ['gramo', 'rob_chair', 'dark'], amb=0.2, night=0.7, gram=t < E_('c6p2') - 1.0), t)


def G03(t, u):                                                          # when the music stopped, he called out until his voice was gone
    pc = talk(t, 'f_wide_talk', 'f_wide', 5) if t < tw('gone', S_('c6p3')) else 'f_half'
    return grade(facev(t, M((960, 470, 1.5), (960, 470, 1.9), u), [pc], key=0.6, amb=0.2, cold=0.5), t)


def G04(t, u):                                                          # spring, winter, spring: he counted the years by the leaves
    c0 = S_('c6p4'); wi = tw('Winter', c0); co = tw('counted', c0)
    tr = held(t, [(c0, 'summer'), (wi, 'winter'), (tw('Spring', wi), 'summer'), (co, 'autumn'), (co + 0.8, 'bare'), (co + 1.6, 'winter'), (tw('leaves', c0), 'summer')], fps=4)
    return grade(windowv(t, M((960, 520, 1.0), (960, 520, 1.12), u), tr, refl=0.9), t)


def G05(t, u): return grade(asylv(t, M((600, 640, 1.6), (580, 620, 2.0), u), ['broken', 'boy'], rain=0.0, amb=0.45), t)   # kids dared each other to go inside


def G06(t, u):                                                          # a man in a chair at the end of the hall, who said good evening
    return grade(wardv(t, M((800, 600, 1.0), (980, 560, 1.15), u), ['rob_chair_us', 'boy', 'dark'], amb=0.25, night=0.8), t)


def G07(t, u): return grade(wardv(t, M((900, 600, 1.0), (700, 600, 1.1), u), ['rob_chair_us', 'boy_run', 'dark'], amb=0.25, night=0.8), t)   # and asked what year it was


def G08(t, u): return grade(filev(M((960, 420, 1.3), (960, 440, 1.4), u), [P('news')]), t)                               # that was the rumour


def G09(t, u):                                                          # a man left behind, alone, in the dark
    a = wardv(t, M((1180, 560, 1.0), (1180, 520, 1.4), u), ['rob_chair', 'dark'], amb=0.12, night=1.0)
    return grade(xfade(a, BLACK, ramp(t, E_('c6p6') - 0.2, E_('c6p6') + 0.3)), t)


T_CH7, CH7 = chcard(7, 'THE WINDOW')


# ================================================================ CHAPTER 7
def H01(t, u): return grade(cellv(t, M((900, 540, 1.0), (880, 480, 1.25), u), ['gramo', 'cal', 'rob']), t)               # this is why the music stops at 1937


def H02(t, u): return grade(cellv(t, M((1100, 560, 1.1), (1120, 520, 1.3), u), ['gramo', 'rob_us', 'res']), t)          # a new researcher and modern music


def H03(t, u): return grade(facev(t, M((960, 470, 1.5), (960, 460, 1.7), u), [talk(t, 'f_talk', 'f_half')]), t)        # "I don't know this one. What year is it?"


def H04(t, u): return grade(cellv(t, M((1260, 520, 1.6), (1300, 520, 1.8), u), ['rob_us', 'res'], amb=0.5), t)           # the researcher told him the year


def H05(t, u):                                                          # the grey moves: up his neck, across his jaw
    c0 = S_('c7p4'); k = ramp(t, tw('neck', c0) - 0.3, tw('jaw', c0) + 0.5)
    return grade(facev(t, M((990, 600, 1.9), (960, 520, 2.3), u), ['f_wide', P('cr2', alpha=k), P('grey_f', alpha=0.35 * k)]), t, shake=2 * k)


def H06(t, u):                                                          # his mind rules his body: belief is what turns him to stone
    k = ramp(t, S_('c7p5'), E_('c7p5'))
    return grade(facev(t, M((960, 470, 1.5), (960, 440, 1.9), u), ['f_half', 'cr1', 'cr2', P('grey_f', alpha=0.35 + 0.35 * k)], cold=0.3 * k), t)


def H07(t, u): return grade(cellv(t, M((880, 500, 1.6), (880, 480, 1.8), u), ['rob_g3'], amb=0.45), t)                  # it took a week before he could speak again


def H08(t, u):                                                          # the music is always old; the calendar always says 1937
    return grade(cellv(t, M((520, 420, 1.3), (720, 420, 1.3), u), ['gramo', 'cal', 'rob'], gram=True), t)


def H09(t, u):                                                          # every year he finds out about takes a little more of him
    k = ramp(t, S_('c7p8'), E_('c7p8')); return grade(handsv(t, M((800, 560, 1.1), (700, 560, 1.3), u), ['hand', 'g1', P('g2', alpha=0.6 + 0.4 * k), P('g3', alpha=k)]), t)


def H10(t, u):                                                          # nothing left that can talk; a statue that is still awake
    c0 = S_('c7p9'); g = 0.7 + 0.3 * ramp(t, c0, tw('statue', c0))
    a = facev(t, M((960, 470, 1.6), (960, 470, 3.2), u), ['f', 'cr1', 'cr2', P('grey_f', alpha=g)], cold=0.6)
    return grade(xfade(a, BLACK, ramp(t, E_('c7p9') + 0.4, E_('c7p9') + 1.2)), t)


# ================================================================ END
def I01(t, u):                                                          # the file never says he was left behind; what it does say
    c0 = S_('c8p1'); tw_ = tw('What', c0)
    if t < tw_: return grade(xfade(BLACK, wardv(t, M((1180, 600, 1.2), (1180, 600, 1.35), u), ['chair'], amb=0.3, night=0.6), ramp(t, c0 - 0.4, c0 + 0.8)), t)
    return grade(cellv(t, M((900, 540, 1.1), (880, 500, 1.3), u), ['rob_us']), t)


def I02(t, u):                                                          # and that, somehow, he believes he will live forever
    a = windowv(t, M((960, 520, 1.0), (960, 500, 1.15), u), 'summer', refl=0.9, fx=[jet_fn(t, S_('c8p2'))])
    return grade(xfade(a, BLACK, ramp(t, E_('c8p2') + 0.6, E_('c8p2') + 1.4)), t)


RULE_T = E_('c8p2') + 1.9


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 014', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'KEEP THE MUSIC OLD.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


TAIL_T = S_('c9p1') - 0.6


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, TAIL_T + 0.1, TAIL_T + 1.1))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 014', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'KEEP THE MUSIC OLD.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
def _t(x): return round(x, 2)


SHOTS = [(0.0, 'A01'), (_t(tw('Robert', 4.5) - 0.2), 'A02'), (_t(S_('c0p2') - 0.2), 'A03'), (_t(S_('c0p3') - 0.2), 'A04'), (_t(tw('rule', S_('c0p3')) - 0.4), 'A05'),
         (_t(tw('By', S_('c0p3')) - 0.2), 'A06'), (_t(tw('This', tw('why', S_('c0p3'))) - 0.2), 'A07'), (_t(T_CH1), 'CH1'),
         (_t(S_('c1p1') + 0.1), 'B01'), (_t(S_('c1r1') - 0.1), 'B02'), (_t(S_('c1p2') - 0.1), 'B03'), (_t(S_('c1p3') - 0.1), 'B04'), (_t(S_('c1p4') - 0.1), 'B05'),
         (_t(S_('c1p5') - 0.1), 'B06'), (_t(T_CH2), 'CH2'),
         (_t(S_('c2p1')), 'C01'), (_t(S_('c2p2') - 0.1), 'C02'), (_t(S_('c2p3') - 0.1), 'C03'), (_t(tw('First', S_('c2p3')) - 0.2), 'C04'), (_t(S_('c2p4') - 0.1), 'C05'),
         (_t(S_('c2p5') - 0.1), 'C06'), (_t(S_('c2p6') - 0.1), 'C07'), (_t(S_('c2p7') - 0.1), 'C08'), (_t(T_CH3), 'CH3'),
         (_t(S_('c3p1')), 'D01'), (_t(S_('c3p2') - 0.1), 'D02'), (_t(S_('c3p3') - 0.1), 'D03'), (_t(S_('c3p4') - 0.1), 'D04'), (_t(S_('c3p5') - 0.1), 'D05'),
         (_t(S_('c3p6') - 0.1), 'D06'), (_t(T_CH4), 'CH4'),
         (_t(S_('c4p1')), 'E01'), (_t(S_('c4p2') - 0.1), 'E02'), (_t(S_('c4p3') - 0.1), 'E03'), (_t(S_('c4p4') - 0.1), 'E04'), (_t(S_('c4p5') - 0.1), 'E05'),
         (_t(S_('c4p6') - 0.1), 'E06'), (_t(S_('c4r1') - 0.1), 'E07'), (_t(S_('c4p7') - 0.1), 'E08'), (_t(S_('c4p8') - 0.1), 'E09'), (_t(T_CH5), 'CH5'),
         (_t(S_('c5p1')), 'F01'), (_t(S_('c5p2') - 0.1), 'F02'), (_t(S_('c5p3') - 0.1), 'F03'), (_t(S_('c5p4') - 0.1), 'F04'), (_t(tw('wrote', S_('c5p4')) - 0.1), 'F05'),
         (_t(S_('c5p5') - 0.3), 'F06'), (_t(S_('c5r1') - 0.4), 'F07'), (_t(T_CH6), 'CH6'),
         (_t(S_('c6p1')), 'G01'), (_t(S_('c6p2') - 0.1), 'G02'), (_t(S_('c6p3') - 0.1), 'G03'), (_t(S_('c6p4') - 0.1), 'G04'), (_t(S_('c6p5') - 0.1), 'G05'),
         (_t(tw('man', S_('c6p5')) - 0.3), 'G06'), (_t(tw('asked', S_('c6p5')) - 0.1), 'G07'), (_t(S_('c6p6') - 0.1), 'G08'), (_t(tw('man', S_('c6p6')) - 0.3), 'G09'),
         (_t(T_CH7), 'CH7'),
         (_t(S_('c7p1')), 'H01'), (_t(S_('c7p2') - 0.1), 'H02'), (_t(S_('c7r1') - 0.2), 'H03'), (_t(S_('c7p3') - 0.3), 'H04'), (_t(S_('c7p4') - 0.5), 'H05'),
         (_t(S_('c7p5') - 0.2), 'H06'), (_t(S_('c7p6') - 0.4), 'H07'), (_t(S_('c7p7') - 0.1), 'H08'), (_t(S_('c7p8') - 0.1), 'H09'), (_t(S_('c7p9') - 0.3), 'H10'),
         (_t(E_('c7p9') + 1.2), 'I01'), (_t(S_('c8p2') - 0.2), 'I02'), (_t(E_('c8p2') + 1.4), 'BLK'), (_t(RULE_T - 0.1), 'RULE'), (_t(TAIL_T), 'TAIL')]
TEST_END = END + 1.0
DUR = {n: (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END) - a for i, (a, n) in enumerate(SHOTS)}


def frame(t):
    global CUR_D
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn_ = SHOTS[k]; CUR_D = DUR[fn_]
    return img(globals()[fn_](t, t - a))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--list' in sys.argv:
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
