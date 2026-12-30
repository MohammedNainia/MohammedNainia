"""Cut-out sets for SCP-017 SHADOW PERSON (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-16.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a small child-shaped thing of smoke in a glass box, lit from every side; if a shadow touches it, it takes whatever
made the shadow. Our story: a weather station under the midnight sun, and the biggest shadow there is.
  kid       the thing itself (3 boiling copies, a turned copy), the open cloth, the bundle, the head close
  room      the white room: lamps, the glass box, the ladder, the silver man
  glass     the box very close; the pencil, the lens;   bulb  one lamp close;   chair  the white floor and a chair
  control   the wall of green lights;  phone;  dials;  gens  the generators;  suit  the mirror suit;  sdoor  the steel door
  top       the room from above;   plan  the blue drawing;   cube  the building at night;   handw  the hand and its shadow
  arctic    the station;  run  the snow from behind;  topice  the station from above;  win  the window;  porch  the doorway
  tent, form, close, space;   file  every sheet and stamp
Shadows, smoke, glows, folding cloth and beams are drawn live in anim.py. Shots: ../shotlist.txt"""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S16 = _load('sets016', os.path.join(HOR, 'scp016_long', 'art', 'sets.py'))
for _n in ('S1', 'S8', 'S15', 'Layer', 'background', 'put', 'R', 'SS', 'Man', 'P2', 'man', 'group', 'cover', 'cov_oval', 'plate', 'panels', 'steel_door', 'fade_ink', 'hand', 'limb', 'add', 'rot',
           'text_on', 'stamp', 'at', 'FI', 'FC', 'FCB', 'FH', 'FTB', 'PAPER', 'RED', 'rect', 'box', 'ell', 'full', 'mix', 'tl', 'NONE', 'CK', 'SCALE_C', 'head_of', 'INKC', 'dark', 'band', 'pipe', 'FIG'): globals()[_n] = getattr(S16, _n)
ROOT = os.path.join(HERE, 'out', 'sprites'); S8.ROOT = ROOT
SETS = {}
def piece_set(fn): SETS[fn.__name__] = fn; return fn


SMK, SMK2, SMK3 = (17, 16, 21), (40, 38, 47), (70, 68, 80)
SILVER = dict(shirt=(204, 211, 219), shirt_d=(186, 194, 204), pants=(194, 202, 212), pants_d=(150, 160, 172), boots=(128, 138, 150), hair='bald', skin=(176, 186, 198), collar=False)
INGRID = dict(shirt=(84, 98, 112), shirt_d=(58, 70, 82), pants=(66, 62, 66), pants_d=(46, 44, 48), boots=(66, 48, 36), hair='long', hair_c=(162, 160, 160), skin=(224, 188, 166))
TOMAS = dict(shirt=(48, 98, 164), shirt_d=(32, 68, 120), pants=(70, 66, 62), pants_d=(50, 46, 44), boots=(54, 42, 34), hair='short', hair_c=(92, 58, 34), skin=(220, 180, 152))
DOCT = dict(SILVER, hair='short', hair_c=(150, 146, 142), skin=(214, 178, 152), collar=True)
OPER = dict(shirt=(70, 84, 104), shirt_d=(50, 60, 78), pants=(50, 54, 64), pants_d=(36, 40, 48), boots=(24, 22, 22), hair='short', hair_c=(48, 36, 30), skin=(206, 166, 138))


def sheen(l, m):
    """long mirror streaks on the silver suit"""
    k = m.k; J = m.J()
    for dx, y0, y1, w in ((-76, 60, 520, 15), (-52, 90, 420, 6), (58, 120, 500, 8)): l.stroke([(m.x + dx * k, m.y + y0 * k), (m.x + dx * .92 * k, m.y + y1 * k)], w * k + .6, (250, 253, 255), taper=False)
    for sd in 'rl':
        for a, b in (('hip_', 'kn_'), ('kn_', 'an_'), ('sh_', 'el_'), ('el_', 'wr_')):
            p, q = J[a + sd], J[b + sd]; l.stroke([(p[0] * .85 + q[0] * .15 - 12 * k, p[1] * .85 + q[1] * .15), (p[0] * .2 + q[0] * .8 - 9 * k, p[1] * .2 + q[1] * .8)], 8 * k + .5, (248, 252, 255), taper=False)


def silver(l, m):
    """the closed mirror hood: no face, only reflections"""
    sheen(l, m); hx, hy = head_of(m); k = m.k; c = (208, 215, 223)
    cover(l, [(hx - 146 * k, hy + 186 * k), (hx - 134 * k, hy - 60 * k), (hx - 84 * k, hy - 156 * k), (hx, hy - 180 * k), (hx + 84 * k, hy - 156 * k), (hx + 134 * k, hy - 60 * k), (hx + 146 * k, hy + 186 * k), (hx, hy + 220 * k)], c, True)
    cover(l, [(hx - 100 * k, hy - 66 * k), (hx + 100 * k, hy - 66 * k), (hx + 92 * k, hy + 56 * k), (hx, hy + 78 * k), (hx - 92 * k, hy + 56 * k)], (96, 108, 122), True)
    cover(l, [(hx - 90 * k, hy - 56 * k), (hx + 90 * k, hy - 56 * k), (hx + 82 * k, hy + 48 * k), (hx, hy + 68 * k), (hx - 82 * k, hy + 48 * k)], (150, 164, 178), True)
    l.fill([(hx - 74 * k, hy - 46 * k), (hx - 20 * k, hy - 46 * k), (hx - 54 * k, hy + 44 * k), (hx - 76 * k, hy + 34 * k)], (244, 249, 252), smooth=False); l.fill([(hx + 14 * k, hy - 46 * k), (hx + 30 * k, hy - 46 * k), (hx - 2 * k, hy + 56 * k), (hx - 18 * k, hy + 54 * k)], (214, 224, 232), smooth=False)
    l.stroke([(hx - 128 * k, hy + 150 * k), (hx, hy + 182 * k), (hx + 128 * k, hy + 150 * k)], 5 * k + .6, (150, 160, 172), taper=False)


def hat(l, m):
    """Ingrid: the red wool hat and the grey braid"""
    hx, hy = head_of(m); k = m.k; r_ = (188, 44, 42); d_ = (140, 28, 30)
    if not m.p['back']:
        for q in range(7): cov_oval(l, hx + (104 + 10 * math.sin(q * 1.2)) * k, hy + (110 + q * 34) * k, (25 - q * 1.4) * k, 23 * k, (170, 168, 168) if q % 2 else (150, 148, 150))
        cov_oval(l, hx + (104 + 10 * math.sin(8.4)) * k, hy + 344 * k, 12 * k, 14 * k, r_)
    cover(l, [(hx - 122 * k, hy - 44 * k), (hx - 116 * k, hy - 120 * k), (hx - 64 * k, hy - 182 * k), (hx, hy - 198 * k), (hx + 64 * k, hy - 182 * k), (hx + 116 * k, hy - 120 * k), (hx + 122 * k, hy - 44 * k), (hx, hy - 66 * k)], r_, True)
    cover(l, [(hx - 126 * k, hy - 92 * k), (hx, hy - 116 * k), (hx + 126 * k, hy - 92 * k), (hx + 128 * k, hy - 36 * k), (hx, hy - 58 * k), (hx - 128 * k, hy - 36 * k)], d_, True)
    for q in range(-5, 6): l.stroke([(hx + q * 22 * k, hy - (110 - abs(q) * 3) * k), (hx + q * 22 * k, hy - (62 - abs(q) * 3) * k)], 4 * k + .4, r_)
    cov_oval(l, hx, hy - 206 * k, 36 * k, 34 * k, (226, 214, 200))


def beard(l, m):
    hx, hy = head_of(m); k = m.k; c = m.p['hair_c']
    cover(l, [(hx - 98 * k, hy + 20 * k), (hx - 70 * k, hy + 70 * k), (hx, hy + 76 * k), (hx + 70 * k, hy + 70 * k), (hx + 98 * k, hy + 20 * k), (hx + 84 * k, hy + 106 * k), (hx + 40 * k, hy + 142 * k), (hx, hy + 150 * k), (hx - 40 * k, hy + 142 * k), (hx - 84 * k, hy + 106 * k)], c, True)
    if m.p['face'] == 'afraid': cov_oval(l, hx, hy + 98 * k, 17 * k, 15 * k, (70, 26, 28))
    else: l.stroke([(hx - 26 * k, hy + 98 * k), (hx, hy + 101 * k), (hx + 26 * k, hy + 97 * k)], 6 * k + .5, (196, 118, 106))


def wob(pts, g, a): return [(x + g.uniform(-a, a), y + g.uniform(-a, a)) for x, y in pts]


def clip_ink(L):
    """smoke lines never leave the black paper"""
    a = np.asarray(L.ink).copy(); m = np.asarray(L.a.filter(ImageFilter.MinFilter(9))); a[..., 3] = np.minimum(a[..., 3], m); L.ink = Image.fromarray(a); L.di = ImageDraw.Draw(L.ink); return L


def smoke_kid(seed, turn=0.0):
    """a toddler cut from black smoke, 815 px tall, feet at (960, 980): round head, two arms, two legs, no face"""
    g = R(seed); L = Layer(seed); hx = 960 + 34 * turn; X = 960
    for sd in (-1, 1):
        limb(L, (X + sd * 58, 690), (X + sd * 74, 930), 62, 50, SMK); L.fill(wob([(X + sd * 20, 930), (X + sd * 120, 926), (X + sd * 150, 968), (X + sd * 80, 990), (X + sd * 16, 984)], g, 6), SMK)
        limb(L, (X + sd * 108, 462), (X + sd * 172, 610), 46, 36, SMK); limb(L, (X + sd * 172, 610), (X + sd * 178, 730), 36, 26, SMK); L.fill(wob([(X + sd * 150, 720), (X + sd * 204, 716), (X + sd * 214, 776), (X + sd * 182, 808), (X + sd * 150, 780)], g, 7), SMK)
    L.fill(wob([(X - 128, 440), (X - 60, 404), (X + 60, 404), (X + 128, 440), (X + 142, 600), (X + 128, 740), (X, 770), (X - 128, 740), (X - 142, 600)], g, 9), SMK)
    n = 18; L.fill([(hx + math.cos(a) * (140 + g.uniform(-7, 9)), 296 + math.sin(a) * (134 + g.uniform(-7, 9))) for a in np.linspace(0, 6.283, n, endpoint=False)], SMK)
    for _ in range(26):                                                  # smoke turning inside it
        cx, cy, r = [(hx, 296, 104), (X, 560, 116), (X, 660, 100)][g.integers(3)]; a = g.uniform(0, 6.28); q = g.uniform(.2, .92); x, y = cx + math.cos(a) * r * q, cy + math.sin(a) * r * q; s_ = g.uniform(20, 52)
        L.stroke([(x - s_, y + 9), (x - s_ * .3, y - 9), (x + s_ * .4, y + 6), (x + s_, y - 11)], g.uniform(4, 10), SMK2 if g.random() < .75 else SMK3)
    return (clip_ink(L), dict(rim_rgb=(120, 118, 130), rim=1.6, shadow=(0, 0), shadow_k=0.0, wash=.12))


# ================================================================ kid
@piece_set
def kid():
    cv = plate((232, 234, 234), (206, 210, 212), 17001, lambda s, g: full(s, (222, 226, 226))); p = {}
    for i in range(3): p['k%d' % i] = smoke_kid(17010 + i); p['t%d' % i] = smoke_kid(17020 + i, -1.3)
    for i in range(3):                                                  # the open cloth, spread wide, centre (960, 540)
        g = R(17030 + i); L = Layer(17030 + i); pts = []; n = 8
        for q in range(n):
            a = -math.pi / 2 + .39 + q * 2 * math.pi / n; tip = 470 if q % 2 == 0 else 440; pts += [(960 + math.cos(a) * tip * g.uniform(.92, 1.06), 540 + math.sin(a) * tip * .95 * g.uniform(.92, 1.06)), (960 + math.cos(a + .39) * 250 * g.uniform(.9, 1.1), 540 + math.sin(a + .39) * 250 * g.uniform(.9, 1.1))]
        L.fill(pts, SMK); [L.stroke([(960 + math.cos(a) * 50, 540 + math.sin(a) * 50), (960 + math.cos(a + .08) * 200, 540 + math.sin(a + .08) * 200), (960 + math.cos(a) * 360, 540 + math.sin(a) * 350)], g.uniform(8, 16), SMK2 if q % 3 else SMK3) for q, a in enumerate(np.arange(0, 6.28, .39))]
        L.oval(960, 540, 74, 70, (6, 5, 8)); p['open%d' % i] = (clip_ink(L), dict(rim_rgb=(120, 118, 130), rim=1.6, shadow=(0, 0), shadow_k=0.0, wash=.12))
    for i in range(2):                                                  # a closed bundle, 800 x 800, foot at (960, 980)
        g = R(17040 + i); L = Layer(17040 + i); L.fill(wob([(560, 980), (570, 760), (640, 520), (780, 330), (900, 230), (960, 180), (1020, 230), (1150, 340), (1280, 540), (1350, 760), (1360, 980), (960, 996)], g, 14), SMK)
        for q in range(15): x = 610 + q * 50; L.stroke([(960 + (x - 960) * .1, 230 + abs(x - 960) * .3), (960 + (x - 960) * .72, 560), (x + g.uniform(-16, 16), 950)], g.uniform(6, 14), SMK2 if q % 3 else SMK3)
        p['bun%d' % i] = (clip_ink(L), dict(rim_rgb=(120, 118, 130), rim=1.6, shadow=(0, 0), shadow_k=0.0, wash=.12))
    for i in range(3):                                                  # the head, very close: smoke where a face should be
        g = R(17050 + i); L = Layer(17050 + i); L.fill([(960 + math.cos(a) * (470 + g.uniform(-14, 16)), 560 + math.sin(a) * (450 + g.uniform(-14, 16))) for a in np.linspace(0, 6.283, 30, endpoint=False)], SMK); L.fill([(700, 960), (1220, 960), (1420, 1120), (500, 1120)], SMK, smooth=False)
        for _ in range(110):
            a = g.uniform(0, 6.28); q = g.uniform(.05, .92) ** .7; x, y = 960 + math.cos(a) * 440 * q, 560 + math.sin(a) * 420 * q; s_ = g.uniform(40, 130); L.stroke([(x - s_, y + 24), (x - s_ * .3, y - 22), (x + s_ * .4, y + 15), (x + s_, y - 26)], g.uniform(6, 22), [SMK2, SMK2, (28, 27, 34), SMK3][g.integers(4)])
        p['head%d' % i] = (clip_ink(L), dict(rim_rgb=(120, 118, 130), rim=2, shadow=(0, 0), shadow_k=0.0, wash=.12))
    return cv, p, {}


# ================================================================ room
LAMPS = [(590, 300), (775, 300), (1145, 300), (1330, 300), (590, 660), (775, 660), (1145, 660), (1330, 660), (250, 330), (250, 700), (1670, 330), (1670, 700), (620, 96), (960, 110), (1300, 96), (560, 930), (960, 960), (1360, 930)]


def lamp_art(s, x, y, r): s.oval(x, y, r + 11, r + 11, (92, 100, 106)); s.oval(x, y, r + 4, r + 4, (150, 158, 164)); s.oval(x, y, r, r, (236, 238, 232)); s.oval(x, y, r * .62, r * .62, (250, 250, 244))


@piece_set
def room():
    def d(s, g):
        full(s, (222, 225, 224)); s.fill([(-20, -20), (500, 200), (500, 780), (-20, 1100)], (206, 210, 210), smooth=False); s.fill([(1940, -20), (1420, 200), (1420, 780), (1940, 1100)], (202, 206, 207), smooth=False); rect(s, 500, 200, 1420, 780, (226, 229, 228)); s.fill([(500, 780), (1420, 780), (1940, 1100), (-20, 1100)], (232, 234, 232), smooth=False); s.fill([(-20, -20), (1940, -20), (1420, 200), (500, 200)], (214, 217, 216), smooth=False)
        for x in (683, 867, 1053, 1237): band(s, [(x, 200), (x, 780)], 2, (196, 201, 202))
        for y in (393, 587): band(s, [(500, y), (1420, y)], 2, (196, 201, 202)); band(s, [(500, y), (-20, 540 + (y - 490) * 1.92)], 2, (186, 191, 193)); band(s, [(1420, y), (1940, 540 + (y - 490) * 1.92)], 2, (186, 191, 193))
        for _ in range(90): s.oval(g.uniform(500, 1420), g.uniform(200, 780), 3, 3, (204, 208, 208))
        band(s, [(500, 200), (500, 780), (1420, 780), (1420, 200), (500, 200)], 3, (176, 182, 184))
        for i, (x, y) in enumerate(LAMPS): lamp_art(s, x, y, 40 if i > 7 else 32)
    cv = plate((222, 225, 224), (226, 228, 226), 17101, d, wash=.03); p = {}
    im = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); q = lambda *a: tuple(v * SS for v in a); ed = (84, 104, 116, 255)
    # the glass box: front (800,350)-(1100,690), back edge shifted up-right by (34,-26)
    for x0, y0 in ((800, 350), (1100, 350), (834, 324), (1134, 324)): dr.line(q(x0, y0, 960 + (x0 - 960) * .72, 150), fill=(110, 120, 128, 255), width=5)
    dr.polygon(q(800, 350, 834, 324, 1134, 324, 1100, 350), fill=(214, 234, 240, 110)); dr.polygon(q(1100, 350, 1134, 324, 1134, 664, 1100, 690), fill=(180, 206, 216, 120)); dr.rectangle(q(800, 350, 1100, 690), fill=(200, 224, 232, 46))
    for a in ((834, 324, 834, 664), (834, 664, 1134, 664), (834, 664, 800, 690)): dr.line(q(*a), fill=(120, 142, 152, 150), width=5)
    for a in ((800, 350, 1100, 350), (1100, 350, 1100, 690), (1100, 690, 800, 690), (800, 690, 800, 350), (834, 324, 1134, 324), (1134, 324, 1134, 664), (1134, 664, 1100, 690), (800, 350, 834, 324), (1100, 350, 1134, 324)): dr.line(q(*a), fill=ed, width=9)
    dr.polygon(q(826, 370, 868, 370, 838, 560, 826, 560), fill=(255, 255, 255, 120)); dr.polygon(q(884, 370, 896, 370, 862, 580, 850, 580), fill=(255, 255, 255, 90)); b = im.getbbox(); p['box'] = ('img', im.crop(b), (b[0], b[1]))
    def ladder(L, x, y0, y1):
        for sd in (-1, 1): band(L, [(x + sd * 46, y0), (x + sd * 74, y1)], 13, INKC); band(L, [(x + sd * 46, y0), (x + sd * 74, y1)], 9, (222, 174, 64))
        for i in range(5): yy = y0 + 20 + i * (y1 - y0 - 40) / 4; w = 48 + 24 * i / 4; band(L, [(x - w, yy), (x + w, yy)], 12, INKC); band(L, [(x - w, yy), (x + w, yy)], 8, (240, 198, 92))
        rect(L, x - 58, y0 - 14, x + 58, y0 + 6, (222, 174, 64))
    L = Layer(17110); ladder(L, 440, 790, 1010); p['ladder'] = (L, FIG)
    L = Layer(17111); band(L, [(300, 1000), (590, 960)], 13, INKC); band(L, [(300, 1000), (590, 960)], 9, (222, 174, 64)); band(L, [(316, 1056), (612, 1014)], 13, INKC); band(L, [(316, 1056), (612, 1014)], 9, (222, 174, 64)); [(band(L, [(320 + q * 62, 998 - q * 9), (336 + q * 62, 1052 - q * 9)], 11, INKC), band(L, [(320 + q * 62, 998 - q * 9), (336 + q * 62, 1052 - q * 9)], 7, (240, 198, 92))) for q in range(5)]; p['ladder_f'] = (L, FIG)
    L = Layer(17112); L.oval(720, 1016, 30, 28, (70, 72, 74)); L.oval(716, 1010, 21, 19, (120, 122, 120)); rect(L, 744, 1004, 776, 1026, (150, 154, 158)); p['deadlamp'] = (L, FIG)
    def held(l, m):
        silver(l, m); w = m.J()['wr_l']; k = m.k; cov_oval(l, w[0] + 26 * k, w[1] - 96 * k, 62 * k, 60 * k, INKC); cov_oval(l, w[0] + 26 * k, w[1] - 96 * k, 54 * k, 52 * k, (84, 86, 88)); cov_oval(l, w[0] + 14 * k, w[1] - 108 * k, 24 * k, 20 * k, (130, 132, 130)); rect(l, w[0] + 4 * k, w[1] - 44 * k, w[0] + 48 * k, w[1] - 10 * k, (150, 154, 158))
    B = dict(rim=(150, 158, 166))
    p['man'] = man(440, 800, .4, 17120, SILVER, after=held, face='none', sh_r=-150, el_r=-24, hand_r='grip', sh_l=104, el_l=66, hand_l='grip', **B)
    p['man2'] = man(440, 800, .4, 17121, SILVER, after=held, face='none', sh_r=-160, el_r=-10, hand_r='grip', sh_l=84, el_l=74, hand_l='grip', hip_r=-26, kn_r=20, head=-5, **B)
    p['walk1'] = man(600, 1000, .42, 17122, SILVER, after=silver, face='none', sh_r=-74, el_r=-8, hand_r='open', sh_l=40, el_l=-60, hand_l='open', hip_r=-16, hip_l=6, **B); p['walk2'] = man(600, 1000, .42, 17123, SILVER, after=silver, face='none', sh_r=-84, el_r=0, hand_r='open', sh_l=34, el_l=-50, hand_l='open', hip_r=-4, hip_l=16, **B)
    return cv, p, dict(lamps=LAMPS)


# ================================================================ glass, bulb, chair
@piece_set
def glass():
    def d(s, g):
        full(s, (232, 235, 234)); [band(s, [(x, -20), (x, 1100)], 3, (208, 213, 214)) for x in (330, 960, 1590)]; [band(s, [(-20, y), (1940, y)], 3, (208, 213, 214)) for y in (240, 800)]
        for x, y in ((160, 520), (1760, 520), (160, 60), (1760, 60), (160, 980), (1760, 980), (640, 40), (1280, 40)): lamp_art(s, x, y, 74)
    cv = plate((232, 235, 234), (224, 228, 228), 17201, d, wash=.03); p = {}
    im = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); q = lambda *a: tuple(v * SS for v in a); ed = (84, 104, 116, 255)
    dr.rectangle(q(520, 110, 1400, 1020), fill=(200, 224, 232, 40)); dr.polygon(q(1400, 110, 1470, 60, 1470, 970, 1400, 1020), fill=(180, 206, 216, 120)); dr.polygon(q(520, 110, 590, 60, 1470, 60, 1400, 110), fill=(214, 234, 240, 120))
    for a in ((520, 110, 1400, 110), (1400, 110, 1400, 1020), (1400, 1020, 520, 1020), (520, 1020, 520, 110), (590, 60, 1470, 60), (1470, 60, 1470, 970), (1470, 970, 1400, 1020), (520, 110, 590, 60), (1400, 110, 1470, 60)): dr.line(q(*a), fill=ed, width=18)
    dr.polygon(q(580, 160, 690, 160, 610, 620, 580, 620), fill=(255, 255, 255, 110)); dr.polygon(q(730, 160, 760, 160, 676, 660, 646, 660), fill=(255, 255, 255, 80)); b = im.getbbox(); p['pane'] = ('img', im.crop(b), (b[0], b[1]))
    L = Layer(17210); band(L, [(1250, -20), (1250, 300)], 3, (90, 80, 70)); [L.fill([(1236, 300), (1264, 300), (1264, 560), (1250, 600), (1236, 560)], (236, 186, 50), smooth=False), L.fill([(1236, 560), (1264, 560), (1250, 600)], (232, 206, 164), smooth=False), L.fill([(1245, 586), (1255, 586), (1250, 602)], (40, 36, 36), smooth=False), rect(L, 1236, 296, 1264, 318, (222, 130, 126)), rect(L, 1236, 318, 1264, 330, (170, 174, 178))]; p['pencil'] = (L, FIG)
    L = Layer(17211); band(L, [(1250, -20), (1250, 300), (1256, 330)], 3, (90, 80, 70)); L.oval(1254, 330, 6, 6, (90, 80, 70)); p['string'] = (L, NONE)
    L = Layer(17212); band(L, [(1290, 720), (1130, 580)], 26, INKC); band(L, [(1290, 720), (1130, 580)], 19, (60, 62, 66)); hand(L, (1330, 760), 140, 'grip', 3.6, SILVER['skin'], side=-1, nails=False); limb(L, (1720, 1240), (1330, 760), 100, 66, SILVER['shirt']); 0; p['lens_h'] = (L, FIG)
    im = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); dr.ellipse(q(790, 250, 1190, 650), outline=(40, 42, 46, 255), width=56); dr.ellipse(q(800, 260, 1180, 640), outline=(130, 134, 140, 255), width=22); dr.arc(q(836, 296, 1144, 604), 200, 250, fill=(255, 255, 255, 190), width=18); b = im.getbbox(); p['lens'] = ('img', im.crop(b), (b[0], b[1]))
    return cv, p, {}


@piece_set
def bulb():
    def d(s, g):
        full(s, (196, 200, 200)); [band(s, [(x, -20), (x, 1100)], 4, (174, 179, 180)) for x in (260, 1660)]; [band(s, [(-20, y), (1940, y)], 4, (174, 179, 180)) for y in (90, 990)]; [s.oval(x, y, 9, 9, (168, 172, 174)) for x in (300, 1620) for y in (130, 950)]
        s.oval(975, 556, 400, 400, (120, 126, 130)); s.oval(960, 540, 400, 400, (84, 92, 98)); s.oval(960, 540, 366, 366, (140, 148, 154)); s.oval(960, 540, 340, 340, (70, 74, 78))
    cv = plate((196, 200, 200), (176, 180, 182), 17301, d); p = {}
    L = Layer(17310); L.oval(960, 540, 330, 330, (255, 253, 240)); L.oval(960, 540, 240, 240, (255, 255, 250)); p['on'] = (L, NONE)
    L = Layer(17311); L.oval(960, 540, 330, 330, (92, 94, 94)); L.oval(960, 540, 250, 250, (76, 77, 78)); L.stroke([(900, 640), (900, 540), (930, 480), (960, 540), (990, 480), (1020, 540), (1020, 640)], 9, (40, 36, 34)); L.oval(880, 420, 60, 36, (120, 122, 122)); p['off'] = (L, NONE)
    L = Layer(17312); [L.stroke(ell(960, 540, r, r, 0, 6.3, 90), 12, (60, 66, 70), taper=False) for r in (120, 230, 334)]; [band(L, [(960 + math.cos(a) * 40, 540 + math.sin(a) * 40), (960 + math.cos(a) * 372, 540 + math.sin(a) * 372)], 11, (60, 66, 70)) for a in np.arange(0, 6.28, .785)]; L.oval(960, 540, 44, 44, (60, 66, 70)); p['grille'] = (L, FIG)
    return cv, p, {}


@piece_set
def chair():
    def d(s, g): full(s, (228, 231, 230)); s.fill([(-20, 700), (1940, 700), (1940, 1100), (-20, 1100)], (238, 240, 238)); band(s, [(-20, 700), (1940, 700)], 3, (198, 203, 204)); [band(s, [(x, -10), (x, 700)], 3, (208, 213, 214)) for x in (320, 960, 1600)]; [band(s, [(960 + (x - 960) * .7, 700), (960 + (x - 960) * 1.5, 1100)], 3, (216, 220, 220)) for x in range(-200, 2200, 330)]; [lamp_art(s, x, 260, 70) for x in (150, 640, 1280, 1770)]
    cv = plate((228, 231, 230), (236, 238, 236), 17351, d, wash=.03); p = {}; w, wd = (170, 112, 62), (126, 78, 42); L = Layer(17352)
    for x, y0, y1 in ((800, 330, 940), (1100, 330, 940)): rect(L, x - 17, y0, x + 17, y1, wd)
    for y in (360, 440, 520): rect(L, 800, y, 1100, y + 34, w)
    L.fill([(780, 640), (1120, 640), (1170, 716), (730, 716)], w, smooth=False); rect(L, 730, 714, 1170, 746, wd); rect(L, 744, 746, 780, 984, wd); rect(L, 1120, 746, 1156, 984, wd); rect(L, 780, 850, 1120, 872, w); p['chair'] = (L, FIG); return cv, p, {}


# ================================================================ control, phone, dials, gens
GRID = [(300 + c * 88, 170 + r * 78) for r in range(5) for c in range(16)]


@piece_set
def control():
    def d(s, g):
        full(s, (44, 50, 56)); rect(s, 200, 80, 1720, 600, (24, 28, 32)); box(s, 200, 80, 1720, 600, 8, (74, 82, 90)); [(s.oval(x, y, 23, 23, (52, 58, 62)), s.oval(x, y, 17, 17, (24, 60, 40))) for x, y in GRID]; [rect(s, x - 22, y + 27, x + 22, y + 33, (70, 76, 80)) for x, y in GRID]; [band(s, [(x, 600), (x, 800)], 4, (36, 42, 46)) for x in range(120, 1900, 240)]
    cv = plate((44, 50, 56), (30, 34, 38), 17401, d); p = {}
    L = Layer(17402); L.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (74, 66, 58), smooth=False); rect(L, -20, 806, 1940, 836, (104, 94, 82)); rect(L, 380, 740, 620, 812, (32, 36, 40)); [rect(L, 396 + q * 36, 756, 422 + q * 36, 780, (86, 94, 100)) for q in range(6)]
    rect(L, 1290, 770, 1500, 826, (150, 32, 32)); band(L, [(1280, 752), (1510, 752)], 30, INKC); band(L, [(1284, 752), (1506, 752)], 24, (186, 44, 42)); p['desk'] = (L, FIG)
    p['op'] = man(960, 1330, .62, 17403, OPER, back=True, sh_r=-22, el_r=30, sh_l=22, el_l=-30); p['op_up'] = man(960, 1260, .62, 17404, OPER, back=True, sh_r=-22, el_r=30, sh_l=52, el_l=-10, hand_l='open')
    L = Layer(17405); band(L, [(690, 1100), (690, 880)], 22, (30, 32, 36)); L.fill([(740, 800), (1180, 800), (1200, 1090), (720, 1090)], (38, 42, 48)); p['chairb'] = (L, FIG)
    return cv, p, dict(grid=GRID)


@piece_set
def phone():
    def d(s, g): full(s, (62, 56, 50)); [band(s, [(-20, y), (1940, y + g.uniform(-6, 6))], 3, (52, 46, 42)) for y in range(60, 1100, 88)]; s.oval(960, 560, 900, 470, (76, 68, 60))
    cv = plate((62, 56, 50), (44, 40, 36), 17451, d); p = {}
    L = Layer(17452); L.fill([(620, 420), (1300, 420), (1380, 900), (540, 900)], (168, 36, 36)); rect(L, 820, 520, 1100, 820, (112, 22, 24)); [L.oval(872 + (q % 3) * 88, 560 + (q // 3) * 74, 26, 22, (236, 228, 214)) for q in range(12)]; rect(L, 640, 400, 760, 470, (120, 24, 26)); rect(L, 1160, 400, 1280, 470, (120, 24, 26)); p['base'] = (L, CK)
    L = Layer(17453); L.stroke([(560, 380), (700, 330), (960, 318), (1220, 330), (1360, 380)], 96, (196, 46, 44), taper=False); L.oval(570, 400, 92, 74, (196, 46, 44)); L.oval(1350, 400, 92, 74, (196, 46, 44)); L.stroke([(640, 316), (960, 288), (1280, 316)], 12, (236, 110, 100)); p['set_'] = (L, CK)
    L = Layer(17454); limb(L, (1500, -160), (1130, 170), 110, 72, OPER['shirt']); hand(L, (1130, 170), 46, 'grip', 4.6, OPER['skin'], side=1, nails=False); p['hand'] = (L, FIG)
    return cv, p, {}


@piece_set
def dials():
    def d(s, g):
        full(s, (84, 90, 88)); rect(s, 160, 110, 1760, 970, (108, 114, 110)); box(s, 176, 126, 1744, 954, 6, (74, 80, 78)); [s.oval(x, y, 13, 13, (70, 74, 72)) for x in (210, 1710) for y in (160, 920)]
        for x in (570, 1350): s.oval(x, 500, 268, 268, (52, 56, 56)); s.oval(x, 500, 244, 244, (238, 234, 218)); [band(s, [(x + math.cos(a) * 190, 500 + math.sin(a) * 190), (x + math.cos(a) * 226, 500 + math.sin(a) * 226)], 8 if i % 2 == 0 else 4, (40, 36, 34)) for i, a in enumerate(np.linspace(2.5, 6.92, 11))]; s.stroke(ell(x, 500, 208, 208, 5.9, 6.9, 30), 18, (70, 150, 84), taper=False); s.stroke(ell(x, 500, 208, 208, 2.5, 3.3, 30), 18, (190, 40, 36), taper=False)
    cv = plate((84, 90, 88), (64, 70, 68), 17471, d); p = {}
    for i, x in enumerate((570, 1350)): L = Layer(17472 + i); rect(L, x - 230, 800, x + 230, 890, (30, 32, 32)); p['l%d' % i] = (L, FIG, (lambda im, off, x=x, i=i: text_on(im, off, x, 845, 'GENERATOR %d' % (i + 1), FI, 54, (236, 230, 216))))
    L = Layer(17475); limb(L, (260, 1260), (470, 860), 90, 60, OPER['shirt']); hand(L, (470, 860), 196, 'point', 3.6, OPER['skin'], side=1, nails=False); p['hand'] = (L, FIG)
    return cv, p, {}


@piece_set
def gens():
    def d(s, g): full(s, (46, 48, 52)); panels(s, -20, 800, 320, (66, 70, 74), rows=2); s.fill([(-20, 800), (1940, 800), (1940, 1100), (-20, 1100)], (56, 54, 52)); [pipe(s, [(x, -20), (x, 400)], 26, (92, 98, 102)) if 0 else band(s, [(x, -20), (x, 480)], 34, (88, 94, 98)) for x in (560, 1360)]; rect(s, 800, 40, 1120, 74, (240, 244, 232))
    cv = plate((46, 48, 52), (34, 34, 36), 17481, d); p = {}
    for i, x in enumerate((560, 1360)):
        L = Layer(17482 + i); c = (196, 150, 50); rect(L, x - 300, 450, x + 300, 880, c); rect(L, x - 300, 450, x + 300, 490, dark(c, .75)); [rect(L, x - 260 + q * 40, 540, x - 238 + q * 40, 740, dark(c, .45)) for q in range(7)]; rect(L, x + 60, 530, x + 260, 760, (46, 50, 52)); L.oval(x + 160, 610, 56, 56, (236, 232, 216)); rect(L, x - 330, 880, x + 330, 920, (50, 52, 54)); rect(L, x - 280, 920, x - 220, 960, (40, 40, 42)); rect(L, x + 220, 920, x + 280, 960, (40, 40, 42)); p['g%d' % i] = (L, FIG, (lambda im, off, x=x, i=i: text_on(im, off, x - 130, 820, 'GENERATOR %d' % (i + 1), FI, 44, (40, 30, 16))))
    p['watch'] = man(960, 1040, .5, 17485, OPER, face='tired', look=(-1, 0), sh_l=36, el_l=80, hand_l='grip'); p['watch2'] = man(960, 1040, .5, 17486, OPER, face='tired', look=(1, 0), sh_l=36, el_l=80, hand_l='grip')
    return cv, p, dict(dial=[[720, 610], [1520, 610]])


# ================================================================ suit, sdoor
@piece_set
def suit():
    def d(s, g): full(s, (70, 78, 86)); [rect(s, x, 60, x + 300, 980, (92, 102, 112)) for x in range(-60, 1960, 320)]; [([rect(s, x + 60, 120 + q * 26, x + 240, 130 + q * 26, (62, 70, 78)) for q in range(5)], rect(s, x + 256, 520, x + 276, 600, (60, 66, 72))) for x in range(-60, 1960, 320)]; rect(s, 620, 40, 1300, 1000, (40, 46, 52)); rect(s, 640, 60, 1280, 990, (54, 62, 70)); s.fill([(-20, 990), (1940, 990), (1940, 1100), (-20, 1100)], (50, 54, 58)); rect(s, 860, 70, 1060, 90, (150, 156, 160))
    cv = plate((70, 78, 86), (44, 50, 56), 17501, d); p = {}
    p['suit'] = man(960, 960, .52, 17502, SILVER, after=silver, face='none', sh_r=-7, sh_l=7, el_r=-3, el_l=3, hip_r=-2, hip_l=2, rim=(230, 236, 240))
    L = Layer(17503); L.stroke([(960, 80), (960, 110), (992, 130), (972, 162), (936, 146)], 11, (170, 176, 180), taper=False); p['hook'] = (L, FIG)
    return cv, p, {}


@piece_set
def sdoor():
    def d(s, g):
        full(s, (72, 76, 80)); s.fill([(-20, -20), (380, 90), (380, 930), (-20, 1100)], (58, 62, 66), smooth=False); s.fill([(1940, -20), (1540, 90), (1540, 930), (1940, 1100)], (56, 60, 64), smooth=False); rect(s, 380, 90, 1540, 930, (92, 97, 101)); s.fill([(380, 930), (1540, 930), (1940, 1100), (-20, 1100)], (62, 64, 66), smooth=False); [band(s, [(380, y), (1540, y)], 2, (78, 83, 87)) for y in (300, 510, 720)]; rect(s, 670, 210, 1250, 930, (40, 44, 48)); rect(s, 690, 230, 1230, 930, (255, 255, 250))
    cv = plate((72, 76, 80), (48, 50, 54), 17521, d); p = {}
    L = Layer(17522); rect(L, 690, 244, 1230, 930, (124, 132, 138)); box(L, 712, 266, 1208, 912, 6, (88, 96, 102)); [L.oval(x, y, 9, 9, (84, 90, 96)) for x in (732, 1188) for y in range(290, 912, 88)]; rect(L, 820, 420, 1100, 560, (210, 170, 40)); rect(L, 1130, 600, 1180, 680, (64, 70, 76)); p['leaf'] = (L, FIG, lambda im, off: (text_on(im, off, 960, 462, 'NO SHADOWS', FI, 48, (30, 26, 18)), text_on(im, off, 960, 520, 'BEYOND THIS DOOR', FCB, 24, (30, 26, 18))))
    p['back'] = man(960, 1090, .5, 17523, SILVER, after=lambda l, m: (sheen(l, m), silver_back(l, m)), back=True, sh_r=-14, sh_l=14); p['in'] = man(960, 1040, .46, 17524, SILVER, after=lambda l, m: (sheen(l, m), silver_back(l, m)), back=True, sh_r=-40, el_r=-20, sh_l=30, el_l=10, hip_r=-8, hip_l=10)
    return cv, p, {}


def silver_back(l, m):
    hx, hy = head_of(m); k = m.k; cover(l, [(hx - 146 * k, hy + 186 * k), (hx - 134 * k, hy - 60 * k), (hx - 84 * k, hy - 156 * k), (hx, hy - 180 * k), (hx + 84 * k, hy - 156 * k), (hx + 134 * k, hy - 60 * k), (hx + 146 * k, hy + 186 * k), (hx, hy + 220 * k)], (208, 215, 223), True)
    l.stroke([(hx - 64 * k, hy - 110 * k), (hx - 84 * k, hy + 130 * k)], 18 * k + .6, (250, 253, 255)); l.stroke([(hx + 60 * k, hy - 90 * k), (hx + 72 * k, hy + 120 * k)], 8 * k + .6, (170, 180, 190))


# ================================================================ top, plan, cube, handw
TLAMP = [(960 + math.cos(a) * r, 540 + math.sin(a) * r * .98) for a, r in [(i * math.pi / 8, [430, 455, 560, 455][i % 4] if i % 4 else 430) for i in range(16)]]


@piece_set
def top():
    def d(s, g):
        full(s, (58, 62, 66)); rect(s, 440, 20, 1480, 1060, (112, 118, 122)); rect(s, 480, 60, 1440, 1020, (230, 233, 231)); [band(s, [(x, 60), (x, 1020)], 2, (210, 214, 214)) for x in range(640, 1440, 160)]; [band(s, [(480, y), (1440, y)], 2, (210, 214, 214)) for y in range(220, 1020, 160)]; [lamp_art(s, x, y, 24) for x, y in TLAMP]
    cv = plate((58, 62, 66), (46, 50, 54), 17601, d, wash=.03); p = {}
    im = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); q = lambda *a: tuple(v * SS for v in a); dr.rectangle(q(890, 490, 1030, 590), fill=(200, 226, 236, 70), outline=(84, 104, 116, 255), width=9); [dr.line(q(x, y, 960 + (x - 960) * 1.9, 540 + (y - 540) * 1.9), fill=(120, 130, 136, 255), width=4) for x in (890, 1030) for y in (490, 590)]; b = im.getbbox(); p['box'] = ('img', im.crop(b), (b[0], b[1]))
    for i in range(2):
        g = R(17610 + i); L = Layer(17610 + i); L.fill([(960 + math.cos(a) * 34 * g.uniform(.9, 1.1), 540 + math.sin(a) * 26 * g.uniform(.9, 1.1)) for a in np.linspace(0, 6.28, 12, endpoint=False)], SMK); L.oval(960, 536, 18, 18, SMK2); p['kid%d' % i] = (L, NONE)
    L = Layer(17612); L.oval(960, 540, 46, 24, (188, 198, 208)); L.oval(920, 556, 13, 20, (170, 180, 190)); L.oval(1000, 526, 13, 20, (170, 180, 190)); L.oval(960, 538, 22, 22, (222, 229, 235)); L.oval(953, 531, 8, 6, (255, 255, 255)); p['fig'] = (L, dict(rim_rgb=(110, 118, 126), shadow=(3, 4)))
    return cv, p, dict(lamps=[list(x) for x in TLAMP])


@piece_set
def plan():
    def d(s, g): full(s, (34, 72, 122)); [band(s, [(x, -10), (x, 1090)], 1.6, (48, 88, 140)) for x in range(0, 1930, 60)]; [band(s, [(-10, y), (1930, y)], 1.6, (48, 88, 140)) for y in range(0, 1090, 60)]
    return plate((34, 72, 122), (26, 56, 98), 17651, d), dict(dummy=S16.SETS['site']()[1]['dummy']) if 0 else dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def cube():
    def d(s, g):
        s.fill([(-20, 700), (500, 660), (1200, 690), (1940, 650), (1940, 1100), (-20, 1100)], (34, 38, 40)); [s.oval(g.uniform(0, 1920), g.uniform(720, 1080), g.uniform(20, 90), g.uniform(5, 14), dark((34, 38, 40), g.uniform(.7, 1.2))) for _ in range(120)]; [s.oval(g.uniform(0, 1920), g.uniform(0, 600), 1.8, 1.8, (190, 200, 214)) for _ in range(130)]
        for x in range(-20, 1960, 130): h = 60 + 50 * abs(math.sin(x * 1.7)); s.fill([(x, 700), (x + 65, 640 - h), (x + 130, 700)], (20, 24, 28), smooth=False)
    cv = plate((18, 24, 42), (40, 48, 66), 17671, d); p = {}
    L = Layer(17672); L.fill([(640, 450), (1180, 450), (1180, 880), (640, 880)], (112, 116, 118), smooth=False); L.fill([(1180, 450), (1350, 410), (1350, 820), (1180, 880)], (74, 78, 82), smooth=False); L.fill([(640, 450), (820, 412), (1350, 410), (1180, 450)], (140, 144, 146), smooth=False); [band(L, [(640, y), (1180, y)], 2.5, (92, 96, 98)) for y in (593, 737)]; [band(L, [(x, 450), (x, 880)], 2.5, (92, 96, 98)) for x in (820, 1000)]; rect(L, 830, 640, 990, 880, (60, 64, 68)); rect(L, 840, 650, 980, 880, (84, 90, 94)); p['cube'] = (L, FIG)
    L = Layer(17673); [band(L, a, 6, (255, 252, 236)) for a in ([(836, 646), (984, 646)], [(836, 646), (836, 880)], [(984, 646), (984, 880)], [(836, 878), (984, 878)])]; p['slit'] = (L, NONE)
    L = Layer(17674)
    for x in range(60, 1900, 150): rect(L, x, 860, x + 12, 1010, (70, 76, 82))
    [band(L, [(0, y), (1920, y)], 3, (96, 102, 108)) for y in (885, 925, 965)]; p['fence'] = (L, NONE)
    return cv, p, {}


@piece_set
def handw():
    def d(s, g): full(s, (226, 208, 176)); [band(s, [(x, -10), (x, 1090)], 12, (218, 199, 166)) for x in range(40, 1960, 120)]
    cv = plate((226, 208, 176), (206, 184, 150), 17691, d); p = {}
    for nm, c in (('hand', (222, 180, 152)), ('shade', (74, 58, 50))):
        L = Layer(17692 if nm == 'hand' else 17693); limb(L, (900, 1240), (940, 820), 112, 88, c); hand(L, (940, 820), 180, 'open', 6.0, c, side=1, nails=nm == 'hand')
        if nm == 'hand': L.fill([(760, 1100), (800, 1000), (1050, 1010), (1080, 1100)], (90, 120, 150), smooth=False)
        p[nm] = (L, FIG if nm == 'hand' else dict(NONE))
    for i, (x, y) in enumerate(((180, 860), (1740, 860), (180, 200), (1740, 200), (960, 60))):
        L = Layer(17695 + i); L.oval(x, y, 74, 74, (70, 60, 52)); L.oval(x, y, 60, 60, (255, 244, 206)); L.oval(x, y, 36, 36, (255, 255, 244)); p['l%d' % i] = (L, FIG)
    return cv, p, {}


# ================================================================ the station
def snow(s, g, y, c=(214, 222, 236), n=90):
    s.fill([(-20, y + 10), (400, y - 8), (1000, y + 6), (1500, y - 10), (1940, y + 4), (1940, 1100), (-20, 1100)], c); [s.oval(g.uniform(0, 1920), y + 20 + (1080 - y) * g.random() ** 1.4, g.uniform(30, 150), g.uniform(3, 9), mix(c, (170, 186, 214), g.uniform(.1, .5))) for _ in range(n)]


@piece_set
def arctic():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 90), (-20, y + 90)], c, smooth=False) for y, c in ((-20, (104, 128, 164)), (60, (124, 144, 174)), (150, (150, 160, 180)), (240, (182, 176, 180)), (330, (214, 188, 172)), (420, (236, 196, 156)), (500, (244, 202, 144)))]
        s.fill([(-20, 590), (160, 540), (420, 566), (640, 520), (900, 570), (1240, 548), (1500, 574), (1760, 530), (1940, 562), (1940, 640), (-20, 640)], (160, 170, 198)); snow(s, g, 610)
    cv = plate((110, 132, 166), (230, 200, 160), 17701, d); p = {}
    L = Layer(17702); L.oval(300, 520, 66, 66, (255, 206, 110)); L.oval(300, 520, 52, 52, (255, 232, 160)); p['sun'] = (L, NONE)
    L = Layer(17703); rect(L, 420, 560, 760, 760, (150, 66, 54)); [band(L, [(420, y), (760, y)], 2.4, (118, 48, 40)) for y in range(584, 760, 26)]; L.fill([(390, 566), (470, 470), (710, 470), (790, 566)], (70, 74, 84), smooth=False); L.fill([(396, 560), (470, 466), (710, 466), (784, 560), (740, 548), (440, 548)], (232, 238, 246), smooth=False); rect(L, 640, 400, 684, 480, (90, 92, 98)); rect(L, 470, 610, 560, 690, (238, 234, 220)); rect(L, 480, 620, 550, 680, (255, 216, 130)); rect(L, 512, 620, 518, 680, (238, 234, 220)); rect(L, 630, 610, 710, 760, (60, 44, 40)); L.fill([(400, 752), (790, 752), (810, 776), (380, 776)], (232, 238, 246)); p['hut'] = (L, FIG)
    L = Layer(17704); c = (96, 60, 58); [band(L, [(1000 + sd * 34, 760), (1000 + sd * 8, 60)], 7, c) for sd in (-1, 1)]; [band(L, [(1000 - (34 - q * 2.2), 760 - q * 58), (1000 + (34 - (q + 1) * 2.2), 760 - (q + 1) * 58)], 4, c) for q in range(12)]; [band(L, [(1000 + (34 - q * 2.2), 760 - q * 58), (1000 - (34 - (q + 1) * 2.2), 760 - (q + 1) * 58)], 4, c) for q in range(12)]; [band(L, [(1000, 160), (x, 764)], 2.2, (90, 92, 104)) for x in (820, 1180)]; band(L, [(1000, 60), (1000, 20)], 5, c); L.oval(1000, 20, 9, 9, (220, 50, 40)); p['mast'] = (L, NONE)
    A = dict(rim=(236, 226, 214))
    p['tom'] = man(960, 860, .2, 17710, TOMAS, after=lambda l, m: (beard(l, m), blanket_arm(l, m)), face='stern', look=(1, 0), sh_r=-26, el_r=112, sh_l=26, el_l=-112, hip_r=-34, kn_r=30, hip_l=30, kn_l=0, **A); p['tom2'] = man(960, 860, .2, 17711, TOMAS, after=lambda l, m: (beard(l, m), blanket_arm(l, m)), face='stern', look=(1, 0), sh_r=-30, el_r=116, sh_l=30, el_l=-116, hip_r=-6, kn_r=40, hip_l=12, kn_l=-20, **A)
    p['ing'] = man(960, 1010, .42, 17712, INGRID, after=hat, face='stern', look=(-1, 0), sh_r=-10, sh_l=26, el_l=136, hand_l='fist', **A)
    def rad(l, m): hat(l, m); w = m.J()['wr_l']; k = m.k; rect(l, w[0] - 30 * k, w[1] - 100 * k, w[0] + 26 * k, w[1] + 20 * k, (40, 42, 46)); band(l, [(w[0] + 14 * k, w[1] - 100 * k), (w[0] + 18 * k, w[1] - 240 * k)], 7 * k, (40, 42, 46))
    p['ing_r'] = man(960, 1010, .42, 17713, INGRID, after=rad, face='tired', look=(-1, -.1), sh_r=-10, sh_l=26, el_l=140, hand_l='grip', **A)
    for i, x in enumerate((620, 1300)): p['sil%d' % i] = man(x, 960, .34, 17714 + i, SILVER, after=silver, face='none', sh_r=-30 if i else -12, el_r=84 if i else 6, sh_l=12 if i else 30, el_l=-6 if i else -84, hand_r='grip', hand_l='grip', **A)
    def pole(L, x, y, k): band(L, [(x, y), (x, y - 250 * k)], 10 * k, (60, 66, 72)); [band(L, [(x, y - 70 * k), (x + q * 44 * k, y + 6 * k)], 7 * k, (60, 66, 72)) for q in (-1, 1)]; L.oval(x, y - 270 * k, 40 * k, 40 * k, (70, 76, 82)); L.oval(x, y - 270 * k, 31 * k, 31 * k, (255, 252, 232))
    PO = [(500, 880, 1.15), (700, 760, .8), (960, 725, .7), (1220, 760, .8), (1420, 880, 1.15)]
    for i, (x, y, k) in enumerate(PO): L = Layer(17720 + i); pole(L, x, y, k); p['po%d' % i] = (L, FIG)
    L = Layer(17730); c = (62, 72, 64); L.fill([(760, 260), (840, 200), (1000, 200), (1070, 250), (1060, 300), (800, 306)], c); L.fill([(1040, 236), (1290, 226), (1300, 250), (1050, 276)], c, smooth=False); L.fill([(1270, 190), (1310, 180), (1316, 256), (1280, 256)], c, smooth=False); L.fill([(776, 256), (838, 212), (884, 212), (884, 262)], (150, 180, 196), smooth=False); band(L, [(920, 200), (920, 170)], 9, (40, 44, 42)); band(L, [(800, 330), (1040, 330)], 7, (40, 44, 42)); [band(L, [(x, 300), (x, 330)], 5, (40, 44, 42)) for x in (840, 1000)]; p['heli'] = (L, FIG)
    return cv, p, dict(poles=PO)


def blanket_arm(l, m):
    k = m.k; J = m.J(); a, b = J['wr_r'], J['wr_l']; x = m.x + 40 * k; y = m.y + 300 * k; cover(l, [(x - 170 * k, y - 60 * k), (x + 150 * k, y - 80 * k), (x + 170 * k, y + 60 * k), (x - 150 * k, y + 90 * k)], (196, 74, 60)); [l.stroke([(x - 160 * k, y + q * 40 * k), (x + 160 * k, y - 16 * k + q * 40 * k)], 9 * k + .6, (240, 218, 180)) for q in (-1, 1)]


@piece_set
def run():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 90), (-20, y + 90)], c, smooth=False) for y, c in ((-20, (96, 120, 160)), (60, (116, 138, 172)), (150, (140, 156, 184)), (230, (168, 174, 192)), (310, (196, 192, 200)))]
        s.fill([(-20, 380), (260, 330), (520, 362), (800, 322), (1100, 360), (1420, 330), (1700, 356), (1940, 336), (1940, 430), (-20, 430)], (176, 184, 208)); snow(s, g, 400, (224, 226, 234))
    cv = plate((100, 124, 162), (220, 222, 230), 17751, d); p = {}
    for i, kw in enumerate((dict(sh_r=-44, el_r=-30, sh_l=24, el_l=-6, hip_r=-10, kn_r=26, hip_l=22, kn_l=-4), dict(sh_r=-24, el_r=6, sh_l=44, el_l=30, hip_r=-24, kn_r=4, hip_l=8, kn_l=-26))): p['tom%d' % i] = man(960, 1080, .42, 17752 + i, TOMAS, back=True, after=lambda l, m: [cover(l, [(m.x + sd * 150 * m.k, m.y + 210 * m.k), (m.x + sd * 250 * m.k, m.y + 200 * m.k), (m.x + sd * 240 * m.k, m.y + 420 * m.k), (m.x + sd * 130 * m.k, m.y + 400 * m.k)], (196, 74, 60)) for sd in (-1, 1)], rim=(255, 230, 190), **kw)
    L = Layer(17756); [(L.oval(960 + sd * 34 * (1 - q * .07), 1040 - q * 44, 15 - q, 24 - q * 1.7, (164, 174, 204)), L.oval(960 + sd * 34 * (1 - q * .07), 1044 - q * 44, 11 - q * .8, 18 - q * 1.4, (140, 152, 188))) for q in range(8) for sd in ((-1,) if q % 2 else (1,))]; p['prints'] = (L, NONE)
    return cv, p, {}


KID, HUT, MAST = (1300, 420), (560, 780), (700, 300)


@piece_set
def topice():
    def d(s, g):
        full(s, (218, 225, 237)); [s.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(40, 200), g.uniform(10, 40), mix((218, 225, 237), (196, 208, 230), g.uniform(.1, .7))) for _ in range(150)]; [s.stroke([(x := g.uniform(0, 1920), y := g.uniform(0, 1080)), (x + 60, y + 8), (x + 130, y - 4)], 2, (190, 202, 226)) for _ in range(60)]
    cv = plate((218, 225, 237), (208, 217, 232), 17801, d); p = {}; ang = -25.94; X, Y = HUT
    def q_(u, v): a = math.radians(ang); return (X + u * math.cos(a) - v * math.sin(a), Y + u * math.sin(a) + v * math.cos(a))
    L = Layer(17802); L.fill([q_(-92, -70), q_(92, -70), q_(92, 70), q_(-92, 70)], (150, 160, 180), smooth=False); L.fill([q_(-92, -70), q_(92, -70), q_(92, 0), q_(-92, 0)], (240, 244, 250), smooth=False); L.fill([q_(-92, 0), q_(92, 0), q_(92, 70), q_(-92, 70)], (206, 215, 230), smooth=False); band(L, [q_(-92, 0), q_(92, 0)], 5, (110, 60, 54)); L.fill([q_(30, -46), q_(62, -46), q_(62, -16), q_(30, -16)], (90, 92, 98), smooth=False); p['hut'] = (L, FIG)
    L = Layer(17803); X2, Y2 = MAST; [band(L, [(X2 - 22, Y2 - 22 * q), (X2 + 22, Y2 + 22 * q)], 5, (96, 60, 58)) for q in (-1, 1)]; box(L, X2 - 22, Y2 - 22, X2 + 22, Y2 + 22, 6, (96, 60, 58)); [band(L, [(X2, Y2), (X2 + a, Y2 + b)], 2, (120, 124, 140)) for a, b in ((-96, -60), (96, -60), (-96, 60), (96, 60))]; L.oval(X2, Y2, 7, 7, (220, 50, 40)); p['mast'] = (L, NONE)
    L = Layer(17804); [(L.oval(X2 + a, Y2 + b, 9, 9, (120, 134, 168)), L.oval(X2 + a, Y2 + b, 6, 6, (40, 50, 78))) for a in (-22, 22) for b in (-22, 22)]; p['holes'] = (L, NONE)
    for i in range(2):
        g = R(17810 + i); L = Layer(17810 + i); L.fill([(KID[0] + math.cos(a) * 21 * g.uniform(.88, 1.1), KID[1] + math.sin(a) * 17 * g.uniform(.88, 1.1)) for a in np.linspace(0, 6.28, 11, endpoint=False)], SMK); L.oval(KID[0], KID[1] - 2, 10, 10, SMK2); p['kid%d' % i] = (L, NONE)
    L = Layer(17813); a = math.atan2(KID[1] - HUT[1], KID[0] - HUT[0]); [L.oval(HUT[0] + math.cos(a) * (128 + q * 24) - math.sin(a) * (7 if q % 2 else -7), HUT[1] + math.sin(a) * (128 + q * 24) + math.cos(a) * (7 if q % 2 else -7), 6.5, 4.5, (132, 146, 184)) for q in range(13)]; p['prints'] = (L, NONE)
    L = Layer(17814); L.oval(960, 540, 24, 15, INGRID['shirt']); L.oval(960, 540, 12, 12, (188, 44, 42)); L.oval(960, 540, 5, 5, (226, 214, 200)); p['ing'] = (L, dict(rim_rgb=(240, 236, 230), shadow=(0, 0)))
    for i in range(12): a = i * math.pi / 6; x, y = KID[0] + math.cos(a) * 190, KID[1] + math.sin(a) * 190; L = Layer(17820 + i); L.oval(x, y, 17, 17, (70, 76, 82)); L.oval(x, y, 11, 11, (255, 252, 232)); p['po%d' % i] = (L, NONE)
    return cv, p, dict(kid=KID, hut=HUT, mast=MAST)


@piece_set
def win():
    def d(s, g):
        full(s, (134, 92, 62)); [band(s, [(-20, y), (1940, y)], 4, (108, 72, 48)) for y in range(40, 1100, 76)]; rect(s, 560, 130, 1360, 690, (90, 60, 40)); rect(s, 590, 160, 1330, 660, (196, 184, 180)); rect(s, 590, 330, 1330, 430, (232, 196, 152)); rect(s, 590, 430, 1330, 660, (216, 223, 236)); s.oval(720, 380, 40, 40, (255, 226, 146)); s.fill([(590, 430), (760, 400), (980, 424), (1190, 398), (1330, 420), (1330, 440), (590, 440)], (160, 170, 198), smooth=False); rect(s, 950, 160, 970, 660, (90, 60, 40)); rect(s, 590, 400, 1330, 414, (90, 60, 40)); rect(s, 540, 690, 1380, 724, (106, 72, 48)); rect(s, 120, 200, 400, 480, (222, 214, 190)); box(s, 120, 200, 400, 480, 6, (90, 60, 40)); s.stroke([(150, 420), (210, 340), (260, 380), (330, 270), (372, 300)], 5, (170, 60, 50)); s.oval(1640, 240, 90, 90, (60, 44, 34)); s.oval(1640, 240, 76, 76, (238, 232, 214)); band(s, [(1640, 240), (1640, 184)], 7, (40, 34, 30)); band(s, [(1640, 240), (1680, 262)], 7, (40, 34, 30))
    cv = plate((134, 92, 62), (96, 64, 44), 17851, d); p = {}
    def cup(l, m): w = m.J()['wr_l']; k = m.k; cover(l, [(w[0] - 40 * k, w[1] - 60 * k), (w[0] + 44 * k, w[1] - 60 * k), (w[0] + 36 * k, w[1] + 50 * k), (w[0] - 32 * k, w[1] + 50 * k)], (232, 228, 214)); l.stroke([(w[0] - 40 * k, w[1] - 60 * k), (w[0] + 44 * k, w[1] - 60 * k)], 9 * k, (90, 56, 40), taper=False)
    p['ing'] = man(470, 1180, .56, 17852, INGRID, after=lambda l, m: (hat(l, m), cup(l, m)), face='normal', look=(1, 0), sh_l=16, el_l=112, hand_l='grip'); p['tom'] = man(1430, 1180, .57, 17853, TOMAS, after=lambda l, m: (beard(l, m), cup(l, m)), face='normal', look=(-1, 0), sh_l=16, el_l=112, hand_l='grip')
    p['tom_l'] = man(1180, 1180, .57, 17854, TOMAS, after=beard, face='normal', look=(-1, -.4), head=-6, sh_r=-60, el_r=-70, hand_r='open'); p['ing_l'] = man(470, 1180, .56, 17855, INGRID, after=lambda l, m: (hat(l, m), cup(l, m)), face='afraid', look=(1, 0), sh_l=16, el_l=112, hand_l='grip')
    L = Layer(17856); w = (90, 60, 40); rect(L, -20, -20, 1940, 90, w); rect(L, -20, 1000, 1940, 1100, w); rect(L, -20, -20, 90, 1100, w); rect(L, 1830, -20, 1940, 1100, w); rect(L, 942, 60, 978, 1020, w); rect(L, 60, 380, 1860, 406, w); p['frame'] = (L, FIG)
    return cv, p, {}


@piece_set
def porch():
    def d(s, g):
        full(s, (150, 66, 54)); [band(s, [(-20, y), (1940, y)], 5, (120, 50, 42)) for y in range(30, 900, 74)]; rect(s, 660, 100, 1260, 960, (232, 226, 210)); rect(s, 700, 140, 1220, 960, (54, 40, 38)); rect(s, 720, 160, 1200, 960, (74, 54, 46)); rect(s, 180, 260, 520, 600, (232, 226, 210)); rect(s, 206, 286, 494, 574, (240, 196, 116)); rect(s, 342, 286, 358, 574, (232, 226, 210)); rect(s, 206, 422, 494, 438, (232, 226, 210)); s.fill([(-20, 930), (640, 950), (1280, 944), (1940, 930), (1940, 1100), (-20, 1100)], (222, 228, 238)); s.fill([(150, 262), (550, 262), (530, 236), (170, 236)], (232, 238, 246))
    cv = plate((150, 66, 54), (120, 56, 48), 17871, d); p = {}
    def hush(l, m): hat(l, m); hx, hy = head_of(m); k = m.k; hand(l, (hx + 96 * k, hy + 186 * k), 132, 'open', 1.6 * k, m.p['skin'], side=-1, nails=False); limb(l, (hx + 250 * k, hy + 520 * k), (hx + 100 * k, hy + 190 * k), 50 * k, 38 * k, m.p['shirt'])
    p['ing'] = man(960, 1010, .52, 17872, INGRID, after=hush, face='hush'); p['ing2'] = man(960, 1010, .52, 17873, INGRID, after=hat, face='afraid', sh_r=-50, el_r=-30, hand_r='open')
    return cv, p, {}


# ================================================================ tent, form, close, space
@piece_set
def tent():
    def d(s, g): full(s, (186, 150, 104)); [s.fill([(960, -300), (x, 880), (x + 190, 880)], dark((204, 166, 116), .9 + .1 * (i % 2)), smooth=False) for i, x in enumerate(range(-200, 2000, 190))]; s.fill([(820, 140), (1100, 140), (1200, 860), (720, 860)], (110, 80, 56), smooth=False); s.fill([(846, 170), (1074, 170), (1160, 860), (760, 860)], (234, 196, 158), smooth=False); s.oval(960, 520, 40, 40, (255, 226, 140)); s.fill([(812, 560), (1122, 560), (1160, 860), (760, 860)], (214, 220, 234), smooth=False); s.fill([(816, 556), (900, 536), (1010, 554), (1108, 540), (1114, 570), (810, 570)], (160, 164, 190), smooth=False); s.fill([(-20, 860), (1940, 860), (1940, 1100), (-20, 1100)], (126, 100, 74))
    cv = plate((186, 150, 104), (130, 100, 70), 17901, d); p = {}
    def wrap_(l, m): k = m.k; cover(l, [(m.x - 40 * k, m.y + 6 * k), (m.x - 190 * k, m.y + 70 * k), (m.x - 250 * k, m.y + 620 * k), (m.x + 250 * k, m.y + 620 * k), (m.x + 190 * k, m.y + 70 * k), (m.x + 40 * k, m.y + 6 * k), (m.x, m.y + 130 * k)], (122, 128, 100)); [l.stroke([(m.x + sd * 60 * k, m.y + 90 * k), (m.x + sd * 110 * k, m.y + 600 * k)], 6 * k + .6, (92, 98, 74)) for sd in (-1, 1)]; hat(l, m)
    p['ing'] = man(520, 1180, .56, 17902, INGRID, after=wrap_, face='tired', look=(1, 0)); p['ing2'] = man(520, 1180, .56, 17903, INGRID, after=wrap_, face='tired', look=(1, -.5), head=6)
    def form_(l, m): sheen(l, m); k = m.k; x, y = m.x - 90 * k, m.y + 420 * k; cover(l, [(x - 120 * k, y - 100 * k), (x + 110 * k, y - 120 * k), (x + 130 * k, y + 120 * k), (x - 100 * k, y + 140 * k)], (240, 236, 222)); [l.stroke([(x - 90 * k, y - 60 * k + q * 40 * k), (x + 80 * k, y - 74 * k + q * 40 * k)], 5 * k, (120, 116, 110)) for q in range(4)]
    p['doc'] = man(1420, 1180, .56, 17904, DOCT, after=form_, face='tired', look=(-1, .6), sh_r=-20, el_r=106, hand_r='grip', sh_l=20, el_l=-112, hand_l='grip'); p['doc_l'] = man(1420, 1180, .56, 17905, DOCT, after=form_, face='tired', look=(-1, 0), sh_r=-20, el_r=106, hand_r='grip', sh_l=20, el_l=-112, hand_l='grip')
    L = Layer(17906); L.fill([(560, 860), (1380, 860), (1480, 960), (460, 960)], (150, 108, 70), smooth=False); rect(L, 460, 958, 1480, 990, (112, 78, 50)); rect(L, 940, 820, 980, 880, (70, 66, 62)); rect(L, 920, 872, 1000, 890, (50, 48, 46)); L.oval(960, 780, 44, 52, (255, 236, 170)); L.oval(960, 780, 26, 32, (255, 252, 226)); rect(L, 930, 724, 990, 738, (70, 66, 62)); p['table'] = (L, FIG)
    return cv, p, {}


@piece_set
def form():
    def d(s, g): full(s, (150, 108, 70)); [band(s, [(-20, y), (1940, y + g.uniform(-8, 8))], 4, (130, 90, 58)) for y in range(30, 1100, 90)]
    cv = plate((150, 108, 70), (112, 78, 50), 17931, d); p = {}
    L = Layer(17932); L.fill([(520, 110), (1400, 104), (1412, 1100), (508, 1100)], (242, 237, 222), smooth=False); [L.stroke([(590, y), (1330, y)], 2.4, (176, 170, 156), taper=False) for y in range(390, 1060, 110)]; p['page'] = (L, CK, lambda im, off: (text_on(im, off, 960, 196, 'WITNESS REPORT', FI, 66, (40, 36, 34)), text_on(im, off, 960, 272, 'WEATHER STATION, 78 N', FCB, 30, (90, 84, 78))))
    L = Layer(17933); c = (30, 22, 20); limb(L, (300, 1300), (700, 850), 130, 92, c); hand(L, (700, 850), 222, 'open', 5.6, c, side=1, nails=False); p['hsh'] = (L, NONE)
    L = Layer(17934); band(L, [(1330, 940), (1060, 640)], 20, INKC); band(L, [(1330, 940), (1060, 640)], 14, (40, 70, 130)); hand(L, (1300, 860), 128, 'grip', 3.7, DOCT['skin'], side=-1, nails=False); limb(L, (1700, 1240), (1300, 860), 100, 70, SILVER['shirt']); 0; p['pen'] = (L, FIG)
    return cv, p, {}


@piece_set
def close():
    def d(s, g): full(s, (150, 118, 82)); [s.fill([(960, -900), (x, 1100), (x + 300, 1100)], dark((168, 134, 94), .92 + .08 * (i % 2)), smooth=False) for i, x in enumerate(range(-400, 2300, 300))]
    cv = plate((150, 118, 82), (104, 80, 56), 17951, d); p = {}; f = lambda nm, i, dress, after=None, **kw: p.__setitem__(nm, man(960, 760, 1.42, 17960 + i, dress, after=after, feet=False, rim=(226, 216, 200), **kw))
    f('i_calm', 0, INGRID, hat, face='tired', look=(0, 0)); f('i_up', 1, INGRID, hat, face='tired', look=(.6, -1)); f('i_side', 2, INGRID, hat, face='tired', look=(-1, -.2)); f('i_fear', 3, INGRID, hat, face='afraid'); f('i_down', 4, INGRID, hat, face='tired', look=(.3, 1))
    f('d_tired', 5, DOCT, sheen, face='tired', look=(-.6, .1)); f('d_smile', 6, DOCT, sheen, face='smile', look=(-.6, 0)); f('d_flat', 7, DOCT, sheen, face='normal', look=(-.3, .4)); f('d_fear', 8, DOCT, sheen, face='afraid'); f('t_look', 9, TOMAS, beard, face='normal', look=(-1, -.2))
    return cv, p, {}


@piece_set
def snowc():
    def d(s, g): [s.fill([(-20, y), (1940, y), (1940, y + 170), (-20, y + 170)], c, smooth=False) for y, c in ((-20, (108, 130, 164)), (140, (142, 156, 180)), (300, (190, 180, 180)), (460, (232, 194, 158)))]; s.fill([(-20, 640), (400, 600), (900, 630), (1500, 596), (1940, 630), (1940, 720), (-20, 720)], (160, 170, 198)); snow(s, g, 690)
    return plate((110, 132, 166), (216, 222, 234), 17981, d), dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def space():
    def d(s, g): full(s, (30, 34, 56)); [s.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(60, 240), g.uniform(30, 120), mix((30, 34, 56), (44, 44, 76), g.uniform(0, .6))) for _ in range(40)]; [s.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(1, 3), g.uniform(1, 3), (210, 214, 226)) for _ in range(170)]
    cv = plate((30, 34, 56), (24, 26, 46), 18001, d); p = {}
    L = Layer(18002); L.fill([(-140 + math.cos(a) * (560 if i % 2 else 610), 540 + math.sin(a) * (560 if i % 2 else 610)) for i, a in enumerate(np.linspace(0, 6.283, 56, endpoint=False))], (246, 150, 44), smooth=False); L.oval(-140, 540, 550, 550, (252, 184, 66)); L.oval(-140, 540, 470, 470, (255, 212, 106)); L.oval(-140, 540, 370, 370, (255, 234, 158)); p['sun'] = (L, FIG)
    L = Layer(18003); X = 1160; L.oval(X, 540, 150, 150, (58, 120, 186)); g_ = (110, 152, 88)
    for pts in ([(-80, -90), (-20, -110), (10, -70), (-30, -30), (-60, 10), (-96, -20)], [(-50, 20), (-10, 30), (0, 80), (-34, 116), (-60, 70)], [(40, -80), (100, -60), (118, -10), (70, 10), (40, -30)], [(50, 40), (90, 30), (100, 70), (60, 90)]): L.fill([(X + a, 540 + b) for a, b in pts], g_)
    L.oval(X, 396, 66, 16, (240, 244, 250)); L.oval(X, 684, 58, 12, (240, 244, 250)); p['earth'] = (L, dict(rim_rgb=(236, 234, 226), shadow=(0, 0)))
    im = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); dr.pieslice(((X - 151) * SS, 389 * SS, (X + 151) * SS, 691 * SS), -90, 90, fill=(6, 7, 14, 215)); b = im.getbbox(); p['night'] = ('img', im.crop(b), (b[0], b[1]))
    return cv, p, dict(earth=[X, 540, 150])


# ================================================================ file
@piece_set
def file():
    cv = S1.file()[0]; p = {}; ink = (40, 36, 34); SY = 470; SX = (720, 960, 1200)
    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER): c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    def child(L, rgb, X=900, grow=0):
        for sd in (-1, 1): limb(L, (X + sd * 40, 676), (X + sd * 50, 850), 40 + grow, 33 + grow, rgb); limb(L, (X + sd * 74, 512), (X + sd * 124, 690), 30 + grow, 22 + grow, rgb); L.oval(X + sd * 58, 866, 48 + grow, 22 + grow, rgb)
        L.fill([(X - 88 - grow, 500), (X, 470 - grow), (X + 88 + grow, 500), (X + 94 + grow, 690), (X, 730 + grow), (X - 94 - grow, 690)], rgb); L.oval(X, 394, 94 + grow, 92 + grow, rgb)
    ru = sheet(18101); child(ru, (120, 112, 100), grow=5); child(ru, PAPER)
    band(ru, [(1190, 300), (1190, 888)], 9, ink); [band(ru, [(1190, 888 - q * 73.5), (1190 + (46 if q % 2 == 0 else 28), 888 - q * 73.5)], 6, ink) for q in range(9)]; [ru.stroke([(700 + q * 30, 300), (714 + q * 30, 300)], 3, (150, 140, 126), taper=False) for q in range(16)]; ru.stroke([(700, 888), (1180, 888)], 4, (150, 140, 126), taper=False)
    p['ruler'] = (ru, CK, lambda im, off: (text_on(im, off, 690, 200, 'SCP-017', FI, 72, ink), [text_on(im, off, 1270, 888 - q * 147, str(q * 20), FCB, 30, ink) for q in range(5)]))
    for nm, y0, y1 in (('f_arms', 0, 0), ('f_legs', 0, 0), ('f_head', 0, 0)):
        L = Layer(18102 + len(nm) + ord(nm[2])); X = 900
        if nm == 'f_arms': [limb(L, (X + sd * 74, 512), (X + sd * 124, 690), 30, 22, SMK) for sd in (-1, 1)]; L.fill([(X - 88, 500), (X, 470), (X + 88, 500), (X + 94, 690), (X, 730), (X - 94, 690)], SMK)
        elif nm == 'f_legs': [(limb(L, (X + sd * 40, 676), (X + sd * 50, 850), 40, 33, SMK), L.oval(X + sd * 58, 866, 48, 22, SMK)) for sd in (-1, 1)]
        else: L.oval(X, 394, 94, 92, SMK)
        p[nm] = (L, dict(NONE, wash=.1))
    ty = sheet(18110); p['typed'] = (ty, CK, lambda im, off: (text_on(im, off, 690, 210, 'SCP-017', FI, 72, ink), [tl(im, off, 580, 320 + i * 56, s, FCB, 28, (110, 104, 96)) for i, s in enumerate(('Attempts to see beneath the', 'shroud have failed.'))]))
    si = sheet(18111, 160, 300, 1760, 860, (236, 230, 214)); k_ = (26, 24, 26); si.fill([(300, 500), (322, 500), (322, 700), (311, 726), (300, 700)], k_, smooth=False)
    rect(si, 520, 480, 536, 780, k_); rect(si, 520, 640, 660, 662, k_); rect(si, 646, 640, 660, 780, k_); rect(si, 520, 480, 560, 500, k_)
    si.oval(870, 430, 34, 40, k_); si.fill([(820, 480), (920, 480), (906, 640), (834, 640)], k_, smooth=False); [(limb(si, (870 + sd * 22, 630), (870 + sd * 28, 780), 21, 15, k_), limb(si, (870 + sd * 44, 494), (870 + sd * 66, 630), 14, 10, k_)) for sd in (-1, 1)]
    rect(si, 1060, 480, 1330, 720, k_); si.fill([(1340, 560), (1410, 560), (1450, 640), (1450, 720), (1340, 720)], k_, smooth=False); [(si.oval(x, 736, 42, 42, (236, 230, 214)), si.oval(x, 736, 35, 35, k_)) for x in (1120, 1270, 1400)]; si.stroke([(220, 780), (1700, 780)], 3, (120, 112, 100), taper=False); p['sils'] = (si, CK)
    pg = sheet(18112); LN = ['Item #: SCP-017', 'Object Class: Keter', '', 'Contained in an acrylic glass cage', 'in a room lit from every side.', 'Entry only to replace a lamp.']
    for (nm, rgb), x in zip(SCALE_C, SX): rect(pg, x - 100, SY - 40, x + 100, SY + 40, mix(rgb, PAPER, .7)); box(pg, x - 100, SY - 40, x + 100, SY + 40, 3, mix(rgb, (0, 0, 0), .2))
    p['page'] = (pg, CK, lambda im, off: (text_on(im, off, 780, 210, 'SCP-017', FI, 80, ink), text_on(im, off, 780, 300, 'SHADOW PERSON', FI, 44, ink), [text_on(im, off, x, SY, nm, FI, 40, mix(rgb, PAPER, .45)) for (nm, rgb), x in zip(SCALE_C, SX)], [tl(im, off, 580, 580 + i * 50, s, FCB, 27, ink) for i, s in enumerate(LN)]))
    L = Layer(18113); rect(L, SX[2] - 100, SY - 40, SX[2] + 100, SY + 40, (210, 40, 40)); p['on_keter'] = (L, NONE, lambda im, off: text_on(im, off, SX[2], SY, 'KETER', FI, 40, (40, 6, 6)))
    p['blank'] = (sheet(18114), CK, lambda im, off: text_on(im, off, 780, 210, 'SCP-017', FI, 80, ink))
    p['nowhere'] = (sheet(18115), CK, lambda im, off: (text_on(im, off, 780, 210, 'SCP-017', FI, 80, ink), tl(im, off, 580, 340, 'FOUND AT:', FCB, 40, ink)))
    def st(nm, lines, w, h_, rot=0, seed=0, xy=(960, 540)): s_ = stamp(lines, w, h_, RED, rot, seed); p[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-017', 'SHADOW PERSON'], 1300, 400, rot=4, seed=71); st('st_ours', ['OUR STORY'], 760, 200, rot=-6, seed=72, xy=(960, 640)); st('st_keter', ['KETER'], 700, 240, rot=-7, seed=73, xy=(960, 760))
    return cv, p, {}


if __name__ == '__main__':
    for n in sys.argv[1:] or list(SETS):
        print(n, flush=True); r = SETS[n](); S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
