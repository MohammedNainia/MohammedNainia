import sys, math
sys.path.insert(0, r'C:\Users\Legion\MohammedNainia\YTB\horror\mujina\art')
from paper import Layer, background, put, glow, finish, R
IVORY = (238, 232, 216); GOLD = (214, 174, 84); GOLD_D = (150, 110, 50); SKINL = (236, 214, 186); HAIRL = (222, 196, 140)
STEEL = (226, 232, 244); RUBY = (180, 60, 40)
CX = 540

cv = background((6, 8, 20), (34, 26, 30), 7)
st = Layer(1); rng = R(3)
for _ in range(140): st.dot(rng.uniform(0, 1080), rng.uniform(0, 1100), rng.uniform(1, 2.4), (200, 200, 220))
put(cv, st, cut=False, wash=0, pool=0)
glow(cv, CX, 640, 560, (255, 214, 150), 0.42)


def wing(lay, root, tip, k, drop):
    """One wing: a solid base, then three rows of overlapping feathers, longest at the tip."""
    n = 24
    def top(t): return (root[0] + (tip[0] - root[0]) * t, root[1] + (tip[1] - root[1]) * t - math.sin(t * math.pi) * 60)
    def end(t, scale):
        x, y = top(t); ln = drop * scale * (0.45 + 0.75 * t); return (x + k * ln * 0.18, y + ln)
    base = [top(i / 20) for i in range(21)] + [end(1 - i / 20, 0.92) for i in range(21)]
    lay.fill(base, (206, 182, 134))
    for scale, rgb, r0 in ((1.0, (214, 192, 146), 19), (0.62, (232, 216, 176), 19), (0.32, (246, 238, 212), 20)):
        for i in range(n):
            t = i / (n - 1)
            (x, y), (ex, ey) = top(t), end(t, scale)
            lay.capsule((x, y), (ex, ey), r0, 5, rgb)
            lay.stroke([(x, y + 6), (x + (ex - x) * 0.9, y + (ey - y) * 0.9)], 1.2, (176, 150, 104))


w = Layer(2)
for k in (-1, 1):
    wing(w, (CX + k * 40, 520), (CX + k * 520, 120), k, 200)      # the upper pair, raised
    wing(w, (CX + k * 40, 600), (CX + k * 500, 760), k, 170)      # the lower pair, spread down
put(cv, w, rim_rgb=(255, 236, 190), shadow=None, wash=0.03, pool=0.12)

h = Layer(3)                                                        # halo and the hair behind the head
for r, wd in ((96, 6), (84, 2)):
    h.stroke([(CX + r * math.cos(a / 40 * 2 * math.pi), 352 + r * math.sin(a / 40 * 2 * math.pi)) for a in range(41)], wd, GOLD, taper=False)
h.fill([(486, 330), (594, 330), (604, 420), (612, 476), (596, 462), (584, 486), (566, 440), (514, 440), (496, 486), (484, 462), (468, 476), (476, 420)], (200, 168, 104), smooth=False)
for dx in (-44, -36, 36, 44): h.stroke([(CX + dx * 0.9, 380), (CX + dx * 1.2, 470)], 1.6, (160, 126, 70))
put(cv, h, shadow=None, cut=False, wash=0.02, pool=0)

b = Layer(4)                                                        # robe, armour, arms
b.fill([(404, 1250), (436, 610), (478, 476), (602, 476), (644, 610), (676, 1250)], IVORY)
for x0, x1 in ((470, 440), (500, 486), (580, 594), (610, 640)):
    b.stroke([(x0, 700), (x1, 1240)], 2.2, (196, 186, 166))
b.stroke([(404, 1244), (676, 1244)], 8, GOLD, taper=False)
b.fill([(CX - 10, 430), (CX + 10, 430), (CX + 12, 470), (CX - 12, 470)], SKINL, smooth=False)
b.fill([(476, 482), (604, 482), (616, 600), (584, 664), (496, 664), (464, 600)], GOLD)              # breastplate
b.stroke([(CX, 492), (CX, 656)], 3, GOLD_D)
b.light(oval=(510, 560, 34, 60), k=(1.25, 1.2, 1.1), blur=16)
for k in (-1, 1):
    b.stroke([(CX + k * 20, 510), (CX + k * 54, 560), (CX + k * 46, 620)], 2, GOLD_D)
b.fill([(468, 660), (612, 660), (614, 690), (466, 690)], GOLD_D, smooth=False)                    # belt
b.fill([(500, 690), (580, 690), (586, 1236), (494, 1236)], (226, 214, 190))                      # front panel
b.stroke([(500, 692), (494, 1236)], 4, GOLD, taper=False)
b.stroke([(580, 692), (586, 1236)], 4, GOLD, taper=False)
for k in (-1, 1):
    b.oval(CX + k * 70, 492, 50, 34, GOLD)                                                         # pauldrons
    b.stroke([(CX + k * 30, 484), (CX + k * 114, 500)], 2, GOLD_D)
    b.capsule((CX + k * 82, 520), (CX + k * 96, 640), 30, 26, IVORY)                                # upper arms
    b.capsule((CX + k * 96, 640), (CX + k * 22, 722), 26, 20, IVORY)                                # forearms
    b.capsule((CX + k * 74, 674), (CX + k * 40, 712), 15, 13, GOLD)                                 # bracers
b.shade([(404, 900), (676, 900), (676, 1250), (404, 1250)], k=(0.86, 0.84, 0.86), blur=60)
put(cv, b, rim_rgb=(255, 240, 200), shadow=None, wash=0.04, pool=0.12)

s = Layer(5)                                                        # the sword: pommel, grip, guard, long blade, point down
s.dot(CX, 676, 15, GOLD); s.dot(CX, 676, 6, RUBY)
s.fill([(CX - 8, 690), (CX + 8, 690), (CX + 8, 770), (CX - 8, 770)], (92, 62, 40), smooth=False)
for y in range(696, 768, 10):
    s.stroke([(CX - 8, y), (CX + 8, y + 6)], 1.6, (60, 40, 26), taper=False)
s.fill([(CX - 80, 774), (CX - 92, 760), (CX - 70, 766), (CX + 70, 766), (CX + 92, 760), (CX + 80, 774),
        (CX + 20, 786), (CX - 20, 786)], GOLD, smooth=False)
s.dot(CX, 776, 9, RUBY)
s.fill([(CX - 15, 786), (CX + 15, 786), (CX + 13, 1170), (CX, 1236), (CX - 13, 1170)], STEEL, smooth=False)
s.stroke([(CX, 800), (CX, 1150)], 5, (164, 176, 200), taper=False)
put(cv, s, rim_rgb=(255, 230, 190), shadow=None, wash=0.02, pool=0.05)

f = Layer(6)                                                        # flames licking up both edges of the blade
for i in range(11):
    y = 1180 - i * 36
    for k in (-1, 1):
        e = CX + k * 14
        hgt = 46 + 14 * ((i * 7 + (k > 0)) % 3)
        f.fill([(e, y + 14), (e + k * 22, y - 6), (e + k * 12, y - hgt * 0.6), (e + k * 20, y - hgt), (e + k * 2, y - hgt * 0.45)], (255, 132, 40))
        f.fill([(e, y + 6), (e + k * 12, y - 8), (e + k * 8, y - hgt * 0.55), (e + k * 1, y - hgt * 0.3)], (255, 214, 96))
put(cv, f, cut=False, wash=0, pool=0)
glow(cv, CX, 1000, 110, (255, 150, 60), 0.4)

hd = Layer(7)                                                       # hands on the hilt
hd.oval(CX - 4, 712, 24, 18, SKINL); hd.oval(CX + 4, 748, 24, 18, SKINL)
for y in (704, 712, 720): hd.stroke([(CX - 22, y), (CX + 14, y + 2)], 1.4, (190, 160, 130))
for y in (740, 748, 756): hd.stroke([(CX - 14, y), (CX + 22, y + 2)], 1.4, (190, 160, 130))
put(cv, hd, rim_rgb=(255, 236, 200), shadow=None, wash=0.02)

fc = Layer(8)                                                       # the face: bowed, eyes closed, calm; a gold circlet
fc.oval(CX, 384, 44, 54, SKINL)
fc.fill([(492, 372), (494, 330), (CX, 316), (586, 330), (588, 372), (566, 344), (CX, 336), (514, 344)], HAIRL)
fc.stroke([(498, 350), (CX, 340), (582, 350)], 3, GOLD); fc.dot(CX, 341, 4, RUBY)
for k in (-1, 1):
    ex = CX + k * 18
    fc.stroke([(ex - 10, 384), (ex, 389), (ex + 10, 384)], 2.4, (110, 84, 70))
    fc.stroke([(ex - 12, 370), (ex + 10, 368)][::k], 2.2, (170, 140, 100))
fc.stroke([(CX, 384), (CX - 3, 408), (CX + 3, 410)], 1.8, (190, 158, 130))
fc.stroke([(CX - 9, 422), (CX, 424), (CX + 9, 422)], 2.2, (170, 110, 100))
put(cv, fc, rim_rgb=(255, 236, 200), shadow=None, wash=0.02, pool=0.05)
glow(cv, CX, 352, 130, (255, 240, 200), 0.25)

d = Layer(9)                                                        # dunes, the gate at his feet
d.fill([(-20, 1960), (-20, 1300), (300, 1250), (700, 1270), (1100, 1230), (1100, 1960)], (54, 42, 38))
d.fill([(-20, 1960), (-20, 1560), (420, 1480), (1100, 1600), (1100, 1960)], (40, 30, 28))
d.vgrad(1230, 1960, (1.25, 1.15, 1.0), (0.5, 0.45, 0.45))
for x in (470, 610):
    d.fill([(x - 14, 1262), (x + 14, 1262), (x + 14, 1150), (x - 14, 1150)], (20, 16, 18), smooth=False)
d.stroke([(456, 1152), (540, 1100), (624, 1152)], 12, (20, 16, 18), taper=False)
put(cv, d, rim_rgb=(90, 70, 60), wash=0.05)

p = Layer(10)                                                       # the walkers, and Haru from behind
for x, y, hh in ((250, 1420, 70), (380, 1380, 54), (760, 1400, 62), (880, 1450, 80), (660, 1360, 44)):
    p.oval(x, y - hh, hh * 0.16, hh * 0.18, (16, 14, 18))
    p.fill([(x - hh * 0.2, y), (x - hh * 0.14, y - hh * 0.82), (x + hh * 0.14, y - hh * 0.82), (x + hh * 0.2, y)], (16, 14, 18))
hx, hy = 540, 1640
p.fill([(hx - 150, 1960), (hx - 120, hy + 90), (hx + 120, hy + 90), (hx + 150, 1960)], (120, 92, 30))
p.oval(hx, hy, 82, 96, (14, 12, 14))
p.fill([(hx - 84, hy), (hx - 100, hy + 200), (hx - 70, hy + 180), (hx - 50, hy + 230), (hx, hy + 196), (hx + 50, hy + 230),
        (hx + 70, hy + 180), (hx + 100, hy + 200), (hx + 84, hy)], (14, 12, 14), smooth=False)
for dx in (-50, -20, 20, 50):
    p.stroke([(hx + dx * 0.6, hy - 60), (hx + dx, hy + 190)], 2, (70, 60, 56))
put(cv, p, rim_rgb=(200, 170, 120), wash=0.04)
finish(cv, sys.argv[1], vig=0.8, sepia=0.04, contrast=1.08)
