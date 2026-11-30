"""Cut-out pieces for "Mujina", painted with paper.py and saved as 2x RGBA sprites for anim.py.
  python sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Every piece is drawn in frame coordinates (1080 x 1920) at its rest pose; anim.py moves, turns and swaps them."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from paper import Layer, sprite, background, glow, R, INK, W, H, SS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'sprites')
WHITE = (214, 212, 204); SKIN_G = (226, 222, 208); HAIR = (16, 14, 18); SKIN_H = (230, 190, 160); YEL = (200, 154, 40)
MOON_RIM = (140, 140, 140); COOL = (0.58, 0.6, 0.74); RED = (150, 30, 38); GOLD = (186, 152, 86)
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def mirror(P, cx=540): return [(2 * cx - x, y) for x, y in P]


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


# ---------------------------------------------------------------- shared figures
def crouch_back(seed, kind, P):
    """a figure crouched at the water's edge, seen from behind; kind 'girl' (wedding kimono) or 'haru' (hoodie).
    Returns pieces: body, head, elbow (arm raised to the face), arm_down, arm_out (reaching right), pins (girl only)."""
    out = {}; body_c = P['body']; rim = P['rim']
    b = Layer(seed)
    b.fill([(250, 1520), (262, 1390), (320, 1230), (396, 1118), (470, 1074), (610, 1074), (684, 1118), (760, 1230), (818, 1390),
            (830, 1520)], body_c)
    if kind == 'girl':
        b.fill([(492, 1074), (588, 1074), (580, 1110), (500, 1110)], P['skin'], smooth=False)          # the nape
        b.stroke([(470, 1086), (540, 1112), (610, 1086)], 5, RED, taper=False)
        for p in ([(400, 1140), (360, 1330), (330, 1510)], [(470, 1120), (450, 1330), (440, 1510)], [(610, 1120), (640, 1330), (650, 1510)],
                  [(690, 1150), (740, 1330), (770, 1510)], [(540, 1130), (546, 1510)]):
            b.stroke(p, 2.2, P['fold'])
        b.hatch([(300, 1300), (540, 1250), (780, 1300), (800, 1510), (280, 1510)], angle=0.3, gap=11, strength=0.1, blur=30)
    else:
        b.fill([(400, 1150), (470, 1090), (610, 1090), (680, 1150), (660, 1270), (540, 1300), (420, 1270)], P['hood'])  # the hood, down
        b.stroke([(420, 1260), (540, 1296), (660, 1260)], 3, P['fold'])
        for p in ([(330, 1330), (300, 1510)], [(750, 1330), (790, 1510)], [(300, 1450), (800, 1450)]): b.stroke(p, 2.6, P['fold'])
    b.shade([(600, 1080), (700, 1120), (790, 1250), (830, 1520), (620, 1520)], P['shade'], 50)
    b.vgrad(1060, 1520, (1.08, 1.08, 1.1), (0.72, 0.72, 0.8))
    out['body'] = (b, dict(rim_rgb=rim))
    h = Layer(seed + 1)
    h.oval(540, 930, 104, 118, HAIR)
    if kind == 'girl':
        h.oval(540, 806, 122, 70, HAIR); h.oval(448, 960, 58, 78, HAIR); h.oval(632, 960, 58, 78, HAIR)
        h.fill([(414, 860), (446, 826), (540, 812), (634, 826), (666, 860), (640, 884), (540, 870), (440, 884)], WHITE)  # the hood band
        h.stroke([(440, 850), (540, 834), (640, 850)], 1.6, P['fold'])
        for i in range(6): h.stroke([(470 + i * 14, 900), (480 + i * 12, 1000), (500 + i * 8, 1040)], 1.8, (58, 62, 90))
        for i in range(5): h.stroke([(450 + i * 20, 770), (540, 748 + i * 4), (630 - i * 20, 770)], 1.6, (58, 62, 90))
    else:
        h.fill([(436, 900), (644, 900), (680, 1120), (700, 1290), (600, 1320), (540, 1300), (480, 1320), (380, 1290), (400, 1120)], HAIR)
        for i in range(9): h.stroke([(460 + i * 15, 860), (450 + i * 17, 1100), (420 + i * 25, 1300)], 1.6, P['sheen'])
    out['head'] = (h, dict(rim_rgb=rim))
    if kind == 'girl':
        p = Layer(seed + 2)
        for a, c in (((480, 790), (360, 720)), ((600, 790), (724, 712))):
            p.stroke([a, c], 5, GOLD, taper=False); p.oval(c[0], c[1], 11, 11, (200, 166, 96))
        for j in range(4): p.stroke([(724, 722), (716 + j * 5, 790 + j * 8), (712 + j * 6, 850 + j * 10)], 1.6, (190, 160, 96))
        out['pins'] = (p, dict(rim_rgb=rim))
    sl = P['sleeve']
    e = Layer(seed + 3)                                              # the arm raised to her face: an elbow, the sleeve hanging
    e.fill([(650, 1100), (736, 1032), (800, 1050), (826, 1150), (816, 1340), (762, 1372), (718, 1250), (686, 1160)], sl)
    e.stroke([(760, 1070), (790, 1200), (786, 1340)], 2.0, P['fold']); e.shade([(780, 1060), (826, 1150), (816, 1340), (780, 1300)], P['shade'], 24)
    out['elbow'] = (e, dict(rim_rgb=rim))
    d = Layer(seed + 4)                                              # the same arm lowered to her side
    d.fill([(660, 1110), (730, 1120), (790, 1260), (800, 1420), (740, 1440), (700, 1300)], sl)
    d.stroke([(730, 1140), (770, 1300), (770, 1420)], 2.0, P['fold']); d.shade([(760, 1150), (800, 1420), (770, 1420)], P['shade'], 20)
    out['arm_down'] = (d, dict(rim_rgb=rim))
    if kind == 'haru':
        o = Layer(seed + 5)                                          # reaching out to the right, the hand hovering
        o.capsule((650, 1150), (880, 1160), 44, 36, sl)
        o.fill([(868, 1128), (930, 1122), (962, 1150), (930, 1186), (872, 1188)], P['skin'])
        for k in range(4): o.capsule((930, 1132 + k * 15), (976, 1140 + k * 17), 8, 6, P['skin'])
        o.shade([(650, 1170), (880, 1180), (880, 1196), (650, 1194)], P['shade'], 10)
        out['arm_out'] = (o, dict(rim_rgb=rim))
    return out


def moat_scene(P, seed):
    """the far wall, the water, the stone edge: the place by the moat (night or dawn)"""
    out = {}
    f = Layer(seed)
    f.fill([(-20, 330), (1100, 296), (1100, 476), (-20, 486)], P['wall'], smooth=False)
    f.fill([(-20, 310), (1100, 278), (1100, 310), (-20, 342)], P['cap'], smooth=False)
    for i in range(72): x = -10 + i * 15.5; y = 340 - x * 0.03; f.stroke([(x, y - 34), (x + 1, y - 4)], 3, P['tile'], taper=False)
    for i in range(7): x = 60 + i * 160; f.stroke([(x, 330 - x * 0.03), (x, 476 - x * 0.01)], 3, P['post'], taper=False)
    f.vgrad(280, 486, (1.1, 1.1, 1.1), (0.75, 0.75, 0.8))
    out['far'] = (f, dict(rim_rgb=P['rim'], shadow=(3, 5)))
    wl = Layer(seed + 1)                                             # a willow leaning over the water at the left
    wl.fill([(-20, 470), (20, 300), (70, 120), (100, 0), (130, 0), (100, 150), (60, 320), (40, 480)], P['trunk'])
    for i in range(70):
        r = R(seed * 3 + i); x0 = r.uniform(-30, 330); y0 = r.uniform(-20, 80); L = r.uniform(380, 760)
        pts = [(x0 + math.sin(k * 0.35 + i * 0.7) * 8 + k * 2, y0 + k * L / 10) for k in range(11)]
        wl.stroke(pts, r.uniform(1.2, 2.2), P['leaf'])
        for k in range(2, 11, 2): px, py = pts[k]; wl.stroke([(px, py), (px + r.uniform(-1, 1) * 5, py + 14)], 2.6, P['leaf2'])
    out['willow'] = (wl, dict(cut=False, wash=0, pool=0))
    w = Layer(seed + 2)
    w.fill([(-20, 470), (1100, 460), (1100, 1400), (-20, 1400)], P['water'], smooth=False)
    w.vgrad(460, 1400, (0.8, 0.8, 0.85), (1.1, 1.1, 1.12))
    for i in range(70):
        r = R(seed * 5 + i); y = r.uniform(500, 1380); x = r.uniform(-20, 1060); L = r.uniform(40, 160) * (0.5 + (y - 460) / 900)
        w.stroke([(x, y), (x + L, y + r.uniform(-2, 2))], r.uniform(1.4, 2.6), P['ripple'])
    for i in range(16):                                              # the moon on the water, broken
        r = R(seed * 7 + i); y = 520 + i * 52 + r.uniform(-10, 10); L = r.uniform(30, 90) * (1 + i * 0.05)
        w.stroke([(860 - L / 2 + r.uniform(-20, 20), y), (860 + L / 2 + r.uniform(-20, 20), y)], r.uniform(3, 6), P['glint'])
    out['water'] = (w, dict(cut=False, wash=0.04, pool=0))
    s = Layer(seed + 3)                                              # the stone edge, near
    s.fill([(-20, 1400), (1100, 1380), (1100, 1960), (-20, 1960)], P['stone'], smooth=False)
    for row in range(5):
        y0 = 1392 + row * 120; r = R(seed * 11 + row); x = -40 + r.uniform(0, 120)
        s.stroke([(-20, y0), (1100, y0 - 6)], 4, P['joint'], taper=False)
        while x < 1100:
            s.stroke([(x, y0), (x + r.uniform(-6, 6), y0 + 120)], 4, P['joint'], taper=False); x += r.uniform(160, 300)
    s.stroke([(-20, 1398), (1100, 1378)], 5, P['edge'], taper=False)
    s.vgrad(1380, 1960, (1.1, 1.1, 1.1), (0.55, 0.55, 0.6))
    s.hatch([(-20, 1420), (1100, 1400), (1100, 1960), (-20, 1960)], angle=-0.6, gap=10, strength=0.12, blur=6)
    out['bank'] = (s, dict(rim_rgb=P['rim']))
    g = Layer(seed + 4)                                              # reeds in the corners, black
    for i in range(46):
        r = R(seed * 13 + i); x = r.uniform(-20, 200) if i % 2 else r.uniform(880, 1100)
        g.stroke([(x, 1960), (x + r.normal(0, 30), 1960 - r.uniform(160, 420))], r.uniform(4, 8), P['reed'])
    out['reeds'] = (g, dict(cut=False))
    return out


NIGHT = dict(wall=(34, 34, 46), cap=(16, 16, 24), tile=(44, 46, 60), post=(26, 24, 30), rim=(70, 72, 96), trunk=(20, 18, 22),
             leaf=(28, 40, 40), leaf2=(36, 54, 52), water=(14, 18, 36), ripple=(54, 64, 104), glint=(176, 176, 158),
             stone=(46, 46, 56), joint=(24, 24, 30), edge=(104, 106, 126), reed=(6, 6, 8))
DAWN = dict(wall=(98, 100, 110), cap=(66, 68, 78), tile=(84, 86, 98), post=(74, 72, 78), rim=(150, 152, 158), trunk=(60, 58, 62),
            leaf=(84, 98, 94), leaf2=(96, 112, 106), water=(112, 120, 134), ripple=(150, 158, 170), glint=(196, 196, 190),
            stone=(104, 104, 110), joint=(70, 70, 76), edge=(170, 172, 178), reed=(40, 42, 44))


# ---------------------------------------------------------------- sets
@piece_set
def moat():
    """frame 0, n3, n5: the girl crouched by the water from behind; Haru (moonlit) for the two-shot"""
    cv = background((10, 12, 26), (22, 26, 46), 41)
    glow(cv, 860, 120, 300, (150, 160, 210), 0.5)
    pcs = moat_scene(NIGHT, 400)
    m = Layer(401); m.oval(860, 120, 70, 70, (222, 216, 190)); m.shade(oval=(890, 140, 36, 22), k=(0.86, 0.86, 0.9), blur=14)
    pcs['moon'] = (m, dict(rim=1.6, rim_rgb=(200, 196, 180)))
    g = crouch_back(420, 'girl', dict(body=WHITE, skin=SKIN_G, rim=MOON_RIM, fold=(132, 130, 134), shade=COOL, sleeve=WHITE))
    pcs.update({'girl_' + k: v for k, v in g.items()})
    h = crouch_back(440, 'haru', dict(body=(150, 116, 40), hood=(130, 100, 34), skin=(196, 164, 146), rim=MOON_RIM, fold=(96, 72, 20),
                                      shade=COOL, sleeve=(150, 116, 40), sheen=(54, 58, 84)))
    pcs.update({'haru_' + k: v for k, v in h.items()})
    return cv, pcs


@piece_set
def dawn():
    """n15, n16: grey dawn, Haru where the girl was, a boy on his way to school"""
    cv = background((150, 154, 164), (118, 124, 134), 51, blotch=0.1)
    glow(cv, 300, 300, 500, (230, 226, 214), 0.35)
    pcs = moat_scene(DAWN, 500)
    h = crouch_back(520, 'haru', dict(body=(176, 148, 76), hood=(156, 128, 62), skin=(214, 186, 166), rim=(170, 170, 172),
                                      fold=(120, 96, 40), shade=(0.74, 0.76, 0.84), sleeve=(176, 148, 76), sheen=(70, 72, 84)))
    pcs.update({'haru_' + k: v for k, v in h.items()})
    b = Layer(530)                                                   # the boy: school uniform, cap, a satchel; side-on, facing left
    b.capsule((850, 1300), (842, 1560), 26, 22, (30, 32, 42)); b.capsule((900, 1300), (910, 1560), 26, 22, (30, 32, 42))
    b.fill([(820, 1556), (870, 1556), (872, 1580), (808, 1580)], (16, 16, 18), smooth=False)
    b.fill([(884, 1556), (934, 1556), (940, 1580), (876, 1580)], (16, 16, 18), smooth=False)
    b.fill([(800, 1320), (820, 1060), (870, 990), (930, 1000), (960, 1080), (956, 1320)], (36, 38, 52))
    for k in range(5): b.dot(812, 1060 + k * 50, 5, (190, 170, 110))
    b.fill([(940, 1100), (1010, 1110), (1016, 1260), (946, 1256)], (90, 60, 40))          # the satchel
    b.stroke([(880, 1000), (976, 1112)], 5, (70, 46, 30), taper=False)
    b.capsule((850, 1040), (820, 1240), 22, 18, (36, 38, 52)); b.oval(818, 1250, 16, 18, (214, 186, 166))
    b.fill([(856, 990), (900, 990), (896, 960), (860, 960)], (214, 186, 166), smooth=False)
    b.fill([(830, 850), (870, 820), (920, 830), (940, 880), (930, 940), (900, 970), (856, 970), (820, 940), (808, 900)], (214, 186, 166))
    b.fill([(814, 860), (842, 812), (900, 796), (946, 820), (950, 868), (900, 850), (840, 862)], (26, 26, 34))   # the cap
    b.fill([(800, 862), (840, 852), (842, 872), (786, 876)], (20, 20, 24), smooth=False)
    b.oval(916, 900, 14, 20, (196, 166, 146)); b.dot(836, 898, 5); b.stroke([(830, 940), (846, 944)], 2, (120, 80, 70))
    b.shade([(900, 1000), (960, 1080), (956, 1320), (900, 1320)], (0.8, 0.8, 0.88), 20)
    pcs['boy'] = (b, dict(rim_rgb=(170, 170, 172)))
    return cv, pcs


@piece_set
def touch():
    """n6: Haru's hand on the silk"""
    cv = background((10, 12, 24), (18, 20, 36), 61)
    glow(cv, 900, 300, 500, (140, 150, 200), 0.35)
    pcs = {}
    s = Layer(600)
    s.fill([(260, 1960), (330, 1380), (450, 1080), (620, 900), (860, 820), (1100, 800), (1100, 1960)], WHITE)
    s.fill([(600, 912), (860, 832), (1100, 812), (1100, 860), (870, 876), (640, 950)], RED)                # the red under-collar
    s.fill([(640, 950), (870, 876), (1100, 860), (1100, 900), (880, 920), (660, 990)], (200, 196, 186))
    for p in ([(400, 1300), (520, 1500), (560, 1960)], [(560, 1060), (700, 1400), (760, 1960)], [(760, 980), (880, 1400), (900, 1960)],
              [(940, 960), (1010, 1500)]):
        s.stroke(p, 2.6, (132, 130, 134))
    s.hatch([(300, 1500), (700, 1300), (1100, 1300), (1100, 1960), (280, 1960)], angle=0.4, gap=10, strength=0.14, blur=30)
    s.shade([(260, 1960), (330, 1380), (450, 1080), (520, 1100), (440, 1500), (420, 1960)], COOL, 60)
    s.vgrad(800, 1960, (1.08, 1.08, 1.1), (0.7, 0.7, 0.78))
    pcs['silk'] = (s, dict(rim_rgb=MOON_RIM))
    hr = Layer(601)
    hr.fill([(700, -20), (1100, -20), (1100, 800), (980, 790), (880, 700), (800, 560), (720, 300)], HAIR)
    for i in range(8): hr.stroke([(760 + i * 40, 0), (780 + i * 36, 400), (860 + i * 28, 760)], 2.0, (54, 58, 84))
    hr.fill([(740, 560), (800, 520), (860, 560), (880, 620), (820, 640), (760, 620)], (200, 196, 186))
    pcs['hair'] = (hr, dict(rim_rgb=MOON_RIM))
    h = Layer(602)                                                   # Haru's hand, from the left, with the hoodie cuff
    SK = (206, 172, 152)
    h.capsule((-80, 1560), (330, 1250), 96, 84, (150, 116, 40))
    h.stroke([(250, 1180), (330, 1336)], 4, (110, 84, 24))
    h.fill([(330, 1196), (430, 1130), (530, 1120), (560, 1190), (520, 1290), (420, 1320), (340, 1300)], SK)
    for k, (a, b, r0) in enumerate((((520, 1130), (640, 1040), 22), ((540, 1160), (676, 1090), 22), ((544, 1196), (680, 1146), 21),
                                    ((530, 1236), (650, 1204), 19))):
        h.capsule(a, b, r0, r0 - 4, SK)
    h.capsule((420, 1150), (520, 1080), 26, 20, SK)
    for a, b in (((560, 1100), (630, 1048)), ((580, 1140), (664, 1094)), ((584, 1180), (668, 1148))): h.stroke([a, b], 1.6, (150, 110, 96))
    h.shade([(340, 1260), (520, 1250), (520, 1290), (420, 1320), (340, 1300)], (0.7, 0.68, 0.8), 20)
    h.light(oval=(560, 1110, 90, 60), k=(1.08, 1.08, 1.12), blur=30)
    pcs['hand'] = (h, dict(rim_rgb=MOON_RIM))
    return cv, pcs


@piece_set
def bride():
    """n7, n8: she lowers her sleeve, turns, wipes her hand down her face"""
    cv = background((12, 14, 28), (30, 32, 52), 11)
    glow(cv, 120, 260, 420, (120, 130, 180), 0.45)
    pcs = {}
    w = Layer(12)
    for i in range(30):
        r = R(400 + i); x0 = r.uniform(-40, 1120)
        w.stroke([(x0 + math.sin(k * 0.6 + i) * 16, -40 + k * 150) for k in range(11)], r.uniform(2, 5), (34, 40, 64))
    pcs['wisps'] = (w, dict(cut=False, wash=0, pool=0))
    k = Layer(13)
    k.fill([(40, 1960), (70, 1490), (230, 1280), (420, 1170), (660, 1170), (850, 1280), (1010, 1490), (1040, 1960)], WHITE)
    k.fill([(452, 1166), (540, 1380), (628, 1166), (598, 1166), (540, 1310), (482, 1166)], RED, smooth=False)
    k.fill([(482, 1166), (540, 1310), (598, 1166)], (200, 196, 186), smooth=False)
    for a, b in (((420, 1172), (540, 1470)), ((660, 1172), (560, 1420))): k.stroke([a, b], 3, (110, 108, 110))
    for p in ([(240, 1310), (220, 1510), (240, 1900)], [(330, 1240), (300, 1510)], [(150, 1610), (180, 1960)],
              [(820, 1290), (860, 1550)], [(900, 1410), (930, 1900)]):
        k.stroke(p, 2.2, (130, 128, 132))
    k.shade([(560, 1170), (700, 1180), (900, 1310), (1040, 1610), (1040, 1960), (620, 1960)], COOL, 70)
    k.hatch([(700, 1210), (900, 1330), (1020, 1610), (1020, 1960), (760, 1960)], angle=-1.0, gap=8, strength=0.22)
    k.shade(oval=(540, 1200, 160, 60), k=(0.5, 0.5, 0.62), blur=26)
    pcs['kimono'] = (k, dict(rim_rgb=MOON_RIM))
    n = Layer(14)
    n.fill([(488, 1040), (592, 1040), (604, 1182), (476, 1182)], SKIN_G, smooth=False)
    n.shade(oval=(540, 1070, 100, 70), k=(0.5, 0.5, 0.62), blur=26)
    pcs['neck'] = (n, dict(rim_rgb=MOON_RIM))
    hb = Layer(15)
    hb.oval(372, 830, 120, 170, HAIR); hb.oval(708, 830, 120, 170, HAIR)
    hb.fill([(380, 720), (400, 560), (540, 470), (680, 560), (700, 720)], HAIR); hb.oval(540, 470, 200, 105, HAIR)
    for i in range(7):
        hb.stroke([(300 + i * 8, 700 + i * 14), (275 + i * 6, 830), (300 + i * 8, 960 - i * 12)], 2.4, (62, 68, 96))
        hb.stroke([(400 + i * 22, 420 + i * 2), (540, 380 + i * 6), (680 - i * 22, 420 + i * 2)], 2.0, (58, 62, 90))
    pcs['hair_back'] = (hb, dict(rim_rgb=MOON_RIM))
    FACE = [(540, 640), (640, 668), (692, 760), (694, 880), (664, 1000), (606, 1072), (540, 1094), (474, 1072), (416, 1000),
            (386, 880), (388, 760), (440, 668)]
    f = Layer(16)
    f.fill(FACE, SKIN_G)
    f.shade([(590, 650), (700, 770), (700, 900), (660, 1030), (540, 1100), (610, 960), (630, 820)], (0.42, 0.44, 0.58), 40)
    f.shade(oval=(540, 655, 175, 55), k=(0.55, 0.55, 0.66), blur=26)
    for x in (478, 602): f.shade(oval=(x, 852, 44, 20), k=(0.9, 0.9, 0.95), blur=16)
    f.shade(oval=(552, 940, 16, 36), k=(0.94, 0.94, 0.97), blur=14)
    f.light(oval=(450, 860, 70, 170), k=(1.1, 1.1, 1.15), blur=44)
    f.hatch([(630, 700), (700, 780), (700, 900), (664, 1010), (610, 1070), (640, 900)], angle=-1.05, gap=6, strength=0.3)
    pcs['face'] = (f, dict(rim_rgb=(170, 168, 160)))
    bk = Layer(17)                                                   # the back of her head: what we see before she turns
    bk.fill(FACE, HAIR)
    for i in range(8): bk.stroke([(420 + i * 30, 660), (410 + i * 32, 880), (440 + i * 22, 1080)], 2.0, (58, 64, 92))
    bk.fill([(470, 1050), (610, 1050), (600, 1100), (480, 1100)], SKIN_G)
    pcs['back_head'] = (bk, dict(rim_rgb=MOON_RIM))
    hf = Layer(18)
    hf.oval(540, 668, 176, 46, HAIR)
    hf.fill([(386, 690), (420, 690), (404, 860), (380, 960), (350, 860)], HAIR)
    hf.fill(mirror([(386, 690), (420, 690), (404, 860), (380, 960), (350, 860)]), HAIR)
    for i in range(5): hf.stroke([(380 + i * 30, 640), (540, 610 + i * 4), (700 - i * 30, 640)], 2.0, (60, 64, 92))
    pcs['hair_front'] = (hf, dict(rim_rgb=MOON_RIM))
    t = Layer(19)
    t.fill([(352, 690), (372, 612), (450, 566), (540, 552), (630, 566), (708, 612), (728, 690), (690, 664), (540, 640), (390, 664)], WHITE)
    for i in range(4): t.stroke([(390, 640 + i * 10), (540, 590 + i * 12), (690, 640 + i * 10)], 1.5, (150, 148, 150))
    t.shade([(560, 556), (708, 612), (728, 690), (620, 640)], COOL, 24); t.vgrad(552, 690, (1.05, 1.05, 1.08), (0.8, 0.8, 0.9))
    pcs['band'] = (t, dict(rim_rgb=MOON_RIM))
    p = Layer(20)
    for a, b in (((440, 470), (280, 380)), ((640, 470), (800, 372))):
        p.stroke([a, b], 6, (176, 146, 84), taper=False); p.oval(b[0], b[1], 14, 14, (196, 162, 90))
    for j in range(5): p.stroke([(800, 386), (790 + j * 6, 470 + j * 10), (786 + j * 7, 540 + j * 14)], 1.8, (190, 160, 96))
    pcs['pins'] = (p, dict(rim_rgb=MOON_RIM))
    sl = Layer(21)                                                   # her long sleeve held up to her face
    sl.fill([(520, 760), (700, 700), (840, 820), (900, 1100), (900, 1500), (720, 1560), (600, 1300), (540, 1000)], WHITE)
    for q in ([(640, 760), (720, 1100), (740, 1500)], [(760, 800), (840, 1200), (860, 1480)]): sl.stroke(q, 2.2, (130, 128, 132))
    sl.shade([(760, 760), (840, 820), (900, 1100), (900, 1500), (820, 1500)], COOL, 40)
    sl.hatch([(700, 800), (880, 900), (900, 1500), (760, 1500)], angle=-1.0, gap=8, strength=0.2)
    pcs['sleeve'] = (sl, dict(rim_rgb=MOON_RIM))
    h = Layer(22)                                                    # her hand flat over her face, the sleeve falling from the wrist
    h.fill([(560, 1180), (660, 1120), (800, 1330), (880, 1650), (900, 1960), (620, 1960), (580, 1520)], WHITE)
    h.stroke([(660, 1130), (770, 1400), (830, 1960)], 2.2, (120, 118, 122))
    h.shade([(670, 1130), (800, 1330), (880, 1650), (900, 1960), (770, 1960), (750, 1500)], COOL, 40)
    h.fill([(500, 1110), (582, 1076), (632, 1180), (560, 1226)], SKIN_G)
    h.fill([(432, 990), (600, 970), (626, 1100), (540, 1140), (440, 1094)], SKIN_G)
    for x0, tip, r0 in ((452, (424, 820), 18), (490, (474, 790), 19), (530, (528, 798), 18), (566, (580, 830), 16)):
        h.capsule((x0, 1000), tip, r0, r0 - 4, SKIN_G)
    h.capsule((600, 1060), (650, 960), 18, 14, SKIN_G)
    for x0, tip in ((470, (450, 830)), (510, (500, 806)), (548, (554, 830))): h.stroke([(x0, 996), tip], 1.6, (120, 116, 110))
    h.shade([(440, 1040), (620, 1030), (626, 1100), (540, 1140), (440, 1094)], COOL, 18)
    h.light(oval=(490, 880, 70, 80), k=(1.08, 1.08, 1.12), blur=24)
    pcs['hand'] = (h, dict(rim_rgb=(170, 168, 160)))
    return cv, pcs


@piece_set
def run():
    """n9: Haru running, the walls and the willow sliding past"""
    cv = background((6, 6, 12), (16, 16, 28), 71)
    pcs = {}
    w = Layer(700)                                                   # one 1080 px stretch of wall; anim.py repeats it
    w.fill([(-4, 700), (1084, 700), (1084, 1380), (-4, 1380)], (58, 58, 72), smooth=False)
    w.fill([(-4, 640), (1084, 640), (1084, 712), (-4, 712)], (20, 20, 28), smooth=False)
    for i in range(73): w.stroke([(i * 15, 646), (i * 15 + 1, 708)], 3, (40, 42, 56), taper=False)
    w.stroke([(-4, 642), (1084, 642)], 3, (90, 94, 124), taper=False)
    for x in (120, 480, 840): w.fill([(x, 712), (x + 34, 712), (x + 34, 1380), (x, 1380)], (30, 26, 30), smooth=False)
    w.vgrad(700, 1380, (0.9, 0.9, 1.0), (0.5, 0.5, 0.6))
    w.hatch([(-4, 760), (1084, 760), (1084, 1380), (-4, 1380)], angle=-0.4, gap=9, strength=0.18, blur=4)
    pcs['wall'] = (w, dict(rim_rgb=(70, 72, 92), shadow=None))
    rd = Layer(701)
    rd.fill([(-4, 1380), (1084, 1380), (1084, 1960), (-4, 1960)], (34, 32, 38), smooth=False)
    for i in range(40):
        r = R(710 + i); y = r.uniform(1420, 1900); x = r.uniform(0, 1040)
        rd.stroke([(x, y), (x + r.uniform(20, 60), y)], 2, (22, 20, 26))
    rd.vgrad(1380, 1960, (0.8, 0.8, 0.9), (0.5, 0.5, 0.55))
    pcs['road'] = (rd, dict(cut=False))
    wl = Layer(702)                                                  # willow threads close to the lens
    wl.fill([(400, -20), (470, -20), (460, 300), (430, 300)], (10, 10, 12))
    for i in range(60):
        r = R(720 + i); x0 = r.uniform(200, 900); L = r.uniform(600, 1300)
        wl.stroke([(x0 + math.sin(k * 0.4 + i) * 10, -20 + k * L / 10) for k in range(11)], r.uniform(2, 4), (12, 18, 18))
    pcs['willow'] = (wl, dict(cut=False))
    YR = (176, 134, 34); NAVY = (30, 32, 46); SK = (190, 150, 128)
    for pose in (1, 2):
        h = Layer(730 + pose)                                        # side-on, running to the right
        if pose == 1:
            h.capsule((520, 1300), (410, 1450), 34, 28, NAVY); h.capsule((410, 1450), (350, 1600), 28, 22, NAVY)   # back leg
            h.capsule((560, 1300), (680, 1420), 34, 28, NAVY); h.capsule((680, 1420), (690, 1590), 28, 22, NAVY)   # front leg
            h.fill([(330, 1590), (380, 1600), (376, 1626), (318, 1620)], (16, 16, 18)); h.fill([(670, 1584), (730, 1590), (730, 1616), (668, 1614)], (16, 16, 18))
            h.capsule((560, 1050), (450, 1180), 30, 26, YR); h.capsule((620, 1050), (700, 1170), 30, 26, YR)
        else:
            h.capsule((540, 1300), (520, 1450), 34, 28, NAVY); h.capsule((520, 1450), (470, 1580), 28, 22, NAVY)
            h.capsule((560, 1300), (620, 1440), 34, 28, NAVY); h.capsule((620, 1440), (560, 1560), 28, 22, NAVY)
            h.fill([(450, 1572), (504, 1580), (500, 1606), (440, 1600)], (16, 16, 18)); h.fill([(540, 1552), (596, 1556), (596, 1582), (536, 1580)], (16, 16, 18))
            h.capsule((590, 1050), (640, 1190), 30, 26, YR); h.capsule((580, 1050), (500, 1160), 30, 26, YR)
        h.fill([(500, 1320), (480, 1150), (520, 1010), (610, 980), (660, 1040), (650, 1200), (620, 1330)], YR)   # the hoodie, leaning in
        h.stroke([(520, 1300), (620, 1310)], 4, (130, 96, 20))
        h.fill([(580, 990), (620, 960), (640, 990), (606, 1010)], SK)
        h.oval(630, 900, 72, 80, SK)
        h.fill([(560, 830), (640, 800), (700, 840), (690, 900), (640, 870), (600, 960), (560, 1000), (460, 1000), (340, 960), (400, 900)], HAIR)
        h.fill([(600, 840), (700, 834), (708, 880), (670, 870), (640, 900)], HAIR)
        h.dot(676, 900, 6); h.stroke([(690, 950), (700, 954)], 2.4, (90, 50, 46))
        for i in range(6): h.stroke([(560, 860 + i * 18), (460, 900 + i * 16), (360, 940 + i * 8)], 1.8, (54, 40, 36))
        h.vgrad(800, 1620, (0.85, 0.85, 0.95), (0.6, 0.6, 0.7))
        pcs['haru%d' % pose] = (h, dict(rim_rgb=(90, 84, 90)))
    return cv, pcs


def stall_pieces():
    pcs = {}
    st = Layer(22)
    st.fill([(60, 770), (1020, 770), (960, 640), (120, 640)], (50, 34, 26), smooth=False)
    for i in range(12): st.stroke([(130 + i * 70, 646), (90 + i * 76, 766)], 2, (30, 20, 16))
    st.fill([(120, 770), (156, 770), (156, 1520), (120, 1520)], (58, 40, 28), smooth=False)
    st.fill([(924, 770), (960, 770), (960, 1520), (924, 1520)], (58, 40, 28), smooth=False)
    for i in range(3):
        x = 380 + i * 190; st.fill([(x, 772), (x + 180, 772), (x + 180, 900), (x, 900)], (40, 46, 70), smooth=False)
    st.light(oval=(300, 960, 330, 420), k=(1.6, 1.25, 1.0), blur=80)
    st.vgrad(640, 1530, (0.6, 0.55, 0.55), (0.9, 0.8, 0.75))
    pcs['stall'] = (st, dict(rim_rgb=(110, 80, 60)))
    ct = Layer(23)
    ct.fill([(50, 1380), (1030, 1380), (1030, 1530), (50, 1530)], (84, 56, 36), smooth=False)
    for x in range(80, 1030, 70): ct.stroke([(x, 1386), (x, 1524)], 2, (52, 34, 22), taper=False)
    ct.light(oval=(300, 1400, 330, 200), k=(1.5, 1.2, 1.0), blur=60)
    pcs['counter'] = (ct, dict(rim_rgb=(110, 80, 60)))
    pot = Layer(24); pot.oval(560, 1380, 150, 34, (34, 34, 38)); pot.fill([(410, 1380), (710, 1380), (690, 1300), (430, 1300)], (40, 40, 44), smooth=False)
    pot.light(oval=(450, 1340, 90, 60), k=(1.6, 1.3, 1.1), blur=30)
    pcs['pot'] = (pot, dict(rim_rgb=(110, 80, 60)))
    ln = Layer(26)
    ln.stroke([(300, 760), (300, 820)], 4, (20, 16, 14), taper=False)
    ln.oval(300, 966, 118, 148, (224, 128, 58))
    for k in range(-3, 4): ln.stroke([(300 - 116 * math.cos(k * 0.4), 966 + k * 40), (300, 966 + k * 40 + 8), (300 + 116 * math.cos(k * 0.4), 966 + k * 40)], 2, (180, 86, 40))
    ln.fill([(222, 812), (378, 812), (378, 836), (222, 836)], (26, 20, 16), smooth=False)
    ln.fill([(222, 1096), (378, 1096), (378, 1120), (222, 1120)], (26, 20, 16), smooth=False)
    ln.light(oval=(300, 966, 70, 100), k=(1.25, 1.2, 1.1), blur=40)
    f = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', 96 * SS)
    ln.di.text((300 * SS, 912 * SS), '蕎', font=f, fill=(70, 24, 12, 230), anchor='mm'); ln.di.text((300 * SS, 1024 * SS), '麦', font=f, fill=(70, 24, 12, 230), anchor='mm')
    pcs['lantern'] = (ln, dict(rim_rgb=(160, 110, 70)))
    BODY = (54, 58, 74); EDGE = (30, 32, 44)
    BODYP = [(420, 1390), (880, 1390), (870, 1140), (790, 1046), (560, 1046), (470, 1120)]
    bk = Layer(27)                                                   # his back, hunched over the pot
    bk.fill([(420, 1390), (880, 1390), (880, 1120), (800, 1020), (560, 1030), (470, 1110)], BODY)
    bk.stroke([(680, 1040), (670, 1390)], 2.4, EDGE)
    bk.oval(680, 930, 108, 110, (64, 60, 62)); bk.fill([(574, 880), (600, 810), (680, 790), (760, 810), (788, 880), (680, 860)], (52, 50, 52))
    for i in range(8): bk.stroke([(600 + i * 22, 820), (596 + i * 22, 872)], 1.4, (110, 108, 110))
    bk.fill([(586, 990), (774, 990), (760, 1040), (600, 1040)], (198, 190, 176))        # the towel knotted at his neck
    bk.shade([(720, 1040), (880, 1120), (880, 1390), (760, 1390)], (0.6, 0.6, 0.7), 30)
    bk.light(oval=(470, 1150, 80, 160), k=(1.3, 1.12, 0.96), blur=40)
    pcs['seller_back'] = (bk, dict(rim_rgb=(110, 80, 60)))
    for v, ang in (('up', 0), ('down', 1)):
        a = Layer(28 + ang)                                          # the ladle arm, stirring / put down
        hand = (520, 1290) if not ang else (440, 1360)
        a.capsule((520, 1100), hand, 34, 26, BODY); a.oval(hand[0], hand[1], 22, 20, (200, 170, 140))
        if not ang: a.stroke([(hand[0], hand[1]), (560, 1340)], 6, (110, 80, 50), taper=False)
        a.light(oval=(470, 1200, 60, 120), k=(1.3, 1.12, 0.96), blur=30)
        pcs['arm_' + v] = (a, dict(rim_rgb=(110, 80, 60)))
    sd = Layer(30)                                                   # side-on, his face away in shadow
    sd.fill(BODYP, BODY)
    sd.oval(650, 920, 100, 118, (60, 56, 58)); sd.fill([(546, 880), (570, 806), (660, 784), (746, 810), (760, 880), (650, 860)], (52, 50, 52))
    sd.fill([(560, 900), (600, 900), (600, 1010), (560, 1000)], (176, 150, 128))   # the edge of a cheek, an ear
    sd.oval(700, 930, 14, 24, (150, 128, 110))
    sd.shade([(650, 800), (760, 880), (760, 1040), (650, 1040)], (0.5, 0.5, 0.6), 30)
    sd.light(oval=(470, 1150, 80, 160), k=(1.3, 1.12, 0.96), blur=40)
    pcs['seller_side'] = (sd, dict(rim_rgb=(110, 80, 60)))
    fr = Layer(31)                                                   # facing her: the smooth face under the towel
    fr.fill(BODYP, BODY)
    fr.stroke([(600, 1050), (660, 1240), (640, 1390)], 2.4, EDGE); fr.stroke([(740, 1050), (690, 1240)], 2.4, EDGE)
    fr.fill([(600, 1000), (720, 1000), (728, 1060), (592, 1060)], SKIN_G, smooth=False)
    fr.fill([(660, 750), (740, 770), (782, 860), (780, 960), (740, 1030), (660, 1056), (584, 1030), (544, 960), (540, 860), (582, 770)], SKIN_G)
    fr.shade([(700, 760), (782, 860), (780, 960), (740, 1030), (680, 1050), (720, 900)], (0.55, 0.5, 0.56), 30)
    fr.light(oval=(570, 900, 60, 120), k=(1.2, 1.08, 0.94), blur=40)
    fr.shade(oval=(620, 900, 30, 14), k=(0.94, 0.92, 0.94), blur=10); fr.shade(oval=(710, 900, 30, 14), k=(0.94, 0.92, 0.94), blur=10)
    fr.fill([(540, 820), (782, 820), (784, 856), (538, 856)], (220, 214, 200), smooth=False)
    fr.fill([(544, 820), (566, 760), (660, 736), (756, 760), (780, 820)], (52, 50, 52))
    for i in range(8): fr.stroke([(560 + i * 28, 752), (556 + i * 28, 818)], 1.4, (110, 108, 110))
    pcs['seller_front'] = (fr, dict(rim_rgb=(110, 80, 60)))
    hd = Layer(32)                                                   # his hand over his face, then wiping down
    hd.capsule((520, 1300), (600, 1060), 36, 30, BODY)
    hd.fill([(580, 1080), (700, 1060), (720, 960), (690, 900), (590, 910), (566, 980)], (204, 180, 150))
    for x0, tip, r0 in ((600, (590, 790), 16), (632, (632, 770), 17), (664, (670, 784), 16), (694, (712, 820), 14)):
        hd.capsule((x0, 920), tip, r0, r0 - 4, (204, 180, 150))
    hd.capsule((580, 1000), (540, 930), 16, 12, (204, 180, 150))
    for x0, tip in ((616, (612, 800)), (648, (652, 786)), (680, (690, 810))): hd.stroke([(x0, 916), tip], 1.4, (120, 96, 80))
    hd.light(oval=(560, 920, 60, 100), k=(1.25, 1.1, 0.95), blur=30)
    pcs['seller_hand'] = (hd, dict(rim_rgb=(110, 80, 60)))
    return pcs


@piece_set
def stall():
    """n10, s1, n13, s2, n14: the noodle stall"""
    cv = background((8, 8, 14), (24, 18, 22), 21)
    pcs = stall_pieces()
    rd = Layer(33)                                                   # the road, for the far shot
    rd.fill([(-600, 1530), (1680, 1530), (1680, 3000), (-600, 3000)], (22, 20, 24), smooth=False)
    pcs['road'] = (rd, dict(cut=False))
    return cv, pcs


def haru_face_pieces(light):
    """frame D, lit by the lantern from below ('lantern') or by the moon from above ('moon')"""
    pcs = {}
    lan = light == 'lantern'
    RIM = (130, 104, 70) if lan else (110, 112, 130)
    hb = Layer(32)
    hb.fill([(330, 700), (400, 560), (540, 520), (680, 560), (750, 700), (790, 1100), (830, 1520), (250, 1520), (290, 1100)], HAIR)
    for i in range(9):
        c = (70, 46, 34) if lan else (50, 54, 76)
        hb.stroke([(330 + i * 4, 900), (300 + i * 3, 1200), (280 + i * 6, 1500)], 2.0, c)
        hb.stroke([(750 - i * 4, 900), (780 - i * 3, 1200), (800 - i * 6, 1500)], 2.0, c)
    pcs['hair_back'] = (hb, dict(rim_rgb=RIM))
    yel = YEL if lan else (160, 126, 44)
    hd = Layer(33)
    hd.fill([(30, 1960), (70, 1480), (240, 1340), (420, 1286), (660, 1286), (840, 1340), (1010, 1480), (1050, 1960)], yel)
    hd.fill([(330, 1300), (380, 1220), (540, 1200), (700, 1220), (750, 1300), (660, 1320), (540, 1302), (420, 1320)], tuple(int(c * 0.88) for c in yel))
    for x0, x1 in ((488, 470), (592, 612)):
        hd.stroke([(x0, 1420), (x0 - 6, 1560), (x1, 1700)], 4, (236, 220, 180)); hd.fill([(x1 - 7, 1696), (x1 + 7, 1696), (x1 + 6, 1740), (x1 - 6, 1740)], (120, 110, 100), smooth=False)
    for p in ([(240, 1350), (200, 1590), (210, 1960)], [(840, 1350), (880, 1590), (870, 1960)], [(380, 1390), (400, 1690)],
              [(700, 1390), (690, 1690)], [(330, 1306), (540, 1340), (750, 1306)]):
        hd.stroke(p, 2.6, (120, 84, 18))
    if lan: hd.vgrad(1270, 1960, (0.55, 0.5, 0.48), (1.15, 1.05, 0.9))
    else: hd.vgrad(1270, 1960, (1.05, 1.05, 1.1), (0.55, 0.56, 0.66))
    hd.hatch([(30, 1490), (240, 1350), (320, 1390), (200, 1960), (30, 1960)], angle=-0.7, gap=8, strength=0.18)
    pcs['hoodie'] = (hd, dict(rim_rgb=RIM))
    sk = SKIN_H if lan else (206, 182, 168)
    nk = Layer(34)
    nk.fill([(458, 1150), (622, 1150), (640, 1300), (440, 1300)], sk, smooth=False)
    nk.vgrad(1150, 1290, (1.12, 1.02, 0.92), (0.8, 0.7, 0.66)) if lan else nk.vgrad(1150, 1290, (0.55, 0.55, 0.65), (0.8, 0.8, 0.88))
    pcs['neck'] = (nk, dict(rim_rgb=RIM))
    FACE = [(400, 700), (540, 640), (680, 700), (705, 850), (700, 980), (670, 1090), (615, 1170), (540, 1200), (465, 1170),
            (410, 1090), (380, 980), (375, 850)]
    fc = Layer(35)
    fc.fill(FACE, sk)
    if lan: fc.vgrad(680, 1180, (0.42, 0.36, 0.38), (1.16, 1.05, 0.94))
    else: fc.vgrad(680, 1180, (1.1, 1.1, 1.14), (0.66, 0.66, 0.78))
    fc.shade(oval=(470, 880, 70, 46), k=(0.8, 0.72, 0.72), blur=18); fc.shade(oval=(610, 880, 70, 46), k=(0.8, 0.72, 0.72), blur=18)
    fc.shade([(660, 760), (705, 850), (700, 980), (670, 1090), (640, 1000), (650, 860)], (0.7, 0.62, 0.62) if lan else (0.66, 0.66, 0.8), 26)
    fc.shade([(380, 760), (375, 850), (380, 980), (410, 1090), (430, 990), (420, 860)], (0.75, 0.66, 0.66) if lan else (0.72, 0.72, 0.84), 26)
    fc.hatch([(640, 1000), (690, 940), (690, 1060), (650, 1110)], angle=-0.9, gap=5, strength=0.34)
    fc.hatch([(400, 940), (440, 1000), (440, 1100), (400, 1060)], angle=-0.9, gap=5, strength=0.3)
    if lan: fc.light(oval=(540, 1150, 90, 40), k=(1.1, 1.06, 1.0), blur=20)
    pcs['face'] = (fc, dict(rim_rgb=RIM))
    for expr in ('scared', 'calm'):
        ft = Layer(36 + (expr == 'calm'))
        wide = expr == 'scared'
        for s in (-1, 1):
            cx = 540 + s * 70; ix = cx - s * 6; top = 870 if wide else 880; bot = 926 if wide else 918
            eye = [(cx - 52, 902), (cx - 28, top + 8), (cx, top), (cx + 28, top + 6), (cx + 52, 898), (cx + 28, bot - 6), (cx, bot), (cx - 28, bot - 6)]
            ft.fill(eye, (238, 232, 222))
            ft.shade(oval=(cx, top + 8, 52, 12), k=(0.78, 0.76, 0.8), blur=6)
            ft.oval(ix, 898, 17 if wide else 20, 17 if wide else 20, (70, 42, 30)); ft.oval(ix, 898, 8, 8, (10, 8, 8)); ft.dot(ix - 5, 892, 3.5, (250, 246, 240))
            ft.stroke([(cx - 56, 904), (cx - 30, top + 6), (cx, top - 4), (cx + 30, top + 2), (cx + 56, 894), (cx + 64, 890)][::s], 6.5)
            ft.stroke([(cx - 50, top), (cx - 20, top - 18), (cx + 22, top - 20), (cx + 50, top - 6)][::s], 2.0, (130, 86, 72))
            ft.stroke([(cx - 44, bot - 8), (cx, bot + 2), (cx + 44, bot - 8)], 1.8, (120, 78, 66))
            ft.stroke([(cx - 40, 946), (cx, 952), (cx + 36, 944)], 1.6, (170, 120, 104))
            if wide: ft.stroke([(540 + s * 112, 832), (540 + s * 70, 818), (540 + s * 26, 796)], 7, (26, 18, 18))
            else: ft.stroke([(540 + s * 112, 828), (540 + s * 70, 818), (540 + s * 26, 816)], 7, (26, 18, 18))
        ft.stroke([(548, 900), (552, 960), (560, 1000)], 2.0, (150, 100, 86))
        ft.stroke([(520, 1016), (530, 1024)], 2.4, (110, 66, 58), taper=False); ft.stroke([(560, 1024), (570, 1016)], 2.4, (110, 66, 58), taper=False)
        if wide:
            ft.fill([(500, 1086), (540, 1076), (582, 1086), (588, 1114), (540, 1134), (494, 1114)], (54, 20, 22))
            ft.fill([(504, 1088), (540, 1080), (578, 1088), (576, 1098), (504, 1098)], (226, 216, 204), smooth=False)
            ft.stroke([(494, 1086), (520, 1078), (540, 1082), (560, 1078), (588, 1086)], 2.4, (120, 60, 56))
            ft.stroke([(504, 1136), (540, 1146), (578, 1136)], 2.0, (170, 104, 96))
        else:
            ft.fill([(510, 1094), (540, 1088), (572, 1094), (540, 1104)], (90, 40, 42))
            ft.stroke([(500, 1094), (540, 1090), (580, 1094)], 2.6, (120, 64, 60)); ft.stroke([(512, 1116), (540, 1122), (568, 1116)], 2.0, (170, 110, 100))
        ft.oval(694, 860, 6, 9, (236, 230, 220))
        pcs['features_' + expr] = (ft, dict(cut=False, wash=0.04, pool=0))
    bg = Layer(38)
    bg.fill([(366, 900), (380, 700), (450, 618), (540, 598), (630, 618), (700, 700), (714, 900), (690, 808), (668, 860), (640, 790),
             (604, 846), (574, 778), (540, 836), (506, 778), (476, 846), (440, 790), (412, 860), (390, 808)], HAIR, smooth=False)
    bg.fill([(368, 800), (398, 800), (400, 1000), (392, 1200), (330, 1300), (350, 1000)], HAIR)
    bg.fill(mirror([(368, 800), (398, 800), (400, 1000), (392, 1200), (330, 1300), (350, 1000)]), HAIR)
    for i in range(10): bg.stroke([(400 + i * 30, 640 + abs(i - 4.5) * 8), (390 + i * 32, 760), (392 + i * 31, 830)], 1.6, (74, 50, 40) if lan else (54, 58, 80))
    pcs['bangs'] = (bg, dict(rim_rgb=RIM))
    return pcs


@piece_set
def haru_lantern():
    cv = background((8, 7, 9), (64, 32, 16), 31)
    return cv, haru_face_pieces('lantern')


@piece_set
def haru_moon():
    cv = background((14, 16, 32), (30, 32, 52), 81)
    glow(cv, 700, 0, 600, (140, 150, 210), 0.45)
    return cv, haru_face_pieces('moon')


@piece_set
def hands():
    """n12: her hands shaking on the counter"""
    cv = background((8, 7, 9), (40, 22, 14), 91)
    pcs = {}
    ct = Layer(900)
    ct.fill([(-20, 1200), (1100, 1160), (1100, 1960), (-20, 1960)], (96, 64, 40), smooth=False)
    ct.fill([(-20, 1200), (1100, 1160), (1100, 1200), (-20, 1240)], (124, 86, 54), smooth=False)
    for i in range(14):
        r = R(910 + i); y = 1260 + i * 50; ct.stroke([(-20, y + r.uniform(-8, 8)), (500, y + r.uniform(-10, 10)), (1100, y - 30 + r.uniform(-8, 8))], 2, (70, 44, 28))
    ct.vgrad(1160, 1960, (1.25, 1.1, 0.95), (0.6, 0.5, 0.45))
    pcs['counter'] = (ct, dict(rim_rgb=(130, 96, 66)))
    for side in (-1, 1):
        h = Layer(920 + side)                                        # a hand gripping the edge, the yellow cuff
        cx = 540 + side * 220
        h.capsule((cx + side * 160, 1960), (cx + side * 40, 1420), 90, 80, YEL)
        h.stroke([(cx + side * 120, 1450), (cx - side * 40, 1420)], 4, (150, 110, 26))
        h.fill([(cx - 120, 1260), (cx + 120, 1250), (cx + 130, 1380), (cx - 130, 1390)], SKIN_H)
        for k in range(4):
            x = cx - 96 + k * 62; h.capsule((x, 1270), (x + side * 6, 1190), 26, 22, SKIN_H)
        h.capsule((cx - side * 120, 1350), (cx - side * 170, 1290), 26, 20, SKIN_H)
        for k in range(3): x = cx - 66 + k * 62; h.stroke([(x, 1180), (x + 2, 1260)], 1.6, (150, 100, 84))
        h.vgrad(1180, 1420, (1.1, 1.0, 0.9), (0.7, 0.6, 0.56))
        pcs['hand_' + ('l' if side < 0 else 'r')] = (h, dict(rim_rgb=(130, 104, 70)))
    return cv, pcs


@piece_set
def slope():
    """n1: the slope under the moon, Haru very small walking up"""
    cv = background((14, 16, 32), (36, 38, 60), 1)
    glow(cv, 780, 330, 260, (150, 160, 210), 0.55)
    pcs = {}
    m = Layer(2); m.oval(780, 330, 96, 96, (222, 216, 190)); m.shade(oval=(820, 350, 50, 30), k=(0.86, 0.86, 0.9), blur=20)
    pcs['moon'] = (m, dict(rim=1.6, rim_rgb=(200, 196, 180)))
    for i, (x, y, L) in enumerate(((260, 430, 520), (720, 520, 440), (330, 640, 600))):
        c = Layer(60 + i); r = R(90 + i); n = int(L / 46)
        top = [(x - L / 2 + k * L / n, y - r.uniform(24, 44) - 18 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        c.fill(top + [(x + L / 2 + 30, y + 10), (x + L / 2 - 60, y + 26), (x - L / 2 + 40, y + 24), (x - L / 2 - 30, y + 8)], (40, 44, 70))
        for k in range(n + 1):
            px, py = top[k]; rr = r.uniform(26, 40); c.oval(px, py + 6, rr, rr * 0.8, (44, 48, 76))
            c.stroke([(px - rr * 0.8, py + 8), (px - rr * 0.3, py - rr * 0.55), (px + rr * 0.4, py - rr * 0.5), (px + rr * 0.6, py)], 2.0, (110, 116, 156))
        c.vgrad(y - 80, y + 30, (1.35, 1.35, 1.4), (0.75, 0.75, 0.82))
        pcs['cloud%d' % i] = (c, dict(rim_rgb=(74, 78, 108), shadow=(3, 5)))
    w = Layer(3)
    w.fill([(600, 850), (1080, 570), (1080, 1540), (640, 1020)], (86, 84, 92), smooth=False)
    w.fill([(578, 850), (1080, 530), (1080, 630), (606, 884)], (24, 24, 32), smooth=False)
    for i in range(34):
        x = 590 + i * 15; y = 852 - (x - 580) * 0.636
        w.stroke([(x, y + 26), (x + 2, y - 6)], 3, (58, 60, 78), taper=False)
    w.stroke([(578, 850), (1080, 530)], 3, (96, 100, 130), taper=False)
    w.vgrad(600, 1540, (0.7, 0.7, 0.8), (0.4, 0.4, 0.5))
    for i in range(6): w.stroke([(700 + i * 70, 960 - i * 40), (700 + i * 70, 1100 + i * 70)], 2, (60, 58, 66))
    w.hatch([(600, 880), (1080, 620), (1080, 1540), (640, 1020)], angle=-0.4, gap=9, strength=0.2, blur=4)
    pcs['wall'] = (w, dict(rim_rgb=(80, 80, 92)))
    rd = Layer(4); rd.fill([(500, 850), (612, 856), (1080, 1540), (1080, 1960), (190, 1960)], (70, 66, 70), smooth=False)
    rd.vgrad(850, 1960, (0.6, 0.6, 0.7), (1.0, 1.0, 1.0))
    for i in range(60):
        r = R(70 + i); y = r.uniform(900, 1900); x = r.uniform(520 - (y - 850) * 0.3, 640 + (y - 850) * 0.42)
        rd.stroke([(x, y), (x + r.uniform(10, 30) * (y / 1000), y + r.uniform(-2, 2))], 1.6, (46, 44, 50))
    pcs['road'] = (rd, dict(rim_rgb=(80, 80, 92)))
    mo = Layer(5); mo.fill([(-20, 900), (500, 846), (190, 1960), (-20, 1960)], (16, 20, 38), smooth=False)
    for i in range(30):
        r = R(50 + i); y = 950 + i * 32; x = r.uniform(20, 300 - i * 6)
        mo.stroke([(x, y), (x + r.uniform(30, 90), y + r.uniform(-3, 3))], 2.2, (96, 104, 140))
    mo.stroke([(500, 846), (190, 1960)], 4, (52, 54, 66), taper=False)
    pcs['moat'] = (mo, dict(rim_rgb=(70, 72, 96)))
    wl = Layer(6)
    wl.fill([(110, 1260), (128, 1000), (150, 820), (190, 640), (226, 560), (246, 572), (214, 700), (186, 880), (176, 1060), (178, 1262)], (26, 24, 26))
    for a in ((210, 610, 60, 520), (190, 680, 380, 560), (170, 760, -30, 640), (220, 590, 330, 500)):
        wl.stroke([(a[0], a[1]), ((a[0] + a[2]) / 2, a[3] - 40), (a[2], a[3])], 7, (26, 24, 26))
    for i in range(90):
        r = R(200 + i); x0 = r.uniform(-30, 420); y0 = 520 + abs(x0 - 200) * 0.25 + r.uniform(-20, 30); L = r.uniform(300, 640)
        pts = [(x0 + math.sin(k * 0.35 + i * 0.7) * 10 + k * 3, y0 + k * L / 10) for k in range(11)]
        wl.stroke(pts, r.uniform(1.2, 2.4), (30, 44, 42))
        for k in range(2, 11, 2): px, py = pts[k]; wl.stroke([(px, py), (px + r.uniform(-1, 1) * 6, py + 16)], 3.0, (40, 60, 56))
    pcs['willow'] = (wl, dict(cut=False))
    for pose in (1, 2):                                              # Haru from behind, walking (drawn big; anim.py shrinks her)
        h = Layer(8 + pose * 100)
        lx = (0, 14) if pose == 1 else (14, 0)
        h.capsule((728, 1530), (726 - lx[0], 1690 - lx[0]), 18, 15, (34, 36, 50)); h.capsule((788, 1530), (792 + lx[1], 1690 - lx[1]), 18, 15, (34, 36, 50))
        h.fill([(706 - lx[0], 1690 - lx[0]), (744 - lx[0], 1690 - lx[0]), (748 - lx[0], 1712 - lx[0]), (700 - lx[0], 1712 - lx[0])], (20, 18, 20), smooth=False)
        h.fill([(774 + lx[1], 1690 - lx[1]), (812 + lx[1], 1690 - lx[1]), (818 + lx[1], 1712 - lx[1]), (770 + lx[1], 1712 - lx[1])], (20, 18, 20), smooth=False)
        h.fill([(688, 1540), (832, 1540), (840, 1320), (800, 1262), (720, 1262), (680, 1320)], YEL)
        h.oval(760, 1214, 50, 56, HAIR); h.fill([(712, 1220), (808, 1220), (818, 1440), (760, 1460), (702, 1440)], HAIR)
        h.stroke([(696, 1540), (824, 1540)], 4, (130, 96, 20))
        h.vgrad(1200, 1720, (0.7, 0.7, 0.8), (0.5, 0.5, 0.6))
        pcs['haru%d' % pose] = (h, dict(rim_rgb=MOON_RIM))
    f = Layer(9)
    for i in range(70):
        r = R(300 + i); x = r.uniform(-20, 1100) if i % 3 else r.uniform(-20, 260)
        f.stroke([(x, 1960), (x + r.normal(0, 26), 1960 - r.uniform(60, 240))], r.uniform(3, 7), (6, 6, 8))
    pcs['grass'] = (f, dict(cut=False))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
