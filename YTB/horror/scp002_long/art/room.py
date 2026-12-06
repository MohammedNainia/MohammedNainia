"""Concept paintings for SCP-002 THE LIVING ROOM (long-form, 16:9, paper cut-out look, the Shorts' finish).
    py room.py [inside outside]  ->  out/concept_inside.jpg, out/concept_outside.jpg, out/concepts_sheet.jpg
INSIDE : the flat. Walls of skin with veins, faces pressed into the back wall from behind, a window with a view that cannot
         exist, hair curtains, a bone armchair (ribs, femurs, vertebrae), a hair rug in every hair colour, two skin lamps,
         a bone TV with a radio on top, three skin-bound books, four children's toys, a plant of pale fingers, the iron
         hatch scratched from the inside.
OUTSIDE: the containment room. The tumour (60 m3), the iron hatch, thick power cables plugged in, a blast door, hazard
         lines, two researchers in hazmat suits holding hands for scale."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
A1 = os.path.join(HERE, '..', '..', 'scp001_long', 'art'); sys.path.insert(0, A1)
import concepts as C                                                   # sets the 1920x1080 canvas
import folk
from paper import Layer, put, background, glow, finish, R, INK, SS, WS, HS, sc
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)

FLESH, FLESH_D, FLESH_L = (156, 98, 92), (104, 58, 60), (196, 140, 124)
VEIN, VEIN_L = (82, 26, 48), (120, 52, 74)
BONE, BONE_D, BONE_L = (206, 190, 156), (150, 132, 100), (232, 222, 196)
HAIRS = [(30, 24, 22), (64, 42, 30), (110, 74, 44), (186, 150, 96), (150, 146, 140), (120, 46, 30)]
ROOM_LIGHTS = [(560, 350, 260, 1.0, (255, 170, 120)), (1790, 690, 220, 0.85, (255, 170, 120)), (1124, 550, 200, 0.7, (150, 210, 190)), (800, 400, 130, 0.35, (200, 210, 255)),
               (1110, 200, 160, 0.55, (255, 220, 150)), (1300, 960, 260, 0.35, (255, 170, 140)), (960, 760, 380, 0.25, (255, 180, 150))]
ROOM_AMB = 0.24
OUT_LIGHTS = [(1060, 160, 460, 0.55, (255, 240, 230)), (1010, 560, 260, 0.35, (255, 190, 140)), (170, 60, 300, 0.7, (255, 60, 50))]
OUT_AMB = 0.42
VP = (960, 470)                                                        # the vanishing point
BW = (600, 200, 1320, 740)                                             # the back wall


# ---------------------------------------------------------------- helpers
def mask1(poly):
    m = Image.new('L', (1920, 1080), 0); ImageDraw.Draw(m).polygon(poly, fill=255); return np.asarray(m) > 0


def clip_ink(lay, poly):
    m = Image.new('L', (WS, HS), 0); ImageDraw.Draw(m).polygon(sc(poly), fill=255)
    a = np.minimum(np.asarray(lay.ink.getchannel('A')), np.asarray(m)); lay.ink.putalpha(Image.fromarray(a))


def veins(lay, poly, n, seed, w=3.4, col=VEIN, col2=VEIN_L):
    """branching veins that start inside the polygon and wander, thinner at every fork"""
    r = R(seed); m = mask1(poly); ys, xs = np.nonzero(m)
    def walk(x, y, a, w, depth):
        pts = [(x, y)]
        for _ in range(int(r.integers(6, 14))):
            a += r.normal(0, 0.32); L = r.uniform(12, 26)
            x, y = x + L * math.cos(a), y + L * math.sin(a); pts.append((x, y))
            if depth < 3 and r.random() < 0.18: walk(x, y, a + r.choice([-1, 1]) * r.uniform(0.5, 1.1), w * 0.6, depth + 1)
        lay.stroke(pts, w, col if w > 2 else col2)
    for _ in range(n):
        i = r.integers(len(xs)); walk(float(xs[i]), float(ys[i]), r.uniform(0, 2 * math.pi), w * r.uniform(0.7, 1.2), 0)
    clip_ink(lay, poly)


def pores(lay, poly, n, seed, col=(110, 66, 64)):
    r = R(seed); m = mask1(poly); ys, xs = np.nonzero(m)
    for _ in range(n):
        i = r.integers(len(xs)); lay.dot(float(xs[i]), float(ys[i]), r.uniform(0.8, 1.8), col)
    for _ in range(n // 8):                                            # a few hairs growing out of it
        i = r.integers(len(xs)); x, y = float(xs[i]), float(ys[i]); a = r.uniform(0.6, 2.4)
        lay.stroke([(x, y), (x + 9 * math.cos(a), y + 9 * math.sin(a)), (x + 16 * math.cos(a + 0.4), y + 16 * math.sin(a + 0.4))], 0.9, (40, 30, 28))
    clip_ink(lay, poly)


def face_in_wall(lay, x, y, s, scream=True):
    """a face pushed into the skin from the other side: a lit bulge, deep sockets, the skin stretched thin round it"""
    lay.light(oval=(x, y, 66 * s, 90 * s), k=(1.32, 1.22, 1.16), blur=16 * s)
    lay.shade(oval=(x + 30 * s, y + 70 * s, 70 * s, 30 * s), k=(0.55, 0.5, 0.55), blur=18 * s)     # the shadow under the chin
    lay.light(oval=(x, y - 40 * s, 40 * s, 14 * s), k=(1.18, 1.12, 1.08), blur=6 * s)                 # brow
    for k in (-1, 1): lay.shade(oval=(x + k * 23 * s, y - 16 * s, 14 * s, 11 * s), k=(0.28, 0.24, 0.3), blur=4 * s)
    lay.light(oval=(x, y + 4 * s, 7 * s, 18 * s), k=(1.2, 1.14, 1.1), blur=3 * s)
    lay.shade(oval=(x, y + 22 * s, 9 * s, 4 * s), k=(0.6, 0.55, 0.6), blur=3 * s)
    if scream: lay.shade(oval=(x, y + 50 * s, 15 * s, 26 * s), k=(0.2, 0.16, 0.2), blur=4 * s)
    else: lay.shade(oval=(x, y + 46 * s, 20 * s, 4 * s), k=(0.45, 0.4, 0.45), blur=3 * s)
    for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):                                          # stretch lines in the skin
        r0, r1 = 1.0, 1.0 + 0.35 * abs(math.sin(a * 3.1))
        lay.stroke([(x + 70 * s * r0 * math.cos(a), y + 96 * s * r0 * math.sin(a)), (x + 70 * s * r1 * math.cos(a), y + 96 * s * r1 * math.sin(a))], 1.1, (120, 64, 66))


def hand_in_wall(lay, x, y, s, ang=0.0):
    """a hand pressing out from the other side: palm and five fingers as lit bulges, shadow on their low side"""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    def bulge(pts, w):
        sh = [(px + 5 * s, py + 7 * s) for px, py in pts]
        lay.shade(pts=sh, k=(0.42, 0.36, 0.42), blur=4 * s); lay.light(pts=pts, k=(1.42, 1.3, 1.24), blur=3 * s)
    palm = [P(-30 * s, -20 * s), P(40 * s, -20 * s), P(36 * s, 30 * s), P(0, 44 * s), P(-30 * s, 30 * s)]
    bulge(palm, 1)
    for i, (dx, L) in enumerate(((-24, 50), (-9, 66), (6, 70), (21, 60), (44, 40))):
        a = P(dx * s, -16 * s); b = P((dx + (22 if i == 4 else 0)) * s, -(16 + L) * s) if i < 4 else P(64 * s, 10 * s)
        dxx, dyy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dxx, dyy) or 1; nx, ny = -dyy / L_ * 6 * s, dxx / L_ * 6 * s
        bulge([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)], 1)
        lay.stroke([b, (b[0] + dxx / L_ * 16 * s, b[1] + dyy / L_ * 16 * s)], 1.0, (110, 56, 60))        # the skin stretched past the fingertip


def bone_stick(lay, a, b, r, col=BONE):
    """a long bone: shaft and two knobbed ends"""
    lay.capsule(a, b, r, r * 0.9, col)
    for (x, y) in (a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        lay.oval(x + nx * r * 0.7, y + ny * r * 0.7, r * 1.15, r * 1.15, col); lay.oval(x - nx * r * 0.7, y - ny * r * 0.7, r * 1.15, r * 1.15, col)
    lay.stroke([a, b], 1.0, BONE_D)


def vertebrae(lay, pts, r, col=BONE):
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for t in np.linspace(0, 1, 4, endpoint=False):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            lay.oval(x, y, r * 1.25, r * 0.8, col); lay.oval(x, y, r * 0.5, r * 0.3, BONE_D)
            lay.stroke([(x - r * 1.5, y - r * 0.2), (x - r * 2.0, y + r * 0.5)], r * 0.5, col, taper=False)
            lay.stroke([(x + r * 1.5, y - r * 0.2), (x + r * 2.0, y + r * 0.5)], r * 0.5, col, taper=False)


def stitches(lay, pts, w=1.6, col=(40, 24, 24)):
    lay.stroke(pts, w * 0.8, col, taper=False)
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L * 7, (x1 - x0) / L * 7
        for t in np.linspace(0, 1, max(2, int(L / 14))):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; lay.stroke([(x - nx, y - ny), (x + nx, y + ny)], w, col, taper=False)


def lmap(lights, ambient=0.38):
    """the light over the whole canvas at 2x: ambient, plus lamp pools (x, y, radius, strength, rgb tint)"""
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32) / SS
    L = np.full((HS, WS, 3), ambient, np.float32)
    for x, y, rad, s, tint in lights:
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * rad ** 2))[..., None] * s
        L += g * np.array(tint, np.float32) / 255
    return np.clip(L, 0, 1.25)


def light_map(cv, lights, ambient=0.38): cv *= lmap(lights, ambient)


# ---------------------------------------------------------------- INSIDE
def inside(faces=True):
    cv = background((60, 34, 36), (40, 24, 26), 21, blotch=0.1)
    x0, y0, x1, y1 = BW
    left = [(-20, -20), (x0, y0), (x0, y1), (-20, 1100)]; right = [(1940, -20), (x1, y0), (x1, y1), (1940, 1100)]
    ceil = [(-20, -20), (1940, -20), (x1, y0), (x0, y0)]; floor = [(-20, 1100), (x0, y1), (x1, y1), (1940, 1100)]
    back = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    # floor: planks of old yellow bone, the seams running to the vanishing point
    f = Layer(30); f.fill(floor, (150, 128, 96), smooth=False)
    for i in range(-14, 15):
        bx = 960 + i * 64; f.stroke([((bx - VP[0]) * 0.27 + VP[0] + (x0 + x1) / 2 - 960, y1), (960 + i * 190, 1100)], 2.0, (96, 78, 58), taper=False)
    r = R(31)
    for _ in range(60):                                                 # cross seams, and stains
        t = r.uniform(0, 1) ** 1.6; y = y1 + (1100 - y1) * t; w = 360 + 1600 * t; x = 960 + r.uniform(-0.5, 0.5) * w
        f.stroke([(x, y), (x + r.uniform(20, 50) * (0.3 + t), y)], 1.4, (96, 78, 58), taper=False)
    f.shade(oval=(1180, 960, 130, 30), k=(0.5, 0.3, 0.3), blur=20)        # an old dark stain under the beanbag
    f.vgrad(y1, 1080, 0.7, 1.0)
    put(cv, f, shadow=None, cut=False, wash=0.1, pool=0)

    # walls and ceiling of skin
    for poly, seed, base, k0, k1 in ((ceil, 40, FLESH_D, 0.55, 0.8), (left, 41, FLESH, 0.7, 0.95), (right, 42, FLESH, 0.7, 0.95), (back, 43, FLESH, 1.0, 1.0)):
        w = Layer(seed); w.fill(poly, base, smooth=False)
        pores(w, poly, 900 if poly is not back else 500, seed + 100)
        veins(w, poly, 26 if poly is not back else 18, seed + 200)
        if poly is left: w.hatch(pts=[(-20, -20), (300, 100), (300, 960), (-20, 1100)], strength=0.18, gap=9); w.shade(pts=[(-20, -20), (200, 60), (200, 1000), (-20, 1100)], k=(0.55, 0.5, 0.55), blur=60)
        if poly is right: w.shade(pts=[(1940, -20), (1720, 60), (1720, 1000), (1940, 1100)], k=(0.55, 0.5, 0.55), blur=60)
        if poly is back and faces:
            for fx, fy, s, scr in ((700, 640, 0.9, True), (1000, 270, 0.75, False), (1240, 330, 1.0, True), (640, 300, 0.6, False)):
                face_in_wall(w, fx, fy, s, scr)
        if poly is ceil and faces: face_in_wall(w, 1180, 96, 1.5, True); face_in_wall(w, 420, 60, 0.9, False); hand_in_wall(w, 760, 110, 1.2, 2.6)
        if poly is back and faces: hand_in_wall(w, 1180, 300, 0.9, 0.2); face_in_wall(w, 960, 560, 0.7, True)
        if poly is right and faces:
            face_in_wall(w, 1460, 300, 1.25, True); hand_in_wall(w, 1700, 500, 1.4, 0.3); hand_in_wall(w, 1390, 640, 1.0, -0.2)
        if poly is left and faces: face_in_wall(w, 420, 400, 1.3, True); hand_in_wall(w, 240, 560, 1.5, -0.4)
        put(cv, w, shadow=None, cut=False, wash=0.12, pool=0)
    # the room's corners: soft dark creases, like folds of skin
    cr_ = Layer(44)
    for a, b in (((x0, y0), (-20, -20)), ((x1, y0), (1940, -20)), ((x0, y1), (-20, 1100)), ((x1, y1), (1940, 1100)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
        cr_.stroke([a, ((a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2 + 4), b], 6, (60, 30, 34))
    put(cv, cr_, shadow=None, cut=False, wash=0, pool=0)

    wet = Layer(45); r = R(45)
    for _ in range(220):
        x, y = r.uniform(0, 1920), r.uniform(0, 1000)
        if y > 740 + abs(x - 960) * 0.0 and 600 < x < 1320 and y > 740: continue
        wet.stroke([(x, y), (x + r.uniform(2, 7), y + r.uniform(-1, 3))], r.uniform(0.8, 1.4), (214, 170, 160))
    clip_ink(wet, [(-20, -20), (1940, -20), (1940, 1100), (1320, 740), (600, 740), (-20, 1100)])
    for _ in range(14):                                                 # slow drips running down the walls
        x = r.choice([r.uniform(20, 560), r.uniform(1360, 1900), r.uniform(620, 1300)]); y = r.uniform(80, 400); L = r.uniform(80, 260)
        wet.stroke([(x, y), (x + r.normal(0, 2), y + L * 0.5), (x + r.normal(0, 3), y + L)], r.uniform(2.0, 3.4), (120, 30, 40)); wet.dot(x, y + L, 3.4, (120, 30, 40))
    put(cv, wet, shadow=None, cut=False, wash=0, pool=0)
    tth = Layer(46); r = R(46)
    gum = (130, 52, 60)
    for (ax_, ay_), (bx_, by_), s0, s1 in (((600, 740), (1320, 740), 1.0, 1.0), ((600, 740), (-40, 1112), 1.0, 2.6), ((1320, 740), (1960, 1112), 1.0, 2.6)):
        tth.stroke([(ax_, ay_ - 8 * s0), (bx_, by_ - 8 * s1)], 14 * (s0 + s1) / 2, gum, taper=False)
        t = 0.0
        while t < 1:
            sz = s0 + (s1 - s0) * t; x, y = ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t
            w_ = 7 * sz * r.uniform(0.8, 1.3); h_ = 11 * sz * r.uniform(0.8, 1.4)
            col = BONE_L if r.random() < 0.75 else ((196, 170, 110) if r.random() < 0.7 else (80, 66, 50))
            tth.fill([(x - w_, y - h_ * 1.2), (x + w_, y - h_ * 1.2), (x + w_ * 0.9, y - 2), (x, y + h_ * 0.2), (x - w_ * 0.9, y - 2)], col)
            t += (2.2 * w_) / math.hypot(bx_ - ax_, by_ - ay_)
    put(cv, tth, rim_rgb=(90, 50, 50), shadow=(2, 3), wash=0.03)
    dg = Layer(47); r = R(47)                                          # drag marks: from the hatch, under the beanbag, to the rug
    for k in range(5):
        o = (k - 2) * 9; pts = [(1500 + o, 860), (1420 + o, 905 + o * 0.3), (1250 + o, 960 + o * 0.4), (1060 + o, 990 + o * 0.5)]
        for i in range(len(pts) - 1):
            if r.random() < 0.85: dg.stroke([pts[i], pts[i + 1]], r.uniform(3, 6) if k in (0, 4) else r.uniform(1, 2.4), (150, 34, 40))
    for _ in range(6):
        x, y = r.uniform(1100, 1480), r.uniform(940, 1000); dg.stroke([(x, y), (x + 30, y - 10)], 1.2, (70, 16, 20))
    put(cv, dg, shadow=None, cut=False, wash=0.05, pool=0)

    # the window: a view that cannot exist (a quiet street at dusk), a frame of finger bones, curtains of hair
    wx0, wy0, wx1, wy1 = 690, 290, 900, 500
    v = Layer(50); v.fill([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], (150, 160, 170), smooth=False)
    v.vgrad(wy0, wy1, (0.75, 0.8, 1.0), (1.2, 0.95, 0.8))
    v.fill([(wx0, wy1), (wx0, 430), (740, 430), (740, 410), (790, 380), (840, 410), (840, 440), (wx1, 440), (wx1, wy1)], (50, 48, 58), smooth=False)
    v.fill([(805, 450), (822, 450), (822, 472), (805, 472)], (250, 220, 150), smooth=False)    # one lit window across the street
    v.stroke([(760, wy1), (760, 450)], 2, (40, 38, 46), taper=False); v.oval(760, 448, 5, 5, (255, 236, 180))
    put(cv, v, shadow=None, cut=False, wash=0.05, pool=0)
    fg = Layer(53)                                                      # someone under the street lamp, looking in
    fg.fill([(772, 500), (774, 470), (770, 462), (776, 456), (784, 456), (790, 462), (786, 470), (788, 500)], (18, 16, 20))
    fg.oval(780, 452, 6, 7, (226, 220, 210)); fg.dot(778, 451, 0.9, INK); fg.dot(783, 451, 0.9, INK)
    put(cv, fg, shadow=None, cut=False, wash=0.02, pool=0)
    glow(cv, 760, 448, 18, (255, 220, 160), 0.6)
    fr = Layer(51)
    for (a, b) in (((wx0 - 10, wy0 - 10), (wx1 + 10, wy0 - 10)), ((wx0 - 10, wy1 + 10), (wx1 + 10, wy1 + 10)),
                   ((wx0 - 10, wy0 - 10), (wx0 - 10, wy1 + 10)), ((wx1 + 10, wy0 - 10), (wx1 + 10, wy1 + 10)), (((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)), ((wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2))):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 22)
        for i in range(n):                                              # phalanges, knuckle to knuckle
            t0, t1 = i / n, (i + 0.92) / n
            bone_stick(fr, (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), 4.2)
    put(cv, fr, rim_rgb=(90, 70, 60), shadow=(3, 5), wash=0.05)
    rod = Layer(55); rod.stroke([(wx0 - 60, wy0 - 30), (wx1 + 60, wy0 - 30)], 5, BONE_D, taper=False); put(cv, rod, rim_rgb=(70, 50, 44), shadow=(3, 5))
    r = R(52)
    for side, xs in ((-1, np.linspace(wx0 - 56, wx0 + 30, 40)), (1, np.linspace(wx1 - 30, wx1 + 56, 40))):
        cu = Layer(52 if side < 0 else 54)
        for x in xs:
            c = HAIRS[int(r.integers(0, 3))]; pts = [(x, wy0 - 28)]
            for k in range(1, 9): pts.append((x + side * (k * 1.5) + r.normal(0, 2.5), wy0 - 28 + k * 42))
            cu.stroke(pts, r.uniform(2.0, 3.6), c)
        cu.stroke([(xs.mean() - 40, wy0 + 230), (xs.mean() + 40, wy0 + 236)], 5, (150, 40, 40))   # tied back with a red ribbon
        put(cv, cu, rim_rgb=(70, 50, 44), shadow=(4, 6), wash=0.04)

    # the TV on a low cabinet of jawbones, the radio on top, three skin books
    tv = Layer(60)
    tv.fill([(1010, 640), (1250, 640), (1262, 744), (998, 744)], BONE_D, smooth=False)
    for i in range(5): tv.stroke([(1020 + i * 50, 655), (1040 + i * 50, 735)], 3, (110, 94, 70))          # teeth set in the front
    for i in range(9): tv.oval(1022 + i * 26, 650, 6, 9, BONE_L)
    tv.fill([(1040, 470), (1220, 470), (1226, 640), (1034, 640)], (150, 132, 104))                         # yellowed bone casing
    tv.fill([(1060, 492), (1188, 492), (1192, 612), (1056, 612)], (38, 46, 42))
    tv.oval(1206, 520, 7, 7, (90, 70, 60)); tv.oval(1206, 548, 7, 7, (90, 70, 60))
    rr = R(61)
    for _ in range(260): tv.dot(rr.uniform(1062, 1188), rr.uniform(494, 610), 0.9, (120, 140, 128) if rr.random() < 0.5 else (24, 30, 28))
    tf = Layer(63)
    tf.oval(1124, 552, 28, 38, (96, 112, 104)); tf.light(oval=(1116, 538, 16, 20), k=(1.15, 1.15, 1.1), blur=6)          # a face pressed to the glass
    for k in (-1, 1): tf.oval(1124 + k * 10, 542, 7, 7, (10, 12, 12))
    tf.oval(1124, 572, 7, 11, (16, 20, 18)); tf.stroke([(1120, 556), (1124, 562), (1128, 556)], 1.2, (60, 70, 66))
    for k in (-1, 1):
        hx_, hy_ = 1124 + k * 44, 560; tf.oval(hx_, hy_, 10, 12, (96, 112, 104))
        for f in range(4): tf.capsule((hx_ - 7 + f * 4.5, hy_ - 8), (hx_ - 10 + f * 6.5, hy_ - 26 + abs(f - 1.5) * 3), 2.6, 2.2, (96, 112, 104))
    tv.shade(oval=(1124, 552, 70, 64), k=(1.25, 1.3, 1.28), blur=18)
    tv.stroke([(1090, 470), (1060, 420)], 2.4, BONE_D); tv.stroke([(1170, 470), (1206, 414)], 2.4, BONE_D)    # rabbit ears: two finger bones
    tv.fill([(1062, 420), (1170, 420), (1172, 470), (1060, 470)], (120, 84, 64), smooth=False)           # the radio, cased in leather
    for i in range(8): tv.stroke([(1072, 430 + i * 5), (1110, 430 + i * 5)], 1.0, (70, 46, 36), taper=False)
    tv.oval(1140, 446, 14, 14, BONE_L); tv.stroke([(1140, 446), (1148, 436)], 1.6, INK)
    for i, (c, h) in enumerate((((120, 70, 64), 40), ((150, 104, 86), 34), ((96, 60, 58), 44))):            # three books bound in skin
        bx = 1236 + i * 0; by = 636 - i * 12
    put(cv, tv, rim_rgb=(80, 64, 56), shadow=(5, 8))
    put(cv, tf, shadow=None, cut=False, wash=0.02, pool=0)
    bk = Layer(62)
    for i, (c, w_) in enumerate((((120, 70, 64), 74), ((158, 112, 94), 66), ((96, 58, 58), 70))):
        y = 636 - i * 14; bk.fill([(1260 - w_ / 2, y), (1260 + w_ / 2, y + 2), (1262 + w_ / 2, y + 14), (1258 - w_ / 2, y + 12)], c, smooth=False)
        bk.stroke([(1262 - w_ / 2 + 8, y + 7), (1250, y + 8)], 1.0, (60, 30, 30)); stitches(bk, [(1262, y + 3), (1262 + w_ / 2 - 6, y + 4)], 0.8)
    for i in range(6): bk.stroke([(1238 + i * 7, 590), (1240 + i * 7, 598)], 1.0, INK)                      # the unreadable title, scratched in
    put(cv, bk, rim_rgb=(80, 60, 50), shadow=(3, 5))

    # the plant: a bone pot, and leaves that are long pale fingers, reaching
    p = Layer(70); px, py = 1290, 742
    p.fill([(px - 34, py - 60), (px + 34, py - 60), (px + 26, py), (px - 26, py)], BONE, smooth=False)
    p.stroke([(px - 30, py - 50), (px + 30, py - 50)], 2, BONE_D, taper=False)
    rp = R(70)
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.28 + rp.normal(0, 0.06); L = rp.uniform(80, 140); bend = rp.uniform(-0.4, 0.4)
        pts = [(px + (i - 3) * 4, py - 58)]
        for k in range(1, 4): pts.append((pts[-1][0] + L / 3 * math.cos(a + bend * k * 0.5), pts[-1][1] + L / 3 * math.sin(a + bend * k * 0.5)))
        for j in range(3): p.capsule(pts[j], pts[j + 1], 5.6 - j * 0.9, 5.0 - j * 0.9, (210, 184, 164))
        ex, ey = pts[-1]; p.oval(ex, ey, 3.6, 4.2, (236, 220, 206))                                           # the nail
        for j in (1, 2): p.stroke([(pts[j][0] - 4, pts[j][1]), (pts[j][0] + 4, pts[j][1])], 0.9, (140, 110, 96))
    put(cv, p, rim_rgb=(80, 60, 50), shadow=(4, 7))

    # lamp 1: tall floor lamp, a spine for a stand, a shade of stretched skin lit from inside
    lp = Layer(80); lx, ly = 560, 820
    vertebrae(lp, [(lx, ly), (lx + 4, 600), (lx, 400)], 6)
    lp.fill([(lx - 54, 400), (lx + 54, 400), (lx + 34, 300), (lx - 34, 300)], (238, 172, 132), smooth=False)
    veins(lp, [(lx - 54, 400), (lx + 54, 400), (lx + 34, 300), (lx - 34, 300)], 6, 81, w=2.2, col=(150, 50, 50), col2=(170, 80, 70))
    lp.fill([(lx - 40, ly), (lx + 40, ly), (lx + 30, ly - 14), (lx - 30, ly - 14)], BONE_D, smooth=False)
    stitches(lp, [(lx - 50, 398), (lx - 32, 302)], 1.0); stitches(lp, [(lx + 50, 398), (lx + 32, 302)], 1.0)
    put(cv, lp, rim_rgb=(80, 60, 50), shadow=(5, 9))

    # the throw rug: braided hair in every colour, round and round
    rg = Layer(90); r = R(90); cx, cy = 900, 900
    rg.oval(cx, cy, 420, 112, (70, 50, 40))
    for ring in range(26):
        t = ring / 26; rx, ry = 420 * (1 - t), 112 * (1 - t); c = HAIRS[ring % len(HAIRS)]
        n = int(40 + 120 * (1 - t))
        for i in range(n):
            a0 = i / n * 2 * math.pi; a1 = a0 + 2 * math.pi / n * 1.3
            rg.stroke([(cx + rx * math.cos(a0), cy + ry * math.sin(a0)), (cx + (rx - 6) * math.cos((a0 + a1) / 2), cy + (ry - 2) * math.sin((a0 + a1) / 2)),
                       (cx + rx * math.cos(a1), cy + ry * math.sin(a1))], r.uniform(2.0, 3.4), c)
    for i in range(60):                                                 # loose strands at the edge
        a = r.uniform(0, 2 * math.pi); x, y = cx + 420 * math.cos(a), cy + 112 * math.sin(a)
        rg.stroke([(x, y), (x + 30 * math.cos(a) + r.normal(0, 8), y + 10 * math.sin(a) + r.normal(0, 4))], 1.2, HAIRS[r.integers(0, 6)])
    put(cv, rg, rim_rgb=(60, 44, 36), shadow=(3, 6), wash=0.04)

    # four children's toys on the rug: a stitched skin bear with teeth for eyes, a doll with real hair, a ball, a block
    ty = Layer(101)
    bx, by = 760, 880                                                   # the bear
    ty.oval(bx, by, 34, 40, (176, 122, 104)); ty.oval(bx, by - 52, 28, 26, (176, 122, 104))
    for k in (-1, 1): ty.oval(bx + k * 22, by - 74, 10, 10, (176, 122, 104)); ty.oval(bx + k * 30, by + 10, 12, 18, (176, 122, 104)); ty.oval(bx + k * 18, by + 40, 14, 10, (176, 122, 104))
    for k in (-1, 1): ty.fill([(bx + k * 10 - 4, by - 58), (bx + k * 10 + 4, by - 58), (bx + k * 10 + 3, by - 47), (bx + k * 10 - 3, by - 47)], BONE_L)   # two molars
    stitches(ty, [(bx, by - 30), (bx, by + 30)], 1.2); ty.stroke([(bx - 8, by - 40), (bx + 8, by - 40)], 1.4, INK)
    put(cv, ty, rim_rgb=(80, 60, 50), shadow=(3, 6)); ty = Layer(102)
    dx, dy = 1030, 870                                                  # the doll, face down, real hair
    ty.oval(dx, dy, 18, 40, (110, 90, 120)); ty.oval(dx, dy - 50, 20, 20, (230, 210, 196))
    for i in range(18): ty.stroke([(dx - 16 + i * 2, dy - 66), (dx - 30 + i * 3, dy - 20 + (i % 3) * 6)], 1.4, HAIRS[3])
    ty.oval(dx - 4, dy - 48, 4, 3, INK)
    put(cv, ty, rim_rgb=(80, 60, 50), shadow=(3, 6)); ty = Layer(103)
    ty.oval(1120, 920, 22, 22, (170, 60, 50)); ty.stroke([(1100, 914), (1140, 914)], 2, (210, 190, 160))       # the ball
    put(cv, ty, rim_rgb=(80, 60, 50), shadow=(3, 6)); ty = Layer(104)
    ty.fill([(880, 930), (924, 926), (928, 964), (882, 968)], (196, 176, 130), smooth=False)                    # the block
    put(cv, ty, rim_rgb=(80, 60, 50), shadow=(3, 6))

    # the armchair of bone, back to us, facing the TV: ribs for a backrest, femur legs, vertebra arms, a skin cushion
    ch = Layer(110); ax, ay = 340, 640
    ch.fill([(ax - 150, ay + 160), (ax + 150, ay + 160), (ax + 170, ay + 250), (ax - 170, ay + 250)], (180, 124, 110))
    stitches(ch, [(ax - 140, ay + 200), (ax + 140, ay + 204)], 1.3); ch.oval(ax + 40, ay + 222, 5, 3, (90, 50, 50))   # a navel
    for sx in (-150, 150): bone_stick(ch, (ax + sx, ay + 250), (ax + sx * 1.05, ay + 400), 11)
    vertebrae(ch, [(ax, ay - 160), (ax, ay + 170)], 9)
    for i in range(7):
        y = ay - 140 + i * 42; w_ = 150 - abs(i - 3) * 12
        for k in (-1, 1): ch.stroke([(ax, y), (ax + k * w_ * 0.7, y - 22), (ax + k * w_, y + 26)], 13 - abs(i - 3), BONE)
    for k in (-1, 1): vertebrae(ch, [(ax + k * 180, ay + 60), (ax + k * 186, ay + 180)], 7)
    ch.shade(pts=[(ax - 190, ay + 40), (ax - 60, ay + 40), (ax - 60, ay + 420), (ax - 190, ay + 420)], k=(0.7, 0.68, 0.72), blur=30)
    put(cv, ch, rim_rgb=(90, 70, 60), shadow=(8, 12))

    # the beanbag: a sack of skin, sagging, stitched, a few hairs, one closed slit that might be an eye
    bb = Layer(120); bx, by = 1560, 900
    bb.fill([(bx - 190, by + 110), (bx - 210, by + 10), (bx - 140, by - 90), (bx - 20, by - 120), (bx + 120, by - 90), (bx + 200, by), (bx + 190, by + 110)], (172, 112, 100))
    bb.shade(oval=(bx + 20, by - 20, 110, 50), k=(0.7, 0.62, 0.64), blur=30)
    bb.light(oval=(bx - 90, by - 50, 80, 50), k=(1.15, 1.1, 1.05), blur=20)
    stitches(bb, [(bx - 150, by - 40), (bx - 40, by - 100), (bx + 100, by - 70), (bx + 170, by + 20)], 1.4)
    bb.oval(bx - 30, by + 40, 6, 4, (100, 54, 52))
    veins(bb, [(bx - 180, by + 100), (bx - 190, by + 10), (bx - 130, by - 80), (bx + 110, by - 80), (bx + 180, by), (bx + 180, by + 100)], 7, 121, w=2.4)
    put(cv, bb, rim_rgb=(90, 64, 56), shadow=(6, 10))
    bb = Layer(122)
    ex_, ey_ = bx + 70, by + 10
    bb.fill([(ex_ - 40, ey_), (ex_ - 14, ey_ - 14), (ex_ + 16, ey_ - 14), (ex_ + 40, ey_), (ex_ + 14, ey_ + 12), (ex_ - 14, ey_ + 12)], (222, 206, 192))
    for a in (-0.4, 0.3, 2.8, 3.5): bb.stroke([(ex_ + 30 * math.cos(a), ey_ + 8 * math.sin(a)), (ex_ + 16 * math.cos(a), ey_ + 4 * math.sin(a))], 0.9, (180, 40, 40))
    bb.oval(ex_ - 8, ey_ - 1, 11, 11, (70, 90, 70)); bb.oval(ex_ - 8, ey_ - 1, 5, 5, (8, 6, 6)); bb.dot(ex_ - 11, ey_ - 4, 1.6, (255, 250, 240))
    bb.stroke([(ex_ - 42, ey_), (ex_ - 14, ey_ - 16), (ex_ + 16, ey_ - 16), (ex_ + 42, ey_)], 2.4, (60, 28, 30))
    for i in range(9): bb.stroke([(ex_ - 30 + i * 7.5, ey_ - 15 + abs(i - 4) * 1.5), (ex_ - 34 + i * 8.5, ey_ - 24 + abs(i - 4) * 1.5)], 1.0, (30, 20, 20))
    put(cv, bb, shadow=None, cut=False, wash=0.02, pool=0)

    # lamp 2: a small table lamp on a vertebra stool next to the beanbag
    l2 = Layer(130); lx, ly = 1790, 760
    vertebrae(l2, [(lx, ly + 140), (lx, ly - 30)], 5)
    l2.fill([(lx - 46, ly - 30), (lx + 46, ly - 30), (lx + 30, ly - 110), (lx - 30, ly - 110)], (238, 172, 132), smooth=False)
    veins(l2, [(lx - 46, ly - 30), (lx + 46, ly - 30), (lx + 30, ly - 110), (lx - 30, ly - 110)], 5, 131, w=2.0, col=(150, 50, 50), col2=(170, 80, 70))
    put(cv, l2, rim_rgb=(80, 60, 50), shadow=(5, 9))

    # the iron hatch, on the right wall, round, in perspective; deep scratches round it, from the inside
    h = Layer(140); hx, hy = 1520, 560
    h.oval(hx, hy, 70, 150, (70, 68, 66)); h.oval(hx, hy, 56, 128, (96, 92, 86))
    for a in np.linspace(0, 2 * math.pi, 18, endpoint=False): h.oval(hx + 63 * math.cos(a), hy + 139 * math.sin(a), 3.2, 4.4, (140, 134, 124))
    h.shade(oval=(hx + 20, hy + 20, 60, 140), k=(0.6, 0.6, 0.62), blur=20)
    rh = R(141)
    for i in range(7):                                                  # fingernail scratches, in fours, on the iron
        sx = hx + rh.uniform(-40, 30); sy = hy + rh.uniform(-60, 90); L = rh.uniform(40, 80)
        for j in range(4): h.stroke([(sx + j * 6, sy), (sx + j * 6 + 6, sy + L * 0.5), (sx + j * 6 + 4, sy + L)], 1.6, (176, 150, 140))
    for i in range(5): h.stroke([(hx - 50 + i * 22, hy + 150), (hx - 52 + i * 22 + rh.normal(0, 4), hy + 230)], 2.2, (110, 30, 36))   # old streaks under it
    put(cv, h, rim_rgb=(50, 46, 44), shadow=(4, 7))
    hw = Layer(142)                                                     # the wheel, on its own so it can turn
    hw.oval(hx, hy, 8, 16, (50, 46, 44))
    for a in np.linspace(0, math.pi, 3, endpoint=False):
        hw.stroke([(hx + 34 * math.cos(a), hy + 76 * math.sin(a)), (hx - 34 * math.cos(a), hy - 76 * math.sin(a))], 5, (60, 56, 52), taper=False)
    hw.stroke([(hx + 34 * math.cos(t), hy + 76 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 30)], 5, (60, 56, 52), taper=False)
    put(cv, hw, rim_rgb=(50, 46, 44), shadow=(2, 3))

    cd = Layer(150); cx_, top_ = 1110, -10
    pts = [(cx_, top_), (cx_ + 6, 60), (cx_ - 4, 120), (cx_, 176)]
    cd.stroke(pts, 9, (150, 90, 88)); cd.stroke(pts, 3, (190, 130, 120))
    for t in np.linspace(0.05, 0.95, 12):
        y = top_ + 186 * t; cd.stroke([(cx_ - 6, y), (cx_ + 6, y + 3)], 1.4, (100, 50, 54))
    cd.oval(cx_, 196, 14, 18, (250, 230, 170))
    for k in range(5): cd.stroke([(cx_, 176), (cx_ - 22 + k * 11, 196), (cx_ - 10 + k * 5, 222)], 2.6, BONE)
    put(cv, cd, rim_rgb=(80, 60, 50), shadow=(5, 9))

    # light: dim room, a sick warm pool from each lamp, cold flicker from the TV
    light_map(cv, ROOM_LIGHTS, ambient=ROOM_AMB)
    glow(cv, 560, 350, 70, (255, 190, 130), 0.55); glow(cv, 1790, 690, 60, (255, 190, 130), 0.5); glow(cv, 1124, 550, 60, (170, 230, 210), 0.35); glow(cv, 1110, 198, 40, (255, 230, 160), 0.6)
    return cv


# ---------------------------------------------------------------- OUTSIDE
def outside():
    cv = background((78, 80, 82), (52, 52, 54), 201, blotch=0.12)
    HZ_ = 760
    wall = Layer(210)                                                   # concrete walls, panel seams, a blast door at left
    wall.fill([(-20, -20), (1940, -20), (1940, HZ_), (-20, HZ_)], (96, 98, 98), smooth=False)
    for x in range(80, 1920, 240): wall.stroke([(x, -20), (x, HZ_)], 2, (70, 72, 72), taper=False)
    for y in (240, 500): wall.stroke([(-20, y), (1940, y)], 2, (70, 72, 72), taper=False)
    wall.fill([(40, 120), (300, 120), (300, HZ_), (40, HZ_)], (120, 112, 90), smooth=False)                     # the blast door, open
    for i in range(9): wall.fill([(40 + i * 30, HZ_ - 40), (58 + i * 30, HZ_ - 40), (40 + i * 30 + 30, HZ_), (40 + i * 30 + 12, HZ_)], (30, 30, 30) if i % 2 else (210, 170, 40), smooth=False)
    wall.vgrad(0, HZ_, 0.7, 1.0)
    put(cv, wall, shadow=None, cut=False, wash=0.08, pool=0)
    fl = Layer(211); fl.fill([(-20, HZ_), (1940, HZ_), (1940, 1100), (-20, 1100)], (74, 76, 76), smooth=False)
    for i in range(40): fl.fill([(560 + i * 22, 1000), (574 + i * 22, 1000), (592 + i * 22, 1030), (578 + i * 22, 1030)], (210, 170, 40) if i % 2 else (30, 30, 30), smooth=False)
    fl.vgrad(HZ_, 1080, 0.8, 0.6)
    put(cv, fl, shadow=None, cut=False, wash=0.08, pool=0)

    # the growth: one big lumpy tumour, about 60 m3, bulging tumours on it, the iron hatch on its face
    g = Layer(220); cx, cy = 1060, 460; r = R(220)
    outline = []
    for i in range(40):
        a = i / 40 * 2 * math.pi; rad = 1 + 0.08 * math.sin(3 * a + 1) + 0.06 * math.sin(7 * a) + r.normal(0, 0.03)
        y = cy + 360 * rad * math.sin(a); y = min(y, HZ_ + 40)
        outline.append((cx + 430 * rad * math.cos(a), y))
    g.fill(outline, FLESH)
    for _ in range(14):                                                 # tumours bulging out of it
        a = r.uniform(math.pi * 1.05, math.pi * 1.95) if r.random() < 0.6 else r.uniform(0, 2 * math.pi); d = r.uniform(0.6, 0.92)
        x, y = cx + 470 * d * math.cos(a), cy + 300 * d * math.sin(a); s = r.uniform(30, 90)
        g.oval(x, y, s, s * 0.8, (170 + r.integers(-10, 10), 108, 100)); g.light(oval=(x - s * 0.3, y - s * 0.3, s * 0.5, s * 0.4), k=(1.12, 1.08, 1.04), blur=10)
        g.shade(oval=(x + s * 0.4, y + s * 0.5, s * 0.7, s * 0.3), k=(0.7, 0.62, 0.64), blur=10)
    veins(g, outline, 60, 221, w=4.0); pores(g, outline, 1500, 222)
    for fx, fy, s_, scr in ((800, 300, 1.2, True), (1300, 260, 1.0, True), (1220, 620, 0.9, False), (760, 600, 0.8, True), (1040, 200, 0.7, False)):
        face_in_wall(g, fx, fy, s_, scr)
    hand_in_wall(g, 1380, 420, 1.4, 0.5); hand_in_wall(g, 700, 440, 1.1, -0.6)
    g.shade(pts=[(cx - 500, cy + 100), (cx + 500, cy + 100), (cx + 500, HZ_ + 60), (cx - 500, HZ_ + 60)], k=(0.6, 0.5, 0.55), blur=60)
    g.light(oval=(cx - 160, cy - 180, 240, 110), k=(1.14, 1.08, 1.04), blur=50)
    # rocky shell pieces still stuck to it
    for _ in range(9):
        a = r.uniform(0, 2 * math.pi); x, y = cx + 440 * math.cos(a), cy + 280 * math.sin(a)
        if y > HZ_: continue
        s = r.uniform(30, 60); g.fill([(x + s * math.cos(t) * r.uniform(0.6, 1.0), y + s * 0.7 * math.sin(t) * r.uniform(0.6, 1.0)) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False)], (70, 64, 60), smooth=False)
    put(cv, g, rim_rgb=(120, 80, 76), shadow=(10, 16), wash=0.12)

    h = Layer(230); hx, hy = 1010, 560                                  # the hatch: iron, sunk into the flesh, the skin grown over its rim
    h.oval(hx, hy, 112, 128, (110, 66, 64)); h.oval(hx, hy, 96, 110, (70, 68, 66)); h.oval(hx, hy, 80, 92, (98, 94, 88))
    for a in np.linspace(0, 2 * math.pi, 20, endpoint=False): h.oval(hx + 88 * math.cos(a), hy + 101 * math.sin(a), 3.6, 3.6, (140, 134, 124))
    for a in np.linspace(0.3, 2.9, 7): h.stroke([(hx + 112 * math.cos(a), hy + 128 * math.sin(a)), (hx + 96 * math.cos(a + 0.05), hy + 110 * math.sin(a + 0.05))], 5, FLESH_L)   # skin creeping over the rim
    h.stroke([(hx - 60, hy + 6), (hx - 96, hy + 4)], 3, (255, 200, 140), taper=False)                         # a crack of lamp light at the seal
    h.shade(oval=(hx + 40, hy + 40, 90, 100), k=(0.65, 0.62, 0.62), blur=24)
    for k in range(4): h.stroke([(hx - 30 + k * 18, hy + 120), (hx - 32 + k * 18, hy + 160 + k * 22)], 3.4, (110, 26, 34)); h.dot(hx - 32 + k * 18, hy + 162 + k * 22, 4, (110, 26, 34))
    put(cv, h, rim_rgb=(60, 56, 54), shadow=(4, 7))
    hw = Layer(232)                                                     # the wheel, on its own so it can turn
    hw.stroke([(hx + 50 * math.cos(t), hy + 56 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 30)], 7, (56, 52, 50), taper=False)
    for a in np.linspace(0, math.pi, 3, endpoint=False): hw.stroke([(hx + 50 * math.cos(a), hy + 56 * math.sin(a)), (hx - 50 * math.cos(a), hy - 56 * math.sin(a))], 6, (56, 52, 50), taper=False)
    hw.oval(hx, hy, 10, 10, (40, 38, 36))
    put(cv, hw, rim_rgb=(60, 56, 54), shadow=(2, 3))
    pd = Layer(231); pd.oval(hx, HZ_ + 50, 120, 16, (90, 20, 28)); put(cv, pd, shadow=None, cut=False, wash=0.05, pool=0.3)
    glow(cv, hx - 80, hy + 5, 40, (255, 190, 130), 0.35)

    cb = Layer(240)                                                     # the power cables, plugged into it like cords
    for i, (sx, sy, ex, ey) in enumerate(((1940, 160, 1430, 470), (1940, 260, 1480, 560), (1940, 420, 1500, 660), (1700, 1100, 1380, 740))):
        mx, my = (sx + ex) / 2, max(sy, ey) + 90
        pts = [(sx, sy), (mx, my), (ex, ey)]; cb.stroke(pts, 22, (30, 30, 32), taper=False); cb.stroke(pts, 6, (60, 62, 66), taper=False)
        cb.oval(ex, ey, 26, 22, (150, 140, 60)); cb.oval(ex, ey, 30, 26, FLESH_D) if False else None
        for k in range(5): cb.stroke([(ex - 30 + k * 4, ey - 26 + k * 10), (ex - 60 + k * 6, ey - 40 + k * 16)], 2.4, VEIN)   # veins grown round the plug
    put(cv, cb, rim_rgb=(50, 50, 52), shadow=(6, 10))
    glow(cv, 1490, 600, 30, (255, 220, 120), 0.25)

    pp = Layer(250)                                                     # two researchers in white hazmat suits, holding hands
    for x, look, hand in ((560, (0.3, -0.1), dict(sh_l=22, el_l=0, hand_l='grip')), (700, (-0.2, -0.1), dict(sh_r=-22, el_r=0, hand_r='grip'))):
        folk.Man(x, 640, 0.2, shirt=(210, 206, 188), shirt_d=(160, 156, 140), pants=(210, 206, 188), pants_d=(160, 156, 140), boots=(200, 170, 40),
                 hair='hood', hair_c=(210, 206, 188), face='afraid', look=look, collar=False, **hand).draw(pp)
    put(cv, pp, rim_rgb=(140, 136, 124), shadow=(5, 9))

    light_map(cv, OUT_LIGHTS, ambient=OUT_AMB)
    glow(cv, 170, 60, 40, (255, 70, 60), 0.7)
    return cv


CONCEPTS = {'inside': inside, 'outside': outside}

if __name__ == '__main__':
    pick = sys.argv[1:] or list(CONCEPTS)
    for k in pick:
        print('painting', k); finish(CONCEPTS[k](), os.path.join(OUT, f'concept_{k}.jpg'), vig=0.75, sepia=0.08)
    ims = [Image.open(os.path.join(OUT, f'concept_{k}.jpg')) for k in CONCEPTS if os.path.exists(os.path.join(OUT, f'concept_{k}.jpg'))]
    if len(ims) == 2:
        S = Image.new('RGB', (1920, 540))
        for i, im in enumerate(ims): S.paste(im.resize((960, 540)), (i * 960, 0))
        S.save(os.path.join(OUT, 'concepts_sheet.jpg'), quality=90)
