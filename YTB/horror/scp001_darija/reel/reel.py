"""SCP-001 Darija reel, every shot. blender -b -P reel.py -- --shot wake [--frames 1,20 | --part 0 2]  --res 540 960 --spp 24 --out test [--exr]"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); ARGV = sys.argv[sys.argv.index('--') + 1:]
def opt(k, n=1, d=None): return d if k not in ARGV else (ARGV[ARGV.index(k) + 1] if n == 1 else ARGV[ARGV.index(k) + 1:ARGV.index(k) + 1 + n])
SHOT = opt('--shot'); RES = tuple(int(v) for v in opt('--res', 2, (1080, 1920))); SPP = int(opt('--spp', 1, 48)); OUT = os.path.join(H, opt('--out', 1, 'test')); EXR = '--exr' in ARGV
exec(open(os.path.join(H, 'shots.py'), encoding='utf8').read()); i_ = [q[0] for q in SHOTS].index(SHOT); _, T0, T1, NEED, CFG = SHOTS[i_]; NEED = NEED.split(); FN = list(range(round(T0 * 12) + 1, round(T1 * 12) + 1)); N_ = len(FN)
for fl in ('set.py', 'extra.py'): exec(compile(open(os.path.join(H, fl), encoding='utf8').read(), fl, 'exec'))
AMP = np.load(os.path.join(H, 'amp.npy'))                       # voice loudness per frame, 0..1
def pulse(f, a, b, c, d): return ease(seg(f, a, b)) * (1 - ease(seg(f, c, d)))
def eyes(o=(1, 1), gaze=(0, 0), brow=0, tilt=0, pup=1.0):
    "o: lids right,left 0 shut 1 wide. gaze deg (right+, up+). brow lift m, tilt worry(+)/angry(-) deg"
    for s, q in ((1, o[0]), (-1, o[1])): e = EY[s]; e['gaze'].rotation_euler = (rad(gaze[1]), 0, rad(-gaze[0])); e['up'].rotation_euler = (rad(lerp(-74, 50, q / 1.18)), 0, 0); e['lo'].rotation_euler = (rad(lerp(16, -46, q / 1.18)), 0, 0); e['brow'].location = Vector((s * .06, .15, .104 + brow)); e['brow'].rotation_euler = (0, rad(s * tilt), 0); e['pupil'].scale = (pup, .62 * pup, pup)
def mouth(w=.92, h=.1): MOUTH.scale = (w, 1, max(.08, h))
def wind_(f, g=0): WIND.location = (f * .035 + 1.2 * g, -f * .05 - 2.2 * g, f * .06)
def body(root=(0, 0, 0), rz=0, lean=0, side=0, twist=0, bob=0): ROOT.location = root; ROOT.rotation_euler = (0, 0, rad(rz)); BODY.location = (0, 0, .95 + bob); BODY.rotation_euler = (rad(lean), rad(side), rad(twist))
def head(p=0, r=0, y=0, hood=(0, 0)): NECK.location = (0, -.01, .47); NECK.rotation_euler = (rad(p), rad(r), rad(y)); HOODP.rotation_euler = (rad(hood[0]), 0, rad(hood[1]))
def lights(fire=0, moon=0, fill=0): FIRE.data.energy, MOON.data.energy, FILL.data.energy = fire, moon, fill

def hear(f):
    f = f if f <= 4 else 4 if f < 28 else 4 + (f - 27) * 1.0          # waits at the eyepiece, then the voice at 50.79
    f = int(f) if f < 27 else 27 + (f - 27) * .15
    J = random.Random(f); j = lambda a: J.uniform(-a, a); br = sin(f * .2356); wind_(f)
    hr_, anti, pull = ease(seg(f, 5, 7)), pulse(f, 11, 12, 13, 15), ease_out_back(seg(f, 13, 18), 1.5); look = ease(seg(f, 18, 22)); sh = (f > 18) * .25; lag = ease_out_back(seg(f, 14, 20), 1.5)
    body((0, -.045 * pull + .012 * anti, 0), 0, 3 * pull - 1.5 * anti, 0, 3 * pull, .004 * br + .012 * pull); head(2 + 7 * pull + 8 * look - 5 * anti + j(sh), 5 * (1 - pull) - 3 * look, -2 * (1 - pull) + 10 * pull + 6 * look + j(sh), (-1.2 * br + 17 * (pull - lag), -9 * (pull - lag)))
    o = [lerp(lerp(.34, .62, hr_), 1.18, pull), lerp(lerp(.10, .98, ease(seg(f, 5, 8))), 1.18, pull)]; o = [.05] * 2 if f == 24 else [.75] * 2 if f == 25 else o
    g = [(0, 0), (-16, 2), (14, 3), (2, 10), (-3, 13)][0 if f < 7 else 1 if f < 10 else 2 if f < 13 else 3 if f < 21 else 4]; up = pull * .017 + .005 * hr_; eyes(o, g, 1.5 * up - .007 * (1 - hr_) - .006 * anti, -9 + 20 * pull, lerp(1.15, .88, pull)); mouth(.93, lerp(.10, 1.45, ease(seg(f, 15, 20))) * (1 - .28 * pulse(f, 22, 23, 24, 26)))
    TEL.rotation_euler = (rad(.5 * sin(f * .5) * (1 - pull) + 2.2 * sin(f * 1.4) * math.exp(-max(0, f - 14) / 4) * (f >= 14)), 0, 0)
    # far (right) hand holds the tube, fingers over the top, thumb near his face; both hands open in fear when he lets go
    tb = eyep + d * .25; k = ease_out_back(seg(f, 14, 19), 1.3); y0, z0 = Vector((-.10, .0, 1)), Vector((1, .1, .1)); W0 = tb - orient(y0, z0) @ (Vector((0, .070, -.0135 - .032)) * 1.18)
    if f < 15: arm('R', W0 + Vector((0, 0, j(.0008))), y0, z0, 'grip', (.9, -.2, -.8), bar=.032 / 1.18)
    else: arm('R', W0.lerp(Vector((.27, .44, 1.33)), k) + Vector((j(.002), 0, j(.002))), Vector((.22, .22, 1)), z0.lerp(Vector((.35, -1, .25)), k), 'fear', (1, -.3, -.7), f * .1)
    lo = Vector((-.24, .20, 1.10)); hi = Vector((-.31, .30, 1.33)); arm('L', lo.lerp(hi, k), Vector((.5, .6, -.5)).lerp(Vector((-.25, .30, 1)), k), Vector((-.6, .5, .6)).lerp(Vector((-.35, -1, .25)), k), 'rest' if f < 16 else 'fear', (-1, -.4, -.7), f * .1)
    lights(105 * (1 + j(.16)) * (1 + .75 * ease(seg(f, 16, 21))), 105, 16); cam((-.74 + .05 * ease(seg(f, 13, 19)), 1.24 - .06 * ease(f / 27), 1.54), (.045 - .03 * pull, .12 - .05 * pull, 1.53), 40, 3.2, 1.22, .0006, 0, f)


def notel(): show(TEL, False); show(LEGS, False)
PX = lambda v: ROOT.matrix_world @ Vector(v)
def still_arms(f, sw=0, k=0): bpy.context.view_layer.update(); arm('R', PX((.36, .06 + sw, .90)), (.1, .25, -1), (1, .1, 0), 'rest', (.6, -1, -.2), f * .1); arm('L', PX((-.36, .06 - sw, .90)), (-.1, .25, -1), (-1, .1, 0), 'rest', (-.6, -1, -.2), f * .1)
def walker(f):
    t = (f - 1) / 12; J = random.Random(f); j = lambda a: J.uniform(-a, a); giant(f, 0, 0); wind_(f); hit = 3.22; w = min(t, 2.6); st = w * 7.2; y = 8.0 + w * 1.5; x = -.95
    body((x, y, dune(x, y) + .035 * abs(sin(st))), -5, 3 - 12 * ease(seg(t, 2.5, 2.9)), 2.5 * sin(st), 5 * sin(st)); head(4 + 14 * ease(seg(t, 2.2, 2.8)), 0, 3 * sin(st * .5)); eyes(); notel(); still_arms(f, .15 * sin(st) * (t < 2.6))
    b = t - hit; c = ROOT.location + Vector((0, 0, 1.0)); burst(0, 50, c, 1.15, b, 1.5); q = 1 - ease(seg(b, .08, .45)); ROOT.scale = (max(.02, q),) * 3 if b > 0 else (1, 1, 1); BLAST.location = c + Vector((0, -1.2, .4)); BLAST.data.energy = 1500 * max(0, 1 - b / .8) if b > 0 else 0
    lights(); q = ease(seg(t, 0, 4)); cam((.35, -1.2 + .8 * q, .30), GP + GS * Vector((0, 0, lerp(4.3, 3.6, q))), 17, 11, 10, .006 * (0 < b < .4), 0, f)
def wide(f):
    t = (f - 1) / 12; giant(f, 0, 0); lights(); q = ease(seg(t, 0, 2.75)); cam(GP + GS * Vector((-6.5 + 2.2 * q, -14.5 + 1.8 * q, 3.2 + .9 * q)), GP + GS * Vector((-.1, 0, 5.9)), 30, 16, None, 0, 0, f)
def bowed(f):
    t = (f - 1) / 12; giant(f, .05, 0); lights(); FACE.data.energy *= 1.6; cam(GP + GS * Vector((.9 - .25 * t, -4.3 + .25 * t, 6.1)), GP + GS * Vector((0, -.9, 8.25)), 30, 16, None, 0, 4, f)
def sword(f):
    t = (f - 1) / 12; giant(f, 0, 0, fire=1.0); lights(); q = ease(seg(t, 0, 1.9)); cam(GP + GS * Vector((1.7 - .4 * q, -5.2 + .3 * q, lerp(5.9, 1.6, q))), GP + GS * Vector((0, -1.9, lerp(5.15, 3.0, q))), lerp(33, 20, q), 16, None, 0, 0, f)
def drones(f):
    t = (f - 1) / 12; giant(f, 0, 0, fire=1 + 1.5 * pulse(t, 1.2, 1.3, 1.4, 2.2)); lights(); base = GP + GS * Vector((.6, -7.2, 4.4)); tg = GP + GS * Vector((0, -2.0, 6.3)); n = 0
    for i, (e, W_, a, b, c, ph) in enumerate(DR):
        s0 = -.25 + b * .55 + t * .46; die = .62 + .25 * (i % 7) / 7; al = s0 < die or t < .8; p = base.lerp(tg, s0) + GS * Vector((a * 1.9 * (1.15 - .5 * s0), 0, c * 1.5 * (1.1 - .4 * s0))) + Vector((sin(f * .5 + ph), 0, cos(f * .4 + ph))) * .8
        show(e, al and t < 1.35 + .5 * (i % 9) / 9); e.location = p; e.scale = (GS * .30,) * 3; e.rotation_euler = (rad(-14 + 4 * sin(f * .6 + ph)), rad(6 * sin(f * .5 + ph)), rad(8 * a))
        for w_ in W_: w_.rotation_euler = (0, 0, f * 2.1 + ph + w_.location.x * 3)
        if i < 60: td = min((die - (-.25 + b * .55)) / .46, 1.35 + .5 * (i % 9) / 9); s1 = -.25 + b * .55 + td * .46; burst(i * 4, i * 4 + 4, base.lerp(tg, s1) + GS * Vector((a * 1.9 * (1.15 - .5 * s1), 0, c * 1.5 * (1.1 - .4 * s1))), GS * .28, t - td, .5)
    BLAST.location = GP + GS * Vector((0, -5, 6)); BLAST.data.shadow_soft_size = GS * .5; BLAST.data.energy = 900 * GS * GS * pulse(t, 1.0, 1.4, 1.6, 2.4); cam(GP + GS * Vector((1.3, -8.3, 4.0)), GP + GS * Vector((0, 0, 6.1)), 24, 16, None, .003 * (t > 1.1), 0, f)
def missile(f):
    t = (f - 1) / 12; giant(f, 0, 0); lights(); a = GP + GS * Vector((-4.2, -9.5, 3.2)); b = GP + GS * Vector((.35, -1.25, 6.7)); k = min(1, t / .58); p = a.lerp(b, k ** 1.3); MI.location = p; MI.rotation_euler = (b - a).to_track_quat('Y', 'Z').to_euler(); MI.scale = (GS * .20,) * 3; show(MI, k < 1)
    for i in range(40): tt = t - i * .0145; burst(i, i + 1, a.lerp(b, max(0, min(1, (i * .0145) / .58)) ** 1.3), GS * .16, tt if k < 1 or tt > 0 else -1, .2)
    burst(40, 130, b, GS * 1.35, t - .58, .5); BLAST.location = b + GS * Vector((0, -2, 0)); BLAST.data.shadow_soft_size = GS * .4; BLAST.data.energy = 5000 * GS * GS * max(0, 1 - (t - .58) / .7) * (t >= .58); cam(GP + GS * Vector((-1.9, -7.6, 4.6)), GP + GS * Vector((0, -.5, 6.0)), 25, 16, None, .016 * (t >= .58) * math.exp(-(t - .58) * 3), 0, f)
def launcher(f):
    t = (f - 1) / 12; lights(); LA.location = (1.0, 15, dune(1, 15) + .1); LA.rotation_euler = (0, 0, rad(-28)); show(MI, False); LANT.data.energy = 90000; LANT.location = (-16, 2, 14); hit = .85; b = t - hit; c = LA.location + Vector((0, 0, 1.4)); burst(0, 150, c, 3.3, b, 1.8); gl = ease(seg(t, .2, hit)); BLAST.location = c + (Vector((0, 0, lerp(26, 7, gl))) if b < 0 else Vector((0, -4, 3))); BLAST.data.energy = 9000 * gl if b < 0 else 14000 * max(.12, 1 - b / 1.1); BLAST.data.shadow_soft_size = 1
    if b >= 0: LA.rotation_euler = (rad(9 * ease(seg(b, 0, .2))), rad(14 * ease(seg(b, 0, .25))), rad(-28)); LA.location.z += .5 * sin(pi * seg(b, 0, .4)); RK.rotation_euler = (rad(lerp(38, -6, ease(seg(b, .05, .35)))), 0, rad(18 * ease(seg(b, 0, .3))))
    cam((-2.6 + .4 * t, 3.2, 1.0), (1.0, 15, 2.6 + .5 * max(0, b)), 30, 16, 12, .016 * (b > 0) * math.exp(-max(0, b) * 2.5), 0, f)
def sci_light(f, k=1.0): J = random.Random(f); lights(85 * k * (1 + J.uniform(-.16, .16)), 130, 14)
def scare(f):
    t = (f - 1) / 12; J = random.Random(f); j = lambda a: J.uniform(-a, a); br = sin(f * .27); q = ease(seg(t, 0, 4)); hr = ease(seg(t, 1.9, 2.2)); notel(); wind_(f); body((0, 0, 0), 0, 1, 0, 2, .004 * br); head(7 + 2 * sin(t * 1.1) + 3 * hr, 2 * sin(t * .8), 10 * sin(t * .9) * (1 - hr) - 7 * hr)
    g = (0, 7) if t < .8 else (-13, 5) if t < 1.3 else (10, 6) if t < 1.9 else (-4, 4); o = .05 if f in (14, 33) else lerp(.72, 1.12, hr); eyes((o, o), g, .004 + .012 * hr, 4 + 12 * hr, lerp(1.1, .85, hr)); mouth(.85, .12 + .28 * ease(seg(t, 2.2, 2.6))); still_arms(f)
    sci_light(f); cam((-.48 + .12 * q, 1.42 - .42 * q, 1.56), (0, .10, 1.60), 42, 3.2, None, .0006, 0, f)
def hold_head(f, k, tr):
    J = random.Random(f * 3); j = lambda a: J.uniform(-a, a) * tr; bpy.context.view_layer.update(); hm = HEAD.matrix_world
    for s, tg in ((1, 'R'), (-1, 'L')): hi = hm @ Vector((s * .190, .015, -.085)) + Vector((j(.003), j(.003), j(.003))); lo = PX((s * .34, .12, .96)); arm(tg, lo.lerp(hi, k), Vector((s * .1, .3, -1)).lerp(Vector((-s * .12, .08, 1)), k), Vector((s, .1, 0)).lerp(Vector((s, -.1, .1)), k), 'rest' if k < .35 else 'open', (s * .8, -.3, -.8), f * .1)
def resist(f):
    t = (f - 1) / 12; J = random.Random(f); j = lambda a: J.uniform(-a, a); q = ease(seg(t, 0, 3.9)); k = ease_out_back(seg(t, .12, .62), 1.2); tr = k; notel(); wind_(f); pu = ease(seg(t, 1.85, 2.3)); body((0, 0, 0), 0, -4 * k + 2 * pu, 1.5 * sin(t * 5) * k, 0, .003 * sin(f * .5)); head(-9 * k + 13 * pu + j(.7) * tr, 4 * sin(t * 6) * k + j(.6) * tr, j(.8) * tr)
    sq = k * (1 - pu); eyes((lerp(1.1, .16, sq) if t < 1.85 else 1.18, lerp(1.1, .30, sq) if t < 1.85 else 1.18), (j(2), lerp(3, 9, pu)), -.006 * sq + .020 * pu, lerp(-10, 18, pu), lerp(.9, .62, pu)); mouth(lerp(.9, 1.15, sq), lerp(.18, .42, sq) + .75 * pu * (1 + j(.1)))
    hold_head(f, k, tr); sci_light(f, 1 + .6 * pu); cam((.34 - .2 * q, 1.34 - .22 * q, 1.55), (0, .10, 1.585), 40, 3.2, None, .0016 * tr, 3 * sin(t * 2) * k, f)
def forget(f):
    t = (f - 1) / 12; J = random.Random(f); j = lambda a: J.uniform(-a, a); hit = .32; b = t - hit; k = 1 - ease(seg(b, .75, 1.35)); bl = ease(seg(b, .1, .7)); lk = ease_out_back(seg(t, 2.55, 3.15), 1.0); notel(); wind_(f); body((0, 0, 0), 0, 1 - 4 * (k if b < .5 else 0) * pulse(b, 0, .05, .2, .5), 0, 0, .004 * sin(f * .22)); head(lerp(4, -3, bl) - 17 * lk + (j(.8) if 0 < b < .5 else 0), lerp(0, 5, bl) * (1 - .5 * lk), 0)
    o = 1.18 if b < .2 else lerp(1.18, .78, bl); o = .05 if f in (26, 27, 44) else o; eyes((o, o), (0, lerp(9, 0, bl) - 19 * lk), lerp(.02, .004, bl) + .008 * lk, lerp(18, 2, bl) + 7 * lk, lerp(.62, .45, bl)); mouth(.85, lerp(1.1, .30, bl)); col = lerp(0, 1, bl); IRIS.node_tree.nodes['Hue/Saturation/Value'].inputs['Color'].default_value = (lerp(.075, .50, bl), lerp(.028, .47, bl), lerp(.008, .44, bl), 1)
    bpy.context.view_layer.update(); hm = HEAD.matrix_world
    for s, tg in ((1, 'R'), (-1, 'L')):
        hi = hm @ Vector((s * .190, .015, -.085)); lo = PX((s * .33, .14, .92)); up = PX((s * .125, .40, 1.27)) + Vector((0, 0, .004 * sin(f * .5 + s))); W = hi.lerp(lo, 1 - k).lerp(up, lk); fy = Vector((-s * .12, .08, 1)).lerp(Vector((s * .1, .3, -1)), 1 - k).lerp(Vector((s * .10 + .05 * sin(t * 3), -.10, 1)), lk); bz = Vector((s, -.1, .1)).lerp(Vector((s, .1, 0)), 1 - k).lerp(Vector((s * .25, 1, .1)), lk); arm(tg, W, fy, bz, 'open' if k > .65 or lk > .4 else 'rest', (s * .9, -.3, -.8), f * .1)
    lights(85 * (1 + J.uniform(-.1, .1)) * lerp(1.5, .55, bl), 130, 20); q = ease(seg(t, .5, 4.3)); cam((.12 * (1 - q), 1.16 + .36 * q, 1.56 - .05 * q), (0, .10, lerp(1.60, 1.47, q)), lerp(42, 33, q), 4, None, .005 * (0 < b < .45), 0, f)
def post_(x=.9, y=1.1, lamp=14, tent=True):
    z = dune(x, y); PST.location = (0, 0, 0); TB.location = (x, y, z); LN.location = (x + .14, y - .06, z + .645); LAMP.location = LN.location + Vector((0, 0, .1)); LAMP.data.energy = lamp
def post(f):
    t = (f - 1) / 12; J = random.Random(f); br = sin(f * .22); giant(f, 0, 0); wind_(f); g = .3 * sin(t * 1.3); body((-.35, 0, 0), 4, 2, 0, 0, .005 * br); head(1 + 2 * br * .4, 0, 7 * ease(seg(t, 1.3, 1.9)), (-3 * g, 4 * g)); eyes(); post_(.52, .50, 15 * (1 + J.uniform(-.12, .12))); still_arms(f); arm('R', eyep + Vector((-.35, 0, 0)) + d * .25 + Vector((.05, 0, -.07)), (-.1, 0, 1), (1, .1, .1), 'grip', (.9, -.2, -.8), bar=.032 / 1.18)
    lights(0, 60, 3); q = ease(seg(t, 0, 3.5)); cam((.55 - .1 * q, -3.3 + .4 * q, 1.02), (-4.0, 40, 7.4), 31, 7, 3.4, 0, 0, f)
def talk_light(f, k=1): J = random.Random(f); lights(70 * k * (1 + J.uniform(-.14, .14)), 95, 12)
def hold_radio(f, near, tilt=0):
    "walkie-talkie in the right fist, near 0 = at his ear side and listening .. 1 = in front of the mouth"
    bpy.context.view_layer.update(); hm = HEAD.matrix_world; p = (hm @ Vector((.215, .170, -.10))).lerp(hm @ Vector((.085, .285, -.135)), near); up = Vector((.18, -.08, 1)).normalized(); bk = Vector((.35, 1, 0)).lerp(Vector((.45, 1, .1)), near); bk = (bk - up * bk.dot(up)).normalized(); x = bk.cross(up); RD.location = p; RD.rotation_euler = Matrix((x, -bk, up)).transposed().to_euler() if 0 else Matrix((-x, -bk, up)).transposed().to_euler()
    fy = Vector(-x) if (-x).x < 0 else Vector(x); bz = bk; M = orient(fy, bz); arm('R', p - M @ (Vector((0, .066, -.0135 - .022)) * 1.18) - up * .030, fy, bz, 'grip', (.8, -.1, -1), bar=.0225); arm('L', PX((-.34, .08, .90)), (-.1, .25, -1), (-1, .1, 0), 'rest', (-.6, -1, -.2), f * .1)
def radio_(f, near, lk, am, br_, mo=.1):
    J = random.Random(f); j = lambda a: J.uniform(-a, a); notel(); wind_(f); body((0, 0, 0), 0, 2, 0, -4, .004 * sin(f * .24)); head(1 + lk[2], 3, lk[3], (-1, 0)); o = .05 if f % 31 in (11,) else br_[0]; eyes((o, o * .95), lk[:2], br_[1], br_[2], .95); mouth(.88, mo); hold_radio(f, near); post_(.75, .55, 9); glow(LED, 25 * am); talk_light(f)
def radio(f):
    t = (f - 1) / 12; a = AMP[FN[f - 1]]; radio_(f, .15, ((9, -3, -2, -6) if t < 1.2 else (-6, 4, 0, -2)), .25 + a, (.88, .003, 4)); q = ease(seg(t, 0, 1.9)); cam((.44 - .1 * q, 1.02 - .06 * q, 1.53), (.13, .12, 1.53), 32, 3.2, None, .0006, 0, f)
def ask(f):
    t = (f - 1) / 12; a = AMP[FN[f - 1]]; radio_(f, 1, (-10, 5, 3, -5), 0, (1.05, .012, 13), .10 + 1.15 * a); cam((.16, 1.12, 1.54), (.06, .12, 1.53), 33, 3.2, None, .0006, 0, f)
def radio2(f):
    t = (f - 1) / 12; a = AMP[FN[f - 1]]; w_ = ease(seg(t, .9, 1.3)); radio_(f, .15, (lerp(9, -14, w_), lerp(-2, 6, w_), 0, lerp(-6, 9, w_)), .25 + a, (lerp(.85, 1.02, w_), .004 + .006 * w_, 5 + 5 * w_)); cam((.40, .98, 1.53), (.13, .12, 1.53), 35, 3.2, None, .0006, 0, f)
def hold_paper(f, c, n, up, sh=0):
    "letter held by its lower corners: thumbs in front, fingers behind"
    J = random.Random(f); c = Vector(c) + Vector((J.uniform(-sh, sh), 0, J.uniform(-sh, sh))); n = Vector(n).normalized(); up = Vector(up); up = (up - n * up.dot(n)).normalized(); x = up.cross(n) * 1; M = Matrix((x, -n, up)).transposed(); PAP.location = c; PAP.rotation_euler = M.to_euler(); return c, x, n, up
def reader(f, sh=0.0, lk=-16, br_=(.8, .002, 3), mo=.1, rd=0):
    notel(); wind_(f); body((0, 0, 0), 0, 2, 0, 0, .004 * sin(f * .24)); head(-10 + lk * .3, 0, 0); o = .05 if f == 17 else br_[0]; eyes((o, o), (rd, lk), br_[1], br_[2], .9); mouth(.88, mo); post_(.75, .55, 9); c, x, n, up = hold_paper(f, (0, .47, 1.30), (0, -1, .62), (0, .6, 1), sh); bpy.context.view_layer.update()
    for s, tg in ((1, 'R'), (-1, 'L')): e_ = c + Vector((s * .088, 0, 0)) - up * .030 + n * .0005; fy = Vector((-s, 0, 0)) + up * .22; M = orient(fy, -n); arm(tg, e_ - M @ (Vector((0, .072, -.0135)) * 1.18), fy, -n, 'pinch' if 0 else 'hold', (s * .8, -.3, -1), f * .1)
FOLD = lambda t: {'letter': 174, 'name': lerp(174, 0, ease(seg(t, .15, .6))), 'date': 0}[SHOT]
def pov(): show(ROOT, False)
def letter(f):
    t = (f - 1) / 12; reader(f, .0004); pov(); talk_light(f, 2.1); FILL.location = (-.45, -.55, 2.25); C.look_at(FILL, (0, .47, 1.3)); FILL.data.size = .5; FILL.data.color = (1, .66, .36); FILL.data.energy = 15 + 1.5 * sin(f * 2.3); MOON.data.energy = 10; fold(FOLD(t)); q = ease(seg(t, 0, 2.2)); cam((.02, lerp(-.10, .0, q), lerp(1.74, 1.70, q)), (0, .47, lerp(1.345, 1.355, q)), lerp(33, 38, q), 8, None, .0007, 0, f)
def scope(f):
    t = (f - 1) / 12; giant(f, 0, 0); lights(); cam((1.5 * sin(t * 1.4) + 6, 20, 3), GP + GS * Vector((.12 * sin(t * 1.9), 0, 6.0 + .10 * sin(t * 2.3 + 1))), 24, 16, None, 0, 0, f)
def name(f):
    t = (f - 1) / 12; reader(f, .0009); pov(); talk_light(f, 2.1); FILL.location = (-.45, -.55, 2.25); C.look_at(FILL, (0, .47, 1.3)); FILL.data.size = .5; FILL.data.color = (1, .66, .36); FILL.data.energy = 15 + 1.5 * sin(f * 2.3); MOON.data.energy = 10; fold(FOLD(t)); q = ease(seg(t, .5, 1.5)); cam((.02, lerp(.0, .09, q), 1.70 - .05 * q), (0, .47, lerp(1.350, 1.290, q)), lerp(33, 39, q), 8, None, .001, 0, f)
def dread(f):
    t = (f - 1) / 12; k = ease(seg(t, .15, .5)); reader(f, .003, lerp(-16, -14, k), (lerp(.9, 1.18, k), .006 + .018 * k, 5 + 14 * k), .15 + .55 * k, 0); talk_light(f); cam((-.30, 1.18 - .10 * t, 1.60), (0, .12, 1.56), 46, 3.2, None, .0008, 0, f)
def date(f):
    t = (f - 1) / 12; reader(f, .002); pov(); talk_light(f, 2.1); FILL.location = (-.45, -.55, 2.25); C.look_at(FILL, (0, .47, 1.3)); FILL.data.size = .5; FILL.data.color = (1, .66, .36); FILL.data.energy = 15 + 1.5 * sin(f * 2.3); MOON.data.energy = 10; fold(FOLD(t)); cam((.02, .14 + .05 * t, 1.60), (0, .47, 1.24), 44, 8, None, .002, -3, f)
def wake(f):
    t = (f - 1) / 12; J = random.Random(f); j = lambda a: J.uniform(-a, a); br = sin(f * .2356); h = .30 * ease(seg(t, .15, .55)) + .32 * ease(seg(t, .70, 1.1)) + .38 * ease(seg(t, 1.25, 1.65)); lt = 1.72; lit = seg(t, lt, lt + .17); g = ease(seg(t, lt, lt + .3)) * (1 - .4 * ease(seg(t, 2.4, 3.2))); st = ease_out_back(seg(t, lt + .05, lt + .6), 1.2); giant(f, h, lit, .9 * ease(seg(t, lt + .1, lt + .6))); wind_(f, ease(seg(t, lt, 3.2)))
    y = 8.2 - 1.1 * st; body((-1.15 - .03 * st, y, dune(-1.15, y) + .06 * abs(sin(pi * 2 * seg(t, lt, lt + .7)))), -6, -3 + 15 * st, 1.5 * st, 0, .004 * br); head(10 + 14 * h + 4 * st + j(.2), 0, -6, (-10 * g + 6 * sin(f * 1.9) * g, 5 * g * sin(f * 1.3))); eyes(); bpy.context.view_layer.update()
    for s, tg in ((1, 'R'), (-1, 'L')): arm(tg, PX((s * .39, lerp(.10, .30, st), lerp(.92, 1.50, st))), (s * .27, .3, lerp(-1, 1, st)), (s * .9, lerp(.2, -.9, st), .1), 'rest' if st < .5 else 'fear', (s * .7, -1, -.3), f * .1)
    notel(); lights(); q = ease(seg(t, 0, 1.6)); cam((.3, -1.2, .28), GP + GS * Vector((0, 0, lerp(3.2, 5.0, q))), 17, 11, 9, .012 * math.exp(-max(0, t - lt) * 3) * (t >= lt) + .004 * (round(t * 12) in (6, 7, 13, 14)), 0, f)
def face(f):
    t = (f - 1) / 12; lit = ease(seg(t, .12, .32)); k = ease(seg(t, .35, .95)); giant(f, lerp(.62, .84, ease(seg(t, 0, .6))), lit, k); lights(); FACE.data.energy *= 1.25; cam(GP + GS * Vector((.30, -4.3 + .55 * ease(seg(t, .1, 1.5)), 6.35)), GP + GS * Vector((0, -.8, 8.45)), 31, 16, None, .0035 * (t > .3) + .009 * pulse(t, .1, .2, .3, .6), -3, f)
def turn(f):
    t = (f - 1) / 12; k = ease(seg(t, .12, 1.25)); giant(f, 1, 1, .8 * (1 - k), rad(118 * k)); lights(); GN.rotation_euler = (rad(6), 0, rad(26 * pulse(t, 0, .35, .8, 1.25))); cam(GP + GS * Vector((1.0, -10.5, 3.6)), GP + GS * Vector((0, -.2, 7.0)), 30, 16, None, .003, 0, f)
def gate_common(f, op, am): glow(CRACK, am); DOOR[-1].rotation_euler = (0, 0, rad(-op)); DOOR[1].rotation_euler = (0, 0, rad(op)); show(EYEB, False); [show(h, False) for h in BHL.values()]; G.location = GP + GS * Vector((3.7, -1.6, 0))
def gate(f):
    t = (f - 1) / 12; giant(f, .8, 1, 0, rad(164)); q = ease(seg(t, 0, 3.25)); kn = max(math.exp(-max(0, t - b) * 7) * (t >= b) for b in (1.85, 2.55, 3.0)); gate_common(f, 2.2 * kn, 5 + 9 * q + 60 * kn); lights(); cam(GP + GS * Vector((-.9, -8.2 + 2.0 * q, .9)), GP + GS * Vector((.55 - .2 * q, 2, 5.7 + .3 * q)), 19, 16, None, .008 * kn, 0, f)
def open_(f):
    t = (f - 1) / 12; giant(f, .8, 1, 0, rad(164)); k = ease_out_back(seg(t, .15, 1.15), .6); op = 50 * k; gate_common(f, op, 0); [show(o, False) for o in bpy.data.objects if o.name.startswith('crack')]; lights()
    for tg, s, z, dl in (('L', 1, 9.0, .55), ('R', -1, 2.6, .85)):
        r_ = ease_out_back(seg(t, dl, dl + .5), .9); o = BHL[tg]; show(o, t > dl); ed = Vector((s * (3.78 - 3.74 * cos(rad(op))), 1.5 - 3.74 * sin(rad(op)), z + .12 * sin(f * .8 + s))); fy = Vector((s * .80, -.60, .10)); bz = Vector((-s * .60, -.80, 0)); place(o, ed - fy.normalized() * lerp(5.5, 1.75, r_) + bz * .55, fy, bz, 25)
    ek = ease(seg(t, 1.25, 1.5)); show(EYEB, t > 1.25); EYEB.scale = (1, 1, max(.04, ek)); EYEB.location = (.22 * sin(t * 9) * (t > 1.7), 3.6, 7.1); EYEB.rotation_euler = (rad(20), 0, rad(7 * sin(t * 7) * (t > 1.7))); EW.node_tree.nodes['heat'].outputs[0].default_value = 2.2 * ek; glow(ER, 1.6 * ek); glow(bpy.data.materials['br2'], 2.6 * ek); EWL.location = GP + GS * Vector((.3, 1.5, 6.3)); EWL.data.energy = 260 * GS * GS * ek; cam(GP + GS * Vector((-.35, -6.2 + 1.2 * ease(seg(t, 0, 2.6)), 1.0)), GP + GS * Vector((.25, 2, 6.0)), 20, 16, None, .004 + .008 * pulse(t, 1.1, 1.3, 1.5, 2), 0, f)
globals()['open'] = open_ if SHOT == 'open' else open
if 'cloud' in NEED:
    for a in {'bowed': [(-3.2, -.4, 7.1, 2.6, 14, 1), (3.3, -.2, 7.3, 2.6, 14, 2)], 'turn': [(-3.6, 1, 7.0, 2.6, 14, 1), (3.9, 1, 7.4, 2.6, 14, 2)], 'wide': [(-4.2, -2.2, 6.9, 3.4, 16, 1), (3.9, -1.9, 7.3, 3.2, 16, 2), (-2.6, -3.0, 2.2, 3.0, 14, 6), (3.2, -3.2, 1.3, 2.6, 14, 7)]}.get(SHOT, [(-3.4, -.3, 7.0, 2.6, 14, 1), (3.4, -.1, 7.4, 2.6, 14, 2)] if SHOT == 'face' else [(-3.3, -2.6, 5.6, 3.4, 16, 1), (3.4, -1.6, 6.6, 3.2, 16, 2), (-3.9, 1.5, 9.2, 3.8, 16, 4), (4.1, 1.8, 10.0, 3.6, 16, 5)]): cloud(*a)
os.makedirs(OUT, exist_ok=True); s = sc.render.image_settings
if EXR:
    vl = sc.view_layers[0]; vl.use_pass_z = True
    if hasattr(s, 'media_type'): s.media_type = 'MULTI_LAYER_IMAGE'
    s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '16'
if opt('--blend'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, opt('--blend')))
fr = [int(v) for v in opt('--frames').split(',') if int(v) <= N_] if opt('--frames') else range(1, N_ + 1)
FUN = globals()[SHOT]
for f in fr:
    if EXR and os.path.exists(os.path.join(OUT, f'{SHOT}_{f:03d}.exr')) and '--redo' not in ARGV: continue
    t0 = time.time(); FUN(f); sc.render.filepath = os.path.join(OUT, f'{SHOT}_{f:03d}'); bpy.ops.render.render(write_still=True); print('FRAME', SHOT, f, round(time.time() - t0, 1), flush=True)
