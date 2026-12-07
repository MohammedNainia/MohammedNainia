"""The paper animator for SCP-003 THE BIOLOGICAL MOTHERBOARD (long-form, 16:9, 1920x1080). Pieces from sets.py.
Engine from episode 2 (compose, draw, glow, grade, text). Shots follow ../shotlist.txt; times come from the narration
(../voice/layout_en.json, words_en.json). Never the same move twice in a row; the board is always alive (runes flicker,
the processor breathes, hairs twitch, eyes blink).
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


# ---------------------------------------------------------------- shared helpers for SCP-003
PROC_B = (956.6, 591.0)                                                 # the processor in boardc
RUNE_C = (255, 150, 60)
GENX = [1150 + i * 104 for i in range(7)]


def slam(t, t0, dur=0.2):
    """0 before t0, 1 after t0 + dur (a stamp coming down)"""
    return ramp(t, t0, t0 + dur)


def stamp_on(cv, name, t, t0, pivot=(960, 540), cam=CAM0, s1=1.0):
    k = slam(t, t0)
    if k <= 0: return 0.0
    im, off = load('file')[1][name]
    draw(cv, im, off, P(name, s=lerp(1.6, 1.0, k) * s1, alpha=k, pivot=pivot), cam)
    return k


def rune_level(t, base=1.0):
    """the runes' light: a slow pattern, never quite steady"""
    return base * (0.65 + 0.2 * math.sin(t * 1.7) + 0.15 * math.sin(t * 5.3 + 1) * math.sin(t * 0.9))


def eyes_k(t, t0, n=7, gap=0.08, dur=0.25):
    return [ease(ramp(t, t0 + i * gap, t0 + i * gap + dur)) for i in range(n)]


def board(t, cam, eyes=None, spread=0.0, dust=0.0, grey=0.0, runes=1.0, proc=1.0, proc_fast=0.0, tmpl_hand=0.0, tmpl_man=0.0, twitch=1.0, shiver=0.0, flash=0.0):
    """the board on its tablet (boardc), alive"""
    pcs = [P('tablet')]
    rl = rune_level(t, runes) * (1 - grey)
    if rl > 0: pcs.append(P('runes', alpha=min(1, rl)))
    if grey > 0: pcs.append(P('runes_grey', alpha=grey))
    if spread > 0: pcs.append(P('spread', s=lerp(0.55, 1.0, ease(spread)), alpha=min(1, spread * 3), pivot=(960, 560)))
    sh = shiver * math.sin(t * 40) * 3
    pcs.append(P('board', dx=sh, sx=1 + 0.004 * math.sin(t * 0.8), sy=1 + 0.006 * math.sin(t * 0.8)))
    if twitch: pcs.append(P('twitch', dx=sh + (2 if (t * 3) % 1.7 < 0.15 else 0), dy=-(3 if (t * 2.3) % 2.1 < 0.12 else 0)))
    if tmpl_hand > 0: pcs.append(P('tmpl_hand', s=lerp(0.7, 1.0, ease(tmpl_hand)), alpha=min(1, tmpl_hand * 2)))
    if tmpl_man > 0: pcs.append(P('tmpl_man', sy=lerp(0.2, 1.0, ease(tmpl_man)), alpha=min(1, tmpl_man * 2)))
    for i, k in enumerate(eyes or []):
        if k > 0.02: pcs.append(P(f'eye_{i}', sy=max(0.05, k) * (0.15 if (t + i * 0.7) % 5.1 < 0.12 else 1.0)))
    br = 0.5 + 0.5 * math.sin(t * 1.1) if not proc_fast else (0.5 + 0.5 * math.sin(t * 23) * math.sin(t * 7.3))
    if proc > 0: pcs.append(P('proc_light', s=proc * (0.8 + 0.3 * br), alpha=min(1, proc)))
    if dust > 0: pcs.append(P('dust', alpha=dust))
    a = arr(compose('boardc', cam, pcs)); c = clamp(cam)
    if rl > 0: glow(a, 960, 560, 520, RUNE_C, 0.10 * rl, c)
    if proc > 0: glow(a, *PROC_B, 60, (255, 200, 120), 0.5 * proc * (0.6 + 0.4 * br), c)
    if flash: a = xfade(a, WHITE, flash)
    return a


def vault(t, cam, gens=7, red=0.0, coats=(), coat_dx=0.0, guard=False, cutaway=0.0, needle=102, dark=0.0, runes=1.0, heat=0.0, flash=0.0, extra=()):
    """the containment room. gens: how many generator lamps are on (float fades the last)"""
    pcs = [P('plinth'), P('tablet')]
    rl = rune_level(t, runes)
    if rl > 0: pcs.append(P('runes', alpha=min(1, rl)))
    pcs.append(P('board', sy=1 + 0.006 * math.sin(t * 0.8)))
    if cutaway > 0: pcs.append(P('cutaway', alpha=cutaway))
    pcs += [P('genlabels'), P('sign'), P('gauge'), P('gauge_needle', rot=(needle - 60) * 2.25 - 80 + 1.5 * math.sin(t * 6), pivot=(780, 260)), P('beacon')]
    for i in range(7):
        k = min(1.0, max(0.0, gens - i))
        if k > 0: pcs.append(P(f'genlamp_{i}', alpha=k))
    for i in coats: pcs.append(P(f'coat_{i}', dx=coat_dx * (1 if i == 0 else -1)))
    if guard: pcs.append(P('guard'))
    pcs += list(extra)
    a = arr(compose('vault', cam, pcs)); c = clamp(cam)
    a *= (1 - 0.55 * red - dark)
    if red: a *= np.array([1.0, 0.55, 0.5], np.float32) * (0.85 + 0.15 * math.sin(t * 6)) + np.array([0.0, 0.0, 0.0], np.float32); glow(a, 300, 40, 300, (255, 40, 30), 0.6 * red * (0.6 + 0.4 * math.sin(t * 6)), c)
    if rl > 0: glow(a, 1000, 560, 240, RUNE_C, 0.12 * rl, c)
    for i in range(7):
        k = min(1.0, max(0.0, gens - i))
        if k: glow(a, GENX[i] + 46, 486, 18, (140, 255, 140), 0.5 * k, c)
    if gens > 0 and not red: glow(a, 1000, 140, 160, (255, 240, 210), 0.25 * (1 - dark), c)
    if cutaway: glow(a, 1000, 568, 30, (255, 150, 60), cutaway * (0.3 + 0.2 * math.sin(t * 2)), c)
    if heat: a = xfade(a, a * np.array([1.12, 0.98, 0.86], np.float32), heat)
    if flash: a = xfade(a, WHITE, flash)
    return a


def star(t, cam, eyes=None, ring=None, shrink=0.0, arms=1.0, core=1.0):
    pcs = []
    if arms > 0: pcs.append(P('arms', s=lerp(1.0, 0.55, ease(shrink)), alpha=arms, pivot=(960, 540), sx=None if True else 1))
    if core > 0: pcs += [P('core', s=lerp(1.0, 0.7, ease(shrink)) * (1 + 0.01 * math.sin(t)), alpha=core), P('core_light', s=0.8 + 0.25 * math.sin(t * 1.3), alpha=core)]
    for i, k in enumerate(eyes or []):
        if k > 0.02 and shrink < 0.5: pcs.append(P(f'eye_{i}', sy=max(0.05, k) * (0.15 if (t + i * 0.9) % 4.7 < 0.12 else 1.0)))
    pcs += [P('tablet'), P('runes', alpha=rune_level(t)), P('doorframe')]
    if ring is not None and 0 < ring < 1: pcs.append(P('ring', s=lerp(0.2, 4.0, ring), alpha=1 - ring))
    a = arr(compose('star', cam, pcs)); c = clamp(cam)
    if core: glow(a, 960, 540, 90, (255, 200, 120), 0.45 * core, c)
    return a


def handv(t, cam, reach=None, hand=None, glove=None, traces=0.0, hairs=0.0, proc_fast=0.0, red=0.0):
    pcs = [P('board'), P('runes', alpha=rune_level(t))]
    if hairs > 0: pcs.append(P('hairs', alpha=hairs, rot=1.5 * hairs * math.sin(t * 2), pivot=(1000, 330)))
    br = (0.5 + 0.5 * math.sin(t * 23) * math.sin(t * 7.3)) if proc_fast else 0.5 + 0.5 * math.sin(t * 1.1)
    pcs.append(P('proc_light', s=0.8 + 0.3 * br))
    if glove is not None: pcs.append(P('glove', dx=glove[0], dy=glove[1], rot=glove[2]))
    if reach is not None: pcs.append(P('reach', dy=reach))
    if hand is not None: pcs.append(P('hand', dy=hand, s=lerp(1.08, 1.0, ramp(-hand, -60, 0) if hand > -60 else 0.0)))
    if traces > 0: pcs.append(P('traces', alpha=min(1, traces * 2), sy=lerp(0.3, 1.0, ease(traces)), pivot=(960, 820)))
    a = arr(compose('handc', cam, pcs)); c = clamp(cam)
    glow(a, 960, 520, 90, (255, 200, 120), 0.45 * (0.6 + 0.4 * br), c)
    if red: a *= (1 - 0.4 * red); a *= np.array([1.0, 1 - 0.4 * red, 1 - 0.45 * red], np.float32)
    return a


RES_N = 9


def gallery(t, cam, res=1.0, limbs=0.0, woman=0.0, tendrils=0.0, mouth=0.0, stranger=0.0, sink=0.0, tear=(), lying=0.0):
    pcs = []
    if tendrils > 0: pcs.append(P('tendrils', s=lerp(0.3, 1.0, ease(tendrils)) * (1 + 0.01 * math.sin(t * 2)), alpha=min(1, tendrils * 2), pivot=(960, 300), rot=wob(t, 0.2, 1.2)))
    if woman > 0: pcs.append(P('woman', dy=lerp(700, 0, ease(woman)) + 500 * ease(sink), alpha=min(1, woman * 2) * (1 - ease(sink))))
    if mouth > 0 and woman >= 1 and sink == 0: pcs.append(P('mouth', sy=mouth, alpha=min(1, mouth * 3)))
    for i in range(RES_N):
        if res <= 0: break
        kw = {}
        if i in tear:
            kw = dict(dx=wob(t, 7.0, 14, i), dy=wob(t, 5.0, 10, i * 2), rot=wob(t, 3.0, 25, i), alpha=0.5 + 0.5 * abs(math.sin(t * 9 + i)))
        if lying: kw = dict(rot=lerp(0, (80 if i % 2 else -80), ease(lying)), dy=lerp(0, 120, ease(lying)))
        pcs.append(P(f'res_{i}', **kw))
    if limbs > 0: pcs.append(P('limbs', s=lerp(0.2, 1.0, ease(limbs)) * (1 - 0.6 * ease(sink)), alpha=min(1, limbs * 2) * (1 - ease(sink)), pivot=(960, 560)))
    pcs.append(P('glass'))
    if stranger > 0: pcs += [P('agents', alpha=stranger), P('stranger', alpha=stranger)]
    a = arr(compose('gallery', cam, pcs)); c = clamp(cam)
    glow(a, 960, 380, 300, (255, 170, 90), 0.2, c)
    if woman > 0.5 and sink < 1: glow(a, 960, 140, 50, (255, 200, 120), 0.3 * (1 - sink), c)
    return a


def desk(cam, pcs): return arr(compose('file', cam, pcs))


def dial(t, cam, v, extra=()):
    rot = -135 + 2.25 * v + 0.6 * math.sin(t * 8)
    return desk(cam, [P('dial'), P('dial_needle', rot=rot, pivot=(960, 560))] + list(extra))


def timer(t, cam, s):
    cv = compose('file', cam, [P('timer')]); text(cv, cam, 962, 540, s, 120, (120, 255, 140), FCB); return arr(cv)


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


TINT_V = (0.94, 0.96, 1.02)                                             # the vault's cold light


# ================================================================ COLD OPEN  (c0p1 2.5-33.9)
def A01(t, u):                                                          # black; the runes come on one by one; then the board under them
    cam = lerp3((960, 560, 1.0), (960, 560, 1.12), ease(u / 5.9))
    a = board(t, cam, runes=ramp(t, 0.6, 3.0), proc=ramp(t, 3.6, 4.6), twitch=0)
    lit = ramp(t, 2.4, 4.6)
    return grade(xfade(BLACK, a, 0.25 + 0.75 * lit if t > 0.6 else 0), t, vig=0.95)


def A02(t, u):                                                          # push across: chitin, hair, fingernails
    cam = path(t, [(5.9, (700, 430, 1.8)), (7.8, (820, 470, 2.0)), (9.3, (1120, 380, 2.4)), (10.2, (1140, 360, 2.6)), (11.8, (1000, 800, 2.4))])
    return grade(board(t, cam), t)


def A03(t, u):                                                          # the vault: the slab under one hard lamp
    cam = lerp3((820, 560, 1.15), (1040, 540, 1.28), ease(u / 5.4))
    return grade(vault(t, cam), t, tint=TINT_V)


def A04(t, u):                                                          # warm: the dial at 102; it sleeps
    if t < 19.3:
        cam = lerp3((960, 560, 1.0), (1180, 520, 1.6), ease(u / 2.1)); return grade(dial(t, cam, 102), t)
    cam = lerp3((957, 591, 3.0), (957, 591, 3.4), ease(ramp(t, 19.3, 20.8)))
    return grade(board(t, cam, proc=1.0), t)


def A05(t, u):                                                          # if it ever gets cold: the needle falls
    v = lerp(102, 28, ease(ramp(t, 21.2, 22.4))); cam = lerp3((960, 560, 1.2), (820, 640, 1.8), ease(u / 1.8))
    return grade(dial(t, cam, v), t)


def A06(t, u):                                                          # it starts to grow: the edges creep over the stone
    cam = lerp3((960, 560, 1.15), (960, 560, 1.0), ease(u / 2.0))
    return grade(board(t, cam, spread=ramp(t, 22.7, 24.5), shiver=1 - ramp(t, 23.5, 24.5)), t)


def A07(t, u):                                                          # and it starts to learn: every eye opens at once
    cam = lerp3((960, 600, 1.0), (930, 600, 1.35), ease(u / 1.7))
    return grade(board(t, cam, spread=1.0, eyes=eyes_k(t, 25.85, gap=0.02, dur=0.18)), t, shake=4 * pulse(t, 25.85, 26.0))


def A08(t, u):                                                          # the title over the board's ghost
    bg = board(t, (960, 600, 1.1), spread=1.0, eyes=[1] * 7) * 0.18; cv = img(bg).convert('RGBA')
    stamp_on(cv, 'st_title', t, 28.5)
    return grade(xfade(arr(cv), BLACK, ramp(t, 33.4, 33.9)), t, vig=0.9, shake=7 * pulse(t, 28.5, 28.8))


def CH1(t, u): return card(t, 1, 'THE CALL', 33.9, 37.9)


# ================================================================ CHAPTER 1: THE CALL  (c1p1 37.9-76.9)
VIEW_DIM = 0.8


def viewers(t, cam, draws=1.0, pencil=True, face_glow=0.0):
    pcs = []
    for i in range(4): pcs.append(P(f'viewer_{i}', dy=wob(t, 0.12, 2, i)))
    pcs.append(P('table'))
    for i in range(4):
        pcs.append(P(f'pad_{i}'))
        dk = draws if isinstance(draws, float) else draws[i]
        if dk > 0: pcs.append(P(f'draw_{i}', alpha=min(1, dk)))
        if pencil:
            pcs.append(P(f'pencil_{i}', dx=wob(t, 2.3, 14, i * 1.7) + wob(t, 7.1, 3, i), dy=wob(t, 1.7, 9, i)))
    a = arr(compose('viewers', cam, pcs)) * VIEW_DIM; c = clamp(cam)
    for i, x in enumerate((360, 760, 1160, 1560)):
        if face_glow: glow(a, x, 330, 90, RUNE_C, face_glow * (0.5 + 0.5 * math.sin(t * 3 + i)), c)
    return a


def B01(t, u):                                                          # nobody dug it up: the dim room, four people, eyes shut
    cam = lerp3((960, 420, 1.7), (960, 540, 1.0), ease(u / 6.6))
    return grade(viewers(t, cam, draws=0.0, pencil=False), t, tint=(0.95, 0.96, 1.04))


def B02(t, u):                                                          # along the row; the pencils move by themselves; SRV-04 BETA
    cam = lerp3((360, 520, 1.6), (1560, 520, 1.6), ease(u / 11.7))
    cv = img(viewers(t, cam, draws=ramp(t, 49.0, 55.0))).convert('RGBA')
    stamp_on(cv, 'st_srv', t, 52.1, pivot=(960, 880))
    return grade(arr(cv), t, tint=(0.95, 0.96, 1.04), shake=5 * pulse(t, 52.1, 52.3))


def B03(t, u):                                                          # the four pads: the same glowing tablet on every one
    cam = path(t, [(56.2, (420, 820, 2.2)), (59.0, (1500, 820, 2.2)), (60.0, (960, 800, 1.5)), (63.6, (960, 800, 1.6))])
    a = viewers(t, cam, draws=1.0)
    for x in (360, 760, 1160, 1560): glow(a, x, 830, 110, RUNE_C, 0.35 * ramp(t, 60.6, 61.5) * (0.7 + 0.3 * math.sin(t * 3)), clamp(cam))
    return grade(a, t)


def B04(t, u):                                                          # one face: rune light flickers on her shut eyes
    cam = lerp3((760, 330, 3.0), (760, 320, 3.8), ease(u / 4.4))
    return grade(viewers(t, cam, face_glow=0.5 + 0.3 * math.sin(t * 11)), t, shake=1.5)


def B05(t, u):                                                          # other organisations: three other pins slide to the same spot
    cam = lerp3((960, 540, 1.05), (980, 540, 1.3), ease(u / 6.4))
    cv = compose('file', cam, [P('map')]); d = ImageDraw.Draw(cv); c = clamp(cam)
    for i, ((x0, y0), col) in enumerate((((620, 300), (60, 90, 200)), ((1320, 820), (40, 140, 60)), ((640, 800), (200, 160, 30)))):
        k = ease(ramp(t, 71.2 + i * 0.5, 72.8 + i * 0.5)); x, y = lerp(x0, 960 + (i - 1) * 40, k), lerp(y0, 560 + (i % 2) * 20, k)
        if t < 69.0: continue
        (sx, sy), z = to_screen(x, y, c), c[2]
        d.line((sx, sy, sx, sy - 50 * z), fill=(60, 60, 60, 255), width=max(1, int(4 * z)))
        d.ellipse((sx - 16 * z, sy - 72 * z, sx + 16 * z, sy - 40 * z), fill=col + (255,), outline=(30, 30, 30, 255), width=max(1, int(2 * z)))
    return grade(arr(cv), t)


def B06(t, u):                                                          # something was asking for help: the runes, three short, three long
    cam = lerp3((960, 560, 1.0), (960, 560, 1.06), ease(u / 2.5))
    k = (t - 74.4) % 2.4; on = (k % 0.25 < 0.13) if k < 0.75 else ((k - 0.75) % 0.55 < 0.4) if k < 2.4 else False
    return grade(board(t, cam, runes=1.4 if on else 0.15, proc=0.4), t, vig=0.85)


def CH2(t, u): return card(t, 2, 'TWO PIECES', 76.9, 80.4)


# ================================================================ CHAPTER 2: TWO PIECES  (c2p1 80.4-118.1, c2p2 119.1-158.2)
def C01(t, u):                                                          # the split card: two objects; the board is 003-1
    k = ease(ramp(t, 82.7, 83.6)); hl = ease(ramp(t, 85.2, 85.8))
    cam = lerp3((960, 540, 1.1), (730, 540, 1.6), hl)
    cv = desk(cam, [P('split_l', dx=-60 * k, rot=-2 * k), P('split_r', dx=60 * k, rot=2 * k, alpha=1 - 0.6 * hl)])
    return grade(cv, t)


def C02(t, u):                                                          # up close: paths, chips, little sockets
    cam = path(t, [(91.1, (620, 380, 2.0)), (94.1, (900, 420, 2.3)), (95.0, (1150, 330, 2.6)), (96.0, (1250, 700, 2.5)), (97.7, (1100, 760, 2.5))])
    return grade(board(t, cam), t)


def C03(t, u):                                                          # grown, not built: a nail chip, the hair, the nails
    cam = path(t, [(97.7, (1136, 345, 3.6)), (100.1, (1140, 350, 4.2)), (103.4, (1140, 350, 4.2)), (103.8, (820, 520, 3.8)), (105.2, (830, 520, 3.8)), (105.6, (693, 758, 3.8)), (107.5, (700, 758, 4.0))])
    return grade(board(t, cam), t)


def C04(t, u):                                                          # thousands of years before the first circuit board
    cam = lerp3((960, 520, 1.1), (900, 600, 1.5), ease(u / 5.6))
    cv = compose('file', cam, [P('timeline')])
    L = int(30 * ramp(t, 108.4, 111.6)); text(cv, cam, 590, 540, '·' * L, 40, (150, 16, 20), FCB, anchor='rm')
    return grade(arr(cv), t)


def C05(t, u):                                                          # alive, and aware: the processor's light opens like an eye
    cam = lerp3((957, 591, 2.2), (957, 591, 3.4), ease(u / 6.0))
    return grade(board(t, cam, proc=ease(ramp(t, 116.6, 117.4)) * 1.4 + 0.15, eyes=[0, ease(ramp(t, 116.9, 117.2))] + [0] * 5), t)


def C06(t, u):                                                          # the stone under it is 003-2
    hl = ease(ramp(t, 120.6, 121.2)); cam = lerp3((960, 540, 1.1), (1190, 540, 1.6), hl)
    cv = desk(cam, [P('split_l', dx=-60, rot=-2, alpha=1 - 0.6 * hl), P('split_r', dx=60, rot=2)])
    return grade(cv, t)


def C07(t, u):                                                          # tilt down onto the runes: no language on Earth, a pale light
    cam = lerp3((960, 300, 2.4), (900, 960, 2.4), ease(u / 6.6))
    return grade(board(t, cam, runes=1.3), t, vig=0.85)


def C08(t, u):                                                          # inside the stone: a machine, a power source nobody understands
    cam = lerp3((1000, 560, 1.2), (1000, 570, 2.6), ease(u / 8.8))
    return grade(vault(t, cam, cutaway=ease(ramp(t, 134.0, 135.0))), t, tint=TINT_V)


def C09(t, u):                                                          # heat, light, radiation with no name
    cam = lerp3((1000, 560, 1.6), (1000, 560, 1.75), ease(u / 5.6))
    a = vault(t, cam, heat=pulse(t, 143.0, 143.8), flash=0.6 * pulse(t, 144.1, 144.35))
    gr = pulse(t, 145.4, 146.6)
    if gr: a = xfade(a, a * np.array([0.7, 1.25, 0.75], np.float32), gr)
    return grade(wobble(a, t, 5 * pulse(t, 142.6, 143.8)), t, tint=TINT_V)


def C10(t, u):                                                          # made for one job: to be a cage
    cam = lerp3((960, 560, 1.4), (960, 560, 1.0), ease(u / 6.7))
    return grade(board(t, cam, runes=1.0 + 1.2 * ease(ramp(t, 152.6, 153.2))), t, vig=0.85)


def C11(t, u):                                                          # running out of power for centuries
    cam = lerp3((960, 540, 1.1), (1100, 600, 1.4), ease(u / 3.5))
    k = ease(ramp(t, 155.0, 157.6))
    return grade(desk(cam, [P('charge'), P('charge_line', sx=max(0.01, k), pivot=(600, 320))]), t)


def CH3(t, u): return card(t, 3, 'THE COLD', 158.2, 161.7)


# ================================================================ CHAPTER 3: THE COLD  (c3p1 161.7-193.5, c3p2 194.5-228.7)
def D01(t, u):                                                          # keep it above 35; better above 100
    cam = path(t, [(161.7, (960, 560, 1.0)), (164.1, (960, 560, 1.05)), (164.9, (720, 690, 2.0)), (166.4, (720, 690, 2.0)), (167.4, (1230, 640, 2.0)), (170.1, (1240, 640, 2.1))])
    cv = img(dial(t, cam, 102)).convert('RGBA')
    return grade(arr(cv), t)


def D02(t, u):                                                          # below 35: it wakes, it grows, it multiplies
    cam = lerp3((960, 560, 1.25), (960, 560, 1.0), ease(u / 8.1))
    return grade(board(t, cam, spread=ramp(t, 171.8, 176.5), shiver=1 - ramp(t, 172, 177), runes=0.7), t, shake=2 * (1 - ramp(u, 0, 4)))


def specks(cv, cam, t, src, dst, n=40, seed=0, col=(150, 150, 160)):
    """bits of metal, stone and air drawn into the growth"""
    r = np.random.default_rng(seed); d = ImageDraw.Draw(cv)
    for i in range(n):
        ph = (t * 0.35 + r.random()) % 1; x0, y0 = src[0] + r.uniform(-300, 300), src[1] + r.uniform(-200, 200)
        x, y = lerp(x0, dst[0], ph ** 2), lerp(y0, dst[1], ph ** 2); sx, sy = to_screen(x, y, cam); s = 3 * cam[2] * (1 - ph)
        d.ellipse((sx - s, sy - s, sx + s, sy + s), fill=col + (int(220 * (1 - ph)),))


def D03(t, u):                                                          # it eats what is around it: metal, stone, even the air
    cam = lerp3((300, 820, 2.0), (520, 900, 2.0), ease(u / 6.8))
    cv = img(board(t, cam, spread=1.0)).convert('RGBA')
    specks(cv, clamp(cam), t, (260, 700), (380, 860), 60, 3)
    return grade(arr(cv), t)


def D04(t, u):                                                          # anything once alive: dead skin, hair, teeth, nails
    cam = lerp3((1300, 780, 2.6), (1340, 760, 3.0), ease(u / 9.5))
    cv = img(board(t, cam, spread=1.0) * 0.45).convert('RGBA')
    words(cv, CAM0, [(189.3, 'DEAD SKIN.'), (190.5, 'HAIR.'), (191.8, 'TEETH.'), (192.7, 'NAILS.')], t)
    return grade(arr(cv), t, shake=3 * max(pulse(t, 189.3, 189.45), pulse(t, 190.5, 190.65), pulse(t, 191.8, 191.95), pulse(t, 192.7, 192.85)))


def D05(t, u):                                                          # the first stage: a brittle star, from the door
    cam = lerp3((960, 540, 1.7), (960, 540, 1.0), ease(u / 5.1))
    return grade(star(t, cam), t, vig=0.85)


def D06(t, u):                                                          # up an arm to the central processor, three metres wide
    cam = lerp3((420, 940, 2.0), (960, 560, 1.8), ease(ramp(t, 199.8, 203.6)))
    return grade(star(t, cam), t)


def D07(t, u):                                                          # it grows something like eyes, and it looks around
    cam = lerp3((960, 540, 1.1), (960, 520, 1.45), ease(u / 4.5))
    ek = eyes_k(t, 208.0, 15, 0.06, 0.25)
    return grade(star(t, cam, eyes=ek), t, vig=0.85)


def D08(t, u):                                                          # the room turns into something nobody can identify
    cam = lerp3((300, 420, 2.0), (1620, 420, 2.0), ease(u / 5.3))
    return grade(star(t, cam, eyes=[1] * 15), t)


def D09(t, u):                                                          # only the tablet is never changed; it fights back; above 100 it pushes it back
    cam = path(t, [(216.8, (960, 880, 2.4)), (220.0, (960, 860, 2.0)), (222.0, (960, 600, 1.0))])
    r1, r2 = ramp(t, 220.8, 222.4), ramp(t, 227.6, 229.0)
    a = star(t, cam, eyes=[1] * 15, ring=r1 if t < 223 else r2, shrink=ease(ramp(t, 227.7, 228.7)))
    a = xfade(a, WHITE, 0.5 * max(pulse(t, 220.8, 221.0), pulse(t, 227.6, 227.8)))
    return grade(a, t, shake=6 * max(pulse(t, 220.8, 221.1), pulse(t, 227.6, 227.9)))


def CH4(t, u): return card(t, 4, 'HOLD ON', 228.7, 232.2)


# ================================================================ CHAPTER 4: HOLD ON  (c4p1 232.2-262.8, c4p2 263.8-310.6)
def E01(t, u):                                                          # a gloved hand reaches in; it stops; the hairs lean toward it
    cam = hand_held((960, 540, 1.0), t, 8)
    return grade(handv(t, cam, reach=lerp(-700, -60, ease(ramp(t, 232.4, 235.8))), hairs=ramp(t, 235.4, 237.0)), t)


def E02(t, u):                                                          # it studies; it copies the living thing: a template, in chitin
    cam = lerp3((960, 600, 1.4), (960, 520, 1.9), ease(u / 9.7))
    return grade(board(t, cam, proc_fast=float(t > 240.3), tmpl_hand=ramp(t, 242.3, 246.0)), t)


def E03(t, u):                                                          # it tries to talk to anything that matches the copy
    cam = lerp3((960, 470, 1.9), (960, 460, 2.6), ease(u / 4.1))
    return grade(board(t, cam, tmpl_hand=1.0, eyes=eyes_k(t, 247.8, gap=0.1), proc_fast=1.0), t, vig=0.85)


def E04(t, u):                                                          # while it studies, it slows: 20% to 90%
    cam = lerp3((960, 500, 1.1), (960, 500, 1.3), ease(u / 6.1))
    k = ease(ramp(t, 255.6, 257.3)); s = lerp(1.0, 0.1, k)
    cv = compose('file', cam, [P('speed'), P('speed_bar', sx=s, pivot=(606, 490))])
    text(cv, cam, 960, 720, f'-{int(lerp(0, 90, k))}%', 70, (150, 16, 20), FI, alpha=ramp(t, 255.6, 255.8))
    return grade(arr(cv), t)


def E05(t, u):                                                          # the more complex the creature, the more power it spends
    cam = lerp3((957, 591, 2.6), (957, 591, 3.4), ease(u / 6.1))
    return grade(board(t, cam, proc_fast=1.0, tmpl_hand=1.0), t)


def E06(t, u):                                                          # the procedures say something insane
    cam = lerp3((900, 480, 1.3), (780, 400, 2.4), ease(u / 5.2))
    return grade(vault(t, cam), t, tint=TINT_V)


def E07(t, u):                                                          # if the power ever fails: the lamps go out, one by one
    cam = lerp3((1300, 560, 1.25), (1100, 560, 1.2), ease(u / 4.5))
    g = 7 - 7 * ramp(t, 269.5, 270.6); red = ramp(t, 270.6, 270.8)
    return grade(vault(t, cam, gens=g, red=red, needle=lerp(102, 30, ramp(t, 270.8, 273.5))), t, tint=TINT_V)


def E08(t, u):                                                          # the guard in the dark: he pulls off a glove
    cam = lerp3((1360, 560, 2.2), (1360, 470, 3.0), ease(u / 3.6))
    return grade(vault(t, cam, gens=0, red=0.6, guard=True, needle=30), t, tint=TINT_V, shake=1)


def E09(t, u):                                                          # his bare palm comes down on the board
    cam = lerp3((960, 540, 1.0), (980, 520, 1.12), ease(u / 3.5))
    hd = lerp(-500, 0, ease(ramp(t, 277.1, 277.9)))
    return grade(handv(t, cam, hand=hd, glove=(lerp(0, -200, ramp(t, 277.1, 278.4)), lerp(0, 1000, ramp(t, 277.1, 278.4)), lerp(0, -60, ramp(t, 277.1, 278.4))), red=0.6),
                 t, shake=6 * pulse(t, 277.85, 278.05))


def E10(t, u):                                                          # even then they must not let go: hair curls up his fingers
    cam = lerp3((820, 620, 1.6), (1100, 420, 1.6), ease(u / 4.8))
    return grade(handv(t, cam, hand=0, traces=ramp(t, 280.8, 284.5), red=0.6), t)


def E11(t, u):                                                          # hold on until it is busy with them
    cam = lerp3((1000, 500, 1.2), (1000, 470, 2.0), ease(u / 7.5))
    return grade(handv(t, cam, hand=0, traces=1.0, proc_fast=1.0, red=lerp(0.6, 0.3, ramp(u, 0, 7))), t)


def E12(t, u):                                                          # the emergency plan is your own hand
    cam = lerp3((960, 540, 1.0), (960, 540, 1.05), ease(u / 4.4))
    return grade(handv(t, cam, hand=0, traces=1.0, red=0.3), t, vig=0.9)


def E13(t, u):                                                          # afterwards: STERILISATION
    cam = (960, 220, 1.9); cv = compose('file', cam, [])
    stamp_on(cv, 'st_sterile', t, 300.5, pivot=(960, 160), cam=cam)
    return grade(arr(cv), t, shake=6 * pulse(t, 300.5, 300.7))


def E14(t, u):                                                          # no parasites allowed in: it might copy the parasite
    cam = lerp3((960, 540, 1.1), (960, 560, 1.6), ease(u / 8.8))
    k = slam(t, 308.9)
    return grade(desk(cam, [P('slide'), P('x_red', s=lerp(1.5, 1.0, k), alpha=k, pivot=(960, 540))]), t, shake=6 * pulse(t, 308.9, 309.1))


def CH5(t, u): return card(t, 5, 'GLORIA', 310.6, 314.1)


# ================================================================ CHAPTER 5: GLORIA  (c5p1 314.1-345.2, c5p2 346.2-374.4)
def F01(t, u):                                                          # white coats round the tablet; the runes flicker faster
    cam = lerp3((1000, 500, 1.6), (980, 540, 1.1), ease(u / 6.5))
    return grade(vault(t * 2.2, cam, coats=(0, 1, 2)), t, tint=TINT_V)


def F02(t, u):                                                          # the runes describe a disaster: the whole world, rebuilt
    cam = path(t, [(320.6, (960, 540, 1.1)), (323.8, (960, 620, 1.9)), (328.4, (960, 640, 2.3)), (332.6, (960, 760, 2.0))])
    return grade(desk(cam, [P('printout')]), t)


def F03(t, u):                                                          # every test drained the tablet a little more
    cam = lerp3((1000, 560, 1.4), (1000, 560, 1.8), ease(u / 5.1))
    return grade(vault(t, cam, coats=(0, 1), runes=lerp(1.0, 0.35, ramp(u, 0, 5))), t, tint=TINT_V)


def F04(t, u):                                                          # O5-10: CONTINUE
    cam = lerp3((960, 500, 1.1), (1000, 560, 1.3), ease(u / 8.5))
    cv = compose('file', cam, [P('memo')])
    stamp_on(cv, 'st_continue', t, 343.6, pivot=(1130, 700), cam=cam)
    return grade(arr(cv), t, shake=6 * pulse(t, 343.6, 343.8))


def F05(t, u):                                                          # it doubled; nine minutes later, a long blast: the growth falls to dust
    cam = lerp3((960, 560, 1.0), (960, 560, 1.1), ease(u / 11.3))
    sp = ease(ramp(t, 347.4, 348.8)) * (1 - ramp(t, 354.7, 355.6)); du = ramp(t, 354.7, 356.0)
    fl = 0.8 * pulse(t, 351.8, 352.0) + 0.35 * ramp(t, 352.0, 352.3) * (1 - ramp(t, 354.2, 354.8))
    return grade(board(t, cam, spread=sp, dust=du, flash=fl, eyes=[sp] * 7), t, shake=5 * pulse(t, 351.8, 352.1) + 2 * ramp(t, 352, 354.5) * (1 - ramp(t, 354.5, 355)))


def F06(t, u):                                                          # the runes went grey
    cam = lerp3((960, 500, 1.6), (960, 400, 2.2), ease(u / 2.5))
    return grade(board(t, cam, dust=1.0, grey=ease(ramp(t, 358.0, 358.8)), proc=1 - ramp(t, 358.0, 358.8)), t, vig=0.85)


def F07(t, u):                                                          # for three hours the cage was dead
    cam = (960, 540, 1.15); s = hms(10800 * ease(ramp(t, 360.2, 362.4)))
    return grade(timer(t, cam, s), t)


def F08(t, u):                                                          # it needs generators now; seven of them
    cam = lerp3((1180, 560, 2.0), (1750, 560, 2.0), ease(ramp(t, 367.8, 371.0)))
    g = 7 * ramp(t, 368.3, 370.6)
    cv = img(vault(t, cam, gens=g)).convert('RGBA')
    n = int(g + 0.001)
    if n: text(cv, CAM0, 1760, 900, str(n), 120, (140, 255, 140), FI)
    return grade(arr(cv), t, tint=TINT_V)


def F09(t, u):                                                          # and then Gloria did it again
    cam = lerp3((1000, 560, 1.1), (1000, 560, 1.5), ease(u / 2.9))
    return grade(vault(t, cam, coats=(0, 1), coat_dx=60 * ease(ramp(t, 372.6, 374.0))), t, tint=TINT_V)


def CH6(t, u): return card(t, 6, 'INCIDENT 003-04', 374.4, 377.9)


# ================================================================ CHAPTER 6: INCIDENT 003-04  (c6p1 377.9-407.9, c6p2 408.9-420.7, c6p3 421.7-487.1)
def G01(t, u):                                                          # it grew; the blast; it stopped
    cam = lerp3((960, 560, 1.2), (960, 560, 1.0), ease(u / 6.1))
    sp = 0.3 + 0.5 * ease(ramp(t, 378.1, 382.0))
    return grade(board(t, cam, spread=sp, flash=0.8 * pulse(t, 382.2, 382.4), eyes=[sp] * 7, shiver=float(t < 382.2)), t, shake=5 * pulse(t, 382.2, 382.5))


def G02(t, u):                                                          # thirty-six seconds
    return grade(timer(t, (960, 540, 1.15), hms(36 * ease(ramp(t, 384.2, 385.6)))), t)


def G03(t, u):                                                          # then it kept growing
    cam = lerp3((960, 560, 1.0), (960, 560, 1.25), ease(u / 2.6))
    return grade(board(t, cam, spread=0.8 + 0.2 * ramp(t, 387.0, 389.0), eyes=[1] * 7, shiver=1.0), t, shake=2)


def G04(t, u):                                                          # at four times its size it built itself a body
    cam = lerp3((960, 540, 1.6), (960, 540, 1.0), ease(u / 4.9))
    return grade(star(t, cam, eyes=[1] * 15), t, vig=0.85)


def G05(t, u):                                                          # it broke out, into the room where nine of Gloria were watching
    cam = path(t, [(394.3, (300, 540, 1.5)), (394.8, (960, 520, 1.15)), (399.7, (960, 540, 1.0))])
    return grade(gallery(t, cam), t, shake=8 * pulse(t, 394.7, 395.0))


def G06(t, u):                                                          # it wrapped them in new limbs; and it stopped
    cam = lerp3((960, 560, 1.0), (960, 600, 1.12), ease(u / 3.6))
    return grade(gallery(t, cam, limbs=ramp(t, 399.9, 401.3)), t, shake=4 * (ramp(t, 399.9, 401.3) * (1 - ramp(t, 402.8, 402.9))))


def G07(t, u):                                                          # for fifteen minutes it did nothing but study them
    if t < 405.2:
        return grade(gallery(t, lerp3((960, 560, 1.12), (960, 560, 1.18), ease(u / 1.9)), limbs=1.0), t)
    return grade(timer(t, (960, 540, 1.15), hms(900 * ease(ramp(t, 405.3, 407.6)))), t)


def G08(t, u):                                                          # then it rebuilt its centre into a woman, three metres tall
    cam = lerp3((960, 820, 1.7), (960, 330, 1.7), ease(ramp(t, 409.3, 413.0)))
    return grade(gallery(t, cam, limbs=1.0, woman=ramp(t, 409.2, 410.8)), t, shake=2 * ramp(t, 409.2, 410.8) * (1 - ramp(t, 410.8, 411)))


def G09(t, u):                                                          # tentacles move to grow out of her hair and spine
    cam = lerp3((960, 420, 1.3), (960, 480, 1.05), ease(u / 4.3))
    return grade(gallery(t, cam, limbs=1.0, woman=1.0, tendrils=ramp(t, 414.6, 417.6)), t)


def G10(t, u):                                                          # and she tried to speak
    cam = lerp3((960, 200, 2.6), (960, 175, 3.6), ease(u / 2.9))
    return grade(gallery(t, cam, limbs=1.0, woman=1.0, tendrils=1.0, mouth=ease(ramp(t, 419.6, 420.4))), t)


def G11(t, u):                                                          # [DATA EXPUNGED]; the team lead, Dr Tilda Moose
    if t < 423.2:
        cv = blank(); text(cv, CAM0, 960, 540, '[DATA EXPUNGED]', 80, (236, 230, 216), FCB, alpha=ramp(t, 421.8, 422.0))
        return grade(arr(cv), t, vig=0.9)
    cam = lerp3((1300, 520, 1.3), (1500, 500, 1.9), ease(ramp(t, 423.2, 426.5)))
    return grade(desk(cam, [P('interview'), P('photo'), P('photo_label')]), t)


def G12(t, u):                                                          # her voice inside their heads; some fainted
    cam = hand_held(lerp3((960, 540, 1.0), (960, 500, 1.3), ease(u / 5.7)), t, 14)
    a = arr(compose('inserts', cam, [P('whair', rot=wob(t, 0.3, 2), pivot=(960, 300)), P('wface')]))
    a = xfade(a, WHITE, 0.25 * max(0, math.sin(t * 4)) ** 8)
    a = xfade(a, BLACK, ramp(t, 430.2, 430.7) * (1 - ramp(t, 431.2, 431.8)))
    return grade(wobble(a, t, 10), t, shake=3)


def G13(t, u):                                                          # every memory he ever felt something about, in minutes
    cam = (960, 540, 1.0); pcs = []
    for i, n in enumerate(('mem_house', 'mem_dog', 'mem_girl')):
        a = t * 1.8 + i * 2.09; R0 = 300 + 60 * math.sin(t * 0.7 + i)
        pv = {'mem_house': (600, 600), 'mem_dog': (1000, 560), 'mem_girl': (1400, 600)}[n]
        pcs.append(P(n, dx=960 + R0 * math.cos(a) - pv[0], dy=540 + 0.6 * R0 * math.sin(a) - pv[1], rot=math.degrees(a) * 0.3, s=0.7 + 0.3 * math.sin(a), pivot=pv))
    a = arr(compose('inserts', cam, pcs))
    return grade(wobble(a, t, 6), t, vig=0.9)


def G14(t, u):                                                          # she tore three of them apart and put them back together
    cam = lerp3((960, 560, 1.05), (960, 560, 1.15), ease(u / 5.7))
    tear = (2, 5, 7) if 439.2 <= t < 441.4 else ()
    return grade(gallery(t, cam, limbs=1.0, woman=1.0, tendrils=1.0, tear=tear), t, shake=6 * float(bool(tear)))


def G15(t, u):                                                          # she does not understand pain
    cam = lerp3((960, 450, 1.2), (960, 420, 1.45), ease(u / 2.9))
    return grade(arr(compose('inserts', cam, [P('whair'), P('wface')])), t, vig=0.9)


def G16(t, u):                                                          # a stranger walks in with a squad, orders from O5-10
    cam = lerp3((260, 560, 2.2), (220, 520, 2.6), ease(u / 7.5))
    a = gallery(t, cam, limbs=1.0, woman=1.0, tendrils=1.0, stranger=ramp(t, 448.2, 448.9))
    cv = img(a).convert('RGBA'); text(cv, CAM0, 1500, 900, 'ORDERS: O5-10', 60, (220, 40, 36), FI, alpha=ramp(t, 452.3, 452.6))
    return grade(arr(cv), t)


def G17(t, u):                                                          # he tried to talk to her; what he said is blacked out
    cam = (960, 470, 1.5); cv = compose('file', cam, [P('bar_0', sx=max(0.01, ease(ramp(t, 457.4, 458.2))), pivot=(590, 400))])
    stamp_on(cv, 'st_expunged', t, 458.5, pivot=(960, 540), cam=cam)
    return grade(arr(cv), t, shake=6 * pulse(t, 458.5, 458.7))


def G18(t, u):                                                          # Agent Jackson throws the breaker
    cam = lerp3((960, 540, 1.1), (960, 520, 1.3), ease(u / 4.0))
    k = ease(ramp(t, 461.7, 462.1))
    a = arr(compose('inserts', cam, [P('breaker'), P('lever', rot=lerp(0, 170, k), pivot=(960, 560))]))
    return grade(a * (0.55 + 0.45 * k), t, shake=5 * pulse(t, 462.0, 462.2))


def G19(t, u):                                                          # the heat came on
    cam = lerp3((1300, 560, 1.3), (1100, 560, 1.15), ease(u / 1.3))
    return grade(vault(t, cam, gens=7 * ramp(t, 464.1, 464.6), heat=ramp(t, 464.3, 465.0)), t, tint=TINT_V)


def G20(t, u):                                                          # twenty-one minutes later, it shrank back down
    cam = lerp3((960, 480, 1.1), (960, 540, 1.0), ease(u / 5.7))
    return grade(gallery(t, cam, limbs=1.0, woman=1.0, tendrils=1 - ramp(t, 467.6, 469.0), sink=ramp(t, 467.8, 470.0)), t)


def G21(t, u):                                                          # all nine survived; only their minds were hurt
    cam = lerp3((960, 640, 1.2), (960, 640, 1.35), ease(u / 5.3))
    return grade(gallery(t, cam, lying=ramp(t, 471.2, 472.2)) * 0.85, t, vig=0.85)


def G22(t, u):                                                          # the walls it had changed never changed back
    cam = lerp3((300, 300, 1.6), (1600, 700, 1.6), ease(u / 3.9))
    return grade(star(t, cam, arms=0.0, core=0.0), t)


def G23(t, u):                                                          # O5-10 removed; Gloria suspended
    cam = (960, 560, 1.4); cv = compose('file', cam, [])
    stamp_on(cv, 'st_removed', t, 482.8, pivot=(960, 420), cam=cam); stamp_on(cv, 'st_suspended', t, 485.7, pivot=(960, 700), cam=cam)
    a = xfade(arr(cv), BLACK, ramp(t, 487.6, 488.4))
    return grade(a, t, shake=6 * max(pulse(t, 482.8, 483.0), pulse(t, 485.7, 485.9)))


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ ENDING  (c7p1 490.6-536.2)
def H01(t, u):                                                          # what did she want? Moose believed: a paradise
    cam = lerp3((1560, 500, 1.5), (1560, 470, 2.4), ease(u / 6.0))
    return grade(xfade(BLACK, desk(cam, [P('photo'), P('photo_label')]), ramp(t, 490.6, 491.2)), t)


def H02(t, u):                                                          # her paradise; us; or a dog; or a housefly
    cam = lerp3((960, 300, 2.2), (960, 560, 1.0), ease(ramp(t, 496.6, 501.5)))
    kd, kf = slam(t, 505.0, 0.25), slam(t, 507.0, 0.25)
    pcs = [P('dog', s=lerp(0.2, 1.0, kd), alpha=kd), P('fly', s=lerp(0.2, 1.0, kf), alpha=kf, rot=wob(t, 3, 3))]
    a = arr(compose('paradise', cam, pcs))
    return grade(a, t, tint=(1.02, 1.0, 0.96), vig=0.6)


def H03(t, u):                                                          # if she breaks out again, we have to be there first
    cam = lerp3((700, 560, 1.3), (1200, 560, 1.3), ease(u / 5.2))
    return grade(vault(t, cam, coats=(0, 1, 2), guard=True), t, tint=TINT_V)


def H04(t, u):                                                          # and then she said one more thing
    cam = lerp3((960, 520, 1.1), (960, 600, 1.6), ease(u / 2.6))
    return grade(desk(cam, [P('interview')]), t)


def H05(t, u):                                                          # it never had time to finish studying them: a half-built person
    cam = lerp3((930, 700, 1.4), (930, 720, 2.3), ease(u / 8.4))
    return grade(board(t, cam, tmpl_man=ramp(t, 517.0, 521.5) * 0.75, eyes=[1] * 7, proc_fast=float(t < 523.5)), t, vig=0.85)


def H06(t, u):                                                          # so it sits on its stone, warm, kept alive by seven generators
    cam = lerp3((1000, 560, 2.2), (1100, 560, 1.0), ease(u / 9.3))
    return grade(vault(t, cam, runes=0.6), t, tint=TINT_V)


def H07(t, u):                                                          # waiting to get cold
    cam = lerp3((957, 591, 1.6), (957, 591, 1.9), ease(u / 2.0))
    a = board(t, cam, proc=1.0 - 0.7 * ramp(t, 535.0, 536.0), runes=0.5)
    return grade(xfade(a, BLACK, ramp(t, 535.8, 536.6)), t, vig=0.9)


def H08(t, u):                                                          # RULE 003
    cv = blank(); k = slam(t, 537.2)
    if k:
        text(cv, CAM0, 960, 470, 'RULE 003', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 590, 'NEVER LET IT GET COLD.', 56, (236, 230, 216), FI, alpha=k)
        text(cv, CAM0, 960, 660, 'IF THE LIGHTS GO OUT, HOLD ON.', 56, (236, 230, 216), FI, alpha=ramp(t, 538.4, 538.7))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, 537.2, 537.5))


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (5.9, 'A02'), (11.8, 'A03'), (17.2, 'A04'), (20.8, 'A05'), (22.6, 'A06'), (24.6, 'A07'), (26.3, 'A08'), (33.9, 'CH1'),
         (37.9, 'B01'), (44.5, 'B02'), (56.2, 'B03'), (63.6, 'B04'), (68.0, 'B05'), (74.4, 'B06'), (76.9, 'CH2'),
         (80.4, 'C01'), (91.1, 'C02'), (97.7, 'C03'), (107.5, 'C04'), (113.1, 'C05'), (119.1, 'C06'), (127.0, 'C07'), (133.6, 'C08'), (142.4, 'C09'),
         (148.0, 'C10'), (154.7, 'C11'), (158.2, 'CH3'),
         (161.7, 'D01'), (170.1, 'D02'), (178.2, 'D03'), (185.0, 'D04'), (194.5, 'D05'), (199.6, 'D06'), (207.0, 'D07'), (211.5, 'D08'), (216.8, 'D09'),
         (228.7, 'CH4'),
         (232.2, 'E01'), (237.8, 'E02'), (247.5, 'E03'), (251.6, 'E04'), (257.7, 'E05'), (263.8, 'E06'), (269.0, 'E07'), (273.5, 'E08'), (277.1, 'E09'),
         (280.6, 'E10'), (285.4, 'E11'), (292.9, 'E12'), (297.3, 'E13'), (301.8, 'E14'), (310.6, 'CH5'),
         (314.1, 'F01'), (320.6, 'F02'), (332.6, 'F03'), (337.7, 'F04'), (346.2, 'F05'), (357.5, 'F06'), (360.0, 'F07'), (364.1, 'F08'), (371.5, 'F09'),
         (374.4, 'CH6'),
         (377.9, 'G01'), (384.0, 'G02'), (386.8, 'G03'), (389.4, 'G04'), (394.3, 'G05'), (399.7, 'G06'), (403.3, 'G07'), (408.9, 'G08'), (414.5, 'G09'),
         (418.8, 'G10'), (421.7, 'G11'), (426.5, 'G12'), (432.2, 'G13'), (438.9, 'G14'), (444.6, 'G15'), (447.5, 'G16'), (455.0, 'G17'), (460.1, 'G18'),
         (464.1, 'G19'), (465.4, 'G20'), (471.1, 'G21'), (476.4, 'G22'), (480.3, 'G23'), (488.4, 'BLK'),
         (490.6, 'H01'), (496.6, 'H02'), (509.0, 'H03'), (514.2, 'H04'), (516.8, 'H05'), (525.2, 'H06'), (534.5, 'H07'), (536.6, 'H08')]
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
