"""SCP-002 Darija reel: living room made of people, the ball of flesh around it, and the puppets. Metres. Hatch wall at y=0, window in the back wall at y=3.8."""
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
def puppet(**k): g = dict(globals()); g.update(dict(BEARD=False, STACHE=False, CAP=False, BADGE=None, RADIO=False, CAPM=None)); g.update(k); exec(PUP, g); return SimpleNamespace(**{q: g[q] for q in ('ROOT', 'BODY', 'HEAD', 'NECK', 'eyes', 'mouth', 'body', 'head', 'PX', 'D', 'rest', 'vis', 'arm', 'HN', 'yhand', 'SLV', 'FARM', 'SH')}, RD=g.get('RD'), WIND=g['WIND'])
COAT_H = clay('coat_h', (.62, .25, .025), rough=.42, sss=.03, bump=.22, thumb=.14, scale=.35, coat=.25); COAT_S = clay('coat_s', (.045, .17, .17), rough=.45, sss=.03, bump=.22, thumb=.14, scale=.35, coat=.2)
if 'ham' in NEED: HA = puppet(DJ=COAT_H, BEARD=True, STACHE=True, BADGE='hamza.png', RADIO=True, HAIR=clay('hair_h', (.020, .013, .010), rough=.7, bump=.6, thumb=.6, scale=.5))
if 'said' in NEED: SK2 = clay('skin2', (.52, .29, .175), rough=.55, sss=.14, bump=.22, thumb=.14, scale=.33); SA = puppet(DJ=COAT_S, SKIN=SK2, SKIND=clay('skin2d', (.42, .21, .125), rough=.6, scale=.33), CAP=True, CAPM=clay('cap', (.30, .045, .03), rough=.95, bump=.5, scale=.5), HAIR=clay('hair_s', (.05, .026, .014), rough=.7, bump=.6, thumb=.6, scale=.5))

# ------------------------------------------------ flesh
def flesh(name, c, vc, wet=.3, stripes=False, vs=2.2, sc_=1.0):
    "skin-like clay with soft veins. Value node 'vein' 0..1; stripes = old wallpaper on top"
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .62 - .25 * wet; p.inputs['Coat Weight'].default_value = wet; p.inputs['Coat Roughness'].default_value = .25; p.inputs['Subsurface Weight'].default_value = .10; p.inputs['Subsurface Radius'].default_value = (1, .3, .2); p.inputs['Subsurface Scale'].default_value = .03; tc = N.new('ShaderNodeTexCoord')
    def nz(s, d, r=.55): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s * sc_; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; L.new(tc.outputs['Object'], n.inputs['Vector']); return n
    def mth(op, a, b=None, c_=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, q in enumerate((a, b, c_)):
            if q is None: continue
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: L.new(q, n.inputs[i])
        return n.outputs[0]
    def mr(x, a, b, c_=0, d=1): n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [setattr(n.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b, c_, d))]; L.new(x, n.inputs[0]); return n.outputs[0]
    def mix(f_, a, b): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(f_, n.inputs['Factor']); [(L.new(q, n.inputs[k]) if not isinstance(q, tuple) else setattr(n.inputs[k], 'default_value', (*q, 1))) for k, q in (('A', a), ('B', b))]; return n.outputs['Result']
    big, fine, warp = nz(1.6, 3), nz(26, 6), nz(2.4, 3); wr = N.new('ShaderNodeVectorMath'); wr.operation = 'MULTIPLY_ADD'; wr.inputs[1].default_value = (.55 / sc_,) * 3; L.new(warp.outputs['Color'], wr.inputs[0]); L.new(tc.outputs['Object'], wr.inputs[2]); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = vs * sc_; L.new(wr.outputs[0], vo.inputs['Vector'])
    vq = N.new('ShaderNodeValue'); vq.name = 'vein'; vq.outputs[0].default_value = .5; v1 = mth('MULTIPLY', mr(vo.outputs['Distance'], .05, .0), mr(big.outputs['Fac'], .40, .60)); v_ = mth('MULTIPLY', v1, vq.outputs[0]); col = mix(big.outputs['Fac'], tuple(q * .72 for q in c), tuple(min(1, q * 1.28) for q in c)); h = mth('MULTIPLY_ADD', fine.outputs['Fac'], .25, v_)
    if stripes:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'u'; fr = mth('FRACT', mth('MULTIPLY', a.outputs['Fac'], 5.2)); st = mth('MULTIPLY', mr(fr, .44, .50), mr(fr, .99, .93)); col = mix(mth('MULTIPLY', st, .62), col, tuple(q * .48 for q in c)); thin = mth('MULTIPLY', mr(fr, .20, .215), mr(fr, .25, .235)); col = mix(mth('MULTIPLY', thin, .7), col, (.42, .24, .10))
    col = mix(mth('MULTIPLY', v_, .85), col, vc); L.new(col, p.inputs['Base Color']); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .02; L.new(h, b.inputs['Height']); L.new(b.outputs['Normal'], p.inputs['Normal']); return m
def vein(m, v): m.node_tree.nodes['vein'].outputs[0].default_value = v
class Skin:
    "a grid that breathes: base points + normals, moved every frame"
    def __init__(s, name, P, Nn, nu, nv, mat, u, keep=None, edge=None, seed=0):
        s.P, s.N = P, Nn; F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        if keep is not None: c = [P[list(f)].mean(0) for f in F]; F = [f for f, q in zip(F, c) if keep(q)]
        s.o = mesh(name, [tuple(q) for q in P], F, mat); a = s.o.data.attributes.new('u', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(u, np.float32)); s.e = np.ones(len(P)) if edge is None else edge; q = P * 1.7 + seed; s.lump = np.sin(q[:, 0] * 2.1 + 1.3 * np.sin(q[:, 2] * 1.3)) * np.sin(q[:, 2] * 2.7 + q[:, 1]) * .6 + np.sin(q[:, 1] * 2.9 + q[:, 0] * 1.1) * .4; s.ph = P @ np.array([.9, 1.1, -.7]); s.bumps = []
    def breathe(s, t, amp=.02, lump=.03, sp=1.5):
        d = s.lump * lump + amp * (.5 + .5 * np.sin(t * sp + s.ph)) * (1 + .5 * s.lump)
        for c, r, h in s.bumps: d = d + h * np.exp(-((s.P - np.array(c)) ** 2).sum(1) / r ** 2)
        s.o.data.vertices.foreach_set('co', (s.P + s.N * (d * s.e)[:, None]).ravel()); s.o.data.update()
RW, RD_, RH = 1.9, 3.8, 2.6; HC = (0, 1.08); HR = .80; WX0, WX1, WZ0, WZ1 = -.78, .22, 1.0, 2.0
SK = []
if 'room' in NEED:
    WALL = flesh('wallp', (.34, .125, .10), (.15, .012, .018), .18, True); CEIL = flesh('ceil', (.24, .085, .07), (.13, .012, .018), .3); NODOOR = CFG.get('nodoor', False)
    def wall(nm, org, U, V, n, lu, lv, mat, keep=None, seed=0):
        nu, nv = int(lu * 34), int(lv * 34); q = np.array([(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]); P = np.array(org) + q[:, :1] * lu * np.array(U) + q[:, 1:] * lv * np.array(V); e = np.minimum(1, np.minimum(np.minimum(q[:, 0], 1 - q[:, 0]) * lu, np.minimum(q[:, 1], 1 - q[:, 1]) * lv) / .25) ** .7; w_ = Skin(nm, P, np.tile(np.array(n, float), (len(P), 1)), nu, nv, mat, q[:, 0] * lu, keep, e, seed); SK.append(w_); return w_
    hk = None if NODOOR else (lambda q: math.hypot(q[0] - HC[0], q[2] - HC[1]) > HR + .02); wk = lambda q: not (WX0 < q[0] < WX1 and WZ0 < q[2] < WZ1)
    WF = wall('wF', (-RW, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 2 * RW, RH, WALL, hk, 1); WB = wall('wB', (-RW, RD_, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), 2 * RW, RH, WALL, wk, 2); WL = wall('wL', (-RW, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), RD_, RH, WALL, None, 3); WR = wall('wR', (RW, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), RD_, RH, WALL, None, 4); WC = wall('wC', (-RW, 0, RH), (1, 0, 0), (0, 1, 0), (0, 0, -1), 2 * RW, RD_, CEIL, None, 5)
    FLW = clay('plank', (.105, .048, .024), rough=.55, sss=.02, bump=.5, thumb=.2, scale=.08, coat=.08); r_ = random.Random(3)
    for i in range(14): rounded_box('plk', (2 * RW / 14 - .008, RD_ + .1, .06), (-RW + (i + .5) * 2 * RW / 14, RD_ / 2, -.03 + r_.uniform(-.003, .003)), .010, FLW)
    TO = clay('tooth', (.50, .42, .30), rough=.35, bump=.2, scale=.15, coat=.3)
    for i in range(38):                                                                              # skirting board: a row of teeth
        x = -RW + (i + .5) * .1
        if abs(x) > .62 or NODOOR: rounded_box('sk', (.088, .05, .13), (x, .03, .06), .020, TO)
        rounded_box('sk', (.088, .05, .13), (x, RD_ - .03, .06), .020, TO)
        for s in (-1, 1): rounded_box('sk', (.05, .088, .13), (s * (RW - .03), (i + .5) * .1, .06), .020, TO)
    WDF = clay('wframe', (.17, .085, .04), rough=.5, scale=.3); cx, cz = (WX0 + WX1) / 2, (WZ0 + WZ1) / 2
    for o in [((1.14, .10, .09), (cx, RD_ - .03, WZ0 - .02)), ((1.14, .10, .09), (cx, RD_ - .03, WZ1 + .02)), ((.09, .10, 1.10), (WX0 - .02, RD_ - .03, cz)), ((.09, .10, 1.10), (WX1 + .02, RD_ - .03, cz)), ((.035, .05, .26), (cx, RD_ - .01, WZ0 + .13)), ((1.0, .05, .035), (cx, RD_ - .01, WZ0 + .27)), ((1.24, .20, .05), (cx, RD_ - .08, WZ0 - .08))]: rounded_box('wfr', o[0], o[1], .014, WDF)
    CURT = flesh('curtain', (.40, .07, .05), (.16, .01, .02), .1, vs=5); CUR = []
    for s, xa, xb in ((-1, WX0 - .30, WX0 + .16), (1, WX1 - .16, WX1 + .30)):
        nu, nv = 70, 50; q = [(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; o = mesh('curt', [(lerp(xa, xb, a), RD_ - .15 + .028 * sin(a * 34 + 1.5 * sin(b * 3)) * (.5 + .5 * b), lerp(WZ1 + .16, .62, b)) for a, b in q], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], CURT, 1, .01); CUR.append(o)
    BONE = clay('bone', (.62, .53, .38), rough=.42, sss=.10, bump=.35, thumb=.2, scale=.25, coat=.12); BOND = clay('boned', (.44, .35, .23), rough=.55, sss=.08, bump=.4, scale=.3); o = cylinder('rod', .016, 1.75, (cx, RD_ - .14, WZ1 + .18), 20, BONE, (0, rad(90), 0))
    for s in (-1, 1): [sphere('rk', .030, (cx + s * .88, RD_ - .14 + q, WZ1 + .18), mat=BONE, segs=20, rings=12) for q in (-.02, .02)]
    GLASSM = bpy.data.materials.new('glass'); GLASSM.use_nodes = True; N, L = GLASSM.node_tree.nodes, GLASSM.node_tree.links; N.remove(N['Principled BSDF']); a_, b_, x_ = N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeBsdfGlossy'), N.new('ShaderNodeMixShader'); b_.inputs['Roughness'].default_value = .06; a_.inputs[0].default_value = (.92, .97, 1, 1); x_.inputs[0].default_value = .05; L.new(a_.outputs[0], x_.inputs[1]); L.new(b_.outputs[0], x_.inputs[2]); L.new(x_.outputs[0], N['Material Output'].inputs[0])
    GLS = mesh('glass', [(WX0, RD_ + .02, WZ0), (WX1, RD_ + .02, WZ0), (WX1, RD_ + .02, WZ1), (WX0, RD_ + .02, WZ1)], [(0, 1, 2, 3)], GLASSM); GLS.visible_shadow = False
    WSKY = emissive('wsky', (.030, .075, .19), .55); mesh('wsky', [(-4, 6.4, -1), (4, 6.4, -1), (4, 6.4, 4), (-4, 6.4, 4)], [(0, 1, 2, 3)], WSKY).visible_shadow = False
    WMOON = C.area_light('wmoon', (-1.2, 5.2, 3.0), (.2, 2.2, .4), 90, .8, (.40, .58, 1)); WMOON.visible_camera = False
    LIP = mesh('lip', [((HR + .035 + (.10 + .018 * sin(7 * a)) * cos(b)) * sin(a), .035 + .085 * sin(b), HC[1] + (HR + .035 + (.10 + .018 * sin(7 * a)) * cos(b)) * cos(a)) for a in [2 * pi * i / 120 for i in range(120)] for b in [2 * pi * j / 14 for j in range(14)]], [(i * 14 + j, ((i + 1) % 120) * 14 + j, ((i + 1) % 120) * 14 + (j + 1) % 14, i * 14 + (j + 1) % 14) for i in range(120) for j in range(14)], CEIL, 1) if not NODOOR else None
    if not NODOOR and 'ball' not in NEED: rings('tunnel', [(lambda a, y=y, r=r: (HC[0] + r * (1 + .03 * cos(7 * a + y * 6)) * sin(a), y, HC[1] + r * (1 + .03 * cos(7 * a + y * 6)) * cos(a))) for y, r in ((-.8, HR), (-.5, HR - .03), (-.2, HR - .02), (.03, HR + .02))], 72, CEIL, 1); sphere('plug', 1, (HC[0], -.72, HC[1]), (HR * 1.05, .10, HR * 1.05), clay('plug', (.05, .045, .042), rough=.5, scale=.12), 48, 20)
    if not NODOOR:                                                                                   # a night garden that is not there
        for o in bpy.data.objects:
            if o.name.startswith('wsky'): o.location.y = -2.05; o.scale = (.42, 1, .8)
        glowm = emissive('wmn', (.95, .88, .70), 1.5); q = sphere('wmn', .15, (-.53, 4.30, 1.83), (1, .2, 1), glowm); q.visible_shadow = False; TRE = clay('treb', (.004, .006, .012), rough=1); T_ = capsule((.12, 4.22, .6), (.06, 4.22, 1.35), .05, .035, 40)
        for p_, q_, a_, b_ in (((.06, 1.35), (-.16, 1.66), .032, .016), ((.06, 1.35), (.16, 1.72), .030, .015), ((-.05, 1.50), (-.30, 1.58), .018, .008), ((-.16, 1.66), (-.20, 1.88), .015, .006), ((-.16, 1.66), (-.36, 1.76), .012, .005), ((.16, 1.72), (.08, 1.95), .014, .006), ((.16, 1.72), (.30, 1.90), .013, .005), ((.11, 1.52), (.28, 1.60), .014, .006)): T_ += capsule((p_[0], 4.22, p_[1]), (q_[0], 4.22, q_[1]), a_, b_, 44)
        fuse('wtree', T_, .004, TRE, 1).visible_shadow = False; mesh('whill', [(-1.4 + i * .1, 4.26, z) for i in range(29) for z in (.2, 1.16 + .07 * sin(i * .5) + .03 * sin(i * 1.3))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(28)], TRE).visible_shadow = False

    # ---- furniture made of somebody
    def bonep(p, q, r, k=1.55):
        p, q = Vector(p), Vector(q); d = (q - p).normalized(); s_ = d.cross(Vector((.3, 1, .2))).normalized(); n = max(6, int((q - p).length / (r * .7))); P = [E(*p.lerp(q, i / (n - 1)), *([r * (.82 + .30 * abs(2 * i / (n - 1) - 1) ** 2)] * 3)) for i in range(n)]
        return P + [E(*(c + s_ * r * .55 * s), *([r * k * .78] * 3)) for c in (p, q) for s in (-1, 1)]
    CH = C.empty('CHAIR'); LEA = flesh('leather', (.40, .195, .115), (.20, .03, .03), .12, vs=7, sc_=1.6); RINGS_ = []
    def put(o, e): o.parent = e; return o
    bp = []
    for s in (-1, 1):
        bp += bonep((s * .33, -.27, .02), (s * .31, -.25, .42), .036) + bonep((s * .33, .27, .02), (s * .31, .25, .42), .036) + bonep((s * .36, .30, .80), (s * .40, -.12, .74), .034) + bonep((s * .40, -.10, .74), (s * .385, -.13, .44), .026)
    bp += bonep((-.31, -.26, .42), (.31, -.26, .42), .032) + bonep((-.34, .30, 1.20), (-.02, .33, 1.235), .028) + bonep((.34, .30, 1.20), (.02, .33, 1.235), .028)
    for i in range(11): z = .50 + i * .068; y = .33 - .05 * sin(i * .28); bp += [E(0, y, z, .036, .036, .026), E(0, y + .04, z - .012, .012, .030, .012)]
    for i in range(7):
        z = .60 + i * .083; w_ = .33 - .04 * abs(i - 3) ** 1.2 / 2
        for s in (-1, 1): bp += [E(s * w_ * sin(a), .33 - .05 * sin(i * .3) - .24 * (1 - cos(a)) * .9, z + .03 * sin(a) - .06 * (a / 2.2) ** 2, .0165, .0165, .0185) for a in [2.0 * k / 24 for k in range(1, 25)]]
    put(fuse('chairb', bp, .006, BONE, 3), CH); put(rounded_box('seat', (.64, .60, .13), (0, -.01, .505), .055, LEA, lumpy=.02), CH); put(rounded_box('backc', (.50, .09, .60), (0, .365, .87), .05, LEA, (rad(-4), 0, 0), lumpy=.02), CH)
    for s in (-1, 1): put(rounded_box('armp', (.105, .36, .055), (s * .385, .10, .795), .026, LEA, (rad(8), 0, 0), lumpy=.006), CH)
    for i in range(9): put(sphere('stch', .007, (-.27 + i * .0675, -.305, .515), (2.6, 1, 1), HAIR, 10, 6), CH)
    SKL = C.empty('SKULL', (0, .27, 1.40), CH); q = fuse('skull', [E(0, .01, .05, .125, .145, .125), E(0, -.07, -.05, .085, .075, .070), E(0, -.095, .030, .095, .050, .030)] + [E(s * .085, -.065, -.025, .032, .055, .022) for s in (-1, 1)] + [E(0, -.095, -.105, .055, .045, .022)], .006, BONE, 4); q.parent = SKL
    cs = [sphere('cs', 1, (s * .047, -.125, .002), (.033, .055, .034), segs=20, rings=12) for s in (-1, 1)] + [sphere('cn', 1, (0, -.15, -.045), (.014, .05, .022), segs=16, rings=10)]
    for c_ in cs: m = q.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c_; m.solver = 'EXACT'; c_.hide_render = True; c_['cut'] = 1; c_.parent = SKL
    sphere('skd', .085, (0, -.03, 0), mat=DARK).parent = SKL
    for i in range(8): rounded_box('tt', (.0115, .018, .022), ((i - 3.5) * .0128, -.140 + .0012 * (i - 3.5) ** 2, -.122), .003, TO).parent = SKL
    def skel(side, s_=1.45):
        "bone hand lying over the end of the armrest. +Y fingers, palm down. Returns root, finger pivots"
        t = 1 if side == 'L' else -1; root = C.empty('SKH' + side); FG = []; P = [E(t * (.022 - .015 * j), .006 + .010 * i, 0, .0095, .0085, .0095) for i in range(2) for j in range(4)]
        for k, (x, y, ln) in enumerate(FK): P += bonep((t * (.020 - .0135 * k), .022, 0), (t * x, y - .008, 0), .0066, 1.4)
        put(fuse('skm', P, .0022, BONE, 2), root)
        for k, (x, y, ln) in enumerate(FK):
            e = C.empty('fg', (t * x, y, 0), root); a = 0; p = Vector((0, .002, 0)); P = []
            for j, b_ in enumerate((34 + 3 * k, 44, 24)):
                a += rad(b_); d_ = Vector((0, cos(a), -sin(a))); q_ = p + d_ * ln[j] * 1.12; P += bonep(p + d_ * .003, q_ - d_ * .002, .0062 if j < 2 else .0052, 1.45)
                if k == 2 and j == 0 and side == 'R': mid, rd_ = (p * .45 + q_ * .55), d_
                p = q_
            put(fuse('fgm', P, .0020, BONE, 2), e); FG.append(e)
            if k == 2 and side == 'R': RINGS_.append(ring(mid, rd_, .0098, e))
        P = bonep((t * .026, .016, -.004), (t * .050, .050, -.016), .0068, 1.4) + bonep((t * .051, .052, -.017), (t * .058, .082, -.034), .0062, 1.4); put(fuse('thm', P, .0022, BONE, 2), root); root.scale = (s_,) * 3; return root, FG
    def ring(p, d_, r, par_):
        e = C.empty('RING', p, par_); d_ = Vector(d_).normalized(); n_ = Vector((0, -d_.z, d_.y)); e.rotation_euler = Matrix((n_.cross(d_), n_, d_)).transposed().to_euler(); n, k = 48, 10; w_ = r * .30; o = mesh('rg', [((r + w_ * .55 * cos(b)) * cos(a), (r + w_ * .55 * cos(b)) * sin(a), w_ * 1.25 * sin(b)) for a in [2 * pi * i / n for i in range(n)] for b in [2 * pi * j / k for j in range(k)]], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], SILVER); o.parent = e
        g = sphere('gem', r * .62, (0, 0, 0), (1, .55, 1), GEM, 24, 12); g.parent = e; g.location = Vector((0, 1, 0)) * r * 1.30; b = sphere('gemb', r * .72, (0, 0, 0), (1, .42, 1), SILVER, 24, 12); b.parent = e; b.location = Vector((0, 1, 0)) * r * 1.18; e['g'] = 1; return e
    SKR, FGR = skel('R'); SKL_, FGL = skel('L')
    for h_, s in ((SKR, -1), (SKL_, 1)): h_.parent = CH; h_.location = (s * .395, -.145, .815); h_.rotation_euler = (rad(188), rad(180), 0) if 0 else (rad(-4), 0, rad(180))
    CH.location = (.80, 2.72, 0); CH.rotation_euler = (0, 0, rad(-22))
    # rug: braids of human hair
    HM = [clay('h%d' % i, c, rough=.42, sss=.02, bump=.9, thumb=.9, scale=.9, coat=.1) for i, c in enumerate(((.018, .012, .010), (.085, .038, .018), (.20, .065, .022), (.30, .20, .10), (.16, .15, .14)))]; RUG = C.empty('RUG', (-.05, 1.95, 0))
    for k in range(12):
        rx, ry = .10 + k * .083, .07 + k * .066; n = int(70 + k * 34); tw = max(4, int(k * 5.5 + 5)) 
        for s in range(3):
            V, F = [], []
            for i in range(n):
                th = 2 * pi * i / n; ph = tw * th + 2 * pi * s / 3; o_ = .017 * sin(ph); z = .020 + .011 * cos(2 * ph); c = Vector(((rx + o_) * cos(th), (ry + o_) * sin(th), z)); rn = Vector((cos(th), sin(th), 0))
                for j in range(8): a = 2 * pi * j / 8; V.append(c + rn * .019 * cos(a) + Vector((0, 0, .014 * sin(a))))
            F = [(i * 8 + j, ((i + 1) % n) * 8 + j, ((i + 1) % n) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8) for i in range(n) for j in range(8)]; put(mesh('br', V, F, HM[(k * 2 + s * (k % 3 == 0)) % 5], 1), RUG)
    def hairs(name, C0, mat, r=.0016, seg_=10):
        "thin strands: list of point lists -> one mesh"
        V, F = [], []
        for pts in C0:
            for i, p in enumerate(pts):
                tg = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized(); a_ = tg.cross(Vector((.2, .1, 1))).normalized(); b_ = tg.cross(a_); b0 = len(V); rr = r * (1 - .5 * i / len(pts)); V += [Vector(p) + a_ * rr * cos(q_) + b_ * rr * sin(q_) for q_ in (0, 2.094, 4.189)]
                if i: F += [(b0 - 3 + j, b0 - 3 + (j + 1) % 3, b0 + (j + 1) % 3, b0 + j) for j in range(3)]
        return mesh(name, V, F, mat)
    r_ = random.Random(5)
    for m_ in range(5):
        Q = []
        for _ in range(70): a = r_.uniform(0, 2 * pi); l_ = r_.uniform(.05, .16); cu = r_.uniform(-.06, .06); p = Vector((1.02 * cos(a), .80 * sin(a), .012)); d_ = Vector((cos(a), sin(a), 0)); s_ = Vector((-d_.y, d_.x, 0)); Q.append([p + d_ * l_ * i / 7 + s_ * cu * (i / 7) ** 2 + Vector((0, 0, .010 * sin(pi * i / 7))) for i in range(8)])
        put(hairs('fr', Q, HM[m_]), RUG)
    # lamp
    LMP = C.empty('LAMP', (1.50, 3.28, 0)); q = bonep((0, 0, .05), (0, 0, .52), .026) + bonep((0, 0, .54), (0, 0, 1.0), .024) + bonep((0, 0, 1.02), (0, 0, 1.34), .020) + [E(0, 0, .02, .15, .15, .022)]; put(fuse('lampb', q, .006, BONE, 3), LMP); SHD = flesh('shade', (.75, .42, .20), (.45, .09, .03), .05, vs=6, sc_=1.5); p_ = SHD.node_tree.nodes['Principled BSDF']; p_.inputs['Emission Color'].default_value = (1, .46, .14, 1); p_.inputs['Emission Strength'].default_value = 1.6
    o = rings('shade', [(lambda a, r=r, z=z: (r * (1 + .02 * cos(8 * a)) * sin(a), r * (1 + .02 * cos(8 * a)) * cos(a), z)) for z, r in ((1.30, .235), (1.42, .205), (1.55, .165), (1.66, .125))], 64, SHD, 2, thick=.006); put(o, LMP); o.visible_shadow = False; LAMP = C.point_light('lampl', (1.50, 3.28, 1.50), 60, .10, (1, .56, .26)); LAMPM = [(o, None)]
    # television
    TV = C.empty('TV', (-1.42, 2.15, 0)); TV.rotation_euler = (0, 0, rad(62)); TVW = clay('tvw', (.13, .055, .03), rough=.45, scale=.2, coat=.2); put(rounded_box('tvb', (.66, .46, .50), (0, 0, .78), .05, TVW), TV); put(rounded_box('tvf', (.58, .05, .42), (0, -.225, .78), .05, BLK_ := clay('tvk', (.03, .026, .024), rough=.4)), TV)
    for s in (-1, 1):
        for y in (-.15, .15): put(fuse('tvl', bonep((s * .27, y, .02), (s * .25, y, .50), .026), .006, BONE, 3), TV)
    for i in range(2): o = cylinder('kn', .026, .03, (.235, -.255, .86 - i * .09), 24, TO, (rad(90), 0, 0)); put(o, TV)
    for s in (-1, 1): q = fuse('anten', bonep((0, 0, 0), (s * .20, 0, .30), .009), .004, BONE, 1); q.location = (0, 0, 1.03); put(q, TV)
    SCR = bpy.data.materials.new('scr'); SCR.use_nodes = True; N, L = SCR.node_tree.nodes, SCR.node_tree.links; N.remove(N['Principled BSDF']); em = N.new('ShaderNodeEmission'); em.name = 'Emission'; tc = N.new('ShaderNodeTexCoord'); wn = N.new('ShaderNodeTexWhiteNoise'); wn.name = 'wn'; wn.noise_dimensions = '4D'; sn = N.new('ShaderNodeVectorMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = (.008, 1, .006); L.new(tc.outputs['Object'], sn.inputs[0]); L.new(sn.outputs[0], wn.inputs['Vector']); rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.02, .04, .07, 1); rp.color_ramp.elements[1].color = (.55, .78, 1, 1); L.new(wn.outputs['Value'], rp.inputs[0]); L.new(rp.outputs[0], em.inputs[0]); L.new(em.outputs[0], N['Material Output'].inputs[0]); em.inputs[1].default_value = 1.4
    o = sphere('screen', 1, (-.045, -.235, .78), (.225, .045, .165), SCR, 48, 24); put(o, TV); TVL = C.point_light('tvl', (-1.10, 1.95, .85), 10, .15, (.50, .72, 1))
    # side table, empty until somebody becomes a radio
    TBL = C.empty('TABLE', (1.42, 1.55, 0)); put(cylinder('top', .27, .035, (0, 0, .62), 64, WDF), TBL); put(fuse('tbl', bonep((0, 0, .03), (0, 0, .60), .032) + [E(.15 * cos(a), .15 * sin(a), .02, .06, .06, .02) for a in (0, 2.1, 4.2)], .006, BONE, 3), TBL); DUST = clay('dust', (.34, .25, .17), rough=1, bump=.1)
    put(cylinder('doily', .215, .006, (0, 0, .640), 64, clay('doily', (.50, .42, .32), rough=1, bump=.6, scale=.6)), TBL)
    # toys
    TOY = C.empty('TOYS', (-1.38, 3.28, 0)); FUR = clay('fur', (.20, .10, .045), rough=1, bump=.9, thumb=.9, scale=.45); TED = C.empty('TED', (0, 0, 0), TOY); put(fuse('teddy', [E(0, 0, .13, .10, .085, .12), E(0, -.02, .30, .088, .080, .080), E(0, -.095, .285, .040, .032, .030)] + [E(s * .070, .0, .375, .034, .020, .034) for s in (-1, 1)] + [q_ for s in (-1, 1) for q_ in capsule((s * .08, -.02, .20), (s * .15, -.10, .11), .036, .032, 8) + capsule((s * .06, -.05, .04), (s * .10, -.20, .035), .042, .040, 8)], .006, FUR, 3), TED); put(sphere('tb', .0165, (-.034, -.092, .322), (1, .5, 1), BLACK, 20, 10), TED); put(sphere('tn', .012, (0, -.128, .298), (1.3, .6, .9), BLACK, 16, 8), TED)
    TEY = C.empty('TEY', (.034, -.078, .322), TED); put(sphere('tw', .0235, (0, 0, 0), mat=WHITE, segs=24, rings=16), TEY); put(sphere('ti', .0120, (0, -.0145, 0), (1, .72, 1), IRIS, 24, 12), TEY); put(sphere('tp', .0068, (0, -.0200, 0), (1, .62, 1), BLACK, 16, 8), TEY)
    BAL = sphere('ball', .105, (.33, -.16, .105), mat=None, segs=48, rings=32); bm_ = bpy.data.materials.new('ballm'); bm_.use_nodes = True; BR = clay('ballr', (.45, .035, .025), rough=.4, coat=.2); BW = clay('ballw', (.55, .48, .36), rough=.4, coat=.2); BAL.data.materials.append(BR); BAL.data.materials.append(BW); BAL.parent = TOY
    for p in BAL.data.polygons: p.material_index = int((math.atan2(p.center.y, p.center.x) / (2 * pi) * 6) % 2)
    CUB = C.empty('CUB', (-.24, -.30, 0), TOY); [put(rounded_box('cb', (.105,) * 3, l_, .012, clay('cbm%d' % i, c, rough=.5), (0, 0, z_)), CUB) for i, (l_, z_, c) in enumerate((((0, 0, .053), .2, (.06, .18, .28)), ((.125, .01, .053), -.3, (.50, .30, .05)), ((.06, 0, .160), .5, (.12, .25, .08))))]
    CAR = C.empty('CAR', (.16, -.42, 0), TOY); put(rounded_box('c1', (.20, .10, .055), (0, 0, .050), .018, clay('carm', (.05, .22, .24), rough=.4, coat=.3)), CAR); put(rounded_box('c2', (.105, .088, .05), (-.01, 0, .095), .018, clay('carm2', (.50, .42, .30), rough=.4)), CAR); [put(cylinder('cw', .026, .02, (sx * .062, sy * .052, .026), 24, BLACK, (rad(90), 0, 0)), CAR) for sx in (-1, 1) for sy in (-1, 1)]
    # the radio: his coat, his name plate, his finger bones
    RADIOB = C.empty('RADIOB', (1.42, 1.55, .642)); put(rounded_box('rdb', (.34, .15, .22), (0, 0, .118), .035, COAT_H, lumpy=.006), RADIOB); DIAL = emissive('dial', (1, .50, .12), 0); DIALB = clay('dialb', (.50, .40, .24), rough=.3, coat=.4); put(cylinder('dl', .052, .012, (.090, -.074, .145), 48, DIALB, (rad(90), 0, 0)), RADIOB); put(cylinder('dle', .047, .012, (.090, -.077, .145), 48, DIAL, (rad(90), 0, 0)), RADIOB); NDL = C.empty('NDL', (.090, -.085, .145), RADIOB); put(rounded_box('nd', (.004, .003, .040), (0, 0, .018), .001, BLACK), NDL)
    SPK = C.empty('SPK', (-.065, -.073, .140), RADIOB); put(sphere('spd', 1, (0, .006, 0), (.085, .012, .058), DARK, 40, 20), SPK); q = rings('splip', [(lambda a, r=r, y=y: ((.088 + r) * sin(a), y, (.058 + r) * cos(a))) for r, y in ((0, .004), (.004, -.010), (.012, -.012), (.016, 0))], 48, clay('lipr', (.34, .10, .07), rough=.4, coat=.3), 1); put(q, SPK)
    TTH = [[put(rounded_box('rt', (.0175, .010, .024), ((i - 3.5) * .019, -.004, s * (.036 - .0011 * (i - 3.5) ** 2)), .005, TO), SPK) for i in range(8)] for s in (1, -1)]
    for i, x in enumerate((.060, .090, .120)): put(cylinder('rk', .012, .022, (x, -.082, .062), 24, BONE, (rad(90), 0, 0)), RADIOB)
    q = fuse('rant', bonep((.13, .03, .22), (.19, .03, .36), .010) + bonep((.19, .03, .365), (.235, .03, .475), .009) + bonep((.235, .03, .48), (.262, .03, .56), .008), .003, BONE, 2); put(q, RADIOB); bd = badge('hamza.png', .125, .056); bd.rotation_euler = (0, 0, rad(180)); bd.location = (-.065, -.082, .050); put(bd, RADIOB); DIAL_L = C.point_light('dial_l', (0, 0, 0), 0, .03, (1, .52, .16)); RADIOB.rotation_euler = (0, 0, rad(-38)); [put(sphere('rf', .016, (sx * .13, sy * .05, .006), mat=TO, segs=16, rings=8), RADIOB) for sx in (-1, 1) for sy in (-1, 1)]
    show(RADIOB, False)
def room(f, t, lamp=1, tv=1, moon=1, br=.02, vn=.5, sp=1.6, lump=.03):
    J = random.Random(f * 5); fl = 1 + J.uniform(-.05, .05); LAMP.data.energy = 62 * lamp * fl; SHD.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5 * lamp * fl; TVL.data.energy = 13 * tv * (1 + J.uniform(-.35, .35)); glow(SCR, 1.3 * tv); SCR.node_tree.nodes['wn'].inputs['W'].default_value = f * 1.37; WMOON.data.energy = 90 * moon; glow(WSKY, .55 * moon); vein(WALL, vn); vein(CEIL, vn)
    for w_ in SK: w_.breathe(t, br, lump, sp)

# ------------------------------------------------ the ball of flesh from outside, its iron hatch, and the chamber it is kept in
BC, BR_ = np.array((0, 1.95, 1.30)), np.array((2.75, 2.80, 2.15)); HY = -.83
if 'ball' in NEED:
    BF = flesh('ballf', (.21, .046, .036), (.085, .006, .012), .34, vs=1.5); nu, nv = 300, 170; V = []
    for j in range(nv + 1):
        for i in range(nu + 1): a, b = 2 * pi * i / nu - pi / 2, pi * (j / nv - .5); d_ = np.array((cos(a) * cos(b), sin(a) * cos(b), sin(b))); V.append(d_ / (np.abs(d_) ** 3).sum() ** (1 / 3))
    V = np.array(V); Nn = V * np.abs(V) / BR_; Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-9; P = BC + V * BR_; rh = np.hypot(P[:, 0] - HC[0], P[:, 2] - HC[1]); e = np.where(P[:, 1] < .6, np.clip((rh - HR) / .35, 0, 1), 1.0); hole = CFG.get('hole', True)
    BALL = Skin('fleshball', P, Nn, nu, nv, BF, P[:, 0], (lambda q: not (q[1] < .4 and math.hypot(q[0] - HC[0], q[2] - HC[1]) < HR)) if hole else None, e, 2); BALL.lump = BALL.lump + .8 * np.sin(P[:, 0] * 4.1 + 2 * np.sin(P[:, 2] * 2.2)) * np.sin(P[:, 1] * 3.3 + P[:, 2] * 4.4)
    IRON = clay('iron', (.085, .075, .068), rough=.38, sss=0, bump=.7, thumb=.5, scale=.12); IRON.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .55; HAT = C.empty('HATCH', (HC[0], HY, HC[1])); k, n = 14, 96
    def torus(nm, R, r, mat, par_, loc=(0, 0, 0), sy=1.0): o = mesh(nm, [((R + r * cos(b)) * cos(a), sy * r * sin(b), (R + r * cos(b)) * sin(a)) for a in [2 * pi * i / n for i in range(n)] for b in [2 * pi * j / k for j in range(k)]], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], mat); o.location = loc; o.parent = par_; return o
    torus('hring', HR + .05, .085, IRON, HAT, sy=1.3); [setattr(sphere('bolt', .026, ((HR + .06) * cos(a), -.105, (HR + .06) * sin(a)), (1, .7, 1), IRON, 16, 8), 'parent', HAT) for a in [2 * pi * i / 16 for i in range(16)]]
    TUN = rings('tunnel', [(lambda a, y=y, r=r: (HC[0] + r * (1 + .035 * cos(7 * a + y * 6)) * sin(a), y, HC[1] + r * (1 + .035 * cos(7 * a + y * 6)) * cos(a))) for y, r in ((HY, HR), (-.6, HR - .03), (-.4, HR + .01), (-.2, HR - .03), (.02, HR + .03))], 72, BF, 1)
    HD = C.empty('HDOOR', (-(HR + .06), -.04, 0), HAT)                                                # hinge on the left
    def hd(o): o.location = Vector(o.location) + Vector((HR + .06, 0, 0)); o.parent = HD; return o
    o = sphere('disc', 1, (0, 0, 0), (HR * .985, .11, HR * .985), IRON, 64, 24); hd(o); torus('drim', HR * .88, .035, IRON, HD, (HR + .06, -.075, 0)); WH = C.empty('WHEEL', (HR + .06, -.20, 0), HD); torus('wh', .30, .028, IRON, WH); [setattr(cylinder('spk', .020, .58, (0, 0, 0), 20, IRON, (0, a, 0)), 'parent', WH) for a in (0, pi / 3, 2 * pi / 3)]; cylinder('hub', .055, .16, (0, .06, 0), 32, IRON, (rad(90), 0, 0)).parent = WH
    for z in (-.35, .35): o = rounded_box('hng', (.16, .10, .12), (-.02, -.03, z), .02, IRON); o.parent = HD
if 'chamber' in NEED:
    CON = clay('conc', (.085, .090, .098), rough=.85, sss=0, bump=.8, thumb=.4, scale=.03, bumpdist=14); CONW = clay('concw', (.065, .072, .082), rough=.9, sss=0, bump=.8, thumb=.3, scale=.02, bumpdist=16); YEL = clay('haz', (.50, .30, .02), rough=.7, scale=.1); PIPE = clay('pipe', (.06, .05, .05), rough=.5, scale=.1)
    for i in range(-4, 5):
        for j in range(-5, 5): rounded_box('fl', (1.96, 1.96, .1), (i * 2, j * 2 + .5, -.05), .012, CON)
    for i in range(-5, 6): rounded_box('wl', (1.56, .3, 8), (i * 1.6, 7.2, 3.9), .03, CONW); 
    for s in (-1, 1): [rounded_box('ws', (.3, 1.56, 8), (s * 6.2, j * 1.6, 3.9), .03, CONW) for j in range(-6, 6)]
    STR = emissive('strip', (.55, .78, 1), 7)
    for s in (-1, 1): [rounded_box('st', (.08, .08, 3.6), (s * x, 6.95, 3.2), .02, STR) for x in (4.0,)]
    for i in range(30): a = 2 * pi * i / 30; x, y = 3.9 * sin(a), 1.95 + 4.0 * cos(a); rounded_box('hz', (.42, .16, .012), (x, y, .008), .003, YEL if i % 2 else BLACK, (0, 0, -a))
    for a, s_ in ((2.2, 1), (-2.3, 2), (2.75, 3), (-2.8, 4)):                                         # power cables from the wall into the flesh
        p0, p1 = Vector((2.45 * sin(a), 1.95 - 2.55 * cos(a), 1.5 + .3 * s_ % 1)), Vector((5.5 * sin(a), 1.95 - 4.8 * cos(a), .06)); Q = [p0.lerp(p1, u) + Vector((0, 0, -.9 * sin(pi * u) * .8)) for u in [i / 24 for i in range(25)]]; [setattr(q_, 'z', max(.06, q_.z)) for q_ in Q]; fuse('cab', [E(*q_, .07, .07, .07) for a_, b_ in zip(Q, Q[1:]) for q_ in (a_, a_.lerp(b_, .33), a_.lerp(b_, .66))], .02, PIPE, 3)
    CT = C.area_light('ctop', (1.5, -3.5, 6.5), (0, .5, 1.0), 420, 1.6, (.62, .80, 1)); CBK = C.area_light('cback', (-4.5, 3.0, 5.5), (0, 1.5, 1.2), 500, 1.2, (.45, .68, 1)); RED = C.point_light('redl', (4.5, -1.5, 3.2), 60, .2, (1, .08, .03))
GLOWD = C.area_light('glowd', (0, .6, 1.2), (0, -3, .6), 0, 1.1, (1, .55, .25))                     # warm light falling out of the hatch

def ballf(f, t, br=.05, vn=.7, sp=1.6, op=0, wheel=0): vein(BF, vn); BALL.breathe(t, br, .05, sp); HD.rotation_euler = (0, 0, rad(-op)); WH.rotation_euler = (0, rad(wheel), 0)

# ------------------------------------------------ small actors
def figure(coat, hairm, h=1.0, arms=True):
    "a man from behind: coat, head, hair. Origin at the feet"
    e = C.empty('FIG'); k = lambda a, z, rx, ry: ((rx * (1 + .05 * cos(9 * a + z * 2))) * sin(a), -ry * (1 + .05 * cos(9 * a + z * 2)) * cos(a), z); put_ = lambda o: setattr(o, 'parent', e)
    put_(rings('ft', [(lambda a, z=z, rx=rx, ry=ry: k(a, z, rx, ry)) for z, rx, ry in ((.02, .34, .30), (.4, .31, .27), (.85, .27, .22), (1.2, .27, .20), (1.33, .22, .17), (1.42, .11, .11))], 48, coat, 1)); put_(fuse('fh', [E(0, 0, 1.60, .125, .135, .15), E(0, 0, 1.45, .06, .06, .08), E(-.135, 0, 1.60, .014, .028, .038), E(.135, 0, 1.60, .014, .028, .038)], .012, SKIN, 3)); q = fuse('fhr', [E(.13 * sin(a) * cos(b), .02 - .13 * cos(a) * cos(b), 1.64 + .135 * sin(b), .035, .035, .03) for b in (0, .5, 1.0, 1.5) for a in [x * .5 for x in range(-4, 5)]], .01, hairm, 3); q.rotation_euler = (0, 0, 0); put_(q)
    for s in (-1, 1): put_(fuse('fa', capsule((s * .235, 0, 1.27), (s * .33, -.02, .98), .075, .07, 8) + capsule((s * .33, -.02, .98), (s * .34, .05, .74), .07, .065, 8), .014, coat, 3)); put_(sphere('fhd', .045, (s * .34, .07, .66), (.8, 1, 1.25), SKIN, 20, 12))
    e.scale = (h,) * 3; return e
if 'rat' in NEED:
    RG = clay('rat', (.13, .115, .11), rough=.9, bump=.8, thumb=.8, scale=.7); PK = clay('pink', (.50, .20, .16), rough=.5); RAT = C.empty('RAT'); RBD = C.empty('RBD', (0, 0, 0), RAT); o = fuse('ratb', [E(0, .0, .068, .060, .095, .060), E(0, -.06, .066, .050, .060, .048)], .004, RG, 4); o.parent = RBD; RHD = C.empty('RHD', (0, -.10, .080), RBD); o = fuse('rath', [E(0, -.012, .010, .040, .046, .038), E(0, -.050, -.002, .024, .032, .022), E(0, -.075, -.004, .013, .014, .013)], .003, RG, 3); o.parent = RHD
    for s in (-1, 1): sphere('re', .0105, (s * .026, -.038, .022), mat=BLACK, segs=20, rings=12).parent = RHD; sphere('rgl', .0015, (s * .029, -.046, .027), mat=GLINT, segs=8, rings=6).parent = RHD; o = sphere('rear', .029, (s * .034, .010, .046), (1, .28, 1.05), RG, 24, 12); o.parent = RHD; o = sphere('rear2', .021, (s * .034, .003, .046), (1, .25, 1.05), PK, 24, 12); o.parent = RHD; [setattr(sphere('rf', .015, (s * .036, y, .009), (.8, 1.5, .6), PK, 16, 8), 'parent', RAT) for y in (-.09, .05)]; hairs('wk', [[Vector((s * .012, -.072, .0)) + Vector((s * .045 * u, -.006 * u, .010 * (k_ - 1) * u)) for u in (0, .33, .66, 1)] for k_ in range(3)], BTN, .0007).parent = RHD
    sphere('rn', .0075, (0, -.090, 0), mat=PK, segs=16, rings=8).parent = RHD; TL = fuse('rt', [E(.035 * sin(u * 5) * u, .09 + .20 * u, .020 + .012 * (1 - u), *([lerp(.0095, .004, u)] * 3)) for u in [i / 50 for i in range(51)]], .0025, PK, 2); TL.parent = RBD
if 'monk' in NEED:
    MF = clay('monk', (.16, .080, .040), rough=.95, bump=.8, thumb=.9, scale=.45); MT = clay('mface', (.46, .27, .17), rough=.6, scale=.4); MON = C.empty('MON'); MB = C.empty('MB', (0, 0, 0), MON); o = fuse('mb', [E(0, 0, .17, .125, .11, .16), E(0, .0, .31, .095, .085, .09)] + [q_ for s in (-1, 1) for q_ in capsule((s * .08, -.02, .08), (s * .16, -.14, .14), .055, .048, 8) + capsule((s * .16, -.14, .14), (s * .12, -.20, .03), .046, .036, 8)], .008, MF, 3); o.parent = MB; sphere('mbel', .1, (0, -.055, .19), (.85, .68, 1.15), MT, 32, 16).parent = MB; [setattr(sphere('mft', .04, (s * .12, -.225, .022), (.8, 1.5, .5), MT, 20, 10), 'parent', MB) for s in (-1, 1)]
    MH = C.empty('MH', (0, -.02, .42), MB); o = fuse('mh', [E(0, 0, .06, .105, .10, .10), E(0, .01, .13, .07, .07, .05)], .007, MF, 3); o.parent = MH; o = fuse('mf', [E(s * .036, -.072, .078, .042, .032, .040) for s in (-1, 1)] + [E(0, -.095, .018, .055, .040, .040)], .005, MT, 3); o.parent = MH; MEY = []
    for s in (-1, 1): o = sphere('me', .021, (s * .034, -.098, .082), (1, .7, 1.05), WHITE, 24, 16); o.parent = MH; e_ = C.empty('meg', (s * .034, -.098, .082), MH); q = sphere('mp', .0125, (0, -.0125, 0), (1, .5, 1), BLACK, 20, 10); q.parent = e_; q = sphere('mg', .0028, (-.004, -.0190, .004), mat=GLINT, segs=8, rings=6); q.parent = e_; l_ = sphere('ml', .0235, (s * .034, -.098, .082), (1.02, .74, 1.07), MT, 24, 16); l_.parent = MH; l_.hide_render = True; MEY.append((e_, l_)); sphere('mear', .038, (s * .108, 0, .07), (.5, .8, 1), MT, 20, 12).parent = MH
    MMO = sphere('mm', .020, (0, -.130, .004), (1.3, .35, .30), DARK, 24, 12); MMO.parent = MH; [setattr(sphere('mno', .0042, (s * .010, -.136, .040), mat=DARK, segs=10, rings=6), 'parent', MH) for s in (-1, 1)]; MAR = {}
    for s in (-1, 1): e_ = C.empty('ma', (s * .095, 0, .345), MB); o = fuse('mam', capsule((0, 0, 0), (s * .10, -.03, -.13), .040, .034, 9) + capsule((s * .10, -.03, -.13), (s * .11, -.14, -.22), .034, .028, 9), .007, MF, 2); o.parent = e_; e2 = C.empty('mah', (s * .11, -.15, -.225), e_); o = fuse('mhd', [E(0, -.01, 0, .026, .030, .014)] + [q_ for k_ in range(4) for q_ in capsule((.0125 * (k_ - 1.5), -.03, 0), (.018 * (k_ - 1.5), -.072, -.006), .0078, .0065, 5)] + capsule((-s * .022, -.005, 0), (-s * .046, -.030, 0), .008, .007, 5), .004, MT, 2); o.parent = e2; MAR[s] = (e_, e2)
if 'claw' in NEED:                                                                                    # the other hand: same skin as the walls, fingers too long
    CLW = flesh('clawf', (.30, .15, .13), (.13, .012, .03), .35, vs=9, sc_=2.0); CLN = clay('clnail', (.10, .05, .04), rough=.3); CLH = {p: hand('claw' + p, 'R', p, CLW, CLN, thin=.86, long=1.42) for p in CFG.get('claw', ('clasp', 'squeeze'))}; [show(h_, False) for h_ in CLH.values()]
    CLA = mesh('clawarm', [(0, 0, 0)] * (40 * 24), [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(39) for j in range(24)], CLW, 1)
    def claw(pose, W, fy, bz, root, s=1.3, sag=0, f=0):
        "its hand at wrist W; the arm is a tube of wall that runs back to root"
        for h_ in CLH.values(): show(h_, False)
        h_ = CLH[pose]; show(h_); place(h_, W, fy, bz, s); p0 = Vector(W) + Vector(fy).normalized() * .016 * s; p3 = Vector(root); p1 = p0 - Vector(fy).normalized() * .30; p2 = p3.lerp(p0, .35) + Vector((0, 0, sag)); V = []; xa = Vector((0, 0, 1))
        for i in range(40):
            u = i / 39; q_ = p0 * (1 - u) ** 3 + p1 * 3 * u * (1 - u) ** 2 + p2 * 3 * u * u * (1 - u) + p3 * u ** 3; tg = (p0 * -3 * (1 - u) ** 2 + p1 * 3 * ((1 - u) ** 2 - 2 * u * (1 - u)) + p2 * 3 * (2 * u * (1 - u) - u * u) + p3 * 3 * u * u).normalized(); xa = (xa - tg * xa.dot(tg)).normalized(); ya = tg.cross(xa); r = min(1, (0, .82, .97, 1)[min(i, 3)]) * .0315 * s * (1 + .07 * sin(i * .9)) + .045 * u ** 1.5 + .22 * max(0, u - .86) ** 1.1 * 3; V += [q_ + xa * r * (1 + .05 * sin(3 * a + i)) * cos(a) + ya * r * sin(a) for a in [2 * pi * j / 24 for j in range(24)]]
        CLA.data.vertices.foreach_set('co', [c_ for v_ in V for c_ in v_]); CLA.data.update()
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
