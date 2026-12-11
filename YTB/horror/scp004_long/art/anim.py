"""The paper animator for SCP-004 THE 12 RUSTY KEYS AND THE DOOR (long-form, 16:9, 1920x1080). Pieces from sets.py.
Engine from episodes 2 and 3 (compose, draw, glow, grade, text). Shots follow ../shotlist.txt; times come from the narration
(../voice/layout_en.json, words_en.json). Never the same move twice in a row; the black always breathes, tags swing, torches wander.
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


def st(n): return LAY[n]['start']
def en(n): return LAY[n]['end']
def W_(w, after=0.0):
    """time of the first word starting with w, after a given time"""
    return next(x[1] for x in WORDS if x[0].lower().strip('.,:;?!"').startswith(w.lower()) and x[1] >= after)


def step(t, fps=12): return math.floor(t * fps) / fps
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def ramp(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)
def lerp3(c0, c1, x): return tuple(lerp(a, b, x) for a, b in zip(c0, c1))
def wob(t, f=0.7, a=1.0, ph=0.0): return a * math.sin(t * f * 2 * math.pi + ph)
def pulse(t, a, b): return ramp(t, a, b) * (1 - ramp(t, b, b + (b - a)))


def path(t, keys):
    """camera through key frames [(time, (x, y, zoom)), ...], eased between each pair"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t <= t1: return lerp3(c0, c1, ease(ramp(t, t0, t1)))
    return keys[-1][1]


def hand_held(cam, t, a=7.0):
    """a camera held by hand: slow drift and small jitter (world px, divided by zoom)"""
    cx, cy, z = cam
    dx = a * (math.sin(t * 1.3) + 0.5 * math.sin(t * 3.7 + 1) + 0.25 * math.sin(t * 9.1)) / z
    dy = a * (math.sin(t * 1.1 + 2) + 0.5 * math.sin(t * 4.3) + 0.25 * math.sin(t * 8.3 + 1)) / z
    return (cx + dx, cy + dy, z)


# ---------------------------------------------------------------- pieces and camera
_SETS = {}


def load(name):
    if name not in _SETS:
        d = os.path.join(SP, name); meta = json.load(open(os.path.join(d, 'meta.json')))
        pcs = {k: (Image.open(os.path.join(d, k + '.png')).convert('RGBA'), tuple(v)) for k, v in meta['pieces'].items()}
        _SETS[name] = (Image.open(os.path.join(d, 'plate.jpg')).convert('RGBA'), pcs, meta.get('pivots', {}), meta.get('depth', {}))
    return _SETS[name]


def P(name, dx=0.0, dy=0.0, s=1.0, sx=None, sy=None, rot=0.0, pivot=None, alpha=1.0, set_=None, depth=None, blur=0):
    return dict(name=name, dx=dx, dy=dy, sx=s if sx is None else sx, sy=s if sy is None else sy, rot=rot, pivot=pivot, alpha=alpha, set=set_,
                depth=depth, blur=blur)


def clamp(cam):
    cx, cy, z = cam; z = max(z, 1.0); hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), W - hw), min(max(cy, hh), H - hh), z)


def draw(canvas, img, off, p, cam):
    """draw a 2x sprite (img at 2x offset off) with piece transform p through camera cam (world centre x, y, zoom)"""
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


def compose(setname, cam, pieces, plate=True, bg=(0, 0, 0), free=False, plate_p=None, canvas=None):
    """the set's plate and pieces through the camera. Pieces with depth > 1 sit nearer the lens: they slide further
    when the camera moves (parallax). free: allow zoom < 1"""
    pl, pcs, piv, dep = load(setname); cam = cam if free else clamp(cam)
    cv = canvas or Image.new('RGBA', (W, H), bg + (255,))
    if plate: draw(cv, pl, (0, 0), plate_p or P('plate'), cam)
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
    """the Shorts' finish: a little sepia, tint, contrast, vignette, grain that changes 12 times a second"""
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
    """text at world (x, y), scaled by the camera"""
    if alpha <= 0 or not s: return
    sx, sy = to_screen(x, y, cam); f = ImageFont.truetype(font, max(6, int(size * cam[2])))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((sx, sy), s, font=f, fill=tuple(fill) + (int(255 * alpha),), anchor=anchor)
    if rot: lay = lay.rotate(rot, Image.BICUBIC, center=(sx, sy))
    cv.alpha_composite(lay)


def xfade(a0, a1, k): return a0 * (1 - k) + a1 * k


BLACK = np.zeros((H, W, 3), np.float32) + 3
WHITE = np.zeros((H, W, 3), np.float32) + 250
CAM0 = (960, 540, 1.0)


def blank(): return Image.new('RGBA', (W, H), (4, 4, 4, 255))


def slam(t, t0, dur=0.2):
    """0 before t0, 1 after t0 + dur (a stamp coming down)"""
    return ramp(t, t0, t0 + dur)


def stamp_on(cv, name, t, t0, pivot=(960, 540), cam=CAM0, s1=1.0):
    k = slam(t, t0)
    if k <= 0: return 0.0
    im, off = load('file')[1][name]
    draw(cv, im, off, P(name, s=lerp(1.6, 1.0, k) * s1, alpha=k, pivot=pivot), cam)
    return k



def hms(sec): sec = int(sec); return '%02d:%02d:%02d' % (sec // 3600, (sec // 60) % 60, sec % 60)


def words(cv, cam, items, t, size=150, y=540, col=(236, 230, 216)):
    """big words that slam in on their times: [(t0, word)], last one stays"""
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
    """the image bends like heat over a road (the voice in their heads)"""
    out = a.copy()
    for y0 in range(0, H, 12):
        dx = int(amp * math.sin(y0 * 0.03 + t * 6)); out[y0:y0 + 12] = np.roll(a[y0:y0 + 12], dx, 1)
    return out


# ---------------------------------------------------------------- shared helpers for SCP-004
DX0, DX1, DT = 798.8, 1121.2, 280.0                                     # the barn door in 'door': hinge, right edge, top
DOOR_C = (960, 590)
FDX0 = 850.8                                                            # the door's hinge in 'factory'
KX = [260 + i * 290 for i in range(6)]; KY = [250, 650]
def kpos(n): return (KX[(n - 1) % 6], KY[(n - 1) // 6])
def ktag(n): x, y = kpos(n); return (x - 182, y - 65)
LAMPS = [(260, 300), (640, 260), (960, 240), (1280, 260), (1660, 300)]
NIGHT = np.array([0.55, 0.6, 0.78], np.float32); DAY = np.array([1.04, 1.0, 0.94], np.float32)
WARM = (255, 220, 160)
TAIL = 8.0
RX = (760, 860, 1080, 1180)                                             # the researchers' x in room7


def lightmul(a, lights, cam, amb=0.04):
    """multiply the frame by light: ambient plus soft pools [(x, y, r, k)] in world px"""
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


def doorv(t, cam, open_=0.0, warp=0.0, day=False, extra=(), lamp=1.0):
    """outside the factory: the barn door on its hinge, the black behind it breathing"""
    pcs = [P('gap')]
    if warp > 0: pcs.append(P('warp', alpha=min(1, warp), s=1 + 0.04 * math.sin(t * 1.3), rot=1.5 * math.sin(t * 0.7), pivot=DOOR_C))
    pcs.append(P('door', sx=max(0.07, 1 - 0.9 * ease(open_)), pivot=(DX0, 590)))
    pcs += [p for p in extra if p]
    a = arr(compose('door', cam, pcs)); c = clamp(cam)
    if day: a *= DAY
    else:
        a *= NIGHT; glow(a, 960, 240, 260, WARM, 0.3 * lamp * (0.94 + 0.06 * math.sin(t * 7) * math.sin(t * 3.1)), c)
    if open_ > 0: glow(a, *DOOR_C, 110, (110, 70, 160), 0.1 * open_ * (0.5 + 0.5 * math.sin(t * 0.9)), c)
    return a


def scraps(t, t0, t1):
    """paper scraps pulled into the door between t0 and t1"""
    out = []
    for i in range(10):
        x, y = 300 + (i * 157) % 1400, 300 + (i * 211) % 560; k = ease(ramp(t, t0 + i * 0.08, t1 - 0.3 + i * 0.03))
        if k >= 1: continue
        out.append(P(f'scrap_{i}', dx=(960 - x) * k + 8 * math.sin(t * 9 + i), dy=(590 - y) * k, s=1 - 0.8 * k, rot=k * 300 + i * 30, pivot=(x, y)))
    return out


def bits(t, t0, gone):
    """the paper man pulled into pieces from t0; the pieces vanish by gone"""
    out = []; dirs = [(0, -260), (40, 300), (-320, -40), (320, 20), (-60, 280)]
    for j, (ddx, ddy) in enumerate(dirs):
        k = ease(ramp(t, t0, t0 + 0.9)); a = 1 - ramp(t, gone - 0.6 + j * 0.1, gone + j * 0.1)
        out.append(P(f'bit_{j}', dx=ddx * k + (j - 2) * 4 * math.sin(t * 30) * k, dy=ddy * k, rot=k * (60 if j % 2 else -70), s=1 - 0.4 * k, alpha=a))
    return out


def factv(t, cam, extra=(), open_=0.0, shafts=0.14, dark=0.0):
    pcs = [P('gap'), P('door', sx=max(0.07, 1 - 0.9 * ease(open_)), pivot=(FDX0, 510)), P('shafts', alpha=shafts * (0.85 + 0.15 * math.sin(t * 0.5)))]
    pcs += [p for p in extra if p]
    a = arr(compose('factory', cam, pcs)); c = clamp(cam)
    if open_ > 0: glow(a, 960, 510, 70, (110, 70, 160), 0.1 * open_, c)
    return a * (1 - dark)


def keysv(t, cam, dim=0.0, spot=7, box=0.0, lit=(), glint=None, swing=1.0, extra=()):
    """the twelve keys on their tags; tags sway; dim darkens all but one; lit: tags that light up"""
    pcs = [P(f'key_{n}', rot=swing * 0.8 * math.sin(t * 1.1 + n * 0.7), pivot=kpos(n)) for n in range(1, 13)]
    if box > 0: pcs.append(P('boxrim', alpha=box))
    pcs += list(extra)
    a = arr(compose('keys', cam, pcs)); c = clamp(cam)
    for n in lit: glow(a, *ktag(n), 60, WARM, 0.35, c)
    if dim > 0:
        x, y = kpos(spot); a = lightmul(a, [(x - 60, y + 40, 210, dim)], cam, amb=1 - dim)
    if glint:
        x, y = kpos(7); cv = img(a).convert('RGBA')
        put_piece(cv, 'keys', 'x_glint', cam, dx=x - 980, dy=y - 560, s=0.4 + 1.2 * glint, rot=40 * glint, pivot=(960, 540)); a = arr(cv)
        glow(a, x - 20, y - 20, 40, (255, 250, 230), 0.6 * glint, c)
    return a


def lampk(t, i, base=1.0):
    return base * (0.95 + 0.05 * math.sin(t * 11 + i * 2) * math.sin(t * 3.7 + i))


def roomv(t, cam, lamps=None, island=True, frame=0.0, res=(), torches=(), staff=(), shapes=(), big=0.0, desk_=False, amb=0.03, extra=()):
    """the key 7 room. lamps: five light levels (Site-62); frame: the door frame's light; torches: [(x, y, r, k)];
    shapes: [(i, alpha)], drawn over the dark with their faint green edges; big: the one too big"""
    lamps = [1.0] * 5 if lamps is None else lamps
    pcs = []
    if frame > 0: pcs.append(P('frame', alpha=min(1, frame * 1.5)))
    if island:
        pcs += [P('floor'), P('shelves'), P('hazcrates'), P('servers'), P('leds', alpha=0.5 + 0.5 * (math.sin(t * 5) > 0))]
        pcs += [P(f'lamp_{i}') for i in range(5)]
    for i in staff: pcs.append(P(f'staff_{i}') if isinstance(i, int) else i)
    if desk_: pcs.append(P('desk'))
    pcs += list(res) + list(extra)
    a = arr(compose('room7', cam, pcs)); c = clamp(cam)
    lights = []
    if island: lights += [(x, y + 380, 430, 0.85 * lampk(t, i, lamps[i])) for i, (x, y) in enumerate(LAMPS)]
    if frame > 0: lights.append((960, 640, 260, frame))
    lights += list(torches)
    a = lightmul(a, lights, cam, amb)
    if island:
        for i, (x, y) in enumerate(LAMPS):
            if lamps[i] > 0: glow(a, x, y + 16, 34, WARM, 0.55 * lampk(t, i, lamps[i]), c)
    if frame > 0: glow(a, 960, 585, 90, WARM, 0.3 * frame, c)
    for (x, y, r, k) in torches: glow(a, x, y, r * 0.35, WARM, 0.25 * k, c)
    sp = [P(f'shape_{i}', alpha=al, dx=3 * math.sin(t * 0.6 + i), dy=2 * math.sin(t * 0.4 + i * 2)) for i, al in shapes if al > 0]
    if big > 0: sp.append(P('big', alpha=big, s=1 + 0.015 * math.sin(t * 0.5), pivot=(960, 540)))
    if sp: a = arr(compose('room7', cam, sp, plate=False, canvas=img(a).convert('RGBA')))
    return a


def facev(t, name, cam, tint=None, shake=0.0):
    a = arr(compose('faces', cam, [P(name, dx=shake * math.sin(t * 37), dy=shake * math.sin(t * 29))]))
    if tint is not None: a *= np.array(tint, np.float32)
    return a


def desk(cam, pcs): return arr(compose('file', cam, pcs))


def cal(t, cam, month, day, year, flip=0.0):
    cv = compose('file', cam, [P('cal', dy=-12 * flip, s=1 - 0.02 * flip)])
    text(cv, cam, 960, 266, month, 70, (250, 240, 230), FI)
    text(cv, cam, 960, 560, day, 300, (40, 36, 34), FI)
    text(cv, cam, 960, 780, year, 52, (90, 86, 82), FCB)
    return arr(cv)


def caption(a, t, s, t0, t1=None, y=990, size=40):
    """a typewriter caption over a frame (place and date)"""
    k = ramp(t, t0, t0 + 0.3) * (1 - (ramp(t, t1 - 0.3, t1) if t1 else 0))
    if k <= 0: return a
    cv = img(a).convert('RGBA'); n = int(len(s) * ramp(t, t0, t0 + 0.04 * len(s)) + 0.999)
    text(cv, CAM0, 960, y, s[:n], size, (236, 230, 216), FCB, alpha=k)
    return arr(cv)


def pins(cv, cam, items, t=None):
    """map pins: [(i, x, y, t0 or None)] drop in on t0"""
    for i, x, y, t0 in items:
        k = 1.0 if t0 is None else slam(t, t0, 0.15)
        if k: put_piece(cv, 'file', f'pin_{i % 3}', cam, dx=x - 960, dy=y - 540, s=lerp(1.6, 1.0, k), alpha=k, pivot=(960, 540))


# ================================================================ COLD OPEN  (c0p1 2.5-35.3)
def A01(t, u):                                                          # black; a rusty key slides into the keyhole and turns
    k_in = ease(ramp(t, 0.4, 1.3)); turn = ease(ramp(t, 1.5, 2.0))
    cam = (900, 500, lerp(1.6, 1.75, u / 2.4))
    a = arr(compose('lock', cam, [P('key', s=lerp(1.25, 1.0, k_in), alpha=k_in, sx=lerp(0.28, 1.0, turn) * lerp(1.25, 1.0, k_in))]))
    a = lightmul(a, [(900, 480, 230, 1.0)], cam, amb=0.05)
    return grade(xfade(BLACK, a, ramp(t, 0.2, 1.0)), t, vig=0.95, shake=3 * pulse(t, 1.95, 2.05))


def A02(t, u):                                                          # a door in an abandoned factory
    cam = lerp3((960, 600, 2.0), (960, 560, 1.0), ease(u / 3.4))
    return grade(doorv(t, cam), t)


def A03(t, u):                                                          # an old wooden barn door; nothing special
    cam = path(t, [(5.8, (900, 560, 1.4)), (8.0, (1000, 520, 2.0)), (9.6, (1060, 590, 2.6))])
    return grade(doorv(t, cam), t)


def A04(t, u):                                                          # twelve keys for it
    cam = lerp3((500, 300, 2.2), (1500, 360, 2.2), ease(u / 2.4))
    return grade(keysv(t, cam), t)


def A05(t, u):                                                          # every one of them fits: key after key in the lock
    i = int(u / 0.4); kk = (u % 0.4) / 0.4; cam = (900, 500, 1.7 + 0.02 * i)
    a = arr(compose('lock', cam, [P('key', s=lerp(1.15, 1.0, ease(kk * 2)), sx=lerp(0.3, 1.0, ease(ramp(kk, 0.5, 0.9))))]))
    a = lightmul(a, [(900, 480, 260, 1.0)], cam, amb=0.08)
    return grade(a, t, shake=2 * (kk > 0.85))


def A06(t, u):                                                          # ten of them will tear you apart: the door swings open, scraps sucked in
    op = ease(ramp(t, 15.5, 16.4)); cam = hand_held(lerp3((960, 580, 1.15), (960, 590, 1.6), ease(u / 3.6)), t, 4)
    return grade(doorv(t, cam, open_=op, extra=scraps(t, 16.0, 18.4)), t, shake=5 * pulse(t, 15.6, 15.9))


def A07(t, u):                                                          # one will send you back with your mind broken
    cam = lerp3((960, 560, 1.0), (960, 520, 1.7), ease(u / 4.5))
    a = factv(t, cam, [P('surv12')])
    return grade(lightmul(a, [(960, 520, 160, 1.0)], cam, amb=0.12), t, shake=1.5)


def A08(t, u):                                                          # and one, just one, is safe
    cam = lerp3((960, 450, 1.0), (600, 560, 1.6), ease(ramp(t, 23.5, 26.4)))
    return grade(keysv(t, cam, dim=ease(ramp(t, 23.8, 24.8)) * 0.92, glint=pulse(t, 25.0, 25.6)), t)


def A09(t, u):                                                          # the title over the door's ghost
    bg = doorv(t, (960, 560, 1.05), open_=0.35) * 0.2; cv = img(bg).convert('RGBA')
    stamp_on(cv, 'st_title', t, 27.2)
    return grade(xfade(arr(cv), BLACK, ramp(t, 34.6, 35.3)), t, vig=0.9, shake=7 * pulse(t, 27.2, 27.5))


def CH1(t, u): return card(t, 1, 'JULY 1949', 35.34, 39.34)


# ================================================================ CHAPTER 1: JULY 1949  (c1p1 39.3-69.8, c1p2 70.8-101.7)
def B01(t, u):                                                          # four teenagers, July 2, 1949: through the fence
    cam = lerp3((900, 760, 1.6), (960, 640, 1.15), ease(u / 6.0))
    pcs = [P(f'teen_{i}', dx=lerp(-700, 0, ease(ramp(t, 39.6 + i * 0.6, 42.6 + i * 0.5))) - 300) for i in range(4)] + [P('fence'), P('sign')]
    return grade(caption(arr(compose('field', cam, pcs)) * DAY, t, 'JULY 2, 1949', 40.4, 44.8), t)


def B02(t, u):                                                          # federal land; they found the factory
    cam = lerp3((700, 620, 1.5), (1560, 470, 1.9), ease(u / 3.8))
    pcs = [P(f'teen_{i}', dx=-200 + 60 * u) for i in range(4)] + [P('fence')]
    return grade(arr(compose('field', cam, pcs)) * DAY, t)


def B03(t, u):                                                          # inside, an iron lockbox; the lid creaks open
    op = ease(ramp(t, 50.2, 51.6)); cam = lerp3((1460, 960, 2.6), (1460, 930, 3.0), ease(u / 3.7))
    pcs = [P('box'), P('boxkeys', alpha=op), P('lid', sy=lerp(1.0, -2.2, op), pivot=(1460, 880))]
    return grade(lightmul(factv(t, cam, pcs, shafts=0.2), [(1460, 900, 300, 1.0)], cam, amb=0.4), t)


def B04(t, u):                                                          # inside the box, twelve rusted steel keys
    cam = lerp3((960, 540, 1.0), (960, 520, 1.2), ease(u / 4.7))
    return grade(keysv(t, cam, box=1.0, swing=0.2), t)


def B05(t, u):                                                          # they did what anyone would do: tried them on the door
    cam = lerp3((960, 640, 1.25), (1000, 620, 1.35), ease(u / 4.9))
    return grade(doorv(t, cam, day=True, extra=[P('teen_0'), P('teen_1'), P('teen_2'), P('boy', dx=8 * math.sin(t * 3))]), t)


def B06(t, u):                                                          # one boy turned a key and stepped through
    op = ease(ramp(t, 63.0, 63.8)); walk = ease(ramp(t, 63.8, 65.2))
    cam = lerp3((1000, 600, 1.4), (960, 590, 1.9), ease(u / 3.0))
    boy = P('boy', dx=lerp(0, -80, walk), s=lerp(1.0, 0.85, walk), alpha=1 - ramp(t, 64.6, 65.3), pivot=(1040, 905))
    return grade(doorv(t, cam, open_=op, day=True, extra=[P('teen_0'), P('teen_1'), P('teen_2'), boy]), t)


def B07(t, u):                                                          # and he was gone
    cam = path(t, [(65.4, (700, 560, 1.3)), (65.7, (960, 590, 1.6)), (67.6, (960, 590, 1.75))])
    return grade(doorv(t, cam, open_=1.0, day=True, extra=[P('teen_0'), P('teen_1'), P('teen_2')]), t, shake=3 * pulse(t, 65.4, 65.7))


def B08(t, u):                                                          # his friends ran to the sheriff
    cam = lerp3((1300, 700, 1.4), (600, 720, 1.4), ease(u / 3.1))
    pcs = [P(f'run_{i}', dx=lerp(600, -500, u / 3.1) + i * 20, dy=-10 * abs(math.sin(t * 9 + i))) for i in range(3)] + [P('fence')]
    return grade(arr(compose('field', cam, pcs)) * DAY, t)


def B09(t, u):                                                          # the next day: a search line; one man stops and looks down
    cam = lerp3((960, 640, 1.1), (1080, 700, 1.7), ease(ramp(t, 72.5, 75.4)))
    pcs = [P(f'search_{i}', dx=(0 if i == 3 else 14 * u)) for i in range(6)]
    return grade(caption(arr(compose('field', cam, pcs)) * np.array([0.96, 0.96, 0.98], np.float32), t, 'JULY 3, 1949', 71.0, 74.3), t)


def B10(t, u):                                                          # eight kilometres from the door
    cam = lerp3((960, 540, 1.0), (800, 560, 1.25), ease(u / 3.0)); cv = compose('file', cam, [P('map'), P('ring8', alpha=ramp(t, 75.8, 76.4))])
    pins(cv, cam, [(0, 905, 535, 76.0)], t)
    text(cv, cam, 960, 820, '8 KM', 70, (180, 30, 30), FI, alpha=ramp(t, 76.4, 76.8))
    return grade(arr(cv), t)


def B11(t, u):                                                          # other parts of him: thirty-two kilometres away
    cam = lerp3((900, 560, 1.25), (960, 540, 1.0), ease(u / 4.1))
    cv = compose('file', cam, [P('map'), P('ring8'), P('ring32', alpha=ramp(t, 79.6, 80.4))])
    pins(cv, cam, [(0, 905, 535, None), (1, 1270, 340, 80.4)], t)
    text(cv, cam, 960, 820, '8 KM' if t < 80.4 else '32 KM', 70, (180, 30, 30), FI)
    return grade(arr(cv), t)


def B12(t, u):                                                          # his friends said the same thing every time
    cam = lerp3((1300, 640, 1.5), (1400, 620, 1.9), ease(u / 3.5))
    pcs = [P('teen_1', dx=560, dy=4 * math.sin(t * 4)), P('teen_2', dx=440), P('teen_3', dx=320), P('sheriff')]
    return grade(arr(compose('field', cam, pcs)) * DAY * 0.92, t)


def B13(t, u):                                                          # when the door opened, he was pulled into pieces; the pieces disappeared
    op = ease(ramp(t, 86.4, 87.4)); cam = hand_held(lerp3((960, 640, 1.5), (960, 620, 1.8), ease(u / 7.5)), t, 3)
    return grade(doorv(t, cam, open_=op, extra=bits(t, 87.8, 91.2)), t, shake=4 * pulse(t, 87.8, 88.4))


def B14(t, u):                                                          # that is when the Foundation took over
    sl = ease(ramp(t, 93.6, 94.3)); cam = lerp3((960, 540, 1.0), (960, 560, 1.1), ease(u / 2.2))
    cv = compose('file', cam, [P('folder', dx=lerp(900, 0, sl)), P('folder_logo', dx=lerp(900, 0, sl))])
    stamp_on(cv, 'st_scp', t, 94.6)
    return grade(arr(cv), t, shake=5 * pulse(t, 94.6, 94.9))


def B15(t, u):                                                          # the boys and the sheriff were never seen again
    cam = lerp3((1200, 640, 1.6), (1200, 620, 1.4), ease(u / 6.0))
    pcs = [P('teen_1', dx=560, alpha=1 - ramp(t, 97.0, 97.8)), P('teen_2', dx=440, alpha=1 - ramp(t, 97.8, 98.6)), P('teen_3', dx=320, alpha=1 - ramp(t, 98.6, 99.4)),
           P('sheriff', alpha=1 - ramp(t, 99.6, 100.6))]
    a = arr(compose('field', cam, pcs)) * DAY * lerp(0.92, 0.6, ease(u / 6.0))
    return grade(xfade(a, BLACK, ramp(t, 101.0, 101.69)), t)


def CH2(t, u): return card(t, 2, 'TWELVE MEN, TWELVE KEYS', 101.69, 105.19)


# ================================================================ CHAPTER 2  (c2p1 105.2-118.1, c2p2 119.1-156.3, c2p3 157.3-169.1)
def dline(t, gone=(), fade=None):
    out = []
    for i in range(12):
        if i in gone: continue
        out.append(P(f'd_{i}', dy=1.5 * math.sin(t * 2 + i), alpha=(fade or {}).get(i, 1.0)))
    return out


def C01(t, u):                                                          # the fourth of July: the first test
    cam = lerp3((960, 520, 1.7), (960, 560, 1.0), ease(u / 5.0))
    return grade(caption(factv(t, cam, [P('guard_0'), P('guard_1')]), t, 'JULY 4, 1949  /  TEST 1', 105.6, 109.8), t)


def C02(t, u):                                                          # twelve Class D prisoners
    cam = lerp3((420, 760, 2.0), (1500, 760, 2.0), ease(u / 2.2))
    return grade(factv(t, cam, dline(t) + [P('guard_0'), P('guard_1')]), t)


def C03(t, u):                                                          # twelve keys; one each
    cam = lerp3((960, 540, 1.0), (960, 520, 1.08), ease(u / 3.5))
    n = int(ramp(t, 112.6, 115.0) * 12 + 0.999)
    return grade(keysv(t, cam, lit=range(1, n + 1)), t)


def C04(t, u):                                                          # they opened the door one at a time
    w = ease(ramp(t, 116.0, 117.8)); op = ease(ramp(t, 117.2, 118.4)); cam = lerp3((960, 640, 1.3), (960, 560, 1.9), ease(u / 3.2))
    walker = P('walker', dy=lerp(160, 0, w), s=lerp(1.35, 1.0, w), pivot=(960, 800))
    return grade(factv(t, cam, dline(t, gone=(5,)) + [walker], open_=op), t)


def C05(t, u):                                                          # torn apart "in multiple directions"
    tm = W_('multiple', 119) - 0.1
    if t < 119.9: return grade(factv(t, (960, 560, 2.2), [P('walker', alpha=1 - ramp(t, 119.3, 119.8))], open_=1.0), t)
    if t < 120.4: return grade(BLACK.copy(), t)
    cv = img(keysv(t, (ktag(6)[0] + 60, ktag(6)[1] + 80, 2.4), swing=3.0) * 0.35).convert('RGBA')
    stamp_on(cv, 'st_dirs', t, tm)
    return grade(arr(cv), t, shake=6 * pulse(t, tm, tm + 0.3))


def C06(t, u):                                                          # only two pieces were ever found
    cam = lerp3((960, 540, 1.1), (960, 560, 1.25), ease(u / 4.4)); cv = compose('file', cam, [P('outline'), P('pieces', alpha=ramp(t, 126.6, 127.2))])
    stamp_on(cv, 'st_two', t, 127.4, cam=clamp(cam), pivot=(960, 760))
    return grade(arr(cv), t, shake=4 * pulse(t, 127.4, 127.7))


def C07(t, u):                                                          # the rest of their bodies simply stopped existing
    fade = {i: 1 - ramp(t, 129.6 + j * 0.35, 130.4 + j * 0.35) for j, i in enumerate((1, 3, 4, 6, 8, 9, 11, 0))}
    return grade(factv(t, (960, 760, 1.6), dline(t, gone=(5,), fade=fade) + [P('guard_0'), P('guard_1')]), t)


def C08(t, u):                                                          # two men came back
    cam = lerp3((960, 640, 1.4), (960, 600, 2.2), ease(u / 1.9))
    return grade(factv(t, cam, [P('pair_0'), P('pair_1', dx=2 * math.sin(t * 20))], open_=1.0), t)


def C09(t, u):                                                          # another place
    cam = lerp3((800, 560, 2.2), (1000, 590, 2.6), ease(u / 6.5))
    return grade(doorv(t, cam, open_=1.0, warp=ramp(t, 136.6, 138.5) * 0.9), t)


def C10(t, u):                                                          # a place where space itself works differently
    cam = lerp3((960, 590, 2.6), (960, 590, 3.3), ease(u / 4.5))
    return grade(wobble(doorv(t, cam, open_=1.0, warp=1.0), t, 10 * ease(u / 4.5)), t)


def C11(t, u):                                                          # takes a body apart and drops the pieces somewhere else
    cv = compose('file', (960, 540, 1.05), [P('diagram')] + [P(f'arrow_{i}', alpha=ramp(t, 148.0 + i * 0.3, 148.4 + i * 0.3)) for i in range(6)])
    return grade(arr(cv), t)


def C12(t, u):                                                          # sometimes on Earth; sometimes not
    if t < 155.0: return grade(desk(lerp3((960, 540, 1.0), (960, 540, 1.15), ease(ramp(t, 152.8, 155.0))), [P('globe', rot=3 * u)]), t)
    return grade(desk(lerp3((960, 540, 1.1), (960, 540, 1.3), ease(ramp(t, 155.0, 157.1))), [P('stars')]), t)


DROP = [(0, 760, 420), (1, 1150, 380), (2, 1000, 700)]


def C13(t, u):                                                          # only three of those drop points have been found
    cam = lerp3((960, 540, 1.25), (960, 540, 1.0), ease(u / 3.6)); cv = compose('file', cam, [P('drop')])
    pins(cv, cam, [(i, x, y, 158.0 + i * 0.5) for i, x, y in DROP], t)
    return grade(arr(cv), t)


def C14(t, u):                                                          # two get the pieces at once; the third gets them years later
    cam = (960, 540, 1.0); cv = compose('file', cam, [P('drop')]); pins(cv, cam, [(i, x, y, None) for i, x, y in DROP])
    text(cv, cam, 760, 470, 'AT ONCE', 34, (180, 30, 30), FCB, alpha=ramp(t, 161.2, 161.5)); text(cv, cam, 1150, 430, 'AT ONCE', 34, (180, 30, 30), FCB, alpha=ramp(t, 161.6, 161.9))
    text(cv, cam, 1000, 750, 'YEARS LATER', 34, (180, 30, 30), FCB, alpha=ramp(t, 164.0, 164.3))
    return grade(arr(cv), t)


def C15(t, u):                                                          # the other seven have never been found
    cam = lerp3((960, 540, 1.0), (960, 540, 1.12), ease(u / 2.9)); cv = compose('file', cam, [P('drop')]); pins(cv, cam, [(i, x, y, None) for i, x, y in DROP])
    for j, (x, y) in enumerate(((640, 300), (880, 640), (1250, 560), (700, 780), (1300, 760), (980, 300), (1180, 220))):
        text(cv, cam, x, y, '?', 90, (40, 36, 34), FI, alpha=ramp(t, 166.6 + j * 0.25, 166.9 + j * 0.25))
    return grade(xfade(arr(cv), BLACK, ramp(t, 168.6, 169.12)), t)


def CH3(t, u): return card(t, 3, 'KEY 7', 169.12, 172.62)


# ================================================================ CHAPTER 3: KEY 7  (c3p1 172.6-213.6, c3p2 214.6-237.5)
def D01(t, u):                                                          # one of the two survivors had used key 7
    x, y = kpos(7); cam = lerp3((x - 120, y + 40, 1.6), (x - 80, y + 60, 2.4), ease(u / 4.3))
    return grade(keysv(t, cam, glint=pulse(t, 174.6, 175.2)), t)


def D02(t, u):                                                          # he walked out without a scratch, and he described a room
    w = ease(ramp(t, 177.0, 179.0)); cam = lerp3((960, 560, 1.6), (960, 600, 2.1), ease(u / 5.3))
    return grade(factv(t, cam, [P('surv7', dy=lerp(-20, 30, w), s=lerp(0.85, 1.1, w), alpha=ramp(t, 177.0, 177.4), pivot=(960, 820))], open_=1.0), t)


def D03(t, u):                                                          # a large room, impossibly big
    return grade(roomv(t, lerp3((960, 585, 3.0), (960, 560, 1.0), ease(u / 5.6)), island=False, frame=1.0, amb=0.006), t)


def D04(t, u):                                                          # researchers went in after him
    cam = lerp3((900, 640, 1.6), (1000, 640, 1.7), ease(u / 2.5)); w = ease(u / 2.5)
    res = [P(f'res_{i}', dy=lerp(-40, 30, w), s=lerp(0.85, 1.0, w), pivot=(RX[i], 880), alpha=ramp(t, 187.8 + i * 0.2, 188.2 + i * 0.2)) for i in range(4)]
    tor = [(RX[i] + 60, 650, 90, 0.8 * ramp(t, 188.2 + i * 0.2, 188.5 + i * 0.2)) for i in range(4)]
    return grade(roomv(t, cam, island=False, frame=1.0, res=res, torches=tor, amb=0.006), t)


def D05(t, u):                                                          # they could not measure it; they could not find a wall
    x = 960 + 500 * math.sin(t * 0.5); y = 560 + 120 * math.sin(t * 0.8)
    return grade(roomv(t, hand_held((960, 560, 1.0), t, 6), island=False, torches=[(x, y, 130, 1.0)], amb=0.004), t)


def D06(t, u):                                                          # the door frame behind you, the people next to you, whatever your light touches
    cam = lerp3((960, 620, 1.2), (960, 620, 1.35), ease(u / 9.1))
    tor = [(1380 + 120 * math.sin(t * 0.4), 560, 120, ramp(t, 199.0, 199.6)), (700, 640, 100, ramp(t, 197.0, 197.6))]
    tor += [(RX[i] + 50, 690, 70, 0.6 * ramp(t, 196.6, 197.2)) for i in range(4)]
    return grade(roomv(t, cam, island=False, frame=ramp(t, 195.0, 196.0) * 0.9 + 0.1, res=[P(f'res_{i}') for i in range(4)], torches=tor, amb=0.004), t)


def D07(t, u):                                                          # everything else is black
    cam = lerp3((960, 620, 1.35), (960, 600, 1.8), ease(u / 3.4)); k = 1 - ramp(t, 204.0, 205.4)
    return grade(roomv(t, cam, island=False, frame=0.15 * k, res=[P(f'res_{i}') for i in range(4)], torches=[(RX[i] + 50, 690, 70, 0.6 * k) for i in range(4)], amb=0.003), t)


def D08(t, u):                                                          # key 7 is the only safe key
    x, y = kpos(7); cam = lerp3((960, 540, 1.0), (x + 200, 600, 1.4), ease(u / 4.3))
    cv = img(keysv(t, cam, dim=0.85, glint=pulse(t, 208.0, 208.7))).convert('RGBA')
    k = slam(t, 208.8)
    if k: put_piece(cv, 'keys', 'st_key7', cam, s=lerp(1.6, 1.0, k), alpha=k, pivot=(960, 820))
    return grade(arr(cv), t)


def D09(t, u):                                                          # safe means you come back
    w = ease(ramp(t, 211.4, 213.6)); cam = lerp3((960, 600, 2.0), (960, 600, 2.2), ease(u / 3.3))
    res = [P('res_1', dx=lerp(0, 100, w), dy=lerp(60, -60, w), s=lerp(1.1, 0.7, w), alpha=1 - ramp(t, 213.4, 214.0), pivot=(860, 880))]
    return grade(roomv(t, cam, island=False, frame=1.0, res=res, amb=0.004), t)


def D10(t, u):                                                          # a year later, the manager's office: a box
    cam = lerp3((960, 760, 1.9), (960, 600, 1.05), ease(u / 5.7))
    a = arr(compose('office', cam, [P('crate'), P('lid'), P('dust', dy=-6 * u, alpha=0.8)]))
    return grade(caption(a, t, "1950  /  THE MANAGER'S OFFICE", 215.0, 219.6), t)


def D11(t, u):                                                          # key 7 opens it too
    op = ease(ramp(t, 221.2, 222.4)); cam = lerp3((960, 790, 3.0), (960, 720, 2.0), ease(u / 3.1))
    return grade(arr(compose('office', cam, [P('crate'), P('key7', alpha=ramp(t, 220.3, 220.6)), P('lid', dy=lerp(0, -40, op), rot=lerp(0, -8, op), pivot=(1170, 700))])), t)


def D12(t, u):                                                          # inside, five times bigger than the outside
    a = arr(compose('office', lerp3((960, 540, 1.0), (960, 540, 2.6), ease(u / 4.8)), [P('x_inside')], plate=False, bg=(4, 4, 4)))
    return grade(a, t, vig=0.95)


def D13(t, u):                                                          # put something in it, close the lid, lock it: gone forever
    dn = ease(ramp(t, 228.4, 229.8)); sh = ease(ramp(t, 230.6, 231.4)); cam = lerp3((960, 680, 1.6), (960, 720, 1.8), ease(u / 7.1))
    pcs = [P('crate'), P('cup', dy=lerp(0, 220, dn), alpha=1 - ramp(t, 229.6, 229.9)), P('hand', dy=lerp(0, 200, dn) - lerp(0, 260, ramp(t, 230.0, 230.6)))]
    pcs.append(P('lid', dy=lerp(-40, 0, sh), rot=lerp(-8, 0, sh), pivot=(1170, 700)))
    if t > 232.2: pcs.append(P('key7', alpha=1 - ramp(t, 233.0, 233.4)))
    return grade(arr(compose('office', cam, pcs)), t, shake=4 * pulse(t, 231.3, 231.6))


def D14(t, u):                                                          # and so is anyone locked inside
    cam = lerp3((960, 800, 1.7), (960, 820, 2.3), ease(u / 2.3)); j = 6 * pulse(t, 236.2, 236.35)
    a = arr(compose('office', cam, [P('crate', dx=j), P('lid', dx=j)])) * lerp(1.0, 0.7, u / 2.3)
    return grade(xfade(a, BLACK, ramp(t, 237.0, 237.48)), t)


def CH4(t, u): return card(t, 4, 'KEY 12', 237.48, 240.98)


# ================================================================ CHAPTER 4: KEY 12  (c4p1 241.0-274.2, c4p2 275.2-302.0, c4p3 303.0-308.3)
def E01(t, u):                                                          # came back through the door, took a few steps, and fell down
    w = ease(ramp(t, 242.0, 245.5)); fall = ease(ramp(t, 246.4, 247.3))
    cam = lerp3((900, 600, 1.7), (1000, 680, 2.0), ease(u / 7.8))
    man = P('surv12', dy=lerp(0, 50, w) + 40 * fall, dx=lerp(0, 60, w), s=lerp(0.9, 1.15, w), rot=lerp(0, 82, fall), pivot=(960, 820), alpha=ramp(t, 241.2, 241.6))
    return grade(factv(t, cam, [man], open_=1.0, shafts=0.08), t, shake=4 * pulse(t, 247.2, 247.5))


def E02(t, u):                                                          # he could not speak
    return grade(facev(t, 'f12', lerp3((330, 520, 2.4), (330, 530, 2.9), ease(u / 2.2)), shake=1.5), t)


def E03(t, u):                                                          # held down, trying to claw out his own eyes
    cam = hand_held(lerp3((960, 820, 1.5), (960, 760, 1.9), ease(u / 6.1)), t, 6)
    a = factv(t, cam, [P('held', dx=3 * math.sin(t * 23), rot=0.6 * math.sin(t * 17), pivot=(960, 800))], shafts=0.06)
    return grade(lightmul(a, [(960, 760, 330, 1.0)], cam, amb=0.25), t)


def E04(t, u):                                                          # that is what key 12 does
    x, y = kpos(12); cam = lerp3((x - 160, y + 20, 1.5), (x - 160, y - 10, 2.3), ease(u / 3.3))
    return grade(keysv(t, cam, dim=0.6, spot=12, swing=1.5) * np.array([1.05, 0.9, 0.88], np.float32), t)


def E05(t, u):                                                          # sixteen people used key 12; only four survived
    cam = lerp3((960, 540, 1.05), (960, 560, 1.15), ease(u / 7.2)); cv = compose('file', cam, [P('tally')]); c = clamp(cam)
    d = ImageDraw.Draw(cv); n = int(ramp(t, 261.0, 263.8) * 16 + 0.999); nx = int(ramp(t, 265.4, 266.6) * 12 + 0.999)
    for i in range(n):
        x, y = 620 + (i % 8) * 90, 330 + (i // 8) * 180
        (sx, sy), (ex, ey) = to_screen(x, y, c), to_screen(x + 8, y + 120, c); d.line((sx, sy, ex, ey), fill=(40, 36, 34, 255), width=int(10 * c[2]))
        if i < nx:
            (sx, sy), (ex, ey) = to_screen(x - 30, y + 20, c), to_screen(x + 40, y + 100, c); d.line((sx, sy, ex, ey), fill=(190, 30, 30, 255), width=int(9 * c[2]))
    text(cv, cam, 960, 760, '16 USED IT' if t < 265.4 else '4 SURVIVED', 64, (150, 16, 20), FI, alpha=ramp(t, 261.0, 261.4))
    return grade(arr(cv), t)


def E06(t, u):                                                          # all four came back the same way: silent, and trying to tear out their eyes
    cam = lerp3((960, 760, 1.9), (960, 740, 2.6), ease(u / 7.5))
    a = factv(t, cam, [P('held', dx=4 * math.sin(t * 29), rot=0.8 * math.sin(t * 19), pivot=(960, 800))], shafts=0.04)
    return grade(lightmul(a, [(960, 740, 260, 1.0)], cam, amb=0.15), t, shake=2)


def E07(t, u):                                                          # after years of therapy, only one ever spoke again
    cam = lerp3((1000, 640, 1.0), (900, 640, 1.3), ease(u / 5.6))
    return grade(caption(arr(compose('therapy', cam, [P('man'), P('doc')])), t, 'YEARS LATER', 275.6, 279.4), t)


def E08(t, u):                                                          # a massive green creature
    return grade(facev(t, 'fold', lerp3((1590, 520, 2.0), (1590, 510, 2.8), ease(u / 3.8)), tint=(0.92, 1.0, 0.94)), t)


def E09(t, u):                                                          # most of it outside of what he could see
    cam = lerp3((960, 540, 1.0), (1100, 560, 1.15), ease(u / 4.9)); br = 1 + 0.02 * math.sin(t * 0.7)
    a = arr(compose('green', cam, [P('skin'), P('eye'), P('lid')], plate_p=P('plate', s=br, pivot=(960, 600))))
    return grade(a * lerp(0.4, 1.0, ease(u / 2.0)), t, vig=0.95)


def E10(t, u):                                                          # fear; and he recognised it
    return grade(arr(compose('green', lerp3((300, 600, 1.8), (1300, 560, 1.8), ease(u / 5.5)), [P('skin'), P('eye'), P('lid')])), t, vig=0.95)


def E11(t, u):                                                          # it put memories into his head: the edge of an eye opens
    op = ease(ramp(t, 295.4, 297.4)); cam = lerp3((1500, 840, 1.6), (1560, 840, 2.2), ease(u / 5.0))
    return grade(arr(compose('green', cam, [P('skin'), P('eye'), P('lid', sy=lerp(1.0, 0.12, op), pivot=(1480, 660))])), t, vig=0.95, shake=2 * op)


def E12(t, u):                                                          # memories he cannot understand
    cam = lerp3((770, 520, 1.6), (770, 520, 1.9), ease(u / 3.0))
    mem = [P(f'mem_{i}', rot=u * 40 + i * 5, pivot=(770, 420), alpha=ramp(t, 300.0 + i * 0.15, 300.4 + i * 0.15)) for i in range(7)]
    a = arr(compose('therapy', cam, [P('man')] + mem)) * np.array([0.8, 0.92, 0.82], np.float32)
    return grade(wobble(a, t, 4), t)


def E13(t, u):                                                          # he remembers nothing of his own life; only that
    cam = lerp3((800, 640, 1.4), (780, 640, 1.2), ease(u / 5.4))
    a = arr(compose('therapy', cam, [P('man')])) * lerp(0.9, 0.5, ease(u / 5.4))
    return grade(xfade(a, BLACK, ramp(t, 307.8, 308.28)), t)


def CH5(t, u): return card(t, 5, 'STILL WARM', 308.28, 311.78)


# ================================================================ CHAPTER 5: STILL WARM  (c5p1 311.8-341.1, c5p2 342.1-361.9)
def F01(t, u):                                                          # then the door started giving people back
    return grade(doorv(t, lerp3((960, 560, 1.0), (960, 700, 1.4), ease(u / 3.6)), day=True, extra=[P('sheet')]), t)


def F02(t, u):                                                          # years later, on the second of July
    return grade(cal(t, lerp3((960, 540, 1.0), (960, 560, 1.1), ease(u / 5.1)), 'JULY', '2', 'YEARS LATER'), t)


def F03(t, u):                                                          # the boy from 1949, found outside the door
    return grade(doorv(t, lerp3((960, 700, 1.2), (930, 820, 1.7), ease(u / 5.0)), day=True, extra=[P('sheet'), P('guard_0'), P('guard_1')]), t)


def F04(t, u):                                                          # his remains had not rotted; still warm
    cam = lerp3((940, 860, 2.4), (940, 840, 2.8), ease(u / 4.6))
    stm = P('steam', alpha=0.35 + 0.15 * math.sin(t * 1.3), dy=-10 * ((t * 0.6) % 1), dx=4 * math.sin(t * 0.9))
    return grade(doorv(t, cam, day=True, extra=[P('sheet'), stm]), t)


def F05(t, u):                                                          # his blood had not even dried
    return grade(doorv(t, (920, 880, 2.6), day=True, extra=[P('stain', s=lerp(0.3, 1.0, ease(ramp(t, 330.3, 332.6))), pivot=(900, 912)), P('sheet')]), t)


def F06(t, u):                                                          # two days later, the fourth of July
    return grade(cal(t, (960, 540, 1.0), 'JULY', '2' if t < 333.5 else '4', 'TWO DAYS LATER', flip=pulse(t, 333.2, 333.5)), t)


def F07(t, u):                                                          # one of the twelve prisoners came back the same way; no time had passed
    return grade(doorv(t, lerp3((1080, 800, 1.5), (1080, 760, 1.9), ease(u / 3.6)), day=True, extra=[P('sheet'), P('sheet2', alpha=ramp(t, 338.4, 339.0))]), t)


def F08(t, u):                                                          # the other thing the door does
    return grade(doorv(t, lerp3((960, 590, 1.2), (960, 590, 1.3), ease(u / 3.4)), lamp=0.8), t)


MONTHS = ['JULY', 'MARCH', 'MAY', 'OCT', 'JAN', 'AUG']
DAYS = ['3', '19', '7', '28', '11', '1', '30', '14', '22', '5', '17', '9', '26', '2', '12', '31', '8', '20', '4', '15', '29', '6', '23', '10', '16', '13', '27', '18', '24', '21', '25']


def F09(t, u):                                                          # time goes wrong: the pages flip
    i = int(u * 14)
    return grade(cal(t, (960, 540, 1.0 + 0.02 * u), MONTHS[i % 6], DAYS[i % len(DAYS)], '????', flip=(u * 14) % 1), t, shake=2)


def F10(t, u):                                                          # weeks behind it; sure it was a few days
    w = ease(ramp(t, 348.6, 350.2)); cam = lerp3((960, 600, 1.6), (960, 640, 2.4), ease(u / 4.7))
    return grade(factv(t, cam, [P('watchman', dy=lerp(-20, 30, w), s=lerp(0.85, 1.15, w), pivot=(960, 820))], open_=1.0), t)


def F11(t, u):                                                          # and the records agree with them
    cam = lerp3((960, 520, 1.05), (960, 540, 1.15), ease(u / 3.1)); cv = compose('file', cam, [P('log')])
    stamp_on(cv, 'st_verified', t, 354.4, cam=clamp(cam), pivot=(1120, 780))
    return grade(arr(cv), t)


def F12(t, u):                                                          # 1950: time anomalies confirmed, testing stopped
    tm = W_('testing', 356) - 0.1
    cam = lerp3((960, 560, 1.15), (960, 540, 1.0), ease(u / 5.6)); cv = compose('file', cam, [P('folder'), P('folder_logo')])
    stamp_on(cv, 'st_susp', t, tm, cam=clamp(cam), pivot=(960, 560))
    return grade(xfade(arr(cv), BLACK, ramp(t, 361.3, 361.88)), t, shake=6 * pulse(t, tm, tm + 0.3))


def CH6(t, u): return card(t, 6, 'SITE-62', 361.88, 365.38)


# ================================================================ CHAPTER 6: SITE-62  (c6p1 365.4-397.1, c6p2 398.1-430.1)
def G01(t, u):                                                          # 1999: the Foundation did something strange
    return grade(desk(lerp3((960, 560, 1.0), (960, 700, 1.4), ease(u / 6.4)), [P('memo')]), t)


def G02(t, u):                                                          # it built a site inside the key 7 room: the lights go up
    order = [3, 1, 0, 2, 4]; lv = [ease(ramp(t, 372.0 + order[i] * 0.5, 372.4 + order[i] * 0.5)) for i in range(5)]
    return grade(roomv(t, lerp3((960, 600, 1.35), (960, 560, 1.0), ease(u / 4.7)), lamps=lv, frame=0.6, amb=0.008), t)


def G03(t, u):                                                          # supplies for a war that was still years away
    return grade(roomv(t, lerp3((200, 600, 2.0), (760, 560, 2.0), ease(u / 9.0)), staff=(4,)), t)


def G04(t, u):                                                          # storage for dangerous SCPs
    return grade(roomv(t, lerp3((760, 840, 2.6), (720, 820, 2.2), ease(u / 4.4))), t)


def G05(t, u):                                                          # a backup of the Foundation's entire database
    return grade(roomv(t, lerp3((1440, 560, 1.8), (1440, 580, 2.0), ease(u / 3.3))), t)


def G06(t, u):                                                          # they called it Site-62
    cv = img(roomv(t, (960, 580, 1.1)) * 0.35).convert('RGBA')
    stamp_on(cv, 'st_site', t, 394.6, pivot=(960, 760))
    return grade(arr(cv), t, shake=6 * pulse(t, 394.6, 394.9))


def G07(t, u):                                                          # time works differently; the staff cannot come and go
    st = [P(f'staff_{i}', dx=(18 * u if i % 2 else -14 * u)) for i in range(5)]
    return grade(roomv(t, lerp3((300, 760, 1.8), (1200, 760, 1.8), ease(u / 5.9)), staff=st), t)


def G08(t, u):                                                          # since 2001, they live inside, for good
    return grade(desk(lerp3((960, 540, 1.0), (960, 520, 1.3), ease(u / 5.8)), [P('badge')]), t)


def rain(t): return P('rain', dx=-40 * ((t * 3) % 1), dy=200 * ((t * 3) % 1))


def G09(t, u):                                                          # families told they died in an industrial accident
    pcs = [P('coffin'), P('fam_0'), P('fam_1'), P('fam_2'), rain(t)]
    return grade(arr(compose('grave', lerp3((960, 700, 1.6), (960, 640, 1.1), ease(u / 4.1)), pcs)) * np.array([0.88, 0.9, 0.96], np.float32), t)


def G10(t, u):                                                          # the Foundation gave them bodies to bury
    pcs = [P('coffin'), P('fam_0'), P('fam_1'), rain(t)]
    return grade(arr(compose('grave', lerp3((960, 860, 1.6), (960, 860, 2.2), ease(u / 3.8)), pcs)) * np.array([0.84, 0.86, 0.94], np.float32), t)


def G11(t, u):                                                          # cloned bodies
    cam = lerp3((960, 540, 1.2), (980, 560, 1.35), ease(u / 2.4)); cv = compose('file', cam, [P('toetag')])
    stamp_on(cv, 'st_clone', t, 418.0, cam=clamp(cam), pivot=(980, 720))
    return grade(arr(cv), t, shake=5 * pulse(t, 418.0, 418.3))


def G12(t, u):                                                          # if anything ever breaks out: a man at his desk, the photo
    return grade(roomv(t, lerp3((1560, 860, 2.0), (1680, 870, 3.0), ease(u / max(0.5, G13_T - 420.0))), desk_=True), t)


def G13(t, u):                                                          # the keys go inside, the door is closed
    k = ease(ramp(t, G13_T + 0.1, G13_T + 0.9)); sh = ease(ramp(t, G13_T + 1.3, G13_T + 2.1))
    cam = lerp3((960, 600, 1.3), (960, 590, 1.6), ease(u / 3.0))
    ring = P('ring', dx=lerp(-700, 0, k), dy=lerp(260, 0, k) - 120 * math.sin(math.pi * k), rot=k * 400, s=lerp(1.4, 0.4, k), alpha=1 - ramp(t, G13_T + 0.8, G13_T + 1.0), pivot=(960, 600))
    return grade(doorv(t, cam, open_=1 - sh, extra=[ring]), t, shake=6 * pulse(t, G13_T + 2.0, G13_T + 2.3))


def G14(t, u):                                                          # and the site's nuclear warhead is set off
    on = math.sin(t * 9) > 0; cam = lerp3((960, 540, 1.0), (960, 500, 1.3), ease(u / 4.0))
    a = desk(cam, [P('warhead'), P('redlight', alpha=0.4 + 0.6 * on)]); glow(a, 960, 460, 80, (255, 40, 30), 0.5 * on, clamp(cam))
    a = xfade(a, WHITE, ramp(t, 429.5, 429.9)) if t < 429.95 else BLACK.copy()
    return grade(a, t, shake=3 * ramp(t, 428.0, 429.9))


def CH7(t, u): return card(t, 7, '53 MINUTES', 430.07, 433.57)


# ================================================================ CHAPTER 7: 53 MINUTES  (c7p1 433.6-464.8, c7p2 465.8-491.1, c7p3 492.1-508.6)
def H01(t, u):                                                          # August 14, 2003: the power failed
    pcs = [P(f'win_{i}', alpha=1 - ramp(t, 437.0 + i * 0.6, 437.3 + i * 0.6)) for i in range(6)]
    return grade(caption(arr(compose('city', lerp3((960, 700, 1.3), (960, 600, 1.0), ease(u / 7.9)), pcs)), t, 'AUGUST 14, 2003', 434.0, 438.0), t)


def H02(t, u):                                                          # Site-62 went dark
    order = [2, 0, 4, 1, 3]; lv = []
    for i in range(5):
        t0 = 442.2 + order[i] * 0.45; l = 1 - ramp(t, t0, t0 + 0.15)
        if t0 - 0.4 < t < t0: l *= 0.5 + 0.5 * (math.sin(t * 60 + i) > 0)
        lv.append(l)
    return grade(roomv(t, lerp3((960, 600, 1.1), (960, 600, 1.2), ease(u / 4.5)), lamps=lv, staff=(0, 1, 2, 3), amb=0.01), t)


def H03(t, u):                                                          # total darkness, for fifty-three minutes
    cam = (960, 540, 1.0 + 0.02 * u); cv = compose('file', cam, [P('timer')])
    m = ramp(t, 446.4, 449.2) * 53; text(cv, cam, 960, 540, '%02d:%02d' % (int(m), int((m % 1) * 60)), 190, (120, 255, 140), FCB)
    return grade(arr(cv) * 0.9, t)


def H04(t, u):                                                          # nobody saw anything; nobody touched anything
    return grade(roomv(t, lerp3((960, 700, 1.4), (1000, 700, 1.5), ease(u / 5.0)), lamps=[0] * 5, staff=(0, 1, 2, 3), amb=0.13), t, vig=0.95)


def H05(t, u):                                                          # but all of them felt it
    return grade(facev(t, 'fstaff', lerp3((960, 520, 2.2), (960, 512, 2.9), ease(u / 2.7)), tint=(0.2, 0.21, 0.24)), t, vig=0.95)


def H06(t, u):                                                          # people around them; shapes
    sh = [(i, ramp(t, 457.6 + i * 0.6, 458.6 + i * 0.6) * 0.8) for i in range(4)]
    return grade(roomv(t, lerp3((500, 700, 1.6), (1100, 700, 1.6), ease(u / 4.3)), lamps=[0] * 5, staff=(0, 1, 2, 3), amb=0.05, shapes=sh), t, vig=0.95)


def H07(t, u):                                                          # standing in the dark, right next to them
    return grade(roomv(t, lerp3((1100, 700, 1.7), (1050, 680, 2.3), ease(u / 4.4)), lamps=[0] * 5, staff=(1, 2), amb=0.04, shapes=[(i, 0.85) for i in range(4)],
                       big=0.25 * ramp(t, 463.0, 465.0)), t, vig=0.95)


def H08(t, u):                                                          # the file on key 12
    cam = lerp3((960, 540, 1.0), (960, 560, 1.12), ease(u / 4.5)); cv = compose('file', cam, [P('key12file')])
    stamp_on(cv, 'st_access', t, 468.0, cam=clamp(cam), pivot=(960, 760))
    return grade(arr(cv), t)


def H09(t, u):                                                          # the size of a person, but like the green creature
    a = roomv(t, lerp3((880, 700, 2.0), (880, 660, 2.4), ease(u / 7.2)), lamps=[0] * 5, staff=(1,), amb=0.05, shapes=[(i, 0.9 + 0.1 * math.sin(t * 2 + i)) for i in range(4)])
    return grade(xfade(a, a * np.array([0.8, 1.1, 0.85], np.float32), ramp(t, 474.4, 475.0)), t, vig=0.95)


def H10(t, u):                                                          # something else lives in that room
    return grade(roomv(t, lerp3((960, 560, 1.4), (960, 560, 1.0), ease(u / 5.8)), staff=(0, 1, 2, 3, 4), desk_=True, big=0.08 * ramp(t, 479.0, 481.0)), t)


def H11(t, u):                                                          # in the same space as Site-62: the edge of the light
    return grade(roomv(t, lerp3((1700, 640, 1.6), (1820, 640, 2.0), ease(u / 2.8)), staff=(3,), shapes=[(3, 0.25 * ramp(t, 484.0, 485.5))]), t)


def H12(t, u):                                                          # the only thing keeping it away is the light
    lv = [1.0 - 0.15 * (math.sin(t * 13 + i) > 0.7) for i in range(5)]
    return grade(xfade(roomv(t, lerp3((960, 400, 1.6), (960, 440, 1.4), ease(u / 6.0)), lamps=lv, staff=(0, 1, 2, 3)), BLACK, ramp(t, 490.6, 491.2)), t)


def H13(t, u):                                                          # the lights came back on: the staff frozen, the room empty
    lv = [ramp(t, 492.3, 492.5) * (0.4 + 0.6 * (math.sin(t * 50 + i) > -0.3)) if t < 493.4 else 1.0 for i in range(5)]
    return grade(roomv(t, (960, 700, 1.3), lamps=lv, staff=[P(f'staff_{i}', dx=4 * math.sin(t * 1.3 + i)) for i in range(4)], amb=0.01), t)


def H14(t, u):                                                          # there was nothing there: push into the black beyond the last lamp
    return grade(roomv(t, lerp3((1700, 640, 1.4), (1860, 600, 2.6), ease(u / 2.4)), staff=(3,)), t)


def H15(t, u):                                                          # and the people of Site-62 went back to work
    st = [P(f'staff_{i}', dx=(16 * u if i % 2 else -12 * u)) for i in range(5)]
    return grade(roomv(t, lerp3((600, 720, 1.6), (1300, 720, 1.6), ease(u / 4.7)), staff=st, desk_=True), t)


def H16(t, u):                                                          # a room with no walls; for the rest of their lives
    a = roomv(t, lerp3((960, 600, 1.35), (960, 560, 1.0), ease(u / 6.9)), staff=(0, 1, 2, 3, 4), desk_=True)
    return grade(xfade(a, BLACK, ramp(t, 507.9, 508.56)), t)


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ END  (c8p1 512.1-527.0)
def I01(t, u):                                                          # nobody knows who built the door, or who left the keys
    return grade(xfade(BLACK, doorv(t, lerp3((960, 560, 1.0), (960, 590, 1.35), ease(u / 5.8)), lamp=0.7), ramp(t, 512.0, 512.8)), t)


def I02(t, u):                                                          # it only knows one key is safe
    x, y = kpos(7)
    return grade(keysv(t, lerp3((960, 540, 1.0), (x, y + 60, 1.7), ease(u / 3.5)), dim=0.8, glint=pulse(t, 519.6, 520.3)), t)


def I03(t, u):                                                          # in there, you should never be in the dark
    fl = 1.0 if t < 524.8 else (0.0 if t > 526.6 else float(math.sin(t * 47) > 0.2) * (1 - ramp(t, 525.6, 526.6)))
    cam = lerp3((960, 600, 1.2), (960, 640, 1.6), ease(u / 6.2))
    return grade(roomv(t, cam, island=False, res=[P('res_2')], torches=[(1140, 690, 110, fl), (1300 + 60 * math.sin(t * 0.6), 600, 140, 0.9 * fl)], amb=0.002), t)


RULE_T = 528.6


def RULE(t, u):                                                         # RULE 004
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 004', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER LET YOUR LIGHT GO OUT.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


# ================================================================ the cut list
G13_T = W_('keys', 420) - 0.2
G14_T = W_('nuclear', 420) - 0.5
SHOTS = [(0.0, 'A01'), (2.4, 'A02'), (5.8, 'A03'), (9.6, 'A04'), (12.0, 'A05'), (15.2, 'A06'), (18.8, 'A07'), (23.3, 'A08'), (26.6, 'A09'), (35.34, 'CH1'),
         (39.34, 'B01'), (45.3, 'B02'), (49.1, 'B03'), (52.8, 'B04'), (57.5, 'B05'), (62.4, 'B06'), (65.4, 'B07'), (67.6, 'B08'), (70.7, 'B09'),
         (75.4, 'B10'), (78.4, 'B11'), (82.5, 'B12'), (86.0, 'B13'), (93.5, 'B14'), (95.7, 'B15'), (101.69, 'CH2'),
         (105.19, 'C01'), (110.1, 'C02'), (112.3, 'C03'), (115.8, 'C04'), (119.0, 'C05'), (124.8, 'C06'), (129.3, 'C07'), (133.9, 'C08'), (135.8, 'C09'),
         (142.3, 'C10'), (146.8, 'C11'), (152.8, 'C12'), (157.1, 'C13'), (160.7, 'C14'), (166.2, 'C15'), (169.12, 'CH3'),
         (172.62, 'D01'), (176.9, 'D02'), (182.2, 'D03'), (187.8, 'D04'), (190.3, 'D05'), (194.4, 'D06'), (203.5, 'D07'), (206.9, 'D08'), (211.2, 'D09'),
         (214.5, 'D10'), (220.2, 'D11'), (223.3, 'D12'), (228.1, 'D13'), (235.2, 'D14'), (237.48, 'CH4'),
         (240.98, 'E01'), (248.8, 'E02'), (251.0, 'E03'), (257.1, 'E04'), (260.4, 'E05'), (267.6, 'E06'), (275.1, 'E07'), (280.7, 'E08'), (284.5, 'E09'),
         (289.4, 'E10'), (294.9, 'E11'), (299.9, 'E12'), (302.9, 'E13'), (308.28, 'CH5'),
         (311.78, 'F01'), (315.4, 'F02'), (320.5, 'F03'), (325.5, 'F04'), (330.1, 'F05'), (332.9, 'F06'), (338.3, 'F07'), (342.0, 'F08'), (345.4, 'F09'),
         (348.4, 'F10'), (353.1, 'F11'), (356.2, 'F12'), (361.88, 'CH6'),
         (365.38, 'G01'), (371.7, 'G02'), (376.4, 'G03'), (385.4, 'G04'), (389.8, 'G05'), (393.1, 'G06'), (398.0, 'G07'), (403.9, 'G08'), (409.7, 'G09'),
         (413.8, 'G10'), (417.6, 'G11'), (420.0, 'G12'), (G13_T, 'G13'), (G14_T, 'G14'), (430.07, 'CH7'),
         (433.57, 'H01'), (441.4, 'H02'), (445.9, 'H03'), (449.4, 'H04'), (454.4, 'H05'), (457.1, 'H06'), (461.4, 'H07'), (465.7, 'H08'), (470.2, 'H09'),
         (477.4, 'H10'), (483.2, 'H11'), (486.0, 'H12'), (492.0, 'H13'), (494.6, 'H14'), (497.0, 'H15'), (501.7, 'H16'), (508.56, 'BLK'),
         (512.0, 'I01'), (517.8, 'I02'), (521.3, 'I03'), (527.6, 'RULE')]
TEST_END = END + TAIL


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return img(globals()[fn](t, t - a))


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
