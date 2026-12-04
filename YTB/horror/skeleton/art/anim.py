"""The paper animator for "Never Think of a Lock" (after SCP-005, Skeleton Key): pieces from sets.py in held steps.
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
import importlib.util                                                                       # our sets.py, under its own name (puppet imports another 'sets')
_sp = importlib.util.spec_from_file_location('sk_sets', os.path.join(HERE, 'sets.py')); SK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SK)
CASE_LED, PAD_LED, TEST_PAD_LED, CELL_LED, LINE_Y, corridor_lights = SK.CASE_LED, SK.PAD_LED, SK.TEST_PAD_LED, SK.CELL_LED, SK.LINE_Y, SK.corridor_lights
RED, GREEN = (255, 40, 30), (60, 255, 110)


def led(a, p, on_green, cam, r=26, k=0.9):
    glow(a, p[0], p[1], r, GREEN if on_green else RED, k, cam)


def W_(w): return [x for x in json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8')) if x[0].lower().startswith(w)]


# ---------------------------------------------------------------- n1: the file; push into the photo; the case unlocks itself; the keypad
T_UNLOCK = 2.94; T_PAD = 5.6; T_SINK = 5.8; T_GREEN1 = 6.45; T_TURN = 7.4


def S_file(t, u):
    x = ease(ramp(t, 0.5, 1.9)); cam = lerp3((540, 900, 1.05), (778, 700, 3.2), x)
    a = compose('file', cam, [P('page'), P('photo')]); glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92))
    if t > 1.6: a = a * (1 - ramp(t, 1.6, 1.95)) + case_shot(t) * ramp(t, 1.6, 1.95)
    return a


def case_shot(t):
    cam = lerp3((560, 980, 1.25), (420, 1000, 1.7), ease(ramp(t, 1.6, T_PAD)))
    lid = held(t, T_UNLOCK + 0.25, T_UNLOCK + 1.1, 4)
    nudge = 4 * held(t, 4.6, 5.0, 2) * (1 if flick(t, 2, 6) else -1) if t < 5.2 else 0
    a = compose('case', cam, [P('podium'), P('key', rot=nudge, pivot=(250, 990)), P('glass'), P('lid', dy=-70 * lid, rot=-4 * lid, pivot=(80, 580))])
    led(a, CASE_LED, t >= T_UNLOCK, cam, 20, 1.0); glow(a, 540, 980, 520, (255, 220, 170), 0.18, cam)
    return grade(a, t, vig=0.8, tint=WARM, shake=6 if 0 <= t - T_UNLOCK < 0.2 else 0)


def S_pad(t, u):
    cam = lerp3((540, 980, 1.25), (540, 960, 1.5), ease(min(1, u / 3)))
    sink = held(t, T_SINK, T_GREEN1, 5) * 560
    turn = 22 * held(t, T_TURN, T_TURN + 0.5, 2)
    a = compose('keypad', cam, [P('wall'), P('key', dy=sink, rot=turn, pivot=(540, 860)), P('pad')])
    led(a, PAD_LED, t >= T_GREEN1, cam, 24, 1.0); glow(a, 540, 900, 420, (220, 230, 255), 0.12, cam)
    return grade(a, t, vig=0.82, tint=COOL)


# ---------------------------------------------------------------- n2: CCTV: the man, every door open behind him
FCAM = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 40)


def S_cctv(t, u):
    cam = lerp3((540, 1000, 1.0), (580, 1220, 1.5), ease(min(1, u / 5.5)))
    a = compose('cctv', cam, [P('hall'), P('man')])
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32); a = np.repeat(lum[..., None], 3, 2) * np.array([0.92, 1.0, 0.94], np.float32)
    a[::4] *= 0.82                                                                           # scanlines
    a += np.random.default_rng(int(step(t, 12) * 12)).normal(0, 12, (H, W, 1)).astype(np.float32)
    if flick(t, 9, 8) == 0: a = a * 0.6 + np.random.default_rng(int(t * 50)).uniform(0, 255, (H, W, 1)).astype(np.float32) * 0.4   # a burst of static
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((60, 70), 'CAM 04   1957-03-11   02:14:%02d' % (int(t * 2) % 60), font=FCAM, fill=(230, 230, 230))
    if flick(t, 2, 2): d.ellipse((990, 70, 1020, 100), fill=(220, 30, 30)); d.text((930, 70), 'REC', font=FCAM, fill=(230, 230, 230), anchor='ra')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1), contrast=1.15)


# ---------------------------------------------------------------- n3: the stamp: REMOVAL = TERMINATION
T_STAMP = W_('termination')[0][1] - 0.05


def S_stamp(t, u):
    cam = lerp3((540, 1080, 1.25), (540, 1200, 1.45), ease(min(1, u / 3)))
    k = ramp(t, T_STAMP - 0.12, T_STAMP)
    a = compose('file', cam, [P('page'), P('photo'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1260), alpha=k) if t >= T_STAMP - 0.12 else None])
    glow(a, 540, 900, 700, (255, 220, 170), 0.12, cam)
    return grade(a, t, vig=0.82, tint=(1.0, 0.97, 0.92), shake=12 if 0 <= t - T_STAMP < 0.25 else 0)


# ---------------------------------------------------------------- n4: the test: the painting stays shut; the keypad turns green
T_PAINT = st('n4'); T_MOVE = W_('there')[0][1] + 0.3; T_TOUCH = W_('lock.')[0][1] - 0.25


def S_test(t, u):
    cam = lerp3((540, 1000, 1.0), (640, 960, 1.3), ease(min(1, u / 5)))
    m = ease(held(t, T_MOVE, T_TOUCH, 5))
    dx, dy = lerp(-500, -22, m), lerp(-450, -250, m)
    jig = 3 * (1 if flick(t, 2, 6) else -1) if t < T_MOVE else 0                               # trying the painting: nothing
    a = compose('test', cam, [P('room'), P('hand', dx=dx + jig, dy=dy)])
    led(a, TEST_PAD_LED, t >= T_TOUCH, cam, 20, 1.0)
    return grade(a, t, vig=0.84, tint=(1.0, 1.0, 1.02))


# ---------------------------------------------------------------- n5, n6: Haru holds it, eyes shut; the door behind her clicks open
T_CLICK = W_('clicked')[0][1] + 0.1


def S_cell(t, u):
    if t < T_CLICK: cam = lerp3((600, 640, 1.5), (600, 600, 2.0), ease(ramp(t, st('n5'), T_CLICK)))     # slow push on her face; hold
    else: cam = lerp3((600, 600, 2.0), (420, 820, 1.25), ease(ramp(t, T_CLICK + 0.1, T_CLICK + 0.5)))
    o = held(t, T_CLICK + 0.15, T_CLICK + 0.75, 5)
    face = 'haru_wide' if t >= T_CLICK + 0.15 else 'haru_shut'
    a = compose('cell', cam, [P('wall'), P('door', sx=max(0.1, 1 - 0.9 * o), pivot=(40, 900)), P(face)])
    led(a, CELL_LED, t >= T_CLICK, cam, 18, 1.0); glow(a, 600, 300, 500, (240, 245, 255), 0.15, cam)
    return grade(a, t, vig=0.82, tint=(0.98, 1.0, 1.02), shake=8 if 0 <= t - T_CLICK < 0.2 else 0)


# ---------------------------------------------------------------- n7: down the corridor every light goes green, faster and faster
LIGHTS = corridor_lights(); T_L0 = st('n7') + 0.05
T_LIGHTS = []
_t, _d = T_L0, 0.9
for i in range(0, len(LIGHTS), 2): T_LIGHTS += [_t, _t + _d * 0.35]; _t += _d; _d = max(0.18, _d * 0.72)


def S_corr(t, u):
    cam = lerp3((540, 900, 1.0), (540, 840, 1.45), ease(min(1, u / 6)))
    a = compose('corridor', cam, [P('hall')])
    for (x, y, sc), tl in zip(LIGHTS, T_LIGHTS): led(a, (x, y), t >= tl, cam, 14 * sc + 6, 0.95)
    glow(a, 540, 300, 600, (230, 235, 255), 0.08, cam)
    return grade(a, t, vig=0.8, tint=COOL, contrast=1.12)


# ---------------------------------------------------------------- n8: her fist won't open
def S_fist(t, u):
    cam = lerp3((520, 1000, 1.0), (540, 960, 1.25), ease(min(1, u / 3.5)))
    j = flick(t, 2, 12); sq = 1 + 0.012 * (1 if flick(t, 2, 4) else -1)
    a = compose('fist', cam, [P('key', dx=3 * j, dy=-2 * j), P('hand', dx=3 * j, dy=-2 * j, s=sq, pivot=(480, 1300))])
    glow(a, 560, 700, 300, (255, 220, 170), 0.2, cam)
    return grade(a, t, vig=0.75, tint=DIM, contrast=1.15, shake=3)


# ---------------------------------------------------------------- n9: the gate at night: she walks out toward the line
FEET = (540, 1525)


def gate_shot(t, k, cam):
    walk = 'haru%d' % flick(t, 2, 3)
    s = lerp(0.55, 1.0, k); dy = lerp(-470, -50, k)
    a = compose('gate', cam, [P('yard'), P(walk, s=s, dy=dy, pivot=FEET)])
    for x in (120, 960): glow(a, x, 420, 90, (255, 250, 220), 0.8, cam); glow(a, x, 700, 380, (200, 210, 230), 0.18, cam)
    if flick(t, 2, 2): glow(a, 950, 200, 26, RED, 0.9, cam)                                    # the tower's light
    return a


def S_gate(t, u):
    cam = lerp3((540, 1100, 1.0), (540, 1250, 1.15), ease(min(1, u / 5.4)))
    a = gate_shot(t, ease(ramp(t, st('n9'), st('n10') - 0.1)), cam)
    return grade(a, t, vig=0.8, tint=NIGHTT, contrast=1.1)


# ---------------------------------------------------------------- n10: she crosses the line; the dots; her fist opens; black; the shot; the key in the grass
T_CROSS = st('n10') - 0.1; T_DOTS = en('n10') + 0.05; T_OPENH = T_DOTS + 2.0; T_BLACK = T_DOTS + 2.6; T_SHOT = T_BLACK + 0.3
T_GRASS = T_BLACK + 0.6; T_CARD = END - 1.5


def S_cross(t, u):
    cam = lerp3((540, 1300, 1.3), (540, 1380, 1.5), ease(min(1, u / 1.4)))
    k = 1.0 + 0.08 * held(t, T_CROSS, T_CROSS + 0.8, 2)
    a = compose('gate', cam, [P('yard'), P('haru0', s=k, dy=lerp(-50, 40, ramp(t, T_CROSS, T_CROSS + 0.8)), pivot=FEET)])
    for x in (120, 960): glow(a, x, 420, 90, (255, 250, 220), 0.8, cam)
    if flick(t, 2, 4): glow(a, 540, 400, 900, RED, 0.18, cam)                                   # the alarm wash
    return grade(a, t, vig=0.8, tint=NIGHTT, contrast=1.1)


DOTS = [((470, 1320), (560, 900)), ((640, 1380), (590, 960)), ((520, 1450), (520, 860))]       # each dot climbs from her belly to her chest


def S_dots(t, u):
    if t >= T_BLACK: return BLACK
    cam = lerp3((540, 900, 1.25), (550, 820, 1.55), ease(min(1, u / 2.6)))
    a = compose('dots', cam, [P('bg'), P('haru_open' if t >= T_OPENH else 'haru_fist')])
    if flick(t, 2, 4): glow(a, 540, 300, 900, RED, 0.12, cam)
    for i, (p0, p1) in enumerate(DOTS):
        t0 = T_DOTS + 0.35 + i * 0.5
        if t < t0: continue
        k = ease(held(t, t0, t0 + 1.0, 5)); x, y = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
        glow(a, x, y, 14, (255, 20, 20), 1.0, cam); glow(a, x, y, 44, (255, 40, 30), 0.55, cam)
    return grade(a, t, vig=0.78, tint=NIGHTT, contrast=1.12)


def S_grass(t, u):
    cam = lerp3((470, 1060, 1.3), (450, 1020, 1.5), ease(min(1, u / 1.5)))
    turn = -6 * held(t, T_GRASS + 0.5, T_GRASS + 0.9, 2)
    a = compose('grass', cam, [P('ground'), P('key', rot=turn, pivot=(330, 1040)), P('blades')])
    glow(a, 400, 1020, 380, (190, 200, 230), 0.2, cam)
    return grade(a, t, vig=0.7, tint=NIGHTT, contrast=1.1) * 0.85


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.15:
        d.text((W // 2, 820), 'RULE 005', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER THINK', 'OF A LOCK.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


SHOTS = [
    (0.0, 'S_file'), (T_PAD, 'S_pad'), (st('n2'), 'S_cctv'), (st('n3') - 0.1, 'S_stamp'), (st('n4') - 0.1, 'S_test'),
    (st('n5') - 0.2, 'S_cell'), (st('n7') + 0.3, 'S_corr'), (st('n8') - 0.2, 'S_fist'), (st('n9') - 0.2, 'S_gate'),
    (T_CROSS, 'S_cross'), (T_DOTS, 'S_dots'), (T_GRASS, 'S_grass'), (T_CARD, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.5 for a, fn in SHOTS] + [0.0, 1.8, T_UNLOCK + 1.2, T_GREEN1 + 0.3, T_STAMP + 0.3, T_TOUCH + 0.3, T_CLICK - 0.5, T_CLICK + 1.3,
                                                    T_L0 + 4, T_DOTS + 1.8, T_OPENH + 0.3, T_GRASS + 0.9, END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
