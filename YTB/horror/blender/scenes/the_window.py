"""Haru #12 "The Window" (blocky style, narrated, 98 s; script: YTB/horror/the_window/script.txt).
After Ambrose Bierce, "The Boarded Window" (1891, public domain). DARK by design: the night is lit only by one candle
and the lightning; the screen is black between flashes from the moment she wakes; dawn is a dim, cold grey.
  blender -b -P scenes/the_window.py -- [--stills 1,200] [--res 1080 1920] [--samples 32] [--out DIR]
  THUMB=1 renders every frame as the thumbnail pose (with --stills 1).
Set: one cottage room around the origin (table along Y in the middle, the window in the right wall +X, the fireplace
on the back wall +Y); the outside of the cottage and the flooded lane are built around it."""
import bpy, os, sys, math, json
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'puppets'))
import haru_puppet  # noqa: F401
from claylib import cli, run, reset, setup_render, world, area_light, point_light, look_at
import blocky as B
from blocky import S, box, quad, plastic, planks, decal_mat, empty, setp
from blocky_props import mbox, cyl, area

FPS = 24
THUMB = os.environ.get('THUMB') == '1'
VO = os.path.join(HERE, '..', '..', 'the_window', 'voice')
LAY = {l['name']: l for l in json.load(open(os.path.join(VO, 'layout.json')))}
END = LAY['END']['start']
F = int(END * FPS)


def st(n): return LAY[n]['start']


# shot map (seconds), cut on the lines
T = [('hook', 0.0, 3.0), ('ext', 3.0, st('n2')), ('lane', st('n2'), st('n2') + 2.4), ('chair', st('n2') + 2.4, st('n3')),
     ('photo', st('n3'), st('n3') + 2.3), ('light', st('n3') + 2.3, st('n4')),
     ('wash', st('n4'), st('n4') + 3.2), ('eyes', st('n4') + 3.2, st('n5') - 0.4), ('sleep', st('n5') - 0.4, st('n6') - 1.6),
     ('dark1', st('n6') - 1.6, st('n7')), ('dark2', st('n7'), st('n8')), ('dark3', st('n8'), st('n9')),
     ('dark4', st('n9'), st('n10')), ('window', st('n10'), st('n11')),
     ('dawn', st('n11'), st('n12')), ('floor', st('n12'), st('n13')), ('teeth', st('n13'), st('n14')),
     ('temple', st('n14'), st('n15')), ('last', st('n15'), END + 0.01)]
TS = {n: (a, b) for n, a, b in T}
CANDLE_OUT = TS['sleep'][1]
DAWN = TS['dawn'][0]


def wt(word, line):
    """start of a word inside a line (from words.json)"""
    W = json.load(open(os.path.join(VO, 'words.json')))
    a, b = LAY[line]['start'], LAY[line]['end']
    for w, s, e, o in W:
        if a - 0.01 <= s <= b and w.lower().strip('.,?!') == word: return s
    return a


# lightning: (time, strength); each flash is a double flicker
FLASHES = [(st('n6') + 3.0, 1.0), (st('n7') + 0.4, 0.8), (st('n8') + 0.9, 0.9), (st('n9') + 1.0, 0.7), (st('n9') + 3.2, 1.0),
           (wt('banged', 'n10') + 0.05, 1.2), (st('n10') + 2.6, 0.5)]


def flash_at(t):
    v = 0.0
    for t0, s in FLASHES:
        d = t - t0
        if 0 <= d < 0.09 or 0.16 <= d < 0.30: v = max(v, s * (1.0 if d < 0.09 else 0.7))
        elif 0.30 <= d < 0.6: v = max(v, s * 0.12 * (1 - (d - 0.3) / 0.3))
    return v


OPTS = cli('the_window')
reset()
sc = setup_render(res=OPTS['res'], samples=OPTS['samples'], frames=F)
c = sc.cycles
c.adaptive_threshold = 0.03; c.adaptive_min_samples = 8; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2
c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.volume_bounces = 0; c.use_light_tree = True
c.sample_clamp_indirect = 4.0
try: c.denoising_use_gpu = True
except AttributeError: pass
sc.render.fps = FPS
world((0.01, 0.015, 0.03), 0.05)
sc.view_settings.exposure = -0.1
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except TypeError: pass


def M(*v): return Vector(v)


LIGHTS = {}


def light(tag, ob, energy):
    LIGHTS.setdefault(tag, []).append((ob, energy)); ob.data.energy = 0; return ob


# ================================================================== the room
PLASTER = plastic('plaster', (0.55, 0.50, 0.42), rough=0.9, spec=0.1)
BOARDS = planks('floorboards', (0.36, 0.25, 0.16), (0.31, 0.21, 0.13), scale=2.4)
DARKWOOD = plastic('darkwood', (0.28, 0.18, 0.11), rough=0.6)
STONE = planks('stone', (0.40, 0.39, 0.37), (0.34, 0.33, 0.31), scale=5, bricks=True)
SHEET = plastic('sheet', (0.86, 0.85, 0.80), rough=0.8)
IRON = plastic('iron', (0.10, 0.10, 0.11), rough=0.35, spec=0.6)
W_, D_, H_ = 3.2, 3.2, 2.3
box('floor', (W_, D_, 0.1), (0, 0, -0.05), BOARDS, 0, studs=False)
box('ceil', (W_, D_, 0.1), (0, 0, H_ + 0.05), PLASTER, 0, studs=False)
box('back', (W_, 0.1, H_), (0, D_ / 2 + 0.05, H_ / 2), PLASTER, 0, studs=False)
box('left', (0.1, D_, H_), (-W_ / 2 - 0.05, 0, H_ / 2), PLASTER, 0, studs=False)
box('front', (W_, 0.1, H_), (0, -D_ / 2 - 0.05, H_ / 2), PLASTER, 0, studs=False)
for z in (0.55, 1.5): mbox('beam%.1f' % z, (W_, 0.12, 0.12), (0, -0.3 + z * 0.8, H_ - 0.06), DARKWOOD, 0.01)
# the right wall with the window opening (y -0.15 .. 0.75, z 0.55 .. 1.45)
WY0, WY1, WZ0, WZ1 = -0.15, 0.75, 0.55, 1.45
RX = W_ / 2 + 0.05
for nm, size, loc in (('r_a', (0.1, WY0 + D_ / 2, H_), (RX, (-D_ / 2 + WY0) / 2, H_ / 2)),
                      ('r_b', (0.1, D_ / 2 - WY1, H_), (RX, (WY1 + D_ / 2) / 2, H_ / 2)),
                      ('r_c', (0.1, WY1 - WY0, WZ0), (RX, (WY0 + WY1) / 2, WZ0 / 2)),
                      ('r_d', (0.1, WY1 - WY0, H_ - WZ1), (RX, (WY0 + WY1) / 2, (WZ1 + H_) / 2))):
    box(nm, size, loc, PLASTER, 0, studs=False)
mbox('sill', (0.2, WY1 - WY0 + 0.1, 0.05), (RX - 0.08, (WY0 + WY1) / 2, WZ0), DARKWOOD, 0.008)
# shutters on hinges at the outer edges of the opening; closed they meet in the middle
SH = []
for side, y in ((-1, WY0), (1, WY1)):
    p = empty('shutter%d' % side, (RX + 0.06, y, (WZ0 + WZ1) / 2))
    mbox('shutter_m%d' % side, (0.04, (WY1 - WY0) / 2 - 0.01, WZ1 - WZ0 - 0.02), (0, -side * ((WY1 - WY0) / 4), 0), DARKWOOD, 0.006, p)
    SH.append((p, side))
# the fireplace on the back wall, the mantel, her photo, the poker
FX0 = -0.85
mbox('hearth', (0.9, 0.4, 0.05), (FX0, D_ / 2 - 0.2, 0.025), STONE, 0.005)
mbox('chimney_l', (0.16, 0.3, 0.9), (FX0 - 0.38, D_ / 2 - 0.15, 0.45), STONE, 0.01)
mbox('chimney_r', (0.16, 0.3, 0.9), (FX0 + 0.38, D_ / 2 - 0.15, 0.45), STONE, 0.01)
mbox('chimney_t', (0.92, 0.3, 0.2), (FX0, D_ / 2 - 0.15, 0.8), STONE, 0.01)
mbox('mantel', (1.05, 0.36, 0.05), (FX0, D_ / 2 - 0.18, 0.92), DARKWOOD, 0.006)
mbox('grate', (0.5, 0.2, 0.08), (FX0, D_ / 2 - 0.15, 0.08), IRON, 0.005)
quad('photo', M(FX0 + 0.1, D_ / 2 - 0.08, 1.07), (0, -1, 0), 0.19, 0.24, decal_mat('nan_photo'))
mbox('photo_back', (0.2, 0.02, 0.25), (FX0 + 0.1, D_ / 2 - 0.06, 1.07), DARKWOOD, 0.003)
mbox('clock_m', (0.12, 0.1, 0.18), (FX0 - 0.3, D_ / 2 - 0.15, 1.03), DARKWOOD, 0.01)
POKER = empty('poker', (FX0 + 0.5, D_ / 2 - 0.2, 0.02))
mbox('poker_m', (0.02, 0.02, 0.55), (0, 0, 0.275), IRON, 0.004, POKER); mbox('poker_h', (0.06, 0.02, 0.02), (0, 0, 0.55), IRON, 0.004, POKER)
mbox('poker_hook', (0.04, 0.02, 0.02), (0.02, 0, 0.02), IRON, 0.004, POKER)
# the table in the middle, along Y; the chair by the window; the candle on its saucer at the head of the table
TZ = 0.48
mbox('table_top', (0.62, 1.35, 0.05), (0, 0.05, TZ - 0.025), DARKWOOD, 0.008)
for sx in (-1, 1):
    for sy in (-1, 1): mbox('tleg%d%d' % (sx, sy), (0.05, 0.05, TZ - 0.05), (sx * 0.26, 0.05 + sy * 0.6, (TZ - 0.05) / 2), DARKWOOD, 0.005)
TLEG = bpy.data.objects['tleg11']
CHAIR = empty('chair', (1.15, 0.3, 0))
mbox('chair_seat', (0.36, 0.36, 0.04), (0, 0, 0.3), DARKWOOD, 0.006, CHAIR)
mbox('chair_back', (0.04, 0.36, 0.42), (0.17, 0, 0.5), DARKWOOD, 0.006, CHAIR)
for sx in (-1, 1):
    for sy in (-1, 1): mbox('cleg%d%d' % (sx, sy), (0.03, 0.03, 0.29), (sx * 0.15, sy * 0.15, 0.145), DARKWOOD, 0.003, CHAIR)
CANDLE_P = M(0.18, 0.62, TZ)
mbox('saucer', (0.12, 0.12, 0.015), CANDLE_P + M(0, 0, 0.008), plastic('saucer', (0.8, 0.78, 0.72)), 0.004)
WAX = empty('wax', CANDLE_P + M(0, 0, 0.015))
mbox('wax_m', (0.04, 0.04, 0.16), (0, 0, 0.08), plastic('wax', (0.92, 0.88, 0.78), rough=0.5), 0.006, WAX)
FLAME = empty('flame', CANDLE_P + M(0, 0, 0.19))
mbox('flame_m', (0.02, 0.02, 0.045), (0, 0, 0.02), plastic('flame', (1.0, 0.75, 0.35), emit=25), 0.008, FLAME)
CANDLE_L = light('candle', point_light('candle_light', tuple(CANDLE_P + M(0, 0, 0.24)), 1, 0.03, color=(1.0, 0.62, 0.30)), 26)
# outside the window: the storm (lightning), and the grey of dawn
LIGHTS.setdefault('flash', [])
FLASH_L = area('flash_l', (RX + 1.6, 0.3, 1.4), 1, 1.6, color=(0.75, 0.82, 1.0)); FLASH_L.data.energy = 0
look_at(FLASH_L, (0, 0.2, 0.4))
light('dawn', area('dawn_l', (RX + 0.9, 0.3, 1.2), 1, 0.9, color=(0.62, 0.70, 0.85)), 160)
look_at(LIGHTS['dawn'][-1][0], (-0.4, 0.0, 0.1))
light('dawn', area('dawn_fill', (0.0, -1.4, 2.1), 1, 1.2, color=(0.6, 0.66, 0.78)), 14)
look_at(LIGHTS['dawn'][-1][0], (0, 0.4, 0.2))
light('rim', area('candle_rim', (-1.2, 1.2, 1.6), 1, 0.6, color=(1.0, 0.6, 0.3)), 1.5)        # the faintest warm bounce
look_at(LIGHTS['rim'][-1][0], (0, 0, 0.5))

# ================================================================== outside: the cottage, the rain, the flooded lane
GRASS = plastic('grass_night', (0.10, 0.14, 0.10), rough=0.9)
box('ground', (60, 60, 0.1), (10, 0, -0.16), GRASS, 0, studs=False)
WALL_O = planks('wall_out', (0.60, 0.58, 0.54), (0.55, 0.53, 0.50), scale=3, bricks=True)
box('o_right_a', (0.08, WY0 + D_ / 2 + 0.2, H_), (RX + 0.09, (-D_ / 2 - 0.2 + WY0) / 2, H_ / 2), WALL_O, 0, studs=False)
box('o_right_b', (0.08, D_ / 2 + 0.2 - WY1, H_), (RX + 0.09, (WY1 + D_ / 2 + 0.2) / 2, H_ / 2), WALL_O, 0, studs=False)
box('o_right_c', (0.08, WY1 - WY0, WZ0), (RX + 0.09, (WY0 + WY1) / 2, WZ0 / 2), WALL_O, 0, studs=False)
box('o_right_d', (0.08, WY1 - WY0, H_ - WZ1), (RX + 0.09, (WY0 + WY1) / 2, (WZ1 + H_) / 2), WALL_O, 0, studs=False)
ROOF = plastic('roof_slate', (0.12, 0.13, 0.16), rough=0.5)
for s in (-1, 1): mbox('roof%d' % s, (1.9, D_ + 0.6, 0.08), (s * 0.85, 0, H_ + 0.75), ROOF, 0.01, rot=(0, s * -0.72, 0))
box('gable_f', (W_, 0.08, 1.2), (0, -D_ / 2 - 0.14, H_ + 0.45), WALL_O, 0, studs=False)
mbox('chimney_out', (0.4, 0.4, 1.2), (-0.85, D_ / 2 - 0.2, H_ + 1.0), STONE, 0.01)
LANE = plastic('floodwater', (0.04, 0.05, 0.07), rough=0.05, spec=0.9)
box('lane_water', (3.0, 30, 0.02), (6.0, 0, -0.1), LANE, 0, studs=False)
for y in range(-12, 13, 2): mbox('fence%d' % y, (0.08, 0.08, 0.7), (4.3, y, 0.25), DARKWOOD, 0.008)
mbox('fence_rail', (0.05, 26, 0.06), (4.3, 0, 0.45), DARKWOOD, 0.005)
for i, (x, y) in enumerate(((8.5, -4), (9.5, 3), (8.2, 7), (-3, 6), (-3.5, -5))):
    mbox('tree_t%d' % i, (0.3, 0.3, 2.0), (x, y, 1.0), DARKWOOD, 0.01)
    mbox('tree_c%d' % i, (1.8, 1.8, 1.8), (x, y, 2.6), plastic('tree_dark', (0.05, 0.08, 0.06), rough=0.8), 0.05)
light('ext', area('moon', (14, -6, 9), 1, 6, color=(0.45, 0.55, 0.85)), 2500)
look_at(LIGHTS['ext'][-1][0], (2, 0, 0))
light('ext', area('win_glow', (RX + 0.4, 0.3, 1.0), 1, 0.5, color=(1.0, 0.62, 0.3)), 25)
look_at(LIGHTS['ext'][-1][0], (RX + 3, 0.3, 0))
GLOW = quad('win_glow_q', M(RX + 0.03, 0.3, 1.0), (1, 0, 0), WY1 - WY0, WZ1 - WZ0, plastic('win_warm', (1.0, 0.62, 0.3), emit=10))

# ================================================================== cast
HARU = B.haru('Haru')
NAN = B.Avatar('Nan', skin=(0.93, 0.80, 0.70), shirt=(0.88, 0.86, 0.82), pants=(0.88, 0.86, 0.82), shoes=(0.88, 0.86, 0.82))
hairm = plastic('Nan_hair', (0.74, 0.73, 0.72), rough=0.6); nk = NAN.p['neck']
box('Nan_hair_cap', (1.36, 1.3, 0.34), (0, 0.06, 1.2), hairm, 0.14, nk)
box('Nan_hair_back', (1.36, 0.32, 1.1), (0, 0.6, 0.7), hairm, 0.1, nk)
for sx in (-1, 1): box('Nan_hair_s%d' % sx, (0.16, 1.0, 0.8), (sx * 0.67, 0.08, 0.85), hairm, 0.06, nk)
NAN.add_faces(['closed', 'crack', 'open', 'stare'], 'nan_')
MARK = quad('Nan_mark', M(-0.42 * S, -0.6 * S - 0.0025, 0.98 * S), (0, -1, 0), 0.42 * S, 0.3 * S, decal_mat('temple_mark'), nk)
SCRAP = mbox('Nan_scrap', (0.25 * S, 0.12 * S, 0.12 * S), (0, -0.66 * S, 0.27 * S), plastic('fur', (0.10, 0.08, 0.07), rough=0.9), 0.01, nk)
FUR = []
for sd in ('L', 'R'):
    for i in range(3):
        FUR.append(mbox('Nan_fur%s%d' % (sd, i), (0.18 * S, 0.1 * S, 0.12 * S), ((-0.3 + 0.3 * i) * S, -0.45 * S, -1.78 * S),
                        plastic('fur', (0.10, 0.08, 0.07), rough=0.9), 0.005, NAN.p['arm' + sd]))
SHEET_O = empty('sheet', (0, 0, 0))
mbox('sheet_m', (0.56, 0.78, 0.07), (0, 0, 0), SHEET, 0.02, SHEET_O)
mbox('sheet_fold', (0.58, 0.08, 0.08), (0, 0.38, 0.005), SHEET, 0.02, SHEET_O)
# the thing: a big, low, hunched animal shape; dark fur, never lit except by lightning
THING = empty('thing', (0, 0, -5))
FURM = plastic('thing_fur', (0.06, 0.05, 0.05), rough=0.95, spec=0.05)
mbox('thing_body', (0.36, 0.75, 0.38), (0, 0, 0.3), FURM, 0.08, THING)
mbox('thing_shoulders', (0.44, 0.3, 0.44), (0, -0.3, 0.38), FURM, 0.1, THING)
mbox('thing_head', (0.26, 0.34, 0.24), (0, -0.62, 0.36), FURM, 0.07, THING, rot=(0.35, 0, 0))
for s in (-1, 1): mbox('thing_ear%d' % s, (0.07, 0.04, 0.1), (s * 0.09, -0.55, 0.53), FURM, 0.02, THING)
for s in (-1, 1):
    for y in (-0.3, 0.28): mbox('thing_leg%d%.1f' % (s, y), (0.11, 0.11, 0.3), (s * 0.13, y, 0.08), FURM, 0.03, THING)
for s in (-1, 1): quad('thing_eye%d' % s, M(s * 0.065, -0.79, 0.4), (0, -1, 0.3), 0.036, 0.02, plastic('eyeshine', (0.95, 0.85, 0.55), emit=7), THING)

# ================================================================== camera and helpers
cd = bpy.data.cameras.new('Cam'); cd.sensor_width = 36; cd.dof.use_dof = False; cd.clip_start = 0.02
CAM = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(CAM); sc.camera = CAM


def cam(f, pos, tgt, lens):
    CAM.location = pos; look_at(CAM, tgt); cd.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def seg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else float(t >= a)


def lerp(a, b, u): return a + (b - a) * u


def heading(frm, to): d = Vector(to) - Vector(frm); return math.atan2(d.x, -d.y)


NAN_FEET = M(0, -0.52, TZ + 0.1)                                         # lying on her back, head towards +Y
HEAD = NAN_FEET + M(0, 1.04 * 0.92 / 1.04 + 0.0, 0.02)                     # approx head centre (for cameras)


def nan_table(face='closed'):
    NAN.place(NAN_FEET, rx=-math.pi / 2)
    NAN.aim('armR', M(0.35, -0.6, 0.15), front_hint=(0, 0, 1)); NAN.aim('armL', M(-0.35, -0.6, 0.15), front_hint=(0, 0, 1))
    NAN.face(face)
    SHEET_O.location = NAN_FEET + M(0, 0.38, 0.1); SHEET_O.rotation_euler = (0, 0, 0); SHEET_O.scale = (1, 1, 1)


FLOOR_FEET = M(0.6, -0.75, 0.1)                                           # on the floor under the window, head towards it


def nan_floor():
    NAN.place(FLOOR_FEET, rx=-math.pi / 2, rz=math.radians(-58)); NAN.face('open')
    R = NAN.state['rot'].to_matrix()
    NAN.aim('armR', R @ M(0.9, 0.2, -0.35), front_hint=R @ M(0, 0, -1)); NAN.aim('armL', R @ M(-0.6, 0.7, -0.2), front_hint=R @ M(0, 0, -1))
    NAN.joint('neck', 0, 0, 20)
    SHEET_O.location = M(-0.25, 0.25, TZ - 0.02); SHEET_O.rotation_euler = (0, math.radians(-70), 0.2)


def haru_chair(sleep=0.0, face='calm'):
    HARU.place(M(1.15, 0.3, 0.1), rz=heading(M(1.15, 0.3, 0), M(0, 0.2, 0))); B.Avatar.joint(HARU, 'legL', -90); HARU.joint('legR', -90)
    HARU.joint('armL', -50, 0, 10); HARU.joint('armR', -50, 0, -10)
    HARU.joint('neck', 35 * sleep, 0, 12 * sleep); HARU.face(face)
    CHAIR.location = (1.15, 0.3, 0); CHAIR.rotation_euler = (0, 0, heading(M(1.15, 0.3, 0), M(0, 0.2, 0)) + math.pi / 2)


def head_of_nan():
    R = NAN.state['rot'].to_matrix(); return NAN.state['loc'] + R @ M(0, 0, 0.92)


# ================================================================== shots
def shot_hook(t, a, b):
    nan_table(); haru_chair(0.0, 'calm')
    u = ease(seg(t, a, b))
    return (M(-0.85, -1.35, 1.05).lerp(M(-0.75, -1.2, 1.0), u), M(0.1, 0.25, 0.5), 26)


def shot_ext(t, a, b):
    nan_table(); haru_chair()
    u = ease(seg(t, a, b))
    return (M(6.5, -3.8, 1.3).lerp(M(6.2, -3.5, 1.25), u), M(RX, 0.3, 1.2), 30)


def shot_lane(t, a, b):
    nan_table(); haru_chair()
    u = ease(seg(t, a, b))
    return (M(6.0, -9.0, 0.35).lerp(M(6.0, -8.7, 0.35), u), M(4.5, 2.0, 0.6), 24)


def shot_chair(t, a, b):
    nan_table(); u = ease(seg(t, a, b + 0.6))
    HARU.place(M(lerp(0.75, 1.0, u), lerp(-0.2, 0.25, u), 0), rz=heading(M(0.9, 0, 0), M(1.3, 0.6, 0))); HARU.face('calm')
    HARU.aim('armR', M(0.4, 0.5, -0.6), front_hint=(0, 0, 1)); HARU.aim('armL', M(0.5, 0.4, -0.6), front_hint=(0, 0, 1))
    CHAIR.location = (lerp(0.95, 1.15, u), lerp(0.15, 0.3, u), 0)
    return (M(-0.9, -1.3, 1.1), M(0.7, 0.2, 0.45), 24)


def shot_photo(t, a, b):
    nan_table(); haru_chair()
    u = ease(seg(t, a, b))
    p = M(FX0 + 0.1, D_ / 2 - 0.08, 1.07)
    return (p + M(0.05, -0.75 + 0.15 * u, 0.0), p, 40)


def shot_light(t, a, b):
    nan_table(); haru_chair()
    HARU.place(M(0.62, 0.62, 0), rz=heading(M(0.62, 0.62, 0), CANDLE_P)); HARU.face('calm')
    HARU.aim('armR', (CANDLE_P + M(0, 0, 0.22)) - HARU.joint_world('armR'), front_hint=(0, 0, 1))
    return (M(-0.4, -0.25, 1.02), CANDLE_P + M(0.05, 0.02, 0.14), 30)


def shot_wash(t, a, b):
    nan_table(); HARU.place(M(0.55, 0.65, 0), rz=heading(M(0.55, 0.65, 0), M(0, 0.6, 0))); HARU.face('calm')
    HARU.aim('armR', head_of_nan() + M(0.05, 0, 0.02) - HARU.joint_world('armR'), front_hint=(0, 0, 1))
    h = head_of_nan(); u = ease(seg(t, a, b))
    return (h + M(-0.55, -0.55, 0.45 - 0.05 * u), h + M(0, -0.25, -0.05), 30)


def shot_eyes(t, a, b):
    crack = t >= wt('left', 'n4') + 0.5
    nan_table('crack' if crack else 'closed')
    HARU.place(M(0.55, 0.65, 0), rz=heading(M(0.55, 0.65, 0), M(0, 0.6, 0))); HARU.face('uneasy')
    reach = t < wt('twice', 'n4') + 0.6
    if reach: HARU.aim('armR', head_of_nan() + M(0.02, 0, 0.08) - HARU.joint_world('armR'), front_hint=(0, 0, 1))
    h = head_of_nan(); u = ease(seg(t, a, b))
    return (h + M(0.02, -0.1, lerp(0.5, 0.38, u)), h, 34)


def shot_sleep(t, a, b):
    nan_table(); u = seg(t, a, b)
    haru_chair(ease(seg(t, a + 1.0, b - 0.8)), 'calm' if u < 0.45 else 'closed')
    WAX.scale = (1, 1, lerp(1.0, 0.35, u))
    return (M(-1.35, -1.4, 1.35), M(0.4, 0.3, 0.45), 24)


def shot_dark1(t, a, b):                                                 # she wakes; a flash shows it on the table
    nan_table(); haru_chair(1.0 if t < st('n6') else 0.0, 'closed' if t < st('n6') else 'scared')
    THING.location = (-0.08, 0.15, TZ + 0.04); THING.rotation_euler = (0, 0, math.radians(20))
    return (M(1.05, -0.4, 0.85), M(0, 0.4, 0.55), 26)


def shot_dark2(t, a, b):                                                 # her face in a flash
    nan_table(); haru_chair(0.0, 'terrified')
    THING.location = (-0.08, 0.15, TZ + 0.04)
    hd = HARU.joint_world('neck') + M(0, 0, 0.12)
    return (hd + M(-0.5, -0.05, 0.02), hd, 32)


def shot_dark3(t, a, b):                                                 # the table leg shaking
    nan_table(); haru_chair(0.0, 'terrified')
    THING.location = (-0.08 + 0.01 * math.sin(t * 40), 0.15, TZ + 0.04)
    TLEG.location.x = 0.26 + 0.006 * math.sin(t * 55)
    return (M(0.75, 0.9, 0.18), M(0.26, 0.65, 0.2), 34)


def shot_dark4(t, a, b):                                                 # the poker, swinging into the dark
    nan_table(); THING.location = (-0.08, 0.15, TZ + 0.04)
    HARU.place(M(0.55, 0.2, 0), rz=heading(M(0.55, 0.2, 0), M(0, 0.2, 0))); HARU.face('terrified')
    sw = math.sin(t * 7.5)
    R = HARU.state['rot'].to_matrix()
    HARU.aim('armR', R @ M(-0.2 * sw, -0.6, 0.6 * sw), front_hint=R @ M(0, 0, 1)); HARU.aim('armL', R @ M(0.1 - 0.2 * sw, -0.6, 0.6 * sw), front_hint=R @ M(0, 0, 1))
    POKER.location = HARU.hand_world('R'); POKER.rotation_euler = (math.radians(-90 + 70 * sw), 0, HARU.state['rot'].z)
    return (M(1.4, -0.9, 0.95), M(0.4, 0.2, 0.75), 26)


def shot_window(t, a, b):                                                # the shutters bang open; a shape goes through
    nan_table(); haru_chair(0.0, 'terrified')
    tb = wt('banged', 'n10')
    o = ease(seg(t, tb - 0.05, tb + 0.15))
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(lerp(28, 100, o)))
    g = seg(t, tb + 0.05, tb + 0.7)
    THING.location = M(lerp(0.9, 2.4, g), 0.3, lerp(0.75, 0.6, g)); THING.rotation_euler = (0, 0, math.radians(-90))
    if g >= 1: THING.location = (0, 0, -5)
    return (M(-0.6, 0.0, 0.95), M(RX, 0.3, 1.0), 28)


def shot_dawn(t, a, b):
    nan_floor(); u = ease(seg(t, a, b))
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(100))
    return (M(-1.0, -1.3, 1.3).lerp(M(-0.95, -1.2, 1.25), u), M(0, 0.1, 0.45), 26)


def shot_floor(t, a, b):
    nan_floor(); u = ease(seg(t, a, b))
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(100))
    h = head_of_nan()
    return (M(-0.2, -1.4, lerp(1.3, 0.75, u)), h.lerp(FLOOR_FEET, 0.4) + M(0, 0, 0.05), 28)


def shot_teeth(t, a, b):
    nan_floor(); u = ease(seg(t, a, b))
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(100))
    h = head_of_nan()
    return (h + M(-0.06, -0.12, lerp(0.5, 0.4, u)), h, 34)


def shot_temple(t, a, b):
    nan_floor(); u = ease(seg(t, a, b))
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(100))
    POKER.location = FLOOR_FEET + M(-0.25, 0.25, -0.08); POKER.rotation_euler = (math.radians(90), 0, math.radians(30))
    HARU.place(FLOOR_FEET + M(-0.65, 0.15, -0.1), rz=heading(FLOOR_FEET + M(-0.65, 0.15, 0), FLOOR_FEET)); HARU.face('cry')
    HARU.joint('legL', -90); HARU.joint('legR', -90); HARU.joint('armL', -45, 0, 5 * math.sin(t * 30)); HARU.joint('armR', -45, 0, -5 * math.sin(t * 31))
    h = head_of_nan()
    R = NAN.state['rot'].to_matrix()
    mk = NAN.state['loc'] + R @ M(-0.42 * S, -0.6 * S, 4 * S + 0.98 * S); nrm = R @ M(0, -1, 0)
    if t < a + 2.0: return (mk + nrm * 0.3 + R @ M(-0.12, 0, -0.05), mk, 36)  # the mark
    return (FLOOR_FEET + M(-0.2, -0.6, 0.7), FLOOR_FEET + M(-0.4, 0.15, 0.25), 30)


def shot_last(t, a, b):
    nan_floor()
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(100))
    haru_chair(0.0, 'cry'); HARU.joint('neck', 15, 0, -20)
    u = ease(seg(t, a, b))
    hd = HARU.joint_world('neck') + M(0, 0, 0.12)
    return (hd + M(-1.1 + 0.25 * u, -0.6 + 0.15 * u, 0.15), hd + M(0.1, 0, -0.05), 30)


def shot_thumb(t, a, b):
    """close over her face in the candlelight: one eye open, staring up at you; in the dark past her head, two eyes"""
    nan_table('open'); haru_chair(0.0, 'terrified')
    h = head_of_nan()
    THING.location = M(0.0, 1.62, 0.3); THING.rotation_euler = (0, 0, 0)          # eyes just over the table end
    return (h + M(0.0, -0.42, 0.3), h + M(0.0, 0.3, 0.12), 30)


SHOTS = dict(hook=(shot_hook, ['candle', 'rim']), ext=(shot_ext, ['candle', 'ext']), lane=(shot_lane, ['ext', 'candle']),
             chair=(shot_chair, ['candle', 'rim']), photo=(shot_photo, ['candle', 'rim']), light=(shot_light, ['candle', 'rim']),
             wash=(shot_wash, ['candle', 'rim']), eyes=(shot_eyes, ['candle', 'rim']), sleep=(shot_sleep, ['candle', 'rim']),
             dark1=(shot_dark1, []), dark2=(shot_dark2, []), dark3=(shot_dark3, []), dark4=(shot_dark4, []), window=(shot_window, []),
             dawn=(shot_dawn, ['dawn']), floor=(shot_floor, ['dawn']), teeth=(shot_teeth, ['dawn']), temple=(shot_temple, ['dawn']),
             last=(shot_last, ['dawn']), thumb=(shot_thumb, ['candle']))

print('building keys', F, 'frames', flush=True)
frames = [1] if THUMB else range(1, F + 1)
for fr in frames:
    t = (fr - 1) / FPS
    HARU.rest(); NAN.rest()
    HARU.place(M(30, 30, -5)); NAN.place(M(30, 31, -5))
    THING.location = (0, 0, -5); THING.rotation_euler = (0, 0, 0); TLEG.location.x = 0.26
    POKER.location = (FX0 + 0.5, D_ / 2 - 0.2, 0.02); POKER.rotation_euler = (0, math.radians(-12), 0)
    for p, side in SH: p.rotation_euler = (0, 0, side * math.radians(28 + 4 * math.sin(t * 3 + side)))   # ajar, rattling
    CHAIR.location = (1.15, 0.3, 0); CHAIR.rotation_euler = (0, 0, 0)
    WAX.scale = (1, 1, 1 if t < TS['sleep'][0] else 0.35)
    name = 'thumb' if THUMB else next(n for n, a, b in T if a <= t < b)
    a, b = TS.get(name, (0, 1))
    fn, lights = SHOTS[name]
    pos, tgt, lens = fn(t, a, b)
    morning = t >= DAWN and not THUMB
    MARK.scale = (1, 1, 1) if morning else (B.HIDE,) * 3
    SCRAP.scale = (1, 1, 1) if morning else (B.HIDE,) * 3
    for f_ in FUR: f_.scale = (1, 1, 1) if morning else (B.HIDE,) * 3
    lit = 'candle' in lights
    FLAME.scale = (1, 1, 1 + 0.15 * math.sin(t * 23) * math.sin(t * 7)) if (lit and (t < CANDLE_OUT or THUMB)) else (B.HIDE,) * 3
    WAX.location = CANDLE_P + M(0, 0, 0.015); FLAME.location = CANDLE_P + M(0, 0, 0.015 + 0.17 * WAX.scale[2] + 0.005)
    GLOW.scale = (1, 1, 1) if name in ('ext', 'lane') else (B.HIDE,) * 3
    cam(fr, pos, tgt, lens)
    HARU.key(fr); NAN.key(fr)
    for ob in [THING, TLEG, POKER, CHAIR, WAX, FLAME, SHEET_O, MARK, SCRAP, GLOW] + FUR + [p for p, s in SH]:
        ob.keyframe_insert('location', frame=fr); ob.keyframe_insert('rotation_euler', frame=fr); ob.keyframe_insert('scale', frame=fr)
    fl = 0.0 if THUMB else flash_at(t)
    FLASH_L.data.energy = 4500 * fl; FLASH_L.data.keyframe_insert('energy', frame=fr)
    for tag, ls in LIGHTS.items():
        for ob, e in ls:
            on = tag in lights and not (tag == 'candle' and t >= CANDLE_OUT and not THUMB)
            k = 1.0 + (0.08 * math.sin(t * 19) * math.sin(t * 5.3) if tag == 'candle' else 0)
            ob.data.energy = e * k if on else 0.0; ob.data.keyframe_insert('energy', frame=fr)

for act in bpy.data.actions:
    for fc in getattr(act, 'fcurves', []):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
try:
    from claylib import constant_interp; constant_interp()
except Exception as e: print('constant_interp', e)
sc.frame_start, sc.frame_end = 1, (1 if THUMB else F)
print('built', flush=True)
run(sc, OPTS)
