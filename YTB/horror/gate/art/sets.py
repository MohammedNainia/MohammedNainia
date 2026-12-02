"""Cut-out pieces for "Don't Walk to the Gate" (after SCP-001 "The Gate Guardian", Dr Clef's proposal), Mujina paper painter, 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The Guardian is the approved concept (concept.py), drawn through TL so the same painting works at any size.
Sets: guard (frame 0: him, the walkers, Haru from behind), file (the SCP-001 file and its stamp), tower (Site 0 watching
from far away), photos (the same light on the horizon down the centuries), gface (his face: eyes shut / eyes open),
line (the 1 km marker, the runner, the sweep, the scorch), haru (her face in his light), arm (the note and the tallies),
fallen (him on his knees, the sword snapped), gate (the open gate, the garden), riders (the shapes of light round her)."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'dontblink', 'art'))
from paper import Layer, sprite, background, glow, R, INK, SS
from sets import haru_head, haru_face, SKIN, YEL, HAIR                 # Don't Blink's Haru (with the new hair)

ROOT = os.path.join(HERE, 'out', 'sprites')
IVORY = (238, 232, 216); GOLD = (214, 174, 84); GOLD_D = (150, 110, 50); SKINL = (236, 214, 186); HAIRL = (222, 196, 140)
STEEL = (226, 232, 244); RUBY = (180, 60, 40); NIGHT = (16, 14, 18); SAND = (54, 42, 38)
CX = 540
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    """pieces: name -> (Layer, sprite kwargs[, post(im, off)]) or ('img', RGBA image at 2x, (ox, oy))"""
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8'))           # the plate stays at 2x, like the pieces
    pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = sprite(v[0], **v[1])
            if len(v) > 2: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = list(off)
        if not k.startswith('x_'): sheet.alpha_composite(im, tuple(int(o) for o in off))
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def text_on(im, off, x, y, s, font, size, fill, rot=0, anchor='mm', stroke=0, sfill=None):
    """write on a finished sprite, at canvas coordinates (x, y)"""
    f = ImageFont.truetype(font, int(size * SS))
    t = Image.new('RGBA', (int(size * SS * (len(s) + 2)), int(size * SS * 2.4)), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sfill)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    px, py = x * SS - off[0] - t.width / 2, y * SS - off[1] - t.height / 2
    im.alpha_composite(t, (int(px), int(py)))


def dim(c, k=0.7, grey=0.35):
    m = sum(c) / 3; return tuple(int((v * (1 - grey) + m * grey) * k) for v in c)


class TL:
    """a Layer seen through a move and a scale: concept coordinates (his feet at 540, 1250) -> canvas"""
    def __init__(s, lay, sc=1.0, ox=540, oy=1250, ax=540, ay=1250): s.l, s.s, s.ox, s.oy, s.ax, s.ay = lay, sc, ox, oy, ax, ay
    def p(s, x, y): return (s.ox + (x - s.ax) * s.s, s.oy + (y - s.ay) * s.s)
    def P(s, pts): return [s.p(*q) for q in pts]
    def fill(s, pts, rgb, smooth=True): s.l.fill(s.P(pts), rgb, smooth)
    def oval(s, cx, cy, rx, ry, rgb): x, y = s.p(cx, cy); s.l.oval(x, y, rx * s.s, ry * s.s, rgb)
    def capsule(s, a, b, r0, r1, rgb): s.l.capsule(s.p(*a), s.p(*b), r0 * s.s, r1 * s.s, rgb)
    def stroke(s, pts, w=3.0, rgb=INK, smooth=True, taper=True): s.l.stroke(s.P(pts), max(0.7, w * s.s), rgb, smooth, taper)
    def dot(s, x, y, r, rgb=INK): x, y = s.p(x, y); s.l.dot(x, y, max(0.7, r * s.s), rgb)
    def _o(s, oval): x, y = s.p(oval[0], oval[1]); return (x, y, oval[2] * s.s, oval[3] * s.s)
    def shade(s, pts=None, k=(0.6, 0.6, 0.72), blur=20, oval=None):
        s.l.shade(s.P(pts) if pts else None, k=k, blur=max(2, blur * s.s), oval=s._o(oval) if oval else None)
    def light(s, pts=None, k=(1.16, 1.12, 1.06), blur=24, oval=None):
        s.l.light(s.P(pts) if pts else None, k=k, blur=max(2, blur * s.s), oval=s._o(oval) if oval else None)


# ================================================================ the Guardian (the approved concept)
def wing(lay, root, tip, k, drop, torn=False, tone=1.0):
    """one wing: a solid base, then three rows of overlapping feathers, longest at the tip. torn: gaps, drooping, dull"""
    n = 24; rr = R(int(abs(root[0]) + tip[1]))
    def top(t): return (root[0] + (tip[0] - root[0]) * t, root[1] + (tip[1] - root[1]) * t - math.sin(t * math.pi) * (20 if torn else 60))
    def end(t, scale):
        x, y = top(t); ln = drop * scale * (0.45 + 0.75 * t); return (x + k * ln * 0.18, y + ln)
    c = lambda rgb: dim(rgb, 0.62, 0.45) if torn else tuple(int(v * tone) for v in rgb)
    base = [top(i / 20) for i in range(21)] + [end(1 - i / 20, 0.92) for i in range(21)]
    lay.fill(base, c((206, 182, 134)))
    for scale, rgb, r0 in ((1.0, (214, 192, 146), 19), (0.62, (232, 216, 176), 19), (0.32, (246, 238, 212), 20)):
        for i in range(n):
            t = i / (n - 1)
            if torn and rr.random() < 0.3: continue
            (x, y), (ex, ey) = top(t), end(t, scale * (rr.uniform(0.6, 1.1) if torn else 1))
            lay.capsule((x, y), (ex, ey), r0, 5, c(rgb))
            lay.stroke([(x, y + 6), (x + (ex - x) * 0.9, y + (ey - y) * 0.9)], 1.2, c((176, 150, 104)))


def wings(lay, side=(-1, 1)):
    for k in side:
        wing(lay, (CX + k * 40, 520), (CX + k * 520, 120), k, 200)
        wing(lay, (CX + k * 40, 600), (CX + k * 500, 760), k, 170)


def halo_hair(h):
    for r, wd in ((96, 6), (84, 2)):
        h.stroke([(CX + r * math.cos(a / 40 * 2 * math.pi), 352 + r * math.sin(a / 40 * 2 * math.pi)) for a in range(41)], wd, GOLD, taper=False)
    h.fill([(486, 330), (594, 330), (604, 420), (612, 476), (596, 462), (584, 486), (566, 440), (514, 440), (496, 486), (484, 462), (468, 476), (476, 420)], (200, 168, 104), smooth=False)
    for dx in (-44, -36, 36, 44): h.stroke([(CX + dx * 0.9, 380), (CX + dx * 1.2, 470)], 1.6, (160, 126, 70))


def body(b, dy=0, robe_bottom=1250, kneel=False, c=lambda x: x):
    Y = lambda y: y + dy
    if kneel:                                                        # the robe pooled on the sand round his knees
        b.fill([(360, robe_bottom), (420, Y(900)), (436, Y(610)), (478, Y(476)), (602, Y(476)), (644, Y(610)), (660, Y(900)), (720, robe_bottom)], c(IVORY))
        for x0, x1 in ((470, 400), (520, 470), (560, 610), (610, 690)): b.stroke([(x0, Y(720)), (x1, robe_bottom - 8)], 2.2, c((196, 186, 166)))
        b.stroke([(360, robe_bottom - 4), (720, robe_bottom - 4)], 8, c(GOLD), taper=False)
    else:
        b.fill([(404, 1250), (436, 610), (478, 476), (602, 476), (644, 610), (676, 1250)], c(IVORY))
        for x0, x1 in ((470, 440), (500, 486), (580, 594), (610, 640)): b.stroke([(x0, 700), (x1, 1240)], 2.2, c((196, 186, 166)))
        b.stroke([(404, 1244), (676, 1244)], 8, c(GOLD), taper=False)
    b.fill([(CX - 10, Y(430)), (CX + 10, Y(430)), (CX + 12, Y(470)), (CX - 12, Y(470))], c(SKINL), smooth=False)
    b.fill([(476, Y(482)), (604, Y(482)), (616, Y(600)), (584, Y(664)), (496, Y(664)), (464, Y(600))], c(GOLD))   # breastplate
    b.stroke([(CX, Y(492)), (CX, Y(656))], 3, c(GOLD_D))
    b.light(oval=(510, Y(560), 34, 60), k=(1.25, 1.2, 1.1), blur=16)
    for k in (-1, 1): b.stroke([(CX + k * 20, Y(510)), (CX + k * 54, Y(560)), (CX + k * 46, Y(620))], 2, c(GOLD_D))
    b.fill([(468, Y(660)), (612, Y(660)), (614, Y(690)), (466, Y(690))], c(GOLD_D), smooth=False)                 # belt
    if not kneel:
        b.fill([(500, 690), (580, 690), (586, 1236), (494, 1236)], c((226, 214, 190)))                          # front panel
        b.stroke([(500, 692), (494, 1236)], 4, c(GOLD), taper=False); b.stroke([(580, 692), (586, 1236)], 4, c(GOLD), taper=False)
    for k in (-1, 1):
        b.oval(CX + k * 70, Y(492), 50, 34, c(GOLD))                                                            # pauldrons
        b.stroke([(CX + k * 30, Y(484)), (CX + k * 114, Y(500))], 2, c(GOLD_D))
        b.capsule((CX + k * 82, Y(520)), (CX + k * 96, Y(640)), 30, 26, c(IVORY))
        if kneel: b.capsule((CX + k * 96, Y(640)), (CX + k * 110, Y(780)), 26, 20, c(IVORY))                  # arms hanging
        else: b.capsule((CX + k * 96, Y(640)), (CX + k * 22, Y(722)), 26, 20, c(IVORY))
        if not kneel: b.capsule((CX + k * 74, Y(674)), (CX + k * 40, Y(712)), 15, 13, c(GOLD))
    b.shade([(360, Y(900)), (720, Y(900)), (720, 1250), (360, 1250)], k=(0.86, 0.84, 0.86), blur=60)


def sword(s):
    s.dot(CX, 676, 15, GOLD); s.dot(CX, 676, 6, RUBY)
    s.fill([(CX - 8, 690), (CX + 8, 690), (CX + 8, 770), (CX - 8, 770)], (92, 62, 40), smooth=False)
    for y in range(696, 768, 10): s.stroke([(CX - 8, y), (CX + 8, y + 6)], 1.6, (60, 40, 26), taper=False)
    s.fill([(CX - 80, 774), (CX - 92, 760), (CX - 70, 766), (CX + 70, 766), (CX + 92, 760), (CX + 80, 774), (CX + 20, 786), (CX - 20, 786)], GOLD, smooth=False)
    s.dot(CX, 776, 9, RUBY)
    s.fill([(CX - 15, 786), (CX + 15, 786), (CX + 13, 1170), (CX, 1236), (CX - 13, 1170)], STEEL, smooth=False)
    s.stroke([(CX, 800), (CX, 1150)], 5, (164, 176, 200), taper=False)


def flames(f, seed=0):
    for i in range(11):
        y = 1180 - i * 36
        for k in (-1, 1):
            e = CX + k * 14; hgt = 46 + 14 * ((i * 7 + (k > 0) + seed) % 3) + 8 * seed
            f.fill([(e, y + 14), (e + k * 22, y - 6), (e + k * 12, y - hgt * 0.6), (e + k * 20, y - hgt), (e + k * 2, y - hgt * 0.45)], (255, 132, 40))
            f.fill([(e, y + 6), (e + k * 12, y - 8), (e + k * 8, y - hgt * 0.55), (e + k * 1, y - hgt * 0.3)], (255, 214, 96))


def hands(hd):
    hd.oval(CX - 4, 712, 24, 18, SKINL); hd.oval(CX + 4, 748, 24, 18, SKINL)
    for y in (704, 712, 720): hd.stroke([(CX - 22, y), (CX + 14, y + 2)], 1.4, (190, 160, 130))
    for y in (740, 748, 756): hd.stroke([(CX - 14, y), (CX + 22, y + 2)], 1.4, (190, 160, 130))


def face(fc, dy=0, c=lambda x: x, bow=0):
    Y = lambda y: y + dy
    fc.oval(CX, Y(384), 44, 54, c(SKINL))
    fc.fill([(492, Y(372)), (494, Y(330)), (CX, Y(316)), (586, Y(330)), (588, Y(372)), (566, Y(344)), (CX, Y(336)), (514, Y(344))], c(HAIRL))
    fc.stroke([(498, Y(350)), (CX, Y(340)), (582, Y(350))], 3, c(GOLD)); fc.dot(CX, Y(341), 4, c(RUBY))
    for k in (-1, 1):
        ex = CX + k * 18
        fc.stroke([(ex - 10, Y(384 + bow)), (ex, Y(389 + bow)), (ex + 10, Y(384 + bow))], 2.4, (110, 84, 70))
        fc.stroke([(ex - 12, Y(370 + bow)), (ex + 10, Y(368 + bow))][::k], 2.2, c((170, 140, 100)))
    fc.stroke([(CX, Y(384 + bow)), (CX - 3, Y(408 + bow)), (CX + 3, Y(410 + bow))], 1.8, c((190, 158, 130)))
    fc.stroke([(CX - 9, Y(422 + bow)), (CX, Y(424 + bow)), (CX + 9, Y(422 + bow))], 2.2, c((170, 110, 100)))


def guardian_all(L):
    """the whole standing Guardian into one TL (for the small, far versions)"""
    wings(L); halo_hair(L); body(L); sword(L); flames(L); hands(L); face(L)


def gate_small(d, x=540, y=1262, s=1.0, open_=False, glowc=(20, 16, 18)):
    for k in (-1, 1): d.fill([(x + k * 70 * s - 14 * s, y), (x + k * 70 * s + 14 * s, y), (x + k * 70 * s + 14 * s, y - 112 * s), (x + k * 70 * s - 14 * s, y - 112 * s)], (20, 16, 18), smooth=False)
    d.stroke([(x - 84 * s, y - 110 * s), (x, y - 162 * s), (x + 84 * s, y - 110 * s)], 12 * s, (20, 16, 18), taper=False)
    if open_: d.fill([(x - 56 * s, y), (x - 56 * s, y - 104 * s), (x, y - 140 * s), (x + 56 * s, y - 104 * s), (x + 56 * s, y)], glowc)


def dunes(d, horizon=1280, far=(54, 42, 38), near=(40, 30, 28)):
    d.fill([(-20, 1960), (-20, horizon + 20), (300, horizon - 30), (700, horizon - 10), (1100, horizon - 50), (1100, 1960)], far)
    d.fill([(-20, 1960), (-20, horizon + 280), (420, horizon + 200), (1100, horizon + 320), (1100, 1960)], near)
    d.vgrad(horizon - 50, 1960, (1.25, 1.15, 1.0), (0.5, 0.45, 0.45))


def haru_back(p, hx, hy, s=1.0, shirt=(120, 92, 30)):
    """Haru from behind: hair to her shoulders, a few strands, the yellow top"""
    def X(x): return hx + x * s
    def Y(y): return hy + y * s
    p.fill([(X(-150), 1960), (X(-120), Y(90)), (X(120), Y(90)), (X(150), 1960)], shirt)
    p.oval(X(0), Y(0), 82 * s, 96 * s, (14, 12, 14))
    p.fill([(X(-84), Y(0)), (X(-100), Y(200)), (X(-70), Y(180)), (X(-50), Y(230)), (X(0), Y(196)), (X(50), Y(230)),
            (X(70), Y(180)), (X(100), Y(200)), (X(84), Y(0))], (14, 12, 14), smooth=False)
    for dx in (-50, -20, 20, 50): p.stroke([(X(dx * 0.6), Y(-60)), (X(dx), Y(190))], 2 * s, (70, 60, 56))


def walker(p, x, y, hh, rgb=(16, 14, 18), step=0):
    p.oval(x, y - hh, hh * 0.16, hh * 0.18, rgb)
    p.fill([(x - hh * 0.2, y), (x - hh * 0.14, y - hh * 0.82), (x + hh * 0.14, y - hh * 0.82), (x + hh * 0.2, y)], rgb)
    if step:
        for k in (-1, 1): p.capsule((x + k * hh * 0.06, y - hh * 0.1), (x + k * hh * 0.18 * step, y + hh * 0.08), hh * 0.05, hh * 0.04, rgb)


def runner(p, x, foot, h, ph):
    """a man running away from us, a dark cut-out; ph 0/1 swaps the stride"""
    k = h / 300; s = 1 if ph else -1
    def P(a, b): return (x + a * k, foot - b * k)
    p.oval(*P(0, 280), 20 * k, 24 * k, NIGHT)
    p.fill([P(-30, 250), P(30, 250), P(26, 150), P(-26, 150)], (30, 26, 34))
    p.capsule(P(-28, 240), P(-50 * s, 170), 9 * k, 8 * k, NIGHT); p.capsule(P(28, 240), P(50 * s, 180), 9 * k, 8 * k, NIGHT)
    p.capsule(P(-14, 150), P(-30 * s, 10), 12 * k, 9 * k, NIGHT); p.capsule(P(14, 150), P(34 * s, 50), 12 * k, 9 * k, NIGHT)


FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'


# ---------------------------------------------------------------- frame 0: him, the walkers, Haru from behind
@piece_set
def guard():
    cv = background((6, 8, 20), (34, 26, 30), 7)
    st = Layer(1); rng = R(3)
    for _ in range(140): st.dot(rng.uniform(0, 1080), rng.uniform(0, 1100), rng.uniform(1, 2.4), (200, 200, 220))
    from paper import put
    put(cv, st, cut=False, wash=0, pool=0)
    glow(cv, CX, 640, 560, (255, 214, 150), 0.42)
    pcs = {}
    for name, side in (('wingL', (-1,)), ('wingR', (1,))):
        w = Layer(2 + (side[0] > 0)); wings(w, side); pcs[name] = (w, dict(rim_rgb=(255, 236, 190), shadow=None, wash=0.03, pool=0.12))
    h = Layer(4); halo_hair(h); pcs['halo'] = (h, dict(shadow=None, cut=False, wash=0.02, pool=0))
    b = Layer(5); body(b); pcs['body'] = (b, dict(rim_rgb=(255, 240, 200), shadow=None, wash=0.04, pool=0.12))
    s = Layer(6); sword(s); pcs['sword'] = (s, dict(rim_rgb=(255, 230, 190), shadow=None, wash=0.02, pool=0.05))
    for i in range(2):
        f = Layer(7 + i); flames(f, i); pcs['flame%d' % i] = (f, dict(cut=False, wash=0, pool=0))
    hd = Layer(9); hands(hd); pcs['hands'] = (hd, dict(rim_rgb=(255, 236, 200), shadow=None, wash=0.02))
    fc = Layer(10); face(fc); pcs['face'] = (fc, dict(rim_rgb=(255, 236, 200), shadow=None, wash=0.02, pool=0.05))
    d = Layer(11); dunes(d); gate_small(d); pcs['dunes'] = (d, dict(rim_rgb=(90, 70, 60), wash=0.05))
    for i in range(2):                                              # the walkers, two strides
        p = Layer(12 + i)
        for x, y, hh in ((250, 1420, 70), (380, 1380, 54), (760, 1400, 62), (880, 1450, 80), (660, 1360, 44), (130, 1500, 96), (980, 1540, 104)):
            walker(p, x, y, hh, step=1 if (i + int(x)) % 2 else -1)
        pcs['walk%d' % i] = (p, dict(rim_rgb=(200, 170, 120), wash=0.04, shadow=None))
    p = Layer(14); haru_back(p, 540, 1640); pcs['haru'] = (p, dict(rim_rgb=(200, 170, 120), wash=0.04))
    return cv, pcs


# ---------------------------------------------------------------- n2: the file, the stamp
@piece_set
def file():
    cv = background((24, 20, 18), (12, 10, 10), 21)
    pcs = {}
    p = Layer(22)                                                   # the page
    p.fill([(150, 300), (950, 270), (980, 1660), (170, 1700)], (226, 220, 204), smooth=False)
    for i in range(16):
        y = 900 + i * 44
        if i % 5 != 4: p.stroke([(220, y + i * 0.6), (220 + R(23 + i).uniform(380, 640), y + i * 0.6 - 6)], 14 if i % 3 == 1 else 5, (30, 28, 30) if i % 3 == 1 else (120, 116, 110), taper=False)
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)

    def post_page(im, off):
        text_on(im, off, 560, 400, 'SCP-001', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 560, 500, 'THE GATE GUARDIAN', FONT_B, 46, (24, 22, 24), rot=1.6)
        text_on(im, off, 420, 600, 'Item #: SCP-001', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 450, 650, 'Location: Site-0', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 482, 700, 'Distance kept: 10 km', FONT_M, 30, (40, 36, 36), rot=1.6)
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post_page)
    ph = Layer(24)                                                  # the photo clipped to the page: him, far off
    ph.fill([(640, 560), (900, 548), (910, 860), (650, 872)], (240, 236, 226), smooth=False)
    ph.fill([(660, 576), (890, 566), (896, 820), (666, 830)], (20, 18, 26), smooth=False)
    guardian_all(TL(ph, 0.19, 778, 800))
    ph.light(oval=(778, 700, 90, 90), k=(1.6, 1.4, 1.1), blur=40)
    ph.fill([(666, 790), (896, 780), (896, 820), (666, 830)], (60, 46, 40), smooth=False)
    ph.stroke([(700, 540), (700, 600)], 6, (150, 150, 160), taper=False)
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = Image.new('RGBA', (1500, 420), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)   # the stamp, red ink, at 2x
    dd.rounded_rectangle((20, 20, 1480, 400), 30, outline=(196, 26, 30, 235), width=22)
    f1 = ImageFont.truetype(FONT_I, 120); f2 = ImageFont.truetype(FONT_I, 170)
    dd.text((750, 120), 'CONTAINMENT:', font=f1, fill=(196, 26, 30, 235), anchor='mm'); dd.text((750, 290), 'IMPOSSIBLE', font=f2, fill=(196, 26, 30, 235), anchor='mm')
    a = np.asarray(st).copy(); m = R(25).random(a.shape[:2]) < 0.12; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    st = Image.fromarray(a).rotate(12, Image.BICUBIC, expand=True)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1180 * SS - st.height // 2))
    return cv, pcs


# ---------------------------------------------------------------- n2: Site 0, watching from ten kilometres
@piece_set
def tower():
    cv = background((4, 6, 16), (20, 16, 22), 31)
    st = Layer(32); rng = R(33)
    for _ in range(160): st.dot(rng.uniform(0, 1080), rng.uniform(0, 1000), rng.uniform(1, 2.2), (190, 196, 220))
    from paper import put
    put(cv, st, cut=False, wash=0, pool=0)
    glow(cv, 780, 1000, 220, (255, 214, 150), 0.35)
    pcs = {}
    f = Layer(34); guardian_all(TL(f, 0.17, 780, 1046)); pcs['far'] = (f, dict(rim_rgb=(255, 230, 180), shadow=None, wash=0.02))
    d = Layer(35)
    d.fill([(-20, 1960), (-20, 1050), (400, 1030), (1100, 1060), (1100, 1960)], (26, 22, 24))
    d.fill([(-20, 1960), (-20, 1500), (500, 1420), (1100, 1560), (1100, 1960)], (16, 14, 16))
    d.vgrad(1030, 1960, (1.3, 1.2, 1.05), (0.5, 0.45, 0.45))
    pcs['land'] = (d, dict(rim_rgb=(70, 56, 50), wash=0.04))
    t = Layer(36)                                                   # the watchtower, close, on the left
    for a, b in (((60, 1960), (150, 760)), ((340, 1960), (250, 760)), ((60, 1960), (250, 1300)), ((340, 1960), (150, 1300)),
                 ((90, 1500), (310, 1500)), ((120, 1100), (280, 1100)), ((150, 1300), (250, 760)), ((250, 1300), (150, 760))):
        t.stroke([a, b], 14, (12, 12, 16), smooth=False, taper=False)
    t.fill([(110, 760), (290, 760), (300, 560), (100, 560)], (14, 14, 18), smooth=False)
    t.fill([(90, 560), (310, 560), (200, 490)], (14, 14, 18), smooth=False)
    t.fill([(130, 600), (270, 600), (270, 690), (130, 690)], (60, 56, 40), smooth=False)          # a lit window
    t.oval(200, 640, 22, 26, (10, 10, 12)); t.fill([(176, 690), (224, 690), (230, 660), (170, 660)], (10, 10, 12))  # a watcher
    t.fill([(300, 600), (370, 580), (380, 640), (304, 650)], (30, 30, 36), smooth=False)          # the searchlight
    t.oval(374, 610, 10, 30, (255, 240, 200))
    pcs['tower'] = (t, dict(rim_rgb=(60, 60, 70), shadow=None))
    return cv, pcs


# ---------------------------------------------------------------- n3: three old photos, the same light on the horizon
def old_photo(p, x0, y0, w, h, sky, ground, ink, era, seed):
    p.fill([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], (226, 216, 190), smooth=False)
    ix0, iy0, iw, ih = x0 + 30, y0 + 30, w - 60, h - 130
    p.fill([(ix0, iy0), (ix0 + iw, iy0), (ix0 + iw, iy0 + ih), (ix0, iy0 + ih)], sky, smooth=False)
    hz = iy0 + ih * 0.62
    p.fill([(ix0, hz), (ix0 + iw, hz - 10), (ix0 + iw, iy0 + ih), (ix0, iy0 + ih)], ground, smooth=False)
    gx = ix0 + iw * 0.66
    p.light(oval=(gx, hz - 40, 90, 70), k=(1.9, 1.8, 1.6), blur=40)
    L = TL(p, 0.075, gx, hz + 4); wings(L); halo_hair(L); body(L); sword(L); flames(L)
    if era == 0:                                                    # a rider and a camel
        p.oval(ix0 + iw * 0.22, hz + 40, 34, 22, ink); p.capsule((ix0 + iw * 0.22 - 26, hz + 50), (ix0 + iw * 0.22 - 26, hz + 110), 5, 4, ink)
        p.capsule((ix0 + iw * 0.22 + 26, hz + 50), (ix0 + iw * 0.22 + 26, hz + 110), 5, 4, ink)
        p.capsule((ix0 + iw * 0.22 + 30, hz + 30), (ix0 + iw * 0.22 + 60, hz - 10), 7, 6, ink); p.oval(ix0 + iw * 0.22, hz + 6, 9, 16, ink)
    elif era == 1:                                                  # soldiers in helmets, looking
        for j in range(3):
            x = ix0 + 60 + j * 70; p.oval(x, hz + 60, 22, 14, ink); p.fill([(x - 26, iy0 + ih), (x - 20, hz + 70), (x + 20, hz + 70), (x + 26, iy0 + ih)], ink)
    else:                                                           # a car and people beside it
        x = ix0 + 40; p.fill([(x, hz + 80), (x + 10, hz + 40), (x + 60, hz + 30), (x + 140, hz + 30), (x + 180, hz + 60), (x + 190, hz + 80)], ink)
        for j in range(2): walker(p, x + 230 + j * 40, hz + 90, 70, ink)
    p.vgrad(y0, y0 + h, (1.0, 1.0, 1.0), (0.85, 0.82, 0.78))


@piece_set
def photos():
    cv = background((22, 18, 16), (10, 9, 9), 41)
    pcs = {}
    for i, (sky, gr, ink, date) in enumerate((((176, 150, 110), (120, 94, 66), (60, 44, 30), '1887'),
                                               ((150, 150, 150), (96, 96, 96), (36, 36, 36), '1944'),
                                               ((120, 140, 150), (150, 120, 90), (40, 34, 36), '1979'))):
        p = Layer(42 + i); old_photo(p, 190, 600, 700, 760, sky, gr, ink, i, i)
        def post(im, off, date=date): text_on(im, off, 540, 1310, date, FONT_H, 54, (60, 50, 70))
        pcs['ph%d' % i] = (p, dict(rim_rgb=(200, 190, 170)), post)
    return cv, pcs


# ---------------------------------------------------------------- n4 / n8: his face, close
def big_face(fc, open_=False):
    L = TL(fc, 4.4, 540, 900, 540, 384)
    for k in (-1, 1):                                               # long golden locks from the temples to the shoulders, pointed tips
        L.fill([(CX + k * 30, 330), (CX + k * 50, 350), (CX + k * 54, 400), (CX + k * 60, 460), (CX + k * 70, 512), (CX + k * 58, 496),
                (CX + k * 52, 520), (CX + k * 44, 486), (CX + k * 38, 506), (CX + k * 34, 450), (CX + k * 40, 400), (CX + k * 38, 360)], (204, 170, 104))
        for dx in (38, 44, 50): L.stroke([(CX + k * dx * 0.95, 360), (CX + k * dx * 1.04, 420), (CX + k * (dx + 10), 500)], 0.8, (236, 206, 140))
    L.fill([(CX - 14, 420), (CX + 14, 420), (CX + 22, 480), (CX - 22, 480)], SKINL)                       # neck
    L.fill([(440, 520), (470, 476), (610, 476), (640, 520), (640, 560), (440, 560)], GOLD)                 # the collar of the armour
    L.stroke([(470, 486), (CX, 500), (610, 486)], 1.2, GOLD_D)
    face(L)
    L.fill([(492, 372), (494, 330), (CX, 316), (586, 330), (588, 372), (566, 344), (CX, 336), (514, 344)], (204, 170, 104))   # his hair, gold, parted
    L.stroke([(CX, 318), (CX + 2, 336)], 0.9, (150, 116, 60))
    for dx in (-36, -24, -12, 12, 24, 36): L.stroke([(CX + dx * 0.3, 320), (CX + dx, 344), (CX + dx * 1.2, 368)], 0.6, (236, 206, 140))
    L.stroke([(498, 350), (CX, 340), (582, 350)], 3, GOLD); L.dot(CX, 341, 4, RUBY)
    L.shade(oval=(570, 400, 30, 60), k=(0.82, 0.8, 0.86), blur=20)
    L.light(oval=(520, 370, 26, 30), k=(1.12, 1.1, 1.05), blur=14)
    if open_:                                                       # his eyes open: no pupils, only light
        for k in (-1, 1):
            ex = CX + k * 18
            L.oval(ex, 386, 13, 8, SKINL); L.oval(ex, 386, 10, 5.5, (255, 252, 236))
            L.stroke([(ex - 12, 380), (ex, 377), (ex + 12, 380)], 1.0, (110, 84, 70))


@piece_set
def gface():
    cv = background((20, 14, 10), (8, 6, 8), 51)
    glow(cv, 540, 760, 520, (255, 214, 150), 0.5)
    pcs = {}
    h = Layer(52)
    for r, wd in ((96, 6), (84, 2.5)):
        h.stroke([(540 + r * 4.4 * math.cos(a / 60 * 2 * math.pi), 760 + r * 4.4 * math.sin(a / 60 * 2 * math.pi)) for a in range(61)], wd * 4.4, GOLD, taper=False)
    pcs['halo'] = (h, dict(cut=False, wash=0.02, pool=0))
    for name, op in (('shut', False), ('open', True)):
        fc = Layer(53 + op); big_face(fc, op); pcs[name] = (fc, dict(rim_rgb=(255, 236, 200), shadow=None, wash=0.03, pool=0.1))
    return cv, pcs


# ---------------------------------------------------------------- n5 / n6: the marker, the runner, the sweep, the scorch
@piece_set
def line():
    cv = background((6, 8, 20), (40, 30, 30), 61)
    st = Layer(62); rng = R(63)
    for _ in range(120): st.dot(rng.uniform(0, 1080), rng.uniform(0, 800), rng.uniform(1, 2.2), (200, 200, 220))
    from paper import put
    put(cv, st, cut=False, wash=0, pool=0)
    glow(cv, 540, 640, 420, (255, 214, 150), 0.42)
    pcs = {}
    g = Layer(64); guardian_all(TL(g, 0.46, 540, 930)); pcs['guard'] = (g, dict(rim_rgb=(255, 236, 190), shadow=None, wash=0.03))
    d = Layer(65)
    d.fill([(-20, 1960), (-20, 940), (300, 920), (700, 930), (1100, 910), (1100, 1960)], (60, 46, 40))
    for i in range(9): y = 980 + i * i * 12; d.stroke([(-20, y), (400, y - 14), (1100, y + 8)], 2 + i * 0.6, (44, 34, 30))
    d.vgrad(910, 1960, (1.3, 1.18, 1.0), (0.45, 0.4, 0.4))
    pcs['ground'] = (d, dict(rim_rgb=(100, 80, 66), wash=0.05))
    m = Layer(66)                                                   # the 1 KM marker
    m.fill([(706, 1500), (724, 1500), (722, 1260), (708, 1260)], (60, 44, 32), smooth=False)
    m.fill([(640, 1180), (790, 1170), (792, 1270), (642, 1280)], (210, 196, 160), smooth=False)
    def post_m(im, off): text_on(im, off, 716, 1226, '1 KM', FONT_I, 62, (150, 20, 20), rot=2)
    pcs['marker'] = (m, dict(rim_rgb=(120, 100, 80)), post_m)
    for i in range(2):
        r = Layer(67 + i); runner(r, 540, 1900, 520, i); pcs['man%d' % i] = (r, dict(rim_rgb=(255, 200, 140), shadow=None))
    sw = Layer(69)                                                  # the sweep: a band of fire across the sand
    pts = [(-20, 1160), (200, 1100), (540, 1080), (880, 1100), (1100, 1160)]
    sw.fill(pts + [(1100, 1240), (880, 1170), (540, 1150), (200, 1170), (-20, 1240)], (255, 140, 40))
    sw.fill([(-20, 1180), (200, 1124), (540, 1106), (880, 1124), (1100, 1180), (1100, 1206), (880, 1146), (540, 1128), (200, 1146), (-20, 1206)], (255, 236, 160))
    pcs['sweep'] = (sw, dict(cut=False, wash=0, pool=0))
    sc_ = Layer(70)                                                 # the scorch where he was: a man-shape burnt into the sand
    sc_.fill([(560, 1150), (620, 1120), (720, 1130), (820, 1150), (830, 1190), (720, 1210), (600, 1200)], (14, 10, 10))
    for a, b in (((600, 1160), (520, 1120)), ((600, 1180), (510, 1210)), ((800, 1160), (880, 1130)), ((800, 1180), (890, 1200))):
        sc_.capsule(a, b, 12, 8, (14, 10, 10))
    sc_.oval(546, 1166, 28, 22, (14, 10, 10))
    for j in range(40): r = R(71 + j); sc_.dot(r.uniform(520, 880), r.uniform(1110, 1220), r.uniform(1.5, 4), (255, int(r.uniform(80, 180)), 30))
    pcs['scorch'] = (sc_, dict(cut=False, wash=0.02, pool=0.2))
    p = Layer(72); haru_back(p, 300, 1620, 1.1); pcs['haru'] = (p, dict(rim_rgb=(220, 180, 120), wash=0.04))
    return cv, pcs


# ---------------------------------------------------------------- n7: Haru's face in his light
@piece_set
def haru():
    cv = background((30, 22, 18), (10, 8, 10), 81)
    glow(cv, 540, 600, 600, (255, 200, 120), 0.4)
    pcs = {}
    b = Layer(82); haru_head(b, 540, 420, 2.0)
    b.light(oval=(540, 820, 260, 300), k=(1.35, 1.18, 0.95), blur=80)
    b.shade([(-20, 1500), (1100, 1500), (1100, 1960), (-20, 1960)], k=(0.6, 0.55, 0.55), blur=120)
    pcs['body'] = (b, dict(rim_rgb=(255, 210, 140)))
    for e in ('wide', 'shut', 'tears'):
        f = Layer(83 + len(pcs)); haru_face(f, 540, 420, e, 2.0); pcs['f_' + e] = (f, dict(cut=False, wash=0.03, pool=0))
    return cv, pcs


# ---------------------------------------------------------------- n9: her arm, the note, the tallies, the sand
@piece_set
def arm():
    cv = background((14, 16, 26), (8, 8, 12), 91)
    pcs = {}
    a = Layer(92)                                                   # her forearm across the frame, palm up, wrist to the right
    a.fill([(-20, 820), (300, 800), (700, 830), (960, 880), (1040, 930), (1060, 1040), (980, 1110), (700, 1150), (300, 1170), (-20, 1180)], SKIN)
    a.fill([(-20, 760), (180, 750), (210, 1230), (-20, 1240)], YEL)                              # her sleeve
    a.oval(1010, 990, 90, 110, SKIN)                                # her hand, fingers curled
    for j in range(4): a.capsule((1050, 920 + j * 46), (1100, 930 + j * 48), 22, 20, SKIN)
    a.capsule((960, 900), (1020, 860), 20, 18, SKIN)
    a.light(oval=(600, 950, 380, 120), k=(1.12, 1.1, 1.06), blur=60)
    a.shade([(-20, 1100), (1060, 1060), (1060, 1200), (-20, 1200)], k=(0.75, 0.72, 0.78), blur=40)
    pcs['arm'] = (a, dict(rim_rgb=(220, 190, 170)))
    ink = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); dd = ImageDraw.Draw(ink)
    f = ImageFont.truetype(FONT_H, 92)
    dd.text((560 * SS, 920 * SS), "Don't go back.", font=f, fill=(24, 30, 70, 225), anchor='mm')
    dd.text((560 * SS, 1030 * SS), 'This is the ninth time.', font=ImageFont.truetype(FONT_H, 74), fill=(24, 30, 70, 225), anchor='mm')
    for g, n in ((0, 5), (1, 3)):                                   # eight tallies: a gate of five, then three
        x0 = 300 + g * 300
        for j in range(min(n, 4)): dd.line(((x0 + j * 34) * SS, 1100 * SS, (x0 + j * 34 + 4) * SS, 1150 * SS), fill=(24, 30, 70, 225), width=10)
        if n == 5: dd.line(((x0 - 16) * SS, 1144 * SS, (x0 + 120) * SS, 1104 * SS), fill=(24, 30, 70, 225), width=10)
    ink = ink.rotate(-2.5, Image.BICUBIC, center=(1080, 2040))
    box = ink.getbbox(); ink = ink.crop(box); pcs['ink'] = ('img', ink, (box[0], box[1]))
    s = Layer(93)                                                   # sand grains (they fall in the anim)
    for j in range(260): r = R(94 + j); s.dot(r.uniform(80, 1000), r.uniform(0, 1900), r.uniform(1.5, 3.5), (200, 170, 120))
    pcs['sand'] = (s, dict(cut=False, wash=0, pool=0))
    return cv, pcs


# ---------------------------------------------------------------- n10: him on his knees, the sword snapped in the sand
@piece_set
def fallen():
    cv = background((6, 6, 14), (26, 20, 24), 101)
    st = Layer(102); rng = R(103)
    for _ in range(140): st.dot(rng.uniform(0, 1080), rng.uniform(0, 1000), rng.uniform(1, 2.2), (190, 190, 210))
    from paper import put
    put(cv, st, cut=False, wash=0, pool=0)
    glow(cv, 540, 1080, 260, (255, 236, 190), 0.55)                 # the gate behind him, open, lit
    pcs = {}
    gt = Layer(104); gate_small(gt, 540, 1100, 2.0, True, (255, 238, 190)); pcs['gate'] = (gt, dict(rim_rgb=(255, 230, 180), shadow=None))
    c = lambda x: dim(x, 0.7, 0.4)
    w = Layer(105)                                                  # the wings, torn, down in the sand
    for k in (-1, 1):
        wing(w, (CX + k * 40, 820), (CX + k * 470, 1180), k, 180, torn=True)
        wing(w, (CX + k * 40, 880), (CX + k * 360, 1260), k, 140, torn=True)
    pcs['wings'] = (w, dict(rim_rgb=(160, 140, 110), shadow=None, wash=0.05))
    b = Layer(106); body(b, dy=320, robe_bottom=1280, kneel=True, c=c)
    for r0, wd in ((96, 5),):                                       # the halo, cracked: only pieces of it
        for a0, a1 in ((0.1, 0.9), (1.5, 2.4), (3.4, 4.0), (4.8, 5.6)):
            b.stroke([(CX + r0 * math.cos(a), 672 + 40 + r0 * math.sin(a)) for a in np.linspace(a0, a1, 8)], wd, dim(GOLD, 0.6, 0.3), taper=False)
    b.fill([(486, 680), (594, 680), (604, 790), (588, 800), (570, 760), (510, 760), (492, 800), (476, 790)], dim((200, 168, 104), 0.6, 0.4), smooth=False)
    face(b, dy=360, c=c, bow=6)
    b.shade(oval=(CX, 760, 60, 70), k=(0.6, 0.58, 0.64), blur=30)
    pcs['body'] = (b, dict(rim_rgb=(170, 150, 120), shadow=None, wash=0.05))
    s = Layer(107)                                                  # the sword, snapped: the blade stuck in the sand, the hilt beside
    s.fill([(780, 1330), (806, 1326), (840, 1060), (826, 1040), (812, 1070)], dim(STEEL, 0.6, 0.3), smooth=False)
    s.fill([(300, 1360), (380, 1320), (392, 1336), (310, 1378)], dim(GOLD, 0.6, 0.3), smooth=False)
    s.fill([(330, 1346), (300, 1296), (316, 1290), (346, 1340)], (60, 40, 30), smooth=False)
    for j in range(16): r = R(108 + j); s.dot(r.uniform(790, 830), r.uniform(1080, 1320), r.uniform(1.5, 3), (255, 120, 40))
    pcs['sword'] = (s, dict(rim_rgb=(150, 140, 130), shadow=None))
    d = Layer(109); dunes(d, 1300, (46, 36, 34), (32, 24, 24)); pcs['dunes'] = (d, dict(rim_rgb=(80, 64, 56), wash=0.05))
    p = Layer(110); haru_back(p, 300, 1680, 0.9); pcs['haru'] = (p, dict(rim_rgb=(220, 200, 160), wash=0.04))
    return cv, pcs


# ---------------------------------------------------------------- n11: the gate, open; the garden; something between the trees
@piece_set
def gate():
    cv = background((20, 30, 20), (10, 14, 10), 111)
    pcs = {}
    g = Layer(112)                                                  # the garden inside: grass, light, the apple tree
    g.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (190, 210, 160), smooth=False)
    g.vgrad(0, 1960, (1.35, 1.3, 1.1), (0.55, 0.62, 0.45))
    g.fill([(-20, 1100), (300, 1060), (700, 1080), (1100, 1040), (1100, 1960), (-20, 1960)], (70, 110, 60))
    for i in range(5):                                              # far trees
        x = 120 + i * 220; g.capsule((x, 1100), (x + 6, 880), 12, 8, (60, 70, 50)); g.oval(x, 840, 110, 90, (90, 130, 80))
    g.capsule((560, 1500), (550, 1000), 40, 26, (70, 50, 36))       # the apple tree
    for a, b in (((552, 1080), (420, 900)), ((556, 1040), (700, 880)), ((552, 1100), (640, 980))): g.capsule(a, b, 16, 8, (70, 50, 36))
    g.oval(560, 860, 300, 220, (60, 120, 60)); g.oval(430, 940, 160, 120, (70, 130, 64)); g.oval(690, 930, 170, 130, (66, 126, 60))
    for j in range(22): r = R(113 + j); g.dot(r.uniform(340, 780), r.uniform(720, 1040), r.uniform(10, 15), (200, 30, 30))
    g.light(oval=(560, 700, 500, 400), k=(1.3, 1.3, 1.15), blur=120)
    pcs['garden'] = (g, dict(cut=False, wash=0.04, pool=0))
    sh = Layer(114)                                                 # shapes of light between the trees, tall, riding
    for x, y, hh in ((260, 1200, 300), (820, 1180, 280), (540, 1300, 360)):
        sh.oval(x, y - hh * 0.95, hh * 0.08, hh * 0.1, (255, 252, 240))
        sh.fill([(x - hh * 0.12, y - hh * 0.5), (x - hh * 0.08, y - hh * 0.85), (x + hh * 0.08, y - hh * 0.85), (x + hh * 0.12, y - hh * 0.5)], (255, 252, 240))
        sh.fill([(x - hh * 0.34, y - hh * 0.2), (x - hh * 0.3, y - hh * 0.5), (x + hh * 0.36, y - hh * 0.52), (x + hh * 0.44, y - hh * 0.66), (x + hh * 0.5, y - hh * 0.5), (x + hh * 0.36, y - hh * 0.2)], (255, 252, 240))
        for k in (-0.28, -0.16, 0.2, 0.32): sh.capsule((x + k * hh, y - hh * 0.24), (x + k * hh * 1.1, y), hh * 0.03, hh * 0.025, (255, 252, 240))
    pcs['shapes'] = (sh, dict(rim_rgb=(255, 240, 200), shadow=None, wash=0, pool=0.3))
    a = Layer(115)                                                  # the stone arch round it all, the doors thrown open
    a.fill([(-20, -20), (1100, -20), (1100, 720), (920, 720), (840, 470), (680, 340), (540, 310), (400, 340), (240, 470), (160, 720), (-20, 720)], (40, 34, 34), smooth=False)
    for x0, x1 in ((-20, 160), (920, 1100)): a.fill([(x0, 700), (x1, 700), (x1, 1960), (x0, 1960)], (40, 34, 34), smooth=False)
    for k in (-1, 1):                                               # the doors, thrown open towards us
        x = 540 + k * 380; a.fill([(x, 1960), (x, 720), (x + k * 110, 600), (x + k * 110, 1960)], (30, 24, 22), smooth=False)
        for y in range(760, 1900, 120): a.stroke([(x + k * 8, y), (x + k * 102, y - 30)], 4, (20, 16, 14), taper=False)
    for i in range(9): a.stroke([(160 + i * 95, 296 + abs(4 - i) * 40), (160 + i * 95, 296 + abs(4 - i) * 40 - 60)], 3, (26, 22, 22), taper=False)
    a.shade([(-20, 1500), (1100, 1500), (1100, 1960), (-20, 1960)], k=(0.5, 0.5, 0.55), blur=100)
    pcs['arch'] = (a, dict(rim_rgb=(220, 230, 190), shadow=None, wash=0.06))
    return cv, pcs


# ---------------------------------------------------------------- n12: the shapes of light round her; one reaches for her face
@piece_set
def riders():
    cv = background((255, 236, 190), (120, 100, 70), 121)
    glow(cv, 540, 700, 700, (255, 255, 240), 0.6)
    pcs = {}
    r = Layer(122)
    for x, y, hh in ((170, 1250, 700), (900, 1220, 760), (540, 1100, 520)):
        r.oval(x, y - hh * 0.95, hh * 0.07, hh * 0.09, (255, 254, 246))
        r.fill([(x - hh * 0.12, y - hh * 0.45), (x - hh * 0.08, y - hh * 0.86), (x + hh * 0.08, y - hh * 0.86), (x + hh * 0.12, y - hh * 0.45)], (255, 254, 246))
        r.fill([(x - hh * 0.36, y - hh * 0.16), (x - hh * 0.3, y - hh * 0.48), (x + hh * 0.36, y - hh * 0.5), (x + hh * 0.46, y - hh * 0.66), (x + hh * 0.52, y - hh * 0.48), (x + hh * 0.36, y - hh * 0.16)], (255, 254, 246))
    pcs['riders'] = (r, dict(rim_rgb=(255, 220, 150), shadow=None, wash=0, pool=0.4))
    b = Layer(123); haru_head(b, 540, 470, 2.0)
    b.shade([(-20, 0), (1100, 0), (1100, 1960), (-20, 1960)], k=(0.42, 0.4, 0.44), blur=40)       # back-lit: her front in shadow
    pcs['body'] = (b, dict(rim_rgb=(255, 246, 220), rim=4.0))
    f = Layer(124); haru_face(f, 540, 470, 'wide', 2.0)
    f.shade([(-20, 0), (1100, 0), (1100, 1960), (-20, 1960)], k=(0.5, 0.48, 0.5), blur=10)
    pcs['face'] = (f, dict(cut=False, wash=0.02, pool=0))
    h = Layer(125)                                                  # the hand of light reaching in from the right
    h.capsule((1200, 700), (860, 820), 60, 40, (255, 254, 246))
    h.oval(820, 836, 54, 44, (255, 254, 246))
    for j, (ex, ey) in enumerate(((700, 760), (690, 810), (700, 860), (730, 900))): h.capsule((800, 820 + j * 10 - 14), (ex, ey), 12, 8, (255, 254, 246))
    pcs['reach'] = (h, dict(rim_rgb=(255, 220, 150), shadow=None, wash=0, pool=0.3))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
