"""Cut-out pieces for "The Snow Woman", painted with the Mujina paper painter (../../mujina/art/paper.py) and saved as
2x RGBA sprites for anim.py.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Pieces are drawn in frame coordinates (1080 x 1920) at their rest pose; anim.py moves, turns and swaps them."""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art'))
from paper import Layer, sprite, background, glow, R, INK, W, H, SS
from sets import haru_face_pieces, mirror                     # Haru's moonlit face from Mujina

ROOT = os.path.join(HERE, 'out', 'sprites')
HAIR = (14, 13, 18); SNOW = (206, 212, 228); PALE = (222, 228, 236); YEL = (200, 154, 40)
RIM = (110, 116, 140); COOL = (0.6, 0.64, 0.8); ICE = (180, 200, 230)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).convert('RGBA')
    for k, (lay, kw) in pieces.items():
        im, off = sprite(lay, **kw); im.save(os.path.join(d, k + '.png')); meta[k] = off
        if not k.endswith('_alt'): sheet.alpha_composite(im, off)
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def flakes(lay, seed, n, box, r0=2.0, r1=5.0, rgb=SNOW):
    x0, y0, x1, y1 = box; r = R(seed)
    for _ in range(n): lay.dot(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(r0, r1), rgb)


def long_hair_back(lay, cx, top, bot, half, sheen=(50, 56, 84)):
    """long straight black hair hanging behind a face: the snow woman's and Mio's (the same on purpose)"""
    lay.oval(cx, top + 150, half * 0.98, 170, HAIR)                   # a round crown, not a square cap
    lay.fill([(cx - half * 0.98, top + 170), (cx + half * 0.98, top + 170),
              (cx + half * 1.08, bot), (cx - half * 1.08, bot)], HAIR, smooth=False)
    for i in range(12):
        x = cx - half + i * half / 5.5
        lay.stroke([(x, top + 80), (x + (x - cx) * 0.04, (top + bot) / 2), (x + (x - cx) * 0.08, bot - 10)], 1.8, sheen)


def pale_face(lay, cx, cy, rx, ry, rgb=PALE):
    F = [(cx, cy - ry), (cx + rx * 0.8, cy - ry * 0.85), (cx + rx, cy - ry * 0.3), (cx + rx * 0.96, cy + ry * 0.25),
         (cx + rx * 0.7, cy + ry * 0.75), (cx, cy + ry), (cx - rx * 0.7, cy + ry * 0.75), (cx - rx * 0.96, cy + ry * 0.25),
         (cx - rx, cy - ry * 0.3), (cx - rx * 0.8, cy - ry * 0.85)]
    lay.fill(F, rgb); return F


# ---------------------------------------------------------------- 1. the bedroom (frame 0, n10)
@piece_set
def bed():
    """Haru awake in bed, snow falling inside, the woman sitting at the foot of the bed"""
    cv = background((8, 10, 22), (18, 20, 36), 101)
    glow(cv, 290, 520, 360, (150, 170, 230), 0.4)
    pcs = {}
    w = Layer(102)                                                   # the window: moon and snow outside
    w.fill([(110, 250), (470, 250), (470, 930), (110, 930)], (40, 50, 86), smooth=False)
    w.vgrad(250, 930, (1.5, 1.5, 1.5), (0.8, 0.8, 0.9))
    flakes(w, 103, 140, (114, 254, 466, 926), 1.6, 4.0)
    for x in (110, 290, 470): w.stroke([(x, 244), (x, 936)], 14, (20, 20, 30), taper=False)
    for y in (250, 590, 930): w.stroke([(104, y), (476, y)], 14, (20, 20, 30), taper=False)
    pcs['window'] = (w, dict(rim_rgb=RIM))
    c = Layer(104)                                                   # the curtain, pulled aside
    c.fill([(468, 190), (560, 190), (590, 400), (640, 800), (690, 1110), (600, 1130), (540, 1110), (490, 1120), (500, 700), (476, 400)],
           (58, 56, 82), smooth=False)
    for k in range(5): c.stroke([(484 + k * 18, 196), (500 + k * 24, 600), (510 + k * 38, 1116)], 3, (30, 28, 44))
    for k in range(4): c.stroke([(494 + k * 18, 210), (512 + k * 24, 620), (530 + k * 38, 1110)], 2, (92, 90, 124))
    c.stroke([(460, 190), (620, 190)], 8, (24, 22, 30), taper=False)
    c.vgrad(200, 1130, (1.3, 1.3, 1.4), (0.6, 0.6, 0.7))
    pcs['curtain'] = (c, dict(rim_rgb=RIM))
    f = Layer(105)                                                   # the footboard, far right
    f.fill([(760, 1040), (1100, 960), (1100, 1080), (770, 1150)], (40, 30, 30), smooth=False)
    f.stroke([(760, 1040), (1100, 960)], 6, (70, 56, 52), taper=False)
    pcs['footboard'] = (f, dict(rim_rgb=RIM))
    ws = Layer(106)                                                  # the woman, sitting on the end of the bed, facing Haru
    long_hair_back(ws, 840, 620, 1210, 96)
    ws.fill([(700, 1240), (730, 960), (790, 880), (900, 880), (960, 960), (990, 1240), (900, 1280), (780, 1280)], (214, 220, 232))
    ws.fill([(800, 880), (846, 1000), (890, 880)], (150, 160, 190), smooth=False)
    for p in ([(760, 980), (740, 1240)], [(930, 980), (960, 1240)], [(846, 1000), (846, 1270)]): ws.stroke(p, 2, (150, 156, 176))
    ws.shade([(880, 900), (990, 1240), (900, 1280), (870, 1000)], COOL, 30)
    ws.fill([(814, 840), (870, 840), (866, 900), (818, 900)], PALE, smooth=False)
    pale_face(ws, 836, 770, 58, 82)
    ws.shade(oval=(870, 780, 34, 80), k=(0.7, 0.72, 0.86), blur=16)
    ws.fill([(770, 700), (840, 670), (906, 700), (900, 760), (860, 720), (800, 730), (776, 780)], HAIR)    # her fringe, hair over one eye
    ws.dot(812, 790, 7, (8, 8, 14)); ws.dot(848, 790, 6, (8, 8, 14))
    ws.stroke([(812, 840), (836, 842), (852, 838)], 2.2, (130, 140, 170))
    ws.capsule((760, 1000), (800, 1180), 34, 28, (214, 220, 232)); ws.oval(806, 1190, 24, 18, PALE)
    pcs['woman'] = (ws, dict(rim_rgb=(150, 156, 180)))
    b = Layer(107)                                                   # the duvet over Haru, rising to the far end
    b.fill([(-20, 1960), (-20, 1390), (260, 1330), (600, 1220), (1100, 1080), (1100, 1960)], (58, 64, 92))
    for p in ([(120, 1500), (420, 1400), (760, 1300)], [(200, 1700), (600, 1520), (1000, 1360)], [(400, 1900), (800, 1700), (1100, 1560)]):
        b.stroke(p, 2.6, (36, 40, 62))
    b.vgrad(1080, 1960, (1.3, 1.3, 1.4), (0.55, 0.55, 0.65))
    b.hatch([(-20, 1600), (1100, 1300), (1100, 1960), (-20, 1960)], angle=-0.35, gap=10, strength=0.16, blur=10)
    pcs['duvet'] = (b, dict(rim_rgb=RIM))
    p = Layer(108); p.fill([(10, 1360), (220, 1290), (470, 1300), (520, 1420), (300, 1520), (40, 1520)], (150, 156, 180))
    p.vgrad(1290, 1520, (1.2, 1.2, 1.25), (0.7, 0.7, 0.8))
    pcs['pillow'] = (p, dict(rim_rgb=RIM))
    h = Layer(109)                                                   # Haru's head on the pillow, eyes open, looking down the bed
    h.fill([(90, 1300), (200, 1250), (330, 1260), (420, 1330), (400, 1420), (300, 1460), (140, 1450)], HAIR)
    pale_face(h, 260, 1380, 84, 96, (204, 182, 170))
    h.fill([(180, 1300), (260, 1278), (340, 1300), (330, 1336), (260, 1320), (190, 1340)], HAIR)
    h.vgrad(1280, 1480, (0.9, 0.9, 1.0), (0.6, 0.58, 0.68))
    for ex in (226, 296):
        h.oval(ex, 1384, 20, 13, (230, 226, 222)); h.dot(ex + 6, 1384, 7, (18, 14, 14)); h.dot(ex + 3, 1381, 2, (250, 250, 250))
        h.stroke([(ex - 22, 1380), (ex, 1368), (ex + 22, 1378)], 4)
    h.stroke([(244, 1438), (262, 1442), (280, 1438)], 2, (120, 80, 76))
    pcs['haru'] = (h, dict(rim_rgb=RIM))
    e = Layer(110); e.fill([(-20, 1960), (-20, 1470), (120, 1430), (480, 1400), (700, 1500), (1100, 1540), (1100, 1960)], (50, 56, 84))
    e.stroke([(-20, 1470), (120, 1430), (480, 1400), (700, 1500), (1100, 1540)], 3, (90, 96, 130))
    e.vgrad(1400, 1960, (1.0, 1.0, 1.1), (0.45, 0.45, 0.55))
    pcs['duvet_top'] = (e, dict(rim_rgb=RIM))
    return cv, pcs


# ---------------------------------------------------------------- 2. the blizzard (n2)
@piece_set
def storm():
    cv = background((14, 18, 32), (52, 58, 82), 201)
    glow(cv, 700, 300, 500, (150, 160, 200), 0.3)
    pcs = {}
    m = Layer(202)
    m.fill([(-20, 1100), (160, 700), (300, 860), (520, 520), (700, 800), (860, 640), (1100, 900), (1100, 1200), (-20, 1200)], (34, 40, 64))
    m.fill([(120, 760), (160, 700), (210, 760), (180, 790)], (120, 128, 160)); m.fill([(470, 590), (520, 520), (580, 600), (520, 640)], (120, 128, 160))
    m.fill([(820, 700), (860, 640), (910, 700), (870, 730)], (120, 128, 160))
    m.vgrad(500, 1200, (1.0, 1.0, 1.1), (0.6, 0.6, 0.7))
    pcs['ridge'] = (m, dict(rim_rgb=(70, 76, 104), shadow=(3, 5)))
    s = Layer(203)
    s.fill([(-20, 1960), (-20, 1300), (300, 1240), (700, 1290), (1100, 1220), (1100, 1960)], (120, 128, 156))
    for i in range(24):
        r = R(210 + i); y = r.uniform(1320, 1900); x = r.uniform(-20, 1000); s.stroke([(x, y), (x + r.uniform(60, 200), y - 10)], 2, (96, 104, 134))
    s.vgrad(1220, 1960, (1.15, 1.15, 1.2), (0.6, 0.6, 0.7))
    pcs['slope'] = (s, dict(rim_rgb=(150, 156, 180)))
    for pose in (1, 2):
        d = Layer(204 + pose * 10)                                   # Dad, bent into the wind, a pack, a woollen hat
        lg = 18 if pose == 1 else -18
        d.capsule((520, 1280), (500 + lg, 1500), 26, 22, (24, 24, 32)); d.capsule((580, 1280), (600 - lg, 1500), 26, 22, (24, 24, 32))
        d.fill([(470, 1300), (480, 1040), (540, 960), (640, 980), (660, 1080), (630, 1300)], (44, 40, 46))
        d.fill([(590, 1000), (690, 1020), (700, 1200), (620, 1230)], (70, 52, 40))                 # the pack
        d.oval(520, 930, 50, 56, (180, 150, 136)); d.fill([(470, 920), (490, 870), (550, 860), (580, 900), (560, 920)], (120, 30, 34))
        d.fill([(476, 950), (560, 950), (556, 1000), (490, 1000)], (40, 30, 26))                    # beard
        d.capsule((490, 1060), (430, 1240), 24, 20, (44, 40, 46))
        d.vgrad(860, 1500, (0.9, 0.9, 1.0), (0.55, 0.55, 0.65))
        pcs['dad%d' % pose] = (d, dict(rim_rgb=RIM))
        k = Layer(205 + pose * 10)                                   # Haru at twelve, yellow coat, holding his hand
        k.capsule((396, 1360), (388 - lg * 0.6, 1500), 16, 14, (30, 30, 40)); k.capsule((436, 1360), (444 + lg * 0.6, 1500), 16, 14, (30, 30, 40))
        k.fill([(370, 1370), (376, 1210), (410, 1170), (450, 1180), (466, 1370)], YEL)
        k.oval(414, 1140, 38, 42, HAIR); k.fill([(380, 1150), (450, 1150), (460, 1300), (372, 1300)], HAIR)
        k.capsule((450, 1220), (430, 1250), 14, 12, YEL)
        k.vgrad(1100, 1500, (0.9, 0.9, 1.0), (0.55, 0.55, 0.65))
        pcs['kid%d' % pose] = (k, dict(rim_rgb=RIM))
    return cv, pcs


# ---------------------------------------------------------------- 3. the hut (n3, n4)
@piece_set
def hut():
    cv = background((10, 8, 10), (24, 18, 18), 301)
    pcs = {}
    w = Layer(302)
    w.fill([(-20, -20), (1100, -20), (1100, 1260), (-20, 1260)], (36, 28, 26), smooth=False)
    for i in range(16): w.stroke([(i * 72, -20), (i * 72 + 4, 1260)], 3, (20, 16, 16), taper=False)
    w.fill([(700, 360), (940, 360), (940, 620), (700, 620)], (40, 50, 80), smooth=False)          # a small window, snow outside
    flakes(w, 303, 40, (704, 364, 936, 616), 1.5, 3.5)
    w.stroke([(820, 360), (820, 620)], 8, (20, 16, 16), taper=False)
    w.vgrad(-20, 1260, (0.6, 0.6, 0.7), (1.0, 0.9, 0.85))
    pcs['walls'] = (w, dict(cut=False))
    fl = Layer(304); fl.fill([(-20, 1250), (1100, 1250), (1100, 1960), (-20, 1960)], (44, 32, 26), smooth=False)
    for i in range(9): fl.stroke([(-20, 1290 + i * 80), (1100, 1300 + i * 84)], 2.4, (26, 20, 18), taper=False)
    fl.vgrad(1250, 1960, (0.8, 0.7, 0.7), (0.5, 0.45, 0.45))
    pcs['floor'] = (fl, dict(cut=False))
    fi = Layer(305)                                                   # the hearth, almost out
    fi.fill([(380, 1560), (700, 1560), (730, 1640), (350, 1640)], (60, 56, 56), smooth=False)
    for k in range(7):
        r = R(306 + k); x = 420 + k * 40; fi.oval(x, 1560 + r.uniform(-8, 8), 24, 12, (90, 30 + k * 6, 20))
    for k in range(3): fi.stroke([(460 + k * 70, 1580), (520 + k * 50, 1500)], 10, (30, 20, 18))
    pcs['hearth'] = (fi, dict(rim_rgb=(110, 70, 50)))
    d = Layer(307)                                                    # Dad asleep on his back under a blanket, head to the left
    d.fill([(160, 1330), (300, 1250), (660, 1240), (740, 1300), (700, 1420), (300, 1440), (170, 1420)], (80, 40, 36))
    for x in (360, 480, 600): d.stroke([(x, 1250), (x - 20, 1430)], 2.4, (54, 26, 24))
    d.oval(140, 1310, 62, 50, (176, 146, 132)); d.fill([(100, 1290), (150, 1258), (190, 1280), (176, 1300)], (120, 30, 34))
    d.fill([(150, 1330), (200, 1318), (204, 1360), (150, 1360)], (40, 30, 26))
    d.stroke([(110, 1308), (130, 1312)], 2.2)
    d.vgrad(1240, 1440, (1.0, 0.9, 0.85), (0.6, 0.5, 0.5))
    pcs['dad'] = (d, dict(rim_rgb=(100, 70, 60)))
    k = Layer(308)                                                    # Haru at twelve, sitting up against the wall, knees hugged, eyes open
    k.fill([(760, 1420), (770, 1200), (820, 1140), (900, 1140), (940, 1200), (950, 1420)], YEL)
    k.fill([(780, 1260), (900, 1240), (930, 1330), (800, 1350)], (170, 130, 34))
    k.oval(850, 1090, 54, 60, HAIR)
    pale_face(k, 846, 1104, 40, 46, (200, 170, 156))
    k.fill([(806, 1070), (850, 1056), (890, 1070), (886, 1086), (810, 1086)], HAIR)
    for ex in (830, 862): k.oval(ex, 1104, 9, 7, (230, 226, 222)); k.dot(ex, 1104, 4, (16, 12, 12))
    k.vgrad(1040, 1420, (1.0, 0.9, 0.85), (0.55, 0.5, 0.5))
    pcs['kid'] = (k, dict(rim_rgb=(100, 70, 60)))
    wl = Layer(309)                                                   # the woman kneeling at his head, bent over his face
    wl.fill([(260, 1320), (300, 1180), (330, 1060), (380, 960), (470, 930), (560, 980), (600, 1100), (620, 1320)], (212, 218, 232))
    for p in ([(380, 1000), (360, 1310)], [(480, 960), (500, 1310)], [(560, 1020), (590, 1310)]): wl.stroke(p, 2.2, (150, 156, 178))
    wl.shade([(500, 940), (560, 980), (600, 1100), (620, 1320), (520, 1320)], COOL, 30)
    wl.capsule((400, 1000), (250, 1200), 34, 28, (212, 218, 232)); wl.oval(240, 1214, 22, 16, PALE)          # her arm reaching past him
    wl.fill([(260, 860), (330, 830), (400, 880), (390, 1000), (330, 1080), (270, 1060)], HAIR)                # her head bowed
    wl.fill([(250, 900), (300, 900), (290, 1080), (230, 1250), (200, 1240), (230, 1060)], HAIR)              # hair falling onto him
    for i in range(6): wl.stroke([(260 + i * 22, 860), (250 + i * 12, 1000), (214 + i * 10, 1240)], 1.6, (50, 56, 84))
    wl.fill([(296, 960), (330, 950), (350, 1000), (330, 1050), (300, 1040)], PALE)                            # a sliver of pale face
    wl.dot(318, 996, 4, (8, 8, 14))
    pcs['woman'] = (wl, dict(rim_rgb=(150, 156, 180)))
    dr = Layer(310)                                                   # the door, blown open a crack, snow on the boards
    dr.fill([(980, 700), (1100, 680), (1100, 1260), (990, 1260)], (26, 20, 20), smooth=False)
    dr.fill([(960, 700), (990, 700), (990, 1260), (960, 1260)], (60, 70, 100), smooth=False)
    flakes(dr, 311, 30, (860, 1180, 1080, 1300), 2, 5)
    pcs['door'] = (dr, dict(rim_rgb=(80, 70, 70)))
    return cv, pcs


# ---------------------------------------------------------------- 4. the frost (n4)
@piece_set
def frost():
    """Dad's face from above, asleep; the woman's hair hanging into frame; frost that anim.py reveals in steps"""
    cv = background((12, 10, 12), (30, 22, 20), 401)
    pcs = {}
    bl = Layer(402); bl.fill([(-20, 1500), (300, 1440), (800, 1460), (1100, 1420), (1100, 1960), (-20, 1960)], (80, 40, 36))
    bl.vgrad(1420, 1960, (1.0, 0.9, 0.9), (0.5, 0.45, 0.45)); pcs['blanket'] = (bl, dict(rim_rgb=(100, 70, 60)))
    f = Layer(403)
    f.fill([(250, 700), (420, 560), (680, 560), (840, 700), (860, 960), (800, 1240), (700, 1420), (540, 1480), (380, 1420),
            (280, 1240), (230, 960)], (176, 146, 132))
    f.fill([(220, 760), (330, 520), (540, 460), (760, 520), (870, 760), (760, 700), (540, 660), (320, 700)], (120, 30, 34))   # wool hat
    for i in range(8): f.stroke([(300 + i * 60, 560), (310 + i * 58, 720)], 2, (90, 20, 24))
    f.fill([(330, 1140), (420, 1110), (540, 1150), (660, 1110), (750, 1140), (760, 1300), (680, 1420), (540, 1470), (400, 1420), (320, 1300)], (46, 34, 28))
    for i in range(16): r = R(404 + i); x = 350 + i * 25; f.stroke([(x, 1160 + r.uniform(0, 30)), (x + r.uniform(-8, 8), 1420)], 1.4, (30, 22, 18))
    for s in (-1, 1):
        cx = 540 + s * 120
        f.stroke([(cx - 60, 900), (cx - 20, 922), (cx + 20, 924), (cx + 60, 904)], 4.5)                          # eyes shut
        f.stroke([(cx - 64, 840), (cx, 826), (cx + 60, 838)], 6, (60, 40, 32))
    f.stroke([(540, 900), (556, 1020), (530, 1060)], 3, (120, 90, 80)); f.oval(540, 1040, 50, 30, (166, 136, 122))
    f.stroke([(470, 1170), (540, 1180), (610, 1170)], 3, (80, 50, 44))
    f.shade([(700, 600), (840, 700), (860, 960), (800, 1240), (720, 1300), (760, 960)], (0.6, 0.55, 0.6), 40)
    f.light(oval=(400, 900, 120, 220), k=(1.12, 1.08, 1.05), blur=50)
    pcs['face'] = (f, dict(rim_rgb=(100, 70, 60)))
    fr = Layer(405)                                                   # rime: white crystals over the face (anim reveals bands)
    r = R(406)
    for i in range(260):
        x = r.uniform(240, 860); y = r.uniform(560, 1460)
        if ((x - 545) / 320) ** 2 + ((y - 1010) / 470) ** 2 > 1: continue
        L = r.uniform(10, 34); a = r.uniform(0, math.pi)
        for k in range(3):
            aa = a + k * math.pi / 3; fr.stroke([(x - math.cos(aa) * L, y - math.sin(aa) * L), (x + math.cos(aa) * L, y + math.sin(aa) * L)], r.uniform(1.4, 2.6), ICE)
    for i in range(900):                                              # a fine white bloom between the crystals
        x = r.uniform(240, 860); y = r.uniform(560, 1460)
        if ((x - 545) / 320) ** 2 + ((y - 1010) / 470) ** 2 > 1: continue
        fr.dot(x, y, r.uniform(1.0, 2.6), (214, 226, 244))
    pcs['frost'] = (fr, dict(cut=False, wash=0.08, pool=0))
    hc = Layer(407)                                                   # her hair, hanging down from the top of frame
    hc.fill([(600, -20), (1100, -20), (1100, 300), (980, 820), (860, 900), (760, 720), (640, 400)], HAIR)
    for i in range(14): hc.stroke([(620 + i * 34, -20), (660 + i * 30, 400), (760 + i * 20, 860)], 1.8, (50, 56, 84))
    pcs['hair'] = (hc, dict(rim_rgb=(80, 86, 110)))
    return cv, pcs


# ---------------------------------------------------------------- 5. the woman / Mio, close (n5, w1, n9, m1)
@piece_set
def woman():
    cv = background((8, 10, 22), (24, 28, 48), 501)
    glow(cv, 760, 300, 520, (150, 170, 230), 0.35)
    pcs = {}
    ws = Layer(502)
    for i in range(36):
        r = R(510 + i); x0 = r.uniform(-60, 1120); y0 = r.uniform(-200, 1900)
        ws.stroke([(x0, y0), (x0 - 120, y0 + 260)], r.uniform(1.5, 3.5), (54, 62, 96))
    pcs['wisps'] = (ws, dict(cut=False, wash=0, pool=0))
    hb = Layer(503); long_hair_back(hb, 540, 380, 1700, 270); pcs['hair_back'] = (hb, dict(rim_rgb=RIM))
    k = Layer(504)                                                    # the white kimono
    k.fill([(40, 1960), (80, 1500), (250, 1300), (430, 1220), (650, 1220), (830, 1300), (1000, 1500), (1040, 1960)], (214, 220, 234))
    k.fill([(450, 1216), (540, 1440), (630, 1216), (600, 1216), (540, 1370), (480, 1216)], (150, 160, 196), smooth=False)
    for p in ([(250, 1320), (230, 1960)], [(830, 1320), (860, 1960)], [(430, 1230), (540, 1520)], [(650, 1230), (560, 1480)]):
        k.stroke(p, 2.2, (140, 148, 172))
    k.shade([(600, 1230), (830, 1300), (1000, 1500), (1040, 1960), (700, 1960)], COOL, 60)
    pcs['kimono'] = (k, dict(rim_rgb=(150, 156, 180)))
    sw = Layer(505)                                                   # Mio's jumper: charcoal knit, a round neck
    sw.fill([(40, 1960), (80, 1500), (250, 1310), (440, 1250), (640, 1250), (830, 1310), (1000, 1500), (1040, 1960)], (52, 52, 60))
    sw.fill([(430, 1250), (540, 1290), (650, 1250), (640, 1290), (540, 1330), (440, 1290)], (40, 40, 48))
    for i in range(22): sw.stroke([(80 + i * 44, 1500 - abs(i - 11) * 10), (70 + i * 44, 1960)], 1.6, (40, 40, 48))
    sw.shade([(600, 1260), (830, 1310), (1000, 1500), (1040, 1960), (700, 1960)], COOL, 60)
    pcs['jumper'] = (sw, dict(rim_rgb=(90, 92, 110)))
    n = Layer(506); n.fill([(480, 1080), (600, 1080), (614, 1270), (466, 1270)], (206, 212, 224), smooth=False)
    n.shade(oval=(540, 1110, 110, 70), k=(0.55, 0.56, 0.7), blur=26); pcs['neck'] = (n, dict(rim_rgb=RIM))
    fc = Layer(507); pale_face(fc, 540, 880, 160, 230)
    fc.shade([(600, 660), (700, 760), (700, 960), (660, 1060), (560, 1110), (620, 900)], (0.6, 0.62, 0.78), 46)
    fc.light(oval=(450, 860, 80, 180), k=(1.08, 1.08, 1.12), blur=40)
    fc.hatch([(630, 720), (700, 800), (700, 960), (650, 1060), (630, 900)], angle=-1.0, gap=6, strength=0.24)
    pcs['face'] = (fc, dict(rim_rgb=(170, 176, 196)))
    for kind in ('snow', 'mio'):
        e = Layer(508 + (kind == 'mio'))
        snow = kind == 'snow'
        for s in (-1, 1):
            cx = 540 + s * 74
            eye = [(cx - 46, 880), (cx - 20, 860), (cx + 18, 858), (cx + 46, 874), (cx + 20, 894), (cx - 20, 896)]
            e.fill(eye, (12, 12, 20) if snow else (232, 228, 224))
            if not snow: e.oval(cx - s * 4, 877, 15, 15, (70, 46, 34)); e.oval(cx - s * 4, 877, 7, 7, (10, 8, 8)); e.dot(cx - s * 4 - 4, 872, 3, (250, 246, 240))
            else: e.dot(cx - s * 4, 876, 3, (150, 170, 220))
            e.stroke([(cx - 50, 882), (cx - 20, 858), (cx + 20, 854), (cx + 50, 872)][::s], 5.5)
            e.stroke([(cx - 50, 818), (cx, 806), (cx + 48, 816)][::s], 4 if snow else 6, (40, 40, 56) if snow else (24, 18, 18))
        e.stroke([(546, 900), (552, 960), (538, 986)], 1.8, (150, 156, 176) if snow else (160, 120, 110))
        lip = (120, 132, 170) if snow else (170, 96, 96)
        e.fill([(500, 1036), (540, 1030), (580, 1036), (540, 1050)], lip)
        e.stroke([(494, 1036), (540, 1032), (586, 1036)], 2.2, tuple(int(c * 0.7) for c in lip))
        pcs['eyes_' + kind] = (e, dict(cut=False, wash=0.04, pool=0))
    hf = Layer(510)                                                   # her fringe and side locks (both of them)
    hf.fill([(372, 700), (400, 620), (540, 590), (680, 620), (708, 700), (690, 760), (620, 720), (540, 744), (460, 720), (390, 770)], HAIR)
    hf.fill([(372, 700), (396, 740), (390, 1000), (360, 1240), (330, 1000)], HAIR); hf.fill(mirror([(372, 700), (396, 740), (390, 1000), (360, 1240), (330, 1000)]), HAIR)
    for i in range(8): hf.stroke([(400 + i * 40, 610), (410 + i * 38, 740)], 1.6, (50, 56, 84))
    pcs['hair_front'] = (hf, dict(rim_rgb=RIM))
    fr = Layer(511); r = R(512)                                       # frost creeping in from the edges of the frame
    for i in range(420):
        side = i % 4; t = r.uniform(0, 1); d = r.uniform(0, 1) ** 2 * 260
        x, y = [(d, t * 1920), (1080 - d, t * 1920), (t * 1080, d), (t * 1080, 1920 - d)][side]
        L = r.uniform(8, 30); a = r.uniform(0, math.pi)
        for k in range(3):
            aa = a + k * math.pi / 3; fr.stroke([(x - math.cos(aa) * L, y - math.sin(aa) * L), (x + math.cos(aa) * L, y + math.sin(aa) * L)], r.uniform(1.4, 2.8), ICE)
    pcs['frost'] = (fr, dict(cut=False, wash=0.06, pool=0))
    return cv, pcs


# ---------------------------------------------------------------- 6. the flat (n7, n8)
@piece_set
def flat():
    cv = background((12, 10, 16), (28, 22, 28), 601)
    pcs = {}
    wn = Layer(602)                                                   # the sash window, open, snow outside
    wn.fill([(620, 260), (1000, 260), (1000, 1180), (620, 1180)], (30, 40, 72), smooth=False)
    wn.vgrad(260, 1180, (1.4, 1.4, 1.5), (0.8, 0.8, 0.9))
    flakes(wn, 603, 120, (624, 264, 996, 1176), 1.5, 4)
    for i in range(30): r = R(604 + i); x = r.uniform(640, 980); wn.dot(x, r.uniform(280, 700), r.uniform(2, 5), (240, 200, 140))  # far windows
    wn.stroke([(610, 250), (1010, 250), (1010, 1190), (610, 1190), (610, 250)], 16, (190, 186, 178), taper=False, smooth=False)
    pcs['window'] = (wn, dict(rim_rgb=(120, 116, 110)))
    sa = Layer(605)                                                   # the upper sash (anim slides the lower one)
    sa.fill([(610, 250), (1010, 250), (1010, 720), (610, 720)], (0, 0, 0), smooth=False); sa.a.paste(0, (0, 0) + sa.a.size)
    sa.stroke([(610, 712), (1010, 712)], 16, (190, 186, 178), taper=False); sa.stroke([(810, 250), (810, 712)], 10, (190, 186, 178), taper=False)
    pcs['upper'] = (sa, dict(rim_rgb=(120, 116, 110)))
    lo = Layer(606)                                                   # the lower sash, pushed up (open)
    lo.stroke([(610, 280), (1010, 280)], 16, (190, 186, 178), taper=False); lo.stroke([(610, 740), (1010, 740)], 16, (190, 186, 178), taper=False)
    lo.stroke([(618, 280), (618, 740)], 12, (190, 186, 178), taper=False); lo.stroke([(1002, 280), (1002, 740)], 12, (190, 186, 178), taper=False)
    lo.stroke([(810, 280), (810, 740)], 10, (190, 186, 178), taper=False)
    pcs['lower'] = (lo, dict(rim_rgb=(120, 116, 110)))
    cu = Layer(607)                                                   # curtains, blown in
    C = [(540, 200), (650, 200), (670, 500), (740, 860), (790, 1160), (700, 1250), (620, 1230), (560, 1250), (550, 700)]
    for P_ in (C, mirror(C, 810)):
        cu.fill(P_, (96, 62, 60), smooth=False)
    for sgn in (1, -1):
        for k in range(5):
            pts = [(540 + k * 22, 206), (556 + k * 30, 640), (570 + k * 50, 1240)]
            cu.stroke(pts if sgn > 0 else mirror(pts, 810), 3, (60, 36, 36))
    cu.stroke([(520, 196), (1100, 196)], 10, (30, 24, 24), taper=False)
    cu.vgrad(200, 1250, (1.0, 0.9, 0.9), (0.55, 0.5, 0.55))
    pcs['curtains'] = (cu, dict(rim_rgb=(100, 80, 80)))
    mw = Layer(608)                                                   # Mio at the window, from behind
    long_hair_back(mw, 810, 760, 1260, 90)
    mw.fill([(690, 1600), (700, 1200), (740, 1080), (880, 1080), (920, 1200), (930, 1600)], (52, 52, 60))
    mw.oval(810, 820, 80, 90, HAIR)
    long_hair_back(mw, 810, 760, 1260, 90)
    mw.vgrad(760, 1600, (1.0, 1.0, 1.1), (0.5, 0.5, 0.6))
    pcs['mio_back'] = (mw, dict(rim_rgb=RIM))
    t = Layer(609)                                                    # the low table, the wine, a candle
    t.fill([(40, 1430), (1040, 1430), (1060, 1500), (20, 1500)], (60, 40, 30), smooth=False)
    t.fill([(80, 1500), (120, 1500), (120, 1700), (80, 1700)], (40, 26, 20), smooth=False); t.fill([(960, 1500), (1000, 1500), (1000, 1700), (960, 1700)], (40, 26, 20), smooth=False)
    t.fill([(470, 1200), (510, 1200), (520, 1300), (530, 1440), (450, 1440), (460, 1300)], (40, 50, 34))                  # the bottle
    for gx in (330, 700):
        t.fill([(gx - 30, 1320), (gx + 30, 1320), (gx + 20, 1370), (gx - 20, 1370)], (180, 186, 196)); t.fill([(gx - 24, 1340), (gx + 24, 1340), (gx + 16, 1368), (gx - 16, 1368)], (110, 20, 30))
        t.stroke([(gx, 1370), (gx, 1426)], 3, (180, 186, 196), taper=False); t.stroke([(gx - 20, 1428), (gx + 20, 1428)], 3, (180, 186, 196), taper=False)
    t.fill([(580, 1360), (610, 1360), (610, 1432), (580, 1432)], (220, 210, 190), smooth=False); t.stroke([(595, 1360), (596, 1344)], 2)
    t.vgrad(1200, 1700, (1.2, 1.05, 0.9), (0.6, 0.5, 0.45))
    pcs['table'] = (t, dict(rim_rgb=(110, 80, 60)))
    for who in ('haru', 'mio'):
        p = Layer(610 + (who == 'mio'))                               # sitting on the floor at the table, side-on, facing each other
        s = 1 if who == 'haru' else -1; cx = 250 if who == 'haru' else 830
        body = YEL if who == 'haru' else (52, 52, 60)
        p.fill([(cx - 110 * s, 1440), (cx - 100 * s, 1140), (cx - 40 * s, 1080), (cx + 60 * s, 1090), (cx + 90 * s, 1200), (cx + 80 * s, 1440)], body)
        p.oval(cx + 10 * s, 1000, 74, 84, HAIR)
        pale_face(p, cx + 40 * s, 1010, 46, 70, (206, 180, 166) if who == 'haru' else (214, 218, 228))
        p.fill([(cx - 60 * s, 940), (cx + 10 * s, 914), (cx + 76 * s, 950), (cx + 40 * s, 980), (cx - 50 * s, 1010)], HAIR)
        if who == 'mio': p.fill([(cx - 70 * s, 950), (cx - 20 * s, 960), (cx - 10 * s, 1300), (cx - 90 * s, 1320)], HAIR)
        else: p.fill([(cx - 70 * s, 950), (cx - 30 * s, 960), (cx - 40 * s, 1200), (cx - 90 * s, 1220)], HAIR)
        p.dot(cx + 62 * s, 1004, 5, (12, 10, 12))
        p.vgrad(900, 1440, (1.0, 0.95, 0.95), (0.6, 0.55, 0.6))
        pcs[who] = (p, dict(rim_rgb=(110, 90, 80)))
        a = Layer(612 + (who == 'mio'))                               # a forearm resting on the table / raised as she talks
        a.capsule((cx + 40 * s, 1200), (cx + 160 * s, 1350), 26, 22, body); a.oval(cx + 170 * s, 1360, 22, 18, (206, 180, 166) if who == 'haru' else (214, 218, 228))
        pcs[who + '_arm'] = (a, dict(rim_rgb=(110, 90, 80)))
    return cv, pcs


# ---------------------------------------------------------------- 7. the latch (n9)
@piece_set
def latch():
    cv = background((20, 26, 48), (40, 48, 80), 701)
    pcs = {}
    o = Layer(702); flakes(o, 703, 160, (-20, -20, 1100, 1940), 2, 6); pcs['snow'] = (o, dict(cut=False, wash=0, pool=0))
    fr = Layer(704)                                                   # the frame and sill, close
    fr.fill([(-20, 1300), (1100, 1300), (1100, 1960), (-20, 1960)], (200, 196, 188), smooth=False)
    fr.fill([(-20, 1270), (1100, 1270), (1100, 1320), (-20, 1320)], (170, 166, 158), smooth=False)
    fr.vgrad(1270, 1960, (0.9, 0.9, 0.95), (0.45, 0.45, 0.5))
    flakes(fr, 705, 50, (0, 1300, 1080, 1400), 3, 7, (230, 234, 240))
    pcs['sill'] = (fr, dict(rim_rgb=(120, 118, 112)))
    sa = Layer(706)                                                   # the lower sash; its rail comes down to the sill
    sa.fill([(-20, 1150), (1100, 1150), (1100, 1280), (-20, 1280)], (196, 192, 184), smooth=False)
    sa.fill([(400, -20), (460, -20), (460, 1160), (400, 1160)], (196, 192, 184), smooth=False)
    sa.fill([(600, 1100), (760, 1100), (770, 1160), (590, 1160)], (120, 110, 90), smooth=False)                    # the brass latch
    sa.oval(680, 1110, 30, 20, (150, 136, 100))
    sa.vgrad(1100, 1280, (1.0, 1.0, 1.0), (0.6, 0.6, 0.65))
    pcs['sash'] = (sa, dict(rim_rgb=(120, 118, 112)))
    h = Layer(707)                                                    # Mio's pale hand on the rail, the charcoal sleeve
    h.capsule((1200, 700), (900, 980), 110, 90, (52, 52, 60))
    h.fill([(820, 940), (930, 900), (980, 1000), (900, 1110), (800, 1120), (760, 1040)], (214, 220, 232))
    for k in range(4): x = 790 + k * 44; h.capsule((x, 1060), (x - 20, 1150), 20, 16, (214, 220, 232))
    h.shade([(900, 900), (980, 1000), (900, 1110)], COOL, 20)
    pcs['hand'] = (h, dict(rim_rgb=(150, 156, 180)))
    return cv, pcs


# ---------------------------------------------------------------- 8. Haru, ten years on (n6)
@piece_set
def haru_moon():
    cv = background((14, 16, 32), (30, 32, 52), 81)
    glow(cv, 700, 0, 600, (140, 150, 210), 0.45)
    return cv, haru_face_pieces('moon')


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
