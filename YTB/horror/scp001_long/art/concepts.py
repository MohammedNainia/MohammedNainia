"""Four concept paintings of SCP-001 for the long-form video (16:9, paper cut-out look). Not for the edit: for choosing the giant.
    py concepts.py [1 2 3 4]   ->  out/concept_<n>.jpg (1920x1080) and out/concepts_sheet.jpg (all four)
1 SERAPH  : six wings (two cross over its face, two cover its feet, two spread), eyes all over the feathers, a sword of living fire
2 STATUE  : a basalt colossus, cracked, sand pouring off it, two white slits under the hood, a stone sword with molten seams
3 LIGHT   : a shape too bright to look at: wings of rays, an outline only, the burning sword the one solid thing
4 GUARDIAN: the Short's design (gold, ivory, feathered wings, halo) painted big and detailed, so the two videos match
Every frame: the desert at night, the two rivers, the gate behind it, and for scale the 1 km posts with a jeep and two men."""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HOR, 'mujina', 'art')); sys.path.insert(0, os.path.join(HOR, 'dontblink', 'art'))
import paper
paper.W, paper.H = 1920, 1080; paper.WS, paper.HS = paper.W * paper.SS, paper.H * paper.SS          # 16:9 canvas
from paper import Layer, put, background, glow, finish, R, INK
_sp = importlib.util.spec_from_file_location('gate_sets', os.path.join(HOR, 'gate', 'art', 'sets.py'))
G = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(G)                                 # the Short's Guardian
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
CX, FOOT, HZ = 960, 880, 872                     # the giant's centre line, its feet, the horizon
IVORY, GOLD, GOLD_D, RUBY = G.IVORY, G.GOLD, G.GOLD_D, G.RUBY


# ---------------------------------------------------------------- the world round it
def sky(top, bot, seed, stars=220):
    cv = background(top, bot, seed, blotch=0.12)
    st = Layer(seed + 1); r = R(seed + 2)
    for _ in range(stars): st.dot(r.uniform(0, 1920), r.uniform(0, 700), r.uniform(0.8, 2.0), (210, 214, 232))
    put(cv, st, cut=False, wash=0, pool=0)
    return cv


def gate_behind(cv, seed, glowc=(150, 255, 190)):
    """the gate, far behind it: two pillars and an arch, a crack of green garden light between the doors"""
    g = Layer(seed)
    for k in (-1, 1):
        g.fill([(CX + k * 300 - 26, HZ - 4), (CX + k * 300 + 26, HZ - 4), (CX + k * 290 + 20, HZ - 330), (CX + k * 290 - 20, HZ - 330)], (30, 26, 34), smooth=False)
    g.stroke([(CX - 320, HZ - 320), (CX - 160, HZ - 420), (CX, HZ - 446), (CX + 160, HZ - 420), (CX + 320, HZ - 320)], 26, (30, 26, 34), taper=False)
    g.fill([(CX - 270, HZ - 4), (CX - 270, HZ - 318), (CX, HZ - 400), (CX + 270, HZ - 318), (CX + 270, HZ - 4)], (24, 22, 28))
    g.stroke([(CX, HZ - 396), (CX, HZ - 6)], 3, glowc, taper=False)
    put(cv, g, shadow=None, rim_rgb=(60, 56, 70), wash=0.05)
    glow(cv, CX, HZ - 200, 160, glowc, 0.12)


def desert(cv, seed, lit=(1.0, 0.9, 0.8)):
    d = Layer(seed); r = R(seed)
    d.fill([(-20, 1100), (-20, HZ + 10), (300, HZ - 20), (700, HZ + 4), (1200, HZ - 26), (1600, HZ), (1940, HZ - 18), (1940, 1100)], (58, 46, 42))
    d.fill([(-20, 1100), (-20, HZ + 120), (520, HZ + 70), (1100, HZ + 140), (1500, HZ + 90), (1940, HZ + 150), (1940, 1100)], (44, 34, 32))
    for k, (x0, dx) in enumerate(((330, -1), (1590, 1))):                                      # the two rivers, thin, catching its light
        pts = [(x0 + dx * (40 * math.sin(i * 0.9) + i * 22), HZ + 4 + i * i * 2.2) for i in range(0, 16)]
        d.stroke(pts, 9, (40, 52, 70), taper=False); d.stroke(pts, 2.2, (150, 170, 205), taper=False)
    for _ in range(90):
        x, y = r.uniform(0, 1920), r.uniform(HZ + 30, 1080)
        d.stroke([(x, y), (x + r.uniform(30, 90), y - r.uniform(-4, 4))], 1.2, (70, 58, 52))
    d.vgrad(HZ, 1080, lit, (0.45, 0.4, 0.42))
    put(cv, d, shadow=None, cut=False, wash=0.08)


def scale_cue(cv, seed):
    """the 1 km line: a row of posts across the sand, and outside it a jeep and two men, tiny, looking up"""
    s = Layer(seed)
    for i in range(14):
        x = 120 + i * 130; y = 980 + 18 * math.sin(i * 0.7)
        s.fill([(x - 3, y), (x + 3, y), (x + 3, y - 34), (x - 3, y - 34)], (28, 22, 22), smooth=False)
        s.fill([(x - 3, y - 34), (x + 3, y - 34), (x + 3, y - 26), (x - 3, y - 26)], (190, 40, 30), smooth=False)
    jx, jy = 300, 1040
    s.fill([(jx - 56, jy), (jx - 56, jy - 24), (jx - 26, jy - 28), (jx - 14, jy - 46), (jx + 30, jy - 46), (jx + 40, jy - 28), (jx + 60, jy - 26), (jx + 60, jy)], (26, 22, 22))
    for wx in (jx - 34, jx + 38): s.oval(wx, jy, 13, 13, (14, 12, 12))
    for mx in (jx + 100, jx + 124):
        s.oval(mx, jy - 46, 6, 7, (22, 18, 18)); s.capsule((mx, jy - 40), (mx, jy - 16), 6, 5, (22, 18, 18))
        s.capsule((mx - 3, jy - 16), (mx - 4, jy), 3, 3, (22, 18, 18)); s.capsule((mx + 3, jy - 16), (mx + 4, jy), 3, 3, (22, 18, 18))
    s.stroke([(jx + 128, jy - 34), (jx + 140, jy - 52)], 2.4, (22, 18, 18))                     # one of them points up
    put(cv, s, shadow=(3, 4), rim_rgb=(80, 70, 66), wash=0.03)


def scorch(cv, seed, x=CX, y=FOOT + 6):
    s = Layer(seed)
    s.fill([(x - 260, y + 4), (x - 140, y - 8), (x + 140, y - 8), (x + 260, y + 4), (x + 140, y + 16), (x - 140, y + 16)], (20, 14, 14))
    put(cv, s, shadow=None, cut=False, wash=0.1, pool=0.4)


def figure(l, cx, top, foot, col, dark, hood=False, sk=(210, 180, 150), hands=True, lines=True):
    """a standing robed giant, head bowed, both hands on a hilt at its chest. top = top of its head"""
    h = foot - top; u = h / 8                                         # one head = u
    hy = top + u * 0.55
    if hood:
        l.fill([(cx - u * 0.75, top + u * 1.4), (cx - u * 0.7, top + u * 0.3), (cx - u * 0.3, top - u * 0.05), (cx + u * 0.3, top - u * 0.05),
                (cx + u * 0.7, top + u * 0.3), (cx + u * 0.75, top + u * 1.4)], col)
    else:
        l.oval(cx, hy + u * 0.1, u * 0.38, u * 0.5, sk); l.fill([(cx - u * 0.12, hy + u * 0.4), (cx + u * 0.12, hy + u * 0.4), (cx + u * 0.14, top + u * 1.2), (cx - u * 0.14, top + u * 1.2)], sk, smooth=False)
    sh = top + u * 1.25
    robe = [(cx - u * 0.9, sh + u * 0.15), (cx - u * 0.98, sh + u * 0.9), (cx - u * 0.9, sh + u * 2.4), (cx - u * 1.0, foot - u * 1.6),
            (cx - u * 1.3, foot - u * 0.2), (cx - u * 1.36, foot), (cx - u * 1.36, foot), (cx + u * 1.36, foot), (cx + u * 1.36, foot),
            (cx + u * 1.3, foot - u * 0.2), (cx + u * 1.0, foot - u * 1.6), (cx + u * 0.9, sh + u * 2.4), (cx + u * 0.98, sh + u * 0.9),
            (cx + u * 0.9, sh + u * 0.15), (cx + u * 0.4, sh - u * 0.08), (cx - u * 0.4, sh - u * 0.08)]
    l.fill(robe, col)
    if lines:
        for dx in (-0.8, -0.4, 0.4, 0.8): l.stroke([(cx + dx * u * 0.7, sh + u * 2.6), (cx + dx * u * 1.25, foot - 6)], max(1.6, u * 0.03), dark)
        l.stroke([(cx - u * 1.34, foot - 5), (cx + u * 1.34, foot - 5)], max(3, u * 0.08), dark, taper=False)
    for k in (-1, 1):                                                 # the arms, bent in to the hilt
        l.capsule((cx + k * u * 0.8, sh + u * 0.35), (cx + k * u * 0.95, sh + u * 1.55), u * 0.3, u * 0.25, col)
        l.capsule((cx + k * u * 0.95, sh + u * 1.55), (cx + k * u * 0.2, sh + u * 1.95), u * 0.25, u * 0.2, col)
    if hands:
        l.oval(cx - u * 0.06, sh + u * 1.92, u * 0.24, u * 0.18, sk); l.oval(cx + u * 0.06, sh + u * 2.18, u * 0.24, u * 0.18, sk)
    return dict(u=u, hilt=sh + u * 1.7, blade=sh + u * 2.4, head=(cx, hy))


def eye(l, x, y, s=1.0, ang=0.0, iris=(232, 168, 60)):
    """an almond eye laid on a feather: white, amber iris, black slit"""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    l.fill([P(-14, 0), P(-6, -7), P(6, -7), P(14, 0), P(6, 7), P(-6, 7)], (246, 238, 220))
    l.oval(*P(0, 0), 5.6 * s, 5.6 * s, iris); l.fill([P(-1.2, -5), P(1.2, -5), P(1.2, 5), P(-1.2, 5)], (12, 8, 8), smooth=False)
    l.stroke([P(-15, 0), P(-6, -8), P(6, -8), P(15, 0)], 1.4 * s, (90, 60, 40))


def fire_blade(cv, seed, x, top, bot, w=12):
    """a sword that is a flame: a white-hot core, orange tongues licking up both edges, a halo of heat"""
    glow(cv, x, (top + bot) / 2, (bot - top) * 0.45, (255, 140, 50), 0.35)
    f = Layer(seed); r = R(seed)
    f.fill([(x - w, top + 30), (x, top - 40), (x + w, top + 30), (x + w * 0.8, bot - 40), (x, bot + 6), (x - w * 0.8, bot - 40)], (255, 120, 36))
    n = int((bot - top) / 26)
    for i in range(n):
        y = bot - 30 - i * 26
        for k in (-1, 1):
            e = x + k * w * 0.8; h = r.uniform(26, 60)
            f.fill([(e, y + 10), (e + k * r.uniform(8, 18), y - 6), (e + k * 6, y - h * 0.6), (e + k * r.uniform(8, 16), y - h), (e + k * 2, y - h * 0.4)], (255, 150, 44))
    f.fill([(x - w * 0.36, top + 40), (x, top), (x + w * 0.36, top + 40), (x + w * 0.3, bot - 50), (x, bot - 10), (x - w * 0.3, bot - 50)], (255, 244, 200))
    put(cv, f, shadow=None, rim_rgb=(255, 200, 120), wash=0.02, pool=0.05)
    g = Layer(seed + 7)                                               # the guard and the grip, gold
    g.fill([(x - w * 4.5, top - 4), (x - w * 5.2, top - 16), (x + w * 5.2, top - 16), (x + w * 4.5, top - 4), (x + w, top + 6), (x - w, top + 6)], GOLD, smooth=False)
    g.fill([(x - w * 0.6, top - 16), (x + w * 0.6, top - 16), (x + w * 0.6, top - 90), (x - w * 0.6, top - 90)], (92, 62, 40), smooth=False)
    g.dot(x, top - 96, w * 1.1, GOLD); g.dot(x, top - 10, w * 0.6, RUBY)
    put(cv, g, shadow=None, rim_rgb=(255, 220, 160), wash=0.02)


# ---------------------------------------------------------------- 1 SERAPH
def leaf(l, a, b, w, col, line, n=14):
    """a long narrow wing seen flat: a leaf of feathers from a to b, chevron feather lines along it"""
    (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    side = lambda t, k: (x0 + (x1 - x0) * t + k * nx * w * math.sin(math.pi * min(1, t * 1.15)) ** 0.7,
                         y0 + (y1 - y0) * t + k * ny * w * math.sin(math.pi * min(1, t * 1.15)) ** 0.7)
    l.fill([side(i / 20, 1) for i in range(21)] + [side(1 - i / 20, -1) for i in range(21)], col)
    for i in range(1, n):
        t = i / n; c = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        for k in (-1, 1): l.stroke([side(t + 0.06, k), c], 1.4, line)
    l.stroke([a, b], 2, line)


def seraph():
    cv = sky((4, 6, 20), (34, 22, 30), 101)
    gate_behind(cv, 102)
    glow(cv, CX, 430, 700, (255, 200, 140), 0.32)
    desert(cv, 103, lit=(1.25, 1.05, 0.85)); scorch(cv, 104)
    top = 250; sh = top + (FOOT - top) / 8 * 1.25
    w = Layer(105)                                                    # the flying pair, raised and spread
    for k in (-1, 1): G.wing(w, (CX + k * 60, sh + 10), (CX + k * 640, 150), k, 230)
    put(cv, w, rim_rgb=(255, 236, 190), shadow=None, wash=0.03, pool=0.12)
    b = Layer(106); F = figure(b, CX, top, FOOT, (104, 76, 56), (66, 48, 38))
    b.light(oval=(CX - 50, 560, 50, 260), k=(1.3, 1.2, 1.1), blur=40)
    put(cv, b, rim_rgb=(230, 190, 140), shadow=None, wash=0.05)
    fire_blade(cv, 107, CX, F['blade'], FOOT - 4)
    c = Layer(108); u = F['u']                                        # two wings cover its face, two cover its feet
    for k in (-1, 1):
        leaf(c, (CX + k * u * 0.8, sh + u * 0.3), (CX - k * u * 1.3, top - u * 1.1), u * 0.55, (240, 226, 190), (180, 150, 104))
        leaf(c, (CX + k * u * 0.9, sh + u * 3.2), (CX - k * u * 1.2, FOOT - u * 0.2), u * 0.5, (230, 214, 176), (170, 140, 98))
    put(cv, c, rim_rgb=(255, 236, 190), shadow=(4, 8), wash=0.03, pool=0.12)
    e = Layer(109); r = R(110)                                        # the eyes, all over the feathers
    for k in (-1, 1):
        for i in range(22):
            t = r.uniform(0.12, 0.92); x = CX + k * (60 + 580 * t); y = sh + 10 + (150 - sh - 10) * t - math.sin(t * math.pi) * 60 + r.uniform(30, 200) * (0.6 + t)
            eye(e, x, y, r.uniform(0.7, 1.3), r.uniform(-0.3, 0.3))
        for i in range(6):
            t = r.uniform(0.2, 0.8)
            eye(e, CX + k * u * 0.8 + (-k * u * 2.1) * t, sh + u * 0.3 + (top - u * 1.1 - sh - u * 0.3) * t + r.uniform(-14, 14), 0.9, r.uniform(-0.4, 0.4))
            eye(e, CX + k * u * 0.9 + (-k * u * 2.1) * t, sh + u * 3.2 + (FOOT - u * 3.4 - sh) * t + r.uniform(-14, 14), 0.8, r.uniform(-0.4, 0.4))
    put(cv, e, shadow=None, cut=False, wash=0.02, pool=0)
    scale_cue(cv, 111)
    return cv


# ---------------------------------------------------------------- 2 STATUE
def statue():
    cv = sky((10, 10, 16), (54, 40, 34), 201)
    gate_behind(cv, 202)
    glow(cv, CX, 300, 520, (255, 150, 70), 0.14)
    desert(cv, 203, lit=(1.1, 0.95, 0.8)); scorch(cv, 204)
    BAS, BAS_D = (78, 74, 70), (46, 44, 44)
    top = 230; u = (FOOT - top) / 8; sh = top + u * 1.25
    w = Layer(205); r = R(206)                                         # wings of carved stone feathers in an arc, one tip broken
    for k in (-1, 1):
        for row, (span, drop, lift) in enumerate(((680, 300, 170), (520, 220, 60))):
            for i in range(16):
                t = i / 15
                if k == 1 and row == 0 and t > 0.86: continue
                x = CX + k * (u + span * t); y = sh + 20 - lift * math.sin(t * math.pi * 0.9) - row * -40 - t * 60
                ln = drop * (0.45 + 0.75 * t); lean = k * ln * 0.2
                w.fill([(x - 20, y), (x + 20, y), (x + 16 + lean, y + ln), (x + lean, y + ln + 34), (x - 16 + lean, y + ln)], BAS if (i + row) % 2 else BAS_D, smooth=False)
                w.stroke([(x, y + 6), (x + lean * 0.9, y + ln)], 1.4, (30, 28, 28))
    w.shade(oval=(CX, 720, 900, 260), k=(0.55, 0.55, 0.6), blur=120)
    put(cv, w, rim_rgb=(120, 112, 104), shadow=None, wash=0.12, pool=0.3)
    b = Layer(207); F = figure(b, CX, top, FOOT, BAS, BAS_D, hood=True, sk=BAS_D)
    b.fill([(CX - u * 0.5, top + u * 1.15), (CX - u * 0.55, top + u * 0.45), (CX, top + u * 0.15), (CX + u * 0.55, top + u * 0.45), (CX + u * 0.5, top + u * 1.15), (CX, top + u * 1.3)], (12, 10, 12))
    b.shade(oval=(CX + u, 600, u, 380), k=(0.55, 0.55, 0.6), blur=60)
    for _ in range(26):                                              # cracks
        x, y = r.uniform(CX - u, CX + u), r.uniform(sh, FOOT - 40); pts = [(x, y)]
        for _ in range(5): x += r.uniform(-16, 16); y += r.uniform(6, 24); pts.append((x, y))
        b.stroke(pts, 1.6, (22, 20, 20))
    put(cv, b, rim_rgb=(120, 112, 104), shadow=None, wash=0.12, pool=0.3)
    sl = Layer(208); ey = top + u * 0.78                              # two white slits in the hood's dark
    for k in (-1, 1): sl.fill([(CX + k * u * 0.08, ey), (CX + k * u * 0.36, ey - u * 0.06), (CX + k * u * 0.34, ey + u * 0.02), (CX + k * u * 0.1, ey + u * 0.05)], (255, 252, 240), smooth=False)
    put(cv, sl, shadow=None, cut=False); glow(cv, CX, ey, u * 0.5, (255, 250, 230), 0.5)
    sw = Layer(209)                                                   # the stone sword, a molten seam down the blade
    hb = F['blade']
    sw.fill([(CX - u * 1.1, hb - 16), (CX + u * 1.1, hb - 16), (CX + u * 0.9, hb + 6), (CX - u * 0.9, hb + 6)], BAS_D, smooth=False)
    sw.fill([(CX - 20, hb + 6), (CX + 20, hb + 6), (CX + 16, FOOT - 30), (CX, FOOT + 4), (CX - 16, FOOT - 30)], (88, 84, 80), smooth=False)
    pts = [(CX, hb + 10)]; y = hb + 10
    while y < FOOT - 24: y += r.uniform(14, 30); pts.append((CX + r.uniform(-10, 10), min(y, FOOT - 20)))
    sw.stroke(pts, 3, (255, 150, 50))
    put(cv, sw, shadow=None, rim_rgb=(120, 112, 104), wash=0.1)
    glow(cv, CX, (hb + FOOT) / 2, 150, (255, 120, 40), 0.22)
    s = Layer(210)                                                    # sand trickling off its arms and wing tips, as falling grains
    for x0, y0 in ((CX - u * 1.1, sh + u * 1.9), (CX + u * 1.1, sh + u * 1.9), (CX - 600, 400), (CX + 560, 380), (CX - 420, 470)):
        for j in range(60):
            yy = y0 + r.uniform(0, FOOT - y0 - 6) ** 1.0; xx = x0 + r.normal(0, 3 + (yy - y0) * 0.02)
            s.stroke([(xx, yy), (xx, yy + r.uniform(4, 12))], 1.1, (206, 180, 140), taper=False)
    put(cv, s, shadow=None, cut=False, wash=0.05, pool=0)
    for x0 in (CX - u * 1.1, CX + u * 1.1, CX - 600, CX + 560, CX - 420): glow(cv, x0, FOOT - 6, 40, (200, 170, 130), 0.25)
    scale_cue(cv, 211)
    return cv


# ---------------------------------------------------------------- 3 LIGHT
def light():
    cv = sky((2, 2, 8), (20, 16, 22), 301, stars=120)
    gate_behind(cv, 302)
    desert(cv, 303, lit=(1.6, 1.45, 1.2)); scorch(cv, 304)
    glow(cv, CX, 470, 820, (255, 240, 210), 0.5)
    rays = Layer(305); r = R(306); top = 240; u = (FOOT - top) / 8; sh = top + u * 1.25
    for k in (-1, 1):                                                 # wings of light: rays fanning from the shoulders
        for i in range(80):
            a = math.radians(r.uniform(-75, 30)); L = r.uniform(380, 860)
            x0, y0 = CX + k * u * 0.7, sh + r.uniform(-10, 60)
            rays.stroke([(x0, y0), (x0 + k * math.cos(a) * L, y0 + math.sin(a) * L * 0.8)], r.uniform(0.8, 3.0), (255, 250, 236))
    put(cv, rays, shadow=None, cut=False, wash=0, pool=0)
    glow(cv, CX, 470, 330, (255, 255, 250), 0.55)
    b = Layer(307); F = figure(b, CX, top, FOOT, (255, 254, 248), (240, 228, 210), sk=(255, 254, 248), hands=False, lines=False)
    put(cv, b, shadow=None, rim_rgb=(255, 236, 200), wash=0, pool=0.04)
    glow(cv, CX, 560, 220, (255, 255, 255), 0.6)
    fire_blade(cv, 308, CX, F['blade'], FOOT - 4, w=14)
    scale_cue(cv, 309)
    return cv



# ---------------------------------------------------------------- 4 GUARDIAN (the Short's design, detailed)
def guardian():
    cv = sky((6, 8, 20), (34, 26, 30), 401)
    gate_behind(cv, 402)
    glow(cv, CX, 470, 640, (255, 214, 150), 0.42)
    desert(cv, 403, lit=(1.3, 1.1, 0.9)); scorch(cv, 404)
    s = 0.7; T = lambda lay: G.TL(lay, s, CX, FOOT, 540, 1250)       # the concept is drawn at 1080x1920; place and scale it
    w = Layer(405); G.wings(T(w)); put(cv, w, rim_rgb=(255, 236, 190), shadow=None, wash=0.03, pool=0.12)
    h = Layer(406); G.halo_hair(T(h)); put(cv, h, shadow=None, cut=False, wash=0.02, pool=0)
    b = Layer(407); G.body(T(b))
    t = T(b)                                                          # more detail: embroidery down the panel, rivets on the plate
    for y in range(720, 1230, 34): t.stroke([(520, y), (540, y + 14), (560, y)], 2.4, GOLD_D)
    for k in (-1, 1):
        for y in (500, 540, 580, 620): t.dot(540 + k * 52, y, 3, GOLD_D)
    put(cv, b, rim_rgb=(255, 240, 200), shadow=None, wash=0.04, pool=0.12)
    sw = Layer(408); G.sword(T(sw)); put(cv, sw, rim_rgb=(255, 230, 190), shadow=None, wash=0.02, pool=0.05)
    f = Layer(409); G.flames(T(f)); put(cv, f, shadow=None, wash=0.02, pool=0.05)
    glow(cv, CX, FOOT - 150, 130, (255, 160, 70), 0.3)
    hd = Layer(410); G.hands(T(hd)); put(cv, hd, shadow=None, wash=0.03)
    fc = Layer(411); G.face(T(fc), bow=4); put(cv, fc, shadow=None, wash=0.03)
    scale_cue(cv, 412)
    return cv


# ---------------------------------------------------------------- 5 WATCHER (the Seraph, made frightening)
ASH, ASH_D, BONE = (196, 186, 166), (92, 84, 78), (226, 216, 194)


def feather(l, x, y, ang, ln, wd, col, line):
    """one ragged feather: a long pointed blade with a shaft and a notched edge"""
    ca, sa = math.cos(ang), math.sin(ang); P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    l.fill([P(0, -wd * 0.5), P(ln * 0.35, -wd * 0.62), P(ln * 0.7, -wd * 0.45), P(ln * 0.82, -wd * 0.2), P(ln, 0),
            P(ln * 0.86, wd * 0.18), P(ln * 0.88, wd * 0.34), P(ln * 0.6, wd * 0.5), P(ln * 0.3, wd * 0.56), P(0, wd * 0.5)], col)
    l.stroke([P(2, 0), P(ln * 0.92, 0)], max(1.0, wd * 0.07), line)


def dark_wing(l, root, tip, k, drop, r, rows=((1.0, ASH_D), (0.7, ASH), (0.42, BONE))):
    """a wing built from separate ragged feathers in three rows: long dark primaries, then lighter coverts over them"""
    def arm(t): return (root[0] + (tip[0] - root[0]) * t, root[1] + (tip[1] - root[1]) * t - math.sin(t * math.pi) * 50)
    n = 30
    for scale, col in rows:
        for i in range(n):
            t = i / (n - 1) + r.uniform(-0.01, 0.01); x, y = arm(t)
            ang = math.pi / 2 - k * (0.15 + 0.55 * t) + r.uniform(-0.08, 0.08)
            ln = drop * scale * (0.5 + 0.7 * t) * r.uniform(0.8, 1.12)
            m = r.uniform(0.84, 1.06); c = tuple(int(v * m) for v in col)
            feather(l, x, y, ang, ln, 26 * (0.7 + scale * 0.5), c, (40, 34, 32))
    l.stroke([arm(i / 20) for i in range(21)], 7, (60, 52, 48))


def evil_eye(l, x, y, s=1.0, ang=0.0, look=(0.0, 0.0), open_=1.0):
    """a bloodshot eye with a yellow iris and a goat slit, its lids heavy; look shifts the iris (-1..1)"""
    ca, sa = math.cos(ang), math.sin(ang); P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    h = 9 * open_
    l.fill([P(-17, 0), P(-8, -h), P(8, -h), P(17, 0), P(8, h * 0.9), P(-8, h * 0.9)], (232, 220, 196))
    for vx, vy in ((-15, -1), (-14, 3), (15, -2), (14, 2)):
        l.stroke([P(vx, vy), P(vx * 0.6, vy * 2.2), P(vx * 0.4, vy * 1.4)], 0.8 * s, (190, 50, 40))
    ix, iy = look[0] * 6, look[1] * 2.5
    l.oval(*P(ix, iy), 6.8 * s, min(6.8, h) * s, (226, 176, 40))
    l.oval(*P(ix, iy), 4.4 * s, min(4.4, h * 0.7) * s, (200, 120, 20))
    l.fill([P(ix - 1.6, iy - min(6, h)), P(ix + 1.6, iy - min(6, h)), P(ix + 1.6, iy + min(6, h)), P(ix - 1.6, iy + min(6, h))], (8, 4, 4), smooth=False)
    l.stroke([P(-19, 1), P(-8, -h - 3), P(8, -h - 3), P(19, 1)], 2.4 * s, (40, 26, 24))
    l.stroke([P(-17, 1), P(-6, h + 2), P(6, h + 2), P(17, 1)], 1.2 * s, (70, 40, 34))


def ring(l, cx, cy, rx, ry, tilt, w, col, line):
    pts = []
    for i in range(73):
        a = i / 72 * 2 * math.pi; u, v = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + u * math.cos(tilt) - v * math.sin(tilt), cy + u * math.sin(tilt) + v * math.cos(tilt)))
    l.stroke(pts, w, line, smooth=False, taper=False); l.stroke(pts, w * 0.7, col, smooth=False, taper=False)
    return pts


def watcher(close=False):
    cv = sky((6, 2, 6), (48, 14, 12), 501, stars=160)
    gate_behind(cv, 502, glowc=(120, 220, 160))
    glow(cv, CX, 820, 900, (200, 40, 20), 0.35)                       # the sky over the sword, red
    desert(cv, 503, lit=(1.2, 0.85, 0.7)); scorch(cv, 504)
    r = R(505); top = 200; u = (FOOT - top) / 9.5; sh = top + u * 1.2
    eyes = []                                                         # (x, y, s, ang, look) filled as we go
    rg = Layer(506)                                                   # the wheels behind its head: two tilted rings, eyes all round
    for (rx, ry, tilt) in ((300, 120, 0.35), (280, 110, -0.5)):
        pts = ring(rg, CX, top + u * 0.4, rx, ry, tilt, 22, (150, 112, 58), (40, 28, 20))
        for p in pts[::6]: eyes.append((p[0], p[1], 0.85, tilt, (r.uniform(-1, 1) * 0.3, 0.6)))
    put(cv, rg, shadow=None, rim_rgb=(200, 150, 90), wash=0.06)
    glow(cv, CX, top + u * 0.4, 300, (255, 170, 80), 0.18)
    w = Layer(507)                                                    # the flying pair: ragged, ash and bone, raised like a threat
    for k in (-1, 1): dark_wing(w, (CX + k * u * 0.6, sh + 20), (CX + k * 720, 120), k, 300, r)
    w.vgrad(100, 700, (1.0, 0.96, 0.92), (0.7, 0.62, 0.6))
    put(cv, w, rim_rgb=(140, 120, 104), shadow=None, wash=0.08, pool=0.25)
    for k in (-1, 1):                                                 # eyes in the wings, looking every way, some straight at you
        for i in range(30):
            t = r.uniform(0.08, 0.95); x = CX + k * (u * 0.6 + (720 - u * 0.6) * t)
            y = sh + 20 + (120 - sh - 20) * t - math.sin(t * math.pi) * 50 + r.uniform(30, 220) * (0.5 + 0.7 * t)
            eyes.append((x, y, r.uniform(0.7, 1.5), r.uniform(-0.4, 0.4), (r.uniform(-1, 1), r.uniform(-1, 1)) if r.random() < 0.6 else (0, 0)))
    b = Layer(508)                                                    # too tall, too thin: a charred robe, long bony arms
    robe = [(CX - u * 1.0, sh), (CX - u * 1.1, sh + u * 1.2), (CX - u * 0.9, sh + u * 3), (CX - u * 1.05, FOOT - u * 1.2), (CX - u * 1.5, FOOT),
            (CX - u * 1.5, FOOT), (CX + u * 1.5, FOOT), (CX + u * 1.5, FOOT), (CX + u * 1.05, FOOT - u * 1.2), (CX + u * 0.9, sh + u * 3),
            (CX + u * 1.1, sh + u * 1.2), (CX + u * 1.0, sh), (CX, sh - u * 0.1)]
    b.fill(robe, (78, 44, 40))
    for i in range(10):                                               # the hem torn into strips
        x = CX - u * 1.4 + i * u * 0.31; b.fill([(x, FOOT - 6), (x + u * 0.3, FOOT - 6), (x + u * 0.18, FOOT + 10 + r.uniform(0, 12))], (78, 44, 40), smooth=False)
    for dx in (-0.6, -0.2, 0.25, 0.65): b.stroke([(CX + dx * u * 0.8, sh + u * 1.6), (CX + dx * u * 1.5, FOOT - 8)], 2, (30, 16, 16))
    hilt = sh + u * 2.3
    for k in (-1, 1):                                                 # arms: long, thin, the elbows too low
        b.capsule((CX + k * u * 1.0, sh + u * 0.25), (CX + k * u * 1.25, sh + u * 2.0), u * 0.2, u * 0.15, (96, 56, 50))
        b.capsule((CX + k * u * 1.25, sh + u * 2.0), (CX + k * u * 0.18, hilt), u * 0.15, u * 0.11, (96, 56, 50))
        b.stroke([(CX + k * u * 1.1, sh + u * 0.3), (CX + k * u * 1.32, sh + u * 2.0), (CX + k * u * 0.3, hilt - u * 0.05)], 2, (190, 110, 80))
    for j in range(5):                                                # fingers, grey, far too long, wrapped round the grip
        for k in (-1, 1):
            y = hilt - u * 0.15 + j * u * 0.09
            b.stroke([(CX + k * u * 0.2, y), (CX + k * u * 0.02, y - u * 0.05), (CX - k * u * 0.18, y + u * 0.02), (CX - k * u * 0.24, y + u * 0.12)], u * 0.06, (150, 140, 132))
    b.light(oval=(CX - u * 0.5, 620, u * 0.6, 300), k=(1.5, 1.25, 1.1), blur=40)
    b.shade(oval=(CX + u * 0.8, 600, u * 0.6, 380), k=(0.6, 0.55, 0.6), blur=50)
    put(cv, b, rim_rgb=(120, 60, 50), shadow=None, wash=0.1, pool=0.3)
    for i in range(16):                                               # eyes on the robe too
        ex = r.uniform(u * 0.3, u * 1.0) * (1 if i % 2 else -1)
        eyes.append((CX + ex, r.uniform(sh + u * 3, FOOT - 40), r.uniform(0.6, 1.0), r.uniform(-0.3, 0.3), (0, 0.2)))
    fire_blade(cv, 509, CX, hilt + u * 0.25, FOOT - 4, w=13)
    c = Layer(510)                                                    # the face pair, crossed tight over its head, feathers ragged
    for k in (-1, 1):
        for i in range(16):
            t = i / 15; x = CX + k * u * 0.8 - k * u * 2.0 * t; y = sh + u * 0.2 - (u * 3.0) * t
            feather(c, x, y, math.pi / 2 + k * (1.0 - 0.6 * t) + r.uniform(-0.1, 0.1), u * (1.0 + 0.6 * t), u * 0.34, ASH if i % 2 else (150, 140, 126), (40, 34, 32))
    put(cv, c, rim_rgb=(160, 140, 120), shadow=(4, 8), wash=0.06, pool=0.2)
    eyes.append((CX, top + u * 0.95, 2.6, 0.0, (0, 0)))               # between the crossed wings, its one face-eye: on you
    e = Layer(511)
    for x, y, s, a, lk in eyes: evil_eye(e, x, y, s, a, lk, open_=1.0 if s > 2 else r.uniform(0.55, 1.0))
    put(cv, e, shadow=None, cut=False, wash=0.02, pool=0)
    glow(cv, CX, top + u * 0.95, 60, (255, 200, 60), 0.35)
    scale_cue(cv, 512)
    return cv


CONCEPTS = {'1': ('seraph', seraph), '2': ('statue', statue), '3': ('light', light), '4': ('guardian', guardian), '5': ('watcher', watcher)}

if __name__ == '__main__':
    pick = sys.argv[1:] or list(CONCEPTS)
    for k in pick:
        name, fn = CONCEPTS[k]; print('painting', k, name)
        finish(fn(), os.path.join(OUT, f'concept_{k}_{name}.jpg'), vig=0.6, sepia=0.08)
    ims = [Image.open(os.path.join(OUT, f'concept_{k}_{n}.jpg')) for k, (n, _) in CONCEPTS.items()
           if os.path.exists(os.path.join(OUT, f'concept_{k}_{n}.jpg'))]
    if '5' in pick:
        im = Image.open(os.path.join(OUT, 'concept_5_watcher.jpg')); im.crop((660, 40, 1260, 640)).resize((1080, 1080), Image.LANCZOS).save(os.path.join(OUT, 'concept_5_watcher_face.jpg'), quality=92)
    ims = ims[:4]
    if len(ims) == 4:
        S = Image.new('RGB', (1920, 1080))
        for i, im in enumerate(ims): S.paste(im.resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
        S.save(os.path.join(OUT, 'concepts_sheet.jpg'), quality=90)
