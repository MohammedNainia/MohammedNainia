BW = .55 if PIG or FEM else 1
ROOT = empty('ROOT'); BODY = empty('BODY', (0, 0, .95), ROOT); WIND = empty('WIND')
def rob(z, rx, ry, k, dy=0):
    return lambda a: ((rx * (1 + k * cos(9 * a + z * 2))) * sin(a), dy + (ry * (1 + k * cos(9 * a + z * 2))) * -cos(a), z)
torso = rings('torso', [rob(.02, .40, .38, .09), rob(.3, .36, .33, .085), rob(.6, .32, .28, .065), rob(.85, .285, .24, .04), rob(1.05, .27, .22, .025), rob(1.2, .275, .205, .012), rob(1.31, .25, .185, .0), rob(1.385, .17, .15, 0), rob(1.43, .11, .115, 0)], 72, DJ, 1)
wind(torso, WIND, .035, .22); par(torso, BODY)

NECK = empty('NECK', (0, -.01, 1.42), BODY); HEAD = empty('HEAD', (0, 0, 1.62), NECK)
Z = 1.62
def hE(x, y, z, sx, sy, sz, rot=None): return E(x, y, Z + z, sx, sy, sz, rot)
kidface = lambda: [hE(0, -.01, .050, .145, .155, .150), hE(0, .035, -.065, .112, .112, .098), hE(0, .070, -.120, .052, .052, .040), hE(0, .160, -.012, .019, .020, .017), hE(0, .146, .006, .015, .018, .022), hE(.078, .088, -.046, .046, .042, .042), hE(-.078, .088, -.046, .046, .042, .042), hE(0, .105, .085, .095, .040, .030), *capsule((0, 0, 1.38), (0, 0, 1.54), .060, .062, 4)]
skin = fuse('face', kidface() if PIG or FEM else [hE(0, -.01, .045, .145, .155, .155), hE(0, .035, -.075, .108, .112, .105), hE(0, .075, -.135, .058, .058, .042), hE(0, .143, .030, .021, .030, .052, (rad(-20), 0, 0)), hE(0, .164, .002, .022, .030, .040, (rad(-24), 0, 0)), hE(0, .118, .078, .036, .026, .022), hE(0, .196, -.028, .031, .034, .029), hE(.026, .172, -.034, .021, .024, .019), hE(-.026, .172, -.034, .021, .024, .019),
    hE(.074, .086, -.044, .044, .042, .042), hE(-.074, .086, -.044, .044, .042, .042), hE(.056, .108, .092, .050, .034, .022, (0, rad(-6), rad(-22))), hE(-.056, .108, .092, .050, .034, .022, (0, rad(6), rad(22))), *capsule((0, 0, 1.38), (0, 0, 1.54), .068, .07, 4)], .005, SKIN, 14); par(skin, HEAD)
EY = {}
for s in (-1, 1):
    e = empty(f'EYE{s}', (s * .060, .122, Z + .036), HEAD); bpy.context.view_layer.update(); ex, ey, ez = s * .060, .122, Z + .036
    par(sphere('ball', .041, (ex, ey, ez), (1, .92, 1.06), WHITE), HEAD)
    g = empty(f'GAZE{s}', (ex, ey, ez), HEAD); par(sphere('iris', .0195, (ex, ey + .0255, ez), (1, .72, 1), IRIS, 32, 16), g); pu = sphere('pupil', .0115, (ex, ey + .0345, ez), (1, .62, 1), BLACK, 24, 12); par(pu, g); par(sphere('gl', .0027, (ex - .009, ey + .0385, ez + .011), mat=GLINT, segs=12, rings=6), g)
    L = {}
    for nm, sg in (('up', 1), ('lo', -1)):                         # lids: half shells that roll over the ball
        o = sphere('lid', .0445, (0, 0, 0), (1.03, .97, 1.06), SKIN if sg > 0 else SKIND, 32, 24); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, sg), clear_inner=True); bm.to_mesh(o.data); bm.free()
        m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0045; p = empty(f'LID{nm}{s}', (ex, ey, ez), HEAD); o.parent = p; L[nm] = p
    br = fuse(f'brow{s}', [E(ex + s * (-.030 + .0125 * i), .158 - .0035 * i * i * .55, Z + .098 + .0048 * i - .0016 * i * i, .0125, .0085 * BW, (.0098 - .0007 * i) * BW) for i in range(5)], .0035, HAIR, 2); bp = empty(f'BROW{s}', (ex, .15, Z + .10), HEAD); par(br, bp)
    EY[s] = dict(gaze=g, up=L['up'], lo=L['lo'], brow=bp, pupil=pu)
if BEARD:
  beard = fuse('beard', [hE(.097 * sin(a) * (1 - .12 * abs(cos(a))), .018 + .098 * cos(a), -.105 - .032 * max(0, cos(a)) + .030 * abs(sin(a)) ** 3, .029, .026, .036) for a in [rad(x) for x in range(-105, 106, 14)]] + [hE(0, .118, -.158, .034, .028, .030)], .006, HAIR, 3)
  C.add_lumps(beard, .012, 3, .012); par(beard, HEAD)
if STACHE:
  stache = fuse('stache', [hE(s * (.008 + .0115 * i), .170 - .0042 * i - .0012 * i * i, -.066 - .0012 * i * i, .0115, .0105, .0095 - .0008 * i) for s in (-1, 1) for i in range(5)], .0035, HAIR, 2); par(stache, HEAD)
MOUTH = empty('MOUTH', (0, .142, Z - .092), HEAD); mo = sphere('mo', .03, (0, .142, Z - .092), (.95, .42, .6), DARK, 32, 16); par(mo, MOUTH)
lp = mesh('lips', *(lambda n, k: ([((.030 + .0062 * cos(b)) * cos(a), .0045 + .0068 * sin(b) * 1.1 - .010 * abs(cos(a)) ** 3, (.0185 + .0058 * cos(b)) * sin(a)) for a in [2 * pi * i / n for i in range(n)] for b in [2 * pi * j / k for j in range(k)]], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]))(40, 10), LIP, 1)
lp.location = (0, .148, Z - .092); par(lp, MOUTH); tt = sphere('teeth', .02, (0, .147, Z - .082), (.95, .32, .28), TEETH, 24, 12); par(tt, MOUTH)

SH = {'R': Vector((.225, -.005, 1.285)), 'L': Vector((-.225, -.005, 1.285))}; SLV = {}; HN = {}
NS, NA = 13, 40
def sleeve(tag): o = rings('sleeve' + tag, [lambda a, i=i: (.08 * sin(a), .08 * cos(a), i * .05) for i in range(NS)], NA, DJ, 1); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006; SLV[tag] = o
FARM = {q: mesh('farm' + q, [(r_ * cos(2 * pi * j / 24), r_ * sin(2 * pi * j / 24), z_) for z_, r_ in ((0, .0290), (.25, .0315), (.6, .040), (1, .041)) for j in range(24)], [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(3) for j in range(24)], SKIN) for q in 'RL'}   # bare forearm inside the sleeve
def yhand(tag, pose, **k):
    n = tag + pose + str(k.get('bar', ''))
    if n not in HN: HN[n] = hand('hand' + n, tag, pose, **k); show(HN[n], False)
    return HN[n]
def arm(tag, W, fy, bz, pose, pole=(0, -.3, -1), wob=0, **k):
    "two-bone arm: wrist at world W, fingers along fy, back of the hand along bz; the sleeve is re-shaped every frame"
    for n, o in HN.items():
        if n[0] == tag: show(o, False)
    bpy.context.view_layer.update(); h = yhand(tag, pose, **k); show(h); W = Vector(W); S = BODY.matrix_world @ (SH[tag] - Vector((0, 0, .95))); place(h, W, fy, bz, 1.18 * KS); a, b = .29 * KS, .30 * KS; d = W - S; D = min(d.length, a + b - .004); u = d.normalized(); pl = Vector(pole); pl = (pl - u * pl.dot(u)).normalized(); x = (a * a - b * b + D * D) / (2 * D); El = S + u * x + pl * math.sqrt(max(0, a * a - x * x))
    p0 = W - Vector(fy).normalized() * .034 * KS; v_ = El - p0; fa = FARM[tag]; fa.location = p0; fa.rotation_euler = v_.to_track_quat('Z', 'Y').to_euler(); fa.scale = (KS, KS, v_.length); fa.hide_render = False
    Wc = W - Vector(fy).normalized() * .045 * KS; pts = []; rs = []
    for i in range(NS):
        t = i / (NS - 1); q = S.lerp(El, min(1, t * 2)) if t < .5 else El.lerp(Wc, t * 2 - 1); k_ = math.exp(-((t - .5) / .14) ** 2) * .32; q = q.lerp((S.lerp(El, .72) + El.lerp(Wc, .28)) / 2, k_); pts.append(q); rs.append(lerp(.088, .066, ease(t * 1.6)) - .012 * ease((t - .55) / .35) + .006 * (i == NS - 2) + .004 * (i == NS - 1))
    pts[0] = S.lerp(Vector((BODY.matrix_world.translation.x, BODY.matrix_world.translation.y, S.z)), .28); me = SLV[tag].data; inv = SLV[tag].matrix_world.inverted(); co = []; xa = None
    for i in range(NS):
        tg = (pts[min(i + 1, NS - 1)] - pts[max(i - 1, 0)]).normalized(); xa = (Vector((1, 0, 0)) if abs(tg.x) < .9 else Vector((0, 1, 0))) if xa is None else xa; xa = (xa - tg * xa.dot(tg)).normalized(); ya = tg.cross(xa); droop = .006 * ease((i / (NS - 1) - .6) / .4)
        for j in range(NA):
            an = 2 * pi * j / NA; r = KS * rs[i] * (1 + .045 * cos(5 * an + i * .5) + .02 * sin(3 * an + i + wob)); v = pts[i] + xa * r * sin(an) + ya * r * cos(an); dn = (v - pts[i]).normalized().z; v.z -= KS * droop * max(0, -dn); co += list(inv @ v)
    me.vertices.foreach_set('co', co); me.update()
for q in 'RL': sleeve(q)
if PIG or LONG:
    lg = [hE(.150 * sin(a) * (1 + .05 * k), -.030 + .135 * cos(a), .02 - .024 * k, .034 + .006 * sin(a * 9 + k * .4), .036, .040) for a in [rad(x) for x in range(95, 266, 9)] for k in range(12)] + [hE(.045 * i, .128 - .010 * i * i, .128 - .006 * i * i, .030, .024, .026) for i in (-2, -1, 0, 1, 2)]
    q = fuse('longhair', lg, .006, HAIR, 5); C.add_lumps(q, .012, 5, .018); par(q, HEAD)
    for s in ((-1, 1) if PIG else ()): par(fuse('pig', [hE(s * (.172 + .020 * i), .010 - .006 * i, .070 - .052 * i, .046 - .004 * i, .046 - .004 * i, .046) for i in range(5)], .006, HAIR, 4), HEAD); par(fuse('bow', [hE(s * .172 + q_ * .030, .030, .118, .026, .014, .020) for q_ in (-1, 1)] + [hE(s * .172, .034, .118, .012, .014, .012)], .004, PIG, 2), HEAD)

# ---- hair, ears, collar, buttons, badge, walkie-talkie
if SCARF:
    dg = lambda a: ((math.degrees(a) + 180) % 360) - 180
    sc_ = fuse('scarf', [hE(.152 * sin(a) * cos(b), -.018 + .160 * cos(a) * cos(b), .035 + .168 * sin(b), .036, .036, .034) for b in [rad(x) for x in (-62, -54, -46, -38, -30, -22, -14, -6, 2, 10, 18, 26, 34, 42, 50, 59, 68, 78, 88)] for a in [rad(x) for x in range(0, 360, 10)] if not (b < rad(42) and abs(dg(a)) < 52)] + [E(.118 * sin(a) * k, -.005 + .125 * cos(a) * k, z, .046, .046, .050) for z, k in ((1.475, .95), (1.452, 1.05), (1.43, 1.15), (1.405, 1.32), (1.38, 1.5), (1.357, 1.63), (1.335, 1.75)) for a in [rad(x) for x in range(0, 360, 10)]], .006, SCARF, 14); C.add_lumps(sc_, .010, 5, .03); par(sc_, NECK)
elif CAP:
    c_ = fuse('cap', [hE(.150 * sin(a) * cos(b), -.02 + .160 * cos(a) * cos(b), .085 + .135 * sin(b), .030, .030, .030) for b in [rad(x) for x in (4, 24, 44, 66, 88)] for a in [rad(x) for x in range(0, 360, 20)]], .006, CAPM, 8); par(c_, HEAD)
    par(rings('brim', [(lambda a, r=r, z=z: (r * sin(a), -.02 + r * 1.07 * cos(a), Z + z + .012 * sin(18 * a) * .15)) for r, z in ((.150, .070), (.176, .068), (.187, .088), (.187, .118), (.176, .138), (.150, .136))], 108, CAPM, 1), HEAD)
elif not BALD:
    hp = [hE(.148 * sin(a) * cos(b), -.02 + .158 * cos(a) * cos(b), .060 + .158 * sin(b), .030, .030, .026) for b in [rad(x) for x in (-44, -28, -10, 8, 28, 48, 68, 88)] for a in [rad(x) for x in range(0, 360, 20)] if not (b < rad(40) and abs(((math.degrees(a) + 180) % 360) - 180) < 68) and not (b < 0 and abs(((math.degrees(a) + 180) % 360) - 180) < 112) and not (b < rad(60) and abs(((math.degrees(a) + 180) % 360) - 180) < 30)]
    hr_ = fuse('hair', hp, .006, HAIR, 4); C.add_lumps(hr_, .016, 5, .018); par(hr_, HEAD)
if CAP: q = fuse('nape', [E(.128 * sin(a), -.02 - .138 * cos(a), Z + z, .026, .026, .026) for z in (.045, .015, -.02, -.05) for a in [x * .22 for x in range(-5, 6)]], .006, HAIR, 4); C.add_lumps(q, .010, 5, .014); par(q, HEAD)
er = None if SCARF else fuse('ears', [hE(s * .150, .0, .005, .016, .030, .042) for s in (-1, 1)] + [hE(s * .148, .004, -.035, .012, .016, .016) for s in (-1, 1)], .004, SKIN, 3); er and par(er, HEAD)
SCARF or par(rings('collar', [(lambda a, r=r, z=z: (r * 1.10 * sin(a), -.01 - r * cos(a), z + .02 * cos(a))) for r, z in ((.160, 1.375), (.130, 1.44), (.138, 1.478), (.166, 1.455), (.182, 1.415))], 40, DJ, 1, thick=.010), BODY)
for i in range(7): par(sphere(f'bt{i}', .012, (0, .215 + .009 * i, 1.28 - i * .085), (1, .6, 1), BTN, 16, 8), BODY)
par(rings('strip', [(lambda a, z=z, y=y: (.028 * sin(a), y + .006 * cos(a), z)) for z, y in ((1.34, .188), (1.25, .212), (1.1, .228), (.9, .250), (.6, .290))], 16, DJ, 1), BODY)
if BADGE: bd = badge(BADGE, .115, .052); bd.location = (-.115, .208, 1.215); bd.rotation_euler = (rad(4), 0, rad(24)); par(bd, BODY)
if RADIO:
    RD = empty('RD', (.125, .222, 1.205), BODY)
    for o in [rounded_box('rb', (.060, .036, .125), (0, 0, 0), .008, RB), cylinder('ant', .0055, .13, (.018, 0, .125), 12, BLACK), cylinder('kn', .008, .016, (-.014, 0, .070), 16, BTN), sphere('led', .0062, (.016, .018, .046), mat=LED, segs=12, rings=8)] + [rounded_box('gr', (.040, .004, .0045), (0, .0185, .024 - .011 * i), .001, BLACK) for i in range(5)]: o.parent = RD
    RD.rotation_euler = (rad(3), 0, rad(-24))
# ---- acting
def eyes(o=(1, 1), gaze=(0, 0), brow=0, tilt=0, pup=1.0):
    "o: lids right,left 0 shut 1 wide. gaze deg (his right+, up+). brow lift m, tilt worry(+)/angry(-) deg"
    o = (o, o) if not isinstance(o, tuple) else o
    for s, q in ((1, o[0]), (-1, o[1])): e = EY[s]; e['gaze'].rotation_euler = (rad(gaze[1]), 0, rad(-gaze[0])); e['up'].rotation_euler = (rad(lerp(-74, 50, q / 1.18)), 0, 0); e['lo'].rotation_euler = (rad(lerp(16, -46, q / 1.18)), 0, 0); e['brow'].location = Vector((s * .06, .15, .104 + brow)); e['brow'].rotation_euler = (0, rad(s * tilt), 0); e['pupil'].scale = (pup, .62 * pup, pup)
def mouth(w=.92, h=.1): MOUTH.scale = (w, 1, max(.08, h))
def body(root=(0, 0, 0), rz=0, lean=0, side=0, twist=0, bob=0): ROOT.location = root; ROOT.rotation_euler = (0, 0, rad(rz)); BODY.location = (0, 0, .95 + bob); BODY.rotation_euler = (rad(lean), rad(side), rad(twist))
def head(p=0, r=0, y=0): NECK.location = (0, -.01, .47); NECK.rotation_euler = (rad(p), rad(r), rad(y)); bpy.context.view_layer.update()
def PX(v): bpy.context.view_layer.update(); return ROOT.matrix_world @ Vector(v)
def D(v): return ROOT.rotation_euler.to_matrix() @ Vector(v)
def rest(tag, sw=0, f=0): s = 1 if tag == 'R' else -1; arm(tag, PX((s * .37, .07 + sw, .86)), D((s * .08, .25, -1)), D((s, .1, 0)), 'rest', D((s * .6, -1, -.2)), f * .1)
def vis(v=True):
    for o in [ROOT] + list(SLV.values()) + list(FARM.values()): show(o, v)
    if not v: [show(h, False) for h in HN.values()]
