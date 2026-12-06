"""Cut-out pieces for SCP-001 THE GATE GUARDIAN (long-form, 16:9, 1920x1080), paper painter, 2x sprites.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The giant itself is in giant.py. Sets follow shotlist.txt:
  file     s01 s09 s13-16 s34 s39 s48 s53: desk, the 001 folder, warning page, stamps, ECG strip, redaction bar, signature
  scale    s12 s17: the danger scale (SAFE / EUCLID / KETER boxes, what is in each), the needle gauge
  site     s10 s11: a Foundation site at night, searchlights, lit cells; the 173 / 096 / 682 cards
  site0    s19 s42 s43 s49-53: the hut 10 km out (outside), the room inside, the O5 watcher, phone, locker, printer, paper
  line     s05 s24-29: the desert at the 1 km line, posts, tumbleweed, robot, drones, launcher, missile, blast, smoke"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import concepts as C                                                  # 1920x1080 canvas, the desert, gate, eyes
from paper import Layer, sprite, background, glow, put, R, INK, SS
ROOT = os.path.join(HERE, 'out', 'sprites')
FI, FC, FCB, FG = 'C:/Windows/Fonts/impact.ttf', 'C:/Windows/Fonts/cour.ttf', 'C:/Windows/Fonts/courbd.ttf', 'C:/Windows/Fonts/georgiab.ttf'
PAPER, MANILA, MANILA_D, RED = (226, 220, 204), (204, 170, 112), (160, 128, 80), (196, 26, 30)
GREEN, AMBER, KRED = (92, 140, 90), (204, 150, 62), (184, 56, 46)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    """pieces: name -> (Layer, sprite kwargs[, post(im, off)]) or ('img', RGBA at 2x, (ox, oy) at 2x)"""
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')); pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = sprite(v[0], **v[1])
            if len(v) > 2: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = [int(off[0]), int(off[1])]
        if not k.startswith('x_'): sheet.alpha_composite(im, (int(off[0]), int(off[1])))
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    graded(sheet.convert('RGB')).resize((960, 540), Image.LANCZOS).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def graded(im, vig=0.7, sepia=0.12, contrast=1.06):
    """the Shorts' finish (paper.finish): a little sepia, contrast, vignette, grain"""
    a = np.asarray(im, np.float32); H_, W_ = a.shape[:2]
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    a = a * (1 - sepia) + (lum[..., None] * np.array([1.06, 0.98, 0.84], np.float32)) * sepia
    a = (a - 128) * contrast + 128
    yy, xx = np.mgrid[0:H_, 0:W_]; v = np.hypot((xx - W_ / 2) / (W_ * 0.6), (yy - H_ / 2) / (H_ * 0.56))
    a *= (1 - vig * np.clip(v - 0.4, 0, 1) ** 1.2)[..., None]; a += R(5).normal(0, 2.5, (H_, W_, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))


def text_on(im, off, x, y, s, font, size, fill, rot=0, anchor='mm', stroke=0, sfill=None):
    """write on a finished sprite, at canvas coordinates (x, y)"""
    f = ImageFont.truetype(font, int(size * SS))
    t = Image.new('RGBA', (int(size * SS * (len(s) + 2)), int(size * SS * 2.4)), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    im.alpha_composite(t, (int(x * SS - off[0] - t.width / 2), int(y * SS - off[1] - t.height / 2)))


def stamp(lines, w, h, rgb=RED, rot=0, seed=0, size=None):
    """a rubber stamp in worn ink, at 2x: a rounded box, one or two lines of Impact"""
    W2, H2 = int(w * SS), int(h * SS); st = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((10, 10, W2 - 10, H2 - 10), int(H2 * 0.08), outline=rgb + (235,), width=max(6, int(H2 * 0.05)))
    n = len(lines); fs = size or int(H2 * 0.62 / n)
    for i, s in enumerate(lines):
        f = ImageFont.truetype(FI, fs)
        while dd.textlength(s, font=f) > W2 * 0.86 and fs > 10: fs -= 4; f = ImageFont.truetype(FI, fs)
        dd.text((W2 / 2, H2 * (i + 0.5) / n), s, font=f, fill=rgb + (235,), anchor='mm')
    a = np.asarray(st).copy(); m = R(seed + 90).random(a.shape[:2]) < 0.14; a[m, 3] = (a[m, 3] * 0.25).astype(np.uint8)
    return Image.fromarray(a).rotate(rot, Image.BICUBIC, expand=True)


def at(img, x, y): return (int(x * SS - img.width / 2), int(y * SS - img.height / 2))


def logo(l, x, y, r, rgb, bg):
    """the Foundation's mark: a ring broken by three arrows pointing in, a small circle in the middle"""
    l.oval(x, y, r, r, rgb); l.oval(x, y, r * 0.78, r * 0.78, bg)
    for k in range(3):
        a = -math.pi / 2 + k * 2 * math.pi / 3; ca, sa = math.cos(a), math.sin(a)
        P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
        l.fill([P(r * 1.12, -r * 0.13), P(r * 1.12, r * 0.13), P(r * 0.55, r * 0.13), P(r * 0.55, r * 0.26), P(r * 0.32, 0), P(r * 0.55, -r * 0.26), P(r * 0.55, -r * 0.13)], rgb, smooth=False)
    l.oval(x, y, r * 0.2, r * 0.2, rgb)


# ================================================================ file
@piece_set
def file():
    cv = background((40, 28, 22), (18, 12, 10), 21, blotch=0.25)        # a dark wooden desk under a lamp
    wd = Layer(20); r = R(20)
    for i in range(26): y = 40 * i + r.uniform(-6, 6); wd.stroke([(0, y), (640, y + r.uniform(-8, 8)), (1280, y + r.uniform(-8, 8)), (1920, y)], 1.4, (60, 42, 32), taper=False)
    put(cv, wd, cut=False, shadow=None, wash=0, pool=0)
    dk = Layer(19)
    dk.fill([(60, 160), (200, 160), (170, 60), (90, 60)], (150, 120, 60), smooth=False); dk.stroke([(130, 160), (220, 330)], 8, (110, 90, 50), taper=False)
    dk.oval(230, 350, 80, 30, (120, 96, 50))                                                            # the lamp
    dk.oval(1620, 300, 80, 80, (220, 214, 204)); dk.oval(1620, 300, 62, 62, (60, 36, 24)); dk.capsule((1690, 270), (1720, 330), 14, 14, (220, 214, 204))   # a mug of coffee
    dk.stroke([(1480, 880), (1700, 960)], 12, (30, 30, 34), taper=False); dk.stroke([(1690, 956), (1712, 964)], 5, (190, 170, 90), taper=False)   # a pen
    dk.fill([(1500, 560), (1760, 540), (1770, 600), (1510, 620)], (236, 230, 214), smooth=False)                                     # a loose sheet
    put(cv, dk, rim_rgb=(160, 140, 110))
    glow(cv, 960, 420, 760, (255, 214, 160), 0.35); glow(cv, 150, 170, 220, (255, 230, 170), 0.4)
    pcs = {}
    f = Layer(22)                                                     # the closed folder: manila, a red TOP SECRET band
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.fill([(1000, 460), (1300, 460), (1300, 520), (1000, 520)], (236, 230, 214), smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    f.stroke([(560, 194), (1360, 194)], 2, MANILA_D, taper=False)

    def post_folder(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220))
        text_on(im, off, 1150, 490, 'SCP-001', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72))
        text_on(im, off, 760, 880, 'O5 EYES ONLY', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_folder)
    lg = Layer(23); logo(lg, 760, 470, 90, (110, 84, 52), MANILA)
    pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))
    p = Layer(24)                                                     # the warning page (the text types itself in anim)
    p.fill([(600, 80), (1320, 70), (1330, 1010), (610, 1020)], PAPER, smooth=False)
    p.fill([(640, 120), (1290, 112), (1292, 210), (642, 218)], (150, 16, 20), smooth=False)
    for i in range(13):
        y = 300 + i * 52
        if i % 4 != 3: p.stroke([(660, y), (660 + R(25 + i).uniform(360, 600), y - 4)], 4, (120, 116, 110), taper=False)
    p.shade([(600, 800), (1330, 800), (1330, 1020), (600, 1020)], k=(0.84, 0.84, 0.86), blur=70)

    def post_page(im, off):
        text_on(im, off, 966, 166, 'WARNING', FI, 70, (250, 230, 220))
        text_on(im, off, 966, 250, 'LEVEL 5 CLEARANCE REQUIRED', FCB, 30, (150, 16, 20))
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post_page)
    e = Layer(26)                                                     # the ECG strip: pink grid paper (the line is drawn in anim)
    e.fill([(200, 860), (1720, 860), (1720, 1010), (200, 1010)], (240, 214, 214), smooth=False)
    for x in range(200, 1721, 24): e.stroke([(x, 862), (x, 1008)], 0.8 if x % 120 else 1.6, (220, 150, 150), taper=False)
    for y in range(862, 1009, 24): e.stroke([(202, y), (1718, y)], 0.8, (220, 150, 150), taper=False)
    pcs['ecg'] = (e, dict(rim_rgb=(200, 180, 180)))
    sg = Layer(27)                                                    # the author card: Dr Clef
    sg.fill([(1360, 640), (1760, 620), (1770, 820), (1370, 840)], PAPER, smooth=False)

    def post_sig(im, off):
        text_on(im, off, 1564, 690, 'Filed by:', FC, 26, (60, 56, 56), rot=2.5)
        text_on(im, off, 1566, 760, 'Dr. Clef', FG, 58, (30, 30, 60), rot=2.5)
    pcs['sig'] = (sg, dict(rim_rgb=(200, 194, 180)), post_sig)
    bar = Image.new('RGBA', (int(700 * SS), int(60 * SS)), (12, 10, 10, 250))
    pcs['bar'] = ('img', bar, at(bar, 960, 600))
    for nm, lines, w, h, rot, rgb, x, y in (('st_level5', ['LEVEL 5', 'CLEARANCE REQUIRED'], 760, 220, 8, RED, 960, 540),
                                            ('st_locked', ['LOCKED'], 520, 170, -10, RED, 960, 700),
                                            ('st_false', ['FALSE'], 360, 130, 14, RED, 400, 300),
                                            ('st_forbidden', ['ALL EXPERIMENTS', 'FORBIDDEN'], 780, 230, -6, RED, 960, 420),
                                            ('st_title', ['THE GATE GUARDIAN'], 820, 130, -2, (30, 26, 26), 960, 960)):
        im = stamp(lines, w, h, rgb, rot, seed=len(nm)); pcs[nm] = ('img', im, at(im, x, y))
    return cv, pcs


# ================================================================ scale
@piece_set
def scale():
    cv = background((18, 18, 22), (8, 8, 10), 31)
    pcs = {}
    for i, (nm, col, word) in enumerate((('safe', GREEN, 'SAFE'), ('euclid', AMBER, 'EUCLID'), ('keter', KRED, 'KETER'))):
        x = 420 + i * 540
        b = Layer(32 + i)                                             # an open-fronted steel box, its class on a plate under it
        b.fill([(x - 200, 260), (x + 200, 260), (x + 200, 700), (x - 200, 700)], (52, 52, 58), smooth=False)
        b.fill([(x - 176, 284), (x + 176, 284), (x + 176, 676), (x - 176, 676)], (20, 20, 24), smooth=False)
        for yy in (300, 660):
            for xx in (x - 186, x + 186): b.dot(xx, yy, 5, (90, 90, 96))
        b.fill([(x - 200, 740), (x + 200, 740), (x + 200, 830), (x - 200, 830)], col, smooth=False)

        def post(im, off, x=x, word=word): text_on(im, off, x, 786, word, FI, 66, (20, 18, 18))
        pcs['box_' + nm] = (b, dict(rim_rgb=(120, 120, 126)), post)
        ring = Layer(40 + i)                                          # the marker ring that lights round the box being named
        ring.stroke([(x - 222, 240), (x + 222, 240), (x + 222, 852), (x - 222, 852), (x - 222, 240)], 8, col, smooth=False, taper=False)
        pcs['ring_' + nm] = (ring, dict(cut=False, wash=0, pool=0))
    c = Layer(50)                                                     # SAFE: a plain cube that only rattles
    c.fill([(360, 520), (480, 520), (480, 640), (360, 640)], (150, 150, 140), smooth=False)
    c.fill([(360, 520), (390, 490), (510, 490), (480, 520)], (190, 190, 180), smooth=False)
    c.fill([(480, 520), (510, 490), (510, 610), (480, 640)], (110, 110, 104), smooth=False)
    pcs['cube'] = (c, dict(rim_rgb=(200, 200, 190)))
    s = Layer(51)                                                     # EUCLID: a shadow shape with one eye, half seen
    s.fill([(860, 660), (850, 520), (900, 430), (980, 420), (1040, 470), (1060, 560), (1030, 660)], (60, 50, 70))
    C.evil_eye(s, 965, 520, 1.6)
    pcs['shade'] = (s, dict(rim_rgb=(110, 90, 120)))
    k = Layer(52)                                                     # KETER: claws through the box wall
    for j in range(3):
        x0 = 1450 + j * 46
        k.fill([(x0, 700), (x0 + 30, 700), (x0 + 24, 560), (x0 + 6, 470), (x0 - 4, 560)], (40, 30, 30))
        k.fill([(x0 + 6, 470), (x0 - 8, 430), (x0 + 16, 470)], (220, 210, 190), smooth=False)
    pcs['claws'] = (k, dict(rim_rgb=(120, 60, 50)))
    g = Layer(53)                                                     # the gauge for "Euclid, maybe Keter": a half dial, three bands
    for i, (a0, a1, col) in enumerate(((180, 240, GREEN), (240, 300, AMBER), (300, 360, KRED))):
        pts = [(960 + 380 * math.cos(math.radians(a)), 900 + 380 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 20)]
        pts += [(960 + 260 * math.cos(math.radians(a)), 900 + 260 * math.sin(math.radians(a))) for a in np.linspace(a1, a0, 20)]
        g.fill(pts, col, smooth=False)
    g.fill([(560, 900), (1360, 900), (1360, 940), (560, 940)], (40, 40, 44), smooth=False)

    def post_g(im, off):
        for a, wd in ((210, 'SAFE'), (270, 'EUCLID'), (330, 'KETER')):
            text_on(im, off, 960 + 320 * math.cos(math.radians(a)), 900 + 320 * math.sin(math.radians(a)), wd, FI, 34, (20, 18, 18), rot=-(a - 270))
    pcs['x_gauge'] = (g, dict(rim_rgb=(120, 120, 126)), post_g)
    n = Layer(54)                                                     # the needle, pointing straight up; anim turns it round (960, 900)
    n.fill([(952, 900), (968, 900), (962, 540), (958, 540)], (240, 236, 226), smooth=False); n.dot(960, 900, 22, (200, 196, 186))
    pcs['x_needle'] = (n, dict(rim_rgb=(120, 120, 126)))
    return cv, pcs


# ================================================================ site
@piece_set
def site():
    cv = C.sky((6, 8, 16), (24, 24, 34), 61, stars=180)
    pcs = {}
    b = Layer(62); r = R(62)                                          # the facility: a long concrete block, towers, a fence
    b.fill([(-20, 1100), (-20, 520), (300, 520), (300, 440), (420, 440), (420, 520), (1500, 520), (1500, 400), (1640, 400), (1640, 520), (1940, 520), (1940, 1100)], (58, 60, 66), smooth=False)
    for x in range(0, 1920, 120): b.stroke([(x, 520), (x, 1100)], 1.2, (44, 46, 52), taper=False)
    for y in (640, 780): b.stroke([(0, y), (1920, y)], 1.2, (44, 46, 52), taper=False)
    b.fill([(-20, 1100), (-20, 900), (1940, 900), (1940, 1100)], (34, 34, 38), smooth=False)
    for x in range(-10, 1930, 34): b.stroke([(x, 900), (x, 820)], 2, (24, 24, 28), taper=False)
    b.stroke([(0, 826), (1920, 826)], 2.4, (24, 24, 28), taper=False); b.stroke([(0, 860), (1920, 860)], 2, (24, 24, 28), taper=False)
    for x in range(0, 1920, 20): b.stroke([(x, 818), (x + 10, 812), (x + 20, 818)], 1.4, (24, 24, 28))   # razor wire
    b.vgrad(400, 1100, (1.0, 1.0, 1.05), (0.55, 0.55, 0.6))
    put(cv, b, shadow=None, rim_rgb=(90, 92, 100), wash=0.1)
    wn = Layer(60); r2 = R(60)
    for row, y in enumerate((560, 600)):
        for x in range(460, 1480, 60):
            if r2.random() < 0.35: wn.fill([(x, y), (x + 26, y), (x + 26, y + 18), (x, y + 18)], (220, 200, 140), smooth=False)
    put(cv, wn, shadow=None, cut=False, wash=0.02, pool=0)
    tw = Layer(59)                                                     # a guard tower, a lamp in its cab
    for x0, x1 in ((1740, 1780), (1860, 1820)): tw.stroke([(x0, 900), (x1, 420)], 6, (24, 24, 28), taper=False)
    for y in range(460, 900, 90): tw.stroke([(1744, y), (1856, y + 80)], 3, (24, 24, 28), taper=False); tw.stroke([(1856, y), (1744, y + 80)], 3, (24, 24, 28), taper=False)
    tw.fill([(1740, 420), (1860, 420), (1860, 340), (1740, 340)], (40, 40, 46), smooth=False); tw.fill([(1730, 340), (1800, 300), (1870, 340)], (30, 30, 36), smooth=False)
    tw.fill([(1762, 400), (1838, 400), (1838, 360), (1762, 360)], (230, 210, 150), smooth=False)
    put(cv, tw, shadow=None, rim_rgb=(70, 72, 80))
    lg = Layer(63); logo(lg, 960, 600, 60, (210, 210, 214), (58, 60, 66)); put(cv, lg, shadow=None, cut=False, wash=0.05, pool=0)
    for i, (x, sil) in enumerate(((560, 'statue'), (1260, 'tall'), (760, 'lizard'))):
        w = Layer(64 + i)                                             # three lit cell windows, a shape in each
        y0 = 700 if i < 2 else 560
        w.fill([(x - 70, y0 - 50), (x + 70, y0 - 50), (x + 70, y0 + 50), (x - 70, y0 + 50)], (210, 200, 150), smooth=False)
        if sil == 'statue': w.oval(x, y0 - 18, 16, 20, (20, 18, 18)); w.fill([(x - 26, y0 + 50), (x - 20, y0 - 2), (x + 20, y0 - 2), (x + 26, y0 + 50)], (20, 18, 18), smooth=False)
        if sil == 'tall': w.oval(x, y0 - 30, 10, 14, (20, 18, 18)); w.fill([(x - 8, y0 + 50), (x - 10, y0 - 16), (x + 10, y0 - 16), (x + 8, y0 + 50)], (20, 18, 18), smooth=False); w.capsule((x - 10, y0 - 12), (x - 30, y0 + 46), 4, 3, (20, 18, 18)); w.capsule((x + 10, y0 - 12), (x + 30, y0 + 46), 4, 3, (20, 18, 18))
        if sil == 'lizard': w.fill([(x - 66, y0 + 50), (x - 40, y0 + 10), (x + 10, y0), (x + 50, y0 + 20), (x + 66, y0 + 50)], (20, 18, 18)); w.dot(x + 30, y0 + 16, 3, (230, 60, 40))
        for xx in range(x - 60, x + 70, 24): w.stroke([(xx, y0 - 50), (xx, y0 + 50)], 2, (40, 40, 44), taper=False)
        pcs[f'cell_{i}'] = (w, dict(rim_rgb=(90, 92, 100), shadow=None))
    for i, x in enumerate((340, 1580)):                               # the searchlight beams (anim sweeps them)
        sb = Layer(70 + i)
        sb.fill([(x - 8, 420), (x + 8, 420), (x + 220, -20), (x - 120, -20)], (210, 214, 230), smooth=False)
        pcs[f'beam_{i}'] = (sb, dict(cut=False, wash=0, pool=0))
    for i, (num, kind) in enumerate((('SCP-173', 'statue'), ('SCP-096', 'tall'), ('SCP-682', 'lizard'))):
        cd = Layer(80 + i); x = 420 + i * 540                         # the three cards that flip past (s11)
        cd.fill([(x - 180, 220), (x + 180, 220), (x + 180, 860), (x - 180, 860)], PAPER, smooth=False)
        cd.fill([(x - 150, 320), (x + 150, 320), (x + 150, 680), (x - 150, 680)], (20, 20, 24), smooth=False)
        if kind == 'statue':
            cd.oval(x, 420, 40, 48, (120, 116, 106)); cd.fill([(x - 80, 680), (x - 60, 470), (x + 60, 470), (x + 80, 680)], (120, 116, 106), smooth=False)
            cd.stroke([(x - 16, 410), (x - 4, 404)], 4, (190, 40, 40)); cd.stroke([(x + 4, 404), (x + 16, 410)], 4, (190, 40, 40))
        if kind == 'tall':
            cd.oval(x, 380, 24, 34, (220, 214, 206)); cd.fill([(x - 22, 680), (x - 26, 410), (x + 26, 410), (x + 22, 680)], (220, 214, 206), smooth=False)
            for k in (-1, 1): cd.capsule((x + k * 24, 420), (x + k * 70, 660), 9, 6, (220, 214, 206))
            cd.oval(x, 392, 9, 14, (20, 16, 16))
        if kind == 'lizard':
            cd.fill([(x - 150, 680), (x - 120, 560), (x - 40, 500), (x + 60, 500), (x + 140, 560), (x + 150, 680)], (70, 84, 60))
            for k in range(6): cd.fill([(x - 60 + k * 26, 504), (x - 48 + k * 26, 470), (x - 36 + k * 26, 504)], (220, 210, 190), smooth=False)
            cd.dot(x + 80, 540, 7, (230, 200, 40))

        def post(im, off, x=x, num=num, i=i):
            text_on(im, off, x, 270, num, FI, 54, (24, 22, 22))
            text_on(im, off, x, 760, 'Object Class:', FC, 28, (60, 56, 56))
            text_on(im, off, x, 810, ('EUCLID', 'EUCLID', 'KETER')[i], FI, 44, (AMBER, AMBER, KRED)[i])
        pcs[f'card_{i}'] = (cd, dict(rim_rgb=(200, 194, 180)), post)
    return cv, pcs


# ================================================================ site0
@piece_set
def site0():
    cv = C.sky((4, 6, 16), (30, 18, 22), 101, stars=260)
    glow(cv, 1700, 860, 220, (220, 60, 30), 0.35)                    # far away on the horizon: its red glow
    C.desert(cv, 102, lit=(0.9, 0.8, 0.78))
    pcs = {}
    h = Layer(103)                                                    # the hut: a low concrete box, a dish, an antenna, one lit window
    h.fill([(560, 880), (560, 650), (1100, 650), (1100, 880)], (88, 82, 76), smooth=False)
    h.fill([(540, 650), (1120, 650), (1120, 620), (540, 620)], (60, 56, 52), smooth=False)
    h.fill([(640, 720), (760, 720), (760, 800), (640, 800)], (240, 210, 140), smooth=False)
    h.fill([(900, 880), (900, 730), (980, 730), (980, 880)], (46, 42, 40), smooth=False)
    h.stroke([(1060, 620), (1060, 380)], 4, (40, 38, 36), taper=False)
    for y in (420, 470, 520): h.stroke([(1040, y), (1080, y)], 2, (40, 38, 36), taper=False)
    h.fill([(700, 620), (760, 560), (820, 620)], (70, 66, 62), smooth=False)                         # the telescope dome
    h.stroke([(760, 580), (860, 540)], 10, (50, 48, 46), taper=False)
    h.shade([(980, 650), (1100, 650), (1100, 880), (980, 880)], k=(0.6, 0.6, 0.66), blur=30)
    pcs['hut'] = (h, dict(rim_rgb=(120, 114, 108)))
    lt = Layer(104); lt.dot(1060, 378, 7, (255, 60, 40)); pcs['beacon'] = (lt, dict(cut=False, wash=0, pool=0))
    # inside: a separate plate-like piece (x_ = not on the outside sheet)
    ins = Layer(110)
    ins.fill([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], (52, 46, 42), smooth=False)
    ins.fill([(0, 800), (1920, 800), (1920, 1080), (0, 1080)], (36, 30, 28), smooth=False)
    ins.fill([(1200, 180), (1720, 180), (1720, 560), (1200, 560)], (14, 16, 30), smooth=False)        # the window, the desert at night
    ins.stroke([(1200, 180), (1720, 180), (1720, 560), (1200, 560), (1200, 180)], 10, (30, 26, 24), smooth=False, taper=False)
    ins.stroke([(1460, 180), (1460, 560)], 6, (30, 26, 24), taper=False)
    ins.dot(1600, 470, 10, (255, 90, 50))                                                              # the giant's glow, tiny
    ins.fill([(1180, 620), (1760, 620), (1760, 660), (1180, 660)], (70, 52, 40), smooth=False)        # the desk under the window
    ins.stroke([(1300, 620), (1300, 1000)], 10, (50, 38, 30), taper=False); ins.stroke([(1660, 620), (1660, 1000)], 10, (50, 38, 30), taper=False)
    ins.stroke([(1380, 520), (1520, 440)], 22, (40, 38, 36), taper=False); ins.stroke([(1380, 520), (1350, 620)], 4, (40, 38, 36), taper=False)   # telescope
    ins.stroke([(1380, 520), (1420, 620)], 4, (40, 38, 36), taper=False)
    for i, (x, kind) in enumerate(((300, 'cross'), (480, 'star'), (660, 'crescent'))):                # the wall: three signs of the faiths
        if kind == 'cross': ins.fill([(x - 8, 180), (x + 8, 180), (x + 8, 320), (x - 8, 320)], (150, 120, 80), smooth=False); ins.fill([(x - 46, 220), (x + 46, 220), (x + 46, 236), (x - 46, 236)], (150, 120, 80), smooth=False)
        if kind == 'star':
            for rot in (0, math.pi):
                ins.stroke([(x + 60 * math.sin(a + rot), 250 - 60 * math.cos(a + rot)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3, 0)], 7, (150, 120, 80), smooth=False, taper=False)
        if kind == 'crescent': ins.oval(x, 250, 60, 60, (150, 120, 80)); ins.oval(x + 24, 238, 52, 52, (52, 46, 42))
    for x in range(0, 1920, 90): ins.stroke([(x, 802), (x - 60, 1078)], 1.6, (26, 22, 20), taper=False)
    r3 = R(110)
    for _ in range(60): x, y = r3.uniform(20, 1900), r3.uniform(20, 780); ins.stroke([(x, y), (x + r3.uniform(10, 40), y + r3.uniform(-4, 4))], 1.0, (62, 56, 50))
    ins.fill([(820, 160), (1120, 160), (1120, 400), (820, 400)], (150, 110, 70), smooth=False)          # a cork board: photos of it, pinned
    for i, (x, y) in enumerate(((860, 190), (980, 210), (900, 290), (1030, 300))):
        ins.fill([(x, y), (x + 80, y), (x + 80, y + 70), (x, y + 70)], (230, 226, 214), smooth=False); ins.fill([(x + 8, y + 8), (x + 72, y + 8), (x + 72, y + 56), (x + 8, y + 56)], (40, 20, 20), smooth=False)
        ins.dot(x + 40, y + 34, 6, (255, 120, 60)); ins.dot(x + 40, y + 2, 4, (200, 30, 30))
    ins.stroke([(1700, 620), (1660, 520)], 5, (40, 38, 36), taper=False); ins.fill([(1620, 520), (1700, 520), (1680, 480), (1640, 480)], (60, 70, 60), smooth=False)   # a desk lamp
    ins.light(oval=(1660, 620, 160, 60), k=(1.5, 1.35, 1.1), blur=60)
    ins.light(oval=(1460, 380, 420, 260), k=(1.2, 1.15, 1.3), blur=120)
    ins.shade(oval=(200, 900, 600, 300), k=(0.6, 0.6, 0.65), blur=120)
    pcs['x_inside'] = (ins, dict(cut=False, shadow=None, wash=0.08))
    o = Layer(111)                                                    # the O5 watcher: a black silhouette in a chair (eyes and grin added after)
    o.fill([(900, 1000), (900, 760), (940, 640), (1000, 600), (1080, 600), (1140, 640), (1180, 760), (1180, 1000)], (10, 8, 10))
    o.oval(1040, 520, 66, 80, (10, 8, 10))
    o.capsule((1150, 660), (1270, 640), 26, 20, (10, 8, 10))                                            # one arm reaching to the telescope
    o.fill([(860, 1000), (860, 700), (900, 680), (900, 1000)], (40, 30, 26), smooth=False)               # the chair back

    def post_o5(im, off):
        d = ImageDraw.Draw(im); X = lambda x: x * SS - off[0]; Y = lambda y: y * SS - off[1]
        for k in (-1, 1): d.polygon([(X(1040 + k * 14), Y(508)), (X(1040 + k * 48), Y(496)), (X(1040 + k * 46), Y(506)), (X(1040 + k * 16), Y(514))], fill=(255, 255, 255, 255))
        d.arc((X(1000), Y(520), X(1080), Y(570)), 20, 160, fill=(255, 255, 255, 255), width=int(3 * SS))
    pcs['x_o5'] = (o, dict(rim_rgb=(60, 50, 50), shadow=(4, 6)), post_o5)
    ph = Layer(112)                                                   # the red phone
    ph.fill([(1200, 620), (1200, 580), (1290, 580), (1290, 620)], (170, 20, 20), smooth=False)
    ph.capsule((1196, 566), (1294, 566), 12, 12, (170, 20, 20))
    pcs['x_phone'] = (ph, dict(rim_rgb=(220, 80, 70)))
    lk = Layer(113)                                                   # the locker: supplies, water, three holy books
    lk.fill([(120, 360), (420, 360), (420, 1000), (120, 1000)], (70, 80, 70), smooth=False)
    for y in (520, 700, 860): lk.fill([(140, y), (400, y), (400, y + 10), (140, y)], (40, 44, 40), smooth=False)
    for i, c in enumerate(((120, 40, 40), (40, 60, 120), (40, 100, 60))): lk.fill([(160 + i * 50, 440), (200 + i * 50, 440), (200 + i * 50, 518), (160 + i * 50, 518)], c, smooth=False)
    for i in range(4): lk.fill([(160 + i * 56, 620), (204 + i * 56, 620), (204 + i * 56, 698), (160 + i * 56, 698)], (140, 170, 200), smooth=False)
    for i in range(3): lk.fill([(160 + i * 80, 790), (226 + i * 80, 790), (226 + i * 80, 858), (160 + i * 80, 858)], (150, 130, 80), smooth=False)
    pcs['x_locker'] = (lk, dict(rim_rgb=(110, 120, 110)))
    pr = Layer(114)                                                   # the printer on a side table
    pr.fill([(500, 700), (860, 700), (860, 820), (500, 820)], (200, 196, 186), smooth=False)
    pr.fill([(520, 680), (840, 680), (840, 700), (520, 700)], (60, 58, 56), smooth=False)
    pr.fill([(540, 760), (820, 760), (820, 776), (540, 776)], (40, 38, 36), smooth=False)
    pr.dot(830, 720, 6, (60, 220, 80))
    pr.fill([(480, 820), (880, 820), (880, 1000), (480, 1000)], (60, 46, 36), smooth=False)
    pcs['x_printer'] = (pr, dict(rim_rgb=(150, 146, 140)))
    pa = Layer(115)                                                   # the printout (lines typed in anim)
    pa.fill([(560, 380), (800, 380), (800, 700), (560, 700)], PAPER, smooth=False)

    def post_paper(im, off):
        for i in range(7): text_on(im, off, 680, 412 + i * 34, 'THE GATE IS OPEN', FCB, 20, (30, 28, 28))
        text_on(im, off, 760, 660, '2 0 4 1', FC, 18, (150, 16, 20))
    pcs['x_paper'] = (pa, dict(rim_rgb=(200, 194, 180)), post_paper)
    return cv, pcs


# ================================================================ line
@piece_set
def line():
    cv = C.sky((6, 2, 6), (48, 14, 12), 201, stars=200)
    glow(cv, 960, 860, 700, (200, 40, 20), 0.3)
    C.desert(cv, 202, lit=(1.1, 0.8, 0.7))
    pcs = {}
    p = Layer(203)                                                    # the row of 1 km posts, curving off into the dark
    for i in range(18):
        t = i / 17; x = 60 + t * 1800; y = 990 - math.sin(t * math.pi) * 60; s = 1.0 - 0.4 * math.sin(t * math.pi)
        p.fill([(x - 4 * s, y), (x + 4 * s, y), (x + 4 * s, y - 46 * s), (x - 4 * s, y - 46 * s)], (28, 22, 22), smooth=False)
        p.fill([(x - 4 * s, y - 46 * s), (x + 4 * s, y - 46 * s), (x + 4 * s, y - 34 * s), (x - 4 * s, y - 34 * s)], (200, 40, 30), smooth=False)
    pcs['posts'] = (p, dict(rim_rgb=(90, 70, 66), shadow=(3, 4)))
    tw = Layer(204); r = R(204)                                       # a tumbleweed (anim rolls it)
    for _ in range(40):
        a = r.uniform(0, 2 * math.pi); b = a + r.uniform(1, 3)
        tw.stroke([(300 + 40 * math.cos(a), 960 + 40 * math.sin(a)), (300 + r.uniform(-20, 20), 960 + r.uniform(-20, 20)), (300 + 40 * math.cos(b), 960 + 40 * math.sin(b))], 2, (150, 120, 80))
    pcs['tumbleweed'] = (tw, dict(cut=False, wash=0.05, pool=0))
    rb = Layer(205)                                                   # the robot: a tracked box with a camera mast
    rb.fill([(620, 960), (620, 900), (760, 900), (760, 960)], (180, 170, 110), smooth=False)
    rb.capsule((600, 972), (780, 972), 16, 16, (40, 38, 36))
    for x in range(610, 790, 22): rb.dot(x, 972, 6, (90, 88, 84))
    rb.stroke([(700, 900), (700, 840)], 5, (60, 58, 56), taper=False); rb.fill([(684, 840), (730, 840), (730, 816), (684, 816)], (60, 58, 56), smooth=False)
    rb.dot(722, 828, 6, (200, 40, 30))
    pcs['robot'] = (rb, dict(rim_rgb=(200, 190, 140)))
    dr = Layer(206)                                                   # one drone (anim makes a hundred)
    dr.fill([(940, 520), (980, 520), (984, 536), (936, 536)], (50, 50, 56), smooth=False)
    for k in (-1, 1): dr.stroke([(960, 528), (960 + k * 44, 516)], 3, (50, 50, 56), taper=False); dr.stroke([(960 + k * 44 - 18, 512), (960 + k * 44 + 18, 512)], 2, (140, 140, 150), taper=False)
    dr.dot(960, 540, 3, (255, 60, 40))
    pcs['drone'] = (dr, dict(rim_rgb=(110, 110, 120), shadow=None))
    ln = Layer(207)                                                   # the launcher truck, three km back
    ln.fill([(1340, 990), (1340, 930), (1580, 930), (1580, 990)], (70, 74, 60), smooth=False)
    ln.fill([(1580, 990), (1580, 940), (1640, 940), (1660, 965), (1660, 990)], (70, 74, 60), smooth=False)
    for x in (1380, 1460, 1540, 1620): ln.oval(x, 994, 18, 18, (24, 22, 22))
    ln.fill([(1380, 930), (1400, 912), (1560, 860), (1570, 880), (1410, 934)], (90, 94, 78), smooth=False)
    pcs['launcher'] = (ln, dict(rim_rgb=(120, 124, 110)))
    ms = Layer(208)                                                   # the missile (anim flies it, stops it, turns it)
    ms.fill([(860, 540), (1040, 540), (1080, 550), (1040, 560), (860, 560)], (210, 210, 204), smooth=False)
    ms.fill([(860, 540), (840, 524), (880, 540)], (160, 40, 30), smooth=False); ms.fill([(860, 560), (840, 576), (880, 560)], (160, 40, 30), smooth=False)
    ms.fill([(860, 544), (820, 550), (860, 556)], (255, 180, 80), smooth=False)
    pcs['missile'] = (ms, dict(rim_rgb=(230, 230, 224), shadow=None))
    bl = Layer(209); r = R(209)                                       # the blast: a ragged fireball
    pts = [(1460 + (110 + r.uniform(-30, 40)) * math.cos(a), 880 + (90 + r.uniform(-30, 40)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    bl.fill(pts, (255, 140, 40)); bl.oval(1460, 890, 60, 50, (255, 230, 150))
    pcs['blast'] = (bl, dict(cut=False, wash=0.03, pool=0.1))
    sm = Layer(210)                                                   # a column of smoke
    for i in range(9): sm.oval(1460 + r.uniform(-30, 30) + i * 8, 860 - i * 60, 70 + i * 10, 50 + i * 6, (56, 50, 52))
    pcs['smoke'] = (sm, dict(cut=False, wash=0.1, pool=0.2))
    sc = Layer(211)                                                   # the scorched wheel left at the line
    sc.oval(700, 990, 26, 26, (20, 16, 16)); sc.oval(700, 990, 10, 10, (60, 50, 46))
    pcs['scorch'] = (sc, dict(rim_rgb=(60, 50, 46)))
    mp = Layer(212)                                                   # top-down map card for "one rule" (s24): sand, a circle, 1 KM
    mp.fill([(460, 120), (1460, 120), (1460, 960), (460, 960)], (196, 170, 120), smooth=False)
    for _ in range(40): x, y = r.uniform(480, 1440), r.uniform(140, 940); mp.stroke([(x, y), (x + 40, y + r.uniform(-4, 4))], 1.2, (170, 140, 96))
    mp.dot(960, 540, 10, (40, 30, 30))

    def post_map(im, off):
        d = ImageDraw.Draw(im); X = lambda x: x * SS - off[0]; Y = lambda y: y * SS - off[1]
        d.ellipse((X(660), Y(240), X(1260), Y(840)), outline=(200, 30, 30, 255), width=int(6 * SS))
        text_on(im, off, 1180, 270, '1 KM', FI, 56, (200, 30, 30))
    pcs['x_map'] = (mp, dict(rim_rgb=(220, 200, 160)), post_map)
    return cv, pcs


# ================================================================ people (batch 2): puppets in the Shorts' style (folk.py)
from folk import Man, SKIN_O
FATIGUE = dict(shirt=(96, 100, 80), shirt_d=(66, 70, 56), pants=(86, 88, 72), pants_d=(60, 62, 50))
ORANGE = dict(shirt=(190, 104, 50), shirt_d=(140, 72, 34), pants=(182, 98, 46), pants_d=(132, 68, 30))
WALK = (dict(hip_r=-9, kn_r=10, hip_l=6, kn_l=-2, sh_r=-18, sh_l=6), dict(hip_r=-6, kn_r=2, hip_l=9, kn_l=-10, sh_r=-6, sh_l=18))


def man_piece(x, y, k, seed, post=None, **pose):
    l = Layer(seed); Man(x, y, k, **pose).draw(l)
    return (l, dict(rim_rgb=(170, 160, 150), shadow=(4, 6))) + ((post,) if post else ())


def desert_night(seed):
    """the same night as the Shorts: dark blue-black sky, a red glow low where the giant is, dark dunes"""
    cv = C.sky((6, 8, 20), (40, 30, 30), seed, stars=200); glow(cv, 1500, 880, 520, (200, 50, 30), 0.3)
    C.desert(cv, seed + 1, lit=(0.95, 0.85, 0.8)); return cv


@piece_set
def people():
    cv = desert_night(301)
    pcs = {}
    pcs['soldier'] = man_piece(560, 470, 0.34, 303, hair='helmet', **FATIGUE)
    pcs['x_soldier_blank'] = man_piece(560, 470, 0.34, 304, hair='helmet', face='blank', **FATIGUE)
    for i, w in enumerate(WALK): pcs[f'x_soldier_back_{i}'] = man_piece(560, 470, 0.34, 305 + i, hair='helmet', back=True, **FATIGUE, **w)
    tag = lambda im, off: text_on(im, off, 1300, 470 + 0.34 * 200, 'D-9341', FCB, 16, (40, 30, 24))
    pcs['dclass'] = man_piece(1300, 470, 0.34, 307, tag, face='afraid', **ORANGE)
    for i, w in enumerate(WALK): pcs[f'x_dclass_walk_{i}'] = man_piece(1300, 470, 0.34, 308 + i, tag, face='stern', **ORANGE, **w)
    t = Layer(310)                                                     # the research tent, guy ropes, lamps strung along the ridge
    t.fill([(200, 1000), (420, 640), (1500, 640), (1720, 1000)], (150, 140, 110), smooth=False)
    t.fill([(200, 1000), (420, 640), (500, 1000)], (120, 112, 88), smooth=False); t.fill([(860, 1000), (900, 760), (1020, 760), (1060, 1000)], (40, 34, 30), smooth=False)
    for x in range(520, 1420, 150): t.stroke([(x, 650), (x - 40, 996)], 1.6, (120, 112, 88))
    t.stroke([(420, 640), (1500, 640)], 4, (90, 84, 66), taper=False)
    for x0, x1 in ((420, 120), (1500, 1820)): t.stroke([(x0, 640), (x1, 1000)], 1.6, (110, 100, 80))
    t.shade([(1100, 640), (1500, 640), (1720, 1000), (1100, 1000)], k=(0.75, 0.74, 0.78), blur=60)
    t.hatch([(1200, 640), (1500, 640), (1720, 1000), (1200, 1000)], strength=0.2, seed=2)
    pcs['x_tent'] = (t, dict(rim_rgb=(180, 170, 140)))
    for i in range(6):
        lm = Layer(311 + i); x = 480 + i * 190; lm.dot(x, 620, 14, (255, 220, 140)); lm.stroke([(x, 600), (x, 606)], 3, (60, 56, 50))
        pcs[f'x_lamp_{i}'] = (lm, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def founder():
    """sepia, long ago: the Founder kneeling, an arm raised to the sky; his hand drawing the mark on parchment"""
    cv = background((150, 120, 84), (70, 52, 36), 401, blotch=0.08)
    pcs = {}
    robe = dict(robe=(110, 86, 62), hair='hood', beard=(220, 214, 200), skin=SKIN_O, kneel=True)
    pcs['founder'] = man_piece(700, 560, 0.4, 402, face='afraid', look=(0, -1), sh_r=-160, el_r=6, hand_r='open', **robe)
    pcs['x_founder_up'] = man_piece(700, 560, 0.4, 403, face='stern', look=(0, -1), sh_r=-10, sh_l=10, **robe)
    pa = Layer(404)
    pa.fill([(1100, 300), (1700, 280), (1720, 800), (1110, 820)], (226, 206, 160))
    logo(pa, 1410, 550, 150, (70, 46, 30), (226, 206, 160))
    pa.shade([(1100, 640), (1720, 640), (1720, 820), (1100, 820)], k=(0.84, 0.82, 0.8), blur=50)
    pcs['x_parchment'] = (pa, dict(rim_rgb=(240, 220, 180)))
    q = Layer(405); q.stroke([(1500, 700), (1640, 420)], 6, (60, 44, 30)); q.fill([(1640, 420), (1700, 300), (1660, 330), (1610, 430)], (230, 226, 216))
    pcs['x_quill'] = (q, dict(rim_rgb=(200, 180, 150)))
    return cv, pcs


@piece_set
def brothers():
    cv = background((40, 34, 32), (16, 14, 14), 501)
    pcs = {}
    able = dict(shirt=(70, 56, 52), shirt_d=(44, 34, 32), pants=(56, 46, 44), pants_d=(38, 30, 28), hair='long', hair_c=(30, 22, 20), skin=SKIN_O)

    def chains_blades(im, off, x=560, k=0.36):
        d = ImageDraw.Draw(im); X = lambda v: v * SS - off[0]; Y = lambda v: v * SS - off[1]
        for i in range(14):                                             # a chain across his chest
            cx, cy = x - 120 * k + i * 18 * k, 400 + 150 * k + i * 22 * k
            d.ellipse((X(cx - 8 * k), Y(cy - 5 * k), X(cx + 8 * k), Y(cy + 5 * k)), outline=(150, 150, 156, 255), width=int(3 * k * SS))
    pcs['able'] = man_piece(560, 400, 0.36, 502, chains_blades, face='grin', hand_r='fist', hand_l='fist', **able)
    bl = Layer(503)                                                    # two blades held point down
    for kk in (-1, 1):
        x0 = 560 + kk * (130 + 10) * 0.36 * 1.0 + kk * 26; y0 = 400 + 0.36 * (70 + 310 + 285)
        bl.fill([(x0 - 8, y0), (x0 + 8, y0), (x0 + 4, y0 + 240), (x0, y0 + 270), (x0 - 4, y0 + 240)], (210, 214, 224), smooth=False)
        bl.stroke([(x0, y0 + 10), (x0, y0 + 230)], 1.4, (150, 154, 166))
    pcs['blades'] = (bl, dict(rim_rgb=(230, 230, 240), shadow=(3, 5)))
    pcs['x_able_sit'] = man_piece(560, 560, 0.36, 504, back=True, kneel=True, robe=(70, 56, 52), **{k_: v for k_, v in able.items() if k_ not in ('robe',)})
    cain = dict(robe=(190, 182, 164), face='calm', mark=True, skin=(190, 154, 126), hair='short', hair_c=(40, 30, 26))
    pcs['cain'] = man_piece(1340, 400, 0.36, 505, **cain)
    for i, w in enumerate(WALK): pcs[f'x_cain_walk_{i}'] = man_piece(1340, 400, 0.36, 506 + i, **cain, **{k_: v for k_, v in w.items() if k_.startswith('sh')})
    pcs['x_cain_afraid'] = man_piece(1340, 400, 0.36, 508, **dict(cain, face='afraid'))
    for nm, x, num in (('tag_able', 560, 'SCP-076'), ('tag_cain', 1340, 'SCP-073')):
        tg = Layer(510 + len(nm)); tg.fill([(x - 120, 120), (x + 120, 120), (x + 120, 190), (x - 120, 190)], PAPER, smooth=False)

        def post(im, off, x=x, num=num): text_on(im, off, x, 155, num, FI, 46, (30, 26, 26))
        pcs[nm] = (tg, dict(rim_rgb=(200, 194, 180)), post)
    return cv, pcs


@piece_set
def garden():
    cv = background((20, 30, 22), (8, 12, 10), 601)
    pcs = {}
    ph = Layer(602); r = R(602)                                         # the long-range photo: grainy green-grey, a garden through a gate
    ph.fill([(360, 120), (1560, 120), (1560, 960), (360, 960)], (236, 232, 222), smooth=False)
    ph.fill([(400, 160), (1520, 160), (1520, 860), (400, 860)], (60, 76, 64), smooth=False)
    for i in range(9):
        x = 460 + i * 128 + r.uniform(-20, 20); y = 700 + r.uniform(-30, 30)
        ph.stroke([(x, 860), (x, y)], 6, (40, 46, 36), taper=False); ph.oval(x, y - 40, 60 + r.uniform(-10, 20), 50, (70, 110, 70))
        for _ in range(4): ph.dot(x + r.uniform(-40, 40), y - 40 + r.uniform(-30, 30), 5, (200, 160, 80))
    for x in (760, 1180):                                               # shapes like the giant among the trees
        ph.fill([(x - 26, 860), (x - 14, 560), (x + 14, 560), (x + 26, 860)], (210, 214, 200), smooth=False); ph.oval(x, 540, 14, 18, (210, 214, 200))
        for k in (-1, 1): ph.fill([(x, 580), (x + k * 120, 470), (x + k * 90, 620)], (200, 204, 190))
    ph.oval(960, 640, 70, 60, (70, 110, 70)); ph.stroke([(960, 860), (960, 680)], 8, (40, 46, 36), taper=False)                    # the one tree
    for _ in range(3000): x, y = r.uniform(400, 1520), r.uniform(160, 860); ph.dot(x, y, 0.8, (30, 36, 30) if r.random() < 0.5 else (140, 150, 136))
    pcs['photo'] = (ph, dict(rim_rgb=(220, 216, 206)))
    fr = Layer(603)                                                    # its fruit (anim scribbles it out)
    for x, y in ((940, 630), (978, 650), (956, 600)): fr.oval(x, y, 10, 11, (220, 60, 40))
    pcs['fruit'] = (fr, dict(cut=False, wash=0, pool=0))
    sc = Layer(604)                                                    # the censor's scribble over it
    for i in range(14): sc.stroke([(910 + (i % 2) * 90, 580 + i * 6), (1000 - (i % 2) * 90, 590 + i * 6)], 7, (12, 10, 10), taper=False)
    pcs['scribble'] = (sc, dict(cut=False, wash=0, pool=0))
    tb = Layer(605); r = R(605)                                        # the clay tablet and the scroll
    tb.fill([(300, 220), (820, 200), (840, 880), (320, 900)], (170, 130, 90))
    for row in range(14):
        for col in range(10): x, y = 350 + col * 46 + r.uniform(-4, 4), 260 + row * 44; tb.fill([(x, y), (x + 16, y + 6), (x, y + 14)], (110, 80, 54), smooth=False)
    tb.fill([(1000, 260), (1660, 240), (1680, 860), (1020, 880)], (220, 200, 160), smooth=False)
    for k in (0, 1): tb.capsule((1000 + k * 680, 236 + k * -10), (1020 + k * 660, 890 + k * -10), 26, 26, (180, 160, 120))
    for row in range(13): tb.stroke([(1640, 300 + row * 42), (1060 + r.uniform(0, 160), 304 + row * 42)], 3, (70, 56, 40))
    pcs['x_texts'] = (tb, dict(rim_rgb=(220, 200, 160)))
    bar = Image.new('RGBA', (int(380 * SS), int(50 * SS)), (12, 10, 10, 250)); pcs['x_bar'] = ('img', bar, at(bar, 1340, 560))
    en = Layer(606)                                                    # the old engraving: rivers, a garden, a guard with a flaming sword
    en.fill([(240, 100), (1680, 100), (1680, 980), (240, 980)], (230, 220, 196), smooth=False)
    for k, x0 in ((-1, 420), (1, 1500)): en.stroke([(x0 + k * 40 * math.sin(i), 980 - i * 60) for i in range(14)], 8, (60, 54, 46))
    for i in range(7): x = 620 + i * 110; en.stroke([(x, 860), (x, 700)], 4, (40, 36, 30)); en.oval(x, 670, 46, 40, (230, 220, 196)); en.hatch(oval=(x, 670, 46, 40), gap=5, strength=0.6, seed=i)
    en.fill([(940, 860), (950, 560), (970, 560), (980, 860)], (40, 36, 30), smooth=False); en.oval(960, 540, 14, 16, (40, 36, 30))
    for k in (-1, 1): en.fill([(960, 580), (960 + k * 140, 450), (960 + k * 110, 620)], (40, 36, 30))
    en.stroke([(1000, 560), (1000, 860)], 3, (40, 36, 30))
    for i in range(6): en.stroke([(1000, 560 + i * 50), (1000 + 14 * (-1) ** i, 540 + i * 50)], 2, (40, 36, 30))
    pcs['x_engraving'] = (en, dict(rim_rgb=(240, 230, 210)))
    return cv, pcs


@piece_set
def worldmap():
    cv = background((10, 14, 20), (4, 6, 10), 701)
    pcs = {}
    m = Layer(702); r = R(702)                                         # a rough world map, land as dark green blobs (not to survey standard)
    for (x, y, rx, ry) in ((520, 360, 220, 140), (600, 620, 120, 200), (980, 360, 200, 120), (1020, 600, 140, 180), (1360, 380, 300, 160), (1520, 780, 120, 80)):
        m.fill([(x + rx * (0.8 + 0.3 * r.random()) * math.cos(a), y + ry * (0.8 + 0.3 * r.random()) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], (40, 60, 50))
    for x in range(0, 1920, 120): m.stroke([(x, 80), (x, 1000)], 0.8, (30, 44, 40), taper=False)
    for y in range(80, 1000, 120): m.stroke([(0, y), (1920, y)], 0.8, (30, 44, 40), taper=False)
    pcs['map'] = (m, dict(cut=False, shadow=None, wash=0.05))
    dots = [(r.uniform(320, 1680), r.uniform(240, 860)) for _ in range(40)]
    json.dump(dots, open(os.path.join(HERE, 'out', 'sites.json'), 'w'))
    dd = Layer(703)
    for x, y in dots: dd.dot(x, y, 6, (230, 30, 30))
    pcs['dots'] = (dd, dict(cut=False, wash=0, pool=0))
    return cv, pcs


@piece_set
def cards():
    """title and chapter cards, the RULE card, the 300 m scale (s20)"""
    cv = background((12, 10, 10), (4, 4, 4), 801)
    pcs = {}
    for i, t in enumerate(('THE LOCKED FILE', 'THE GIANT', 'THE LINE', 'THE VOICE', 'THE GARDEN', 'THE BROTHERS', 'THE MESSAGE')):
        im = Image.new('RGBA', (int(1400 * SS), int(300 * SS)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((im.width / 2, im.height * 0.3), f'CHAPTER {i + 1}', font=ImageFont.truetype(FCB, int(44 * SS)), fill=(180, 30, 30, 255), anchor='mm')
        d.text((im.width / 2, im.height * 0.68), t, font=ImageFont.truetype(FI, int(120 * SS)), fill=(236, 230, 216, 255), anchor='mm')
        pcs[f'x_ch{i + 1}'] = ('img', im, at(im, 960, 540))
    im = Image.new('RGBA', (int(1600 * SS), int(420 * SS)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width / 2, im.height * 0.28), 'SCP-001', font=ImageFont.truetype(FI, int(180 * SS)), fill=(210, 30, 30, 255), anchor='mm')
    d.text((im.width / 2, im.height * 0.75), 'THE GATE GUARDIAN', font=ImageFont.truetype(FI, int(100 * SS)), fill=(236, 230, 216, 255), anchor='mm')
    pcs['title'] = ('img', im, at(im, 960, 540))
    rl = stamp(['RULE 001', 'NEVER WALK TO THE GATE'], 1100, 320, (220, 36, 36), 0, seed=3); pcs['x_rule'] = ('img', rl, at(rl, 960, 540))
    sb = Layer(802)                                                    # the 300 m scale bar and an Eiffel tower outline (324 m) beside it
    sb.stroke([(1500, 940), (1500, 160)], 6, (236, 230, 216), taper=False)
    for y in range(160, 941, 78): sb.stroke([(1480, y), (1520, y)], 3, (236, 230, 216), taper=False)
    ex = 1700
    sb.stroke([(ex - 90, 940), (ex - 30, 600), (ex - 8, 300), (ex, 200), (ex + 8, 300), (ex + 30, 600), (ex + 90, 940)], 4, (150, 150, 160), smooth=False, taper=False)
    sb.stroke([(ex - 60, 760), (ex + 60, 760)], 3, (150, 150, 160), taper=False); sb.stroke([(ex - 34, 560), (ex + 34, 560)], 3, (150, 150, 160), taper=False)

    def post_sb(im, off):
        text_on(im, off, 1420, 160, '300 m', FI, 40, (236, 230, 216)); text_on(im, off, 1700, 980, 'Eiffel Tower', FC, 24, (150, 150, 160))
    pcs['x_scalebar'] = (sb, dict(cut=False, wash=0, pool=0), post_sb)
    return cv, pcs


if __name__ == '__main__':
    pick = sys.argv[1:] or list(SETS)
    for n in pick:
        print('set', n); cv, pcs = SETS[n](); save(n, cv, pcs)
