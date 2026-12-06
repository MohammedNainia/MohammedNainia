"""The paper animator for SCP-002 THE LIVING ROOM (long-form, 16:9, 1920x1080). Pieces from sets.py.
Shots follow ../shotlist.txt; times come from the narration (../voice/layout_en.json, words_en.json).
Movement rules: a new picture every sentence, never the same camera move twice in a row, the room always alive
(walls breathe, faces push out, lamps and TV flicker, bulb swings, plant curls, curtains stir, the eye blinks).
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


# ---------------------------------------------------------------- the room, alive
ROOM_ORDER = ['faces', 'figure', 'curtain_l', 'curtain_r', 'tv', 'STATIC', 'tv_face', 'books', 'plant', 'lamp1', 'hatch', 'hatch_wheel', 'rug',
              'bear', 'doll', 'ball', 'block', 'chair', 'x_chair_normal', 'beanbag', 'bb_eye', 'bb_lid', 'lamp2', 'bulb']
FURNITURE = ['curtain_l', 'curtain_r', 'tv', 'STATIC', 'books', 'plant', 'lamp1', 'rug', 'bear', 'doll', 'ball', 'block', 'chair', 'beanbag', 'bb_eye', 'bb_lid', 'lamp2', 'bulb']


def tv_static(t, k=1.0):
    def fn(cv, cam):
        r = np.random.default_rng(int(step(t, 12) * 12) + 99); d = ImageDraw.Draw(cv); z = cam[2]
        for _ in range(int(260 * k)):
            x, y = r.uniform(1062, 1186), r.uniform(494, 608); sx, sy = to_screen(x, y, cam); v = int(r.uniform(20, 170))
            d.rectangle((sx, sy, sx + 1.6 * z, sy + 1.2 * z), fill=(v, v + 16, v + 8, 255))
    return dict(fn=fn, alpha=1.0)


def eye_state(t, mode):
    """the beanbag's eye: 'open', 'shut', ('open_at', t0) or 'blink' (open, with a blink every few seconds)"""
    if mode == 'shut': return 'shut'
    if isinstance(mode, tuple): return 'open' if t >= mode[1] else 'shut'
    if mode == 'blink' and (t % 4.3) < 0.14: return 'shut'
    return 'open'


def room(t, cam, hide=(), only=None, faces=0.0, eye='blink', tvface=0.0, fig=1.0, lamps=1.0, mods=None, extra=(), breathe=1.0, chair_normal=False):
    """compose the room at time t. hide: pieces not shown; only: show only these furniture pieces; mods: name -> P kwargs"""
    mods = mods or {}; es = eye_state(t, eye); pcs = []
    for n in ROOM_ORDER:
        if n in hide or (only is not None and n in FURNITURE and n not in only): continue
        if n == 'STATIC': pcs.append(tv_static(t)); continue
        if n == 'x_chair_normal' and not chair_normal: continue
        if n == 'chair' and chair_normal: continue
        kw = dict(mods.get(n, {}))
        if n == 'faces': kw.setdefault('alpha', faces)
        elif n == 'tv_face': kw.setdefault('alpha', tvface)
        elif n == 'figure': kw.setdefault('alpha', fig)
        elif n == 'bb_lid': kw.setdefault('alpha', 1.0 if es == 'shut' else 0.0)
        elif n in ('curtain_l', 'curtain_r'): kw.setdefault('rot', wob(t, 0.13, 1.1, 0 if n == 'curtain_l' else 1.3))
        elif n == 'bulb': kw.setdefault('rot', wob(t, 0.18, 2.6))
        elif n == 'plant': kw.setdefault('rot', wob(t, 0.09, 2.2)); kw.setdefault('sy', 1 + wob(t, 0.11, 0.025))
        elif n == 'beanbag': kw.setdefault('sy', 1 + wob(t, 0.25, 0.012 * breathe))
        if kw.get('alpha', 1) <= 0: continue
        pcs.append(P(n, **kw))
    pcs += list(extra)
    bp = P('plate', sx=1 + wob(t, 0.28, 0.004 * breathe), sy=1 + wob(t, 0.28, 0.006 * breathe), pivot=(960, 470))
    cv = compose('room', cam, pcs, plate_p=bp)
    a = arr(cv); cam_ = clamp(cam)
    fl = 0.86 + 0.14 * math.sin(t * 13) * math.sin(t * 3.1)
    if 'lamp1' not in hide and (only is None or 'lamp1' in only): glow(a, 560, 352, 70, (255, 190, 130), 0.45 * lamps * fl, cam_)
    if 'lamp2' not in hide and (only is None or 'lamp2' in only): glow(a, 1790, 690, 56, (255, 190, 130), 0.4 * lamps * fl, cam_)
    if 'bulb' not in hide and (only is None or 'bulb' in only):
        r = math.radians(wob(t, 0.18, 2.6)); glow(a, 1110 - 206 * math.sin(r), 198, 40, (255, 230, 160), 0.5 * lamps, cam_)
    if 'tv' not in hide and (only is None or 'tv' in only): glow(a, 1124, 552, 70, (170, 230, 210), 0.22 + 0.1 * math.sin(t * 17), cam_)
    return a


# ---------------------------------------------------------------- the containment room
def contain(t, cam, door=0.0, pair=None, alarm=0.0, wheel=0.0, breathe=1.0, hide=(), lights=1.0):
    """door: 0 = up (open), 1 = shut. pair: (dx, alpha) or None"""
    g = 1 + wob(t, 0.3, 0.012 * breathe)
    pcs = [P('growth', sx=g, sy=1 + wob(t, 0.3, 0.018 * breathe)), P('hatch'), P('hatch_wheel', rot=wheel), P('cables')]
    pcs.append(P('door', dy=lerp(-660, 0, door)))
    pcs.append(P('alarm'))
    if pair: pcs.append(P('pair', dx=pair[0], alpha=pair[1], dy=-abs(wob(t, 1.6, 6)) if pair[2:] and pair[2] else 0))
    pcs = [p for p in pcs if p['name'] not in hide]
    a = arr(compose('containment', cam, pcs)) * lights
    cam_ = clamp(cam)
    glow(a, 1010, 560, 50, (255, 190, 130), 0.25 * lights, cam_)
    for x, y in ((1430, 470), (1480, 560), (1500, 660), (1380, 740)): glow(a, x, y, 26, (255, 220, 120), (0.25 + 0.15 * math.sin(t * 2 + x)) * lights, cam_)
    if alarm: glow(a, 170, 60, 160, (255, 40, 30), alarm, cam_)
    return a


def card(t, n, title, t0, t1):
    """a chapter card: black, CHAPTER n, the title, a red line that draws itself"""
    k = ramp(t, t0, t0 + 0.5) * (1 - ramp(t, t1 - 0.5, t1)); cv = blank(); s = lerp(1.04, 1.0, ramp(t, t0, t1))
    cam = (960, 540, s)
    text(cv, cam, 960, 440, f'CHAPTER {n}', 40, (200, 40, 36), FCB)
    text(cv, cam, 960, 540, title, 120, (236, 230, 216), FI)
    d = ImageDraw.Draw(cv); L = 520 * ease(ramp(t, t0 + 0.2, t0 + 1.2)); d.rectangle((960 - L, 620, 960 + L, 626), fill=(190, 30, 30, 255))
    return grade(xfade(BLACK, arr(cv), k), t, vig=0.9)


# ================================================================ COLD OPEN
def A01(t, u):                                                          # black; the hatch in the flesh; the wheel turns by itself
    cam = lerp3((960, 560, 1.0), (960, 560, 1.35), ease(u / 6.6))
    cv = compose('inserts', cam, [P('hatchc'), P('hatchc_wheel', rot=-140 * ease(ramp(u, 1.2, 5.5)))])
    a = arr(cv); glow(a, 560, 560, 60, (255, 190, 130), 0.4 * ramp(u, 4.5, 5.5), cam)
    return grade(xfade(BLACK, a, ramp(u, 0.3, 1.8)), t, vig=0.9)


def A02(t, u):                                                          # POV through the hatch: lamp, rug, television, chair
    cam = hand_held(path(t, [(6.6, (560, 420, 2.1)), (7.6, (560, 420, 2.0)), (8.5, (900, 880, 1.8)), (9.5, (1124, 560, 2.2)), (10.8, (380, 720, 1.7)), (11.9, (360, 700, 1.75))]), t, 10)
    return grade(room(t, cam, faces=0.15, eye='shut'), t)


def A03(t, u):                                                          # the window: push in; someone stands under the street lamp
    cam = lerp3((795, 400, 2.3), (790, 410, 3.1), ease(u / 1.1))
    return grade(room(t, cam, eye='shut'), t)


def A04(t, u):                                                          # outside: the growth; no window anywhere
    cam = lerp3((1060, 380, 2.0), (960, 540, 1.0), ease(u / 3.9))
    return grade(contain(t, cam, pair=(0, 1.0)), t, tint=(0.95, 0.97, 1.02))


def counter_digit(cv, cam, s, alpha=1.0, col=(236, 40, 36)):
    text(cv, cam, 961, 540, s, 300, col, FI, alpha=alpha)


def A05(t, u):                                                          # 1, 2, 3 ... 7 PERSONNEL MISSING; then STILL MISSING
    cam = lerp3((964, 540, 1.25), (964, 560, 1.45), ease(u / 6.0))
    n = 0 if t < 17.0 else min(7, 1 + int((t - 17.0) / 0.42))
    k = ramp(t, 21.2, 21.4)
    cv = compose('file', cam, [P('counter'), P('st_missing', s=lerp(1.6, 1.0, k), alpha=k)])
    if n: counter_digit(cv, cam, str(n))
    return grade(arr(cv), t, shake=4 * pulse(t, 21.2, 21.4))


def A06(t, u):                                                          # track past the chair and beanbag: all a little more comfortable
    cam = lerp3((520, 720, 1.5), (1420, 760, 1.5), ease(u / 4.7))
    return grade(room(t, cam, eye=('open_at', 26.0), faces=0.2), t)


def A07(t, u):                                                          # the title, slammed, over the room's ghost
    k = ramp(t, 28.5, 28.7)
    bg = room(t, (960, 520, 1.1), faces=ramp(t, 29, 33), eye='open') * 0.16
    cv = img(bg).convert('RGBA')
    pl, pcs, _, _ = load('file'); im, off = pcs['st_title']
    if k > 0: draw(cv, im, off, P('st_title', s=lerp(1.7, 1.0, k) * lerp(1.0, 1.04, ramp(t, 28.7, 34.6)), alpha=k, pivot=(960, 540)), CAM0)
    a = arr(cv)
    return grade(xfade(a, BLACK, ramp(t, 34.0, 34.6)), t, vig=0.9, shake=7 * pulse(t, 28.5, 28.8))


def CH1(t, u): return card(t, 1, 'THE CRATER', 34.6, 36.8)


# ================================================================ CHAPTER 1: THE CRATER
def B01(t, u):                                                          # night hills; tilt down with a falling star; it lands
    cam = path(t, [(36.8, (900, 330, 1.5)), (40.0, (1000, 600, 1.15)), (41.6, (1050, 680, 1.25))])
    k = ease(ramp(t, 37.0, 41.3)); lit = 1 + 0.1 * math.sin(t * 7)
    pcs = [P('village_lights', alpha=0.6 + 0.4 * math.sin(t * 3) ** 2)]
    if t < 41.35: pcs.append(P('meteor', dx=lerp(-1050, 0, k), dy=lerp(0, 560, k), s=lerp(0.9, 1.0, k)))
    else: pcs += [P('crater'), P('shell'), P('smoke', alpha=0.8)]
    a = arr(compose('crater', cam, pcs))
    if t < 41.35:
        mx, my = 1100 + lerp(-1050, 0, k), 300 + lerp(0, 560, k); glow(a, mx, my, 120, (255, 170, 90), 0.5 * lit, cam)
    a = xfade(a, WHITE, ramp(t, 41.3, 41.4) * (1 - ramp(t, 41.4, 41.6)))
    return grade(a, t, tint=(0.92, 0.95, 1.05))


def B02(t, u):                                                          # the impact: shake, smoke; the shell cracks, the flesh swells up
    cam = lerp3((1100, 760, 1.6), (1100, 740, 1.9), ease(u / 6.7))
    sw = ease(ramp(t, 46.2, 47.6))
    pcs = [P('crater'), P('flesh', sy=lerp(0.2, 1.0, sw) * (1 + wob(t, 0.7, 0.03)), sx=lerp(0.8, 1.0, sw), alpha=min(1, sw * 3)), P('shell'),
           P('smoke', dy=-u * 30, alpha=0.8 - 0.5 * ramp(u, 0, 6), s=1 + u * 0.05, pivot=(1100, 700))]
    a = arr(compose('crater', cam, pcs))
    glow(a, 1100, 800, 90, (255, 120, 60), 0.5 * (1 - ramp(u, 0, 3)), cam)
    return grade(a, t, tint=(0.94, 0.95, 1.04), shake=8 * (1 - ramp(u, 0, 1.2)) + 3 * pulse(t, 46.1, 46.4))


def B03(t, u):                                                          # push in: the flesh, wet; a vein pulses
    cam = lerp3((1100, 740, 2.2), (1080, 720, 3.6), ease(u / 5.5))
    beat = max(0, math.sin(t * 5.5)) ** 6
    a = arr(compose('crater', cam, [P('crater'), P('flesh', sx=1 + 0.02 * beat, sy=1 + 0.03 * beat), P('shell')]))
    glow(a, 1060, 760, 30, (255, 60, 60), 0.35 * beat, cam)
    return grade(a, t, tint=(0.95, 0.95, 1.03))


def B04(t, u):                                                          # how big: sixty cubic metres; the pair beside it for scale
    cam = lerp3((700, 520, 1.35), (1250, 520, 1.35), ease(u / 6.5))
    cv = img(contain(t, cam, pair=(0, 1.0))).convert('RGBA')
    k = ramp(t, 57.0, 57.4); text(cv, clamp(cam), 1060, 230, '≈ 60 m³', 90, (240, 236, 226), FI, alpha=k)
    a = arr(cv)
    if k: d = ImageDraw.Draw(cv)
    return grade(a, t, tint=(0.95, 0.97, 1.02))


def B05(t, u):                                                          # the farmer comes over the rise, sees it, runs
    cam = (520, 640, 1.6); see = 61.2; run = 62.4
    if t < see: dx = lerp(-380, 0, ease(ramp(t, 60.3, see))); bob = -abs(wob(t, 1.4, 6))
    elif t < run: dx = 0; bob = 0
    else: dx = -900 * ramp(t, run, run + 1.6) ** 1.4; bob = -abs(wob(t, 2.6, 9))
    sc = 1.0 if t < run else -1.0
    pcs = [P('village_lights'), P('crater'), P('flesh'), P('shell'), P('farmer', dx=dx, dy=bob, sx=sc, pivot=(420 + dx * 0, 900))]
    a = arr(compose('crater', cam, pcs))
    glow(a, 420 + 40 + dx + (0 if sc > 0 else -80), 760, 50, (255, 200, 120), 0.5, cam)
    return grade(a, t, tint=(0.92, 0.95, 1.05), shake=3 * pulse(t, see, see + 0.2))


def B06(t, u):                                                          # a Geiger counter in a gloved hand: the needle climbs, clicks
    cam = lerp3((960, 600, 1.1), (960, 560, 1.45), ease(u / 8.6))
    nd = lerp(-62, -8, ease(ramp(t, 70.6, 72.4))) + (3 * math.sin(t * 31) if t > 70.6 else 0)
    cv = compose('inserts', cam, [P('geiger_hand'), P('geiger'), P('geiger_needle', rot=nd)])
    return grade(arr(cv), t, shake=1.5 if t > 71 else 0)


def B07(t, u):                                                          # whip back to the crater: a green shimmer over it
    x = ease(ramp(u, 0, 0.35)); cam = lerp3((300, 600, 1.4), (1100, 760, 1.6), x)
    a = arr(compose('crater', cam, [P('village_lights'), P('crater'), P('flesh'), P('shell'), P('smoke', alpha=0.4, dy=-60)]))
    if x < 1: a = np.asarray(img(a).filter(ImageFilter.BoxBlur(int(24 * (1 - x)))), np.float32)
    rad = ramp(t, 74.6, 75.2); glow(a, 1100, 760, 260, (90, 255, 120), (0.25 + 0.12 * math.sin(t * 9)) * rad, cam)
    return grade(a, t, tint=(0.92, 0.97, 1.0))


def CH2(t, u): return card(t, 2, 'THE VILLAGE', 75.8, 79.2)


# ================================================================ CHAPTER 2: THE VILLAGE
VIL_ALL = ['lorry', 'crate', 'crate_door', 'mulhausen', 'soldier_0', 'soldier_1', 'soldier_2', 'villager_0', 'villager_1', 'villager_2', 'guard_0', 'guard_1']


def village(t, cam, mods=None, hide=(), dark=(), dim=1.0, extra=()):
    mods = mods or {}
    pcs = [P(f'win_{i}', alpha=0.0 if i in dark else 0.85 + 0.15 * math.sin(t * 2 + i)) for i in range(16)]
    pcs += [P(n, **mods.get(n, {})) for n in VIL_ALL if n not in hide] + list(extra)
    return arr(compose('village', cam, pcs)) * dim


def C01(t, u):                                                          # dusk: soldiers round the crate; pull back to the village
    cam = lerp3((960, 600, 1.8), (960, 540, 1.0), ease(u / 2.1))
    return grade(village(t, cam, hide=('villager_0', 'villager_1', 'villager_2')), t)


def C02(t, u):                                                          # General Mulhausen; push in; he looks over
    cam = lerp3((600, 520, 2.2), (570, 470, 2.9), ease(u / 2.4))
    return grade(village(t, cam, hide=('villager_0', 'villager_1', 'villager_2', 'guard_0', 'guard_1')), t, tint=(1.02, 0.96, 0.92))


def C03(t, u):                                                          # boxed up: the crate door swings shut
    cam = lerp3((960, 620, 1.35), (960, 640, 1.55), ease(u / 3.3)); k = ease(ramp(t, 84.3, 85.3))
    return grade(village(t, cam, mods={'crate_door': dict(sx=lerp(0.15, 1.0, k))}, hide=('villager_0', 'villager_1', 'villager_2')), t, shake=3 * pulse(t, 85.25, 85.45))


def C04(t, u):                                                          # what does it do? locked off on the shut door
    cam = (960, 700, 2.5)
    return grade(village(t, cam, dim=lerp(1, 0.85, u / 2.8)), t)


def C05(t, u):                                                          # three village men walk up into the crate, one at a time
    cam = (960, 640, 1.35); mods = {}
    for i, (t0, t1) in enumerate(((91.0, 93.4), (93.2, 94.6), (94.3, 95.6))):
        w = ease(ramp(t, t0, t1)); sx0 = 760 + i * 80
        mods[f'villager_{i}'] = dict(dx=lerp(0, 960 - sx0, w), dy=lerp(0, 40, w) - abs(wob(t, 1.6, 5)) * (0 < w < 1), s=lerp(1, 0.92, w),
                                     alpha=1 - ramp(t, t1 - 0.2, t1 + 0.1), pivot=(sx0, 900))
    door = 1.0 - max(pulse(t, 92.4, 93.4), pulse(t, 93.8, 94.6), pulse(t, 94.9, 95.6))
    mods['crate_door'] = dict(sx=lerp(0.15, 1.0, door))
    return grade(village(t, cam, mods=mods), t)


def C06(t, u):                                                          # none came out; Mulhausen, slow push; he knows
    cam = lerp3((600, 500, 2.4), (575, 470, 3.2), ease(u / 5.5))
    return grade(village(t, cam, hide=('villager_0', 'villager_1', 'villager_2', 'guard_0', 'guard_1')), t, tint=(1.0, 0.94, 0.9), vig=0.85)


DARK = [3, 9, 0, 12, 6, 14]


def C07(t, u):                                                          # track along the village; the order; lit windows go dark one by one
    cam = path(t, [(102.2, (380, 470, 1.7)), (108.5, (1560, 470, 1.7)), (110.2, (1560, 470, 1.7)), (113.9, (960, 540, 1.0))])
    dark = [w for i, w in enumerate(DARK) if t >= 106.6 + i * 0.9]
    dim = lerp(1.0, 0.7, ramp(t, 106, 112))
    return grade(village(t, cam, dark=dark, dim=dim, hide=('villager_0', 'villager_1', 'villager_2')), t, tint=(0.98, 0.94, 0.94))


def C08(t, u):                                                          # two guards by the open door; pulled in; blur; gone
    cam = lerp3((960, 640, 1.8), (960, 660, 2.0), ease(u / 6.0))
    w = ease(ramp(t, 118.0, 118.8))
    mods = {'guard_0': dict(dx=lerp(560, 640, w), s=lerp(1, 0.8, w), alpha=1 - w, pivot=(300, 1000), depth=1.0, blur=int(6 * w)),
            'guard_1': dict(dx=lerp(640, 600, w), s=lerp(1, 0.8, w), alpha=1 - w, pivot=(400, 1000), depth=1.0, blur=int(6 * w)),
            'crate_door': dict(sx=0.15)}
    a = village(t, cam, mods=mods, hide=('villager_0', 'villager_1', 'villager_2'), dark=DARK, dim=0.8)
    glow(a, 960, 760, 60, (255, 190, 130), 0.4 * pulse(t, 117.6, 118.6), clamp(cam))
    return grade(a, t, shake=4 * pulse(t, 118.0, 118.3))


def C09(t, u):                                                          # nobody said why: the empty doorway, a slow push
    cam = lerp3((960, 700, 2.2), (960, 730, 3.0), ease(u / 2.3))
    return grade(village(t, cam, mods={'crate_door': dict(sx=0.15)}, hide=('villager_0', 'villager_1', 'villager_2', 'guard_0', 'guard_1'), dark=DARK, dim=0.75), t)


def C10(t, u):                                                          # the report: drawn in, gone (the lines type in)
    cam = lerp3((960, 300, 1.6), (960, 700, 1.6), ease(u / 4.9))
    cv = compose('file', cam, [P('report')])
    return grade(arr(cv), t)


GROW = [('rug', 129.4), ('chair', 129.9), ('lamp1', 130.6), ('tv', 131.3), ('STATIC', 131.3), ('beanbag', 131.8), ('bb_lid', 131.8), ('lamp2', 132.4), ('bulb', 133.0),
        ('curtain_l', 133.6), ('curtain_r', 133.7), ('books', 134.3), ('plant', 134.6), ('bear', 135.0), ('doll', 135.2), ('ball', 135.4), ('block', 135.5)]


def C11(t, u):                                                          # inside: new furniture grows in, piece by piece
    cam = hand_held(lerp3((960, 600, 1.0), (980, 620, 1.22), ease(u / 9.4)), t, 6)
    only = [n for n, t0 in GROW if t >= t0]
    mods = {n: dict(sy=lerp(0.2, 1.0, ease(ramp(t, t0, t0 + 0.5))), sx=lerp(0.8, 1.0, ease(ramp(t, t0, t0 + 0.5)))) for n, t0 in GROW}
    return grade(room(t, cam, only=only, mods=mods, eye='shut', lamps=ramp(t, 130.6, 131.2)), t)


def C12(t, u):                                                          # the dock at night: men in hazmat suits; the crate in the hold
    cam = (760, 600, 1.25); bob = wob(t, 0.25, 5)
    pcs = [P('waves_back', dx=wob(t, 0.1, 30)), P('ship', dy=bob, rot=wob(t, 0.2, 0.6)), P('portholes', dy=bob), P('waves_front', dx=wob(t, 0.08, 40, 1)),
           P('dock'), P('hazmat_0', dy=-abs(wob(t, 0.9, 4))), P('hazmat_1'), P('hazmat_2', dy=-abs(wob(t, 0.9, 4, 1)))]
    return grade(arr(compose('ship', cam, pcs)), t, tint=(0.9, 0.95, 1.06))


def CH3(t, u): return card(t, 3, 'THE ROOM', 141.1, 144.5)


# ================================================================ CHAPTER 3: THE ROOM
def D01(t, u):                                                          # the iron hatch, close; the wheel turns
    cam = lerp3((960, 560, 1.0), (960, 560, 1.4), ease(u / 4.9))
    return grade(arr(compose('inserts', cam, [P('hatchc'), P('hatchc_wheel', rot=-180 * ease(ramp(t, 147.6, 149.3)))])), t, shake=2 * pulse(t, 149.2, 149.4))


def D02(t, u):                                                          # step in: a cheap little flat
    cam = hand_held(lerp3((960, 560, 1.0), (960, 580, 1.3), ease(u / 3.7)), t, 9)
    a = room(t, cam, eye='shut', faces=0.1)
    return grade(xfade(WHITE * 0.6, a, ramp(u, 0, 0.6)), t)


def D03(t, u):                                                          # one room, one window: locked off
    return grade(room(t, (795, 420, 1.9), eye='shut'), t)


def D04(t, u):                                                          # through the window, a view: push in
    cam = lerp3((795, 400, 2.6), (782, 440, 5.0), ease(u / 2.6))
    return grade(room(t, cam, eye='shut', fig=1.0, mods={'figure': dict(s=lerp(1, 1.12, ramp(u, 1, 2.6)), pivot=(780, 500))}), t)


def D05(t, u):                                                          # outside: no window, only skin; a face pushes out
    cam = lerp3((1000, 330, 2.6), (1060, 460, 1.5), ease(u / 3.0))
    return grade(contain(t, cam, pair=(0, 1.0), breathe=1.6), t, tint=(0.95, 0.97, 1.02))


def D06(t, u):                                                          # look closer: track low past the furniture
    cam = lerp3((420, 780, 1.9), (1480, 800, 1.9), ease(u / 2.3))
    return grade(room(t, cam, eye='shut'), t)


def D07(t, u):                                                          # match cut: an ordinary armchair... carved bone
    cam = lerp3((340, 640, 1.8), (340, 640, 2.1), ease(u / 3.1)); bone = t >= 165.5
    a = room(t, cam, eye='shut', chair_normal=not bone)
    a = xfade(a, WHITE, (1 - ramp(t, 165.5, 165.8)) * bone)
    return grade(a, t, shake=4 * pulse(t, 165.5, 165.7))


def D08(t, u):                                                          # the rug: braids in every colour of hair
    cam = lerp3((700, 900, 2.6), (1080, 905, 2.6), ease(u / 2.9))
    return grade(room(t, cam, eye='shut'), t)


def D09(t, u):                                                          # everything else: lamp, TV, books (whip between)
    cam = path(t, [(170.4, (560, 380, 2.4)), (171.7, (560, 380, 2.5)), (172.1, (1124, 560, 2.4)), (173.2, (1140, 560, 2.5)), (173.5, (1260, 620, 3.2))])
    a = room(t, cam, eye='shut')
    if 171.7 < t < 172.1: a = np.asarray(img(a).filter(ImageFilter.BoxBlur(16)), np.float32)
    return grade(a, t)


def D10(t, u):                                                          # DNA: a lane for each object, each one a different person
    cam = lerp3((960, 540, 1.0), (960, 560, 1.2), ease(u / 8.9))
    lanes = [176.9, 177.9, 178.4, 179.8, 180.6, 181.4]
    pcs = [P('dna')] + [P(f'dna_{i}', alpha=ramp(t, t0, t0 + 0.2), sy=lerp(0.3, 1, ease(ramp(t, t0, t0 + 0.3))), pivot=(960, 580)) for i, t0 in enumerate(lanes)]
    cv = compose('inserts', cam, pcs)
    k = ramp(t, 182.0, 182.3); text(cv, clamp(cam), 966, 990, 'NO MATCH  /  6 DIFFERENT PEOPLE', 34, (190, 30, 30), FCB, alpha=k)
    return grade(arr(cv), t)


def CH4(t, u): return card(t, 4, 'THE FURNITURE', 183.2, 186.4)


# ================================================================ CHAPTER 4: THE FURNITURE
ITEMS = [('2 LAMPS', 191.5), ('1 THROW RUG', 192.6), ('1 TELEVISION', 194.0), ('1 RADIO', 195.3), ('1 BEANBAG CHAIR', 196.8),
         ('3 BOOKS (UNKNOWN LANGUAGE)', 199.0), ("4 CHILDREN'S TOYS", 203.2), ('1 POTTED PLANT', 205.3)]


def inventory(cv, t, x=70, y=90, size=26, col=(236, 230, 216)):
    """the running list, top left, like a field log"""
    n = sum(1 for _, t0 in ITEMS if t >= t0)
    for i, (s, t0) in enumerate(ITEMS[:n]):
        k = ramp(t, t0, t0 + 0.25); text(cv, CAM0, x, y + i * 36, '+ ' + s, size, col, FCB, anchor='lm', alpha=k)


def E01(t, u):                                                          # the clipboard: new furnishings, logged since recovery
    cam = lerp3((960, 400, 1.2), (960, 520, 1.0), ease(u / 5.1))
    return grade(arr(compose('file', cam, [P('clipboard', rot=lerp(-6, 0, ease(ramp(u, 0, 0.8))), dy=lerp(-500, 0, ease(ramp(u, 0, 0.8))))])), t)


ITEM_CAMS = [(191.5, (640, 440, 1.9)), (192.6, (900, 880, 2.2)), (194.0, (1124, 560, 2.8)), (195.3, (1116, 450, 4.0)), (196.8, (1580, 880, 2.2)),
             (199.0, (1260, 615, 4.2)), (203.2, (920, 890, 2.4)), (205.3, (1290, 680, 3.2))]


def E02(t, u):                                                          # each thing as it is named, the log growing top left
    k = max(i for i, (t0, _) in enumerate(ITEM_CAMS) if t0 <= t + 1e-6); t0, c = ITEM_CAMS[k]
    t1 = ITEM_CAMS[k + 1][0] if k + 1 < len(ITEM_CAMS) else 208.6
    cam = (c[0] + 30 * (ramp(t, t0, t1) - 0.5) * (1 if k % 2 else -1), c[1], c[2] * lerp(1.0, 1.06, ramp(t, t0, t1)))
    mods = {}
    lamps = 1.0
    if k == 0: lamps = ramp(t, 191.6, 191.8) * (0.4 + 0.6 * (math.sin(t * 40) > -0.3)) if t < 192.3 else 1.0
    if k == 6: mods['ball'] = dict(dx=lerp(0, -140, ease(ramp(t, 203.4, 205.2))), rot=lerp(0, 320, ease(ramp(t, 203.4, 205.2))), pivot=(1120, 920))
    if k == 5: mods['books'] = dict(rot=wob(t, 0.5, 1.5), pivot=(1260, 640))
    eye = 'open' if k == 4 else 'blink'
    cv = img(room(t, cam, mods=mods, lamps=lamps, eye=eye, faces=0.15)).convert('RGBA')
    inventory(cv, t)
    return grade(arr(cv), t)


def E03(t, u):                                                          # seven people, fourteen things; silence
    cv = blank(); k1, k2 = ramp(t, 209.0, 209.4), ramp(t, 210.3, 210.7)
    text(cv, CAM0, 560, 460, '7', 300, (236, 40, 36), FI, alpha=k1); text(cv, CAM0, 560, 680, 'PEOPLE IN', 50, (236, 230, 216), FCB, alpha=k1)
    text(cv, CAM0, 1360, 460, '14', 300, (236, 230, 216), FI, alpha=k2); text(cv, CAM0, 1360, 680, 'THINGS OUT', 50, (236, 230, 216), FCB, alpha=k2)
    return grade(arr(cv), t, vig=0.9, shake=3 * pulse(t, 210.3, 210.5))


def E04(t, u):                                                          # a lab rat on the floor, unharmed; an ape at the hatch, calm
    cam = lerp3((1100, 800, 1.6), (1180, 790, 1.7), ease(u / 6.3))
    rat = P('rat', set_='inserts', dx=lerp(260, 0, ease(ramp(t, 214.0, 216.5))) + wob(t, 0.8, 6), dy=-30, depth=1.2)
    ex = [rat] + ([P('ape', set_='inserts', alpha=ramp(t, 218.3, 218.6), dy=60, depth=1.1)] if t > 218.3 else [])
    return grade(room(t, cam, extra=ex, eye='shut'), t)


def E05(t, u):                                                          # a covered body rolled in; nothing; rolled out
    cam = (960, 720, 1.35)
    gx = lerp(900, 0, ease(ramp(t, 221.8, 222.9))) + lerp(0, 900, ease(ramp(t, 224.4, 225.8)))
    ex = [P('gurney', set_='inserts', dx=gx, dy=60, depth=1.25)]
    return grade(room(t, cam, extra=ex, eye='shut'), t)


def E06(t, u):                                                          # only the living: the walls fill with faces as we push in
    cam = lerp3((700, 560, 1.15), (420, 620, 1.75), ease(u / 5.5))
    return grade(room(t, cam, faces=ease(ramp(t, 226.6, 230.0)), eye='shut', breathe=1.6), t, vig=0.85)


def E07(t, u):                                                          # "It wants guests." the beanbag's eye opens, on us
    cam = lerp3((1610, 900, 3.0), (1630, 906, 4.6), ease(u / 1.8))
    return grade(room(t, cam, eye=('open_at', 232.2), faces=1.0), t, shake=2 * pulse(t, 232.2, 232.4))


def CH5(t, u): return card(t, 5, 'THE RULES', 233.7, 236.9)


# ================================================================ CHAPTER 5: THE RULES
def F01(t, u):                                                          # the cables, thick, plugged in; a hum; the plugs glow
    cam = lerp3((1760, 330, 1.9), (1440, 600, 2.2), ease(u / 7.0))
    return grade(contain(t, cam, pair=(0, 1.0)), t, tint=(0.95, 0.97, 1.02))


def F02(t, u):                                                          # the panel: CHARGING, the bar creeps
    cam = lerp3((960, 540, 1.3), (960, 560, 1.5), ease(u / 4.1))
    bar = lerp(0.34, 0.62, ramp(t, 243.9, 248.0)); bl = 1.0 if int(t * 2) % 2 else 0.6
    cv = compose('inserts', cam, [P('panel'), P('panel_bar', sx=bar, pivot=(626, 560), alpha=bl)])
    text(cv, clamp(cam), 1250, 700, f'{int(bar * 100)}%', 40, (140, 220, 140), FCB)
    return grade(arr(cv), t)


def F03(t, u):                                                          # a machine waiting to leave: pull back; it breathes; a rumble
    cam = lerp3((1060, 430, 1.7), (960, 540, 1.0), ease(u / 3.4))
    return grade(contain(t, cam, pair=(0, 1.0), breathe=2.0), t, tint=(0.95, 0.97, 1.02), shake=1.5)


def F04(t, u):                                                          # power out: black, red alarm; the blast door slams; they run
    cam = (900, 540, 1.0); out = t >= 252.6
    door = ease(ramp(t, 254.3, 254.7))
    run = ramp(t, 255.6, 257.6); pair = (lerp(0, -900, run ** 1.3), 1.0 - ramp(t, 257.0, 257.6), run > 0)
    lights = 1.0 if not out else 0.14
    al = 0.0 if not out else 0.55 * (0.5 + 0.5 * math.sin(t * 9))
    a = contain(t, cam, door=door, pair=pair, alarm=al, lights=lights)
    if out: a[..., 0] = np.minimum(255, a[..., 0] * 1.5 + 12)
    return grade(a, t, shake=10 * pulse(t, 254.6, 254.9))


def F05(t, u):                                                          # power back: X-ray and UV strobes; then plugged in, quiet
    cam = (1000, 500, 1.2); a = contain(t, cam, door=1.0)
    if 259.4 < t < 264.4:
        ph = int(t * 8) % 4
        if ph == 0: a = a * 0.25 + 200
        elif ph == 2: a = a * np.array([0.7, 0.35, 1.5], np.float32) + np.array([40, 0, 90], np.float32)
        else: a = a * 0.2
    elif t < 259.4: a = a * 0.14
    return grade(a, t)


def F06(t, u):                                                          # two of them walk towards it, holding hands
    cam = lerp3((560, 560, 1.6), (820, 560, 1.6), ease(u / 5.0))
    return grade(contain(t, cam, door=0.0, pair=(lerp(-260, 160, ease(u / 5.0)), 1.0, True)), t, tint=(0.95, 0.97, 1.02))


def F07(t, u):                                                          # gloves gripping gloves; one loosens; the other grips harder
    cam = lerp3((960, 600, 1.15), (960, 600, 1.35), ease(u / 3.4))
    lo = pulse(t, 272.8, 273.4)
    cv = compose('inserts', cam, [P('glove_l', rot=-7 * lo, dx=-30 * lo), P('glove_r', rot=3 * lo, dx=20 * lo)])
    return grade(arr(cv), t, tint=(0.96, 0.98, 1.02))


def F08(t, u):                                                          # their view: the growth drifts, doubles, the hatch too close
    z = 1.3 + 0.25 * math.sin(u * 0.9) + 0.4 * ramp(u, 0, 7); cam = hand_held((1010, 520, z), t, 14)
    a = contain(t, cam, breathe=2.2, hide=('pair',))
    g = np.roll(a, int(26 * math.sin(t * 1.7)), 1); a = a * 0.6 + g * 0.4
    a = np.asarray(img(a).filter(ImageFilter.GaussianBlur(2 + 3 * (0.5 + 0.5 * math.sin(t * 2.3)))), np.float32)
    return grade(a, t, tint=(0.96, 0.95, 1.02))


def F09(t, u):                                                          # someone's hand, to be sure someone is still there
    cam = hand_held(lerp3((960, 600, 1.6), (960, 600, 1.2), ease(u / 4.2)), t, 5)
    gone = pulse(t, 284.3, 284.9)
    cv = compose('inserts', cam, [P('glove_l'), P('glove_r', alpha=1 - 0.85 * gone)])
    return grade(arr(cv), t)


def F10(t, u):                                                          # ...and that you are still outside. You are not.
    cam = hand_held(lerp3((960, 560, 1.0), (960, 560, 1.15), ease(u / 4.3)), t, 10)
    return grade(room(t, cam, faces=ramp(t, 287.0, 289.0), eye=('open_at', 288.9)), t, vig=0.85)


def CH6(t, u): return card(t, 6, 'THE MULHAUSEN INCIDENT', 290.3, 293.5)


# ================================================================ CHAPTER 6: THE MULHAUSEN INCIDENT
def ship_frame(t, cam, sweep=None, port=1.0):
    bob = wob(t, 0.25, 6)
    pcs = [P('waves_back', dx=wob(t, 0.1, 30)), P('ship', dy=bob, rot=wob(t, 0.2, 0.8)), P('portholes', dy=bob, alpha=port), P('waves_front', dx=wob(t, 0.08, 40, 1))]
    a = arr(compose('ship', cam, pcs))
    if sweep is not None: glow(a, sweep, 620, 140, (230, 240, 255), 0.35, clamp(cam))
    return a


def G01(t, u):                                                          # the ship at night on a black sea; pull back
    cam = lerp3((800, 560, 1.8), (960, 540, 1.0), ease(u / 2.6))
    return grade(ship_frame(t, cam), t, tint=(0.9, 0.95, 1.06))


def G02(t, u):                                                          # the report stops: two black bars type over it
    cam = lerp3((960, 420, 1.5), (960, 560, 1.4), ease(u / 6.2))
    b0 = ease(ramp(t, 299.4, 300.2)); b1 = ease(ramp(t, 300.4, 301.2))
    cv = compose('file', cam, [P('report'), P('bar_0', sx=b0, pivot=(650, 480), alpha=float(b0 > 0)), P('bar_1', sx=b1, pivot=(650, 720), alpha=float(b1 > 0))])
    return grade(arr(cv), t)


def G03(t, u):                                                          # Mulhausen's photo; TERMINATED slams down
    cam = lerp3((1500, 520, 1.5), (1500, 500, 2.0), ease(u / 6.7)); k = ramp(t, 307.4, 307.6)
    cv = compose('file', cam, [P('photo'), P('photo_label'), P('st_term', s=lerp(1.6, 1.0, k), alpha=k, pivot=(1500, 470))])
    return grade(arr(cv), t, shake=6 * pulse(t, 307.4, 307.6))


def G04(t, u):                                                          # secured again, as if lost: searchlights sweep the sea
    cam = lerp3((960, 560, 1.2), (1100, 560, 1.35), ease(u / 6.7))
    return grade(ship_frame(t, cam, sweep=lerp(200, 1700, ramp(u, 0, 6.7))), t, tint=(0.9, 0.95, 1.06))


def G05(t, u):                                                          # Level 3, Level 4: two signatures needed
    cam = (960, 520, 1.0); k0, k1 = ease(ramp(t, 318.0, 318.6)), ease(ramp(t, 321.9, 322.5))
    cv = compose('file', cam, [P('badge_0', dy=lerp(-700, 0, k0), rot=lerp(-10, -3, k0)), P('badge_1', dy=lerp(-700, 0, k1), rot=lerp(10, 3, k1))])
    for i, (x, t0) in enumerate(((700, 320.8), (1220, 322.8))):
        L = int(14 * ramp(t, t0, t0 + 1.0)); text(cv, cam, x + 40, 700, 'x  ' + '~' * L, 34, (40, 50, 120), FC, anchor='lm')
    text(cv, cam, 960, 820, 'TWO LEVEL 4 SIGNATURES REQUIRED', 30, (236, 230, 216), FCB, alpha=ramp(t, 322.6, 323.0))
    return grade(arr(cv), t)


def G06(t, u):                                                          # the man who found it: the photo, close, then the dark village
    if t < 327.6:
        cam = lerp3((1500, 460, 2.4), (1500, 440, 2.8), ease(u / 2.0))
        return grade(arr(compose('file', cam, [P('photo'), P('photo_label'), P('st_term')])), t)
    cam = lerp3((960, 560, 1.15), (960, 560, 1.0), ease(ramp(t, 327.6, 330.7)))
    return grade(village(t, cam, dark=list(range(16)), dim=0.6, hide=('mulhausen', 'villager_0', 'villager_1', 'villager_2', 'guard_0', 'guard_1')), t, tint=(0.95, 0.95, 1.0))


def G07(t, u):                                                          # on that ship: one porthole lit warm, like a lamp; push in
    cam = lerp3((700, 560, 1.4), (500, 470, 3.6), ease(u / 4.3))
    a = ship_frame(t, cam, port=0.0)
    glow(a, 420 - 0 + wob(t, 0.25, 0), 470 + wob(t, 0.25, 6), 20, (255, 190, 120), 0.9, clamp(cam))
    return grade(a, t, tint=(0.9, 0.95, 1.06))


def G08(t, u):                                                          # the file does not say. It only gives it a name.
    cv = blank(); k = ramp(t, 338.7, 338.9)
    if k: draw(cv, *load('file')[1]['st_incident'], P('st_incident', s=lerp(1.6, 1.0, k), alpha=k, pivot=(960, 540)), CAM0)
    text(cv, CAM0, 960, 540, '[DATA EXPUNGED]', 60, (120, 116, 110), FCB, alpha=(1 - k) * ramp(t, 335.3, 335.8))
    return grade(arr(cv), t, vig=0.9, shake=7 * pulse(t, 338.7, 339.0))


# ================================================================ ENDING
def H01(t, u):                                                          # the hatch from outside; lamplight at the seal
    cam = lerp3((1010, 560, 2.4), (1010, 560, 2.6), ease(u / 4.4))
    return grade(contain(t, cam), t, tint=(0.95, 0.97, 1.02))


def H02(t, u):                                                          # built from the people who walked into it: the walls, full of faces
    cam = lerp3((960, 520, 1.0), (960, 500, 1.2), ease(u / 6.9))
    return grade(room(t, cam, faces=ease(ramp(t, 350.4, 352.4)), eye='blink', breathe=1.8), t)


def H03(t, u):                                                          # plugged in, humming, getting ready
    cam = lerp3((1440, 560, 1.8), (1200, 520, 1.5), ease(u / 4.9))
    return grade(contain(t, cam, breathe=2.4), t, tint=(0.95, 0.97, 1.02), shake=1.0)


def H04(t, u):                                                          # somewhere inside, a window; the figure is nearer now
    cam = lerp3((795, 400, 1.6), (780, 450, 5.2), ease(u / 7.3))
    return grade(room(t, cam, eye='open', faces=1.0, mods={'figure': dict(s=lerp(1.0, 2.2, ease(ramp(t, 362.5, 365.6))), pivot=(780, 500))}), t)


def H05(t, u):                                                          # black. RULE 002.
    cv = blank(); k = ramp(t, 367.0, 367.2)
    if k:
        text(cv, CAM0, 960, 470, 'RULE 002', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 590, 'NEVER ENTER ALONE.', 56, (236, 230, 216), FI, alpha=k)
        text(cv, CAM0, 960, 660, 'NEVER LET GO OF THEIR HAND.', 56, (236, 230, 216), FI, alpha=ramp(t, 368.0, 368.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, 367.0, 367.3))


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (6.6, 'A02'), (11.9, 'A03'), (13.0, 'A04'), (16.9, 'A05'), (22.9, 'A06'), (27.6, 'A07'), (34.6, 'CH1'),
         (36.8, 'B01'), (41.6, 'B02'), (48.3, 'B03'), (53.8, 'B04'), (60.3, 'B05'), (64.9, 'B06'), (73.5, 'B07'), (75.8, 'CH2'),
         (79.2, 'C01'), (81.3, 'C02'), (83.7, 'C03'), (87.0, 'C04'), (89.8, 'C05'), (96.7, 'C06'), (102.2, 'C07'), (114.0, 'C08'), (120.0, 'C09'),
         (122.3, 'C10'), (127.2, 'C11'), (136.6, 'C12'), (141.1, 'CH3'),
         (144.5, 'D01'), (149.4, 'D02'), (153.1, 'D03'), (156.5, 'D04'), (159.1, 'D05'), (162.1, 'D06'), (164.4, 'D07'), (167.5, 'D08'), (170.4, 'D09'),
         (174.3, 'D10'), (183.2, 'CH4'),
         (186.4, 'E01'), (191.5, 'E02'), (208.6, 'E03'), (213.7, 'E04'), (220.0, 'E05'), (226.4, 'E06'), (231.9, 'E07'), (233.7, 'CH5'),
         (236.9, 'F01'), (243.9, 'F02'), (248.0, 'F03'), (251.4, 'F04'), (257.8, 'F05'), (266.3, 'F06'), (271.3, 'F07'), (274.7, 'F08'), (281.7, 'F09'),
         (285.9, 'F10'), (290.3, 'CH6'),
         (293.5, 'G01'), (296.1, 'G02'), (302.3, 'G03'), (309.0, 'G04'), (315.7, 'G05'), (325.6, 'G06'), (330.7, 'G07'), (335.0, 'G08'),
         (342.8, 'H01'), (347.2, 'H02'), (354.1, 'H03'), (359.0, 'H04'), (366.3, 'H05')]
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
