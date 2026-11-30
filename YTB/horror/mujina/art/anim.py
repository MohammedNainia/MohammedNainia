"""The Yami Shibai animator for "Mujina": paper pieces from sets.py slid, tilted and swapped in held steps (8 per second),
under a camera that drifts smoothly. Timed to the voice layout (../voice/layout.json, words.json).
    python anim.py 0,5.5,44         ->  out/check/t_<t>.png (graded, no captions)
    python anim.py --sheet          ->  out/check/sheet.jpg (one frame from every shot)
post.py imports frame(t) and draws the hook and captions on top."""
import os, sys, json, math
import numpy as np
from PIL import Image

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
    """0..1 in n held steps between a and b (paper animation: jumps, no in-betweens)"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    return math.floor((t - a) / (b - a) * n + 1) / n


# ---------------------------------------------------------------- sprites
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
    """place a 2x sprite: piece transform (scale/rotate about pivot, then shift), then the camera (centre, zoom)"""
    cx, cy, z = cam; sx, sy, r = p['sx'], p['sy'], math.radians(p['rot']); px, py = p['pivot']
    c, s = math.cos(r), math.sin(r)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]])                 # world <- sprite-world (about the pivot)
    # screen q = z * (A (w - pv) + pv + d - camc) + centre,  w = (u + off) / 2
    M = z * A / 2.0
    b = z * (-A @ (np.array(off) / 2.0 * 0 + np.array([px, py])) + np.array([px + p['dx'], py + p['dy']]) - np.array([cx, cy])) + np.array([W / 2, H / 2])
    b = b + M @ np.array(off, float)                                   # u counts from the sprite's crop corner
    Mi = np.linalg.inv(M)
    iw, ih = img.size
    corners = np.array([[0, 0], [iw, 0], [0, ih], [iw, ih]], float) @ M.T + b
    x0, y0 = np.floor(corners.min(0)).astype(int); x1, y1 = np.ceil(corners.max(0)).astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    o = -Mi @ (b - np.array([x0, y0]))
    im = img.transform((x1 - x0, y1 - y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], o[0], Mi[1, 0], Mi[1, 1], o[1]), resample=Image.BILINEAR)
    if p['alpha'] < 1:
        a = im.getchannel('A').point(lambda v: int(v * p['alpha'])); im.putalpha(a)
    canvas.alpha_composite(im, (x0, y0))


def compose(setname, cam, pieces, fill=(0, 0, 0), plate_cam=None):
    plate, pcs = load(setname)
    cv = Image.new('RGBA', (W, H), fill + (255,))
    draw(cv, plate, (0, 0), P('plate'), plate_cam or cam)
    for p in pieces:
        if p is None or p['alpha'] <= 0: continue
        img, off = pcs[p['name']]
        if p['clip'] is not None:                                   # only the part of the card below world y = clip
            cy = int(max(0, p['clip'] * 2 - off[1]))
            if cy >= img.size[1]: continue
            img, off = img.crop((0, cy, img.size[0], img.size[1])), (off[0], off[1] + cy)
        draw(cv, img, off, p, cam)
    return np.asarray(cv.convert('RGB'), np.float32)


# ---------------------------------------------------------------- light, steam, breath (drawn per frame)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def to_screen(x, y, cam): cx, cy, z = cam; return (x - cx) * z + W / 2, (y - cy) * z + H / 2


def glow(a, x, y, r, rgb, k, cam):
    sx, sy = to_screen(x, y, cam); rr = r * cam[2]
    g = np.exp(-((XX - sx) ** 2 + (YY - sy) ** 2) / (2 * rr * rr)) * k
    a[:] = 255 - (255 - a) * (1 - g[..., None] * np.array(rgb, np.float32) / 255)


def veil(a, x, y, rx, ry, rgb, k, cam):
    sx, sy = to_screen(x, y, cam)
    g = np.exp(-(((XX - sx) / (rx * cam[2])) ** 2 + ((YY - sy) / (ry * cam[2])) ** 2)) * k
    a[:] = a * (1 - g[..., None]) + np.array(rgb, np.float32) * g[..., None]


def steam(a, t, cam, k=0.4):
    for i in range(5):
        ph = (t * 0.5 + i / 5) % 1.0
        veil(a, 520 + i * 26 + math.sin(t * 1.3 + i) * 24, 1290 - ph * 420, 40 + ph * 70, 60 + ph * 50, (150, 132, 116), k * math.sin(math.pi * ph), cam)


def lantern(a, t, cam, on=1.0, x=300, y=966, r=280, k=0.5):
    fl = 1 + 0.05 * math.sin(step(t) * 23.0) * math.sin(step(t) * 7.0)
    if on > 0: glow(a, x + 8 * math.sin(step(t) * 2.1), y, r, (255, 150, 70), k * fl * on, cam)


def grade(a, t, sepia=0.12, contrast=1.06, vig=0.7, tint=None, gray=0.0):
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


# ---------------------------------------------------------------- the shots
def sob(t, k=1.0):
    """two-step paper jerks of her shoulders"""
    q = step(t); ph = (q * 1.7) % 1.0
    return -6 * k if ph < 0.25 else (-2 * k if ph < 0.375 else 0)


def girl_back(t, dx=0, dy=0, s=1.0, k=1.0, pv=(540, 1520)):
    j = sob(t, k)
    return [P('girl_body', dx, dy, s, pivot=pv, sy=s * (1 + (0.006 if j else 0))),
            P('girl_elbow', dx, dy + j * s, s, pivot=pv),
            P('girl_head', dx, dy + j * s, s, pivot=pv), P('girl_pins', dx, dy + j * s, s, pivot=pv)]


def moat_bg(t):
    sway = 4 * math.sin(step(t, 4) * 1.3)
    return [P('moon'), P('far'), P('willow', sway, 0, rot=sway * 0.1, pivot=(100, -20)), P('water')]


def sh_girl(t, u, cam):
    return compose('moat', cam, moat_bg(t) + girl_back(t) + [P('bank'), P('reeds')])


def S_open(t, u):                                                   # frame 0: the girl crying by the water
    cam = (540, 960, lerp(1.12, 1.16, ease(u / 2.4)))
    return grade(sh_girl(t, u, cam), t)


def S_slope(t, u):                                                  # n1: the slope, Haru small, walking up
    d = 8.4 - 2.4; x = held(t, 2.4, 8.4, 48)
    cam = (540, lerp(1020, 930, ease(u / d)), lerp(1.0, 1.06, ease(u / d)))
    fx, fy = lerp(780, 610, x), lerp(1900, 1190, x); s = lerp(0.5, 0.2, x)
    pose = 'haru1' if int(step(t) * 4) % 2 else 'haru2'
    drift = step(t, 4) * 6
    pcs = [P('moon'), P('cloud0', drift), P('cloud1', -drift * 0.7), P('cloud2', drift * 0.5), P('wall'), P('road'), P('moat'),
           P('willow', 3 * math.sin(step(t, 4)), rot=0.4 * math.sin(step(t, 4)), pivot=(180, 1260)),
           P(pose, fx - 760, fy - 1712, s, pivot=(760, 1712)), P('grass')]
    return grade(compose('slope', cam, pcs), t)


def S_haru_moon(t, u):                                              # n2: Haru looking up the black slope, her breath
    cam = (540, lerp(1000, 960, ease(u / 5.6)), lerp(1.0, 1.08, ease(u / 5.6)))
    a = compose('haru_moon', cam, [P('hair_back'), P('hoodie'), P('neck'), P('face'), P('features_calm'), P('bangs')])
    for k in range(4):                                              # breath in the cold, every 1.4 s
        ph = (u - 0.6 - k * 1.4)
        if 0 <= ph < 1.0:
            ph = step(ph, 8); veil(a, 560 + ph * 40, 1130 - ph * 120, 40 + ph * 50, 26 + ph * 30, (200, 206, 224), 0.35 * (1 - ph), cam)
    return grade(a, t, sepia=0.08, vig=0.75)


def S_girl_wide(t, u):                                              # n3
    cam = (540, 1000, lerp(1.0, 1.08, ease(u / 6.3)))
    return grade(sh_girl(t, u, cam), t)


def S_details(t, u):                                                # n4: the kimono, the pins, the sleeve
    b1, b2 = wt('her', 'n4'), wt('she', 'n4', 1)
    if t < b1: cam = (540, lerp(1330, 1300, ramp(t, st('n4') - 0.2, b1)), 2.0)
    elif t < b2: cam = (lerp(600, 580, ramp(t, b1, b2)), 830, 2.3)
    else: cam = (lerp(700, 680, ramp(t, b2, b2 + 2)), 1080, lerp(1.9, 2.0, ramp(t, b2, b2 + 2)))
    return grade(sh_girl(t, u, cam), t)


def S_two(t, u):                                                    # n5: Haru crouched beside her, her hand hovering
    cam = (540, 1170, lerp(1.08, 1.14, ease(u / 6.3)))
    harder = t > wt('cried', 'n5')
    hov = -40 + (4 if int(step(t) * 3) % 2 else 0)
    back = 30 * held(t, wt('lost', 'n5'), wt('lost', 'n5') + 0.4, 2)     # she draws her hand back a little
    s = 0.78; pv = (540, 1520)
    pcs = moat_bg(t) + girl_back(t, 190, 0, s, 1.6 if harder else 1.0, pv) + [
        P('haru_body', -230, 0, s, pivot=pv), P('haru_arm_out', -230 - back, hov, s, pivot=pv), P('haru_head', -230, 0, s, pivot=pv),
        P('bank'), P('reeds')]
    return grade(compose('moat', cam, pcs), t)


def S_touch(t, u):                                                  # n6: her hand on the silk; the crying stops
    land = wt('shoulder', 'n6')
    x = held(t, st('n6'), land, 4)
    cam = (560, 1100, lerp(1.0, 1.05, ease(u / 4.4)))
    pcs = [P('hair'), P('silk', 0, sob(t, 0.6) if t < en('n6') - 0.3 else 0), P('hand', lerp(-420, 0, x), lerp(120, 0, x))]
    return grade(compose('touch', cam, pcs), t)


def bride_front(t, face=True, hand_dy=None, hand_alpha=1.0):
    pcs = [P('wisps', 0, 0), P('kimono'), P('neck'), P('hair_back'), P('face') if face else None, P('hair_front'), P('band'), P('pins')]
    if hand_dy is not None:
        if hand_dy < 0: pcs.append(P('hand', clip=1550))             # the sleeve still reaches the bottom of the frame
        pcs.append(P('hand', 0, hand_dy, alpha=hand_alpha))
    return pcs


def S_turn(t, u):                                                   # n7: sleeve down, the turn, the wipe
    tl, tt, tw = wt('lowered', 'n7'), wt('turned', 'n7'), wt('wiped', 'n7')
    cam = (540, lerp(960, 900, ease(u / 7.5)), lerp(1.04, 1.14, ease(u / 7.5)))
    if t < tt:
        sl = held(t, tl, tl + 0.9, 3) * 1100
        pcs = [P('wisps'), P('kimono'), P('neck'), P('hair_back'), P('back_head'), P('band'), P('pins'), P('sleeve', 0, sl)]
    elif t < tt + 0.36:
        pcs = [P('wisps'), P('kimono'), P('neck'), P('hair_back'), P('back_head', 60, 0, sx=0.7, sy=1.0, pivot=(540, 870)),
               P('band', 20, 0, sx=0.92, sy=1, pivot=(540, 600)), P('pins', 10)]
    elif t < tt + 0.72:
        pcs = [P('wisps'), P('kimono'), P('neck'), P('hair_back'), P('face', -40, 0, sx=0.75, sy=1.0, pivot=(540, 870)),
               P('back_head', 150, 0, sx=0.35, sy=1.0, pivot=(540, 870)), P('band', 10, 0, sx=0.96, sy=1, pivot=(540, 600)), P('pins', 6),
               P('hand', clip=1550), P('hand', 0, -260 + (1 - held(t, tt + 0.36, tt + 0.72, 2)) * 300)]
    else:
        y = -260 + held(t, tw, en('n7') + 0.2, 7) * 320
        pcs = bride_front(t, True, y)
    return grade(compose('bride', cam, pcs), t)


def S_noface(t, u):                                                 # n8: no eyes, no nose, no mouth
    ks = [st('n8')] + [wt(w, 'n8') for w in ('nose', 'mouth', 'just')]
    z = 1.18 + 0.14 * sum(t >= k for k in ks[1:]) + 0.1 * ease(ramp(t, ks[3], en('n8') + 0.8))
    cam = (540, 880, z)
    hand = 60 + held(t, st('n8') - 0.8, st('n8') - 0.2, 2) * 900
    a = compose('bride', cam, bride_front(t, True, hand))
    if st('n8') <= t < st('n8') + 0.12: a = a * 1.25 + 20                 # the paper slap
    return grade(a, t, vig=0.78)


def S_run(t, u):                                                    # n9: running, the walls sliding past, black between
    if any(a <= t < a + d for a, d in ((st('n9') + 0.9, 0.25), (wt('dark', 'n9') - 0.05, 0.35))): return np.zeros((H, W, 3), np.float32) + 2
    q = step(t); wall = -(q * 1500) % 1080; near = -(q * 2700) % 1080
    pose = 'haru1' if int(q * 8) % 2 else 'haru2'
    cam = (540 + 6 * math.sin(q * 9), 1060 + 5 * math.sin(q * 13), 1.0)
    pcs = [P('wall', wall - 1080), P('wall', wall), P('wall', wall + 1080), P('road'),
           P(pose, -60, -10 if int(q * 8) % 2 else 6), P('willow', near - 1080), P('willow', near), P('willow', near + 1080)]
    return grade(compose('run', cam, pcs), t, vig=0.85)


def seller_back(t, stir=True):
    if stir: return [P('seller_back'), P('arm_up', 10 if int(step(t) * 4) % 2 else -10, 0)]
    return [P('seller_back'), P('arm_down')]


def stall_scene(t, people, lamp_rot=0.0):
    return [P('stall'), P('pot')] + people + [P('counter'), P('lantern', rot=lamp_rot, pivot=(300, 760))]


def S_far(t, u):                                                    # n10: a light; the stall; his back
    z = lerp(0.52, 0.66, ease(u / 6.4))
    cam = (540, 1100, z)
    a = compose('stall', cam, stall_scene(t, seller_back(t), 2 * math.sin(step(t, 4) * 1.4)), plate_cam=(540, 960, 1.0))
    lantern(a, t, cam); steam(a, t, cam, 0.3)
    return grade(a, t, vig=0.8)


def S_haru_lantern(t, u, feat='features_scared'):                    # n11: Haru at the counter
    j = 3 if int(step(t) * 5) % 2 else 0
    cam = (540, 990, lerp(1.02, 1.06, ease(u / 3.4)))
    a = compose('haru_lantern', cam, [P('hair_back', 0, j), P('hoodie', 0, j * 0.5), P('neck', 0, j), P('face', 0, j), P(feat, 0, j), P('bangs', 0, j)])
    glow(a, 200 + 30 * math.sin(step(t, 4) * 1.7), 1900, 620, (255, 140, 60), 0.5 * (1 + 0.05 * math.sin(step(t) * 17)), cam)
    return grade(a, t, sepia=0.08, vig=0.75)


def S_back(t, u):                                                   # s1: he keeps stirring, his back to her
    cam = (620, 1140, lerp(1.3, 1.36, ease(u / 3.6)))
    a = compose('stall', cam, stall_scene(t, seller_back(t), 1.5 * math.sin(step(t, 4) * 1.4)))
    lantern(a, t, cam); steam(a, t, cam)
    return grade(a, t, vig=0.8)


def S_hands(t, u):                                                  # n12: her hands shaking on the wood
    q = step(t); r = np.random.default_rng(int(q * 8))
    cam = (540, 1080, lerp(1.1, 1.16, ease(u / 4.6)))
    a = compose('hands', cam, [P('counter'), P('hand_l', *r.uniform(-5, 5, 2)), P('hand_r', *r.uniform(-5, 5, 2))])
    glow(a, 300 + 60 * math.sin(q * 2.2), 900, 700, (255, 140, 60), 0.45, cam)
    return grade(a, t, sepia=0.08, vig=0.8)


def S_turns(t, u):                                                  # n13, s2: the ladle down; he turns, his hand to his face
    tp = wt('put', 'n13') + 0.3; t0 = st('s2') - 0.95
    cam = (640, lerp(1080, 1000, ease(u / 3.8)), lerp(1.2, 1.32, ease(u / 3.8)))
    if t < tp: who = seller_back(t)
    elif t < t0: who = seller_back(t, False)
    elif t < t0 + 0.35: who = [P('seller_back', -10, 0, sx=0.96, sy=1.0, pivot=(680, 1390)), P('arm_down')]
    elif t < t0 + 0.7: who = [P('seller_side')]
    else: who = [P('seller_front'), P('seller_hand', 0, lerp(260, 0, held(t, t0 + 0.7, st('s2') + 0.6, 3)))]
    a = compose('stall', cam, stall_scene(t, who, 1.2 * math.sin(step(t, 4) * 1.4)))
    lantern(a, t, cam); steam(a, t, cam, 0.25)
    return grade(a, t, vig=0.8)


def S_wipe(t, u):                                                   # n14: the hand down his face; it was smooth; the lantern dies
    if t >= en('n14'): return np.zeros((H, W, 3), np.float32) + 2
    tw, ts = wt('wiped', 'n14'), wt('smooth', 'n14')
    cam = (660, lerp(960, 930, ease(u / 4.4)), lerp(1.35, 1.6, ease(u / 4.4)))
    who = [P('seller_front'), P('seller_hand', 0, held(t, tw, ts, 6) * 520)]
    a = compose('stall', cam, stall_scene(t, who, 0.8 * math.sin(step(t, 4) * 1.4)))
    die = 1.0 - (0.5 if en('n14') - 0.25 <= t else 0)
    lantern(a, t, cam, die); steam(a, t, cam, 0.15)
    return grade(a * die, t, vig=0.8)


def dawn_haru(t, lowered=0.0, k=0.6):
    j = sob(t, k)
    arm = [P('haru_elbow', 0, j)] if lowered < 0.5 else [P('haru_arm_down')]
    if 0 < lowered < 0.5: arm = [P('haru_elbow', 10, 40 + j)]
    return [P('haru_body'), P('haru_head', 0, j)] + arm


def S_dawn(t, u):                                                   # n15: found at sunrise, by the water, crying into her sleeve
    cam = (540, 1000, lerp(1.0, 1.06, ease(u / 6)))
    pcs = [P('far'), P('willow'), P('water')] + dawn_haru(t) + [P('bank'), P('reeds')]
    return grade(compose('dawn', cam, pcs), t, sepia=0.05, gray=0.25, tint=(0.96, 1.0, 1.05), vig=0.6)


def S_boy(t, u):                                                    # n16: a boy stops; "I lowered my sleeve."
    stop = wt('stopped', 'n16') + 0.2; tl = wt('lowered', 'n16')
    bx = lerp(520, 0, held(t, st('n16') - 0.8, stop, 6)); by = -6 if (int(step(t) * 4) % 2 and t < stop) else 0
    low = held(t, tl, tl + 0.5, 2)
    cam = (640, 1020, lerp(1.0, 1.05, ease(u / 7)))
    pcs = [P('far'), P('willow'), P('water')] + dawn_haru(t, low, 0.3 if t < tl else 0) + [P('boy', bx, by), P('bank'), P('reeds')]
    return grade(compose('dawn', cam, pcs), t, sepia=0.05, gray=0.25, tint=(0.96, 1.0, 1.05), vig=0.6)


SHOTS = [
    (0.0, 'S_open'), (2.4, 'S_slope'), (st('n2') - 0.2, 'S_haru_moon'), (st('n3') - 0.2, 'S_girl_wide'), (st('n4') - 0.2, 'S_details'),
    (st('n5') - 0.2, 'S_two'), (st('n6') - 0.2, 'S_touch'), (st('n7') - 0.3, 'S_turn'), (st('n8') - 0.8, 'S_noface'),
    (st('n9') - 0.1, 'S_run'), (st('n10') - 0.2, 'S_far'), (st('n11') - 0.2, 'S_haru_lantern'), (st('s1') - 0.1, 'S_back'),
    (st('n12') - 0.1, 'S_hands'), (st('n13') - 0.1, 'S_turns'), (st('n14') - 0.1, 'S_wipe'), (en('n14') + 0.5, 'S_dawn'),
    (st('n16') - 1.0, 'S_boy'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(globals()[fn](t, t - a).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = [a + 0.9 for a, _ in SHOTS] + [wt('turned', 'n7') + 0.8, en('n7'), wt('smooth', 'n14'), st('s2') + 0.5]
        ts = sorted(ts); ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
