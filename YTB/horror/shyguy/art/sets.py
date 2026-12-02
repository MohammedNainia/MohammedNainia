"""Cut-out pieces for "Don't Look at Its Face" (after SCP-096, our own creature), Mujina paper painter, 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Sets: beach (the holiday photo, the thin pale thing by the rocks; the phone around it), room (Haru in bed, the window
behind her, the hand on the glass), view (out of the window: the city at night, something running on the hills),
news (the TV map: a straight line from the beach to her city), face (its face, the jaw that tears open)."""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'dontblink', 'art'))
from paper import Layer, sprite, background, R, INK
from sets import haru_head, haru_face, save as _save, BLANKET, SHEET, WOOD, SKIN, YEL, HAIR   # Don't Blink's Haru

ROOT = os.path.join(HERE, 'out', 'sprites')
PALE = (222, 218, 212); PALE_D = (170, 164, 160)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).convert('RGBA')
    for k, (lay, kw) in pieces.items():
        im, off = sprite(lay, **kw); im.save(os.path.join(d, k + '.png')); meta[k] = off
        if not k.startswith('x_'): sheet.alpha_composite(im, off)
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def thin_thing(lay, cx, foot, h, run=0.0):
    """it: very tall, very thin, pale, arms hanging past the knees, the head a little too small. run 0..1 leans it forward"""
    k = h / 900; top = foot - h; lean = 120 * run * k
    def X(x, y=0): return cx + x * k + lean * (1 - y / 900)
    def Y(y): return top + y * k
    lay.capsule((X(-34, 250), Y(250)), (X(-70, 760), Y(760)), 12 * k, 9 * k, PALE)        # the arms, down past the knees
    lay.capsule((X(34, 250), Y(250)), (X(68 + 60 * run, 760), Y(760 - 80 * run)), 12 * k, 9 * k, PALE)
    lay.capsule((X(-18, 520), Y(520)), (X(-24 - 50 * run, 900), Y(900)), 14 * k, 10 * k, PALE)   # legs
    lay.capsule((X(18, 520), Y(520)), (X(26 + 70 * run, 880), Y(880)), 14 * k, 10 * k, PALE)
    lay.fill([(X(-40, 230), Y(230)), (X(40, 230), Y(230)), (X(30, 540), Y(540)), (X(-30, 540), Y(540))], PALE)   # the narrow chest
    for j in range(5): lay.stroke([(X(-26, 300 + j * 34), Y(300 + j * 34)), (X(26, 300 + j * 34), Y(300 + j * 34))], 2 * k, PALE_D)   # ribs
    lay.capsule((X(0, 150), Y(150)), (X(0, 240), Y(240)), 9 * k, 9 * k, PALE)
    lay.oval(X(0, 100), Y(100), 48 * k, 64 * k, PALE)
    lay.shade([(X(10, 0), Y(0)), (X(80, 0), Y(0)), (X(80, 900), Y(900)), (X(10, 900), Y(900))], (0.72, 0.72, 0.8), 14 * k)


def its_face(lay, cx, cy, s=1.0, jaw=False):
    """the face nobody should see: long, bald, grey-white, two sunken black pits, a small closed mouth"""
    def X(x): return cx + x * s
    def Y(y): return cy + y * s
    if jaw:                                                         # the lower jaw, with the stretched cheeks that tie it to the head
        lay.fill([(X(-168), Y(-200)), (X(168), Y(-200)), (X(150), Y(420)), (X(60), Y(520)), (X(-60), Y(520)), (X(-150), Y(420))], PALE)
        lay.fill([(X(-120), Y(-200)), (X(120), Y(-200)), (X(110), Y(380)), (X(-110), Y(380))], (30, 6, 8))
        for k in (-1, 1): lay.stroke([(X(k * 140), Y(-180)), (X(k * 132), Y(100)), (X(k * 128), Y(400))], 4 * s, PALE_D)   # tearing skin
        for j in range(9): lay.fill([(X(-100 + j * 24), Y(140)), (X(-86 + j * 24), Y(140)), (X(-93 + j * 24), Y(168))], (210, 200, 176), smooth=False)
        lay.shade([(X(-150), Y(380)), (X(150), Y(380)), (X(60), Y(520)), (X(-60), Y(520))], (0.7, 0.7, 0.76), 20 * s)
        return
    lay.fill([(X(-170), Y(-80)), (X(-150), Y(-300)), (X(0), Y(-380)), (X(150), Y(-300)), (X(170), Y(-80)), (X(160), Y(160)), (X(-160), Y(160))], PALE)
    for k in (-1, 1):
        lay.oval(X(k * 70), Y(-90), 44 * s, 60 * s, (8, 6, 8))                       # sunken pits, no eyes in them
        lay.stroke([(X(k * 70 - 50), Y(-160)), (X(k * 70), Y(-176)), (X(k * 70 + 50), Y(-160))], 5 * s, PALE_D)
    lay.stroke([(X(0), Y(-40)), (X(-6), Y(40)), (X(8), Y(56))], 4 * s, PALE_D)
    lay.fill([(X(-120), Y(140)), (X(120), Y(140)), (X(100), Y(170)), (X(-100), Y(170))], (40, 10, 12), smooth=False)   # top of the mouth
    for j in range(9): lay.fill([(X(-100 + j * 24), Y(140)), (X(-86 + j * 24), Y(140)), (X(-93 + j * 24), Y(112))], (210, 200, 176), smooth=False)
    lay.shade([(X(60), Y(-380)), (X(170), Y(-300)), (X(160), Y(160)), (X(60), Y(160))], (0.66, 0.66, 0.74), 40 * s)


# ---------------------------------------------------------------- 1. the holiday photo on her phone
@piece_set
def beach():
    cv = background((150, 186, 220), (226, 206, 160), 11, blotch=0.06)     # a bright day: the only light scene
    pcs = {}
    p = Layer(12)
    p.fill([(-20, 700), (1100, 700), (1100, 980), (-20, 980)], (60, 120, 170), smooth=False)                 # the sea
    for i in range(14): r = R(13 + i); y = r.uniform(720, 960); x = r.uniform(-20, 1000); p.stroke([(x, y), (x + r.uniform(40, 120), y)], 3, (180, 210, 230), taper=True)
    p.fill([(-20, 980), (1100, 940), (1100, 1960), (-20, 1960)], (222, 200, 150), smooth=False)              # the sand
    p.fill([(640, 1010), (700, 860), (800, 820), (900, 860), (1000, 820), (1100, 870), (1100, 1080), (640, 1080)], (90, 80, 76))   # rocks at the back
    p.fill([(-20, 1200), (200, 1080), (360, 1140), (380, 1300), (-20, 1320)], (100, 90, 84))
    p.shade([(640, 1040), (1100, 1040), (1100, 1080), (640, 1080)], (0.7, 0.7, 0.75), 10)
    pcs['scene'] = (p, dict(cut=False))
    f = Layer(14); thin_thing(f, 780, 1050, 120); pcs['figure'] = (f, dict(rim=1.0, shadow=None, rim_rgb=(200, 196, 190)))
    h = Layer(15)                                                    # Haru and a friend in the front of the photo, smiling
    haru_head(h, 330, 1180, 0.9, body=True); h.oval(330 - 36 * 0.9 + 36 * 0.9, 1180 + 200 * 0.9, 1, 1, SKIN)
    for k in (-1, 1): h.stroke([(330 + k * 36 * 0.9 - 14, 1180 + 196 * 0.9), (330 + k * 36 * 0.9, 1180 + 188 * 0.9), (330 + k * 36 * 0.9 + 14, 1180 + 196 * 0.9)], 4)
    h.stroke([(330 - 26, 1180 + 270), (330, 1180 + 290), (330 + 26, 1180 + 270)], 4, (120, 50, 50))
    pcs['selfie'] = (h, dict(rim_rgb=(240, 236, 226)))
    b = Layer(16)                                                    # the phone: a black bezel round the photo, her thumb
    b.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960), (-20, -20), (40, 120), (40, 1800), (1040, 1800), (1040, 120), (40, 120)], (10, 10, 12), smooth=False)
    b.capsule((1200, 1960), (930, 1720), 90, 70, SKIN); b.oval(920, 1700, 70, 60, SKIN)
    pcs['bezel'] = (b, dict(rim_rgb=(40, 40, 46), shadow=None))
    return cv, pcs


# ---------------------------------------------------------------- 2. Haru in bed, the window behind her
@piece_set
def room():
    cv = background((10, 12, 20), (16, 16, 22), 21)
    pcs = {}
    w = Layer(22)
    w.fill([(560, 260), (1000, 260), (1000, 900), (560, 900)], (14, 18, 34), smooth=False)                  # the window, black outside
    for x in (550, 1010): w.stroke([(x, 250), (x, 910)], 14, (50, 46, 46), smooth=False, taper=False)
    for y in (250, 910): w.stroke([(550, y), (1010, y)], 14, (50, 46, 46), smooth=False, taper=False)
    w.stroke([(780, 260), (780, 900)], 8, (40, 38, 40), smooth=False, taper=False)
    for i in range(12): r = R(23 + i); w.dot(r.uniform(580, 980), r.uniform(700, 880), r.uniform(1.5, 3), (200, 180, 120))   # far city lights
    w.fill([(60, 760), (840, 760), (840, 1960), (60, 1960)], WOOD, smooth=False)                          # headboard
    w.fill([(120, 860), (780, 860), (820, 1180), (80, 1180)], SHEET)
    w.light([(560, 260), (1000, 260), (1000, 900), (560, 900)], k=(1.1, 1.15, 1.4), blur=40)
    pcs['back'] = (w, dict(cut=False))
    p = Layer(24); haru_head(p, 440, 560); pcs['body'] = (p, dict(rim_rgb=(90, 84, 80)))
    for e in ('wide', 'tears', 'shut', 'woke'):
        f = Layer(25 + len(pcs)); haru_face(f, 440, 560, e); pcs['f_' + e] = (f, dict(cut=False, wash=0.03, pool=0))
    b = Layer(32)
    b.fill([(-20, 1960), (-20, 1360), (200, 1300), (680, 1300), (1100, 1360), (1100, 1960)], BLANKET)
    for i in range(5): b.stroke([(120 + i * 200, 1320), (60 + i * 240, 1960)], 3, (46, 52, 74))
    for hx in (320, 560): b.oval(hx, 1310, 46, 32, SKIN)
    b.vgrad(1300, 1960, (1.0, 1.0, 1.0), (0.6, 0.6, 0.65))
    pcs['blanket'] = (b, dict(rim_rgb=(80, 84, 100)))
    g = Layer(33)                                                    # the window close up (n9): glass, frame
    g.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (40, 36, 36), smooth=False)
    g.fill([(80, 120), (1000, 120), (1000, 1800), (80, 1800)], (10, 12, 22), smooth=False)
    g.light(oval=(540, 900, 300, 500), k=(1.3, 1.3, 1.6), blur=120)
    pcs['x_glass'] = (g, dict(cut=False))
    hd = Layer(34)                                                   # its hand on the glass: long, thin fingers
    hd.capsule((560, 1960), (540, 1100), 46, 40, PALE)
    hd.oval(540, 1050, 90, 110, PALE)
    for j, a in enumerate((-0.42, -0.14, 0.14, 0.42)):
        hd.capsule((540 + 70 * math.sin(a), 960), (540 + 360 * math.sin(a), 960 - 520 * math.cos(a) * (0.85 + 0.15 * (j in (1, 2)))), 18, 12, PALE)
    hd.capsule((630, 1080), (800, 960), 18, 14, PALE)
    hd.shade([(560, 900), (700, 900), (680, 1960), (580, 1960)], (0.75, 0.75, 0.82), 30)
    pcs['x_hand'] = (hd, dict(rim_rgb=(240, 236, 230)))
    return cv, pcs


# ---------------------------------------------------------------- 3. out of the window: the city, the hills
@piece_set
def view():
    cv = background((8, 10, 24), (16, 18, 30), 41)
    pcs = {}
    v = Layer(42)
    v.fill([(-20, 820), (200, 760), (460, 800), (700, 740), (1100, 790), (1100, 1000), (-20, 1000)], (20, 22, 34))   # the far hills
    v.fill([(-20, 1000), (1100, 1000), (1100, 1960), (-20, 1960)], (12, 12, 20), smooth=False)
    for i in range(70):                                                # the city
        r = R(43 + i); x = r.uniform(-20, 1100); w = r.uniform(30, 90); h = r.uniform(60, 400)
        v.fill([(x, 1960), (x, 1960 - h - 500), (x + w, 1960 - h - 500), (x + w, 1960)], (14 + i % 6, 14 + i % 6, 22 + i % 6), smooth=False)
        for j in range(4): v.dot(x + r.uniform(6, w - 6), 1960 - r.uniform(500, 500 + h), 2.5, (220, 196, 120))
    pcs['city'] = (v, dict(cut=False))
    f = Layer(44); thin_thing(f, 540, 1500, 900, run=1.0); pcs['runner'] = (f, dict(rim=1.2, shadow=None, rim_rgb=(230, 226, 220)))
    return cv, pcs


# ---------------------------------------------------------------- 4. the news: the map on the TV
@piece_set
def news():
    cv = background((8, 8, 12), (12, 12, 16), 61)
    pcs = {}
    t = Layer(62)                                                     # the TV
    t.fill([(40, 520), (1040, 520), (1040, 1260), (40, 1260)], (14, 14, 16), smooth=False)
    t.fill([(80, 560), (1000, 560), (1000, 1220), (80, 1220)], (40, 70, 60), smooth=False)               # land on the map
    t.fill([(80, 560), (380, 560), (300, 760), (340, 980), (240, 1220), (80, 1220)], (36, 60, 110))    # the sea
    for i in range(30): r = R(63 + i); x0 = r.uniform(400, 980); y0 = r.uniform(580, 1200); t.stroke([(x0, y0), (x0 + r.uniform(-60, 60), y0 + r.uniform(-60, 60))], 2, (70, 100, 86))
    t.fill([(80, 1140), (1000, 1140), (1000, 1220), (80, 1220)], (160, 20, 24), smooth=False)            # BREAKING bar (text in anim)
    t.oval(330, 1000, 14, 14, (230, 220, 120)); t.oval(860, 640, 22, 22, (230, 220, 120))               # the beach, her city
    pcs['tv'] = (t, dict(rim_rgb=(40, 40, 46)))
    ln = Layer(64)                                                    # the straight line of wreckage, beach to city
    ln.stroke([(330, 1000), (860, 640)], 12, (230, 40, 40), smooth=False, taper=False)
    for k in range(9): x = 330 + (860 - 330) * (k + 0.5) / 9; y = 1000 + (640 - 1000) * (k + 0.5) / 9; ln.stroke([(x - 14, y - 14), (x + 14, y + 14)], 5, (255, 200, 200), taper=False); ln.stroke([(x - 14, y + 14), (x + 14, y - 14)], 5, (255, 200, 200), taper=False)
    pcs['line'] = (ln, dict(cut=False, wash=0.0, pool=0))
    return cv, pcs


# ---------------------------------------------------------------- 5. its face (n3 flash, the end)
@piece_set
def face():
    cv = background((6, 6, 8), (10, 10, 12), 81)
    pcs = {}
    h = Layer(82); its_face(h, 540, 860, 2.2); pcs['head'] = (h, dict(rim_rgb=(240, 236, 230)))
    j = Layer(83); its_face(j, 540, 860, 2.2, jaw=True); pcs['jaw'] = (j, dict(rim_rgb=(240, 236, 230)))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
