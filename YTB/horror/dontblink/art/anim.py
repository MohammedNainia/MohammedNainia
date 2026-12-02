"""The paper animator for "Don't Blink" (after SCP-173): pieces from sets.py in held steps (8 a second), hard black
frames for every blink. Core (load/P/draw/compose/glow/grade/clamp) is the Kandicha animator's.
    py anim.py 0,5.5,44   ->  out/check/t_<t>.png       py anim.py --sheet   ->  out/check/sheet.jpg"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, 'out', 'sprites')
VO = os.path.join(HERE, '..', 'voice')
W, H = 1080, 1920
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, 'layout_en.json')))}
END = LAY['END']['start']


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


# ---------------------------------------------------------------- where the statue stands (room set; its feet drawn at 540,1500)
HALL = dict(dx=190, dy=-350, s=0.62)
MID = dict(dx=-120, dy=-200, s=0.75)
FOOT = dict(dx=20, dy=150, s=1.3)
CLOSE = dict(dx=80, dy=400, s=1.8)
COLD = (0.86, 0.93, 1.08)


def statue(where, **kw): return P('statue', pivot=(540, 1500), **{**where, **kw})


def S_room(t, u, where, cam0, cam1, d=4.0, hand=False, phone_light=0.0, dark=1.0, tint=COLD):
    x = ease(min(1, u / d)); cam = tuple(lerp(a, b, x) for a, b in zip(cam0, cam1))
    pcs = [P('wall'), statue(where) if where else None, P('bed'), P('hand') if hand else None]
    a = compose('room', cam, pcs)
    if phone_light: glow(a, 980, 1500, 700, (150, 200, 255), 0.35 * phone_light, cam)
    a *= dark
    return grade(a, t, vig=0.88, tint=tint)


def S_hook(t, u):                                                   # frame 0 and n1: it stands in her room
    return S_room(t, u, MID, (430, 940, 1.45), (425, 900, 1.7), d=en('n1') - st('n1') + 0.4)


def S_hall(t, u):                                                   # n2: last night, out in the hallway
    a = S_room(t, u, HALL, (700, 860, 1.25), (720, 840, 1.6), d=5.5, tint=(0.8, 0.88, 1.0))
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    return a * 0.4 + lum[..., None] * 0.6 * np.array([0.9, 0.95, 1.05], np.float32)   # drained, like a memory


def S_now(t, u): return S_room(t, u, MID, (440, 940, 1.15), (440, 900, 1.35), d=1.5)    # n3: now it's in my room


def S_foot(t, u):                                                   # n5: after the blink, right at the foot of the bed
    a = S_room(t, u, FOOT, (560, 900, 1.05), (560, 820, 1.2), d=3.0)
    if u < 0.1: a = a * 1.25 + 12
    return a


def S_close(t, u):                                                  # n6: its hand on her blanket
    a = S_room(t, u, CLOSE, (600, 1000, 1.0), (620, 1300, 1.3), d=4.0, hand=True)
    if u < 0.1: a = a * 1.25 + 12
    return a


def S_still(t, u):                                                  # n8: it worked, it didn't move (in the phone's light)
    return S_room(t, u, CLOSE, (600, 1000, 1.0), (600, 1000, 1.06), d=3.0, hand=True, phone_light=1.0, dark=0.75)


def S_haru(t, u, face, cam0, cam1, d=4.0, dark=1.0, phone=0.0, shake=0.0):
    x = ease(min(1, u / d)); cam = tuple(lerp(a, b, x) for a, b in zip(cam0, cam1))
    breath = 2 if int(step(t) * 3) % 2 else 0
    a = compose('haru', cam, [P('back'), P('body', 0, breath), P('f_' + face, 0, breath), P('blanket')])
    if phone: glow(a, 1040, 1300, 600, (150, 200, 255), 0.4 * phone, cam)
    a *= dark
    return grade(a, t, vig=0.88, tint=COLD, shake=shake)


def S_eyes(t, u):                                                   # n4: don't blink, don't blink (push into her eyes)
    tw = 3 if u > 2.0 and int(step(t, 12) * 12) % 5 == 0 else 0
    return S_haru(t, u, 'wide', (540, 960, 1.0), (540, 770, 2.6), d=en('n4') - st('n4') + 0.4, shake=tw)


def S_tears(t, u): return S_haru(t, u, 'tears', (540, 820, 1.9), (540, 790, 2.3), d=3.0)


def S_phone(t, u, screen='scr_cam', hand=True, light=1.0):
    k = held(t, st('n7') + 1.2, st('n7') + 2.6, 6)                  # her hand lets go and slides away
    pcs = [P('table'), P('phone'), P(screen) if screen else None, P('hand', lerp(0, -500, k), lerp(0, 300, k)) if hand else None]
    a = compose('phone', (540, 960, 1.05), pcs)
    if screen: glow(a, 490, 860, 420, (150, 200, 255) if screen == 'scr_cam' else (255, 80, 80), 0.25 * light, (540, 960, 1.05))
    else: a *= 0.25
    return grade(a, t, vig=0.88, tint=COLD)


def S_prop(t, u): return S_phone(t, u)


def S_asleep(t, u):                                                 # "I fell asleep"
    return S_haru(t, u, 'shut', (540, 900, 1.3), (540, 860, 1.5), d=3.0, dark=lerp(1.0, 0.55, ease(u / 2.5)), phone=0.8)


def S_wake(t, u):                                                   # n9: I woke up to one sound
    face = 'woke' if t >= en('n9') + 0.15 else 'shut'
    return S_haru(t, u, face, (540, 820, 1.7), (540, 800, 1.9), d=2.5, dark=0.55, phone=0.6)


T_DEAD = at('n10', 0.75)                                             # the screen dies on "black"


def S_low(t, u):                                                    # the beeps, BATTERY 1%; then nothing
    if t >= T_DEAD: return grade(compose('room', (540, 960, 1.0), [P('wall'), statue(CLOSE), P('bed')]) * 0.07, t, vig=0.95)
    return S_phone(t, u, 'scr_low', hand=False, light=0.6)


def S_neck(t, u):                                                   # n11: something cold and rough closed round her neck
    tg = at('n11', 0.44); k = held(t, tg, tg + 0.5, 4)
    face = 'choke' if t >= tg + 0.4 else 'woke'
    cam = (520, lerp(820, 900, ease(u / 4)), lerp(1.05, 1.25, ease(u / 4)))
    pcs = [P('head', alpha=min(1.0, 0.25 + 0.75 * k)), P('body'), P('f_' + face), P('grip', lerp(700, 0, k), 0)]
    a = compose('neck', cam, pcs)
    glow(a, 200, 600, 700, (150, 170, 220), 0.25, cam)
    a *= 0.75
    return grade(a, t, vig=0.92, tint=COLD, shake=8 if tg + 0.4 <= t < tg + 0.8 else (2 if t > tg else 0))


T_CRACK = en('n11') + 0.25


def BLINK(t): return BLACK


SHOTS = [
    (0.0, 'S_hook'), (st('n2') - 0.2, 'S_hall'), (st('n3') - 0.15, 'S_now'), (st('n4') - 0.15, 'S_eyes'),
    (en('n4') + 0.35, 'BLINK'), (en('n4') + 0.5, 'S_foot'), (st('n6') - 0.15, 'S_tears'),
    (at('n6', 0.45), 'BLINK'), (at('n6', 0.45) + 0.12, 'S_close'), (st('n7') - 0.2, 'S_prop'),
    (st('n8') - 0.2, 'S_still'), (at('n8', 0.62), 'S_asleep'), (st('n9') - 0.1, 'S_wake'), (en('n9') + 0.35, 'S_low'),
    (en('n10') + 0.2, 'BLINK'), (st('n11') - 0.15, 'S_neck'), (T_CRACK, 'BLINK'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    out = BLACK if fn == 'BLINK' else globals()[fn](t, t - a)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.6 for a, fn in SHOTS if fn != 'BLINK'] + [0.0, at('n7', 0.8), at('n11', 0.8), at('n10', 0.4)])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 7; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
