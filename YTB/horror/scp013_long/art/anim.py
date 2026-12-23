"""The paper animator for SCP-013 BLUE LADY CIGARETTES (long-form, 16:9, 1920x1080). Pieces from sets.py; smoke, lamp light, the
recorder reels, the handwriting, the phone screen and the split frame are drawn live. Engine from episodes 2 to 12.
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




# ================================================================ SCP-013: the views
MIRM = load('mirror')[4]; ROOMM = load('room')[4]; HOMEM = load('home')[4]; SKM = load('sketch')[4]; LADYM = load('lady')[4]
INTM = load('interview')[4]; CELLM = load('cell')[4]; VAULTM = load('vault')[4]; DOORM = load('door')[4]; BLOCKM = load('block')[4]
CUR_D = 4.0
TIP = MIRM['tip']; LAMP = ROOMM['lamp']; DESK = ROOMM['desk']; WINR = ROOMM['win']; CRATE = ROOMM['crate']; GLS = INTM['glass']; REC = INTM['rec']
SEPIA = np.array([1.08, 0.96, 0.78], np.float32)


def M(c0, c1, u): return lerp3(c0, c1, ease(u / max(CUR_D, 0.1)))
def pp(names): return [P(n) if isinstance(n, str) else n for n in names]
def tw(w, after): return W_(w, after)


def smoke_fn(x, y, t, k=1.0, n=5, h=420, col=(220, 226, 236)):
    """thin smoke rising from (x, y) and curling"""
    def f(cv, cam):
        if k <= 0: return
        c = clamp(cam); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for q in range(n):
            ph = (t * 0.35 + q / n) % 1.0; pts = []
            for i in range(14):
                u = i / 13; yy = y - u * h; xx = x + math.sin(u * 5 + t * 1.6 + q * 1.7) * 30 * u + q * 4
                pts.append(to_screen(xx, yy, c))
            a = int(70 * k * (1 - ph * 0.6))
            d.line(pts, fill=col + (a,), width=max(2, int(7 * c[2])))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    return fn(f)


def mirrorv(t, cam, glass='r_lady', back=True, hand=True, smoke=1.0, fx=()):
    pcs = ['bulb', glass] + (['back'] if back else []) + (['hand'] if hand else []) + list(fx) + ([smoke_fn(TIP[0], TIP[1], t, smoke)] if smoke else [])
    a = arr(compose('mirror', cam, pp(pcs)))
    a = lightmul(a, [(960, 60, 700, 1.0), (960, 470, 600, 0.5)], cam, amb=0.3)
    return np.clip(a * np.array([1.0, 1.0, 0.96], np.float32), 0, 255)


def roomv(t, cam, pcs=('sketches',), lamp=1.0, amb=0.22, memory=0.0, fx=(), win=None):
    a = arr(compose('room', cam, pp(list(pcs)) + list(fx)))
    L = [(LAMP[0], LAMP[1] + 120, 520, 1.0 * lamp), (960, 600, 900, 0.25)]
    if win: L.append(((WINR[0] + WINR[2]) / 2, (WINR[1] + WINR[3]) / 2, 260, win))
    a = lightmul(a, L, cam, amb=amb) * np.array([1.04, 0.98, 0.9], np.float32)
    if memory: lum = a @ np.array([0.3, 0.59, 0.11], np.float32); a = xfade(a, lum[..., None] * SEPIA, memory)
    return np.clip(a, 0, 255)


def blockv(t, cam, lit=1.0): return arr(compose('block', cam, [P('lit', alpha=lit)])) * np.array([0.8, 0.86, 1.0], np.float32)


def doorv(t, cam, pcs=('tape',)):
    a = arr(compose('door', cam, pp(pcs))); return np.clip(lightmul(a, [(960, 80, 700, 1.0)], cam, amb=0.35) * np.array([1.04, 1.0, 0.9], np.float32), 0, 255)


def homev(t, cam, pcs=('rack', 'coats', 'wcoat', 'brushes'), memory=0.6):
    a = arr(compose('home', cam, pp(pcs))); lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    b = xfade(a, lum[..., None] * SEPIA, memory)
    if 'lip' in [p if isinstance(p, str) else p['name'] for p in pcs]:                       # the blue stays blue
        blue = (a[..., 2] > a[..., 0] + 60)[..., None]; b = np.where(blue, a, b)
    return np.clip(b, 0, 255)


def sketchv(t, cam, pcs=('s0', 's1', 's2', 's3', 's4', 's5'), amb=0.5):
    a = arr(compose('sketch', cam, pp(pcs))); return np.clip(lightmul(a, [(960, 540, 900, 0.9)], cam, amb=amb), 0, 255)


def labv(t, cam, pcs=('rows',), light=None, amb=0.25, fx=()):
    a = arr(compose('lab', cam, pp(pcs) + list(fx)))
    return np.clip(lightmul(a, light or [(960, 540, 700, 1.1)], cam, amb=amb), 0, 255)


def ladyv(t, cam, pcs=('full',), amb=0.3, fx=()):
    a = arr(compose('lady', cam, pp(pcs) + list(fx)))
    return np.clip(lightmul(a, [(900, 380, 520, 1.1)], cam, amb=amb) * np.array([0.96, 0.98, 1.06], np.float32), 0, 255)


def cellv(t, cam, pcs=('m_lady',), fx=()):
    a = arr(compose('cell', cam, pp(pcs) + list(fx)))
    return np.clip(lightmul(a, [(960, 300, 800, 1.0)], cam, amb=0.5) * np.array([0.98, 1.0, 1.04], np.float32), 0, 255)


def reels_fn(t, k=1.0):
    def f(cv, cam):
        for sd in (-1, 1):
            cx, cy = REC[0] + sd * 40, REC[1]; a0 = t * 3
            for q in range(3): a_ = a0 + q * 2.094; dline(cv, cam, [(cx, cy), (cx + math.cos(a_) * 14, cy + math.sin(a_) * 14)], (30, 30, 34), 3)
    return fn(f)


def interv(t, cam, who=('res', 'ray_cup'), glass=None, gk=1.0, amb=0.3):
    pcs = ['lamp'] + ([P(glass, alpha=gk)] if glass else []) + list(who) + ['table', reels_fn(t)]
    a = arr(compose('interview', cam, pp(pcs)))
    return np.clip(lightmul(a, [(960, 300, 650, 1.1), (960, 700, 600, 0.5)], cam, amb=amb) * np.array([1.02, 1.0, 0.96], np.float32), 0, 255)


def vaultv(t, cam, door_dx=0.0, pcs=()):
    a = arr(compose('vault', cam, [P('door', dx=door_dx)] + pp(pcs)))
    return np.clip(lightmul(a, [(1100, 300, 700, 1.0)], cam, amb=0.4) * np.array([0.96, 1.0, 1.04], np.float32), 0, 255)


def corrv(t, cam, s=1.0, dy=0.0):
    a = arr(compose('corridor', cam, [P('carrier', s=s, pivot=(960, 900), dy=dy)])); return np.clip(a * np.array([0.96, 1.0, 1.04], np.float32), 0, 255)


def capped(a, s, t, t0, x=120, y=120, size=44, t1=None):
    cv = img(a).convert('RGBA'); k = ramp(t, t0, t0 + 0.6) * (1 - (ramp(t, t1, t1 + 0.5) if t1 else 0))
    text(cv, CAM0, x, y, s, size, (236, 230, 216), FCB, anchor='lm', alpha=k); return arr(cv)


def bigtxt(a, s, t, t0, x=960, y=540, size=200, col=(236, 230, 216)):
    cv = img(a).convert('RGBA'); k = slam(t, t0, 0.15)
    if k: text(cv, CAM0, x, y, s, size * lerp(1.3, 1.0, k), col, FI, alpha=k)
    return arr(cv)


def phonev(t, glow_k=1.0):
    """a phone lying dark; in the black glass, her face"""
    cv = blank(); d = ImageDraw.Draw(cv)
    d.rounded_rectangle((690, 120, 1230, 1000), 60, fill=(24, 24, 28, 255)); d.rounded_rectangle((720, 170, 1200, 940), 30, fill=(6, 7, 10, 255))
    f = img(ladyv(t, (960, 470, 1.0), ['sad'], amb=0.4)).resize((960, 540)).crop((240, 0, 720, 540)).resize((480, 540))
    a = np.asarray(f, np.float32) * 0.32 * glow_k; fi = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); fi.putalpha(int(255 * 0.9))
    cv.alpha_composite(fi.resize((480, 540)), (720, 260))
    d = ImageDraw.Draw(cv); d.polygon([(720, 170), (900, 170), (720, 420)], fill=(255, 255, 255, 14))
    return arr(cv)


def logs_v(t, cam, circ=0.0):
    return filev(cam, [P('log0'), P('log1'), P('log2'), P('circles', alpha=circ)])


# ================================================================ COLD OPEN
def A01(t, u):                                                          # smoke one, and you will see a stranger in the mirror
    g = 'r_man' if t < 0.35 else 'r_lady'
    return grade(mirrorv(t, M((1060, 560, 1.0), (1000, 500, 1.18), u), g), t, shake=4 * pulse(t, 0.35, 0.5))


def A02(t, u):                                                          # it does not hurt; it never stops; nothing can undo it
    g = held(t, [(0, 'r_lady'), (tw('never', 9), 'r_lady_touch'), (tw('nothing', 11), 'r_lady_sad')], fps=4)
    return grade(mirrorv(t, M((960, 470, 1.6), (960, 450, 2.0), u), g, back=False, hand=False, smoke=0.6), t)


def A03(t, u):                                                          # everyone who smokes one sees the same woman: the crate
    a = roomv(t, M((480, 900, 2.6), (480, 880, 3.2), u), ['crate_open'], lamp=0.4, amb=0.3); return grade(a, t)


def A04(t, u):                                                          # everyone falls in love with her; nobody knows who she is
    pc = 'full' if t < tw('Nobody', 19) else 'sad'
    return grade(ladyv(t, M((960, 470, 1.3), (960, 440, 1.7), u), [pc]), t)


def A05(t, u):                                                          # by the end of this file, you will: the wall of drawings
    return grade(roomv(t, M((300, 260, 1.8), (1200, 220, 1.8), u), ['sketches'], lamp=0.6), t)


def A06(t, u):                                                          # this is SCP-013. Blue Lady Cigarettes.
    t0 = tw('SCP-013', 24) - 0.05; bg = ladyv(t, (960, 470, 1.5), ['shut']) * 0.3; cv = img(bg).convert('RGBA'); stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 28.6, 29.1)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


def CH1(t, u): return card(t, 1, 'THE APARTMENT', 29.12, 32.12)


# ================================================================ CHAPTER 1
def B01(t, u): return grade(blockv(t, M((1100, 480, 1.3), (1180, 440, 1.8), u)), t)                    # a door nobody had opened in days: the block


def B02(t, u): return grade(doorv(t, M((1100, 560, 1.0), (1100, 540, 1.3), u)), t)                      # the taped door


def B03(t, u):                                                          # behind it lived a man named Irvine Rivers
    a = doorv(t, M((1100, 560, 1.3), (1100, 560, 2.2), u), ['open']); return grade(capped(a, 'APARTMENT OF IRVINE RIVERS', t, tw('Irvine', 36), y=1000, size=48), t)


def B04(t, u):                                                          # found at his desk, slumped over a note: the empty chair, the lamp
    return grade(roomv(t, M((1440, 600, 2.0), (1400, 660, 2.6), u), [], lamp=1.0 + 0.05 * math.sin(t * 7), amb=0.08), t)


def B05(t, u):                                                          # the walls were covered in drawings
    cam = path(t, [(44.7, (1500, 300, 1.6)), (48.5, (300, 280, 1.6)), (51.3, (700, 400, 1.15))])
    return grade(roomv(t, cam, ['sketches'], lamp=0.8, amb=0.2), t)


def B07(t, u):                                                          # under the bed, a large cardboard crate: full of cigarettes
    op = t >= tw('Full', 55)
    return grade(roomv(t, M((440, 860, 1.8), (480, 900, 2.6), u), ['sketches', 'crate_open' if op else 'crate'], lamp=0.5, amb=0.18), t, shake=3 * pulse(t, tw('Full', 55), tw('Full', 55) + 0.2))


def B08(t, u):                                                          # one of them was a civilian investigator
    a = roomv(t, M((640, 760, 1.5), (680, 740, 1.8), u), ['sketches', 'crate_open', 'inv_kneel'], lamp=0.6, amb=0.2)
    return grade(capped(a, 'CIVILIAN INVESTIGATOR', t, tw('civilian', 58), y=1000, size=48), t)


def B09(t, u):                                                          # one officer was not who he said he was: a Foundation agent
    a = roomv(t, M((1100, 600, 1.05), (1500, 600, 1.35), u), ['sketches', 'crate_open', 'inv_kneel', 'agent'], lamp=0.7, amb=0.2)
    return grade(capped(a, 'FOUNDATION AGENT', t, tw('Foundation', 70), x=1100, y=1000, size=48), t)


def B10(t, u):                                                          # on the phone to the nearest Site
    return grade(roomv(t, M((1700, 560, 2.0), (1720, 520, 2.4), u), ['agent_phone'], lamp=0.6, amb=0.2), t)


def B11(t, u):                                                          # the investigator had started seeing someone who was not there
    flash = pulse(t, tw('someone', 79), tw('someone', 79) + 0.25); stay = ramp(t, tw('not', 81), tw('not', 81) + 0.6)
    a = roomv(t, M((960, 520, 1.3), (960, 400, 2.0), u), ['sketches', P('winface', alpha=max(flash, stay)), 'inv_rub'], lamp=0.6, amb=0.2)
    return grade(xfade(a, BLACK, ramp(t, 82.0, 82.57)), t)


def CH2(t, u): return card(t, 2, 'BLUE LADY', 82.57, 86.07)


# ================================================================ CHAPTER 2
def C01(t, u):                                                          # the Foundation counted them: 242
    a = labv(t, M((960, 540, 1.0), (960, 540, 1.12), u)); return grade(bigtxt(a * 0.8, '242', t, tw('Two', 87), size=260), t)


def C02(t, u):                                                          # on every one, two words, by hand, in blue ink: Blue Lady
    return grade(labv(t, M((600, 680, 1.6), (1100, 520, 2.2), u), ['one'], light=[(960, 540, 800, 1.2)]), t)


def C03(t, u):                                                          # breathe in the smoke and you see yourself as someone else
    gk = ramp(t, tw('someone', 103), tw('someone', 103) + 1.6)
    fx = [smoke_fn(LMOUTH[0] + 40, LMOUTH[1] - 60, t, 1.0, n=7, h=380)]
    gh = P('ghost', set_='lady', s=0.55, dx=260, dy=-120, alpha=gk, pivot=(960, 470))
    a = labv(t, M((900, 520, 1.0), (900, 480, 1.15), u), ['smoker', gh], light=[(800, 400, 700, 0.9), (1200, 300, 400, 0.8 * gk)], amb=0.2, fx=fx)
    return grade(a, t)


DESC = [('25 to 35', 'Between'), ('about 1.60 m', 'About'), ('slim', 'Slim'), ('cropped, dark', 'Cropped'), ('blue', 'Blue'), ('bright blue', 'bright')]


def C04(t, u):                                                          # every subject describes her the same way
    ex = [write_fn(880, 340, 'female', 1.0, 38, (40, 50, 90))]
    for i, (s, w) in enumerate(DESC[:3]):
        t0 = tw(w, 110); ex.append(write_fn(880, 414 + i * 74, s, ramp(t, t0, t0 + 1.0), 38, (40, 50, 90)))
    a, _ = sheetv(t, M((960, 500, 1.15), (960, 560, 1.4), u), 'desc', extra=ex); return grade(a, t)


def C05(t, u):                                                          # cropped dark hair; blue eyes; and bright blue lipstick
    pc = held(t, [(0, 'base'), (tw('Cropped', 117), 'hair'), (tw('Blue', 118), 'eyes'), (tw('lipstick', 121) - 0.3, 'full')], fps=12)
    return grade(ladyv(t, M((960, 470, 1.25), (960, 520, 1.6), u), [pc]), t, shake=3 * pulse(t, tw('lipstick', 121) - 0.3, tw('lipstick', 121)))


def C06(t, u):                                                          # nobody has ever found out who she is
    ex = [write_fn(880, 340, 'female', 1.0, 38, (40, 50, 90))] + [write_fn(880, 414 + i * 74, s, 1.0, 38, (40, 50, 90)) for i, (s, w) in enumerate(DESC)]
    t0 = tw('found', 124); a, sh = sheetv(t, M((960, 560, 1.1), (960, 600, 1.25), u), 'desc', extra=ex, stamps=[('st_unknown', t0, (960, 640))])
    return grade(xfade(a, BLACK, ramp(t, 125.4, 125.92)), t, shake=5 * sh)


def CH3(t, u): return card(t, 3, 'THE MIRROR', 125.92, 129.42)


# ================================================================ CHAPTER 3
def D01(t, u):                                                          # it starts with reflections; she is in the mirrors
    dx = lerp(0, -1200, ease(ramp(t, 129.6, 136.0)))
    a = cellv(t, M((960, 480, 1.0), (960, 420, 1.15), u), ['m_lady', P('subj_walk', dx=dx)]); return grade(capped(a, 'DAY 1', t, 129.6), t)


def D02(t, u):                                                          # in windows
    return grade(roomv(t, M((960, 350, 2.2), (960, 350, 2.6), u), ['winface'], lamp=0.3, amb=0.25, win=0.4), t)


def D03(t, u): return grade(phonev(t), t)                              # in the black screen of a phone


def D04(t, u):                                                          # the change spreads: their hands
    k = ramp(t, tw('hands', 147), tw('hands', 147) + 0.5)
    a = xfade(cellv(t, M((960, 560, 1.1), (960, 520, 1.3), u), ['hand_his']), cellv(t, M((960, 560, 1.1), (960, 520, 1.3), u), ['hand_hers']), k)
    return grade(capped(a, 'DAY 9', t, 140.3), t)


def D05(t, u):                                                          # their hair; their face, from the inside
    return grade(mirrorv(t, M((960, 470, 1.8), (960, 450, 2.6), u), 'r_lady', back=False, hand=False, smoke=0), t)


def D06(t, u):                                                          # but the camera sees no change at all
    cam = M((960, 640, 1.0), (960, 620, 1.1), u)
    A = cellv(t, cam, ['subj_stand']); B = cellv(t, cam, ['lady_stand'])
    out = np.concatenate([A[:, 480:1440], B[:, 480:1440]], axis=1); out[:, 956:964] = 10
    cv = img(out).convert('RGBA'); kk = ramp(t, 154.4, 155.0)
    text(cv, CAM0, 480, 90, 'WHAT THE CAMERA SEES', 40, (236, 230, 216), FCB, alpha=kk); text(cv, CAM0, 1440, 90, 'WHAT HE SEES', 40, (236, 230, 216), FCB, alpha=kk)
    return grade(capped(arr(cv), 'DAY 30', t, 154.1, y=1010), t)


def D07(t, u): return grade(cellv(t, M((960, 560, 1.15), (960, 420, 1.6), u), ['subj_stand']), t)       # not a single hair; it all happens in the mind


def D08(t, u):                                                          # it does not go away; permanent; it cannot be reversed
    return grade(cellv(t, M((960, 640, 1.05), (980, 620, 1.3), u), ['doc', 'subj_cry']), t)


def D09(t, u):                                                          # that is what happened to the investigator
    g = held(t, [(0, 'r_man'), (171.0, 'r_lady'), (171.4, 'r_man'), (171.8, 'r_lady')], fps=12)
    return grade(mirrorv(t, M((1000, 520, 1.3), (980, 500, 1.45), u), g, hand=False, smoke=0.4), t)


def D10(t, u):                                                          # taken in that same night, with the crate, the drawings, the note
    a = roomv(t, M((960, 560, 1.0), (1000, 560, 1.1), u), ['sketches', 'crate_open', 'agent'], lamp=0.7, amb=0.2)
    return grade(xfade(a, BLACK, ramp(t, 177.3, 177.85)), t)


def CH4(t, u): return card(t, 4, 'SAFE', 177.85, 181.35)


# ================================================================ CHAPTER 4
def E01(t, u):                                                          # object class Safe; it does nothing unless you light it
    ts = tw('Safe', 182); return grade(pagev(t, M((960, 420, 1.15), (960, 470, 1.4), u), lit=(ramp(t, ts, ts + 0.3), 0, 0), ring_k=ramp(t, ts, ts + 0.6)), t)


def E02(t, u):                                                          # 217 locked in a secure vault at Bio-Site 66
    dx = lerp(-640, 0, ease(ramp(t, 187.4, 189.8)))
    a = vaultv(t, M((1000, 540, 1.0), (1060, 520, 1.15), u), door_dx=dx)
    return grade(capped(a, 'BIO-SITE 66  /  217', t, tw('Bio-Site', 189), y=1000, size=52), t, shake=6 * pulse(t, 189.8, 190.0))


def E03(t, u):                                                          # the other 25 at Research Sector-09
    if t < 195.0:
        a = corrv(t, CAM0, s=lerp(1.0, 0.45, ease(ramp(t, 192.3, 195.0))), dy=lerp(0, -260, ease(ramp(t, 192.3, 195.0))))
    else:
        a = labv(t, M((960, 560, 1.4), (960, 570, 1.7), u), ['case'], light=[(960, 560, 600, 1.2)])
    return grade(capped(a, 'RESEARCH SECTOR-09  /  25', t, tw('Research', 193), y=1000, size=52), t)


def E04(t, u):                                                          # everyone exposed is interviewed every day
    return grade(interv(t, M((960, 560, 1.0), (960, 540, 1.1), u)), t)


def E05(t, u):                                                          # every change written down; they watch for differences
    return grade(logs_v(t, M((960, 540, 1.0), (960, 560, 1.1), u)), t)


NOTE = [("I see her everywhere.", 'I'), ("That sad blue lady.", 'That'), ("I feel like I used to should know her", 'feel'), ("but I can't remember.", 'but'),
        ("I love her but I don't know why.", 'love')]
NOTE2 = [("her favourite flavour", 'Her', 34, 0), ("where did you go", 'Where', 30, 30), ("i miss you", 'miss', 26, 60)]


def note_fx(t, upto=99, after=212):
    ex = []
    for i, (s, w) in enumerate(NOTE[:upto]):
        t0 = tw(w, after if i == 0 else tw(NOTE[i - 1][1], after)) - 0.1; ex.append(write_fn(620, 250 + i * 96, s, ramp(t, t0, t0 + 1.4), 40, (30, 40, 110)))
    return ex


def E06(t, u):                                                          # the note Rivers left on his desk
    cam = M((960, 420, 1.2), (960, 520, 1.45), u)
    a, _ = sheetv(t, cam, 'note', extra=note_fx(t, after=212.0)); return grade(a, t)


def E07(t, u):                                                          # her favourite flavour; where did you go; i miss you
    ex = note_fx(t, after=212.0)
    for i, (s, w, sz, dx) in enumerate(NOTE2):
        t0 = tw(w, 223) - 0.1; ex.append(write_fn(680 + dx, 760 + i * 56, s, ramp(t, t0, t0 + 1.0), sz, (30, 40, 110)))
    a, _ = sheetv(t, M((960, 700, 1.5), (960, 800, 1.9), u), 'note', extra=ex); return grade(a, t)


def E08(t, u):                                                          # and there the file stops; no word on who she is
    a = filev(M((960, 540, 1.1), (960, 540, 1.2), u), [P('blank')]); return grade(xfade(a, BLACK, ramp(t, 238.0, 238.57)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 238.57, 242.07)


# ================================================================ CHAPTER 5
def F01(t, u):                                                          # from here on, this is not in the file
    cv = img(filev(M((960, 540, 1.0), (960, 540, 1.1), u), [P('blank')])).convert('RGBA'); t0 = tw('not', 243) - 0.05; stamp_on(cv, 'st_notfile', t, t0)
    return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.2))


def F02(t, u):                                                          # our story about the investigator; we'll call him Ray Holt
    a = interv(t, M((1360, 420, 2.0), (1360, 400, 2.4), u), ['ray_cup']); return grade(capped(a, 'RAY HOLT', t, tw('Ray', 249), y=1000, size=56), t)


def F03(t, u):                                                          # day one: only in mirrors. "She looks sad."
    gk = ramp(t, tw('She', 255), tw('She', 255) + 1.2) * 0.9
    a = interv(t, M((1100, 480, 1.25), (1300, 420, 1.6), u), ['res', 'ray_cup'], glass='gl_sad', gk=gk)
    return grade(capped(a, 'DAILY INTERVIEW  /  DAY 1', t, 251.7, t1=255.0), t)


def F04(t, u):                                                          # by the fortieth day he no longer saw himself
    a = interv(t, M((1360, 480, 1.6), (1360, 440, 2.0), u), ['ray_hands']); return grade(capped(a, 'DAY 40', t, 260.5), t)


def F05(t, u):                                                          # the researchers were watching for differences
    a = interv(t, M((700, 480, 1.4), (640, 460, 1.6), u), ['res_lean', 'ray_still']); return grade(capped(a, 'DAY 90', t, 270.2), t)


def F06(t, u):                                                          # there were none; the same woman; the same small things
    return grade(logs_v(t, M((960, 540, 1.0), (960, 560, 1.06), u), circ=ramp(t, tw('same', 284), tw('same', 284) + 0.6)), t)


def F07(t, u):                                                          # the window seat; she hummed; the same brand
    rows = [(tw('window', 287), 470), (tw('hummed', 289), 580), (tw('smoked', 291), 690)]
    cam = path(t, [(286.8, (460, 470, 1.8)), (288.9, (460, 470, 1.8)), (289.4, (980, 470, 1.8)), (291.1, (980, 470, 1.8)), (291.6, (1500, 470, 1.8))])
    a = logs_v(t, cam, circ=1.0); return grade(xfade(a, BLACK, ramp(t, 294.3, 294.8)), t)


def CH6(t, u): return card(t, 6, 'TWO CUPS', 294.8, 298.3)


# ================================================================ CHAPTER 6
def G01(t, u):                                                          # Ray remembered that first night in Rivers' apartment
    return grade(roomv(t, M((960, 540, 1.0), (900, 560, 1.12), u), ['sketches', 'crate'], lamp=0.7, amb=0.2, memory=0.75), t)


def G02(t, u):                                                          # two coffee cups by the sink; blue lipstick on the rim
    lip = ramp(t, tw('blue', 306) - 0.2, tw('blue', 306) + 0.3)
    return grade(homev(t, M((420, 560, 2.4), (540, 500, 3.6), u), ['rack', P('lip', alpha=lip)]), t)


def G03(t, u): return grade(homev(t, M((960, 420, 1.8), (1040, 400, 2.4), u), ['coats', 'wcoat']), t)   # a woman's coat in the closet


def G04(t, u): return grade(homev(t, M((1610, 520, 2.6), (1610, 500, 3.0), u), ['brushes']), t)        # two toothbrushes


def G05(t, u):                                                          # the lease had one name on it. Rivers.
    t0 = tw('Rivers', 317) - 0.1; a, sh = sheetv(t, M((960, 520, 1.15), (960, 560, 1.3), u), 'lease', stamps=[('st_one', t0, (1100, 760))]); return grade(a, t, shake=5 * sh)


def G06(t, u):                                                          # no photos, no letters; no neighbour had ever seen one
    sh = lambda ph: math.sin(t * 7 + ph) * 4
    pcs = ['open', P('landlord', rot=sh(0), pivot=(700, 640)), P('nb_l', rot=sh(1), pivot=(320, 640)), P('nb_r', rot=sh(2), pivot=(1640, 640))]
    return grade(doorv(t, M((960, 560, 1.0), (960, 560, 1.08), u), pcs), t)


SXS = SKM['xs']


def G07(t, u):                                                          # the first ones sharp; the later ones vaguer and vaguer
    cam = path(t, [(324.5, (960, 540, 1.0)), (326.6, (960, 540, 1.0)), (327.6, (350, 540, 2.0)), (330.8, (350, 540, 2.0)), (332.4, (1600, 540, 2.0)), (334.6, (1600, 540, 2.0)), (335.6, (960, 540, 1.0))])
    return grade(sketchv(t, cam), t)


def G08(t, u):                                                          # he was drawing someone he was forgetting, before she was gone
    k = 1 - ramp(t, tw('gone', 341) - 0.2, tw('gone', 341) + 1.0)
    return grade(sketchv(t, M((SXS[5], 540, 2.2), (SXS[5], 540, 3.0), u), [P('s5', alpha=k)]), t)


def G09(t, u):                                                          # "He wasn't in love with a picture. He lived with her."
    a = interv(t, M((1360, 440, 1.9), (1360, 420, 2.3), u), ['ray_up']); return grade(xfade(a, BLACK, ramp(t, 347.5, 348.0)), t)


def CH7(t, u): return card(t, 7, 'WHO SHE IS', 348.01, 351.51)


# ================================================================ CHAPTER 7
def H01(t, u): return grade(ladyv(t, M((960, 470, 1.1), (960, 450, 1.5), u), ['full']), t)            # the Blue Lady was a real woman


def H02(t, u):                                                          # the world forgot her; her face went from every photo
    k = ramp(t, tw('face', 363) - 0.2, tw('face', 363) + 1.2)
    a = xfade(roomv(t, M((1320, 230, 3.4), (1320, 230, 3.8), u), ['frame_two'], lamp=0.6, amb=0.3), roomv(t, M((1320, 230, 3.4), (1320, 230, 3.8), u), ['frame_one'], lamp=0.6, amb=0.3), k)
    return grade(a, t)


def H03(t, u):                                                          # even the people who loved her lost her: the drawings fade
    k = 1 - ramp(t, 366.6, 369.0)
    return grade(roomv(t, M((960, 400, 1.2), (960, 420, 1.3), u), [P('sketches', alpha=k)], lamp=0.6, amb=0.18), t)


def H04(t, u): return grade(labv(t, M((1100, 520, 2.0), (800, 640, 2.0), u), ['one'], light=[(960, 540, 800, 1.1)]), t)   # her brand; her favourite flavour


def H05(t, u):                                                          # a man who could still almost remember; he rolled them by hand
    return grade(roomv(t, M((1400, 560, 1.7), (1440, 600, 2.1), u), ['rivers', 'desk_front'], lamp=1.0 + 0.04 * math.sin(t * 6), amb=0.1), t)


def H06(t, u): return grade(roomv(t, M((480, 900, 2.4), (480, 900, 3.0), u), ['crate_open'], lamp=0.5, amb=0.25), t)    # wrote her name on each one


def H07(t, u): return grade(ladyv(t, M((960, 470, 1.4), (960, 470, 1.8), u), ['sad'], fx=[smoke_fn(960, 900, t, 0.8, n=6, h=700)]), t)   # why it cannot be reversed


def H08(t, u): return grade(cellv(t, M((960, 340, 1.4), (960, 340, 1.0), u), ['m_lady']), t)           # every smoker is a place where she still exists


def H09(t, u):                                                          # Ray's last recorded interview; what does she want?
    a = interv(t, M((960, 520, 1.1), (1100, 480, 1.35), u), ['res_lean', 'ray_still']); return grade(capped(a, 'DAY 400', t, 401.4), t)


def H10(t, u):                                                          # "She's been alone for a long time. 242 isn't very many."
    gk = ramp(t, 410.0, 411.6)
    a = interv(t, M((1450, 420, 1.6), (1560, 360, 2.3), u), ['ray_up'], glass='gl_lady', gk=gk); return grade(a, t)


def H11(t, u): return grade(vaultv(t, M((1100, 520, 1.2), (1100, 520, 1.5), u)), t)                    # behind the vault door, very faint, someone humming


def H12(t, u):                                                          # she does not want to be remembered; she wants to be everyone
    a = ladyv(t, M((960, 470, 1.8), (960, 560, 2.8), u), ['smile']); return grade(xfade(a, BLACK, ramp(t, 422.2, 422.8)), t)


# ================================================================ END
def I01(t, u): return grade(xfade(BLACK, roomv(t, M((1200, 600, 1.2), (1300, 620, 1.4), u), [], lamp=0.8, amb=0.15), ramp(t, 422.85, 425.0)), t)   # the empty apartment
def I02(t, u): return grade(mirrorv(t, M((960, 470, 1.4), (960, 460, 1.6), u), 'r_lady', back=False, hand=False, smoke=0), t)            # every smoker sees the same face
def I03(t, u): return grade(cellv(t, M((960, 400, 1.0), (960, 360, 1.2), u), ['m_lady']), t)                                              # in the mind; it never goes away


def I04(t, u):                                                          # every last cigarette is locked away
    a = vaultv(t, M((1100, 520, 1.0), (1100, 520, 1.25), u)); return grade(xfade(a, BLACK, ramp(t, 444.7, 445.15)), t)


RULE_T = 445.6


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 013', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER LIGHT IT.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def TAIL(t, u):                                                         # the end screen: a dark page, corners empty, the rule small at the bottom
    a = filev(M((960, 600, 1.0), (960, 620, 1.08), u), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, 450.0, 451.0))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 013', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'NEVER LIGHT IT.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


LMOUTH = load('lab')[4]['mouth']

# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (7.6, 'A02'), (14.4, 'A03'), (17.4, 'A04'), (21.7, 'A05'), (24.5, 'A06'), (29.12, 'CH1'),
         (32.12, 'B01'), (33.0, 'B02'), (36.1, 'B03'), (39.1, 'B04'), (44.7, 'B05'), (51.4, 'B07'), (58.3, 'B08'), (66.2, 'B09'), (73.1, 'B10'),
         (77.3, 'B11'), (82.57, 'CH2'),
         (86.07, 'C01'), (91.0, 'C02'), (99.8, 'C03'), (108.0, 'C04'), (117.0, 'C05'), (123.4, 'C06'), (125.92, 'CH3'),
         (129.42, 'D01'), (136.3, 'D02'), (137.6, 'D03'), (140.1, 'D04'), (149.4, 'D05'), (154.0, 'D06'), (160.5, 'D07'), (163.1, 'D08'),
         (170.1, 'D09'), (173.3, 'D10'), (177.85, 'CH4'),
         (181.35, 'E01'), (186.8, 'E02'), (192.3, 'E03'), (198.0, 'E04'), (204.5, 'E05'), (208.5, 'E06'), (223.4, 'E07'), (228.2, 'E08'), (238.57, 'CH5'),
         (242.07, 'F01'), (245.3, 'F02'), (251.5, 'F03'), (260.2, 'F04'), (269.9, 'F05'), (275.1, 'F06'), (286.7, 'F07'), (294.8, 'CH6'),
         (298.3, 'G01'), (303.8, 'G02'), (308.7, 'G03'), (311.2, 'G04'), (313.1, 'G05'), (318.4, 'G06'), (324.4, 'G07'), (337.7, 'G08'), (344.0, 'G09'),
         (348.01, 'CH7'),
         (351.51, 'H01'), (358.0, 'H02'), (366.3, 'H03'), (369.7, 'H04'), (374.9, 'H05'), (384.6, 'H06'), (387.9, 'H07'), (396.5, 'H08'), (401.1, 'H09'),
         (409.6, 'H10'), (416.3, 'H11'), (418.0, 'H12'),
         (422.85, 'I01'), (431.7, 'I02'), (436.2, 'I03'), (441.6, 'I04'), (445.15, 'BLK'), (445.5, 'RULE'), (449.9, 'TAIL')]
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
