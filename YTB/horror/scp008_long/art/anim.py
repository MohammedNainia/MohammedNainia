"""The paper animator for SCP-008 THE ZOMBIE PLAGUE (long-form, 16:9, 1920x1080). Pieces from sets.py; clocks, timers, the
thermometer, the blood, the Earth and every light are drawn live. Engine from episodes 2 to 7. Shots follow ../shotlist.txt;
times come from the narration (voice/layout_en.json, words_en.json).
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

# ---------------------------------------------------------------- the sets as views
TEAR = tuple(load('glove')[4]['tear'])


def glovev(t, cam, torn=False, label=True, hand=1.0, dim=0.0):
    pcs = [P('hand_torn' if torn else 'hand', dy=3 * math.sin(t * 1.4), alpha=hand), P('label', dy=3 * math.sin(t * 1.4), alpha=hand * float(label))]
    a = arr(compose('glove', cam, pcs)); a = lightmul(a, [(900, 400, 800, 1.0)], cam, amb=0.4) * (1 - 0.6 * dim)
    return a


def tear_drip(a, t, t0, cam):
    """a bead of blood grows at the split"""
    k = ramp(t, t0 + 0.3, t0 + 1.6)
    if k: glow(a, TEAR[0] + 14, TEAR[1] + 56, 10 + 14 * k, (255, 30, 30), 0.25 * k, clamp(cam))
    return a


def labv(t, cam, sick=False, torn=False, clip=1.0, clip_dy=0.0):
    pcs = [P('reyes_sick' if sick else 'reyes', dy=2 * math.sin(t * 0.8)), P('box'), P('gloves_torn' if torn else 'gloves', dy=2 * math.sin(t * 2.1)), P('glass', alpha=0.5),
           P('clip', alpha=clip, dy=clip_dy + 3 * math.sin(t * 0.9))]
    a = arr(compose('lab', cam, pcs)); a = lightmul(a, [(960, 300, 700, 1.0), (960, 760, 600, 0.5)], cam, amb=0.35) * COOL
    return a


CLOCK = (1500, 230, 110); WINDOW = (240, 140, 760, 560)


def clock_fn(hours):
    """the wall clock's hands at a time in hours (9.0 = nine o'clock)"""
    def f(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv); cx, cy, r = CLOCK; sx, sy = to_screen(cx, cy, c)
        for L, wd, a in ((0.5, 10, (hours % 12) / 12), (0.78, 6, hours % 1)):
            ang = a * 2 * math.pi; ex, ey = sx + math.sin(ang) * r * L * c[2], sy - math.cos(ang) * r * L * c[2]
            d.line((sx, sy, ex, ey), fill=(20, 20, 20, 255), width=max(1, int(wd * c[2])))
        d.ellipse((sx - 8 * c[2], sy - 8 * c[2], sx + 8 * c[2], sy + 8 * c[2]), fill=(160, 20, 20, 255))
    return fn(f)


def sky_fn(day):
    """the office window: day 1 = bright noon sky, 0 = night"""
    def f(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv); x0, y0 = to_screen(WINDOW[0], WINDOW[1], c); x1, y1 = to_screen(WINDOW[2], WINDOW[3], c)
        top = lerp3((14, 18, 34), (150, 190, 226), day); bot = lerp3((30, 34, 50), (210, 226, 236), day)
        for q in range(12):
            ya, yb = lerp(y0, y1, q / 12), lerp(y0, y1, (q + 1) / 12); col = lerp3(top, bot, q / 11)
            d.rectangle((x0, ya, x1, yb), fill=tuple(int(v) for v in col) + (255,))
        xm = (x0 + x1) / 2; d.line((xm, y0, xm, y1), fill=(230, 230, 226, 255), width=max(2, int(10 * c[2])))
        ym = (y0 + y1) / 2; d.line((x0, ym, x1, ym), fill=(230, 230, 226, 255), width=max(2, int(10 * c[2])))
    return fn(f)


def deskv(t, cam, who='worker', hours=9.0, day=1.0, phone=0.0, sick_head=0.0, thermo=None, people=True):
    pcs = [sky_fn(day), clock_fn(hours)]
    if people and who: pcs.append(P(who, dy=2 * math.sin(t * 0.9), rot=sick_head, pivot=(960, 560)))
    pcs += [P('desk'), P('phone', rot=4 * math.sin(t * 60) * phone, dy=-3 * abs(math.sin(t * 30)) * phone)]
    if thermo is not None:
        pcs += [P('thermo'), live_text(900, 510, '%.1f' % thermo, 76, (30, 30, 30) if thermo < 39 else (190, 20, 20))]
    a = arr(compose('desk', cam, pcs)); amb = lerp(0.18, 0.55, day)
    a = lightmul(a, [(960, 300, 800, lerp(0.35, 1.0, day)), (500, 350, 500, 0.4 * day)], cam, amb=amb)
    if day < 0.5: a = a * lerp3(NIGHT, (1, 1, 1), day * 2)
    if phone: glow(a, 930, 640, 40, (255, 200, 120), 0.3 * phone * (math.sin(t * 20) > 0), clamp(cam))
    return a


def eyesv(t, cam, name='wide', glass=0.0):
    a = arr(compose('eyes', cam, [P(name, dy=2 * math.sin(t * 0.7)), P('glass', alpha=glass)]))
    return lightmul(a, [(960, 500, 700, 1.0)], cam, amb=0.35)


def corrv(t, cam, dark=0.0, zed=None, zed_rot=0.0, lamp=0.0, extra=(), wob=0.0):
    """the white corridor; dark 1 = only the red lamp and the far light"""
    pcs = [P('lamp', alpha=float(zed != 'near'))]
    if zed == 'far': pcs.append(P('zed_far', rot=zed_rot, dx=4 * math.sin(t * 0.8)))
    pcs += list(extra)
    if zed == 'near': pcs.append(P('zed_near', rot=zed_rot, dx=6 * math.sin(t * 1.1)))
    a = arr(compose('corridor', cam, pcs)); c = clamp(cam)
    if dark:
        lit = lightmul(a, [(960, 520, 420, 1.0), (960, 320, 160, 0.8)], cam, amb=0.12) * np.array([0.8, 0.86, 0.95], np.float32)
        a = xfade(a, lit, dark)
    glow(a, 960, 318, 30, REDL, (0.3 + 0.5 * dark + lamp) * flick(t) * (0.15 if zed == 'near' else 1), c)
    if wob: a = wobble(a, t, wob)
    return a


WIN = (960, 380, 150)


def doorv(t, cam, fog=0.0, palm=0.0, fingers=0.0, smear=0.0, hot=0.0, shadow=None, note=0.0, zhand=0.0, dark=0.0, knock=0.0):
    pcs = [P('window'), P('plate')]
    if palm: pcs.append(P('palm', alpha=palm, s=lerp(0.9, 1.0, palm), pivot=(WIN[0], WIN[1])))
    if fingers: pcs.append(P('fingers', alpha=fingers, dy=lerp(40, 0, ease(fingers))))
    if smear: pcs.append(P('smear', alpha=smear))
    pcs.append(P('glass', alpha=0.7))
    if shadow is not None: pcs.append(P('shadow', dx=shadow))
    if note: pcs.append(P('note', dy=lerp(60, 0, ease(note)), alpha=float(note > 0)))
    if zhand: pcs.append(P('zhand', dx=lerp(200, 0, ease(zhand)), dy=lerp(100, 0, ease(zhand))))
    a = arr(compose('door', cam, pcs)); c = clamp(cam)
    if fog:
        glow(a, WIN[0] - 30, WIN[1] + 30, 60, (230, 236, 236), 0.5 * fog, c); glow(a, WIN[0] + 40, WIN[1] - 20, 50, (230, 236, 236), 0.4 * fog, c)
    if hot:
        glow(a, WIN[0], WIN[1], 90 + 200 * hot, WHITE_HOT, min(1.0, 0.9 * hot), c); glow(a, WIN[0], WIN[1], 600 * hot, (255, 220, 160), 0.35 * hot, c)
    if dark: a = xfade(a, lightmul(a, [(960, 420, 460, 1.0), (720, 1000, 240, 0.7)], cam, amb=0.1) * NIGHT, dark)
    return a


def reyesv(t, cam, sick=False, face=None, thermo=False):
    pcs = [P('sick' if sick else 'ok', dy=2 * math.sin(t * (2.2 if sick else 0.8)), dx=(1.5 * math.sin(t * 23) if sick else 0))]
    if face: pcs.append(P(face, dy=2 * math.sin(t * (2.2 if sick else 0.8))))
    if thermo: pcs.append(P('thermo'))
    a = arr(compose('reyes', cam, pcs)); a = lightmul(a, [(960, 380, 600, 1.0)], cam, amb=0.3)
    return a * (SICKG if sick else 1)


SCALE_X, SCALE_Y = (720, 960, 1200), 470


def filev(cam, pcs): return arr(compose('file', cam, pcs))


def pagev(t, cam, lit=(0, 0, 0), ring_k=0.0, bio_k=0.0, hl=(), extra=()):
    pcs = [P('page')] + [P('on_' + n, alpha=lit[i]) for i, n in enumerate(('safe', 'euclid', 'keter'))]
    if ring_k: pcs.append(P('ring', sx=max(0.01, ease(ring_k)), pivot=(SCALE_X[1] - 150, SCALE_Y)))
    if bio_k: pcs.append(P('ring_bio', sx=max(0.01, ease(bio_k)), pivot=(1120, 660)))
    for n, k in hl: pcs.append(P(n, alpha=0.35 * k))
    return filev(cam, pcs + list(extra))


SITE_RING = load('site')[4]['ring']


def sitev(t, cam, scorch=0.0, day=0.0, burn=0.0, lights=1.0):
    pcs = [P('building', alpha=1 - scorch), P('scorch', alpha=scorch)]
    a = arr(compose('site', cam, pcs)); c = clamp(cam)
    if day: a = xfade(a, np.clip(a * np.array([2.2, 2.1, 1.9], np.float32) + 30, 0, 255), day)
    for i, (x, y) in enumerate(SITE_RING):
        on = lights * (0.6 + 0.4 * (math.sin(t * 3 + i * 0.5) > 0))
        if on: glow(a, x, y, 7, REDL, 0.9 * on, c); glow(a, x, y, 26, REDL, 0.25 * on, c)
    if burn: glow(a, 960, 600, 120 + 500 * burn, WHITE_HOT, min(1, burn * 1.2), c); glow(a, 960, 600, 900 * burn, (255, 200, 140), 0.4 * burn, c)
    return a


def eyepiece(a, r=470):
    d = np.hypot(XX - 960, YY - 540); m = np.clip((r - d) / 30, 0, 1) * (1 - 0.35 * np.clip((d - r * 0.6) / (r * 0.4), 0, 1))
    return a * m[..., None]


def microv(t, cam, view=False, turned=0.0):
    if not view:
        a = arr(compose('micro', cam, [P('scope')])); a = lightmul(a, [(930, 500, 600, 1.0)], cam, amb=0.35); glow(a, 930, 580, 30, (160, 200, 255), 0.6, clamp(cam)); return a
    a = arr(compose('micro', cam, [P('prion', rot=2 * math.sin(t * 0.3)), P('turned', alpha=turned)], plate=False))
    return eyepiece(a)


sys.path.insert(0, os.path.join(HERE, '..', '..', 'planet', 'art'))
import planet as PL


def earth(x, y, r, t, spin=0.05, grey=0.0):
    def f(cv, cam):
        c = clamp(cam) if cam[2] >= 1 else cam; sx, sy = to_screen(x, y, c); d = max(8, int(r * 2 * c[2]))
        if d > 2600: return
        a = PL.planet_img(d, t * spin, t, day=1.0).astype(np.float32)
        if grey:
            lum = a[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
            a[..., :3] = xfade(a[..., :3], (lum[..., None] * np.array([0.9, 0.82, 0.8], np.float32)), grey)
        cv.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), (int(round(sx - d / 2)), int(round(sy - d / 2))))
    return fn(f)


def spacev(t, cam, r=330, speck=None, grey=0.0):
    pcs = [earth(960, 540, r, t, grey=grey)]
    if speck is not None:
        sx, sy = speck
        pcs.append(fn(lambda cv, cam: ImageDraw.Draw(cv).ellipse([v for v in (to_screen(sx, sy, clamp(cam))[0] - 6, to_screen(sx, sy, clamp(cam))[1] - 6,
                                                                               to_screen(sx, sy, clamp(cam))[0] + 6, to_screen(sx, sy, clamp(cam))[1] + 6)], fill=(170, 170, 160, 255))))
    a = arr(compose('space', cam, pcs)); glow(a, 960, 540, r * 1.2, (120, 180, 255), 0.18, clamp(cam))
    if speck is not None: glow(a, speck[0], speck[1], 14, (200, 200, 190), 0.5, clamp(cam))
    return a


def pillsv(t, cam, cage=0.0, dim=0.0):
    pcs = [P('tray'), P('lamp'), P('cage', alpha=cage)]
    a = arr(compose('pills', cam, pcs)) * (1 - 0.5 * dim) * (1 - 0.15 * dim * (math.sin(t * 13) > 0.6))
    glow(a, 960, 190, 60, (255, 230, 180), 0.5 * (1 - dim), clamp(cam))
    return a


TIMER = (720, 600, 1200, 760)


def rulev(t, cam, secs=None, red=False, blink=False):
    pcs = [P('text')]
    if secs is not None and not (blink and int(t * 2) % 2):
        pcs.append(live_text(960, 680, hms(secs), 110, (255, 50, 40) if red or secs >= 7.5 * 3600 else (255, 80, 60), FD))
    elif secs is None:
        pcs.append(live_text(960, 680, '--:--:--', 110, (120, 30, 26), FD))
    a = arr(compose('rule', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 300, 700, 1.0), (960, 680, 300, 0.6)], cam, amb=0.3)
    if secs is not None: glow(a, 960, 680, 200, (255, 40, 30), 0.18, c)
    return a


def radiov(t, cam, dead=0.0):
    def scr(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv); x0, y0 = to_screen(360, 250, c); x1, y1 = to_screen(1000, 560, c); r = np.random.default_rng(int(t * 24))
        if dead < 1:
            for q in range(40): yy = lerp(y0, y1, q / 40); d.line((x0, yy, x1, yy), fill=(60, 200, 90, int(200 * (1 - dead) * r.uniform(0.3, 1))), width=2)
        else:
            for q in range(500): xx, yy = r.uniform(x0, x1), r.uniform(y0, y1); v = int(r.uniform(60, 200)); d.point((xx, yy), fill=(v, v, v, 255))
        text(cv, c, 680, 405, 'NO SIGNAL' if dead >= 1 else 'LINK OK', 54, (230, 230, 220) if dead >= 1 else (90, 255, 120), FLU)
    a = arr(compose('radio', cam, [fn(scr), P('label'), P('cable')])); return lightmul(a, [(960, 450, 700, 1.0)], cam, amb=0.3)


def techv(t, cam, knock=0.0):
    a = arr(compose('tech', cam, [P('her', dy=1.5 * math.sin(t * 1.6) + 3 * knock)]))
    return lightmul(a, [(960, 300, 500, 0.8), (960, 880, 400, 0.5)], cam, amb=0.15) * NIGHT


def palmv(t, cam, scratch=0.0):
    a = arr(compose('palm', cam, [P('hand', dy=3 * math.sin(t * 1.2)), P('scratch', alpha=scratch, dy=3 * math.sin(t * 1.2))]))
    return lightmul(a, [(960, 600, 600, 1.0)], cam, amb=0.25)


def veinv(t, cam, thick=0.0, glowk=0.0):
    """inside a vein: red cells drift, then swell and slow down, thick as syrup"""
    cv = Image.new('RGBA', (W, H), (60, 10, 14, 255)); d = ImageDraw.Draw(cv); c = clamp(cam); r = np.random.default_rng(31)
    d.rectangle((0, 0, W, 160), fill=(120, 30, 36, 255)); d.rectangle((0, H - 160, W, H), fill=(120, 30, 36, 255))
    speed = lerp(260, 30, thick); size = lerp(1.0, 1.5, thick)
    for i in range(70):
        x0, y0, rr = r.uniform(0, 2400), r.uniform(190, 890), r.uniform(26, 44) * size
        x = (x0 + t * speed * r.uniform(0.7, 1.2)) % 2400 - 240; y = y0 + 12 * math.sin(t * 0.8 + i)
        sx, sy = to_screen(x, y, c); rz = rr * c[2]; col = lerp3((210, 40, 44), (120, 16, 26), thick)
        d.ellipse((sx - rz, sy - rz * 0.62, sx + rz, sy + rz * 0.62), fill=tuple(int(v) for v in col) + (255,))
        d.ellipse((sx - rz * 0.45, sy - rz * 0.22, sx + rz * 0.45, sy + rz * 0.22), fill=tuple(int(v * 0.7) for v in col) + (255,))
    a = arr(cv)
    if glowk: glow(a, 960, 540, 500, (120, 170, 255), 0.18 * glowk, c)
    return a


def gun_flash(a, t, times, cam):
    k = max([pulse(t, x, x + 0.06) for x in times] or [0])
    gx, gy = load('corridor')[4]['gun_tip']
    if k: glow(a, gx + 10, gy, 50, (255, 230, 160), 0.9 * k, clamp(cam)); glow(a, gx + 60, gy, 300, (255, 200, 120), 0.25 * k, clamp(cam))
    return k


# ================================================================ COLD OPEN (c0p1 1.2-6.7, c0p2 7.7-14.9, c0p3 15.9-31.7)
T_SCR = W_('scratch', 1)


def A01(t, u):                                                          # first frame: the glove and the vial; the fingertip splits
    a = tear_drip(glovev(t, mv((980, 480, 1.25), (940, 440, 1.6), u, 2.6), torn=t >= T_SCR + 0.15), t, T_SCR + 0.15, CAM0)
    return grade(a, t, shake=7 * pulse(t, T_SCR + 0.15, T_SCR + 0.35))


def A02(t, u):                                                          # three hours: the clock spins
    return grade(deskv(t, (1500, 230, 3.6), hours=9.0 + 3 * ease(ramp(t, 2.7, 3.6)), people=False), t)


def A03(t, u):                                                          # beg them to open the door: fog, a palm on the glass
    return grade(doorv(t, mv((960, 470, 1.4), (960, 400, 2.2), u, 3.6), fog=ramp(t, 4.0, 5.0), palm=ease(ramp(t, T('beg', 4) - 0.1, T('beg', 4) + 0.3))), t,
                 shake=4 * pulse(t, T('beg', 4) + 0.2, T('beg', 4) + 0.4))


def A04(t, u):                                                          # it infects everyone; it kills everyone: the two numbers
    cam = mv((960, 540, 1.0), (960, 540, 1.15), u, 5.1); cv = compose('file', cam, [P('page')]); c = clamp(cam)
    t1, t2 = T('infects', 7.7), T('kills', 10)
    stamp_on(cv, 'st_inf', t, t1, cam=c, pivot=(960, 430)); stamp_on(cv, 'st_let', t, t2, cam=c, pivot=(960, 660))
    return grade(arr(cv), t, shake=6 * max(pulse(t, t1, t1 + 0.2), pulse(t, t2, t2 + 0.2)))


def A05(t, u):                                                          # and then it makes them stand up again
    t0 = T('stand', 12.8)
    return grade(corrv(t, mv((960, 600, 2.0), (960, 560, 2.6), u, 3.1), dark=1.0, zed='far', zed_rot=lerp(-88, 0, ease(ramp(t, t0 - 0.2, t0 + 1.3)))), t)


def A06(t, u): return grade(pillsv(t, mv((960, 640, 1.6), (960, 680, 2.2), u, 3.2)), t)                          # there is a cure; the file says so


def A07(t, u):                                                          # why do they still have orders to burn the building
    return grade(doorv(t, mv((960, 420, 1.2), (960, 390, 1.7), u, 5.8), hot=ease(ramp(t, 20.5, 24.4)), dark=1.0), t, shake=3 * ramp(t, 22.0, 24.4))


def A08(t, u): return grade(sitev(t, mv((960, 560, 1.0), (960, 590, 1.35), u, 2.9)), t)                          # by the end of this file you will know


def A09(t, u):                                                          # this is SCP-008: the title stamp
    bg = corrv(t, (960, 560, 1.6), dark=1.0, zed='far') * 0.3; cv = img(bg).convert('RGBA'); t0 = T('this', 27.6) + 0.1
    stamp_on(cv, 'st_title', t, t0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 31.3, 31.72)), t, vig=0.9, shake=7 * pulse(t, t0, t0 + 0.3))


def CH1(t, u): return card(t, 1, 'THE SCRATCH', 31.72, 34.72)


# ================================================================ CHAPTER 1 (34.7-112.2)
def B01(t, u): return grade(deskv(t, mv((960, 520, 1.0), (960, 500, 1.15), u, 3.0), hours=8.9), t)                # follow one person


def B02(t, u):                                                          # nine in the morning, something gets through the glove: a scratch
    t0 = T('scratch', 41)
    a = tear_drip(glovev(t, mv((900, 460, 1.3), (940, 420, 1.7), u, 4.7), torn=t >= t0 + 0.1), t, t0 + 0.1, CAM0)
    return grade(a, t, shake=6 * pulse(t, t0 + 0.1, t0 + 0.3))


def B03(t, u):                                                          # a splash; a drop on the lip
    cv = blank(); words(cv, CAM0, [(T('splash', 42), 'A SPLASH.'), (T('drop', 43), 'A DROP ON THE LIP.')], t, size=130)
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x in (T('splash', 42), T('drop', 43))))


def B04(t, u):                                                          # blood, spit, sweat, anything wet
    ts = [(T('blood', 48), 'BLOOD.'), (T('spit', 49), 'SPIT.'), (T('sweat', 50), 'SWEAT.'), (T('anything', 50.5), 'ANYTHING WET.')]
    cv = img(glovev(t, (TEAR[0], TEAR[1], 3.0), torn=True) * 0.25).convert('RGBA'); words(cv, CAM0, ts, t, size=140, col=(220, 40, 36))
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x, _ in ts))


def B05(t, u): return grade(eyesv(t, mv((960, 560, 1.0), (960, 560, 1.25), u, 4.0), 'wide'), t)                   # through a cut, the eyes, the mouth
def B06(t, u): return grade(corrv(t, (960, 560, 1.0)), t)                                                         # not in the air, not in the water (locked off)
def B07(t, u): return grade(tear_drip(glovev(t, mv((TEAR[0], TEAR[1], 2.0), (TEAR[0], TEAR[1], 2.6), u, 3.2), torn=True), t, 61, CAM0), t)   # you have to be touched


def B08(t, u): return grade(pagev(t, path(t, [(65.4, (960, 300, 1.6)), (69.0, (960, 380, 1.6)), (74.2, (800, 740, 1.8))])), t)   # no odds: two numbers


def B09(t, u):                                                          # one hundred percent infectious; one hundred percent lethal
    cam = mv((960, 540, 1.05), (960, 540, 1.2), u, 7.2); cv = compose('file', cam, [P('page')]); c = clamp(cam); t1, t2 = 74.3, T('one', 76.4)
    stamp_on(cv, 'st_inf', t, t1, cam=c, pivot=(960, 430)); stamp_on(cv, 'st_let', t, t2, cam=c, pivot=(960, 660))
    return grade(arr(cv), t, shake=6 * max(pulse(t, t1, t1 + 0.2), pulse(t, t2, t2 + 0.2)))


def B10(t, u):                                                          # by noon, three hours at most, it starts
    h = 9.0 + 3.0 * ease(ramp(t, 81.5, 83.0))
    return grade(deskv(t, mv((1200, 380, 1.5), (1000, 420, 1.8), u, 4.6), who='worker_brow' if t > 83.6 else 'worker', hours=h), t)


def B11(t, u):                                                          # a fever; it feels like flu: the thermometer climbs
    return grade(deskv(t, mv((960, 510, 2.6), (940, 510, 3.0), u, 4.1), thermo=lerp(37.0, 39.8, ease(ramp(t, 86.0, 89.6))), people=False), t)


def B12(t, u): return grade(eyesv(t, mv((960, 560, 1.4), (960, 560, 1.1), u, 2.7), 'glassy'), t)                 # starts to forget things


def B13(t, u):                                                          # names; rooms; which door is theirs: the corridor swims
    a = corrv(t, mv((960, 560, 1.2), (960, 540, 1.6), u, 5.3), wob=lerp(2, 9, ramp(t, 92.8, 97.0))) * 0.55; cv = img(a).convert('RGBA')
    words(cv, CAM0, [(T('names', 92.8), 'NAMES.'), (T('rooms', 94), 'ROOMS.'), (T('which', 95), 'WHICH DOOR?')], t, size=130)
    return grade(arr(cv), t)


def B14(t, u):                                                          # twelve hours after the forgetting: a coma
    d = 1 - ease(ramp(t, 98.2, 101.5)); h = 12.0 + 12 * ease(ramp(t, 98.2, 101.5))
    return grade(deskv(t, mv((960, 520, 1.1), (960, 470, 1.4), u, 5.3), who='worker_sick', hours=h, day=d, sick_head=lerp(0, -38, ease(ramp(t, 100.5, 102.0)))), t)


def B15(t, u): return grade(pagev(t, mv((960, 640, 1.3), (960, 660, 1.6), u, 2.6), hl=[('hl_1', ramp(t, 104, 104.6))]), t)   # it does not call it a coma
def B16(t, u): return bigwords(t, T('death', 106), 'DEATH.', col=(220, 40, 36), size=170)                          # it calls it death


def B17(t, u):                                                          # and then, a few hours later, the body gets up
    t0 = T('gets', 110.5)
    a = deskv(t, mv((960, 470, 1.5), (960, 430, 2.2), u, 3.5), who='worker_sick', hours=3.5, day=0.0, sick_head=lerp(-38, 4, ease(ramp(t, t0 - 0.3, t0 + 0.4))))
    return grade(xfade(a, BLACK, ramp(t, 111.7, 112.19)), t, shake=4 * pulse(t, t0, t0 + 0.2))


def CH2(t, u): return card(t, 2, 'WHAT GETS UP', 112.19, 115.69)


# ================================================================ CHAPTER 2 (115.7-186.2)
def C01(t, u): return grade(corrv(t, mv((960, 560, 1.4), (960, 600, 2.2), u, 3.4), dark=1.0, zed='far'), t)                  # not the person


def C02(t, u):                                                          # parts rot away; the parts left keep working
    return grade(corrv(t, path(t, [(119.1, (1000, 560, 1.5)), (122.4, (1000, 380, 2.2)), (127.8, (980, 520, 1.3))]), dark=0.8, zed='near'), t)


def C03(t, u): return grade(veinv(t, mv((960, 540, 1.0), (960, 540, 1.1), u, 2.7), thick=ease(ramp(t, 127.8, 130.0))), t)   # the blood turns thick
def C04(t, u): return grade(veinv(t, mv((960, 540, 1.1), (900, 540, 1.4), u, 6.9), thick=1.0, glowk=ramp(t, 131, 133)), t)   # far more air


def C05(t, u):                                                          # gunshots hardly make it bleed
    ts = [T('gunshots', 138) + 0.1, T('gunshots', 138) + 0.6, T('bleed', 140) - 0.2]
    hit = max(ts[0] + 0.05, 0)
    a = corrv(t, hand_held(mv((800, 560, 1.15), (840, 560, 1.25), u, 5.1), t, 4), dark=0.7, zed='near', extra=[P('guard'), P('gun')] + ([P('hole')] if t > hit else []),
              zed_rot=-3 * pulse(t, hit, hit + 0.25))
    k = gun_flash(a, t, ts, (800, 560, 1.15)); return grade(a, t, shake=6 * k)


def C06(t, u):                                                          # stab it, cut it, shoot it: it keeps walking
    s = lerp(1.0, 1.3, ease(u / 4.3))
    return grade(corrv(t, hand_held((1000, 600, 1.3 * s), t, 5), dark=0.85, zed='near', zed_rot=2 * math.sin(t * 2.4)), t)


def C07(t, u):                                                          # its body slows down almost to nothing
    a = corrv(t, mv((960, 580, 2.4), (960, 600, 2.0), u, 5.8), dark=1.0, zed='far') * lerp(1.0, 0.55, ease(u / 5.8)); return grade(a, t)


def C08(t, u): return bigwords(t, T('more', 154), 'TEN YEARS. NO FOOD.', size=130, bg=corrv(t, (960, 600, 2.0), dark=1.0, zed='far') * 0.22)


def C09(t, u): return grade(corrv(t, path(t, [(157.9, (1000, 380, 1.6)), (160.0, (1000, 300, 3.2))]), dark=0.8, zed='near'), t)   # it cannot think


def C10(t, u):                                                          # stand, walk, grab, bite, crawl
    ts = [(T('stand', 162), 'STAND.'), (T('walk', 163), 'WALK.'), (T('grab', 164), 'GRAB.'), (T('bite', 165), 'BITE.'), (T('crawl', 166), 'CRAWL.')]
    a = corrv(t, mv((1000, 450, 1.8), (1000, 520, 1.3), u, 7.2), dark=0.9, zed='near') * 0.3; cv = img(a).convert('RGBA'); words(cv, CAM0, ts, t, size=150)
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x, _ in ts))


def C11(t, u):                                                          # the sights, the sounds, the smell of the living: a phone rings in an empty office
    ring = float(int((t - 169.5) / 0.8) % 2 == 0)
    return grade(deskv(t, mv((960, 600, 1.4), (930, 640, 2.2), u, 5.9), who=None, hours=2.2, day=0.0, phone=ring), t)


def C12(t, u):                                                          # when it reaches one: a grey hand closes on the handle
    return grade(doorv(t, mv((1180, 640, 1.6), (1220, 640, 2.0), u, 4.4), zhand=ease(ramp(t, 175.6, 177.6)), dark=1.0), t)


def C13(t, u):                                                          # only one way to stop it: a heavy blow to the head
    if t < T('heavy', 183.5): return bigwords(t, 179.9, 'ONE WAY TO STOP IT.', size=120)
    a = bigwords(t, T('heavy', 183.5), 'A HEAVY BLOW TO THE HEAD.', size=110, col=(220, 40, 36))
    return xfade(a, BLACK, ramp(t, 185.7, 186.21))


def CH3(t, u): return card(t, 3, 'THE CAGE', 186.21, 189.71)


# ================================================================ CHAPTER 3 (189.7-269.5)
def D01(t, u):                                                          # its object class is Euclid
    t0 = T('euclid', 190); k = ramp(t, t0, t0 + 0.25)
    return grade(pagev(t, mv((960, 400, 1.3), (960, 470, 1.8), u, 3.5), lit=(0, k, 0), ring_k=ramp(t, t0 + 0.3, t0 + 1.1)), t, shake=3 * pulse(t, t0, t0 + 0.2))


def D02(t, u):                                                          # a Class Five extreme biological hazard
    return grade(pagev(t, path(t, [(193.2, (960, 470, 1.8)), (194.6, (1250, 600, 2.6))]), lit=(0, 1, 0), ring_k=1, bio_k=ramp(t, T('five', 194), T('five', 194) + 1.0)), t)


def D03(t, u): return grade(sitev(t, mv((800, 560, 1.2), (1050, 580, 1.4), u, 7.2)), t)                              # G2 sites; nobody says where
def D04(t, u): return grade(rulev(t, path(t, [(206.1, (960, 760, 1.6)), (208.0, (960, 280, 1.6))]), secs=None), t)    # then come the rules


def rcard(t, i, t_in, t_burn, cam):
    """a rule card slides up, then BURN AND IRRADIATE comes down on it"""
    k = ease(ramp(t, t_in, t_in + 0.6)); cv = compose('file', cam, [P(f'card{i}', dy=lerp(700, 0, k))]); c = clamp(cam)
    stamp_on(cv, f'st_burn{i}', t, t_burn, cam=c, pivot=(960, 680)); return grade(arr(cv), t, shake=6 * pulse(t, t_burn, t_burn + 0.25))


def D05(t, u): return rcard(t, 0, 210.8, T('burned', 212.8), mv((960, 520, 1.25), (960, 560, 1.4), u, 5.5))          # breach
def D06(t, u): return rcard(t, 1, 216.3, T('burned', 218.7), mv((960, 560, 1.4), (960, 520, 1.25), u, 6.2))          # power
def D07(t, u): return rcard(t, 2, 222.5, T('burned', 228.2), mv((960, 520, 1.25), (960, 540, 1.5), u, 9.3))          # silence for eight hours
def D08(t, u): return rcard(t, 3, 231.9, T('answer', 235), mv((960, 540, 1.5), (960, 520, 1.25), u, 7.0))             # even a government


def D09(t, u): return grade(filev(mv((960, 540, 1.0), (960, 500, 1.3), u, 4.6), [P('blank')]), t)                    # the strangest line
def D10(t, u):
    k = ease(ramp(t, 243.4, 244.0)); return grade(filev(mv((960, 560, 1.2), (960, 560, 1.35), u, 5.2), [P('card_evac', dy=lerp(700, 0, k))]), t)   # no evacuation plan


def D11(t, u):                                                          # not a bad plan; no plan; on purpose
    cam = mv((960, 560, 1.35), (960, 600, 1.6), u, 5.9); cv = compose('file', cam, [P('card_evac')]); t0 = T('no', 250.3)
    stamp_on(cv, 'st_none', t, t0, cam=clamp(cam), pivot=(960, 600)); return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.25))


def D12(t, u):                                                          # the staff allowed to leave: waved back
    return grade(corrv(t, mv((960, 600, 1.2), (1000, 620, 1.4), u, 2.6), extra=[P('guard_stop'), P('staff', dx=lerp(0, 60, ease(ramp(t, 255.6, 256.6))))]), t)


def D13(t, u):                                                          # held in quarantine for four months: the calendar flips
    n = min(3, int(max(0, t - 257.4) / 0.7))
    pcs = [P(f'cal{i}', alpha=float(i >= n)) for i in (3, 2, 1, 0)]
    return grade(filev(mv((960, 540, 1.2), (960, 540, 1.35), u, 3.6), pcs), t, shake=2 * pulse(t, 257.4 + n * 0.7, 257.5 + n * 0.7))


def D14(t, u):                                                          # for the person in chapter one, nobody is coming
    return grade(deskv(t, mv((960, 500, 1.2), (960, 460, 1.6), u, 5.7), who='worker_sick', hours=4.0, day=0.0, sick_head=-38), t)


def D15(t, u):                                                          # designed to burn with them inside
    a = sitev(t, mv((960, 580, 1.2), (960, 600, 1.0), u, 3.2), burn=ease(ramp(t, 267.2, 269.3)))
    return grade(xfade(a, WHITE, ramp(t, 269.2, 269.54)), t, shake=4 * ramp(t, 267.5, 269.3))


def CH4(t, u): return card(t, 4, 'NOT FROM HERE', 269.54, 273.04)


# ================================================================ CHAPTER 4 (273.0-370.2)
def E01(t, u): return grade(microv(t, path(t, [(273.0, (960, 560, 1.0)), (277.0, (900, 420, 1.8))])), t)          # a prion


def E02(t, u):                                                          # a protein that folds itself wrong, and teaches the others
    return grade(microv(t, mv((960, 540, 1.0), (960, 540, 1.2), u, 8.5), view=True, turned=ease(ramp(t, T('teaches', 280), T('teaches', 280) + 3.0))), t)


def E03(t, u):                                                          # the research is secret: lines blacked out
    def bars(cv, cam):
        c = clamp(cam); d = ImageDraw.Draw(cv)
        for i in range(8):
            k = ease(ramp(t, 287.4 + i * 0.35, 287.8 + i * 0.35)); y = 420 + i * 60; x0, y0 = to_screen(600, y, c); x1, y1 = to_screen(600 + 720 * k, y + 34, c)
            if k: d.rectangle((x0, y0, x1, y1), fill=(14, 12, 12, 255))
    return grade(filev(mv((960, 560, 1.1), (960, 600, 1.3), u, 5.4), [P('blank'), fn(bars)]), t)


def E04(t, u):                                                          # it did not form on Earth: a grey speck drifts in
    k = ease(u / 5.6); return grade(spacev(t, mv((960, 540, 1.0), (900, 520, 1.25), u, 5.6), speck=(lerp(1800, 1330, k), lerp(140, 330, k))), t)


def E05(t, u): return grade(spacev(t, mv((960, 540, 1.25), (960, 540, 1.6), u, 9.0), grey=ease(ramp(t, 299.5, 305.5)) * 0.85), t)   # would have taken over


def E06(t, u): return grade(filev(mv((960, 500, 1.0), (960, 470, 1.35), u, 12.2), [P('deal')]), t)                  # 1959, the Soviet Union


def E07(t, u):                                                          # the deal ended; the Russian supply: unknown
    t0 = T('unknown', 324); cam = mv((960, 470, 1.35), (960, 520, 1.15), u, 8.6); cv = compose('file', cam, [P('deal')])
    stamp_on(cv, 'st_unknown', t, t0, cam=clamp(cam), pivot=(960, 520)); return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.25))


def E08(t, u): return grade(glovev(t, mv((1450, 680, 1.6), (1500, 700, 2.4), u, 5.1), hand=0.0, dim=0.4), t)        # samples nobody is watching


def E09(t, u):                                                          # at the very bottom of the file, one addendum
    k = ease(ramp(t, 333.0, 333.8)); return grade(filev(mv((960, 560, 1.0), (960, 400, 1.3), u, 8.3), [P('addendum', dy=lerp(700, 0, k))]), t)


def E10(t, u):                                                          # SCP-500 has been found to cure SCP-008 completely
    return grade(filev(mv((960, 480, 1.4), (960, 500, 1.7), u, 10.5), [P('addendum'), P('hl_ad', alpha=0.35 * ease(ramp(t, 342.0, 346.0)))]), t)


def E11(t, u): return grade(pillsv(t, mv((960, 700, 2.0), (960, 720, 2.6), u, 4.5)), t)                            # even late; even advanced
def E12(t, u): return grade(pillsv(t, mv((960, 600, 1.4), (960, 560, 1.0), u, 2.8)), t)                            # so there is a cure
def E13(t, u): return grade(sitev(t, mv((960, 600, 1.4), (960, 580, 1.15), u, 7.2)), t)                            # why burn the building


def E14(t, u):
    a = filev(mv((960, 540, 1.05), (960, 560, 1.25), u, 4.0), [P('blank')]); return grade(xfade(a, BLACK, ramp(t, 369.7, 370.15)), t)   # so we will


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 370.15, 373.65)


# ================================================================ CHAPTER 5 (373.7-410.3)
def F01(t, u):                                                          # this is not in the file
    t0 = T('not', 374) + 0.2; cv = compose('file', (960, 540, 1.05), [P('blank')])
    stamp_on(cv, 'st_notfile', t, t0, pivot=(960, 600)); return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.3))


def F02(t, u): return grade(corrv(t, mv((960, 560, 1.0), (960, 520, 1.5), u, 5.4)), t)                            # our story: the white corridor, quiet
def F03(t, u): return grade(pillsv(t, mv((960, 640, 2.2), (960, 560, 1.0), u, 6.5), cage=ease(ramp(t, T('behind', 386), T('behind', 386) + 0.5))), t)  # behind its own locks
def F04(t, u): return grade(pillsv(t, mv((960, 560, 1.0), (1000, 600, 1.2), u, 3.9), cage=1.0, dim=0.3), t)       # if someone asks in time


def F05(t, u):                                                          # someone has to say out loud: I was touched
    a = glovev(t, mv((TEAR[0], TEAR[1], 1.8), (TEAR[0], TEAR[1], 2.4), u, 6.8), torn=True); cv = img(a * lerp(1, 0.4, ramp(t, 396.8, 397.3))).convert('RGBA')
    text(cv, CAM0, 960, 540, 'I was touched.', 110, (240, 236, 226), FH, alpha=ramp(t, T('i', 396.9), T('i', 396.9) + 0.3))
    return grade(arr(cv), t)


def F06(t, u): return grade(labv(t, mv((960, 500, 1.0), (960, 440, 1.2), u, 5.1)), t)                             # Reyes: eleven years
def F07(t, u): return grade(reyesv(t, mv((960, 420, 1.2), (960, 400, 1.5), u, 3.6)), t)                           # careful; good at it


def F08(t, u):                                                          # one night, he tore his glove
    t0 = T('tore', 409); a = tear_drip(glovev(t, mv((960, 460, 1.4), (940, 430, 1.7), u, 1.7), torn=t >= t0 + 0.1), t, t0 + 0.1, CAM0)
    return grade(xfade(a, BLACK, ramp(t, 409.9, 410.32)), t, shake=6 * pulse(t, t0 + 0.1, t0 + 0.3))


def CH6(t, u): return card(t, 6, 'I FEEL FINE', 410.32, 413.82)


# ================================================================ CHAPTER 6 (413.8-459.1)
def G01(t, u): return grade(eyesv(t, mv((960, 560, 1.15), (960, 560, 1.4), u, 2.1), 'wide', glass=0.35), t)        # only one person saw it
def G02(t, u): return grade(labv(t, mv((700, 640, 1.4), (760, 600, 1.2), u, 2.5), torn=True), t)                   # the technician next to him
def G03(t, u): return grade(doorv(t, mv((960, 520, 1.0), (960, 420, 1.6), u, 8.0), dark=0.6), t)                   # isolation: four months, maybe forever


def G04(t, u): return grade(reyesv(t, mv((960, 420, 1.5), (960, 410, 1.8), u, 4.8), face='smile'), t)              # REYES: I feel fine
def G05(t, u): return grade(labv(t, mv((800, 600, 1.2), (900, 560, 1.3), u, 3.9), torn=True, clip_dy=lerp(0, 140, ease(ramp(t, 433.2, 434.0)))), t)   # she didn't
def G06(t, u): return grade(reyesv(t, mv((1100, 520, 1.3), (1100, 540, 1.5), u, 3.5), sick=True, face='frown', thermo=True), t)   # burning up
def G07(t, u): return grade(doorv(t, mv((960, 900, 2.0), (960, 960, 2.6), u, 4.4), note=ramp(t, 439.0, 440.2), dark=0.5), t)   # could not remember his floor


def G08(t, u):                                                          # he stopped answering; back and forth
    sh = None
    if t > 446.3: sh = lerp(-260, 480, 0.5 + 0.5 * math.sin((t - 446.3) * 1.6 - 1.57))
    return grade(doorv(t, path(t, [(443.1, (960, 540, 1.0)), (446.0, (960, 900, 2.2))]), shadow=sh if sh is not None else -900, dark=1.0), t)


def G09(t, u):
    a = rulev(t, mv((960, 360, 1.4), (960, 520, 1.25), u, 6.7), secs=None); return grade(xfade(a, BLACK, ramp(t, 458.7, 459.1)), t)   # she knew the rule


def CH7(t, u): return card(t, 7, 'EIGHT HOURS', 459.1, 462.6)


# ================================================================ CHAPTER 7 (462.6-509.6)
T_DEAD = W_('dead', 463)
T_CLOCK = W_('clock', 471)


def H01(t, u): return grade(radiov(t, path(t, [(462.6, (960, 450, 1.2)), (466.0, (960, 450, 1.2)), (467.5, (1560, 960, 2.4))]), dead=float(t > T_DEAD)), t)   # the radio went dead


def H02(t, u):                                                          # a clock started counting to eight hours
    secs = max(0.0, (t - T_CLOCK)) * 1.0 if t > T_CLOCK else 0.0
    return grade(rulev(t, mv((960, 600, 1.5), (960, 680, 2.4), u, 8.6), secs=secs), t)


def H03(t, u): return grade(pillsv(t, mv((960, 620, 1.3), (960, 640, 1.6), u, 2.8), cage=1.0, dim=0.6), t)          # she could have reached the pills
def H04(t, u): return grade(glovev(t, mv((TEAR[0], TEAR[1], 2.0), (TEAR[0], TEAR[1], 1.5), u, 6.4), torn=True, dim=0.3), t)   # one torn glove, one honest sentence
def H05(t, u): return grade(techv(t, mv((960, 600, 1.0), (960, 640, 1.3), u, 3.4)), t)                             # nobody left to ask


def H06(t, u):                                                          # at seven hours and fifty-nine minutes
    secs = 7 * 3600 + 59 * 60 + (t - 490.2) * 1.0
    return grade(rulev(t, mv((960, 680, 2.6), (960, 680, 3.0), u, 3.8), secs=secs), t)


KNOCKS = (496.25, 496.95, 497.65)


def H07(t, u):                                                          # something knocked on her door. Slowly.
    k = max(pulse(t, x, x + 0.08) for x in KNOCKS)
    return grade(techv(t, mv((960, 560, 1.3), (960, 600, 1.6), u, 4.5), knock=k), t, shake=7 * k)


def H08(t, u):                                                          # REYES: I feel fine, through the round window
    return grade(doorv(t, mv((960, 380, 2.4), (960, 400, 2.8), u, 5.1), fingers=ease(ramp(t, 498.4, 499.4)), smear=ramp(t, 500.6, 502.0), dark=1.0, fog=0.4), t)


def H09(t, u):                                                          # she looked down at her hand: a scratch
    return grade(palmv(t, mv((960, 600, 1.0), (960, 600, 1.4), u, 5.9), scratch=ease(ramp(t, T('scratch', 506), T('scratch', 506) + 0.8))), t)


def X01(t, u):                                                          # the timer flips: 08:00:00. Everything goes white.
    t0 = 510.6; secs = 8 * 3600 - 1 + (1 if t >= t0 else 0)
    a = rulev(t, (960, 680, 3.0), secs=secs, red=True)
    return grade(xfade(a, WHITE, ease(ramp(t, t0 + 0.4, t0 + 1.0))), t, shake=8 * pulse(t, t0, t0 + 0.3))


# ================================================================ END (c8p1 513.1-535.1)
def I01(t, u):                                                          # morning; a scorch mark where the building was
    a = sitev(t, mv((960, 600, 1.1), (960, 620, 1.35), u, 5.3), scorch=1.0, day=0.75, lights=0.0)
    return grade(xfade(WHITE, a, ease(ramp(t, 512.0, 514.0))), t)


def I02(t, u): return grade(pillsv(t, mv((960, 600, 1.2), (960, 640, 1.5), u, 2.9), cage=1.0, dim=0.2), t)          # the cure was never the problem
def I03(t, u): return grade(rulev(t, (960, 680, 2.6), secs=8 * 3600, red=True, blink=True), t)                       # the silence was


def I04(t, u):                                                          # it does not need to break out of its cage: CLOSED
    t0 = T('break', 524) + 0.6; cam = mv((960, 540, 1.05), (960, 560, 1.2), u, 7.3); cv = compose('file', cam, [P('page')])
    stamp_on(cv, 'st_closed', t, t0, cam=clamp(cam), pivot=(960, 560)); return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.25))


def I05(t, u):                                                          # one person to say: I feel fine
    a = reyesv(t, mv((960, 420, 1.2), (960, 420, 2.0), u, 4.9), face='smile'); return grade(xfade(a, BLACK, ramp(t, 534.6, 535.07)), t)


RULE_T = 535.6


def RULE(t, u):
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 008', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER KEEP THE SECRET.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def TAIL(t, u):                                                         # the end screen: a dark file page, the corners empty, the rule small at the bottom
    a = filev(mv((960, 600, 1.0), (960, 620, 1.08), u, 16), [P('blank')]) * 0.3; cv = img(a).convert('RGBA'); k = ease(ramp(t, 540.0, 541.0))
    text(cv, CAM0, 960, lerp(480, 930, k), 'RULE 008', lerp(120, 44, k), (220, 36, 36), FI)
    text(cv, CAM0, 960, lerp(610, 980, k), 'NEVER KEEP THE SECRET.', lerp(60, 28, k), (236, 230, 216), FI)
    return grade(arr(cv), t, vig=0.9)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (2.55, 'A02'), (4.1, 'A03'), (7.6, 'A04'), (12.7, 'A05'), (15.8, 'A06'), (19.0, 'A07'), (24.8, 'A08'), (27.7, 'A09'), (31.72, 'CH1'),
         (34.72, 'B01'), (37.7, 'B02'), (42.4, 'B03'), (46.3, 'B04'), (53.9, 'B05'), (57.9, 'B06'), (62.2, 'B07'), (65.4, 'B08'), (74.2, 'B09'),
         (81.4, 'B10'), (86.0, 'B11'), (90.1, 'B12'), (92.8, 'B13'), (98.1, 'B14'), (103.4, 'B15'), (106.0, 'B16'), (108.6, 'B17'), (112.19, 'CH2'),
         (115.69, 'C01'), (119.1, 'C02'), (127.7, 'C03'), (130.4, 'C04'), (137.3, 'C05'), (142.4, 'C06'), (146.7, 'C07'), (152.5, 'C08'), (157.9, 'C09'),
         (162.3, 'C10'), (169.5, 'C11'), (175.4, 'C12'), (179.8, 'C13'), (186.21, 'CH3'),
         (189.71, 'D01'), (193.2, 'D02'), (198.9, 'D03'), (206.1, 'D04'), (210.7, 'D05'), (216.2, 'D06'), (222.4, 'D07'), (231.7, 'D08'), (238.7, 'D09'),
         (243.3, 'D10'), (248.5, 'D11'), (254.4, 'D12'), (257.0, 'D13'), (260.6, 'D14'), (266.3, 'D15'), (269.54, 'CH4'),
         (273.04, 'E01'), (278.3, 'E02'), (286.8, 'E03'), (292.2, 'E04'), (297.8, 'E05'), (306.8, 'E06'), (319.0, 'E07'), (327.6, 'E08'), (332.7, 'E09'),
         (341.0, 'E10'), (351.5, 'E11'), (356.0, 'E12'), (358.8, 'E13'), (366.0, 'E14'), (370.15, 'CH5'),
         (373.65, 'F01'), (377.3, 'F02'), (382.7, 'F03'), (389.2, 'F04'), (393.1, 'F05'), (399.9, 'F06'), (405.0, 'F07'), (408.6, 'F08'), (410.32, 'CH6'),
         (413.82, 'G01'), (415.9, 'G02'), (418.4, 'G03'), (426.4, 'G04'), (431.2, 'G05'), (435.1, 'G06'), (438.6, 'G07'), (443.1, 'G08'), (452.4, 'G09'), (459.1, 'CH7'),
         (462.6, 'H01'), (469.0, 'H02'), (477.6, 'H03'), (480.4, 'H04'), (486.8, 'H05'), (490.2, 'H06'), (494.0, 'H07'), (498.4, 'H08'), (503.6, 'H09'), (509.58, 'X01'),
         (513.08 - 1.1, 'I01'), (518.4, 'I02'), (521.3, 'I03'), (522.9, 'I04'), (530.2, 'I05'), (535.07, 'BLK'), (535.5, 'RULE'), (540.0, 'TAIL')]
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
