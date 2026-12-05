"""The paper animator for "They Want Out" (after SCP-007, Abdominal Planet): pieces from sets.py, the planet from planet.py.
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
_sp = importlib.util.spec_from_file_location('pl_sets', os.path.join(HERE, 'sets.py')); SK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SK)
HOLLOW, HOLLOW_R, SCALE_X, SCALE_Y, PHOTO, MON, MON_W, MON_H = SK.HOLLOW, SK.HOLLOW_R, SK.SCALE_X, SK.SCALE_Y, SK.PHOTO, SK.MON, SK.MON_W, SK.MON_H
import planet as PL


def W_(w): return [x for x in json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8')) if x[0].lower().startswith(w)]


def globe(a, cam, x, y, r, t, rot=None, **kw):
    """paint the planet at world (x, y), radius r (world px), turning"""
    sx, sy = to_screen(x, y, cam); d = max(8, int(r * 2 * cam[2]))
    PL.paste(a, PL.planet_img(d, (t * 0.12 if rot is None else rot), t, **kw), sx, sy)
    glow(a, x, y, r * 1.25, (120, 180, 255), 0.22, cam)


# ---------------------------------------------------------------- the planet's story, as one curve over time
T_EUCLID = W_('euclid')[0][1]; T_LIGHT = W_('electric')[0][1]; T_DARK = W_('half')[0][1]; T_GONE = W_('gone')[0][1]
T_SIGNAL = st('n8'); T_SCREENS = W_('turned')[0][1] - 0.6; T_SEE = st('n10'); T_CCTV = en('n10') + 1.0
T_BLACK = END - 2.2; T_CARD = END - 1.5


def lights_at(t): return 0.0 if t < st('n5') else ease(ramp(t, W_('cities')[0][1] - 0.3, T_LIGHT + 0.6))
def burn_at(t): return ease(ramp(t, T_DARK - 0.3, T_GONE + 0.2))


# ---------------------------------------------------------------- n1: the file, the danger scale lights EUCLID, push into the photo; him and his planet
def S_file(t, u):
    x = ease(ramp(t, T_EUCLID + 0.9, T_EUCLID + 2.0)); cam = lerp3((540, 900, 1.05), (815, 700, 3.6), x)
    on = ramp(t, T_EUCLID - 0.05, T_EUCLID + 0.15); rg = held(t, T_EUCLID + 0.1, T_EUCLID + 0.6, 5)
    a = compose('file', cam, [P('page'), P('euclid_on', alpha=on), P('ring', alpha=1.0 if rg > 0 else 0, sx=max(rg, 0.01), pivot=(SCALE_X[1] - 118, SCALE_Y)), P('photo')])
    if on > 0: glow(a, SCALE_X[1], SCALE_Y, 120, (255, 180, 60), 0.5 * on, cam)
    mini_man(a, cam, t)
    glow(a, 540, 700, 700, (255, 220, 170), 0.12, cam)
    a = grade(a, t, vig=0.85, tint=(1.0, 0.97, 0.92))
    if t > T_EUCLID + 1.7: a = a * (1 - ramp(t, T_EUCLID + 1.7, T_EUCLID + 2.05)) + room_shot(t, (540, 1000, 1.6), (540, 1060, 2.1), T_EUCLID + 1.7, st('n2')) * ramp(t, T_EUCLID + 1.7, T_EUCLID + 2.05)
    return a


def mini_man(a, cam, t):
    """the photo's subject: a tiny copy of his room drawn as a still, then the planet in it turning"""
    sx, sy = to_screen(PHOTO['cx'], PHOTO['cy'], cam); s = PHOTO['s'] * cam[2]
    sub = room_raw((540, 960, 1.0), t, planet=True)
    im = Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize((max(2, int(W * s * 0.71)), max(2, int(H * s * 0.56))), Image.BILINEAR)
    sw, sh = im.size; x0, y0 = int(sx - sw / 2), int(sy - sh / 2)
    arr = np.asarray(im, np.float32); ax0, ay0, ax1, ay1 = max(x0, 0), max(y0, 0), min(x0 + sw, W), min(y0 + sh, H)
    if ax1 > ax0 and ay1 > ay0: a[ay0:ay1, ax0:ax1] = arr[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]


def room_raw(cam, t, planet=True, wave=0.0, queen=0.0, forms=False, stamps=0, lights=None, burn=None, signal=0.0):
    arm_r = P('arm_wave', rot=-14 * math.sin(t * 9) * (wave > 0), pivot=(780, 900), alpha=1.0 if wave > 0 else 0)
    pcs = [P('wall'), P('man'), P('arm_left'), arm_r if wave > 0 else None, P('arms') if wave <= 0 else None, P('table'),
           P('queen', dx=lerp(0, -150, queen), dy=lerp(0, 40, queen))]
    if forms: pcs += [P('forms')] + [P('denied%d' % k) for k in range(stamps)]
    a = compose('room', cam, [p for p in pcs if p])
    glow(a, 160, 690, 260, (255, 220, 160), 0.35, cam)                                            # the lamp
    if planet: globe(a, cam, HOLLOW[0], HOLLOW[1], HOLLOW_R - 6, t, lights=lights_at(t) if lights is None else lights, burn=burn_at(t) if burn is None else burn, signal=signal, day=0.85)
    return a


def room_shot(t, c0, c1, a0, a1, **kw):
    cam = lerp3(c0, c1, ease(ramp(t, a0, a1)))
    return grade(room_raw(cam, t, **kw), t, vig=0.8, tint=WARM)


# ---------------------------------------------------------------- n2: the planet close; then down to its surface: a ship, a walled town
T_SURF = W_('last')[0][1] - 0.2


def S_globe2(t, u):
    a = np.zeros((H, W, 3), np.float32) + np.array([4, 6, 12], np.float32)
    cam = (540, 960, 1.0); r = lerp(380, 440, ease(min(1, u / 3)))
    globe(a, cam, 540, 960, r, t, day=1.0)
    if t > T_SURF - 0.4: a = a * (1 - ramp(t, T_SURF - 0.4, T_SURF)) + surface_shot(t) * ramp(t, T_SURF - 0.4, T_SURF)
    return grade(a, t, vig=0.85, tint=(1, 1, 1))


def surface_shot(t):
    cam = lerp3((540, 900, 1.0), (500, 950, 1.25), ease(ramp(t, T_SURF, st('n3'))))
    a = compose('surface', cam, [P('sea')])
    return grade(a, t, vig=0.85, tint=WARM)


# ---------------------------------------------------------------- n3: the records: NO MATCH
T_NOMATCH = W_('record')[0][1]


def S_records(t, u):
    cam = lerp3((540, 700, 1.25), (540, 660, 1.45), ease(min(1, u / 3)))
    k = ramp(t, T_NOMATCH - 0.12, T_NOMATCH)
    a = compose('records', cam, [P('sheet'), P('stamp', s=lerp(2.2, 1.0, k), pivot=(540, 660), alpha=k) if t >= T_NOMATCH - 0.12 else None])
    glow(a, 540, 400, 700, (220, 230, 255), 0.1, cam)
    return grade(a, t, vig=0.82, tint=COOL, shake=10 if 0 <= t - T_NOMATCH < 0.25 else 0)


# ---------------------------------------------------------------- n4: his room: he smiles at the chess table; DENIED, DENIED, DENIED
T_ST = [W_('only')[0][1], W_('thing')[0][1], W_('internet')[0][1]]


def S_room(t, u):
    n = sum(t >= x for x in T_ST)
    cam = lerp3((540, 1150, 1.0), (520, 1200, 1.15), ease(min(1, u / 4)))
    a = room_raw(cam, t, forms=True, stamps=n)
    return grade(a, t, vig=0.8, tint=WARM, shake=6 if any(0 <= t - x < 0.15 for x in T_ST) else 0)


# ---------------------------------------------------------------- n5, n6: the WHOLE planet: lights come on; the war turns half of it dark; the telescopes
def S_globe5(t, u):
    a = np.zeros((H, W, 3), np.float32) + np.array([4, 6, 12], np.float32)
    cam = (540, 960, 1.0)
    if t < W_('microscope')[0][1] + 0.2:                                                      # a beat: the scope's lens comes down over it
        globe(a, cam, 540, 1240, 300, t, lights=lights_at(t), day=0.75)
        a = scope_tube(a, t)
    else:
        r = lerp(380, 470, ease(ramp(t, W_('microscope')[0][1], en('n6'))))
        rot = 2.1 + 0.05 * (t - st('n5'))
        globe(a, cam, 540, 960, r, t, rot=rot, lights=lights_at(t), burn=burn_at(t), day=0.72)
        b = burn_at(t)
        if 0 < b < 1 and flick(t, 3, 10) == 0: glow(a, 400 + 200 * b, 900, 60, (255, 140, 40), 0.7, cam)   # a flash in the war
    if t > T_GONE - 0.35: a = a * (1 - ramp(t, T_GONE - 0.35, T_GONE)) + telescopes(t) * ramp(t, T_GONE - 0.35, T_GONE)
    return grade(a, t, vig=0.82, tint=(1, 1, 1))


def scope_tube(a, t):
    k = ease(ramp(t, st('n5'), W_('microscope')[0][1]))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    y = lerp(-200, 700, k)
    if y < 0: return a
    d.rectangle((420, -10, 660, y), fill=(60, 64, 70)); d.rectangle((400, y - 40, 680, y), fill=(36, 38, 44))
    d.rectangle((470, y, 610, y + 80), fill=(20, 20, 24)); d.ellipse((480, y + 60, 600, y + 110), fill=(140, 180, 220))
    return np.asarray(im, np.float32)


def eyepiece(a):
    m = np.hypot(XX - W / 2, YY - 960) > 500
    a[m] = 4; return a


def telescopes(t):
    cam = lerp3((540, 1300, 1.2), (540, 1350, 1.4), ease(ramp(t, T_GONE, st('n7'))))
    up = held(t, T_GONE + 0.1, T_GONE + 0.9, 5)
    a = compose('scopes', cam, [P('hill'), P('scopes_flat', alpha=1 - up), P('scopes_up', alpha=up)])
    return grade(eyepiece(a), t, vig=0.7, tint=COOL)


# ---------------------------------------------------------------- n7: CU on him, the planet below his face: dark half, lit half
T_QUEEN = W_('finished')[0][1]


def S_him(t, u):
    q = ease(held(t, T_QUEEN, T_QUEEN + 0.6, 4))
    cam = lerp3((540, 820, 1.7), (540, 760, 2.0), ease(min(1, u / 4)))
    a = room_raw(cam, t, queen=q, lights=1.0, burn=1.0)
    return grade(a, t, vig=0.75, tint=WARM)


# ---------------------------------------------------------------- n8: push into the lit half; the lights blink together, like a signal
def S_signal(t, u):
    a = np.zeros((H, W, 3), np.float32) + np.array([4, 6, 12], np.float32)
    r = lerp(470, 700, ease(min(1, u / 3)))
    globe(a, (540, 960, 1.0), lerp(540, 700, ease(min(1, u / 3))), 960, r, t, rot=3.5 + 0.04 * (t - st('n8')), lights=1.0, burn=1.0, signal=ramp(t, T_SIGNAL + 0.4, T_SIGNAL + 1.4), day=0.6)
    return grade(a, t, vig=0.8, tint=(1, 1, 1))


# ---------------------------------------------------------------- n9: the control room: the screens wake one by one; HOLD on Haru, lit blue
ORDER = [5, 10, 1, 14, 7, 2, 12, 9, 0, 15, 6, 3, 11, 4, 13, 8]
T_MON = [T_SCREENS + 0.9 * (1 - 0.82 ** k) / 0.18 for k in range(16)]
FW = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 46)


def monitors(a, cam, t, see):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    g = PL.planet_img(90, 2.0 + t * 0.1, t, lights=1.0, burn=1.0, day=0.7) if see else None
    for k, (x, y) in enumerate(MON):
        i = ORDER.index(k)
        if t < T_MON[i]: continue
        x0, y0 = to_screen(x, y, cam); x1, y1 = to_screen(x + MON_W, y + MON_H, cam)
        if not see:
            n = np.random.default_rng(int(t * 30) + k).integers(20, 110, (max(1, int(y1 - y0)) // 6 + 1, max(1, int(x1 - x0)) // 6 + 1))
            st_ = Image.fromarray(n.astype(np.uint8)).resize((max(1, int(x1 - x0)), max(1, int(y1 - y0))), Image.NEAREST).convert('RGB')
            im.paste(Image.blend(st_, Image.new('RGB', st_.size, (40, 90, 200)), 0.5), (int(x0), int(y0)))
        else:
            d.rectangle((x0, y0, x1, y1), fill=(4, 10, 24))
            pg = Image.fromarray(g).resize((int((y1 - y0) * 0.55),) * 2)
            im.paste(pg, (int((x0 + x1) / 2 - pg.width / 2), int(y0 + (y1 - y0) * 0.08)), pg)
            f = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', max(8, int((y1 - y0) * 0.17)))
            d.text(((x0 + x1) / 2, y0 + (y1 - y0) * 0.8), 'WE SEE YOU', font=f, fill=(170, 220, 255), anchor='mm')
    return np.asarray(im, np.float32)


def S_ctrl(t, u):
    if t < T_SCREENS + 2.4 or t >= T_SEE:                                                    # the wall of screens
        see = t >= T_SEE
        cam = lerp3((540, 640, 1.05), (540, 620, 1.2), ease(min(1, u / 4))) if not see else lerp3((540, 640, 1.15), (410, 530, 2.6), ease(ramp(t, T_SEE, T_CCTV)))
        a = compose('control', cam, [P('wall')])
        a = monitors(a, cam, t, see)
        n = sum(t >= x for x in T_MON); glow(a, 540, 700, 700, (80, 140, 255), 0.04 * n, cam)
        return grade(a, t, vig=0.78, tint=COOL)
    cam = lerp3((540, 600, 2.0), (540, 560, 2.5), ease(ramp(t, T_SCREENS + 2.4, T_SEE)))       # HOLD on Haru's face, lit blue
    a = compose('haru', cam, [P('dark'), P('haru_wide')])
    glow(a, 540, 560, 400, (90, 150, 255), 0.45 + 0.08 * flick(t, 2, 6), cam)
    return grade(a, t, vig=0.75, tint=COOL)


# ---------------------------------------------------------------- the end: his cell camera: he looks into the lens and waves; black; the card
FCAM = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 40)


def S_cctv(t, u):
    if t >= T_BLACK: return BLACK
    cam = lerp3((540, 880, 1.0), (560, 800, 1.3), ease(min(1, u / 2)))
    a = room_raw(cam, t, wave=1.0, lights=1.0, burn=1.0, signal=0.6)
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32); g = np.repeat(lum[..., None], 3, 2) * np.array([0.9, 1.0, 0.95], np.float32)
    g = g * 0.75 + a * 0.25                                                                        # grey, but the planet keeps a little colour
    g[::4] *= 0.82; g += np.random.default_rng(int(step(t, 12) * 12)).normal(0, 10, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((60, 70), 'CELL 007   CAM 1   LIVE', font=FCAM, fill=(230, 230, 230))
    if flick(t, 2, 2): d.ellipse((990, 70, 1020, 100), fill=(220, 30, 30))
    return grade(np.asarray(im, np.float32), t, vig=0.85, tint=(1, 1, 1), contrast=1.12)


FC = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150); FC2 = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 96)


def S_card(t, u):
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    if u > 0.15:
        d.text((W // 2, 820), 'RULE 007', font=FC, fill=(200, 24, 28), anchor='mm')
        for k, line in enumerate(('NEVER GIVE HIM', 'THE INTERNET.')):
            d.text((W // 2, 1010 + k * 120), line, font=FC2, fill=(240, 236, 230), anchor='mm')
    return grade(np.asarray(im, np.float32), t, vig=0.9, tint=(1, 1, 1))


SHOTS = [
    (0.0, 'S_file'), (st('n2') - 0.1, 'S_globe2'), (st('n3') - 0.1, 'S_records'), (st('n4') - 0.1, 'S_room'), (st('n5') - 0.1, 'S_globe5'),
    (st('n7') - 0.15, 'S_him'), (st('n8') - 0.1, 'S_signal'), (st('n9') - 0.1, 'S_ctrl'), (T_CCTV, 'S_cctv'), (T_CARD, 'S_card'),
]


def S_n9pre(t, u): return S_ctrl(t, u)


def frame(t):
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= t + 1e-6)
    a, fn = SHOTS[k]
    return Image.fromarray(np.clip(globals()[fn](t, t - a), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True)
    if '--sheet' in sys.argv:
        ts = sorted([a + 0.5 for a, fn in SHOTS] + [T_EUCLID + 0.6, T_EUCLID + 2.6, 6.5, T_SURF + 0.6, T_NOMATCH + 0.3, T_ST[2] + 0.2,
                                                    T_LIGHT + 0.5, (T_DARK + T_GONE) / 2, T_GONE + 0.8, T_QUEEN + 0.8, T_SIGNAL + 2.0,
                                                    T_SCREENS + 1.5, T_SCREENS + 3.0, T_SEE + 0.5, T_CCTV - 0.3, T_CCTV + 0.8, END - 0.3])
        ims = [frame(t).resize((270, 480)) for t in ts]
        cols = 8; S = Image.new('RGB', (cols * 274, ((len(ims) + cols - 1) // cols) * 484))
        for i, im in enumerate(ims): S.paste(im, ((i % cols) * 274, (i // cols) * 484))
        S.save(os.path.join(HERE, 'out', 'check', 'sheet.jpg'), quality=88); print(['%.2f' % t for t in ts])
    else:
        for s in sys.argv[1].split(','):
            frame(float(s)).save(os.path.join(HERE, 'out', 'check', 't_%05.2f.png' % float(s)))
