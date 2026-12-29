"""Cut-out sets for SCP-016 THE SENTIENT MICRO-ORGANISM (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-15.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: a blood-borne organism from a coal mine; a cold first; under terror it rebuilds the host. Our story: Nora the nurse.
SAFETY: no wounds, no gore. Blood is a paper figure changing colour, red dots and red threads (threads are drawn live in anim.py).
  cell      the flooding steel cell: the swimmer (afraid / gills / fins), the fighter, the engineer, the empty shape
  neck      the swimmer's neck close: smooth / three slits
  door      a cell door from outside: number, porthole, dents
  frozen    the 5 m room at 0 C: the stand and the dish;   dish  the petri dish close
  site      the base from above at night;                   bomb  the steel case under it
  row       eight healthy people behind glass;             zero  Patient Zero behind glass, the bandaged hand
  mine      the coal tunnel and the miner;                 cut   his hand close, dust in the cut
  camp      the mining camp: huts, vans, doctors, trucks, soldiers;   hill  the mine entrance, before and after
  tent      the crisis team coughing;                      lift  the lift and the cough;   handle  a door handle
  close     faces close: the cold, Nora (tired / afraid / hush / smile / asleep), the girl
  eye       one eye close, pupil wide / narrow
  hands     a hand that changes: normal / webbed / bone / claw
  crowd     paper people in a dark space
  hall      five numbered doors;   doors  CALM and AFRAID;   beds  a row of empty beds
  cot       cell 4: the man on the bed;   shaft  the box on its cable;   wrist  the wrist and the air hole
  lab       the sealed lab: Nora, the others, the changed, the soldiers
  ward      the last morning: the bed, the soldiers, the glass
  home      the front door and the hug;   table  the breakfast
  file      every sheet; stamps
Shots: ../shotlist.txt"""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S15 = _load('sets015', os.path.join(HOR, 'scp015_long', 'art', 'sets.py'))
for _n in ('S1', 'S8', 'Layer', 'background', 'put', 'R', 'SS', 'Man', 'hand', 'limb', 'add', 'rot', 'text_on', 'stamp', 'at', 'FI', 'FC', 'FCB', 'FH', 'FTB', 'PAPER', 'RED',
           'rect', 'box', 'ell', 'full', 'mix', 'tl', 'NONE', 'CK', 'SCALE_C', 'head_of', 'clip_rect', 'INKC', 'dark', 'fade', 'band', 'along', 'pipe', 'FIG', 'soften'): globals()[_n] = getattr(S15, _n)
ROOT = os.path.join(HERE, 'out', 'sprites'); S8.ROOT = ROOT
SETS = {}
ORANGE = dict(shirt=(212, 112, 46), shirt_d=(156, 78, 30), pants=(202, 104, 44), pants_d=(146, 72, 30), boots=(34, 30, 28), hair='short', hair_c=(46, 34, 28))
MINER = dict(shirt=(104, 92, 78), shirt_d=(74, 64, 54), pants=(70, 66, 66), pants_d=(50, 46, 46), boots=(28, 24, 22), hair='helmet', skin=(196, 158, 130))
DOC = dict(shirt=(226, 230, 232), shirt_d=(178, 184, 190), pants=(120, 150, 164), pants_d=(90, 116, 130), boots=(40, 40, 44), hair='short', hair_c=(70, 50, 38))
SUIT = dict(shirt=(58, 64, 70), shirt_d=(38, 42, 48), pants=(54, 60, 66), pants_d=(36, 40, 46), boots=(18, 18, 20), hair='bald', skin=(40, 44, 50))
NORA = dict(shirt=(92, 150, 156), shirt_d=(64, 112, 120), pants=(84, 140, 146), pants_d=(60, 104, 112), boots=(230, 230, 226), hair='long', hair_c=(44, 30, 28), skin=(224, 188, 164))
NORAC = dict(NORA, shirt=(196, 158, 86), shirt_d=(150, 116, 58), pants=(74, 82, 110), pants_d=(54, 60, 84), boots=(80, 56, 44))
GIRL = dict(shirt=(214, 120, 128), shirt_d=(168, 84, 94), pants=(96, 110, 150), pants_d=(70, 80, 116), boots=(120, 60, 60), hair='long', hair_c=(132, 84, 46), skin=(232, 198, 174))
LABS = dict(DOC, pants=(70, 74, 84), pants_d=(50, 52, 60))
WORK = [dict(shirt=c, shirt_d=dark(c, 0.7), pants=(72, 76, 92), pants_d=(52, 54, 68), boots=(34, 30, 30), hair=h, hair_c=hc, skin=sk) for c, h, hc, sk in (
    ((150, 80, 74), 'short', (50, 36, 30), (214, 178, 150)), ((92, 118, 150), 'long', (110, 72, 44), (226, 192, 168)), ((112, 134, 96), 'short', (30, 24, 22), (150, 108, 82)),
    ((190, 166, 110), 'long', (34, 26, 26), (196, 152, 122)), ((120, 100, 140), 'short', (150, 120, 80), (228, 194, 170)), ((84, 132, 134), 'short', (96, 90, 88), (210, 172, 144)),
    ((184, 128, 84), 'long', (72, 44, 32), (172, 126, 96)), ((112, 112, 122), 'short', (44, 34, 30), (222, 186, 160)))]
STEELW = (104, 114, 122)
BLOOD = (190, 30, 34)


class Layer(Layer):
    """a card where a new shape also hides the ink drawn under it (so people can overlap)"""
    def fill(s, pts, rgb, smooth=True, n=10):
        from paper import cr, sc
        super().fill(pts, rgb, smooth, n); s.di.polygon(sc(cr(pts, True, n) if smooth else pts), fill=(0, 0, 0, 0))
    def oval(s, cx, cy, rx, ry, rgb): super().oval(cx, cy, rx, ry, rgb); s.di.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS), fill=(0, 0, 0, 0))


def group(cards):
    """several cards, back to front, as one piece"""
    from paper import sprite
    cv = Image.new('RGBA', (1920 * SS, 1080 * SS), (0, 0, 0, 0))
    for l, kw in cards: im, off = sprite(l, **kw); cv.alpha_composite(im, (int(off[0]), int(off[1])))
    b = cv.getbbox(); return ('img', cv.crop(b), (b[0], b[1]))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def cover(l, pts, rgb, smooth=False, n=10):
    """a fill that also hides the ink under it"""
    from paper import cr, sc
    P = sc(cr(pts, True, n) if smooth else pts); l.d.polygon(P, fill=tuple(rgb)); l.da.polygon(P, fill=255); l.di.polygon(P, fill=(0, 0, 0, 0))


def cov_oval(l, x, y, rx, ry, rgb): cover(l, ell(x, y, rx, ry, 0, 2 * math.pi, 60), rgb)


class P2(Man):
    """folk.Man with more faces: smile, sick, sleep, cough, mask, none, shut (no eyes at all)"""
    def face(s, l, hx, hy):
        f = s.p['face']; k = s.k
        if f not in ('smile', 'sick', 'sleep', 'cough', 'mask', 'none', 'shut', 'tired', 'up', 'hush'): return super().face(l, hx, hy)
        if f == 'none': return
        sk = s.p['skin']; lx, ly = s.p['look']; dk = mix(sk, (60, 36, 30), 0.45); hc = s.p['hair_c'] if s.p['hair'] not in ('bald', 'helmet') else (60, 44, 38)
        for sd in (-1, 1):
            ex, ey = hx + sd * 42 * k, hy + 4 * k
            if f in ('sleep',): l.stroke([(ex - 20 * k, ey), (ex, ey + 7 * k), (ex + 20 * k, ey)], 4 * k + 0.6, dk)
            elif f == 'cough': l.stroke([(ex - 20 * k, ey - 6 * k * sd), (ex, ey + 3 * k), (ex + 20 * k, ey + 6 * k * sd)], 5 * k + 0.6, dk)
            elif f == 'shut': l.oval(ex, ey, 22 * k, 13 * k, mix(sk, (90, 70, 70), 0.16)); l.stroke([(ex - 16 * k, ey + 2 * k), (ex + 16 * k, ey + 2 * k)], 2 * k + 0.5, mix(sk, dk, 0.6))
            else:
                l.oval(ex, ey, 20 * k, 13 * k, (246, 244, 238) if f not in ('sick', 'tired') else (240, 214, 204))
                l.oval(ex + lx * 6 * k, ey + ly * 5 * k, 9 * k, 10 * k, (72, 58, 46)); l.dot(ex + lx * 6 * k, ey + ly * 5 * k, 4.4 * k, (14, 10, 10)); l.dot(ex + lx * 6 * k - 3 * k, ey - 3 * k + ly * 3 * k, 2 * k, (255, 255, 255))
                if f in ('sick', 'tired'): cover(l, [(ex - 23 * k, ey - 16 * k), (ex + 23 * k, ey - 16 * k), (ex + 22 * k, ey - 3 * k), (ex - 22 * k, ey - 3 * k)], mix(sk, (180, 110, 110), 0.25)); l.stroke([(ex - 21 * k, ey - 3 * k), (ex + 21 * k, ey - 3 * k)], 3 * k + .5, dk); l.stroke([(ex - 16 * k, ey + 19 * k), (ex + 16 * k, ey + 19 * k)], 2 * k + .4, mix(sk, (150, 80, 90), 0.5))
            if f != 'shut': u = {'smile': 0, 'sick': 6, 'tired': 6, 'cough': 6, 'up': 6, 'mask': 4, 'hush': 8, 'sleep': 0}[f]; l.stroke([(ex - 22 * k, ey - (34 - (u if sd < 0 else 0) + (u * .6 if sd > 0 else 0)) * k), (ex + 22 * k, ey - (34 - (u if sd > 0 else 0) + (u * .6 if sd < 0 else 0)) * k)], 5 * k + .6, hc)
        if f == 'hush':
            [(l.oval(hx + sd * 42 * k, hy + 4 * k, 22 * k, 17 * k, (246, 244, 238)), l.dot(hx + sd * 42 * k, hy + 4 * k, 6 * k, (14, 10, 10))) for sd in (-1, 1)]; return
        if f == 'mask':
            l.fill([(hx - 74 * k, hy + 26 * k), (hx, hy + 16 * k), (hx + 74 * k, hy + 26 * k), (hx + 60 * k, hy + 110 * k), (hx, hy + 128 * k), (hx - 60 * k, hy + 110 * k)], (222, 236, 238))
            for q in (46, 68, 90): l.stroke([(hx - 56 * k, hy + q * k), (hx + 56 * k, hy + q * k)], 1.6 * k + .4, (170, 190, 194))
            for sd in (-1, 1): l.stroke([(hx + sd * 72 * k, hy + 32 * k), (hx + sd * 104 * k, hy + 2 * k)], 3 * k + .4, (222, 236, 238))
            return
        if f in ('sick',): l.oval(hx - 2 * k, hy + 56 * k, 17 * k, 14 * k, (214, 104, 96))
        l.stroke([(hx - 4 * k, hy + 20 * k), (hx - 12 * k, hy + 60 * k), (hx + 6 * k, hy + 66 * k)], 3 * k + 0.5, mix(sk, (0, 0, 0), 0.35))
        my = hy + 92 * k
        if f == 'smile': l.stroke([(hx - 40 * k, my - 10 * k), (hx - 20 * k, my + 4 * k), (hx, my + 8 * k), (hx + 20 * k, my + 4 * k), (hx + 40 * k, my - 10 * k)], 5 * k + .6, (160, 78, 74)); [l.stroke([(hx + sd * 44 * k, my - 18 * k), (hx + sd * 48 * k, my - 6 * k)], 2 * k + .4, dk) for sd in (-1, 1)]
        elif f == 'cough': l.oval(hx, my + 2 * k, 20 * k, 17 * k, (70, 26, 28))
        elif f == 'up': l.oval(hx, my, 18 * k, 12 * k, (70, 26, 28))
        else: l.stroke([(hx - 30 * k, my + 5 * k), (hx, my), (hx + 30 * k, my + 5 * k)], 4 * k + .5, (150, 84, 80))


def man(x, yf, k, seed, dress, after=None, rim=(200, 196, 186), feet=True, L=None, **pose):
    l = L or Layer(seed); m = P2(x, S8.feet(yf, k) if feet else yf, k, **{**dress, **pose}); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def hazmat(l, m):
    """a sealed hood with a black visor and a filter: no face"""
    hx, hy = head_of(m); k = m.k; c = (84, 92, 98)
    cover(l, [(hx - 150 * k, hy + 190 * k), (hx - 138 * k, hy - 60 * k), (hx - 84 * k, hy - 160 * k), (hx, hy - 184 * k), (hx + 84 * k, hy - 160 * k), (hx + 138 * k, hy - 60 * k), (hx + 150 * k, hy + 190 * k), (hx, hy + 226 * k)], c, True)
    cover(l, [(hx - 104 * k, hy - 60 * k), (hx + 104 * k, hy - 60 * k), (hx + 92 * k, hy + 50 * k), (hx, hy + 74 * k), (hx - 92 * k, hy + 50 * k)], INKC, True); cover(l, [(hx - 94 * k, hy - 52 * k), (hx + 94 * k, hy - 52 * k), (hx + 82 * k, hy + 44 * k), (hx, hy + 64 * k), (hx - 82 * k, hy + 44 * k)], (22, 28, 34), True)
    l.fill([(hx - 70 * k, hy - 40 * k), (hx - 30 * k, hy - 40 * k), (hx - 56 * k, hy + 26 * k), (hx - 76 * k, hy + 14 * k)], (120, 140, 150), smooth=False)
    cov_oval(l, hx, hy + 116 * k, 42 * k, 40 * k, INKC); cov_oval(l, hx, hy + 116 * k, 36 * k, 34 * k, (44, 48, 52)); [l.oval(hx + q * 14 * k, hy + 116 * k, 4 * k, 20 * k, (110, 116, 120)) for q in (-1, 0, 1)]


def rifle(sd=1):
    def f(l, m):
        hazmat(l, m); k = m.k; J = m.J(); a, b = J['wr_r'], J['wr_l']; x0, x1 = min(a[0], b[0]) - 70 * k, max(a[0], b[0]) + 190 * k; y = (a[1] + b[1]) / 2 - 10 * k
        if sd < 0: x0, x1 = min(a[0], b[0]) - 190 * k, max(a[0], b[0]) + 70 * k
        rect(l, x0, y - 13 * k, x1, y + 13 * k, (22, 22, 26)); rect(l, (x0 + x1) / 2 - 20 * k, y, (x0 + x1) / 2 + 12 * k, y + 70 * k, (30, 30, 34))
    return f


GUN = dict(sh_r=-18, el_r=70, hand_r='grip', sh_l=20, el_l=-50, hand_l='grip')
def badge(l, m): k = m.k; rect(l, m.x + 48 * k, m.y + 176 * k, m.x + 98 * k, m.y + 236 * k, (240, 238, 230)); rect(l, m.x + 54 * k, m.y + 182 * k, m.x + 74 * k, m.y + 208 * k, (120, 100, 90))
def lampcap(l, m): hx, hy = head_of(m); k = m.k; l.oval(hx, hy - 96 * k, 30 * k, 26 * k, (40, 40, 40)); l.oval(hx, hy - 96 * k, 22 * k, 19 * k, (255, 248, 210))
def specs(l, m): hx, hy = head_of(m); k = m.k; [l.stroke(ell(hx + sd * 42 * k, hy + 5 * k, 32 * k, 26 * k), 5 * k + .6, (40, 34, 34), taper=False) for sd in (-1, 1)]; l.stroke([(hx - 10 * k, hy + 2 * k), (hx + 10 * k, hy + 2 * k)], 4 * k + .6, (40, 34, 34))
def gills(l, m):
    k = m.k
    for sd in (-1, 1):
        for q in range(3): x = m.x + sd * 22 * k; y = m.y - (46 - q * 20) * k; l.stroke([(x - sd * 14 * k, y + 5 * k), (x, y - 3 * k), (x + sd * 13 * k, y + 6 * k)], 6 * k + .8, (150, 40, 44))


def plate(top, bot, seed, draw, wash=0.06):
    cv = background(top, bot, seed); s = Layer(seed + 1); draw(s, R(seed + 2)); put(cv, s, cut=False, shadow=None, wash=wash, pool=0); return cv


def panels(s, y0, y1, w, rgb, x0=-20, x1=1940, rows=2):
    h = (y1 - y0) / rows
    for r_ in range(rows):
        for i, x in enumerate(np.arange(x0, x1, w)):
            rect(s, x + 3, y0 + r_ * h + 3, x + w - 3, y0 + (r_ + 1) * h - 3, dark(rgb, 0.94 + 0.05 * ((i + r_) % 3)))
            for a, b in ((14, 14), (w - 14, 14), (14, h - 14), (w - 14, h - 14)): s.oval(x + a, y0 + r_ * h + b, 4, 4, dark(rgb, 0.6))


def steel_door(s, x0, y0, x1, y1, rgb=(120, 128, 134), port=True):
    w = x1 - x0; rect(s, x0 - 16, y0 - 16, x1 + 16, y1, (52, 58, 64)); rect(s, x0, y0, x1, y1, rgb); box(s, x0 + 12, y0 + 12, x1 - 12, y1 - 12, 4, dark(rgb, 0.7))
    if port: cx = (x0 + x1) / 2; cy = y0 + (y1 - y0) * 0.27; r = w * 0.2; s.oval(cx, cy, r + 10, r + 10, dark(rgb, 0.6)); s.oval(cx, cy, r, r, (16, 24, 30)); s.oval(cx - r * .3, cy - r * .3, r * .3, r * .2, (70, 90, 100))
    rect(s, x1 - w * 0.2, y0 + (y1 - y0) * .52, x1 - w * 0.08, y0 + (y1 - y0) * .58, dark(rgb, 0.5))


# ================================================================ cell
@piece_set
def cell():
    def d(s, g):
        full(s, (62, 74, 82)); panels(s, -20, 900, 240, STEELW, rows=3); s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (70, 80, 86))
        for q in range(12): band(s, [(q * 190 - 80, 900), (q * 240 - 420, 1100)], 2, (50, 58, 64))
        rect(s, 700, -20, 1220, 60, (60, 66, 70)); rect(s, 730, -20, 1190, 44, (244, 248, 238))
        steel_door(s, 1500, 330, 1780, 900); rect(s, 90, 620, 260, 700, (46, 52, 58)); [rect(s, 104 + q * 30, 630, 116 + q * 30, 690, (14, 18, 22)) for q in range(5)]
    cv = plate((60, 72, 80), (44, 52, 58), 16001, d); p = {}
    A = dict(rim=(206, 214, 214))
    p['up'] = man(960, 1090, 0.62, 16010, ORANGE, face='up', look=(0, -1.2), head=0, sh_r=-120, el_r=-30, sh_l=120, el_l=30, hand_r='open', hand_l='open', **A)
    p['afraid'] = man(960, 1000, 0.5, 16011, ORANGE, face='afraid', sh_r=-74, el_r=-40, sh_l=80, el_l=30, hand_r='open', hand_l='open', hip_r=-16, hip_l=18, kn_l=-20, **A)
    p['gill'] = man(960, 1000, 0.5, 16012, ORANGE, after=gills, face='sleep', sh_r=-60, el_r=20, sh_l=60, el_l=-20, hand_r='relaxed', hand_l='relaxed', hip_r=-14, hip_l=12, kn_r=14, **A)
    def fins(l, m):
        gills(l, m); J = m.J(); k = m.k; c = (206, 138, 116); dk_ = (150, 90, 78)
        for sd, s_ in (('r', -1), ('l', 1)):
            a = J['sh_' + sd]; tip = (a[0] + s_ * 520 * k, a[1] + 360 * k); P_ = [(a[0], a[1] - 50 * k), (a[0] + s_ * 260 * k, a[1] + 40 * k), tip, (a[0] + s_ * 300 * k, a[1] + 330 * k), (a[0] - s_ * 10 * k, a[1] + 170 * k)]
            cover(l, P_, c, True); [l.stroke([(a[0] + s_ * 40 * k, a[1] + (20 + q * 40) * k), (a[0] + s_ * (440 - q * 40) * k, a[1] + (270 + q * 26) * k)], 4 * k + .6, dk_) for q in range(4)]
            a = J['an_' + sd]; h = J['kn_' + sd]; cover(l, [(h[0] - 50 * k, h[1]), (h[0] + 50 * k, h[1]), (a[0] + s_ * 170 * k, a[1] + 160 * k), (a[0], a[1] + 90 * k), (a[0] - s_ * 60 * k, a[1] + 150 * k)], c, True)
            [l.stroke([(h[0] + q * 16 * k, h[1] + 70 * k), (a[0] + s_ * (20 + q * 44) * k, a[1] + 90 * k)], 4 * k + .6, dk_) for q in (-1, 0, 1, 2)]
    p['fins'] = man(960, 1000, 0.5, 16013, dict(ORANGE, shirt=(206, 138, 116), shirt_d=(180, 112, 94), pants=(206, 138, 116), pants_d=(180, 112, 94), hair='bald', collar=False), after=fins, face='shut', sh_r=-150, el_r=0, sh_l=150, el_l=0, **A)
    # a shape on the floor, one still grey-green cloth: no detail
    L = Layer(16014); L.fill([(640, 960), (700, 900), (860, 876), (1060, 884), (1240, 910), (1330, 962), (1290, 990), (980, 1000), (680, 992)], (168, 176, 174)); [L.stroke([(720 + q * 120, 906), (740 + q * 118, 978)], 5, (120, 130, 130)) for q in range(5)]; p['shape'] = (L, FIG)
    def brute(l, m):
        J = m.J(); k = m.k; sk = m.p['skin']
        for sd in 'rl':
            w = J['wr_' + sd]; e = J['el_' + sd]; u = ((w[0] - e[0]) / (285 * k), (w[1] - e[1]) / (285 * k)); c = (w[0] + u[0] * 60 * k, w[1] + u[1] * 60 * k)
            for q in range(-2, 3): x = c[0] - u[1] * q * 25 * k; y = c[1] + u[0] * q * 25 * k; tip = (x + u[0] * 60 * k, y + u[1] * 60 * k); cover(l, [(x - u[1] * -13 * k, y - u[0] * 13 * k), tip, (x + u[1] * -13 * k, y + u[0] * 13 * k)], (232, 224, 200))
    big = dict(ORANGE, skin=(196, 140, 112), hair='bald')
    def thick(x, k, seed, **pose):
        l = Layer(seed); m = P2(x, S8.feet(1000, k), k, **{**big, **pose}); J = m.J()
        m.draw(l)
        for sd in 'rl':
            limb(l, J['sh_' + sd], J['el_' + sd], 88 * k, 60 * k, big['shirt'], bulge=26 * k, at=0.4); limb(l, J['el_' + sd], J['wr_' + sd], 66 * k, 46 * k, big['skin'], bulge=18 * k, at=0.35); hand(l, J['wr_' + sd], -math.degrees(math.atan2(J['wr_' + sd][0] - J['el_' + sd][0], J['wr_' + sd][1] - J['el_' + sd][1])), 'fist', 2.0 * k, big['skin'], side=1 if sd == 'r' else -1, nails=False)
        brute(l, m); return (l, dict(rim_rgb=(206, 214, 214), shadow=(4, 6)))
    p['fight1'] = thick(1130, 0.54, 16015, face='stern', look=(1, 0), sh_l=56, el_l=80, sh_r=-60, el_r=-60, head=6, hip_r=-22, hip_l=20)
    p['fight2'] = thick(1190, 0.54, 16016, face='stern', look=(1, 0), sh_l=94, el_l=2, sh_r=-40, el_r=-70, head=12, hip_r=-34, hip_l=14)
    p['eng'] = man(960, 1000, 0.5, 16017, dict(ORANGE, hair_c=(120, 110, 104)), after=specs, face='stern', look=(0, 0), sh_r=-6, sh_l=6, **A)
    def chest(l, m): k = m.k; specs(l, m); l.oval(m.x, m.y + 230 * k, 120 * k, 150 * k, (222, 126, 60)); l.oval(m.x - 30 * k, m.y + 180 * k, 40 * k, 60 * k, (240, 160, 96)); [l.stroke([(m.x + sd * 40 * k, m.y + 100 * k), (m.x + sd * 60 * k, m.y - 10 * k)], 26 * k, (196, 96, 50), taper=False) for sd in (-1, 1)]
    p['eng_big'] = man(960, 1000, 0.5, 16018, dict(ORANGE, hair_c=(120, 110, 104)), after=chest, face='stern', look=(0, 0), sh_r=-34, sh_l=34, **A)
    L = Layer(16019); rect(L, 0, 180, 1920, 214, (40, 46, 52)); rect(L, 0, 870, 1920, 1090, (40, 46, 52)); [rect(L, x, 180, x + 26, 900, (40, 46, 52)) for x in (-6, 940, 1900)]; p['frame'] = (L, NONE)
    L = Layer(16020)
    for x, lk, back in ((380, 1, 0), (820, 1, 0)): man(x, 1240, 0.62, 0, S15.GUARD, L=L, look=(lk, 0), back=True, sh_r=-14, sh_l=14)
    p['guards'] = (L, FIG)
    p['guard_b'] = man(1420, 1240, 0.62, 16021, S15.GUARD, look=(-1, 0), face='afraid', sh_r=-50, el_r=-50, hand_r='open', sh_l=30, el_l=40, hip_r=-10)
    return cv, p, {}


@piece_set
def neck():
    cv = plate((38, 62, 72), (18, 32, 40), 16101, lambda s, g: full(s, (30, 52, 62))); p = {}; sk = (206, 168, 140); sd_ = (150, 108, 90)
    for nm, op in (('smooth', 0), ('slits', 1), ('open', 2)):
        L = Layer(16110 + op)
        L.fill([(-40, 1120), (100, 880), (560, 760), (1360, 760), (1840, 880), (1980, 1120)], ORANGE['shirt']); L.fill([(620, 210), (1300, 210), (1330, 860), (960, 960), (590, 860)], sk, smooth=False)
        L.shade([(1120, 210), (1300, 210), (1330, 860), (1160, 900)], k=(.78, .74, .78), blur=40); L.fill([(420, -60), (1500, -60), (1420, 170), (1200, 320), (960, 370), (720, 320), (500, 170)], sk); L.shade([(500, 170), (720, 320), (960, 370), (1200, 320), (1420, 170), (960, 270)], k=(.76, .72, .76), blur=26)
        L.stroke([(890, 60), (960, 74), (1030, 60)], 14, (150, 84, 80)); L.stroke([(800, 420), (850, 640), (900, 900)], 8, sd_); L.stroke([(1120, 420), (1070, 640), (1020, 900)], 8, sd_)
        for q in range(3):
            y = 470 + q * 100
            for sd in (-1, 1):
                x = 960 + sd * 215
                if op == 0: L.stroke([(x - 70, y + 14 * sd), (x, y - 14), (x + 70, y - 14 * sd)], 4, sd_)
                else: h = (0, 7, 24)[op]; L.fill([(x - 86, y + 16 * sd), (x, y - 14 - h), (x + 86, y - 16 * sd), (x, y - 10 + h)], (120, 26, 32)); L.stroke([(x - 88, y + 16 * sd), (x, y - 16 - h), (x + 88, y - 16 * sd)], 7, mix(sk, (255, 255, 255), .2)); L.stroke([(x - 60, y + 10 * sd), (x, y - 10), (x + 60, y - 10 * sd)], 5, (200, 70, 70))
        L.stroke([(420, 850), (620, 800), (960, 980), (1300, 800), (1500, 850)], 14, ORANGE['shirt_d']); p[nm] = (L, dict(rim_rgb=(200, 214, 214)))
    return cv, p, {}


@piece_set
def door():
    def d(s, g):
        full(s, (84, 92, 98)); panels(s, -20, 960, 320, (108, 116, 122), rows=2); s.fill([(-20, 960), (1940, 960), (1940, 1100), (-20, 1100)], (72, 76, 80)); rect(s, 620, 60, 1300, 1000, (46, 52, 58)); rect(s, 660, 100, 1260, 980, (128, 136, 142)); box(s, 684, 124, 1236, 960, 7, (92, 100, 106))
        for x in (700, 1220):
            for y in range(150, 960, 90): s.oval(x, y, 9, 9, (84, 90, 96))
        s.oval(960, 340, 128, 128, (70, 78, 84)); s.oval(960, 340, 106, 106, (24, 52, 64)); s.oval(920, 296, 34, 20, (90, 130, 144)); rect(s, 1130, 560, 1200, 620, (60, 66, 72))
    cv = plate((84, 92, 98), (60, 66, 72), 16201, d); p = {}
    for i, (x, y, r) in enumerate(((880, 650, 60), (1040, 740, 74), (900, 820, 66), (1060, 580, 56))):
        L = Layer(16210 + i); L.oval(x, y, r, r * .9, (96, 104, 110)); L.oval(x - 8, y - 10, r * .74, r * .66, (150, 158, 164)); L.oval(x - 14, y - 16, r * .4, r * .32, (184, 192, 196)); [L.stroke([(x + math.cos(a) * r * .8, y + math.sin(a) * r * .8), (x + math.cos(a) * r * 1.4, y + math.sin(a) * r * 1.3)], 4, (80, 88, 94)) for a in np.arange(0, 6.2, 1.05)]; p['dent%d' % i] = (L, NONE)
    L = Layer(16220); m = P2(960, 440, 0.42, **{**ORANGE, 'face': 'stern', 'hair': 'bald', 'skin': (196, 140, 112), 'look': (0, 0)}); m.draw(L); cm = Image.new('L', L.a.size, 0); ImageDraw.Draw(cm).ellipse(((960 - 104) * SS, (340 - 104) * SS, (960 + 104) * SS, (340 + 104) * SS), fill=255)
    L.a = Image.fromarray(np.minimum(np.asarray(L.a), np.asarray(cm))); L.ink.putalpha(Image.fromarray(np.minimum(np.asarray(L.ink.getchannel('A')), np.asarray(cm)))); p['inside'] = (L, NONE)
    return cv, p, {}


# ================================================================ frozen, dish
@piece_set
def frozen():
    def d(s, g):
        full(s, (150, 176, 190)); s.fill([(-20, -20), (500, 200), (500, 780), (-20, 1100)], (128, 156, 172), smooth=False); s.fill([(1940, -20), (1420, 200), (1420, 780), (1940, 1100)], (122, 150, 168), smooth=False); rect(s, 500, 200, 1420, 780, (172, 196, 208)); s.fill([(500, 780), (1420, 780), (1940, 1100), (-20, 1100)], (190, 210, 218), smooth=False); s.fill([(-20, -20), (1940, -20), (1420, 200), (500, 200)], (108, 134, 150), smooth=False)
        for x in range(730, 1420, 230): band(s, [(x, 200), (x, 780)], 3, (140, 166, 180))
        band(s, [(500, 490), (1420, 490)], 3, (140, 166, 180)); steel_door(s, 590, 420, 740, 780, (140, 160, 172)); rect(s, 860, 60, 1060, 96, (236, 246, 250))
        for _ in range(260):                                             # frost
            x = g.choice([g.uniform(0, 1920), g.uniform(0, 300), g.uniform(1620, 1920)]); y = g.uniform(0, 1080); r = g.uniform(3, 16); [band(s, [(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], 1.3, (224, 238, 244)) for a in (0, 1.05, 2.1)]
    cv = plate((150, 176, 190), (170, 194, 206), 16301, d); p = {}
    L = Layer(16310); L.fill([(840, 980), (1080, 980), (1040, 720), (880, 720)], (96, 110, 120), smooth=False); L.oval(960, 984, 150, 26, (80, 92, 102)); L.oval(960, 716, 170, 34, (120, 136, 146)); L.oval(960, 700, 96, 20, (214, 232, 238)); L.oval(960, 692, 96, 20, (236, 246, 248)); L.oval(960, 692, 82, 15, (240, 214, 206)); L.oval(960, 692, 40, 7, BLOOD); p['stand'] = (L, FIG)
    L = Layer(16311); rect(L, 1150, 300, 1360, 420, (30, 40, 48)); p['sign'] = (L, FIG, lambda im, off: (text_on(im, off, 1255, 340, '0 °C', FI, 46, (150, 220, 250)), text_on(im, off, 1255, 392, '5 x 5 x 5 M', FCB, 24, (150, 220, 250))))
    return cv, p, {}


@piece_set
def dish():
    def d(s, g):
        full(s, (120, 146, 160))
        for _ in range(420): x, y = g.uniform(0, 1920), g.uniform(0, 1080); r = g.uniform(4, 26); [band(s, [(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], 1.6, (170, 196, 208)) for a in (0, 1.05, 2.1)]
        s.oval(980, 570, 470, 470, (74, 96, 110)); s.oval(960, 540, 470, 470, (206, 226, 234)); s.oval(960, 540, 448, 448, (232, 244, 246)); s.oval(960, 540, 424, 424, (238, 220, 208)); s.oval(960, 540, 400, 400, (244, 230, 218))
    cv = plate((120, 146, 160), (90, 112, 126), 16321, d); p = {}
    L = Layer(16330); L.stroke(ell(960, 540, 432, 432, 3.5, 4.6, 40), 22, (255, 255, 255)); L.stroke(ell(960, 540, 432, 432, .5, .9, 20), 12, (255, 255, 255)); p['glint'] = (fade_ink(L, .8), NONE)
    return cv, p, {}


def fade_ink(L, k): a = np.asarray(L.ink).copy(); a[..., 3] = (a[..., 3] * k).astype(np.uint8); L.ink = Image.fromarray(a); L.di = ImageDraw.Draw(L.ink); return L


# ================================================================ site, bomb
@piece_set
def site():
    def d(s, g):
        full(s, (26, 32, 40))
        for _ in range(160): s.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(20, 70), g.uniform(14, 40), dark((30, 38, 42), g.uniform(.8, 1.15)))
        rect(s, 330, 160, 1590, 920, (44, 50, 58)); box(s, 330, 160, 1590, 920, 8, (90, 98, 106))
        for x, y, w, h in ((420, 240, 300, 220), (800, 220, 320, 260), (1200, 240, 300, 220), (420, 600, 300, 240), (800, 580, 320, 260), (1200, 600, 300, 240)):
            rect(s, x + 16, y + 20, x + w + 16, y + h + 20, (16, 20, 26)); rect(s, x, y, x + w, y + h, (92, 100, 108)); box(s, x + 10, y + 10, x + w - 10, y + h - 10, 4, (66, 74, 82)); rect(s, x + 30, y + 30, x + 90, y + 70, (70, 78, 86)); s.oval(x + w - 60, y + 56, 26, 26, (70, 78, 86))
        rect(s, 720, 330, 1200, 366, (62, 70, 78)); rect(s, 720, 700, 1200, 736, (62, 70, 78)); rect(s, 940, 480, 976, 580, (62, 70, 78)); rect(s, 930, 920, 1000, 1100, (62, 66, 70))
    return plate((26, 32, 40), (16, 20, 26), 16401, d), dict(dummy=(_dot(), NONE)), dict(gates=[[720, 330, 366, 0], [1200, 330, 366, 0], [720, 700, 736, 0], [1200, 700, 736, 0], [958, 480, 0, 1], [958, 580, 0, 1], [965, 920, 0, 1]])


def _dot(): L = Layer(1); L.oval(5, 5, 2, 2, (0, 0, 0)); return L


@piece_set
def bomb():
    def d(s, g):
        full(s, (46, 48, 52)); panels(s, -20, 820, 384, (62, 64, 70), rows=2); s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (54, 52, 50)); rect(s, 500, 300, 1420, 900, (72, 78, 80)); rect(s, 520, 320, 1400, 880, (120, 126, 124)); box(s, 540, 340, 1380, 860, 6, (84, 90, 88))
        for x in (560, 1360):
            for y in (360, 840): s.oval(x, y, 13, 13, (70, 76, 74))
        rect(s, 1000, 420, 1330, 540, (14, 14, 16)); s.oval(1050, 700, 40, 40, (150, 30, 30)); s.oval(1050, 694, 30, 30, (220, 60, 50)); [rect(s, 1140 + q * 60, 660, 1176 + q * 60, 740, (60, 64, 66)) for q in range(3)]
        pipe(s, [(-60, 230), (420, 230), (420, 600), (520, 600)], 44, 'iron', .9, 3); pipe(s, [(1400, 700), (1600, 700), (1600, 200), (1980, 200)], 44, 'iron', .9, 4)
        s.fill([(750, 420), (930, 740), (570, 740)], (24, 22, 20), smooth=False); s.fill([(750, 450), (906, 726), (594, 726)], (240, 196, 40), smooth=False)
        cx, cy = 750, 640; s.oval(cx, cy, 14, 14, (24, 22, 20))
        for q in range(3): a0 = q * 2.094 - 2.1 - math.pi; s.fill([(cx + math.cos(a) * r, cy + math.sin(a) * r) for r, aa in ((24, np.linspace(a0, a0 + 1.05, 9)), (66, np.linspace(a0 + 1.05, a0, 9))) for a in aa], (24, 22, 20), smooth=False)
    return plate((46, 48, 52), (30, 30, 34), 16421, d), dict(dummy=(_dot(), NONE)), {}


# ================================================================ row, zero
@piece_set
def row():
    def d(s, g):
        full(s, (190, 200, 200)); panels(s, -20, 860, 320, (206, 214, 214), rows=2); s.fill([(-20, 860), (1940, 860), (1940, 1100), (-20, 1100)], (150, 160, 162)); [rect(s, 200 + q * 520, 40, 540 + q * 520, 70, (250, 252, 244)) for q in range(3)]
    cv = plate((190, 200, 200), (150, 160, 160), 16501, d); p = {}; faces = ['smile', 'normal', 'smile', 'normal', 'smile', 'normal', 'normal', 'smile']
    xs = [130 + i * 237 for i in range(8)]
    for nm, kw in (('all', None), ('sick', 'cough')):
        L = Layer(16510 + len(nm))
        for i, x in enumerate(xs):
            if kw and i in (3,): continue
            man(x, 990 - (i % 2) * 26, 0.44, 0, WORK[i], L=L, face=kw or faces[i], look=(0, 0), head=(9 if kw else 0) * (-1) ** i, **(dict(sh_r=-20, el_r=140, hand_r='fist') if kw and i % 2 else {}))
        p[nm] = (L, FIG)
    p['mid'] = man(xs[3], 964, 0.44, 16520, WORK[3], face='smile')
    p['nora'] = man(xs[3], 964, 0.44, 16521, NORA, after=badge, face='smile')
    L = Layer(16522); [rect(L, x, -20, x + 22, 1100, (70, 80, 86)) for x in (-10, 632, 1270, 1908)]; rect(L, -20, 1010, 1940, 1100, (70, 80, 86)); rect(L, -20, -20, 1940, 24, (70, 80, 86)); p['frame'] = (L, dict(rim_rgb=(120, 130, 134), shadow=(3, 5)))
    return cv, p, dict(xs=xs)


@piece_set
def zero():
    def d(s, g): full(s, (128, 140, 146)); panels(s, -20, 820, 384, (146, 158, 162), rows=2); s.fill([(-20, 820), (1940, 820), (1940, 1100), (-20, 1100)], (100, 108, 112)); rect(s, 560, 660, 1360, 720, (226, 230, 228)); rect(s, 560, 720, 1360, 760, (90, 98, 102)); [rect(s, x, 760, x + 22, 900, (90, 98, 102)) for x in (590, 1310)]; rect(s, 760, 30, 1160, 64, (250, 252, 244))
    cv = plate((128, 140, 146), (90, 98, 104), 16541, d); p = {}
    def bandage(l, m): w = m.J()['wr_l']; k = m.k; cov_oval(l, w[0] - 14 * k, w[1] - 44 * k, 62 * k, 70 * k, (240, 238, 228)); [l.stroke([(w[0] - 70 * k, w[1] - (80 - q * 26) * k), (w[0] + 42 * k, w[1] - (92 - q * 26) * k)], 4 * k, (190, 186, 174)) for q in range(4)]; l.oval(w[0] - 10 * k, w[1] - 46 * k, 14 * k, 9 * k, (196, 90, 84))
    p['man'] = man(960, 1000, 0.5, 16550, dict(MINER, hair='short', hair_c=(60, 46, 40), shirt=(220, 222, 216), shirt_d=(176, 180, 176), pants=(200, 204, 200), pants_d=(160, 164, 162)), after=bandage, face='tired', look=(1, .8), head=12, sh_l=26, el_l=120, hand_l='open')
    L = Layer(16551); rect(L, -20, -20, 1940, 90, (56, 64, 70)); rect(L, -20, 960, 1940, 1100, (56, 64, 70)); [rect(L, x, -20, x + 90, 1100, (56, 64, 70)) for x in (-10, 1840)]; [L.oval(x, y, 10, 10, (110, 118, 122)) for y in (44, 1010) for x in range(120, 1840, 150)]; p['frame'] = (L, dict(rim_rgb=(110, 120, 124), shadow=(4, 6)))
    return cv, p, {}


# ================================================================ mine, cut
@piece_set
def mine():
    def d(s, g):
        full(s, (22, 20, 22))
        for i in range(520):                                              # coal faces around the tunnel
            x, y = g.uniform(-20, 1940), g.uniform(-20, 1100)
            if ((x - 960) / 520) ** 2 + ((y - 620) / 400) ** 2 < 1: continue
            r = g.uniform(24, 90); a0 = g.uniform(0, 6); s.fill([(x + math.cos(a0 + q * 1.25) * r * g.uniform(.6, 1), y + math.sin(a0 + q * 1.25) * r * g.uniform(.5, .9)) for q in range(5)], dark((52, 48, 52), g.uniform(.5, 1.25)), smooth=False)
        s.oval(960, 640, 400, 330, (10, 9, 10)); s.fill([(420, 900), (1500, 900), (1960, 1100), (-40, 1100)], (56, 48, 44))
        for x0, x1, y0 in ((330, 1590, 190), (560, 1360, 330)): w = 50 if x0 < 400 else 32; rect(s, x0, y0, x0 + w, 960, (104, 74, 50)); rect(s, x1 - w, y0, x1, 960, (104, 74, 50)); rect(s, x0 - 30, y0 - w, x1 + 30, y0, (120, 86, 58))
        for q in range(9): y = 910 + q * q * 2.6; band(s, [(960 - 90 - q * 26, y), (960 + 90 + q * 26, y)], 8 + q * 2, (80, 56, 40))
        for sd in (-1, 1): band(s, [(960 + sd * 64, 900), (960 + sd * 300, 1100)], 11, (120, 122, 128))
        s.stroke([(560, 330), (560, 420)], 4, (20, 20, 20))
    cv = plate((22, 20, 22), (12, 11, 12), 16601, d); p = {}
    L = Layer(16602); L.stroke([(700, 170), (700, 260)], 5, (30, 28, 28)); rect(L, 676, 260, 724, 276, (60, 60, 64)); L.oval(700, 306, 26, 34, (255, 232, 160)); rect(L, 676, 336, 724, 348, (60, 60, 64)); p['lamp'] = (L, NONE)
    def pick(up):
        def f(l, m):
            lampcap(l, m); w = m.J()['wr_l']; k = m.k; a = (-130, -330) if up else (330, 60); h = (w[0] + a[0] * k, w[1] + a[1] * k); b = (w[0] - a[0] * .5 * k, w[1] - a[1] * .5 * k); band(l, [b, h], 26 * k, INKC); band(l, [b, h], 20 * k, (150, 108, 68)); u = (a[0] / 355, a[1] / 355); n = (-u[1], u[0])
            l.fill([(h[0] + n[0] * 190 * k - u[0] * 50 * k, h[1] + n[1] * 190 * k - u[1] * 50 * k), (h[0] + u[0] * 26 * k, h[1] + u[1] * 26 * k), (h[0] - n[0] * 190 * k - u[0] * 50 * k, h[1] - n[1] * 190 * k - u[1] * 50 * k), (h[0] - u[0] * 26 * k, h[1] - u[1] * 26 * k)], (150, 156, 164), smooth=False)
        return f
    p['up'] = man(900, 1010, 0.46, 16610, MINER, after=pick(1), sh_l=150, el_l=10, hand_l='grip', sh_r=-20, el_r=150, hand_r='grip', look=(1, 0), head=-6)
    p['down'] = man(920, 1010, 0.46, 16611, MINER, after=pick(0), sh_l=70, el_l=16, hand_l='grip', sh_r=10, el_r=60, hand_r='grip', look=(1, .3), head=10)
    p['hurt'] = man(900, 1010, 0.46, 16612, MINER, after=lampcap, sh_l=30, el_l=110, hand_l='open', sh_r=-20, el_r=120, hand_r='grip', look=(.4, 1), head=10, face='tired')
    return cv, p, {}


@piece_set
def cut():
    def d(s, g):
        full(s, (26, 23, 25))
        for i in range(260): x, y = g.uniform(-20, 1940), g.uniform(-20, 1100); r = g.uniform(30, 130); a0 = g.uniform(0, 6); s.fill([(x + math.cos(a0 + q * 1.25) * r * g.uniform(.6, 1), y + math.sin(a0 + q * 1.25) * r * g.uniform(.5, .9)) for q in range(5)], dark((46, 43, 47), g.uniform(.5, 1.2)), smooth=False)
    cv = plate((26, 23, 25), (14, 12, 14), 16621, d); p = {}; sk = (200, 160, 132)
    L = Layer(16622); hand(L, (700, 540), -90, 'open', 9.0, sk, side=1, view='palm'); g = R(3); keep = L.a.copy()
    for _ in range(120): L.oval(g.uniform(720, 1700), g.uniform(330, 760), g.uniform(4, 16), g.uniform(3, 9), mix(sk, (40, 36, 40), g.uniform(.3, .6)))
    L.a = Image.fromarray(np.minimum(np.asarray(L.a), np.asarray(keep))); L.da = ImageDraw.Draw(L.a); L.fill([(-40, 330), (640, 372), (650, 716), (-40, 780)], MINER['shirt'], smooth=False); L.fill([(560, 360), (668, 366), (676, 722), (566, 730)], MINER['shirt_d'], smooth=False); p['hand'] = (L, dict(rim_rgb=(190, 180, 170), shadow=(12, 18)))
    L = Layer(16623); L.stroke([(850, 500), (950, 540), (1040, 520), (1130, 560)], 22, (120, 26, 30)); L.stroke([(858, 501), (950, 539), (1040, 520), (1122, 557)], 9, (200, 60, 56)); g = R(8); [L.dot(850 + q * 7 + g.uniform(-6, 6), 512 + 26 * math.sin(q * .16) + g.uniform(-16, 22), g.uniform(2, 7), (18, 15, 17)) for q in range(40)]; p['line'] = (L, NONE)
    return cv, p, {}


# ================================================================ camp, hill, tent
HUTS = [(150, 560, 250), (470, 530, 230), (780, 520, 220), (1080, 525, 230), (1400, 550, 250)]


@piece_set
def camp():
    def d(s, g):
        s.fill([(-20, 470), (300, 300), (700, 420), (1100, 260), (1500, 400), (1940, 280), (1940, 1100), (-20, 1100)], (58, 64, 74), smooth=True); s.fill([(-20, 690), (1940, 670), (1940, 1100), (-20, 1100)], (104, 92, 78))
        for _ in range(160): s.oval(g.uniform(0, 1920), g.uniform(720, 1080), g.uniform(8, 40), g.uniform(3, 7), dark((104, 92, 78), g.uniform(.78, 1.12)))
        for x, y, w in HUTS:
            rect(s, x, y, x + w, y + 190, (112, 84, 60)); [band(s, [(x, y + q * 24), (x + w, y + q * 24)], 2, (84, 62, 44)) for q in range(8)]; s.fill([(x - 24, y), (x + w / 2, y - 90), (x + w + 24, y)], (70, 60, 58), smooth=False); rect(s, x + w - 80, y + 70, x + w - 30, y + 190, (70, 50, 38)); rect(s, x + 26, y + 56, x + 106, y + 116, (24, 24, 30)); rect(s, x + 63, y + 56, x + 69, y + 116, (84, 62, 44))
        for x in (60, 1760): rect(s, x, 380, x + 12, 720, (60, 46, 36))
    cv = plate((92, 104, 124), (150, 144, 138), 16701, d); p = {}
    for i, (x, y, w) in enumerate(HUTS): L = Layer(16710 + i); rect(L, x + 26, y + 56, x + 62, y + 116, (250, 206, 120)); rect(L, x + 70, y + 56, x + 106, y + 116, (250, 206, 120)); p['win%d' % i] = (L, NONE)
    def van(L, x, y, c, cross, sd=1, big=1.0):
        w = 430 * big; h = 200 * big; f = lambda u, v: (x + sd * u * w, y - v * h); L.fill([f(0, .1), f(0, 1), f(.68, 1), f(.84, .62), f(1, .54), f(1, .1)], c, smooth=False); L.fill([f(.66, .92), f(.71, .92), f(.82, .62), f(.66, .62)], (70, 90, 106), smooth=False)
        for u in (.2, .8): L.oval(*f(u, .08), 40 * big, 40 * big, (18, 18, 20)); L.oval(*f(u, .08), 17 * big, 17 * big, (120, 122, 126))
        if cross: a = f(.32, .6); rect(L, a[0] - 14, a[1] - 40, a[0] + 14, a[1] + 40, (206, 50, 46)); rect(L, a[0] - 40, a[1] - 14, a[0] + 40, a[1] + 14, (206, 50, 46))
        L.oval(*f(1, .34), 9 * big, 14 * big, (255, 246, 200))
    L = Layer(16720); van(L, 80, 880, (236, 238, 234), True); van(L, 1840, 860, (236, 238, 234), True, -1); p['vans'] = (L, FIG)
    def case(l, m): w = m.J()['wr_l']; k = m.k; rect(l, w[0] - 60 * k, w[1] + 60 * k, w[0] + 80 * k, w[1] + 160 * k, (196, 200, 204)); rect(l, w[0] - 6 * k, w[1] + 82 * k, w[0] + 26 * k, w[1] + 138 * k, (206, 50, 46))
    L = Layer(16721); [man(x, 990, 0.38, 0, dict(DOC, hair=h), after=case, L=L, face='mask', look=(l_, 0), hand_l='grip') for x, h, l_ in ((660, 'short', 1), (960, 'long', 0), (1260, 'short', -1))]; p['docs'] = (L, FIG)
    L = Layer(16722); van(L, 60, 900, (30, 33, 38), False, 1, 1.25); van(L, 1870, 890, (30, 33, 38), False, -1, 1.25); p['trucks'] = (L, dict(rim_rgb=(110, 112, 116), shadow=(4, 6)))
    L = Layer(16723); [man(x, 1000, 0.4, 0, SUIT, after=rifle(1), L=L, face='none', **GUN) for x in (560, 830, 1100, 1370)]; p['suits'] = (L, dict(rim_rgb=(150, 154, 158), shadow=(4, 6)))
    return cv, p, dict(huts=HUTS)


@piece_set
def hill():
    def d(s, g):
        s.fill([(-20, 760), (240, 420), (620, 180), (1000, 130), (1400, 220), (1760, 480), (1940, 620), (1940, 1100), (-20, 1100)], (74, 76, 72)); g_ = g
        for _ in range(200): x = g.uniform(0, 1920); y = g.uniform(300, 760); s.oval(x, max(y, 260 + abs(x - 960) * .5), g.uniform(10, 50), g.uniform(5, 16), dark((74, 76, 72), g.uniform(.8, 1.15)))
        s.fill([(-20, 800), (1940, 800), (1940, 1100), (-20, 1100)], (96, 84, 72))
    cv = plate((60, 66, 84), (128, 120, 118), 16741, d); p = {}
    L = Layer(16742); rect(L, 740, 470, 1180, 830, (104, 74, 50)); rect(L, 790, 520, 1130, 830, (8, 7, 8)); rect(L, 710, 440, 1210, 486, (124, 90, 60)); [L.oval(700 + q * 66, 440 - (q % 2) * 18, 46, 32, (92, 90, 86)) for q in range(9)]; [band(L, [(960 + sd * 30, 700), (960 + sd * 120, 1000)], 9, (130, 132, 138)) for sd in (-1, 1)]; p['mouth'] = (L, FIG, lambda im, off: text_on(im, off, 960, 463, 'MINE 4', FCB, 30, (30, 20, 14)))
    L = Layer(16743); g = R(4)
    for q in range(90): x = g.normal(960, 210); y = 850 - max(0, 330 - abs(x - 960) * 1.0) * g.random(); r = g.uniform(26, 82); a0 = g.uniform(0, 6); L.fill([(x + math.cos(a0 + j * 1.25) * r, y + math.sin(a0 + j * 1.25) * r * .75) for j in range(5)], dark((98, 94, 90), g.uniform(.6, 1.15)), smooth=False)
    p['rubble'] = (L, FIG)
    return cv, p, {}


@piece_set
def tent():
    def d(s, g):
        full(s, (176, 178, 160)); [s.fill([(960, -260), (x, 860), (x + 190, 860)], dark((190, 192, 172), .9 + .1 * (i % 2)), smooth=False) for i, x in enumerate(range(-200, 2000, 190))]; s.fill([(-20, 850), (1940, 850), (1940, 1100), (-20, 1100)], (122, 112, 94)); rect(s, 1240, 640, 1760, 680, (210, 214, 214)); [rect(s, x, 680, x + 14, 900, (120, 124, 126)) for x in (1260, 1720)]; [(rect(s, 1300 + q * 70, 580, 1324 + q * 70, 640, (220, 236, 240)), rect(s, 1300 + q * 70, 610, 1324 + q * 70, 640, (196, 60, 56))) for q in range(5)]; rect(s, 100, 640, 560, 690, (226, 230, 228)); [rect(s, x, 690, x + 14, 900, (120, 124, 126)) for x in (120, 530)]
        s.oval(960, 130, 46, 46, (255, 246, 210))
    cv = plate((176, 178, 160), (130, 124, 106), 16761, d); p = {}
    A = dict(face='cough')
    p['a'] = man(640, 1000, 0.45, 16770, DOC, head=14, sh_l=20, el_l=140, hand_l='fist', look=(1, 0), **A); p['b'] = man(1010, 1010, 0.45, 16771, dict(DOC, hair='long'), head=-14, sh_r=-20, el_r=-140, hand_r='fist', **A); p['c'] = man(1390, 1000, 0.45, 16772, dict(DOC, skin=(170, 126, 98)), head=10, sh_l=40, el_l=120, hand_l='open', **A)
    return cv, p, {}


# ================================================================ lift, handle
@piece_set
def lift():
    def d(s, g):
        full(s, (120, 112, 104)); s.fill([(-20, -20), (380, 120), (380, 900), (-20, 1100)], (150, 140, 128), smooth=False); s.fill([(1940, -20), (1540, 120), (1540, 900), (1940, 1100)], (144, 134, 122), smooth=False); rect(s, 380, 120, 1540, 900, (176, 166, 152)); rect(s, 957, 120, 963, 900, (110, 102, 94)); box(s, 380, 120, 1540, 900, 6, (110, 102, 94)); s.fill([(380, 900), (1540, 900), (1940, 1100), (-20, 1100)], (86, 78, 74), smooth=False); s.fill([(-20, -20), (1940, -20), (1540, 120), (380, 120)], (200, 194, 180), smooth=False); rect(s, 700, 30, 1220, 80, (255, 252, 236)); rect(s, 380, 640, 1540, 660, (130, 122, 112)); rect(s, 1580, 420, 1660, 700, (90, 92, 96)); [s.oval(1620, 460 + q * 50, 15, 15, (240, 214, 130) if q == 1 else (190, 192, 196)) for q in range(5)]
    cv = plate((120, 112, 104), (90, 84, 78), 16801, d); p = {}
    p['c'] = man(960, 1030, 0.5, 16810, WORK[4], face='cough', head=8, sh_l=24, el_l=130, hand_l='fist'); p['l'] = man(580, 1040, 0.5, 16811, WORK[1], look=(1, 0)); p['r'] = man(1340, 1040, 0.5, 16812, WORK[2], look=(-1, 0)); p['l2'] = man(580, 1040, 0.5, 16813, WORK[1], look=(1, 0), face='afraid'); p['r2'] = man(1340, 1040, 0.5, 16814, WORK[2], look=(-1, 0), face='afraid')
    return cv, p, {}


@piece_set
def handle():
    def d(s, g):
        full(s, (126, 96, 70)); [band(s, [(x + 14 * math.sin(x), -10), (x - 14 * math.sin(x), 1090)], 4, (108, 80, 58)) for x in range(0, 1940, 74)]; rect(s, 1500, -20, 1940, 1100, (196, 190, 176)); rect(s, 1470, -20, 1510, 1100, (90, 68, 50)); rect(s, 1160, 300, 1320, 820, (150, 154, 160)); box(s, 1172, 312, 1308, 808, 4, (110, 114, 120)); s.oval(1240, 700, 18, 18, (20, 20, 22)); rect(s, 1232, 700, 1248, 748, (20, 20, 22))
        band(s, [(1240, 470), (1240, 476), (820, 470)], 74, INKC); band(s, [(1240, 470), (820, 470)], 66, (150, 154, 162)); band(s, [(1240, 456), (820, 456)], 24, (206, 210, 216)); s.oval(1240, 470, 58, 58, (170, 174, 180)); s.oval(820, 470, 33, 33, (150, 154, 162))
    cv = plate((126, 96, 70), (90, 68, 50), 16821, d); p = {}
    L = Layer(16822); limb(L, (800, 1240), (890, 850), 104, 92, WORK[2]['skin']); hand(L, (900, 830), 172, 'grip', 5.4, WORK[2]['skin'], side=1, nails=False); L.fill([(640, 1100), (700, 960), (990, 1010), (960, 1100)], WORK[2]['shirt'], smooth=False); p['hand'] = (L, dict(rim_rgb=(210, 200, 184), shadow=(12, 16)))
    return cv, p, {}


# ================================================================ close faces
@piece_set
def close():
    def d(s, g): full(s, (72, 84, 90)); [band(s, [(x, -10), (x, 1100)], 5, (62, 74, 80)) for x in range(0, 1960, 240)]; s.oval(960, 420, 700, 420, (88, 102, 108))
    cv = plate((72, 84, 90), (44, 52, 58), 16901, d); p = {}; K = 1.5; Y = 720; rim = (220, 214, 200)
    f = lambda nm, i, dress, after=None, **kw: p.__setitem__(nm, man(960, Y, K, 16910 + i, dress, after=after, feet=False, rim=rim, **kw))
    def tissue(l, m): hx, hy = head_of(m); k = m.k; cover(l, [(hx - 70 * k, hy + 40 * k), (hx - 20 * k, hy + 26 * k), (hx + 30 * k, hy + 40 * k), (hx + 76 * k, hy + 34 * k), (hx + 60 * k, hy + 120 * k), (hx + 10 * k, hy + 150 * k), (hx - 56 * k, hy + 126 * k)], (246, 246, 242), True); hand(l, (hx + 30 * k, hy + 330 * k), 180, 'grip', 1.7 * k, m.p['skin'], side=-1); limb(l, (hx + 260 * k, hy + 640 * k), (hx + 40 * k, hy + 320 * k), 62 * k, 44 * k, m.p['shirt'])
    f('sick', 0, WORK[4], face='sick', look=(0, .3)); f('tissue', 1, WORK[4], after=tissue, face='sick'); f('cough', 2, WORK[4], face='cough', head=6); f('fear', 3, ORANGE, face='afraid')
    f('n_tired', 4, NORA, after=badge, face='tired', look=(0, .4)); f('n_afraid', 5, NORA, after=badge, face='afraid')
    def rub(l, m):
        badge(l, m); hx, hy = head_of(m); k = m.k; hand(l, (hx + 104 * k, hy + 108 * k), 140, 'fist', 1.7 * k, m.p['skin'], side=-1); limb(l, (hx + 330 * k, hy + 560 * k), (hx + 112 * k, hy + 116 * k), 58 * k, 42 * k, m.p['shirt'])
    f('n_rub', 6, NORA, after=rub, face='tired', head=8)
    def hush(l, m):
        badge(l, m); hx, hy = head_of(m); k = m.k
        for sd in (-1, 1): hand(l, (hx + sd * 150 * k, hy + 190 * k), sd * 128 + (0 if sd > 0 else 0), 'open', 1.75 * k, m.p['skin'], side=-sd); limb(l, (hx + sd * 330 * k, hy + 640 * k), (hx + sd * 152 * k, hy + 186 * k), 58 * k, 42 * k, m.p['shirt'])
    f('n_hush', 7, NORA, after=hush, face='hush', look=(0, 0))
    f('n_smile', 8, NORAC, face='smile', look=(0, 0)); f('n_clean', 9, NORA, after=badge, face='smile', look=(0, 0)); f('n_calm', 10, NORAC, face='smile', look=(-.7, .6), head=-8)
    def rubg(l, m):
        hx, hy = head_of(m); k = m.k; hand(l, (hx + 104 * k, hy + 108 * k), 140, 'fist', 1.5 * k, m.p['skin'], side=-1); limb(l, (hx + 330 * k, hy + 560 * k), (hx + 112 * k, hy + 116 * k), 54 * k, 38 * k, m.p['shirt'])
    f('g_rub', 11, GIRL, after=rubg, face='sick', head=6); f('g_sick', 12, GIRL, face='sick', look=(0, -.6))
    L = Layer(16930); rect(L, 1240, 560, 1560, 960, (244, 242, 232)); rect(L, 1264, 584, 1536, 850, (170, 200, 214)); man(1400, 1100, 0.5, 0, GIRL, L=L, face='smile', feet=False) if 0 else None
    m = P2(1400, 800, 0.62, **{**GIRL, 'face': 'smile'}); m.draw(L); clip_rect(L, 1240, 560, 1560, 960); a = np.asarray(L.ink).copy(); a[850 * SS:] = 0; a[:, :1264 * SS] = 0; a[:, 1536 * SS:] = 0; L.ink = Image.fromarray(a); L.di = ImageDraw.Draw(L.ink); rect(L, 1240, 850, 1560, 960, (244, 242, 232)); rect(L, 1240, 560, 1264, 960, (244, 242, 232)); rect(L, 1536, 560, 1560, 960, (244, 242, 232))
    hand(L, (1330, 1120), 178, 'grip', 3.0, NORA['skin'], side=1); p['photo'] = (L, dict(rim_rgb=(220, 214, 200), shadow=(10, 14)))
    return cv, p, dict(face=[960, 495])


@piece_set
def eye():
    cv = background((40, 34, 34), (20, 16, 18), 17001); p = {}; sk = NORA['skin']
    for nm, r, lid in (('wide', 120, 1.0), ('narrow', 42, .82), ('calm', 96, .8)):
        L = Layer(17002 + int(r)); full(L, sk); L.shade(oval=(960, 600, 760, 420), k=(.78, .72, .76), blur=80); H_ = 290 * lid
        top = [(960 + u * 640, 560 - H_ * (1 - abs(u) ** 2.2)) for u in np.linspace(-1, 1, 30)]; bot = [(960 + u * 640, 560 + H_ * .74 * (1 - abs(u) ** 2.4)) for u in np.linspace(1, -1, 30)]
        L.fill(top + bot, (246, 240, 234), smooth=False); L.shade(top + [(1600, 500), (320, 500)], k=(.72, .68, .74), blur=40)
        ir = Layer(1); L2 = L; cx, cy, ri = 960, 540, 232; pts = [(cx + math.cos(a) * ri, min(max(cy + math.sin(a) * ri, 560 - H_ * .99), 560 + H_ * .72)) for a in np.linspace(0, 6.28, 90)]
        L.fill(pts, (58, 42, 32), smooth=False); L.fill([(cx + (x - cx) * .93, cy + (y - cy) * .97) for x, y in pts], (116, 84, 56), smooth=False); g = R(5)
        for q in range(70): a = q * 6.283 / 70; r1 = 214 * g.uniform(.8, 1); y1 = cy + math.sin(a) * r1; (560 - H_ * .95 < y1 < 560 + H_ * .68) and L.stroke([(cx + math.cos(a) * r * 1.05, cy + math.sin(a) * r * 1.05), (cx + math.cos(a) * r1, y1)], 4, (156, 118, 78) if q % 2 else (84, 60, 40))
        L.oval(cx, cy, r, r, (8, 6, 8)); 
        L.dot(cx - 96, cy - 110, 34, (255, 255, 255)); L.dot(cx + 84, cy + 80, 13, (230, 230, 236))
        L.stroke(top, 26, (40, 26, 26)); L.stroke(bot, 9, (150, 104, 92)); [L.stroke([(960 + u * 640, 560 - H_ * (1 - abs(u) ** 2.2)), (960 + u * 730, 560 - H_ * (1 - abs(u) ** 2.2) - 74)], 11, (34, 22, 22)) for u in np.linspace(-.92, .95, 15)]
        L.stroke([(330, 440), (700, 200), (1220, 190), (1580, 410)], 9, (170, 128, 110)); L.stroke([(300, 130), (700, -10), (1240, -14), (1640, 130)], 74, (50, 34, 30)); p[nm] = (L, NONE)
    return cv, p, {}


# ================================================================ hands that change
@piece_set
def hands():
    def d(s, g): full(s, (58, 26, 30)); s.oval(960, 540, 760, 480, (92, 34, 38)); s.oval(960, 540, 480, 330, (128, 44, 46))
    cv = plate((58, 26, 30), (26, 12, 16), 17101, d); p = {}; sk = (214, 172, 144); rim = dict(rim_rgb=(236, 214, 200), shadow=(12, 18))
    def base(i, pose='open', c=sk, sp=6.6): L = Layer(17110 + i); t = hand(L, (960, 860), 180, pose, sp, c, side=1); limb(L, (960, 1320), (960, 900), 130, 112, ORANGE['shirt']); return L, t
    L, t = base(0); p['normal'] = (L, rim)
    L = Layer(17111); w0 = Layer(9); t = hand(w0, (960, 860), 180, 'open', 6.6, sk, side=1); T_ = t[1:]
    for a, b in zip(T_, T_[1:]): L.fill([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 70), b, (960, 700)], (190, 120, 104), smooth=False)
    L.fill([t[0], (t[0][0] + (T_[0][0] - t[0][0]) * .4, (t[0][1] + T_[0][1]) / 2 + 60), T_[0], (960, 740)], (190, 120, 104), smooth=False); hand(L, (960, 860), 180, 'open', 6.6, sk, side=1); limb(L, (960, 1320), (960, 900), 130, 112, ORANGE['shirt']); p['web'] = (L, rim)
    L, t = base(2, 'fist', (196, 140, 112), 8.0)
    for q in range(4): x = 822 + q * 92; L.fill([(x - 42, 500), (x - 8, 300), (x + 8, 300), (x + 42, 500), (x, 530)], INKC, smooth=False); L.fill([(x - 36, 496), (x - 4, 312), (x + 4, 312), (x + 36, 496), (x, 520)], (234, 226, 204), smooth=False)
    p['bone'] = (L, rim)
    L, t = base(3, 'reach', (176, 132, 116))
    for a in t: u = (a[0] - 960, a[1] - 860); n_ = math.hypot(*u); u = (u[0] / n_, u[1] / n_); L.fill([(a[0] - u[1] * 28 - u[0] * 20, a[1] + u[0] * 28 - u[1] * 20), (a[0] + u[0] * 190 + 24, a[1] + u[1] * 190), (a[0] + u[1] * 28 - u[0] * 20, a[1] - u[0] * 28 - u[1] * 20)], (36, 28, 30), smooth=False)
    p['claw'] = (L, rim)
    return cv, p, {}


@piece_set
def crowd():
    def d(s, g): full(s, (54, 60, 70)); s.oval(960, 1000, 1000, 240, (74, 82, 92))
    cv = plate((54, 60, 70), (30, 34, 42), 17201, d); p = {}
    for nm, sick in (('many', 0), ('coughs', 1)):
        L = []; pos = [(x, y) for y, n in ((800, 9), (900, 8), (1010, 7)) for x in np.linspace(130 + (y % 7) * 8, 1790, n)]
        for i, (x, y) in enumerate(pos):
            if y == 1010 and 700 < x < 1200 and abs(x - 960) < 130: continue
            k = .24 + (y - 800) * .0006; L.append(man(x, y, k, 17202 + i, WORK[(i * 5 + 1) % 8], face='cough' if sick and i % 3 else 'normal', head=(8 if sick else 0) * (-1) ** i, look=((960 - x) / 960, 0) if not sick else (0, 0)))
        p[nm] = group(L)
    p['one'] = man(960, 1030, 0.46, 17205, WORK[5]); p['alone'] = man(960, 1000, 0.34, 17206, WORK[5], look=(-1, 0), head=-4); p['clean'] = man(960, 1030, 0.46, 17207, WORK[5], face='smile')
    return cv, p, {}


# ================================================================ hall, doors, beds, cot
@piece_set
def hall():
    def d(s, g):
        full(s, (92, 100, 106)); panels(s, -20, 880, 384, (120, 128, 132), rows=1); s.fill([(-20, 880), (1940, 880), (1940, 1100), (-20, 1100)], (84, 86, 88)); rect(s, -20, 880, 1940, 896, (220, 176, 40)); rect(s, -20, -20, 1940, 70, (70, 76, 82)); [rect(s, 120 + q * 384, 20, 320 + q * 384, 46, (250, 250, 236)) for q in range(5)]
        for i in range(5): x = 62 + i * 384; steel_door(s, x, 260, x + 260, 880, (134, 142, 148)); s.oval(x + 130, 180, 44, 44, (40, 44, 48))
    cv = plate((92, 100, 106), (70, 74, 78), 17301, d); p = {}
    for i in range(5): L = Layer(17310 + i); L.oval(192 + i * 384, 180, 38, 38, (236, 230, 214)); p['n%d' % (i + 1)] = (L, NONE, (lambda im, off, i=i: text_on(im, off, 192 + i * 384, 180, str(i + 1), FI, 50, (30, 28, 28))))
    L = Layer(17320); rect(L, 62 + 384 * 0 - 0, 868, 322, 884, (90, 160, 186)); L.oval(200, 912, 190, 24, (90, 160, 186)); p['wet1'] = (L, NONE)
    L = Layer(17321); [man(x, 1010, .4, 0, ORANGE | dict(hair_c=c, skin=sk), L=L, look=(0, 0), face='stern') for x, c, sk in ((192, (46, 34, 28), (206, 168, 140)), (576, (20, 16, 16), (196, 140, 112)), (960, (120, 110, 104), (222, 188, 164)), (1344, (110, 70, 40), (226, 190, 166)), (1728, (60, 44, 30), (170, 124, 94)))]; p['five'] = (L, FIG)
    return cv, p, {}


@piece_set
def doors():
    def d(s, g): full(s, (60, 58, 66)); panels(s, -20, 900, 480, (74, 72, 82), rows=1); s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (48, 46, 52)); [(rect(s, x - 24, 236, x + 384, 900, (36, 34, 40)), rect(s, x, 260, x + 360, 900, c)) for x, c in ((400, (110, 134, 130)), (1160, (8, 7, 9)))]; box(s, 424, 284, 736, 880, 5, (84, 106, 102)); s.oval(724, 600, 14, 14, (210, 190, 120))
    cv = plate((60, 58, 66), (36, 34, 40), 17321, d); p = {}
    L = Layer(17330); rect(L, 1160, 260, 1520, 900, (150, 62, 56)); box(L, 1184, 284, 1496, 880, 5, (112, 42, 40)); L.oval(1190, 600, 14, 14, (210, 190, 120)); p['shut'] = (L, NONE)
    L = Layer(17331); rect(L, 440, 140, 720, 210, (226, 224, 212)); p['calm'] = (L, FIG, lambda im, off: text_on(im, off, 580, 176, 'CALM', FI, 54, (40, 80, 74)))
    L = Layer(17332); rect(L, 1190, 140, 1490, 210, (226, 224, 212)); p['afraid'] = (L, FIG, lambda im, off: text_on(im, off, 1340, 176, 'AFRAID', FI, 54, (170, 30, 30)))
    return cv, p, {}


@piece_set
def beds():
    def d(s, g):
        full(s, (134, 146, 144)); rect(s, -20, -20, 1940, 430, (152, 164, 160)); s.fill([(-20, 640), (1940, 640), (1940, 1100), (-20, 1100)], (112, 120, 118)); [(rect(s, 200 + q * 420, 90, 380 + q * 420, 330, (90, 100, 100)), rect(s, 212 + q * 420, 102, 368 + q * 420, 318, (56, 70, 90)), rect(s, 286 + q * 420, 102, 294 + q * 420, 318, (90, 100, 100))) for q in range(4)]
        for i in range(5):
            x = 40 + i * 384; y = 690; rect(s, x, y - 170, x + 290, y - 150, (90, 98, 100)); [rect(s, x + q * 40, y - 160, x + q * 40 + 8, y, (90, 98, 100)) for q in range(8)]; s.fill([(x, y - 40), (x + 290, y - 40), (x + 320, y + 230), (x - 30, y + 230)], (228, 232, 228), smooth=False); s.fill([(x + 40, y - 60), (x + 250, y - 60), (x + 256, y + 10), (x + 34, y + 10)], (246, 248, 244)); rect(s, x - 34, y + 226, x + 324, y + 250, (90, 98, 100)); [rect(s, x + q, y + 250, x + q + 16, y + 330, (90, 98, 100)) for q in (-26, 300)]
            s.fill([(x - 6, y + 60), (x + 296, y + 60), (x + 320, y + 230), (x - 30, y + 230)], (164, 186, 190), smooth=False)
    return plate((134, 146, 144), (100, 108, 106), 17341, d), dict(dummy=(_dot(), NONE)), {}


@piece_set
def cot():
    def d(s, g):
        full(s, (170, 178, 176)); panels(s, -20, 800, 384, (190, 198, 194), rows=2); s.fill([(-20, 800), (1940, 800), (1940, 1100), (-20, 1100)], (140, 146, 144)); rect(s, 460, 640, 1460, 720, (238, 240, 236)); rect(s, 460, 720, 1460, 770, (104, 112, 114)); [rect(s, x, 770, x + 24, 920, (104, 112, 114)) for x in (500, 1396)]; s.fill([(480, 600), (690, 590), (700, 650), (474, 656)], (250, 252, 248)); s.oval(1560, 240, 92, 92, (70, 76, 80)); s.oval(1560, 240, 80, 80, (244, 242, 232)); [band(s, [(1560 + math.cos(a) * 64, 240 + math.sin(a) * 64), (1560 + math.cos(a) * 74, 240 + math.sin(a) * 74)], 4, (40, 40, 42)) for a in np.arange(0, 6.2, .5236)]; steel_door(s, 100, 260, 340, 800, (140, 148, 152))
    cv = plate((170, 178, 176), (130, 136, 134), 17361, d); p = {}
    m = P2(960, 330, .5, **{**ORANGE, 'hair_c': (110, 70, 40), 'skin': (226, 190, 166), 'face': 'cough', 'kneel': True, 'sh_r': -30, 'el_r': 80, 'sh_l': 30, 'el_l': -80, 'hand_r': 'fist', 'hand_l': 'fist'}); L = Layer(17370); J = m.J()
    m.draw(L)
    for sd, x in (('r', -60), ('l', 60)): limb(L, J['hip_' + sd], (960 + x * 1.5, 700), 34, 28, ORANGE['pants']); limb(L, (960 + x * 1.5, 690), (960 + x * 1.3, 900), 27, 20, ORANGE['pants']); rect(L, 960 + x * 1.3 - 26, 886, 960 + x * 1.3 + 26, 922, ORANGE['boots'])
    p['man'] = (L, FIG)
    L = Layer(17371); w = (250, 250, 246)
    for sd in (-1, 1):
        for q in range(6): a = (960 + sd * 60, 420 + q * 16); b = (960 + sd * (420 - q * 40), 200 + q * 90); band(L, [a, ((a[0] + b[0]) / 2, min(a[1], b[1]) - 30 + q * 20), b], 34 - q * 2, w)
    p['wings'] = (fade(L, .5), NONE)
    return cv, p, {}


# ================================================================ shaft, wrist
BOX = (720, 420, 1200, 880)


@piece_set
def shaft():
    def d(s, g):
        full(s, (30, 27, 28))
        for i in range(330): sd = g.choice((-1, 1)); y = g.uniform(-20, 1100); x = 960 + sd * (430 + 540 * g.random()); r = g.uniform(30, 90); a0 = g.uniform(0, 6); s.fill([(x + math.cos(a0 + q * 1.25) * r, y + math.sin(a0 + q * 1.25) * r * .7) for q in range(5)], dark((66, 58, 56), g.uniform(.5, 1.2) * (1.1 - y / 1500)), smooth=False)
        s.fill([(560, -20), (1360, -20), (1300, 1100), (620, 1100)], (12, 11, 13), smooth=False); [rect(s, 540, y, 1380, y + 20, (84, 62, 46)) for y in (30,)]; s.oval(960, 1090, 330, 110, (4, 4, 5))
        for x in (560, 1340): band(s, [(x, -20), (x + (960 - x) * .1, 1100)], 14, (96, 70, 50))
    cv = plate((30, 27, 28), (8, 7, 8), 17401, d); p = {}
    L = Layer(17410); band(L, [(960, -40), (960, 380)], 14, INKC); band(L, [(960, -40), (960, 380)], 9, (170, 174, 180)); L.oval(960, 392, 26, 26, (120, 124, 130)); L.oval(960, 392, 12, 12, (20, 20, 22)); p['cable'] = (L, NONE)
    x0, y0, x1, y1 = BOX
    L = Layer(17411); rect(L, x0, y0, x1, y1, (170, 200, 212)); fade(L, .22); p['glassb'] = (L, NONE)
    def sit(nm, i, **kw):
        L = Layer(17412 + i); m = P2(950, 610, .34, **{**ORANGE, 'hair_c': (60, 44, 30), 'skin': (186, 140, 110), 'kneel': True, **kw}); J = m.J(); m.draw(L)
        for sd, u in (('r', -1), ('l', 1)): h = J['hip_' + sd]; limb(L, h, (h[0] + u * 80, 760), 24, 20, ORANGE['pants']); limb(L, (h[0] + u * 80, 760), (h[0] + u * 50, 852), 20, 15, ORANGE['pants']); rect(L, h[0] + u * 50 - 20, 844, h[0] + u * 50 + 20, 868, ORANGE['boots'])
        p[nm] = (L, FIG)
    sit('five', 0, face='afraid', sh_r=-46, el_r=-100, sh_l=46, el_l=100, hand_r='open', hand_l='open'); sit('reach', 1, face='up', look=(1, -1), sh_l=150, el_l=10, hand_l='open', sh_r=-20); sit('rest', 2, face='smile', sh_r=-16, sh_l=16)
    L = Layer(17416); box(L, x0, y0, x1, y1, 12, (214, 228, 234)); box(L, x0 + 40, y0 - 0, x1 - 40, y1, 3, (150, 170, 180)); rect(L, x0 - 10, y0 - 22, x1 + 10, y0, (110, 116, 122)); rect(L, x0 - 10, y1, x1 + 10, y1 + 22, (110, 116, 122)); [L.oval(1130 + q * 22, 470, 7, 7, (10, 10, 12)) for q in range(3)]; p['frame'] = (L, FIG)
    L = Layer(17417); rect(L, 830, 900, 1090, 990, (30, 32, 36)); rect(L, 846, 914, 1074, 976, (12, 8, 8)); p['timer'] = (L, FIG)
    return cv, p, dict(box=list(BOX), timer=[960, 946], air=[1152, 470])


@piece_set
def wrist():
    def d(s, g): full(s, (26, 26, 30)); s.oval(500, 540, 800, 560, (52, 54, 62))
    cv = plate((26, 26, 30), (12, 12, 14), 17421, d); p = {}; sk = (186, 140, 110)
    L = Layer(17422); limb(L, (300, 640), (860, 526), 112, 84, sk); hand(L, (840, 530), -104, 'relaxed', 5.0, sk, side=1); L.fill([(-40, 520), (560, 468), (590, 712), (-40, 900)], ORANGE['shirt'], smooth=False); L.fill([(500, 472), (566, 466), (598, 712), (530, 730)], ORANGE['shirt_d'], smooth=False); p['arm'] = (L, dict(rim_rgb=(214, 200, 186), shadow=(12, 16)))
    L = Layer(17423); rect(L, 1420, -20, 1460, 1100, (190, 214, 224)); fade(L, .55); L.stroke([(1420, -20), (1420, 1100)], 5, (230, 244, 250), taper=False); L.stroke([(1460, -20), (1460, 1100)], 5, (230, 244, 250), taper=False); p['wall'] = (L, NONE)
    L = Layer(17424); L.oval(1440, 330, 34, 50, (10, 10, 12)); L.stroke(ell(1440, 330, 36, 52), 6, (230, 244, 250), taper=False); p['hole'] = (L, NONE)
    return cv, p, dict(wr=[720, 520], hole=[1440, 330])


# ================================================================ lab
@piece_set
def lab():
    def d(s, g):
        full(s, (118, 132, 138)); panels(s, -20, 800, 320, (150, 164, 168), rows=2); s.fill([(-20, 800), (1940, 800), (1940, 1100), (-20, 1100)], (100, 108, 112)); [band(s, [(q * 200 - 60, 800), (q * 250 - 340, 1100)], 2, (80, 88, 92)) for q in range(12)]
        steel_door(s, 1480, 260, 1780, 800, (128, 136, 142)); rect(s, 80, 560, 660, 600, (214, 218, 218)); rect(s, 100, 600, 640, 800, (116, 126, 132)); [rect(s, 120 + q * 130, 620, 236 + q * 130, 780, (132, 142, 148)) for q in range(4)]
        for q, c in enumerate(((190, 60, 56), (220, 236, 240), (90, 150, 170), (190, 60, 56))): rect(s, 150 + q * 60, 500, 176 + q * 60, 560, (226, 240, 244)); rect(s, 150 + q * 60, 526, 176 + q * 60, 560, c)
        rect(s, 1010, 120, 1190, 220, (50, 56, 62)); [band(s, [(1022, 134 + q * 16), (1178, 134 + q * 16)], 5, (16, 18, 22)) for q in range(6)]                                      # the vent
        rect(s, 740, 100, 900, 230, (46, 50, 56)); s.oval(820, 165, 48, 48, (20, 22, 26)); s.oval(820, 165, 38, 38, (70, 76, 82)); s.oval(820, 165, 14, 14, (24, 26, 30))                       # the speaker
    cv = plate((118, 132, 138), (90, 98, 104), 17501, d); p = {}
    def tray(l, m): w = m.J()['wr_l']; rect(l, w[0] - 30, w[1] - 8, w[0] + 110, w[1] + 4, (200, 206, 208))
    p['tech'] = man(860, 1000, .44, 17510, LABS, after=tray, sh_l=50, el_l=40, hand_l='open', face='normal', look=(1, .4)); p['tech_af'] = man(860, 1000, .44, 17511, LABS, sh_l=60, el_l=60, sh_r=-60, el_r=-60, hand_l='open', hand_r='open', face='afraid')
    L = Layer(17512); rect(L, 1040, 560, 1064, 640, (226, 240, 244)); rect(L, 1040, 590, 1064, 640, BLOOD); p['glass'] = (L, FIG)
    L = Layer(17513); g = R(6)
    L.oval(1060, 990, 120, 22, (170, 34, 36)); [L.fill([(1060 + g.uniform(-150, 150), 985 + g.uniform(-26, 26)) if j == 0 else (1060 + g.uniform(-150, 150), 985 + g.uniform(-26, 26)) for j in range(1)] * 1 + [(1060 + q * 24 - 150, 960 + (q % 4) * 14), (1076 + q * 24 - 150, 986 + (q % 3) * 10)], (226, 240, 244), smooth=False) for q in range(12)]; p['shards'] = (L, FIG)
    def seat(nm, i, x, dress, k=.44, **kw):
        L = Layer(17520 + i); m = P2(x, 560, k, **{**dress, 'kneel': True, **kw}); J = m.J(); m.draw(L); badge(L, m)
        for sd, u in (('r', -1), ('l', 1)): h = J['hip_' + sd]; limb(L, h, (h[0] + u * 70, h[1] - 110), 28, 22, dress['pants']); limb(L, (h[0] + u * 70, h[1] - 110), (h[0] + u * 96, h[1] + 100), 22, 17, dress['pants']); L.oval(h[0] + u * 104, h[1] + 108, 34, 18, dress['boots'])
        for sd in 'rl': limb(L, J['el_' + sd], J['wr_' + sd], 18, 14, dress['shirt']); hand(L, J['wr_' + sd], -math.degrees(math.atan2(J['wr_' + sd][0] - J['el_' + sd][0], J['wr_' + sd][1] - J['el_' + sd][1])), kw.get('hand_' + sd, 'relaxed'), 1.3 * k, dress['skin'], side=1 if sd == 'r' else -1)
        p[nm] = (L, FIG)
    seat('nora', 0, 960, NORA, face='tired', look=(0, .6), sh_r=-22, el_r=50, sh_l=22, el_l=-50); seat('nora_rub', 1, 960, NORA, face='tired', look=(0, .6), head=6, sh_r=-22, el_r=50, sh_l=34, el_l=146, hand_l='fist'); seat('nora_af', 2, 960, NORA, face='afraid', sh_r=-26, el_r=130, sh_l=26, el_l=-130, hand_r='open', hand_l='open')
    L = Layer(17530); [man(x, 1000, .42, 0, w, L=L, face='afraid', look=(1, 0), sh_r=-20 - q * 5, el_r=-40) for q, (x, w) in enumerate(((340, LABS), (560, WORK[1]), (1180, dict(LABS, hair='long')), (1400, WORK[2])))]; p['others'] = (L, FIG)
    # the changed: black paper shapes, no detail
    blk = (14, 12, 16); S_ = dict(shirt=blk, shirt_d=blk, pants=blk, pants_d=blk, boots=blk, skin=blk, hair='bald', face='none', collar=False)
    def shape(nm, i, x, yf, k, extra, **kw):
        L = Layer(17540 + i); m = P2(x, S8.feet(yf, k), k, **{**S_, **kw}); m.draw(L); extra(L, m); L.ops = []; L.ink = Image.new('RGBA', L.ink.size, (0, 0, 0, 0)); p[nm] = (L, dict(rim_rgb=(150, 60, 56), shadow=(8, 10)))
    def claws(l, m):
        J = m.J()
        for sd in 'rl':
            w = J['wr_' + sd]; e = J['el_' + sd]; a = math.atan2(w[1] - e[1], w[0] - e[0])
            for q in (-.36, -.12, .12, .36): b = (w[0] + math.cos(a + q) * 60, w[1] + math.sin(a + q) * 60); t = (w[0] + math.cos(a + q * .8) * 190, w[1] + math.sin(a + q * .8) * 190 + 14); l.fill([(b[0] - math.sin(a) * 9, b[1] + math.cos(a) * 9), t, (b[0] + math.sin(a) * 9, b[1] - math.cos(a) * 9), w], blk, smooth=False)
        for q in range(5): y = m.y + 60 + q * 40; l.fill([(m.x - 60, y), (m.x - 120, y - 26), (m.x - 56, y + 24)], blk, smooth=False)
    shape('claws', 0, 1150, 1000, .5, claws, sh_l=100, el_l=-6, sh_r=74, el_r=20, head=16, hip_r=-24, hip_l=14)
    def split(l, m): [l.fill([(m.x - 80 + q * 34, m.y + 90), (m.x - 90 + q * 40 , m.y - 40 - (q % 2) * 50), (m.x - 56 + q * 34, m.y + 90)], blk, smooth=False) for q in range(6)]; J = m.J(); [limb(l, J['sh_' + sd], J['el_' + sd], 50, 32, blk, bulge=16) for sd in 'rl']
    shape('split', 1, 1240, 1010, .52, split, sh_l=40, el_l=60, sh_r=-40, el_r=-60, head=22, hand_l='claw', hand_r='claw')
    L = Layer(17543)                                                      # thin enough for the vent
    for a, b, c in (((1100, 950), (1130, 620), (1098, 250)),): band(L, soften([a, b, c], 80), 40, blk)
    band(L, soften([(1118, 420), (1010, 330), (1040, 170)], 40), 15, blk); band(L, soften([(1112, 420), (1230, 330), (1160, 176)], 40), 15, blk); band(L, soften([(1102, 940), (1040, 1000), (1000, 1020)], 30), 17, blk); band(L, soften([(1104, 940), (1170, 990), (1220, 1014)], 30), 17, blk); L.oval(1098, 226, 30, 56, blk)
    [band(L, soften([(1040, 180), (1030 + q * 14, 150), (1026 + q * 16, 110)], 9), 5, blk) for q in range(4)]; p['thin'] = (L, dict(rim_rgb=(150, 60, 56), shadow=(8, 10)))
    L = Layer(17550); [man(x, 1010, .46, 0, SUIT, after=rifle(-1), L=L, face='none', **GUN) for x in (1240, 1520, 1790)]; p['suits'] = (L, dict(rim_rgb=(150, 154, 158), shadow=(4, 6)))
    return cv, p, dict(spk=[820, 165], drop=[1052, 600])


# ================================================================ ward
@piece_set
def ward():
    def d(s, g):
        full(s, (170, 184, 184)); panels(s, -20, 760, 384, (194, 206, 204), rows=2); s.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (138, 148, 148)); rect(s, 1320, 110, 1640, 430, (120, 130, 132)); rect(s, 1340, 130, 1620, 410, (250, 236, 196)); rect(s, 1476, 130, 1484, 410, (120, 130, 132)); s.fill([(1340, 410), (1620, 410), (1240, 1100), (660, 1100)], (206, 208, 190), smooth=False)
        rect(s, 420, 440, 450, 800, (110, 118, 120)); rect(s, 440, 640, 1360, 740, (240, 242, 238)); rect(s, 440, 740, 1360, 780, (104, 112, 114)); [rect(s, x, 780, x + 22, 930, (104, 112, 114)) for x in (460, 1320)]; s.fill([(470, 580), (700, 566), (716, 646), (466, 656)], (252, 252, 248))
    cv = plate((170, 184, 184), (130, 140, 140), 17601, d); p = {}
    def bedp(nm, i, face, dy, **kw):
        L = Layer(17610 + i); m = P2(720, 620 + dy, .46, **{**NORA, 'kneel': True, 'face': face, **kw}); m.draw(L); badge(L, m); clip_rect(L, 0, 0, 1920, 748); a = np.asarray(L.ink).copy(); a[748 * SS:] = 0; L.ink = Image.fromarray(a); L.di = ImageDraw.Draw(L.ink); L.fill([(560, 700), (760, 664), (1100, 690), (1340, 700), (1366, 800), (560, 800)], (150, 178, 186)); [L.stroke([(700 + q * 130, 690), (720 + q * 130, 790)], 4, (118, 146, 156)) for q in range(5)]; p[nm] = (L, FIG)
    bedp('asleep', 0, 'sleep', 0, head=-14, sh_r=-8, sh_l=8); bedp('awake', 1, 'smile', -70, look=(1, -.3), sh_r=-16, sh_l=16)
    def torch(l, m): hazmat(l, m); w = m.J()['wr_r']; l.capsule(w, (w[0] - 60, w[1] - 14), 12, 15, (40, 40, 44)); l.oval(w[0] - 66, w[1] - 15, 9, 17, (255, 250, 214))
    p['s1'] = man(1130, 1030, .5, 17620, SUIT, after=torch, face='none', sh_r=-70, el_r=-20, hand_r='grip', rim=(150, 154, 158)); p['s2'] = man(1400, 1030, .5, 17621, SUIT, after=hazmat, face='none', sh_r=-10, el_r=60, sh_l=14, el_l=-60, rim=(150, 154, 158))
    L = Layer(17622); rect(L, 560, 760, 1360, 800, (196, 202, 204))
    for q in range(2): x = 820 + q * 260; rect(L, x, 380, x + 90, 760, INKC); rect(L, x + 6, 386, x + 84, 756, (232, 242, 246)); rect(L, x + 6, 470, x + 84, 756, (176, 34, 40)); rect(L, x - 6, 350, x + 96, 400, (92, 60, 130)); rect(L, x + 14, 520, x + 76, 640, (246, 244, 234))
    p['vials'] = (L, dict(rim_rgb=(220, 214, 200), shadow=(10, 14)), lambda im, off: [text_on(im, off, 865 + q * 260, 580, 'NORA', FCB, 22, (30, 30, 34)) for q in range(2)])
    p['wave'] = man(960, 1010, .5, 17623, NORA, after=badge, face='smile', sh_l=140, el_l=20, hand_l='open', sh_r=-10); p['wave2'] = man(960, 1010, .5, 17624, NORA, after=badge, face='smile', sh_l=128, el_l=44, hand_l='open', sh_r=-10)
    return cv, p, {}


# ================================================================ home, table
@piece_set
def home():
    def d(s, g):
        full(s, (150, 176, 196)); s.fill([(-20, 640), (400, 560), (1000, 600), (1600, 540), (1940, 600), (1940, 1100), (-20, 1100)], (122, 142, 96)); rect(s, 900, 60, 1960, 900, (214, 196, 160)); [band(s, [(900, y), (1960, y)], 2, (188, 170, 136)) for y in range(90, 900, 40)]; s.fill([(840, 70), (1100, -60), (1960, -60), (1960, 70)], (128, 70, 62), smooth=False); rect(s, 1150, 270, 1430, 880, (246, 240, 226)); rect(s, 1176, 296, 1404, 880, (60, 44, 40)); rect(s, 1190, 310, 1390, 880, (250, 218, 150)); rect(s, 1560, 300, 1820, 560, (246, 240, 226)); rect(s, 1580, 320, 1800, 540, (250, 218, 150)); rect(s, 1686, 320, 1694, 540, (246, 240, 226)); rect(s, 1080, 880, 1500, 930, (170, 158, 146)); s.fill([(-20, 900), (1940, 900), (1940, 1100), (-20, 1100)], (112, 132, 88)); s.fill([(1080, 930), (1500, 930), (1300, 1100), (700, 1100)], (184, 174, 160), smooth=False)
        rect(s, 180, 420, 216, 900, (92, 66, 48)); [s.oval(x, y, 120, 100, (96, 124, 78)) for x, y in ((200, 320), (110, 400), (300, 390))]
    cv = plate((150, 176, 196), (120, 140, 120), 17701, d); p = {}
    p['nora'] = man(700, 1010, .46, 17710, NORAC, face='smile', look=(1, 0), sh_l=60, el_l=20, hand_l='open', sh_r=-30, el_r=-20, hand_r='open'); p['girl'] = man(1290, 960, .28, 17711, GIRL, face='smile', look=(-1, 0), sh_r=-70, el_r=-20, sh_l=60, hand_r='open', hand_l='open'); p['girl2'] = man(1060, 1000, .3, 17712, GIRL, face='smile', look=(-1, 0), sh_r=-80, el_r=-10, sh_l=40, hand_r='open', hand_l='open', hip_r=-26, hip_l=22, kn_l=20)
    L = Layer(17713); G = Layer(17714); g_ = P2(1010, S8.feet(1010, .3), .3, **{**GIRL, 'back': True, 'sh_r': -60, 'el_r': -60}); n = P2(920, 520, .46, **{**NORAC, 'kneel': True, 'face': 'smile', 'look': (0, 0), 'head': 0}); J = n.J(); n.draw(L)
    [limb(L, J['hip_' + sd], (J['hip_' + sd][0] + u * 46, 960), 30, 24, NORAC['pants']) for sd, u in (('r', -1), ('l', 1))]; [L.oval(J['hip_' + sd][0] + u * 50, 984, 48, 20, NORAC['boots']) for sd, u in (('r', -1), ('l', 1))]; g_.draw(G); A2 = Layer(17715)
    for a, b, c in (((980, 560), (1080, 660), (1000, 740)), ((860, 560), (870, 700), (960, 760))): limb(A2, a, b, 23, 19, NORAC['shirt']); limb(A2, b, c, 19, 14, NORAC['shirt']); hand(A2, c, 90 if c[0] < 990 else -70, 'open', .6, NORAC['skin'], side=1)
    p['hug'] = group([(L, FIG), (G, FIG), (A2, FIG)])
    return cv, p, dict(face=[920, 451])


@piece_set
def table():
    def d(s, g):
        full(s, (226, 208, 166)); [band(s, [(x, -10), (x, 700)], 10, (214, 196, 154)) for x in range(0, 1960, 90)]; rect(s, 1240, 80, 1700, 420, (246, 240, 226)); rect(s, 1262, 102, 1678, 398, (190, 216, 228)); rect(s, 1466, 102, 1474, 398, (246, 240, 226)); s.fill([(1262, 340), (1400, 300), (1560, 330), (1678, 290), (1678, 398), (1262, 398)], (140, 160, 116)); rect(s, 120, 120, 560, 400, (180, 134, 92)); box(s, 134, 134, 336, 386, 4, (140, 100, 66)); box(s, 346, 134, 546, 386, 4, (140, 100, 66)); s.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (160, 116, 80)); rect(s, 760, 150, 900, 300, (250, 248, 238)); [s.oval(800 + q * 30, 210 + (q % 2) * 30, 13, 13, c) for q, c in enumerate(((220, 90, 80), (90, 150, 190), (240, 190, 80)))]
    cv = plate((226, 208, 166), (190, 160, 120), 17801, d); p = {}
    p['girl'] = man(840, 1180, .42, 17810, GIRL, face='normal', look=(1, .4)); 
    p['girl_rub'] = man(840, 1180, .42, 17811, GIRL, face='sick', head=6, sh_l=34, el_l=146, hand_l='fist')
    p['nora'] = man(1230, 1130, .5, 17812, NORAC, face='smile', look=(-1, .6), sh_r=-20, el_r=10); 
    p['nora_t'] = man(1130, 1130, .5, 17813, NORAC, face='smile', look=(-1, .7), head=-6, sh_r=-60, el_r=-42, hand_r='open')
    L = Layer(17814); L.fill([(120, 800), (1800, 800), (1940, 1100), (-20, 1100)], (190, 140, 96), smooth=False); rect(L, 120, 796, 1800, 822, (212, 164, 116)); L.oval(700, 880, 130, 30, (246, 246, 242)); L.oval(700, 872, 96, 20, (236, 200, 120)); rect(L, 960, 790, 1020, 880, (246, 246, 250)); rect(L, 1300, 780, 1500, 890, (120, 170, 200)); L.oval(1400, 782, 50, 12, (60, 90, 110)); L.fill([(1370, 784), (1380, 720), (1410, 744), (1440, 716), (1436, 784)], (250, 250, 248)); p['table'] = (L, FIG)
    return cv, p, {}


# ================================================================ file
@piece_set
def file():
    cv = S1.file()[0]; p = {}; SY = 470; SX = (720, 960, 1200); ink = (40, 36, 34)
    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER): c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    def figure(L, x, y, k, rgb, ink_=None):
        """the plain paper person: x = middle, y = top of the head"""
        L.oval(x, y + 62 * k, 52 * k, 62 * k, rgb); L.fill([(x - 26 * k, y + 110 * k), (x + 26 * k, y + 110 * k), (x + 110 * k, y + 160 * k), (x + 86 * k, y + 420 * k), (x - 86 * k, y + 420 * k), (x - 110 * k, y + 160 * k)], rgb, smooth=False)
        for sd in (-1, 1): limb(L, (x + sd * 96 * k, y + 176 * k), (x + sd * 150 * k, y + 440 * k), 28 * k, 20 * k, rgb); limb(L, (x + sd * 46 * k, y + 400 * k), (x + sd * 62 * k, y + 760 * k), 42 * k, 28 * k, rgb)
    body = sheet(18001)
    figure(body, 960, 160, 1.0, (232, 224, 206)); [body.stroke([(600, 200 + q * 40), (600 + (q * 37 % 90) + 90, 200 + q * 40)], 4, (150, 144, 134), taper=False) for q in range(14)]; box(body, 1180, 200, 1360, 420, 4, (120, 114, 106)); figure(body, 1270, 220, .22, (190, 182, 166))
    p['body'] = (body, CK, lambda im, off: text_on(im, off, 690, 165, 'SCP-016', FI, 44, ink))
    L = Layer(18002); figure(L, 960, 160, 1.0, BLOOD); p['red'] = (L, NONE)
    L = Layer(18003); figure(L, 960, 160, 1.0, (244, 240, 228)); p['white'] = (L, NONE)
    L = Layer(18004)
    for sd in (-1, 1): L.fill([(960 + sd * 14, 336), (960 + sd * 40, 330), (960 + sd * 74, 400), (960 + sd * 78, 500), (960 + sd * 50, 524), (960 + sd * 16, 490)], (222, 150, 146)); L.stroke([(960 + sd * 6, 330), (960 + sd * 34, 400), (960 + sd * 48, 470)], 5, (170, 90, 90))
    L.stroke([(960, 280), (960, 340)], 11, (222, 150, 146), taper=False); p['lungs'] = (L, NONE)
    # calendar
    for nm, circ in (('cal', 1), ('cal2', 0), ('month', 2)):
        c = sheet(18010 + circ, 560, 150, 1360, 950, (246, 242, 230)); rect(c, 560, 146, 1362, 290, (176, 44, 42))
        for r_ in range(5):
            for q in range(7): box(c, 600 + q * 106, 330 + r_ * 116, 690 + q * 106, 430 + r_ * 116, 3, (170, 162, 148))
        if circ == 1: c.stroke(ell(960, 496, 66, 60, .1, 6.6, 50), 9, (200, 26, 30), taper=False)
        p[nm] = (c, CK, (lambda im, off, circ=circ: (text_on(im, off, 960, 220, {0: 'MONTH 24', 1: 'DAY 1', 2: 'QUARANTINE'}[circ], FI, 84, (246, 240, 226)), [text_on(im, off, 622 + (q % 7) * 106, 352 + (q // 7) * 116, str(q + 1), FCB, 24, (90, 84, 78)) for q in range(35) if q < 31 or circ == 2])))
    p2 = sheet(18020, 620, 110, 1300, 990, (214, 232, 226)); man(960, 700, .72, 0, WORK[4], L=p2, face='sick', feet=False); clip_rect(p2, 620, 104, 1306, 994); a = np.asarray(p2.ink).copy(); a[990 * SS:] = 0; p2.ink = Image.fromarray(a); p2.di = ImageDraw.Draw(p2.ink); rect(p2, 622, 850, 1304, 990, (60, 120, 116)); p['poster'] = (p2, CK, lambda im, off: (text_on(im, off, 960, 200, 'COMMON COLD', FI, 96, (40, 90, 88)), text_on(im, off, 960, 922, 'REST. DRINK WATER.', FI, 56, (240, 246, 240))))
    n = sheet(18030, 560, 260, 1360, 800, (250, 244, 214)); [n.stroke([(600, 400 + q * 90), (1320, 400 + q * 90)], 2, (190, 184, 160), taper=False) for q in range(5)]; p['note'] = (n, CK)
    # the engineer's organ, a cutaway
    en = sheet(18040, 480, 120, 1440, 980, (232, 230, 214)); figure(en, 700, 190, .92, (206, 196, 176)); en.oval(700, 420, 70, 86, (200, 90, 70))
    en.fill([(1120, 330), (1260, 380), (1300, 560), (1240, 740), (1100, 780), (970, 730), (930, 560), (980, 390)], INKC); en.fill([(1118, 342), (1250, 390), (1288, 560), (1230, 728), (1100, 766), (980, 720), (944, 560), (990, 400)], (206, 104, 82)); en.fill([(1118, 372), (1220, 412), (1254, 560), (1204, 700), (1100, 734), (1008, 692), (976, 560), (1016, 424)], (120, 40, 40)); en.stroke([(1108, 380), (1116, 560), (1102, 730)], 12, (206, 104, 82), taper=False)
    [en.stroke([(1110 + sd * 66, 400), (1110 + sd * 90, 280), (1110 + sd * 150, 210)], 36, (206, 104, 82), taper=False) for sd in (-1, 1)]; [en.stroke([(1110 + sd * 66, 400), (1110 + sd * 90, 280), (1110 + sd * 150, 210)], 14, (120, 40, 40), taper=False) for sd in (-1, 1)]; en.stroke([(772, 400), (930, 480)], 3, (90, 84, 78), taper=False); p['organ'] = (en, CK, lambda im, off: text_on(im, off, 960, 160, 'SUBJECT 3', FCB, 34, ink))
    for nm, x, s in (('l_ac', 1010, 'ACETYLENE'), ('l_ox', 1230, 'OXYGEN')): L = Layer(18050 + x); rect(L, x - 104, 800, x + 104, 856, (190, 30, 30)); p[nm] = (L, FIG, (lambda im, off, x=x, s=s: text_on(im, off, x, 829, s, FI, 36, (246, 240, 226))))
    pg = sheet(18060); LN = ['Item #: SCP-016', 'Object Class: Keter', '', 'A blood-borne organism found in', 'a deep coal seam. If a host is in', 'danger, it rewrites the host.']
    for (nm, rgb), x in zip(SCALE_C, SX): c = rgb if nm == 'KETER' else mix(rgb, PAPER, .7); rect(pg, x - 100, SY - 40, x + 100, SY + 40, c); box(pg, x - 100, SY - 40, x + 100, SY + 40, 3, mix(rgb, (0, 0, 0), .2))
    p['page'] = (pg, CK, lambda im, off: (text_on(im, off, 780, 210, 'SCP-016', FI, 80, ink), text_on(im, off, 860, 300, 'SENTIENT MICRO-ORGANISM', FI, 40, ink), [text_on(im, off, x, SY, nm, FI, 40, (30, 16, 0) if nm == 'KETER' else mix(rgb, PAPER, .45)) for (nm, rgb), x in zip(SCALE_C, SX)], [tl(im, off, 580, 580 + i * 50, s, FCB, 27, ink) for i, s in enumerate(LN)]))
    p['blank'] = (sheet(18070), CK, lambda im, off: text_on(im, off, 780, 210, 'SCP-016', FI, 80, ink)); 
    ru = sheet(18071); p['rules'] = (ru, CK, lambda im, off: (text_on(im, off, 960, 200, 'IF THERE IS AN OUTBREAK', FI, 60, ink)))
    def st(nm, lines, w, h_, rot=0, seed=0, xy=(960, 540)): s_ = stamp(lines, w, h_, RED, rot, seed); p[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-016', 'THE SENTIENT MICRO-ORGANISM'], 1500, 400, rot=4, seed=71); st('st_ours', ['OUR STORY'], 760, 200, rot=-6, seed=72, xy=(960, 560)); st('st_noone', ['NO ONE LEAVES'], 900, 200, rot=-5, seed=73, xy=(960, 800)); st('st_clean', ['CLEAN'], 640, 230, rot=-8, seed=74, xy=(960, 560))
    return cv, p, dict(fig=[960, 160])


if __name__ == '__main__':
    for n in sys.argv[1:] or list(SETS):
        print(n, flush=True); r = SETS[n](); S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
