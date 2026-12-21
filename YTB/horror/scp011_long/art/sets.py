"""Cut-out sets for SCP-011 THE STONE SOLDIER (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-10.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a Civil War memorial on the town green of Woodstock, Vermont: a young soldier carved in granite, a musket at his
side, on a tall stone base. He shoots birds. Our story: Ellen (about forty, cardigan, reading glasses), Daniel (coat, hat),
the soldier living in her house. Every person is a folk.Man puppet; the soldier is one turned to granite by stoneify().
Muzzle flashes, dust, feathers, snow, fire, window light and the phone's ring are drawn live in anim.py.
  green     the town green at dusk: pedestal; the soldier standing / looking / aiming at the sky / aiming at the street /
            leaning down / on the grass; droppings; pigeons; dead birds; cleaners, ladder; the caretakers; Ellen's hand
  face      the stone face close: still / narrow; irises; open mouth; droppings; lids
  town      Woodstock in autumn: the white church, the covered bridge, red and orange trees
  museum    the soldier on black, lit from above; arm up; the musket cutaway; the ball; the tin weathervane and its hole
  house     Ellen's house at the edge of town, snow: the house; the silhouette; the couple; the kiss; Ellen frozen; the hat; the
            hole in the glass; the open door with the soldier; Ellen scrubbing; the car; the bird on the rail; the door ajar
  room      the living room: the fire, the armchair, the window; the soldier reading / still; Ellen with the tea; the soldier
            standing at the window
  kitchen   the kitchen: the wall phone, the sink, the doorway; Ellen on the phone / at the sink; the soldier in the doorway
  ellen     Ellen close: smile / afraid / dust; irises; lids
  file      the desk and every sheet: the page and danger scale, document 011-1, the memo, the test, the clipboard, the log,
            calendar pages; stamps
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S10 = _load('sets010', os.path.join(HOR, 'scp010_long', 'art', 'sets.py'))   # episode 10: helpers on top of episodes 8-9
S8 = S10.S8; S1 = S10.S1
import paper
from paper import Layer, sprite, background, put, R, SS
from folk import Man
from puppet import hand, limb, SKIN, add, rot
text_on, stamp, graded, at = S1.text_on, S1.stamp, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
FH = 'C:/Windows/Fonts/segoepr.ttf'
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
rect, box, ell, full, mix, tl = S8.rect, S8.box, S8.ell, S8.full, S8.mix, S8.tl
NONE, CK, SCALE_C = S8.NONE, S8.CK, S8.SCALE_C
seated = S10.seated
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT                                                          # S8.save writes into our folder
SETS = {}
G_D, G_L = (84, 84, 82), (204, 202, 194)                                # granite: dark and light ends
SNOW = (226, 232, 240); SNOW_D = (170, 180, 198); NIGHT_SKY = (16, 22, 40)
ELLEN = dict(shirt=(150, 80, 70), shirt_d=(112, 56, 50), pants=(70, 66, 80), pants_d=(50, 48, 58), boots=(60, 40, 30), hair='long', hair_c=(110, 76, 50),
             skin=(226, 194, 168))
DANIEL = dict(shirt=(60, 70, 84), shirt_d=(42, 50, 60), pants=(50, 50, 56), pants_d=(36, 36, 40), boots=(30, 26, 24), hair='short', hair_c=(60, 44, 32))
CARE = dict(shirt=(70, 96, 70), shirt_d=(50, 70, 50), pants=(80, 74, 60), pants_d=(60, 54, 44), boots=(40, 32, 26), hair='short', hair_c=(80, 60, 44))
CARE2 = dict(shirt=(90, 110, 140), shirt_d=(64, 80, 104), pants=(60, 62, 70), pants_d=(44, 46, 52), boots=(30, 28, 28), hair='short', hair_c=(40, 32, 26))
CAREW = dict(shirt=(140, 120, 80), shirt_d=(104, 88, 58), pants=(70, 66, 80), pants_d=(50, 48, 58), boots=(50, 36, 28), hair='long', hair_c=(110, 76, 50))
SOLDIER = dict(shirt=(110, 110, 110), shirt_d=(80, 80, 80), pants=(120, 120, 120), pants_d=(86, 86, 86), boots=(70, 70, 70), skin=(150, 150, 150),
               hair='short', hair_c=(100, 100, 100), collar=False)


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def snap(l): return (np.asarray(l.im).copy(), np.asarray(l.a).copy(), np.asarray(l.ink).copy())


def changed(l, sn):
    """a mask of what was drawn on a layer since snap()"""
    return (np.any(np.asarray(l.im) != sn[0], axis=2) | (np.asarray(l.a) != sn[1]) | np.any(np.asarray(l.ink) != sn[2], axis=2))


def stoneify(l, x0=-1e9, x1=1e9, y0=-1e9, y1=1e9, seed=0, mask=None):
    """turn everything drawn on a layer (inside a box, or a mask) into speckled granite: brightness kept, colour gone"""
    a = np.asarray(l.im, np.float32); lum = a @ np.array([0.3, 0.59, 0.11], np.float32) / 255
    v = np.clip((lum - 0.12) / 0.78, 0, 1)[..., None]
    g = np.array(G_D, np.float32) * (1 - v) + np.array(G_L, np.float32) * v
    r = R(seed + 911).random(lum.shape).astype(np.float32)
    g *= (1 + (r > 0.985) * 0.18 - (r < 0.02) * 0.22)[..., None]                 # mica flecks and dark grains
    m = np.zeros(lum.shape, bool); H_, W_ = lum.shape
    m[max(0, int(y0 * SS)):min(H_, int(y1 * SS)), max(0, int(x0 * SS)):min(W_, int(x1 * SS))] = True
    if mask is not None: m &= mask
    a[m] = g[m]; l.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); l.d = ImageDraw.Draw(l.im)
    ink = np.asarray(l.ink, np.float32); il = ink[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32) / 255
    vi = np.clip(il / 0.8, 0, 1)[..., None]; gi = np.array((52, 52, 50), np.float32) * (1 - vi) + np.array(G_L, np.float32) * vi
    ink[..., :3][m] = gi[m]; l.ink = Image.fromarray(np.clip(ink, 0, 255).astype(np.uint8)); l.di = ImageDraw.Draw(l.ink)


def ang_to(p, q): return math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))   # Man arm angle that points from p toward q


def musket(l, butt, muzzle, k, rgb=(120, 112, 100)):
    """a Civil War rifle-musket from the butt to the muzzle: the stock, the long barrel, the bands, the hammer"""
    bx, by = butt; mx, my = muzzle; L = math.hypot(mx - bx, my - by) or 1; dx, dy = (mx - bx) / L, (my - by) / L; nx, ny = -dy, dx
    P = lambda u, v: (bx + dx * u * L + nx * v * k, by + dy * u * L + ny * v * k)
    l.fill([P(0, -34), P(0, 30), P(0.3, 18), P(0.62, 12), P(0.62, -10), P(0.3, -14), P(0.12, -22)], mix(rgb, (60, 40, 30), 0.35), smooth=False)   # stock
    l.fill([P(0.2, -9), P(1.0, -7), P(1.0, 5), P(0.2, 7)], mix(rgb, (40, 40, 44), 0.5), smooth=False)                                             # barrel
    for u in (0.5, 0.68, 0.84): l.stroke([P(u, -12), P(u, 14)], 4 * k + 0.6, mix(rgb, (200, 200, 200), 0.3), taper=False)                         # bands
    l.fill([P(0.24, -10), P(0.27, -26), P(0.3, -22), P(0.28, -10)], (60, 60, 60), smooth=False)                                                    # hammer
    l.stroke([P(0.22, 14), P(0.26, 26), P(0.3, 14)], 3 * k + 0.5, (60, 60, 60))                                                                    # guard


def kepi(l, hx, hy, k, tilt=0.0, rgb=(90, 96, 110)):
    """the Civil War kepi: a flat-topped cap leaning forward, a short visor"""
    P = lambda u, v: (hx + (u * math.cos(tilt) - v * math.sin(tilt)) * k, hy + (u * math.sin(tilt) + v * math.cos(tilt)) * k)
    l.fill([P(-112, -40), P(-100, -150), P(-60, -200), P(70, -186), P(110, -130), P(112, -40)], rgb, smooth=False)
    l.fill([P(-114, -60), P(114, -60), P(114, -34), P(-114, -34)], mix(rgb, (0, 0, 0), 0.3), smooth=False)                 # band
    l.fill([P(-100, -36), P(110, -36), P(140, -12), P(-80, -14)], mix(rgb, (0, 0, 0), 0.5), smooth=False)                   # visor
    l.dot(*P(0, -48), 7 * k + 0.5, (180, 180, 170))


def soldier(l, x, yf, k, pose='stand', look=(0.0, 0.0), head=0, face='calm', seed=0, stone=True, step=False):
    """the stone soldier with his feet at yf. pose: stand (order arms), up (aim at the sky, up-left), street (aim to screen right,
    a little down), lean (head down to listen), hold (the musket across the chest), read (handled by seated in the room)"""
    sn = snap(l) if stone else None
    Y = S8.feet(yf, k); X = x; sh_r, sh_l = (X - 130 * k, Y + 70 * k), (X + 130 * k, Y + 70 * k)
    kw = dict(SOLDIER, face=face, look=look, head=head)
    if step: kw.update(hip_r=-18, kn_r=34, hip_l=6, kn_l=0)
    if pose in ('stand', 'lean'):
        butt = (X - 175 * k, yf - 30 * k); muz = (X - 186 * k, yf - 1290 * k)
        m = Man(X, Y, k, sh_r=-4, el_r=-6, hand_r='grip', sh_l=8, el_l=4, **kw)
    elif pose == 'up':
        d = (-0.72, -0.69); butt = (sh_r[0] + 10 * k, sh_r[1] + 20 * k); muz = (butt[0] + d[0] * 1250 * k, butt[1] + d[1] * 1250 * k)
        sup = (butt[0] + d[0] * 600 * k, butt[1] + d[1] * 600 * k); trg = (butt[0] + d[0] * 200 * k, butt[1] + d[1] * 200 * k)
        m = Man(X, Y, k, sh_l=ang_to(sh_l, sup), el_l=0, hand_l='grip', sh_r=ang_to(sh_r, trg) if math.hypot(trg[0] - sh_r[0], trg[1] - sh_r[1]) > 1 else 30, el_r=-60, hand_r='grip', **kw)
    elif pose == 'street':
        d = (0.97, 0.24); butt = (sh_l[0] - 40 * k, sh_l[1] + 10 * k); muz = (butt[0] + d[0] * 1250 * k, butt[1] + d[1] * 1250 * k)
        sup = (butt[0] + d[0] * 560 * k, butt[1] + d[1] * 560 * k)
        m = Man(X, Y, k, sh_r=ang_to(sh_r, sup), el_r=0, hand_r='grip', sh_l=40, el_l=-90, hand_l='grip', **kw)
    else:   # hold: across the chest, muzzle up-right
        butt = (X - 150 * k, Y + 560 * k); muz = (X + 330 * k, Y - 600 * k)
        m = Man(X, Y, k, sh_r=30, el_r=60, hand_r='grip', sh_l=-30, el_l=-50, hand_l='grip', **kw)
    if pose in ('stand', 'lean'): musket(l, butt, muz, k)
    m.draw(l)
    if pose not in ('stand', 'lean'): musket(l, butt, muz, k)
    hx, hy = add((X, Y), rot((0, -150 * k), -math.radians(head)))
    kepi(l, hx, hy, k, math.radians(head))
    if stone: stoneify(l, seed=seed, mask=changed(l, sn))
    return dict(head=[hx, hy], muzzle=list(muz), butt=list(butt))


def pigeon(l, x, y, s=1.0, fly=False, dead=False, rgb=(120, 124, 136)):
    if dead:
        l.oval(x, y, 34 * s, 14 * s, rgb); l.oval(x + 30 * s, y + 4 * s, 12 * s, 10 * s, mix(rgb, (60, 80, 90), 0.4))
        l.stroke([(x - 30 * s, y - 8 * s), (x - 10 * s, y - 22 * s), (x + 10 * s, y - 10 * s)], 6 * s, mix(rgb, (0, 0, 0), 0.2)); return
    l.oval(x, y, 30 * s, 20 * s, rgb); l.oval(x + 24 * s, y - 16 * s, 12 * s, 12 * s, mix(rgb, (60, 80, 90), 0.4))
    l.fill([(x - 26 * s, y - 4 * s), (x - 56 * s, y - 10 * s), (x - 50 * s, y + 6 * s)], mix(rgb, (0, 0, 0), 0.3), smooth=False)
    l.fill([(x + 34 * s, y - 18 * s), (x + 46 * s, y - 15 * s), (x + 34 * s, y - 12 * s)], (220, 170, 90), smooth=False); l.dot(x + 27 * s, y - 19 * s, 2.6 * s, (20, 10, 10))
    if fly:
        for sd in (-1, 1): l.fill([(x - 10 * s, y - 6 * s), (x - 30 * s + sd * 6 * s, y - 60 * s), (x + 20 * s, y - 50 * s), (x + 14 * s, y - 6 * s)], mix(rgb, (255, 255, 255), 0.15))
    else:
        l.fill([(x - 18 * s, y - 8 * s), (x + 16 * s, y - 10 * s), (x + 10 * s, y + 6 * s), (x - 24 * s, y + 4 * s)], mix(rgb, (0, 0, 0), 0.15))
        l.stroke([(x - 4 * s, y + 18 * s), (x - 6 * s, y + 30 * s)], 2 * s + 0.4, (200, 120, 90)); l.stroke([(x + 8 * s, y + 18 * s), (x + 8 * s, y + 30 * s)], 2 * s + 0.4, (200, 120, 90))


def splat(l, x, y, s=1.0, seed=0):
    g = R(seed); col = (228, 226, 216)
    l.oval(x, y, 13 * s, 8 * s, col); l.oval(x + g.uniform(-6, 6) * s, y - 4 * s, 7 * s, 5 * s, (240, 238, 230))
    for _ in range(2):
        dx = g.uniform(-8, 8) * s; L_ = g.uniform(10, 22) * s; l.stroke([(x + dx, y + 4 * s), (x + dx * 1.1, y + L_)], g.uniform(3, 5) * s, col)


def bucket(l, x, y, s=1.0, rgb=(150, 150, 156)):
    l.fill([(x - 30 * s, y - 50 * s), (x + 30 * s, y - 50 * s), (x + 24 * s, y), (x - 24 * s, y)], rgb, smooth=False)
    l.stroke(ell(x, y - 54 * s, 32 * s, 26 * s, math.pi, 2 * math.pi, 16), 2.4 * s + 0.4, (60, 60, 64)); l.oval(x, y - 50 * s, 30 * s, 6 * s, (90, 120, 150))


def brush(l, x, y, ang, s=1.0):
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    e = (x + d[0] * 120 * s, y + d[1] * 120 * s); l.stroke([(x, y), e], 7 * s, (130, 96, 60), taper=False)
    n = (-d[1], d[0]); l.fill([(e[0] + n[0] * 26 * s, e[1] + n[1] * 26 * s), (e[0] - n[0] * 26 * s, e[1] - n[1] * 26 * s),
                               (e[0] - n[0] * 26 * s + d[0] * 30 * s, e[1] - n[1] * 26 * s + d[1] * 30 * s), (e[0] + n[0] * 26 * s + d[0] * 30 * s, e[1] + n[1] * 26 * s + d[1] * 30 * s)], (220, 200, 140), smooth=False)


def person(x, yf, k, seed, dress, after=None, rim=(170, 160, 150), **pose):
    l = Layer(seed); m = Man(x, S8.feet(yf, k), k, **dress, **pose); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def hat(l, hx, hy, k, rgb=(50, 44, 40)):
    """Daniel's felt hat"""
    l.fill([(hx - 170 * k, hy - 70 * k), (hx + 170 * k, hy - 70 * k), (hx + 150 * k, hy - 50 * k), (hx - 150 * k, hy - 50 * k)], rgb, smooth=False)
    l.fill([(hx - 100 * k, hy - 66 * k), (hx - 90 * k, hy - 170 * k), (hx, hy - 150 * k), (hx + 90 * k, hy - 170 * k), (hx + 100 * k, hy - 66 * k)], rgb)
    l.stroke([(hx - 98 * k, hy - 84 * k), (hx + 98 * k, hy - 84 * k)], 10 * k + 0.6, (120, 40, 36), taper=False)


def glasses(l, hx, hy, k):
    for sd in (-1, 1): l.stroke(ell(hx + sd * 42 * k, hy + 4 * k, 28 * k, 20 * k, 0, 2 * math.pi, 24), 3 * k + 0.6, (60, 44, 36), taper=False)
    l.stroke([(hx - 14 * k, hy), (hx + 14 * k, hy)], 3 * k + 0.6, (60, 44, 36), taper=False)


def head_of(m): return add((m.x, m.y), rot((0, -150 * m.k), -math.radians(m.p['head'])))


# ================================================================ green: the town green at dusk
PED = dict(x=960, top=580, cap=(790, 556, 1130, 586), col=(830, 586, 1090, 880), base=(760, 880, 1160, 960), ground=960)
SK = 0.27


@piece_set
def green():
    cv = background((96, 70, 92), (230, 150, 96), 5001)                                   # dusk: violet to orange
    s = Layer(5002); g = R(5003)
    s.fill([(-20, 700), (300, 660), (700, 690), (1200, 650), (1600, 680), (1940, 660), (1940, 1100), (-20, 1100)], (70, 60, 70))   # far hills
    wins = []
    for i, (x, w, h) in enumerate(((40, 220, 150), (300, 180, 120), (520, 240, 170), (1330, 240, 150), (1620, 260, 180))):
        y = 760; rect(s, x, y - h, x + w, y, mix((210, 200, 186), (170, 150, 140), i / 4)); s.fill([(x - 20, y - h), (x + w / 2, y - h - 70), (x + w + 20, y - h)], (90, 60, 56))
        for q in range(2):
            wx = x + w * (0.28 + 0.44 * q); rect(s, wx - 18, y - h * 0.62, wx + 18, y - h * 0.32, (50, 46, 56)); wins.append([wx, y - h * 0.47])
    rect(s, 1480, 420, 1560, 760, (236, 232, 222)); s.fill([(1470, 420), (1520, 250), (1570, 420)], (236, 232, 222))             # the church spire
    s.oval(1520, 480, 28, 28, (40, 36, 34)); s.oval(1520, 480, 22, 22, (230, 226, 210)); s.stroke([(1520, 480), (1520, 464)], 3, (30, 30, 30)); s.stroke([(1520, 480), (1532, 484)], 3, (30, 30, 30))
    s.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (70, 96, 58))                                                  # the green
    for _ in range(260): x, y = g.uniform(-10, 1930), g.uniform(770, 1090); s.stroke([(x, y), (x + g.uniform(-4, 4), y - g.uniform(6, 16))], 2, (54, 80, 46), taper=False)
    for x in (120, 1800):                                                                                                         # two elms
        s.stroke([(x, 900), (x - 10, 520)], 30, (60, 44, 36), taper=False)
        for _ in range(9): s.oval(x + g.uniform(-150, 150), 470 + g.uniform(-120, 80), g.uniform(70, 120), g.uniform(60, 100), (64, 80, 50))
    s.fill([(840, 1100), (1080, 1100), (1010, 960), (910, 960)], (150, 140, 124), smooth=False)                                                 # the path
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    p = Layer(5004); c = PED
    rect(p, *c['base'], (150, 146, 138)); rect(p, *c['col'], (176, 172, 162)); rect(p, *c['cap'], (160, 156, 148))
    rect(p, c['base'][0] + 30, c['base'][1] - 30, c['base'][2] - 30, c['base'][1], (164, 160, 152))
    rect(p, 880, 660, 1040, 780, (150, 146, 138)); box(p, 880, 660, 1040, 780, 4, (120, 116, 110))
    p.shade([(1010, 586), (1090, 586), (1090, 880), (1010, 880)], k=(0.8, 0.78, 0.82), blur=20)
    pcs['ped'] = (p, dict(rim_rgb=(200, 196, 186), shadow=(8, 10)), lambda im, off: [text_on(im, off, 960, 690 + i * 44, t, FI, 32, (90, 86, 80)) for i, t in enumerate(('1861', 'TO OUR', 'SONS'))])
    meta = {}
    for nm, kw in (('stand', dict()), ('stand_l', dict(look=(-1, 0.2))), ('stand_r', dict(look=(1, 0.2))), ('look_r', dict(head=14, look=(1, 0))),
                   ('up', dict(pose='up', look=(-1, -1))), ('street', dict(pose='street', look=(1, 0.4), face='stern')),
                   ('lean', dict(pose='lean', head=-22, look=(0.6, 1))), ('stand_n', dict(face='stern', look=(0, 0)))):
        L = Layer(5010 + len(pcs)); meta[nm] = soldier(L, 960, PED['top'], SK, seed=5010, **kw); pcs[nm] = (L, dict(rim_rgb=(210, 206, 198), shadow=(6, 8)))
    L = Layer(5030); meta['grass'] = soldier(L, 1320, PED['ground'] + 20, SK * 1.04, seed=5010, step=True, look=(-1, 0)); pcs['grass'] = (L, dict(rim_rgb=(210, 206, 198), shadow=(6, 8)))
    hx, hy = meta['stand']['head']
    sp = Layer(5031)
    for i, (x, y, s_) in enumerate(((hx - 30, hy - 50, 1.0), (hx + 40, hy - 40, 0.8), (hx - 40, hy + 60, 0.9), (hx + 50, hy + 90, 1.0), (hx - 110 * SK - 20, hy + 220 * SK, 1.1), (hx + 140 * SK, hy + 240 * SK, 1.0), (hx - 20, hy + 300 * SK, 0.8))):
        splat(sp, x, y, s_ * 0.8, seed=5032 + i)
    pcs['splat'] = (sp, NONE)
    for nm, (x, y), kw in (('pg_cap', (hx + 6, hy - 196 * SK - 18), {}), ('pg_sh', (hx + 150 * SK, hy + 170 * SK - 12), {}),
                           ('pg_ped', (1060, 540), {}), ('pg_rail', (0, 0), {})):
        if nm == 'pg_rail': continue
        L = Layer(5040 + len(pcs)); pigeon(L, x, y, 0.7, **kw); pcs[nm] = (L, dict(rim_rgb=(200, 200, 206), shadow=(3, 4)))
    L = Layer(5050); pigeon(L, 960, 300, 0.7, fly=True); pcs['pg_fly'] = (L, dict(rim_rgb=(200, 200, 206), shadow=None))
    dead = []
    for i, (x, y) in enumerate(((620, 990), (1240, 1010), (760, 1060), (1400, 980), (520, 1040), (1100, 1050))):
        L = Layer(5060 + i); pigeon(L, x, y, 0.8, dead=True); pcs['dead%d' % i] = (L, dict(rim_rgb=(200, 200, 206), shadow=(3, 4))); dead.append([x, y])
    def clean_after(sd):
        def f(l, m):
            J = m.J(); w = J['wr_r'] if sd < 0 else J['wr_l']; bucket(l, m.x + sd * 150 * m.k, S8.feet(PED['ground'] + 20, m.k) + 1310 * m.k, 1.2)
            brush(l, *J['wr_l'], -160, 0.9)
        return f
    pcs['cleaners'] = None
    cl = Layer(5070)
    for x, dr, sd, lk in ((640, CARE, -1, (0.8, -0.8)), (1290, CARE2, 1, (-0.8, -0.8))):
        m = Man(x, S8.feet(PED['ground'] + 30, 0.3), 0.3, face='afraid' if sd > 0 else 'normal', look=lk, sh_r=-6, el_r=-4, sh_l=-150 if sd < 0 else 10, el_l=-10 if sd < 0 else 4, hand_l='grip', **dr)
        m.draw(cl); bucket(cl, x + sd * 70, PED['ground'] + 30, 1.0)
        if sd < 0: J = m.J(); brush(cl, *J['wr_l'], -170, 1.0)
    pcs['cleaners'] = (cl, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    ld = Layer(5071)                                                                                                 # the ladder against the base, a man on it, one watching
    for x in (1110, 1190): ld.stroke([(x, PED['ground'] + 20), (x - 80, 420)], 10, (150, 110, 70), taper=False)
    for q in range(9): y = PED['ground'] + 20 - q * 60; ld.stroke([(1110 - (PED['ground'] + 20 - y) * 80 / 520, y), (1190 - (PED['ground'] + 20 - y) * 80 / 520, y)], 7, (150, 110, 70), taper=False)
    m = Man(1170, 470, 0.26, back=True, sh_r=-150, el_r=-20, sh_l=10, el_l=10, hand_r='grip', **CARE); m.draw(ld); J = m.J(); brush(ld, *J['wr_r'], -200, 0.8)
    m = Man(760, S8.feet(PED['ground'] + 40, 0.3), 0.3, face='afraid', look=(0.6, -1), **CARE2); m.draw(ld); bucket(ld, 690, PED['ground'] + 40, 1.0)
    pcs['ladder'] = (ld, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    def cap(l, m):
        hx_, hy_ = head_of(m); l.fill([(hx_ - 106 * m.k, hy_ - 60 * m.k), (hx_ - 90 * m.k, hy_ - 150 * m.k), (hx_ + 90 * m.k, hy_ - 150 * m.k), (hx_ + 106 * m.k, hy_ - 60 * m.k)], (180, 60, 40))
        l.fill([(hx_ - 10 * m.k, hy_ - 70 * m.k), (hx_ + 180 * m.k, hy_ - 60 * m.k), (hx_ + 170 * m.k, hy_ - 40 * m.k), (hx_ - 10 * m.k, hy_ - 50 * m.k)], (150, 46, 30), smooth=False)
    pcs['care'] = person(620, PED['ground'] + 40, 0.32, 5072, CARE, after=cap, face='grin', look=(0.8, -1), head=-10, sh_r=-150, el_r=-40, sh_l=150, el_l=40, hand_r='open', hand_l='open')
    pcs['care_lo'] = person(620, PED['ground'] + 40, 0.32, 5073, CARE, after=cap, face='afraid', look=(0.8, -1), head=-6)
    pcs['carew'] = person(1180, PED['ground'] + 30, 0.3, 5074, CAREW, face='normal', look=(-1, -1), head=-14, sh_l=-160, el_l=-20, hand_l='open')
    pcs['ellen_h'] = person(1180, PED['ground'] + 30, 0.3, 5075, ELLEN, after=lambda l, m: glasses(l, *head_of(m), m.k), face='normal', look=(-1, -1), head=-10, sh_r=-80, el_r=-10, hand_r='open')
    return cv, pcs, dict(windows=wins, dead=dead, muzzle_up=meta['up']['muzzle'], muzzle_st=meta['street']['muzzle'], head=meta['stand']['head'],
                         head_lean=meta['lean']['head'], clock=[1520, 480], pivots={'pg_fly': [960, 300]})


# ================================================================ face: the stone face close
FX, FY = 960, 560


def stone_face(L, x, y, s, mood='still', streak=False):
    P = lambda u, v: (x + u * s, y + v * s)
    L.fill([P(-420, 380), P(-160, 300), P(160, 300), P(420, 380), P(460, 700), P(-460, 700)], (120, 120, 120))          # the shoulders, the coat
    L.fill([P(-90, 160), P(90, 160), P(100, 320), P(-100, 320)], (150, 150, 150), smooth=False)                              # the neck
    for sd in (-1, 1): L.fill([P(0, 300), P(sd * 120, 290), P(sd * 70, 380)], (100, 100, 100), smooth=False)                # the coat collar
    for q in range(3): L.dot(x, y + (380 + q * 90) * s, 12 * s, (190, 190, 180))                                            # buttons
    L.oval(x, y, 200, 250, (160, 160, 158)) if False else L.oval(x, y, 200 * s, 250 * s, (160, 160, 158))
    L.oval(x - 196 * s, y + 20 * s, 30 * s, 54 * s, (130, 130, 128)); L.oval(x + 196 * s, y + 20 * s, 30 * s, 54 * s, (130, 130, 128))
    for sd in (-1, 1):
        ex, ey = x + sd * 78 * s, y + 10 * s
        L.oval(ex, ey, 46 * s, 22 * s if mood == 'narrow' else 32 * s, (196, 196, 190))
        L.stroke([P(sd * 30, -46 + (10 if mood == 'narrow' else 0) * -sd * 0 + (14 if mood == 'narrow' else 0)), P(sd * 128, -60 + (0 if mood != 'narrow' else -6))], 16 * s, (110, 110, 108))
    L.stroke([P(-6, 40), P(-20, 130), P(10, 140)], 6 * s, (110, 110, 108))                                                    # nose
    L.stroke([P(-60, 196), P(0, 200), P(60, 194)], 7 * s, (100, 100, 98))                                                     # mouth
    L.shade(oval=(x + 150 * s, y + 60 * s, 90 * s, 220 * s), k=(0.82, 0.82, 0.84), blur=40 * s)
    kepi(L, x, y - 20 * s, 1.9 * s)
    stoneify(L, seed=5101)


@piece_set
def face():
    cv = background((70, 60, 70), (150, 100, 80), 5100)
    pcs = {}
    for mood in ('still', 'narrow'):
        L = Layer(5102 + len(pcs)); stone_face(L, FX, FY, 1.0, mood); pcs[mood] = (L, dict(rim_rgb=(210, 206, 198), shadow=(6, 8)))
    ir = Layer(5110)
    for sd in (-1, 1): ir.oval(FX + sd * 78, FY + 12, 16, 16, (104, 104, 102)); ir.dot(FX + sd * 78, FY + 12, 6, (60, 60, 58))
    pcs['irises'] = (ir, NONE)
    ld = Layer(5111)
    for sd in (-1, 1): ld.oval(FX + sd * 78, FY + 8, 50, 36, (150, 150, 148)); ld.stroke([(FX + sd * 78 - 44, FY + 14), (FX + sd * 78 + 44, FY + 14)], 5, (100, 100, 98))
    stoneify(ld, seed=5112); pcs['lids'] = (ld, NONE)
    mo = Layer(5113); mo.oval(FX, FY + 204, 52, 30, (60, 58, 56)); mo.oval(FX, FY + 190, 54, 12, (150, 150, 148)); stoneify(mo, seed=5114); pcs['mouth'] = (mo, NONE)
    sp = Layer(5115)
    for i, (x, y, s_) in enumerate(((FX - 150, FY - 300, 2.2), (FX + 120, FY - 330, 1.8), (FX - 330, FY + 420, 2.6), (FX + 300, FY + 400, 2.4), (FX + 170, FY - 120, 1.4), (FX - 120, FY + 90, 1.2))):
        splat(sp, x, y, s_, seed=5116 + i)
    pcs['splat'] = (sp, NONE)
    return cv, pcs, dict(face=[FX, FY], mouth=[FX, FY + 204])


# ================================================================ town: Woodstock in autumn
@piece_set
def town():
    cv = background((150, 186, 214), (240, 220, 190), 5200)
    s = Layer(5201); g = R(5202)
    s.fill([(-20, 560), (400, 470), (900, 520), (1400, 450), (1940, 520), (1940, 1100), (-20, 1100)], (140, 120, 90))
    for _ in range(70):
        x, y = g.uniform(-40, 1960), g.uniform(470, 640)
        s.oval(x, y, g.uniform(40, 90), g.uniform(30, 60), [(196, 90, 40), (220, 150, 50), (170, 60, 40), (200, 120, 50), (120, 110, 60)][int(g.uniform(0, 5))])
    rect(s, 1240, 380, 1460, 700, (240, 238, 230)); s.fill([(1220, 380), (1350, 290), (1480, 380)], (200, 196, 190))          # the white church
    rect(s, 1320, 180, 1380, 300, (240, 238, 230)); s.fill([(1310, 180), (1350, 60), (1390, 180)], (240, 238, 230))
    for q in range(3): rect(s, 1270 + q * 64, 470, 1300 + q * 64, 560, (80, 90, 110))
    rect(s, 1320, 600, 1380, 700, (120, 80, 60))
    s.fill([(-20, 760), (1940, 740), (1940, 1100), (-20, 1100)], (100, 120, 70))
    s.fill([(-20, 860), (1940, 840), (1940, 960), (-20, 980)], (70, 110, 150))                                              # the river
    rect(s, 200, 700, 900, 860, (150, 50, 40)); s.fill([(180, 700), (550, 600), (920, 700)], (90, 70, 60))                    # the covered bridge
    rect(s, 470, 740, 630, 860, (40, 30, 26))
    for q in range(10): s.stroke([(220 + q * 70, 710), (220 + q * 70, 860)], 3, (120, 40, 32), taper=False)
    for _ in range(40):
        x, y = g.uniform(-40, 1960), g.uniform(960, 1100); s.oval(x, y, g.uniform(50, 110), g.uniform(30, 60), [(200, 96, 40), (226, 160, 50), (180, 64, 40)][int(g.uniform(0, 3))])
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    lf = Layer(5203)
    for _ in range(18): x, y = g.uniform(0, 1920), g.uniform(0, 1080); lf.oval(x, y, 12, 7, (210, 110, 40))
    return cv, {'leaves': (lf, dict(rim_rgb=(230, 190, 140), shadow=(2, 3)))}


# ================================================================ museum: the soldier on black
@piece_set
def museum():
    cv = background((20, 20, 22), (6, 6, 8), 5300)
    b = Layer(5301); full(b, (16, 16, 18)); b.fill(ell(960, 1000, 420, 70), (40, 40, 42)); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for nm, kw in (('soldier', dict()), ('arm_up', dict(pose='up', look=(-1, -1))), ('street', dict(pose='street', face='stern', look=(1, 0.4)))):
        L = Layer(5302 + len(pcs)); soldier(L, 960, 1010, 0.52, seed=5302, **kw); pcs[nm] = (L, dict(rim_rgb=(210, 206, 198), shadow=(8, 10)))
    ct = Layer(5310)                                                                                                    # the musket cutaway
    rect(ct, 200, 470, 1720, 560, (110, 108, 104)); rect(ct, 200, 490, 1720, 540, (40, 40, 42))
    for x in (500, 900, 1300): ct.stroke([(x, 460), (x, 570)], 8, (150, 150, 146), taper=False)
    ct.fill([(80, 420), (240, 470), (240, 560), (80, 640)], (120, 116, 110), smooth=False)
    stoneify(ct, seed=5311); pcs['cut'] = (ct, dict(rim_rgb=(200, 196, 190), shadow=(6, 8)))
    bl = Layer(5312); bl.oval(430, 515, 22, 22, (170, 168, 162)); stoneify(bl, seed=5313); pcs['ball'] = (bl, dict(rim_rgb=(200, 196, 190), shadow=(3, 4)))
    pw = Layer(5314); g = R(5315)
    for _ in range(80): pw.dot(330 + g.uniform(-40, 40), 515 + g.uniform(-18, 18), g.uniform(1.5, 4), (150, 148, 140))
    pcs['powder'] = (pw, NONE)
    vn = Layer(5316)                                                                                                    # a tin weathervane: a rooster on an arrow
    vn.stroke([(960, 900), (960, 380)], 10, (70, 70, 76), taper=False); vn.stroke([(700, 380), (1220, 380)], 8, (70, 70, 76), taper=False)
    vn.fill([(1220, 360), (1260, 380), (1220, 400)], (70, 70, 76), smooth=False); vn.fill([(700, 350), (660, 380), (700, 410), (730, 380)], (70, 70, 76), smooth=False)
    vn.fill([(820, 360), (880, 220), (960, 180), (1010, 120), (1050, 150), (1030, 200), (1100, 260), (1140, 200), (1150, 300), (1090, 360)], (170, 150, 110))
    vn.fill([(1010, 120), (1020, 90), (1036, 110)], (190, 60, 50), smooth=False)
    pcs['vane'] = (vn, dict(rim_rgb=(220, 200, 160), shadow=(6, 8)))
    hl = Layer(5317); hl.oval(990, 270, 26, 26, (16, 16, 18)); g = R(5318)
    for q in range(8): a = q / 8 * 2 * math.pi; hl.stroke([(990 + math.cos(a) * 24, 270 + math.sin(a) * 24), (990 + math.cos(a) * 40, 270 + math.sin(a) * 40)], 5, (140, 124, 90))
    pcs['hole'] = (hl, NONE)
    return cv, pcs, dict(ball_from=[430, 515], vane_hole=[990, 270], muzzle_up=[960 - 0.72 * 1250 * 0.6, 0])


# ================================================================ house: Ellen's house in the snow
HOUSE = dict(x0=560, y0=380, x1=1360, y1=840, door=(1050, 620, 1150, 840), win=(700, 520, 900, 700), porch_y=840)


@piece_set
def house():
    cv = background(NIGHT_SKY, (40, 50, 76), 5400)
    s = Layer(5401); g = R(5402)
    for _ in range(140): s.dot(g.uniform(-20, 1940), g.uniform(-20, 420), g.uniform(0.6, 2.0), (200, 206, 226))
    s.fill([(-20, 620), (500, 560), (1000, 600), (1500, 540), (1940, 600), (1940, 1100), (-20, 1100)], (36, 44, 66))
    for _ in range(14):                                                                                                    # pines
        x, y = g.uniform(-20, 1940), g.uniform(560, 640); h = g.uniform(140, 240)
        if 480 < x < 1440: continue
        s.fill([(x, y - h), (x - h * 0.35, y), (x + h * 0.35, y)], (24, 36, 40), smooth=False); s.fill([(x, y - h), (x - h * 0.2, y - h * 0.4), (x + h * 0.2, y - h * 0.4)], (190, 200, 216), smooth=False)
    s.fill([(-20, 820), (1940, 800), (1940, 1100), (-20, 1100)], SNOW)
    s.fill([(1040, 1100), (1240, 1100), (1150, 860), (1060, 860)], SNOW_D)                                                 # the path
    for _ in range(40): x, y = g.uniform(0, 1920), g.uniform(830, 1090); s.oval(x, y, g.uniform(20, 60), 6, (206, 214, 228))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    h = Layer(5403); c = HOUSE
    rect(h, c['x0'], c['y0'], c['x1'], c['y1'], (150, 110, 90)); h.fill([(c['x0'] - 60, c['y0']), (960, c['y0'] - 230), (c['x1'] + 60, c['y0'])], (60, 50, 56))
    h.fill([(c['x0'] - 70, c['y0'] + 4), (960, c['y0'] - 236), (c['x1'] + 70, c['y0'] + 4), (c['x1'] + 40, c['y0'] - 20), (960, c['y0'] - 206), (c['x0'] - 40, c['y0'] - 20)], SNOW)
    for q in range(12): h.stroke([(c['x0'], c['y0'] + 30 + q * 36), (c['x1'], c['y0'] + 30 + q * 36)], 2, (120, 86, 70), taper=False)
    rect(h, *c['door'], (80, 50, 36)); h.dot(1135, 740, 6, (200, 170, 90))
    rect(h, c['win'][0] - 14, c['win'][1] - 14, c['win'][2] + 14, c['win'][3] + 14, (230, 226, 214)); rect(h, *c['win'], (255, 206, 130))
    rect(h, 1210, 520, 1300, 620, (40, 40, 50)); rect(h, 1200, 220, 1250, 330, (110, 80, 70))
    rect(h, c['x0'] - 20, 820, c['x1'] + 20, 846, (110, 80, 60))                                                         # porch boards
    for x in (980, 1220): rect(h, x - 10, 580, x + 10, 830, (230, 226, 214))                                              # porch posts
    rect(h, 960, 570, 1240, 590, (230, 226, 214)); h.oval(1100, 600, 14, 10, (255, 230, 170))                             # roof edge, the porch lamp
    rect(h, 1220, 720, 1360, 734, (230, 226, 214))                                                                       # the rail
    pcs['house'] = (h, dict(rim_rgb=(200, 190, 180), shadow=(6, 8)))
    wx0, wy0, wx1, wy1 = c['win']
    cu = Layer(5404)                                                                                                    # curtains open, the window cross
    cu.fill([(wx0, wy0), (wx0 + 40, wy0), (wx0 + 24, wy1), (wx0, wy1)], (170, 60, 50), smooth=False); cu.fill([(wx1, wy0), (wx1 - 40, wy0), (wx1 - 24, wy1), (wx1, wy1)], (170, 60, 50), smooth=False)
    cu.stroke([(800, wy0), (800, wy1)], 8, (230, 226, 214), taper=False); cu.stroke([(wx0, 610), (wx1, 610)], 8, (230, 226, 214), taper=False)
    pcs['curtains'] = (cu, NONE)
    sh = Layer(5405); soldier(sh, 800, 720, 0.13, seed=5406, stone=False)
    a = np.asarray(sh.a); im = np.zeros(np.asarray(sh.im).shape, np.uint8) + np.array((30, 22, 20), np.uint8); sh.im = Image.fromarray(im); sh.d = ImageDraw.Draw(sh.im)
    sh.ink = Image.new('RGBA', sh.ink.size, (0, 0, 0, 0)); sh.di = ImageDraw.Draw(sh.ink); sh.ops = []
    wm = Image.new('L', sh.a.size, 0); ImageDraw.Draw(wm).rectangle((wx0 * SS, wy0 * SS, wx1 * SS, wy1 * SS), fill=255)
    sh.a = Image.fromarray(np.minimum(np.asarray(sh.a), np.asarray(wm))); sh.da = ImageDraw.Draw(sh.a)
    pcs['silh'] = (sh, NONE)
    ch = Layer(5407); ch.fill([(730, 640), (740, 600), (780, 590), (790, 640), (790, 700), (730, 700)], (120, 50, 40)); pcs['chair'] = (ch, NONE)   # the empty chair by the fire
    gl = Layer(5408); gl.oval(860, 560, 14, 14, (30, 26, 24))
    for q in range(10): a_ = q / 10 * 2 * math.pi; gl.stroke([(860, 560), (860 + math.cos(a_) * (40 + 20 * (q % 2)), 560 + math.sin(a_) * (40 + 20 * (q % 2)))], 2.4, (240, 240, 250))
    pcs['crack'] = (gl, NONE)
    def dan_hat(l, m): hat(l, *head_of(m), m.k)
    def el_g(l, m): glasses(l, *head_of(m), m.k)
    walk = Layer(5409)
    Man(1180, S8.feet(1000, 0.2), 0.2, face='grin', look=(-1, 0), hip_r=-14, kn_r=20, hip_l=10, sh_r=10, sh_l=-10, **DANIEL).draw(walk); dan_hat(walk, Man(1180, S8.feet(1000, 0.2), 0.2, **DANIEL))
    m = Man(1080, S8.feet(1000, 0.19), 0.19, face='normal', look=(-1, -0.6), head=-8, hip_r=10, hip_l=-12, kn_l=20, **ELLEN); m.draw(walk); el_g(walk, m)
    pcs['walk'] = (walk, dict(rim_rgb=(200, 200, 210), shadow=(3, 5)))
    ks = Layer(5410)
    m = Man(1150, S8.feet(840, 0.2), 0.2, face='calm', look=(-1, 0), head=-16, sh_r=40, el_r=40, **DANIEL); m.draw(ks); dan_hat(ks, m)
    m = Man(1070, S8.feet(840, 0.19), 0.19, face='afraid', look=(-1, -0.4), head=6, **ELLEN); m.draw(ks); el_g(ks, m)
    pcs['kiss'] = (ks, dict(rim_rgb=(200, 200, 210), shadow=(3, 5)))
    fz = Layer(5411); m = Man(1070, S8.feet(860, 0.19), 0.19, face='afraid', look=(1, 0), sh_r=-30, el_r=-60, sh_l=30, el_l=60, hand_r='claw', hand_l='claw', **ELLEN); m.draw(fz); el_g(fz, m)
    pcs['frozen'] = (fz, dict(rim_rgb=(200, 200, 210), shadow=(3, 5)))
    ht = Layer(5412); hat(ht, 1260, 1000, 0.3); pcs['hat'] = (ht, dict(rim_rgb=(200, 200, 210), shadow=(3, 4)))
    dr = Layer(5413); x0, y0, x1, y1 = c['door']; rect(dr, x0, y0, x1, y1, (255, 200, 120))                               # the open door, light behind
    dr.fill([(x1, y0), (x1 + 60, y0 - 20), (x1 + 60, y1 + 10), (x1, y1)], (80, 50, 36), smooth=False)
    soldier(dr, 1100, 830, 0.15, pose='street', face='stern', look=(1, 0.3), seed=5414)
    pcs['door'] = (dr, dict(rim_rgb=(200, 190, 180), shadow=(4, 6)))
    dc = Layer(5415); rect(dc, x0, y0, x0 + 22, y1, (255, 200, 120)); pcs['ajar'] = (dc, NONE)
    sc_ = Layer(5416); m = Man(1000, 840 - 600 * 0.2, 0.2, kneel=True, back=False, face='calm', look=(0, 1), head=18, sh_r=-40, el_r=-60, sh_l=20, el_l=40, hand_r='grip', **ELLEN)
    m.draw(sc_); el_g(sc_, m); J = m.J(); brush(sc_, *J['wr_r'], 30, 0.6); bucket(sc_, 1120, 846, 0.8)
    pcs['scrub'] = (sc_, dict(rim_rgb=(200, 200, 210), shadow=(3, 5)))
    st = Layer(5417); m = Man(1180, S8.feet(860, 0.19), 0.19, face='stern', look=(1, 0), head=10, sh_l=-120, el_l=-20, hand_l='open', **ELLEN); m.draw(st); el_g(st, m)
    pcs['wave'] = (st, dict(rim_rgb=(200, 200, 210), shadow=(3, 5)))
    car = Layer(5418); x, y, k = 1700, 1000, 0.9
    rect(car, x - 220 * k, y - 90 * k, x + 220 * k, y - 20 * k, (110, 40, 40)); car.fill([(x - 130 * k, y - 90 * k), (x - 80 * k, y - 150 * k), (x + 100 * k, y - 150 * k), (x + 150 * k, y - 90 * k)], (110, 40, 40), smooth=False)
    car.fill([(x - 114 * k, y - 94 * k), (x - 74 * k, y - 140 * k), (x + 6 * k, y - 140 * k), (x + 6 * k, y - 94 * k)], (40, 50, 70), smooth=False)
    for q in (-1, 1): car.oval(x + q * 140 * k, y - 16 * k, 38 * k, 38 * k, (16, 16, 16))
    car.oval(x - 214 * k, y - 66 * k, 16 * k, 12 * k, (255, 240, 200))
    pcs['car'] = (car, dict(rim_rgb=(200, 200, 210), shadow=(4, 6)))
    bd = Layer(5419); pigeon(bd, 1300, 700, 0.6); pcs['bird'] = (bd, dict(rim_rgb=(200, 200, 206), shadow=(3, 4)))
    bf = Layer(5420); pigeon(bf, 1400, 600, 0.6, fly=True); pcs['bird_fly'] = (bf, dict(rim_rgb=(200, 200, 206), shadow=None))
    return cv, pcs, dict(win=list(c['win']), door=list(c['door']), lamp=[1100, 600], muzzle=[1100 + 0.97 * 1250 * 0.15, 0])


# ================================================================ room: the living room by the fire
FIRE = (1500, 760)


@piece_set
def room():
    cv = background((90, 60, 44), (40, 26, 20), 5500)
    s = Layer(5501); g = R(5502)
    full(s, (110, 76, 56))
    for q in range(16): s.stroke([(q * 130, -20), (q * 130, 820)], 3, (96, 64, 48), taper=False)                           # wallpaper stripes
    s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (90, 56, 36))
    for q in range(8): s.stroke([(-20, 840 + q * 34), (1940, 840 + q * 34)], 2, (70, 44, 30), taper=False)
    rect(s, 1300, 460, 1700, 830, (150, 140, 130)); rect(s, 1360, 600, 1640, 830, (30, 20, 16)); rect(s, 1270, 440, 1730, 480, (120, 80, 60))   # fireplace
    for x in (1380, 1520, 1600): s.oval(x, 460 - 20, 14, 20, (230, 220, 200))                                             # candles, a clock
    rect(s, 140, 200, 520, 640, (60, 40, 30))
    for r_ in range(4):
        for q in range(10): rect(s, 160 + q * 34, 220 + r_ * 104, 186 + q * 34, 300 + r_ * 104, [(150, 50, 40), (60, 80, 120), (170, 140, 80), (60, 100, 70)][(q + r_) % 4])
    rect(s, 620, 220, 940, 620, (230, 226, 214)); rect(s, 640, 240, 920, 600, (30, 40, 70))                                   # the window, night
    s.stroke([(780, 240), (780, 600)], 8, (230, 226, 214), taper=False); s.stroke([(640, 420), (920, 420)], 8, (230, 226, 214), taper=False)
    for _ in range(30): s.dot(g.uniform(645, 915), g.uniform(245, 595), 2, (220, 226, 240))
    s.fill([(600, 220), (650, 220), (640, 640), (590, 640)], (170, 60, 50), smooth=False); s.fill([(960, 220), (910, 220), (920, 640), (970, 640)], (170, 60, 50), smooth=False)
    s.fill(ell(1000, 980, 520, 90), (130, 50, 46))                                                                         # rug
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    ar = Layer(5503); ar.fill([(1060, 900), (1040, 520), (1100, 460), (1260, 460), (1320, 520), (1300, 900)], (120, 46, 40))   # the armchair
    ar.fill([(1010, 640), (1080, 600), (1100, 900), (1020, 900)], (100, 38, 34)); ar.fill([(1350, 640), (1280, 600), (1260, 900), (1340, 900)], (100, 38, 34))
    pcs['chair'] = (ar, dict(rim_rgb=(200, 150, 120), shadow=(6, 8)))
    def rd(after_book=True):
        def f(l, m):
            if after_book:
                J = m.J(); cx_, cy_ = (J['wr_r'][0] + J['wr_l'][0]) / 2, (J['wr_r'][1] + J['wr_l'][1]) / 2 - 20
                l.fill([(cx_ - 70, cy_ - 50), (cx_, cy_ - 40), (cx_ + 70, cy_ - 50), (cx_ + 70, cy_ + 30), (cx_, cy_ + 40), (cx_ - 70, cy_ + 30)], (240, 234, 214), smooth=False)
                l.stroke([(cx_, cy_ - 40), (cx_, cy_ + 40)], 3, (120, 110, 90))
            hx_, hy_ = head_of(m); kepi(l, hx_, hy_, m.k, math.radians(m.p['head']))
            musket(l, (1340, 900), (1390, 360), m.k)
        return f
    for nm, kw in (('read', dict(head=10, look=(0, 1), hands=dict(sh_r=20, el_r=70, sh_l=-20, el_l=-70, hand_r='grip', hand_l='grip'), after=rd(True))),
                   ('still', dict(head=0, face='stern', look=(-1, 0.2), hands=dict(sh_r=-4, el_r=-30, sh_l=4, el_l=30, hand_r='fist', hand_l='fist'), after=rd(False)))):
        L = Layer(5510 + len(pcs)); seated(L, 1180, 740, 0.3, **{**SOLDIER, 'face': kw.pop('face', 'calm')}, **kw); stoneify(L, seed=5520); pcs[nm] = (L, dict(rim_rgb=(210, 206, 198), shadow=(6, 8)))
    def tea(l, m):
        glasses(l, *head_of(m), m.k); J = m.J(); x_, y_ = J['wr_l']
        l.fill([(x_ - 20, y_ - 30), (x_ + 30, y_ - 30), (x_ + 26, y_ + 10), (x_ - 16, y_ + 10)], (230, 226, 214), smooth=False); l.stroke([(x_ + 30, y_ - 20), (x_ + 60, y_ - 44)], 6, (230, 226, 214))
    pcs['ellen'] = person(820, 930, 0.3, 5530, ELLEN, after=tea, face='grin', look=(1, 0), sh_l=-70, el_l=-30, hand_l='grip')
    wl = Layer(5531); soldier(wl, 780, 640, 0.2, seed=5532, look=(0, 0), face='blank'); pcs['window'] = (wl, dict(rim_rgb=(210, 206, 198), shadow=(4, 6)))
    return cv, pcs, dict(fire=list(FIRE), lamp=[1500, 440])


# ================================================================ kitchen: the phone, the sink, the doorway
DOOR = (1380, 260, 1640, 900)


@piece_set
def kitchen():
    cv = background((200, 190, 160), (120, 100, 80), 5600)
    s = Layer(5601); g = R(5602)
    full(s, (206, 196, 168))
    for y in range(380, 640, 40):
        for x in range(0, 1300, 40): rect(s, x + 2, y + 2, x + 38, y + 38, (226, 224, 214))                                  # tiles
    rect(s, -20, 640, 1300, 900, (150, 110, 80)); rect(s, -20, 620, 1300, 650, (200, 196, 186))                             # counter
    for q in range(4): box(s, 40 + q * 310, 680, 320 + q * 310, 880, 4, (120, 84, 60))
    rect(s, 300, 560, 640, 630, (190, 196, 204)); s.stroke([(460, 560), (460, 480), (520, 480)], 10, (170, 176, 184), taper=False)   # sink, tap
    rect(s, 280, 120, 680, 360, (230, 226, 214)); rect(s, 300, 140, 660, 340, (30, 40, 70))                                   # window
    s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (170, 160, 150))
    for q in range(12): s.stroke([(q * 170, 900), (q * 200 - 300, 1100)], 2, (140, 130, 120), taper=False)
    rect(s, *DOOR, (60, 44, 36)); rect(s, DOOR[0] + 20, DOOR[1] + 20, DOOR[2] - 20, DOOR[3], (40, 26, 20))                  # the dark doorway
    rect(s, 1000, 300, 1080, 440, (150, 40, 36)); rect(s, 1014, 316, 1066, 360, (230, 226, 214))                             # the wall phone
    rect(s, 1700, 500, 1900, 900, (120, 90, 70))                                                                              # a table edge
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    def phone(l, m):
        glasses(l, *head_of(m), m.k); J = m.J(); hx_, hy_ = head_of(m)
        l.fill([(hx_ - 140 * m.k, hy_ - 40 * m.k), (hx_ - 110 * m.k, hy_ - 60 * m.k), (hx_ - 100 * m.k, hy_ + 80 * m.k), (hx_ - 130 * m.k, hy_ + 90 * m.k)], (150, 40, 36), smooth=False)
        l.stroke([(hx_ - 120 * m.k, hy_ + 90 * m.k), (hx_ - 80 * m.k, hy_ + 300 * m.k), (1020, 470), (1040, 440)], 3, (40, 30, 30))
    pcs['phone'] = person(900, 900, 0.32, 5603, ELLEN, after=phone, face='grin', look=(-1, 0), head=-12, sh_r=-135, el_r=-136, hand_r='grip')
    pcs['phone_l'] = person(900, 900, 0.32, 5604, ELLEN, after=phone, face='normal', look=(1, 0), head=-6, sh_r=-135, el_r=-136, hand_r='grip')
    pcs['sink'] = person(470, 940, 0.32, 5605, ELLEN, back=True, sh_r=20, el_r=40, sh_l=-20, el_l=-40)
    pcs['laugh'] = person(900, 900, 0.32, 5606, ELLEN, after=lambda l, m: glasses(l, *head_of(m), m.k), face='grin', look=(1, 0), sh_l=-100, el_l=-40, hand_l='open')
    for nm, kw in (('door', dict(face='blank', look=(-1, 0))), ('door_n', dict(face='stern', look=(-1, 0.2))), ('door_turn', dict(head=-14, face='stern', look=(-1, 0.3)))):
        L = Layer(5610 + len(pcs)); soldier(L, 1510, 900, 0.36, seed=5620, **kw); pcs[nm] = (L, dict(rim_rgb=(210, 206, 198), shadow=(6, 8)))
    return cv, pcs, dict(phone=[1040, 370], door=list(DOOR))


# ================================================================ ellen: Ellen close
EL = (960, 420)


def ellen_art(L, x, y, s, mood='smile'):
    P = lambda u, v: (x + u * s, y + v * s)
    SK_, SKD = (226, 194, 168), (178, 140, 120); HC = (110, 76, 50)
    L.fill([P(-400, 300), P(-200, 210), P(200, 210), P(400, 300), P(440, 900), P(-440, 900)], (150, 80, 70))                 # cardigan
    L.fill([P(-80, 200), P(0, 340), P(80, 200)], (236, 230, 214)); L.stroke([P(-100, 220), P(-60, 900)], 8 * s, (112, 56, 50)); L.stroke([P(100, 220), P(60, 900)], 8 * s, (112, 56, 50))
    for q in range(3): L.dot(x - 70 * s, y + (420 + q * 120) * s, 10 * s, (230, 210, 170))
    L.oval(x, y - 160 * s, 90 * s, 70 * s, HC)                                                                             # the bun
    L.oval(x, y - 10 * s, 160 * s, 180 * s, HC)
    L.fill([P(-50, 100), P(50, 100), P(54, 220), P(-54, 220)], SK_, smooth=False)
    L.oval(x, y, 120 * s, 152 * s, SK_); L.oval(x - 118 * s, y + 10 * s, 16 * s, 28 * s, SKD); L.oval(x + 118 * s, y + 10 * s, 16 * s, 28 * s, SKD)
    L.fill([P(-128, -10), P(-110, -120), P(-30, -168), P(60, -166), P(120, -110), P(132, -10), P(100, -90), P(0, -120), P(-90, -90)], HC)
    for sx in (-1, 1):
        ex = x + sx * 46 * s; ey = y + 4 * s
        L.oval(ex, ey, 24 * s, (18 if mood != 'smile' else 14) * s, (250, 248, 244))
        L.stroke([P(sx * 20, -34 - (8 if mood != 'smile' else 0)), P(sx * 72, -38 - (2 if mood != 'smile' else 0))], 6 * s, (90, 60, 40))
    for sd in (-1, 1): L.stroke(ell(x + sd * 46 * s, y + 4 * s, 34 * s, 26 * s, 0, 2 * math.pi, 28), 4 * s, (60, 44, 36), taper=False)
    L.stroke([P(-12, 4), P(12, 4)], 4 * s, (60, 44, 36), taper=False)
    L.stroke([P(-4, 24), P(-12, 62), P(6, 66)], 3 * s, SKD)
    my = 96
    if mood == 'smile': L.stroke([P(-36, my - 4), P(0, my + 10), P(36, my - 4)], 5 * s, (160, 80, 76))
    else: L.oval(x, y + my * s, 16 * s, 12 * s, (90, 36, 36))
    if mood == 'dust':
        g = R(5701)
        for _ in range(60): L.dot(x + g.uniform(-160, 160) * s, y + g.uniform(-230, 40) * s, g.uniform(2, 6) * s, (170, 168, 160))
    L.shade(oval=(x + 90 * s, y + 40 * s, 60 * s, 120 * s), k=(0.84, 0.82, 0.86), blur=30 * s)


@piece_set
def ellen():
    cv = background((90, 64, 50), (30, 20, 18), 5700)
    pcs = {}; X, Y = EL
    for mood in ('smile', 'afraid', 'dust'):
        L = Layer(5702 + len(pcs)); ellen_art(L, X, Y, 1.0, mood); pcs[mood] = (L, dict(rim_rgb=(230, 210, 180)))
    ir = Layer(5710)
    for sx in (-1, 1): ir.oval(X + sx * 46, Y + 6, 10, 11, (80, 60, 40)); ir.dot(X + sx * 46, Y + 6, 4.5, (10, 8, 8)); ir.dot(X + sx * 46 - 3, Y + 2, 2.5, (255, 255, 255))
    pcs['irises'] = (ir, NONE)
    ld = Layer(5711)
    for sx in (-1, 1): ld.oval(X + sx * 46, Y + 4, 27, 19, (226, 194, 168)); ld.stroke([(X + sx * 46 - 24, Y + 10), (X + sx * 46 + 24, Y + 10)], 4, (178, 140, 120))
    pcs['lids'] = (ld, NONE)
    return cv, pcs, dict(face=[X, Y])


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(5801)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (150, 140, 120))
    soldier(pg, 1250, 380, 0.13, seed=5802)
    LINES = ['Item #: SCP-011', 'Object Class: Safe', '', 'A Civil War memorial,', 'Woodstock, Vermont.', '', 'Granite. Armed.']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-011', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'THE STONE SOLDIER', FI, 36, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(5803 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    rg = Layer(5806); rg.stroke(ell(SCALE_X[0], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (rg, NONE)

    def lines_sheet(seed, title, rows, y0=360, gap=70, size=34, rgb=PAPER, font=FCB, tsize=58):
        c = sheet(seed, rgb=rgb)
        def post(im, off):
            if title: text_on(im, off, 960, 220, title, FI, tsize, (40, 36, 34))
            for i, s in enumerate(rows): tl(im, off, 600, y0 + i * gap, s, font, size, (40, 36, 34))
        return (c, CK, post)
    TL = ['3.12.1995   eyes move', '9.30.1995   first discharge', '10.9.1995   birds shot', '1.25.1996   registered', '4.14.1997   moves casually',
          '5.3.2000    "Thank you"', '10.22.2001  conversation', '2.6.2002    leaves pedestal', '11.10.2004  custody: [    ]', '5.17.2005   "in love"', '8.29.2006   IQ test']
    pcs['doc'] = lines_sheet(5810, 'DOCUMENT 011-1', ['Apparent sentience has increased.', ''] + TL, y0=300, gap=52, size=27)
    h = Layer(5811); rect(h, 590, 300 - 22, 1180, 300 + 22, (240, 200, 60)); pcs['hl_doc'] = (h, dict(NONE, wash=0))
    pcs['memo'] = lines_sheet(5812, 'MEMO  5.17.2005', ['Subject reports SCP-011', 'is romantically attracted', 'to her.', '', 'Reported by:'], y0=380, gap=72, size=34)
    pcs['iq'] = lines_sheet(5813, 'COGNITIVE TEST', ['Subject: SCP-011', 'Date: 8.29.2006', '', 'Verbal:      ok', 'Spatial:     ok', '', 'Result:'], y0=360, gap=70, size=34)
    rq = Layer(5814); rq.stroke(ell(1010, 780, 110, 60, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring_iq'] = (rq, NONE)
    cb = Layer(5815); rect(cb, 620, 140, 1300, 980, (150, 110, 70)); rect(cb, 660, 200, 1260, 960, PAPER); rect(cb, 860, 120, 1060, 200, (170, 170, 176))
    pcs['clip'] = (cb, CK, lambda im, off: [tl(im, off, 700, 280 + i * 70, s, FCB, 32, (40, 36, 34)) for i, s in enumerate(('CLEANING LOG', 'Date:', 'Crew:  2', '', 'Anything unusual?', '_______________'))])
    lg = sheet(5816, 640, 140, 1280, 960, (244, 236, 200))
    for q in range(14): lg.stroke([(650, 230 + q * 52), (1276, 228 + q * 52)], 2, (150, 170, 200), taper=False)
    pcs['log'] = (lg, CK, lambda im, off: tl(im, off, 700, 200, 'Log', FH, 44, (40, 50, 90)))
    def cal(seed, month, day, year, cross=False):
        c = sheet(seed, 760, 200, 1160, 760, (246, 244, 238)); rect(c, 760, 200, 1160, 320, (190, 40, 36))
        def post(im, off):
            text_on(im, off, 960, 262, month, FI, 56, (250, 246, 236)); text_on(im, off, 960, 520, day, FI, 220, (40, 36, 34)); text_on(im, off, 960, 700, year, FI, 50, (100, 96, 90))
        return (c, CK, post)
    pcs['cal_mar'] = cal(5820, 'MARCH', '12', '1995'); pcs['cal_sep'] = cal(5821, 'SEPTEMBER', '30', '1995'); pcs['cal_oct'] = cal(5822, 'OCTOBER', '9', '1995')
    pcs['cal_may'] = cal(5823, 'MAY', '3', '2000'); pcs['cal_feb'] = cal(5824, 'FEBRUARY', '6', '2002')
    wk = sheet(5825, 460, 260, 1460, 820, (246, 244, 238))
    for q in range(7): box(wk, 480 + q * 140, 380, 600 + q * 140, 560, 3, (120, 116, 110))
    pcs['week'] = (wk, CK, lambda im, off: [text_on(im, off, 540 + q * 140, 470, str(q + 11), FI, 60, (40, 36, 34)) for q in range(7)])
    bl = sheet(5826); pcs['blank'] = (bl, CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-011', FI, 80, (40, 36, 34)))
    def st(nm, lines, w, h_, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h_, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-011', 'THE STONE SOLDIER'], 1300, 380, rot=4, seed=41)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=42)
    st('st_date', ['REGISTERED', '1.25.1996'], 760, 240, rot=-6, seed=43, xy=(1000, 800))
    st('st_null', ['CONTAINMENT', 'PROCEDURES NULLIFIED'], 1200, 300, rot=-5, seed=44)
    st('st_custody', ['CUSTODY', 'TRANSFERRED'], 900, 260, rot=6, seed=45, xy=(960, 760))
    return cv, pcs


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
