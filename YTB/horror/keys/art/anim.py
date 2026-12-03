"""The paper animator for "Never Let Your Light Go Out" (after SCP-004, the 12 Rusty Keys and the Door): pieces from sets.py in held steps.
Core (load/P/draw/compose/glow/grade/clamp) as in gate/art/anim.py.
    py anim.py 0,5.5,44   ->  out/check/t_<t>.png       py anim.py --sheet   ->  out/check/sheet.jpg"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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
def lerp3(c0, c1, x): return tuple(lerp(a, b, x) for a, b in zip(c0, c1))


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


VIG = {}


def vignette(v):
    vv = np.hypot((XX - W / 2) / (W * 0.6), (YY - H / 2) / (H * 0.56))
    VIG[v] = (1 - v * np.clip(vv - 0.4, 0, 1) ** 1.2)[..., None]; return VIG[v]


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


BLACK = np.zeros((H, W, 3), np.float32) + 2
WHITE = np.zeros((H, W, 3), np.float32) + 252
WARM = (1.04, 0.98, 0.9); NIGHTT = (0.92, 0.95, 1.06)


def flick(t, n=2, fps=8): return int(step(t, fps) * fps) % n






COOL = (0.9, 0.95, 1.06); WARM = (1.06, 0.98, 0.88); DIM = (0.86, 0.9, 1.0)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from puppet import Haru
_J = Haru(380, 760, 0.72, sh_l=78, el_l=8).joints(); TORCH = (_J['wr_l'][0] + 170, _J['wr_l'][1] + 10)


# ---------------------------------------------------------------- n1: the file; the door comes alive; the keys
T_STAMP = 1.3; T_PHOTO = 2.0; T_ALIVE = 3.0; T_KEYS = at('n1', 0.75)


def S_file(t, u):
    x = ease(ramp(t, T_PHOTO, T_ALIVE)); cam = lerp3((540, 900, 1.05), (778, 712, 3.4), x)
    k = ramp(t, T_STAMP - 0.12, T_STAMP)
    pcs = [P('page'), P('photo'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1220), alpha=k * (1 - ramp(t, T_PHOTO, T_PHOTO + 0.6))) if t >= T_STAMP - 0.12 else None]
    a = compose('file', cam, pcs); glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92), shake=12 if 0 <= t - T_STAMP < 0.25 else 0)
    if t > T_ALIVE - 0.35: a = a * (1 - ramp(t, T_ALIVE - 0.35, T_ALIVE)) + door_shot(t, (540, 1020, 1.9)) * ramp(t, T_ALIVE - 0.35, T_ALIVE)
    return a


def door_shot(t, cam, open_=0.0, shudder=0.0, beam=0.0):
    sh = shudder * (4 if flick(t, 2, 8) else -4)
    a = compose('door', cam, [P('wall'), P('gap'), P('door', dx=sh, sx=max(0.08, 1 - 0.92 * open_), pivot=(280, 1020)), P('box')])
    glow(a, 540, 200, 500, (200, 210, 230), 0.12, cam)
    if beam > 0: torch_beam(a, (560, 1500), (560, 900), 90, beam, cam)
    return grade(a, t, vig=0.86, tint=COOL)


def torch_beam(a, src, dst, width, k, cam):
    """a torch beam: a soft warm wedge from src toward dst that fades into nothing"""
    from PIL import ImageFilter
    sx, sy = anim_to(src, cam); ex, ey = anim_to(dst, cam); w = width * cam[2]
    dx, dy = ex - sx, ey - sy; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for i in range(12):                                                           # brighter near the torch, fading out
        t0, t1 = i / 12, (i + 1) / 12
        pts = [(sx + dx * t0 + nx * w * t0 * 0.9 + nx * 6, sy + dy * t0 + ny * w * t0 * 0.9 + ny * 6),
               (sx + dx * t1 + nx * w * t1 * 0.9 + nx * 6, sy + dy * t1 + ny * w * t1 * 0.9 + ny * 6),
               (sx + dx * t1 - nx * w * t1 * 0.9 - nx * 6, sy + dy * t1 - ny * w * t1 * 0.9 - ny * 6),
               (sx + dx * t0 - nx * w * t0 * 0.9 - nx * 6, sy + dy * t0 - ny * w * t0 * 0.9 - ny * 6)]
        d.polygon(pts, fill=int(140 * (1 - t0) ** 1.6))
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255 * k
    a[:] = 255 - (255 - a) * (1 - m[..., None] * np.array((255, 238, 200), np.float32) / 255)


def anim_to(p, cam): return to_screen(p[0], p[1], cam)


def S_door(t, u):
    cam = lerp3((540, 1020, 1.9), (540, 1100, 1.0), ease(min(1, u / 2.4)))
    return door_shot(t, cam, shudder=1.0 if u < 0.8 else 0.0)


def S_keys(t, u):
    cam = lerp3((540, 760, 1.6), (560, 720, 1.9), ease(min(1, u / 2)))
    a = compose('keyring', cam, [P('keys', rot=2.5 * (1 if flick(t, 2, 6) else -1) * max(0, 1 - u), pivot=(540, 700))])
    glow(a, 540, 700, 500, (255, 220, 170), 0.15, cam)
    return grade(a, t, vig=0.85, tint=WARM)


# ---------------------------------------------------------------- n2: the hand in the grass, 8 km away
def S_hand(t, u):
    cam = lerp3((540, 1100, 1.0), (500, 1440, 1.6), ease(min(1, u / 3.6)))
    sway = 3 * math.sin(step(t) * 3)
    a = compose('handset', cam, [P('field'), P('hand'), P('grass', dx=sway)])
    return grade(a, t, vig=0.86, tint=(0.95, 0.97, 1.04))


# ---------------------------------------------------------------- n3: the key-12 man, hands clawing at his eyes
def S_man(t, u):
    cam = lerp3((540, 1050, 1.15), (540, 920, 1.5), ease(min(1, u / 4.2)))
    j = flick(t, 2, 10)
    a = compose('chair', cam, [P('wall'), P('chair'), P('man', dx=4 * j, dy=-2 * j), P('straps')])
    glow(a, 540, 200, 400, (255, 240, 210), 0.3, cam)
    return grade(a, t, vig=0.8, tint=(1.0, 0.98, 0.94), shake=4)


# ---------------------------------------------------------------- n4: key 7 turning; the door opens on black; the beam into nothing
T_TURN = st('n4') + 0.3; T_OPEN = at('n4', 0.38)


def S_lock(t, u):
    cam = lerp3((540, 960, 1.0), (540, 960, 1.2), ease(min(1, u / 2)))
    r = held(t, T_TURN, T_TURN + 0.8, 3) * 90
    a = compose('lock', cam, [P('plate'), P('key7', rot=r, pivot=(540, 930))])
    glow(a, 540, 930, 300, (255, 220, 170), 0.15, cam)
    return grade(a, t, vig=0.84, tint=WARM)


def S_open(t, u):
    o = held(t, T_OPEN, T_OPEN + 1.6, 8)
    cam = lerp3((540, 1100, 1.0), (540, 1040, 1.5), ease(ramp(t, T_OPEN + 1.4, st('n5'))))
    return door_shot(t, cam, open_=o, beam=ramp(t, T_OPEN + 1.8, T_OPEN + 2.2) * 0.8)


# ---------------------------------------------------------------- n5: inside; the door slams behind her
T_SLAM = at('n5', 0.78)


def dark_shot(t, cam, door=1.0, beam=1.0, flicker=False):
    on = beam
    if flicker: on *= (0.25 if flick(t, 3, 12) == 0 else 1.0)
    a = compose('dark', cam, [P('doorway', s=lerp(1.0, 0.6, door), pivot=(180, 1080), alpha=door) if door > 0 else None, P('haru'), P('torch')])
    if door > 0: glow(a, 180, 950, 180, (255, 240, 200), 0.3 * door, cam)
    if on > 0:
        torch_beam(a, TORCH, (TORCH[0] - 260, TORCH[1] - 700), 200, on * 1.6, cam)        # into the distance, fading to nothing
        glow(a, TORCH[0], TORCH[1], 60, (255, 240, 200), 0.6 * on, cam)
        glow(a, 420, 900, 420, (255, 230, 190), 0.12 * on, cam)                   # the spill on her
    return grade(a, t, vig=0.7, tint=DIM, contrast=1.15) * (0.4 + 0.6 * max(on, door * 0.4))


def S_in(t, u):
    cam = lerp3((540, 1000, 1.0), (540, 1000, 1.06), ease(min(1, u / 4)))
    door = (1 - ease(ramp(t, st('n5'), T_SLAM - 0.4)) * 0.4) if t < T_SLAM else 0.0
    a = dark_shot(t, cam, door=door)
    return grade(a, t, vig=1.0, tint=(1, 1, 1), shake=14 if 0 <= t - T_SLAM < 0.35 else 0)


# ---------------------------------------------------------------- n6: the torch dies
T_DIE = at('n6', 0.8)


def S_dies(t, u):
    if t >= T_DIE: return BLACK
    cam = lerp3((720, 760, 1.3), (760, 760, 1.5), ease(min(1, u / 1.6)))
    return dark_shot(t, cam, door=0.0, beam=1.0, flicker=t > st('n6'))


# ---------------------------------------------------------------- n7: the breath in the dark; one flicker: green skin by her cheek
T_GLIMPSE = at('n7', 0.72)


def S_breath(t, u):
    if T_GLIMPSE <= t < T_GLIMPSE + 0.17:
        a = compose('skin', (540, 960, 1.0), [P('skin'), P('haru')])
        glow(a, 300, 1100, 500, (255, 240, 200), 0.3, (540, 960, 1.0))
        return grade(a, t, vig=0.7, tint=(0.95, 1.05, 0.95), contrast=1.2) * 0.75
    return BLACK


# ---------------------------------------------------------------- n8: by feel: the back of the door, the keys, the grey tags
def S_inside(t, u):
    cam = lerp3((560, 1300, 1.3), (560, 1330, 1.6), ease(min(1, u / 4)))
    j = flick(t, 2, 6)
    a = compose('inside', cam, [P('door'), P('keys', rot=3 * (1 if j else -1), pivot=(560, 1350)), P('hands', dx=2 * j)])
    glow(a, 700, 1000, 200, (200, 210, 230), 0.18, cam)                          # a sliver of light from the crack
    return grade(a, t, vig=0.7, tint=DIM, contrast=1.15) * 0.42


# ---------------------------------------------------------------- n9: she picks one: key 12 turns; the door opens on light
T_TURN12 = st('n9') + 0.2; T_LIGHT = en('n9') + 0.45


def S_pick(t, u):
    if t >= T_LIGHT: return WHITE * (1 - ramp(t, T_LIGHT + 0.3, T_LIGHT + 0.9)) + chair_shot(t) * ramp(t, T_LIGHT + 0.3, T_LIGHT + 0.9)
    cam = (540, 960, 1.2)
    r = held(t, T_TURN12, T_TURN12 + 0.7, 3) * 90
    a = compose('lock', cam, [P('plate'), P('key12', rot=r, pivot=(540, 930))])
    lit = ramp(t, T_LIGHT - 0.5, T_LIGHT)                                       # light floods through the crack: we see the red cross
    glow(a, 600, 960, 600, (255, 250, 235), 0.2 + 0.7 * lit, cam)
    return grade(a, t, vig=0.75, tint=DIM, contrast=1.1) * (0.4 + 0.6 * lit)


# ---------------------------------------------------------------- n10: "I got out": the same chair, Haru in it
T_BLACK = en('n10') + 2.2


def chair_shot(t):
    u = t - T_LIGHT
    cam = lerp3((540, 900, 1.25), (540, 760, 1.6), ease(min(1, u / 6)))
    j = flick(t, 2, 10)
    a = compose('chair', cam, [P('wall'), P('chair'), P('haru', dx=3 * j, dy=-2 * j), P('straps')])
    glow(a, 540, 200, 400, (255, 240, 210), 0.3, cam)
    return grade(a, t, vig=0.78, tint=(1.0, 0.98, 0.94), shake=3)


def S_chair(t, u):
    if t >= T_BLACK: return BLACK
    return chair_shot(t)


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.2:
        d.text((W // 2, 820), 'RULE 004', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER LET YOUR', 'LIGHT GO OUT.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


SHOTS = [
    (0.0, 'S_file'), (T_ALIVE, 'S_door'), (T_KEYS, 'S_keys'), (st('n2') - 0.2, 'S_hand'), (st('n3') - 0.2, 'S_man'),
    (st('n4') - 0.2, 'S_lock'), (T_OPEN, 'S_open'), (st('n5') - 0.2, 'S_in'), (st('n6') - 0.2, 'S_dies'), (T_DIE, 'S_breath'),
    (st('n8') - 0.3, 'S_inside'), (st('n9') - 0.2, 'S_pick'), (T_LIGHT + 0.9, 'S_chair'), (T_BLACK + 0.2, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.5 for a, fn in SHOTS] + [0.0, T_STAMP + 0.3, T_OPEN + 1.2, T_OPEN + 2.6, T_SLAM + 0.1, T_DIE - 0.3, T_GLIMPSE + 0.05, T_LIGHT - 0.2, T_LIGHT + 2, END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
