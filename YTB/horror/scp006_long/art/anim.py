"""The paper animator for SCP-006 THE FOUNTAIN OF YOUTH (long-form, 16:9, 1920x1080). Pieces from sets.py.
Engine from episodes 2 to 5 (compose, draw, glow, grade, text). Shots follow ../shotlist.txt; times come from the narration
(../voice/layout_en.json, words_en.json). Never the same move twice in a row. Green-blue glow = the water, red = the burn room.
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




# ---------------------------------------------------------------- shared helpers for SCP-006
RED_L, AQUA = (255, 46, 34), (120, 240, 220)
NIGHT = np.array([0.55, 0.6, 0.8], np.float32); COOL = np.array([0.86, 0.92, 1.0], np.float32); WARM = (255, 220, 160)
DUSK = np.array([1.0, 0.86, 0.86], np.float32); UNDER = np.array([0.8, 1.0, 0.98], np.float32)
SPRING_C = (960, 700); WATER_Y = 710; NOZZ = [(150, 300), (1770, 300), (150, 860), (1770, 860)]
FLOOD = [(260, 330), (1660, 330), (960, 250)]


def T(w, after): return W_(w, after) - 0.05
def flick(t, f=9.0): return 0.85 + 0.15 * (math.sin(t * f) * math.sin(t * f * 0.37) > -0.3)


def bigwords(t, t0, s, col=(236, 230, 216), size=150):
    cv = blank(); k = slam(t, t0, 0.12)
    text(cv, CAM0, 960, 540, s, size * lerp(1.3, 1.0, k), col, FI, alpha=k)
    return grade(arr(cv), t, vig=0.9, shake=5 * pulse(t, t0, t0 + 0.2))


def xstamp(a, cam, name, t, t0, x=960, y=540, s1=1.0):
    cv = img(a).convert('RGBA'); k = slam(t, t0)
    if k: put_piece(cv, 'file', name, cam, dx=x - 960, dy=y - 540, s=lerp(1.4, 1.0, k) * s1, alpha=k)
    return arr(cv)


def springv(t, cam, diver=False, leaf=None, bub=None, dim=0.0, torch=0.0, rings=True):
    """leaf: (drop 0..1, green 0..1); bub: 0..1 the bubble rising to the surface"""
    pcs = []
    if rings: pcs.append(P('rings', s=1.0 + 0.04 * math.sin(t * 1.3), pivot=(960, 712), alpha=0.6 + 0.3 * math.sin(t * 0.9)))
    if leaf is not None:
        dr, g = leaf; dy = lerp(-260, 0, ease(dr)) + 3 * math.sin(t * 1.7); dx = lerp(-60, 0, ease(dr)); rot = lerp(-30, 4 * math.sin(t), ease(dr))
        pcs += [P('leaf_dead', dx=dx, dy=dy, rot=rot, pivot=(1150, 700), alpha=1 - g), P('leaf_green', dx=dx, dy=dy, rot=rot, pivot=(1150, 700), alpha=g)]
    if diver: pcs += [P('diver', dy=4 * math.sin(t * 1.1)), P('water_front')]
    if bub is not None and 0 < bub < 1: pcs.append(P('bubble', dy=lerp(60, -10, bub), alpha=1 - ramp(bub, 0.85, 1.0)))
    a = arr(compose('spring', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 730, 520, 1.0 - dim), (960, 300, 900, 0.25)], cam, amb=0.12 * (1 - dim))
    glow(a, 960, 730, 160, AQUA, (0.5 + 0.08 * math.sin(t * 2)) * (1 - dim), c); glow(a, 960, 730, 420, AQUA, 0.15 * (1 - dim), c)
    for i, (x, y) in enumerate(((300, 90), (1620, 90))):
        if torch: glow(a, x, y, 40, WARM, 0.7 * torch * flick(t + i), c); glow(a, lerp(x, 960, 0.5), 500, 260, WARM, 0.12 * torch, c)
    return a


def plantv(t, cam, gate=0.0, workers=1.0, dim=0.0):
    pcs = [P('sign'), P('workers', alpha=workers, dx=6 * math.sin(t * 0.3)), P('gate', dx=-240 * ease(gate)), P('fence')]
    a = arr(compose('plant', cam, pcs)) * DUSK * (1 - 0.5 * dim); c = clamp(cam)
    for i, (x, y) in enumerate(FLOOD): glow(a, x, y, 50, WARM, 0.6 * flick(t + i * 3), c); glow(a, x, y + 300, 240, WARM, 0.1, c)
    return a


def insidev(t, cam):
    a = arr(compose('inside', cam, [])); c = clamp(cam)
    a = lightmul(a, [(960, 820, 320, 1.0), (960, 200, 600, 0.3)], cam, amb=0.25)
    glow(a, 960, 800, 180, AQUA, 0.45 + 0.08 * math.sin(t * 2), c); return a


def mapv(cam, pcs): return arr(compose('map', cam, pcs)) * np.array([1.0, 0.97, 0.9], np.float32)
def filev(cam, pcs): return arr(compose('file', cam, pcs))


def labv(t, cam, shrink=0.0):
    pcs = [P(f'bloom_{i}', s=max(0.02, 1 - ease(ramp(shrink, i * 0.15, 0.6 + i * 0.15))), pivot=xy) for i, xy in enumerate(((560, 630), (960, 650), (1360, 630)))]
    pcs += [P('lizard', dy=2 * math.sin(t * 2)), P('bird', rot=2 * math.sin(t * 3), pivot=(1630, 1000))]
    return arr(compose('lab', cam, pcs))


def chimpv(t, cam, young=0.0):
    pcs = [P('bowl'), P('old', alpha=1 - young, dy=3 * math.sin(t * 0.8)), P('young', alpha=young, dy=3 * math.sin(t * 0.8)), P('bars')]
    a = arr(compose('chimp', cam, pcs))
    return lightmul(a, [(900, 400, 600, 1.0)], cam, amb=0.25)


def briefv(t, cam, alarm=0.0):
    a = arr(compose('brief', cam, [P('screen'), P('commander'), P('staff', dy=2 * math.sin(t * 0.7))]))
    a = lightmul(a, [(960, 360, 700, 1.0)], cam, amb=0.35)
    if alarm: a = a * (1 + 0.3 * alarm * float(math.sin(t * 9) > 0) * np.array([1.0, 0.15, 0.15], np.float32))
    return a


def suitv(t, cam, glove=False):
    a = arr(compose('suit', cam, [P('glove')] if glove else [P('diver')]))
    return lightmul(a, [(960, 400, 700, 1.0)], cam, amb=0.35) * COOL


def poolv(t, cam, ddy=0.0, bub=None):
    pcs = [P('surface', dx=20 * math.sin(t * 0.7)), P('diver', dy=ddy + 5 * math.sin(t * 0.6), rot=1.5 * math.sin(t * 0.4))]
    if bub is not None and 0 < bub < 1: pcs.append(P('bubble', dy=lerp(0, -560, ease(bub)), dx=10 * math.sin(t * 5)))
    return arr(compose('pool', cam, pcs)) * UNDER


def facev(t, cam, name, shake=0.0, under=False):
    a = arr(compose('faces', cam, [P(name, dx=shake * math.sin(t * 37), dy=shake * math.sin(t * 29) + 3 * math.sin(t * 0.9))]))
    a = lightmul(a, [(960, 420, 420, 1.0)], cam, amb=0.25)
    return a * UNDER if under else a


def carryv(t, cam, walk=0.0):
    a = arr(compose('carry', cam, [P('guards', s=lerp(1.25, 0.55, ease(walk)), dy=lerp(60, -320, ease(walk)) + 4 * abs(math.sin(t * 4)))]))
    a = lightmul(a, [(960, 300, 700, 0.9)], cam, amb=0.25); c = clamp(cam)
    for x, y in ((880, 560), (1040, 560)): glow(a, x, y, 14, WARM, 0.8, c)
    return a


def doorv(t, cam, lever=0.0, bulb=1.0):
    a = arr(compose('door', cam, [P('lever', rot=-70 * ease(lever)), P('guard')]))
    a = lightmul(a, [(960, 300, 600, 0.9)], cam, amb=0.3); c = clamp(cam)
    glow(a, 960, 170, 30, RED_L, 0.9 * bulb, c); glow(a, 960, 170, 160, RED_L, 0.2 * bulb, c); return a


def burnv(t, cam, who='diver_wait', pilot=0.0, fire=0.0, guard=1.0, sway=0.0):
    pcs = []
    if who: pcs.append(P(who, dx=sway * math.sin(t * 1.6)))
    if guard: pcs.append(P('guard', alpha=guard))
    if pilot: pcs.append(P('pilot', alpha=pilot))
    if fire: pcs.append(P('fire', alpha=min(1, fire), s=lerp(0.6, 1.05, ease(min(1, fire))) + 0.03 * math.sin(t * 20), pivot=(960, 580)))
    a = arr(compose('burn', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(820, 420, 520, 0.9), (1480, 150, 200, 0.5)], cam, amb=0.22)
    glow(a, 1480, 150, 26, RED_L, 0.9, c); glow(a, 820, 300, 500, RED_L, 0.08, c)
    for x, y in NOZZ:
        if pilot: glow(a, x, y, 24, (120, 170, 255), 0.8 * pilot * flick(t + x), c)
    if fire: a = a * (1 + 0.9 * min(1, fire) * np.array([1.0, 0.45, 0.1], np.float32)); glow(a, 820, 600, 700, (255, 150, 40), 0.5 * min(1, fire), c)
    return a


def glovev(t, cam, bub=0.0):
    pcs = [P('hand', dx=3 * math.sin(t * 0.8))]
    if bub > 0: pcs.append(P('bubble', dy=lerp(0, -520, ease(bub)), dx=8 * math.sin(t * 6), s=lerp(0.6, 1.0, ramp(bub, 0, 0.2)), pivot=(1060, 470)))
    return arr(compose('glove', cam, pcs)) * UNDER


def handv(t, cam, scar=1.0):
    a = arr(compose('hand', cam, [P('hand'), P('scar', alpha=scar)]))
    return lightmul(a, [(800, 500, 600, 1.0)], cam, amb=0.3)


def o5v(t, cam, young=0.0, boss=1.0, can=1.0, council=1.0):
    pcs = [P('screen'), P('council', alpha=council)]
    if boss: pcs += [P('boss_old', alpha=boss * (1 - young)), P('boss_young', alpha=boss * young), P('can', alpha=can, dy=80 * (1 - young))]
    pcs.append(P('table'))
    a = arr(compose('o5', cam, pcs))
    return lightmul(a, [(960, 300, 800, 1.0)], cam, amb=0.4)


def tick_page(cam, n, t, times):
    pcs = [P('labsheet')] + [P(f'tick_{i}', alpha=slam(t, times[i], 0.15)) for i in range(n)]
    return filev(cam, pcs)


def memo(cam, hl=None, k=1.0, extra=()):
    pcs = [P('cork'), P('memo')]
    if hl is not None: pcs.append(P(hl, alpha=0.35 * k))
    return filev(cam, pcs + list(extra))


# ================================================================ COLD OPEN (c0p1 2.5-24.0, c0p2 25.0-40.6)
def A01(t, u):                                                          # a dead leaf drifts onto the water and turns green
    cam = lerp3((1150, 660, 2.6), (1080, 680, 1.9), ease(u / 6.5))
    a = springv(t, cam, leaf=(ramp(t, 0.6, 3.4), ease(ramp(t, 3.6, 5.6))))
    return grade(xfade(BLACK, a, ramp(t, 0.1, 1.0)), t, vig=0.9)


def A02(t, u): return grade(labv(t, lerp3((960, 640, 2.4), (960, 650, 2.8), ease(u / 2.1)), shrink=ramp(t, 6.8, 8.4)), t)                    # it repairs your cells
def A03(t, u): return grade(handv(t, lerp3((760, 500, 2.0), (730, 480, 2.6), ease(u / 2.3)), scar=1 - ramp(t, 9.2, 10.8)), t)                # it heals your wounds


def A04(t, u):                                                          # almost impossible to make sick
    return grade(tick_page(lerp3((960, 540, 1.1), (900, 640, 1.5), ease(u / 4.1)), 4, t, (11.4, 12.2, 13.0, 13.9)), t, shake=2 * pulse(t, 13.9, 14.05))


def A05(t, u):                                                          # the Foundation calls it Safe
    t0 = T('safe', 15); cv = compose('file', lerp3((960, 540, 1.0), (960, 600, 1.2), ease(u / 3.4)), [P('folder'), P('folder_logo')])
    stamp_on(cv, 'st_safe', t, t0, pivot=(960, 700)); return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.25))


def A06(t, u):                                                          # locked in a room, studied, and killed
    t0 = T('killed', 18); cam = lerp3((960, 540, 1.0), (900, 560, 1.25), ease(u / 6.2))
    a = burnv(t, cam, who=None, guard=float(t > 20.6))
    return grade(xstamp(a, cam, 'st_contact', t, t0, 960, 540), t, shake=7 * pulse(t, t0, t0 + 0.3))


def A07(t, u): return grade(briefv(t, lerp3((960, 380, 1.6), (960, 380, 2.0), ease(u / 4.2))), t)                                            # told it is poison


def A08(t, u):                                                          # they are not told the truth: the 006-A tab, circled
    k = ease(ramp(t, 29.4, 30.4))
    return grade(filev(lerp3((960, 700, 1.4), (1100, 840, 1.9), ease(u / 2.0)), [P('clip'), P('tab'), P('circle_tab', dx=394, dy=-130, sx=max(0.01, k), pivot=(720, 1010))]), t)


def A09(t, u): return grade(springv(t, lerp3((960, 600, 1.0), (960, 700, 1.7), ease(u / 4.1)), dim=0.2), t)                                # the truth is the dangerous part


def A10(t, u):                                                          # the title over the spring's ghost
    bg = springv(t, (960, 560, 1.05)) * 0.22; cv = img(bg).convert('RGBA')
    stamp_on(cv, 'st_title', t, 35.2)
    return grade(xfade(arr(cv), BLACK, ramp(t, 40.0, 40.63)), t, vig=0.9, shake=7 * pulse(t, 35.2, 35.5))


def CH1(t, u): return card(t, 1, 'THE FACTORY THAT MAKES NOTHING', 40.63, 44.63)


# ================================================================ CHAPTER 1 (c1p1 44.6-61.9, c1p2 62.9-68.6, c1p3 69.6-99.4)
def B01(t, u):                                                          # sixty kilometres west of Astrakhan: the pin drops
    k = ease(ramp(t, 45.4, 46.2)); d = ease(ramp(t, 46.4, 47.4))
    return grade(mapv(lerp3((960, 540, 1.0), (900, 560, 1.6), ease(u / 3.0)), [P('labels'), P('dist', alpha=d), P('pin', dy=lerp(-300, 0, k), alpha=k)]), t)


def B02(t, u): return grade(plantv(t, lerp3((960, 560, 1.4), (960, 540, 1.0), ease(u / 2.4))), t)                                           # a chemical factory
def B03(t, u): return grade(plantv(t, path(t, [(50.0, (920, 640, 2.2)), (51.7, (920, 260, 2.2))])), t)                                     # chimneys
def B04(t, u): return grade(plantv(t, lerp3((300, 880, 2.2), (620, 880, 2.2), ease(u / 1.8))), t)                                           # fences
def B05(t, u): return grade(plantv(t, lerp3((520, 700, 2.4), (1300, 700, 2.4), ease(u / 5.7))), t)                                          # workers
def B06(t, u): return grade(insidev(t, (960, 540, 1.0)), t)                                                                                 # it does not make anything (locked off)
def B07(t, u): return grade(insidev(t, lerp3((960, 560, 1.0), (960, 800, 2.6), ease(u / 3.5))), t)                                          # built on top of one thing


def B08(t, u):                                                          # a very small spring: pull back to reveal it
    return grade(xfade(WHITE * 0.4, springv(t, lerp3((960, 720, 2.6), (960, 600, 1.05), ease(u / 3.3))), ramp(t, 66.2, 66.7)), t)


def B09(t, u):                                                          # known since the nineteenth century
    k = slam(t, T('nineteenth', 69), 0.15)
    return grade(mapv(lerp3((700, 420, 1.3), (500, 380, 1.7), ease(u / 4.4)), [P('labels'), P('pin'), P('date_0', alpha=k, s=lerp(1.3, 1, k), pivot=(390, 300))]), t)


def B10(t, u):                                                          # until 1991
    t2 = T('1991', 74); k1 = slam(t, 74.0, 0.15); k2 = slam(t, t2, 0.15)
    return grade(mapv(lerp3((500, 420, 1.7), (420, 460, 2.0), ease(u / 4.0)), [P('labels'), P('pin'), P('date_0'), P('date_1', alpha=k1),
                                                                               P('date_2', alpha=k2, s=lerp(1.4, 1, k2), pivot=(390, 540))]), t, shake=3 * pulse(t, t2, t2 + 0.2))


def B11(t, u):                                                          # one reason: political reasons
    t0 = T('political', 80); k = ease(ramp(t, t0, t0 + 0.8)); cam = lerp3((960, 520, 1.3), (900, 540, 1.7), ease(u / 5.5))
    cv = compose('file', cam, [P('page'), P('ul_political', sx=max(0.01, k), pivot=(578, 554))]); stamp_on(cv, 'st_political', t, t0 + 0.6, cam=clamp(cam), pivot=(1100, 760))
    return grade(arr(cv), t, shake=5 * pulse(t, t0 + 0.6, t0 + 0.85))


def B12(t, u): return bigwords(t, 83.6, '1991', col=(220, 40, 36), size=260)                                                                # think about the year


def B13(t, u):                                                          # the Soviet Union fell apart: the red star cracks
    t0 = T('fell', 86) - 0.2; k = ease(ramp(t, t0, t0 + 0.7))
    pcs = [P('labels'), P('pin', alpha=0.5)]
    if t < t0: pcs.append(P('x_star'))
    else: pcs += [P('x_star_l', dx=-170 * k, dy=90 * k, rot=-22 * k), P('x_star_r', dx=170 * k, dy=140 * k, rot=26 * k)]
    return grade(mapv(lerp3((1300, 380, 1.4), (1450, 340, 1.8), ease(u / 3.8)), pcs), t, shake=6 * pulse(t, t0, t0 + 0.3))


def B14(t, u): return grade(plantv(t, lerp3((960, 520, 1.25), (960, 540, 1.0), ease(u / 6.0)), workers=0, dim=0.4) * np.array([1.05, 0.95, 0.8], np.float32), t)   # someone else stood on it


def B15(t, u):                                                          # and the Foundation waited
    return grade(xfade(springv(t, lerp3((960, 680, 1.4), (960, 700, 1.6), ease(u / 3.5)), dim=0.15), BLACK, ramp(t, 98.6, 99.35)), t)


def CH2(t, u): return card(t, 2, 'THE WATER', 99.35, 102.85)


# ================================================================ CHAPTER 2 (c2p1 102.9-114.9, c2p2 115.9-131.7, c2p3 132.7-141.2, c2p4 142.2-153.4)
def C01(t, u): return grade(tick_page(lerp3((960, 520, 1.0), (960, 360, 1.5), ease(u / 3.8)), 0, t, ()), t)                                # 1902, someone tested it
def C02(t, u): return grade(springv(t, lerp3((900, 720, 3.0), (1000, 730, 3.4), ease(u / 2.9))), t)                                         # simple mineral water


def C03(t, u):                                                          # one unusual property: health
    t0 = T('health', 112); cam = lerp3((900, 360, 1.6), (900, 360, 1.3), ease(u / 6.2))
    cv = compose('file', cam, [P('labsheet')]); stamp_on(cv, 'st_health', t, t0, cam=clamp(cam), pivot=(1100, 420))
    return grade(arr(cv), t, shake=4 * pulse(t, t0, t0 + 0.2))


def C04(t, u): return grade(tick_page(lerp3((800, 500, 2.0), (880, 500, 2.3), ease(u / 5.3)), 1, t, (T('dna', 115) + 0.3,)), t)            # DNA repairs itself
def C05(t, u): return grade(tick_page(lerp3((880, 600, 2.3), (820, 600, 2.0), ease(u / 2.2)), 2, t, (0, T('cells', 121) + 0.2)), t)        # cells divide faster
def C06(t, u): return grade(handv(t, lerp3((720, 470, 2.6), (760, 500, 2.0), ease(u / 2.7)), scar=1 - ramp(t, 123.6, 125.0)), t)            # wounds close


def C07(t, u):                                                          # frighteningly effective
    t3 = T('frighteningly', 126)
    return grade(tick_page(lerp3((960, 540, 1.2), (880, 800, 2.2), ease(u / 6.6)), 4, t, (0, 0, 126.6, t3)), t, shake=3 * pulse(t, t3, t3 + 0.2))


def C08(t, u): return grade(labv(t, lerp3((960, 640, 1.2), (960, 640, 1.6), ease(u / 5.7)), shrink=ramp(t, 135.6, 137.6)), t)               # bacteria destroyed at once
def C09(t, u): return grade(labv(t, path(t, [(138.2, (420, 960, 2.4)), (139.6, (420, 960, 2.4)), (140.3, (1630, 880, 2.4)), (142.0, (1630, 880, 2.6))]), shrink=1), t)   # reptiles and birds
def C10(t, u): return grade(chimpv(t, lerp3((900, 500, 1.15), (900, 440, 1.4), ease(u / 3.6)), young=ease(ramp(t, 143.4, 145.0))), t)       # the primates got it all
def C11(t, u): return grade(chimpv(t, lerp3((900, 300, 1.6), (900, 290, 2.6), ease(u / 4.7)), young=1.0), t)                                # the file never says


def C12(t, u):                                                          # it has been tested on people
    t0 = T('tested', 150) + 0.3; cv = compose('file', lerp3((960, 540, 1.15), (960, 540, 1.0), ease(u / 3.1)), [P('labsheet')])
    stamp_on(cv, 'st_tested', t, t0, pivot=(960, 640))
    return grade(xfade(arr(cv), BLACK, ramp(t, 152.9, 153.42)), t, shake=6 * pulse(t, t0, t0 + 0.3))


def CH3(t, u): return card(t, 3, 'THE LIE', 153.42, 156.92)


# ================================================================ CHAPTER 3 (c3p1 156.9-175.0, c3p2 176.0-182.6, c3p3 183.6-202.5, c3p4 203.5-220.3)
def D01(t, u): return grade(memo(lerp3((960, 540, 1.3), (960, 540, 1.0), ease(u / 3.3))), t)                                               # how it is contained
def D02(t, u): return grade(memo(lerp3((900, 420, 1.6), (960, 520, 1.9), ease(u / 3.9))), t)                                               # none of it keeps anyone safe
def D03(t, u): return grade(briefv(t, lerp3((960, 820, 1.3), (960, 760, 1.6), ease(u / 6.1))), t)                                          # not for staff safety
def D04(t, u): return grade(springv(t, lerp3((960, 560, 1.6), (960, 600, 1.25), ease(u / 5.7)), diver=True, torch=1.0, dim=0.15), t)        # hide what the water does
def D05(t, u): return grade(suitv(t, path(t, [(175.9, (960, 300, 2.2)), (179.9, (960, 860, 1.8))])), t)                                    # a sealed suit
def D06(t, u): return grade(poolv(t, lerp3((960, 420, 1.0), (960, 480, 1.3), ease(u / 3.6)), ddy=lerp(-500, 0, ease(ramp(t, 179.9, 182.4)))), t)   # into a pool


def D07(t, u):                                                          # a single bubble means a leak
    return grade(poolv(t, path(t, [(183.5, (960, 380, 2.4)), (185.6, (1000, 700, 2.4)), (188.8, (1000, 520, 1.8))]), bub=ramp(t, 184.6, 187.8)), t)


def D08(t, u): return grade(briefv(t, lerp3((960, 560, 1.0), (1100, 560, 1.2), ease(u / 2.6))), t)                                         # the staff are briefed
def D09(t, u): return grade(filev(lerp3((960, 400, 1.6), (960, 480, 1.2), ease(u / 4.8)), [P('clip')]), t)                                 # briefing B or C


def D10(t, u):                                                          # the true briefing is called A: the tab slides out
    k = ease(ramp(t, 196.6, 197.6)); c = ease(ramp(t, 198.0, 198.8))
    return grade(filev(lerp3((1000, 760, 1.4), (1200, 860, 2.2), ease(u / 3.7)), [P('tab', dx=lerp(-200, 0, k)), P('clip'), P('circle_tab', dx=394, dy=-130, sx=max(0.01, c), pivot=(720, 1010))]), t)


def D11(t, u): return grade(o5v(t, lerp3((960, 560, 1.0), (960, 540, 1.15), ease(u / 3.5)), boss=0, council=ramp(t, 200.0, 201.2)), t)      # only the O5 Council
def D12(t, u): return grade(facev(t, lerp3((900, 420, 1.4), (880, 440, 1.8), ease(u / 5.5)), 'commander'), t)                              # the commander calls a code
def D13(t, u): return bigwords(t, 209.2, 'PROCEDURE 006-Xi-12', col=(220, 40, 36), size=130)
def D14(t, u): return grade(briefv(t, lerp3((960, 380, 1.4), (960, 380, 1.7), ease(u / 5.5)), alarm=ramp(t, 213.6, 214.2)), t)              # they believe it, and they run


def D15(t, u):                                                          # it is a cover story
    t0 = T('cover', 218); cv = compose('file', (960, 540, 1.1), [P('clip')]); stamp_on(cv, 'st_cover', t, t0, cam=(960, 540, 1.1), pivot=(960, 420))
    return grade(xfade(arr(cv), BLACK, ramp(t, 219.8, 220.25)), t, shake=6 * pulse(t, t0, t0 + 0.3))


def CH4(t, u): return card(t, 4, 'WHAT HAPPENS IF IT TOUCHES YOU', 220.25, 223.75)


# ================================================================ CHAPTER 4 (c4p1 223.8-238.7, c4p2 239.7-253.6, c4p3 254.6-259.4, c4p4 260.4-284.2)
def E01(t, u):                                                          # three members of the O5 Council
    t3 = T('three', 224); c = ease(ramp(t, t3, t3 + 0.8))
    return grade(memo(lerp3((960, 560, 1.3), (1000, 620, 1.9), ease(u / 5.8)), 'hl_2', ramp(t, 224.2, 225.0), [P('circle', sx=max(0.01, c), pivot=(870, 602))]), t)


def E02(t, u): return bigwords(t, 229.7, 'NOT ONE.')
def E03(t, u): return bigwords(t, 231.0, 'THREE.', col=(220, 40, 36), size=220)
def E04(t, u): return grade(o5v(t, lerp3((960, 600, 1.3), (960, 560, 1.0), ease(u / 3.0)), boss=0), t)                                     # the highest people
def E05(t, u): return grade(carryv(t, (960, 560, 1.0), walk=ramp(t, 235.4, 239.4)), t)                                                     # sealed, under armed guard
def E06(t, u): return grade(memo(lerp3((960, 720, 1.8), (960, 780, 2.2), ease(u / 3.1)), 'hl_3', ramp(t, 239.9, 240.6)), t)                # the last rule
def E07(t, u): return grade(doorv(t, lerp3((960, 520, 1.0), (960, 480, 1.3), ease(u / 4.5))), t, shake=4 * pulse(t, 242.9, 243.1))          # confined
def E08(t, u): return grade(burnv(t, lerp3((1480, 420, 3.0), (1480, 420, 2.4), ease(u / 4.1)), who=None), t)                               # studied (the guard at the porthole)


def E09(t, u):                                                          # and then terminated
    t0 = T('terminated', 251); a = burnv(t, (960, 540, 1.0), who=None) * lerp(1.0, 0.35, ramp(t, t0 - 0.3, t0))
    return grade(xstamp(a, CAM0, 'st_contact', t, t0), t, shake=7 * pulse(t, t0, t0 + 0.3))


def E10(t, u): return grade(memo(lerp3((960, 780, 2.0), (900, 800, 2.6), ease(u / 3.5)), 'hl_3', 1.0), t)                                  # which method works best


def E11(t, u):                                                          # incineration: the empty room fills with fire
    t0 = T('incineration', 258)
    return grade(burnv(t, (960, 540, 1.05), who=None, guard=0, pilot=ramp(t, t0 - 0.6, t0 - 0.3), fire=ramp(t, t0, t0 + 0.4)), t, shake=6 * pulse(t, t0, t0 + 0.3))


def E12(t, u):                                                          # a full report, not in the file
    t0 = T('report', 262) + 1.6; cam = lerp3((960, 840, 2.0), (960, 760, 1.5), ease(u / 5.1))
    a = memo(cam, 'hl_ref', ramp(t, 260.6, 261.4))
    return grade(xstamp(a, cam, 'st_missing', t, t0, 1060, 800, 0.7), t, shake=5 * pulse(t, t0, t0 + 0.25))


def E13(t, u):                                                          # the very top of the page: the founder's line, underlined
    t0 = T('founder', 271) - 1.2; k = ease(ramp(t, t0, t0 + 1.4))
    return grade(filev(path(t, [(265.3, (960, 540, 1.0)), (268.5, (950, 190, 2.15)), (276.5, (950, 180, 2.3))]), [P('page'), P('ul_head', sx=max(0.01, k), pivot=(556, 164))]), t)


def E14(t, u): return grade(springv(t, lerp3((960, 720, 2.6), (960, 720, 3.0), ease(u / 1.4))), t)                                          # safe water
def E15(t, u): return grade(burnv(t, lerp3((960, 600, 1.4), (960, 560, 1.2), ease(u / 3.0)), who=None, guard=0, pilot=1, fire=0.8 + 0.2 * math.sin(t * 6)), t)   # fire


def E16(t, u):                                                          # and the file never says who drinks it
    a = filev(lerp3((960, 540, 1.2), (960, 540, 1.0), ease(u / 3.3)), [P('folder'), P('folder_logo')])
    return grade(xfade(a, BLACK, ramp(t, 283.6, 284.2)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 284.2, 287.7)


# ================================================================ CHAPTER 5 (c5p1 287.7-305.5, c5p2 306.5-314.6, c5p3 315.6-326.3)
def F01(t, u):                                                          # this is not in the file: the page goes blank, the stamp
    cv = compose('file', (960, 540, 1.05), [P('blank'), P('page', alpha=1 - ramp(t, 287.9, 289.0))]); stamp_on(cv, 'st_notfile', t, 289.6, pivot=(960, 600))
    return grade(arr(cv), t, shake=6 * pulse(t, 289.6, 289.9))


def F02(t, u): return grade(filev(lerp3((960, 540, 1.0), (960, 600, 1.3), ease(u / 5.4)), [P('blank')]), t)                                # the question it won't answer
def F03(t, u): return grade(burnv(t, lerp3((960, 560, 1.0), (960, 540, 1.2), ease(u / 5.1)), who=None, guard=0, pilot=ramp(t, 297.0, 297.6)), t)   # why burn someone
def F04(t, u): return grade(springv(t, lerp3((1150, 690, 2.6), (1150, 690, 2.9), ease(u / 2.2)), leaf=(1, 1)), t)                           # not because it hurts them
def F05(t, u): return grade(facev(t, lerp3((960, 470, 1.5), (960, 460, 1.9), ease(u / 2.9)), 'visor_afraid'), t)                            # because they would know
def F06(t, u): return grade(briefv(t, lerp3((700, 760, 1.3), (1200, 760, 1.3), ease(u / 4.6))), t)                                          # they believe they guard poison
def F07(t, u): return grade(springv(t, lerp3((960, 600, 1.2), (960, 560, 1.7), ease(u / 4.5)), diver=True, torch=1.0, dim=0.1), t)          # if one felt it work
def F08(t, u): return grade(carryv(t, (960, 560, 1.15), walk=0.2 + 0.5 * ramp(t, 315.5, 319.5)), t)                                         # to sign for a bottle


def F09(t, u):                                                          # three of the most powerful people
    c = ease(ramp(t, 319.8, 320.6))
    return grade(memo(lerp3((1000, 620, 2.2), (1000, 610, 2.6), ease(u / 4.0)), extra=[P('circle', sx=max(0.01, c), pivot=(870, 602))]), t)


def F10(t, u):                                                          # unless they are the ones it is for: eyes in the dark
    a = o5v(t, lerp3((960, 560, 1.2), (960, 520, 1.0), ease(u / 2.9)), boss=0) * lerp(0.2, 0.9, ramp(t, 323.6, 324.6))
    return grade(xfade(a, BLACK, ramp(t, 325.7, 326.3)), t)


def CH6(t, u): return card(t, 6, 'ONE BUBBLE', 326.3, 329.8)


# ================================================================ CHAPTER 6 (c6p1 329.8-345.8 ... c6p6 373.5-383.9)
def G01(t, u): return grade(suitv(t, lerp3((960, 560, 1.0), (960, 400, 1.6), ease(u / 3.7))), t)                                           # one diver
def G02(t, u): return grade(poolv(t, lerp3((960, 480, 1.0), (960, 460, 1.2), ease(u / 2.9))), t)                                           # a hundred times
def G03(t, u): return grade(poolv(t, path(t, [(336.4, (900, 300, 2.6)), (338.2, (1040, 560, 2.6)), (340.0, (960, 800, 2.6))])), t)       # watched for bubbles
def G04(t, u): return grade(facev(t, lerp3((960, 470, 1.6), (960, 470, 1.8), ease(u / 2.2)), 'visor_calm', under=True), t)                  # never any
def G05(t, u): return grade(springv(t, lerp3((960, 580, 1.0), (960, 560, 1.5), ease(u / 4.5)), diver=True, torch=1.0), t)                   # that night, the sample


def G06(t, u):                                                          # one bubble rose from her glove (silence first)
    return grade(glovev(t, lerp3((1000, 560, 1.5), (1060, 420, 1.9), ease(u / 2.8)), bub=ramp(t, 347.6, 349.6)), t)


def G07(t, u): return grade(facev(t, (960, 470, 1.9), 'visor_afraid', shake=2.0, under=True), t)                                           # HOLD on her visor
def G08(t, u): return grade(facev(t, lerp3((880, 440, 1.8), (900, 430, 2.2), ease(u / 2.4)), 'commander'), t)                              # the commander says it
def G09(t, u): return bigwords(t, 352.9, 'PROCEDURE 006-Xi-12', col=(220, 40, 36), size=130)


def G10(t, u):                                                          # locked in a steel room (the door slams)
    return grade(burnv(t, lerp3((960, 560, 1.0), (900, 560, 1.15), ease(u / 2.6)), who='diver_wait', guard=float(t > 359.0)), t, shake=8 * pulse(t, 357.6, 357.8))


def G11(t, u): return grade(burnv(t, path(t, [(360.1, (840, 500, 1.6)), (362.4, (840, 900, 1.6))]), who='diver_look'), t)                  # a grate
def G12(t, u): return grade(burnv(t, lerp3((500, 980, 2.6), (1200, 980, 2.6), ease(u / 2.3)), who='diver_look'), t)                        # ash
def G13(t, u): return grade(burnv(t, lerp3((1000, 990, 2.8), (1040, 1000, 4.2), ease(u / 3.6)), who='diver_look'), t)                      # small white pieces
def G14(t, u): return grade(facev(t, lerp3((960, 470, 1.6), (960, 470, 1.75), ease(u / 3.1)), 'open_afraid', shake=1.0) * COOL, t)          # she waited
def G15(t, u): return grade(burnv(t, (960, 540, 1.0), who='diver_wait'), t)                                                                # it never did (locked off)
def G16(t, u): return grade(handv(t, lerp3((760, 500, 2.0), (730, 480, 2.8), ease(u / 4.3)), scar=1 - ramp(t, 374.4, 376.8)), t)           # the scar fades
def G17(t, u): return grade(facev(t, lerp3((960, 480, 1.5), (960, 470, 1.9), ease(u / 3.4)), 'open_shut'), t)                              # the deepest breath


def G18(t, u):                                                          # and she understood
    a = facev(t, lerp3((960, 470, 1.9), (960, 460, 2.2), ease(u / 2.8)), 'open_afraid')
    return grade(xfade(a, BLACK, ramp(t, 383.3, 383.89)), t)


def CH7(t, u): return card(t, 7, 'FOREVER', 383.89, 387.39)


# ================================================================ CHAPTER 7 (c7p1 387.4-389.6 ... c7p5 408.1-411.7)
def H01(t, u): return grade(springv(t, lerp3((960, 700, 1.8), (960, 680, 1.4), ease(u / 3.0))), t)                                          # it was never poison
def H02(t, u): return grade(carryv(t, lerp3((960, 560, 1.0), (960, 540, 1.3), ease(u / 4.2)), walk=0.4 + 0.6 * ramp(t, 390.4, 394.4)), t)  # to a room few have seen
def H03(t, u): return grade(o5v(t, lerp3((960, 560, 1.0), (1060, 400, 1.5), ease(u / 3.5)), young=0.0), t)                                  # they drink it


def H04(t, u):                                                          # so they never grow old: the stooped outline straightens
    return grade(o5v(t, lerp3((1000, 420, 1.5), (960, 480, 1.2), ease(u / 3.1)), young=ease(ramp(t, 398.4, 399.8))), t)


def H05(t, u): return grade(doorv(t, lerp3((1500, 520, 1.6), (1440, 500, 2.0), ease(u / 3.1))), t)                                           # the rule is so strict


def H06(t, u):                                                          # anyone who finds out: the lever
    t0 = T('terminated', 404)
    return grade(doorv(t, lerp3((1440, 500, 2.0), (1440, 500, 2.4), ease(u / 3.6)), lever=ramp(t, t0, t0 + 0.4)), t, shake=4 * pulse(t, t0 + 0.3, t0 + 0.5))


def H07(t, u):                                                          # healthier than ever: blue pilots, her face, then fire
    p = ramp(t, 408.1, 408.6); f = ramp(t, 410.4, 411.2)
    a = burnv(t, lerp3((860, 420, 2.0), (840, 400, 2.4), ease(u / 4.7)), who='diver_shut', pilot=p, fire=f)
    return grade(xfade(a, BLACK, ramp(t, 411.8, 412.6)), t, shake=4 * pulse(t, 410.4, 410.7))


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ END (c8p1 415.2-435.4)
def I01(t, u):                                                          # the file still calls it Safe
    cv = compose('file', lerp3((960, 540, 1.05), (960, 580, 1.2), ease(u / 2.0)), [P('folder'), P('folder_logo')]); stamp_on(cv, 'st_safe', t, 415.6, pivot=(960, 700))
    return grade(xfade(BLACK, arr(cv), ramp(t, 415.16, 415.6)), t)


def I02(t, u): return grade(springv(t, lerp3((960, 600, 1.1), (960, 660, 1.4), ease(u / 3.2))), t)                                          # for the water, it is
def I03(t, u): return grade(handv(t, lerp3((800, 520, 1.6), (780, 500, 1.9), ease(u / 2.9)), scar=0), t)                                    # not what it does to your body
def I04(t, u): return grade(glovev(t, lerp3((1060, 460, 2.2), (1000, 520, 1.6), ease(u / 4.1))), t)                                         # what you learn when it touches you


def I05(t, u):                                                          # check your suit: the spring alone, one bubble rising
    a = springv(t, lerp3((960, 640, 1.2), (990, 690, 2.4), ease(u / 8.5)), bub=ramp(t, 430.0, 434.5))
    return grade(xfade(a, BLACK, ramp(t, 435.4, 436.2)), t, vig=0.95)


RULE_T = 437.0


def RULE(t, u):                                                         # RULE 006
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 006', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER LET IT TOUCH YOU.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (6.5, 'A02'), (8.6, 'A03'), (10.9, 'A04'), (15.0, 'A05'), (18.4, 'A06'), (24.6, 'A07'), (28.8, 'A08'), (30.8, 'A09'), (34.9, 'A10'),
         (40.63, 'CH1'),
         (44.63, 'B01'), (47.6, 'B02'), (50.0, 'B03'), (51.7, 'B04'), (53.5, 'B05'), (59.2, 'B06'), (62.7, 'B07'), (66.2, 'B08'), (69.5, 'B09'), (73.9, 'B10'),
         (77.9, 'B11'), (83.4, 'B12'), (86.0, 'B13'), (89.8, 'B14'), (95.8, 'B15'), (99.35, 'CH2'),
         (102.85, 'C01'), (106.6, 'C02'), (109.5, 'C03'), (115.7, 'C04'), (121.0, 'C05'), (123.2, 'C06'), (125.9, 'C07'), (132.5, 'C08'), (138.2, 'C09'), (142.0, 'C10'),
         (145.6, 'C11'), (150.3, 'C12'), (153.42, 'CH3'),
         (156.92, 'D01'), (160.2, 'D02'), (164.1, 'D03'), (170.2, 'D04'), (175.9, 'D05'), (179.9, 'D06'), (183.5, 'D07'), (188.8, 'D08'), (191.4, 'D09'), (196.2, 'D10'),
         (199.9, 'D11'), (203.4, 'D12'), (208.9, 'D13'), (213.2, 'D14'), (218.7, 'D15'), (220.25, 'CH4'),
         (223.75, 'E01'), (229.6, 'E02'), (230.9, 'E03'), (232.4, 'E04'), (235.4, 'E05'), (239.6, 'E06'), (242.7, 'E07'), (247.2, 'E08'), (251.3, 'E09'), (254.5, 'E10'),
         (258.0, 'E11'), (260.2, 'E12'), (265.3, 'E13'), (276.5, 'E14'), (277.9, 'E15'), (280.9, 'E16'), (284.2, 'CH5'),
         (287.7, 'F01'), (290.9, 'F02'), (296.3, 'F03'), (301.4, 'F04'), (303.6, 'F05'), (306.4, 'F06'), (311.0, 'F07'), (315.5, 'F08'), (319.5, 'F09'), (323.4, 'F10'),
         (326.3, 'CH6'),
         (329.8, 'G01'), (333.5, 'G02'), (336.4, 'G03'), (340.0, 'G04'), (342.2, 'G05'), (346.7, 'G06'), (349.5, 'G07'), (350.4, 'G08'), (352.8, 'G09'), (357.5, 'G10'),
         (360.1, 'G11'), (362.4, 'G12'), (364.7, 'G13'), (368.3, 'G14'), (371.4, 'G15'), (373.4, 'G16'), (377.7, 'G17'), (381.1, 'G18'), (383.89, 'CH7'),
         (387.39, 'H01'), (390.4, 'H02'), (394.6, 'H03'), (398.1, 'H04'), (401.2, 'H05'), (404.3, 'H06'), (407.9, 'H07'), (412.6, 'BLK'),
         (415.16, 'I01'), (417.2, 'I02'), (420.4, 'I03'), (423.3, 'I04'), (427.4, 'I05'), (436.2, 'BLK'), (436.6, 'RULE')]
TEST_END = END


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
