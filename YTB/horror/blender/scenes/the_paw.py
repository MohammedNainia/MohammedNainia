"""Haru #11 "The Paw" (blocky style, narrated, 95 s; script: YTB/horror/the_paw/script.txt).
Based on W. W. Jacobs' "The Monkey's Paw" (1902, public domain), with our own time-loop twist.
Shot times follow the recorded lines (the_paw/voice/layout.json). 24 fps.
  blender -b -P scenes/the_paw.py -- [--stills 1,200] [--res 1080 1920] [--samples 32] [--out DIR]
  THUMB=1 renders every frame as the thumbnail pose (use with --stills 1).
Sets (one file, lit per shot):
  the charity shop around x 0 (shelves on the back wall +Y, counter on the right, door on the left),
  the kitchen around x 8 (window in the back wall looking onto the street),
  the street behind the kitchen (+Y): our pavement, the road, the far terrace at y 8.2."""
import bpy, os, sys, math, json, random
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'puppets'))
import haru_puppet  # noqa: F401  (puts claylib on the path)
from claylib import cli, run, reset, setup_render, world, area_light, point_light, look_at
import blocky as B
from blocky import S, box, quad, plastic, planks, decal_mat, empty, setp
from blocky_props import mbox

FPS = 24
THUMB = os.environ.get('THUMB') == '1'
END = 95.0
F = int(END * FPS)

# ------------------------------------------------------------------ the shot map (seconds)
T = [('hook', 0.0, 2.6), ('hookface', 2.6, 5.2), ('keeper', 5.2, 7.6), ('tag', 7.6, 11.0),
     ('kitchen', 11.0, 13.4), ('clock', 13.4, 16.2), ('wish1', 16.2, 19.0),
     ('fz_clock', 19.0, 20.8), ('fz_mum', 20.8, 22.6), ('fz_window', 22.6, 24.6), ('fz_walk', 24.6, 26.8),
     ('heads_mum', 26.8, 29.5), ('heads_street', 29.5, 33.2), ('wish2', 33.2, 37.8),
     ('re_clock', 37.8, 40.4), ('re_mum', 40.4, 43.4), ('eyeless', 43.4, 46.0), ('terror', 46.0, 47.8),
     ('ots', 47.8, 50.4), ('street', 50.4, 55.4), ('run_side', 55.4, 57.8), ('run_front', 57.8, 60.2),
     ('wish3', 60.2, 63.8), ('reset', 63.8, 66.6), ('relief', 66.6, 70.8),
     ('scr_shelf', 70.8, 73.4), ('scr_wall', 73.4, 76.0), ('scr_floor', 76.0, 78.8),
     ('hand', 78.8, 82.8), ('realise', 82.8, 86.8), ('nail', 86.8, 91.0), ('reach', 91.0, 95.01)]
CURL = (17.9, 35.6, 62.6)                       # the crack of each finger
FREEZE = (19.0, 37.8)                           # the world stops (wish 1) until wish 2
EYELESS = 37.8                                  # after wish 2, nobody has eyes
RESET = 63.8                                    # wish 3: back in the shop

OPTS = cli('the_paw')
reset()
sc = setup_render(res=OPTS['res'], samples=OPTS['samples'], frames=F)
c = sc.cycles
c.adaptive_threshold = 0.03; c.adaptive_min_samples = 8; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2
c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.volume_bounces = 0; c.use_light_tree = True
c.sample_clamp_indirect = 4.0
try: c.denoising_use_gpu = True
except AttributeError: pass
sc.render.fps = FPS
world((0.55, 0.66, 0.82), 1.0)                  # an overcast morning sky (the closed shop never sees it)
sc.view_settings.exposure = 0.0
try: sc.view_settings.look = 'AgX - Punchy'
except TypeError: pass


def M(*v): return Vector(v)


LIGHTS = {}


def light(tag, ob, energy):
    LIGHTS.setdefault(tag, []).append((ob, energy)); ob.data.energy = 0; return ob


# ================================================================== materials
WOOD = planks('floor_wood', (0.55, 0.38, 0.24), (0.48, 0.33, 0.21), scale=2.2)
SHOPWALL = plastic('shop_wall', (0.58, 0.50, 0.40), rough=0.85, spec=0.15)
SHELF = plastic('shelf_wood', (0.44, 0.29, 0.17), rough=0.6)
KWALL = plastic('kit_wall', (0.92, 0.88, 0.76), rough=0.8, spec=0.2)
TILE = planks('floor_tile', (0.90, 0.92, 0.94), (0.84, 0.87, 0.90), scale=6.0, bricks=True)
WHITE = plastic('white', (0.94, 0.94, 0.92)); BRASS = plastic('brass', (0.85, 0.68, 0.30), rough=0.3, spec=0.7)
BLACK = plastic('black', (0.05, 0.05, 0.06), rough=0.3); RED = plastic('red', (0.80, 0.12, 0.10))
CAB = plastic('cabinet', (0.45, 0.62, 0.55)); TABLE = plastic('table', (0.62, 0.45, 0.30))
ASPH = plastic('asphalt', (0.20, 0.20, 0.22), rough=0.9); PAVE = planks('paving', (0.62, 0.62, 0.60), (0.56, 0.56, 0.55), scale=1.2, bricks=True)
DRY = plastic('paw_dry', (0.36, 0.26, 0.18), rough=0.85, spec=0.1); CLAW = plastic('paw_claw', (0.12, 0.10, 0.08), rough=0.4)
GLASS_D = plastic('house_glass', (0.10, 0.13, 0.18), rough=0.15, spec=0.8)
BRICKS = [planks('brick%d' % i, a, b, scale=5.0, bricks=True) for i, (a, b) in enumerate((
    ((0.62, 0.30, 0.22), (0.56, 0.27, 0.20)), ((0.70, 0.55, 0.40), (0.64, 0.50, 0.36)), ((0.55, 0.32, 0.28), (0.50, 0.29, 0.25)),
    ((0.82, 0.78, 0.70), (0.76, 0.72, 0.64))))]


def room(x0, w, d, h, wall, floor, back=True, name='r'):
    box(name + '_floor', (w, d, 0.1), (x0, 0, -0.05), floor, 0, studs=False)
    if back: box(name + '_back', (w, 0.1, h), (x0, d / 2 + 0.05, h / 2), wall, 0, studs=False)
    box(name + '_left', (0.1, d, h), (x0 - w / 2 - 0.05, 0, h / 2), wall, 0, studs=False)
    box(name + '_right', (0.1, d, h), (x0 + w / 2 + 0.05, 0, h / 2), wall, 0, studs=False)
    box(name + '_front', (w, 0.1, h), (x0, -d / 2 - 0.05, h / 2), wall, 0, studs=False)
    box(name + '_ceil', (w, d, 0.1), (x0, 0, h + 0.05), wall, 0, studs=False)


# ================================================================== THE CHARITY SHOP (x ~ 0)
room(0.0, 4.0, 3.2, 2.4, SHOPWALL, WOOD, name='shop')
R = random.Random(11)
SX0, SX1, SY = -1.55, 0.35, 1.44                                         # the shelf unit against the back wall
for z in (0.35, 0.72, 1.10, 1.48):
    mbox('shelf%.2f' % z, (SX1 - SX0, 0.32, 0.03), ((SX0 + SX1) / 2, SY, z), SHELF, 0.005)
for x in (SX0, SX1): mbox('shelf_side%.2f' % x, (0.04, 0.32, 1.85), (x, SY, 0.925), SHELF, 0.005)
mbox('shelf_lip', (SX1 - SX0, 0.02, 0.10), ((SX0 + SX1) / 2, SY - 0.17, 0.685), SHELF, 0.004)
quad('scratch_shelf', M(-0.75, SY - 0.181, 0.685), (0, -1, 0), 0.86, 0.093, decal_mat('scratch_shelf'))
# second-hand clutter: books, jars, a teapot, a doll's house, boxes (kept clear of the paw's spot)
COLS = [(0.75, 0.25, 0.22), (0.25, 0.45, 0.70), (0.85, 0.75, 0.35), (0.35, 0.55, 0.38), (0.60, 0.40, 0.65), (0.90, 0.90, 0.86)]
for z in (0.365, 0.735, 1.115, 1.495):
    x = SX0 + 0.06
    while x < SX1 - 0.1:
        w = R.uniform(0.05, 0.16); h = R.uniform(0.08, 0.30) if z < 1.4 else R.uniform(0.06, 0.18)
        if abs(z - 0.735) < 0.01 and -0.85 < x + w / 2 < -0.38: x += w + 0.02; continue      # the paw's gap
        if R.random() < 0.8:
            mbox('junk%d' % len(bpy.data.objects), (w, R.uniform(0.1, 0.24), h), (x + w / 2, SY + R.uniform(-0.03, 0.04), z + h / 2),
                 plastic('junk%d' % R.randint(0, 5), COLS[R.randint(0, 5)], rough=R.uniform(0.3, 0.7)), 0.008)
        x += w + R.uniform(0.01, 0.06)
# the counter on the right, the shopkeeper on a stool behind it, the door and its bell on the left
CX, CY = 1.35, 0.05
mbox('counter', (0.5, 1.4, 0.6), (CX, CY, 0.3), plastic('counter', (0.40, 0.27, 0.17)), 0.01)
mbox('counter_top', (0.56, 1.46, 0.04), (CX, CY, 0.62), SHELF, 0.006)
mbox('till', (0.22, 0.2, 0.14), (CX + 0.05, CY + 0.5, 0.71), plastic('till', (0.30, 0.30, 0.33)), 0.01)
quad('scratch_counter', M(CX - 0.251, CY, 0.3), (-1, 0, 0), 1.36, 0.56, decal_mat('scratch_counter'))
mbox('stool', (0.3, 0.3, 0.38), (1.85, CY, 0.19), SHELF, 0.01)
mbox('shop_door', (0.06, 0.9, 1.7), (-1.97, -0.9, 0.85), plastic('shop_door', (0.25, 0.38, 0.32)), 0.01)
BELL = empty('bell', (-1.9, -0.9, 1.78)); mbox('bell_m', (0.07, 0.07, 0.08), (0, 0, -0.06), BRASS, 0.02, BELL)
# the scratches on the walls and floor (always there; only the reveal shots look at them)
quad('scr_back', M(1.2, 1.594, 1.25), (0, -1, 0), 1.5, 2.1, decal_mat('scratch_wall'))
quad('scr_left', M(-1.994, 0.55, 1.2), (1, 0, 0), 1.6, 1.9, decal_mat('scratch_wall'))
quad('scr_right', M(1.994, -0.75, 1.2), (-1, 0, 0), 1.4, 1.9, decal_mat('scratch_counter'))
quad('scr_floor', M(-0.55, 0.75, 0.003), (0, 0, 1), 1.6, 1.0, decal_mat('scratch_floor'), up=(0, 1, 0))
NAIL = empty('nail', (CX - 0.1, CY + 0.4, 0.645)); mbox('nail_m', (0.012, 0.012, 0.08), (0, 0, 0), plastic('nail', (0.6, 0.6, 0.62), 0.3, 0.8), 0.002, NAIL, rot=(0, math.pi / 2, 0))
# lights: one warm bulb, a soft front fill; a cold raking light for the reveal
light('shop', point_light('bulb', (0.0, 0.3, 2.15), 1, 0.06, color=(1.0, 0.75, 0.45)), 55)
mbox('bulb_m', (0.08, 0.08, 0.1), (0.0, 0.3, 2.2), plastic('bulb_glow', (1.0, 0.85, 0.6), emit=6), 0.02)
light('shop', area_light('shop_fill', (0.0, -1.3, 1.6), (-0.3, 1.2, 0.8), 1, 1.6, color=(1.0, 0.85, 0.7)), 35)
light('shop', area_light('shelf_glow', (-0.6, 1.3, 1.25), (-0.9, 0.95, 0.9), 1, 0.3, color=(1.0, 0.8, 0.6)), 8)
light('shop', area_light('paw_key', (-0.45, 1.05, 1.15), (-0.62, 1.42, 0.76), 1, 0.25, color=(1.0, 0.85, 0.7)), 14)
light('shop_cold', area_light('rake', (0.6, -0.2, 2.2), (0.2, 1.6, 0.6), 1, 1.2, color=(0.6, 0.7, 1.0)), 60)
light('shop_cold', area_light('rake2', (-1.0, 0.8, 2.2), (-2.0, 0.4, 0.8), 1, 0.8, color=(0.6, 0.7, 1.0)), 30)

# ================================================================== THE KITCHEN (x ~ 8)
KX = 8.0; KW, KD, KH = 3.6, 3.2, 2.4
room(KX, KW, KD, KH, KWALL, TILE, back=False, name='kit')
WX0, WX1, WZ0, WZ1 = 7.4, 8.6, 0.8, 1.8                                 # the window onto the street
for nm, size, loc in (('kb_l', (WX0 - (KX - KW / 2), 0.1, KH), ((KX - KW / 2 + WX0) / 2, KD / 2 + 0.05, KH / 2)),
                      ('kb_r', ((KX + KW / 2) - WX1, 0.1, KH), ((WX1 + KX + KW / 2) / 2, KD / 2 + 0.05, KH / 2)),
                      ('kb_b', (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, KD / 2 + 0.05, WZ0 / 2)),
                      ('kb_t', (WX1 - WX0, 0.1, KH - WZ1), ((WX0 + WX1) / 2, KD / 2 + 0.05, (WZ1 + KH) / 2))):
    box(nm, size, loc, KWALL, 0, studs=False)
mbox('k_win_bar', (0.04, 0.06, WZ1 - WZ0), ((WX0 + WX1) / 2, KD / 2 + 0.03, (WZ0 + WZ1) / 2), WHITE, 0.005)
mbox('k_sill', (WX1 - WX0 + 0.1, 0.14, 0.04), ((WX0 + WX1) / 2, KD / 2 - 0.02, WZ0), WHITE, 0.005)
# the clock on the left wall (hands turn about X), a second hand in red
CLK = M(KX - KW / 2 + 0.005, -0.3, 1.7)
quad('k_clock', CLK, (1, 0, 0), 0.34, 0.34, decal_mat('clock_face'))
HOUR = empty('k_hour', CLK + M(0.01, 0, 0)); MINUTE = empty('k_min', CLK + M(0.015, 0, 0)); SECOND = empty('k_sec', CLK + M(0.02, 0, 0))
box('k_hour_m', (0.02, 0.025, 0.09), (0, 0, 0.04), BLACK, 0, HOUR, studs=False)
box('k_min_m', (0.02, 0.018, 0.13), (0, 0, 0.06), BLACK, 0, MINUTE, studs=False)
box('k_sec_m', (0.015, 0.008, 0.15), (0, 0, 0.06), RED, 0, SECOND, studs=False)
# counter along the back-left, table in the middle with Haru's bowl, a chair
mbox('k_counter', (1.1, 0.6, 0.6), (6.8, 1.25, 0.3), CAB, 0.01); mbox('k_top', (1.14, 0.64, 0.04), (6.8, 1.25, 0.62), WHITE, 0.006)
mbox('kettle', (0.14, 0.14, 0.16), (6.55, 1.3, 0.72), RED, 0.03)
mbox('fridge', (0.6, 0.55, 1.4), (6.55, -1.25, 0.7), WHITE, 0.04)
TBL = M(7.95, -0.15, 0.0)
mbox('table_top', (0.9, 0.6, 0.04), TBL + M(0, 0, 0.45), TABLE, 0.008)
for sx in (-1, 1):
    for sy in (-1, 1): mbox('table_leg%d%d' % (sx, sy), (0.04, 0.04, 0.43), TBL + M(sx * 0.4, sy * 0.25, 0.215), TABLE, 0.004)
BOWL = TBL + M(-0.12, -0.05, 0.47)
mbox('k_bowl', (0.16, 0.16, 0.06), BOWL + M(0, 0, 0.03), plastic('k_bowl', (0.30, 0.55, 0.85)), 0.015)
CEREAL = [mbox('cereal%d' % i, (0.022, 0.022, 0.018), (0, 0, -5), plastic('cereal', (0.88, 0.66, 0.25)), 0.004) for i in range(10)]
INBOWL = [mbox('inbowl%d' % i, (0.025, 0.025, 0.02), BOWL + M(-0.045 + (i % 3) * 0.045, -0.045 + (i // 3) * 0.045, 0.06), plastic('cereal', (0.88, 0.66, 0.25)), 0.004) for i in range(9)]
mbox('chair', (0.32, 0.32, 0.03), TBL + M(0.0, -0.55, 0.3), TABLE, 0.006); mbox('chair_back', (0.32, 0.03, 0.35), TBL + M(0.0, -0.72, 0.48), TABLE, 0.006)
light('kitchen', area_light('k_fill', (KX + 0.4, -1.35, 2.25), (KX - 0.2, 0.6, 0.4), 1, 1.8, color=(0.95, 0.95, 1.0)), 70)
light('kitchen', area_light('k_win_light', (KX, KD / 2 + 0.6, 1.4), (KX, -0.5, 0.4), 1, 1.2, color=(0.85, 0.92, 1.0)), 60)

# ================================================================== THE STREET (behind the kitchen, +Y)
box('pave_near', (30, 1.5, 0.12), (9, 2.45, 0.06), PAVE, 0, studs=False)
box('road', (30, 3.6, 0.05), (9, 5.0, 0.025), ASPH, 0, studs=False)
for x in range(-4, 24, 2): mbox('lane%d' % x, (1.0, 0.1, 0.005), (x, 5.0, 0.055), WHITE, 0)
box('pave_far', (30, 1.4, 0.12), (9, 7.5, 0.06), PAVE, 0, studs=False)
box('ground', (60, 60, 0.1), (9, 10, -0.08), plastic('grass', (0.30, 0.42, 0.26), rough=0.9), 0, studs=False)


def facade(x0, x1, y, face_dir, h, mat, door_x, name, hole=None):
    """a terrace front: a thin wall with a door and windows, a roof slab. hole = (x0, x1, z0, z1) left open"""
    d = 0.3
    yc = y + face_dir * -d / 2 * -1                                     # the wall sits behind its face line
    yc = y - face_dir * d / 2
    if hole:
        hx0, hx1, hz0, hz1 = hole
        for nm, a, b, z0, z1 in ((name + '_l', x0, hx0, 0, h), (name + '_r', hx1, x1, 0, h), (name + '_t', hx0, hx1, hz1, h)):
            if b > a: box(nm, (b - a, d, z1 - z0), ((a + b) / 2, yc, (z0 + z1) / 2), mat, 0, studs=False)
    else:
        box(name, (x1 - x0, d, h), ((x0 + x1) / 2, yc, h / 2), mat, 0, studs=False)
    mbox(name + '_roof', (x1 - x0 + 0.1, d + 0.3, 0.12), ((x0 + x1) / 2, yc, h + 0.06), plastic('roof', (0.25, 0.25, 0.3)), 0.01)
    n = (0, face_dir, 0); fy = y + face_dir * 0.004
    quad(name + '_door', M(door_x, fy, 0.55), n, 0.5, 1.1, plastic(name + '_doorc', COLS[hash(name) % 6], rough=0.4))
    for wx in ((x0 + x1) / 2 - 0.55, (x0 + x1) / 2 + 0.55):
        if hole and hole[0] - 0.4 < wx < hole[1] + 0.4: continue
        if abs(wx - door_x) > 0.45: quad(name + '_w%.1f' % wx, M(wx, fy, 1.25), n, 0.6, 0.7, GLASS_D)
    for wx in ((x0 + x1) / 2 - 0.55, (x0 + x1) / 2 + 0.55): quad(name + '_u%.1f' % wx, M(wx, fy, 2.6), n, 0.6, 0.7, GLASS_D)


# our side of the street: the kitchen's own outside wall has the window; houses either side
x = -2.0; i = 0
while x < 22:
    w = 2.4
    if 6.0 < x + w / 2 < 10.0:                                          # our house: the kitchen behind it
        box('ours_top', (KW + 0.2, 0.3, 3.6 - KH), (KX, KD / 2 + 0.25, KH + (3.6 - KH) / 2), BRICKS[0], 0, studs=False)
        box('ours_l', (WX0 - (KX - KW / 2 - 0.1), 0.3, KH), ((KX - KW / 2 - 0.1 + WX0) / 2, KD / 2 + 0.25, KH / 2), BRICKS[0], 0, studs=False)
        box('ours_r', ((KX + KW / 2 + 0.1) - WX1, 0.3, KH), ((WX1 + KX + KW / 2 + 0.1) / 2, KD / 2 + 0.25, KH / 2), BRICKS[0], 0, studs=False)
        box('ours_b', (WX1 - WX0, 0.3, WZ0), ((WX0 + WX1) / 2, KD / 2 + 0.25, WZ0 / 2), BRICKS[0], 0, studs=False)
        box('ours_wt', (WX1 - WX0, 0.3, KH - WZ1), ((WX0 + WX1) / 2, KD / 2 + 0.25, (WZ1 + KH) / 2), BRICKS[0], 0, studs=False)
        mbox('ours_roof', (KW + 0.3, 0.6, 0.12), (KX, KD / 2 + 0.25, 3.66), plastic('roof', (0.25, 0.25, 0.3)), 0.01)
        quad('ours_door', M(9.35, KD / 2 + 0.404, 0.55), (0, 1, 0), 0.5, 1.1, plastic('ours_doorc', (0.15, 0.25, 0.45)))
        x = KX + KW / 2 + 0.1; continue
    w = min(w, (KX - KW / 2 - 0.1) - x) if x < KX else w
    facade(x, x + w, 2.0, 1, 3.6, BRICKS[i % 4], x + 0.5, 'near%d' % i); x += w; i += 1
for i, x in enumerate([-2.0 + k * 2.4 for k in range(10)]):
    facade(x, x + 2.4, 8.2, -1, 3.8, BRICKS[(i + 2) % 4], x + 1.8, 'far%d' % i)
    box('far_back%d' % i, (2.4, 3.0, 3.8), (x + 1.2, 9.85, 1.9), BRICKS[(i + 2) % 4], 0, studs=False)
mbox('bus_post', (0.06, 0.06, 2.0), (9.5, 7.3, 1.0), plastic('bus_post', (0.2, 0.3, 0.6)), 0.005)
quad('bus_sign', M(9.5, 7.26, 1.85), (0, -1, 0), 0.3, 0.3, plastic('bus_sign', (0.9, 0.2, 0.2)))
for x in (3.0, 13.0, 19.0):
    mbox('lamp_post%g' % x, (0.07, 0.07, 3.0), (x, 3.0, 1.5), plastic('lamp_post', (0.15, 0.17, 0.2)), 0.005)
    mbox('lamp_head%g' % x, (0.35, 0.14, 0.08), (x, 3.12, 3.0), plastic('lamp_post', (0.15, 0.17, 0.2)), 0.01)
light('street', bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')), 3.0)
SUN = bpy.data.objects['sun']; sc.collection.objects.link(SUN); SUN.rotation_euler = (math.radians(30), 0, math.radians(20))
SUN.data.angle = math.radians(8)
light('street', area_light('street_fill', (8.5, 0.5, 5.0), (8.5, 5.0, 0.4), 1, 8.0, color=(0.85, 0.9, 1.0)), 1500); SUN.data.color = (1.0, 0.95, 0.88)
# a bird (frozen in the sky during the freeze)
BIRD = empty('bird', (8.6, 7.0, 2.5))
mbox('bird_body', (0.16, 0.07, 0.07), (0, 0, 0), plastic('bird', (0.15, 0.15, 0.17)), 0.02, BIRD)
WINGS = [empty('wing%d' % s, (0, s * 0.03, 0.02), BIRD) for s in (-1, 1)]
for s, wg in zip((-1, 1), WINGS): mbox('wing_m%d' % s, (0.1, 0.16, 0.012), (0, s * 0.08, 0), plastic('bird', (0.15, 0.15, 0.17)), 0.004, wg)

# ================================================================== the paw (two copies: on the shelf, in her hand)
def make_paw(name):
    root = empty(name)
    mbox(name + '_wrist', (0.06, 0.045, 0.06), (0, 0, -0.03), DRY, 0.012, root)
    mbox(name + '_palm', (0.10, 0.05, 0.11), (0, 0, 0.055), DRY, 0.014, root)
    fingers = []
    for i, x in enumerate((-0.034, 0.0, 0.034)):
        p1 = empty(name + '_f%d' % i, (x, 0, 0.11), root)
        mbox(name + '_f%da' % i, (0.027, 0.03, 0.055), (0, 0, 0.027), DRY, 0.008, p1)
        p2 = empty(name + '_f%dj' % i, (0, 0, 0.055), p1)
        mbox(name + '_f%db' % i, (0.023, 0.026, 0.045), (0, 0, 0.022), DRY, 0.007, p2)
        mbox(name + '_f%dc' % i, (0.014, 0.016, 0.022), (0, 0.004, 0.052), CLAW, 0.004, p2)
        fingers.append((p1, p2))
    mbox(name + '_string', (0.004, 0.004, 0.07), (0.045, 0, -0.06), WHITE, 0, root)
    quad(name + '_tag', M(0.045, -0.004, -0.11), (0, -1, 0), 0.075, 0.047, decal_mat('paw_tag'), root)
    return root, fingers


SHELF_PAW, SHELF_F = make_paw('paw_shelf')
SHELF_PAW.location = (-0.62, SY - 0.02, 0.76); SHELF_PAW.rotation_euler = (-math.pi / 2, 0, math.pi * 1.08)

# ================================================================== cast
HARU = B.haru('Haru')
HELD_PAW, HELD_F = make_paw('paw_held')
setp(HELD_PAW, HARU.p['armR']); HELD_PAW.location = (0, 0, -0.37); HELD_PAW.rotation_euler = (math.pi, 0, 0)
quad('tally_hand', M(0, -0.48 * S - 0.0015, -1.56 * S), (0, -1, 0), 0.9 * S, 0.4 * S, decal_mat('tally_hand'), HARU.p['armR'])


def adult(name, skin, shirt, pants, hair, prefix, faces, bun=False, bald=False):
    a = B.Avatar(name, skin=skin, shirt=shirt, pants=pants, shoes=(0.2, 0.15, 0.12))
    h = plastic(name + '_hair', hair, rough=0.6); nk = a.p['neck']
    if not bald: box(name + '_hair_cap', (1.36, 1.3, 0.36), (0, 0.04, 1.2), h, 0.14, nk)
    box(name + '_hair_back', (1.36, 0.3, 1.0), (0, 0.6, 0.75), h, 0.1, nk)
    for sx in (-1, 1): box(name + '_hair_s%d' % sx, (0.16, 0.9, 0.7 if bald else 0.9), (sx * 0.67, 0.12, 0.8), h, 0.06, nk)
    if bun: box(name + '_bun', (0.6, 0.5, 0.5), (0, 0.72, 1.25), h, 0.18, nk)
    a.add_faces(faces, prefix)
    return a


MUM = adult('Mum', (0.95, 0.80, 0.68), (0.55, 0.30, 0.46), (0.30, 0.30, 0.34), (0.38, 0.24, 0.14), 'mum_',
            ['smile', 'shout', 'frozen', 'eyeless'], bun=True)
BOXC = mbox('cereal_box', (0.12, 0.05, 0.17), (0, 0, -0.42), plastic('cereal_box', (0.9, 0.3, 0.15)), 0.006, MUM.p['armR'])
KEEPER = adult('Keeper', (0.92, 0.78, 0.66), (0.45, 0.36, 0.26), (0.30, 0.28, 0.25), (0.80, 0.80, 0.82), 'keeper_',
               ['read', 'look'], bald=True)
PAPER = quad('newspaper', M(0, -0.95 * S, 0.62), (0, -1, 0), 0.24, 0.3, decal_mat('newspaper'), KEEPER.root)
PEOPLE = []
for i, (shirt, pants, hair) in enumerate((((0.25, 0.45, 0.70), (0.2, 0.2, 0.25), (0.12, 0.1, 0.1)),
                                          ((0.80, 0.70, 0.30), (0.3, 0.25, 0.2), (0.55, 0.35, 0.2)),
                                          ((0.35, 0.60, 0.40), (0.25, 0.25, 0.3), (0.85, 0.85, 0.85)),
                                          ((0.70, 0.25, 0.30), (0.15, 0.15, 0.2), (0.15, 0.12, 0.1)),
                                          ((0.50, 0.50, 0.55), (0.3, 0.3, 0.35), (0.35, 0.22, 0.12)),
                                          ((0.95, 0.60, 0.20), (0.2, 0.3, 0.5), (0.1, 0.08, 0.08)))):
    PEOPLE.append(adult('P%d' % i, (0.95 - 0.08 * (i % 3), 0.80 - 0.1 * (i % 3), 0.68 - 0.12 * (i % 3)), shirt, pants, hair,
                        'person_', ['calm', 'frozen', 'eyeless'], bun=(i % 2 == 1)))
# where they are when the world freezes: (x, y, heading rz, walk phase)
SPOTS = [(7.25, 2.7, -math.pi / 2, 0.6), (8.85, 2.6, math.pi / 2, 2.4), (6.9, 7.5, -math.pi / 2, 1.2),
         (9.2, 7.45, 0.0, None), (8.15, 4.6, 0.0, 0.9), (10.0, 2.55, math.pi / 2, 3.0)]
CAST = [HARU, MUM, KEEPER] + PEOPLE

# ================================================================== camera
cd = bpy.data.cameras.new('Cam'); cd.sensor_width = 36; cd.dof.use_dof = False; cd.clip_start = 0.02
CAM = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(CAM); sc.camera = CAM


def cam(f, pos, tgt, lens):
    CAM.location = pos; look_at(CAM, tgt); cd.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def seg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else float(t >= a)


def lerp(a, b, u): return a + (b - a) * u


def heading(frm, to):
    """root rz that faces from `frm` towards `to` (facing = (sin rz, -cos rz))"""
    d = Vector(to) - Vector(frm); return math.atan2(d.x, -d.y)


def look_neck(av, target, limit=170):
    """turn the head towards a point (yaw only, in degrees relative to the body)"""
    want = heading(av.state['loc'], target); rel = math.degrees(want - av.state['rot'].z)
    rel = (rel + 180) % 360 - 180; rel = max(-limit, min(limit, rel)); av.joint('neck', 0, 0, rel); return rel


def curled(t):
    """how far each finger is curled (0..1); the shop after the reset has a fresh paw"""
    if t >= RESET: return [0, 0, 0]
    return [ease(seg(t, c0 - 0.05, c0 + 0.2)) for c0 in CURL]


def pose_paw(fingers, cs):
    for (p1, p2), u in zip(fingers, cs):
        p1.rotation_euler = (1.0 * u, 0, 0); p2.rotation_euler = (1.25 * u, 0, 0)


def hold(av, fwd=0.6, up=-0.55, side=0.15):
    """hold the paw out in front, a little to the right (body-relative direction)"""
    R = av.state['rot'].to_matrix()
    av.aim('armR', R @ M(-side, -fwd, up), front_hint=R @ M(0, 0, 1))


def sit(av):
    av.joint('legL', -90); av.joint('legR', -90)


# ================================================================== shots (each returns camera pos, target, lens)
SHELF_SPOT = M(-0.90, 1.07, 0.0)                                        # where Haru stands at the shelf
PAW_AT = M(-0.62, SY - 0.02, 0.76)


def reach(u):
    """Haru at the shelf reaching for the paw: u 0 = arm down, 1 = fingers at the paw"""
    HARU.place(SHELF_SPOT, rz=math.pi)
    sh = HARU.joint_world('armR'); tgt = PAW_AT + M(0.0, -0.13, 0.03)
    d = (tgt - sh).normalized(); down = M(0.05, 0.15, -1).normalized()
    HARU.aim('armR', down.lerp(d, ease(u)).normalized(), front_hint=(0, 0, 1))
    HARU.joint('neck', -18 * ease(u), 0, 0)


HOOK_CAM = (M(-0.36, 0.98, 1.0), M(-0.63, 1.38, 0.79), 42)          # frame 0 and the last frame (the loop)


def shot_hook(t, a, b):
    reach(0.6 + 0.4 * seg(t, 0.0, 2.2)); HARU.face('calm')
    return HOOK_CAM


def shot_reach(t, a, b):
    reach(0.6 * ease(seg(t, 91.6, 95.0))); HARU.face('calm')
    return HOOK_CAM


def shot_hookface(t, a, b):                                             # from the shelf, looking back at her face
    reach(1.0); HARU.face('calm'); u = ease(seg(t, a, b))
    hd = HARU.joint_world('neck') + M(0, 0, 0.12)
    return (M(-0.74, 1.40, 0.98).lerp(M(-0.76, 1.36, 0.97), u), hd, 22)


def shot_keeper(t, a, b):
    HARU.place(M(0.75, -0.15, 0), rz=heading(M(0.75, -0.15, 0), M(1.85, CY, 0))); HARU.face('neutral'); hold(HARU, 0.5, -0.4)
    KEEPER.face('read')
    u = ease(seg(t, a, b))
    return (M(1.02, -1.0, 0.98).lerp(M(1.05, -0.9, 0.95), u), M(1.75, 0.05, 0.72), 28)


COUNTER_PAW = M(CX - 0.12, CY - 0.25, 0.665)


def shot_tag(t, a, b):                                                  # the paw on the counter, the tag beside it
    HARU.place(M(0.75, -0.15, 0), rz=heading(M(0.75, -0.15, 0), M(1.85, CY, 0))); HARU.face('neutral')
    KEEPER.face('read')
    SHELF_PAW.location = COUNTER_PAW; SHELF_PAW.rotation_euler = (-math.pi / 2, 0, -0.3)
    u = ease(seg(t, a, b))
    tag = COUNTER_PAW + M(0.03, -0.11, 0)
    return (tag + M(-0.06, -0.17 + 0.04 * u, 0.2 - 0.04 * u), tag + M(0, 0.02, 0), 34)


def kitchen_haru(t, x, y, face='neutral', walk=0.0, target=None):
    pos = M(x, y, 0); HARU.place(pos, rz=heading(pos, target or M(7.0, 0.9, 0))); HARU.face(face); hold(HARU, 0.45, -0.6)
    if walk: HARU.walk(t * 8, walk, arms=False)


def mum_pour(t, frozen):
    MUM.place(M(7.35, 0.25, 0), rz=heading(M(7.35, 0.25, 0), M(8.6, -0.6, 0)))
    MUM.aim('armR', (BOWL + M(0, 0, 0.32)) - MUM.joint_world('armR'), front_hint=(0, 0, 1))
    MUM.joint('armL', -20, 0, -10)
    mouth = MUM.hand_world('R') + M(0, 0, -0.06)
    for i, cb in enumerate(CEREAL):                                     # a falling stream from the box to the bowl
        ph = (i / len(CEREAL) + (0 if frozen else t * 1.7)) % 1.0
        cb.location = mouth.lerp(BOWL + M(0, 0, 0.07), ph) + M(0.01 * math.sin(i * 7), 0.01 * math.cos(i * 5), 0)
        cb.rotation_euler = (i * 0.7, i * 0.3, 0)


def shot_kitchen(t, a, b):
    u = seg(t, a, b)
    kitchen_haru(t, lerp(9.1, 8.75, u), lerp(-0.25, -0.2, u), 'uneasy', walk=28)
    mum_pour(t, False); MUM.face('shout'); look_neck(MUM, HARU.state['loc'], 70)
    return (M(9.6, -1.45, 1.3), M(7.9, 0.3, 0.55), 22)


def set_clock(t):
    tt = min(t, FREEZE[0]) if t < FREEZE[1] else t - (FREEZE[1] - FREEZE[0])
    secs = 8 * 3600 + 58 * 60 + 40 + tt
    SECOND.rotation_euler = (-math.radians((int(secs) % 60) * 6), 0, 0)
    MINUTE.rotation_euler = (-math.radians(((secs / 60) % 60) * 6), 0, 0)
    HOUR.rotation_euler = (-math.radians(((secs / 3600) % 12) * 30), 0, 0)


def shot_clock(t, a, b):
    kitchen_haru(t, 8.9, -0.55); mum_pour(t, False); MUM.face('shout')
    u = ease(seg(t, a, b))
    return (CLK + M(0.75 - 0.15 * u, 0.05, -0.02), CLK, 40)


def shot_wish1(t, a, b):
    kitchen_haru(t, 8.7, -0.45, 'neutral' if t < CURL[0] else 'uneasy', target=M(7.9, -1.2, 0)); hold(HARU, 0.7, 0.25, 0.1)
    mum_pour(t, t >= FREEZE[0]); MUM.face('shout')
    p = HARU.hand_world('R'); R = HARU.state['rot'].to_matrix(); fwd = R @ M(0, -1, 0)
    u = ease(seg(t, a, b))
    return (p + fwd * lerp(0.55, 0.45, u) + M(0, 0, 0.02), p + fwd * 0.12 + M(0, 0, -0.05), 32)


def shot_fz_clock(t, a, b):
    kitchen_haru(t, 8.7, -0.45, 'uneasy'); mum_pour(t, True); MUM.face('frozen')
    return (CLK + M(0.55, 0.0, -0.02), CLK, 40)


def shot_fz_mum(t, a, b):
    kitchen_haru(t, 8.7, -0.45, 'uneasy'); mum_pour(t, True); MUM.face('frozen'); look_neck(MUM, M(8.7, -0.45, 0), 70)
    u = ease(seg(t, a, b))
    return (M(8.35, -0.75, 0.82).lerp(M(8.25, -0.65, 0.80), u), M(7.55, 0.05, 0.62), 26)


def shot_fz_window(t, a, b):
    kitchen_haru(t, 8.7, -0.45, 'uneasy'); mum_pour(t, True)
    u = ease(seg(t, a, b))
    return (M(8.15, 0.6, 0.95).lerp(M(8.1, 0.9, 1.0), u), M(8.3, 6.0, 1.3), 24)


def shot_fz_walk(t, a, b):
    u = seg(t, a, b)
    kitchen_haru(t, lerp(9.2, 8.55, u), lerp(-0.5, 0.3, u), 'scared', walk=14, target=M(7.6, 0.9, 0))
    mum_pour(t, True); MUM.face('frozen'); look_neck(MUM, M(9.0, -0.6, 0), 70)
    return (M(9.3, -1.45, 0.95), M(8.3, 0.1, 0.6), 22)


def shot_heads_mum(t, a, b):
    u = seg(t, a, b)
    hp = M(lerp(8.55, 8.3, u), lerp(0.3, 0.75, u), 0)
    kitchen_haru(t, hp.x, hp.y, 'scared', walk=10, target=M(8.0, 1.6, 0))
    mum_pour(t, True); MUM.face('frozen')
    look_neck(MUM, M(9.0, -0.6, 0).lerp(hp, ease(seg(t, a + 0.3, b - 0.4))), 160)
    return (M(8.05, -0.55, 0.82), M(7.35, 0.25, 0.86), 30)


def shot_heads_street(t, a, b):
    kitchen_haru(t, 8.3, 0.85, 'scared', target=M(8.0, 2.0, 0)); mum_pour(t, True)
    u = ease(seg(t, a, b))
    return (M(8.0, 1.0, 1.1).lerp(M(8.0, 1.3, 1.12), u), M(8.2, 4.5, 0.75), 30)


def shot_wish2(t, a, b):
    HARU.place(M(9.45, 1.3, 0), rz=heading(M(9.45, 1.3, 0), M(8.6, 0.2, 0))); HARU.face('terrified'); hold(HARU, 0.7, 0.3, 0.05)
    HARU.joint('armL', -60, 0, 20)
    mum_pour(t, True); MUM.face('frozen'); look_neck(MUM, HARU.state['loc'], 160)
    u = ease(seg(t, a, b))
    return (M(8.75, 0.25, 0.85).lerp(M(8.9, 0.45, 0.88), u), M(9.4, 1.3, 0.8), 26)


def shot_re_clock(t, a, b):
    kitchen_haru(t, 8.9, -0.4, 'calm'); MUM.place(M(6.8, 0.8, 0), rz=math.pi); MUM.face('eyeless')
    u = ease(seg(t, a, b))
    if t < a + 1.3: return (CLK + M(0.55, 0.0, -0.02), CLK, 40)
    return (M(8.35, -0.55, 0.85), BOWL + M(0, 0, 0.02), 34)            # the cereal lands in the bowl


def shot_re_mum(t, a, b):
    kitchen_haru(t, 8.9, -0.4, 'calm', target=M(6.8, 0.8, 0)); HARU.aim('armR', M(0.1, 0.0, -1), front_hint=(0, -1, 0))
    MUM.place(M(6.8, 0.8, 0), rz=math.pi); MUM.face('eyeless'); MUM.walk(t * 2.0, 4, arms=False)
    MUM.joint('armR', -40, 0, 0); MUM.joint('armL', -40, 0, 0)
    u = ease(seg(t, a, b))
    return (M(9.65, -1.45, 1.35).lerp(M(9.55, -1.35, 1.3), u), M(7.3, 0.7, 0.75), 26)


def shot_eyeless(t, a, b):
    kitchen_haru(t, 8.9, -0.4, 'scared', target=M(6.8, 0.8, 0))
    turn = ease(seg(t, a, a + 0.6))
    MUM.place(M(6.8, 0.8, 0), rz=lerp(math.pi, heading(M(6.8, 0.8, 0), M(8.9, -0.4, 0)) + 2 * math.pi, turn)); MUM.face('eyeless')
    MUM.joint('armR', -20, 0, 0); MUM.joint('neck', -5, 0, 6 * math.sin(t * 2))
    u = ease(seg(t, a + 0.6, b))
    hd = MUM.joint_world('neck') + M(0, 0, 0.12)
    d = (M(8.9, -0.4, 0.9) - hd).normalized()
    return (hd + d * lerp(1.0, 0.55, u) + M(0, 0, 0.02), hd, 32)


def shot_terror(t, a, b):
    kitchen_haru(t, 8.9, -0.4, 'terrified', target=M(6.8, 0.8, 0)); HARU.joint('neck', 0, 0, 0)
    MUM.place(M(6.8, 0.8, 0), rz=heading(M(6.8, 0.8, 0), M(8.9, -0.4, 0))); MUM.face('eyeless')
    hd = HARU.joint_world('neck') + M(0, 0, 0.12); d = (M(6.8, 0.8, 0.9) - hd).normalized()
    u = ease(seg(t, a, b))
    return (hd + d * lerp(0.65, 0.5, u), hd, 32)


def shot_ots(t, a, b):
    kitchen_haru(t, 8.1, 1.15, 'scared', target=M(8.1, 3.0, 0))
    MUM.place(M(6.8, 0.8, 0), rz=heading(M(6.8, 0.8, 0), M(8.1, 1.15, 0))); MUM.face('eyeless')
    u = ease(seg(t, a, b))
    return (M(8.55, 0.2, 1.3).lerp(M(8.5, 0.35, 1.3), u), M(7.9, 4.0, 0.7), 26)


def shot_street(t, a, b):                                               # from the window: every blank face turned to us
    u = ease(seg(t, a, b))
    return (M(8.0, 1.9, 1.05).lerp(M(8.0, 2.0, 1.05), u), M(8.05, 6.0, 0.9), 24)


RUN_Y = 2.95


def run_haru(t, x):
    HARU.place(M(x, RUN_Y, 0.12), rz=math.pi / 2); HARU.walk(t * 16, 50, arms=True); HARU.face('terrified')


def shot_run_side(t, a, b):
    x = lerp(6.6, 8.6, seg(t, a, b)); run_haru(t, x)
    return (M(x + 0.4, 4.3, 0.85), M(x + 0.5, RUN_Y + 0.3, 0.7), 24)


def shot_run_front(t, a, b):
    x = lerp(8.8, 10.4, seg(t, a, b)); run_haru(t, x)
    return (M(12.2, 2.75, 0.95), M(x, RUN_Y + 0.2, 0.75), 28)


def shot_wish3(t, a, b):
    HARU.place(M(11.0, RUN_Y, 0.12), rz=heading(M(11.0, RUN_Y, 0), M(11.0, 4.5, 0))); HARU.face('cry'); hold(HARU, 0.7, 0.3, 0.1)
    p = HARU.hand_world('R'); R = HARU.state['rot'].to_matrix(); fwd = R @ M(0, -1, 0)
    u = ease(seg(t, a, b))
    return (p + fwd * lerp(0.6, 0.42, u) + M(0, 0, 0.04), p + fwd * 0.1 + M(0, 0, -0.06), 32)


def shot_reset(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), PAW_AT)); HARU.face('scared' if t < a + 1.0 else 'closed')
    KEEPER.face('read'); BELL.rotation_euler = (0.5 * math.sin((t - a) * 14) * math.exp(-(t - a) * 2), 0, 0)
    u = ease(seg(t, a, b))
    return (M(0.9, -1.35, 1.3).lerp(M(0.8, -1.2, 1.25), u), M(-0.4, 0.8, 0.6), 22)


def shot_relief(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), PAW_AT)); HARU.face('closed' if t < a + 1.6 else 'calm')
    HARU.joint('neck', 10 * math.sin(seg(t, a, a + 1.6) * math.pi), 0, 0)
    hd = HARU.joint_world('neck') + M(0, 0, 0.12)
    fwd = HARU.state['rot'].to_matrix() @ M(0, -1, 0)
    u = ease(seg(t, a, b))
    return (hd + fwd * lerp(0.75, 0.6, u) + M(0.05, 0, 0.02), hd, 32)


def shot_scr_shelf(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), PAW_AT)); HARU.face('uneasy')
    u = ease(seg(t, a, b))
    return (M(-1.25 + 0.6 * u, SY - 0.72, 0.78), M(-1.2 + 0.6 * u, SY - 0.17, 0.685), 26)


def shot_scr_wall(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), M(1.2, 1.6, 0))); HARU.face('scared')
    u = ease(seg(t, a, b))
    return (M(0.65, 0.05, 1.0).lerp(M(0.85, 0.2, 1.15), u), M(1.25, 1.6, 1.3 - 0.2 * u), 24)


def shot_scr_floor(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), M(1.2, 0, 0))); HARU.face('scared')
    u = ease(seg(t, a, b))
    return (M(0.35, -0.85, 0.7).lerp(M(0.5, -0.75, 0.65), u), M(CX - 0.25, CY - 0.1, 0.3), 26)


def hand_up(av):
    """the back of her right hand turned up towards her face"""
    R = av.state['rot'].to_matrix(); av.aim('armR', R @ M(0.05, -0.8, 0.15), front_hint=R @ M(0, 0, 1))


def shot_hand(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), M(-0.3, -1.0, 0))); HARU.face('scared'); hand_up(HARU)
    p = HARU.hand_world('R'); R = HARU.state['rot'].to_matrix(); u = ease(seg(t, a, b))
    back = R @ M(0, 0, 1)
    tip = HARU.joint_world('armR') + R @ M(0.05, -0.8, 0.15).normalized() * 0.29
    return (tip + R @ M(0.0, 0.0, 0.0) + M(0, 0, 0.32 - 0.07 * u) + (R @ M(0, -1, 0)) * 0.05, tip, 36)


def shot_realise(t, a, b):
    HARU.place(M(-0.3, 0.2, 0), rz=heading(M(-0.3, 0.2, 0), M(-0.3, -1.0, 0))); HARU.face('uneasy' if t < a + 1.5 else 'cry'); hand_up(HARU)
    hd = HARU.joint_world('neck') + M(0, 0, 0.12); u = ease(seg(t, a, b))
    return (hd + M(0.05, -lerp(0.8, 0.5, u), 0.0), hd, 32)


def shot_nail(t, a, b):
    HARU.place(M(-1.02, 1.07, 0), rz=math.pi); HARU.face('cry')
    sh = HARU.joint_world('armR'); tgt = M(-0.78 + 0.03 * math.sin(t * 9), SY - 0.2, 0.69 + 0.02 * math.sin(t * 13))
    HARU.aim('armR', tgt - sh, front_hint=(0, 0, 1)); HARU.joint('neck', -20, 0, 0)
    NAIL.location = HARU.hand_world('R') + M(0, 0.03, -0.01)
    u = ease(seg(t, a, b))
    return (M(-0.05, 0.75, 0.95).lerp(M(-0.1, 0.8, 0.92), u), M(-0.78, SY - 0.17, 0.69), 30)


def shot_thumb(t, a, b):
    HARU.place(M(8.72, -0.45, 0), rz=heading(M(8.72, -0.45, 0), M(8.45, -1.6, 0))); HARU.face('terrified')
    R = HARU.state['rot'].to_matrix(); HARU.aim('armR', R @ M(0.25, -0.35, 0.9), front_hint=R @ M(0, -1, 0)); HARU.joint('armL', -30, 0, 20)
    MUM.place(M(7.72, 0.45, 0), rz=heading(M(7.72, 0.45, 0), M(8.5, -1.8, 0))); MUM.face('eyeless'); MUM.joint('neck', 8, 0, 0)
    return (M(8.62, -1.5, 0.85), M(8.45, 0.05, 0.92), 24)


SHOTS = dict(hook=(shot_hook, ['shop']), hookface=(shot_hookface, ['shop']), keeper=(shot_keeper, ['shop']), tag=(shot_tag, ['shop']),
             kitchen=(shot_kitchen, ['kitchen', 'street']), clock=(shot_clock, ['kitchen', 'street']), wish1=(shot_wish1, ['kitchen', 'street']),
             fz_clock=(shot_fz_clock, ['kitchen', 'street']), fz_mum=(shot_fz_mum, ['kitchen', 'street']),
             fz_window=(shot_fz_window, ['kitchen', 'street']), fz_walk=(shot_fz_walk, ['kitchen', 'street']),
             heads_mum=(shot_heads_mum, ['kitchen', 'street']), heads_street=(shot_heads_street, ['kitchen', 'street']),
             wish2=(shot_wish2, ['kitchen', 'street']), re_clock=(shot_re_clock, ['kitchen', 'street']), re_mum=(shot_re_mum, ['kitchen', 'street']),
             eyeless=(shot_eyeless, ['kitchen', 'street']), terror=(shot_terror, ['kitchen', 'street']), ots=(shot_ots, ['kitchen', 'street']),
             street=(shot_street, ['street']), run_side=(shot_run_side, ['street']), run_front=(shot_run_front, ['street']),
             wish3=(shot_wish3, ['street']), reset=(shot_reset, ['shop']), relief=(shot_relief, ['shop']),
             scr_shelf=(shot_scr_shelf, ['shop', 'shop_cold']), scr_wall=(shot_scr_wall, ['shop', 'shop_cold']),
             scr_floor=(shot_scr_floor, ['shop', 'shop_cold']), hand=(shot_hand, ['shop', 'shop_cold']),
             realise=(shot_realise, ['shop', 'shop_cold']), nail=(shot_nail, ['shop', 'shop_cold']), reach=(shot_reach, ['shop']),
             thumb=(shot_thumb, ['kitchen', 'street']))


def people(t, shot):
    """the street: walking before the freeze, frozen mid-step (heads turning to the window), eyeless after wish 2"""
    win = M(8.0, 1.7, 1.2)
    for i, (av, (x, y, rz, ph)) in enumerate(zip(PEOPLE, SPOTS)):
        av.rest()
        if t < FREEZE[0]:
            dx = math.sin(rz) * 0.6 * (t - FREEZE[0]); dy = -math.cos(rz) * 0.6 * (t - FREEZE[0])
            av.place(M(x + dx, y + dy, 0.12 if y < 3.3 or y > 6.7 else 0.05), rz=rz)
            if ph is not None: av.walk(t * 7 + ph, 28)
            av.face('calm')
        elif t < FREEZE[1]:
            av.place(M(x, y, 0.12 if y < 3.3 or y > 6.7 else 0.05), rz=rz)
            if ph is not None: av.walk(FREEZE[0] * 7 + ph, 28)
            av.face('frozen')
            if t >= 26.8:                                                # their heads turn to the window, slowly, one by one
                k = ease(seg(t, 29.6 + i * 0.35, 31.0 + i * 0.35))
                rel = look_neck(av, win, 170); av.joint('neck', 0, 0, rel * k)
        else:
            z = 0.12 if y < 3.3 or y > 6.7 else 0.05
            av.place(M(x, y, z), rz=heading(M(x, y, 0), win if shot not in ('run_side', 'run_front', 'wish3') else M(x, y, 0)))
            av.face('eyeless')
            if shot in ('run_side', 'run_front', 'wish3'):              # they turn to follow her footsteps
                hx = HARU.state['loc']; av.place(M(x, y, z), rz=heading(M(x, y, 0), hx))


print('building keys', F, 'frames', flush=True)
frames = [1] if THUMB else range(1, F + 1)
for fr in frames:
    t = (fr - 1) / FPS
    for av in CAST: av.rest()
    HARU.face('calm'); MUM.face('smile'); KEEPER.face('read')
    HARU.place(M(30, 30, -5)); MUM.place(M(30, 31, -5)); KEEPER.place(M(1.85, CY, 0.0), rz=heading(M(1.85, CY, 0), M(0.5, CY, 0)))
    sit(KEEPER); KEEPER.joint('armR', -70, 0, 15); KEEPER.joint('armL', -70, 0, -15); KEEPER.joint('neck', 12, 0, 0)
    BELL.rotation_euler = (0, 0, 0); NAIL.location = (CX - 0.1, CY + 0.4, 0.645)
    BIRD.location = (8.6 + (min(t, FREEZE[0]) - FREEZE[0]) * 0.8 if t < FREEZE[1] else 8.6 + (t - FREEZE[1]) * 0.8, 7.0, 2.5)
    flap = math.sin(t * 22) if not (FREEZE[0] <= t < FREEZE[1]) else 0.7
    for s, wg in zip((-1, 1), WINGS): wg.rotation_euler = (s * 0.7 * flap, 0, 0)
    for cb in CEREAL: cb.location = (0, 0, -5)
    for i, cb in enumerate(INBOWL): cb.scale = (1, 1, 1) if (t >= FREEZE[1] or i < 3) else (B.HIDE,) * 3
    set_clock(t)
    if THUMB: name = 'thumb'
    else: name = next(n for n, a, b in T if a <= t < b)
    a, b = next(((a, b) for n, a, b in T if n == name), (0, 1))
    fn, lights = SHOTS[name]
    held = 5.2 <= t < RESET and name not in ('hook', 'hookface', 'reach', 'tag')
    if THUMB: held = True
    SHELF_PAW.location = PAW_AT; SHELF_PAW.rotation_euler = (-math.pi / 2, 0, math.pi * 1.08)
    pos, tgt, lens = fn(t, a, b)
    people(t, name)
    cs = curled(t) if not THUMB else [1, 1, 0]
    pose_paw(HELD_F, cs); pose_paw(SHELF_F, [0, 0, 0])
    HELD_PAW.scale = (1, 1, 1) if held else (B.HIDE,) * 3
    SHELF_PAW.scale = (B.HIDE,) * 3 if held else ((1.35,) * 3 if name in ('hook', 'reach') else (1, 1, 1))
    cam(fr, pos, tgt, lens)
    for av in CAST: av.key(fr)
    for ob in [HELD_PAW, SHELF_PAW, BELL, NAIL, BIRD, SECOND, MINUTE, HOUR] + WINGS + CEREAL + INBOWL + [p for f in HELD_F for p in f]:
        ob.keyframe_insert('location', frame=fr); ob.keyframe_insert('rotation_euler', frame=fr); ob.keyframe_insert('scale', frame=fr)
    for tag, ls in LIGHTS.items():
        for ob, e in ls:
            ob.data.energy = e if tag in lights else 0.0; ob.data.keyframe_insert('energy', frame=fr)

for act in bpy.data.actions:                                             # hold each pose until the next frame (cuts stay cuts)
    for fc in getattr(act, 'fcurves', []):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
try:
    from claylib import constant_interp; constant_interp()
except Exception as e: print('constant_interp', e)
sc.frame_start, sc.frame_end = 1, (1 if THUMB else F)
print('built', flush=True)
run(sc, OPTS)
