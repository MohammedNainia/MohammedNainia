"""Cut-out sets for SCP-015 THE PIPE NIGHTMARE (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-14.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a mass of pipes filling a warehouse, 190 km of them; it grows when nobody looks; bone, wood, steel, ash, flesh,
glass, granite; tools set it off; three rules. Our story: a team of three; the flesh pipes are the missing people.
  street    the street at night: cobbles, a storm drain, the warehouse at the end; a pipe creeping to the drain; cars, agents
  ware      the warehouse front: pipes out of every window, the door, the sign, the guard, the capped pipe, the saws, the team
  kitchen   the family's kitchen: the mother at the tap, clear then black water, the broken glass
  cellar    the brick cellar: the pale pipe short / longer / longest, the father with a torch, the cap
  maze      inside: a forest of pipes; the worker with the wrench, the researcher, the team, the sealed wall, the wrench on the floor
  mat       one pipe at a time, in every material the file names; the crossed-out ones; thin and wide; new and rusted
  flesh     close on a flesh pipe: the hand, the knock, the leader's ear, the hand and the face pressed out from inside
  flock     the slow pull back: dozens of pale pipes
  control   the control room: the screen (dots drawn live), the technician, the speaker
  file      every sheet: the page, the street map, the plan with the 2 m gap, the log, the memorial wall, the door sign; stamps
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S12 = _load('sets012', os.path.join(HOR, 'scp012_long', 'art', 'sets.py'))
S11 = S12.S11; S8 = S12.S8; S1 = S12.S1; S10 = S12.S10
import paper
from paper import Layer, sprite, background, put, R, SS
from folk import Man
from puppet import hand, limb, SKIN, add, rot
text_on, stamp, at = S1.text_on, S1.stamp, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
FH = 'C:/Windows/Fonts/segoepr.ttf'; FTB = 'C:/Windows/Fonts/timesbd.ttf'
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
rect, box, ell, full, mix, tl = S8.rect, S8.box, S8.ell, S8.full, S8.mix, S8.tl
NONE, CK, SCALE_C = S8.NONE, S8.CK, S8.SCALE_C
person, head_of, clip_rect = S11.person, S11.head_of, S12.clip_rect
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT
SETS = {}
INKC = (24, 19, 20)
KIND = dict(steel=(132, 140, 148), rust=(134, 84, 56), iron=(84, 86, 92), new=(186, 194, 202), wood=(140, 98, 60), glass=(150, 188, 192), granite=(128, 124, 126),
            ash=(74, 72, 72), bone=(222, 212, 186), flesh=(214, 156, 142), lead=(96, 100, 110), copper=(196, 112, 62), pvc=(236, 236, 230))
ORANGE = dict(shirt=(206, 108, 44), shirt_d=(150, 74, 28), pants=(196, 100, 42), pants_d=(140, 68, 28), boots=(32, 28, 26), hair='helmet', hair_c=(40, 32, 28))
LEAD = dict(ORANGE, skin=(206, 168, 140), beard=(70, 58, 50))
TWO = dict(ORANGE, skin=(176, 128, 98))
THREE = dict(ORANGE, skin=(226, 190, 166))
OVER = dict(shirt=(70, 92, 124), shirt_d=(48, 66, 92), pants=(62, 82, 112), pants_d=(44, 60, 84), boots=(40, 32, 26), hair='short', hair_c=(80, 52, 34))
LABC = dict(shirt=(226, 228, 232), shirt_d=(180, 184, 190), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28), hair='short', hair_c=(90, 62, 44))
AGENT = dict(shirt=(40, 44, 52), shirt_d=(26, 28, 34), pants=(36, 38, 44), pants_d=(24, 26, 30), boots=(16, 16, 18), hair='short', hair_c=(30, 26, 24))
GUARD = dict(shirt=(62, 70, 64), shirt_d=(44, 50, 46), pants=(50, 56, 52), pants_d=(36, 40, 38), boots=(20, 20, 20), hair='helmet')
MUM = dict(shirt=(176, 88, 84), shirt_d=(130, 60, 58), pants=(70, 76, 104), pants_d=(50, 54, 78), boots=(60, 44, 36), hair='long', hair_c=(84, 52, 32))
DAD = dict(shirt=(110, 126, 92), shirt_d=(80, 92, 66), pants=(74, 66, 58), pants_d=(54, 48, 42), boots=(40, 32, 28), hair='short', hair_c=(50, 38, 30))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def dark(c, k): return tuple(int(v * k) for v in c)
def fade(L, k):
    L.a = Image.fromarray((np.asarray(L.a).astype(np.float32) * k).astype(np.uint8)); L.da = ImageDraw.Draw(L.a); return L


# ---------------------------------------------------------------- the pipe
def cut_path(pts, f):
    """the first fraction f of a polyline"""
    d = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; want = sum(d) * f; out = [pts[0]]
    for (a, b), L in zip(zip(pts, pts[1:]), d):
        if want >= L: out.append(b); want -= L
        else: k = want / L; out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); break
    return out


def soften(pts, r):
    """round the corners of a polyline into elbows"""
    if len(pts) < 3: return list(pts)
    out = [pts[0]]
    for p, q, s in zip(pts, pts[1:], pts[2:]):
        a, b = math.dist(p, q), math.dist(q, s); ra, rb = min(r, a * 0.45), min(r, b * 0.45)
        A = (q[0] + (p[0] - q[0]) * ra / a, q[1] + (p[1] - q[1]) * ra / a); B = (q[0] + (s[0] - q[0]) * rb / b, q[1] + (s[1] - q[1]) * rb / b)
        for k in range(9):
            t = k / 8; out.append(tuple((1 - t) ** 2 * A[j] + 2 * t * (1 - t) * q[j] + t * t * B[j] for j in (0, 1)))
    return out + [pts[-1]]


def band(l, pts, w, rgb):
    P = [(x * SS, y * SS) for x, y in pts]; W2 = max(1, int(w * SS)); rgb = tuple(int(min(255, max(0, c))) for c in rgb)
    l.d.line(P, fill=rgb, width=W2, joint='curve'); l.da.line(P, fill=255, width=W2, joint='curve')


def along(pts, every, start=0.0):
    """points and directions every so many units along the path"""
    out = []; need = start
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if L < 1e-6: continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        while need <= L: out.append(((a[0] + u[0] * need, a[1] + u[1] * need), u)); need += every
        need -= L
    return out


def quad(l, c, u, half_len, half_w, rgb):
    n = (-u[1], u[0]); x, y = c
    l.fill([(x + u[0] * a * half_len + n[0] * b * half_w, y + u[1] * a * half_len + n[1] * b * half_w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], rgb, smooth=False)


def pipe(l, pts, w, kind='steel', k=1.0, seed=1, joints=True, open_end=False, elbow=1.1):
    """one pipe along a polyline: outline, body in five bands of light, joints, and the marks of its material. k darkens it (depth)"""
    g = np.random.default_rng(seed); base = dark(KIND[kind], k); P = soften(pts, w * elbow)
    off = lambda q: [(x - w * q * 0.7, y - w * q) for x, y in P]
    if kind in ('flesh', 'bone'):                                       # a body: many soft bands of light, and swellings that belong to the same skin
        ev = w * 2.1; kn = along(P, ev, ev * 0.6) if joints and w >= 7 else []; N = 12 if w > 60 else 6
        band(l, P, w + max(2.0, w * 0.06), INKC)
        for c, u in kn: h = abs(u[0]) > 0.5; a, b = w * 0.62 + 2, w * 0.585 + 2; l.oval(c[0], c[1], a if h else b, b if h else a, INKC)
        for m in range(N):
            q = m / (N - 1); f = 1 - 0.93 * q; d = 0.19 * q; rgb = mix(base, (0, 0, 0), 0.46 * (1 - q / 0.5)) if q < 0.5 else mix(base, (255, 255, 255), 0.42 * k * ((q - 0.5) / 0.5) ** 1.5)
            band(l, off(d), w * f, rgb)
            for c, u in kn: h = abs(u[0]) > 0.5; a, b = w * 0.62 * f ** 0.6, w * 0.585 * f; l.oval(c[0] - w * d * 0.7, c[1] - w * d, a if h else b, b if h else a, rgb)
    else:
        band(l, P, w + max(2.0, w * 0.06), dark(INKC, 1.0)); band(l, P, w, mix(base, (0, 0, 0), 0.42)); band(l, off(0.05), w * 0.78, mix(base, (0, 0, 0), 0.18))
        band(l, off(0.10), w * 0.52, base); band(l, off(0.15), w * 0.26, mix(base, (255, 255, 255), 0.22 * k)); band(l, off(0.18), w * 0.09, mix(base, (255, 255, 255), 0.5 * k))
    if w < 7: return
    inner = along(P, max(6, w * 0.22), w * 0.2)
    if kind in ('rust', 'iron', 'steel'):
        for (c, u) in inner:
            if g.random() < (0.8 if kind == 'rust' else 0.14):
                n = (-u[1], u[0]); o = g.uniform(-0.4, 0.4) * w; r = g.uniform(0.03, 0.11) * w
                l.oval(c[0] + n[0] * o, c[1] + n[1] * o, r * 1.5, r, dark((156, 92, 48) if g.random() < 0.5 else (92, 52, 36), k))
    if kind == 'granite':
        for (c, u) in inner:
            n = (-u[1], u[0])
            for _ in range(5): o = g.uniform(-0.45, 0.45) * w; r = g.uniform(0.012, 0.035) * w; l.oval(c[0] + n[0] * o + g.uniform(-9, 9), c[1] + n[1] * o + g.uniform(-9, 9), r, r, dark((70, 68, 72) if g.random() < 0.6 else (200, 196, 196), k))
    if kind == 'ash':
        for (c, u) in inner:
            n = (-u[1], u[0])
            for _ in range(3): o = g.uniform(-0.45, 0.45) * w; l.oval(c[0] + n[0] * o, c[1] + n[1] * o, w * g.uniform(0.02, 0.06), w * 0.02, dark((112, 108, 106) if g.random() < 0.5 else (46, 44, 44), k))
    if kind == 'wood':
        for q in (-0.34, -0.12, 0.1, 0.3):
            nn = [(c[0] - u[1] * w * (q + 0.02 * math.sin(i * 0.9 + q * 9)), c[1] + u[0] * w * (q + 0.02 * math.sin(i * 0.9 + q * 9))) for i, (c, u) in enumerate(inner)]
            if len(nn) > 1: band(l, nn, max(1, w * 0.018), dark((92, 60, 34), k))
    if kind == 'glass':
        band(l, off(-0.12), w * 0.3, dark((58, 40, 46), k)); band(l, off(0.22), w * 0.12, mix(base, (255, 255, 255), 0.75 * k))
    if kind == 'flesh':
        for i, (c, u) in enumerate(along(P, w * 0.42, w * 0.3)):        # soft wrinkles across the skin
            n = (-u[1], u[0]); a = g.uniform(-0.32, 0.12); b = g.uniform(0.14, 0.3); bow = g.choice((-1, 1)) * w * 0.045
            band(l, [(c[0] + n[0] * w * (a + b * q) + u[0] * bow * math.sin(q * math.pi), c[1] + n[1] * w * (a + b * q) + u[1] * bow * math.sin(q * math.pi)) for q in np.linspace(0, 1, 9)], max(1, w * 0.011), mix(base, dark((150, 84, 78), k), 0.5))
        vn = [(c[0] - u[1] * w * 0.2 * math.sin(i * 0.5), c[1] + u[0] * w * 0.2 * math.sin(i * 0.5)) for i, (c, u) in enumerate(inner)]
        if len(vn) > 1: band(l, vn, max(1, w * 0.025), dark((150, 112, 140), k))
    if not joints: return
    ev = w * (2.1 if kind in ('flesh', 'bone') else 3.6)
    for (c, u) in along(P, ev, ev * 0.6):
        if kind in ('flesh', 'bone'):                                    # knuckles: a soft swelling, two creases
            n = (-u[1], u[0])
            for q, h in ((-0.16, 0.2), (0.0, 0.27), (0.15, 0.18)): band(l, [(c[0] + u[0] * w * (q + 0.05 * math.sin((z + 1) * math.pi / 2) * (1 if q >= 0 else -1)) + n[0] * w * h * z, c[1] + u[1] * w * (q + 0.05 * math.sin((z + 1) * math.pi / 2) * (1 if q >= 0 else -1)) + n[1] * w * h * z) for z in np.linspace(-1, 1, 11)], max(1, w * 0.012), mix(base, dark((140, 78, 72) if kind == 'flesh' else (120, 100, 70), k), 0.55))
        else:
            quad(l, c, u, w * 0.17 + 1.5, w * 0.62 + 1.5, INKC); quad(l, c, u, w * 0.16, w * 0.61, mix(base, (0, 0, 0), 0.3))
            n = (-u[1], u[0]); quad(l, (c[0] - abs(n[0]) * w * 0.16, c[1] - abs(n[1]) * w * 0.16), u, w * 0.15, w * 0.2, mix(base, (255, 255, 255), 0.18 * k))
    if open_end:
        a, b = P[-2], P[-1]; L = math.dist(a, b) or 1; u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); hz = abs(u[0]) > 0.5
        rx, ry = (w * 0.2, w * 0.56) if hz else (w * 0.56, w * 0.2)
        l.oval(b[0], b[1], rx + 2, ry + 2, INKC); l.oval(b[0], b[1], rx, ry, mix(base, (255, 255, 255), 0.12 * k)); l.oval(b[0], b[1], rx * 0.72, ry * 0.76, (10, 8, 8))


def valve(l, x, y, r, rgb=(170, 50, 40)):
    l.oval(x, y, r + 2, r + 2, INKC); l.oval(x, y, r, r, rgb); l.oval(x, y, r * 0.7, r * 0.7, (30, 26, 28))
    for a in (0, 1.05, 2.1): band(l, [(x - math.cos(a) * r * 0.9, y - math.sin(a) * r * 0.9), (x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9)], r * 0.18, rgb)
    l.oval(x, y, r * 0.22, r * 0.22, mix(rgb, (0, 0, 0), 0.3))


def tangle(l, x0, y0, x1, y1, seed, n=70, wr=(14, 64), kinds=('rust', 'iron', 'steel', 'iron', 'rust', 'wood', 'bone'), k0=0.22, k1=0.95, grid=60):
    """a forest of right-angled pipes, far ones first and dark, near ones last and bright"""
    g = np.random.default_rng(seed)
    for i in range(n):
        u = i / max(1, n - 1); k = k0 + (k1 - k0) * u ** 1.3; w = wr[0] + (wr[1] - wr[0]) * u * g.uniform(0.35, 1.0)
        horiz = g.random() < 0.45; snap = lambda v: round(v / grid) * grid
        if horiz:
            y = snap(g.uniform(y0, y1)); xm = snap(g.uniform(x0, x1)); y2 = snap(g.uniform(y0, y1)); pts = [(x0 - 80, y), (xm, y), (xm, y2), (x1 + 80, y2)]
        else:
            x = snap(g.uniform(x0, x1)); ym = snap(g.uniform(y0, y1)); x2 = snap(x + g.uniform(-5, 5) * grid); pts = [(x, y0 - 80), (x, ym), (x2, ym), (x2, y1 + 80)]
        pts = [p for j, p in enumerate(pts) if j == 0 or math.dist(p, pts[j - 1]) > 1]
        pipe(l, pts, w, str(g.choice(kinds)), k, seed * 100 + i)
        if g.random() < 0.12 and w > 24: q = pts[len(pts) // 2]; valve(l, q[0], q[1] + w, w * 0.5, dark((170, 50, 40), k))


def lamp_on(l, m, on=True):
    hx, hy = head_of(m); k = m.k; l.oval(hx, hy - 96 * k, 30 * k, 26 * k, (40, 40, 40)); l.oval(hx, hy - 96 * k, 22 * k, 19 * k, (255, 248, 210) if on else (90, 90, 84))


def gps_on(l, m):
    k = m.k; x, y = m.x + 72 * k, m.y + 205 * k
    rect(l, x - 34 * k, y - 46 * k, x + 34 * k, y + 46 * k, (30, 32, 34)); rect(l, x - 24 * k, y - 34 * k, x + 24 * k, y + 10 * k, (120, 220, 130))


def rope(l, a, b, sag=0.0, w=5):
    P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 4 * sag * t * (1 - t)) for t in np.linspace(0, 1, 24)]
    band(l, P, w + 2, INKC); band(l, P, w, (232, 200, 70)); band(l, P[::1], max(1, w * 0.25), (170, 130, 40))


def team3(l, x, yf, k, gap=230, pose=None, **over):
    """the three explorers, roped together; the leader first. Returns the waist points"""
    ws = []; pose = pose or [dict(sh_r=-40, el_r=-70, hand_r='open', look=(-1, 0)), dict(sh_l=30, el_l=40, look=(-0.6, 0.2)), dict(sh_r=-20, el_r=-50, look=(0.8, 0))]
    order = [(x + 2 * gap, THREE, pose[2]), (x + gap, TWO, pose[1]), (x, LEAD, pose[0])]
    ms = [Man(px, S8.feet(yf, k), k, **{**d, **p, **over}) for px, d, p in order]
    for m in ms: m.draw(l); lamp_on(l, m); gps_on(l, m); ws.append((m.x, m.y + 545 * k))
    rope(l, (ws[0][0] - 60 * k, ws[0][1]), (ws[1][0] + 90 * k, ws[1][1]), 40 * k * 3, 14 * k); rope(l, (ws[1][0] - 60 * k, ws[1][1]), (ws[2][0] + 90 * k, ws[2][1]), 40 * k * 3, 14 * k)
    return ws


FIG = dict(rim_rgb=(200, 196, 186), shadow=(4, 6))


# ================================================================ street
CREEP = [(1392, 640), (1392, 700), (1220, 740), (1220, 800), (980, 830), (980, 890), (760, 900), (520, 930)]
DRAIN = (440, 930)


@piece_set
def street():
    cv = background((20, 24, 42), (52, 56, 74), 15101)
    s = Layer(15102); g = R(15103)
    for i, (x, w, h, rgb) in enumerate(((-40, 300, 430, (52, 44, 50)), (250, 260, 360, (62, 50, 48)), (500, 220, 300, (46, 46, 56)), (710, 190, 250, (58, 48, 48)))):
        y0 = 660 - h; rect(s, x, y0, x + w, 700, rgb); s.fill([(x - 14, y0), (x + w / 2, y0 - 90 + i * 14), (x + w + 14, y0)], dark(rgb, 0.7), smooth=False)
        for r in range(2):
            for c in range(3):
                wx = x + 34 + c * (w - 50) / 3; wy = y0 + 40 + r * (h / 2.6); lit = g.random() < 0.35
                rect(s, wx, wy, wx + 40, wy + 60 - i * 6, (236, 194, 110) if lit else (24, 26, 36)); rect(s, wx + 18, wy, wx + 22, wy + 60 - i * 6, dark(rgb, 0.6))
        rect(s, x + w * 0.42, 700 - 96, x + w * 0.42 + 50, 700, (34, 26, 26))
    rect(s, 1700, 200, 1960, 760, (50, 42, 46)); rect(s, 1760, 300, 1830, 420, (24, 26, 36)); rect(s, 1760, 500, 1830, 620, (236, 194, 110))
    # the warehouse at the end of the street, pipes out of every window like roots
    rect(s, 1000, 330, 1640, 680, (74, 52, 46)); s.fill([(980, 336), (1320, 240), (1660, 336)], (46, 38, 40), smooth=False)
    for yy in range(350, 680, 18): band(s, [(1000, yy), (1640, yy)], 1, (58, 40, 36))
    for r in range(2):
        for c in range(6):
            wx, wy = 1040 + c * 98, 380 + r * 110; rect(s, wx, wy, wx + 60, wy + 66, (10, 10, 12))
            for q in range(3):
                a = wx + 10 + q * 20; dx = g.uniform(-60, 60); pipe(s, [(a, wy + 30), (a, wy + 50 + q * 6), (a + dx, wy + 80 + q * 10), (a + dx, wy + 80 + g.uniform(30, 120))], g.uniform(7, 13), str(g.choice(['rust', 'iron', 'steel'])), 0.8, 15110 + r * 60 + c * 7 + q, joints=False)
    rect(s, 1350, 590, 1440, 680, (14, 12, 12))
    s.fill([(-20, 690), (1940, 670), (1940, 1100), (-20, 1100)], (62, 62, 72))
    y = 712
    while y < 1090:                                                       # cobbles, bigger near us
        h = 12 + (y - 700) * 0.09; w = h * 2.1; x = -30 + g.uniform(-w, 0)
        while x < 1950:
            c = g.uniform(0.75, 1.15); s.oval(x + w / 2, y + h / 2, w * 0.47, h * 0.46, dark((86, 86, 98), c)); x += w
        y += h
    for x in list(range(860, 1330, 34)) + list(range(1480, 1700, 34)): rect(s, x, 600, x + 7, 704, (26, 24, 26))
    rect(s, 860, 616, 1330, 622, (26, 24, 26)); rect(s, 1480, 616, 1700, 622, (26, 24, 26))
    s.oval(DRAIN[0], DRAIN[1], 150, 46, (30, 30, 34)); s.oval(DRAIN[0], DRAIN[1], 134, 38, (6, 6, 8))
    for q in range(-5, 6): band(s, [(DRAIN[0] + q * 24, DRAIN[1] - 38 * math.sqrt(max(0, 1 - (q * 24 / 134) ** 2))), (DRAIN[0] + q * 24, DRAIN[1] + 38 * math.sqrt(max(0, 1 - (q * 24 / 134) ** 2)))], 9, (70, 70, 78))
    put(cv, s, cut=False, shadow=None, wash=0.06, pool=0)
    pcs = {}; rim = dict(rim_rgb=(150, 140, 130), shadow=(5, 9))
    for i in range(12):                                                  # the creep: twelve held lengths
        L = Layer(15130 + i); f = 0.45 + 0.55 * i / 11; pipe(L, cut_path(CREEP, f), 40, 'rust', 1.0, 77, open_end=True); pcs['c%02d' % i] = (L, rim)
    car = Layer(15150)
    for x0 in (560, 1040):
        car.fill([(x0, 900), (x0 + 20, 830), (x0 + 100, 800), (x0 + 270, 794), (x0 + 350, 826), (x0 + 420, 850), (x0 + 440, 910), (x0, 916)], (18, 18, 22)); rect(car, x0 + 110, 808, x0 + 260, 840, (62, 74, 96))
        for w in (90, 350): car.oval(x0 + w, 916, 36, 36, (8, 8, 8)); car.oval(x0 + w, 916, 16, 16, (90, 90, 96))
        car.oval(x0 + 432, 876, 12, 10, (255, 246, 210))
    pcs['cars'] = (car, FIG)
    ag = Layer(15151)
    for x, lk in ((330, 1), (960, 1), (1540, -1)): Man(x, S8.feet(960, 0.26), 0.26, look=(lk, 0), head=-3, sh_r=-14, **AGENT).draw(ag)
    pcs['agents'] = (ag, FIG)
    tp = Layer(15152); P = [(-20, 850), (500, 880), (1000, 850), (1500, 884), (1940, 850)]
    band(tp, P, 26, (236, 200, 40))
    for (c, u) in along(P, 60, 20): tp.fill([(c[0] - 10, c[1] - 13), (c[0] + 10, c[1] - 13), (c[0] - 4, c[1] + 13), (c[0] - 24, c[1] + 13)], (24, 22, 20), smooth=False)
    pcs['tape'] = (tp, FIG)
    return cv, pcs, dict(creep=CREEP, drain=list(DRAIN))


# ================================================================ ware
DOOR = (850, 470, 1070, 800)


@piece_set
def ware():
    cv = background((70, 78, 96), (120, 122, 126), 15201)
    s = Layer(15202); g = R(15203)
    s.fill([(-20, 790), (1940, 790), (1940, 1100), (-20, 1100)], (96, 90, 82))
    for _ in range(240): s.oval(g.uniform(0, 1920), g.uniform(810, 1080), g.uniform(4, 16), g.uniform(2, 5), dark((96, 90, 82), g.uniform(0.75, 1.15)))
    rect(s, 240, 190, 1680, 800, (128, 78, 62)); s.fill([(200, 196), (960, 40), (1720, 196)], (70, 58, 58), smooth=False)
    for r_, yy in enumerate(range(206, 800, 22)):
        band(s, [(240, yy), (1680, yy)], 1.4, (98, 58, 48))
        for xx in range(240 + (r_ % 2) * 26, 1680, 52): band(s, [(xx, yy), (xx, yy + 22)], 1.2, (98, 58, 48))
    wins = [(300 + c * 180, 260 + r * 250) for r in range(2) for c in range(8) if not (r == 1 and c in (3, 4))]
    for i, (wx, wy) in enumerate(wins):
        rect(s, wx - 8, wy - 8, wx + 118, wy + 148, (80, 70, 64)); rect(s, wx, wy, wx + 110, wy + 140, (8, 8, 10)); tangle(s, wx, wy, wx + 110, wy + 140, 15210 + i, 0)
        for q in range(4):
            a = wx + 14 + q * 27; dx = g.uniform(-70, 70); y1 = wy + 150 + q * 10; w = g.uniform(12, 26)
            pipe(s, [(a, wy + 40), (a, y1), (a + dx, y1), (a + dx, y1 + g.uniform(40, 130))], w, str(g.choice(['rust', 'iron', 'steel', 'rust', 'wood', 'bone'])), 0.95, 15300 + i * 5 + q, open_end=w > 16)
    rect(s, DOOR[0] - 18, DOOR[1] - 18, DOOR[2] + 18, DOOR[3], (60, 56, 56)); rect(s, *DOOR, (92, 98, 104))
    for x in (DOOR[0] + 108,): rect(s, x, DOOR[1], x + 5, DOOR[3], (50, 52, 56))
    s.oval(DOOR[0] + 90, 650, 9, 9, (30, 30, 30)); s.oval(DOOR[0] + 132, 650, 9, 9, (30, 30, 30))
    put(cv, s, cut=False, shadow=None, wash=0.06, pool=0)
    pcs = {}
    o = Layer(15220); rect(o, *DOOR, (6, 6, 8)); tangle(o, DOOR[0] + 20, DOOR[1] + 20, DOOR[2] - 20, DOOR[3] - 20, 15221, 26, (10, 40), k0=0.3, k1=0.9, grid=22); clip_rect(o, *DOOR); pcs['open'] = (o, NONE)
    sg = Layer(15222); rect(sg, 1090, 500, 1330, 720, (236, 232, 220)); box(sg, 1090, 500, 1330, 720, 6, (190, 30, 30))
    pcs['sign'] = (sg, CK, lambda im, off: [text_on(im, off, 1210, 545 + i * 65, t, FI, 40, (180, 24, 26)) for i, t in enumerate(('NO TOOLS', 'NO VIOLENCE', 'NO REPAIRS'))])
    pcs['guard'] = person(560, 930, 0.3, 15223, GUARD, sh_r=-14, el_r=-20, look=(1, 0.6), head=6)
    L = Layer(15224); pipe(L, [(760, 1000), (760, 900), (830, 900)], 46, 'rust', 1.0, 5, open_end=True, joints=False)
    for q in range(8): L.oval(700 + q * 17, 1000 + (q % 3) * 6, 18, 10, (74, 62, 50))
    pcs['nose'] = (L, FIG)
    L = Layer(15225); rect(L, 826, 868, 862, 932, (200, 60, 40)); L.oval(862, 900, 12, 33, (230, 90, 60)); band(L, [(826, 872), (826, 928)], 5, (240, 200, 60)); pcs['cap'] = (L, FIG)
    L = Layer(15226)
    pipe(L, [(240, 700), (-60, 700)], 54, 'iron', 1.0, 6); pipe(L, [(1680, 640), (1980, 640)], 60, 'rust', 1.0, 7); pipe(L, [(1680, 720), (1800, 720), (1800, 860), (1980, 860)], 40, 'steel', 1.0, 8); pipe(L, [(240, 620), (120, 620), (120, 840), (-60, 840)], 40, 'rust', 1.0, 9)
    pcs['arms'] = (L, FIG)
    L = Layer(15227)
    pipe(L, [(240, 700), (190, 700)], 54, 'iron', 1.0, 6, joints=False, open_end=True); pipe(L, [(1680, 640), (1730, 640)], 60, 'rust', 1.0, 7, joints=False, open_end=True); pcs['stubs'] = (L, FIG)
    def saw(l, m):
        w = m.J()['wr_r' if m.p['look'][0] < 0 else 'wr_l']; sd = -1 if m.p['look'][0] < 0 else 1
        rect(l, w[0] - 26, w[1] - 16, w[0] + 26, w[1] + 26, (220, 160, 40)); l.oval(w[0] + sd * 60, w[1] + 6, 40, 40, (170, 174, 180)); l.oval(w[0] + sd * 60, w[1] + 6, 10, 10, (60, 60, 64))
    L = Layer(15228)
    for x, sd in ((330, -1), (1600, 1)):
        m = Man(x, S8.feet(910, 0.32), 0.32, look=(sd, 0.3), head=-sd * 6, **{**OVER, **(dict(sh_r=-60, el_r=-20, hand_r='grip') if sd < 0 else dict(sh_l=60, el_l=20, hand_l='grip'))}); m.draw(L); saw(L, m)
    pcs['saws'] = (L, FIG)
    L = Layer(15229); team3(L, 700, 980, 0.32, 210); pcs['team'] = (L, FIG)
    return cv, pcs, dict(door=list(DOOR))


# ================================================================ kitchen
TAP = (1010, 500)


@piece_set
def kitchen():
    cv = background((206, 196, 168), (180, 164, 134), 15401)
    s = Layer(15402); full(s, (208, 198, 166))
    for x in range(0, 1960, 90): band(s, [(x, -10), (x, 660)], 10, (198, 186, 152))
    rect(s, 760, 90, 1260, 400, (120, 92, 64)); rect(s, 784, 112, 1236, 380, (188, 210, 220)); rect(s, 1004, 112, 1016, 380, (120, 92, 64))
    s.fill([(784, 330), (900, 290), (1000, 320), (1120, 270), (1236, 310), (1236, 380), (784, 380)], (146, 128, 122)); rect(s, 1090, 236, 1200, 320, (110, 76, 64)); s.fill([(1080, 238), (1145, 200), (1210, 238)], (70, 56, 54), smooth=False)
    for x0 in (784, 1160): s.fill([(x0 - 40, 100), (x0 + 90, 100), (x0 + 60, 250), (x0 - 40, 390)] if x0 < 1000 else [(x0 - 10, 100), (x0 + 120, 100), (x0 + 120, 390), (x0 + 20, 250)], (190, 84, 74))
    rect(s, 480, 620, 1700, 660, (150, 108, 70)); rect(s, 500, 660, 1680, 980, (112, 138, 128))
    for x in range(520, 1450, 230): box(s, x, 690, x + 200, 950, 4, (82, 106, 98)); s.dot(x + 180, 820, 7, (210, 190, 120))
    s.fill([(-20, 960), (1940, 960), (1940, 1100), (-20, 1100)], (150, 96, 70))
    for q in range(20): band(s, [(q * 110 - 60, 960), (q * 140 - 340, 1100)], 2, (120, 74, 54))
    rect(s, 840, 604, 1200, 632, (196, 200, 204)); rect(s, 866, 612, 1174, 700, (150, 156, 162)); rect(s, 880, 620, 1160, 690, (112, 118, 124))
    pipe(s, [(1090, 610), (1090, 470), (1010, 470), (1010, 506)], 22, 'new', 1.0, 3, joints=False); valve(s, 1090, 470, 20, (180, 184, 190))
    s.stroke([(300, 200), (300, 270)], 4, (90, 70, 50)); s.oval(300, 190, 60, 60, (240, 236, 222)); s.stroke([(300, 190), (300, 150)], 4, (40, 36, 34)); s.stroke([(300, 190), (328, 200)], 4, (40, 36, 34))
    put(cv, s, cut=False, shadow=None, wash=0.06, pool=0)
    pcs = {}
    def glass(rgb):
        def f(l, m):
            w = m.J()['wr_l']; x, y = w[0] + 14, w[1] - 30
            l.fill([(x - 26, y - 40), (x + 26, y - 40), (x + 20, y + 36), (x - 20, y + 36)], (206, 224, 230), smooth=False)
            if rgb: l.fill([(x - 23, y - 6), (x + 23, y - 6), (x + 19, y + 33), (x - 19, y + 33)], rgb, smooth=False)
        return f
    pcs['mum'] = person(810, 1010, 0.42, 15410, MUM, after=glass((170, 206, 226)), sh_l=44, el_l=50, hand_l='grip', look=(1, 0.3), head=6)
    pcs['mum_black'] = person(810, 1010, 0.42, 15411, MUM, after=glass((20, 14, 14)), sh_l=44, el_l=50, hand_l='grip', look=(1, 0.6), head=8, face='afraid')
    pcs['mum_back'] = person(720, 1010, 0.42, 15412, MUM, sh_l=60, el_l=70, sh_r=-60, el_r=-70, hand_l='open', hand_r='open', look=(1, 0.8), head=-8, face='afraid')
    pcs['dad'] = person(1440, 1010, 0.43, 15413, DAD, sh_r=-20, el_r=-60, look=(-1, 0.2), head=-6)
    L = Layer(15414); band(L, [(1010, 506), (1010, 640)], 13, (176, 212, 230)); band(L, [(1007, 506), (1007, 640)], 4, (230, 244, 250)); pcs['water'] = (L, NONE)
    L = Layer(15415); band(L, [(1010, 506), (1011, 640)], 18, (18, 12, 12)); band(L, [(1005, 506), (1006, 640)], 4, (70, 54, 50)); L.oval(1015, 652, 110, 24, (18, 12, 12)); L.oval(980, 646, 26, 5, (70, 54, 50)); pcs['black'] = (L, NONE)
    L = Layer(15416)
    for q in range(11): a = q * 0.57; r = 34 + (q % 4) * 26; x, y = 900 + math.cos(a) * r * 1.6, 1026 + math.sin(a) * r * 0.4; L.fill([(x, y - 16), (x + 14, y + 6), (x - 12, y + 8)], (206, 224, 230), smooth=False)
    pcs['shards'] = (L, FIG)
    sp = Layer(15417); sp.oval(910, 1030, 130, 26, (18, 12, 12)); pcs['spill'] = (sp, NONE)
    return cv, pcs, dict(tap=list(TAP))


# ================================================================ cellar
HOLE = (1500, 440)


@piece_set
def cellar():
    cv = background((70, 58, 52), (34, 28, 26), 15501)
    s = Layer(15502); g = R(15503); full(s, (56, 46, 42))
    for r_, y in enumerate(range(-20, 830, 46)):
        for x in range(-120 + (r_ % 2) * 56, 1960, 112): rect(s, x + 3, y + 3, x + 109, y + 43, dark((128, 80, 64), g.uniform(0.72, 1.08)))
    s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (74, 68, 64))
    for _ in range(80): s.oval(g.uniform(0, 1920), g.uniform(840, 1080), g.uniform(10, 40), g.uniform(3, 8), dark((74, 68, 64), g.uniform(0.8, 1.1)))
    for i in range(8): rect(s, -20, 260 + i * 80, 120 + i * 48, 292 + i * 80, (112, 80, 54)); rect(s, -20, 292 + i * 80, 110 + i * 48, 306 + i * 80, (70, 48, 34))
    pipe(s, [(-60, 90), (1980, 90)], 34, 'iron', 0.8, 11); pipe(s, [(760, -40), (760, 90), (760, 830)], 26, 'steel', 0.8, 12)      # the honest house pipes
    rect(s, 860, 640, 1080, 830, (104, 74, 50)); box(s, 860, 640, 1080, 830, 5, (70, 48, 34)); rect(s, 900, 560, 1040, 640, (120, 88, 58)); box(s, 900, 560, 1040, 640, 5, (70, 48, 34))
    put(cv, s, cut=False, shadow=None, wash=0.07, pool=0)
    pcs = {}
    def crack(l, r, seed):
        gg = np.random.default_rng(seed); l.oval(HOLE[0], HOLE[1], 84, 78, (16, 12, 12))
        for q in range(9):
            a = q * 0.7 + gg.uniform(-0.2, 0.2); p = [(HOLE[0] + math.cos(a) * 60, HOLE[1] + math.sin(a) * 60)]
            for j in range(3): a += gg.uniform(-0.5, 0.5); p.append((p[-1][0] + math.cos(a) * r / 3, p[-1][1] + math.sin(a) * r / 3))
            l.stroke(p, 6, (18, 12, 12))
    for nm, r in (('crack1', 60), ('crack2', 150)): L = Layer(15510 + r); crack(L, r, 8); pcs[nm] = (L, NONE)
    for nm, x1, tail in (('p1', 1340, None), ('p2', 1180, None), ('p3', 1180, 620), ('p4', 1180, 830)):
        L = Layer(15520 + len(pcs)); pts = [HOLE, (x1, HOLE[1])] + ([(x1, tail)] if tail else []); pipe(L, pts, 92, 'flesh', 1.0, 21, open_end=nm != 'p4'); pcs[nm] = (L, dict(rim_rgb=(190, 160, 150), shadow=(8, 12)))
    L = Layer(15530); rect(L, 1140, 396, 1184, 486, (150, 150, 156)); L.oval(1140, 441, 16, 46, (190, 190, 196)); band(L, [(1184, 398), (1184, 484)], 6, (90, 90, 96))
    for q in (-28, 0, 28): L.oval(1162, 441 + q, 6, 6, (80, 80, 86))
    pcs['capped'] = (L, FIG)
    def torch(l, m):
        w = m.J()['wr_l']; l.capsule((w[0], w[1] + 4), (w[0] + 60, w[1] - 6), 13, 18, (40, 40, 44)); l.oval(w[0] + 66, w[1] - 7, 10, 20, (255, 246, 200))
    pcs['dad'] = person(560, 960, 0.4, 15531, DAD, after=torch, sh_l=70, el_l=20, hand_l='grip', look=(1, -0.2), head=6, face='afraid')
    L = Layer(15532); m = Man(300, S8.feet(790, 0.36), 0.36, sh_l=60, el_l=20, hand_l='grip', look=(1, 0.4), head=8, hip_l=14, kn_l=-20, **DAD); m.draw(L); torch(L, m); pcs['dad_stairs'] = (L, FIG)
    dst = Layer(15533); gg = R(5)
    for _ in range(26): dst.oval(HOLE[0] + gg.uniform(-130, 60), gg.uniform(824, 850), gg.uniform(6, 18), gg.uniform(4, 9), dark((128, 80, 64), gg.uniform(0.7, 1.1)))
    pcs['rubble'] = (dst, FIG)
    return cv, pcs, dict(hole=list(HOLE))


# ================================================================ maze
@piece_set
def maze():
    cv = background((20, 20, 24), (12, 12, 14), 15601)
    s = Layer(15602); full(s, (12, 12, 14)); tangle(s, 0, 0, 1920, 900, 15603, 120, (12, 84), k0=0.18, k1=0.8)
    s.fill([(-20, 900), (1940, 890), (1940, 1100), (-20, 1100)], (36, 34, 36))
    for i in range(9): pipe(s, [(-60, 930 + i * 20), (1980, 924 + i * 20)], 20 + i, ['iron', 'rust', 'steel'][i % 3], 0.4 + 0.03 * i, 15650 + i)
    put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}
    fr = Layer(15604)
    for pts, w, kd in (([(-60, 60), (330, 60), (330, -80)], 110, 'rust'), ([(120, 1140), (120, 380), (-60, 380)], 130, 'iron'), ([(1980, 180), (1690, 180), (1690, -80)], 120, 'steel'), ([(1830, 1140), (1830, 520), (1980, 520)], 140, 'rust')):
        pipe(fr, pts, w, kd, 0.62, int(w))
    pcs['front'] = (fr, dict(rim_rgb=(80, 76, 72), shadow=(10, 14)))
    for nm, x in (('sh_a', 1300), ('sh_b', 1210)):                       # the pipe that moves while we look away
        L = Layer(15605 + x); pipe(L, [(x, -60), (x, 420), (x + 220, 420), (x + 220, 1000)], 66, 'rust', 0.9, 31, open_end=True); pcs[nm] = (L, dict(rim_rgb=(110, 100, 92), shadow=(7, 10)))
    L = Layer(15610); pipe(L, [(1980, 560), (1180, 560), (1180, 760)], 74, 'rust', 1.0, 32, open_end=False); valve(L, 1290, 540, 50); pcs['leak'] = (L, dict(rim_rgb=(130, 120, 108), shadow=(7, 10)))
    def wrench(l, m, sd='l', up=1):
        w = m.J()['wr_' + sd]; a = (w[0] + 20, w[1] - 90 * up); band(l, [(w[0] - 4, w[1] + 50 * up), a], 22, INKC); band(l, [(w[0] - 4, w[1] + 48 * up), a], 17, (186, 190, 196))
        l.oval(a[0], a[1], 32, 30, INKC); l.oval(a[0], a[1], 28, 26, (186, 190, 196)); l.fill([(a[0] - 6, a[1] - 34), (a[0] + 22, a[1] - 34), (a[0] + 12, a[1] + 2), (a[0] - 2, a[1] + 2)], (20, 18, 20), smooth=False)
    pcs['worker'] = person(960, 980, 0.42, 15611, OVER, after=lambda l, m: wrench(l, m), sh_l=96, el_l=26, hand_l='grip', look=(1, -0.1), head=6)
    pcs['worker_hit'] = person(860, 980, 0.42, 15612, OVER, sh_l=150, el_l=-60, sh_r=-150, el_r=60, hand_l='open', hand_r='open', look=(1, 0), head=-14, face='afraid', hip_r=-20, hip_l=16)
    pcs['worker_run'] = person(620, 980, 0.42, 15613, OVER, sh_l=48, el_l=80, sh_r=-60, el_r=-70, hand_l='open', hand_r='open', look=(-1, 0), head=-12, face='afraid', hip_r=-44, kn_r=40, hip_l=36, kn_l=-10)
    pcs['worker_run2'] = person(620, 966, 0.42, 15616, OVER, sh_l=22, el_l=70, sh_r=-28, el_r=-86, hand_l='open', hand_r='open', look=(-1, 0), head=-14, face='afraid', hip_r=-10, kn_r=6, hip_l=8, kn_l=62)
    pcs['worker_hit2'] = person(850, 984, 0.42, 15617, OVER, sh_l=55, el_l=150, sh_r=-55, el_r=-150, hand_l='open', hand_r='open', look=(-1, 0.3), head=-20, face='afraid', hip_r=-26, kn_r=24, hip_l=24, kn_l=-22)
    L = Layer(15614); L.oval(960, 990, 330, 46, (24, 18, 18)); L.oval(860, 980, 80, 9, (80, 74, 70)); band(L, [(820, 992), (1070, 968)], 34, INKC); band(L, [(820, 992), (1070, 968)], 28, (186, 190, 196)); L.oval(1086, 966, 44, 36, INKC); L.oval(1086, 966, 39, 31, (186, 190, 196))
    L.fill([(1096, 930), (1140, 944), (1100, 974), (1080, 966)], (24, 18, 18), smooth=False); pcs['wrench'] = (L, dict(rim_rgb=(150, 144, 136), shadow=(4, 6)))
    L = Layer(15615); rect(L, 104, 300, 446, 946, INKC); rect(L, 110, 306, 440, 944, (92, 78, 66)); rect(L, 138, 336, 412, 944, (240, 214, 160)); rect(L, 162, 372, 388, 944, (250, 234, 196)); rect(L, 190, 420, 360, 944, (255, 248, 226))
    L.fill([(138, 336), (184, 366), (184, 930), (138, 944)], (128, 108, 90), smooth=False); L.oval(174, 650, 6, 8, INKC); L.fill([(138, 944), (412, 944), (560, 1010), (60, 1010)], (214, 186, 134), smooth=False); pcs['exit'] = (L, NONE)
    def clip(l, m):
        w = m.J()['wr_r']; rect(l, w[0] - 44, w[1] - 84, w[0] + 54, w[1] + 40, (150, 120, 80)); rect(l, w[0] - 34, w[1] - 70, w[0] + 44, w[1] + 30, (240, 238, 230))
    pcs['res'] = person(700, 980, 0.42, 15616, LABC, after=clip, sh_r=-40, el_r=-80, hand_r='grip', sh_l=80, el_l=20, hand_l='point', look=(1, 0), head=4)
    L = Layer(15617); team3(L, 620, 980, 0.42, 300); pcs['team'] = (L, FIG)
    L = Layer(15618); team3(L, 700, 980, 0.42, 250, pose=[dict(look=(0.6, 0), face='afraid', sh_r=-20, el_r=-70, hand_r='fist'), dict(look=(0, 0), face='afraid', sh_l=20, el_l=30), dict(look=(0.9, 0), face='afraid', sh_l=60, el_l=30, hand_l='open')]); pcs['team_af'] = (L, FIG)
    L = Layer(15619)                                                      # the sealed wall: the rope grown into the pipes
    for i in range(9): pipe(L, [(1330 + i * 72, -60), (1330 + i * 72, 1140)], 74, ['iron', 'rust', 'bone', 'steel', 'rust'][i % 5], 0.85, 400 + i)
    L.oval(1400, 700, 40, 34, INKC); L.oval(1400, 700, 32, 27, (150, 92, 60)); rope(L, (900, 760), (1396, 700), 110, 14); pcs['wall'] = (L, dict(rim_rgb=(130, 120, 110), shadow=(2, 10)))
    pcs['third'] = person(860, 990, 0.46, 15620, THREE, after=lambda l, m: (lamp_on(l, m), gps_on(l, m)), sh_l=50, el_l=30, hand_l='open', look=(1, 0.1), head=6, face='afraid')
    two = lambda l, m: (lamp_on(l, m), gps_on(l, m))
    L = Layer(15621)
    pipe(L, [(1420, -60), (1420, 1140)], 150, 'flesh', 0.95, 56)
    m2 = Man(1040, S8.feet(980, 0.46), 0.46, **{**TWO, **dict(sh_l=70, el_l=20, hand_l='grip', look=(1, 0), head=4)}); m2.draw(L); two(L, m2); w = m2.J()['wr_l']
    band(L, [(w[0] + 24, w[1]), (w[0] + 92, w[1] - 14)], 13, (200, 206, 214)); band(L, [(w[0] - 8, w[1] + 6), (w[0] + 30, w[1] - 2)], 17, (120, 30, 30)); pcs['knife'] = (L, FIG)
    pcs['stop'] = person(690, 980, 0.46, 15622, LEAD, after=two, sh_l=74, el_l=16, hand_l='open', look=(1, 0), head=8, face='afraid')
    L = Layer(15623); team = [(760, LEAD, dict(look=(0.5, 0), face='afraid', sh_l=16, el_l=30)), (1040, THREE, dict(look=(-0.5, 0), face='afraid', sh_r=-16, el_r=-30))]
    for x, d, p in team[::-1]: m = Man(x, S8.feet(980, 0.46), 0.46, **{**d, **p}); m.draw(L); two(L, m)
    pcs['pair'] = (L, FIG)
    L = Layer(15624); pipe(L, [(560, -60), (560, 300), (1340, 300), (1340, -60)], 120, 'iron', 0.9, 55); L.oval(950, 352, 70, 26, (6, 4, 4)); pcs['over'] = (L, dict(rim_rgb=(130, 124, 116), shadow=(8, 12)))
    return cv, pcs, dict(leak=[1180, 760], exit=[275, 640])


# ================================================================ mat
@piece_set
def mat():
    cv = background((58, 60, 66), (28, 28, 32), 15701)
    s = Layer(15702); full(s, (50, 52, 58)); tangle(s, 0, 0, 1920, 1080, 15703, 46, (10, 40), k0=0.2, k1=0.36); s.vgrad(0, 1080, 0.9, 0.55); put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}; rim = dict(rim_rgb=(196, 190, 178), shadow=(12, 18))
    for i, nm in enumerate(('steel', 'wood', 'glass', 'granite', 'ash', 'bone', 'flesh')):
        L = Layer(15710 + i); pipe(L, [(-80, 470), (2000, 470)], 300, nm, 1.0, 600 + i); pcs[nm] = (L, rim)
    L = Layer(15720)
    for i, (nm, y) in enumerate((('lead', 270), ('copper', 520), ('pvc', 770))): pipe(L, [(420, y), (1500, y)], 130, nm, 1.0, 700 + i, open_end=True)
    pcs['normal'] = (L, rim)
    for i, y in enumerate((270, 520, 770)):
        L = Layer(15721 + i); L.stroke([(480, y - 80), (1440, y + 80)], 22, (210, 26, 28)); L.stroke([(1440, y - 80), (480, y + 80)], 22, (210, 26, 28)); pcs['x%d' % i] = (L, NONE)
    L = Layer(15730); pipe(L, [(560, -60), (560, 1140)], 20, 'steel', 1.0, 710); pcs['thin'] = (L, rim)
    L = Layer(15731); hand(L, (270, 590), -100, 'point', 3.0, (214, 178, 150), side=1); limb(L, (-120, 700), (276, 588), 90, 58, (226, 228, 232)); pcs['finger'] = (L, rim)
    L = Layer(15732); L.oval(1360, 540, 340, 340, INKC); L.oval(1360, 540, 330, 330, KIND['iron']); L.oval(1340, 524, 310, 310, mix(KIND['iron'], (255, 255, 255), 0.18)); L.oval(1360, 540, 270, 270, (8, 8, 10))
    for q in range(12): a = q * math.pi / 6; L.oval(1360 + math.cos(a) * 300, 540 + math.sin(a) * 300, 15, 15, (50, 50, 56))
    pcs['wide'] = (L, rim)
    m = Man(1360, 560, 0.46, **{**OVER, **dict(kneel=True, look=(0, 0), sh_r=-24, el_r=0, sh_l=24, el_l=0, face='afraid')}); L = Layer(15733); m.draw(L); clip_rect(L, 1000, 200, 1720, 740); a_ = np.asarray(L.ink).copy(); a_[740 * SS:] = 0; L.ink = Image.fromarray(a_); pcs['crawl'] = (L, NONE)
    L = Layer(15734); pipe(L, [(-80, 340), (2000, 340)], 210, 'new', 1.0, 720); pcs['newp'] = (L, rim)
    L = Layer(15735); pipe(L, [(-80, 740), (2000, 740)], 210, 'rust', 1.0, 721); L.oval(960, 840, 60, 12, (14, 8, 6)); pcs['rusted'] = (L, rim)
    return cv, pcs, {}


# ================================================================ flesh: close
FY = 560


@piece_set
def flesh():
    cv = background((36, 26, 28), (14, 10, 12), 15801)
    s = Layer(15802); full(s, (20, 16, 18)); tangle(s, 0, 0, 1920, 1080, 15803, 40, (20, 90), kinds=('flesh', 'bone', 'rust', 'iron'), k0=0.14, k1=0.42); put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}; rim = dict(rim_rgb=(190, 150, 140), shadow=(10, 16)); base = KIND['flesh']
    L = Layer(15810); pipe(L, [(-100, FY), (2020, FY)], 420, 'flesh', 1.0, 801); pcs['pipe'] = (L, rim)
    glove = (214, 178, 150)
    L = Layer(15811); hand(L, (700, 900), 168, 'open', 5.0, glove, side=1); limb(L, (560, 1280), (706, 890), 150, 96, ORANGE['shirt']); pcs['hand'] = (L, rim)
    L = Layer(15812); hand(L, (760, 860), 165, 'fist', 5.0, glove, side=1); limb(L, (600, 1260), (766, 850), 150, 96, ORANGE['shirt']); pcs['fist'] = (L, rim)
    L = Layer(15831); hand(L, (700, 900), 168, 'open', 5.0, glove, side=1); limb(L, (560, 1280), (706, 890), 150, 96, (226, 228, 232)); pcs['hand_lab'] = (L, rim)
    L = Layer(15832); pipe(L, [(1180, -100), (1180, 1180)], 460, 'flesh', 1.0, 803, joints=False); pcs['up2'] = (L, rim)
    # the hand pressed out from inside: the same skin, only light and shadow
    L = Layer(15813); hand(L, (1196, 730), 176, 'open', 2.95, dark(base, 0.62), side=-1, nails=False); pcs['press_s'] = (fade(L, 0.75), NONE)
    L = Layer(15814); hand(L, (1186, 720), 176, 'open', 2.8, mix(base, (255, 255, 255), 0.12), side=-1, nails=False); pcs['press'] = (L, NONE)
    L = Layer(15815)                                                      # a face pressed out from inside
    x, y = 1180, 540; L.oval(x + 12, y + 16, 150, 186, dark(base, 0.6)); L.oval(x, y, 146, 182, mix(base, (255, 255, 255), 0.06))
    for sd in (-1, 1): L.oval(x + sd * 56, y - 24, 38, 27, dark(base, 0.52)); L.oval(x + sd * 56, y - 18, 30, 18, dark(base, 0.72)); L.stroke([(x + sd * 22, y - 66), (x + sd * 92, y - 70)], 9, dark(base, 0.66))
    L.fill([(x - 14, y - 20), (x + 14, y - 20), (x + 28, y + 50), (x - 28, y + 50)], mix(base, (255, 255, 255), 0.2)); L.stroke([(x - 28, y + 54), (x, y + 62), (x + 28, y + 54)], 7, dark(base, 0.6))
    L.oval(x, y + 112, 44, 34, dark(base, 0.4)); L.oval(x, y + 118, 32, 22, dark(base, 0.25)); pcs['face'] = (L, NONE)
    def headm(l, m): lamp_on(l, m)
    for nm, kw in (('ear', dict(look=(-1, 0.1), face='normal')), ('ear_af', dict(look=(0, 0), face='afraid'))):
        L = Layer(15816 + len(pcs)); m = Man(560, 700, 1.35, head=24, sh_l=60, el_l=70, hand_l='open', **{**LEAD, **kw}); m.draw(L); headm(L, m); pcs[nm] = (L, rim)
    L = Layer(15830); pipe(L, [(1180, -100), (1180, 1180)], 460, 'flesh', 1.0, 802); pcs['up'] = (L, rim)
    return cv, pcs, dict(fy=FY)


# ================================================================ flock
@piece_set
def flock():
    cv = background((30, 22, 24), (12, 8, 10), 15901)
    s = Layer(15902); full(s, (16, 12, 14)); tangle(s, 0, 0, 1920, 1080, 15903, 74, (16, 112), kinds=('flesh', 'flesh', 'flesh', 'bone', 'flesh', 'rust'), k0=0.2, k1=0.96); put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}; g = np.random.default_rng(4); base = KIND['flesh']
    L = Layer(15904)
    for x, y, r, k in ((250, 716, 50, 0.95), (570, 716, 54, 0.95), (870, 716, 50, 0.95), (420, 956, 50, 0.95), (990, 956, 52, 0.95), (1580, 476, 50, 0.95), (1810, 476, 46, 0.95), (1660, 836, 52, 0.95)):
        c = dark(base, k); L.oval(x + 5, y + 7, r * 0.94, r * 1.16, dark(c, 0.62)); L.oval(x, y, r * 0.92, r * 1.14, mix(c, (255, 255, 255), 0.05))
        for sd in (-1, 1): L.oval(x + sd * r * 0.38, y - r * 0.16, r * 0.24, r * 0.17, dark(c, 0.5)); L.oval(x + sd * r * 0.38, y - r * 0.12, r * 0.18, r * 0.11, dark(c, 0.7))
        L.oval(x, y + r * 0.64, r * 0.25, r * 0.2, dark(c, 0.32)); L.stroke([(x - 2, y), (x - r * 0.12, y + r * 0.32), (x + r * 0.1, y + r * 0.34)], r * 0.05 + 1, dark(c, 0.6))
    fade(L, 0.86)
    pcs['faces'] = (L, NONE)
    return cv, pcs, {}


# ================================================================ control
SCR = (560, 130, 1400, 640)


@piece_set
def control():
    cv = background((40, 46, 54), (22, 24, 30), 16001)
    s = Layer(16002); full(s, (44, 50, 58))
    for x in range(0, 1960, 240): band(s, [(x, -10), (x, 800)], 3, (34, 40, 48))
    rect(s, SCR[0] - 30, SCR[1] - 30, SCR[2] + 30, SCR[3] + 30, (22, 24, 28)); rect(s, *SCR, (8, 22, 16)); rect(s, 940, 670, 1020, 760, (22, 24, 28))
    for x, y in ((120, 200), (120, 430), (1500, 200)): rect(s, x, y, x + 330, y + 190, (24, 26, 30)); rect(s, x + 14, y + 14, x + 316, y + 176, (20, 34, 40))
    s.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (74, 66, 60)); rect(s, -20, 760, 1940, 782, (104, 92, 82)); rect(s, 620, 800, 1240, 850, (30, 32, 36))
    for r_ in range(3):
        for c in range(24): rect(s, 632 + c * 25, 806 + r_ * 14, 652 + c * 25, 816 + r_ * 14, (110, 114, 120))
    rect(s, 1470, 560, 1800, 800, (36, 36, 40)); s.oval(1590, 680, 92, 92, (20, 20, 22)); s.oval(1590, 680, 76, 76, (60, 60, 66)); s.oval(1590, 680, 26, 26, (24, 24, 26))
    for q in range(4): s.oval(1740, 600 + q * 50, 13, 13, (150, 150, 156))
    put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}
    HEADSET = dict(LABC, shirt=(90, 104, 130), shirt_d=(66, 78, 100))
    def hs(l, m): hx, hy = head_of(m); k = m.k; l.stroke([(hx - 108 * k, hy), (hx - 80 * k, hy - 130 * k), (hx, hy - 160 * k), (hx + 80 * k, hy - 130 * k), (hx + 108 * k, hy)], 13 * k, (24, 24, 26)); [l.oval(hx + sd * 110 * k, hy + 8 * k, 26 * k, 38 * k, (24, 24, 26)) for sd in (-1, 1)]
    pcs['tech'] = person(420, 1500, 0.78, 16010, HEADSET, after=hs, back=True, head=8)
    def pencil(l, m):
        hs(l, m); w = m.J()['wr_l']; rect(l, w[0] - 130, w[1] + 40, w[0] + 40, w[1] + 60, (240, 236, 224)); band(l, [(w[0] - 20, w[1] + 44), (w[0] + 34, w[1] - 40)], 9, (236, 190, 50))
    pcs['tech_l'] = person(1230, 1340, 0.62, 16011, HEADSET, after=pencil, sh_l=24, el_l=-60, hand_l='grip', look=(1, 0), head=14)
    return cv, pcs, dict(scr=list(SCR), spk=[1590, 680])


# ================================================================ file
SCALE_Y = 470; SCALE_X = (720, 960, 1200)
MAPB = [(560, 300), (720, 250), (900, 290), (1240, 270), (1390, 360), (1420, 560), (1370, 760), (1180, 830), (900, 830), (680, 780), (560, 580)]


@piece_set
def file():
    cv = S1.file()[0]; pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(16101)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X): rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1130, 150, 1360, 390, (240, 236, 226)); rect(pg, 1144, 164, 1346, 376, (14, 14, 16)); tangle(pg, 1174, 194, 1316, 346, 16102, 0)
    for q in range(5): pipe(pg, [(1160 + q * 42, 176), (1160 + q * 42, 364)], 26, ['rust', 'iron', 'bone', 'steel', 'flesh'][q], 0.95, 16103 + q)
    LINES = ['Item #: SCP-015', 'Object Class: Euclid', '', 'A mass of pipes, vents, boilers', 'and plumbing, filling a warehouse.', '', 'Over 190 km of pipe.']
    def post_pg(im, off):
        text_on(im, off, 800, 210, 'SCP-015', FI, 80, (40, 36, 34)); text_on(im, off, 800, 300, 'THE PIPE NIGHTMARE', FI, 40, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(16110 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    rg = Layer(16114); rg.stroke(ell(SCALE_X[1], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (rg, NONE)

    # the street from above: the warehouse in the middle, eleven buildings
    mp = sheet(16120, 440, 130, 1500, 960, (206, 210, 196)); g = R(16121)
    for a, b in (((440, 440), (1504, 420)), ((440, 690), (1504, 690)), ((810, 130), (800, 960)), ((1110, 130), (1120, 960))): band(mp, [a, b], 40, (236, 234, 222))
    for x, y in MAPB: rect(mp, x - 44, y - 34, x + 44, y + 34, (150, 146, 136)); box(mp, x - 44, y - 34, x + 44, y + 34, 3, (90, 86, 80))
    pcs['map'] = (mp, CK)
    wh = Layer(16122); rect(wh, 850, 470, 1070, 650, (120, 66, 54)); box(wh, 850, 470, 1070, 650, 5, (60, 34, 30)); pcs['mapware'] = (wh, dict(rim_rgb=(90, 60, 50), shadow=(4, 6)), lambda im, off: text_on(im, off, 960, 560, 'SCP-015', FI, 46, (240, 230, 214)))
    pl = sheet(16123, 440, 130, 1500, 960, (52, 82, 124))
    for x in range(480, 1500, 40): band(pl, [(x, 134), (x, 956)], 1, (72, 104, 146))
    for y in range(160, 960, 40): band(pl, [(444, y), (1500, y)], 1, (72, 104, 146))
    W_ = (226, 236, 246); box(pl, 760, 380, 1180, 720, 7, W_); gg = np.random.default_rng(3)
    for q in range(26):
        x, y = gg.uniform(780, 1160), gg.uniform(400, 700); x2, y2 = gg.uniform(780, 1160), gg.uniform(400, 700); pl.stroke([(x, y), (x2, y), (x2, y2)], 3, (160, 188, 220), smooth=False, taper=False)
    pcs['plan'] = (pl, CK)
    rn = Layer(16124)
    for a in range(0, 1320, 40):
        P = [(660, 280), (1280, 280), (1280, 820), (660, 820), (660, 280)]
    for (c, u) in along([(660, 280), (1280, 280), (1280, 820), (660, 820), (660, 280)], 40, 0): rn.stroke([(c[0], c[1]), (c[0] + u[0] * 22, c[1] + u[1] * 22)], 7, (240, 90, 70), taper=False)
    rn.stroke([(664, 550), (756, 550)], 5, (250, 220, 90), taper=False); rn.stroke([(664, 530), (664, 570)], 5, (250, 220, 90), taper=False); rn.stroke([(756, 530), (756, 570)], 5, (250, 220, 90), taper=False)
    pcs['gap'] = (rn, NONE, lambda im, off: text_on(im, off, 710, 500, '2 M', FI, 44, (250, 220, 90)))

    lg = sheet(16130)
    ROWS = ['North wall, 2 pipes. SEALED', 'Loading door. SEALED', 'Drain, east side. SEALED', 'Under the fence. SEALED', 'North wall, again. SEALED', 'Roof, 5 pipes. SEALED', 'Drain, east side. SEALED', 'North wall, again. SEALED', 'Gate post. SEALED', 'North wall, again. SEALED']
    def post_lg(im, off):
        text_on(im, off, 960, 200, 'BREACH LOG', FI, 60, (40, 36, 34))
        for i, r in enumerate(ROWS): tl(im, off, 590, 300 + i * 64, r, FH, 30, (40, 50, 90))
    pcs['log'] = (lg, CK, post_lg)

    # the memorial wall
    mw = Layer(16140); rect(mw, 300, 90, 1620, 1000, (70, 72, 78)); rect(mw, 320, 110, 1600, 980, (92, 94, 100))
    def post_mw(im, off):
        text_on(im, off, 960, 170, 'SCP-015', FI, 64, (226, 220, 200))
        text_on(im, off, 960, 240, 'KILLED', FCB, 30, (220, 90, 80)); text_on(im, off, 960, 520, 'MISSING', FCB, 30, (240, 200, 110))
        for i in range(11): c, r_ = (i % 4, i // 4); text_on(im, off, 480 + c * 320, 300 + r_ * 58, ['R. ADLER', 'T. BRANDT', 'J. COLE', 'M. DIAZ', 'P. ELLISON', 'S. FOX', 'L. GRANT', 'D. HOLM', 'E. IRWIN', 'K. JANSEN', 'B. KEANE'][i], FTB, 30, (226, 220, 200))
    for i in range(20): c, r_ = (i % 5, i // 5); rect(mw, 380 + c * 240, 612 + r_ * 74, 560 + c * 240, 616 + r_ * 74, (226, 220, 200))
    pcs['wallm'] = (mw, CK, post_mw)
    for i in range(2):
        L = Layer(16141 + i); rect(L, 740 + i * 240, 612 + 4 * 74, 920 + i * 240, 618 + 4 * 74, (230, 60, 50)); pcs['more%d' % i] = (L, NONE)
    sg = Layer(16143); rect(sg, 460, 170, 1460, 910, (236, 232, 220)); box(sg, 480, 190, 1440, 890, 14, (190, 30, 30)); pcs['sign'] = (sg, CK)
    for i, t in enumerate(('NO TOOLS', 'NO VIOLENCE', 'NO REPAIRS')):
        L = Layer(16144 + i); rect(L, 560, 260 + i * 210, 1360, 420 + i * 210, (190, 30, 30)); pcs['s%d' % i] = (L, dict(rim_rgb=(220, 200, 190), shadow=(4, 6)), (lambda im, off, i=i, t=t: text_on(im, off, 960, 340 + i * 210, t, FI, 120, (244, 238, 226))))
    pcs['blank'] = (sheet(16150), CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-015', FI, 80, (40, 36, 34)))
    def st(nm, lines, w, h_, rgb=RED, rot=0, seed=0, xy=(960, 540)): s_ = stamp(lines, w, h_, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-015', 'THE PIPE NIGHTMARE'], 1400, 380, rot=4, seed=71)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=72)
    return cv, pcs, dict(mapb=MAPB)


if __name__ == '__main__':
    for n in sys.argv[1:] or list(SETS):
        print(n); r = SETS[n](); S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
