"""Cut-out sets for SCP-006 THE FOUNTAIN OF YOUTH (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-5.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The spring, the leaf, the bubble, the burn room's flames and the O5 shadows are the Short's designs (spring/art/sets.py: spring_art,
leaf_art, bubble_img, shadow, face_marks), drawn here at 16:9. The article's photo is not reused. No Haru: the diver is a folk
Man in a white Class VI suit (a white hood ring round a clear visor, black gloves, hazard tape at the neck).
  spring    under the plant: the spring in its ring of wet rock, too-green grass; the leaf (dead / green); the diver waist-deep
            with the steel container; the water in front of her; a bubble; ripples
  plant     dusk on the steppe: the grey chemical plant, chimney, Cyrillic sign, floodlights; the fence in front; workers
  inside    inside the plant: an empty hall, loading bays, a hatch in the floor with light coming up
  map       a paper map: the Volga, the Caspian, Astrakhan, a red pin, the dates; a red star and its two cracked halves
  file      the desk: folder, the page, the lab sheet and its ticks, the memo of four rules, the briefing clipboard and the 006-A tab,
            the report line, the header line, the blank page, a red pencil circle, stamps
  lab       a lab bench: three petri dishes and their blooms, a lizard, a bird in a cage
  chimp     a cage: an old grey chimpanzee and the same one young, a steel bowl, the bars in front
  brief     a briefing room: staff in suits from behind, the commander at the screen
  suit      a locker room: the diver standing in her suit; a black glove close
  pool      the test pool: green tiles, light shafts, the diver hanging still underwater; a bubble
  faces     close-ups: the diver behind her visor (calm / afraid), hood off (afraid / eyes shut), the commander at his radio
  carry     a dark corridor: two armed guards carrying the sealed container; a black car at the end
  door      outside the burn room: the steel door, the porthole, the red bulb; a guard, his hand on a lever
  burn      inside the burn room: riveted steel, four nozzles, the grate of ash; the diver (waiting / eyes shut); the guard at
            the porthole; pilot flames; fire
  glove     ECU: her black glove underwater, a split seam; the bubble
  hand      her bare hand, the old burn scar (a piece, so it can fade)
  o5        a grey boardroom: the blue screen, the council of shadows with white eyes and grins, the boss old / young, the
            raised container, the table and the purple folder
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
SP = _load('spring_sets', os.path.join(HOR, 'spring', 'art', 'sets.py'))   # the Short's spring, leaf, bubble, shadows
paper.W, paper.H = 1920, 1080; paper.WS, paper.HS = paper.W * paper.SS, paper.H * paper.SS   # the Short's module set 9:16: back to 16:9
from puppet import hand, limb, SKIN
text_on, stamp, logo, graded, at = S1.text_on, S1.stamp, S1.logo, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
spring_art, leaf_art, bubble_img, shadow, face_marks = SP.spring_art, SP.leaf_art, SP.bubble_img, SP.shadow, SP.face_marks
ROCK, MOSS, MOSS_L, WATER, WATER_L = SP.ROCK, SP.MOSS, SP.MOSS_L, SP.WATER, SP.WATER_L
STEEL, STEEL_D, STEEL_L, HAZ = SP.STEEL, SP.STEEL_D, SP.STEEL_L, SP.HAZ
WHITE_S, WHITE_D = (228, 230, 226), (172, 176, 176)
ROOT = os.path.join(HERE, 'out', 'sprites')
SETS = {}
NONE = dict(shadow=None, cut=False, wash=0, pool=0)
CK = dict(rim_rgb=(200, 194, 180), shadow=(8, 12))
FB = 'C:/Windows/Fonts/arialbd.ttf'


def mix(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))
def lerp_(a, b, x): return a + (b - a) * x
def rect(l, x0, y0, x1, y1, rgb): l.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, smooth=False)
def ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48): return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]


def tl(im, off, x, y, s, font, size, fill):
    """left-aligned text on a finished sprite at canvas (x, y)"""
    f = ImageFont.truetype(font, int(size * SS)); w = int(f.getlength(s)) + 20
    t = Image.new('RGBA', (w, int(size * SS * 2.4)), (0, 0, 0, 0)); ImageDraw.Draw(t).text((10, t.height / 2), s, font=f, fill=fill, anchor='lm')
    im.alpha_composite(t, (int(x * SS - off[0] - 10), int(y * SS - off[1] - t.height / 2)))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces, extra=None):
    """pieces: name -> (Layer, sprite kwargs[, post(im, off)]) or ('img', RGBA at 2x, (ox, oy) at 2x); x_ pieces stay off the sheet"""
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


def feet(y_feet, k): return y_feet - 1310 * k                          # the neck point that puts a Man's feet on y_feet


SUIT = dict(shirt=WHITE_S, shirt_d=WHITE_D, pants=WHITE_S, pants_d=WHITE_D, boots=(40, 40, 44), hair='helmet', hair_c=WHITE_S, collar=False)
STAFF = dict(shirt=(130, 134, 136), shirt_d=(96, 100, 102), pants=(120, 124, 126), pants_d=(88, 92, 94), boots=(34, 32, 30))
GUARD = dict(shirt=(60, 66, 74), shirt_d=(42, 46, 52), pants=(54, 58, 64), pants_d=(38, 40, 46), boots=(24, 22, 22), hair='helmet', hair_c=(36, 30, 26))
DIVER_HAIR = dict(hair='long', hair_c=(40, 28, 22), skin=(222, 190, 164))


def suited(hood=True, gloves=True, can=False):
    """the after() hook that puts a Man in the Class VI suit: a white hood ring round a clear visor, black gloves, tape"""
    def f(l, m):
        k = m.k; J = m.J(); hx, hy = m.x, m.y - 150 * k
        if hood:
            l.fill(ell(hx, hy - 6 * k, 150 * k, 172 * k, math.pi + 0.06, 2 * math.pi - 0.06, 30), WHITE_S, smooth=False)   # the hood over her head
            l.stroke(ell(hx, hy - 6 * k, 132 * k, 156 * k), 50 * k, WHITE_S, taper=False)
            l.stroke(ell(hx, hy - 6 * k, 158 * k, 182 * k), 4 * k + 0.6, (120, 124, 126), taper=False)
            l.stroke(ell(hx, hy - 6 * k, 108 * k, 132 * k), 9 * k + 0.6, (70, 74, 78), taper=False)
            l.stroke(ell(hx, hy - 6 * k, 92 * k, 116 * k, 3.6, 4.3, 10), 8 * k + 0.6, (250, 252, 252))           # glare on the visor
            rect(l, m.x - 120 * k, m.y - 8 * k, m.x + 120 * k, m.y + 22 * k, HAZ)                                # tape at the neck
            for q in range(-4, 5): l.stroke([(m.x + q * 28 * k, m.y - 8 * k), (m.x + q * 28 * k + 18 * k, m.y + 22 * k)], 5 * k + 0.5, (20, 20, 20), taper=False)
        if gloves:
            for sd in ('r', 'l'): l.oval(*J['wr_' + sd], 40 * k, 40 * k, (24, 24, 28))
        if can:
            (x0, y0), (x1, y1) = J['wr_r'], J['wr_l']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 20 * k
            canart(l, cx, cy, 1.4 * k)
            for sd in ('r', 'l'): l.oval(*J['wr_' + sd], 40 * k, 40 * k, (24, 24, 28))
    return f


def canart(l, cx, cy, s):
    """the steel sample container: four clamped seals, a red tag"""
    rect(l, cx - 46 * s, cy - 72 * s, cx + 46 * s, cy + 72 * s, STEEL_L)
    for q in range(4): rect(l, cx - 52 * s, cy - 62 * s + q * 38 * s, cx + 52 * s, cy - 52 * s + q * 38 * s, STEEL_D)
    rect(l, cx + 12 * s, cy - 20 * s, cx + 42 * s, cy + 12 * s, (190, 30, 30))
    l.light(pts=[(cx - 40 * s, cy - 70 * s), (cx - 16 * s, cy - 70 * s), (cx - 16 * s, cy + 70 * s), (cx - 40 * s, cy + 70 * s)], k=(1.2, 1.2, 1.2), blur=6)


def man(x, y, k, seed, after=None, rim=(170, 160, 150), **pose):
    l = Layer(seed); m = Man(x, y, k, **pose); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def shut_eyes(l, m):
    k = m.k; hx, hy = m.x, m.y - 150 * k
    for sd in (-1, 1):
        ex, ey = hx + sd * 42 * k, hy + 4 * k
        l.oval(ex, ey, 23 * k, 16 * k, m.p['skin']); l.stroke([(ex - 22 * k, ey + 2 * k), (ex, ey + 8 * k), (ex + 22 * k, ey + 2 * k)], 4 * k + 0.6, (50, 34, 30))


def both(*fs):
    def f(l, m):
        for g in fs: g(l, m)
    return f


def _group(items):
    """several (Layer, kwargs) pieces flattened into one 2x image: ('img', image, offset)"""
    ims = [sprite(l, **kw) for l, kw in items]
    x0 = min(o[0] for _, o in ims); y0 = min(o[1] for _, o in ims)
    x1 = max(o[0] + im.width for im, o in ims); y1 = max(o[1] + im.height for im, o in ims)
    out = Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0))
    for im, o in ims: out.alpha_composite(im, (int(o[0] - x0), int(o[1] - y0)))
    return ('img', out, (int(x0), int(y0)))


# ================================================================ spring: the spring under the plant; the diver waist-deep
SPRING_C = (960, 700)
SPRING_S = 1.12
WATER_Y = SPRING_C[1] + 10


@piece_set
def spring():
    cv = background((10, 22, 16), (4, 8, 6), 601)
    b = Layer(602); r = R(603)
    rect(b, -20, -20, 1940, 1100, (12, 24, 18))
    for x in (160, 560, 1360, 1760): rect(b, x - 40, -20, x + 40, 420, (30, 32, 34)); b.shade([(x - 40, 300), (x + 40, 300), (x + 40, 420), (x - 40, 420)], k=(0.5, 0.5, 0.5), blur=40)   # concrete piers
    rect(b, -20, -20, 1940, 70, (36, 38, 40)); rect(b, -20, 70, 1940, 84, (24, 26, 28))                    # the factory floor above
    for k in range(40): leaf_art(b, r.uniform(-20, 1940), r.uniform(200, 560), r.uniform(1.0, 2.2), mix((14, 40, 24), (30, 70, 40), r.uniform(0, 1)), (10, 26, 16))
    b.vgrad(0, 1100, (0.6, 0.6, 0.6), (1.0, 1.0, 1.0))
    spring_art(b, *SPRING_C, SPRING_S, R(604))
    put(cv, b, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    rings = Layer(605)
    for k in range(3): rings.stroke(ell(SPRING_C[0], SPRING_C[1] + 12, (120 + k * 70) * SPRING_S, (40 + k * 24) * SPRING_S), 2.4, WATER_L, taper=False)
    pcs['rings'] = (rings, NONE)
    l = Layer(606); leaf_art(l, 1150, 700, 1.1, (120, 80, 40), (70, 44, 20)); pcs['leaf_dead'] = (l, dict(rim_rgb=(150, 110, 60), shadow=(3, 4)))
    l = Layer(607); leaf_art(l, 1150, 700, 1.1, (70, 170, 60), (30, 100, 30)); pcs['leaf_green'] = (l, dict(rim_rgb=(150, 220, 120), shadow=(3, 4)))
    k = 0.3; pcs['diver'] = man(960, WATER_Y - 560 * k - 30, k, 608, after=suited(can=True), rim=(200, 220, 220), sh_r=-40, el_r=-70, sh_l=40, el_l=70,
                                hand_r='grip', hand_l='grip', face='normal', **SUIT)
    wf = Layer(609); rect(wf, -20, WATER_Y - 20, 1940, 1100, (12, 24, 18)); spring_art(wf, *SPRING_C, SPRING_S, R(604))
    im, off = sprite(wf, cut=False, wash=0, pool=0); a = np.asarray(im).copy(); yy = np.arange(a.shape[0])[:, None] + off[1]
    a[..., 3] = np.where(yy < WATER_Y * SS, 0, a[..., 3]).astype(np.uint8)
    pcs['water_front'] = ('img', Image.fromarray(a), off)
    pcs['bubble'] = ('img', bubble_img(10), (int((SPRING_C[0] + 30) * SS), int((WATER_Y - 30) * SS)))
    return cv, pcs, dict(lights={'torch': [(300, 90), (1620, 90)], 'glow': [SPRING_C[0], SPRING_C[1] + 30]})


# ================================================================ plant: the fake chemical plant at dusk
FLOOD = [(260, 330), (1660, 330), (960, 250)]


@piece_set
def plant():
    cv = background((70, 46, 60), (30, 24, 30), 611)
    s = Layer(612)
    rect(s, -20, -20, 1940, 1100, (74, 50, 62)); s.vgrad(0, 760, (0.55, 0.55, 0.78), (1.6, 1.1, 0.8))   # dusk: violet down to a sick orange
    rect(s, -20, 740, 1940, 1100, (30, 28, 30))
    for x0, w, h in ((100, 360, 260), (420, 420, 380), (1000, 300, 220), (1260, 520, 330)):           # sheds and halls
        rect(s, x0, 760 - h, x0 + w, 770, (36, 36, 40))
        for q in range(int(w / 70)): rect(s, x0 + 20 + q * 70, 760 - h + 50, x0 + 50 + q * 70, 760 - h + 86, (16, 16, 18))
    s.fill([(860, 770), (900, 120), (960, 120), (990, 770)], (42, 40, 42), smooth=False)               # the rusted chimney
    for q in range(4): rect(s, 890 + q * 3, 190 + q * 130, 970 - q * 3, 208 + q * 130, (110, 50, 30))
    s.stroke([(-20, 560), (420, 540), (900, 590), (1940, 560)], 16, (46, 46, 50), taper=False)       # pipes
    s.stroke([(-20, 640), (1940, 660)], 10, (46, 46, 50), taper=False)
    rect(s, 520, 470, 820, 540, (190, 180, 160))                                                       # the sign
    for x, y in FLOOD: s.stroke([(x, y), (x, 770)], 10, (40, 42, 46), taper=False); rect(s, x - 40, y - 22, x + 40, y + 10, (200, 200, 180))
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    lg = Layer(613); lg.dot(670, 505, 1, (190, 180, 160)); pcs['sign'] = (lg, NONE, lambda im, off: text_on(im, off, 670, 505, 'ХИМЗАВОД №4', FB, 40, (40, 30, 30)))
    fe = Layer(614)
    for x0 in range(-20, 1960, 50):
        if 820 < x0 < 1100: continue
        fe.stroke([(x0, 760), (x0 + 60, 1060)], 1.6, (80, 82, 86), taper=False); fe.stroke([(x0 + 60, 760), (x0, 1060)], 1.6, (80, 82, 86), taper=False)
    for x0 in list(range(-20, 820, 160)) + [820, 1100] + list(range(1260, 1960, 160)): fe.stroke([(x0, 730), (x0, 1080)], 9, (52, 54, 58), taper=False)
    for k in range(48): fe.stroke([(k * 42 - 20, 726), (k * 42, 708), (k * 42 + 20, 726)], 2, (120, 120, 126))
    pcs['fence'] = (fe, dict(NONE, cut=True, rim=1.2, rim_rgb=(60, 62, 66)))
    g = Layer(615)
    for x in range(840, 1100, 40): g.stroke([(x, 760), (x, 1060)], 5, (90, 92, 98), taper=False)
    g.stroke([(830, 770), (1090, 770)], 6, (90, 92, 98), taper=False); g.stroke([(830, 1050), (1090, 1050)], 6, (90, 92, 98), taper=False)
    pcs['gate'] = (g, dict(NONE, cut=True, rim=1.2, rim_rgb=(60, 62, 66)))
    pcs['workers'] = _group([man(x, feet(780, 0.13), 0.13, 616 + i, rim=(80, 70, 70), sh_r=-6 + i * 4, **STAFF) for i, x in enumerate((420, 700, 1380))])
    return cv, pcs, dict(lights={'flood': FLOOD})


# ================================================================ inside: the empty hall; a hatch with light coming up
HATCH = (960, 820)


@piece_set
def inside():
    cv = background((30, 30, 34), (14, 14, 16), 621)
    c = Layer(622)
    c.fill([(0, 0), (1920, 0), (1200, 380), (720, 380)], (34, 34, 38), smooth=False)
    c.fill([(0, 1080), (1920, 1080), (1200, 600), (720, 600)], (46, 46, 48), smooth=False)
    c.fill([(0, 0), (720, 380), (720, 600), (0, 1080)], (54, 54, 58), smooth=False)
    c.fill([(1920, 0), (1200, 380), (1200, 600), (1920, 1080)], (50, 50, 54), smooth=False)
    rect(c, 720, 380, 1200, 600, (14, 14, 16))
    for i, k in enumerate((0.05, 0.35, 0.62)):                                                          # empty loading bays down the walls
        for sd in (-1, 1):
            xa, xb = 960 + sd * lerp_(960, 240, k), 960 + sd * lerp_(960, 240, k + 0.16)
            c.fill([(xa, lerp_(160, 400, k)), (xb, lerp_(160, 400, k + 0.16)), (xb, lerp_(1000, 600, k + 0.16)), (xa, lerp_(1000, 600, k))], (24, 24, 26), smooth=False)
            for q in range(6): c.stroke([(xa, lerp_(180, 410, k) + q * 60 * (1 - k)), (xb, lerp_(180, 410, k + 0.16) + q * 54 * (1 - k))], 2, (40, 40, 44), taper=False)
    for k in (0.1, 0.45, 0.7): c.oval(960, lerp_(40, 360, k), lerp_(60, 18, k), lerp_(16, 6, k), (90, 90, 80))
    c.fill([(HATCH[0] - 200, HATCH[1] - 40), (HATCH[0] + 200, HATCH[1] - 40), (HATCH[0] + 240, HATCH[1] + 60), (HATCH[0] - 240, HATCH[1] + 60)], (40, 110, 104), smooth=False)
    c.stroke([(HATCH[0] - 200, HATCH[1] - 40), (HATCH[0] + 200, HATCH[1] - 40), (HATCH[0] + 240, HATCH[1] + 60), (HATCH[0] - 240, HATCH[1] + 60), (HATCH[0] - 200, HATCH[1] - 40)], 10, HAZ, taper=False)
    for x in range(int(HATCH[0] - 220), int(HATCH[0] + 240), 40): c.stroke([(x, HATCH[1] - 40), (x + (x - HATCH[0]) * 0.2, HATCH[1] + 60)], 4, (20, 40, 40), taper=False)
    put(cv, c, cut=False, shadow=None, wash=0.04, pool=0)
    return cv, {}, dict(lights={'hatch': list(HATCH)})


# ================================================================ map: the Volga, the Caspian, Astrakhan; the red star
ASTRA = (980, 520)
PIN = (840, 560)


@piece_set
def map():
    cv = background((200, 186, 150), (170, 154, 120), 631)
    m = Layer(632); r = R(633)
    rect(m, 120, 60, 1800, 1020, (222, 208, 170)); m.shade([(120, 820), (1800, 820), (1800, 1020), (120, 1020)], k=(0.9, 0.88, 0.85), blur=80)
    m.fill([(1080, 700), (1300, 640), (1500, 700), (1560, 900), (1500, 1020), (1100, 1020), (1040, 860)], (130, 170, 180), smooth=True)   # the Caspian
    m.stroke([(560, 60), (640, 200), (700, 330), (820, 420), (940, 480), (1000, 560), (1060, 640), (1100, 720)], 14, (110, 150, 170))          # the Volga
    for k in range(5): m.stroke([(1000 + k * 12, 560), (1060 + k * 20, 700 + k * 6)], 4, (110, 150, 170))
    for _ in range(60): m.dot(r.uniform(140, 1780), r.uniform(80, 1000), r.uniform(1, 2), (180, 166, 130))
    for x in range(120, 1801, 240): m.stroke([(x, 60), (x, 1020)], 1, (190, 176, 140), taper=False)
    for y in range(60, 1021, 240): m.stroke([(120, y), (1800, y)], 1, (190, 176, 140), taper=False)
    m.dot(*ASTRA, 10, (40, 36, 34))
    put(cv, m, rim_rgb=(180, 166, 130))
    pcs = {}
    lab = Layer(634); lab.dot(*ASTRA, 1, (40, 36, 34))
    def post_l(im, off):
        text_on(im, off, ASTRA[0] + 150, ASTRA[1] - 10, 'ASTRAKHAN', FCB, 34, (40, 36, 34)); text_on(im, off, 700, 220, 'VOLGA', FCB, 30, (70, 100, 120), rot=-40)
        text_on(im, off, 1320, 860, 'CASPIAN SEA', FCB, 30, (60, 90, 100)); text_on(im, off, 1000, 500 + 120, '60 km', FCB, 28, (160, 30, 30))
    pcs['labels'] = (lab, NONE, post_l)
    dl = Layer(635); dl.stroke([(PIN[0], PIN[1]), (ASTRA[0], ASTRA[1])], 4, (170, 30, 30)); pcs['dist'] = (dl, NONE)
    p = Layer(636); p.oval(PIN[0], PIN[1] - 60, 26, 26, (200, 30, 30)); p.fill([(PIN[0] - 14, PIN[1] - 50), (PIN[0] + 14, PIN[1] - 50), (PIN[0], PIN[1])], (200, 30, 30), smooth=False)
    p.oval(PIN[0] - 8, PIN[1] - 68, 8, 8, (250, 160, 150)); pcs['pin'] = (p, dict(rim_rgb=(240, 120, 110), shadow=(4, 8)))
    for i, (s, y) in enumerate((('1800s', 300), ('1902', 420), ('1991', 540))):
        tg = Layer(637 + i); rect(tg, 260, y - 40, 500, y + 40, PAPER); tg.dot(280, y, 6, (90, 80, 70))
        pcs[f'date_{i}'] = (tg, CK, lambda im, off, s=s, y=y: text_on(im, off, 390, y, s, FI, 54, (180, 30, 30) if s == '1991' else (40, 36, 34)))
    L = Layer(640)
    pts = [(1500 + (170 if q % 2 == 0 else 72) * math.cos(-math.pi / 2 + q * math.pi / 5), 300 + (170 if q % 2 == 0 else 72) * math.sin(-math.pi / 2 + q * math.pi / 5)) for q in range(10)]
    L.fill(pts, (200, 30, 30), smooth=False)
    sim, soff = sprite(L, rim_rgb=(240, 120, 100), shadow=(6, 10)); pcs['x_star'] = ('img', sim, soff)
    A = np.asarray(sim).copy(); yy = np.arange(A.shape[0])[:, None] + soff[1]; xx = np.arange(A.shape[1])[None, :] + soff[0]
    crack = 1500 * SS + 16 * SS * np.sign(np.sin(yy / (22.0 * SS))) * (np.abs(np.sin(yy / (22.0 * SS))) ** 0.3)    # a jagged crack, top to bottom
    for nm, keep in (('x_star_l', xx < crack - 3 * SS), ('x_star_r', xx > crack + 3 * SS)):
        h = A.copy(); h[..., 3] = np.where(keep, h[..., 3], 0).astype(np.uint8); pcs[nm] = ('img', Image.fromarray(h), soff)
    return cv, pcs, dict(pivots={'x_star_l': [1500, 470], 'x_star_r': [1500, 470], 'pin': list(PIN)})


# ================================================================ file: the desk and its papers
@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}
    f = Layer(651)
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    def post_f(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220)); text_on(im, off, 1150, 490, 'SCP-006', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72)); text_on(im, off, 820, 880, 'OBJECT CLASS: SAFE', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_f)
    lg = Layer(652); logo(lg, 760, 470, 90, (110, 84, 52), MANILA); pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], PAPER, smooth=False); return c
    HEAD = 'Under direct orders of the founder, access is limited to Overseer clearance.'
    LINES = ['Item #: SCP-006', 'Object Class: Safe', '', 'Description: a very small spring 60 km west', 'of Astrakhan. Known to Foundation Command',
             'since the 19th century; secured in 1991 for', 'political reasons. A chemical factory was', 'built on the spot as a disguise.', '',
             'Liquid: "simple mineral water", with an', 'unusual property of "health".']
    c = sheet(653)
    def post_page(im, off):
        tl(im, off, 560, 150, HEAD, FCB, 17, (150, 40, 40))
        text_on(im, off, 960, 210, 'SCP-006  /  FOUNTAIN OF YOUTH', FI, 46, (40, 36, 34))
        for i, s in enumerate(LINES): tl(im, off, 580, 290 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (c, CK, post_page)
    pcs['blank'] = (sheet(654), CK, lambda im, off: text_on(im, off, 960, 210, 'SCP-006  /  FOUNTAIN OF YOUTH', FI, 46, (40, 36, 34)))
    ul = Layer(655); ul.stroke([(578, 552), (1180, 556)], 6, (200, 30, 30)); pcs['ul_political'] = (ul, NONE)       # under 'political reasons'
    ul = Layer(656); ul.stroke([(556, 162), (1340, 166)], 5, (200, 30, 30)); pcs['ul_head'] = (ul, NONE)            # under the header line
    lab = sheet(657)
    EFF = ['DNA regeneration after damage', 'heightened cellular duplication', 'much improved tissue repair', 'immune system: frightening increase']
    def post_lab(im, off):
        text_on(im, off, 960, 200, 'LAB REPORT  1902', FI, 54, (40, 36, 34)); tl(im, off, 600, 300, 'Sample: simple mineral water.', FCB, 28, (40, 36, 34))
        tl(im, off, 600, 360, 'Unusual property: "health".', FCB, 28, (40, 36, 34))
        for i, s in enumerate(EFF): tl(im, off, 700, 500 + i * 100, s, FCB, 30, (40, 36, 34))
    for i in range(4): rect(lab, 600, 474 + i * 100, 652, 526 + i * 100, (250, 248, 240)); lab.stroke([(600, 474 + i * 100), (652, 474 + i * 100), (652, 526 + i * 100), (600, 526 + i * 100), (600, 474 + i * 100)], 3, (40, 36, 34), taper=False)
    pcs['labsheet'] = (lab, CK, post_lab)
    for i in range(4):
        tk = Layer(658 + i); tk.stroke([(604, 498 + i * 100), (624, 522 + i * 100), (664, 462 + i * 100)], 9, (200, 30, 30)); pcs[f'tick_{i}'] = (tk, NONE)
    RUL = ['SPECIAL CONTAINMENT PROCEDURES', '', '1. Class VI suits. Briefing 006-B or 006-C.', '   006-A is O5 only. Suits tested in a pool:', '   any air bubble means a leak.',
           '2. On contact: "Procedure 006-Xi-12".', '3. Removal of liquid: approval of THREE O5.', '   Quad-Sealant Container, armed guard.',
           '4. Contact: confinement, study, termination.', '   Incineration is most effective.', '   Full report: SCP006-TerO5.']
    m = sheet(663, 540, 140, 1380, 960); m.dot(960, 170, 14, (180, 30, 30))
    def post_memo(im, off):
        for i, s in enumerate(RUL): tl(im, off, 580, 230 + i * 62, s, FCB if i else FI, 27 if i else 40, (40, 36, 34))
    pcs['memo'] = (m, CK, post_memo)
    for i, (y, n) in enumerate(((354, 3), (540, 1), (602, 2), (726, 3))):
        h = Layer(664 + i); rect(h, 570, y - 26, 1360, y - 26 + 62 * n, (240, 200, 60)); pcs[f'hl_{i}'] = (h, dict(NONE, wash=0))
    ci = Layer(668); ci.stroke(ell(1010, 602, 140, 40, 0.2, 2 * math.pi + 0.5), 7, (200, 30, 30)); pcs['circle'] = (ci, NONE)   # round 'THREE O5'
    rf = Layer(669); rect(rf, 570, 824, 1360, 876, (240, 200, 60)); pcs['hl_ref'] = (rf, dict(NONE, wash=0))
    cb = Layer(670); rect(cb, 300, 80, 1620, 1000, (150, 112, 70)); r = R(671)
    for _ in range(500): cb.dot(r.uniform(310, 1610), r.uniform(90, 990), r.uniform(1, 3), (120, 86, 50))
    pcs['cork'] = (cb, dict(rim_rgb=(110, 80, 50)))
    tb = Layer(672); tb.fill([(1040, 820), (1400, 812), (1408, 940), (1046, 948)], (120, 28, 40), smooth=False)
    pcs['tab'] = (tb, dict(rim_rgb=(200, 120, 120)), lambda im, off: text_on(im, off, 1224, 880, '006-A: O5 ONLY', FB, 34, (240, 230, 220), rot=1.2))
    cl = Layer(673)
    cl.fill([(600, 120), (1320, 112), (1330, 980), (610, 990)], (120, 84, 50), smooth=False); cl.fill([(640, 180), (1280, 172), (1290, 950), (650, 958)], (232, 228, 214), smooth=False)
    cl.fill([(850, 90), (1070, 88), (1070, 186), (850, 188)], STEEL_L, smooth=False)
    for i in range(8):
        y = 640 + i * 40
        if i % 4 != 3: cl.stroke([(700, y), (700 + R(674 + i).uniform(300, 520), y - 4)], 5, (110, 106, 100), taper=False)
    def post_cl(im, off):
        text_on(im, off, 965, 270, 'BRIEFING 006-B', FB, 52, (24, 22, 24)); text_on(im, off, 965, 380, 'EXTREME TOXICITY', FI, 72, (180, 24, 28))
        text_on(im, off, 965, 480, 'ONE DROP IS LETHAL', FB, 40, (24, 22, 24)); text_on(im, off, 965, 570, 'ON CONTACT: PROCEDURE 006-Xi-12', FCB, 26, (40, 36, 36))
    pcs['clip'] = (cl, dict(rim_rgb=(200, 170, 130)), post_cl)
    ci2 = Layer(675); ci2.stroke(ell(830, 1010, 110, 30, 0.2, 2 * math.pi + 0.5), 7, (200, 30, 30)); pcs['circle_tab'] = (ci2, NONE)
    def st(nm, lines, w, h, rgb=RED, rot=0, seed=0):
        s_ = stamp(lines, w, h, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, 960, 540))
    st('st_title', ['SCP-006', 'THE FOUNTAIN OF YOUTH'], 1300, 380, rot=4, seed=1)
    st('st_contact', ['CONTACT =', 'TERMINATION'], 900, 300, rot=-6, seed=2)
    st('st_safe', ['OBJECT CLASS', 'SAFE'], 800, 280, rgb=(40, 120, 60), rot=5, seed=3)
    st('st_o5', ['APPROVAL:', 'O5 x 3'], 800, 280, rot=-4, seed=4)
    st('st_political', ['POLITICAL', 'REASONS'], 800, 280, rot=6, seed=5)
    st('st_cover', ['COVER', 'STORY'], 760, 280, rot=-5, seed=6)
    st('st_incin', ['INCINERATION'], 1000, 220, rot=-4, seed=7)
    st('st_missing', ['REPORT', 'NOT IN FILE'], 820, 280, rgb=(60, 60, 60), rot=5, seed=8)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=9)
    st('st_health', ['"HEALTH"'], 760, 200, rgb=(40, 120, 60), rot=-3, seed=10)
    st('st_tested', ['TESTED', 'ON PEOPLE?'], 820, 280, rot=4, seed=11)
    return cv, pcs


# ================================================================ lab: three petri dishes, a lizard, a bird in a cage
DISH = [(560, 640), (960, 660), (1360, 640)]


@piece_set
def lab():
    cv = background((190, 196, 198), (150, 156, 158), 681)
    b = Layer(682)
    rect(b, -20, 560, 1940, 1100, (200, 204, 206)); b.stroke([(-20, 560), (1940, 560)], 8, (150, 154, 156), taper=False)
    for x in range(-20, 1940, 160): b.stroke([(x, 0), (x, 560)], 1.4, (170, 176, 178), taper=False)
    for x, y in DISH: b.oval(x, y, 170, 70, (150, 160, 166)); b.oval(x, y - 6, 156, 60, (230, 232, 220)); b.oval(x, y - 10, 140, 50, (220, 214, 170))
    put(cv, b, rim_rgb=(170, 176, 178))
    pcs = {}
    r = R(683)
    for i, (x, y) in enumerate(DISH):
        L = Layer(684 + i)
        for _ in range(26): L.oval(x + r.uniform(-90, 90), y - 10 + r.uniform(-28, 28), r.uniform(14, 34), r.uniform(8, 18), mix((60, 40, 70), (120, 90, 40), r.uniform(0, 1)))
        pcs[f'bloom_{i}'] = (L, NONE)
    lz = Layer(687); lz.fill([(300, 960), (380, 930), (480, 940), (560, 970), (480, 990), (380, 990)], (90, 120, 70), smooth=True)
    lz.stroke([(300, 960), (220, 980), (160, 1000)], 14, (90, 120, 70)); lz.oval(570, 966, 30, 20, (90, 120, 70)); lz.dot(580, 960, 4, (20, 20, 20))
    for x in (360, 470): lz.stroke([(x, 980), (x - 20, 1010)], 8, (80, 108, 62))
    pcs['lizard'] = (lz, dict(rim_rgb=(150, 180, 120), shadow=(3, 5)))
    bc = Layer(688)
    for k in range(9): a = k / 8; bc.stroke([(1500 + a * 260, 760), (1500 + a * 260, 1000)], 3, (150, 140, 90), taper=False)
    bc.stroke(ell(1630, 760, 130, 60, math.pi, 2 * math.pi, 20), 4, (150, 140, 90), taper=False); bc.stroke([(1490, 1000), (1770, 1000)], 8, (150, 140, 90), taper=False)
    bc.oval(1630, 900, 50, 40, (200, 170, 60)); bc.oval(1666, 868, 24, 22, (200, 170, 60)); bc.fill([(1686, 866), (1712, 872), (1686, 878)], (220, 120, 40), smooth=False); bc.dot(1672, 862, 4, (20, 20, 20))
    bc.stroke([(1600, 940), (1660, 940)], 4, (120, 80, 40), taper=False)
    pcs['bird'] = (bc, dict(rim_rgb=(220, 200, 140), shadow=(3, 5)))
    return cv, pcs


# ================================================================ chimp: the cage, an old grey chimpanzee and the same one young
def chimp_art(L, cx, cy, s, fur, muzzle, stoop):
    P = lambda u, v: (cx + u * s, cy + v * s)
    L.fill([P(-150, 40 + stoop * 40), P(-120, -140 + stoop * 60), P(0, -200 + stoop * 80), P(120, -140 + stoop * 60), P(160, 60), P(130, 300), P(-130, 300)], fur)   # body
    hx, hy = P(stoop * 50, -260 + stoop * 100)
    L.oval(hx, hy, 92 * s, 96 * s, fur); L.oval(hx, hy + 30 * s, 64 * s, 50 * s, muzzle)                                          # head, muzzle
    for sd in (-1, 1): L.oval(hx + sd * 96 * s, hy - 6 * s, 26 * s, 34 * s, muzzle); L.dot(hx + sd * 30 * s, hy - 16 * s, 8 * s, (20, 14, 10))
    L.stroke([(hx - 30 * s, hy - 40 * s), (hx + 30 * s, hy - 40 * s)], 10 * s, mix(fur, (0, 0, 0), 0.3))                          # brow
    L.stroke([(hx - 26 * s, hy + 50 * s), (hx + 26 * s, hy + 50 * s)], 4 * s, (40, 26, 22))
    for sd in (-1, 1):
        L.stroke([P(sd * 130, -100 + stoop * 60), P(sd * 210, 120), P(sd * 120, 290)], 56 * s, fur); L.oval(*P(sd * 120, 300), 36 * s, 26 * s, muzzle)
    for sd in (-1, 1): L.oval(*P(sd * 80, 310), 60 * s, 34 * s, fur)


@piece_set
def chimp():
    cv = background((70, 66, 60), (30, 28, 26), 691)
    b = Layer(692); rect(b, -20, 820, 1940, 1100, (60, 56, 50)); rect(b, -20, -20, 1940, 820, (84, 80, 74))
    for x in range(-20, 1940, 120): b.stroke([(x, -20), (x, 820)], 1.6, (70, 66, 60), taper=False)
    put(cv, b, cut=False, shadow=None)
    pcs = {}
    o = Layer(693); chimp_art(o, 900, 560, 1.15, (96, 88, 82), (190, 176, 160), 1.0); pcs['old'] = (o, dict(rim_rgb=(170, 160, 150), shadow=(6, 10)))
    y = Layer(694); chimp_art(y, 900, 540, 1.15, (36, 28, 24), (196, 160, 130), 0.0); pcs['young'] = (y, dict(rim_rgb=(170, 150, 130), shadow=(6, 10)))
    bw = Layer(695); bw.oval(1260, 900, 110, 36, STEEL_D); bw.oval(1260, 890, 96, 26, (110, 170, 168)); pcs['bowl'] = (bw, dict(rim_rgb=(190, 196, 200), shadow=(4, 6)))
    bars = Layer(696)
    for x in range(40, 1920, 150): bars.stroke([(x, -20), (x, 1100)], 18, (60, 62, 66), taper=False); bars.stroke([(x - 5, -20), (x - 5, 1100)], 4, (130, 134, 140), taper=False)
    bars.stroke([(-20, 120), (1940, 120)], 20, (60, 62, 66), taper=False); bars.stroke([(-20, 1000), (1940, 1000)], 20, (60, 62, 66), taper=False)
    pcs['bars'] = (bars, dict(rim_rgb=(140, 144, 150), shadow=(10, 14)))
    return cv, pcs, dict(depth={'bars': 1.5})


# ================================================================ brief: the briefing room
@piece_set
def brief():
    cv = background((50, 54, 60), (24, 26, 30), 701)
    b = Layer(702); rect(b, -20, -20, 1940, 1100, (56, 60, 66)); rect(b, -20, 780, 1940, 1100, (40, 42, 46))
    rect(b, 560, 140, 1360, 600, (30, 40, 50)); b.stroke([(560, 140), (1360, 140), (1360, 600), (560, 600), (560, 140)], 10, (120, 124, 130), taper=False)
    put(cv, b, rim_rgb=(100, 104, 110))
    pcs = {}
    sc = Layer(703); rect(sc, 580, 160, 1340, 580, (40, 52, 64))
    def post_sc(im, off):
        text_on(im, off, 960, 260, 'BRIEFING 006-B', FB, 54, (230, 230, 226)); text_on(im, off, 960, 380, 'EXTREME TOXICITY', FI, 90, (230, 50, 40))
        text_on(im, off, 960, 490, 'ONE DROP IS LETHAL', FB, 44, (230, 230, 226))
    pcs['screen'] = (sc, NONE, post_sc)
    pcs['commander'] = man(1500, feet(900, 0.3), 0.3, 704, rim=(120, 124, 130), sh_r=-80, el_r=-40, hand_r='point', face='stern', **GUARD)
    rows = []
    for j, (y, k) in enumerate(((1180, 0.34), (1300, 0.42))):
        for i in range(5 - j):
            x = 260 + i * 360 + j * 180
            rows.append(man(x, feet(y, k), k, 705 + j * 10 + i, rim=(150, 150, 150), back=True, after=suited(gloves=False) if (i + j) % 2 else None,
                            **(SUIT if (i + j) % 2 else dict(STAFF, hair='short'))))
    pcs['staff'] = _group(rows)
    return cv, pcs


# ================================================================ suit: the locker room; the diver standing in her suit; her black glove
@piece_set
def suit():
    cv = background((96, 100, 104), (54, 56, 60), 711)
    b = Layer(712); rect(b, -20, 860, 1940, 1100, (70, 72, 74))
    for i in range(10): rect(b, 60 + i * 190, 120, 230 + i * 190, 860, (70, 90, 110)); b.dot(210 + i * 190, 480, 7, (40, 40, 44))
    for i in range(10):
        for q in range(4): rect(b, 90 + i * 190, 160 + q * 18, 200 + i * 190, 168 + q * 18, (50, 64, 80))
    put(cv, b, rim_rgb=(120, 140, 160))
    pcs = {}
    pcs['diver'] = man(960, feet(1040, 0.5), 0.5, 713, after=suited(), rim=(220, 230, 230), sh_r=-14, el_r=-10, sh_l=14, el_l=10, face='normal', **SUIT, skin=(222, 190, 164))
    g = Layer(714); limb(g, (1980, 900), (1300, 640), 170, 150, WHITE_S); g.fill([(1380, 600), (1430, 700), (1400, 720), (1350, 620)], HAZ)
    SP.suit(True); hand(g, (1290, 630), -110, 'open', 4.0, (26, 26, 30), side=-1, glove=True, nails=False); SP.suit(False)
    g.stroke([(1240, 620), (1180, 560), (1120, 520)], 3, (70, 70, 76))
    pcs['glove'] = (g, dict(rim_rgb=(150, 150, 160), shadow=(8, 12)))
    return cv, pcs


# ================================================================ pool: the test pool, the diver hanging still underwater
@piece_set
def pool():
    cv = background((20, 60, 60), (6, 20, 22), 721)
    w = Layer(722); rect(w, -20, -20, 1940, 1100, (60, 150, 150))
    for x in range(0, 1940, 90): w.stroke([(x, -20), (x, 1100)], 2, (40, 104, 104), taper=False)
    for y in range(0, 1100, 90): w.stroke([(-20, y), (1940, y)], 2, (40, 104, 104), taper=False)
    rect(w, -20, 900, 1940, 1100, (40, 110, 110)); w.stroke([(960, 900), (960, 1100)], 30, (20, 40, 60), taper=False)
    w.vgrad(0, 1100, (1.2, 1.2, 1.2), (0.6, 0.6, 0.6))
    for k in range(8): w.light([(100 + k * 240, -20), (170 + k * 240, -20), (300 + k * 220, 1100), (220 + k * 220, 1100)], k=(1.1, 1.16, 1.14), blur=40)
    put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    pcs['diver'] = man(960, 330, 0.36, 723, after=suited(), rim=(200, 230, 230), sh_r=-60, el_r=-20, sh_l=60, el_l=20, hand_r='open', hand_l='open',
                       hip_r=-10, kn_r=14, hip_l=10, kn_l=-14, face='calm', **SUIT)
    sf = Layer(724)
    for k in range(14): sf.stroke([(k * 150 - 20, 30 + 10 * math.sin(k)), (k * 150 + 60, 20 + 10 * math.cos(k)), (k * 150 + 130, 34)], 6, (180, 240, 236))
    pcs['surface'] = (sf, NONE)
    pcs['bubble'] = ('img', bubble_img(16), (int(1010 * SS), int(560 * SS)))
    return cv, pcs, dict(pivots={'diver': [960, 600]})


# ================================================================ faces: close-ups
@piece_set
def faces():
    cv = background((40, 60, 62), (14, 22, 24), 731)
    pcs = {}
    k = 1.2
    pcs['visor_calm'] = man(960, 660, k, 732, after=suited(gloves=False), rim=(200, 220, 220), face='calm', **SUIT, skin=(222, 190, 164))
    pcs['visor_afraid'] = man(960, 660, k, 732, after=suited(gloves=False), rim=(200, 220, 220), face='afraid', look=(0.2, 0.1), **SUIT, skin=(222, 190, 164))
    opn = dict(SUIT, **DIVER_HAIR)
    pcs['open_afraid'] = man(960, 660, k, 733, rim=(220, 200, 190), face='afraid', **opn)
    pcs['open_shut'] = man(960, 660, k, 733, after=shut_eyes, rim=(220, 200, 190), face='calm', **opn)
    def radio(l, m):
        J = m.J(); rect(l, J['wr_r'][0] - 40, J['wr_r'][1] - 150, J['wr_r'][0] + 40, J['wr_r'][1] + 20, (30, 32, 34)); l.stroke([(J['wr_r'][0] + 20, J['wr_r'][1] - 150), (J['wr_r'][0] + 30, J['wr_r'][1] - 260)], 10, (30, 32, 34))
    pcs['commander'] = man(960, 660, k, 734, after=radio, rim=(140, 144, 150), sh_r=-150, el_r=-30, hand_r='grip', face='stern', **GUARD)
    return cv, pcs


# ================================================================ carry: a dark corridor, the guards and the sealed container, a car
@piece_set
def carry():
    cv = background((34, 36, 40), (16, 16, 18), 741)
    c = Layer(742)
    c.fill([(0, 0), (1920, 0), (1140, 420), (780, 420)], (40, 42, 46), smooth=False)
    c.fill([(0, 1080), (1920, 1080), (1140, 600), (780, 600)], (50, 52, 54), smooth=False)
    c.fill([(0, 0), (780, 420), (780, 600), (0, 1080)], (60, 62, 66), smooth=False)
    c.fill([(1920, 0), (1140, 420), (1140, 600), (1920, 1080)], (56, 58, 62), smooth=False)
    rect(c, 780, 420, 1140, 600, (120, 130, 140))                                                         # the open door at the end: night, a car
    rect(c, 800, 520, 1120, 600, (20, 20, 24)); c.fill([(840, 540), (1080, 540), (1060, 500), (870, 500)], (20, 20, 24), smooth=False)
    for k in (0.15, 0.5, 0.75): c.oval(960, lerp_(40, 400, k), lerp_(60, 18, k), lerp_(16, 6, k), (170, 170, 160))
    put(cv, c, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    def can_between(l, m):
        J = m.J(); canart(l, J['wr_l'][0] + 70 * m.k, J['wr_l'][1] + 20 * m.k, 1.6 * m.k)
    pcs['guards'] = _group([man(860, feet(1000, 0.4), 0.4, 743, rim=(110, 116, 124), back=True, sh_l=-30, el_l=-30, after=can_between, **GUARD),
                            man(1080, feet(1000, 0.4), 0.4, 744, rim=(110, 116, 124), back=True, sh_r=30, el_r=30, **GUARD)])
    return cv, pcs, dict(lights={'car': [(880, 560), (1040, 560)]}, pivots={'guards': [960, 1000]})


# ================================================================ door: outside the burn room
BULB = (960, 170)


@piece_set
def door():
    cv = background((50, 52, 56), (22, 22, 24), 751)
    b = Layer(752); rect(b, -20, 880, 1940, 1100, (40, 40, 42))
    rect(b, 700, 220, 1220, 900, STEEL); b.stroke([(700, 220), (1220, 220), (1220, 900), (700, 900), (700, 220)], 8, STEEL_D, taper=False)
    for q in ((724, 244), (1196, 244), (724, 876), (1196, 876)): b.dot(*q, 9, STEEL_D)
    b.oval(960, 460, 110, 110, STEEL_D); b.oval(960, 460, 88, 88, (14, 16, 20)); rect(b, 1160, 520, 1200, 640, (60, 62, 66))
    b.oval(*BULB, 26, 26, (60, 10, 10)); rect(b, 930, 140, 990, 150, (30, 30, 30))
    rect(b, 1380, 420, 1500, 600, (60, 64, 60)); b.oval(1440, 470, 14, 14, (40, 10, 10))
    put(cv, b, rim_rgb=(130, 134, 140))
    pcs = {}
    lv = Layer(753); lv.stroke([(1440, 560), (1440, 470)], 18, (170, 30, 30), taper=False); lv.oval(1440, 466, 20, 20, (40, 40, 40))
    pcs['lever'] = (lv, dict(rim_rgb=(220, 120, 110), shadow=(4, 6)))
    pcs['guard'] = man(1620, feet(1000, 0.4), 0.4, 754, rim=(110, 116, 124), sh_r=-120, el_r=-40, hand_r='grip', face='blank', **GUARD)
    return cv, pcs, dict(pivots={'lever': [1440, 560]}, lights={'bulb': list(BULB), 'switch': [1440, 470]})


# ================================================================ burn: inside the burn room
NOZZ = [(150, 300), (1770, 300), (150, 860), (1770, 860)]
PORT = (1480, 420)


@piece_set
def burn():
    cv = background((40, 40, 44), (14, 14, 16), 761)
    r = R(762)
    w = Layer(763); rect(w, -20, -20, 1940, 1100, (62, 64, 68))
    for x in range(0, 1940, 180):
        w.stroke([(x, -20), (x, 880)], 3, (44, 46, 50), taper=False)
        for y in range(40, 880, 120): w.dot(x + 10, y, 4, (90, 92, 96)); w.dot(x - 10, y, 4, (90, 92, 96))
    w.shade([(-20, 600), (1940, 600), (1940, 880), (-20, 880)], k=(0.4, 0.38, 0.36), blur=120)                 # soot up the walls
    rect(w, -20, 880, 1940, 1100, (16, 16, 16))                                                                # the grate floor
    for x in range(-20, 1940, 50): w.stroke([(x, 880), (x + (x - 960) * 0.25, 1100)], 4, (50, 50, 52), taper=False)
    for y in (900, 930, 970, 1020, 1080): w.stroke([(-20, y), (1940, y)], 4, (50, 50, 52), taper=False)
    for _ in range(700): w.dot(r.uniform(-20, 1940), r.uniform(886, 1100), r.uniform(3, 9), mix((80, 78, 76), (130, 126, 120), r.uniform(0, 1)))
    for _ in range(50): w.dot(r.uniform(100, 1820), r.uniform(900, 1090), r.uniform(2, 5), (236, 232, 222))   # the white flecks
    rect(w, 1300, 200, 1660, 880, STEEL); w.stroke([(1300, 200), (1300, 880)], 6, STEEL_D, taper=False)          # the door
    w.oval(*PORT, 84, 84, STEEL_D); w.oval(*PORT, 66, 66, (14, 16, 20))
    w.oval(1480, 150, 22, 22, (60, 10, 10))
    for x, y in NOZZ: w.oval(x, y, 50, 50, STEEL_D); w.oval(x, y, 30, 30, (20, 20, 22)); w.oval(x, y, 12, 12, (6, 6, 6))
    w.stroke([(150, 250), (150, -20)], 18, (54, 56, 60), taper=False); w.stroke([(1770, 250), (1770, -20)], 18, (54, 56, 60), taper=False)
    put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    g = Layer(764); g.oval(PORT[0] + 6, PORT[1] + 26, 60, 64, (40, 42, 40)); g.fill([(PORT[0] - 36, PORT[1] + 8), (PORT[0] + 48, PORT[1] + 8), (PORT[0] + 44, PORT[1] + 36), (PORT[0] - 32, PORT[1] + 36)], (110, 140, 150), smooth=False)
    pcs['guard'] = (g, NONE)
    opn = dict(SUIT, **DIVER_HAIR); k = 0.46
    pcs['diver_wait'] = man(820, feet(1020, k), k, 765, rim=(200, 190, 180), face='afraid', sh_r=-10, el_r=-6, sh_l=10, el_l=6, **opn)
    pcs['diver_shut'] = man(820, feet(1020, k), k, 765, after=shut_eyes, rim=(200, 190, 180), face='calm', sh_r=-10, el_r=-6, sh_l=10, el_l=6, **opn)
    pcs['diver_look'] = man(820, feet(1020, k), k, 765, rim=(200, 190, 180), face='afraid', look=(0, 0.5), head=8, sh_r=-10, el_r=-6, sh_l=10, el_l=6, **opn)
    for nm, rgb, ln in (('pilot', (110, 170, 255), 40), ('fire', (255, 150, 40), 380)):
        L = Layer(766 if nm == 'pilot' else 767)
        for x, y in NOZZ:
            dx, dy = (820 - x), (640 - y); n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
            for q in range(5 if nm == 'fire' else 2):
                a = (q - 2) * 0.18; ux, uy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
                L.stroke([(x, y), (x + ux * ln * 0.5, y + uy * ln * 0.5 - 10), (x + ux * ln, y + uy * ln - 30)], (70 if nm == 'fire' else 16), rgb)
                if nm == 'fire': L.stroke([(x, y), (x + ux * ln * 0.6, y + uy * ln * 0.6 - 10)], 30, (255, 230, 150))
        pcs[nm] = (L, NONE)
    return cv, pcs, dict(lights={'nozz': NOZZ, 'bulb': [1480, 150], 'port': list(PORT)})


# ================================================================ glove: ECU, her glove underwater; a split seam; the bubble
SEAM = (1060, 470)


@piece_set
def glove():
    cv = background((20, 70, 70), (6, 24, 24), 771)
    w = Layer(772); rect(w, -20, -20, 1940, 1100, (26, 86, 86)); r = R(773)
    for _ in range(200): w.dot(r.uniform(-20, 1940), r.uniform(-20, 1100), r.uniform(1, 3), (60, 140, 136))
    w.vgrad(0, 1100, (1.25, 1.25, 1.2), (0.55, 0.55, 0.6))
    put(cv, w, cut=False, shadow=None, wash=0, pool=0)
    pcs = {}
    h = Layer(774)
    limb(h, (300, 1180), (860, 680), 200, 170, WHITE_S); h.stroke([(380, 1120), (880, 700)], 3, WHITE_D); h.fill([(720, 760), (900, 640), (930, 690), (750, 810)], HAZ)
    SP.suit(True); hand(h, (900, 640), 125, 'relaxed', 4.6, (30, 30, 34), side=1, glove=True, nails=False); SP.suit(False)
    h.stroke([(930, 620), (1000, 540), (1060, 470)], 3, (70, 70, 76))
    pcs['hand'] = (h, dict(rim_rgb=(120, 160, 160)))
    pcs['bubble'] = ('img', bubble_img(22), (int((SEAM[0] - 24) * SS), int((SEAM[1] - 24) * SS)))
    return cv, pcs


# ================================================================ hand: her bare hand; the old burn scar
SCAR = (730, 480)


@piece_set
def hand_():
    cv = background((50, 50, 54), (18, 18, 20), 781)
    pcs = {}
    h = Layer(782); limb(h, (300, 1180), (820, 680), 180, 150, WHITE_S)
    hand(h, (840, 660), 125, 'open', 4.6, SKIN, side=1)
    h.light(oval=(1000, 540, 260, 180), k=(1.15, 1.1, 1.08), blur=60)
    pcs['hand'] = (h, dict(rim_rgb=(220, 190, 170), shadow=(8, 12)))
    s = Layer(783); cx, cy = SCAR
    s.fill([(cx - 80, cy + 10), (cx - 40, cy - 30), (cx + 30, cy - 46), (cx + 80, cy - 20), (cx + 60, cy + 4), (cx, cy + 10), (cx - 20, cy + 36), (cx - 60, cy + 40)], (214, 160, 146))
    for q in range(7): s.stroke([(cx - 66 + q * 18, cy - 20 + (q % 3) * 14), (cx - 52 + q * 18, cy + (q % 2) * 12)], 2, (176, 116, 104))
    s.light(oval=(cx, cy - 14, 50, 18), k=(1.25, 1.2, 1.2), blur=10)
    pcs['scar'] = (s, NONE)
    return cv, pcs


SETS['hand'] = SETS.pop('hand_')


# ================================================================ o5: the boardroom of shadows
COUNCIL = [(260, 520, 0.85), (520, 480, 0.9), (1400, 480, 0.9), (1660, 520, 0.85)]
BOSS = (960, 420)


@piece_set
def o5():
    cv = background((70, 72, 76), (30, 30, 34), 791)
    b = Layer(792); rect(b, -20, -20, 1940, 1100, (86, 88, 92))
    rect(b, 560, 80, 1360, 520, (50, 74, 120)); b.stroke([(560, 80), (1360, 80), (1360, 520), (560, 520), (560, 80)], 10, (150, 156, 166), taper=False)
    b.vgrad(0, 1100, (1.0, 1.0, 1.0), (0.6, 0.6, 0.62))
    put(cv, b, cut=False, shadow=None)
    pcs = {}
    sc = Layer(793); sc.dot(960, 300, 1, (50, 74, 120)); pcs['screen'] = (sc, NONE, lambda im, off: text_on(im, off, 960, 300, 'O5', FI, 220, (70, 96, 140)))
    c = Layer(794); r = R(795)
    for x, y, s in COUNCIL: hx, hy = shadow(c, x, y, s, r); face_marks(c, hx, hy, s)
    pcs['council'] = (c, NONE)
    for nm, stoop, dy in (('boss_old', 1.0, 80), ('boss_young', 0.0, 0)):
        L = Layer(796); hx, hy = shadow(L, BOSS[0], BOSS[1] + dy, 0.95, r, stoop=stoop, arm=(BOSS[0] + 200, BOSS[1] - 120 + dy)); face_marks(L, hx, hy, 0.95)
        pcs[nm] = (L, NONE)
    k = Layer(797); canart(k, BOSS[0] + 200, BOSS[1] - 190, 0.9); pcs['can'] = (k, dict(rim_rgb=(220, 220, 226)))
    t = Layer(798); rect(t, -20, 860, 1940, 1100, (40, 30, 26)); t.stroke([(-20, 860), (1940, 860)], 10, (70, 54, 44), taper=False)
    t.fill([(780, 900), (1140, 892), (1160, 1060), (790, 1070)], (90, 40, 150), smooth=False)
    pcs['table'] = (t, dict(cut=False), lambda im, off: [text_on(im, off, 970, 960, '006-A', FI, 70, (240, 230, 250), rot=1.4),
                                                       text_on(im, off, 970, 1030, 'FOR US ONLY', FB, 34, (240, 230, 250), rot=1.4)])
    return cv, pcs, dict(pivots={'can': [BOSS[0] + 200, BOSS[1] - 190]})


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        save(n, r[0], r[1], r[2] if len(r) > 2 else None)
