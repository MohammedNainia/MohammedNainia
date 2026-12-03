"""The paper animator for "Don't Let Go" (after SCP-002, The Living Room): pieces from sets.py in held steps (8 a second).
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




COOL = (0.92, 0.96, 1.06); LAMP = (1.08, 0.98, 0.84); RED = (1.25, 0.32, 0.28)


def breathe(t, amp=0.018, per=3.2): return 1 + amp * math.sin(step(t) * 2 * math.pi / per)


# ---------------------------------------------------------------- n1: the file, the stamp, push into the photo; it comes alive
T_STAMP = 1.25
T_PHOTO = 2.2                                                          # push into the photo starts
T_ALIVE = 3.3                                                          # the photo becomes the room


def S_file(t, u):
    x = ease(ramp(t, T_PHOTO, T_ALIVE)); cam = lerp3((540, 900, 1.05), (778, 712, 3.4), x)
    k = ramp(t, T_STAMP - 0.12, T_STAMP)
    pcs = [P('page'), P('photo'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1220), alpha=k * (1 - ramp(t, T_PHOTO, T_PHOTO + 0.6))) if t >= T_STAMP - 0.12 else None]
    a = compose('file', cam, pcs)
    glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92), shake=12 if 0 <= t - T_STAMP < 0.25 else 0)
    if t > T_ALIVE - 0.35: a = a * (1 - ramp(t, T_ALIVE - 0.35, T_ALIVE)) + lump_shot(t, (540, 1030, 2.4), False) * ramp(t, T_ALIVE - 0.35, T_ALIVE)
    return a


def lump_pieces(t, hands=True, led=True, swell=0.0):
    b = breathe(t) + swell
    return [P('wall'), P('body', sy=b, sx=1 + (b - 1) * 0.5, pivot=(540, 1400)), P('hatch', sy=b, sx=1 + (b - 1) * 0.5, pivot=(540, 1400)),
            P('cable'), P('led') if led else None, P('hands') if hands else None]


def lump_shot(t, cam, hands=True, led=True, tint=COOL, swell=0.0, leak=0.35):
    a = compose('lump', cam, lump_pieces(t, hands, led, swell))
    glow(a, 540, 1030, 190, (255, 200, 120), leak + 0.05 * flick(t, 2, 3), cam)             # lamplight round the seal
    glow(a, 470, 520, 260, (255, 200, 180), 0.12, cam)
    return grade(a, t, vig=0.86, tint=tint)


def S_lump(t, u):                                                      # alive: it swells once, then pull back to the joined hands
    sw = 0.05 * math.sin(math.pi * ramp(t, T_ALIVE, T_ALIVE + 0.9))
    x = ease(ramp(t, T_ALIVE + 0.6, st('n2') - 0.2)); cam = lerp3((540, 1030, 2.4), (540, 1180, 1.0), x)
    return lump_shot(t, cam, True, True, COOL, sw)


# ---------------------------------------------------------------- n2: Portugal; three men, then nobody
T_NEXT = at('n2', 0.66)                                                # "Nobody came out"


def S_village(t, u):
    k = ease(ramp(t, T_NEXT - 0.3, T_NEXT))
    cam = lerp3((540, 660, 1.35), (540, 1360, 1.35), k) if t < T_NEXT + 0.2 else lerp3((540, 1360, 1.35), (640, 1400, 1.6), ease(ramp(t, T_NEXT + 0.2, st('n3'))))
    a = compose('village', cam, [P('ph0'), P('ph1', dy=lerp(-1600, 0, k)) if t >= T_NEXT - 0.3 else None])
    return grade(a, t, vig=0.88, tint=(1.04, 0.96, 0.86))


# ---------------------------------------------------------------- n3: the order; the room under a tarp at night
T_TRUCK = at('n3', 0.58)                                               # "Then take the room home"


def S_order(t, u):
    cam = lerp3((540, 760, 1.25), (560, 1200, 1.5), ease(min(1, u / (T_TRUCK - st('n3')))))
    a = compose('order', cam, [P('page')])
    return grade(a, t, vig=0.86, tint=(1.0, 0.98, 0.92), shake=6 if 0 <= t - at('n3', 0.3) < 0.2 else 0)


def S_truck(t, u):
    cam = lerp3((500, 1200, 1.3), (440, 1160, 1.5), ease(min(1, u / 2.2)))
    jig = 4 * flick(t, 2, 6)
    a = compose('truck', cam, [P('road'), P('tarp', dy=-jig, sy=breathe(t, 0.035, 2.0), pivot=(450, 1334)), P('truck', dy=-jig)])
    glow(a, 1030, 1300, 150, (255, 240, 200), 0.5, cam)
    return grade(a, t, vig=0.88, tint=COOL)


# ---------------------------------------------------------------- n4: the light round the seal; the radio inside
def S_side(t, u):
    cam = lerp3((620, 1000, 1.6), (560, 1030, 2.0), ease(min(1, u / 5)))
    return lump_shot(t, cam, False, True, COOL, 0, 0.45 + 0.1 * ramp(t, st('n4'), en('n4')))


# ---------------------------------------------------------------- n5: the inventory; the empty slot 8
def S_board(t, u):
    T8 = en('n5') - 0.4
    if t < T8: cam = lerp3((300, 450, 1.7), (800, 1000, 1.7), ease(min(1, u / (T8 - st('n5') + 0.2))))
    else: cam = lerp3((800, 1000, 1.7), (565, 1250, 2.3), ease(ramp(t, T8, st('n6') - 0.2)))
    pcs = [P('cork')] + [P('p%d' % i) for i in range(7)] + [P('empty')]
    a = compose('board', cam, pcs)
    glow(a, 540, 900, 800, (255, 230, 190), 0.1, cam)
    return grade(a, t, vig=0.86, tint=(1.02, 0.98, 0.92))


# ---------------------------------------------------------------- n6: what it ignores; the rule; the power
T_GRIP = at('n6', 0.37)                                                # "So: never be alone"
T_CABLE = at('n6', 0.78)                                               # "And keep the power on"


def S_tests(t, u):
    cam = lerp3((600, 1150, 1.25), (620, 1150, 1.4), ease(min(1, u / 3)))
    a = compose('tests', cam, [P('wall'), P('cage'), P('gurney')])
    glow(a, 120, 860, 140, (255, 200, 120), 0.3, cam)
    return grade(a, t, vig=0.86, tint=COOL)


def S_grip(t, u):
    cam = lerp3((540, 980, 1.2), (540, 970, 1.4), ease(min(1, u / 2.5)))
    a = compose('grip', cam, [P('grip', rot=0.6 * flick(t, 2, 4), pivot=(540, 980))])
    return grade(a, t, vig=0.86, tint=COOL)


def S_cable(t, u):
    cam = lerp3((900, 1300, 2.0), (870, 1240, 2.6), ease(min(1, u / 2.5)))
    a = lump_shot(t, cam, False, flick(t, 2, 2) == 0, COOL, 0, 0.25)
    return a


# ---------------------------------------------------------------- n7: the power dies; the radio plays on; the red bulb
T_CUT = at('n7', 0.82)                                                 # "died"
T_RED = T_CUT + 0.55


def red_lump(t, cam, k):
    a = compose('lump', cam, lump_pieces(t, False, False))
    glow(a, 960, 180, 300, (255, 60, 50), 0.6, cam)
    a = grade(a, t, vig=0.8, tint=RED, contrast=1.2) * (0.18 + 0.3 * k)
    return a


def S_cut(t, u):
    if t < T_CUT:
        cam = lerp3((540, 1100, 1.2), (540, 1060, 1.3), ease(min(1, u / 2)))
        return lump_shot(t, cam, False, True)
    if t < T_RED: return BLACK
    pulse = 0.5 + 0.5 * math.sin((t - T_RED) * 2 * math.pi / 1.4)
    return red_lump(t, (540, 1060, 1.3), pulse)


# ---------------------------------------------------------------- n8: her glove, empty; the hand of braided hair finds it
T_SLIP = at('n8', 0.42)                                                # "slipped away"
T_FOUND = at('n8', 0.92)                                               # "found mine"


def S_dark(t, u):
    pulse = 0.5 + 0.5 * math.sin((t - T_RED) * 2 * math.pi / 1.4)
    cam = lerp3((540, 1300, 1.2), (540, 1200, 1.45), ease(min(1, u / 5)))
    d = held(t, T_SLIP + 0.3, T_FOUND, 14)
    shake = 5 if T_SLIP < t < T_SLIP + 1.0 else 0
    a = compose('dark', cam, [P('glove', rot=lerp(0, -4, ramp(t, T_SLIP - 0.4, T_SLIP)), pivot=(540, 1900)),
                              P('hair', dy=lerp(-1200, 360, d), sx=lerp(1.0, 0.86, ramp(t, T_FOUND - 0.2, T_FOUND + 0.3)), pivot=(540, 1300)) if t > T_SLIP + 0.3 else None])
    glow(a, 540, 1100, 800, (255, 40, 30), 0.25 + 0.25 * pulse, cam)
    if t > T_SLIP + 0.3: glow(a, 540, lerp(-300, 1260, d), 380, (255, 120, 90), 0.35 + 0.2 * pulse, cam)   # the red light catches the hair hand
    return grade(a, t, vig=0.78, tint=RED, contrast=1.15, shake=shake) * (0.6 + 0.3 * pulse)


# ---------------------------------------------------------------- n9: her face only, eyes shut, being led
def S_led(t, u):
    cam = lerp3((540, 820, 1.1), (540, 760, 1.4), ease(min(1, u / 2.4)))
    a = compose('haru', cam, [P('body', dx=-3 * flick(t, 2, 4)), P('f_shut', dx=-3 * flick(t, 2, 4))])
    w = ramp(t, st('n9'), en('n9') + 0.3)
    glow(a, 760, 700, 600, (255, 190, 120), 0.1 + 0.4 * w, cam)
    a = grade(a, t, vig=0.8, tint=lerp3(RED, LAMP, w), contrast=1.1)
    return a * (0.5 + 0.5 * w)


# ---------------------------------------------------------------- n10: the lights; her frozen face, then the room
T_ROOM = at('n10', 0.75)


def room_pieces(stage=None, chair='chair'):
    return [P('wall'), P('net'), P('lamp'), P('tv'), P('radio'), P('rug'), P(chair), P(stage) if stage else None,
            P('toys'), P('plant'), P('beanbag')]


def room_glow(a, t, cam):
    glow(a, 150, 650, 260, (255, 210, 150), 0.55 + 0.04 * flick(t, 2, 3), cam)
    glow(a, 870, 1180, 120, (170, 230, 220), 0.25, cam)


def S_lit(t, u):
    if t >= T_ROOM:
        cam = lerp3((540, 1120, 1.0), (540, 1150, 1.12), ease(ramp(t, T_ROOM, at('n11', 0.3))))
        a = compose('room', cam, room_pieces('h0')); room_glow(a, t, cam)
        return grade(a, t, vig=0.85, tint=LAMP)
    cam = (540, 760, 1.4)
    a = compose('haru', cam, [P('body'), P('f_wide')])
    glow(a, 540, 600, 700, (255, 210, 150), 0.45, cam)
    return grade(a, t, vig=0.8, tint=LAMP, contrast=1.1)


# ---------------------------------------------------------------- n11: through the window; then she becomes the chair
T_WIN = at('n11', 0.3)
T_MELT = at('n11', 0.78)
STAGES = ['h0', 'h1', 'h2', 'h3', 'h4', None]
T_END = T_MELT + 0.6 * len(STAGES)                                   # the chair alone
T_SLOT = T_END + 0.55                                                # the flash: slot 8
T_BLACK = T_SLOT + 0.6


def S_window(t, u):
    cam = lerp3((540, 1000, 1.0), (540, 980, 1.12), ease(min(1, u / 3)))
    x = u / (T_MELT - T_WIN)
    pcs = [P('out'), P('s0', dx=lerp(-260, 220, x), dy=-6 * flick(t, 2, 4)), P('s1', dx=lerp(-120, 340, x * 0.9), dy=-6 * flick(t + 0.25, 2, 4)),
           P('frame'), P('net')]
    a = compose('window', cam, pcs)
    glow(a, 540, 900, 650, (150, 165, 200), 0.3, cam)                    # the outside, cold and grey
    for i, (x0, x1) in enumerate(((-260, 220), (-120, 340))):
        hx = 380 + i * 300 + 200 + lerp(x0, x1, x * (0.9 if i else 1))
        glow(a, hx, 1070, 70, (255, 250, 220), 0.6, cam); glow(a, hx + 160, 1140, 200, (255, 240, 200), 0.25, cam)
    return grade(a, t, vig=0.85, tint=lerp3(COOL, LAMP, 0.4))


def S_melt(t, u):
    i = min(len(STAGES) - 1, int((t - T_MELT) / 0.6))
    cam = lerp3((540, 1250, 1.5), (540, 1050, 1.9), ease(ramp(t, T_MELT, T_END + 0.3)))
    st_ = STAGES[i]
    a = compose('room', cam, room_pieces(st_, 'chair_end' if st_ is None else 'chair'))
    room_glow(a, t, cam)
    a = grade(a, t, vig=0.82, tint=LAMP, shake=3 if (t - T_MELT) % 0.6 < 0.08 else 0)
    if t >= T_SLOT - 0.08:
        w = ramp(t, T_SLOT - 0.08, T_SLOT); a = a * (1 - w) + WHITE * w
    return a


def S_slot(t, u):                                                      # the flash: the board, slot 8 is no longer empty
    if t >= T_BLACK: return BLACK
    cam = lerp3((565, 1250, 2.3), (565, 1250, 2.5), ease(min(1, u / 0.6)))
    a = compose('board', cam, [P('cork')] + [P('p%d' % i) for i in range(9) if i != 7])
    a = grade(a, t, vig=0.86, tint=(1.02, 0.98, 0.92))
    w = 1 - ramp(t, T_SLOT, T_SLOT + 0.15)
    return a * (1 - w) + WHITE * w


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.2:
        d.text((W // 2, 820), 'RULE 002', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER LET GO', 'OF THE HAND.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


SHOTS = [
    (0.0, 'S_file'), (T_ALIVE, 'S_lump'), (st('n2') - 0.2, 'S_village'), (st('n3') - 0.2, 'S_order'), (T_TRUCK, 'S_truck'),
    (st('n4') - 0.2, 'S_side'), (st('n5') - 0.2, 'S_board'), (st('n6') - 0.2, 'S_tests'), (T_GRIP, 'S_grip'), (T_CABLE, 'S_cable'),
    (st('n7') - 0.2, 'S_cut'), (st('n8') - 0.4, 'S_dark'), (st('n9') - 0.2, 'S_led'), (st('n10') - 0.1, 'S_lit'),
    (T_WIN, 'S_window'), (T_MELT, 'S_melt'), (T_SLOT, 'S_slot'), (T_BLACK + 0.15, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.5 for a, fn in SHOTS] + [0.0, T_STAMP + 0.3, T_ALIVE + 0.4, T_NEXT + 0.4, T_RED + 0.6, T_FOUND, T_MELT + 1.3, T_MELT + 2.5, END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
