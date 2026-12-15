"""Cut-out sets for SCP-007 THE ABDOMINAL PLANET (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-6.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The man, his hollow, the cell, the chess table, the DENIED forms, the danger scale, the telescope hill and the monitors are the
Short's designs ("They Want Out", planet/art/sets.py), redrawn at 16:9. The planet itself is painted live in anim.py
(planet/art/planet.py). No Haru: the doctor is a folk Man (woman, long hair, white lab coat).
  hall      a dark hall: the sealed steel cube, its door, two guards
  room      his cell: bed, lamp, shelf (books, a record player and a plant appear), camera dome, steel door; him at the chess
            table; his arms (resting / waving / shrugging), the queen, an apple; the doctor from behind in the foreground
  portrait  him standing against a height chart; the shirt flap over his middle (lifts away); his arms (down / shrug); the apple
  file      the desk: folder, the page with the danger scale and his photo, the psych sheet, the records search, the numbers sheet,
            the request forms, the weekly log, the recommendation, the blank page; highlights, circles, ticks and stamps
  scope     his torso on a clinic chair, the microscope on its arm over the hollow, the doctor's gloved hand on the knob
  views     what the eyepiece sees (full frames, masked round in anim): microbes, the sea with a ship and a walled town, the
            other species' domed town, a field of swords, their night sky over the telescope hill (flat / pointed up)
  space     black with stars (the planet alone, painted live)
  control   the site's control room: a wall of 18 monitors and a desk
  faces     close-ups: the doctor (calm / afraid / lit by screens), her notebook hand
  office    a dark office: the records terminal (its screen drawn live)
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')
A1 = os.path.join(HOR, 'scp001_long', 'art'); sys.path.insert(0, A1)
import concepts as C                                                   # sets the 1920x1080 canvas
import paper
from paper import Layer, sprite, background, glow, put, R, INK, SS
from folk import Man


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S1 = _load('sets001', os.path.join(A1, 'sets.py'))                     # episode 1's helpers: text_on, stamp, logo, graded, the desk
paper.W, paper.H = 1920, 1080; paper.WS, paper.HS = paper.W * paper.SS, paper.H * paper.SS
from puppet import hand, limb, SKIN
text_on, stamp, logo, graded, at = S1.text_on, S1.stamp, S1.logo, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
ROOT = os.path.join(HERE, 'out', 'sprites')
SETS = {}
NONE = dict(shadow=None, cut=False, wash=0, pool=0)
CK = dict(rim_rgb=(200, 194, 180), shadow=(8, 12))
FB = 'C:/Windows/Fonts/arialbd.ttf'; FH = 'C:/Windows/Fonts/segoepr.ttf'
STEEL = (96, 100, 106); STEEL_D = (52, 54, 60); STEEL_L = (150, 154, 160)
SKIN_M = (232, 206, 186); SKIN_MD = (180, 146, 126); HAIR = (96, 64, 40); SHIRT = (236, 236, 230); SHIRT_D = (190, 190, 186)
SCALE_C = [('SAFE', (60, 170, 80)), ('EUCLID', (235, 160, 30)), ('KETER', (210, 40, 40))]
GUARD = dict(shirt=(60, 66, 74), shirt_d=(42, 46, 52), pants=(54, 58, 64), pants_d=(38, 40, 46), boots=(24, 22, 22), hair='helmet', hair_c=(36, 30, 26))
DOC = dict(shirt=(238, 238, 234), shirt_d=(196, 198, 196), pants=(70, 74, 84), pants_d=(50, 52, 60), boots=(30, 28, 28), hair='long', hair_c=(52, 34, 26),
           skin=(222, 190, 164))


def mix(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))
def rect(l, x0, y0, x1, y1, rgb): l.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, smooth=False)
def box(l, x0, y0, x1, y1, w, rgb): l.stroke([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w, rgb, smooth=False, taper=False)
def ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48): return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]


def tl(im, off, x, y, s, font, size, fill):
    """left-aligned text on a finished sprite at canvas (x, y)"""
    f = ImageFont.truetype(font, int(size * SS)); w = int(f.getlength(s)) + 20
    t = Image.new('RGBA', (w, int(size * SS * 2.4)), (0, 0, 0, 0)); ImageDraw.Draw(t).text((10, t.height / 2), s, font=f, fill=fill, anchor='lm')
    im.alpha_composite(t, (int(x * SS - off[0] - 10), int(y * SS - off[1] - t.height / 2)))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces, extra=None):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')); pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = sprite(v[0], **v[1])
            if len(v) > 2 and v[2]: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = [int(off[0]), int(off[1])]
        if not k.startswith('x_'): sheet.alpha_composite(im, (int(off[0]), int(off[1])))
        print(' ', name, k, im.size)
    json.dump({'pieces': meta, **(extra or {})}, open(os.path.join(d, 'meta.json'), 'w'))
    graded(sheet.convert('RGB')).resize((960, 540), Image.LANCZOS).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def feet(y_feet, k): return y_feet - 1310 * k


def man(x, y, k, seed, after=None, rim=(170, 160, 150), **pose):
    l = Layer(seed); m = Man(x, y, k, **pose); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def _group(items):
    ims = [sprite(l, **kw) for l, kw in items]
    x0 = min(o[0] for _, o in ims); y0 = min(o[1] for _, o in ims)
    x1 = max(o[0] + im.width for im, o in ims); y1 = max(o[1] + im.height for im, o in ims)
    out = Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0))
    for im, o in ims: out.alpha_composite(im, (int(o[0] - x0), int(o[1] - y0)))
    return ('img', out, (int(x0), int(y0)))


# ================================================================ the man (the Short's design, any scale s): head centre (x, y)
def hollow_of(x, y, s): return (x, y + 440 * s), 150 * s


def man_art(L, x, y, s=1.0, smile=1.0, look=(0, 0)):
    P = lambda u, v: (x + u * s, y + v * s)
    L.fill([P(-250, 260), P(-140, 190), P(-50, 170), P(50, 170), P(140, 190), P(250, 260), P(270, 820), P(-270, 820)], SHIRT)       # the shirt
    L.stroke([P(0, 200), P(0, 290)], 3 * s + 0.5, SHIRT_D); L.fill([P(-60, 170), P(0, 250), P(60, 170)], SKIN_M)
    (hx, hy), hr = hollow_of(x, y, s)
    L.oval(hx, hy, hr + 40 * s, hr + 50 * s, SKIN_M); L.oval(hx, hy, hr + 18 * s, hr + 26 * s, SKIN_MD)                            # clean skin round it
    L.oval(hx, hy, hr + 4 * s, hr + 10 * s, (14, 10, 12))                                                                          # the hollow
    for q in range(10):
        a = q / 10 * 6.283
        L.stroke([(hx + math.cos(a) * (hr + 42 * s), hy + math.sin(a) * (hr + 52 * s)), (hx + math.cos(a) * (hr + 60 * s), hy + math.sin(a) * (hr + 70 * s))], 3 * s + 0.5, SHIRT_D)
    L.fill([P(-34, 110), P(34, 110), P(30, 190), P(-30, 190)], SKIN_M, smooth=False)
    L.oval(x, y, 120 * s, 150 * s, SKIN_M); L.oval(x - 118 * s, y + 10 * s, 18 * s, 30 * s, SKIN_MD); L.oval(x + 118 * s, y + 10 * s, 18 * s, 30 * s, SKIN_MD)
    L.fill([P(-130, -40), P(-110, -130), P(-40, -170), P(40, -175), P(110, -130), P(134, -30), P(100, -80), P(40, -110), P(-20, -90), P(-90, -100)], HAIR)
    for q in range(6): L.stroke([P(-90 + q * 36, -150), P(-80 + q * 36, -100)], 4 * s + 0.5, (70, 46, 28))
    for sx in (-1, 1):
        L.oval(x + sx * 44 * s, y + 6 * s, 18 * s, 12 * s, (250, 250, 246)); L.oval(x + (sx * 44 + look[0] * 6) * s, y + (8 + look[1] * 4) * s, 9 * s, 10 * s, (60, 80, 70))
        L.dot(x + (sx * 42 + look[0] * 6) * s, y + (4 + look[1] * 4) * s, 3 * s + 0.4, (255, 255, 255))
        L.stroke([P(sx * 20, -30), P(sx * 70, -38)], 5 * s + 0.5, (80, 54, 34))
    L.stroke([P(-4, 20), P(-12, 60), P(6, 66)], 3 * s + 0.5, SKIN_MD)
    L.stroke([P(-44, 92), P(0, 92 + 14 * smile), P(44, 88)], 5 * s + 0.5, (150, 80, 80))
    L.shade(oval=(x + 80 * s, y + 40 * s, 60 * s, 110 * s), k=(0.85, 0.82, 0.82), blur=30 * s + 2)


def arm(L, sh, wr, sd, s=1.0, pose=None):
    limb(L, sh, wr, 64 * s, 50 * s, SHIRT)
    hand(L, wr, -math.degrees(math.atan2(wr[0] - sh[0], wr[1] - sh[1])), pose or ('relaxed' if sd > 0 else 'open'), 2.2 * s, SKIN_M, side=sd)


def apple_art(L, x, y, s):
    L.oval(x, y, 34 * s, 32 * s, (190, 40, 36)); L.oval(x - 10 * s, y - 10 * s, 10 * s, 8 * s, (230, 110, 100))
    L.stroke([(x, y - 30 * s), (x + 4 * s, y - 46 * s)], 4 * s, (80, 50, 30)); L.fill([(x + 4 * s, y - 40 * s), (x + 28 * s, y - 52 * s), (x + 12 * s, y - 34 * s)], (70, 130, 50))


# ================================================================ hall: the sealed cube in a dark hall
CUBE = (560, 180, 1360, 880); DOOR = (870, 470, 1050, 880)


@piece_set
def hall():
    cv = background((26, 28, 32), (8, 8, 10), 701)
    b = Layer(702)
    rect(b, -20, -20, 1940, 1100, (24, 26, 30)); rect(b, -20, 880, 1940, 1100, (34, 36, 40))
    for x in range(-20, 1940, 160): b.stroke([(x, 880), (960 + (x - 960) * 1.6, 1100)], 2, (44, 46, 50), taper=False)
    x0, y0, x1, y1 = CUBE
    rect(b, x0, y0, x1, y1, STEEL); b.fill([(x1, y0), (x1 + 90, y0 - 50), (x1 + 90, y1 - 50), (x1, y1)], STEEL_D, smooth=False)
    b.fill([(x0, y0), (x0 + 90, y0 - 50), (x1 + 90, y0 - 50), (x1, y0)], STEEL_L, smooth=False)
    for x in range(x0, x1, 100): b.stroke([(x, y0), (x, y1)], 3, STEEL_D, taper=False)
    for x in range(x0 + 20, x1, 100):
        for y in (y0 + 20, y1 - 20): b.dot(x, y, 5, STEEL_D)
    rect(b, *DOOR, (70, 74, 80)); box(b, *DOOR, 8, STEEL_D); b.oval(1020, 680, 12, 12, (200, 190, 120))
    rect(b, 930, 520, 990, 560, (20, 22, 26)); b.oval(960, 420, 18, 18, (60, 10, 10))
    b.shade([(x0, y1 - 200), (x1, y1 - 200), (x1, y1), (x0, y1)], k=(0.7, 0.7, 0.72), blur=60)
    put(cv, b, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    for nm, xs in (('guard_l', 700), ('guard_r', 1220)):
        pcs[nm] = man(xs, feet(1010, 0.42), 0.42, 703 + (xs > 960), rim=(110, 116, 124), face='blank', **GUARD)
    dl = Layer(705); rect(dl, *DOOR, (70, 74, 80)); box(dl, *DOOR, 8, STEEL_D); dl.oval(1020, 680, 12, 12, (200, 190, 120)); rect(dl, 930, 520, 990, 560, (20, 22, 26))
    pcs['door'] = (dl, dict(rim_rgb=(150, 154, 160), shadow=None))
    return cv, pcs, dict(pivots={'door': [870, 675]}, lights={'bulb': [960, 420]})


# ================================================================ room: his cell, him at the chess table
RM = dict(x=960, y=330, s=0.55)                       # his head in the room
RM_H, RM_R = hollow_of(RM['x'], RM['y'], RM['s'])
SHELF = (1500, 200, 1860, 760)
TABLE_Y = 700


@piece_set
def room():
    cv = background((70, 62, 54), (30, 26, 22), 711)
    w = Layer(712); r = R(713)
    rect(w, -20, -20, 1940, 760, (120, 108, 92)); rect(w, -20, 760, 1940, 1100, (80, 66, 54))
    for x0 in range(-20, 1940, 140): w.stroke([(x0, 760), (960 + (x0 - 960) * 1.5, 1100)], 2, (70, 58, 46), taper=False)
    rect(w, 60, 560, 420, 800, (90, 70, 60)); rect(w, 60, 520, 420, 600, (210, 204, 196)); rect(w, 60, 500, 140, 560, (236, 232, 226))   # the bed
    w.stroke([(480, 600), (480, 380)], 6, (50, 44, 40), taper=False); w.fill([(430, 320), (530, 320), (550, 400), (410, 400)], (230, 200, 150))  # the lamp
    rect(w, 1200, 180, 1420, 760, STEEL); box(w, 1200, 180, 1420, 760, 6, STEEL_D); rect(w, 1270, 260, 1350, 300, (20, 22, 26))         # the steel door
    x0, y0, x1, y1 = SHELF
    rect(w, x0, y0, x1, y1, (90, 62, 40))
    for row in range(4):
        yy = y0 + 20 + row * 135; rect(w, x0 + 10, yy, x1 - 10, yy + 115, (64, 42, 26)); rect(w, x0, yy + 115, x1, yy + 135, (70, 46, 30))
        if row in (2, 3):
            x = x0 + 20
            while x < x1 - 30:
                bw = r.uniform(16, 30); rect(w, x, yy + r.uniform(20, 50), x + bw, yy + 115, mix((140, 60, 50), (60, 90, 120), r.uniform(0, 1))); x += bw + 3
    w.oval(1850, 60, 44, 30, (40, 40, 44)); w.oval(1850, 70, 20, 14, (10, 10, 12))                                                 # the camera dome
    w.light(oval=(480, 380, 300, 260), k=(1.15, 1.08, 0.98), blur=80)
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for i, (nm, x, row) in enumerate((('books', 1600, 0), ('record', 1760, 0), ('plant', 1620, 1))):
        L = Layer(714 + i); yy = y0 + 20 + row * 135
        if nm == 'books':
            for q in range(6): rect(L, x - 70 + q * 24, yy + 30 + (q % 2) * 10, x - 50 + q * 24, yy + 115, mix((170, 60, 40), (50, 100, 140), q / 5))
        elif nm == 'record':
            rect(L, x - 60, yy + 50, x + 60, yy + 115, (110, 70, 40)); L.oval(x, yy + 54, 50, 14, (20, 20, 20)); L.dot(x, yy + 54, 6, (200, 40, 40))
        else:
            L.fill([(x - 30, yy + 70), (x + 30, yy + 70), (x + 22, yy + 115), (x - 22, yy + 115)], (170, 90, 60), smooth=False)
            for q in range(7): a = -1.2 + q * 0.4; L.fill([(x, yy + 72), (x + math.sin(a) * 60, yy + 70 - math.cos(a) * 70), (x + math.sin(a) * 30 + 8, yy + 60)], (70, 140, 60))
        pcs[nm] = (L, dict(rim_rgb=(200, 170, 130), shadow=(3, 4)))
    m = Layer(717); man_art(m, RM['x'], RM['y'], RM['s']); pcs['man'] = (m, dict(rim_rgb=(220, 210, 200)))
    s = RM['s']; shl, shr = (RM['x'] - 240 * s, RM['y'] + 280 * s), (RM['x'] + 240 * s, RM['y'] + 280 * s)
    a = Layer(718); arm(a, shl, (850, TABLE_Y + 10), 1, s); arm(a, shr, (1070, TABLE_Y + 10), -1, s); pcs['arms'] = (a, dict(rim_rgb=(220, 210, 200)))
    wv = Layer(719); arm(wv, shl, (850, TABLE_Y + 10), 1, s); arm(wv, shr, (1170, 300), -1, s); pcs['arms_wave'] = (wv, dict(rim_rgb=(220, 210, 200)))
    ap = Layer(720); arm(ap, shl, (850, TABLE_Y + 10), 1, s); arm(ap, shr, (1000, 400), -1, s, pose='grip'); apple_art(ap, 990, 380, 0.9)
    pcs['arms_apple'] = (ap, dict(rim_rgb=(220, 210, 200)))
    t = Layer(721)
    t.fill([(560, TABLE_Y), (1360, TABLE_Y), (1430, 810), (490, 810)], (110, 76, 46), smooth=False); rect(t, 490, 810, 1430, 840, (80, 54, 32))
    for x in (560, 1360): t.stroke([(x, 840), (x + (x - 960) * 0.1, 1100)], 34, (80, 54, 32), taper=False)
    for i in range(8):
        for j in range(3):
            xa = 720 + i * 60 - j * 12 - (1 - j) * 0; ya = TABLE_Y + 8 + j * 32
            t.fill([(xa - j * 4, ya), (xa + 60 + j * 4, ya), (xa + 62 + (j + 1) * 4, ya + 32), (xa - 2 - (j + 1) * 4, ya + 32)], (230, 220, 200) if (i + j) % 2 else (60, 44, 30), smooth=False)
    for px, col in ((760, (240, 236, 226)), (840, (240, 236, 226)), (1160, (30, 26, 24)), (1230, (30, 26, 24))):
        t.fill([(px - 12, TABLE_Y + 40), (px + 12, TABLE_Y + 40), (px + 9, TABLE_Y + 2), (px - 9, TABLE_Y + 2)], col); t.oval(px, TABLE_Y - 4, 11, 11, col)
    pcs['table'] = (t, dict(rim_rgb=(200, 170, 130)))
    q = Layer(722); qx = 1090; q.fill([(qx - 14, TABLE_Y + 44), (qx + 14, TABLE_Y + 44), (qx + 10, TABLE_Y - 14), (qx - 10, TABLE_Y - 14)], (30, 26, 24))
    q.oval(qx, TABLE_Y - 24, 14, 14, (30, 26, 24)); q.fill([(qx - 14, TABLE_Y - 40), (qx + 14, TABLE_Y - 40), (qx + 8, TABLE_Y - 54), (qx - 8, TABLE_Y - 54)], (30, 26, 24))
    pcs['queen'] = (q, dict(rim_rgb=(120, 110, 100), shadow=(2, 3)))
    ap2 = Layer(723); apple_art(ap2, 640, TABLE_Y + 50, 0.9); rect(ap2, 590, TABLE_Y + 70, 700, TABLE_Y + 80, (236, 236, 230)); pcs['apple'] = (ap2, dict(rim_rgb=(220, 160, 140), shadow=(2, 3)))
    pcs['doctor'] = man(330, 760, 0.62, 724, back=True, rim=(200, 196, 190), sh_r=30, el_r=40, sh_l=-20, el_l=-30, **DOC)
    return cv, pcs, dict(pivots={'queen': [1090, TABLE_Y + 44], 'arms_wave': [1000, 480]}, lights={'lamp': [480, 360], 'hollow': list(RM_H)})


# ================================================================ portrait: him standing against a height chart
PT = dict(x=960, y=250, s=1.0)
PT_H, PT_R = hollow_of(PT['x'], PT['y'], PT['s'])


@piece_set
def portrait():
    cv = background((60, 64, 70), (26, 28, 32), 731)
    b = Layer(732)
    rect(b, -20, -20, 1940, 1100, (70, 74, 80))
    for i in range(-1, 16):
        y = 84 + i * 64; b.stroke([(-20, y), (1940, y)], 3 if i % 2 == 0 else 1.4, (100, 104, 110), taper=False)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    lab = Layer(733); lab.dot(60, 60, 1, (70, 74, 80))
    def post_lab(im, off):
        for i in range(-1, 16, 2): tl(im, off, 40, 84 + i * 64, '%d cm' % (176 - 4 * i), FCB, 26, (190, 194, 200))
    pcs['labels'] = (lab, NONE, post_lab)
    m = Layer(734); man_art(m, PT['x'], PT['y'], PT['s']); pcs['man'] = (m, dict(rim_rgb=(220, 210, 200)))
    s = PT['s']; shl, shr = (PT['x'] - 240 * s, PT['y'] + 280 * s), (PT['x'] + 240 * s, PT['y'] + 280 * s)
    a = Layer(735); arm(a, shl, (640, 1060), 1); arm(a, shr, (1280, 1060), -1); pcs['arms'] = (a, dict(rim_rgb=(220, 210, 200)))
    sh = Layer(736); arm(sh, shl, (520, 640), 1, pose='open'); arm(sh, shr, (1400, 640), -1, pose='open'); pcs['arms_shrug'] = (sh, dict(rim_rgb=(220, 210, 200)))
    ap = Layer(737); arm(ap, shl, (640, 1060), 1); arm(ap, shr, (1080, 420), -1, pose='grip'); apple_art(ap, 1070, 400, 1.6); pcs['arms_apple'] = (ap, dict(rim_rgb=(220, 210, 200)))
    fl = Layer(738); hx, hy = PT_H
    fl.fill([(hx - 250, hy - 230), (hx + 250, hy - 230), (hx + 262, hy + 270), (hx - 262, hy + 270)], SHIRT, smooth=False)
    for q in range(5): fl.dot(hx, hy - 180 + q * 100, 8, (200, 200, 196))
    fl.stroke([(hx, hy - 230), (hx, hy + 270)], 3, SHIRT_D, taper=False)
    pcs['flap'] = (fl, dict(rim_rgb=(220, 220, 214), shadow=(4, 6)))
    hl = Layer(739); hl.stroke([(300, 84), (1620, 84)], 6, (220, 60, 50), taper=False)     # the 176 cm line
    pcs['line176'] = (hl, NONE, lambda im, off: tl(im, off, 1640, 84, '176 cm', FI, 46, (230, 70, 60)))
    return cv, pcs, dict(pivots={'flap': [hx, hy - 230]})


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)
PHOTO = (1250, 225)                                   # the man's head inside the photo (small man, s=0.26)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}
    f = Layer(751)
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    def post_f(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220)); text_on(im, off, 1150, 490, 'SCP-007', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72)); text_on(im, off, 820, 880, 'OBJECT CLASS: EUCLID', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_f)
    lg = Layer(752); logo(lg, 760, 470, 90, (110, 84, 52), MANILA); pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], PAPER, smooth=False); return c
    # the page: title, the danger scale, his photo, the procedures
    pg = sheet(753)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (60, 56, 52))
    man_art(pg, PHOTO[0], PHOTO[1], 0.2)
    LINES = ['Item #: SCP-007', 'Object Class: Euclid', '', 'Containment: a sealed room, 10 m on each side,', 'furnished comfortably as a living area.',
             'Requested items provided if security allows.', 'Subject is not to leave the room, and is to', 'be detained with force if necessary.']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-007', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'ABDOMINAL PLANET', FI, 44, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(754 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    ring = Layer(757); ring.stroke(ell(SCALE_X[1], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (ring, NONE)
    for i, (y, n) in enumerate(((714, 1), (858, 2))):
        h = Layer(758 + i); rect(h, 570, y - 24, 1360, y - 24 + 48 * n, (240, 200, 60)); pcs[f'hl_{i}'] = (h, dict(NONE, wash=0))
    # the psych sheet
    ps = sheet(760)
    PSY = ['Height: 176 cm', 'Apparent age: 25        Claimed: 28', 'Food and water: not required', 'IQ: 128', 'Temperament: AMIABLE', 'Stress about condition: none']
    for i in (3, 4): rect(ps, 600, 474 + i * 80, 652, 526 + i * 80, (250, 248, 240)); box(ps, 600, 474 + i * 80, 652, 526 + i * 80, 3, (40, 36, 34))
    def post_ps(im, off):
        text_on(im, off, 960, 200, 'PSYCH EVALUATION', FI, 54, (40, 36, 34)); tl(im, off, 600, 290, 'Weekly. Conducted over chess.', FCB, 26, (40, 36, 34))
        for i, s in enumerate(PSY): tl(im, off, 680 if i in (3, 4) else 600, 260 + 0 + 240 + i * 80, s, FCB, 32, (40, 36, 34))
    pcs['psych'] = (ps, CK, post_ps)
    for i in range(2):
        tk = Layer(761 + i); y = 500 + (3 + i) * 80; tk.stroke([(604, y - 2), (624, y + 22), (664, y - 38)], 9, (200, 30, 30)); pcs[f'tick_{i}'] = (tk, NONE)
    # the records search
    rs = sheet(763, 540, 140, 1380, 960)
    for k in range(16): rs.stroke([(540, 180 + k * 48), (1380, 176 + k * 48)], 1, (200, 220, 200), taper=False)
    rect(rs, 860, 330, 1300, 380, (20, 20, 20))
    def post_rs(im, off):
        text_on(im, off, 960, 230, 'RECORDS SEARCH', FCB, 50, (30, 30, 30)); tl(im, off, 600, 355, 'NAME:', FCB, 38, (30, 30, 30))
        tl(im, off, 600, 480, 'Federal records ........ 0', FCB, 32, (30, 30, 30)); tl(im, off, 600, 540, 'State records .......... 0', FCB, 32, (30, 30, 30))
        tl(im, off, 600, 600, 'Births, schools, work ... 0', FCB, 32, (30, 30, 30)); tl(im, off, 600, 700, 'RESULT: 0 ENTRIES', FCB, 40, (30, 30, 30))
    pcs['records'] = (rs, CK, post_rs)
    # the numbers sheet
    ns = sheet(764)
    for y in (420, 620): rect(ns, 900, y - 28, 1320, y + 28, (20, 20, 20))
    def post_ns(im, off):
        text_on(im, off, 960, 220, 'NUMBERS PROVIDED BY SUBJECT', FCB, 40, (30, 30, 30))
        tl(im, off, 600, 420, 'SOCIAL SECURITY:', FCB, 34, (30, 30, 30)); tl(im, off, 600, 620, "DRIVER'S LICENCE:", FCB, 34, (30, 30, 30))
        tl(im, off, 600, 840, 'Result: neither number has yet', FCB, 32, (30, 30, 30)); tl(im, off, 600, 890, 'been allocated.', FCB, 32, (30, 30, 30))
    pcs['numbers'] = (ns, CK, post_ns)
    for i, y in enumerate((420, 620)):
        h = Layer(765 + i); rect(h, 580, y - 30, 1360, y + 30, (240, 200, 60)); pcs[f'hl_n{i}'] = (h, dict(NONE, wash=0))
    uy = Layer(767); uy.stroke([(1060, 862), (1140, 864)], 7, (200, 30, 30)); pcs['ul_yet'] = (uy, NONE)
    # the request forms
    fm = Layer(768)
    for k in range(5):
        dx, dy = R(769 + k).uniform(-40, 40), -k * 16
        fm.fill([(600 + dx, 200 + dy), (1320 + dx, 190 + dy), (1330 + dx, 960 + dy), (610 + dx, 970 + dy)], (236, 232, 220), smooth=False)
    def post_fm(im, off):
        text_on(im, off, 960, 180, 'ITEM REQUEST', FI, 60, (30, 30, 30)); tl(im, off, 640, 290, 'Requested by: SCP-007', FCB, 30, (30, 30, 30))
        tl(im, off, 640, 370, 'Item: COMPUTER WITH', FCB, 40, (30, 30, 30)); tl(im, off, 640, 430, '      INTERNET ACCESS', FCB, 40, (30, 30, 30))
        tl(im, off, 640, 520, 'Reason: "I would just like to look."', FCB, 26, (60, 56, 54))
    pcs['forms'] = (fm, CK, post_fm)
    # the weekly log
    lgb = sheet(770)
    WEEKS = ['WK 01   two species observed   approx. 14th c.', 'WK 02   no change', 'WK 03   no change', 'WK 04   sail ships, walled towns',
             'WK 05   no change', 'WK 06   no change', 'WK 07   approx. 15th century']
    def post_lg(im, off):
        text_on(im, off, 960, 200, 'TECHNOLOGY CHECK', FI, 56, (40, 36, 34)); tl(im, off, 580, 280, 'Required: at least once a week.', FCB, 30, (150, 40, 40))
        for i, s in enumerate(WEEKS): tl(im, off, 580, 380 + i * 70, s, FCB, 30, (40, 36, 34))
    pcs['log'] = (lgb, CK, post_lg)
    h = Layer(771); rect(h, 570, 380 + 6 * 70 - 26, 1370, 380 + 6 * 70 + 26, (240, 200, 60)); pcs['hl_log'] = (h, dict(NONE, wash=0))
    cw = Layer(772); cw.stroke(ell(1000, 280, 260, 40, 0.2, 2 * math.pi + 0.5), 7, (200, 30, 30)); pcs['circle_week'] = (cw, NONE)
    for i in range(3):
        c = Layer(773 + i); y = 380 + (3 + i) * 70; c.stroke(ell(960, y, 420, 32, 0.2 + i, 2 * math.pi + 0.6 + i), 4, (40, 60, 160)); pcs[f'check_{i}'] = (c, NONE)
    # the recommendation
    rc = sheet(776)
    REC = ['NOTE', '', 'Subject has yet to attempt to escape, or to', 'show signs of violence or mental illness.', '',
           'Subject has repeatedly requested a computer', 'with an internet connection.', '', 'It is recommended that this not be provided,',
           'as it may be used to compromise security.']
    def post_rc(im, off):
        for i, s in enumerate(REC): tl(im, off, 580, 220 + i * 62, s, FI if i == 0 else FCB, 44 if i == 0 else 30, (40, 36, 34))
    pcs['reco'] = (rc, CK, post_rc)
    for i, (y, n) in enumerate(((220 + 8 * 62, 1), (220 + 9 * 62, 1))):
        h = Layer(777 + i); rect(h, 570, y - 26, 1370, y + 26, (240, 200, 60)); pcs[f'hl_r{i}'] = (h, dict(NONE, wash=0))
    # the blank page
    bl = sheet(779)
    def post_bl(im, off):
        text_on(im, off, 820, 210, 'SCP-007', FI, 80, (40, 36, 34)); tl(im, off, 700, 600, 'checked at least once a week', FCB, 30, (40, 36, 34))
    pcs['blank'] = (bl, CK, post_bl)
    cb = Layer(780); cb.stroke(ell(960, 600, 300, 44, 0.2, 2 * math.pi + 0.5), 7, (200, 30, 30)); pcs['circle_blank'] = (cb, NONE)
    def st(nm, lines, w, h, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-007', 'THE ABDOMINAL PLANET'], 1300, 380, rot=4, seed=1)
    st('st_nomatch', ['NO MATCH'], 800, 220, rot=-6, seed=2)
    for k in range(3): st(f'st_denied{k}', ['DENIED'], 620, 200, rot=8 - k * 9, seed=3 + k, xy=(900 + k * 60, 640 - k * 70))
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=9)
    st('st_found', ['RECORD', 'FOUND'], 800, 300, rgb=(40, 150, 60), rot=4, seed=10)
    st('st_notyet0', ['NOT YET ALLOCATED'], 760, 140, rot=-3, seed=11, xy=(1110, 420))
    st('st_notyet1', ['NOT YET ALLOCATED'], 760, 140, rot=3, seed=12, xy=(1110, 620))
    return cv, pcs


# ================================================================ scope: his torso, the microscope over the hollow
SC = dict(x=1100, y=120, s=1.0)
SC_H, SC_R = hollow_of(SC['x'], SC['y'], SC['s'])


@piece_set
def scope():
    cv = background((56, 70, 74), (20, 26, 28), 791)
    b = Layer(792); rect(b, -20, -20, 1940, 1100, (74, 90, 94))
    for x in range(-20, 1940, 120): b.stroke([(x, -20), (x, 1100)], 1.4, (64, 78, 82), taper=False)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    m = Layer(793); man_art(m, SC['x'], SC['y'], SC['s']); pcs['man'] = (m, dict(rim_rgb=(220, 210, 200)))
    hx, hy = SC_H
    ms = Layer(794)
    rect(ms, 140, 1000, 640, 1060, (40, 42, 46)); ms.oval(200, 1060, 30, 30, (20, 20, 20)); ms.oval(580, 1060, 30, 30, (20, 20, 20))      # the wheeled base
    ms.stroke([(390, 1000), (390, 160)], 40, (200, 204, 208), taper=False); ms.stroke([(380, 1000), (380, 160)], 10, (240, 242, 244), taper=False)
    ms.stroke([(390, 180), (hx - 40, 180)], 34, (200, 204, 208), taper=False)                                                              # the arm over him
    rect(ms, hx - 120, 120, hx + 40, 260, (60, 62, 68)); ms.stroke([(hx - 40, 260), (hx - 40, hy - SC_R - 40)], 40, (40, 42, 46), taper=False)   # head, objective
    ms.oval(hx - 40, hy - SC_R - 40, 28, 14, (160, 200, 255))
    ms.stroke([(hx - 120, 150), (hx - 240, 40)], 36, (40, 42, 46), taper=False); ms.oval(hx - 240, 40, 24, 16, (20, 20, 22))               # the eyepiece
    ms.oval(390, 520, 46, 46, (60, 62, 68)); ms.oval(390, 520, 20, 20, (150, 154, 160))                                                    # the knob
    pcs['scope'] = (ms, dict(rim_rgb=(220, 226, 230), shadow=(8, 12)))
    g = Layer(795); limb(g, (-40, 760), (330, 560), 90, 70, (238, 238, 234)); hand(g, (340, 550), -120, 'grip', 3.0, (200, 214, 230), side=1, nails=False)
    pcs['glove'] = (g, dict(rim_rgb=(200, 210, 220), shadow=(6, 8)))
    return cv, pcs, dict(lights={'hollow': list(SC_H)})


# ================================================================ views: through the eyepiece (full frames; anim masks them round)
@piece_set
def views():
    cv = background((10, 10, 12), (4, 4, 6), 801)
    pcs = {}
    r = R(802)
    c = Layer(803); rect(c, -20, -20, 1940, 1100, (200, 220, 200))
    for _ in range(46):
        x, y, s = r.uniform(300, 1620), r.uniform(100, 980), r.uniform(0.6, 1.6)
        c.oval(x, y, 40 * s, 22 * s, mix((120, 170, 120), (90, 140, 160), r.uniform(0, 1))); c.dot(x + 8 * s, y, 7 * s, (60, 90, 70))
        c.stroke([(x - 40 * s, y), (x - 80 * s, y + r.uniform(-20, 20) * s)], 3 * s, (110, 150, 110))
    pcs['cells'] = (c, NONE)
    s = Layer(804)
    rect(s, -20, -20, 1940, 520, (150, 190, 220)); rect(s, -20, 520, 1940, 1100, (30, 80, 130))
    for _ in range(90): x = r.uniform(-20, 1940); y = r.uniform(540, 1100); s.stroke([(x, y), (x + r.uniform(30, 90), y)], 3, (80, 140, 190), taper=False)
    s.fill([(1100, 520), (1940, 440), (1940, 900), (1300, 760)], (90, 110, 60))
    for k in range(10):
        x = 1240 + k * 56; h = r.uniform(70, 160); rect(s, x, 620 - h, x + 44, 680, (170, 150, 120)); s.fill([(x - 6, 620 - h), (x + 22, 584 - h), (x + 50, 620 - h)], (140, 60, 40))
    s.stroke([(1220, 700), (1940, 660)], 20, (150, 130, 100), taper=False)
    s.fill([(360, 860), (640, 860), (600, 920), (400, 920)], (90, 60, 40)); s.stroke([(500, 860), (500, 620)], 8, (60, 40, 24), taper=False)
    s.fill([(508, 630), (640, 740), (508, 840)], (236, 230, 210)); s.fill([(492, 640), (390, 750), (492, 840)], (226, 220, 200))
    pcs['sea'] = (s, NONE)
    d = Layer(805)
    rect(d, -20, -20, 1940, 600, (220, 180, 140)); rect(d, -20, 600, 1940, 1100, (150, 120, 80))
    for k in range(9):
        x = 300 + k * 160; rr = r.uniform(50, 100); d.fill(ell(x, 660, rr, rr, math.pi, 2 * math.pi, 24) + [(x + rr, 700), (x - rr, 700)], (120, 150, 170))
        d.stroke([(x, 660 - rr), (x, 620 - rr)], 6, (60, 70, 80), taper=False)
    for _ in range(40): x = r.uniform(200, 1700); y = r.uniform(740, 1000); d.oval(x, y, 8, 14, (60, 70, 90)); d.oval(x, y - 18, 7, 7, (90, 110, 130))
    pcs['domes'] = (d, NONE)
    w = Layer(806)
    rect(w, -20, -20, 1940, 500, (190, 170, 150)); rect(w, -20, 500, 1940, 1100, (100, 110, 60))
    for _ in range(70):
        x, y = r.uniform(100, 1820), r.uniform(560, 1040); s_ = 0.6 + (y - 560) / 480
        w.stroke([(x, y), (x, y - 50 * s_)], 6 * s_, (60, 50, 40), taper=False); w.oval(x, y - 58 * s_, 8 * s_, 8 * s_, (200, 170, 140))
        w.stroke([(x + 6 * s_, y - 40 * s_), (x + 30 * s_, y - 90 * s_)], 3 * s_, (220, 220, 230), taper=False)            # a sword
    pcs['swords'] = (w, NONE)
    g = Layer(807)
    rect(g, -20, -20, 1940, 1100, (14, 20, 40))
    for _ in range(200): g.dot(r.uniform(-20, 1940), r.uniform(0, 640), r.uniform(1, 3), (220, 220, 240))
    g.fill([(-20, 760), (400, 620), (960, 560), (1500, 620), (1940, 740), (1940, 1100), (-20, 1100)], (40, 56, 40))
    pcs['hill'] = (g, NONE)
    POS = sorted([(r.uniform(80, 1840), r.uniform(640, 1040)) for _ in range(44)], key=lambda p: p[1])
    for nm, ang in (('flat', 1.35), ('up', 0.2)):
        L = Layer(808 if nm == 'flat' else 809)
        for x, y in POS:
            s_ = 0.8 + (y - 640) / 400 * 1.0; a = ang + R(int(x)).uniform(-0.12, 0.12)
            L.stroke([(x - 20 * s_, y), (x, y - 50 * s_), (x + 20 * s_, y)], 2 * s_, (60, 40, 24), taper=False)
            L.stroke([(x - math.sin(a) * 30 * s_, y - 50 * s_ + math.cos(a) * 30 * s_), (x + math.sin(a) * 80 * s_, y - 50 * s_ - math.cos(a) * 80 * s_)], 12 * s_, (196, 150, 70), taper=False)
            L.dot(x + math.sin(a) * 80 * s_, y - 50 * s_ - math.cos(a) * 80 * s_, 7 * s_, (240, 230, 180))
        pcs['scopes_' + nm] = (L, NONE)
    return cv, pcs


# ================================================================ space: stars
@piece_set
def space():
    cv = background((6, 6, 10), (0, 0, 2), 811)
    s = Layer(812); r = R(813); rect(s, -20, -20, 1940, 1100, (4, 4, 8))
    for _ in range(420): s.dot(r.uniform(-20, 1940), r.uniform(-20, 1100), r.uniform(0.6, 2.2), mix((150, 150, 170), (255, 255, 255), r.uniform(0, 1)))
    put(cv, s, cut=False, shadow=None, wash=0, pool=0)
    return cv, {}


# ================================================================ control: the wall of monitors
MON = [(150 + c * 280, 120 + rw * 210) for rw in range(3) for c in range(6)]
MON_W, MON_H = 250, 180


@piece_set
def control():
    cv = background((12, 14, 18), (4, 4, 6), 821)
    w = Layer(822); rect(w, -20, -20, 1940, 1100, (16, 18, 22))
    for x, y in MON:
        rect(w, x - 10, y - 10, x + MON_W + 10, y + MON_H + 10, (30, 32, 36)); rect(w, x, y, x + MON_W, y + MON_H, (6, 8, 10))
    rect(w, -20, 800, 1940, 1100, (24, 26, 30)); w.stroke([(-20, 800), (1940, 800)], 6, (40, 42, 48), taper=False)
    for k in range(14): rect(w, 200 + k * 110, 840, 280 + k * 110, 870, (40, 42, 48))
    put(cv, w, cut=False, shadow=None, wash=0.02, pool=0)
    return cv, {}


# ================================================================ faces: the doctor close
@piece_set
def faces():
    cv = background((30, 36, 40), (10, 12, 14), 831)
    pcs = {}
    pcs['doc_calm'] = man(960, 660, 1.2, 832, rim=(220, 210, 200), face='calm', look=(0, 0.4), **DOC)
    pcs['doc_afraid'] = man(960, 660, 1.2, 832, rim=(220, 210, 200), face='afraid', look=(0, -0.1), **DOC)
    return cv, pcs


# ================================================================ office: the records terminal
SCREEN = (660, 210, 1260, 610)


@piece_set
def office():
    cv = background((20, 22, 26), (6, 6, 8), 841)
    b = Layer(842); rect(b, -20, -20, 1940, 1100, (22, 24, 28)); rect(b, -20, 760, 1940, 1100, (40, 32, 26))
    x0, y0, x1, y1 = SCREEN
    rect(b, x0 - 80, y0 - 70, x1 + 80, y1 + 90, (190, 184, 166)); rect(b, x0 - 20, y0 - 20, x1 + 20, y1 + 20, (60, 60, 56)); rect(b, *SCREEN, (8, 16, 10))
    rect(b, 880, y1 + 90, 1040, 760, (170, 164, 148)); b.fill([(640, 800), (1280, 800), (1320, 900), (600, 900)], (200, 194, 176), smooth=False)
    for i in range(4):
        for j in range(12): rect(b, 650 + j * 52 + i * 8, 812 + i * 22, 690 + j * 52 + i * 8, 830 + i * 22, (170, 164, 148))
    put(cv, b, rim_rgb=(120, 116, 100))
    return cv, {}


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        save(n, r[0], r[1], r[2] if len(r) > 2 else None)
