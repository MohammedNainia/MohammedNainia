"""Cut-out sets for SCP-018 SUPER BALL (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-17.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a red rubber ball that comes back twice as high every time. Our story: the hangar, the workshop, the closed door.
  shop    Hale's workshop at night: the bench, the boot, the phone, the ball on the edge
  ware    the warehouse, floor to roof;  toys  the open box;  roofs  the sky over the city;  street;  alley;  brick
  citymap the folded map;  lake, under   the lake from the side and from below
  claw    the steel claw close;  tank  the pool of goo;  sdoor2  a steel door slamming;  jungle, sky  the armoured agent
  hangar  the airship hangar;  bunk  behind the sandbags;  screen  her screen;  office;  note  the notebook
  corr    the corridor, the door and the hangar's mouth;  store  the room full of sandbags;  shopw  what is left
  close   the faces;  plan  the blue drawing;  file  every sheet and stamp
The ball, its red line, dents, sand, water, numbers and light are drawn live in anim.py. Shots: ../shotlist.txt"""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S17 = _load('sets017', os.path.join(HOR, 'scp017_long', 'art', 'sets.py'))
for _n in ('S1', 'S8', 'S15', 'S16', 'Layer', 'background', 'put', 'R', 'SS', 'Man', 'P2', 'man', 'group', 'cover', 'cov_oval', 'plate', 'panels', 'steel_door', 'fade_ink', 'hand', 'limb', 'add', 'rot', 'lamp_art', 'snow',
           'text_on', 'stamp', 'at', 'FI', 'FC', 'FCB', 'FH', 'FTB', 'PAPER', 'RED', 'rect', 'box', 'ell', 'full', 'mix', 'tl', 'NONE', 'CK', 'SCALE_C', 'head_of', 'INKC', 'dark', 'band', 'pipe', 'FIG'): globals()[_n] = getattr(S17, _n)
ROOT = os.path.join(HERE, 'out', 'sprites'); S8.ROOT = ROOT
SETS = {}
def piece_set(fn): SETS[fn.__name__] = fn; return fn


BALL = (214, 40, 38)
HALE = dict(shirt=(232, 234, 232), shirt_d=(190, 196, 198), pants=(92, 86, 80), pants_d=(68, 62, 58), boots=(58, 42, 34), hair='short', hair_c=(188, 184, 178), skin=(226, 186, 162))
NADIA = dict(shirt=(70, 136, 92), shirt_d=(48, 102, 68), pants=(58, 62, 84), pants_d=(42, 46, 64), boots=(88, 58, 42), hair='long', hair_c=(38, 28, 30), skin=(208, 164, 132), collar=False)
OWEN = dict(shirt=(52, 74, 116), shirt_d=(36, 52, 86), pants=(44, 50, 66), pants_d=(32, 36, 48), boots=(24, 22, 22), hair='short', hair_c=(170, 104, 54), skin=(234, 196, 172))
CREW = [dict(shirt=(74, 104, 146), shirt_d=(52, 76, 110), pants=(74, 104, 146), pants_d=(52, 76, 110), boots=(60, 44, 34), hair='short', hair_c=h, skin=s) for h, s in (((70, 44, 28), (220, 180, 152)), ((28, 22, 20), (150, 106, 78)), ((196, 160, 96), (232, 194, 168)))]
AGENT = dict(shirt=(74, 88, 72), shirt_d=(50, 60, 50), pants=(66, 78, 66), pants_d=(46, 56, 48), boots=(40, 42, 44), hair='bald', skin=(60, 70, 60))
DIVER = dict(shirt=(226, 142, 48), shirt_d=(168, 98, 30), pants=(214, 132, 44), pants_d=(158, 92, 28), boots=(60, 56, 52), hair='bald', skin=(80, 70, 60))
FOLK = [dict(shirt=(156, 78, 70), shirt_d=(116, 54, 50), pants=(70, 74, 92), pants_d=(50, 54, 70), boots=(40, 32, 28), hair='short', hair_c=(54, 38, 30)), dict(shirt=(196, 164, 92), shirt_d=(150, 122, 62), pants=(80, 70, 84), pants_d=(60, 52, 64), boots=(60, 40, 40), hair='long', hair_c=(120, 70, 40), skin=(230, 194, 170))]


def coat(l, m):
    """Hale's lab coat to the knees, a pencil behind the ear"""
    k = m.k; x, y = m.x, m.y; c = m.p['shirt']
    if m.p.get('tails', True): cover(l, [(x - 112 * k, y + 540 * k), (x - 8 * k, y + 540 * k), (x - 14 * k, y + 850 * k), (x - 158 * k, y + 838 * k)], c); cover(l, [(x + 112 * k, y + 540 * k), (x + 8 * k, y + 540 * k), (x + 14 * k, y + 850 * k), (x + 158 * k, y + 838 * k)], dark(c, .93))
    if not m.p['back']: l.stroke([(x, y + 60 * k), (x, y + 850 * k)], 3 * k + .5, (150, 156, 160)); hx, hy = head_of(m); band(l, [(hx + 88 * k, hy - 66 * k), (hx + 128 * k, hy + 30 * k)], 11 * k + .6, (236, 186, 50))


def phones(l, m):
    """Nadia: a short dark bob, and headphones round her neck"""
    hx, hy = head_of(m); k = m.k; c = m.p['hair_c']
    if m.p['back']: cover(l, [(hx - 118 * k, hy - 40 * k), (hx - 70 * k, hy - 142 * k), (hx + 70 * k, hy - 142 * k), (hx + 118 * k, hy - 40 * k), (hx + 122 * k, hy + 116 * k), (hx - 122 * k, hy + 116 * k)], c, True)
    else:
        cover(l, [(hx - 100 * k, hy - 40 * k), (hx - 84 * k, hy - 116 * k), (hx + 60 * k, hy - 128 * k), (hx + 102 * k, hy - 40 * k), (hx + 40 * k, hy - 66 * k), (hx - 30 * k, hy - 60 * k)], c, True)
        for sd in (-1, 1): cover(l, [(hx + sd * 96 * k, hy - 60 * k), (hx + sd * 126 * k, hy - 20 * k), (hx + sd * 132 * k, hy + 110 * k), (hx + sd * 92 * k, hy + 122 * k), (hx + sd * 90 * k, hy + 20 * k)], c, True)
        l.stroke([(m.x - 84 * k, m.y - 2 * k), (m.x - 60 * k, m.y + 60 * k), (m.x, m.y + 84 * k), (m.x + 60 * k, m.y + 60 * k), (m.x + 84 * k, m.y - 2 * k)], 17 * k + .8, (46, 48, 54), taper=False); [cov_oval(l, m.x + sd * 84 * k, m.y + 6 * k, 34 * k, 42 * k, (208, 70, 54)) for sd in (-1, 1)]
        l.fill([(m.x - 26 * k, m.y + 100 * k), (m.x + 26 * k, m.y + 100 * k), (m.x + 20 * k, m.y + 550 * k), (m.x - 20 * k, m.y + 550 * k)], (236, 228, 210), smooth=False)


def guard(l, m):
    """Owen: a cap that is a bit too big, and big ears"""
    hx, hy = head_of(m); k = m.k; c = (36, 52, 86); sk = m.p['skin']
    for sd in (-1, 1): cov_oval(l, hx + sd * 122 * k, hy + 8 * k, 34 * k, 46 * k, sk); cov_oval(l, hx + sd * 122 * k, hy + 10 * k, 18 * k, 28 * k, mix(sk, (190, 100, 90), .4))
    cover(l, [(hx - 124 * k, hy - 26 * k - 46 * k), (hx - 134 * k, hy - 26 * k - 130 * k), (hx - 70 * k, hy - 26 * k - 184 * k), (hx + 70 * k, hy - 26 * k - 184 * k), (hx + 134 * k, hy - 26 * k - 130 * k), (hx + 124 * k, hy - 26 * k - 46 * k)], c, True); cover(l, [(hx - 122 * k, hy - 26 * k - 66 * k), (hx + 122 * k, hy - 26 * k - 66 * k), (hx + 122 * k, hy - 26 * k - 38 * k), (hx - 122 * k, hy - 26 * k - 38 * k)], (22, 30, 50))
    if not m.p['back']: cover(l, [(hx - 96 * k, hy - 26 * k - 42 * k), (hx + 96 * k, hy - 26 * k - 42 * k), (hx + 80 * k, hy - 26 * k - 16 * k), (hx - 80 * k, hy - 26 * k - 16 * k)], (16, 22, 38), True); cov_oval(l, hx, hy - 26 * k - 112 * k, 26 * k, 28 * k, (220, 180, 70)); l.fill([(m.x + 42 * k, m.y + 176 * k), (m.x + 100 * k, m.y + 176 * k), (m.x + 100 * k, m.y + 232 * k), (m.x + 42 * k, m.y + 232 * k)], (226, 226, 220), smooth=False)


def overall(l, m):
    """the crew: a white shirt under blue straps"""
    k = m.k; x, y = m.x, m.y; w = (232, 224, 206)
    if not m.p['back']: cover(l, [(x - 122 * k, y + 60 * k), (x, y + 6 * k), (x + 122 * k, y + 60 * k), (x + 116 * k, y + 220 * k), (x - 116 * k, y + 220 * k)], w); [band(l, [(x + sd * 72 * k, y + 30 * k), (x + sd * 62 * k, y + 250 * k)], 32 * k, m.p['shirt']) for sd in (-1, 1)]; cover(l, [(x - 92 * k, y + 220 * k), (x + 92 * k, y + 220 * k), (x + 92 * k, y + 380 * k), (x - 92 * k, y + 380 * k)], m.p['shirt']); box(l, x - 46 * k, y + 262 * k, x + 46 * k, y + 340 * k, 4 * k + .4, m.p['shirt_d'])


def armor(l, m):
    """big plates and a closed helmet"""
    k = m.k; c = m.p['shirt']; li = mix(c, (255, 255, 255), .22); dk = dark(c, .55); J = m.J()
    cover(l, [(m.x - 150 * k, m.y + 40 * k), (m.x + 150 * k, m.y + 40 * k), (m.x + 128 * k, m.y + 330 * k), (m.x - 128 * k, m.y + 330 * k)], li, True); [band(l, [(m.x - 110 * k, m.y + q * k), (m.x + 110 * k, m.y + q * k)], 7 * k + .5, dk) for q in (150, 250)]
    for sd in 'rl':
        for j, r_ in (('sh_', 78), ('el_', 50), ('kn_', 62)): cov_oval(l, J[j + sd][0], J[j + sd][1], r_ * k, r_ * .9 * k, dk); cov_oval(l, J[j + sd][0], J[j + sd][1], (r_ - 9) * k, (r_ * .9 - 9) * k, li)
        a = J['an_' + sd]; cover(l, [(a[0] - 76 * k, a[1] - 110 * k), (a[0] + 76 * k, a[1] - 110 * k), (a[0] + 92 * k, a[1] + 48 * k), (a[0] - 92 * k, a[1] + 48 * k)], m.p['boots']); band(l, [(a[0] - 84 * k, a[1] - 26 * k), (a[0] + 84 * k, a[1] - 26 * k)], 12 * k, (214, 60, 46) if m.p.get('hot') else dk)
    hx, hy = head_of(m); cover(l, [(hx - 136 * k, hy + 130 * k), (hx - 142 * k, hy - 60 * k), (hx - 80 * k, hy - 162 * k), (hx + 80 * k, hy - 162 * k), (hx + 142 * k, hy - 60 * k), (hx + 136 * k, hy + 130 * k)], c, True); cover(l, [(hx - 104 * k, hy - 40 * k), (hx + 104 * k, hy - 40 * k), (hx + 92 * k, hy + 34 * k), (hx - 92 * k, hy + 34 * k)], (30, 26, 24)); cover(l, [(hx - 92 * k, hy - 30 * k), (hx + 92 * k, hy - 30 * k), (hx + 82 * k, hy + 24 * k), (hx - 82 * k, hy + 24 * k)], (240, 190, 90)); [l.oval(hx + q * 34 * k, hy + 86 * k, 9 * k, 22 * k, dk) for q in (-1, 0, 1)]


def bags(L, x0, x1, y, w=118, h=50, rows=3, seed=1, c=(182, 158, 112)):
    g = R(seed)
    for r_ in range(rows):
        x = x0 - (w / 2 if r_ % 2 else 0)
        while x < x1: q = dark(c, g.uniform(.84, 1.06)); yy = y - r_ * (h - 6); L.fill([(x + 4, yy - h * .5), (x + 18, yy - h), (x + w - 18, yy - h), (x + w - 2, yy - h * .5), (x + w - 14, yy), (x + 12, yy)], q); L.stroke([(x + 20, yy - h * .5), (x + w - 22, yy - h * .5)], 2, dark(q, .7), taper=False); x += w - 4


# ================================================================ shop: the workshop
def shop_wall(s, g, holes=False):
    full(s, (44, 40, 44)); rect(s, 150, 90, 1770, 900, (112, 92, 74)); [band(s, [(150, y), (1770, y)], 3, (94, 76, 62)) for y in range(170, 900, 82)]; rect(s, 150, 900, 1770, 960, (78, 62, 52)); rect(s, 150, 890, 1770, 904, (58, 46, 40)); rect(s, 150, 60, 1770, 92, (70, 56, 48))
    rect(s, 1180, 200, 1640, 480, (136, 112, 86)); box(s, 1180, 200, 1640, 480, 7, (74, 58, 48))
    for i, x in enumerate(range(1220, 1630, 58)):                      # tools on the board
        c = [(150, 156, 160), (176, 60, 48), (90, 110, 130), (206, 170, 80)][i % 4]; band(s, [(x, 230), (x, 330 + 30 * (i % 3))], 12, c); s.oval(x, 238, 17, 17, dark(c, .8)) if i % 2 else rect(s, x - 24, 226, x + 24, 248, dark(c, .8))
    rect(s, 250, 220, 560, 470, (30, 38, 62)); box(s, 250, 220, 560, 470, 12, (70, 54, 44)); band(s, [(405, 220), (405, 470)], 9, (70, 54, 44)); s.oval(480, 290, 25, 25, (236, 230, 200)); [s.oval(g.uniform(262, 550), g.uniform(230, 460), 2, 2, (200, 206, 220)) for _ in range(22)]


@piece_set
def shop():
    cv = plate((44, 40, 44), (36, 32, 34), 18101, shop_wall); p = {}; w = (150, 106, 66)
    L = Layer(18102); rect(L, 960, 610, 1720, 648, w); rect(L, 960, 646, 1720, 662, dark(w, .7)); [rect(L, x, 660, x + 40, 900, dark(w, .82)) for x in (1000, 1640)]; rect(L, 1040, 770, 1640, 792, dark(w, .75)); [rect(L, x, 690, x + 150, 770, (96, 104, 112)) for x in (1130, 1420)]; p['bench'] = (L, FIG)
    L = Layer(18103); c = (84, 96, 88); L.fill([(1290, 606), (1290, 400), (1310, 380), (1440, 380), (1456, 400), (1460, 500), (1560, 540), (1590, 606)], c); rect(L, 1284, 584, 1596, 612, (44, 48, 50)); L.fill([(1300, 520), (1440, 520), (1440, 584), (1300, 584)], (30, 30, 32), smooth=False); L.oval(1370, 552, 30, 27, (60, 26, 26)); band(L, [(1286, 440), (1450, 440)], 12, dark(c, .6)); band(L, [(1300, 520), (1250, 480)], 13, dark(c, .7)); [L.stroke([(1440, 560), (1500, 500 + q * 14), (1530, 440 + q * 20)], 5, cc, taper=False) for q, cc in enumerate(((200, 60, 50), (230, 190, 70), (80, 130, 190)))]; p['boot'] = (L, FIG)
    L = Layer(18104); L.fill([(1080, 612), (1096, 556), (1204, 556), (1222, 612)], (40, 42, 48)); L.oval(1150, 586, 24, 20, (214, 208, 194)); p['pbase'] = (L, FIG); L = Layer(18105); L.stroke([(1072, 566), (1092, 540), (1150, 530), (1208, 540), (1230, 566)], 26, (52, 54, 62), taper=False); L.oval(1078, 566, 26, 20, (52, 54, 62)); L.oval(1224, 566, 26, 20, (52, 54, 62)); p['pset'] = (L, FIG)
    L = Layer(18106); band(L, [(960, 60), (960, 170)], 5, (30, 28, 30)); L.fill([(890, 226), (930, 168), (990, 168), (1030, 226)], (62, 110, 84), smooth=False); L.oval(960, 230, 30, 20, (255, 240, 190)); p['lamp'] = (L, FIG)
    L = Layer(18107); C = HALE['shirt']; hand(L, (1010, 470), -78, 'open', 1.9, HALE['skin'], side=-1, nails=False); limb(L, (430, 420), (1000, 468), 74, 50, C); L.fill([(900, 500), (1016, 500), (1008, 560), (985, 578), (940, 566)], C); L.stroke([(1008, 424), (1016, 500), (1008, 560), (985, 578)], 5, (170, 178, 182), taper=False); L.stroke([(700, 470), (820, 480), (900, 505)], 4, (186, 192, 196)); p['arm'] = (L, FIG)
    B = dict(rim=(238, 220, 186))
    p['stand'] = man(700, 896, .46, 18110, HALE, after=coat, face='smile', look=(1, .3), sh_l=30, el_l=70, hand_l='open', **B); p['reach'] = man(740, 896, .46, 18111, HALE, after=coat, face='smile', look=(1, .2), sh_l=66, el_l=16, hand_l='open', head=6, **B); p['shock'] = man(740, 896, .46, 18112, HALE, after=coat, face='afraid', sh_l=58, el_l=30, hand_l='open', sh_r=-40, el_r=-50, hand_r='open', **B)
    return cv, p, {}


@piece_set
def shopw():
    """what is left: round holes, thin beams of moonlight come live"""
    g = R(18151); H = [(int(g.uniform(200, 1720)), int(g.uniform(120, 860))) for _ in range(46)]
    def d(s, gg): shop_wall(s, gg); [(s.oval(x, y, 21, 21, (52, 40, 36)), s.oval(x, y, 17, 17, (206, 220, 244))) for x, y in H]
    cv = plate((44, 40, 44), (36, 32, 34), 18152, d); p = {}; w = (120, 86, 56)
    L = Layer(18153); rect(L, 960, 610, 1720, 648, w); rect(L, 960, 646, 1720, 662, dark(w, .7)); rect(L, 1640, 660, 1680, 900, dark(w, .82)); L.fill([(1000, 660), (1040, 660), (1010, 780), (990, 770)], dark(w, .8), smooth=False); [cover(L, ell(x, y, 17, 14), (26, 22, 24)) for x, y in ((1060, 628), (1300, 632), (1480, 626), (1600, 634))]; p['bench'] = (L, FIG)
    L = Layer(18154); L.stroke([(960, 60), (966, 300), (950, 520)], 5, (40, 40, 46), taper=False); L.stroke([(880, 560), (900, 532), (950, 522), (1000, 532), (1020, 560)], 27, (52, 54, 62), taper=False); L.oval(886, 562, 27, 21, (52, 54, 62)); L.oval(1016, 562, 27, 21, (52, 54, 62)); cover(L, ell(950, 526, 10, 10), (190, 206, 236)); p['swing'] = (L, FIG)
    return cv, p, dict(holes=H, pivots={'swing': [960, 60]})


# ================================================================ warehouse, toys
@piece_set
def ware():
    def d(s, g):
        full(s, (96, 82, 66)); [rect(s, x, -20, x + 26, 940, (70, 58, 48)) for x in (230, 700, 1190, 1660)]; [band(s, [(-20, y), (1940, y)], 3, (82, 70, 58)) for y in range(130, 940, 60)]; s.fill([(-20, -20), (1940, -20), (1940, 96), (-20, 96)], (120, 72, 56)); [band(s, [(x, -20), (x, 96)], 3, (92, 52, 42)) for x in range(0, 1940, 46)]; rect(s, -20, 92, 1940, 116, (60, 48, 42)); [s.stroke([(x, 116), (x + 235, 200), (x + 470, 116)], 9, (60, 48, 42), taper=False) for x in (-230, 240, 710, 1200, 1680)]
        s.fill([(-20, 930), (1940, 930), (1940, 1100), (-20, 1100)], (126, 110, 92)); [band(s, [(960 + (x - 960) * .8, 930), (960 + (x - 960) * 1.3, 1100)], 2, (106, 92, 78)) for x in range(-200, 2200, 160)]
        for x0, h in ((20, 5), (240, 4), (1340, 5), (1560, 6), (1760, 4)):
            for q in range(h): c = [(176, 136, 88), (164, 122, 76), (186, 148, 100)][(q + x0) % 3]; o = g.uniform(-10, 10); rect(s, x0 + o, 930 - (q + 1) * 112, x0 + 186 + o, 930 - q * 112 - 3, c); band(s, [(x0 + 93 + o, 930 - (q + 1) * 112), (x0 + 93 + o, 930 - q * 112 - 3)], 14, dark(c, 1.14)); rect(s, x0 + 16 + o, 930 - q * 112 - 50, x0 + 66 + o, 930 - q * 112 - 20, (226, 214, 190))
    cv = plate((96, 82, 66), (110, 94, 78), 18201, d); p = {}; B = dict(rim=(232, 216, 190))
    p['w0'] = man(800, 990, .235, 18202, CREW[0], after=overall, face='smile', look=(1, -.4), sh_l=74, el_l=20, hand_l='open', **B); p['w0u'] = man(800, 990, .235, 18203, CREW[0], after=overall, face='up', look=(.5, -1), head=6, sh_l=50, el_l=40, hand_l='open', **B)
    for i, (x, kw) in enumerate(((560, dict(sh_l=30, el_l=-90, sh_r=-30, el_r=90)), (1180, dict(sh_r=-140, el_r=-20, hand_r='open', sh_l=30, el_l=-80)))): p['l%d' % i] = man(x, 1000, .235, 18204 + i, CREW[i + 1], after=overall, face='grin', head=(-7, 8)[i], **kw, **B); p['u%d' % i] = man(x, 1000, .235, 18206 + i, CREW[i + 1], after=overall, face='afraid', head=(5, -5)[i], sh_r=-20, sh_l=20, **B)
    L = Layer(18210); L.fill([(925, 64), (948, 42), (984, 44), (1000, 70), (988, 104), (950, 108), (930, 96)], (150, 196, 230), smooth=False); p['hole'] = (L, dict(rim_rgb=(50, 38, 34), shadow=(0, 0)))
    return cv, p, {}


@piece_set
def toys():
    def d(s, g): full(s, (92, 78, 64)); [band(s, [(-20, y), (1940, y)], 4, (78, 66, 54)) for y in range(50, 1100, 96)]
    cv = plate((92, 78, 64), (72, 60, 50), 18251, d); p = {}; c = (184, 142, 92)
    L = Layer(18252); L.fill([(360, 330), (1560, 330), (1640, 1100), (280, 1100)], dark(c, .5), smooth=False); L.fill([(360, 330), (180, 160), (300, 110), (470, 300)], c, smooth=False); L.fill([(1560, 330), (1750, 170), (1640, 116), (1460, 300)], c, smooth=False); L.fill([(420, 300), (1500, 300), (1440, 160), (500, 160)], dark(c, .86), smooth=False); p['back'] = (L, FIG)
    L = Layer(18253); L.fill([(500, 560), (620, 480), (760, 520), (800, 660), (690, 760), (530, 720)], (206, 170, 120)); L.oval(560, 470, 34, 34, (206, 170, 120)); L.oval(700, 462, 34, 34, (206, 170, 120)); L.oval(620, 590, 13, 15, (30, 24, 22)); L.oval(700, 590, 13, 15, (30, 24, 22)); L.oval(660, 640, 32, 24, (236, 210, 170)); L.oval(660, 632, 11, 8, (40, 30, 26))      # a bear
    rect(L, 1160, 520, 1420, 660, (70, 130, 180)); rect(L, 1230, 440, 1370, 524, (70, 130, 180)); rect(L, 1250, 460, 1350, 512, (220, 232, 236)); [L.oval(x, 672, 40, 40, (36, 34, 36)) for x in (1220, 1360)]      # a tin car
    L.fill([(870, 760), (960, 600), (1050, 760)], (230, 190, 70), smooth=False); L.oval(960, 596, 22, 22, (90, 160, 110)); [rect(L, x, 740, x + 100, 840, cc) for x, cc in ((420, (90, 150, 110)), (1100, (222, 178, 74)), (1460, (170, 90, 130)))]; p['junk'] = (L, FIG)
    L = Layer(18254); L.fill([(290, 800), (1630, 800), (1660, 1110), (260, 1110)], c, smooth=False); rect(L, 860, 800, 1060, 1100, dark(c, 1.12)); p['front'] = (L, FIG, lambda im, off: text_on(im, off, 560, 940, 'OLD TOYS', FI, 90, (110, 74, 44), rot=3))
    L = Layer(18255); limb(L, (1500, -160), (1010, 250), 120, 78, CREW[0]['skin']); hand(L, (1010, 250), 36, 'grip', 5.6, CREW[0]['skin'], side=1, nails=True); p['hand'] = (L, FIG)
    return cv, p, {}


# ================================================================ the city
def house(s, x0, y0, x1, y1, c, g, lit=(240, 214, 150), dark_=(60, 72, 92), roof=True):
    rect(s, x0, y0, x1, y1, c); n = max(2, int((x1 - x0) / 74)); w = (x1 - x0) / n
    for r_ in range(int((y1 - y0 - 30) / 84)):
        for q in range(n): rect(s, x0 + q * w + w * .24, y0 + 28 + r_ * 84, x0 + q * w + w * .76, y0 + 78 + r_ * 84, dark_ if g.random() < .72 else lit)
    if roof: s.fill([(x0 - 14, y0), ((x0 + x1) / 2, y0 - 64), (x1 + 14, y0)], dark(c, .6), smooth=False)


@piece_set
def street():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 130), (-20, y + 130)], c, smooth=False) for y, c in ((-20, (146, 180, 206)), (100, (170, 196, 212)), (220, (200, 210, 208)), (340, (226, 218, 198)))]
        for x in range(-40, 1960, 150): house(s, x, 260 - 60 * abs(math.sin(x)), x + 140, 760, mix((150, 160, 176), (176, 170, 170), g.random()), g, dark_=(120, 132, 150), roof=False)
        house(s, -30, 330, 420, 830, (176, 104, 84), g); house(s, 430, 250, 800, 830, (206, 180, 138), g); house(s, 1130, 290, 1500, 830, (130, 150, 134), g); house(s, 1510, 200, 1950, 830, (164, 120, 112), g)
        rect(s, -20, 830, 1940, 880, (176, 170, 160)); rect(s, -20, 876, 1940, 890, (120, 116, 110)); rect(s, -20, 890, 1940, 1100, (84, 84, 90)); [rect(s, x, 980, x + 120, 996, (220, 214, 196)) for x in range(-40, 1940, 220)]
    cv = plate((150, 184, 208), (90, 90, 96), 18301, d); p = {}
    L = Layer(18302); c = (70, 118, 160); L.fill([(1090, 890), (1090, 800), (1190, 790), (1260, 710), (1480, 710), (1550, 794), (1650, 806), (1660, 890)], c); L.fill([(1220, 790), (1276, 728), (1360, 728), (1360, 790)], (206, 226, 236), smooth=False); L.fill([(1380, 790), (1380, 728), (1470, 728), (1526, 790)], (206, 226, 236), smooth=False); [(L.oval(x, 896, 50, 50, (30, 30, 34)), L.oval(x, 896, 24, 24, (160, 164, 168))) for x in (1200, 1550)]; L.oval(1104, 836, 15, 13, (255, 236, 160)); p['car'] = (L, FIG)
    L = Layer(18303); L.fill([(1220, 790), (1276, 728), (1360, 728), (1360, 790)], (34, 40, 48), smooth=False); [L.fill([(1220 + a, 790 - b), (1230 + a, 780 - b), (1240 + a, 794 - b)], (214, 232, 240), smooth=False) for a, b in ((10, 0), (50, 34), (90, 4), (120, 50), (30, 24))]; p['smash'] = (L, NONE)
    L = Layer(18304); band(L, [(900, 830), (900, 520)], 13, (90, 94, 98)); L.oval(900, 500, 60, 60, (206, 48, 44)); L.oval(900, 500, 46, 46, (238, 234, 226)); L.oval(918, 486, 25, 25, (120, 116, 112)); L.oval(914, 482, 18, 18, (168, 164, 158)); p['sign'] = (L, FIG)
    B = dict(rim=(238, 230, 214)); p['v0'] = man(330, 950, .3, 18305, FOLK[0], face='tired', look=(-1, 0), head=-7, sh_l=26, el_l=-120, hand_l='grip', sh_r=-14, el_r=40, **B); p['v1'] = man(660, 960, .29, 18306, FOLK[1], face='afraid', look=(1, 0), sh_r=-150, el_r=-30, hand_r='open', sh_l=150, el_l=30, hand_l='open', **B); p['v0b'] = man(330, 950, .3, 18307, FOLK[0], face='tired', look=(1, 0), head=7, sh_l=26, el_l=-120, hand_l='grip', sh_r=-14, el_r=40, **B)
    return cv, p, {}


@piece_set
def roofs():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 170), (-20, y + 170)], c, smooth=False) for y, c in ((-20, (120, 162, 196)), (150, (148, 182, 206)), (320, (184, 204, 212)), (490, (222, 218, 204)))]; [s.oval(g.uniform(0, 1920), g.uniform(60, 420), g.uniform(60, 170), g.uniform(14, 34), (232, 236, 236)) for _ in range(14)]
        for x in range(-40, 1960, 110): house(s, x, 640 - 80 * abs(math.sin(x * .7)), x + 104, 1100, mix((142, 154, 172), (170, 166, 170), g.random()), g, dark_=(120, 130, 146), roof=False)
        for x, y, c in ((-40, 800, (170, 100, 82)), (300, 740, (200, 174, 134)), (700, 830, (126, 146, 132)), (1060, 760, (166, 118, 110)), (1440, 800, (196, 164, 110)), (1760, 730, (120, 128, 150))): house(s, x, y, x + 330, 1100, c, g)
        rect(s, 420, 640, 470, 740, (130, 72, 60)); rect(s, 1580, 690, 1630, 790, (130, 72, 60))
    return plate((120, 162, 196), (150, 150, 156), 18321, d), dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def brick():
    def d(s, g):
        full(s, (118, 62, 52)); [rect(s, x + (52 if r_ % 2 else 0), r_ * 50, x + 98 + (52 if r_ % 2 else 0), r_ * 50 + 44, dark((158, 84, 68), g.uniform(.84, 1.08))) for r_ in range(-1, 23) for x in range(-60, 1940, 104)]
    return plate((118, 62, 52), (92, 50, 44), 18331, d), dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def citymap():
    def d(s, g):
        full(s, (92, 70, 52)); rect(s, 120, 40, 1800, 1050, (232, 224, 200))
        for i in range(17):
            for j in range(10):
                x, y = 140 + i * 98, 60 + j * 98
                if math.hypot(x - 1650, y - 300) > 240: rect(s, x + 8, y + 8, x + 90, y + 90, [(212, 200, 172), (204, 192, 166), (218, 206, 178), (186, 202, 160)][g.integers(4) if g.random() < .7 else 0])
        s.stroke([(120, 700), (500, 660), (900, 740), (1300, 640), (1800, 700)], 26, (168, 196, 214), taper=False); s.fill([(1480, 210), (1620, 120), (1780, 180), (1796, 380), (1680, 470), (1520, 420)], (142, 184, 212)); [band(s, [(x, 40), (x, 1050)], 3, (204, 194, 168)) for x in (540, 960, 1380)]; band(s, [(120, 545), (1800, 545)], 3, (204, 194, 168))
    return plate((92, 70, 52), (70, 52, 40), 18341, d), dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def lake():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 120), (-20, y + 120)], c, smooth=False) for y, c in ((-20, (74, 84, 124)), (90, (118, 104, 134)), (200, (176, 124, 128)), (310, (224, 154, 116)), (420, (240, 186, 126)))]; s.oval(1420, 470, 60, 60, (255, 222, 150)); s.fill([(-20, 520), (300, 440), (640, 500), (980, 430), (1360, 500), (1700, 450), (1940, 500), (1940, 600), (-20, 600)], (76, 70, 96)); [rect(s, x, 520 - h, x + 40, 580, (58, 54, 78)) for x, h in ((200, 60), (250, 96), (300, 50), (350, 80), (400, 40))]
        s.fill([(-20, 560), (1940, 560), (1940, 1100), (-20, 1100)], (94, 100, 136)); [s.oval(g.uniform(0, 1920), 580 + 500 * g.random() ** 1.3, g.uniform(40, 200), g.uniform(3, 8), mix((94, 100, 136), (226, 164, 130), g.uniform(.1, .6))) for _ in range(110)]
    return plate((74, 84, 124), (70, 76, 112), 18351, d), dict(dummy=(S16._dot(), NONE)), {}


@piece_set
def under():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 190), (-20, y + 190)], c, smooth=False) for y, c in ((-20, (92, 150, 168)), (160, (66, 122, 146)), (340, (46, 96, 122)), (520, (34, 74, 100)), (700, (24, 56, 80)))]; s.fill([(-20, 960), (400, 920), (900, 966), (1400, 926), (1940, 960), (1940, 1100), (-20, 1100)], (70, 74, 66)); [s.stroke([(x, 960), (x + 14, 900), (x - 8, 840 - 40 * g.random()), (x + 10, 780)], 12, (44, 92, 78)) for x in (180, 240, 520, 1360, 1420, 1700)]; [s.oval(g.uniform(0, 1920), g.uniform(945, 1070), g.uniform(16, 50), g.uniform(10, 24), (90, 92, 84)) for _ in range(24)]
    return plate((92, 150, 168), (30, 60, 80), 18361, d), dict(dummy=(S16._dot(), NONE)), {}


# ================================================================ containment
@piece_set
def claw():
    def d(s, g): full(s, (66, 72, 78)); [(s.oval(x, y, 74, 74, (86, 92, 98)), s.oval(x, y, 50, 50, (74, 80, 86))) for x in range(90, 1960, 174) for y in range(60, 1100, 174)]
    cv = plate((66, 72, 78), (44, 48, 54), 18401, d); p = {}; c = (150, 158, 164)
    L = Layer(18402); rect(L, 880, -20, 1040, 220, c); [band(L, [(880, y), (1040, y)], 8, dark(c, .7)) for y in (60, 130)]; rect(L, 800, 210, 1120, 290, dark(c, .85)); [L.oval(x, 250, 17, 17, dark(c, .5)) for x in (840, 1080)]; p['arm'] = (L, FIG)
    for i, sd in enumerate((-1, 1)): L = Layer(18403 + i); f = lambda q: 960 + sd * q; L.fill([(f(110), 270), (f(190), 270), (f(330), 480), (f(330), 660), (f(190), 850), (f(90), 880), (f(80), 830), (f(150), 790), (f(236), 640), (f(230), 510)], c, smooth=False); [L.oval(f(a), b, 13, 13, dark(c, .5)) for a, b in ((160, 320), (284, 500), (284, 650))]; p['j%d' % i] = (L, FIG)
    return cv, p, dict(pivots={'j0': [820, 280], 'j1': [1100, 280]})


GOO = (150, 186, 128)
@piece_set
def tank():
    """the great pool, cut open: goo to the top, the box hanging in the middle"""
    def d(s, g):
        full(s, (56, 62, 70)); panels(s, -20, 190, 240, (76, 84, 92), rows=1); rect(s, 380, 170, 1540, 1060, (92, 100, 108)); rect(s, 420, 200, 1500, 1020, GOO); [s.oval(g.uniform(520, 1400), g.uniform(260, 960), g.uniform(20, 90), g.uniform(12, 50), mix(GOO, (196, 220, 160), g.uniform(.1, .6))) for _ in range(60)]; s.oval(960, 206, 540, 13, (184, 212, 156)); [band(s, [(380, y), (420, y)], 5, (60, 66, 72)) for y in range(240, 1040, 80)]; [band(s, [(1500, y), (1540, y)], 5, (60, 66, 72)) for y in range(240, 1040, 80)]; rect(s, -20, 170, 380, 200, (110, 118, 124)); rect(s, 1540, 170, 1940, 200, (110, 118, 124))
    cv = plate((56, 62, 70), (40, 44, 50), 18421, d); p = {}
    L = Layer(18422); rect(L, 880, 530, 1040, 690, (110, 118, 126)); rect(L, 896, 546, 1024, 674, (206, 190, 150)); [L.stroke([(x, 548), (x + 8, 610), (x, 672)], 3, (170, 152, 116), taper=False) for x in range(910, 1020, 18)]; rect(L, 930, 580, 990, 640, (60, 56, 54)); L.oval(960, 610, 13, 13, BALL); band(L, [(960, 200), (960, 530)], 6, (110, 118, 126)); p['box'] = (L, FIG)
    p['tiny'] = man(250, 172, .085, 18423, FOLK[0], back=False, face='up', rim=(230, 230, 220)); B = dict(rim=(244, 226, 190))
    for i, x in enumerate((700, 1190)): L = Layer(18424 + i); band(L, [(x, -900), (x, 190)], 4, (40, 42, 46)); p['d%d' % i] = man(x, 470, .2, 18424 + i, DIVER, after=armor, L=L, face='none', sh_r=-30, el_r=-20, sh_l=30, el_l=20, hand_r='open', hand_l='open', **B)
    im = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle((420 * SS, 204 * SS, 1500 * SS, 1020 * SS), fill=GOO + (120,)); b = im.getbbox(); p['veil'] = ('img', im.crop(b), (b[0], b[1]))
    return cv, p, {}


@piece_set
def slamd():
    """a steel door that slams; the rule on the wall next to it"""
    def d(s, g): full(s, (74, 78, 84)); panels(s, -20, 940, 320, (92, 98, 104), rows=3); s.fill([(-20, 940), (1940, 940), (1940, 1100), (-20, 1100)], (58, 60, 64)); rect(s, 660, 130, 1260, 950, (46, 50, 54)); rect(s, 700, 170, 1220, 950, (14, 14, 18)); rect(s, 1370, 330, 1700, 620, (228, 222, 204)); box(s, 1370, 330, 1700, 620, 7, (60, 62, 66))
    cv = plate((74, 78, 84), (50, 52, 58), 18441, d); p = {}; c = (138, 146, 152)
    L = Layer(18442); rect(L, 696, 166, 1224, 950, c); box(L, 720, 190, 1200, 926, 7, dark(c, .7)); [L.oval(x, y, 11, 11, dark(c, .6)) for x in (742, 1178) for y in range(220, 926, 94)]; rect(L, 860, 260, 1060, 390, (40, 46, 52)); rect(L, 876, 276, 1044, 374, (22, 26, 32)); L.stroke(ell(960, 610, 104, 104, 0, 6.3, 60), 22, dark(c, .55), taper=False); [band(L, [(960 - math.cos(a) * 104, 610 - math.sin(a) * 104), (960 + math.cos(a) * 104, 610 + math.sin(a) * 104)], 15, dark(c, .55)) for a in (0, 1.047, 2.094)]; L.oval(960, 610, 30, 30, dark(c, .45)); p['leaf'] = (L, FIG)
    L = Layer(18443); rect(L, 1390, 350, 1680, 600, (236, 230, 212)); rect(L, 1390, 350, 1680, 410, (196, 40, 38)); p['sign'] = (L, NONE, lambda im, off: (text_on(im, off, 1535, 381, 'IF IT IS LOOSE', FI, 36, (244, 238, 226)), [text_on(im, off, 1535, 452 + q * 52, s, FI, 34, (40, 36, 34)) for q, s in enumerate(('GO TO ANOTHER ROOM', 'CLOSE EVERY DOOR', 'WAIT'))]))
    return cv, p, {}


# ================================================================ jungle, sky
@piece_set
def jungle():
    def d(s, g):
        full(s, (92, 132, 92)); [s.fill([(x, -20), (x + 40, -20), (x + 56, 1000), (x - 16, 1000)], dark((70, 92, 62), g.uniform(.7, 1.1))) for x in (90, 380, 620, 1150, 1480, 1800)]; [s.oval(g.uniform(0, 1920), g.uniform(-40, 330), g.uniform(110, 240), g.uniform(50, 110), dark((66, 116, 66), g.uniform(.7, 1.2))) for _ in range(50)]; s.fill([(-20, 900), (1940, 880), (1940, 1100), (-20, 1100)], (74, 82, 48)); [s.fill([(x, 940), (x + q * 40, 800 - 40 * g.random()), (x + q * 54, 940)], dark((60, 112, 58), g.uniform(.8, 1.2)), smooth=False) for x in range(0, 1920, 60) for q in (-1, 1)]
    cv = plate((92, 132, 92), (62, 74, 44), 18501, d); p = {}; B = dict(rim=(226, 232, 206)); A = dict(AGENT, hot=1)
    p['r0'] = man(900, 990, .42, 18502, A, after=armor, face='none', sh_r=-50, el_r=-40, sh_l=40, el_l=50, hip_r=-34, kn_r=24, hip_l=30, kn_l=6, hand_r='fist', hand_l='fist', **B); p['r1'] = man(900, 990, .42, 18503, A, after=armor, face='none', sh_r=-30, el_r=40, sh_l=54, el_l=-30, hip_r=-10, kn_r=40, hip_l=16, kn_l=-24, hand_r='fist', hand_l='fist', **B)
    return cv, p, {}


@piece_set
def sky():
    def d(s, g):
        [s.fill([(-20, y), (1940, y), (1940, y + 230), (-20, y + 230)], c, smooth=False) for y, c in ((-20, (58, 104, 164)), (200, (86, 134, 184)), (420, (126, 166, 202)), (640, (170, 196, 214)), (860, (206, 216, 216)))]
    cv = plate((58, 104, 164), (206, 216, 216), 18521, d); p = {}; B = dict(rim=(236, 240, 240)); A = dict(AGENT, hot=1)
    for i, (x, y, w) in enumerate(((420, 300, 330), (1380, 700, 390), (700, 860, 300))): L = Layer(18522 + i); [L.oval(x + a * w, y + b * w, r_ * w, r_ * w * .62, (240, 243, 244)) for a, b, r_ in ((-.6, .06, .34), (-.2, -.08, .42), (.25, -.04, .4), (.62, .08, .3), (0, .12, .5))]; p['c%d' % i] = (L, dict(rim_rgb=(250, 250, 250), shadow=(0, 8)))
    p['fly'] = man(960, 800, .36, 18526, A, after=armor, face='none', sh_r=-120, el_r=-30, sh_l=124, el_l=24, hip_r=-24, kn_r=30, hip_l=26, kn_l=-20, hand_r='open', hand_l='open', **B)
    L = Layer(18527); L.fill([(-40, 980), (300, 900), (900, 940), (1400, 896), (1960, 960), (1960, 1100), (-40, 1100)], (70, 110, 70)); [L.oval(x, 950 + 30 * math.sin(x), 80, 40, (56, 96, 58)) for x in range(0, 1940, 110)]; L.oval(1060, 1010, 270, 40, (120, 164, 192)); p['ground'] = (L, FIG)
    return cv, p, {}


# ================================================================ the hangar
def bay(s, g, x0, x1, y0, y1):
    """the arch of the hangar"""
    for i in range(7):
        q = i / 6; a0, a1 = x0 + 160 * q * .4, x1 - 160 * q * .4; pts = [(a0, y1)] + [(960 + (a0 - 960) * math.cos(t), y1 - (y1 - y0) * (1 - q * .12) * math.sin(t) ** .7) for t in np.linspace(.02, 3.12, 40)] + [(a1, y1)]
        s.fill(pts, dark((104, 112, 118), 1 - q * .1) if i % 2 == 0 else dark((84, 92, 98), 1 - q * .1), smooth=False)


@piece_set
def hangar():
    def d(s, g):
        full(s, (38, 42, 50)); bay(s, g, 40, 1880, 20, 900); rect(s, 720, 560, 1200, 900, (66, 74, 84)); [band(s, [(x, 560), (x, 900)], 3, (52, 58, 66)) for x in range(760, 1200, 40)]; [rect(s, x, 330, x + 60, 420, (206, 214, 208)) for x in (420, 620, 1240, 1440)]; s.fill([(-20, 890), (1940, 890), (1940, 1100), (-20, 1100)], (112, 108, 102)); [band(s, [(960 + (x - 960) * .8, 890), (960 + (x - 960) * 1.4, 1100)], 2, (94, 92, 88)) for x in range(-400, 2400, 200)]; s.oval(960, 956, 250, 34, (70, 74, 78)); s.oval(960, 954, 232, 27, (74, 138, 166)); s.oval(930, 950, 120, 8, (130, 186, 204))
    cv = plate((38, 42, 50), (90, 88, 84), 18601, d); p = {}; B = dict(rim=(238, 232, 216))
    p['h'] = man(420, 966, .066, 18602, HALE, after=coat, face='smile', **B); p['n'] = man(490, 970, .064, 18603, NADIA, after=phones, face='normal', **B); p['jump'] = man(420, 950, .066, 18604, HALE, after=coat, face='smile', sh_r=-150, sh_l=150, hand_r='open', hand_l='open', **B)
    L = Layer(18605); bags(L, 330, 590, 986, 34, 17, 3, 18605); p['bags'] = (L, FIG)
    L = Layer(18606); band(L, [(1340, 980), (1340, 850), (1440, 850), (1440, 980)], 7, (60, 66, 72)); L.fill([(1370, 850), (1370, 800), (1402, 800), (1408, 826), (1430, 836), (1432, 850)], (84, 96, 88)); p['stand'] = (L, FIG)
    p['ndark'] = man(960, 966, .1, 18607, NADIA, after=phones, face='up', look=(0, -1), **B)
    return cv, p, {}


@piece_set
def rig():
    """the boot on its stand, close"""
    def d(s, g): full(s, (74, 80, 86)); [rect(s, x, -20, x + 30, 900, (62, 68, 74)) for x in range(60, 1940, 260)]; s.fill([(-20, 880), (1940, 880), (1940, 1100), (-20, 1100)], (112, 108, 102))
    cv = plate((74, 80, 86), (90, 88, 84), 18621, d); p = {}; c = (84, 98, 90)
    L = Layer(18622); band(L, [(560, 1000), (560, 660), (1380, 660), (1380, 1000)], 32, (60, 66, 72)); p['stand'] = (L, FIG)
    def boot(L, sd): L.fill([(760, 648), (760, 250), (790, 214), (1010, 214), (1040, 250), (1050, 430), (1210, 500), (1260, 648)], c); rect(L, 750, 610, 1270, 654, (44, 48, 50)); band(L, [(756, 330), (1044, 330)], 24, dark(c, .6)); band(L, [(780, 270), (1020, 270)], 9, (214, 170, 70)); [L.oval(x, 632, 9, 9, (120, 126, 130)) for x in range(790, 1250, 70)]
    L = Layer(18623); boot(L, 0); rect(L, 770, 470, 960, 604, (30, 28, 30)); L.oval(866, 540, 62, 58, (62, 24, 24)); p['open'] = (L, FIG); L = Layer(18624); boot(L, 0); rect(L, 770, 470, 960, 604, dark(c, .82)); box(L, 770, 470, 960, 604, 6, dark(c, .5)); p['shut'] = (L, FIG)
    L = Layer(18625); L.stroke([(870, 470), (850, 510), (884, 536), (858, 570), (876, 606)], 9, (20, 18, 20), taper=False); [L.stroke([(860, 520 + q * 30), (800 + q * 50, 500 + q * 40)], 5, (20, 18, 20)) for q in range(3)]; p['crack'] = (L, NONE)
    return cv, p, {}


@piece_set
def bunk():
    """behind the sandbags: two heads, very close"""
    def d(s, g): full(s, (62, 68, 76)); bay(s, g, -300, 2220, -420, 900); s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (100, 96, 92))
    cv = plate((62, 68, 76), (80, 78, 76), 18641, d); p = {}; B = dict(rim=(238, 232, 216), feet=False)
    for nm, f_, lk, kw in (('h_low', 'afraid', (0, 0), dict(sh_r=-150, el_r=-150, sh_l=150, el_l=150, head=-8)), ('h_up', 'smile', (.5, -.8), dict()), ('h_joy', 'grin', (0, -.5), dict(sh_r=-150, el_r=10, hand_r='fist', sh_l=150, el_l=-10, hand_l='fist')), ('h_say', 'smile', (1, 0), dict(sh_l=60, el_l=80, hand_l='open'))): p[nm] = man(640, 660, .72, 18642, dict(HALE, tails=False), after=coat, face=f_, look=lk, **kw, **B)
    for nm, f_, lk in (('n_scr', 'normal', (.8, .8)), ('n_up', 'afraid', (0, -1)), ('n_h', 'normal', (-1, 0)), ('n_what', 'tired', (-1, -.4))): p[nm] = man(1300, 700, .7, 18650, NADIA, after=phones, face=f_, look=lk, **B)
    L = Layer(18660); bags(L, -60, 1980, 1100, 250, 104, 3, 18660); p['bags'] = (L, FIG)
    return cv, p, {}


@piece_set
def screen():
    def d(s, g): full(s, (52, 50, 54)); [band(s, [(-20, y), (1940, y)], 3, (44, 42, 46)) for y in range(40, 1100, 74)]; s.fill([(300, 120), (1620, 120), (1660, 160), (1660, 900), (1620, 940), (300, 940), (260, 900), (260, 160)], (150, 142, 122), smooth=False); s.fill([(360, 190), (1560, 190), (1580, 210), (1580, 830), (1560, 850), (360, 850), (340, 830), (340, 210)], (16, 30, 26), smooth=False); [s.oval(x, 896, 15, 15, (96, 90, 78)) for x in (420, 480, 540)]; s.oval(1500, 896, 13, 13, (220, 60, 46))
    return plate((52, 50, 54), (38, 36, 40), 18671, d), dict(dummy=(S16._dot(), NONE)), {}


# ================================================================ her office, the notebook
@piece_set
def office():
    def d(s, g):
        full(s, (56, 58, 78)); [band(s, [(x, -20), (x, 800)], 2, (50, 52, 70)) for x in range(80, 1940, 120)]; rect(s, 190, 130, 640, 520, (24, 30, 52)); box(s, 190, 130, 640, 520, 13, (92, 82, 78)); band(s, [(415, 130), (415, 520)], 9, (92, 82, 78)); s.oval(540, 230, 34, 34, (236, 232, 206)); [s.oval(g.uniform(200, 630), g.uniform(140, 510), 2, 2, (200, 206, 224)) for _ in range(30)]; s.oval(1560, 240, 84, 84, (226, 220, 200)); s.oval(1560, 240, 72, 72, (244, 240, 226)); band(s, [(1560, 240), (1552, 186)], 7, (40, 36, 36)); band(s, [(1560, 240), (1540, 178)], 4, (40, 36, 36)); s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (40, 38, 50))
        rect(s, 1120, 420, 1480, 640, (216, 208, 184)); [rect(s, x, y, x + 60, y + 44, (182, 176, 160)) for x in (1150, 1240, 1390) for y in (440, 510, 580)]
    cv = plate((56, 58, 78), (36, 34, 46), 18701, d); p = {}; B = dict(rim=(246, 224, 176)); w = (140, 98, 62)
    L = Layer(18702); rect(L, 360, 740, 1560, 790, w); rect(L, 360, 788, 1560, 806, dark(w, .7)); rect(L, 470, 806, 1450, 1010, dark(w, .62)); rect(L, 500, 830, 1420, 986, dark(w, .7)); rect(L, 420, 806, 470, 1080, dark(w, .8)); rect(L, 1450, 806, 1500, 1080, dark(w, .8)); [rect(L, 640 + q * 6, 728 - q * 11, 860 + q * 4, 738 - q * 11, (236, 230, 214)) for q in range(5)]; L.oval(1080, 716, 32, 30, (190, 80, 60)); band(L, [(1350, 738), (1350, 620), (1270, 540)], 11, (60, 60, 66)); L.fill([(1200, 560), (1262, 500), (1310, 540), (1280, 590)], (190, 60, 50), smooth=False); p['desk'] = (L, FIG)
    L = Layer(18703); L.fill([(1130, 740), (1146, 690), (1250, 690), (1266, 740)], (40, 42, 48)); L.oval(1198, 716, 21, 17, (214, 208, 194)); p['pb'] = (L, FIG); L = Layer(18704); L.stroke([(1124, 700), (1142, 676), (1198, 668), (1254, 676), (1272, 700)], 23, (52, 54, 62), taper=False); p['ps'] = (L, FIG)
    for nm, f_, lk, kw in (('think', 'tired', (.4, 1), dict(sh_r=-24, el_r=128, hand_r='fist', head=-5)), ('look', 'normal', (1, .4), dict(sh_l=14, el_l=20)), ('got', 'afraid', (0, 0), dict(sh_l=30, el_l=40, hand_l='open')), ('call', 'afraid', (1, 0), dict(sh_l=30, el_l=140, hand_l='grip'))): p[nm] = man(900, 1170, .56, 18705, NADIA, after=phones, face=f_, look=lk, **kw, **B)
    L = Layer(18710); L.fill([(-120, -80), (110, -92), (124, 78), (-108, 90)], (242, 238, 224), smooth=False); [L.stroke([(-90, -50 + q * 28), (86, -58 + q * 28)], 3, (120, 130, 160), taper=False) for q in range(5)]
    L2 = Layer(18710); L2.fill([(840, 460), (1070, 448), (1084, 618), (852, 630)], (242, 238, 224), smooth=False); [L2.stroke([(870, 490 + q * 28), (1046, 482 + q * 28)], 3, (120, 130, 160), taper=False) for q in range(5)]; p['page'] = (L2, FIG)
    return cv, p, {}


@piece_set
def note():
    def d(s, g): full(s, (140, 98, 62)); [band(s, [(-20, y), (1940, y + g.uniform(-8, 8))], 4, (120, 82, 52)) for y in range(30, 1100, 90)]; s.oval(960, 500, 1000, 560, (160, 116, 74)); s.fill([(270, 90), (1650, 80), (1664, 1120), (256, 1120)], (244, 239, 224), smooth=False); [band(s, [(290, y), (1636, y)], 2, (196, 206, 218)) for y in range(180, 1100, 62)]; [s.oval(x, 90, 11, 15, (90, 92, 98)) for x in range(320, 1640, 56)]; band(s, [(400, 100), (400, 1100)], 2.4, (222, 150, 146))
    cv = plate((140, 98, 62), (104, 72, 46), 18721, d); p = {}
    L = Layer(18722); band(L, [(0, 0), (150, 230)], 20, INKC); band(L, [(0, 0), (150, 230)], 14, (40, 70, 130)); p['dummy'] = (S16._dot(), NONE)
    L = Layer(18723); band(L, [(960, 540), (1110, 750)], 22, INKC); band(L, [(960, 540), (1110, 750)], 15, (236, 186, 50)); hand(L, (1080, 720), 132, 'grip', 3.6, NADIA['skin'], side=-1, nails=True); limb(L, (1460, 1160), (1080, 720), 100, 66, NADIA['shirt']); p['pen'] = (L, FIG)
    return cv, p, {}


# ================================================================ the corridor, the storeroom
@piece_set
def corr():
    """left: the storeroom door. right: the open mouth of the hangar"""
    def d(s, g):
        full(s, (92, 60, 58)); panels(s, 60, 860, 240, (122, 84, 80), rows=2); rect(s, -20, -20, 1940, 62, (54, 40, 42)); s.fill([(-20, 860), (1940, 860), (1940, 1100), (-20, 1100)], (74, 56, 56)); [band(s, [(-20, y), (1940, y)], 2, (62, 46, 48)) for y in (930, 1010)]; rect(s, 160, 170, 660, 880, (52, 48, 52)); rect(s, 196, 206, 624, 880, (28, 26, 30)); rect(s, 1280, 80, 1960, 880, (30, 30, 38)); s.fill([(1330, 880), (1330, 330), (1480, 170), (1680, 116), (1960, 110), (1960, 880)], (16, 20, 34), smooth=False); s.fill([(1330, 880), (1960, 880), (1960, 800), (1330, 846)], (34, 40, 58), smooth=False); s.oval(1660, 846, 130, 12, (70, 110, 146))
        rect(s, 760, 250, 1010, 480, (232, 226, 208)); rect(s, 760, 250, 1010, 304, (196, 40, 38)); [band(s, [(790, y), (980, y)], 7, (90, 84, 80)) for y in (340, 382, 424)]; rect(s, 1080, 100, 1180, 140, (70, 30, 32)); s.oval(1130, 150, 40, 26, (255, 90, 70))
    cv = plate((92, 60, 58), (60, 46, 48), 18801, d); p = {}; c = (138, 142, 150); B = dict(rim=(250, 214, 190))
    L = Layer(18802); rect(L, 192, 202, 628, 880, c); box(L, 212, 222, 608, 860, 6, dark(c, .7)); [L.oval(x, y, 9, 9, dark(c, .6)) for x in (230, 590) for y in range(250, 860, 86)]; rect(L, 330, 270, 490, 370, (36, 40, 46)); L.stroke(ell(410, 560, 80, 80, 0, 6.3, 60), 18, dark(c, .5), taper=False); [band(L, [(410 - math.cos(a) * 80, 560 - math.sin(a) * 80), (410 + math.cos(a) * 80, 560 + math.sin(a) * 80)], 12, dark(c, .5)) for a in (0, 1.047, 2.094)]; p['leaf'] = (L, FIG)
    p['o_hold'] = man(700, 1000, .4, 18803, OWEN, after=guard, face='afraid', sh_r=-78, el_r=-14, hand_r='grip', sh_l=-20, el_l=-60, hand_l='grip', **B); p['o_turn'] = man(700, 1000, .4, 18804, OWEN, after=guard, face='afraid', head=8, sh_r=-78, el_r=-14, hand_r='grip', sh_l=20, el_l=30, hand_l='open', **B)
    p['n_run0'] = man(1120, 1010, .4, 18805, NADIA, after=phones, face='afraid', look=(-1, 0), sh_r=-50, el_r=-40, sh_l=40, el_l=60, hip_r=-34, kn_r=20, hip_l=30, kn_l=10, **B); p['n_run1'] = man(1120, 1010, .4, 18806, NADIA, after=phones, face='afraid', look=(-1, 0), sh_r=-26, el_r=30, sh_l=54, el_l=-30, hip_r=-8, kn_r=36, hip_l=14, kn_l=-24, **B)
    p['n_say'] = man(1080, 1010, .4, 18807, NADIA, after=phones, face='stern', look=(-1, 0), sh_r=-60, el_r=-30, hand_r='open', **B); p['n_point'] = man(1080, 1010, .4, 18808, NADIA, after=phones, face='stern', look=(-1, 0), sh_l=78, el_l=14, hand_l='point', sh_r=-20, **B)
    p['n_lie'] = man(960, 1010, .4, 18809, NADIA, after=phones, face='afraid', sh_r=-150, el_r=-60, sh_l=150, el_l=60, **B); p['o_lie'] = man(960, 1010, .4, 18810, OWEN, after=guard, face='afraid', sh_r=-150, el_r=-60, sh_l=150, el_l=60, **B)
    return cv, p, {}


@piece_set
def store():
    def d(s, g): full(s, (54, 52, 58)); rect(s, 130, 60, 1790, 920, (92, 90, 96)); panels(s, 70, 910, 276, (100, 98, 104), x0=134, x1=1780, rows=3); rect(s, 130, 916, 1790, 1100, (70, 68, 72)); rect(s, 1500, 260, 1740, 916, (138, 142, 150)); box(s, 1516, 276, 1724, 900, 6, (96, 100, 108)); [s.fill([(980 + a, 120 + b), (1010 + a, 100 + b), (1024 + a, 134 + b)], (52, 46, 44), smooth=False) for a, b in ()]; s.fill([(170, 300), (230, 250), (300, 280), (310, 380), (240, 420), (180, 380)], (26, 24, 28), smooth=False)
    cv = plate((54, 52, 58), (48, 46, 50), 18821, d); p = {}
    for i, (x0, x1, r_) in enumerate(((150, 640, 9), (640, 1100, 6), (1080, 1490, 8))): L = Layer(18822 + i); bags(L, x0, x1, 940, 130, 58, r_, 18822 + i); p['b%d' % i] = (L, FIG)
    return cv, p, {}


# ================================================================ faces, plan
@piece_set
def close():
    def d(s, g): full(s, (110, 104, 100)); [s.oval(960, 520, r_, r_ * .7, dark((132, 124, 116), 1 + (900 - r_) / 5200)) for r_ in (1100, 860, 620)]
    cv = plate((110, 104, 100), (80, 74, 72), 18901, d, wash=.05); p = {}
    f = lambda nm, i, dress, after=None, **kw: p.__setitem__(nm, man(960, 760, 1.42, 18910 + i, dress, after=after, feet=False, rim=(230, 220, 204), **kw)); H_ = dict(HALE, tails=False)
    f('h_smile', 0, H_, coat, face='smile', look=(.5, 0)); f('h_grin', 1, H_, coat, face='grin'); f('h_fear', 2, H_, coat, face='afraid'); f('h_side', 3, H_, coat, face='smile', look=(-1, .2))
    f('n_calm', 4, NADIA, phones, face='normal', look=(0, .3)); f('n_side', 5, NADIA, phones, face='tired', look=(-1, -.1)); f('n_fear', 6, NADIA, phones, face='afraid'); f('n_up', 7, NADIA, phones, face='up', look=(.2, -1)); f('n_stern', 8, NADIA, phones, face='stern', look=(-1, 0)); f('n_down', 9, NADIA, phones, face='tired', look=(.3, 1))
    f('o_fear', 10, OWEN, guard, face='afraid'); f('o_side', 11, OWEN, guard, face='tired', look=(1, 0)); f('o_rule', 12, OWEN, guard, face='tired', look=(-.8, -.8)); f('o_shut', 13, OWEN, guard, face='sleep')
    f('w_smile', 14, CREW[0], overall, face='smile', look=(0, .6)); f('w_up', 15, CREW[0], overall, face='up', look=(0, -1)); f('w_grin', 16, CREW[1], overall, face='grin')
    L = Layer(18930); L.stroke([(1230, 380), (1290, 560), (1200, 760)], 80, (52, 54, 62), taper=False); L.oval(1214, 390, 70, 60, (52, 54, 62)); L.oval(1180, 770, 70, 60, (52, 54, 62)); limb(L, (1560, 1240), (1330, 700), 120, 80, NADIA['shirt']); hand(L, (1330, 700), 210, 'grip', 4.8, NADIA['skin'], side=-1, nails=True); p['receiver'] = (L, FIG)
    return cv, p, {}


@piece_set
def plan(): cv, p, m = S17.SETS['plan'](); return cv, p, {}


@piece_set
def gym():
    """grey paper for simple pictures"""
    return plate((222, 212, 190), (198, 186, 162), 18951, lambda s, g: full(s, (222, 212, 190))), dict(dummy=(S16._dot(), NONE)), {}


# ================================================================ file
@piece_set
def file():
    cv = S1.file()[0]; p = {}; ink = (40, 36, 34); SY = 470; SX = (720, 960, 1200)
    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER): c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    def page(nm, seed, head, sub, lines, size=30, step=54, y=390, font=FCB, rgb=PAPER, pre=None):
        L = sheet(seed, rgb=rgb)
        if pre: pre(L)
        p[nm] = (L, CK, lambda im, off: ([text_on(im, off, 960, 210, head, FI, 70, ink)] if head else [], [text_on(im, off, 960, 290, sub, FCB, 30, (96, 90, 82))] if sub else [], [tl(im, off, 580, y + i * step, s, font, size, ink) for i, s in enumerate(lines)]))
    page('toy', 19001, 'SCP-018', '"SUPER BALL"', ['Thought at first to be', 'a pleasant child\'s toy.'], 42, 74, 460)
    page('proj', 19002, 'SCP-018', 'INCIDENT', ['A pleasant child\'s toy.', '', 'A dangerous projectile.', 'Over 100 km/h.'], 42, 74, 420)
    page('rule', 19003, 'SCP-018', 'IF IT IS LOOSE', ['1. Go into another room.', '2. Close every door.', '3. Wait for help.'], 44, 110, 440)
    page('hurt', 19004, 'SCP-018', 'COVER STORY', ['Gas leak.', 'Hail.', 'Broken drone.', '', 'Not needed.'], 44, 78, 420)
    page('l1', 19005, None, None, ['Dear Sirs,', '', 'We have a suit of armor.', 'We have a ball that hits', 'back twice as hard.', '', 'May I put the ball', 'inside the BOOT?'], 46, 76, 250, FH, (240, 234, 214))
    page('l2', 19006, None, None, ['MEDICAL REPORT', '', 'Legs, broken ......... 2', 'Ribs, broken ......... 7', 'Skull, cracked ....... 1', 'Arm, missing ......... 1'], 40, 84, 260, FCB, (232, 234, 228))
    page('l3', 19007, None, None, ['Dear Sirs,', '', 'Don\'t worry!', 'It\'s FIXED!', '', 'By the way, I have', 'a few more ideas...'], 52, 84, 250, FH, (240, 234, 214))
    page('end', 19008, 'SCP-018', 'SIGNED BY', [], 30); page('ours', 19009, 'SCP-018', None, []); page('blank', 19010, 'SCP-018', None, [])
    gr = sheet(19011); band(gr, [(600, 260), (600, 860), (1330, 860)], 7, ink); p['graph'] = (gr, CK, lambda im, off: (text_on(im, off, 960, 200, 'HOW HIGH IT COMES BACK', FI, 46, ink), text_on(im, off, 1280, 900, 'TIME', FCB, 26, ink)))
    ms = sheet(19012); rect(ms, 640, 760, 1280, 850, (226, 186, 92)); [band(ms, [(660 + q * 40, 760), (660 + q * 40, 790 if q % 5 else 812)], 4, ink) for q in range(16)]; p['meas'] = (ms, CK, lambda im, off: (text_on(im, off, 780, 210, 'SCP-018', FI, 72, ink), [text_on(im, off, 660 + q * 80, 832, str(q), FCB, 24, ink) for q in range(8)]))
    def st(nm, lines, w, h_, rot=0, seed=0, xy=(960, 540)): s_ = stamp(lines, w, h_, RED, rot, seed); p[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-018', 'SUPER BALL'], 1300, 400, rot=4, seed=71); st('st_ours', ['OUR STORY'], 760, 200, rot=-6, seed=72, xy=(960, 600)); st('st_ok', ['APPROVED'], 760, 220, rot=-8, seed=73, xy=(1080, 760)); st('st_eu', ['EUCLID'], 640, 200, rot=-6, seed=74, xy=(1080, 820))
    return cv, p, {}


if __name__ == '__main__':
    for n in sys.argv[1:] or list(SETS):
        print(n, flush=True); r = SETS[n](); S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
