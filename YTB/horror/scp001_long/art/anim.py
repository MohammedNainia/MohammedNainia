"""The paper animator for SCP-001 THE GATE GUARDIAN (long-form, 16:9, 1920x1080). Pieces from sets.py and giant.py.
Shots follow ../shotlist.txt; times come from the narration (../voice/layout_en.json, words_en.json).
    py anim.py 3,30.5,90       ->  out/check/t_<t>.png
    py anim.py --sheet [a b]   ->  out/check/sheet.jpg (two frames per shot between a and b seconds)"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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
def flick(t, n=3, fps=8): return int(step(t, fps) * fps) % n
def wob(t, f=0.7, a=1.0, ph=0.0): return a * math.sin(t * f * 2 * math.pi + ph)


_SETS = {}


def load(name):
    if name not in _SETS:
        d = os.path.join(SP, name); meta = json.load(open(os.path.join(d, 'meta.json')))
        if 'pieces' in meta: meta = meta['pieces']
        pcs = {k: (Image.open(os.path.join(d, k + '.png')).convert('RGBA'), tuple(v)) for k, v in meta.items()}
        _SETS[name] = (Image.open(os.path.join(d, 'plate.jpg')).convert('RGBA'), pcs)
    return _SETS[name]


def P(name, dx=0.0, dy=0.0, s=1.0, sx=None, sy=None, rot=0.0, pivot=(960, 540), alpha=1.0, set_=None):
    return dict(name=name, dx=dx, dy=dy, sx=s if sx is None else sx, sy=s if sy is None else sy, rot=rot, pivot=pivot, alpha=alpha, set=set_)


def clamp(cam):
    cx, cy, z = cam; z = max(z, 1.0); hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), W - hw), min(max(cy, hh), H - hh), z)


def draw(canvas, img, off, p, cam):
    """draw a 2x sprite (img at 2x offset off) with piece transform p through camera cam (world centre x, y, zoom)"""
    cx, cy, z = cam; sx, sy, r = p['sx'], p['sy'], math.radians(p['rot']); px, py = p['pivot']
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
    if p['alpha'] < 1: im.putalpha(im.getchannel('A').point(lambda v, k=p['alpha']: int(v * k)))
    canvas.alpha_composite(im, (x0, y0))


def compose(setname, cam, pieces, plate=True, bg=(0, 0, 0), free=False):
    """the set's plate and pieces through the camera. free: allow zoom < 1 (no clamping)"""
    pl, pcs = load(setname); cam = cam if free else clamp(cam)
    cv = Image.new('RGBA', (W, H), bg + (255,))
    if plate: draw(cv, pl, (0, 0), P('plate'), cam)
    for p in pieces:
        if p is None or p['alpha'] <= 0: continue
        if callable(p.get('fn')): p['fn'](cv, cam); continue
        img, off = (load(p['set'])[1] if p['set'] else pcs)[p['name']]; draw(cv, img, off, p, cam)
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


def text(cv, cam, x, y, s, size, fill, font=FI, anchor='mm', alpha=1.0, glowc=None):
    """text at world (x, y), scaled by the camera"""
    if alpha <= 0: return
    sx, sy = to_screen(x, y, cam); f = ImageFont.truetype(font, max(6, int(size * cam[2])))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((sx, sy), s, font=f, fill=tuple(fill) + (int(255 * alpha),), anchor=anchor)
    cv.alpha_composite(lay)


def xfade(a0, a1, k): return a0 * (1 - k) + a1 * k
BLACK = np.zeros((H, W, 3), np.float32) + 3


# ================================================================ the giant: pieces, wings, rings, fire, 104 eyes that blink and look
GM = json.load(open(os.path.join(SP, 'giant', 'meta.json')))
GCX, GFOOT = 960, 880
EYES = {}


def eye_sprite(look, lid):
    k = f'{look}_{lid}'
    if k not in EYES:
        im = Image.open(os.path.join(SP, 'eyes', k + '.png')).convert('RGBA'); c = json.load(open(os.path.join(SP, 'eyes', k + '.json')))
        EYES[k] = (im, (c['cx'], c['cy']))
    return EYES[k]


def eye_state(i, t, mode):
    """mode: 'live' (each eye blinks on its own, glances about), 'shut', 'open' (all open, staring at us), 'wake' (opening one by one)"""
    r = np.random.default_rng(1000 + i); period = r.uniform(3.0, 7.0); ph = r.uniform(0, period)
    looks = 'clrud'; li = int((t + ph) / r.uniform(1.6, 3.4)) % 5; look = looks[(li * 3 + i) % 5]
    if mode == 'shut': return 'c', 's'
    if mode == 'open': return 'c', 'o'
    if isinstance(mode, tuple) and mode[0] == 'wake':                  # ('wake', t0, t1): eyes open in a random order
        t0, t1 = mode[1], mode[2]; when = t0 + (t1 - t0) * r.random()
        if t < when: return 'c', 's'
        return ('c', 'h') if t < when + 0.12 else ('c', 'o')
    b = (t + ph) % period
    lid = 's' if b < 0.09 else ('h' if b < 0.18 else 'o')
    if r.random() < 0.15: lid = 'h' if lid == 'o' else lid
    return look, lid


def giant(cv, cam, t, base=(960, 880, 1.0), wings=1.0, wing_lift=0.0, ring_rot=None, eyes='live', face_eye=None, fire=True, extra=None):
    """the Watcher onto cv. base = where its feet stand and its scale. wings: 0 folded .. 1 spread; wing_lift: degrees up.
    face_eye: override the big eye ('s', 'h', 'o')."""
    bx, by, bs = base
    def T(q, rot=0.0):
        """the single affine for a piece rotated 'rot' about q, then scaled bs about the feet and moved to base"""
        return dict(pivot=q, sx=bs, sy=bs, rot=rot, dx=bx - GCX + bs * (q[0] - GCX) - q[0] + GCX - (bs * (q[0] - GCX) + GCX - q[0]) + (bs - 1) * (q[0] - GCX) * 0 + (q[0] * (bs - 1) - (bs - 1) * GCX) * 0 + (bs - 1) * 0,
                    dy=0)
    def place(q, rot):
        # x' = bs * R (x - q) + [base + bs (q - foot)]   ->  P(pivot=q, s=bs, rot, dx, dy) with q + d = base + bs (q - foot)
        dx = bx + bs * (q[0] - GCX) - q[0]; dy = by + bs * (q[1] - GFOOT) - q[1]
        return dict(pivot=q, sx=bs, sy=bs, rot=rot, dx=dx, dy=dy)
    def world(x, y, q, rot):
        a = math.radians(rot); c, s = math.cos(a), math.sin(a); u, v = x - q[0], y - q[1]
        return (bx + bs * (q[0] + c * u - s * v - GCX), by + bs * (q[1] + s * u + c * v - GFOOT))
    pcs = load('giant')[1]
    rr = ((t * 4.0) % 360) if ring_rot is None else ring_rot
    rq = (960, 190 + (880 - 190) / 9.5 * 0.4)
    spread = lambda k: (1 - wings) * 70 * k - wing_lift * k + wob(t, 0.12, 1.5) * k
    tf = {'rings': (rq, rr * 0.0), 'wing_l': (tuple(GM['pivots']['wing_l']), -spread(-1) * -1 if False else spread(1) * 1),
          'wing_r': (tuple(GM['pivots']['wing_r']), -spread(1)), 'body': ((GCX, GFOOT), 0.0), 'fire': ((GCX, GFOOT), 0.0),
          'hilt': ((GCX, GFOOT), 0.0), 'hands': ((GCX, GFOOT), 0.0), 'face': ((GCX, GFOOT), 0.0)}
    tf['wing_l'] = (tuple(GM['pivots']['wing_l']), -spread(-1))
    ring_spin = rr
    for nm in GM['order']:
        if nm == 'fire' and not fire: continue
        key = f'fire_{flick(t, 3, 10)}' if nm == 'fire' else nm
        q, rot = tf[nm]
        if nm == 'rings':                                               # the rings sway round their centre rather than spin a sprite
            rot = wob(t, 0.05, 6.0)
        im, off = pcs[key]; draw(cv, im, off, P(key, **place(q, rot)), cam)
        for i, e in enumerate(GM['eyes']):
            if e['piece'] != nm: continue
            if e.get('face'):
                look, lid = ('c', face_eye) if face_eye else eye_state(i, t, eyes if eyes in ('shut', 'open') or isinstance(eyes, tuple) else 'live')
                if not face_eye and eyes == 'live': look, lid = 'c', 'o'
            else: look, lid = eye_state(i, t, eyes)
            ex, ey = world(e['x'], e['y'], q, rot)
            src, (ecx, ecy) = eye_sprite(look, lid)
            sc = e['s'] / 2.0 * bs
            draw(cv, src, (ex * 2 - ecx, ey * 2 - ecy), dict(pivot=(ex, ey), sx=sc, sy=sc, rot=math.degrees(e['a']) + rot, dx=0, dy=0, alpha=1.0), cam)
    if extra: extra(cv, cam)


def giant_frame(cam, t, plate='giant', **kw):
    cv = compose(plate, cam, [])
    giant(cv, cam, t, **kw)
    a = arr(cv)
    bx, by, bs = kw.get('base', (960, 880, 1.0))
    if kw.get('fire', True):
        glow(a, bx, by - 230 * bs, 260 * bs, (255, 130, 40), 0.28 + 0.05 * math.sin(t * 13), cam)
    glow(a, bx, by - 690 * bs + 40 * bs, 300 * bs, (255, 170, 80), 0.1, cam)
    return a


# ================================================================ COLD OPEN (s01-s09) and the title
T_FORGET = W_('FORGET'); T_PREP = W_('PREPARE'); T_LOCKED = W_('locked'); T_TITLE = en('c0p1')


def S01(t, u):                                                          # black, the LEVEL 5 stamp slams in, a cursor blinks
    cv = Image.new('RGBA', (W, H), (4, 4, 4, 255)); cam = (960, 540, 1.0)
    k = ease(ramp(u, 0.25, 0.45)); s = lerp(1.8, 1.0, k)
    if u > 0.25: draw(cv, *load('file')[1]['st_level5'], P('st_level5', s=s, alpha=min(1, k * 1.5)), cam)
    if int(t * 2) % 2 == 0: text(cv, cam, 960, 760, '_', 60, (220, 30, 30), FCB)
    return grade(arr(cv), t, vig=0.9, shake=6 * (1 - ramp(u, 0.45, 0.7)) * (u > 0.45))


def S02(t, u):                                                          # the night desert; far off, the giant, its sword a red spark
    x = ease(ramp(t, 2.5, 8.3)); cam = lerp3((960, 560, 1.0), (960, 700, 1.6), x)
    cv = compose('line', cam, [P('posts')])
    giant(cv, cam, t, base=(960, 872, 0.22), eyes='shut')
    a = arr(cv); glow(a, 960, 830, 120, (255, 120, 40), 0.35, cam)
    return grade(a, t, tint=(1.0, 0.94, 0.92))


def S03(t, u):                                                          # tilt up the burning blade to the hands on the hilt
    x = ease(ramp(t, 8.3, 12.1)); cam = lerp3((960, 800, 2.8), (960, 470, 2.6), x)
    return grade(giant_frame(cam, t, eyes='shut'), t, shake=1.5)


def S04(t, u):                                                          # the head: crossed wings, rings turning, every eye shut
    x = ease(ramp(t, 12.1, 17.7)); cam = lerp3((960, 300, 2.0), (960, 270, 2.5), x)
    return grade(giant_frame(cam, t, eyes='shut', face_eye='s'), t)


def S05(t, u):                                                          # the 1 km posts; a tumbleweed rolls over the line and burns
    cam = lerp3((960, 640, 1.5), (960, 650, 1.6), ease(u / 4.8))
    x = lerp(300, 1000, ease(ramp(u, 0.0, 3.2))); y = lerp(1050, 975, ease(ramp(u, 0.0, 3.2))); burn = ramp(u, 3.0, 3.3)
    cv = compose('line', cam, [P('posts')])
    giant(cv, cam, t, base=(1000, 872, 0.2), eyes='shut')
    draw(cv, *load('line')[1]['tumbleweed'], P('tumbleweed', dx=x - 300, dy=y - 960, s=1.6, rot=-u * 260, pivot=(300, 960), alpha=1 - burn), cam)
    a = arr(cv); glow(a, 1000, 830, 100, (255, 120, 40), 0.3, cam)
    if burn > 0:
        glow(a, x, y - 10, 70 + 60 * burn, (255, 250, 230), 0.9 * (1 - ramp(u, 3.3, 3.9)), cam)
        glow(a, x, y - 40, 40, (80, 70, 70), 0.4 * ramp(u, 3.3, 4.5), cam)
    return grade(a, t, shake=4 * (ramp(u, 3.0, 3.15) - ramp(u, 3.15, 3.6)))


def S06(t, u):                                                          # a soldier; FORGET burns in light; he turns and walks away
    cam = lerp3((560, 560, 2.0), (560, 540, 2.3), ease(ramp(t, 22.5, T_FORGET)))
    blank = t >= T_FORGET; back = t >= T_FORGET + 1.4
    if not back:
        cv = compose('people', cam, [P('x_soldier_blank' if blank else 'soldier')])
    else:
        w = ease(ramp(t, T_FORGET + 1.4, 29.6)); s = lerp(1.0, 0.55, w)
        cv = compose('people', (560, 540, 2.3), [P(f'x_soldier_back_{flick(t, 2, 4)}', s=s, pivot=(560, 980), dy=-w * 60)])
    if blank:
        k = ramp(t, T_FORGET, T_FORGET + 0.25) * (1 - ramp(t, T_FORGET + 1.3, T_FORGET + 1.7))
        text(cv, cam if not back else (560, 540, 2.3), 560, 330, 'FORGET', 70, (255, 244, 220), FI, alpha=k)
    a = arr(cv)
    if blank: glow(a, 560, 330, 180, (255, 220, 160), 0.4 * (1 - ramp(t, T_FORGET + 1.3, T_FORGET + 1.7)), cam)
    return grade(a, t)


def S07(t, u):                                                          # long ago, a man on his knees; the big eye opens: PREPARE
    if t < T_PREP - 0.25:
        cam = lerp3((700, 620, 1.6), (720, 560, 2.0), ease(ramp(t, 29.6, T_PREP)))
        a = arr(compose('founder', cam, [P('x_founder_up', dy=wob(t, 0.3, 2))]))
        return grade(a, t, tint=(1.04, 0.96, 0.84), vig=0.85)
    cam = (960, 262, 3.0); open_ = 'h' if t < T_PREP else 'o'
    a = giant_frame(cam, t, eyes='shut', face_eye=open_)
    k = ramp(t, T_PREP, T_PREP + 0.3) * (1 - ramp(t, 34.4, 34.9))
    cv = img(a).convert('RGBA'); text(cv, (960, 540, 1.0), 960, 860, 'PREPARE', 120, (255, 244, 220), FI, alpha=k); a = arr(cv)
    glow(a, 960, 540, 600, (255, 240, 210), 0.5 * (1 - ramp(t, T_PREP, T_PREP + 0.6)), (960, 540, 1.0))
    return grade(a, t, shake=5 * (1 - ramp(t, T_PREP, T_PREP + 0.8)))


def logo_draw(cv, cam, k):
    """the Foundation's mark drawn on: the parchment, a wedge that grows round"""
    pl, pcs = load('founder'); im, off = pcs['x_parchment']
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); cx, cy = 1410 * 2 - off[0], 550 * 2 - off[1]
    d.pieslice((cx - 400, cy - 400, cx + 400, cy + 400), -90, -90 + 360 * k, fill=255)
    base = Image.open(os.path.join(SP, 'founder', 'x_parchment.png')).convert('RGBA')
    paper = Image.new('RGBA', im.size, (226, 206, 160, 0)); paper.paste(base, (0, 0)); a_ = base.getchannel('A')
    blank = Image.new('RGBA', im.size, (226, 206, 160, 255)); blank.putalpha(a_)
    mix = Image.composite(base, blank, m)
    draw(cv, mix, off, P('x_parchment'), cam)


def S08(t, u):                                                          # his hand draws the Foundation's mark
    cam = lerp3((1410, 560, 1.5), (1410, 550, 1.8), ease(u / 3.8)); k = ease(ramp(u, 0.2, 3.4))
    cv = compose('founder', cam, [P('x_parchment', alpha=0)]); logo_draw(cv, cam, k)
    a_ = math.radians(-90 + 360 * k); qx, qy = 1410 + 150 * math.cos(a_), 550 + 150 * math.sin(a_)
    draw(cv, *load('founder')[1]['x_quill'], P('x_quill', dx=qx - 1640, dy=qy - 420), cam)
    return grade(arr(cv), t, tint=(1.04, 0.96, 0.84), vig=0.85)


def S09(t, u):                                                          # the 001 folder lands on the desk; LOCKED
    cam = lerp3((960, 540, 1.0), (960, 560, 1.15), ease(u / 7))
    k = ease(ramp(u, 0.0, 0.6)); lk = ramp(t, T_LOCKED - 0.1, T_LOCKED + 0.1)
    pcs = [P('folder', dy=lerp(-700, 0, k), rot=lerp(-8, 0, k)), P('folder_logo', dy=lerp(-700, 0, k), rot=lerp(-8, 0, k)),
           P('st_locked', s=lerp(1.6, 1.0, lk), alpha=lk)]
    a = arr(compose('file', cam, pcs))
    if t >= T_TITLE:                                                    # the title over black
        tk = ramp(t, T_TITLE, T_TITLE + 0.6) * (1 - ramp(t, st('c1p1') - 0.5, st('c1p1')))
        cv = Image.new('RGBA', (W, H), (4, 4, 4, 255)); draw(cv, *load('cards')[1]['title'], P('title', s=lerp(1.05, 1.0, ramp(t, T_TITLE, st('c1p1')))), (960, 540, 1.0))
        b = arr(cv); glow(b, 960, 540, 500, (200, 30, 20), 0.2, (960, 540, 1.0))
        a = xfade(a, xfade(BLACK, b, tk), ramp(t, T_TITLE, T_TITLE + 0.4))
    return grade(a, t, shake=5 * (ramp(t, T_LOCKED - 0.1, T_LOCKED) - ramp(t, T_LOCKED, T_LOCKED + 0.4)))


# ================================================================ CHAPTER 1: THE LOCKED FILE (s10-s16)
def card(t, n, t0, t1):
    k = ramp(t, t0, t0 + 0.5) * (1 - ramp(t, t1 - 0.5, t1))
    cv = Image.new('RGBA', (W, H), (4, 4, 4, 255)); draw(cv, *load('cards')[1][f'x_ch{n}'], P(f'x_ch{n}', s=lerp(1.04, 1.0, ramp(t, t0, t1))), (960, 540, 1.0))
    return grade(xfade(BLACK, arr(cv), k), t, vig=0.9)


def S_ch1(t, u): return card(t, 1, en('c0p1') + 4.0 - 4.0 + 0.0 if False else st('c1p1') - 0.01, st('c1p1') + 0.0)


def S10(t, u):                                                          # a Foundation site at night: searchlights, lit cells
    cam = lerp3((900, 560, 1.15), (1020, 600, 1.3), ease(ramp(t, st('c1p1'), W_('Each'))))
    on = [1.0 if (math.sin(t * 3 + i * 2) > -0.9) else 0.4 for i in range(3)]
    pcs = [P('beam_0', rot=wob(t, 0.12, 18), pivot=(340, 420), alpha=0.18), P('beam_1', rot=wob(t, 0.1, 18, 1.5), pivot=(1580, 420), alpha=0.18)]
    pcs += [P(f'cell_{i}', alpha=on[i]) for i in range(3)]
    return grade(arr(compose('site', cam, pcs)), t, tint=(0.92, 0.95, 1.04))


def S11(t, u):                                                          # the files flip past: 173, 096, 682
    t0 = W_('Each'); cam = (960, 540, 1.0)
    pcs = []
    for i in range(3):
        ti = t0 + 0.4 + i * 2.2; k = ease(ramp(t, ti, ti + 0.5))
        pcs.append(P(f'card_{i}', dy=lerp(900, 0, k), rot=lerp(12, (i - 1) * 3, k)))
    cv = compose('site', cam, pcs); a = arr(cv) * np.array([0.55, 0.55, 0.6], np.float32) if False else arr(cv)
    return grade(a, t, tint=(0.94, 0.95, 1.02))


def S12(t, u):                                                          # the danger scale: SAFE rattles, EUCLID shifts, KETER claws out
    ts = {'safe': W_('Safe', st('c1p1')), 'euclid': W_('Euclid', st('c1p1')), 'keter': W_('Keter', st('c1p1'))}
    named = max([k for k, v in ts.items() if v <= t], key=lambda k: ts[k], default=None)
    cam = lerp3((960, 540, 1.0), {'safe': (420, 540, 1.6), 'euclid': (960, 540, 1.6), 'keter': (1500, 540, 1.6), None: (960, 540, 1.0)}[named], ease(ramp(t, (ts[named] if named else 99), (ts[named] if named else 99) + 0.6)) if named else 0)
    if named:
        prev = {'euclid': 'safe', 'keter': 'euclid'}.get(named)
        c_prev = {'safe': (420, 540, 1.6), 'euclid': (960, 540, 1.6)}.get(prev, (960, 540, 1.0))
        c_now = {'safe': (420, 540, 1.6), 'euclid': (960, 540, 1.6), 'keter': (1500, 540, 1.6)}[named]
        cam = lerp3(c_prev, c_now, ease(ramp(t, ts[named], ts[named] + 0.7)))
    if t > ts['keter'] + 2.6: cam = lerp3(cam, (960, 540, 1.0), ease(ramp(t, ts['keter'] + 2.6, ts['keter'] + 3.6)))
    rat = (math.sin(t * 40) * 3) if (named == 'safe' and t - ts['safe'] < 1.6) else 0
    pcs = [P('box_safe'), P('box_euclid'), P('box_keter'),
           P('cube', dx=rat, rot=rat * 0.6, pivot=(435, 580)),
           P('shade', dx=wob(t, 0.4, 30) if t >= ts['euclid'] else 0, sx=1 + wob(t, 0.6, 0.05), pivot=(955, 660), alpha=1.0 if (t < ts['euclid'] or int(t * 3) % 4) else 0.3),
           P('claws', dy=-lerp(0, 120, ease(ramp(t, ts['keter'] + 0.3, ts['keter'] + 1.2))) + (math.sin(t * 25) * 4 if t > ts['keter'] else 0))]
    for nm in ('safe', 'euclid', 'keter'): pcs.append(P('ring_' + nm, alpha=1.0 if named == nm and int((t - ts[nm]) * 6) % 2 == 0 or (named == nm and t - ts[nm] > 0.6) else 0))
    a = arr(compose('scale', cam, pcs))
    if named: glow(a, {'safe': 420, 'euclid': 960, 'keter': 1500}[named], 480, 260, {'safe': (120, 200, 120), 'euclid': (230, 170, 60), 'keter': (230, 60, 40)}[named], 0.25, cam)
    return grade(a, t, shake=3 if (named == 'keter' and t - ts['keter'] > 0.3) else 0)


WARN = ['ITEM #: SCP-001', 'CLEARANCE: LEVEL 5 / O5 ONLY', '', 'ANY ATTEMPT TO ACCESS THIS FILE', 'WITHOUT LEVEL 5 AUTHORISATION', 'WILL ACTIVATE THE MEMETIC', 'KILL AGENT EMBEDDED BELOW.', '', 'SCROLLING FURTHER WILL CAUSE', 'IMMEDIATE CARDIAC ARREST.']


def S13(t, u):                                                          # the folder opens; the warning page types itself
    t_open = W_('different', st('c1p2')); cam = lerp3((960, 540, 1.0), (960, 500, 1.25), ease(ramp(t, t_open, t_open + 2)))
    k = ease(ramp(t, t_open, t_open + 0.6))
    pcs = [P('folder', alpha=1 - k * 0.0, sy=lerp(1, 1, k)), P('folder_logo', alpha=1 - k), P('page', dy=lerp(500, 0, k), alpha=k)]
    lv = ramp(t, W_('Level', st('c1p2')) - 0.05, W_('Level', st('c1p2')) + 0.1)
    pcs.append(P('st_level5', s=lerp(1.5, 0.7, lv), dx=0, dy=330, alpha=lv))
    cv = compose('file', cam, pcs)
    if k >= 1:
        n = int((t - t_open - 0.6) * 26); y = 300
        for line in WARN:
            if n <= 0: break
            text(cv, cam, 666, y, line[:n], 22, (30, 26, 26), FCB, anchor='lm'); n -= len(line); y += 50
    return grade(arr(cv), t, shake=4 * (lv - ramp(t, W_('Level', st('c1p2')) + 0.1, W_('Level', st('c1p2')) + 0.5)) if lv else 0)


def ecg(cv, cam, t, flat_at):
    """a heartbeat line along the ECG strip; it spikes, then runs flat"""
    pts = []
    for x in range(210, 1712, 4):
        tt = t - (1712 - x) / 600
        ph = (tt * 1.2) % 1.0
        yv = 0 if tt > flat_at else (-60 if 0.30 < ph < 0.33 else (40 if 0.33 < ph < 0.35 else (-10 if 0.2 < ph < 0.25 else 0)))
        pts.append(to_screen(x, 935 + yv, cam))
    d = ImageDraw.Draw(cv); d.line(pts, fill=(40, 120, 60, 255), width=max(2, int(3 * cam[2])))


def S14(t, u):                                                          # the page; the heartbeat strip spikes, then goes flat
    t_heart = W_('heart', st('c1p2')); cam = lerp3((960, 600, 1.15), (960, 780, 1.4), ease(ramp(t, t_heart - 2, t_heart)))
    cv = compose('file', cam, [P('folder'), P('page'), P('st_level5', s=0.7, dy=330), P('ecg')])
    n = 999; y = 300
    for line in WARN: text(cv, cam, 666, y, line, 22, (30, 26, 26), FCB, anchor='lm'); y += 50
    ecg(cv, cam, t, t_heart + 0.3)
    a = arr(cv)
    if t > t_heart + 0.3: a = a * np.array([1.0, 1 - 0.25 * ramp(t, t_heart + 0.3, t_heart + 1.2), 1 - 0.25 * ramp(t, t_heart + 0.3, t_heart + 1.2)], np.float32)
    return grade(a, t)


def S15(t, u):                                                          # a wall of 001 folders; most get FALSE
    t0 = W_('Some', st('c1p2')); cam = lerp3((960, 540, 1.0), (960, 540, 1.15), ease(u / 12))
    cv = Image.new('RGBA', (W, H), (18, 14, 12, 255)); pl, pcs = load('file')
    n = int(lerp(1, 40, ease(ramp(t, st('c1p2') + 22.4, t0 + 1.0))))
    r = np.random.default_rng(15)
    for i in range(min(n, 40)):
        col, row = i % 8, i // 8; x, y = 180 + col * 223, 130 + row * 205
        for nm in ('folder', 'folder_logo'):
            draw(cv, *pcs[nm], P(nm, s=0.2, dx=x - 960, dy=y - 540, rot=r.uniform(-3, 3)), cam)
        if i != 19 and t > t0 + 1.5 + (i % 13) * 0.35:
            draw(cv, *pcs['st_false'], P('st_false', s=0.4, dx=x - 400, dy=y - 300), cam)
    return grade(arr(cv), t)


def S16(t, u):                                                          # one folder pulled out: Dr Clef; THE GATE GUARDIAN
    t_clef = W_('Clef'); t_gg = W_('Gate', t_clef); cam = lerp3((960, 540, 1.0), (960, 560, 1.2), ease(u / 12))
    k = ease(ramp(u, 0, 1.0))
    pcs = [P('folder', s=lerp(0.2, 1.0, k), dx=lerp(-180 + 640, 0, k) * 0 + lerp(1069 - 960, 0, k), dy=lerp(745 - 540, 0, k)), P('folder_logo', s=lerp(0.2, 1.0, k), dx=lerp(1069 - 960, 0, k), dy=lerp(745 - 540, 0, k)),
           P('sig', dx=lerp(600, 0, ease(ramp(t, t_clef - 0.3, t_clef + 0.3))), alpha=ramp(t, t_clef - 0.3, t_clef)),
           P('st_title', s=lerp(1.5, 1.0, ramp(t, t_gg - 0.1, t_gg + 0.1)), alpha=ramp(t, t_gg - 0.1, t_gg + 0.1))]
    return grade(arr(compose('file', cam, pcs)), t, shake=4 * (ramp(t, t_gg, t_gg + 0.05) - ramp(t, t_gg + 0.05, t_gg + 0.4)))


def S_ch2(t, u): return card(t, 2, en('c1p2'), st('c2p1'))


# ================================================================ CHAPTER 2: THE GIANT (s17-s23)
def S17(t, u):                                                          # the needle can't settle between EUCLID and KETER
    cam = (960, 640, 1.1)
    ang = lerp(-90, 0, ease(ramp(u, 0, 1.2))) + (wob(t, 0.9, 28) + 30 if t > W_('Euclid', st('c2p1')) else 0)
    cv = compose('scale', cam, [P('x_gauge'), P('x_needle', rot=ang, pivot=(960, 900))])
    return grade(arr(cv), t, shake=2 if t > W_('Keter', st('c2p1')) else 0)


def S18(t, u):                                                          # no cell: a cage drawn round it, blown away
    cam = lerp3((960, 560, 1.0), (960, 540, 1.1), ease(u / 7))
    cv = compose('giant', cam, []); giant(cv, cam, t, base=(960, 880, 0.55), eyes='shut')
    tn = W_('Nothing', st('c2p1')); blow = ease(ramp(t, tn, tn + 1.2))
    if u > 0.3:
        d = ImageDraw.Draw(cv); k = ramp(u, 0.3, 1.2)
        for i in range(9):
            x = 700 + i * 65 + blow * (i - 4) * 120; y0 = 380 - blow * 200 * abs(i - 4) / 4
            sx0, sy0 = to_screen(x, y0, cam); sx1, sy1 = to_screen(x + blow * (i - 4) * 40, 880 - blow * 300, cam)
            d.line([(sx0, sy0), (sx0 + (sx1 - sx0) * k, sy0 + (sy1 - sy0) * k)], fill=(200, 200, 210, int(220 * (1 - blow))), width=4)
    a = arr(cv); glow(a, 960, 760, 140, (255, 130, 40), 0.25, cam)
    return grade(a, t, shake=4 * (blow > 0) * (1 - blow))


def S19(t, u):                                                          # Site 0: a lone hut far away, watching
    cam = lerp3((900, 640, 1.2), (900, 680, 1.5), ease(u / 5.6)); on = int(t * 1.5) % 2 == 0
    cv = compose('site0', cam, [P('hut'), P('beacon', alpha=1.0 if on else 0.2)])
    a = arr(cv); glow(a, 1060, 378, 30, (255, 60, 40), 0.5 if on else 0.1, cam); glow(a, 700, 760, 80, (255, 220, 140), 0.25, cam)
    return grade(a, t, tint=(0.94, 0.95, 1.03))


def S20(t, u):                                                          # the reveal: from its feet up its whole height; 300 m beside it
    x = ease(ramp(t, st('c2p2'), W_('That', st('c2p2')) + 0.2)); cam = lerp3((960, 820, 2.0), (960, 520, 1.0), x)
    a = giant_frame(cam, t, eyes='live')
    t3 = W_('three', st('c2p2')); k = ramp(t, t3 - 0.3, t3 + 0.2)
    if k > 0:
        cv = img(a).convert('RGBA'); draw(cv, *load('cards')[1]['x_scalebar'], P('x_scalebar', alpha=k), cam); a = arr(cv)
    return grade(a, t)


def extra_wings(cv, cam, t, n):
    pcs = load('giant')[1]; r = np.random.default_rng(21)
    for i in range(n):
        side = 'wing_l' if i % 2 else 'wing_r'; q = tuple(GM['pivots'][side]); k = -1 if side == 'wing_l' else 1
        rot = k * r.uniform(-75, 55) + wob(t, 0.3, 4, i); s = r.uniform(0.45, 1.0)
        draw(cv, *pcs[side], P(side, pivot=q, s=s, rot=rot), cam)


def S21(t, u):                                                          # wings: four ... two ... more than a hundred
    t2, t100 = W_('Some', st('c2p2')), W_('Once', st('c2p2'))
    fold = ease(ramp(t, t2, t2 + 0.6)) * (1 - ease(ramp(t, t100, t100 + 0.3)))
    more = int(lerp(0, 60, ease(ramp(t, t100 + 0.2, t100 + 1.4))))
    cam = (960, 500, 1.0); cv = compose('giant', cam, [])
    if more: extra_wings(cv, cam, t, more)
    giant(cv, cam, t, wings=1 - fold, eyes='live')
    a = arr(cv); glow(a, 960, 650, 260, (255, 130, 40), 0.28, cam)
    return grade(a, t, shake=3 if more and t < t100 + 1.4 else 0)


def S22(t, u):                                                          # the burning sword; its own number; the point in the earth
    tp = W_('point', st('c2p2')); cam = lerp3((960, 640, 2.2), (960, 800, 2.6), ease(ramp(t, tp - 0.5, tp + 1.5)))
    a = giant_frame(cam, t, eyes='live'); ts = W_('number', st('c2p2')); k = ramp(t, ts, ts + 0.4)
    cv = img(a).convert('RGBA')
    if k: text(cv, cam, 1110, 640, 'SCP-001-2', 34, (255, 230, 200), FI, alpha=k)
    return grade(arr(cv), t, shake=1.2)


def S23(t, u):                                                          # the head bowed; every eye shut; at the end one opens
    cam = lerp3((960, 300, 2.0), (960, 270, 2.6), ease(u / 12))
    return grade(giant_frame(cam, t, eyes='shut', face_eye='o' if t > en('c2p2') - 0.6 else 's'), t)


def S_ch3(t, u): return card(t, 3, en('c2p2'), st('c3p1'))


# ================================================================ CHAPTER 3: THE LINE (s24-s29)
def S24(t, u):                                                          # the map: a circle drawn round it, 1 KM
    cam = lerp3((960, 540, 1.0), (960, 540, 1.15), ease(u / 6.6))
    return grade(arr(compose('line', cam, [P('x_map')])) * 0.92, t)


def S25(t, u):                                                          # a robot rolls to the line: white
    t_d = W_('destroyed', st('c3p1')); cam = (820, 720, 1.6)
    cv = compose('line', cam, [P('posts')]); giant(cv, cam, t, base=(1000, 872, 0.2), eyes='live')
    x = lerp(-520, 0, ease(ramp(t, W_('robot') - 0.5, t_d)))
    if t < t_d + 0.15: draw(cv, *load('line')[1]['robot'], P('robot', dx=x, dy=wob(t, 3, 2)), cam)
    else: draw(cv, *load('line')[1]['scorch'], P('scorch'), cam)
    a = arr(cv); glow(a, 1000, 830, 100, (255, 120, 40), 0.3, cam)
    f = ramp(t, t_d, t_d + 0.1) * (1 - ramp(t, t_d + 0.2, t_d + 1.0))
    if f: glow(a, 700, 920, 300, (255, 255, 245), f, cam)
    return grade(a, t, shake=6 * f)


def S26(t, u):                                                          # a hundred drones; they burn at the line together
    t_all = W_('All', st('c3p1')); cam = (960, 600, 1.2)
    cv = compose('line', cam, [P('posts')]); giant(cv, cam, t, base=(1000, 872, 0.2), eyes='live')
    pcs = load('line')[1]; r = np.random.default_rng(26); burnt = t > t_all + 0.3; pts = []
    for i in range(100):
        x0, y0 = r.uniform(-400, 900), r.uniform(150, 700); k = ease(ramp(t, W_('flew') - 0.3, t_all + 0.3))
        x, y = lerp(x0, 600 + r.uniform(0, 800), k), lerp(y0, 700 + r.uniform(-60, 60), k)
        if not burnt: draw(cv, *pcs['drone'], P('drone', dx=x - 960, dy=y - 528 + wob(t, 2, 4, i), s=0.6), cam)
        pts.append((x, y))
    a = arr(cv); glow(a, 1000, 830, 100, (255, 120, 40), 0.3, cam)
    if burnt:
        f = 1 - ramp(t, t_all + 0.3, t_all + 2.0)
        for x, y in pts[::3]: glow(a, x, y, 14, (255, 200, 120), 0.8 * f, cam)
    return grade(a, t, shake=3 * (burnt and t < t_all + 0.8))


def S27(t, u):                                                          # three km back, a missile; it stops; turns; its launch site erupts
    t_never = W_('never', st('c3p2')); t_site = W_('launch', t_never); t_go = W_('missile', st('c3p2')); cam = (1180, 640, 1.35)
    cv = compose('line', cam, [P('posts')]); giant(cv, cam, t, base=(700, 872, 0.2), eyes='live')
    pcs = load('line')[1]
    if t < t_site + 0.2: draw(cv, *pcs['launcher'], P('launcher'), cam)
    if t_go < t < t_site + 0.2:
        if t < t_never:
            k = ease(ramp(t, t_go, t_never)); mx, my, rot = lerp(1540, 900, k), lerp(870, 700, k) - math.sin(k * math.pi) * 80, 180
        else:
            k = ease(ramp(t, t_never + 0.6, t_site)); turn = ease(ramp(t, t_never, t_never + 0.6))
            mx, my, rot = lerp(900, 1500, k), lerp(700, 880, k), lerp(180, 20, turn)
        draw(cv, *pcs['missile'], P('missile', dx=mx - 960, dy=my - 550, rot=rot, pivot=(960, 550)), cam)
    if t > t_site:
        f = ramp(t, t_site, t_site + 0.3)
        draw(cv, *pcs['blast'], P('blast', s=lerp(0.3, 1.2, f), pivot=(1460, 880), alpha=1 - ramp(t, t_site + 1.0, t_site + 2.0)), cam)
        draw(cv, *pcs['smoke'], P('smoke', alpha=ramp(t, t_site + 0.5, t_site + 2.0), sy=lerp(0.3, 1.0, ramp(t, t_site + 0.5, t_site + 4)), pivot=(1460, 900)), cam)
    a = arr(cv); glow(a, 700, 830, 100, (255, 120, 40), 0.3, cam)
    if t > t_site: glow(a, 1460, 880, 260, (255, 200, 120), 0.8 * (1 - ramp(t, t_site, t_site + 1.2)), cam)
    return grade(a, t, shake=8 * (t > t_site) * (1 - ramp(t, t_site, t_site + 1.0)))


def S29(t, u):                                                          # smoke over the launch site; it has not moved; its eyes open
    cam = lerp3((960, 600, 1.0), (960, 620, 1.2), ease(u / 7))
    cv = compose('line', cam, [P('posts'), P('smoke')]); giant(cv, cam, t, base=(960, 872, 0.3), eyes=('wake', W_('Distance') + 1, en('c3p2')))
    a = arr(cv); glow(a, 960, 820, 140, (255, 120, 40), 0.3, cam)
    return grade(a, t)


def S_ch4(t, u): return card(t, 4, en('c3p2'), st('c4p1'))


# ================================================================ CHAPTER 4: THE VOICE (s30-s36)
def S30(t, u):                                                          # extreme close on the big eye; it trembles
    cam = lerp3((960, 262, 4.0), (960, 259, 6.0), ease(u / 10))
    return grade(giant_frame(cam, t, eyes='open', face_eye='o'), t, shake=2.0 + 2 * (t > W_('voice', st('c4p1'))))


def S31(t, u):                                                          # FORGET: a soldier turns and walks home
    tf = W_('FORGET', st('c4p1')); cam = (560, 540, 2.3); back = t > tf + 1.4
    if not back: cv = compose('people', cam, [P('x_soldier_blank' if t > tf else 'soldier')])
    else:
        w = ease(ramp(t, tf + 1.4, tf + 7)); cv = compose('people', cam, [P(f'x_soldier_back_{flick(t, 2, 4)}', s=lerp(1, 0.45, w), pivot=(560, 980), dy=-w * 80)])
    text(cv, cam, 560, 330, 'FORGET', 70, (255, 244, 220), FI, alpha=ramp(t, tf, tf + 0.25) * (1 - ramp(t, tf + 1.3, tf + 1.7)))
    return grade(arr(cv), t)


def S32(t, u):                                                          # a D-class walks towards it; LEAVE; he stops
    tl = W_('LEAVE'); cam = (1300, 560, 2.0)
    if t < tl + 0.2:
        w = ease(ramp(t, W_('prisoner'), tl)); cv = compose('people', cam, [P(f'x_dclass_walk_{flick(t, 2, 4)}', s=lerp(0.7, 1.0, w), pivot=(1300, 980))])
    else: cv = compose('people', cam, [P('dclass')])
    k = ramp(t, tl, tl + 0.25) * (1 - ramp(t, tl + 1.6, tl + 2.0))
    text(cv, cam, 1300, 330, 'LEAVE', 70, (255, 244, 220), FI, alpha=k)
    a = arr(cv); glow(a, 1300, 330, 160, (255, 220, 160), 0.35 * k, cam)
    return grade(a, t)


def S33(t, u):                                                          # he refuses; a flash; then the research tent goes dark, lamp by lamp
    tt_ = W_('terminated'); tr = W_('researchers')
    if t < tr:
        a = arr(compose('people', (1300, 560, 2.0), [P('dclass')]))
        if t > tt_ + 0.4: a = a * 0 + 3
        f = ramp(t, tt_ + 0.3, tt_ + 0.35) * (1 - ramp(t, tt_ + 0.35, tt_ + 0.5))
        return grade(xfade(a, a * 0 + 250, f), t, shake=6 * f)
    cam = lerp3((960, 640, 1.2), (960, 660, 1.35), ease(ramp(t, tr, tr + 4)))
    off = [t > tr + 1.0 + i * 0.5 for i in range(6)]
    a = arr(compose('people', cam, [P('x_tent')] + [P(f'x_lamp_{i}', alpha=0 if off[i] else 1) for i in range(6)]))
    for i in range(6):
        if not off[i]: glow(a, 480 + i * 190, 620, 60, (255, 220, 140), 0.4, cam)
    return grade(a, t, vig=0.85)


def S34(t, u):                                                          # the file: a black bar where the answer should be
    k = ease(ramp(u, 0.2, 0.7))
    return grade(arr(compose('file', (960, 560, 1.3), [P('folder'), P('page'), P('bar', sx=max(k, 0.01), pivot=(610, 600))])), t)


def S35(t, u):                                                          # long ago: the Founder; PREPARE fills the sky
    tp = W_('PREPARE', st('c4p2')); cam = lerp3((700, 620, 1.3), (700, 560, 1.7), ease(u / 15))
    cv = compose('founder', cam, [P('founder' if t < W_('Founder', tp) else 'x_founder_up', dy=wob(t, 0.3, 2))])
    k = ramp(t, tp, tp + 0.3) * (1 - ramp(t, tp + 3, tp + 4))
    text(cv, (960, 540, 1.0), 960, 220, 'PREPARE', 140, (255, 248, 230), FI, alpha=k)
    a = arr(cv); glow(a, 960, 220, 500, (255, 240, 200), 0.4 * k, (960, 540, 1.0))
    return grade(a, t, tint=(1.04, 0.96, 0.84), shake=4 * ramp(t, tp, tp + 0.1) * (1 - ramp(t, tp + 0.1, tp + 0.8)))


def S36(t, u):                                                          # cells, guards, files: all of it obeying one word
    tb = W_('But', st('c4p2') + 15)
    if t >= tb - 0.3:
        cv = Image.new('RGBA', (W, H), (4, 4, 4, 255)); text(cv, (960, 540, 1.0), 960, 540, 'PREPARE.', 110, (210, 30, 30), FI, alpha=ramp(t, tb - 0.3, tb))
        return grade(arr(cv), t, vig=0.9)
    seg = int(u / 2.6) % 3
    if seg == 0: cv = compose('site', (1000, 600, 1.2), [P('beam_0', rot=wob(t, 0.12, 18), pivot=(340, 420), alpha=0.18), P('cell_0'), P('cell_1'), P('cell_2')])
    elif seg == 1: cv = compose('people', (560, 540, 2.0), [P('soldier')])
    else: cv = compose('file', (960, 540, 1.0), [P('folder'), P('folder_logo')])
    text(cv, (960, 540, 1.0), 960, 540, 'PREPARE', 220, (255, 255, 255), FI, alpha=0.12)
    return grade(arr(cv), t)


def S_ch5(t, u): return card(t, 5, en('c4p2'), st('c5p1'))


# ================================================================ CHAPTER 5: THE GARDEN (s37-s43)
def S37(t, u):                                                          # behind it, the gate: push in; a crack of green light
    cam = lerp3((960, 500, 1.0), (960, 560, 1.5), ease(u / 7.3))
    a = giant_frame(cam, t, eyes='live'); glow(a, 960, 600, 180, (150, 255, 190), 0.25 + 0.1 * math.sin(t * 2), cam)
    return grade(a, t)


def S38(t, u):                                                          # a long-range photo develops: a garden, and more like it
    cam = lerp3((960, 540, 1.0), (960, 520, 1.2), ease(u / 7.4))
    a = arr(compose('garden', cam, [P('photo'), P('fruit')]))
    return grade(xfade(a * 0 + 235, a, ease(ramp(u, 0.0, 2.5))), t, tint=(1.0, 0.98, 0.92))


def S39(t, u):                                                          # one tree; its fruit scribbled out
    k = ramp(u, 0.6, 1.6)
    return grade(arr(compose('garden', (960, 640, 2.6), [P('photo'), P('fruit'), P('scribble', sx=max(k, 0.01), pivot=(910, 620))])), t, tint=(1.0, 0.98, 0.92))


def S40(t, u):                                                          # tablets and a scroll; the place name blacked out
    tb = W_('blacked', st('c5p1')); cam = lerp3((960, 540, 1.0), (1340, 560, 1.6), ease(ramp(t, tb - 2, tb)))
    k = ease(ramp(t, tb, tb + 0.4))
    return grade(arr(compose('garden', cam, [P('x_texts'), P('x_bar', sx=max(k, 0.01), pivot=(1150, 560))])), t)


def S41(t, u):                                                          # an old engraving: rivers, a garden, a guard with a flaming sword
    cam = lerp3((960, 560, 1.0), (980, 560, 1.5), ease(u / 9.6))
    a = arr(compose('garden', cam, [P('x_engraving')])); tb = W_('burning', st('c5p1') + 20)
    glow(a, 1000, 700, 60, (255, 140, 60), 0.3 * ramp(t, tb, tb + 0.5), cam)
    return grade(a, t, tint=(1.04, 0.98, 0.88))


def S42(t, u):                                                          # Site 0 from outside; then inside, its one watcher
    tin = W_('One', st('c5p2'))
    if t < tin:
        cam = lerp3((860, 640, 1.2), (780, 720, 1.8), ease(u / 8.9))
        a = arr(compose('site0', cam, [P('hut'), P('beacon', alpha=1.0 if int(t * 1.5) % 2 == 0 else 0.2)])); glow(a, 700, 760, 80, (255, 220, 140), 0.3, cam)
        return grade(a, t, tint=(0.94, 0.95, 1.03))
    cam = lerp3((1000, 600, 1.2), (1040, 560, 1.6), ease(ramp(t, tin, tin + 10)))
    a = arr(compose('site0', cam, [P('x_inside'), P('x_locker'), P('x_printer'), P('x_o5', dy=wob(t, 0.2, 2)), P('x_phone')], plate=False))
    glow(a, 1660, 600, 120, (255, 220, 150), 0.3, cam)
    return grade(a, t)


def S43(t, u):                                                          # he watches; the red phone; a locker of supplies and holy books
    tw = W_('warn', st('c5p2')); tl = W_('supplies', st('c5p2'))
    cam = lerp3((1300, 500, 1.6), (1240, 600, 2.0), ease(ramp(t, tw - 1, tw + 1))) if t < tl - 0.5 else lerp3((1240, 600, 2.0), (280, 640, 1.8), ease(ramp(t, tl - 0.5, tl + 0.8)))
    ring = tw < t < tl and int(t * 8) % 2 == 0
    a = arr(compose('site0', cam, [P('x_inside'), P('x_locker'), P('x_printer'), P('x_o5'), P('x_phone', dx=3 if ring else 0)], plate=False))
    glow(a, 1600, 470, 30, (255, 90, 50), 0.5, cam)
    if ring: glow(a, 1245, 590, 60, (255, 60, 40), 0.4, cam)
    return grade(a, t)


def S_ch6(t, u): return card(t, 6, en('c5p2'), st('c6p1'))


# ================================================================ CHAPTER 6: THE BROTHERS (s44-s48)
def S44(t, u):                                                          # Able: chains, blades, a grin
    cam = lerp3((560, 560, 1.4), (560, 520, 1.9), ease(u / 15))
    return grade(arr(compose('brothers', cam, [P('able', dy=wob(t, 0.4, 2)), P('blades', dy=wob(t, 0.4, 2)), P('tag_able')])), t)


def S45(t, u):                                                          # he turns his back and sits down
    k = ease(ramp(u, 0, 0.8))
    return grade(arr(compose('brothers', (560, 640, 1.6), [P('x_able_sit', alpha=k), P('able', alpha=1 - k), P('blades', alpha=1 - k)])), t)


def S46(t, u):                                                          # Cain: calm, the mark on his brow
    cam = lerp3((1340, 560, 1.4), (1340, 420, 2.4), ease(u / 13.6))
    return grade(arr(compose('brothers', cam, [P('cain'), P('tag_cain')])), t)


def S47(t, u):                                                          # Cain walks back towards the gate; every eye opens and turns to him
    td = W_('distressed'); tb = W_('blacked', td)
    if t >= tb - 0.1:
        cv = Image.new('RGBA', (W, H), (226, 220, 204, 255)); draw(cv, *load('file')[1]['bar'], P('bar', s=1.4), (960, 540, 1.0))
        return grade(arr(cv), t)
    cam = lerp3((900, 640, 1.3), (960, 600, 1.6), ease(u / 8))
    cv = compose('line', cam, [P('posts')]); giant(cv, cam, t, base=(960, 872, 0.32), eyes=('wake', td - 0.5, td + 1.0))
    w = ease(ramp(u, 0, 8)); nm = 'x_cain_afraid' if t > td else f'x_cain_walk_{flick(t, 2, 3)}'
    draw(cv, *load('brothers')[1][nm], P(nm, s=lerp(0.3, 0.13, w), pivot=(1340, 980), dx=lerp(-720, -440, w), dy=lerp(40, -95, w)), cam)
    a = arr(cv); glow(a, 960, 820, 140, (255, 120, 40), 0.3, cam)
    return grade(a, t, shake=2 * (t > td))


def S48(t, u):                                                          # ALL EXPERIMENTS FORBIDDEN; the monsters' march erased
    tf = W_('banned'); tm = W_('walking', tf)
    if t < tm - 0.3:
        k = ramp(t, tf - 0.1, tf + 0.1)
        cv = compose('file', (960, 540, 1.0), [P('folder'), P('folder_logo'), P('st_forbidden', s=lerp(1.6, 1.0, k), alpha=k)])
        return grade(arr(cv), t, shake=5 * (k - ramp(t, tf + 0.1, tf + 0.5)))
    cam = (960, 600, 1.2); cv = compose('line', cam, [P('posts')]); giant(cv, cam, t, base=(1100, 872, 0.22), eyes='open')
    pcs = load('site')[1]; m = ease(ramp(t, tm, tm + 4)); er = ramp(t, en('c6p3') - 1.6, en('c6p3') - 0.2)
    for i in range(3):
        cx0 = 420 + i * 540
        draw(cv, *pcs[f'card_{i}'], P(f'card_{i}', s=0.25, pivot=(cx0, 540), dx=lerp(200, 600, m) + i * 120 - cx0, dy=880 - 540 + wob(t, 2, 6, i), alpha=1 - er), cam)
    a = arr(cv); glow(a, 1100, 830, 100, (255, 120, 40), 0.3, cam)
    return grade(a, t)


def S_ch7(t, u): return card(t, 7, en('c6p3'), st('c7p1'))


# ================================================================ CHAPTER 7: THE MESSAGE (s49-s53)
def printer(cv, cam, t, t0):
    pcs = load('site0')[1]; k = ease(ramp(t, t0, t0 + 6))
    draw(cv, *pcs['x_paper'], P('x_paper', dy=lerp(330, 0, k)), cam)
    draw(cv, *pcs['x_printer'], P('x_printer', dx=(1 if int(t * 20) % 2 and k < 1 else 0)), cam)


def S49(t, u):                                                          # the printer starts by itself: THE GATE IS OPEN
    cam = lerp3((900, 560, 1.4), (680, 560, 2.2), ease(u / 6))
    cv = compose('site0', cam, [P('x_inside'), P('x_locker'), P('x_o5')], plate=False); printer(cv, cam, t, st('c7p1') + 0.5)
    to = W_('open', st('c7p1')); k = ramp(t, to - 0.6, to) * (1 - ramp(t, to + 2.5, to + 3))
    text(cv, (960, 540, 1.0), 960, 200, 'THE GATE IS OPEN', 90, (240, 236, 226), FCB, alpha=k)
    return grade(arr(cv), t)


def S50(t, u):                                                          # through the telescope: it has not moved
    a = giant_frame((960, 480, 1.4), t, eyes='shut', face_eye='s')
    m = (np.hypot(XX - W / 2, YY - H / 2) < 470)[..., None]
    return grade(a * m + 3 * (~m), t)


def S51(t, u):                                                          # the date on the paper: years ahead
    td = W_('dated', st('c7p2')); cam = lerp3((680, 520, 2.2), (760, 660, 5.0), ease(ramp(t, td - 1.5, td + 0.5)))
    return grade(arr(compose('site0', cam, [P('x_inside'), P('x_paper'), P('x_printer')], plate=False)), t)


def S52(t, u):                                                          # every Foundation site lights red at once
    cam = lerp3((960, 540, 1.0), (960, 540, 1.1), ease(u / 9))
    a = arr(compose('worldmap', cam, [P('map'), P('dots', alpha=ramp(u, 0.5, 1.0))]))
    dots = json.load(open(os.path.join(HERE, 'out', 'sites.json'))); p = 0.5 + 0.5 * math.sin(t * 6)
    for x, y in dots: glow(a, x, y, 22, (255, 40, 30), (0.4 + 0.3 * p) * ramp(u, 0.5, 1.0), cam)
    return grade(a, t)


def S53(t, u):                                                          # the printout ends mid-word; the last word blacked out
    tb = W_('blacked', st('c7p3')); cam = (680, 560, 2.6)
    cv = compose('site0', cam, [P('x_inside'), P('x_paper'), P('x_printer')], plate=False)
    k = ease(ramp(t, tb, tb + 0.4))
    if k > 0:                                                           # a black bar over the last printed line
        d = ImageDraw.Draw(cv); x0, y0 = to_screen(728, 604, cam); x1, y1 = to_screen(728 + 76 * k, 628, cam)
        d.rectangle((x0, y0, x1, y1), fill=(12, 10, 10, 255))
    return grade(arr(cv), t)


# ================================================================ ENDING (s54-s56)
def S54(t, u):                                                          # wide: the guard, the sword, the word
    cam = lerp3((960, 540, 1.0), (960, 300, 1.6), ease(u / 20))
    return grade(giant_frame(cam, t, eyes='live'), t)


def S55(t, u):                                                          # push into the big eye; it closes
    cam = lerp3((960, 300, 1.6), (960, 259, 5.0), ease(u / 5.9))
    lid = 'o' if u < 4.2 else ('h' if u < 4.5 else 's')
    return grade(xfade(giant_frame(cam, t, eyes='open', face_eye=lid), BLACK, ramp(u, 4.8, 5.9)), t)


def S56(t, u):                                                          # black; RULE 001
    cv = Image.new('RGBA', (W, H), (4, 4, 4, 255)); k = ramp(u, 0.6, 0.8)
    draw(cv, *load('cards')[1]['x_rule'], P('x_rule', s=lerp(1.5, 1.0, k), alpha=k), (960, 540, 1.0))
    return grade(arr(cv), t, vig=0.9, shake=5 * (k - ramp(u, 0.8, 1.2)))


def S_black(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
c2, c3, c4, c5, c6, c7 = st('c2p1'), st('c3p1'), st('c4p1'), st('c5p1'), st('c6p1'), st('c7p1')
SHOTS = [(0.0, 'S01'), (2.5, 'S02'), (8.3, 'S03'), (12.1, 'S04'), (17.7, 'S05'), (22.5, 'S06'), (29.6, 'S07'), (W_('built') - 0.3, 'S08'),
         (W_('This', 36) - 0.2, 'S09'),
         (st('c1p1'), 'S10'), (W_('Each', st('c1p1')) - 0.2, 'S11'), (W_('That', W_('Each', st('c1p1'))) - 0.2, 'S12'),
         (st('c1p2') - 0.6, 'S13'), (W_('Level', st('c1p2')) + 1.2, 'S14'), (W_('Even', st('c1p2')) - 0.2, 'S15'), (W_('But', st('c1p2') + 30) - 0.2, 'S16'),
         (en('c1p2') + 0.3, 'S_ch2'),
         (c2, 'S17'), (W_('And', c2) - 0.2, 'S18'), (W_('So', c2 + 10) - 0.2, 'S19'), (st('c2p2') - 0.1, 'S20'), (W_('Light', c2) - 0.2, 'S21'),
         (W_('In', st('c2p2') + 15) - 0.2, 'S22'), (W_('giant', st('c2p2') + 30) - 0.5, 'S23'), (en('c2p2') + 0.3, 'S_ch3'),
         (c3, 'S24'), (W_('Foundation', c3) - 0.2, 'S25'), (W_('flew', c3) - 0.4, 'S26'), (st('c3p2') - 0.1, 'S27'),
         (W_('Distance', c3) - 0.2, 'S29'), (en('c3p2') + 0.3, 'S_ch4'),
         (c4, 'S30'), (W_('Most', c4) - 0.2, 'S31'), (W_('Foundation', c4 + 20) - 0.2, 'S32'), (W_('He', W_('LEAVE') + 1) - 0.2, 'S33'),
         (W_('file', c4 + 38) - 0.4, 'S34'), (st('c4p2') - 0.1, 'S35'), (W_('Every', st('c4p2')) - 0.2, 'S36'), (en('c4p2') + 0.3, 'S_ch5'),
         (c5, 'S37'), (W_('A', c5 + 6) - 0.2, 'S38'), (W_('One', c5) - 0.2, 'S39'), (W_('Founder', c5) - 0.4, 'S40'), (W_('But', c5 + 20) - 0.2, 'S41'),
         (st('c5p2') - 0.1, 'S42'), (W_('His', st('c5p2')) - 0.2, 'S43'), (en('c5p2') + 0.3, 'S_ch6'),
         (c6, 'S44'), (W_('He', c6 + 10) - 0.2, 'S45'), (st('c6p2') - 0.1, 'S46'), (W_('The', st('c6p2') + 12) - 0.2, 'S47'), (st('c6p3') - 0.1, 'S48'),
         (en('c6p3') + 0.3, 'S_ch7'),
         (c7, 'S49'), (st('c7p2') - 0.1, 'S50'), (W_('Until', st('c7p2')) - 0.2, 'S51'), (st('c7p3') - 0.1, 'S52'), (W_('The', st('c7p3') + 5) - 0.2, 'S53'),
         (en('c7p3') + 0.3, 'S_black'), (st('c8p1') - 0.1, 'S54'), (W_('Foundation', st('c8p1') + 15) - 0.2, 'S55'), (W_('Foundation', st('c8p1') + 15) + 5.7, 'S56')]
TEST_END = END


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return img(globals()[fn](t, t - a))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        i = sys.argv.index('--sheet'); a0 = float(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 0; a1 = float(sys.argv[i + 2]) if len(sys.argv) > i + 2 else TEST_END
        ts = []
        for j, (a, _) in enumerate(SHOTS):
            b = SHOTS[j + 1][0] if j + 1 < len(SHOTS) else TEST_END
            if a0 <= a < a1: ts += [a + (b - a) * 0.3, a + (b - a) * 0.8]
        ims = [frame(t).resize((480, 270)) for t in ts]
        cols = 4; S = Image.new('RGB', (cols * 484, ((len(ims) + cols - 1) // cols) * 274))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 484, (i // cols) * 274))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.1f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%06.2f.png' % float(s)))
