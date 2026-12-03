"""Cut-out pieces for "Never Let It Get Cold" (after SCP-003 "Biological Motherboard", by Xian, rewritten by thedeadlymoose), 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The board is the star: pale beetle-shell chitin, hair laid as circuit traces, fingernails as chips (some still painted),
knuckle capacitors, toenail pins, a processor of nails with a light under it. Haru is the jointed paper puppet from ../../rig.
Sets: file (frame 0), board (ECU: the board on its rune tablet), dial (the generator's thermometer), incident (photo + interview),
proc (the procedure stamp and diagram), room (the containment room: table, board, generator, clock, Haru at the board, the arms,
the rising shape), face (Haru's face in the processor's light), hand (her bare hand on the processor), copy (the copy standing,
the real Haru woven into the wall), door (the steel door from outside, the copy's face at its window), eyes (the real Haru's eyes)."""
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
CHITIN = (214, 196, 140); CHITIN_D = (160, 140, 92); CHITIN_L = (236, 224, 182); HAIRB = (24, 18, 16); HAIRA = (120, 52, 30)
NAIL = (226, 200, 184); NAIL_D = (176, 146, 132); RED_P = (176, 30, 38); PINK_P = (214, 120, 150)
STONE = (70, 70, 74); STONE_D = (42, 42, 46); STONE_L = (104, 104, 108); RUNE = (255, 150, 60)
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


# ================================================================ the board and its tablet (design: centred on 540, 960)
def tablet(d, runes_only=False):
    """SCP-003-2: dark stone, cracked at one corner, runes carved all round"""
    if not runes_only:
        d.fill([(200, 700), (880, 690), (900, 1230), (190, 1240)], STONE)
        d.fill([(200, 700), (880, 690), (872, 720), (206, 732)], STONE_L)                           # the top edge catching light
        d.fill([(820, 1150), (900, 1130), (900, 1230), (850, 1236)], STONE_D)                       # a broken corner
        d.stroke([(860, 1100), (830, 1150), (846, 1190), (820, 1236)], 3, (20, 20, 22))             # the crack
        d.shade([(190, 1150), (900, 1150), (900, 1240), (190, 1240)], k=(0.7, 0.7, 0.74), blur=30)
        r = R(301)
        for j in range(60): d.dot(r.uniform(210, 880), r.uniform(700, 1230), r.uniform(1, 3), (56, 56, 60))
        for (x, y) in ((560, 1236), (330, 1238)): d.fill([(x - 26, y), (x + 26, y), (x + 20, y + 30), (x - 20, y + 30)], (30, 30, 32), smooth=False)   # cable sockets
    r = R(302)
    for k in range(34):                                                                         # runes round the border
        t = k / 34
        if t < 0.25: x, y = 230 + 620 * t * 4, 730
        elif t < 0.5: x, y = 860, 740 + 460 * (t - 0.25) * 4
        elif t < 0.75: x, y = 860 - 620 * (t - 0.5) * 4, 1210
        else: x, y = 220, 1200 - 460 * (t - 0.75) * 4
        g = [(x + r.uniform(-12, 12), y + r.uniform(-12, 12)) for _ in range(3)]
        d.stroke(g, 3, RUNE if runes_only else (30, 30, 32), smooth=False)
        if r.random() < 0.5: d.dot(x + r.uniform(-8, 8), y + r.uniform(-8, 8), 3, RUNE if runes_only else (30, 30, 32))


def board(d, seed=311):
    """SCP-003-1 on the tablet: chitin base, hair traces, fingernail chips (some painted), knuckle capacitors, toenail pins"""
    r = R(seed)
    d.fill([(300, 780), (780, 770), (790, 1150), (292, 1160)], CHITIN, smooth=False)
    for k in range(9): d.stroke([(310, 800 + k * 40), (780, 794 + k * 40)], 1.4, CHITIN_D, taper=False)   # growth rings
    d.light(oval=(470, 860, 200, 80), k=(1.3, 1.26, 1.18), blur=50)                              # the beetle-shell shine
    d.shade([(292, 1080), (790, 1080), (790, 1160), (292, 1160)], k=(0.74, 0.7, 0.66), blur=30)
    for k in range(26):                                                                         # hair traces at right angles
        x0, y0 = r.uniform(320, 760), r.uniform(800, 1130); col = HAIRB if k % 3 else HAIRA
        pts = [(x0, y0)]
        for _ in range(3):
            x0 += r.choice([-1, 1]) * r.uniform(30, 120) if r.random() < 0.5 else 0
            y0 += r.choice([-1, 1]) * r.uniform(30, 90) if pts[-1][0] == x0 else 0
            pts.append((min(max(x0, 310), 770), min(max(y0, 790), 1145)))
        d.stroke(pts, 1.6, col, smooth=False, taper=False)
        d.dot(*pts[-1], 2.6, col)
    chips = [(380, 840, 70, 50, None), (650, 840, 80, 56, RED_P), (390, 1080, 60, 44, PINK_P), (690, 1060, 64, 48, None),
             (560, 1100, 50, 36, RED_P), (330, 960, 40, 60, None)]
    for (cx, cy, w, h, paint) in chips:                                                         # fingernail chips, overlapping
        for j in range(int(w / 16)):
            for i in range(int(h / 16)):
                x, y = cx - w / 2 + j * 16 + (8 if i % 2 else 0), cy - h / 2 + i * 16
                col = paint if paint else NAIL
                d.fill([(x, y + 3), (x + 4, y), (x + 13, y), (x + 16, y + 3), (x + 16, y + 15), (x, y + 15)], col)
                d.stroke([(x + 2, y + 13), (x + 8, y + 15), (x + 14, y + 13)], 1.2, mix(col, (255, 240, 230), 0.4) if paint else NAIL_D)   # the cuticle
        if paint: d.dot(cx + w / 2 - 10, cy - h / 2 + 6, 5, NAIL)                                 # the polish chipped off
    for (x, y) in ((470, 830), (520, 1000), (740, 950), (350, 1130), (610, 900)):                # knuckle capacitors
        d.oval(x, y, 16, 12, mix(CHITIN, (200, 160, 140), 0.6)); d.stroke([(x - 8, y - 2), (x, y + 2), (x + 8, y - 2)], 1.4, NAIL_D)
    for row in ((320, 800, 12, 'h'), (320, 1140, 14, 'h'), (765, 820, 10, 'v')):                # toenail pins
        x0, y0, n, o = row
        for j in range(n):
            x, y = (x0 + j * 22, y0) if o == 'h' else (x0, y0 + j * 22)
            d.fill([(x, y), (x + 10, y), (x + 9, y + 8), (x + 1, y + 8)], mix(NAIL, (200, 190, 150), 0.4), smooth=False)
    for j in range(5):                                                                          # the processor: a square of nails
        for i in range(5):
            x, y = 490 + j * 22, 930 + i * 22
            d.fill([(x, y + 3), (x + 4, y), (x + 18, y), (x + 21, y + 3), (x + 21, y + 20), (x, y + 20)], mix(NAIL, (255, 230, 200), 0.2))
    d.stroke([(484, 924), (602, 924), (602, 1042), (484, 1042), (484, 924)], 3, CHITIN_D, smooth=False, taper=False)


def arms(d):
    """grown: five long arms of chitin and hair across the floor and up the walls, nail-scaled, finger tips"""
    r = R(321)
    for k, (ex, ey) in enumerate(((-120, 900), (40, 1960), (1200, 1700), (1180, 300), (700, -60))):
        sx, sy = 540, 1150
        pts = [(sx + (ex - sx) * t + math.sin(t * 5 + k) * 60 * t, sy + (ey - sy) * t + math.cos(t * 4 + k) * 50 * t) for t in [i / 10 for i in range(11)]]
        for i in range(10):
            w0, w1 = 70 * (1 - i / 11), 70 * (1 - (i + 1) / 11)
            d.capsule(pts[i], pts[i + 1], max(w0, 8), max(w1, 6), mix(CHITIN, CHITIN_D, i / 12))
        for i in range(1, 10):                                                                  # nail scales along it
            x, y = pts[i]; d.oval(x, y, 12 * (1 - i / 12), 9 * (1 - i / 12), NAIL)
        for i in range(10): d.stroke([pts[i], pts[i + 1]], 1.4, HAIRB)                             # a hair trace down its spine
        tx, ty = pts[-1]
        for f in range(4): d.capsule((tx, ty), (tx + r.uniform(-50, 50), ty + r.uniform(-50, 50)), 7, 4, CHITIN_D)   # finger tips


# ================================================================ sets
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
    p.dot(196, 330, 10, (150, 150, 160)); p.dot(196, 1640, 10, (150, 150, 160))

    def post(im, off):
        text_on(im, off, 470, 400, 'SCP-003', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 470, 500, 'BIOLOGICAL MOTHERBOARD', FONT_B, 38, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 600, 'Item #: SCP-003', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 386, 650, 'Object Class: Euclid', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 398, 700, 'Keep above 35 C', FONT_M, 30, (40, 36, 36), rot=1.6)
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    ph = Layer(24)
    ph.fill([(620, 540), (920, 528), (930, 900), (630, 912)], (240, 236, 226), smooth=False)
    ph.fill([(640, 556), (910, 546), (916, 860), (646, 870)], (26, 24, 24), smooth=False)
    T = TL(ph, 0.34, 778, 712, 540, 960); tablet(T); board(T)
    ph.shade([(640, 556), (910, 546), (916, 860), (646, 870)], k=(0.88, 0.82, 0.74), blur=8)
    ph.stroke([(690, 520), (690, 590)], 6, (150, 150, 160), taper=False); ph.stroke([(710, 520), (710, 580)], 4, (150, 150, 160), taper=False)
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = Image.new('RGBA', (1500, 420), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((20, 20, 1480, 400), 30, outline=(196, 26, 30, 235), width=22)
    dd.text((750, 130), 'KEEP ABOVE', font=ImageFont.truetype(FONT_I, 120), fill=(196, 26, 30, 235), anchor='mm')
    dd.text((750, 295), '35°C', font=ImageFont.truetype(FONT_I, 170), fill=(196, 26, 30, 235), anchor='mm')
    a = np.asarray(st).copy(); m = R(25).random(a.shape[:2]) < 0.12; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    st = Image.fromarray(a).rotate(10, Image.BICUBIC, expand=True)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1220 * SS - st.height // 2))
    return cv, pcs


@piece_set
def boardset():
    """ECU: the board on its tablet, filling the frame"""
    cv = background((20, 16, 14), (10, 8, 8), 31)
    pcs = {}
    t = Layer(32); T = TL(t, 1.45, 540, 960); tablet(T); pcs['tablet'] = (t, dict(rim_rgb=(90, 90, 96)))
    rn = Layer(33); tablet(TL(rn, 1.45, 540, 960), runes_only=True); pcs['runes'] = (rn, dict(cut=False, wash=0, pool=0))
    b = Layer(34); board(TL(b, 1.45, 540, 960)); pcs['board'] = (b, dict(rim_rgb=(220, 206, 160)))
    tw = Layer(35); T = TL(tw, 1.45, 540, 960)                                                    # a few loose hair traces that twitch
    for k, (x, y) in enumerate(((420, 900), (700, 1000), (600, 820))):
        T.stroke([(x, y), (x + 30, y - 10), (x + 50, y - 40)], 1.8, HAIRB)
    pcs['twitch'] = (tw, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def dial():
    """the generator's face: olive steel, 003-IX, a dial thermometer, the fan grille"""
    cv = background((30, 32, 26), (14, 14, 12), 41)
    pcs = {}
    g = Layer(42)
    g.fill([(40, 200), (1040, 200), (1040, 1720), (40, 1720)], OLIVE, smooth=False)
    for k in range(6): g.dot(80 + k * 184, 240, 10, (60, 66, 44)); g.dot(80 + k * 184, 1680, 10, (60, 66, 44))   # bolts
    g.oval(540, 760, 330, 330, (230, 226, 210)); g.oval(540, 760, 300, 300, (244, 240, 226))       # the dial
    for k in range(13):
        a = math.radians(-225 + k * 22.5); g.stroke([(540 + math.cos(a) * 250, 760 + math.sin(a) * 250), (540 + math.cos(a) * 290, 760 + math.sin(a) * 290)], 5, (30, 30, 30), taper=False)
    g.fill([(540 + math.cos(math.radians(a)) * 290, 760 + math.sin(math.radians(a)) * 290) for a in range(-225, -170, 5)] + [(540, 760)], (200, 60, 50))   # the cold zone
    for y in range(1180, 1640, 34): g.stroke([(160, y), (920, y)], 10, (40, 44, 30), taper=False)   # the fan grille
    g.light(oval=(400, 600, 300, 200), k=(1.2, 1.2, 1.16), blur=80)

    def post(im, off):
        for k, v in enumerate(range(0, 121, 10)):
            a = math.radians(-225 + k * 22.5); text_on(im, off, 540 + math.cos(a) * 205, 760 + math.sin(a) * 205, str(v), FONT_B, 30, (30, 30, 30))
        text_on(im, off, 540, 900, '°C', FONT_B, 40, (30, 30, 30)); text_on(im, off, 540, 1100, '003-IX', FONT_I, 110, (176, 30, 30, 230))
    pcs['gen'] = (g, dict(cut=False), post)
    n = Layer(43); n.stroke([(540, 760), (540, 500)], 12, (180, 24, 24)); n.oval(540, 760, 30, 30, (40, 40, 40)); pcs['needle'] = (n, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def incident():
    cv = background((26, 22, 20), (12, 10, 10), 51)
    pcs = {}
    p = Layer(52)                                                                                 # the incident photo
    p.fill([(120, 220), (960, 250), (950, 900), (110, 880)], (236, 232, 222), smooth=False)
    p.fill([(150, 250), (930, 276), (920, 820), (140, 800)], (30, 28, 26), smooth=False)
    T = TL(p, 0.42, 540, 560, 540, 960)
    T.fill([(-400, 400), (1500, 400), (1500, 1600), (-400, 1600)], (60, 58, 54), smooth=False)
    arms(T); tablet(T); board(T)
    for k in range(5):                                                                            # people held off the floor
        x = 120 + k * 200; y = 600 + (k % 2) * 200
        T.oval(x, y - 60, 26, 30, (24, 22, 22)); T.fill([(x - 30, y - 30), (x + 30, y - 30), (x + 24, y + 80), (x - 24, y + 80)], (24, 22, 22))
        T.stroke([(x - 30, y), (x - 70, y - 40)], 8, (24, 22, 22)); T.stroke([(x, y + 80), (x + 10, y + 160)], 8, (24, 22, 22))
    p.shade([(150, 250), (930, 276), (920, 820), (140, 800)], k=(0.86, 0.8, 0.72), blur=20)
    def post_photo(im, off):
        a = np.asarray(im).copy(); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; X, Y = (xx + off[0]) / SS, (yy + off[1]) / SS
        a[(X < 112) | (X > 958) | (Y < 222) | (Y > 898), 3] = 0; im.paste(Image.fromarray(a), (0, 0))
        text_on(im, off, 800, 860, '003-04', FONT_H, 40, (170, 30, 30))
    pcs['photo'] = (p, dict(rim_rgb=(220, 214, 200)), post_photo)
    q = Layer(53)                                                                                 # the interview page
    q.fill([(150, 960), (950, 940), (960, 1780), (160, 1800)], (222, 216, 196), smooth=False)

    def post(im, off):
        text_on(im, off, 540, 1020, 'INTERVIEW: DR. TILDA MOOSE', FONT_T, 30, (30, 28, 28), rot=1)
        for i, s in enumerate(('Q: What did it want?', 'A: To see what we could understand,', '   so she could understand us.', 'A: She didn\'t have time to finish', '   analysing us.')):
            text_on(im, off, 520, 1120 + i * 70, s, FONT_T, 30, (40, 36, 34), rot=1)
    pcs['page'] = (q, dict(rim_rgb=(200, 194, 176)), post)
    u = Layer(54); u.stroke([(240, 1354), (840, 1344)], 6, (190, 20, 20)); u.stroke([(240, 1424), (560, 1418)], 6, (190, 20, 20))   # underlined in red
    pcs['underline'] = (u, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def proc():
    cv = background((22, 22, 24), (10, 10, 12), 61)
    pcs = {}
    p = Layer(62); p.fill([(140, 260), (950, 240), (960, 1700), (150, 1720)], (226, 220, 204), smooth=False)
    T = TL(p, 0.5, 540, 760, 540, 960); tablet(T); board(T)
    hand(p, (430, 560), -40, 'open', 1.6, SKIN, side=1, view='back'); hand(p, (660, 560), 40, 'open', 1.6, SKIN, side=-1, view='back')
    p.stroke([(430, 520), (470, 690)], 3, (180, 30, 30)); p.stroke([(660, 520), (620, 690)], 3, (180, 30, 30))

    def post(im, off):
        text_on(im, off, 540, 330, 'EMERGENCY PROCEDURE 003-B', FONT_B, 40, (30, 28, 28))
        for i, s in enumerate(('In total power failure:', 'maintain skin contact with SCP-003-1.', 'Do not break contact.')):
            text_on(im, off, 540, 1080 + i * 60, s, FONT_M, 32, (40, 36, 34))
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    st = Image.new('RGBA', (1560, 420), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((20, 20, 1540, 400), 30, outline=(196, 26, 30, 235), width=22)
    dd.text((780, 130), 'SKIN CONTACT', font=ImageFont.truetype(FONT_I, 130), fill=(196, 26, 30, 235), anchor='mm')
    dd.text((780, 300), 'REQUIRED', font=ImageFont.truetype(FONT_I, 150), fill=(196, 26, 30, 235), anchor='mm')
    a = np.asarray(st).copy(); m = R(26).random(a.shape[:2]) < 0.12; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    st = Image.fromarray(a).rotate(-8, Image.BICUBIC, expand=True)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1460 * SS - st.height // 2))
    return cv, pcs


def room_walls(w):
    w.fill([(-20, -20), (1100, -20), (1100, 1350), (-20, 1350)], CONC_D, smooth=False)
    for i in range(7): w.stroke([(-20, 160 + i * 190), (1100, 160 + i * 190)], 2, (26, 26, 30), smooth=False, taper=False)
    w.fill([(-20, 1350), (1100, 1350), (1100, 1960), (-20, 1960)], CONC, smooth=False)
    for i in range(14): x = -60 + i * 90; w.fill([(x, 1380), (x + 44, 1380), (x + 70, 1430), (x + 26, 1430)], HAZ, smooth=False)
    w.fill([(60, 820), (300, 820), (300, 1350), (60, 1350)], OLIVE, smooth=False)                    # the generator, left
    w.oval(180, 960, 70, 70, (230, 226, 210)); w.stroke([(180, 960), (180, 900)], 5, (180, 24, 24))
    for y in range(1100, 1320, 22): w.stroke([(90, y), (270, y)], 6, (50, 56, 36), taper=False)
    w.stroke([(300, 1250), (420, 1300), (470, 1270)], 12, (20, 20, 22))                               # its cable to the table
    w.oval(860, 300, 70, 70, (220, 216, 204)); w.oval(860, 300, 60, 60, (240, 236, 226))            # the wall clock
    w.vgrad(0, 1960, (0.8, 0.8, 0.86), (1.0, 1.0, 1.0))


@piece_set
def room():
    """the containment room: the board on its tablet on a steel table, the generator, a clock; Haru at the table"""
    cv = background((22, 22, 26), (12, 12, 14), 71)
    pcs = {}
    w = Layer(72); room_walls(w); pcs['wall'] = (w, dict(cut=False))
    for i, (hh, mm) in enumerate(((3, 40), (4, 10), (4, 50))):                                      # clock hands
        c = Layer(73 + i); a1 = math.radians(hh * 30 + mm * 0.5 - 90); a2 = math.radians(mm * 6 - 90)
        c.stroke([(860, 300), (860 + math.cos(a1) * 34, 300 + math.sin(a1) * 34)], 5, (20, 20, 20)); c.stroke([(860, 300), (860 + math.cos(a2) * 52, 300 + math.sin(a2) * 52)], 3, (20, 20, 20))
        pcs['clock%d' % i] = (c, dict(cut=False, wash=0, pool=0))
    sh = Layer(80)                                                                                  # the rising shape: a 3 m woman, an outline
    sh.fill([(700, 1240), (690, 900), (640, 620), (660, 420), (720, 260), (800, 230), (880, 260), (930, 420), (940, 620), (900, 900), (890, 1240)], (40, 34, 26))
    sh.oval(800, 200, 70, 86, (44, 38, 30))
    for k in range(14): sh.stroke([(740 + k * 8, 160), (700 + k * 10, 600 + k * 30)], 2, HAIRB)
    sh.stroke([(690, 700), (560, 1000), (520, 1100)], 26, (40, 34, 26)); sh.stroke([(930, 700), (1020, 980)], 26, (40, 34, 26))
    sh.dot(780, 196, 6, (220, 220, 180)); sh.dot(824, 196, 6, (220, 220, 180))
    pcs['shape'] = (sh, dict(rim_rgb=(80, 70, 50)))
    a = Layer(81); arms(a); pcs['arms'] = (a, dict(rim_rgb=(200, 186, 140)))
    hb = rig_img(x=540, y=780, scale=0.62, sh_r=-40, el_r=-34, sh_l=40, el_l=34, hand_r='relaxed', hand_l='relaxed', face='wide')
    pcs['haru'] = hb                                                                                # Haru behind the table, gloved
    hn = rig_img(x=540, y=780, scale=0.62, sh_r=-28, el_r=-46, sh_l=40, el_l=34, hand_r='open', glove_r=False, hand_l='relaxed', face='shut')
    pcs['haru_touch'] = hn                                                                          # her bare right hand on the board
    tb = Layer(82)                                                                                  # the steel table, the tablet, the board
    tb.fill([(140, 1250), (940, 1250), (960, 1300), (120, 1300)], STEEL, smooth=False)
    tb.fill([(150, 1300), (930, 1300), (930, 1720), (150, 1720)], STEEL_D, smooth=False)               # the cabinet under it
    for k in range(3): tb.stroke([(170, 1380 + k * 110), (910, 1380 + k * 110)], 3, (44, 46, 50), taper=False)
    tb.fill([(470, 1420), (610, 1420), (610, 1450), (470, 1450)], (140, 144, 150), smooth=False)
    T = TL(tb, 0.62, 540, 1120, 540, 960); tablet(T); board(T)
    pcs['table'] = (tb, dict(rim_rgb=(120, 124, 130)))
    rn = Layer(83); tablet(TL(rn, 0.62, 540, 1120, 540, 960), runes_only=True); pcs['runes'] = (rn, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def face():
    """Haru's face, close, lit from below by the processor"""
    cv = background((16, 12, 10), (6, 4, 4), 91)
    pcs = {}
    for e in ('wide', 'shut'):
        pcs['h_' + e] = rig_img(x=540, y=1300, scale=1.9, face=e, sh_r=-10, sh_l=10)
    return cv, pcs


@piece_set
def handset():
    """ECU: her bare hand on the processor; the glove falling; hair traces crawling up her wrist"""
    cv = background((18, 14, 12), (8, 6, 6), 101)
    pcs = {}
    b = Layer(102); T = TL(b, 2.6, 540, 1250, 540, 980); tablet(T); board(T); pcs['board'] = (b, dict(cut=False))
    rn = Layer(103); tablet(TL(rn, 2.6, 540, 1250, 540, 980), runes_only=True); pcs['runes'] = (rn, dict(cut=False, wash=0, pool=0))
    h = Layer(104)
    from puppet import limb, COVER
    limb(h, (700, -60), (590, 900), 70, 60, COVER, cap0=False); h.stroke([(640, 840), (540, 900)], 6, (66, 68, 76))
    hand(h, (580, 960), 6, 'open', 4.2, SKIN, side=1, view='back')
    pcs['hand'] = (h, dict(rim_rgb=(220, 200, 180)))
    g = Layer(105); hand(g, (780, 600), -30, 'limp', 4.0, GLOVE, side=1, glove=True); pcs['glove'] = (g, dict(rim_rgb=(160, 90, 40)))
    tr = Layer(106)                                                                                 # hair traces crawling up the wrist
    r = R(107)
    for k in range(9):
        x = 520 + k * 16; pts = [(x, 1240)]
        for j in range(6): pts.append((pts[-1][0] + r.uniform(-14, 14), pts[-1][1] - 50))
        tr.stroke(pts, 2.6, HAIRB if k % 3 else HAIRA)
    pcs['traces'] = (tr, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def copy():
    """the full reveal: a perfect Haru standing at the board; the real Haru woven into an arm on the wall behind"""
    cv = background((20, 20, 24), (10, 10, 12), 111)
    pcs = {}
    w = Layer(112); room_walls(w); pcs['wall'] = (w, dict(cut=False))
    a = Layer(113); arms(a); pcs['arms'] = (a, dict(rim_rgb=(200, 186, 140)))

    def weave(cv2):                                                                                 # the real Haru: darkened, hair cables over her
        arr = np.asarray(cv2, np.float32); arr[..., :3] *= np.array((0.62, 0.58, 0.56)); cv2.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
        d = ImageDraw.Draw(cv2); r = R(114)
        for k in range(60):
            x = r.uniform(1300, 2000); d.line([(x, 0), (x + r.uniform(-200, 200), 3840)], fill=(30, 22, 18, 255), width=int(r.uniform(3, 8)))
        for k in range(40):                                                                         # over her mouth
            y = 860 + k * 6; d.line([(1450, y), (1830, y + r.uniform(-20, 20))], fill=(26, 18, 16, 255), width=4)
    pcs['real'] = rig_img(weave, x=820, y=470, scale=0.5, sh_r=-60, el_r=-20, sh_l=60, el_l=20, hand_r='limp', hand_l='limp', face='wide', glove_r=False)
    tb = Layer(115); tb.fill([(140, 1250), (940, 1250), (960, 1300), (120, 1300)], STEEL, smooth=False)
    T = TL(tb, 0.62, 540, 1120, 540, 960); tablet(T); board(T); pcs['table'] = (tb, dict(rim_rgb=(120, 124, 130)))

    def glass(cv2):                                                                                 # the copy: chips for nails, glassy eyes
        d = ImageDraw.Draw(cv2)
        for x in (1040 - 58, 1040 + 66): d.ellipse((x - 7, 962 - 7, x + 7, 962 + 7), fill=(255, 255, 255, 255))
    pcs['copy'] = rig_img(glass, x=520, y=640, scale=0.8, sh_r=-12, el_r=-8, sh_l=12, el_l=8, hand_r='relaxed', hand_l='relaxed', glove_r=False, glove_l=False, chips=True, face='wide')
    return cv, pcs


@piece_set
def door():
    """the steel door from outside: a small wired-glass window with the copy's face, the keypad; a guard's torch"""
    cv = background((14, 14, 18), (8, 8, 10), 121)
    pcs = {}
    d = Layer(122)
    d.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], CONC_D, smooth=False)
    d.fill([(200, 200), (880, 200), (880, 1800), (200, 1800)], STEEL, smooth=False)
    for k in range(4): d.stroke([(200, 600 + k * 360), (880, 600 + k * 360)], 4, STEEL_D, taper=False)
    for k in range(20): d.dot(220 + (k % 2) * 640, 240 + (k // 2) * 160, 7, (140, 144, 150))
    d.fill([(380, 420), (700, 420), (700, 760), (380, 760)], (20, 22, 26), smooth=False)               # the window
    d.fill([(920, 900), (1040, 900), (1040, 1120), (920, 1120)], (30, 30, 34), smooth=False)          # the keypad
    for k in range(9): d.oval(950 + (k % 3) * 30, 980 + (k // 3) * 36, 10, 10, (120, 120, 126))
    d.vgrad(0, 1960, (0.9, 0.9, 0.96), (0.7, 0.7, 0.74))
    pcs['door'] = (d, dict(cut=False), lambda im, off: text_on(im, off, 540, 1300, '003', FONT_I, 140, (200, 180, 60, 200)))
    def window_only(cv2):
        a = np.asarray(cv2).copy(); m = np.zeros(a.shape[:2], bool); m[840:1520, 760:1400] = True; a[~m, 3] = 0
        cv2.paste(Image.fromarray(a), (0, 0))
    pcs['face'] = rig_img(window_only, x=540, y=700, scale=0.85, face='wide', sh_r=-158, el_r=-14, sh_l=158, el_l=14, hand_r='open', hand_l='open', glove_r=False, glove_l=False, chips=True, view_r='palm', view_l='palm')
    gr = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); dg = ImageDraw.Draw(gr)                       # the window's wire mesh and frame, over her
    for x in range(760, 1400, 40): dg.line([(x, 840), (x, 1520)], fill=(150, 150, 156, 150), width=3)
    for y in range(840, 1520, 40): dg.line([(760, y), (1400, y)], fill=(150, 150, 156, 150), width=3)
    dg.rectangle((760, 840, 1400, 1520), outline=(70, 72, 78, 255), width=26)
    fr = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); df = ImageDraw.Draw(fr)                       # the door around the window, over her body
    df.rectangle((0, 0, 2160, 840), fill=(0, 0, 0, 0))
    pcs['mesh'] = ('img', gr.crop(gr.getbbox()), gr.getbbox()[:2])
    k1 = Layer(123); k1.oval(980, 940, 14, 10, (220, 30, 30)); pcs['key_red'] = (k1, dict(cut=False, wash=0, pool=0))
    k2 = Layer(124); k2.oval(980, 940, 14, 10, (40, 230, 90)); pcs['key_green'] = (k2, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def eyes():
    """the real Haru's eyes above the hair over her mouth"""
    cv = background((14, 12, 12), (6, 6, 6), 131)
    pcs = {}

    def weave(cv2):
        arr = np.asarray(cv2, np.float32); arr[..., :3] *= np.array((0.7, 0.66, 0.64)); cv2.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
        d = ImageDraw.Draw(cv2); r = R(132)
        for k in range(70):
            y = 2660 + k * 8; d.line([(560, y), (1600, y + r.uniform(-30, 30))], fill=(26, 18, 16, 255), width=int(r.uniform(4, 9)))
        for k in range(40):
            x = r.uniform(0, 2160); d.line([(x, 0), (x + r.uniform(-300, 300), 3840)], fill=(30, 22, 18, 255), width=int(r.uniform(4, 10)))
    pcs['face'] = rig_img(weave, x=540, y=1600, scale=2.4, face='wide')
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
