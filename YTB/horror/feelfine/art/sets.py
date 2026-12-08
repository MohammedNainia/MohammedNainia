"""Cut-out pieces for "I Feel Fine" (after SCP-008 "Zombie Plague", SCP Wiki, CC BY-SA 3.0), 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
Sets: file, corridor, lab, reyes, haru, door, rule, radio, palm.
Dr Reyes is new (glasses, white coat); Haru is the jointed puppet (rig/puppet.py). Timers and screens are drawn live in anim.py."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from paper import Layer, sprite, background, R, INK, SS
import puppet
from puppet import Haru, hand, card, limb, SKIN, GLOVE

ROOT = os.path.join(HERE, 'out', 'sprites')
FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'
SETS = {}
STEEL = (110, 114, 120); STEEL_D = (58, 60, 66); STEEL_L = (168, 172, 178)
WALL = (214, 216, 212); WALL_D = (150, 154, 152); HAZ_Y = (230, 180, 30); RED = (196, 26, 30)
SKIN_R = (226, 196, 172); SKIN_RD = (176, 140, 120); SICK = (160, 170, 146); SICK_D = (96, 104, 86)
COAT = (238, 238, 234); COAT_D = (186, 188, 186); HAIR_R = (60, 52, 48)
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


def rig_img(**pose):
    cv = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); Haru(**pose).render(cv)
    box = cv.getbbox(); return ('img', cv.crop(box), (box[0], box[1]))


def full(L, rgb): L.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], rgb, smooth=False)


def rect(L, x0, y0, x1, y1, rgb): L.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, smooth=False)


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


# ================================================================ Dr Reyes: thin glasses, a white coat; healthy or sick
def reyes_art(L, x, y, sick=0.0):
    sk = mix(SKIN_R, SICK, sick); skd = mix(SKIN_RD, SICK_D, sick)
    P = lambda u, v: (x + u, y + v)
    L.fill([P(-300, 280), P(-170, 200), P(-60, 180), P(60, 180), P(170, 200), P(300, 280), P(330, 900), P(-330, 900)], COAT)          # the coat
    L.fill([P(-60, 180), P(0, 330), P(60, 180)], (120, 130, 150))                                                                      # shirt
    L.fill([P(-14, 200), P(14, 200), P(22, 420), P(0, 450), P(-22, 420)], (90, 40, 46))                                              # tie
    for sx in (-1, 1): L.fill([P(sx * 60, 180), P(sx * 120, 200), P(sx * 40, 520), P(sx * 10, 340)], COAT_D)                          # lapels
    rect(L, x - 260, y + 360, x - 150, y + 460, (236, 234, 226)); rect(L, x - 260, y + 360, x - 150, y + 380, RED)                    # ID badge
    L.fill([P(-38, 100), P(38, 100), P(34, 200), P(-34, 200)], sk, smooth=False)                                                       # neck
    L.oval(x, y, 125, 160, sk); L.oval(x - 122, y + 10, 18, 32, skd); L.oval(x + 122, y + 10, 18, 32, skd)
    L.fill([P(-128, -40), P(-118, -120), P(-70, -160), P(-20, -150), P(-60, -100), P(-110, -60)], HAIR_R)                              # receding hair, sides
    L.fill([P(128, -40), P(118, -120), P(70, -160), P(20, -150), P(60, -100), P(110, -60)], HAIR_R)
    L.fill([P(-126, -10), P(-128, -60), P(-110, -60), P(-112, -10)], HAIR_R); L.fill([P(126, -10), P(128, -60), P(110, -60), P(112, -10)], HAIR_R)
    white = mix((250, 250, 246), (236, 200, 190), sick); iris = (70, 60, 50)
    for sx in (-1, 1):
        L.oval(x + sx * 48, y + 4, 20, 13, white); L.oval(x + sx * 48, y + 6, 8, 9, iris); L.dot(x + sx * 46, y + 2, 2.5, (255, 255, 255))
        if sick > 0.5:
            for q in range(3): L.stroke([(x + sx * (36 + q * 8), y - 4 + q * 5), (x + sx * (44 + q * 8), y + 8)], 1.4, (200, 60, 60))      # bloodshot
            L.shade(oval=(x + sx * 48, y + 26, 30, 14), k=(0.6, 0.6, 0.66), blur=8)                                                       # dark under the eyes
        L.stroke([P(sx * 20, -34), P(sx * 76, -40)], 5, HAIR_R)
        L.stroke([(x + sx * 18, y - 18), (x + sx * 78, y - 20), (x + sx * 80, y + 26), (x + sx * 20, y + 28), (x + sx * 18, y - 18)], 3, (40, 40, 44), smooth=False, taper=False)   # glasses
    L.stroke([P(-18, -4), P(18, -4)], 3, (40, 40, 44), taper=False); L.stroke([P(-120, -6), P(-80, -12)], 3, (40, 40, 44), taper=False); L.stroke([P(120, -6), P(80, -12)], 3, (40, 40, 44), taper=False)
    L.stroke([P(-4, 24), P(-12, 66), P(6, 72)], 3, skd)
    L.shade(oval=(x + 90, y + 40, 60, 120), k=(0.85, 0.84, 0.84), blur=30)


# ================================================================ n1: the file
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
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        p.fill([(x - 64, SCALE_Y - 34), (x + 64, SCALE_Y - 36), (x + 64, SCALE_Y + 34), (x - 64, SCALE_Y + 36)], mix(rgb, (226, 220, 204), 0.7), smooth=False)
        p.stroke([(x - 64, SCALE_Y - 34), (x + 64, SCALE_Y - 36), (x + 64, SCALE_Y + 34), (x - 64, SCALE_Y + 36), (x - 64, SCALE_Y - 34)], 3, mix(rgb, (0, 0, 0), 0.2), smooth=False, taper=False)
    p.fill([(690, 520), (930, 512), (936, 880), (696, 888)], (238, 234, 222), smooth=False)                          # the photo: a vial, a red cap
    p.fill([(706, 536), (920, 528), (924, 864), (710, 872)], (40, 46, 44), smooth=False)
    p.fill([(790, 600), (840, 598), (846, 820), (794, 822)], (190, 210, 200), smooth=False); p.fill([(784, 570), (848, 568), (848, 604), (786, 606)], RED, smooth=False)
    p.fill([(796, 720), (842, 718), (844, 816), (798, 818)], (150, 30, 34), smooth=False)
    biohazard(p, 820, 1000, 70, (200, 30, 34), (226, 220, 204))
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)

    def post(im, off):
        text_on(im, off, 440, 400, 'SCP-008', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 395, 490, 'ZOMBIE PLAGUE', FONT_B, 44, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 600, 'Item #: SCP-008', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 660, 'Object Class: Euclid', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 980, 'INFECTIOUS: 100%', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 1030, 'LETHAL: 100%', FONT_M, 30, (40, 36, 36), rot=1.6)
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FONT_I, 34, mix(rgb, (226, 220, 204), 0.45))
        text_on(im, off, 560, 1600, 'EVACUATION PLAN: NONE', FONT_B, 40, (180, 20, 24), rot=1.6)
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    on = Layer(23); x = SCALE_X[1]; rgb = SCALE_C[1][1]
    on.fill([(x - 64, SCALE_Y - 34), (x + 64, SCALE_Y - 36), (x + 64, SCALE_Y + 34), (x - 64, SCALE_Y + 36)], rgb, smooth=False)
    pcs['euclid_on'] = (on, dict(cut=False, wash=0, pool=0), lambda im, off: text_on(im, off, x, SCALE_Y, 'EUCLID', FONT_I, 34, (40, 20, 0)))
    ring = Layer(24)
    ring.stroke([(x + math.cos(a) * 118, SCALE_Y + math.sin(a) * 66) for a in np.linspace(-0.3, 6.6, 60)], 6, (200, 20, 24), taper=False)
    pcs['ring'] = (ring, dict(cut=False, wash=0, pool=0))
    return cv, pcs


# ================================================================ n1 end: the white corridor; a sealed steel door; no exit sign anywhere
VP = (540, 900)


def corridor_walls(L, door=True):
    full(L, WALL)
    L.fill([(-20, -20), (1100, -20), (760, 620), (320, 620)], (236, 238, 236), smooth=False)                           # ceiling
    L.fill([(-20, 1960), (1100, 1960), (760, 1180), (320, 1180)], (170, 174, 172), smooth=False)                       # floor
    L.fill([(-20, -20), (320, 620), (320, 1180), (-20, 1960)], WALL_D, smooth=False)                                    # left wall
    L.fill([(1100, -20), (760, 620), (760, 1180), (1100, 1960)], mix(WALL_D, WALL, 0.4), smooth=False)                 # right wall
    for k in range(4):                                                                                                  # ceiling lights
        t = k / 4; y = lerp_(-20, 620, t ** 0.7); hw = lerp_(300, 70, t ** 0.7)
        L.fill([(540 - hw, y + 20), (540 + hw, y + 20), (540 + hw * 0.9, y + 60 * (1 - t)), (540 - hw * 0.9, y + 60 * (1 - t))], (252, 252, 240), smooth=False)
    for sx, x0 in ((-1, 320), (1, 760)):                                                                                # hazard stripes along the floor
        L.fill([(x0, 1150), (x0, 1180), (540 + sx * 760, 1960), (540 + sx * 620, 1960)], HAZ_Y, smooth=False)
    if door:
        rect(L, 320, 620, 760, 1180, (200, 202, 198))
        rect(L, 370, 650, 710, 1180, STEEL); rect(L, 370, 650, 710, 670, STEEL_L)
        L.oval(540, 800, 52, 52, STEEL_D); L.oval(540, 800, 40, 40, (40, 60, 66))                                         # the round window
        hazard_band(L, 370, 1100, 710, 1140, 40)
        biohazard(L, 540, 980, 50, RED, STEEL)
        for yy in (700, 1060): L.oval(390, yy, 6, 6, STEEL_D); L.oval(690, yy, 6, 6, STEEL_D)


def lerp_(a, b, x): return a + (b - a) * x


@piece_set
def corridor():
    cv = background((200, 200, 196), (150, 150, 146), 31)
    pcs = {}
    w = Layer(32); corridor_walls(w); pcs['walls'] = (w, dict(cut=False))
    lamp = Layer(33); lamp.oval(540, 590, 40, 22, (120, 20, 20)); pcs['lamp'] = (lamp, dict(rim_rgb=(80, 20, 20)))     # the red lamp over the door
    return cv, pcs


# ================================================================ n2: the sample room: a glove box, red-capped vials, a glove that tears
BOX = (110, 700, 970, 1400)
TEAR = (560, 900)                         # where the glove splits (set from the fingertip in lab())


@piece_set
def lab():
    cv = background((40, 46, 50), (14, 16, 18), 41)
    pcs = {}
    w = Layer(42); full(w, (54, 62, 66))
    rect(w, 60, 600, 1020, 1500, STEEL); rect(w, 80, 620, 1000, 1480, STEEL_D)                                    # the cabinet
    rect(w, *BOX, (150, 170, 168))                                                                                 # inside, behind glass
    rect(w, 260, 1000, 820, 1040, (220, 222, 216))                                                                 # a rack
    for k in range(8):
        x = 300 + k * 66
        rect(w, x, 860, x + 30, 1010, (200, 220, 214)); rect(w, x, 838, x + 30, 866, RED); rect(w, x + 4, 940, x + 26, 1006, (150, 24, 30))
    hazard_band(w, 60, 1500, 1020, 1560, 50)
    for cx in (360, 720): w.oval(cx, 1380, 120, 120, (30, 30, 32)); w.oval(cx, 1380, 100, 100, (60, 60, 64))      # the glove ports
    rect(w, 0, 1560, 1100, 1960, (70, 76, 80))
    pcs['wall'] = (w, dict(cut=False), lambda im, off: text_on(im, off, 540, 660, 'SCP-008  /  CLASS V BIOHAZARD', FONT_B, 34, (240, 200, 40)))
    gl = Layer(43)                                                                                                  # glass: a pale sheen
    for k in range(3): gl.stroke([(160 + k * 70, 720), (110 + k * 70, 1380)], 14, (230, 240, 240), taper=False)
    pcs['glass'] = (gl, dict(cut=False, wash=0, pool=0))
    for nm, tear in (('glove', 0), ('glove_torn', 1)):                                                             # his glove reaching in from the right port
        g = Layer(44 + tear)
        limb(g, (720, 1380), (620, 1080), 96, 56, (40, 44, 48))                                                    # the long black rubber sleeve
        tips = hand(g, (620, 1080), 160, 'reach', 2.6, (40, 44, 48), side=-1, glove=True, nails=False)
        global TEAR
        if tips: TEAR = (int(tips[1][0] * 0.7 + 620 * 0.3), int(tips[1][1] * 0.7 + 1080 * 0.3)); json.dump(TEAR, open(os.path.join(HERE, 'tear.json'), 'w'))
        if tear:                                                                                                    # a split up the index finger: his skin, a bead of blood
            tx, ty = TEAR
            g.fill([(tx - 10, ty - 44), (tx + 18, ty - 30), (tx + 22, ty + 30), (tx + 4, ty + 56), (tx - 16, ty + 20)], SKIN_R)
            g.stroke([(tx - 10, ty - 44), (tx - 22, ty - 10), (tx - 16, ty + 20), (tx + 4, ty + 56)], 4, (14, 14, 16))
            g.stroke([(tx + 18, ty - 30), (tx + 30, ty), (tx + 22, ty + 30)], 4, (14, 14, 16))
            g.stroke([(tx + 2, ty - 20), (tx + 6, ty + 20)], 4, (190, 20, 24)); g.oval(tx + 8, ty + 30, 9, 12, (200, 16, 22))
        pcs[nm] = (g, dict(rim_rgb=(30, 30, 30)))
    lh = Layer(46); limb(lh, (360, 1380), (420, 1110), 96, 56, (40, 44, 48)); hand(lh, (420, 1110), 200, 'grip', 2.6, (40, 44, 48), side=1, glove=True, nails=False)
    pcs['glove_l'] = (lh, dict(rim_rgb=(30, 30, 30)))
    return cv, pcs


# ================================================================ r3, n4: Reyes close; healthy (smiling too hard) and sick
@piece_set
def reyes():
    cv = background((70, 80, 84), (26, 30, 32), 51)
    pcs = {}
    w = Layer(52); full(w, (88, 98, 102)); rect(w, 0, 1500, 1100, 1960, (60, 66, 70))
    for k in range(6): w.stroke([(0, 300 + k * 200), (1100, 300 + k * 200)], 2, (78, 88, 92), taper=False)
    pcs['wall'] = (w, dict(cut=False))
    for nm, s in (('ok', 0.0), ('sick', 1.0)):
        L = Layer(53 + int(s)); reyes_art(L, 540, 760, s)
        if s:                                                                                                       # sweat
            for q, (u, v) in enumerate(((-80, -90), (60, -110), (100, 60), (-100, 70), (10, -130))):
                L.fill([(540 + u, 760 + v - 10), (540 + u + 7, 760 + v + 6), (540 + u, 760 + v + 12), (540 + u - 7, 760 + v + 6)], (230, 240, 240))
        pcs[nm] = (L, dict(rim_rgb=(210, 210, 206)))
    sm = Layer(55); sm.stroke([(470, 862), (540, 892), (610, 858)], 6, (150, 70, 70)); sm.stroke([(480, 866), (540, 882), (600, 862)], 10, (246, 244, 236))   # a smile too wide
    pcs['smile'] = (sm, dict(cut=False, wash=0, pool=0))
    mo = Layer(56); mo.stroke([(480, 880), (540, 872), (600, 884)], 5, (120, 60, 60)); pcs['frown'] = (mo, dict(cut=False, wash=0, pool=0))
    th = Layer(57)                                                                                                  # a thermometer: 40.6
    rect(th, 700, 1240, 1000, 1360, (236, 236, 230)); rect(th, 716, 1256, 900, 1344, (170, 200, 170))
    pcs['thermo'] = (th, dict(rim_rgb=(200, 200, 196)), lambda im, off: text_on(im, off, 808, 1300, '40.6', FONT_M, 64, (30, 30, 30)))
    return cv, pcs


# ================================================================ Haru: her face behind the glass; her walking away; backing from her door
@piece_set
def haru():
    cv = background((40, 44, 48), (10, 12, 14), 61)
    pcs = {}
    w = Layer(62); full(w, (30, 34, 38)); pcs['dark'] = (w, dict(cut=False))
    pcs['face_wide'] = rig_img(x=540, y=1260, scale=2.0, face='wide', sh_r=-8, sh_l=8)
    pcs['face_shut'] = rig_img(x=540, y=1260, scale=2.0, face='shut', sh_r=-8, sh_l=8, head=-6)
    pcs['back_off'] = rig_img(x=540, y=640, scale=0.95, face='wide', sh_r=-38, el_r=-60, sh_l=38, el_l=60, hand_r='open', hand_l='open', glove_r=False, glove_l=False)
    pcs['walk'] = rig_img(x=540, y=700, scale=0.8, face='shut', head=-8, sh_r=-6, el_r=-4, sh_l=6, el_l=4, hip_r=-6, kn_r=8, hip_l=5)
    return cv, pcs


# ================================================================ n5, n8, r9: a door seen from the corridor (his) and from inside (hers)
@piece_set
def door():
    cv = background((150, 150, 146), (60, 60, 58), 71)
    pcs = {}
    w = Layer(72); full(w, WALL_D); rect(w, 0, 1640, 1100, 1960, (110, 112, 110))
    rect(w, 180, 260, 900, 1660, (190, 192, 188))
    rect(w, 230, 300, 850, 1640, STEEL); rect(w, 230, 300, 850, 330, STEEL_L)
    rect(w, 230, 1636, 850, 1660, (8, 8, 8))                                                                     # the gap under the door
    w.oval(540, 640, 130, 130, STEEL_D); w.oval(540, 640, 106, 106, (24, 30, 34))                                  # the round window
    rect(w, 760, 960, 820, 1110, STEEL_D); rect(w, 700, 1010, 800, 1040, STEEL_L)                                  # the handle
    hazard_band(w, 230, 1520, 850, 1570, 44)
    pcs['wall'] = (w, dict(cut=False), lambda im, off: text_on(im, off, 540, 1300, 'QTR  B-12', FONT_B, 52, (40, 42, 46)))
    gl = Layer(73); gl.oval(540, 640, 106, 106, (40, 60, 66)); gl.stroke([(470, 560), (520, 520)], 10, (120, 150, 156))
    pcs['glass'] = (gl, dict(cut=False, wash=0, pool=0))
    sh = Layer(74); rect(sh, 0, 1636, 220, 1660, (0, 0, 0)); pcs['shadow'] = (sh, dict(cut=False, wash=0, pool=0))   # feet passing in the gap
    f = Layer(75)                                                                                                  # grey fingertips on the window, a smear
    for k in range(4):
        x = 476 + k * 40; y = 600 + abs(k - 1.5) * 16
        f.capsule((x, y), (x + 4, y + 110), 17, 19, SICK); f.oval(x, y - 6, 12, 9, (150, 150, 130))
    f.fill([(462, 700), (642, 700), (630, 760), (470, 764)], SICK_D)
    pcs['fingers'] = (f, dict(rim_rgb=(100, 104, 90)))
    sm = Layer(76); sm.stroke([(470, 720), (500, 760), (560, 770), (620, 740)], 22, (120, 40, 40)); pcs['smear'] = (sm, dict(cut=False, wash=0, pool=0))
    return cv, pcs


# ================================================================ n6, n7: the rule on the wall and the vents; the radio room, a cut line
@piece_set
def rule():
    cv = background((60, 56, 54), (20, 18, 18), 81)
    pcs = {}
    w = Layer(82); full(w, (120, 118, 114))
    rect(w, 140, 240, 940, 760, (236, 232, 222)); rect(w, 140, 240, 940, 320, RED)
    for k in range(3):                                                                                             # the incinerator vents
        y = 1000 + k * 240; rect(w, 160, y, 920, y + 180, STEEL_D)
        for q in range(9): rect(w, 190, y + 18 + q * 18, 890, y + 26 + q * 18, (20, 18, 18))
    rect(w, 300, 820, 780, 940, (20, 20, 22))                                                                      # the SILENCE TIMER box
    def post(im, off):
        text_on(im, off, 540, 280, 'SITE PROTOCOL 008-G2', FONT_B, 44, (250, 246, 240))
        for k, s in enumerate(('BREACH  >  INCINERATION', 'POWER FAILURE  >  INCINERATION', 'NO CONTACT FOR 8 HOURS', '>  INCINERATION', 'NO EVACUATION.')):
            text_on(im, off, 540, 390 + k * 76, s, FONT_B if k == 4 else FONT_M, 40 if k == 4 else 34, (180, 20, 24) if k == 4 else (30, 28, 28))
        text_on(im, off, 540, 800, 'SILENCE TIMER', FONT_M, 28, (230, 230, 230))
    pcs['wall'] = (w, dict(cut=False), post)
    return cv, pcs


@piece_set
def radio():
    cv = background((40, 44, 40), (12, 14, 12), 91)
    pcs = {}
    w = Layer(92); full(w, (50, 56, 52))
    rect(w, 100, 500, 980, 1300, (70, 76, 70)); rect(w, 140, 540, 940, 900, (30, 34, 30))                         # the console, its screen
    for k in range(10): w.oval(190 + k * 80, 1000, 26, 26, (30, 30, 30)); w.oval(190 + k * 80, 1000, 10, 10, (200, 200, 190))
    for k in range(4): rect(w, 180 + k * 200, 1120, 300 + k * 200, 1200, (200, 60 + k * 30, 40))
    rect(w, 0, 1300, 1100, 1960, (40, 40, 38))
    pcs['wall'] = (w, dict(cut=False), lambda im, off: text_on(im, off, 540, 470, 'SITE LINK  /  OUTSIDE', FONT_B, 40, (220, 220, 200)))
    c = Layer(93)                                                                                                  # the cable from the console, cut
    c.stroke([(860, 1300), (900, 1420), (880, 1560)], 26, (20, 20, 20)); c.fill([(866, 1550), (896, 1560), (890, 1590), (862, 1584)], (190, 120, 60))
    for q in range(5): c.stroke([(876 + q * 4, 1584), (870 + q * 6, 1612 + q * 3)], 3, (210, 140, 60))
    pcs['cable'] = (c, dict(rim_rgb=(40, 40, 40)))
    c2 = Layer(94); c2.stroke([(880, 1960), (860, 1800), (870, 1700)], 26, (20, 20, 20)); c2.fill([(856, 1700), (886, 1696), (884, 1670), (858, 1674)], (190, 120, 60))
    pcs['cable2'] = (c2, dict(rim_rgb=(40, 40, 40)))
    return cv, pcs


# ================================================================ n10: her bare hand, palm up; a thin scratch she doesn't remember
@piece_set
def palm():
    cv = background((40, 30, 30), (10, 8, 8), 101)
    pcs = {}
    w = Layer(102); full(w, (34, 26, 26)); pcs['dark'] = (w, dict(cut=False))
    sl = Layer(103); limb(sl, (560, 2100), (560, 1480), 230, 180, puppet.COVER)                                     # her coverall sleeve
    hand(sl, (560, 1480), 180, 'open', 8.0, SKIN, side=1, glove=False, view='palm')
    pcs['hand'] = (sl, dict(rim_rgb=(200, 170, 150)))
    sc = Layer(104); sc.stroke([(470, 1170), (540, 1120), (600, 1060)], 7, (180, 30, 34)); sc.stroke([(474, 1176), (540, 1130), (604, 1068)], 3, (230, 120, 110))
    pcs['scratch'] = (sc, dict(cut=False, wash=0, pool=0))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
