"""Cut-out sets for SCP-003 THE BIOLOGICAL MOTHERBOARD (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-2.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The board and the tablet are the Short's designs (motherboard/art/sets.py: tablet(), board()), drawn here at 16:9 through TL.
  boardc   ECU of the board on its tablet: tablet, runes, board, twitching hairs, eyes, the spreading edge, dust, templates
  vault    the containment room: plinth, tablet + board, seven generators (III-IX) with lamps, wall gauge, beacon, guard,
           three white coats, the cut-away of the tablet's insides
  viewers  remote viewing room: four viewers behind a table, eyes shut, electrodes; their pads and the four drawings
  star     the brittle star stage seen from the door: five arms up the walls, a 3 m processor, eyes, the converted walls
  hand     ECU: a gloved hand reaching; a bare hand on the processor; the glove falling; hair traces up the wrist
  gallery  the observation gallery after the breach: nine researchers, the limbs that hold them, the 3 m woman, the stranger
  file     the desk: folder, split card, dial, timeline, charge meter, map, graphs, printout, order, Moose, bars, stamps
  inserts  close-ups: the woman's face, memories, the breaker
  paradise the board's idea of paradise: chitin hills, hair trees, a processor sun; a dog; a housefly
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')
A1 = os.path.join(HOR, 'scp001_long', 'art'); sys.path.insert(0, A1)
import concepts as C                                                   # sets the 1920x1080 canvas
import paper
from paper import Layer, sprite, background, glow, put, R, INK, SS, WS, HS
from folk import Man


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S1 = _load('sets001', os.path.join(A1, 'sets.py'))                     # episode 1's helpers: text_on, stamp, logo, graded, the desk
MB = _load('mb_sets', os.path.join(HOR, 'motherboard', 'art', 'sets.py'))   # the Short's board and tablet
from puppet import hand, limb, SKIN, GLOVE
text_on, stamp, logo, graded, at = S1.text_on, S1.stamp, S1.logo, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
TL, board, mix = MB.TL, MB.board, MB.mix


def tablet(d, runes_only=False):
    """SCP-003-2, the Short's design with hard stone edges: dark slab, a broken corner, a crack, sockets, carved runes all round"""
    if not runes_only:
        d.fill([(200, 700), (880, 690), (900, 1230), (190, 1240)], MB.STONE, smooth=False)
        d.fill([(200, 700), (880, 690), (876, 716), (204, 728)], MB.STONE_L, smooth=False)
        d.fill([(830, 1150), (900, 1132), (900, 1230), (850, 1236)], MB.STONE_D, smooth=False)
        d.stroke([(860, 1100), (830, 1150), (846, 1190), (820, 1236)], 3, (20, 20, 22), smooth=False)
        d.shade([(190, 1150), (900, 1150), (900, 1240), (190, 1240)], k=(0.7, 0.7, 0.74), blur=30)
        r = R(301)
        for j in range(90): d.dot(r.uniform(210, 880), r.uniform(700, 1230), r.uniform(1, 3), (56, 56, 60))
        for (x, y) in ((560, 1236), (330, 1238)): d.fill([(x - 26, y), (x + 26, y), (x + 20, y + 30), (x - 20, y + 30)], (30, 30, 32), smooth=False)
    r = R(302); col = MB.RUNE if runes_only else (34, 34, 36)
    for k in range(52):                                                                         # glyphs round the border, two rows deep at the ends
        t = k / 52
        if t < 0.25: x, y = 232 + 620 * t * 4, 736
        elif t < 0.5: x, y = 856, 750 + 450 * (t - 0.25) * 4
        elif t < 0.75: x, y = 856 - 620 * (t - 0.5) * 4, 1206
        else: x, y = 226, 1196 - 450 * (t - 0.75) * 4
        sx = r.uniform(-3, 3); d.stroke([(x, y - 11), (x + sx, y + 11)], 3.2, col, smooth=False, taper=False)          # an alien glyph: a spine,
        for _ in range(int(r.integers(1, 3))):                                                                         # branches,
            t0 = r.uniform(-8, 8); sd = r.choice([-1, 1])
            d.stroke([(x + sx * (t0 + 11) / 22, y + t0), (x + sd * r.uniform(6, 11), y + t0 + r.uniform(-8, 8))], 2.6, col, smooth=False, taper=False)
        if r.random() < 0.5:                                                                                           # and a hook
            sd = r.choice([-1, 1]); d.stroke([(x, y - 11), (x + sd * 6, y - 15), (x + sd * 10, y - 10)], 2.4, col, taper=False)
        if r.random() < 0.4: d.dot(x + r.uniform(-12, 12), y + r.uniform(-12, 12), 3, col)
CHITIN, CHITIN_D, CHITIN_L, HAIRB, HAIRA, NAIL, NAIL_D = MB.CHITIN, MB.CHITIN_D, MB.CHITIN_L, MB.HAIRB, MB.HAIRA, MB.NAIL, MB.NAIL_D
RED_P = MB.RED_P
STONE, RUNE, OLIVE, STEEL, STEEL_D, CONC, CONC_D, HAZ = MB.STONE, MB.RUNE, MB.OLIVE, MB.STEEL, MB.STEEL_D, MB.CONC, MB.CONC_D, MB.HAZ
ROOT = os.path.join(HERE, 'out', 'sprites')
SETS = {}
BC = (545, 965)                                                        # the centre of the Short's board design
PROC = (543, 983)                                                      # its processor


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


def lmap(lights, ambient=0.38):
    """the light over the whole canvas at 2x: ambient plus pools (x, y, radius, strength, rgb)"""
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32) / SS
    L = np.full((HS, WS, 3), ambient, np.float32)
    for x, y, rad, s, tint in lights:
        L += np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * rad ** 2))[..., None] * s * np.array(tint, np.float32) / 255
    return np.clip(L, 0, 1.25)


def lit(L):
    """a post step that multiplies a sprite by the light map under it"""
    def post(im, off):
        ox, oy = int(off[0]), int(off[1]); w, h = im.size
        x0, y0, x1, y1 = max(ox, 0), max(oy, 0), min(ox + w, WS), min(oy + h, HS)
        if x1 <= x0 or y1 <= y0: return
        a = np.asarray(im, np.float32).copy(); a[y0 - oy:y1 - oy, x0 - ox:x1 - ox, :3] *= L[y0:y1, x0:x1]
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'))
    return post


def chain(post_fn, *more):
    def post(im, off):
        for f in (post_fn,) + more:
            if f: f(im, off)
    return post


def Tb(lay, s, x, y): return TL(lay, s, x, y, BC[0], BC[1])


def eye(l, x, y, r, look=(0, 0)):
    """one of the board's eyes: wet, amber, a slit pupil, a rim of chitin"""
    l.oval(x, y, r * 1.25, r * 0.9, CHITIN_D); l.oval(x, y, r, r * 0.7, (236, 226, 204))
    ix, iy = x + look[0] * r * 0.3, y + look[1] * r * 0.2
    l.oval(ix, iy, r * 0.55, r * 0.55, (196, 132, 36)); l.oval(ix, iy, r * 0.12, r * 0.48, (14, 10, 8))
    l.dot(ix - r * 0.22, iy - r * 0.24, max(1.0, r * 0.1), (255, 255, 255))
    l.stroke([(x - r, y - r * 0.2), (x, y - r * 0.78), (x + r, y - r * 0.2)], max(1.0, r * 0.12), (90, 70, 40))


def arm(l, pts, w0, w1, seed, scales=True):
    """a grown arm of chitin: capsules along pts, nail scales, a hair trace down the spine, finger tips at the end"""
    r = R(seed); n = len(pts) - 1
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        l.capsule(pts[i], pts[i + 1], w0 + (w1 - w0) * t0, w0 + (w1 - w0) * t1, mix(CHITIN, CHITIN_D, 0.15 + 0.6 * t0))
    if scales:
        for i in range(1, n):
            w = w0 + (w1 - w0) * i / n; x, y = pts[i]
            l.oval(x + r.uniform(-w, w) * 0.3, y + r.uniform(-w, w) * 0.3, w * 0.42, w * 0.3, NAIL)
            l.stroke([(x - w * 0.3, y + w * 0.18), (x + w * 0.3, y + w * 0.18)], max(1.0, w * 0.05), NAIL_D)
    l.stroke(pts, max(1.2, w1 * 0.12), HAIRB)
    tx, ty = pts[-1]
    for f in range(4): l.capsule((tx, ty), (tx + r.uniform(-1, 1) * w1 * 2.6, ty + r.uniform(-1, 1) * w1 * 2.6), w1 * 0.4, w1 * 0.22, CHITIN_D)


def curve(p0, p1, bend, n=10, wob=0.0, seed=0):
    """points from p0 to p1 bowed sideways by bend (px), with an optional wobble"""
    r = R(seed); (x0, y0), (x1, y1) = p0, p1; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    out = []
    for i in range(n + 1):
        t = i / n; b = bend * math.sin(math.pi * t) + (wob * r.uniform(-1, 1) if 0 < i < n else 0)
        out.append((x0 + dx * t + nx * b, y0 + dy * t + ny * b))
    return out


def shut(l, m):
    """close a folk puppet's eyes: skin over the eye, a lash line"""
    k = m.k; hx, hy = m.x, m.y - 150 * k
    for sd in (-1, 1):
        ex, ey = hx + sd * 42 * k, hy + 4 * k
        l.oval(ex, ey, 23 * k, 16 * k, m.p['skin'])
        l.stroke([(ex - 22 * k, ey - 2 * k), (ex, ey + 6 * k), (ex + 22 * k, ey - 2 * k)], 3.4 * k + 0.6, (60, 40, 36))


def man(x, y, k, seed, after=None, rim=(170, 160, 150), **pose):
    l = Layer(seed); m = Man(x, y, k, **pose); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


COAT = dict(shirt=(230, 230, 224), shirt_d=(186, 186, 180), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28))
GUARD = dict(shirt=(70, 76, 84), shirt_d=(50, 54, 60), pants=(60, 64, 70), pants_d=(42, 44, 50), boots=(26, 24, 24), hair='short', hair_c=(40, 32, 28))
SUIT = dict(shirt=(26, 26, 30), shirt_d=(14, 14, 16), pants=(26, 26, 30), pants_d=(14, 14, 16), boots=(10, 10, 10), hair='short', hair_c=(20, 18, 18), face='blank')
SCRUB = [dict(shirt=(120, 140, 150), shirt_d=(90, 108, 116), hair='short', hair_c=(60, 44, 32)),
         dict(shirt=(130, 120, 150), shirt_d=(96, 88, 116), hair='long', hair_c=(150, 110, 60), skin=(214, 176, 150)),
         dict(shirt=(120, 140, 150), shirt_d=(90, 108, 116), hair='bald', beard=(120, 110, 100), skin=(170, 128, 100)),
         dict(shirt=(140, 130, 120), shirt_d=(104, 96, 88), hair='long', hair_c=(30, 24, 22), skin=(160, 116, 90))]


# ================================================================ boardc: the board on its tablet, filling the frame
BS, BX, BY = 1.72, 960, 560                                            # design -> canvas for the ECU


def bp(x, y): return (BX + (x - BC[0]) * BS, BY + (y - BC[1]) * BS)


@piece_set
def boardc():
    cv = background((22, 18, 16), (10, 8, 8), 31)
    pcs = {}
    t = Layer(32); tablet(Tb(t, BS, BX, BY)); pcs['tablet'] = (t, dict(rim_rgb=(90, 90, 96), shadow=(10, 16)))
    rn = Layer(33); tablet(Tb(rn, BS, BX, BY), runes_only=True); pcs['runes'] = (rn, dict(shadow=None, cut=False, wash=0, pool=0))
    rg = Layer(34); tablet(Tb(rg, BS, BX, BY), runes_only=True)                                      # the same runes, dead grey
    pcs['runes_grey'] = (rg, dict(shadow=None, cut=False, wash=0, pool=0), lambda im, off: _grey(im))
    sp = Layer(35)                                                                                      # the spreading edge: off the board, over the stone, off the frame
    for k, (a, b, w) in enumerate((((300, 1000), (-200, 1300), 90), ((790, 900), (1500, 760), 80), ((560, 1160), (640, 1700), 100),
                                   ((350, 790), (160, 300), 70), ((760, 1140), (1300, 1600), 80), ((600, 775), (820, 260), 60))):
        arm(sp, curve(bp(*a), bp(*b), 60 * (1 if k % 2 else -1), 8, 20, 36 + k), w * BS * 0.5, w * BS * 0.16, 37 + k)
    pcs['spread'] = (sp, dict(rim_rgb=(220, 206, 160), shadow=(8, 12)))
    b = Layer(38); board(Tb(b, BS, BX, BY)); pcs['board'] = (b, dict(rim_rgb=(220, 206, 160), shadow=(6, 10)))
    tw = Layer(39); T = Tb(tw, BS, BX, BY)                                                              # loose hair traces that twitch
    for (x, y) in ((420, 900), (700, 1000), (600, 820), (360, 1060), (730, 1120)):
        T.stroke([(x, y), (x + 30, y - 10), (x + 50, y - 40), (x + 46, y - 70)], 1.8, HAIRB)
    pcs['twitch'] = (tw, dict(shadow=None, cut=False, wash=0, pool=0))
    for i, (x, y, r) in enumerate(((420, 905, 22), (655, 960, 26), (470, 1040, 18), (720, 860, 16), (360, 1015, 14), (620, 1110, 15), (760, 1010, 12))):
        e = Layer(40 + i); cx, cy = bp(x, y); eye(e, cx, cy, r * BS, look=(R(40 + i).uniform(-1, 1), 0)); pcs[f'eye_{i}'] = (e, dict(rim_rgb=(200, 180, 130), shadow=(2, 3)))
    pl = Layer(50); cx, cy = bp(*PROC)                                                                  # the processor's light: a lens that opens
    pl.oval(cx, cy, 56 * BS * 0.5, 56 * BS * 0.5, (255, 200, 120)); pl.oval(cx, cy, 30 * BS * 0.5, 30 * BS * 0.5, (255, 244, 220))
    pcs['proc_light'] = (pl, dict(shadow=None, cut=False, wash=0, pool=0))
    du = Layer(51); r = R(51)                                                                           # the crumbled growth: grey dust heaped on the board
    for _ in range(700):
        x, y = bp(r.uniform(260, 830), r.uniform(760, 1200)); du.dot(x, y, r.uniform(2, 7), mix((150, 148, 144), (96, 94, 92), r.random()))
    pcs['dust'] = (du, dict(shadow=None, cut=False, wash=0.02, pool=0))
    th = Layer(52); hx, hy = bp(560, 980)                                                               # the template of a hand, grown in chitin on the board
    hand(th, (hx, hy - 160), 4, 'open', 3.4, CHITIN_L, side=1, view='palm', nails=False)
    th.stroke([(hx - 60, hy - 170), (hx + 70, hy - 170)], 2, CHITIN_D)
    pcs['tmpl_hand'] = (th, dict(rim_rgb=(240, 230, 190), shadow=(5, 8)))
    tm = Layer(53); m = Man(*bp(540, 840), 0.17, shirt=CHITIN, shirt_d=CHITIN_D, pants=CHITIN, pants_d=CHITIN_D, boots=CHITIN_D, skin=CHITIN_L,
                           hair='bald', face='blank', collar=False); m.draw(tm)
    r = R(54)
    for _ in range(90): x, y = r.uniform(m.x - 70, m.x + 70), r.uniform(m.y - 50, m.y + 260); tm.dot(x, y, r.uniform(1.5, 3.5), NAIL)
    tm.shade(pts=[(m.x - 120, m.y + 130), (m.x + 120, m.y + 130), (m.x + 120, m.y + 300), (m.x - 120, m.y + 300)], k=(0.5, 0.5, 0.5), blur=10)
    pcs['tmpl_man'] = (tm, dict(rim_rgb=(240, 230, 190), shadow=(4, 6)))                               # half built: the legs fade into the board
    piv = {'board': (BX, BY), 'proc_light': bp(*PROC), 'tmpl_hand': (hx, hy), 'tmpl_man': (m.x, m.y + 200), 'spread': (BX, BY)}
    for i, q in enumerate(((420, 905), (655, 960), (470, 1040), (720, 860), (360, 1015), (620, 1110), (760, 1010))): piv[f'eye_{i}'] = bp(*q)
    return cv, pcs, dict(pivots={k: list(v) for k, v in piv.items()}, map=dict(scale=BS, x=BX, y=BY, ax=BC[0], ay=BC[1]))


def _grey(im):
    a = np.asarray(im, np.float32).copy(); l_ = a[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
    a[..., :3] = (l_ * 0.0 + 128)[..., None]; im.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'))


# ================================================================ vault: the containment room
VS, VX, VY = 0.48, 1000, 560                                           # the tablet on the plinth
VLIGHTS = [(1000, 430, 420, 0.95, (255, 236, 210)), (1000, 560, 230, 0.35, (255, 150, 60)), (1500, 600, 360, 0.3, (190, 220, 170)), (380, 300, 260, 0.25, (120, 150, 180))]
GENX = [1150 + i * 104 for i in range(7)]


@piece_set
def vault():
    L = lmap(VLIGHTS, 0.3)
    cv = background((62, 62, 64), (40, 40, 42), 201, blotch=0.22)
    w = Layer(202)                                                                                      # back wall panels and the floor
    for x in range(0, 1921, 240): w.stroke([(x, 0), (x, 700)], 3, CONC_D, taper=False)
    w.stroke([(0, 350), (1920, 350)], 3, CONC_D, taper=False)
    w.fill([(0, 700), (1920, 700), (1920, 1080), (0, 1080)], (44, 44, 46), smooth=False)
    for k in range(-8, 9): w.stroke([(960 + k * 60, 700), (960 + k * 260, 1080)], 1.6, (34, 34, 36), taper=False)
    for y in (760, 840, 950): w.stroke([(0, y), (1920, y)], 1.6, (34, 34, 36), taper=False)
    w.fill([(0, 690), (1920, 690), (1920, 712), (0, 712)], (30, 30, 32), smooth=False)
    put(cv, w, shadow=None, rim_rgb=(70, 70, 72), wash=0.08, pool=0.1)
    hz = Layer(203)                                                                                     # hazard ring round the plinth
    for i in range(36):
        a0, a1 = i / 36 * 2 * math.pi, (i + 0.5) / 36 * 2 * math.pi
        hz.fill([(1000 + 400 * math.cos(a0), 890 + 96 * math.sin(a0)), (1000 + 400 * math.cos(a1), 890 + 96 * math.sin(a1)),
                 (1000 + 370 * math.cos(a1), 890 + 84 * math.sin(a1)), (1000 + 370 * math.cos(a0), 890 + 84 * math.sin(a0))], HAZ, smooth=False)
    put(cv, hz, shadow=None, rim_rgb=(120, 100, 40), wash=0.1, pool=0)
    wd = Layer(204)                                                                                     # the observation window, dark glass
    wd.fill([(110, 140), (650, 140), (650, 480), (110, 480)], STEEL, smooth=False)
    wd.fill([(130, 160), (630, 160), (630, 460), (130, 460)], (22, 28, 34), smooth=False)
    for k in range(3): wd.stroke([(170 + k * 150, 440), (300 + k * 150, 180)], 6, (44, 54, 62), taper=False)
    put(cv, wd, rim_rgb=(120, 124, 130), shadow=(4, 6))
    cb = Layer(205)                                                                                     # cables from the generators to the plinth
    for i, x in enumerate(GENX): cb.stroke(curve((x + 46, 700), (1060 + i * 12, 860), 40 + i * 10, 12), 9, (24, 24, 26), taper=False)
    for i in range(2): cb.stroke(curve((1000 - 40 + i * 30, 860), (990 + i * 20, 700), 0, 4), 9, (24, 24, 26), taper=False)
    put(cv, cb, rim_rgb=(60, 60, 62), shadow=(3, 5), pool=0)
    for i, x in enumerate(GENX):                                                                        # seven generators, 003-III to 003-IX
        g = Layer(210 + i)
        g.fill([(x, 470), (x + 92, 470), (x + 92, 700), (x, 700)], OLIVE, smooth=False)
        for y in range(560, 690, 14): g.stroke([(x + 12, y), (x + 80, y)], 4, (50, 56, 36), taper=False)
        g.fill([(x + 14, 500), (x + 78, 500), (x + 78, 540), (x + 14, 540)], (220, 216, 196), smooth=False)
        g.shade(pts=[(x + 60, 470), (x + 92, 470), (x + 92, 700), (x + 60, 700)], k=(0.7, 0.7, 0.7), blur=10)
        put(cv, g, rim_rgb=(120, 130, 90), shadow=(4, 6))
    lp = Layer(220)                                                                                     # the hard lamp over the plinth
    lp.stroke([(1000, 0), (1000, 70)], 4, (30, 30, 30), taper=False)
    lp.fill([(940, 70), (1060, 70), (1100, 120), (900, 120)], (50, 52, 54), smooth=False); lp.oval(1000, 120, 100, 10, (255, 246, 220))
    put(cv, lp, rim_rgb=(90, 90, 90), shadow=None, pool=0)
    cv *= L
    pcs = {}
    def post_gen(im, off):
        for i, x in enumerate(GENX): text_on(im, off, x + 46, 520, ['III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX'][i], FCB, 22, (40, 36, 30))
    pl = Layer(222)                                                                                     # the plinth
    pl.fill([(840, 690), (1160, 690), (1180, 870), (820, 870)], (88, 88, 90), smooth=False)
    pl.fill([(840, 690), (1160, 690), (1156, 712), (844, 712)], (120, 120, 122), smooth=False)
    pl.shade(pts=[(820, 800), (1180, 800), (1180, 870), (820, 870)], k=(0.7, 0.7, 0.72), blur=24)
    pcs['plinth'] = (pl, dict(rim_rgb=(130, 130, 130), shadow=(6, 10)), lit(L))
    t = Layer(223); tablet(Tb(t, VS, VX, VY)); pcs['tablet'] = (t, dict(rim_rgb=(90, 90, 96), shadow=(6, 10)), lit(L))
    rn = Layer(224); tablet(Tb(rn, VS, VX, VY), runes_only=True); pcs['runes'] = (rn, dict(shadow=None, cut=False, wash=0, pool=0))
    b = Layer(225); board(Tb(b, VS, VX, VY)); pcs['board'] = (b, dict(rim_rgb=(220, 206, 160), shadow=(3, 5)), lit(L))
    ca = Layer(226); T = Tb(ca, VS, VX, VY)                                                            # the cut-away: a machine inside the stone
    T.fill([(230, 740), (860, 732), (866, 1196), (226, 1204)], (26, 24, 26), smooth=False)
    r = R(227)
    for (gx, gy, gr) in ((360, 860, 70), (470, 960, 50), (700, 880, 80), (760, 1080, 50), (330, 1090, 60)):
        T.oval(gx, gy, gr, gr, (92, 84, 70)); T.oval(gx, gy, gr * 0.45, gr * 0.45, (50, 46, 40))
        for j in range(10):
            a = j / 10 * 2 * math.pi; T.fill([(gx + (gr + 10) * math.cos(a - 0.12), gy + (gr + 10) * math.sin(a - 0.12)), (gx + (gr + 10) * math.cos(a + 0.12), gy + (gr + 10) * math.sin(a + 0.12)),
                                             (gx + gr * math.cos(a + 0.16), gy + gr * math.sin(a + 0.16)), (gx + gr * math.cos(a - 0.16), gy + gr * math.sin(a - 0.16))], (92, 84, 70), smooth=False)
    for k in range(8): T.stroke([(250, 780 + k * 52), (840, 790 + k * 50 + r.uniform(-20, 20))], 4, (70, 64, 54), taper=False)
    T.oval(560, 990, 70, 70, (60, 40, 20)); T.oval(560, 990, 40, 40, (220, 140, 50))                    # the core, dim
    pcs['cutaway'] = (ca, dict(rim_rgb=(80, 76, 70), shadow=None))
    for i, x in enumerate(GENX):
        gl = Layer(230 + i); gl.oval(x + 46, 486, 9, 9, (120, 240, 120)); pcs[f'genlamp_{i}'] = (gl, dict(shadow=None, cut=False, wash=0, pool=0))
    pcs['genlabels'] = ('img', *_labels(post_gen))
    ga = Layer(240); ga.oval(780, 260, 64, 64, (60, 60, 62)); ga.oval(780, 260, 54, 54, (232, 228, 214))  # the wall gauge
    for k in range(9):
        a = math.radians(-225 + k * 33.75); ga.stroke([(780 + 44 * math.cos(a), 260 + 44 * math.sin(a)), (780 + 52 * math.cos(a), 260 + 52 * math.sin(a))], 2, (30, 30, 30), taper=False)
    ga.fill([(780 + 52 * math.cos(math.radians(a)), 260 + 52 * math.sin(math.radians(a))) for a in range(-225, -180, 5)] + [(780, 260)], (200, 60, 50))
    pcs['gauge'] = (ga, dict(rim_rgb=(110, 110, 110), shadow=(3, 5)), lit(L))
    gn = Layer(241); gn.stroke([(780, 260), (780 + 44 * math.cos(math.radians(-20)), 260 + 44 * math.sin(math.radians(-20)))], 3, (180, 24, 24)); gn.oval(780, 260, 6, 6, (30, 30, 30))
    pcs['gauge_needle'] = (gn, dict(shadow=None, cut=False, wash=0, pool=0))
    bc = Layer(242); bc.fill([(272, 20), (328, 20), (334, 60), (266, 60)], (60, 60, 62), smooth=False); bc.oval(300, 30, 24, 18, (230, 40, 30))
    pcs['beacon'] = (bc, dict(rim_rgb=(90, 90, 90), shadow=(2, 3)))
    def glove_off(l, m):
        J = m.J(); wx, wy = J['wr_l']; hand(l, (wx + 6, wy + 30), 160, 'limp', 0.5, GLOVE, side=1, glove=True)
    pcs['guard'] = man(1360, 520, 0.24, 250, glove_off, **GUARD, face='afraid', sh_l=-40, el_l=-60, hand_l='open', look=(-1, 0.4))
    for i, (x, sd) in enumerate(((620, 1), (1330, -1), (1520, -1))):
        def clip(l, m, sd=sd):
            J = m.J(); wx, wy = J['wr_r'] if sd > 0 else J['wr_l']
            l.fill([(wx - 26, wy - 40), (wx + 26, wy - 40), (wx + 28, wy + 30), (wx - 24, wy + 30)], (130, 92, 56), smooth=False)
            l.fill([(wx - 20, wy - 32), (wx + 20, wy - 32), (wx + 22, wy + 24), (wx - 18, wy + 24)], PAPER, smooth=False)
        pcs[f'coat_{i}'] = man(x, 520, 0.24, 260 + i, clip, **{**COAT, **[dict(hair='short', hair_c=(60, 44, 32)), dict(hair='long', hair_c=(150, 110, 60), skin=(214, 176, 150)), dict(hair='bald', beard=(90, 80, 70))][i]},
                               face='stern', look=(-sd, 0), sh_r=-40 if sd > 0 else -10, el_r=-70 if sd > 0 else -4, sh_l=40 if sd < 0 else 10, el_l=70 if sd < 0 else 4)
        pcs[f'coat_{i}'] = pcs[f'coat_{i}'] + (lit(L),)
    piv = {'board': (VX, VY), 'tablet': (VX, VY), 'gauge_needle': (780, 260), 'beacon': (300, 40), 'guard': (1360, 840), 'cutaway': (VX, VY)}
    for i in range(3): piv[f'coat_{i}'] = ((620, 1330, 1520)[i], 840)
    sg = Layer(243); sg.fill([(660, 360), (900, 360), (900, 450), (660, 450)], (210, 170, 40), smooth=False); sg.fill([(668, 368), (892, 368), (892, 442), (668, 442)], (30, 30, 30), smooth=False)
    def post_sg(im, off): text_on(im, off, 780, 390, 'SCP-003', FCB, 26, (230, 200, 60)); text_on(im, off, 780, 422, 'KEEP ABOVE 35°C', FCB, 22, (230, 200, 60))
    pcs['sign'] = (sg, dict(rim_rgb=(160, 130, 40), shadow=(3, 5)), chain(lit(L), post_sg))
    return cv, pcs, dict(pivots={k: list(v) for k, v in piv.items()}, depth={'guard': 1.3, 'coat_0': 1.25, 'coat_1': 1.25, 'coat_2': 1.3, 'plinth': 1.15},
                         lights=VLIGHTS, gens=GENX)


def _labels(post):
    """text only, on a transparent full sheet, cropped: ('img' args)"""
    im = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); post(im, (0, 0)); box = im.getbbox()
    return im.crop(box), (box[0], box[1])


# ================================================================ viewers: the remote viewing room
@piece_set
def viewers():
    cv = background((34, 36, 46), (14, 14, 20), 301, blotch=0.16)
    w = Layer(302)                                                                                      # sound panels on the back wall
    for j in range(6):
        for i in range(12):
            x, y = 40 + i * 156, 30 + j * 110; w.fill([(x, y), (x + 140, y), (x + 140, y + 96), (x, y + 96)], (40, 42, 54) if (i + j) % 2 else (46, 48, 60), smooth=False)
            for k in range(4): w.dot(x + 30 + k * 26, y + 48, 4, (30, 32, 40))
    put(cv, w, shadow=(2, 3), rim_rgb=(60, 62, 76), wash=0.06, pool=0.2)
    glow(cv, 960, 120, 520, (150, 160, 200), 0.18)
    pcs = {}
    for i, x in enumerate((360, 760, 1160, 1560)):
        def wires(l, m, i=i):
            hx, hy = m.x, m.y - 150 * m.k; shut(l, m)
            for k in range(-2, 3): l.stroke(curve((hx + k * 14, hy - 120 * m.k), (hx + k * 60 + 40, -40), 30 * k, 8), 2.2, (20, 20, 24))
            for k in range(-2, 3): l.dot(hx + k * 14, hy - 120 * m.k, 4, (200, 200, 210))
        pcs[f'viewer_{i}'] = man(x, 380, 0.34, 310 + i, wires, **SCRUB[i], face='calm', sh_r=-6, el_r=-30, sh_l=6, el_l=30, hand_r='grip', hand_l='relaxed')
    tb = Layer(320); tb.fill([(0, 620), (1920, 620), (1920, 1080), (0, 1080)], (64, 46, 34), smooth=False)       # the long table
    tb.fill([(0, 620), (1920, 620), (1920, 646), (0, 646)], (92, 68, 50), smooth=False)
    for y in range(680, 1080, 46): tb.stroke([(0, y), (1920, y + 6)], 1.4, (52, 36, 26), taper=False)
    tb.light(oval=(960, 760, 900, 120), k=(1.2, 1.18, 1.14), blur=80)
    pcs['table'] = (tb, dict(rim_rgb=(110, 84, 60), shadow=(0, 6)))
    for i, x in enumerate((360, 760, 1160, 1560)):
        p = Layer(330 + i); rot = R(330 + i).uniform(-0.08, 0.08)
        q = lambda u, v: (x + u * math.cos(rot) - v * math.sin(rot), 830 + u * math.sin(rot) + v * math.cos(rot))
        p.fill([q(-130, -90), q(130, -90), q(130, 90), q(-130, 90)], (236, 232, 218), smooth=False)
        p.stroke([q(-130, -78), q(130, -78)], 1.2, (190, 120, 120), taper=False)
        for j in range(5): p.stroke([q(-120, -60 + j * 32), q(120, -60 + j * 32)], 0.8, (170, 180, 200), taper=False)
        pcs[f'pad_{i}'] = (p, dict(rim_rgb=(200, 196, 186), shadow=(4, 6)))
        d = Layer(340 + i); r = R(340 + i)                                                              # the drawing: the same glowing tablet, by four hands
        d.stroke([q(-80, -54), q(80, -58), q(84, 56), q(-84, 58), q(-80, -54)], 2.4, (50, 50, 56), smooth=False)
        d.stroke([q(-50, -30), q(50, -32), q(52, 30), q(-52, 32), q(-50, -30)], 2, (50, 50, 56), smooth=False)
        for k in range(16):
            t = k / 16; u = -70 + 140 * t; d.stroke([q(u, -48), q(u + r.uniform(-6, 6), -40)], 1.6, (50, 50, 56)); d.stroke([q(u, 48), q(u + r.uniform(-6, 6), 40)], 1.6, (50, 50, 56))
        for k in range(10):
            a = k / 10 * 2 * math.pi; d.stroke([q(100 * math.cos(a), 74 * math.sin(a)), q(124 * math.cos(a), 88 * math.sin(a))], 1.4, (230, 140, 50))
        pcs[f'draw_{i}'] = (d, dict(shadow=None, cut=False, wash=0.02, pool=0))
        pc = Layer(350 + i); pc.stroke([(x + 60, 820), (x + 150, 730)], 7, (220, 180, 60), taper=False); pc.stroke([(x + 54, 826), (x + 62, 818)], 4, (40, 36, 30), taper=False)
        pcs[f'pencil_{i}'] = (pc, dict(rim_rgb=(150, 120, 50), shadow=(3, 5)))
    piv = {f'viewer_{i}': ((360, 760, 1160, 1560)[i], 620) for i in range(4)}
    piv.update({f'pencil_{i}': ((360, 760, 1160, 1560)[i] + 60, 820) for i in range(4)})
    return cv, pcs, dict(pivots={k: list(v) for k, v in piv.items()}, faces=[[x, 380 - 150 * 0.34] for x in (360, 760, 1160, 1560)])


# ================================================================ star: the first growth stage, seen from the door
STARC = (960, 540)
ARMS = [((960, 540), (-120, 140), -120), ((960, 540), (2040, 100), 140), ((960, 540), (-100, 1120), 100), ((960, 540), (2020, 1150), -120), ((960, 540), (900, -120), 80)]


@piece_set
def star():
    cv = background((54, 40, 52), (24, 18, 24), 401, blotch=0.25)
    cw = Layer(402); r = R(402)                                                                         # the converted walls: wet cells, nobody knows of what
    for j in range(16):
        for i in range(26):
            x = i * 78 + (39 if j % 2 else 0); y = j * 70
            cw.fill([(x + 39 * math.cos(a), y + 36 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], mix((86, 64, 84), (120, 96, 110), r.random()), smooth=True)
            cw.dot(x - 10, y - 12, 5, (170, 150, 170))
    cw.shade(oval=(960, 540, 700, 420), k=(0.8, 0.78, 0.82), blur=200)
    put(cv, cw, shadow=(2, 3), rim_rgb=(130, 110, 130), wash=0.1, pool=0.2)
    glow(cv, 960, 540, 380, (255, 200, 150), 0.35)
    pcs = {}
    a = Layer(410)
    for k, (p0, p1, bend) in enumerate(ARMS): arm(a, curve(p0, p1, bend, 12, 26, 411 + k), 150, 30, 412 + k)
    pcs['arms'] = (a, dict(rim_rgb=(220, 206, 160), shadow=(12, 18)))
    c = Layer(420); cx, cy = STARC                                                                       # the central processor, three metres wide
    c.oval(cx, cy, 230, 210, CHITIN); c.oval(cx, cy, 200, 182, CHITIN_D)
    for j in range(9):
        for i in range(9):
            x, y = cx - 135 + i * 30 + (15 if j % 2 else 0), cy - 135 + j * 30
            if (x - cx) ** 2 + (y - cy) ** 2 < 150 ** 2: c.fill([(x, y + 3), (x + 4, y), (x + 22, y), (x + 26, y + 3), (x + 26, y + 26), (x, y + 26)], mix(NAIL, (255, 230, 200), 0.2))
    for k in range(24):
        t = k / 24 * 2 * math.pi; c.stroke([(cx + 200 * math.cos(t), cy + 182 * math.sin(t)), (cx + 232 * math.cos(t + 0.05), cy + 212 * math.sin(t + 0.05))], 3, HAIRB)
    c.light(oval=(cx - 60, cy - 70, 120, 90), k=(1.3, 1.24, 1.14), blur=40)
    pcs['core'] = (c, dict(rim_rgb=(230, 216, 170), shadow=(10, 16)))
    cl = Layer(421); cl.oval(cx, cy, 70, 70, (255, 200, 120)); cl.oval(cx, cy, 34, 34, (255, 246, 226)); pcs['core_light'] = (cl, dict(shadow=None, cut=False, wash=0, pool=0))
    i = 0
    for k, (p0, p1, bend) in enumerate(ARMS):
        pts = curve(p0, p1, bend, 12, 26, 411 + k)
        for j in (3, 6, 9):
            x, y = pts[j]; e = Layer(430 + i); eye(e, x, y, 30 - j * 1.8, look=(R(430 + i).uniform(-1, 1), 0.3)); pcs[f'eye_{i}'] = (e, dict(rim_rgb=(200, 180, 130), shadow=(2, 3))); i += 1
    t = Layer(450); tablet(Tb(t, 0.34, 960, 880)); pcs['tablet'] = (t, dict(rim_rgb=(90, 90, 96), shadow=(6, 10)))
    rn = Layer(451); tablet(Tb(rn, 0.34, 960, 880), runes_only=True); pcs['runes'] = (rn, dict(shadow=None, cut=False, wash=0, pool=0))
    rg = Layer(452); rg.stroke([(960 + 300 * math.cos(q), 700 + 300 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 60)], 18, (240, 250, 255), taper=False)
    pcs['ring'] = (rg, dict(shadow=None, cut=False, wash=0, pool=0))
    df = Layer(460)                                                                                     # the door frame in the foreground
    df.fill([(0, 0), (90, 0), (90, 1080), (0, 1080)], STEEL_D, smooth=False); df.fill([(1830, 0), (1920, 0), (1920, 1080), (1830, 1080)], STEEL_D, smooth=False)
    df.fill([(0, 0), (1920, 0), (1920, 60), (0, 60)], STEEL_D, smooth=False)
    df.fill([(90, 60), (110, 60), (110, 1080), (90, 1080)], STEEL, smooth=False); df.fill([(1810, 60), (1830, 60), (1830, 1080), (1810, 1080)], STEEL, smooth=False)
    for y in range(140, 1080, 120): df.dot(45, y, 8, (40, 42, 46)); df.dot(1875, y, 8, (40, 42, 46))
    for k in range(6): df.fill([(1830 + k * 16, 960), (1838 + k * 16, 960), (1846 + k * 16, 1000), (1838 + k * 16, 1000)], HAZ, smooth=False)
    pcs['doorframe'] = (df, dict(rim_rgb=(110, 114, 120), shadow=None))
    piv = {'core': STARC, 'core_light': STARC, 'ring': (960, 700), 'arms': STARC}
    return cv, pcs, dict(pivots={k: list(v) for k, v in piv.items()}, depth={'doorframe': 1.6, 'tablet': 1.15})


# ================================================================ hand: the rule, close
HS_, HX, HY = 3.0, 960, 520


@piece_set
def handc():
    cv = background((18, 14, 12), (8, 6, 6), 501)
    pcs = {}
    def Tp(l): return TL(l, HS_, HX, HY, PROC[0], PROC[1])
    b = Layer(502); tablet(Tp(b)); board(Tp(b)); pcs['board'] = (b, dict(cut=False, shadow=None))
    rn = Layer(503); tablet(Tp(rn), runes_only=True); pcs['runes'] = (rn, dict(shadow=None, cut=False, wash=0, pool=0))
    pl = Layer(504); pl.oval(HX, HY, 80, 80, (255, 200, 120)); pl.oval(HX, HY, 40, 40, (255, 246, 226)); pcs['proc_light'] = (pl, dict(shadow=None, cut=False, wash=0, pool=0))
    rc = Layer(505)                                                                                     # a gloved hand reaching in from the top (POV)
    limb(rc, (1100, -200), (1010, 300), 110, 92, (70, 76, 84), cap0=False)
    hand(rc, (1000, 330), 8, 'reach', 5.2, GLOVE, side=1, glove=True)
    pcs['reach'] = (rc, dict(rim_rgb=(160, 90, 40), shadow=(14, 22)))
    h = Layer(506)                                                                                      # the bare hand, pressed flat on the processor
    limb(h, (1560, -200), (1060, 380), 120, 100, (70, 76, 84), cap0=False); h.stroke([(1110, 330), (1000, 400)], 8, (50, 54, 60))
    hand(h, (1030, 420), 30, 'open', 5.6, SKIN, side=1, view='back')
    pcs['hand'] = (h, dict(rim_rgb=(220, 200, 180), shadow=(10, 16)))
    g = Layer(507); hand(g, (1500, 300), -40, 'limp', 5.0, GLOVE, side=1, glove=True); pcs['glove'] = (g, dict(rim_rgb=(160, 90, 40), shadow=(8, 12)))
    tr = Layer(508); r = R(509)                                                                         # hair traces crawling up the fingers and wrist
    for k in range(14):
        x, y = 760 + k * 32, 780 - k * 8; pts = [(x, y)]
        for j in range(7): pts.append((pts[-1][0] + r.uniform(-18, 30), pts[-1][1] - 60))
        tr.stroke(pts, 3.2, HAIRB if k % 3 else HAIRA)
    pcs['traces'] = (tr, dict(shadow=None, cut=False, wash=0, pool=0))
    hl = Layer(510); r = R(511)                                                                         # the hairs leaning toward a hand: a field of short hairs
    for _ in range(160):
        x, y = r.uniform(200, 1720), r.uniform(200, 1000); a = math.atan2(330 - y, 1000 - x)
        hl.stroke([(x, y), (x + 26 * math.cos(a), y + 26 * math.sin(a)), (x + 40 * math.cos(a + 0.3), y + 40 * math.sin(a + 0.3))], 1.8, HAIRB)
    pcs['hairs'] = (hl, dict(shadow=None, cut=False, wash=0, pool=0))
    return cv, pcs, dict(pivots={'reach': [1000, 330], 'hand': [1030, 420], 'glove': [1500, 300], 'proc_light': [HX, HY]})


# ================================================================ gallery: incident 003-04
RES = [(200, 560, 0.2), (420, 500, 0.17), (650, 600, 0.22), (790, 460, 0.15), (1140, 470, 0.15), (1290, 600, 0.22), (1500, 500, 0.17), (1720, 560, 0.2), (1610, 410, 0.13)]


@piece_set
def gallery():
    cv = background((40, 42, 48), (22, 22, 26), 601, blotch=0.2)
    w = Layer(602)
    w.fill([(0, 760), (1920, 760), (1920, 1080), (0, 1080)], (52, 54, 58), smooth=False)                  # floor tiles
    for x in range(-400, 2400, 120): w.stroke([(960 + (x - 960) * 0.6, 760), (x, 1080)], 1.4, (40, 42, 46), taper=False)
    for y in (800, 860, 950, 1060): w.stroke([(0, y), (1920, y)], 1.4, (40, 42, 46), taper=False)
    w.fill([(340, 110), (1580, 110), (1580, 640), (340, 640)], STEEL, smooth=False)                       # the window frame, glass gone
    w.fill([(370, 140), (1550, 140), (1550, 610), (370, 610)], (14, 12, 14), smooth=False)
    r = R(603)
    for side in range(4):                                                                               # broken glass teeth round the frame
        for k in range(14):
            if side == 0: x, y, dx, dy = 370 + k * 84, 140, 0, 1
            elif side == 1: x, y, dx, dy = 370 + k * 84, 610, 0, -1
            elif side == 2: x, y, dx, dy = 370, 140 + k * 33, 1, 0
            else: x, y, dx, dy = 1550, 140 + k * 33, -1, 0
            L_ = r.uniform(20, 90)
            w.fill([(x, y), (x + (40 if dy else 0), y + (36 if dx else 0)), (x + dx * L_ + (20 if dy else 0), y + dy * L_ + (18 if dx else 0))], (130, 160, 170), smooth=False)
    w.fill([(0, 300), (160, 300), (160, 760), (0, 760)], (240, 236, 220), smooth=False)                    # the door on the left, open, lit corridor
    for x in (620, 1300): w.fill([(x - 160, 700), (x + 160, 700), (x + 180, 790), (x - 180, 790)], (70, 72, 78), smooth=False)   # consoles
    put(cv, w, shadow=(3, 5), rim_rgb=(90, 94, 100), wash=0.08, pool=0.15)
    glow(cv, 960, 380, 420, (255, 170, 90), 0.4)                                                        # the vault beyond, lit by the runes
    pcs = {}
    for i, (x, y, k) in enumerate(RES):
        pcs[f'res_{i}'] = man(x, y, k, 610 + i, None, **{**SCRUB[i % 4], **COAT}, face='afraid', look=(1 if x < 960 else -1, -0.5),
                              sh_r=-30 - 10 * (i % 3), el_r=-40, sh_l=30 + 10 * (i % 2), el_l=40, hand_r='open', hand_l='open', hip_r=-6 * (i % 2), hip_l=8)
    lm = Layer(630); r = R(630)                                                                         # the limbs: from her, round each of the nine
    for i, (x, y, k) in enumerate(RES):
        sd = 1 if x > 960 else -1
        src = (960 + sd * r.uniform(20, 70), r.uniform(520, 760))
        arm(lm, curve(src, (x - sd * 60 * k / 0.2, y + 260 * k), 90 * (1 if i % 2 else -1), 10, 14, 631 + i), 40, 14, 640 + i)
        for j in range(2):
            cy = y + (210 + j * 130) * k
            lm.stroke([(x + 150 * k * math.cos(t), cy + 40 * k * math.sin(t)) for t in np.linspace(-0.3, math.pi + 0.3, 20)], 40 * k, mix(CHITIN, CHITIN_D, 0.3))
            lm.stroke([(x + 150 * k * math.cos(t), cy + 40 * k * math.sin(t)) for t in np.linspace(-0.3, math.pi + 0.3, 20)], 6 * k + 1, HAIRB)
    pcs['limbs'] = (lm, dict(rim_rgb=(220, 206, 160), shadow=(8, 12)))
    wm = Layer(650); cx = 960                                                                           # the woman, three metres tall, built of the board
    sk = mix(NAIL, (240, 232, 220), 0.3); r = R(651)
    for k in range(9):                                                                                  # roots: below the waist she is still the board, spreading
        sd = (k - 4) / 4
        arm(wm, curve((cx + sd * 40, 560), (cx + sd * 520 + r.uniform(-60, 60), 1000 + r.uniform(-40, 60)), r.uniform(-80, 80), 8, 10, 652 + k), 46, 14, 662 + k)
    wm.fill([(cx - 100, 300), (cx + 100, 300), (cx + 70, 420), (cx + 44, 560), (cx - 44, 560), (cx - 70, 420)], CHITIN, smooth=False)   # a narrow shell torso
    for k in range(10):                                                                                 # circuit hair across it
        y0 = r.uniform(320, 540); x0 = cx + r.uniform(-50, 50)
        wm.stroke([(x0, y0), (x0 + r.choice([-1, 1]) * r.uniform(20, 50), y0), (x0 + r.choice([-1, 1]) * r.uniform(20, 50), y0 + r.uniform(20, 40))], 2, HAIRB, smooth=False, taper=False)
    for (x, y, c) in ((cx - 40, 350, RED_P), (cx + 30, 440, None), (cx - 10, 500, None)):
        for j in range(3):
            for i in range(2): wm.fill([(x + j * 14, y + i * 14), (x + j * 14 + 13, y + i * 14), (x + j * 14 + 13, y + i * 14 + 12), (x + j * 14, y + i * 14 + 12)], c or NAIL, smooth=False)
    for sd in (-1, 1):                                                                                  # arms too long, hands to the knees
        wm.capsule((cx + sd * 96, 310), (cx + sd * 150, 520), 22, 16, CHITIN_D); wm.capsule((cx + sd * 150, 520), (cx + sd * 170, 760), 16, 10, CHITIN_D)
        for f in range(5): wm.capsule((cx + sd * 170, 760), (cx + sd * (150 + f * 12), 850 + abs(f - 2) * -10), 5, 3, NAIL)
    wm.fill([(cx - 16, 230), (cx + 16, 230), (cx + 20, 306), (cx - 20, 306)], sk, smooth=False)        # a long neck
    for j in range(5): wm.stroke([(cx - 16, 244 + j * 14), (cx + 16, 244 + j * 14)], 1.4, NAIL_D)
    wm.oval(cx, 150, 50, 92, sk)                                                                        # the face: a smooth long mask of nail
    for sd in (-1, 1): wm.oval(cx + sd * 20, 140, 12, 7, (20, 14, 12)); wm.dot(cx + sd * 20, 140, 2.6, (255, 200, 120))
    wm.stroke([(cx - 14, 200), (cx + 14, 200)], 2.2, (90, 60, 50)); wm.stroke([(cx + 10, 70), (cx + 24, 110), (cx + 16, 140)], 1.6, NAIL_D)   # a crack
    wm.light(oval=(cx - 16, 130, 30, 60), k=(1.2, 1.18, 1.12), blur=20); wm.shade(pts=[(cx + 30, 300), (cx + 110, 300), (cx + 60, 560), (cx + 20, 560)], k=(0.7, 0.68, 0.72), blur=30)
    pcs['woman'] = (wm, dict(rim_rgb=(240, 228, 200), shadow=(10, 16)))
    hr = Layer(660); r = R(660)                                                                         # her hair and spine: they become the tentacles
    for k in range(9):
        sd = -1 if k < 5 else 1; x0 = cx + sd * r.uniform(20, 60); y0 = r.uniform(120, 200)
        hr.stroke(curve((x0, y0 - 40), (cx + sd * r.uniform(400, 900), r.uniform(-60, 700)), r.uniform(-200, 200), 14, 30, 661 + k), 8 - k * 0.3, HAIRB if k % 3 else HAIRA)
    for k in range(5):
        y0 = 320 + k * 70; sd = 1 if k % 2 else -1
        arm(hr, curve((cx + sd * 40, y0), (cx + sd * r.uniform(500, 1000), y0 + r.uniform(-300, 200)), r.uniform(-120, 120), 10, 14, 670 + k), 30, 8, 680 + k)
    pcs['tendrils'] = (hr, dict(rim_rgb=(200, 180, 140), shadow=(8, 12)))
    mo = Layer(690); mo.oval(cx, 204, 11, 18, (24, 10, 10)); pcs['mouth'] = (mo, dict(shadow=None, cut=False, wash=0, pool=0))
    pcs['stranger'] = man(90, 470, 0.2, 700, None, **SUIT, sh_r=-6, el_r=-4)
    def rifle(l, m):
        J = m.J(); wx, wy = J['wr_r']; l.stroke([(wx - 20, wy + 30), (wx + 26, wy - 70)], 6, (30, 28, 26), taper=False)
    pcs['agents'] = man(40, 450, 0.19, 701, rifle, **{**SUIT, 'shirt': (50, 52, 56), 'hair': 'helmet', 'hair_c': (40, 42, 44)}, sh_r=-40, el_r=-80)
    sh = Layer(710); r = R(710)                                                                         # glass on the floor
    for _ in range(60):
        x, y = r.uniform(300, 1600), r.uniform(780, 1060); s = r.uniform(6, 22); a = r.uniform(0, 6)
        sh.fill([(x + s * math.cos(a), y + s * math.sin(a) * 0.4), (x + s * math.cos(a + 2.2), y + s * math.sin(a + 2.2) * 0.4), (x + s * math.cos(a + 4), y + s * math.sin(a + 4) * 0.4)], (170, 200, 210), smooth=False)
    pcs['glass'] = (sh, dict(shadow=None, cut=False, wash=0.02, pool=0))
    piv = {f'res_{i}': (x, y + 1340 * k) for i, (x, y, k) in enumerate(RES)}
    piv.update({'woman': (cx, 900), 'mouth': (cx, 204), 'tendrils': (cx, 300), 'stranger': (90, 900), 'face': (cx, 150)})
    return cv, pcs, dict(pivots={k: list(v) for k, v in piv.items()}, depth={'glass': 1.2})


# ================================================================ file: the desk and every paper
@piece_set
def file():
    cv = S1.file()[0]                                                   # episode 1's desk under the lamp, so the three videos match
    pcs = {}
    f = Layer(810)
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.fill([(1000, 460), (1300, 460), (1300, 520), (1000, 520)], (236, 230, 214), smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    def post_f(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220)); text_on(im, off, 1150, 490, 'SCP-003', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72)); text_on(im, off, 760, 880, 'SPECIAL ACCESS: M03-GLORIA', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_f)
    lg = Layer(811); logo(lg, 760, 470, 90, (110, 84, 52), MANILA); pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))
    for nm, x0, x1, seed, title in (('split_l', 500, 958, 820, '003-1  THE BOARD'), ('split_r', 962, 1420, 821, '003-2  THE TABLET')):   # the split card
        c = Layer(seed); c.fill([(x0, 200), (x1, 200), (x1, 880), (x0, 880)], PAPER, smooth=False)
        c.fill([(x0 + 30, 300), (x1 - 30, 300), (x1 - 30, 760), (x0 + 30, 760)], (30, 26, 26), smooth=False)
        T = Tb(c, 0.55, (x0 + x1) / 2, 530)
        if nm == 'split_l': board(T)
        else: tablet(T)
        def post_c(im, off, x0=x0, x1=x1, title=title): text_on(im, off, (x0 + x1) / 2, 255, title, FI, 46, (40, 36, 34)); text_on(im, off, (x0 + x1) / 2, 820, 'SCP-003  /  TWO PARTS', FCB, 22, (90, 86, 82))
        pcs[nm] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), post_c)
    d = Layer(830); cx, cy = 960, 560                                                                   # the big dial thermometer
    d.oval(cx, cy, 420, 420, (90, 96, 70)); d.oval(cx, cy, 380, 380, (232, 228, 212)); d.oval(cx, cy, 360, 360, (244, 240, 226))
    for k in range(13):
        a = math.radians(-225 + k * 22.5); d.stroke([(cx + math.cos(a) * 300, cy + math.sin(a) * 300), (cx + math.cos(a) * 350, cy + math.sin(a) * 350)], 6, (30, 30, 30), taper=False)
    d.fill([(cx + math.cos(math.radians(a)) * 352, cy + math.sin(math.radians(a)) * 352) for a in range(-225, -158, 4)] + [(cx, cy)], (200, 60, 50))   # below 35
    d.oval(cx, cy, 290, 290, (244, 240, 226))
    def post_d(im, off):
        for k, v in enumerate(range(0, 121, 10)):
            a = math.radians(-225 + k * 22.5); text_on(im, off, cx + math.cos(a) * 250, cy + math.sin(a) * 250, str(v), FCB, 34, (30, 30, 30))
        text_on(im, off, cx, cy + 150, '°C', FCB, 46, (30, 30, 30)); text_on(im, off, cx, cy + 230, 'SCP-003  CONTAINMENT', FCB, 26, (90, 86, 82))
    pcs['dial'] = (d, dict(rim_rgb=(120, 126, 100), shadow=(10, 16)), post_d)
    n = Layer(831); n.stroke([(cx, cy + 40), (cx, cy - 320)], 12, (180, 24, 24)); n.oval(cx, cy, 34, 34, (40, 40, 40)); pcs['dial_needle'] = (n, dict(shadow=None, cut=False, wash=0, pool=0))
    def card(seed, title, sub=None, dark=False, x0=520, y0=180, x1=1400, y1=900):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], PAPER, smooth=False)
        if dark: c.fill([(x0 + 40, y0 + 120), (x1 - 40, y0 + 116), (x1 - 36, y1 - 60), (x0 + 44, y1 - 56)], (30, 26, 26), smooth=False)
        def post(im, off): text_on(im, off, (x0 + x1) / 2, y0 + 60, title, FI, 46, (40, 36, 34)); sub and text_on(im, off, (x0 + x1) / 2, y1 - 30, sub, FCB, 22, (90, 86, 82))
        return c, post
    c, p = card(840, 'TIMELINE')                                                                        # the timeline: a board older than boards
    c.stroke([(580, 540), (1340, 540)], 4, (40, 36, 34), taper=False)
    for x in (620, 1290): c.stroke([(x, 510), (x, 570)], 6, (40, 36, 34), taper=False)
    c.stroke([(600, 540), (560, 540)], 4, (40, 36, 34), taper=False)
    def p2(im, off, p=p):
        p(im, off); text_on(im, off, 1200, 450, 'FIRST PRINTED', FCB, 34, (40, 36, 34)); text_on(im, off, 1200, 492, 'CIRCUIT BOARD: 1936', FCB, 34, (40, 36, 34))
        text_on(im, off, 760, 620, 'SCP-003-1:', FCB, 40, (150, 16, 20)); text_on(im, off, 800, 668, 'THOUSANDS OF YEARS OLDER', FCB, 34, (150, 16, 20))
    pcs['timeline'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p2)
    c, p = card(850, 'SCP-003-2  CORE CHARGE', 'estimated from rune activity', dark=True)                 # the cage running down
    for k in range(5): c.stroke([(600, 340 + k * 90), (1320, 338 + k * 90)], 1, (70, 70, 72), taper=False)
    pcs['charge'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p)
    cl = Layer(851); cl.stroke([(600 + 720 * t, 320 + 380 * (t ** 1.5)) for t in np.linspace(0, 1, 40)], 6, (230, 90, 60), taper=False)
    pcs['charge_line'] = (cl, dict(shadow=None, cut=False, wash=0, pool=0))
    c, p = card(860, 'REMOTE VIEWING  /  SRV-04 BETA', 'location estimate, session 14')                  # the map
    r = R(861)
    for k in range(9): c.stroke([(560, 260 + k * 70), (1360, 258 + k * 70)], 1, (180, 190, 200), taper=False); c.stroke([(580 + k * 96, 220), (582 + k * 96, 860)], 1, (180, 190, 200), taper=False)
    for k in range(7): c.stroke([(r.uniform(600, 1300), r.uniform(280, 820)) for _ in range(6)], 2, (150, 140, 120))
    c.stroke([(980 + 70 * math.cos(t), 540 + 70 * math.sin(t)) for t in np.linspace(0, 6.4, 40)], 5, (200, 30, 30), taper=False)
    pcs['map'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p)
    for i, col in enumerate(((60, 90, 200), (40, 140, 60), (200, 160, 30))):
        mk = Layer(862 + i); mk.stroke([(0, 0), (0, -50)], 4, (60, 60, 60)); mk.oval(0, -56, 16, 16, col)
        pcs[f'pin_{i}'] = (mk, dict(rim_rgb=(200, 200, 200), shadow=(3, 5)))
    c, p = card(870, 'GROWTH RATE IN CONTACT WITH LIFE', 'slowed 20% to 90%, by how complex the creature is')
    c.fill([(600, 420), (1320, 420), (1320, 560), (600, 560)], (226, 220, 204), smooth=False); c.stroke([(600, 420), (1320, 420), (1320, 560), (600, 560), (600, 420)], 3, (40, 36, 34), smooth=False, taper=False)
    def p3(im, off, p=p): p(im, off); text_on(im, off, 640, 620, 'FULL SPEED', FCB, 24, (40, 36, 34)); text_on(im, off, 1280, 620, 'SLOW', FCB, 24, (40, 36, 34))
    pcs['speed'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p3)
    sb = Layer(871); sb.fill([(606, 426), (1314, 426), (1314, 554), (606, 554)], (200, 60, 50), smooth=False); pcs['speed_bar'] = (sb, dict(shadow=None, cut=False, wash=0.02, pool=0))
    c, p = card(880, 'ENTRY SCREENING', 'Category IV and above: not admitted')                            # the parasite under glass
    c.oval(960, 540, 260, 260, (210, 220, 200)); c.oval(960, 540, 240, 240, (232, 236, 220))
    c.stroke([(800, 640), (880, 500), (960, 590), (1050, 460), (1120, 540)], 40, (220, 130, 140)); c.stroke([(800, 640), (880, 500), (960, 590), (1050, 460), (1120, 540)], 3, (150, 80, 90))
    pcs['slide'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p)
    xx = Layer(881); xx.stroke([(760, 340), (1160, 740)], 30, (200, 30, 30)); xx.stroke([(1160, 340), (760, 740)], 30, (200, 30, 30)); pcs['x_red'] = (xx, dict(shadow=None, cut=False, wash=0.04, pool=0))
    c, p = card(890, 'M03-GLORIA  /  RUNE ANALYSIS', 'partial interpretation')                           # the printout
    r = R(891)
    for j in range(5):
        for i in range(22):
            x, y = 580 + i * 34, 260 + j * 44; c.stroke([(x + r.uniform(0, 20), y + r.uniform(0, 20)) for _ in range(3)], 2.4, (40, 36, 34), smooth=False)
    c.oval(960, 640, 120, 120, (90, 130, 170)); c.stroke([(960 + 120 * math.cos(t), 640 + 120 * math.sin(t)) for t in np.linspace(0, 6.3, 40)], 3, (40, 36, 34))
    for k in range(5): c.stroke([(860 + r.uniform(0, 200), 540 + r.uniform(0, 200)) for _ in range(4)], 6, CHITIN_D)
    def p4(im, off, p=p): p(im, off); text_on(im, off, 960, 800, 'LK-CLASS RESTRUCTURING EVENT', FCB, 30, (150, 16, 20))
    pcs['printout'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p4)
    c, p = card(900, 'MEMO', 'O5 Council')                                                               # the order
    for i in range(9): c.stroke([(600, 360 + i * 46), (600 + R(901 + i).uniform(420, 680), 358 + i * 46)], 4, (120, 116, 110), taper=False)
    def p5(im, off, p=p): p(im, off); text_on(im, off, 760, 280, 'FROM: O5-10', FCB, 30, (40, 36, 34)); text_on(im, off, 800, 316, 'TO: M03-GLORIA', FCB, 30, (40, 36, 34))
    pcs['memo'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p5)
    c, p = card(910, '', dark=True, x0=660, y0=330, x1=1260, y1=750)                                   # a timer panel (the digits are drawn by the animator)
    c.fill([(660, 330), (1260, 324), (1266, 750), (664, 754)], (60, 64, 66), smooth=False); c.fill([(720, 420), (1200, 416), (1204, 660), (724, 664)], (14, 16, 14), smooth=False)
    pcs['timer'] = (c, dict(rim_rgb=(110, 116, 118), shadow=(8, 12)))
    c, p = card(920, 'INCIDENT REPORT A21-B', 'Interview: Dr. Tilda Moose, M03-Gloria lead')            # the interview page
    for i in range(12): c.stroke([(600, 300 + i * 44), (600 + R(921 + i).uniform(500, 700), 298 + i * 44)], 4, (120, 116, 110), taper=False)
    pcs['interview'] = (c, dict(rim_rgb=(200, 194, 180), shadow=(8, 12)), p)
    ph = Layer(930); px, py = 1560, 520                                                                 # Dr Moose's photo
    ph.fill([(px - 180, py - 230), (px + 180, py - 236), (px + 186, py + 230), (px - 176, py + 236)], (232, 228, 220), smooth=False)
    ph.fill([(px - 150, py - 200), (px + 150, py - 204), (px + 154, py + 160), (px - 146, py + 164)], (80, 80, 82), smooth=False)
    def specs(l, m):
        hx, hy = m.x, m.y - 150 * m.k
        for sd in (-1, 1): l.stroke([(hx + sd * 42 * m.k + 26 * m.k * math.cos(t), hy + 4 * m.k + 20 * m.k * math.sin(t)) for t in np.linspace(0, 6.3, 20)], 3, (30, 30, 30))
        l.stroke([(hx - 16 * m.k, hy), (hx + 16 * m.k, hy)], 3, (30, 30, 30))
    m = Man(px, py - 30, 0.5, **{**COAT, 'hair': 'long'}, hair_c=(110, 80, 50), skin=(220, 186, 160), face='stern'); m.draw(ph); specs(ph, m)
    frame = Image.new('L', (WS, HS), 0); ImageDraw.Draw(frame).polygon(paper.sc([(px - 180, py - 230), (px + 180, py - 236), (px + 186, py + 230), (px - 176, py + 236)]), fill=255)
    ph.a = Image.fromarray(np.minimum(np.asarray(ph.a), np.asarray(frame)))
    inner = Image.new('L', (WS, HS), 0); ImageDraw.Draw(inner).polygon(paper.sc([(px - 150, py - 200), (px + 150, py - 204), (px + 154, py + 160), (px - 146, py + 164)]), fill=255)
    ph.ink.putalpha(Image.fromarray(np.minimum(np.asarray(ph.ink.getchannel('A')), np.asarray(inner))))
    bot = Layer(931); bot.fill([(px - 176, py + 160), (px + 186, py + 160), (px + 186, py + 236), (px - 176, py + 236)], (232, 228, 220), smooth=False)
    def post_ph(im, off):
        a = np.asarray(im, np.float32); l_ = a[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
        a[..., :3] = l_[..., None] * np.array([1.02, 1.0, 0.94], np.float32); im.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'))
    pcs['photo'] = (ph, dict(rim_rgb=(200, 196, 190), shadow=(8, 12)), post_ph)
    def post_bot(im, off): text_on(im, off, px, py + 200, 'DR. TILDA MOOSE', FCB, 26, (40, 36, 34))
    pcs['photo_label'] = (bot, dict(shadow=None, cut=False, wash=0.02, pool=0), post_bot)
    for i, y in enumerate((360, 560)):
        b = Layer(940 + i); b.fill([(590, y - 26), (1330, y - 28), (1332, y + 120), (592, y + 122)], (14, 12, 12), smooth=False)
        def post_b(im, off, y=y): text_on(im, off, 960, y + 48, '[DATA EXPUNGED]', FCB, 34, (240, 236, 230))
        pcs[f'bar_{i}'] = (b, dict(shadow=None, cut=False, wash=0.02, pool=0), post_b)
    for nm, lines, w, h, x, y, rot, rgb in (('st_title', ['SCP-003', 'THE BIOLOGICAL MOTHERBOARD'], 980, 330, 960, 540, -3, RED),
                                             ('st_euclid', ['EUCLID'], 360, 130, 1150, 720, 8, (204, 150, 62)),
                                             ('st_srv', ['SRV-04 BETA'], 520, 130, 960, 880, -5, RED),
                                             ('st_sterile', ['STERILISATION'], 620, 140, 960, 160, 4, RED),
                                             ('st_continue', ['O5-10:', 'CONTINUE'], 520, 240, 1130, 700, -8, RED),
                                             ('st_removed', ['O5-10', 'REMOVED FROM COUNCIL'], 760, 250, 960, 420, -5, RED),
                                             ('st_suspended', ['M03-GLORIA', 'SUSPENDED'], 700, 250, 960, 700, 6, RED),
                                             ('st_expunged', ['DATA EXPUNGED'], 640, 140, 960, 540, -4, RED),
                                             ('st_keep', ['KEEP ABOVE', '35°C'], 600, 240, 1450, 260, 8, RED)):
        im = stamp(lines, w, h, rgb, rot, seed=len(nm)); pcs[nm] = ('img', im, at(im, x, y))
    return cv, pcs, dict(pivots={'dial_needle': [cx, cy], 'pin_0': [0, 0], 'pin_1': [0, 0], 'pin_2': [0, 0]})


# ================================================================ inserts: the woman's face, the memories, the breaker
@piece_set
def inserts():
    cv = background((30, 26, 26), (12, 10, 10), 901, blotch=0.2)
    glow(cv, 960, 420, 500, (255, 170, 90), 0.25)
    pcs = {}
    f = Layer(902); cx, cy = 960, 520; sk = mix(NAIL, (240, 232, 220), 0.3)                            # her face, close
    f.oval(cx, cy, 330, 420, sk)
    for j in range(14):
        for i in range(12):
            x, y = cx - 300 + i * 52 + (26 if j % 2 else 0), cy - 400 + j * 58
            if ((x - cx) / 320) ** 2 + ((y - cy) / 410) ** 2 < 1: f.stroke([(x - 20, y + 16), (x, y + 22), (x + 20, y + 16)], 1.6, NAIL_D)   # nail seams
    for sd in (-1, 1):
        f.oval(cx + sd * 120, cy - 40, 70, 40, (18, 12, 10)); f.oval(cx + sd * 120, cy - 40, 18, 18, (255, 200, 120)); f.dot(cx + sd * 120, cy - 40, 7, (255, 246, 226))
    f.stroke([(cx - 100, cy + 230), (cx + 100, cy + 230)], 8, (80, 50, 44))
    f.light(oval=(cx - 100, cy - 150, 160, 200), k=(1.2, 1.18, 1.12), blur=60); f.shade(oval=(cx + 220, cy + 100, 180, 400), k=(0.66, 0.64, 0.7), blur=80)
    pcs['wface'] = (f, dict(rim_rgb=(240, 228, 200), shadow=(14, 20)))
    hr = Layer(903); r = R(903)
    for k in range(16):
        sd = -1 if k < 8 else 1
        hr.stroke(curve((cx + sd * r.uniform(150, 300), cy - r.uniform(250, 380)), (cx + sd * r.uniform(800, 1200), r.uniform(-100, 1200)), r.uniform(-300, 300), 14, 40, 904 + k), 14, HAIRB if k % 3 else HAIRA)
    pcs['whair'] = (hr, dict(rim_rgb=(120, 90, 70), shadow=(8, 12)))
    mo = Layer(905); mo.oval(cx, cy + 236, 70, 100, (24, 10, 10)); mo.oval(cx, cy + 250, 50, 70, (8, 4, 4)); pcs['wmouth'] = (mo, dict(shadow=None, cut=False, wash=0, pool=0))
    hs = Layer(910); x, y = 600, 520                                                                    # memories as little cut-outs
    hs.fill([(x - 120, y), (x + 120, y), (x + 120, y + 150), (x - 120, y + 150)], (200, 170, 130), smooth=False); hs.fill([(x - 140, y), (x, y - 110), (x + 140, y)], (150, 60, 50), smooth=False)
    hs.fill([(x - 30, y + 60), (x + 30, y + 60), (x + 30, y + 150), (x - 30, y + 150)], (90, 60, 40), smooth=False)
    for sd in (-1, 1): hs.fill([(x + sd * 80 - 24, y + 40), (x + sd * 80 + 24, y + 40), (x + sd * 80 + 24, y + 80), (x + sd * 80 - 24, y + 80)], (255, 220, 140), smooth=False)
    pcs['mem_house'] = (hs, dict(rim_rgb=(230, 220, 200), shadow=(6, 10)))
    dg = Layer(911); _dog(dg, 1000, 600, 1.0, (180, 130, 80)); pcs['mem_dog'] = (dg, dict(rim_rgb=(230, 220, 200), shadow=(6, 10)))
    pcs['mem_girl'] = man(1400, 420, 0.18, 912, None, shirt=(220, 110, 120), shirt_d=(180, 80, 90), pants=(220, 110, 120), pants_d=(180, 80, 90), hair='long', hair_c=(120, 70, 30),
                          skin=(230, 196, 170), face='normal', sh_r=-40, el_r=-60, rim=(230, 220, 200))
    bx = Layer(920); bx.fill([(700, 200), (1220, 200), (1220, 900), (700, 900)], (90, 94, 96), smooth=False)   # the breaker
    bx.fill([(760, 260), (1160, 260), (1160, 840), (760, 840)], (60, 62, 64), smooth=False)
    for k in range(4): bx.dot(730 + (k % 2) * 460, 230 + (k // 2) * 640, 10, (130, 130, 134))
    def post_bx(im, off): text_on(im, off, 960, 300, 'GENERATORS  III - IX', FCB, 34, (230, 220, 120)); text_on(im, off, 960, 800, 'MAIN', FCB, 30, (230, 220, 120))
    pcs['breaker'] = (bx, dict(rim_rgb=(140, 144, 146), shadow=(10, 14)), post_bx)
    lv = Layer(921); lv.fill([(930, 560), (990, 560), (990, 360), (930, 360)], (180, 30, 30), smooth=False); lv.fill([(900, 330), (1020, 330), (1020, 380), (900, 380)], (30, 30, 30), smooth=False)
    pcs['lever'] = (lv, dict(rim_rgb=(150, 60, 60), shadow=(6, 10)))
    return cv, pcs, dict(pivots={'wmouth': [cx, cy + 236], 'lever': [960, 560], 'mem_girl': [1400, 760]})


def _dog(l, x, y, s, col):
    l.oval(x, y, 120 * s, 60 * s, col); l.oval(x + 120 * s, y - 70 * s, 56 * s, 50 * s, col); l.oval(x + 170 * s, y - 56 * s, 30 * s, 22 * s, mix(col, (255, 255, 255), 0.2))
    l.oval(x + 92 * s, y - 120 * s, 18 * s, 40 * s, mix(col, (0, 0, 0), 0.3)); l.dot(x + 136 * s, y - 84 * s, 6 * s, INK); l.dot(x + 196 * s, y - 60 * s, 8 * s, INK)
    for dx in (-80, -40, 50, 90): l.capsule((x + dx * s, y + 30 * s), (x + dx * s, y + 120 * s), 16 * s, 14 * s, col)
    l.stroke([(x - 110 * s, y - 10 * s), (x - 170 * s, y - 80 * s)], 14 * s, col)


# ================================================================ paradise: the board's idea of a paradise for us
@piece_set
def paradise():
    cv = background((250, 226, 160), (232, 190, 130), 951, blotch=0.12)
    glow(cv, 960, 260, 420, (255, 250, 230), 0.6)
    sun = Layer(952); cx, cy = 960, 260                                                                 # the sun is a processor
    sun.oval(cx, cy, 160, 160, CHITIN_L)
    for j in range(6):
        for i in range(6): x, y = cx - 90 + i * 30, cy - 90 + j * 30; sun.fill([(x, y + 3), (x + 4, y), (x + 22, y), (x + 26, y + 3), (x + 26, y + 26), (x, y + 26)], NAIL)
    for k in range(24): a = k / 24 * 2 * math.pi; sun.stroke([(cx + 170 * math.cos(a), cy + 170 * math.sin(a)), (cx + 240 * math.cos(a + 0.1), cy + 240 * math.sin(a + 0.1))], 3, HAIRB)
    put(cv, sun, rim_rgb=(255, 240, 200), shadow=(4, 6))
    r = R(953)
    for i, (y, col) in enumerate(((640, (226, 206, 150)), (760, (206, 182, 120)), (900, (180, 156, 100)))):   # hills of chitin plates
        h = Layer(954 + i); ph = r.uniform(0, 6)
        pts = [(-20, 1100)] + [(x, y - 60 * math.sin(x / 230 + ph)) for x in range(-20, 1960, 40)] + [(1940, 1100)]
        h.fill(pts, col, smooth=False)
        for k in range(1, 7): h.stroke([(x, y - 60 * math.sin(x / 230 + ph) + k * 30) for x in range(-20, 1960, 40)], 2, mix(col, (0, 0, 0), 0.2), taper=False)
        put(cv, h, shadow=(3, 5), rim_rgb=mix(col, (255, 255, 255), 0.3), wash=0.06, pool=0.1)
        if i == 1:
            t = Layer(960 + i)                                                                          # trees of hair, houses of nails
            for k in range(9):
                x = 120 + k * 210 + r.uniform(-40, 40); yy = y - 60 * math.sin(x / 230 + ph)
                for j in range(12): t.stroke(curve((x, yy), (x + r.uniform(-90, 90), yy - r.uniform(120, 220)), r.uniform(-40, 40), 6), 3, HAIRB if j % 3 else HAIRA)
                if k % 2: t.fill([(x + 40, yy), (x + 120, yy), (x + 120, yy - 60), (x + 80, yy - 100), (x + 40, yy - 60)], NAIL, smooth=False); t.dot(x + 80, yy - 40, 10, (255, 200, 120))
            put(cv, t, shadow=(3, 5), rim_rgb=(200, 180, 150))
    pcs = {}
    dg = Layer(970); _dog(dg, 760, 900, 1.2, (150, 110, 70)); pcs['dog'] = (dg, dict(rim_rgb=(230, 220, 200), shadow=(6, 10)))
    fl = Layer(971); x, y = 1240, 700                                                                   # a housefly, huge
    for sd in (-1, 1): fl.oval(x + sd * 110, y - 80, 120, 50, (210, 220, 230)); fl.stroke([(x + sd * 20, y - 60), (x + sd * 200, y - 100)], 2, (120, 130, 140))
    fl.oval(x, y, 60, 110, (40, 40, 44)); fl.oval(x, y - 110, 56, 48, (40, 40, 44))
    for sd in (-1, 1): fl.oval(x + sd * 34, y - 120, 30, 36, (150, 30, 30))
    for sd in (-1, 1):
        for k in range(3): fl.stroke([(x + sd * 40, y - 30 + k * 40), (x + sd * 120, y + 10 + k * 50), (x + sd * 140, y + 70 + k * 50)], 5, (30, 30, 34))
    pcs['fly'] = (fl, dict(rim_rgb=(160, 160, 170), shadow=(6, 10)))
    return cv, pcs, dict(pivots={'dog': [760, 1000], 'fly': [1240, 700]})


if __name__ == '__main__':
    pick = sys.argv[1:] or list(SETS)
    for n in pick:
        print('set', n); out = SETS[n](); save(n, out[0], out[1], out[2] if len(out) > 2 else None)
