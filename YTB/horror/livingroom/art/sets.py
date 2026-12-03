"""Cut-out pieces for "Don't Let Go" (after SCP-002 "The Living Room", SCP Wiki, author unknown), Mujina paper painter, 2x sprites.
  py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The room is the star: every surface of it gets detail (folds, veins, coarse hairs, stitch scars, an old burn, rivets,
rust bleeding into the skin). Haru is the eyes: a detailed, consistent look (grey coverall, LEVEL 3 badge, shoulder radio,
orange work gloves, loose strands of hair).
Sets: file (frame 0: the SCP-002 file, the hatch photo, the stamp), lump (the room from outside, the hatch, the cable,
the gloved hands), village (two old photos from Portugal), order (the Mulhausen order), truck (the room under a tarp at
night), board (the inventory board, slot 8), tests (the chimp and the body bag it ignored), grip (gloves holding wrists),
dark (her empty glove, the hand of braided hair), haru (her face), room (the inside: every piece human; the armchair and
her melting into it, m0 to m5), window (the searchers outside, through the net curtain)."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mujina', 'art'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'dontblink', 'art'))
from paper import Layer, sprite, background, glow, R, INK, SS
from sets import haru_head, haru_face, SKIN, HAIR                     # Haru's head and face, as in every reel

ROOT = os.path.join(HERE, 'out', 'sprites')
FONT_B = 'C:/Windows/Fonts/arialbd.ttf'; FONT_M = 'C:/Windows/Fonts/consola.ttf'; FONT_I = 'C:/Windows/Fonts/impact.ttf'
FONT_H = 'C:/Windows/Fonts/segoepr.ttf'; FONT_T = 'C:/Windows/Fonts/cour.ttf'
FLESH = (178, 120, 104); FLESH_D = (122, 72, 66); FLESH_L = (214, 160, 140); VEIN = (92, 98, 138); SCAR = (150, 84, 82)
IRON = (66, 64, 62); IRON_D = (34, 32, 32); IRON_L = (112, 108, 102); RUST = (126, 64, 36)
CONC = (58, 58, 60); CONC_D = (34, 34, 38); HAZ = (196, 160, 40)
COVER = (104, 108, 116); COVER_D = (70, 72, 80); GLOVE = (216, 112, 34); GLOVE_D = (160, 74, 20)
UPH = (164, 112, 98); UPH_D = (110, 66, 60); WOOD = (92, 60, 40); PAPER = (226, 220, 204); SEPIA = (196, 172, 130)
CX = 540
SETS = {}


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces):
    """pieces: name -> (Layer, sprite kwargs[, post(im, off)]) or ('img', RGBA image at 2x, (ox, oy))"""
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8'))
    pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = sprite(v[0], **v[1])
            if len(v) > 2: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = list(off)
        if not k.startswith('x_'): sheet.alpha_composite(im, tuple(int(o) for o in off))
        print(' ', name, k, im.size)
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'))
    sheet.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def text_on(im, off, x, y, s, font, size, fill, rot=0, stroke=0, sfill=None):
    """write on a finished sprite, at canvas coordinates (x, y)"""
    f = ImageFont.truetype(font, int(size * SS))
    t = Image.new('RGBA', (int(size * SS * (len(s) + 2)), int(size * SS * 2.4)), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((t.width / 2, t.height / 2), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sfill)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    im.alpha_composite(t, (int(x * SS - off[0] - t.width / 2), int(y * SS - off[1] - t.height / 2)))


def mix(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))


class TL:
    """a Layer seen through a move and a scale: design coordinates -> canvas"""
    def __init__(s, lay, sc=1.0, ox=540, oy=960, ax=540, ay=960): s.l, s.s, s.ox, s.oy, s.ax, s.ay = lay, sc, ox, oy, ax, ay
    def p(s, x, y): return (s.ox + (x - s.ax) * s.s, s.oy + (y - s.ay) * s.s)
    def P(s, pts): return [s.p(*q) for q in pts]
    def fill(s, pts, rgb, smooth=True): s.l.fill(s.P(pts), rgb, smooth)
    def oval(s, cx, cy, rx, ry, rgb): x, y = s.p(cx, cy); s.l.oval(x, y, rx * s.s, ry * s.s, rgb)
    def capsule(s, a, b, r0, r1, rgb): s.l.capsule(s.p(*a), s.p(*b), r0 * s.s, r1 * s.s, rgb)
    def stroke(s, pts, w=3.0, rgb=INK, smooth=True, taper=True): s.l.stroke(s.P(pts), max(0.7, w * s.s), rgb, smooth, taper)
    def dot(s, x, y, r, rgb=INK): x, y = s.p(x, y); s.l.dot(x, y, max(0.7, r * s.s), rgb)
    def _o(s, oval): x, y = s.p(oval[0], oval[1]); return (x, y, oval[2] * s.s, oval[3] * s.s)
    def shade(s, pts=None, k=(0.6, 0.6, 0.72), blur=20, oval=None):
        s.l.shade(s.P(pts) if pts else None, k, max(1, blur * s.s), s._o(oval) if oval else None)
    def light(s, pts=None, k=(1.16, 1.12, 1.06), blur=24, oval=None):
        s.l.light(s.P(pts) if pts else None, k, max(1, blur * s.s), s._o(oval) if oval else None)


# ================================================================ the room, outside: flesh, veins, hairs, scars, the burn
LUMP = [(40, 1400), (30, 1180), (60, 900), (120, 640), (230, 470), (380, 380), (560, 350), (740, 390), (890, 500),
        (980, 700), (1040, 960), (1050, 1220), (1040, 1400)]


def lump_body(d, seed=101):
    """the growth itself, design coordinates on the 1080x1920 canvas; floor line at 1400"""
    d.fill(LUMP, FLESH)
    for i, (x0, y0, x1, y1, w) in enumerate(((120, 700, 300, 1380, 70), (330, 430, 380, 1380, 50), (760, 440, 720, 1380, 56),
                                             (950, 640, 880, 1380, 80), (520, 360, 560, 520, 40))):   # sagging folds
        d.shade([(x0 - w, y0), (x0 + w * 0.4, y0), (x1 + w * 0.4, y1), (x1 - w, y1)], k=(0.66, 0.56, 0.58), blur=34)
        d.light([(x0 + w * 0.5, y0), (x0 + w * 1.3, y0), (x1 + w * 1.3, y1), (x1 + w * 0.5, y1)], k=(1.12, 1.08, 1.06), blur=28)
    d.light(oval=(470, 520, 260, 140), k=(1.3, 1.22, 1.18), blur=70)                     # the wet shine on top
    d.shade([(30, 1240), (1050, 1240), (1050, 1400), (30, 1400)], k=(0.55, 0.5, 0.52), blur=60)   # it sits in its own shadow
    r = R(seed)
    for j in range(16):                                                                   # veins under thin skin, branching
        x, y = r.uniform(120, 960), r.uniform(460, 1300)
        if 360 < x < 720 and 760 < y < 1300: continue                                     # not across the hatch
        pts = [(x, y)]
        for _ in range(5): x += r.uniform(-50, 50); y += r.uniform(20, 70); pts.append((x, y))
        d.stroke(pts, r.uniform(3, 6), VEIN)
        bx, by = pts[2]; d.stroke([(bx, by), (bx + r.uniform(-60, 60), by + r.uniform(20, 60)), (bx + r.uniform(-90, 90), by + r.uniform(60, 120))], 2.2, VEIN)
    for j in range(70):                                                                   # coarse hairs, in little patches
        cx, cy = ((220, 620), (840, 760), (640, 450), (180, 1060), (900, 1120))[j % 5]
        x, y = cx + r.normal(0, 40), cy + r.normal(0, 40); a = r.uniform(-2.2, -0.9)
        d.stroke([(x, y), (x + math.cos(a) * 14, y + math.sin(a) * 14), (x + math.cos(a + 0.4) * 26, y + math.sin(a + 0.4) * 26)], 1.6, (40, 26, 24))
    for j in range(140):                                                                  # pores
        x, y = r.uniform(80, 1000), r.uniform(420, 1380)
        if 360 < x < 720 and 760 < y < 1300: continue
        d.dot(x, y, r.uniform(1.2, 2.4), mix(FLESH_D, FLESH, 0.3))
    for (x0, y0, x1, y1) in ((170, 820, 300, 1010), (800, 900, 930, 760)):               # stitch scars, puckered
        d.stroke([(x0, y0), ((x0 + x1) / 2 + 10, (y0 + y1) / 2), (x1, y1)], 6, SCAR)
        for k in range(9):
            t = k / 8; mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny)
            d.stroke([(mx - nx / L * 16, my - ny / L * 16), (mx + nx / L * 16, my + ny / L * 16)], 3, (60, 30, 30), taper=False)
    d.fill([(740, 1120), (820, 1080), (930, 1100), (980, 1180), (940, 1270), (840, 1290), (760, 1240)], (96, 52, 44))   # the old burn
    d.fill([(780, 1150), (850, 1120), (920, 1150), (930, 1220), (860, 1250), (790, 1220)], (64, 34, 30))
    for j in range(10): d.dot(760 + r.uniform(0, 200), 1100 + r.uniform(0, 180), r.uniform(4, 9), (150, 96, 84))   # blistered edge


def hatch(d, cx=540, cy=1030, w=300, h=420):
    """an iron ship's door with a valve wheel, set straight into the flesh; rust bleeds into the skin round its rim"""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2; r = R(7)
    d.fill([(x0 - 40, y0 + 60), (x0 + 30, y0 - 40), (x1 - 30, y0 - 40), (x1 + 40, y0 + 60), (x1 + 44, y1 - 40), (x1 - 20, y1 + 30),
            (x0 + 20, y1 + 30), (x0 - 44, y1 - 40)], mix(RUST, FLESH_D, 0.45))             # raw, rusted skin round the frame
    d.fill([(x0, y0 + 50), (x0 + 50, y0), (x1 - 50, y0), (x1, y0 + 50), (x1, y1 - 50), (x1 - 50, y1), (x0 + 50, y1), (x0, y1 - 50)], IRON_D, smooth=False)
    i = 22
    d.fill([(x0 + i, y0 + 50 + i * 0.4), (x0 + 50 + i * 0.4, y0 + i), (x1 - 50 - i * 0.4, y0 + i), (x1 - i, y0 + 50 + i * 0.4),
            (x1 - i, y1 - 50 - i * 0.4), (x1 - 50 - i * 0.4, y1 - i), (x0 + 50 + i * 0.4, y1 - i), (x0 + i, y1 - 50 - i * 0.4)], IRON, smooth=False)
    d.light(oval=(cx - 60, y0 + 120, 140, 120), k=(1.3, 1.28, 1.24), blur=60)
    d.shade([(x0, y1 - 140), (x1, y1 - 140), (x1, y1), (x0, y1)], k=(0.6, 0.6, 0.62), blur=40)
    for k in range(26):                                                                   # rivets round the frame
        t = k / 26
        if t < 0.25: px, py = x0 + 11, y0 + 60 + (y1 - y0 - 120) * t * 4
        elif t < 0.5: px, py = x0 + 60 + (x1 - x0 - 120) * (t - 0.25) * 4, y1 - 11
        elif t < 0.75: px, py = x1 - 11, y1 - 60 - (y1 - y0 - 120) * (t - 0.5) * 4
        else: px, py = x1 - 60 - (x1 - x0 - 120) * (t - 0.75) * 4, y0 + 11
        d.dot(px, py, 6, IRON_L); d.dot(px + 1.5, py + 1.5, 3, IRON_D)
    for k in range(9):                                                                    # rust streaks running down
        x = r.uniform(x0 + 30, x1 - 30); y = r.uniform(y0 + 40, cy)
        d.stroke([(x, y), (x + r.uniform(-4, 4), y + r.uniform(60, 180))], r.uniform(4, 9), mix(RUST, IRON, 0.25))
    for k in (-1, 1):                                                                     # hinges and the dogs
        d.fill([(x0 - 30, cy + k * 120 - 24), (x0 + 30, cy + k * 120 - 24), (x0 + 30, cy + k * 120 + 24), (x0 - 30, cy + k * 120 + 24)], IRON_D, smooth=False)
        d.capsule((x1 - 10, cy + k * 150), (x1 + 34, cy + k * 150), 12, 12, IRON_L)
    d.oval(cx, cy, 86, 86, IRON_D); d.oval(cx, cy, 74, 74, (88, 84, 80)); d.oval(cx, cy, 60, 60, IRON_D)   # the valve wheel
    for k in range(6):
        a = k * math.pi / 3; d.stroke([(cx, cy), (cx + math.cos(a) * 64, cy + math.sin(a) * 64)], 10, (88, 84, 80), smooth=False, taper=False)
    d.oval(cx, cy, 18, 18, IRON_L); d.light(oval=(cx - 30, cy - 34, 50, 40), k=(1.4, 1.36, 1.3), blur=20)
    d.stroke([(x0 + 10, y0 + 60), (x0 + 10, y1 - 60)], 4, (255, 210, 130), taper=False)    # lamplight leaking round the seal
    d.stroke([(x1 - 10, y0 + 70), (x1 - 10, y1 - 60)], 3, (255, 200, 120), taper=False)
    d.stroke([(x0 + 60, y1 - 10), (x1 - 60, y1 - 10)], 4, (255, 214, 140), taper=False)


def stencil(im, off, cx=540, cy=1030, w=300, h=420):
    text_on(im, off, cx, cy - h / 2 + 70, '002', FONT_I, 52, (214, 206, 186, 190), rot=-1)
    text_on(im, off, cx, cy + h / 2 - 70, 'KEEP CONTACT', FONT_M, 18, (214, 206, 186, 170), rot=-1)


def cable(d):
    """a thick black power cable plugged straight into the flesh, the skin puckered round the plug"""
    d.stroke([(1100, 1720), (1000, 1560), (930, 1420), (880, 1310), (870, 1240)], 30, (20, 20, 22))
    d.stroke([(1100, 1720), (1000, 1560), (930, 1420), (880, 1310)], 6, (70, 70, 76))
    d.oval(866, 1226, 50, 34, mix(FLESH_D, (60, 30, 30), 0.5))                            # puckered skin
    for k in range(10):
        a = k * math.pi / 5; d.stroke([(866 + math.cos(a) * 30, 1226 + math.sin(a) * 20), (866 + math.cos(a) * 62, 1226 + math.sin(a) * 42)], 2.6, SCAR)
    d.fill([(840, 1200), (896, 1200), (900, 1262), (836, 1262)], (40, 40, 44), smooth=False)   # the plug housing
    d.fill([(850, 1214), (886, 1214), (888, 1238), (848, 1238)], (26, 26, 28), smooth=False)
    d.stroke([(840, 1250), (900, 1250)], 3, (90, 90, 96), taper=False)


def glove(d, root, tip, s=1.0, curl=0.0, side=1):
    """an orange work glove: palm, four fingers, a thumb, a ribbed cuff; root = wrist, tip = middle fingertip"""
    (x0, y0), (x1, y1) = root, tip; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    pc = (x0 + ux * L * 0.32, y0 + uy * L * 0.32)
    d.capsule((x0 - ux * 40 * s, y0 - uy * 40 * s), (x0 + ux * 6 * s, y0 + uy * 6 * s), 44 * s, 44 * s, GLOVE_D)    # the ribbed cuff, under the palm
    d.oval(pc[0], pc[1], 52 * s, 56 * s, GLOVE)
    for j, o in enumerate((-1.5, -0.5, 0.5, 1.5)):                                       # fingers
        bx, by = pc[0] + ux * 36 * s + nx * o * 22 * s, pc[1] + uy * 36 * s + ny * o * 22 * s
        ln = (1.0 - abs(o) * 0.12) * L * 0.62 * (1 - curl * 0.5)
        ex, ey = bx + ux * ln + nx * curl * o * 6, by + uy * ln + ny * curl * o * 6
        d.capsule((bx, by), (ex, ey), 13 * s, 11 * s, GLOVE)
        d.stroke([(bx + ux * ln * 0.45 - nx * 9 * s, by + uy * ln * 0.45 - ny * 9 * s), (bx + ux * ln * 0.45 + nx * 9 * s, by + uy * ln * 0.45 + ny * 9 * s)], 1.6 * s, GLOVE_D, taper=False)
    tx, ty = pc[0] + nx * side * 50 * s, pc[1] + ny * side * 50 * s
    d.capsule((pc[0] + nx * side * 20 * s, pc[1] + ny * side * 20 * s), (tx + ux * 40 * s, ty + uy * 40 * s), 14 * s, 12 * s, GLOVE)
    for k in range(5):
        t = -36 + k * 9; d.stroke([(x0 + ux * t * s - nx * 40 * s, y0 + uy * t * s - ny * 40 * s), (x0 + ux * t * s + nx * 40 * s, y0 + uy * t * s + ny * 40 * s)], 2 * s, (120, 54, 14), taper=False)
    d.stroke([(pc[0] - nx * 40 * s, pc[1] - ny * 40 * s), (pc[0] + nx * 40 * s, pc[1] + ny * 40 * s)], 2 * s, GLOVE_D)
    d.light(oval=(pc[0] - nx * 18 * s, pc[1] - ny * 18 * s, 30 * s, 30 * s), k=(1.2, 1.15, 1.1), blur=16 * s)


def sleeve(d, a, b, w, rgb=COVER):
    d.capsule(a, b, w, w * 0.92, rgb)
    (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    d.stroke([(x0 + nx * w * 0.4, y0 + ny * w * 0.4), (x1 + nx * w * 0.3, y1 + ny * w * 0.3)], 2, COVER_D)   # a seam
    for k in range(3):
        t = 0.3 + k * 0.2; mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        d.stroke([(mx - nx * w * 0.8, my - ny * w * 0.8), (mx + nx * w * 0.2, my + ny * w * 0.2 + 12)], 2.4, COVER_D)   # folds


# ================================================================ Haru: coverall, badge, radio, loose strands
def haru_bust(lay, cx, top, s=1.0):
    """Haru from the chest up in her Foundation coverall: collar, zip, chest pocket, LEVEL 3 badge, a radio clipped at the
    shoulder with its coiled cord, loose strands of hair; head and hair from Don't Blink"""
    def X(x): return cx + x * s
    def Y(y): return top + y * s
    def P(pts): return [(X(x), Y(y)) for x, y in pts]
    haru_head(lay, cx, top, s, body=False)
    lay.fill([(X(-250), 1960), (X(-236), Y(480)), (X(-120), Y(402)), (X(120), Y(402)), (X(236), Y(480)), (X(250), 1960)], COVER)
    lay.fill(P([(-40, 300), (40, 300), (46, 430), (-46, 430)]), SKIN, smooth=False)                # her neck
    lay.fill(P([(-120, 400), (-40, 410), (0, 520), (-70, 560), (-150, 470)]), COVER_D)             # the collar points
    lay.fill(P([(120, 400), (40, 410), (0, 520), (70, 560), (150, 470)]), COVER_D)
    lay.stroke(P([(-120, 402), (-40, 412), (0, 520)]), 2.4 * s, (50, 52, 58)); lay.stroke(P([(120, 402), (40, 412), (0, 520)]), 2.4 * s, (50, 52, 58))
    lay.stroke([(X(0), Y(520)), (X(4), 1960)], 5 * s, (60, 62, 70), taper=False)                   # the zip and its teeth
    for k in range(40):
        y = Y(530) + k * 18 * s
        if y > 1960: break
        lay.stroke([(X(-6), y), (X(10), y)], 2 * s, (150, 150, 156), taper=False)
    lay.capsule((X(0), Y(540)), (X(0), Y(580)), 6 * s, 6 * s, (170, 170, 176))                     # zip pull
    lay.fill(P([(-200, 640), (-60, 640), (-60, 800), (-200, 800)]), mix(COVER, COVER_D, 0.3), smooth=False)   # chest pocket
    for k in range(12):
        x = X(-196 + k * 12); lay.stroke([(x, Y(646)), (x + 6 * s, Y(646))], 1.4 * s, (150, 154, 160), taper=False)
    lay.stroke(P([(-200, 690), (-60, 690)]), 2 * s, COVER_D, taper=False)
    lay.fill(P([(-176, 580), (-80, 580), (-80, 720), (-176, 720)]), (234, 232, 224), smooth=False)   # the badge
    lay.fill(P([(-176, 580), (-80, 580), (-80, 606), (-176, 606)]), (176, 30, 34), smooth=False)
    lay.fill(P([(-166, 618), (-128, 618), (-128, 664), (-166, 664)]), (90, 96, 110), smooth=False)   # a tiny photo
    lay.oval(X(-147), Y(634), 9 * s, 10 * s, (200, 170, 150))
    for k in range(3): lay.stroke(P([(-120, 626 + k * 14), (-88, 626 + k * 14)]), 2 * s, (60, 60, 64), taper=False)
    lay.stroke(P([(-128, 560), (-128, 580)]), 3 * s, (40, 40, 44), taper=False)                     # its clip
    lay.fill(P([(128, 470), (196, 456), (212, 600), (146, 614)]), (36, 36, 40), smooth=False)      # the radio on her shoulder
    lay.fill(P([(140, 490), (192, 480), (198, 520), (146, 530)]), (70, 90, 70), smooth=False)      # its little screen
    for k in range(4): lay.stroke(P([(148, 550 + k * 12), (200, 546 + k * 12)]), 2 * s, (70, 70, 76), taper=False)
    lay.stroke(P([(186, 462), (196, 360)]), 6 * s, (28, 28, 30), taper=False); lay.dot(X(196), Y(356), 7 * s, (28, 28, 30))
    cord = [(176, 612)] + [(176 + 12 * math.sin(k * 1.3), 630 + k * 22) for k in range(14)]          # the coiled cord
    lay.stroke(P(cord), 3 * s, (26, 26, 28))
    lay.shade([(X(-260), Y(520)), (X(-120), Y(470)), (X(-120), 1960), (X(-260), 1960)], k=(0.7, 0.7, 0.76), blur=60 * s)
    for k in range(3):                                                                              # fabric folds at the chest
        lay.stroke(P([(-230 + k * 20, 520 + k * 120), (-150 + k * 16, 600 + k * 120)]), 2.4 * s, COVER_D)
        lay.stroke(P([(230 - k * 20, 620 + k * 120), (150 - k * 16, 700 + k * 120)]), 2.4 * s, COVER_D)
    r = R(311)
    for k in range(9):                                                                               # loose strands escaping
        side = -1 if k % 2 else 1; x0 = side * r.uniform(40, 110); y0 = r.uniform(60, 140)
        lay.stroke(P([(x0, y0), (x0 + side * r.uniform(10, 30), y0 + 80), (x0 + side * r.uniform(-10, 40), y0 + r.uniform(160, 260))]), 1.6 * s, HAIR)


# ================================================================ the armchair, and Haru sinking into it (k = 0 to 1)
def chair_only(d, end=False, s=1.0, cx=540, base=1660, badge=True):
    """the one plain armchair in the room, and Haru in it. k=0: sitting, stiff; k=1: only the chair, her face a shape pressed
    into the headrest, her hair the fringe, her badge sewn into the cushion. Design units: chair 600 wide, base at 'base'"""
    """the armchair alone (end=True: her face pressed into the back, her hair the braid, her badge sewn in)"""
    T = TL(d, s, cx, base, 540, 1660)
    uph = UPH; seam = UPH_D
    # the chair back, with wings, then the arms, the seat, the skirt and the legs
    T.fill([(300, 1230), (290, 820), (330, 690), (420, 640), (540, 628), (660, 640), (750, 690), (790, 820), (780, 1230)], uph)
    for x in (380, 540, 700):                                                                      # buttoned tufts
        for y in (760, 900, 1040):
            T.dot(x, y, 7, seam); T.stroke([(x - 30, y - 30), (x, y), (x + 30, y - 30)], 2.4, seam)
    T.shade([(290, 1100), (790, 1100), (790, 1240), (290, 1240)], k=(0.7, 0.62, 0.62), blur=40)
    T.light(oval=(470, 760, 150, 110), k=(1.18, 1.12, 1.08), blur=50)
    for sx in (-1, 1):
        ax = 540 + sx * 270
        T.fill([(ax - 70, 1160), (ax - 74, 1080), (ax, 1040), (ax + 74, 1080), (ax + 70, 1160), (ax + 64, 1480), (ax - 64, 1480)], uph)
        T.oval(ax, 1080, 76, 46, mix(uph, (255, 230, 210), 0.15))                                  # the rolled arm front
        T.stroke([(ax - 40, 1080), (ax, 1066), (ax + 40, 1080)], 2.4, seam)
        T.shade([(ax - 70, 1300), (ax + 70, 1300), (ax + 64, 1480), (ax - 64, 1480)], k=(0.74, 0.68, 0.68), blur=30)
        for j in range(6): T.stroke([(ax - 60, 1120 + j * 60), (ax - 58, 1150 + j * 60)], 2, seam, taper=False)   # stitching
    T.fill([(330, 1250), (750, 1250), (770, 1350), (310, 1350)], mix(uph, (255, 230, 210), 0.08))   # the seat cushion
    T.stroke([(320, 1350), (760, 1350)], 3, seam, taper=False)
    T.fill([(300, 1350), (780, 1350), (790, 1520), (290, 1520)], mix(uph, UPH_D, 0.25), smooth=False)   # the skirt
    for j in range(22):                                                                              # a fringe of braided hair
        x = 300 + j * 22; T.stroke([(x, 1520), (x + 2, 1560), (x - 2, 1590)], 6, (26, 18, 18))
        T.stroke([(x - 3, 1530), (x + 3, 1545), (x - 3, 1560), (x + 3, 1575)], 1.4, (70, 56, 52), taper=False)
    for lx in (330, 750): T.fill([(lx - 16, 1590), (lx + 16, 1590), (lx + 10, 1660), (lx - 10, 1660)], WOOD, smooth=False)
    T.shade([(290, 1480), (790, 1480), (790, 1600), (290, 1600)], k=(0.6, 0.56, 0.56), blur=30)
    if end:                                                                                    # the end: only the chair
        T.oval(540, 760, 90, 116, mix(uph, UPH_D, 0.12))                                             # her face, pressed into the back
        T.shade(oval=(504, 742, 26, 18), k=(0.6, 0.55, 0.55), blur=10); T.shade(oval=(576, 742, 26, 18), k=(0.6, 0.55, 0.55), blur=10)
        T.stroke([(486, 742), (504, 748), (522, 742)], 2.6, seam); T.stroke([(558, 742), (576, 748), (594, 742)], 2.6, seam)
        T.light(oval=(540, 790, 12, 30), k=(1.2, 1.14, 1.1), blur=10); T.stroke([(516, 836), (540, 832), (564, 836)], 2.4, seam)
        T.shade(oval=(540, 880, 70, 20), k=(0.8, 0.74, 0.74), blur=16)
        for j in range(34):                                                                          # her hair: a braid piped round the back
            a = math.pi * (0.08 + 0.84 * j / 33); x = 540 - math.cos(a) * 236; y = 700 - math.sin(a) * 62 + (1 - math.sin(a)) * 80
            T.stroke([(x - 8, y - 6), (x + 8, y + 6)], 7, (24, 16, 14) if j % 2 else (52, 36, 30))
        if badge:                                                                                    # her badge, sewn into the cushion
            T.fill([(500, 1268), (580, 1268), (580, 1336), (500, 1336)], (226, 222, 212), smooth=False)
            T.fill([(500, 1268), (580, 1268), (580, 1284), (500, 1284)], (170, 32, 34), smooth=False)
            for j in range(10):
                T.stroke([(496 + j * 9, 1262), (500 + j * 9, 1272)], 1.6, (40, 20, 20), taper=False)
                T.stroke([(496 + j * 9, 1332), (500 + j * 9, 1342)], 1.6, (40, 20, 20), taper=False)


def haru_in(d, k, face='wide', s=1.0, cx=540, base=1660):
    """Haru in the armchair, on her own card so the chair's stitching never shows through her; k: 0 sitting, 0.8 almost gone"""
    T = TL(d, s, cx, base, 540, 1660); uph = UPH; seam = UPH_D
    # Haru, sitting stiff; everything of hers drifts toward the chair's colour and sinks as k rises
    cov = mix(COVER, uph, k * 0.9); skin = mix(SKIN, uph, max(0, k - 0.35) * 1.4)
    sink = k                                                                                         # how far she is into it
    for sx in (-1, 1):                                                                               # her shins and boots, melting into legs
        lx = 540 + sx * 80
        T.capsule((lx, 1360), (lx + sx * 6, 1600 - 60 * sink), 34 * (1 - 0.5 * sink), 28 * (1 - 0.5 * sink), cov)
        if sink < 0.7: T.oval(lx + sx * 10, 1610 - 60 * sink, 44 * (1 - sink), 22 * (1 - sink), mix((30, 30, 34), WOOD, sink))
    T.fill([(400, 1250), (680, 1250), (700, 1360), (380, 1360)], cov)                                 # her lap
    torso_w = 150 * (1 - 0.45 * sink)
    T.fill([(540 - torso_w, 1260), (540 - torso_w - 10, 1000), (540 - 110, 950), (540 + 110, 950), (540 + torso_w + 10, 1000), (540 + torso_w, 1260)], cov)
    T.stroke([(540, 980), (540, 1250)], 3, mix((60, 62, 70), uph, k), taper=False)                   # the zip, fading
    if k < 0.75:                                                                                     # her badge, still on her chest
        T.fill([(450, 1010), (510, 1010), (510, 1090), (450, 1090)], mix((234, 232, 224), uph, k * 0.5), smooth=False)
        T.fill([(450, 1010), (510, 1010), (510, 1026), (450, 1026)], mix((176, 30, 34), uph, k * 0.5), smooth=False)
    for sx in (-1, 1):                                                                               # arms down to the armrests
        ax = 540 + sx * 270
        T.capsule((540 + sx * 130, 990), (ax - sx * 30, 1130), 36, 32, cov)
        T.capsule((ax - sx * 30, 1130), (ax, 1150 + 40 * sink), 32, 30, cov)
        if sink < 0.9:                                                                               # the gloves, swallowed by the arm fronts
            glove(T, (ax, 1120 + 30 * sink), (ax + sx * 6, 1210 + 30 * sink), 0.8 * (1 - 0.4 * sink), curl=0.6, side=-sx)
        cover = 1040 + 220 * sink                                                                    # the fabric closing over them
        T.fill([(ax - 80, 1040), (ax + 80, 1040), (ax + 82, cover), (ax + 40, cover + 16), (ax - 40, cover + 16), (ax - 82, cover)], uph)
        T.stroke([(ax - 76, cover), (ax - 40, cover + 14), (ax + 40, cover + 14), (ax + 76, cover)], 2.4, seam)
    # her head: from the Don't Blink head, pushed back into the headrest as k rises
    hs = 0.78 * (1 - 0.12 * sink)
    ox, oy = T.p(540, 650 + 30 * sink); hsc = s * hs                                                 # haru_head paints in canvas units
    haru_head(_Tint(d, skin, HAIR if k < 0.5 else mix(HAIR, (40, 24, 22), (k - 0.5) * 2)), ox, oy, hsc, body=False)
    if k < 0.55: haru_face(d, ox, oy, face if k < 0.3 else 'shut', hsc)
    else:                                                                                            # her features smoothing out
        for sx in (-1, 1): d.stroke([(ox + sx * 40 * hsc - 18 * hsc, oy + 200 * hsc), (ox + sx * 40 * hsc, oy + 205 * hsc), (ox + sx * 40 * hsc + 18 * hsc, oy + 200 * hsc)], 3 * hsc, mix(INK, uph, (k - 0.55) * 1.8))
    if k > 0.2:                                                                                      # her hair running down into the fringe
        n = int(4 + 10 * k)
        for j in range(n):
            sd = -1 if j % 2 else 1; x = 540 + sd * (60 + (j // 2) * 8)
            T.stroke([(x, 820), (x + sd * 40, 1000), (x + sd * (90 + 60 * k), 1000 + 260 * k), (x + sd * (150 + 40 * k), 1000 + 520 * k)], 2.6, (22, 16, 16))
    if k > 0.3:                                                                                      # seams creeping over her
        for j in range(int(k * 10)):
            y = 1000 + j * 30; T.stroke([(540 - torso_w + 10, y), (540 - torso_w + 30, y + 14)], 2, seam, taper=False)
            T.stroke([(540 + torso_w - 10, y), (540 + torso_w - 30, y + 14)], 2, seam, taper=False)
    T.shade([(300, 1240), (780, 1240), (780, 1360), (300, 1360)], k=(0.8, 0.74, 0.74), blur=30)




def chair_haru(d, k, face='wide', s=1.0, cx=540, base=1660, badge=True):
    chair_only(d, k >= 0.99, s, cx, base, badge)


class _Tint:
    """lets haru_head paint her skin and hair in other colours (for the melt)"""
    def __init__(s, lay, skin, hair): s.l, s.skin, s.hair = lay, skin, hair
    def _c(s, rgb): return s.skin if tuple(rgb) == tuple(SKIN) else (s.hair if tuple(rgb) == tuple(HAIR) else rgb)
    def fill(s, pts, rgb, smooth=True, n=10): s.l.fill(pts, s._c(rgb), smooth)
    def oval(s, cx, cy, rx, ry, rgb): s.l.oval(cx, cy, rx, ry, s._c(rgb))
    def stroke(s, pts, w=3.0, rgb=INK, smooth=True, taper=True): s.l.stroke(pts, w, rgb, smooth, taper)


# ================================================================ the sets
@piece_set
def lump():
    """the containment room: the growth, the hatch, the cable; the two gloved hands held low in frame"""
    cv = background((26, 26, 30), (14, 14, 16), 11)
    pcs = {}
    w = Layer(12)                                                                                  # walls and floor
    w.fill([(-20, -20), (1100, -20), (1100, 1400), (-20, 1400)], CONC_D, smooth=False)
    for i in range(7): w.stroke([(-20, 160 + i * 190), (1100, 160 + i * 190)], 2, (26, 26, 30), smooth=False, taper=False)   # block lines
    for i in range(12): w.stroke([(i * 100 + (50 if (i % 2) else 0), -20), (i * 100 + (50 if (i % 2) else 0), 1400)], 1.4, (30, 30, 34), smooth=False, taper=False)
    w.fill([(-20, 1400), (1100, 1400), (1100, 1960), (-20, 1960)], CONC, smooth=False)
    for i in range(14):                                                                            # hazard stripes on the floor
        x = -60 + i * 90; w.fill([(x, 1440), (x + 44, 1440), (x + 70, 1500), (x + 26, 1500)], HAZ, smooth=False)
    w.stroke([(-20, 1440), (1100, 1440)], 3, (40, 36, 20), taper=False); w.stroke([(-20, 1500), (1100, 1500)], 3, (40, 36, 20), taper=False)
    r = R(13)
    for j in range(40): w.dot(r.uniform(0, 1080), r.uniform(1520, 1940), r.uniform(2, 8), (44, 44, 46))   # stains on the floor
    w.fill([(60, 100), (260, 100), (260, 140), (60, 140)], (40, 40, 44), smooth=False)               # the strobe rig, UV and X-ray
    for k in range(4): w.fill([(76 + k * 46, 140), (110 + k * 46, 140), (106 + k * 46, 186), (80 + k * 46, 186)], (70, 60, 110) if k % 2 else (90, 96, 100), smooth=False)
    w.oval(960, 180, 34, 40, (90, 20, 20)); w.stroke([(926, 150), (994, 210)], 3, (30, 30, 30)); w.stroke([(994, 150), (926, 210)], 3, (30, 30, 30))   # caged red bulb
    w.stroke([(960, 140), (960, 220)], 3, (30, 30, 30), taper=False)
    w.vgrad(0, 1960, (0.8, 0.8, 0.86), (1.0, 1.0, 1.0))
    pcs['wall'] = (w, dict(cut=False))
    b = Layer(20); lump_body(b); pcs['body'] = (b, dict(rim_rgb=(200, 150, 136)))
    h = Layer(30); hatch(h); pcs['hatch'] = (h, dict(rim_rgb=(150, 120, 100)), stencil)
    c = Layer(40); cable(c); pcs['cable'] = (c, dict(rim_rgb=(80, 80, 86)))
    g = Layer(41); g.oval(880, 1270, 9, 9, (60, 255, 120)); pcs['led'] = (g, dict(cut=False, wash=0, pool=0))
    hd = Layer(50)                                                                                  # two gloved hands, holding on
    sleeve(hd, (-80, 1980), (330, 1760), 70); sleeve(hd, (1160, 1980), (750, 1760), 70, mix(COVER, (90, 96, 110), 0.5))
    glove(hd, (400, 1750), (610, 1700), 1.0, curl=0.5, side=-1)
    glove(hd, (680, 1740), (470, 1712), 1.0, curl=0.5, side=1)
    hd.light(oval=(540, 1715, 80, 50), k=(1.15, 1.1, 1.05), blur=20)
    hd.shade([(-80, 1860), (1160, 1860), (1160, 1980), (-80, 1980)], k=(0.6, 0.6, 0.66), blur=40)
    pcs['hands'] = (hd, dict(rim_rgb=(120, 110, 100)))
    return cv, pcs


@piece_set
def file():
    cv = background((24, 20, 18), (12, 10, 10), 21)
    pcs = {}
    p = Layer(22)                                                                                  # the page
    p.fill([(150, 300), (950, 270), (980, 1660), (170, 1700)], PAPER, smooth=False)
    for i in range(16):
        y = 900 + i * 44
        if i % 5 != 4: p.stroke([(220, y + i * 0.6), (220 + R(23 + i).uniform(380, 640), y + i * 0.6 - 6)], 14 if i % 3 == 1 else 5, (30, 28, 30) if i % 3 == 1 else (120, 116, 110), taper=False)
    p.stroke([(180, 340), (930, 316)], 2, (180, 60, 60), taper=False)
    p.shade([(150, 1300), (980, 1300), (980, 1700), (150, 1700)], k=(0.8, 0.8, 0.82), blur=80)
    p.dot(196, 330, 10, (150, 150, 160)); p.dot(196, 1640, 10, (150, 150, 160))                   # punch holes

    def post_page(im, off):
        text_on(im, off, 470, 400, 'SCP-002', FONT_B, 92, (24, 22, 24), rot=1.6)
        text_on(im, off, 470, 500, 'THE LIVING ROOM', FONT_B, 46, (24, 22, 24), rot=1.6)
        text_on(im, off, 380, 600, 'Item #: SCP-002', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 386, 650, 'Object Class: Euclid', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 392, 700, 'Personnel: pairs only', FONT_M, 30, (40, 36, 36), rot=1.6)
        text_on(im, off, 840, 1610, 'LEVEL 3', FONT_B, 34, (170, 30, 34), rot=1.6)
    pcs['page'] = (p, dict(rim_rgb=(200, 194, 180)), post_page)
    ph = Layer(24)                                                                                 # the photo of the hatch, clipped on
    ph.fill([(620, 540), (920, 528), (930, 900), (630, 912)], (240, 236, 226), smooth=False)
    ph.fill([(640, 556), (910, 546), (916, 860), (646, 870)], (30, 26, 28), smooth=False)
    T = TL(ph, 0.25, 778, 720, 540, 1000); lump_body(T, 121); hatch(T)
    ph.shade([(640, 556), (910, 546), (916, 860), (646, 870)], k=(0.86, 0.8, 0.74), blur=8)
    ph.stroke([(690, 520), (690, 590)], 6, (150, 150, 160), taper=False)                          # the paper clip
    ph.stroke([(710, 520), (710, 580)], 4, (150, 150, 160), taper=False)
    pcs['photo'] = (ph, dict(rim_rgb=(210, 206, 196)))
    st = Image.new('RGBA', (1640, 440), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)                    # the stamp, red ink, at 2x
    dd.rounded_rectangle((20, 20, 1620, 420), 30, outline=(196, 26, 30, 235), width=22)
    f1 = ImageFont.truetype(FONT_I, 112); f2 = ImageFont.truetype(FONT_I, 150)
    dd.text((820, 130), 'STAFF MUST KEEP', font=f1, fill=(196, 26, 30, 235), anchor='mm'); dd.text((820, 300), 'PHYSICAL CONTACT', font=f2, fill=(196, 26, 30, 235), anchor='mm')
    a = np.asarray(st).copy(); m = R(25).random(a.shape[:2]) < 0.12; a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    st = Image.fromarray(a).rotate(10, Image.BICUBIC, expand=True)
    pcs['stamp'] = ('img', st, (540 * SS - st.width // 2, 1220 * SS - st.height // 2))
    return cv, pcs


def old_photo(p, x0, y0, w, h, men, seed):
    """a sepia photo: a field, stone houses, the growth among the crops (and three men by it)"""
    q = lambda x, y: (x0 + x * w, y0 + y * h)
    p.fill([q(-0.04, -0.04), q(1.04, -0.04), q(1.04, 1.12), q(-0.04, 1.12)], (236, 230, 214), smooth=False)   # white border
    p.fill([q(0, 0), q(1, 0), q(1, 0.62), q(0, 0.62)], (214, 196, 160), smooth=False)                         # sky
    for i, (hx, hw, hh) in enumerate(((0.06, 0.12, 0.08), (0.2, 0.1, 0.1), (0.34, 0.14, 0.07), (0.78, 0.12, 0.09))):   # stone houses
        p.fill([q(hx, 0.62), q(hx, 0.62 - hh), q(hx + hw / 2, 0.62 - hh - 0.04), q(hx + hw, 0.62 - hh), q(hx + hw, 0.62)], (132, 112, 86), smooth=False)
        p.fill([q(hx + hw * 0.4, 0.62), q(hx + hw * 0.4, 0.62 - hh * 0.5), q(hx + hw * 0.6, 0.62 - hh * 0.5), q(hx + hw * 0.6, 0.62)], (70, 58, 46), smooth=False)
    p.stroke([q(0.5, 0.5), q(0.5, 0.36)], 3, (100, 84, 64), taper=False); p.fill([q(0.47, 0.4), q(0.53, 0.4), q(0.5, 0.33)], (100, 84, 64), smooth=False)   # a church spire
    p.fill([q(0, 0.62), q(1, 0.62), q(1, 1), q(0, 1)], (150, 128, 92), smooth=False)                         # the field
    r = R(seed)
    for j in range(40): x = r.uniform(0, 1); y = r.uniform(0.66, 1); p.stroke([q(x, y), q(x + 0.005, y - 0.03)], 1.6, (110, 92, 64))   # crops
    p.fill([q(0.5, 0.86), q(0.52, 0.66), q(0.6, 0.6), q(0.72, 0.6), q(0.8, 0.68), q(0.82, 0.86)], (112, 86, 70))   # the growth
    p.fill([q(0.63, 0.74), q(0.69, 0.74), q(0.69, 0.84), q(0.63, 0.84)], (54, 46, 40), smooth=False)          # its hatch
    p.dot(*q(0.66, 0.79), 3, (90, 80, 70))
    if men:
        for j, mx in enumerate((0.36, 0.42, 0.88)):                                                          # three men by it
            p.oval(*q(mx, 0.72), w * 0.012, w * 0.014, (40, 34, 30)); p.fill([q(mx - 0.016, 0.74), q(mx + 0.016, 0.74), q(mx + 0.014, 0.86), q(mx - 0.014, 0.86)], (44, 38, 34), smooth=False)
            p.stroke([q(mx - 0.008, 0.86), q(mx - 0.01, 0.92)], 3, (44, 38, 34), taper=False); p.stroke([q(mx + 0.008, 0.86), q(mx + 0.01, 0.92)], 3, (44, 38, 34), taper=False)
    p.shade([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], k=(0.86, 0.8, 0.7), blur=40)
    for j in range(6): x = r.uniform(0.05, 0.95); p.stroke([q(x, 0), q(x + r.uniform(-0.05, 0.05), 1)], 1.2, (240, 230, 210), taper=False)   # scratches


@piece_set
def village():
    cv = background((30, 24, 20), (14, 12, 10), 31)
    pcs = {}
    a = Layer(32); old_photo(a, 140, 360, 800, 600, True, 33); pcs['ph0'] = (a, dict(rim_rgb=(220, 214, 200)), lambda im, off: text_on(im, off, 760, 1040, 'Portugal', FONT_H, 34, (60, 50, 44)))
    b = Layer(34); old_photo(b, 140, 1060, 800, 600, False, 35); pcs['ph1'] = (b, dict(rim_rgb=(220, 214, 200)), lambda im, off: text_on(im, off, 760, 1740, 'next morning', FONT_H, 34, (60, 50, 44)))
    return cv, pcs


@piece_set
def order():
    cv = background((20, 20, 18), (8, 8, 8), 41)
    pcs = {}
    p = Layer(42)
    p.fill([(130, 260), (960, 290), (940, 1700), (120, 1680)], (218, 210, 186), smooth=False)
    p.shade([(120, 1300), (960, 1300), (940, 1700), (120, 1700)], k=(0.82, 0.8, 0.78), blur=90)
    p.fill([(150, 310), (930, 336), (928, 380), (148, 354)], (60, 70, 60), smooth=False)               # a military header bar

    def post(im, off):
        text_on(im, off, 540, 348, 'RESTRICTED', FONT_B, 30, (220, 214, 196), rot=-1.7)
        text_on(im, off, 540, 470, 'MULHAUSEN REPORT', FONT_T, 50, (30, 28, 28), rot=-1.7)
        text_on(im, off, 540, 540, 'DOC. 00.023.603', FONT_T, 34, (50, 46, 44), rot=-1.7)
        for i, s in enumerate(('Object recovered: northern Portugal.', 'Three men entered. None returned.',
                               'Witnesses: entire village.', 'Order: terminate one third of', 'the population. Remove the object.')):
            text_on(im, off, 520, 700 + i * 80, s, FONT_T, 32, (40, 36, 34), rot=-1.7)
        text_on(im, off, 640, 1260, 'Gen. Mulhausen', FONT_H, 64, (24, 30, 70, 230), rot=-6)
        text_on(im, off, 360, 1420, 'APPROVED', FONT_I, 90, (170, 30, 30, 200), rot=8)
    pcs['page'] = (p, dict(rim_rgb=(200, 192, 170)), post)
    return cv, pcs


@piece_set
def truck():
    """night, a dirt road; the room under a tarp, roped onto a flatbed"""
    cv = background((10, 12, 22), (6, 6, 10), 51)
    pcs = {}
    g = Layer(52)
    g.fill([(-20, 1250), (1100, 1200), (1100, 1960), (-20, 1960)], (30, 26, 24), smooth=False)        # the road
    g.fill([(300, 1250), (780, 1230), (1100, 1960), (-20, 1960)], (44, 38, 34), smooth=False)
    for j in range(6): g.fill([(j * 200 - 40, 1200 - (j % 2) * 40), (j * 200 + 120, 1120 - (j % 3) * 50), (j * 200 + 260, 1220)], (14, 16, 24))   # far hills
    g.vgrad(1200, 1960, (0.8, 0.8, 0.9), (1.0, 1.0, 1.0))
    pcs['road'] = (g, dict(cut=False))
    t = Layer(53)                                                                                    # the truck from the side
    t.fill([(80, 1330), (920, 1330), (920, 1400), (80, 1400)], (38, 44, 36), smooth=False)               # the flatbed
    t.fill([(800, 1120), (980, 1120), (1010, 1200), (1010, 1400), (800, 1400)], (52, 62, 48), smooth=False)   # the cab
    t.fill([(820, 1140), (950, 1140), (976, 1200), (820, 1200)], (20, 22, 30), smooth=False)             # its window
    for wx in (220, 640, 900):
        t.oval(wx, 1420, 64, 64, (16, 16, 18)); t.oval(wx, 1420, 30, 30, (60, 60, 60))
    t.stroke([(80, 1330), (920, 1330)], 4, (70, 80, 64), taper=False)
    t.light(oval=(1010, 1300, 40, 30), k=(2.0, 1.9, 1.5), blur=10)
    pcs['truck'] = (t, dict(rim_rgb=(70, 80, 70)))
    tp = Layer(54)                                                                                   # the tarp, roped down, breathing
    tp.fill([(110, 1334), (100, 1180), (170, 1010), (330, 930), (520, 920), (680, 960), (770, 1080), (790, 1334)], (70, 72, 58))
    for x in (230, 420, 620): tp.stroke([(x - 40, 1334), (x, 960), (x + 30, 940)], 4, (140, 120, 80))   # ropes
    for j in range(5): tp.stroke([(160 + j * 130, 1300), (200 + j * 120, 1010)], 2.4, (50, 52, 40))   # creases
    tp.fill([(560, 1260), (640, 1300), (600, 1336), (530, 1320)], FLESH_D)                              # flesh showing under the edge
    tp.light(oval=(400, 980, 260, 70), k=(1.3, 1.3, 1.4), blur=40)
    pcs['tarp'] = (tp, dict(rim_rgb=(90, 92, 80)))
    return cv, pcs


def inv_photo(p, i, x, y, w=250, h=300):
    """one inventory photo: a detail of one of the seven things"""
    p.fill([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (236, 232, 222), smooth=False)
    ix0, iy0, ix1, iy1 = x + 14, y + 14, x + w - 14, y + h - 56
    p.fill([(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)], (40, 32, 30), smooth=False)
    cx, cy = (ix0 + ix1) / 2, (iy0 + iy1) / 2
    if i == 0:                                                                                       # lamp: a stand of stacked vertebrae
        for k in range(6):
            p.oval(cx, iy1 - 20 - k * 30, 26 - k, 13, (214, 204, 180)); p.dot(cx - 20 + k, iy1 - 22 - k * 30, 4, (120, 110, 96)); p.dot(cx + 20 - k, iy1 - 22 - k * 30, 4, (120, 110, 96))
        p.fill([(cx - 60, iy0 + 10), (cx + 60, iy0 + 10), (cx + 40, iy0 + 60), (cx - 40, iy0 + 60)], (230, 190, 150)); p.light(oval=(cx, iy0 + 36, 40, 20), k=(1.4, 1.3, 1.1), blur=10)
    elif i == 1:                                                                                     # rug: tight braided hair
        for k in range(8):
            yy = iy0 + 16 + k * 24
            for j in range(9): p.stroke([(ix0 + 10 + j * 24, yy), (ix0 + 22 + j * 24, yy + 10), (ix0 + 34 + j * 24, yy)], 4, (30, 22, 18) if (j + k) % 2 else (70, 50, 36))
    elif i == 2:                                                                                     # a toy with real teeth
        p.oval(cx, cy, 64, 56, (200, 170, 120)); p.dot(cx - 26, cy - 16, 8); p.dot(cx + 26, cy - 16, 8)
        p.fill([(cx - 40, cy + 14), (cx + 40, cy + 14), (cx + 30, cy + 40), (cx - 30, cy + 40)], (60, 20, 20))
        for j in range(7): p.fill([(cx - 34 + j * 10, cy + 14), (cx - 26 + j * 10, cy + 14), (cx - 30 + j * 10, cy + 28)], (236, 228, 206), smooth=False)
    elif i == 3:                                                                                     # the TV: a dial ridged like a fingernail
        p.fill([(ix0 + 16, iy0 + 20), (ix1 - 16, iy0 + 20), (ix1 - 16, iy1 - 14), (ix0 + 16, iy1 - 14)], (92, 62, 40), smooth=False)
        p.fill([(ix0 + 30, iy0 + 34), (ix1 - 70, iy0 + 34), (ix1 - 70, iy1 - 30), (ix0 + 30, iy1 - 30)], (60, 70, 66), smooth=False)
        p.oval(ix1 - 42, cy - 10, 18, 22, (230, 200, 186)); p.stroke([(ix1 - 52, cy - 20), (ix1 - 32, cy - 22)], 1.6, (170, 130, 120))
    elif i == 4:                                                                                     # the radio: a grille like a cheek
        p.fill([(ix0 + 16, iy0 + 30), (ix1 - 16, iy0 + 30), (ix1 - 16, iy1 - 20), (ix0 + 16, iy1 - 20)], (110, 76, 50), smooth=False)
        p.oval(cx - 26, cy + 6, 52, 46, FLESH_L); p.shade(oval=(cx - 26, cy + 20, 40, 20), k=(0.8, 0.7, 0.7), blur=10)
        for j in range(5): p.dot(cx - 50 + j * 12, cy, 2, (150, 100, 90))
        p.oval(cx + 52, cy, 12, 12, (60, 40, 30))
    elif i == 5:                                                                                     # the beanbag: sewn skin, a navel seam
        p.fill([(cx - 80, iy1 - 10), (cx - 90, cy), (cx - 30, iy0 + 30), (cx + 40, iy0 + 34), (cx + 90, cy), (cx + 80, iy1 - 10)], UPH)
        p.stroke([(cx - 70, cy), (cx, cy - 10), (cx + 70, cy)], 2, UPH_D); p.dot(cx, cy + 20, 6, UPH_D)
        for j in range(8): p.stroke([(cx - 60 + j * 16, cy - 6), (cx - 56 + j * 16, cy + 4)], 1.4, (60, 30, 30), taper=False)
    elif i == 6:                                                                                     # the plant: leaves that are earlobes
        p.fill([(cx - 34, iy1 - 10), (cx + 34, iy1 - 10), (cx + 26, iy1 - 60), (cx - 26, iy1 - 60)], (120, 64, 40), smooth=False)
        for j, (dx, dy) in enumerate(((-40, -100), (30, -120), (-10, -150), (46, -80), (-56, -60))):
            p.stroke([(cx, iy1 - 60), (cx + dx * 0.6, iy1 - 60 + dy * 0.6)], 3, (70, 90, 50)); p.oval(cx + dx, iy1 - 60 + dy, 18, 24, FLESH_L)
            p.stroke([(cx + dx - 6, iy1 - 66 + dy), (cx + dx + 2, iy1 - 54 + dy)], 1.6, FLESH_D)
    p.shade([(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)], k=(0.82, 0.78, 0.72), blur=20)


@piece_set
def board():
    """the inventory board: seven photos, an empty eighth slot"""
    cv = background((60, 44, 30), (40, 28, 20), 61)
    pcs = {}
    b = Layer(62)                                                                                    # cork
    b.fill([(40, 120), (1040, 120), (1040, 1800), (40, 1800)], (150, 110, 70), smooth=False)
    r = R(63)
    for j in range(900): b.dot(r.uniform(50, 1030), r.uniform(130, 1790), r.uniform(1, 3), (120, 84, 50) if j % 2 else (176, 136, 90))
    b.stroke([(40, 120), (1040, 120), (1040, 1800), (40, 1800), (40, 120)], 18, (90, 62, 40), smooth=False, taper=False)
    pcs['cork'] = (b, dict(cut=False))
    POS = [(90, 200), (410, 230), (730, 190), (100, 640), (420, 660), (740, 620), (110, 1080), (440, 1100)]
    for i in range(7):
        p = Layer(64 + i); x, y = POS[i]; inv_photo(p, i, x, y)
        p.dot(x + 125, y + 10, 10, (200, 30, 30))                                                    # the pin
        pcs['p%d' % i] = (p, dict(rim_rgb=(220, 214, 200)), (lambda i, x, y: lambda im, off: text_on(im, off, x + 125, y + 272, 'ITEM %d' % (i + 1), FONT_M, 26, (40, 36, 36)))(i, x, y))
    e = Layer(80); x, y = POS[7]                                                                      # the empty slot
    for j in range(12): e.stroke([(x + j * 22, y), (x + j * 22 + 12, y)], 3, (40, 28, 20), taper=False); e.stroke([(x + j * 22, y + 300), (x + j * 22 + 12, y + 300)], 3, (40, 28, 20), taper=False)
    for j in range(14): e.stroke([(x, y + j * 22), (x, y + j * 22 + 12)], 3, (40, 28, 20), taper=False); e.stroke([(x + 250, y + j * 22), (x + 250, y + j * 22 + 12)], 3, (40, 28, 20), taper=False)
    pcs['empty'] = (e, dict(cut=False, wash=0, pool=0), lambda im, off: text_on(im, off, 565, 1250, '8', FONT_I, 150, (60, 40, 26, 200)))
    p8 = Layer(81)                                                                                   # the eighth photo: the new armchair
    p8.fill([(x, y), (x + 250, y), (x + 250, y + 300), (x, y + 300)], (236, 232, 222), smooth=False)
    p8.fill([(x + 14, y + 14), (x + 236, y + 14), (x + 236, y + 244), (x + 14, y + 244)], (60, 40, 36), smooth=False)
    chair_haru(p8, 1.0, s=0.22, cx=x + 125, base=y + 236)
    p8.dot(x + 125, y + 10, 10, (200, 30, 30))
    pcs['p8'] = (p8, dict(rim_rgb=(220, 214, 200)), lambda im, off: text_on(im, off, x + 125, y + 272, 'ITEM 8', FONT_M, 26, (40, 36, 36)))
    return cv, pcs


@piece_set
def tests():
    """what it ignores: a chimp in a cage by the hatch, a body bag on a gurney"""
    cv = background((22, 22, 26), (12, 12, 14), 71)
    pcs = {}
    w = Layer(72); w.fill([(-20, -20), (1100, -20), (1100, 1300), (-20, 1300)], CONC_D, smooth=False)
    w.fill([(-20, 1300), (1100, 1300), (1100, 1960), (-20, 1960)], CONC, smooth=False)
    w.fill([(-20, 200), (260, 220), (300, 1300), (-20, 1300)], FLESH_D)                                  # the growth's edge, left
    hatch(TL(w, 0.6, 120, 860, 540, 1030))
    pcs['wall'] = (w, dict(cut=False))
    c = Layer(73)                                                                                    # the cage and the chimp
    c.fill([(380, 760), (1000, 760), (1000, 1300), (380, 1300)], (20, 20, 22), smooth=False)
    c.oval(690, 1140, 150, 150, (40, 30, 26)); c.oval(690, 960, 92, 86, (44, 34, 28))                    # body, head
    c.oval(690, 984, 58, 52, (140, 110, 90)); c.dot(666, 966, 7, (14, 10, 10)); c.dot(714, 966, 7, (14, 10, 10))   # face, eyes
    c.oval(600, 946, 22, 26, (120, 90, 74)); c.oval(780, 946, 22, 26, (120, 90, 74))                     # ears
    c.stroke([(670, 1012), (690, 1018), (710, 1012)], 2.4, (60, 40, 34))
    c.capsule((580, 1100), (560, 1280), 30, 26, (40, 30, 26)); c.capsule((800, 1100), (830, 1280), 30, 26, (40, 30, 26))   # long arms
    for j in range(14): c.stroke([(390 + j * 44, 760), (390 + j * 44, 1300)], 6, (110, 110, 116), smooth=False, taper=False)
    c.stroke([(380, 760), (1000, 760)], 10, (110, 110, 116), taper=False); c.stroke([(380, 1300), (1000, 1300)], 10, (110, 110, 116), taper=False)
    pcs['cage'] = (c, dict(rim_rgb=(90, 90, 96)))
    g = Layer(74)                                                                                    # the body bag on a gurney
    g.fill([(330, 1500), (1020, 1470), (1030, 1560), (320, 1590)], (24, 24, 26), smooth=False)
    g.fill([(360, 1440), (980, 1420), (1010, 1500), (990, 1520), (340, 1540)], (34, 40, 34))
    g.stroke([(380, 1470), (980, 1450)], 3, (120, 120, 120), taper=False); g.oval(980, 1452, 8, 8, (150, 150, 150))
    g.light(oval=(500, 1450, 160, 30), k=(1.3, 1.3, 1.3), blur=20)
    for x in (360, 980): g.stroke([(x, 1580), (x, 1820)], 8, (110, 110, 116), smooth=False, taper=False); g.oval(x, 1840, 20, 20, (20, 20, 20))
    pcs['gurney'] = (g, dict(rim_rgb=(80, 80, 86)), lambda im, off: text_on(im, off, 680, 1600, 'NO REACTION', FONT_M, 30, (210, 200, 180)))
    return cv, pcs


@piece_set
def grip():
    """the rule: two gloved hands gripping each other's wrists"""
    cv = background((24, 24, 28), (12, 12, 14), 81)
    pcs = {}
    g = Layer(82)
    sleeve(g, (-100, 700), (420, 960), 110); sleeve(g, (1180, 1240), (660, 1000), 110, mix(COVER, (90, 96, 110), 0.5))
    g.capsule((420, 960), (560, 1010), 80, 74, GLOVE_D); g.capsule((660, 1000), (520, 960), 80, 74, GLOVE_D)   # wrists
    glove(g, (520, 920), (720, 960), 1.6, curl=0.9, side=1)
    glove(g, (560, 1060), (360, 1010), 1.6, curl=0.9, side=-1)
    g.light(oval=(540, 900, 300, 120), k=(1.2, 1.16, 1.1), blur=60)
    pcs['grip'] = (g, dict(rim_rgb=(150, 120, 90)))
    return cv, pcs


@piece_set
def dark():
    """the power cut: her empty glove, and a hand of braided hair coming down out of the dark"""
    cv = background((6, 4, 4), (4, 2, 2), 91)
    pcs = {}
    g = Layer(92); sleeve(g, (540, 2100), (540, 1640), 120); glove(g, (540, 1600), (560, 1300), 1.8, curl=0.15, side=1)
    pcs['glove'] = (g, dict(rim_rgb=(120, 60, 40)))
    h = Layer(93)                                                                                    # the hair hand: braided, too long, no arm
    for j in range(26):                                                                              # the trailing braid up into the dark
        x = 540 + 30 * math.sin(j * 0.5); h.stroke([(x - 30, -40 + j * 28), (x + 30, -26 + j * 28), (x - 30, -12 + j * 28)], 9, (26, 18, 16))
    h.fill([(440, 700), (640, 700), (660, 860), (420, 860)], (30, 22, 20))                            # the palm
    for j, o in enumerate((-1.5, -0.5, 0.5, 1.5)):                                                   # four long braided fingers
        bx = 540 + o * 52; ln = 380 - abs(o) * 50
        h.capsule((bx, 840), (bx + o * 8, 840 + ln), 22, 15, (30, 22, 20))
        for k in range(14): h.stroke([(bx - 14 + o * 8 * k / 14, 850 + k * ln / 14), (bx + 14 + o * 8 * k / 14, 862 + k * ln / 14)], 3, (70, 52, 44) if k % 2 else (14, 10, 8), taper=False)
    h.capsule((430, 800), (330, 980), 24, 16, (30, 22, 20))                                           # the thumb
    for k in range(8): h.stroke([(430 - k * 12 - 10, 810 + k * 22), (430 - k * 12 + 10, 820 + k * 22)], 3, (70, 52, 44), taper=False)
    for j in range(40):
        r = R(94 + j); x = r.uniform(420, 660); y = r.uniform(660, 1120); h.stroke([(x, y), (x + r.uniform(-10, 10), y + 30)], 1.4, (70, 50, 40))   # loose hairs
    h.light(oval=(540, 900, 160, 220), k=(1.5, 1.2, 1.1), blur=60)
    pcs['hair'] = (h, dict(rim_rgb=(60, 40, 34)))
    return cv, pcs


@piece_set
def haru():
    cv = background((30, 24, 26), (10, 8, 10), 101)
    pcs = {}
    b = Layer(102); haru_bust(b, 540, 360, 2.0)
    b.light(oval=(540, 820, 300, 340), k=(1.3, 1.18, 1.05), blur=80)
    b.shade([(-20, 1600), (1100, 1600), (1100, 1960), (-20, 1960)], k=(0.6, 0.56, 0.56), blur=120)
    pcs['body'] = (b, dict(rim_rgb=(220, 190, 160)))
    for e in ('wide', 'shut'):
        f = Layer(103 + len(pcs)); haru_face(f, 540, 360, e, 2.0); pcs['f_' + e] = (f, dict(cut=False, wash=0.03, pool=0))
    return cv, pcs


def wallpaper(w, x0, y0, x1, y1, seed):
    w.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (122, 104, 72), smooth=False)
    r = R(seed)
    for i in range(int((x1 - x0) / 120) + 1):                                                        # stripes and little flowers
        x = x0 + i * 120; w.stroke([(x, y0), (x, y1)], 10, (110, 92, 62), smooth=False, taper=False)
        for j in range(int((y1 - y0) / 140) + 1):
            y = y0 + j * 140 + (70 if i % 2 else 0)
            for a in range(5): w.oval(x + 60 + math.cos(a * 1.26) * 12, y + math.sin(a * 1.26) * 12, 9, 9, (150, 84, 70))
            w.dot(x + 60, y, 5, (200, 170, 90)); w.stroke([(x + 60, y + 16), (x + 52, y + 44)], 2, (80, 96, 60))
    for j in range(5):                                                                               # damp stains
        cx, cy = r.uniform(x0, x1), r.uniform(y0, y1 * 0.6); w.shade(oval=(cx, cy, r.uniform(60, 140), r.uniform(80, 180)), k=(0.78, 0.74, 0.66), blur=40)


@piece_set
def room():
    """the inside: a cheap 1970s flat, every piece of it human; the armchair in the middle, and Haru in it (m0 to m5)"""
    cv = background((40, 30, 22), (20, 14, 10), 111)
    pcs = {}
    w = Layer(112); wallpaper(w, -20, -20, 1100, 1420, 113)
    w.fill([(-20, 1420), (1100, 1420), (1100, 1960), (-20, 1960)], (70, 46, 32), smooth=False)          # floorboards
    for i in range(12): w.stroke([(-20, 1440 + i * 46), (1100, 1440 + i * 46)], 2, (50, 32, 22), smooth=False, taper=False)
    w.fill([(-20, 1400), (1100, 1400), (1100, 1430), (-20, 1430)], (90, 62, 40), smooth=False)           # the skirting board
    w.fill([(90, 260), (420, 260), (420, 760), (90, 760)], (16, 16, 22), smooth=False)                   # the window: dark outside
    for x in (90, 255, 420): w.stroke([(x, 260), (x, 760)], 12, (200, 190, 170), smooth=False, taper=False)
    for y in (260, 510, 760): w.stroke([(90, y), (420, y)], 12, (200, 190, 170), smooth=False, taper=False)
    w.light(oval=(540, 900, 600, 700), k=(1.25, 1.12, 0.95), blur=200)                                  # lamplight, warm
    pcs['wall'] = (w, dict(cut=False))
    nt = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); dn = ImageDraw.Draw(nt)                          # net curtains, half see-through
    for y in range(500, 1540, 14):
        for x in range(170, 860, 14): dn.ellipse((x - 4 + (7 if (y // 14) % 2 else 0), y - 4, x + 4 + (7 if (y // 14) % 2 else 0), y + 4), outline=(230, 224, 210, 120), width=2)
    dn.rectangle((170, 500, 860, 520), fill=(200, 190, 170, 200))
    box = nt.getbbox(); nt = nt.crop(box); pcs['net'] = ('img', nt, (box[0], box[1]))
    l = Layer(120)                                                                                   # the standing lamp: a stand of stacked vertebrae, a shade of skin
    for k in range(22):
        y = 1500 - k * 40; l.oval(150, y, 22, 12, (216, 206, 182)); l.dot(130, y, 4, (130, 120, 104)); l.dot(170, y, 4, (130, 120, 104))
        l.stroke([(132, y + 4), (168, y + 4)], 1.4, (150, 140, 120), taper=False)
    l.oval(150, 1520, 60, 16, (200, 190, 166))
    l.fill([(70, 600), (230, 600), (260, 700), (40, 700)], (238, 196, 150)); l.light([(70, 600), (230, 600), (260, 700), (40, 700)], k=(1.3, 1.2, 1.0), blur=10)
    for j in range(6): l.stroke([(90 + j * 30, 604), (80 + j * 34, 698)], 1.2, (200, 150, 120))           # thin veins in the shade
    pcs['lamp'] = (l, dict(rim_rgb=(240, 210, 170)))
    tv = Layer(121)                                                                                  # the TV in its wood cabinet, the fingernail dial
    tv.fill([(760, 1060), (1050, 1060), (1050, 1400), (760, 1400)], WOOD, smooth=False)
    tv.fill([(780, 1090), (970, 1090), (970, 1300), (780, 1300)], (40, 52, 50), smooth=False)
    tv.light(oval=(850, 1160, 60, 50), k=(1.4, 1.5, 1.5), blur=30)
    tv.oval(1010, 1140, 18, 22, (230, 200, 186)); tv.stroke([(1000, 1130), (1020, 1128)], 1.4, (170, 130, 120))
    tv.oval(1010, 1210, 14, 14, (60, 40, 30)); tv.stroke([(760, 1330), (1050, 1330)], 3, (60, 40, 28), taper=False)
    for j in range(3):                                                                               # three books nobody can read
        tv.fill([(790 + j * 50, 980), (830 + j * 50, 980), (830 + j * 50, 1060), (790 + j * 50, 1060)], ((90, 40, 36), (50, 60, 70), (100, 80, 50))[j], smooth=False)
        for k in range(4): tv.stroke([(796 + j * 50, 996 + k * 16), (824 + j * 50, 996 + k * 16)], 1.2, (200, 180, 140), taper=False)
    pcs['tv'] = (tv, dict(rim_rgb=(120, 90, 60)))
    rd = Layer(122)                                                                                  # the side table and the radio with a cheek for a grille
    rd.fill([(40, 1240), (300, 1240), (300, 1260), (40, 1260)], WOOD, smooth=False)
    for x in (60, 280): rd.stroke([(x, 1260), (x, 1420)], 8, WOOD, taper=False)
    rd.fill([(70, 1110), (270, 1110), (270, 1240), (70, 1240)], (110, 76, 50), smooth=False)
    rd.oval(140, 1176, 52, 46, FLESH_L); rd.shade(oval=(140, 1196, 40, 20), k=(0.8, 0.7, 0.7), blur=10)
    for j in range(5): rd.dot(116 + j * 12, 1170, 2, (150, 100, 90))
    rd.oval(232, 1170, 14, 14, (60, 40, 30)); rd.stroke([(240, 1110), (270, 1040)], 3, (40, 40, 40))
    pcs['radio'] = (rd, dict(rim_rgb=(120, 90, 60)))
    rug = Layer(123)                                                                                 # the rug of braided hair
    rug.oval(540, 1760, 470, 150, (36, 26, 22))
    for k in range(9):
        yy = 1640 + k * 26
        for j in range(32): rug.stroke([(110 + j * 28, yy), (122 + j * 28, yy + 10), (134 + j * 28, yy)], 3, (60, 44, 34) if (j + k) % 2 else (24, 18, 14))
    pcs['rug'] = (rug, dict(cut=False, wash=0.04))
    bb = Layer(124)                                                                                  # the beanbag of sewn skin
    bb.fill([(20, 1880), (10, 1700), (80, 1600), (200, 1580), (320, 1640), (360, 1760), (340, 1880)], UPH)
    bb.stroke([(40, 1720), (180, 1690), (340, 1730)], 2.4, UPH_D); bb.dot(190, 1760, 8, UPH_D)
    for j in range(14): bb.stroke([(40 + j * 22, 1716), (44 + j * 22, 1728)], 1.6, (60, 30, 30), taper=False)
    bb.light(oval=(160, 1650, 100, 40), k=(1.2, 1.14, 1.1), blur=20)
    pcs['beanbag'] = (bb, dict(rim_rgb=(200, 150, 130)))
    ty = Layer(125)                                                                                  # toys with real teeth
    for (x, y, rr) in ((760, 1800, 40), (860, 1830, 30)):
        ty.oval(x, y, rr, rr * 0.9, (200, 170, 120)); ty.dot(x - rr * 0.4, y - rr * 0.3, 4); ty.dot(x + rr * 0.4, y - rr * 0.3, 4)
        for j in range(5): ty.fill([(x - rr * 0.5 + j * rr * 0.22, y + rr * 0.2), (x - rr * 0.36 + j * rr * 0.22, y + rr * 0.2), (x - rr * 0.43 + j * rr * 0.22, y + rr * 0.42)], (236, 228, 206), smooth=False)
    pcs['toys'] = (ty, dict(rim_rgb=(200, 180, 150)))
    pl = Layer(126)                                                                                  # the potted plant with earlobe leaves
    pl.fill([(930, 1700), (1040, 1700), (1030, 1600), (940, 1600)], (120, 64, 40), smooth=False)
    for j, (dx, dy) in enumerate(((-50, -130), (30, -170), (-10, -220), (56, -110), (-70, -80), (10, -260))):
        pl.stroke([(985, 1600), (985 + dx * 0.6, 1600 + dy * 0.6)], 4, (70, 90, 50)); pl.oval(985 + dx, 1600 + dy, 22, 30, FLESH_L)
        pl.stroke([(985 + dx - 8, 1594 + dy), (985 + dx + 2, 1608 + dy)], 2, FLESH_D)
    pcs['plant'] = (pl, dict(rim_rgb=(200, 160, 130)))
    for nm, end in (('chair', False), ('chair_end', True)):                                           # the chair, before and after
        c = Layer(130 + end); chair_only(c, end, s=0.82, cx=540, base=1700)
        c.light(oval=(540, 1000, 300, 300), k=(1.12, 1.06, 0.98), blur=80)
        pcs[nm] = (c, dict(rim_rgb=(200, 150, 130)))
    for i, k in enumerate((0.0, 0.2, 0.4, 0.6, 0.8)):                                                  # Haru, melting into it
        c = Layer(135 + i); haru_in(c, k, face='wide', s=0.82, cx=540, base=1700)
        c.light(oval=(540, 1000, 300, 300), k=(1.12, 1.06, 0.98), blur=80)
        pcs['h%d' % i] = (c, dict(rim_rgb=mix((200, 190, 180), (200, 150, 130), k), shadow=(3, 5), shadow_k=0.35 * (1 - k)))
    return cv, pcs


@piece_set
def window():
    """through the window, from inside: the searchers with torches in the containment room; the net curtain over it all"""
    cv = background((14, 14, 18), (8, 8, 10), 141)
    pcs = {}
    o = Layer(142)                                                                                   # outside: the containment room, dark
    o.fill([(-20, -20), (1100, -20), (1100, 1300), (-20, 1300)], CONC_D, smooth=False)
    for i in range(7): o.stroke([(-20, 160 + i * 190), (1100, 160 + i * 190)], 2, (24, 24, 28), smooth=False, taper=False)
    o.fill([(-20, 1300), (1100, 1300), (1100, 1960), (-20, 1960)], CONC, smooth=False)
    for i in range(14): x = -60 + i * 90; o.fill([(x, 1330), (x + 44, 1330), (x + 70, 1380), (x + 26, 1380)], HAZ, smooth=False)
    o.oval(880, 200, 30, 36, (150, 30, 30))
    pcs['out'] = (o, dict(cut=False))
    for i in range(2):                                                                               # two searchers, torches out
        p = Layer(143 + i); x = 380 + i * 300; c = (52, 54, 60)
        p.oval(x, 880, 44, 50, c); p.fill([(x - 70, 1300), (x - 74, 980), (x - 40, 940), (x + 40, 940), (x + 74, 980), (x + 70, 1300)], c)
        p.capsule((x - 60, 1300), (x - 50, 1560), 30, 26, c); p.capsule((x + 50, 1300), (x + 54, 1560), 30, 26, c)
        p.capsule((x + 60, 990), (x + 150, 1080), 22, 20, c); p.fill([(x + 140, 1060), (x + 200, 1050), (x + 204, 1084), (x + 144, 1092)], (60, 60, 64), smooth=False)
        p.fill([(x - 30, 1020), (x + 10, 1020), (x + 10, 1060), (x - 30, 1060)], (200, 190, 170), smooth=False)   # their badges catch the light
        pcs['s%d' % i] = (p, dict(rim_rgb=(70, 70, 76)))
    f = Layer(150)                                                                                   # the window frame and the wallpaper round it
    wallpaper(f, -20, -20, 1100, 1980, 151)
    f.fill([(140, 300), (940, 300), (940, 1640), (140, 1640)], (0, 0, 0), smooth=False)                # (cut out below)
    f.light(oval=(540, 1700, 700, 300), k=(1.3, 1.15, 0.95), blur=120)
    pcs['frame'] = (f, dict(cut=False))
    nt = Image.new('RGBA', (2160, 3840), (0, 0, 0, 0)); dn = ImageDraw.Draw(nt)
    for y in range(600, 3280, 22):
        for x in range(280, 1880, 22): dn.ellipse((x - 7 + (11 if (y // 22) % 2 else 0), y - 7, x + 7 + (11 if (y // 22) % 2 else 0), y + 7), outline=(230, 224, 210, 90), width=2)
    dn.rectangle((260, 580, 1900, 620), fill=(200, 190, 170, 220))
    for x in (280, 1080, 1880): dn.rectangle((x - 12, 600, x + 12, 3280), fill=(210, 200, 180, 255))
    dn.rectangle((280, 1930, 1880, 1950), fill=(210, 200, 180, 255)); dn.rectangle((280, 3260, 1880, 3290), fill=(210, 200, 180, 255))
    pcs['net'] = ('img', nt, (0, 0))
    return cv, pcs


def _cut_window(name):
    """make the window frame's black pane transparent so the outside shows through"""
    p = os.path.join(ROOT, name, 'frame.png'); im = np.asarray(Image.open(p).convert('RGBA')).copy()
    meta = json.load(open(os.path.join(ROOT, name, 'meta.json'))); ox, oy = meta['frame']
    y0, y1, x0, x1 = 300 * SS - oy, 1640 * SS - oy, 140 * SS - ox, 940 * SS - ox
    im[y0:y1, x0:x1, 3] = 0; Image.fromarray(im).save(p)


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SETS)):
        print(k); cv, pcs = SETS[k](); save(k, cv, pcs)
        if k == 'window': _cut_window('window')
