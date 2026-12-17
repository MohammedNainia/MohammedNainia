"""Cut-out sets for SCP-008 THE ZOMBIE PLAGUE (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-7.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The white corridor, the glove box and red vials, Doctor Reyes, the SILENCE TIMER wall, the radio, the round door window and
her palm are the Short's designs ("I Feel Fine", feelfine/art/sets.py), redrawn at 16:9. No Haru: the technician is a folk
woman in blue scrubs, mostly a hand and an eye.
  glove     close inside the glove box: a black rubber glove holding a red vial marked 008; the split fingertip
  lab       the glove box seen from inside the room: Reyes behind the glass, his gloves on the vials; her clipboard hand
  desk      an office: wall clock (hands live), window (sky live), desk; the worker (well / hand on brow / sick); a phone
  eyes      close-ups: the worker's glassy eyes; the technician's wide eye behind the glass
  corridor  the white corridor and its sealed door; the figure far away; the guard firing; staff waved back at the exit
  door      a steel door close: the round window (fog, a palm, grey fingers, a smear), the gap under it, a note
  reyes     Reyes close: well (smiling too hard) / sick; the thermometer
  file      the desk and every sheet: the page and danger scale, the rule cards, the 1959 folder, the addendum, the note,
            the calendar; stamps
  site      a buried white facility in the snow at night, its ring of red lights; the scorch mark after
  micro     a microscope on a bench; what it sees (the folded prion, the proteins it turns)
  space     black with stars (the Earth painted live, the grey speck live)
  pills     SCP-500: a small box of red pills on a steel tray under a lamp, behind a locked mesh door
  rule      the protocol sign and the SILENCE TIMER box (digits live), the incinerator vents
  radio     the radio console, its line chewed through
  tech      her room: she sits on the floor with her back to the door
  palm      her bare hand, palm up; the scratch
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
FH = 'C:/Windows/Fonts/segoepr.ttf'; FM = 'C:/Windows/Fonts/consola.ttf'; FB = 'C:/Windows/Fonts/arialbd.ttf'
STEEL = (110, 114, 120); STEEL_D = (58, 60, 66); STEEL_L = (168, 172, 178)
WALL = (214, 216, 212); WALL_D = (150, 154, 152); HAZ_Y = (230, 180, 30); RED2 = (196, 26, 30)
SKIN_R = (226, 196, 172); SKIN_RD = (176, 140, 120); SICK = (160, 170, 146); SICK_D = (96, 104, 86)
COAT = (238, 238, 234); COAT_D = (186, 188, 186); HAIR_R = (60, 52, 48); RUBBER = (40, 44, 48)
GUN_TIP = [0, 0]
ZED = (150, 158, 140); ZED_D = (88, 94, 80); ROT = (30, 26, 26)
SCALE_C = [('SAFE', (60, 170, 80)), ('EUCLID', (235, 160, 30)), ('KETER', (210, 40, 40))]
GUARD = dict(shirt=(60, 66, 74), shirt_d=(42, 46, 52), pants=(54, 58, 64), pants_d=(38, 40, 46), boots=(24, 22, 22), hair='helmet', hair_c=(36, 30, 26))
WORKER = dict(shirt=(238, 238, 234), shirt_d=(196, 198, 196), pants=(70, 74, 84), pants_d=(50, 52, 60), boots=(30, 28, 28), hair='short', hair_c=(70, 50, 36))
TECH = dict(shirt=(150, 186, 206), shirt_d=(110, 140, 160), pants=(140, 176, 196), pants_d=(100, 130, 150), boots=(40, 40, 44), hair='long', hair_c=(40, 28, 22),
            skin=(222, 190, 164))
ZEDD = dict(shirt=(200, 200, 194), shirt_d=(140, 140, 136), pants=(70, 74, 84), pants_d=(50, 52, 60), boots=(30, 28, 28), hair='short', hair_c=(50, 44, 40),
            skin=ZED, face='blank')


def mix(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))
def rect(l, x0, y0, x1, y1, rgb): l.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, smooth=False)
def box(l, x0, y0, x1, y1, w, rgb): l.stroke([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w, rgb, smooth=False, taper=False)
def ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48): return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]
def full(l, rgb): rect(l, -20, -20, 1940, 1100, rgb)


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


def biohazard(L, cx, cy, r, rgb, bg):
    """the biohazard mark: three crescents and a ring (bg: the colour it sits on)"""
    for k in range(3):
        a = k * 2.094 - 1.571; L.oval(cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5, r * 0.5, r * 0.5, rgb)
    for k in range(3):
        a = k * 2.094 - 1.571; L.oval(cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66, r * 0.36, r * 0.36, bg)
    L.stroke([(cx + math.cos(q) * r * 0.46, cy + math.sin(q) * r * 0.46) for q in np.linspace(0, 6.3, 40)], r * 0.1, rgb, taper=False)
    L.oval(cx, cy, r * 0.17, r * 0.17, bg)


def hazard_band(L, x0, y0, x1, y1, step=60):
    rect(L, x0, y0, x1, y1, HAZ_Y)
    x = x0 - (y1 - y0)
    while x < x1:
        L.fill([(max(x, x0), y1), (min(x + step / 2, x1), y1), (min(x + step / 2 + (y1 - y0), x1), y0), (max(x + (y1 - y0), x0), y0)], (24, 22, 22), smooth=False)
        x += step


def vial(L, x, y, s=1.0, label=True):
    """a glass vial with a red cap, half full of dark red, upright, its foot at (x, y)"""
    rect(L, x - 16 * s, y - 150 * s, x + 16 * s, y, (200, 220, 214)); rect(L, x - 19 * s, y - 182 * s, x + 19 * s, y - 146 * s, RED2)
    rect(L, x - 12 * s, y - 70 * s, x + 12 * s, y - 4 * s, (150, 24, 30))
    if label: rect(L, x - 16 * s, y - 128 * s, x + 16 * s, y - 92 * s, (240, 236, 226))
    L.stroke([(x - 9 * s, y - 140 * s), (x - 9 * s, y - 20 * s)], 3 * s, (240, 250, 250), taper=False)


# ================================================================ Dr Reyes (the Short's design): head centre (x, y), scale s
def reyes_art(L, x, y, s=1.0, sick=0.0):
    sk = mix(SKIN_R, SICK, sick); skd = mix(SKIN_RD, SICK_D, sick)
    P = lambda u, v: (x + u * s, y + v * s)
    L.fill([P(-300, 280), P(-170, 200), P(-60, 180), P(60, 180), P(170, 200), P(300, 280), P(330, 900), P(-330, 900)], COAT)
    L.fill([P(-60, 180), P(0, 330), P(60, 180)], (120, 130, 150))
    L.fill([P(-14, 200), P(14, 200), P(22, 420), P(0, 450), P(-22, 420)], (90, 40, 46))
    for sx in (-1, 1): L.fill([P(sx * 60, 180), P(sx * 120, 200), P(sx * 40, 520), P(sx * 10, 340)], COAT_D)
    rect(L, x - 260 * s, y + 360 * s, x - 150 * s, y + 460 * s, (236, 234, 226)); rect(L, x - 260 * s, y + 360 * s, x - 150 * s, y + 380 * s, RED2)
    L.fill([P(-38, 100), P(38, 100), P(34, 200), P(-34, 200)], sk, smooth=False)
    L.oval(x, y, 125 * s, 160 * s, sk); L.oval(x - 122 * s, y + 10 * s, 18 * s, 32 * s, skd); L.oval(x + 122 * s, y + 10 * s, 18 * s, 32 * s, skd)
    L.fill([P(-128, -40), P(-118, -120), P(-70, -160), P(-20, -150), P(-60, -100), P(-110, -60)], HAIR_R)
    L.fill([P(128, -40), P(118, -120), P(70, -160), P(20, -150), P(60, -100), P(110, -60)], HAIR_R)
    L.fill([P(-126, -10), P(-128, -60), P(-110, -60), P(-112, -10)], HAIR_R); L.fill([P(126, -10), P(128, -60), P(110, -60), P(112, -10)], HAIR_R)
    white = mix((250, 250, 246), (236, 200, 190), sick); iris = (70, 60, 50); g = 3 * s + 0.6
    for sx in (-1, 1):
        L.oval(x + sx * 48 * s, y + 4 * s, 20 * s, 13 * s, white); L.oval(x + sx * 48 * s, y + 6 * s, 8 * s, 9 * s, iris); L.dot(x + sx * 46 * s, y + 2 * s, 2.5 * s + 0.3, (255, 255, 255))
        if sick > 0.5:
            for q in range(3): L.stroke([(x + sx * (36 + q * 8) * s, y + (-4 + q * 5) * s), (x + sx * (44 + q * 8) * s, y + 8 * s)], 1.4 * s + 0.3, (200, 60, 60))
            L.shade(oval=(x + sx * 48 * s, y + 26 * s, 30 * s, 14 * s), k=(0.6, 0.6, 0.66), blur=8 * s + 1)
        L.stroke([P(sx * 20, -34), P(sx * 76, -40)], 5 * s + 0.5, HAIR_R)
        L.stroke([P(sx * 18, -18), P(sx * 78, -20), P(sx * 80, 26), P(sx * 20, 28), P(sx * 18, -18)], g, (40, 40, 44), smooth=False, taper=False)
    L.stroke([P(-18, -4), P(18, -4)], g, (40, 40, 44), taper=False); L.stroke([P(-120, -6), P(-80, -12)], g, (40, 40, 44), taper=False); L.stroke([P(120, -6), P(80, -12)], g, (40, 40, 44), taper=False)
    L.stroke([P(-4, 24), P(-12, 66), P(6, 72)], 3 * s + 0.5, skd)
    L.shade(oval=(x + 90 * s, y + 40 * s, 60 * s, 120 * s), k=(0.85, 0.84, 0.84), blur=30 * s + 2)


def zed_art(L, x, y, k, seed, **pose):
    """the thing that gets up: a folk Man in a lab coat, grey skin, black rot patches, head tilted"""
    m = Man(x, y, k, **dict(ZEDD, **pose)); m.draw(L); J = m.J(); r = R(seed)
    hx, hy = x - math.sin(math.radians(pose.get('head', 0))) * 170 * k, y - 170 * k
    for _ in range(7):                                                                      # rot patches like frostbite
        px, py = hx + r.uniform(-80, 80) * k, hy + r.uniform(-60, 120) * k; L.oval(px, py, r.uniform(14, 30) * k, r.uniform(10, 22) * k, ROT)
    for sd in ('r', 'l'):
        wx, wy = J['wr_' + sd]
        for _ in range(3): L.oval(wx + r.uniform(-30, 30) * k, wy + r.uniform(-60, 20) * k, r.uniform(10, 22) * k, r.uniform(8, 16) * k, ROT)
    for _ in range(4): L.oval(x + r.uniform(-120, 120) * k, y + r.uniform(150, 500) * k, r.uniform(16, 34) * k, r.uniform(10, 24) * k, (120, 110, 100))   # stains on the coat
    return m


# ================================================================ glove: close inside the box
TEAR = (0, 0)


@piece_set
def glove():
    cv = background((70, 86, 84), (30, 38, 38), 801)
    b = Layer(802); full(b, (96, 116, 112))
    rect(b, -20, 760, 1940, 1100, (130, 140, 136))
    for k in range(9):                                                                  # the rack, soft, far away
        vial(b, 1160 + k * 70, 760, 0.9, label=False)
    rect(b, 1120, 760, 1800, 790, (220, 222, 216))
    for k in range(4): b.stroke([(200 + k * 160, -20), (80 + k * 160, 1100)], 18, (140, 160, 158), taper=False)    # glass sheen
    b.shade([(-20, -20), (1940, -20), (1940, 300), (-20, 300)], k=(0.7, 0.72, 0.74), blur=120)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    global TEAR
    for nm, tear in (('hand', 0), ('hand_torn', 1)):
        g = Layer(803 + tear)
        limb(g, (-200, 1300), (760, 640), 300, 190, RUBBER)
        import puppet as _pp; _sd = _pp.SKIN_D; _pp.SKIN_D = (16, 16, 18)                  # rubber creases, not skin creases
        tips = hand(g, (760, 640), -128, 'grip', 7.0, RUBBER, side=-1, glove=False, nails=False); _pp.SKIN_D = _sd
        vial(g, 1000, 500, 2.2)
        for q in range(4): g.capsule((930, 250 + q * 46), (1070, 262 + q * 46), 24, 24, RUBBER)          # fingers round the vial
        if tips: TEAR = (int(tips[1][0] * 0.6 + 760 * 0.4), int(tips[1][1] * 0.6 + 640 * 0.4))
        if tear:
            tx, ty = TEAR
            g.fill([(tx - 30, ty - 70), (tx + 40, ty - 50), (tx + 50, ty + 50), (tx + 10, ty + 90), (tx - 40, ty + 40)], SKIN_R)
            g.stroke([(tx - 30, ty - 70), (tx - 52, ty - 14), (tx - 40, ty + 40), (tx + 10, ty + 90)], 8, (14, 14, 16))
            g.stroke([(tx + 40, ty - 50), (tx + 64, ty), (tx + 50, ty + 50)], 8, (14, 14, 16))
            g.stroke([(tx + 4, ty - 30), (tx + 12, ty + 40)], 8, (190, 20, 24)); g.oval(tx + 14, ty + 56, 16, 20, (200, 16, 22))
        pcs[nm] = (g, dict(rim_rgb=(60, 64, 68), shadow=(10, 16)))

    def post_v(im, off): text_on(im, off, 1000, 500 - 110 * 2.2, '008', FB, 30, (150, 20, 24))
    lb = Layer(805); rect(lb, 1000 - 16 * 2.2, 500 - 128 * 2.2, 1000 + 16 * 2.2, 500 - 92 * 2.2, (240, 236, 226)); pcs['label'] = (lb, NONE, post_v)
    return cv, pcs, dict(tear=list(TEAR))


# ================================================================ lab: the glove box from the room; Reyes behind the glass
BOX = (360, 430, 1560, 900)


@piece_set
def lab():
    cv = background((40, 46, 50), (14, 16, 18), 811)
    w = Layer(812); full(w, (54, 62, 66)); rect(w, -20, 900, 1940, 1100, (44, 48, 52))
    for k in range(5): w.stroke([(-20, 120 + k * 150), (1940, 120 + k * 150)], 2, (64, 72, 76), taper=False)
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for nm, s in (('reyes', 0.0), ('reyes_sick', 1.0)):
        L = Layer(813 + int(s)); reyes_art(L, 960, 250, 0.62, s); pcs[nm] = (L, dict(rim_rgb=(200, 200, 196)))
    bx = Layer(815); x0, y0, x1, y1 = BOX
    rect(bx, x0 - 30, y1, x1 + 30, y1 + 200, STEEL); rect(bx, x0 - 30, y1, x1 + 30, y1 + 16, STEEL_L)
    hazard_band(bx, x0 - 30, y1 + 150, x1 + 30, y1 + 190, 50)
    box(bx, x0, y0, x1, y1, 22, STEEL_D)
    rect(bx, 560, 830, 1360, 860, (220, 222, 216))
    for k in range(10): vial(bx, 600 + k * 80, 830, 0.8)
    pcs['box'] = (bx, dict(rim_rgb=(150, 154, 160), shadow=None), lambda im, off: text_on(im, off, 960, 1010, 'SCP-008  /  CLASS V BIOHAZARD', FB, 30, (240, 200, 40)))
    gl = Layer(816); x0, y0, x1, y1 = BOX
    for k in range(4): gl.stroke([(x0 + 80 + k * 90, y0 + 10), (x0 + 20 + k * 90, y1 - 10)], 16, (210, 230, 230), taper=False)
    pcs['glass'] = (gl, NONE)
    for nm, tear in (('gloves', 0), ('gloves_torn', 1)):                                  # his black gloves coming in from his side, at the rack
        g = Layer(817 + tear)
        limb(g, (760, 520), (880, 760), 70, 46, RUBBER); hand(g, (880, 760), 20, 'grip', 1.9, RUBBER, side=1, glove=True, nails=False)
        limb(g, (1160, 520), (1060, 750), 70, 46, RUBBER)
        tips = hand(g, (1060, 750), -10, 'reach', 1.9, RUBBER, side=-1, glove=True, nails=False)
        if tear and tips:
            tx, ty = int(tips[1][0] * 0.6 + 1060 * 0.4), int(tips[1][1] * 0.6 + 750 * 0.4)
            g.fill([(tx - 6, ty - 14), (tx + 8, ty - 10), (tx + 8, ty + 12), (tx - 6, ty + 14)], SKIN_R); g.oval(tx + 2, ty + 16, 5, 6, (200, 16, 22))
        pcs[nm] = (g, dict(rim_rgb=(30, 30, 30)))
    cl = Layer(819)                                                                      # her hand on a clipboard, foreground left
    rect(cl, -40, 640, 330, 1120, (150, 110, 70)); rect(cl, -20, 680, 310, 1120, (240, 238, 230)); rect(cl, 100, 620, 190, 690, STEEL_L)
    for q in range(8): cl.stroke([(20, 760 + q * 44), (20 + R(820 + q).uniform(150, 260), 760 + q * 44)], 4, (120, 116, 110), taper=False)
    limb(cl, (520, 1200), (300, 900), 150, 110, TECH['shirt']); hand(cl, (300, 900), 60, 'relaxed', 2.6, (200, 214, 230), side=1, glove=True, nails=False)
    pcs['clip'] = (cl, dict(rim_rgb=(200, 196, 190), shadow=(10, 14)))
    return cv, pcs


# ================================================================ desk: the worker's office (clock and window live)
CLOCK = (1500, 230, 110); WINDOW = (240, 140, 760, 560)


@piece_set
def desk():
    cv = background((150, 150, 144), (90, 90, 86), 821)
    w = Layer(822); full(w, (176, 178, 172)); rect(w, -20, 760, 1940, 1100, (120, 116, 110))
    x0, y0, x1, y1 = WINDOW; rect(w, x0 - 20, y0 - 20, x1 + 20, y1 + 20, (230, 230, 226)); rect(w, x0, y0, x1, y1, (10, 10, 10))
    cx, cy, r = CLOCK; w.oval(cx, cy, r + 14, r + 14, (60, 60, 64)); w.oval(cx, cy, r, r, (246, 244, 236))
    for q in range(12):
        a = q / 12 * 2 * math.pi; w.stroke([(cx + math.sin(a) * r * 0.82, cy - math.cos(a) * r * 0.82), (cx + math.sin(a) * r * 0.95, cy - math.cos(a) * r * 0.95)], 6 if q % 3 == 0 else 3, (30, 30, 30), taper=False)
    rect(w, 1180, 420, 1420, 760, (200, 202, 198)); rect(w, 1196, 436, 1404, 744, (150, 150, 146))            # a filing cabinet
    for q in range(3): rect(w, 1260, 480 + q * 100, 1340, 496 + q * 100, (90, 90, 90))
    put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    pcs['worker'] = man(960, 430, 0.5, 823, rim=(210, 206, 200), sh_r=40, el_r=60, sh_l=-40, el_l=-60, hand_r='grip', hand_l='grip', **WORKER)
    pcs['worker_brow'] = man(960, 430, 0.5, 823, rim=(210, 206, 200), face='calm', head=8, sh_r=40, el_r=60, sh_l=120, el_l=110, hand_l='open', **WORKER)
    pcs['worker_sick'] = man(960, 430, 0.5, 823, rim=(190, 196, 180), face='blank', head=-10, sh_r=10, el_r=4, sh_l=-10, el_l=-4, look=(0.6, 0.3),
                             **dict(WORKER, skin=mix((214, 178, 150), SICK, 0.6)))
    d = Layer(824)
    d.fill([(520, 700), (1400, 700), (1480, 800), (440, 800)], (110, 76, 46), smooth=False); rect(d, 440, 800, 1480, 830, (80, 54, 32))
    for x in (480, 1440): d.stroke([(x, 830), (x, 1100)], 30, (80, 54, 32), taper=False)
    rect(d, 640, 640, 840, 700, (236, 232, 220)); rect(d, 1100, 560, 1300, 700, (50, 52, 56)); rect(d, 1112, 572, 1288, 670, (90, 140, 120))   # papers, a monitor
    pcs['desk'] = (d, dict(rim_rgb=(200, 170, 130)))
    ph = Layer(825)                                                                      # a desk phone
    rect(ph, 860, 650, 1000, 710, (30, 30, 32)); ph.fill([(850, 640), (1010, 640), (990, 616), (870, 616)], (40, 40, 42)); ph.oval(930, 660, 30, 14, (60, 60, 62))
    pcs['phone'] = (ph, dict(rim_rgb=(80, 80, 84), shadow=(3, 4)))
    th = Layer(826)
    rect(th, 760, 420, 1160, 600, (236, 236, 230)); rect(th, 780, 440, 1020, 580, (170, 200, 170)); th.stroke([(1060, 450), (1060, 570)], 16, (220, 220, 220), taper=False)
    pcs['thermo'] = (th, dict(rim_rgb=(200, 200, 196)))
    return cv, pcs, dict(pivots={'phone': [930, 690]})


# ================================================================ eyes: close-ups
@piece_set
def eyes():
    cv = background((30, 30, 32), (10, 10, 12), 831)
    pcs = {}
    for nm, sick, wide in (('glassy', 1, 0), ('wide', 0, 1)):
        L = Layer(832 + wide); sk = mix((222, 190, 164), SICK, 0.5 * sick); skd = mix(sk, (60, 40, 34), 0.3)
        full(L, sk)
        for sx in (-1, 1):
            ex = 960 + sx * 330; ey = 560
            L.shade(oval=(ex, ey + 40, 220, 150), k=(0.8, 0.76, 0.78) if not sick else (0.62, 0.6, 0.66), blur=40)
            L.oval(ex, ey, 200, 110 if wide else 70, (248, 246, 240) if not sick else (236, 210, 200))
            L.oval(ex + (0 if wide else 30), ey + 6, 78, 78, (70, 90, 80) if not sick else (110, 116, 104)); L.oval(ex + (0 if wide else 30), ey + 6, 34 if not wide else 22, 34 if not wide else 22, (10, 10, 10))
            L.dot(ex - 26, ey - 22, 14, (255, 255, 255))
            if sick:
                for q in range(6): a = q / 6 * 2 * math.pi; L.stroke([(ex + math.cos(a) * 190, ey + math.sin(a) * 60), (ex + math.cos(a) * 110, ey + math.sin(a) * 30)], 3, (200, 70, 70))
                L.fill([(ex - 210, ey - 10), (ex, ey - 90), (ex + 210, ey - 10), (ex + 210, ey - 120), (ex - 210, ey - 120)], sk)   # heavy lids
            L.stroke([(ex - 210, ey - (130 if wide else 100)), (ex, ey - (190 if wide else 130)), (ex + 210, ey - (140 if wide else 110))], 26, (40, 28, 22) if wide else (70, 50, 36))
        L.stroke([(960, 600), (930, 860), (980, 880)], 8, skd)
        pcs[nm] = (L, dict(cut=False, shadow=None))
    gl = Layer(834)
    for k in range(3): gl.stroke([(200 + k * 260, -20), (-100 + k * 260, 1100)], 40, (200, 220, 230), taper=False)
    pcs['glass'] = (gl, NONE)
    return cv, pcs


# ================================================================ corridor: the white corridor (vanishing point at the door)
def corridor_walls(L):
    full(L, WALL)
    L.fill([(-20, -20), (1940, -20), (1180, 300), (740, 300)], (236, 238, 236), smooth=False)
    L.fill([(-20, 1100), (1940, 1100), (1180, 800), (740, 800)], (170, 174, 172), smooth=False)
    L.fill([(-20, -20), (740, 300), (740, 800), (-20, 1100)], WALL_D, smooth=False)
    L.fill([(1940, -20), (1180, 300), (1180, 800), (1940, 1100)], mix(WALL_D, WALL, 0.4), smooth=False)
    for k in range(4):
        t = (k / 4) ** 0.7; y = -20 + 320 * t; hw = 460 - 330 * t
        L.fill([(960 - hw, y + 10), (960 + hw, y + 10), (960 + hw * 0.9, y + 40 * (1 - t) + 14), (960 - hw * 0.9, y + 40 * (1 - t) + 14)], (252, 252, 240), smooth=False)
    for sx, x0 in ((-1, 740), (1, 1180)): L.fill([(x0, 780), (x0, 800), (960 + sx * 1120, 1100), (960 + sx * 960, 1100)], HAZ_Y, smooth=False)
    for k in range(3):                                                                    # doors along the walls
        t = 0.25 + k * 0.22; xl = -20 + 760 * t; yt = -20 + 320 * t + 80; yb = 1100 - 300 * t
        L.fill([(xl, yt), (xl + 60 * (1 - t) + 20, yt + 20), (xl + 60 * (1 - t) + 20, yb - 20), (xl, yb)], STEEL, smooth=False)
        xr = 1940 - 760 * t; L.fill([(xr, yt), (xr - 60 * (1 - t) - 20, yt + 20), (xr - 60 * (1 - t) - 20, yb - 20), (xr, yb)], STEEL, smooth=False)
    rect(L, 740, 300, 1180, 800, (200, 202, 198))
    rect(L, 800, 340, 1120, 800, STEEL); rect(L, 800, 340, 1120, 356, STEEL_L)
    L.oval(960, 470, 48, 48, STEEL_D); L.oval(960, 470, 36, 36, (40, 60, 66))
    hazard_band(L, 800, 730, 1120, 760, 36); biohazard(L, 960, 640, 44, RED2, STEEL)


@piece_set
def corridor():
    cv = background((200, 200, 196), (150, 150, 146), 841)
    w = Layer(842); corridor_walls(w); put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    lamp = Layer(843); lamp.oval(960, 318, 34, 16, (120, 20, 20)); pcs['lamp'] = (lamp, dict(rim_rgb=(80, 20, 20), shadow=None))
    L = Layer(844); zed_art(L, 960, feet(800, 0.17), 0.17, 845, head=24, sh_r=-4, el_r=10, sh_l=14, el_l=20, hand_r='limp', hand_l='claw', hip_r=-2, hip_l=4)
    pcs['zed_far'] = (L, dict(rim_rgb=(90, 96, 86), shadow=(2, 3)))
    L = Layer(846); zed_art(L, 1000, feet(1060, 0.5), 0.5, 847, head=-20, sh_r=-6, el_r=-14, sh_l=12, el_l=24, hand_r='claw', hand_l='claw', hip_r=-10, kn_r=14, hip_l=8)
    pcs['zed_near'] = (L, dict(rim_rgb=(90, 96, 86), shadow=(6, 8)))
    gp = Layer(848)                                                                      # the guard's arms and pistol, from behind his shoulder
    limb(gp, (160, 1200), (560, 790), 150, 110, GUARD['shirt']); limb(gp, (420, 1220), (600, 800), 140, 100, GUARD['shirt_d'])
    hand(gp, (570, 800), -110, 'fist', 1.0, (214, 178, 150), side=1); hand(gp, (600, 810), -120, 'fist', 1.0, (214, 178, 150), side=-1)
    gp.fill([(560, 730), (770, 700), (776, 738), (650, 756), (636, 830), (586, 836)], (22, 22, 24), smooth=False)
    pcs['guard'] = (gp, dict(rim_rgb=(110, 116, 124), shadow=(4, 6)))
    pcs['gun'] = (Layer(849), NONE)
    gx, gy = 610, 720
    GUN_TIP[:] = [770, 720]
    hole = Layer(850); hole.oval(1010, 690, 9, 9, (20, 16, 16)); pcs['hole'] = (hole, NONE)
    pcs['staff'] = man(1200, feet(1000, 0.42), 0.42, 851, rim=(200, 200, 196), face='afraid', sh_r=-20, el_r=-30, hand_r='open', **WORKER)
    pcs['guard_stop'] = man(820, feet(1000, 0.46), 0.46, 852, rim=(110, 116, 124), face='stern', sh_l=-100, el_l=-10, hand_l='open', **GUARD)
    return cv, pcs, dict(pivots={'zed_far': [960, 800], 'zed_near': [1000, 1060]}, gun_tip=GUN_TIP)


# ================================================================ door: a steel door close; the round window
WIN = (960, 380, 150)


@piece_set
def door():
    cv = background((150, 150, 146), (60, 60, 58), 861)
    w = Layer(862); full(w, WALL_D); rect(w, -20, 1000, 1940, 1100, (110, 112, 110))
    rect(w, 560, -20, 1360, 1010, (190, 192, 188)); rect(w, 610, 20, 1310, 1000, STEEL); rect(w, 610, 20, 1310, 50, STEEL_L)
    rect(w, 610, 996, 1310, 1012, (8, 8, 8))
    cx, cy, r = WIN; w.oval(cx, cy, r + 30, r + 30, STEEL_D)
    rect(w, 1180, 560, 1240, 720, STEEL_D); rect(w, 1110, 610, 1220, 640, STEEL_L)
    hazard_band(w, 610, 900, 1310, 950, 44)
    for yy in (80, 960): w.oval(640, yy, 8, 8, STEEL_D); w.oval(1280, yy, 8, 8, STEEL_D)
    put(cv, w, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    win = Layer(863); win.oval(cx, cy, r, r, (24, 30, 34)); pcs['window'] = (win, NONE, lambda im, off: None)
    gl = Layer(864); gl.stroke([(cx - 100, cy - 60), (cx - 40, cy - 116)], 14, (120, 150, 156)); gl.stroke([(cx - 60, cy + 40), (cx + 20, cy - 50)], 6, (100, 130, 136))
    pcs['glass'] = (gl, NONE)
    lab_ = Layer(865); rect(lab_, 800, 760, 1120, 820, (190, 192, 186)); pcs['plate'] = (lab_, NONE, lambda im, off: text_on(im, off, 960, 790, 'QTR  B-12', FB, 52, (40, 42, 46)))
    pm = Layer(866)                                                                      # a palm pressed on the glass (from inside)
    pm.oval(cx + 10, cy + 40, 70, 80, (236, 200, 190))
    for k in range(4): x = cx - 50 + k * 34; pm.capsule((x + 10, cy - 20), (x + 4 - (k - 1.5) * 6, cy - 110 + abs(k - 1.5) * 18), 15, 16, (236, 200, 190))
    pm.capsule((cx + 70, cy + 40), (cx + 120, cy - 10), 16, 17, (236, 200, 190))
    pcs['palm'] = (pm, dict(rim_rgb=(200, 170, 160), shadow=None))
    f = Layer(867)                                                                       # grey fingertips, a smear
    for k in range(4):
        x = cx - 60 + k * 40; y = cy - 50 + abs(k - 1.5) * 16
        f.capsule((x, y), (x + 4, y + 110), 17, 19, SICK); f.oval(x, y - 6, 12, 9, (150, 150, 130)); f.oval(x + 2, y + 40, 8, 6, ROT)
    f.fill([(cx - 74, cy + 50), (cx + 106, cy + 50), (cx + 94, cy + 110), (cx - 66, cy + 114)], SICK_D)
    pcs['fingers'] = (f, dict(rim_rgb=(100, 104, 90), shadow=None))
    sm = Layer(868); sm.stroke([(cx - 70, cy + 70), (cx - 40, cy + 110), (cx + 20, cy + 120), (cx + 80, cy + 90)], 22, (120, 40, 40)); pcs['smear'] = (sm, NONE)
    sh = Layer(869); rect(sh, 610, 996, 830, 1012, (0, 0, 0)); pcs['shadow'] = (sh, NONE)
    nt = Layer(870); nt.fill([(820, 1020), (1100, 1010), (1110, 1080), (830, 1090)], (240, 236, 222), smooth=False)
    pcs['note'] = (nt, dict(rim_rgb=(200, 194, 180), shadow=(3, 4)), lambda im, off: text_on(im, off, 965, 1050, "Just tired. Don't worry.", FH, 22, (40, 40, 80)))
    hd = Layer(871)                                                                      # a grey hand closing on the handle (close-up use)
    limb(hd, (1500, 820), (1260, 660), 110, 80, (200, 200, 194)); hand(hd, (1250, 650), 120, 'claw', 2.4, ZED, side=-1)
    for q in range(4): hd.oval(1260 + R(872 + q).uniform(-30, 30), 640 + R(873 + q).uniform(-30, 30), 10, 8, ROT)
    pcs['zhand'] = (hd, dict(rim_rgb=(100, 104, 90)))
    return cv, pcs, dict(win=list(WIN))


# ================================================================ reyes: close (well / sick), his room
@piece_set
def reyes():
    cv = background((70, 80, 84), (26, 30, 32), 881)
    w = Layer(882); full(w, (88, 98, 102)); rect(w, -20, 900, 1940, 1100, (60, 66, 70))
    for k in range(6): w.stroke([(-20, 150 + k * 150), (1940, 150 + k * 150)], 2, (78, 88, 92), taper=False)
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for nm, s in (('ok', 0.0), ('sick', 1.0)):
        L = Layer(883 + int(s)); reyes_art(L, 960, 380, 0.95, s)
        if s:
            for q, (u, v) in enumerate(((-80, -90), (60, -110), (100, 60), (-100, 70), (10, -130))):
                X, Y = 960 + u * 0.95, 380 + v * 0.95; L.fill([(X, Y - 10), (X + 7, Y + 6), (X, Y + 12), (X - 7, Y + 6)], (230, 240, 240))
        pcs[nm] = (L, dict(rim_rgb=(210, 210, 206)))
    s = 0.95; my = 380 + 100 * s
    sm = Layer(885); sm.stroke([(960 - 70 * s, my), (960, my + 30 * s), (960 + 70 * s, my - 4 * s)], 6, (150, 70, 70)); sm.stroke([(960 - 60 * s, my + 4 * s), (960, my + 20 * s), (960 + 60 * s, my)], 10, (246, 244, 236))
    pcs['smile'] = (sm, NONE)
    mo = Layer(886); mo.stroke([(960 - 60 * s, my + 18 * s), (960, my + 10 * s), (960 + 60 * s, my + 22 * s)], 5, (120, 60, 60)); pcs['frown'] = (mo, NONE)
    th = Layer(887); rect(th, 1360, 700, 1660, 820, (236, 236, 230)); rect(th, 1376, 716, 1560, 804, (170, 200, 170))
    pcs['thermo'] = (th, dict(rim_rgb=(200, 200, 196)), lambda im, off: text_on(im, off, 1468, 760, '40.6', FM, 64, (30, 30, 30)))
    return cv, pcs


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(901)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (40, 46, 44)); vial(pg, 1250, 370, 1.0)
    biohazard(pg, 1250, 640, 60, (200, 30, 34), PAPER)
    LINES = ['Item #: SCP-008', 'Object Class: Euclid', '', 'Samples: Class 5 extreme biological hazard.', 'Held at G2 sites only.', '',
             'Infectiousness: 100%', 'Lethality: 100%']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-008', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'ZOMBIE PLAGUE', FI, 44, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
        text_on(im, off, 1250, 730, 'CLASS V', FI, 34, (200, 30, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(902 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    ring = Layer(905); ring.stroke(ell(SCALE_X[1], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (ring, NONE)
    rb = Layer(906); rb.stroke(ell(1250, 660, 130, 120, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring_bio'] = (rb, NONE)
    for i, y in enumerate((570 + 6 * 48, 570 + 7 * 48)):
        h = Layer(907 + i); rect(h, 570, y - 24, 1000, y + 24, (240, 200, 60)); pcs[f'hl_{i}'] = (h, dict(NONE, wash=0))
    # the rule cards: what happens if
    RULES = [('IF: CONTAINMENT BREACH', 'BREACH'), ('IF: POWER FAILURE', 'POWER'), ('IF: NO CONTACT FOR 8 HOURS', 'SILENCE'), ('IF: ORDERED SHUT BY ANY GOVERNMENT', 'GOV')]
    for i, (s, _) in enumerate(RULES):
        c = sheet(910 + i, 560, 300, 1360, 780)
        rect(c, 560, 300, 1366, 380, (40, 40, 44))
        def post_c(im, off, s=s, i=i):
            text_on(im, off, 963, 340, f'PROTOCOL 008-{i + 1}', FB, 34, (240, 236, 226)); text_on(im, off, 960, 470, s, FCB, 38, (30, 28, 28))
            text_on(im, off, 960, 560, 'THEN:', FCB, 30, (100, 96, 90))
        pcs[f'card{i}'] = (c, CK, post_c)
    ev = sheet(915, 560, 300, 1360, 780)
    rect(ev, 620, 460, 1300, 740, (250, 248, 240)); box(ev, 620, 460, 1300, 740, 3, (120, 116, 110))
    pcs['card_evac'] = (ev, CK, lambda im, off: text_on(im, off, 960, 370, 'EVACUATION PLAN', FI, 64, (30, 28, 28)))
    # the 1959 folder: a black and white photo of a handshake, a red star and the Foundation's mark
    fd = Layer(916)
    fd.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    rect(fd, 640, 300, 1280, 720, (236, 232, 222)); rect(fd, 660, 320, 1260, 700, (120, 118, 112))
    for xh, sd in ((830, 1), (1090, -1)):                                                   # two men, grey
        fd.oval(xh, 440, 50, 60, (200, 198, 192)); fd.fill([(xh - 100, 700), (xh - 90, 530), (xh, 500), (xh + 90, 530), (xh + 100, 700)], (60, 60, 58))
        fd.oval(xh, 400, 52, 26, (40, 40, 40))
    fd.stroke([(900, 600), (1020, 600)], 30, (200, 198, 192)); fd.shade([(660, 320), (1260, 320), (1260, 700), (660, 700)], k=(0.9, 0.9, 0.9), blur=60)
    star = [(760 + 50 * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.42), 820 + 50 * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.42)) for k in range(10)]
    fd.fill(star, (200, 30, 30), smooth=False); logo(fd, 1160, 820, 50, (110, 84, 52), MANILA)
    pcs['deal'] = (fd, dict(rim_rgb=(150, 120, 80)), lambda im, off: (text_on(im, off, 960, 250, 'JOINT OPERATION  1959', FCB, 40, (60, 40, 30)), text_on(im, off, 960, 820, 'G2', FI, 60, (60, 40, 30))))
    # the addendum
    ad = sheet(917)
    def post_ad(im, off):
        text_on(im, off, 960, 220, 'ADDENDUM 008-1', FI, 60, (40, 36, 34))
        for i, s in enumerate(('SCP-500 has been found to cure', 'SCP-008 infection completely,', 'even in the advanced stages.')): tl(im, off, 600, 420 + i * 64, s, FCB, 36, (40, 36, 34))
        tl(im, off, 600, 820, '(end of file)', FCB, 26, (120, 116, 110))
    pcs['addendum'] = (ad, CK, post_ad)
    h = Layer(918); rect(h, 590, 388, 1340, 580, (240, 200, 60)); pcs['hl_ad'] = (h, dict(NONE, wash=0))
    # the calendar: four pages
    for i, m in enumerate(('JAN', 'FEB', 'MAR', 'APR')):
        c = sheet(920 + i, 700, 200, 1220, 900, rgb=(246, 244, 238)); rect(c, 700, 200, 1226, 330, (180, 30, 30))
        for rw in range(5):
            for cl in range(7): box(c, 720 + cl * 70, 360 + rw * 100, 780 + cl * 70, 440 + rw * 100, 2, (180, 176, 170))
        pcs[f'cal{i}'] = (c, CK, lambda im, off, m=m: text_on(im, off, 963, 265, m, FI, 80, (250, 246, 240)))
    bl = sheet(925)
    pcs['blank'] = (bl, CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-008', FI, 80, (40, 36, 34)))
    def st(nm, lines, w, h, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-008', 'THE ZOMBIE PLAGUE'], 1300, 380, rot=4, seed=1)
    st('st_inf', ['INFECTIOUSNESS 100%'], 1100, 170, rot=-4, seed=2, xy=(960, 430))
    st('st_let', ['LETHALITY 100%'], 1000, 170, rot=3, seed=3, xy=(960, 660))
    for i in range(4): st(f'st_burn{i}', ['BURN AND', 'IRRADIATE'], 620, 230, rot=-6 + i * 4, seed=4 + i, xy=(960, 680))
    st('st_unknown', ['STATUS', 'UNKNOWN'], 800, 300, rot=-6, seed=9)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=10)
    st('st_closed', ['CLOSED'], 760, 220, rot=5, seed=11)
    st('st_none', ['NONE'], 560, 200, rot=-5, seed=12, xy=(960, 600))
    return cv, pcs


# ================================================================ site: the buried facility at night; the scorch mark
@piece_set
def site():
    cv = background((14, 18, 30), (4, 6, 10), 931)
    s = Layer(932); r = R(933); rect(s, -20, -20, 1940, 1100, (16, 20, 34))
    for _ in range(160): s.dot(r.uniform(-20, 1940), r.uniform(-20, 520), r.uniform(0.6, 2.0), (200, 200, 220))
    s.fill([(-20, 640), (500, 560), (1100, 600), (1500, 540), (1940, 620), (1940, 1100), (-20, 1100)], (190, 200, 214))           # snow
    s.fill([(-20, 640), (300, 590), (500, 560), (300, 600)], (210, 220, 232))
    for k in range(5): s.stroke([(100 + k * 400, 1100), (960, 640)], 2, (170, 180, 196), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    b = Layer(934)
    b.fill([(640, 640), (760, 560), (1160, 560), (1280, 640)], (220, 224, 230), smooth=False); rect(b, 760, 520, 1160, 562, (200, 204, 212))
    rect(b, 900, 580, 1020, 640, (40, 44, 50)); rect(b, 1080, 470, 1100, 520, (120, 124, 130))
    pcs['building'] = (b, dict(rim_rgb=(160, 166, 176), shadow=None))
    sc = Layer(935); sc.fill(ell(960, 620, 380, 70), (24, 20, 20)); sc.fill(ell(960, 620, 250, 44), (10, 8, 8))
    for k in range(9): a = k / 9 * 2 * math.pi; sc.stroke([(960 + math.cos(a) * 360, 620 + math.sin(a) * 66), (960 + math.cos(a) * 480, 620 + math.sin(a) * 90)], 10, (60, 56, 56))
    pcs['scorch'] = (sc, NONE)
    return cv, pcs, dict(ring=[[960 + 330 * math.cos(a), 610 + 60 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)])


# ================================================================ micro: a microscope on a bench; what it sees
@piece_set
def micro():
    cv = background((40, 50, 54), (14, 18, 20), 941)
    b = Layer(942); full(b, (56, 68, 72)); rect(b, -20, 820, 1940, 1100, (200, 204, 206)); rect(b, -20, 820, 1940, 840, (230, 232, 234))
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    m = Layer(943)
    m.fill([(740, 820), (1180, 820), (1160, 780), (760, 780)], (30, 32, 36), smooth=False)
    m.stroke([(1080, 780), (1080, 380), (960, 300)], 60, (230, 232, 234))
    rect(m, 800, 600, 1060, 630, (40, 42, 46)); m.stroke([(930, 300), (930, 560)], 54, (40, 42, 46), taper=False); m.oval(930, 570, 30, 14, (160, 200, 255))
    m.stroke([(930, 300), (840, 160)], 46, (40, 42, 46), taper=False); m.oval(840, 160, 28, 18, (20, 20, 22))
    m.oval(1080, 560, 40, 40, (60, 62, 68)); rect(m, 880, 590, 980, 600, (236, 240, 240))
    pcs['scope'] = (m, dict(rim_rgb=(220, 226, 230), shadow=(8, 12)))
    pr = Layer(944); rect(pr, -20, -20, 1940, 1100, (220, 210, 220)); r = R(945)
    for _ in range(26):                                                                   # healthy proteins: neat coils, blue
        x, y = r.uniform(100, 1820), r.uniform(80, 1000)
        if abs(x - 960) < 360 and abs(y - 540) < 300: continue
        pr.stroke([(x + 26 * math.cos(q * 1.1), y + 18 * math.sin(q * 1.1) + q * 4) for q in range(12)], 8, (80, 110, 190))
    pts = []; x, y = 960, 540
    for q in range(70): a = r.uniform(0, 2 * math.pi); x = min(1240, max(680, x + math.cos(a) * 60)); y = min(780, max(300, y + math.sin(a) * 60)); pts.append((x, y))
    pr.stroke(pts, 16, (190, 40, 60)); pr.stroke(pts, 5, (240, 120, 130))
    pcs['prion'] = (pr, NONE)
    wr = Layer(946); r = R(947)
    for _ in range(14):
        x, y = r.uniform(100, 1820), r.uniform(80, 1000)
        if abs(x - 960) < 360 and abs(y - 540) < 300: continue
        p = [(x, y)]
        for q in range(8): a = r.uniform(0, 2 * math.pi); p.append((p[-1][0] + math.cos(a) * 30, p[-1][1] + math.sin(a) * 30))
        wr.stroke(p, 9, (190, 40, 60))
    pcs['turned'] = (wr, NONE)
    return cv, pcs


# ================================================================ space
@piece_set
def space():
    cv = background((6, 6, 10), (0, 0, 2), 951)
    s = Layer(952); r = R(953); rect(s, -20, -20, 1940, 1100, (4, 4, 8))
    for _ in range(420): s.dot(r.uniform(-20, 1940), r.uniform(-20, 1100), r.uniform(0.6, 2.2), mix((150, 150, 170), (255, 255, 255), r.uniform(0, 1)))
    put(cv, s, cut=False, shadow=None, wash=0, pool=0)
    return cv, {}


# ================================================================ pills: SCP-500 under a lamp, behind its own locks
@piece_set
def pills():
    cv = background((30, 30, 34), (8, 8, 10), 961)
    b = Layer(962); full(b, (28, 28, 32)); rect(b, -20, 760, 1940, 1100, (50, 52, 56))
    b.light(oval=(960, 700, 520, 300), k=(1.6, 1.55, 1.4), blur=120)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    t = Layer(963); t.fill([(560, 760), (1360, 760), (1420, 840), (500, 840)], STEEL_L, smooth=False); rect(t, 500, 840, 1420, 860, STEEL)
    rect(t, 840, 640, 1080, 790, (236, 232, 220)); rect(t, 840, 640, 1080, 680, (200, 30, 30))
    for q in range(7): t.oval(700 + q * 18 + (q % 2) * 6, 800 + (q % 3) * 6, 14, 9, (210, 30, 30)); t.dot(696 + q * 18, 796, 3, (255, 160, 160))
    pcs['tray'] = (t, dict(rim_rgb=(200, 200, 200)), lambda im, off: text_on(im, off, 960, 730, 'SCP-500', FB, 40, (40, 36, 34)))
    lp = Layer(964); lp.fill([(860, -20), (1060, -20), (1040, 150), (880, 150)], (40, 40, 44)); lp.fill([(800, 150), (1120, 150), (1060, 210), (860, 210)], (60, 60, 64))
    pcs['lamp'] = (lp, dict(rim_rgb=(80, 80, 84), shadow=None))
    mesh = Layer(965); box(mesh, 380, 180, 1540, 940, 22, STEEL_D)
    for x in range(380, 1540, 60): mesh.stroke([(x, 180), (x, 940)], 4, (90, 92, 98), taper=False)
    for y in range(180, 940, 60): mesh.stroke([(380, y), (1540, y)], 4, (90, 92, 98), taper=False)
    rect(mesh, 1420, 520, 1500, 620, (180, 150, 60)); mesh.oval(1460, 560, 14, 14, (40, 40, 40))
    pcs['cage'] = (mesh, dict(rim_rgb=(120, 120, 126), shadow=None))
    return cv, pcs


# ================================================================ rule: the protocol sign and the SILENCE TIMER
TIMER = (720, 600, 1200, 760)


@piece_set
def rule():
    cv = background((60, 56, 54), (20, 18, 18), 971)
    w = Layer(972); full(w, (120, 118, 114))
    rect(w, 560, 60, 1360, 500, (236, 232, 222)); rect(w, 560, 60, 1360, 140, RED2)
    for k in range(2):
        y = 820 + k * 140; rect(w, 300, y, 1620, y + 110, STEEL_D)
        for q in range(6): rect(w, 330, y + 14 + q * 16, 1590, y + 22 + q * 16, (20, 18, 18))
    rect(w, *TIMER, (20, 20, 22)); box(w, *TIMER, 8, (60, 60, 64))
    def post(im, off):
        text_on(im, off, 960, 100, 'SITE PROTOCOL 008-G2', FB, 44, (250, 246, 240))
        for k, s in enumerate(('BREACH  >  INCINERATION', 'POWER FAILURE  >  INCINERATION', '8 HOURS SILENCE  >  INCINERATION', 'NO EVACUATION.')):
            text_on(im, off, 960, 200 + k * 76, s, FB if k == 3 else FM, 40 if k == 3 else 34, (180, 20, 24) if k == 3 else (30, 28, 28))
        text_on(im, off, 960, 575, 'SILENCE TIMER', FM, 28, (230, 230, 230))
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    sign = Layer(973); rect(sign, 560, 60, 1360, 500, (236, 232, 222)); rect(sign, 560, 60, 1360, 140, RED2); rect(sign, 720, 556, 1200, 594, (120, 118, 114)); pcs = {'text': (sign, NONE, post)}
    return cv, pcs


# ================================================================ radio: the console, a chewed line
@piece_set
def radio():
    cv = background((40, 44, 40), (12, 14, 12), 981)
    w = Layer(982); full(w, (50, 56, 52))
    rect(w, 300, 200, 1620, 820, (70, 76, 70)); rect(w, 360, 250, 1000, 560, (30, 34, 30))
    for k in range(12): w.oval(420 + k * 90, 680, 26, 26, (30, 30, 30)); w.oval(420 + k * 90, 680, 10, 10, (200, 200, 190))
    for k in range(4): rect(w, 1100 + k * 120, 300, 1190 + k * 120, 360, (200, 60 + k * 30, 40))
    rect(w, -20, 820, 1940, 1100, (40, 40, 38))
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    lb = Layer(983); rect(lb, 540, 140, 1380, 200, (36, 40, 38)); pcs = {'label': (lb, NONE, lambda im, off: text_on(im, off, 960, 170, 'SITE LINK  /  OUTSIDE', FB, 40, (220, 220, 200)))}
    c = Layer(984)
    c.stroke([(1500, 820), (1540, 900), (1520, 980)], 26, (20, 20, 20)); c.fill([(1506, 970), (1536, 980), (1530, 1010), (1502, 1004)], (190, 120, 60))
    for q in range(5): c.stroke([(1516 + q * 4, 1004), (1510 + q * 6, 1032 + q * 3)], 3, (210, 140, 60))
    c.stroke([(1700, 1100), (1690, 1050), (1660, 1040)], 26, (20, 20, 20)); c.fill([(1650, 1030), (1676, 1024), (1680, 1052), (1654, 1058)], (190, 120, 60))
    for q in range(4): c.stroke([(1652 - q * 4, 1032), (1630 - q * 5, 1020 - q * 4)], 3, (210, 140, 60))
    pcs['cable'] = (c, dict(rim_rgb=(40, 40, 40), shadow=None))
    return cv, pcs


# ================================================================ tech: her room; she sits with her back to the door
@piece_set
def tech():
    cv = background((60, 62, 66), (18, 20, 22), 991)
    w = Layer(992); full(w, (92, 96, 100)); rect(w, -20, 860, 1940, 1100, (70, 72, 74))
    rect(w, 660, 60, 1260, 880, STEEL); rect(w, 660, 60, 1260, 84, STEEL_L); w.oval(960, 300, 120, 120, STEEL_D); w.oval(960, 300, 96, 96, (24, 30, 34))
    rect(w, 660, 872, 1260, 888, (8, 8, 8)); rect(w, 1120, 480, 1180, 620, STEEL_D)
    rect(w, 1400, 600, 1880, 880, (90, 70, 60)); rect(w, 1400, 560, 1880, 640, (210, 204, 196))                               # her bed
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    l = Layer(993); Man(960, 610, 0.42, face='afraid', sh_r=25, el_r=55, sh_l=-25, el_l=-55, hand_r='relaxed', hand_l='relaxed', **TECH).draw(l)
    im, off = sprite(l, rim_rgb=(200, 210, 220), shadow=(4, 6)); cut = int((610 + 540 * 0.42) * SS - off[1])
    im = im.crop((0, 0, im.width, max(1, cut)))
    kn = Layer(994)
    for sd in (-1, 1):                                                                     # knees drawn up in front of her
        limb(kn, (960 + sd * 40, 860), (960 + sd * 60, 740), 46, 40, TECH['pants']); limb(kn, (960 + sd * 60, 740), (960 + sd * 90, 870), 40, 34, TECH['pants'])
        kn.oval(960 + sd * 100, 876, 30, 12, TECH['boots'])
    ki, ko = sprite(kn, rim_rgb=(200, 210, 220), shadow=(4, 6))
    x0 = min(off[0], ko[0]); y0 = min(off[1], ko[1]); x1 = max(off[0] + im.width, ko[0] + ki.width); y1 = max(off[1] + im.height, ko[1] + ki.height)
    out = Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0)); out.alpha_composite(im, (int(off[0] - x0), int(off[1] - y0))); out.alpha_composite(ki, (int(ko[0] - x0), int(ko[1] - y0)))
    pcs['her'] = ('img', out, (int(x0), int(y0)))
    return cv, pcs


# ================================================================ palm: her bare hand, palm up; a thin scratch she doesn't remember
@piece_set
def palm():
    cv = background((40, 30, 30), (10, 8, 8), 1001)
    w = Layer(1002); full(w, (34, 26, 26)); put(cv, w, cut=False, shadow=None, wash=0, pool=0)
    pcs = {}
    sl = Layer(1003); limb(sl, (1100, 1500), (980, 860), 330, 260, TECH['shirt'])
    hand(sl, (980, 860), 172, 'open', 7.0, SKIN, side=1, glove=False, view='palm')
    pcs['hand'] = (sl, dict(rim_rgb=(200, 170, 150)))
    sc = Layer(1004); sc.stroke([(880, 640), (960, 590), (1040, 520)], 8, (180, 30, 34)); sc.stroke([(884, 646), (960, 600), (1044, 528)], 3, (230, 120, 110))
    pcs['scratch'] = (sc, NONE)
    return cv, pcs


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        save(n, r[0], r[1], r[2] if len(r) > 2 else None)
