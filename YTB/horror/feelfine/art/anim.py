"""The paper animator for "I Feel Fine" (after SCP-008, Zombie Plague): pieces from sets.py; timers, static and the CTA card live.
    py anim.py 0,5.5,44   ->  out/check/t_<t>.png       py anim.py --sheet   ->  out/check/sheet.jpg"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, 'out', 'sprites')
VO = os.path.join(HERE, '..', 'voice')
W, H = 1080, 1920
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, 'layout_en.json')))}
END = LAY['END']['start']
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))


def st(n): return LAY[n]['start']
def en(n): return LAY[n]['end']
def at(n, f): return st(n) + (en(n) - st(n)) * f


def W_(w, k=0): return [x for x in WORDS if x[0].lower().startswith(w)][k][1]


def step(t, fps=8): return math.floor(t * fps) / fps
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def ramp(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)
def lerp3(c0, c1, x): return tuple(lerp(a, b, x) for a, b in zip(c0, c1))
def flick(t, n=2, fps=8): return int(step(t, fps) * fps) % n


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


def compose(setname, cam, pieces):
    plate, pcs = load(setname); cam = clamp(cam)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 255)); draw(cv, plate, (0, 0), P('plate'), cam)
    for p in pieces:
        if p is None or p['alpha'] <= 0: continue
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


def xfade(a, b, k): return a * (1 - k) + b * k


BLACK = np.zeros((H, W, 3), np.float32) + 2
WHITE = np.zeros((H, W, 3), np.float32) + 250
COOL = (0.9, 0.96, 1.04); WARM = (1.06, 0.98, 0.88); REDT = (1.12, 0.84, 0.8); SICKT = (0.98, 1.02, 0.9)
import importlib.util                                                                       # our sets.py under its own name (puppet imports another 'sets')
_sp = importlib.util.spec_from_file_location('ff_sets', os.path.join(HERE, 'sets.py')); SK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SK)
SCALE_X, SCALE_Y = SK.SCALE_X, SK.SCALE_Y
TEAR = json.load(open(os.path.join(HERE, 'tear.json')))

# ---------------------------------------------------------------- beats, from the words
T_PLAGUE = W_('plague'); T_NOWAY = W_('and') - 0.1; T_TORE = W_('tore'); T_ONLY = W_('only'); T_BURN = W_('burning')
T_KEPT = W_('she'); T_WALK = W_('walking'); T_BF = [W_('back'), W_('back', 1)]; T_RULE8 = W_('eight'); T_BURNS = W_('burns')
T_DEAD = W_('dead'); T_CUT = W_('cut'); T_KNOCK = W_('knocked'); T_SLOW = W_('slowly'); T_SCR = W_('scratch')
KNOCKS = [T_KNOCK + 0.25, T_KNOCK + 0.95, T_SLOW + 0.45]
T_FLIP = en('n10') - 0.35; T_CARD = en('n10') + 0.05; T_CTA = st('cta') - 0.05
T_SILENT0 = T_CUT                                                                              # the silence timer starts when the line is cut


def timer_s(t):
    """what the SILENCE TIMER shows (seconds): 0 until the cut; then it races to 7:59:41 for n8; 8:00:00 at the flip"""
    if t < T_SILENT0: return 0
    if t < st('n8') - 0.1: return int((t - T_SILENT0) * 7)                                       # a few seconds of real counting
    if t < T_FLIP: return 7 * 3600 + 59 * 60 + 41 + int((t - st('n8')) * 1.6)
    return 8 * 3600


FT = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 120)


def timer_text(sec): return '%02d:%02d:%02d' % (sec // 3600, sec // 60 % 60, sec % 60)


def draw_timer(a, cam, t, x=540, y=880, red=None):
    """paint the red digits into the timer box on the rule wall (world coords)"""
    sx, sy = to_screen(x, y, cam); z = cam[2]
    im = Image.new('RGBA', (620, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = timer_s(t); hot = s >= 8 * 3600
    d.text((310, 75), timer_text(s), font=FT, fill=(255, 60, 50, 255) if not hot else (255, 230, 220, 255), anchor='mm')
    im = im.resize((max(2, int(620 * z * 0.75)), max(2, int(150 * z * 0.75))), Image.BILINEAR)
    arr = np.asarray(im, np.float32); al = arr[..., 3:] / 255
    x0, y0 = int(sx - im.width / 2), int(sy - im.height / 2)
    ax0, ay0, ax1, ay1 = max(x0, 0), max(y0, 0), min(x0 + im.width, W), min(y0 + im.height, H)
    if ax1 > ax0 and ay1 > ay0:
        sub = al[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
        a[ay0:ay1, ax0:ax1] = a[ay0:ay1, ax0:ax1] * (1 - sub) + arr[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0, :3] * sub
    glow(a, x, y, 220, (255, 60, 40), 0.25 if not hot else 0.6, cam)


# ---------------------------------------------------------------- n1: the file; EUCLID lights; then the sealed door, no way out
def S_file(t, u):
    if t >= T_NOWAY:
        k = ramp(t, T_NOWAY, T_NOWAY + 0.25)
        cam = lerp3((540, 960, 1.0), (540, 860, 1.9), ease(ramp(t, T_NOWAY, st('n2'))))
        b = compose('corridor', cam, [P('walls'), P('lamp')])
        glow(b, 540, 590, 160, (255, 40, 30), 0.35 + 0.25 * flick(t, 2, 3), cam)
        b = grade(b, t, vig=0.8, tint=COOL)
        if k >= 1: return b
    x = ease(ramp(t, 0.3, T_NOWAY)); cam = lerp3((540, 900, 1.05), (560, 1150, 1.7), x)
    on = ramp(t, T_PLAGUE - 0.05, T_PLAGUE + 0.15); rg = min(1, max(0, (t - T_PLAGUE - 0.1) / 0.5))
    a = compose('file', cam, [P('page'), P('euclid_on', alpha=on), P('ring', alpha=1.0 if rg > 0 else 0, sx=max(rg, 0.01), pivot=(SCALE_X[1] - 118, SCALE_Y))])
    if on > 0: glow(a, SCALE_X[1], SCALE_Y, 120, (255, 180, 60), 0.5 * on, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92))
    return xfade(a, b, k) if t >= T_NOWAY else a


# ---------------------------------------------------------------- n2: the glove box; the glove tears; Haru's eyes behind the glass
def S_lab(t, u):
    if t >= T_ONLY - 0.1:
        cam = lerp3((540, 860, 1.5), (540, 840, 1.85), ease(ramp(t, T_ONLY - 0.1, st('r3'))))
        a = compose('haru', cam, [P('dark'), P('face_wide')])
        a = compose_glass(a, t)
        return grade(a, t, vig=0.75, tint=COOL)
    torn = t >= T_TORE + 0.15
    cam = lerp3((540, 1060, 1.15), (560, 960, 1.35), ease(ramp(t, st('n2'), T_TORE))) if not torn else lerp3((560, 960, 1.35), (TEAR[0], TEAR[1], 3.0), ease(ramp(t, T_TORE + 0.15, T_TORE + 0.6)))
    a = compose('lab', cam, [P('wall'), P('glove_l'), P('glove_torn' if torn else 'glove', rot=2 * math.sin(t * 3)), P('glass', alpha=0.35)])
    return grade(a, t, vig=0.8, tint=COOL, shake=6 if T_TORE + 0.15 <= t < T_TORE + 0.4 else 0)


def compose_glass(a, t):
    """reflections on the glove-box glass in front of her face"""
    s = (XX * 0.6 + YY * 0.25 + t * 40) % 360
    k = (np.clip(1 - np.abs(s - 120) / 40, 0, 1) * 0.12 + np.clip(1 - np.abs(s - 200) / 12, 0, 1) * 0.08)[..., None]
    return a * (1 - k) + 235 * k


# ---------------------------------------------------------------- r3: Reyes, smiling too hard; n4: burning up; she walks away
def S_reyes(t, u):
    if t < st('n4') - 0.1:
        cam = lerp3((540, 900, 1.35), (540, 860, 1.9), ease(ramp(t, st('r3'), en('r3'))))
        a = compose('reyes', cam, [P('wall'), P('ok'), P('smile')])
        return grade(a, t, vig=0.8, tint=WARM, shake=2 if t > W_('really') else 0)
    if t < T_KEPT - 0.1:
        cam = lerp3((620, 1000, 1.25), (600, 940, 1.5), ease(ramp(t, st('n4'), T_KEPT)))
        a = compose('reyes', cam, [P('wall'), P('sick'), P('frown'), P('thermo', alpha=1.0 if t > T_BURN - 0.2 else 0)])
        return grade(a, t, vig=0.78, tint=SICKT, shake=3)
    cam = lerp3((540, 1000, 1.0), (540, 1000, 1.08), ease(ramp(t, T_KEPT, st('n5'))))       # she walks toward us, eyes down
    w = load('haru')[1]['walk']
    a = compose('corridor', cam, [P('walls')])
    cv = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    z = lerp(0.8, 0.9, ramp(t, T_KEPT, st('n5'))); bob = 6 * math.sin(t * 9)
    draw(cv, w[0], w[1], P('x', dy=180 + bob, s=z, pivot=(540, 1800)), clamp(cam))
    return grade(np.asarray(cv.convert('RGB'), np.float32), t, vig=0.8, tint=COOL)


# ---------------------------------------------------------------- n5: his door; footsteps pass in the gap under it, back and forth
def S_hisdoor(t, u):
    cam = lerp3((540, 1000, 1.0), (540, 1560, 2.0), ease(ramp(t, W_('she', 1) - 0.2, T_BF[0])))
    sh = []
    for t0, dr in ((T_WALK, 1), (T_BF[0], -1), (T_BF[1], 1)):
        k = ramp(t, t0, t0 + 0.9)
        if 0 < k < 1: sh.append(P('shadow', dx=lerp(-260, 900, k) if dr > 0 else lerp(900, -260, k)))
    a = compose('door', cam, [P('wall'), P('glass')] + sh)
    glow(a, 540, 1648, 500, (255, 236, 200), 0.18, cam)                                          # the light under his door
    return grade(a, t, vig=0.85, tint=COOL)


# ---------------------------------------------------------------- n6: the rule, the vents, the timer at zero
def S_rule(t, u):
    if t < T_RULE8: cam = lerp3((540, 500, 1.5), (540, 560, 1.6), ease(ramp(t, st('n6'), T_RULE8)))
    else: cam = lerp3((540, 560, 1.6), (540, 1150, 1.15), ease(ramp(t, T_RULE8, T_BURNS)))
    a = compose('rule', cam, [P('wall')])
    if t >= T_BURNS - 0.1:                                                                       # the vents glow, as if lit from behind
        k = ramp(t, T_BURNS - 0.1, T_BURNS + 0.5) * (0.85 + 0.15 * flick(t, 2, 10))
        for y in (1090, 1330, 1570): glow(a, 540, y, 260, (255, 120, 30), 0.5 * k, cam)
    draw_timer(a, cam, t)
    return grade(a, t, vig=0.8, tint=WARM if t >= T_BURNS else (1, 0.97, 0.94))


# ---------------------------------------------------------------- n7: the radio dies; the cut line; the timer starts
FR = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 46)


def S_radio(t, u):
    if t >= T_CUT - 0.1 and t < st('n8') - 0.6:
        cam = lerp3((860, 1500, 1.8), (870, 1560, 2.3), ease(ramp(t, T_CUT - 0.1, st('n8'))))
        sw = 3 * math.sin((t - T_CUT) * 5) * math.exp(-(t - T_CUT))
        a = compose('radio', cam, [P('wall'), P('cable', rot=sw, pivot=(860, 1300)), P('cable2')])
        return grade(a, t, vig=0.82, tint=COOL)
    if t >= st('n8') - 0.6:                                                                    # the timer, running
        cam = lerp3((540, 880, 1.6), (540, 880, 1.75), ease(ramp(t, st('n8') - 0.6, T_KNOCK)))
        a = compose('rule', cam, [P('wall')]); draw_timer(a, cam, t)
        return grade(a, t, vig=0.75, tint=REDT)
    cam = lerp3((540, 760, 1.2), (540, 740, 1.35), ease(ramp(t, st('n7'), T_CUT)))
    a = compose('radio', cam, [P('wall'), P('cable'), P('cable2')])
    sx0, sy0 = to_screen(140, 540, cam); sx1, sy1 = to_screen(940, 900, cam)
    x0, y0, x1, y1 = int(max(sx0, 0)), int(max(sy0, 0)), int(min(sx1, W)), int(min(sy1, H))
    if t < T_DEAD + 0.2 and x1 > x0 and y1 > y0:                                              # live: a green line of static, then dead
        n = np.random.default_rng(int(t * 24)).random((y1 - y0, x1 - x0, 1)).astype(np.float32)
        a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * 0.4 + n * np.array([60, 200, 90], np.float32) * 0.6
    elif x1 > x0 and y1 > y0:
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        if flick(t, 2, 2): d.text(((x0 + x1) / 2, (y0 + y1) / 2), 'NO SIGNAL', font=FR, fill=(200, 40, 40), anchor='mm')
        a = np.asarray(im, np.float32)
    return grade(a, t, vig=0.82, tint=COOL)


# ---------------------------------------------------------------- n8: her door, from inside; three slow knocks; she backs away
def knock_shake(t):
    return max([math.exp(-(t - k) * 14) for k in KNOCKS if t >= k] + [0])


def S_herdoor(t, u):
    if T_SLOW - 0.05 <= t < st('r9') - 0.1:
        cam = lerp3((540, 800, 1.25), (540, 760, 1.5), ease(ramp(t, T_SLOW, st('r9'))))
        a = compose('haru', cam, [P('dark'), P('back_off', dy=-40 * ease(ramp(t, T_SLOW, st('r9'))))])
        glow(a, 540, 700, 500, (255, 40, 30), 0.35, cam)
        return grade(a, t, vig=0.75, tint=REDT, shake=10 * knock_shake(t))
    cam = lerp3((540, 980, 1.0), (540, 900, 1.25), ease(ramp(t, T_KNOCK - 1, T_SLOW)))
    a = compose('door', cam, [P('wall'), P('glass')])
    glow(a, 540, 300, 600, (255, 40, 30), 0.3, cam)
    return grade(a * 0.7, t, vig=0.75, tint=REDT, shake=14 * knock_shake(t))


# ---------------------------------------------------------------- r9: grey fingers on the little window
def S_window(t, u):
    cam = lerp3((540, 660, 2.0), (540, 660, 2.5), ease(ramp(t, st('r9'), en('r9'))))
    sl = 8 * ease(ramp(t, st('r9') + 1.2, en('r9')))
    a = compose('door', cam, [P('wall'), P('glass'), P('smear', alpha=ramp(t, st('r9') + 1.0, st('r9') + 2.0)), P('fingers', dy=sl)])
    glow(a, 540, 640, 300, (255, 40, 30), 0.25, cam)
    return grade(a * 0.8, t, vig=0.72, tint=REDT)


# ---------------------------------------------------------------- n10: her palm; the scratch; the timer hits 8:00:00; white
def S_palm(t, u):
    if t >= T_FLIP:
        if t >= T_FLIP + 0.18: return WHITE
        cam = (540, 880, 1.6); a = compose('rule', cam, [P('wall')]); draw_timer(a, cam, t)
        return grade(a, t, vig=0.7, tint=REDT)
    k = ease(ramp(t, T_SCR - 0.3, T_SCR + 0.6))
    cam = lerp3((560, 1300, 1.05), (540, 1120, 2.4), k)
    a = compose('palm', cam, [P('dark'), P('hand'), P('scratch', alpha=1.0)])
    glow(a, 540, 1120, 400, (255, 200, 170), 0.12, cam)
    return grade(a, t, vig=0.78, tint=WARM)


# ---------------------------------------------------------------- the end: RULE 008; then the CTA card: the last full file
FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)
FS = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 64); FT2 = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 44)
FBIG = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 120)
THUMB = Image.open(os.path.join(HERE, '..', '..', 'scp003_long', 'thumb_en_1280x720.jpg')).convert('RGB').resize((960, 540), Image.LANCZOS)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if t < T_CTA:                                                                                # the rule, big
        if u > 0.08:
            d.text((W // 2, 820), 'RULE 008', font=FC, fill=(200, 24, 28), anchor='mm')
            for k, line in enumerate(('NEVER KEEP', 'THE SECRET.')): d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
        return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))
    v = t - T_CTA
    d.text((W // 2, 250), 'RULE 008: NEVER KEEP THE SECRET.', font=FS, fill=(200, 24, 28), anchor='mm')
    d.text((W // 2, 520), 'FULL FILE', font=FBIG, fill=(240, 236, 230), anchor='mm')
    d.text((W // 2, 640), 'the full explanation, in our last episode', font=FT2, fill=(190, 186, 180), anchor='mm')
    k = ease(min(1, v / 0.4)); y = int(lerp(1000, 760, k))
    im.paste((200, 24, 28), (52, y - 8, 1028, y + 548)); im.paste(THUMB, (60, y))
    d.text((W // 2, y + 610), 'SCP-003: If the Power Fails,', font=FT2, fill=(240, 236, 230), anchor='mm')
    d.text((W // 2, y + 666), 'Put Your Bare Hand On It', font=FT2, fill=(240, 236, 230), anchor='mm')
    by = 1640 + 18 * math.sin(v * 7)                                                              # the arrow: down to the link
    d.polygon([(W // 2 - 70, by), (W // 2 + 70, by), (W // 2, by + 90)], fill=(200, 24, 28)); d.rectangle((W // 2 - 26, by - 80, W // 2 + 26, by), fill=(200, 24, 28))
    return grade(np.asarray(im, np.float32), t, vig=0.6, tint=(1, 1, 1), contrast=1.02)


SHOTS = [
    (0.0, 'S_file'), (st('n2') - 0.15, 'S_lab'), (st('r3') - 0.1, 'S_reyes'), (st('n5') - 0.1, 'S_hisdoor'), (st('n6') - 0.1, 'S_rule'),
    (st('n7') - 0.1, 'S_radio'), (T_KNOCK - 0.25, 'S_herdoor'), (st('r9') - 0.1, 'S_window'), (st('n10') - 0.1, 'S_palm'), (T_CARD, 'S_card'),
]


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = [1.0, T_PLAGUE + 0.8, 7.0, 9.0, T_TORE + 0.7, 11.8, 14.0, 17.2, 18.9, 21.0, T_BF[0] + 0.4, 26.5, 29.8, 33.0, 34.0, 35.0,
              36.5, 38.2, 39.6, 41.5, 45.2, 46.6, T_FLIP + 0.1, 48.5, 50.0, 53.5]
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 9; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
