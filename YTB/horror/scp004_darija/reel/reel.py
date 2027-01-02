"""SCP-004 Darija reel, every shot. blender -b -P reel.py -- --shot hook [--frames 1,20]  --res 540 960 --spp 20 --out test   (always EXR; post.py finishes the picture)"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); ARGV = sys.argv[sys.argv.index('--') + 1:]
def opt(k, n=1, d=None): return d if k not in ARGV else (ARGV[ARGV.index(k) + 1] if n == 1 else ARGV[ARGV.index(k) + 1:ARGV.index(k) + 1 + n])
SHOT = opt('--shot'); RES = tuple(int(v) for v in opt('--res', 2, (1080, 1920))); SPP = int(opt('--spp', 1, 32)); OUT = os.path.join(H, opt('--out', 1, 'test'))
exec(open(os.path.join(H, 'shots.py'), encoding='utf8').read()); i_ = [q[0] for q in SHOTS].index(SHOT); _, T0, T1, NEED, CFG = SHOTS[i_]; NEED = NEED.split(); FN = list(range(round(T0 * 12) + 1, round(T1 * 12) + 1)); N_ = len(FN)
for fl in ('base.py', 'set.py'): exec(compile(open(os.path.join(H, fl), encoding='utf8').read(), fl, 'exec'))
AMP = np.load(os.path.join(H, 'amp.npy'))                       # voice loudness per frame, 0..1
def pulse(f, a, b, c, d): return ease(seg(f, a, b)) * (1 - ease(seg(f, c, d)))
def amp(f): return float(AMP[min(len(AMP) - 1, FN[f - 1] - 1)])
def mp(f, seed=0): r = random.Random(f * 31 + seed); return lambda a: r.uniform(-a, a)

WARM = (1, .66, .38); RED_ = (1, .10, .04); ICE = (.42, .70, 1); MOON = (.42, .62, 1); GRN = (.32, 1, .20)
LMP and setattr(bg.inputs[1], 'default_value', .02)
def dim(a, k=1): lit(FILL, (0, -3, 4), (0, 0, 1), a, 2.5, (.45, .55, .8))
def red(f, tgt=(0, 0, 1.4), e=16, loc=(0, 0, 3.1)): J = random.Random(f); lit(KEY, loc, tgt, e * (1 + .25 * sin(f * 1.1)) * (1 + J.uniform(-.06, .06)), .35, RED_)
def scare(f, s=0): r = random.Random(f * 17 + s); return lambda a: r.uniform(-a, a)

# ---------------- the grave
def kid(A, s, p, rz, hd, eyes, f, arms=True): A.ROOT.scale = (s,) * 3; A.body(p, rz, 2, 0, 0, .003 * sin(f * .3)); A.head(*hd); A.eyes(*eyes); A.mouth(.62, .1); arms and (A.rest('R', 0, f), A.rest('L', 0, f))
def grave(f):
    t = (f - 1) / 12; rain(f); q = ease(seg(t, 0, 2.4)); sn = .006 * sin(f * 1.7); kid(GI, .58, (.52, .30, .02 + sn), 146, (14, 0, 4), (.05 if f in (13, 14) else .80, (-6, -22), .014, 20), f, False); kid(BO, .66, (.90, .46, .02), 158, (12, 0, 6), (.05 if f == 21 else .82, (-4, -20), .010, 18), f, False)
    UMB.location = (.71, .33, 1.50); UMB.rotation_euler = (rad(4 + 1.5 * sin(f * .4)), rad(5), 0); BO.arm('R', (.725, .30, .90), (-.35, -.6, .55), (-.5, -.5, -.6), 'grip', (0, -.4, -1), f * .1, bar=.017); BO.rest('L', 0, f); GI.rest('R', 0, f); GI.arm('L', GI.PX((.08, .32, 1.02)), GI.D((.6, .1, .55)), GI.D((0, 1, .1)), 'rest', GI.D((-.6, 0, -1)), f * .1)
    lit(KEY, (-2.2, -2.2, 3.4), (.2, .4, .6), 130, 1.2, (.55, .70, 1)); lit(RIM, (2.6, 3.4, 3.0), (.5, .4, .9), 190, .8, (.60, .75, 1)); lit(FILL, (.2, -2.6, 1.3), (.3, .6, .7), 26, .8, (1, .72, .48)); bg.inputs[0].default_value = (.045, .065, .10, 1); bg.inputs[1].default_value = .8; cam((lerp(-.55, -.20, q), lerp(-2.55, -2.05, q), lerp(.62, .78, q)), (lerp(.34, .36, q), .5, lerp(.80, .82, q)), 23.5, 7, 2.6, .0008, 0, f)
def alive(f):
    t = (f - 1) / 12; isle(f, [0, 0, 0, 0, .42, 0, 0, 0, 0], beds=False, table=False, alt=False); q = ease(seg(t, 0, 1.6)); yo(f, (0, -.30, 0), 180, (6 - 6 * q, 0, 0), 2, eyes=(.05 if f == 6 else 1.04, (0, 2), .004, 6, .85), m=.1 + .25 * amp(f)); lit(RIM, (1.2, 1.1, 2.3), (0, -.3, 1.5), 26, .4, ICE); lit(KEY, (-.7, -1.9, 1.9), (0, -.3, 1.6), 15, .4, WARM); cam((0, lerp(-2.6, -1.45, q), 1.58), (0, -.3, 1.57), lerp(26, 31, q), 5, None, .0008, 0, f)
# ---------------- the door
def fac(f, k=1.0, cold=1.0): lit(RIM, (-2.6, -1.8, 4.2), (0, 0, 1.0), 170 * cold, .9, (.55, .74, 1)); lit(FILL, (2.8, -3.6, 2.6), (0, .2, 1.2), 60 * cold, 1.6, (.50, .66, 1)); bg.inputs[1].default_value = .35
def door_(f):
    t = (f - 1) / 12; fac(f); q = ease(seg(t, 0, 1.3)); KL.location.y = 9; lit(KEY, (.5, -1.9, 2.9), (0, 0, 1.0), 75, .5, WARM); cam((lerp(-.9, -.35, q), lerp(-5.4, -4.0, q), lerp(.9, 1.15, q)), (.28, 0, 1.22), 24, 9, None, .0008, lerp(-3, 0, q), f)
globals()['door_f'] = door_
def keys(f):
    t = (f - 1) / 12; fac(f, cold=.5); KL.location.y = 9; q = ease(seg(t, 0, 1.6))
    for i, e in enumerate(KEYS): e.rotation_euler = (0, rad(5 * sin(f * .55 + i * 1.3) * (1.2 - t * .4)), 0)
    lit(KEY, (.55, -.9, 2.1), (1.16, 0, 1.4), 15, .25, WARM); cam((lerp(.82, 1.24, q), lerp(-.95, -1.25, q), lerp(1.72, 1.40, q)), (lerp(1.02, 1.16, q), 0, lerp(1.58, 1.38, q)), lerp(31, 28, q), 7, None, .0009, lerp(-6, 0, q), f)
def ten(f):
    t = (f - 1) / 12; fac(f); KL.location.y = 9; t0 = .50; o = ease(seg(t, .05, .40)); DR.rotation_euler = (0, 0, rad(38 * o + 3 * sin(f * 2.1) * (t > .4))); u = max(0, t - t0); sh = scare(f)
    for i, (e, c) in enumerate(WP):
        b = V3((-.05 + .0 * i, -1.05 + .10 * o, 0)); p = b + c
        if t > .22: p += V3((sh(.010), sh(.010), sh(.008)))
        if u > 0: p = b + c + WV[i] * 1.7 * u ** .8 + V3((c.x * 2.6, 0, (c.z - .9) * .5)) * u ** .8 + V3((0, 0, -1.7 * u * u)); p.z = max(.07, p.z); e.rotation_euler = WR[i] * u * 1.1
        e.location = p
    for o_, v, z0 in BITS: o_.hide_render = u <= 0; o_.location = V3((v.x * .2, -1.05, z0)) + v * 1.3 * u ** .8 + V3((0, 0, -2.0 * u * u)); o_.location.z = max(.015, o_.location.z)
    lit(KEY, (-1.6, -3.0, 2.6), (0, -.9, 1.1), 90, .5, WARM); cam((.55, -3.9 + .25 * t, 1.05), (.05, -.6, 1.05), 24, 9, 3.0, .001 + .012 * (u > 0) * math.exp(-u * 5), 3, f)
def mind(f):
    t = (f - 1) / 12; fac(f, cold=.35); KL.location.y = 9; A = P[3]; sh = scare(f); r_ = ease(seg(t, .55, 1.65)); man(A, f, (0, -1.3, 0), 180, (-3 + sh(.8), sh(1.5), sh(1)), 2, eyes=((1.18, 1.18), (0, 0), .018, 16, lerp(.9, .35, r_)), m=.3 + .7 * r_, mw=.9); k = ease(seg(t, .15, .9))
    for s in (-1, 1): bpy.data.objects
    G_ = [o for o in A.HEAD.children if o.name.startswith('GAZE')]; G_.sort(key=lambda o: o.location.x); [setattr(o, 'rotation_euler', (rad(26 * k * sin(t * 9 + i * 2.2)), 0, rad(30 * k * cos(t * 9 + i * 2.6)))) for i, o in enumerate(G_)]
    bpy.context.view_layer.update(); top = A.HEAD.matrix_world @ V3((0, -.015, .182)); op = ease(seg(t, .35, .65)); HOL.location = HOD.location = top; HOL.scale = HOD.scale = [max(.01, op)] * 3; HOL.scale.z = HOD.scale.z = max(.01, op); HOD.location.z += .010; show(HOL, op > 0); show(HOD, op > 0)
    BRA.location = top + V3((sh(.002), 0, lerp(-.22, .25, r_) + .012 * sin(f * .9) * r_)); BRA.scale = (1.55,) * 3; BRA.rotation_euler = (0, 0, .5 * r_); show(BRA, r_ > .02); u = np.linspace(0, 1, 24)[None]; c = np.array(BRA.location) + np.array((0, 0, .06)); d = np.array((.55, .9, .25)); a = TA[:, :1] * 6.28 + t * 2; rr = .05 * (1 - u) + .012; Pn = c + u[..., None] * d[None, None] * 2.4 + np.stack([rr * np.cos(a + u * 2), rr * .5 * np.sin(a * 2 + u * 3), rr * np.sin(a + u * 2)], 2); TEN_.set(Pn, np.full((14, 24), .0024) * (r_ > .15)); TEN_.o.hide_render = r_ <= .15
    lit(KEY, (-.8, -2.6, 1.9), (0, -1.3, 1.65), 10, .35, WARM); lit(FILL, (.8, -.6, 2.3), (0, -1.3, 1.8), 16 * (.3 + r_), .4, GRN); cam((.10, -2.55 + .12 * t, 1.60), (0, -1.3, lerp(1.66, 1.80, r_)), lerp(28, 25, r_), 6, None, .001, 3 * sin(t * 2), f)
def open_(f):
    t = (f - 1) / 12; tn = ease(seg(t, .15, .55)); o = ease(seg(t, .85, 1.55)); g = ease(seg(t, 1.0, 2.1)); fac(f, cold=1 - .6 * g); KL.rotation_euler = (rad(90), rad(95 * tn), 0); KL.scale = (1.25,) * 3; DR.rotation_euler = (0, 0, rad(96 * o)); bpy.context.view_layer.update(); hp = V3((.39, -.19, 1.125)); hv = DR.matrix_world @ V3((.89, -.175, 1.13)); KL.location = hv if o > 0 else V3((.39, -.175 - .09 * (1 - ease(seg(t, 0, .18))), 1.13)); KL.rotation_euler[2] = DR.rotation_euler[2]; k = ease(seg(t, .6, .9)); YO.vis(False); [show(h, False) for h in YO.HN.values()]
    h = YO.yhand('R', 'pinch'); show(h, k < .98); place(h, hp + V3((.065, -.115, .075)) + V3((.05, -.5, -.3)) * k, V3((-.42, .86, -.30)), V3((.55 * (1 - tn) + .05, .1, .85)), 1.15); lit(KEY, (.0, -1.5, 2.0), (.3, 0, 1.1), 26 * (1 - .5 * g), .3, WARM); q = ease(seg(t, .55, 1.2)); cam(V3((-.08, -.88, 1.26)).lerp(V3((.0, -2.7, 1.25)), q).lerp(V3((.0, -.25, 1.25)), ease(seg(t, 1.35, 2.15)) ** 1.5), V3((.39, 0, 1.10)).lerp(V3((.0, .5, 1.22)), q), lerp(30, 25, q), 7, None, .0008, 0, f)
# ---------------- the room with no walls
LOOKDN = (.8, (0, -10))
def everyone(f, hd=(10, 0, 0), eat=1, only=None, eyes=LOOKDN):
    for i in range(1, 11):
        if only and i not in only: P[i].vis(False); continue
        b = (f + i * 5) % 31 == 0; sit(P[i], f, i - 1, (hd[0] + 3 * sin(f * .22 + i * 1.9), 0, hd[2] + 7 * sin(i * 2.3 + f * .05)), (.05 if b else eyes[0], eyes[1]), .1 + .12 * eat * max(0, sin(f * .9 + i)), eat)
def wide(f):
    t = (f - 1) / 12; isle(f, 1.0, True); everyone(f); q = ease(seg(t, 0, 2.9)) ** 1.15; q = .5 * q + .5 * seg(t, 0, 2.9); k = q ** 2.0; cam((lerp(.4, 3.0, k), lerp(-4.6, -23, k), lerp(2.1, 11.0, k)), (0, 0, lerp(.95, .8, k)), lerp(23, 28, k), 11, None, .0004, lerp(-2, 0, q), f)
def dinner(f):
    t = (f - 1) / 12; isle(f, 1.0); everyone(f); q = ease(seg(t, -.2, 2.1)); lit(KEY, (-.8, -2.6, 2.7), (0, .5, 1.0), 34, .6, WARM); cam((lerp(-2.3, -1.5, q), lerp(-2.05, -2.35, q), lerp(1.95, 1.80, q)), (lerp(.1, .15, q), .30, .92), 23.5, 8, None, .0007, 0, f)
def me(f):
    t = (f - 1) / 12; isle(f, 1.0); [sit(P[i], f, i - 1, (8, 0, 0), (.8, (0, -12)), .1, 1) for i in (7, 9)]; q = ease(seg(t, 0, .9)); yo(f, (-.40, -2.15, 0), 180 + 14, (2, 0, -6), 2, eyes=(.9, (0, 0), .004, 10)); P[7].vis(False); P[9].vis(False); lit(KEY, (-1.3, -3.7, 2.2), (-.4, -2.1, 1.5), 9, .4, WARM); cam((-.15, lerp(-3.95, -3.75, q), 1.60), (-.30, -2.1, 1.42), 25, 5, None, .0007, 0, f)
def noexit(f):
    t = (f - 1) / 12; isle(f, [0] * 9, table=False, beds=False, alt=False); q = ease(seg(t, 0, 1.15)); sw = 7 * sin(t * 7) * math.exp(-t * 1.8); PLK.rotation_euler = (0, rad(sw), 0); lit(KEY, (-.7, .9, 2.9), (0, 2.9, 1.2), 62, .4, WARM); lit(RIM, (2.2, 3.9, 2.6), (0, 3, 1.2), 70, .5, ICE); cam((lerp(.5, .18, q), lerp(-.4, .55, q), 1.30), (0, 2.9, 1.14), 25, 7, None, .0008 + .006 * math.exp(-t * 6), 0, f)
# ---------------- what the families were told
def letter(f):
    t = (f - 1) / 12; q = ease(seg(t, 0, 1.7)); man(AG, f, (0, .78, 0), 180, (16, 0, 0), 4, eyes=(.7, (0, -18), -.006, -10), arms=None); LET.location = (-.02, .27, lerp(1.09, 1.03, ease(seg(t, .0, .5)))); LET.scale = (1.35,) * 3; LET.rotation_euler = (rad(-10), 0, rad(2 * sin(f * .5))); z = LET.location.z
    AG.arm('R', (-.288, .36, z - .05), (.88, -.38, .2), (-.1, .95, .2), 'pinch', (-.8, .2, -.8), f * .1); AG.arm('L', (.250, .36, z - .05), (-.88, -.38, .2), (.1, .95, .2), 'pinch', (.8, .2, -.8), f * .1)
    dn = ease(seg(t, .7, 1.3)); kid(GI, .58, (-.34, -.42, 0), -14, (-14 + 26 * dn, 0, 0), (1, (0, 10), .01, 16), f); kid(BO, .66, (.36, -.40, 0), 16, (-12 + 24 * dn, 0, 0), (1, (0, 10), .01, 16), f); lit(KEY, (-1.1, -1.9, 2.5), (0, .4, 1.0), 42, .5, WARM); lit(RIM, (.9, 2.6, 2.6), (0, .7, 1.5), 50, .5, MOON); cam((lerp(.16, .03, q), lerp(-1.85, -1.35, q), lerp(1.40, 1.34, q)), (0, .35, lerp(1.12, 1.16, q)), 25, 7, None, .0008, 0, f)
def bodies(f):
    t = (f - 1) / 12; q = ease(seg(t, .1, 2.6)); [setlamp(L, .55) for L in LMS]; tl = V3((-.845 + .030 * cos(f * .9), .15 - .042 + .020 * sin(f * .9), .885 + .222)); ax = V3((.10, -.62, .78)).normalized(); TOOL.location = tl; TOOL.rotation_euler = ax.to_track_quat('Z', 'Y').to_euler(); place(SHA, tl + ax * .085 + V3((.035, -.085, .075)), V3((-.35, .62, -.62)), V3((.15, .62, .55)), 1.1); lit(KEY, (-1.7, -.9, 1.9), (-.7, .3, 1.0), 16, .3, WARM); lit(RIM, (1.7, 3.0, 2.7), (-.3, 1.5, 1.0), 60, .6, ICE); cam(V3((-.92, -.52, 1.42)).lerp(V3((-1.62, -1.05, 1.95)), q), V3((-.80, .18, 1.04)).lerp(V3((-.30, 1.75, .85)), q), lerp(31, 22.5, q), 7, None, .0007, lerp(4, 0, q), f)
# ---------------- the rule
def line(f):
    t = (f - 1) / 12; isle(f, 1.0, False, beds=False, alt=False); q = ease(seg(t, .7, 2.9)); yo(f, (2.92, .35, 0), -90 + 8, (16 - 14 * q, 0, 0), 3, eyes=(.05 if f == 22 else .95, (0, lerp(-20, 0, q)), .010, 12)); lit(KEY, (2.0, -1.6, 2.2), (3.2, .2, .5), 20, .5, WARM); cam(V3((3.62, -1.75, .20)).lerp(V3((3.75, -2.15, 1.05)), q), V3((3.25, .30, .12)).lerp(V3((3.05, .35, 1.12)), q), lerp(27, 24, q), 9, None, .0008, lerp(-5, 0, q), f)
PHP = lambda t: V3((3.02, -.13, 1.30))
def photo(f):
    t = (f - 1) / 12; isle(f, 1.0); BEDB and [show(o, False) for o in BEDB]; fl = seg(t, 1.72, 3.1); J = scare(f); gust = pulse(t, 1.45, 1.7, 2.2, 2.8); rch = ease(seg(t, 1.85, 2.2)); yo(f, (2.66 + .12 * rch, .02, 0), -62, (14 - 14 * rch, 0, 0), 4 + 8 * rch, eyes=((.05 if f == 10 else .85) + .3 * rch, (0, -22 + 24 * rch), .006 + .012 * rch, 12), m=.1 + .5 * rch, arms=None)
    h0 = V3((3.00, -.05, 1.33)); YO.arm('R', h0.lerp(V3((3.22, .02, 1.46)), rch), V3((.55, .25, .72)).lerp(V3((.95, .15, .25)), rch), V3((.35, .85, -.45)).lerp(V3((-.2, .2, 1)), rch), 'pinch' if t < 1.8 else 'open', (-.1, -.3, -1), f * .1); YO.rest('L', 0, f); show(PHO)
    p0 = V3((3.050, -.120, 1.515)); e0 = (rad(-12), rad(-4), rad(4)); 
    if fl > 0: a = fl * 1.35; PHO.location = p0 + V3((1.75 * a ** 1.15, 1.2 * a + .20 * sin(a * 7), .42 * sin(a * 3.0) + .10 * sin(a * 9))); PHO.rotation_euler = (e0[0] + 6.5 * a, e0[1] + 4 * a, e0[2] + 3 * a)
    else: PHO.location = p0 + V3((J(.0015), 0, J(.0015))) * (1 + 3 * gust); PHO.rotation_euler = (e0[0] + rad(J(3)) * gust, e0[1] + rad(9 * sin(f * 2.2)) * gust, e0[2])
    lit(KEY, (2.2, -1.5, 2.1), (3.0, 0, 1.4), 9, .35, WARM); lit(RIM, (1.6, 1.5, 2.3), (2.8, 0, 1.5), 24, .5, WARM); q = ease(seg(t, .0, 1.3)); w = ease(seg(t, 1.55, 2.3)); cam(V3((2.95, -.72, 1.56)).lerp(V3((2.98, -.66, 1.54)), q).lerp(V3((1.75, -2.45, 1.52)), w), V3((3.06, .0, 1.455)).lerp(V3((3.62, .40, 1.45)), w), lerp(30, 24, w), 6, None, .0008, lerp(0, 3, w), f)
def chase(f):
    t = (f - 1) / 12; isle(f, .8, False, table=True); o = V3((9.0, 1.0, 0)); st = f * 1.5; x = lerp(0, 1.5, seg(t, 0, .85)); g = ease(seg(t, .8, 1.15)); yo(f, o + V3((x - 1.5, 0, .03 * abs(sin(st)) * (t < .85))), -90, (16 * g - 2, 0, 0), 5 + 9 * g, 0, 5 * sin(st) * (t < .85), eyes=(1.1, (0, -14), .012, 12), m=.3, arms=None); pk = V3((9.55, .86, .12)); hold_ = t > 1.15; W = o + V3((x - 1.05, -.20, 1.12)); hW = W.lerp(pk + V3((-.06, -.02, .10)), g) if not hold_ else V3((9.42, .80, lerp(.22, 1.18, ease(seg(t, 1.15, 1.45))))); YO.arm('R', hW, (.8, .05, -.5 if not hold_ else .5), (.3, -.4, .8), 'pinch', (-.3, -.7, -.6), f * .1); show(PHO); PHO.location = hW + V3((.09, 0, .10)) if hold_ else pk; PHO.rotation_euler = (rad(-15), 0, rad(-25)) if hold_ else (rad(-80), .2, .4)
    al = 1 if t < 1.18 else (0 if 1.18 <= t < 1.26 else 1 if t < 1.36 else 0 if t < 1.46 else .7 if t < 1.56 else 0); tl = o + V3((x - 1.0, .26, 1.28)); TOR.location = tl; aim = (pk if t < 1.1 else V3((9.9, .3, 1.5))); TOR.rotation_euler = (aim - tl).to_track_quat('Y', 'Z').to_euler(); glow(TLM, 40 * al); SPT.data.energy = 240 * al; YO.arm('L', tl + V3((-.085, .015, -.012)), (.55, -.35, -.25), (-.2, .5, .75), 'grip', (-.3, .7, -.7), f * .1, bar=.020); eo = .0 if t < 1.46 else 1.0 * (t < 1.58); eye((13.5, 15, 5.4), 3.2, max(.02, eo), (0, -14), .08, 1.6); EYE.rotation_euler = (0, 0, rad(18)); show(EYE, eo > 0); EGL.data.energy = 0
    lit(KEY, (8.3, -1.6, 2.5), (9.2, .9, 1.0), 34 * (.25 + .75 * al), .4, ICE); lit(RIM, (7.4, 2.9, 2.4), (9.0, .9, 1.2), 30 * (.35 + .65 * al), .5, WARM); cam((7.75, -2.55 + .1 * t, 1.25), (9.12, 1.05, lerp(.90, 1.25, ease(seg(t, 1.1, 1.5)))), 23, 8, 3.4, .002, 3 * sin(f * .8) * (t < .9), f)
def back(f):
    t = (f - 1) / 12; isle(f, 1.0, False, table=False, beds=False); st = f * .85; yo(f, (4.15 - 1.15 * seg(t, -.1, 1.1), .1, .025 * abs(sin(st))), 90, (4, 0, 0), 2, 1.5 * sin(st), eyes=(.9, (0, 0)), arms=None); YO.rest('L', .05 * sin(st), f); YO.rest('R', -.05 * sin(st), f); lit(KEY, (1.6, -1.2, 2.2), (3.3, .1, 1.3), 13, .5, WARM); lit(RIM, (5.0, 1.8, 2.3), (3.5, .1, 1.4), 18, .5, ICE); cam((.75, -.55, 1.20), (3.3, .12, 1.22), 25, 7, 2.6, .0008, 0, f)
def ignore(f):
    t = (f - 1) / 12; isle(f, 1.0, False); everyone(f, eat=1); q = ease(seg(t, 0, 3.2)); gs = ease(seg(t, .35, .75)); lk = pulse(t, 1.5, 1.9, 9, 9); yo(f, (.0, 1.62, 0), 180, (16 - 6 * lk, 0, 20 * sin(t * 1.9)), 12 - 4 * lk, eyes=(1.02, (20 * sin(t * 1.9), -12), .014, 16), m=.15 + .5 * max(0, sin(f * 1.35)) * (t < 2.3), arms=None); a = .07 * sin(f * .7)
    YO.arm('R', YO.PX((.42, .42 + .08 * gs, 1.12 + a)), YO.D((.35, 1, .25)), YO.D((.25, -.3, -1)), 'open', YO.D((.7, -.5, -.6)), f * .1); YO.arm('L', YO.PX((-.42, .42 + .08 * gs, 1.12 - a)), YO.D((-.35, 1, .25)), YO.D((-.25, -.3, -1)), 'open', YO.D((-.7, -.5, -.6)), f * .1); lit(KEY, (-.9, -1.7, 2.4), (.1, 1.2, 1.3), 32, .5, WARM); cam((lerp(-.55, .30, q), lerp(-2.15, -1.75, q), 1.72), (lerp(.05, .25, q), 1.25, 1.20), lerp(24, 26, q), 7, None, .0007, 0, f)
# ---------------- the lights go out
def off(t, a): return 0 if t > a + .26 else .3 if a + .1 < t < a + .18 else 0 if a < t else 1
def standing(f, T, mode, hd=(0, 0, 0), eyes=(1.12, (0, 4), .016, 15, .7), m=.25, only=None, R=.95, skip=()):
    "ten people in a ring. mode: out (backs together, looking at the dark) or in"
    for i in range(1, 11):
        if i in skip or (only and i not in only): P[i].vis(False); continue
        a = 2 * pi * (i - 1) / 10 + pi / 2; J = scare(f, i); rz = math.degrees(a) - 90 + (0 if mode == 'out' else 180); b = (f + 7 * i) % 37 == 0; r_ = R * (1 + .03 * (i % 2)); man(P[i], f, (r_ * cos(a), r_ * sin(a), 0), rz, (hd[0] + J(.8), 0, hd[2] + 10 * sin(T * 1.7 + i * 2) + J(.8)), 3, eyes=(.05 if b else eyes[0],) + tuple(eyes[1:]), m=m, arms='hug' if i % 2 else 'rest', seed=i)
def lamps(f):
    t = (f - 1) / 12; order = {0: .95, 1: 1.25, 2: 1.15, 3: 1.55, 5: 1.75, 6: 2.0, 8: 2.2, 7: 2.35, 4: 2.72}; lam = [off(t, order[i]) for i in range(9)]; isle(f, lam, False); up = ease(seg(t, 1.0, 1.3)); everyone(f, (10 - 24 * up, 0, 0), 1 - up, None, (lerp(.8, 1.15, up), (0, lerp(-10, 12, up)), .016 * up, 14 * up)); CL.data.energy = 1.5 * (t < 2.75); show(FLM, t < 2.75); q = ease(seg(t, 0, 3.2)); cam((lerp(1.5, .9, q), lerp(-4.6, -3.7, q), lerp(2.35, 2.0, q)), (0, .2, 1.12), 22, 9, None, .0007, 0, f)
def dark(f, e=16, tgt=(0, 0, 1.4), loc=(0, 0, 3.1)): isle(f, 0, False, table=False, beds=False, alt=False); red(f, tgt, e, loc)
def chief(f):
    t = (f - 1) / 12; J = scare(f); dark(f, 11, (0, -.3, 1.6), (-.7, -1.5, 2.3)); q = ease(seg(t, 0, 2.3)); man(P[8], f, (-.62, .55, 0), 175, (0, 0, 12), 2, eyes=(1.12, (-10, 0), .016, 15, .7), m=.3, seed=2); man(P[2], f, (.60, .50, 0), 186, (0, 0, -10), 2, eyes=(1.12, (10, 0), .016, 15, .7), m=.3, seed=4); tn = 18 * sin(t * 5) * (t < 1.1); man(P[9], f, (0, -.15, 0), 180, (J(.6), 0, tn), 5, eyes=(1.14, (tn * .9, 2), .012, 4, .7), m=.15 + .95 * amp(f), arms=None); P[9].arm('R', P[9].PX((.36, .46, 1.33)), P[9].D((.15, .55, .85)), P[9].D((0, -1, .5)), 'open', P[9].D((.8, -.3, -1)), f * .1); P[9].arm('L', P[9].PX((-.36, .46, 1.33)), P[9].D((-.15, .55, .85)), P[9].D((0, -1, .5)), 'open', P[9].D((-.8, -.3, -1)), f * .1); lit(RIM, (1.3, 1.6, 2.3), (0, 0, 1.6), 12, .5, ICE); cam((.05, lerp(-1.75, -1.45, q), 1.58), (0, -.1, 1.52), 26, 5, None, .0018, 1.5 * sin(t * 3), f)
CW = [0, .80, 1.534, 2.334, 2.958, 3.57, 4.17, 4.758, 5.558, 6.122]
def count(f):
    t = (f - 1) / 12 - .04; i = max(k for k in range(10) if CW[k] <= max(0, t) + .05) + 1; u = t - CW[i - 1]; J = scare(f); dark(f, 0); [P[k].vis(False) for k in P]; a = 2 * pi * (i - 1) / 10 + pi / 2
    for k, off_ in ((i, 0), (i % 10 + 1, 1), ((i - 2) % 10 + 1, -1)): x = off_ * .62; man(P[k], f, (x, .18 * abs(off_), 0), 180 - off_ * 10, (4 * (off_ == 0) * math.exp(-u * 4) + J(.7), 0, off_ * 14 * (1 if off_ * (1 if u < .35 else 0) else .4)), 3, eyes=(.05 if off_ and (k * 7 + f) % 29 == 0 else 1.15, ((0 if off_ == 0 else off_ * 16), 2), .018, 16, .6), m=.12 + (1.0 * amp(f) if off_ == 0 else .1), arms='hug' if k % 2 else 'rest', seed=k)
    red(f, (0, 0, 1.6), 9.5, (-.5 if i % 2 else .5, -1.25, 2.15)); lit(RIM, (1.2 * (-1) ** i, 1.2, 2.2), (0, 0, 1.6), 16, .4, ICE); cam(((-.10 if i % 2 else .10), -1.42 + .10 * u, 1.55 if i != 5 else 1.48), (0, 0, 1.575 if i != 5 else 1.50), 31, 5, None, .0016, (-3 if i % 2 else 3), f)
def eleven(f):
    t = (f - 1) / 12; J = scare(f); dark(f, 0); s = ease(seg(t, 1.45, 1.75)); fz = t > 1.35; man(P[10], f, (-.16, 0, 0), 180, (0 + J(.35), 0, -26 * ease(seg(t, 2.35, 3.3))), 2, eyes=(.05 if f in (8, 9) else lerp(1.02, 1.19, s), (lerp(0, -30, s), 0), .010 + .010 * s, 14, lerp(.9, .42, s)), m=lerp(.45, .12, seg(t, 0, .4)) + .25 * s); lit(RIM, (1.2, 1.2, 2.2), (-.1, 0, 1.6), 10, .4, ICE); red(f, (-.1, 0, 1.6), 8.0, (-.6, -1.2, 2.1)); q = ease(seg(t, .2, 3.3)); cam((lerp(.05, .10, q), lerp(-1.40, -1.08, q), 1.57), (lerp(0, .02, q), 0, 1.585), lerp(30, 32, q), 4.5, None, .0006, lerp(0, 3, q), f)
def who(f):
    t = (f - 1) / 12; J = scare(f); dark(f, 8, (0, -.2, 1.6), (.5, -1.5, 2.2)); q = ease(seg(t, 0, 2.6)); tn = -24 + 48 * ease(seg(t, .9, 1.9)); man(P[8], f, (-.55, .55, 0), 178, (0, 0, -16), 2, eyes=(1.14, (18, 0), .018, 16, .6), m=.2, arms='hug'); man(P[2], f, (.52, .50, 0), 184, (0, 0, 14), 2, eyes=(1.14, (-18, 0), .018, 16, .6), m=.2, arms='hug'); man(P[9], f, (0, -.1, 0), 180, (2 + J(.5), 0, tn * .5), 3, eyes=(1.17, (tn, 0), .018, 16, .5), m=.12 + .7 * amp(f), arms='hug'); lit(RIM, (-1.3, 1.5, 2.3), (0, 0, 1.6), 13, .5, ICE); cam((0, lerp(-1.42, -1.12, q), 1.56), (0, -.05, 1.545), lerp(29, 31, q), 4.5, None, .001, -2, f)
def clock(f):
    t = (f - 1) / 12; dark(f, 110, (0, 0, .8), (0, 0, 4.6)); standing(f, t, 'out', R=.72); q = ease(seg(t, 0, 1.9)); a = .5 * t; cam((.9 * sin(a), -1.5 * cos(a) - .2, lerp(3.9, 5.2, q)), (0, 0, 1.1), 24, 9, None, .0008, 25 * t / 2, f)
def beside(f):
    t = (f - 1) / 12; J = scare(f); dark(f, 14, (0, 0, 1.5), (-.5, -1.5, 2.2)); rc_ = ease(seg(t, .45, 1.7)); tc = ease(seg(t, 1.9, 2.3)); man(P[1], f, (-.30, 0, 0), 180, (J(.5), 0, -12 * tc), 2, eyes=(lerp(1.05, 1.19, tc), (-26 * tc, 0), .016, 16, lerp(.8, .45, tc)), m=.2 + .3 * tc, arms='hug'); man(P[3], f, (.36, .22, 0), 180, (J(.5), 0, 12 * tc), 2, eyes=(lerp(1.05, 1.19, tc), (26 * tc, 0), .016, 16, lerp(.8, .45, tc)), m=.2 + .3 * tc, arms='hug')
    yo(f, (.03, lerp(1.05, .36, rc_), 0), 180, (4, 0, 0), 2, eyes=(1.0, (0, 0), .010, 16), m=.1, arms=None); ho = lerp(.55, 0, rc_); YO.arm('R', (-.045 + .05 * (1 - rc_), lerp(.50, .03, rc_), lerp(1.36, 1.475, rc_)), (-.42, -.72, lerp(.1, -.52, rc_)), (-.25, -.55, .8), 'open' if rc_ < .9 else 'rest', (-.3, .6, -1), f * .1); YO.vis(False); [show(o, True) for o in (YO.SLV['R'], YO.FARM['R'], YO.HN['Ropen' if rc_ < .9 else 'Rrest'])]; lit(FILL, (.35, -1.2, 1.75), (-.06, 0, 1.42), 5 * rc_, .12, (.55, .75, 1)); ghost(YO); lit(RIM, (1.1, 1.7, 2.4), (0, .3, 1.55), 15, .5, ICE); cam((0, -2.0 + .12 * t, 1.58), (.02, 0, 1.50), lerp(27, 30, rc_), 6, None, .0008, 0, f)
# ---------------- the light comes back
def light(f):
    t = (f - 1) / 12; on = [0 if t < a or a + .10 < t < a + .18 else 1.15 for a in (.30, .22, .36, .14, .05, .18, .42, .40, .48)]; isle(f, on, False, table=False); s = sum(on) / 9; standing(f, t, 'in', (10, 0, 0), (lerp(1.1, .75, s), (0, -6), .014, 18), .3, R=.66); red(f, (0, 0, 1.4), 12 * (1 - min(1, s))); q = ease(seg(t, 0, 1.2)); cam((.2, lerp(-3.9, -3.4, q), lerp(2.3, 2.1, q)), (0, 0, 1.25), 24, 8, None, .001, 0, f)
def recount(f):
    t = (f - 1) / 12; isle(f, 1.0, False, table=False); k = min(9, int(t / .11)); ang = lerp(-46, 46, seg(t, .05, .95)); row = [i for i in range(1, 11) if i != 9]; q = ease(seg(t, 0, 1.4))
    for j, i in enumerate(row): a = rad(lerp(-58, 58, j / 8)); d = 1.75; man(P[i], f, (d * sin(a), d * cos(a) * .8, 0), 180 + math.degrees(a) * .8 * -1, (4, 0, 0), 2, eyes=(1.0, (0, 0), .012, 16), m=.15, arms='hug' if i % 2 else 'rest', seed=i)
    A = P[9]; man(A, f, (-.10, -1.0, 0), -4, (0, 0, -ang * .55), 2, eyes=(1, (0, 0)), arms=None); d = V3((sin(rad(ang)), cos(rad(ang)), .02)); A.arm('R', V3((.10, -.90, 1.36)) + d * .42, d, (0, 0, 1), 'touch', (.6, -.3, -1), f * .1); A.rest('L', 0, f); lit(KEY, (-1.2, -1.2, 2.6), (0, 1.0, 1.4), 36, .6, WARM); cam((.75, -2.65 + .1 * t, 1.72), (.0, .6, 1.36), 23, 7, 3.1, .0008, 0, f)
def shout(f):
    t = (f - 1) / 12; isle(f, 1.0, False, table=False); J = scare(f); sh_ = pulse(t, .95, 1.1, 1.55, 1.75) + pulse(t, 1.75, 1.95, 3.2, 3.5); row = (1, 2, 3, 4, 6, 8, 10)
    for i in P: P[i].vis(False)
    for j, i in enumerate(row): a = rad(lerp(-50, 50, j / 6)); man(P[i], f, (1.45 * sin(a), .15 + 1.15 * cos(a), 0), 180 - math.degrees(a) * .8, (4, 0, 14 * (-1) ** j), 2, eyes=(.05 if (f + 5 * j) % 23 == 0 else .9, (14 * (-1) ** j, -4), .008, 14), m=.12, arms='hug' if i % 2 else 'rest', seed=i)
    yo(f, (0, -.55, 0), 180 + 20 * sin(t * 2.2) * (1 - sh_ * .4), (-4 * sh_ + J(.8) * sh_, 0, 16 * sin(t * 3.1)), 4, 0, 6 * sin(t * 2.5), eyes=(1.18, (10 * sin(t * 3.1), 4), .016, 18, .6), m=.15 + 1.1 * amp(f) * (.4 + .6 * sh_), mw=1.0, arms=None); u = .10 * sin(f * .9); up = .24 * sh_
    YO.arm('R', YO.PX((.36, .44, 1.30 + up + u * .5)), YO.D((.22, .45, .9)), YO.D((.1, -1, .4)), 'fear', YO.D((.8, -.5, -.8)), f * .1); YO.arm('L', YO.PX((-.36, .44, 1.30 + up - u * .5)), YO.D((-.22, .45, .9)), YO.D((-.1, -1, .4)), 'fear', YO.D((-.8, -.5, -.8)), f * .1); ghost(YO); lit(KEY, (-.8, -2.1, 2.3), (0, -.5, 1.55), 17, .4, WARM); q = ease(seg(t, .6, 3.0)); cam((.12 * sin(t), lerp(-2.45, -1.85, q), 1.52), (0, -.5, 1.52), 25, 6, None, .001 + .004 * sh_, 2 * sin(t * 2), f)
def pass_(f):
    t = (f - 1) / 12; isle(f, 1.0, False, table=False); st = f * 1.0; y = lerp(1.9, -1.55, seg(t, .25, 1.95)); wk = .25 < t < 1.95; J = scare(f); hit = pulse(t, .95, 1.15, 1.45, 1.9); yo(f, (0, -.15, 0), 0, (4 + 8 * hit, 0, 0), 2, eyes=(1, (0, 0)), arms='rest'); yo(f, (0, -.15, 0), 180, (6 * hit + J(1.2) * hit, 0, 0), 2 - 6 * hit, eyes=(1.19 if t > .9 else .95, (0, 2 - 20 * hit), .018, 17, lerp(.9, .4, hit)), m=.15 + .75 * hit, arms='rest')
    man(P[9], f, (0, y, .02 * abs(sin(st)) * wk), 180, (2, 0, 0), 4, 1.5 * sin(st) * wk, eyes=(.85, (0, -2)), arms=None); P[9].rest('R', .06 * sin(st), f); P[9].rest('L', -.06 * sin(st), f); [man(P[i], f, (x, 2.1, 0), 180, (4, 0, 0), 2, eyes=(.8, (0, -6), .008, 12), arms='hug') for i, x in ((8, -.75), (3, .75))]; lit(KEY, (-1.0, -2.3, 2.2), (0, -.3, 1.5), 17, .4, WARM); cam((.20, -2.95, 1.52), (.02, 0, 1.42), 24, 7, 2.6, .0008, 0, f)
# ---------------- he understands
def know(f):
    t = (f - 1) / 12; isle(f, [.25] * 9, False, table=False, beds=False); q = ease(seg(t, 0, 1.55)); CL.data.energy = 3.2; yo(f, (2.10, .12, 0), -28, (10, 0, 0), 4, eyes=(1, (0, 0))); lit(KEY, (2.0, -.4, 1.8), (2.62, .96, 1.0), 6, .25, WARM); lit(RIM, (1.0, 1.2, 2.2), (2.2, .2, 1.5), 14, .4, ICE); cam(V3((2.42, -1.10, 1.66)).lerp(V3((2.60, -.10, 1.22)), q), (2.60, .96, lerp(1.06, 1.02, q)), lerp(24, 29, q), 5, V3((2.6, .96, 1)).__sub__(V3((2.42, -1.10, 1.66)).lerp(V3((2.60, -.10, 1.22)), q)).length, .0007, 0, f)
def corpse(f):
    t = (f - 1) / 12; o = ease(seg(t, .15, 1.0)); q = ease(seg(t, .5, 3.6)); LID.location.x = lerp(0, 1.5, o); yo(f, (0, .18, -.02), 180, (4, 5, 6), 0, eyes=(.04, (0, 0), 0, 4), m=.1, arms=None); YO.body((0, .18, -.02), 180, 0, 0, 0, 0); YO.arm('L', (.05, -.085, 1.165), (-.85, .05, .30), (0, -1, .1), 'rest', (.9, .0, -.6), 0); YO.arm('R', (-.14, -.10, 1.10), (.80, .0, .42), (0, -1, .1), 'rest', (-.9, 0, -.6), 0); show(PHO); PHO.location = (.03, -.145, 1.235); PHO.rotation_euler = (0, rad(-7), 0); PHO.scale = (1.15,) * 3
    for o_, v, ph in CLD: a = (t * .9 + ph) % 1; o_.location = (v.x + .05 * a, -.75 + .85 * a, v.z); o_.hide_render = t < .6
    lit(KEY, (lerp(1.3, -.6, q), -1.7, 2.3), (0, .1, 1.5), 15 * (.15 + .85 * o), .35, (.70, .82, 1)); lit(RIM, (-.9, -.9, .7), (0, .1, 1.3), 3.5, .5, WARM); cam(V3((0, -2.75, 1.25)).lerp(V3((.0, -1.28, 1.44)), q), V3((0, .1, 1.22)).lerp(V3((0, .08, 1.425)), q), lerp(24, 28, q), 7, None, .0006, lerp(-7, 3, q), f)
# ---------------- who they are afraid of
def look(f):
    t = (f - 1) / 12; isle(f, 1.0, False, table=False); q = ease(seg(t, 0, 1.9))
    for j, i in enumerate(range(1, 11)): a = lerp(-1, 1, (j % 5) / 4); b = j // 5; x = a * (.95 if b == 0 else .72) + .10 * b; man(P[i], f, (x + .1, -.95 + .62 * b + .22 * a * a, 0), 180 + 8 * a, (4, 0, -4 * a), 4, eyes=(.05 if (f + 7 * j) % 31 == 0 else 1.14, (0, 2), .018, 17, .6), m=.25, arms='hug' if i % 2 else 'rest', seed=i)
    yo(f, (-.55, -4.45, 0), 0, (0, 0, 0), 2); lit(KEY, (-.6, -2.9, 2.6), (.1, -.8, 1.4), 32, .5, WARM); cam((.02, lerp(-6.05, -5.75, q), 1.62), (.05, -1, 1.38), 27, 7, 4.9, .0007, 0, f)
def scared(f):
    t = (f - 1) / 12; isle(f, 1.0, False, table=False); J = scare(f); q = ease(seg(t, 0, 2.5)); br = ease(seg(t, 1.45, 1.75)); yo(f, (0, -4.4, 0), 180, (2 + J(.3) * br, 0, 0), 2, eyes=((.05 if f in (7, 8) else lerp(.95, 1.18, br)), (lerp(0, 24, br), 0), .010 + .01 * br, 17, lerp(.95, .45, br)), m=.12 + .2 * br); lit(KEY, (.9, -5.7, 2.0), (0, -4.4, 1.6), 11, .35, ICE); lit(RIM, (0, -3.2, 2.5), (0, -4.4, 1.6), 24, .4, WARM); cam((0, lerp(-6.1, -5.55, q), 1.58), (0, -4.4, 1.58), lerp(28, 30, q), 5, None, .0006, 0, f)
def turn(f):
    t = (f - 1) / 12; J = scare(f); tn = ease(seg(t, .55, 2.0)); op = ease(seg(t, 1.90, 2.35)) * (1 - ease(seg(t, 4.55, 4.75))); lk = ease(seg(t, 2.9, 3.3)); jaw = ease(seg(t, 3.1, 4.5)); yo(f, (0, 0, 0), 180, (-10 * lk, 0, 0), 2, 0, 30 * tn, eyes=(1.15, (-20 * tn, 0), .016, 17, .5), m=.3); YO.head(-14 * lk + J(.5), 0, 46 * tn); bg.inputs[1].default_value = .0
    eye((0, 15.5, 11.4), 3.9, max(.0, op), (lerp(14, 0, lk), lerp(4, -24, lk) + J(.3)), lerp(.16, .055, lk), 2.6, f); show(EYE, op > .005); EGL.location = (0, 9.5, 9.0); C.look_at(EGL, V3((0, 0, 1))); EGL.data.energy = 2600 * op; EGL.data.size = 3; JUP.location = (0, 0, lerp(-.3, .9, jaw)); JLO.location = (0, 0, lerp(-.9, 0, jaw)); lit(FILL, (0, 4.5, 11), (0, 9.5, 2.5), 2300 * op * jaw, 3, GRN); gone = 1 - ease(seg(t, 4.5, 4.72)); lit(KEY, (-1.0, -2.2, 2.2), (0, 0, 1.5), 15 * gone * (1 - .55 * op), .35, ICE); lit(RIM, (1.3, .9, 2.4), (0, 0, 1.5), 16 * gone * (1 - .8 * op), .4, WARM); q = ease(seg(t, 1.3, 2.6)); z = ease(seg(t, 2.8, 4.6)); cam(V3((0, -1.9, 1.50)).lerp(V3((0, -4.6, .62)), q).lerp(V3((0, -3.9, .55)), z), V3((0, 0, 1.52)).lerp(V3((0, 6, 5.1)), q).lerp(V3((0, 6, 5.3)), z), lerp(27, 19, q), 9, lerp(2, 7, q), .0008 + .004 * op * (t < 2.6), 0, f)
def cover(f):
    "Facebook cover: 1 to 3 = the same picture, three framings"
    k = f - 1; yo(f, (0, 0, 0), 180, (4, 0, 0), 2, eyes=(1.18, (0, 0), .018, 18, .45), m=.55); YO.head(4, 0, 0); YO.mouth(1.0, .55); bg.inputs[1].default_value = .0
    eye((0, 15.5, (11.0, 10.2, 11.8)[k]), 3.9, 1.0, (0, -14), .055, 2.6, f); show(EYE, True); EGL.location = (0, 9.5, 9.0); C.look_at(EGL, V3((0, 0, 1))); EGL.data.energy = 2200; EGL.data.size = 3; JUP.location = (0, 0, .9); JLO.location = (0, 0, 0); lit(FILL, (0, 4.5, 11), (0, 9.5, 2.5), 2000, 3, GRN)
    lit(KEY, (-.8, -2.4, 1.9), (0, 0, 1.45), 30, .5, WARM); lit(RIM, (1.3, .9, 2.4), (0, 0, 1.5), 40, .4, GRN)
    cam(((0, -3.3, .80), (0, -2.9, .72), (0, -4.0, .70))[k], ((0, 6, 4.1), (0, 6, 4.3), (0, 6, 4.5))[k], (21, 20, 19)[k], 11, 2.6, 0, 0, f)
# ---------------- pictures for the scenes
def ph_kids(f): bg.inputs[1].default_value = 1.6; bg.inputs[0].default_value = (.20, .30, .42, 1); kid(GI, .58, (-.20, 0, 0), 176, (0, 0, 0), (1.0, (0, 2), .006, 0), f); kid(BO, .66, (.23, .05, 0), 184, (0, 0, 0), (1.0, (0, 2), .006, 0), f); [A.mouth(1.15, .22) for A in (GI, BO)]; [show(o, False) for o in (UMB, RN.o)]; lit(KEY, (-1, -2.2, 2.2), (0, 0, .9), 55, .8, (1, .80, .60)); cam((0, -2.1, .98), (0, 0, .93), 31, 9, None, 0, 0, f)
def ph_yo(f): isle(f, 0, False, False, False, False); rounded_box('bgp', (4, .1, 4), (0, .9, 1.5), .01, clay('pbg', (.20, .24, .26), rough=.9)); yo(f, (0, 0, 0), 180, (0, 0, 0), 0, eyes=(.98, (0, 1), 0, 0)); YO.mouth(1.1, .1); lit(KEY, (-.9, -1.8, 2.3), (0, 0, 1.5), 26, .8, (1, .86, .72)); lit(FILL, (1.5, -1.8, 1.6), (0, .5, 1.5), 18, 1, (.8, .9, 1)); cam((0, -1.75, 1.54), (0, 0, 1.53), 31, 9, None, 0, 0, f)
ALIAS = {'door': door_, 'open': open_, 'pass': pass_}
os.makedirs(OUT, exist_ok=True); s = sc.render.image_settings; vl = sc.view_layers[0]; vl.use_pass_z = True
if hasattr(s, 'media_type'): s.media_type = 'MULTI_LAYER_IMAGE'
s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '16'
fr = [int(v) for v in opt('--frames').split(',') if int(v) <= N_] if opt('--frames') else range(1, N_ + 1); FUN = ALIAS.get(SHOT) or globals()[SHOT]
for f in fr:
    if os.path.exists(os.path.join(OUT, f'{SHOT}_{f:03d}.exr')) and '--keep' in ARGV: continue
    t0 = time.time(); FUN(f); q_ = os.environ.get('CAMX'); q_ and cam(*eval(q_), 9, None, 0, 0, f)   # CAMX=(loc),(tgt),lens: other framing for the cover
    sc.render.filepath = os.path.join(OUT, f'{SHOT}_{f:03d}'); bpy.ops.render.render(write_still=True); print('FRAME', SHOT, f, round(time.time() - t0, 1), flush=True)
