"""Cut-out sets for SCP-014 THE CONCRETE MAN (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-13.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The file: Robert Chetford, committed to the Norwich Asylum (Connecticut) in 1915: cursed to live forever, slowly turning into
concrete. He does not age, eat, drink or sweat, breathes only to speak; only eyes and voice move. A chair with arms, facing a
window, a camera, music all the time, none after 1937. Our story: too heavy to move in 1937, left behind, one record, kids,
the rumour; the year he is told turns him a little more to stone.
  cell      the Site cell: the armchair, the window, the camera, the gramophone, the 1937 calendar; Robert (looking at the window /
            at us), grey on his hands / up his neck; doctors, the mirror, the lamp; the researcher and the speaker
  face      Robert close: looking at us / down / at the window / speaking / eyes wide; cracks on the cheek, up the neck; grey skin
  hands     his hand on the armrest: skin, grey dust at the fingertips, grey to the wrist, grey up the arm
  asylum    the asylum on the hill at night: orderlies dragging him up the steps; lit windows; closed gates; leaving; broken
            windows, snow, leaves; the black car and the agents; the boy at the window
  ward      inside the asylum: the beds; Robert on a bed with his hands up / in the chair by the window; nurses young and old;
            the tray; the calendar pages; the orderlies who can't lift him; the clerk; the gramophone; the boy in the doorway
  window    the window from inside: summer tree, bare tree, snow; the frame; his face in the glass
  file      every sheet: the page and danger scale, the rule, the clipboard, the ledger, the doctor's note, the transfer list,
            the newspaper; stamps
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S12 = _load('sets012', os.path.join(HOR, 'scp012_long', 'art', 'sets.py'))   # episode 12: helpers on top of episodes 8-11
S11 = S12.S11; S8 = S12.S8; S1 = S12.S1; S10 = S12.S10
import paper
from paper import Layer, sprite, background, put, R, SS
from folk import Man
from puppet import hand, limb, SKIN, add, rot
text_on, stamp, graded, at = S1.text_on, S1.stamp, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
FH = 'C:/Windows/Fonts/segoepr.ttf'; FT = 'C:/Windows/Fonts/times.ttf'; FTB = 'C:/Windows/Fonts/timesbd.ttf'
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
rect, box, ell, full, mix, tl = S8.rect, S8.box, S8.ell, S8.full, S8.mix, S8.tl
NONE, CK, SCALE_C = S8.NONE, S8.CK, S8.SCALE_C
seated, person, head_of, clip_rect = S10.seated, S11.person, S11.head_of, S12.clip_rect
ROOT = os.path.join(HERE, 'out', 'sprites')
S8.ROOT = ROOT
SETS = {}
SK_R, SK_RD = (226, 196, 172), (190, 156, 136)
STONE, STONE_D, CRACK = (156, 154, 148), (118, 116, 112), (52, 50, 50)
GOWN, GOWN_D = (200, 196, 180), (160, 156, 142)
WOOD, WOOD_D = (122, 86, 56), (84, 58, 38)
ROB = dict(shirt=GOWN, shirt_d=GOWN_D, pants=GOWN, pants_d=GOWN_D, boots=(70, 60, 52), hair='short', hair_c=(26, 22, 22), skin=SK_R, collar=False)
ORD = dict(shirt=(232, 230, 222), shirt_d=(190, 188, 180), pants=(220, 218, 210), pants_d=(180, 178, 170), boots=(30, 28, 26), hair='short', hair_c=(60, 46, 34))
ORD2 = dict(ORD, hair='bald', hair_c=(80, 60, 50), skin=(200, 160, 130))
DOC = dict(shirt=(70, 66, 60), shirt_d=(50, 48, 44), pants=(56, 54, 52), pants_d=(40, 38, 36), boots=(24, 22, 20), hair='short', hair_c=(120, 110, 100))
LABC = dict(shirt=(226, 228, 232), shirt_d=(180, 184, 190), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28), hair='short', hair_c=(90, 62, 44))
LABW = dict(LABC, hair='long', hair_c=(60, 40, 30))
NURSE_Y = dict(shirt=(236, 236, 232), shirt_d=(196, 196, 190), pants=(236, 236, 232), pants_d=(196, 196, 190), boots=(40, 36, 34), hair='long', hair_c=(110, 70, 40))
NURSE_O = dict(NURSE_Y, hair_c=(196, 194, 190))
AGENT = dict(shirt=(40, 44, 52), shirt_d=(26, 28, 34), pants=(36, 38, 44), pants_d=(24, 26, 30), boots=(16, 16, 18), hair='short', hair_c=(30, 26, 24))
CLERK = dict(shirt=(110, 96, 80), shirt_d=(80, 70, 58), pants=(70, 64, 56), pants_d=(50, 46, 40), boots=(30, 26, 24), hair='bald', hair_c=(80, 70, 60))
BOY = dict(shirt=(70, 90, 140), shirt_d=(50, 64, 100), pants=(60, 56, 50), pants_d=(44, 40, 36), boots=(40, 34, 30), hair='short', hair_c=(140, 100, 60))


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def fade(L, k):
    a_ = np.asarray(L.a).astype(np.float32) * k; L.a = Image.fromarray(a_.astype(np.uint8)); L.da = ImageDraw.Draw(L.a); return L


def speckle(L, pts_box, n, rgb, r, seed):
    g = np.random.default_rng(seed); x0, y0, x1, y1 = pts_box
    for _ in range(n): L.dot(g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(r * 0.5, r), rgb)


def robert_art(L, x, y, s, look=(0, 0), mouth='shut', eyes='open', part='all'):
    """Robert close: a roundish young face, black hair with a side parting, brown eyes, the pale asylum shirt.
    part: 'all' the man; 'grey' the stone skin only (for an alpha fade); 'cr1' a crack on the cheek; 'cr2' the crack up the neck and jaw"""
    P = lambda u, v: (x + u * s, y + v * s)
    if part == 'grey':
        L.fill([P(-60, 110), P(60, 110), P(62, 236), P(0, 276), P(-62, 236)], STONE, smooth=False)
        L.oval(x, y, 130 * s, 162 * s, STONE); L.oval(x - 128 * s, y + 10 * s, 16 * s, 28 * s, STONE_D); L.oval(x + 128 * s, y + 10 * s, 16 * s, 28 * s, STONE_D)
        g = np.random.default_rng(7)
        for _ in range(300):
            u, v = g.uniform(-120, 120), g.uniform(-150, 260)
            if (u / 124) ** 2 + (v / 156) ** 2 < 1 or (abs(u) < 54 and 100 < v < 236): L.dot(x + u * s, y + v * s, g.uniform(1.5, 3) * s, STONE_D)
        for sx in (-1, 1): L.oval(x + sx * 48 * s, y + 4 * s, 28 * s, 16 * s, (210, 206, 200)); L.oval(x + sx * 48 * s + look[0] * 9 * s, y + 5 * s + look[1] * 5 * s, 12 * s, 12 * s, (70, 68, 66))
        L.fill([P(-150, -20), P(-140, -110), P(-60, -178), P(60, -180), P(140, -110), P(150, -20), P(120, -90), P(30, -120), P(-120, -80)], (70, 70, 70))
        return
    if part == 'cr1':
        for pts in ([(-96, -20), (-80, 30), (-94, 60), (-70, 110), (-78, 140)], [(-80, 30), (-50, 44)], [(-70, 110), (-40, 120), (-30, 150)]):
            L.stroke([P(*p) for p in pts], 5 * s, CRACK, taper=True)
        return
    if part == 'cr2':
        for pts in ([(30, 320), (40, 260), (24, 220), (54, 170), (44, 130), (80, 90), (96, 40)], [(24, 220), (-20, 200), (-40, 230)],
                    [(54, 170), (100, 160), (120, 120)], [(44, 130), (10, 120)], [(80, 90), (110, 70)]):
            L.stroke([P(*p) for p in pts], 5.5 * s, CRACK, taper=True)
        return
    L.fill([P(-440, 300), P(-210, 222), P(-64, 214), P(0, 270), P(64, 214), P(210, 222), P(440, 300), P(480, 900), P(-480, 900)], GOWN)
    L.stroke([P(-64, 214), P(0, 300), P(64, 214)], 4 * s, GOWN_D)
    for q in range(5): L.stroke([P(-360 + q * 30, 320 + q * 20), P(-380 + q * 34, 880)], 2 * s, GOWN_D)
    L.fill([P(-58, 100), P(58, 100), P(62, 240), P(0, 280), P(-62, 240)], SK_R, smooth=False)
    L.oval(x, y, 128 * s, 158 * s, SK_R); L.oval(x - 126 * s, y + 12 * s, 16 * s, 28 * s, SK_RD); L.oval(x + 126 * s, y + 12 * s, 16 * s, 28 * s, SK_RD)
    L.stroke([P(-4, 26), P(-14, 66), P(8, 70)], 3 * s, SK_RD)
    for sx in (-1, 1):
        ex, ey = x + sx * 48 * s, y + 4 * s
        if eyes == 'shut':
            L.stroke([P(sx * 22, 6), P(sx * 74, 6)], 4 * s, (110, 80, 70)); continue
        ry = 19 if eyes == 'wide' else 14
        L.oval(ex, ey, 27 * s, ry * s, (250, 248, 244))
        ix, iy = ex + look[0] * 10 * s, ey + 1 * s + look[1] * 5 * s
        L.oval(ix, iy, 13 * s, 13 * s, (96, 62, 40)); L.dot(ix, iy, 6 * s, (14, 10, 10)); L.dot(ix - 4 * s, iy - 4 * s, 3 * s, (255, 255, 255))
        L.stroke([P(sx * 20, -10 - (4 if eyes == 'wide' else 0)), P(sx * 48, -16 - (5 if eyes == 'wide' else 0)), P(sx * 76, -8)], 3.5 * s, (50, 36, 30))
        L.stroke([P(sx * 18, -44 - (8 if eyes == 'wide' else 0)), P(sx * 78, -46 - (8 if eyes == 'wide' else 0))], 7 * s, (26, 22, 22))
    if mouth == 'open': L.oval(x, y + 100 * s, 22 * s, 16 * s, (80, 30, 30)); L.stroke([P(-26, 92), P(0, 88), P(26, 92)], 3 * s, (150, 90, 84))
    elif mouth == 'half': L.oval(x, y + 100 * s, 18 * s, 8 * s, (90, 36, 36))
    else: L.stroke([P(-34, 98), P(0, 102), P(34, 98)], 4 * s, (150, 90, 84))
    L.fill([P(-140, 30), P(-146, -70), P(-110, -150), P(-30, -184), P(60, -180), P(130, -140), P(146, -60), P(140, 30), P(124, -50), P(100, -100),
            P(30, -124), P(-40, -110), P(-96, -96), P(-124, -40)], (26, 22, 22))
    L.stroke([P(-40, -176), P(-56, -112)], 3 * s, (60, 54, 54))                                            # the side parting
    L.shade(oval=(x + 96 * s, y + 40 * s, 60 * s, 130 * s), k=(0.86, 0.84, 0.88), blur=30 * s)


def armchair(l, x, y_seat, k):
    """a plain wooden armchair seen from the front: the back behind, the seat, legs and arms"""
    w = 330 * k
    rect(l, x - w, y_seat - 640 * k, x + w, y_seat - 40 * k, WOOD); rect(l, x - w + 26 * k, y_seat - 610 * k, x + w - 26 * k, y_seat - 70 * k, mix(WOOD, (0, 0, 0), 0.25))
    for q in range(4): rect(l, x - w + 60 * k + q * 140 * k, y_seat - 600 * k, x - w + 84 * k + q * 140 * k, y_seat - 80 * k, WOOD)
    rect(l, x - w - 30 * k, y_seat - 30 * k, x + w + 30 * k, y_seat + 30 * k, WOOD_D)
    for sd in (-1, 1):
        rect(l, x + sd * w - 30 * k, y_seat + 30 * k, x + sd * w + 0 * k, y_seat + 480 * k, WOOD_D) if sd < 0 else rect(l, x + w, y_seat + 30 * k, x + w + 30 * k, y_seat + 480 * k, WOOD_D)
        ax = x + sd * (w + 20 * k)
        rect(l, ax - 40 * k, y_seat - 220 * k, ax + 40 * k, y_seat - 180 * k, WOOD); rect(l, ax - 18 * k, y_seat - 180 * k, ax + 18 * k, y_seat, WOOD_D)


def rob_seated(L, x, y_seat, k, look=(0, 0), face='blank', head=0, hands=None, after=None, grey=0):
    """Robert in his armchair, hands on his knees; grey=1..3 draws the stone over the hands / to the elbows / up the neck"""
    hn = hands or dict(sh_r=-4, el_r=40, sh_l=4, el_l=-40)
    def stone(l, m):
        if grey:
            J = m.J()
            for sd in ('r', 'l'):
                w = J['wr_' + sd]; e = J['el_' + sd]
                l.oval(w[0], w[1] + 30 * k, 44 * k, 56 * k, STONE)
                if grey >= 2: limb(l, e, w, 40 * k, 34 * k, STONE, bulge=3 * k, at=0.3)
                for q in range(3): l.stroke([(w[0] - 20 * k + q * 18 * k, w[1] - 10 * k), (w[0] - 26 * k + q * 20 * k, w[1] + 60 * k)], 2 * k + 0.5, CRACK)
            if grey >= 3:
                hx, hy = head_of(m)
                l.fill([(hx - 54 * k, hy + 100 * k), (hx + 54 * k, hy + 100 * k), (hx + 60 * k, hy + 170 * k), (hx - 60 * k, hy + 170 * k)], STONE, smooth=False)
                l.stroke([(hx + 20 * k, hy + 170 * k), (hx + 30 * k, hy + 120 * k), (hx + 60 * k, hy + 90 * k), (hx + 80 * k, hy + 40 * k)], 3 * k + 0.5, CRACK)
        if after: after(l, m)
    seated(L, x, y_seat, k, face=face, look=look, head=head, hands=hn, after=stone, **ROB)


# ================================================================ cell: the Site cell
WIN = (1250, 170, 1650, 610); CHX, CHY, CHK = 860, 700, 0.34; GRAMO = (420, 640); CAMR = (210, 96)


@piece_set
def cell():
    cv = background((150, 152, 150), (110, 112, 110), 14401)
    s = Layer(14402); full(s, (156, 158, 156))
    s.fill([(-20, 870), (1940, 870), (1940, 1100), (-20, 1100)], (112, 112, 110))
    for q in range(9): s.stroke([(q * 240 - 40, 870), (q * 300 - 400, 1100)], 2, (96, 96, 94), taper=False)
    rect(s, WIN[0] - 24, WIN[1] - 24, WIN[2] + 24, WIN[3] + 24, (96, 94, 90)); s.fill([(WIN[0], WIN[1]), (WIN[2], WIN[1]), (WIN[2], WIN[3]), (WIN[0], WIN[3])], (186, 206, 226), smooth=False)
    s.fill([(WIN[0], WIN[3] - 120), (WIN[0] + 140, WIN[3] - 170), (WIN[0] + 300, WIN[3] - 140), (WIN[2], WIN[3] - 180), (WIN[2], WIN[3]), (WIN[0], WIN[3])], (130, 150, 130))
    rect(s, (WIN[0] + WIN[2]) / 2 - 8, WIN[1], (WIN[0] + WIN[2]) / 2 + 8, WIN[3], (96, 94, 90)); rect(s, WIN[0], (WIN[1] + WIN[3]) / 2 - 8, WIN[2], (WIN[1] + WIN[3]) / 2 + 8, (96, 94, 90))
    rect(s, CAMR[0] - 60, CAMR[1] - 26, CAMR[0] + 40, CAMR[1] + 26, (60, 62, 66)); s.fill([(CAMR[0] + 40, CAMR[1] - 14), (CAMR[0] + 80, CAMR[1] - 26), (CAMR[0] + 80, CAMR[1] + 26), (CAMR[0] + 40, CAMR[1] + 14)], (40, 42, 46), smooth=False)
    s.stroke([(CAMR[0] - 60, CAMR[1]), (CAMR[0] - 140, CAMR[1] - 60), (CAMR[0] - 220, CAMR[1] - 70)], 6, (60, 62, 66), taper=False)
    armchair(s, CHX, CHY, CHK)
    put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    for nm, kw in (('rob', dict(look=(1, 0))), ('rob_us', dict(look=(0, 0))), ('rob_g1', dict(look=(0, 1), grey=1)), ('rob_g2', dict(look=(1, 0), grey=2)),
                   ('rob_g3', dict(look=(0, 0), grey=3, face='afraid'))):
        L = Layer(14410 + len(pcs)); rob_seated(L, CHX, CHY, CHK, **kw); pcs[nm] = (L, dict(rim_rgb=(220, 216, 206), shadow=(4, 6)))
    g = Layer(14420); gx, gy = GRAMO
    rect(g, gx - 110, gy, gx + 110, gy + 30, WOOD); rect(g, gx - 90, gy + 30, gx - 70, gy + 230, WOOD_D); rect(g, gx + 70, gy + 30, gx + 90, gy + 230, WOOD_D)
    rect(g, gx - 80, gy - 70, gx + 80, gy, (90, 56, 34)); g.oval(gx, gy - 74, 70, 12, (20, 18, 18)); g.oval(gx, gy - 74, 16, 4, (200, 60, 50))
    g.stroke([(gx + 60, gy - 60), (gx + 70, gy - 140), (gx + 40, gy - 220)], 10, (150, 120, 60), taper=False)
    g.fill([(gx + 40, gy - 220), (gx - 60, gy - 360), (gx + 60, gy - 380), (gx + 120, gy - 300)], (170, 136, 66)); g.oval(gx + 2, gy - 360, 66, 30, (60, 44, 24))
    pcs['gramo'] = (g, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    c = Layer(14421); rect(c, 520, 220, 720, 460, (236, 232, 222)); rect(c, 520, 220, 720, 270, (180, 40, 36))
    pcs['cal'] = (c, CK, lambda im, off: (text_on(im, off, 620, 245, 'JUNE', FCB, 28, (250, 246, 236)), text_on(im, off, 620, 330, '1937', FI, 64, (40, 36, 34))))
    for nm, kw in (('docs', dict()), ('doc_mirror', dict(mirror=True)), ('doc_sleeve', dict(sleeve=True))):
        L = Layer(14430 + len(pcs))
        for i, (x, dr) in enumerate(((560, DOC), (1150, LABC), (1360, LABW))):
            if kw.get('mirror') and i == 1:
                def mir(l, m):
                    w = m.J()['wr_r']; l.oval(w[0] - 20, w[1] - 30, 22, 30, (200, 214, 226)); rect(l, w[0] - 26, w[1], w[0] - 14, w[1] + 40, (60, 50, 40))
                Man(1060, S8.feet(860, 0.3), 0.3, sh_r=-120, el_r=-30, hand_r='grip', look=(-1, 0), head=-6, **dr).draw(L); mir(L, Man(1060, S8.feet(860, 0.3), 0.3, sh_r=-120, el_r=-30, **dr))
                continue
            if kw.get('sleeve') and i == 0:
                Man(700, S8.feet(860, 0.3), 0.3, sh_l=110, el_l=40, hand_l='grip', look=(1, 0), head=8, **dr).draw(L); continue
            m = Man(x, S8.feet(860, 0.3), 0.3, sh_r=-50, el_r=-80, hand_r='grip', look=(-1 if x > CHX else 1, 0), **dr); m.draw(L)
            w = m.J()['wr_r']; rect(L, w[0] - 30, w[1] - 60, w[0] + 40, w[1] + 30, (150, 120, 80)); rect(L, w[0] - 22, w[1] - 50, w[0] + 32, w[1] + 22, (240, 238, 230))
        pcs[nm] = (L, dict(rim_rgb=(210, 210, 210), shadow=(4, 6)))
    lp = Layer(14440); lp.stroke([(CHX + 120, -20), (CHX + 120, 120)], 5, (40, 40, 40), taper=False)
    lp.fill([(CHX + 20, 220), (CHX + 70, 120), (CHX + 170, 120), (CHX + 220, 220)], (200, 204, 210), smooth=False); lp.oval(CHX + 120, 222, 100, 14, (255, 250, 230))
    pcs['lamp'] = (lp, NONE)
    def spk(l, m):
        w = m.J()['wr_r']; rect(l, w[0] - 50, w[1] - 40, w[0] + 50, w[1] + 20, (30, 30, 34)); l.oval(w[0] - 22, w[1] - 10, 16, 16, (80, 80, 86)); l.oval(w[0] + 22, w[1] - 10, 16, 16, (80, 80, 86))
    pcs['res'] = person(1420, 860, 0.3, 14441, LABC, after=spk, sh_r=-60, el_r=-60, hand_r='grip', look=(-1, 0))
    pcs['res_scared'] = person(1460, 860, 0.3, 14442, LABC, after=spk, sh_r=-40, el_r=-90, hand_r='grip', look=(-1, 0), face='afraid', head=-6)
    return cv, pcs, dict(win=list(WIN), gramo=[GRAMO[0], GRAMO[1] - 74], cam=[CAMR[0] + 80, CAMR[1]], chair=[CHX, CHY], head=[CHX, CHY - 560 * CHK - 150 * CHK])


# ================================================================ face: Robert close
FACE = (960, 470); FS = 1.5


@piece_set
def face():
    cv = background((70, 72, 74), (34, 34, 36), 14501)
    s = Layer(14502); full(s, (78, 80, 82)); s.vgrad(0, 1080, 1.05, 0.7); put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    for nm, kw in (('f', dict()), ('f_down', dict(look=(0, 1))), ('f_win', dict(look=(1, -0.2))), ('f_talk', dict(mouth='open')), ('f_half', dict(mouth='half', look=(0.6, 0))),
                   ('f_wide', dict(eyes='wide')), ('f_wide_talk', dict(eyes='wide', mouth='open')), ('f_shut', dict(eyes='shut'))):
        L = Layer(14510 + len(pcs)); robert_art(L, *FACE, FS, **kw); pcs[nm] = (L, dict(rim_rgb=(200, 196, 190), shadow=(6, 10)))
    for nm in ('grey', 'cr1', 'cr2'):
        L = Layer(14530 + len(pcs)); robert_art(L, *FACE, FS, part=nm); pcs[nm] = (L, NONE)
    gw = Layer(14540); robert_art(gw, *FACE, FS, part='grey', look=(0, 0)); pcs['grey_f'] = (gw, NONE)
    return cv, pcs, dict(face=list(FACE), s=FS)


# ================================================================ hands: on the armrest
@piece_set
def hands():
    cv = background((44, 42, 40), (20, 20, 20), 14601)
    s = Layer(14602); full(s, (40, 38, 36))
    rect(s, -20, 600, 1940, 720, WOOD); rect(s, -20, 720, 1940, 760, WOOD_D)
    for q in range(12): s.stroke([(q * 170 - 40, 620 + (q % 3) * 26), (q * 170 + 160, 640 + (q % 3) * 26)], 2, WOOD_D, taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}
    def hand_(l, rgb, rgbd):
        l.fill([(-20, 470), (560, 440), (640, 560), (-20, 600)], GOWN); l.stroke([(560, 440), (640, 560)], 4, GOWN_D)            # sleeve
        l.fill([(600, 470), (900, 470), (1000, 520), (1020, 640), (960, 700), (640, 660)], rgb)                                   # back of the hand
        for i, (a, b) in enumerate(((1010, 540), (1040, 590), (1050, 640), (1030, 690))):
            l.capsule((a - 60, b - 10), (a + 70, b + 70 + i * 6), 26, 22, rgb)                                                 # fingers over the edge
            l.oval(a + 70, b + 80 + i * 6, 14, 10, mix(rgb, (255, 255, 255), 0.3))
        l.capsule((760, 640), (900, 720), 30, 26, rgb)                                                                        # thumb
        l.stroke([(700, 520), (900, 540)], 3, rgbd); l.stroke([(720, 580), (920, 600)], 3, rgbd)
        l.shade(oval=(900, 640, 200, 80), k=(0.84, 0.82, 0.86), blur=30)
    L = Layer(14610); hand_(L, SK_R, SK_RD); pcs['hand'] = (L, dict(rim_rgb=(200, 190, 180), shadow=(6, 10)))
    g1 = Layer(14611)
    for i, (a, b) in enumerate(((1010, 540), (1040, 590), (1050, 640), (1030, 690))): g1.capsule((a + 20, b + 40), (a + 70, b + 70 + i * 6), 24, 22, STONE)
    speckle(g1, (1000, 560, 1130, 780), 80, STONE_D, 3, 3); pcs['g1'] = (g1, NONE)
    g2 = Layer(14612); hand_(g2, STONE, STONE_D); clip_rect(g2, 600, 400, 1200, 800); speckle(g2, (620, 470, 1120, 780), 220, STONE_D, 4, 4)
    for pts in ([(660, 500), (720, 560), (700, 620), (760, 660)], [(840, 480), (860, 560), (900, 600)], [(940, 520), (980, 600), (1040, 640)]): g2.stroke(pts, 3, CRACK)
    pcs['g2'] = (g2, NONE)
    g3 = Layer(14613); hand_(g3, STONE, STONE_D); clip_rect(g3, 380, 400, 1200, 800); g3.fill([(380, 452), (560, 440), (640, 560), (380, 590)], STONE)
    speckle(g3, (390, 450, 1120, 780), 300, STONE_D, 4, 5); g3.stroke([(400, 500), (480, 530), (560, 500), (620, 540)], 3, CRACK); pcs['g3'] = (g3, NONE)
    return cv, pcs


# ================================================================ asylum: the building on the hill
DOORX, STEPY = 960, 860


@piece_set
def asylum():
    cv = background((22, 26, 40), (44, 48, 62), 14701)
    s = Layer(14702); g = R(14703)
    s.fill([(-20, 820), (400, 780), (960, 760), (1500, 780), (1940, 820), (1940, 1100), (-20, 1100)], (40, 48, 44))
    rect(s, 420, 300, 1500, 820, (110, 62, 50))
    for yy in range(320, 820, 26): s.stroke([(420, yy), (1500, yy)], 1.2, (86, 46, 38), taper=False)
    s.fill([(380, 310), (960, 150), (1540, 310)], (54, 46, 48), smooth=False)
    rect(s, 880, 220, 1040, 300, (90, 50, 40)); s.oval(960, 262, 34, 34, (220, 214, 196)); s.stroke([(960, 262), (960, 240)], 3, (40, 36, 34)); s.stroke([(960, 262), (976, 266)], 3, (40, 36, 34))
    for row in range(3):
        for col in range(8):
            x = 480 + col * 128 + (40 if col >= 4 else 0)
            if 860 < x < 1060 and row == 2: continue
            rect(s, x, 360 + row * 150, x + 70, 460 + row * 150, (28, 30, 40)); s.stroke([(x + 35, 360 + row * 150), (x + 35, 460 + row * 150)], 2, (80, 50, 40), taper=False)
    rect(s, 900, 680, 1020, 820, (50, 36, 30))
    for i in range(4): rect(s, 860 - i * 30, 820 + i * 14, 1060 + i * 30, 836 + i * 14, (120, 116, 110))
    for x in range(40, 1920, 70): s.stroke([(x, 900), (x, 1000)], 6, (24, 24, 26), taper=False)
    s.stroke([(-20, 920), (1940, 920)], 5, (24, 24, 26), taper=False); s.stroke([(-20, 980), (1940, 980)], 5, (24, 24, 26), taper=False)
    put(cv, s, cut=False, shadow=None, wash=0.05, pool=0)
    pcs = {}
    lit = Layer(14704)
    for row in range(3):
        for col in range(8):
            x = 480 + col * 128 + (40 if col >= 4 else 0)
            if (row * 8 + col) % 3 == 0 and not (860 < x < 1060 and row == 2): rect(lit, x + 4, 364 + row * 150, x + 66, 456 + row * 150, (240, 200, 120))
    pcs['lit'] = (lit, NONE)
    dr = Layer(14710); k = 0.17
    for x, dd, kw in ((DOORX - 90, ORD, dict(sh_l=60, el_l=30, hand_l='grip', head=6, look=(1, 0))), (DOORX + 90, ORD2, dict(sh_r=-60, el_r=-30, hand_r='grip', head=-6, look=(-1, 0)))):
        Man(x, S8.feet(840, k), k, **dd, **kw).draw(dr)
    Man(DOORX, S8.feet(850, k), k, face='afraid', sh_r=-80, el_r=-10, sh_l=80, el_l=10, hand_r='open', hand_l='open', head=8, look=(0, 0), **ROB).draw(dr)
    pcs['drag'] = (dr, dict(rim_rgb=(200, 200, 200), shadow=(3, 4)))
    gt = Layer(14711)
    for x in range(820, 1110, 30): gt.stroke([(x, 860), (x, 1010)], 7, (20, 20, 22), taper=False)
    rect(gt, 860, 900, 1060, 970, (220, 210, 190)); pcs['closed'] = (gt, CK, lambda im, off: text_on(im, off, 960, 935, 'CLOSED', FTB, 48, (150, 30, 26)))
    cart = Layer(14712)
    for i, x in enumerate((420, 300, 190)): Man(x, S8.feet(900, 0.15), 0.15, sh_r=-6, el_r=-4, hip_r=-14, kn_r=10, hip_l=10, kn_l=-4, look=(-1, 0), head=-4, **(ORD if i == 0 else ROB if i == 1 else NURSE_Y)).draw(cart)
    pcs['leave'] = (cart, dict(rim_rgb=(180, 180, 180), shadow=(3, 4)))
    br = Layer(14713); gg = np.random.default_rng(14713)
    for row in range(3):
        for col in range(8):
            x = 480 + col * 128 + (40 if col >= 4 else 0)
            if 860 < x < 1060 and row == 2: continue
            y = 360 + row * 150
            if (row + col) % 2 == 0:
                rect(br, x, y, x + 70, y + 100, (6, 6, 8)); br.fill([(x, y), (x + 30, y), (x + 10, y + 40)], (60, 70, 90), smooth=False)
            else:
                for q in range(2): rect(br, x - 6, y + 20 + q * 44, x + 76, y + 40 + q * 44, (96, 76, 56))
    pcs['broken'] = (br, NONE)
    sn = Layer(14714); sn.fill([(380, 310), (960, 150), (1540, 310), (1500, 330), (960, 176), (420, 330)], (236, 240, 246), smooth=False)
    sn.fill([(-20, 850), (400, 812), (960, 792), (1500, 812), (1940, 850), (1940, 1100), (-20, 1100)], (226, 230, 236)); pcs['snow'] = (sn, NONE)
    lv = Layer(14715); gl = np.random.default_rng(5)
    for _ in range(260): lv.oval(gl.uniform(0, 1920), gl.uniform(830, 1080), gl.uniform(6, 12), gl.uniform(3, 6), tuple(int(c) for c in gl.choice([(190, 100, 40), (170, 70, 30), (200, 150, 50)])))
    pcs['leaves'] = (lv, NONE)
    car = Layer(14716)
    car.fill([(140, 940), (160, 870), (240, 840), (420, 830), (500, 860), (560, 900), (580, 950), (140, 960)], (18, 18, 22)); rect(car, 250, 846, 400, 880, (60, 70, 90))
    car.oval(230, 960, 34, 34, (10, 10, 10)); car.oval(480, 960, 34, 34, (10, 10, 10))
    for x in (640, 740): Man(x, S8.feet(960, 0.17), 0.17, look=(1, 0), head=-4, **AGENT).draw(car)
    pcs['car'] = (car, dict(rim_rgb=(120, 120, 130), shadow=(3, 4)))
    by = Layer(14717); Man(560, S8.feet(800, 0.12), 0.12, sh_r=-150, el_r=10, sh_l=150, el_l=-10, hand_r='grip', hand_l='grip', back=True, **BOY).draw(by)
    pcs['boy'] = (by, dict(rim_rgb=(200, 200, 200), shadow=(2, 3)))
    return cv, pcs, dict(door=[DOORX, 760])


# ================================================================ ward: inside the asylum
WINA = (1300, 170, 1660, 560); AX, AY, AK = 1180, 720, 0.32


@piece_set
def ward():
    cv = background((150, 140, 120), (100, 92, 78), 14801)
    s = Layer(14802); full(s, (158, 148, 126))
    s.vgrad(0, 860, 1.0, 0.86)
    s.fill([(-20, 860), (1940, 860), (1940, 1100), (-20, 1100)], (104, 78, 54))
    for q in range(16): s.stroke([(q * 130 - 60, 860), (q * 170 - 400, 1100)], 2, (80, 58, 40), taper=False)
    rect(s, -20, 600, 1940, 620, (120, 104, 84))
    rect(s, WINA[0] - 22, WINA[1] - 22, WINA[2] + 22, WINA[3] + 40, (110, 96, 76)); s.fill([(WINA[0], WINA[1]), (WINA[2], WINA[1]), (WINA[2], WINA[3]), (WINA[0], WINA[3])], (140, 160, 186), smooth=False)
    for x in range(WINA[0] + 40, WINA[2], 60): s.stroke([(x, WINA[1]), (x, WINA[3])], 6, (60, 56, 52), taper=False)
    rect(s, 120, 280, 400, 860, (96, 72, 52)); rect(s, 140, 300, 380, 860, (110, 84, 60)); s.dot(350, 600, 10, (190, 170, 100))
    put(cv, s, cut=False, shadow=None, wash=0.06, pool=0)
    pcs = {}
    bd = Layer(14803)
    for row, (y, sc) in enumerate(((900, 0.5), (970, 0.7), (1060, 0.95))):
        for col in range(4 if row < 2 else 3):
            x = 520 + col * (260 if row < 2 else 380) * sc / 0.65 + (0 if row else 60)
            w = 180 * sc / 0.65
            bd.fill([(x - w, y - 60 * sc), (x + w, y - 60 * sc), (x + w, y), (x - w, y)], (220, 220, 214), smooth=False)
            rect(bd, x - w, y - 140 * sc, x - w + 10 * sc, y + 40 * sc, (60, 60, 64)); rect(bd, x + w - 10 * sc, y - 100 * sc, x + w, y + 40 * sc, (60, 60, 64))
            bd.oval(x - w + 50 * sc, y - 70 * sc, 40 * sc, 20 * sc, (244, 244, 240))
    pcs['beds'] = (bd, dict(rim_rgb=(200, 200, 200), shadow=(3, 4)))
    sl = Layer(14804)
    for row, (y, sc) in enumerate(((900, 0.5), (970, 0.7), (1060, 0.95))):
        for col in range(4 if row < 2 else 3):
            x = 520 + col * (260 if row < 2 else 380) * sc / 0.65 + (0 if row else 60); w = 180 * sc / 0.65
            if row == 2 and col == 1: continue
            sl.oval(x - w + 50 * sc, y - 84 * sc, 24 * sc, 22 * sc, (210, 176, 150)); sl.fill([(x - w + 70 * sc, y - 80 * sc), (x + w - 20 * sc, y - 90 * sc), (x + w - 10 * sc, y - 50 * sc), (x - w + 60 * sc, y - 50 * sc)], (150, 160, 170))
    pcs['sleepers'] = (sl, NONE)
    def dust(l, m):
        J = m.J()
        for sd in ('r', 'l'): w = J['wr_' + sd]; speckle(l, (w[0] - 30, w[1] - 70, w[0] + 30, w[1] - 20), 40, STONE, 4, 9)
    L = Layer(14805)
    L.fill([(560, 760), (1240, 760), (1240, 830), (560, 830)], (226, 226, 220), smooth=False); rect(L, 560, 830, 1240, 850, (60, 60, 64))
    for xx in (560, 1226): rect(L, xx, 680, xx + 14, 980, (60, 60, 64))
    L.oval(640, 750, 60, 24, (244, 244, 240))
    seated(L, 900, 790, 0.3, face='afraid', look=(0, 1), head=6, hands=dict(sh_r=-40, el_r=-110, sh_l=40, el_l=110, hand_r='open', hand_l='open'), after=dust, **ROB)
    pcs['rob_bed'] = (L, dict(rim_rgb=(210, 210, 210), shadow=(4, 6)))
    for nm, kw in (('rob_chair', dict(look=(1, -0.2))), ('rob_chair_us', dict(look=(0, 0))), ('rob_chair_g', dict(look=(1, 0), grey=2))):
        L = Layer(14810 + len(pcs)); armchair(L, AX, AY, AK); rob_seated(L, AX, AY, AK, **kw); pcs[nm] = (L, dict(rim_rgb=(210, 206, 196), shadow=(4, 6)))
    ch = Layer(14820); armchair(ch, AX, AY, AK); pcs['chair'] = (ch, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    def tray_(l, m):
        J = m.J(); w = J['wr_r']; rect(l, w[0] - 70, w[1] - 20, w[0] + 50, w[1], (190, 190, 196)); l.oval(w[0] - 20, w[1] - 26, 30, 10, (240, 240, 236))
    pcs['nurse_y'] = person(820, 880, 0.3, 14821, NURSE_Y, after=tray_, sh_r=-60, el_r=-40, hand_r='grip', look=(1, 0))
    pcs['nurse_o'] = person(820, 880, 0.3, 14822, NURSE_O, sh_r=-10, el_r=-10, look=(1, 0), head=6)
    tb = Layer(14823); rect(tb, 860, 700, 1000, 720, WOOD); rect(tb, 870, 720, 886, 870, WOOD_D); rect(tb, 974, 720, 990, 870, WOOD_D)
    rect(tb, 870, 676, 990, 700, (190, 190, 196)); pcs['table'] = (tb, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)))
    fd = Layer(14824); fd.oval(930, 676, 40, 12, (240, 240, 236)); fd.oval(930, 672, 26, 8, (170, 120, 60)); pcs['food'] = (fd, NONE)
    for yr in (1916, 1919, 1924, 1931):
        c = Layer(14830 + yr % 100); rect(c, 560, 260, 740, 470, (236, 232, 222)); rect(c, 560, 260, 740, 300, (60, 60, 64))
        pcs['cal%d' % (yr % 100)] = (c, CK, (lambda im, off, yr=yr: text_on(im, off, 650, 380, str(yr), FTB, 58, (40, 36, 34))))
    lf = Layer(14840)
    for i, (x, dd, kw) in enumerate(((AX - 230, ORD, dict(sh_l=40, el_l=60, hand_l='grip', head=10, look=(1, 0.4))), (AX + 230, ORD2, dict(sh_r=-40, el_r=-60, hand_r='grip', head=-10, look=(-1, 0.4))),
                                     (AX - 380, ORD2, dict(sh_l=70, el_l=20, hand_l='grip', head=6, look=(1, 0.2))), (AX + 380, ORD, dict(sh_r=-70, el_r=-20, hand_r='grip', head=-6, look=(-1, 0.2))))):
        Man(x, S8.feet(900 + (i // 2) * 0, 0.3), 0.3, **dd, **kw).draw(lf)
    pcs['lift'] = (lf, dict(rim_rgb=(210, 210, 210), shadow=(4, 6)))
    def clip(l, m):
        w = m.J()['wr_r']; rect(l, w[0] - 30, w[1] - 70, w[0] + 50, w[1] + 30, (150, 120, 80)); rect(l, w[0] - 22, w[1] - 60, w[0] + 42, w[1] + 22, (240, 238, 230))
    pcs['clerk'] = person(620, 880, 0.3, 14841, CLERK, after=clip, sh_r=-50, el_r=-80, hand_r='grip', look=(1, 0))
    g = Layer(14842); gx, gy = (WINA[0] + 120, WINA[3] + 14)
    rect(g, gx - 60, gy - 50, gx + 60, gy, (90, 56, 34)); g.oval(gx, gy - 54, 52, 9, (20, 18, 18))
    g.fill([(gx + 30, gy - 120), (gx - 40, gy - 230), (gx + 50, gy - 246), (gx + 90, gy - 180)], (170, 136, 66)); g.stroke([(gx + 40, gy - 40), (gx + 30, gy - 120)], 8, (150, 120, 60), taper=False)
    pcs['gramo'] = (g, dict(rim_rgb=(200, 190, 170), shadow=(3, 5)))
    pcs['boy'] = person(330, 880, 0.24, 14843, BOY, sh_r=-20, el_r=-60, look=(1, 0), head=6, face='afraid')
    pcs['boy_run'] = person(300, 880, 0.24, 14844, BOY, sh_r=40, el_r=-60, sh_l=-40, el_l=60, hip_r=-30, kn_r=40, hip_l=30, kn_l=-10, look=(-1, 0), head=-10, face='afraid')
    dk = Layer(14845); full(dk, (0, 0, 0)); pcs['dark'] = (fade(dk, 0.55), NONE)
    return cv, pcs, dict(win=list(WINA), chair=[AX, AY], gramo=[gx, gy - 54], head=[AX, AY - 560 * AK - 150 * AK])


# ================================================================ window: from inside
WW = (480, 110, 1440, 930)


@piece_set
def window():
    cv = background((150, 180, 210), (210, 220, 228), 14901, blotch=0.04)
    s = Layer(14902); s.fill([(-20, 820), (600, 780), (1300, 800), (1940, 770), (1940, 1100), (-20, 1100)], (110, 130, 100)); put(cv, s, cut=False, shadow=None, wash=0.04, pool=0)
    pcs = {}
    def tree(l, leaves=None, snow=False, seed=1):
        l.fill([(930, 1100), (950, 760), (930, 600), (980, 600), (1000, 760), (1010, 1100)], (70, 54, 44))
        for a, ln in ((-0.9, 300), (-0.4, 360), (0.3, 340), (0.8, 280), (-1.3, 220), (1.2, 230)):
            x0, y0 = 960, 640; x1, y1 = x0 + math.sin(a) * ln, y0 - math.cos(a) * ln
            l.stroke([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 20), (x1, y1)], 18, (70, 54, 44))
            if snow: l.stroke([(x0, y0 - 10), (x1, y1 - 10)], 8, (240, 244, 250))
        if leaves:
            g = np.random.default_rng(seed)
            for _ in range(320):
                a = g.uniform(0, 2 * math.pi); r = g.uniform(0, 330)
                l.oval(960 + math.cos(a) * r * 1.2, 360 + math.sin(a) * r * 0.8, g.uniform(16, 30), g.uniform(10, 18), tuple(int(c) for c in g.choice(leaves)))
    L = Layer(14910); tree(L, leaves=[(80, 130, 60), (60, 110, 50), (100, 150, 70)]); pcs['summer'] = (L, dict(rim_rgb=(160, 170, 150), shadow=(3, 5)))
    L = Layer(14911); tree(L, leaves=[(200, 110, 40), (180, 80, 30), (210, 160, 60)], seed=2); pcs['autumn'] = (L, dict(rim_rgb=(170, 160, 140), shadow=(3, 5)))
    L = Layer(14912); tree(L); pcs['bare'] = (L, dict(rim_rgb=(160, 160, 160), shadow=(3, 5)))
    L = Layer(14913); tree(L, snow=True); L.fill([(-20, 840), (600, 800), (1300, 820), (1940, 790), (1940, 1100), (-20, 1100)], (236, 240, 246)); pcs['winter'] = (L, dict(rim_rgb=(200, 200, 210), shadow=(3, 5)))
    fr = Layer(14920); full(fr, (150, 140, 120))
    fr.fill([(WW[0], WW[1]), (WW[2], WW[1]), (WW[2], WW[3]), (WW[0], WW[3])], (0, 0, 0), smooth=False)
    a_ = np.asarray(fr.a).copy(); m_ = Image.new('L', fr.a.size, 0); ImageDraw.Draw(m_).rectangle((WW[0] * SS, WW[1] * SS, WW[2] * SS, WW[3] * SS), fill=255)
    fr.a = Image.fromarray(np.where(np.asarray(m_) > 0, 0, a_).astype(np.uint8)); fr.da = ImageDraw.Draw(fr.a)
    for x in range(WW[0], WW[2] + 1, (WW[2] - WW[0]) // 2): rect(fr, x - 14, WW[1], x + 14, WW[3], (100, 90, 74))
    rect(fr, WW[0], (WW[1] + WW[3]) / 2 - 14, WW[2], (WW[1] + WW[3]) / 2 + 14, (100, 90, 74))
    box(fr, WW[0], WW[1], WW[2], WW[3], 30, (100, 90, 74)); rect(fr, WW[0] - 60, WW[3], WW[2] + 60, WW[3] + 50, (120, 108, 88))
    pcs['frame'] = (fr, dict(rim_rgb=(180, 170, 150), shadow=(6, 10)))
    rf = Layer(14921); robert_art(rf, 1200, 640, 0.9, look=(-0.4, 0)); clip_rect(rf, *WW); pcs['refl'] = (fade(rf, 0.3), NONE)
    return cv, pcs, dict(win=list(WW))


# ================================================================ file: every sheet
SCALE_Y = 470; SCALE_X = (720, 960, 1200)


@piece_set
def file():
    cv = S1.file()[0]
    pcs = {}

    def sheet(seed, x0=520, y0=120, x1=1400, y1=980, rgb=PAPER):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], rgb, smooth=False); return c
    pg = sheet(15001)
    for (nm, rgb), x in zip(SCALE_C, SCALE_X):
        rect(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, mix(rgb, PAPER, 0.7)); box(pg, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, 3, mix(rgb, (0, 0, 0), 0.2))
    rect(pg, 1150, 150, 1350, 400, (240, 236, 226)); rect(pg, 1162, 162, 1338, 388, (40, 20, 18))
    ph = Layer(15002); robert_art(ph, 1250, 250, 0.36); clip_rect(ph, 1162, 162, 1338, 388)
    m_ = Image.new('L', ph.ink.size, 0); ImageDraw.Draw(m_).rectangle((1162 * SS, 162 * SS, 1338 * SS, 388 * SS), fill=255)
    ph.ink.putalpha(Image.fromarray(np.minimum(np.asarray(ph.ink.split()[3]), np.asarray(m_)))); ph.di = ImageDraw.Draw(ph.ink)
    LINES = ['Item #: SCP-014', 'Object Class: Safe', '', 'Robert Chetford.', 'Committed 1915.', '', 'Does not age. Does not move.']
    def post_pg(im, off):
        text_on(im, off, 820, 210, 'SCP-014', FI, 80, (40, 36, 34)); text_on(im, off, 820, 300, 'THE CONCRETE MAN', FI, 40, (40, 36, 34))
        for (nm, rgb), x in zip(SCALE_C, SCALE_X): text_on(im, off, x, SCALE_Y, nm, FI, 40, mix(rgb, PAPER, 0.45))
        for i, s in enumerate(LINES): tl(im, off, 580, 570 + i * 48, s, FCB, 26, (40, 36, 34))
    pcs['page'] = (pg, CK, post_pg); pcs['photo'] = (ph, NONE)
    for i, (nm, rgb) in enumerate(SCALE_C):
        x = SCALE_X[i]; on = Layer(15003 + i); rect(on, x - 100, SCALE_Y - 40, x + 100, SCALE_Y + 40, rgb)
        pcs['on_' + nm.lower()] = (on, dict(NONE, wash=0), (lambda im, off, x=x, nm=nm: text_on(im, off, x, SCALE_Y, nm, FI, 40, (30, 16, 0))))
    rg = Layer(15006); rg.stroke(ell(SCALE_X[0], SCALE_Y, 150, 72, -0.3, 6.6, 60), 7, (200, 20, 24), taper=False); pcs['ring'] = (rg, NONE)

    def lines_sheet(seed, title, rows, y0=360, gap=70, size=34, rgb=PAPER, font=FCB, tsize=58, col=(40, 36, 34), x=600, tfont=FI):
        c = sheet(seed, rgb=rgb)
        def post(im, off):
            if title: text_on(im, off, 960, 220, title, tfont, tsize, (40, 36, 34))
            for i, s in enumerate(rows): tl(im, off, x, y0 + i * gap, s, font, size, col)
        return (c, CK, post)
    pcs['proc'] = lines_sheet(15010, 'SPECIAL CONTAINMENT PROCEDURES', ['Site-\u2588\u2588.', 'A chair with arms,', 'facing a window.', 'A camera at all times.', 'Music, at all times.', '',
                                                                     'NO MUSIC COMPOSED AFTER 1937.'], y0=330, gap=74, size=36, tsize=44)
    ul = Layer(15011); ul.stroke([(596, 800), (1290, 796)], 6, (200, 20, 24)); ul.stroke([(600, 816), (1286, 814)], 5, (200, 20, 24)); pcs['underline'] = (ul, NONE)
    pcs['clip'] = lines_sheet(15012, 'EXAMINATION', ['FOOD:', 'WATER:', 'SWEAT:', 'BREATH:', 'PULSE:', 'AGE:'], y0=340, gap=90, size=44, tsize=56)
    pcs['ledger'] = lines_sheet(15013, 'NORWICH ASYLUM', ['Admitted: 1915', 'Name: Robert Chetford', 'Age: 30', '', 'Diagnosis:'], y0=360, gap=80, size=36, rgb=(232, 222, 196), tfont=FTB, tsize=54, font=FT)
    pcs['note'] = lines_sheet(15014, 'ADDENDUM', ['"Without his history, I would', 'take him for a sane,', 'well-adjusted man', 'who simply cannot move."', '', '            Dr. \u2588\u2588\u2588\u2588\u2588'],
                              y0=360, gap=70, size=34, font=FH, col=(40, 50, 90), tsize=54)
    pcs['transfer'] = lines_sheet(15015, 'TRANSFERRED  1937', ['M. Abbott', 'E. Barnes', 'R. Chetford', 'L. Dunn', 'H. Ellis', 'J. Foley'], y0=360, gap=78, size=40, rgb=(232, 222, 196), font=FT, tfont=FTB, tsize=50)
    ln = Layer(15016); ln.stroke([(590, 516), (900, 512)], 6, (30, 30, 60)); pcs['strike'] = (ln, NONE)
    tk = Layer(15017); tk.stroke([(912, 528), (930, 548), (970, 500)], 6, (30, 30, 60)); pcs['tick'] = (tk, NONE)
    nw = sheet(15018, 480, 140, 1440, 960, rgb=(226, 220, 204))
    for c_ in range(3):
        for q in range(14): nw.stroke([(520 + c_ * 300, 520 + q * 30), (760 + c_ * 300, 520 + q * 30)], 3, (150, 146, 136), taper=False)
    pcs['news'] = (nw, CK, lambda im, off: (text_on(im, off, 960, 220, 'THE HARTFORD EVENING POST', FTB, 44, (40, 36, 34)),
                                          text_on(im, off, 960, 340, 'STRANGE PATIENT', FTB, 96, (30, 28, 26)), text_on(im, off, 960, 440, 'NEVER AGES', FTB, 96, (30, 28, 26))))
    pcs['blank'] = (sheet(15019), CK, lambda im, off: text_on(im, off, 820, 210, 'SCP-014', FI, 80, (40, 36, 34)))
    def st(nm, lines, w, h_, rgb=RED, rot=0, seed=0, xy=(960, 540)):
        s_ = stamp(lines, w, h_, rgb, rot, seed); pcs[nm] = ('img', s_, at(s_, *xy))
    st('st_title', ['SCP-014', 'THE CONCRETE MAN'], 1400, 380, rot=4, seed=71)
    st('st_notfile', ['NOT IN', 'THE FILE'], 900, 300, rot=-8, seed=72)
    st('st_none', ['NONE'], 380, 120, rot=-6, seed=73, xy=(1100, 540))
    st('st_redacted', ['DATE', 'REDACTED'], 760, 260, rot=6, seed=74, xy=(960, 600))
    return cv, pcs


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    for n in names:
        print(n); r = SETS[n]()
        S8.save(n, r[0], r[1], r[2] if len(r) > 2 else None)
