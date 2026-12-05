"""SCP-001, the Watcher: the final giant, cut into pieces that can move (16:9, paper cut-out, 2x sprites).
    py giant.py            -> out/sprites/giant/<piece>.png + meta.json, out/sprites/eyes/<look>_<lid>.png,
                              out/giant_full.jpg, out/giant_head.jpg, out/giant_hands.jpg (previews composed from the pieces)
    py giant.py --compose  -> previews only (pieces already cut)
Pieces, back to front: rings (turn slowly), wing_l / wing_r (pivot at the shoulder), body (robe, arms), fire_0..2 (the blade,
three flicker frames), hilt (guard with its own eye, grip), hands (long grey fingers round the grip), face (the crossed wings).
Eyes are not painted on: meta.json lists every eye (piece, x, y, size, angle) and the eye atlas holds 5 looks x 3 lids,
so each eye can blink and turn on its own when animated."""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import concepts as C                                                  # sets the 1920x1080 canvas, the world and the helpers
from paper import Layer, sprite, put, glow, R, SS
ROOT = os.path.join(HERE, 'out', 'sprites'); GD = os.path.join(ROOT, 'giant'); ED = os.path.join(ROOT, 'eyes')
CX, FOOT = C.CX, C.FOOT
TOP = 190; U = (FOOT - TOP) / 9.5; SH = TOP + U * 1.2; HILT = SH + U * 2.25
ASH, ASH_D, BONE, ROBE, ROBE_L = C.ASH, C.ASH_D, C.BONE, (74, 40, 38), (112, 62, 52)
INKC = (34, 26, 26); SKIN = (150, 142, 134); NAIL = (24, 18, 18)
LOOKS = {'c': (0, 0), 'l': (-1, 0), 'r': (1, 0), 'u': (0, -1), 'd': (0, 1)}; LIDS = {'o': 1.0, 'h': 0.5, 's': 0.06}


# ---------------------------------------------------------------- the feathers, better
def feather(l, x, y, ang, ln, wd, col, line, bend=0.0, tip=None):
    """a ragged feather that curves (bend), with a shaft, a notched edge and a darker tip"""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v):
        v = v + bend * (u / ln) ** 2 * ln; return (x + u * ca - v * sa, y + u * sa + v * ca)
    l.fill([P(0, -wd * 0.5), P(ln * 0.35, -wd * 0.62), P(ln * 0.62, -wd * 0.5), P(ln * 0.66, -wd * 0.3), P(ln * 0.8, -wd * 0.34), P(ln, 0),
            P(ln * 0.86, wd * 0.18), P(ln * 0.88, wd * 0.36), P(ln * 0.6, wd * 0.52), P(ln * 0.3, wd * 0.58), P(0, wd * 0.5)], col)
    if tip: l.fill([P(ln * 0.7, -wd * 0.42), P(ln, 0), P(ln * 0.86, wd * 0.2), P(ln * 0.74, wd * 0.4)], tip)
    shaft = tuple(int(v * 0.72) for v in col)
    l.stroke([P(2, 0), P(ln * 0.5, 0), P(ln * 0.9, 0)], max(0.9, wd * 0.05), shaft)
    for q in (0.3, 0.5, 0.7): l.stroke([P(ln * q, 0), P(ln * (q + 0.1), -wd * 0.4)], 0.7, shaft)


def wing(l, k, r):
    """one great wing: an arm bone from the shoulder to the tip, four rows of feathers, longest and darkest underneath"""
    root, tip = (CX + k * U * 0.9, SH + 30), (CX + k * 740, 110)
    arm = lambda t: (root[0] + (tip[0] - root[0]) * t, root[1] + (tip[1] - root[1]) * t - math.sin(t * math.pi) * 60)
    for scale, col, n, tipc in ((1.0, (70, 62, 58), 34, (30, 24, 24)), (0.78, ASH_D, 34, (50, 42, 40)), (0.55, ASH, 30, None), (0.32, BONE, 26, None)):
        for i in range(n):
            t = i / (n - 1) + r.uniform(-0.012, 0.012); x, y = arm(t)
            ang = math.pi / 2 - k * (0.12 + 0.6 * t) + r.uniform(-0.07, 0.07)
            ln = 320 * scale * (0.45 + 0.75 * t) * r.uniform(0.82, 1.12); m = r.uniform(0.84, 1.06)
            feather(l, x, y, ang, ln, 24 * (0.7 + scale * 0.5), tuple(int(v * m) for v in col), INKC, bend=k * r.uniform(-0.05, 0.12), tip=tipc)
    l.stroke([arm(i / 24) for i in range(25)], 9, (58, 50, 46))
    for t in (0.33, 0.66): l.dot(*arm(t), 7, (58, 50, 46))                           # the knuckles of the wing
    l.vgrad(80, 700, (1.05, 1.0, 0.96), (0.62, 0.55, 0.55))
    return root, arm


def eyes_on_wing(arm, k, r, n=30):
    out = []
    for i in range(n):
        t = r.uniform(0.08, 0.95); x, y = arm(t)
        out.append(dict(x=round(x + k * r.uniform(-10, 10), 1), y=round(y + r.uniform(30, 210) * (0.5 + 0.7 * t), 1), s=round(r.uniform(0.7, 1.45), 2), a=round(r.uniform(-0.4, 0.4), 2)))
    return out


# ---------------------------------------------------------------- the pieces
def p_rings(r):
    l = Layer(601); eyes = []
    for (rx, ry, tilt) in ((300, 120, 0.35), (280, 110, -0.5)):
        pts = C.ring(l, CX, TOP + U * 0.4, rx, ry, tilt, 24, (150, 112, 58), (40, 28, 20))
        for j in range(0, 72, 4): l.stroke([pts[j], pts[j + 1]], 1.4, (90, 64, 34))                 # bands of beaten bronze
        for p in pts[::6]: eyes.append(dict(x=round(p[0], 1), y=round(p[1], 1), s=0.85, a=tilt))
    return l, eyes


def p_body(r):
    l = Layer(602)
    robe = [(CX - U * 1.05, SH), (CX - U * 1.15, SH + U * 1.2), (CX - U * 0.95, SH + U * 3), (CX - U * 1.1, FOOT - U * 1.2), (CX - U * 1.55, FOOT),
            (CX - U * 1.55, FOOT), (CX + U * 1.55, FOOT), (CX + U * 1.55, FOOT), (CX + U * 1.1, FOOT - U * 1.2), (CX + U * 0.95, SH + U * 3),
            (CX + U * 1.15, SH + U * 1.2), (CX + U * 1.05, SH), (CX, SH - U * 0.1)]
    l.fill(robe, ROBE, smooth=False)
    l.fill([(CX - U * 0.4, SH + U * 2.4), (CX + U * 0.4, SH + U * 2.4), (CX + U * 0.6, FOOT), (CX - U * 0.6, FOOT)], (46, 24, 24), smooth=False)        # the inner robe, darker
    for i in range(12):                                                                              # the hem, torn into strips
        x = CX - U * 1.55 + i * U * 0.27
        l.fill([(x, FOOT - 6), (x + U * 0.27, FOOT - 6), (x + U * 0.14 + r.uniform(-6, 6), FOOT + 8 + r.uniform(0, 16))], ROBE, smooth=False)
    for dx in (-0.85, -0.55, 0.55, 0.85): l.stroke([(CX + dx * U * 0.9, SH + U * 1.4), (CX + dx * U * 1.6, FOOT - 8)], 2.2, (40, 20, 20))
    for y in np.arange(SH + U * 2.6, FOOT - 30, 26):                                                  # stitched burns down the inner robe
        l.stroke([(CX - U * 0.35, y), (CX - U * 0.3, y + 8)], 1.4, (120, 70, 50)); l.stroke([(CX + U * 0.35, y), (CX + U * 0.3, y + 8)], 1.4, (120, 70, 50))
    for k in (-1, 1):                                                                                # long arms; the elbows too low
        l.capsule((CX + k * U * 1.0, SH + U * 0.25), (CX + k * U * 1.3, SH + U * 2.0), U * 0.24, U * 0.17, ROBE_L)
        l.capsule((CX + k * U * 1.3, SH + U * 2.0), (CX + k * U * 0.3, HILT - U * 0.05), U * 0.17, U * 0.12, ROBE_L)
        l.stroke([(CX + k * U * 1.18, SH + U * 0.3), (CX + k * U * 1.45, SH + U * 2.0), (CX + k * U * 0.4, HILT - U * 0.2)], 2.4, (196, 120, 84))
        for j in range(4): l.stroke([(CX + k * U * (1.3 - j * 0.22), SH + U * (2.0 + j * 0.03)), (CX + k * U * (1.28 - j * 0.22), SH + U * (2.1 + j * 0.03))], 1.6, (60, 30, 28))
    l.light(oval=(CX, FOOT - U * 2, U * 0.9, U * 3), k=(1.55, 1.2, 1.0), blur=60)                      # the sword lights it from below
    l.shade(oval=(CX + U * 1.1, SH + U * 2, U * 0.6, U * 3.5), k=(0.6, 0.55, 0.6), blur=50)
    l.hatch(oval=(CX + U * 1.0, SH + U * 3, U * 0.6, U * 3), strength=0.25, seed=3)
    eyes = []
    for i in range(16):
        ex = r.uniform(U * 0.65, U * 1.2) * (1 if i % 2 else -1)
        eyes.append(dict(x=round(CX + ex, 1), y=round(r.uniform(SH + U * 3, FOOT - 40), 1), s=round(r.uniform(0.6, 1.0), 2), a=round(r.uniform(-0.3, 0.3), 2)))
    return l, eyes


def p_fire(seed):
    """the blade as a flame, one flicker frame"""
    l = Layer(700 + seed); r = R(710 + seed); x, top, bot, w = CX, HILT + U * 0.3, FOOT - 4, 13
    l.fill([(x - w, top + 30), (x, top - 20), (x + w, top + 30), (x + w * 0.8, bot - 40), (x, bot + 6), (x - w * 0.8, bot - 40)], (255, 120, 36))
    for i in range(int((bot - top) / 24)):
        y = bot - 30 - i * 24
        for k in (-1, 1):
            e = x + k * w * 0.8; h = r.uniform(26, 64)
            l.fill([(e, y + 10), (e + k * r.uniform(8, 20), y - 6), (e + k * 6, y - h * 0.6), (e + k * r.uniform(8, 18), y - h), (e + k * 2, y - h * 0.4)], (255, 150 + int(r.uniform(-20, 20)), 44))
    l.fill([(x - w * 0.36, top + 30), (x, top), (x + w * 0.36, top + 30), (x + w * 0.3, bot - 50), (x, bot - 10), (x - w * 0.3, bot - 50)], (255, 244, 200))
    for _ in range(10):                                                                              # sparks
        sx, sy = x + r.uniform(-60, 60), r.uniform(top, bot); l.dot(sx, sy, r.uniform(1, 2.4), (255, 210, 120))
    return l


def p_hilt():
    l = Layer(720); x, top, w = CX, HILT + U * 0.3, 13; G = C.GOLD
    l.fill([(x - w * 4.8, top - 4), (x - w * 5.6, top - 20), (x - w * 1.2, top - 12), (x + w * 1.2, top - 12), (x + w * 5.6, top - 20), (x + w * 4.8, top - 4), (x + w, top + 8), (x - w, top + 8)], G, smooth=False)
    l.stroke([(x - w * 5.4, top - 16), (x + w * 5.4, top - 16)], 1.6, C.GOLD_D)
    l.fill([(x - w * 0.7, top - 14), (x + w * 0.7, top - 14), (x + w * 0.7, top - U * 0.95), (x - w * 0.7, top - U * 0.95)], (70, 46, 32), smooth=False)
    for y in np.arange(top - U * 0.9, top - 16, 9): l.stroke([(x - w * 0.7, y), (x + w * 0.7, y + 5)], 1.4, (40, 26, 18), taper=False)
    l.dot(x, top - U * 1.02, w * 1.2, G); l.dot(x, top - U * 1.02, w * 0.5, C.GOLD_D)
    return l, [dict(x=x, y=round(top - 8, 1), s=0.7, a=0.0)]                                         # an eye in the guard


def p_hands():
    """two long grey hands, one above the other on the grip: fingers far too long, knuckled, each outlined, black pointed nails"""
    l = Layer(730); x = CX; gtop = HILT + U * 0.3 - U * 0.95; OUT = (40, 34, 34)
    for k, y0 in ((-1, gtop + U * 0.18), (1, gtop + U * 0.55)):
        hx = x + k * U * 0.42
        l.fill([(hx + k * U * 0.18, y0 - U * 0.16), (hx + k * U * 0.3, y0 + U * 0.02), (hx + k * U * 0.2, y0 + U * 0.3), (hx - k * U * 0.12, y0 + U * 0.3), (hx - k * U * 0.16, y0 - U * 0.12)], SKIN)
        l.stroke([(hx + k * U * 0.18, y0 - U * 0.16), (hx + k * U * 0.3, y0 + U * 0.02), (hx + k * U * 0.2, y0 + U * 0.3)], 2.2, OUT)
        for j in range(3): l.stroke([(hx + k * U * 0.2, y0 - U * 0.08 + j * U * 0.1), (hx - k * U * 0.1, y0 - U * 0.06 + j * U * 0.1)], 1.2, (112, 104, 98))
        for j in range(4):                                             # fingers: across the grip, round the far side, down
            y = y0 - U * 0.1 + j * U * 0.105
            pts = [(hx - k * U * 0.1, y), (x + k * U * 0.02, y - U * 0.03), (x - k * U * 0.16, y - U * 0.02), (x - k * U * 0.3, y + U * 0.05), (x - k * U * 0.34, y + U * 0.16)]
            l.stroke(pts, U * 0.095, OUT, taper=False); l.stroke(pts, U * 0.065, SKIN, taper=False)
            for q in pts[1:4]: l.stroke([(q[0] - U * 0.02, q[1] - U * 0.02), (q[0] + U * 0.02, q[1] + U * 0.02)], 1.2, (100, 92, 88))
            ex, ey = pts[-1]; l.fill([(ex - U * 0.035, ey - U * 0.01), (ex + U * 0.035, ey - U * 0.01), (ex, ey + U * 0.09)], NAIL, smooth=False)
        tx = hx - k * U * 0.05                                         # the thumb, laid over the fingers
        l.stroke([(hx + k * U * 0.05, y0 + U * 0.24), (tx - k * U * 0.12, y0 + U * 0.3), (tx - k * U * 0.26, y0 + U * 0.26)], U * 0.1, OUT, taper=False)
        l.stroke([(hx + k * U * 0.05, y0 + U * 0.24), (tx - k * U * 0.12, y0 + U * 0.3), (tx - k * U * 0.26, y0 + U * 0.26)], U * 0.07, SKIN, taper=False)
    l.shade(oval=(x + U * 0.4, gtop + U * 0.6, U * 0.4, U * 0.5), k=(0.72, 0.7, 0.74), blur=12)
    return l


def p_face(r):
    l = Layer(740)
    for k in (-1, 1):
        for i in range(18):
            t = i / 17; x = CX + k * U * 0.8 - k * U * 2.0 * t; y = SH + U * 0.2 - (U * 3.0) * t
            feather(l, x, y, math.pi / 2 + k * (1.0 - 0.6 * t) + r.uniform(-0.1, 0.1), U * (1.0 + 0.6 * t), U * 0.34,
                    ASH if i % 2 else (150, 140, 126), INKC, bend=-k * 0.08, tip=(60, 52, 50))
    l.fill([(CX - U * 0.42, TOP + U * 0.6), (CX + U * 0.42, TOP + U * 0.6), (CX + U * 0.36, TOP + U * 1.3), (CX - U * 0.36, TOP + U * 1.3)], (20, 12, 12))   # the gap
    return l, [dict(x=CX, y=round(TOP + U * 0.95, 1), s=2.6, a=0.0, face=True)]


def cut():
    os.makedirs(GD, exist_ok=True); os.makedirs(ED, exist_ok=True); r = R(600); meta = {'pieces': {}, 'eyes': [], 'pivots': {}}
    def keep(name, lay, **kw):
        im, off = sprite(lay, **kw); im.save(os.path.join(GD, name + '.png')); meta['pieces'][name] = list(off); print(' ', name, im.size)
    plate = C.sky((6, 2, 6), (48, 14, 12), 501, stars=160); C.gate_behind(plate, 502, glowc=(120, 220, 160))
    glow(plate, CX, 820, 900, (200, 40, 20), 0.35); C.desert(plate, 503, lit=(1.2, 0.85, 0.7)); C.scorch(plate, 504); C.scale_cue(plate, 512)
    Image.fromarray(np.clip(plate, 0, 255).astype('uint8')).save(os.path.join(GD, 'plate.jpg'), quality=92)
    l, e = p_rings(r); keep('rings', l, rim_rgb=(200, 150, 90), shadow=None, wash=0.06); meta['eyes'] += [dict(d, piece='rings') for d in e]
    for k, nm in ((-1, 'wing_l'), (1, 'wing_r')):
        l = Layer(610 + k); root, arm = wing(l, k, r); keep(nm, l, rim_rgb=(140, 120, 104), shadow=None, wash=0.08, pool=0.25)
        meta['pivots'][nm] = [round(root[0], 1), round(root[1], 1)]; meta['eyes'] += [dict(d, piece=nm) for d in eyes_on_wing(arm, k, r)]
    l, e = p_body(r); keep('body', l, rim_rgb=(150, 80, 60), shadow=None, wash=0.1, pool=0.3); meta['eyes'] += [dict(d, piece='body') for d in e]
    for i in range(3): keep(f'fire_{i}', p_fire(i), rim_rgb=(255, 200, 120), shadow=None, wash=0.02, pool=0.05)
    l, e = p_hilt(); keep('hilt', l, rim_rgb=(255, 220, 160), shadow=None, wash=0.02); meta['eyes'] += [dict(d, piece='hilt') for d in e]
    keep('hands', p_hands(), rim_rgb=(90, 84, 80), shadow=(2, 4), wash=0.05)
    l, e = p_face(r); keep('face', l, rim_rgb=(160, 140, 120), shadow=(4, 8), wash=0.06, pool=0.2); meta['eyes'] += [dict(d, piece='face') for d in e]
    meta['order'] = ['rings', 'wing_l', 'wing_r', 'body', 'fire', 'hilt', 'hands', 'face']
    json.dump(meta, open(os.path.join(GD, 'meta.json'), 'w'), indent=1)
    for lk, (lx, ly) in LOOKS.items():                                                               # the eye atlas: drawn at size 2
        for ld, op in LIDS.items():
            l = Layer(800); C.evil_eye(l, CX, 540, 2.0, 0.0, (lx, ly), open_=op)
            im, off = sprite(l, cut=False, wash=0.02, pool=0); im.save(os.path.join(ED, f'{lk}_{ld}.png'))
            json.dump({'cx': CX * SS - off[0], 'cy': 540 * SS - off[1]}, open(os.path.join(ED, f'{lk}_{ld}.json'), 'w'))
    print('eyes', len(meta['eyes']))


# ---------------------------------------------------------------- compose (the preview, and what anim.py will do per frame)
_EYE = {}


def eye_img(look, lid):
    k = f'{look}_{lid}'
    if k not in _EYE: _EYE[k] = (Image.open(os.path.join(ED, k + '.png')), json.load(open(os.path.join(ED, k + '.json'))))
    return _EYE[k]


def compose(fire=0, look=None, lid=None, seed=1):
    """the whole giant over its plate, at 2x. look/lid: one state for every eye, or None for a random mix"""
    meta = json.load(open(os.path.join(GD, 'meta.json'))); r = R(seed)
    im = Image.open(os.path.join(GD, 'plate.jpg')).convert('RGBA')
    def paste(nm): im.alpha_composite(Image.open(os.path.join(GD, nm + '.png')), tuple(meta['pieces'][nm]))
    def eyes(piece):
        for e in meta['eyes']:
            if e['piece'] != piece: continue
            lk = look or ('c' if e.get('face') else r.choice(list(LOOKS))); ld = lid or ('o' if e.get('face') else r.choice(['o', 'o', 'h']))
            src, c = eye_img(lk, ld); s = e['s'] / 2.0
            ei = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS).rotate(-math.degrees(e['a']), Image.BICUBIC, expand=True)
            im.alpha_composite(ei, (int(e['x'] * SS - ei.width / 2), int(e['y'] * SS - ei.height / 2)))
    for nm in meta['order']:
        paste(f'fire_{fire}' if nm == 'fire' else nm); eyes(nm)
    a = np.asarray(im.convert('RGB'), np.float32)
    glow(a, CX, (HILT + FOOT) / 2, 260, (255, 130, 40), 0.3); glow(a, CX, TOP + U * 0.4, 300, (255, 170, 80), 0.12)
    glow(a, CX, TOP + U * 0.95, 60, (255, 200, 60), 0.3)
    return a


def grade(a, path, box=None, out=None):
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    if box: im = im.crop(tuple(int(v * SS) for v in box))
    im = im.resize(out or (1920, 1080), Image.LANCZOS)
    b = np.asarray(im, np.float32); b = (b - 128) * 1.06 + 128
    H_, W_ = b.shape[:2]; yy, xx = np.mgrid[0:H_, 0:W_]; v = np.hypot((xx - W_ / 2) / (W_ * 0.6), (yy - H_ / 2) / (H_ * 0.56))
    b *= (1 - 0.6 * np.clip(v - 0.4, 0, 1) ** 1.2)[..., None]; b += R(5).normal(0, 2.5, (H_, W_, 1))
    Image.fromarray(np.clip(b, 0, 255).astype('uint8')).save(path, quality=92)


if __name__ == '__main__':
    if '--compose' not in sys.argv: cut()
    a = compose()
    O = os.path.join(HERE, 'out')
    grade(a, os.path.join(O, 'giant_full.jpg'))
    grade(a, os.path.join(O, 'giant_head.jpg'), box=(CX - 420, TOP - 140, CX + 420, TOP - 140 + 472.5))
    grade(a, os.path.join(O, 'giant_hands.jpg'), box=(CX - 240, HILT - 170, CX + 240, HILT - 170 + 270))
    print('ok')
