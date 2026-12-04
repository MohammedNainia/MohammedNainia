"""Cut-out pieces for "One Bubble" (after SCP-006 "Fountain of Youth", SCP Wiki, CC BY-SA 3.0), 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The spring is the star: a small pool in a ring of wet black rock, impossibly clear water glowing blue-green from below, grass and
moss too green round it, tiny white flowers. Our own drawing (the article's photo is not reused). Haru is the jointed puppet from
../../rig, here in a white Class VI suit (black gloves, a hood with a round visor) or with the hood off in the burn room.
Sets: file, spring, plant, brief, pool, glove, visor, burn, hand, o5, thumb."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from paper import Layer, sprite, background, R, INK, SS
import puppet
from puppet import Haru, hand, card, limb, SKIN

ROOT = os.path.join(HERE, 'out', 'sprites')
FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'
SETS = {}
ROCK = (26, 28, 30); ROCK_L = (60, 64, 66); MOSS = (40, 110, 50); MOSS_L = (90, 170, 70); WATER = (40, 120, 120); WATER_L = (120, 220, 210)
STEEL = (96, 100, 106); STEEL_D = (52, 54, 60); STEEL_L = (150, 154, 160); HAZ = (200, 164, 40)
SUIT = ((226, 228, 224), (172, 176, 176), (246, 246, 244)); RUBBER = ((30, 30, 34), (12, 12, 14))
GREY = puppet.COVER, puppet.COVER_D, puppet.COVER_L; ORANGE = puppet.GLOVE, puppet.GLOVE_D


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
def lerp_(a, b, x): return a + (b - a) * x


def stamp_img(text, rgb, size=150, w=1300, h=380, rot=8, seed=5):
    st = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
    dd.rounded_rectangle((20, 20, w - 20, h - 20), 30, outline=rgb + (235,), width=20)
    dd.text((w // 2, h // 2), text, font=ImageFont.truetype(FONT_I, size), fill=rgb + (235,), anchor='mm')
    a = np.asarray(st).copy(); m = R(seed).random(a.shape[:2]) < 0.14; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    return Image.fromarray(a).rotate(rot, Image.BICUBIC, expand=True)


def suit(on=True):
    """dress the puppet: the white Class VI suit and black rubber gloves, or back to her grey coverall"""
    (puppet.COVER, puppet.COVER_D, puppet.COVER_L), (puppet.GLOVE, puppet.GLOVE_D) = (SUIT, RUBBER) if on else (GREY, ORANGE)


def head_box(pose):
    """the centre and size of her face for the hood: (cx, cy, k)"""
    k = pose.get('scale', 1.0); hk = 0.98 * k; top = pose['y'] - 372 * hk
    return pose['x'], top + 200 * hk, k


def hood(cv, pose, visor=True, tint=(150, 210, 220, 70)):
    """the suit's hood on the 2x canvas: a white shell round her face, a round visor over it, tape, a hose"""
    cx, cy, k = head_box(pose); S = SS
    w, h = int(520 * k * S), int(640 * k * S)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = w / 2, h * 0.44
    d.ellipse((ox - 230 * k * S, oy - 270 * k * S, ox + 230 * k * S, oy + 300 * k * S), fill=SUIT[0] + (255,), outline=(120, 124, 126, 255), width=int(5 * k * S))
    d.rectangle((ox - 170 * k * S, oy + 150 * k * S, ox + 170 * k * S, h), fill=SUIT[0] + (255,))     # down into the collar
    for q in range(5): d.arc((ox - (200 - q * 4) * k * S, oy - (240 - q * 4) * k * S, ox + (200 - q * 4) * k * S, oy + (270 - q * 4) * k * S), 200, 250, fill=SUIT[1] + (255,), width=int(3 * k * S))
    hole = Image.new('L', (w, h), 0); ImageDraw.Draw(hole).ellipse((ox - 135 * k * S, oy - 170 * k * S, ox + 135 * k * S, oy + 150 * k * S), fill=255)
    a = np.asarray(im).copy(); a[..., 3][np.asarray(hole) > 0] = 0; im = Image.fromarray(a); d = ImageDraw.Draw(im)
    if visor:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse((ox - 135 * k * S, oy - 170 * k * S, ox + 135 * k * S, oy + 150 * k * S), fill=tint)
        gd.arc((ox - 110 * k * S, oy - 145 * k * S, ox + 90 * k * S, oy + 110 * k * S), 200, 250, fill=(255, 255, 255, 170), width=int(10 * k * S))
        gd.arc((ox - 100 * k * S, oy - 135 * k * S, ox + 80 * k * S, oy + 100 * k * S), 262, 272, fill=(255, 255, 255, 140), width=int(7 * k * S))
        im.alpha_composite(g)
    d.ellipse((ox - 140 * k * S, oy - 175 * k * S, ox + 140 * k * S, oy + 155 * k * S), outline=(70, 74, 78, 255), width=int(9 * k * S))   # the visor ring
    d.rectangle((ox - 200 * k * S, oy + 230 * k * S, ox + 200 * k * S, oy + 262 * k * S), fill=HAZ + (255,))                                # hazard tape at the neck
    for q in range(-5, 6): d.line((ox + q * 40 * k * S, oy + 230 * k * S, ox + q * 40 * k * S + 26 * k * S, oy + 262 * k * S), fill=(20, 20, 20, 255), width=int(7 * k * S))
    cv.alpha_composite(im, (int(cx * S - ox), int(cy * S - oy)))


def rig_img(lay_fn=None, suited=False, helmet=False, **pose):
    """Haru, rendered card by card onto a transparent 2x sheet: ('img', image, offset)"""
    suit(suited); cv = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); Haru(**pose).render(cv); suit(False)
    if helmet: hood(cv, pose, visor=helmet != 'open')
    if lay_fn: lay_fn(cv)
    box = cv.getbbox(); return ('img', cv.crop(box), (box[0], box[1]))


def bubble_img(r=26):
    """one air bubble: a clear sphere with a bright rim and a highlight, at 2x"""
    S = SS; n = int(r * S * 2 + 8); im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2; rr = r * S
    d.ellipse((c - rr, c - rr, c + rr, c + rr), fill=(200, 250, 250, 70), outline=(235, 255, 255, 230), width=max(2, int(r * S * 0.12)))
    d.ellipse((c - rr * 0.55, c - rr * 0.6, c - rr * 0.1, c - rr * 0.2), fill=(255, 255, 255, 235))
    d.arc((c - rr * 0.8, c - rr * 0.8, c + rr * 0.8, c + rr * 0.8), 20, 80, fill=(255, 255, 255, 150), width=max(1, int(r * S * 0.08)))
    return im


def spring_art(L, cx, cy, s, r):
    """the spring: a ring of wet black rock round clear water, grass and moss crowding it, a trickle from a crack"""
    P = lambda u, v: (cx + u * s, cy + v * s)
    L.fill([P(-470, -60), P(-300, -200), P(0, -240), P(300, -200), P(470, -60), P(420, 150), P(0, 230), P(-420, 150)], ROCK)          # the rock bowl
    for k in range(26):
        a = k / 26 * 6.283; L.oval(*P(math.cos(a) * 400, math.sin(a) * 175), r.uniform(40, 70) * s, r.uniform(28, 46) * s, mix(ROCK, ROCK_L, r.uniform(0, 0.6)))
        L.stroke([P(math.cos(a) * 400 - 20, math.sin(a) * 175 - 18), P(math.cos(a) * 400 + 16, math.sin(a) * 175 - 26)], 3 * s, (150, 170, 170))   # wet shine
    L.oval(*P(0, 0), 330 * s, 128 * s, (20, 70, 76)); L.oval(*P(0, 10), 300 * s, 110 * s, WATER)                                         # the water
    L.oval(*P(0, 26), 170 * s, 56 * s, (90, 190, 180)); L.oval(*P(0, 30), 80 * s, 26 * s, (170, 240, 225))                              # glowing from below
    for k in range(5): L.stroke([P(-240 + k * 90, -40 + k * 14), P(-170 + k * 90, -44 + k * 14)], 3 * s, WATER_L)                      # light on the surface
    L.fill([P(120, -330), P(160, -330), P(150, -150), P(120, -150)], ROCK)                                                           # the rock above, its crack
    L.stroke([P(140, -300), P(134, -230), P(146, -160)], 4 * s, (10, 10, 12)); L.stroke([P(142, -160), P(138, -60)], 5 * s, (170, 235, 230))   # a thin trickle
    for k in range(260):                                                                                                       # grass and moss, too green
        a = r.uniform(0, 6.283); rad = r.uniform(440, 640); x, y = math.cos(a) * rad, math.sin(a) * rad * 0.42 + 30
        L.stroke([P(x, y), P(x + r.uniform(-20, 20), y - r.uniform(30, 90))], r.uniform(3, 6) * s, mix(MOSS, MOSS_L, r.uniform(0, 1)))
    for k in range(40): a = r.uniform(0, 6.283); rad = r.uniform(430, 600); L.dot(*P(math.cos(a) * rad, math.sin(a) * rad * 0.42 + 10), 5 * s, (240, 240, 230))   # tiny white flowers


def leaf_art(L, cx, cy, s, rgb, vein):
    P = lambda u, v: (cx + u * s, cy + v * s)
    L.fill([P(-60, 0), P(-30, -24), P(20, -26), P(64, 0), P(20, 26), P(-30, 22)], rgb)
    L.stroke([P(-70, 2), P(60, 0)], 3 * s, vein, taper=False)
    for q in range(4): L.stroke([P(-30 + q * 22, 0), P(-14 + q * 22, -18)], 1.8 * s, vein); L.stroke([P(-30 + q * 22, 0), P(-14 + q * 22, 16)], 1.8 * s, vein)


# ================================================================ n1: the file
@piece_set
def file():
    cv = background((24, 20, 18), (12, 10, 10), 21)
    pcs = {}
    p = Layer(22)
    p.fill([(150, 300), (950, 270), (980, 1660), (170, 1700)], (226, 220, 204), smooth=False)
    for i in range(16):
        y = 980 + i * 42
        if i % 5 != 4: p.stroke([(220, y + i * 0.6), (220 + R(23 + i).uniform(380, 640), y + i * 0.6 - 6)], 14 if i % 3 == 1 else 5, (30, 28, 30) if i % 3 == 1 else (120, 116, 110), taper=False)
    p.stroke([(180, 340), (930, 316)], 2, (180, 60, 60), taper=False)
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)

    def post(im, off):
        text_on(im, off, 440, 400, 'SCP-006', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 420, 490, 'FOUNTAIN OF YOUTH', FONT_B, 40, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 600, 'Item #: SCP-006', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 650, 'Object Class: Safe', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 380, 700, 'Location: Astrakhan', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 770, 940, 'ONE DROP?', FONT_H, 46, (180, 20, 24), rot=6)               # scrawled in red pen
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post)
    ph = Layer(24)                                                                              # the photo: the spring
    ph.fill([(620, 520), (930, 508), (940, 880), (630, 892)], (240, 236, 226), smooth=False)
    ph.fill([(640, 536), (920, 526), (926, 840), (646, 850)], (16, 30, 22), smooth=False)
    spring_art(ph, 783, 720, 0.26, R(25))
    ph.stroke([(690, 500), (690, 570)], 6, (150, 150, 160), taper=False)                        # the paperclip
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = stamp_img('CONTACT = INCINERATION', (196, 26, 30), size=112, w=1560, seed=25)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1260 * SS - st.height // 2))
    return cv, pcs


# ================================================================ n1, n5, the end: the spring, alive; Haru waist-deep with the sample
SPRING_C = (540, 1240)


def dive_pose(): return dict(x=540, y=1010, scale=0.42, sh_r=26, el_r=40, hand_r='grip', sh_l=-26, el_l=-40, hand_l='grip', face='wide')


@piece_set
def spring():
    cv = background((10, 22, 16), (4, 8, 6), 31)
    pcs = {}
    b = Layer(32); r = R(33)
    b.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (12, 26, 18), smooth=False)
    for k in range(60):                                                                         # the jungle hall behind: leaves in the dark
        x, y = r.uniform(-20, 1100), r.uniform(0, 900); leaf_art(b, x, y, r.uniform(1.2, 2.6), mix((14, 40, 24), (30, 70, 40), r.uniform(0, 1)), (10, 26, 16))
    b.vgrad(0, 1960, (0.7, 0.7, 0.7), (1.0, 1.0, 1.0))
    spring_art(b, *SPRING_C, 1.0, R(34))
    pcs['ground'] = (b, dict(cut=False))
    rings = Layer(35)
    for k in range(3): rings.stroke([(SPRING_C[0] + math.cos(a) * (120 + k * 70), SPRING_C[1] + 10 + math.sin(a) * (40 + k * 24)) for a in np.linspace(0, 6.283, 40)], 2.4, WATER_L)
    pcs['rings'] = (rings, dict(cut=False, wash=0, pool=0))
    l = Layer(36); leaf_art(l, 700, 1236, 1.0, (120, 80, 40), (70, 44, 20)); pcs['leaf_dead'] = (l, dict(rim_rgb=(150, 110, 60)))
    l = Layer(37); leaf_art(l, 700, 1236, 1.0, (70, 170, 60), (30, 100, 30)); pcs['leaf_green'] = (l, dict(rim_rgb=(150, 220, 120)))
    pose = dive_pose(); J = Haru(**pose).joints()

    def can(cv2, J=J):                                                                          # the steel sample container in both hands
        L = Layer(38); (x0, y0), (x1, y1) = J['wr_r'], J['wr_l']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 26
        L.fill([(cx - 46, cy - 70), (cx + 46, cy - 70), (cx + 46, cy + 70), (cx - 46, cy + 70)], STEEL_L, smooth=False)
        for q in range(4): L.fill([(cx - 50, cy - 60 + q * 38), (cx + 50, cy - 60 + q * 38), (cx + 50, cy - 50 + q * 38), (cx - 50, cy - 50 + q * 38)], STEEL_D, smooth=False)
        L.fill([(cx + 14, cy - 20), (cx + 40, cy - 20), (cx + 40, cy + 10), (cx + 14, cy + 10)], (190, 30, 30), smooth=False)
        im, off = sprite(L, rim_rgb=(200, 200, 206)); cv2.alpha_composite(im, tuple(int(v) for v in off))
    pcs['haru'] = rig_img(can, suited=True, helmet=True, **pose)
    wf = Layer(39)                                                                              # the near half of the spring, in front of her waist
    wf.fill([(-20, 1250), (1100, 1250), (1100, 1960), (-20, 1960)], (12, 26, 18), smooth=False); spring_art(wf, *SPRING_C, 1.0, R(34))
    im, off = sprite(wf, cut=False, wash=0, pool=0); a = np.asarray(im).copy(); yy = np.arange(a.shape[0])[:, None] + off[1]
    a[..., 3] = np.where(yy < (SPRING_C[1] + 8) * SS, 0, a[..., 3]).astype(np.uint8)
    pcs['water_front'] = ('img', Image.fromarray(a), off)
    pcs['bubble'] = ('img', bubble_img(14), (int((SPRING_C[0] - 20) * SS), int(1230 * SS)))
    return cv, pcs


# ================================================================ n2: the fake chemical plant at dusk
@piece_set
def plant():
    cv = background((60, 40, 50), (20, 14, 20), 41)
    pcs = {}
    s = Layer(42)
    s.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (70, 46, 58), smooth=False)
    s.vgrad(0, 1100, (0.55, 0.55, 0.75), (1.6, 1.1, 0.8))                                       # dusk: violet down to a sick orange
    s.fill([(-20, 1100), (1100, 1080), (1100, 1960), (-20, 1960)], (30, 28, 30), smooth=False)    # the ground
    for x0, w, h in ((0, 260, 380), (230, 360, 520), (560, 280, 300), (820, 280, 440)):         # sheds and halls
        s.fill([(x0, 1100 - h), (x0 + w, 1100 - h), (x0 + w, 1110), (x0, 1110)], (34, 34, 38), smooth=False)
        for q in range(int(w / 70)): s.fill([(x0 + 20 + q * 70, 1100 - h + 60), (x0 + 50 + q * 70, 1100 - h + 60), (x0 + 50 + q * 70, 1100 - h + 100), (x0 + 20 + q * 70, 1100 - h + 100)], (16, 16, 18), smooth=False)
    s.fill([(660, 1100), (700, 220), (760, 220), (790, 1100)], (40, 38, 40), smooth=False)                    # the rusted chimney
    for q in range(4): s.fill([(690 + q * 2, 300 + q * 160), (770 - q * 2, 300 + q * 160), (772 - q * 2, 320 + q * 160), (688 + q * 2, 320 + q * 160)], (110, 50, 30), smooth=False)
    s.stroke([(0, 760), (300, 740), (600, 800), (1100, 760)], 16, (44, 44, 48), taper=False)    # pipes
    s.stroke([(0, 860), (1100, 880)], 10, (44, 44, 48), taper=False)
    s.fill([(250, 640), (560, 640), (560, 720), (250, 720)], (190, 180, 160), smooth=False)      # the sign
    for x0 in range(-20, 1100, 50):                                                            # the fence in front
        s.stroke([(x0, 1300), (x0 + 100, 1700)], 1.6, (70, 72, 76), taper=False); s.stroke([(x0 + 100, 1300), (x0, 1700)], 1.6, (70, 72, 76), taper=False)
    for x0 in range(-20, 1100, 160): s.stroke([(x0, 1260), (x0, 1720)], 8, (50, 52, 56), taper=False)
    for x0 in (160, 920): s.stroke([(x0, 1110), (x0, 560)], 10, (40, 42, 46), taper=False); s.fill([(x0 - 40, 540), (x0 + 40, 540), (x0 + 30, 580), (x0 - 30, 580)], (200, 200, 180), smooth=False)
    pcs['yard'] = (s, dict(cut=False), lambda im, off: text_on(im, off, 405, 680, 'ХИМЗАВОД №4', FONT_B, 40, (40, 30, 30)))
    return cv, pcs


# ================================================================ n3: the briefing on a clipboard; under it, a tab: 006-A, O5 only
@piece_set
def brief():
    cv = background((44, 34, 28), (20, 16, 14), 51)
    pcs = {}
    d = Layer(52); d.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (64, 44, 32), smooth=False)
    for k in range(20): d.stroke([(-20, k * 100 + 30), (1100, k * 100 + 10)], 2, (54, 36, 26))
    pcs['desk'] = (d, dict(cut=False))
    t = Layer(53)                                                                               # the hidden page under it
    t.fill([(560, 1500), (900, 1490), (910, 1620), (570, 1630)], (120, 28, 40), smooth=False)
    pcs['tab'] = (t, dict(rim_rgb=(200, 120, 120)), lambda im, off: text_on(im, off, 735, 1570, '006-A: O5 ONLY', FONT_B, 34, (240, 230, 220), rot=1.5))
    c = Layer(54)
    c.fill([(170, 260), (910, 250), (920, 1560), (180, 1570)], (120, 84, 50), smooth=False)      # the board
    c.fill([(210, 330), (870, 320), (880, 1520), (220, 1530)], (232, 228, 214), smooth=False)    # the page
    c.fill([(430, 230), (650, 228), (650, 330), (430, 332)], STEEL_L, smooth=False)               # the clip
    for i in range(10):
        y = 900 + i * 52
        if i % 4 != 3: c.stroke([(270, y), (270 + R(55 + i).uniform(340, 560), y - 4)], 5, (110, 106, 100), taper=False)

    def post(im, off):
        text_on(im, off, 545, 440, 'BRIEFING 006-B', FONT_B, 58, (24, 22, 24), rot=0.6)
        text_on(im, off, 545, 560, 'EXTREME TOXICITY', FONT_I, 76, (180, 24, 28), rot=0.6)
        text_on(im, off, 545, 680, 'ONE DROP IS LETHAL', FONT_B, 44, (24, 22, 24), rot=0.6)
        text_on(im, off, 545, 780, 'ON CONTACT: PROCEDURE 006-Xi-12', FONT_M, 30, (40, 36, 36), rot=0.6)
    pcs['board'] = (c, dict(rim_rgb=(200, 170, 130)), post)
    return cv, pcs


# ================================================================ n4: the test pool: Haru in her suit, hanging underwater, perfectly still
def float_pose(): return dict(x=540, y=640, scale=0.5, sh_r=-40, el_r=-20, hand_r='open', sh_l=40, el_l=20, hand_l='open', hip_r=-8, kn_r=10, hip_l=8, kn_l=-10, face='shut')


def tiles(L, y0, y1, rgb, gap=90):
    L.fill([(-20, y0), (1100, y0), (1100, y1), (-20, y1)], rgb, smooth=False)
    for x in range(0, 1100, gap): L.stroke([(x, y0), (x, y1)], 2, mix(rgb, (0, 0, 0), 0.3), taper=False)
    for y in range(int(y0), int(y1), gap): L.stroke([(-20, y), (1100, y)], 2, mix(rgb, (0, 0, 0), 0.3), taper=False)


@piece_set
def pool():
    cv = background((20, 60, 60), (6, 20, 22), 61)
    pcs = {}
    w = Layer(62); tiles(w, -20, 1960, (60, 150, 150))
    w.fill([(-20, 1700), (1100, 1700), (1100, 1960), (-20, 1960)], (40, 110, 110), smooth=False)
    for k in range(4): w.stroke([(-20, 1760 + k * 50), (1100, 1760 + k * 50)], 3, (30, 90, 90), taper=False)
    w.stroke([(540, 1700), (540, 1960)], 30, (20, 40, 60), taper=False)                          # a lane line on the floor
    w.vgrad(0, 1960, (1.2, 1.2, 1.2), (0.6, 0.6, 0.6))
    for k in range(6): w.light([(100 + k * 170, -20), (160 + k * 170, -20), (260 + k * 150, 1960), (190 + k * 150, 1960)], k=(1.12, 1.18, 1.16), blur=40)   # light shafts
    pcs['tank'] = (w, dict(cut=False))
    pcs['haru'] = rig_img(suited=True, helmet=True, **float_pose())
    return cv, pcs


# ================================================================ n6: ECU: her glove under the water; one bubble slides out of a seam
GLOVE_SEAM = (610, 980)


@piece_set
def glove():
    cv = background((20, 70, 70), (6, 24, 24), 71)
    pcs = {}
    w = Layer(72); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (26, 86, 86), smooth=False)
    r = R(73)
    for k in range(120): w.dot(r.uniform(-20, 1100), r.uniform(-20, 1960), r.uniform(1, 3), (60, 140, 136))   # silt
    w.vgrad(0, 1960, (1.25, 1.25, 1.2), (0.55, 0.55, 0.6))
    pcs['water'] = (w, dict(cut=False))
    h = Layer(74)
    limb(h, (180, 1960), (520, 1160), 190, 160, SUIT[0])                                         # the suit's sleeve
    h.stroke([(270, 1900), (560, 1200)], 3, SUIT[1]); h.fill([(430, 1260), (640, 1150), (660, 1200), (450, 1310)], HAZ)   # tape
    suit(True); hand(h, (560, 1110), 160, 'relaxed', 4.6, RUBBER[0], side=1, glove=True); suit(False)
    h.stroke([(520, 1110), (600, 1000), (640, 900)], 3, (70, 70, 76))                            # the glove's seam, split
    pcs['hand'] = (h, dict(rim_rgb=(120, 160, 160)))
    pcs['bubble'] = ('img', bubble_img(24), (int((GLOVE_SEAM[0] - 26) * SS), int((GLOVE_SEAM[1] - 26) * SS)))
    return cv, pcs


# ================================================================ n6: HOLD on her visor, underwater
@piece_set
def visor():
    cv = background((20, 70, 70), (6, 24, 24), 81)
    pcs = {}
    w = Layer(82); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (26, 86, 86), smooth=False)
    w.vgrad(0, 1960, (1.25, 1.25, 1.2), (0.55, 0.55, 0.6))
    pcs['water'] = (w, dict(cut=False))
    for f in ('shut', 'wide'):
        pcs['haru_' + f] = rig_img(suited=True, helmet=True, **dict(x=540, y=980, scale=1.15, sh_r=-30, el_r=-10, sh_l=30, el_l=10, face=f))
    return cv, pcs


# ================================================================ n7, n9, n10: the burn room: a grate floor of ash, four nozzles, a porthole
NOZZ = [(110, 330), (970, 330), (110, 1560), (970, 1560)]
PORT = (900, 760)


def burn_pose(face): return dict(x=470, y=640, scale=0.62, sh_r=-14, el_r=-8, hand_r='relaxed', glove_r=False, sh_l=14, el_l=8, hand_l='relaxed', glove_l=False, face=face)


@piece_set
def burn():
    cv = background((40, 40, 44), (14, 14, 16), 91)
    pcs = {}
    r = R(92)
    w = Layer(93); w.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (62, 64, 68), smooth=False)
    for x in range(0, 1100, 180): w.stroke([(x, -20), (x, 1480)], 3, (44, 46, 50), taper=False)
    for x in range(0, 1100, 180):
        for y in range(40, 1480, 120): w.dot(x + 10, y, 4, (90, 92, 96)); w.dot(x - 10, y, 4, (90, 92, 96))   # rivets
    w.shade([(-20, 1100), (1100, 1100), (1100, 1480), (-20, 1480)], k=(0.4, 0.38, 0.36), blur=120)        # soot up the walls
    w.fill([(-20, 1480), (1100, 1480), (1100, 1960), (-20, 1960)], (16, 16, 16), smooth=False)        # the grate floor
    for x in range(-20, 1100, 40): w.stroke([(x, 1480), (x + (x - 540) * 0.3, 1960)], 4, (50, 50, 52), taper=False)
    for y in (1520, 1570, 1630, 1700, 1780, 1870): w.stroke([(-20, y), (1100, y)], 4, (50, 50, 52), taper=False)
    for k in range(500):                                                                        # the ash, and white flecks in it
        x, y = r.uniform(-20, 1100), r.uniform(1490, 1960); w.dot(x, y, r.uniform(3, 9), mix((80, 78, 76), (130, 126, 120), r.uniform(0, 1)))
    for k in range(30): w.dot(r.uniform(100, 1000), r.uniform(1520, 1940), r.uniform(2, 5), (236, 232, 222))
    w.fill([(700, 420), (1060, 420), (1060, 1480), (700, 1480)], STEEL, smooth=False)                  # the door
    w.stroke([(700, 420), (700, 1480)], 6, STEEL_D, taper=False)
    for q in ((720, 450), (1040, 450), (720, 1450), (1040, 1450)): w.dot(*q, 8, STEEL_D)
    w.oval(*PORT, 92, 92, STEEL_D); w.oval(*PORT, 74, 74, (14, 16, 20))                                # the porthole
    w.oval(880, 360, 22, 22, (60, 10, 10)); w.fill([(856, 340), (904, 340), (904, 350), (856, 350)], (30, 30, 30), smooth=False)   # the red bulb
    for x, y in NOZZ:                                                                               # four nozzles in the corners
        w.oval(x, y, 50, 50, STEEL_D); w.oval(x, y, 30, 30, (20, 20, 22)); w.oval(x, y, 12, 12, (6, 6, 6))
    w.stroke([(110, 280), (110, -20)], 18, (54, 56, 60), taper=False); w.stroke([(970, 280), (970, -20)], 18, (54, 56, 60), taper=False)   # gas pipes
    pcs['room'] = (w, dict(cut=False))
    g = Layer(94)                                                                               # the guard behind the porthole: a helmet, a visor
    g.oval(PORT[0] + 6, PORT[1] + 30, 66, 70, (40, 42, 40)); g.fill([(PORT[0] - 40, PORT[1] + 10), (PORT[0] + 52, PORT[1] + 10), (PORT[0] + 48, PORT[1] + 40), (PORT[0] - 36, PORT[1] + 40)], (110, 140, 150))
    pcs['guard'] = (g, dict(cut=False, wash=0, pool=0))
    for f in ('wide', 'tears', 'shut'): pcs['haru_' + f] = rig_img(suited=True, **burn_pose(f))
    for nm, rgb, ln in (('pilot', (110, 170, 255), 40), ('fire', (255, 150, 40), 260)):
        L = Layer(95 if nm == 'pilot' else 96)
        for x, y in NOZZ:
            dx, dy = (540 - x), (1000 - y); n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
            for q in range(5 if nm == 'fire' else 2):
                a = (q - 2) * 0.18; ux, uy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
                L.stroke([(x, y), (x + ux * ln * 0.5, y + uy * ln * 0.5 - 10), (x + ux * ln, y + uy * ln - 30)], (60 if nm == 'fire' else 16), rgb)
                if nm == 'fire': L.stroke([(x, y), (x + ux * ln * 0.6, y + uy * ln * 0.6 - 10)], 26, (255, 230, 150))
        pcs[nm] = (L, dict(cut=False, wash=0, pool=0))
    return cv, pcs


# ================================================================ n8: her bare hand: an old burn scar on the back that fades
@piece_set
def hand_():
    cv = background((50, 50, 54), (18, 18, 20), 101)
    pcs = {}
    h = Layer(102); limb(h, (160, 1960), (470, 1180), 170, 140, SUIT[0])                         # the suit's sleeve, glove off
    hand(h, (480, 1160), 160, 'open', 4.4, SKIN, side=1)
    h.light(oval=(620, 900, 220, 160), k=(1.15, 1.1, 1.08), blur=60)
    pcs['hand'] = (h, dict(rim_rgb=(220, 190, 170)))
    s = Layer(103)                                                                              # the scar: a shiny, puckered patch
    s.fill([(360, 1070), (400, 1030), (470, 1015), (520, 1040), (500, 1060), (440, 1066), (420, 1095), (380, 1100)], (214, 160, 146))   # a shiny, pale burn
    for q in range(7): s.stroke([(375 + q * 18, 1040 + (q % 3) * 14), (390 + q * 18, 1060 + (q % 2) * 12)], 2, (176, 116, 104))     # puckered ridges
    s.light(oval=(440, 1045, 50, 18), k=(1.25, 1.2, 1.2), blur=10)
    pcs['scar'] = (s, dict(cut=False, wash=0, pool=0))
    return cv, pcs


SETS['hand'] = SETS.pop('hand_')


# ================================================================ n9: the heads of the Foundation: shadows with white eyes and grins
COUNCIL = [(130, 980, 0.95), (330, 940, 1.0), (750, 940, 1.0), (950, 980, 0.95)]
BOSS = (540, 900)


def shadow(L, x, y, s, r, stoop=0.0, arm=None):
    """a flat black silhouette: a smooth head, sloped shoulders, a long body; arm = a raised hand point"""
    P = lambda u, v: (x + u * s, y + v * s)
    hx, hy = P(stoop * 60, 40 * stoop)
    L.fill([P(-150, 160), P(-110, 100), P(-40, 80), P(40, 80), P(110, 100), P(150, 160), P(170, 900), P(-170, 900)], (8, 8, 10))
    L.oval(hx, hy, 82 * s, 100 * s, (8, 8, 10)); L.fill([(hx - 40 * s, hy + 60 * s), (hx + 40 * s, hy + 60 * s), P(30, 100), P(-30, 100)], (8, 8, 10))
    if arm: L.stroke([P(110, 150), P(190, 20), arm], 76 * s, (8, 8, 10), smooth=False, taper=False); L.oval(arm[0], arm[1], 50 * s, 50 * s, (8, 8, 10))
    return hx, hy


def face_marks(L, hx, hy, s):
    """the glowing eyes (slits) and the grin, white"""
    for sx in (-1, 1): L.fill([(hx + sx * 18 * s, hy - 16 * s), (hx + sx * 56 * s, hy - 26 * s), (hx + sx * 50 * s, hy - 4 * s), (hx + sx * 16 * s, hy - 2 * s)], (250, 250, 250))
    L.fill([(hx - 50 * s, hy + 30 * s), (hx, hy + 44 * s), (hx + 50 * s, hy + 30 * s), (hx + 30 * s, hy + 60 * s), (hx, hy + 66 * s), (hx - 30 * s, hy + 60 * s)], (250, 250, 250))


def council_eyes():
    out = []
    for x, y, s in COUNCIL: out.append((x, y, s))
    return out


@piece_set
def o5():
    cv = background((70, 72, 76), (30, 30, 34), 111)
    pcs = {}
    b = Layer(112); b.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (86, 88, 92), smooth=False)
    b.fill([(160, 380), (920, 380), (920, 860), (160, 860)], (50, 74, 120), smooth=False); b.stroke([(160, 380), (920, 380), (920, 860), (160, 860), (160, 380)], 10, (150, 156, 166), smooth=False, taper=False)   # the blue screen
    b.vgrad(0, 1960, (1.0, 1.0, 1.0), (0.6, 0.6, 0.62))
    pcs['room'] = (b, dict(cut=False), lambda im, off: text_on(im, off, 540, 620, 'O5', FONT_I, 220, (70, 96, 140)))
    c = Layer(113); r = R(114)
    for x, y, s in COUNCIL: hx, hy = shadow(c, x, y, s, r); face_marks(c, hx, hy, s)
    pcs['council'] = (c, dict(cut=False, wash=0, pool=0))
    for nm, stoop, dy in (('boss_old', 1.0, 90), ('boss_young', 0.0, 0)):
        L = Layer(115); hx, hy = shadow(L, BOSS[0], BOSS[1] + dy, 1.1, r, stoop=stoop, arm=(BOSS[0] + 230, BOSS[1] - 140 + dy)); face_marks(L, hx, hy, 1.1)
        pcs[nm] = (L, dict(cut=False, wash=0, pool=0))
    k = Layer(116); cx, cy = BOSS[0] + 230, BOSS[1] - 210                                       # the sample, raised like a trophy
    k.fill([(cx - 40, cy - 64), (cx + 40, cy - 64), (cx + 40, cy + 64), (cx - 40, cy + 64)], STEEL_L, smooth=False)
    for q in range(4): k.fill([(cx - 44, cy - 54 + q * 34), (cx + 44, cy - 54 + q * 34), (cx + 44, cy - 46 + q * 34), (cx - 44, cy - 46 + q * 34)], STEEL_D, smooth=False)
    pcs['can'] = (k, dict(rim_rgb=(220, 220, 226)))
    t = Layer(117); t.fill([(-20, 1500), (1100, 1500), (1100, 1960), (-20, 1960)], (40, 30, 26), smooth=False)   # the table
    t.stroke([(-20, 1500), (1100, 1500)], 10, (70, 54, 44), taper=False)
    t.fill([(360, 1560), (720, 1550), (740, 1760), (370, 1770)], (90, 40, 150), smooth=False)        # the purple folder
    pcs['table'] = (t, dict(cut=False), lambda im, off: [text_on(im, off, 552, 1630, '006-A', FONT_I, 70, (240, 230, 250), rot=1.4),
                                                       text_on(im, off, 552, 1710, 'FOR US ONLY', FONT_B, 34, (240, 230, 250), rot=1.4)])
    return cv, pcs


# ================================================================ thumbnail: a black glove underwater, one bright bubble from a split seam
@piece_set
def thumb():
    cv, pcs = glove()
    pcs['bubble'] = ('img', bubble_img(60), (int((GLOVE_SEAM[0] - 62) * SS), int((GLOVE_SEAM[1] - 300) * SS)))
    pcs['small'] = ('img', bubble_img(20), (int((GLOVE_SEAM[0] + 20) * SS), int((GLOVE_SEAM[1] - 80) * SS)))
    return cv, pcs


# ================================================================ thumbnail 2: the glowing spring; a dead leaf in it, half brought back to life; fire creeping in
TH_C = (540, 1080)


@piece_set
def thumb2():
    cv = background((4, 10, 8), (0, 0, 0), 131)
    pcs = {}
    b = Layer(132); b.fill([(-20, -20), (1100, -20), (1100, 1960), (-20, 1960)], (6, 14, 10), smooth=False)
    spring_art(b, *TH_C, 1.55, R(133))
    pcs['ground'] = (b, dict(cut=False))
    leaves = {}
    for nm, rgb, vein in (('dead', (78, 44, 20), (36, 20, 8)), ('green', (60, 200, 60), (20, 110, 20))):
        L = Layer(134); leaf_art(L, TH_C[0], TH_C[1] + 20, 4.2, rgb, vein); leaves[nm] = sprite(L, rim_rgb=(200, 200, 160))
    (dim, doff), (gim, goff) = leaves['dead'], leaves['green']
    a = np.asarray(gim).copy(); xx = np.arange(a.shape[1])[None, :] + goff[0]
    edge = TH_C[0] * SS + 14 * SS * np.sin(np.arange(a.shape[0])[:, None] / 18.0)              # a ragged line where life is coming back
    a[..., 3] = np.where(xx < edge, 0, a[..., 3]).astype(np.uint8)
    pcs['leaf_dead'] = ('img', dim, doff); pcs['leaf_green'] = ('img', Image.fromarray(a), goff)
    f = Layer(135)                                                                              # flames licking in from the bottom corners
    for x0, sd in ((0, 1), (1080, -1)):
        for q in range(7):
            x = x0 + sd * (q * 60); h = 520 - q * 60
            f.stroke([(x, 1960), (x + sd * 50, 1960 - h * 0.5), (x + sd * 10, 1960 - h * 1.2)], 90 - q * 8, (200, 40 + q * 8, 10))
            f.stroke([(x, 1960), (x + sd * 40, 1960 - h * 0.6)], 50 - q * 4, (255, 120 + q * 10, 20))
            f.stroke([(x, 1960), (x + sd * 30, 1960 - h * 0.35)], 22, (255, 230, 140))
    pcs['fire'] = (f, dict(cut=False, wash=0, pool=0))
    for i, (x, y, r) in enumerate(((620, 820, 18), (500, 700, 12), (590, 560, 9))): pcs['bub%d' % i] = ('img', bubble_img(r), (int((x - r) * SS), int((y - r) * SS)))
    return cv, pcs


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
