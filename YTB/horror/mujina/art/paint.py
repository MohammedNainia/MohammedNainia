"""Style frames for "Mujina": Yami Shibai paper cut-out look, painted in code (numpy + Pillow).
Every piece is a hand-cut card: wobbly cut edge, a pale paper rim, a drop shadow on the card behind, crayon strokes
over a flat colour, broken ink lines. Dark night palette; faces are plain paper.
  python paint.py   ->  out/a_slope.png, b_noface.png, c_stall.png, d_haru.png, sheet.jpg"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
INK = (18, 14, 16)


def rng(s): return np.random.default_rng(s)


def noise(w, h, scale, seed):
    small = rng(seed).random((max(2, h // scale), max(2, w // scale)))
    return np.asarray(Image.fromarray((small * 255).astype('uint8')).resize((w, h), Image.BICUBIC), np.float32) / 255


def grain(seed, amt=0.12):                                   # paper grain factor around 1.0
    n = noise(W, H, 50, seed) * 0.5 + noise(W, H, 5, seed + 1) * 0.3 + rng(seed + 2).random((H, W)) * 0.2
    return 1 - amt / 2 + amt * n


def wob(pts, amp=2.5, step=14, seed=0, closed=True):          # a hand-cut edge
    r = rng(seed); out = []; P = list(pts) + ([pts[0]] if closed else [])
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n):
            t = i / n; out.append((x0 + (x1 - x0) * t + r.normal(0, amp), y0 + (y1 - y0) * t + r.normal(0, amp)))
    if not closed: out.append(P[-1])
    return out


def ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


class Piece:
    """One paper card. Draw flat shapes on it, then put() it on the canvas."""
    def __init__(s, seed):
        s.im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.seed = seed; s.k = 0

    def _s(s): s.k += 1; return s.seed * 100 + s.k

    def poly(s, pts, rgb, amp=2.5): s.d.polygon(wob(pts, amp, seed=s._s()), fill=tuple(rgb) + (255,))

    def oval(s, cx, cy, rx, ry, rgb, amp=2.0): s.poly(ell(cx, cy, rx, ry), rgb, amp)

    def line(s, pts, rgb=INK, w=3, amp=1.2):                     # an ink or crayon line, slightly shaky
        s.d.line(wob(pts, amp, step=10, seed=s._s(), closed=False), fill=tuple(rgb) + (255,), width=w, joint='curve')


def crayon(im, seed, amt=0.38, density=1.0, angle=-0.95, length=(10, 38)):
    a = im.getchannel('A'); bb = a.getbbox()
    if not bb: return im
    st = Image.new('L', (W, H), 128); d = ImageDraw.Draw(st); r = rng(seed); x0, y0, x1, y1 = bb
    for _ in range(int((x1 - x0) * (y1 - y0) / 170 * density)):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); g = angle + r.normal(0, 0.18); L = r.uniform(*length)
        d.line((x, y, x + math.cos(g) * L, y + math.sin(g) * L), fill=int(r.choice([40, 80, 175, 215])),
               width=int(r.choice([1, 2, 2, 3])))
    f = 1 + (np.asarray(st.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 128 - 1) * amt
    rgb = np.asarray(im.convert('RGB'), np.float32) * f[..., None] * grain(seed)[..., None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).convert('RGBA'); out.putalpha(a); return out


def put(canvas, p, rim=6, shadow=(9, 13), ink=3, amt=0.38, density=1.0, rim_rgb=(196, 188, 168), shade=None):
    """Crayon the card, ink its edge, give it a torn paper rim and a shadow, and lay it on the canvas."""
    im = crayon(p.im, p.seed, amt, density)
    if shade is not None:                                        # a light/shadow factor map (H, W)
        rgb = np.asarray(im.convert('RGB'), np.float32) * shade[..., None]
        a = im.getchannel('A'); im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).convert('RGBA'); im.putalpha(a)
    a = np.asarray(im.getchannel('A'), np.float32) / 255
    if ink:                                                      # broken ink line just inside the cut
        inner = np.asarray(im.getchannel('A').filter(ImageFilter.MinFilter(2 * ink + 1)), np.float32) / 255
        edge = np.clip(a - inner, 0, 1) * (noise(W, H, 9, p.seed + 7) > 0.28)
        rgb = np.asarray(im.convert('RGB'), np.float32)
        rgb = rgb * (1 - edge[..., None]) + np.array(INK, np.float32) * edge[..., None]
        im = Image.fromarray(rgb.astype('uint8')).convert('RGBA'); im.putalpha(Image.fromarray((a * 255).astype('uint8')))
    if rim:                                                      # the white edge of the cut card
        big = np.asarray(Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(rim)), np.float32) / 255
        big = (big + (noise(W, H, 4, p.seed + 3) - 0.5) * 0.22 > 0.08).astype(np.float32)
        rimc = np.zeros((H, W, 3), np.float32) + np.array(rim_rgb, np.float32); rimc *= grain(p.seed + 5, 0.2)[..., None]
        rim_im = Image.fromarray(np.clip(rimc, 0, 255).astype('uint8')).convert('RGBA')
        rim_im.putalpha(Image.fromarray((big * 255).astype('uint8'))); rim_im.alpha_composite(im); im = rim_im; a = big
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sa = Image.fromarray((a * 170).astype('uint8')).filter(ImageFilter.GaussianBlur(7))
        sh.putalpha(sa); canvas.alpha_composite(sh, dest=shadow)
    canvas.alpha_composite(im)


def sky(rgb_top, rgb_bot, seed):
    t = np.linspace(0, 1, H)[:, None, None]
    a = (np.array(rgb_top, np.float32) * (1 - t) + np.array(rgb_bot, np.float32) * t) * np.ones((1, W, 1))
    im = Image.fromarray(a.astype('uint8')).convert('RGBA')
    return crayon(im, seed, 0.5, 1.2, angle=-0.6)


def glow(canvas, cx, cy, r, rgb, strength=0.6):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    g = np.asarray(g.filter(ImageFilter.GaussianBlur(r * 0.6)), np.float32) / 255 * strength
    base = np.asarray(canvas.convert('RGB'), np.float32)
    out = 255 - (255 - base) * (1 - g[..., None] * np.array(rgb, np.float32) / 255)      # screen
    canvas.paste(Image.fromarray(np.clip(out, 0, 255).astype('uint8')).convert('RGBA'))


def radial(cx, cy, r, inside=1.0, outside=0.35):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1)
    return (inside + (outside - inside) * d ** 1.4).astype(np.float32)


def finish(canvas, name, vig=0.75):
    rgb = np.asarray(canvas.convert('RGB'), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; v = np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.58))
    rgb *= (1 - vig * np.clip(v - 0.35, 0, 1) ** 1.3)[..., None]
    rgb += rng(99).normal(0, 6, (H, W, 1))                       # film grain
    im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')); im.save(os.path.join(OUT, name + '.png')); print(name)
    return im


NIGHT_T, NIGHT_B = (20, 22, 44), (34, 36, 60)
WHITE_K = (206, 204, 194)                                          # the wedding kimono, cold in moonlight
SKIN_PALE = (232, 226, 208)


# ---------------------------------------------------------------- A: the slope, the girl by the moat, Haru behind
def frame_a():
    c = sky(NIGHT_T, NIGHT_B, 1)
    m = Piece(2); m.oval(770, 330, 105, 105, (226, 220, 192)); glow(c, 770, 330, 260, (150, 160, 200), 0.5)
    put(c, m, rim=4, ink=0, amt=0.25)
    w = Piece(3)                                                   # garden wall up the right side, tiled top
    w.poly([(600, 840), (1080, 560), (1080, 1520), (640, 1010)], (52, 52, 64))
    w.poly([(588, 836), (1080, 540), (1080, 604), (604, 862)], (22, 22, 30))
    for i in range(9):
        x = 640 + i * 52; y_top = 840 - (x - 600) * 0.58 + 26; y_bot = 1010 + (x - 640) * 1.15
        w.line([(x, y_top), (x, y_bot)], (34, 34, 44), 3)
    put(c, w)
    rd = Piece(4); rd.poly([(500, 840), (612, 846), (1080, 1520), (1080, 1920), (190, 1920)], (60, 56, 60)); put(c, rd, rim=4)
    mo = Piece(5); mo.poly([(-20, 900), (500, 838), (190, 1920), (-20, 1920)], (14, 18, 34))
    for i in range(26):                                            # moonlight on the water
        r = rng(50 + i); y = 950 + i * 36; x = r.uniform(30, 300 - i * 6)
        mo.line([(x, y), (x + r.uniform(30, 90), y + r.uniform(-3, 3))], (90, 98, 130), 2)
    put(c, mo, rim=5)
    wl = Piece(6); wl.poly([(110, 1240), (150, 600), (190, 600), (176, 1250)], (24, 22, 24))      # the willow
    for i in range(34):
        r = rng(200 + i); x0 = r.uniform(20, 420); y0 = r.uniform(520, 680)
        pts = [(x0 + r.normal(0, 4) + k * r.uniform(-2, 2), y0 + k * 70) for k in range(int(r.uniform(5, 12)))]
        wl.line(pts, (30, 44, 40), int(r.choice([2, 3, 4])))
    put(c, wl, rim=3, ink=0)
    g = Piece(7)                                                   # the girl, from behind, crouched, sleeve to her face
    g.poly([(296, 1340), (512, 1340), (500, 1230), (470, 1150), (420, 1128), (360, 1132), (318, 1190)], WHITE_K)
    g.poly([(470, 1150), (520, 1120), (548, 1250), (508, 1290)], (196, 194, 184))               # the long sleeve
    g.poly([(386, 1132), (430, 1130), (424, 1150), (392, 1152)], (150, 30, 36))                  # red under-collar
    g.oval(408, 1086, 50, 46, (12, 10, 14)); g.oval(408, 1030, 40, 30, (12, 10, 14))             # hair, bun
    for dx in (-40, 34): g.line([(408, 1030), (408 + dx, 1000)], (230, 220, 190), 3)            # pins
    g.line([(318, 1300), (500, 1300)], (150, 148, 140), 2)
    put(c, g, amt=0.3)
    h = Piece(8)                                                   # Haru from behind on the road
    h.poly([(712, 1700), (748, 1700), (752, 1500), (716, 1500)], (30, 32, 44)); h.poly([(770, 1700), (806, 1700), (800, 1500), (764, 1500)], (30, 32, 44))
    h.poly([(690, 1520), (830, 1520), (836, 1300), (800, 1250), (720, 1250), (684, 1300)], (150, 116, 30))
    h.oval(760, 1210, 52, 58, (12, 10, 14))
    h.poly([(712, 1220), (808, 1220), (816, 1420), (704, 1420)], (12, 10, 14))                   # long black hair
    h.line([(700, 1520), (820, 1520)], (110, 84, 22), 4)
    put(c, h, amt=0.3)
    f = Piece(9)                                                   # foreground grass
    for i in range(40):
        r = rng(300 + i); x = r.uniform(-20, 1100) if i % 2 else r.uniform(-20, 260); y = 1920
        f.poly([(x - 12, y), (x + r.normal(0, 30), y - r.uniform(60, 220)), (x + 12, y)], (8, 8, 10), 1.5)
    put(c, f, rim=0, ink=0)
    return finish(c, 'a_slope')


# ---------------------------------------------------------------- B: she lowers her sleeve. No face.
def frame_b():
    c = sky((16, 18, 36), (28, 30, 52), 11); glow(c, 220, 380, 420, (120, 130, 180), 0.45)
    for i in range(18):                                            # willow strands far behind
        p = Piece(40 + i); r = rng(400 + i); x0 = r.uniform(0, 1080)
        p.line([(x0 + k * r.uniform(-3, 3), -20 + k * 120) for k in range(8)], (26, 30, 46), 3); put(c, p, rim=0, ink=0, shadow=None)
    hb = Piece(12)                                                 # hair behind the face, the big bun, the side wings
    hb.oval(540, 610, 300, 180, (10, 9, 12)); hb.oval(300, 860, 120, 230, (10, 9, 12)); hb.oval(780, 860, 120, 230, (10, 9, 12))
    hb.oval(540, 820, 250, 260, (10, 9, 12))
    put(c, hb, amt=0.2)
    pins = Piece(13)
    for x0, x1, y1 in ((380, 230, 480), (700, 860, 470), (620, 700, 420)):
        pins.line([(x0, 640), (x1, y1)], (228, 214, 170), 6)
        pins.oval(x1, y1, 14, 14, (228, 214, 170))
    for k in range(4): pins.line([(860, 470), (860 + k * 8 - 12, 540 + k * 16)], (200, 186, 150), 2)
    put(c, pins, rim=3, amt=0.2)
    k = Piece(14)                                                  # the white kimono, layered collar, red under-collar
    k.poly([(100, 1960), (160, 1420), (400, 1270), (680, 1270), (920, 1420), (980, 1960)], WHITE_K)
    k.poly([(420, 1270), (540, 1520), (660, 1270), (620, 1270), (540, 1440), (460, 1270)], (150, 26, 34))
    k.line([(400, 1270), (540, 1600)], (120, 118, 112), 3); k.line([(680, 1270), (540, 1600)], (120, 118, 112), 3)
    put(c, k, amt=0.3, shade=radial(300, 1300, 1100, 1.05, 0.55))
    nk = Piece(15); nk.poly([(470, 1100), (610, 1100), (620, 1300), (460, 1300)], SKIN_PALE); put(c, nk, rim=4, shade=radial(540, 1100, 260, 0.8, 0.5))
    fa = Piece(16); fa.oval(540, 900, 190, 250, SKIN_PALE, 1.6)  # THE FACE: plain paper, nothing on it
    yy, xx = np.mgrid[0:H, 0:W]
    egg = 1.08 - 0.42 * np.clip(np.hypot((xx - 500) / 230, (yy - 860) / 300), 0, 1) ** 2.2        # rounded, lit from the moon
    put(c, fa, rim=5, amt=0.12, density=0.6, ink=2, shade=egg.astype(np.float32))
    hf = Piece(17)                                                 # hair framing the face
    hf.poly([(350, 700), (540, 640), (730, 700), (720, 760), (540, 700), (360, 760)], (10, 9, 12))
    hf.poly([(350, 720), (380, 720), (370, 1000), (330, 980)], (10, 9, 12)); hf.poly([(700, 720), (730, 720), (750, 980), (712, 1000)], (10, 9, 12))
    put(c, hf, rim=3, amt=0.2)
    hd = Piece(18)                                                 # her hand, halfway down the face, the sleeve hanging off it
    hd.poly([(610, 1100), (700, 1080), (900, 1300), (960, 1700), (760, 1720), (700, 1400)], (190, 188, 178))
    for i, (x, y) in enumerate(((560, 990), (590, 975), (620, 970), (650, 980))):
        hd.poly([(x, y), (x + 26, y - 4), (x + 40, y + 120), (x + 12, y + 126)], SKIN_PALE, 1.2)
    hd.poly([(560, 1090), (690, 1080), (700, 1140), (570, 1150)], SKIN_PALE)
    put(c, hd, amt=0.28, shade=radial(560, 1000, 500, 1.0, 0.6))
    return finish(c, 'b_noface')


# ---------------------------------------------------------------- C: the soba stall. "Was it like this?"
def frame_c():
    c = sky((10, 10, 18), (22, 18, 24), 21)
    st = Piece(22)                                                 # the stall: roof, posts, counter
    st.poly([(80, 760), (1000, 760), (940, 640), (140, 640)], (40, 28, 22))
    st.poly([(130, 760), (162, 760), (162, 1500), (130, 1500)], (46, 32, 24)); st.poly([(918, 760), (950, 760), (950, 1500), (918, 1500)], (46, 32, 24))
    st.poly([(60, 1380), (1020, 1380), (1020, 1520), (60, 1520)], (70, 46, 30))
    for x in range(80, 1020, 60): st.line([(x, 1384), (x, 1516)], (44, 28, 18), 2)
    put(c, st, shade=radial(300, 880, 900, 1.2, 0.45))
    s = Piece(23)                                                  # the seller, turned to her, hand coming down his face
    s.poly([(420, 1390), (880, 1390), (860, 1130), (780, 1040), (560, 1040), (470, 1120)], (52, 56, 70))   # happi coat
    s.oval(660, 900, 120, 150, SKIN_PALE, 1.5)                     # smooth face
    s.poly([(536, 830), (786, 830), (780, 862), (540, 862)], (220, 214, 200))                    # headband
    s.poly([(540, 760), (780, 760), (786, 836), (536, 836)], (40, 38, 40))                       # grey cropped hair
    s.poly([(760, 1060), (820, 1010), (840, 1060), (790, 1120)], (52, 56, 70))
    for i, x in enumerate((700, 728, 756)):
        s.poly([(x, 940), (x + 22, 936), (x + 30, 1040), (x + 8, 1044)], SKIN_PALE, 1.0)
    put(c, s, amt=0.3, shade=radial(400, 860, 700, 1.25, 0.4))
    st2 = Piece(24); st2.oval(560, 1380, 150, 34, (30, 30, 34)); st2.poly([(410, 1380), (710, 1380), (690, 1300), (430, 1300)], (34, 34, 38))
    put(c, st2)
    for i in range(6):                                             # steam
        p = Piece(60 + i); r = rng(600 + i); x = 520 + i * 18
        p.line([(x + math.sin(k * 0.9 + i) * 20, 1290 - k * 50) for k in range(7)], (120, 110, 100), 5); put(c, p, rim=0, ink=0, shadow=None, amt=0.2)
    ln = Piece(25)                                                 # the paper lantern, the only warm colour
    ln.line([(300, 760), (300, 820)], (20, 16, 14), 4)
    ln.oval(300, 960, 120, 150, (214, 120, 54)); ln.poly([(220, 812), (380, 812), (380, 836), (220, 836)], (26, 20, 16))
    ln.poly([(220, 1086), (380, 1086), (380, 1110), (220, 1110)], (26, 20, 16))
    for k in range(-3, 4): ln.line([(300 - 118 * math.cos(k * 0.42) , 960 + k * 40), (300 + 118 * math.cos(k * 0.42), 960 + k * 40)], (170, 80, 36), 2)
    put(c, ln, amt=0.25)
    try:
        f = ImageFont.truetype('C:/Windows/Fonts/msmincho.ttc', 96); d = ImageDraw.Draw(c)
        d.text((300, 905), '蕎', font=f, fill=(30, 14, 10), anchor='mm'); d.text((300, 1012), '麦', font=f, fill=(30, 14, 10), anchor='mm')
    except OSError: pass
    glow(c, 300, 960, 330, (255, 150, 70), 0.55)
    return finish(c, 'c_stall', 0.85)


# ---------------------------------------------------------------- D: Haru at the counter, lit from below by the lantern
def frame_d():
    c = sky((12, 10, 14), (40, 22, 16), 31); glow(c, 540, 1900, 700, (255, 140, 60), 0.5)
    up = radial(540, 1600, 1100, 1.25, 0.35)                     # light from below
    hb = Piece(32); hb.poly([(230, 700), (850, 700), (900, 1700), (180, 1700)], (12, 10, 12)); put(c, hb, amt=0.2)
    hd = Piece(33)                                                 # the yellow hoodie
    hd.poly([(60, 1960), (120, 1500), (330, 1360), (750, 1360), (960, 1500), (1020, 1960)], (196, 150, 34))
    hd.line([(470, 1400), (450, 1640)], (60, 40, 10), 5); hd.line([(610, 1400), (630, 1640)], (60, 40, 10), 5)
    put(c, hd, amt=0.35, shade=up)
    fc = Piece(34)                                                 # her face
    fc.poly([(350, 760), (730, 760), (750, 960), (700, 1140), (600, 1250), (480, 1250), (380, 1140), (330, 960)], (226, 192, 166))
    fc.poly([(470, 1240), (610, 1240), (620, 1380), (460, 1380)], (210, 176, 150))
    put(c, fc, amt=0.25, shade=up * radial(540, 1250, 600, 1.0, 0.75))
    ft = Piece(35); d = ft                                         # the features: Yami Shibai eyes, wide, small irises
    for cx in (450, 630):
        d.oval(cx, 960, 64, 36, (236, 230, 216), 1.0); d.oval(cx + (6 if cx < 540 else -6), 962, 13, 13, INK, 0.6)
        d.line([(cx - 72, 958), (cx - 40, 928), (cx + 10, 920), (cx + 66, 934), (cx + 76, 952)], INK, 7)       # upper lid
        d.line([(cx - 56, 990), (cx + 56, 992)], (120, 80, 70), 2)                                         # lower lid
        d.line([(cx - 60, 1012), (cx + 50, 1018)], (150, 100, 90), 2)                                      # tired bag
        d.line([(cx - 70, 870 if cx < 540 else 846), (cx + 60, 846 if cx < 540 else 870)], (22, 16, 16), 8)  # brows up
    d.line([(548, 1000), (560, 1080), (536, 1090)], (130, 86, 70), 3)                                       # nose
    d.oval(540, 1170, 50, 34, (40, 14, 16), 1.0); d.poly([(500, 1150), (580, 1150), (576, 1162), (504, 1162)], (220, 210, 196))
    d.line([(720, 900), (730, 940)], (200, 220, 230), 4)                                                    # sweat
    put(c, ft, rim=0, ink=0, shadow=None, amt=0.15)
    bg = Piece(36)                                                 # bangs, ragged, over the brows
    bg.poly([(330, 900), (350, 700), (540, 640), (730, 700), (752, 900), (700, 820), (670, 880), (620, 800), (580, 870), (520, 790), (470, 880), (420, 810), (380, 900)], (12, 10, 12))
    put(c, bg, amt=0.2)
    return finish(c, 'd_haru', 0.8)


ims = [frame_a(), frame_b(), frame_c(), frame_d()]
sheet = Image.new('RGB', (4 * 540 + 50, 960 + 20), (8, 8, 8))
for i, im in enumerate(ims): sheet.paste(im.resize((540, 960), Image.LANCZOS), (10 + i * 550, 10))
sheet.save(os.path.join(OUT, 'sheet.jpg'), quality=90); print('sheet')
