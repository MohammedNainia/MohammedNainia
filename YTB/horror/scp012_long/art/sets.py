"""Cut-out sets for SCP-012 A BAD COMPOSITION (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-11.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a handwritten sheet of music, "On Mount Golgotha", written in the blood of many people, found in a storm-broken
tomb in northern Italy by archaeologist K.M. Sandoval. Kept in the dark, seen only on infrared, in an iron box hung high.
Our story: eleven graves around a MAESTRO grave; the page grows a line for everyone who finishes a part.
SAFETY: no wounds, no blood on bodies. Only red notes on paper and one red fingertip.
  storm     the Italian hillside at night: the chapel, the slope, the broken tomb mouth
  dig       the hillside next morning: tape, lamps, the ladder; Sandoval climbing down; the salvage men
  tomb      inside: wet stone, roots, the ledge with the page; workers with flashlights; the two who stare; the graves and
            MAESTRO; Sandoval with her lamp; Sandoval backing away
  camp      the camp at night in the rain: the tent lit from inside; the shadow writing
  score     the page itself on a black lab bench: staves added line by line, the empty line, the new red note; glass,
            magnifier, test tube
  cell      the test cell: table, lamp, the page in its frame; the subject walking in / sitting / leaning / standing;
            researchers behind the window
  hall      the rehearsal room: chairs and stands, the stands tipped, the musicians, the conductor
  vault     the dark room (drawn plain, tinted infrared in anim): the iron box, open, the measuring lines; the guard, the
            orderlies; Sandoval under the box, reaching
  monitor   the monitoring room: Sandoval older at the screen; the guard at his monitor (the screen is drawn live)
  file      the desk and every sheet: the page and danger scale, the lab result, the report, the photos; stamps
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S11 = _load('sets011', os.path.join(HOR, 'scp011_long', 'art', 'sets.py'))   # episode 11: helpers on top of episodes 8-10
S8 = S11.S8; S1 = S11.S1; S10 = S11.S10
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
seated, person, glasses, head_of = S10.seated, S11.person, S11.glasses, S11.head_of
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT
SETS = {}
INK, BLOOD = (34, 30, 30), (128, 16, 20)
OLDPAPER = (214, 198, 160)
SANDOVAL = dict(shirt=(170, 150, 104), shirt_d=(128, 110, 74), pants=(96, 84, 64), pants_d=(70, 60, 46), boots=(70, 48, 32), hair='long', hair_c=(70, 44, 30),
                skin=(214, 172, 140))
SAND_OLD = dict(SANDOVAL, shirt=(70, 76, 90), shirt_d=(50, 54, 66), pants=(50, 50, 58), pants_d=(36, 36, 42), hair_c=(110, 100, 96))
WORKER = dict(shirt=(70, 84, 104), shirt_d=(50, 60, 76), pants=(70, 84, 104), pants_d=(50, 60, 76), boots=(40, 34, 30), hair='short', hair_c=(60, 44, 32))
WORKER2 = dict(WORKER, hair_c=(30, 26, 24), skin=(190, 150, 120))
ORANGE = dict(shirt=(216, 110, 40), shirt_d=(170, 80, 30), pants=(216, 110, 40), pants_d=(170, 80, 30), boots=(50, 46, 44), hair='short', hair_c=(50, 40, 34))
LABC = dict(shirt=(226, 228, 232), shirt_d=(180, 184, 190), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28), hair='short', hair_c=(80, 60, 44))
GUARD = dict(shirt=(46, 52, 60), shirt_d=(32, 36, 42), pants=(40, 44, 50), pants_d=(28, 30, 34), boots=(20, 20, 20), hair='short', hair_c=(40, 32, 26))
MUS = dict(shirt=(30, 30, 34), shirt_d=(20, 20, 24), pants=(30, 30, 34), pants_d=(20, 20, 24), boots=(16, 16, 16), hair='short', hair_c=(50, 40, 34))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def clip_rect(l, x0, y0, x1, y1):
    """keep only what is inside a box on a layer"""
    m = Image.new('L', l.a.size, 0); ImageDraw.Draw(m).rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), fill=255)
    l.a = Image.fromarray(np.minimum(np.asarray(l.a), np.asarray(m))); l.da = ImageDraw.Draw(l.a)


def wide_hat(l, hx, hy, k, rgb=(150, 120, 80)):
    """Sandoval's wide field hat"""
    l.fill(ell(hx, hy - 96 * k, 230 * k, 40 * k), mix(rgb, (0, 0, 0), 0.2))
    l.fill([(hx - 110 * k, hy - 100 * k), (hx - 96 * k, hy - 200 * k), (hx + 96 * k, hy - 200 * k), (hx + 110 * k, hy - 100 * k)], rgb)
    l.stroke([(hx - 108 * k, hy - 116 * k), (hx + 108 * k, hy - 116 * k)], 12 * k + 0.6, (90, 60, 40), taper=False)


def torch(l, x, y, ang, k):
    """a flashlight held at (x, y) pointing at angle ang (degrees, 0 = right)"""
    d = (math.cos(math.radians(ang)), math.sin(math.radians(ang))); n = (-d[1], d[0])
    P = lambda u, v: (x + d[0] * u * k + n[0] * v * k, y + d[1] * u * k + n[1] * v * k)
    l.fill([P(-40, -14), P(60, -14), P(80, -24), P(80, 24), P(60, 14), P(-40, 14)], (50, 50, 54), smooth=False)
    l.fill([P(78, -22), P(84, -22), P(84, 22), P(78, 22)], (250, 240, 200), smooth=False)


def lantern(l, x, y, k):
    l.stroke([(x, y), (x, y + 40 * k)], 4 * k + 0.5, (60, 50, 40)); l.fill([(x - 40 * k, y + 40 * k), (x + 40 * k, y + 40 * k), (x + 46 * k, y + 150 * k), (x - 46 * k, y + 150 * k)], (250, 210, 130), smooth=False)
    box(l, x - 40 * k, y + 40 * k, x + 40 * k, y + 150 * k, 6 * k + 0.5, (60, 50, 40))


def staves(l, x0, x1, y, rgb=(90, 80, 70), gap=6.0, w=1.4):
    for q in range(5): l.stroke([(x0, y + q * gap), (x1, y + q * gap)], w, rgb, taper=False)


def notes(l, x0, x1, y, seed, rgb=INK, gap=6.0, hand=1.0, slant=0.0, dens=1.0, x_from=None):
    """one hand's line of music on a stave at y: note heads, stems, a few beams; hand sets size and shake"""
    g = R(seed); x = (x_from or x0) + 18; r = 3.2 * hand
    l.stroke([(x0 + 4, y - 4), (x0 + 10, y + 26), (x0 + 4, y + 30)], 1.6 * hand, rgb)        # a clef scrawl
    while x < x1 - 14:
        st = int(g.integers(0, 9)); ny = y + st * gap / 2 + g.normal(0, 0.5 * hand)
        l.fill(ell(x, ny, r * 1.25, r * 0.9, 0, 2 * math.pi, 12), rgb)
        up = st > 4; sx = x + (r * 1.1 if up else -r * 1.1)
        l.stroke([(sx, ny), (sx + slant * 6, ny + (-24 if up else 24) * hand)], 1.3 * hand, rgb, taper=False)
        if g.random() < 0.25: l.stroke([(sx + slant * 6, ny + (-24 if up else 24) * hand), (sx + slant * 6 + 14, ny + (-22 if up else 22) * hand)], 2.0 * hand, rgb, taper=False)
        if g.random() < 0.08: l.stroke([(x + 10, y), (x + 10, y + 4 * gap)], 1.4, rgb, taper=False); x += 10    # bar line
        x += g.uniform(14, 26) / dens


# ================================================================ storm: the hillside at night
CH = (1250, 520)                                                        # the chapel
HOLE = (1250, 660)


@piece_set
def storm():
    cv = background((20, 24, 38), (46, 52, 66), 12001)
    s = Layer(12002); g = R(12003)
    for i in range(5): s.oval(g.uniform(0, 1920), g.uniform(60, 300), g.uniform(240, 420), g.uniform(50, 90), (32, 36, 50))         # clouds
    s.fill([(-20, 640), (300, 560), (620, 600), (900, 520), (1940, 560), (1940, 1100), (-20, 1100)], (30, 38, 40))                  # far hills
    s.fill([(-20, 820), (500, 760), (900, 700), (1150, 600), (1400, 590), (1700, 640), (1940, 700), (1940, 1100), (-20, 1100)], (40, 54, 44))   # the hillside
    for q in range(9): s.stroke([(-20, 860 + q * 26), (900, 760 + q * 30), (1940, 760 + q * 34)], 2, (34, 46, 38), taper=False)    # terraces
    for x, y in ((300, 760), (420, 740), (1640, 640), (1760, 660), (1860, 690)):                                                   # cypresses
        s.fill(ell(x, y - 120, 26, 130), (20, 30, 26)); s.stroke([(x, y), (x, y + 20)], 6, (30, 24, 20))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    c = Layer(12004); x, y = CH
    rect(c, x - 130, y - 110, x + 130, y + 60, (120, 112, 100)); c.fill([(x - 150, y - 110), (x, y - 210), (x + 150, y - 110)], (90, 70, 60), smooth=False)
    rect(c, x - 40, y - 290, x + 40, y - 190, (120, 112, 100)); c.fill([(x - 50, y - 290), (x, y - 330), (x + 50, y - 290)], (90, 70, 60), smooth=False)
    c.oval(x, y - 250, 16, 22, (30, 30, 34)); c.stroke([(x, y - 370), (x, y - 330)], 6, (60, 56, 52), taper=False); c.stroke([(x - 16, y - 356), (x + 16, y - 356)], 6, (60, 56, 52), taper=False)
    c.fill([(x - 30, y + 60), (x - 30, y - 30), (x, y - 56), (x + 30, y - 30), (x + 30, y + 60)], (50, 36, 30))
    for q in range(6): c.stroke([(x - 130, y - 80 + q * 26), (x + 130, y - 80 + q * 26)], 1.4, (100, 94, 84), taper=False)
    pcs['chapel'] = (c, dict(rim_rgb=(150, 150, 160), shadow=(5, 7)))
    gr = Layer(12005); gr.fill(ell(HOLE[0], HOLE[1], 240, 60), (44, 60, 48)); pcs['ground'] = (gr, NONE)
    cvl = Layer(12006); hx, hy = HOLE
    cvl.fill([(hx - 240, hy - 10), (hx - 160, hy - 60), (hx - 40, hy - 40), (hx + 80, hy - 70), (hx + 220, hy - 30), (hx + 250, hy + 30), (hx + 120, hy + 70), (hx - 100, hy + 60), (hx - 230, hy + 40)], (16, 14, 14))
    for i in range(7): a = g.uniform(0, math.pi); cvl.stroke([(hx + math.cos(a) * 200, hy - 40 + math.sin(a) * 10), (hx + math.cos(a) * 140, hy + 20)], 4, (60, 48, 36))   # roots
    for x_ in (-120, 30, 150): rect(cvl, hx + x_, hy - 10, hx + x_ + 60, hy + 30, (90, 84, 76))                                       # stone blocks
    cvl.fill([(hx - 30, hy + 50), (hx - 10, hy - 30), (hx + 40, hy - 26), (hx + 50, hy + 50)], (36, 30, 30))                           # the tomb mouth
    pcs['cave'] = (cvl, dict(rim_rgb=(120, 110, 100), shadow=None))
    return cv, pcs, dict(chapel=list(CH), hole=list(HOLE))


# ================================================================ dig: the next morning
DH = (980, 760)


@piece_set
def dig():
    cv = background((176, 186, 196), (214, 210, 196), 12101)
    s = Layer(12102); g = R(12103)
    s.fill([(-20, 600), (500, 540), (1100, 520), (1940, 560), (1940, 1100), (-20, 1100)], (110, 120, 90))
    s.fill([(-20, 700), (1940, 660), (1940, 1100), (-20, 1100)], (120, 104, 76))                                                     # mud
    for _ in range(120): x, y = g.uniform(0, 1920), g.uniform(700, 1090); s.oval(x, y, g.uniform(6, 20), 4, (100, 86, 62))
    x, y = 1500, 520; rect(s, x - 130, y - 110, x + 130, y + 60, (170, 160, 146)); s.fill([(x - 150, y - 110), (x, y - 210), (x + 150, y - 110)], (130, 100, 86), smooth=False)   # chapel behind
    s.fill(ell(DH[0], DH[1], 300, 80), (30, 24, 22)); s.fill(ell(DH[0], DH[1] - 30, 300, 40), (90, 76, 58))                          # the hole
    s.fill(ell(DH[0], DH[1] + 4, 270, 66), (24, 20, 18))
    for x in (560, 760, 1200, 1400):                                                                                                  # tape posts
        s.stroke([(x, 820), (x, 700)], 8, (90, 70, 50), taper=False)
    for a, b in ((560, 760), (760, 1200), (1200, 1400)): s.stroke([(a, 712), ((a + b) / 2, 724), (b, 712)], 6, (230, 190, 40))
    for x in (640, 1320):                                                                                                             # lamps on stands
        s.stroke([(x, 820), (x, 600)], 6, (40, 40, 44), taper=False); s.stroke([(x - 30, 840), (x, 820), (x + 30, 840)], 5, (40, 40, 44)); rect(s, x - 30, 570, x + 30, 610, (40, 40, 44)); s.oval(x, 600, 22, 8, (250, 240, 200))
    s.fill([(200, 700), (320, 560), (440, 700)], (90, 110, 80), smooth=False)                                                         # a tent
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    sd = Layer(12104); k = 0.26
    for x_ in (DH[0] - 50, DH[0] + 50): sd.stroke([(x_, DH[1] + 60), (x_ + 10, DH[1] - 160)], 9, (150, 110, 70), taper=False)
    for q in range(5): yy = DH[1] + 40 - q * 46; sd.stroke([(DH[0] - 50, yy), (DH[0] + 54, yy)], 6, (150, 110, 70), taper=False)
    m = Man(DH[0], DH[1] - 210, k, face='calm', look=(0, 1), head=10, sh_r=22, el_r=40, sh_l=-22, el_l=-40, hand_r='grip', hand_l='grip', **SANDOVAL); m.draw(sd)
    wide_hat(sd, *head_of(m), k)
    clip_rect(sd, -20, -20, 1940, DH[1] - 10)   # the front lip over her legs
    pcs['sandoval'] = (sd, dict(rim_rgb=(220, 210, 190), shadow=(4, 6)))
    wk = Layer(12105)
    for x_, dr, lk in ((560, WORKER, (1, 0.4)), (1420, WORKER2, (-1, 0.4)), (1560, WORKER, (-1, 0.2))):
        m = Man(x_, S8.feet(860, 0.26), 0.26, face='normal', look=lk, sh_r=-20 if lk[0] < 0 else -8, el_r=-60 if lk[0] < 0 else -4, **dr); m.draw(wk)
        J = m.J(); torch(wk, *J['wr_r'], 160 if lk[0] < 0 else 20, 0.6)
    pcs['workers'] = (wk, dict(rim_rgb=(220, 210, 190), shadow=(4, 6)))
    return cv, pcs, dict(hole=list(DH))


# ================================================================ tomb: inside
LEDGE = (960, 470)
GRAVES = [(300, 320), (240, 560), (300, 800), (520, 240), (560, 560), (1400, 240), (1360, 560), (1620, 320), (1680, 560), (1620, 800), (960, 140)]


def tomb_page(l, cx, cy, s=1.0):
    """the page lying on the ledge, seen nearly flat"""
    l.fill([(cx - 90 * s, cy - 16 * s), (cx + 90 * s, cy - 20 * s), (cx + 110 * s, cy + 16 * s), (cx - 110 * s, cy + 18 * s)], OLDPAPER, smooth=False)
    for q in range(4): l.stroke([(cx - 92 * s + q * 2, cy - 10 * s + q * 8 * s), (cx + 96 * s + q * 4, cy - 12 * s + q * 8 * s)], 1.2, (120, 100, 80), taper=False)
    g = R(12211)
    for _ in range(26): l.dot(cx + g.uniform(-90, 96) * s, cy + g.uniform(-10, 16) * s, 1.6 * s, [INK, BLOOD][int(g.random() < 0.45)])


@piece_set
def tomb():
    cv = background((40, 36, 32), (14, 12, 12), 12201)
    s = Layer(12202); g = R(12203)
    full(s, (52, 48, 42))
    for r_ in range(14):                                                                                                    # stone courses
        y = r_ * 76 + g.uniform(-4, 4); s.stroke([(-20, y), (1940, y + g.uniform(-6, 6))], 3, (36, 32, 28), taper=False)
        for q in range(12): x = (q + (r_ % 2) * 0.5) * 170 + g.uniform(-10, 10); s.stroke([(x, y), (x, y + 76)], 3, (36, 32, 28), taper=False)
    s.fill(ell(960, 0, 1100, 150, 0, math.pi, 40) + [(-200, -40), (2100, -40)], (24, 20, 18))
    for _ in range(14): x = g.uniform(60, 1860); s.stroke([(x, -10), (x + g.uniform(-30, 30), g.uniform(80, 240))], g.uniform(3, 7), (60, 48, 36))   # roots
    s.fill([(-20, 900), (1940, 880), (1940, 1100), (-20, 1100)], (20, 26, 30))                                            # water
    for _ in range(30): x, y = g.uniform(0, 1920), g.uniform(910, 1090); s.stroke([(x, y), (x + g.uniform(40, 120), y)], 2, (40, 52, 60), taper=False)
    s.fill([(60, 900), (120, 760), (520, 720), (560, 880)], (70, 64, 56))                                                 # the fallen slab
    rect(s, LEDGE[0] - 220, LEDGE[1] + 10, LEDGE[0] + 220, LEDGE[1] + 40, (90, 84, 76))                                    # the ledge
    s.fill(ell(LEDGE[0], LEDGE[1] - 60, 220, 180, math.pi, 2 * math.pi, 30) + [(LEDGE[0] + 220, LEDGE[1] + 10), (LEDGE[0] - 220, LEDGE[1] + 10)], (30, 26, 24))   # the niche
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    pg = Layer(12204); tomb_page(pg, LEDGE[0], LEDGE[1]); pcs['page'] = (pg, dict(rim_rgb=(200, 190, 170), shadow=(2, 3)))
    gv = Layer(12205)
    for x, y in GRAVES:
        gv.fill(ell(x, y - 30, 60, 50, math.pi, 2 * math.pi, 20) + [(x + 60, y + 70), (x - 60, y + 70)], (74, 70, 64))
        gv.fill(ell(x, y - 20, 44, 36, math.pi, 2 * math.pi, 20) + [(x + 44, y + 56), (x - 44, y + 56)], (28, 24, 22))
        gv.stroke([(x, y + 4), (x, y + 40)], 4, (90, 86, 80), taper=False); gv.stroke([(x - 14, y + 16), (x + 14, y + 16)], 4, (90, 86, 80), taper=False)
    bx, by = LEDGE[0], LEDGE[1] + 40
    gv.fill([(bx - 170, by), (bx + 170, by), (bx + 180, 900), (bx - 180, 900)], (96, 90, 82), smooth=False)                 # the big grave under the ledge
    box(gv, bx - 150, by + 30, bx + 150, 880, 5, (70, 66, 60))
    pcs['graves'] = (gv, dict(rim_rgb=(160, 150, 140), shadow=(4, 6)), lambda im, off: text_on(im, off, bx, by + 170, 'MAESTRO', 'C:/Windows/Fonts/georgiab.ttf', 54, (52, 48, 44)))
    def man_torch(l, x, yf, k, dr, ang, face='normal', look=(0, 0), head=0, arm=None):
        m = Man(x, S8.feet(yf, k), k, face=face, look=look, head=head, **dr, **(arm or dict(sh_r=-70, el_r=-30, hand_r='grip'))); m.draw(l)
        J = m.J(); torch(l, *J['wr_r'], ang, k * 2.2); return J['wr_r']
    wk = Layer(12206); tips = []
    tips.append(man_torch(wk, 420, 1000, 0.3, WORKER, -30, look=(1, -0.6)))
    tips.append(man_torch(wk, 1500, 1000, 0.3, WORKER2, -150, look=(-1, -0.6), arm=dict(sh_r=10, el_r=-120, hand_r='grip')))
    tips.append(man_torch(wk, 1700, 1010, 0.32, WORKER, -150, look=(-1, -0.4), arm=dict(sh_r=10, el_r=-120, hand_r='grip')))
    pcs['workers'] = (wk, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    two = Layer(12207)
    t1 = man_torch(two, 720, 1000, 0.34, WORKER, -40, face='blank', look=(0.6, -1), head=-6)
    t2 = man_torch(two, 1200, 1000, 0.34, WORKER2, -140, face='blank', look=(-0.6, -1), head=6, arm=dict(sh_r=10, el_r=-120, hand_r='grip'))
    pcs['two'] = (two, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    sl = Layer(12208); m = Man(640, S8.feet(1000, 0.3), 0.3, face='afraid', look=(1, -0.8), head=-8, sh_l=-120, el_l=-30, hand_l='grip', **SANDOVAL); m.draw(sl)
    wide_hat(sl, *head_of(m), 0.3); J = m.J(); lantern(sl, J['wr_l'][0], J['wr_l'][1], 0.3)
    pcs['sand_lamp'] = (sl, dict(rim_rgb=(220, 200, 160), shadow=(4, 6)))
    sb = Layer(12209); m = Man(420, S8.feet(1000, 0.3), 0.3, face='afraid', look=(-1, 0), head=-14, sh_r=-150, el_r=-150, sh_l=150, el_l=150, hand_r='open', hand_l='open', hip_r=-14, kn_r=20, **SANDOVAL); m.draw(sb)
    hx, hy = head_of(m); wide_hat(sb, hx, hy, 0.3)
    for sd in (-1, 1): sb.oval(hx + sd * 30, hy + 6, 34, 24, SANDOVAL['skin'])                                             # hands over her eyes
    pcs['sand_back'] = (sb, dict(rim_rgb=(220, 200, 160), shadow=(4, 6)))
    return cv, pcs, dict(ledge=list(LEDGE), graves=GRAVES, maestro=[bx, by + 170], tips=[list(t) for t in tips], tips2=[list(t1), list(t2)])


# ================================================================ camp: night, rain, the tent
TENT = (980, 760)


@piece_set
def camp():
    cv = background((14, 18, 28), (26, 30, 36), 12301)
    s = Layer(12302); g = R(12303)
    s.fill([(-20, 640), (600, 580), (1300, 600), (1940, 560), (1940, 1100), (-20, 1100)], (24, 30, 30))
    s.fill([(-20, 840), (1940, 820), (1940, 1100), (-20, 1100)], (30, 30, 30))
    for x in (300, 1600):
        s.fill([(x - 200, 840), (x, 620), (x + 200, 840)], (40, 50, 44), smooth=False); s.fill([(x - 30, 840), (x, 740), (x + 30, 840)], (16, 18, 18), smooth=False)
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    x, y = TENT
    tn = Layer(12304); tn.fill([(x - 300, y + 80), (x, y - 260), (x + 300, y + 80)], (50, 62, 52), smooth=False)
    tn.stroke([(x, y - 260), (x, y - 300)], 6, (60, 50, 40), taper=False); tn.stroke([(x - 300, y + 80), (x - 380, y + 100)], 2, (120, 120, 120)); tn.stroke([(x + 300, y + 80), (x + 380, y + 100)], 2, (120, 120, 120))
    pcs['tent'] = (tn, dict(rim_rgb=(120, 130, 120), shadow=(4, 6)))
    lt = Layer(12305); lt.fill([(x - 296, y + 78), (x, y - 254), (x + 296, y + 78)], (236, 190, 110), smooth=False); pcs['lit'] = (lt, NONE)
    sh = Layer(12306); m = Man(x - 30, y - 120, 0.18, kneel=True, head=30, sh_r=40, el_r=60, sh_l=-10, el_l=-60, hand_r='grip', **WORKER); m.draw(sh)
    rect(sh, x - 10, y + 40, x + 120, y + 60, (0, 0, 0))
    sh.im = Image.fromarray(np.zeros(np.asarray(sh.im).shape, np.uint8) + np.array((60, 36, 20), np.uint8)); sh.d = ImageDraw.Draw(sh.im)
    sh.ink = Image.new('RGBA', sh.ink.size, (0, 0, 0, 0)); sh.di = ImageDraw.Draw(sh.ink); sh.ops = []
    pcs['shadow'] = (sh, NONE)
    return cv, pcs, dict(tent=list(TENT))


# ================================================================ score: the page on a black bench
PG = (600, 60, 1320, 1030)                                              # the sheet
SY0, SGAP = 196, 43                                                     # first stave, stave spacing
NSLOT = 19
HANDS = [(1.0, 0.0, 1.0, INK), (0.9, 0.2, 1.2, BLOOD), (1.2, -0.3, 0.8, INK), (1.0, 0.5, 1.0, BLOOD), (0.8, 0.0, 1.4, INK), (1.3, 0.2, 0.7, BLOOD),
         (1.0, -0.2, 1.1, INK), (0.9, 0.4, 1.3, BLOOD), (1.1, 0.0, 0.9, BLOOD), (1.0, 0.3, 1.0, INK), (1.2, -0.4, 0.8, BLOOD),
         (1.4, 0.6, 0.6, BLOOD), (1.3, -0.5, 0.7, BLOOD),                                                    # the two salvage men: big, shaking
         (0.9, 0.3, 1.2, BLOOD), (1.1, 0.5, 0.9, BLOOD), (1.0, -0.3, 1.0, BLOOD), (1.2, 0.2, 0.8, BLOOD), (1.0, 0.4, 1.1, BLOOD), (1.0, 0.0, 1.0, BLOOD)]


def sy(i): return SY0 + i * SGAP


def slot(l, i, seed, x_from=None):
    h, sl, dn, rgb = HANDS[i]; notes(l, PG[0] + 40, PG[2] - 40, sy(i), seed, rgb, hand=h, slant=sl, dens=dn, x_from=x_from)


def score_page(l, n=11, seed=12400):
    """the sheet with n filled staves and every stave line ruled"""
    l.fill([(PG[0], PG[1]), (PG[2], PG[1] - 6), (PG[2] + 6, PG[3]), (PG[0] + 4, PG[3] + 4)], OLDPAPER, smooth=False)
    l.shade(oval=(PG[0] + 80, PG[3] - 60, 260, 200), k=(0.86, 0.8, 0.72), blur=60); l.shade(oval=(PG[2] - 40, PG[1] + 40, 200, 160), k=(0.9, 0.86, 0.8), blur=50)
    for i in range(n): staves(l, PG[0] + 40, PG[2] - 40, sy(i))
    for i in range(n): slot(l, i, seed + i)


@piece_set
def score():
    cv = background((20, 20, 22), (8, 8, 10), 12401)
    b = Layer(12402); full(b, (14, 14, 16)); b.fill(ell(960, 560, 700, 520), (26, 26, 28)); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    p = Layer(12403); score_page(p, 11)
    pcs['page'] = (p, dict(rim_rgb=(200, 190, 170), shadow=(8, 12)), lambda im, off: text_on(im, off, 960, 120, 'On Mount Golgotha', FH, 50, (60, 30, 26)))
    for i in range(11, NSLOT):
        L = Layer(12410 + i); staves(L, PG[0] + 40, PG[2] - 40, sy(i)); slot(L, i, 12500 + i); pcs['st%d' % i] = (L, NONE)
        E = Layer(12440 + i); staves(E, PG[0] + 40, PG[2] - 40, sy(i), rgb=(70, 60, 54), w=1.6); pcs['emp%d' % i] = (E, NONE)
    nn = Layer(12470); x, y = PG[2] - 70, sy(2); nn.fill(ell(x, y + 9, 5, 3.6, 0, 2 * math.pi, 12), BLOOD); nn.stroke([(x + 4, y + 9), (x + 4, y - 15)], 1.6, BLOOD, taper=False)
    pcs['newnote'] = (nn, NONE)
    gl = Layer(12471); gl.fill([(PG[0] - 30, PG[1] - 30), (PG[2] + 30, PG[1] - 36), (PG[2] + 36, PG[3] + 30), (PG[0] - 26, PG[3] + 34)], (200, 220, 230))
    gl.fill([(PG[0] - 20, PG[1] - 20), (PG[0] + 260, PG[1] - 22), (PG[0] - 20, PG[1] + 300)], (240, 248, 255), smooth=False)
    pcs['glass'] = ('img', None, None)
    gi, go = sprite(gl, **NONE); a = np.asarray(gi).copy(); a[..., 3] = (a[..., 3] * 0.16).astype(np.uint8); pcs['glass'] = ('img', Image.fromarray(a), go)
    mg = Layer(12472); cx, cy, r = 900, 420, 150
    mg.stroke(ell(cx, cy, r, r, 0, 2 * math.pi, 60), 22, (60, 50, 40), taper=False); mg.stroke([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.8, cy + r * 1.8)], 34, (60, 40, 30))
    pcs['mag'] = (mg, dict(rim_rgb=(200, 190, 170), shadow=(10, 14)))
    tb = Layer(12473); x, y = 960, 560
    tb.fill([(x - 50, y - 340), (x + 50, y - 340), (x + 50, y + 260), (x, y + 320), (x - 50, y + 260)], (210, 226, 232))
    tb.fill([(x - 46, y + 120), (x + 46, y + 120), (x + 46, y + 258), (x, y + 314), (x - 46, y + 258)], (150, 20, 26))
    tb.fill([(x - 30, y - 330), (x - 18, y - 330), (x - 18, y + 240), (x - 30, y + 230)], (246, 250, 255), smooth=False)
    rect(tb, x - 60, y - 380, x + 60, y - 340, (60, 60, 64))
    pcs['tube'] = (tb, dict(rim_rgb=(200, 210, 220), shadow=(8, 12)))
    return cv, pcs, dict(pg=list(PG), sy0=SY0, sgap=SGAP, nslot=NSLOT)


# ================================================================ cell: the test cell
TBL = (960, 780)


@piece_set
def cell():
    cv = background((150, 150, 146), (110, 110, 108), 12601)
    s = Layer(12602); g = R(12603)
    full(s, (150, 150, 146))
    for q in range(12): s.stroke([(q * 170, -20), (q * 170, 820)], 2, (136, 136, 132), taper=False)
    s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (100, 100, 98))
    rect(s, 240, 160, 760, 440, (60, 64, 70)); rect(s, 260, 180, 740, 420, (24, 28, 34)); box(s, 240, 160, 760, 440, 6, (90, 90, 92))     # the observation window
    rect(s, 1480, 300, 1740, 830, (110, 110, 112)); rect(s, 1500, 320, 1720, 830, (130, 130, 132)); s.dot(1690, 590, 10, (60, 60, 60))   # the door
    s.stroke([(TBL[0], -20), (TBL[0], 150)], 4, (40, 40, 40), taper=False)                                                       # the lamp cord
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    lm = Layer(12604); lm.fill([(TBL[0] - 90, 230), (TBL[0] - 30, 150), (TBL[0] + 30, 150), (TBL[0] + 90, 230)], (60, 64, 60), smooth=False); lm.oval(TBL[0], 232, 60, 10, (255, 240, 200))
    pcs['lamp'] = (lm, dict(rim_rgb=(200, 200, 200), shadow=None))
    rs = Layer(12605)
    for x_ in (360, 500, 640): Man(x_, 260, 0.2, face='afraid' if x_ == 500 else 'normal', look=(0.6, 0.6), **LABC).draw(rs)
    clip_rect(rs, 260, 180, 740, 420); pcs['res'] = (rs, NONE)
    ra = Layer(12606)
    for x_, kw in ((360, dict(look=(0.6, 0.6))), (500, dict(back=True)), (640, dict(look=(0.6, 0.6)))): Man(x_, 260, 0.2, face='normal', **LABC, **kw).draw(ra)
    clip_rect(ra, 260, 180, 740, 420); pcs['res_away'] = (ra, NONE)
    dr = Layer(12607); rect(dr, 1500, 320, 1720, 830, (230, 230, 220)); dr.fill([(1500, 320), (1420, 290), (1420, 860), (1500, 830)], (130, 130, 132), smooth=False)
    pcs['door_open'] = (dr, NONE)
    wk = Layer(12608); Man(1610, S8.feet(840, 0.3), 0.3, face='normal', look=(-1, 0), **ORANGE).draw(wk); pcs['sub_walk'] = (wk, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    def tbl(l):
        x, y = TBL
        l.fill([(x - 360, y - 40), (x + 360, y - 40), (x + 400, y + 20), (x - 400, y + 20)], (120, 96, 70), smooth=False); rect(l, x - 400, y + 20, x + 400, y + 44, (90, 70, 50))
        for xx in (x - 370, x + 350): rect(l, xx, y + 44, xx + 22, y + 260, (80, 62, 46))
        l.fill([(x - 120, y - 30), (x + 120, y - 30), (x + 150, y + 12), (x - 150, y + 12)], (60, 46, 34), smooth=False)                    # the frame
        l.fill([(x - 104, y - 26), (x + 104, y - 26), (x + 130, y + 6), (x - 130, y + 6)], OLDPAPER, smooth=False)
        g_ = R(12609)
        for q in range(4): l.stroke([(x - 100 - q * 6, y - 20 + q * 7), (x + 100 + q * 6, y - 20 + q * 7)], 1.2, (120, 100, 80), taper=False)
        for _ in range(30): l.dot(x + g_.uniform(-110, 110), y + g_.uniform(-20, 4), 1.6, [INK, BLOOD][int(g_.random() < 0.5)])
    def chair(l, x, y):
        rect(l, x - 80, y - 300, x + 80, y - 280, (70, 70, 74)); rect(l, x - 80, y - 300, x - 64, y + 120, (70, 70, 74)); rect(l, x + 64, y - 300, x + 80, y + 120, (70, 70, 74))
    for nm, kw in (('sub_sit', dict(head=6, look=(0, 0.6), face='normal', hands=dict(sh_r=10, el_r=40, sh_l=-10, el_l=-40))),
                   ('sub_lean', dict(head=24, look=(0, 1), face='blank', hands=dict(sh_r=30, el_r=70, sh_l=-10, el_l=-40, hand_r='open')))):
        L = Layer(12610 + len(pcs)); chair(L, TBL[0], TBL[1] - 60); seated(L, TBL[0], TBL[1] - 60, 0.3, **kw, **ORANGE); tbl(L); pcs[nm] = (L, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    st = Layer(12620); chair(st, TBL[0] - 300, TBL[1] - 60); Man(TBL[0] - 300, S8.feet(TBL[1] + 120, 0.3), 0.3, face='calm', look=(0, 0), **ORANGE).draw(st); tbl(st)
    pcs['sub_stand'] = (st, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    em = Layer(12621); chair(em, TBL[0], TBL[1] - 60); tbl(em); pcs['empty'] = (em, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    return cv, pcs, dict(table=list(TBL), lamp=[TBL[0], 232], window=[500, 300])


# ================================================================ hall: the rehearsal room
CHX = [480, 720, 960, 1200, 1440]; CHY = 800


def music_stand(l, x, y, tipped=0.0):
    a = math.radians(tipped); c, s_ = math.cos(a), math.sin(a)
    P = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c)
    l.stroke([P(0, 0), P(0, -300)], 6, (40, 40, 44), taper=False)
    l.fill([P(-90, -300), P(90, -300), P(80, -400), P(-80, -400)], (50, 50, 54), smooth=False)
    l.fill([P(-70, -310), P(70, -310), P(62, -392), P(-62, -392)], (226, 220, 200), smooth=False)
    if not tipped: l.stroke([(x - 50, y + 10), (x, y), (x + 50, y + 10)], 5, (40, 40, 44))


def hall_chair(l, x, y):
    rect(l, x - 70, y - 120, x + 70, y - 100, (100, 60, 40)); rect(l, x - 70, y - 320, x - 56, y + 60, (100, 60, 40)); rect(l, x + 56, y - 320, x + 70, y + 60, (100, 60, 40))
    rect(l, x - 70, y - 330, x + 70, y - 290, (110, 66, 44))


@piece_set
def hall():
    cv = background((40, 30, 28), (16, 12, 12), 12701)
    s = Layer(12702); g = R(12703)
    full(s, (36, 26, 24))
    for q in range(24): x = q * 84; s.fill([(x, -20), (x + 60, -20), (x + 50, 760), (x + 10, 760)], (70, 24, 26))                 # the curtain
    s.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (70, 48, 32))
    for q in range(8): s.stroke([(-20, 780 + q * 40), (1940, 780 + q * 40)], 2, (56, 38, 26), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    ch = Layer(12704)
    for x in CHX: hall_chair(ch, x, CHY)
    pcs['chairs'] = (ch, dict(rim_rgb=(160, 120, 100), shadow=(4, 6)))
    for i, x in enumerate(CHX):
        L = Layer(12710 + i); music_stand(L, x + 30, CHY + 140); pcs['stand%d' % i] = (L, dict(rim_rgb=(160, 150, 140), shadow=(3, 5)))
        L = Layer(12720 + i); music_stand(L, x + 30, CHY + 140, tipped=-80 if i % 2 else 80); pcs['tip%d' % i] = (L, dict(rim_rgb=(160, 150, 140), shadow=(3, 5)))
    mu = Layer(12730)
    for i, x in enumerate(CHX[:4]):
        def inst(l, m, i=i):
            J = m.J()
            if i == 0: l.fill(ell(J['wr_l'][0] + 10, J['wr_l'][1] - 30, 30, 50), (150, 80, 40)); l.stroke([J['wr_r'], (J['wr_l'][0] + 40, J['wr_l'][1] - 40)], 3, (200, 190, 170))   # violin, bow
            if i == 1: l.fill(ell(m.x, m.y + 560 * m.k, 70, 120), (130, 66, 34)); l.stroke([(m.x, m.y + 300 * m.k), (m.x, m.y + 900 * m.k)], 6, (40, 30, 26))                  # cello
            if i == 2: l.stroke(ell(m.x + 40, m.y + 300 * m.k, 50, 50, 0, 2 * math.pi, 30), 10, (200, 170, 70), taper=False)                                                 # horn
            if i == 3: rect(l, m.x - 160, m.y + 380 * m.k, m.x + 160, m.y + 440 * m.k, (40, 30, 26)); rect(l, m.x - 150, m.y + 380 * m.k, m.x + 150, m.y + 400 * m.k, (240, 236, 226))   # organ keys
        seated(mu, x, CHY - 100, 0.24, face='blank', look=(0, 0.6), head=6, hands=dict(sh_r=20, el_r=60, sh_l=-20, el_l=-60, hand_r='grip', hand_l='grip'), after=inst, **MUS)
    pcs['musicians'] = (mu, dict(rim_rgb=(200, 170, 140), shadow=(4, 6)))
    for nm, sh in (('cond_up', -160), ('cond_dn', -20)):
        L = Layer(12740 + len(pcs)); m = Man(960, S8.feet(1120, 0.34), 0.34, back=True, sh_r=sh, el_r=-20, hand_r='grip', sh_l=20, **MUS); m.draw(L)
        J = m.J(); L.stroke([J['wr_r'], add(J['wr_r'], rot((0, 90), -math.radians(sh + 180)))], 3, (240, 236, 226), taper=False)
        pcs[nm] = (L, dict(rim_rgb=(200, 170, 140), shadow=(4, 6)))
    return cv, pcs, dict(chx=CHX, chy=CHY)


# ================================================================ vault: the dark room
BOX = (960, 330, 160, 110)                                              # centre x, centre y, half w, half h
FLOOR = 960


@piece_set
def vault():
    cv = background((60, 62, 64), (40, 42, 44), 12801)
    s = Layer(12802); g = R(12803)
    full(s, (70, 72, 74))
    for r_ in range(10): s.stroke([(-20, r_ * 96), (1940, r_ * 96)], 2, (60, 62, 64), taper=False)
    s.fill([(-20, FLOOR - 120), (1940, FLOOR - 120), (1940, 1100), (-20, 1100)], (56, 58, 60))
    rect(s, 140, 360, 400, FLOOR - 120, (50, 52, 54)); box(s, 140, 360, 400, FLOOR - 120, 6, (40, 40, 42))                       # the door
    s.fill([(-20, -20), (1940, -20), (1940, 60), (-20, 60)], (50, 52, 54)); rect(s, 930, 50, 990, 80, (40, 40, 42))             # ceiling, hook plate
    rect(s, 1700, 100, 1780, 150, (40, 40, 42)); s.dot(1740, 125, 10, (120, 30, 30))                                             # the camera
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    cx, cy, hw, hh = BOX
    def ibox(l, open_=False):
        for sd in (-1, 1): l.stroke([(cx + sd * 120, cy - hh), (cx + sd * 20, 70)], 8, (60, 60, 64), taper=False)
        rect(l, cx - hw, cy - hh, cx + hw, cy + hh, (64, 60, 58)); box(l, cx - hw, cy - hh, cx + hw, cy + hh, 8, (44, 42, 40))
        for q in range(9):
            for yy in (cy - hh + 14, cy + hh - 14): l.dot(cx - hw + 20 + q * (2 * hw - 40) / 8, yy, 5, (100, 96, 90))
        l.stroke([(cx - hw, cy), (cx + hw, cy)], 4, (44, 42, 40), taper=False)
        if open_:
            l.fill([(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw - 20, cy - hh - 150), (cx - hw + 20, cy - hh - 150)], (80, 76, 72), smooth=False)
            rect(l, cx - hw + 20, cy - hh + 10, cx + hw - 20, cy + hh - 30, OLDPAPER)
            for q in range(6): l.stroke([(cx - hw + 30, cy - hh + 24 + q * 22), (cx + hw - 30, cy - hh + 24 + q * 22)], 1.4, (110, 90, 70), taper=False)
    b = Layer(12804); ibox(b); pcs['box'] = (b, dict(rim_rgb=(160, 160, 160), shadow=(6, 8)))
    bo = Layer(12805); ibox(bo, True); pcs['box_open'] = (bo, dict(rim_rgb=(160, 160, 160), shadow=(6, 8)))
    ms = Layer(12806)
    for y in range(int(cy + hh + 10), FLOOR - 20, 30): ms.stroke([(cx, y), (cx, y + 16)], 4, (230, 210, 60), taper=False)
    for x in list(range(40, int(cx - hw - 10), 30)) + list(range(int(cx + hw + 10), 1900, 30)): ms.stroke([(x, cy), (x + 16, cy)], 4, (230, 210, 60), taper=False)
    pcs['measure'] = (ms, NONE)
    dr = Layer(12807); rect(dr, 150, 370, 390, FLOOR - 120, (230, 226, 210)); pcs['door'] = (dr, NONE)
    gd = Layer(12808); m = Man(300, S8.feet(FLOOR - 100, 0.3), 0.3, face='normal', look=(1, -0.5), sh_r=-80, el_r=-30, hand_r='grip', **GUARD); m.draw(gd)
    J = m.J(); torch(gd, *J['wr_r'], -20, 0.7); pcs['guard'] = (gd, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    od = Layer(12809)
    for x_, dr_, kw in ((180, LABC, dict(sh_l=-40, el_l=-40)), (300, GUARD, dict(face='afraid', look=(1, -1), head=-10)), (420, LABC, dict(sh_r=40, el_r=40))):
        Man(x_, S8.feet(FLOOR - 100, 0.3), 0.3, **dr_, **kw).draw(od)
    pcs['orderlies'] = (od, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    for nm, kw in (('sand_up', dict(face='calm', look=(0, -1), head=-16)), ('sand_reach', dict(face='calm', look=(0, -1), head=-16, sh_l=-170, el_l=-6, hand_l='open'))):
        L = Layer(12810 + len(pcs)); m = Man(cx + 20, S8.feet(FLOOR - 60, 0.3), 0.3, **SAND_OLD, **kw); m.draw(L)
        hx, hy = head_of(m); L.stroke([(hx + 20, hy - 100), (hx + 40, hy - 30)], 4, (200, 200, 196))                                 # the grey streak
        if 'sh_l' in kw: J = m.J(); L.oval(*J['wr_l'], 9, 9, BLOOD)                                                                # the fingertip, dark
        pcs[nm] = (L, dict(rim_rgb=(200, 200, 200), shadow=(4, 6)))
    return cv, pcs, dict(box=list(BOX), floor=FLOOR, cam=[1740, 125])


# ================================================================ monitor: the monitoring room
SCR = (560, 150, 1360, 600)


@piece_set
def monitor():
    cv = background((30, 34, 40), (14, 16, 20), 12901)
    s = Layer(12902); full(s, (28, 32, 38))
    rect(s, SCR[0] - 30, SCR[1] - 30, SCR[2] + 30, SCR[3] + 30, (20, 20, 22)); rect(s, *SCR, (6, 10, 8))
    rect(s, 900, SCR[3] + 30, 1020, SCR[3] + 110, (20, 20, 22))
    for x0 in (120, 1520): rect(s, x0, 260, x0 + 280, 460, (20, 20, 22)); rect(s, x0 + 14, 274, x0 + 266, 446, (10, 20, 16))
    s.fill([(-20, 700), (1940, 700), (1940, 760), (-20, 760)], (60, 56, 52)); s.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (20, 20, 24))
    rect(s, 760, 680, 1160, 710, (40, 40, 44))
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    sd = Layer(12903); m = Man(780, 640, 0.34, back=True, head=-6, **SAND_OLD); m.draw(sd); hx, hy = head_of(m)
    clip_rect(sd, -20, -20, 1940, 1100)
    pcs['sand'] = (sd, dict(rim_rgb=(150, 200, 170), shadow=None))
    sp = Layer(12904); m = Man(820, 640, 0.34, back=True, head=-6, sh_r=-40, el_r=-80, hand_r='open', **SAND_OLD); m.draw(sp); hx, hy = head_of(m)
    pcs['sand_point'] = (sp, dict(rim_rgb=(150, 200, 170), shadow=None))
    gd = Layer(12905); Man(1180, 640, 0.34, back=True, head=4, **GUARD).draw(gd); pcs['guard'] = (gd, dict(rim_rgb=(150, 200, 170), shadow=None))
    return cv, pcs, dict(scr=list(SCR))


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


def face_photo(l, x0, y0, w, h, dress, seed, blur=False):
    l.fill([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h + 60), (x0, y0 + h + 60)], (240, 238, 230), smooth=False)
    rect(l, x0 + 16, y0 + 16, x0 + w - 16, y0 + h, (120, 116, 108))
    if not blur:
        m = Man(x0 + w / 2, y0 + h * 0.72, 0.7, face='normal', look=(0, 0), **dress); m.draw(l); clip_rect(l, x0, y0, x0 + w, y0 + h + 60)
        rect(l, x0, y0 + h, x0 + w, y0 + h + 60, (240, 238, 230)); box(l, x0, y0, x0 + w, y0 + h + 60, 2, (200, 196, 186))
    else:
        l.oval(x0 + w / 2, y0 + h * 0.5, w * 0.24, h * 0.3, (170, 150, 130)); l.oval(x0 + w / 2, y0 + h * 1.0, w * 0.4, h * 0.3, (100, 100, 96))


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(12951)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (20, 20, 22))
    staves(pg, 1180, 1320, 230, (180, 170, 150)); staves(pg, 1180, 1320, 290, (180, 170, 150)); notes(pg, 1180, 1320, 290, 12952, BLOOD, hand=0.8)
    LINES = ['Item #: SCP-012', 'Object Class: Euclid', '', 'Handwritten score,', '"On Mount Golgotha".', '', 'Red and black ink.']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-012', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'A BAD COMPOSITION', FI, 36, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(12953 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    rg = Layer(12956); rg.stroke(ell(SCALE_X[1], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (rg, NONE)

    def lines_sheet(seed, title, rows, y0=360, gap=70, size=34, rgb=PAPER, font=FCB, tsize=58):
        c = sheet(seed, rgb=rgb)
        def post(im, off):
            if title: text_on(im, off, 960, 220, title, FI, tsize, (40, 36, 34))
            for i, s in enumerate(rows): tl(im, off, 600, y0 + i * gap, s, font, size, (40, 36, 34))
        return (c, CK, post)
    pcs['result'] = lines_sheet(12960, 'LAB RESULT', ['Sample: red ink, SCP-012', 'Test: composition', '', 'Result:'], y0=340, gap=70, size=34)
    pcs['report'] = lines_sheet(12961, 'TEST REPORT', ['Subject: D-class', 'Exposure: 14 min', '', 'Self-injury: yes', 'Psychosis: yes', '', 'Last words:'], y0=340, gap=66, size=34)
    pcs['blank'] = (sheet(12962), CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-012', FI, 80, (40, 36, 34)))
    ph = Layer(12963); face_photo(ph, 360, 260, 420, 460, WORKER, 1); pcs['ph_a'] = (ph, dict(rim_rgb=(220, 214, 200), shadow=(8, 12)))
    ph = Layer(12964); face_photo(ph, 1140, 280, 420, 460, WORKER2, 2); pcs['ph_b'] = (ph, dict(rim_rgb=(220, 214, 200), shadow=(8, 12)))
    for i, (x, y) in enumerate(((300, 640), (720, 700), (1140, 660), (1500, 620))):
        ph = Layer(12965 + i); face_photo(ph, x, y, 260, 280, ORANGE, 3 + i, blur=True); pcs['bl%d' % i] = (ph, dict(rim_rgb=(220, 214, 200), shadow=(6, 10)))
    def st(nm, lines, w, h_, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h_, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-012', 'A BAD COMPOSITION'], 1300, 380, rot=4, seed=51)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=52)
    st('st_done', ['SECTION', 'COMPLETE'], 820, 260, rot=-6, seed=53, xy=(960, 560))
    st('st_ir', ['INFRARED', 'ONLY'], 820, 260, rot=5, seed=54)
    return cv, pcs


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
