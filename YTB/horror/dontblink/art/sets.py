"""Cut-out pieces for "Don't Blink" (after SCP-173, our own statue), painted with the Mujina paper painter, saved as 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Sets: room (Haru's view down the bed: door, window, the statue), haru (Haru sitting up in bed), phone (the phone propped
on the bedside table), neck (the end: her face in the dark, the stone hand round her neck)."""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art'))
from paper import Layer, sprite, background, R, INK

ROOT = os.path.join(HERE, 'out', 'sprites')
HAIR = (14, 12, 14); YEL = (200, 154, 40); SKIN = (196, 160, 136)
STONE = (132, 128, 118); STONE_D = (92, 88, 82); MOON = (150, 170, 210)
BLANKET = (70, 78, 104); SHEET = (176, 176, 186); WOOD = (62, 44, 34)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).convert('RGBA')
    for k, (lay, kw) in pieces.items():
        im, off = sprite(lay, **kw); im.save(os.path.join(d, k + '.png')); meta[k] = off
        if not k.startswith('x_'): sheet.alpha_composite(im, off)
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def pits(lay, box, n, seed, rgb=STONE_D):
    """concrete: pits and chips scattered in a box"""
    r = R(seed); x0, y0, x1, y1 = box; A = lay.a.load(); SS = 2
    for _ in range(n * 3):
        x, y, rad = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1.5, 5)
        if 0 <= x < 1080 and 0 <= y < 1920 and A[int(x * SS), int(y * SS)] > 200 and r.random() < 0.34: lay.dot(x, y, rad, rgb)


def painted_face(lay, cx, cy, s=1.0):
    """the face somebody sprayed on it: two black eye blots that drip, a red grin, a green smear"""
    for k in (-1, 1):
        ex = cx + k * 48 * s; ey = cy - 10 * s; r = R(70 + k)
        lay.fill([(ex + 34 * s * math.cos(a) * r.uniform(0.8, 1.2), ey + 30 * s * math.sin(a) * r.uniform(0.8, 1.2))
                  for a in np.linspace(0, 2 * math.pi, 9)[:-1]], (10, 10, 12))
        for j in range(3): lay.stroke([(ex - 16 * s + j * 16 * s, ey + 20 * s), (ex - 16 * s + j * 16 * s, ey + (60 + 30 * r.random()) * s)], 5 * s, (10, 10, 12), taper=False)
    lay.stroke([(cx - 70 * s, cy + 70 * s), (cx - 20 * s, cy + 96 * s), (cx + 30 * s, cy + 92 * s), (cx + 76 * s, cy + 62 * s)], 9 * s, (150, 24, 22))
    for j in range(4): lay.stroke([(cx - 50 * s + j * 36 * s, cy + 90 * s), (cx - 50 * s + j * 36 * s, cy + (118 + 14 * j % 3) * s)], 4 * s, (150, 24, 22), taper=False)
    lay.stroke([(cx + 40 * s, cy - 120 * s), (cx + 90 * s, cy - 40 * s), (cx + 70 * s, cy + 30 * s)], 12 * s, (54, 110, 60))


def statue_body(lay, cx, foot, h=900):
    """a tall concrete figure, slightly hunched, arms too long; its feet at (cx, foot), h tall"""
    k = h / 900; top = foot - h
    def X(x): return cx + x * k
    def Y(y): return top + y * k
    lay.capsule((X(-70), Y(300)), (X(-120), Y(700)), 34 * k, 28 * k, STONE)      # arms hanging past the hips
    lay.capsule((X(70), Y(300)), (X(124), Y(690)), 34 * k, 28 * k, STONE)
    lay.fill([(X(-50), Y(880)), (X(-60), Y(560)), (X(60), Y(560)), (X(50), Y(880)), (X(80), Y(900)), (X(-80), Y(900))], STONE)   # thick short legs
    lay.fill([(X(-80), Y(260)), (X(0), Y(220)), (X(80), Y(260)), (X(96), Y(420)), (X(70), Y(600)), (X(-70), Y(600)), (X(-96), Y(420))], STONE)
    lay.fill([(X(-30), Y(190)), (X(30), Y(190)), (X(36), Y(250)), (X(-36), Y(250))], STONE, smooth=False)
    lay.oval(X(8), Y(110), 92 * k, 120 * k, STONE)                                 # the head, a lump tilted forward
    for hx, hy in ((-120, 700), (124, 690)):                                       # stubby stone fingers
        for j in range(3): lay.capsule((X(hx + (j - 1) * 14), Y(hy)), (X(hx + (j - 1) * 18), Y(hy + 46)), 9 * k, 7 * k, STONE)
    lay.stroke([(X(70), Y(380)), (X(110), Y(330)), (X(150), Y(345))], 5 * k, (70, 46, 36))   # a bit of rusted rebar
    pits(lay, (X(-110), Y(0), X(130), Y(900)), int(260 * k), 91)
    lay.stroke([(X(-40), Y(300)), (X(-10), Y(380)), (X(-30), Y(470))], 3 * k, STONE_D)     # cracks
    lay.stroke([(X(50), Y(620)), (X(40), Y(760))], 3 * k, STONE_D)
    lay.shade([(X(10), Y(0)), (X(130), Y(200)), (X(130), Y(900)), (X(10), Y(900))], (0.62, 0.64, 0.72), 30 * k)
    painted_face(lay, X(8), Y(110), k)
    lay.vgrad(top, foot, (1.05, 1.05, 1.1), (0.7, 0.7, 0.74))


def haru_head(lay, cx, top, s=1.0, body=True):
    """Haru from the chest up: long black hair with a side-swept fringe. The back of the hair sits behind her neck and
    shoulders, two locks fall in front of her shoulders, and every edge ends in pointed strands so it reads as hair."""
    def X(x): return cx + x * s
    def Y(y): return top + y * s
    def P(pts): return [(X(x), Y(y)) for x, y in pts]
    # the back of the hair, behind everything, ending in uneven strand points below the shoulders
    lay.fill(P([(-112, 120), (-128, 220), (-142, 340), (-160, 470), (-150, 520), (-128, 488), (-112, 540), (-92, 470),
                (92, 470), (112, 540), (128, 488), (150, 520), (160, 470), (142, 340), (128, 220), (112, 120)]), HAIR)
    if body:
        lay.fill([(X(-230), 1960), (X(-220), Y(470)), (X(-120), Y(400)), (X(120), Y(400)), (X(220), Y(470)), (X(230), 1960)], YEL)
        lay.fill(P([(-40, 300), (40, 300), (46, 420), (-46, 420)]), SKIN, smooth=False)
    lay.oval(X(0), Y(210), 96 * s, 124 * s, SKIN)
    for k in (-1, 1):                                                  # ears peeking out
        lay.oval(X(k * 96), Y(214), 12 * s, 22 * s, SKIN)
    lay.fill(P([(-120, 196), (-124, 110), (-96, 48), (-40, 20), (40, 20), (96, 48), (124, 110), (120, 196),
                (102, 192), (100, 116), (0, 104), (-100, 116), (-102, 192)]), HAIR)   # the crown, open over her face
    for k in (-1, 1):                                                  # two locks over the shoulders, tips split in two
        lay.fill(P([(k * 118, 160), (k * 124, 260), (k * 132, 380), (k * 146, 500), (k * 128, 470), (k * 120, 520),
                    (k * 104, 440), (k * 96, 330), (k * 94, 220), (k * 98, 170)]), HAIR)
    # the fringe: swept to her right, pointed strands that stop above the eyebrows
    tips = [(-104, 196), (-96, 150), (-80, 168), (-66, 128), (-46, 162), (-28, 120), (-6, 156), (16, 116), (40, 150),
            (60, 112), (82, 142), (100, 122), (106, 186)]
    lay.fill(P([(-112, 110), (-60, 70), (20, 64), (100, 84), (118, 120)] + tips[::-1]), HAIR, smooth=False)
    sheen = (58, 54, 66)                                               # strand lines and the shine on the crown
    lay.stroke(P([(-70, 62), (-20, 44), (40, 46), (80, 64)]), 5 * s, sheen)
    for x0, x1 in ((-40, -58), (-6, -20), (30, 24), (64, 70)):
        lay.stroke(P([(x0 + 6, 74), (x1, 128)]), 2.2 * s, sheen)
    for k in (-1, 1):
        lay.stroke(P([(k * 110, 200), (k * 118, 330), (k * 132, 470)]), 2.2 * s, sheen)
        lay.stroke(P([(k * 102, 240), (k * 106, 360), (k * 116, 450)]), 1.8 * s, sheen)


def haru_face(lay, cx, top, expr, s=1.0):
    def X(x): return cx + x * s
    def Y(y): return top + y * s
    for k in (-1, 1):
        ex, ey = X(k * 40), Y(200)
        if expr in ('wide', 'tears', 'woke', 'choke'):
            lay.oval(ex, ey, 20 * s, 18 * s, (236, 232, 226)); lay.dot(ex, ey, 6 * s, (12, 10, 10))
            if expr == 'tears': lay.stroke([(ex - 20 * s, ey + 4 * s), (ex + 20 * s, ey + 4 * s)], 3 * s, (190, 90, 90), taper=False)   # red rims
            lay.stroke([(ex - 22 * s, ey - 26 * s), (ex + 20 * s, ey - 32 * s)][::k], 4 * s, (24, 18, 18))
        else:                                                                       # eyes closed
            lay.stroke([(ex - 18 * s, ey), (ex, ey + 5 * s), (ex + 18 * s, ey)], 4 * s); lay.stroke([(ex - 20 * s, ey - 24 * s), (ex + 20 * s, ey - 22 * s)][::k], 4 * s, (24, 18, 18))
        if expr == 'tears':
            lay.stroke([(ex + k * 10 * s, ey + 16 * s), (ex + k * 14 * s, ey + 70 * s), (ex + k * 10 * s, ey + 110 * s)], 5 * s, (170, 200, 230))
    if expr in ('wide', 'woke'): lay.oval(X(0), Y(304), 14 * s, 18 * s, (50, 16, 18))
    elif expr == 'tears': lay.stroke([(X(-24), Y(306)), (X(0), Y(298)), (X(24), Y(306))], 4 * s, (110, 50, 50))
    elif expr == 'choke': lay.oval(X(0), Y(306), 26 * s, 34 * s, (40, 12, 14))
    else: lay.stroke([(X(-20), Y(302)), (X(20), Y(302))], 3 * s, (110, 70, 62))


# ---------------------------------------------------------------- 1. the room, from her pillow (the statue's places)
@piece_set
def room():
    cv = background((10, 12, 20), (16, 16, 22), 11)
    pcs = {}
    w = Layer(12)                                                   # wall, floor, the door to the hallway, the window
    w.fill([(-20, -20), (1100, -20), (1100, 1180), (-20, 1180)], (34, 36, 48), smooth=False)
    w.fill([(-20, 1180), (1100, 1180), (1100, 1960), (-20, 1960)], (40, 32, 28), smooth=False)
    for i in range(9): w.stroke([(-20 + i * 140, 1180), (-300 + i * 200, 1960)], 2, (28, 22, 20), smooth=False, taper=False)
    w.fill([(600, 420), (860, 420), (860, 1190), (600, 1190)], (8, 8, 10), smooth=False)          # the open door: black hallway
    w.fill([(640, 1060), (820, 1060), (860, 1190), (600, 1190)], (16, 16, 20), smooth=False)       # hallway floor
    for x in (590, 870): w.stroke([(x, 410), (x, 1195)], 12, (60, 54, 50), smooth=False, taper=False)
    w.stroke([(590, 410), (870, 410)], 12, (60, 54, 50), smooth=False, taper=False)
    w.fill([(90, 380), (400, 380), (400, 800), (90, 800)], (60, 74, 110), smooth=False)           # the window, moonlit
    w.stroke([(245, 380), (245, 800)], 8, (30, 30, 40), smooth=False, taper=False); w.stroke([(90, 590), (400, 590)], 8, (30, 30, 40), smooth=False, taper=False)
    w.light(oval=(245, 590, 180, 230), k=(1.5, 1.6, 1.8), blur=40)
    w.light([(90, 800), (400, 800), (700, 1500), (100, 1500)], k=(1.35, 1.4, 1.6), blur=60)       # the moonlight on the floor
    w.vgrad(0, 1960, (1.0, 1.0, 1.05), (0.7, 0.7, 0.75))
    pcs['wall'] = (w, dict(cut=False))
    s = Layer(20); statue_body(s, 540, 1500); pcs['statue'] = (s, dict(rim_rgb=(170, 166, 156)))
    b = Layer(30)                                                    # her blanket running down to the footboard
    b.fill([(-20, 1960), (-20, 1500), (120, 1330), (960, 1330), (1100, 1500), (1100, 1960)], BLANKET)
    for i in range(6): b.stroke([(160 + i * 150, 1340), (80 + i * 190, 1960)], 3, (46, 52, 74))
    b.fill([(60, 1240), (1020, 1240), (1040, 1340), (40, 1340)], WOOD, smooth=False)               # the footboard
    b.stroke([(60, 1240), (1020, 1240)], 5, (100, 76, 58), smooth=False, taper=False)
    b.light([(100, 1340), (500, 1340), (300, 1960), (-20, 1960)], k=(1.25, 1.3, 1.45), blur=60)
    b.vgrad(1240, 1960, (1.0, 1.0, 1.0), (0.55, 0.55, 0.6))
    pcs['bed'] = (b, dict(rim_rgb=(80, 84, 100)))
    hd = Layer(31)                                                   # its hand flat on the blanket
    hd.capsule((700, 1240), (610, 1520), 60, 52, STONE)
    hd.oval(600, 1580, 120, 86, STONE)
    for j, a in enumerate((-0.5, -0.17, 0.17, 0.5)):
        hd.capsule((600 + 90 * math.sin(a), 1600), (600 + 210 * math.sin(a) * 1.3, 1600 + 150 * math.cos(a)), 26, 20, STONE)
    hd.capsule((690, 1560), (790, 1650), 24, 20, STONE)
    pits(hd, (380, 1240, 860, 1780), 120, 33); hd.shade([(640, 1240), (760, 1240), (720, 1700), (620, 1700)], (0.7, 0.7, 0.78), 20)
    pcs['hand'] = (hd, dict(rim_rgb=(170, 166, 156)))
    return cv, pcs


# ---------------------------------------------------------------- 2. Haru sitting up in bed
@piece_set
def haru():
    cv = background((12, 12, 20), (18, 18, 24), 41)
    pcs = {}
    w = Layer(42)                                                    # the headboard and the pillow, the moon from the left
    w.fill([(140, 760), (940, 760), (940, 1960), (140, 1960)], WOOD, smooth=False)
    w.fill([(220, 860), (860, 860), (900, 1180), (180, 1180)], SHEET)
    w.light([(-20, 0), (500, 0), (400, 1960), (-20, 1960)], k=(1.2, 1.3, 1.5), blur=80)
    pcs['back'] = (w, dict(cut=False))
    p = Layer(43); haru_head(p, 540, 560); pcs['body'] = (p, dict(rim_rgb=(90, 84, 80)))
    for e in ('wide', 'tears', 'shut', 'woke'):
        f = Layer(44 + len(pcs)); haru_face(f, 540, 560, e); pcs['f_' + e] = (f, dict(cut=False, wash=0.03, pool=0))
    b = Layer(50)                                                     # the blanket pulled up to her chest, her hands gripping it
    b.fill([(-20, 1960), (-20, 1360), (300, 1300), (780, 1300), (1100, 1360), (1100, 1960)], BLANKET)
    for i in range(5): b.stroke([(120 + i * 200, 1320), (60 + i * 240, 1960)], 3, (46, 52, 74))
    for hx in (420, 660): b.oval(hx, 1310, 46, 32, SKIN)
    b.vgrad(1300, 1960, (1.0, 1.0, 1.0), (0.6, 0.6, 0.65))
    pcs['blanket'] = (b, dict(rim_rgb=(80, 84, 100)))
    return cv, pcs


# ---------------------------------------------------------------- 3. the phone on the bedside table
@piece_set
def phone():
    cv = background((8, 8, 12), (12, 12, 16), 61)
    pcs = {}
    t = Layer(62)                                                     # the table top, a glass of water
    t.fill([(-20, 1380), (1100, 1300), (1100, 1960), (-20, 1960)], WOOD, smooth=False)
    t.fill([(800, 1000), (940, 1000), (930, 1330), (810, 1330)], (60, 70, 90))
    t.light([(800, 1000), (840, 1000), (830, 1330), (810, 1330)], k=(1.6, 1.6, 1.8), blur=8)
    pcs['table'] = (t, dict(cut=False))
    ph = Layer(63)                                                    # the phone on its side, propped against a book
    ph.fill([(220, 440), (760, 440), (760, 1420), (220, 1420)], (14, 14, 16), smooth=False)
    ph.stroke([(220, 440), (760, 440), (760, 1420), (220, 1420), (220, 440)], 10, (60, 60, 66), smooth=False, taper=False)
    ph.fill([(160, 1250), (820, 1250), (840, 1420), (140, 1420)], (90, 30, 30), smooth=False)     # the book
    pcs['phone'] = (ph, dict(rim_rgb=(50, 50, 56)))
    sc = Layer(64)                                                    # the screen: the camera's grey-green night view of it
    sc.fill([(250, 480), (730, 480), (730, 1240), (250, 1240)], (60, 80, 64), smooth=False)
    sc.fill([(250, 1000), (730, 1000), (730, 1240), (250, 1240)], (46, 62, 50), smooth=False)
    statue_body(sc, 500, 1080, 520)
    sc.oval(290, 520, 12, 12, (220, 40, 40))                         # REC
    sc.vgrad(480, 1240, (1.2, 1.3, 1.15), (0.9, 1.0, 0.9))
    pcs['scr_cam'] = (sc, dict(cut=False, wash=0.02, pool=0))
    lo = Layer(65)                                                    # the screen: battery low
    lo.fill([(250, 480), (730, 480), (730, 1240), (250, 1240)], (10, 10, 12), smooth=False)
    lo.stroke([(390, 760), (570, 760), (570, 860), (390, 860), (390, 760)], 8, (200, 200, 206), smooth=False, taper=False)
    lo.fill([(570, 790), (590, 790), (590, 830), (570, 830)], (200, 200, 206), smooth=False)
    lo.fill([(400, 770), (412, 770), (412, 850), (400, 850)], (230, 40, 40), smooth=False)
    pcs['scr_low'] = (lo, dict(cut=False, wash=0.02, pool=0))
    hd = Layer(66)                                                    # her hand letting go of it
    hd.capsule((-60, 1500), (230, 1180), 70, 56, YEL)
    hd.oval(250, 1150, 70, 60, SKIN)
    for j in range(3): hd.capsule((250, 1120 + j * 30), (320, 1110 + j * 30), 16, 14, SKIN)
    pcs['hand'] = (hd, dict(rim_rgb=(90, 84, 80)))
    return cv, pcs


# ---------------------------------------------------------------- 4. the end: her face in the dark, its hand on her neck
@piece_set
def neck():
    cv = background((4, 4, 8), (8, 8, 12), 81)
    pcs = {}
    sh = Layer(82)                                                    # its head, right behind her
    sh.oval(760, 560, 230, 290, STONE); pits(sh, (520, 260, 1000, 860), 200, 83)
    painted_face(sh, 760, 560, 2.2)
    sh.shade(oval=(860, 600, 200, 320), k=(0.55, 0.55, 0.62), blur=60)
    pcs['head'] = (sh, dict(rim_rgb=(150, 146, 140)))
    p = Layer(84); haru_head(p, 460, 380, 1.6); pcs['body'] = (p, dict(rim_rgb=(90, 84, 80)))
    for e in ('woke', 'choke'):
        f = Layer(85 + len(pcs)); haru_face(f, 460, 380, e, 1.6); pcs['f_' + e] = (f, dict(cut=False, wash=0.03, pool=0))
    g = Layer(90)                                                     # the stone fingers closing round her throat
    for j in range(4):
        y = 980 + j * 44; g.capsule((900, y - 20), (330 + j * 12, y + 6), 24, 20, STONE)
    g.capsule((1100, 1100), (880, 1020), 70, 60, STONE)
    pits(g, (300, 940, 1100, 1160), 160, 91); g.shade([(300, 1060), (1100, 1080), (1100, 1180), (300, 1180)], (0.6, 0.6, 0.68), 20)
    pcs['grip'] = (g, dict(rim_rgb=(170, 166, 156)))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
