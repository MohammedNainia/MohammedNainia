"""The Yami Shibai animator for "The Snow Woman": paper pieces from sets.py slid, faded and swapped in held steps
(8 per second) under a camera that drifts smoothly, with snow drawn per frame. Timed to ../voice/layout.json, words.json.
Core (load/P/draw/compose/glow/veil/grade) is the Mujina animator's.
    py anim.py 0,5.5,44   ->  out/check/t_<t>.png (graded, no captions)
    py anim.py --sheet    ->  out/check/sheet.jpg (one frame from every shot)
post.py imports frame(t) and draws the hook and captions on top."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, 'out', 'sprites')
VO = os.path.join(HERE, '..', 'voice')
W, H = 1080, 1920
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, 'layout.json')))}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
END = LAY['END']['start']


def st(n): return LAY[n]['start']
def en(n): return LAY[n]['end']


def wt(word, line, k=0):
    a, b = st(line), en(line); hits = [s for w, s, e, o in WORDS if a - 0.01 <= s <= b and w.lower().strip('.,?!') == word]
    return hits[k] if len(hits) > k else a


def step(t, fps=8): return math.floor(t * fps) / fps
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def ramp(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)
def held(t, a, b, n):
    if t <= a: return 0.0
    if t >= b: return 1.0
    return math.floor((t - a) / (b - a) * n + 1) / n


# ---------------------------------------------------------------- sprites (as in Mujina)
_SETS = {}


def load(name):
    if name not in _SETS:
        d = os.path.join(SP, name); meta = json.load(open(os.path.join(d, 'meta.json')))
        pcs = {k: (Image.open(os.path.join(d, k + '.png')).convert('RGBA'), tuple(v)) for k, v in meta.items()}
        _SETS[name] = (Image.open(os.path.join(d, 'plate.jpg')).convert('RGBA'), pcs)
    return _SETS[name]


def P(name, dx=0.0, dy=0.0, s=1.0, sx=None, sy=None, rot=0.0, pivot=(540, 960), alpha=1.0, clip=None):
    return dict(name=name, dx=dx, dy=dy, sx=s if sx is None else sx, sy=s if sy is None else sy, rot=rot, pivot=pivot, alpha=alpha, clip=clip)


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


def clamp(cam):
    """keep the view inside the painted 1080 x 1920 frame (no black edges)"""
    cx, cy, z = cam; z = max(z, 1.0); hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), W - hw), min(max(cy, hh), H - hh), z)


def compose(setname, cam, pieces, fill=(0, 0, 0), plate_cam=None):
    plate, pcs = load(setname); cam = clamp(cam)
    cv = Image.new('RGBA', (W, H), fill + (255,))
    draw(cv, plate, (0, 0), P('plate'), plate_cam or cam)
    for p in pieces:
        if p is None or p['alpha'] <= 0: continue
        img, off = pcs[p['name']]
        if p['clip'] is not None:
            cy = int(max(0, p['clip'] * 2 - off[1]))
            if cy >= img.size[1]: continue
            img, off = img.crop((0, cy, img.size[0], img.size[1])), (off[0], off[1] + cy)
        draw(cv, img, off, p, cam)
    return np.asarray(cv.convert('RGB'), np.float32)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def to_screen(x, y, cam): cx, cy, z = clamp(cam); return (x - cx) * z + W / 2, (y - cy) * z + H / 2


def glow(a, x, y, r, rgb, k, cam):
    sx, sy = to_screen(x, y, cam); rr = r * cam[2]
    g = np.exp(-((XX - sx) ** 2 + (YY - sy) ** 2) / (2 * rr * rr)) * k
    a[:] = 255 - (255 - a) * (1 - g[..., None] * np.array(rgb, np.float32) / 255)


def veil(a, x, y, rx, ry, rgb, k, cam):
    sx, sy = to_screen(x, y, cam)
    g = np.exp(-(((XX - sx) / (rx * cam[2])) ** 2 + ((YY - sy) / (ry * cam[2])) ** 2)) * k
    a[:] = a * (1 - g[..., None]) + np.array(rgb, np.float32) * g[..., None]


def snow(a, t, n=160, seed=1, fall=260, wind=0.0, r=(2.0, 5.0), rgb=(222, 228, 240), box=None, fps=12):
    """flakes in screen space, moved in held steps (12 a second): falling, blown by the wind, wobbling"""
    q = step(t, fps); g = np.random.default_rng(seed)
    x0, y0, sp, rr, ph = g.uniform(0, W, n), g.uniform(0, H, n), g.uniform(0.6, 1.4, n), g.uniform(*r, n), g.uniform(0, 6.3, n)
    x = (x0 + wind * q * sp + 18 * np.sin(q * 1.7 + ph)) % W; y = (y0 + fall * q * sp) % H
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for xi, yi, ri in zip(x, y, rr):
        if box and not (box[0] <= xi <= box[2] and box[1] <= yi <= box[3]): continue
        d.ellipse((xi - ri, yi - ri, xi + ri, yi + ri), fill=rgb)
    return np.asarray(im, np.float32)


def grade(a, t, sepia=0.06, contrast=1.08, vig=0.75, tint=(0.94, 0.98, 1.06), gray=0.0):
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    if gray: a = a * (1 - gray) + lum[..., None] * gray
    a = a * (1 - sepia) + (lum[..., None] * np.array([1.06, 0.98, 0.84], np.float32)) * sepia
    if tint is not None: a = a * np.array(tint, np.float32)
    a = (a - 128) * contrast + 128
    a *= VIG[vig] if vig in VIG else vignette(vig)
    a += np.random.default_rng(int(step(t, 12) * 12)).normal(0, 2.6, (H, W, 1)).astype(np.float32)
    return np.clip(a, 0, 255)


VIG = {}


def vignette(v):
    vv = np.hypot((XX - W / 2) / (W * 0.6), (YY - H / 2) / (H * 0.56))
    VIG[v] = (1 - v * np.clip(vv - 0.4, 0, 1) ** 1.2)[..., None]; return VIG[v]


BLACK = np.zeros((H, W, 3), np.float32) + 2
SWAP = en('m1') + 0.05                                              # Mio's eyes become the snow woman's (post.py hits here)


# ---------------------------------------------------------------- the shots
CAM0 = (540, 1100, 1.05)                                            # frame 0 = the last frame (the loop)


def bedroom(t, cam):
    sway = 6 * math.sin(step(t, 4) * 1.1)
    pcs = [P('window'), P('curtain', sway, 0, rot=sway * 0.15, pivot=(540, 190)), P('footboard'), P('woman'),
           P('duvet'), P('pillow'), P('haru'), P('duvet_top')]
    a = compose('bed', cam, pcs)
    glow(a, 290, 600, 380, (150, 170, 230), 0.25, cam)
    return snow(a, t, 90, 11, 90, 14, (1.6, 4.2), (210, 218, 236))   # snow falling in her room


def S_open(t, u):                                                   # frame 0 + n1: the ending image
    cam = (540, lerp(1100, 1060, ease(u / 5.4)), lerp(1.05, 1.14, ease(u / 5.4)))
    return grade(bedroom(t, cam), t)


def S_storm(t, u):                                                  # n2: lost on the mountain, the blizzard
    q = step(t); pose = 1 + int(q * 4) % 2; walk = held(t, st('n2') - 0.2, en('n2') + 0.4, 20) * 120
    cam = (560, 1180, lerp(1.0, 1.08, ease(u / 3.8)))
    a = compose('storm', cam, [P('ridge'), P('slope'), P('kid%d' % pose, walk, 0), P('dad%d' % pose, walk, 0)])
    for k in range(3):                                              # gusts of white
        ph = (q * 0.6 + k / 3) % 1.0; veil(a, 1200 - ph * 1500, 1000 + k * 300, 500, 160, (170, 178, 200), 0.35 * math.sin(math.pi * ph), cam)
    a = snow(a, t, 420, 21, 900, -1100, (1.6, 4.6), (214, 220, 236))
    return grade(a, t, vig=0.8)


def hut(t, cam, woman=0.0, lean=0.0):
    q = step(t)
    pcs = [P('walls'), P('floor'), P('door'), P('hearth'), P('dad'), P('kid')]
    if woman > 0: pcs.insert(5, P('woman', -30 * lean, 20 * lean, rot=-4 * lean, pivot=(450, 1320), alpha=woman))
    a = compose('hut', cam, pcs)
    fl = 0.3 * (1 + 0.15 * math.sin(q * 19) * math.sin(q * 5))
    glow(a, 540, 1560, 300, (255, 120, 50), fl * (1 - 0.6 * woman), cam)  # the fire nearly out; it dies when she comes
    return snow(a, t, 40, 31, 160, -260, (1.5, 3.5), (200, 208, 226), box=(860, 0, 1080, 1960))


def S_hut(t, u):                                                    # n3: a hut; Dad asleep; Haru awake
    cam = (560, lerp(1220, 1180, ease(u / 3.6)), lerp(1.0, 1.06, ease(u / 3.6)))
    return grade(hut(t, cam), t, sepia=0.1, tint=(1.0, 0.98, 1.0))


def S_lean(t, u):                                                   # n4 first half: she is there, bent over him
    a0 = st('n4') - 0.2
    w = held(t, a0, a0 + 0.6, 3); lean = held(t, wt('breathed', 'n4') - 0.4, wt('breathed', 'n4') + 0.2, 3)
    cam = (lerp(560, 330, ease(ramp(t, a0, wt('his', 'n4')))), lerp(1180, 1180, 0), lerp(1.06, 1.7, ease(ramp(t, a0, wt('his', 'n4')))))
    a = hut(t, cam, w, lean)
    if t > wt('breathed', 'n4') - 0.1:                              # her breath, white, over his face
        ph = step(ramp(t, wt('breathed', 'n4') - 0.1, wt('breathed', 'n4') + 0.9)); veil(a, 240 - ph * 60, 1230, 60 + ph * 50, 30 + ph * 30, (220, 228, 244), 0.55 * (1 - ph * 0.6), cam)
    return grade(a, t, sepia=0.08, tint=(0.96, 0.98, 1.06))


def S_frost(t, u):                                                  # n4 second half: his face turns to ice
    a0 = wt('his', 'n4'); k = held(t, a0, en('n4') + 0.2, 7)
    cam = (540, 1010, lerp(1.12, 1.24, ease(u / 3.4)))
    sw = 6 * math.sin(step(t, 4) * 1.3)
    a = compose('frost', cam, [P('blanket'), P('face'), P('frost', alpha=k), P('hair', sw, 0)])
    veil(a, 540, 1010, 340, 480, (200, 214, 240), 0.16 * k, cam)
    return grade(a, t, tint=(1.0 - 0.08 * k, 1.0 - 0.02 * k, 1.04 + 0.08 * k), gray=0.25 * k)


def woman_close(t, cam, eyes='eyes_snow', body='kimono', frost=0.0, eyes_a=1.0, wisps=True):
    d = (step(t, 4) * 40) % 300
    pcs = [P('wisps', -d * 0.4, d) if wisps else None, P('hair_back'), P(body), P('neck'), P('face'), P(eyes, alpha=eyes_a), P('hair_front'),
           P('frost', alpha=frost) if frost > 0 else None]
    return compose('woman', cam, pcs)


def S_look(t, u):                                                   # n5: then she looked at me (the eyes open in a blank face)
    a0 = st('n5')
    cam = (540, lerp(920, 890, ease(u / 1.8)), lerp(1.5, 1.62, ease(u / 1.8)))
    a = woman_close(t, cam, eyes_a=held(t, wt('looked', 'n5'), wt('looked', 'n5') + 0.25, 2))
    if wt('looked', 'n5') + 0.25 <= t < wt('looked', 'n5') + 0.37: a = a * 1.2 + 16      # the paper slap
    return grade(a, t, vig=0.8)


def S_speak(t, u):                                                  # w1: her terms
    cam = (540, lerp(960, 900, ease(u / 7.4)), lerp(1.2, 1.5, ease(u / 7.4)))
    a = woman_close(t, cam, frost=0.35)
    for w, s, e, o in WORDS:                                        # a breath of cold on each phrase's first word
        if o and st('w1') <= s <= en('w1') and w[0].isupper() and 0 <= t - s < 0.9:
            ph = step(t - s); veil(a, 540, 1060 + ph * 60, 60 + ph * 120, 30 + ph * 60, (220, 228, 244), 0.35 * (1 - ph), cam)
    return grade(snow(a, t, 60, 41, 200, -300, (1.5, 3.5)), t, vig=0.8)


def S_years(t, u):                                                  # n6: ten years, and Haru grown
    a0 = st('n6') - 0.6
    cam = (540, lerp(1000, 960, ease(u / 4)), lerp(1.0, 1.08, ease(u / 4)))
    a = compose('haru_moon', cam, [P('hair_back'), P('hoodie'), P('neck'), P('face'), P('features_calm'), P('bangs')])
    a = snow(a, t, 50, 51, 120, -60, (1.5, 3.2), (190, 198, 222))
    return grade(a * held(t, a0, a0 + 0.5, 4), t, vig=0.75)


def flat_scene(t, people, lower_dy=0.0, snow_in=True):
    sway = 10 * math.sin(step(t, 4) * 1.6)
    pcs = [P('window'), P('lower', 0, lower_dy), P('curtains', sway, 0, sx=1.0 + 0.01 * math.sin(step(t, 4) * 1.6), pivot=(810, 200))] + people
    return pcs


def S_window(t, u):                                                 # n7: Mio, and the window open all winter
    cam = (790, lerp(980, 940, ease(u / 3.6)), lerp(1.2, 1.28, ease(u / 3.6)))
    sw = 4 * math.sin(step(t, 4) * 1.9)
    a = compose('flat', cam, flat_scene(t, [P('mio_back', sw, 0, rot=sw * 0.1, pivot=(810, 1600))]))
    return grade(snow(a, t, 140, 61, 160, -520, (1.6, 4.0)), t, sepia=0.08, vig=0.8)


def S_wine(t, u):                                                   # n8: the wine, the ghost story
    q = step(t); talk = 1 if (int(q * 3) % 3) else 0
    cam = (540, lerp(1240, 1200, ease(u / 4.4)), lerp(1.0, 1.06, ease(u / 4.4)))
    pcs = flat_scene(t, [P('mio'), P('mio_arm'), P('haru'), P('haru_arm', 0, -40 * talk, rot=-14 * talk, pivot=(290, 1200)), P('table')])
    a = compose('flat', cam, pcs)
    glow(a, 596, 1340, 240, (255, 150, 70), 0.42 * (1 + 0.06 * math.sin(q * 21)), cam)
    return grade(snow(a, t, 70, 71, 160, -520, (1.4, 3.4), box=(600, 0, 1080, 1250)), t, sepia=0.1, tint=(1.0, 0.98, 0.98))


def S_nolaugh(t, u):                                                # n9: she didn't laugh
    cam = (540, 900, lerp(1.4, 1.48, ease(u / 2)))
    a = woman_close(t, cam, 'eyes_mio', 'jumper', wisps=False)
    glow(a, 600, 1900, 700, (255, 140, 60), 0.4 * (1 + 0.05 * math.sin(step(t) * 21)), cam)
    return grade(a, t, sepia=0.1, tint=(1.0, 0.98, 0.98), vig=0.8)


def S_latch(t, u):                                                  # n9: she closed the window
    tw = wt('window', 'n9') - 0.15; k = held(t, tw - 0.3, tw, 3)
    cam = (640, 1150, 1.12)
    a = compose('latch', cam, [P('snow', 0, (step(t, 12) * 90) % 200 - 100), P('sill'), P('sash', 0, lerp(-560, 0, k)), P('hand', 0, lerp(-560, 0, k))])
    if tw <= t < tw + 0.12: a = a * 1.3 + 20                       # the slam
    return grade(a, t, vig=0.82)


def S_promise(t, u):                                                # m1: "You promised." Mio's eyes are hers
    sw = SWAP; k = held(t, sw, sw + 0.6, 5)                         # she says it with Mio's eyes; then they are hers
    cam = (540, lerp(900, 880, ease(u / 2)), lerp(1.45, 1.85, ease(ramp(t, sw, sw + 0.7))))
    a = woman_close(t, cam, 'eyes_snow' if t >= sw else 'eyes_mio', 'jumper', frost=k, wisps=t >= sw)
    if t < sw: glow(a, 600, 1900, 700, (255, 140, 60), 0.4, cam)
    if sw <= t < sw + 0.12: a = a * 1.25 + 18
    if t >= sw: veil(a, 540, 1080, 80 + 60 * k, 40 + 30 * k, (220, 228, 244), 0.3 * (1 - k * 0.5), cam)
    return grade(a, t, tint=(0.94, 0.98, 1.06 + 0.06 * k), vig=0.82)


def S_end(t, u):                                                    # n10: she's at the end of my bed; back to frame 0
    a0 = st('n10') - 0.3; x = ease(ramp(t, wt('snowing', 'n10') - 0.4, END))
    cam = (lerp(270, CAM0[0], x), lerp(1390, CAM0[1], x), lerp(2.6, CAM0[2], x))
    return grade(bedroom(t, cam), t)


SHOTS = [
    (0.0, 'S_open'), (st('n2') - 0.2, 'S_storm'), (st('n3') - 0.2, 'S_hut'), (st('n4') - 0.2, 'S_lean'), (wt('his', 'n4'), 'S_frost'),
    (st('n5') - 0.3, 'S_look'), (st('w1') - 0.2, 'S_speak'), (st('n6') - 0.6, 'S_years'), (st('n7') - 0.2, 'S_window'),
    (st('n8') - 0.2, 'S_wine'), (st('n9') - 0.2, 'S_nolaugh'), (wt('closed', 'n9') - 0.1, 'S_latch'), (st('m1') - 0.6, 'S_promise'),
    (st('n10') - 0.3, 'S_end'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(globals()[fn](t, t - a).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.9 for a, _ in SHOTS] + [en('n4'), wt('looked', 'n5') + 0.3, en('m1'), END - 0.05, 0.0])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 7; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
