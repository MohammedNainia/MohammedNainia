"""Cut-out sets for SCP-004 THE 12 RUSTY KEYS AND THE DOOR (long-form, 16:9, 1920x1080), paper painter, 2x sprites, like episodes 1-3.
    py sets.py [set ...]   ->  out/sprites/<set>/plate.jpg, <piece>.png, meta.json and out/sprites/<set>_sheet.jpg
The door and the keys are the Short's designs (keys/art/sets.py: door_art, key_art), drawn here at 16:9 through TL.
  lock     ECU of the lock plate; a key seen end-on (its bow), turning
  door     outside: the factory wall, the barn door (opens on its hinge), the black behind it, the warp inside it, teens,
           the boy, a paper man in five pieces, scraps, sheets, the stain, guards, the key ring
  keys     the twelve keys on numbered tags on a table (7: green dot, 12: red cross), the lockbox rim, a glint, a stamp
  field    1949: grass, fence, FEDERAL PROPERTY sign, the factory on the rise; four teens, three running, a search line, the sheriff
  factory  inside: the door on the far wall, the lockbox and its lid, twelve men in orange, guards, survivors, the man held down
  room7    the key 7 room: black; the lit door frame, researchers, torches; Site-62's island: shelves, crates, servers, lamps,
           staff, a man at a desk; the shapes in the dark, and one too big
  office   the manager's office: the crate and its lid, key 7, a tin cup; the inside of the crate (deep)
  green    the creature, only part of it: skin, pores, a wet fold, the edge of an eye and its lid
  faces    close-ups: the key 12 survivor, a Site-62 staffer in the dark, the survivor years later
  therapy  a small room: the survivor, older; the doctor; the shapes round his head
  city     2003: a night skyline, the windows of six blocks
  grave    rain: a family at a coffin
  file     the desk: folder, title, maps, pins, body card, globe, calendar, log, memo, badge, tag, warhead, timer, stamps
Shots: ../shotlist.txt"""
import os, sys, json, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); HOR = os.path.join(HERE, '..', '..')
A1 = os.path.join(HOR, 'scp001_long', 'art'); sys.path.insert(0, A1)
import concepts as C                                                   # sets the 1920x1080 canvas
import paper
from paper import Layer, sprite, background, glow, put, R, INK, SS, WS, HS
from folk import Man


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


S1 = _load('sets001', os.path.join(A1, 'sets.py'))                     # episode 1's helpers: text_on, stamp, logo, graded, the desk
KS = _load('keys_sets', os.path.join(HOR, 'keys', 'art', 'sets.py'))   # the Short's door and keys
from puppet import hand, limb, SKIN, GLOVE
text_on, stamp, logo, graded, at = S1.text_on, S1.stamp, S1.logo, S1.graded, S1.at
FI, FC, FCB = S1.FI, S1.FC, S1.FCB
PAPER, MANILA, RED = S1.PAPER, S1.MANILA, S1.RED
TL, door_art, key_art, mix = KS.TL, KS.door_art, KS.key_art, KS.mix
PLANK, IRONK, RUSTK, BRICK, BRICK_D, GRASS, ORANGE, SKIN_G = KS.PLANK, KS.IRONK, KS.RUSTK, KS.BRICK, KS.BRICK_D, KS.GRASS, KS.ORANGE, KS.SKIN_G
CONC, CONC_D, HAZ, OLIVE, STEEL, STEEL_D = KS.CONC, KS.CONC_D, KS.HAZ, KS.OLIVE, KS.STEEL, KS.STEEL_D
ROOT = os.path.join(HERE, 'out', 'sprites')
SETS = {}
NONE = dict(shadow=None, cut=False, wash=0, pool=0)


def piece_set(fn): SETS[fn.__name__] = fn; return fn


def save(name, plate, pieces, extra=None):
    """pieces: name -> (Layer, sprite kwargs[, post(im, off)]) or ('img', RGBA at 2x, (ox, oy) at 2x); x_ pieces stay off the sheet"""
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True); meta = {}
    pl = Image.fromarray(np.clip(plate, 0, 255).astype('uint8')); pl.save(os.path.join(d, 'plate.jpg'), quality=92)
    sheet = pl.convert('RGBA')
    for k, v in pieces.items():
        if v[0] == 'img': im, off = v[1], v[2]
        else:
            im, off = sprite(v[0], **v[1])
            if len(v) > 2 and v[2]: v[2](im, off)
        im.save(os.path.join(d, k + '.png')); meta[k] = [int(off[0]), int(off[1])]
        if not k.startswith('x_'): sheet.alpha_composite(im, (int(off[0]), int(off[1])))
        print(' ', name, k, im.size)
    json.dump({'pieces': meta, **(extra or {})}, open(os.path.join(d, 'meta.json'), 'w'))
    graded(sheet.convert('RGB')).resize((960, 540), Image.LANCZOS).save(os.path.join(ROOT, name + '_sheet.jpg'), quality=88)


def man(x, y, k, seed, after=None, rim=(170, 160, 150), **pose):
    l = Layer(seed); m = Man(x, y, k, **pose); m.draw(l)
    if after: after(l, m)
    return (l, dict(rim_rgb=rim, shadow=(4, 6)))


def feet(y_feet, k): return y_feet - 1310 * k                          # the neck point that puts a Man's feet on y_feet


def crops(lay, kw, boxes):
    """cut one finished sprite into pieces along boxes [(x0, y0, x1, y1)] in canvas px: [('img', im, off), ...]"""
    im, off = sprite(lay, **kw); out = []
    for (x0, y0, x1, y1) in boxes:
        b = (int(x0 * SS - off[0]), int(y0 * SS - off[1]), int(x1 * SS - off[0]), int(y1 * SS - off[1]))
        b = (max(0, b[0]), max(0, b[1]), min(im.width, b[2]), min(im.height, b[3]))
        c = im.crop(b); out.append(('img', c, (off[0] + b[0], off[1] + b[1])))
    return out


COAT = dict(shirt=(230, 230, 224), shirt_d=(186, 186, 180), pants=(70, 72, 80), pants_d=(50, 52, 58), boots=(30, 28, 28))
GUARD = dict(shirt=(70, 76, 84), shirt_d=(50, 54, 60), pants=(60, 64, 70), pants_d=(42, 44, 50), boots=(26, 24, 24), hair='helmet', hair_c=(40, 32, 28))
DCLASS = dict(shirt=ORANGE, shirt_d=(160, 72, 20), pants=(200, 96, 28), pants_d=(150, 66, 18), boots=(30, 28, 28))
STAFF = dict(shirt=(84, 96, 110), shirt_d=(60, 70, 82), pants=(70, 80, 92), pants_d=(50, 58, 66), boots=(30, 28, 28))
TEENS = [dict(shirt=(226, 222, 206), shirt_d=(180, 176, 160), pants=(70, 80, 110), pants_d=(50, 58, 80), hair='short', hair_c=(120, 80, 40)),
         dict(shirt=(160, 60, 50), shirt_d=(120, 42, 36), pants=(90, 80, 64), pants_d=(64, 56, 44), hair='short', hair_c=(40, 30, 24)),
         dict(shirt=(110, 140, 170), shirt_d=(80, 104, 130), pants=(70, 64, 56), pants_d=(50, 46, 40), hair='short', hair_c=(200, 170, 110)),
         dict(shirt=(200, 180, 120), shirt_d=(156, 140, 90), pants=(60, 66, 80), pants_d=(44, 48, 58), hair='short', hair_c=(80, 50, 30))]
EYES_COVER = dict(sh_r=-141, el_r=-133, sh_l=141, el_l=133, hand_r='open', hand_l='open')     # both hands at the eyes
WATCH = dict(sh_l=10, el_l=-130, hand_l='relaxed', look=(0.4, 1))                                # a wrist raised across the chest


def tag_num(im, off, P, n, s=1.0):
    """write a key's number on its tag (P: the tag centre key_art returned)"""
    text_on(im, off, P[0] + 18 * s, P[1] + 2 * s, str(n), FCB, 22 * s, (40, 36, 34))


def tagkind(n): return (n, 'green') if n == 7 else ((n, 'red') if n == 12 else (n, None))


# ================================================================ lock: the plate up close, the key end-on
@piece_set
def lock():
    cv = background((10, 9, 8), (4, 4, 4), 101)
    d = Layer(102); door_art(TL(d, 3.0, 900, 540, 710, 1010)); put(cv, d, shadow=None, rim_rgb=(120, 110, 96), wash=0.05, pool=0.3)
    pcs = {}
    k = Layer(103)                                                                       # the bow, seen end-on: a ring of rusted iron
    k.oval(900, 420, 70, 64, (110, 70, 40)); k.oval(900, 420, 34, 30, (14, 10, 10))
    k.capsule((900, 480), (900, 520), 20, 18, (96, 60, 34))
    r = R(104)
    for _ in range(14): k.dot(900 + r.uniform(-60, 60), 420 + r.uniform(-56, 56), r.uniform(3, 6), (150, 80, 36))
    k.light(oval=(880, 400, 50, 40), k=(1.25, 1.2, 1.1), blur=20)
    pcs['key'] = (k, dict(rim_rgb=(170, 110, 60), shadow=(6, 10)))
    return cv, pcs, dict(pivots={'key': [900, 500]})


# ================================================================ door: outside, the factory wall and the barn door
DS, DX, DY = 0.62, 960, 900                                            # door design -> canvas (bottom centre)
def dp(x, y): return (DX + (x - 540) * DS, DY + (y - 1520) * DS)
DX0, DX1, DT = dp(280, 0)[0], dp(800, 0)[0], dp(0, 520)[1]           # the door's left (hinge), right, top in canvas px


def wall(cv, seed, top=0, bot=900, wins=True):
    w = Layer(seed)
    w.fill([(-20, top - 20), (1940, top - 20), (1940, bot), (-20, bot)], BRICK, smooth=False)
    for row in range(int((bot - top) / 26) + 2):
        y = top + row * 26; w.stroke([(-20, y), (1940, y)], 2.2, BRICK_D, smooth=False, taper=False)
        for kx in range(30): x = kx * 66 + (33 if row % 2 else 0); w.stroke([(x, y), (x, y + 26)], 2.2, BRICK_D, smooth=False, taper=False)
    if wins:
        for wx in (140, 460, 1300, 1620):                                                # broken windows
            w.fill([(wx, 120), (wx + 180, 120), (wx + 180, 330), (wx, 330)], (14, 14, 18), smooth=False)
            w.fill([(wx + 14, 134), (wx + 90, 134), (wx + 50, 220)], (60, 70, 80), smooth=False); w.fill([(wx + 100, 316), (wx + 166, 270), (wx + 166, 316)], (60, 70, 80), smooth=False)
            for k in range(3): w.stroke([(wx + k * 90, 120), (wx + k * 90, 330)], 5, (40, 36, 34), taper=False)
    r = R(seed + 1)
    for _ in range(14):                                                                  # damp streaks
        x = r.uniform(0, 1920); w.stroke([(x, top), (x + r.uniform(-6, 6), top + r.uniform(200, bot - top))], r.uniform(10, 30), mix(BRICK, (30, 26, 24), 0.4))
    w.vgrad(top, bot, (0.8, 0.82, 0.9), (1.0, 1.0, 1.0))
    put(cv, w, shadow=None, rim_rgb=(120, 70, 50), wash=0.06, pool=0.2)


@piece_set
def door():
    cv = background((40, 40, 46), (16, 16, 18), 201)
    wall(cv, 202)
    g = Layer(203); g.fill([(-20, 890), (1940, 890), (1940, 1100), (-20, 1100)], (62, 58, 52), smooth=False)       # gravel
    r = R(204)
    for j in range(500): g.dot(r.uniform(0, 1920), r.uniform(900, 1080), r.uniform(1, 4), (90, 84, 74) if j % 2 else (40, 38, 34))
    for j in range(60): x = r.uniform(0, 1920); g.stroke([(x, 900), (x + r.uniform(-10, 10), 850)], 2, GRASS)
    put(cv, g, shadow=None, wash=0.05, pool=0.1)
    fr = Layer(205); fr.fill([(DX0 - 24, DT - 24), (DX1 + 24, DT - 24), (DX1 + 24, 900), (DX0 - 24, 900)], (54, 48, 42), smooth=False)   # the frame
    put(cv, fr, shadow=(4, 6), rim_rgb=(110, 100, 90))
    def stencil(cv_im):
        im = Image.fromarray(np.clip(cv_im, 0, 255).astype('uint8')).convert('RGBA'); text_on(im, (0, 0), 960, 200, 'KEEP OUT', FI, 60, (230, 220, 200, 150))
        return np.asarray(im.convert('RGB'), np.float32)
    cv = stencil(cv)
    pcs = {}
    gp = Layer(206); gp.fill([(DX0, DT), (DX1, DT), (DX1, 900), (DX0, 900)], (4, 4, 6), smooth=False); pcs['gap'] = (gp, NONE)
    wp = Layer(207)                                                                      # the other place: a grid that bends
    cx, cy = (DX0 + DX1) / 2, (DT + 900) / 2
    for k in range(-8, 9):
        wp.stroke([(cx + k * 22 + 30 * math.sin(j * 0.5 + k), DT + j * 26) for j in range(25)], 1.6, (90, 70, 140), taper=False)
        wp.stroke([(DX0 + j * 14, cy + k * 34 + 20 * math.sin(j * 0.4 + k * 0.7)) for j in range(25)], 1.6, (70, 90, 140), taper=False)
    pcs['warp'] = (wp, NONE)
    d = Layer(208); door_art(TL(d, DS, DX, DY, 540, 1520)); pcs['door'] = (d, dict(rim_rgb=(150, 140, 120), shadow=(6, 10)))
    for i in range(10):                                                                  # paper scraps (sucked in)
        s = Layer(210 + i); x, y = 300 + (i * 157) % 1400, 300 + (i * 211) % 560; w = 10 + (i * 7) % 16
        s.fill([(x - w, y - w * 0.6), (x + w, y - w * 0.4), (x + w * 0.7, y + w * 0.7), (x - w * 0.8, y + w * 0.5)], (220, 212, 190))
        pcs[f'scrap_{i}'] = (s, dict(rim_rgb=(240, 230, 210), shadow=(3, 4)))
    kd = 0.2
    for i, x in enumerate((560, 680, 1300)):                                             # the friends at the door
        pcs[f'teen_{i}'] = man(x, feet(905, kd), kd, 220 + i, **TEENS[i + 1], face='afraid' if i == 2 else 'normal', look=(1 if x < 960 else -1, 0))
    pcs['boy'] = man(1040, feet(905, kd), kd, 224, **TEENS[0], back=True, sh_r=30, el_r=40)
    pd = Layer(225); Man(960, feet(905, kd), kd, **TEENS[0], face='afraid', sh_r=-60, sh_l=60).draw(pd)          # the paper man, in five pieces
    ky = feet(905, kd)
    for j, b in enumerate(crops(pd, dict(rim_rgb=(200, 190, 170), shadow=(4, 6)),
                                [(880, ky - 70, 1040, ky + 10), (880, ky + 10, 1040, ky + 112), (760, ky + 10, 880, ky + 150), (1040, ky + 10, 1160, ky + 150), (860, ky + 112, 1060, 912)])):
        pcs[f'bit_{j}'] = b
    sh = Layer(230)                                                                      # the sheets, by day
    for nm, x0 in (('sheet', 820), ('sheet2', 1110)):
        s = Layer(231 + (x0 > 900)); s.fill([(x0, 900), (x0 + 30, 860), (x0 + 120, 846), (x0 + 220, 858), (x0 + 260, 900)], (226, 224, 216))
        s.shade([(x0, 880), (x0 + 260, 880), (x0 + 260, 905), (x0, 905)], k=(0.75, 0.75, 0.8), blur=10)
        pcs[nm] = (s, dict(rim_rgb=(240, 240, 236), shadow=(4, 4)))
    st = Layer(233); st.fill([(820, 906), (900, 896), (980, 902), (1000, 918), (900, 926), (810, 918)], (110, 14, 12)); pcs['stain'] = (st, dict(shadow=None, rim_rgb=(140, 30, 26), wash=0.03, pool=0))
    sm = Layer(234)
    for k in range(4): x = 900 + k * 40; sm.stroke([(x, 850), (x + 14, 800), (x - 8, 760), (x + 10, 720)], 6, (210, 210, 214))
    pcs['steam'] = (sm, NONE)
    pcs['guard_0'] = man(640, feet(905, kd), kd, 235, **GUARD, face='stern', look=(1, 0.5))
    pcs['guard_1'] = man(1400, feet(905, kd), kd, 236, **GUARD, face='stern', look=(-1, 0.5))
    kr = Layer(237)                                                                      # the key ring, thrown
    kr.oval(960, 600, 40, 40, (80, 80, 82)); kr.oval(960, 600, 32, 32, (4, 4, 6))
    for i in range(12): a = math.radians(40 + i * 9); key_art(kr, 960 + math.cos(a) * 30, 600 + math.sin(a) * 30, ang=a, s=0.35, rust=True)
    pcs['ring'] = (kr, dict(rim_rgb=(140, 100, 60), shadow=(4, 6)))
    piv = {'door': [DX0, 590], 'ring': [960, 600]}
    for j in range(5): piv[f'bit_{j}'] = [960, ky + 100]
    return cv, pcs, dict(pivots=piv, door=[DX0, DX1, DT])


# ================================================================ keys: twelve keys on tags, on a table
KX = [260 + i * 290 for i in range(6)]; KY = [250, 650]
def kpos(n): return (KX[(n - 1) % 6], KY[(n - 1) // 6])


@piece_set
def keys():
    cv = background((56, 40, 28), (30, 22, 16), 301, blotch=0.25)
    t = Layer(302)                                                                       # the table: planks
    for k in range(9): t.stroke([(-20, 60 + k * 120), (1940, 64 + k * 120)], 3, (34, 24, 18), taper=False)
    r = R(303)
    for _ in range(80): x = r.uniform(0, 1920); y = r.uniform(0, 1080); t.stroke([(x, y), (x + r.uniform(80, 300), y + r.uniform(-4, 4))], 1.2, (70, 50, 34), taper=False)
    t.light(oval=(960, 520, 900, 520), k=(1.25, 1.18, 1.06), blur=200)
    put(cv, t, shadow=None, wash=0.05, pool=0.3)
    pcs = {}
    for n in range(1, 13):
        x, y = kpos(n); l = Layer(310 + n); P = key_art(l, x, y, ang=math.pi / 2, s=1.3, tag=tagkind(n), rust=(n != 7))
        pcs[f'key_{n}'] = (l, dict(rim_rgb=(170, 120, 70), shadow=(6, 10)), (lambda im, off, P=P, n=n: tag_num(im, off, P, n, 1.3)))
    bx = Layer(330)                                                                      # the lockbox's rim round them
    bx.fill([(40, 30), (1880, 30), (1880, 1050), (40, 1050), (40, 30), (90, 80), (90, 1000), (1830, 1000), (1830, 80), (90, 80)], (50, 48, 46), smooth=False)
    pcs['boxrim'] = (bx, dict(rim_rgb=(100, 96, 90), shadow=(8, 12)))
    gl = Layer(331); gl.stroke([(920, 540), (1000, 540)], 5, (255, 250, 230), taper=True); gl.stroke([(960, 500), (960, 580)], 5, (255, 250, 230), taper=True)
    gl.oval(960, 540, 9, 9, (255, 255, 240)); pcs['x_glint'] = (gl, NONE)
    im = stamp(['KEY 7 ONLY'], 760, 220, RED, 8, seed=3); pcs['st_key7'] = ('img', im, at(im, 960, 820))
    piv = {f'key_{n}': list(kpos(n)) for n in range(1, 13)}
    return cv, pcs, dict(pivots=piv)


# ================================================================ field: 1949
@piece_set
def field():
    cv = background((170, 196, 214), (226, 222, 196), 401, blotch=0.08)
    sky = Layer(402)
    for cx_, cy_ in ((300, 160), (900, 110), (1500, 190)):
        for j in range(5): sky.oval(cx_ + j * 50 - 100, cy_ + (j % 2) * 14, 80, 40, (240, 240, 236))
    put(cv, sky, shadow=None, wash=0.02, pool=0, rim_rgb=(250, 250, 250))
    h = Layer(403)                                                                       # far hills, the factory on the rise
    h.fill([(-20, 600), (400, 560), (900, 590), (1400, 530), (1940, 560), (1940, 700), (-20, 700)], (120, 140, 90))
    h.fill([(1420, 530), (1720, 530), (1720, 410), (1420, 410)], BRICK, smooth=False); h.fill([(1400, 412), (1740, 412), (1700, 380), (1440, 380)], (70, 60, 56), smooth=False)
    h.fill([(1660, 380), (1690, 380), (1690, 280), (1660, 280)], BRICK_D, smooth=False)
    for k in range(4): h.fill([(1440 + k * 70, 440), (1480 + k * 70, 440), (1480 + k * 70, 480), (1440 + k * 70, 480)], (20, 20, 24), smooth=False)
    put(cv, h, shadow=(3, 4), rim_rgb=(150, 170, 120))
    gr = Layer(404); gr.fill([(-20, 640), (1940, 620), (1940, 1100), (-20, 1100)], (110, 130, 64))
    r = R(405)
    for _ in range(700): x, y = r.uniform(0, 1920), r.uniform(640, 1080); gr.stroke([(x, y), (x + r.uniform(-6, 6), y - r.uniform(8, 22))], 1.6, (80, 100, 44) if r.random() < 0.6 else (150, 160, 80))
    gr.vgrad(620, 1080, (0.95, 0.95, 0.9), (1.1, 1.08, 1.0))
    put(cv, gr, shadow=None, wash=0.04, pool=0.1)
    pcs = {}
    f = Layer(406)                                                                       # the fence: posts and three wires
    for x in range(-40, 1980, 220): f.fill([(x - 10, 980), (x + 10, 980), (x + 8, 760), (x - 8, 760)], (96, 76, 56), smooth=False)
    for y in (790, 850, 910): f.stroke([(-40, y), (1980, y + 6)], 2.2, (60, 56, 52), taper=False)
    pcs['fence'] = (f, dict(rim_rgb=(150, 130, 100), shadow=(4, 6)))
    s = Layer(407); s.fill([(500, 700), (760, 694), (764, 830), (504, 836)], (226, 220, 200), smooth=False); s.stroke([(630, 836), (630, 980)], 14, (96, 76, 56), taper=False)
    def post_s(im, off): text_on(im, off, 632, 740, 'FEDERAL', FI, 44, (150, 20, 20)); text_on(im, off, 632, 790, 'PROPERTY', FI, 44, (150, 20, 20)); text_on(im, off, 632, 818, 'NO TRESPASSING', FCB, 16, (40, 36, 34))
    pcs['sign'] = (s, dict(rim_rgb=(240, 236, 220), shadow=(4, 6)), post_s)
    kt = 0.21
    for i, x in enumerate((900, 1040, 1180, 1320)):                                      # four teens
        pcs[f'teen_{i}'] = man(x, feet(990, kt), kt, 410 + i, **TEENS[i], look=(-1, 0), sh_r=-6 * i, sh_l=8)
    for i, x in enumerate((700, 860, 1020)):                                             # three running
        pcs[f'run_{i}'] = man(x, feet(990, kt), kt, 420 + i, **TEENS[i + 1], face='afraid', look=(-1, 0), hip_r=-30, kn_r=40, hip_l=28, kn_l=8, sh_r=40, el_r=-60, sh_l=-40, el_l=60)
    ks = 0.15
    for i in range(6):                                                                   # the search line
        x = 300 + i * 260; looks = dict(head=25, look=(0, 1)) if i == 3 else dict(look=(1, 0.3))
        pcs[f'search_{i}'] = man(x, feet(940, ks), ks, 430 + i, shirt=(140, 120, 90), shirt_d=(104, 88, 64), pants=(70, 66, 60), pants_d=(50, 46, 42), hair='short', hair_c=(60, 46, 34), **looks)
    pcs['sheriff'] = man(1560, feet(990, kt), kt, 440, shirt=(150, 126, 80), shirt_d=(110, 92, 56), pants=(80, 70, 50), pants_d=(56, 50, 36), hair='short', hair_c=(140, 140, 140),
                         beard=(150, 150, 150), face='stern', look=(-1, 0), tag='SHERIFF', sh_r=-20, el_r=-90)
    return cv, pcs, dict(depth={'fence': 1.25, 'sign': 1.25})


# ================================================================ factory: inside, the door on the far wall
FS, FX, FY = 0.42, 960, 720
def fp(x, y): return (FX + (x - 540) * FS, FY + (y - 1520) * FS)


@piece_set
def factory():
    cv = background((34, 32, 34), (14, 13, 14), 501)
    wall(cv, 502, top=0, bot=720, wins=False)
    w = Layer(503)
    for wx in (180, 560, 1240, 1620):                                                    # high windows, grimy light
        w.fill([(wx, 60), (wx + 140, 60), (wx + 140, 220), (wx, 220)], (150, 160, 170), smooth=False)
        for k in range(4): w.stroke([(wx + k * 46, 60), (wx + k * 46, 220)], 4, (40, 40, 44), taper=False)
        w.stroke([(wx, 140), (wx + 140, 140)], 4, (40, 40, 44), taper=False)
    w.fill([(-20, 720), (1940, 720), (1940, 1100), (-20, 1100)], (58, 56, 54), smooth=False)
    for k in range(-10, 11): w.stroke([(960 + k * 60, 720), (960 + k * 300, 1100)], 1.4, (44, 42, 40), taper=False)
    for y in (760, 820, 920): w.stroke([(-20, y), (1940, y)], 1.4, (44, 42, 40), taper=False)
    put(cv, w, shadow=None, rim_rgb=(90, 90, 92), wash=0.06, pool=0.25)
    pcs = {}
    x0, x1, t0 = fp(280, 0)[0], fp(800, 0)[0], fp(0, 520)[1]
    fr = Layer(505); fr.fill([(x0 - 18, t0 - 18), (x1 + 18, t0 - 18), (x1 + 18, 722), (x0 - 18, 722)], (40, 36, 32), smooth=False); put(cv, fr, shadow=(3, 4), rim_rgb=(90, 80, 70))
    gp = Layer(506); gp.fill([(x0, t0), (x1, t0), (x1, 720), (x0, 720)], (3, 3, 4), smooth=False); pcs['gap'] = (gp, NONE)
    d = Layer(507); door_art(TL(d, FS, FX, FY, 540, 1520)); pcs['door'] = (d, dict(rim_rgb=(140, 130, 110), shadow=(4, 6)))
    sl = Layer(508)
    for wx in (180, 560, 1240, 1620): sl.fill([(wx, 60), (wx + 140, 60), (wx + 360, 1080), (wx + 100, 1080)], (255, 246, 220))
    pcs['shafts'] = (sl, NONE)
    b = Layer(509)                                                                       # the iron lockbox on the floor, front right
    b.fill([(1300, 900), (1620, 890), (1630, 1040), (1296, 1050)], (50, 48, 46), smooth=False)
    b.fill([(1300, 900), (1620, 890), (1600, 870), (1320, 878)], (30, 28, 28), smooth=False)
    for k in range(4): b.dot(1320 + k * 96, 1030, 5, (90, 86, 82))
    b.stroke([(1460, 900), (1460, 940)], 8, RUSTK, taper=False)
    pcs['box'] = (b, dict(rim_rgb=(100, 96, 90), shadow=(6, 10)))
    li = Layer(510); li.fill([(1300, 900), (1620, 890), (1626, 870), (1306, 880)], (66, 62, 58), smooth=False); pcs['lid'] = (li, dict(rim_rgb=(120, 116, 110), shadow=(4, 6)))
    kb = Layer(511)
    for k in range(12): key_art(kb, 1340 + k * 22, 905 + (k % 3) * 6, ang=-0.1 + k * 0.02, s=0.45, rust=True)
    pcs['boxkeys'] = (kb, dict(rim_rgb=(150, 100, 60), shadow=(2, 3)))
    kd = 0.16
    for i in range(12):                                                                  # twelve men in orange
        x = 210 + i * 136
        pcs[f'd_{i}'] = man(x, feet(960, kd), kd, 520 + i, **DCLASS, hair=['short', 'bald'][i % 2], hair_c=(40 + i * 8, 30, 24),
                            skin=[(214, 178, 150), (176, 138, 110), (150, 110, 84)][i % 3], face='blank' if i % 3 else 'afraid', look=(0, 0))
    kg = 0.18
    pcs['guard_0'] = man(140, feet(1000, kg), kg, 540, **GUARD, face='stern', look=(1, 0))
    pcs['guard_1'] = man(1780, feet(1000, kg), kg, 541, **GUARD, face='stern', look=(-1, 0))
    pcs['walker'] = man(960, feet(800, 0.13), 0.13, 542, **DCLASS, hair='bald', back=True)
    pcs['surv7'] = man(960, feet(820, 0.14), 0.14, 543, **DCLASS, hair='short', hair_c=(60, 40, 30), face='calm', look=(0, 0))
    pcs['surv12'] = man(960, feet(820, 0.14), 0.14, 544, **DCLASS, hair='bald', face='afraid', **EYES_COVER)
    pcs['watchman'] = man(960, feet(820, 0.14), 0.14, 545, **STAFF, hair='short', hair_c=(80, 60, 40), face='normal', **WATCH)
    pcs['pair_0'] = man(880, feet(800, 0.13), 0.13, 546, **DCLASS, hair='short', hair_c=(60, 40, 30), face='calm')
    pcs['pair_1'] = man(1040, feet(800, 0.13), 0.13, 547, **DCLASS, hair='bald', face='afraid', **EYES_COVER)
    hl = Layer(548); m = Man(960, feet(1040, 0.24), 0.24, **DCLASS, hair='bald', face='afraid', **EYES_COVER, kn_r=30, kn_l=-30); m.draw(hl)    # held down
    for sd in (-1, 1):
        Man(960 + sd * 260, feet(1040, 0.24), 0.24, **GUARD, face='stern', look=(-sd, 0.6), head=sd * -15,
            sh_r=-60 if sd > 0 else 70, el_r=-30 if sd > 0 else 20, sh_l=-70 if sd > 0 else 60, el_l=-20 if sd > 0 else 30).draw(hl)
    pcs['held'] = (hl, dict(rim_rgb=(170, 160, 150), shadow=(4, 6)))
    piv = {'lid': [1460, 880], 'held': [960, 800]}
    for nm, y in (('walker', 800), ('surv7', 820), ('surv12', 820), ('watchman', 820), ('pair_0', 800), ('pair_1', 800)): piv[nm] = [960, y]
    return cv, pcs, dict(pivots=piv, depth={'guard_0': 1.2, 'guard_1': 1.2, 'box': 1.2, 'lid': 1.2, 'boxkeys': 1.2})


# ================================================================ room7: the key 7 room, and Site-62 in it
LAMPS = [(260, 300), (640, 260), (960, 240), (1280, 260), (1660, 300)]


@piece_set
def room7():
    cv = background((6, 6, 8), (2, 2, 3), 601, blotch=0.05)
    pcs = {}
    fr = Layer(602)                                                                      # the door frame behind you, lit from the factory
    fr.fill([(892, 470), (1028, 470), (1028, 700), (892, 700)], (236, 222, 186), smooth=False)
    fr.stroke([(886, 466), (1034, 466), (1034, 704), (886, 704), (886, 466)], 6, (60, 50, 40), smooth=False, taper=False)
    fr.fill([(892, 700), (1028, 700), (1180, 860), (740, 860)], (60, 54, 44))
    pcs['frame'] = (fr, dict(rim_rgb=(255, 240, 200), shadow=None, wash=0, pool=0))
    kr = 0.14
    for i, x in enumerate((760, 860, 1080, 1180)):                                       # researchers with torches
        def torch(l, m, i=i):
            J = m.J(); wx, wy = J['wr_r']; limb(l, (wx, wy), (wx + 50, wy - 6), 9, 11, (40, 40, 44)); l.oval(wx + 54, wy - 6, 12, 14, (230, 226, 200))
        pcs[f'res_{i}'] = man(x, feet(880, kr), kr, 610 + i, torch, **COAT, hair='short', hair_c=(60 + i * 20, 44, 30), back=True, sh_r=60, el_r=20, rim=(90, 86, 80))
    bm = Layer(615); bm.fill([(0, 0), (900, -120), (900, 120)], (255, 240, 200)); pcs['x_beam'] = (bm, NONE)
    sv = Layer(620)                                                                      # Site-62: shelves of crates on the left
    for k in range(3):
        x0 = 120 + k * 230
        sv.fill([(x0, 380), (x0 + 210, 380), (x0 + 210, 760), (x0, 760)], (40, 42, 46), smooth=False)
        for j in range(4):
            y = 400 + j * 92; sv.stroke([(x0, y + 86), (x0 + 210, y + 86)], 6, STEEL, taper=False)
            for c in range(2): sv.fill([(x0 + 10 + c * 100, y + 20), (x0 + 96 + c * 100, y + 20), (x0 + 96 + c * 100, y + 82), (x0 + 10 + c * 100, y + 82)], (120, 100, 64), smooth=False)
        for xx in (x0, x0 + 210): sv.stroke([(xx, 380), (xx, 760)], 8, STEEL_D, taper=False)
    def post_sv(im, off):
        for k in range(3):
            for j in range(4): text_on(im, off, 120 + k * 230 + 105, 400 + j * 92 + 52, 'SUPPLIES', FCB, 14, (40, 30, 20))
    pcs['shelves'] = (sv, dict(rim_rgb=(120, 120, 124), shadow=(5, 8)), post_sv)
    hz = Layer(621)                                                                      # containment crates, front
    for k, x in enumerate((560, 760)):
        hz.fill([(x, 760), (x + 170, 760), (x + 170, 900), (x, 900)], (70, 74, 80), smooth=False)
        for j in range(6): hz.fill([(x + j * 30, 760), (x + j * 30 + 15, 760), (x + j * 30 - 5, 790), (x + j * 30 - 20, 790)], HAZ, smooth=False)
    def post_hz(im, off): text_on(im, off, 645, 850, 'SCP', FI, 30, (230, 200, 60)); text_on(im, off, 845, 850, 'SCP', FI, 30, (230, 200, 60))
    pcs['hazcrates'] = (hz, dict(rim_rgb=(130, 130, 134), shadow=(5, 8)), post_hz)
    sr = Layer(622)                                                                      # server racks on the right
    for k in range(4):
        x0 = 1180 + k * 150; sr.fill([(x0, 360), (x0 + 130, 360), (x0 + 130, 780), (x0, 780)], (24, 26, 30), smooth=False)
        for j in range(12): sr.stroke([(x0 + 10, 380 + j * 32), (x0 + 120, 380 + j * 32)], 3, (54, 58, 66), taper=False)
    def post_sr(im, off): text_on(im, off, 1480, 340, 'DATABASE BACKUP', FCB, 26, (150, 200, 160))
    pcs['servers'] = (sr, dict(rim_rgb=(80, 86, 96), shadow=(5, 8)), post_sr)
    ld = Layer(623); r = R(624)
    for k in range(4):
        for j in range(12):
            if r.random() < 0.6: ld.dot(1180 + k * 150 + r.uniform(20, 110), 384 + j * 32, 3, (90, 255, 120) if r.random() < 0.8 else (255, 170, 60))
    pcs['leds'] = (ld, NONE)
    for i, (x, y) in enumerate(LAMPS):                                                   # lamp posts
        lp = Layer(630 + i); lp.stroke([(x, y), (x, 900)], 6, (40, 40, 42), taper=False); lp.fill([(x - 40, y - 10), (x + 40, y - 10), (x + 26, y + 16), (x - 26, y + 16)], (50, 52, 54), smooth=False)
        lp.oval(x, y + 16, 26, 6, (255, 246, 220)); pcs[f'lamp_{i}'] = (lp, dict(rim_rgb=(90, 90, 90), shadow=(3, 4)))
    flr = Layer(640); flr.fill([(-20, 880), (1940, 880), (1940, 1100), (-20, 1100)], (36, 36, 38), smooth=False)
    for k in range(-10, 11): flr.stroke([(960 + k * 70, 880), (960 + k * 200, 1100)], 1.4, (26, 26, 28), taper=False)
    pcs['floor'] = (flr, dict(shadow=None, cut=False, wash=0.04, pool=0))
    ks = 0.14
    for i, x in enumerate((420, 1010, 1100, 1660, 300)):                                 # staff
        pcs[f'staff_{i}'] = man(x, feet(940, ks), ks, 650 + i, **STAFF, hair=['short', 'long', 'bald', 'short', 'long'][i], hair_c=(60 + i * 30, 44, 30),
                                skin=[(214, 178, 150), (176, 138, 110), (150, 110, 84), (214, 178, 150), (190, 150, 120)][i], face='afraid', look=((-1) ** i, 0))
    dk = Layer(660)                                                                      # a man at a desk with a photo
    dk.fill([(1380, 900), (1760, 900), (1760, 930), (1380, 930)], (90, 70, 50), smooth=False); dk.stroke([(1400, 930), (1400, 1040)], 10, (60, 46, 34), taper=False); dk.stroke([(1740, 930), (1740, 1040)], 10, (60, 46, 34), taper=False)
    Man(1560, feet(1040, 0.17), 0.17, **STAFF, hair='short', hair_c=(90, 70, 50), face='calm', look=(1, 1), sh_l=30, el_l=-80, sh_r=-20, el_r=60).draw(dk)
    dk.fill([(1640, 840), (1720, 830), (1726, 900), (1646, 908)], (240, 236, 226), smooth=False); dk.fill([(1648, 846), (1714, 838), (1718, 892), (1652, 900)], (110, 120, 140), smooth=False)
    for k, x in enumerate((1664, 1684, 1700)): dk.oval(x, 870 - (k == 0) * 4, 6, 6, (230, 200, 170)); dk.fill([(x - 7, 878), (x + 7, 878), (x + 9, 896), (x - 9, 896)], (30, 30, 34), smooth=False)
    pcs['desk'] = (dk, dict(rim_rgb=(170, 160, 150), shadow=(4, 6)))
    for i, (x, sc) in enumerate(((540, 1.0), (880, 1.1), (1230, 0.95), (1500, 1.05))):    # the shapes: person-sized, faint green edges
        s = Layer(670 + i); k = 0.14 * sc; X, Y = x, feet(940, k)
        s.oval(X, Y - 150 * k, 110 * k, 135 * k, (8, 10, 8)); s.fill([(X - 150 * k, Y + 40 * k), (X + 150 * k, Y + 40 * k), (X + 120 * k, Y + 1310 * k), (X - 120 * k, Y + 1310 * k)], (8, 10, 8))
        s.stroke([(X - 110 * k, Y - 150 * k), (X - 80 * k, Y - 260 * k), (X + 60 * k, Y - 280 * k), (X + 110 * k, Y - 160 * k)], 3, (70, 150, 80))
        s.stroke([(X - 150 * k, Y + 60 * k), (X - 140 * k, Y + 700 * k), (X - 120 * k, Y + 1300 * k)], 2.4, (60, 130, 70))
        s.stroke([(X + 150 * k, Y + 60 * k), (X + 140 * k, Y + 700 * k), (X + 120 * k, Y + 1300 * k)], 2.4, (60, 130, 70))
        s.oval(X - 30 * k, Y - 160 * k, 10 * k, 6 * k, (120, 220, 120))
        pcs[f'shape_{i}'] = (s, dict(shadow=None, rim_rgb=(40, 90, 50), wash=0, pool=0))
    bg = Layer(680)                                                                      # something too big: one curve, one edge of an eye
    bg.stroke([(-200, 1000), (300, 300), (960, 40), (1620, 300), (2120, 1000)], 4, (60, 130, 70))
    bg.stroke([(700, 420), (960, 360), (1220, 420)], 3, (80, 170, 90)); bg.oval(960, 410, 60, 18, (30, 60, 34))
    pcs['big'] = (bg, NONE)
    piv = {f'lamp_{i}': [x, y] for i, (x, y) in enumerate(LAMPS)}
    return cv, pcs, dict(pivots=piv, lamps=LAMPS)


# ================================================================ office: the manager's office and the crate
@piece_set
def office():
    cv = background((60, 52, 44), (30, 26, 22), 701, blotch=0.25)
    w = Layer(702)
    w.fill([(-20, -20), (1940, -20), (1940, 760), (-20, 760)], (96, 84, 66), smooth=False)
    for x in range(0, 1960, 120): w.stroke([(x, -20), (x, 760)], 2, (80, 70, 54), taper=False)
    w.fill([(240, 120), (620, 120), (620, 460), (240, 460)], (180, 186, 180), smooth=False)                       # a boarded window
    for k in range(4): w.fill([(220, 150 + k * 80), (640, 140 + k * 80 + 14), (640, 176 + k * 80 + 14), (220, 186 + k * 80)], (90, 70, 50), smooth=False)
    w.fill([(1300, 300), (1560, 300), (1560, 760), (1300, 760)], (70, 74, 70), smooth=False)                       # a filing cabinet
    for k in range(4): w.stroke([(1310, 400 + k * 90), (1550, 400 + k * 90)], 3, (40, 44, 40), taper=False); w.stroke([(1400, 360 + k * 90), (1460, 360 + k * 90)], 6, (140, 140, 130), taper=False)
    w.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (70, 56, 42), smooth=False)
    for k in range(9): w.stroke([(-20, 790 + k * 36), (1940, 790 + k * 36)], 2, (54, 42, 30), taper=False)
    w.light(pts=[(240, 120), (620, 120), (900, 1080), (300, 1080)], k=(1.3, 1.25, 1.12), blur=60)
    put(cv, w, shadow=None, rim_rgb=(120, 100, 80), wash=0.06, pool=0.3)
    pcs = {}
    c = Layer(703)                                                                       # the crate
    c.fill([(760, 700), (1160, 700), (1160, 960), (760, 960)], (130, 98, 62), smooth=False)
    for k in range(4): c.stroke([(760, 720 + k * 64), (1160, 720 + k * 64)], 3, (90, 66, 40), taper=False)
    c.stroke([(760, 700), (1160, 960)], 10, (110, 82, 50), taper=False); c.stroke([(760, 960), (1160, 700)], 10, (110, 82, 50), taper=False)
    c.fill([(935, 760), (985, 760), (985, 830), (935, 830)], IRONK, smooth=False); c.oval(960, 790, 8, 8, (8, 6, 6)); c.fill([(956, 790), (964, 790), (966, 812), (954, 812)], (8, 6, 6), smooth=False)
    c.shade([(760, 900), (1160, 900), (1160, 960), (760, 960)], k=(0.7, 0.68, 0.66), blur=20)
    pcs['crate'] = (c, dict(rim_rgb=(170, 130, 90), shadow=(8, 12)))
    li = Layer(704); li.fill([(750, 690), (1170, 690), (1170, 710), (750, 710)], (150, 114, 74), smooth=False); li.fill([(770, 640), (1150, 640), (1170, 690), (750, 690)], (140, 106, 68), smooth=False)
    pcs['lid'] = (li, dict(rim_rgb=(180, 140, 100), shadow=(4, 6)))
    k7 = Layer(705); key_art(k7, 960, 790, ang=math.pi, s=0.5, tag=(7, 'green'), rust=False); pcs['key7'] = (k7, dict(rim_rgb=(160, 160, 160), shadow=(3, 4)))
    cp = Layer(706); cp.fill([(930, 520), (990, 520), (984, 590), (936, 590)], (160, 164, 168), smooth=False); cp.oval(960, 520, 30, 8, (190, 194, 198)); cp.stroke([(990, 534), (1006, 550), (988, 572)], 5, (150, 154, 158))
    hd = Layer(707); hand(hd, (960, 480), 180, 'grip', 0.9, SKIN, side=1)
    pcs['cup'] = (cp, dict(rim_rgb=(210, 214, 218), shadow=(3, 4)))
    pcs['hand'] = (hd, dict(rim_rgb=(220, 190, 160), shadow=(3, 4)))
    dd = Layer(708); r = R(709)
    for _ in range(60): dd.dot(r.uniform(260, 900), r.uniform(120, 1000), r.uniform(1, 2.4), (255, 240, 210))
    pcs['dust'] = (dd, NONE)
    ins = Layer(710)                                                                     # looking down into the crate: walls that go on too far
    ins.fill([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], (130, 98, 62), smooth=False)
    for k in range(14):
        s = 0.86 ** k; a = (960 - 940 * s, 540 - 520 * s, 960 + 940 * s, 540 + 520 * s)
        ins.stroke([(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3]), (a[0], a[1])], max(1, 8 * s), (90, 66, 40), smooth=False, taper=False)
    for (cx_, cy_) in ((0, 0), (1920, 0), (0, 1080), (1920, 1080)): ins.stroke([(cx_, cy_), (960, 540)], 4, (90, 66, 40), taper=False)
    ins.shade(oval=(960, 540, 700, 400), k=(0.05, 0.05, 0.06), blur=200)
    pcs['x_inside'] = (ins, NONE)
    return cv, pcs, dict(pivots={'lid': [960, 700], 'crate': [960, 960]})


# ================================================================ green: the creature, only part of it
@piece_set
def green():
    cv = background((6, 8, 6), (2, 3, 2), 801)
    pcs = {}
    s = Layer(802)
    s.fill([(-40, 240), (500, 120), (1100, 60), (1960, 160), (1960, 1120), (-40, 1120)], SKIN_G)
    r = R(803)
    for _ in range(420): s.oval(r.uniform(0, 1920), r.uniform(120, 1080), r.uniform(4, 16), r.uniform(3, 10), mix(SKIN_G, (20, 30, 18), r.uniform(0.3, 0.7)))
    for _ in range(26): x = r.uniform(0, 1920); s.stroke([(x, r.uniform(120, 1080)), (x + r.uniform(-120, 120), r.uniform(120, 1080))], 2, (50, 70, 40))
    s.shade([(-40, 620), (1960, 560), (1960, 760), (-40, 820)], k=(0.45, 0.5, 0.45), blur=50)
    s.light([(-40, 520), (1960, 470), (1960, 560), (-40, 610)], k=(1.6, 1.7, 1.5), blur=26)                      # the wet fold
    s.shade([(-40, 240), (1960, 160), (1960, 340), (-40, 420)], k=(0.5, 0.55, 0.5), blur=80)
    pcs['skin'] = (s, dict(cut=False, shadow=None, wash=0.03, pool=0.2))
    e = Layer(804); ex, ey = 1420, 860                                                    # the edge of an eye
    e.fill([(ex - 380, ey), (ex - 120, ey - 120), (ex + 200, ey - 140), (ex + 520, ey - 40), (ex + 520, ey + 60), (ex + 200, ey + 120), (ex - 120, ey + 100)], (226, 210, 120))
    e.oval(ex + 160, ey - 10, 130, 120, (150, 110, 20)); e.oval(ex + 160, ey - 10, 40, 110, (10, 8, 6)); e.dot(ex + 110, ey - 60, 14, (255, 255, 240))
    pcs['eye'] = (e, dict(rim_rgb=(120, 140, 80), shadow=None, wash=0.03, pool=0.1))
    ld = Layer(805); ld.fill([(ex - 420, ey - 200), (ex + 560, ey - 220), (ex + 560, ey + 160), (ex - 420, ey + 160)], mix(SKIN_G, (20, 30, 18), 0.3))
    for k in range(3): ld.stroke([(ex - 380, ey + 140 - k * 30), (ex + 100, ey + 160 - k * 30), (ex + 520, ey + 120 - k * 30)], 3, (40, 60, 34))
    pcs['lid'] = (ld, dict(rim_rgb=(80, 100, 60), shadow=(6, 10)))
    return cv, pcs, dict(pivots={'lid': [ex + 60, ey - 200]})


# ================================================================ faces: close-ups
@piece_set
def faces():
    cv = background((20, 18, 18), (8, 8, 8), 851)
    pcs = {}
    k = 1.25
    pcs['f12'] = man(330, 700, k, 852, **DCLASS, hair='bald', face='afraid', look=(0.2, -0.3))
    pcs['fstaff'] = man(960, 700, k, 853, **STAFF, hair='long', hair_c=(60, 44, 30), skin=(190, 150, 120), face='afraid', look=(-1, 0))
    pcs['fold'] = man(1590, 700, k, 854, shirt=(110, 104, 96), shirt_d=(80, 76, 70), hair='short', hair_c=(200, 200, 196), beard=(210, 210, 206), skin=(200, 166, 140), face='afraid', look=(0, 0))
    return cv, pcs


# ================================================================ therapy: years later
@piece_set
def therapy():
    cv = background((150, 156, 150), (110, 116, 112), 901, blotch=0.1)
    w = Layer(902); w.fill([(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], (120, 110, 96), smooth=False)
    w.fill([(1300, 160), (1600, 160), (1600, 480), (1300, 480)], (200, 214, 220), smooth=False); w.stroke([(1450, 160), (1450, 480)], 6, (240, 240, 236), taper=False)
    w.fill([(300, 220), (520, 220), (520, 400), (300, 400)], (226, 220, 200), smooth=False)                       # a calm poster
    w.fill([(320, 300), (420, 250), (500, 320), (500, 380), (320, 380)], (130, 170, 140))
    put(cv, w, shadow=None, wash=0.05, pool=0.15)
    pcs = {}
    km = 0.24
    ch = Layer(903); ch.fill([(640, 640), (900, 640), (900, 960), (640, 960)], (90, 70, 60)); put(cv, ch, shadow=(4, 6), rim_rgb=(130, 110, 90))
    pcs['man'] = man(770, feet(1010, km), km, 904, shirt=(110, 104, 96), shirt_d=(80, 76, 70), pants=(80, 76, 70), pants_d=(60, 56, 52), hair='short', hair_c=(200, 200, 196),
                     beard=(210, 210, 206), skin=(200, 166, 140), face='blank', look=(1, 0), kn_r=-70, kn_l=-70, hip_r=-70, hip_l=-70)
    def pad(l, m):
        J = m.J(); wx, wy = J['wr_r']; l.fill([(wx - 30, wy - 40), (wx + 30, wy - 40), (wx + 30, wy + 30), (wx - 30, wy + 30)], PAPER, smooth=False)
    pcs['doc'] = man(1300, feet(1010, km), km, 905, pad, **COAT, hair='long', hair_c=(90, 60, 40), skin=(214, 176, 150), face='calm', look=(-1, 0), sh_r=-30, el_r=-100)
    for i in range(7):                                                                   # the shapes round his head: memories he cannot understand
        g = Layer(910 + i); a = i / 7 * 2 * math.pi; x, y = 770 + 260 * math.cos(a), 420 + 160 * math.sin(a); s = 30 + (i % 3) * 10
        if i % 3 == 0: g.stroke([(x - s, y), (x, y - s), (x + s, y), (x, y + s), (x - s, y)], 5, (70, 160, 90), smooth=False, taper=False)
        elif i % 3 == 1: g.stroke([(x + s * math.cos(t), y + s * math.sin(t)) for t in np.linspace(0, 5.2, 14)], 5, (90, 180, 100), taper=False); g.dot(x, y, 8, (90, 180, 100))
        else: g.stroke([(x - s, y + s), (x, y - s), (x + s, y + s)], 5, (60, 140, 80), smooth=False, taper=False); g.stroke([(x - s * 0.5, y), (x + s * 0.5, y)], 5, (60, 140, 80), taper=False)
        pcs[f'mem_{i}'] = (g, NONE)
    return cv, pcs, dict(pivots={f'mem_{i}': [770, 420] for i in range(7)})


# ================================================================ city: 2003
@piece_set
def city():
    cv = background((14, 18, 34), (30, 30, 46), 1001, blotch=0.08)
    st = Layer(1002); r = R(1003)
    for _ in range(160): st.dot(r.uniform(0, 1920), r.uniform(0, 500), r.uniform(0.8, 1.8), (200, 204, 220))
    st.oval(1600, 160, 50, 50, (230, 226, 210)); put(cv, st, shadow=None, cut=False, wash=0, pool=0)
    pcs = {}
    b = Layer(1004); blocks = []
    x = -20
    while x < 1940:
        w = r.uniform(90, 200); h = r.uniform(220, 640); b.fill([(x, 1080 - h), (x + w, 1080 - h), (x + w, 1100), (x, 1100)], (20, 22, 30), smooth=False)
        if r.random() < 0.3: b.stroke([(x + w / 2, 1080 - h), (x + w / 2, 1080 - h - 60)], 3, (20, 22, 30), taper=False)
        blocks.append((x, w, h)); x += w + r.uniform(-10, 12)
    put(cv, b, shadow=None, rim_rgb=(40, 44, 60), wash=0.03, pool=0)
    groups = [[] for _ in range(6)]
    for (x, w, h) in blocks: groups[min(5, int(max(0, x) / 1920 * 6))].append((x, w, h))
    for gi, grp in enumerate(groups):
        l = Layer(1010 + gi)
        for (x, w, h) in grp:
            for yy in np.arange(1080 - h + 20, 1060, 26):
                for xx in np.arange(x + 12, x + w - 12, 22):
                    if r.random() < 0.55: l.fill([(xx, yy), (xx + 10, yy), (xx + 10, yy + 12), (xx, yy + 12)], (255, 214, 120) if r.random() < 0.85 else (200, 220, 255), smooth=False)
        pcs[f'win_{gi}'] = (l, NONE)
    return cv, pcs


# ================================================================ grave: the funeral
@piece_set
def grave():
    cv = background((110, 116, 124), (80, 86, 90), 1101, blotch=0.1)
    h = Layer(1102); h.fill([(-20, 640), (600, 600), (1300, 630), (1940, 590), (1940, 1100), (-20, 1100)], (76, 90, 66))
    r = R(1103)
    for _ in range(9): x, y = r.uniform(60, 1860), r.uniform(620, 720); h.fill([(x - 26, y + 60), (x + 26, y + 60), (x + 26, y), (x, y - 24), (x - 26, y)], (130, 132, 130))
    put(cv, h, shadow=(3, 4), rim_rgb=(110, 120, 100))
    pcs = {}
    c = Layer(1104); c.fill([(700, 820), (1220, 810), (1230, 900), (690, 910)], (80, 52, 36), smooth=False); c.fill([(700, 820), (1220, 810), (1200, 790), (720, 798)], (110, 74, 50), smooth=False)
    c.stroke([(720, 910), (720, 990)], 10, (40, 40, 40), taper=False); c.stroke([(1200, 900), (1200, 990)], 10, (40, 40, 40), taper=False)
    for x in (820, 1100): c.stroke([(x, 850), (x + 60, 850)], 6, (190, 170, 120), taper=False)
    pcs['coffin'] = (c, dict(rim_rgb=(150, 110, 80), shadow=(6, 10)))
    BLK = dict(shirt=(30, 30, 34), shirt_d=(18, 18, 20), pants=(30, 30, 34), pants_d=(18, 18, 20), boots=(14, 14, 14))
    def umb(l, m):
        J = m.J(); wx, wy = J['wr_r']; l.stroke([(wx, wy), (wx, wy - 260 * m.k * 4)], 4, (20, 20, 20), taper=False)
        l.fill([(wx - 300 * m.k, wy - 250 * m.k * 4), (wx, wy - 380 * m.k * 4), (wx + 300 * m.k, wy - 250 * m.k * 4)], (20, 20, 24))
    pcs['fam_0'] = man(560, feet(1000, 0.2), 0.2, 1105, umb, **BLK, hair='long', hair_c=(60, 40, 30), skin=(214, 178, 150), face='calm', look=(1, 0.6), sh_r=-30, el_r=-120)
    pcs['fam_1'] = man(420, feet(1000, 0.13), 0.13, 1106, **BLK, hair='short', hair_c=(140, 100, 50), face='afraid', look=(1, 0))
    pcs['fam_2'] = man(1400, feet(1000, 0.2), 0.2, 1107, **BLK, hair='short', hair_c=(170, 170, 170), face='calm', look=(-1, 0.6))
    rn = Layer(1108); r = R(1109)
    for _ in range(260): x, y = r.uniform(-100, 2000), r.uniform(-100, 1100); rn.stroke([(x, y), (x - 8, y + 34)], 1.4, (200, 206, 214), taper=False)
    pcs['rain'] = (rn, NONE)
    return cv, pcs


# ================================================================ file: the desk and everything on it
@piece_set
def file():
    cv = S1.file()[0]                                                   # episode 1's desk under the lamp, so the four videos match
    pcs = {}
    f = Layer(1210)
    f.fill([(560, 190), (900, 190), (930, 150), (1110, 150), (1130, 190), (1360, 190), (1370, 930), (550, 930)], MANILA, smooth=False)
    f.fill([(550, 300), (1370, 300), (1370, 360), (550, 360)], RED, smooth=False)
    f.fill([(1000, 460), (1300, 460), (1300, 520), (1000, 520)], (236, 230, 214), smooth=False)
    f.shade([(550, 700), (1370, 700), (1370, 930), (550, 930)], k=(0.82, 0.8, 0.78), blur=60)
    def post_f(im, off):
        text_on(im, off, 960, 330, 'TOP SECRET', FI, 40, (250, 236, 220)); text_on(im, off, 1150, 490, 'SCP-004', FCB, 40, (30, 26, 26))
        text_on(im, off, 820, 620, 'SECURE  CONTAIN  PROTECT', FI, 30, (150, 118, 72)); text_on(im, off, 800, 880, 'OBJECT CLASS: EUCLID   SITE-62', FCB, 24, (110, 80, 50))
    pcs['folder'] = (f, dict(rim_rgb=(150, 120, 80)), post_f)
    lg = Layer(1211); logo(lg, 760, 470, 90, (110, 84, 52), MANILA); pcs['folder_logo'] = (lg, dict(cut=False, wash=0.04, pool=0))

    def card(seed, title, sub=None, dark=False, x0=520, y0=180, x1=1400, y1=900):
        c = Layer(seed); c.fill([(x0, y0), (x1, y0 - 6), (x1 + 6, y1), (x0 + 4, y1 + 4)], PAPER, smooth=False)
        if dark: c.fill([(x0 + 40, y0 + 120), (x1 - 40, y0 + 116), (x1 - 36, y1 - 60), (x0 + 44, y1 - 56)], (30, 26, 26), smooth=False)
        def post(im, off): text_on(im, off, (x0 + x1) / 2, y0 + 60, title, FI, 46, (40, 36, 34)); sub and text_on(im, off, (x0 + x1) / 2, y1 - 30, sub, FCB, 22, (90, 86, 82))
        return c, post
    CK = dict(rim_rgb=(200, 194, 180), shadow=(8, 12))
    c, p = card(1220, 'SEARCH  /  JULY 3, 1949', 'distance from the door')                         # the search map
    r = R(1221)
    for k in range(9): c.stroke([(560, 260 + k * 70), (1360, 258 + k * 70)], 1, (180, 190, 200), taper=False); c.stroke([(580 + k * 96, 220), (582 + k * 96, 860)], 1, (180, 190, 200), taper=False)
    for k in range(6): c.stroke([(r.uniform(600, 1300), r.uniform(280, 820)) for _ in range(6)], 2, (150, 140, 120))
    c.fill([(700, 560), (730, 560), (730, 590), (700, 590)], (40, 36, 34), smooth=False)
    def p_map(im, off, p=p): p(im, off); text_on(im, off, 716, 616, 'DOOR', FCB, 22, (40, 36, 34))
    pcs['map'] = (c, CK, p_map)
    for i, col in enumerate(((200, 30, 30), (200, 30, 30), (200, 30, 30))):
        mk = Layer(1222 + i); mk.stroke([(960, 540), (960, 490)], 4, (60, 60, 60)); mk.oval(960, 484, 16, 16, col); pcs[f'pin_{i}'] = (mk, dict(rim_rgb=(200, 200, 200), shadow=(3, 5)))
    for nm, rad in (('ring8', 200), ('ring32', 560)):
        rg = Layer(1230 + rad); rg.stroke([(715 + rad * math.cos(t), 575 + rad * 0.62 * math.sin(t)) for t in np.linspace(0, 6.3, 60)], 4, (200, 30, 30), taper=False); pcs[nm] = (rg, NONE)
    c, p = card(1240, 'RECOVERED', 'subject D-1949-03')                                            # the body outline: two pieces filled
    for (a, b, w0) in (((960, 330), (960, 330), 50), ((960, 400), (960, 620), 70), ((900, 420), (820, 600), 22), ((1020, 420), (1100, 600), 22), ((930, 630), (900, 840), 26), ((990, 630), (1020, 840), 26)):
        c.capsule(a, b, w0, w0 * 0.9, (226, 220, 204)); c.stroke([a, b], 2, (40, 36, 34), taper=False)
    c.stroke([(960 + 50 * math.cos(t), 330 + 50 * math.sin(t)) for t in np.linspace(0, 6.3, 30)], 3, (40, 36, 34), taper=False)
    pcs['outline'] = (c, CK, p)
    pa = Layer(1241); pa.capsule((820, 600), (900, 420), 20, 20, (170, 40, 36)); pa.capsule((1020, 840), (990, 630), 24, 24, (170, 40, 36)); pcs['pieces'] = (pa, dict(shadow=None, cut=False, wash=0.03, pool=0))
    c, p = card(1250, 'WHERE THE PIECES GO', 'Foundation notes, 1949')                             # diagram: an outline breaking, arrows away
    pcs['diagram'] = (c, CK, p)
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.3; ar = Layer(1251 + i); x, y = 960 + 100 * math.cos(a), 560 + 70 * math.sin(a); x2, y2 = 960 + 360 * math.cos(a), 560 + 270 * math.sin(a)
        ar.stroke([(x, y), (x2, y2)], 5, (170, 40, 36), taper=False); ar.fill([(x2 + 18 * math.cos(a), y2 + 18 * math.sin(a)), (x2 + 14 * math.cos(a + 2), y2 + 14 * math.sin(a + 2)), (x2 + 14 * math.cos(a - 2), y2 + 14 * math.sin(a - 2))], (170, 40, 36), smooth=False)
        ar.oval(x, y, 18, 14, (60, 56, 52)); pcs[f'arrow_{i}'] = (ar, NONE)
    gb = Layer(1260); gb.oval(960, 540, 300, 300, (60, 110, 170)); r = R(1261)                    # a globe
    for _ in range(7): cx_, cy_ = r.uniform(780, 1140), r.uniform(360, 720); gb.fill([(cx_ + 80 * math.cos(t) * r.uniform(0.5, 1), cy_ + 60 * math.sin(t) * r.uniform(0.5, 1)) for t in np.linspace(0, 6.2, 9)], (90, 140, 70))
    gb.shade(oval=(1060, 620, 300, 300), k=(0.55, 0.55, 0.65), blur=80); pcs['globe'] = (gb, dict(rim_rgb=(140, 180, 220), shadow=(8, 12)))
    sk = Layer(1262); sk.fill([(420, 120), (1500, 120), (1500, 960), (420, 960)], (6, 6, 12), smooth=False)
    for _ in range(140): sk.dot(r.uniform(440, 1480), r.uniform(140, 940), r.uniform(0.8, 2.4), (220, 220, 240))
    pcs['stars'] = (sk, dict(rim_rgb=(60, 60, 80), shadow=(8, 12)))
    c, p = card(1270, 'DROP POINTS', '3 found  /  7 never found')                                  # the drop map
    for k in range(7): c.stroke([(r.uniform(600, 1300), r.uniform(280, 820)) for _ in range(7)], 2, (150, 140, 120))
    pcs['drop'] = (c, CK, p)
    c, p = card(1280, 'KEY 12  /  USE LOG', 'all four survivors: mute, self-harm to the eyes')       # the tally
    pcs['tally'] = (c, CK, p)
    c, p = card(1290, '', None, x0=700, y0=200, x1=1220, y1=880)                                   # a calendar page
    c.fill([(700, 200), (1220, 194), (1222, 330), (702, 336)], RED, smooth=False)
    for k in range(3): c.oval(800 + k * 160, 214, 14, 14, (60, 56, 52))
    pcs['cal'] = (c, CK)
    c, p = card(1300, 'TEST LOG  /  KEY 7 ROOM', 'records agree with the staff')                   # the log
    for k in range(8): c.stroke([(580, 300 + k * 60), (1340, 298 + k * 60)], 1, (150, 160, 190), taper=False)
    def p_log(im, off, p=p):
        p(im, off); text_on(im, off, 760, 400, 'Entered: 06-11', FC, 32, (40, 36, 70)); text_on(im, off, 760, 460, 'Exited: 06-14', FC, 32, (40, 36, 70))
        text_on(im, off, 1110, 400, 'DAY 3', FCB, 44, (40, 36, 70)); text_on(im, off, 960, 600, 'Outside: 07-02  (21 days)', FC, 32, (150, 16, 20))
    pcs['log'] = (c, CK, p_log)
    c, p = card(1310, 'MEMO  /  1999', 'O5 Council')                                               # the 1999 memo
    for k in range(7): c.stroke([(600, 300 + k * 56), (600 + r.uniform(420, 720), 298 + k * 56)], 10, (60, 56, 52), taper=False)
    def p_memo(im, off, p=p): p(im, off); text_on(im, off, 960, 760, 'BUILD SITE-62 INSIDE THE KEY 7 ROOM', FCB, 30, (150, 16, 20))
    pcs['memo'] = (c, CK, p_memo)
    c, p = card(1320, '', None, x0=740, y0=300, x1=1180, y1=780)                                   # a badge
    c.fill([(740, 300), (1180, 296), (1182, 380), (742, 384)], (40, 70, 110), smooth=False); c.fill([(790, 420), (950, 420), (950, 620), (790, 620)], (120, 130, 140), smooth=False)
    c.oval(870, 480, 40, 46, (214, 178, 150)); c.fill([(810, 620), (930, 620), (920, 540), (820, 540)], (84, 96, 110))
    def p_badge(im, off): text_on(im, off, 960, 340, 'SITE-62', FI, 40, (240, 240, 236)); text_on(im, off, 1070, 470, 'RESIDENT', FCB, 26, (40, 36, 34)); text_on(im, off, 1070, 520, 'SINCE 2001', FCB, 26, (40, 36, 34)); text_on(im, off, 960, 700, 'NO EXIT', FI, 46, (170, 20, 20))
    pcs['badge'] = (c, CK, p_badge)
    tg = Layer(1330); tg.fill([(760, 420), (1160, 400), (1180, 640), (780, 660)], (232, 226, 206), smooth=False); tg.oval(810, 530, 22, 22, (120, 116, 106)); tg.stroke([(810, 530), (560, 500), (420, 560)], 3, (200, 190, 170))
    def p_tag(im, off): text_on(im, off, 990, 470, 'SITE-62 STAFF', FCB, 26, (40, 36, 34), rot=3); text_on(im, off, 990, 520, 'Industrial accident', FC, 24, (40, 36, 34), rot=3)
    pcs['toetag'] = (tg, CK, p_tag)
    c, p = card(1340, 'SITE-62  /  BREACH PROTOCOL', 'keys inside, door closed, warhead')          # the warhead
    c.fill([(860, 320), (1060, 320), (1080, 760), (840, 760)], (70, 74, 70), smooth=False); c.fill([(860, 320), (1060, 320), (960, 240)], (90, 94, 90), smooth=False)
    for k in range(3): c.fill([(900 + k * 40, 560), (920 + k * 40, 560), (920 + k * 40, 600), (900 + k * 40, 600)], HAZ, smooth=False)
    pcs['warhead'] = (c, CK, p)
    lt = Layer(1341); lt.oval(960, 460, 26, 26, (255, 40, 30)); pcs['redlight'] = (lt, NONE)
    c, p = card(1350, 'SCP-004-12  /  SURVIVOR INTERVIEW', 'clearance: Site-62 staff, after the blackout')
    for k in range(9): c.stroke([(600, 300 + k * 48), (600 + r.uniform(400, 720), 298 + k * 48)], 9, (60, 56, 52), taper=False)
    pcs['key12file'] = (c, CK)
    tm = Layer(1360); tm.fill([(560, 380), (1360, 380), (1360, 700), (560, 700)], (20, 22, 20), smooth=False); tm.fill([(590, 410), (1330, 410), (1330, 670), (590, 670)], (10, 30, 14), smooth=False)
    pcs['timer'] = (tm, dict(rim_rgb=(80, 80, 80), shadow=(8, 12)))
    for nm, lines, w, h, x, y, rot in (('st_title', ['SCP-004', 'THE 12 RUSTY KEYS AND THE DOOR'], 1060, 330, 960, 540, -3),
                                       ('st_dirs', ['"IN MULTIPLE DIRECTIONS"'], 1100, 200, 960, 540, 4),
                                       ('st_two', ['TWO PIECES FOUND'], 800, 180, 960, 760, -5),
                                       ('st_scp', ['SECURE. CONTAIN. PROTECT.'], 1000, 180, 960, 760, -3),
                                       ('st_never', ['NEVER SEEN AGAIN'], 820, 180, 960, 540, 5),
                                       ('st_susp', ['TESTING SUSPENDED', '1950'], 900, 300, 960, 560, -6),
                                       ('st_site', ['SITE-62'], 700, 220, 960, 760, 4),
                                       ('st_clone', ['CLONED'], 560, 200, 980, 720, -8),
                                       ('st_access', ['ACCESS GRANTED'], 760, 180, 960, 760, 5),
                                       ('st_verified', ['VERIFIED'], 520, 160, 1120, 780, -7),
                                       ('st_stop', ['TESTING STOPPED'], 820, 180, 960, 560, -4)):
        im = stamp(lines, w, h, RED, rot, seed=len(nm)); pcs[nm] = ('img', im, at(im, x, y))
    return cv, pcs, dict(pivots={'redlight': [960, 460]})


if __name__ == '__main__':
    pick = sys.argv[1:] or list(SETS)
    for n in pick:
        print('set', n); out = SETS[n](); save(n, out[0], out[1], out[2] if len(out) > 2 else None)
