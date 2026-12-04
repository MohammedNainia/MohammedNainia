"""Cut-out pieces for "Never Think of a Lock" (after SCP-005 "Skeleton Key", author unknown, SCP Wiki), 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The key is the star: a long ornate 1920s key, brass gone dark brown, green patina in the crevices, a three-petal filigree bow with a
worn crest, collar rings, fine scratches, three uneven teeth worn bright; a paper evidence tag on red string. Our own design (the
article's photo is copyrighted). Haru is the jointed puppet from ../../rig.
Sets: file, case, keypad, cctv, test, cell, corridor, fist, gate, dots, grass, thumb."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from paper import Layer, sprite, background, R, INK, SS
import puppet
from puppet import Haru, hand, card, limb, SKIN, GLOVE

ROOT = os.path.join(HERE, 'out', 'sprites')
FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'
SETS = {}
BRASS = (124, 88, 44); BRASS_D = (78, 52, 26); BRASS_L = (204, 162, 92); PATINA = (70, 104, 82)
STEEL = (96, 100, 106); STEEL_D = (52, 54, 60); STEEL_L = (150, 154, 160); CELL = (196, 198, 196); CELL_D = (150, 152, 152)
HAZ = (200, 164, 40); NIGHT = (14, 18, 30)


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


def rig_img(lay_fn=None, **pose):
    """Haru, rendered card by card onto a transparent 2x sheet: ('img', image, offset)"""
    cv = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); Haru(**pose).render(cv)
    if lay_fn: lay_fn(cv)
    box = cv.getbbox(); return ('img', cv.crop(box), (box[0], box[1]))


def stamp_img(text, rgb, size=150, w=1300, h=380, rot=8, seed=5):
    st = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((20, 20, w - 20, h - 20), 30, outline=rgb + (235,), width=20)
    dd.text((w // 2, h // 2), text, font=ImageFont.truetype(FONT_I, size), fill=rgb + (235,), anchor='mm')
    a = np.asarray(st).copy(); m = R(seed).random(a.shape[:2]) < 0.14; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    return Image.fromarray(a).rotate(rot, Image.BICUBIC, expand=True)


# ================================================================ the key: bow, collars, shank, bit, patina, scratches, the tag
def key_art(d, x, y, ang=0.0, s=1.0, tag=True, seed=7, dark=0.0):
    """the ornate key: the bow's centre at (x, y), the shank along ang (radians, 0 = pointing right). Returns the tip point."""
    c, sn = math.cos(ang), math.sin(ang); P = lambda u, v: (x + (u * c - v * sn) * s, y + (u * sn + v * c) * s)
    col, cd, cl = mix(BRASS, (0, 0, 0), dark), mix(BRASS_D, (0, 0, 0), dark), mix(BRASS_L, (0, 0, 0), dark)
    r = R(seed)
    if tag:                                                                                   # the evidence tag on red string, behind the bow
        d.stroke([P(-40, 30), P(-90, 120), P(-120, 190)], 2.6 * s, (170, 30, 30))
        tg = [P(-200, 180), P(-60, 196), P(-70, 300), P(-212, 286)]
        d.fill(tg, mix((228, 220, 196), (0, 0, 0), dark), smooth=False); d.dot(*P(-126, 196), 7 * s, (120, 110, 90))
    for a in (180, 120, 240):                                                                 # the bow: three looped petals round a ring
        px, py = P(-62 * -math.cos(math.radians(a)) * -1, 0)
        cx, cy = P(math.cos(math.radians(a)) * 58, math.sin(math.radians(a)) * 58)
        d.oval(cx, cy, 40 * s, 40 * s, col); d.oval(cx, cy, 22 * s, 22 * s, (14, 10, 8))
        d.stroke([P(math.cos(math.radians(a)) * 58 - 30, math.sin(math.radians(a)) * 58 - 18), P(math.cos(math.radians(a)) * 58, math.sin(math.radians(a)) * 58 - 38)], 3 * s, cl)
    d.oval(*P(0, 0), 46 * s, 46 * s, col); d.oval(*P(0, 0), 30 * s, 30 * s, cd); d.oval(*P(0, 0), 20 * s, 20 * s, col)   # the crest
    d.stroke([P(-12, -6), P(0, -14), P(12, -6), P(0, 12), P(-12, -6)], 2.4 * s, cd)
    for k in range(14):                                                                       # patina in the crevices
        a = r.uniform(0, 6.283); rr = r.uniform(30, 90); d.dot(*P(math.cos(a) * rr - 20, math.sin(a) * rr), r.uniform(2, 5) * s, mix(PATINA, (0, 0, 0), dark))
    d.fill([P(40, -26), P(70, -26), P(70, 26), P(40, 26)], cd, smooth=False)                    # collar
    d.fill([P(50, -30), P(60, -30), P(60, 30), P(50, 30)], col, smooth=False)
    d.stroke([P(66, 0), P(470, 0)], 26 * s, col, taper=False)                                    # the shank
    d.stroke([P(70, -8), P(460, -8)], 4 * s, cl, taper=False)                                    # its worn top edge
    d.fill([P(250, -20), P(270, -20), P(270, 20), P(250, 20)], cd, smooth=False)                 # a second ring
    bit = [P(400, 10), P(470, 10), P(470, 92), P(456, 92), P(456, 66), P(440, 66), P(440, 92), P(424, 92), P(424, 56), P(410, 56), P(410, 80), P(400, 80)]
    d.fill(bit, col, smooth=False)                                                               # three uneven teeth
    for e in ((456, 92), (424, 92), (410, 80)): d.dot(*P(*e), 4 * s, cl)                         # worn bright
    for k in range(10):                                                                          # scratches
        u = r.uniform(90, 440); d.stroke([P(u, r.uniform(-9, 0)), P(u + r.uniform(10, 30), r.uniform(0, 9))], 1.2 * s, cd)
    for k in range(8): d.dot(*P(r.uniform(80, 460), r.uniform(-8, 8)), r.uniform(2, 4) * s, mix(PATINA, (0, 0, 0), dark))
    return P(470, 40)


def key_tag_text(x, y, ang, s):
    c, sn = math.cos(ang), math.sin(ang); P = lambda u, v: (x + (u * c - v * sn) * s, y + (u * sn + v * c) * s)
    return P(-136, 224), P(-136, 262)


# ================================================================ n1, n3: the file
@piece_set
def file():
    cv = background((24, 20, 18), (12, 10, 10), 21)
    pcs = {}
    p = Layer(22)
    p.fill([(150, 300), (950, 270), (980, 1660), (170, 1700)], (226, 220, 204), smooth=False)
    for i in range(16):
        y = 980 + i * 42
        if i % 5 != 4: p.stroke([(220, y + i * 0.6), (220 + R(23 + i).uniform(380, 640), y + i * 0.6 - 6)], 14 if i % 3 == 1 else 5, (30, 28, 30) if i % 3 == 1 else (120, 116, 110), taper=False)
    p.stroke([(180, 340), (930, 316)], 2, (180, 60, 60), taper=False)
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)

    def post(im, off):
        text_on(im, off, 440, 400, 'SCP-005', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 420, 490, 'SKELETON KEY', FONT_B, 44, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 600, 'Item #: SCP-005', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 650, 'Object Class: Safe', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 700, 'Location: Site-19', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 760, 940, 'IT CHOOSES', FONT_H, 46, (180, 20, 24), rot=6)               # scrawled in red pen
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    ph = Layer(24)                                                                              # the photo: the key in its glass case
    ph.fill([(620, 520), (930, 508), (940, 880), (630, 892)], (240, 236, 226), smooth=False)
    ph.fill([(640, 536), (920, 526), (926, 840), (646, 850)], (26, 24, 26), smooth=False)
    ph.fill([(660, 700), (906, 694), (908, 820), (662, 826)], (40, 14, 20), smooth=False)       # the velvet
    key_art(ph, 700, 740, ang=-0.04, s=0.42, tag=False)
    for x0 in (650, 900): ph.stroke([(x0, 560), (x0 + 4, 830)], 2, (180, 190, 196), taper=False)  # the glass edges
    ph.stroke([(650, 560), (900, 552)], 2, (180, 190, 196), taper=False); ph.stroke([(700, 600), (760, 660)], 2, (210, 220, 226), taper=False)
    ph.stroke([(690, 500), (690, 570)], 6, (150, 150, 160), taper=False)                        # the paperclip
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = stamp_img('REMOVAL = TERMINATION', (196, 26, 30), size=118, w=1500, seed=25)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1260 * SS - st.height // 2))
    return cv, pcs


# ================================================================ n1: the case comes alive; the LED (glow in anim) goes green; the lid lifts
CASE_LED = (720, 1290)


@piece_set
def case():
    cv = background((20, 20, 24), (6, 6, 8), 31)
    pcs = {}
    b = Layer(32)                                                                               # the steel podium top, the velvet tray
    b.fill([(60, 1180), (1020, 1180), (1060, 1960), (20, 1960)], STEEL_D, smooth=False)
    b.fill([(60, 1180), (1020, 1180), (1010, 1210), (70, 1210)], STEEL_L, smooth=False)
    b.fill([(140, 820), (940, 820), (960, 1180), (120, 1180)], (44, 14, 22), smooth=False)       # black-red velvet
    r = R(33)
    for k in range(120): b.dot(r.uniform(140, 940), r.uniform(830, 1170), r.uniform(1, 3), (60, 22, 30))
    b.shade([(120, 1080), (960, 1080), (960, 1180), (120, 1180)], k=(0.6, 0.6, 0.64), blur=30)
    b.fill([(640, 1230), (820, 1230), (820, 1380), (640, 1380)], (24, 24, 28), smooth=False)       # the case's keypad lock
    for i in range(3):
        for j in range(3): b.fill([(660 + i * 50, 1300 + j * 26), (690 + i * 50, 1300 + j * 26), (690 + i * 50, 1318 + j * 26), (660 + i * 50, 1318 + j * 26)], (70, 72, 78), smooth=False)
    b.oval(*CASE_LED, 9, 9, (40, 10, 10))
    pcs['podium'] = (b, dict(cut=False))
    k = Layer(34); key_art(k, 250, 990, ang=-0.05, s=1.15, tag=True); pcs['key'] = (k, dict(rim_rgb=(210, 170, 110)), lambda im, off: text_on(im, off, *key_tag_text(250, 990, -0.05, 1.15)[0], 'SCP-005', FONT_M, 20, (40, 36, 36), rot=-3))
    g = Layer(35)                                                                               # the glass box: edges and reflections only
    for x0, x1 in ((100, 130), (950, 980)): g.fill([(x0, 600), (x1, 600), (x1, 1200), (x0, 1200)], (150, 170, 180), smooth=False)
    for k2 in range(3): g.stroke([(220 + k2 * 260, 640), (380 + k2 * 260, 1120)], 3, (190, 205, 214), taper=False)
    pcs['glass'] = (g, dict(cut=False, wash=0, pool=0))
    l = Layer(36); l.fill([(80, 560), (1000, 560), (1000, 600), (80, 600)], (150, 170, 180), smooth=False)   # the lid
    l.fill([(80, 600), (1000, 600), (1000, 610), (80, 610)], (70, 80, 86), smooth=False)
    pcs['lid'] = (l, dict(cut=False, wash=0, pool=0))
    return cv, pcs


# ================================================================ n1: the key sinks into a keypad; its light turns green (glow in anim)
PAD_LED = (540, 980)


@piece_set
def keypad():
    cv = background((40, 42, 46), (18, 18, 20), 41)
    pcs = {}
    w = Layer(42); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (58, 60, 64), smooth=False)
    for k in range(8): w.stroke([(-20, 200 + k * 230), (1100, 200 + k * 230)], 2, (48, 50, 54), taper=False)
    pcs['wall'] = (w, dict(cut=False))
    k = Layer(43); key_art(k, 540, 300, ang=math.pi / 2, s=1.05, tag=False); pcs['key'] = (k, dict(rim_rgb=(210, 170, 110)))
    p = Layer(44)                                                                               # the keypad, in front: the key goes into it
    p.fill([(330, 900), (750, 900), (750, 1640), (330, 1640)], STEEL, smooth=False)
    p.fill([(330, 900), (750, 900), (750, 916), (330, 916)], STEEL_L, smooth=False)
    p.fill([(380, 1040), (700, 1040), (700, 1130), (380, 1130)], (24, 40, 30), smooth=False)     # the screen
    for i in range(3):
        for j in range(4):
            x, y = 400 + i * 100, 1180 + j * 100
            p.fill([(x, y), (x + 80, y), (x + 80, y + 80), (x, y + 80)], STEEL_D, smooth=False); p.stroke([(x, y), (x + 80, y)], 2, STEEL_L, taper=False)
    for q in ((350, 930), (730, 930), (350, 1620), (730, 1620)): p.dot(*q, 7, STEEL_D)
    p.oval(*PAD_LED, 12, 12, (30, 10, 10))
    pcs['pad'] = (p, dict(rim_rgb=(150, 150, 156)), lambda im, off: [text_on(im, off, 400 + (n % 3) * 100 + 40, 1180 + (n // 3) * 100 + 40, s, FONT_B, 34, (190, 190, 196)) for n, s in enumerate('123456789*0#')])
    return cv, pcs


# ================================================================ n2: a grainy CCTV still: a man in a long coat, every door behind him open
@piece_set
def cctv():
    cv = background((70, 72, 70), (40, 42, 40), 51)
    pcs = {}
    c = Layer(52); VX, VY = 540, 760                                                             # one-point corridor
    c.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (110, 112, 108), smooth=False)
    c.fill([(-20, 1960), (1100, 1960), (VX + 90, VY + 90), (VX - 90, VY + 90)], (80, 82, 78))       # floor
    c.fill([(-20, -20), (1100, -20), (VX + 90, VY - 90), (VX - 90, VY - 90)], (96, 98, 94))         # ceiling
    c.fill([(VX - 90, VY - 90), (VX + 90, VY - 90), (VX + 90, VY + 90), (VX - 90, VY + 90)], (30, 30, 30), smooth=False)
    for sd in (-1, 1):
        for i, tt in enumerate((0.25, 0.5, 0.7, 0.84)):                                       # doors along each wall, all open: black
            def at(f, h): xx = lerp_(sd * 600 + VX, VX + sd * 90, f); yy = lerp_(h, VY + (h - VY) * 0.15, f); return (xx, yy)
            a0, a1 = tt, tt + 0.08
            pts = [at(a0, 300), at(a1, 300), at(a1, 1500), at(a0, 1500)]
            c.fill(pts, (14, 14, 14), smooth=False)
            op = [at(a0, 300), (at(a0, 300)[0] - sd * 80 * (1 - tt), at(a0, 300)[1] + 20), (at(a0, 1500)[0] - sd * 80 * (1 - tt), at(a0, 1500)[1] - 20), at(a0, 1500)]
            c.fill(op, (140, 142, 136), smooth=False)                                           # the door swung back
        for k in range(5): c.stroke([(VX + sd * 90, VY - 90 + k * 0), (VX + sd * 600, -20 + k * 0)], 0.1, (100, 100, 100))
    c.vgrad(0, 1960, (0.9, 0.9, 0.9), (1.0, 1.0, 1.0))
    pcs['hall'] = (c, dict(cut=False))
    m = Layer(53)                                                                               # the man: long coat, hat, face in shadow
    m.fill([(470, 1700), (480, 1180), (520, 1090), (600, 1090), (640, 1180), (650, 1700), (600, 1720), (520, 1720)], (34, 34, 34))
    m.oval(560, 1050, 44, 54, (60, 60, 58)); m.fill([(500, 1010), (620, 1010), (600, 980), (520, 980)], (24, 24, 24)); m.fill([(480, 1012), (640, 1012), (640, 1024), (480, 1024)], (24, 24, 24), smooth=False)
    m.fill([(506, 1040), (614, 1040), (610, 1080), (510, 1080)], (30, 30, 30))                    # shadow over the eyes
    m.stroke([(640, 1200), (680, 1420)], 26, (34, 34, 34)); m.oval(684, 1440, 18, 20, (120, 118, 112))
    m.dot(700, 1450, 6, (240, 240, 230))                                                         # the key's glint
    m.fill([(500, 1700), (540, 1700), (540, 1740), (500, 1740)], (20, 20, 20), smooth=False); m.fill([(580, 1700), (620, 1700), (620, 1740), (580, 1740)], (20, 20, 20), smooth=False)
    pcs['man'] = (m, dict(rim_rgb=(120, 120, 120), shadow_k=0.2))
    return cv, pcs


def lerp_(a, b, x): return a + (b - a) * x


# ================================================================ n4: the test room: a painting (a hidden lock), a keypad; a gloved hand with the key
TEST_PAD_LED = (850, 930)


@piece_set
def test():
    cv = background((200, 202, 198), (150, 152, 150), 61)
    pcs = {}
    w = Layer(62); w.fill([(-20, -20), (1100, -20), (1100, 1400), (-20, 1400)], CELL, smooth=False)
    w.fill([(-20, 1400), (1100, 1400), (1100, 1960), (-20, 1960)], CELL_D, smooth=False)
    for k in range(6): w.stroke([(k * 200, -20), (k * 200, 1400)], 2, (176, 178, 176), taper=False)
    w.fill([(120, 560), (500, 560), (500, 900), (120, 900)], (120, 90, 50), smooth=False)        # the painting's frame
    w.fill([(150, 590), (470, 590), (470, 870), (150, 870)], (150, 180, 210), smooth=False)        # a field under a sky
    w.fill([(150, 760), (470, 730), (470, 870), (150, 870)], (90, 120, 60))
    w.oval(400, 650, 24, 24, (240, 220, 150)); w.dot(486, 886, 3, (40, 30, 20))                   # and a pin-sized keyhole in its corner
    w.stroke([(850, 1400), (850, 1100)], 30, STEEL, taper=False)                                   # the keypad on its stand
    w.fill([(770, 900), (930, 900), (930, 1100), (770, 1100)], STEEL, smooth=False)
    for i in range(3):
        for j in range(3): w.fill([(790 + i * 46, 980 + j * 36), (820 + i * 46, 980 + j * 36), (820 + i * 46, 1006 + j * 36), (790 + i * 46, 1006 + j * 36)], STEEL_D, smooth=False)
    w.oval(*TEST_PAD_LED, 9, 9, (40, 10, 10))
    w.light(oval=(540, 200, 500, 300), k=(1.2, 1.2, 1.16), blur=100)
    pcs['room'] = (w, dict(cut=False))
    h = Layer(63)                                                                               # a gloved hand holding the key out, tip to the right
    key_art(h, 520, 1220, ang=0.0, s=0.75, tag=False)
    limb(h, (-60, 1520), (470, 1250), 70, 52, puppet.COVER); hand(h, (480, 1240), -70, 'grip', 1.6, GLOVE, side=1, glove=True)
    pcs['hand'] = (h, dict(rim_rgb=(200, 140, 80)))
    return cv, pcs


# ================================================================ n5, n6: Haru in the test cell, the key in her bare fist; the door behind her
CELL_LED = (230, 700)


def haru_key_pose(face):
    return dict(x=600, y=760, scale=0.9, sh_r=-14, el_r=168, hand_r='fist', glove_r=False, sh_l=16, el_l=-150, hand_l='fist', glove_l=True, face=face)


def key_in_fist(lay, J, s=0.5):
    """the bow sticking up out of her right fist"""
    wx, wy = J['wr_r']; key_art(lay, wx + 18, wy - 70, ang=math.pi / 2 + 0.25, s=s, tag=False, seed=11)


@piece_set
def cell():
    cv = background((180, 182, 180), (120, 122, 122), 71)
    pcs = {}
    w = Layer(72); w.fill([(-20, -20), (1100, -20), (1100, 1500), (-20, 1500)], CELL, smooth=False)
    w.fill([(-20, 1500), (1100, 1500), (1100, 1960), (-20, 1960)], CELL_D, smooth=False)
    w.fill([(40, 300), (420, 300), (420, 1500), (40, 1500)], (20, 20, 22), smooth=False)          # the doorway behind (dark hall)
    w.light(oval=(600, 100, 500, 300), k=(1.2, 1.2, 1.16), blur=100)
    w.fill([(240, 640), (300, 640), (300, 760), (240, 760)], STEEL_D, smooth=False); w.oval(*CELL_LED, 10, 10, (40, 10, 10))
    pcs['wall'] = (w, dict(cut=False))
    d = Layer(73)                                                                               # the heavy steel door, closed; swings on its left edge
    d.fill([(40, 300), (420, 300), (420, 1500), (40, 1500)], STEEL, smooth=False)
    d.fill([(160, 420), (300, 420), (300, 560), (160, 560)], (40, 44, 48), smooth=False)
    for k in range(5): d.stroke([(160 + k * 35, 420), (160 + k * 35, 560)], 1.4, (90, 96, 100), taper=False); d.stroke([(160, 420 + k * 35), (300, 420 + k * 35)], 1.4, (90, 96, 100), taper=False)
    for q in ((60, 330), (400, 330), (60, 1470), (400, 1470)): d.dot(*q, 7, STEEL_D)
    d.fill([(40, 1360), (420, 1360), (420, 1400), (40, 1400)], HAZ, smooth=False)
    d.stroke([(40, 300), (40, 1500)], 6, STEEL_D, taper=False)
    pcs['door'] = (d, dict(rim_rgb=(150, 150, 156)), lambda im, off: text_on(im, off, 230, 900, '005', FONT_I, 90, (60, 62, 66)))
    for face in ('shut', 'wide'):
        J = Haru(**haru_key_pose(face)).joints()
        def addkey(cv2, J=J):
            L = Layer(74); key_in_fist(L, J); im, off = sprite(L, rim_rgb=(210, 170, 110)); cv2.alpha_composite(im, tuple(int(v) for v in off))
        pcs['haru_' + face] = rig_img(addkey, **haru_key_pose(face))
    return cv, pcs


# ================================================================ n7: the corridor: indicator lights turn green one after another (glows in anim)
CORR_VX, CORR_VY = 540, 820


def corridor_lights():
    """screen positions of each door's indicator light, nearest first (left, right alternating)"""
    out = []
    for i, tt in enumerate((0.08, 0.3, 0.48, 0.62, 0.72, 0.8)):
        for sd in (-1, 1):
            x = lerp_(CORR_VX + sd * 620, CORR_VX + sd * 70, tt); y = lerp_(560, CORR_VY - 40, tt)
            out.append((x + sd * -24 * (1 - tt), y, 1 - tt * 0.9))
    return out


@piece_set
def corridor():
    cv = background((40, 42, 46), (14, 14, 16), 81)
    pcs = {}
    c = Layer(82); VX, VY = CORR_VX, CORR_VY
    c.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (70, 72, 76), smooth=False)
    c.fill([(-20, 1960), (1100, 1960), (VX + 70, VY + 70), (VX - 70, VY + 70)], (52, 52, 54))
    c.fill([(-20, -20), (1100, -20), (VX + 70, VY - 70), (VX - 70, VY - 70)], (44, 46, 50))
    c.fill([(VX - 70, VY - 70), (VX + 70, VY - 70), (VX + 70, VY + 70), (VX - 70, VY + 70)], (10, 10, 12), smooth=False)
    for sd in (-1, 1):                                                                         # a hazard band along each wall's foot
        c.fill([(VX + sd * 620, 1960), (VX + sd * 520, 1960), (VX + sd * 64, VY + 70), (VX + sd * 70, VY + 70)], HAZ)
        c.fill([(VX + sd * 520, 1960), (VX + sd * 470, 1960), (VX + sd * 60, VY + 70), (VX + sd * 64, VY + 70)], (30, 30, 30))
    c.light([(VX - 200, 1960), (VX + 200, 1960), (VX + 20, VY + 70), (VX - 20, VY + 70)], k=(1.25, 1.25, 1.2), blur=60)   # lamp shine on the floor
    for tt in (0.08, 0.3, 0.48, 0.62, 0.72, 0.8):                                             # the doors, both sides
        for sd in (-1, 1):
            def at(f, h): return (lerp_(VX + sd * 620, VX + sd * 70, f), lerp_(h, VY + (h - VY) * 0.1, f))
            a0, a1 = tt, min(tt + 0.1, 0.9)
            c.fill([at(a0, 380), at(a1, 380), at(a1, 1560), at(a0, 1560)], STEEL, smooth=False)
            c.stroke([at(a0, 380), at(a0, 1560)], 3, STEEL_D, taper=False); c.stroke([at(a1, 380), at(a1, 1560)], 3, STEEL_D, taper=False)
            wx0, wy0 = at(a0 + 0.03, 520); wx1, wy1 = at(a1 - 0.02, 700); c.fill([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], (30, 34, 38), smooth=False)
    for tt in (0.1, 0.35, 0.6, 0.78):                                                          # caged ceiling lamps
        x, y = VX, lerp_(80, VY - 70, tt); c.oval(x, y, 60 * (1 - tt) + 8, 18 * (1 - tt) + 4, (230, 230, 210))
    for x, y, sc in corridor_lights(): c.oval(x, y, 9 * sc + 3, 9 * sc + 3, (40, 10, 10))
    pcs['hall'] = (c, dict(cut=False))
    return cv, pcs


# ================================================================ n8: her fist, knuckles white, the bow between her fingers
@piece_set
def fist():
    cv = background((60, 60, 64), (20, 20, 22), 91)
    pcs = {}
    k = Layer(92); key_art(k, 560, 640, ang=math.pi / 2 + 0.15, s=1.25, tag=False, seed=13); pcs['key'] = (k, dict(rim_rgb=(210, 170, 110)))
    h = Layer(93); limb(h, (240, 1900), (480, 1300), 150, 130, puppet.COVER); hand(h, (480, 1300), 150, 'fist', 4.2, SKIN, side=1)
    h.light(oval=(600, 1050, 170, 120), k=(1.25, 1.2, 1.18), blur=40)                            # knuckles white
    pcs['hand'] = (h, dict(rim_rgb=(220, 190, 170)))
    return cv, pcs


# ================================================================ n9: the gate at night; the painted line; Haru walking out toward us
LINE_Y = 1540


@piece_set
def gate():
    cv = background((10, 14, 26), (4, 6, 10), 101)
    pcs = {}
    g = Layer(102)
    g.fill([(-20, 1000), (1100, 1000), (1100, 1960), (-20, 1960)], (34, 36, 34), smooth=False)    # asphalt
    g.fill([(-20, LINE_Y - 18), (1100, LINE_Y - 30), (1100, LINE_Y + 30), (-20, LINE_Y + 40)], HAZ, smooth=False)   # the boundary line
    g.fill([(-20, 1720), (1100, 1700), (1100, 1960), (-20, 1960)], (20, 30, 20))                   # grass beyond (toward us)
    r = R(103)
    for j in range(200): x = r.uniform(-20, 1100); y = r.uniform(1720, 1960); g.stroke([(x, y), (x + r.uniform(-10, 10), y - r.uniform(20, 60))], 2, (28, 42, 26))
    for x0 in range(-20, 1100, 60):                                                            # the chain-link fence, behind her
        g.stroke([(x0, 620), (x0 + 120, 1000)], 1.4, (90, 96, 104), taper=False); g.stroke([(x0 + 120, 620), (x0, 1000)], 1.4, (90, 96, 104), taper=False)
    g.fill([(380, 600), (700, 600), (700, 1000), (380, 1000)], (8, 10, 16), smooth=False)          # the gate, standing open
    for x0 in (380, 700): g.stroke([(x0, 560), (x0, 1004)], 12, (70, 74, 80), taper=False)
    g.stroke([(-20, 620), (1100, 620)], 5, (70, 74, 80), taper=False)
    for x0 in range(-20, 1100, 44): g.oval(x0, 590, 26, 22, (10, 14, 26)); g.oval(x0, 590, 22, 18, (10, 14, 26))
    for x0 in range(-20, 1100, 44): g.stroke([(x0 - 22, 590), (x0, 568), (x0 + 22, 590), (x0, 612), (x0 - 22, 590)], 2, (120, 124, 130))   # razor wire
    g.fill([(860, 160), (1040, 160), (1020, 360), (880, 360)], (30, 32, 36)); g.stroke([(880, 360), (850, 1000)], 10, (40, 42, 46)); g.stroke([(1020, 360), (1050, 1000)], 10, (40, 42, 46))   # the tower
    for x0 in (120, 960): g.stroke([(x0, 1000), (x0, 420)], 10, (50, 52, 56), taper=False); g.fill([(x0 - 40, 400), (x0 + 40, 400), (x0 + 30, 440), (x0 - 30, 440)], (200, 200, 180), smooth=False)   # floodlights
    pcs['yard'] = (g, dict(cut=False), lambda im, off: text_on(im, off, 540, LINE_Y + 6, 'SITE-19 BOUNDARY', FONT_I, 44, (30, 26, 10), rot=0.6))
    for i, (hr, hl) in enumerate(((-12, 10), (8, -10))):                                       # two walking steps, her right arm pulled out ahead
        pose = dict(x=540, y=1000, scale=0.42, sh_r=-70, el_r=-8, hand_r='fist', glove_r=False, sh_l=14, el_l=6, hip_r=hr, kn_r=6, hip_l=hl, kn_l=-6, face='wide')
        J = Haru(**pose).joints()
        def addkey(cv2, J=J):
            L = Layer(104 + i); wx, wy = J['wr_r']; key_art(L, wx - 20, wy - 10, ang=math.pi + 0.3, s=0.22, tag=False, seed=17)
            im, off = sprite(L, rim_rgb=(210, 170, 110)); cv2.alpha_composite(im, tuple(int(v) for v in off))
        pcs['haru%d' % i] = rig_img(addkey, **pose)
    return cv, pcs


# ================================================================ n10: at the line: her chest and face; the dots (in anim); her fist opens
@piece_set
def dots():
    cv = background((10, 14, 26), (4, 6, 10), 111)
    pcs = {}
    g = Layer(112)
    for x0 in range(-20, 1100, 90): g.stroke([(x0, 400), (x0 + 180, 1200)], 2.4, (40, 46, 56), taper=False); g.stroke([(x0 + 180, 400), (x0, 1200)], 2.4, (40, 46, 56), taper=False)
    g.fill([(-20, 1700), (1100, 1690), (1100, 1960), (-20, 1960)], HAZ, smooth=False)              # the line under her feet
    pcs['bg'] = (g, dict(cut=False, wash=0, pool=0))
    for nm, hr in (('fist', 'fist'), ('open', 'open')):
        pose = dict(x=540, y=640, scale=1.05, sh_r=-12, el_r=112, hand_r=hr, glove_r=False, sh_l=14, el_l=6, face='wide' if hr == 'fist' else 'choke')
        J = Haru(**pose).joints()
        def addkey(cv2, J=J, hr=hr):
            if hr != 'fist': return
            L = Layer(113); wx, wy = J['wr_r']; key_art(L, wx + 20, wy - 60, ang=math.pi / 2 + 0.3, s=0.5, tag=False, seed=19)
            im, off = sprite(L, rim_rgb=(210, 170, 110)); cv2.alpha_composite(im, tuple(int(v) for v in off))
        pcs['haru_' + nm] = rig_img(addkey, **pose)
    return cv, pcs


# ================================================================ the end: the key in the dark grass beyond the line, waiting
@piece_set
def grass():
    cv = background((6, 8, 10), (2, 3, 4), 121)
    pcs = {}
    g = Layer(122); g.fill([(-20, 300), (1100, 280), (1100, 1960), (-20, 1960)], (14, 22, 14), smooth=False)
    g.fill([(-20, 200), (1100, 190), (1100, 300), (-20, 320)], (120, 100, 20), smooth=False)       # the edge of the yellow line, far
    r = R(123)
    for j in range(700): x = r.uniform(-20, 1100); y = r.uniform(320, 1960); g.stroke([(x, y), (x + r.uniform(-14, 14), y - r.uniform(30, 90))], 2, mix((24, 40, 22), (60, 80, 50), r.uniform(0, 0.4)))
    pcs['ground'] = (g, dict(cut=False))
    k = Layer(124); key_art(k, 330, 1040, ang=0.25, s=1.0, tag=True, seed=23); pcs['key'] = (k, dict(rim_rgb=(210, 170, 110)), lambda im, off: text_on(im, off, *key_tag_text(330, 1040, 0.25, 1.0)[0], 'SCP-005', FONT_M, 18, (40, 36, 36), rot=14))
    f = Layer(125)                                                                              # blades in front of it
    for j in range(140): x = r.uniform(200, 900); y = r.uniform(1080, 1300); f.stroke([(x, y), (x + r.uniform(-12, 12), y - r.uniform(40, 110))], 2.4, mix((24, 40, 22), (70, 90, 50), r.uniform(0, 0.5)))
    pcs['blades'] = (f, dict(cut=False, wash=0, pool=0))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
