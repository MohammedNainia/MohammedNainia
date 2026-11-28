"""Haru #10 "The Back Seat", blocky (Roblox-STYLE, our own) (narrated, 52 s; script: YTB/horror/back_seat/script.txt).
Kit: puppets/blocky.py (cast) + puppets/blocky_props.py (car, truck, trucker, hooded man, trees, road).
Shot times follow the recorded lines (back_seat/voice/layout.json, words.json). 24 fps.
  blender -b -P scenes/back_seat.py -- [--stills 1,200] [--res 1080 1920] [--samples 32] [--out DIR]
World: the petrol station at the origin; the road runs north (+Y) from y=560 to Haru's house at its end.
The drive is one continuous timeline (drive time dt); the hook and the replay re-use moments of it."""
import bpy, os, sys, math, json, random
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'puppets'))
import haru_puppet  # noqa: F401  (puts claylib on the path)
from claylib import cli, run, reset, setup_render, world, look_at
import blocky as B
import blocky_props as P
from blocky import S, plastic, decal_mat, quad, empty
from blocky_props import mbox, area, spot

FPS = 24
VOICE = os.path.join(HERE, '..', '..', 'back_seat', 'voice')
WORDS = json.load(open(os.path.join(VOICE, 'words.json')))


def wt(word, after=0.0):
    for w, a, b, o in WORDS:
        if a >= after and w.lower().strip('.,?!') == word.lower(): return a
    raise KeyError(word)


T = dict(hook=(0, 5.2), pump=(5.2, 8.6), sneak=(8.6, 12.3), chase=(12.3, 14.6), behind=(14.6, 17.2), flash=(17.2, 23.4),
         speedo=(23.4, 24.9), pass_=(24.9, 28.2), drive_in=(28.2, 31.9), window=(31.9, 35.6), r_back=(35.6, 40.0),
         r_mirror=(40.0, 42.6), r_side=(42.6, 45.5), door=(45.5, 50.0), end=(50.0, 52.0))
END = 52.0; F = int(END * FPS)

f1 = wt('flash', 17.0); f2 = wt('flash', f1 + 0.1)
FLASH_ORIG = [17.45, f1, f2, 22.6]                                        # the drive's flashes (drive time)
FLASH_HOOK = [0.02, 2.75]
FLASH_REPLAY = [36.7, 38.7, 41.35, 43.8]


def flash_env(t, events):
    v = 0.0
    for e in events:
        d = t - e
        if 0 <= d < 1.2: v = max(v, min(1.0, d / 0.04) * math.exp(-d / 0.28))
    return v


OPTS = cli('back_seat')
reset()
sc = setup_render(res=OPTS['res'], samples=OPTS['samples'], frames=F)
c = sc.cycles
c.adaptive_threshold = 0.03; c.adaptive_min_samples = 8; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3
c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.volume_bounces = 0; c.use_light_tree = True
c.sample_clamp_indirect = 4.0
try: c.denoising_use_gpu = True
except AttributeError: pass
sc.render.fps = FPS
world((0.03, 0.04, 0.09), 0.35)
try: sc.view_settings.look = 'AgX - Punchy'
except TypeError: pass
sc.view_settings.exposure = 0.9
sun = bpy.data.lights.new('moon', 'SUN'); sun.energy = 0.25; sun.color = (0.6, 0.7, 1.0); sun.angle = math.radians(3)
so = bpy.data.objects.new('moon', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(30))


def M(*v): return Vector(v)


# ================================================================== drive timeline (drive time dt)
def speed(dt):
    if dt < 23.4: return 18.0
    if dt < 25.0: return 18.0 + 12.0 * (dt - 23.4) / 1.6
    if dt < 28.6: return 30.0
    if dt < 29.5: return 30.0 * (1 - (dt - 28.6) / 0.9)
    return 0.0


Y0, DT0 = 600.0, 12.0
_ys = [Y0]; _step = 1 / 480
for i in range(int((29.6 - DT0) / _step) + 2): _ys.append(_ys[-1] + speed(DT0 + i * _step) * _step)
STOP = _ys[-1]


def car_y(dt):
    i = (dt - DT0) / _step
    if i <= 0: return Y0 + speed(DT0) * (dt - DT0)
    i = min(i, len(_ys) - 1.001); k = int(i); return _ys[k] + (_ys[k + 1] - _ys[k]) * (i - k)


LANE = -1.25                                                              # UK: the left lane


def truck_gap(dt):
    """how far the truck is behind the car (centre to centre)"""
    if dt < 14.6: return 400.0
    if dt < 17.0: return 9.0 + (180.0 - 9.0) * (1 - (dt - 14.6) / 2.4) ** 2
    return 9.0 + 1.2 * math.sin(dt * 1.7)


# ================================================================== sets
# petrol station (origin)
conc = plastic('concrete', (0.42, 0.42, 0.44), rough=0.8)
mbox('forecourt', (40, 40, 0.1), (0, 0, -0.05), conc, 0)
canopy = plastic('canopy', (0.92, 0.92, 0.9), rough=0.5); green = plastic('station_green', (0.10, 0.45, 0.25))
mbox('canopy', (9, 7, 0.45), (0, 0, 3.6), canopy, 0.05)
mbox('canopy_band', (9.05, 7.05, 0.2), (0, 0, 3.45), green, 0.02)
quad('fuel_sign', M(0, -3.53, 3.6), (0, -1, 0), 3.2, 0.8, decal_mat('fuel_sign', emit=2.0))
for x in (-3.6, 3.6):
    for y in (-2.4, 2.4): mbox('canopy_post', (0.3, 0.3, 3.4), (x, y, 1.7), canopy, 0.03)
for x in (-0.2, 3.4):
    mbox('pump', (0.6, 0.45, 1.5), (x, 0.0, 0.75), plastic('pump_red', (0.80, 0.18, 0.15)), 0.04)
    quad('pump_screen', M(x + 0.31, 0, 1.15), (1, 0, 0), 0.3, 0.2, plastic('pump_screen', (0.4, 0.9, 0.6), emit=2.0))
    mbox('pump_island', (1.2, 2.2, 0.15), (x, 0.0, 0.075), conc, 0.02)
shop_wall = plastic('shop_wall', (0.80, 0.78, 0.72), rough=0.8)
mbox('shop', (9, 5, 3.2), (-1.0, 9.0, 1.6), shop_wall, 0.03)
quad('shop_window', M(-1.0, 6.49, 1.3), (0, -1, 0), 6.0, 1.8, plastic('shop_glow', (1.0, 0.92, 0.75), emit=2.5))
quad('shop_door', M(3.0, 6.49, 1.1), (0, -1, 0), 1.0, 2.1, plastic('shop_door', (0.85, 0.9, 0.95), emit=1.5))
STATION_LIGHTS = [area('canopy_l1', (-1.5, 0, 3.3), 260, 2.5, (0.9, 1.0, 0.95), rot=(0, 0, 0)),
                  area('canopy_l2', (2.5, 0, 3.3), 260, 2.5, (0.9, 1.0, 0.95)),
                  area('shop_l', (-1.0, 6.2, 1.5), 120, 5.0, (1.0, 0.85, 0.6), rot=(math.radians(-90), 0, 0))]
for i, (x, y) in enumerate(((-9, -6), (9, -8), (-12, 8), (10, 12), (-16, -12), (14, -14))): P.tree((x, y, 0), 1.1 + 0.1 * (i % 3), i)

# the road north and the trees along it
P.road(540, STOP + 14, 0.0, 7.0)
rnd = random.Random(10)
y = 545.0
while y < STOP - 12:
    for sx in (-1, 1):
        if rnd.random() < 0.85: P.tree((sx * rnd.uniform(5.5, 12.0), y + rnd.uniform(-2, 2), 0), rnd.uniform(0.9, 1.4), rnd.uniform(0, 6))
    y += rnd.uniform(5.0, 8.0)

# Haru's house at the end of the road
HY = STOP + 9.0
house = plastic('house', (0.88, 0.84, 0.72), rough=0.8); roof = plastic('roof', (0.30, 0.20, 0.18), rough=0.7)
mbox('drive', (4.5, 14, 0.1), (LANE, STOP - 1, -0.04), conc, 0)
mbox('house', (9, 7, 3.4), (0.5, HY + 3.5, 1.7), house, 0.03)
mbox('house_roof', (9.6, 7.6, 0.6), (0.5, HY + 3.5, 3.7), roof, 0.05)
mbox('house_roof2', (8.0, 6.0, 0.6), (0.5, HY + 3.5, 4.25), roof, 0.05)
quad('house_door', M(2.2, HY - 0.01, 1.05), (0, -1, 0), 1.0, 2.1, plastic('house_door', (0.35, 0.18, 0.14)))
for x in (-2.0, 4.2): quad('house_win', M(x, HY - 0.01, 1.6), (0, -1, 0), 1.4, 1.1, plastic('house_glow', (1.0, 0.78, 0.45), emit=2.0))
mbox('neighbour', (8, 7, 3.2), (-11.5, HY + 3.0, 1.6), plastic('house2', (0.62, 0.70, 0.78), rough=0.8), 0.03)
mbox('neighbour_roof', (8.6, 7.6, 0.6), (-11.5, HY + 3.0, 3.5), roof, 0.05)
HOME_LIGHTS = [area('porch', (2.2, HY - 1.0, 2.6), 300, 1.0, (1.0, 0.8, 0.55)),
               area('street', (-4.5, STOP - 6, 5.0), 900, 1.5, (1.0, 0.85, 0.6)),
               area('drive_fill', (3.0, STOP - 9, 4.0), 250, 4.0, (0.55, 0.65, 1.0), rot=(math.radians(-40), 0, 0))]
mbox('lamp_post', (0.15, 0.15, 5.0), (-4.5, STOP - 6, 2.5), plastic('post', (0.2, 0.2, 0.22)), 0.02)
mbox('lamp_head', (0.5, 0.3, 0.15), (-4.3, STOP - 6, 5.05), plastic('lamp_glow', (1.0, 0.85, 0.6), emit=6.0), 0.02)

# ================================================================== cast and vehicles
CAR = P.Car('car'); TRUCK = P.Truck('truck')
HARU = B.haru('Haru'); DRV = P.trucker('Trucker'); HOOD = P.hooded('Hood')
DRV.root.scale = (1.35, 1.35, 1.35)                                     # a big man next to Haru
FLOOD = area('truck_flood', (0, 0, 0), 0, 2.0, (1.0, 0.97, 0.9), rot=(math.radians(90), 0, 0))       # the high beams through the back
REPLAY_FILL = area('replay_fill', (0, 0, 0), 0, 0.8, (0.55, 0.65, 1.0))
ALL_LIGHTS = STATION_LIGHTS + HOME_LIGHTS

cd = bpy.data.cameras.new('Cam'); cd.sensor_width = 36; cd.dof.use_dof = False; cd.clip_start = 0.01
CAM = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(CAM); sc.camera = CAM


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def seg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else float(t >= a)


def lerp(a, b, u): return a + (b - a) * u


# ================================================================== placing things
def drive(dt, flash=0.0):
    """car and truck on the road at drive time dt"""
    CAR.place(M(LANE, car_y(dt), 0)); CAR.speed = speed(dt) * 2.237
    g = truck_gap(dt); TRUCK.place(M(LANE, car_y(dt) - g, 0)); TRUCK.flash = flash


def haru_driving(face='calm', look=0.0):
    HARU.place(CAR.world(P.Car.DRIVER + M(0, 0, P.Car.SEAT_Z + 0.1 - 0.4)), rz=CAR.rz + math.pi)
    HARU.joint('legL', -90); HARU.joint('legR', -90)
    for side, off in (('L', -0.13), ('R', 0.13)):
        tgt = CAR.world(M(0.38 + off, 0.5, 0.92)); HARU.aim('arm' + side, tgt - HARU.joint_world('arm' + side), CAR.wdir(M(0, 0, 1)))
    HARU.joint('neck', 0, 0, look); HARU.face(face)


def hood_at(up, reach=1.0):
    """the man behind her: up=1 sitting up and reaching for her neck, up=0 folded down behind her seat"""
    base = CAR.world(P.Car.REAR_R + M(0, 0, P.Car.SEAT_Z + 0.1 - 0.4))
    u = ease(up)
    HOOD.place(base + CAR.wdir(M(-0.2 * u, lerp(0.22, 0.12, u), lerp(-0.28, 0.0, u))), rz=CAR.rz + math.pi, rx=lerp(1.25, 0.45, u))
    HOOD.joint('legL', -90); HOOD.joint('legR', -90)
    neck = CAR.world(P.Car.DRIVER + M(0, -0.05, 0.95))
    for side in ('L', 'R'):
        d = (neck - HOOD.joint_world('arm' + side)).normalized()
        HOOD.aim('arm' + side, d.lerp(CAR.wdir(M(0, 0, -1)), 1 - u * reach).normalized(), CAR.wdir(M(0, 1, 0)))
    HOOD.joint('neck', -10 * u, 0, 0); HOOD.face('face')


def man_up(t, events, rise=0.9, start_up=False):
    """drops instantly at each flash, then slowly sits back up"""
    last = max([e for e in events if e <= t], default=None)
    if last is None: return 1.0 if start_up else 0.0
    return ease((t - last - 0.35) / rise)


def interior_flood(flash, present=1.0):
    FLOOD.location = CAR.world(M(0, -3.2, 1.15)); FLOOD.rotation_euler = (math.radians(90), 0, CAR.rz)
    FLOOD.data.energy = 25 * present + 2600 * flash


def cam_local(p, tgt, lens):
    return (CAR.world(p), CAR.world(tgt), lens)


EYE = P.Car.DRIVER + M(0.0, 0.11, P.Car.SEAT_Z + 0.1 - 0.4 + 4.75 * S)      # Haru's eyes, car-local
MIR_CAM = M(-0.10, 0.44, 1.20)


def mirror_shot(t, a, b, look=None, lens=32):
    CAR.aim_mirror(MIR_CAM, look if look is not None else EYE)
    u = ease(seg(t, a, b))
    return cam_local(MIR_CAM + M(-0.02, -0.04, 0.0).lerp(M(0.0, 0.02, 0), u), P.Car.MIRROR + M(0, 0, -0.01), lens)


# ================================================================== shots
def shot_hook(t, a, b):
    dt = 18.6 + (t - a) * 0.5; fl = flash_env(t, FLASH_HOOK)
    drive(dt, fl); interior_flood(fl)
    haru_driving('squeeze' if fl > 0.3 else 'scared'); hood_at(0)
    return mirror_shot(t, a, b)


def shot_pump(t, a, b):
    CAR.place(M(1.6, 0.0, 0)); CAR.speed = 0
    walk = seg(t, a + 1.4, b)
    if walk <= 0:
        HARU.place(M(2.45, 0.0, 0), rz=-math.pi / 2); HARU.aim('armR', M(-1, 0, -0.3), (-1, 0, 0)); HARU.face('calm')
    else:
        p = M(2.45, 0.0, 0).lerp(M(3.0, 6.0, 0), ease(walk)); HARU.place(p, rz=math.pi * 1.05); HARU.walk(t * 9); HARU.face('calm')
    return (M(5.6, -3.2, 1.5).lerp(M(5.4, -2.9, 1.45), ease(seg(t, a, b))), M(2.3, 0.9, 0.75), 28)


def shot_sneak(t, a, b):
    CAR.place(M(1.6, 0.0, 0)); CAR.speed = 0
    HARU.place(M(1.5, 7.3, 0), rz=0.0); HARU.face('calm')                # inside the shop at the counter
    u = seg(t, a + 0.6, a + 2.4)                                          # he slips from behind the pump into the back
    CAR.door_open = math.sin(math.pi * seg(t, a + 1.4, a + 2.6)) * 0.45
    if u < 1:
        p = M(-1.6, -1.2, 0).lerp(M(0.75, -0.7, 0), ease(u)); HOOD.place(p - M(0, 0, 0.25 * math.sin(math.pi * u)), rz=math.pi / 2 - 0.2)
        HOOD.walk(t * 10, 40); HOOD.joint('neck', 20, 0, 0); HOOD.face('face')
    else:
        hood_at(0)
    return (M(-3.2, -6.2, 1.1), M(0.9, -0.6, 0.7), 28)


def shot_chase(t, a, b):
    drive(t); interior_flood(0, 0); hood_at(0); haru_driving('calm')
    return (CAR.world(M(-1.2, -7.5, 3.0)), CAR.world(M(0, 6, 0.5)), 26)


def shot_behind(t, a, b):
    drive(t); g = truck_gap(t); interior_flood(0, max(0, 1 - g / 60)); hood_at(0); haru_driving('uneasy')
    return cam_local(M(-0.2, 0.25, 1.15), M(0.0, -2.5, 0.95), 24)


def shot_flash(t, a, b):
    fl = flash_env(t, FLASH_ORIG); drive(t, fl); interior_flood(fl)
    haru_driving('squeeze' if fl > 0.3 else ('scared' if t > f1 - 0.3 else 'uneasy'), look=-8 * math.sin(t * 2))
    hood_at(man_up(t, FLASH_ORIG))                                       # dark: you can't see him, but he is there
    u = ease(seg(t, a, b))
    return cam_local(M(-0.12, 0.62, 1.12).lerp(M(-0.08, 0.58, 1.12), u), M(0.36, -0.2, 1.02), 24)


def shot_speedo(t, a, b):
    drive(t); interior_flood(0); haru_driving('cry'); hood_at(0)
    return cam_local(M(0.30, 0.30, 1.02), M(0.38, 0.555, 0.86), 34)


def shot_pass(t, a, b):
    fl = flash_env(t, [26.4]); drive(t, fl); interior_flood(fl); haru_driving('cry'); hood_at(0)
    y = car_y(26.3)
    return (M(2.6, y, 0.45), CAR.world(M(0, 0.5, 0.7)), 20)


def shot_drive_in(t, a, b):
    dt = min(t, 29.6); drive(dt); interior_flood(0, 0.6); hood_at(0); haru_driving('terrified')
    CAR.rz = math.radians(6) * math.sin(math.pi * seg(t, 28.6, 29.5))
    tg = TRUCK.loc.y
    TRUCK.place(M(LANE, min(tg, STOP - 5.4), 0))
    j = seg(t, 30.3, 31.9)                                               # the trucker climbs down and runs at her car
    if j > 0:
        p = TRUCK.world(M(1.5, 0.6, 0)).lerp(CAR.world(M(1.1, 0.1, 0)), ease(j))
        DRV.place(p, rz=math.pi); DRV.walk(t * 12, 45); DRV.face('shout')
    return (M(2.6, HY - 1.2, 1.7), M(LANE, STOP - 4, 0.9), 24)


def shot_window(t, a, b):
    drive(29.6); interior_flood(0, 0.6); hood_at(0)
    TRUCK.place(M(LANE, STOP - 5.4, 0)); CAR.rz = 0.0
    haru_driving('terrified', look=-60)
    DRV.place(CAR.world(M(1.2, 0.25, 0)), rz=CAR.rz - math.pi / 2); DRV.face('shout')
    k = math.sin(t * 14)
    if t < 33.0: DRV.aim('armL', CAR.world(M(0.82, 0.1, 1.15)) - DRV.joint_world('armL') + M(0, 0, 0.12 * k), (-1, 0, 0))
    else: DRV.aim('armL', CAR.world(M(0.3, -1.0, 0.9)) - DRV.joint_world('armL'), (-1, 0, 0))   # pointing into the back
    return cam_local(M(-0.35, 0.12, 1.12), M(1.0, 0.25, 1.22), 26)


def replay_drive(t):
    return 17.2 + (t - 35.6) * 0.6


def shot_r_back(t, a, b):
    fl = flash_env(t, FLASH_REPLAY); drive(replay_drive(t), fl); interior_flood(fl)
    haru_driving('squeeze' if fl > 0.3 else 'scared')
    hood_at(man_up(t, FLASH_REPLAY, 1.0, start_up=True))
    REPLAY_FILL.location = CAR.world(M(0.15, -0.45, 1.38)); REPLAY_FILL.rotation_euler = (0, 0, CAR.rz); REPLAY_FILL.data.energy = 70
    u = ease(seg(t, a, b))
    return cam_local(M(-0.58, -1.2, 1.25).lerp(M(-0.55, -1.05, 1.22), u), M(0.32, -0.15, 1.0), 24)


def shot_r_mirror(t, a, b):
    fl = flash_env(t, FLASH_REPLAY); drive(replay_drive(t), fl); interior_flood(fl)
    haru_driving('squeeze' if fl > 0.3 else 'scared'); hood_at(man_up(t, FLASH_REPLAY, 0.8, True))
    REPLAY_FILL.location = CAR.world(M(0.15, -0.45, 1.38)); REPLAY_FILL.rotation_euler = (0, 0, CAR.rz); REPLAY_FILL.data.energy = 70
    return mirror_shot(t, a, b, EYE.lerp(P.Car.REAR_R + M(0, 0.1, 1.0), 0.45))


def shot_r_side(t, a, b):
    fl = flash_env(t, FLASH_REPLAY); drive(replay_drive(t), fl); interior_flood(fl)
    haru_driving('squeeze' if fl > 0.3 else 'scared'); hood_at(man_up(t, FLASH_REPLAY, 0.7, True))
    REPLAY_FILL.location = CAR.world(M(0.15, -0.45, 1.38)); REPLAY_FILL.rotation_euler = (0, 0, CAR.rz); REPLAY_FILL.data.energy = 70
    return cam_local(M(-2.2, -0.6, 1.0), M(0.2, -0.45, 1.0), 26)


def shot_door(t, a, b):
    drive(29.6); CAR.rz = 0.0; interior_flood(0, 0.4)
    TRUCK.place(M(LANE, STOP - 5.4, 0))
    HARU.place(M(LANE + 2.0, STOP - 4.2, 0), rz=math.radians(-150)); HARU.face('terrified')
    DRV.place(M(LANE + 2.6, STOP - 3.4, 0), rz=math.radians(-140)); DRV.face('worried'); DRV.joint('armR', -80, 0, 0)
    o = ease(seg(t, a + 0.4, a + 1.0)); CAR.door_open = o
    r = seg(t, a + 0.9, a + 3.2)
    if r <= 0: hood_at(0)
    else:
        p = CAR.world(M(-1.1, -0.7, 0)).lerp(M(-6.0, HY + 1.0, 0), ease(r)); HOOD.place(p, rz=math.radians(-160)); HOOD.walk(t * 14, 50)
        if r >= 1: HOOD.place(M(0, 0, -50))
    return (M(-5.5, STOP - 7.0, 1.5), M(LANE + 0.3, STOP + 0.8, 0.8), 24)


def shot_end(t, a, b):
    drive(29.6); CAR.rz = 0.0; interior_flood(0, 0.25); hood_at(0); HOOD.place(M(0, 0, -50))
    TRUCK.place(M(LANE, STOP - 5.4, 0)); CAR.fog_on = 1.0
    HARU.place(M(0, 0, -50)); CAR.door_open = 1.0
    REPLAY_FILL.location = CAR.world(M(0.0, -0.7, 1.36)); REPLAY_FILL.rotation_euler = (0, 0, CAR.rz); REPLAY_FILL.data.energy = 20
    return mirror_shot(t, a, b, M(0.0, -1.13, 1.02), 44)


SHOTS = [('hook', shot_hook, 'drive'), ('pump', shot_pump, 'station'), ('sneak', shot_sneak, 'station'),
         ('chase', shot_chase, 'drive'), ('behind', shot_behind, 'drive'), ('flash', shot_flash, 'drive'),
         ('speedo', shot_speedo, 'drive'), ('pass_', shot_pass, 'drive'), ('drive_in', shot_drive_in, 'home'),
         ('window', shot_window, 'home'), ('r_back', shot_r_back, 'drive'), ('r_mirror', shot_r_mirror, 'drive'),
         ('r_side', shot_r_side, 'drive'), ('door', shot_door, 'home'), ('end', shot_end, 'home')]
LIGHT_SETS = dict(station=STATION_LIGHTS, home=HOME_LIGHTS, drive=[])
BASE_E = {l.name: l.data.energy for l in ALL_LIGHTS}


def cam(f, pos, tgt, lens):
    CAM.location = pos; look_at(CAM, tgt); cd.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)


print('building keys', F, 'frames; stop at y', round(STOP, 1), flush=True)
for fr in range(1, F + 1):
    t = (fr - 1) / FPS
    for a_ in (HARU, DRV, HOOD): a_.rest(); a_.place(M(0, 0, -50))
    HARU.face('calm'); DRV.face('calm'); HOOD.face('face')
    CAR.door_open = 0.0; CAR.fog_on = 0.0; CAR.mirror.rotation_euler = (0, 0, 0); TRUCK.flash = 0.0
    TRUCK.place(M(LANE, -200, 0)); FLOOD.data.energy = 0; REPLAY_FILL.data.energy = 0
    name, fn, ls = next(s for s in SHOTS if T[s[0]][0] <= t < T[s[0]][1]) if t < END else SHOTS[-1]
    a, b = T[name]
    pos, tgt, lens = fn(t, a, b)
    if os.environ.get('SIDECAM'): pos, tgt, lens = CAR.world(M(-3.5, -0.4, 1.4)), CAR.world(M(0, -0.4, 0.9)), 30
    cam(fr, pos, tgt, lens)
    for o in (CAR, TRUCK, HARU, DRV, HOOD): o.key(fr)
    if str(fr) in os.environ.get('DBG', '').split(','): print('DBG', fr, name, 'car', tuple(round(v,2) for v in CAR.loc), 'hood', tuple(round(v,2) for v in HOOD.state['loc']), tuple(round(v,2) for v in HOOD.state['rot']), 'neck', tuple(round(v,2) for v in HOOD.joint_world('neck')), 'haru', tuple(round(v,2) for v in HARU.state['loc']), 'cam', tuple(round(v,2) for v in pos), flush=True)
    for l in (FLOOD, REPLAY_FILL):
        l.keyframe_insert('location', frame=fr); l.keyframe_insert('rotation_euler', frame=fr); l.data.keyframe_insert('energy', frame=fr)
    for l in ALL_LIGHTS:
        l.data.energy = BASE_E[l.name] if l in LIGHT_SETS[ls] else 0.0; l.data.keyframe_insert('energy', frame=fr)

try:
    from claylib import constant_interp; constant_interp()
except Exception as e: print('constant_interp', e)
sc.frame_start, sc.frame_end = 1, F
print('built', flush=True)
run(sc, OPTS)
