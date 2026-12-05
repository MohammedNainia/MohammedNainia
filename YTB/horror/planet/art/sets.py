"""Cut-out pieces for "They Want Out" (after SCP-007 "Abdominal Planet", unknown author, SCP Wiki, CC BY-SA 3.0), 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The planet is the star; it is painted live in anim.py (planet.py: a turning globe with weather, city lights and a war).
Here: the file (with the Safe / Euclid / Keter danger scale), the man's room and the man, the records printout, the
telescope hill through the microscope, the control room and Haru (the jointed puppet, only the eyes).
Sets: file, room, records, scopes, control, haru."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from paper import Layer, sprite, background, R, INK, SS
import puppet
from puppet import Haru, hand, card, limb, SKIN

ROOT = os.path.join(HERE, 'out', 'sprites')
FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'
SETS = {}
STEEL = (96, 100, 106); STEEL_D = (52, 54, 60); STEEL_L = (150, 154, 160)
SKIN_M = (232, 206, 186); SKIN_MD = (180, 146, 126); HAIR = (96, 64, 40); SHIRT = (236, 236, 230); SHIRT_D = (190, 190, 186)
SCALE_C = [('SAFE', (60, 170, 80)), ('EUCLID', (235, 160, 30)), ('KETER', (210, 40, 40))]


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')); pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = card(v[0], **v[1]) if v[1].get('cut', True) else sprite(v[0], **v[1])
            if len(v) > 2: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = list(off)
        if not k.startswith('x_'): sheet.alpha_composite(im, tuple(int(o) for o in off))
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def text_on(im, off, x, y, s, font, size, fill, rot=0, stroke=0, sfill=None):
    f = ImageFont.truetype(font, int(size * SS))
    t = Image.new('RGBA', (int(size * SS * (len(s) + 2)), int(size * SS * 2.4)), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sfill)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    im.alpha_composite(t, (int(x * SS - off[0] - t.width / 2), int(y * SS - off[1] - t.height / 2)))


def mix(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))


def stamp_img(text, rgb, size=150, w=1300, h=380, rot=8, seed=5):
    st = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((20, 20, w - 20, h - 20), 30, outline=rgb + (235,), width=20)
    dd.text((w // 2, h // 2), text, font=ImageFont.truetype(FONT_I, size), fill=rgb + (235,), anchor='mm')
    a = np.asarray(st).copy(); m = R(seed).random(a.shape[:2]) < 0.14; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    return Image.fromarray(a).rotate(rot, Image.BICUBIC, expand=True)


def rig_img(lay_fn=None, **pose):
    cv = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); Haru(**pose).render(cv)
    if lay_fn: lay_fn(cv)
    box = cv.getbbox(); return ('img', cv.crop(box), (box[0], box[1]))


# ================================================================ the man: pale, kind, a white shirt cut away at the middle; a hollow
MAN = dict(x=540, y=640)                     # his head's centre
HOLLOW = (540, 1080); HOLLOW_R = 150          # where the planet floats


def man_art(L, x, y, smile=1.0):
    P = lambda u, v: (x + u, y + v)
    L.fill([P(-250, 260), P(-140, 190), P(-50, 170), P(50, 170), P(140, 190), P(250, 260), P(270, 760), P(-270, 760)], SHIRT)   # the shirt
    L.stroke([P(0, 200), P(0, 290)], 3, SHIRT_D); L.fill([P(-60, 170), P(0, 250), P(60, 170)], SKIN_M)                       # the open collar
    hx, hy = HOLLOW
    L.oval(hx, hy, HOLLOW_R + 40, HOLLOW_R + 50, SKIN_M); L.oval(hx, hy, HOLLOW_R + 18, HOLLOW_R + 26, SKIN_MD)               # clean skin round the hollow
    L.oval(hx, hy, HOLLOW_R + 4, HOLLOW_R + 10, (14, 10, 12))                                                              # the hollow: dark
    for q in range(10): a = q / 10 * 6.283; L.stroke([(hx + math.cos(a) * (HOLLOW_R + 42), hy + math.sin(a) * (HOLLOW_R + 52)), (hx + math.cos(a) * (HOLLOW_R + 60), hy + math.sin(a) * (HOLLOW_R + 70))], 3, SHIRT_D)   # the cut shirt edge
    L.fill([P(-34, 110), P(34, 110), P(30, 190), P(-30, 190)], SKIN_M, smooth=False)                                         # neck
    L.oval(x, y, 120, 150, SKIN_M); L.oval(x - 118, y + 10, 18, 30, SKIN_MD); L.oval(x + 118, y + 10, 18, 30, SKIN_MD)       # head, ears
    L.fill([P(-130, -40), P(-110, -130), P(-40, -170), P(40, -175), P(110, -130), P(134, -30), P(100, -80), P(40, -110), P(-20, -90), P(-90, -100)], HAIR)   # messy hair
    for q in range(6): L.stroke([P(-90 + q * 36, -150), P(-80 + q * 36, -100)], 4, (70, 46, 28))
    for sx in (-1, 1):
        L.oval(x + sx * 44, y + 6, 18, 12, (250, 250, 246)); L.oval(x + sx * 44, y + 8, 9, 10, (60, 80, 70)); L.dot(x + sx * 42, y + 4, 3, (255, 255, 255))
        L.stroke([P(sx * 20, -30), P(sx * 70, -38)], 5, (80, 54, 34))
    L.stroke([P(-4, 20), P(-12, 60), P(6, 66)], 3, SKIN_MD)
    L.stroke([P(-44, 92), P(0, 92 + 14 * smile), P(44, 88)], 5, (150, 80, 80))                                                # the kind half-smile
    L.shade(oval=(x + 80, y + 40, 60, 110), k=(0.85, 0.82, 0.82), blur=30)


def arm(L, sh, wr, sd):
    limb(L, sh, wr, 64, 50, SHIRT); hand(L, wr, -math.degrees(math.atan2(wr[0] - sh[0], wr[1] - sh[1])), 'relaxed' if sd else 'open', 2.2, SKIN_M, side=sd)


# ================================================================ n1, n3: the file, with the danger scale
SCALE_Y = 780; SCALE_X = (260, 400, 540)


@piece_set
def file():
    cv = background((24, 20, 18), (12, 10, 10), 21)
    pcs = {}
    p = Layer(22)
    p.fill([(150, 300), (950, 270), (980, 1660), (170, 1700)], (226, 220, 204), smooth=False)
    for i in range(12):
        y = 1100 + i * 42
        if i % 5 != 4: p.stroke([(220, y + i * 0.6), (220 + R(23 + i).uniform(380, 640), y + i * 0.6 - 6)], 14 if i % 3 == 1 else 5, (30, 28, 30) if i % 3 == 1 else (120, 116, 110), taper=False)
    p.stroke([(180, 340), (930, 316)], 2, (180, 60, 60), taper=False)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):                                                  # the danger scale, all dim
        p.fill([(x - 64, SCALE_Y - 34), (x + 64, SCALE_Y - 36), (x + 64, SCALE_Y + 34), (x - 64, SCALE_Y + 36)], mix(rgb, (226, 220, 204), 0.7), smooth=False)
        p.stroke([(x - 64, SCALE_Y - 34), (x + 64, SCALE_Y - 36), (x + 64, SCALE_Y + 34), (x - 64, SCALE_Y + 36), (x - 64, SCALE_Y - 34)], 3, mix(rgb, (0, 0, 0), 0.2), smooth=False, taper=False)
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)

    def post(im, off):
        text_on(im, off, 440, 400, 'SCP-007', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 395, 490, 'ABDOMINAL PLANET', FONT_B, 38, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 600, 'Item #: SCP-007', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 660, 'Object Class: Euclid', FONT_M, 30, (40, 36, 36), rot=1.6)
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FONT_I, 34, mix(rgb, (226, 220, 204), 0.45))
        text_on(im, off, 760, 1000, 'IT WANTS OUT?', FONT_H, 40, (180, 20, 24), rot=6)
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    on = Layer(23); x = SCALE_X[1]; rgb = SCALE_C[1][1]                                           # EUCLID, lit
    on.fill([(x - 64, SCALE_Y - 34), (x + 64, SCALE_Y - 36), (x + 64, SCALE_Y + 34), (x - 64, SCALE_Y + 36)], rgb, smooth=False)
    pcs['euclid_on'] = (on, dict(cut=False, wash=0, pool=0), lambda im, off: text_on(im, off, x, SCALE_Y, 'EUCLID', FONT_I, 34, (40, 20, 0)))
    ring = Layer(24)                                                                            # a red marker ring round it
    ring.stroke([(x + math.cos(a) * 118, SCALE_Y + math.sin(a) * 66) for a in np.linspace(-0.3, 6.6, 60)], 6, (200, 20, 24), taper=False)
    pcs['ring'] = (ring, dict(cut=False, wash=0, pool=0))
    ph = Layer(25)                                                                              # the photo: him, smiling, the glow in his middle
    ph.fill([(680, 520), (940, 510), (948, 900), (688, 910)], (240, 236, 226), smooth=False)
    ph.fill([(696, 536), (930, 528), (934, 860), (702, 868)], (60, 56, 52), smooth=False)
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = stamp_img('NO MATCH', (196, 26, 30), size=150, w=1100, seed=25)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1280 * SS - st.height // 2))
    return cv, pcs


PHOTO = dict(cx=815, cy=700, s=0.3)          # where the man sits inside the photo (anim draws a small man + planet there)


# ================================================================ n1, n4, n7, the end: his room; him at the chess table
@piece_set
def room():
    cv = background((70, 62, 54), (30, 26, 22), 31)
    pcs = {}
    w = Layer(32); r = R(33)
    w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (120, 108, 92), smooth=False)
    w.fill([(-20, 1400), (1100, 1400), (1100, 1960), (-20, 1960)], (80, 66, 54), smooth=False)       # floor
    for x0 in range(-20, 1100, 120): w.stroke([(x0, 1400), (x0 - 60, 1960)], 2, (70, 58, 46), taper=False)
    w.fill([(40, 1000), (330, 1000), (330, 1420), (40, 1420)], (90, 70, 60), smooth=False); w.fill([(40, 960), (330, 960), (330, 1040), (40, 1040)], (210, 204, 196))   # the bed
    w.fill([(800, 420), (1060, 420), (1060, 1400), (800, 1400)], (90, 62, 40), smooth=False)          # the bookshelf
    for row in range(5):
        y0 = 450 + row * 190; w.fill([(800, y0 + 170), (1060, y0 + 170), (1060, y0 + 186), (800, y0 + 186)], (70, 46, 30), smooth=False)
        x = 816
        while x < 1040:
            bw = r.uniform(16, 30); w.fill([(x, y0 + r.uniform(40, 70)), (x + bw, y0 + r.uniform(40, 70)), (x + bw, y0 + 170), (x, y0 + 170)], mix((140, 60, 50), (60, 90, 120), r.uniform(0, 1)), smooth=False); x += bw + 3
    w.stroke([(160, 960), (160, 700)], 6, (50, 44, 40), taper=False); w.fill([(110, 640), (210, 640), (230, 720), (90, 720)], (230, 200, 150))   # the lamp
    w.oval(980, 90, 50, 34, (40, 40, 44)); w.oval(980, 100, 22, 16, (10, 10, 12))                       # the camera dome
    pcs['wall'] = (w, dict(cut=False))
    m = Layer(34); man_art(m, MAN['x'], MAN['y']); pcs['man'] = (m, dict(rim_rgb=(220, 210, 200)))
    a = Layer(35); arm(a, (300, 900), (380, 1330), 1); arm(a, (780, 900), (700, 1330), -1); pcs['arms'] = (a, dict(rim_rgb=(220, 210, 200)))
    wv = Layer(36); arm(wv, (780, 900), (900, 520), -1); pcs['arm_wave'] = (wv, dict(rim_rgb=(220, 210, 200)))
    wl = Layer(37); arm(wl, (300, 900), (380, 1330), 1); pcs['arm_left'] = (wl, dict(rim_rgb=(220, 210, 200)))
    t = Layer(38)                                                                                 # the chess table in front of him
    t.fill([(120, 1320), (960, 1320), (1000, 1420), (80, 1420)], (110, 76, 46), smooth=False)
    t.stroke([(200, 1420), (190, 1960)], 30, (80, 54, 32), taper=False); t.stroke([(880, 1420), (890, 1960)], 30, (80, 54, 32), taper=False)
    for i in range(8):
        for j in range(2):
            x0 = 300 + i * 60 - j * 10; y0 = 1330 + j * 40
            t.fill([(x0, y0), (x0 + 58, y0), (x0 + 56, y0 + 38), (x0 - 2, y0 + 38)], (230, 220, 200) if (i + j) % 2 else (60, 44, 30), smooth=False)
    for q, (px, col) in enumerate(((330, (240, 236, 226)), (420, (240, 236, 226)), (560, (30, 26, 24)), (680, (30, 26, 24)))):
        t.fill([(px - 14, 1340), (px + 14, 1340), (px + 10, 1290), (px - 10, 1290)], col); t.oval(px, 1282, 12, 12, col)
    pcs['table'] = (t, dict(rim_rgb=(200, 170, 130)))
    q = Layer(39); q.fill([(600, 1340), (632, 1340), (626, 1270), (606, 1270)], (30, 26, 24)); q.oval(616, 1258, 16, 16, (30, 26, 24)); q.fill([(600, 1240), (632, 1240), (624, 1226), (608, 1226)], (30, 26, 24))
    pcs['queen'] = (q, dict(rim_rgb=(120, 110, 100)))
    f = Layer(40)                                                                                 # the request forms: DENIED, DENIED, DENIED
    for k in range(5):
        dx, dy = R(41 + k).uniform(-30, 30), -k * 14
        f.fill([(130 + dx, 1500 + dy), (520 + dx, 1490 + dy), (530 + dx, 1960), (140 + dx, 1960)], (236, 232, 220), smooth=False)
    pcs['forms'] = (f, dict(rim_rgb=(210, 206, 196)), lambda im, off: [text_on(im, off, 330, 1560, 'REQUEST: COMPUTER', FONT_B, 26, (30, 30, 30), rot=1), text_on(im, off, 330, 1600, 'WITH INTERNET ACCESS', FONT_B, 26, (30, 30, 30), rot=1)])
    for k in range(3):
        st = stamp_img('DENIED', (196, 26, 30), size=150, w=760, h=260, rot=8 - k * 9, seed=42 + k)
        pcs['denied%d' % k] = ('img', st, (int((330 + k * 18) * SS - st.width // 2), int((1720 - k * 50) * SS - st.height // 2)))
    return cv, pcs


# ================================================================ n3: the records printout
@piece_set
def records():
    cv = background((30, 32, 36), (12, 12, 14), 51)
    pcs = {}
    p = Layer(52)
    p.fill([(140, 260), (940, 250), (950, 1700), (150, 1710)], (236, 236, 228), smooth=False)
    for k in range(30): p.stroke([(140, 300 + k * 48), (950, 296 + k * 48)], 1, (200, 220, 200), taper=False)   # tractor-feed bands
    for y0 in (500, 640, 780):
        p.fill([(440, y0 - 20), (860, y0 - 22), (860, y0 + 22), (440, y0 + 20)], (20, 20, 20), smooth=False)          # redacted values
    pcs['sheet'] = (p, dict(rim_rgb=(210, 210, 200)), lambda im, off: [text_on(im, off, 540, 360, 'RECORDS SEARCH', FONT_M, 50, (30, 30, 30)),
                                                                      text_on(im, off, 290, 500, 'NAME', FONT_M, 40, (30, 30, 30)), text_on(im, off, 290, 640, 'SSN', FONT_M, 40, (30, 30, 30)),
                                                                      text_on(im, off, 290, 780, 'LICENCE', FONT_M, 40, (30, 30, 30)), text_on(im, off, 540, 940, 'RESULT: 0 ENTRIES', FONT_M, 40, (30, 30, 30))])
    st = stamp_img('NO MATCH', (196, 26, 30), size=170, w=1100, seed=53)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 660 * SS - st.height // 2))
    return cv, pcs


# ================================================================ n2, n6: through the microscope: a coast and a walled town; a hill of telescopes
def scope_frame(L):
    """the round black frame of the eyepiece"""
    pts_out = [(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)]
    return pts_out


@piece_set
def scopes():
    cv = background((20, 30, 50), (6, 8, 16), 61)
    pcs = {}
    g = Layer(62); r = R(63)
    g.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (14, 20, 40), smooth=False)     # their night sky
    for k in range(120): g.dot(r.uniform(-20, 1100), r.uniform(0, 1100), r.uniform(1, 3), (220, 220, 240))
    g.fill([(-20, 1250), (200, 1080), (540, 1000), (880, 1060), (1100, 1200), (1100, 1960), (-20, 1960)], (40, 56, 40))    # the hill
    for k in range(200): x = r.uniform(-20, 1100); y = r.uniform(1060, 1960); g.stroke([(x, y), (x + r.uniform(-8, 8), y - r.uniform(10, 30))], 2, (60, 80, 50))
    pcs['hill'] = (g, dict(cut=False))
    POS = [(r.uniform(60, 1020), r.uniform(1100, 1850)) for k in range(34)]
    POS.sort(key=lambda p: p[1])
    for nm, ang in (('flat', 1.35), ('up', 0.25)):
        L = Layer(64 if nm == 'flat' else 65)
        for x, y in POS:
            s = 0.9 + (y - 1100) / 750 * 1.2; a = ang + r.uniform(-0.12, 0.12)
            L.stroke([(x - 20 * s, y), (x, y - 50 * s), (x + 20 * s, y)], 2 * s, (60, 40, 24), taper=False)            # tripod
            L.stroke([(x - math.sin(a) * 30 * s, y - 50 * s + math.cos(a) * 30 * s), (x + math.sin(a) * 80 * s, y - 50 * s - math.cos(a) * 80 * s)], 12 * s, (196, 150, 70), taper=False)   # brass tube
            L.dot(x + math.sin(a) * 80 * s, y - 50 * s - math.cos(a) * 80 * s, 7 * s, (240, 230, 180))
        pcs['scopes_' + nm] = (L, dict(cut=False, wash=0, pool=0))
    return cv, pcs


# ================================================================ n2: the surface close-up: an ocean, a sailing ship, a walled town
@piece_set
def surface():
    cv = background((40, 90, 130), (20, 50, 80), 71)
    pcs = {}
    s = Layer(72); r = R(73)
    s.fill([(-20, -20), (1100, -20), (1100, 700), (-20, 700)], (150, 190, 220), smooth=False)        # sky
    s.fill([(-20, 700), (1100, 700), (1100, 1960), (-20, 1960)], (30, 80, 130), smooth=False)          # sea
    for k in range(60): x = r.uniform(-20, 1100); y = r.uniform(720, 1960); s.stroke([(x, y), (x + r.uniform(30, 80), y)], 3, (80, 140, 190), taper=False)
    s.fill([(600, 700), (1100, 640), (1100, 1100), (760, 1000)], (90, 110, 60))                         # the coast
    for k in range(9):                                                                                  # the walled town: towers, roofs
        x = 720 + k * 42; h = r.uniform(60, 140); s.fill([(x, 820 - h), (x + 34, 820 - h), (x + 34, 860), (x, 860)], (170, 150, 120), smooth=False); s.fill([(x - 4, 820 - h), (x + 17, 790 - h), (x + 38, 820 - h)], (140, 60, 40))
    s.stroke([(700, 880), (1100, 850)], 16, (150, 130, 100), taper=False)
    s.fill([(220, 1080), (420, 1080), (390, 1130), (250, 1130)], (90, 60, 40)); s.stroke([(320, 1080), (320, 900)], 6, (60, 40, 24), taper=False)   # the ship
    s.fill([(326, 910), (420, 990), (326, 1060)], (236, 230, 210)); s.fill([(314, 920), (240, 1000), (314, 1060)], (226, 220, 200))
    pcs['sea'] = (s, dict(cut=False))
    return cv, pcs


# ================================================================ n9, n10: the control room: a wall of monitors; Haru's face lit by them
MON = [(80 + c * 235, 300 + rw * 230) for rw in range(4) for c in range(4)]
MON_W, MON_H = 210, 180


@piece_set
def control():
    cv = background((12, 14, 18), (4, 4, 6), 81)
    pcs = {}
    w = Layer(82); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (16, 18, 22), smooth=False)
    for x, y in MON:
        w.fill([(x - 8, y - 8), (x + MON_W + 8, y - 8), (x + MON_W + 8, y + MON_H + 8), (x - 8, y + MON_H + 8)], (30, 32, 36), smooth=False)
        w.fill([(x, y), (x + MON_W, y), (x + MON_W, y + MON_H), (x, y + MON_H)], (6, 8, 10), smooth=False)
    w.fill([(-20, 1260), (1100, 1260), (1100, 1960), (-20, 1960)], (24, 26, 30), smooth=False)           # the desk
    for k in range(10): w.fill([(140 + k * 80, 1300), (200 + k * 80, 1300), (200 + k * 80, 1330), (140 + k * 80, 1330)], (40, 42, 48), smooth=False)
    pcs['wall'] = (w, dict(cut=False))
    return cv, pcs


@piece_set
def haru():
    cv = background((10, 12, 16), (2, 2, 4), 91)
    pcs = {}
    w = Layer(92); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (10, 12, 16), smooth=False); pcs['dark'] = (w, dict(cut=False))
    pcs['haru_wide'] = rig_img(**dict(x=540, y=760, scale=0.9, sh_r=-14, el_r=-6, sh_l=14, el_l=6, face='wide'))
    return cv, pcs


# ================================================================ thumbnail: his torso; the planet glowing where his stomach should be
@piece_set
def thumb():
    cv = background((8, 8, 10), (0, 0, 0), 101)
    pcs = {}
    w = Layer(102); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (8, 8, 12), smooth=False); pcs['dark'] = (w, dict(cut=False))
    m = Layer(103); man_art(m, MAN['x'], MAN['y'], smile=1.4); pcs['man'] = (m, dict(rim_rgb=(220, 210, 200)))
    a = Layer(104); arm(a, (300, 900), (330, 1500), 1); arm(a, (780, 900), (750, 1500), -1); pcs['arms'] = (a, dict(rim_rgb=(220, 210, 200)))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
