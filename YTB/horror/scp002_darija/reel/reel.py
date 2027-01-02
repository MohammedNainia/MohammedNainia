"""SCP-002 Darija reel, every shot. blender -b -P reel.py -- --shot chair [--frames 1,20]  --res 540 960 --spp 20 --out test   (always EXR; post.py finishes the picture)"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); ARGV = sys.argv[sys.argv.index('--') + 1:]
def opt(k, n=1, d=None): return d if k not in ARGV else (ARGV[ARGV.index(k) + 1] if n == 1 else ARGV[ARGV.index(k) + 1:ARGV.index(k) + 1 + n])
SHOT = opt('--shot'); RES = tuple(int(v) for v in opt('--res', 2, (1080, 1920))); SPP = int(opt('--spp', 1, 32)); OUT = os.path.join(H, opt('--out', 1, 'test'))
exec(open(os.path.join(H, 'shots.py'), encoding='utf8').read()); i_ = [q[0] for q in SHOTS].index(SHOT); _, T0, T1, NEED, CFG = SHOTS[i_]; NEED = NEED.split(); FN = list(range(round(T0 * 12) + 1, round(T1 * 12) + 1)); N_ = len(FN)
for fl in ('base.py', 'set.py', 'extra.py'): exec(compile(open(os.path.join(H, fl), encoding='utf8').read(), fl, 'exec'))
AMP = np.load(os.path.join(H, 'amp.npy'))                       # voice loudness per frame, 0..1
def pulse(f, a, b, c, d): return ease(seg(f, a, b)) * (1 - ease(seg(f, c, d)))
def amp(f): return float(AMP[min(len(AMP) - 1, FN[f - 1] - 1)])
Q = lambda o, v: (bpy.context.view_layer.update(), o.matrix_world @ Vector(v))[1]
def mp(f, seed=0): r = random.Random(f * 31 + seed); return lambda a: r.uniform(-a, a)

# ---------------- the hook: a chair that was a man
def chair(f):
    t = (f - 1) / 12; room(f, t, 1.0, .25, .8, .012, .6); q = ease(seg(t, .5, 3.1)); tw = pulse(t, 3.25, 3.42, 3.5, 3.62) + .8 * pulse(t, 3.66, 3.78, 3.84, 3.98)
    for i, e in enumerate(FGR): e.rotation_euler = (rad(17 * tw * (1 - .25 * abs(i - 1))), 0, 0)
    SKL.rotation_euler = (rad(-3), 0, rad(3 * sin(t))); h = Q(SKR, (.010, .10, -.02)); a = Vector((.62, 1.02, 1.28)); b = h + Vector((-.16, -.46, .20)); lit(KEY, (.1, 1.2, 2.2), (.7, 2.6, .8), 18, .5, (1, .58, .30)); lit(RIM, (1.7, 3.5, 2.3), (.8, 2.7, 1.0), 30, .5, (1, .5, .2))
    cam(a.lerp(b, q), Vector((.78, 2.65, .86)).lerp(h, q), lerp(20, 34, q), lerp(8, 5, q), None, .0008, lerp(-3, 2, q), f)
def fall(f):
    t = (f - 1) / 12; hills(f); k = min(1, t / 1.72); p = Vector((-19, 52, 31)).lerp(Vector((3.5, 34, 2.2)), k ** 1.25); ROCK.location = p; ROCK.rotation_euler = (t * 3, t * 2, 0); show(ROCK, k < 1); q0 = lambda u: Vector((-19, 52, 31)).lerp(Vector((3.5, 34, 2.2)), max(0, min(1, u / 1.72)) ** 1.25)
    for i in range(70): tt = i * .022; burst(i, i + 1, q0(t - tt) + Vector((0, .6, 0)), 1.5, tt * .55 if t - tt > 0 and k < 1 else (tt * .55 + t - 1.72 if t - tt > 0 else -1), .5)
    burst(70, 170, Vector((3.5, 33, 2.0)), 9, t - 1.70, .6); BLAST.location = p + Vector((-1, -3, 1)) if k < 1 else Vector((3.5, 27, 6)); BLAST.data.energy = lerp(2500, 9000, k) if k < 1 else 42000 * max(.1, 1 - (t - 1.72) / .8); BLAST.data.shadow_soft_size = 1.5
    cam((-1.2, -1.0, 1.9), (lerp(-4.0, 2.5, ease(k)), 40, lerp(17, 6.5, ease(k))), 20, 16, 30, .012 * (t > 1.72) * math.exp(-(t - 1.72) * 3), 0, f)
def crater(f):
    t = (f - 1) / 12; hills(f, True, t); burst(0, 60, Vector((5.2, 25.5, 2.6)), 2.6, .75 + t * .5, 1.5); BLAST.location = (1.5, 17.5, 2.8); BLAST.data.energy = 520 * (1 + .2 * sin(f * 2.1)); BLAST.data.shadow_soft_size = .8; cam((-2.2 + .3 * t, 6.5, 1.5), (1.6, 21, 2.9), 23, 16, 14, .002, 0, f)
# ---------------- the ball and its door
def cham(f, k=1.0, red=1.0): J = mp(f, 2); CT.data.energy = 420 * k; CBK.data.energy = 380 * k; RED.data.energy = 60 * red * (.35 + .65 * (sin(f * .55) * .5 + .5))
def hatch(f):
    t = (f - 1) / 12; cham(f); w_ = 210 * ease(seg(t, .15, 1.35)) ; ballf(f, t, .05, .9, 2.2, 0, w_); GLOWD.data.energy = 0; lit(KEY, (-1.9, -2.6, 2.3), (0, HY, 1.1), 55, .6, (1, .62, .36)); q = ease(seg(t, 0, 1.4)); cam((-.55 + .25 * q, -3.55 + .5 * q, 1.0 + .1 * q), (0, HY, 1.08), 22, 8, None, .0012, -3 + 2 * q, f)
def opening(f):
    show(CH, False); t = (f - 1) / 12; cham(f); op = 104 * ease_out_back(seg(t, .05, .95), .6); ballf(f, t, .05, .9, 2, op, 210); room(f, t, 1.25, .8, 1, .012, .35); GLOWD.data.energy = 14 * ease(seg(t, .1, .6)); q = ease(seg(t, .35, 1.83)); cam((.08, lerp(-3.05, -.95, q), lerp(1.10, 1.22, q)), (.10, 3.0, lerp(1.10, 1.02, q)), lerp(22, 17, q), 9, lerp(2.6, 3.4, q), .001, 0, f)
def tv(f):
    t = (f - 1) / 12; room(f, t, .7, 1.5, .8, .012, .4); c = Q(TV, (-.03, -.22, .80)); cam(c + Vector((1.15 - .22 * t, -.60, .10)), c, 27, 5, None, .001, -2, f)
def rug(f):
    t = (f - 1) / 12; room(f, t, 1, .6, .8, .012, .4); lit(KEY, (1.2, 2.9, .9), (-.05, 1.9, 0), 16, .25); cam((.25 - .3 * t, .78, .62), (-.02 - .12 * t, 1.95, .0), 24, 6, None, .001, 3, f)
def lamp(f):
    show(CH, False)
    t = (f - 1) / 12; room(f, t, 1.15 * (.25 if f in (3, 4) else 1), .3, .8, .012, .5); cam((.55, 1.95 + .15 * t, 1.25), (1.48, 3.25, 1.38), 31, 5, None, .001, 2, f)
def wide(f):
    show(CH, False)
    t = (f - 1) / 12; q = ease(seg(t, .8, 2.0)); room(f, t, 1.05, .8, 1, .012, .35); cam(Vector((-.55, .10, 1.50)).lerp(Vector((.55, .28, 1.24)), q), Vector((.10, 3.4, .88)).lerp(Vector((1.44, 1.62, .70)), q), lerp(16.5, 25, q), 8, None, .001, 0, f)
def window(f):
    show(CH, False)
    t = (f - 1) / 12; room(f, t, .55, .2, 1.8, .012, .5); cam((-.28 + .05 * t, 1.95 + .22 * t, 1.42), (-.28, 3.8, 1.50), 27, 6, None, .001, 0, f)
def outside(f):
    t = (f - 1) / 12; cham(f, .9); k = ease(seg(t, 1.55, 2.2)); BALL.bumps = [((-2.72, 2.35, 1.62), .125, .085 * k), ((-2.72, 1.60, 1.60), .125, .085 * k), ((-2.75, 1.98, 1.80), .17, .10 * k)]; ballf(f, t, .07, 1.0, 1.9); GLOWD.data.energy = 0; lit(KEY, (-5.2, -1.2, 2.8), (-2.6, 2, 1.5), 60, .5, (1, .60, .36)); lit(RIM, (-3.8, 5.8, 3.0), (-2.6, 2, 1.5), 90, .6, (.40, .60, 1)); q = ease(seg(t, 0, 1.7)); cam(Vector((-5.75, -2.9, 1.55)).lerp(Vector((-4.75, 1.45, 1.66)), q), Vector((-1.2, 1.5, 1.25)).lerp(Vector((-2.7, 1.98, 1.66)), q), lerp(19, 30, q), 9, None, .001, 0, f)
# ---------------- seven men
def line(f):
    t = (f - 1) / 12; cham(f); cl = ease(seg(t, 2.0, 2.28)); ballf(f, t, .06 + .10 * (t > 2.25), 1, 2.2, 108 * (1 - cl), 0); GLOWD.data.energy = 130 * (1 - cl)
    for i, e in enumerate(FIGS):
        tt = t - i * .20; y = -3.3 + tt * 4.7; y = max(-9, y); st = f * 2.05 + i * 1.7; inn = ease(seg(y, -1.75, -1.0)); e.location = (.30 * (1 - ease(seg(y, -4, -1.4))) * (1 if i % 2 else -1), y, .26 * inn + .035 * abs(sin(st))); e.rotation_euler = (rad(7 * inn), rad(5 * sin(st)), rad(4 * sin(st + 1))); s = FH[i] * lerp(1, .80, inn); e.scale = (s,) * 3; show(e, y < .35)
    q = ease(seg(t, 0, 2.2)); cam((.55 - .35 * q, -7.3 + .5 * q, 2.05), (0, -.6, 1.12), 22, 11, None, .010 * (t > 2.25) * math.exp(-(t - 2.25) * 5), 0, f)
POPS = [(.10, lambda: [LMP], 1), (.68, lambda: [RUG], 2), (1.28, lambda: [TV], 1), (1.86, lambda: [TBL], 1), (2.46, lambda: [TED], 1), (2.66, lambda: [BAL], 1), (2.86, lambda: [CUB], 1), (3.06, lambda: [CAR], 1)]
def pop(f):
    t = (f - 1) / 12; on = [ease_out_back(seg(t, a, a + .30), 2.4) for a, _, _ in POPS]; flick = 1 - .75 * max(pulse(t, a - .06, a, a + .03, a + .12) for a, _, _ in POPS); room(f, t, (.25 + .8 * on[0]) * flick, on[2], 1.4, .05, .8, 3.2); show(CH, False); LAMP.location.z = 1.5 * max(.2, on[0])
    for (a, g, _), k in zip(POPS, on):
        for e in g(): show(e, k > .01); e.scale = (max(.02, k),) * 2 + (max(.02, k * (1 + .25 * sin(pi * seg(t, a, a + .5)))),)
    B = [(0, (.55, .95, 1.35), (1.42, 3.3, .88), 21), (.60, (.35, .30, 1.15), (-.05, 1.95, .05), 22), (1.20, (-.05, .95, 1.10), (-1.42, 2.15, .72), 23), (1.78, (.30, .35, 1.25), (1.42, 1.55, .45), 23), (2.38, (-.25, 1.55, .85), (-1.22, 3.12, .16), 27)]; a_, p_, g_, l_ = [b for b in B if t >= b[0] - .01][-1]; u = t - a_; lit(KEY, (-.3, 1.9, 1.5), (-1.3, 3.1, .2), 12 * (t > 2.37), .3, (1, .58, .30)); cam(Vector(p_).lerp(Vector(g_), .10 * u), g_, l_, 8, None, .0012 + .004 * math.exp(-u * 9), (-3, 2, 3, -2, 2)[[b[0] for b in B].index(a_)], f)
def rat(f):
    t = (f - 1) / 12; j = mp(f); room(f, t, 1, .6, .7, .012, .5); show(CH, False); RAT.location = (.02, 1.62, .030); RAT.rotation_euler = (0, 0, rad(-16 + 10 * ease(seg(t, .8, .95)))); RBD.rotation_euler = (rad(-13 * pulse(t, .75, .95, 2, 3)), 0, 0); RBD.location = (0, 0, .002 * sin(f * 1.3)); RHD.rotation_euler = (rad(10 - 22 * ease(seg(t, .75, .95)) + 4 * sin(f * 2.2)), 0, rad(26 * sin(t * 4.2) * (1 - ease(seg(t, .7, .9))) + j(1))); TL.rotation_euler = (0, 0, rad(8 * sin(f * .5)))
    lit(KEY, (.6, .9, .7), (0, 1.6, .05), 5, .25); cam((-.06, 1.12 - .05 * t, .165), (.02, 1.60, .085), 31, 5, None, .0010, 0, f)
def monkey(f):
    t = (f - 1) / 12; j = mp(f); room(f, t, 1, .7, .7, .012, .5); show(CH, False); MON.location = (.0, 1.75, .025); MON.rotation_euler = (0, 0, rad(-4)); s = ease_out_back(seg(t, .78, 1.02), 1.6) * (1 - .0 * t); MB.scale = (1, 1, 1 + .012 * sin(f * .5) - .03 * pulse(t, .6, .75, .8, .95)); g = (-16, 2) if t < .30 else (15, 4) if t < .62 else (0, 0); bl = f in (9, 17)
    for s2, (e, e2) in MAR.items(): e.rotation_euler = (rad(-10 - 52 * s), rad(-s2 * 16 * s), rad(s2 * 24 * s)); e2.rotation_euler = (rad(-10 - 40 * s), rad(-s2 * 165 * s), 0); e.location.z = .345 + .035 * s
    MH.rotation_euler = (rad(-4 * s), rad(13 * s), rad(g[0] * .9)); [setattr(e, 'rotation_euler', (rad(-g[1]), 0, rad(g[0]))) for e, _ in MEY]; [setattr(l, 'hide_render', not bl) for _, l in MEY]; MMO.scale = (.020 * 0 + lerp(1.3, .8, s), .35, lerp(.30, .22, s)); lit(KEY, (.8, .6, 1.2), (0, 1.7, .3), 12, .35); cam((.02, .62, .54), (.0, 1.72, .33), 23, 6, None, .0008, 0, f)
def want(f):
    t = (f - 1) / 12; d_ = ease(seg(t, .6, 2.9)); hb = max(0, sin(t * 2 * pi / .78)) ** 3; room(f, t, lerp(.9, .22, d_), .5 * (1 - d_), lerp(.8, .25, d_), .05 + .16 * d_, 1, 1.6 + 2.2 * d_, .05 + .05 * d_); show(CH, False); lit(KEY, (0, 1.2, 2.45), (0, 2.4, 1), 75 * d_ * (.55 + .6 * hb), 1.2, (1, .06, .025)); q = ease(seg(t, 0, 3.2)); cam((.15, .15 + 1.0 * q, 1.50 - .1 * q), (.05, 3.5, 1.08), lerp(15, 18.5, q), 9, None, .0015 + .004 * hb * d_, 3 * sin(t * 1.3) * d_, f)
def karim(f):
    t = (f - 1) / 12; HA.vis(False); [show(FARM_K, True)]; cham(f); op = 8 + 92 * ease(seg(t, .55, 1.5)); ballf(f, t, .05, .9, 2, op, 20 * ease(seg(t, 0, .3))); GLOWD.data.energy = 120 * ease(seg(t, .55, 1.2)); lit(KEY, (-1.3, -2.4, 2.1), (.1, -1.1, 1.1), 26, .5, (1, .62, .36))
    bpy.context.view_layer.update(); wm = WH.matrix_world; a = rad(-52); g = wm @ Vector((.30 * sin(a), 0, .30 * cos(a))); tang = (wm.to_3x3() @ Vector((cos(a), 0, -sin(a)))).normalized(); out = (wm.to_3x3() @ Vector((0, -1, 0))).normalized(); rd_ = (wm.to_3x3() @ Vector((sin(a), 0, cos(a)))).normalized(); fy = rd_ * -1 if 0 else tang.cross(out); fy = fy if fy.dot(Vector((-1, 0, .2))) > 0 else -fy; M = orient(fy, out); s = 1.5; place(KH, g - M @ (Vector((0, .066, -.0135 - .024)) * s), fy, out, s); w0 = KH.location; v_ = Vector((.95, -2.1, .55)) - w0; KA.location = w0 - Vector(fy).normalized() * .03 * s; KA.rotation_euler = v_.to_track_quat('Z', 'Y').to_euler(); KA.scale = (1, 1, v_.length)
    cam(g + Vector((-.35, -1.05, .28)), g + Vector((.06, 0, -.03)), 30, 5, None, .0012, 0, f)
def chair2(f):
    t = (f - 1) / 12; off = .55 < t < .92 or 1.02 < t < 1.08; there = t > .7; room(f, t, 0 if off else .95, .9 if not off else .5, 1.1, .02, .7); show(CH, there); k = pulse(t, .9, 1.0, 1.05, 1.3); CH.scale = (1, 1, 1 + .05 * k); q = ease(seg(t, 1.0, 2.4)); SKL.rotation_euler = (rad(-3 - 5 * ease(seg(t, 1.6, 2.1))), 0, rad(18 * (1 - ease(seg(t, 1.55, 2.0))))); lit(KEY, (.0, .9, 2.0), (.8, 2.7, .8), 14 * (not off), .5, (1, .58, .30)); cam((.20 + .18 * q, .55 + .65 * q, 1.25), (.72, 2.72, .80), lerp(19, 23, q), 8, None, .001, 0, f)
# ---------------- two men, one rule
def clasp(f, c, fwd, side, tight=0, poseH='clasp', poseS='clasp'):
    "c: point between the palms. fwd: direction they face. Hamza's left hand, Said's right laid across it"
    R_ = Matrix.Rotation(0 if fwd[1] > 0 else pi, 3, 'Z'); c = Vector(c); fh = Vector((-.62, .30, -.72)).normalized(); sd = Vector((-.45, .70, .55)); sd = (sd - fh * sd.dot(fh)).normalized(); fc = (fh * .45 + sd.cross(fh) * .95).normalized(); fc = fc if fc.x > -.2 else -fc
    fh, sd, fc = R_ @ fh, R_ @ sd, R_ @ fc; HA.arm('L', c - fh * .078 * 1.18 - sd * (.018 * 1.18), fh, -sd, 'clasp', R_ @ Vector((.5, -.8, -.6)), f * .1); SA.arm('R', c - fc * .088 * 1.18 + sd * (.019 * 1.18), fc, sd, poseS, R_ @ Vector((-.5, -.8, -.6)), f * .1)
def pair(f, t, y=-2.35, rz=180, dx=.36):
    HA.body((-dx, y, 0), rz, 1, 0, 0, .004 * sin(f * .24)); SA.body((dx, y, 0), rz, 1, 0, 0, .004 * sin(f * .24 + 1))
def rule(f):
    t = (f - 1) / 12; cham(f, 1.1); ballf(f, t, .05, .8, 1.8); GLOWD.data.energy = 0; pair(f, t); HA.RD.hide_render = False; n = ease(seg(t, .25, .55)); nod = pulse(t, .75, .9, .95, 1.15); HA.head(2 + 6 * nod, 0, 30 * n); SA.head(3 + 7 * pulse(t, .95, 1.08, 1.12, 1.3), 0, -24 * ease(seg(t, .45, .75))); HA.eyes(1.04 if f != 5 else .05, (-16 * n, 0), .004, -6); HA.mouth(.9, .10 + .5 * 0); SA.eyes(1.02 if f != 12 else .05, (lerp(8, 18, n), 2), .010, 9); SA.mouth(.82, .10); HA.rest('R', 0, f); SA.rest('L', 0, f); clasp(f, (0, -2.62, 1.00), (0, -1, 0), (1, 0, 0)); glow(LED, 0)
    lit(KEY, (-1.5, -4.4, 2.5), (0, -2.3, 1.4), 65, .7, (1, .72, .48)); lit(RIM, (2.6, -.9, 2.9), (0, -2.3, 1.5), 90, .7, (.45, .64, 1)); cam((.02, -4.75 + .2 * t, 1.42), (0, -2.35, 1.30), 25, 5, None, .0007, 0, f)
def hands(f):
    t = (f - 1) / 12; cham(f, .8); ballf(f, t, .05, .8, 1.8); pair(f, t); HA.head(2, 0, 10); SA.head(3, 0, -10); HA.rest('R', 0, f); SA.rest('L', 0, f); sq = ease_out_back(seg(t, .35, .60), 1.4); clasp(f, (0, -2.62, 1.00 + .004 * sq), (0, -1, 0), (1, 0, 0), sq, 'squeeze' if t > .42 else 'clasp', 'squeeze' if t > .42 else 'clasp'); glow(LED, 0); lit(KEY, (-.9, -3.7, 1.8), (0, -2.6, 1.0), 22, .4, (1, .70, .46)); lit(RIM, (1.3, -2.1, 1.5), (0, -2.4, .9), 24, .4, (.45, .64, 1)); cam((-.10 + .05 * t, -3.36 + .06 * t, 1.18), (0, -2.62, .985), 33, 5, None, .0009 + .003 * pulse(t, .35, .42, .5, .7), 0, f)
def face_light(k=1.0, warm=(1, .60, .32)): lit(KEY, KP, KT, 20 * k, .5, warm)
def lie(f):
    t = (f - 1) / 12; j = mp(f); cham(f, .8); ballf(f, t, .05, .9, 2); HA.body((0, -2.35, 0), 180, 2, 0, 0, .004 * sin(f * .24)); HA.head(3, 0, 0); HA.rest('R', 0, f); HA.rest('L', 0, f); w_ = ease(seg(t, 1.15, 1.45)); o = .05 if f in (12, 13) else 1.0 + .12 * w_; g = (-9, 1) if t < .45 else (9, 2) if t < .9 else (0, 1); HA.eyes((o, o), g, .004 + .008 * w_, -6 + 12 * w_, lerp(1, 1.5, w_)); HA.mouth(.88, .1); glow(LED, 0); lit(KEY, (-.9, -4.0, 2.2), (0, -2.5, 1.65), 26, .5, (1, .66, .40)); lit(RIM, (1.5, -1.4, 2.3), (0, -2.3, 1.6), 45, .5, (.42, .62, 1)); q = ease(seg(t, 0, 2.4)); cam((.10 * (1 - q), lerp(-3.55, -3.14, q), 1.66), (0, -2.40, lerp(1.62, 1.655, q)), lerp(34, 42, q), 3.5, None, .0006, 2 * q, f)
def enter(f):
    t = (f - 1) / 12; cham(f, .8); ballf(f, t, .05, .9, 2, 106, 0); GLOWD.data.energy = 170; st = f * 1.05; y = lerp(-3.6, -1.72, ease(seg(t, .1, 2.6))); m_ = min(1, 3 * (1 - abs(2 * seg(t, .1, 2.6) - 1))); HA.body((.34, y, .03 * abs(sin(st)) * m_), 0, 3, 2.5 * sin(st) * m_, 3 * sin(st) * m_); SA.body((-.34, y - .03, .03 * abs(sin(st + .6)) * m_), 0, 3, 2.5 * sin(st + .6) * m_, 3 * sin(st + .6) * m_); HA.head(2, 0, 2); SA.head(4, 0, -14 * ease(seg(t, 1.2, 1.6))); HA.rest('R', .07 * sin(st) * m_, f); SA.rest('L', -.07 * sin(st) * m_, f); clasp(f, (0, y + .22, .98), (0, 1, 0), (-1, 0, 0)); glow(LED, 2); lit(RIM, (2.6, -4.6, 3.2), (0, y, 1.3), 110, .7, (.42, .62, 1)); cam((.10, -6.2 + .5 * ease(seg(t, 0, 2.7)), 1.45), (0, -1.0, 1.16), 23, 9, None, .0010, 0, f)
# ---------------- inside. Hamza stands at (-.15,1.7) and the men face the back wall unless said otherwise
def inside(f, t, pos=(.15, 1.75, 0), rz=0, lean=2, hd=(2, 0, 0)):
    HA.body(pos, rz, lean, 0, 0, .004 * sin(f * .24)); HA.head(*hd)
def sweat(f, t, rate=.02):
    for i, (o, p0) in enumerate(SWT): z = ((t * rate * (1 + .3 * i) + i * .013) % .075); o.parent = HA.HEAD; o.location = Vector(p0) + Vector((0, .0, -z)) + Vector((0, -.20 * z if i < 2 else .02 * z, 0)); show(o, True)
def hot(f):
    t = (f - 1) / 12; room(f, t, 1.2, .6, .9, .03, .6); inside(f, t, hd=(1 + 3 * sin(t * 1.4), 0, lerp(-16, 20, ease(seg(t, .2, 1.3))))); HA.eyes(1.08 if f != 9 else .05, (lerp(-12, 14, ease(seg(t, .1, 1.0))), 5), .008, 7); HA.mouth(.86, .22); HA.rest('R', 0, f); HA.arm('L', (-.42, 1.86, .95), (-.55, .1, -.8), (.4, .9, 0), 'rest', (-.3, -1, -.3)); sweat(f, t); glow(LED, 0); lit(KEY, (1.1, 3.0, 2.1), (.15, 1.8, 1.6), 30, .5, (1, .56, .28)); lit(RIM, (-1.2, .8, 2.2), (.15, 1.7, 1.6), 22, .5, (.45, .62, 1)); cam((.02, 2.86 - .1 * t, 1.60), (.15, 1.85, 1.585), 31, 4, None, .0007, 0, f)
def walls(f):
    t = (f - 1) / 12; room(f, t, 1.1, 1, .8, .17, 1.0, 4.0, .055); lit(KEY, (-1.45, .6, 2.3), (-1.9, 1.2, 1.2), 26, .25, (1, .55, .28)); cam((-.55, .30 + .1 * t, 1.55), (-1.95, 1.55, 1.30), 22, 8, None, .001, 3 * sin(t * 2), f)
def rug2(f):
    t = (f - 1) / 12; j = mp(f); room(f, t, 1.05, .5, .7, .02, .7); up = ease(seg(t, 1.55, 2.25)) ; dn = ease(seg(t, .05, .45)); sl = ease(seg(t, .5, 1.3)); pin = t > 1.42; B = Vector((.18, 1.50, .045)); HA.body((.30, .78, -.62), 0, 24, 0, 0); HA.head(20, 0, 0)
    tip = B + Vector((-.10 * sl + .05, .05 * sl, .30 * (1 - dn))) + Vector((0, -.04, .20)) * up; fy = Vector((-.25, 1, lerp(-.30, -.55, up))).normalized(); bz = Vector((.05, .35, 1)); M = orient(fy, bz); HA.arm('R', tip - M @ (Vector((-.01, .145, -.045 if pin else -.02)) * 1.18), fy, bz, 'pinch' if pin else 'touch', (1, -.2, .2), f * .1); HA.rest('L', 0, f)
    bpy.context.view_layer.update(); vs = [o.matrix_world @ v.co for o in [HA.HN['Rpinch']] + list(HA.HN['Rpinch'].children_recursive) if o.type == 'MESH' for v in o.data.vertices] if pin else []; z0 = min((v.z for v in vs), default=0); vs = [v for v in vs if v.z < z0 + .012]; tip = sum(vs, Vector()) / len(vs) + Vector((0, 0, .004)) if vs else tip; hairlock(tip, up, pin); lit(KEY, (-.7, 2.4, 1.0), (.1, 1.5, 0), 11, .25, (1, .58, .30)); lit(RIM, (1.3, 2.3, .9), (.1, 1.5, .1), 12, .25, (1, .52, .26)); q = ease(seg(t, 1.3, 2.6)); cam(Vector((-.48, 1.02, .60)).lerp(Vector((-.36, 1.12, .40)), q), Vector((.12, 1.53, .07)).lerp(Vector((.19, 1.50, .20)), q), lerp(27, 30, q), 6, None, .0009, 0, f)
def toys(f):
    t = (f - 1) / 12; room(f, t, .75, .5, 1.0, .03, .8); r = 1.0 * ease(seg(t, 2.0, 3.3)); BAL.location = (.33 + .18 * r, -.16 - .55 * r, .105); BAL.rotation_euler = (rad(300 * r), rad(25), 0); k = ease(seg(t, 2.25, 2.55)); TEY.rotation_euler = (rad(lerp(10, 8, k)), 0, rad(lerp(-62, 24, k))); TED.rotation_euler = (0, 0, rad(18)); lit(KEY, (-.3, 1.9, 1.5), (-1.3, 3.1, .2), 19, .3, (1, .58, .30)); q = ease(seg(t, 0, 2.4)); cam(Vector((-.30, 1.75, .78)).lerp(Vector((-.94, 2.42, .42)), q), Vector((-1.28, 3.12, .15)).lerp(Vector((-1.32, 3.20, .235)), q), lerp(25, 30, q), 6, None, .0008, 0, f)
def kid(f):
    t = (f - 1) / 12; j = mp(f); k = ease(seg(t, .75, 1.3)); room(f, t, .8, .4, .9, .04, .8); inside(f, t, hd=(6 - 4 * k, 2 * k, lerp(24, 2, k))); HA.eyes(.05 if f in (8, 20) else (lerp(.8, 1.16, k),) * 2, (lerp(-10, 2, k), lerp(-9, 1, k)), .004 + .014 * k, 4 + 13 * k, lerp(1.05, .78, k)); HA.mouth(.84, .12 + .38 * ease(seg(t, 1.5, 2.0))); HA.rest('R', 0, f); HA.arm('L', (-.42, 1.86, .95), (-.55, .1, -.8), (.4, .9, 0), 'rest', (-.3, -1, -.3)); sweat(f, t); lit(KEY, (1.0, 2.9, 2.0), (.15, 1.8, 1.6), 22, .5, (1, .56, .28)); lit(RIM, (-1.2, .9, 2.2), (.15, 1.7, 1.6), 24, .5, (.45, .62, 1)); q = ease(seg(t, 0, 2.7)); cam((.30 - .18 * q, 2.75 - .20 * q, 1.60), (.15, 1.85, 1.60), lerp(31, 36, q), 4, None, .0007, 0, f)
def chair3(f):
    t = (f - 1) / 12; j = mp(f); room(f, t, 1.05, .4, .7, .02, .7); sl = ease(seg(t, .15, 1.45)); rc = ease_out_back(seg(t, 1.98, 2.2), 1.2); HA.body((-.28, 2.02, -.22), -52, 12, 0, 0); HA.head(14, 0, -10); HA.rest('L', 0, f); a, b = Q(CH, (-.385, .16, .835)), Q(SKR, (.0, .058, .018)); p = a.lerp(b, sl) + Vector((-.05, -.10, .15)) * rc; fy = Vector((.88, .10, -.22 + .5 * rc)); bz = Vector((-.05, .25, 1)); M = orient(fy, bz); HA.arm('R', p - M @ (Vector((-.005, .100, -.024)) * 1.18), fy, bz, 'touch' if rc < .3 else 'fear', (.7, -.8, .2), f * .1); lit(KEY, (-.3, 1.4, 1.9), (.5, 2.5, .8), 14, .3, (1, .58, .30)); lit(RIM, (1.6, 2.0, 1.6), (.5, 2.5, .8), 14, .3, (1, .50, .24)); h = Q(CH, (-.39, -.05, .80)); cam(h + Vector((.02, -.74, .52)) + Vector((0, .06 * t, 0)), h + Vector((-.06, .0, .02)), 29, 5, None, .0009 + .004 * (rc > 0) * (rc < .9), 0, f)
def ring(f):
    t = (f - 1) / 12; room(f, t, 1.0, .3, .7, .02, .7); HA.vis(False); c = Q(RINGE, (0, .0, 0)); q = ease(seg(t, 0, 2.1)); lit(KEY, (.15 + .5 * sin(t * 1.2), 1.7, 1.25), tuple(c), 4.5, .12, (1, .66, .40)); lit(RIM, (1.0, 1.9, .9), tuple(c), 6, .2, (.5, .68, 1)); cam(c + Vector((-.19 + .05 * q, -.27 + .07 * q, .15 - .02 * q)), c + Vector((.012, 0, -.006)), 35, 7, None, .0007, 0, f)
def whisper(f):
    t = (f - 1) / 12; j = mp(f); a = amp(f); room(f, t, .7, .4, .9, .05, .9); tn = ease(seg(t, 0, .35)) * (1 - .0); inside(f, t, hd=(7 + j(.3), -5, lerp(-4, 20, tn))); w_ = ease(seg(t, 2.1, 2.5)); HA.eyes(.05 if f in (6, 27) else lerp(1.02, 1.16, w_), (lerp(0, -20, tn) * (1 - .15 * w_), -2), .012, 15, .85); HA.mouth(.80, .10 + .75 * min(1, a * 1.4)); HA.rest('R', 0, f); HA.arm('L', (-.42, 1.86, .95), (-.55, .1, -.8), (.4, .9, 0), 'rest', (-.3, -1, -.3)); sweat(f, t, .025); glow(LED, 0); lit(KEY, (.9, 2.8, 1.5), (.15, 1.8, 1.6), 15, .45, (1, .50, .24)); lit(RIM, (-1.2, 1.0, 2.1), (.15, 1.7, 1.6), 26, .5, (.42, .60, 1)); q = ease(seg(t, 0, 3.2)); cam((.30 - .05 * q, 2.72 - .22 * q, 1.57), (.14, 1.87, 1.585), lerp(35, 38, q), 3.5, None, .0007, 0, f)
def call1(f):
    t = (f - 1) / 12; a = amp(f); room(f, t, .7, .3, .8, .05, .9); inside(f, t, hd=(4, 0, 14)); HA.rest('R', 0, f); HA.arm('L', (-.42, 1.86, .95), (-.55, .1, -.8), (.4, .9, 0), 'rest', (-.3, -1, -.3)); on = t > .03; glow(LED, (10 + 32 * a) * on); HA.mouth(.86, .10); HA.eyes(1.1, (-6, -16), .012, 12, .85); j = mp(f); HA.RD.location = RDL + Vector((j(.0016), 0, j(.0016))) * a; p = Q(HA.RD, (.0, .02, .02)); lit(KEY, (.9, 2.7, 1.7), tuple(p), 9, .3, (1, .54, .28)); lit(RIM, (-.9, 2.3, 1.5), tuple(p), 9, .3, (.45, .62, 1)); q = ease(seg(t, 0, 2)); cam(p + Vector((-.06, .52 - .08 * q, .07)), p + Vector((-.01, 0, .03)), 32, 4, None, .0009 + .0012 * a, -2, f)
def beside(f):
    t = (f - 1) / 12; a = amp(f); room(f, t, .7, .4, .9, .05, .9); s = ease(seg(t, .05, .35)); cf = ease(seg(t, 1.9, 2.3)); inside(f, t, hd=(3, 4 * s, lerp(14, 24, s) - 12 * cf)); HA.eyes(.05 if f == 21 else .98, (lerp(-4, -20, s) + 14 * cf, 0 - 9 * cf), .006 + .006 * cf, lerp(2, -4, s) + 9 * cf); HA.mouth(.88, .10 + 1.1 * a); HA.rest('R', 0, f); HA.arm('L', (-.42, 1.86, .95 + .05 * pulse(t, .9, 1.05, 1.2, 1.5)), (-.55, .1, -.8), (.4, .9, 0), 'rest', (-.3, -1, -.3)); sweat(f, t, .025); glow(LED, 0); lit(KEY, (.9, 2.8, 1.6), (.15, 1.8, 1.6), 17, .45, (1, .52, .26)); lit(RIM, (-1.2, 1.0, 2.1), (.15, 1.7, 1.6), 26, .5, (.42, .60, 1)); cam((-.02, 2.86, 1.56), (.10, 1.85, 1.52), 29, 4, None, .0007, 0, f)
def freeze(f, t, k, z): 
    a = amp(f); room(f, t, lerp(.65, .35, k), .3, 1.0, .07, 1, 2.2); inside(f, t, hd=(2, 0, 8 - 6 * k)); HA.rest('R', 0, f); HA.arm('L', (-.42, 1.86, .95), (-.55, .1, -.8), (.4, .9, 0), 'rest', (-.3, -1, -.3)); sweat(f, t, .03); glow(LED, (10 + 32 * a)); lit(RIM, (-1.1, 1.1, 2.1), (.15, 1.7, 1.6), 28, .5, (.42, .60, 1)); lit(FILL, (.02, 2.35, 1.10), (.12, 1.9, 1.6), .8 + 2.2 * a, .10, (1, .06, .02)); lit(KEY, (.9, 2.8, 1.5), (.15, 1.8, 1.6), lerp(15, 7, k), .45, (1, .50, .24))
def call2(f):
    t = (f - 1) / 12; k = ease(seg(t, 1.0, 1.9)); freeze(f, t, .4 * k, 0); HA.eyes((lerp(.92, 1.18, k),) * 2, (-3, lerp(-10, 1, k)), .004 + .016 * k, 3 + 14 * k, lerp(1, .62, k)); HA.mouth(.84, .10 + .30 * ease(seg(t, 1.5, 2.0))); q = ease(seg(t, .6, 2.2)); cam((.08, 2.80 - .18 * q, 1.58), (.14, 1.87, 1.585), lerp(32, 38, q), 3.5, None, .0007, 0, f)
def call3(f):
    t = (f - 1) / 12; k = ease(seg(t, 0, 2.2)); freeze(f, t, .4 + .6 * k, 0); l_ = ease(seg(t, 2.02, 2.3)); HA.eyes(1.18, (lerp(-1, -25, l_), lerp(1, -12, l_)), .021, 18, lerp(.60, .42, k)); HA.mouth(.80, .40 + .10 * sin(f * 1.9) * .3); cam((.10, 2.62 - .22 * k, 1.60), (.145, 1.88, 1.625), lerp(38, 46, k), 3.5, None, .0007 + .0008 * k, 3 * k, f)
LH = Vector((-.43, 1.92, .93))
def grabbed(f, t, pose, c, tug=0):
    show(TV, False); TVL.data.energy = 0; WL.bumps = [((-1.9, 2.25, 1.45), .24, .18)]; WL.breathe(t, .07, .03, 2.2)
    fh = Vector((-.50, .30, -.80)).normalized(); sd = Vector((-.55, .62, .55)); sd = (sd - fh * sd.dot(fh)).normalized(); HA.arm('L', c - fh * .078 * 1.18 - sd * (.018 * 1.18), fh, -sd, 'clasp' if pose == 'clasp' else 'fear', (.1, -1, -.5), f * .1); fc = (fh * .45 + sd.cross(fh) * .95).normalized(); fc = fc if fc.x > -.2 else -fc; claw(pose, c - fc * .088 * 1.25 + sd * (.019 * 1.25), fc, sd, (-1.93, 2.25, 1.45), 1.25, -.16 + .05 * sin(t * 2), f)
def down(f):
    t = (f - 1) / 12; room(f, t, .60, .25, 1.0, .07, 1, 2.2); inside(f, t, hd=(8, 0, 24)); HA.eyes(1.18, (-22, -14), .020, 18, .5); HA.mouth(.80, .4); HA.rest('R', 0, f); glow(LED, 6); grabbed(f, t, 'clasp', LH); q = ease(seg(t, .25, 2.5)); z = ease(seg(t, 2.3, 3.4)); lit(KEY, (-.1, 3.0, 1.6), (-.45, 1.95, 1.0), 21, .35, (1, .54, .28)); lit(RIM, (-1.3, 1.1, 1.7), (-.45, 1.95, 1.0), 16, .35, (.42, .60, 1)); cam(Vector((-.25, 2.85, 1.50)).lerp(Vector((-.18, 2.76, 1.14)), q), Vector((-.02, 1.85, 1.50)).lerp(Vector((-.46, 1.93, .92)), q), lerp(33, 36, q) + 2 * z, 5, None, .0008, 0, f)
def squeeze(f):
    show(CH, False)
    t = (f - 1) / 12; sq = t > .18; j = mp(f); ja = .003 if sq else 0; room(f, t, .55, .2, 1.0, .09, 1, 2.6); tug = ease_out_back(seg(t, 1.85, 2.1), 1.5); HA.body((.15 - .10 * tug, 1.75 + .05 * tug, 0), 0, 2, -5 * tug, 0); HA.head(6, 0, 30); HA.eyes(1.18, (-22, -8), .020, 18, .45); HA.mouth(.95, .4 + 1.0 * tug); HA.rest('R', 0, f); glow(LED, 0); grabbed(f, t, 'squeeze' if sq else 'clasp', LH + Vector((j(ja), j(ja), j(ja))) + Vector((-.13, .09, .03)) * tug); q = ease(seg(t, .55, 2.0)); lit(KEY, (-.1, 3.0, 1.6), (-.8, 2.2, 1.0), 24, .35, (1, .50, .25)); lit(RIM, (-1.0, 1.0, 1.9), (-1.0, 2.2, 1.0), 20, .35, (.42, .60, 1)); cam(Vector((-.20, 2.70, 1.16)).lerp(Vector((1.0, 2.95, 1.62)), q), Vector((-.47, 1.94, .90)).lerp(Vector((-.72, 1.92, 1.22)), q), lerp(38, 15.5, q), 6, None, .0010 + .006 * pulse(t, .15, .2, .3, .5) + .007 * pulse(t, 1.85, 1.95, 2.1, 2.5), 0, f)
# ---------------- no way out
def run(f):
    t = (f - 1) / 12; room(f, t, .55, .2, 1.1, .10, 1, 3.2); st = f * 1.9; y = lerp(3.0, 1.35, seg(t, 0, 1.25)); HA.body((.10, y, .05 * abs(sin(st))), 180, 13, 5 * sin(st), 8 * sin(st)); HA.head(-9, 0, 5 * sin(st)); HA.eyes(1.16, (4, 2), .016, 15, .7); HA.mouth(1.0, .95 + .2 * sin(f)); HA.rest('R', .20 * sin(st), f); HA.rest('L', -.20 * sin(st), f); lit(KEY, (-.9, .5, 2.2), (.1, y, 1.5), 24, .5, (1, .54, .28)); lit(RIM, (.9, 3.5, 2.2), (.1, y, 1.5), 34, .5, (.42, .62, 1)); cam((-.08, .16, 1.42), (.08, 2.6, 1.34), 20, 7, max(.5, y - .2), .006, 3 * sin(f * 1.1), f)
def nodoor(f):
    t = (f - 1) / 12; j = mp(f); room(f, t, .7, .2, .8, .09, 1, 3); HA.body((.02, .66, 0), 180, 6, 0, 0); HA.head(-2 + j(.6), 0, 26 * sin(t * 5)); k = .10 * sin(t * 9); HA.arm('R', (-.24 + .0 * k, .17, 1.45 + k), (-.12, .05, 1), (0, 1, .05), 'press', (-.6, .6, -.6), f * .1); HA.arm('L', (.28, .17, 1.40 - k), (.12, .05, 1), (0, 1, .05), 'press', (.6, .6, -.6), f * .1); HA.eyes(1, (0, 0)); lit(KEY, (-1.2, 1.9, 2.3), (0, .1, 1.3), 30, .5, (1, .55, .28)); lit(RIM, (1.4, 1.2, 2.2), (0, .6, 1.4), 18, .5, (.42, .62, 1)); cam((.10 - .1 * t, 2.35, 1.66), (.02, .2, 1.34), 22, 8, None, .004, 0, f)
def saidwin(f, t, y=4.75, x=-.28):
    SA.body((x, y, 0), 180, 1, 0, 0, .004 * sin(f * .22)); SA.rest('R', 0, f); SA.rest('L', 0, f)
def winlight(k=1.0): lit(RIM, (-1.3, 3.95, 2.9), (-.28, 4.7, 1.5), 34 * k, .6, (.62, .80, 1)); lit(FILL, (1.5, 5.9, 2.6), (-.28, 4.7, 1.5), 26 * k, .8, (.35, .55, 1))
def win1(f):
    t = (f - 1) / 12; room(f, t, .45, .1, .6, .06, 1, 2.4); saidwin(f, t); SA.head(3, 0, lerp(-20, 16, ease(seg(t, 1.4, 2.4)))); SA.eyes(1.0 if f % 19 else .05, (lerp(10, -8, ease(seg(t, 1.2, 2.2))), 0), .008, 8); SA.mouth(.84, .12); k = ease(seg(t, .15, 1.05)); HA.body((lerp(.30, .14, k), lerp(1.9, 2.85, k), .03 * abs(sin(f * 1.5)) * (k < 1)), 0, 4, 0, 0); HA.head(0, 0, 6); up = ease(seg(t, 1.05, 1.45)); HA.rest('R', 0, f); HA.arm('L', Vector((-.20, 3.0, .95)).lerp(Vector((.02, 3.66, 1.42)), up), Vector((0, .4, -.9)).lerp(Vector((-.05, .15, 1)), up), Vector((-.8, -.3, 0)).lerp(Vector((0, -1, .1)), up), 'rest' if up < .5 else 'press', (-.6, -.6, -.6), f * .1); winlight(1.3); lit(KEY, (1.3, 2.2, 2.1), (-.1, 2.8, 1.5), 12, .5, (1, .55, .28)); q = ease(seg(t, .3, 2.8)); cam(Vector((-.62, .75, 1.60)).lerp(Vector((-.62, 1.60, 1.62)), q), (-.20, 3.8, 1.50), lerp(21, 29, q), 7, lerp(3.0, 2.9, q), .0014, 0, f)
def bang(f):
    t = (f - 1) / 12; j = mp(f); room(f, t, 1.0, .3, .25, .09, 1, 3); HA.body((-.28, 3.30, 0), 0, 5, 0, 0, .010 * sin(f * 1.9)); hb = [max(0, sin(t * 2 * pi * 1.9 + p)) for p in (0, pi)]; HA.head(-4 + 5 * sin(f * 1.7), j(2), j(4)); HA.eyes(lerp(1.18, 1.0, .5 + .5 * sin(f * 1.1)), (0, 2), .012, 17, .6); HA.mouth(1.02, 1.15 + .45 * sin(f * 1.3)); sweat(f, t, .03); glow(LED, 0)
    for tag, s, b in (('R', 1, hb[0]), ('L', -1, hb[1])): HA.arm(tag, (-.28 + s * .245, 3.79 - .030 - .12 * (1 - b), 1.50 + .05 * (1 - b)), (-s * .10, .06 + .25 * (1 - b), 1), (0, -1, .1), 'press', (s * .8, -.4, -.7), f * .1)
    lit(KEY, (.5, 4.9, 2.2), (-.28, 3.4, 1.5), 30, .5, (1, .80, .62)); lit(FILL, (-1.0, 2.6, 2.2), (-.28, 3.3, 1.5), 26, .6, (1, .50, .24)); cam((-.24, 4.98, 1.54), (-.28, 3.5, 1.505), 27, 7, 1.55, .0008 + .006 * max(hb) ** 6, 0, f)
def blank(f):
    t = (f - 1) / 12; room(f, t, .3, 0, .5, .05, 1, 2.4); saidwin(f, t, 4.72); k = ease(seg(t, .15, .55)); SA.head(2, 3 * ease(seg(t, 1.3, 1.8)), lerp(-18, 0, k)); SA.eyes(.05 if f in (13, 21) else .96, (lerp(14, 0, k), 0), .004, 5); SA.mouth(.84, .10); winlight(1.5); q = ease(seg(t, .2, 2.3)); cam((-.28, 2.85 + .35 * q, 1.53), (-.28, 4.7, 1.545), lerp(30, 36, q), 7, lerp(1.9, 1.5, q), .0008, 0, f)
def bare(f):
    t = (f - 1) / 12; cham(f, .9, .4); k = max(0, sin(t * 2 * pi * 1.9)) * (t < 1.1); BALL.bumps = [((-2.72, 2.25, 1.62), .10, .050 * k), ((-2.72, 1.75, 1.62), .10, .050 * max(0, -sin(t * 2 * pi * 1.9)) * (t < 1.1))]; ballf(f, t, .05, 1, 1.8); GLOWD.data.energy = 0; SA.body((-3.95, 2.0, 0), -90, 1, 0, 0, .004 * sin(f * .22)); SA.head(2, 4 * ease(seg(t, .4, .9)), 0); SA.eyes(1, (0, 0)); SA.rest('R', 0, f); SA.rest('L', 0, f); lit(KEY, (-4.6, -.8, 2.9), (-2.8, 2, 1.5), 75, .5, (1, .64, .40)); lit(RIM, (-4.2, 4.9, 2.9), (-3.3, 2, 1.5), 130, .6, (.42, .62, 1)); q = ease(seg(t, 0, 1.7)); cam((-5.62 - .22 * q, 1.30 - .1 * q, 1.86), (-2.9, 2.06, 1.48), 23, 8, None, .0008, 0, f)
# ---------------- morning
def morning(f):
    t = (f - 1) / 12; J = mp(f); cham(f, 1.3, 0); op = 100 * ease_out_back(seg(t, .05, .75), .5); ballf(f, t, .04, .7, 1.4, op); room(f, t, 0, 0, .7, .015, .5, 1.3); GLOWD.data.energy = 0; k = ease(seg(t, .6, 1.25)); SA.body((.02, lerp(-2.0, -1.16, k), .02), 0, 9 * k, 0, 0, .004 * sin(f * .22)); l_ = ease(seg(t, 1.65, 2.0)); r_ = ease(seg(t, 2.35, 2.7)); SA.head(2 + 4 * l_, 0, -24 * l_ + 46 * r_); SA.eyes(.05 if f == 22 else 1.06, (16 * l_ - 32 * r_, -3 * l_), .012, 12, .9); SA.mouth(.82, .10 + .9 * amp(f) * (t > 0) * 0 + .12 * r_)
    SA.rest('R', 0, f); SA.rest('L', 0, f); lit(KEY, (1.6, -3.6, 3.0), (0, 0, 1), 150, .8, (.78, .88, 1)); lit(RIM, (.5, 1.2, 2.0), (0, -1, 1.5), 48, .7, (.85, .90, 1)); cam((-.30, 2.55 - .25 * ease(seg(t, .3, 3.3)), 1.25), (.04, -1.0, 1.26), 22, 6, 3.4, .0008, 0, f)
def mlight(k=1): lit(KEY, (-.4, .0, 2.1), (1.4, 1.55, .8), 54 * k, .6, (.74, .86, 1))
def radio_face(a, on):
    glow(DIAL, 1.7 * on); DIAL_L.location = Q(RADIOB, (.09, -.16, .15)); DIAL_L.data.energy = .55 * on; NDL.rotation_euler = (0, rad(lerp(-60, 35, on) + 10 * a), 0)
    for s, row in zip((1, -1), TTH):
        for i, o in enumerate(row): o.location.z = s * (.036 - .0011 * (i - 3.5) ** 2) - s * .019 * (1 - min(1, 1.5 * a))
def table(f):
    t = (f - 1) / 12; room(f, t, 0, 0, .6, .012, .5, 1.3); show(RADIOB, True); radio_face(0, 0); mlight(); c = Q(RADIOB, (-.01, -.05, .16)); q = ease(seg(t, .25, 3.3)); cam(Vector((.05, .05, 1.52)).lerp(c + Vector((-.45, -.57, .20)), q), Vector((1.30, 1.75, .78)).lerp(c, q), lerp(21, 32, q), 7, None, .0011, 0, f)
def dial(f):
    t = (f - 1) / 12; J = mp(f); a = amp(f); on = (ease(seg(t, .35, .8))) * (1 - .6 * (f in (7, 9))); room(f, t, 0, 0, lerp(.5, .28, on), .012 + .05 * on, .6 + .4 * on, 1.4 + on); show(RADIOB, True); radio_face(a, on); mlight(lerp(.9, .30, on)); v = Vector((J(.0016), 0, J(.0016))) * a * on; RADIOB.location = Vector((1.42, 1.55, .642)) + v; c = Q(RADIOB, (.0, -.08, .135)); q = ease(seg(t, .6, 4.7)); cam(c + Vector((-.50 + .10 * q, -.64 + .13 * q, .09)), c, lerp(33, 36, q), 7, None, .0007 + .001 * a, 0, f)

os.makedirs(OUT, exist_ok=True); s = sc.render.image_settings; vl = sc.view_layers[0]; vl.use_pass_z = True
if hasattr(s, 'media_type'): s.media_type = 'MULTI_LAYER_IMAGE'
s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '16'
if opt('--blend'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, opt('--blend')))
fr = [int(v) for v in opt('--frames').split(',') if int(v) <= N_] if opt('--frames') else range(1, N_ + 1); FUN = globals()[SHOT]
for f in fr:
    if os.path.exists(os.path.join(OUT, f'{SHOT}_{f:03d}.exr')) and '--keep' in ARGV: continue
    t0 = time.time(); FUN(f); q_ = os.environ.get('CAMX'); q_ and cam(*eval(q_), 9, None, 0, 0, f)   # CAMX=(loc),(tgt),lens: other framing for the cover
    sc.render.filepath = os.path.join(OUT, f'{SHOT}_{f:03d}'); bpy.ops.render.render(write_still=True); print('FRAME', SHOT, f, round(time.time() - t0, 1), flush=True)
