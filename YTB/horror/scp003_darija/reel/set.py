"""SCP-003 Darija reel: the living board of hair, nails and shell, its cell, the man who holds it, the house. Metres. Table at the origin, front is -y, the cell door is in the back wall."""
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
def puppet(**k): g = dict(globals()); g.update(dict(BEARD=False, STACHE=False, CAP=False, BADGE=None, RADIO=False, CAPM=None, KS=1.0, PIG=None)); g.update(k); exec(PUP, g); return SimpleNamespace(**{q: g[q] for q in ('ROOT', 'BODY', 'HEAD', 'NECK', 'eyes', 'mouth', 'body', 'head', 'PX', 'D', 'rest', 'vis', 'arm', 'HN', 'yhand', 'SLV', 'FARM', 'SH')}, RD=g.get('RD'), WIND=g['WIND'])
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

# ------------------------------------------------ materials
def metal(nm, c, rough, m=.85, **k): q = clay(nm, c, rough=rough, sss=0, **k); q.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = m; return q
STEEL = metal('steel', (.30, .32, .34), .34, bump=.25, thumb=.2, scale=.12); CHIT = clay('chitin', (.060, .022, .010), rough=.22, sss=.05, bump=.45, thumb=.3, scale=.5, coat=.8); CHIT2 = clay('chitin2', (.13, .050, .018), rough=.25, sss=.08, bump=.4, thumb=.4, scale=.6, coat=.7); SHELL = clay('shell', (.022, .012, .010), rough=.18, sss=0, bump=.3, thumb=.2, scale=.5, coat=1)
NAILB = clay('nailb', (.56, .32, .22), rough=.26, sss=.18, bump=.16, thumb=.1, scale=.6, coat=.5); NAILD = clay('naild', (.42, .25, .13), rough=.32, sss=.1, bump=.2, scale=.6, coat=.4); HB = clay('hairb', (.020, .011, .008), rough=.34, bump=.2, sss=0, coat=.35); HBR = clay('hairr', (.085, .030, .012), rough=.36, bump=.2, sss=0, coat=.3); STONE = clay('stone', (.16, .155, .145), rough=.9, sss=0, bump=.9, thumb=.5, scale=.10, bumpdist=5)
TOO = clay('tooth', (.52, .43, .29), rough=.3, sss=.1, bump=.25, scale=.4, coat=.5); RUNE = emissive('rune', (.42, .86, 1.0), 1.2); BT = .872                                          # stone top, in the world
NTIP = clay('nailtip', (.60, .54, .40), rough=.3, sss=.1, bump=.15, scale=.6, coat=.4); NDIRT = clay('ndirt', (.10, .05, .03), rough=.8)
def nailme(nm, mat):
    nu, nv = 9, 13; V = []; 
    for j in range(nv):
        v = j / (nv - 1); w = min(1, math.sqrt(max(0, 1 - (1 - min(1, v / .38)) ** 2)) * .97 + .03) * (1 - .05 * v); e = .10 * (1 - 0) * (v > .8)
        for i in range(nu): u = 2 * i / (nu - 1) - 1; V.append((u * w, 2 * v - 1 - e * u * u * 1.6, (1 - (u * w) ** 2) ** .5 * .9 - .12 * (1 - v) ** 3))
    F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]; me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); [me.materials.append(m) for m in (mat, NTIP, NDIRT)]
    for p in me.polygons: p.use_smooth = True; j = p.index // (nu - 1); p.material_index = 1 if j >= 10 else 0
    return me
NME = [nailme('nm0', NAILB), nailme('nm1', NAILD)]
def nail(x, y, z, w, l, h, rot, par_, k=0):
    "w half width, l half length, tip along +Y"
    o = bpy.data.objects.new('nl', NME[k]); bpy.context.collection.objects.link(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .12; m.offset = -1; o.location = (x, y, z); o.scale = (w, l, h); o.rotation_euler = rot; o.parent = par_; return o
# ------------------------------------------------ the board on its stone
if 'board' in NEED:
    TAB = C.empty('TABLE'); put(rounded_box('top', (1.50, .98, .045), (0, 0, .7775), .012, STEEL, lumpy=.004), TAB); [put(rounded_box('leg', (.06, .06, .76), (sx * .68, sy * .42, .38), .01, STEEL), TAB) for sx in (-1, 1) for sy in (-1, 1)]; put(rounded_box('shf', (1.36, .84, .02), (0, 0, .25), .005, STEEL), TAB)
    BRD = C.empty('BOARD', (0, 0, BT)); st = rounded_box('stone', (.82, .60, .072), (0, 0, -.036), .018, STONE, lumpy=.010); put(st, BRD); r = random.Random(11)
    for i in range(54):                                                              # runes: little strokes cut into the rim, a pale light in them
        side = i % 2; x = lerp(-.375, .375, (i // 2 + .5) / 27); y = (-.272 if side == 0 else .272)
        for _ in range(r.randint(2, 3)): put(rounded_box('ru', (r.uniform(.012, .022), .0030, .003), (x + r.uniform(-.006, .006), y + r.uniform(-.010, .010), .0015), .001, RUNE, (0, 0, r.choice((0, pi / 2, pi / 4, -pi / 4)))), BRD)
    for i in range(16):
        for s in (-1, 1): put(rounded_box('ru', (.0030, r.uniform(.012, .022), .003), (s * .385 + r.uniform(-.006, .006), lerp(-.23, .23, (i + .5) / 16), .0015), .001, RUNE, (0, 0, r.choice((0, pi / 2, pi / 4)))), BRD)
    nx, ny = 190, 140; W2, H2 = .335, .235                                           # the plate: shell, in ridges, thick like a back
    X, Y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)); ed = np.clip(1 - np.maximum(np.abs(X) ** 7, 0) - np.abs(Y) ** 7, 0, 1) ** .35; h_ = ed * (.017 + .0035 * np.abs(np.sin(X * 11 + .6 * np.sin(Y * 5))) + .002 * np.sin(Y * 23 + X * 4)); mesh('plate', [(W2 * X[j, i] * (1 + .02 * sin(j * .3)), H2 * Y[j, i] * (1 + .03 * sin(i * .22)), h_[j, i]) for j in range(ny) for i in range(nx)], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)], CHIT2).parent = BRD
    def chip(x, y, w_, d_, h, n, two=True, mat=SHELL, rows=2):
        "a chip of shell; its legs are finger nails"
        e = C.empty('chip', (x, y, .018), BRD); put(rounded_box('c', (w_, d_, h), (0, 0, h / 2), .006, mat, lumpy=.003), e)
        for s in (-1, 1):
            for i in range(n):
                nail(lerp(-w_ / 2, w_ / 2, (i + .5) / n), s * (d_ / 2 + .008), .0035, w_ / n * .45, .0125, .0042, (rad(-16), 0, (0 if s > 0 else pi) + rad(r.uniform(-7, 7))), e, r.random() < .3)
            if two:
                m = max(3, int(n * d_ / w_))
                for i in range(m): nail(s * (w_ / 2 + .008), lerp(-d_ / 2, d_ / 2, (i + .5) / m), .0035, d_ / m * .45, .0125, .0042, (rad(-16), 0, -s * pi / 2 + rad(r.uniform(-7, 7))), e, r.random() < .3)
        return e
    CPU = chip(0, 0, .150, .140, .012, 9); [put(rounded_box('cr', (.118 - .03 * i, .108 - .03 * i, .0035), (0, 0, .0125 + .002 * i), .0015, CHIT), CPU) for i in range(3)]
    chip(-.235, .135, .10, .06, .014, 7); chip(-.235, .03, .07, .07, .012, 5); chip(.01, .165, .15, .045, .012, 11, False); chip(.02, -.165, .17, .045, .012, 12, False); chip(-.24, -.10, .085, .055, .013, 6)
    for k in range(4):                                                               # memory slots: rows of finger nails, one over the other
        for i in range(19): nail(.155 + .038 * k, -.155 + .0165 * i, .0255, .0135, .0165, .0055, (rad(24), 0, rad(r.uniform(-5, 5))), BRD, (i * 7 + k * 3) % 4 == 0)
    for i in range(26): a = r.choice(((-.135, .09), (-.13, -.10), (-.31, .0), (-.17, -.17), (.12, .185), (-.11, .19))); q = rounded_box('th', (.0105, .0085, .019), (a[0] + r.uniform(-.03, .03), a[1] + r.uniform(-.03, .03), .024), .0036, TOO, lumpy=.004); q.rotation_euler = (r.uniform(-.3, .3), r.uniform(-.3, .3), 0); put(q, BRD)   # capacitors: teeth
    n = 230; k = 26; P = np.zeros((n, k, 3))                                         # the lines of the circuit: hair laid flat, with square turns
    for i in range(n):
        x, y = r.uniform(-.31, .31), r.uniform(-.21, .21); dx, dy = r.choice(((1, 0), (-1, 0), (0, 1), (0, -1))); pts = []
        for j in range(k):
            if r.random() < .16: dx, dy = (dy, dx) if r.random() < .5 else (-dy, -dx)
            if abs(x + dx * .012) > .31 or abs(y + dy * .012) > .215: dx, dy = -dy, dx
            if abs(x + dx * .012) > .31 or abs(y + dy * .012) > .215: dx, dy = -dx, -dy
            x += dx * .012; y += dy * .012; pts.append((x, y, .0205 + .0012 * (i % 3) + .0006 * sin(j)))
        P[i] = pts
    TRC = Strands('traces', n, k, HBR, 5); TRC.set(P, np.full((n, k), .0011)); TRC.o.parent = BRD
    nT, kT = 420, 12; tb = []                                                        # loose hair that moves
    for i in range(nT):
        if i < 260: a = r.uniform(0, 2 * pi); q = (W2 * .97 * np.sign(cos(a)) * abs(cos(a)) ** .35, H2 * .97 * np.sign(sin(a)) * abs(sin(a)) ** .35, .010); d = (cos(a), sin(a), r.uniform(.35, 1.1)); l = r.uniform(.035, .085)
        else: c_ = r.choice(((-.135, .06), (-.14, -.05), (.115, .10), (.115, -.09), (-.30, .08), (-.08, -.20))); q = (c_[0] + r.gauss(0, .014), c_[1] + r.gauss(0, .014), .018); d = (r.gauss(0, .5), r.gauss(0, .5), 1); l = r.uniform(.03, .07)
        d = np.array(d) / np.linalg.norm(d); tb.append((*q, *d, l, r.uniform(0, 6.3), r.uniform(0, 6.3)))
    TB = np.array(tb); TUF = Strands('tufts', nT, kT, HB, 5); TUF.o.parent = BRD; TR = np.tile(taper(kT, .0013), (nT, 1)) * R_.uniform(.7, 1.4, (nT, 1)); uT = np.linspace(0, 1, kT)[None, :, None]; RL = C.area_light('runel', (0, 0, BT + .03), (0, 0, 3), 0, .5, (.42, .84, 1)); RL.visible_camera = False
def board(t, sp=1.0, amp_=1.0, rune=1.2, stand=0, breath=.03):
    "hair waves, plate breathes, runes flicker. stand = hair on end"
    w = amp_ * (.35 + .65 * uT) * uT; ph, p2 = TB[:, 7][:, None, None], TB[:, 8][:, None, None]; L_ = TB[:, 6][:, None, None]; D_ = TB[:, 3:6][:, None]; side = np.stack([-TB[:, 4], TB[:, 3], np.zeros(nT)], 1)[:, None]; P = TB[:, None, :3] + D_ * L_ * uT * (1 + .6 * stand) + np.array((0, 0, 1.))[None, None] * L_ * uT ** 1.5 * (.9 * stand - .25) + L_ * w * (side * .55 * np.sin(t * 2.3 * sp + ph - uT * 2.5) + np.array((.3, .2, .25))[None, None] * np.sin(t * 1.7 * sp + p2 - uT * 3)) * (1 - .6 * stand)
    TUF.set(P, TR); b = 1 + breath * sin(t * 2.2 * sp); BRD.scale = (1, 1, b); glow(RUNE, rune * (1 + .25 * sin(t * 9) * sin(t * 3.7)))

# ------------------------------------------------ the cell
if 'cell' in NEED:
    CON = clay('conc', (.070, .088, .092), rough=.8, sss=0, bump=.8, thumb=.4, scale=.03, bumpdist=14); PAN = clay('panel', (.095, .125, .125), rough=.6, sss=0, bump=.6, thumb=.4, scale=.04, bumpdist=10); YEL = clay('haz', (.50, .30, .02), rough=.7, scale=.1); PIPE = metal('pipe', (.24, .11, .05), .4, .6, bump=.5, scale=.08)
    for i in range(-4, 5):
        for j in range(-4, 6): rounded_box('fl', (.79, .79, .1), (i * .8, j * .8, -.05), .010, CON)
    for z in range(5):
        for i in range(-3, 4):
            if not (i == 2 and z < 3): rounded_box('wb', (.89, .12, .79), (i * .9, 3.06, .4 + z * .8), .035, PAN, lumpy=.01)
        for s in (-1, 1): [rounded_box('ws', (.12, .89, .79), (s * 2.95, j * .9, .4 + z * .8), .035, PAN, lumpy=.01) for j in range(-4, 4)]
    DOOR = C.empty('DOOR', (1.38, 3.0, 0)); put(rounded_box('dr', (.84, .10, 2.25), (.42, 0, 1.15), .03, STEEL, lumpy=.004), DOOR); [put(rounded_box('db', (.10, .06, .10), (x, -.06, z), .01, STEEL), DOOR) for x in (.10, .74) for z in (.2, .9, 1.5, 2.1)]; put(cylinder('dw', .13, .03, (.42, -.06, 1.72), 40, emissive('dwi', (1, .55, .22), 1.6), (pi / 2, 0, 0)), DOOR); put(rounded_box('dh', (.04, .08, .26), (.10, -.09, 1.12), .012, BTN), DOOR); rounded_box('dv', (.9, .05, 2.5), (1.8, 3.35, 1.2), .01, DARK); [rounded_box('df', s_, l_, .02, YEL) for s_, l_ in (((.09, .16, 2.4), (1.32, 2.98, 1.2)), ((.09, .16, 2.4), (2.28, 2.98, 1.2)), ((1.05, .16, .09), (1.8, 2.98, 2.38)))]
    for k, (x, z) in enumerate(((-2.2, 0), (-2.0, 0), (-.9, 0))): cylinder('pp', .045, 4, (x, 2.9, 2), 20, PIPE)
    for x0, z in ((-2.9, 2.62), (-2.9, 2.78)): cylinder('ph', .04, 5.6, (0, 2.9, z + .35), 20, PIPE, (0, pi / 2, 0))
    LMPS = []; BULB = [emissive('bulb%d' % i, (1, .16, .035), 5) for i in range(3)]
    for i in range(3):                                                               # three red heat lamps
        x = -.42 + .42 * i; e = C.empty('hl', (x, .06, 2.02)); put(cylinder('cd', .008, 2.2, (0, 0, 1.2), 10, BTN), e); put(rings('shade', [(lambda a, r=r_, z=z_: (r * sin(a), r * cos(a), z)) for r_, z_ in ((.030, .13), (.045, .10), (.055, .06), (.10, .01), (.145, -.055), (.150, -.065))], 48, STEEL, 1, thick=.006), e); put(sphere('bl', .058, (0, 0, -.005), (1, 1, 1.1), BULB[i], 32, 20), e); l = C.area_light('hll', (x, .06, 1.94), (x * .5, 0, .8), 30, .16, (1, .24, .08)); l.visible_camera = False; LMPS.append((e, l))
    CT = C.area_light('ctop', (-1.6, 1.4, 3.7), (0, .6, .9), 60, 1.4, (.42, .68, .95)); CBK = C.area_light('cback', (1.8, 2.5, 2.9), (.2, .6, 1.3), 40, .6, (.55, .78, 1))
def cell(f, lam=(1, 1, 1), cold=1.0, sway=.0):
    J = random.Random(f * 7)
    for i, (e, l) in enumerate(LMPS): k = lam[i] * (1 + J.uniform(-.04, .04)); glow(BULB[i], 9 * k + .02); l.data.energy = 17 * k; e.rotation_euler = (rad(sway * sin(f * .35 + i)), 0, 0)
    CT.data.energy = 60 * cold; CBK.data.energy = 40 * cold
if 'sign' in NEED:
    SG = C.empty('SIGN', (-.05, 2.97, 1.62)); put(rounded_box('sgb', (.86, .03, 1.07), (0, .018, 0), .012, STEEL, lumpy=.003), SG); put(picture('sign.png', .80, 1.0), SG); [put(sphere('sgs', .016, (x, -.004, z), (1, .5, 1), STEEL, 16, 10), SG) for x in (-.385, .385) for z in (-.485, .485)]
if 'dial' in NEED:
    DI = C.empty('DIAL', (-.02, -.36, .96)); put(cylinder('dib', .158, .07, (0, .037, 0), 72, BRASS, (pi / 2, 0, 0)), DI); q = picture('dial.png', .290, .290); me_ = q.data; cuv = [(.5 + .5 * sin(2 * pi * i / 64), .5 + .5 * cos(2 * pi * i / 64)) for i in range(64)]; m_ = me_.materials[0]; bpy.data.objects.remove(q); q = mesh('dpic', [(.290 * (u - .5), 0, .290 * (v - .5)) for u, v in cuv], [tuple(range(64))[::-1]], m_); uv_ = q.data.uv_layers.new(name='UVMap'); [setattr(uv_.data[l.index], 'uv', cuv[l.vertex_index]) for l in q.data.loops]; q.location.y = -.0005; put(q, DI)
    put(rings('dir', [(lambda a, r=r_, y=y_: (r * sin(a), y, r * cos(a))) for r_, y_ in ((.137, .0), (.140, -.018), (.152, -.022), (.160, -.006), (.160, .01))], 72, BRASS, 1), DI); NDL = C.empty('NDL', (0, -.010, 0), DI); put(fuse('nd', [E(0, 0, .105 * u, lerp(.0062, .0020, u), .0026, .006) for u in [i / 20 for i in range(-5, 21)]], .0016, clay('ndm', (.45, .03, .02), rough=.4), 2), NDL); put(sphere('ndc', .014, (0, -.002, 0), (1, .6, 1), BRASS, 24, 14), NDL); put(cylinder('dst', .022, .10, (0, .05, -.18), 20, BRASS), DI); DI.location.z = .8 + .2
def needle(v): NDL.rotation_euler = (0, rad(-130 + (v - 25) * 260 / 35), 0)

# ------------------------------------------------ it grows
if 'grow' in NEED:
    nG, kG = 620, 46; G = np.zeros((nG, kG, 3)); GR = np.zeros((nG, kG)); GD = np.zeros(nG); tz = .802
    for i in range(nG):
        a = R_.uniform(0, 2 * pi); fat = i < 60; x, y = .40 * np.sign(cos(a)) * abs(cos(a)) ** .4 * .8, .29 * np.sign(sin(a)) * abs(sin(a)) ** .4 * .8; h = math.atan2(y * 1.3, x) + R_.normal(0, .25); z = BT + .012; w = 0; l = R_.uniform(.012, .026) * (1 if fat else .9)
        for j in range(kG):
            G[i, j] = (x, y, z + (.010 if fat else .003)); w = w * .8 + R_.normal(0, .16); h += w; x += l * cos(h); y += l * sin(h); on = abs(x) < .41 and abs(y) < .30; tab = abs(x) < .75 and abs(y) < .49; tgt = BT if on else tz + .006 * (i % 4) * (not fat) if tab else .0; z = max(tgt, z - (.045 if tab or on else .05)) if z > tgt else tgt
        GR[i] = taper(kG, R_.uniform(.0055, .011) if fat else R_.uniform(.0011, .0026), .12); GD[i] = R_.uniform(0, .35)
    GA = Strands('growA', 60, kG, CHIT, 10); GB = Strands('growB', nG - 60, kG, HB, 5)
    def grow(g, t, wig=.006):
        q = np.clip((g * 1.35 - GD), 0, 1); P = cut(G, q); u = np.linspace(0, 1, kG)[None, :, None]; ph = np.arange(nG)[:, None, None] * 1.7; P = P + u ** 2 * wig * q[:, None, None] * np.concatenate([np.sin(t * 5 + ph), np.cos(t * 4.3 + ph), 1.2 * np.abs(np.sin(t * 6 + ph * 1.3))], 2); R = GR * np.minimum(1, q * 6)[:, None]; GA.set(P[:60], R[:60] * (1 + .25 * np.sin(np.arange(kG) * 1.3 - t * 6))); GB.set(P[60:], R[60:])
        for s in (GA, GB): s.o.hide_render = g <= 0
if 'tools' in NEED:                                                                  # a spanner made of slices: every slice goes as the hair reaches it
    SP = C.empty('SPAN', (.02, -.385, .815)); SPS = []; SPAN_L = .36
    def spw(x): a = abs(x); w = .0165 + .006 * a / .12; d = a - .150; return max(w if a < .15 else 0, math.sqrt(max(0, .041 ** 2 - d * d)))   # half width of the outline
    def spg(x): a = abs(x); return .0175 * math.sqrt(min(1, max(0, (a - .146) / .014)))                                                       # the open jaws
    NSP = 150
    for i in range(NSP):
        x0, x1 = (lerp(-.184, .184, (i + j) / NSP) for j in (0, 1)); xm = (x0 + x1) / 2
        for s in (-1, 1):
            vs = [(x - xm, s * y, z * (1 if y < w - 1e-6 or z < 0 else .72)) for x in (x0, x1) for z in (-.010, .010) for y, w in ((min(spg(x), spw(x)), spw(x)), (spw(x), spw(x)))]; me = bpy.data.meshes.new('sp'); me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)] if s > 0 else [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); me.materials.append(STEEL); q = bpy.data.objects.new('sp', me); bpy.context.scene.collection.objects.link(q); q.location = (xm, 0, 0); q.parent = SP; SPS.append((q, (xm + .184) / .368, 0))
    SP.rotation_euler = (0, 0, rad(6)); BITE = [sphere('bite', 1, (lerp(-.19, .21, R_.random()), -.385 + R_.normal(0, .022), .800), (R_.uniform(.010, .026), R_.uniform(.008, .018), .0035), DARK, 20, 10) for _ in range(26)]; CRB = [(rounded_box('cb', (.004, .004, .003), (0, 0, 0), .001, STEEL), R_.normal(0, 1, 3), R_.random()) for _ in range(40)]
    NUT = []
    for i, (x, y) in enumerate(((-.33, -.40), (.36, -.36), (.45, -.28))): e = C.empty('NUT', (x, y, .811)); put(cylinder('nt', .021, .018, (0, 0, 0), 6, STEEL), e); put(cylinder('nh', .011, .019, (0, 0, .0008), 20, DARK), e); e.rotation_euler = (0, 0, i); NUT.append(e)
    def eaten(k):
        "k 0..1: how much of the spanner is gone, from the right"
        for q, u, s in SPS: d = (1 - u) * .8 + .1 * abs(s); g = ease(seg(k, d, d + .16)); q.scale = (1 - g * .999, 1 - g * .9, 1 - g * .95); q.location.z = -.010 * g; q.hide_render = g > .97
        for o in BITE: u = (o.location.x + .18) / .36; o.hide_render = k < (1 - u) * .8 + .12
        for o, d, p_ in CRB: a = (k * 3 + p_) % 1; u = 1 - k / .8 - .05; o.hide_render = not (.02 < k < .9) or a > .8; o.location = (.02 + lerp(-.18, .18, max(0, u)) + d[0] * .018 * a, -.385 + d[1] * .02 * a, .815 + .05 * a - .07 * a * a + abs(d[2]) * .01); o.rotation_euler = (a * 9, a * 5, 0)
# ------------------------------------------------ people
COAT_A = clay('coat_a', (.055, .165, .095), rough=.45, sss=.03, bump=.22, thumb=.14, scale=.35, coat=.2); HA_ = clay('hair_a', (.045, .038, .034), rough=.7, bump=.6, thumb=.6, scale=.5); SCM = clay('scar', (.60, .24, .17), rough=.35, bump=.3, scale=.6, sss=.15); SCD = clay('scard', (.26, .07, .05), rough=.4)
def scar(h):
    "old scar across the back of the right hand, with the marks of five stitches"
    pts = [V3((-.028 + .054 * u, .006 + .074 * u + .006 * sin(u * 5), .0142 - .0035 * (2 * u - 1) ** 2)) for u in [i / 21 for i in range(22)]]; o = fuse('scar', [E(*p, .0058, .0058, .0036) for p in pts], .0013, SCM, 2); o.location = (0, 0, 0); o.parent = h
    for i in range(6): p = pts[2 + i * 3 + (i > 2)]; q = rounded_box('stc', (.024, .0032, .0034), p + V3((0, 0, .0020)), .0012, SCD, (0, 0, rad(-36))); q.parent = h
if 'adil' in NEED:
    AD = puppet(DJ=COAT_A, STACHE=True, BADGE='adil.png', RADIO=True, HAIR=HA_); yh_ = AD.yhand
    for p in ('press', 'rest', 'open', 'fear', 'touch', 'hold', 'clasp'):
        h = yh_('R', p); (None if CFG.get('noscar') else scar(h)); show(h, False)
def adil(root=(0, .74, 0), rz=180, lean=0, hd=(0, 0, 0), f=0, side=0, twist=0): AD.body(root, rz, lean, side, twist, .003 * sin(f * .24)); AD.head(*hd)
HNDP = V3((.0, .04, BT + .047))                                                     # palm of his right hand on the board
def hold(f, pose='press', j=(0, 0, 0), up=0.0, rest=True):
    "right hand flat on the middle of the board, fingers to the front"
    AD.arm('R', HNDP + V3((-.005, .075, .0 + up)) + V3(j), (.04, -1, -.10), (0, -.05, 1), pose, (-.7, .2, .5), f * .1)
    if rest: AD.rest('L', 0, f)
if 'rat' in NEED:
    src = open(os.path.join(H, '..', '..', 'scp002_darija', 'reel', 'set.py'), encoding='utf8').read(); a_ = src.index("if 'rat' in NEED:"); b_ = src.index("if 'monk' in NEED:")
    def hairs(nm, L, mat, r): s = Strands(nm, len(L), len(L[0]), mat, 4); s.set(np.array([[tuple(p) for p in q] for q in L]), np.full((len(L), len(L[0])), r)); return s.o
    exec(src[a_:b_]); RAT1 = (RAT, RBD, RHD, TL); exec(src[a_:b_].replace("RG = clay('rat', (.13, .115, .11), rough=.9, bump=.8, thumb=.8, scale=.7); PK = clay('pink', (.50, .20, .16), rough=.5);", "RG = CHIT2; PK = NAILB;")); assert RG is CHIT2; RAT2 = (RAT, RBD, RHD, TL)
if 'fur' in NEED:                                                                    # hair that closes round the rat, and round the shape that copies it
    nF, kF = 260, 22; FA = R_.uniform(0, 2 * pi, nF); FH_ = R_.uniform(0, 1, nF); FUR = Strands('fur', nF, kF, HB, 5)
    def furry(c, k, t, r0=.085):
        u = np.linspace(0, 1, kF)[None]; a = FA[:, None] + 1.1 * u * k + .1 * np.sin(t * 3 + FH_[:, None] * 9); rr = r0 * (1.15 - .75 * u ** 1.3 * k) * (1 + .15 * FH_[:, None]); z = (.02 + .13 * u * (.5 + .7 * FH_[:, None])) * k; P = np.stack([c[0] + rr * np.cos(a), c[1] + 1.35 * rr * np.sin(a), c[2] + z], 2); FUR.set(P, np.tile(taper(kF, .0016), (nF, 1)) * min(1, k * 4 + .01))
if 'climb' in NEED:                                                                  # hair that climbs his fingers and sleeve
    nC, kC = 300, 34; CA = R_.uniform(0, 1, (nC, 6)); CLB = Strands('climb', nC, kC, HB, 5)
    def climb(k, t, h, fl=1.45):
        "h: the hand object. Paths wind round the fingers and the back of the hand, toward the wrist and up the arm"
        bpy.context.view_layer.update(); M = np.array(h.matrix_world); P = np.zeros((nC, kC, 3)); u = np.linspace(0, 1, kC)
        for i in range(nC):
            a = CA[i]; F_ = int(a[0] * 5); ph = 2 * pi * a[1]; tw = 5 + 6 * a[2]
            if F_ < 4: x0, yl = (-.036, -.012, .012, .036)[F_], .150 - .014 * abs(F_ - 1.3); y = yl - (yl + .05 * a[3]) * u; r = .0125 + .0012 * np.sin(u * 9 + ph); w = np.clip((.072 - y) / .05, 0, 1); x = x0 * (1 + .22 * (1 - w)) + r * np.sin(ph + tw * u) * (1 + .4 * w); z = -.002 + np.abs(r * np.cos(ph + tw * u)) * 1.02 + .005 * w
            else: y = .06 - (.10 + .08 * a[3]) * u; r = .030; x = .044 * np.sin(ph) * (1 - .3 * u) + .006 * np.sin(tw * u + ph); z = np.full(kC, .0165) - .010 * np.abs(np.sin(ph)) ** 2
            P[i] = np.stack([x, y, z], 1)
        P = P @ M[:3, :3].T + M[:3, 3]; P0 = P[:, 0].copy(); P[:, 0, 2] = BT + .016; q = np.clip(k * 1.5 - .5 * CA[:, 4], 0, 1); P = cut(P, q); P[..., 2] += .0015 * np.sin(t * 4 + CA[:, 5:6] * 9) * np.linspace(0, 1, kC); CLB.set(P, np.tile(taper(kC, .0013, .3), (nC, 1)) * np.minimum(1, q * 5)[:, None]); CLB.o.hide_render = k <= 0

# ------------------------------------------------ the woman it builds: hair, with a face of finger nail
if 'woman' in NEED:
    nW, kW = 1500, 44; WA = R_.uniform(0, 1, (nW, 5)); WB = Strands('woman', nW, kW, HB, 5); nV, kV = 620, 30; VA = R_.uniform(0, 1, (nV, 5)); VEIL = Strands('veil', nV, kV, HB, 5); nX, kX = 240, 30; XA = R_.uniform(0, 1, (nX, 5)); AR = {s: Strands('warm%d' % s, nX, kX, HB, 5) for s in (-1, 1)}
    WH = C.empty('WHEAD'); o = fuse('wface', [E(0, 0, 0, .088, .070, .118), E(0, .030, -.045, .062, .050, .062), E(0, .060, .045, .070, .022, .030), E(0, .078, -.004, .012, .020, .030), E(0, .086, -.020, .016, .016, .012), E(-.045, .045, -.022, .026, .022, .024), E(.045, .045, -.022, .026, .022, .024), E(0, .052, -.100, .026, .024, .020)], .004, NAILB, 6); put(o, WH); WEY = []
    for s in (-1, 1): put(sphere('wso', .024, (s * .034, .058, .018), (1.05, .62, .82), DARK, 32, 20), WH); q = sphere('wgl', .0055, (s * .034, .0745, .016), mat=emissive('wg', (.5, .9, 1), 9), segs=16, rings=10); put(q, WH); WEY.append(q); [put(E(s * (.012 + .012 * i), .074 - .002 * i * i, .044 + .004 * i - .003 * i * i, .008, .005, .004), WH) for i in range(0)]
    WMO = C.empty('WMO', (0, .078, -.058), WH); put(sphere('wm', .024, (0, 0, 0), (1.5, .45, .55), DARK, 32, 20), WMO); WTT = [put(rounded_box('wt', (.0062, .006, .013), (-.0275 + .0068 * i, .006, s * (.0095 - .0011 * abs(i - 4) ** 1.3)), .002, TEETH), WMO) for i in range(9) for s in (-1, 1)]; WHN = {s: hand('wh%d' % s, 'R' if s > 0 else 'L', 'fear', NAILB, CHIT, thin=.78, long=1.55, claw=True) for s in (-1, 1)}
    def woman(f, t, base, head, look, k=1.0, hs=1.6, jaw=.5, hands=None, sway=.02, wide=1.0, hk=1.55, back=.10):
        "base: where she comes out. head: centre of her face. look: point she looks at. k: how much has grown"
        b = np.array(base, float); hd = np.array(head, float); u = np.linspace(0, 1, kW)[None]; L_ = WA[:, 0:1] * .0 + 1; a = 2 * pi * WA[:, 1:2] + 2.4 * u + .25 * np.sin(u * 7 + WA[:, 2:3] * 9 + t * 1.3); fw = (V3(look) - V3(head)); fw.z = 0; fw.normalize(); fw = np.array(fw); sd = np.array((-fw[1], fw[0], 0)); up = np.array((0, 0, 1.))
        sg_ = 1 if sd[0] > 0 else -1; cv = b + (hd - b) * (u[0][:, None] ** np.array((2.2, 2.2, 1.0))) + sway * np.sin(t * 1.6 + u[0][:, None] * 3) * sd - fw * .10 * np.sin(pi * u[0])[:, None] * 1.2; rad_ = np.interp(u[0], (0, .12, .34, .50, .70, .80, .86, .92, 1), (.20, .17, .27, .15, .25, .28, .10, .17, .16)) * wide; dp = np.interp(u[0], (0, .34, .5, .78, .86, .92, 1), (1, .8, .85, .55, .9, 1, 1)); ja = .55 + .5 * WA[:, 3:4]
        P = cv[None] + (rad_ * ja * np.cos(a))[..., None] * sd + (rad_ * dp * ja * np.sin(a))[..., None] * fw - fw * .05 * np.clip((u[..., None] - .86) / .1, 0, 1); q = np.clip(k * 1.25 - .25 * WA[:, 4], 0, 1); WB.set(cut(P, q), np.tile(taper(kW, .0052, .35), (nW, 1)))
        WH.location = head; d_ = (V3(look) - V3(head)).normalized(); WH.rotation_euler = orient(d_, (0, 0, 1)).to_euler(); WH.scale = (hs,) * 3; WMO.scale = (1, 1, .25 + 1.6 * jaw); show(WH, k > .9); M = np.array(WH.rotation_euler.to_matrix()) * hs
        v = np.linspace(0, 1, kV)[None]; az = (VA[:, 0:1] - .5) * 2 * pi; az = np.sign(az) * (.62 + (np.abs(az) / pi) * (pi - .62)); fall = np.clip(v - .28, 0, 1); th = np.clip(v / .30, 0, 1) * (pi / 2); rr = .105 * np.sin(th) * (1 + .10 * VA[:, 1:2]); X_ = rr * np.sin(az); Y_ = rr * np.cos(az) * .95 - .012; Z_ = .135 * np.cos(th) * (1 + .1 * VA[:, 1:2]); loc = np.stack([X_, Y_, Z_], 2) @ M.T + hd; loc = loc + fall[..., None] * (-up * (.55 + .55 * VA[:, 2:3, None]) * hs * .75) + (fall[..., None] * .05 * np.sin(t * 2 + VA[:, 3:4, None] * 9 + v[..., None] * 5)) * sd + np.sin(fall * 2)[..., None] * (.09 * np.sin(az)[..., None] * sd - .05 * fw); VEIL.set(cut(loc, np.full(nV, float(k > .9))), np.tile(taper(kV, .0046, .3), (nV, 1))); VEIL.o.hide_render = k <= .9
        for s in (-1, 1):
            A_ = AR[s]; h = WHN[s]; on = hands is not None and hands.get(s) is not None and k > .6; A_.o.hide_render = not on; show(h, on)
            if not on: continue
            W_, fy, bz = hands[s]; W_ = np.array(W_, float); i8 = int(.79 * (kW - 1)); S_ = cv[i8] + sd * s * .24 * wide * sg_ ; place(h, W_, fy, bz, hk); e_ = (S_ + W_) / 2 + sd * s * .22 * sg_ - up * .10; x_ = np.linspace(0, 1, kX)[None, :, None]; cc = S_ * (1 - x_) ** 2 + e_ * 2 * x_ * (1 - x_) + W_ * x_ ** 2; an = 2 * pi * XA[:, 0:1, None] + 4 * x_; rr = (hk / 1.55) * np.interp(x_[0, :, 0], (0, .5, .92, 1), (.085, .05, .032, .022))[None, :, None] * (.5 + .6 * XA[:, 1:2, None]); ax = W_ - S_; ax /= np.linalg.norm(ax); q1 = np.cross(ax, up); q1 /= np.linalg.norm(q1); q2 = np.cross(ax, q1); A_.set(cc + rr * (np.cos(an) * q1 + np.sin(an) * q2), np.tile(taper(kX, .0042, .5), (nX, 1)))
# ------------------------------------------------ the copy of his hand, and the man left inside
if 'copy' in NEED:
    CP = {p: hand('copy' + p, 'R', p, SKIN) for p in ('fear', 'rest', 'clasp', 'squeeze')}; CPA = mesh('cparm', [(r_ * cos(2 * pi * j / 24), r_ * sin(2 * pi * j / 24), z_) for z_, r_ in ((0, .0290), (.25, .0315), (.6, .040), (1, .041)) for j in range(24)], [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(3) for j in range(24)], SKIN); nN, kN = 160, 16; NA_ = R_.uniform(0, 1, (nN, 4)); NEST = Strands('nest', nN, kN, HB, 5)
    def copy(pose, W, fy, bz, root, t, s=1.18):
        for h in CP.values(): show(h, False)
        h = CP[pose]; show(h); place(h, W, fy, bz, s); p0 = V3(W) - V3(fy).normalized() * .03; v_ = V3(root) - p0; CPA.location = p0; CPA.rotation_euler = v_.to_track_quat('Z', 'Y').to_euler(); CPA.scale = (1, 1, max(.01, v_.length)); u = np.linspace(0, 1, kN)[None]; a = 2 * pi * NA_[:, :1] + 2.5 * u; rr = .075 - .034 * u; P = np.stack([root[0] + rr * np.cos(a), root[1] + rr * np.sin(a), BT + .012 + (.02 + .10 * NA_[:, 1:2]) * u ** 1.4 + .004 * np.sin(t * 5 + NA_[:, 2:3] * 9)], 2); NEST.set(P, np.tile(taper(kN, .0017), (nN, 1)))
if 'finger' in NEED:                                                                 # one finger of the man who is still in there
    FNG = hand('fing', 'R', 'press', SKIN); scar(FNG)
if 'sunk' in NEED:
    AS = puppet(DJ=COAT_A, STACHE=True, HAIR=HA_); SH_ = {p: hand('sunk' + p, 'R', p, SKIN) for p in ('fear', 'rest')}; [scar(h) for h in SH_.values()]; nS, kS = 760, 26; SA_ = R_.uniform(0, 1, (nS, 6)); SNK = Strands('sunkhair', nS, kS, HB, 5); FTH = [sphere('fn', 1, (0, 0, 0), (.010, .013, .0035), NAILB, 16, 10) for _ in range(90)]; FTA = R_.uniform(0, 1, (90, 4))
# ------------------------------------------------ washing his hands
if 'sink' in NEED:
    TIL = clay('tile', (.50, .47, .38), rough=.25, sss=.02, bump=.2, scale=.1, coat=.5); TILB = clay('tileb', (.02, .14, .17), rough=.25, bump=.2, scale=.1, coat=.5); CER = clay('ceram', (.62, .60, .54), rough=.18, sss=.05, bump=.12, scale=.12, coat=.7)
    for i in range(-7, 8):
        for j in range(0, 14): rounded_box('tl', (.116, .03, .116), (i * .12, .36, .62 + j * .12), .007, TILB if (i + j) % 2 and 3 <= j <= 4 else TIL, lumpy=.002)
    rounded_box('cnt', (1.8, .62, .06), (0, .05, .80), .02, CER); rings('basin', [(lambda a, r=r_, z=z_: (.33 * r * np.sign(sin(a)) * abs(sin(a)) ** .8, -.02 + .225 * r * np.sign(cos(a)) * abs(cos(a)) ** .8, z)) for r_, z_ in ((1.10, .832), (1.06, .848), (1.0, .845), (.95, .825), (.90, .76), (.78, .705), (.5, .69), (.06, .688))], 72, CER, 1); cylinder('drn', .028, .006, (0, -.02, .692), 32, BRASS)
    TAP = fuse('tap', capsule((0, .24, .83), (0, .24, 1.08), .022, .019, 16) + capsule((0, .24, 1.08), (0, .17, 1.15), .019, .018, 8) + capsule((0, .17, 1.15), (0, .05, 1.14), .018, .017, 10) + capsule((0, .05, 1.14), (0, .03, 1.10), .018, .019, 6) + [E(0, .24, .835, .04, .04, .014)], .0035, BRASS, 4); [fuse('kn', [E(s * .15 + .03 * cos(a), .24 + .03 * sin(a), .885, .014, .014, .012) for a in [i * pi / 2 for i in range(4)]] + capsule((s * .15, .24, .83), (s * .15, .24, .89), .018, .016, 6), .0035, BRASS, 3) for s in (-1, 1)]
    WAT = clay('water', (.45, .66, .74), rough=.06, sss=.4, bump=.05, coat=1); WAT.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = .55; nQ, kQ = 90, 20; QA = R_.uniform(0, 1, (nQ, 5)); WTR = Strands('wtr', nQ, kQ, WAT, 7); DRP = [sphere('dp', 1, mat=WAT, segs=14, rings=9) for _ in range(46)]
    def water(t, zs, c=(0, .025)):
        u = np.linspace(0, 1, kQ)[None]; a = 2 * pi * QA[:, :1] + 2 * u + t * 3; main = np.arange(nQ) < 40; P = np.zeros((nQ, kQ, 3)); rr = .0085 * QA[:, 1:2]; P[..., 0] = c[0] + rr * np.cos(a) + .0012 * np.sin(u * 20 - t * 30); P[..., 1] = c[1] + rr * np.sin(a); P[..., 2] = 1.09 - (1.09 - zs) * u; s2 = ~main; a2 = 2 * pi * QA[s2][:, :1]; d = (.02 + .09 * QA[s2][:, 2:3]) * u; P[s2, :, 0] = c[0] + d * np.cos(a2); P[s2, :, 1] = c[1] - .01 + d * np.sin(a2) * .8; P[s2, :, 2] = zs + .004 - np.clip(d - .035, 0, 1) * (1 + 14 * u) * .9 + .0015 * np.sin(t * 20 + a2 * 3); WTR.set(P, np.tile(np.where(main[:, None], .0034, .0030), (1, kQ)))
        for i, o in enumerate(DRP): q = R_2[i]; v = (t * 2.6 + q[0]) % 1; an = 2 * pi * q[1]; o.location = (c[0] + cos(an) * (.02 + .16 * v * q[2]), c[1] + sin(an) * (.02 + .13 * v * q[2]), zs + .09 * v * q[3] - .22 * v * v); s_ = .0022 + .0030 * q[4]; o.scale = (s_, s_, s_ * 1.3)
    R_2 = R_.uniform(0, 1, (60, 5))
# ------------------------------------------------ the house
if 'home' in NEED:
    WAL = clay('hwal', (.20, .12, .075), rough=.85, sss=0, bump=.5, thumb=.3, scale=.05, bumpdist=6); ZEL = [clay('z%d' % i, c, rough=.22, bump=.15, scale=.3, coat=.6) for i, c in enumerate(((.015, .13, .17), (.55, .50, .40), (.35, .10, .03), (.03, .18, .09)))]; FLR = clay('hflr', (.16, .060, .030), rough=.5, scale=.1, bump=.3); SED = clay('sedari', (.17, .016, .022), rough=.8, bump=.4, thumb=.3, scale=.3); SEDG = clay('sedg', (.40, .22, .045), rough=.5, scale=.4); WDH = clay('wdh', (.14, .06, .025), rough=.5, scale=.3, coat=.2)
    rounded_box('hw', (6, .1, 3.2), (0, 1.55, 1.6), .01, WAL); [rounded_box('hws', (.1, 5, 3.2), (s * 2.1, -.6, 1.6), .01, WAL) for s in (-1, 1)]; rounded_box('hf', (6, 7, .1), (0, -1.5, -.05), .01, FLR); rz_ = random.Random(5)
    for i in range(-17, 18):
        for j in range(8): q = rounded_box('zl', (.108, .02, .108), (i * .118, 1.492, .08 + j * .118), .006, ZEL[((i % 4) * (j % 4) + i + j) % 4 if (i + j) % 2 else 1], lumpy=.001); q.rotation_euler = (0, rad(45) if (i + j) % 2 and j % 2 else 0, 0)
    rounded_box('zb', (6, .035, .05), (0, 1.49, 1.05), .01, WDH); CPT = rounded_box('cpt', (3.0, 2.2, .02), (0, -.7, .01), .008, SED); [rounded_box('cps', (2.8, .05, .022), (0, -.7 + s * y_, .013), .006, SEDG) for s in (-1, 1) for y_ in (.98, .80)]; [rounded_box('cpd', (.16, .16, .022), (-1.2 + .4 * i, -.7, .013), .006, SEDG, (0, 0, pi / 4)) for i in range(7)]
    rounded_box('sb', (3.4, .78, .24), (0, 1.05, .14), .03, WDH); rounded_box('ss', (3.36, .80, .20), (0, 1.04, .35), .07, SED, lumpy=.01); [rounded_box('sc', (.78, .20, .40), (-1.24 + .83 * i, 1.35, .66), .08, (SEDG, SED)[i % 2], (rad(-10), 0, 0), lumpy=.01) for i in range(4)]
    HEA = []; GRID = emissive('grid', (1, .24, .05), 9)
    for x, y, rz in ((-.70, -.18, 32), (.72, -.20, -34), (.96, .42, -66)):          # three heaters, turned to him
        e = C.empty('HEAT', (x, y, .02)); put(rounded_box('hb', (.42, .22, .60), (0, .06, .32), .03, clay('hbd', (.30, .28, .24), rough=.4, scale=.2, coat=.3), lumpy=.004), e); put(rounded_box('hk', (.34, .02, .42), (0, -.05, .36), .008, DARK), e); [put(cylinder('hr', .016, .30, (0, -.072, .22 + .075 * i), 16, GRID, (0, pi / 2, 0)), e) for i in range(5)]; [put(cylinder('hg', .003, .44, (-.15 + .05 * i, -.095, .36), 8, STEEL), e) for i in range(7)]; e.rotation_euler = (0, 0, rad(rz)); l = C.area_light('hel', Q(e, (0, -.14, .42)), (0, .6, .8), 15, .32, (1, .33, .09)); l.visible_camera = False; HEA.append((e, l))
    FRM = C.empty('FRAME', (.62, 1.49, 1.72)); put(rounded_box('fr', (.44, .03, .54), (0, 0, 0), .012, SEDG), FRM); put(rounded_box('fr2', (.34, .03, .44), (0, -.006, 0), .004, clay('fbg', (.10, .14, .15), rough=.6)), FRM)
    WIN = C.empty('WIN', (-.62, 1.49, 1.82)); put(rounded_box('wf', (.62, .05, .80), (0, 0, 0), .015, WDH), WIN); put(rounded_box('wg', (.52, .05, .70), (0, -.008, 0), .004, emissive('wsk', (.03, .07, .20), .35)), WIN); [put(rounded_box('wb', s_, (0, -.03, 0), .005, WDH), WIN) for s_ in ((.03, .03, .72), (.54, .03, .03))]
    HLP = C.area_light('hlp', (.3, -.6, 2.7), (0, .6, .9), 26, .5, (1, .62, .32))
    BLK = clay('blank', (.10, .060, .045), rough=.95, bump=.8, thumb=.8, scale=.35)
    def seated(f, hd=(0, 0, 0), lean=0, x=0):
        "he sits on the sedari: body sunk into the seat, a blanket on his knees"
        AD.body((x, .93, -.50), 180, lean, 0, 0, .003 * sin(f * .22)); AD.head(*hd)
    LAP = fuse('lap', [q for s in (-1, 1) for q in capsule((s * .14, .86, .53), (s * .19, .42, .52), .135, .125, 9) + capsule((s * .19, .42, .50), (s * .23, .33, .06), .125, .15, 9)] + [E(0, .62, .54, .20, .26, .11), E(0, .38, .30, .22, .11, .34)], .016, BLK, 12)
if 'girl' in NEED:
    SKG = clay('sking', (.50, .27, .16), rough=.5, sss=.16, bump=.18, thumb=.1, scale=.33); SKGD = clay('skingd', (.42, .20, .12), rough=.55, scale=.33); GI = puppet(DJ=clay('dress', (.55, .16, .20), rough=.5, sss=.05, bump=.2, scale=.35), SKIN=SKG, SKIND=SKGD, HAIR=clay('hairg', (.035, .016, .010), rough=.6, bump=.5, thumb=.5, scale=.5), KS=.56, PIG=clay('bow', (.62, .36, .05), rough=.45))
    def girl(root, rz=0, hd=(0, 0, 0), lean=0, f=0): GI.ROOT.scale = (.56,) * 3; GI.body(root, rz, lean, 0, 0, .003 * sin(f * .3)); GI.HEAD.scale = (1.36,) * 3; GI.head(*hd)
if 'sleevehair' in NEED:
    nE, kE = 220, 26; EA = R_.uniform(0, 1, (nE, 5)); SLH = Strands('slh', nE, kE, HB, 5)
    def sleevehair(k, t, W, fy, bz):
        "hair slides out of his cuff, over the back of the hand"
        W, y_, z_ = V3(W), V3(fy).normalized(), V3(bz); z_ = (z_ - y_ * z_.dot(y_)).normalized(); x_ = y_.cross(z_); M = np.array((x_, y_, z_)); u = np.linspace(0, 1, kE)[None]; a = (EA[:, :1] - .5) * 3.0; yy = -.075 + (.10 + .13 * EA[:, 1:2]) * u; rr = .030 + .008 * EA[:, 2:3] + .003 * np.sin(u * 8 + t * 3 + EA[:, 3:4] * 9); w = np.clip((yy + .01) / .05, 0, 1); X_ = np.sin(a + .9 * np.sin(u * 4 + EA[:, 3:4] * 7 + t)) * (rr + .016 * w); Z_ = np.cos(a) * (rr * (1 - .42 * w)) + .004; P = np.stack([X_, yy, Z_], 2) * 1.18 @ M + np.array(W); q = np.clip(k * 1.4 - .4 * EA[:, 4], 0, 1); SLH.set(cut(P, q), np.tile(taper(kE, .0016, .3), (nE, 1)) * np.minimum(1, q * 5)[:, None]); SLH.o.hide_render = k <= 0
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
