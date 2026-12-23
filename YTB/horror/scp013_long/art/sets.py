"""Cut-out sets for SCP-013 BLUE LADY CIGARETTES (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-12.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: 242 hand-rolled cigarettes, "Blue Lady" written on each in blue ink. Smoke one and you see yourself as one woman
(25 to 35, cropped dark hair, blue eyes, bright blue lipstick), first in reflections, then your whole body. Mind only, for good.
Found under the bed of Irvine Rivers, dead at his desk over a note, the walls covered in drawings of her.
Our story: Ray Holt, the civilian investigator; the daily interviews; two cups, a coat, two toothbrushes; she was real, and the
world forgot her. SAFETY: no body, no method; the desk is empty, the chair pushed back. Smoke is never made to look good.
  mirror    the bathroom mirror: a bare bulb, the sink; in the glass Ray / the Blue Lady (touching her face); Ray's back
  block     the apartment block at night, one window lit
  door      the corridor: the door with police tape, open; the landlord, the neighbours
  room      Rivers' room: the drawings on every wall, the desk and lamp, the chair pushed back, the note, the bed and the crate;
            the investigator kneeling / rubbing his eyes, the agent in the doorway, her face in the window; Rivers rolling;
            the photo on the shelf with her / without her
  home      three close views: two cups by the sink (blue lipstick), the closet with her coat, two toothbrushes
  sketch    six drawings of her in a row, sharp to vague
  lab       the black bench: the 242 in rows, one cigarette close with "Blue Lady", the case of 25; the smoker in silhouette
  lady      the Blue Lady close: outline, then hair, eyes, lips; sad / smile / still
  cell      the grey cell: three small mirrors, the big subject walking / standing / crying, the Blue Lady standing, the doctor
            with a hand mirror; hands: his and hers
  vault     Bio-Site 66: the round vault door; the corridor and the case carried
  interview the interview room: table, lamp, recorder; the researcher; Ray with the cup / looking at his hands / still / head up;
            her in the dark glass behind him
  file      the desk and every sheet: the page and danger scale, the description card, the note, the logs, the lease; stamps
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S12 = _load('sets012', os.path.join(HOR, 'scp012_long', 'art', 'sets.py'))   # episode 12: helpers on top of episodes 8-11
S11 = S12.S11; S8 = S12.S8; S1 = S12.S1; S10 = S12.S10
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
seated, person, glasses, head_of, clip_rect = S10.seated, S11.person, S11.glasses, S11.head_of, S12.clip_rect
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT
SETS = {}
BLUE, BLUE_D, BLUE_EYE = (34, 110, 236), (20, 64, 160), (60, 130, 220)
LADY_SKIN, LADY_HAIR = (234, 208, 192), (26, 22, 26)
CIG, CIG_TIP = (244, 240, 230), (196, 160, 110)
RAY = dict(shirt=(104, 88, 70), shirt_d=(74, 62, 50), pants=(60, 58, 60), pants_d=(44, 42, 44), boots=(36, 30, 26), hair='short', hair_c=(70, 50, 36))
AGENT = dict(shirt=(40, 46, 64), shirt_d=(28, 32, 46), pants=(36, 40, 54), pants_d=(26, 28, 38), boots=(20, 20, 22), hair='short', hair_c=(30, 26, 24))
RIVERS = dict(shirt=(110, 116, 96), shirt_d=(80, 86, 70), pants=(70, 66, 60), pants_d=(50, 48, 44), boots=(50, 40, 34), hair='short', hair_c=(120, 110, 100),
              skin=(220, 186, 160))
LADY = dict(shirt=(36, 42, 70), shirt_d=(24, 28, 48), pants=(30, 30, 40), pants_d=(20, 20, 28), boots=(20, 18, 20), hair='short', hair_c=LADY_HAIR,
            skin=LADY_SKIN, collar=False)
SUBJ = dict(shirt=(216, 110, 40), shirt_d=(170, 80, 30), pants=(216, 110, 40), pants_d=(170, 80, 30), boots=(50, 46, 44), hair='short', hair_c=(60, 46, 34),
            skin=(200, 160, 130))
LABC = dict(shirt=(226, 228, 232), shirt_d=(180, 184, 190), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28), hair='long', hair_c=(90, 62, 44))
DOC = dict(LABC, hair='short', hair_c=(60, 50, 44))
GUARD = dict(shirt=(46, 52, 60), shirt_d=(32, 36, 42), pants=(40, 44, 50), pants_d=(28, 30, 34), boots=(20, 20, 20), hair='short', hair_c=(40, 32, 26))
NEIGH = dict(shirt=(150, 120, 120), shirt_d=(110, 88, 88), pants=(70, 70, 80), pants_d=(50, 50, 58), boots=(40, 34, 30), hair='long', hair_c=(150, 140, 130))
NEIGH2 = dict(shirt=(90, 110, 90), shirt_d=(64, 80, 64), pants=(60, 60, 64), pants_d=(44, 44, 48), boots=(30, 28, 28), hair='bald', hair_c=(60, 50, 44))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def lady_marks(l, m):
    """the Blue Lady's blue eyes and blue lips over a folk.Man face"""
    hx, hy = head_of(m); k = m.k; lx, ly = m.p['look']
    if m.p['back']: return
    for sd in (-1, 1):
        ex, ey = hx + sd * 42 * k + lx * 6 * k, hy + 4 * k + ly * 3 * k
        l.oval(ex, ey, 9 * k, 10 * k, BLUE_EYE); l.dot(ex, ey, 4 * k, (10, 10, 20)); l.dot(ex - 3 * k, ey - 3 * k, 2 * k, (255, 255, 255))
    my = hy + 92 * k
    l.fill([(hx - 34 * k, my), (hx - 12 * k, my - 10 * k), (hx, my - 6 * k), (hx + 12 * k, my - 10 * k), (hx + 34 * k, my), (hx + 14 * k, my + 14 * k), (hx - 14 * k, my + 14 * k)], BLUE)
    l.fill([(hx - 100 * k, hy - 30 * k), (hx - 60 * k, hy - 120 * k), (hx + 20 * k, hy - 130 * k), (hx - 10 * k, hy - 70 * k), (hx - 70 * k, hy - 40 * k)], LADY_HAIR)   # the fringe


def lady_art(L, x, y, s, mood='still', parts=('base', 'hair', 'eyes', 'lips'), touch=False, ghost=False, neck=True):
    """the Blue Lady close: a pixie cut, blue eyes, bright blue lips. parts lets her build up one feature at a time."""
    P = lambda u, v: (x + u * s, y + v * s)
    SK_, SKD = LADY_SKIN, (190, 160, 148)
    if ghost:                                                       # smoke outline only
        L.stroke(ell(x, y, 126 * s, 160 * s, 0, 2 * math.pi, 50), 5 * s, (230, 236, 244), taper=False)
        L.stroke([P(-60, 150), P(-70, 220), P(-300, 300), P(-420, 880)], 5 * s, (230, 236, 244)); L.stroke([P(60, 150), P(70, 220), P(300, 300), P(420, 880)], 5 * s, (230, 236, 244))
        return
    if 'base' in parts:
        if neck:
            L.fill([P(-380, 300), P(-200, 220), P(-60, 210), P(0, 260), P(60, 210), P(200, 220), P(380, 300), P(430, 900), P(-430, 900)], (36, 42, 70))     # dark top
            L.fill([P(-56, 110), P(56, 110), P(60, 230), P(0, 268), P(-60, 230)], SK_, smooth=False)
        L.oval(x, y, 122 * s, 156 * s, SK_); L.oval(x - 120 * s, y + 10 * s, 15 * s, 26 * s, SKD); L.oval(x + 120 * s, y + 10 * s, 15 * s, 26 * s, SKD)
        L.stroke([P(-4, 24), P(-12, 62), P(6, 66)], 3 * s, SKD)
        for sx in (-1, 1):
            ex, ey = x + sx * 46 * s, y + 4 * s
            if 'eyes' in parts and mood != 'shut':
                L.oval(ex, ey, 26 * s, 15 * s, (250, 248, 246))
            else:
                L.stroke([P(sx * 20, 6), P(sx * 72, 6)], 4 * s, (110, 80, 76))                                         # closed lids
        if 'lips' not in parts:
            L.stroke([P(-30, 96), P(0, 98), P(30, 96)], 4 * s, (170, 120, 110))
        L.shade(oval=(x + 90 * s, y + 40 * s, 60 * s, 120 * s), k=(0.86, 0.84, 0.9), blur=30 * s)
    if 'eyes' in parts:
        for sx in (-1, 1):
            ex, ey = x + sx * 46 * s, y + 4 * s
            if mood == 'shut': continue
            L.oval(ex, ey + 1 * s, 13 * s, 13 * s, BLUE_EYE); L.oval(ex, ey + 1 * s, 7 * s, 7 * s, (36, 70, 140)); L.dot(ex, ey + 1 * s, 4.5 * s, (8, 10, 20))
            L.dot(ex - 4 * s, ey - 3 * s, 3 * s, (255, 255, 255))
            lid = {'sad': (4, 10), 'smile': (-2, -4)}.get(mood, (0, 0))
            L.stroke([P(sx * 20, -10), P(sx * 46, -16), P(sx * 74, -8)], 4 * s, (40, 30, 34))                           # lash line
            L.stroke([P(sx * 18, -42 + (lid[0] if sx < 0 else lid[0])), P(sx * 74, -44 + lid[1] * (1 if True else 1))], 6 * s, LADY_HAIR)   # brow
    if 'lips' in parts:
        my = 98
        if mood == 'smile':
            L.fill([P(-42, my - 6), P(-14, my - 12), P(0, my - 8), P(14, my - 12), P(42, my - 6), P(30, my + 8), P(0, my + 14), P(-30, my + 8)], BLUE)
            L.stroke([P(-40, my - 4), P(0, my + 2), P(40, my - 4)], 2 * s, BLUE_D)
        else:
            dn = 6 if mood == 'sad' else 0
            L.fill([P(-36, my + dn * 0.5), P(-14, my - 10), P(0, my - 6), P(14, my - 10), P(36, my + dn * 0.5), P(16, my + 14), P(-16, my + 14)], BLUE)
            L.stroke([P(-34, my + dn * 0.5), P(0, my + 1), P(34, my + dn * 0.5)], 2 * s, BLUE_D)
        L.dot(x - 10 * s, y + (my - 4) * s, 3 * s, (120, 180, 255))
    if 'hair' in parts:
        HC = LADY_HAIR
        L.fill([P(-132, 40), P(-136, -60), P(-110, -140), P(-40, -178), P(50, -176), P(118, -136), P(136, -60), P(134, 40), P(118, -40), P(96, -96),
                P(40, -110), P(-10, -80), P(-70, -40), P(-110, -10)], HC)                                                      # pixie cut, a side fringe
        L.fill([P(-132, 40), P(-120, 90), P(-108, 40)], HC); L.fill([P(134, 40), P(124, 92), P(112, 40)], HC)
        for q in range(5): L.stroke([P(-90 + q * 40, -150), P(-110 + q * 44, -60)], 2.4 * s, (60, 54, 62))
    if touch:                                                       # her hand at her cheek
        L.fill([P(110, 300), P(150, 120), P(170, 40), P(210, 50), P(200, 140), P(220, 300)], SK_)
        for q, (a, b) in enumerate(((150, 40), (172, 20), (194, 30), (212, 60))):
            L.stroke([P(a, b + 30), P(a - 10, b - 50)], 22 * s, SK_)
            L.oval(x + (a - 12) * s, y + (b - 56) * s, 8 * s, 9 * s, BLUE)                                                   # blue nails
        L.shade(oval=(x + 190 * s, y + 160 * s, 60 * s, 120 * s), k=(0.86, 0.84, 0.9), blur=24 * s)


def ray_art(L, x, y, s, mood='tired', touch=False):
    """Ray close: forties, stubble, tired eyes, coat collar up"""
    P = lambda u, v: (x + u * s, y + v * s)
    SK_, SKD = (214, 178, 150), (170, 134, 110); HC = (70, 50, 36)
    L.fill([P(-440, 300), P(-200, 200), P(200, 200), P(440, 300), P(480, 900), P(-480, 900)], (104, 88, 70))
    L.fill([P(-200, 200), P(-90, 330), P(-60, 180)], (74, 62, 50)); L.fill([P(200, 200), P(90, 330), P(60, 180)], (74, 62, 50))
    L.fill([P(-60, 110), P(60, 110), P(64, 230), P(-64, 230)], SK_, smooth=False)
    L.oval(x, y, 132 * s, 160 * s, SK_); L.oval(x - 130 * s, y + 10 * s, 18 * s, 30 * s, SKD); L.oval(x + 130 * s, y + 10 * s, 18 * s, 30 * s, SKD)
    g = R(13001)
    for _ in range(160): u, v = g.uniform(-110, 110), g.uniform(50, 150); (L.dot(x + u * s, y + v * s, 1.6 * s, (120, 96, 80)) if (u / 120) ** 2 + ((v - 20) / 140) ** 2 < 1 else None)
    L.fill([P(-136, -10), P(-120, -120), P(-40, -170), P(60, -168), P(126, -116), P(138, -10), P(110, -80), P(30, -110), P(-60, -104), P(-110, -70)], HC)
    for sx in (-1, 1):
        ex, ey = x + sx * 48 * s, y + 4 * s
        L.oval(ex, ey, 24 * s, 12 * s if mood == 'tired' else 16 * s, (246, 242, 236)); L.oval(ex, ey + 1 * s, 9 * s, 10 * s, (80, 64, 50)); L.dot(ex, ey + 1 * s, 4 * s, (14, 10, 10))
        L.stroke([P(sx * 22, -6), P(sx * 74, -4)], 5 * s, (130, 100, 84))                                                       # heavy lids
        L.stroke([P(sx * 26, 22), P(sx * 70, 24)], 3 * s, (180, 140, 124))                                                      # bags under the eyes
        L.stroke([P(sx * 18, -40 - (6 if mood == 'afraid' else 0)), P(sx * 78, -36 + (6 if mood == 'afraid' else 0))], 7 * s, HC)
    L.stroke([P(-4, 24), P(-14, 70), P(8, 74)], 3 * s, SKD)
    if mood == 'afraid': L.oval(x, y + 104 * s, 18 * s, 14 * s, (80, 30, 30))
    else: L.stroke([P(-38, 104), P(0, 108), P(38, 102)], 5 * s, (150, 90, 84))
    L.shade(oval=(x + 90 * s, y + 40 * s, 70 * s, 130 * s), k=(0.82, 0.8, 0.84), blur=30 * s)
    if touch:
        L.fill([P(120, 320), P(160, 130), P(190, 40), P(240, 50), P(230, 150), P(250, 320)], SK_)
        for a, b in ((166, 40), (192, 18), (218, 28), (240, 60)): L.stroke([P(a, b + 30), P(a - 12, b - 50)], 28 * s, SK_)
        L.shade(oval=(x + 200 * s, y + 160 * s, 70 * s, 120 * s), k=(0.84, 0.82, 0.86), blur=24 * s)


def cigarette(l, x0, y0, x1, y1, w=6.0, lit=False, label=False):
    """a thin hand-rolled cigarette from (x0, y0) (filter end) to (x1, y1)"""
    L_ = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L_ * w, (x1 - x0) / L_ * w
    l.fill([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], CIG, smooth=False)
    fx, fy = x0 + (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.22
    l.fill([(x0 + nx, y0 + ny), (fx + nx, fy + ny), (fx - nx, fy - ny), (x0 - nx, y0 - ny)], CIG_TIP, smooth=False)
    if lit: l.oval(x1, y1, w * 1.1, w * 1.1, (240, 110, 50))
    if label:
        mx, my = x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * 0.6; l.stroke([(mx - (x1 - x0) * 0.12, my - (y1 - y0) * 0.12), (mx + (x1 - x0) * 0.12, my + (y1 - y0) * 0.12)], max(1.0, w * 0.35), BLUE)


def sketch_face(l, x, y, s, detail=1.0, seed=0, ink=(60, 58, 64)):
    """a pencil drawing of her on a pinned sheet; detail 1 = sharp, 0 = only an outline"""
    l.fill([(x - 90 * s, y - 120 * s), (x + 90 * s, y - 124 * s), (x + 92 * s, y + 120 * s), (x - 88 * s, y + 122 * s)], (238, 234, 222), smooth=False)
    l.dot(x, y - 112 * s, 4 * s, (160, 40, 40))
    w = 1.2 + 1.4 * s
    l.stroke(ell(x, y - 4 * s, 46 * s, 60 * s, 0, 2 * math.pi, 36), w, ink, taper=False)
    l.stroke([(x - 30 * s, y + 56 * s), (x - 70 * s, y + 110 * s)], w, ink); l.stroke([(x + 30 * s, y + 56 * s), (x + 70 * s, y + 110 * s)], w, ink)
    if detail > 0.25:
        l.fill([(x - 50 * s, y + 4 * s), (x - 52 * s, y - 40 * s), (x - 20 * s, y - 66 * s), (x + 30 * s, y - 64 * s), (x + 50 * s, y - 30 * s), (x + 48 * s, y + 4 * s),
                (x + 30 * s, y - 34 * s), (x - 10 * s, y - 30 * s), (x - 36 * s, y - 10 * s)], mix(ink, (238, 234, 222), 0.3))
    if detail > 0.5:
        for sd in (-1, 1): l.oval(x + sd * 18 * s, y, 8 * s, 5 * s, ink); l.stroke([(x + sd * 10 * s, y - 14 * s), (x + sd * 28 * s, y - 16 * s)], w, ink)
        l.fill([(x - 14 * s, y + 34 * s), (x, y + 30 * s), (x + 14 * s, y + 34 * s), (x, y + 40 * s)], BLUE)                  # the blue lips, the only colour
    if detail > 0.8:
        g = R(13100 + seed)
        for _ in range(26): a = g.uniform(0, 6.28); r_ = g.uniform(30, 44); l.stroke([(x + math.cos(a) * r_ * s, y + math.sin(a) * r_ * 1.3 * s), (x + math.cos(a) * (r_ + 8) * s, y + math.sin(a) * (r_ + 8) * 1.3 * s)], 1.0, ink)


# ================================================================ mirror: the bathroom mirror
MIR = (560, 110, 1360, 790)                                                 # the glass
MF = (960, 470)                                                             # the face in the glass


@piece_set
def mirror():
    cv = background((150, 160, 156), (100, 108, 106), 13201)
    s0 = Layer(13299); full(s0, (166, 176, 170))
    for y in range(0, 1100, 80): s0.stroke([(-20, y), (1940, y)], 2, (140, 150, 146), taper=False)
    for x in range(0, 1960, 80): s0.stroke([(x, -20), (x, 1100)], 2, (140, 150, 146), taper=False)
    put(cv, s0, cut=False, shadow=None, wash=0.03, pool=0)
    s = Layer(13202)
    rect(s, MIR[0] - 26, MIR[1] - 26, MIR[2] + 26, MIR[3] + 26, (70, 64, 58)); rect(s, *MIR, (40, 50, 56))
    s.fill([(MIR[0], MIR[1]), (MIR[0] + 260, MIR[1]), (MIR[0], MIR[1] + 300)], (60, 72, 80), smooth=False)                    # a cold sheen
    s.fill([(380, 880), (1540, 880), (1500, 980), (420, 980)], (230, 232, 230), smooth=False); s.fill(ell(960, 900, 300, 40), (190, 196, 196))   # the sink
    rect(s, 940, 820, 980, 880, (170, 170, 172)); rect(s, 930, 810, 990, 830, (150, 150, 152))
    s.stroke([(960, -20), (960, 40)], 4, (40, 40, 40), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    def in_glass(nm, fnc):
        L = Layer(13210 + len(pcs)); fnc(L); clip_rect(L, *MIR); pcs[nm] = (L, NONE)
    in_glass('r_man', lambda L: ray_art(L, MF[0], MF[1], 1.25))
    in_glass('r_man_touch', lambda L: ray_art(L, MF[0], MF[1], 1.25, touch=True))
    in_glass('r_lady', lambda L: lady_art(L, MF[0], MF[1], 1.25, 'still'))
    in_glass('r_lady_touch', lambda L: lady_art(L, MF[0], MF[1], 1.25, 'still', touch=True))
    in_glass('r_lady_sad', lambda L: lady_art(L, MF[0], MF[1], 1.25, 'sad'))
    bk = Layer(13230); m = Man(1460, 760, 1.05, back=True, head=-4, **RAY); m.draw(bk); pcs['back'] = (bk, dict(rim_rgb=(220, 220, 210), shadow=None))
    hd = Layer(13231); cigarette(hd, 1180, 1000, 1290, 940, 9, lit=True)
    hd.fill([(1100, 1100), (1160, 990), (1220, 980), (1210, 1100)], (214, 178, 150)); hd.stroke([(1180, 990), (1200, 960)], 22, (214, 178, 150))
    pcs['hand'] = (hd, dict(rim_rgb=(220, 220, 210), shadow=None))
    bl = Layer(13232); bl.oval(960, 52, 26, 30, (255, 248, 220)); rect(bl, 948, 26, 972, 40, (120, 120, 120)); pcs['bulb'] = (bl, NONE)
    return cv, pcs, dict(mir=list(MIR), face=list(MF), tip=[1290, 940])


# ================================================================ block: the apartment block at night
LIT = (1180, 430)


@piece_set
def block():
    cv = background((12, 16, 30), (30, 34, 50), 13301)
    s = Layer(13302); g = R(13303)
    s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (24, 24, 28))
    rect(s, 620, 120, 1500, 920, (60, 56, 60)); s.fill([(600, 120), (1520, 120), (1520, 96), (600, 96)], (44, 42, 46), smooth=False)
    for r_ in range(6):
        for c in range(6):
            x, y = 680 + c * 140, 170 + r_ * 120; rect(s, x, y, x + 80, y + 76, (22, 24, 34)); box(s, x, y, x + 80, y + 76, 3, (44, 42, 46))
    for x in (300, 1700): rect(s, x - 160, 400, x + 160, 920, (36, 36, 42))
    for _ in range(40): s.dot(g.uniform(0, 1920), g.uniform(0, 300), 1.6, (200, 200, 220))
    rect(s, 1000, 800, 1100, 920, (40, 34, 30)); s.stroke([(380, 920), (380, 700)], 6, (30, 30, 34), taper=False); s.oval(380, 700, 16, 8, (250, 220, 150))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    lt = Layer(13304); x, y = LIT; rect(lt, x - 40, y - 38, x + 40, y + 38, (246, 200, 120)); lt.stroke([(x, y - 38), (x, y + 38)], 3, (44, 42, 46)); pcs['lit'] = (lt, NONE)
    return cv, pcs, dict(lit=list(LIT))


# ================================================================ door: the corridor
DOOR = (960, 200, 1240, 900)


@piece_set
def door():
    cv = background((90, 84, 70), (54, 50, 44), 13401)
    s = Layer(13402); full(s, (120, 108, 86))
    for x in range(0, 1960, 60): s.stroke([(x, -20), (x, 760)], 2, (108, 98, 78), taper=False)
    s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (70, 60, 52))
    for x0, x1 in ((180, 460), (1500, 1780)): rect(s, x0, 260, x1, 900, (90, 70, 54)); box(s, x0, 260, x1, 900, 6, (70, 54, 42))
    rect(s, DOOR[0] - 20, DOOR[1] - 20, DOOR[2] + 20, DOOR[3], (80, 66, 52)); rect(s, *DOOR, (120, 92, 66))
    for q in range(2): box(s, DOOR[0] + 30, DOOR[1] + 40 + q * 340, DOOR[2] - 30, DOOR[1] + 300 + q * 340, 4, (100, 76, 56))
    s.dot(DOOR[2] - 40, 560, 12, (200, 180, 110)); rect(s, 1060, 250, 1140, 300, (200, 180, 110))
    s.stroke([(960, -20), (960, 60)], 3, (30, 30, 30), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    tp = Layer(13403)
    for a, b in (((DOOR[0] - 60, DOOR[1] + 120), (DOOR[2] + 60, DOOR[3] - 220)), ((DOOR[2] + 60, DOOR[1] + 120), (DOOR[0] - 60, DOOR[3] - 220))):
        tp.stroke([a, b], 30, (236, 200, 40), taper=False)
        n = 6
        for q in range(n): u = (q + 0.5) / n; cx, cy = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; tp.stroke([(cx - 18, cy - 6), (cx + 18, cy + 6)], 6, (30, 30, 30), taper=False)
    pcs['tape'] = (tp, dict(rim_rgb=(240, 230, 200), shadow=(3, 5)))
    op = Layer(13404); rect(op, DOOR[0], DOOR[1], DOOR[2], DOOR[3], (16, 14, 14)); op.fill([(DOOR[0], DOOR[1]), (DOOR[0] - 90, DOOR[1] - 30), (DOOR[0] - 90, DOOR[3] + 10), (DOOR[0], DOOR[3])], (120, 92, 66), smooth=False)
    pcs['open'] = (op, NONE)
    pcs['landlord'] = person(700, 900, 0.3, 13405, NEIGH2, face='normal', look=(1, 0), head=-6, sh_r=-50, el_r=-60, hand_r='open', sh_l=50, el_l=60, hand_l='open')
    pcs['nb_l'] = person(320, 900, 0.28, 13406, NEIGH, face='normal', look=(1, 0), sh_r=-40, el_r=-70, hand_r='open', sh_l=40, el_l=70, hand_l='open')
    pcs['nb_r'] = person(1640, 900, 0.28, 13407, NEIGH2, face='normal', look=(-1, 0), head=8, sh_r=-40, el_r=-70, hand_r='open', sh_l=40, el_l=70, hand_l='open')
    return cv, pcs, dict(door=list(DOOR))


# ================================================================ room: Rivers' room
DESK = (1440, 700)                                                      # desk top, centre
BED = (420, 760)
WIN = (820, 180, 1100, 520)
CRATE = (400, 880)


@piece_set
def room():
    cv = background((90, 80, 70), (40, 36, 32), 13501)
    s = Layer(13502); g = R(13503)
    full(s, (116, 104, 88))
    s.fill([(-20, 800), (1940, 800), (1940, 1100), (-20, 1100)], (76, 62, 50))
    for q in range(10): s.stroke([(-20, 820 + q * 30), (1940, 820 + q * 30)], 2, (66, 54, 44), taper=False)
    rect(s, WIN[0] - 16, WIN[1] - 16, WIN[2] + 16, WIN[3] + 16, (70, 60, 50)); rect(s, *WIN, (14, 18, 30))
    s.stroke([((WIN[0] + WIN[2]) / 2, WIN[1]), ((WIN[0] + WIN[2]) / 2, WIN[3])], 6, (70, 60, 50), taper=False)
    s.stroke([(WIN[0], (WIN[1] + WIN[3]) / 2), (WIN[2], (WIN[1] + WIN[3]) / 2)], 6, (70, 60, 50), taper=False)
    rect(s, 1780, 180, 1940, 800, (60, 50, 42)); rect(s, 1790, 190, 1940, 800, (24, 20, 18))                             # the doorway, right
    bx, by = BED; rect(s, bx - 360, by - 60, bx + 360, by + 40, (150, 140, 130)); rect(s, bx - 380, by + 40, bx + 380, by + 70, (80, 60, 46))
    rect(s, bx - 380, by - 200, bx - 340, by + 120, (80, 60, 46)); rect(s, bx - 360, by - 90, bx - 160, by - 50, (220, 214, 200))
    rect(s, bx - 330, by + 70, bx + 340, by + 130, (20, 16, 14))                                                       # the dark under the bed
    dx, dy = DESK
    rect(s, dx - 300, dy - 20, dx + 300, dy + 10, (110, 80, 56)); rect(s, dx - 290, dy + 10, dx - 260, dy + 150, (90, 64, 46)); rect(s, dx + 260, dy + 10, dx + 290, dy + 150, (90, 64, 46))
    s.fill([(dx - 120, dy - 22), (dx + 40, dy - 26), (dx + 50, dy - 10), (dx - 110, dy - 6)], (240, 236, 224), smooth=False)        # the note
    for q in range(3): s.stroke([(dx - 100, dy - 18 + q * 4), (dx + 30, dy - 20 + q * 4)], 1, (60, 60, 120), taper=False)
    s.stroke([(dx + 200, dy - 20), (dx + 170, dy - 180), (dx + 120, dy - 210)], 6, (40, 40, 40)); s.fill([(dx + 70, dy - 240), (dx + 150, dy - 250), (dx + 140, dy - 190), (dx + 90, dy - 186)], (60, 60, 56))   # the lamp
    cx_ = dx - 40; s.fill([(cx_ + 60, dy - 40), (cx_ + 200, dy - 50), (cx_ + 210, dy + 20), (cx_ + 70, dy + 30)], (80, 56, 40), smooth=False)   # the chair, pushed back and turned
    rect(s, cx_ + 70, dy + 30, cx_ + 84, dy + 170, (70, 50, 36)); rect(s, cx_ + 190, dy + 20, cx_ + 204, dy + 160, (70, 50, 36))
    s.fill([(cx_ + 190, dy - 50), (cx_ + 210, dy - 250), (cx_ + 230, dy - 250), (cx_ + 212, dy + 20)], (80, 56, 40), smooth=False)
    rect(s, 1160, 300, 1460, 320, (90, 66, 48))                                                                         # the shelf
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    sk = Layer(13504); spots = []
    for r_ in range(4):
        for c in range(16):
            x, y = 60 + c * 118 + g.uniform(-14, 14), 90 + r_ * 150 + g.uniform(-10, 10)
            if WIN[0] - 70 < x < WIN[2] + 70 and y < WIN[3] + 80: continue
            if x > 1740 or (1120 < x < 1500 and 240 < y < 360): continue
            if r_ == 3 and (x < 800 or x > 1100): continue
            spots.append((x, y)); sketch_face(sk, x, y, 0.5, detail=g.uniform(0.3, 1.0), seed=r_ * 16 + c)
    pcs['sketches'] = (sk, dict(rim_rgb=(220, 210, 190), shadow=(2, 3)))
    cr = Layer(13505); x, y = CRATE; rect(cr, x - 200, y - 50, x + 200, y + 40, (176, 140, 96)); box(cr, x - 200, y - 50, x + 200, y + 40, 3, (130, 100, 66))
    cr.stroke([(x - 200, y - 10), (x + 200, y - 10)], 2, (150, 116, 80), taper=False); pcs['crate'] = (cr, dict(rim_rgb=(200, 180, 150), shadow=(3, 5)))
    co = Layer(13506); x, y = CRATE[0] + 80, CRATE[1] + 70
    rect(co, x - 240, y - 70, x + 240, y + 60, (176, 140, 96)); box(co, x - 240, y - 70, x + 240, y + 60, 3, (130, 100, 66))
    co.fill([(x - 240, y - 70), (x + 240, y - 70), (x + 220, y - 200), (x - 220, y - 200)], (190, 156, 110), smooth=False)
    rect(co, x - 226, y - 64, x + 226, y - 30, (40, 30, 24))
    for q in range(26): cigarette(co, x - 220 + q * 17, y - 40, x - 220 + q * 17, y - 62, 6)
    text_post = lambda im, off: text_on(im, off, x, y + 4, 'BLUE LADY', FH, 30, BLUE)
    pcs['crate_open'] = (co, dict(rim_rgb=(200, 180, 150), shadow=(3, 5)), text_post)
    def inv_cig(l, m):
        J = m.J(); w = J['wr_r']; cigarette(l, w[0] - 4, w[1] - 6, w[0] + 30, w[1] - 30, 4)
    ik = Layer(13507); k_ = 0.34; X_, Yh = 760, 930
    m = Man(X_, Yh - 560 * k_, k_, kneel=True, face='normal', look=(-0.6, 0.6), head=-10, sh_r=-50, el_r=-60, hand_r='grip', sh_l=-20, el_l=-40, **RAY)
    for sd in (-1, 1):
        hx_ = X_ + sd * 82 * k_; ik.fill([(hx_ - 60 * k_, Yh - 20 * k_), (hx_ + 60 * k_, Yh - 20 * k_), (hx_ + 40 * k_ - 120 * k_, Yh + 120 * k_), (hx_ - 80 * k_ - 120 * k_, Yh + 120 * k_)], RAY['pants'])
        ik.fill([(hx_ - 180 * k_, Yh + 90 * k_), (hx_ + 40 * k_, Yh + 90 * k_), (hx_ + 60 * k_, Yh + 150 * k_), (hx_ - 200 * k_, Yh + 150 * k_)], RAY['boots'])
    m.draw(ik); inv_cig(ik, m); pcs['inv_kneel'] = (ik, dict(rim_rgb=(170, 160, 150), shadow=(4, 6)))
    pcs['inv_rub'] = person(980, 1000, 0.34, 13508, RAY, face='calm', look=(0, 0), head=-6, sh_r=-160, el_r=-150, hand_r='open', sh_l=10, el_l=10)
    pcs['agent'] = person(1860, 1000, 0.32, 13509, AGENT, face='stern', look=(-1, 0), head=4, sh_r=-60, el_r=-110, hand_r='open', sh_l=10, el_l=10)
    pcs['agent_phone'] = person(1860, 1000, 0.32, 13510, AGENT, face='stern', look=(-1, 0), head=4, sh_l=170, el_l=-150, hand_l='grip')
    wf = Layer(13511); lady_art(wf, (WIN[0] + WIN[2]) / 2, (WIN[1] + WIN[3]) / 2 + 10, 0.55, 'sad'); clip_rect(wf, *WIN)
    a_ = np.asarray(wf.a).astype(np.float32) * 0.55; wf.a = Image.fromarray(a_.astype(np.uint8)); wf.da = ImageDraw.Draw(wf.a)
    pcs['winface'] = (wf, NONE)
    def roll(l, m):
        J = m.J(); cigarette(l, J['wr_r'][0] - 30, J['wr_r'][1] + 4, J['wr_r'][0] + 30, J['wr_r'][1] - 2, 6)
    rv = Layer(13512); seated(rv, DESK[0] - 60, DESK[1] + 110, 0.3, face='calm', look=(0, 1), head=14, hands=dict(sh_r=30, el_r=80, sh_l=-30, el_l=-80, hand_r='grip', hand_l='grip'), after=roll, **RIVERS)
    pcs['rivers'] = (rv, dict(rim_rgb=(240, 220, 180), shadow=(4, 6)))
    df = Layer(13513); dx, dy = DESK
    rect(df, dx - 300, dy - 20, dx + 300, dy + 10, (110, 80, 56)); rect(df, dx - 290, dy + 10, dx - 260, dy + 150, (90, 64, 46)); rect(df, dx + 260, dy + 10, dx + 290, dy + 150, (90, 64, 46))
    rect(df, dx - 240, dy + 10, dx + 240, dy + 120, (96, 70, 50))
    pcs['desk_front'] = (df, dict(rim_rgb=(200, 170, 130), shadow=(3, 5)))
    for nm, two in (('frame_two', True), ('frame_one', False)):
        L = Layer(13520 + two); x0, y0 = 1260, 160
        rect(L, x0, y0, x0 + 120, y0 + 140, (60, 44, 30)); rect(L, x0 + 10, y0 + 10, x0 + 110, y0 + 130, (200, 196, 180))
        hx_ = x0 + (38 if two else 60); L.fill([(hx_ - 22, y0 + 130), (hx_ - 18, y0 + 96), (hx_ + 18, y0 + 96), (hx_ + 22, y0 + 130)], RIVERS['shirt'], smooth=False)
        L.oval(hx_, y0 + 74, 14, 17, RIVERS['skin']); L.fill([(hx_ - 14, y0 + 68), (hx_ - 10, y0 + 56), (hx_ + 10, y0 + 56), (hx_ + 14, y0 + 68)], RIVERS['hair_c'])
        L.stroke([(hx_ - 6, y0 + 82), (hx_, y0 + 85), (hx_ + 6, y0 + 82)], 1.2, (150, 84, 80))
        if two:
            lx_ = x0 + 80; L.fill([(lx_ - 20, y0 + 130), (lx_ - 16, y0 + 98), (lx_ + 16, y0 + 98), (lx_ + 20, y0 + 130)], LADY['shirt'], smooth=False)
            L.oval(lx_, y0 + 78, 13, 16, LADY_SKIN); L.fill([(lx_ - 14, y0 + 80), (lx_ - 14, y0 + 64), (lx_, y0 + 58), (lx_ + 14, y0 + 64), (lx_ + 14, y0 + 80), (lx_ + 8, y0 + 68), (lx_ - 6, y0 + 70)], LADY_HAIR)
            L.fill([(lx_ - 5, y0 + 86), (lx_ + 5, y0 + 86), (lx_, y0 + 89)], BLUE)
        pcs[nm] = (L, dict(rim_rgb=(220, 200, 170), shadow=(2, 3)))
    return cv, pcs, dict(desk=list(DESK), win=list(WIN), crate=list(CRATE), lamp=[DESK[0] + 110, DESK[1] - 200], spots=[list(p) for p in spots])


# ================================================================ home: cups, the coat, the toothbrushes
@piece_set
def home():
    cv = background((150, 140, 120), (100, 92, 80), 13601)
    s0 = Layer(13699); full(s0, (190, 186, 170)); rect(s0, 1280, -20, 1940, 1100, (210, 220, 220))
    for y in range(0, 700, 50): s0.stroke([(-20, y), (640, y)], 2, (176, 172, 158), taper=False)                        # kitchen tiles
    for y in range(0, 1100, 70): s0.stroke([(1280, y), (1940, y)], 2, (190, 200, 200), taper=False)
    put(cv, s0, cut=False, shadow=None, wash=0.03, pool=0)
    s = Layer(13602)
    s.fill([(-20, 600), (640, 600), (640, 1100), (-20, 1100)], (120, 96, 70)); rect(s, -20, 590, 640, 620, (80, 80, 84))
    rect(s, 80, 620, 420, 700, (180, 186, 190)); rect(s, 230, 520, 250, 600, (170, 170, 172))                             # the sink
    rect(s, 640, -20, 1280, 1100, (70, 56, 44)); rect(s, 660, 40, 1260, 1060, (40, 32, 26)); s.stroke([(660, 160), (1260, 160)], 10, (150, 150, 150), taper=False)
    rect(s, 1340, 640, 1880, 670, (240, 240, 236))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    rk = Layer(13603); rect(rk, 440, 470, 620, 600, (150, 150, 156)); [rk.stroke([(450 + q * 20, 470), (450 + q * 20, 600)], 3, (120, 120, 126), taper=False) for q in range(9)]
    for cx in (480, 570):
        rk.fill([(cx - 34, 470), (cx + 34, 470), (cx + 28, 560), (cx - 28, 560)], (236, 232, 222), smooth=False); rk.stroke(ell(cx + 40, 510, 16, 22, -1.4, 1.4, 12), 6, (236, 232, 222), taper=False)
    pcs['rack'] = (rk, dict(rim_rgb=(240, 236, 226), shadow=(3, 5)))
    lp = Layer(13604); lp.fill([(548, 472), (566, 466), (584, 470), (578, 478), (556, 478)], BLUE); pcs['lip'] = (lp, NONE)
    ct = Layer(13605)
    for i, x in enumerate((720, 820, 930, 1180)):
        c_ = [(70, 60, 50), (50, 56, 64), (90, 70, 56), (60, 64, 50)][i]
        ct.stroke([(x, 150), (x, 176)], 4, (150, 150, 150), taper=False); ct.fill([(x - 70, 180), (x + 70, 180), (x + 90, 760), (x - 90, 760)], c_, smooth=False)
        ct.fill([(x - 20, 180), (x, 260), (x + 20, 180)], mix(c_, (0, 0, 0), 0.3), smooth=False)
    pcs['coats'] = (ct, dict(rim_rgb=(200, 190, 170), shadow=(3, 5)))
    wc = Layer(13606); x = 1060; wc.stroke([(x, 150), (x, 176)], 4, (150, 150, 150), taper=False)
    wc.fill([(x - 54, 180), (x + 54, 180), (x + 66, 600), (x - 66, 600)], (40, 62, 140), smooth=False); wc.fill([(x - 16, 180), (x, 240), (x + 16, 180)], (24, 40, 100), smooth=False)
    for q in range(3): wc.dot(x - 10, 290 + q * 90, 6, (200, 200, 210))
    pcs['wcoat'] = (wc, dict(rim_rgb=(200, 200, 230), shadow=(3, 5)))
    tb = Layer(13607); x, y = 1610, 640
    tb.fill([(x - 50, y - 120), (x + 50, y - 120), (x + 44, y), (x - 44, y)], (200, 220, 230), smooth=False)
    for dxx, c_ in ((-14, (200, 60, 60)), (16, (40, 110, 220))): tb.stroke([(x + dxx, y - 20), (x + dxx * 2.4, y - 260)], 12, c_, taper=False); rect(tb, x + dxx * 2.4 - 10, y - 300, x + dxx * 2.4 + 10, y - 250, (240, 240, 240))
    pcs['brushes'] = (tb, dict(rim_rgb=(240, 240, 240), shadow=(3, 5)))
    return cv, pcs, dict(cups=[525, 520], coat=[1060, 400], brushes=[1610, 520])


# ================================================================ sketch: the drawings, sharp to vague
@piece_set
def sketch():
    cv = background((116, 104, 88), (80, 70, 60), 13701)
    pcs = {}
    for i in range(6):
        L = Layer(13702 + i); x = 200 + i * 304; sketch_face(L, x, 540, 1.5, detail=1.0 - i * 0.2, seed=i); pcs['s%d' % i] = (L, dict(rim_rgb=(230, 220, 200), shadow=(5, 8)))
    return cv, pcs, dict(xs=[200 + i * 304 for i in range(6)])


# ================================================================ lab: the bench
@piece_set
def lab():
    cv = background((20, 20, 22), (8, 8, 10), 13801)
    b = Layer(13802); full(b, (14, 14, 16)); b.fill(ell(960, 560, 760, 520), (28, 28, 30)); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    rw = Layer(13803); g = R(13804)
    for r_ in range(11):
        for c in range(22):
            x, y = 330 + c * 58 + g.uniform(-2, 2), 250 + r_ * 54
            cigarette(rw, x - 20, y + 16, x + 24, y - 14, 6, label=True)
    pcs['rows'] = (rw, dict(rim_rgb=(220, 220, 220), shadow=(3, 4)))
    one = Layer(13805); cigarette(one, 360, 760, 1560, 330, 52)
    def one_post(im, off):
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); f = ImageFont.truetype(FH, 150); d = ImageDraw.Draw(lay)
        cx, cy = (1060 - off[0] / 2) * 2, (560 - off[1] / 2) * 2
        d.text((cx, cy), 'Blue Lady', font=f, fill=BLUE + (255,), anchor='mm'); lay = lay.rotate(19.7, Image.BICUBIC, center=(cx, cy)); im.alpha_composite(lay)
    pcs['one'] = (one, dict(rim_rgb=(240, 240, 240), shadow=(8, 12)), one_post)
    cs = Layer(13806); rect(cs, 660, 380, 1260, 760, (60, 62, 66)); box(cs, 660, 380, 1260, 760, 6, (40, 40, 44)); rect(cs, 690, 410, 1230, 730, (30, 30, 34))
    for r_ in range(5):
        for c in range(5): x, y = 760 + c * 100, 450 + r_ * 56; cigarette(cs, x - 30, y, x + 30, y, 7, label=True)
    pcs['case'] = (cs, dict(rim_rgb=(200, 200, 200), shadow=(6, 10)))
    sm = Layer(13807); m = Man(700, 380, 0.5, face='calm', look=(1, 0), head=-8, sh_r=-150, el_r=-140, hand_r='grip', **RAY); m.draw(sm)
    J = m.J(); cigarette(sm, J['wr_r'][0], J['wr_r'][1] - 10, J['wr_r'][0] + 40, J['wr_r'][1] - 50, 6, lit=True)
    sm.im = Image.fromarray(np.zeros(np.asarray(sm.im).shape, np.uint8) + np.array((16, 16, 20), np.uint8)); sm.d = ImageDraw.Draw(sm.im)
    sm.ink = Image.new('RGBA', sm.ink.size, (0, 0, 0, 0)); sm.di = ImageDraw.Draw(sm.ink); sm.ops = []
    pcs['smoker'] = (sm, dict(rim_rgb=(180, 190, 210), shadow=None))
    return cv, pcs, dict(one=[960, 545], mouth=[700, 360])


# ================================================================ lady: the Blue Lady close
LF = (960, 470); LS = 1.55


@piece_set
def lady():
    cv = background((30, 32, 44), (8, 8, 12), 13901)
    pcs = {}
    def add_(nm, **kw):
        L = Layer(13902 + len(pcs)); lady_art(L, LF[0], LF[1], LS, **kw); pcs[nm] = (L, dict(rim_rgb=(200, 210, 240)) if not kw.get('ghost') else NONE)
    add_('ghost', ghost=True)
    add_('base', parts=('base',), mood='shut')
    add_('hair', parts=('base', 'hair'), mood='shut')
    add_('eyes', parts=('base', 'hair', 'eyes'))
    add_('full'); add_('sad', mood='sad'); add_('smile', mood='smile'); add_('shut', mood='shut')
    return cv, pcs, dict(face=list(LF), s=LS)


# ================================================================ cell: the grey cell
@piece_set
def cell():
    cv = background((150, 150, 146), (110, 110, 108), 14001)
    s = Layer(14002); full(s, (150, 150, 146))
    for q in range(12): s.stroke([(q * 170, -20), (q * 170, 820)], 2, (136, 136, 132), taper=False)
    s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (100, 100, 98))
    for x in (420, 960, 1500): rect(s, x - 120, 200, x + 120, 480, (120, 116, 110)); rect(s, x - 104, 216, x + 104, 464, (60, 70, 76))     # three small mirrors
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    mr = Layer(14003)
    for x in (420, 960, 1500): lady_art(mr, x, 330, 0.62, 'still')
    m_ = Image.new('L', mr.a.size, 0); dm = ImageDraw.Draw(m_)
    for x in (420, 960, 1500): dm.rectangle(((x - 104) * SS, 216 * SS, (x + 104) * SS, 464 * SS), fill=255)
    mr.a = Image.fromarray(np.minimum(np.asarray(mr.a), np.asarray(m_))); mr.da = ImageDraw.Draw(mr.a)
    pcs['m_lady'] = (mr, NONE)
    pcs['subj_walk'] = person(1500, 1000, 0.36, 14004, SUBJ, face='normal', look=(-0.6, -0.4), head=-4)
    pcs['subj_stand'] = person(960, 1000, 0.38, 14005, SUBJ, face='blank', look=(0, 0))
    pcs['lady_stand'] = person(960, 1000, 0.31, 14006, LADY, after=lady_marks, face='calm', look=(0, 0))
    def tears(l, m):
        hx, hy = head_of(m); k = m.k
        for sd in (-1, 1):
            for q in range(3): l.oval(hx + sd * 44 * k, hy + (40 + q * 30) * k, 5 * k, 8 * k, (170, 200, 230))
    sc = Layer(14007); rect(sc, 1000, 810, 1360, 840, (80, 80, 84)); rect(sc, 1020, 840, 1040, 990, (70, 70, 74)); rect(sc, 1320, 840, 1340, 990, (70, 70, 74))
    seated(sc, 1180, 830, 0.34, face='afraid', look=(-1, 0), head=-6, hands=dict(sh_l=150, el_l=150, hand_l='open'), after=tears, **SUBJ)
    pcs['subj_cry'] = (sc, dict(rim_rgb=(220, 220, 220), shadow=(4, 6)))
    def hmirror(l, m):
        J = m.J(); x, y = J['wr_l'][0] + 40, J['wr_l'][1] - 100
        l.stroke([(x, y + 60), (x - 10, y + 150)], 14, (60, 50, 44)); l.oval(x, y, 70, 90, (60, 50, 44)); l.oval(x, y, 60, 80, (70, 84, 96))
        lady_art(l, x, y - 6, 0.36, 'still', neck=False)
    pcs['doc'] = person(760, 1000, 0.34, 14008, DOC, after=hmirror, face='normal', look=(1, 0), sh_l=-120, el_l=-40, hand_l='grip')
    def big_hand(l, x, y, thin):
        sk = LADY_SKIN if thin else SUBJ['skin']; w = 0.62 if thin else 1.0
        l.fill([(x - 160 * w, y + 400), (x - 150 * w, y + 120), (x - 130 * w, y - 40), (x + 130 * w, y - 40), (x + 160 * w, y + 120), (x + 150 * w, y + 400)], sk)
        tips = []
        for q, (dx, L_) in enumerate(((-105, 230), (-40, 280), (30, 270), (98, 220))):
            bx, by = x + dx * w, y - 40; tx, ty = bx + dx * 0.12, by - L_ * (0.95 if thin else 0.8)
            l.stroke([(bx, by), (tx, ty)], (44 if thin else 70) * 1.0, sk); tips.append((tx, ty))
        l.stroke([(x - 150 * w, y + 100), (x - 280 * w, y - 40)], 70 if not thin else 44, sk)
        for tx, ty in tips: l.oval(tx, ty + 10, 16 if thin else 24, 20 if thin else 28, BLUE if thin else mix(sk, (255, 255, 255), 0.3))
        l.shade(oval=(x + 80 * w, y + 200, 120 * w, 260), k=(0.84, 0.82, 0.86), blur=40)
    hb = Layer(14009); big_hand(hb, 960, 560, False); pcs['hand_his'] = (hb, dict(rim_rgb=(240, 230, 220), shadow=(6, 10)))
    ht = Layer(14010); big_hand(ht, 960, 560, True); pcs['hand_hers'] = (ht, dict(rim_rgb=(240, 230, 220), shadow=(6, 10)))
    return cv, pcs, dict(mirrors=[420, 960, 1500])


# ================================================================ vault: Bio-Site 66 and the corridor
VD = (1100, 520, 300)


@piece_set
def vault():
    cv = background((60, 62, 64), (36, 38, 40), 14101)
    s = Layer(14102); full(s, (74, 76, 78))
    for r_ in range(12): s.stroke([(-20, r_ * 90), (1940, r_ * 90)], 2, (64, 66, 68), taper=False)
    s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (50, 52, 54))
    x, y, r = VD; s.oval(x, y, r + 40, r + 40, (50, 52, 54)); s.oval(x, y, r, r, (10, 10, 12))
    for q in range(4): rect(s, x - r + 40, y - r + 80 + q * 120, x + r - 40, y - r + 100 + q * 120, (40, 40, 42))
    rect(s, 250, 300, 600, 380, (40, 40, 44))
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    dr = Layer(14103); dr.oval(x, y, r - 4, r - 4, (110, 112, 116)); dr.oval(x, y, r - 40, r - 40, (96, 98, 102))
    for q in range(12): a = q * math.pi / 6; dr.dot(x + math.cos(a) * (r - 22), y + math.sin(a) * (r - 22), 9, (70, 72, 76))
    dr.stroke(ell(x, y, 90, 90, 0, 2 * math.pi, 30), 14, (60, 62, 66), taper=False)
    for q in range(3): a = q * 2 * math.pi / 3; dr.stroke([(x, y), (x + math.cos(a) * 130, y + math.sin(a) * 130)], 16, (60, 62, 66))
    pcs['door'] = (dr, dict(rim_rgb=(200, 200, 200), shadow=(8, 12)))
    def case_(l, m):
        J = m.J(); w = J['wr_r']; rect(l, w[0] - 60, w[1], w[0] + 60, w[1] + 80, (60, 62, 66)); box(l, w[0] - 60, w[1], w[0] + 60, w[1] + 80, 3, (40, 40, 44))
    pcs['carrier'] = person(960, 1000, 0.32, 14104, GUARD, after=case_, face='stern', look=(1, 0), sh_r=-10, el_r=-10, hand_r='grip')
    return cv, pcs, dict(vd=list(VD))


@piece_set
def corridor():
    cv = background((90, 96, 100), (40, 44, 48), 14151)
    s = Layer(14152); full(s, (110, 116, 120))
    s.fill([(-20, 1100), (760, 600), (1160, 600), (1940, 1100)], (80, 84, 88))
    s.fill([(-20, -20), (760, 400), (1160, 400), (1940, -20)], (140, 146, 150))
    rect(s, 760, 400, 1160, 600, (60, 64, 70)); rect(s, 900, 440, 1020, 600, (230, 230, 220))
    for q in range(6): x0 = 120 + q * 110; s.stroke([(x0, 160 + q * 40), (x0, 960 - q * 60)], 3, (90, 96, 100), taper=False); s.stroke([(1800 - q * 110, 160 + q * 40), (1800 - q * 110, 960 - q * 60)], 3, (90, 96, 100), taper=False)
    for q in range(5): s.fill([(700 + q * 10, 380 - q * 60), (1220 - q * 10, 380 - q * 60), (1210 - q * 10, 370 - q * 60), (710 + q * 10, 370 - q * 60)], (240, 240, 230), smooth=False)
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    def case_(l, m):
        J = m.J(); w = J['wr_r']; rect(l, w[0] - 60, w[1], w[0] + 60, w[1] + 80, (60, 62, 66)); box(l, w[0] - 60, w[1], w[0] + 60, w[1] + 80, 3, (40, 40, 44))
    pcs['carrier'] = person(960, 900, 0.3, 14153, GUARD, after=case_, face='stern', look=(0, 0), back=True, sh_r=-10, el_r=-10, hand_r='grip')
    return cv, pcs, dict()


# ================================================================ interview: the interview room
TB = (960, 760)
GL = (1260, 120, 1800, 560)                                             # the dark glass behind Ray


@piece_set
def interview():
    cv = background((70, 70, 74), (30, 30, 34), 14201)
    s = Layer(14202); full(s, (86, 88, 92))
    s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (56, 56, 60))
    rect(s, GL[0] - 18, GL[1] - 18, GL[2] + 18, GL[3] + 18, (50, 50, 54)); rect(s, *GL, (14, 16, 22))
    s.fill([(GL[0], GL[1]), (GL[0] + 160, GL[1]), (GL[0], GL[1] + 200)], (26, 30, 38), smooth=False)
    s.stroke([(TB[0], -20), (TB[0], 160)], 4, (30, 30, 30), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    lm = Layer(14203); lm.fill([(TB[0] - 90, 240), (TB[0] - 30, 160), (TB[0] + 30, 160), (TB[0] + 90, 240)], (60, 64, 60), smooth=False); lm.oval(TB[0], 242, 60, 10, (255, 240, 200))
    pcs['lamp'] = (lm, NONE)
    def table(l):
        x, y = TB
        l.fill([(x - 420, y - 40), (x + 420, y - 40), (x + 460, y + 20), (x - 460, y + 20)], (110, 100, 90), smooth=False); rect(l, x - 460, y + 20, x + 460, y + 44, (80, 72, 64))
        for xx in (x - 430, x + 410): rect(l, xx, y + 44, xx + 22, y + 280, (70, 64, 58))
        rect(l, x - 80, y - 86, x + 80, y - 30, (40, 40, 44)); l.oval(x - 40, y - 60, 18, 18, (90, 90, 96)); l.oval(x + 40, y - 60, 18, 18, (90, 90, 96))     # the recorder
    tb = Layer(14204); table(tb); pcs['table'] = (tb, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    def clip(l, m):
        J = m.J(); w = J['wr_r']; rect(l, w[0] - 30, w[1] - 70, w[0] + 50, w[1] + 30, (150, 120, 80)); rect(l, w[0] - 22, w[1] - 60, w[0] + 42, w[1] + 22, (240, 238, 230))
    for nm, kw in (('res', dict(head=4, look=(1, 0))), ('res_lean', dict(head=16, look=(1, 0.2)))):
        L = Layer(14210 + len(pcs)); seated(L, 560, 650, 0.32, face='normal', hands=dict(sh_r=-40, el_r=-70, hand_r='grip', sh_l=-10, el_l=-50), after=clip, **kw, **LABC); pcs[nm] = (L, dict(rim_rgb=(220, 220, 220), shadow=(4, 6)))
    def cup(l, m):
        J = m.J(); w = J['wr_l']; l.fill([(w[0] - 30, w[1] - 40), (w[0] + 30, w[1] - 40), (w[0] + 26, w[1] + 30), (w[0] - 26, w[1] + 30)], (240, 236, 226), smooth=False)
    for nm, kw in (('ray_cup', dict(head=-4, look=(-1, 0), face='normal', hands=dict(sh_r=10, el_r=40, sh_l=-30, el_l=-80, hand_l='grip'), after=cup)),
                   ('ray_hands', dict(head=22, look=(0, 1), face='calm', hands=dict(sh_r=30, el_r=90, sh_l=-30, el_l=-90, hand_r='open', hand_l='open'))),
                   ('ray_still', dict(head=0, look=(0, 0), face='blank', hands=dict(sh_r=10, el_r=40, sh_l=-10, el_l=-40))),
                   ('ray_up', dict(head=-8, look=(-1, -0.4), face='calm', hands=dict(sh_r=10, el_r=40, sh_l=-10, el_l=-40)))):
        L = Layer(14220 + len(pcs)); seated(L, 1360, 650, 0.32, **RAY, **kw); pcs[nm] = (L, dict(rim_rgb=(220, 220, 220), shadow=(4, 6)))
    for nm, mood in (('gl_lady', 'smile'), ('gl_sad', 'sad')):
        L = Layer(14230 + len(pcs)); lady_art(L, 1640, 300, 0.6, mood); clip_rect(L, *GL)
        a_ = np.asarray(L.a).astype(np.float32) * 0.6; L.a = Image.fromarray(a_.astype(np.uint8)); L.da = ImageDraw.Draw(L.a); pcs[nm] = (L, NONE)
    return cv, pcs, dict(table=list(TB), glass=list(GL), rec=[TB[0], TB[1] - 60])


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(14301)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (20, 20, 22)); cigarette(pg, 1180, 340, 1320, 220, 9, label=True)
    LINES = ['Item #: SCP-013', 'Object Class: Safe', '', '242 cigarettes,', '"Blue Lady" in blue ink.', '', 'Effect: mental. Permanent.']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-013', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'BLUE LADY CIGARETTES', FI, 34, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(14303 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    rg = Layer(14306); rg.stroke(ell(SCALE_X[0], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (rg, NONE)

    def lines_sheet(seed, title, rows, y0=360, gap=70, size=34, rgb=PAPER, font=FCB, tsize=58, col=(40, 36, 34), x=600):
        c = sheet(seed, rgb=rgb)
        def post(im, off):
            if title: text_on(im, off, 960, 220, title, FI, tsize, (40, 36, 34))
            for i, s in enumerate(rows): tl(im, off, x, y0 + i * gap, s, font, size, col)
        return (c, CK, post)
    pcs['desc'] = lines_sheet(14310, 'SUBJECT DESCRIPTION', ['Sex:', 'Age:', 'Height:', 'Build:', 'Hair:', 'Eyes:', 'Lips:'], y0=340, gap=74, size=36, tsize=50)
    nt = sheet(14311, 560, 160, 1360, 940, rgb=(244, 242, 236))
    for q in range(14): nt.stroke([(600, 250 + q * 48), (1320, 250 + q * 48)], 1.2, (180, 200, 220), taper=False)
    pcs['note'] = (nt, CK)
    pcs['blank'] = (sheet(14312), CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-013', FI, 80, (40, 36, 34)))
    for i, x in enumerate((240, 760, 1280)):
        c = sheet(14320 + i, x, 160, x + 440, 940)
        def post(im, off, x=x, i=i):
            text_on(im, off, x + 220, 220, 'INTERVIEW', FI, 40, (40, 36, 34)); tl(im, off, x + 30, 280, 'Subject %s' % 'ABC'[i], FCB, 24, (40, 36, 34))
            rows = [['window seat', 'hums', 'same brand'], ['same brand', 'window seat', 'hums'], ['hums', 'same brand', 'window seat']][i]
            for j, s_ in enumerate(['Day %d' % (90 + i * 7)] + rows): tl(im, off, x + 30, 360 + j * 110, s_, FH if j else FCB, 30 if j else 24, (40, 50, 90) if j else (40, 36, 34))
        pcs['log%d' % i] = (c, CK, post)
    cl = Layer(14330)
    for x in (240, 760, 1280):
        for j in range(3): cl.stroke(ell(x + 140, 470 + j * 110, 150, 40, -0.3, 6.6, 50), 5, (200, 20, 24), taper=False)
    pcs['circles'] = (cl, NONE)
    pcs['lease'] = lines_sheet(14331, 'LEASE AGREEMENT', ['Unit: 4C', '', 'Tenant(s):', '  Irvine Rivers', '', '', 'Signed:'], y0=360, gap=70, size=34)
    def st(nm, lines, w, h_, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h_, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-013', 'BLUE LADY CIGARETTES'], 1400, 380, rot=4, seed=61)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=62)
    st('st_unknown', ['IDENTITY', 'UNKNOWN'], 860, 280, rot=-6, seed=63, xy=(960, 640))
    st('st_one', ['ONE', 'TENANT'], 700, 240, rot=7, seed=64, xy=(1100, 760))
    return cv, pcs


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
