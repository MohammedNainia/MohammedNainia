"""Cut-out sets for SCP-009 RED ICE (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-8.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Designs from the parked Short "Don't Warm Him Up" (redice/script.txt): the red ice (clear like glass, blood-red, fern frost),
the 2 m tank with three cooling units and the 30 M line, Dr. Lane (about 40, grey-flecked beard, glasses, grey coverall,
LEVEL 3 badge), the warm break room (fan heater, kettle, blanket, the poster under a coat). No Haru: the technician is a
white glove, a blue sleeve and an eye. Frost, lights, readouts, steam and flames are drawn live in anim.py.
  icehand   a bare hand on black rock under a shell of red ice (cold open)
  iceface   a hunter's face under red ice, eyes open; lids for the blink
  tank      the containment room: the tank, three cooling units, the readout, the 30 M line; Lane at the port; a worker
  desic     the DESICCATION door: a fan grille, a small window with a red-stained glove behind it
  village   a snowy Alaskan village at night; a hunter running
  shore     the rocky shore at dusk: the wrecked boat, the bodies in red ice, men in suits, the truck
  snow      a dial thermometer pushed into the snow (needle live)
  bench     a lab bench: the flask, the tea cup, the puddle and its crystal, the lighter, the blotter and its stain
  arm       a D-class in orange under a lamp; his forearm close; the red drop; the crystals
  file      the desk and every sheet: the page and danger scale, the redacted sheets, the test list, STAGE 4, the log, the
            O-5 memo, the coast map; stamps
  lane      Dr. Lane close: ok / cold / half / ice; a weak smile
  breakroom the warm break room: the heater, the kettle, the sink, the poster and the coat; Lane in the chair (ok / ice),
            the blanket; her glove with the mug
  mug       the mug close (steam and the red skin live)
  hands     her white glove holding his frozen hand; letting go
  glove     the black glove at the port; the seam split at the wrist; the bead
  corr      the corridor to the break room door; the drain in the floor
  eye       the technician's wide eye behind the porthole glass (episode 8's eyes set)
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S8 = _load('sets008', os.path.join(HOR, 'scp008_long', 'art', 'sets.py'))   # episode 8: the canvas, paper, helpers, the eyes set
import paper
from paper import Layer, sprite, background, put, R, SS
from folk import Man
from puppet import hand, limb, SKIN
S1 = S8.S1
text_on, stamp, graded, at = S1.text_on, S1.stamp, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
rect, box, ell, full, mix, tl, hazard_band = S8.rect, S8.box, S8.ell, S8.full, S8.mix, S8.tl, S8.hazard_band
NONE, CK, FM, FB, FH = S8.NONE, S8.CK, S8.FM, S8.FB, S8.FH
STEEL, STEEL_D, STEEL_L, HAZ_Y, RED2 = S8.STEEL, S8.STEEL_D, S8.STEEL_L, S8.HAZ_Y, S8.RED2
SCALE_C = S8.SCALE_C
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT                                                          # S8.save writes into our folder
SETS = {}
ICE = (176, 22, 38); ICE_L = (236, 110, 124); ICE_D = (92, 8, 18); ICE_HI = (255, 196, 204)
COLD_SK = (206, 196, 200); COLD_SKD = (150, 140, 150); GLASS_SK = (214, 120, 130); GLASS_SKD = (150, 50, 64)
SKIN_L = (226, 196, 172); SKIN_LD = (176, 140, 120); BEARD = (96, 88, 82); BEARD_G = (170, 166, 160)
COVER = (120, 124, 128); COVER_D = (88, 92, 96); HAIR_L = (70, 62, 56)
ORANGE = (226, 110, 40); ORANGE_D = (170, 76, 26); SCRUB = (150, 186, 206); SCRUB_D = (110, 140, 160); WGLOVE = (236, 238, 240)
PARKA = dict(shirt=(110, 84, 60), shirt_d=(80, 60, 42), pants=(70, 60, 50), pants_d=(50, 42, 36), boots=(40, 32, 26), hair='hood', hair_c=(150, 120, 90))
SUIT = dict(shirt=(230, 190, 40), shirt_d=(180, 146, 30), pants=(220, 180, 36), pants_d=(170, 140, 28), boots=(30, 30, 30), hair='helmet', hair_c=(236, 236, 230),
            face='blank')
DCLASS = dict(shirt=ORANGE, shirt_d=ORANGE_D, pants=ORANGE, pants_d=ORANGE_D, boots=(40, 36, 34), hair='bald', tag='D-9341')
WORKER = dict(shirt=COVER, shirt_d=COVER_D, pants=(80, 84, 90), pants_d=(60, 62, 68), boots=(30, 28, 28), hair='short', hair_c=(60, 46, 36))
LANE_FIG = dict(shirt=COVER, shirt_d=COVER_D, pants=(80, 84, 90), pants_d=(60, 62, 68), boots=(30, 28, 28), hair='short', hair_c=HAIR_L, beard=BEARD)


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def man(x, y, k, seed, rim=(170, 160, 150), **pose):
    l = Layer(seed); Man(x, y, k, **pose).draw(l); return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def shard(L, cx, cy, r, seed, rgb=ICE, hi=ICE_HI, n=7):
    """a jagged crystal of red ice"""
    g = R(seed); pts = []
    for q in range(n):
        a = q / n * 2 * math.pi + g.uniform(-0.2, 0.2); rr = r * g.uniform(0.55, 1.0) * (1.6 if q % 3 == 0 else 1.0)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8))
    L.fill(pts, rgb, smooth=False); L.stroke([pts[0], (cx, cy), pts[n // 2]], max(1.5, r * 0.06), hi, smooth=False, taper=False)


def ice_slab(L, pts, seed, cracks=9):
    """a slab of red ice over something: deep red body, lighter rim, white-pink cracks and trapped bubbles"""
    L.fill(pts, ICE); g = R(seed)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for _ in range(cracks):
        x, y = g.uniform(x0 + 40, x1 - 40), g.uniform(y0 + 30, y1 - 30); c = [(x, y)]
        for q in range(4): a = g.uniform(0, 2 * math.pi); c.append((c[-1][0] + math.cos(a) * g.uniform(30, 90), c[-1][1] + math.sin(a) * g.uniform(20, 60)))
        L.stroke(c, g.uniform(2, 4), ICE_HI, smooth=False)
    for _ in range(26): L.dot(g.uniform(x0 + 20, x1 - 20), g.uniform(y0 + 20, y1 - 20), g.uniform(2, 7), ICE_L)


# ================================================================ Dr Lane: head centre (x, y), scale s; frost 0..1, ice 0..1
def lane_art(L, x, y, s=1.0, frost=0.0, ice=0.0, seed=0):
    sk = mix(mix(SKIN_L, COLD_SK, frost), GLASS_SK, ice); skd = mix(mix(SKIN_LD, COLD_SKD, frost), GLASS_SKD, ice)
    cov = mix(COVER, (150, 70, 80), ice * 0.6); covd = mix(COVER_D, (110, 40, 50), ice * 0.6); brd = mix(mix(BEARD, BEARD_G, frost * 0.6), ICE_L, ice * 0.7)
    P = lambda u, v: (x + u * s, y + v * s)
    L.fill([P(-320, 300), P(-180, 210), P(-60, 190), P(60, 190), P(180, 210), P(320, 300), P(350, 900), P(-350, 900)], cov)
    L.fill([P(-60, 190), P(0, 300), P(60, 190)], covd)
    L.stroke([P(0, 300), P(0, 900)], 6 * s + 1, covd, taper=False)                                     # the zip
    for sx in (-1, 1): L.fill([P(sx * 60, 190), P(sx * 130, 210), P(sx * 60, 520), P(sx * 16, 320)], covd)
    rect(L, x + 150 * s, y + 380 * s, x + 270 * s, y + 450 * s, mix((236, 234, 226), ICE_L, ice * 0.5))   # LEVEL 3 badge
    rect(L, x + 150 * s, y + 380 * s, x + 270 * s, y + 396 * s, (40, 90, 160))
    L.fill([P(-40, 110), P(40, 110), P(36, 210), P(-36, 210)], sk, smooth=False)
    L.oval(x, y, 128 * s, 166 * s, sk); L.oval(x - 126 * s, y + 10 * s, 18 * s, 32 * s, skd); L.oval(x + 126 * s, y + 10 * s, 18 * s, 32 * s, skd)
    L.fill([P(-130, -30), P(-124, -120), P(-70, -170), P(10, -176), P(90, -160), P(130, -110), P(132, -30), P(110, -90), P(40, -130), P(-60, -120), P(-110, -80)], HAIR_L)
    L.fill([P(-122, 30), P(-110, 120), P(-60, 190), P(0, 206), P(60, 190), P(110, 120), P(122, 30), P(96, 80), P(40, 110), P(0, 104), P(-40, 110), P(-96, 80)], brd)   # the beard
    g = R(seed + 5)
    for _ in range(30): bx, by = x + g.uniform(-100, 100) * s, y + g.uniform(60, 180) * s; L.stroke([(bx, by), (bx + g.uniform(-4, 4) * s, by + 8 * s)], 2 * s + 0.4, mix(BEARD_G, (230, 230, 226), 0.3))
    L.fill([P(-34, 82), P(34, 82), P(28, 96), P(-28, 96)], mix((120, 60, 60), ICE_D, ice))            # mouth
    white = mix((250, 250, 246), ICE_L, ice); iris = mix((70, 90, 100), ICE_D, ice); gl = 3 * s + 0.6
    for sx in (-1, 1):
        L.oval(x + sx * 48 * s, y + 4 * s, 20 * s, 13 * s, white); L.oval(x + sx * 48 * s, y + 6 * s, 8 * s, 9 * s, iris); L.dot(x + sx * 46 * s, y + 2 * s, 2.5 * s + 0.3, (255, 255, 255))
        L.stroke([P(sx * 20, -34), P(sx * 76, -40)], 5 * s + 0.5, brd)
        L.stroke([P(sx * 18, -18), P(sx * 78, -20), P(sx * 80, 26), P(sx * 20, 28), P(sx * 18, -18)], gl, (40, 40, 44), smooth=False, taper=False)
    L.stroke([P(-18, -4), P(18, -4)], gl, (40, 40, 44), taper=False); L.stroke([P(-124, -6), P(-80, -12)], gl, (40, 40, 44), taper=False); L.stroke([P(124, -6), P(80, -12)], gl, (40, 40, 44), taper=False)
    L.stroke([P(-4, 24), P(-12, 62), P(6, 66)], 3 * s + 0.5, skd)
    L.shade(oval=(x + 90 * s, y + 40 * s, 60 * s, 120 * s), k=(0.85, 0.84, 0.86), blur=30 * s + 2)
    if frost > 0.3:                                                                                     # frost on the glasses and the beard
        for sx in (-1, 1):
            for q in range(int(10 * frost)):
                a = g.uniform(0, 2 * math.pi); rr = g.uniform(6, 26)
                L.stroke([P(sx * 50 + math.cos(a) * rr, 4 + math.sin(a) * rr * 0.7), P(sx * 50 + math.cos(a) * (rr + 10), 4 + math.sin(a) * (rr + 10) * 0.7)], 2 * s + 0.4, (236, 240, 244))
        for q in range(int(18 * frost)): L.dot(x + g.uniform(-110, 110) * s, y + g.uniform(50, 190) * s, g.uniform(2, 5) * s, (240, 240, 244))
    if ice > 0.2:                                                                                       # red vein lines, then glassy crystal
        for q in range(int(14 * ice)):
            vx, vy = x + g.uniform(-110, 110) * s, y + g.uniform(-120, 160) * s; c = [(vx, vy)]
            for _ in range(3): c.append((c[-1][0] + g.uniform(-30, 30) * s, c[-1][1] + g.uniform(-30, 30) * s))
            L.stroke(c, 2.4 * s + 0.4, ICE_D)
        for q in range(int(8 * ice)): shard(L, x + g.uniform(-260, 260) * s, y + g.uniform(220, 600) * s, g.uniform(20, 46) * s, seed + 40 + q)
    if ice > 0.8:
        for q in range(9): shard(L, x + g.uniform(-130, 130) * s, y + g.uniform(-160, 170) * s, g.uniform(14, 34) * s, seed + 60 + q, rgb=mix(ICE, ICE_L, 0.3))
        L.light(oval=(x - 40 * s, y - 60 * s, 90 * s, 120 * s), k=(1.25, 1.1, 1.12), blur=30 * s + 2)


# ================================================================ icehand: a bare hand on black rock under red ice
@piece_set
def icehand():
    cv = background((30, 28, 32), (8, 8, 10), 2001)
    b = Layer(2002); full(b, (22, 22, 26)); g = R(2003)
    for _ in range(40):                                                                   # black rock faces
        x, y = g.uniform(-100, 2000), g.uniform(-100, 1180); r = g.uniform(80, 260)
        b.fill([(x + math.cos(a) * r * g.uniform(0.6, 1.1), y + math.sin(a) * r * g.uniform(0.5, 0.9)) for a in np.linspace(0, 6.28, 7)], mix((26, 26, 30), (58, 58, 64), g.uniform(0, 1)), smooth=False)
    for _ in range(300): b.dot(g.uniform(-20, 1940), g.uniform(-20, 1100), g.uniform(1, 3), (190, 196, 206))   # snow grains
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    h = Layer(2004); limb(h, (-200, 1300), (820, 620), 300, 190, COLD_SK)
    hand(h, (820, 620), -128, 'claw', 6.6, COLD_SK, side=-1, glove=False, nails=True)
    rect(h, -200, 1000, 200, 1100, (110, 84, 60))                                        # parka cuff at the edge
    h.fill([(-200, 900), (60, 1040), (120, 1180), (-200, 1180)], (110, 84, 60))
    pcs['hand'] = (h, dict(rim_rgb=(170, 170, 180), shadow=(10, 14)))
    sh = Layer(2005); ice_slab(sh, ell(980, 500, 1000, 640), 2006, cracks=30)
    sh.fill([(-200, 1180), (-200, 760), (400, 700), (700, 760), (500, 1180)], ICE)
    pcs['shell'] = (sh, NONE)
    hi = Layer(2007); g = R(2008)
    for _ in range(18):
        x, y = g.uniform(400, 1300), g.uniform(260, 900); c = [(x, y)]
        for q in range(3): a = g.uniform(0, 6.28); c.append((c[-1][0] + math.cos(a) * 70, c[-1][1] + math.sin(a) * 50))
        hi.stroke(c, 3, ICE_HI, smooth=False)
    hi.stroke([(560, 300), (700, 240), (900, 230)], 10, (255, 220, 226)); hi.stroke([(1200, 500), (1260, 640)], 8, (255, 220, 226))
    pcs['shine'] = (hi, NONE)
    return cv, pcs, dict(frost=[[640, 760], [560, 840], [900, 600], [1000, 520], [760, 560]])


# ================================================================ iceface: a hunter's face under red ice
def face_art(L, x, y, s, eyes=True):
    P = lambda u, v: (x + u * s, y + v * s)
    L.oval(x, y, 330 * s, 400 * s, (150, 120, 90))                                       # the parka hood's fur
    g = R(2011)
    for q in range(60): a = q / 60 * 6.28; L.stroke([P(math.cos(a) * 300, math.sin(a) * 370), P(math.cos(a) * 350, math.sin(a) * 420)], 9 * s, (170, 140, 104))
    L.oval(x, y, 250 * s, 310 * s, (60, 46, 36))
    L.oval(x, y + 10 * s, 200 * s, 250 * s, COLD_SK)
    L.fill([P(-200, -60), P(-150, -200), P(0, -240), P(150, -200), P(200, -60), P(120, -140), P(0, -160), P(-120, -140)], (36, 30, 28))
    for sx in (-1, 1):
        ex = sx * 80
        L.oval(x + ex * s, y - 10 * s, 50 * s, 30 * s, (240, 236, 236)); L.oval(x + ex * s, y - 6 * s, 20 * s, 22 * s, (70, 60, 50)); L.oval(x + ex * s, y - 6 * s, 9 * s, 9 * s, (10, 10, 10))
        L.dot(x + (ex - 6) * s, y - 14 * s, 5 * s, (255, 255, 255))
        L.stroke([P(ex - 50, -60), P(ex + 50, -66)], 9 * s, (40, 34, 30))
        L.shade(oval=(x + ex * s, y + 30 * s, 60 * s, 26 * s), k=(0.7, 0.68, 0.74), blur=14 * s)
    L.stroke([P(-6, 10), P(-18, 90), P(10, 96)], 5 * s, COLD_SKD)
    L.oval(x, y + 150 * s, 50 * s, 22 * s, (60, 30, 34))                                  # mouth, open
    L.shade(oval=(x + 120 * s, y + 40 * s, 120 * s, 260 * s), k=(0.8, 0.8, 0.86), blur=40 * s)


@piece_set
def iceface():
    cv = background((40, 10, 14), (10, 2, 4), 2012)
    pcs = {}
    f = Layer(2013); face_art(f, 960, 560, 1.25); pcs['face'] = (f, dict(cut=False, shadow=None))
    lid = Layer(2014)
    for sx in (-1, 1): lid.oval(960 + sx * 100, 548, 70, 44, COLD_SK); lid.stroke([(960 + sx * 100 - 64, 560), (960 + sx * 100 + 64, 560)], 5, COLD_SKD)
    pcs['lids'] = (lid, NONE)
    sh = Layer(2015); ice_slab(sh, [(-40, -40), (1960, -40), (1960, 1120), (-40, 1120)], 2016, cracks=26); pcs['shell'] = (sh, NONE)
    return cv, pcs


# ================================================================ tank: the containment room
TANK = (660, 250, 1260, 870); PORT = (960, 460, 92); READ = (1390, 330)
LEDS = [(270, 560), (1650, 560), (960, 196)]


@piece_set
def tank():
    cv = background((190, 200, 206), (120, 130, 136), 2021)
    w = Layer(2022); full(w, (196, 208, 214)); rect(w, -20, 880, 1940, 1100, (140, 150, 156))
    for k in range(6): w.stroke([(-20, 120 + k * 130), (1940, 120 + k * 130)], 2, (180, 192, 198), taper=False)
    for k in range(9): w.stroke([(k * 240, 880), (960 + (k * 240 - 960) * 1.8, 1100)], 2, (124, 134, 140), taper=False)
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    t = Layer(2023); x0, y0, x1, y1 = TANK
    rect(t, x0 - 20, y1 - 10, x1 + 20, y1 + 30, STEEL_D); rect(t, x0, y0, x1, y1, (150, 156, 164))
    for k in range(1, 4): t.stroke([(x0, y0 + k * (y1 - y0) / 4), (x1, y0 + k * (y1 - y0) / 4)], 4, STEEL_D, taper=False)
    t.stroke([(960, y0), (960, y1)], 4, STEEL_D, taper=False)
    for xx in (x0 + 20, 960 - 20, 960 + 20, x1 - 20):
        for yy in np.linspace(y0 + 20, y1 - 20, 9): t.dot(xx, yy, 6, STEEL_D)
    box(t, x0, y0, x1, y1, 14, STEEL_D)
    cx, cy, r = PORT; t.oval(cx, cy, r + 34, r + 34, STEEL_D); t.oval(cx, cy, r + 18, r + 18, STEEL_L); t.oval(cx, cy, r, r, (70, 8, 14))
    t.oval(cx - 20, cy - 10, r * 0.6, r * 0.5, (120, 14, 24))
    for sx in (-1, 1): t.oval(960 + sx * 110, 720, 50, 50, STEEL_D); t.oval(960 + sx * 110, 720, 38, 38, (20, 22, 24))   # glove ports
    rect(t, 760, 160, 1160, 250, (210, 214, 220)); box(t, 760, 160, 1160, 250, 6, STEEL_D)             # cooling unit C on top
    for q in range(6): rect(t, 780, 176 + q * 12, 1000, 182 + q * 12, STEEL_D)
    hazard_band(t, x0, y1 - 60, x1, y1 - 30, 40)
    pcs['tank'] = (t, dict(rim_rgb=(170, 176, 184), shadow=(8, 12)), lambda im, off: text_on(im, off, 960, 800, 'SCP-009', FB, 40, (30, 30, 34)))
    u = Layer(2024)
    for ux in (140, 1520):                                                                # cooling units A and B
        rect(u, ux, 470, ux + 260, 870, (214, 218, 222)); box(u, ux, 470, ux + 260, 870, 6, STEEL_D)
        for q in range(14): rect(u, ux + 20, 620 + q * 16, ux + 240, 626 + q * 16, STEEL_D)
        u.oval(ux + 130, 540, 40, 40, STEEL_D); u.oval(ux + 130, 540, 30, 30, (30, 40, 50))
        u.stroke([(ux + 130, 470), (ux + 130, 300), (x0 if ux < 960 else x1, 300)], 18, STEEL, taper=False)
    pcs['units'] = (u, dict(rim_rgb=(170, 176, 184), shadow=(6, 10)), lambda im, off: [text_on(im, off, x + 130, 600, n, FB, 26, (40, 40, 44)) for x, n in ((140, 'UNIT A'), (1520, 'UNIT B'))])
    rd = Layer(2025); rect(rd, READ[0] - 110, READ[1] - 60, READ[0] + 110, READ[1] + 60, (20, 20, 22)); box(rd, READ[0] - 110, READ[1] - 60, READ[0] + 110, READ[1] + 60, 6, STEEL_D)
    pcs['readout'] = (rd, dict(rim_rgb=(80, 80, 84), shadow=(4, 6)), lambda im, off: text_on(im, off, READ[0], READ[1] - 82, 'CHAMBER TEMP', FB, 20, (40, 40, 44)))
    ln = Layer(2026); ln.fill([(-20, 960), (1940, 960), (1940, 996), (-20, 996)], HAZ_Y, smooth=False)
    pcs['line'] = (ln, NONE, lambda im, off: text_on(im, off, 960, 1040, 'NO WATER WITHIN 30 M', FB, 34, (230, 190, 40)))
    co = Layer(2027)                                                                     # a water cooler on a trolley
    rect(co, 1560, 760, 1720, 960, (230, 232, 234)); co.oval(1640, 700, 70, 80, (150, 200, 230)); rect(co, 1610, 760, 1670, 780, (200, 210, 220))
    rect(co, 1540, 960, 1740, 980, STEEL_D); co.oval(1570, 990, 16, 16, (30, 30, 30)); co.oval(1710, 990, 16, 16, (30, 30, 30))
    pcs['cooler'] = (co, dict(rim_rgb=(200, 210, 220), shadow=(6, 8)))
    pcs['worker'] = man(400, S8.feet(1060, 0.5), 0.5, 2028, rim=(220, 200, 180), sh_r=20, el_r=10, sh_l=-20, el_l=-10, hip_r=-14, kn_r=10, hip_l=14, kn_l=4, **WORKER)
    pcs['lane'] = man(960, S8.feet(1080, 0.42), 0.42, 2029, rim=(200, 200, 204), back=True, sh_r=24, el_r=30, sh_l=-24, el_l=-30, **LANE_FIG)
    pcs['tech'] = man(1380, S8.feet(1080, 0.4), 0.4, 2030, rim=(200, 210, 220), sh_r=-30, el_r=-60, hand_r='grip', face='afraid', look=(-0.8, 0),
                      **dict(S8.TECH))
    return cv, pcs, dict(port=list(PORT), leds=LEDS, read=list(READ))


# ================================================================ desic: the DESICCATION door
FAN = (960, 420, 210)


@piece_set
def desic():
    cv = background((90, 94, 94), (30, 32, 32), 2041)
    w = Layer(2042); full(w, (96, 100, 100)); rect(w, -20, 960, 1940, 1100, (70, 72, 72))
    g = R(2043)
    for _ in range(60): w.dot(g.uniform(0, 1920), g.uniform(0, 960), g.uniform(2, 6), (84, 88, 88))
    rect(w, 600, 60, 1320, 970, (60, 62, 64)); rect(w, 640, 100, 1280, 960, STEEL); rect(w, 640, 100, 1280, 120, STEEL_L)
    cx, cy, r = FAN; w.oval(cx, cy, r + 40, r + 40, STEEL_D); w.oval(cx, cy, r, r, (20, 22, 24))
    rect(w, 1100, 640, 1220, 760, STEEL_D); rect(w, 1110, 650, 1210, 750, (24, 30, 34))
    hazard_band(w, 640, 860, 1280, 910, 44)
    for yy in (140, 930): w.oval(670, yy, 8, 8, STEEL_D); w.oval(1250, yy, 8, 8, STEEL_D)
    put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    fan = Layer(2044)
    for q in range(5):
        a = q / 5 * 2 * math.pi; fan.fill([(cx, cy), (cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95), (cx + math.cos(a + 0.7) * r * 0.9, cy + math.sin(a + 0.7) * r * 0.9)], (90, 94, 100))
    fan.oval(cx, cy, 34, 34, STEEL_L)
    pcs['fan'] = (fan, dict(rim_rgb=(80, 84, 90), shadow=None))
    gr = Layer(2045)
    for k in range(-5, 6): gr.stroke([(cx + k * 38, cy - math.sqrt(max(0, r * r - (k * 38) ** 2))), (cx + k * 38, cy + math.sqrt(max(0, r * r - (k * 38) ** 2)))], 5, STEEL_D, taper=False)
    pcs['grille'] = (gr, NONE)
    sg = Layer(2046); rect(sg, 700, -10, 1220, 70, (220, 30, 34))
    pcs['sign'] = (sg, dict(rim_rgb=(120, 20, 20), shadow=(4, 6)), lambda im, off: text_on(im, off, 960, 32, 'DESICCATION', FB, 52, (250, 244, 236)))
    st = Layer(2047); hand(st, (1160, 720), 180, 'limp', 1.5, (220, 222, 224), side=1, glove=False, nails=False)
    for q in range(5): st.oval(1150 + g.uniform(-30, 30), 700 + g.uniform(-30, 30), g.uniform(6, 14), g.uniform(5, 10), ICE)
    pcs['stain'] = (st, dict(rim_rgb=(80, 80, 84), shadow=None))
    return cv, pcs, dict(fan=list(FAN), pivots={'fan': [cx, cy]})


# ================================================================ village: snowy Alaskan village at night
@piece_set
def village():
    cv = background((14, 20, 36), (4, 6, 12), 2051)
    s = Layer(2052); rect(s, -20, -20, 1940, 1100, (14, 22, 40)); g = R(2053)
    for _ in range(200): s.dot(g.uniform(-20, 1940), g.uniform(-20, 520), g.uniform(0.6, 2.2), (200, 206, 226))
    s.fill([(-20, 560), (400, 520), (900, 560), (1400, 510), (1940, 560), (1940, 1100), (-20, 1100)], (180, 192, 210))
    s.fill([(-20, 470), (300, 380), (600, 470)], (40, 50, 70)); s.fill([(1200, 470), (1600, 360), (1940, 470)], (40, 50, 70))
    for i, (x, w, h) in enumerate(((180, 260, 170), (560, 220, 150), (1260, 280, 180), (1640, 220, 140))):     # cabins, lit windows
        y = 560 + (i % 2) * 10; rect(s, x, y - h, x + w, y, (70, 54, 42)); s.fill([(x - 20, y - h), (x + w / 2, y - h - 90), (x + w + 20, y - h)], (220, 228, 236))
        rect(s, x + w * 0.3, y - h * 0.65, x + w * 0.55, y - h * 0.35, (255, 200, 110))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    pcs['hunter'] = man(960, S8.feet(940, 0.36), 0.36, 2054, rim=(200, 190, 170), sh_r=40, el_r=-60, sh_l=-120, el_l=-10, hand_l='point', hip_r=-26, kn_r=40, hip_l=24, kn_l=6,
                        face='afraid', look=(-0.9, -0.2), **PARKA)
    return cv, pcs, dict(windows=[[180 + 260 * 0.42, 560 - 170 * 0.5], [560 + 220 * 0.42, 570 - 150 * 0.5], [1260 + 280 * 0.42, 560 - 180 * 0.5], [1640 + 220 * 0.42, 570 - 140 * 0.5]])


# ================================================================ shore: the rocky shore at dusk
@piece_set
def shore():
    cv = background((60, 50, 70), (14, 12, 18), 2061)
    s = Layer(2062); g = R(2063)
    for q in range(14):
        y0 = -20 + q * 30; rect(s, -20, y0, 1940, y0 + 32, mix((54, 48, 82), (200, 120, 90), q / 13))
    s.fill([(-20, 400), (1940, 400), (1940, 560), (-20, 560)], (34, 40, 54))
    for q in range(12): s.stroke([(g.uniform(0, 1800), 420 + q * 12), (g.uniform(100, 1920), 420 + q * 12)], 2, (70, 80, 100), taper=False)
    s.fill([(-20, 540), (500, 520), (900, 560), (1400, 530), (1940, 560), (1940, 1100), (-20, 1100)], (30, 30, 34))
    for _ in range(50):
        x, y = g.uniform(-100, 2000), g.uniform(560, 1150); r = g.uniform(50, 180)
        s.fill([(x + math.cos(a) * r * g.uniform(0.6, 1.1), y + math.sin(a) * r * g.uniform(0.3, 0.6)) for a in np.linspace(0, 6.28, 7)], mix((24, 24, 28), (64, 62, 66), g.uniform(0, 1)), smooth=False)
    for _ in range(30): x, y = g.uniform(-20, 1940), g.uniform(580, 1100); s.fill(ell(x, y, g.uniform(30, 90), g.uniform(8, 20)), (190, 196, 210))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    bt = Layer(2064); bt.fill([(1240, 660), (1620, 600), (1680, 660), (1560, 720), (1300, 730)], (90, 64, 44)); bt.fill([(1300, 730), (1560, 720), (1520, 760), (1320, 764)], (60, 42, 30))
    bt.stroke([(1440, 640), (1520, 470)], 10, (80, 60, 44)); bt.stroke([(1290, 690), (1640, 640)], 5, (60, 44, 32))
    pcs['boat'] = (bt, dict(rim_rgb=(120, 100, 80), shadow=(6, 8)))
    bd = Layer(2065)
    for i, (x, y, l) in enumerate(((620, 760, 200), (880, 800, 220), (1080, 740, 180))):
        bd.fill(ell(x, y, l * 0.5, 34), (80, 60, 46)); bd.oval(x - l * 0.45, y - 6, 30, 26, COLD_SK)
        ice_slab(bd, ell(x, y - 6, l * 0.62, 56), 2066 + i, cracks=4)
    pcs['bodies'] = (bd, dict(rim_rgb=(150, 60, 70), shadow=(4, 6)))
    sl = Layer(2069)
    for i, x in enumerate((420, 1500, 1760)):
        Man(x, S8.feet(1000 - i * 30, 0.3 - i * 0.03), 0.3 - i * 0.03, sh_r=-20 + i * 10, el_r=-30, **SUIT).draw(sl)
    pcs['suits'] = (sl, dict(rim_rgb=(240, 220, 140), shadow=(4, 6)))
    return cv, pcs, dict(heads=[[200, 600], [1820, 560]])


# ================================================================ snow: a dial thermometer pushed into the snow
DIAL = (960, 480, 300)


@piece_set
def snow():
    cv = background((200, 206, 220), (120, 126, 140), 2071)
    s = Layer(2072); full(s, (150, 160, 186)); s.fill([(-20, 700), (800, 660), (1940, 700), (1940, 1100), (-20, 1100)], (220, 226, 236)); g = R(2073)
    for _ in range(400): s.dot(g.uniform(-20, 1940), g.uniform(660, 1100), g.uniform(1, 4), (250, 252, 255))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    d = Layer(2074); cx, cy, r = DIAL
    d.stroke([(cx, cy + r), (cx, 1000)], 30, STEEL, taper=False); d.oval(cx, cy, r + 26, r + 26, STEEL_D); d.oval(cx, cy, r, r, (246, 244, 238))
    for q in range(13):
        a = math.radians(-135 + q * 22.5); d.stroke([(cx + math.sin(a) * r * 0.8, cy - math.cos(a) * r * 0.8), (cx + math.sin(a) * r * 0.95, cy - math.cos(a) * r * 0.95)], 6 if q % 2 == 0 else 3, (30, 30, 30), taper=False)
    def post(im, off):
        for q in range(0, 13, 2):
            a = math.radians(-135 + q * 22.5); v = -50 + q * 5; text_on(im, off, cx + math.sin(a) * r * 0.64, cy - math.cos(a) * r * 0.64, str(v), FB, 30, (30, 30, 30))
        text_on(im, off, cx, cy + r * 0.45, '°C', FB, 34, (120, 30, 30))
    pcs = {'dial': (d, dict(rim_rgb=(200, 200, 206), shadow=(8, 12)), post)}
    return cv, pcs, dict(dial=list(DIAL))


# ================================================================ bench: the lab bench
@piece_set
def bench():
    cv = background((60, 70, 76), (20, 24, 26), 2081)
    b = Layer(2082); full(b, (70, 82, 88)); rect(b, -20, 760, 1940, 1100, (196, 200, 204)); rect(b, -20, 760, 1940, 780, (226, 228, 230))
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    f = Layer(2083)                                                                      # the flask: clear glass, bright red inside
    f.fill([(900, 380), (1020, 380), (1020, 520), (1180, 760), (740, 760), (900, 520)], (200, 220, 224))
    f.fill([(860, 600), (1060, 600), (1160, 744), (760, 744)], (210, 24, 40)); f.fill([(860, 600), (1060, 600), (1056, 616), (864, 616)], (240, 80, 96))
    rect(f, 890, 360, 1030, 384, (180, 196, 200)); f.stroke([(930, 400), (930, 520), (820, 700)], 10, (240, 250, 250))
    pcs['flask'] = (f, dict(rim_rgb=(220, 230, 234), shadow=(6, 10)))
    cp = Layer(2084); cp.fill([(800, 600), (1120, 600), (1090, 760), (830, 760)], (240, 238, 232)); cp.stroke([(1110, 630), (1190, 650), (1180, 720), (1096, 720)], 22, (240, 238, 232))
    cp.fill(ell(960, 600, 160, 30), (246, 244, 240)); cp.fill(ell(960, 604, 146, 24), (120, 70, 36))
    pcs['cup'] = (cp, dict(rim_rgb=(220, 220, 214), shadow=(6, 10)))
    pd = Layer(2085); pd.fill(ell(960, 800, 260, 50), (200, 20, 36)); pd.stroke(ell(930, 790, 150, 18, 3.4, 5.0, 20), 5, (250, 120, 130))
    pcs['puddle'] = (pd, NONE)
    cr = Layer(2086)
    for q in range(11): shard(cr, 760 + q * 40 + R(2087 + q).uniform(-10, 10), 790 + R(2088 + q).uniform(-20, 10), R(2089 + q).uniform(34, 70), 2090 + q)
    pcs['crystal'] = (cr, dict(rim_rgb=(255, 180, 190), shadow=None))
    lt = Layer(2101); limb(lt, (1700, 1200), (1260, 640), 150, 110, (60, 70, 90)); hand(lt, (1260, 640), -60, 'grip', 2.2, WGLOVE, side=-1, glove=False, nails=False)
    rect(lt, 1150, 540, 1220, 680, (40, 40, 44)); rect(lt, 1150, 530, 1220, 548, STEEL_L)
    pcs['lighter'] = (lt, dict(rim_rgb=(200, 200, 206), shadow=(6, 8)))
    bl = Layer(2102); bl.fill([(560, 800), (1360, 790), (1380, 900), (540, 912)], (246, 246, 240), smooth=False); pcs['blotter'] = (bl, dict(rim_rgb=(220, 220, 214), shadow=(3, 4)))
    stn = Layer(2103); g = R(2104); stn.fill([(960 + math.cos(a) * 120 * g.uniform(0.7, 1.1), 850 + math.sin(a) * 40 * g.uniform(0.7, 1.1)) for a in np.linspace(0, 6.28, 14)], (196, 20, 36))
    pcs['stain'] = (stn, NONE)
    return cv, pcs, dict(flame=[1185, 520], pivots={'stain': [960, 850]})


# ================================================================ arm: a D-class under a lamp; his forearm close
DROP = (980, 600)


@piece_set
def arm():
    cv = background((50, 50, 54), (14, 14, 16), 2111)
    b = Layer(2112); full(b, (44, 44, 48)); rect(b, -20, 820, 1940, 1100, (60, 60, 62)); b.light(oval=(960, 600, 520, 360), k=(1.5, 1.45, 1.3), blur=120)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    pcs['dclass'] = man(960, S8.feet(1000, 0.4), 0.4, 2113, rim=(220, 180, 140), sh_r=10, el_r=50, sh_l=-10, el_l=-50, face='afraid', **DCLASS)
    lp = Layer(2114); lp.fill([(860, -20), (1060, -20), (1040, 120), (880, 120)], (40, 40, 44)); lp.fill([(800, 120), (1120, 120), (1060, 180), (860, 180)], (60, 60, 64))
    pcs['lamp'] = (lp, dict(rim_rgb=(80, 80, 84), shadow=None))
    a = Layer(2115); limb(a, (-100, 860), (1440, 560), 250, 190, SKIN_L, bulge=20)
    hand(a, (1440, 560), -96, 'relaxed', 4.4, SKIN_L, side=-1, glove=False)
    limb(a, (-300, 960), (330, 790), 300, 290, ORANGE); a.stroke([(300, 690), (360, 900)], 14, ORANGE_D)
    rect(a, 1020, 500, 1100, 720, (80, 70, 60)); rect(a, 1030, 500, 1090, 720, (110, 96, 80))                   # a restraint strap
    pcs['arm'] = (a, dict(rim_rgb=(220, 200, 180), shadow=(10, 14)))
    dr = Layer(2116); dr.oval(DROP[0], DROP[1], 26, 18, (196, 16, 32)); dr.dot(DROP[0] - 8, DROP[1] - 6, 6, (255, 170, 180)); pcs['drop'] = (dr, NONE)
    cr = Layer(2117); g = R(2118)
    for q in range(16): shard(cr, g.uniform(560, 1360), 660 + g.uniform(-110, 60) - (g.uniform(0, 1) * 0) , g.uniform(16, 44), 2120 + q)
    pcs['crystals'] = (cr, dict(rim_rgb=(255, 170, 180), shadow=(3, 4)))
    return cv, pcs, dict(drop=list(DROP))


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(2201)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (24, 24, 28))                 # photo: the red chunk on black rock
    pg.fill([(1162, 388), (1180, 330), (1240, 340), (1338, 320), (1338, 388)], (50, 50, 56)); shard(pg, 1250, 300, 50, 2202)
    LINES = ['Item #: SCP-009', 'Object Class: Euclid', '', 'Appearance: water, bright red', 'in every phase.', '', 'Recovered: Alaska, 11/05/19__']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-009', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'RED ICE', FI, 44, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(2203 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    for i, x in enumerate(SCALE_X[1:]):
        ring = Layer(2206 + i); ring.stroke(ell(x, SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs[('ring', 'ring_k')[i]] = (ring, NONE)

    def lines_sheet(seed, title, rows, y0=360, gap=70, size=34):
        c = sheet(seed)
        def post(im, off):
            text_on(im, off, 960, 220, title, FI, 58, (40, 36, 34))
            for i, s in enumerate(rows): tl(im, off, 600, y0 + i * gap, s, FCB, size, (40, 36, 34))
        return (c, CK, post)
    pcs['redact'] = lines_sheet(2210, 'RETRIEVAL', ['Date:  11/05/', 'Place:            , Alaska', 'Reported by: the', '              Tribe'])
    pcs['cause'] = lines_sheet(2211, 'RETRIEVAL', ['Victims: seal hunters.', 'All encased in red ice.', '', 'Cause of death:', '  internal bleeding.', '', 'On closer examination:'], y0=330, gap=62)
    pcs['tests'] = lines_sheet(2212, 'CONTAMINATION TESTS', ['- ice', '- steam', '- tea', '- fruit juice', '- seawater', '- blood', '- '], y0=320, gap=74)
    pcs['stage4'] = lines_sheet(2213, 'CONVERSION', ['Stage 1: surface moisture.', 'Stage 2: surface conversion.', 'Stage 3: deep tissue.', '', 'Stage 4:'], y0=360, gap=74)
    pcs['log'] = lines_sheet(2214, 'TEST LOG 009', ['Subjects: D-class.', 'Exposure: surface moisture.', '', 'Testing on D-class', 'personnel:'], y0=360, gap=74)
    pcs['memo'] = lines_sheet(2215, 'MEMO', ['From: O-5 Command', 'Re: SCP-009 class review', '', 'SCP-009 remains Euclid.', '', 'As long as the power stays on,', 'and nobody approaches it,', 'there should be no problem.'], y0=330, gap=62, size=32)
    h = Layer(2216); rect(h, 590, 330 + 5 * 62 - 26, 1340, 330 + 7 * 62 + 26, (240, 200, 60)); pcs['hl_memo'] = (h, dict(NONE, wash=0))
    h = Layer(2217); rect(h, 590, 330 + 3 * 62 - 26, 1100, 330 + 4 * 62 + 26, (240, 200, 60)); pcs['hl_cause'] = (h, dict(NONE, wash=0))
    mp = sheet(2218, rgb=(214, 222, 226))                                               # the coast: land, sea, an X on bare rock
    mp.fill([(520, 120), (1060, 116), (1000, 300), (1080, 420), (980, 560), (1040, 700), (930, 860), (980, 984), (524, 984)], (226, 214, 186), smooth=True)
    for q in range(5): mp.stroke([(1020 + q * 60, 160), (1100 + q * 60, 900)], 2, (180, 196, 206), taper=False)
    pcs['map'] = (mp, CK, lambda im, off: (text_on(im, off, 760, 200, 'ALASKA', FI, 54, (90, 70, 50)), text_on(im, off, 1240, 940, 'SEA', FI, 44, (110, 130, 146)),
                                           text_on(im, off, 1000, 520, 'X', FI, 60, (200, 20, 24))))
    bl = sheet(2219); pcs['blank'] = (bl, CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-009', FI, 80, (40, 36, 34)))
    def st(nm, lines, w, h, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-009', 'RED ICE'], 1200, 380, rot=4, seed=21)
    st('st_desic', ['DESICCATION'], 1000, 200, rot=-4, seed=22)
    st('st_disc', ['DISCONTINUED'], 980, 200, rot=-5, seed=23, xy=(960, 700))
    st('st_open', ['INVESTIGATION', 'OPEN'], 900, 300, rot=-6, seed=24)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=25)
    st('st_euclid', ['EUCLID'], 700, 200, rot=5, seed=26, xy=(960, 720))
    st('st_expunged', ['EXPUNGED'], 640, 160, rot=-4, seed=27, xy=(980, 820))
    st('st_extinct', ['EXTINCTION'], 900, 190, rot=-6, seed=28, xy=(960, 560))
    return cv, pcs


# ================================================================ lane: Dr. Lane close
@piece_set
def lane():
    cv = background((150, 160, 166), (70, 78, 84), 2301)
    w = Layer(2302); full(w, (156, 168, 176)); rect(w, -20, 900, 1940, 1100, (110, 118, 124))
    for k in range(6): w.stroke([(-20, 150 + k * 150), (1940, 150 + k * 150)], 2, (146, 158, 166), taper=False)
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for i, (nm, fr, ic) in enumerate((('ok', 0, 0), ('cold', 0.7, 0), ('half', 1.0, 0.5), ('ice', 1.0, 1.0))):
        L = Layer(2303 + i); lane_art(L, 960, 380, 0.95, fr, ic, seed=2310); pcs[nm] = (L, dict(rim_rgb=(220, 220, 224) if ic < 0.5 else (255, 170, 180)))
    s = 0.95; my = 380 + 88 * s
    sm = Layer(2320); sm.stroke([(960 - 44 * s, my), (960, my + 16 * s), (960 + 44 * s, my - 2 * s)], 6, (130, 60, 60)); pcs['smile'] = (sm, NONE)
    hd = Layer(2321); limb(hd, (1500, 1200), (1120, 860), 140, 110, COVER); hand(hd, (1120, 860), 150, 'relaxed', 2.4, COLD_SK, side=-1)
    for q in range(3): hd.oval(1080 + q * 22, 820 + q * 6, 9, 7, (236, 240, 244))
    pcs['rub'] = (hd, dict(rim_rgb=(210, 210, 214)))
    return cv, pcs


# ================================================================ breakroom: the warm break room
HEATER = (1340, 840); KETTLE = (1640, 520)


def chair_lane(L, x, y, s, fr, ic, seed):
    lane_art(L, x, y, s, fr, ic, seed)


@piece_set
def breakroom():
    cv = background((150, 120, 90), (60, 44, 32), 2401)
    w = Layer(2402); full(w, (178, 150, 118)); rect(w, -20, 860, 1940, 1100, (112, 88, 66))
    for k in range(12): w.stroke([(k * 170, 860), (k * 170 - 60, 1100)], 2, (96, 74, 56), taper=False)
    rect(w, 100, 200, 400, 880, (60, 64, 90)); rect(w, 130, 240, 370, 640, (200, 220, 230))                       # vending machine, lit
    for q in range(4):
        for p in range(3): rect(w, 150 + p * 74, 260 + q * 94, 200 + p * 74, 320 + q * 94, mix((200, 60, 50), (60, 140, 200), (q + p) % 3 / 2))
    rect(w, 1480, 560, 1840, 880, (150, 120, 92)); rect(w, 1460, 540, 1860, 572, (210, 200, 186))                 # counter, sink
    rect(w, 1520, 548, 1680, 566, (150, 154, 160)); w.stroke([(1600, 548), (1600, 470), (1640, 470)], 12, STEEL_L, taper=False)
    w.oval(1200, 200, 70, 70, (60, 50, 44)); w.oval(1200, 200, 58, 58, (246, 240, 228))
    w.stroke([(1200, 200), (1200, 160)], 6, (30, 30, 30), taper=False); w.stroke([(1200, 200), (1230, 214)], 6, (30, 30, 30), taper=False)
    put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    po = Layer(2403); rect(po, 560, 220, 820, 560, (240, 236, 226)); rect(po, 560, 220, 820, 290, RED2)
    pcs['poster'] = (po, dict(rim_rgb=(200, 194, 180), shadow=(3, 4)), lambda im, off: (text_on(im, off, 690, 256, 'WARNING', FB, 34, (250, 246, 240)),
                     [text_on(im, off, 690, 340 + i * 50, s, FB, 30, (40, 36, 34)) for i, s in enumerate(('REPORT', 'ALL', 'EXPOSURES'))]))
    ct = Layer(2404); ct.fill([(600, 180), (780, 180), (850, 600), (800, 640), (690, 610), (580, 640), (530, 600)], (70, 76, 60)); ct.stroke([(690, 190), (690, 600)], 4, (50, 56, 44))
    pcs['coat'] = (ct, dict(rim_rgb=(110, 116, 90), shadow=(6, 8)))
    ht = Layer(2405); hx, hy = HEATER; rect(ht, hx - 110, hy - 110, hx + 110, hy + 110, (210, 200, 190)); rect(ht, hx - 90, hy - 90, hx + 90, hy + 60, (60, 24, 10))
    for q in range(6): ht.stroke([(hx - 80, hy - 76 + q * 26), (hx + 80, hy - 76 + q * 26)], 8, (230, 110, 40), taper=False)
    ht.oval(hx + 70, hy + 86, 14, 14, (40, 40, 40))
    pcs['heater'] = (ht, dict(rim_rgb=(240, 200, 160), shadow=(6, 8)))
    kt = Layer(2406); kx, ky = KETTLE; kt.fill([(kx - 60, ky), (kx + 60, ky), (kx + 50, ky - 110), (kx - 50, ky - 110)], (200, 204, 210)); kt.stroke([(kx - 40, ky - 110), (kx, ky - 150), (kx + 40, ky - 110)], 10, (40, 40, 44))
    kt.stroke([(kx - 60, ky - 70), (kx - 100, ky - 90)], 10, (200, 204, 210))
    pcs['kettle'] = (kt, dict(rim_rgb=(230, 230, 236), shadow=(4, 6)))
    ch = Layer(2407); rect(ch, 700, 380, 1140, 880, (90, 60, 40)); rect(ch, 680, 700, 1160, 760, (110, 76, 50))
    for x in (700, 1120): ch.stroke([(x, 760), (x + (-20 if x < 900 else 20), 1000)], 20, (70, 46, 30), taper=False)
    pcs['chair'] = (ch, dict(rim_rgb=(170, 130, 90), shadow=(8, 12)))
    for nm, fr, ic in (('lane_ok', 0.8, 0.0), ('lane_half', 1.0, 0.5), ('lane_ice', 1.0, 1.0)):
        L = Layer(2408 + int(ic * 2)); chair_lane(L, 920, 400, 0.52, fr, ic, 2420); pcs[nm] = (L, dict(rim_rgb=(255, 210, 170) if ic < 0.5 else (255, 160, 170)))
    bk = Layer(2412)                                                                     # the striped blanket round him
    bk.fill([(700, 520), (920, 500), (1140, 520), (1180, 900), (660, 900)], (190, 60, 50))
    for q in range(6): bk.stroke([(690 + q * 4, 560 + q * 60), (1160 - q * 2, 560 + q * 60)], 18, (230, 200, 150), taper=False)
    pcs['blanket'] = (bk, dict(rim_rgb=(240, 180, 150), shadow=(6, 8)))
    bki = Layer(2413); ice_slab(bki, [(700, 520), (920, 500), (1140, 520), (1180, 900), (660, 900)], 2414, cracks=12); pcs['blanket_ice'] = (bki, NONE)
    mh = Layer(2415)                                                                     # his hands round the mug, in front of the blanket
    for sd in (-1, 1): hand(mh, (920 + sd * 70, 700), 90 * sd + 180, 'grip', 1.3, COLD_SK, side=sd)
    mh.fill([(870, 640), (970, 640), (964, 740), (876, 740)], (240, 238, 232)); mh.fill(ell(920, 640, 50, 10), (120, 70, 36))
    pcs['mug'] = (mh, dict(rim_rgb=(240, 220, 200), shadow=(3, 4)))
    gv = Layer(2416); limb(gv, (2100, 1000), (1220, 720), 180, 130, SCRUB); hand(gv, (1220, 720), -100, 'grip', 2.3, WGLOVE, side=-1, glove=False, nails=False)
    gv.fill([(1120, 640), (1220, 640), (1214, 740), (1126, 740)], (240, 238, 232)); gv.fill(ell(1170, 640, 50, 10), (120, 70, 36))
    pcs['give'] = (gv, dict(rim_rgb=(220, 230, 240), shadow=(6, 8)))
    return cv, pcs, dict(heater=list(HEATER), kettle=list(KETTLE))


# ================================================================ mug: the mug close
@piece_set
def mug():
    cv = background((120, 84, 56), (40, 26, 18), 2501)
    b = Layer(2502); full(b, (110, 80, 56)); rect(b, -20, 760, 1940, 1100, (150, 110, 76)); b.light(oval=(1400, 500, 600, 400), k=(1.4, 1.2, 1.0), blur=140)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    m = Layer(2503); m.fill([(660, 360), (1260, 360), (1200, 900), (720, 900)], (240, 238, 232)); m.stroke([(1240, 460), (1420, 500), (1400, 720), (1220, 720)], 48, (240, 238, 232))
    m.fill(ell(960, 360, 300, 60), (250, 248, 244)); m.shade([(660, 360), (800, 360), (820, 900), (720, 900)], k=(0.8, 0.8, 0.84), blur=40)
    tea = Layer(2504); tea.fill(ell(960, 366, 270, 48), (120, 70, 36))
    sk = Layer(2505); sk.fill(ell(960, 366, 270, 48), (180, 20, 36)); g = R(2506)
    for q in range(10): c = [(960 + g.uniform(-200, 200), 366 + g.uniform(-30, 30))]; c.append((c[0][0] + g.uniform(-60, 60), c[0][1] + g.uniform(-10, 10))); sk.stroke(c, 3, ICE_HI, smooth=False)
    gv = Layer(2507)
    for sd in (-1, 1): hand(gv, (960 + sd * 330, 700), 90 * sd + 180, 'grip', 3.4, COLD_SK, side=sd)
    return cv, {'mug': (m, dict(rim_rgb=(240, 220, 200), shadow=(8, 12))), 'tea': (tea, NONE), 'skin': (sk, NONE), 'hands': (gv, dict(rim_rgb=(220, 210, 210)))}


# ================================================================ hands: her glove holding his frozen hand
@piece_set
def hands():
    cv = background((70, 44, 30), (20, 12, 8), 2601)
    b = Layer(2602); full(b, (80, 54, 40)); b.light(oval=(1300, 400, 700, 500), k=(1.4, 1.2, 1.0), blur=160); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    hs = Layer(2603); limb(hs, (-200, 900), (820, 620), 260, 180, mix(COVER, (150, 70, 80), 0.6))
    hand(hs, (820, 620), -100, 'limp', 5.0, GLASS_SK, side=1, glove=False, nails=True)
    for q in range(12): shard(hs, 500 + R(2604 + q).uniform(-200, 500), 640 + R(2605 + q).uniform(-80, 80), R(2606 + q).uniform(18, 40), 2610 + q)
    pcs['his'] = (hs, dict(rim_rgb=(255, 170, 180), shadow=(8, 12)))
    for nm, pose, wx in (('hers', 'grip', 1080), ('hers_open', 'open', 1260)):
        hr = Layer(2630 + int(wx > 1100)); limb(hr, (2200, 1100), (wx, 640), 230, 170, SCRUB)
        hand(hr, (wx, 640), -80, pose, 4.6, WGLOVE, side=-1, glove=False, nails=False); pcs[nm] = (hr, dict(rim_rgb=(220, 230, 240), shadow=(8, 12)))
    return cv, pcs, dict(tips=[[1160, 640], [1000, 600], [980, 660]])


# ================================================================ glove: the black glove at the port
@piece_set
def glove():
    cv = background((60, 70, 74), (20, 24, 26), 2701)
    b = Layer(2702); full(b, (66, 76, 80)); b.oval(960, 540, 700, 700, (90, 100, 104)); b.oval(960, 540, 640, 640, (30, 34, 36)); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for nm, split in (('glove', 0), ('split', 1)):
        g = Layer(2703 + split); RUB = S8.RUBBER
        limb(g, (-200, 900), (900, 560), 300, 220, RUB); g.stroke([(700, 470), (760, 690)], 10, (20, 22, 24))      # the wrist seam
        import puppet as _pp; _sd = _pp.SKIN_D; _pp.SKIN_D = (16, 16, 18)                  # rubber creases, not skin creases
        hand(g, (900, 560), -90, 'reach', 5.0, RUB, side=1, glove=False, nails=False); _pp.SKIN_D = _sd
        if split:
            g.fill([(690, 500), (740, 480), (770, 600), (760, 680), (716, 660)], SKIN_L)
            g.stroke([(690, 500), (716, 660)], 8, (10, 10, 12)); g.stroke([(740, 480), (770, 600), (760, 680)], 8, (10, 10, 12))
        pcs[nm] = (g, dict(rim_rgb=(60, 64, 68), shadow=(10, 16)))
    bd = Layer(2705); bd.oval(736, 590, 22, 26, (200, 16, 32)); bd.dot(728, 580, 6, (255, 170, 180)); pcs['bead'] = (bd, NONE)
    return cv, pcs, dict(bead=[736, 590])


# ================================================================ corr: the corridor to the break room door
@piece_set
def corr():
    cv = background((120, 120, 116), (40, 40, 38), 2801)
    L = Layer(2802); W_ = (170, 168, 160); WD = (110, 108, 102); full(L, W_)
    L.fill([(-20, -20), (1940, -20), (1180, 300), (740, 300)], (190, 188, 180), smooth=False)
    L.fill([(-20, 1100), (1940, 1100), (1180, 800), (740, 800)], (120, 118, 112), smooth=False)
    L.fill([(-20, -20), (740, 300), (740, 800), (-20, 1100)], WD, smooth=False)
    L.fill([(1940, -20), (1180, 300), (1180, 800), (1940, 1100)], mix(WD, W_, 0.4), smooth=False)
    rect(L, 740, 300, 1180, 800, (150, 148, 140)); rect(L, 800, 340, 1120, 800, (120, 90, 64)); rect(L, 800, 340, 1120, 356, (150, 116, 84))
    L.oval(1080, 600, 14, 14, STEEL_L); rect(L, 800, 794, 1120, 806, (255, 200, 120))
    L.fill(ell(960, 980, 90, 26), (40, 40, 40))
    for q in range(-3, 4): L.stroke([(960 + q * 22, 962), (960 + q * 22, 998)], 5, (90, 90, 90), taper=False)
    put(cv, L, cut=False, shadow=None, wash=0.04, pool=0)
    sg = Layer(2803); rect(sg, 860, 400, 1060, 450, (230, 226, 216))
    return cv, {'sign': (sg, NONE, lambda im, off: text_on(im, off, 960, 425, 'BREAK ROOM', FB, 30, (40, 36, 34)))}, dict(gap=[960, 800], drain=[960, 980])


SETS['eye'] = S8.eyes


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
