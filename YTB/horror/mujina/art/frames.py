"""Style frames for "Mujina" with the paper.py painter.
  python frames.py [b d ...]   ->  out/<frame>.png and out/sheet.jpg"""
import os, sys, math
import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter
from paper import Layer, put, background, glow, finish, R, INK, W, H, SS

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True)
WHITE = (214, 212, 204)          # the wedding kimono in moonlight
SKIN_G = (226, 222, 208)         # the ghost's skin: plain paper
HAIR = (16, 14, 18)
SKIN_H = (230, 190, 160)         # Haru's skin
YEL = (200, 154, 40)             # Haru's hoodie
MOON_RIM = (140, 140, 140)
COOL = (0.58, 0.6, 0.74)


def mirror(P, cx=540): return [(2 * cx - x, y) for x, y in P]


# ------------------------------------------------------------------ B: she lowers her sleeve. No face.
def frame_b():
    cv = background((12, 14, 28), (30, 32, 52), 11)
    glow(cv, 120, 260, 420, (120, 130, 180), 0.45)
    w = Layer(12)
    for i in range(30):
        r = R(400 + i); x0 = r.uniform(-40, 1120)
        w.stroke([(x0 + math.sin(k * 0.6 + i) * 16, -40 + k * 150) for k in range(11)], r.uniform(2, 5), (34, 40, 64))
    put(cv, w, cut=False, wash=0, pool=0)

    k = Layer(13)                                                   # shiromuku: the white wedding kimono
    k.fill([(40, 1960), (70, 1490), (230, 1280), (420, 1170), (660, 1170), (850, 1280), (1010, 1490), (1040, 1960)], WHITE)
    k.fill([(452, 1166), (540, 1380), (628, 1166), (598, 1166), (540, 1310), (482, 1166)], (150, 30, 38), smooth=False)
    k.fill([(482, 1166), (540, 1310), (598, 1166)], (200, 196, 186), smooth=False)
    for a, b in (((420, 1172), (540, 1470)), ((660, 1172), (560, 1420))): k.stroke([a, b], 3, (110, 108, 110))
    for p in ([(240, 1310), (220, 1510), (240, 1900)], [(330, 1240), (300, 1510)], [(150, 1610), (180, 1960)],
              [(820, 1290), (860, 1550)], [(900, 1410), (930, 1900)]):
        k.stroke(p, 2.2, (130, 128, 132))
    k.shade([(560, 1170), (700, 1180), (900, 1310), (1040, 1610), (1040, 1960), (620, 1960)], COOL, 70)
    k.hatch([(700, 1210), (900, 1330), (1020, 1610), (1020, 1960), (760, 1960)], angle=-1.0, gap=8, strength=0.22)
    k.shade(oval=(540, 1200, 160, 60), k=(0.5, 0.5, 0.62), blur=26)
    put(cv, k, rim_rgb=MOON_RIM)

    n = Layer(14)                                                   # the neck
    n.fill([(488, 1040), (592, 1040), (604, 1182), (476, 1182)], SKIN_G, smooth=False)
    n.shade(oval=(540, 1070, 100, 70), k=(0.5, 0.5, 0.62), blur=26); n.shade([(560, 1040), (604, 1040), (604, 1182), (570, 1182)], COOL, 14, smooth=False)
    put(cv, n, rim_rgb=MOON_RIM)

    hb = Layer(15)                                                  # hair behind: side wings, the bun
    hb.oval(372, 830, 120, 170, HAIR); hb.oval(708, 830, 120, 170, HAIR)
    hb.fill([(380, 720), (400, 560), (540, 470), (680, 560), (700, 720)], HAIR); hb.oval(540, 470, 200, 105, HAIR)
    for i in range(7):                                              # blue moonlit sheen on the lacquered hair
        hb.stroke([(300 + i * 8, 700 + i * 14), (275 + i * 6, 830), (300 + i * 8, 960 - i * 12)], 2.4, (62, 68, 96))
        hb.stroke([(400 + i * 22, 420 + i * 2), (540, 380 + i * 6), (680 - i * 22, 420 + i * 2)], 2.0, (58, 62, 90))
    put(cv, hb, rim_rgb=MOON_RIM)

    f = Layer(16)                                                   # THE FACE: an egg of plain paper
    FACE = [(540, 640), (640, 668), (692, 760), (694, 880), (664, 1000), (606, 1072), (540, 1094), (474, 1072), (416, 1000),
            (386, 880), (388, 760), (440, 668)]
    f.fill(FACE, SKIN_G)
    f.shade([(590, 650), (700, 770), (700, 900), (660, 1030), (540, 1100), (610, 960), (630, 820)], (0.42, 0.44, 0.58), 40)
    f.shade(oval=(540, 655, 175, 55), k=(0.55, 0.55, 0.66), blur=26)
    for x in (478, 602): f.shade(oval=(x, 852, 44, 20), k=(0.9, 0.9, 0.95), blur=16)   # where the eyes should be
    f.shade(oval=(552, 940, 16, 36), k=(0.94, 0.94, 0.97), blur=14)
    f.light(oval=(450, 860, 70, 170), k=(1.1, 1.1, 1.15), blur=44)
    f.hatch([(630, 700), (700, 780), (700, 900), (664, 1010), (610, 1070), (640, 900)], angle=-1.05, gap=6, strength=0.3)
    put(cv, f, rim_rgb=(170, 168, 160))

    hf = Layer(17)                                                  # front hair over the forehead and down the cheeks
    hf.oval(540, 668, 176, 46, HAIR)
    hf.fill([(386, 690), (420, 690), (404, 860), (380, 960), (350, 860)], HAIR)
    hf.fill(mirror([(386, 690), (420, 690), (404, 860), (380, 960), (350, 860)]), HAIR)
    for i in range(5): hf.stroke([(380 + i * 30, 640), (540, 610 + i * 4), (700 - i * 30, 640)], 2.0, (60, 64, 92))
    put(cv, hf, rim_rgb=MOON_RIM)

    t = Layer(18)                                                   # tsunokakushi: the bride's white hood band
    t.fill([(352, 690), (372, 612), (450, 566), (540, 552), (630, 566), (708, 612), (728, 690), (690, 664), (540, 640), (390, 664)], WHITE)
    for i in range(4): t.stroke([(390, 640 + i * 10), (540, 590 + i * 12), (690, 640 + i * 10)], 1.5, (150, 148, 150))
    t.shade([(560, 556), (708, 612), (728, 690), (620, 640)], COOL, 24); t.vgrad(552, 690, (1.05, 1.05, 1.08), (0.8, 0.8, 0.9))
    put(cv, t, rim_rgb=MOON_RIM)

    p = Layer(19)                                                   # tortoiseshell comb and pins, a dangling kanzashi
    for a, b in (((440, 470), (280, 380)), ((640, 470), (800, 372))):
        p.stroke([a, b], 6, (176, 146, 84), taper=False); p.oval(b[0], b[1], 14, 14, (196, 162, 90))
    for j in range(5): p.stroke([(800, 386), (790 + j * 6, 470 + j * 10), (786 + j * 7, 540 + j * 14)], 1.8, (190, 160, 96))
    put(cv, p, rim_rgb=MOON_RIM)

    h = Layer(20)                                                   # her hand halfway down her face, the sleeve sliding off
    h.fill([(690, 1170), (790, 1120), (930, 1330), (1010, 1650), (1030, 1960), (740, 1960), (700, 1520)], WHITE)
    h.stroke([(790, 1130), (900, 1400), (960, 1960)], 2.2, (120, 118, 122))
    h.shade([(800, 1130), (930, 1330), (1010, 1650), (1030, 1960), (900, 1960), (880, 1500)], COOL, 40)
    h.fill([(640, 1100), (712, 1068), (760, 1170), (690, 1214)], SKIN_G)
    h.fill([(598, 1000), (700, 986), (724, 1096), (650, 1132), (600, 1090)], SKIN_G)
    for x0, tip, r0 in ((612, (588, 870), 15), (640, (628, 846), 15), (668, (666, 856), 14), (694, (700, 884), 12)):
        h.capsule((x0, 1010), tip, r0, r0 - 3, SKIN_G)
    h.capsule((606, 1080), (566, 1004), 16, 12, SKIN_G)
    for x0, tip in ((626, (608, 870)), (654, (648, 852)), (682, (684, 870))): h.stroke([(x0, 1006), tip], 1.6, (120, 116, 110))
    h.stroke([(598, 1000), (620, 1040), (640, 1100)], 1.6, (120, 116, 110))
    h.shade([(600, 1040), (720, 1030), (724, 1100), (650, 1132)], COOL, 18)
    h.light(oval=(620, 900, 50, 60), k=(1.08, 1.08, 1.12), blur=20)
    put(cv, h, rim_rgb=(170, 168, 160))
    return finish(cv, os.path.join(OUT, 'b_noface.png'), vig=0.75)


# ------------------------------------------------------------------ D: Haru at the counter, lantern light from below
def frame_d():
    cv = background((8, 7, 9), (64, 32, 16), 31)
    glow(cv, 200, 1900, 620, (255, 140, 60), 0.5)
    up = dict(y0=640, y1=1300)
    hb = Layer(32)                                                  # her long hair, behind
    hb.fill([(330, 700), (400, 560), (540, 520), (680, 560), (750, 700), (790, 1100), (830, 1520), (250, 1520), (290, 1100)], HAIR)
    for i in range(9):
        hb.stroke([(330 + i * 4, 900), (300 + i * 3, 1200), (280 + i * 6, 1500)], 2.0, (70, 46, 34))
        hb.stroke([(750 - i * 4, 900), (780 - i * 3, 1200), (800 - i * 6, 1500)], 2.0, (70, 46, 34))
    put(cv, hb, rim_rgb=(120, 90, 70))

    hd = Layer(33)                                                  # the yellow hoodie
    hd.fill([(30, 1960), (70, 1480), (240, 1340), (420, 1286), (660, 1286), (840, 1340), (1010, 1480), (1050, 1960)], YEL)
    hd.fill([(330, 1300), (380, 1220), (540, 1200), (700, 1220), (750, 1300), (660, 1320), (540, 1302), (420, 1320)], (176, 132, 32))
    for x0, x1 in ((488, 470), (592, 612)):
        hd.stroke([(x0, 1420), (x0 - 6, 1560), (x1, 1700)], 4, (236, 220, 180)); hd.fill([(x1 - 7, 1696), (x1 + 7, 1696), (x1 + 6, 1740), (x1 - 6, 1740)], (120, 110, 100), smooth=False)
    for p in ([(240, 1350), (200, 1590), (210, 1960)], [(840, 1350), (880, 1590), (870, 1960)], [(380, 1390), (400, 1690)],
              [(700, 1390), (690, 1690)], [(330, 1306), (540, 1340), (750, 1306)]):
        hd.stroke(p, 2.6, (120, 84, 18))
    hd.vgrad(1270, 1960, (0.55, 0.5, 0.48), (1.15, 1.05, 0.9))
    hd.hatch([(30, 1490), (240, 1350), (320, 1390), (200, 1960), (30, 1960)], angle=-0.7, gap=8, strength=0.18)
    put(cv, hd, rim_rgb=(130, 104, 70))

    nk = Layer(34)
    nk.fill([(458, 1150), (622, 1150), (640, 1300), (440, 1300)], SKIN_H, smooth=False)
    nk.vgrad(1150, 1290, (1.12, 1.02, 0.92), (0.8, 0.7, 0.66))
    put(cv, nk, rim_rgb=(130, 104, 70))

    fc = Layer(35)                                                  # her face
    FACE = [(400, 700), (540, 640), (680, 700), (705, 850), (700, 980), (670, 1090), (615, 1170), (540, 1200), (465, 1170),
            (410, 1090), (380, 980), (375, 850)]
    fc.fill(FACE, SKIN_H)
    fc.vgrad(680, 1180, (0.42, 0.36, 0.38), (1.16, 1.05, 0.94))      # lit from below: dark brow, bright jaw
    fc.shade(oval=(470, 880, 70, 46), k=(0.8, 0.72, 0.72), blur=18); fc.shade(oval=(610, 880, 70, 46), k=(0.8, 0.72, 0.72), blur=18)
    fc.shade([(660, 760), (705, 850), (700, 980), (670, 1090), (640, 1000), (650, 860)], (0.7, 0.62, 0.62), 26)
    fc.shade([(380, 760), (375, 850), (380, 980), (410, 1090), (430, 990), (420, 860)], (0.75, 0.66, 0.66), 26)
    fc.hatch([(640, 1000), (690, 940), (690, 1060), (650, 1110)], angle=-0.9, gap=5, strength=0.34)
    fc.hatch([(400, 940), (440, 1000), (440, 1100), (400, 1060)], angle=-0.9, gap=5, strength=0.3)
    fc.light(oval=(540, 1150, 90, 40), k=(1.1, 1.06, 1.0), blur=20)
    put(cv, fc, rim_rgb=(130, 104, 70))

    ft = Layer(36)                                                  # features: wide eyes, small irises, raised brows
    for s in (-1, 1):
        cx = 540 + s * 70; ix = cx - s * 6
        eye = [(cx - 52, 902), (cx - 28, 878), (cx, 870), (cx + 28, 876), (cx + 52, 898), (cx + 28, 920), (cx, 926), (cx - 28, 920)]
        ft.fill(eye, (238, 232, 222))
        ft.shade(oval=(cx, 878, 52, 12), k=(0.78, 0.76, 0.8), blur=6)
        ft.oval(ix, 898, 17, 17, (70, 42, 30)); ft.oval(ix, 898, 8, 8, (10, 8, 8)); ft.dot(ix - 5, 892, 3.5, (250, 246, 240))
        ft.stroke([(cx - 56, 904), (cx - 30, 876), (cx, 866), (cx + 30, 872), (cx + 56, 894), (cx + 64, 890)][::s], 6.5)
        ft.stroke([(cx - 50, 870), (cx - 20, 852), (cx + 22, 850), (cx + 50, 864)][::s], 2.0, (130, 86, 72))   # crease
        ft.stroke([(cx - 44, 918), (cx, 928), (cx + 44, 918)], 1.8, (120, 78, 66))                          # lower lid
        ft.stroke([(cx - 40, 946), (cx, 952), (cx + 36, 944)], 1.6, (170, 120, 104))                        # tired bag
        ft.stroke([(540 + s * 112, 832), (540 + s * 70, 818), (540 + s * 26, 796)], 7, (26, 18, 18))        # brows, inner raised
    ft.stroke([(548, 900), (552, 960), (560, 1000)], 2.0, (150, 100, 86))
    ft.stroke([(520, 1016), (530, 1024)], 2.4, (110, 66, 58), taper=False); ft.stroke([(560, 1024), (570, 1016)], 2.4, (110, 66, 58), taper=False)
    ft.fill([(500, 1086), (540, 1076), (582, 1086), (588, 1114), (540, 1134), (494, 1114)], (54, 20, 22))
    ft.fill([(504, 1088), (540, 1080), (578, 1088), (576, 1098), (504, 1098)], (226, 216, 204), smooth=False)
    ft.stroke([(494, 1086), (520, 1078), (540, 1082), (560, 1078), (588, 1086)], 2.4, (120, 60, 56))
    ft.stroke([(504, 1136), (540, 1146), (578, 1136)], 2.0, (170, 104, 96))
    ft.oval(694, 860, 6, 9, (236, 230, 220))
    put(cv, ft, cut=False, wash=0.04, pool=0)

    bg = Layer(37)                                                  # ragged bangs and the hair down her cheeks
    bg.fill([(366, 900), (380, 700), (450, 618), (540, 598), (630, 618), (700, 700), (714, 900), (690, 808), (668, 860), (640, 790),
             (604, 846), (574, 778), (540, 836), (506, 778), (476, 846), (440, 790), (412, 860), (390, 808)], HAIR, smooth=False)
    bg.fill([(368, 800), (398, 800), (400, 1000), (392, 1200), (330, 1300), (350, 1000)], HAIR)
    bg.fill(mirror([(368, 800), (398, 800), (400, 1000), (392, 1200), (330, 1300), (350, 1000)]), HAIR)
    for i in range(10): bg.stroke([(400 + i * 30, 640 + abs(i - 4.5) * 8), (390 + i * 32, 760), (392 + i * 31, 830)], 1.6, (74, 50, 40))
    put(cv, bg, rim_rgb=(130, 104, 70))
    return finish(cv, os.path.join(OUT, 'd_haru.png'), vig=0.75, sepia=0.08)


# ------------------------------------------------------------------ A: the slope, the girl by the moat, Haru behind
def frame_a():
    cv = background((14, 16, 32), (36, 38, 60), 1)
    glow(cv, 780, 330, 260, (150, 160, 210), 0.55)
    m = Layer(2); m.oval(780, 330, 96, 96, (222, 216, 190)); m.shade(oval=(820, 350, 50, 30), k=(0.86, 0.86, 0.9), blur=20)
    put(cv, m, rim=1.6, rim_rgb=(200, 196, 180))
    for i, (x, y, L) in enumerate(((260, 430, 520), (720, 520, 440), (330, 640, 600))):   # scalloped cloud bands
        c = Layer(60 + i); r = R(90 + i); n = int(L / 46)
        top = [(x - L / 2 + k * L / n, y - r.uniform(24, 44) - 18 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        c.fill(top + [(x + L / 2 + 30, y + 10), (x + L / 2 - 60, y + 26), (x - L / 2 + 40, y + 24), (x - L / 2 - 30, y + 8)], (40, 44, 70))
        for k in range(n + 1):                                        # the curled lobes along the top
            px, py = top[k]; rr = r.uniform(26, 40); c.oval(px, py + 6, rr, rr * 0.8, (44, 48, 76))
            c.stroke([(px - rr * 0.8, py + 8), (px - rr * 0.3, py - rr * 0.55), (px + rr * 0.4, py - rr * 0.5), (px + rr * 0.6, py)], 2.0, (110, 116, 156))
        c.vgrad(y - 80, y + 30, (1.35, 1.35, 1.4), (0.75, 0.75, 0.82))
        put(cv, c, rim_rgb=(74, 78, 108), shadow=(3, 5))
    w = Layer(3)                                                    # the garden wall up the slope, tiled top
    w.fill([(600, 850), (1080, 570), (1080, 1540), (640, 1020)], (86, 84, 92), smooth=False)
    w.fill([(578, 850), (1080, 530), (1080, 630), (606, 884)], (24, 24, 32), smooth=False)
    for i in range(34):                                             # roof tiles on the wall cap
        x = 590 + i * 15; y = 852 - (x - 580) * 0.636
        w.stroke([(x, y + 26), (x + 2, y - 6)], 3, (58, 60, 78), taper=False)
    w.stroke([(578, 850), (1080, 530)], 3, (96, 100, 130), taper=False)
    w.vgrad(600, 1540, (0.7, 0.7, 0.8), (0.4, 0.4, 0.5))
    for i in range(6): w.stroke([(700 + i * 70, 960 - i * 40), (700 + i * 70, 1100 + i * 70)], 2, (60, 58, 66))
    w.hatch([(600, 880), (1080, 620), (1080, 1540), (640, 1020)], angle=-0.4, gap=9, strength=0.2, blur=4)
    put(cv, w, rim_rgb=(80, 80, 92))
    rd = Layer(4); rd.fill([(500, 850), (612, 856), (1080, 1540), (1080, 1960), (190, 1960)], (70, 66, 70), smooth=False)
    rd.vgrad(850, 1960, (0.6, 0.6, 0.7), (1.0, 1.0, 1.0))
    for i in range(60):
        r = R(70 + i); y = r.uniform(900, 1900); x = r.uniform(520 - (y - 850) * 0.3, 640 + (y - 850) * 0.42)
        rd.stroke([(x, y), (x + r.uniform(10, 30) * (y / 1000), y + r.uniform(-2, 2))], 1.6, (46, 44, 50))
    put(cv, rd, rim_rgb=(80, 80, 92))
    mo = Layer(5); mo.fill([(-20, 900), (500, 846), (190, 1960), (-20, 1960)], (16, 20, 38), smooth=False)
    for i in range(30):
        r = R(50 + i); y = 950 + i * 32; x = r.uniform(20, 300 - i * 6)
        mo.stroke([(x, y), (x + r.uniform(30, 90), y + r.uniform(-3, 3))], 2.2, (96, 104, 140))
    mo.stroke([(500, 846), (190, 1960)], 4, (52, 54, 66), taper=False)
    put(cv, mo, rim_rgb=(70, 72, 96))
    wl = Layer(6)                                                   # the willow: bent trunk, long hanging threads
    wl.fill([(110, 1260), (128, 1000), (150, 820), (190, 640), (226, 560), (246, 572), (214, 700), (186, 880), (176, 1060), (178, 1262)], (26, 24, 26))
    for a in ((210, 610, 60, 520), (190, 680, 380, 560), (170, 760, -30, 640), (220, 590, 330, 500)):
        wl.stroke([(a[0], a[1]), ((a[0] + a[2]) / 2, a[3] - 40), (a[2], a[3])], 7, (26, 24, 26))
    for i in range(90):
        r = R(200 + i); x0 = r.uniform(-30, 420); y0 = 520 + abs(x0 - 200) * 0.25 + r.uniform(-20, 30); L = r.uniform(300, 640)
        pts = [(x0 + math.sin(k * 0.35 + i * 0.7) * 10 + k * 3, y0 + k * L / 10) for k in range(11)]
        wl.stroke(pts, r.uniform(1.2, 2.4), (30, 44, 42))
        for k in range(2, 11, 2):                                     # leaves along the thread
            px, py = pts[k]; wl.stroke([(px, py), (px + r.uniform(-1, 1) * 6, py + 16)], 3.0, (40, 60, 56))
    put(cv, wl, cut=False)
    g = Layer(7)                                                    # the girl, crouched, sleeve to her face
    g.fill([(300, 1340), (514, 1340), (504, 1236), (474, 1156), (420, 1130), (360, 1134), (320, 1192)], WHITE)
    g.fill([(470, 1150), (522, 1118), (552, 1250), (510, 1292)], (196, 194, 186))
    g.fill([(388, 1132), (428, 1130), (424, 1150), (392, 1152)], (150, 30, 38), smooth=False)
    g.oval(408, 1088, 50, 44, HAIR); g.oval(408, 1036, 40, 28, HAIR)
    g.fill([(356, 1060), (408, 1030), (460, 1060), (450, 1076), (408, 1052), (366, 1076)], WHITE)
    g.stroke([(330, 1300), (500, 1300)], 2, (140, 138, 136)); g.stroke([(420, 1150), (440, 1330)], 2, (140, 138, 136))
    g.shade([(420, 1140), (504, 1236), (514, 1340), (440, 1340)], COOL, 20)
    put(cv, g, rim_rgb=MOON_RIM)
    h = Layer(8)                                                    # Haru from behind
    h.capsule((728, 1530), (726, 1690), 18, 15, (34, 36, 50)); h.capsule((788, 1530), (792, 1690), 18, 15, (34, 36, 50))
    h.fill([(706, 1690), (744, 1690), (748, 1712), (700, 1712)], (20, 18, 20), smooth=False); h.fill([(774, 1690), (812, 1690), (818, 1712), (770, 1712)], (20, 18, 20), smooth=False)
    h.fill([(688, 1540), (832, 1540), (840, 1320), (800, 1262), (720, 1262), (680, 1320)], YEL)
    h.oval(760, 1214, 50, 56, HAIR); h.fill([(712, 1220), (808, 1220), (818, 1440), (760, 1460), (702, 1440)], HAIR)
    h.stroke([(696, 1540), (824, 1540)], 4, (130, 96, 20))
    h.vgrad(1200, 1720, (0.7, 0.7, 0.8), (0.5, 0.5, 0.6))
    put(cv, h, rim_rgb=MOON_RIM)
    f = Layer(9)
    for i in range(70):
        r = R(300 + i); x = r.uniform(-20, 1100) if i % 3 else r.uniform(-20, 260)
        f.stroke([(x, 1960), (x + r.normal(0, 26), 1960 - r.uniform(60, 240))], r.uniform(3, 7), (6, 6, 8))
    put(cv, f, cut=False)
    return finish(cv, os.path.join(OUT, 'a_slope.png'), vig=0.7)


# ------------------------------------------------------------------ C: the soba stall. "Was it like this?"
def frame_c():
    cv = background((8, 8, 14), (24, 18, 22), 21)
    st = Layer(22)
    st.fill([(60, 770), (1020, 770), (960, 640), (120, 640)], (50, 34, 26), smooth=False)
    for i in range(12): st.stroke([(130 + i * 70, 646), (90 + i * 76, 766)], 2, (30, 20, 16))
    st.fill([(120, 770), (156, 770), (156, 1520), (120, 1520)], (58, 40, 28), smooth=False)
    st.fill([(924, 770), (960, 770), (960, 1520), (924, 1520)], (58, 40, 28), smooth=False)
    st.fill([(50, 1380), (1030, 1380), (1030, 1530), (50, 1530)], (84, 56, 36), smooth=False)
    for x in range(80, 1030, 70): st.stroke([(x, 1386), (x, 1524)], 2, (52, 34, 22), taper=False)
    for i in range(3):                                              # noren curtain panels
        x = 380 + i * 190; st.fill([(x, 772), (x + 180, 772), (x + 180, 900), (x, 900)], (40, 46, 70), smooth=False)
    st.light(oval=(300, 960, 330, 420), k=(1.6, 1.25, 1.0), blur=80)
    st.vgrad(640, 1530, (0.6, 0.55, 0.55), (0.9, 0.8, 0.75))
    put(cv, st, rim_rgb=(110, 80, 60))
    s = Layer(23)                                                   # the seller, turned to her, hand coming down his face
    s.fill([(420, 1390), (880, 1390), (870, 1140), (790, 1046), (560, 1046), (470, 1120)], (54, 58, 74))
    s.stroke([(600, 1050), (660, 1240), (640, 1390)], 2.4, (30, 32, 44)); s.stroke([(740, 1050), (690, 1240)], 2.4, (30, 32, 44))
    s.fill([(600, 1000), (720, 1000), (728, 1060), (592, 1060)], SKIN_G, smooth=False)
    s.fill([(660, 750), (740, 770), (782, 860), (780, 960), (740, 1030), (660, 1056), (584, 1030), (544, 960), (540, 860), (582, 770)], SKIN_G)
    s.shade([(700, 760), (782, 860), (780, 960), (740, 1030), (680, 1050), (720, 900)], (0.55, 0.5, 0.56), 30)
    s.light(oval=(570, 900, 60, 120), k=(1.2, 1.08, 0.94), blur=40)
    s.fill([(540, 820), (782, 820), (784, 856), (538, 856)], (220, 214, 200), smooth=False)
    s.fill([(544, 820), (566, 760), (660, 736), (756, 760), (780, 820)], (52, 50, 52))
    for i in range(8): s.stroke([(560 + i * 28, 752), (556 + i * 28, 818)], 1.4, (110, 108, 110))
    s.fill([(770, 1080), (840, 1010), (870, 1070), (810, 1140)], (54, 58, 74))
    for x0, tip, r0 in ((772, (748, 900), 14), (796, (782, 880), 14), (818, (816, 892), 13)): s.capsule((x0, 1010), tip, r0, r0 - 3, SKIN_G)
    s.fill([(760, 1000), (840, 990), (850, 1050), (790, 1060)], SKIN_G)
    put(cv, s, rim_rgb=(110, 80, 60))
    pot = Layer(24); pot.oval(560, 1380, 150, 34, (34, 34, 38)); pot.fill([(410, 1380), (710, 1380), (690, 1300), (430, 1300)], (40, 40, 44), smooth=False)
    pot.light(oval=(450, 1340, 90, 60), k=(1.6, 1.3, 1.1), blur=30)
    put(cv, pot, rim_rgb=(110, 80, 60))
    sm = np.zeros((H * SS, W * SS), np.float32)                     # steam: soft drifting veils, not lines
    for i in range(5):
        st_im = Image.new('L', (W * SS, H * SS), 0); dd = ImageDraw.Draw(st_im)
        for k in range(14):
            x = 500 + i * 30 + math.sin(k * 0.55 + i * 1.3) * (20 + k * 4); y = 1300 - k * 34; r = (16 + k * 2.4) * SS
            dd.ellipse((x * SS - r, y * SS - r, x * SS + r, y * SS + r), fill=int(90 - k * 5))
        sm += np.asarray(st_im.filter(ImageFilter.GaussianBlur(14 * SS)), np.float32) / 255
    sm = np.clip(sm, 0, 0.55)[..., None]; cv[:] = cv * (1 - sm) + np.array((150, 132, 116), np.float32) * sm
    ln = Layer(26)                                                  # the paper lantern
    ln.stroke([(300, 760), (300, 820)], 4, (20, 16, 14), taper=False)
    ln.oval(300, 966, 118, 148, (224, 128, 58))
    for k in range(-3, 4): ln.stroke([(300 - 116 * math.cos(k * 0.4), 966 + k * 40), (300, 966 + k * 40 + 8), (300 + 116 * math.cos(k * 0.4), 966 + k * 40)], 2, (180, 86, 40))
    ln.fill([(222, 812), (378, 812), (378, 836), (222, 836)], (26, 20, 16), smooth=False)
    ln.fill([(222, 1096), (378, 1096), (378, 1120), (222, 1120)], (26, 20, 16), smooth=False)
    ln.light(oval=(300, 966, 70, 100), k=(1.25, 1.2, 1.1), blur=40)
    put(cv, ln, rim_rgb=(160, 110, 70))
    glow(cv, 300, 960, 280, (255, 150, 70), 0.5)
    try:
        im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', 96 * SS)
        d.text((300 * SS, 912 * SS), '蕎', font=f, fill=(60, 20, 10, 235), anchor='mm'); d.text((300 * SS, 1024 * SS), '麦', font=f, fill=(60, 20, 10, 235), anchor='mm')
        im = im.filter(ImageFilter.GaussianBlur(1.2 * SS))
        a = np.asarray(im, np.float32); al = a[..., 3:] / 255; cv[:] = cv * (1 - al) + a[..., :3] * al
    except OSError: pass
    return finish(cv, os.path.join(OUT, 'c_stall.png'), vig=0.8)


FR = {'a': frame_a, 'b': frame_b, 'c': frame_c, 'd': frame_d}
for k in (sys.argv[1:] or 'abcd'): FR[k](); print(k)
ims = [Image.open(os.path.join(OUT, n)) for n in ('a_slope.png', 'b_noface.png', 'c_stall.png', 'd_haru.png') if os.path.exists(os.path.join(OUT, n))]
sheet = Image.new('RGB', (len(ims) * 550 + 10, 980), (8, 8, 8))
for i, im in enumerate(ims): sheet.paste(im.resize((540, 960), Image.LANCZOS), (10 + i * 550, 10))
sheet.save(os.path.join(OUT, 'sheet.jpg'), quality=90); print('sheet')
