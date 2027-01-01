"""Cut-out sets for SCP-019 THE MONSTER POT (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-18.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a giant painted Greek jar on a grate at zero degrees; one monster climbs out every hour, mumbling in Ancient Greek.
Our story: Boyd, eleven years on the button, and Iris, who reads the kind of Greek nobody has spoken for two thousand years.
  room      the jar room from the glass: jar back (the hole), jar front, ladder, hammer
  crea      the creatures, one pose each, feet at (960, 900)
  watch     the watching room: the big window (the jar room is pasted in live), people, desk, chair, cup
  rim       the top of the ladder: Boyd over the mouth of the jar;   top  the mouth from above
  button    the red button close;   clockw  a bare wall for the clock;   pen  the cage;   tape  the recorder;   shelf  the tapes
  vase      Pandora in black figures;   agora  an old street at night;   band  the painted side of the jar close
  glass     the window full of them;   facec  one face close;   close  our people close;   plan, gym, file
Fire, frost, clock hands, steam, light, sound waves and numbers are drawn live in anim.py. Shots: ../shotlist.txt"""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m


S18 = _load('sets018', os.path.join(HOR, 'scp018_long', 'art', 'sets.py'))
for _n in dir(S18):
    if not _n.startswith('__') and _n not in ('SETS', 'ROOT', 'HERE', 'HOR', 'piece_set'): globals().setdefault(_n, getattr(S18, _n))
ROOT = os.path.join(HERE, 'out', 'sprites'); S8.ROOT = ROOT; SETS = {}
def piece_set(fn): SETS[fn.__name__] = fn; return fn


TER, TERD, TERL, BLK_ = (198, 106, 60), (150, 74, 44), (222, 138, 88), (36, 27, 27)
GUARD = dict(shirt=(58, 82, 112), shirt_d=(40, 58, 82), pants=(44, 50, 64), pants_d=(32, 36, 48), boots=(24, 22, 22), hair='short', hair_c=(92, 58, 38), skin=(226, 186, 160))
NEWG = dict(shirt=(112, 74, 96), shirt_d=(80, 50, 68), pants=(44, 50, 64), pants_d=(32, 36, 48), boots=(24, 22, 22), hair='long', hair_c=(54, 36, 32), skin=(206, 160, 130), collar=True)
BOYD = dict(shirt=(74, 92, 70), shirt_d=(52, 66, 50), pants=(66, 60, 56), pants_d=(48, 44, 40), boots=(40, 32, 28), hair='short', hair_c=(186, 184, 180), skin=(224, 180, 156))
IRIS = dict(shirt=(240, 190, 52), shirt_d=(196, 146, 32), pants=(58, 70, 98), pants_d=(42, 52, 74), boots=(150, 60, 48), hair='short', hair_c=(58, 34, 28), skin=(214, 166, 134), collar=True)
GREEK = dict(shirt=(226, 214, 188), shirt_d=(184, 170, 142), pants=(214, 168, 136), pants_d=(180, 134, 106), boots=(120, 78, 46), hair='short', hair_c=(70, 50, 40), beard=(84, 60, 48), skin=(222, 176, 148), collar=False)


def cup_at(l, x, y, k, c=(236, 232, 222)): cover(l, [(x - 46 * k, y - 62 * k), (x + 46 * k, y - 62 * k), (x + 38 * k, y + 46 * k), (x - 38 * k, y + 46 * k)], c); l.stroke([(x + 44 * k, y - 40 * k), (x + 82 * k, y - 20 * k), (x + 40 * k, y + 24 * k)], 11 * k + .6, c, taper=False); l.oval(x, y - 62 * k, 44 * k, 9 * k, (70, 42, 28))


def stache(l, hx, hy, k, c=(190, 188, 184)):
    cover(l, [(hx - 4 * k, hy + 66 * k), (hx - 46 * k, hy + 72 * k), (hx - 74 * k, hy + 104 * k), (hx - 40 * k, hy + 100 * k), (hx, hy + 88 * k), (hx + 40 * k, hy + 100 * k), (hx + 74 * k, hy + 104 * k), (hx + 46 * k, hy + 72 * k), (hx + 4 * k, hy + 66 * k)], c, True)


def boyd(l, m):
    """a flat brown cap, a big grey moustache"""
    hx, hy = head_of(m); k = m.k; c = (122, 88, 58)
    cover(l, [(hx - 118 * k, hy - 58 * k), (hx - 126 * k, hy - 110 * k), (hx - 60 * k, hy - 168 * k), (hx + 64 * k, hy - 168 * k), (hx + 128 * k, hy - 110 * k), (hx + 118 * k, hy - 58 * k)], c, True)
    if not m.p['back']: cover(l, [(hx - 120 * k, hy - 74 * k), (hx + 120 * k, hy - 74 * k), (hx + 132 * k, hy - 44 * k), (hx, hy - 32 * k), (hx - 132 * k, hy - 44 * k)], dark(c, .72), True); stache(l, hx, hy, k)
    if m.p.get('cup'): J = m.J(); w = J['wr_' + m.p['cup']]; cup_at(l, w[0], w[1] - 16 * k, 1.05 * k)
    if m.p.get('torch'): J = m.J(); w = J['wr_' + m.p['torch']]; a = math.radians(m.p.get('ta', 60)); u = (math.cos(a), math.sin(a)); band(l, [(w[0] - u[0] * 60 * k, w[1] - u[1] * 60 * k), (w[0] + u[0] * 90 * k, w[1] + u[1] * 90 * k)], 44 * k, (52, 54, 60)); band(l, [(w[0] + u[0] * 84 * k, w[1] + u[1] * 84 * k), (w[0] + u[0] * 124 * k, w[1] + u[1] * 124 * k)], 66 * k, (255, 236, 180))


def iris(l, m):
    """a yellow raincoat, one long braid over the shoulder, big blue headphones (on the ears, or round her neck)"""
    hx, hy = head_of(m); k = m.k; c = m.p['hair_c']; on = m.p.get('on', True); ph = (58, 104, 168)
    if m.p.get('tails', True): cover(l, [(m.x - 138 * k, m.y + 520 * k), (m.x + 138 * k, m.y + 520 * k), (m.x + 164 * k, m.y + 800 * k), (m.x - 164 * k, m.y + 800 * k)], m.p['shirt'])
    if m.p['back']: cov_oval(l, hx, hy - 10 * k, 112 * k, 136 * k, c); [cov_oval(l, hx + 3 * k * (-1) ** i, hy + (110 + i * 50) * k, (34 - i * 2) * k, 34 * k, dark(c, 1 - .12 * (i % 2))) for i in range(8)]
    else:
        cover(l, [(hx - 108 * k, hy - 20 * k), (hx - 104 * k, hy - 104 * k), (hx - 30 * k, hy - 148 * k), (hx + 60 * k, hy - 142 * k), (hx + 110 * k, hy - 84 * k), (hx + 110 * k, hy - 14 * k), (hx + 60 * k, hy - 84 * k), (hx - 30 * k, hy - 76 * k)], c, True)
        [cov_oval(l, hx + (104 + 5 * math.sin(i)) * k, hy + (40 + i * 46) * k, (36 - i * 2) * k, 32 * k, dark(c, 1.15 - .2 * (i % 2))) for i in range(8)]; cov_oval(l, hx + 104 * k, hy + 408 * k, 20 * k, 14 * k, (206, 60, 54)); [l.oval(m.x, m.y + (130 + i * 90) * k, 11 * k, 11 * k, (250, 236, 200)) for i in range(4)]
    if on: l.stroke([(hx - 122 * k, hy), (hx - 112 * k, hy - 110 * k), (hx, hy - 168 * k), (hx + 112 * k, hy - 110 * k), (hx + 122 * k, hy)], 20 * k + .8, ph, taper=False); [cov_oval(l, hx + sd * 118 * k, hy + 10 * k, 36 * k, 54 * k, dark(ph, .8)) for sd in (-1, 1)]
    else: l.stroke([(m.x - 92 * k, m.y - 4 * k), (m.x - 60 * k, m.y + 66 * k), (m.x, m.y + 88 * k), (m.x + 60 * k, m.y + 66 * k), (m.x + 92 * k, m.y - 4 * k)], 20 * k + .8, ph, taper=False); [cov_oval(l, m.x + sd * 90 * k, m.y + 4 * k, 36 * k, 46 * k, dark(ph, .8)) for sd in (-1, 1)]


def capg(l, m):
    hx, hy = head_of(m); k = m.k; c = m.p['shirt_d']
    cover(l, [(hx - 114 * k, hy - 66 * k), (hx - 124 * k, hy - 120 * k), (hx - 60 * k, hy - 176 * k), (hx + 60 * k, hy - 176 * k), (hx + 124 * k, hy - 120 * k), (hx + 114 * k, hy - 66 * k)], c, True)
    if not m.p['back']: cover(l, [(hx - 104 * k, hy - 78 * k), (hx + 104 * k, hy - 78 * k), (hx + 92 * k, hy - 44 * k), (hx - 92 * k, hy - 44 * k)], dark(c, .6), True); cov_oval(l, hx, hy - 120 * k, 22 * k, 22 * k, (220, 184, 80))
    if m.p.get('cup'): J = m.J(); w = J['wr_' + m.p['cup']]; cup_at(l, w[0], w[1] - 16 * k, 1.05 * k)


# ================================================================ the jar: a mouth nearly as wide as a man is tall, little painted Greeks
PROF = [(0, .735), (.03, .75), (.07, .70), (.11, .635), (.17, .70), (.27, .90), (.40, 1.0), (.55, .97), (.72, .80), (.88, .60), (.97, .50), (1.0, .53)]
def jw(q): a = [x for x, _ in PROF]; return float(np.interp(q, a, [w for _, w in PROF]))


def greekman(l, x, y, k, leg=0, c=BLK_, kind='run', sq=1.0):
    """a black painted figure, feet at (x, y), about 100 k high"""
    X = lambda u, v: (x + u * k * sq, y + v * k); inc = TERL
    l.oval(*X(0, -90), 10 * k * sq, 11 * k, c); l.fill([X(-12, -76), X(12, -76), X(9, -42), X(-9, -42)], c, smooth=False); l.fill([X(-11, -46), X(11, -46), X(17, -24), X(-17, -24)], c, smooth=False)
    if kind == 'run': L_ = [((-4, -30), (-22, -18), (-36, -26 + 10 * leg)), ((4, -30), (20, -20), (26 - 6 * leg, 0))]; A = [((8, -70), (26, -62), (36, -78)), ((-8, -70), (-24, -58), (-32, -70))]
    elif kind == 'cup': L_ = [((-6, -30), (-7, -14), (-8, 0)), ((6, -30), (8, -14), (9, 0))]; A = [((8, -70), (26, -58), (30, -74)), ((-8, -70), (-20, -56), (-16, -42))]
    else: L_ = [((-6, -30), (-7, -14), (-8, 0)), ((6, -30), (8, -14), (9, 0))]; A = [((8, -70), (28, -74), (46, -90)), ((-8, -70), (-22, -60), (-20, -44))]
    for p in L_: l.stroke([X(*q) for q in p], 7 * k, c, taper=False)
    for p in A: l.stroke([X(*q) for q in p], 5 * k, c, taper=False)
    if kind == 'spear': l.stroke([X(46, -120), X(46, 0)], 2.6 * k, c, taper=False)
    l.stroke([X(-10, -60), X(10, -60)], 1.6 * k, inc, taper=False); l.stroke([X(-12, -32), X(12, -32)], 1.4 * k, inc, taper=False)
    if kind == 'cup': cover(l, [X(20, -90), X(40, -90), X(37, -72), X(23, -72)], c); l.stroke([X(40, -86), X(47, -82), X(39, -76)], 2 * k, c, taper=False); l.fill([X(0, -88), X(16, -84), X(20, -79), X(8, -81), X(0, -82), X(-8, -81), X(-20, -79), X(-16, -84)], TERL); l.fill([X(-13, -94), X(13, -94), X(16, -98), X(8, -106), X(-8, -106), X(-16, -98)], c)


def meander(l, x0, x1, y, h, c=BLK_, w=3.0):
    s = h * 1.25; x = x0
    while x + s <= x1 + .5: l.stroke([(x, y), (x, y - h), (x + s * .8, y - h), (x + s * .8, y - h * .3), (x + s * .4, y - h * .3), (x + s * .4, y - h * .62)], w, c, smooth=False, taper=False); l.stroke([(x, y), (x + s, y)], w, c, taper=False); x += s


def jar_front(l, cx, yb, H, W, last=True):
    """everything in front of the hole. yb: the foot, H: the height, W: half the widest part"""
    P_ = lambda q, u: (cx + u * W * jw(q), yb - H * (1 - q) + (1 - u * u) * W * .1 * (1 if q < .06 else .9 - .2 * q)); qs = np.linspace(0, 1, 46)
    l.fill([P_(q, -1) for q in qs] + [P_(1, u) for u in np.linspace(-1, 1, 15)] + [P_(q, 1) for q in qs[::-1]] + [P_(0, u) for u in np.linspace(1, -1, 31)], TER, smooth=False)
    def strip(q0, q1, c): l.fill([P_(q0, u) for u in np.linspace(-.995, .995, 31)] + [P_(q1, u) for u in np.linspace(.995, -.995, 31)], c, smooth=False)
    def line(q, w, c=BLK_): l.stroke([P_(q, u) for u in np.linspace(-.99, .99, 31)], w, c, taper=False)
    s = W / 340; strip(0, .035, BLK_); strip(.035, .05, TERL); strip(.10, .125, BLK_); strip(.80, .985, BLK_); line(.83, 4 * s, TER); line(.87, 3 * s, TER)
    for i in range(17): u = math.sin(-1.35 + i * .169); a, b = P_(.14, u), P_(.215, u); l.fill([(a[0] - 7 * s, a[1]), (a[0] + 7 * s, a[1]), (b[0], b[1])], BLK_ if i % 2 else (120, 40, 34), smooth=False)
    line(.235, 4 * s); line(.335, 4 * s); line(.345, 2 * s)
    for i in range(23):                                                     # a key pattern that bends round the belly
        a0 = -1.42 + i * .129; f = lambda a, q: P_(q, math.sin(a)); d = .129; l.stroke([f(a0, .32), f(a0, .258), f(a0 + d * .78, .258), f(a0 + d * .78, .30), f(a0 + d * .4, .30), f(a0 + d * .4, .28)], 3.6 * s, BLK_, smooth=False, taper=False)
    for i in range(8):
        a = -1.14 + i * .326; x, y = P_(.655, math.sin(a)); greekman(l, x, y - 2, H * .00292, i % 2, kind=('run', 'run', 'spear')[i % 3], sq=max(.35, math.cos(a)))
    line(.665, 5 * s); line(.68, 2 * s); line(.78, 3 * s)
    for i in range(15): a = -1.35 + i * .193; u = math.sin(a); p0, p1 = P_(.775, u), P_(.70, math.sin(a + .1)); l.stroke([p0, p1, P_(.775, math.sin(a + .193))], 4 * s, BLK_, taper=False, smooth=False)
    l.shade([P_(q, .42) for q in qs] + [P_(q, 1.0) for q in qs[::-1]], k=(.62, .56, .58), blur=46 * s); l.shade([P_(q, -1.0) for q in qs] + [P_(q, -.78) for q in qs[::-1]], k=(.74, .7, .72), blur=26 * s); l.light(oval=(cx - W * .34, yb - H * .62, W * .16, H * .22), k=(1.22, 1.18, 1.12), blur=30 * s)
    for a, b, c_ in ((.18, .3, -.5), (.74, .5, .2)): x, y = P_(a, c_); l.stroke([(x, y), (x + 14 * s, y + 26 * s), (x + 6 * s, y + 50 * s), (x + 24 * s, y + 80 * s)], 2 * s, (90, 46, 32))


def jar_back(l, cx, yb, H, W): w = W * jw(0); y = yb - H; l.oval(cx, y, w, W * .1, TERL); l.oval(cx, y + 2, w * .955, W * .1 * .88, (70, 40, 30)); l.oval(cx, y + 3 + W * .008, w * .92, W * .1 * .78, (10, 8, 10))


JX, JB, JH, JWD = 960, 950, 620, 350
# ================================================================ the jar room
def concrete(s, g, y1=770, c=(104, 114, 124)):
    full(s, c); panels(s, -20, y1, 388, dark(c, 1.06), rows=2); [s.stroke([(x, y), (x + g.uniform(-12, 12), y + g.uniform(40, 170))], 3, dark(c, .84)) for x, y in zip(g.uniform(0, 1920, 22), g.uniform(0, y1 - 180, 22))]
    for x in range(0, 1930, 60): h = g.uniform(10, 74); s.fill([(x - 50, y1), (x, y1 - h), (x + 60, y1)], (176, 194, 208))      # frost creeping up
    [s.oval(g.uniform(0, 1920), g.uniform(0, 120) * g.random(), g.uniform(30, 120), g.uniform(8, 26), (160, 180, 196)) for _ in range(34)]


@piece_set
def room():
    def d(s, g):
        concrete(s, g); s.fill([(-20, 770), (1940, 770), (1940, 1100), (-20, 1100)], (88, 96, 106), smooth=False); [s.oval(g.uniform(0, 1920), g.uniform(790, 1070), g.uniform(30, 150), g.uniform(5, 14), (150, 166, 180)) for _ in range(40)]
        rect(s, 1430, 384, 1660, 780, (60, 66, 72)); rect(s, 1450, 404, 1640, 780, (134, 142, 148)); box(s, 1466, 420, 1624, 764, 5, (96, 104, 110)); [s.oval(1484, y, 7, 7, (80, 86, 92)) for y in (450, 590, 730)]; rect(s, 1600, 580, 1626, 620, (60, 64, 68)); rect(s, 1500, 340, 1590, 372, (160, 44, 40))
        s.oval(960, 956, 560, 88, (58, 62, 68)); s.oval(960, 952, 540, 80, (30, 30, 34)); [band(s, [(960 + x, 952 - 80 * math.sqrt(max(0, 1 - (x / 540) ** 2))), (960 + x, 952 + 80 * math.sqrt(max(0, 1 - (x / 540) ** 2)))], 9, (84, 90, 96)) for x in range(-520, 540, 40)]; [band(s, [(960 - 540 * math.sqrt(1 - (y / 80) ** 2), 952 + y), (960 + 540 * math.sqrt(1 - (y / 80) ** 2), 952 + y)], 6, (84, 90, 96)) for y in (-50, -18, 18, 50)]
        rect(s, 240, 60, 250, 770, (120, 128, 134)); [rect(s, 228, y, 262, y + 20, (90, 96, 102)) for y in (160, 460, 690)]
    cv = plate((104, 114, 124), (78, 86, 96), 19101, d); p = {}
    L = Layer(19102); jar_back(L, JX, JB, JH, JWD); p['jback'] = (L, NONE); L = Layer(19103); jar_front(L, JX, JB, JH, JWD); p['jar'] = (L, dict(rim_rgb=(244, 226, 200), shadow=(6, 8)))
    L = Layer(19104)
    for a, b in (((520, 1000), (690, 250)), ((620, 1008), (770, 250))): band(L, [a, b], 17, (196, 170, 110))
    for i in range(11): q = (i + .6) / 11.2; band(L, [(520 + 170 * q, 1000 - 750 * q), (620 + 150 * q, 1008 - 758 * q)], 13, (176, 148, 92))
    p['ladder'] = (L, FIG)
    L = Layer(19105); band(L, [(560, 700), (930, 560)], 22, (164, 120, 72)); L.fill([(900, 500), (980, 470), (1016, 590), (936, 620)], (96, 100, 108), smooth=False); hand(L, (590, 690), -70, 'grip', 2.0, GUARD['skin'], side=1, nails=False); limb(L, (330, 860), (590, 690), 52, 38, (214, 130, 60)); p['hammer'] = (L, FIG)
    B = dict(rim=(238, 232, 216))
    p['boyd_l'] = man(648, 850, .3, 19106, BOYD, after=boyd, face='normal', back=True, sh_l=168, el_l=8, hand_l='grip', sh_r=-168, el_r=-8, hand_r='grip', hip_r=-8, kn_r=6, hip_l=10, kn_l=-16, **B)
    p['boyd_in'] = man(700, 800, .3, 19107, BOYD, after=boyd, face='normal', look=(1, 1), head=12, sh_l=70, el_l=10, hand_l='grip', torch='l', ta=70, sh_r=-30, el_r=70, hand_r='grip', hip_r=-10, hip_l=6, **B)
    p['boyd_w'] = man(470, 1010, .3, 19108, BOYD, after=boyd, face='smile', look=(1, -.4), sh_l=26, el_l=-50, hand_l='grip', torch='l', ta=-60, **B)
    return cv, p, {}


# ================================================================ the creatures
CRC, CRD = (150, 154, 160), (104, 108, 116)
def paws(l, x, y, k, c, a=90):
    for d in (-28, 0, 28): q = math.radians(a + d); l.stroke([(x, y), (x + math.cos(q) * 52 * k, y + math.sin(q) * 52 * k)], 15 * k, c)


def c_head(l, x, y, k, c=CRC, mouth='o', tilt=0, stach=False, look=0):
    cover(l, [(x - 120 * k, y - 50 * k), (x - 96 * k, y - 138 * k), (x + 10 * k, y - 168 * k), (x + 104 * k, y - 124 * k), (x + 122 * k, y - 30 * k), (x + 84 * k, y + 92 * k), (x + 10 * k, y + 146 * k), (x - 70 * k, y + 104 * k)], c, True)
    for sd, r in ((-1, 30), (1, 25)): cov_oval(l, x + sd * 46 * k + 4 * k, y - 22 * k + sd * 5 * k, (r + 9) * k, (r + 9) * k, dark(c, .62)); cov_oval(l, x + sd * 46 * k + 4 * k, y - 22 * k + sd * 5 * k, r * k, r * .9 * k, (238, 238, 226)); cov_oval(l, x + (sd * 46 + 4 + look * 9) * k, y - 20 * k + sd * 5 * k, 7 * k, 8 * k, (16, 14, 18))
    l.stroke([(x - 4 * k, y + 14 * k), (x - 10 * k, y + 36 * k)], 7 * k, dark(c, .6))
    if stach: stache(l, x + 4 * k, y + 2 * k, .96 * k, (206, 204, 200))
    my = y + (98 if stach else 76) * k
    if mouth == 'o': cov_oval(l, x + 4 * k, my, 30 * k, 26 * k, (30, 16, 20))
    elif mouth == 'big': cov_oval(l, x + 4 * k, my + 2 * k, 46 * k, 42 * k, (30, 16, 20)); [l.fill([(x + (4 + q) * k, my - 34 * k), (x + (14 + q) * k, my - 34 * k), (x + (9 + q) * k, my - 12 * k)], (226, 220, 200), smooth=False) for q in (-28, -10, 8, 20)]
    elif mouth == 'sm': cov_oval(l, x + 4 * k, my, 20 * k, 10 * k, (30, 16, 20))
    else: l.stroke([(x - 30 * k, my), (x + 4 * k, my + 5 * k), (x + 38 * k, my - 3 * k)], 7 * k, (40, 24, 28))


def c_stand(l, x, y, k, c=CRC, mouth='o', stach=False, look=0, arm=0):
    dk = dark(c, .8)
    for sd in (-1, 1): limb(l, (x + sd * 62 * k, y - 300 * k), (x + sd * 88 * k, y - 150 * k), 44 * k, 30 * k, dk); limb(l, (x + sd * 88 * k, y - 150 * k), (x + sd * 70 * k, y - 16 * k), 30 * k, 22 * k, dk); paws(l, x + sd * 76 * k, y - 20 * k, k * .8, dk, 90 - sd * 20)
    cover(l, [(x - 120 * k, y - 640 * k), (x, y - 680 * k), (x + 116 * k, y - 636 * k), (x + 92 * k, y - 430 * k), (x + 84 * k, y - 290 * k), (x - 86 * k, y - 290 * k), (x - 76 * k, y - 430 * k)], c, True)
    [l.stroke([(x - 64 * k, y - (560 - q * 46) * k), (x, y - (540 - q * 46) * k), (x + 62 * k, y - (560 - q * 46) * k)], 6 * k, dark(c, .72)) for q in range(4)]
    for sd in (-1, 1): a, b, e = (x + sd * 112 * k, y - 620 * k), (x + sd * (186 + 20 * arm) * k, y - 400 * k), (x + sd * (150 + 30 * arm) * k, y - 170 * k); limb(l, a, b, 36 * k, 26 * k, c); limb(l, b, e, 26 * k, 19 * k, c); paws(l, e[0], e[1], k, c, 90 - sd * 10)
    c_head(l, x, y - 800 * k, k, c, mouth, stach=stach, look=look)


def c_four(l, x, y, k, ph=0, c=CRC, mouth='o'):
    """on all fours, heading right"""
    dk = dark(c, .74); s = 1 if ph else -1
    for hx_, hy_, o in ((-230, -380, 1), (190, -360, -1)): a = (x + hx_ * k, y + hy_ * k); b = (x + (hx_ + s * o * 110) * k, y - 200 * k); e = (x + (hx_ + s * o * 70 - 20) * k, y - 18 * k); limb(l, a, b, 42 * k, 28 * k, dk); limb(l, b, e, 28 * k, 20 * k, dk); paws(l, *e, k * .8, dk, 50)
    cover(l, [(x - 300 * k, y - 400 * k), (x - 180 * k, y - 520 * k), (x + 40 * k, y - 500 * k), (x + 250 * k, y - 560 * k), (x + 290 * k, y - 430 * k), (x + 140 * k, y - 320 * k), (x - 100 * k, y - 350 * k), (x - 250 * k, y - 300 * k)], c, True); [l.stroke([(x + q * k, y - 490 * k), (x + (q + 16) * k, y - 400 * k), (x + q * k, y - 345 * k)], 6 * k, dark(c, .72)) for q in (-60, 0, 60, 120)]
    for hx_, hy_, o in ((-210, -380, -1), (230, -400, 1)): a = (x + hx_ * k, y + hy_ * k); b = (x + (hx_ + s * o * 120) * k, y - 190 * k); e = (x + (hx_ + s * o * 90 + 10) * k, y - 10 * k); limb(l, a, b, 46 * k, 30 * k, c); limb(l, b, e, 30 * k, 21 * k, c); paws(l, *e, k * .9, c, 50)
    c_head(l, x + 350 * k, y - 600 * k, k * .95, c, mouth, look=1)


@piece_set
def crea():
    cv = plate((60, 66, 72), (44, 48, 54), 19151, lambda s, g: full(s, (60, 66, 72))); p = {}; F = dict(rim_rgb=(232, 234, 238), shadow=(3, 5)); K = .3
    for nm, f in (('st', dict(mouth='o')), ('st1', dict(mouth='sm')), ('st2', dict(mouth='big', arm=1))): L = Layer(19152); c_stand(L, 960, 900, K, **f); p[nm] = (L, F)
    for i in (0, 1): L = Layer(19155 + i); c_four(L, 960, 900, K, i, mouth=('o', 'sm')[i]); p['r%d' % i] = (L, F)
    L = Layer(19157); x, y, k = 960, 900, K      # leaping at the glass: arms wide, seen from the front
    for sd in (-1, 1): limb(L, (x + sd * 70 * k, y - 360 * k), (x + sd * 190 * k, y - 200 * k), 42 * k, 28 * k, dark(CRC, .8)); paws(L, x + sd * 190 * k, y - 200 * k, k * 1.2, dark(CRC, .8), 90 - sd * 40)
    cover(L, [(x - 130 * k, y - 640 * k), (x + 130 * k, y - 640 * k), (x + 86 * k, y - 340 * k), (x - 86 * k, y - 340 * k)], CRC, True)
    for sd in (-1, 1): limb(L, (x + sd * 120 * k, y - 620 * k), (x + sd * 260 * k, y - 760 * k), 40 * k, 28 * k, CRC); limb(L, (x + sd * 260 * k, y - 760 * k), (x + sd * 300 * k, y - 960 * k), 28 * k, 22 * k, CRC); paws(L, x + sd * 300 * k, y - 960 * k, k * 1.3, CRC, -90 + sd * 14)
    c_head(L, x, y - 790 * k, k * 1.1, CRC, 'big'); p['lp'] = (L, F)
    L = Layer(19158)                                       # climbing out: two hands on the lip and a head between them (the lip is at y 700)
    cover(L, [(x - 110 * k, 700 + 260 * k), (x - 120 * k, 700 - 40 * k), (x, 700 - 110 * k), (x + 120 * k, 700 - 40 * k), (x + 110 * k, 700 + 260 * k)], CRC, True); c_head(L, x, 700 - 230 * k, k, CRC, 'o')
    for sd in (-1, 1): limb(L, (x + sd * 110 * k, 700 - 20 * k), (x + sd * 230 * k, 700 - 120 * k), 34 * k, 26 * k, CRC); limb(L, (x + sd * 230 * k, 700 - 120 * k), (x + sd * 210 * k, 700 + 20 * k), 26 * k, 20 * k, CRC); paws(L, x + sd * 210 * k, 700 + 16 * k, k * 1.1, CRC, 90)
    p['cl'] = (L, F)
    L = Layer(19159)                                       # not moving any more: on its side
    cover(L, [(x - 300 * k, y - 40 * k), (x - 220 * k, y - 190 * k), (x + 60 * k, y - 210 * k), (x + 200 * k, y - 120 * k), (x + 180 * k, y - 20 * k)], CRC, True); [limb(L, a, b, 32 * k, 20 * k, CRC) for a, b in (((x - 220 * k, y - 60 * k), (x - 420 * k, y - 20 * k)), ((x - 180 * k, y - 110 * k), (x - 360 * k, y - 110 * k)), ((x + 100 * k, y - 60 * k), (x - 60 * k, y - 10 * k)))]
    hx, hy = x + 300 * k, y - 120 * k; cov_oval(L, hx, hy, 128 * k, 112 * k, CRC); [L.stroke([(hx + q * 44 * k - 22 * k, hy - 20 * k), (hx + q * 44 * k + 22 * k, hy - 14 * k)], 8 * k, dark(CRC, .45), taper=False) for q in (-1, 1)]; cov_oval(L, hx + 6 * k, hy + 50 * k, 22 * k, 12 * k, (40, 24, 28)); p['dd'] = (L, F)
    return cv, p, {}


# ================================================================ the watching room
WIN = (330, 70, 1590, 779)                                   # the glass: the jar room is pasted into this 16:9 hole live
@piece_set
def watch():
    def d(s, g): full(s, (52, 56, 70)); panels(s, -20, 1100, 320, (62, 66, 82), rows=3)
    cv = plate((52, 56, 70), (40, 42, 54), 19201, d); p = {}; x0, y0, x1, y1 = WIN
    L = Layer(19202); c = (92, 98, 110)
    for a in ((-20, -20, x0, 1100), (x1, -20, 1940, 1100), (x0 - 2, -20, x1 + 2, y0), (x0 - 2, y1, x1 + 2, 1100)): rect(L, *a, (58, 62, 78))
    box(L, x0, y0, x1, y1, 30, c); box(L, x0 + 10, y0 + 10, x1 - 10, y1 - 10, 6, dark(c, .6)); [L.oval(x, y, 8, 8, dark(c, .5)) for x in range(x0, x1 + 1, 180) for y in (y0, y1)]; rect(L, 70, 130, 250, 330, (80, 84, 96)); box(L, 70, 130, 250, 330, 6, (50, 52, 62)); [band(L, [(92, y), (228, y)], 6, (44, 46, 56)) for y in range(156, 320, 20)]; rect(L, 60, 400, 260, 620, (226, 218, 198)); [band(L, [(80, y), (240, y)], 5, (150, 142, 130)) for y in range(460, 610, 28)]; rect(L, 60, 400, 260, 436, (176, 50, 44)); p['frame'] = (L, dict(rim_rgb=(150, 156, 170), shadow=(0, 0)))
    L = Layer(19203); w = (88, 78, 76); rect(L, -40, 820, 1960, 860, (116, 104, 100)); rect(L, -40, 858, 1960, 1100, w); [rect(L, x, 890, x + 300, 1070, dark(w, .86)) for x in range(20, 1900, 340)]
    rect(L, 830, 770, 1010, 826, (150, 156, 164)); L.oval(920, 776, 62, 15, (90, 22, 22)); L.fill([(866, 774), (872, 742), (968, 742), (974, 774)], (214, 44, 40), smooth=False); L.oval(920, 742, 48, 12, (240, 80, 70))
    rect(L, 1410, 752, 1690, 826, (62, 64, 74)); [(L.oval(x, 742, 58, 15, (150, 130, 110)), L.oval(x, 742, 17, 5, (230, 226, 214))) for x in (1480, 1620)]; [L.oval(x, 796, 9, 9, (220, 190, 90)) for x in (1440, 1470)]; rect(L, 1530, 780, 1660, 812, (24, 26, 32)); p['desk'] = (L, FIG)
    L = Layer(19204); band(L, [(1180, 822), (1180, 700)], 10, (120, 126, 134)); L.oval(1180, 822, 44, 11, (80, 84, 92)); L.oval(1180, 680, 26, 38, (54, 56, 64)); [band(L, [(1158, y), (1202, y)], 3, (120, 126, 134)) for y in (664, 680, 696)]; p['mic'] = (L, FIG)
    L = Layer(19205); cup_at(L, 700, 786, .72); p['cup'] = (L, FIG)
    L = Layer(19206); L.fill([(380, 1100), (366, 620), (390, 560), (610, 560), (634, 620), (620, 1100)], (120, 62, 52)); [band(L, [(400, y), (600, y)], 4, (90, 44, 38)) for y in (640, 720)]; p['chair'] = (L, FIG)
    B = dict(rim=(238, 230, 214), feet=False); H_ = (500, 560, .56)
    for i, (nm, kw) in enumerate((('g_cup', dict(face='normal', look=(1, 0), sh_r=-20, el_r=120, cup='r')), ('g_press', dict(face='normal', look=(1, .6), sh_r=-20, el_r=120, cup='r', sh_l=52, el_l=26, hand_l='open')), ('g_tired', dict(face='tired', look=(1, 0), sh_r=-20, el_r=120, cup='r')), ('g_fear', dict(face='afraid', sh_l=-10, el_l=60)))): p[nm] = man(*H_, 19210, GUARD, after=capg, **kw, **B)
    for i, (nm, kw) in enumerate((('n_up', dict(face='tired', look=(1, -.3), sh_r=-20, el_r=120, cup='r')), ('n_lad', dict(face='smile', look=(1, 0), sh_l=40, el_l=40, hand_l='open')))): p[nm] = man(*H_, 19215, NEWG, after=capg, **kw, **B)
    for nm, kw in (('b_cup', dict(face='normal', look=(1, 0), sh_r=-20, el_r=120, cup='r')), ('b_say', dict(face='smile', look=(1, 0), sh_l=36, el_l=112, hand_l='open')), ('b_off', dict(face='stern', look=(1, 0), sh_l=50, el_l=70, hand_l='open')), ('b_white', dict(face='afraid', skin=(232, 218, 206), sh_l=14, el_l=40)), ('b_laugh', dict(face='grin', head=-7, sh_r=-30, el_r=150, hand_r='open', sh_l=40, el_l=130, hand_l='open')), ('b_cry', dict(face='sleep', head=8, sh_r=-24, el_r=150, hand_r='open')), ('b_wait', dict(face='afraid', sh_r=-30, el_r=-20, sh_l=30, el_l=20))): p[nm] = man(*H_, 19220, BOYD, after=boyd, **kw, **B)
    I_ = (1330, 575, .54)
    for nm, kw in (('i_arr', dict(face='smile', look=(-1, 0), on=False, sh_r=-40, el_r=-95, hand_r='open')), ('i_mic', dict(face='normal', look=(-1, .5), sh_r=-80, el_r=115, hand_r='grip')), ('i_hear', dict(face='normal', look=(-.3, .2), sh_l=30, el_l=150, hand_l='open')), ('i_wide', dict(face='afraid', sh_l=30, el_l=150, hand_l='open', sh_r=-30, el_r=-150, hand_r='open')), ('i_off', dict(face='afraid', on=False, sh_l=20, el_l=30)), ('i_look', dict(face='tired', look=(.6, 1), on=False, sh_r=-20, el_r=130, hand_r='fist')), ('i_turn', dict(face='normal', look=(-1, 0), on=False, head=-5, sh_r=-40, el_r=-50, hand_r='open')), ('i_shout', dict(face='afraid', look=(-1, 0), on=False, sh_r=-95, el_r=130, hand_r='fist')), ('i_back', dict(back=True, on=False)), ('i_sw', dict(face='afraid', on=False, sh_l=80, el_l=-4, hand_l='point'))): p[nm] = man(*I_, 19230, IRIS, after=iris, **kw, **B)
    return cv, p, {}


# ================================================================ the top of the ladder, the mouth from above
@piece_set
def rim():
    def d(s, g): concrete(s, g, 1120, (70, 78, 92))
    cv = plate((70, 78, 92), (48, 54, 66), 19251, d); p = {}; cx, yb, H, W = 1180, 1750, 1180, 800
    L = Layer(19252); jar_back(L, cx, yb, H, W); p['jback'] = (L, NONE); L = Layer(19253); jar_front(L, cx, yb, H, W); p['jar'] = (L, dict(rim_rgb=(244, 226, 200), shadow=(0, 6)))
    L = Layer(19254); [band(L, [(a, 1100), (b, 430)], 26, (196, 170, 110)) for a, b in ((190, 300), (440, 510))]; [band(L, [(290 - i * 24, 500 + i * 130), (500 - i * 14, 500 + i * 130)], 20, (176, 148, 92)) for i in range(5)]; p['ladder'] = (L, FIG)
    B = dict(rim=(238, 232, 216), feet=False); q = (470, 480, .62)
    p['b_in'] = man(*q, 19255, BOYD, after=boyd, face='normal', look=(1, 1), head=14, sh_l=68, el_l=4, hand_l='grip', torch='l', ta=62, sh_r=-16, el_r=30, hand_r='grip', **B); p['b_smile'] = man(*q, 19256, BOYD, after=boyd, face='smile', look=(1, .8), head=10, sh_l=68, el_l=4, hand_l='grip', torch='l', ta=62, sh_r=-16, el_r=30, hand_r='grip', **B); p['b_back'] = man(*q, 19257, BOYD, after=boyd, face='smile', look=(1, -.1), sh_l=50, el_l=30, hand_l='open', sh_r=-16, el_r=30, hand_r='grip', **B)
    L = Layer(19258); band(L, [(905, 540), (1015, 540)], 32, (52, 54, 60)); band(L, [(1005, 540), (1040, 540)], 48, (255, 236, 180)); p['torch'] = (L, FIG)
    return cv, p, {}


@piece_set
def top():
    def d(s, g):
        full(s, (58, 64, 72)); [band(s, [(x, -20), (x, 1100)], 9, (86, 94, 102)) for x in range(0, 1940, 54)]; [band(s, [(-20, y), (1940, y)], 7, (78, 86, 94)) for y in range(20, 1100, 108)]
        cov_oval(s, 972, 556, 506, 506, (26, 28, 34)); cov_oval(s, 960, 540, 490, 490, TERD); cov_oval(s, 960, 540, 470, 470, TER); cov_oval(s, 960, 540, 404, 404, BLK_); cov_oval(s, 960, 540, 392, 392, TERL); cov_oval(s, 960, 540, 370, 370, (40, 26, 24)); cov_oval(s, 960, 540, 352, 352, (9, 8, 11))
        for i in range(44): a = i * 2 * math.pi / 44; s.fill([(960 + math.cos(a - .05) * 412, 540 + math.sin(a - .05) * 412), (960 + math.cos(a + .05) * 412, 540 + math.sin(a + .05) * 412), (960 + math.cos(a) * 460, 540 + math.sin(a) * 460)], BLK_, smooth=False)
    cv = plate((58, 64, 72), (48, 52, 60), 19271, d); p = {}
    L = Layer(19272)
    for i, a in enumerate(np.linspace(.3, 6.2, 9)): x, y = 960 + math.cos(a) * 352, 540 + math.sin(a) * 352; limb(L, (960 + math.cos(a) * 190, 540 + math.sin(a) * 190), (x, y), 34, 24, CRC); paws(L, x, y, .95, CRC, math.degrees(a))
    p['hands'] = (L, FIG)
    return cv, p, {}


# ================================================================ close things
@piece_set
def button():
    def d(s, g): full(s, (110, 100, 98)); rect(s, -20, -20, 1940, 330, (52, 56, 70)); rect(s, -20, 322, 1940, 346, (134, 122, 118)); rect(s, 560, 420, 1360, 960, (150, 156, 164)); box(s, 560, 420, 1360, 960, 10, (100, 106, 114)); [s.oval(x, y, 16, 16, (96, 102, 110)) for x in (610, 1310) for y in (470, 910)]; rect(s, 760, 440, 1160, 500, (240, 196, 60)); s.oval(960, 740, 262, 150, (70, 74, 82)); s.oval(960, 740, 230, 128, (110, 22, 22))
    cv = plate((110, 100, 98), (86, 78, 78), 19301, d); p = {}
    L = Layer(19302); rect(L, 752, 620, 1168, 730, (176, 30, 30)); L.oval(960, 730, 208, 110, (176, 30, 30)); L.oval(960, 620, 208, 110, (232, 54, 48)); L.oval(900, 590, 90, 34, (250, 130, 116)); p['but'] = (L, FIG)
    for nm, sl, sk in (('hand', GUARD['shirt'], GUARD['skin']), ('handb', BOYD['shirt'], BOYD['skin'])): L = Layer(19303); limb(L, (1640, -80), (1120, 420), 130, 90, sl); hand(L, (1120, 420), 44, 'open', 5.0, sk, side=1, nails=True); p[nm] = (L, FIG)
    L = Layer(19305); cup_at(L, 330, 560, 2.6); p['cup'] = (L, FIG)
    L = Layer(19306); rect(L, 1400, 480, 1560, 760, (58, 60, 68)); box(L, 1400, 480, 1560, 760, 8, (34, 36, 42)); p['swb'] = (L, FIG)
    return cv, p, {}


@piece_set
def clockw(): return plate((104, 114, 124), (78, 86, 96), 19321, lambda s, g: concrete(s, g, 1120)), dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def pen():
    def d(s, g): full(s, (96, 100, 104)); panels(s, -20, 700, 320, (106, 110, 114), rows=2); s.fill([(-20, 700), (1940, 700), (1940, 1100), (-20, 1100)], (124, 122, 116)); [s.oval(g.uniform(300, 1620), g.uniform(740, 1040), g.uniform(20, 70), 4, (196, 176, 110)) for _ in range(60)]
    cv = plate((96, 100, 104), (104, 102, 98), 19351, d); p = {}
    L = Layer(19352); [band(L, [(x, 60), (x, 960)], 9, (70, 76, 84)) for x in range(260, 1700, 72)]; [band(L, [(240, y), (1680, y)], 15, (70, 76, 84)) for y in (70, 300, 950)]; p['bars'] = (L, FIG)
    L = Layer(19353); L.oval(620, 880, 92, 26, (196, 90, 70)); L.oval(620, 872, 78, 18, (130, 180, 206)); L.fill([(530, 882), (710, 882), (680, 926), (560, 926)], (170, 70, 54)); p['bowl'] = (L, FIG)
    for i, (x, y, c) in enumerate(((1060, 900, (238, 232, 220)), (1250, 930, (176, 106, 60)), (1420, 890, (232, 214, 180)))):
        for st in (0, 1):
            L = Layer(19354 + i); yy = y - 8 * st; [band(L, [(x + q, yy - 30), (x + q + 4, y + 2)], 6, (226, 160, 50)) for q in (-14, 16)]; L.fill([(x - 74, yy - 96), (x - 40, yy - 70), (x + 10, yy - 92), (x + 34, yy - 140), (x + 62, yy - 130), (x + 64, yy - 60), (x + 30, yy - 20), (x - 30, yy - 20), (x - 66, yy - 50)], c); L.oval(x + 46, yy - 150, 27, 28, c); [L.oval(x + 34 + q * 13, yy - 180, 10, 11, (206, 50, 44)) for q in range(3)]; L.fill([(x + 70, yy - 156), (x + 94, yy - 146), (x + 70, yy - 138)], (232, 170, 50), smooth=False); L.oval(x + 52, yy - 154, 10, 11, (250, 250, 244)); L.oval(x + 50 - 5 * (1 - 2 * st) * 0 - 4, yy - 153, 4, 5, (20, 16, 16)); L.fill([(x - 34, yy - 74), (x + 14, yy - 74), (x - 8, yy - 40)], dark(c, .84)); band(L, [(x + 38, yy - 172), (x + 62, yy - 166 - 4 * st)], 4, dark(c, .5)); p['ch%d%d' % (i, st)] = (L, FIG)
    L = Layer(19360); rect(L, 1700, 860, 1880, 980, (62, 64, 74)); [(L.oval(x, 900, 34, 34, (150, 130, 110)), L.oval(x, 900, 10, 10, (230, 226, 214))) for x in (1746, 1832)]; band(L, [(1700, 960), (1560, 900)], 6, (40, 40, 44)); L.oval(1550, 894, 17, 15, (40, 40, 44)); p['rec'] = (L, FIG)
    return cv, p, {}


@piece_set
def tape():
    """the recorder from above; the reels turn live"""
    def d(s, g): full(s, (88, 74, 66)); [band(s, [(-20, y), (1940, y + 8)], 4, (74, 62, 56)) for y in range(30, 1100, 90)]
    cv = plate((88, 74, 66), (64, 54, 50), 19381, d); p = {}
    L = Layer(19382); rect(L, 330, 100, 1590, 980, (74, 78, 90)); box(L, 350, 120, 1570, 960, 7, (48, 52, 62)); rect(L, 800, 560, 1120, 690, (40, 42, 50)); [rect(L, 620 + q * 140, 780, 740 + q * 140, 880, c) for q, c in enumerate(((210, 204, 190), (210, 204, 190), (200, 52, 46), (210, 204, 190), (210, 204, 190)))]; L.stroke([(470, 590), (800, 640), (1120, 640), (1450, 590)], 9, (70, 44, 34), taper=False); p['box'] = (L, FIG)
    L = Layer(19383); L.oval(960, 540, 210, 210, (196, 178, 150)); L.oval(960, 540, 196, 196, (96, 62, 46)); L.oval(960, 540, 96, 96, (224, 218, 204)); [L.oval(960 + math.cos(a) * 58, 540 + math.sin(a) * 58, 23, 23, (70, 50, 42)) for a in (0, 2.094, 4.189)]; L.oval(960, 540, 17, 17, (60, 60, 66)); p['reel'] = (L, FIG)
    return cv, p, {}


@piece_set
def shelf():
    def d(s, g):
        full(s, (58, 48, 44)); cs = [(190, 176, 148), (150, 92, 70), (92, 112, 126), (160, 148, 110), (120, 126, 96)]
        for r_ in range(4):
            y = 70 + r_ * 258; rect(s, -20, y + 210, 1940, y + 240, (120, 84, 56)); x = -10
            while x < 1930: w = g.uniform(30, 52); h = g.uniform(168, 204); c = cs[g.integers(5)]; rect(s, x, y + 210 - h, x + w - 4, y + 210, c); rect(s, x + 6, y + 232 - h, x + w - 10, y + 276 - h, dark(c, 1.25) if max(c) < 200 else (236, 230, 214)); x += w
    cv = plate((58, 48, 44), (44, 36, 34), 19401, d); p = {}
    L = Layer(19402); rect(L, 720, 330, 1200, 770, (170, 150, 112)); box(L, 720, 330, 1200, 770, 8, (120, 100, 72)); rect(L, 770, 380, 1150, 510, (240, 234, 216)); [L.oval(x, y, 60, 14, (196, 188, 172)) for x, y in ((800, 350), (1100, 740), (900, 720))]; hand(L, (1200, 800), 150, 'grip', 4.0, IRIS['skin'], side=-1, nails=True); limb(L, (1560, 1180), (1230, 830), 110, 72, IRIS['shirt'])
    p['old'] = (L, FIG, lambda im, off: (text_on(im, off, 960, 420, 'WEEK 1', FI, 62, (40, 36, 34)), text_on(im, off, 960, 480, '11 YEARS AGO', FCB, 30, (120, 60, 50)), text_on(im, off, 960, 620, 'BOYD', FH, 74, (70, 50, 40), rot=-3)))
    return cv, p, {}


# ================================================================ old Greece
@piece_set
def vase():
    """black figures on orange clay: Pandora and the jar"""
    def d(s, g):
        full(s, (210, 122, 70)); [s.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(60, 220), g.uniform(20, 60), mix((210, 122, 70), (190, 100, 56), g.random() * .6)) for _ in range(30)]; rect(s, -20, -20, 1940, 60, BLK_); rect(s, -20, 1000, 1940, 1100, BLK_); meander(s, -10, 1940, 150, 62, w=9); rect(s, -20, 166, 1940, 176, BLK_); rect(s, -20, 890, 1940, 902, BLK_); [s.stroke([(x, 986), (x + 44, 920), (x + 88, 986)], 9, BLK_, taper=False) for x in range(-20, 1940, 88)]
    cv = plate((210, 122, 70), (184, 98, 54), 19421, d); p = {}; c = BLK_; inc = (232, 156, 104)
    def lady(L, up):
        x = 640; L.fill([(x - 60, 420), (x + 50, 410), (x + 70, 560), (x + 130, 888), (x - 140, 888), (x - 76, 570)], c); L.oval(x + 6, 344, 50, 58, c); L.oval(x - 50, 340, 42, 38, c); L.fill([(x + 48, 330), (x + 74, 352), (x + 50, 362)], c, smooth=False); rect(L, x - 20, 386, x + 20, 430, c)
        for q in (-90, -50, -10, 30, 70): L.stroke([(x + q * .5, 600), (x + q, 870)], 4, inc, taper=False)
        L.stroke([(x - 66, 570), (x + 66, 560)], 7, inc, taper=False); L.stroke([(x - 46, 306), (x + 44, 300)], 7, (150, 44, 36), taper=False); L.oval(x + 26, 340, 9, 6, inc); hx, hy = (1010, 300) if up else (1000, 452); [limb(L, (x + 30, 440 + q * 26), (hx - 60, hy + 30 + q * 20), 24, 15, c) for q in (0, 1)]
    def lid(L, x, y, r=0): L.fill([(x - 150, y), (x + 150, y), (x + 96, y - 44), (x - 96, y - 44)], c, smooth=False); L.oval(x, y - 58, 22, 20, c); L.stroke([(x - 130, y - 14), (x + 130, y - 14)], 5, inc, taper=False)
    L = Layer(19422); L.fill([(1100 - 160, 480), (1100 + 160, 480), (1100 + 140, 530), (1100 + 210, 640), (1100 + 190, 760), (1100 + 90, 888), (1100 - 90, 888), (1100 - 190, 760), (1100 - 210, 640), (1100 - 140, 530)], c); [L.stroke([(1100 - w, y), (1100 + w, y)], 6, inc, taper=False) for w, y in ((140, 540), (196, 620), (200, 650), (178, 760))]; [greekman(L, 1100 + q * 76, 742, .78, q % 2, inc) for q in (-2, -1, 0, 1, 2)]; p['jar'] = (L, FIG)
    L = Layer(19423); lady(L, False); lid(L, 1100, 484); p['shut'] = (L, FIG); L = Layer(19424); lady(L, True); lid(L, 1100, 330); p['open'] = (L, FIG)
    return cv, p, {}


@piece_set
def agora():
    def d(s, g):
        full(s, (28, 34, 62)); [s.oval(g.uniform(0, 1920), g.uniform(0, 420), 2.2, 2.2, (214, 218, 232)) for _ in range(120)]; s.oval(1560, 170, 76, 76, (238, 232, 206)); s.fill([(-20, 560), (500, 430), (900, 520), (1300, 400), (1940, 540), (1940, 700), (-20, 700)], (40, 46, 76))
        rect(s, 860, 360, 1180, 384, (90, 94, 120)); s.fill([(850, 362), (1020, 300), (1190, 362)], (84, 88, 114), smooth=False); [rect(s, x, 384, x + 22, 470, (96, 100, 126)) for x in range(876, 1170, 46)]
        for x0, y0, x1, c in ((-20, 300, 330, (128, 124, 138)), (330, 420, 560, (108, 104, 122)), (1420, 360, 1690, (118, 112, 128)), (1690, 260, 1940, (134, 128, 140))): rect(s, x0, y0, x1, 840, c); rect(s, x0 - 10, y0 - 16, x1 + 10, y0 + 8, (122, 66, 54)); w = (x1 - x0); rect(s, x0 + w * .55, 620, x0 + w * .8, 840, (58, 44, 44)); rect(s, x0 + w * .2, y0 + 80, x0 + w * .36, y0 + 150, (230, 170, 90) if x0 in (330, 1690) else (44, 42, 58))
        s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (74, 72, 90)); [s.oval(g.uniform(0, 1920), g.uniform(840, 1080), g.uniform(30, 90), g.uniform(8, 20), dark((96, 94, 112), g.uniform(.85, 1.1))) for _ in range(70)]
    cv = plate((28, 34, 62), (60, 58, 74), 19441, d); p = {}
    L = Layer(19442); jar_back(L, 1060, 960, 560, 316); p['jback'] = (L, NONE); L = Layer(19443); jar_front(L, 1060, 960, 560, 316); p['jar'] = (L, dict(rim_rgb=(240, 214, 180), shadow=(6, 8)))
    def sandal(l, m):
        k = m.k; x, y = m.x, m.y; cover(l, [(x - 128 * k, y + 500 * k), (x + 128 * k, y + 500 * k), (x + 150 * k, y + 800 * k), (x - 150 * k, y + 800 * k)], m.p['shirt']); [l.stroke([(x + q * k, y + 560 * k), (x + q * 1.1 * k, y + 790 * k)], 4 * k, m.p['shirt_d'], taper=False) for q in (-70, 0, 70)]; J = m.J()
        for sd in 'rl': a = J['an_' + sd]; [band(l, [(a[0] - 40 * k, a[1] - q * k), (a[0] + 40 * k, a[1] - (q + 24) * k)], 9 * k, (120, 78, 46)) for q in (20, 60, 100)]
        if m.p.get('lamp'): w = J['wr_l']; cover(l, [(w[0] - 50 * k, w[1] - 10 * k), (w[0] + 70 * k, w[1] - 26 * k), (w[0] + 36 * k, w[1] + 30 * k), (w[0] - 36 * k, w[1] + 30 * k)], TERD, True); cover(l, [(w[0] + 56 * k, w[1] - 30 * k), (w[0] + 66 * k, w[1] - 92 * k), (w[0] + 84 * k, w[1] - 34 * k)], (255, 214, 120), True)
    B = dict(rim=(238, 226, 200)); p['m_walk'] = man(520, 990, .34, 19444, GREEK, after=sandal, face='normal', look=(1, 0), sh_l=40, el_l=60, hand_l='open', lamp=1, hip_r=-14, hip_l=14, **B); p['m_in'] = man(690, 930, .36, 19445, GREEK, after=sandal, face='normal', look=(1, 1), head=16, sh_l=78, el_l=16, hand_l='open', lamp=1, sh_r=-20, **B)
    L = Layer(19446); rect(L, 560, 900, 800, 990, (120, 90, 62)); box(L, 560, 900, 800, 990, 7, (90, 64, 44)); p['crate'] = (L, FIG)
    L = Layer(19447); w = (600, 960); [band(L, [(x + q * 9 - 30, 946 - q * 2), (x + q * 9 + 24, 950 - q * 2)], 11, (150, 100, 60)) for x in (560, 690) for q in range(1)]; [L.stroke([(x - 30, 940), (x, 918), (x + 24, 944)], 6, (120, 78, 46), taper=False) for x in (560, 690)]; p['sandals'] = (L, FIG)
    return cv, p, {}


@piece_set
def band_():
    """the painted side of the jar, very close: a line of little men, one empty place"""
    def d(s, g):
        full(s, TER); [s.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(60, 260), g.uniform(20, 50), mix(TER, TERL, g.random() * .35)) for _ in range(34)]; rect(s, -20, -20, 1940, 40, BLK_); meander(s, -60, 1960, 190, 110, w=14); rect(s, -20, 214, 1940, 230, BLK_); rect(s, -20, 246, 1940, 254, BLK_); rect(s, -20, 900, 1940, 920, BLK_); rect(s, -20, 1000, 1940, 1100, BLK_); [s.stroke([(x, 1000), (x + 60, 936), (x + 120, 1000)], 12, BLK_, taper=False) for x in range(-20, 1940, 120)]
        [greekman(s, x, 898, 5.2, i % 2, kind=k_) for i, (x, k_) in enumerate(((140, 'run'), (520, 'spear'), (1390, 'run'), (1760, 'run')))]; [s.stroke([(x, y), (x + 20, y + 40), (x + 8, y + 90)], 3, TERD) for x, y in ((820, 300), (1200, 640), (360, 300), (1600, 700))]
    cv = plate(TER, TERD, 19461, d); p = {}; L = Layer(19462); greekman(L, 950, 898, 5.2, 0, kind='cup'); p['boyd'] = (L, NONE)
    return cv, p, {}


# ================================================================ behind the glass
@piece_set
def glass():
    """they fill the window to the top, every mouth the same"""
    cv = plate((20, 22, 28), (14, 14, 20), 19481, lambda s, g: full(s, (20, 22, 28))); p = {}; S = [(r_, x) for r_ in range(5) for x in range(-1, 12)]
    for v in (0, 1, 2, 3, 4):                                               # 0-2: every face with the moustache; 3-4: plain faces
        L = Layer(19482)
        for r_, n, k, y, c in ((0, 15, .30, 560, .42), (1, 12, .38, 720, .55), (2, 10, .48, 900, .72), (3, 8, .60, 1120, .88), (4, 6, .78, 1420, 1.02)):
            for i in range(n):
                g = R(19482 + r_ * 40 + i); x = (i + .5 + (.25 if r_ % 2 else -.2)) * 1920 / n + g.uniform(-16, 16); m = ('o', 'sm', 'big')[(i * 2 + r_ + v) % 3]; c_stand(L, x, y + g.uniform(-26, 26), k * g.uniform(.93, 1.06), dark(CRC, c), m, stach=r_ > 1 and v < 3, look=(960 - x) / 1000)
        p['mob%d' % v] = (L, FIG)
    return cv, p, {}


@piece_set
def facec():
    cv = plate((26, 28, 36), (18, 18, 24), 19501, lambda s, g: full(s, (26, 28, 36))); p = {}
    for i, (nm, kw) in enumerate((('f0', dict(mouth='o')), ('f1', dict(mouth='sm')), ('f2', dict(mouth='big')), ('m0', dict(mouth='o', stach=True)), ('m1', dict(mouth='sm', stach=True)), ('m2', dict(mouth='big', stach=True)))): L = Layer(19502 + i); cover(L, [(560, 1100), (640, 880), (880, 800), (1060, 800), (1290, 880), (1370, 1100)], dark(CRC, .9), True); c_head(L, 960, 500, 2.5, CRC, **kw); p[nm] = (L, FIG)
    return cv, p, {}


@piece_set
def close():
    def d(s, g): full(s, (84, 90, 108)); [s.oval(960, 520, r_, r_ * .7, dark((104, 110, 128), 1 + (900 - r_) / 5200)) for r_ in (1100, 860, 620)]
    cv = plate((84, 90, 108), (58, 62, 78), 19521, d, wash=.05); p = {}
    def f(nm, dress, after, **kw): p[nm] = man(960, 760, 1.42, 19522, dress, after=after, feet=False, rim=(230, 224, 210), **kw)
    f('g_norm', GUARD, capg, face='normal', look=(0, .2)); f('g_tired', GUARD, capg, face='tired', look=(1, .2)); f('n_tired', NEWG, capg, face='tired', look=(.6, -.4)); f('n_smile', NEWG, capg, face='smile', look=(.4, -.6))
    for nm, kw in (('b_norm', dict(face='normal', look=(.4, .2))), ('b_smile', dict(face='smile', look=(0, .5))), ('b_white', dict(face='afraid', skin=(232, 218, 206))), ('b_laugh', dict(face='grin')), ('b_cry', dict(face='sleep', head=4)), ('b_down', dict(face='normal', look=(0, 1))), ('b_wait', dict(face='afraid'))): f(nm, BOYD, boyd, **kw)
    I_ = dict(IRIS, tails=False)
    for nm, kw in (('i_norm', dict(face='normal', look=(-.3, .3))), ('i_listen', dict(face='normal', look=(0, 1))), ('i_smile', dict(face='smile', look=(-.8, 0), on=False)), ('i_fear', dict(face='afraid', on=False)), ('i_fearon', dict(face='afraid')), ('i_down', dict(face='tired', look=(.2, 1), on=False)), ('i_up', dict(face='up', look=(0, -1), on=False)), ('i_side', dict(face='tired', look=(-1, 0), on=False)), ('i_shut', dict(face='sleep', on=False))): f(nm, I_, iris, **kw)
    L = Layer(19540); [L.fill([(x, 560), (x + 15, 610), (x + 2, 628), (x - 12, 612)], (170, 208, 236)) for x in (884, 1030)]; p['tear'] = (L, NONE)
    return cv, p, {}


@piece_set
def plan(): cv, p, m = S17.SETS['plan'](); return cv, p, {}


@piece_set
def gym():
    """grey paper for simple pictures: a parrot, a box crossed out, a wheel of heat"""
    cv = plate((222, 212, 190), (198, 186, 162), 19551, lambda s, g: full(s, (222, 212, 190))); p = {}
    L = Layer(19552); band(L, [(700, 830), (1240, 830)], 22, (130, 92, 60)); L.fill([(880, 830), (850, 560), (900, 400), (1000, 360), (1080, 420), (1090, 600), (1020, 830)], (60, 160, 96)); L.fill([(900, 780), (880, 590), (980, 540), (1010, 700), (950, 1000)], (40, 110, 160)); L.oval(980, 370, 98, 92, (60, 160, 96)); L.fill([(1052, 320), (1130, 370), (1100, 440), (1050, 410)], (236, 190, 70)); L.oval(1010, 350, 26, 26, (250, 250, 244)); L.oval(1018, 352, 11, 11, (20, 18, 20)); L.fill([(900, 300), (930, 230), (970, 290), (1000, 220), (1010, 292)], (214, 60, 50)); p['parrot'] = (L, FIG)
    L = Layer(19553); L.fill([(1060, 404), (1126, 396), (1092, 470)], (200, 150, 50)); p['beak'] = (L, FIG)
    L = Layer(19554); rect(L, 660, 420, 1260, 800, (170, 120, 76)); box(L, 660, 420, 1260, 800, 14, (116, 78, 48)); L.fill([(640, 420), (700, 320), (1220, 320), (1280, 420)], (186, 134, 86), smooth=False); rect(L, 920, 390, 1000, 500, (220, 180, 80)); p['box'] = (L, FIG)
    return cv, p, {}


# ================================================================ file
@piece_set
def file():
    cv = S1.file()[0]; p = {}; ink = (40, 36, 34)
    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER): c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    def page(nm, seed, head, sub, lines, size=30, step=54, y=390, font=FCB, rgb=PAPER):
        L = sheet(seed, rgb=rgb); p[nm] = (L, CK, lambda im, off: ([text_on(im, off, 960, 210, head, FI, 70, ink)] if head else [], [text_on(im, off, 960, 290, sub, FCB, 30, (96, 90, 82))] if sub else [], [tl(im, off, 580, y + i * step, s, font, size, ink) for i, s in enumerate(lines)]))
    page('order', 19601, 'SCP-019', 'STANDING ORDER', ['If a way to break the', 'jar is ever found:', '', 'DESTROY IT.'], 48, 82, 420)
    page('faster', 19602, 'SCP-019', 'MAKES THEM COME FASTER', ['1. Threats', '2. Moving it', '3. Heat', '4. Cold'], 52, 100, 430)
    page('flood', 19603, 'SCP-019', 'IF AN OBJECT IS DROPPED INSIDE', ['', 'Flood.'], 76, 110, 440)
    page('sound', 19604, 'SCP-019', 'SPECIMEN, DAY 1', ['Quiet.', 'Garbled.', 'Never stops.', '', 'Like Ancient Greek.'], 50, 86, 420)
    page('dead', 19605, 'SCP-019', 'SPECIMEN, DAY 2', ['', 'Dead.'], 76, 110, 440)
    page('note', 19606, None, "DOCTOR'S NOTE", ['They were never', 'intended to live', 'for long out here.'], 58, 120, 470, FCB, (238, 232, 212))
    page('last', 19607, 'SCP-019', 'LATEST NOTES', ['Cameras missed one.', 'Nearly all of them', 'walk out of the fire.', '', 'Proposed: acid bath.', '', '- END OF FILE -'], 44, 76, 400)
    page('blank', 19608, 'SCP-019', None, []); page('ours', 19609, 'SCP-019', None, []); page('exam', 19610, None, None, [])
    def st(nm, lines, w, h_, rot=0, seed=0, xy=(960, 540)): s_ = stamp(lines, w, h_, RED, rot, seed); p[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-019', 'THE MONSTER POT'], 1300, 400, rot=4, seed=81); st('st_ours', ['OUR STORY'], 760, 200, rot=-6, seed=82, xy=(960, 600)); st('st_no', ['NOBODY HAS'], 720, 190, rot=-7, seed=83, xy=(1020, 820))
    return cv, p, {}


if __name__ == '__main__':
    for n in sys.argv[1:] or list(SETS):
        print(n, flush=True); r = SETS[n](); S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
