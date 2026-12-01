"""The Yami Shibai animator for "Don't Stop for Her": paper pieces from sets.py in held steps (8 a second), road dashes
and headlights drawn per frame. One picture, two timings: KLANG=en or KLANG=ary picks ../voice/layout_<lang>.json.
Core (load/P/draw/compose/glow/veil/grade/clamp) is the Snow Woman animator's.
    py anim.py 0,5.5,44   ->  out/check/<lang>_t_<t>.png       py anim.py --sheet   ->  out/check/<lang>_sheet.jpg"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, 'out', 'sprites')
LANG = os.environ.get('KLANG', 'en'); VO = os.path.join(HERE, '..', 'voice')
W, H = 1080, 1920
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, f'layout_{LANG}.json')))}
END = LAY['END']['start']


def st(n): return LAY[n]['start']
def en(n): return LAY[n]['end']
def at(n, f): return st(n) + (en(n) - st(n)) * f                 # a point inside a line (works for both languages)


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


# ---------------------------------------------------------------- the road
def dashes(speed, t):
    """the centre line rushing at us; speed in road-lengths per second"""
    def f(cv, cam):
        d = ImageDraw.Draw(cv); q = step(t, 12)
        for i in range(10):
            p = (i / 10 + speed * q) % 1.0; u0, u1 = p ** 2.2, min(1.0, (p + 0.035) ** 2.2)
            y0, y1 = 905 + 1055 * u0, 905 + 1055 * u1; w0, w1 = 2 + 26 * u0, 2 + 26 * u1
            pts = [to_screen(540 - w0 / 2, y0, cam), to_screen(540 + w0 / 2, y0, cam), to_screen(540 + w1 / 2, y1, cam), to_screen(540 - w1 / 2, y1, cam)]
            d.polygon(pts, fill=(int(150 + 80 * u0), int(146 + 76 * u0), int(130 + 70 * u0), 255))
    return f


def woman_at(u, wave_t=None, x_off=0.0):
    """her on the right shoulder, u = 0 (far) .. 1 (beside us); returns her pieces"""
    k = u ** 1.6; yf = 905 + 1055 * k                               # her feet on the shoulder, just off the road's right edge
    s = 0.03 + 0.62 * k; xf = 580 + 720 * (yf - 905) / 1055 + 120 * s + x_off
    kw = dict(dx=xf - 540, dy=yf - 1500, s=s, pivot=(540, 1500))
    arm = None if wave_t is None else ('arm_up' if int(step(wave_t, 8) * 3) % 2 else 'arm_mid')
    return [P('woman', **kw)] + ([P(arm, **kw)] if arm else [])


def road(t, cam, speed, her=(), lights=1.0):
    pcs = [P('land'), P('road'), P('shoulder'), P('@under')] + list(her) + [P('dash')]
    a = compose('road', cam, pcs, under=dashes(speed, t))
    a *= 0.85 + 0.15 * lights
    glow(a, 540, 1400, 520, (255, 236, 190), 0.12 * lights, cam)
    return a


def S_wave(t, u):                                                   # frame 0, n1: she waves in the headlights
    cam = (540, lerp(1000, 980, ease(u / 5.4)), lerp(1.0, 1.08, ease(u / 5.4)))
    return grade(road(t, cam, 0.25, woman_at(0.42, t)), t)


def S_pass(t, u, d=3.6):                                            # n3, n5: she comes up on the right, waving, and is gone
    x = held(t, t - u + 0.2, t - u + d, int(d * 8)) if u > 0.2 else 0.0
    cam = (540, 1000, 1.04)
    return grade(road(t, cam, 0.9, woman_at(0.12 + 0.95 * x ** 1.3, t) if x < 0.97 else ()), t)


def S_slow(t, u):                                                   # n7: Dad slows; she stands still, close
    d = en('n7') - st('n7') + 0.4; x = ease(min(1, u / d))
    cam = (lerp(540, 760, x), lerp(1000, 1080, x), lerp(1.04, 1.5, x))
    return grade(road(t, cam, lerp(0.9, 0.1, x), woman_at(lerp(0.15, 0.62, x ** 0.7))), t, vig=0.86)


def S_speed(t, u):                                                  # n9: floored it
    cam = (540, 1000, 1.06)
    return grade(road(t, cam, 2.2), t, vig=0.88, shake=6)


# ---------------------------------------------------------------- inside the car
def S_cabin(t, u, dad='dad_calm', haru='haru_calm', shake=0.0, laugh=False):
    q = step(t); bob = 3 if int(q * 6) % 2 else 0
    j = (4 if int(q * 4) % 2 else 0) if laugh else 0
    cam = (540, lerp(1040, 1000, ease(u / 4)), lerp(1.06, 1.12, ease(u / 4)))
    pcs = [P('haru', 0, bob), P(haru, 0, bob), P('dad', 0, bob + j), P(dad, 0, bob + j), P('wheel', 0, bob), P('frame')]
    a = compose('car', cam, pcs)
    glow(a, 540, 1700, 600, (120, 200, 150), 0.18, cam)             # the dashboard light from below
    return grade(a, t, vig=0.85, tint=(0.95, 1.0, 1.0), shake=shake)


def S_cab_open(t, u): return S_cabin(t, u)
def S_cab_tense(t, u): return S_cabin(t, u, haru='haru_scared')
def S_shout(t, u): return S_cabin(t, u, 'dad_shout', 'haru_scared', shake=9)
def S_relief(t, u): return S_cabin(t, u, 'dad_laugh' if t > at('n10', 0.05) else 'dad_calm', 'haru_calm', laugh=t > at('n10', 0.05))


# ---------------------------------------------------------------- her feet
def S_feet(t, u):                                                   # n8: the headlights reach her feet
    y = lerp(500, 1400, held(t, st('n8') - 0.2, at('n8', 0.55), 6)); z = 1.25 if t < at('n8', 0.55) else 1.5
    cam = (540, y if t < at('n8', 0.55) else 1480, z)
    a = compose('feet', cam, [P('ground'), P('dress'), P('feet')])
    glow(a, 540, 1500, 700, (255, 236, 190), 0.25, cam)
    if at('n8', 0.55) <= t < at('n8', 0.55) + 0.12: a = a * 1.3 + 20
    return grade(a, t, vig=0.86)


# ---------------------------------------------------------------- her on the glass
T_LAND = st('n11') + 0.05


def S_land(t, u):                                                   # n11: something lands on the bonnet
    k = held(t, T_LAND, T_LAND + 0.25, 2)
    cam = (540, 1200, 1.15)
    a = compose('glass', cam, [P('hooves', 0, lerp(-900, 0, k)), P('dash')])
    glow(a, 540, 1700, 500, (255, 236, 190), 0.25, cam)
    if T_LAND + 0.25 <= t < T_LAND + 0.37: a = a * 1.3 + 16
    return grade(a, t, vig=0.85, shake=10 if T_LAND + 0.25 <= t < T_LAND + 0.7 else 0)


def S_face(t, u):                                                   # n12, a1: her face on the glass; the fist
    k = held(t, st('n12') - 0.2, st('n12') + 0.25, 3)
    z = lerp(1.0, 1.25, ease(ramp(t, st('n12'), END)))
    cam = (540, lerp(900, 820, ease(ramp(t, st('n12'), END))), z)
    tf = en('a1') + 0.05; f = held(t, tf, tf + 0.45, 3)              # the fist swings in after her words
    hit = tf + 0.45
    pcs = [P('hair', 0, lerp(-1200, 0, k)), P('face', 0, lerp(-1200, 0, k)), P('dash')]
    if t >= hit: pcs.insert(2, P('crack'))
    if t >= tf: pcs.append(P('fist', lerp(500, 0, f), lerp(300, 0, f), s=lerp(1.6, 1.0, f), pivot=(820, 1130)))
    a = compose('glass', cam, pcs)
    glow(a, 540, 1700, 500, (255, 236, 190), 0.2, cam)
    if hit <= t < hit + 0.1: a = a * 1.4 + 30
    if t >= hit + 0.18: return BLACK
    return grade(a, t, vig=0.86, shake=12 if hit <= t < hit + 0.18 else (3 if t > st('n12') else 0))


SHOTS = [
    (0.0, 'S_wave'), (st('n2') - 0.2, 'S_cab_open'), (st('n3') - 0.2, 'S_pass'), (st('n4') - 0.2, 'S_cab_open'),
    (st('n5') - 0.2, 'S_pass'), (st('n6') - 0.2, 'S_cab_tense'), (st('n7') - 0.2, 'S_slow'), (st('n8') - 0.2, 'S_feet'),
    (st('d1') - 0.1, 'S_shout'), (st('n9') - 0.1, 'S_speed'), (st('n10') - 0.2, 'S_relief'), (st('n11') - 0.4, 'S_land'),
    (st('n12') - 0.25, 'S_face'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(globals()[fn](t, t - a).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.9 for a, _ in SHOTS] + [at('n3', 0.6), at('n8', 0.7), T_LAND + 0.3, en('a1') + 0.3, en('a1') + 0.55, 0.0])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 7; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', LANG + '_sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', '%s_t_%05.2f.png' % (LANG, float(s))))
