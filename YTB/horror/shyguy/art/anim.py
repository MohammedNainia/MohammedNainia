"""The paper animator for "Don't Look at Its Face" (after SCP-096): pieces from sets.py in held steps (8 a second); the
photo zoom ends in four huge pixels and one frame of its face. Core (load/P/draw/compose/glow/grade/clamp) is Kandicha's.
    py anim.py 0,5.5,44   ->  out/check/t_<t>.png       py anim.py --sheet   ->  out/check/sheet.jpg"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, 'out', 'sprites')
VO = os.path.join(HERE, '..', 'voice')
W, H = 1080, 1920
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, 'layout_en.json')))}
END = LAY['END']['start']
FN = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 34)


def st(n): return LAY[n]['start']
def en(n): return LAY[n]['end']
def at(n, f): return st(n) + (en(n) - st(n)) * f


def step(t, fps=8): return math.floor(t * fps) / fps
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def ramp(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)
def held(t, a, b, n):
    if t <= a: return 0.0
    if t >= b: return 1.0
    return math.floor((t - a) / (b - a) * n + 1) / n


_SETS = {}


def load(name):
    if name not in _SETS:
        d = os.path.join(SP, name); meta = json.load(open(os.path.join(d, 'meta.json')))
        pcs = {k: (Image.open(os.path.join(d, k + '.png')).convert('RGBA'), tuple(v)) for k, v in meta.items()}
        _SETS[name] = (Image.open(os.path.join(d, 'plate.jpg')).convert('RGBA'), pcs)
    return _SETS[name]


def P(name, dx=0.0, dy=0.0, s=1.0, sx=None, sy=None, rot=0.0, pivot=(540, 960), alpha=1.0):
    return dict(name=name, dx=dx, dy=dy, sx=s if sx is None else sx, sy=s if sy is None else sy, rot=rot, pivot=pivot, alpha=alpha)


def clamp(cam):
    cx, cy, z = cam; z = max(z, 1.0); hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), W - hw), min(max(cy, hh), H - hh), z)


def draw(canvas, img, off, p, cam):
    cx, cy, z = cam; sx, sy, r = p['sx'], p['sy'], math.radians(p['rot']); px, py = p['pivot']
    c, s = math.cos(r), math.sin(r)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]]); M = z * A / 2.0
    b = z * (-A @ np.array([px, py]) + np.array([px + p['dx'], py + p['dy']]) - np.array([cx, cy])) + np.array([W / 2, H / 2])
    b = b + M @ np.array(off, float); Mi = np.linalg.inv(M)
    iw, ih = img.size
    corners = np.array([[0, 0], [iw, 0], [0, ih], [iw, ih]], float) @ M.T + b
    x0, y0 = np.floor(corners.min(0)).astype(int); x1, y1 = np.ceil(corners.max(0)).astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    o = -Mi @ (b - np.array([x0, y0]))
    im = img.transform((x1 - x0, y1 - y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], o[0], Mi[1, 0], Mi[1, 1], o[1]), resample=Image.BILINEAR)
    if p['alpha'] < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * p['alpha'])))
    canvas.alpha_composite(im, (x0, y0))


def compose(setname, cam, pieces, under=None):
    """under(img, cam) draws per-frame things (road dashes) between the plate and the pieces"""
    plate, pcs = load(setname); cam = clamp(cam)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 255)); draw(cv, plate, (0, 0), P('plate'), cam)
    for p in pieces:
        if p is None or p['alpha'] <= 0: continue
        if p['name'] == '@under': under(cv, cam); continue
        img, off = pcs[p['name']]; draw(cv, img, off, p, cam)
    return np.asarray(cv.convert('RGB'), np.float32)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def to_screen(x, y, cam): cx, cy, z = clamp(cam); return (x - cx) * z + W / 2, (y - cy) * z + H / 2


def glow(a, x, y, r, rgb, k, cam):
    sx, sy = to_screen(x, y, cam); rr = r * cam[2]
    g = np.exp(-((XX - sx) ** 2 + (YY - sy) ** 2) / (2 * rr * rr)) * k
    a[:] = 255 - (255 - a) * (1 - g[..., None] * np.array(rgb, np.float32) / 255)


def grade(a, t, contrast=1.1, vig=0.82, tint=(1.0, 0.97, 0.94), shake=0.0):
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    a = a * 0.92 + (lum[..., None] * np.array([1.06, 0.98, 0.84], np.float32)) * 0.08
    a = a * np.array(tint, np.float32); a = (a - 128) * contrast + 128
    a *= VIG[vig] if vig in VIG else vignette(vig)
    a += np.random.default_rng(int(step(t, 12) * 12)).normal(0, 3.0, (H, W, 1)).astype(np.float32)
    if shake:
        r = np.random.default_rng(int(step(t, 12) * 12) + 7); dx, dy = (r.uniform(-1, 1, 2) * shake).astype(int)
        a = np.roll(np.roll(a, dy, 0), dx, 1)
    return np.clip(a, 0, 255)


VIG = {}


def vignette(v):
    vv = np.hypot((XX - W / 2) / (W * 0.6), (YY - H / 2) / (H * 0.56))
    VIG[v] = (1 - v * np.clip(vv - 0.4, 0, 1) ** 1.2)[..., None]; return VIG[v]


BLACK = np.zeros((H, W, 3), np.float32) + 2


COLD = (0.86, 0.93, 1.08)
FIG = (780, 942)                                                    # its head in the photo


def pixelate(a, b):
    if b <= 1: return a
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((max(1, W // b), max(1, H // b)), Image.BOX).resize((W, H), Image.NEAREST), np.float32)


def lerp3(c0, c1, x): return tuple(lerp(a, b, x) for a, b in zip(c0, c1))


# ---------------------------------------------------------------- the photo
def S_photo(t, u):                                                  # frame 0, n1: the holiday photo; something by the rocks
    x = ease(min(1, u / (en('n1') + 0.2))); cam = lerp3((540, 960, 1.0), (640, 1000, 1.25), x)
    a = compose('beach', cam, [P('scene'), P('figure'), P('selfie'), P('bezel')])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if int(step(t, 4) * 4) % 2 == 0 or t < 0.5:                      # the red circle round it, blinking
        sx, sy = to_screen(780, 1000, cam); r = 95 * cam[2]
        d.ellipse((sx - r, sy - r * 1.2, sx + r, sy + r * 1.2), outline=(230, 30, 30), width=9)
    return grade(np.asarray(im, np.float32), t, vig=0.6, contrast=1.05, tint=(1, 1, 1))


def S_zoom1(t, u):                                                  # n2: zoomed in; pale, too thin, arms past its knees
    x = ease(min(1, u / 5.5)); cam = lerp3((780, 1000, 5.2), (780, 985, 6.8), x)
    a = compose('beach', cam, [P('scene'), P('figure')])
    return grade(pixelate(a, 4), t, vig=0.7, contrast=1.05, tint=(1, 1, 1))


T_SAW = at('n3', 0.88)                                              # on "face"


def S_zoom2(t, u):                                                  # n3: four pixels; then its face
    if T_SAW <= t < T_SAW + 0.17: return grade(compose('face', (540, 760, 1.15), [P('head')]), t, vig=0.85, contrast=1.3)
    if t >= T_SAW + 0.17: return BLACK
    x = held(t, st('n3') - 0.2, at('n3', 0.35), 8); cam = lerp3((780, 960, 7.0), (FIG[0], FIG[1], 24.0), x)
    a = compose('beach', cam, [P('scene'), P('figure')])
    return grade(pixelate(a, int(lerp(5, 240, x))), t, vig=0.7, contrast=1.05, tint=(1, 1, 1))


# ---------------------------------------------------------------- her room
def S_bed(t, u, face='wide', cam0=(540, 960, 1.0), cam1=(500, 860, 1.3), d=5.0, dark=1.0, hand=0.0, shake=0.0):
    x = ease(min(1, u / d)); cam = lerp3(cam0, cam1, x)
    breath = 2 if int(step(t) * 3) % 2 else 0
    pcs = [P('back'), P('x_hand', dx=240, dy=-420, s=0.34, pivot=(540, 960), alpha=hand) if hand else None,
           P('body', 0, breath), P('f_' + face, 0, breath), P('blanket')]
    a = compose('room', cam, pcs) * dark
    return grade(a, t, vig=0.88, tint=COLD, shake=shake)


def S_night(t, u): return S_bed(t, u, 'wide')                               # n4: something started screaming


def S_view(t, u):                                                   # n5: out there, something running on the hills
    x = held(t, st('n5') - 0.2, en('n5'), int((en('n5') - st('n5')) * 8))
    s = lerp(0.12, 0.34, x); dx = lerp(-380, 120, x); dy = lerp(-700, -500, x)
    bob = (6 if int(step(t) * 8) % 2 else -6) * s * 4
    cam = lerp3((540, 1000, 1.0), (560, 900, 1.25), ease(min(1, u / 5)))
    a = compose('view', cam, [P('city'), P('runner', dx=dx, dy=dy + bob, s=s, pivot=(540, 1500))])
    return grade(a, t, vig=0.9, tint=COLD)


def S_news(t, u):                                                   # n6: the straight line
    k = held(t, st('n6') + 0.3, at('n6', 0.8), 10)
    cam = lerp3((540, 900, 1.0), (600, 840, 1.15), ease(min(1, u / 4.5)))
    a = compose('news', cam, [P('tv'), P('line', s=max(0.001, k), pivot=(330, 1000))])
    glow(a, 540, 900, 600, (120, 160, 220), 0.12, cam)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    x0, y0 = to_screen(140, 1180, cam)
    d.text((x0, y0), 'BREAKING: TOWNS DESTROYED IN A STRAIGHT LINE', font=FN, fill=(255, 255, 255), anchor='lm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


def S_delete(t, u):                                                 # n7: deleted the photo; it didn't matter
    if t >= at('n7', 0.45): return S_bed(t, u, 'tears', (500, 820, 1.6), (500, 800, 1.9), d=3.0)
    a = compose('beach', (540, 960, 1.0), [P('scene'), P('figure'), P('selfie'), P('bezel')]) * 0.8
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((180, 820, 900, 1120), 30, fill=(30, 30, 34)); d.text((540, 900), 'Delete photo?', font=FN, fill=(255, 255, 255), anchor='mm')
    d.text((540, 1040), 'DELETE', font=FN, fill=(255, 70, 70) if t > st('n7') + 0.6 else (200, 60, 60), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.7, tint=(1, 1, 1))


def S_quiet(t, u): return S_bed(t, u, 'woke', (520, 900, 1.25), (500, 820, 1.55), d=3.2, dark=0.7)   # n8: it stopped


def S_glass(t, u):                                                  # n9: right outside my window
    k = ease(min(1, u / 2.8))
    pcs = [P('x_glass'), P('x_hand', dy=lerp(-500, 80, k), alpha=min(1.0, u / 0.25))]
    a = compose('room', (540, 960, 1.0), pcs)
    return grade(a, t, vig=0.9, tint=COLD, shake=2)


def S_sorry(t, u):                                                  # n10, n11: she looks at you; its hand in the window behind her
    return S_bed(t, u, 'woke', (530, 820, 1.4), (520, 790, 1.6), d=5.0, dark=0.8, hand=1.0)


T_FACE = en('n11') + 0.1


def S_face(t, u):                                                   # the end: its face, the jaw tears open
    if t >= END - 0.25: return BLACK
    k = ease(min(1, u / 0.7)); cam = (540, lerp(900, 980, k), lerp(1.0, 1.12, k))
    a = compose('face', cam, [P('jaw', dy=lerp(-360, 200, k)), P('head')])
    if u < 0.08: a = a * 1.4 + 30
    return grade(a, t, vig=0.9, contrast=1.25, tint=(0.95, 0.97, 1.02), shake=14 if u > 0.1 else 0)


SHOTS = [
    (0.0, 'S_photo'), (st('n2') - 0.2, 'S_zoom1'), (st('n3') - 0.2, 'S_zoom2'), (st('n4') - 0.35, 'S_night'),
    (st('n5') - 0.2, 'S_view'), (st('n6') - 0.2, 'S_news'), (st('n7') - 0.2, 'S_delete'), (st('n8') - 0.2, 'S_quiet'),
    (st('n9') - 0.6, 'S_glass'), (st('n10') - 0.3, 'S_sorry'), (T_FACE, 'S_face'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.8 for a, fn in SHOTS] + [0.0, at('n3', 0.5), T_SAW + 0.05, at('n7', 0.8), at('n9', 0.9), END - 0.5])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
