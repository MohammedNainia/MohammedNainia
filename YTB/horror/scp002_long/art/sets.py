"""Cut-out sets for SCP-002 THE LIVING ROOM (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episode 1.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Every piece carries its own light (the room's lamp pools are baked in), so the animator can move, fade, scale or turn it.
  room         the flat (room.py inside): plate = walls, floor, teeth, drag marks, window; pieces = faces (the faces and hands
               in the skin, fade in/out), figure, curtains, tv, tv_face, books, plant, lamps, bulb, rug, toys, chair,
               beanbag + eye + lid, hatch + wheel
  containment  outside (room.py outside): growth, hatch + wheel, cables, the pair in hazmat, blast door
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import room as RM                                                     # sets the 1920x1080 canvas (through scp001 concepts)
import paper
from paper import Layer, sprite, background, glow, put, R, INK, SS, WS, HS
from folk import Man
_sp = importlib.util.spec_from_file_location('sets001', os.path.join(RM.A1, 'sets.py'))
S1 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S1)  # episode 1's helpers: text_on, stamp, logo, graded
text_on, stamp, logo, graded, at = S1.text_on, S1.stamp, S1.logo, S1.graded, S1.at
FI, FC, FCB, FG = S1.FI, S1.FC, S1.FCB, S1.FG
PAPER, MANILA, MANILA_D, RED = S1.PAPER, S1.MANILA, S1.MANILA_D, S1.RED
ROOT = os.path.join(HERE, 'out', 'sprites')
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces, extra=None):
    """pieces: name -> (Layer, sprite kwargs[, post(im, off)]) or ('img', RGBA at 2x, (ox, oy) at 2x)"""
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


def lit(L):
    """a post step that multiplies a sprite by the light map L (2x, full canvas) under it"""
    def post(im, off):
        ox, oy = int(off[0]), int(off[1]); w, h = im.size
        x0, y0, x1, y1 = max(ox, 0), max(oy, 0), min(ox + w, WS), min(oy + h, HS)
        if x1 <= x0 or y1 <= y0: return
        a = np.asarray(im, np.float32).copy()
        a[y0 - oy:y1 - oy, x0 - ox:x1 - ox, :3] *= L[y0:y1, x0:x1]
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'))
    return post


def record(fn, names, **kw):
    """run a room.py painting; layers whose seed is in names become pieces (in paint order), the rest go on the plate"""
    rec = {}; real_put = RM.put; real_light = RM.light_map
    def fake_put(cv, lay, **k):
        n = names.get(lay.seed)
        if n: rec[n] = (lay, k)
        else: real_put(cv, lay, **k)
    RM.put = fake_put; RM.light_map = lambda cv, lights, ambient=0.38: None
    try: cv = fn(**kw)
    finally: RM.put = real_put; RM.light_map = real_light
    return cv, rec


def diff_piece(a, b, gain=1 / 14.0):
    """what b has that a does not, as an RGBA sprite at 2x (for the faces and hands that push out of the walls)"""
    d = np.abs(b - a).max(-1); m = np.clip(d * gain, 0, 1)
    m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    rgba = np.dstack([np.clip(b, 0, 255), m * 255]).astype('uint8')
    return Image.fromarray(rgba, 'RGBA')


# ================================================================ room
ROOM_PIECES = {53: 'figure', 52: 'curtain_l', 54: 'curtain_r', 60: 'tv', 63: 'tv_face', 62: 'books', 70: 'plant', 80: 'lamp1',
               90: 'rug', 101: 'bear', 102: 'doll', 103: 'ball', 104: 'block', 110: 'chair', 120: 'beanbag', 122: 'bb_eye',
               130: 'lamp2', 140: 'hatch', 142: 'hatch_wheel', 150: 'bulb'}
PIVOTS_ROOM = {'curtain_l': (660, 262), 'curtain_r': (930, 262), 'bulb': (1110, -10), 'hatch_wheel': (1520, 560), 'plant': (1290, 742),
               'lamp1': (560, 820), 'lamp2': (1790, 900), 'ball': (1120, 920), 'doll': (1030, 900), 'bear': (760, 920),
               'chair': (340, 1040), 'beanbag': (1560, 1010), 'bb_eye': (1630, 910), 'tv_face': (1124, 552), 'figure': (780, 500)}
DEPTH_ROOM = {'chair': 1.5, 'beanbag': 1.45, 'bb_eye': 1.45, 'lamp2': 1.35, 'rug': 1.2, 'bear': 1.22, 'doll': 1.22, 'ball': 1.22,
              'block': 1.25, 'hatch': 1.15, 'hatch_wheel': 1.15, 'bulb': 1.05, 'lamp1': 1.05}


@piece_set
def room():
    L = RM.lmap(RM.ROOM_LIGHTS, RM.ROOM_AMB)
    cv0, _ = record(RM.inside, ROOM_PIECES, faces=False)
    cv1, rec = record(RM.inside, ROOM_PIECES, faces=True)
    cv0 *= L; cv1 *= L
    pcs = {'faces': ('img', diff_piece(cv0, cv1), (0, 0))}
    for n, (lay, k) in rec.items(): pcs[n] = (lay, k, lit(L))
    lid = Layer(123); bx, by = 1560, 900; ex_, ey_ = bx + 70, by + 10      # the beanbag's eyelid, shut (drawn over the eye)
    lid.fill([(ex_ - 42, ey_ + 1), (ex_ - 14, ey_ - 17), (ex_ + 16, ey_ - 17), (ex_ + 42, ey_ + 1), (ex_ + 14, ey_ + 13), (ex_ - 14, ey_ + 13)], (166, 106, 96))
    lid.stroke([(ex_ - 40, ey_), (ex_, ey_ + 6), (ex_ + 40, ey_)], 2.0, (60, 28, 30))
    for i in range(9): lid.stroke([(ex_ - 30 + i * 7.5, ey_ + 3 + abs(i - 4) * 0.6), (ex_ - 32 + i * 7.5, ey_ + 11 + abs(i - 4) * 0.6)], 1.0, (30, 20, 20))
    pcs['bb_lid'] = (lid, dict(shadow=None, cut=False, wash=0.02, pool=0), lit(L))
    nb = Layer(160)                                                      # an ordinary armchair, same place (for the match cut)
    ax, ay = 340, 640
    nb.fill([(ax - 160, ay - 170), (ax + 160, ay - 170), (ax + 172, ay + 170), (ax - 172, ay + 170)], (96, 110, 92))
    nb.fill([(ax - 170, ay + 150), (ax + 170, ay + 150), (ax + 182, ay + 260), (ax - 182, ay + 260)], (110, 124, 104))
    for k in (-1, 1):
        nb.fill([(ax + k * 150, ay + 40), (ax + k * 200, ay + 40), (ax + k * 200, ay + 250), (ax + k * 150, ay + 250)], (104, 118, 98))
        nb.capsule((ax + k * 160, ay + 260), (ax + k * 164, ay + 390), 9, 7, (70, 50, 36))
    for y in (ay - 90, ay - 10, ay + 70): nb.stroke([(ax - 140, y), (ax + 140, y)], 1.2, (70, 80, 66))
    nb.shade(pts=[(ax - 200, ay + 40), (ax - 60, ay + 40), (ax - 60, ay + 420), (ax - 200, ay + 420)], k=(0.7, 0.68, 0.72), blur=30)
    pcs['x_chair_normal'] = (nb, dict(rim_rgb=(90, 70, 60), shadow=(8, 12)), lit(L))
    return cv0, pcs, dict(pivots=PIVOTS_ROOM, depth=DEPTH_ROOM, lights=RM.ROOM_LIGHTS)


# ================================================================ containment
OUT_PIECES = {220: 'growth', 230: 'hatch', 232: 'hatch_wheel', 240: 'cables', 250: 'pair'}


@piece_set
def containment():
    L = RM.lmap(RM.OUT_LIGHTS, RM.OUT_AMB)
    cv, rec = record(RM.outside, OUT_PIECES); cv *= L
    pcs = {n: (lay, k, lit(L)) for n, (lay, k) in rec.items()}
    dr = Layer(260)                                                     # the blast door: slides down over the doorway
    dr.fill([(30, 110), (310, 110), (310, 762), (30, 762)], (88, 88, 84), smooth=False)
    for y in range(150, 760, 70): dr.stroke([(40, y), (300, y)], 3, (60, 60, 58), taper=False)
    for i in range(9): dr.fill([(30 + i * 31, 700), (46 + i * 31, 700), (61 + i * 31, 760), (45 + i * 31, 760)], (30, 30, 30) if i % 2 else (210, 170, 40), smooth=False)
    dr.shade(pts=[(30, 110), (310, 110), (310, 300), (30, 300)], k=(0.7, 0.7, 0.72), blur=40)
    pcs['door'] = (dr, dict(rim_rgb=(60, 60, 58), shadow=(4, 8)), lit(L))
    al = Layer(261); al.oval(170, 60, 26, 18, (230, 40, 30)); al.fill([(140, 60), (200, 60), (204, 80), (136, 80)], (60, 60, 60), smooth=False)
    pcs['alarm'] = (al, dict(rim_rgb=(60, 60, 58), shadow=(2, 4)))
    piv = {'growth': (1060, 800), 'hatch_wheel': (1010, 560), 'pair': (630, 900), 'door': (170, 110)}
    return cv, pcs, dict(pivots=piv, depth={'pair': 1.4, 'cables': 1.2})



# ================================================================ helpers for people and night skies
def person(x, y, k, seed, extra=None, rim=(170, 160, 150), **pose):
    """a folk puppet as a piece; extra(layer, joints) draws what it holds"""
    l = Layer(seed); m = Man(x, y, k, **pose); m.draw(l)
    if extra: extra(l, m.J())
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


SOLDIER = dict(shirt=(92, 96, 98), shirt_d=(66, 70, 72), pants=(84, 88, 90), pants_d=(60, 62, 64), boots=(30, 28, 28), hair='helmet', hair_c=(70, 76, 72))
HAZMAT = dict(shirt=(210, 206, 188), shirt_d=(160, 156, 140), pants=(210, 206, 188), pants_d=(160, 156, 140), boots=(200, 170, 40), hair='hood', hair_c=(210, 206, 188), collar=False)
VILLAGER = [dict(shirt=(120, 96, 70), shirt_d=(90, 70, 50), pants=(70, 64, 56), pants_d=(50, 46, 40), hair='short', hair_c=(40, 32, 28)),
            dict(shirt=(150, 140, 120), shirt_d=(110, 100, 84), pants=(60, 56, 50), pants_d=(44, 40, 36), hair='bald', beard=(200, 196, 186)),
            dict(shirt=(80, 90, 110), shirt_d=(56, 64, 80), pants=(76, 70, 60), pants_d=(54, 50, 42), hair='short', hair_c=(90, 70, 50))]


def rifle(l, J, side='r'):
    wx, wy = J['wr_' + side]; l.stroke([(wx - 20, wy + 30), (wx + 26, wy - 70)], 6, (40, 34, 30), taper=False); l.stroke([(wx + 20, wy - 58), (wx + 30, wy - 96)], 3, (30, 30, 32), taper=False)


def hills(cv, seed, rows, top_rgb, bot_rgb, terraces=True):
    """rolling hills in rows from far (light) to near (dark), with terrace lines like the north of Portugal"""
    r = R(seed)
    for i, (y, amp) in enumerate(rows):
        t = i / max(1, len(rows) - 1); col = tuple(int(a + (b - a) * t) for a, b in zip(top_rgb, bot_rgb))
        l = Layer(seed + i); ph = r.uniform(0, 6)
        pts = [(-20, 1100)] + [(x, y - amp * (0.5 + 0.5 * math.sin(x / 260 + ph)) - amp * 0.3 * math.sin(x / 90 + ph * 2)) for x in range(-20, 1960, 60)] + [(1940, 1100)]
        l.fill(pts, col, smooth=False)
        if terraces:
            for j in range(1, 6):
                l.stroke([(x, y - amp * (0.5 + 0.5 * math.sin(x / 260 + ph)) + j * 26 - amp * 0.3 * math.sin(x / 90 + ph * 2) * (1 - j / 6)) for x in range(-20, 1960, 60)], 1.4,
                         tuple(max(0, c - 14) for c in col), taper=False)
        put(cv, l, shadow=None, rim_rgb=tuple(min(255, c + 30) for c in col), wash=0.08, pool=0.1)


# ================================================================ crater: night hills of northern Portugal
@piece_set
def crater():
    import concepts as C
    cv = C.sky((8, 12, 30), (40, 44, 70), 301, stars=260)
    hills(cv, 310, [(560, 70), (650, 90)], (44, 50, 74), (34, 38, 52))
    vl = Layer(320); r = R(320)                                         # the village on the far hill: roofs, a church tower
    for i in range(14):
        x = 1300 + i * 34 + r.uniform(-8, 8); y = 556 - 30 * math.sin((x - 1300) / 200) + r.uniform(-6, 6)
        vl.fill([(x - 14, y), (x + 14, y), (x + 14, y - 16), (x, y - 26), (x - 14, y - 16)], (28, 30, 42), smooth=False)
    vl.fill([(1500, 540), (1516, 540), (1516, 470), (1508, 456), (1500, 470)], (28, 30, 42), smooth=False)
    put(cv, vl, shadow=None, rim_rgb=(60, 62, 80), wash=0.03, pool=0)
    hills(cv, 330, [(800, 110)], (30, 34, 34), (30, 34, 34))
    pcs = {}
    wl = Layer(321); r = R(321)                                         # village windows (the anim makes them flicker, or go dark)
    for i in range(14):
        if r.random() < 0.6:
            x = 1300 + i * 34; y = 556 - 30 * math.sin((x - 1300) / 200) - 8
            wl.fill([(x - 3, y), (x + 3, y), (x + 3, y - 6), (x - 3, y - 6)], (255, 214, 130), smooth=False)
    pcs['village_lights'] = (wl, dict(shadow=None, cut=False, wash=0, pool=0))
    mt = Layer(340)                                                     # the falling star: a white-hot head and a long fire tail
    hx, hy, ang = 1100, 300, math.radians(28)
    for k, (w, c, L) in enumerate(((44, (200, 70, 30), 900), (26, (255, 150, 60), 700), (12, (255, 240, 200), 420))):
        mt.stroke([(hx - L * math.cos(ang), hy - L * math.sin(ang)), (hx - L * 0.5 * math.cos(ang), hy - L * 0.5 * math.sin(ang)), (hx, hy)], w, c, taper=False)
    mt.oval(hx, hy, 26, 26, (255, 250, 230))
    pcs['meteor'] = (mt, dict(shadow=None, cut=False, wash=0.02, pool=0))
    cx, cy = 1100, 860
    cr = Layer(360); r = R(360)                                         # the crater rim, a dark pit
    cr.fill([(cx - 420, cy + 120), (cx - 330, cy - 20), (cx - 210, cy - 60), (cx + 210, cy - 60), (cx + 330, cy - 20), (cx + 420, cy + 120)], (46, 40, 36))
    cr.fill([(cx - 230, cy - 20), (cx - 100, cy - 60), (cx + 100, cy - 60), (cx + 230, cy - 20), (cx + 140, cy + 30), (cx - 140, cy + 30)], (14, 12, 12))
    pcs['crater'] = (cr, dict(rim_rgb=(90, 80, 74), shadow=(6, 10)))
    fl = Layer(350)                                                     # the flesh, bulging up out of the split shell (a vein pulses in the anim)
    fl.fill([(cx - 150, cy - 10), (cx - 120, cy - 130), (cx - 40, cy - 190), (cx + 50, cy - 186), (cx + 130, cy - 120), (cx + 150, cy - 10)], RM.FLESH)
    RM.veins(fl, [(cx - 140, cy - 14), (cx - 110, cy - 126), (cx, cy - 184), (cx + 120, cy - 120), (cx + 140, cy - 14)], 16, 351, w=3.0)
    fl.light(oval=(cx - 40, cy - 130, 60, 40), k=(1.3, 1.18, 1.12), blur=14)
    fl.shade(oval=(cx + 60, cy - 30, 80, 40), k=(0.6, 0.55, 0.58), blur=16)
    r2 = R(352)
    for _ in range(30): x = cx + r2.uniform(-110, 110); y = cy - r2.uniform(40, 170); fl.stroke([(x, y), (x + 5, y + 2)], 1.0, (240, 210, 200))
    pcs['flesh'] = (fl, dict(rim_rgb=(120, 70, 66), shadow=(3, 5)))
    rk = Layer(361)                                                     # the rock shell, cracked in two halves, lying open
    for k in (-1, 1):
        sh = [(cx + k * 130, cy - 40), (cx + k * 150, cy - 170), (cx + k * 230, cy - 200), (cx + k * 300, cy - 120), (cx + k * 300, cy - 10), (cx + k * 220, cy + 40), (cx + k * 150, cy + 20)]
        rk.fill(sh, (84, 78, 72), smooth=False)
        for _ in range(6):
            x0 = cx + k * r.uniform(170, 280); y0 = cy + r.uniform(-170, 0); rk.stroke([(x0, y0), (x0 + k * r.uniform(10, 40), y0 + r.uniform(10, 40))], 2, (40, 36, 34))
        rk.shade(pts=[(cx + k * 130, cy - 40), (cx + k * 150, cy - 170), (cx + k * 200, cy - 60)], k=(0.55, 0.55, 0.58), blur=16)
    pcs['shell'] = (rk, dict(rim_rgb=(110, 100, 94), shadow=(5, 8)))
    sm = Layer(370); r = R(370)
    for _ in range(18): x, y, s_ = cx + r.uniform(-260, 260), cy - r.uniform(120, 420), r.uniform(40, 110); sm.oval(x, y, s_, s_ * 0.7, (90, 90, 96))
    pcs['smoke'] = (sm, dict(shadow=None, cut=False, wash=0.1, pool=0.3))
    def lantern_hand(l, J):
        wx, wy = J['wr_l']; l.stroke([(wx, wy + 4), (wx, wy + 30)], 2, (60, 50, 40)); l.fill([(wx - 14, wy + 30), (wx + 14, wy + 30), (wx + 12, wy + 62), (wx - 12, wy + 62)], (255, 210, 120), smooth=False)
        l.stroke([(wx - 14, wy + 30), (wx + 14, wy + 30)], 3, (50, 40, 34), taper=False); l.stroke([(wx - 12, wy + 62), (wx + 12, wy + 62)], 3, (50, 40, 34), taper=False)
    pcs['farmer'] = person(420, 560, 0.34, 380, lantern_hand, shirt=(110, 90, 66), shirt_d=(80, 64, 46), pants=(64, 58, 50), pants_d=(46, 42, 36),
                           hair='short', hair_c=(60, 50, 40), beard=(90, 80, 70), face='afraid', look=(0.8, 0.2), sh_l=24, el_l=-30, hand_l='grip', sh_r=-20)
    return cv, pcs, dict(pivots={'meteor': (1100, 300), 'flesh': (1100, 860), 'farmer': (420, 900)}, depth={'crater': 1.25, 'flesh': 1.25, 'shell': 1.25, 'farmer': 1.35, 'smoke': 1.2})


# ================================================================ village: dusk, the crate, Mulhausen
@piece_set
def village():
    cv = background((150, 96, 80), (60, 50, 64), 401, blotch=0.1)
    glow(cv, 1500, 560, 400, (255, 150, 90), 0.4)
    hills(cv, 410, [(600, 60)], (70, 60, 70), (70, 60, 70), terraces=False)
    hs = Layer(420); r = R(420); wins = []                              # stone houses with tiled roofs, in two rows
    for i, (x, y, w, h) in enumerate(((120, 640, 180, 150), (330, 620, 150, 170), (520, 650, 200, 140), (1320, 640, 170, 160), (1520, 620, 200, 180), (1740, 650, 160, 140),
                                      (60, 760, 220, 180), (1600, 780, 240, 190))):
        hs.fill([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], (120 + r.integers(-14, 14), 110, 100), smooth=False)
        hs.fill([(x - 14, y - h), (x + w + 14, y - h), (x + w / 2, y - h - 70)], (140, 70, 50), smooth=False)
        for j in range(int(w / 40)): hs.stroke([(x + 20 + j * 40, y - 10), (x + 20 + j * 40, y - h + 10)], 0.8, (90, 84, 78), taper=False)
        hs.fill([(x + w / 2 - 16, y), (x + w / 2 + 16, y), (x + w / 2 + 16, y - 50), (x + w / 2 - 16, y - 50)], (60, 44, 36), smooth=False)
        for wx in (x + 24, x + w - 48):
            hs.fill([(wx, y - h + 30), (wx + 24, y - h + 30), (wx + 24, y - h + 58), (wx, y - h + 58)], (30, 26, 28), smooth=False); wins.append((wx, y - h + 30))
    put(cv, hs, rim_rgb=(170, 150, 130), shadow=(4, 6), wash=0.08)
    gd = Layer(430); gd.fill([(-20, 700), (1940, 680), (1940, 1100), (-20, 1100)], (96, 84, 70), smooth=False); gd.vgrad(680, 1080, 0.9, 0.6)
    put(cv, gd, shadow=None, cut=False, wash=0.1, pool=0)
    cv[:] = cv  # (houses in the second row are drawn by the pieces' depth)
    pcs = {}
    for i, (wx, wy) in enumerate(wins):                                 # each lit window is a piece, so they can go dark one by one
        w_ = Layer(440 + i); w_.fill([(wx, wy), (wx + 24, wy), (wx + 24, wy + 28), (wx, wy + 28)], (255, 206, 120), smooth=False)
        w_.stroke([(wx + 12, wy), (wx + 12, wy + 28)], 1.4, (120, 90, 60), taper=False)
        pcs[f'win_{i}'] = (w_, dict(shadow=None, cut=False, wash=0.02, pool=0))
    ct = Layer(470); cx, cy = 960, 860                                  # the crate: a steel shipping box, a ramp, a door
    ct.fill([(cx - 300, cy), (cx + 300, cy), (cx + 300, cy - 360), (cx - 300, cy - 360)], (80, 96, 84), smooth=False)
    for i in range(13): ct.stroke([(cx - 280 + i * 46, cy - 10), (cx - 280 + i * 46, cy - 350)], 4, (62, 76, 66), taper=False)
    ct.fill([(cx - 300, cy - 360), (cx + 300, cy - 360), (cx + 300, cy - 330), (cx - 300, cy - 330)], (60, 72, 64), smooth=False)
    ct.fill([(cx - 90, cy), (cx + 90, cy), (cx + 120, cy + 80), (cx - 120, cy + 80)], (110, 100, 86), smooth=False)
    pcs['crate'] = (ct, dict(rim_rgb=(150, 160, 150), shadow=(8, 12)))
    def post_crate(im, off): text_on(im, off, 960 + 180, 860 - 300, 'SCP', FI, 40, (210, 200, 170))
    pcs['crate'] = pcs['crate'] + (post_crate,)
    dr = Layer(471); dr.fill([(cx - 80, cy), (cx + 80, cy), (cx + 80, cy - 220), (cx - 80, cy - 220)], (54, 64, 58), smooth=False)
    dr.stroke([(cx + 60, cy - 120), (cx + 60, cy - 90)], 6, (180, 170, 140), taper=False)
    pcs['crate_door'] = (dr, dict(rim_rgb=(120, 130, 120), shadow=(2, 3)))
    def officer_cap(l, J):
        k = 0.3; hx, hy = J['neck'][0], J['neck'][1] - 150 * k
        l.fill([(hx - 112 * k, hy - 96 * k), (hx - 150 * k, hy - 196 * k), (hx + 150 * k, hy - 196 * k), (hx + 112 * k, hy - 96 * k)], (88, 84, 68), smooth=False)
        l.fill([(hx - 114 * k, hy - 96 * k), (hx + 114 * k, hy - 96 * k), (hx + 114 * k, hy - 124 * k), (hx - 114 * k, hy - 124 * k)], (40, 36, 30), smooth=False)
        l.stroke([(hx - 110 * k, hy - 86 * k), (hx, hy - 70 * k), (hx + 110 * k, hy - 86 * k)], 12 * k, (20, 18, 16))
        l.oval(hx, hy - 150 * k, 14 * k, 12 * k, (200, 170, 80))
    pcs['mulhausen'] = person(560, 640, 0.3, 480, officer_cap, **{**SOLDIER, 'hair': 'short', 'hair_c': (150, 146, 140), 'face': 'stern', 'shirt': (110, 104, 86),
                                                                  'shirt_d': (80, 76, 62), 'look': (0.5, 0.1)})
    for i, x in enumerate((1260, 1380, 1500)):
        pcs[f'soldier_{i}'] = person(x, 660, 0.28, 490 + i, rifle, **SOLDIER, face='blank', sh_r=-20, el_r=-60, look=(-0.6, 0))
    for i, x in enumerate((300, 400)):
        pcs[f'guard_{i}'] = person(x, 700, 0.34, 495 + i, rifle, **SOLDIER, face='blank', sh_r=-20, el_r=-60, look=(0.6, 0))
    for i, v in enumerate(VILLAGER):
        pcs[f'villager_{i}'] = person(760 + i * 80, 690, 0.26, 500 + i, None, **v, face='afraid', look=(0.4, 0))
    tr = Layer(510)                                                     # a lorry at the left edge
    tr.fill([(-20, 900), (-20, 700), (180, 700), (180, 760), (260, 790), (270, 900)], (70, 74, 64), smooth=False)
    for wx in (40, 200): tr.oval(wx, 900, 40, 40, (26, 24, 24))
    pcs['lorry'] = (tr, dict(rim_rgb=(120, 120, 110), shadow=(6, 8)))
    return cv, pcs, dict(pivots={'crate_door': (880, 860)}, depth={'guard_0': 1.3, 'guard_1': 1.3, 'lorry': 1.4, 'crate': 1.1, 'crate_door': 1.1})


# ================================================================ ship: night sea
@piece_set
def ship():
    import concepts as C
    cv = C.sky((6, 10, 22), (30, 40, 60), 601, stars=180); glow(cv, 1500, 200, 60, (240, 240, 220), 0.9); glow(cv, 1500, 200, 220, (180, 190, 220), 0.25)
    sea = Layer(610); sea.fill([(-20, 640), (1940, 640), (1940, 1100), (-20, 1100)], (16, 22, 34), smooth=False); r = R(610)
    for _ in range(160):
        y = r.uniform(650, 1080); x = r.uniform(0, 1920); L = 20 + (y - 640) * 0.2
        sea.stroke([(x, y), (x + L, y)], 1.4, (60, 74, 100) if abs(x - 1500) > 200 else (170, 180, 200), taper=True)
    put(cv, sea, shadow=None, cut=False, wash=0.06, pool=0)
    pcs = {}
    sh = Layer(620); bx, by = 900, 720                                  # a freight ship: hull, bridge, crane, the hold with the crate
    sh.fill([(bx - 560, by - 120), (bx + 520, by - 120), (bx + 600, by - 170), (bx + 560, by + 40), (bx - 520, by + 40), (bx - 600, by - 110)], (34, 30, 32))
    sh.fill([(bx - 560, by - 40), (bx + 560, by - 40), (bx + 540, by), (bx - 540, by)], (90, 30, 30), smooth=False)
    sh.fill([(bx - 500, by - 120), (bx - 340, by - 120), (bx - 340, by - 300), (bx - 500, by - 300)], (48, 46, 50), smooth=False)
    sh.fill([(bx - 520, by - 300), (bx - 320, by - 300), (bx - 330, by - 330), (bx - 510, by - 330)], (40, 38, 42), smooth=False)
    sh.stroke([(bx - 420, by - 330), (bx - 420, by - 420)], 6, (40, 38, 42), taper=False)
    sh.stroke([(bx + 120, by - 120), (bx + 140, by - 460), (bx + 380, by - 300)], 8, (60, 56, 50), smooth=False, taper=False)
    sh.stroke([(bx + 380, by - 300), (bx + 380, by - 200)], 2, (80, 76, 70), taper=False)
    sh.fill([(bx - 220, by - 120), (bx + 360, by - 120), (bx + 360, by - 220), (bx - 220, by - 220)], (60, 72, 64), smooth=False)   # the crate in the hold
    for i in range(12): sh.stroke([(bx - 200 + i * 48, by - 125), (bx - 200 + i * 48, by - 215)], 3, (46, 56, 50), taper=False)
    pcs['ship'] = (sh, dict(rim_rgb=(70, 70, 80), shadow=None))
    pw = Layer(621)
    for i in range(4): pw.oval(bx - 480 + i * 40, by - 250, 7, 7, (255, 200, 120))
    pw.oval(bx + 300, by - 60, 8, 8, (255, 190, 110))
    pcs['portholes'] = (pw, dict(shadow=None, cut=False, wash=0, pool=0))
    for n, y0, col, seed in (('waves_back', 760, (20, 28, 42), 630), ('waves_front', 900, (12, 16, 26), 631)):
        w_ = Layer(seed); r = R(seed)
        pts = [(-200, 1100)] + [(x, y0 + 16 * math.sin(x / 70 + seed) + 8 * math.sin(x / 23)) for x in range(-200, 2140, 30)] + [(2120, 1100)]
        w_.fill(pts, col, smooth=False)
        for x in range(-200, 2140, 90): w_.stroke([(x, y0 + 10 * math.sin(x / 70 + seed)), (x + 40, y0 + 6 + 10 * math.sin(x / 70 + seed))], 2, (90, 110, 140))
        pcs[n] = (w_, dict(shadow=None, rim_rgb=(70, 90, 120), wash=0.04, pool=0))
    dk = Layer(640)                                                     # the dock in the left foreground, with men in hazmat suits
    dk.fill([(-20, 820), (520, 820), (520, 860), (-20, 860)], (60, 50, 44), smooth=False)
    for x in range(20, 520, 90): dk.fill([(x, 860), (x + 20, 860), (x + 20, 1100), (x, 1100)], (40, 34, 30), smooth=False)
    pcs['dock'] = (dk, dict(rim_rgb=(110, 100, 90), shadow=(4, 6)))
    for i, x in enumerate((140, 260, 380)):
        pcs[f'hazmat_{i}'] = person(x, 640, 0.17, 650 + i, None, **HAZMAT, face='blank', sh_r=-150 if i == 1 else -10, el_r=10)
    return cv, pcs, dict(pivots={'ship': (900, 760)}, depth={'waves_back': 1.15, 'waves_front': 1.45, 'dock': 1.4, 'hazmat_0': 1.4, 'hazmat_1': 1.4, 'hazmat_2': 1.4})



# ================================================================ inserts: close-ups that cut between the big shots
@piece_set
def inserts():
    sys.path.insert(0, os.path.join(RM.A1, '..', '..', 'rig')); from puppet import hand
    cv = background((44, 40, 40), (22, 20, 22), 701, blotch=0.2)
    pcs = {}
    g = Layer(710); cx, cy = 960, 560                                   # a Geiger counter in a gloved hand
    g.fill([(cx - 260, cy - 170), (cx + 260, cy - 170), (cx + 270, cy + 190), (cx - 270, cy + 190)], (176, 150, 60))
    g.fill([(cx - 200, cy - 130), (cx + 200, cy - 130), (cx + 200, cy + 70), (cx - 200, cy + 70)], (230, 224, 204), smooth=False)
    for i in range(11):
        a = math.radians(-150 + i * 12); g.stroke([(cx + 160 * math.cos(a), cy + 50 + 160 * math.sin(a)), (cx + 180 * math.cos(a), cy + 50 + 180 * math.sin(a))], 3 if i % 5 else 6, (40, 36, 34), taper=False)
    g.stroke([(cx + 170 * math.cos(math.radians(t)), cy + 50 + 170 * math.sin(math.radians(t))) for t in range(-150, -20, 5)], 2, (40, 36, 34), taper=False)
    g.stroke([(cx + 175 * math.cos(math.radians(t)), cy + 50 + 175 * math.sin(math.radians(t))) for t in range(-50, -28, 3)], 8, (200, 40, 30), taper=False)
    for k in (-1, 1): g.oval(cx + k * 150, cy + 130, 22, 22, (60, 56, 50))
    g.capsule((cx + 270, cy), (cx + 420, cy + 60), 30, 26, (60, 58, 56))                       # the probe cable
    def post_g(im, off): text_on(im, off, cx, cy - 90, 'mR/h', FCB, 30, (40, 36, 34)); text_on(im, off, cx, cy + 150, 'CD V-700', FCB, 26, (60, 50, 20))
    pcs['geiger'] = (g, dict(rim_rgb=(200, 180, 110), shadow=(10, 16)), post_g)
    nd = Layer(711); nd.stroke([(cx, cy + 50), (cx, cy - 110)], 5, (20, 18, 18)); nd.oval(cx, cy + 50, 14, 14, (20, 18, 18))
    pcs['geiger_needle'] = (nd, dict(rim_rgb=(80, 70, 60), shadow=(3, 5)))
    hd = Layer(712)                                                     # the gloved hand under it
    hd.capsule((cx - 140, cy + 560), (cx - 60, cy + 250), 110, 90, (60, 62, 58))
    for f in range(4): hd.capsule((cx - 180 + f * 70, cy + 230), (cx - 170 + f * 70, cy + 150), 34, 30, (66, 68, 64))
    pcs['geiger_hand'] = (hd, dict(rim_rgb=(110, 110, 100), shadow=(8, 12)))
    hc = Layer(720)                                                     # the hatch, close: iron, rivets, flesh grown over the rim
    hc.oval(cx, cy, 470, 470, RM.FLESH); RM.veins(hc, [(cx + 470 * math.cos(t), cy + 470 * math.sin(t)) for t in np.linspace(0, 6.2, 24)], 30, 721, w=4)
    hc.oval(cx, cy, 400, 400, (70, 68, 66)); hc.oval(cx, cy, 340, 340, (98, 94, 88))
    for a in np.linspace(0, 2 * math.pi, 28, endpoint=False): hc.oval(cx + 370 * math.cos(a), cy + 370 * math.sin(a), 10, 10, (140, 134, 124))
    for a in np.linspace(0.2, 6.0, 14): hc.stroke([(cx + 470 * math.cos(a), cy + 470 * math.sin(a)), (cx + 395 * math.cos(a + 0.03), cy + 395 * math.sin(a + 0.03))], 12, RM.FLESH_L)
    r = R(722)
    for i in range(9):
        sx = cx + r.uniform(-200, 160); sy = cy + r.uniform(-250, 150)
        for j in range(4): hc.stroke([(sx + j * 14, sy), (sx + j * 14 + 10, sy + 60), (sx + j * 14 + 6, sy + 130)], 1.6, (150, 134, 126))
    hc.shade(oval=(cx + 120, cy + 120, 300, 300), k=(0.62, 0.6, 0.62), blur=60)
    pcs['hatchc'] = (hc, dict(rim_rgb=(110, 70, 66), shadow=(8, 12)))
    hw = Layer(723)
    hw.stroke([(cx + 220 * math.cos(t), cy + 220 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], 26, (56, 52, 50), taper=False)
    for a in np.linspace(0, math.pi, 3, endpoint=False): hw.stroke([(cx + 220 * math.cos(a), cy + 220 * math.sin(a)), (cx - 220 * math.cos(a), cy - 220 * math.sin(a))], 22, (56, 52, 50), taper=False)
    hw.oval(cx, cy, 40, 40, (40, 38, 36)); hw.light(oval=(cx - 80, cy - 80, 160, 160), k=(1.2, 1.2, 1.2), blur=40)
    pcs['hatchc_wheel'] = (hw, dict(rim_rgb=(90, 86, 80), shadow=(6, 10)))
    dn = Layer(730)                                                     # a DNA test sheet: lanes of bands; every lane a different person
    dn.fill([(560, 90), (1360, 80), (1370, 1000), (570, 1010)], PAPER, smooth=False)
    dn.fill([(620, 200), (1310, 196), (1312, 960), (622, 964)], (30, 34, 44), smooth=False)
    def post_dn(im, off): text_on(im, off, 960, 140, 'SCP-002  /  FURNISHINGS  /  DNA', FCB, 30, (40, 36, 34))
    pcs['dna'] = (dn, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), post_dn)
    for ln in range(6):
        l_ = Layer(731 + ln); r = R(731 + ln); x = 680 + ln * 108
        for _ in range(16):
            y = r.uniform(240, 930); l_.fill([(x, y), (x + 70, y), (x + 70, y + r.uniform(4, 12)), (x, y + 8)], (120, 220, 170) if ln % 2 else (230, 150, 200), smooth=False)
        def post_ln(im, off, ln=ln, x=x): text_on(im, off, x + 35, 220, ['CHAIR', 'RUG', 'LAMP', 'TV', 'BOOK', 'TOY'][ln], FCB, 18, (200, 200, 200))
        pcs[f'dna_{ln}'] = (l_, dict(shadow=None, cut=False, wash=0.02, pool=0), post_ln)
    rt = Layer(740); rx, ry = 960, 900                                  # a lab rat (shown on the room floor)
    rt.oval(rx, ry, 46, 24, (200, 196, 190)); rt.oval(rx + 46, ry - 4, 22, 16, (206, 200, 194)); rt.oval(rx + 36, ry - 20, 9, 9, (226, 170, 170))
    rt.dot(rx + 56, ry - 8, 2.4, (200, 40, 40)); rt.oval(rx + 67, ry - 2, 3, 3, (230, 150, 150))
    rt.stroke([(rx - 44, ry + 4), (rx - 90, ry + 20), (rx - 130, ry + 6)], 3, (220, 170, 170))
    for d in (-24, 10, 30): rt.stroke([(rx + d, ry + 18), (rx + d + 4, ry + 28)], 4, (226, 170, 170))
    for k in (-1, 1): rt.stroke([(rx + 64, ry - 2), (rx + 90, ry - 2 + k * 8)], 0.8, (240, 240, 240))
    pcs['rat'] = (rt, dict(rim_rgb=(150, 140, 130), shadow=(3, 5)))
    ap = Layer(741); ax, ay = 1400, 760                                 # an ape sitting at the hatch, calm
    ap.oval(ax, ay, 70, 90, (54, 44, 38)); ap.oval(ax, ay - 110, 44, 44, (54, 44, 38)); ap.oval(ax, ay - 100, 28, 24, (150, 120, 100))
    for k in (-1, 1):
        ap.oval(ax + k * 44, ay - 116, 10, 12, (150, 120, 100)); ap.capsule((ax + k * 60, ay - 40), (ax + k * 70, ay + 90), 18, 14, (54, 44, 38))
        ap.dot(ax + k * 12, ay - 112, 3.4, INK); ap.oval(ax + k * 40, ay + 90, 30, 16, (54, 44, 38))
    ap.stroke([(ax - 12, ay - 88), (ax + 12, ay - 88)], 1.6, (60, 40, 34))
    pcs['ape'] = (ap, dict(rim_rgb=(110, 100, 90), shadow=(5, 8)))
    gu = Layer(742); gx, gy = 960, 860                                  # a covered body on a gurney
    gu.fill([(gx - 300, gy - 40), (gx + 300, gy - 40), (gx + 300, gy - 10), (gx - 300, gy - 10)], (150, 150, 156), smooth=False)
    for k in (-1, 1): gu.stroke([(gx + k * 250, gy - 10), (gx + k * 250, gy + 110)], 6, (110, 110, 116), taper=False); gu.oval(gx + k * 250, gy + 120, 14, 14, (40, 40, 40))
    gu.fill([(gx - 300, gy - 40), (gx - 260, gy - 110), (gx - 180, gy - 130), (gx - 120, gy - 96), (gx + 60, gy - 100), (gx + 220, gy - 90), (gx + 300, gy - 60), (gx + 310, gy - 30)], (220, 220, 214))
    gu.shade(pts=[(gx - 300, gy - 60), (gx + 310, gy - 60), (gx + 310, gy - 30), (gx - 300, gy - 30)], k=(0.75, 0.75, 0.8), blur=10)
    pcs['gurney'] = (gu, dict(rim_rgb=(170, 170, 170), shadow=(6, 10)))
    pw = Layer(750)                                                     # the power panel: CHARGING, a bar that creeps
    pw.fill([(560, 300), (1360, 300), (1360, 780), (560, 780)], (60, 64, 66), smooth=False)
    pw.fill([(620, 520), (1300, 520), (1300, 600), (620, 600)], (20, 22, 22), smooth=False)
    for i in range(4): pw.oval(660 + i * 60, 700, 14, 14, (120, 200, 120) if i < 3 else (200, 60, 40))
    def post_pw(im, off): text_on(im, off, 960, 400, 'SCP-002  POWER SUPPLY', FCB, 36, (200, 210, 200)); text_on(im, off, 960, 470, 'MODE: CHARGING', FCB, 30, (140, 220, 140))
    pcs['panel'] = (pw, dict(rim_rgb=(110, 116, 118), shadow=(8, 12)), post_pw)
    pb = Layer(751); pb.fill([(626, 526), (1294, 526), (1294, 594), (626, 594)], (120, 220, 120), smooth=False)
    pcs['panel_bar'] = (pb, dict(shadow=None, cut=False, wash=0.04, pool=0))
    GL, GLD, SUIT = (214, 190, 90), (160, 138, 56), (210, 206, 188)
    for nm, side, seed in (('glove_l', 1, 760), ('glove_r', -1, 761)):  # two gloved hands, gripping each other
        gl = Layer(seed); X = lambda x: 960 + side * (x - 960)
        gl.capsule((X(-120), 700), (X(640), 610), 130, 112, SUIT)                     # the hazmat sleeve
        for t in np.linspace(0.1, 0.9, 6): gl.stroke([(X(-120 + 760 * t), 590 - 90 * t + 10), (X(-120 + 760 * t) + side * 30, 790 - 90 * t)], 2, (170, 166, 150))
        gl.fill([(X(620), 500), (X(700), 470), (X(860), 490), (X(940), 560), (X(930), 680), (X(820), 730), (X(680), 720), (X(620), 640)], GL)   # the glove
        gl.fill([(X(610), 490), (X(660), 486), (X(670), 740), (X(612), 744)], GLD, smooth=False)                                               # the cuff
        y0 = 500 if side > 0 else 520
        for f in range(4):                                                             # four fingers curled over the other hand
            a = (X(900), y0 + f * 52); b = (X(1010), y0 + 14 + f * 52); c = (X(1040), y0 + 50 + f * 52)
            gl.capsule(a, b, 30, 26, GL); gl.capsule(b, c, 26, 22, GL)
            gl.stroke([b, (b[0] + side * 4, b[1] + 22)], 2, GLD)
        gl.capsule((X(760), 480), (X(860), 420), 34, 28, GL)                           # the thumb on top
        gl.shade(pts=[(X(620), 640), (X(940), 640), (X(940), 760), (X(620), 760)], k=(0.72, 0.7, 0.7), blur=30)
        pcs[nm] = (gl, dict(rim_rgb=(160, 150, 120), shadow=(10, 14)))
    return cv, pcs, dict(pivots={'geiger_needle': (960, 610), 'hatchc_wheel': (960, 560), 'glove_l': (640, 610), 'glove_r': (1280, 610)})


# ================================================================ file: the desk, the SCP-002 folder, lists, stamps
@piece_set
def file():
    cv = S1.file()[0]                                                   # episode 1's desk under the lamp, so the two videos match
    pcs = {}
    f = Layer(810)
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.fill([(1000, 460), (1300, 460), (1300, 520), (1000, 520)], (236, 230, 214), smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    def post_f(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220)); text_on(im, off, 1150, 490, 'SCP-002', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72)); text_on(im, off, 760, 880, 'LEVEL 3 AND ABOVE', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_f)
    lg = Layer(811); logo(lg, 760, 470, 90, (110, 84, 52), MANILA); pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))
    c = Layer(820)                                                      # the missing-personnel card (the digit is drawn by the animator)
    c.fill([(660, 220), (1260, 210), (1270, 860), (670, 870)], PAPER, smooth=False)
    c.fill([(760, 380), (1160, 376), (1162, 700), (762, 704)], (30, 26, 26), smooth=False)
    def post_c(im, off): text_on(im, off, 964, 300, 'PERSONNEL MISSING', FI, 54, (150, 16, 20)); text_on(im, off, 964, 790, 'SCP-002  /  SINCE RECOVERY', FCB, 26, (60, 56, 56))
    pcs['counter'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), post_c)
    cb = Layer(830)                                                     # the clipboard (items and ticks are written by the animator)
    cb.fill([(600, 60), (1320, 60), (1330, 1040), (590, 1040)], (130, 92, 56), smooth=False)
    cb.fill([(640, 130), (1280, 126), (1286, 1000), (646, 1004)], PAPER, smooth=False)
    cb.fill([(860, 40), (1060, 40), (1060, 110), (860, 110)], (170, 170, 176), smooth=False)
    for i in range(10): cb.stroke([(690, 300 + i * 66), (1240, 298 + i * 66)], 1.2, (170, 180, 200), taper=False)
    def post_cb(im, off): text_on(im, off, 960, 200, 'SCP-002  NEW FURNISHINGS', FCB, 34, (40, 36, 34)); text_on(im, off, 960, 245, 'logged since recovery', FC, 24, (80, 76, 72))
    pcs['clipboard'] = (cb, dict(rim_rgb=(180, 150, 110), shadow=(10, 14)), post_cb)
    rp = Layer(840)                                                     # the Mulhausen report, two blacked-out sections
    rp.fill([(600, 70), (1320, 60), (1330, 1010), (610, 1020)], PAPER, smooth=False)
    for i in range(14):
        y = 260 + i * 48
        if i not in (4, 5, 6, 9, 10, 11): rp.stroke([(660, y), (660 + R(841 + i).uniform(400, 600), y - 3)], 4, (120, 116, 110), taper=False)
    def post_rp(im, off): text_on(im, off, 966, 140, 'MULHAUSEN REPORT', FI, 56, (40, 36, 34)); text_on(im, off, 966, 200, 'docid 00.023.603', FCB, 26, (90, 86, 82))
    pcs['report'] = (rp, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), post_rp)
    for i, y in enumerate((432, 672)):
        b = Layer(850 + i); b.fill([(650, y - 26), (1280, y - 28), (1282, y + 120), (652, y + 122)], (14, 12, 12), smooth=False)
        def post_b(im, off, y=y): text_on(im, off, 966, y + 48, '[DATA EXPUNGED]', FCB, 34, (240, 236, 230))
        pcs[f'bar_{i}'] = (b, dict(shadow=None, cut=False, wash=0.02, pool=0), post_b)
    ph = Layer(860); px, py = 1500, 520                                 # Mulhausen's photo, clipped on
    ph.fill([(px - 180, py - 230), (px + 180, py - 236), (px + 186, py + 230), (px - 176, py + 236)], (232, 228, 220), smooth=False)
    ph.fill([(px - 150, py - 200), (px + 150, py - 204), (px + 154, py + 160), (px - 146, py + 164)], (80, 80, 82), smooth=False)
    m = Man(px, py - 30, 0.5, **{**SOLDIER, 'hair': 'short', 'hair_c': (150, 146, 140), 'face': 'stern', 'shirt': (110, 104, 86), 'shirt_d': (80, 76, 62)}); m.draw(ph)
    frame = Image.new('L', (WS, HS), 0); ImageDraw.Draw(frame).polygon(paper.sc([(px - 180, py - 230), (px + 180, py - 236), (px + 186, py + 230), (px - 176, py + 236)]), fill=255)
    ph.a = Image.fromarray(np.minimum(np.asarray(ph.a), np.asarray(frame))); RM.clip_ink(ph, [(px - 150, py - 200), (px + 150, py - 204), (px + 154, py + 160), (px - 146, py + 164)])
    bot = Layer(861); bot.fill([(px - 176, py + 160), (px + 186, py + 160), (px + 186, py + 236), (px - 176, py + 236)], (232, 228, 220), smooth=False)
    def post_ph(im, off):
        a = np.asarray(im, np.float32); l_ = a[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
        a[..., :3] = l_[..., None] * np.array([1.02, 1.0, 0.94], np.float32); im.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'))
    pcs['photo'] = (ph, dict(rim_rgb=(200, 196, 190), shadow=(8, 12)), post_ph)
    def post_bot(im, off): text_on(im, off, px, py + 200, 'GEN. MULHAUSEN', FCB, 26, (40, 36, 34))
    pcs['photo_label'] = (bot, dict(shadow=None, cut=False, wash=0.02, pool=0), post_bot)
    for nm, lines, w, h, x, y, rot, rgb in (('st_term', ['TERMINATED'], 420, 120, 1500, 470, -12, RED), ('st_euclid', ['EUCLID'], 360, 130, 1150, 700, 8, (204, 150, 62)),
                                             ('st_incident', ['THE MULHAUSEN', 'INCIDENT'], 700, 260, 960, 540, -6, RED), ('st_title', ['SCP-002', 'THE LIVING ROOM'], 900, 330, 960, 540, -3, RED),
                                             ('st_missing', ['STILL MISSING'], 520, 120, 960, 900, 5, RED)):
        im = stamp(lines, w, h, rgb, rot, seed=len(nm)); pcs[nm] = ('img', im, at(im, x, y))
    for i, (lvl, x) in enumerate((('LEVEL 3', 700), ('LEVEL 4', 1220))):    # clearance badges
        bd = Layer(870 + i); bd.fill([(x - 200, 360), (x + 200, 356), (x + 204, 640), (x - 196, 644)], (226, 222, 212), smooth=False)
        bd.fill([(x - 200, 360), (x + 200, 356), (x + 200, 420), (x - 200, 424)], (150, 16, 20) if i else (180, 120, 40), smooth=False)
        bd.fill([(x - 170, 450), (x - 60, 450), (x - 60, 590), (x - 170, 590)], (120, 120, 124), smooth=False)
        for j in range(3): bd.stroke([(x - 30, 480 + j * 40), (x + 170, 478 + j * 40)], 3, (150, 146, 140), taper=False)
        def post_bd(im, off, lvl=lvl, x=x): text_on(im, off, x, 392, lvl + ' CLEARANCE', FI, 34, (250, 240, 230))
        pcs[f'badge_{i}'] = (bd, dict(rim_rgb=(200, 196, 190), shadow=(6, 10)), post_bd)
    return cv, pcs


if __name__ == '__main__':
    pick = sys.argv[1:] or list(SETS)
    for n in pick:
        print('set', n); out = SETS[n](); save(n, out[0], out[1], out[2] if len(out) > 2 else None)
