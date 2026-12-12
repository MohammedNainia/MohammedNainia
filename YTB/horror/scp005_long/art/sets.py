"""Cut-out sets for SCP-005 THE SKELETON KEY (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-4.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The key is the Short's design (skeleton/art/sets.py: key_art), drawn here at 16:9. Red light = locked, green = open: the lights
themselves are glows added in anim.py at the points listed in each set's meta (lights).
  keypad    a steel keypad on a concrete wall; the key above it, pointing down
  locks     a row of four: an old padlock (its shackle is a piece), a card reader, a steel door bolt, a safe dial; the key
  case      the glass case on its steel podium, the key on velvet, the lid, the case's keypad lock
  file      the desk: folder, the page, the memo of rules, the unknowns card, the appendix chart, the blank page, a pass, stamps
  facility  night: fence, floodlights, the building and its lit door, the gate; the man in the long coat; a guard
  cctv      a grainy corridor: doors standing open; the man walking toward us, his fist, a guard's hand
  tray      the key big on black velvet, its tag, a steel tray edge, a gloved hand
  drawer    a grandmother's drawer: thimble, buttons, spools, old keys, our key among them
  rules     a break room: the vending machine and a falling snack; a row of lockers with doors that swing; a hand with the key
  home      a front door at night, porch light; a figure from behind, the door that opens
  test      the white test cell behind glass: the painting with a hidden keyhole, the keypad on a stand, the table of ordinary
            things (book, clock, music box), the volunteer, two researchers with clipboards, a gloved hand with the key
  cell      the researcher in the cell at night, the key in her fist; the door behind her
  faces     her face close: eyes open, eyes shut; the volunteer's blank face; the man in the coat
  corridor  a long line of steel doors with indicator lights, hazard stripes, caged lamps
  fist      her bare palm with the key; her fist, knuckles white, the bow between her fingers
  gate      night: fence, razor wire, floodlights, a watchtower, the painted SITE-19 BOUNDARY line; her, walking; her foot
  grass     morning: dark grass past the yellow line, the key lying in it; a gloved hand; two guards and a Level 4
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
KS = _load('skel_sets', os.path.join(HOR, 'skeleton', 'art', 'sets.py'))   # the Short's key
from puppet import hand, limb, SKIN, GLOVE
text_on, stamp, logo, graded, at = S1.text_on, S1.stamp, S1.logo, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
key_art, mix = KS.key_art, KS.mix
BRASS, BRASS_D, BRASS_L, PATINA = KS.BRASS, KS.BRASS_D, KS.BRASS_L, KS.PATINA
STEEL, STEEL_D, STEEL_L, CELL, CELL_D, HAZ = KS.STEEL, KS.STEEL_D, KS.STEEL_L, KS.CELL, KS.CELL_D, KS.HAZ
CONC, CONC_D = (120, 120, 116), (86, 86, 84)
ROOT = os.path.join(HERE, 'out', 'sprites')
SETS = {}
NONE = dict(shadow=None, cut=False, wash=0, pool=0)
KEYK = dict(rim_rgb=(210, 170, 110), shadow=(6, 10))
FB = 'C:/Windows/Fonts/arialbd.ttf'


def tl(im, off, x, y, s, font, size, fill):
    """left-aligned text on a finished sprite at canvas (x, y): no clipping on long lines"""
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


def man(x, y, k, seed, after=None, rim=(170, 160, 150), **pose):
    l = Layer(seed); m = Man(x, y, k, **pose); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def feet(y_feet, k): return y_feet - 1310 * k                          # the neck point that puts a Man's feet on y_feet


def keyl(seed, x, y, ang=0.0, s=1.0, tag=True, dark=0.0):
    k = Layer(seed); key_art(k, x, y, ang=ang, s=s, tag=tag, seed=7, dark=dark)
    post = (lambda im, off: text_on(im, off, *KS.key_tag_text(x, y, ang, s)[0], 'SCP-005', FCB, 20 * s, (40, 36, 36), rot=-math.degrees(ang) - 3)) if tag else None
    return (k, KEYK, post) if post else (k, KEYK)


def rect(l, x0, y0, x1, y1, rgb): l.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, smooth=False)


def wallplate(seed, top=(70, 72, 76), bot=(40, 42, 46), lines=True):
    cv = background(top, bot, seed)
    if lines:
        w = Layer(seed + 1)
        for k in range(6): w.stroke([(-20, 180 * k + 60), (1940, 180 * k + 60)], 2, mix(bot, (0, 0, 0), 0.2), taper=False)
        for k in range(12): w.stroke([(160 * k + 40, -20), (160 * k + 40, 1100)], 1.4, mix(bot, (0, 0, 0), 0.15), taper=False)
        put(cv, w, cut=False, shadow=None, wash=0, pool=0)
    return cv


# researcher: grey coverall, long dark hair, LEVEL 3 badge; volunteer: orange; staff and guards
RES = dict(shirt=(130, 134, 136), shirt_d=(96, 100, 102), pants=(120, 124, 126), pants_d=(88, 92, 94), boots=(34, 32, 30), hair='long',
           hair_c=(24, 18, 16), skin=(222, 190, 164))
DCLASS = dict(shirt=(214, 104, 34), shirt_d=(160, 72, 20), pants=(200, 96, 28), pants_d=(150, 66, 18), boots=(30, 28, 28), hair='bald')
LABC = dict(shirt=(230, 230, 224), shirt_d=(186, 186, 180), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28))
GUARD = dict(shirt=(60, 66, 74), shirt_d=(42, 46, 52), pants=(54, 58, 64), pants_d=(38, 40, 46), boots=(24, 22, 22), hair='helmet', hair_c=(36, 30, 26))
COAT = dict(robe=(64, 58, 52), shirt=(64, 58, 52), shirt_d=(46, 42, 38), pants=(50, 46, 42), pants_d=(36, 32, 30), boots=(26, 22, 20), hair='short',
            hair_c=(70, 60, 50), face='blank')


def badge(l, m, txt_col=(30, 30, 30)):
    x, y = m.J()['sh_r']; k = m.k; rect(l, x + 10 * k, y + 60 * k, x + 90 * k, y + 120 * k, (230, 226, 210))


def shut_eyes(l, m):
    """close a Man's eyes: skin lids and a lash line over both eyes"""
    k = m.k; X, Y = m.x, m.y; hx, hy = X, Y - 150 * k
    for sd in (-1, 1):
        ex, ey = hx + sd * 42 * k, hy + 4 * k
        l.oval(ex, ey, 23 * k, 16 * k, m.p['skin']); l.stroke([(ex - 22 * k, ey + 2 * k), (ex, ey + 8 * k), (ex + 22 * k, ey + 2 * k)], 4 * k + 0.6, (50, 34, 30))


# ================================================================ keypad: the key sinks into a keypad with no keyhole
PAD_LED = (960, 520)


@piece_set
def keypad():
    cv = wallplate(501)
    pcs = {}
    pcs['key'] = keyl(502, 960, 70, ang=math.pi / 2, s=0.9, tag=False)
    p = Layer(503)
    rect(p, 800, 440, 1120, 1000, STEEL); rect(p, 800, 440, 1120, 454, STEEL_L)
    rect(p, 840, 560, 1080, 630, (24, 40, 30))
    for i in range(3):
        for j in range(4):
            x, y = 850 + i * 80, 660 + j * 80
            rect(p, x, y, x + 62, y + 62, STEEL_D); p.stroke([(x, y), (x + 62, y)], 2, STEEL_L, taper=False)
    for q in ((816, 470), (1104, 470), (816, 984), (1104, 984)): p.dot(*q, 6, STEEL_D)
    p.oval(*PAD_LED, 11, 11, (30, 10, 10))
    pcs['pad'] = (p, dict(rim_rgb=(150, 150, 156)), lambda im, off: [text_on(im, off, 881 + (n % 3) * 80, 691 + (n // 3) * 80, s, FB, 28, (190, 190, 196)) for n, s in enumerate('123456789*0#')])
    return cv, pcs, dict(lights={'pad': PAD_LED})


# ================================================================ locks: a padlock, a card reader, a steel door bolt, a safe dial
LX = [240, 720, 1200, 1680]
LOCK_LEDS = {'reader': (720, 420), 'bolt': (1290, 400), 'safe': (1760, 380)}


@piece_set
def locks():
    cv = background((34, 32, 30), (14, 13, 12), 511)
    b = Layer(512)                                                       # four panels on a dark wall
    cols = [(92, 66, 44), (70, 74, 80), (84, 88, 92), (60, 62, 66)]
    for i, x in enumerate(LX): rect(b, x - 220, 120, x + 220, 960, cols[i]); b.shade([(x - 220, 760), (x + 220, 760), (x + 220, 960), (x - 220, 960)], k=(0.7, 0.7, 0.72), blur=60)
    r = R(513)
    for _ in range(60): x = LX[0] + r.uniform(-210, 210); b.stroke([(x, 130), (x + r.uniform(-6, 6), 950)], 1.2, (70, 50, 34), taper=False)   # the old door's grain
    put(cv, b, rim_rgb=(110, 100, 90))
    pcs = {}
    p = Layer(514)                                                       # the old padlock: body and hasp
    rect(p, LX[0] - 150, 420, LX[0] + 150, 460, (60, 58, 56)); p.dot(LX[0] - 130, 440, 8, (40, 38, 36)); p.dot(LX[0] + 130, 440, 8, (40, 38, 36))
    p.fill([(LX[0] - 90, 560), (LX[0] + 90, 560), (LX[0] + 100, 760), (LX[0] - 100, 760)], (120, 90, 50), smooth=True)
    p.light(pts=[(LX[0] - 80, 570), (LX[0] - 20, 570), (LX[0] - 30, 740), (LX[0] - 90, 740)], k=(1.25, 1.2, 1.1), blur=20)
    p.oval(LX[0], 650, 16, 16, (20, 14, 10)); p.fill([(LX[0] - 6, 650), (LX[0] + 6, 650), (LX[0] + 4, 700), (LX[0] - 4, 700)], (20, 14, 10), smooth=False)
    for _ in range(20): p.dot(LX[0] + r.uniform(-90, 90), r.uniform(570, 750), r.uniform(2, 6), (150, 80, 36))
    pcs['padlock'] = (p, dict(rim_rgb=(170, 130, 80)))
    s = Layer(515); s.stroke([(LX[0] - 60, 566), (LX[0] - 60, 470), (LX[0] - 40, 430), (LX[0] + 40, 430), (LX[0] + 60, 470), (LX[0] + 60, 566)], 22, (150, 150, 148), taper=False)
    pcs['shackle'] = (s, dict(rim_rgb=(190, 190, 190), shadow=(4, 6)))
    c = Layer(516)                                                       # the card reader
    rect(c, LX[1] - 110, 360, LX[1] + 110, 700, (30, 32, 36)); rect(c, LX[1] - 80, 470, LX[1] + 80, 620, (46, 50, 56))
    c.stroke([(LX[1] - 50, 540), (LX[1] + 50, 540)], 4, (90, 96, 104), taper=False); c.oval(*LOCK_LEDS['reader'], 9, 9, (30, 10, 10))
    rect(c, LX[1] + 140, 500, LX[1] + 200, 560, (180, 180, 176))       # the handle
    pcs['reader'] = (c, dict(rim_rgb=(120, 124, 130)))
    d = Layer(517)                                                       # the steel door: its bolt housing
    rect(d, LX[2] - 200, 300, LX[2] + 120, 520, STEEL_D)
    for q in ((LX[2] - 180, 320), (LX[2] + 100, 320), (LX[2] - 180, 500), (LX[2] + 100, 500)): d.dot(*q, 8, (40, 40, 44))
    d.oval(*LOCK_LEDS['bolt'], 10, 10, (30, 10, 10)); rect(d, LX[2] + 60, 340, LX[2] + 116, 480, (70, 72, 78))
    pcs['bolthouse'] = (d, dict(rim_rgb=(130, 134, 140)))
    bl = Layer(518); rect(bl, LX[2] - 120, 380, LX[2] + 200, 440, STEEL_L); bl.stroke([(LX[2] - 120, 384), (LX[2] + 200, 384)], 3, (210, 212, 216), taper=False)
    pcs['bolt'] = (bl, dict(rim_rgb=(170, 174, 180), shadow=(3, 5)))
    sf = Layer(519)                                                      # the safe: door and dial
    rect(sf, LX[3] - 200, 200, LX[3] + 200, 900, (46, 50, 46)); rect(sf, LX[3] - 180, 220, LX[3] + 180, 880, (58, 64, 58))
    sf.oval(*LOCK_LEDS['safe'], 9, 9, (30, 10, 10)); sf.stroke([(LX[3] + 120, 520), (LX[3] + 120, 640)], 16, (170, 160, 120))
    pcs['safedoor'] = (sf, dict(rim_rgb=(110, 120, 110)))
    dl = Layer(520); dl.oval(LX[3] - 20, 560, 110, 110, (150, 150, 146)); dl.oval(LX[3] - 20, 560, 86, 86, (60, 62, 60)); dl.oval(LX[3] - 20, 560, 30, 30, (170, 170, 166))
    for k in range(24): a = k / 24 * 2 * math.pi; dl.stroke([(LX[3] - 20 + 92 * math.cos(a), 560 + 92 * math.sin(a)), (LX[3] - 20 + 104 * math.cos(a), 560 + 104 * math.sin(a))], 3, (230, 230, 226), taper=False)
    pcs['dial'] = (dl, dict(rim_rgb=(190, 190, 186), shadow=(4, 6)))
    pcs['key'] = keyl(521, 0, 0, ang=0.0, s=0.5, tag=False)             # a small key drawn at the origin: placed by dx/dy in anim
    return cv, pcs, dict(pivots={'shackle': [LX[0] + 60, 566], 'dial': [LX[3] - 20, 560], 'safedoor': [LX[3] - 200, 560], 'key': [0, 0]},
                         lights=LOCK_LEDS)


# ================================================================ case: the glass case on its podium
CASE_LED = (1210, 760)


@piece_set
def case():
    cv = background((22, 22, 26), (6, 6, 8), 531)
    glow(cv, 960, 300, 420, (200, 210, 230), 0.28)
    pcs = {}
    b = Layer(532)
    rect(b, 520, 700, 1400, 1100, STEEL_D); rect(b, 500, 680, 1420, 712, STEEL_L)
    b.fill([(600, 520), (1320, 520), (1340, 680), (580, 680)], (44, 14, 22), smooth=False)
    r = R(533)
    for _ in range(160): b.dot(r.uniform(600, 1320), r.uniform(530, 670), r.uniform(1, 3), (60, 22, 30))
    rect(b, 1140, 730, 1280, 860, (24, 24, 28))
    for i in range(3):
        for j in range(3): rect(b, 1160 + i * 40, 790 + j * 22, 1186 + i * 40, 806 + j * 22, (70, 72, 78))
    b.oval(*CASE_LED, 8, 8, (40, 10, 10))
    b.shade([(520, 900), (1400, 900), (1400, 1100), (520, 1100)], k=(0.5, 0.5, 0.55), blur=60)
    pcs['podium'] = (b, dict(rim_rgb=(120, 124, 130)))
    pcs['key'] = keyl(534, 780, 580, ang=-0.04, s=0.95)
    g = Layer(535)
    for x0, x1 in ((560, 584), (1336, 1360)): rect(g, x0, 300, x1, 690, (150, 170, 180))
    for k2 in range(3): g.stroke([(680 + k2 * 220, 330), (800 + k2 * 220, 660)], 3, (190, 205, 214), taper=False)
    pcs['glass'] = (g, NONE)
    l = Layer(536); rect(l, 540, 270, 1380, 304, (150, 170, 180)); rect(l, 540, 304, 1380, 312, (70, 80, 86))
    pcs['lid'] = (l, NONE)
    room = Layer(537)                                                    # the vault room around it: a steel door on each side, red lights
    for x in (140, 1780):
        rect(room, x - 120, 260, x + 120, 900, (52, 54, 58)); rect(room, x - 100, 280, x + 100, 880, (64, 66, 70)); room.oval(x, 230, 10, 10, (40, 10, 10))
    pcs['room'] = (room, dict(rim_rgb=(100, 104, 110)))
    return cv, pcs, dict(lights={'case': CASE_LED, 'door_l': (140, 230), 'door_r': (1780, 230)})


# ================================================================ file: the desk and its papers
@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}
    f = Layer(541)
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    def post_f(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220)); text_on(im, off, 1150, 490, 'SCP-005', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72)); text_on(im, off, 820, 880, 'OBJECT CLASS: SAFE', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_f)
    lg = Layer(542); logo(lg, 760, 470, 90, (110, 84, 52), MANILA); pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))
    CK = dict(rim_rgb=(200, 194, 180), shadow=(8, 12))

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], PAPER, smooth=False); return c
    LINES = ['Item #: SCP-005', 'Object Class: Safe', '', 'Description: an ornate key, like a mass-produced', 'key of the 1920s. It opens any lock,',
             'mechanical or digital, with relative ease.', 'The origin of this ability has yet to be', 'determined.', '',
             'SCP-005 poses no immediate risk', 'in any direct sense.']
    c = sheet(543)
    def post_page(im, off):
        text_on(im, off, 960, 190, 'SCP-005  /  SKELETON KEY', FI, 46, (40, 36, 34))
        for i, s in enumerate(LINES): tl(im, off, 580, 270 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (c, CK, post_page)
    pcs['blank'] = (sheet(544), CK, lambda im, off: text_on(im, off, 960, 190, 'SCP-005  /  SKELETON KEY', FI, 46, (40, 36, 34)))
    ul = Layer(545); ul.stroke([(578, 778), (1000, 782)], 6, (200, 30, 30)); pcs['underline'] = (ul, NONE)      # under 'in any direct sense.'
    ul2 = Layer(546); ul2.stroke([(578, 538), (1250, 542)], 6, (200, 30, 30)); pcs['underline2'] = (ul2, NONE)  # under 'with relative ease'
    RUL = ['ADDITIONAL NOTES', '', '1. May replace a lost security pass,', '   only with Level 4 supervision.', '2. NOT for vending machine repairs.',
           '3. NOT for opening lockers.', '4. NOT as any personnel\'s spare home key.', '', '5. Removal from the compound will result', '   in IMMEDIATE TERMINATION.']
    m = sheet(547, 560, 160, 1360, 940)
    m.dot(960, 190, 14, (180, 30, 30))
    def post_memo(im, off):
        for i, s in enumerate(RUL): tl(im, off, 600, 250 + i * 62, s, FCB if i else FI, 30 if i else 44, (40, 36, 34))
    pcs['memo'] = (m, CK, post_memo)
    for i, y in enumerate((376, 500, 562, 624, 810)):                     # a red highlight bar per rule (alpha in anim)
        h = Layer(548 + i); rect(h, 590, y - 26, 1340, y + 26 + (62 if i in (0, 4) else 0), (240, 200, 60)); pcs[f'hl_{i}'] = (h, dict(NONE, wash=0))
    cb = Layer(555); rect(cb, 300, 80, 1620, 1000, (150, 112, 70)); r = R(556)
    for _ in range(500): cb.dot(r.uniform(310, 1610), r.uniform(90, 990), r.uniform(1, 3), (120, 86, 50))
    pcs['cork'] = (cb, dict(rim_rgb=(110, 80, 50)))
    u = sheet(557)
    def post_u(im, off):
        text_on(im, off, 960, 200, 'RECOVERED FROM A CIVILIAN', FI, 44, (40, 36, 34))
        for i, s in enumerate(('NAME:', 'DATE:', 'PLACE:')): tl(im, off, 640, 400 + i * 160, s, FI, 70, (40, 36, 34))
    pcs['unknown'] = (u, CK, post_u)
    for i in range(3):
        q = Layer(558 + i); pcs[f'q_{i}'] = (q, NONE, lambda im, off, i=i: text_on(im, off, 1060, 400 + i * 160, '?', FI, 110, (200, 30, 30)))
        q.dot(1060, 400 + i * 160, 1, (226, 220, 204))
    ap = sheet(562)
    ap.oval(960, 600, 240, 240, (90, 150, 90))
    def post_ap(im, off):
        text_on(im, off, 960, 200, 'APPENDIX A', FI, 60, (40, 36, 34)); text_on(im, off, 960, 280, 'hidden locks, volunteers not told', FCB, 26, (90, 86, 82))
        text_on(im, off, 960, 900, 'OPENED      FAILED', FI, 40, (40, 36, 34))
    pcs['appendix'] = (ap, CK, post_ap)
    half = Layer(563); half.fill([(960, 600)] + [(960 + 240 * math.cos(a), 600 + 240 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 30)], (190, 50, 44), smooth=False)
    pcs['half'] = (half, NONE, lambda im, off: text_on(im, off, 1060, 600, '50%', FI, 70, (250, 240, 230)))
    ps = Layer(564); rect(ps, 760, 380, 1160, 640, (236, 236, 230)); rect(ps, 760, 380, 1160, 440, (40, 60, 110)); rect(ps, 790, 470, 900, 600, (180, 170, 160))
    pcs['pass'] = (ps, dict(rim_rgb=(200, 200, 196), shadow=(6, 10)), lambda im, off: [text_on(im, off, 960, 410, 'SITE-19', FI, 34, (240, 240, 236)), text_on(im, off, 1030, 540, 'LOST', FI, 40, (200, 30, 30))])
    def st(nm, lines, w, h, rgb=RED, rot=0, seed=0):
        s_ = stamp(lines, w, h, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, 960, 540))
    st('st_title', ['SCP-005', 'THE SKELETON KEY'], 1200, 380, rot=4, seed=1)
    st('st_term', ['REMOVAL =', 'TERMINATION'], 900, 300, rot=-6, seed=2)
    st('st_safe', ['OBJECT CLASS', 'SAFE'], 800, 280, rgb=(40, 120, 60), rot=5, seed=3)
    st('st_l4', ['LEVEL 4', 'APPROVAL REQUIRED'], 900, 280, rot=-4, seed=4)
    st('st_origin', ['ORIGIN', 'UNKNOWN'], 800, 280, rot=6, seed=5)
    st('st_sent', ['SENTIENT'], 900, 220, rot=-5, seed=6)
    st('st_tent', ['(TENTATIVELY)'], 600, 120, rgb=(60, 60, 60), rot=-5, seed=7)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=8)
    for i in range(3):
        x_ = Layer(570 + i); x_.stroke([(760, 340), (1160, 740)], 40, (210, 30, 30)); x_.stroke([(1160, 340), (760, 740)], 40, (210, 30, 30)); pcs[f'x_cross{i}'] = (x_, NONE)
    return cv, pcs


# ================================================================ facility: night, the fence, the floodlights, the building; the man
FLOOD = [(300, 260), (960, 200), (1620, 260)]


@piece_set
def facility():
    cv = background((10, 12, 22), (20, 22, 28), 581)
    b = Layer(582)
    rect(b, 260, 300, 1660, 820, (70, 74, 80)); rect(b, 260, 300, 1660, 330, (90, 94, 100))
    for i in range(7): rect(b, 330 + i * 190, 420, 410 + i * 190, 500, (20, 22, 26))
    rect(b, 880, 600, 1040, 820, (230, 220, 180))                         # the lit doorway
    b.shade([(260, 700), (1660, 700), (1660, 820), (260, 820)], k=(0.6, 0.6, 0.66), blur=40)
    rect(b, -20, 820, 1940, 1100, (40, 42, 40))
    for x, y in FLOOD: b.stroke([(x, y), (x, 820)], 10, (50, 52, 56), taper=False); rect(b, x - 40, y - 24, x + 40, y + 10, (30, 30, 34))
    b.stroke([(1500, 300), (1500, 200), (1560, 180)], 8, (40, 40, 44), taper=False); rect(b, 1540, 160, 1600, 200, (30, 30, 34))   # a camera on a pole
    put(cv, b, rim_rgb=(90, 94, 100))
    glow(cv, 960, 700, 200, (255, 230, 170), 0.5)
    pcs = {}
    fe = Layer(583)                                                       # the fence in front, with a gate gap in the middle
    for x in range(-20, 1960, 120):
        if 820 < x < 1100: continue
        fe.stroke([(x, 620), (x, 960)], 6, (110, 114, 120), taper=False)
    for y in range(640, 960, 28):
        fe.stroke([(-20, y), (820, y)], 1.4, (120, 124, 130), taper=False); fe.stroke([(1100, y), (1940, y)], 1.4, (120, 124, 130), taper=False)
    for k in range(40): fe.stroke([(k * 50 - 20, 610), (k * 50 + 10, 590), (k * 50 + 40, 610)], 2, (150, 150, 156))
    pcs['fence'] = (fe, dict(NONE, cut=True, rim=1.2, rim_rgb=(60, 62, 66)))
    g = Layer(584)
    for x in range(840, 1100, 40): g.stroke([(x, 640), (x, 960)], 5, (120, 124, 130), taper=False)
    g.stroke([(830, 650), (1090, 650)], 6, (120, 124, 130), taper=False); g.stroke([(830, 950), (1090, 950)], 6, (120, 124, 130), taper=False)
    pcs['gate'] = (g, dict(NONE, cut=True, rim=1.2, rim_rgb=(60, 62, 66)))
    pcs['man'] = man(960, feet(1000, 0.3), 0.3, 585, rim=(80, 76, 70), back=True, **COAT)
    pcs['guard'] = man(1300, feet(960, 0.22), 0.22, 586, rim=(80, 80, 86), sh_r=-30, el_r=-60, **GUARD)
    return cv, pcs, dict(lights={'flood': FLOOD})


# ================================================================ cctv: a grainy corridor, every door behind him open
@piece_set
def cctv():
    cv = background((60, 64, 60), (40, 42, 40), 591)
    c = Layer(592)
    c.fill([(0, 0), (1920, 0), (1240, 380), (680, 380)], (80, 84, 80), smooth=False)                 # ceiling
    c.fill([(0, 1080), (1920, 1080), (1240, 640), (680, 640)], (70, 72, 66), smooth=False)           # floor
    c.fill([(0, 0), (680, 380), (680, 640), (0, 1080)], (96, 100, 94), smooth=False)                  # left wall
    c.fill([(1920, 0), (1240, 380), (1240, 640), (1920, 1080)], (92, 96, 90), smooth=False)           # right wall
    rect(c, 680, 380, 1240, 640, (30, 32, 30))
    for i, k in enumerate((0.0, 0.35, 0.6, 0.78)):                         # open doorways down both walls
        for sd in (-1, 1):
            x0 = 960 + sd * lerp_(960, 280, k); x1 = 960 + sd * lerp_(960, 280, k + 0.12)
            y0a, y1a = lerp_(0, 380, k) + 120 * (1 - k), lerp_(1080, 640, k) - 30 * (1 - k)
            c.fill([(x0, y0a), (x1, y0a + 30 * (1 - k)), (x1, y1a - 20 * (1 - k)), (x0, y1a)], (18, 20, 18), smooth=False)
    for i in range(5): c.stroke([(960 - 300 + i * 150, 380 - 60 * (1 - i / 4)), (960 - 300 + i * 150, 380)], 1, (110, 114, 110))
    for k in (0.1, 0.4, 0.65): rect(c, 960 - lerp_(300, 120, k), lerp_(20, 360, k), 960 + lerp_(300, 120, k), lerp_(40, 366, k), (190, 196, 180))   # ceiling lights
    put(cv, c, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    pcs['man'] = man(960, feet(1000, 0.36), 0.36, 593, rim=(80, 76, 70), sh_r=-6, el_r=-8, sh_l=6, el_l=8, hand_r='fist', **COAT)
    dr = Layer(594)                                                       # door slabs standing open against the walls (alpha in anim)
    for sd in (-1, 1):
        for k in (0.0, 0.35, 0.6):
            x1 = 960 + sd * lerp_(960, 280, k + 0.12); x2 = x1 - sd * 90 * (1 - k)
            y0a, y1a = lerp_(0, 380, k) + 120 * (1 - k), lerp_(1080, 640, k) - 30 * (1 - k)
            dr.fill([(x1, y0a + 30 * (1 - k)), (x2, y0a + 60 * (1 - k)), (x2, y1a - 40 * (1 - k)), (x1, y1a - 20 * (1 - k))], (120, 124, 118), smooth=False)
    pcs['doors'] = (dr, NONE)
    gh = Layer(595); hand(gh, (1500, 700), -70, 'open', s=2.4, rgb=(60, 66, 74), side=-1, nails=False); gh.capsule((1920, 760), (1500, 700), 60, 50, (60, 66, 74))
    pcs['ghand'] = (gh, dict(rim_rgb=(110, 116, 124), shadow=(6, 8)))
    return cv, pcs, dict(pivots={'man': [960, 1000]})


def lerp_(a, b, x): return a + (b - a) * x


# ================================================================ tray: the key big on black velvet
@piece_set
def tray():
    cv = background((20, 10, 14), (8, 4, 6), 601)
    v = Layer(602); r = R(603)
    for _ in range(900): v.dot(r.uniform(0, 1920), r.uniform(0, 1080), r.uniform(1, 3), (40, 16, 22))
    put(cv, v, cut=False, shadow=None, wash=0, pool=0)
    glow(cv, 960, 480, 600, (255, 220, 170), 0.22)
    pcs = {}
    pcs['key'] = keyl(604, 560, 520, ang=0.0, s=1.6)
    t = Layer(605); rect(t, -20, 940, 1940, 1100, STEEL); rect(t, -20, 940, 1940, 956, STEEL_L); pcs['steel'] = (t, dict(rim_rgb=(160, 164, 170)))
    gh = Layer(606); hand(gh, (1500, 300), -100, 'pinch' if 'pinch' in __import__('puppet').POSES else 'open', s=3.0, rgb=(90, 150, 180), side=-1, nails=False)
    gh.capsule((1920, 200), (1500, 300), 80, 70, (90, 150, 180))
    pcs['ghand'] = (gh, dict(rim_rgb=(150, 190, 210), shadow=(10, 14)))
    return cv, pcs, dict(pivots={'key': [760, 520]})


# ================================================================ drawer: grandmother's drawer
@piece_set
def drawer():
    cv = background((90, 60, 36), (60, 38, 22), 611)
    d = Layer(612); r = R(613)
    rect(d, 100, 60, 1820, 1020, (120, 84, 52)); rect(d, 140, 100, 1780, 980, (70, 46, 28))
    for _ in range(40): x = r.uniform(140, 1780); d.stroke([(x, 100), (x + r.uniform(-20, 20), 980)], 1.4, (60, 40, 24), taper=False)
    rect(d, 140, 100, 1780, 160, (50, 32, 20))
    for _ in range(18): d.oval(r.uniform(220, 1700), r.uniform(240, 920), r.uniform(18, 30), r.uniform(18, 30), [(200, 60, 60), (220, 210, 190), (60, 80, 140), (220, 190, 60)][int(r.uniform(0, 4))])
    for x, y in ((360, 300), (1500, 760)): d.oval(x, y, 60, 40, (170, 150, 120)); d.oval(x, y, 40, 24, (120, 100, 80))      # spools
    d.oval(1300, 320, 50, 50, (190, 190, 180)); d.oval(1300, 320, 34, 34, (150, 150, 140))                                       # a thimble
    for i, (x, y, a) in enumerate(((400, 700, 0.6), (1450, 470, -0.4), (700, 860, 0.1))):                                        # old keys
        key_art(d, x, y, ang=a, s=0.45, tag=False, seed=20 + i, dark=0.45)
    put(cv, d, rim_rgb=(150, 110, 70))
    pcs = {'key': keyl(614, 820, 470, ang=0.25, s=0.75, tag=False)}
    return cv, pcs


# ================================================================ rules: a break room: vending machine, lockers; a hand with the key
VEND_LED = (520, 520)


@piece_set
def rules():
    cv = wallplate(621, top=(150, 150, 140), bot=(110, 110, 104))
    f = Layer(622); rect(f, -20, 900, 1940, 1100, (90, 86, 80)); put(cv, f, cut=False, shadow=None)
    pcs = {}
    v = Layer(623)
    rect(v, 260, 180, 700, 960, (150, 30, 30)); rect(v, 300, 230, 600, 760, (30, 30, 34))
    for j in range(4):
        rect(v, 310, 300 + j * 120, 590, 306 + j * 120, (90, 90, 96))
        for i in range(4): rect(v, 320 + i * 68, 250 + j * 120, 370 + i * 68, 296 + j * 120, [(220, 180, 40), (60, 120, 200), (220, 90, 40), (90, 170, 90)][(i + j) % 4])
    rect(v, 620, 300, 680, 600, (60, 60, 64)); v.oval(*VEND_LED, 8, 8, (30, 10, 10)); rect(v, 630, 560, 670, 580, (20, 20, 20))
    rect(v, 310, 820, 590, 900, (20, 20, 22))
    pcs['vending'] = (v, dict(rim_rgb=(190, 80, 70)))
    sn = Layer(624); rect(sn, 460, 666, 512, 712, (220, 90, 40)); pcs['snack'] = (sn, dict(rim_rgb=(240, 160, 110), shadow=(3, 4)))
    lk = Layer(625)
    for i in range(5): rect(lk, 900 + i * 180, 220, 1070 + i * 180, 900, (80, 100, 120)); lk.dot(1050 + i * 180, 560, 8, (40, 40, 44))
    pcs['lockers'] = (lk, dict(rim_rgb=(130, 150, 170)))
    for i in range(5):
        ld = Layer(626 + i); rect(ld, 905 + i * 180, 225, 1065 + i * 180, 895, (96, 118, 140))
        for k in range(4): rect(ld, 930 + i * 180, 260 + k * 18, 1040 + i * 180, 268 + k * 18, (60, 74, 90))
        ld.dot(1045 + i * 180, 560, 9, (200, 200, 200)); pcs[f'ldoor_{i}'] = (ld, dict(rim_rgb=(150, 170, 190), shadow=(3, 5)))
    kh = Layer(632); kh.capsule((0, 640), (560, 570), 70, 56, (230, 230, 224)); hand(kh, (580, 560), 90, 'fist', s=2.2, rgb=(214, 178, 150), side=1)
    key_art(kh, 640, 560, ang=0.0, s=0.4, tag=False)
    pcs['khand'] = (kh, dict(rim_rgb=(200, 190, 180), shadow=(6, 8)))
    return cv, pcs, dict(pivots={f'ldoor_{i}': [905 + i * 180, 560] for i in range(5)}, lights={'vend': VEND_LED})


# ================================================================ home: a front door at night
@piece_set
def home():
    cv = background((12, 14, 26), (24, 24, 30), 641)
    h = Layer(642)
    rect(h, 300, 160, 1620, 1000, (110, 96, 82)); r = R(643)
    for y in range(180, 1000, 40): h.stroke([(300, y), (1620, y)], 1.6, (90, 78, 66), taper=False)
    rect(h, 1220, 360, 1480, 600, (40, 50, 70)); h.stroke([(1350, 360), (1350, 600)], 6, (210, 200, 180), taper=False); h.stroke([(1220, 480), (1480, 480)], 6, (210, 200, 180), taper=False)
    rect(h, 720, 260, 1120, 940, (40, 30, 26))
    rect(h, 600, 940, 1240, 1000, (130, 126, 120)); h.oval(1180, 280, 30, 20, (250, 230, 170))
    put(cv, h, rim_rgb=(140, 126, 110))
    glow(cv, 1180, 300, 240, (255, 220, 160), 0.5)
    pcs = {}
    d = Layer(644); rect(d, 730, 270, 1110, 932, (110, 40, 34))
    for (x0, y0) in ((770, 320), (950, 320), (770, 620), (950, 620)): rect(d, x0, y0, x0 + 120, y0 + 240, (96, 34, 30))
    d.oval(1060, 600, 14, 14, (200, 170, 90))
    pcs['door'] = (d, dict(rim_rgb=(160, 80, 70)))
    pcs['figure'] = man(800, feet(1060, 0.4), 0.4, 645, rim=(60, 60, 70), back=True, sh_r=40, el_r=60, **LABC)
    return cv, pcs, dict(pivots={'door': [730, 600]})


# ================================================================ test: the white cell behind glass
PAINT = (520, 220, 960, 520)                                            # the painting's box on the cell wall
HIDDEN = (938, 500)                                                     # the tiny keyhole in its frame corner
TPAD_LED = (1440, 470)


@piece_set
def test():
    cv = background((206, 208, 206), (170, 172, 170), 651)
    w = Layer(652)
    rect(w, -20, 760, 1940, 1100, (180, 182, 180))
    for k in range(8): w.stroke([(-20, 760 + k * 50), (1940, 760 + k * 50)], 1.2, (160, 162, 160), taper=False)
    x0, y0, x1, y1 = PAINT
    rect(w, x0 - 24, y0 - 24, x1 + 24, y1 + 24, (120, 86, 40)); rect(w, x0, y0, x1, y1, (150, 190, 220))
    w.fill([(x0, y1 - 120), (x0 + 200, y1 - 190), (x0 + 330, y1 - 140), (x1, y1 - 210), (x1, y1), (x0, y1)], (110, 150, 80), smooth=True)
    w.oval(x1 - 90, y0 + 70, 40, 40, (250, 230, 150))
    w.dot(*HIDDEN, 4, (40, 26, 14)); w.fill([(HIDDEN[0] - 1.5, HIDDEN[1]), (HIDDEN[0] + 1.5, HIDDEN[1]), (HIDDEN[0] + 1, HIDDEN[1] + 8), (HIDDEN[0] - 1, HIDDEN[1] + 8)], (40, 26, 14), smooth=False)
    w.stroke([(1440, 540), (1440, 780)], 10, STEEL_D, taper=False); rect(w, 1360, 380, 1520, 560, STEEL); w.oval(*TPAD_LED, 8, 8, (30, 10, 10))
    for i in range(3):
        for j in range(2): rect(w, 1384 + i * 44, 490 + j * 30, 1412 + i * 44, 512 + j * 30, STEEL_D)
    rect(w, 1640, 160, 1900, 760, (150, 152, 150)); w.oval(1680, 150, 9, 9, (30, 10, 10))       # the cell door
    put(cv, w, rim_rgb=(150, 150, 146))
    pcs = {}
    t = Layer(653)                                                        # the table of ordinary things
    rect(t, 380, 820, 1540, 860, (150, 110, 70)); t.stroke([(420, 860), (420, 1080)], 14, (110, 80, 50), taper=False); t.stroke([(1500, 860), (1500, 1080)], 14, (110, 80, 50), taper=False)
    rect(t, 480, 720, 700, 820, (60, 80, 130)); rect(t, 480, 720, 700, 736, (220, 214, 200))                                   # a book
    t.oval(960, 740, 76, 76, (200, 160, 80)); t.oval(960, 740, 62, 62, (240, 236, 224)); t.stroke([(960, 740), (960, 696)], 4, (40, 36, 34)); t.stroke([(960, 740), (990, 750)], 4, (40, 36, 34))
    rect(t, 1220, 730, 1420, 820, (140, 60, 70)); rect(t, 1220, 730, 1420, 746, (190, 160, 90))                               # a music box
    for x, y in ((690, 790), (1000, 790), (1410, 800)):
        t.dot(x, y, 3, (30, 22, 14)); t.fill([(x - 1, y), (x + 1, y), (x + 0.8, y + 6), (x - 0.8, y + 6)], (30, 22, 14), smooth=False)
    pcs['table'] = (t, dict(rim_rgb=(190, 160, 120)))
    pcs['volunteer'] = man(1150, feet(1000, 0.34), 0.34, 654, rim=(200, 140, 90), sh_r=-40, el_r=-70, hand_r='fist', face='blank', **DCLASS)
    gl = Layer(655)                                                       # the observation glass in front: frame and glare
    rect(gl, -20, -20, 1940, 30, (60, 62, 66)); rect(gl, -20, 1050, 1940, 1100, (60, 62, 66))
    for k in range(4): gl.stroke([(200 + k * 480, 40), (420 + k * 480, 1040)], 6, (230, 236, 240), taper=False)
    pcs['glass'] = (gl, dict(NONE))
    pcs['res_a'] = man(260, feet(1160, 0.42), 0.42, 656, rim=(200, 200, 196), back=True, sh_r=30, el_r=90, **LABC)
    pcs['res_b'] = man(1680, feet(1180, 0.44), 0.44, 657, rim=(200, 200, 196), back=True, sh_l=-30, el_l=-90, hair='long', hair_c=(90, 60, 40), **{k: v for k, v in LABC.items()})
    gh = Layer(658); gh.capsule((0, 700), (660, 610), 70, 56, (230, 230, 224)); hand(gh, (680, 600), 80, 'fist', s=2.0, rgb=(90, 150, 180), side=1, nails=False)
    key_art(gh, 740, 600, ang=0.0, s=0.34, tag=False)
    pcs['ghand'] = (gh, dict(rim_rgb=(150, 190, 210), shadow=(6, 8)))
    return cv, pcs, dict(lights={'pad': TPAD_LED, 'door': (1680, 150)}, hidden=HIDDEN, keytip=[740 + 470 * 0.34, 600])


# ================================================================ cell: the researcher in the test cell, the key in her fist; the door behind her
CDOOR_LED = (1340, 250)


@piece_set
def cell():
    cv = background((150, 154, 156), (110, 114, 116), 661)
    w = Layer(662)
    rect(w, -20, 820, 1940, 1100, (130, 132, 132))
    for k in range(6): w.stroke([(-20, 820 + k * 50), (1940, 820 + k * 50)], 1.2, (116, 118, 118), taper=False)
    rect(w, 1180, 270, 1500, 830, (30, 30, 34))                           # the doorway (dark beyond)
    rect(w, 1150, 250, 1180, 830, (96, 98, 100)); rect(w, 1500, 250, 1530, 830, (96, 98, 100)); rect(w, 1150, 240, 1530, 270, (96, 98, 100))
    rect(w, 1300, 200, 1380, 236, (40, 40, 44)); w.oval(*CDOOR_LED, 10, 10, (30, 10, 10))
    put(cv, w, rim_rgb=(150, 152, 154))
    pcs = {}
    dr = Layer(663); rect(dr, 1180, 270, 1500, 830, (150, 152, 150)); rect(dr, 1220, 330, 1300, 440, (90, 110, 120)); dr.dot(1470, 560, 10, (60, 60, 64))
    pcs['door'] = (dr, dict(rim_rgb=(170, 172, 170)))
    def after(l, m): badge(l, m); shut_eyes(l, m)
    pcs['res'] = man(760, feet(1040, 0.42), 0.42, 664, after=after, rim=(170, 170, 170), sh_r=-20, el_r=-90, hand_r='fist', face='calm', **RES)
    pcs['res_open'] = man(760, feet(1040, 0.42), 0.42, 664, after=lambda l, m: badge(l, m), rim=(170, 170, 170), sh_r=-20, el_r=-90, hand_r='fist', face='afraid', **RES)
    pcs['res_back'] = man(960, feet(1040, 0.42), 0.42, 665, rim=(170, 170, 170), back=True, sh_r=-6, el_r=-6, hand_r='fist', **RES)
    return cv, pcs, dict(pivots={'door': [1180, 550]}, lights={'door': CDOOR_LED})


# ================================================================ faces: close-ups
@piece_set
def faces():
    cv = background((60, 62, 66), (24, 24, 28), 671)
    pcs = {}
    k = 1.25
    def after_shut(l, m): shut_eyes(l, m)
    pcs['res_shut'] = man(960, 660, k, 672, after=after_shut, face='calm', **RES)
    pcs['res_open'] = man(960, 660, k, 672, face='afraid', look=(0.2, 0.1), **RES)
    pcs['vol'] = man(960, 660, k, 673, face='blank', **DCLASS)
    pcs['coat'] = man(960, 660, k, 674, **COAT)
    return cv, pcs


# ================================================================ corridor: steel doors, indicator lights
def corridor_lights():
    out = []
    for i in range(7):
        k = i / 7.0; sx = lerp_(760, 120, k); y = lerp_(330, 120, k) + 0
        out += [(960 - sx, y), (960 + sx, y)]
    return out[::-1]                                                     # far to near


@piece_set
def corridor():
    cv = background((60, 62, 66), (36, 38, 40), 681)
    c = Layer(682)
    c.fill([(0, 0), (1920, 0), (1100, 470), (820, 470)], (54, 56, 60), smooth=False)
    c.fill([(0, 1080), (1920, 1080), (1100, 620), (820, 620)], (66, 68, 70), smooth=False)
    c.fill([(0, 0), (820, 470), (820, 620), (0, 1080)], (82, 84, 88), smooth=False)
    c.fill([(1920, 0), (1100, 470), (1100, 620), (1920, 1080)], (78, 80, 84), smooth=False)
    rect(c, 820, 470, 1100, 620, (14, 14, 16))
    for i in range(7):                                                    # door slabs along both walls
        k0, k1 = i / 7.0, (i + 0.6) / 7.0
        for sd in (-1, 1):
            xa, xb = 960 + sd * lerp_(960, 140, k0), 960 + sd * lerp_(960, 140, k1)
            ya0, ya1 = lerp_(160, 480, k0), lerp_(160, 480, k1); yb0, yb1 = lerp_(1000, 610, k0), lerp_(1000, 610, k1)
            c.fill([(xa, ya0), (xb, ya1), (xb, yb1), (xa, yb0)], (100, 104, 110), smooth=False)
            wx = lerp_(xa, xb, 0.35); c.fill([(wx, lerp_(ya0, ya1, 0.35) + 40 * (1 - k0)), (wx + sd * 30 * (1 - k0), lerp_(ya0, ya1, 0.5) + 40 * (1 - k0)),
                                             (wx + sd * 30 * (1 - k0), lerp_(ya0, ya1, 0.5) + 120 * (1 - k0)), (wx, lerp_(ya0, ya1, 0.35) + 120 * (1 - k0))], (40, 50, 56), smooth=False)
    for k in range(10):                                                   # hazard stripes on the floor edges
        y = lerp_(1080, 620, k / 10); c.stroke([(lerp_(0, 820, k / 10) + 30, y), (lerp_(0, 820, k / 10) + 60, y - 20)], 8 * (1 - k / 10) + 2, HAZ)
        c.stroke([(1920 - lerp_(0, 820, k / 10) - 30, y), (1920 - lerp_(0, 820, k / 10) - 60, y - 20)], 8 * (1 - k / 10) + 2, HAZ)
    for k in (0.15, 0.45, 0.7): c.oval(960, lerp_(40, 440, k), lerp_(70, 20, k), lerp_(22, 8, k), (200, 200, 190))
    for x, y in corridor_lights(): c.oval(x, y, 9, 9, (30, 10, 10))
    put(cv, c, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {'res_back': man(960, feet(1060, 0.34), 0.34, 683, rim=(150, 150, 150), back=True, sh_r=-6, el_r=-6, hand_r='fist', **RES)}
    return cv, pcs, dict(lights={'doors': corridor_lights()})


# ================================================================ fist: her palm with the key; her fist round it
@piece_set
def fist():
    cv = background((70, 72, 76), (30, 30, 34), 691)
    pcs = {}
    p = Layer(692); hand(p, (960, 1180), 180, 'open', s=6.0, rgb=RES['skin'], side=1, view='palm'); p.capsule((960, 1180), (960, 1400), 160, 150, RES['skin'])
    pcs['palm'] = (p, dict(rim_rgb=(240, 220, 200), shadow=(10, 14)))
    pcs['pkey'] = keyl(693, 840, 560, ang=-0.25, s=0.8, tag=False)
    f = Layer(694); key_art(f, 900, 330, ang=math.pi / 2 + 0.15, s=1.0, tag=False)
    hand(f, (980, 1180), 175, 'fist', s=7.0, rgb=RES['skin'], side=1); f.capsule((980, 1180), (1000, 1400), 170, 160, RES['skin'])
    pcs['fist'] = (f, dict(rim_rgb=(240, 220, 200), shadow=(10, 14)))
    return cv, pcs, dict(pivots={'fist': [980, 900], 'palm': [960, 900]})


# ================================================================ gate: night, the fence, floodlights, watchtower, SITE-19 BOUNDARY
TOWER_LED = (1600, 150)
GFLOOD = [(260, 300), (760, 280), (1160, 280)]


@piece_set
def gate():
    cv = background((6, 8, 18), (16, 18, 24), 701)
    g = Layer(702)
    rect(g, -20, 640, 1940, 1100, (34, 36, 32))
    for x, y in GFLOOD: g.stroke([(x, y), (x, 660)], 8, (40, 42, 46), taper=False); rect(g, x - 36, y - 22, x + 36, y + 8, (30, 30, 34))
    g.stroke([(1540, 640), (1560, 220)], 10, (50, 50, 54), taper=False); g.stroke([(1660, 640), (1640, 220)], 10, (50, 50, 54), taper=False)
    g.stroke([(1540, 640), (1650, 400), (1560, 300)], 4, (50, 50, 54), taper=False)
    rect(g, 1500, 160, 1700, 240, (46, 46, 50)); g.fill([(1490, 160), (1710, 160), (1600, 110)], (40, 40, 44), smooth=False)
    g.oval(*TOWER_LED, 10, 10, (60, 10, 10))
    for x in range(-20, 1960, 110): g.stroke([(x, 470), (x, 660)], 5, (90, 94, 100), taper=False)
    for y in range(480, 660, 22): g.stroke([(-20, y), (1940, y)], 1.2, (90, 94, 100), taper=False)
    for k in range(48): g.stroke([(k * 42 - 20, 466), (k * 42, 448), (k * 42 + 20, 466)], 2, (130, 130, 136))
    g.fill([(-20, 900), (1940, 860), (1940, 900), (-20, 950)], HAZ, smooth=False)                 # the painted line
    put(cv, g, rim_rgb=(70, 72, 76))
    pcs = {}
    lt = Layer(703); lt.dot(960, 920, 1, HAZ)
    pcs['stencil'] = (lt, NONE, lambda im, off: text_on(im, off, 960, 990, 'SITE-19  BOUNDARY', FI, 70, (200, 164, 40), rot=1.2))
    pcs['res'] = man(960, feet(1040, 0.36), 0.36, 704, after=lambda l, m: badge(l, m), rim=(120, 120, 124), sh_r=-6, el_r=-30, hand_r='fist', face='afraid', **RES)
    ft = Layer(705)                                                        # her boot, low, crossing the line
    ft.capsule((900, 500), (960, 900), 90, 80, RES['pants']); ft.fill([(880, 860), (1120, 880), (1140, 1000), (860, 990)], (34, 32, 30), smooth=True)
    pcs['x_foot'] = (ft, dict(rim_rgb=(100, 100, 104), shadow=(10, 14)))
    return cv, pcs, dict(lights={'tower': TOWER_LED, 'flood': GFLOOD})


# ================================================================ grass: morning, the key in the grass past the line
@piece_set
def grass():
    cv = background((120, 130, 140), (40, 50, 34), 711)
    g = Layer(712); r = R(713)
    rect(g, -20, 380, 1940, 1100, (54, 70, 40))
    for _ in range(1400):
        x, y = r.uniform(-20, 1940), r.uniform(380, 1100); h = r.uniform(10, 40) * (0.4 + (y - 380) / 720)
        g.stroke([(x, y), (x + r.uniform(-8, 8), y - h)], 1.6 + (y - 380) / 400, (int(70 + r.uniform(-20, 30)), int(96 + r.uniform(-20, 30)), 50))
    g.fill([(-20, 420), (1940, 400), (1940, 440), (-20, 464)], HAZ, smooth=False)
    put(cv, g, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}
    pcs['key'] = keyl(714, 820, 720, ang=0.18, s=0.7)
    gh = Layer(715); hand(gh, (1000, 300), -10, 'open', s=3.2, rgb=(90, 150, 180), side=1, nails=False); gh.capsule((1060, -60), (1000, 300), 90, 80, (60, 66, 74))
    pcs['ghand'] = (gh, dict(rim_rgb=(150, 190, 210), shadow=(10, 14)))
    pcs['guards'] = ('img',) + tuple(_group([man(600, feet(900, 0.3), 0.3, 716, rim=(80, 80, 86), **GUARD),
                                             man(1300, feet(900, 0.3), 0.3, 717, rim=(80, 80, 86), **GUARD),
                                             man(960, feet(940, 0.32), 0.32, 718, rim=(200, 200, 196), sh_r=-20, el_r=-40, **LABC)]))
    return cv, pcs, dict(pivots={'key': [960, 720]})


def _group(items):
    """several (Layer, kwargs) pieces flattened into one 2x image: (image, offset)"""
    ims = [sprite(l, **kw) for l, kw in items]
    x0 = min(o[0] for _, o in ims); y0 = min(o[1] for _, o in ims)
    x1 = max(o[0] + im.width for im, o in ims); y1 = max(o[1] + im.height for im, o in ims)
    out = Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0))
    for im, o in ims: out.alpha_composite(im, (int(o[0] - x0), int(o[1] - y0)))
    return out, (int(x0), int(y0))


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        save(n, r[0], r[1], r[2] if len(r) > 2 else None)
