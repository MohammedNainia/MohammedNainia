"""Cut-out sets for SCP-010 COLLARS OF CONTROL (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-9.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: six cast iron collars with numbered tags and one heavy black remote (old radio set, a round blue-white screen, more
than 100 blank buttons, a tuning dial), a Russian stamp and a logo of workers building a pyramid. Our story: the Midwest
basement, four collared workers, Ruth (about 30, a nurse, a watch pinned to her shirt, dirt on her face), the man (seen from
behind, asleep in a chair, collared and raging). Screen static, the tuner needle, LEDs, torches, the bulb and the heart line are
drawn live in anim.py.
  neck      cold open close: Ruth's jaw and neck; the two collar halves; the shut collar; tag 4
  ruth      Ruth close: still / afraid / set; irises and lids apart; the collar on her neck
  puppet    a dark room, one spot: Ruth standing, arm down / arm up / one step
  town      a flat Midwest town at night: a pole with a MISSING poster; a board of posters
  farm      the lone farmhouse, one lit window; two police cars
  basement  the basement: stairs, the bulb, the workbench; collars, remote, sheets, scratches, chairs; the workers, the man,
            Ruth, the struggle in silhouette; the pale hand on the floor
  remote    the remote close: the box, the dial apart, a finger
  collars   six collars on black, lit from above, each its own piece; collar 8; the cutaway
  stamp     the Russian stamp and the pyramid logo pressed into iron
  dclass    the test room: a D-class on a stool, then collared, standing, arm up; a gloved hand
  lab       a white sheet: collar 2 whole and in labelled pieces, collar 8, tweezers, the strange part, a transistor
  lockers   a wall of numbered steel boxes at Site-19; six padlocks
  logo      the logo big: the pyramid, the workers hauling a stone, collars on their necks, a figure at the top with a remote
  file      the desk and every sheet: the page and danger scale, no date / no names, the police notebook, the doctor's note,
            the Site-19 log; stamps
  eye       wide eyes (episode 8's eyes set) for the adrenaline beat
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S9 = _load('sets009', os.path.join(HOR, 'scp009_long', 'art', 'sets.py'))   # episode 9: helpers on top of episode 8's
S8 = S9.S8; S1 = S9.S1
import paper
from paper import Layer, sprite, background, put, R, SS
from folk import Man
from puppet import hand, limb, SKIN
text_on, stamp, graded, at = S1.text_on, S1.stamp, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
FH = 'C:/Windows/Fonts/segoepr.ttf'
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
rect, box, ell, full, mix, tl, hazard_band = S8.rect, S8.box, S8.ell, S8.full, S8.mix, S8.tl, S8.hazard_band
NONE, CK = S8.NONE, S8.CK
STEEL, STEEL_D, STEEL_L, RED2 = S8.STEEL, S8.STEEL_D, S8.STEEL_L, S8.RED2
SCALE_C = S8.SCALE_C
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT                                                          # S8.save writes into our folder
SETS = {}
IRON = (62, 60, 58); IRON_D = (34, 33, 32); IRON_L = (120, 116, 110); RUST = (118, 70, 46)
SKIN_R = (224, 192, 166); SKIN_RD = (176, 140, 118); HAIR_R = (74, 50, 36); DIRT = (120, 96, 76)
PALE = (214, 206, 204); PALE_D = (160, 150, 150)
SCRUBS = (112, 168, 168); SCRUBS_D = (80, 126, 126)
BOX = (30, 30, 32); BOX_L = (58, 58, 62); BTN = (84, 84, 88); BTN_L = (130, 130, 136)
INK_S = (22, 20, 20)
RUTH = dict(shirt=SCRUBS, shirt_d=SCRUBS_D, pants=(70, 80, 96), pants_d=(50, 58, 70), boots=(40, 36, 34), hair='long', hair_c=HAIR_R, skin=SKIN_R)
W3 = dict(shirt=(150, 70, 60), shirt_d=(110, 50, 44), pants=(60, 64, 80), pants_d=(44, 46, 58), boots=(30, 28, 28), hair='short', hair_c=(40, 32, 26))
W5 = dict(shirt=(190, 170, 120), shirt_d=(150, 132, 90), pants=(80, 70, 56), pants_d=(60, 52, 42), boots=(34, 30, 28), hair='short', hair_c=(150, 120, 80), beard=(130, 104, 70))
W6 = dict(shirt=(90, 110, 140), shirt_d=(64, 80, 104), pants=(50, 52, 60), pants_d=(36, 38, 44), boots=(26, 24, 24), hair='long', hair_c=(30, 24, 20), skin=(170, 126, 96))
OWNER = dict(shirt=(84, 92, 70), shirt_d=(60, 66, 50), pants=(66, 60, 52), pants_d=(48, 44, 38), boots=(34, 28, 24), hair='short', hair_c=(90, 80, 70), beard=(96, 88, 80))
DCLASS = S9.DCLASS
SHADOWMAN = dict(shirt=INK_S, shirt_d=(12, 10, 10), pants=INK_S, pants_d=(12, 10, 10), boots=(10, 10, 10), skin=(30, 26, 26), hair='short', hair_c=(14, 12, 12), face='blank')


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def neck_collar(l, m, tag=True):
    """an iron collar locked on a Man puppet's neck (call as after=)"""
    X, Y, k = m.x, m.y, m.k
    pts = ell(X, Y - 14 * k, 52 * k, 18 * k, 0, math.pi, 20) + ell(X, Y - 44 * k, 52 * k, 18 * k, math.pi, 0, 20)
    l.fill(pts, IRON, smooth=False); l.stroke(ell(X, Y - 44 * k, 52 * k, 18 * k, 0.2, math.pi - 0.2, 16), 2.4 * k + 0.6, IRON_L)
    for q in (-1, 0, 1): l.dot(X + q * 34 * k, Y - 22 * k + abs(q) * -6 * k, 3.4 * k + 0.4, IRON_L)
    if tag:
        l.stroke([(X, Y + 2 * k), (X, Y + 10 * k)], 2 * k + 0.4, IRON_D); l.fill([(X - 12 * k, Y + 8 * k), (X + 12 * k, Y + 8 * k), (X + 12 * k, Y + 30 * k), (X - 12 * k, Y + 30 * k)], (170, 166, 156), smooth=False)


def man(x, yf, k, seed, collar=False, rim=(170, 160, 150), extra=None, **pose):
    """a Man puppet with the feet at yf; collar=True locks a collar on"""
    l = Layer(seed); m = Man(x, S8.feet(yf, k), k, **pose); m.draw(l)
    if collar: neck_collar(l, m)
    if extra: extra(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def seated(l, x, y_seat, k, seed=0, collar=False, head=0, face='normal', look=(0, 0), hands=None, after=None, **dress):
    """a Man sitting on a chair seen from the front: torso from Man (legs hidden), thighs short (towards us), shins down"""
    m = Man(x, y_seat - 560 * k, k, kneel=True, head=head, face=face, look=look, **dress, **(hands or {}))
    pd = m.p['pants']; pdd = m.p['pants_d']
    for sd in (-1, 1):
        hx = x + sd * 82 * k
        l.fill([(hx - 62 * k, y_seat - 10 * k), (hx + 62 * k, y_seat - 10 * k), (hx + 58 * k, y_seat + 120 * k), (hx - 58 * k, y_seat + 120 * k)], pdd, smooth=False)
        limb(l, (hx, y_seat + 100 * k), (hx + sd * 10 * k, y_seat + 460 * k), 46 * k, 32 * k, pd, bulge=5 * k, at=0.3)
        ax, ay = hx + sd * 10 * k, y_seat + 460 * k
        l.fill([(ax - 44 * k, ay - 26 * k), (ax + 44 * k, ay - 26 * k), (ax + 50 * k, ay + 34 * k), (ax - 50 * k, ay + 34 * k)], m.p['boots'])
    m.draw(l)
    if collar: neck_collar(l, m)
    if after: after(l, m)
    return m


def ring(L, cx, cy, rx, ry, w, rgb=IRON, hi=IRON_L, rivets=True, tilt=0.0):
    """a standalone iron collar: a thick ellipse band, a highlight, rivets and the hinge"""
    L.stroke(ell(cx, cy, rx, ry, 0, 2 * math.pi, 64), w, rgb, smooth=False, taper=False)
    L.stroke(ell(cx, cy - w * 0.18, rx, ry, math.pi * 1.1, math.pi * 1.9, 24), max(2, w * 0.16), hi, taper=False)
    L.stroke(ell(cx, cy, rx + w * 0.42, ry + w * 0.42, 0.25, math.pi - 0.25, 30), max(1.5, w * 0.08), mix(rgb, (0, 0, 0), 0.4), taper=False)
    if rivets:
        for a in np.linspace(0.3, math.pi - 0.3, 5): L.dot(cx + math.cos(a) * rx, cy + math.sin(a) * ry, max(2, w * 0.13), hi)
    rect(L, cx - w * 0.5, cy - ry - w * 0.55, cx + w * 0.5, cy - ry + w * 0.55, mix(rgb, (0, 0, 0), 0.3))   # the hinge at the back


def tag(L, cx, ty, s=1.0, rgb=(176, 172, 160)):
    """a numbered metal tag hanging at (cx, ty): the ring, the plate (text goes on in a post)"""
    L.oval(cx, ty, 12 * s, 12 * s, IRON_D); L.oval(cx, ty, 7 * s, 7 * s, (20, 20, 20))
    L.fill([(cx - 34 * s, ty + 10 * s), (cx + 34 * s, ty + 10 * s), (cx + 30 * s, ty + 84 * s), (cx - 30 * s, ty + 84 * s)], rgb, smooth=False)
    L.dot(cx, ty + 20 * s, 4 * s, IRON_D)


def remote_box(L, x0=380, y0=200, x1=1540, y1=940, s=1.0):
    """the remote, flat on: a heavy black box. Returns the screen, the dial, the window and the button grid"""
    rect(L, x0, y0, x1, y1, BOX); box(L, x0, y0, x1, y1, 10 * s, BOX_L)
    rect(L, x0 + 18 * s, y0 + 18 * s, x1 - 18 * s, y0 + 30 * s, BOX_L)
    for q in range(6): L.dot(x0 + 30 * s, y0 + 70 * s + q * 26 * s, 6 * s, (12, 12, 12))       # rivets down the side
    for q in range(6): L.dot(x1 - 30 * s, y0 + 70 * s + q * 26 * s, 6 * s, (12, 12, 12))
    sx, sy, sr = x0 + 200 * s, y0 + 180 * s, 124 * s                                          # the round screen
    L.oval(sx, sy, sr + 22 * s, sr + 22 * s, BOX_L); L.oval(sx, sy, sr, sr, (24, 34, 44))
    dx, dy, dr = x1 - 200 * s, y0 + 180 * s, 112 * s                                          # the tuner housing
    L.oval(dx, dy, dr + 24 * s, dr + 24 * s, BOX_L); L.oval(dx, dy, dr + 10 * s, dr + 10 * s, (18, 18, 20))
    for q in range(24):
        a = q / 24 * 2 * math.pi; L.stroke([(dx + math.cos(a) * (dr + 12 * s), dy + math.sin(a) * (dr + 12 * s)), (dx + math.cos(a) * (dr + 22 * s), dy + math.sin(a) * (dr + 22 * s))], 3 * s, (150, 150, 156), taper=False)
    wx0, wy0, wx1, wy1 = x0 + 380 * s, y0 + 130 * s, x1 - 380 * s, y0 + 230 * s               # the frequency window
    rect(L, wx0, wy0, wx1, wy1, (190, 170, 120)); box(L, wx0, wy0, wx1, wy1, 6 * s, BOX_L)
    for q in range(21): L.stroke([(wx0 + 20 * s + q * (wx1 - wx0 - 40 * s) / 20, wy1 - 10 * s), (wx0 + 20 * s + q * (wx1 - wx0 - 40 * s) / 20, wy1 - (34 if q % 5 == 0 else 22) * s)], 2.4 * s, (60, 50, 30), taper=False)
    g = []
    gx0, gy0, gx1, gy1 = x0 + 90 * s, y0 + 370 * s, x1 - 90 * s, y1 - 50 * s; nc, nr = 12, 9
    for r_ in range(nr):
        for c in range(nc):
            bx = gx0 + (c + 0.5) * (gx1 - gx0) / nc; by = gy0 + (r_ + 0.5) * (gy1 - gy0) / nr; bw, bh = (gx1 - gx0) / nc * 0.36, (gy1 - gy0) / nr * 0.32
            rect(L, bx - bw, by - bh + 4 * s, bx + bw, by + bh + 4 * s, (14, 14, 14)); rect(L, bx - bw, by - bh, bx + bw, by + bh, BTN)
            L.stroke([(bx - bw + 3 * s, by - bh + 4 * s), (bx + bw - 3 * s, by - bh + 4 * s)], 2.4 * s, BTN_L, taper=False); g.append((bx, by, bw, bh))
    L.stroke([(x1 - 120 * s, y0), (x1 - 60 * s, y0 - 240 * s)], 14 * s, (20, 20, 22), taper=False); L.dot(x1 - 60 * s, y0 - 240 * s, 12 * s, BOX_L)   # aerial
    return dict(screen=[sx, sy, sr], dial=[dx, dy, dr], window=[wx0, wy0, wx1, wy1], buttons=g)


def dial_knob(L, dx, dy, dr, s=1.0):
    L.oval(dx, dy, dr, dr, (44, 44, 48)); L.oval(dx, dy, dr * 0.82, dr * 0.82, (64, 64, 70))
    for q in range(16): a = q / 16 * 2 * math.pi; L.stroke([(dx + math.cos(a) * dr * 0.86, dy + math.sin(a) * dr * 0.86), (dx + math.cos(a) * dr * 0.98, dy + math.sin(a) * dr * 0.98)], 5 * s, (30, 30, 32), taper=False)
    L.stroke([(dx, dy - dr * 0.1), (dx, dy - dr * 0.78)], 9 * s, (220, 214, 200), taper=False)
    L.oval(dx - dr * 0.3, dy - dr * 0.3, dr * 0.25, dr * 0.2, (90, 90, 96))


# ================================================================ neck: Ruth's jaw and neck, the collar closing (cold open)
NECK = (960, 640)


def neck_art(L, x, y, s=1.0):
    P = lambda u, v: (x + u * s, y + v * s)
    L.fill([P(-560, 460), P(-300, 300), P(300, 300), P(560, 460), P(620, 700), P(-620, 700)], SCRUBS)              # the shirt
    L.fill([P(-130, 300), P(0, 470), P(130, 300)], mix(SKIN_R, SKIN_RD, 0.2))                                     # the V of the neck
    L.stroke([P(-130, 300), P(0, 470), P(130, 300)], 10 * s, SCRUBS_D)
    L.fill([P(-170, -260), P(170, -260), P(190, 330), P(-190, 330)], SKIN_R, smooth=False)                         # neck
    L.shade([P(60, -260), P(170, -260), P(190, 330), P(80, 330)], k=(0.84, 0.8, 0.82), blur=30 * s)
    L.stroke([P(-60, -120), P(-30, 40), P(-50, 200)], 6 * s, SKIN_RD); L.stroke([P(70, -120), P(40, 40), P(60, 200)], 6 * s, SKIN_RD)   # cords of the neck
    L.fill([P(-360, -600), P(360, -600), P(330, -380), P(180, -250), P(0, -210), P(-180, -250), P(-330, -380)], SKIN_R)   # jaw and chin
    L.shade([P(-330, -380), P(-180, -250), P(0, -210), P(180, -250), P(330, -380), P(0, -300)], k=(0.82, 0.78, 0.8), blur=24 * s)
    L.oval(x, y - 470 * s, 70 * s, 44 * s, (90, 36, 36)); L.oval(x, y - 480 * s, 60 * s, 18 * s, (150, 80, 76))      # the mouth, open
    for sx in (-1, 1): L.fill([P(sx * 330, -600), P(sx * 420, -600), P(sx * 400, 200), P(sx * 300, 80), P(sx * 320, -380)], HAIR_R)   # hair down the sides
    g = R(3101)
    for _ in range(9): L.oval(x + g.uniform(-260, 260) * s, y + g.uniform(-560, -300) * s, g.uniform(14, 34) * s, g.uniform(8, 18) * s, mix(SKIN_R, DIRT, 0.45))   # dirt
    rect(L, x + 300 * s, y + 380 * s, x + 380 * s, y + 460 * s, (230, 226, 216)); L.oval(x + 340 * s, y + 420 * s, 30 * s, 30 * s, (250, 248, 240))  # the watch pinned on
    L.stroke([P(340, 400), P(340, 420), P(354, 428)], 3 * s, (30, 30, 30))


def half(L, cx, cy, rx, ry, h, side):
    a0, a1 = (math.pi / 2, math.pi * 1.5) if side < 0 else (-math.pi / 2, math.pi / 2)
    front = [p for p in ell(cx, cy, rx, ry, a0, a1, 30) if p[1] >= cy - 2]
    top = [(px, py - h) for px, py in front]
    L.fill(front + top[::-1], IRON, smooth=False); L.stroke(top, 4, IRON_L, taper=False)
    for px, py in front[3::6]: L.dot(px, py - h * 0.5, 7, IRON_L)


@piece_set
def neck():
    cv = background((26, 24, 26), (6, 6, 8), 3001)
    pcs = {}
    n = Layer(3002); neck_art(n, *NECK, 1.0); pcs['neck'] = (n, dict(cut=False, shadow=None))
    cx, cy, rx, ry, h = 960, 700, 220, 70, 120
    for nm, sd in (('half_l', -1), ('half_r', 1)):
        L = Layer(3003 + (sd > 0)); half(L, cx, cy, rx, ry, h, sd); pcs[nm] = (L, dict(rim_rgb=(150, 146, 140), shadow=(8, 12)))
    sh = Layer(3005); half(sh, cx, cy, rx, ry, h, -1); half(sh, cx, cy, rx, ry, h, 1)
    rect(sh, cx - 22, cy + ry - h - 10, cx + 22, cy + ry + 6, IRON_D); sh.dot(cx, cy + ry - h * 0.5, 9, IRON_L)     # the lock
    pcs['shut'] = (sh, dict(rim_rgb=(150, 146, 140), shadow=(8, 12)))
    tg = Layer(3006); tag(tg, cx, cy + ry + 10, 1.5); pcs['tag'] = (tg, dict(rim_rgb=(200, 196, 186), shadow=(4, 6)), lambda im, off: text_on(im, off, cx, cy + ry + 10 + 72, '4', FI, 72, (40, 38, 34)))
    return cv, pcs, dict(pivots={'tag': [cx, cy + ry + 10]}, lock=[cx, cy + ry - 60])


# ================================================================ ruth: Ruth close
def ruth_art(L, x, y, s, mood='still', seed=0):
    P = lambda u, v: (x + u * s, y + v * s)
    L.fill([P(-380, 300), P(-200, 210), P(200, 210), P(380, 300), P(420, 900), P(-420, 900)], SCRUBS)
    L.fill([P(-70, 200), P(0, 330), P(70, 200)], SKIN_RD); L.stroke([P(-80, 200), P(0, 330), P(80, 200)], 8 * s, SCRUBS_D)
    rect(L, x + 200 * s, y + 400 * s, x + 270 * s, y + 470 * s, (230, 226, 216)); L.oval(x + 235 * s, y + 435 * s, 26 * s, 26 * s, (250, 248, 240))
    L.oval(x, y - 10 * s, 170 * s, 190 * s, HAIR_R); L.fill([P(-170, -20), P(-190, 260), P(-150, 330), P(150, 330), P(190, 260), P(170, -20)], HAIR_R)   # back hair, to the shoulders
    L.fill([P(-50, 100), P(50, 100), P(54, 220), P(-54, 220)], SKIN_R, smooth=False)
    pts = ell(x, y + 180 * s, 68 * s, 22 * s, 0, math.pi, 16) + ell(x, y + 150 * s, 68 * s, 22 * s, math.pi, 0, 16)
    L.fill(pts, IRON, smooth=False); L.stroke(ell(x, y + 150 * s, 68 * s, 22 * s, 0.2, math.pi - 0.2, 12), 3 * s, IRON_L)       # the collar
    L.stroke([P(0, 200), P(0, 214)], 3 * s, IRON_D); rect(L, x - 14 * s, y + 212 * s, x + 14 * s, y + 244 * s, (176, 172, 160))
    L.oval(x, y, 120 * s, 152 * s, SKIN_R); L.oval(x - 118 * s, y + 10 * s, 16 * s, 28 * s, SKIN_RD); L.oval(x + 118 * s, y + 10 * s, 16 * s, 28 * s, SKIN_RD)
    L.fill([P(-128, -20), P(-120, -110), P(-60, -168), P(20, -176), P(100, -150), P(132, -80), P(130, 10), P(90, -100), P(20, -130), P(-60, -110), P(-104, -60)], HAIR_R)
    g = R(seed + 7)
    for dx_, dy_, rr in ((-70, 70, 16), (60, 110, 12), (90, -90, 14), (-40, -110, 10), (20, 140, 10)): L.oval(x + dx_ * s, y + dy_ * s, rr * s, rr * 0.6 * s, mix(SKIN_R, DIRT, 0.4))
    brow = {'still': (0, 0), 'afraid': (10, -8), 'set': (-8, 8)}[mood]
    for sx in (-1, 1):
        ex = x + sx * 46 * s; ey = y + 4 * s
        L.oval(ex, ey, 24 * s, (15 if mood != 'afraid' else 18) * s, (250, 248, 244))
        L.stroke([P(sx * 20, -32 - brow[0] * (sx < 0) - brow[1] * (sx > 0) * -1 * 0), P(sx * 72, -38 + brow[1])], 6 * s, (50, 34, 26))
    L.stroke([P(-4, 24), P(-12, 62), P(6, 66)], 3 * s, SKIN_RD)
    my = 96
    if mood == 'afraid': L.oval(x, y + my * s, 16 * s, 12 * s, (90, 36, 36))
    elif mood == 'set': L.stroke([P(-34, my), P(34, my - 2)], 5 * s, (150, 84, 80))
    else: L.stroke([P(-32, my), P(0, my + 3), P(32, my)], 4 * s, (150, 84, 80))
    L.shade(oval=(x + 90 * s, y + 40 * s, 60 * s, 120 * s), k=(0.84, 0.82, 0.86), blur=30 * s)


@piece_set
def ruth():
    cv = background((60, 56, 50), (18, 16, 14), 3101)
    w = Layer(3102); full(w, (70, 66, 58)); g = R(3103)
    for _ in range(80): w.dot(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(3, 9), (62, 58, 52))
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}; s = 1.0; X, Y = 960, 420
    for i, mood in enumerate(('still', 'afraid', 'set')):
        L = Layer(3104 + i); ruth_art(L, X, Y, s, mood, seed=3110); pcs[mood] = (L, dict(rim_rgb=(230, 210, 180)))
    ir = Layer(3120)
    for sx in (-1, 1): ir.oval(X + sx * 46 * s, Y + 6 * s, 10 * s, 11 * s, (70, 60, 44)); ir.dot(X + sx * 46 * s, Y + 6 * s, 4.5 * s, (10, 8, 8)); ir.dot(X + sx * 46 * s - 3, Y + 2 * s, 2.5 * s, (255, 255, 255))
    pcs['irises'] = (ir, NONE)
    ld = Layer(3121)
    for sx in (-1, 1): ld.oval(X + sx * 46 * s, Y + 4 * s, 27 * s, 19 * s, SKIN_R); ld.stroke([(X + sx * 46 * s - 24 * s, Y + 10 * s), (X + sx * 46 * s + 24 * s, Y + 10 * s)], 4 * s, SKIN_RD)
    pcs['lids'] = (ld, NONE)
    return cv, pcs, dict(face=[X, Y])


# ================================================================ puppet: Ruth in one spot of light
@piece_set
def puppet():
    cv = background((20, 18, 18), (4, 4, 4), 3201)
    b = Layer(3202); full(b, (18, 16, 16)); b.fill(ell(960, 1000, 520, 90), (52, 48, 44)); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    base = dict(RUTH, face='afraid', look=(0, -0.3), collar=True)
    pcs['down'] = man(960, 1000, 0.5, 3203, sh_r=-8, el_r=-4, sh_l=8, el_l=4, **base)
    pcs['up'] = man(960, 1000, 0.5, 3204, sh_r=-120, el_r=-30, hand_r='open', sh_l=8, el_l=4, look=(-0.8, -0.6), **{k: v for k, v in base.items() if k != 'look'})
    pcs['step'] = man(960, 1000, 0.5, 3205, sh_r=-20, el_r=-10, sh_l=20, el_l=10, hip_r=-24, kn_r=30, hip_l=10, kn_l=0, **base)
    st = Layer(3206)
    for x in (900, 1020): st.stroke([(x, -20), (x + (x - 960) * 0.1, S8.feet(1000, 0.5) - 140)], 2, (170, 170, 176), taper=False)   # strings, very faint
    pcs['strings'] = (st, NONE)
    return cv, pcs


# ================================================================ town: a flat Midwest town at night
POLE = (1240, 300)


@piece_set
def town():
    cv = background((16, 20, 34), (4, 6, 12), 3301)
    s = Layer(3302); full(s, (16, 22, 38)); g = R(3303)
    for _ in range(160): s.dot(g.uniform(-20, 1940), g.uniform(-20, 420), g.uniform(0.6, 2.0), (190, 196, 216))
    s.fill([(-20, 640), (1940, 640), (1940, 1100), (-20, 1100)], (44, 44, 50))
    s.fill([(-20, 760), (1940, 760), (1940, 860), (-20, 860)], (30, 30, 34));
    for q in range(10): rect(s, q * 220, 806, q * 220 + 110, 814, (170, 160, 110))
    for i, (x, w, h) in enumerate(((60, 300, 200), (420, 240, 160), (720, 340, 230), (1500, 300, 190))):
        y = 640; rect(s, x, y - h, x + w, y, mix((70, 66, 70), (96, 84, 76), i / 3)); s.fill([(x - 20, y - h), (x + w / 2, y - h - 80), (x + w + 20, y - h)], (50, 46, 50))
        if i in (0, 2): rect(s, x + w * 0.3, y - h * 0.6, x + w * 0.5, y - h * 0.35, (255, 200, 120))
    s.fill([(1300, 640), (1380, 400), (1440, 400), (1500, 640)], (60, 60, 66)); s.oval(1410, 380, 90, 50, (60, 60, 66))     # water tower
    for x in (300, 1000, 1700): s.stroke([(x, 760), (x, 420)], 10, (40, 40, 44), taper=False); s.stroke([(x, 420), (x + 60, 420)], 8, (40, 40, 44), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    pl = Layer(3304); pl.stroke([(POLE[0], 220), (POLE[0], 900)], 22, (84, 70, 56), taper=False); pcs['pole'] = (pl, dict(rim_rgb=(120, 110, 100), shadow=(6, 8)))
    po = Layer(3305); x0, y0 = POLE[0] - 150, POLE[1] + 40; rect(po, x0, y0, x0 + 300, y0 + 400, (236, 232, 220))
    rect(po, x0 + 70, y0 + 100, x0 + 230, y0 + 280, (150, 146, 140)); po.oval(x0 + 150, y0 + 170, 46, 56, (110, 106, 100)); po.fill([(x0 + 80, y0 + 280), (x0 + 110, y0 + 220), (x0 + 190, y0 + 220), (x0 + 220, y0 + 280)], (110, 106, 100))
    def post_po(im, off):
        text_on(im, off, x0 + 150, y0 + 52, 'MISSING', FI, 56, (190, 30, 30))
        for i, t in enumerate(('HAVE YOU SEEN', 'THIS PERSON?')): text_on(im, off, x0 + 150, y0 + 316 + i * 34, t, FCB, 22, (40, 36, 34))
    pcs['poster'] = (po, dict(rim_rgb=(200, 196, 186), shadow=(4, 6)), post_po)
    bd = Layer(3306); rect(bd, 300, 200, 1620, 900, (120, 90, 60)); box(bd, 300, 200, 1620, 900, 16, (80, 58, 40))
    posts = []
    for i in range(6):
        cx_, cy_ = 450 + (i % 3) * 420, 340 + (i // 3) * 300; rot = g.uniform(-4, 4); posts.append((cx_, cy_))
        rect(bd, cx_ - 140 + 20, cy_ - 120, cx_ + 140 + 20, cy_ + 120, (236, 232, 220) if i % 2 == 0 else (240, 230, 190))
        rect(bd, cx_ - 40, cy_ - 60, cx_ + 80, cy_ + 60, (140, 136, 130)); bd.oval(cx_ + 20, cy_ - 20, 30, 36, (100, 96, 90))
        bd.dot(cx_ + 20, cy_ - 114, 8, (200, 30, 30))
    pcs['board'] = (bd, dict(rim_rgb=(160, 130, 100), shadow=(6, 8)), lambda im, off: [text_on(im, off, x + 20, y - 92, 'MISSING', FI, 30, (190, 30, 30)) for x, y in posts])
    return cv, pcs, dict(pivots={'poster': [POLE[0], POLE[1] + 40]}, lamps=[[360, 420], [1060, 420], [1760, 420]])


# ================================================================ farm: the lone farmhouse
@piece_set
def farm():
    cv = background((18, 22, 34), (4, 6, 10), 3401)
    s = Layer(3402); full(s, (18, 24, 40)); g = R(3403)
    for _ in range(140): s.dot(g.uniform(-20, 1940), g.uniform(-20, 480), g.uniform(0.6, 2.0), (190, 196, 216))
    s.fill([(-20, 600), (1940, 580), (1940, 1100), (-20, 1100)], (34, 38, 30))
    for q in range(14): s.stroke([(-20, 640 + q * 34), (1940, 620 + q * 34)], 3, (44, 50, 38), taper=False)
    s.fill([(860, 1100), (1060, 1100), (980, 640), (940, 640)], (60, 56, 50))                                     # the drive
    put(cv, s, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    h = Layer(3404); x0, y0, x1, y1 = 700, 360, 1220, 640
    rect(h, x0, y0, x1, y1, (150, 140, 126)); h.fill([(x0 - 40, y0), (960, y0 - 200), (x1 + 40, y0)], (70, 60, 56))
    for q in range(8): h.stroke([(x0, y0 + 30 + q * 34), (x1, y0 + 30 + q * 34)], 2, (120, 112, 100), taper=False)
    rect(h, 920, 520, 1000, 640, (60, 46, 36)); rect(h, 760, 430, 840, 500, (30, 30, 34)); rect(h, 1080, 430, 1160, 500, (255, 200, 110))
    rect(h, 1120, y0 - 200, 1160, y0 - 60, (90, 70, 60)); rect(h, 640, 600, 700, 640, (40, 40, 40))             # chimney, a cellar hatch
    pcs['house'] = (h, dict(rim_rgb=(160, 150, 130), shadow=(6, 8)))
    c = Layer(3405)
    for i, (x, y, k) in enumerate(((520, 900, 1.0), (1360, 920, 1.05))):
        rect(c, x - 190 * k, y - 80 * k, x + 190 * k, y - 20 * k, (230, 230, 226)); rect(c, x - 190 * k, y - 50 * k, x + 190 * k, y - 34 * k, (20, 20, 24))
        c.fill([(x - 110 * k, y - 80 * k), (x - 70 * k, y - 130 * k), (x + 80 * k, y - 130 * k), (x + 120 * k, y - 80 * k)], (230, 230, 226), smooth=False)
        c.fill([(x - 94 * k, y - 84 * k), (x - 64 * k, y - 122 * k), (x + 6 * k, y - 122 * k), (x + 6 * k, y - 84 * k)], (40, 50, 60), smooth=False)
        c.fill([(x + 18 * k, y - 84 * k), (x + 18 * k, y - 122 * k), (x + 74 * k, y - 122 * k), (x + 104 * k, y - 84 * k)], (40, 50, 60), smooth=False)
        rect(c, x - 40 * k, y - 146 * k, x + 50 * k, y - 130 * k, (40, 40, 44))
        c.oval(x - 120 * k, y - 16 * k, 34 * k, 34 * k, (16, 16, 16)); c.oval(x + 120 * k, y - 16 * k, 34 * k, 34 * k, (16, 16, 16))
        c.oval(x - 120 * k, y - 16 * k, 14 * k, 14 * k, (120, 120, 126)); c.oval(x + 120 * k, y - 16 * k, 14 * k, 14 * k, (120, 120, 126))
    pcs['cars'] = (c, dict(rim_rgb=(180, 186, 200), shadow=(6, 8)))
    return cv, pcs, dict(window=[1120, 465], bars=[[525, 762], [1365, 774]])


# ================================================================ basement: the main set of the story
BULB = (960, 200); BENCH = (1180, 600, 1820, 640)
FLOOR = 960


def sheet_body(L, x, y, l, seed, rgb=(214, 210, 200)):
    g = R(seed); pts = ell(x, y, l * 0.5, 40, math.pi, 2 * math.pi, 20); pts = [(px, py + g.uniform(-6, 6)) for px, py in pts]
    L.fill(pts + [(x + l * 0.5, y + 16), (x - l * 0.5, y + 16)], rgb, smooth=True)
    L.oval(x - l * 0.4, y - 24, 40, 30, rgb); L.stroke([(x - l * 0.3, y - 20), (x + l * 0.3, y - 30)], 3, mix(rgb, (0, 0, 0), 0.25))


def chair_art(L, x, y, down=False):
    if not down:
        rect(L, x - 120, y - 420, x + 120, y - 380, (110, 76, 50)); rect(L, x - 120, y - 400, x - 96, y - 140, (96, 64, 42)); rect(L, x + 96, y - 400, x + 120, y - 140, (96, 64, 42))
        rect(L, x - 130, y - 150, x + 130, y - 110, (120, 84, 56))
        for sx in (-1, 1): L.stroke([(x + sx * 110, y - 110), (x + sx * 124, y)], 16, (90, 60, 40), taper=False)
    else:
        L.fill([(x - 200, y - 30), (x + 60, y - 120), (x + 76, y - 84), (x - 186, y + 6)], (120, 84, 56))
        L.stroke([(x + 40, y - 110), (x + 260, y - 40)], 22, (96, 64, 42), taper=False); L.stroke([(x - 160, y - 10), (x - 220, y - 120)], 16, (90, 60, 40), taper=False)
        L.stroke([(x + 50, y - 90), (x + 80, y + 10)], 14, (90, 60, 40), taper=False); L.stroke([(x + 200, y - 50), (x + 330, y - 160)], 12, (90, 60, 40), taper=False)


def worker(x, k, seed, pose, outfit, collar=True, face='blank', look=(0, 0), extra=None):
    return man(x, FLOOR, k, seed, collar=collar, rim=(220, 190, 150), face=face, look=look, extra=extra, **pose, **outfit)


def sack(l, m):
    X, Y, k = m.x, m.y, m.k
    l.fill(ell(X + 230 * k, Y - 40 * k, 120 * k, 80 * k), (176, 150, 110)); l.stroke(ell(X + 230 * k, Y - 40 * k, 80 * k, 40 * k, 3.6, 5.6, 12), 3 * k + 0.5, (130, 104, 70))


CARRY = dict(sh_l=168, el_l=30, hand_l='grip', sh_r=-10, el_r=-6)
CARRY_B = dict(sh_l=168, el_l=30, hand_l='grip', sh_r=-16, el_r=-10, hip_r=-14, kn_r=16, hip_l=10, kn_l=0)
OUTFITS = [W3, RUTH, W5, W6]


@piece_set
def basement():
    cv = background((60, 54, 46), (14, 12, 10), 3501)
    w = Layer(3502); full(w, (92, 86, 78)); g = R(3503)
    for q in range(9):                                                                     # concrete block rows
        for p in range(10): box(w, p * 210 - (q % 2) * 105, q * 96, p * 210 - (q % 2) * 105 + 210, q * 96 + 96, 2, (80, 74, 66))
    rect(w, -20, 860, 1940, 1100, (70, 64, 58))
    for _ in range(60): w.dot(g.uniform(0, 1920), g.uniform(870, 1080), g.uniform(4, 12), (62, 56, 50))
    for q in range(9): rect(w, 40 + q * 52, 860 - q * 90, 260 + q * 52, 880 - q * 90, (110, 84, 60)); rect(w, 40 + q * 52, 880 - q * 90, 260 + q * 52, 900 - q * 90, (70, 52, 38))   # the stairs
    w.stroke([(260, 860), (720, 50)], 10, (90, 70, 50), taper=False)
    w.stroke([(BULB[0], -20), (BULB[0], BULB[1] - 40)], 4, (30, 30, 30), taper=False)
    rect(w, 1200, 140, 1800, 520, (130, 100, 70))                                          # pegboard and tools
    for q in range(12):
        for p in range(7): w.dot(1230 + q * 48, 170 + p * 50, 4, (90, 70, 50))
    w.stroke([(1260, 220), (1260, 400)], 14, (60, 60, 64)); w.fill([(1236, 200), (1290, 200), (1290, 240), (1236, 240)], (60, 60, 64))   # hammer
    w.stroke([(1380, 200), (1440, 420)], 10, (150, 30, 30)); w.stroke([(1540, 200), (1540, 440)], 8, (90, 90, 96)); w.oval(1680, 300, 70, 70, (96, 90, 80)); w.oval(1680, 300, 50, 50, (130, 100, 70))   # pliers, saw, coil of rope
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    b = Layer(3504); x0, y0, x1, y1 = BENCH
    rect(b, x0, y0, x1, y1, (120, 86, 56)); rect(b, x0, y1, x1, y1 + 14, (80, 58, 38))
    for x in (x0 + 30, x1 - 50): rect(b, x, y1, x + 26, FLOOR - 40, (90, 64, 42))
    rect(b, x0 + 30, 800, x1 - 30, 820, (90, 64, 42))
    pcs['bench'] = (b, dict(rim_rgb=(170, 130, 90), shadow=(8, 12)))
    def collars_on_bench(nums, seed):
        L = Layer(seed)
        for n in nums: cx_ = x0 + 60 + (n - 2) * 72; ring(L, cx_, y0 - 20, 30, 12, 11); L.fill([(cx_ - 10, y0 - 4), (cx_ + 10, y0 - 4), (cx_ + 9, y0 + 18), (cx_ - 9, y0 + 18)], (170, 166, 156), smooth=False)
        return L
    pcs['collars6'] = (collars_on_bench(range(2, 8), 3505), dict(rim_rgb=(150, 146, 140), shadow=(3, 4)))
    pcs['spare'] = (collars_on_bench((2, 7), 3506), dict(rim_rgb=(150, 146, 140), shadow=(3, 4)))
    pcs['spare1'] = (collars_on_bench((2,), 3507), dict(rim_rgb=(150, 146, 140), shadow=(3, 4)))
    rm = Layer(3508); remote_box(rm, 1640, 520, 1780, 600, s=0.12); pcs['remote_b'] = (rm, dict(rim_rgb=(80, 80, 84), shadow=(3, 4)))
    sh = Layer(3509)
    for i, (x, y, l) in enumerate(((330, 990, 300), (620, 1010, 280), (880, 980, 300), (1160, 1020, 260), (1440, 990, 290))): sheet_body(sh, x, y, l, 3510 + i)
    pcs['sheets'] = (sh, dict(rim_rgb=(230, 226, 214), shadow=(4, 6)))
    sc = Layer(3516)
    for q in range(5):
        x, y = 600 + q * 70, 930 + g.uniform(-20, 20)
        for p in range(4): sc.stroke([(x + p * 14, y), (x + p * 14 + 60, y + 50)], 3, (40, 36, 32), taper=False)
    sc.fill([(1000, 960), (1120, 940), (1150, 990), (1060, 1010), (1010, 1000)], (110, 120, 130))       # a torn sleeve
    sc.stroke([(1010, 1000), (1030, 980), (1050, 1004), (1070, 984)], 3, (80, 88, 96))
    pcs['scratch'] = (sc, dict(rim_rgb=(150, 140, 130), shadow=(2, 3)))
    ch = Layer(3517); chair_art(ch, 1250, FLOOR); pcs['chair'] = (ch, dict(rim_rgb=(170, 130, 90), shadow=(8, 12)))
    cd = Layer(3518); chair_art(cd, 760, 1000, down=True); pcs['chair_down'] = (cd, dict(rim_rgb=(170, 130, 90), shadow=(4, 6)))
    k = 0.34
    for nm, pose in (('carry_a', CARRY), ('carry_b', CARRY_B)):
        L = Layer(3520 + (nm == 'carry_b'))
        for i, x in enumerate((360, 590, 820, 1050)):
            p = pose if i % 2 == 0 else (CARRY_B if pose is CARRY else CARRY)
            m = Man(x, S8.feet(FLOOR, k), k, face='blank', **p, **OUTFITS[i]); m.draw(L); neck_collar(L, m); sack(L, m)
        pcs[nm] = (L, dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    row_x = (300, 500, 700, 900)
    def row(seed, special=None, look=(0, 0), skip=()):
        L = Layer(seed)
        for i, x in enumerate(row_x):
            if i in skip: continue
            pose = dict(sh_r=-6, el_r=-2, sh_l=6, el_l=2, face='blank', look=look)
            if special and i in special: pose.update(special[i])
            m = Man(x, S8.feet(FLOOR, k), k, **pose, **OUTFITS[i]); m.draw(L); neck_collar(L, m)
        return L
    pcs['row'] = (row(3522, look=(0.6, 0)), dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    pcs['row_jerk'] = (row(3523, {2: dict(sh_r=-170, el_r=-10, hand_r='open', face='afraid')}, look=(0.6, 0)), dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    pcs['row_scream'] = (row(3524, {2: dict(sh_r=-170, el_r=-10, hand_r='open', face='afraid'), 0: dict(face='afraid', sh_r=-40, el_r=-100, sh_l=40, el_l=100)}, look=(0.6, 0)), dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    pcs['row3'] = (row(3560, look=(0.8, 0), skip=(1,)), dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    pcs['row3_jerk'] = (row(3561, {2: dict(sh_r=-170, el_r=-10, hand_r='open', face='afraid')}, look=(0.8, 0), skip=(1,)), dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    pcs['row3_scream'] = (row(3562, {2: dict(sh_r=-170, el_r=-10, hand_r='open', face='afraid'), 0: dict(face='afraid', sh_r=-40, el_r=-100, sh_l=40, el_l=100)}, look=(0.8, 0), skip=(1,)), dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    rs = Layer(3525)                                                                        # the row sitting on the floor along the wall
    for i, x in enumerate(row_x):
        seated(rs, x, FLOOR - 160 * k * 0 - 120, k, collar=True, face='blank', look=(0.5, 0.2), hands=dict(sh_r=-4, el_r=-30, sh_l=4, el_l=30), **{q: v for q, v in OUTFITS[i].items()})
    pcs['row_sit'] = (rs, dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    rs2 = Layer(3526)                                                                       # the row sitting, Ruth's place empty
    for i, x in enumerate(row_x):
        if i == 1: continue
        seated(rs2, x, FLOOR - 120, k, collar=True, face='afraid', look=(0.9, 0), hands=dict(sh_r=-4, el_r=-30, sh_l=4, el_l=30), **OUTFITS[i])
    pcs['row_sit3'] = (rs2, dict(rim_rgb=(220, 190, 150), shadow=(4, 6)))
    pcs['man_back'] = man(1500, FLOOR + 20, 0.4, 3527, back=True, sh_r=16, el_r=40, sh_l=-16, el_l=-40, **OWNER)
    def remote_lap(l, m):
        X, Y, kk = m.x, m.y, m.k; rect(l, X - 70 * kk, Y + 520 * kk, X + 70 * kk, Y + 600 * kk, BOX); rect(l, X - 50 * kk, Y + 534 * kk, X + 50 * kk, Y + 548 * kk, BOX_L)
        l.oval(X - 40 * kk, Y + 570 * kk, 14 * kk, 14 * kk, (60, 80, 100))
    ms = Layer(3528); chair_art(ms, 1250, FLOOR)
    seated(ms, 1250, FLOOR - 130, 0.4, head=24, face='calm', hands=dict(sh_r=10, el_r=-60, sh_l=-10, el_l=60, hand_r='limp', hand_l='limp'), after=remote_lap, **OWNER)
    pcs['man_sleep'] = (ms, dict(rim_rgb=(200, 170, 130), shadow=(8, 12)))
    mc = Layer(3529); chair_art(mc, 1250, FLOOR)
    seated(mc, 1250, FLOOR - 130, 0.4, collar=True, face='stern', look=(0.8, -0.2), hands=dict(sh_r=-20, el_r=-50, sh_l=20, el_l=50, hand_r='fist', hand_l='fist'), **OWNER)
    pcs['man_c'] = (mc, dict(rim_rgb=(200, 170, 130), shadow=(8, 12)))
    mr = Layer(3530); chair_art(mr, 1250, FLOOR)
    seated(mr, 1250, FLOOR - 130, 0.4, collar=True, face='stern', look=(0.9, -0.1), hands=dict(sh_r=-20, el_r=-50, sh_l=110, el_l=-10, hand_r='fist', hand_l='claw'), **OWNER)
    pcs['man_reach'] = (mr, dict(rim_rgb=(200, 170, 130), shadow=(8, 12)))
    pcs['man_lunge'] = man(1380, FLOOR - 80, 0.4, 3531, collar=True, face='stern', look=(0.9, 0), head=14, sh_r=60, el_r=40, sh_l=120, el_l=20, hand_l='claw', hand_r='claw',
                           hip_r=-30, kn_r=60, hip_l=40, kn_l=10, **OWNER)
    def spare_hand(l, m):
        wx, wy = m.J()['wr_l']; ring(l, wx + 20, wy + 10, 34, 14, 11)
    pcs['ruth_up'] = man(1560, FLOOR, k, 3532, collar=True, face='afraid', look=(-0.6, 0), sh_l=40, el_l=50, hand_l='grip', extra=spare_hand, **RUTH)
    def remote_hand(l, m):
        wx, wy = m.J()['wr_l']; rect(l, wx - 26, wy - 20, wx + 34, wy + 30, BOX); rect(l, wx - 20, wy - 14, wx + 28, wy - 4, BOX_L)
    pcs['ruth_remote'] = man(1620, FLOOR, k, 3533, collar=True, face='set', look=(-0.8, 0), sh_l=70, el_l=60, hand_l='grip', sh_r=-10, el_r=-6, extra=remote_hand,
                             **{q: v for q, v in RUTH.items()})
    for i, poses in enumerate((
            [(760, dict(sh_r=-100, el_r=-40, sh_l=120, el_l=30, hip_r=-20, kn_r=30)), (1020, dict(sh_r=-120, el_r=-20, sh_l=60, el_l=60, hip_l=30, kn_l=-20)), (1260, dict(sh_l=100, el_l=40, sh_r=-60, el_r=-30))],
            [(800, dict(sh_r=-150, el_r=-30, sh_l=40, el_l=90, hip_r=-30, kn_r=40)), (980, dict(sh_r=-60, el_r=-90, sh_l=150, el_l=20, hip_l=40, kn_l=10)), (1220, dict(sh_l=160, el_l=10, sh_r=-120, el_r=-40, hip_r=-20))],
            [(740, dict(sh_r=-60, el_r=-120, sh_l=60, el_l=120, hip_r=20, kn_r=-30, head=-20)), (1040, dict(sh_r=-170, el_r=0, sh_l=170, el_l=0, head=20)), (1300, dict(sh_l=90, el_l=90, sh_r=-90, el_r=-90, hip_l=-20))])):
        L = Layer(3540 + i)
        for x, p in poses: Man(x, S8.feet(FLOOR, 0.36), 0.36, **p, **SHADOWMAN).draw(L)
        pcs[f'fight_{"abc"[i]}'] = (L, dict(rim_rgb=(90, 80, 70), shadow=None))
    fh = Layer(3550); limb(fh, (420, 1180), (900, 960), 70, 56, SCRUBS); hand(fh, (900, 960), -70, 'grip', 2.0, PALE, side=-1)
    rect(fh, 920, 900, 1120, 1000, BOX); rect(fh, 940, 914, 1100, 934, BOX_L)
    for q in range(5): rect(fh, 950 + q * 30, 950, 970 + q * 30, 964, BTN)
    pcs['floorhand'] = (fh, dict(rim_rgb=(220, 214, 210), shadow=(4, 6)))
    return cv, pcs, dict(bulb=list(BULB), tags=[[x, S8.feet(FLOOR, k) + 20 * k] for x in row_x])


# ================================================================ remote: the remote close
@piece_set
def remote():
    cv = background((40, 34, 30), (10, 8, 8), 3601)
    b = Layer(3602); full(b, (56, 44, 34)); g = R(3603)
    for i in range(24): y = 46 * i; b.stroke([(-20, y), (1940, y + g.uniform(-10, 10))], 1.6, (70, 56, 44), taper=False)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    L = Layer(3604); geo = remote_box(L)
    pcs['box'] = (L, dict(rim_rgb=(90, 90, 96), shadow=(14, 20)))
    dx, dy, dr = geo['dial']; dk = Layer(3605); dial_knob(dk, dx, dy, dr); pcs['dial'] = (dk, dict(rim_rgb=(110, 110, 116), shadow=(4, 6)))
    fg = Layer(3606); limb(fg, (1500, 1400), (1060, 900), 150, 110, (140, 120, 100)); tips = hand(fg, (1060, 900), -150, 'point', 3.2, SKIN_R, side=1)
    pcs['finger'] = (fg, dict(rim_rgb=(220, 200, 180), shadow=(14, 20)))
    fp = Layer(3607); limb(fp, (1500, 1400), (1060, 900), 150, 110, SCRUBS); hand(fp, (1060, 900), -150, 'point', 3.2, mix(SKIN_R, DIRT, 0.2), side=1)
    pcs['ruthfinger'] = (fp, dict(rim_rgb=(220, 200, 180), shadow=(14, 20)))
    tp = Layer(3608); limb(tp, (1600, 1400), (1180, 920), 150, 110, SCRUBS); ttips = hand(tp, (1180, 920), -170, 'fist', 3.0, mix(PALE, DIRT, 0.2), side=1)
    pcs['thumb'] = (tp, dict(rim_rgb=(220, 200, 180), shadow=(14, 20)))
    return cv, pcs, dict(geo, pivots={'dial': [dx, dy]}, tip=[float(v) for v in tips[1]], tips=[[float(v) for v in q] for q in tips], thumbtip=[float(v) for v in ttips[0]])


# ================================================================ collars: six collars on black; collar 8; the cutaway
CX = [330 + i * 252 for i in range(6)]


@piece_set
def collars():
    cv = background((20, 20, 22), (2, 2, 2), 3701)
    b = Layer(3702); full(b, (16, 16, 18)); b.fill(ell(960, 700, 900, 140), (30, 30, 32)); put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    for i, x in enumerate(CX):
        L = Layer(3710 + i); ring(L, x, 560, 104, 40, 30); tag(L, x, 610, 1.1)
        pcs[f'c{i + 2}'] = (L, dict(rim_rgb=(170, 166, 160), shadow=(8, 12)), (lambda im, off, x=x, n=i + 2: text_on(im, off, x, 610 + 58, str(n), FI, 48, (40, 38, 34))))
    c8 = Layer(3720); ring(c8, 960, 560, 150, 58, 40, rgb=(120, 122, 128), hi=(220, 224, 230)); tag(c8, 960, 630, 1.5, rgb=(220, 220, 214))
    pcs['c8'] = (c8, dict(rim_rgb=(220, 224, 230), shadow=(8, 12)), lambda im, off: text_on(im, off, 960, 630 + 80, '8', FI, 66, (40, 38, 34)))
    cu = Layer(3721)                                                                         # the cutaway: the collar opened, wires, a coin battery
    half(cu, 960, 480, 420, 150, 120, -1); half(cu, 960, 480, 420, 150, 120, 1)
    rect(cu, 640, 520, 1280, 640, (24, 24, 26)); g = R(3722)
    for q in range(14):
        y = 540 + q * 7; cu.stroke([(660, y), (800 + g.uniform(0, 200), y + g.uniform(-20, 20)), (1260, y + g.uniform(-30, 30))], 3, [(200, 60, 50), (60, 140, 200), (220, 190, 60), (90, 180, 90)][q % 4])
    for q in range(5): rect(cu, 720 + q * 100, 548, 780 + q * 100, 600, (30, 70, 40)); cu.dot(750 + q * 100, 574, 8, (200, 180, 120))
    cu.oval(1180, 580, 46, 46, (200, 200, 206)); cu.oval(1180, 580, 36, 36, (170, 170, 178))
    pcs['cut'] = (cu, dict(rim_rgb=(170, 166, 160), shadow=(8, 12)))
    return cv, pcs, dict(cx=CX, battery=[1180, 580])


# ================================================================ stamp: the Russian stamp and the logo pressed into iron
def pyramid_logo(L, cx, cy, s, ink, hi, collars=False, top=False, seed=0):
    """workers hauling a stone up a pyramid: a stepped triangle, a block on a rope, five bent figures"""
    P = lambda u, v: (cx + u * s, cy + v * s)
    for q in range(6):
        y0 = 260 - q * 90; hw = 460 - q * 76
        L.fill([P(-hw, y0), P(hw, y0), P(hw - 20, y0 - 84), P(-hw + 20, y0 - 84)], ink, smooth=False)
        L.stroke([P(-hw + 20, y0 - 84), P(hw - 20, y0 - 84)], 4 * s + 0.5, hi, taper=False)
    L.fill([P(120, -60), P(220, -100), P(250, -30), P(150, 10)], hi, smooth=False)            # the block on the slope
    L.stroke([P(150, -40), P(380, 120)], 5 * s + 0.6, hi)
    for i in range(5):                                                                         # figures pulling the rope, bent forward
        fx, fy = 300 + i * 70, 160 + i * 34 - 40
        L.oval(cx + fx * s + 26 * s, cy + (fy - 60) * s, 14 * s, 14 * s, hi)
        L.stroke([P(fx + 20, fy - 46), P(fx - 6, fy)], 9 * s + 0.6, hi); L.stroke([P(fx - 6, fy), P(fx - 26, fy + 50)], 7 * s + 0.6, hi); L.stroke([P(fx - 6, fy), P(fx + 16, fy + 50)], 7 * s + 0.6, hi)
        L.stroke([P(fx + 18, fy - 40), P(fx - 30, fy - 26)], 5 * s + 0.6, hi)
        if collars: L.stroke([P(fx + 14, fy - 52), P(fx + 34, fy - 48)], 6 * s + 0.6, (200, 40, 40), taper=False)
    if top:
        L.oval(cx, cy + (-300 - 60) * s, 16 * s, 16 * s, hi); L.stroke([P(0, -344), P(0, -280)], 9 * s + 0.6, hi)
        L.stroke([P(0, -330), P(40, -320)], 6 * s + 0.6, hi); rect(L, cx + 36 * s, cy - 336 * s, cx + 62 * s, cy - 312 * s, (20, 20, 22))


@piece_set
def stamp_():
    cv = background((70, 66, 62), (24, 22, 20), 3801)
    b = Layer(3802); full(b, IRON); g = R(3803)
    for _ in range(500): b.dot(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(1, 5), mix(IRON, (90, 86, 80), g.uniform(0, 1)))
    for _ in range(40): b.oval(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(20, 90), g.uniform(10, 40), mix(IRON, RUST, g.uniform(0.2, 0.6)))
    put(cv, b, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    lg = Layer(3804); pyramid_logo(lg, 960, 420, 0.7, (40, 38, 36), (104, 100, 94)); pcs['logo'] = (lg, dict(rim_rgb=(110, 106, 100), shadow=(2, 3)))
    tx = Layer(3805); rect(tx, 400, 700, 1520, 820, (52, 50, 48)); box(tx, 400, 700, 1520, 820, 6, (90, 86, 80))
    pcs['label'] = (tx, dict(rim_rgb=(100, 96, 90), shadow=(2, 3)), lambda im, off: text_on(im, off, 960, 760, 'ТРУД  ·  ПОРЯДОК  ·  Nº 6', FCB, 66, (130, 124, 116)))
    return cv, pcs


SETS['stamp'] = SETS.pop('stamp_')


# ================================================================ dclass: the test room
@piece_set
def dclass():
    cv = background((170, 176, 178), (90, 96, 98), 3901)
    w = Layer(3902); full(w, (184, 190, 192)); rect(w, -20, 880, 1940, 1100, (120, 126, 128))
    for k in range(10): w.stroke([(k * 220, 880), (960 + (k * 220 - 960) * 1.7, 1100)], 2, (108, 114, 116), taper=False)
    rect(w, 1400, 200, 1800, 460, (40, 44, 48)); rect(w, 1420, 220, 1780, 440, (90, 110, 120))                 # observation window
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    st = Layer(3903); st.fill(ell(960, 840, 120, 26), (90, 90, 96)); rect(st, 948, 840, 972, 980, (60, 60, 66)); st.fill(ell(960, 980, 90, 18), (60, 60, 66))
    pcs['stool'] = (st, dict(rim_rgb=(150, 150, 156), shadow=(6, 8)))
    k = 0.46
    def sit(seed, collar, face='afraid', look=(0, 0), hands=None):
        L = Layer(seed); seated(L, 960, 830, k, collar=collar, face=face, look=look, hands=hands or dict(sh_r=-4, el_r=-30, sh_l=4, el_l=30), **DCLASS); return (L, dict(rim_rgb=(240, 200, 160)))
    pcs['sit'] = sit(3904, False, look=(-0.4, -0.2)); pcs['sit_c'] = sit(3905, True, look=(-0.6, -0.4))
    pcs['stand'] = man(960, 980, k, 3906, collar=True, face='afraid', look=(-0.5, 0), sh_r=-6, el_r=-2, sh_l=6, el_l=2, **DCLASS)
    pcs['arm'] = man(960, 980, k, 3907, collar=True, face='afraid', look=(-0.9, -0.3), head=-8, sh_r=-150, el_r=-20, hand_r='open', sh_l=10, el_l=10, **DCLASS)
    pcs['jerk'] = man(960, 980, k, 3908, collar=True, face='afraid', look=(0.8, -0.4), head=10, sh_r=-60, el_r=-90, hand_r='claw', sh_l=120, el_l=40, hand_l='open', **DCLASS)
    gl = Layer(3909); my = S8.feet(830 - 560 * k * 0, k) ; nx, ny = 960, 830 - 560 * k
    for sd in (-1, 1): limb(gl, (960 + sd * 420, ny - 240), (960 + sd * 70, ny - 12), 22, 18, (60, 70, 90)); hand(gl, (960 + sd * 70, ny - 12), sd * -60, 'grip', 0.9, (236, 238, 240), side=-sd, nails=False)
    pcs['gloves'] = (gl, dict(rim_rgb=(220, 230, 240), shadow=(6, 8)))
    return cv, pcs, dict(neck=[nx, ny])


# ================================================================ lab: the take-apart bench
C2 = (640, 520); C8 = (1300, 520)


@piece_set
def lab():
    cv = background((200, 204, 206), (130, 136, 138), 4001)
    b = Layer(4002); full(b, (210, 214, 216)); b.fill([(120, 160), (1800, 140), (1840, 1000), (90, 1020)], (246, 246, 242), smooth=False)
    put(cv, b, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    c2 = Layer(4003); ring(c2, *C2, 160, 60, 40); tag(c2, C2[0], C2[1] + 70, 1.3)
    pcs['c2'] = (c2, dict(rim_rgb=(170, 166, 160), shadow=(8, 12)), lambda im, off: text_on(im, off, C2[0], C2[1] + 70 + 66, '2', FI, 56, (40, 38, 34)))
    c8 = Layer(4004); ring(c8, *C8, 160, 60, 40, rgb=(120, 122, 128), hi=(220, 224, 230)); tag(c8, C8[0], C8[1] + 70, 1.3, rgb=(220, 220, 214))
    pcs['c8'] = (c8, dict(rim_rgb=(220, 224, 230), shadow=(8, 12)), lambda im, off: text_on(im, off, C8[0], C8[1] + 70 + 66, '8', FI, 56, (40, 38, 34)))
    pt = Layer(4005); g = R(4006); spots = []
    for q in range(12):
        x, y = 300 + (q % 6) * 240, 380 + (q // 6) * 330
        if q % 4 == 0: half(pt, x, y, 90, 34, 30, 1 if q % 8 == 0 else -1)
        elif q % 4 == 1: rect(pt, x - 50, y - 30, x + 50, y + 30, (30, 70, 40)); pt.dot(x, y, 8, (200, 180, 120))
        elif q % 4 == 2:
            for p in range(4): pt.stroke([(x - 60, y - 20 + p * 12), (x + 60, y - 10 + p * 12)], 4, [(200, 60, 50), (60, 140, 200), (220, 190, 60), (90, 180, 90)][p])
        else: pt.oval(x, y, 30, 30, (190, 190, 196)); pt.oval(x, y, 22, 22, (160, 160, 168))
        rect(pt, x - 40, y + 60, x + 40, y + 96, (250, 246, 220)); spots.append((x, y + 78, 'ABCDEFGHJKLM'[q] + str(q % 3 + 1)))
    pcs['parts'] = (pt, dict(rim_rgb=(200, 200, 196), shadow=(4, 6)), lambda im, off: [text_on(im, off, x, y, s, FCB, 26, (40, 36, 34)) for x, y, s in spots])
    tw = Layer(4007); tw.stroke([(1900, -100), (1010, 560)], 14, (190, 194, 200), taper=False); tw.stroke([(1930, -60), (1030, 570)], 14, (170, 174, 180), taper=False)
    pcs['tweezers'] = (tw, dict(rim_rgb=(230, 234, 240), shadow=(10, 14)))
    pr = Layer(4008); rect(pr, 990, 540, 1050, 600, (20, 18, 24)); pr.stroke([(1000, 550), (1040, 590)], 3, (90, 60, 120)); pr.stroke([(1040, 550), (1000, 590)], 3, (90, 60, 120))
    pcs['part'] = (pr, dict(rim_rgb=(120, 90, 160), shadow=(3, 4)))
    tr = Layer(4009); tr.fill(ell(1020, 560, 26, 30), (30, 30, 34)); rect(tr, 994, 560, 1046, 580, (30, 30, 34))
    for q in (-1, 0, 1): tr.stroke([(1020 + q * 14, 580), (1020 + q * 14, 640)], 4, (190, 190, 196), taper=False)
    pcs['transistor'] = (tr, dict(rim_rgb=(160, 160, 166), shadow=(3, 4)))
    return cv, pcs, dict(c2=list(C2), c8=list(C8), tip=[1020, 570], leds=[[C2[0] + 120, C2[1] - 30], [C8[0] + 120, C8[1] - 30]])


# ================================================================ lockers: Site-19
@piece_set
def lockers():
    cv = background((150, 156, 160), (80, 86, 90), 4101)
    w = Layer(4102); full(w, (160, 166, 170)); rect(w, -20, 940, 1940, 1100, (110, 116, 120))
    doors = []
    for r_ in range(5):
        for c in range(9):
            x0, y0 = 150 + c * 180, 80 + r_ * 168; rect(w, x0, y0, x0 + 160, y0 + 150, STEEL); box(w, x0, y0, x0 + 160, y0 + 150, 4, STEEL_D)
            for q in range(3): rect(w, x0 + 30, y0 + 30 + q * 14, x0 + 130, y0 + 36 + q * 14, STEEL_D)
            rect(w, x0 + 60, y0 + 100, x0 + 100, y0 + 124, (230, 226, 214)); doors.append((x0 + 80, y0 + 112, r_ * 9 + c + 1))
    put(cv, w, cut=False, shadow=None, wash=0.03, pool=0)
    pcs = {}
    nm = Layer(4103); pcs['numbers'] = (nm, NONE, lambda im, off: [text_on(im, off, x, y, f'{n:03d}', FCB, 20, (40, 40, 44)) for x, y, n in doors])
    pl = Layer(4104); locked = [doors[i] for i in (11, 12, 13, 20, 21, 22)]
    for x, y, n in locked:
        pl.stroke(ell(x + 40, y - 30, 16, 20, math.pi, 2 * math.pi, 14), 6, (150, 150, 156), taper=False); rect(pl, x + 20, y - 30, x + 60, y + 4, (180, 150, 50))
    pcs['locks'] = (pl, dict(rim_rgb=(220, 200, 120), shadow=(3, 4)))
    lb = Layer(4105); rect(lb, 360, 20, 1560, 64, (230, 226, 214)); pcs['sign'] = (lb, NONE, lambda im, off: text_on(im, off, 960, 42, 'SITE-19  ·  SCP-010  ·  ITEMS 010-2 TO 010-7', FB, 28, (40, 40, 44)))
    return cv, pcs, dict(locked=[[x, y] for x, y, n in locked])


FB = S8.FB


# ================================================================ logo: the pyramid big
@piece_set
def logo():
    cv = background((40, 36, 32), (10, 8, 8), 4201)
    b = Layer(4202); full(b, (44, 40, 36)); g = R(4203)
    for _ in range(200): b.dot(g.uniform(0, 1920), g.uniform(0, 1080), g.uniform(2, 6), (52, 48, 42))
    put(cv, b, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    for nm, col, top in (('plain', False, False), ('collared', True, False), ('top', True, True)):
        L = Layer(4204 + len(pcs)); pyramid_logo(L, 960, 620, 1.2, (70, 62, 52), (200, 186, 160), collars=col, top=top); pcs[nm] = (L, dict(rim_rgb=(220, 200, 170), shadow=(4, 6)))
    return cv, pcs, dict(top=[960, 620 - 330 * 1.2], workers=[[960 + (300 + i * 70 + 20) * 1.2, 620 + (160 + i * 34 - 92) * 1.2] for i in range(5)])


# ================================================================ file: the desk and every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(4301)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 160, 1350, 400, (240, 236, 226)); rect(pg, 1162, 172, 1338, 388, (24, 24, 28)); ring(pg, 1250, 290, 60, 24, 14)   # photo: a collar
    LINES = ['Item #: SCP-010', 'Object Class: Safe', '', 'Six cast iron collars,', 'one remote control.', '', 'Kept at Site-19.']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-010', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'COLLARS OF CONTROL', FI, 36, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(4303 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    rg = Layer(4306); rg.stroke(ell(SCALE_X[0], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (rg, NONE)

    def lines_sheet(seed, title, rows, y0=360, gap=70, size=34, rgb=PAPER, font=FCB):
        c = sheet(seed, rgb=rgb)
        def post(im, off):
            if title: text_on(im, off, 960, 220, title, FI, 58, (40, 36, 34))
            for i, s in enumerate(rows): tl(im, off, 600, y0 + i * gap, s, font, size, (40, 36, 34))
        return (c, CK, post)
    pcs['nodate'] = lines_sheet(4310, 'RECOVERY', ['Location: Midwestern', '          United States', '', 'Date:', '', 'Names:'], y0=340, gap=72)
    nb = sheet(4311, 640, 140, 1280, 960, (244, 236, 170))                                     # the police notebook
    for q in range(14): nb.stroke([(650, 230 + q * 52), (1276, 228 + q * 52)], 2, (150, 170, 200), taper=False)
    nb.stroke([(720, 140), (720, 960)], 2, (220, 120, 120), taper=False)
    for q in range(7): nb.oval(680, 180 + q * 120, 12, 12, (60, 50, 40))
    pcs['notebook'] = (nb, CK, lambda im, off: (tl(im, off, 760, 300, 'Basement. 5 dead.', FH, 40, (40, 50, 90)), tl(im, off, 760, 400, 'Owner among them.', FH, 40, (40, 50, 90))))
    pcs['note'] = lines_sheet(4312, '', ['Note:', '', 'SCP-010 has been shown to', 'work more effectively in', 'creating unskilled labor', 'than for any other task.', '', 'The logo is apt.', '', '~ Dr.'], y0=200, gap=66, size=32)
    pcs['log'] = lines_sheet(4313, 'SITE-19  ITEM LOG', ['Item:', 'Issued to:', 'Task:', '', 'Status: repaired', '        (+12% response)'], y0=360, gap=80, size=36)
    h = Layer(4314); rect(h, 590, 200 + 4 * 66 - 26, 1300, 200 + 4 * 66 + 26, (240, 200, 60)); pcs['hl_note'] = (h, dict(NONE, wash=0))
    bl = sheet(4315); pcs['blank'] = (bl, CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-010', FI, 80, (40, 36, 34)))
    def st(nm, lines, w, h_, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h_, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-010', 'COLLARS OF CONTROL'], 1300, 380, rot=4, seed=31)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=32)
    st('st_nomatch', ['NO MATCH'], 800, 200, rot=-5, seed=33, xy=(960, 760))
    st('st_safe', ['SAFE'], 600, 200, rot=5, seed=34, xy=(960, 720))
    return cv, pcs


SETS['eye'] = S8.eyes


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
