"""Cut-out pieces for "Don't Stop for Her" (Aicha Kandicha), painted with the Mujina paper painter and saved as 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Sets: road (the view through the windscreen), car (Dad and Haru from the bonnet), feet (her feet in the headlights),
glass (her on the windscreen)."""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art'))
from paper import Layer, sprite, background, glow, R, INK, W, H, SS

ROOT = os.path.join(HERE, 'out', 'sprites')
HAIR = (14, 12, 14); WHITE = (220, 218, 210); YEL = (200, 154, 40); SKIN = (196, 160, 136); DADSKIN = (168, 126, 98)
RIM = (90, 84, 80); CAMEL = (150, 122, 88); CAMEL_D = (96, 74, 52)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).convert('RGBA')
    for k, (lay, kw) in pieces.items():
        im, off = sprite(lay, **kw); im.save(os.path.join(d, k + '.png')); meta[k] = off
        if not k.endswith('_alt'): sheet.alpha_composite(im, off)
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def mirror(P, cx=540): return [(2 * cx - x, y) for x, y in P]


def woman_body(lay, cx, top, bot, half=120, rgb=WHITE):
    """a tall woman in a long white dress, head covered, standing"""
    lay.fill([(cx - half * 0.55, top + 260), (cx - half * 0.5, top + 140), (cx, top + 110), (cx + half * 0.5, top + 140),
              (cx + half * 0.55, top + 260), (cx + half * 0.95, bot - 120), (cx + half * 1.1, bot), (cx - half * 1.1, bot),
              (cx - half * 0.95, bot - 120)], rgb)
    lay.oval(cx, top + 70, half * 0.42, 80, rgb)                       # the covered head
    lay.fill([(cx - 30, top + 60), (cx + 30, top + 60), (cx + 26, top + 120), (cx - 26, top + 120)], (40, 34, 34), smooth=False)  # face in shadow
    for k in range(5):
        x = cx - half * 0.6 + k * half * 0.3; lay.stroke([(x, top + 280), (x + (x - cx) * 0.35, bot - 10)], 2.0, (150, 146, 140))
    lay.vgrad(top, bot, (1.15, 1.15, 1.1), (0.75, 0.73, 0.72))


def camel_foot(lay, cx, cy, s=1.0, rgb=CAMEL, side=1):
    """a camel's foot from the front: a thin bony shank, a shaggy fetlock, two broad toes side by side, each with a black nail"""
    lay.fill([(cx - 26 * s, cy - 230 * s), (cx + 26 * s, cy - 230 * s), (cx + 30 * s, cy - 110 * s), (cx - 30 * s, cy - 110 * s)], rgb, smooth=False)
    for k in range(14):                                              # the shaggy hair at the ankle
        x = cx - 60 * s + k * 9 * s; lay.stroke([(cx + (x - cx) * 0.4, cy - 150 * s), (x + side * 6 * s, cy - 70 * s)], 3 * s, CAMEL_D)
    for t in (-1, 1):                                                # two toes, splayed
        tx = cx + t * 52 * s
        lay.fill([(tx - 60 * s, cy), (tx - 58 * s, cy - 50 * s), (tx - 30 * s, cy - 88 * s), (tx + 30 * s, cy - 88 * s),
                  (tx + 58 * s, cy - 50 * s), (tx + 60 * s, cy), (tx, cy + 10 * s)], rgb)
        lay.fill([(tx - 26 * s, cy - 84 * s), (tx, cy - 104 * s), (tx + 26 * s, cy - 84 * s), (tx, cy - 70 * s)], (26, 20, 16))   # the nail
        lay.stroke([(tx - 50 * s, cy - 6 * s), (tx, cy + 4 * s), (tx + 50 * s, cy - 6 * s)], 3 * s, CAMEL_D)
    lay.stroke([(cx, cy - 86 * s), (cx, cy + 6 * s)], 5 * s, (40, 30, 22))                      # the cleft between the toes
    lay.shade([(cx + 10 * s, cy - 230 * s), (cx + 30 * s, cy - 110 * s), (cx + 112 * s, cy), (cx + 10 * s, cy)], (0.7, 0.66, 0.66), 20 * s)


# ---------------------------------------------------------------- 1. the road through the windscreen (n1, n3, n5, n7, n9)
@piece_set
def road():
    cv = background((4, 4, 8), (10, 10, 14), 11)
    pcs = {}
    f = Layer(12)                                                   # dark fields and a line of dead trees on the horizon
    f.fill([(-20, 900), (1100, 900), (1100, 1100), (-20, 1100)], (12, 12, 14), smooth=False)
    for i in range(26):
        r = R(13 + i); x = r.uniform(-20, 1100); h = r.uniform(30, 110)
        f.stroke([(x, 905), (x + r.uniform(-6, 6), 905 - h)], 3, (8, 8, 10))
        for k in range(3): f.stroke([(x, 905 - h * (0.5 + k * 0.15)), (x + r.uniform(-30, 30), 905 - h * (0.7 + k * 0.15))], 2, (8, 8, 10))
    pcs['land'] = (f, dict(cut=False))
    rd = Layer(14)                                                  # the asphalt in the headlights, fading to black
    rd.fill([(500, 905), (580, 905), (1300, 1960), (-220, 1960)], (70, 66, 62), smooth=False)
    rd.vgrad(905, 1960, (0.15, 0.15, 0.15), (1.2, 1.15, 1.05))
    for i in range(90):
        r = R(15 + i); y = r.uniform(950, 1940); x = 540 + r.uniform(-1, 1) * (40 + (y - 905) * 0.7)
        rd.stroke([(x, y), (x + r.uniform(4, 16), y)], 1.4, (52, 50, 48))
    rd.stroke([(500, 905), (-220, 1960)], 5, (150, 146, 136), taper=False); rd.stroke([(580, 905), (1300, 1960)], 5, (150, 146, 136), taper=False)
    pcs['road'] = (rd, dict(cut=False))
    sh = Layer(16)                                                  # the gravel shoulder on the right, where she stands
    sh.fill([(580, 905), (640, 905), (1100, 1400), (1100, 1960), (1300, 1960)], (46, 42, 38), smooth=False)
    sh.vgrad(905, 1960, (0.2, 0.2, 0.2), (0.9, 0.85, 0.8))
    pcs['shoulder'] = (sh, dict(cut=False))
    w = Layer(17); woman_body(w, 540, 300, 1500, 150)               # the woman, drawn big; anim.py sets her distance
    pcs['woman'] = (w, dict(rim_rgb=(160, 156, 150)))
    for pose, ang in (('arm_up', -2.3), ('arm_mid', -1.6)):          # her waving arm, two positions
        a = Layer(18 + (pose == 'arm_mid')); x0, y0 = 610, 470; L = 330
        a.capsule((x0, y0), (x0 + math.cos(ang + math.pi) * -L * -1 if False else x0 - math.cos(ang) * -L, y0 + math.sin(ang) * L), 30, 24, WHITE)
        hx, hy = x0 - math.cos(ang) * -L, y0 + math.sin(ang) * L
        a.oval(hx, hy, 26, 30, (180, 170, 160))
        a.vgrad(100, 800, (1.1, 1.1, 1.05), (0.8, 0.78, 0.76))
        pcs[pose] = (a, dict(rim_rgb=(160, 156, 150)))
    d = Layer(19)                                                   # the car around us: dashboard, pillars, mirror
    d.fill([(-20, 1560), (300, 1500), (780, 1500), (1100, 1560), (1100, 1960), (-20, 1960)], (16, 15, 16))
    d.fill([(-20, -20), (130, -20), (60, 1560), (-20, 1560)], (14, 13, 14), smooth=False)
    d.fill(mirror([(-20, -20), (130, -20), (60, 1560), (-20, 1560)]), (14, 13, 14), smooth=False)
    d.fill([(-20, -20), (1100, -20), (1100, 160), (-20, 210)], (14, 13, 14), smooth=False)
    d.fill([(440, 160), (640, 150), (650, 230), (450, 240)], (22, 21, 24), smooth=False); d.stroke([(540, 150), (540, 120)], 8, (14, 13, 14))
    for k in range(3): d.oval(300 + k * 90, 1640, 34, 34, (30, 40, 34)); d.stroke([(300 + k * 90, 1640), (300 + k * 90 + 20, 1620)], 3, (120, 200, 140))
    d.stroke([(-20, 1560), (300, 1500), (780, 1500), (1100, 1560)], 3, (40, 38, 40))
    pcs['dash'] = (d, dict(rim_rgb=(30, 28, 30), shadow=None))
    return cv, pcs


# ---------------------------------------------------------------- 2. Dad and Haru, seen through the windscreen from the bonnet
def person(lay, cx, top, kind):
    body = YEL if kind == 'haru' else (40, 44, 56)
    sk = SKIN if kind == 'haru' else DADSKIN
    lay.fill([(cx - 230, 1960), (cx - 220, top + 470), (cx - 120, top + 400), (cx + 120, top + 400), (cx + 220, top + 470), (cx + 230, 1960)], body)
    lay.fill([(cx - 40, top + 330), (cx + 40, top + 330), (cx + 46, top + 420), (cx - 46, top + 420)], sk, smooth=False)
    if kind == 'haru':
        lay.oval(cx, top + 170, 120, 150, HAIR); lay.fill([(cx - 120, top + 170), (cx + 120, top + 170), (cx + 150, top + 520), (cx - 150, top + 520)], HAIR)
    lay.oval(cx, top + 210, 96, 124, sk)
    if kind == 'haru':
        lay.fill([(cx - 100, top + 140), (cx, top + 100), (cx + 100, top + 140), (cx + 96, top + 190), (cx, top + 170), (cx - 96, top + 190)], HAIR)
    else:
        lay.fill([(cx - 96, top + 160), (cx - 80, top + 96), (cx, top + 80), (cx + 80, top + 96), (cx + 96, top + 160), (cx, top + 130)], (24, 22, 22))
        lay.fill([(cx - 46, top + 268), (cx + 46, top + 268), (cx + 40, top + 288), (cx - 40, top + 288)], (30, 24, 22))   # moustache
    lay.vgrad(top, 1960, (0.9, 0.95, 1.0), (0.5, 0.5, 0.55))


def face(lay, cx, top, kind, expr):
    for s in (-1, 1):
        ex = cx + s * 40; ey = top + 200
        if expr in ('scared', 'shout'):                              # wide, terrified eyes
            lay.oval(ex, ey, 18, 16, (236, 232, 226)); lay.dot(ex, ey, 6, (12, 10, 10))
            lay.stroke([(ex - 22, ey - 26), (ex + 20, ey - 30)][::s], 4, (24, 18, 18))
        else:
            lay.stroke([(ex - 18, ey), (ex, ey - 6), (ex + 18, ey)], 4); lay.stroke([(ex - 20, ey - 26), (ex + 20, ey - 22)][::s], 4, (24, 18, 18))
    if expr == 'shout': lay.oval(cx, top + 300, 34, 40, (40, 12, 14)); lay.fill([(cx - 26, top + 278), (cx + 26, top + 278), (cx + 22, top + 290), (cx - 22, top + 290)], (230, 222, 210))
    elif expr == 'laugh': lay.fill([(cx - 34, top + 290), (cx + 34, top + 290), (cx + 20, top + 312), (cx - 20, top + 312)], (60, 20, 22))
    elif expr == 'scared': lay.oval(cx, top + 304, 16, 20, (50, 16, 18))
    else: lay.stroke([(cx - 24, top + 300), (cx + 24, top + 300)], 3, (110, 70, 62))


@piece_set
def car():
    cv = background((6, 6, 10), (12, 12, 16), 21)
    pcs = {}
    for kind, cx, top in (('haru', 300, 560), ('dad', 790, 480)):
        p = Layer(22 + (kind == 'dad')); person(p, cx, top, kind); pcs[kind] = (p, dict(rim_rgb=RIM))
        for expr in (('calm', 'scared') if kind == 'haru' else ('calm', 'shout', 'laugh')):
            f = Layer(30 + len(pcs)); face(f, cx, top, kind, expr); pcs[kind + '_' + expr] = (f, dict(cut=False, wash=0.03, pool=0))
    wh = Layer(40)                                                  # the wheel in Dad's hands
    wh.oval(790, 1430, 230, 120, (20, 20, 22)); wh.oval(790, 1430, 190, 90, (0, 0, 0)); wh.a.paste(0, (0, 0) + wh.a.size)
    wh.stroke([(570, 1430), (640, 1360), (790, 1330), (940, 1360), (1010, 1430), (940, 1500), (790, 1530), (640, 1500), (570, 1430)], 30, (20, 20, 22), smooth=True)
    for hx in (600, 980): wh.oval(hx, 1430, 46, 40, DADSKIN)
    pcs['wheel'] = (wh, dict(rim_rgb=(40, 38, 40)))
    fr = Layer(41)                                                  # the windscreen frame, seen from outside
    fr.fill([(-20, -20), (1100, -20), (1100, 300), (-20, 340)], (10, 10, 12), smooth=False)
    fr.fill([(-20, 1640), (1100, 1600), (1100, 1960), (-20, 1960)], (18, 18, 20), smooth=False)       # the bonnet
    fr.stroke([(-20, 1640), (1100, 1600)], 4, (60, 60, 66), taper=False)
    fr.fill([(-20, -20), (60, -20), (40, 1640), (-20, 1640)], (10, 10, 12), smooth=False); fr.fill(mirror([(-20, -20), (60, -20), (40, 1640), (-20, 1640)]), (10, 10, 12), smooth=False)
    pcs['frame'] = (fr, dict(rim_rgb=(30, 30, 34), shadow=None))
    return cv, pcs


# ---------------------------------------------------------------- 3. her feet in the headlights (n8)
@piece_set
def feet():
    cv = background((2, 2, 4), (8, 8, 10), 31)
    pcs = {}
    g = Layer(32); g.fill([(-20, 1500), (1100, 1460), (1100, 1960), (-20, 1960)], (70, 64, 58), smooth=False)
    for i in range(60): r = R(33 + i); x = r.uniform(-20, 1100); y = r.uniform(1480, 1950); g.dot(x, y, r.uniform(2, 6), (90, 84, 76))
    g.vgrad(1460, 1960, (0.7, 0.68, 0.64), (1.1, 1.06, 1.0))
    pcs['ground'] = (g, dict(cut=False))
    d = Layer(34)                                                   # the dress, from the knees down
    d.fill([(240, -20), (840, -20), (900, 900), (940, 1300), (140, 1300), (180, 900)], WHITE)
    for k in range(6): x = 260 + k * 110; d.stroke([(x, 0), (x + (x - 540) * 0.25, 1290)], 2.4, (150, 146, 140))
    d.fill([(140, 1240), (940, 1240), (940, 1300), (140, 1300)], (200, 196, 188), smooth=False)
    d.stroke([(140, 1300), (300, 1290), (540, 1310), (780, 1288), (940, 1300)], 3, (120, 30, 30))   # the hem, stained
    d.vgrad(-20, 1300, (0.6, 0.6, 0.6), (1.15, 1.12, 1.08))
    pcs['dress'] = (d, dict(rim_rgb=(170, 166, 158)))
    fe = Layer(35); camel_foot(fe, 380, 1640, 1.15, side=-1); camel_foot(fe, 720, 1660, 1.15, side=1)
    fe.vgrad(1300, 1700, (0.9, 0.88, 0.86), (1.15, 1.1, 1.05))
    pcs['feet'] = (fe, dict(rim_rgb=(120, 100, 80)))
    return cv, pcs


# ---------------------------------------------------------------- 4. her on the windscreen (n11, n12, a1)
@piece_set
def glass():
    cv = background((4, 4, 8), (12, 12, 18), 41)
    pcs = {}
    hv = Layer(42)                                                  # her camel feet on the bonnet, seen from inside
    camel_foot(hv, 330, 1520, 1.2, side=-1); camel_foot(hv, 760, 1540, 1.2, side=1)
    pcs['hooves'] = (hv, dict(rim_rgb=(120, 100, 80)))
    hr = Layer(43)                                                  # wild black hair spread on the glass
    hr.oval(540, 760, 470, 560, HAIR)
    for i in range(60):
        r = R(44 + i); a = r.uniform(0, 2 * math.pi); L = r.uniform(380, 640)
        hr.stroke([(540 + math.cos(a) * 200, 760 + math.sin(a) * 240), (540 + math.cos(a) * L, 760 + math.sin(a) * L * 1.1)], r.uniform(3, 8), HAIR)
    pcs['hair'] = (hr, dict(rim_rgb=(40, 40, 50)))
    fc = Layer(45)                                                  # her face pressed flat: grey, bloody eyes, a smile too wide
    F = [(540, 380), (720, 430), (820, 600), (840, 820), (800, 1020), (700, 1170), (540, 1230), (380, 1170), (280, 1020), (240, 820), (260, 600), (360, 430)]
    fc.fill(F, (196, 196, 190))
    fc.shade([(700, 440), (840, 700), (800, 1020), (700, 1170), (740, 820)], (0.6, 0.6, 0.66), 50)
    fc.light(oval=(540, 760, 200, 260), k=(1.08, 1.08, 1.06), blur=60)                               # flattened on the glass
    for s in (-1, 1):
        ex = 540 + s * 150; ey = 740
        fc.fill([(ex - 90, ey), (ex - 40, ey - 50), (ex + 40, ey - 52), (ex + 90, ey - 4), (ex + 40, ey + 44), (ex - 40, ey + 44)], (150, 10, 16))   # all blood
        fc.oval(ex, ey - 4, 22, 22, (8, 4, 4)); fc.dot(ex - 6, ey - 10, 4, (230, 210, 200))
        fc.stroke([(ex - 94, ey + 2), (ex - 40, ey - 54), (ex + 40, ey - 56), (ex + 94, ey - 6)], 6)
        for k in range(3): fc.stroke([(ex - 30 + k * 30, ey + 44), (ex - 34 + k * 32, ey + 160 + k * 40)], 4, (130, 8, 14))   # blood running down
        fc.stroke([(ex - 80, ey - 90), (ex, ey - 110), (ex + 80, ey - 96)][::s], 5, (30, 24, 24))
    fc.stroke([(540, 780), (548, 900), (530, 930)], 3, (130, 126, 120))
    M = [(260, 960), (360, 1040), (540, 1080), (720, 1040), (820, 960), (760, 1110), (540, 1180), (320, 1110)]   # ear to ear
    fc.fill(M, (30, 6, 8))
    for k in range(17):
        x = 300 + k * 30; y = 1000 + abs(k - 8) * -6 + 30
        fc.fill([(x, y - 20), (x + 24, y - 20), (x + 20, y + 18), (x + 4, y + 18)], (226, 220, 200), smooth=False)
    fc.stroke(M + [M[0]], 4, (80, 10, 12), smooth=False)
    pcs['face'] = (fc, dict(rim_rgb=(120, 120, 120)))
    hd = Layer(46)                                                  # her hand: a fist, raised to hit the glass
    hd.capsule((1100, 1500), (860, 1180), 80, 60, WHITE)
    hd.oval(820, 1130, 100, 90, (186, 182, 176))
    for k in range(4): hd.stroke([(750 + k * 40, 1070), (760 + k * 40, 1110)], 4, (120, 116, 110))
    hd.shade([(820, 1130), (920, 1130), (900, 1220), (800, 1210)], (0.7, 0.7, 0.75), 20)
    pcs['fist'] = (hd, dict(rim_rgb=(150, 146, 140)))
    cr = Layer(47); r = R(48)                                       # the crack
    for i in range(14):
        a = r.uniform(0, 2 * math.pi); pts = [(820, 1130)]
        for k in range(5): x, y = pts[-1]; L = r.uniform(60, 140); a += r.uniform(-0.4, 0.4); pts.append((x + math.cos(a) * L, y + math.sin(a) * L))
        cr.stroke(pts, r.uniform(2, 4), (220, 226, 236), smooth=False)
    for k in range(4): cr.stroke([(820 + 60 * math.cos(t) * (k + 1), 1130 + 60 * math.sin(t) * (k + 1)) for t in np.linspace(0, 2 * math.pi, 18)], 1.6, (200, 206, 220), smooth=False)
    pcs['crack'] = (cr, dict(cut=False, wash=0, pool=0))
    fr = Layer(49)                                                  # the car around us
    fr.fill([(-20, 1600), (300, 1540), (780, 1540), (1100, 1600), (1100, 1960), (-20, 1960)], (16, 15, 16))
    fr.fill([(-20, -20), (110, -20), (50, 1600), (-20, 1600)], (14, 13, 14), smooth=False); fr.fill(mirror([(-20, -20), (110, -20), (50, 1600), (-20, 1600)]), (14, 13, 14), smooth=False)
    fr.fill([(-20, -20), (1100, -20), (1100, 120), (-20, 160)], (14, 13, 14), smooth=False)
    pcs['dash'] = (fr, dict(rim_rgb=(30, 28, 30), shadow=None))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
