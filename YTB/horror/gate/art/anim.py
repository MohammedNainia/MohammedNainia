"""The paper animator for "Don't Walk to the Gate" (after SCP-001, the Gate Guardian): pieces from sets.py in held steps
(8 a second). Core (load/P/draw/compose/glow/grade/clamp) is Kandicha's, as in shyguy/art/anim.py.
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


# ---------------------------------------------------------------- n1: frame 0, him; everyone walking to him
def guard_pieces(t, walk=0.0, haru=True, flap=1.0):
    fl = flap * (1.2 if flick(t, 2, 3) else -0.6)
    ws = lerp(1.0, 0.9, walk)
    return [P('wingL', rot=fl, pivot=(500, 540)), P('wingR', rot=-fl, pivot=(580, 540)), P('halo'), P('body'), P('sword'),
            P('flame%d' % flick(t)), P('hands'), P('face'), P('dunes'),
            P('walk%d' % flick(t, 2, 4), dy=-50 * walk, s=ws, pivot=(540, 1300)), P('haru', dy=-6 * flick(t, 2, 4)) if haru else None]


def S_open(t, u):
    x = ease(min(1, u / (st('n2') - 0.2))); cam = lerp3((540, 1000, 1.0), (540, 900, 1.12), x)
    a = compose('guard', cam, guard_pieces(t, x))
    glow(a, 540, 352, 160, (255, 236, 190), 0.25 + 0.05 * flick(t, 2, 3), cam)
    glow(a, 540, 1000, 120, (255, 150, 60), 0.3, cam)
    return grade(a, t, vig=0.85, tint=WARM)


# ---------------------------------------------------------------- n2: the file, the stamp; then Site 0, far away
T_STAMP = st('n2') + 1.05                                           # on "can't contain"
T_TOWER = at('n2', 0.56)                                            # "They just watch"


def S_file(t, u):
    x = ease(min(1, u / 4)); cam = lerp3((540, 900, 1.05), (540, 1000, 1.2), x)
    k = ramp(t, T_STAMP - 0.12, T_STAMP)
    pcs = [P('page'), P('photo'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 1180), alpha=k) if t >= T_STAMP - 0.12 else None]
    a = compose('file', cam, pcs)
    glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    return grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92), shake=12 if 0 <= t - T_STAMP < 0.25 else 0)


def S_tower(t, u):
    x = ease(min(1, u / 3.4)); cam = lerp3((540, 960, 1.0), (700, 1000, 1.35), x)
    a = compose('tower', cam, [P('far', s=1.0 + 0.02 * flick(t)), P('land'), P('tower')])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov); sx, sy = to_screen(380, 610, cam); ex, ey = to_screen(800, 960, cam); sp = 70 * cam[2]
    d.polygon([(sx, sy - 6), (sx, sy + 6), (ex + sp, ey + sp * 0.4), (ex - sp, ey - sp * 0.4)], fill=(255, 244, 210, 46))
    a = np.asarray(Image.alpha_composite(im, ov).convert('RGB'), np.float32)
    glow(a, 780, 1000, 160, (255, 214, 150), 0.3, cam)
    return grade(a, t, vig=0.88, tint=NIGHTT)


# ---------------------------------------------------------------- n3: the same light down the centuries
def S_photos(t, u):
    pcs = []
    for i, (t0, rot, dx) in enumerate(((0.0, -7, -40), (1.8, 5, 30), (3.6, -2, 0))):
        if u < t0: continue
        k = ease(min(1, (u - t0) / 0.35))
        pcs.append(P('ph%d' % i, dx=dx, dy=lerp(-1400, i * 40, k), rot=rot, pivot=(540, 980)))
    cam = lerp3((540, 980, 1.0), (560, 940, 1.15), ease(min(1, u / 5.8)))
    a = compose('photos', cam, pcs)
    glow(a, 540, 900, 600, (255, 220, 170), 0.1, cam)
    return grade(a, t, vig=0.88, tint=(1.0, 0.96, 0.9))


# ---------------------------------------------------------------- n4 / n8: his face
def S_prepare(t, u):
    x = ease(min(1, u / 2.4)); cam = lerp3((540, 900, 1.0), (540, 880, 1.25), x)
    a = compose('gface', cam, [P('halo', rot=u * 3, pivot=(540, 760)), P('shut')])
    hit = ramp(t, st('n4'), st('n4') + 0.1) * (1 - ramp(t, st('n4') + 0.4, en('n4')))
    glow(a, 540, 760, 400, (255, 230, 170), 0.3 + 0.4 * hit, cam)
    return grade(a, t, vig=0.85, tint=WARM, contrast=1.15, shake=10 * hit)


T_BURN = at('n8', 0.7)


def S_forget(t, u):
    if t >= en('n8') + 0.15:                                        # burnt white, then home comes up out of it
        k = ramp(t, en('n8') + 0.5, st('n9') - 0.15)
        return WHITE * (1 - k) + S_arm(t, t - (st('n9') - 0.6)) * k
    x = ease(min(1, u / 2.0)); cam = lerp3((540, 860, 1.15), (540, 780, 2.0), x)
    a = compose('gface', cam, [P('halo', rot=-u * 6, pivot=(540, 760)), P('open' if t >= st('n8') else 'shut')])
    hit = ramp(t, st('n8'), st('n8') + 0.08)
    for dx in (-79, 79): glow(a, 540 + dx, 910, 40 + 160 * ramp(t, st('n8'), en('n8')), (255, 255, 245), 0.9 * hit, cam)
    a = grade(a, t, vig=0.8, tint=WARM, contrast=1.15, shake=14 * hit)
    w = ramp(t, T_BURN, en('n8') + 0.15)
    return a * (1 - w) + WHITE * w


# ---------------------------------------------------------------- n5 / n6: the runner, the line, the scorch
T_SWEEP = en('n5') + 0.12


def S_run(t, u):
    cam = lerp3((540, 1100, 1.0), (620, 1080, 1.12), ease(min(1, u / 4)))
    pcs = [P('guard', s=1 + 0.01 * flick(t)), P('ground'), P('marker')]
    if t < T_SWEEP:
        x = held(t, st('n5') - 0.5, T_SWEEP, int((T_SWEEP - st('n5') + 0.5) * 8))
        pcs.append(P('man%d' % flick(t, 2, 6), dx=lerp(0, 220, x), dy=lerp(0, -420, x), s=lerp(1.0, 0.34, x), pivot=(540, 1900)))
    elif t < T_SWEEP + 0.35: pcs.append(P('sweep', dy=330, sx=held(t, T_SWEEP, T_SWEEP + 0.15, 3), pivot=(540, 1140)))
    else: pcs.append(P('scorch', dx=90, dy=305, s=0.45, pivot=(700, 1165)))
    pcs.append(P('haru'))
    a = compose('line', cam, pcs)
    glow(a, 540, 640, 300, (255, 214, 150), 0.3, cam)
    if T_SWEEP <= t < T_SWEEP + 0.6: glow(a, 760, 1470, 500, (255, 200, 120), 0.9 * (1 - ramp(t, T_SWEEP + 0.1, T_SWEEP + 0.6)), cam)
    a = grade(a, t, vig=0.85, tint=WARM, shake=16 if 0 <= t - T_SWEEP < 0.3 else 0)
    if 0 <= t - T_SWEEP < 0.09: a = a * 0.2 + 220
    return a


def S_line(t, u):                                                   # n6: one kilometre; she stands at it
    x = ease(min(1, u / 2.6)); cam = lerp3((620, 1080, 1.12), (700, 1160, 1.5), x)
    a = compose('line', cam, [P('guard', s=1 + 0.01 * flick(t)), P('ground'), P('marker'), P('scorch', dx=90, dy=305, s=0.45, pivot=(700, 1165)),
                               P('haru', dx=lerp(0, 120, x), dy=lerp(0, -40, x))])
    glow(a, 540, 640, 300, (255, 214, 150), 0.3, cam)
    return grade(a, t, vig=0.88, tint=WARM)


# ---------------------------------------------------------------- n7: her face in his light; the voice inside her head
T_HEAD = at('n7', 0.35)                                             # "Inside my head"


def S_haru(t, u):
    x = ease(min(1, u / 5)); cam = lerp3((540, 900, 1.15), (540, 840, 1.5), x)
    k = ramp(t, T_HEAD, en('n7'))
    face = 'f_wide' if t < T_HEAD else ('f_shut' if flick(t, 3, 6) else 'f_tears')
    a = compose('haru', cam, [P('body'), P(face)])
    glow(a, 540, 500, 500, (255, 220, 150), 0.2 + 0.45 * k, cam)
    return grade(a, t, vig=0.85, tint=WARM, shake=lerp(0, 9, k) if t >= T_HEAD else 0)


# ---------------------------------------------------------------- n9: home; the note on her arm; the sand
def S_arm(t, u):
    x = ease(min(1, u / 6)); cam = lerp3((420, 980, 1.25), (640, 980, 1.45), x)
    fall = (u * 260) % 1960
    a = compose('arm', cam, [P('sand', dy=fall - 1960, alpha=0.8), P('sand', dy=fall, alpha=0.8), P('arm'), P('ink')])
    return grade(a, t, vig=0.9, tint=NIGHTT)


# ---------------------------------------------------------------- n10: he is on his knees
def S_fallen(t, u):
    x = ease(min(1, u / 4.6)); cam = lerp3((540, 1200, 1.0), (540, 1000, 1.3), x)
    w = held(t, st('n10') - 0.3, en('n10'), 14)
    a = compose('fallen', cam, [P('gate'), P('wings'), P('body'), P('sword'), P('dunes'),
                                 P('haru', dx=lerp(0, 160, w), dy=lerp(0, -200, w), s=lerp(1.0, 0.7, w), pivot=(300, 1900))])
    glow(a, 540, 1060, 200, (255, 236, 190), 0.3 + 0.06 * flick(t, 2, 3), cam)
    return grade(a, t, vig=0.9, tint=(0.95, 0.95, 1.0))


# ---------------------------------------------------------------- n11: the gate is open; something between the trees
def S_gate(t, u):
    x = ease(min(1, u / 4.2)); cam = lerp3((540, 1000, 1.0), (540, 900, 1.3), x)
    k = held(t, st('n11') - 0.3, en('n11') + 0.4, 18)
    a = compose('gate', cam, [P('garden'), P('shapes', dx=lerp(-60, 0, k), dy=lerp(-120, 100, k), s=lerp(0.6, 1.25, k), pivot=(540, 1250),
                                                       alpha=0.85 + 0.15 * flick(t)), P('arch')])
    glow(a, 540, 800, 500, (255, 250, 220), 0.25 + 0.3 * k, cam)
    return grade(a, t, vig=0.85, tint=(1.0, 1.0, 0.96))


# ---------------------------------------------------------------- n12: they are round her; one reaches for her face
T_FLASH = en('n12') + 0.25
T_BLACK = T_FLASH + 0.35


def S_riders(t, u):
    if t >= T_BLACK: return BLACK
    k = held(t, st('n12') - 0.3, T_FLASH, 22)
    cam = lerp3((540, 920, 1.05), (560, 860, 1.4), ease(min(1, u / 3.4)))
    a = compose('riders', cam, [P('riders', s=lerp(0.75, 1.2, k), pivot=(540, 1300)), P('body'), P('face'),
                                 P('reach', dx=lerp(520, 0, k))])
    glow(a, 540, 700, 700, (255, 255, 240), 0.2 + 0.4 * k, cam)
    a = grade(a, t, vig=0.8, tint=(1.02, 1.0, 0.95), shake=lerp(0, 8, k))
    w = ramp(t, T_FLASH, T_FLASH + 0.12)
    return a * (1 - w) + WHITE * w


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):                                                   # black, then the rule
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.25:
        d.text((W // 2, 820), 'RULE 001', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER LOOK', 'FOR THE GATE.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


SHOTS = [
    (0.0, 'S_open'), (st('n2') - 0.2, 'S_file'), (T_TOWER, 'S_tower'), (st('n3') - 0.2, 'S_photos'),
    (st('n4') - 0.25, 'S_prepare'), (st('n5') - 0.5, 'S_run'), (st('n6') - 0.3, 'S_line'), (st('n7') - 0.3, 'S_haru'),
    (st('n8') - 0.3, 'S_forget'), (st('n9') - 0.15, 'S_arm'), (st('n10') - 0.3, 'S_fallen'), (st('n11') - 0.3, 'S_gate'),
    (st('n12') - 0.3, 'S_riders'), (T_BLACK + 0.2, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    if fn == 'S_arm': return Image.fromarray(np.clip(S_arm(t, t - (st('n9') - 0.6)), 0, 255).astype(np.uint8))
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.8 for a, fn in SHOTS] + [0.0, T_STAMP + 0.3, T_SWEEP + 0.03, T_SWEEP + 0.15, st('n8') + 0.3, T_BURN + 0.2, en('n12'), END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
