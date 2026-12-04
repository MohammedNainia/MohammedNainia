"""Cut-out pieces for "Never Let Your Light Go Out" (after SCP-004 "The 12 Rusty Keys and the Door", by deusprogrammer), 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The door and its keys are the star: grey weathered planks, iron straps with rivets, rust running down, flaking red paint, a lock plate
worn bright at the keyhole; twelve rusted skeleton keys with pencil tags (7: a green dot, 12: a red cross). Haru is the jointed
puppet from ../../rig. Sets: file, door, keyring, lock, handset, chair, dark, skin, inside."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from paper import Layer, sprite, background, R, INK, SS
import puppet
from puppet import Haru, hand, card, SKIN, GLOVE

ROOT = os.path.join(HERE, 'out', 'sprites')
FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'; FONT_T = 'C:/Windows/Fonts/cour.ttf'
CONC = (58, 58, 60); CONC_D = (34, 34, 38); HAZ = (196, 160, 40); OLIVE = (84, 92, 60); STEEL = (96, 100, 106); STEEL_D = (60, 62, 68)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')); pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = card(v[0], **v[1]) if v[1].get('cut', True) else sprite(v[0], **v[1])
            if len(v) > 2: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = list(off)
        if not k.startswith('x_'): sheet.alpha_composite(im, tuple(int(o) for o in off))
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def text_on(im, off, x, y, s, font, size, fill, rot=0, stroke=0, sfill=None):
    f = ImageFont.truetype(font, int(size * SS))
    t = Image.new('RGBA', (int(size * SS * (len(s) + 2)), int(size * SS * 2.4)), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sfill)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    im.alpha_composite(t, (int(x * SS - off[0] - t.width / 2), int(y * SS - off[1] - t.height / 2)))


def mix(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))


class TL:
    """a Layer seen through a move and a scale: design coordinates -> canvas"""
    def __init__(s, lay, sc=1.0, ox=540, oy=960, ax=540, ay=960): s.l, s.s, s.ox, s.oy, s.ax, s.ay = lay, sc, ox, oy, ax, ay
    def p(s, x, y): return (s.ox + (x - s.ax) * s.s, s.oy + (y - s.ay) * s.s)
    def P(s, pts): return [s.p(*q) for q in pts]
    def fill(s, pts, rgb, smooth=True): s.l.fill(s.P(pts), rgb, smooth)
    def oval(s, cx, cy, rx, ry, rgb): x, y = s.p(cx, cy); s.l.oval(x, y, rx * s.s, ry * s.s, rgb)
    def capsule(s, a, b, r0, r1, rgb): s.l.capsule(s.p(*a), s.p(*b), r0 * s.s, r1 * s.s, rgb)
    def stroke(s, pts, w=3.0, rgb=INK, smooth=True, taper=True): s.l.stroke(s.P(pts), max(0.7, w * s.s), rgb, smooth, taper)
    def dot(s, x, y, r, rgb=INK): x, y = s.p(x, y); s.l.dot(x, y, max(0.7, r * s.s), rgb)
    def _o(s, oval): x, y = s.p(oval[0], oval[1]); return (x, y, oval[2] * s.s, oval[3] * s.s)
    def shade(s, pts=None, k=(0.6, 0.6, 0.72), blur=20, oval=None):
        s.l.shade(s.P(pts) if pts else None, k, max(1, blur * s.s), s._o(oval) if oval else None)
    def light(s, pts=None, k=(1.16, 1.12, 1.06), blur=24, oval=None):
        s.l.light(s.P(pts) if pts else None, k, max(1, blur * s.s), s._o(oval) if oval else None)


def rig_img(lay_fn=None, **pose):
    """Haru, rendered card by card onto a transparent 2x sheet: ('img', image, offset)"""
    cv = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); Haru(**pose).render(cv)
    if lay_fn: lay_fn(cv)
    box = cv.getbbox(); return ('img', cv.crop(box), (box[0], box[1]))


PLANK = (118, 112, 100); PLANK_D = (78, 74, 66); IRONK = (36, 34, 34); RUSTK = (128, 64, 30); PAINT = (92, 52, 44)
BRICK = (106, 56, 42); BRICK_D = (70, 36, 28); GRASS = (70, 82, 46); ORANGE = (214, 104, 30); SKIN_G = (88, 112, 70)
from puppet import limb
import puppet as PUP


# ================================================================ the door: grey planks, iron straps, rust, flaking paint, a worn lock
def door_art(d, cx=540, top=520, w=520, h=1000, dark=False):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, top, top + h; r = R(401)
    base = mix(PLANK, (20, 20, 22), 0.75) if dark else PLANK
    d.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], base, smooth=False)
    pw = w / 6
    for k in range(6):                                                                         # six planks, grain, knots
        px = x0 + k * pw
        d.stroke([(px, y0), (px, y1)], 4, mix(PLANK_D, (10, 10, 10), 0.6 if dark else 0), smooth=False, taper=False)
        for g in range(5):
            gx = px + r.uniform(10, pw - 10); d.stroke([(gx, y0 + r.uniform(0, 60)), (gx + r.uniform(-8, 8), y0 + h * r.uniform(0.4, 1))], 1.2, mix(base, (0, 0, 0), 0.35), taper=False)
        if r.random() < 0.7: d.oval(px + r.uniform(20, pw - 20), y0 + r.uniform(100, h - 100), 9, 14, mix(base, (0, 0, 0), 0.4))
    if not dark:
        for k in range(9):                                                                     # flaking dark red paint
            px, py = x0 + r.uniform(20, w - 80), y0 + r.uniform(40, h - 80); s = r.uniform(14, 34)
            d.fill([(px, py), (px + s, py + r.uniform(-10, 10)), (px + s * 0.8, py + s * 0.6), (px + s * 0.2, py + s * 0.7)], PAINT)
        d.light([(x0, y0), (x0 + w * 0.4, y0), (x0 + w * 0.3, y1), (x0, y1)], k=(1.12, 1.1, 1.06), blur=40)
        d.shade([(x0, y1 - 160), (x1, y1 - 160), (x1, y1), (x0, y1)], k=(0.7, 0.68, 0.66), blur=40)
    for sy in (y0 + h * 0.18, y0 + h * 0.78):                                                  # iron straps with rivets, rust running down
        d.fill([(x0 - 6, sy - 22), (x1 - 40, sy - 22), (x1 - 10, sy), (x1 - 40, sy + 22), (x0 - 6, sy + 22)], IRONK, smooth=False)
        for k in range(8): d.dot(x0 + 30 + k * (w - 90) / 7, sy, 7, (90, 86, 82))
        if not dark:
            for k in range(6):
                rx = x0 + r.uniform(20, w - 60); d.stroke([(rx, sy + 22), (rx + r.uniform(-3, 3), sy + r.uniform(60, 180))], r.uniform(4, 9), mix(RUSTK, PLANK, 0.3))
    lx, ly = x1 - 90, y0 + h * 0.5                                                              # the lock plate and its keyhole
    d.fill([(lx - 50, ly - 90), (lx + 50, ly - 90), (lx + 50, ly + 90), (lx - 50, ly + 90)], IRONK, smooth=False)
    for k in (-1, 1):
        for j in (-1, 1): d.dot(lx + k * 34, ly + j * 70, 6, (90, 86, 82))
    d.oval(lx, ly - 10, 14, 14, (8, 6, 6)); d.fill([(lx - 7, ly - 6), (lx + 7, ly - 6), (lx + 11, ly + 34), (lx - 11, ly + 34)], (8, 6, 6), smooth=False)
    d.stroke([(lx - 20, ly - 24), (lx - 14, ly - 30), (lx + 14, ly - 30), (lx + 20, ly - 24)], 3, (170, 160, 140), taper=False)   # worn bright
    d.oval(lx - 26, ly + 130, 18, 18, IRONK); d.stroke([(lx - 26, ly + 130), (lx - 60, ly + 140)], 8, IRONK)                         # the pull ring


def key_art(d, x, y, ang=0.0, s=1.0, tag=None, rust=True):
    """one long rusted skeleton key: bow, shank, bit; a paper tag on a string (tag: number, 'green' or 'red' mark)"""
    c, sn = math.cos(ang), math.sin(ang); P = lambda u, v: (x + (u * c - v * sn) * s, y + (u * sn + v * c) * s)
    col = (110, 70, 40) if rust else (90, 88, 86)
    d.oval(*P(0, 0), 34 * s, 30 * s, col); d.oval(*P(0, 0), 16 * s, 13 * s, (12, 10, 10))           # the bow
    d.stroke([P(30, 0), P(190, 0)], 13 * s, col, taper=False)
    d.fill([P(150, 6), P(186, 6), P(186, 40), P(172, 40), P(172, 26), P(160, 26), P(160, 40), P(150, 40)], col, smooth=False)   # the bit
    r = R(int(x + y))
    for k in range(6): d.dot(*P(r.uniform(-20, 180), r.uniform(-8, 8)), r.uniform(2, 4) * s, (150, 80, 36))   # rust pits
    if tag:
        d.stroke([P(-20, 20), P(-60, 80), P(-50, 120)], 1.6 * s, (200, 190, 170))
        d.fill([P(-90, 110), P(-10, 110), P(-10, 170), P(-90, 170)], (226, 216, 190), smooth=False)
        if tag[1] == 'green': d.oval(*P(-70, 140), 10 * s, 10 * s, (40, 150, 60))
        if tag[1] == 'red': d.stroke([P(-78, 126), P(-62, 154)], 4 * s, (190, 20, 20), taper=False); d.stroke([P(-62, 126), P(-78, 154)], 4 * s, (190, 20, 20), taper=False)
    return P(-50, 140)


@piece_set
def file():
    cv = background((24, 20, 18), (12, 10, 10), 21)
    pcs = {}
    p = Layer(22)
    p.fill([(150, 300), (950, 270), (980, 1660), (170, 1700)], (226, 220, 204), smooth=False)
    for i in range(16):
        y = 900 + i * 44
        if i % 5 != 4: p.stroke([(220, y + i * 0.6), (220 + R(23 + i).uniform(380, 640), y + i * 0.6 - 6)], 14 if i % 3 == 1 else 5, (30, 28, 30) if i % 3 == 1 else (120, 116, 110), taper=False)
    p.stroke([(180, 340), (930, 316)], 2, (180, 60, 60), taper=False)
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)

    def post(im, off):
        text_on(im, off, 470, 400, 'SCP-004', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 470, 490, 'THE 12 RUSTY KEYS', FONT_B, 40, (24, 22, 24), rot=1.6)
        text_on(im, off, 470, 540, 'AND THE DOOR', FONT_B, 40, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 620, 'Item #: SCP-004', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 386, 670, 'Object Class: Euclid', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 720, 'Location: Site-62', FONT_M, 30, (40, 36, 36), rot=1.6)
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    ph = Layer(24)
    ph.fill([(620, 540), (920, 528), (930, 900), (630, 912)], (240, 236, 226), smooth=False)
    ph.fill([(640, 556), (910, 546), (916, 860), (646, 870)], BRICK_D, smooth=False)
    T = TL(ph, 0.3, 778, 720, 540, 1020); door_art(T)
    ph.shade([(640, 556), (910, 546), (916, 860), (646, 870)], k=(0.86, 0.8, 0.7), blur=8)
    ph.stroke([(690, 520), (690, 590)], 6, (150, 150, 160), taper=False); ph.stroke([(710, 520), (710, 580)], 4, (150, 150, 160), taper=False)
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = Image.new('RGBA', (1300, 420), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((20, 20, 1280, 400), 30, outline=(196, 26, 30, 235), width=22)
    dd.text((650, 210), 'KEY 7 ONLY', font=ImageFont.truetype(FONT_I, 190), fill=(196, 26, 30, 235), anchor='mm')
    a = np.asarray(st).copy(); m = R(25).random(a.shape[:2]) < 0.12; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    st = Image.fromarray(a).rotate(10, Image.BICUBIC, expand=True)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1220 * SS - st.height // 2))
    return cv, pcs


@piece_set
def door():
    """outside: the brick factory wall, broken windows, the stencil; the barn door; the black behind it; the lockbox and keys"""
    cv = background((40, 40, 46), (16, 16, 18), 31)
    pcs = {}
    w = Layer(32)
    w.fill([(-20, -20), (1100, -20), (1100, 1560), (-20, 1560)], BRICK, smooth=False)
    for row in range(40):
        y = row * 40; w.stroke([(-20, y), (1100, y)], 3, BRICK_D, smooth=False, taper=False)
        for k in range(12): x = k * 100 + (50 if row % 2 else 0); w.stroke([(x, y), (x, y + 40)], 3, BRICK_D, smooth=False, taper=False)
    for wx in (100, 760):                                                                      # broken windows
        w.fill([(wx, 140), (wx + 220, 140), (wx + 220, 380), (wx, 380)], (14, 14, 18), smooth=False)
        w.fill([(wx + 20, 160), (wx + 110, 160), (wx + 60, 260)], (60, 70, 80), smooth=False); w.fill([(wx + 120, 360), (wx + 200, 300), (wx + 200, 360)], (60, 70, 80), smooth=False)
        for k in range(3): w.stroke([(wx + k * 110, 140), (wx + k * 110, 380)], 6, (40, 36, 34), taper=False)
    w.fill([(-20, 1540), (1100, 1540), (1100, 1960), (-20, 1960)], (62, 58, 52), smooth=False)        # gravel
    r = R(33)
    for j in range(300): w.dot(r.uniform(0, 1080), r.uniform(1550, 1950), r.uniform(1, 4), (90, 84, 74) if j % 2 else (40, 38, 34))
    for j in range(30): x = r.uniform(0, 1080); w.stroke([(x, 1560), (x + r.uniform(-10, 10), 1500)], 2, GRASS)   # weeds at the wall
    w.vgrad(0, 1960, (0.85, 0.86, 0.92), (1.0, 1.0, 1.0))
    pcs['wall'] = (w, dict(cut=False), lambda im, off: text_on(im, off, 540, 450, 'SITE 62  KEEP OUT', FONT_I, 56, (230, 220, 200, 170)))
    gp = Layer(36); gp.fill([(272, 512), (808, 512), (808, 1536), (272, 1536)], (4, 4, 6), smooth=False); pcs['gap'] = (gp, dict(cut=False, wash=0, pool=0))   # the black behind the door
    d = Layer(34); door_art(d); pcs['door'] = (d, dict(rim_rgb=(150, 140, 120)))
    b = Layer(35)                                                                              # the iron lockbox and its keys
    b.fill([(700, 1700), (960, 1690), (970, 1840), (700, 1850)], (50, 48, 46), smooth=False)
    b.fill([(700, 1700), (960, 1690), (940, 1600), (690, 1610)], (66, 62, 58), smooth=False)           # lid, open
    b.stroke([(820, 1700), (820, 1740)], 6, (120, 60, 30), taper=False)                                 # broken hasp
    for k in range(12): key_art(b, 730 + k * 18, 1720 + (k % 3) * 8, ang=-0.2 + k * 0.03, s=0.6, rust=True)
    b.oval(800, 1730, 40, 26, (90, 88, 86)); b.oval(800, 1730, 32, 18, (50, 48, 46))
    pcs['box'] = (b, dict(rim_rgb=(100, 96, 90)))
    return cv, pcs


@piece_set
def keyring():
    """ECU: the twelve keys fanned on their ring, tags numbered in pencil"""
    cv = background((30, 24, 20), (12, 10, 8), 41)
    pcs = {}
    k = Layer(42); tags = []
    for i in range(12):
        a = math.radians(20 + i * 13); x, y = 540 + math.cos(a) * 90, 700 + math.sin(a) * 90
        t = key_art(k, x, y, ang=a, s=1.05, tag=(i + 1, 'green' if i == 6 else ('red' if i == 11 else None)))
        tags.append((i + 1, t))
    k.oval(540, 700, 100, 100, (90, 88, 86)); k.oval(540, 700, 86, 86, (30, 24, 20))
    pcs['keys'] = (k, dict(rim_rgb=(140, 120, 100)), lambda im, off: [text_on(im, off, x, y, str(n), FONT_H, 26, (60, 60, 60)) for n, (x, y) in tags])
    return cv, pcs


@piece_set
def lock():
    """ECU: the lock plate; key 7 turning in it; key 12 (red cross) for the end"""
    cv = background((40, 36, 30), (20, 18, 14), 51)
    pcs = {}
    p = Layer(52); T = TL(p, 3.0, 540, 960, 710, 1010); door_art(T); pcs['plate'] = (p, dict(cut=False))
    k7 = Layer(53); key_art(k7, 540, 930, ang=math.pi / 2 + math.pi, s=2.4, tag=(7, 'green')); pcs['key7'] = (k7, dict(rim_rgb=(150, 120, 90)))
    k12 = Layer(54); key_art(k12, 540, 930, ang=math.pi / 2 + math.pi, s=2.4, tag=(12, 'red')); pcs['key12'] = (k12, dict(rim_rgb=(150, 120, 90)))
    return cv, pcs


@piece_set
def handset():
    """a field: tall grass, a fence post, the road sign far behind: 8 km; a pale hand in the grass"""
    cv = background((70, 76, 90), (40, 44, 34), 61)
    pcs = {}
    f = Layer(62)
    f.fill([(-20, 900), (1100, 860), (1100, 1960), (-20, 1960)], (58, 66, 40), smooth=False)
    f.fill([(-20, 700), (300, 640), (700, 690), (1100, 620), (1100, 900), (-20, 920)], (40, 46, 40))     # far treeline
    f.stroke([(820, 980), (820, 760)], 8, (60, 60, 60), taper=False); f.fill([(740, 700), (900, 700), (900, 770), (740, 770)], (230, 230, 220), smooth=False)   # the sign
    f.stroke([(180, 1400), (176, 980)], 30, (70, 56, 40), taper=False); f.stroke([(-20, 1080), (1100, 1040)], 3, (110, 110, 110), taper=False)   # fence
    r = R(63)
    for j in range(500): x = r.uniform(-20, 1100); y = r.uniform(930, 1960); f.stroke([(x, y), (x + r.uniform(-14, 14), y - r.uniform(30, 90))], 2.2, mix(GRASS, (150, 150, 90), r.uniform(0, 0.4)))
    f.vgrad(860, 1960, (0.8, 0.82, 0.88), (1.0, 1.0, 1.0))
    pcs['field'] = (f, dict(cut=False), lambda im, off: text_on(im, off, 820, 736, '8 km', FONT_B, 40, (20, 20, 20)))
    h = Layer(64); hand(h, (470, 1480), -100, 'limp', 3.0, (214, 196, 184), side=1, view='palm')
    limb(h, (380, 1500), (470, 1482), 40, 40, (214, 196, 184), cap0=False); h.fill([(340, 1460), (390, 1460), (392, 1540), (342, 1540)], (130, 40, 40), smooth=False)
    pcs['hand'] = (h, dict(rim_rgb=(200, 190, 180)))
    g = Layer(65)                                                                              # grass in front of the hand
    for j in range(120): x = r.uniform(250, 800); y = r.uniform(1500, 1700); g.stroke([(x, y), (x + r.uniform(-14, 14), y - r.uniform(40, 120))], 2.6, mix(GRASS, (120, 130, 70), r.uniform(0, 0.5)))
    pcs['grass'] = (g, dict(cut=False, wash=0, pool=0))
    return cv, pcs


def chair_back(d):
    d.fill([(330, 760), (750, 760), (760, 1600), (320, 1600)], (60, 46, 34), smooth=False)
    for k in range(4): d.stroke([(340, 800 + k * 200), (740, 800 + k * 200)], 3, (40, 30, 22), taper=False)
    d.fill([(290, 1300), (790, 1300), (800, 1360), (280, 1360)], (70, 54, 40), smooth=False)          # the arm rail


def straps(d, y0=1080, y1=1200):
    for y in (y0, y1):
        d.fill([(300, y), (780, y), (780, y + 46), (300, y + 46)], (54, 36, 24), smooth=False)
        d.fill([(520, y - 6), (580, y - 6), (580, y + 52), (520, y + 52)], (150, 146, 140), smooth=False); d.fill([(532, y + 6), (568, y + 6), (568, y + 40), (532, y + 40)], (54, 36, 24), smooth=False)


@piece_set
def chair():
    """the interrogation room: a wooden chair with straps; the key-12 man in it, hands over his eyes; and later Haru in it"""
    cv = background((44, 46, 50), (18, 18, 20), 71)
    pcs = {}
    w = Layer(72); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (54, 56, 60), smooth=False)
    w.fill([(-20, 1620), (1100, 1620), (1100, 1960), (-20, 1960)], (40, 40, 42), smooth=False)
    for k in range(6): w.stroke([(-20, 240 + k * 230), (1100, 240 + k * 230)], 2, (44, 46, 50), taper=False)
    w.light(oval=(540, 200, 300, 200), k=(1.4, 1.38, 1.3), blur=120)                                    # a bare bulb above
    pcs['wall'] = (w, dict(cut=False))
    c = Layer(73); chair_back(c); pcs['chair'] = (c, dict(rim_rgb=(100, 80, 60)))
    m = Layer(74)                                                                              # the D-class man: orange jumpsuit, hands over his eyes
    m.fill([(380, 1600), (380, 1060), (440, 980), (640, 980), (700, 1060), (700, 1600)], ORANGE)
    m.stroke([(540, 990), (540, 1600)], 3, (150, 70, 20)); m.fill([(400, 1100), (480, 1100), (480, 1160), (400, 1160)], (240, 230, 210), smooth=False)
    m.fill([(500, 940), (580, 940), (576, 1000), (504, 1000)], (196, 150, 120), smooth=False)          # neck
    m.oval(540, 840, 96, 120, (196, 150, 120)); m.fill([(450, 790), (470, 730), (540, 716), (610, 730), (630, 790), (600, 760), (480, 760)], (40, 34, 30))   # buzzed hair
    m.oval(540, 924, 30, 14, (60, 20, 20))                                                       # mouth open, screaming
    for sd in (-1, 1):
        sh = (540 + sd * 140, 1010); el = (540 + sd * 250, 900); wr = (540 + sd * 70, 820)
        limb(m, sh, el, 46, 40, ORANGE); limb(m, el, wr, 40, 30, ORANGE)
        hand(m, wr, math.degrees(math.atan2(-(wr[0] - el[0]), (wr[1] - el[1]))) * -1, 'claw', 1.5, (196, 150, 120), side=sd, view='back')
    pcs['man'] = (m, dict(rim_rgb=(220, 160, 110)), lambda im, off: text_on(im, off, 440, 1130, 'D-9341', FONT_M, 18, (40, 40, 40)))
    s = Layer(75); straps(s); pcs['straps'] = (s, dict(rim_rgb=(90, 70, 50)))

    def torn(cv2):                                                                            # Haru afterwards: torn sleeve, badge hanging off
        d = ImageDraw.Draw(cv2)
        d.polygon([(700, 2100), (760, 2160), (720, 2220), (780, 2280)], fill=(40, 30, 30, 255))
    J = Haru(540, 1000, 0.8).joints()
    pcs['haru'] = rig_img(torn, x=540, y=1000, scale=0.8, sh_r=-115, el_r=224, sh_l=115, el_l=-224, hand_r='claw', hand_l='claw',
                          glove_r=False, glove_l=False, face='wide', view_r='back', view_l='back')
    return cv, pcs


@piece_set
def dark():
    """inside: pure black; Haru with her torch; the lit doorway far behind her"""
    cv = background((6, 6, 8), (2, 2, 3), 81)
    pcs = {}
    dw = Layer(82); dw.fill([(120, 820), (240, 820), (240, 1080), (120, 1080)], (232, 222, 190), smooth=False)   # the doorway, far, behind her
    dw.fill([(120, 820), (240, 820), (240, 832), (120, 832)], (120, 110, 90), smooth=False)
    pcs['doorway'] = (dw, dict(cut=False, wash=0, pool=0))
    pcs['haru'] = rig_img(x=380, y=760, scale=0.72, sh_r=-12, el_r=-8, sh_l=78, el_l=8, hand_r='relaxed', hand_l='grip', glove_r=True, glove_l=True, face='wide')
    J = Haru(380, 760, 0.72, sh_l=78, el_l=8).joints(); wx, wy = J['wr_l']
    t = Layer(83); limb(t, (wx + 10, wy + 20), (wx + 150, wy + 10), 22, 26, (40, 40, 44)); t.oval(wx + 158, wy + 10, 30, 34, (200, 200, 190))
    pcs['torch'] = (t, dict(rim_rgb=(90, 90, 96)))
    return cv, pcs


@piece_set
def skin():
    """the one glimpse: vast green skin, pores like craters, one wet fold, beside her cheek"""
    cv = background((8, 10, 8), (4, 5, 4), 91)
    pcs = {}
    s = Layer(92); s.fill([(300, -40), (1120, -40), (1120, 1980), (240, 1980), (200, 1400), (260, 800)], SKIN_G)
    r = R(93)
    for j in range(260): s.oval(r.uniform(260, 1080), r.uniform(0, 1920), r.uniform(4, 14), r.uniform(3, 10), mix(SKIN_G, (20, 30, 18), r.uniform(0.3, 0.7)))
    s.shade([(260, 900), (1120, 820), (1120, 1060), (240, 1120)], k=(0.5, 0.56, 0.5), blur=40); s.light([(300, 760), (1120, 700), (1120, 820), (280, 880)], k=(1.6, 1.7, 1.5), blur=20)   # the wet fold
    for j in range(20): x = r.uniform(300, 1060); s.stroke([(x, r.uniform(0, 1900)), (x + r.uniform(-60, 60), r.uniform(0, 1900))], 2, (50, 70, 40))
    pcs['skin'] = (s, dict(cut=False))
    h = rig_img(x=60, y=1300, scale=1.6, face='wide', sh_r=-10, sh_l=10)                          # her cheek at the frame's left edge
    pcs['haru'] = h
    return cv, pcs


@piece_set
def inside():
    """the back of the door in near-dark: the keyhole plate; her gloved hands with the ring; every tag grey"""
    cv = background((6, 6, 8), (2, 2, 3), 101)
    pcs = {}
    d = Layer(102); door_art(TL(d, 2.0, 540, 960, 540, 1020), dark=True); pcs['door'] = (d, dict(cut=False))
    k = Layer(103)
    for i in range(12):
        a = math.radians(70 + i * 9); key_art(k, 560 + math.cos(a) * 40, 1350 + math.sin(a) * 40, ang=a, s=1.0, tag=(i + 1, None), rust=False)
    k.oval(560, 1350, 50, 50, (70, 70, 72)); k.oval(560, 1350, 40, 40, (6, 6, 8))
    pcs['keys'] = (k, dict(rim_rgb=(70, 70, 70)))
    hd = Layer(104); hand(hd, (420, 1520), 140, 'grip', 2.6, GLOVE, side=1, glove=True); hand(hd, (720, 1480), -140, 'reach', 2.6, GLOVE, side=-1, glove=True)
    pcs['hands'] = (hd, dict(rim_rgb=(140, 80, 40)))
    return cv, pcs


@piece_set
def thumb():
    """thumbnail (no Haru): the door open a crack, a huge green eye in the black, green fingers curled round the door's edge,
    and key 12 hanging in the lock with its red-cross tag"""
    cv = background((10, 10, 12), (2, 2, 3), 111)
    pcs = {}
    j = Layer(112)                                                                             # the door frame on the left
    j.fill([(-20, -20), (96, -20), (96, 1960), (-20, 1960)], mix(PLANK_D, (10, 10, 10), 0.4), smooth=False)
    for y in range(0, 1920, 90): j.stroke([(20, y), (24, y + 60)], 1.4, (40, 38, 34), taper=False)
    j.stroke([(96, -20), (96, 1960)], 5, (20, 18, 16), smooth=False, taper=False)
    pcs['jamb'] = (j, dict(cut=False, wash=0.04, pool=0))
    e = Layer(113); r = R(114); cx, cy = 280, 900                                              # the eye in the gap
    e.oval(cx, cy, 250, 230, (54, 74, 44))
    for k in range(160):
        a, dd = r.uniform(0, 6.283), r.uniform(150, 250)
        e.oval(cx + math.cos(a) * dd, cy + math.sin(a) * dd * 0.9, r.uniform(3, 9), r.uniform(2, 7), (30, 44, 24))
    for k in range(7): yy = cy - 150 - k * 14; e.stroke([(cx - 200 + k * 8, yy + 40), (cx, yy), (cx + 220 - k * 8, yy + 50)], 2.2, (34, 48, 28))   # brow folds
    for k in range(5): yy = cy + 130 + k * 16; e.stroke([(cx - 190, yy - 30), (cx, yy), (cx + 210, yy - 40)], 2.0, (34, 48, 28))
    alm = [(cx - 190, cy + 10), (cx - 90, cy - 105), (cx + 40, cy - 120), (cx + 200, cy - 20), (cx + 100, cy + 90), (cx - 60, cy + 95)]
    e.fill(alm, (196, 186, 104))                                                               # yellowed white
    for k in range(9):                                                                         # veins
        a = r.uniform(0, 6.283); x0, y0 = cx + math.cos(a) * 180, cy + math.sin(a) * 90
        e.stroke([(x0, y0), (x0 + (cx - x0) * 0.35 + r.uniform(-14, 14), y0 + (cy - y0) * 0.35), (x0 + (cx - x0) * 0.55, y0 + (cy - y0) * 0.55)], 2.0, (150, 40, 30))
    e.oval(cx + 6, cy - 10, 96, 96, (70, 96, 20)); e.oval(cx + 6, cy - 10, 84, 84, (170, 196, 40))   # the iris
    for k in range(28):
        a = k / 28 * 6.283; e.stroke([(cx + 6 + math.cos(a) * 30, cy - 10 + math.sin(a) * 30), (cx + 6 + math.cos(a) * 82, cy - 10 + math.sin(a) * 82)], 2.2, (110, 140, 20))
    e.fill([(cx + 6, cy - 96), (cx + 30, cy - 10), (cx + 6, cy + 76), (cx - 18, cy - 10)], (6, 6, 4))   # the slit
    e.stroke(alm[:4], 14, (26, 34, 20), taper=False); e.stroke(alm[3:] + [alm[0]], 9, (26, 34, 20), taper=False)   # lids
    e.shade([(cx - 190, cy - 120), (cx + 200, cy - 120), (cx + 200, cy - 50), (cx - 190, cy - 30)], k=(0.55, 0.55, 0.5), blur=24)
    e.dot(cx - 34, cy - 52, 16, (250, 252, 236)); e.dot(cx + 44, cy + 26, 6, (240, 244, 226))  # wet highlights
    e.light([(cx - 150, cy + 60), (cx + 160, cy + 50), (cx + 100, cy + 96), (cx - 60, cy + 100)], k=(1.4, 1.4, 1.2), blur=10)
    pcs['eye'] = (e, dict(rim_rgb=(80, 100, 60), shadow_k=0.2))
    d = Layer(115); T = TL(d, 1.2, 440, 1000, 280, 1000); door_art(T, top=200, h=1600)          # the door, its edge at x=440
    T.shade([(280, 200), (420, 200), (420, 1800), (280, 1800)], k=(0.5, 0.52, 0.56), blur=40)  # its edge falls into shadow
    pcs['door'] = (d, dict(rim_rgb=(150, 140, 120)))
    f = Layer(116)                                                                             # its fingers round the edge
    for fy, ln in ((520, 150), (600, 175), (684, 160), (760, 120)):
        x1 = 440 + ln; f.capsule((380, fy), (x1, fy + 6), 30, 26, (64, 88, 50))
        for q in range(3): f.stroke([(440 + q * 40, fy - 22), (446 + q * 40, fy + 26)], 2.4, (36, 52, 28))   # knuckle creases
        f.fill([(x1 + 8, fy - 14), (x1 + 52, fy + 14), (x1 + 6, fy + 26)], (40, 34, 24))      # a thick dark claw
        f.stroke([(x1 + 10, fy - 12), (x1 + 46, fy + 12)], 2.0, (110, 100, 70), taper=False)
        f.shade([(380, fy + 6), (x1, fy + 10), (x1, fy + 30), (380, fy + 30)], k=(0.6, 0.62, 0.6), blur=10)
        for q in range(8): f.dot(r.uniform(400, x1 - 10), fy + r.uniform(-18, 18), r.uniform(1.5, 3.5), (36, 52, 28))
    f.shade([(300, 460), (430, 460), (430, 820), (300, 820)], k=(0.15, 0.17, 0.15), blur=30)                  # the knuckles sink back into the black
    pcs['fingers'] = (f, dict(rim_rgb=(90, 110, 70)))
    kx, ky = 440 + (710 - 280) * 1.2, 1000 - 12                                                # key 12 in the keyhole, its tag hanging
    k = Layer(117); col = (120, 74, 40)
    k.stroke([(kx, ky), (kx, ky + 150)], 20, col, taper=False)
    k.oval(kx, ky + 200, 52, 48, col); k.oval(kx, ky + 200, 24, 20, (8, 6, 6))
    for q in range(10): k.dot(kx + r.uniform(-40, 40), ky + r.uniform(20, 230), r.uniform(2, 5), (160, 86, 36))
    k.stroke([(kx - 20, ky + 240), (kx - 70, ky + 330), (kx - 80, ky + 380)], 2.4, (210, 200, 176))
    tg = [(kx - 200, ky + 370), (kx + 20, ky + 384), (kx + 10, ky + 540), (kx - 210, ky + 526)]
    k.fill(tg, (232, 222, 194), smooth=False); k.dot(kx - 82, ky + 386, 8, (120, 110, 90))
    k.stroke([(kx - 120, ky + 410), (kx - 16, ky + 516)], 14, (200, 16, 16), taper=False); k.stroke([(kx - 20, ky + 406), (kx - 116, ky + 520)], 14, (200, 16, 16), taper=False)
    k.light(tg, k=(1.1, 1.08, 1.04), blur=8)
    pcs['key'] = (k, dict(rim_rgb=(160, 130, 100)), lambda im, off: text_on(im, off, kx - 162, ky + 440, '12', FONT_H, 60, (40, 40, 40), rot=-4))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
