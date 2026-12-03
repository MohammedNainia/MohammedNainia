"""Haru as a real paper cut-out puppet, shared by every reel (after Lotte Reiniger and Yami Shibai).
Every body part is its own card joined at brass split-pins; a pose is only joint angles, so she stays the same in every reel.
Hands come from one anatomical skeleton (palm, three segments per finger, knuckle creases, nails, a thumb from the palm)
with a library of poses; gloves and monster hands use the same skeleton. Paper: fibre grain, uneven cut edges, card thickness.
    py puppet.py            -> out/haru_rig.png (standing, reaching), out/hands.png (the hand library)
Use from a reel: from puppet import Haru, hand, POSES; Haru(pose).render(canvas_rgba_2x)."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mujina', 'art')); sys.path.insert(0, os.path.join(HERE, '..', 'dontblink', 'art'))
from paper import Layer, sprite, background, R, INK, SS, noise
from sets import haru_head, haru_face, SKIN, HAIR

OUT = os.path.join(HERE, 'out')
SKIN_D = (150, 112, 92); SKIN_L = (226, 196, 172); NAIL = (222, 188, 172)
COVER = (104, 108, 116); COVER_D = (66, 68, 76); COVER_L = (140, 144, 152)
GLOVE = (216, 112, 34); GLOVE_D = (150, 70, 18); BOOT = (34, 32, 34); BRASS = (196, 160, 72)


def rot(v, a):
    c, s = math.cos(a), math.sin(a); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def add(a, b): return (a[0] + b[0], a[1] + b[1])


def mix_(c0, c1, k): return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))


def limb(lay, a, b, w0, w1, rgb, bulge=0.0, at=0.35, cap0=True, cap1=True, n=12):
    """a tapered limb card shape from a to b: half-widths w0 -> w1, a muscle bulge at 'at', rounded ends"""
    (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    def w(t): return w0 + (w1 - w0) * t + bulge * math.exp(-((t - at) / 0.22) ** 2)
    left = [(x0 + ux * L * t + nx * w(t), y0 + uy * L * t + ny * w(t)) for t in [k / n for k in range(n + 1)]]
    right = [(x0 + ux * L * t - nx * w(t), y0 + uy * L * t - ny * w(t)) for t in [k / n for k in range(n + 1)]][::-1]
    capb = [(x1 + ux * w1 * math.sin(q) + nx * w1 * math.cos(q), y1 + uy * w1 * math.sin(q) + ny * w1 * math.cos(q)) for q in [math.pi * k / 6 for k in range(1, 6)]] if cap1 else []
    capa = [(x0 - ux * w0 * math.sin(q) - nx * w0 * math.cos(q), y0 - uy * w0 * math.sin(q) - ny * w0 * math.cos(q)) for q in [math.pi * k / 6 for k in range(1, 6)]] if cap0 else []
    lay.fill(left + capb + right + capa, rgb, smooth=False)
    return ux, uy, nx, ny, L


# ================================================================ hands
# a pose: per finger (index, middle, ring, little) three joint bends in degrees, a spread in degrees; thumb (out, bend1, bend2)
POSES = {
    'open':    dict(f=[(4, 4, 2), (2, 2, 2), (4, 4, 2), (8, 6, 4)], spread=9, thumb=(48, 8, 6)),
    'relaxed': dict(f=[(14, 22, 14), (18, 26, 16), (22, 28, 18), (26, 30, 20)], spread=4, thumb=(30, 16, 12)),
    'reach':   dict(f=[(2, 8, 6), (6, 12, 8), (10, 16, 10), (16, 20, 12)], spread=12, thumb=(56, 4, 10)),
    'claw':    dict(f=[(30, 55, 40), (30, 60, 45), (34, 60, 45), (38, 58, 40)], spread=14, thumb=(50, 30, 30)),
    'grip':    dict(f=[(60, 75, 50), (62, 80, 52), (64, 80, 54), (66, 78, 50)], spread=2, thumb=(20, 40, 30)),
    'fist':    dict(f=[(88, 96, 70), (90, 100, 72), (92, 100, 72), (94, 98, 70)], spread=0, thumb=(10, 50, 40)),
    'point':   dict(f=[(2, 2, 2), (88, 96, 70), (92, 100, 72), (94, 98, 70)], spread=4, thumb=(14, 46, 30)),
    'limp':    dict(f=[(24, 30, 20), (26, 34, 22), (30, 36, 24), (34, 36, 24)], spread=2, thumb=(18, 20, 16)),
}
FLEN = (0.92, 1.0, 0.94, 0.74); SEG = (0.46, 0.31, 0.23)


def hand(lay, wrist, ang, pose='relaxed', s=1.0, rgb=SKIN, side=1, glove=False, nails=True, nail_rgb=NAIL, chips=False, fat=1.0, view='back'):
    """one hand card. wrist = (x, y); ang = direction the hand points, degrees from straight down, positive turns it
    toward screen right; side = +1 if the thumb is on screen-left of the pointing direction (her right hand facing us),
    -1 for the other. s = scale (1.0: palm 56 long). view: 'back' (nails, knuckles, tendons) or 'palm' (palm lines, finger pads,
    no nails: nails are only ever on the back). Returns the fingertip points."""
    P = POSES[pose]; a = math.radians(ang); W = (lambda v: add(wrist, rot((v[0] * s, v[1] * s), a)))
    dark = GLOVE_D if glove else SKIN_D; g = 4 * fat if glove else 0
    sf = 1.0 * fat
    # the palm: a rounded trapezoid, wider at the knuckles, the heel of the thumb bulging
    palm = [(-17 - g * 0.5, -4), (17 + g * 0.5, -4), (25 + g, 28), (25 + g, 54), (-25 - g, 56), (-27 - g, 24)]
    palm = [(x * side, y) for x, y in palm]
    lay.fill([W(p) for p in palm], rgb)
    lay.fill([W((side * -18, 8)), W((side * -34 - g, 24)), W((side * -32 - g, 44)), W((side * -18, 46))], rgb)   # thenar
    tips = []
    for i, (bends, base_x, flen) in enumerate(zip(P['f'], (-18, -6, 6, 18), FLEN)):
        x = base_x * side; pos = (x, 52); d = math.radians(P['spread'] * (1.5 - i) * 0.6) * side          # spread outward
        L = 58 * flen; wid = (5.8 - 0.35 * i) * sf + g * 0.5
        for j, (seg, bend) in enumerate(zip(SEG, bends)):
            cum = math.radians(sum(bends[:j + 1]))                                          # a curl folds the finger toward us:
            th = d + cum * side * 0.18                                                        # it shortens, and leans a little
            nxt = add(pos, rot((0, L * seg * max(0.22, math.cos(cum * 0.75))), th))
            w0 = wid * (1.0 - 0.1 * j); w1 = wid * (0.9 - 0.12 * j)
            limb(lay, W(pos), W(nxt), w0 * s, w1 * s, rgb)
            pa, pb = W(pos), W(nxt); kk = rot((w0 * s, 0), a + th)                            # a fine edge so each finger reads
            lay.stroke([(pa[0] + kk[0], pa[1] + kk[1]), (pb[0] + kk[0] * 0.9, pb[1] + kk[1] * 0.9)], 0.9 * s, dark, taper=False)
            if j < 2:                                                                         # knuckle crease
                c = W(nxt); kk = rot((wid * 0.7 * s, 0), a + th)
                lay.stroke([(c[0] - kk[0], c[1] - kk[1]), (c[0] + kk[0], c[1] + kk[1])], 1.3 * s, dark, taper=False)
            pos = nxt
        tips.append(W(pos))
        if nails and not glove and view == 'back':                                           # the nail, on the back of the finger
            th = d + math.radians(sum(bends)) * side * 0.18
            if sum(bends) > 150: continue                                                     # a nail tucked into a fist is hidden
            c = W(add(pos, rot((0, -L * SEG[2] * 0.45 * max(0.22, math.cos(math.radians(sum(bends)) * 0.75))), th))); tv = rot((0, L * SEG[2] * 0.5 * s), a + th)
            if chips:                                                                         # a chip for a nail
                lay.stroke([(c[0] - tv[0] * 0.5, c[1] - tv[1] * 0.5), (c[0] + tv[0] * 0.5, c[1] + tv[1] * 0.5)], wid * 1.2 * s, (40, 44, 40), taper=False)
                lay.stroke([(c[0] - tv[0] * 0.3, c[1] - tv[1] * 0.3), (c[0] + tv[0] * 0.3, c[1] + tv[1] * 0.3)], wid * 0.5 * s, (190, 170, 90), taper=False)
            else:
                lay.stroke([(c[0] - tv[0] * 0.35, c[1] - tv[1] * 0.35), (c[0] + tv[0] * 0.35, c[1] + tv[1] * 0.35)], wid * 0.95 * s, nail_rgb, taper=False)
        if glove:                                                                             # the seam down each finger
            lay.stroke([W((x, 58)), tips[-1]], 1.2 * s, dark)
    # the thumb: metacarpal from the heel of the palm, then two segments
    to, b1, b2 = P['thumb']; base = (side * -22, 22); d0 = math.radians(to) * side
    m = add(base, rot((0, 24), d0)); limb(lay, W(base), W(m), (11 * sf + g * 0.5) * s, (9.5 * sf + g * 0.5) * s, rgb)
    p1 = add(m, rot((0, 20), d0 - math.radians(b1) * side)); limb(lay, W(m), W(p1), (9 * sf + g * 0.5) * s, (8 * sf + g * 0.5) * s, rgb)
    p2 = add(p1, rot((0, 17), d0 - math.radians(b1 + b2) * side)); limb(lay, W(p1), W(p2), (8 * sf + g * 0.5) * s, (6.5 * sf + g * 0.5) * s, rgb)
    if nails and not glove and view == 'back':
        c = W(add(p2, rot((0, -6), d0 - math.radians(b1 + b2) * side))); lay.oval(c[0], c[1], 5 * s, 6 * s, (40, 44, 40) if chips else nail_rgb)
    tips.insert(0, W(p2))
    if view == 'palm':                                                                        # palm lines
        lay.stroke([W((side * -26, 30)), W((side * -6, 22)), W((side * 22, 26))], 1.3 * s, dark)
        lay.stroke([W((side * -14, 44)), W((side * 6, 38)), W((side * 26, 40))], 1.2 * s, dark)
        lay.stroke([W((side * -12, 50)), W((side * -18, 34)), W((side * -16, 10))], 1.1 * s, dark)     # the life line round the thumb
    elif not glove:                                                                           # the back: knuckle bumps and tendons
        for bx in (-18, -6, 6, 18):
            lay.stroke([W((bx * side - 5, 50)), W((bx * side, 47)), W((bx * side + 5, 50))], 1.2 * s, dark)
            lay.stroke([W((bx * side * 0.4, 6)), W((bx * side * 0.85, 30)), W((bx * side, 44))], 0.8 * s, mix_(rgb, dark, 0.5))
    lay.shade([W((side * 28, 0)), W((side * 30, 56)), W((side * 10, 56)), W((side * 10, 0))], k=(0.84, 0.8, 0.8), blur=8 * s)
    lay.light(oval=(*W((side * -6, 26)), 18 * s, 18 * s), k=(1.12, 1.08, 1.04), blur=10 * s)
    if glove:                                                                                 # the ribbed cuff
        limb(lay, W((0, -36)), W((0, 0)), 36 * s, 34 * s, GLOVE_D, cap0=False, cap1=False)
        for k in range(5): lay.stroke([W((-34, -32 + k * 7)), W((34, -32 + k * 7))], 1.4 * s, (110, 50, 12), taper=False)
    return tips


# ================================================================ paper: grain, cut edges, card thickness
_GRAIN = {}


def grain():
    if 'g' not in _GRAIN:
        r = R(4040); f = noise(3, 41) * 0.5 + noise(14, 42) * 0.5
        lines = Image.new('L', (WS_ := 2160, HS_ := 3840), 128); d = ImageDraw.Draw(lines)
        for k in range(2600):                                                               # paper fibres
            x, y = r.uniform(0, WS_), r.uniform(0, HS_); a = r.uniform(0, math.pi); L = r.uniform(8, 40)
            d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=int(r.uniform(100, 160)), width=1)
        fib = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 128
        _GRAIN['g'] = (0.93 + 0.1 * f) * (0.97 + 0.03 * fib)
    return _GRAIN['g']


def card(lay, **kw):
    """a finished card: sprite with paper grain multiplied in, and a thin darker edge for its thickness"""
    kw.setdefault('rim', 2.0); kw.setdefault('shadow', (6, 10)); kw.setdefault('shadow_k', 0.5)
    im, off = sprite(lay, **kw)
    a = np.asarray(im, np.float32); g = grain()[off[1]:off[1] + a.shape[0], off[0]:off[0] + a.shape[1]]
    a[..., :3] *= g[..., None]
    alpha = a[..., 3] / 255
    edge = np.zeros_like(alpha); edge[3:, 3:] = alpha[:-3, :-3]                              # card thickness, down-right
    th = np.clip(edge - alpha, 0, 1)
    a[..., :3] = a[..., :3] * (1 - th[..., None]) + np.array((60, 54, 48), np.float32) * th[..., None]
    a[..., 3] = np.maximum(a[..., 3], th * 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), off


def pin(lay, p, s=1.0):
    """a brass split-pin at a joint"""
    lay.oval(p[0], p[1], 7 * s, 7 * s, BRASS); lay.dot(p[0] - 2 * s, p[1] - 2 * s, 2.2 * s, (240, 220, 150)); lay.dot(p[0] + 1.5 * s, p[1] + 1.5 * s, 1.6 * s, (120, 90, 40))


class _NeckAfterBack:
    """passes haru_head's drawing to a layer, slipping her neck in right after the first shape (the hair behind her)"""
    def __init__(s, lay, neck): s.l, s.neck, s.done = lay, neck, False
    def fill(s, pts, rgb, smooth=True, n=10):
        s.l.fill(pts, rgb, smooth)
        if not s.done: s.done = True; s.l.fill(s.neck, SKIN, smooth=False)
    def oval(s, *a): s.l.oval(*a)
    def stroke(s, *a, **kw): s.l.stroke(*a, **kw)


# ================================================================ Haru, jointed
class Haru:
    """front view. pose: dict of joint angles in degrees from straight down (positive = toward screen right):
    head (tilt), sh_r/el_r (her right arm, screen left), sh_l/el_l, hip_r/kn_r, hip_l/kn_l; hand_r/hand_l poses;
    glove_r/glove_l; face; x, y = the neck point; s = scale (1.0 is about 1700 px tall)."""
    def __init__(s, x=540, y=430, scale=1.0, **pose):
        s.x, s.y, s.k = x, y, scale
        s.p = dict(head=0, sh_r=-12, el_r=-6, sh_l=12, el_l=6, hip_r=-3, kn_r=0, hip_l=3, kn_l=0, hand_r='relaxed', hand_l='relaxed',
                   glove_r=True, glove_l=True, face='wide', chips=False, torso=0, view_r='back', view_l='back')
        s.p.update(pose)

    def joints(s):
        k, p = s.k, s.p; X, Y = s.x, s.y
        def go(o, ang, L): return add(o, rot((0, L * k), -math.radians(ang)))
        J = dict(neck=(X, Y))
        J['sh_r'] = (X - 112 * k, Y + 74 * k); J['sh_l'] = (X + 112 * k, Y + 74 * k)          # narrower, sloped shoulders
        J['hip_r'] = (X - 72 * k, Y + 540 * k); J['hip_l'] = (X + 72 * k, Y + 540 * k)
        J['el_r'] = go(J['sh_r'], p['sh_r'], 300); J['wr_r'] = go(J['el_r'], p['sh_r'] + p['el_r'], 270)
        J['el_l'] = go(J['sh_l'], p['sh_l'], 300); J['wr_l'] = go(J['el_l'], p['sh_l'] + p['el_l'], 270)
        J['kn_r'] = go(J['hip_r'], p['hip_r'], 370); J['an_r'] = go(J['kn_r'], p['hip_r'] + p['kn_r'], 340)
        J['kn_l'] = go(J['hip_l'], p['hip_l'], 370); J['an_l'] = go(J['kn_l'], p['hip_l'] + p['kn_l'], 340)
        return J

    def cards(s):
        """the cards, back to front: (Layer, sprite kwargs)"""
        k, p = s.k, s.p; J = s.joints(); out = []; seed = [500]
        def L():
            seed[0] += 1; return Layer(seed[0])
        for sd in ('l', 'r'):                                                                # legs
            th = L(); ux, uy, nx, ny, _ = limb(th, J['hip_' + sd], J['kn_' + sd], 56 * k, 30 * k, COVER, bulge=6 * k, at=0.2)
            th.stroke([J['hip_' + sd], J['kn_' + sd]], 1.6 * k, COVER_D)                          # seam
            th.stroke([add(J['kn_' + sd], (-30 * k, -40 * k)), add(J['kn_' + sd], (10 * k, -20 * k))], 2 * k, COVER_D)   # knee crease
            th.shade([add(J['hip_' + sd], (nx * 52 * k, 0)), add(J['kn_' + sd], (nx * 36 * k, 0)), J['kn_' + sd], J['hip_' + sd]], k=(0.82, 0.82, 0.86), blur=18 * k)
            pin(th, J['kn_' + sd], k); out.append(th)
            sh = L(); limb(sh, J['kn_' + sd], J['an_' + sd], 30 * k, 19 * k, COVER, bulge=6 * k, at=0.3)
            ux, uy, nx, ny, _ = limb(sh, J['an_' + sd], add(J['an_' + sd], (0, 64 * k)), 24 * k, 24 * k, BOOT)   # the boot
            sh.fill([add(J['an_' + sd], (-24 * k, 36 * k)), add(J['an_' + sd], ((58 if sd == 'l' else -58) * k, 70 * k)),
                     add(J['an_' + sd], ((58 if sd == 'l' else -58) * k, 90 * k)), add(J['an_' + sd], (-24 * k, 90 * k))], BOOT)
            for q in range(3): sh.stroke([add(J['an_' + sd], (-18 * k, (16 + q * 14) * k)), add(J['an_' + sd], (18 * k, (12 + q * 14) * k))], 1.6 * k, (90, 86, 80), taper=False)   # laces
            sh.stroke([add(J['an_' + sd], (-24 * k, 86 * k)), add(J['an_' + sd], ((58 if sd == 'l' else -58) * k, 96 * k))], 3 * k, (16, 14, 14), taper=False)   # sole
            out.append(sh)
        hk = 0.98 * k; hd = L(); top = s.y - 372 * hk
        neck = [(s.x - 21 * k, top + 290 * hk), (s.x + 21 * k, top + 290 * hk), (s.x + 19 * k, s.y + 40 * k), (s.x - 19 * k, s.y + 40 * k)]
        haru_head(_NeckAfterBack(hd, neck), s.x, top, hk, body=False)                         # the neck sits between her back hair and her face
        hd.shade([(s.x - 22 * k, top + 332 * hk), (s.x + 22 * k, top + 332 * hk), (s.x + 22 * k, top + 364 * hk), (s.x - 22 * k, top + 364 * hk)], k=(0.72, 0.68, 0.68), blur=8 * k)   # shadow under the chin
        hd.stroke([(s.x - 12 * k, s.y - 6 * k), (s.x, s.y + 8 * k), (s.x + 12 * k, s.y - 6 * k)], 1.4 * k, SKIN_D)   # the dip at the collarbone
        haru_face(hd, s.x, top, p['face'], hk)
        out.append(hd)
        t = L()                                                                              # torso: the coverall
        X, Y = s.x, s.y
        P = lambda dx, dy: (X + dx * k, Y + dy * k)
        t.fill([P(-132, 84), P(-100, 34), P(-34, 10), P(34, 10), P(100, 34), P(132, 84), P(128, 200), P(118, 270), P(88, 360), P(116, 450), P(134, 530), P(128, 596), P(-128, 596), P(-134, 530), P(-116, 450), P(-88, 360), P(-118, 270), P(-128, 200)], COVER)
        for sx in (-1, 1):                                                                  # a soft bust: shading under it, a fold line
            t.shade([P(sx * 20, 250), P(sx * 118, 250), P(sx * 110, 290), P(sx * 26, 292)], k=(0.82, 0.82, 0.88), blur=14 * k)
            t.stroke([P(sx * 24, 262), P(sx * 62, 274), P(sx * 104, 262)], 1.8 * k, COVER_D)
            t.light(oval=(*P(sx * 64, 210), 40 * k, 34 * k), k=(1.08, 1.07, 1.06), blur=20 * k)
        t.fill([P(-60, 6), P(-14, 10), P(0, 110), P(-40, 140), P(-96, 50)], COVER_D); t.fill([P(60, 6), P(14, 10), P(0, 110), P(40, 140), P(96, 50)], COVER_D)   # collar
        t.fill([P(-17, 0), P(17, 0), P(13, 70), P(-13, 70)], SKIN, smooth=False)
        t.stroke([P(0, 110), P(2, 600)], 4 * k, (60, 62, 70), taper=False)                         # the zip and its teeth
        for q in range(26): t.stroke([P(-5, 120 + q * 18), P(7, 120 + q * 18)], 1.6 * k, (150, 150, 156), taper=False)
        t.fill([P(-120, 170), P(-30, 170), P(-30, 280), P(-120, 280)], (96, 100, 108), smooth=False)   # chest pocket
        for q in range(9): t.stroke([P(-116 + q * 10, 175), P(-110 + q * 10, 175)], 1.2 * k, (160, 164, 170), taper=False)
        t.fill([P(-108, 120), P(-44, 120), P(-44, 210), P(-108, 210)], (234, 232, 224), smooth=False)   # the badge
        t.fill([P(-108, 120), P(-44, 120), P(-44, 136), P(-108, 136)], (176, 30, 34), smooth=False)
        t.fill([P(-102, 144), P(-78, 144), P(-78, 174), P(-102, 174)], (90, 96, 110), smooth=False); t.oval(*P(-90, 154), 6 * k, 7 * k, (200, 170, 150))
        for q in range(3): t.stroke([P(-72, 150 + q * 10), P(-50, 150 + q * 10)], 1.4 * k, (60, 60, 64), taper=False)
        t.fill([P(-96, 344), P(96, 344), P(98, 378), P(-98, 378)], COVER_D, smooth=False)            # the belt, cinched at the waist
        t.fill([P(-16, 340), P(16, 340), P(16, 382), P(-16, 382)], (150, 150, 156), smooth=False)
        for q in range(4):                                                                   # folds at the waist and chest
            t.stroke([P(-104 + q * 6, 296 + q * 10), P(-64 + q * 8, 340)], 1.6 * k, COVER_D)          # gathered into the belt
            t.stroke([P(104 - q * 6, 296 + q * 10), P(64 - q * 8, 340)], 1.6 * k, COVER_D)
            t.stroke([P(-80 + q * 10, 382), P(-110 + q * 6, 440 + q * 12)], 1.6 * k, COVER_D)
        t.fill([P(84, 40), P(130, 30), P(140, 140), P(96, 150)], (36, 36, 40), smooth=False)        # the radio at her shoulder
        t.fill([P(92, 52), P(126, 46), P(130, 74), P(96, 80)], (70, 90, 70), smooth=False)
        t.stroke([P(120, 32), P(126, -40)], 4 * k, (28, 28, 30), taper=False)
        t.stroke([P(112, 146)] + [P(112 + 8 * math.sin(q * 1.3), 160 + q * 16) for q in range(10)], 2 * k, (26, 26, 28))
        t.shade([P(60, 0), P(150, 40), P(118, 600), P(40, 600)], k=(0.8, 0.8, 0.86), blur=40 * k)
        t.light(oval=(*P(-70, 220), 70 * k, 120 * k), k=(1.1, 1.08, 1.06), blur=40 * k)
        for sd in ('r', 'l'): pin(t, J['hip_' + sd], k)
        out.append(t)
        for sd, side in (('r', 1), ('l', -1)):                                               # arms, front
            ua = L(); limb(ua, J['sh_' + sd], J['el_' + sd], 33 * k, 25 * k, COVER, bulge=3 * k, at=0.25)
            ua.stroke([add(J['sh_' + sd], (0, 20 * k)), J['el_' + sd]], 1.4 * k, COVER_D)
            ua.stroke([add(J['el_' + sd], (-24 * k, -20 * k)), add(J['el_' + sd], (18 * k, -8 * k))], 1.8 * k, COVER_D)
            pin(ua, J['sh_' + sd], k); out.append(ua)
            fa = L(); limb(fa, J['el_' + sd], J['wr_' + sd], 25 * k, 17 * k, COVER, bulge=3 * k, at=0.3)
            fa.stroke([add(J['wr_' + sd], (-22 * k, -16 * k)), add(J['wr_' + sd], (22 * k, -16 * k))], 3 * k, COVER_D, taper=False)   # the cuff
            pin(fa, J['el_' + sd], k); out.append(fa)
            h = L(); ang = p['sh_' + sd] + p['el_' + sd]
            gl = p['glove_' + sd]
            hand(h, J['wr_' + sd], -ang, p['hand_' + sd], 1.42 * k, GLOVE if gl else SKIN, side=side, glove=gl, chips=p['chips'] and sd == 'r', view=p['view_' + sd])
            pin(h, J['wr_' + sd], k); out.append(h)
        return out

    def render(s, cv):
        """paint every card onto a 2x RGBA canvas, back to front"""
        for lay in s.cards():
            im, off = card(lay, rim_rgb=(205, 196, 180)); cv.alpha_composite(im, tuple(int(o) for o in off))
        return cv


def stage(seed=9, top=(46, 40, 38), bot=(18, 16, 16)):
    cv = background(top, bot, seed); im = Image.fromarray(np.clip(cv, 0, 255).astype('uint8')).convert('RGBA')
    return im


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cv = stage()
    Haru(540, 430, 0.86, sh_r=-130, el_r=-20, hand_r='reach', glove_r=False, sh_l=14, el_l=10, hand_l='relaxed', face='wide',
         hip_r=-4, hip_l=4).render(cv)
    cv.convert('RGB').resize((1080, 1920), Image.LANCZOS).save(os.path.join(OUT, 'haru_rig.png'))
    hs = stage(11, (60, 52, 46), (40, 34, 30))                                                 # the hand library
    names = list(POSES)
    for i, nm in enumerate(names):
        for g in (False, True):
            lay = Layer(900 + i * 2 + g)
            x = 140 + (i % 4) * 260; y = 260 + (i // 4) * 900 + g * 420
            hand(lay, (x, y), 0, nm, 2.0, GLOVE if g else SKIN, side=1, glove=g)
            im, off = card(lay, rim_rgb=(205, 196, 180)); hs.alpha_composite(im, tuple(int(o) for o in off))
    d = ImageDraw.Draw(hs)
    from PIL import ImageFont
    f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 56)
    for i, nm in enumerate(names): d.text(((140 + (i % 4) * 260) * 2, (180 + (i // 4) * 900) * 2), nm, font=f, fill=(240, 230, 210), anchor='mm')
    hs.convert('RGB').resize((1080, 1920), Image.LANCZOS).save(os.path.join(OUT, 'hands.png'))
    print('ok')
