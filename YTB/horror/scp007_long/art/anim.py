"""The paper animator for SCP-007 THE ABDOMINAL PLANET (long-form, 16:9, 1920x1080). Pieces from sets.py; the planet painted live
by planet/art/planet.py. Engine from episodes 2 to 6. Shots follow ../shotlist.txt; times come from the narration.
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





# ---------------------------------------------------------------- shared helpers for SCP-007
sys.path.insert(0, os.path.join(HERE, '..', '..', 'planet', 'art'))
import planet as PL
FCH, FLU, FH = 'C:/Windows/Fonts/CHILLER.TTF', 'C:/Windows/Fonts/lucon.ttf', 'C:/Windows/Fonts/segoepr.ttf'
AIR = (120, 180, 255); WARM = (255, 220, 160); SCREEN_G = (90, 255, 140)
COOL = np.array([0.86, 0.92, 1.0], np.float32); NIGHT = np.array([0.6, 0.66, 0.85], np.float32)
RM_H, RM_R = (960, 330 + 440 * 0.55), 150 * 0.55          # the hollow in the room set
PT_H, PT_R = (960, 250 + 440), 150                       # in the portrait set
SC_H, SC_R = (1100, 120 + 440), 150                      # in the scope set
PHOTO_H, PHOTO_R = (1250, 225 + 440 * 0.2), 150 * 0.2  # inside the file photo
SCALE_X, SCALE_Y = (720, 960, 1200), 470
MON = [(150 + c * 280, 120 + rw * 210) for rw in range(3) for c in range(6)]; MON_W, MON_H = 250, 180
SCREEN = (660, 210, 1260, 610)


def T(w, after): return W_(w, after) - 0.05


# the planet's story over the whole episode: their lights come on, the war burns half of it, the survivors signal
T_LIGHT = W_('electric', 359); T_DARK = W_('half', 369); T_SIGNAL = 398.1


def story(t):
    return dict(lights=ease(ramp(t, T_LIGHT - 2.2, T_LIGHT + 0.4)), burn=ease(ramp(t, T_DARK - 0.4, T_DARK + 3.0)), signal=ramp(t, T_SIGNAL, T_SIGNAL + 1.0),
                day=lerp(1.0, 0.72, ramp(t, T_LIGHT - 2.2, T_LIGHT)))


def globe(x, y, r, t, rot=None, spin=0.12, alpha=1.0, halo=0.22, **kw):
    """a piece that paints the planet at world (x, y), radius r, through the camera (goes into compose's piece list)"""
    st_ = story(t); st_.update(kw)
    def fn(cv, cam):
        c = clamp(cam) if cam[2] >= 1 else cam; sx, sy = to_screen(x, y, c); d = max(8, int(r * 2 * c[2]))
        if d > 2600 or sx + d < 0 or sx - d > W or sy + d < 0 or sy - d > H: return
        im = Image.fromarray(PL.planet_img(d, (t * spin if rot is None else rot), t, **st_), 'RGBA')
        if alpha < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
        cv.alpha_composite(im, (int(round(sx - d / 2)), int(round(sy - d / 2))))
    return dict(fn=fn, alpha=alpha)


def haloglow(a, x, y, r, cam, k=0.22): glow(a, x, y, r * 1.25, AIR, k, clamp(cam))


def spacev(t, cam, r=330, x=960, y=540, spin=0.12, rot=None, **kw):
    a = arr(compose('space', cam, [globe(x, y, r, t, rot=rot, spin=spin, **kw)], free=True)); haloglow(a, x, y, r, cam if cam[2] >= 1 else (960, 540, 1.0), 0.18)
    return a


def roomv(t, cam, arms='arms', doc=False, shelf=3, queen=0.0, apple=False, look=None, dim=0.0, planet=1.0, **kw):
    pcs = [P(n, alpha=float(shelf > i)) for i, n in enumerate(('books', 'record', 'plant'))]
    pcs += [P('man', dy=2 * math.sin(t * 0.9)), globe(RM_H[0], RM_H[1] + 2 * math.sin(t * 0.9), RM_R * 0.9, t, alpha=planet, **kw),
            P(arms, dy=2 * math.sin(t * 0.9), rot=(6 * math.sin(t * 5) if arms == 'arms_wave' else 0)), P('table'),
            P('queen', dx=lerp(0, -70, ease(queen)), dy=-30 * math.sin(math.pi * ease(queen)))]
    if apple: pcs.append(P('apple'))
    if doc: pcs.append(P('doctor', dy=2 * math.sin(t * 0.7)))
    a = arr(compose('room', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(480, 360, 520, 1.0), (960, 500, 700, 0.6)], cam, amb=0.35) * (1 - 0.5 * dim)
    glow(a, 480, 360, 60, WARM, 0.5, c); glow(a, RM_H[0], RM_H[1], RM_R * 1.3, AIR, 0.18 * planet, c)
    return a


def hallv(t, cam, door=0.0, guards=1.0, step=0.0):
    pcs = [P('door', sx=max(0.05, 1 - 0.9 * ease(door)), pivot=(870, 675)),
           P('guard_l', alpha=guards, dx=lerp(0, 120, ease(step))), P('guard_r', alpha=guards, dx=lerp(0, -120, ease(step)))]
    a = arr(compose('hall', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 300, 700, 0.9), (960, 900, 600, 0.4)], cam, amb=0.25) * COOL
    glow(a, 960, 420, 18, (255, 60, 40), 0.8 * flick(t), c); return a


def flick(t, f=9.0): return 0.85 + 0.15 * (math.sin(t * f) * math.sin(t * f * 0.37) > -0.3)


def portv(t, cam, arms='arms', flap=0.0, line=0.0, labels=1.0, gap=0.0, **kw):
    pcs = [P('labels', alpha=labels), P('line176', sx=max(0.01, ease(line)), pivot=(300, 84), alpha=float(line > 0)), P('man', dy=2 * math.sin(t * 0.8)),
           globe(PT_H[0], PT_H[1] + 2 * math.sin(t * 0.8), PT_R * 0.9, t, **kw), P(arms, dy=2 * math.sin(t * 0.8))]
    if flap < 1: pcs.append(P('flap', dy=lerp(0, 700, ease(flap)) + 2 * math.sin(t * 0.8), rot=lerp(0, 8, ease(flap)), alpha=1 - ramp(flap, 0.5, 0.9)))
    a = arr(compose('portrait', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(960, 400, 800, 1.0)], cam, amb=0.45)
    if flap > 0.3: glow(a, PT_H[0], PT_H[1], PT_R * 1.2, AIR, 0.2, c)
    if gap: ring(a, PT_H, PT_R * 0.97, c, gap * (0.6 + 0.4 * math.sin(t * 4)))
    return a


def ring(a, xy, r, cam, k):
    """a thin glowing ring: the gap between the planet and his body"""
    sx, sy = to_screen(xy[0], xy[1], cam); rr = r * cam[2]
    x0, x1, y0, y1 = int(max(0, sx - rr - 30)), int(min(W, sx + rr + 30)), int(max(0, sy - rr - 30)), int(min(H, sy + rr + 30))
    if x1 <= x0 or y1 <= y0: return
    d = np.abs(np.hypot(XX[y0:y1, x0:x1] - sx, YY[y0:y1, x0:x1] - sy) - rr); g = np.exp(-d * d / (2 * (2.5 + 0.004 * rr) ** 2)) * k
    a[y0:y1, x0:x1] = 255 - (255 - a[y0:y1, x0:x1]) * (1 - g[..., None] * np.array((200, 230, 255), np.float32) / 255)


def scopev(t, cam, hand=1.0, turn=0.0, **kw):
    pcs = [P('man', dy=1.5 * math.sin(t * 0.8)), globe(SC_H[0], SC_H[1] + 1.5 * math.sin(t * 0.8), SC_R * 0.9, t, **kw), P('scope'),
           P('glove', alpha=hand, rot=6 * math.sin(turn * 6), pivot=(340, 550))]
    a = arr(compose('scope', cam, pcs)); c = clamp(cam)
    a = lightmul(a, [(900, 300, 800, 1.0)], cam, amb=0.4)
    glow(a, SC_H[0], SC_H[1], SC_R * 1.3, AIR, 0.22, c); glow(a, SC_H[0] - 40, SC_H[1] - SC_R - 40, 30, (160, 200, 255), 0.6, c)
    return a


def eyepiece(a, t, r=470):
    d = np.hypot(XX - 960, YY - 540); m = np.clip((r - d) / 30, 0, 1) * (1 - 0.35 * np.clip((d - r * 0.6) / (r * 0.4), 0, 1))
    return a * m[..., None]


def viewv(t, cam, names, alpha=None, dx=0.0):
    pcs = [P(n, alpha=(alpha[i] if alpha else 1.0), dx=dx) for i, n in enumerate(names)]
    a = arr(compose('views', cam, pcs, plate=False, bg=(0, 0, 0)))
    return eyepiece(a, t)


def filev(cam, pcs): return arr(compose('file', cam, pcs))


def photo_globe(t): return globe(PHOTO_H[0], PHOTO_H[1], PHOTO_R * 0.9, t)


def pagev(t, cam, lit=(0, 0, 0), ring_k=0.0, hl=None, hk=1.0, extra=()):
    pcs = [P('page'), photo_globe(t)] + [P('on_' + n, alpha=lit[i]) for i, n in enumerate(('safe', 'euclid', 'keter'))]
    if ring_k: pcs.append(P('ring', sx=max(0.01, ease(ring_k)), pivot=(SCALE_X[1] - 150, SCALE_Y)))
    if hl: pcs.append(P(hl, alpha=0.35 * hk))
    return filev(cam, pcs + list(extra))


def facev(t, cam, name, shake=0.0, lit=None):
    a = arr(compose('faces', cam, [P(name, dx=shake * math.sin(t * 37), dy=shake * math.sin(t * 29) + 3 * math.sin(t * 0.9))]))
    a = lightmul(a, [(960, 420, 420, 1.0)], cam, amb=0.25)
    if lit is not None: a = a * np.array([0.55, 0.75, 1.15], np.float32) * (0.8 + 0.25 * lit)
    return a


def controlv(t, cam, on=0.0, see=0.0):
    """on: how many monitors have woken (0..1, in a fixed random order); see: the WE SEE YOU payoff"""
    cv = compose('control', cam, []); c = clamp(cam)
    order = np.random.default_rng(77).permutation(len(MON))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    small = None
    for j, i in enumerate(order):
        x, y = MON[i]; k = ramp(on * len(MON), j, j + 0.6)
        if k <= 0: continue
        x0, y0 = to_screen(x, y, c); x1, y1 = to_screen(x + MON_W, y + MON_H, c)
        if see > 0:
            d.rectangle((x0, y0, x1, y1), fill=(10, 20, 40, 255))
            if small is None or small.size[0] != int((y1 - y0) * 0.5):
                dd = max(8, int((y1 - y0) * 0.5)); small = Image.fromarray(PL.planet_img(dd, t * 0.3, t, lights=1, burn=1, signal=1, day=0.72), 'RGBA')
            lay.alpha_composite(small, (int((x0 + x1) / 2 - small.size[0] / 2), int(y0 + (y1 - y0) * 0.08)))
            f = ImageFont.truetype(FCH, max(8, int((y1 - y0) * 0.28)))
            d.text(((x0 + x1) / 2, y0 + (y1 - y0) * 0.8), 'WE SEE YOU', font=f, fill=(200, 230, 255, int(255 * see)), anchor='mm')
        else:
            n = np.random.default_rng(int(t * 24) + i); v = int(60 + 60 * k)
            d.rectangle((x0, y0, x1, y1), fill=(v // 3, v // 2, v, 255))
            for q in range(6): yy = y0 + (y1 - y0) * n.uniform(0, 1); d.line((x0, yy, x1, yy), fill=(140, 170, 220, 120), width=1)
    cv.alpha_composite(lay); a = arr(cv)
    glow(a, 960, 330, 900, (80, 140, 255), 0.25 * on, c)
    return a


def cctv(a, t):
    """the cell seen through the ceiling camera: grey-green, scan lines, REC"""
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32); g = lum[..., None] * np.array([0.8, 1.0, 0.85], np.float32)
    g[::3] *= 0.82
    cv = img(g).convert('RGBA'); d = ImageDraw.Draw(cv); f = ImageFont.truetype(FLU, 34)
    if int(t * 2) % 2 == 0: d.ellipse((70, 60, 100, 90), fill=(230, 40, 40, 255))
    d.text((115, 75), 'REC   CELL 007   CAM 2', font=f, fill=(230, 240, 230, 255), anchor='lm'); d.text((1850, 1010), hms(t * 7 + 79200), font=f, fill=(230, 240, 230, 255), anchor='rm')
    return arr(cv)


def officev(t, cam, lines=(), cursor=True, stamp_=None, tint=SCREEN_G):
    """the records terminal: lines = [(text, t_start, colour or None)] typed out on the screen"""
    cv = compose('office', cam, []); c = clamp(cam)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(FLU, max(8, int(30 * c[2])))
    x0, y0 = to_screen(SCREEN[0] + 30, SCREEN[1] + 40, c); lh = 46 * c[2]; last = (x0, y0)
    for i, (s, t0, col) in enumerate(lines):
        if t < t0: break
        n = int((t - t0) * 30); s2 = s[:n]; yy = y0 + i * lh
        d.text((x0, yy), s2, font=f, fill=(col or tint) + (255,), anchor='lm'); last = (x0 + f.getlength(s2) + 6, yy)
    if cursor and int(t * 2.5) % 2 == 0: d.rectangle((last[0], last[1] - 14 * c[2], last[0] + 16 * c[2], last[1] + 14 * c[2]), fill=tint + (255,))
    cv.alpha_composite(lay); a = arr(cv)
    a = lightmul(a, [(960, 420, 600, 1.0)], cam, amb=0.12); glow(a, 960, 410, 380, (80, 255, 140), 0.18, c)
    return a


def bigwords(t, t0, s, col=(236, 230, 216), size=150):
    cv = blank(); k = slam(t, t0, 0.12)
    text(cv, CAM0, 960, 540, s, size * lerp(1.3, 1.0, k), col, FI, alpha=k)
    return grade(arr(cv), t, vig=0.9, shake=5 * pulse(t, t0, t0 + 0.2))


def xstamp(a, cam, name, t, t0, x=960, y=540, s1=1.0):
    cv = img(a).convert('RGBA'); k = slam(t, t0)
    if k: put_piece(cv, 'file', name, cam, dx=x - 960, dy=y - 540, s=lerp(1.4, 1.0, k) * s1, alpha=k)
    return arr(cv)


def denied(t, cam, times, extra=()):
    """the request forms, a DENIED stamp coming down on each time"""
    cv = compose('file', cam, [P('forms')] + list(extra)); c = clamp(cam)
    for k, t0 in enumerate(times): stamp_on(cv, f'st_denied{k}', t, t0, cam=c, pivot=(900 + k * 60, 640 - k * 70))
    return arr(cv), max([pulse(t, t0, t0 + 0.2) for t0 in times] or [0])


def label(cv, cam, x, y, s, size=60, col=(236, 230, 216), alpha=1.0, font=FI): text(cv, cam, x, y, s, size, col, font, alpha=alpha)


# ================================================================ COLD OPEN (c0p1 2.5-11.7, c0p2 12.7-21.9, c0p3 22.9-38.6)
def A01(t, u):                                                          # a globe turns out of the dark, a storm crawls across it
    return grade(xfade(BLACK, spacev(t, lerp3((960, 540, 1.6), (960, 540, 1.25), ease(u / 7.2)), r=300), ramp(t, 0.3, 2.0)), t, vig=0.9)


def A02(t, u):                                                          # oceans, weather, people: pull back, it floats in a man
    return grade(portv(t, path(t, [(7.2, (960, 690, 3.6)), (11.0, (960, 560, 1.15))]), flap=1.0, lights=ramp(t, 10.3, 11.0) * 0.6, day=0.8), t)


def A03(t, u): return grade(roomv(t, lerp3((960, 520, 1.0), (960, 500, 1.15), ease(u / 4.4))), t)                              # friendly, never tried to escape
def A04(t, u): return grade(roomv(t, lerp3((960, 470, 1.3), (960, 420, 2.0), ease(u / 5.8))), t)                               # only one thing


def A05(t, u):                                                          # a computer, with a connection to the internet: the form slides in
    k = ease(ramp(t, 22.9, 23.6))
    return grade(filev(lerp3((960, 420, 1.3), (960, 400, 1.5), ease(u / 3.1)), [P('forms', dy=lerp(700, 0, k))]), t)


def A06(t, u):                                                          # and the Foundation will not give it to him
    a, sh = denied(t, lerp3((960, 500, 1.15), (960, 540, 1.0), ease(u / 6.0)), [T('give', 26)])
    return grade(a, t, shake=6 * sh)


def A07(t, u):                                                          # the title over the planet's ghost
    bg = spacev(t, (960, 540, 1.0), r=360) * 0.3; cv = img(bg).convert('RGBA'); stamp_on(cv, 'st_title', t, 33.0)
    return grade(xfade(arr(cv), BLACK, ramp(t, 38.0, 38.58)), t, vig=0.9, shake=7 * pulse(t, 33.0, 33.3))


def CH1(t, u): return card(t, 1, 'THE COMFORTABLE ROOM', 38.58, 42.58)


# ================================================================ CHAPTER 1 (42.6-102.7)
def B01(t, u):                                                          # a sealed room, ten metres on each side
    cam = lerp3((960, 540, 1.0), (960, 560, 1.2), ease(u / 8.8)); cv = img(hallv(t, cam, guards=0.0)).convert('RGBA'); c = clamp(cam)
    k = ease(ramp(t, T('ten', 43), T('ten', 43) + 0.8)); d = ImageDraw.Draw(cv)
    if k:
        (x0, y0), (x1, y1) = to_screen(560, 940, c), to_screen(560 + 800 * k, 940, c); d.line((x0, y0, x1, y1), fill=(230, 70, 60, 255), width=5)
        label(cv, c, 960, 990, '10 m', 54, (230, 70, 60), alpha=k)
    return grade(arr(cv), t)


def B02(t, u): return grade(roomv(t, lerp3((960, 560, 1.3), (960, 540, 1.0), ease(u / 5.0)), shelf=0), t)                      # furnished as a home


def B03(t, u):                                                          # whatever he asks for, he gets: things appear on the shelf
    n = sum(t >= x for x in (57.0, 57.8, 58.5))
    return grade(roomv(t, lerp3((1560, 420, 2.2), (1720, 440, 2.2), ease(u / 3.2)), shelf=n), t, shake=1.5 * pulse(t, 57.0, 57.15))


def B04(t, u): return grade(roomv(t, path(t, [(59.7, (1700, 400, 2.6)), (62.3, (1800, 130, 3.0))])), t)                       # as long as it is safe: the camera


def B05(t, u):                                                          # his object class is Euclid: lit, ringed
    t0 = T('euclid', 63); k = ramp(t, t0, t0 + 0.25); r = ramp(t, t0 + 0.3, t0 + 1.1)
    return grade(pagev(t, lerp3((960, 400, 1.3), (960, 470, 1.8), ease(u / 2.9)), lit=(0, k, 0), ring_k=r), t, shake=3 * pulse(t, t0, t0 + 0.2))


def B06(t, u):                                                          # not safe; not yet out of control
    s = pulse(t, 66.5, 67.0); kk = pulse(t, 68.1, 68.9)
    cam = path(t, [(66.4, (720, 470, 2.4)), (67.6, (720, 470, 2.4)), (68.4, (1200, 470, 2.4)), (70.9, (1080, 470, 2.0))])
    return grade(pagev(t, cam, lit=(s, 1, kk), ring_k=1), t)


def B07(t, u): return grade(pagev(t, lerp3((960, 700, 1.4), (960, 860, 1.9), ease(u / 3.5)), lit=(0, 1, 0), ring_k=1, hl='hl_1', hk=ramp(t, 72.0, 72.8)), t)  # the last line
def B08(t, u): return grade(hallv(t, (960, 560, 1.0)), t)                                                                     # not to leave the room (locked off)


def B09(t, u):                                                          # held there by force: the guards close in
    t0 = T('force', 78)
    return grade(hallv(t, lerp3((960, 600, 1.1), (960, 640, 1.4), ease(u / 5.3)), step=ramp(t, t0 - 0.4, t0 + 0.2)), t, shake=5 * pulse(t, t0, t0 + 0.25))


def B10(t, u): return grade(pagev(t, lerp3((960, 780, 1.6), (960, 760, 1.25), ease(u / 2.8)), lit=(0, 1, 0), ring_k=1, hl='hl_1', extra=[P('hl_0', alpha=0.35)]), t)  # a strange pair of rules
def B11(t, u): return grade(roomv(t, lerp3((1300, 450, 1.6), (1500, 430, 1.6), ease(u / 1.9))), t)                            # give him anything


def B12(t, u):                                                          # never let him out: the door slams
    t0 = 87.6; return grade(hallv(t, lerp3((960, 640, 1.6), (960, 660, 1.8), ease(u / 2.6)), door=1 - ramp(t, t0 - 0.5, t0)), t, shake=8 * pulse(t, t0, t0 + 0.2))


def B13(t, u): return bigwords(t, 89.8, 'MOST ARE KEPT IN CELLS.', size=120)
def B14(t, u): return grade(roomv(t, lerp3((900, 520, 1.0), (960, 400, 1.6), ease(u / 2.2))), t)                              # this one is kept happy
def B15(t, u): return grade(portv(t, lerp3((960, 540, 1.0), (960, 560, 1.3), ease(u / 4.0)), flap=1.0), t)                    # who they are careful with
def B16(t, u): return grade(portv(t, (960, 260, 2.6), flap=1.0), t)                                                         # him


def B17(t, u):                                                          # or what he carries
    a = portv(t, lerp3((960, 690, 2.6), (960, 690, 3.4), ease(u / 2.6)), flap=1.0)
    return grade(xfade(a, BLACK, ramp(t, 102.2, 102.72)), t)


def CH2(t, u): return card(t, 2, 'THE MAN', 102.72, 106.22)


# ================================================================ CHAPTER 2 (106.2-171.2)
def C01(t, u):                                                          # 176 centimetres: tilt up the chart, the line draws
    return grade(portv(t, path(t, [(106.2, (960, 820, 1.6)), (108.6, (960, 300, 1.6))]), line=ramp(t, 108.4, 109.6), flap=0), t)


def C02(t, u):                                                          # he looks about twenty five; he says twenty eight
    cam = lerp3((960, 260, 2.2), (960, 270, 2.5), ease(u / 5.9)); cv = img(portv(t, cam, flap=0)).convert('RGBA'); c = clamp(cam)
    label(cv, c, 760, 200, '25?', 50, (230, 70, 60), alpha=ramp(t, 111.0, 111.3)); label(cv, c, 1160, 200, '28', 50, (240, 200, 60), alpha=ramp(t, T('twenty', 113.5), T('twenty', 113.5) + 0.3), font=FH)
    return grade(arr(cv), t)


def C03(t, u): return grade(portv(t, lerp3((960, 600, 1.4), (960, 640, 1.8), ease(u / 3.8)), flap=ease(ramp(t, 116.6, 118.4))), t)   # simply not there


def C04(t, u):                                                          # no muscle, no skin, no organs
    a = portv(t, (960, 690, 2.4), flap=1.0) * 0.28; cv = img(a).convert('RGBA')
    words(cv, CAM0, [(120.05, 'NO MUSCLE.'), (121.25, 'NO SKIN.'), (122.65, 'NO ORGANS.')], t, size=150)
    return grade(arr(cv), t, vig=0.9, shake=4 * max(pulse(t, x, x + 0.15) for x in (120.05, 121.25, 122.65)))


def C05(t, u): return grade(portv(t, lerp3((960, 300, 2.0), (960, 400, 1.3), ease(u / 3.4)), flap=1.0), t)                    # not seem to suffer
def C06(t, u): return grade(portv(t, lerp3((960, 690, 2.6), (960, 690, 3.6), ease(u / 4.3)), flap=1.0), t)                    # a sphere of soil and water


def C07(t, u):                                                          # it never touches him; not once, anywhere
    cam = path(t, [(132.5, (960, 690, 3.6)), (134.6, (860, 620, 5.0)), (137.1, (1060, 760, 5.0))])
    return grade(portv(t, cam, flap=1.0, gap=ramp(t, 133.0, 133.8)), t)


def C08(t, u): return grade(roomv(t, lerp3((960, 480, 1.4), (960, 440, 1.8), ease(u / 2.6)), arms='arms_apple'), t)          # he does not need to eat
def C09(t, u): return grade(portv(t, lerp3((1000, 380, 2.4), (1000, 400, 2.2), ease(u / 1.8)), arms='arms_apple', flap=1.0), t)   # he does it anyway


def C10(t, u):                                                          # what happens to the food is unknown
    cam = path(t, [(141.4, (960, 380, 2.0)), (143.2, (960, 690, 2.6)), (147.9, (960, 690, 3.2))]); cv = img(portv(t, cam, flap=1.0)).convert('RGBA')
    label(cv, clamp(cam), 960, 690 - 190, '?', 130, (240, 200, 60), alpha=ramp(t, T('unknown', 144), T('unknown', 144) + 0.3), font=FH)
    return grade(arr(cv), t)


def C11(t, u):                                                          # clever: IQ 128; kind: amiable
    t1, t2 = T('128', 149) if False else W_('hundred', 150) + 0.6, T('kind', 153)
    return grade(filev(lerp3((960, 600, 1.2), (900, 760, 1.6), ease(u / 6.8)), [P('psych'), P('tick_0', alpha=slam(t, t1, 0.15)), P('tick_1', alpha=slam(t, t2, 0.15))]), t)


def C12(t, u): return grade(roomv(t, lerp3((960, 400, 1.6), (960, 560, 2.6), ease(u / 5.6))), t)                              # a minor curiosity
def C13(t, u): return grade(portv(t, lerp3((960, 300, 2.0), (960, 270, 2.6), ease(u / 3.7)), flap=1.0), t)                    # where it came from
def C14(t, u): return grade(portv(t, lerp3((960, 480, 1.2), (960, 500, 1.05), ease(u / 4.1)), arms='arms_shrug', flap=1.0), t)    # I just woke up one day


def C15(t, u):                                                          # I don't have any idea how it got there
    a = spacev(t, lerp3((960, 540, 1.2), (960, 540, 1.5), ease(u / 2.9)), r=300)
    return grade(xfade(a, BLACK, ramp(t, 170.7, 171.24)), t)


def CH3(t, u): return card(t, 3, 'THE WORLD', 171.24, 174.74)


# ================================================================ CHAPTER 3 (174.7-235.7)
def D01(t, u):                                                          # sixty centimetres across: a ruler
    cv = img(spacev(t, (960, 540, 1.0), r=330)).convert('RGBA'); k = ease(ramp(t, 175.4, 176.4)); d = ImageDraw.Draw(cv)
    if k:
        d.line((630, 920, 630 + 660 * k, 920), fill=(240, 220, 180, 255), width=4)
        for q in range(7): x = 630 + q * 110; d.line((x, 905, x, 935), fill=(240, 220, 180, 255), width=3) if q * 110 <= 660 * k else None
        label(cv, CAM0, 960, 980, '60 cm', 50, (240, 220, 180), alpha=k)
    return grade(arr(cv), t)


def D02(t, u): return grade(spacev(t, lerp3((960, 540, 1.0), (960, 540, 1.6), ease(u / 5.2)), r=330), t)                       # a tiny copy of the Earth
def D03(t, u): return bigwords(t, 183.75, 'ALMOST.')


def D04(t, u):                                                          # its continents match no age of Earth: it spins, NO MATCH
    t0 = T('history', 189) + 0.4; a = spacev(t, (960, 540, 1.1), r=330, rot=(t - 184.8) * 0.9)
    return grade(xstamp(a, CAM0, 'st_nomatch', t, t0), t, shake=5 * pulse(t, t0, t0 + 0.25))


def D05(t, u): return grade(spacev(t, lerp3((1060, 460, 2.4), (980, 440, 2.8), ease(u / 2.3)), r=330), t)                      # its own weather
def D06(t, u): return grade(portv(t, (960, 690, 3.2), flap=1.0, gap=0.6), t)                                                # gravity too weak to measure (locked off)
def D07(t, u): return grade(viewv(t, lerp3((960, 540, 1.0), (1000, 520, 1.4), ease(u / 4.3)), ['cells']), t)                 # microscopic life


def D08(t, u):                                                          # two intelligent species: the sea town, then the domes
    k = ease(ramp(t, 206.0, 207.2))
    return grade(viewv(t, (960, 540, 1.1), ['sea', 'domes'], alpha=[1, k], dx=lerp(0, -80, ease(u / 3.6))), t)


def D09(t, u): return grade(viewv(t, lerp3((1100, 520, 1.3), (900, 560, 1.3), ease(u / 2.1)), ['domes']), t)                  # nobody has spoken to them
def D10(t, u): return grade(scopev(t, lerp3((800, 520, 1.0), (900, 540, 1.25), ease(u / 3.4))), t)                            # no contact made
def D11(t, u): return grade(filev(lerp3((960, 540, 1.0), (960, 400, 1.35), ease(u / 4.5)), [P('log')]), t)                    # one order never forgotten


def D12(t, u):                                                          # checked at least once a week
    c = ease(ramp(t, T('once', 219), T('once', 219) + 0.8))
    return grade(filev(lerp3((960, 300, 2.0), (1000, 290, 2.3), ease(u / 4.8)), [P('log'), P('circle_week', sx=max(0.01, c), pivot=(740, 280))]), t)


def D13(t, u):                                                          # about the fifteenth century
    return grade(filev(path(t, [(222.7, (960, 500, 1.2)), (225.0, (900, 800, 2.0))]), [P('log'), P('circle_week'), P('hl_log', alpha=0.35 * ramp(t, T('fifteenth', 225), T('fifteenth', 225) + 0.5))]), t)


def D14(t, u): return grade(spacev(t, lerp3((960, 540, 1.4), (960, 540, 1.2), ease(u / 2.2)), r=330), t)                       # think about that order


def D15(t, u):                                                          # unless it can change in a week
    a = filev(lerp3((960, 300, 1.6), (1000, 290, 2.6), ease(u / 4.4)), [P('log'), P('circle_week'), P('hl_log', alpha=0.35)])
    return grade(xfade(a, BLACK, ramp(t, 235.1, 235.66)), t)


def CH4(t, u): return card(t, 4, "NUMBERS THAT DON'T EXIST YET", 235.66, 239.16)


# ================================================================ CHAPTER 4 (239.2-311.3)
def E01(t, u): return grade(filev(lerp3((960, 540, 1.0), (960, 400, 1.4), ease(u / 2.1)), [P('records')]), t)                 # he told them his name


def E02(t, u):                                                          # no record has ever been found
    t0 = T('found', 243); cam = lerp3((960, 520, 1.3), (960, 560, 1.15), ease(u / 4.4)); cv = compose('file', cam, [P('records')])
    stamp_on(cv, 'st_nomatch', t, t0, cam=clamp(cam), pivot=(960, 600)); return grade(arr(cv), t, shake=5 * pulse(t, t0, t0 + 0.25))


def E03(t, u): return grade(filev(lerp3((960, 520, 1.4), (960, 540, 1.0), ease(u / 2.5)), [P('numbers')]), t)                 # two more numbers


def E04(t, u):                                                          # a Social Security number, and a driver's licence
    t1 = T('licence', 249) - 0.3
    return grade(filev(path(t, [(248.2, (960, 420, 1.8)), (t1, (960, 420, 1.8)), (t1 + 0.6, (960, 620, 1.8))]),
                       [P('numbers'), P('hl_n0', alpha=0.35 * ramp(t, 248.4, 248.9)), P('hl_n1', alpha=0.35 * ramp(t, t1, t1 + 0.5))]), t)


def E05(t, u):                                                          # he asked them to check: the terminal
    L = [('> SEARCH SSN ***-**-****', 252.4, None), ('> SEARCH LICENCE ********', 253.3, None)]
    return grade(officev(t, lerp3((960, 480, 1.0), (960, 420, 1.3), ease(u / 2.2)), L), t)


def E06(t, u):                                                          # they did; neither number was fake
    L = [('> SEARCH SSN ***-**-****', 0, None), ('> SEARCH LICENCE ********', 0, None), ('  FORMAT: VALID', 255.1, None), ('  CHECK DIGITS: VALID', 256.4, None)]
    return grade(officev(t, lerp3((960, 420, 1.3), (960, 400, 1.6), ease(u / 3.9)), L), t)


def E07(t, u):                                                          # neither one had been allocated yet
    t0 = T('allocated', 259); cam = lerp3((960, 520, 1.1), (960, 520, 1.25), ease(u / 4.0)); cv = compose('file', cam, [P('numbers')]); c = clamp(cam)
    stamp_on(cv, 'st_notyet0', t, t0, cam=c, pivot=(1110, 420)); stamp_on(cv, 'st_notyet1', t, t0 + 0.4, cam=c, pivot=(1110, 620))
    return grade(arr(cv), t, shake=5 * max(pulse(t, t0, t0 + 0.2), pulse(t, t0 + 0.4, t0 + 0.6)))


def E08(t, u):                                                          # not fake. not yet.
    k = ease(ramp(t, T('yet', 263.6), T('yet', 263.6) + 0.5))
    return grade(filev(lerp3((1000, 860, 2.2), (1080, 862, 3.0), ease(u / 2.6)), [P('numbers'), P('st_notyet0'), P('st_notyet1'), P('ul_yet', sx=max(0.01, k), pivot=(1060, 862))]), t)


def E09(t, u): return grade(filev(lerp3((1080, 860, 2.6), (960, 560, 1.0), ease(u / 3.8)), [P('numbers'), P('st_notyet0'), P('st_notyet1'), P('ul_yet')]), t)  # read it again
def E10(t, u): return grade(spacev(t, lerp3((960, 540, 1.2), (960, 540, 1.45), ease(u / 3.4)), r=330, spin=0.4), t)           # maps that fit no Earth
def E11(t, u): return grade(filev(lerp3((1110, 520, 1.8), (1110, 520, 2.3), ease(u / 4.7)), [P('numbers'), P('st_notyet0'), P('st_notyet1'), P('ul_yet')]), t)   # a list not yet written
def E12(t, u): return grade(roomv(t, lerp3((700, 600, 1.0), (760, 600, 1.2), ease(u / 3.0)), doc=True), t)                     # a doctor plays him at chess
def E13(t, u): return grade(roomv(t, lerp3((960, 700, 2.6), (1000, 700, 2.9), ease(u / 3.4)), doc=True, queen=ramp(t, 281.0, 282.0)), t)   # his mental health check


def E14(t, u):                                                          # he passes every time; no anger; no illness
    cam = lerp3((960, 360, 2.2), (960, 340, 2.7), ease(u / 4.7)); cv = img(roomv(t, cam, queen=1) * lerp(1.0, 0.45, ramp(t, 285.2, 285.6))).convert('RGBA')
    words(cv, CAM0, [(285.55, 'NO ANGER.'), (286.6, 'NO ILLNESS.')], t, size=130, y=880)
    return grade(arr(cv), t)


def E15(t, u): return grade(hallv(t, (960, 540, 1.0)), t)                                                                    # never once tried to leave (locked off)


def E16(t, u):                                                          # he asks, again and again: DENIED, DENIED, DENIED
    a, sh = denied(t, lerp3((960, 480, 1.0), (960, 520, 1.25), ease(u / 5.6)), [T('again', 292.5), T('again', 293.8), T('internet', 295)])
    return grade(a, t, shake=5 * sh)


def E17(t, u): return grade(filev(lerp3((960, 540, 1.0), (960, 640, 1.3), ease(u / 4.3)), [P('reco')]), t)                    # the file's last line


def E18(t, u):                                                          # not be provided; compromise security
    t1 = T('compromise', 304) - 0.5
    return grade(filev(path(t, [(301.8, (960, 716, 1.9)), (t1, (960, 716, 1.9)), (t1 + 0.7, (960, 778, 2.1))]),
                       [P('reco'), P('hl_r0', alpha=0.35 * ramp(t, 302.0, 302.6)), P('hl_r1', alpha=0.35 * ramp(t, t1, t1 + 0.5))]), t)


def E19(t, u):                                                          # it never says who would use it
    a = roomv(t, lerp3((960, 480, 1.6), (960, RM_H[1], 4.0), ease(u / 2.9)))
    return grade(xfade(a, BLACK, ramp(t, 310.7, 311.26)), t)


def CH5(t, u): return card(t, 5, "WHAT THE FILE DOESN'T SAY", 311.26, 314.76)


# ================================================================ CHAPTER 5 (314.8-340.6)
def F01(t, u):                                                          # this is not in the file
    t0 = T('not', 316) + 0.2; cv = compose('file', (960, 540, 1.05), [P('blank'), P('page', alpha=1 - ramp(t, 315.0, 316.0))])
    stamp_on(cv, 'st_notfile', t, t0, pivot=(960, 600)); return grade(arr(cv), t, shake=6 * pulse(t, t0, t0 + 0.3))


def F02(t, u):                                                          # the question it won't answer
    c = ease(ramp(t, 319.6, 320.6)); return grade(filev(lerp3((960, 560, 1.0), (960, 600, 1.4), ease(u / 4.4)), [P('blank'), P('circle_blank', sx=max(0.01, c), pivot=(660, 600))]), t)


def F03(t, u): return grade(roomv(t, lerp3((640, 760, 2.4), (700, 740, 2.0), ease(u / 3.8)), apple=True), t)                   # needs no food: the apple untouched
def F04(t, u): return grade(roomv(t, lerp3((600, 520, 1.25), (1320, 520, 1.25), ease(u / 4.7)), apple=True), t)                # no hunger, no illness, no wish to leave


def F05(t, u):
    a, _ = denied(t, lerp3((960, 540, 1.2), (960, 480, 1.4), ease(u / 4.5)), [0, 0, 0]); return grade(a, t)                       # what would he want with the internet


def F06(t, u): return grade(portv(t, lerp3((960, 690, 3.0), (1000, 700, 4.2), ease(u / 1.8)), flap=1.0, lights=0.5, day=0.6), t)   # maybe nothing


def F07(t, u):                                                          # maybe it is not him who wants it
    a = spacev(t, lerp3((960, 540, 1.4), (1060, 560, 2.2), ease(u / 2.5)), r=330, lights=0.7, day=0.55)
    return grade(xfade(a, BLACK, ramp(t, 340.1, 340.57)), t)


def CH6(t, u): return card(t, 6, 'WEEK BY WEEK', 340.57, 344.07)


# ================================================================ CHAPTER 6 (344.1-394.6)
def G01(t, u): return grade(scopev(t, lerp3((960, 560, 1.0), (900, 400, 1.3), ease(u / 3.4))), t)                               # one doctor found out
def G02(t, u): return grade(facev(t, lerp3((960, 470, 1.6), (960, 460, 1.9), ease(u / 2.9)), 'doc_calm'), t)                  # the weekly check
def G03(t, u): return grade(scopev(t, lerp3((420, 520, 2.0), (700, 420, 1.4), ease(u / 4.7)), turn=ramp(t, 351.0, 353.5)), t)   # looked and wrote it down


def G04(t, u):                                                          # last year: sailing ships, and swords
    k = ease(ramp(t, T('swords', 356) - 0.3, T('swords', 356) + 0.4))
    return grade(viewv(t, lerp3((800, 540, 1.1), (1100, 540, 1.1), ease(u / 3.8)), ['sea', 'swords'], alpha=[1, k]), t)


def G05(t, u): return grade(spacev(t, lerp3((960, 540, 1.1), (960, 540, 1.5), ease(u / 3.9)), r=330), t)                        # their cities had electric light


def G06(t, u):                                                          # she checked her notes three times
    ts = (363.4, 363.9, 364.4)
    return grade(filev(lerp3((960, 560, 1.4), (960, 600, 1.6), ease(u / 2.5)), [P('log')] + [P(f'check_{i}', sx=max(0.01, ease(ramp(t, x, x + 0.4))), pivot=(540, 380 + (3 + i) * 70)) for i, x in enumerate(ts)]), t)


def G07(t, u):
    cv = blank(); k1 = slam(t, 365.7, 0.12); k2 = slam(t, T('one', 367), 0.12)
    text(cv, CAM0, 960, 470, 'FIVE HUNDRED YEARS.', 130 * lerp(1.3, 1, k1), (236, 230, 216), FI, alpha=k1)
    text(cv, CAM0, 960, 630, 'IN ONE YEAR.', 130 * lerp(1.3, 1, k2), (220, 40, 36), FI, alpha=k2)
    return grade(arr(cv), t, vig=0.9, shake=5 * max(pulse(t, 365.7, 365.9), pulse(t, T('one', 367), T('one', 367) + 0.2)))


def G08(t, u): return grade(spacev(t, (960, 540, 1.15), r=330, rot=2.2 + (t - 369.4) * 0.05), t, shake=2 * ramp(t, T_DARK, T_DARK + 3) * (1 - ramp(t, 371.8, 372.4)))   # half the planet dark
def G09(t, u): return grade(spacev(t, lerp3((900, 520, 1.7), (900, 520, 1.9), ease(u / 3.5)), r=330, rot=2.2 + (t - 369.4) * 0.05), t)   # one species gone (silence)


def G10(t, u):                                                          # a hill covered in telescopes
    return grade(viewv(t, lerp3((960, 600, 1.0), (960, 640, 1.2), ease(u / 4.8)), ['hill', 'scopes_flat']), t)


def G11(t, u):                                                          # every one of them pointed up
    k = ease(ramp(t, 381.0, 382.2))
    return grade(viewv(t, lerp3((960, 700, 1.3), (960, 640, 1.8), ease(u / 2.8)), ['hill', 'scopes_flat', 'scopes_up'], alpha=[1, 1 - k, k]), t)


def G12(t, u): return grade(roomv(t, lerp3((960, 450, 1.5), (980, 430, 1.9), ease(u / 5.6)), doc=True, queen=ramp(t, 384.6, 385.6)), t)   # they finished their war
def G13(t, u): return grade(roomv(t, lerp3((960, 360, 2.6), (960, 340, 3.4), ease(u / 2.4)), queen=1), t)                          # now they want to meet you


def G14(t, u):                                                          # and then he asked for a computer again
    a, sh = denied(t, (960, 520, 1.15), [393.0]); return grade(xfade(a, BLACK, ramp(t, 394.1, 394.6)), t, shake=6 * sh)


def CH7(t, u): return card(t, 7, 'WE SEE YOU', 394.6, 398.1)


# ================================================================ CHAPTER 7 (398.1-419.4)
def H01(t, u): return grade(portv(t, lerp3((960, 690, 2.4), (960, 690, 3.4), ease(u / 3.1)), flap=1.0), t)                      # why he wanted the internet
def H02(t, u): return grade(spacev(t, lerp3((960, 540, 1.2), (960, 540, 1.4), ease(u / 2.1)), r=330, rot=4.4 + (t - 401) * 0.03, day=0.6), t)   # never for him
def H03(t, u): return grade(roomv(t, lerp3((960, 380, 2.0), (960, 360, 2.4), ease(u / 2.6)), queen=1), t)                        # not asking permission
def H04(t, u): return grade(spacev(t, lerp3((880, 560, 2.2), (860, 560, 2.8), ease(u / 2.8)), r=330, rot=4.4 + (t - 401) * 0.03, day=0.6), t)   # being polite
def H05(t, u):
    a, sh = denied(t, (960, 520, 1.05), [409.4, 409.6, 409.8]); return grade(a, t, shake=6 * sh)                                     # the answer was no


def H06(t, u):                                                          # that night, every screen turned on by itself
    on = ease(ramp(t, 411.4, 415.2)) ** 1.6
    return grade(controlv(t, lerp3((960, 420, 1.0), (960, 400, 1.15), ease(u / 2.6)), on=on), t)


def H07(t, u): return grade(facev(t, (960, 470, 1.9), 'doc_afraid', shake=1.5, lit=0.5 + 0.5 * math.sin(t * 12)), t)           # HOLD on her face


def H08(t, u):                                                          # they had found their own way out: WE SEE YOU
    return grade(controlv(t, lerp3((960, 430, 1.25), (960, 420, 1.0), ease(u / 2.6)), on=1.0, see=ramp(t, 416.8, 417.3)), t, shake=4 * pulse(t, 416.8, 417.0))


def H09(t, u):                                                          # his cell camera: he looks up and waves
    a = roomv(t, lerp3((960, 470, 1.4), (960, 440, 1.6), ease(u / 3.5)), arms='arms_wave' if t > 419.9 else 'arms')
    return grade(xfade(cctv(a, t), BLACK, ramp(t, 422.4, 422.9)), t)


# ================================================================ END (c8p1 422.9-426.7, c8p2 427.7-440.1)
def I01(t, u):                                                          # the next morning, someone ran his numbers again
    L = [('> SEARCH SSN ***-**-****', 423.6, None), ('> SEARCH LICENCE ********', 424.8, None)]
    return grade(xfade(BLACK, officev(t, lerp3((960, 420, 1.2), (960, 410, 1.4), ease(u / 4.7)), L), ramp(t, 422.9, 423.4)), t)


def I02(t, u):                                                          # this time, they came back: RECORD FOUND
    L = [('> SEARCH SSN ***-**-****', 0, None), ('> SEARCH LICENCE ********', 0, None), ('  RESULT: 1 ENTRY', 428.3, (255, 255, 255))]
    t0 = T('came', 428) + 0.4; a = officev(t, lerp3((960, 410, 1.4), (960, 410, 1.5), ease(u / 2.7)), L)
    return grade(xstamp(a, CAM0, 'st_found', t, t0, 960, 560, 0.9), t, shake=5 * pulse(t, t0, t0 + 0.25))


def I03(t, u):                                                          # the file still calls him Euclid
    return grade(filev(lerp3((960, 540, 1.05), (960, 600, 1.25), ease(u / 3.1)), [P('folder'), P('folder_logo')]), t)


def I04(t, u): return grade(scopev(t, lerp3((960, 540, 1.0), (1000, 500, 1.2), ease(u / 3.5))), t)                              # somebody still checks it


def I05(t, u):                                                          # they are not the ones watching any more: the lit half signals
    a = spacev(t, lerp3((960, 540, 1.2), (840, 560, 2.6), ease(u / 4.6)), r=330, rot=4.4 + (t - 401) * 0.03, day=0.6)
    return grade(xfade(a, BLACK, ramp(t, 441.0, 441.8)), t, vig=0.95)


RULE_T = 442.6


def RULE(t, u):                                                         # RULE 007
    cv = blank(); k = slam(t, RULE_T)
    if k:
        text(cv, CAM0, 960, 480, 'RULE 007', 120 * lerp(1.4, 1.0, k), (220, 36, 36), FI, alpha=k)
        text(cv, CAM0, 960, 610, 'NEVER GIVE HIM THE INTERNET.', 60, (236, 230, 216), FI, alpha=ramp(t, RULE_T + 1.0, RULE_T + 1.3))
    return grade(arr(cv), t, vig=0.9, shake=6 * pulse(t, RULE_T, RULE_T + 0.3))


def BLK(t, u): return grade(BLACK.copy(), t)


# ================================================================ the cut list
SHOTS = [(0.0, 'A01'), (7.2, 'A02'), (12.6, 'A03'), (16.9, 'A04'), (22.8, 'A05'), (25.9, 'A06'), (32.1, 'A07'), (38.58, 'CH1'),
         (42.58, 'B01'), (51.4, 'B02'), (56.4, 'B03'), (59.6, 'B04'), (63.5, 'B05'), (66.4, 'B06'), (70.9, 'B07'), (74.4, 'B08'), (77.0, 'B09'),
         (82.3, 'B10'), (85.1, 'B11'), (87.0, 'B12'), (89.6, 'B13'), (93.3, 'B14'), (95.5, 'B15'), (99.6, 'B16'), (100.1, 'B17'), (102.72, 'CH2'),
         (106.22, 'C01'), (110.2, 'C02'), (116.2, 'C03'), (120.0, 'C04'), (124.6, 'C05'), (128.1, 'C06'), (132.5, 'C07'), (137.1, 'C08'), (139.7, 'C09'),
         (141.4, 'C10'), (147.9, 'C11'), (154.7, 'C12'), (160.4, 'C13'), (164.1, 'C14'), (168.3, 'C15'), (171.24, 'CH3'),
         (174.74, 'D01'), (178.4, 'D02'), (183.7, 'D03'), (184.8, 'D04'), (194.4, 'D05'), (196.7, 'D06'), (199.8, 'D07'), (204.1, 'D08'), (207.8, 'D09'),
         (209.9, 'D10'), (213.3, 'D11'), (217.8, 'D12'), (222.7, 'D13'), (228.9, 'D14'), (231.2, 'D15'), (235.66, 'CH4'),
         (239.16, 'E01'), (241.2, 'E02'), (245.6, 'E03'), (248.1, 'E04'), (252.2, 'E05'), (254.4, 'E06'), (258.3, 'E07'), (262.3, 'E08'), (265.0, 'E09'),
         (268.8, 'E10'), (272.3, 'E11'), (277.1, 'E12'), (280.2, 'E13'), (283.6, 'E14'), (288.4, 'E15'), (291.7, 'E16'), (297.4, 'E17'), (301.8, 'E18'),
         (308.3, 'E19'), (311.26, 'CH5'),
         (314.76, 'F01'), (318.6, 'F02'), (323.0, 'F03'), (326.9, 'F04'), (331.6, 'F05'), (336.1, 'F06'), (337.9, 'F07'), (340.57, 'CH6'),
         (344.07, 'G01'), (347.4, 'G02'), (350.4, 'G03'), (355.2, 'G04'), (359.0, 'G05'), (363.0, 'G06'), (365.6, 'G07'), (369.4, 'G08'), (372.5, 'G09'),
         (376.0, 'G10'), (380.8, 'G11'), (383.7, 'G12'), (389.4, 'G13'), (391.8, 'G14'), (394.6, 'CH7'),
         (398.1, 'H01'), (401.2, 'H02'), (403.4, 'H03'), (406.0, 'H04'), (408.9, 'H05'), (411.1, 'H06'), (413.7, 'H07'), (416.7, 'H08'), (419.4, 'H09'),
         (422.9, 'I01'), (427.6, 'I02'), (430.2, 'I03'), (433.4, 'I04'), (436.9, 'I05'), (441.8, 'BLK'), (442.2, 'RULE')]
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
