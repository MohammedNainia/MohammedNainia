"""The paper animator for "Never Let It Get Cold" (after SCP-003, the Biological Motherboard): pieces from sets.py in held steps.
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





COOL = (0.92, 0.96, 1.06); WARMG = (1.08, 0.94, 0.86); DARKP = (1.1, 0.82, 0.86)


def pulse(t, per=1.6): return 0.5 + 0.5 * math.sin(step(t) * 2 * math.pi / per)


# ---------------------------------------------------------------- n1: the file, the stamp; into the photo; the board alive
T_STAMP = 1.35; T_PHOTO = 2.1; T_ALIVE = 3.1
T_NAIL = at('n1', 0.6)                                                 # "human fingernails"
PROC_B = (544, 998); PROC_R = (542, 1136); PROC_H = (548, 1265)


def S_file(t, u):
    x = ease(ramp(t, T_PHOTO, T_ALIVE)); cam = lerp3((540, 900, 1.05), (778, 712, 3.4), x)
    k = ramp(t, T_STAMP - 0.12, T_STAMP)
    pcs = [P('page'), P('photo'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1220), alpha=k * (1 - ramp(t, T_PHOTO, T_PHOTO + 0.6))) if t >= T_STAMP - 0.12 else None]
    a = compose('file', cam, pcs)
    glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92), shake=12 if 0 <= t - T_STAMP < 0.25 else 0)
    if t > T_ALIVE - 0.35: a = a * (1 - ramp(t, T_ALIVE - 0.35, T_ALIVE)) + board_shot(t, (544, 998, 2.2)) * ramp(t, T_ALIVE - 0.35, T_ALIVE)
    return a


def board_shot(t, cam, runes=1.0, alive=1.0, power=1.0):
    tw = flick(t, 3, 6) * alive
    a = compose('boardset', cam, [P('tablet'), P('runes', alpha=runes * (0.6 + 0.4 * pulse(t, 2.2))), P('board'),
                                  P('twitch', dx=3 * tw, dy=-2 * tw)])
    glow(a, *PROC_B, 120, (255, 210, 190), (0.35 + 0.25 * pulse(t)) * alive, cam)
    if runes: glow(a, 540, 960, 600, (255, 140, 60), 0.08 * runes, cam)
    return grade(a, t, vig=0.84, tint=WARMG if power else DARKP)


def S_board(t, u):
    if t < T_NAIL - 0.2: cam = lerp3((544, 998, 2.2), (544, 980, 1.3), ease(ramp(t, T_ALIVE, T_NAIL - 0.2)))
    elif t < en('n1') - 0.6: cam = lerp3((544, 980, 1.3), (700, 786, 3.0), ease(ramp(t, T_NAIL - 0.2, T_NAIL + 0.4)))
    else: cam = lerp3((700, 786, 3.0), (544, 990, 1.15), ease(ramp(t, en('n1') - 0.6, en('n1') + 0.2)))
    return board_shot(t, cam)


# ---------------------------------------------------------------- n2: the tablet's runes; the generator at 40
T_DIAL = at('n2', 0.45)


def needle(v): return -(60 - v) * 2.25                                  # degrees from straight up


def dial_shot(t, cam, v, power=1.0):
    a = compose('dial', cam, [P('gen'), P('needle', rot=needle(v), pivot=(540, 760))])
    return grade(a, t, vig=0.85, tint=(1.0, 1.0, 0.96) if power else (0.8, 0.8, 0.86))


def S_tablet(t, u):
    if t < T_DIAL:
        cam = lerp3((540, 960, 1.0), (540, 960, 1.08), ease(min(1, u / 2)))
        return board_shot(t, cam, runes=1.0)
    return dial_shot(t, lerp3((540, 760, 1.25), (540, 760, 1.4), ease(ramp(t, T_DIAL, st('n3')))), 40)


# ---------------------------------------------------------------- n3: the incident photo; the doctor's unfinished sentence
T_PAGE = at('n3', 0.52)


def S_incident(t, u):
    if t < T_PAGE: cam = lerp3((535, 560, 1.55), (535, 540, 1.75), ease(min(1, u / 3)))
    else: cam = lerp3((540, 1250, 1.5), (560, 1390, 1.9), ease(ramp(t, T_PAGE, st('n4'))))
    k = ramp(t, at('n3', 0.8), at('n3', 0.95))
    a = compose('incident', cam, [P('photo'), P('page'), P('underline', sx=max(0.01, k), pivot=(240, 1390), alpha=1.0 if k > 0 else 0)])
    return grade(a, t, vig=0.86, tint=(1.02, 0.97, 0.9))


# ---------------------------------------------------------------- n4: the procedure; then Haru at the board
T_SKIN = at('n4', 0.22); T_ROOM = at('n4', 0.58)


def S_proc(t, u):
    cam = lerp3((540, 900, 1.1), (540, 1000, 1.2), ease(min(1, u / 3)))
    k = ramp(t, T_SKIN - 0.12, T_SKIN)
    a = compose('proc', cam, [P('page'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1460), alpha=k) if t >= T_SKIN - 0.12 else None])
    return grade(a, t, vig=0.86, tint=(1.0, 0.98, 0.94), shake=12 if 0 <= t - T_SKIN < 0.25 else 0)


def room_pieces(t, haru='haru', clock=0, shape=None, arms=0.0, runes=1.0):
    return [P('wall'), P('clock%d' % clock), shape, P('arms', s=lerp(0.2, 1.0, arms), pivot=(540, 1150), alpha=min(1, arms * 3)) if arms > 0 else None,
            P(haru), P('table'), P('runes', alpha=runes * (0.6 + 0.4 * pulse(t, 2.2)))]


def S_room(t, u):
    cam = lerp3((540, 1000, 1.0), (540, 1050, 1.25), ease(min(1, u / 3.5)))
    a = compose('room', cam, room_pieces(t))
    glow(a, *PROC_R, 70, (255, 210, 190), 0.3 + 0.2 * pulse(t), cam)
    glow(a, 540, 300, 700, (200, 220, 255), 0.12, cam)
    return grade(a, t, vig=0.85, tint=COOL)


# ---------------------------------------------------------------- n5: the generator dies: 40, 37, 35; silence
T_DEAD = en('n5') + 0.35


def S_dead(t, u):
    if t >= T_DEAD: return BLACK
    v = 40 if t < at('n5', 0.6) else (37 if t < at('n5', 0.8) else (35 if t < en('n5') + 0.1 else 34))
    a = dial_shot(t, lerp3((540, 760, 1.4), (540, 760, 1.7), ease(min(1, u / 2.5))), v, power=0 if t > at('n5', 0.55) else 1)
    return a * (1 - 0.6 * ramp(t, at('n5', 0.55), T_DEAD))


# ---------------------------------------------------------------- n6: black; clicking; her face in the processor's light
T_FACE = at('n6', 0.45)


def S_dark(t, u):
    if t < T_FACE: return BLACK
    cam = lerp3((540, 1050, 1.0), (540, 980, 1.25), ease(ramp(t, T_FACE, st('n7'))))
    a = compose('face', cam, [P('h_wide', dx=-2 * flick(t, 2, 6))])
    glow(a, 540, 1900, 700, (255, 190, 170), 0.35 + 0.1 * pulse(t), cam)
    a = grade(a, t, vig=0.72, tint=DARKP, contrast=1.2, shake=3)
    return a * (0.35 + 0.25 * ramp(t, T_FACE, T_FACE + 0.8))


# ---------------------------------------------------------------- n7: the glove off; her bare hand on it; hair up her wrist
T_TOUCH = at('n7', 0.45)


def S_hand(t, u):
    cam = lerp3((560, 1180, 1.0), (560, 1230, 1.2), ease(min(1, u / 3.4)))
    gd = held(t, st('n7') - 0.2, T_TOUCH - 0.2, 6)
    hd = held(t, T_TOUCH - 0.5, T_TOUCH, 4)
    tr = ramp(t, T_TOUCH + 0.3, st('n8') - 0.3)
    a = compose('handset', cam, [P('board'), P('runes', alpha=0.15), P('hand', dy=lerp(-500, 0, hd)),
                                 P('traces', sy=max(0.02, tr), pivot=(560, 1240), alpha=1 if tr > 0 else 0),
                                 P('glove', dy=lerp(0, 1500, gd), rot=lerp(0, 40, gd), pivot=(780, 600)) if gd < 1 else None])
    glow(a, *PROC_H, 360, (255, 200, 180), 0.35 + 0.15 * pulse(t), cam)
    return grade(a, t, vig=0.76, tint=DARKP, contrast=1.15) * 0.75


# ---------------------------------------------------------------- n8: nobody turned the power back on; the shape behind her
def S_rise(t, u):
    T0, T1 = st('n8') - 0.3, st('n9') - 0.2
    x = (t - T0) / (T1 - T0)
    cam = lerp3((540, 1150, 1.5), (560, 900, 1.0), ease(min(1, x * 1.6)))
    rise = held(t, T0 + 0.6, T1, 14)
    shape = P('shape', dy=lerp(700, 0, rise), sy=lerp(0.5, 1.0, rise), pivot=(800, 1240), alpha=min(1, rise * 2))
    a = compose('room', cam, room_pieces(t, 'haru_touch', clock=min(2, int(x * 3)), shape=shape, arms=rise, runes=0.0))
    glow(a, *PROC_R, 160, (255, 200, 180), 0.45 + 0.15 * pulse(t), cam)
    a = grade(a, t, vig=0.74, tint=DARKP, contrast=1.15)
    return a * 0.62


# ---------------------------------------------------------------- n9: it finished: the copy stands; the real Haru in the wall
def S_copy(t, u):
    cam = lerp3((540, 1000, 1.05), (560, 900, 1.25), ease(min(1, u / 2.2)))
    up = held(t, st('n9') - 0.2, st('n9') + 0.9, 6)
    a = compose('copy', cam, [P('wall'), P('arms'), P('real'), P('table'), P('copy', dy=lerp(260, 0, up), sy=lerp(0.8, 1.0, up), pivot=(520, 1500))])
    glow(a, *PROC_R, 200, (255, 200, 180), 0.4 + 0.15 * pulse(t), cam)
    a = grade(a, t, vig=0.74, tint=DARKP, contrast=1.15)
    return a * 0.7


# ---------------------------------------------------------------- n10: the copy at the door, outside a guard's torch
def S_door(t, u):
    cam = lerp3((540, 800, 1.35), (540, 760, 1.6), ease(min(1, u / 3)))
    hit = flick(t, 2, 5)
    a = compose('door', cam, [P('door'), P('face', dx=4 * hit, dy=-3 * hit), P('mesh'), P('key_red')])
    tx = lerp(-200, 380, ease(min(1, u / 2.5)))
    glow(a, tx, 1000, 260, (255, 250, 220), 0.35, cam)                     # the guard's torch sweeping over the door
    return grade(a, t, vig=0.8, tint=COOL, shake=5 if hit else 0)


# ---------------------------------------------------------------- n11: the real Haru's eyes; the keypad goes green; black
T_LOCK = en('n11') + 0.6
T_BLACK = T_LOCK + 0.6


def S_eyes(t, u):
    if t >= T_LOCK - 0.45:                                                  # the keypad
        cam = (980, 960, 3.2)
        a = compose('door', cam, [P('door'), P('key_green' if t >= T_LOCK else 'key_red')])
        if t >= T_LOCK: glow(a, 980, 940, 40, (60, 255, 120), 0.6, cam)
        return grade(a, t, vig=0.8, tint=COOL)
    cam = lerp3((540, 1250, 1.0), (540, 1150, 1.35), ease(min(1, u / 3)))
    a = compose('eyes', cam, [P('face', dy=-2 * flick(t, 2, 6))])
    glow(a, 540, 1800, 600, (255, 190, 170), 0.3, cam)
    return grade(a, t, vig=0.7, tint=DARKP, contrast=1.2) * 0.6


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.2:
        d.text((W // 2, 820), 'RULE 003', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER LET IT', 'GET COLD.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


def S_black(t, u): return BLACK


SHOTS = [
    (0.0, 'S_file'), (T_ALIVE, 'S_board'), (st('n2') - 0.2, 'S_tablet'), (st('n3') - 0.2, 'S_incident'), (st('n4') - 0.2, 'S_proc'),
    (T_ROOM, 'S_room'), (st('n5') - 0.2, 'S_dead'), (st('n6') - 0.3, 'S_dark'), (st('n7') - 0.2, 'S_hand'), (st('n8') - 0.3, 'S_rise'),
    (st('n9') - 0.2, 'S_copy'), (st('n10') - 0.3, 'S_door'), (st('n11') - 0.2, 'S_eyes'), (T_BLACK, 'S_black'), (T_BLACK + 0.2, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.5 for a, fn in SHOTS] + [0.0, T_STAMP + 0.3, T_NAIL + 0.6, T_DIAL + 0.4, T_PAGE + 1.2, T_SKIN + 0.4, T_FACE + 1, T_TOUCH + 1, st('n9') - 0.5, T_LOCK + 0.2, END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
