"""The paper animator for SCP-005 THE SKELETON KEY (long-form, 16:9, 1920x1080). Pieces from sets.py.
Engine from episodes 2 to 4 (compose, draw, glow, grade, text). Shots follow ../shotlist.txt; times come from the narration
(../voice/layout_en.json, words_en.json). Never the same move twice in a row. Red light = locked, green = open.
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



# ---------------------------------------------------------------- shared helpers for SCP-005
RED_L, GRN_L = (255, 46, 34), (70, 255, 110)
NIGHT = np.array([0.55, 0.6, 0.8], np.float32); COOL = np.array([0.86, 0.92, 1.0], np.float32); WARM = (255, 220, 160)
TAIL = 8.0
PAD_LED = (960, 520); CASE_LED = (1210, 760); TPAD_LED = (1440, 470); CDOOR_LED = (1340, 250); TOWER_LED = (1600, 150)
LOCK_LEDS = {'reader': (720, 420), 'bolt': (1290, 400), 'safe': (1760, 380)}
LX = [240, 720, 1200, 1680]
HIDDEN = (938, 500); KTIP = (900, 600)                                  # the test hand's key tip, at rest
_CM = os.path.join(SP, 'corridor', 'meta.json')
CORR = json.load(open(_CM))['lights']['doors'] if os.path.exists(_CM) else []
FLOOD = [(300, 260), (960, 200), (1620, 260)]; GFLOOD = [(260, 300), (760, 280), (1160, 280)]


def led(a, xy, g, cam, k=1.0, r=26):
    """a status light: red (g=0) to green (g=1)"""
    if k <= 0: return
    c = lerp3(RED_L, GRN_L, min(1, max(0, g)))
    glow(a, xy[0], xy[1], r, c, 0.9 * k, clamp(cam)); glow(a, xy[0], xy[1], r * 3, c, 0.18 * k, clamp(cam))


def flick(t, f=9.0): return 0.85 + 0.15 * (math.sin(t * f) * math.sin(t * f * 0.37) > -0.3)


def keypadv(t, cam, ins=1.0, g=0.0, dark=0.0):
    a = arr(compose('keypad', cam, [P('key', dy=lerp(-380, 40, ease(ins))), P('pad')]))
    a = lightmul(a, [(960, 560, 520, 1.0)], cam, amb=0.25 * (1 - dark))
    led(a, PAD_LED, g, cam); return a


def locksv(t, cam, sh=0.0, rd=0.0, bo=0.0, sf=0.0, key=None, amb=0.35):
    """sh: padlock open; rd: reader green; bo: bolt back; sf: safe open. key: (x, y, rot) for the small key"""
    pcs = [P('padlock'), P('shackle', dy=-60 * ease(sh), rot=-25 * ease(ramp(sh, 0.4, 1))), P('reader'), P('bolthouse'), P('bolt', dx=-150 * ease(bo)),
           P('safedoor', sx=max(0.15, 1 - 0.8 * ease(sf))), P('dial', rot=360 * sf, alpha=1 - ease(ramp(sf, 0.3, 0.6)))]
    if key: pcs.append(P('key', dx=key[0], dy=key[1], rot=key[2] if len(key) > 2 else 0))
    a = arr(compose('locks', cam, pcs))
    a = lightmul(a, [(x, 560, 300, 0.9) for x in LX], cam, amb=amb)
    led(a, LOCK_LEDS['reader'], rd, cam); led(a, LOCK_LEDS['bolt'], bo, cam); led(a, LOCK_LEDS['safe'], sf, cam)
    return a


def casev(t, cam, lid=0.0, g=0.0, key=1.0, kdy=0.0, room=True, dim=0.0, doors_g=0.0):
    pcs = ([P('room')] if room else []) + [P('podium'), P('key', alpha=key, dy=kdy, rot=0.6 * math.sin(t * 0.8), pivot=(700, 600)), P('glass'), P('lid', dy=-70 * ease(lid))]
    a = arr(compose('case', cam, pcs))
    a = lightmul(a, [(960, 520, 520, 1.0 - dim)], cam, amb=0.3 * (1 - dim))
    led(a, CASE_LED, g, cam)
    if room: led(a, (140, 230), doors_g, cam, 0.8); led(a, (1780, 230), doors_g, cam, 0.8)
    return a


def filev(cam, pcs): return arr(compose('file', cam, pcs))


def facv(t, cam, man=None, gate=0.0, guard=0.0):
    pcs = [P('gate', dx=-260 * ease(gate)), P('fence')]
    if man: pcs.insert(0, P('man', **man))
    if guard: pcs.append(P('guard', alpha=guard))
    a = arr(compose('facility', cam, pcs)) * NIGHT; c = clamp(cam)
    for i, (x, y) in enumerate(FLOOD): glow(a, x, y, 60, WARM, 0.5 * flick(t + i), c); glow(a, x, y + 300, 260, WARM, 0.12, c)
    glow(a, 1570, 180, 8, RED_L, 0.8 * (math.sin(t * 4) > 0), c)
    return a


def cctv_grade(a, t, stamp_s=None):
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    a = lum[..., None] * np.array([0.82, 1.0, 0.86], np.float32)
    a[::3] *= 0.86
    roll = int((t * 90) % H); a[roll:roll + 30] *= 1.12
    a += np.random.default_rng(int(step(t, 24) * 24)).normal(0, 9, (H, W, 1)).astype(np.float32)
    cv = img(a).convert('RGBA')
    text(cv, CAM0, 70, 60, 'CAM 04', 34, (230, 240, 230), FCB, anchor='lm')
    text(cv, CAM0, 1850, 60, 'REC', 34, (230, 60, 50), FCB, anchor='rm', alpha=float(math.sin(t * 4) > 0))
    if stamp_s: text(cv, CAM0, 1850, 1020, stamp_s, 30, (230, 240, 230), FCB, anchor='rm')
    return grade(arr(cv), t, contrast=1.12, vig=0.8, tint=(1.0, 1.0, 1.0))


def cctvv(t, cam, man=None, doors=1.0, gh=0.0):
    pcs = [P('doors', alpha=doors)]
    if man is not None: pcs.append(P('man', **man))
    if gh > 0: pcs.append(P('ghand', dx=lerp(600, 0, ease(gh))))
    a = arr(compose('cctv', cam, pcs))
    return cctv_grade(a, t, '??-??-??  02:%02d:%02d' % ((int(t) // 60) % 60, int(t) % 60))


def trayv(t, cam, gh=0.0, dim=0.0):
    pcs = [P('steel'), P('key', rot=0.4 * math.sin(t * 0.5))]
    if gh > 0: pcs.append(P('ghand', dx=lerp(500, 0, ease(gh)), dy=lerp(-300, 0, ease(gh))))
    a = arr(compose('tray', cam, pcs))
    return lightmul(a, [(900, 520, 700, 1.0 - dim)], cam, amb=0.25)


def drawerv(t, cam): return arr(compose('drawer', cam, [P('key')])) * np.array([1.05, 0.98, 0.9], np.float32)


def rulesv(t, cam, hand=None, snack=0.0, lockers=(), g=0.0):
    pcs = [P('vending'), P('snack', dy=180 * ease(snack) ** 2), P('lockers')]
    pcs += [P(f'ldoor_{i}', sx=max(0.1, 1 - 0.85 * ease(lockers[i] if i < len(lockers) else 0))) for i in range(5)]
    if hand: pcs.append(P('khand', dx=hand[0], dy=hand[1]))
    a = arr(compose('rules', cam, pcs)) * np.array([0.95, 0.97, 1.0], np.float32)
    led(a, (520, 520), g, cam, 0.7); return a


def homev(t, cam, op=0.0, fig=None):
    pcs = [P('door', sx=max(0.08, 1 - 0.9 * ease(op)))]
    if fig is not None: pcs.append(P('figure', **fig))
    a = arr(compose('home', cam, pcs)) * NIGHT
    glow(a, 1180, 280, 60, WARM, 0.5 * flick(t), clamp(cam))
    if op > 0: glow(a, 920, 600, 260, WARM, 0.25 * op, clamp(cam))
    return a


def testv(t, cam, hand=None, vol=1.0, res=True, g=0.0, table=1.0, glass=1.0):
    pcs = [P('table', alpha=table), P('volunteer', alpha=vol)]
    if hand: pcs.append(P('ghand', dx=hand[0], dy=hand[1]))
    if res: pcs += [P('res_a'), P('res_b')]
    if glass: pcs.append(P('glass', alpha=0.55 * glass))
    a = arr(compose('test', cam, pcs)) * np.array([0.97, 1.0, 1.02], np.float32)
    led(a, TPAD_LED, g, cam); led(a, (1680, 150), 0, cam, 0.6); return a


def cellv(t, cam, who='res', op=0.0, g=0.0, night=True, sway=0.0):
    pcs = [P('door', sx=max(0.08, 1 - 0.9 * ease(op))), P(who, dx=sway * math.sin(t * 2.0))]
    a = arr(compose('cell', cam, pcs))
    a = lightmul(a, [(800, 300, 600, 1.0), (1340, 400, 260, 0.5)], cam, amb=0.25) * (COOL if night else 1)
    led(a, CDOOR_LED, g, cam); return a


def facev(t, cam, name, shake=0.0):
    a = arr(compose('faces', cam, [P(name, dx=shake * math.sin(t * 37), dy=shake * math.sin(t * 29))]))
    return lightmul(a, [(960, 420, 420, 1.0)], cam, amb=0.25)


def corrv(t, cam, gs=None, res=False, rdy=0.0, rs=1.0):
    """gs(i) -> 0..1 green for door light i (0 = farthest)"""
    a = arr(compose('corridor', cam, [P('res_back', dy=rdy, s=rs, pivot=(960, 1060))] if res else []))
    a = lightmul(a, [(960, 300, 700, 0.9)], cam, amb=0.3)
    for i, xy in enumerate(CORR): led(a, xy, gs(i) if gs else 0.0, cam, 0.9, r=14)
    return a


def fistv(t, cam, which='fist', shake=0.0):
    pcs = [P('palm'), P('pkey')] if which == 'palm' else [P('fist', dx=shake * math.sin(t * 31), dy=shake * math.sin(t * 23))]
    a = arr(compose('fist', cam, pcs))
    return lightmul(a, [(960, 500, 700, 1.0)], cam, amb=0.3) * COOL


def gatev(t, cam, res=None, foot=None, tower=0.0, siren=0.0):
    pcs = [P('stencil')]
    if res is not None: pcs.append(P('res', **res))
    if foot is not None: pcs.append(P('x_foot', dx=foot[0], dy=foot[1]))
    cv = compose('gate', cam, pcs); text(cv, clamp(cam), 960, 990, 'SITE-19  BOUNDARY', 70, (200, 164, 40), FI, rot=-1.2)
    a = arr(cv) * NIGHT; c = clamp(cam)
    for i, (x, y) in enumerate(GFLOOD): glow(a, x, y, 50, WARM, 0.5 * flick(t + i * 2), c); glow(a, x, y + 300, 240, WARM, 0.14, c)
    glow(a, *TOWER_LED, 18, RED_L, (0.4 + 0.6 * tower) * (0.6 + 0.4 * (math.sin(t * 5) > 0)), c)
    if siren: a = a * (1 + 0.25 * siren * float(math.sin(t * 9) > 0) * np.array([1.0, 0.2, 0.2], np.float32))
    return a


def dots_on(a, cam, pts, k):
    for i, (x, y) in enumerate(pts):
        kk = ramp(k, i / 3, i / 3 + 0.3)
        if kk > 0: glow(a, x, y, 7, (255, 30, 20), 1.0 * kk, clamp(cam)); glow(a, x, y, 22, (255, 30, 20), 0.35 * kk, clamp(cam))
    return a


def grassv(t, cam, key=1.0, gh=0.0, guards=0.0, turn=0.0):
    up = ease(ramp(gh, 0.6, 1.0))
    pcs = [P('key', alpha=key, rot=turn, dy=-260 * up)]
    if guards: pcs.insert(0, P('guards', alpha=guards))
    if gh > 0: pcs.append(P('ghand', dy=lerp(-500, 60, ease(min(gh, 0.6) / 0.6)) - 260 * up))
    return arr(compose('grass', cam, pcs)) * np.array([0.92, 0.95, 1.0], np.float32)


def bigwords(t, t0, s, col=(236, 230, 216), size=150):
    cv = blank(); k = slam(t, t0, 0.12)
    text(cv, CAM0, 960, 540, s, size * lerp(1.3, 1.0, k), col, FI, alpha=k)
    return grade(arr(cv), t, vig=0.9, shake=5 * pulse(t, t0, t0 + 0.2))


def typed(a, t, s, t0, x=960, y=990, size=40, dur=None):
    cv = img(a).convert('RGBA'); n = int(len(s) * ramp(t, t0, t0 + (dur or 0.05 * len(s))) + 0.999)
    text(cv, CAM0, x, y, s[:n], size, (236, 230, 216), FCB); return arr(cv)


def T(w, after): return W_(w, after) - 0.05


def xstamp(a, cam, name, t, t0, x, y, s1=1.0):
    cv = img(a).convert('RGBA'); k = slam(t, t0)
    if k: put_piece(cv, 'file', name, cam, dx=x - 960, dy=y - 540, s=lerp(1.4, 1.0, k) * s1, alpha=k)
    return arr(cv)


# ================================================================ COLD OPEN (c0p1 2.5-39.5)
def A01(t, u):                                                          # black, a red LED; the key slides into the keypad; click; green
    ins = ease(ramp(t, 0.6, 1.6)); g = float(t > 1.75); cam = lerp3((960, 470, 2.2), (960, 500, 1.6), ease(u / 6.0))
    return grade(xfade(BLACK, keypadv(t, cam, ins, g), ramp(t, 0.1, 0.7)), t, vig=0.95, shake=3 * pulse(t, 1.7, 1.85))


def A02(t, u):                                                          # old locks: the padlock opens
    cam = lerp3((240, 600, 2.4), (240, 580, 2.8), ease(u / 1.7))
    return grade(locksv(t, cam, sh=ramp(t, 6.8, 7.2)), t, shake=2 * pulse(t, 6.8, 6.95))


def A03(t, u):                                                          # new locks: the card reader goes green
    cam = lerp3((600, 520, 2.4), (760, 520, 2.4), ease(u / 1.6))
    return grade(locksv(t, cam, sh=1, rd=float(t > 8.3)), t)


def A04(t, u):                                                          # steel doors: the bolt slides back
    return grade(locksv(t, (1200, 420, 2.4), sh=1, rd=1, bo=ramp(t, 9.8, 10.3)), t, shake=3 * pulse(t, 10.2, 10.35))


def A05(t, u):                                                          # digital keypads
    cam = lerp3((960, 700, 2.2), (960, 540, 2.2), ease(u / 1.3))
    return grade(keypadv(t, cam, 1.0, float(t > 11.1)), t)


def A06(t, u):                                                          # all of them: the whole row, every light green
    cam = lerp3((1200, 540, 2.0), (960, 540, 1.0), ease(u / 2.4))
    return grade(locksv(t, cam, sh=1, rd=1, bo=1, sf=ramp(t, 12.4, 13.4)), t)


def A07(t, u):                                                          # the Foundation keeps it in a locked glass case
    return grade(casev(t, lerp3((960, 560, 1.0), (960, 540, 1.45), ease(u / 3.9))), t)


def A08(t, u):                                                          # a strange thing to do: tilt down to the case's keypad lock
    cam = path(t, [(18.4, (900, 520, 1.9)), (21.0, (1200, 760, 2.6)), (23.9, (1210, 770, 3.0))])
    return grade(casev(t, cam), t)


def A09(t, u):                                                          # its file: "in any direct sense", underlined
    cam = lerp3((960, 560, 1.15), (800, 760, 2.0), ease(u / 3.5)); t0 = T('direct', 24)
    k = ease(ramp(t, t0, t0 + 1.2))
    return grade(filev(cam, [P('page'), P('underline', sx=max(0.01, k), pivot=(578, 780))]), t)


def A10(t, u):                                                          # it never says what the other kind of risk is
    return grade(filev(lerp3((800, 800, 2.0), (960, 900, 2.6), ease(u / 5.4)), [P('page'), P('underline')]), t)


def A11(t, u):                                                          # the title over the case's ghost
    bg = casev(t, (960, 540, 1.05)) * 0.22; cv = img(bg).convert('RGBA')
    stamp_on(cv, 'st_title', t, 34.6)
    return grade(xfade(arr(cv), BLACK, ramp(t, 38.9, 39.5)), t, vig=0.9, shake=7 * pulse(t, 34.6, 34.9))


def CH1(t, u): return card(t, 1, 'THE MAN WHO WALKED IN', 39.54, 43.54)


# ================================================================ CHAPTER 1 (c1p1 43.5-53.3, c1p2 54.3-76.4, c1p3 77.4-84.1)
def B01(t, u): return grade(facv(t, lerp3((960, 560, 1.5), (960, 540, 1.0), ease(u / 4.4))), t)                     # a facility at night


def B02(t, u):                                                          # it walked in: he walks to the gate, the gate slides open
    k = ease(u / 2.0)
    return grade(facv(t, (960, 640, 1.25), man=dict(s=lerp(1.4, 1.0, k), dy=lerp(60, 0, k), pivot=(960, 1000)), gate=ramp(t, 48.4, 49.6)), t)


def B03(t, u):                                                          # CCTV: he walks down the corridor toward us
    k = u / 4.4
    return cctvv(t, (960, 560, 1.15), man=dict(s=lerp(0.55, 0.8, k), pivot=(960, 1000), dy=lerp(-130, -60, k)))


def B04(t, u):                                                          # no name, no date, no place
    ts = (T('name', 54), T('date', 54), T('place', 54))
    cam = clamp(lerp3((960, 540, 1.0), (960, 560, 1.1), ease(u / 5.0))); cv = compose('file', cam, [P('unknown')])
    for i, t0 in enumerate(ts):
        k = slam(t, t0, 0.12)
        if k: text(cv, cam, 1060, 400 + i * 160, '?', 110 * lerp(1.6, 1, k), (200, 30, 30), FI, alpha=k)
    return grade(arr(cv), t, shake=3 * max(pulse(t, ts[0], ts[0] + 0.15), pulse(t, ts[1], ts[1] + 0.15), pulse(t, ts[2], ts[2] + 0.15)))


def B05(t, u):                                                          # how far he got: every door open behind him
    return cctvv(t, lerp3((960, 600, 1.0), (960, 560, 1.3), ease(u / 4.7)), man=dict(s=0.62, pivot=(960, 1000), dy=-110))


def B06(t, u):                                                          # where he found the key: zoom on his fist
    return cctvv(t, lerp3((960, 700, 1.4), (850, 760, 3.2), ease(u / 5.6)), man=dict(s=0.8, pivot=(960, 1000), dy=-60))


def B07(t, u): return grade(facev(t, lerp3((960, 470, 1.6), (960, 460, 1.9), ease(u / 2.4)), 'coat'), t)            # all we know is this


def B08(t, u):                                                          # nothing could keep him out: the door lights go green toward us
    return grade(corrv(t, lerp3((960, 560, 1.3), (960, 540, 1.0), ease(u / 5.4)), gs=lambda i: ramp(t, 72.4 + i * 0.3, 72.5 + i * 0.3)), t)


def B09(t, u):                                                          # they took the key from him: a guard's hand
    return cctvv(t, (1100, 600, 1.4), man=dict(s=0.8, pivot=(960, 1000), dy=-60), gh=ramp(t, 77.5, 78.4))


def B10(t, u):                                                          # the man disappears from the file
    return cctvv(t, lerp3((960, 600, 1.2), (960, 600, 1.0), ease(u / 2.8)), man=dict(s=0.8, pivot=(960, 1000), dy=-60, alpha=1 - ramp(t, 80.4, 82.2)))


def B11(t, u):                                                          # the key stays: on a steel tray
    return grade(xfade(trayv(t, lerp3((900, 560, 1.6), (820, 540, 1.3), ease(u / 1.7))), BLACK, ramp(t, 83.6, 84.05)), t)


def CH2(t, u): return card(t, 2, 'THE KEY', 84.05, 87.55)


# ================================================================ CHAPTER 2 (c2p1 87.6-100.4, c2p2 101.4-124.9, c2p3 125.9-151.0)
def C01(t, u): return grade(trayv(t, lerp3((700, 560, 1.4), (1100, 520, 1.6), ease(u / 2.2))), t)                  # it looks like nothing
def C02(t, u): return grade(trayv(t, lerp3((520, 520, 2.4), (1240, 560, 2.4), ease(u / 5.2))), t)                  # an ornate key, 1920s
def C03(t, u): return grade(trayv(t, lerp3((560, 520, 3.4), (560, 500, 3.8), ease(u / 1.1))), t)                   # brass
def C04(t, u): return grade(trayv(t, lerp3((1240, 620, 3.6), (1280, 600, 3.2), ease(u / 1.6))), t)                 # a little worn
def C05(t, u): return grade(drawerv(t, lerp3((960, 540, 1.0), (840, 480, 1.7), ease(u / 3.7))), t)                 # grandmother's drawer


def C06(t, u):                                                          # it opens any lock: the key travels along the row
    x = lerp(200, 1600, ease(u / 2.2))
    return grade(locksv(t, lerp3((800, 540, 1.3), (1200, 540, 1.3), ease(u / 2.2)), key=(x, 900, 0)), t)


def C07(t, u):                                                          # mechanical or digital
    cam = path(t, [(103.5, (240, 600, 2.0)), (104.6, (240, 600, 2.0)), (104.9, (720, 520, 2.0))])
    return grade(locksv(t, cam, sh=float(t > 104.2), rd=float(t > 105.2)), t)


def C08(t, u):                                                          # with relative ease
    t0 = T('relative', 105); k = ease(ramp(t, t0, t0 + 1.0))
    return grade(filev(lerp3((960, 520, 1.3), (900, 540, 1.9), ease(u / 5.0)), [P('page'), P('underline2', sx=max(0.01, k), pivot=(578, 540))]), t)


def C09(t, u):                                                          # a padlock
    return grade(locksv(t, lerp3((240, 640, 2.8), (240, 600, 2.4), ease(u / 1.4)), sh=ramp(t, 111.2, 111.5)), t, shake=2 * pulse(t, 111.2, 111.35))


def C10(t, u): return grade(locksv(t, (1680, 560, 2.0), sh=1, sf=ramp(t, 112.4, 113.6)), t)                        # a safe


def C11(t, u):                                                          # a keypad with no keyhole at all
    return grade(keypadv(t, lerp3((960, 420, 2.4), (960, 520, 1.8), ease(u / 3.3)), ins=ramp(t, 114.4, 115.6), g=float(t > 115.8)), t)


def C12(t, u):                                                          # nobody knows why
    cv = compose('file', lerp3((960, 540, 1.1), (960, 540, 1.0), ease(u / 2.2)), [P('page')]); stamp_on(cv, 'st_origin', t, 117.9, pivot=(960, 640))
    return grade(arr(cv), t, shake=5 * pulse(t, 117.9, 118.15))


def C13(t, u):                                                          # the origin has yet to be determined (typed)
    a = filev(lerp3((900, 600, 1.8), (960, 640, 2.2), ease(u / 6.5)), [P('page')]) * 0.45
    return grade(typed(a, t, 'THE ORIGIN OF THIS ABILITY HAS YET TO BE DETERMINED.', 121.5, y=540, size=44, dur=3.0), t)


def C14(t, u):                                                          # so the Foundation did what it always does: the key lowered in
    return grade(casev(t, lerp3((960, 500, 1.6), (960, 540, 1.2), ease(u / 3.6)), lid=1 - ramp(t, 128.0, 129.2), kdy=lerp(-260, 0, ease(ramp(t, 126.0, 127.8)))), t)


def C15(t, u): return grade(casev(t, lerp3((1200, 700, 2.2), (1100, 640, 1.6), ease(u / 3.7))), t, shake=2 * pulse(t, 129.5, 129.7))   # in a box


def C16(t, u):                                                          # Level 4 approval
    cv = compose('file', (960, 540, 1.05), [P('folder'), P('folder_logo')]); stamp_on(cv, 'st_l4', t, 136.0, pivot=(960, 660))
    return grade(arr(cv), t, shake=5 * pulse(t, 136.0, 136.25))


def C17(t, u):                                                          # and the class on the file is Safe
    t0 = T('safe', 139)
    cv = compose('file', lerp3((960, 540, 1.0), (960, 600, 1.25), ease(u / 4.5)), [P('folder'), P('folder_logo')]); stamp_on(cv, 'st_safe', t, t0, pivot=(960, 700))
    return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.25))


def C18(t, u): return grade(casev(t, lerp3((960, 540, 1.0), (900, 540, 1.3), ease(u / 4.2)), dim=0.25), t)         # leave it alone


def C19(t, u):                                                          # it does not mean it is harmless
    return grade(xfade(casev(t, lerp3((800, 580, 1.8), (720, 590, 3.0), ease(u / 2.7)), dim=0.35), BLACK, ramp(t, 150.4, 151.04)), t)


def CH3(t, u): return card(t, 3, 'THE RULES', 151.04, 154.54)


# ================================================================ CHAPTER 3 (c3p1 154.5-187.7, c3p2 188.7-208.7, c3p3 209.7-232.4)
def memo(cam, hl=None, k=1.0):
    pcs = [P('cork'), P('memo')]
    if hl is not None: pcs.append(P(f'hl_{hl}', alpha=0.35 * k))
    return filev(cam, pcs)


def D01(t, u): return grade(memo(lerp3((960, 540, 1.4), (960, 540, 1.0), ease(u / 3.8))), t)                       # a list of rules
def D02(t, u): return grade(memo(lerp3((900, 320, 1.6), (960, 400, 2.0), ease(u / 2.8))), t)                       # the strangest part


def D03(t, u):                                                          # a lost security pass
    if u < 4.0: return grade(memo(lerp3((900, 400, 2.0), (960, 400, 2.2), ease(u / 4)), 0, ramp(t, 161.4, 162.2)), t)
    return grade(filev(lerp3((960, 520, 1.3), (960, 520, 1.6), ease((u - 4) / 4.5)), [P('pass')]), t)


def D04(t, u): return grade(memo(lerp3((960, 420, 2.0), (960, 460, 2.2), ease(u / 4.8)), 0, 1), t)                 # a Level 4 watching


def D05(t, u):                                                          # not for vending machines
    cam = lerp3((480, 560, 1.6), (480, 560, 1.8), ease(u / 4.2))
    return grade(xstamp(rulesv(t, cam), cam, 'x_cross0', t, 175.6, 480, 560, 0.9), t, shake=4 * pulse(t, 175.6, 175.8))


def D06(t, u):                                                          # not for lockers
    cam = lerp3((1260, 560, 1.4), (1300, 560, 1.6), ease(u / 2.9))
    return grade(xstamp(rulesv(t, cam), cam, 'x_cross1', t, 179.6, 1300, 560), t, shake=4 * pulse(t, 179.6, 179.8))


def D07(t, u):                                                          # not as anyone's spare home key
    cam = lerp3((920, 600, 1.2), (920, 600, 1.4), ease(u / 7.1)); t0 = T('spare', 181) + 0.6
    return grade(xstamp(homev(t, cam), cam, 'x_cross2', t, t0, 920, 600), t, shake=4 * pulse(t, t0, t0 + 0.2))


def D08(t, u): return grade(memo(lerp3((960, 540, 1.0), (960, 560, 1.25), ease(u / 4.0))), t)                       # written for a reason
def D09(t, u): return grade(memo(lerp3((960, 560, 1.5), (960, 560, 1.2), ease(u / 3.6)), 1, 0.5 + 0.5 * math.sin(t * 3)), t)   # somebody did it first


def D10(t, u):                                                          # a snack out of a stuck machine
    h = (lerp(-500, 0, ease(ramp(t, 197.0, 198.4))), 0)
    return grade(rulesv(t, lerp3((520, 560, 1.4), (480, 640, 1.8), ease(u / 7.1)), hand=h, snack=ramp(t, 200.6, 201.4), g=float(t > 199.2)), t, shake=2 * pulse(t, 199.2, 199.35))


def D11(t, u):                                                          # lockers that were not theirs
    lk = [ramp(t, 203.8 + i * 0.35, 204.3 + i * 0.35) for i in range(5)]
    return grade(rulesv(t, lerp3((1100, 560, 1.4), (1500, 560, 1.4), ease(u / 3.0)), lockers=lk), t)


def D12(t, u):                                                          # and somebody took it home
    return grade(homev(t, lerp3((900, 640, 1.0), (920, 600, 1.35), ease(u / 3.3)), op=ramp(t, 207.6, 209.0), fig=dict(dx=lerp(-60, 0, ease(u / 1.5)))), t)


def D13(t, u): return grade(memo(lerp3((960, 820, 2.0), (960, 840, 2.4), ease(u / 5.2)), 4, ramp(t, 210.5, 211.2)), t)  # the last rule


def D14(t, u):                                                          # removal = termination
    t0 = T('termination', 214); cam = (960, 600, 1.15)
    cv = compose('file', cam, [P('cork'), P('memo')]); stamp_on(cv, 'st_term', t, t0, cam=clamp(cam), pivot=(960, 800))
    return grade(arr(cv), t, shake=7 * pulse(t, t0, t0 + 0.3))


def D15(t, u): return bigwords(t, 223.0, 'NOT A WARNING.')
def D16(t, u): return bigwords(t, 224.5, 'NOT A WRITE-UP.')
def D17(t, u): return bigwords(t, 226.6, 'TERMINATION.', col=(220, 40, 36), size=190)


def D18(t, u):                                                          # for a Safe object
    cv = compose('file', lerp3((960, 600, 1.2), (960, 680, 1.5), ease(u / 2.9)), [P('folder'), P('folder_logo')]); stamp_on(cv, 'st_safe', t, 228.4, pivot=(960, 700))
    return grade(arr(cv), t)


def D19(t, u): return grade(xfade(trayv(t, lerp3((760, 520, 1.6), (700, 520, 2.4), ease(u / 1.07))), BLACK, ramp(t, 231.9, 232.37)), t)   # for a key


def CH4(t, u): return card(t, 4, "THE LOCKS YOU CAN'T SEE", 232.37, 235.87)


# ================================================================ CHAPTER 4 (c4p1 235.9-251.6, c4p2 252.6-260.3, c4p3 261.3-279.5, c4p4 280.5-299.0)
def E01(t, u): return grade(testv(t, lerp3((960, 560, 1.3), (960, 540, 1.0), ease(u / 5.8)), vol=0), t)            # the tests
def E02(t, u): return grade(filev(lerp3((960, 540, 1.0), (960, 480, 1.3), ease(u / 2.0)), [P('appendix')]), t)      # Appendix A
def E03(t, u): return grade(testv(t, lerp3((560, 760, 2.4), (1340, 760, 2.4), ease(u / 3.5)), vol=0, res=False, glass=0), t)   # hiding locks
def E04(t, u): return grade(testv(t, lerp3((980, 760, 2.6), (1000, 785, 6.0), ease(u / 5.3)), vol=0, res=False, glass=0), t)   # the clock's keyhole
def E05(t, u): return grade(testv(t, lerp3((1000, 600, 1.15), (1080, 560, 1.4), ease(u / 3.9))), t)                # volunteers who did not know


def E06(t, u):                                                          # about half the time, the key failed
    t0 = T('half', 256); k = ease(ramp(t, t0, t0 + 0.8))
    return grade(filev((960, 560, 1.15), [P('appendix'), P('half', alpha=k, s=lerp(0.6, 1.0, k), pivot=(960, 600))]), t)


def E07(t, u):                                                          # stopped by a painting: the key at the painting; nothing
    k = ease(ramp(t, 261.6, 263.2)); hx, hy = HIDDEN[0] - KTIP[0] - 120, HIDDEN[1] - KTIP[1]
    return grade(testv(t, lerp3((760, 420, 1.6), (760, 420, 1.8), ease(u / 5.1)), hand=(lerp(-500, hx, k), hy), vol=0, res=False, glass=0.3), t)


def E08(t, u): return grade(testv(t, lerp3((740, 380, 1.6), (820, 420, 2.6), ease(u / 2.1)), vol=0, res=False, glass=0.2), t)  # think about it


def E09(t, u):                                                          # the key still touches it
    k = ease(ramp(t, 268.8, 270.4)); hx, hy = HIDDEN[0] - KTIP[0], HIDDEN[1] - KTIP[1]
    return grade(testv(t, lerp3((900, 500, 4.0), (930, 500, 5.0), ease(u / 4.2)), hand=(lerp(hx - 160, hx, k), hy), vol=0, res=False, glass=0), t)


def E10(t, u):                                                          # the metal is right there
    hx, hy = HIDDEN[0] - KTIP[0], HIDDEN[1] - KTIP[1]
    return grade(testv(t, lerp3((936, 500, 7.0), (936, 500, 8.0), ease(u / 2.5)), hand=(hx + 1.5 * math.sin(t * 12), hy), vol=0, res=False, glass=0), t)


def E11(t, u): return grade(facev(t, lerp3((960, 480, 1.5), (960, 470, 1.8), ease(u / 5.3)), 'vol'), t)            # not knowing


def E12(t, u):                                                          # it isn't reading the lock: the keypad goes green
    k = ease(ramp(t, 280.7, 281.9)); hx, hy = TPAD_LED[0] - KTIP[0] - 20, TPAD_LED[1] + 50 - KTIP[1]
    return grade(testv(t, lerp3((1300, 520, 2.0), (1380, 500, 2.4), ease(u / 2.2)), hand=(lerp(hx - 400, hx, k), hy), vol=0, res=False, glass=0, g=float(t > 282.0)), t,
                 shake=2 * pulse(t, 282.0, 282.15))


def E13(t, u): return grade(trayv(t, lerp3((560, 520, 2.4), (560, 520, 7.0), ease(u / 3.5)), dim=0.3), t)          # it's reading you


def E14(t, u):                                                          # one word: sentient (tentatively)
    t0, t1 = T('sentient', 286), T('tentatively', 286)
    cv = compose('file', lerp3((960, 540, 1.0), (960, 560, 1.12), ease(u / 6.7)), [P('page')])
    stamp_on(cv, 'st_sent', t, t0, pivot=(960, 600)); stamp_on(cv, 'st_tent', t, t1, pivot=(1200, 780))
    return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.25))


def E15(t, u): return grade(testv(t, lerp3((960, 600, 1.0), (960, 640, 1.2), ease(u / 3.9))), t)                   # still running


def E16(t, u):                                                          # and the file ends there
    a = filev(lerp3((960, 540, 1.2), (960, 540, 1.0), ease(u / 2.3)), [P('folder'), P('folder_logo')])
    return grade(xfade(a, BLACK, ramp(t, 298.4, 299.03)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 299.03, 302.53)


# ================================================================ CHAPTER 5 (c5p1 302.5-324.9, c5p2 325.9-336.8, c5p3 337.8-356.0)
def F01(t, u):                                                          # this is not in the file: the page goes blank, the stamp
    cv = compose('file', (960, 540, 1.05), [P('blank'), P('page', alpha=1 - ramp(t, 302.8, 304.3))]); stamp_on(cv, 'st_notfile', t, 304.6, pivot=(960, 600))
    return grade(arr(cv), t, shake=6 * pulse(t, 304.6, 304.85))


def F02(t, u): return grade(filev(lerp3((960, 560, 1.4), (800, 770, 2.2), ease(u / 4.7)), [P('page'), P('underline')]), t)   # the risk unnamed
def F03(t, u): return grade(trayv(t, lerp3((620, 540, 2.0), (580, 520, 2.6), ease(u / 3.8)), dim=0.5), t, vig=0.95)          # knows what you think


def F04(t, u):                                                          # that opens whatever you think of: the lights go green toward us
    return grade(corrv(t, lerp3((960, 540, 1.0), (960, 520, 1.4), ease(u / 3.7)), gs=lambda i: ramp(t, 315.0 + i * 0.18, 315.1 + i * 0.18)), t)


def F05(t, u): return cctvv(t, lerp3((960, 600, 1.0), (960, 580, 1.2), ease(u / 2.6)), man=dict(s=0.7, pivot=(960, 1000), dy=-80))   # remember him
def F06(t, u): return grade(facev(t, lerp3((960, 480, 1.4), (960, 470, 1.7), ease(u / 5.0)), 'coat'), t)           # not a spy, or a thief
def F07(t, u): return cctvv(t, lerp3((880, 760, 2.4), (860, 770, 3.4), ease(u / 2.8)), man=dict(s=0.8, pivot=(960, 1000), dy=-60))    # why was he there


def F08(t, u):                                                          # maybe he wanted to get in
    k = ease(u / 2.2)
    return grade(facv(t, (960, 620, 1.2), man=dict(s=lerp(1.2, 0.9, k), dy=lerp(40, -20, k), pivot=(960, 1000)), gate=1.0), t)


def F09(t, u):                                                          # something in his hand wanted to see: doors open behind him
    return cctvv(t, lerp3((960, 560, 1.0), (960, 560, 1.25), ease(u / 6.9)), man=dict(s=0.66, pivot=(960, 1000), dy=-100), doors=ramp(t, 332.0, 334.0))


def F10(t, u): return grade(casev(t, lerp3((960, 560, 1.6), (960, 540, 1.0), ease(u / 4.0))), t)                   # a locked case, a locked room
def F11(t, u): return grade(corrv(t, lerp3((960, 520, 1.2), (960, 560, 1.0), ease(u / 3.9))), t)                   # a site full of locked doors
def F12(t, u): return grade(casev(t, lerp3((960, 540, 1.0), (960, 520, 1.2), ease(u / 3.9)), dim=0.3), t)          # that is a prison


def F13(t, u):                                                          # a building full of things to open
    g = 0.0 if t < 353.4 else 0.5 * float(math.sin(t * 40) > 0.4) * (1 - ramp(t, 353.4, 354.4))
    a = casev(t, lerp3((1100, 680, 1.8), (1210, 760, 3.2), ease(u / 5.5)), g=g, dim=0.2)
    return grade(xfade(a, BLACK, ramp(t, 355.4, 356.03)), t)


def CH6(t, u): return card(t, 6, "DON'T THINK OF A LOCK", 356.03, 359.53)


# ================================================================ CHAPTER 6 (c6p1 359.5-369.3 ... c6p7 408.3-412.9)
def G01(t, u): return grade(cellv(t, lerp3((960, 560, 1.0), (900, 560, 1.15), ease(u / 2.0)), who='res_open'), t)  # a new test
def G02(t, u): return grade(cellv(t, lerp3((800, 500, 1.5), (780, 480, 1.7), ease(u / 2.5)), who='res_open'), t)    # the simplest one yet
def G03(t, u): return grade(fistv(t, lerp3((900, 560, 1.0), (880, 560, 1.25), ease(u / 1.5)), 'palm'), t)          # hold the key


def G04(t, u):                                                          # close your eyes
    return grade(facev(t, lerp3((960, 480, 1.6), (960, 480, 1.75), ease(u / 1.8)), 'res_open' if t < 366.3 else 'res_shut'), t)


def G05(t, u): return grade(facev(t, lerp3((960, 480, 1.75), (960, 470, 2.2), ease(u / 2.9)), 'res_shut'), t)     # don't think of a lock
def G06(t, u): return bigwords(t, 370.3, 'TRY IT NOW.')
def G07(t, u): return bigwords(t, 372.0, "DON'T THINK OF A LOCK.", size=120)


def G08(t, u):                                                          # you just did: a padlock clicks open in the dark
    a = locksv(t, (240, 600, 2.4), sh=ramp(t, 375.5, 375.8), amb=0.08)
    return grade(xfade(BLACK, a, ramp(t, 374.9, 375.3)), t, vig=0.95, shake=3 * pulse(t, 375.5, 375.65))


def G09(t, u): return grade(facev(t, lerp3((960, 470, 2.0), (960, 470, 2.3), ease(u / 1.8)), 'res_shut', shake=1.0 * (t > 378.4)), t)   # so did she


def G10(t, u):                                                          # the door behind her: green, it swings open
    return grade(cellv(t, lerp3((1000, 520, 1.3), (1100, 520, 1.5), ease(u / 2.2)), op=ramp(t, 380.0, 381.0), g=float(t > 379.6)), t, shake=2 * pulse(t, 379.6, 379.75))


def G11(t, u): return grade(cellv(t, lerp3((1000, 560, 1.0), (960, 560, 1.1), ease(u / 2.4)), op=1, g=1), t)       # just for a second


def G12(t, u):                                                          # then the next door opened; and the next
    return grade(corrv(t, lerp3((960, 520, 1.6), (960, 540, 1.1), ease(u / 3.8)), gs=lambda i: ramp(t, 384.0 + i * 0.22, 384.1 + i * 0.22)), t)


def G13(t, u):                                                          # every door between her and the outside
    k = u / 3.9
    return grade(corrv(t, lerp3((960, 560, 1.0), (960, 480, 1.4), ease(k)), gs=lambda i: 1.0, res=True, rdy=lerp(0, -120, k), rs=lerp(1.0, 0.8, k)), t)


def G14(t, u): return grade(fistv(t, lerp3((960, 700, 1.0), (960, 700, 1.2), ease(u / 1.7)), shake=3.0), t)        # she tried to drop it
def G15(t, u): return grade(fistv(t, lerp3((900, 640, 1.8), (880, 620, 2.4), ease(u / 2.5)), shake=4.0), t, shake=1.5)   # her hand would not open


def G16(t, u):                                                          # she knew the rule: the gate at night, she walks toward it
    k = u / 2.5
    return grade(gatev(t, lerp3((960, 560, 1.0), (960, 600, 1.1), ease(k)), res=dict(s=lerp(0.6, 0.75, k), pivot=(960, 1040), dy=lerp(-200, -170, k))), t)


def G17(t, u): return grade(gatev(t, lerp3((700, 960, 2.4), (1200, 960, 2.4), ease(u / 3.6))), t)                  # SITE-19 BOUNDARY
def G18(t, u): return grade(gatev(t, lerp3((1600, 220, 2.6), (1600, 180, 3.4), ease(u / 3.6)), tower=1.0), t)      # the tower's red light


def G19(t, u):                                                          # her foot crosses the line; a siren
    k = ease(ramp(t, 405.6, 407.0))
    return grade(gatev(t, (960, 880, 1.8), foot=(lerp(-60, 40, k), lerp(-200, 0, k)), siren=ramp(t, 407.0, 407.3)), t, shake=2 * float(t > 407.0))


DOTS = [(940, 760), (980, 700), (958, 650)]


def G20(t, u):                                                          # three red dots climb her coverall
    cam = lerp3((960, 640, 1.8), (960, 560, 2.4), ease(u / 2.4))
    return grade(dots_on(gatev(t, cam, res=dict(s=1.0), siren=1.0), cam, DOTS, ramp(t, 408.6, 410.4)), t)


def G21(t, u):                                                          # walking her out: her face; black; one shot
    cam = lerp3((960, 450, 3.0), (960, 440, 3.6), ease(u / 1.6))
    a = dots_on(gatev(t, cam, res=dict(s=1.0), siren=1.0), cam, DOTS, 1.0)
    return grade(a if t < 412.75 else BLACK.copy(), t, shake=8 * pulse(t, 412.75, 412.95))


def CH7(t, u): return card(t, 7, 'STILL SAFE', 413.6, 416.39)


# ================================================================ CHAPTER 7 (c7p1 416.4-433.0, c7p2 434.0-446.0)
def H01(t, u): return grade(grassv(t, lerp3((960, 600, 1.0), (880, 700, 1.6), ease(u / 4.9)), turn=6 * math.sin(t * 0.6)), t)   # in the grass
def H02(t, u): return grade(grassv(t, lerp3((900, 640, 1.5), (900, 600, 1.4), ease(u / 2.1)), gh=ramp(t, 421.4, 423.4)), t)    # picked it up
def H03(t, u): return grade(grassv(t, lerp3((960, 640, 1.0), (960, 600, 1.15), ease(u / 4.3)), key=0, guards=1.0), t)          # a Level 4 watching


def H04(t, u):                                                          # back inside, through every door: the lights go red
    n = len(CORR)
    return grade(corrv(t, lerp3((960, 540, 1.0), (960, 520, 1.3), ease(u / 2.8)), gs=lambda i: 1 - ramp(t, 428.0 + (n - i) * 0.15, 428.1 + (n - i) * 0.15)), t)


def H05(t, u):                                                          # and put it in its case
    return grade(casev(t, lerp3((960, 520, 1.4), (960, 540, 1.15), ease(u / 3.0)), lid=1 - ramp(t, 431.8, 432.8), kdy=lerp(-220, 0, ease(ramp(t, 430.6, 431.7)))), t)


def H06(t, u): return grade(filev(lerp3((960, 540, 1.0), (960, 560, 1.1), ease(u / 2.3)), [P('folder'), P('folder_logo')]), t)   # not changed


def H07(t, u):                                                          # the class is still Safe
    t0 = T('still', 436) + 0.4
    cv = compose('file', (960, 600, 1.2), [P('folder'), P('folder_logo')]); stamp_on(cv, 'st_safe', t, t0, pivot=(960, 700))
    return grade(arr(cv), t, shake=4 * pulse(t, t0, t0 + 0.2))


def H08(t, u): return grade(casev(t, lerp3((960, 540, 1.0), (900, 560, 1.2), ease(u / 3.0))), t)                   # it did not hurt anyone
def H09(t, u): return grade(corrv(t, lerp3((960, 540, 1.2), (960, 540, 1.0), ease(u / 1.8))), t)                   # not directly


def H10(t, u):                                                          # it only opened doors: the case keypad, red, a click, a flicker of green
    g = 0.0 if t < 446.6 else float(math.sin(t * 30) > 0.2) * (1 - ramp(t, 447.4, 448.6))
    a = casev(t, lerp3((1150, 720, 2.2), (1210, 760, 3.6), ease(u / 5.7)), g=g, dim=0.25)
    return grade(xfade(a, BLACK, ramp(t, 448.8, 449.4)), t)


# ================================================================ END (c8p1 449.5-466.3)
def I01(t, u): return grade(xfade(BLACK, testv(t, lerp3((960, 540, 1.0), (760, 420, 1.4), ease(u / 5.6)), vol=0, res=False), ramp(t, 449.4, 450.2)), t)   # the empty cell
def I02(t, u): return grade(testv(t, lerp3((900, 460, 2.4), (938, 500, 7.0), ease(u / 6.3)), vol=0, res=False, glass=0), t)    # the hidden keyhole


def I03(t, u):                                                          # keep your mind empty
    return grade(xfade(casev(t, lerp3((960, 540, 1.1), (800, 580, 1.8), ease(u / 5.0)), dim=0.45), BLACK, ramp(t, 465.6, 466.6)), t, vig=0.95)


def BLK(t, u): return grade(BLACK.copy(), t)


RULE_T = 467.6


def RULE(t, u):                                                         # RULE 005
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 005', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER THINK OF A LOCK.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (6.0, 'A02'), (7.7, 'A03'), (9.3, 'A04'), (10.7, 'A05'), (12.0, 'A06'), (14.5, 'A07'), (18.4, 'A08'), (23.9, 'A09'), (29.0, 'A10'),
         (34.4, 'A11'), (39.54, 'CH1'),
         (43.54, 'B01'), (47.9, 'B02'), (49.9, 'B03'), (54.2, 'B04'), (59.2, 'B05'), (63.9, 'B06'), (69.5, 'B07'), (71.9, 'B08'), (77.3, 'B09'), (79.6, 'B10'),
         (82.4, 'B11'), (84.05, 'CH2'),
         (87.55, 'C01'), (89.7, 'C02'), (94.9, 'C03'), (96.0, 'C04'), (97.6, 'C05'), (101.3, 'C06'), (103.5, 'C07'), (105.7, 'C08'), (110.7, 'C09'), (112.1, 'C10'),
         (113.8, 'C11'), (117.1, 'C12'), (119.3, 'C13'), (125.8, 'C14'), (129.4, 'C15'), (133.1, 'C16'), (139.6, 'C17'), (144.1, 'C18'), (148.3, 'C19'), (151.04, 'CH3'),
         (154.54, 'D01'), (158.3, 'D02'), (161.1, 'D03'), (169.6, 'D04'), (174.4, 'D05'), (178.6, 'D06'), (181.5, 'D07'), (188.6, 'D08'), (192.6, 'D09'), (196.2, 'D10'),
         (203.3, 'D11'), (206.3, 'D12'), (209.6, 'D13'), (214.8, 'D14'), (222.9, 'D15'), (224.4, 'D16'), (226.5, 'D17'), (228.4, 'D18'), (231.3, 'D19'), (232.37, 'CH4'),
         (235.87, 'E01'), (241.7, 'E02'), (243.7, 'E03'), (247.2, 'E04'), (252.5, 'E05'), (256.4, 'E06'), (261.2, 'E07'), (266.3, 'E08'), (268.4, 'E09'), (272.6, 'E10'),
         (275.1, 'E11'), (280.4, 'E12'), (282.6, 'E13'), (286.1, 'E14'), (292.8, 'E15'), (296.7, 'E16'), (299.03, 'CH5'),
         (302.53, 'F01'), (306.0, 'F02'), (310.7, 'F03'), (314.5, 'F04'), (318.2, 'F05'), (320.8, 'F06'), (325.8, 'F07'), (328.6, 'F08'), (330.8, 'F09'), (337.7, 'F10'),
         (341.8, 'F11'), (345.7, 'F12'), (349.6, 'F13'), (356.03, 'CH6'),
         (359.53, 'G01'), (361.5, 'G02'), (364.0, 'G03'), (365.5, 'G04'), (367.3, 'G05'), (370.2, 'G06'), (371.9, 'G07'), (374.9, 'G08'), (377.2, 'G09'), (379.0, 'G10'),
         (381.2, 'G11'), (383.6, 'G12'), (387.4, 'G13'), (391.3, 'G14'), (393.0, 'G15'), (395.5, 'G16'), (398.0, 'G17'), (401.6, 'G18'), (405.2, 'G19'), (408.2, 'G20'),
         (410.6, 'G21'), (413.6, 'CH7'),
         (416.39, 'H01'), (421.3, 'H02'), (423.4, 'H03'), (427.7, 'H04'), (430.5, 'H05'), (433.9, 'H06'), (436.2, 'H07'), (438.9, 'H08'), (441.9, 'H09'), (443.7, 'H10'),
         (449.45, 'I01'), (455.0, 'I02'), (461.3, 'I03'), (466.6, 'BLK'), (467.0, 'RULE')]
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
