"""The paper animator for "One Bubble" (after SCP-006, Fountain of Youth): pieces from sets.py in held steps.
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


COOL = (0.9, 0.95, 1.06); WARM = (1.06, 0.98, 0.88); DIM = (0.86, 0.9, 1.0); AQUA = (0.88, 1.02, 1.04)
import importlib.util                                                                       # our sets.py, under its own name (puppet imports another 'sets')
_sp = importlib.util.spec_from_file_location('sp_sets', os.path.join(HERE, 'sets.py')); SK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SK)
SPRING_C, NOZZ, PORT, GLOVE_SEAM, COUNCIL, BOSS = SK.SPRING_C, SK.NOZZ, SK.PORT, SK.GLOVE_SEAM, SK.COUNCIL, SK.BOSS
RED = (255, 40, 30); SPRINGG = (90, 255, 220)


def W_(w): return [x for x in json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8')) if x[0].lower().startswith(w)]


# ---------------------------------------------------------------- n1: the file; push into the photo; the spring comes alive; the stamp
T_LEAF = 2.3; T_TOUCH = 3.5; T_GREEN = W_('safe')[0][1]; T_STAMP = W_('burns')[0][1] - 0.05


def S_file(t, u):
    x = ease(ramp(t, 0.5, 1.9)); cam = lerp3((540, 900, 1.05), (783, 720, 3.2), x)
    a = compose('file', cam, [P('page'), P('photo')]); glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92))
    if t > 1.6: a = a * (1 - ramp(t, 1.6, 1.95)) + spring_alive(t) * ramp(t, 1.6, 1.95)
    return a


def spring_water(a, t, cam, k=1.0):
    glow(a, SPRING_C[0], SPRING_C[1] + 20, 260, SPRINGG, 0.45 * k * (0.9 + 0.1 * flick(t, 2, 3)), cam)
    glow(a, SPRING_C[0], SPRING_C[1] - 300, 700, (120, 200, 180), 0.12 * k, cam)


def spring_alive(t):
    cam = lerp3((540, 1180, 1.6), (600, 1220, 2.1), ease(ramp(t, 1.6, T_STAMP)))
    m = ease(held(t, T_LEAF, T_TOUCH, 6)); lx, ly = lerp(380, 0, m), lerp(-300, 0, m)         # the dead leaf drifts down onto the water
    g = held(t, T_GREEN - 0.6, T_GREEN + 0.2, 4); bob = 4 * math.sin(t * 3)
    rs = 1 + 0.25 * ((t * 0.6) % 1)
    a = compose('spring', cam, [P('ground'), P('rings', s=rs, pivot=SPRING_C, alpha=0.6), P('leaf_dead', dx=lx, dy=ly + bob, rot=-20 * (1 - m), pivot=(700, 1236), alpha=1 - g),
                                P('leaf_green', dx=lx, dy=ly + bob, pivot=(700, 1236), alpha=g)])
    spring_water(a, t, cam)
    if g > 0: glow(a, 700, 1236, 90, (140, 255, 140), 0.4 * g * (1 - ramp(t, T_GREEN + 0.4, T_GREEN + 1.4)), cam)
    return grade(a, t, vig=0.8, tint=AQUA)


def S_stamp(t, u):
    cam = lerp3((540, 1080, 1.25), (540, 1200, 1.45), ease(min(1, u / 1.5)))
    k = ramp(t, T_STAMP, T_STAMP + 0.12)
    a = compose('file', cam, [P('page'), P('photo'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1260), alpha=k)])
    glow(a, 540, 900, 700, (255, 220, 170), 0.12, cam)
    return grade(a, t, vig=0.82, tint=(1.0, 0.97, 0.92), shake=12 if 0 <= t - T_STAMP - 0.12 < 0.25 else 0)


# ---------------------------------------------------------------- n2: the plant at dusk; the floodlights come on
T_FLOOD = W_('plant')[0][1]


def S_plant(t, u):
    cam = lerp3((540, 1000, 1.0), (560, 900, 1.25), ease(min(1, u / 3)))
    a = compose('plant', cam, [P('yard')])
    if t >= T_FLOOD:
        for x in (160, 920): glow(a, x, 560, 70, (255, 250, 220), 0.9, cam); glow(a, x, 900, 420, (220, 220, 200), 0.18, cam)
    return grade(a, t, vig=0.8, tint=(1.02, 0.96, 1.0))


# ---------------------------------------------------------------- n3: the briefing; the hidden O5 tab
T_TAB = W_('dead')[0][1]


def S_brief(t, u):
    cam = lerp3((540, 820, 1.15), (690, 1420, 1.8), ease(ramp(t, T_TAB - 0.6, en('n3') + 0.2)))
    a = compose('brief', cam, [P('desk'), P('tab', dy=50 * held(t, T_TAB, T_TAB + 0.5, 3)), P('board')])
    glow(a, 540, 600, 700, (255, 230, 190), 0.14, cam)
    return grade(a, t, vig=0.82, tint=WARM)


# ---------------------------------------------------------------- n4: the test pool: she hangs still; the camera searches her suit
def S_pool(t, u):
    k = ease(ramp(t, st('n4') + 0.3, W_('bubble')[0][1]))
    cam = lerp3((540, 560, 2.2), (520, 1050, 1.6), k) if t < W_('leak')[0][1] else lerp3((520, 1050, 1.6), (540, 900, 1.15), ease(ramp(t, W_('leak')[0][1], en('n4') + 0.4)))
    bob = 6 * math.sin(t * 1.3)
    a = compose('pool', cam, [P('tank'), P('haru', dy=bob, rot=1.2 * math.sin(t * 0.9))])
    glow(a, 540, 100, 700, (200, 255, 250), 0.2, cam)
    return grade(a, t, vig=0.78, tint=AQUA)


# ---------------------------------------------------------------- n5: the spring at last: she lowers the sample in, waist-deep
def S_dive(t, u):
    cam = lerp3((540, 1100, 1.15), (540, 1060, 1.6), ease(min(1, u / 3)))
    sink = 40 * held(t, W_('filling')[0][1], W_('filling')[0][1] + 1.2, 4)
    a = compose('spring', cam, [P('ground'), P('rings', s=1 + 0.2 * ((t * 0.5) % 1), pivot=SPRING_C, alpha=0.5), P('haru', dy=sink), P('water_front')])
    spring_water(a, t, cam)
    for i, x0 in enumerate((240, 860)):                                                           # the guards' torches above, sweeping
        x = x0 + 120 * math.sin(t * 0.7 + i * 2); glow(a, x, 400, 240, (255, 250, 220), 0.22, cam)
    return grade(a, t, vig=0.78, tint=AQUA)


# ---------------------------------------------------------------- n6: the bubble from her glove; HOLD on her visor
T_BUB = W_('bubble')[1][1]; T_VISOR = W_('glove')[0][1]


def S_glove(t, u):
    cam = lerp3((560, 1060, 1.3), (590, 960, 1.55), ease(min(1, u / 2.4)))
    jig = 2 * flick(t, 2, 6)
    pcs = [P('water'), P('hand', dx=jig)]
    if t >= T_BUB:
        k = ramp(t, T_BUB, T_VISOR + 0.2); pcs.append(P('bubble', dx=12 * math.sin(k * 9), dy=-700 * k ** 1.4, s=0.9 + 0.6 * min(1, k * 4), pivot=GLOVE_SEAM))
    a = compose('glove', cam, pcs); glow(a, 540, 100, 800, (200, 255, 250), 0.18, cam)
    if t >= T_BUB: k = ramp(t, T_BUB, T_VISOR + 0.2); glow(a, GLOVE_SEAM[0] + 12 * math.sin(k * 9), GLOVE_SEAM[1] - 700 * k ** 1.4, 60, (220, 255, 255), 0.35, cam)
    return grade(a, t, vig=0.75, tint=AQUA)


def S_visor(t, u):
    cam = lerp3((540, 800, 1.6), (540, 790, 1.9), ease(min(1, u / 1.3)))
    a = compose('visor', cam, [P('water'), P('haru_wide', dy=3 * math.sin(t * 2))])
    if flick(t, 2, 4): glow(a, 540, 300, 900, RED, 0.2, cam)                                        # the alarm, through the water
    return grade(a, t, vig=0.72, tint=AQUA, shake=4 if u < 0.25 else 0)


# ---------------------------------------------------------------- n7: the burn room; the grate; the ash
T_FLOOR = W_('floor')[0][1]


def burn_light(a, t, cam, bulb=True):
    if bulb and flick(t, 2, 3): glow(a, 880, 360, 60, RED, 0.9, cam); glow(a, 700, 600, 600, RED, 0.12, cam)
    glow(a, 470, 200, 600, (220, 230, 240), 0.12, cam)


def S_burn(t, u):
    if t < T_FLOOR: cam = lerp3((540, 960, 1.0), (520, 900, 1.15), ease(min(1, u / 2.5)))
    else: cam = lerp3((520, 900, 1.15), (540, 1700, 1.7), ease(ramp(t, T_FLOOR, T_FLOOR + 1.3)))
    a = compose('burn', cam, [P('room'), P('haru_wide')])
    burn_light(a, t, cam)
    return grade(a, t, vig=0.8, tint=DIM, shake=10 if u < 0.25 else 0)


# ---------------------------------------------------------------- n8: the scar fades; the colour comes back into her face
T_SCAR = W_('scar')[0][1]; T_BREATHE = W_('breathe')[0][1] - 0.15


def S_hand(t, u):
    cam = lerp3((460, 1100, 1.25), (440, 1060, 1.7), ease(min(1, u / 4)))
    f = held(t, T_SCAR, T_SCAR + 1.0, 5)
    a = compose('hand', cam, [P('hand', dy=2 * flick(t, 2, 8)), P('scar', alpha=1 - f)])
    if 0 < f < 1: glow(a, 440, 1060, 90, (255, 230, 200), 0.3, cam)
    glow(a, 600, 700, 600, (255, 230, 200), 0.12, cam)
    return grade(a, t, vig=0.75, tint=WARM)


FACE = (470, 560)


def S_face(t, u):
    cam = lerp3((470, 600, 2.8), (470, 545, 3.6), ease(ramp(t, T_BREATHE, W_('heads')[1][1])))
    f = 'haru_tears' if t < st('n9') else 'haru_wide'
    a = compose('burn', cam, [P('room'), P(f, dy=-6 * math.sin(t * 1.6) * (t < st('n9')))])
    glow(a, 470, 560, 60, (255, 150, 140), 0.18, cam)                                            # colour in her cheeks
    burn_light(a, t, cam)
    return grade(a, t, vig=0.75, tint=DIM)


# ---------------------------------------------------------------- n9: the heads of the Foundation: shadows, grinning; one drinks and straightens
T_O5 = W_('heads')[1][1] - 0.1; T_DRINK = W_('drink')[0][1]; T_YOUNG = W_('never')[-1][1]


def S_o5(t, u):
    cam = lerp3((540, 1000, 1.0), (560, 900, 1.25), ease(min(1, u / 3.2)))
    d = held(t, T_DRINK, T_DRINK + 0.5, 3)
    boss = 'boss_young' if t >= T_YOUNG else 'boss_old'
    lift = -90 if t >= T_YOUNG else 0
    can = P('can', dx=lerp(0, -150, d), dy=lerp(0, 120, d) + lift, rot=lerp(0, 70, d), pivot=(BOSS[0] + 230, BOSS[1] - 210))
    a = compose('o5', cam, [P('room'), P('council'), P(boss), can, P('table')])
    for x, y, s in COUNCIL: glow(a, x, y - 20, 70 * s, (255, 255, 255), 0.25, cam)
    if T_YOUNG <= t < T_YOUNG + 0.25: a = a * 0.4 + 160
    return grade(a, t, vig=0.8, tint=(0.96, 0.98, 1.04), shake=6 if T_YOUNG <= t < T_YOUNG + 0.2 else 0)


# ---------------------------------------------------------------- n10: the guard at the porthole; the click; the flames; black; the spring alone
T_CLICK = W_('terminated')[0][1] + 0.1; T_FIRE = T_CLICK + 1.0; T_BLACK = T_FIRE + 1.9
T_ALONE = T_BLACK + 0.5; T_CARD = END - 1.5


def S_end(t, u):
    if t >= T_BLACK: return BLACK
    if t < T_CLICK: cam = lerp3((620, 900, 1.25), (800, 820, 1.6), ease(min(1, u / 1.2)))          # the guard, his hand on the switch
    else: cam = lerp3((470, 640, 1.6), (470, 545, 3.4), ease(ramp(t, T_CLICK, T_BLACK)))            # the slow push on her face
    pilot = t >= T_CLICK + 0.15; fire = ramp(t, T_FIRE, T_FIRE + 0.8)
    face = 'haru_shut' if t >= T_CLICK + 0.6 else 'haru_wide'
    a = compose('burn', cam, [P('room'), P('guard', alpha=ramp(t, st('n10') - 0.1, st('n10') + 0.4)), P(face),
                              P('pilot', alpha=1.0 if pilot and fire < 1 else 0), P('fire', alpha=fire, s=0.6 + 0.4 * fire + 0.05 * flick(t, 2, 12), pivot=(540, 960))])
    burn_light(a, t, cam, bulb=t < T_CLICK)
    if pilot:
        for x, y in NOZZ: glow(a, x, y, 60, (110, 170, 255), 0.6, cam)
    if fire > 0:
        glow(a, 470, 700, 900, (255, 140, 40), 0.6 * fire, cam); glow(a, 470, 560, 200, (255, 200, 120), 0.5 * fire, cam)
        a = a * (1 - 0.8 * ramp(t, T_FIRE + 0.8, T_BLACK)) + np.array([255, 120, 30], np.float32) * 0.8 * ramp(t, T_FIRE + 0.8, T_BLACK)
    return grade(a, t, vig=0.78, tint=DIM if fire == 0 else WARM, shake=6 if 0 <= t - T_CLICK < 0.2 else 0)


def S_alone(t, u):
    cam = lerp3((540, 1220, 1.7), (540, 1240, 2.0), ease(min(1, u / 2.2)))
    k = ramp(t, T_ALONE + 0.5, T_CARD - 0.1)
    a = compose('spring', cam, [P('ground'), P('rings', s=1 + 0.2 * ((t * 0.4) % 1), pivot=SPRING_C, alpha=0.4),
                                P('bubble', dy=-160 * k, s=2.2, alpha=1 - ramp(k, 0.85, 1.0), pivot=(SPRING_C[0], 1244)) if t > T_ALONE + 0.5 else None])
    spring_water(a, t, cam, 0.8)
    return grade(a, t, vig=0.7, tint=AQUA) * lerp(0.0, 0.8, ramp(t, T_ALONE, T_ALONE + 0.6))


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.15:
        d.text((W // 2, 820), 'RULE 006', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER LET IT', 'TOUCH YOU.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


SHOTS = [
    (0.0, 'S_file'), (T_STAMP, 'S_stamp'), (st('n2') - 0.1, 'S_plant'), (st('n3') - 0.1, 'S_brief'), (st('n4') - 0.1, 'S_pool'),
    (st('n5') - 0.1, 'S_dive'), (st('n6') - 0.1, 'S_glove'), (T_VISOR, 'S_visor'), (st('n7') - 0.1, 'S_burn'), (st('n8') - 0.1, 'S_hand'),
    (T_BREATHE, 'S_face'), (T_O5, 'S_o5'), (st('n10') - 0.1, 'S_end'), (T_ALONE, 'S_alone'), (T_CARD, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.5 for a, fn in SHOTS] + [1.8, T_TOUCH, T_GREEN + 0.5, T_STAMP + 0.5, T_FLOOD + 0.3, T_TAB + 0.6, W_('bubble')[0][1], T_BUB + 0.8,
                                                    T_FLOOR + 1.4, T_SCAR + 1.2, T_DRINK + 0.5, T_YOUNG + 0.4, T_CLICK + 0.4, T_FIRE + 0.4, T_FIRE + 1.2, T_ALONE + 1.5, END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
