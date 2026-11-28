"""Haru #9 "Humans Can Lick Too", ROBLOX-STYLE test (narrated, 52 s; script: YTB/horror/licked_hand/script.txt).
Our own blocky look (puppets/blocky.py): box avatars, painted faces, plastic, flat-textured floors. No Roblox assets.
Shot times follow the recorded lines (licked_hand/voice/layout.json, words.json). 24 fps by default (smooth, like the
games); FPS=12 in the environment renders on twos.
  blender -b -P scenes/licked_hand.py -- [--stills 1,200] [--res 1080 1920] [--samples 32] [--out DIR]
House layout (one file, rooms side by side along +X, each lit only while its shot runs):
  bedroom x~0, living room x~8, hallway + bathroom x~16 (bathroom behind the hall, +Y), kitchen x~24."""
import bpy, os, sys, math, json
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'puppets'))
import haru_puppet  # noqa: F401  (puts claylib on the path)
from claylib import cli, run, reset, setup_render, world, area_light, point_light, look_at
import blocky as B
from blocky import S, box, quad, plastic, planks, decal_mat, empty, setp

FPS = int(os.environ.get('FPS', '24'))
VOICE = os.path.join(HERE, '..', '..', 'licked_hand', 'voice')
WORDS = json.load(open(os.path.join(VOICE, 'words.json')))


def wt(word, after=0.0):
    """start time of the first spoken word (case-insensitive, punctuation ignored) after a time"""
    for w, a, b, o in WORDS:
        if a >= after and w.lower().strip('.,?!') == word.lower(): return a
    raise KeyError(word)


T = dict(hook=(0, 4.5), sofa=(4.5, 7.6), tv=(7.6, 12.4), door=(12.4, 13.9), window=(13.9, 15.2), hall=(15.2, 17.0),
         basket=(17.0, 18.6), mid=(18.6, 24.2), clock2=(24.2, 25.4), two=(25.4, 29.4), clock4=(29.4, 30.4),
         four=(30.4, 36.0), kitchen=(36.0, 39.2), scratch=(39.2, 40.4), open=(40.4, 43.0), mirror=(43.0, 46.6),
         face=(46.6, 49.8), eyes=(49.8, 52.0))
END = 52.0
F = int(END * FPS)

OPTS = cli('licked_hand')
reset()
sc = setup_render(res=OPTS['res'], samples=OPTS['samples'], frames=F)
c = sc.cycles
c.adaptive_threshold = 0.03; c.adaptive_min_samples = 8; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2
c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.volume_bounces = 0; c.use_light_tree = True
c.sample_clamp_indirect = 4.0
try: c.denoising_use_gpu = True
except AttributeError: pass
sc.render.fps = FPS
world((0.03, 0.04, 0.08), 0.12)
sc.view_settings.exposure = 0.0
try: sc.view_settings.look = 'AgX - Punchy'
except TypeError: pass

# ================================================================== materials
WALL = plastic('wall', (0.80, 0.78, 0.74), rough=0.8, spec=0.2)
WALL_BED = plastic('wall_bed', (0.62, 0.70, 0.86), rough=0.8, spec=0.2)
WALL_LIV = plastic('wall_liv', (0.86, 0.78, 0.62), rough=0.8, spec=0.2)
WOOD = planks('floor_wood', (0.62, 0.43, 0.27), (0.55, 0.37, 0.23), scale=2.2)
TILE = planks('floor_tile', (0.90, 0.92, 0.94), (0.84, 0.87, 0.90), scale=6.0, bricks=True)
TILE_W = planks('wall_tile', (0.76, 0.88, 0.94), (0.70, 0.84, 0.92), scale=7.0, bricks=True)
WHITE = plastic('white', (0.94, 0.94, 0.92)); DARKWOOD = plastic('darkwood', (0.36, 0.23, 0.14))
BLANKET = plastic('blanket', (0.33, 0.48, 0.86)); SHEET = plastic('sheet', (0.95, 0.95, 0.97), rough=0.7)
SOFA = plastic('sofa', (0.58, 0.20, 0.22), rough=0.7); BRASS = plastic('brass', (0.85, 0.68, 0.30), rough=0.3, spec=0.7)
BLACK = plastic('black', (0.05, 0.05, 0.06), rough=0.3); GREY = plastic('tvgrey', (0.18, 0.18, 0.2))
MOON = plastic('moon_glass', (0.55, 0.66, 0.95), emit=1.2); DAY = plastic('day_glass', (0.85, 0.93, 1.0), emit=3.0)
WARM = plastic('lampshade', (1.0, 0.82, 0.55), emit=4.0)
PALE = plastic('thing_skin', (0.66, 0.67, 0.68), rough=0.5); TDARK = plastic('thing_dark', (0.10, 0.10, 0.12))
TONGUE = plastic('thing_tongue', (0.78, 0.30, 0.38), rough=0.25, spec=0.6)
MIRROR = bpy.data.materials.new('mirror'); MIRROR.use_nodes = True
_b = MIRROR.node_tree.nodes['Principled BSDF']; _b.inputs['Metallic'].default_value = 1.0; _b.inputs['Roughness'].default_value = 0.03
_b.inputs['Base Color'].default_value = (0.9, 0.92, 0.95, 1)

LIGHTS = {}                                                             # tag -> [(light, energy)]


def light(tag, ob, energy):
    LIGHTS.setdefault(tag, []).append((ob, energy)); ob.data.energy = 0; return ob


def M(*v): return Vector(v)


def room(x0, w=3.2, d=3.2, h=2.6, wall=WALL, floor=WOOD, y0=0.0, left=True, right=True, back=True):
    box('floor%g' % x0, (w, d, 0.1), (x0, y0, -0.05), floor, 0, studs=False)
    if back: box('back%g' % x0, (w, 0.1, h), (x0, y0 + d / 2 + 0.05, h / 2), wall, 0, studs=False)
    if left: box('left%g' % x0, (0.1, d, h), (x0 - w / 2 - 0.05, y0, h / 2), wall, 0, studs=False)
    if right: box('right%g' % x0, (0.1, d, h), (x0 + w / 2 + 0.05, y0, h / 2), wall, 0, studs=False)
    box('ceil%g' % x0, (w, d, 0.1), (x0, y0, h + 0.05), wall, 0, studs=False)


def mbox(name, size, loc, mat, bevel=0.02, rot=(0, 0, 0)):          # metres
    return box(name, size, loc, mat, bevel / S, studs=False, rot=rot)


# ================================================================== BEDROOM (x ~ 0)
room(0.0, wall=WALL_BED)
# window in the back wall with moonlight
mbox('win_frame', (0.9, 0.06, 1.1), (-0.6, 1.58, 1.4), WHITE, 0.01)
quad('win_glass', M(-0.6, 1.545, 1.4), (0, -1, 0), 0.78, 0.98, MOON)
mbox('win_bar', (0.04, 0.03, 0.98), (-0.6, 1.53, 1.4), WHITE, 0.005); mbox('win_bar2', (0.78, 0.03, 0.04), (-0.6, 1.53, 1.4), WHITE, 0.005)
light('bed_night', area_light('moon', (-0.6, 2.3, 2.1), (0.45, 0.4, 0.2), 1, 0.9, color=(0.55, 0.66, 1.0)), 260)
light('bed_night', area_light('moon_fill', (-1.0, -1.2, 2.2), (0.3, 0.6, 0.3), 1, 1.5, color=(0.45, 0.55, 0.9)), 18)
light('bed_night', area_light('moon_floor', (-1.0, 0.75, 0.55), (0.15, 0.9, 0.25), 1, 0.35, color=(0.55, 0.65, 1.0)), 14)
# the bed: frame, mattress, pillow, blanket; a dark gap underneath (0 .. 0.30 m)
BX0, BX1, BY0, BY1 = 0.2, 1.3, -0.6, 1.5
for i, (x, y) in enumerate(((BX0 + 0.04, BY0 + 0.04), (BX1 - 0.04, BY0 + 0.04), (BX0 + 0.04, BY1 - 0.04), (BX1 - 0.04, BY1 - 0.04))):
    mbox('bed_leg%d' % i, (0.07, 0.07, 0.30), (x, y, 0.15), DARKWOOD, 0.01)
mbox('bed_rail_L', (0.06, BY1 - BY0, 0.14), (BX0 + 0.03, (BY0 + BY1) / 2, 0.36), DARKWOOD, 0.01)
mbox('bed_rail_R', (0.06, BY1 - BY0, 0.14), (BX1 - 0.03, (BY0 + BY1) / 2, 0.36), DARKWOOD, 0.01)
mbox('bed_base', (BX1 - BX0, BY1 - BY0, 0.04), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.31), DARKWOOD, 0.005)
mbox('mattress', (BX1 - BX0 - 0.04, BY1 - BY0 - 0.04, 0.14), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.48), SHEET, 0.03)
mbox('headboard', (BX1 - BX0, 0.08, 0.9), ((BX0 + BX1) / 2, BY1 + 0.04, 0.45), DARKWOOD, 0.02)
mbox('pillow', (0.62, 0.34, 0.06), (0.62, 1.22, 0.58), SHEET, 0.025)
mbox('blanket', (BX1 - BX0 + 0.02, 1.02, 0.24), ((BX0 + BX1) / 2, 0.30, 0.67), BLANKET, 0.04)
mbox('blanket_fold', (BX1 - BX0 + 0.02, 0.12, 0.26), ((BX0 + BX1) / 2, 0.81, 0.68), SHEET, 0.03)
mbox('under_dark', (BX1 - BX0 - 0.1, BY1 - BY0 - 0.1, 0.005), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.002), BLACK, 0)
# Mochi's basket by the door, nightstand, rug, door, the wall clock
BSK = plastic('basket', (0.70, 0.45, 0.25))
mbox('basket', (0.56, 0.46, 0.05), (-1.1, -1.05, 0.025), BSK, 0.02)
for i, (sx, sy, w, d) in enumerate(((0, -0.21, 0.56, 0.06), (0, 0.21, 0.56, 0.06), (-0.25, 0, 0.06, 0.46), (0.25, 0, 0.06, 0.46))):
    mbox('basket_rim%d' % i, (w, d, 0.16), (-1.1 + sx, -1.05 + sy, 0.08), BSK, 0.02)
mbox('bone', (0.16, 0.04, 0.03), (-1.02, -1.0, 0.17), WHITE, 0.012, rot=(0, 0, 0.5))
mbox('cushion', (0.42, 0.32, 0.05), (-1.1, -1.05, 0.075), plastic('cushion', (0.85, 0.35, 0.40), rough=0.7), 0.02)
mbox('nightstand', (0.4, 0.4, 0.5), (-0.15, 1.35, 0.25), DARKWOOD, 0.02)
mbox('rug', (1.2, 1.6, 0.01), (-0.5, 0.1, 0.005), plastic('rug', (0.30, 0.27, 0.36), rough=0.9), 0.0)
mbox('door_bed', (0.05, 0.9, 2.0), (-1.575, -0.6, 1.0), WHITE, 0.01); mbox('knob_bed', (0.05, 0.06, 0.06), (-1.53, -0.25, 0.95), BRASS, 0.01)
CLOCK = empty('clock', (-1.585, 0.55, 1.75))
quad('clock_face', M(-1.58, 0.55, 1.75), (1, 0, 0), 0.34, 0.34, decal_mat('clock_face'))
HOUR = empty('clock_hour', (-1.57, 0.55, 1.75)); MINUTE = empty('clock_min', (-1.565, 0.55, 1.75))
box('hour_hand', (0.02, 0.025, 0.09), (0, 0, 0.04), BLACK, 0, HOUR, studs=False)
box('min_hand', (0.02, 0.018, 0.13), (0, 0, 0.06), BLACK, 0, MINUTE, studs=False)

# ================================================================== LIVING ROOM (x ~ 8)
X = 8.0
room(X, wall=WALL_LIV)
mbox('sofa_seat', (1.8, 0.75, 0.30), (X - 0.1, 1.1, 0.30), SOFA, 0.05); mbox('sofa_base', (1.8, 0.75, 0.15), (X - 0.1, 1.1, 0.075), DARKWOOD, 0.02)
mbox('sofa_back', (1.8, 0.24, 0.55), (X - 0.1, 1.42, 0.72), SOFA, 0.06)
for sx in (-1, 1): mbox('sofa_arm%d' % sx, (0.2, 0.75, 0.30), (X - 0.1 + sx * 0.92, 1.1, 0.6), SOFA, 0.05)
mbox('tv_stand', (1.2, 0.4, 0.45), (X, -1.35, 0.225), DARKWOOD, 0.02)
mbox('tv', (1.1, 0.08, 0.65), (X, -1.3, 0.8), BLACK, 0.015)
quad('tv_screen', M(X, -1.255, 0.8), (0, 1, 0), 1.02, 0.574, decal_mat('tv_news', emit=2.5))
light('living', area_light('tv_glow', (X, -1.0, 0.8), (X, 1.0, 0.6), 1, 0.9, color=(0.5, 0.6, 1.0)), 40)
mbox('side_table', (0.4, 0.4, 0.5), (X + 1.2, 1.2, 0.25), DARKWOOD, 0.02)
mbox('lamp_stem', (0.04, 0.04, 0.4), (X + 1.2, 1.2, 0.7), BRASS, 0.01); mbox('lampshade', (0.3, 0.3, 0.22), (X + 1.2, 1.2, 0.98), WARM, 0.03)
light('living', point_light('lamp', (X + 1.2, 1.1, 0.98), 1, 0.08, color=(1.0, 0.72, 0.45)), 45)
light('living', area_light('liv_fill', (X + 0.6, -1.0, 2.4), (X - 0.3, 0.6, 0.4), 1, 1.6, color=(0.75, 0.75, 0.9)), 22)
mbox('liv_rug', (1.8, 1.2, 0.01), (X, -0.1, 0.005), plastic('liv_rug', (0.35, 0.55, 0.45), rough=0.9), 0)
# front door (left wall) with lock and key; window (back wall) with a latch
mbox('front_door', (0.06, 0.9, 2.0), (X - 1.57, -0.4, 1.0), plastic('front_door', (0.55, 0.30, 0.18)), 0.01)
mbox('front_knob', (0.05, 0.07, 0.07), (X - 1.52, -0.05, 0.92), BRASS, 0.01)
LOCK = empty('lock', (X - 1.52, -0.05, 1.05)); box('lock_body', (0.03, 0.08, 0.08), (0, 0, 0), BRASS, 0, LOCK, studs=False)
KEY = empty('key', (X - 1.49, -0.05, 1.05)); box('key_bit', (0.06, 0.012, 0.03), (0.03, 0, 0), plastic('key', (0.8, 0.8, 0.82), 0.3, 0.7), 0, KEY, studs=False)
mbox('liv_win', (0.06, 0.9, 0.8), (X + 1.58, -0.55, 1.35), WHITE, 0.01)           # right wall, low sill
quad('liv_glass', M(X + 1.545, -0.55, 1.35), (-1, 0, 0), 0.78, 0.68, plastic('night_glass', (0.12, 0.16, 0.32), emit=0.6))
mbox('liv_sill', (0.1, 0.95, 0.05), (X + 1.53, -0.55, 0.94), WHITE, 0.01)
LATCH = empty('latch', (X + 1.52, -0.55, 0.99)); box('latch_bar', (0.03, 0.12, 0.03), (0, 0.05, 0), BRASS, 0, LATCH, studs=False)

# ================================================================== HALLWAY (x ~ 16) and BATHROOM behind it
X = 16.0
room(X, wall=WALL, back=False)
box('hall_back_l', (0.95, 0.1, 2.6), (X - 1.125, 1.65, 1.3), WALL, 0, studs=False)
box('hall_back_r', (0.95, 0.1, 2.6), (X + 1.125, 1.65, 1.3), WALL, 0, studs=False)
box('hall_back_top', (1.3, 0.1, 0.55), (X, 1.65, 2.325), WALL, 0, studs=False)
DOOR = empty('bath_door', (X - 0.45, 1.62, 0))                         # hinge on the left, opens into the bathroom
box('bath_door_slab', (0.9, 0.05, 2.04), (0.45, 0, 1.02), WHITE, 0, DOOR, studs=False)
box('bath_knob', (0.06, 0.06, 0.06), (0.8, -0.05, 0.95), BRASS, 0, DOOR, studs=False)
quad('scratches', M(0.45, -0.03, 0.45), (0, -1, 0), 0.8, 0.8, decal_mat('scratches'), DOOR)
light('hall_night', area_light('hall_moon', (X + 1.0, -1.3, 2.4), (X - 0.4, 0.8, 0.3), 1, 1.0, color=(0.5, 0.6, 1.0)), 130)
light('hall_day', area_light('hall_day', (X + 0.8, -1.2, 2.3), (X - 0.2, 1.4, 0.5), 1, 1.8, color=(1.0, 0.97, 0.92)), 160)
light('hall_day', area_light('hall_day2', (X - 1.2, -0.6, 2.3), (X + 0.2, 1.4, 0.3), 1, 1.4, color=(0.95, 0.97, 1.0)), 60)
# bathroom: y 1.7 .. 4.0
box('bath_floor', (2.4, 2.3, 0.1), (X, 2.85, -0.05), TILE, 0, studs=False)
box('bath_back', (2.4, 0.1, 2.6), (X, 4.05, 1.3), TILE_W, 0, studs=False)
box('bath_left', (0.1, 2.3, 2.6), (X - 1.25, 2.85, 1.3), TILE_W, 0, studs=False)
box('bath_right', (0.1, 2.3, 2.6), (X + 1.25, 2.85, 1.3), TILE_W, 0, studs=False)
box('bath_ceil', (2.4, 2.3, 0.1), (X, 2.85, 2.65), WALL, 0, studs=False)
mbox('sink', (0.6, 0.42, 0.18), (X, 3.78, 0.82), WHITE, 0.04); mbox('sink_stand', (0.16, 0.16, 0.72), (X, 3.85, 0.36), WHITE, 0.02)
mbox('tap', (0.04, 0.16, 0.04), (X, 3.92, 0.95), BRASS, 0.01)
mbox('mirror_frame', (0.86, 0.04, 0.7), (X, 3.99, 1.42), WHITE, 0.01)
quad('mirror', M(X, 3.965, 1.42), (0, -1, 0), 0.78, 0.62, MIRROR)
quad('mirror_text', M(X, 3.96, 1.42), (0, -1, 0), 0.76, 0.57, decal_mat('mirror_text', rough=0.2))
mbox('bath_mat', (0.6, 0.4, 0.01), (X, 3.3, 0.005), plastic('bath_mat', (0.4, 0.75, 0.7), rough=0.9), 0)
light('bath_day', area_light('bath_light', (X, 2.5, 2.55), (X, 3.2, 0.6), 1, 1.0, color=(0.95, 0.98, 1.0)), 90)
light('bath_day', area_light('bath_fill', (X + 0.6, 2.0, 1.4), (X, 3.9, 1.3), 1, 0.8, color=(1.0, 0.95, 0.9)), 18)

# ================================================================== KITCHEN (x ~ 24), morning
X = 24.0
room(X, wall=plastic('wall_kit', (0.93, 0.90, 0.80), rough=0.8, spec=0.2), floor=TILE)
mbox('counter', (2.2, 0.6, 0.9), (X - 0.3, 1.3, 0.45), plastic('cabinet', (0.45, 0.62, 0.55)), 0.02)
mbox('counter_top', (2.24, 0.64, 0.05), (X - 0.3, 1.3, 0.925), WHITE, 0.01)
mbox('fridge', (0.7, 0.65, 1.8), (X + 1.2, 1.25, 0.9), WHITE, 0.04)
mbox('k_win', (1.0, 0.06, 0.8), (X - 0.4, 1.58, 1.55), WHITE, 0.01)
quad('k_glass', M(X - 0.4, 1.545, 1.55), (0, -1, 0), 0.88, 0.68, DAY)
light('kitchen', area_light('sun', (X - 0.4, 2.4, 2.2), (X + 0.2, -0.2, 0.0), 1, 1.0, color=(1.0, 0.93, 0.80)), 420)
light('kitchen', area_light('k_fill', (X + 0.6, -1.3, 2.3), (X, 0.6, 0.3), 1, 1.8, color=(0.85, 0.9, 1.0)), 70)
BOWL = M(X + 0.2, 0.35, 0.0)
mbox('bowl', (0.26, 0.26, 0.07), BOWL + M(0, 0, 0.035), plastic('bowl', (0.85, 0.20, 0.20)), 0.02)
for i in range(9):
    mbox('kibble%d' % i, (0.035, 0.035, 0.03), BOWL + M(-0.07 + (i % 3) * 0.07, -0.07 + (i // 3) * 0.07, 0.08), plastic('kibble', (0.55, 0.32, 0.15)), 0.008)
quad('bowl_name', BOWL + M(0, -0.131, 0.035), (0, -1, 0), 0.16, 0.04, plastic('bowl_label', (0.97, 0.95, 0.9)))

# ================================================================== cast
HARU = B.haru('Haru')
DOG = B.Dog('Mochi')
# the thing under the bed: a dark head with glowing painted eyes and smile, a long pale arm, a long tongue
THEAD = empty('thing_head', (0.7, 0.7, 0.13))
box('thing_headm', (1.2, 1.1, 1.0), (0, 0, 0), TDARK, 0.2, THEAD)
TEYE = quad('thing_eyes', M(-0.121, 0, 0.0), (-1, 0, 0), 0.22, 0.22, decal_mat('thing_eyes_only', emit=3.0), THEAD)
TFACE = quad('thing_face', M(-0.1215, 0, 0.0), (-1, 0, 0), 0.22, 0.22, decal_mat('thing_face', emit=3.0), THEAD)
TARM = empty('thing_arm', (0.4, 0.8, 0.03))
box('thing_arm_m', (3.0, 0.38, 0.32), (1.5, 0, 0), PALE, 0.06, TARM)                 # extends along +X
THAND = empty('thing_hand', Vector((3.0, 0, 0)) * S, TARM)
box('thing_palm', (0.55, 0.6, 0.2), (0.28, 0, 0), PALE, 0.05, THAND)
TFING = []
for i in range(4):
    p = empty('thing_f%d' % i, Vector((0.55, -0.24 + i * 0.16, 0)) * S, THAND)
    box('thing_fm%d' % i, (1.1, 0.11, 0.11), (0.55, 0, 0), PALE, 0.03, p); TFING.append(p)
TTONG = empty('thing_tongue', (0.4, 0.8, 0.1))
box('thing_tongue_m', (2.2, 0.42, 0.22), (1.1, 0, 0), TONGUE, 0.1, TTONG)
box('thing_tongue_tip', (0.42, 0.44, 0.24), (2.2, 0, 0), TONGUE, 0.2, TTONG)            # extends along +X

# ================================================================== camera
cd = bpy.data.cameras.new('Cam'); cd.sensor_width = 36; cd.dof.use_dof = False
CAM = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(CAM); sc.camera = CAM


def cam(f, pos, tgt, lens):
    CAM.location = pos; look_at(CAM, tgt); cd.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def seg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else float(t >= a)


def lerp(a, b, u): return a + (b - a) * u


def track_x(ob, frm, to):
    """point an object's +X from frm towards to"""
    ob.location = frm; d = Vector(to) - Vector(frm)
    ob.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); return d.length


# ================================================================== shots
LYING = dict(loc=M(0.52, 0.12, 0.62), rx=-math.pi / 2)                  # feet end of the bed, face up
GAP = M(0.30, 0.86, 0.035)                                              # where things come out from under the bed


def lie(t, hang=1.0, twitch=0.0):
    """Haru on her back; her right arm hangs over the left edge of the bed by `hang` (0 = on the bed)"""
    HARU.place(LYING['loc'], rx=LYING['rx'])
    on_bed = M(0, -1, 0)                                                # along her side, towards her feet
    over = M(-0.42, 0.02, -0.91)
    d = on_bed.lerp(over, ease(hang)).normalized()
    if twitch: d = (d + M(0.04 * math.sin(t * 31), 0, 0.03 * math.sin(t * 23)) * twitch).normalized()
    HARU.aim('armR', d, front_hint=(0, 0, 1))
    HARU.joint('neck', 0, 0, 0)


def hand_tip(): return HARU.hand_world('R')


def lick(t, a, dur=0.5, reach=1.0, slow=False):
    """the tongue comes out of the gap to the hand and back (slow: a long, slow lick)"""
    u = seg(t, a, a + dur)
    if u <= 0 or u >= 1:
        TTONG.scale = (B.HIDE,) * 3; return
    tip = hand_tip() + M(0.0, 0.0, -0.01)
    L = track_x(TTONG, GAP + M(0.02, 0.06, 0.02), tip)
    out = math.sin(math.pi * u) if not slow else min(1.0, u * 3) * min(1.0, (1 - u) * 3)
    TTONG.scale = (max(1e-3, out * reach * L / (2.2 * S)), 1, 1)
    if slow:                                                            # it drags up along the fingers
        TTONG.rotation_euler.y += -0.25 * math.sin(u * math.pi * 2)


def hide_thing():
    THEAD.scale = TARM.scale = TTONG.scale = (B.HIDE,) * 3; TEYE.scale = TFACE.scale = (B.HIDE,) * 3


def shot_hook(t, a, b):                                                 # her hand hanging into the dark; a lick on frame 0
    lie(t, 1.0, twitch=0.6 if t < 0.6 else 0.0); HARU.face('closed')
    lick(t, 0.0, 0.55)
    cam_t = seg(t, a, b)
    return (M(-0.95, 0.40, 0.11).lerp(M(-0.80, 0.48, 0.12), cam_t), M(0.12, 0.92, 0.26), 26)


def shot_sofa(t, a, b):
    HARU.place(M(7.7, 1.0, 0.45 + 0.1 - 0.4))
    HARU.joint('legL', -90); HARU.joint('legR', -90)
    HARU.joint('armR', -55, 0, 18 + 6 * math.sin(t * 5)); HARU.joint('armL', -40, 0, -10)
    HARU.joint('neck', -12, 0, 8); HARU.face('neutral')
    DOG.place(M(7.72, 0.72, 0.62), rz=math.radians(80))
    for k in ('legFL', 'legFR', 'legBL', 'legBR'): DOG.joint(k, 90)
    DOG.wag(t, 25); DOG.mood('eyes_shut', 'snout_happy')
    u = ease(seg(t, a, b))
    return (M(8.2, -0.75, 1.0).lerp(M(8.1, -0.5, 0.95), u), M(7.72, 1.0, 0.72), 28)


def shot_tv(t, a, b):
    u = ease(seg(t, a, b))
    HARU.place(M(7.7, 1.0, 0.15)); HARU.joint('legL', -90); HARU.joint('legR', -90)
    return (M(8.19, -0.25, 0.84).lerp(M(8.19, -0.38, 0.83), u), M(8.19, -1.3, 0.80), 30)


def shot_door(t, a, b):
    X = 8.0
    HARU.place(M(X - 1.30, -0.30, 0), rz=-math.pi / 2); HARU.face('uneasy')
    u = seg(t, a + 0.3, a + 0.8)
    HARU.aim('armR', (M(X - 1.49, -0.05, 1.04) - HARU.joint_world('armR')), front_hint=(-1, 0, 0))
    HARU.joint('neck', 0, 0, 0)
    KEY.rotation_euler = (math.radians(90) * ease(u), 0, 0)
    DOG.place(M(X - 0.6, -0.6, 0), rz=-math.pi / 2 - 0.4); DOG.wag(t, 30)
    return (M(X - 1.08, 0.5, 1.12), M(X - 1.5, -0.05, 0.98), 30)


def shot_window(t, a, b):
    X = 8.0
    HARU.place(M(X + 1.22, -0.30, 0), rz=math.pi / 2); HARU.face('uneasy')
    u = seg(t, a + 0.3, a + 0.8)
    HARU.aim('armR', (M(X + 1.5, -0.52, 0.99) - HARU.joint_world('armR')), front_hint=(1, 0, 0))
    LATCH.rotation_euler = (math.radians(-90) * ease(u), 0, 0)
    return (M(X + 0.45, 0.55, 1.2), M(X + 1.45, -0.6, 0.95), 26)


def shot_hall(t, a, b):
    X = 16.0; u = seg(t, a, b)
    HARU.place(M(lerp(X + 1.1, X - 0.9, u), 0.35, 0), rz=-math.pi / 2); HARU.walk(t * 9); HARU.face('calm')
    DOG.place(M(lerp(X + 0.9, X + 0.1, min(1, u * 1.6)), lerp(0.1, 1.25, min(1, u * 1.6)), 0), rz=math.radians(160 if u < 0.62 else 180))
    if u < 0.62: DOG.trot(t * 12)
    else: DOG.joint('head', -20, 0, 0)
    DOG.wag(t)
    return (M(X + 0.1, -1.55, 1.1), M(X, 0.8, 0.55), 18)


def shot_basket(t, a, b):
    lie(t, 0.0); HARU.face('scared')
    u = ease(seg(t, a, b))
    return (M(-0.55, -0.55, 0.6).lerp(M(-0.65, -0.65, 0.5), u), M(-1.1, -1.05, 0.12), 32)


def shot_mid(t, a, b):
    r = wt('reached', 18.0); tg = wt('tongue', 19.0)
    hang = ease(seg(t, r - 0.1, r + 0.7))
    lie(t, hang); HARU.face('scared' if t < tg + 0.3 else ('calm' if t < tg + 1.4 else 'closed'))
    lick(t, tg - 0.1, 0.6)
    u = ease(seg(t, a, b))
    if t < r + 0.9:                                                     # her face, eyes open in the dark
        return (M(0.0, 0.85, 1.05), M(0.48, 1.05, 0.62), 32)
    return (M(-0.85, 0.35, 0.16), M(0.12, 0.9, 0.26), 28)               # the hand going down into the dark


def clock_shot(h, m):
    def f(t, a, b):
        lie(t, 1.0); HARU.face('closed')
        MINUTE.rotation_euler = (-math.radians(m * 6), 0, 0); HOUR.rotation_euler = (-math.radians((h % 12) * 30 + m * 0.5), 0, 0)
        u = ease(seg(t, a, b))
        return (M(-1.0 + 0.08 * u, 0.55, 1.75), M(-1.6, 0.55, 1.75), 40)
    return f


def shot_two(t, a, b):
    lk = wt('lick', 26.0); r = wt('reached', 26.0)
    lie(t, 1.0, twitch=0.5 if r < t < r + 0.6 else 0.0); HARU.face('closed')
    lick(t, lk - 0.05, 0.55)
    u = ease(seg(t, a, b))
    return (M(-0.9, 0.55, 0.13).lerp(M(-0.75, 0.62, 0.13), u), M(0.12, 0.92, 0.25), 28)


def shot_four(t, a, b):
    br = wt('breathed', 30.0); lk = wt('licked', 31.0)
    lie(t, 1.0, twitch=0.35 if t > br else 0.0); HARU.face('closed')
    tip = hand_tip()
    # the long pale arm slides out of the gap along the floor, fingers lifting towards her hand
    reach = ease(seg(t, a + 0.1, br + 0.3))
    TARM.scale = (1, 1, 1)
    base = M(0.62, 0.98, 0.04)
    L = track_x(TARM, base, M(tip.x + 0.02, tip.y + 0.02, 0.04))
    TARM.scale = (max(0.05, reach * (L - 0.05) / (3.0 * S)), 1, 1)
    up = ease(seg(t, br - 0.4, br + 0.4))
    THAND.rotation_euler = (0, -math.radians(55 * up), 0)
    for i, p in enumerate(TFING): p.rotation_euler = (0, -math.radians(10 + 30 * up + 8 * math.sin(t * 5 + i)), 0)
    THAND.scale = (1 / max(0.05, TARM.scale[0]), 1, 1)                  # keep the hand its own size
    lick(t, lk - 0.1, 3.0, slow=True)
    u = ease(seg(t, a, b))
    return (M(-0.75, 0.15, 0.10).lerp(M(-0.62, 0.32, 0.11), u), M(0.18, 0.88, 0.16), 26)


def shot_kitchen(t, a, b):
    X = 24.0
    HARU.place(M(X - 0.3, 0.0, 0), rz=math.radians(30)); HARU.face('uneasy')
    look = math.sin(seg(t, a + 1.2, b) * math.pi * 2)
    HARU.joint('neck', -18, 0, 35 * look)
    u = ease(seg(t, a, b))
    return (M(X + 0.75, -1.0, 0.55).lerp(M(X + 0.7, -0.9, 0.52), u), M(X - 0.05, 0.2, 0.45), 24)


def shot_scratch(t, a, b):
    X = 16.0; u = ease(seg(t, a, b))
    HARU.place(M(X - 0.55, 0.45, 0), rz=math.pi * 0.85); HARU.face('uneasy')
    DOOR.rotation_euler = (0, 0, 0)
    return (M(X + 0.4, 0.75, 0.42).lerp(M(X + 0.32, 0.88, 0.40), u), M(X - 0.02, 1.62, 0.45), 26)


def shot_open(t, a, b):
    X = 16.0
    sc_t = wt('scratching', 40.0)
    o = ease(seg(t, a + 0.1, a + 0.8))
    DOOR.rotation_euler = (0, 0, math.radians(100) * o)
    HARU.place(M(X, 0.9, 0), rz=math.pi)
    j = ease(seg(t, a + 0.7, a + 1.3))                                  # Mochi bolts out and up into her arms
    held = M(X, 1.10, 0.48)
    start = M(X + 0.3, 1.95, 0)
    p = start.lerp(held, j) + M(0, 0, 0.35 * math.sin(math.pi * j))
    DOG.place(p, rz=0.0 if j < 1 else math.radians(10)); DOG.mood('eyes_scared', 'snout_sad')
    if j < 1: DOG.trot(t * 16, 45)
    else:
        for k in ('legFL', 'legFR'): DOG.joint(k, -60)
    arms = ease(seg(t, a + 0.9, a + 1.4))
    HARU.joint('armL', -35 - 45 * arms, 0, -25 * arms); HARU.joint('armR', -35 - 45 * arms, 0, 25 * arms)
    HARU.face('scared' if j < 1 else 'cry')
    return (M(X + 0.55, 2.35, 1.05), M(X - 0.02, 1.0, 0.72), 24)


def shot_mirror(t, a, b):
    X = 16.0; u = ease(seg(t, a, b))
    HARU.place(M(X - 0.08, 2.95, 0), rz=math.pi); HARU.face('terrified')
    HARU.joint('armL', -80, 0, -25); HARU.joint('armR', -80, 0, 25); HARU.joint('neck', 12, 0, 0)
    DOG.place(M(X - 0.08, 3.13, 0.46), rz=math.pi + 0.1); DOG.mood('eyes_scared', 'snout_sad')
    for k in ('legFL', 'legFR'): DOG.joint(k, -60)
    return (M(X + 0.42, 2.05, 1.12).lerp(M(X + 0.2, 2.75, 1.3), u), M(X - 0.02, 3.97, 1.4), 30)


def shot_face(t, a, b):
    X = 16.0; u = ease(seg(t, a, b))
    HARU.place(M(X, 2.95, 0), rz=0.0); HARU.face('cry')
    HARU.joint('armL', -80, 0, -25); HARU.joint('armR', -80, 0, 25); HARU.joint('neck', -6, 0, 0)
    DOG.place(M(X + 0.05, 2.78, 0.46), rz=0.15); DOG.mood('eyes_scared', 'snout_sad')
    for k in ('legFL', 'legFR'): DOG.joint(k, -60)
    return (M(X + 0.12, 2.15, 1.08).lerp(M(X + 0.08, 2.32, 1.05), u), M(X, 2.95, 0.93), 34)


def shot_eyes(t, a, b):
    lie(t, 1.0); HARU.face('closed')
    THEAD.scale = (1, 1, 1); THEAD.location = (0.66, 0.72, 0.135)
    op = seg(t, a + 0.5, a + 0.62); sm = seg(t, a + 1.1, a + 1.5)
    TEYE.scale = (1, 1, max(B.HIDE, op)) if sm < 0.5 else (B.HIDE,) * 3
    TFACE.scale = (1, 1, 1) if sm >= 0.5 else (B.HIDE,) * 3
    u = ease(seg(t, a, b))
    return (M(-0.55, 0.55, 0.13).lerp(M(-0.35, 0.62, 0.135), u), M(0.6, 0.72, 0.13), 34)


SHOTS = [('hook', shot_hook, ['bed_night']), ('sofa', shot_sofa, ['living']), ('tv', shot_tv, ['living']),
         ('door', shot_door, ['living']), ('window', shot_window, ['living']), ('hall', shot_hall, ['hall_night']),
         ('basket', shot_basket, ['bed_night']), ('mid', shot_mid, ['bed_night']), ('clock2', clock_shot(2, 14), ['bed_night']),
         ('two', shot_two, ['bed_night']), ('clock4', clock_shot(4, 2), ['bed_night']), ('four', shot_four, ['bed_night']),
         ('kitchen', shot_kitchen, ['kitchen']), ('scratch', shot_scratch, ['hall_day']), ('open', shot_open, ['hall_day', 'bath_day']),
         ('mirror', shot_mirror, ['bath_day']), ('face', shot_face, ['bath_day']), ('eyes', shot_eyes, ['bed_night'])]

print('building keys', F, 'frames at', FPS, 'fps', flush=True)
for fr in range(1, F + 1):
    t = (fr - 1) / FPS
    HARU.rest(); DOG.rest(); hide_thing()
    THEAD.location = (0.7, 0.7, -5)                                     # parked below the floor when unused
    DOG.place(M(30, 0, 0)); HARU.face('calm')
    KEY.rotation_euler = (0, 0, 0); LATCH.rotation_euler = (0, 0, 0); DOOR.rotation_euler = (0, 0, 0)
    MINUTE.rotation_euler = HOUR.rotation_euler = (0, 0, 0); THAND.scale = (1, 1, 1)
    name, fn, lights = next(s for s in SHOTS if T[s[0]][0] <= t < T[s[0]][1]) if t < END else SHOTS[-1]
    a, b = T[name]
    pos, tgt, lens = fn(t, a, b)
    cam(fr, pos, tgt, lens)
    HARU.key(fr); DOG.key(fr)
    if str(fr) in os.environ.get('DBG', '').split(','): print('HAND', tuple(round(v,3) for v in HARU.hand_world('R')));print('DBG', fr, name, tuple(round(v, 3) for v in hand_tip()), tuple(round(v, 3) for v in TTONG.location), tuple(round(v, 3) for v in TTONG.scale), tuple(round(v, 3) for v in TARM.scale), flush=True)
    for ob in (THEAD, TARM, TTONG, TEYE, TFACE, THAND, KEY, LATCH, DOOR, MINUTE, HOUR):
        ob.keyframe_insert('location', frame=fr); ob.keyframe_insert('rotation_euler', frame=fr); ob.keyframe_insert('scale', frame=fr)
    for tag, ls in LIGHTS.items():
        for ob, e in ls:
            ob.data.energy = e if tag in lights else 0.0; ob.data.keyframe_insert('energy', frame=fr)

for a in bpy.data.actions:                                               # hold each pose until the next frame (cuts stay cuts)
    for fc in getattr(a, 'fcurves', []):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
try:
    from claylib import constant_interp; constant_interp()
except Exception as e: print('constant_interp', e)
sc.frame_start, sc.frame_end = 1, F
print('built', flush=True)
run(sc, OPTS)
