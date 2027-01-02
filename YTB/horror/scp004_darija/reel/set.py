from types import SimpleNamespace
def glow(m, v): m.node_tree.nodes['Emission'].inputs[1].default_value = v
def badge(img, w_, h_):
    "small name plate with Darija writing, faces +Y"
    im = bpy.data.images.load(os.path.join(H, img)); m = bpy.data.materials.new('badge'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; L.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value = .5
    e = C.empty('BADGE'); b = rounded_box('bdb', (w_ * 1.06, .008, h_ * 1.12), (0, -.002, 0), .004, BTN); b.parent = e; o = mesh('bdp', [(w_ / 2, .0035, -h_ / 2), (-w_ / 2, .0035, -h_ / 2), (-w_ / 2, .0035, h_ / 2), (w_ / 2, .0035, h_ / 2)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(name='UVMap')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    o.parent = e; return e
BTN = clay('btn', (.05, .045, .04), rough=.4); RB = clay('walkie', (.045, .050, .045), rough=.5, scale=.4); LED = emissive('led', (1, .06, .02), 0); SILVER = clay('silver', (.62, .62, .60), rough=.22, sss=0, bump=.05); SILVER.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .9; GEM = clay('gem', (.01, .22, .10), rough=.08, bump=0, coat=1)
PUP = compile(open(os.path.join(H, 'puppet.py'), encoding='utf8').read(), 'puppet.py', 'exec')
def puppet(**k): g = dict(globals()); g.update(dict(BEARD=False, STACHE=False, CAP=False, BADGE=None, RADIO=False, CAPM=None, KS=1.0, PIG=None, FEM=False, LONG=False, SCARF=None, BALD=False)); g.update(k); exec(PUP, g); return SimpleNamespace(**{q: g[q] for q in ('ROOT', 'BODY', 'HEAD', 'NECK', 'eyes', 'mouth', 'body', 'head', 'PX', 'D', 'rest', 'vis', 'arm', 'HN', 'yhand', 'SLV', 'FARM', 'SH')}, RD=g.get('RD'), WIND=g['WIND'])
put = lambda o, e: (setattr(o, 'parent', e), o)[1]
Q = lambda o, v=(0, 0, 0): (bpy.context.view_layer.update(), o.matrix_world @ Vector(v))[1]
V3 = Vector
def picture(img, w_, h_, rough=.5):
    "flat picture facing -Y, centre at the origin"
    im = bpy.data.images.load(os.path.join(H, img)); m = bpy.data.materials.new('pic'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; L.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value = rough
    o = mesh('pic', [(-w_ / 2, 0, -h_ / 2), (w_ / 2, 0, -h_ / 2), (w_ / 2, 0, h_ / 2), (-w_ / 2, 0, h_ / 2)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(name='UVMap')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    return o
class Strands:
    "n tubes of k points, re-shaped every frame. P (n,k,3), R (n,k)"
    def __init__(s, nm, n, k, mat, sides=5):
        s.n, s.k, s.s = n, k, sides; j = np.arange(sides); F = np.array([[(a * sides + q, a * sides + (q + 1) % sides, (a + 1) * sides + (q + 1) % sides, (a + 1) * sides + q) for q in range(sides)] for a in range(k - 1)]).reshape(-1, 4); F = (F[None] + np.arange(n)[:, None, None] * k * sides).reshape(-1, 4)
        me = bpy.data.meshes.new(nm); me.vertices.add(n * k * sides); me.loops.add(len(F) * 4); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 4, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); s.o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(s.o); assign(s.o, mat); s.an = 2 * pi * j / sides
    def set(s, P, R):
        T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; ref = np.where(np.abs(T[..., 2:3]) < .9, np.array((0, 0, 1.)), np.array((1., 0, 0))); X = np.cross(T, ref); X /= np.linalg.norm(X, axis=2, keepdims=True) + 1e-9; Y = np.cross(T, X)
        co = P[:, :, None] + R[:, :, None, None] * (X[:, :, None] * np.cos(s.an)[None, None, :, None] + Y[:, :, None] * np.sin(s.an)[None, None, :, None]); s.o.data.vertices.foreach_set('co', co.astype(np.float32).ravel()); s.o.data.update()
def cut(P, g):
    "only the first g (0..1, one per strand) of every path, re-spaced over all its points"
    n, k, _ = P.shape; u = np.linspace(0, 1, k)[None] * np.clip(g, 0, 1)[:, None] * (k - 1); i = np.minimum(u.astype(int), k - 2); w = (u - i)[..., None]; r = np.arange(n)[:, None]; return P[r, i] * (1 - w) + P[r, i + 1] * w
taper = lambda k, r0, r1=.15: r0 * (1 - (1 - r1) * np.linspace(0, 1, k) ** 1.6)
R_ = np.random.default_rng(3)

def metal(nm, c, rough, m=.85, **k): q = clay(nm, c, rough=rough, sss=0, **k); q.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = m; return q
"""SCP-004 Darija reel: the dark room, the door with twelve keys, the grave, the people, the eye. Metres. Table at the origin, the camera usually sits on -y."""
for nm_, c_ in (('ph_kids.png', (150, 120, 90)), ('ph_yo.png', (120, 120, 120))):
    if not os.path.exists(os.path.join(H, nm_)): i_m = bpy.data.images.new('t', 64, 80); i_m.filepath_raw = os.path.join(H, nm_); i_m.file_format = 'PNG'; i_m.save()
WOODD = clay('woodd', (.085, .040, .020), rough=.8, sss=0, bump=.9, thumb=.07, scale=.10, bumpdist=8); RUST = metal('rust', (.20, .075, .028), .62, .6, bump=.8, thumb=.12, scale=.5, bumpdist=2); STEEL = metal('steel', (.30, .32, .34), .34, bump=.25, thumb=.2, scale=.12)
CON = clay('conc', (.115, .105, .092), rough=.85, sss=0, bump=.8, thumb=.4, scale=.03, bumpdist=14); YEL = clay('yel', (.78, .48, .03), rough=.6, sss=0, bump=.6, thumb=.4, scale=.05, bumpdist=6); VOID = clay('void', (.010, .010, .012), rough=.95, sss=0, bump=.2, scale=.02); CLO = clay('cloth', (.13, .125, .115), rough=.9, bump=.6, thumb=.5, scale=.08, bumpdist=6); MATT = clay('matt', (.28, .25, .20), rough=.9, bump=.5, thumb=.4, scale=.08, bumpdist=6)
PALE = clay('pale', (.40, .255, .185), rough=.55, sss=.14, bump=.22, thumb=.14, scale=.33); PALED = clay('paled', (.25, .14, .11), rough=.6, scale=.33); GREY = clay('greyh', (.33, .32, .30), rough=.7, bump=.6, thumb=.6, scale=.5); BRN = clay('brnh', (.060, .026, .012), rough=.65, bump=.6, thumb=.6, scale=.5); S2 = clay('skin2', (.52, .29, .18), rough=.55, sss=.14, bump=.22, thumb=.14, scale=.33); S2D = clay('skin2d', (.42, .215, .13), rough=.6, scale=.33); S3D = clay('skin3d', (.17, .075, .04), rough=.6, scale=.33); S3 = clay('skin3', (.22, .105, .055), rough=.55, sss=.1, bump=.22, thumb=.14, scale=.33)
def dj(nm, *c): return clay('dj' + nm, c, rough=.8, sss=.02, bump=.3, thumb=.2, scale=.35)
def lamp(x, y, z=2.45, up=14, i=0):
    "a hanging lamp: shade, bulb, light. returns (empty, bulb material, light)"
    e = C.empty('hl', (x, y, z)); b = emissive('bulb%d' % i, (1, .70, .38), 9); put(cylinder('cd', .009, up, (0, 0, up / 2 + .1), 8, BTN), e); put(rings('shade', [(lambda a, r=r_, z=z_: (r * sin(a), r * cos(a), z)) for r_, z_ in ((.030, .15), (.05, .12), (.07, .07), (.15, .0), (.21, -.06), (.215, -.07))], 48, RUST, 1, thick=.006), e); put(sphere('bl', .062, (0, 0, -.03), (1, 1, 1.15), b, 32, 20), e); l = C.area_light('hll', (x, y, z - .10), (x, y, 0), 60, .26, (1, .70, .40)); l.visible_camera = False; return e, b, l
def setlamp(L, k, j=0): e, b, l = L; k = k * (1 + j); glow(b, 14 * k + .01); l.data.energy = 40 * k
def keym(nm, seed, mat=None, s=1.0):
    "an old key: ring up, shaft down, teeth. 16 cm"
    r = random.Random(seed); n = 20; rr = r.uniform(.020, .027); P = [E(rr * cos(2 * pi * i / n) * r.choice((1, 1)), 0, rr * sin(2 * pi * i / n) * 1.1, .0062, .0062, .0062) for i in range(n)] + capsule((0, 0, -rr), (0, 0, -.125), .0068, .0060, 18) + [E(0, 0, -rr - .010, .011, .011, .006), E(0, 0, -.125, .0075, .0075, .006)]
    for z in (-.096, -.108, -.120)[:r.choice((2, 3))]: P += capsule((0, 0, z), (r.uniform(.016, .034), 0, z), .0055, .0052, 6)
    o = fuse(nm, P, .0022, mat or RUST, 2); e = C.empty(nm + 'e'); o.parent = e; e.scale = (s,) * 3; return e
def door(loc, wall=True):
    "old plank door, hinge on the left. returns the swinging part"
    x, y, z = loc; D_ = C.empty('DOOR', (x - .5, y, z)); r = random.Random(4)
    for i in range(6): put(rounded_box('pl', (.163, .055, 2.18 + r.uniform(-.02, .02)), (.084 + i * .166, r.uniform(-.006, .006), 1.10), .010, WOODD, lumpy=.006), D_)
    for zz in (.35, 1.1, 1.85): put(rounded_box('bn', (.96, .016, .085), (.50, -.036, zz), .006, RUST, lumpy=.003), D_); [put(sphere('rv', .015, (.06 + .176 * k, -.046, zz), (1, .6, 1), RUST, 14, 8), D_) for k in range(6)]
    put(rounded_box('lk', (.13, .022, .22), (.89, -.042, 1.10), .010, RUST, lumpy=.002), D_); put(cylinder('kh', .013, .006, (.89, -.054, 1.13), 20, DARK, (pi / 2, 0, 0)), D_); put(rounded_box('kh2', (.012, .006, .04), (.89, -.054, 1.108), .002, DARK), D_); hd = rings('hdl', [(lambda a, t=t_: (.89 + .016 * cos(a) * 1, -.075 - .016 * sin(a), 1.28 + t)) for t_ in (-.07, -.05, .05, .07)], 16, RUST, 1); put(hd, D_)
    for s, l in (((.12, .16, 2.36), (x - .575, y + .01, z + 1.16)), ((.12, .16, 2.36), (x + .575, y + .01, z + 1.16)), ((1.27, .16, .13), (x, y + .01, z + 2.29))): rounded_box('fr', s, l, .016, WOODD, lumpy=.008)
    return D_
FL = []; BEDF = []; BEDB = []; LMP = []; TBL = []
if 'isle' in NEED:
    r = random.Random(8); vo = rounded_box('void', (120, 120, .1), (0, 0, -.066), .001, VOID)
    for i in range(-5, 5):
        for j in range(-5, 5): q = rounded_box('fl', (.79, .79, .1), (i * .8 + .4, j * .8 + .4, -.05 - r.uniform(0, .006)), .012, CON)
    for s in (-1, 1): [rounded_box('yl', (.62, .11, .006), (-2.95 + .655 * k, s * 3.3, .002), .002, YEL) for k in range(10)]; [rounded_box('yl', (.11, .62, .006), (s * 3.3, -2.95 + .655 * k, .002), .002, YEL) for k in range(10)]
    for k, (x, y) in enumerate(((-2.1, 2.1), (0, 2.3), (2.1, 2.1), (-2.3, 0), (0, 0), (2.3, 0), (-2.1, -2.1), (0, -2.3), (2.1, -2.1))): LMP.append(lamp(x, y, 2.45 if k != 4 else 2.15, 14, k))
    def bed(x, y, s):
        L = [rounded_box('mt', (.78, 1.42, .14), (x, y, .46), .05, MATT, lumpy=.012), rounded_box('blk', (.82, .92, .07), (x, y - s * .24, .535), .03, CLO, lumpy=.014), rounded_box('pi', (.50, .28, .11), (x, y + s * .52, .57), .05, MATT, lumpy=.010)]
        for yy, h in ((y + s * .74, .95), (y - s * .74, .70)): L += [cylinder('bp', .019, h, (x + q * .38, yy, h / 2), 14, RUST) for q in (-1, 1)] + [cylinder('bh', .015, .76, (x, yy, h - .03), 12, RUST, (0, pi / 2, 0))] + [cylinder('bv', .008, h - .42, (x - .24 + .16 * m, yy, .40 + (h - .42) / 2), 8, RUST) for m in range(4)]
        return L
    for i in range(5): BEDB += bed(-2.4 + 1.2 * i, 2.45, 1); BEDF += bed(-2.4 + 1.2 * i, -2.45, -1)
    TBL += [rounded_box('tt', (3.5, .145, .05), (0, -.33 + .165 * k, .735), .010, WOODD, lumpy=.004) for k in range(5)] + [rounded_box('tg', (.09, .09, .71), (x, y, .355), .012, WOODD) for x in (-1.6, 1.6) for y in (-.32, .32)] + [rounded_box('bn', (3.4, .28, .05), (0, s * .86, .42), .012, WOODD, lumpy=.004) for s in (-1, 1)] + [rounded_box('bg', (.08, .22, .40), (x, s * .86, .20), .01, WOODD) for s in (-1, 1) for x in (-1.5, 0, 1.5)]
    TINM = metal('tin', (.50, .50, .47), .35, bump=.3, scale=.4); SOUP = clay('soup', (.30, .11, .03), rough=.25, coat=.4)
    SEAT = [(-1.4 + .70 * (i % 5), (.86 if i < 5 else -.86)) for i in range(10)]
    for i, (x, y) in enumerate(SEAT): pl = rings('pl', [(lambda a, r=r_, z=z_: (x + r * sin(a), y * .30 + r * cos(a), .762 + z)) for r_, z_ in ((.005, .002), (.07, .002), (.095, .018), (.112, .022))], 40, TINM, 1, thick=.003); TBL += [pl, sphere('sp', .072, (x, y * .30, .768), (1, 1, .14), SOUP, 24, 10)]
    TBL += [rings('pot', [(lambda a, r=r_, z=z_: (.35 + r * sin(a), .02 + r * cos(a), .762 + z)) for r_, z_ in ((.01, 0), (.13, 0), (.15, .03), (.15, .15), (.158, .16))], 40, RUST, 1, thick=.004), sphere('ps', .14, (.35, .02, .86), (1, 1, .2), SOUP, 24, 10)]
    ALT = [rounded_box('cr', (.62, .42, .80), (2.62, .95, .40), .015, WOODD, lumpy=.005)]; FRA = C.empty('FRA', (2.62, .98, 1.02)); [put(o, FRA) for o in (rounded_box('fr', (.33, .03, .41), (0, .018, 0), .010, BRASS), picture('ph_yo.png', .272, .35), rounded_box('rb', (.012, .012, .20), (.115, -.006, .135), .002, BLACK, (0, rad(45), 0)), rounded_box('rb', (.040, .010, .23), (.110, -.006, .135), .002, BLACK, (0, rad(-45), 0)))]; FRA.rotation_euler = (rad(-8), 0, 0); CAN = C.empty('CAN', (2.40, .84, .80)); WAX = clay('wax', (.75, .66, .48), rough=.4, sss=.4, scale=.5); put(cylinder('ca', .026, .13, (0, 0, .065), 24, WAX), CAN); put(cylinder('cb', .05, .012, (0, 0, .006), 24, TINM), CAN); FLM = put(sphere('flm', .013, (0, 0, .160), (1, 1, 2.1), emissive('flame', (1, .55, .16), 30), 20, 12), CAN); CL = C.point_light('cl', (2.40, .78, 1.0), 1.5, .02, (1, .55, .20)); ALT += [FRA, CAN]
def isle(f, lam=1.0, front=False, cold=.0, table=True, beds=True, alt=True):
    "lam: one number or a list of nine"
    J = random.Random(f * 7); lam = lam if isinstance(lam, (list, tuple)) else [lam] * 9
    for L, k in zip(LMP, lam): setlamp(L, k, J.uniform(-.03, .03))
    [show(o, front) for o in BEDF]; [show(o, beds) for o in BEDB]; [show(o, table) for o in TBL]; [show(o, alt) for o in ALT]; CL.data.energy = 1.5 * alt * (1 + J.uniform(-.2, .2)); FLM.scale = (1, 1, 2.1 * (1 + J.uniform(-.1, .1)))
# ------------------------------------------------ people
SPEC = {1: dict(DJ=dj('1', .20, .11, .05), STACHE=True), 2: dict(DJ=dj('2', .36, .07, .06), FEM=True, LONG=True, HAIR=BRN, SKIN=S2, SKIND=S2D), 3: dict(DJ=dj('3', .06, .14, .24), SKIN=S3, SKIND=S3D), 4: dict(DJ=dj('4', .42, .38, .30), BEARD=True, STACHE=True, HAIR=GREY), 5: dict(DJ=dj('5', .17, .06, .15), FEM=True, SCARF=dj('5s', .46, .40, .32), HAIR=GREY), 6: dict(DJ=dj('6', .30, .19, .04), CAP=True, CAPM=dj('6c', .10, .035, .03), SKIN=S2, SKIND=S2D), 7: dict(DJ=dj('7', .05, .17, .15), FEM=True, SCARF=dj('7s', .30, .045, .05)), 8: dict(DJ=dj('8', .11, .10, .09), BEARD=True, STACHE=True, HAIR=BRN, SKIN=S2, SKIND=S2D), 9: dict(DJ=dj('9', .055, .095, .045), FEM=True, LONG=True, HAIR=GREY), 10: dict(DJ=dj('10', .22, .20, .17), BALD=True, STACHE=True, HAIR=GREY)}
KSZ = {2: .95, 5: .91, 7: .94, 9: .98, 3: 1.02, 4: .97}
P = {}
for i in range(1, 11):
    if 'all' in NEED or f'p{i}' in NEED: P[i] = puppet(KS=KSZ.get(i, 1.0), **SPEC[i]); P[i].ROOT.scale = (KSZ.get(i, 1.0),) * 3; P[i].HEAD.scale = (1.07,) * 3; P[i].vis(False)
def man(A, f, root=(0, 0, 0), rz=180, hd=(0, 0, 0), lean=0, side=0, twist=0, eyes=(1, (0, 0)), m=.1, mw=.92, arms='rest', seed=0):
    A.vis(True); [show(h, False) for h in A.HN.values()]; A.body(root, rz, lean, side, twist, .003 * sin(f * .26 + seed)); A.head(*hd); A.eyes(*eyes); A.mouth(mw, m)
    if arms == 'rest': A.rest('R', 0, f); A.rest('L', 0, f)
    if arms == 'hug':                                                                # own arms crossed on the chest
        for s, t, z in ((1, 'R', 1.10), (-1, 'L', 1.17)): A.arm(t, A.PX((-s * .10, .31, z)), A.D((-s * .85, .10, .42)), A.D((0, 1, .1)), 'rest', A.D((s * .8, .1, -1)), f * .1)
def sit(A, f, i, hd=(10, 0, 0), eyes=(.8, (0, -10)), m=.1, eat=0, lean=6):
    "on the bench at seat i, hands on the table"
    x, y = SEAT[i]; A.vis(True); [show(h, False) for h in A.HN.values()]; A.body((x, y, -.50), 180 if y > 0 else 0, lean, 0, 0, .003 * sin(f * .26 + i)); A.head(*hd); A.eyes(*eyes); A.mouth(.92, m); s = -1 if y > 0 else 1
    for t, q in (('R', 1), ('L', -1)): u = eat * .05 * max(0, sin(f * .5 + i * 1.7)) * (q > 0); A.arm(t, (x + s * q * .155, y * .50 , .802 + u), (-s * q * .35, -.93 * (1 if y > 0 else -1), -.06), (0, 0, 1), 'rest', (s * q * .9, .2 * (1 if y > 0 else -1), -.5), f * .1)
def ghost(A):
    "he has no shadow"
    for o in [A.ROOT] + list(A.SLV.values()) + list(A.FARM.values()) + list(A.HN.values()):
        for q in [o] + list(o.children_recursive): q.visible_shadow = False
if 'yo' in NEED: YO = puppet(DJ=clay('djy', (.045, .095, .21), rough=.85, sss=.02, bump=.45, thumb=.3, scale=.35), BEARD=True, STACHE=True, SKIN=PALE, SKIND=PALED); YO.HEAD.scale = (1.05,) * 3; YO.vis(False)
def yo(f, *a, **k): man(YO, f, *a, **k); ghost(YO)
if 'kids' in NEED:
    SKG = clay('sking', (.50, .27, .16), rough=.5, sss=.16, bump=.18, thumb=.1, scale=.33); SKGD = clay('skingd', (.52, .285, .17), rough=.55, scale=.33); GI = puppet(DJ=dj('g', .42, .05, .05), SKIN=SKG, SKIND=SKGD, HAIR=BRN, KS=.58, PIG=clay('bow', (.62, .36, .05), rough=.45)); BO = puppet(DJ=dj('b', .05, .10, .22), SKIN=SKG, SKIND=SKGD, FEM=True, KS=.66)
    for q, s in ((GI, .58), (BO, .66)): q.ROOT.scale = (s,) * 3; q.HEAD.scale = (1.40 if q is GI else 1.52,) * 3
if 'agent' in NEED: AG = puppet(DJ=dj('ag', .016, .016, .020), CAP=True, CAPM=dj('agc', .014, .014, .018), BADGE=None); AG.vis(False)
# ------------------------------------------------ the photo, the torch
if 'photo' in NEED or 'yo' in NEED:
    PHO = C.empty('PHO'); [put(o, PHO) for o in (rounded_box('pc', (.118, .0016, .150), (0, .0010, 0), .0006, clay('card', (.72, .69, .60), rough=.5, bump=.05)), picture('ph_kids.png', .104, .134, .3))]; PHO.children[1].location.y = -.0006; show(PHO, False)
if 'torch' in NEED:
    TOR = C.empty('TOR'); [put(o, TOR) for o in (cylinder('tb', .019, .15, (0, 0, 0), 24, BTN, (pi / 2, 0, 0)), cylinder('th', .032, .05, (0, .095, 0), 32, STEEL, (pi / 2, 0, 0)))]; TLM = emissive('tl', (1, .92, .75), 40); put(cylinder('tg', .027, .004, (0, .121, 0), 32, TLM, (pi / 2, 0, 0)), TOR); sl = bpy.data.lights.new('spot', 'SPOT'); sl.spot_size = rad(44); sl.spot_blend = .6; sl.shadow_soft_size = .02; sl.color = (1, .90, .72); SPT = bpy.data.objects.new('spot', sl); bpy.context.collection.objects.link(SPT); SPT.parent = TOR; SPT.location = (0, .13, 0); SPT.rotation_euler = (rad(90), 0, 0)
# ------------------------------------------------ the factory and its door
if 'fac' in NEED:
    PAN = clay('panel', (.085, .100, .090), rough=.65, sss=0, bump=.7, thumb=.5, scale=.04, bumpdist=12); DR = door((0, 0, 0))
    for i in range(-5, 5):
        for j in range(-8, 1): rounded_box('fl', (.79, .79, .1), (i * .8 + .4, j * .8 - .1, -.05), .012, CON)
    for z in range(6):
        for i in range(-4, 5):
            if not (i == 0 and z < 3): rounded_box('wb', (.96, .12, .79) if i else (1.3, .12, .79), ((i + (.17 if i > 0 else -.17 if i < 0 else 0)) * .97, .10, .4 + z * .8), .03, PAN, lumpy=.012)
    rounded_box('bk', (14, .05, 9), (0, 3.0, 1.1), .01, emissive('blk0', (0, 0, 0), 0)); KB = C.empty('KB', (1.16, .02, 1.42)); put(rounded_box('kbd', (.62, .035, .86), (0, 0, 0), .012, WOODD, lumpy=.005), KB); KEYS = []
    for k in range(12): e = keym('key%d' % k, k + 3, [RUST, BRASS, RUST, STEEL][k % 4], 1.0); nl = put(cylinder('nl', .006, .05, (-.215 + .143 * (k % 4), -.035, .30 - .27 * (k // 4)), 10, STEEL, (pi / 2, 0, 0)), KB); e.parent = KB; e.location = (-.215 + .143 * (k % 4), -.045, .30 - .27 * (k // 4) - .020); KEYS.append(e)
    KL = keym('keylock', 9, BRASS, 1.0); KL.rotation_euler = (rad(-90), 0, 0); KL.location = (.39, -.16, 1.125); rubr = random.Random(2)
    for k in range(40): x_ = rubr.uniform(-3.6, 3.6); rounded_box('rb', tuple(rubr.uniform(.03, .13) for _ in range(3)), (x_, rubr.uniform(-.6, -.1) if abs(x_) > .8 else rubr.uniform(-2.5, -1.6), .03), .01, CON, (rubr.random(), rubr.random(), rubr.random() * 3))
if 'worker' in NEED:                                                                 # a clay man made of pieces
    ORG = dj('org', .62, .17, .02); MEAT = clay('meat', (.30, .018, .015), rough=.3, bump=.7, thumb=.7, scale=.5, coat=.5); WP = []
    def piece(nm, c, parts, mat, ends):
        e = C.empty(nm, c); o = fuse(nm + 'm', parts, .006, mat, 4); o.location = -V3(c); o.parent = e
        for p, r_ in ends: q = sphere('end', r_, V3(p) - V3(c), (1, 1, 1), MEAT, 20, 12); C.add_lumps(q, .012, 3, .02); q.parent = e
        WP.append((e, V3(c)))
    piece('wh', (0, 0, 1.60), [E(0, 0, 1.62, .125, .135, .145), *capsule((0, 0, 1.44), (0, 0, 1.55), .05, .055, 4)], SKIN, [((0, 0, 1.44), .050)]); WH = rings('hat', [(lambda a, r=r_, z=z_: (r * sin(a), r * 1.1 * cos(a), z)) for r_, z_ in ((.18, .088), (.155, .098), (.15, .15), (.11, .205), (.02, .23))], 40, YEL, 1, thick=.006); WH.parent = WP[0][0]
    for o in [sphere('we', .040, (s * .050, -.108, .018), (1, .8, 1.08), WHITE, 32, 20) for s in (-1, 1)] + [sphere('wp', .0125, (s * .046, -.140, .019), (1, .5, 1), BLACK, 20, 12) for s in (-1, 1)] + [sphere('wn', .027, (0, -.140, -.024), (1, 1.1, 1), SKIN, 24, 14), sphere('wm', .030, (0, -.122, -.075), (1, .35, .55), BLACK, 24, 14)] + [rounded_box('wb_', (.058, .020, .014), (s * .052, -.137, .070), .005, clay('wbr', (.05, .025, .012), rough=.7), (0, rad(-s * -16), 0)) for s in (-1, 1)]: o.parent = WP[0][0]
    piece('wt', (0, 0, 1.15), [E(0, 0, z, lerp(.165, .205, (z - .95) / .37), .125, .085) for z in [.94 + .009 * q for q in range(41)]], ORG, [((0, 0, 1.42), .055), ((.20, 0, 1.33), .05), ((-.20, 0, 1.33), .05), ((.09, 0, .88), .07), ((-.09, 0, .88), .07)])
    for s in (-1, 1): piece('wa', (s * .25, .10, 1.24), capsule((s * .23, 0, 1.33), (s * .27, .16, 1.14), .062, .052, 18), ORG, [((s * .23, 0, 1.33), .055), ((s * .27, .17, 1.13), .046)]); piece('wf', (s * .25, .28, 1.13), capsule((s * .27, .19, 1.13), (s * .24, .38, 1.14), .048, .036, 18) + [E(s * .235, .44, 1.14, .035, .055, .022)], ORG, [((s * .27, .18, 1.13), .044)]); piece('wl', (s * .10, 0, .68), capsule((s * .095, 0, .84), (s * .11, 0, .50), .088, .065, 24), ORG, [((s * .095, 0, .86), .078), ((s * .11, 0, .49), .058)]); piece('ws', (s * .11, 0, .25), capsule((s * .11, 0, .46), (s * .12, 0, .10), .064, .052, 24) + [E(s * .12, .05, .05, .055, .11, .045)], ORG, [((s * .11, 0, .47), .058)])
    WV = [V3((rubr.uniform(-1, 1), rubr.uniform(-1.5, -.6), rubr.uniform(-.2, 1.0))) for _ in WP]; WR = [V3((rubr.uniform(-5, 5), rubr.uniform(-5, 5), rubr.uniform(-5, 5))) for _ in WP]; BITS = [(sphere('bit', rubr.uniform(.012, .035), (0, 0, 9), (1, .8, 1.1), MEAT if k % 3 else ORG, 12, 8), V3((rubr.gauss(0, 1.1), rubr.uniform(-2.6, -.3), rubr.uniform(-.5, 1.8))), rubr.uniform(.6, 1.5)) for k in range(60)]
if 'brain' in NEED:
    BRA = C.empty('BRA'); rb = random.Random(6); PNK = clay('brain', (.56, .21, .20), rough=.3, sss=.3, bump=.3, thumb=.3, scale=.6, coat=.6); pts = []
    for s in (-1, 1):
        for k in range(9): h = Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), rb.uniform(-.2, 1))).normalized(); w_ = Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), rb.uniform(-1, 1))).cross(h).normalized(); [pts.append(E(s * .030 + .052 * (h * cos(u) + w_ * sin(u)).x * .8, .080 * (h * cos(u) + w_ * sin(u)).y, .05 + .055 * (h * cos(u) + w_ * sin(u)).z, .0125, .0125, .0125)) for u in [q * .17 for q in range(-9, 10)]]
        pts.append(E(s * .026, 0, .05, .046, .074, .052))
    put(fuse('brn', pts, .0032, PNK, 1), BRA); put(fuse('stem', capsule((0, 0, .02), (0, 0, -.12), .020, .012, 8), .004, PNK, 3), BRA); HOL = fuse('hole', [E(.085 * cos(a), .085 * sin(a), 0, .018, .018, .014) for a in [q * pi / 12 for q in range(24)]] , .004, SKIN, 2); HOD = sphere('hod', .085, (0, 0, .0), (1, 1, .12), MEAT if 'worker' in NEED else clay('mt', (.20, .012, .012), rough=.3, coat=.5), 30, 12); TEN_ = Strands('green', 14, 24, emissive('ten', (.30, 1, .22), 5), 6); TA = R_.uniform(0, 1, (14, 5))
if 'xdoor' in NEED:
    XD = door((0, 3.0, 0)); rounded_box('xb', (1.0, .02, 2.2), (0, 3.06, 1.1), .01, WOODD); CHM = metal('chain', (.36, .33, .30), .35, bump=.3, scale=.5)
    for a, b in (((-.62, 2.90, 1.95), (.62, 2.90, .45)), ((.62, 2.88, 1.95), (-.62, 2.88, .45)), ((-.64, 2.86, 1.20), (.64, 2.86, 1.20))):
        a, b = V3(a), V3(b); n = int((b - a).length / .066); ang = math.atan2((b - a).z, (b - a).x)
        for k in range(n + 1): p = a.lerp(b, k / n); q = rings('ln', [(lambda u, v=v_: ((.040 + .011 * cos(v)) * cos(u), (.011 * sin(v)), (.021 + .011 * cos(v)) * sin(u))) for v_ in [2 * pi * m / 8 for m in range(9)]], 20, CHM, 0); q.location = p; q.rotation_euler = (rad(80) * (k % 2) + rad(8), -ang, 0)
    PLK = C.empty('PLK', (0, 2.80, 1.16)); put(rounded_box('pb', (.19, .07, .17), (0, 0, -.10), .022, BRASS, lumpy=.003), PLK); put(fuse('psh', [E(.058 * cos(a), 0, .01 + .085 * sin(a), .015, .015, .015) for a in [q * pi / 16 for q in range(17)]] + [E(s * .058, 0, -.01, .015, .015, .02) for s in (-1, 1)], .004, STEEL, 2), PLK); put(cylinder('pk', .014, .01, (0, -.036, -.09), 20, DARK, (pi / 2, 0, 0)), PLK)
# ------------------------------------------------ the grave in the rain
if 'grave' in NEED:
    MUD = clay('mud', (.050, .036, .024), rough=.35, sss=0, bump=.9, thumb=.6, scale=.05, bumpdist=14, coat=.5); STN = clay('stone', (.20, .195, .185), rough=.75, sss=0, bump=.8, thumb=.5, scale=.10, bumpdist=6); rg = random.Random(3); n_ = 90
    gz = lambda x, y: .05 * sin(x * 1.3 + 1) * cos(y * 1.1) + .018 * sin(x * 5 + y * 3) + .012 * sin(x * 9 - y * 11) + .30 * math.exp(-((x - .0) / .42) ** 4 - ((y + .25) / .85) ** 4)
    gr = mesh('gnd', [(-9 + 18 * i / n_ / 1, -4 + 16 * j / n_, 0) for j in range(n_ + 1) for i in range(n_ + 1)], [(j * (n_ + 1) + i, j * (n_ + 1) + i + 1, (j + 1) * (n_ + 1) + i + 1, (j + 1) * (n_ + 1) + i) for j in range(n_) for i in range(n_)], MUD, 1); [setattr(v.co, 'z', gz(v.co.x, v.co.y)) for v in gr.data.vertices]
    def stone(x, y, s=1, rz=0, img=None, ti=0):
        e = C.empty('ST', (x, y, gz(x, y) - .05)); put(rounded_box('sb', (.74, .15, 1.0), (0, 0, .46), .05, STN, lumpy=.02), e); put(rings('sr', [(lambda a, q=q_, w=w_: (.37 * w * cos(a), q, .93 + .24 * w * max(0, sin(a)) - .05)) for q_, w_ in ((-.075, .0), (-.075, .93), (-.06, 1), (.06, 1), (.075, .93), (.075, 0))], 40, STN, 1), e)
        if img: o = picture(img, .60, .68, .8); o.location = (0, -.100, .54); o.parent = e; put(rounded_box('plq', (.66, .03, .74), (0, -.084, .54), .012, clay('mar', (.30, .29, .27), rough=.4, bump=.1, coat=.3)), e)
        e.scale = (s,) * 3; e.rotation_euler = (rad(ti), rad(ti * .6), rad(rz)); return e
    stone(0, .78, 1.0, 0, 'stone.png', -3); [stone(rg.uniform(-5, 5), 2.8 + k * .62, rg.uniform(.7, 1.0), rg.uniform(-20, 20), None, rg.uniform(-9, 9)) for k in range(13)]
    for k in range(46): a = rg.uniform(0, 2 * pi); x, y = .46 * cos(a), -.25 + .95 * sin(a); q = sphere('peb', rg.uniform(.035, .07), (x, y, gz(x, y) + .01), (1.2, 1, .7), STN, 16, 10, lumpy=.01, seed=k)
    LEAF = clay('leaf', (.05, .10, .03), rough=.6); FLO = clay('flo', (.62, .50, .46), rough=.5); [sphere('fw', .030, (-.12 + .06 * k + .022 * cos(m * 1.257), -.72 + .02 * (k % 3) + .022 * sin(m * 1.257), gz(-.1 + .05 * k, -.72) + .055), (.8, .8, .6), FLO if m < 5 else YEL, 12, 8) for k in range(5) for m in range(6)]; [fuse('lf', capsule((-.10 + .05 * k, -.72, gz(0, -.7) + .03), (-.02 + .012 * k, -1.06, gz(0, -1.0) + .05), .011, .008, 60), .004, LEAF, 1) for k in range(5)]
    UMB = C.empty('UMB'); UMM = clay('umm', (.016, .016, .020), rough=.35, coat=.4); put(rings('uc', [(lambda a, r=r_, z=z_: (r * sin(a) * (1 - .05 * abs(sin(4 * a)) * r * 1.5), r * cos(a) * (1 - .05 * abs(sin(4 * a)) * r * 1.5), z + .05 * abs(sin(4 * a)) * r)) for r_, z_ in ((.02, .30), (.20, .27), (.40, .18), (.56, .03), (.62, -.08))], 64, UMM, 1, thick=.006), UMB); put(cylinder('up', .009, .92, (0, 0, -.17), 12, STEEL), UMB); put(cylinder('ug', .017, .12, (0, 0, -.62), 14, WOOD), UMB)
    nR = 900; RA = R_.uniform(0, 1, (nR, 5)); RNM = emissive('rain', (.55, .68, .9), .55); RN = Strands('rain', nR, 2, RNM, 4); SPL = [sphere('spl', .012, (0, 0, 9), (1, 1, .5), RNM, 10, 6) for _ in range(70)]
    def rain(f):
        r = random.Random(f); ph = (RA[:, 2] + f * .37) % 1; x = -3 + 6 * RA[:, 0]; y = -2.2 + 7 * RA[:, 1]; z = 4.2 * (1 - ph); A = np.stack([x, y, z], 1); B_ = A + np.array((.05, .0, .24 + 0)) ; RN.set(np.stack([A, B_], 1), np.full((nR, 2), .0016) * (1 + .5 * RA[:, 3:4]))
        for o in SPL: x, y = r.uniform(-1.8, 1.8), r.uniform(-1.6, 2); o.location = (x, y, gz(x, y) + .012); s_ = r.uniform(.4, 1.3); o.scale = (s_ * 1.6, s_ * 1.6, s_ * .5)
if 'home' in NEED:
    WAL = clay('hwal', (.22, .14, .085), rough=.85, sss=0, bump=.5, thumb=.3, scale=.05, bumpdist=6); ZM = [clay('z%d' % i, c, rough=.22, bump=.15, scale=.3, coat=.6) for i, c in enumerate(((.015, .13, .17), (.55, .50, .40), (.35, .10, .03)))]
    for s in (-1, 1): rounded_box('hw', (2.4, .14, 3.2), (s * 1.75, 1.2, 1.6), .02, WAL); [rounded_box('zl', (.115, .02, .115), (s * (.68 + .122 * i), 1.12, .07 + .122 * j), .006, ZM[(i * j + i + j) % 3], lumpy=.001) for i in range(14) for j in range(8)]
    rounded_box('hw2', (1.2, .14, 1.0), (0, 1.2, 2.70), .02, WAL); rounded_box('hf', (6, 7, .1), (0, -1.5, -.05), .01, clay('hfl', (.18, .07, .035), rough=.5, scale=.1)); [rounded_box('df', s_, l_, .015, WOODD) for s_, l_ in (((.10, .20, 2.2), (-.58, 1.18, 1.1)), ((.10, .20, 2.2), (.58, 1.18, 1.1)), ((1.26, .20, .10), (0, 1.18, 2.22)))]; rounded_box('nt', (3, .1, 3), (0, 3.2, 1.5), .01, emissive('nght', (.02, .045, .10), 1.0)); rounded_box('nf', (3, 2, .1), (0, 2.3, -.05), .01, CON); LET = C.empty('LET'); [put(o, LET) for o in (rounded_box('lc', (.225, .003, .300), (0, .002, 0), .001, clay('pap', (.72, .69, .60), rough=.6, bump=.05)), picture('letter.png', .222, .296))]; LET.children[1].location.y = -.0005
# ------------------------------------------------ where the bodies are made
if 'shop' in NEED:
    PNL = clay('pnl', (.10, .125, .12), rough=.5, sss=0, bump=.5, thumb=.4, scale=.04, bumpdist=10); RAW = clay('raw', (.46, .255, .165), rough=.55, sss=.12, bump=.5, thumb=.12, scale=.25, bumpdist=2)
    for i in range(-4, 5):
        for j in range(-3, 9): rounded_box('fl', (.79, .79, .1), (i * .8, j * .8, -.05), .012, CON)
    for s in (-1, 1): [rounded_box('ws', (.12, .89, .79), (s * 2.3, j * .9, .4 + z * .8), .03, PNL, lumpy=.01) for j in range(-3, 8) for z in range(5)]
    [rounded_box('wb', (.89, .12, .79), (i * .9, 6.4, .4 + z * .8), .03, PNL, lumpy=.01) for i in range(-3, 4) for z in range(5)]; BOD = []
    for k in range(5):
        y = .15 + 1.15 * k; rounded_box('tb', (2.15, .78, .05), (0, y, .86), .012, STEEL, lumpy=.004); [cylinder('tl', .024, .84, (sx * .95, y + sy * .32, .42), 12, STEEL) for sx in (-1, 1) for sy in (-1, 1)]; z = .885
        pr = [E(-.80, y, z + .105, .125, .108, .118), E(-.86, y, z + .11, .10, .10, .11)] + capsule((-.70, y, z + .07), (-.60, y, z + .07), .052, .055, 5) + [E(-.44, y, z + .09, .17, .215, .105), E(-.24, y, z + .085, .16, .17, .095), E(-.06, y, z + .08, .14, .175, .092)] + [q for s in (-1, 1) for q in capsule((-.50, y + s * .235, z + .07), (-.22, y + s * .285, z + .055), .055, .044, 9) + capsule((-.22, y + s * .285, z + .055), (.04, y + s * .275, z + .05), .043, .032, 9) + [E(.10, y + s * .27, z + .035, .055, .036, .020)] + capsule((.02, y + s * .09, z + .075), (.42, y + s * .10, z + .065), .082, .056, 12) + capsule((.42, y + s * .10, z + .065), (.82, y + s * .10, z + .05), .055, .040, 12) + [E(.89, y + s * .10, z + .09, .040, .038, .085)]]
        if k < 2: pr += [E(-.80, y, z + .225, .030, .018, .020)]
        o = fuse('body%d' % k, pr, .0085, RAW, 6); C.add_lumps(o, .006, k, .05); BOD.append(o); TG = C.empty('tag', (.95, y + .1, z + .10)); put(rounded_box('tgc', (.004, .07, .11), (0, 0, -.06), .002, MATT), TG)
    EYS = [sphere('eh', .020, (-.845, .15 + s * .042, .885 + .212), (1, 1.25, .5), SKIND, 20, 12) for s in (-1, 1)]; SHA = hand('shand', 'R', 'pinch', SKIN); TOOL = fuse('tool', capsule((0, 0, 0), (0, 0, .17), .0045, .006, 40) + [E(0, 0, -.012, .009, .004, .016)], .0022, BRASS, 2); put(fuse('slv', capsule((0, -.05, 0), (0, -.62, .03), .047, .075, 50) + capsule((0, -.045, 0), (0, -.065, 0), .052, .052, 6), .006, dj('slv', .10, .13, .11), 4), SHA); LMS = [lamp(.0, .15 + 1.9 * k, 2.3, 4, k) for k in range(3)]
# ------------------------------------------------ the coffin: it stands up, the camera looks at it as if from above
if 'coffin' in NEED:
    EAR = clay('earth', (.045, .030, .018), rough=.9, sss=0, bump=.9, thumb=.7, scale=.06, bumpdist=14); SAT = clay('satin', (.50, .47, .40), rough=.5, bump=.5, thumb=.5, scale=.07, bumpdist=8); rc = random.Random(9); rounded_box('erw', (6, .2, 6), (0, .62, 1.0), .02, EAR, lumpy=.03); rounded_box('cb', (.98, .06, 2.4), (0, .40, .95), .03, SAT, lumpy=.03); [rounded_box('cs', (.05, .50, 2.5), (s * .50, .18, .95), .012, WOODD, lumpy=.006) for s in (-1, 1)]; rounded_box('ct', (1.05, .50, .05), (0, .18, 2.17), .012, WOODD); [sphere('cl', rc.uniform(.05, .16), (s * rc.uniform(.58, 1.3), rc.uniform(.05, .4), rc.uniform(.1, 2.5)), (1, .8, 1), EAR, 18, 12, lumpy=.03, seed=k) for k in range(60) for s in (rc.choice((-1, 1)),)]; fuse('pil', [E(.24 * (i / 4), .30, 1.70 + .05 * j, .09, .09, .10) for i in range(-4, 5) for j in range(-2, 3)], .012, SAT, 8); LID = C.empty('LID', (0, 0, 0)); [put(rounded_box('ld', (.245, .05, 2.5), (-.375 + .25 * k, -.27, .95), .01, WOODD, lumpy=.006), LID) for k in range(4)]; [put(rounded_box('ldb', (1.0, .03, .10), (0, -.31, z), .008, WOODD), LID) for z in (.4, 1.6)]; CLD = [(sphere('fd', rc.uniform(.005, .015), (0, 9, 0), (1, .8, 1), EAR, 10, 8), V3((rc.uniform(-.6, .6), 0, rc.uniform(.8, 2.1))), rc.random()) for _ in range(40)]
# ------------------------------------------------ what stands in the dark
if 'eye' in NEED:
    im_ = [bpy.data.images.load(os.path.join(H, n)) for n in ('eye.png', 'eyeg.png')]; EM = bpy.data.materials.new('eyem'); EM.use_nodes = True; N_s, L_s = EM.node_tree.nodes, EM.node_tree.links; pb = N_s['Principled BSDF']; t1, t2 = N_s.new('ShaderNodeTexImage'), N_s.new('ShaderNodeTexImage'); t1.image, t2.image = im_; im_[1].colorspace_settings.name = 'Non-Color'; L_s.new(t1.outputs[0], pb.inputs['Base Color']); L_s.new(t1.outputs[0], pb.inputs['Emission Color']); EG = N_s.new('ShaderNodeMath'); EG.operation = 'MULTIPLY_ADD'; EG.inputs[1].default_value = 3; EG.inputs[2].default_value = .12; L_s.new(t2.outputs[0], EG.inputs[0]); L_s.new(EG.outputs[0], pb.inputs['Emission Strength']); pb.inputs['Roughness'].default_value = .12; pb.inputs['Coat Weight'].default_value = 1
    BSK = clay('beast', (.040, .070, .030), rough=.45, sss=0, bump=1.0, thumb=1.0, scale=.012, bumpdist=110, coat=.35); BSL = clay('beastl', (.060, .085, .035), rough=.35, sss=0, bump=1.0, thumb=1.0, scale=.02, bumpdist=70, coat=.5)
    EYE = C.empty('EYE'); GZ = C.empty('GZ', (0, 0, 0), EYE); ba = sphere('ball', 1, (0, 0, 0), (1, 1, 1), EM, 128, 64); uv_ = ba.data.uv_layers.active or ba.data.uv_layers.new(name='UVMap')
    for l in ba.data.loops: v = ba.data.vertices[l.vertex_index].co; uv_.data[l.index].uv = (.5 + .5 * v.x, .5 + .5 * v.z)
    put(ba, GZ); PUPIL = put(sphere('pup', 1, (0, -.985, 0), (.10, .05, .50), emissive('pupb', (0, 0, 0), 0), 64, 32), GZ); LUP, LLO = C.empty('LUP', (0, 0, 0), EYE), C.empty('LLO', (0, 0, 0), EYE)
    for par_, sg in ((LUP, 1), (LLO, -1)):
        R = []                                                                       # a heavy wrinkled lid: half shell, with folds
        nv, nu = 26, 60; V = []
        for j in range(nv):
            b = (j / (nv - 1)) * pi * .62 - .02
            for i in range(nu): a = -pi * .56 + pi * 1.12 * i / (nu - 1); rr = 1.045 + .035 * (j == 0) + .030 * sin(j * 1.55 + .5 * sin(a * 3)) * min(1, j / 3) + .03 * (j / nv) * sin(a * 9 + j); V.append((rr * sin(a) * cos(b) , -rr * cos(a) * cos(b), sg * rr * sin(b)))
        o = mesh('lid', V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i)[::sg] for j in range(nv - 1) for i in range(nu - 1)], BSL, 1, thick=.05 * sg); put(o, par_)
    rb_ = random.Random(12); fc = [E(x, y, z, *s) for x, y, z, s in ((0, .55, 1.30, (1.7, .8, .55)), (0, .0, 1.45, (1.25, .50, .24)), (-1.45, .55, .2, (.7, .8, 1.3)), (1.45, .55, .2, (.7, .8, 1.3)), (0, .6, -1.35, (1.6, .8, .5)), (-.8, .25, -1.2, (.7, .5, .35)), (.8, .25, -1.2, (.7, .5, .35)), (0, 1.3, 0, (2.6, .8, 2.4)))] + [E(rb_.uniform(-2, 2), .35 + .2 * rb_.random(), rb_.choice((-1, 1)) * rb_.uniform(1.25, 1.9), *([rb_.uniform(.10, .30)] * 3)) for _ in range(46)]; fo = fuse('face_b', fc, .045, BSK, 4); C.add_lumps(fo, .09, 5, .22); put(fo, EYE); EGL = C.area_light('egl', (0, -1.5, 0), (0, -9, -4), 0, 1.6, (.35, 1, .22)); EGL.visible_camera = False
    def eye(loc, s, op, gz=(0, 0), slit=.10, g=3.0, f=1):
        "op 0 shut .. 1 wide. s = radius in metres"
        EYE.location = loc; EYE.scale = (s,) * 3; GZ.rotation_euler = (rad(-gz[1]), 0, rad(gz[0])); PUPIL.scale = (slit, .05, .50); LUP.rotation_euler = (rad(lerp(2, -42, op)), 0, 0); LLO.rotation_euler = (rad(lerp(-2, 30, op)), 0, 0); EG.inputs[1].default_value = g * min(1, op * 2); EG.inputs[2].default_value = .10 * min(1, op * 2)
if 'last' in NEED:
    rounded_box('void', (160, 160, .1), (0, 0, -.05), .001, clay('vfl', (.030, .031, .033), rough=.38, sss=0, bump=.5, scale=.01, bumpdist=20, coat=.3)); TTH = clay('fang', (.40, .37, .22), rough=.28, sss=.1, bump=.6, thumb=.5, scale=.03, bumpdist=30, coat=.6); rt_ = random.Random(4); GUM = clay('gum', (.05, .022, .020), rough=.25, bump=1, thumb=1, scale=.015, bumpdist=80, coat=.8); JUP, JLO = C.empty('JUP'), C.empty('JLO')
    for k in range(17):
        a = lerp(-1.05, 1.05, k / 16); x, y = 9.2 * sin(a), 15.5 - 6.3 * cos(a); big = 1.5 if k in (5, 11) else 1
        for J_, sg, z0, L0 in ((JUP, -1, 5.0, 2.3), (JLO, 1, .0, 1.7)): ln = L0 * big * rt_.uniform(.75, 1.1); o = fuse('th', capsule((x, y, z0), (x * .97 + rt_.uniform(-.1, .1), y - .25, z0 + sg * ln), .50, .06, 14), .045, TTH, 3); put(o, J_)
    for J_, z in ((JUP, 5.3), (JLO, -.1)): put(fuse('gm', [E(9.2 * sin(a), 15.7 - 6.3 * cos(a), z, .85, .8, .60) for a in [lerp(-1.2, 1.2, q / 40) for q in range(41)]], .11, GUM, 4), J_)
# ------------------------------------------------ world

# ------------------------------------------------ world, lights, camera
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.020, .030, .050, 1); bg.inputs[1].default_value = CFG.get('amb', .25)
KEY = C.area_light('key', (0, 0, 9), (0, 0, 0), 0, .7, (1, .62, .34)); RIM = C.area_light('rim', (0, 0, 9), (0, 0, 0), 0, .7, (.42, .60, 1)); FILL = C.area_light('fill', (0, 0, 9), (0, 0, 0), 0, 1.4, (1, .42, .30))
def lit(L_, loc, tgt, e, size=None, col=None):
    L_.location = loc; C.look_at(L_, Vector(tgt)); L_.data.energy = e
    if size: L_.data.size = size
    if col: L_.data.color = col
CAM = C.camera((0, -4, 1), (0, 0, 1), 35, 4, 4); CAM.data.sensor_fit = 'VERTICAL'; CAM.data.clip_end = 3000; CAM.data.clip_start = .01
def cam(loc, tgt, lens, fs=8, foc=None, shake=0, roll=0, f=0):
    r = random.Random(f * 13 + 5); loc, tgt = Vector(loc), Vector(tgt); d = (tgt - loc).length; tgt = tgt + Vector([r.uniform(-1, 1) * shake * d for _ in range(3)]); CAM.location = loc; C.look_at(CAM, tgt); CAM.rotation_euler.rotate_axis('Z', rad(roll)); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fs; CAM.data.dof.focus_distance = foc or d
