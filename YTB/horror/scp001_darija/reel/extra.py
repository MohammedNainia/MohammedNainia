# ---- extra pieces, each built only when a shot needs it
if SCI:                                                         # the other watcher: no hood, short hair, ears, round glasses, grey coat
    for o in [hood, lin, cowl, beard] + placket: o.hide_render = True
    hp = [hE(.148 * sin(a) * cos(b), -.02 + .158 * cos(a) * cos(b), .060 + .158 * sin(b), .030, .030, .026) for b in [rad(x) for x in (8, 28, 48, 68, 88)] for a in [rad(x) for x in range(0, 360, 20)] if not (b < rad(40) and abs(((math.degrees(a) + 180) % 360) - 180) < 68) and not (b < rad(60) and abs(((math.degrees(a) + 180) % 360) - 180) < 30)]
    hr_ = fuse('hair', hp, .006, clay('hairb', (.055, .030, .018), rough=.7, bump=.6, thumb=.6, scale=.5), 4); C.add_lumps(hr_, .016, 5, .018); par(hr_, HEAD)
    er = fuse('ears', [hE(s * .150, .0, .005, .016, .030, .042) for s in (-1, 1)] + [hE(s * .148, .004, -.035, .012, .016, .016) for s in (-1, 1)], .004, SKIN, 3); par(er, HEAD)
    par(rings('collar', [(lambda a, r=r, z=z: (r * 1.08 * sin(a), -.01 - r * cos(a), z + .02 * cos(a))) for r, z in ((.15, 1.38), (.118, 1.44), (.126, 1.472), (.158, 1.452), (.172, 1.418))], 40, clay('shirt', (.42, .42, .40), rough=.9), 1, thick=.008), BODY)
    sm = clay('wirem', (.05, .05, .055), rough=.3)
    for s in (-1, 1):
        n, k = 40, 8; g_ = mesh('rim', [((.050 + .0042 * cos(b)) * cos(a) + s * .060, .172 + .0042 * sin(b) - .010 * abs(cos(a)) * (1 if cos(a) * s > 0 else 0), Z + .036 + (.050 + .0042 * cos(b)) * sin(a)) for a in [2 * pi * i / n for i in range(n)] for b in [2 * pi * j / k for j in range(k)]], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], sm); par(g_, HEAD); par(fuse('temple', capsule((s * .108, .160, Z + .045), (s * .150, .0, Z + .035), .004, .004, 40), .0025, sm, 1), HEAD)
# puffs: fire balls that turn into smoke
def fireclay(nm, c0, c1, e):
    m = bpy.data.materials.new(nm); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*[q * .5 for q in c1], 1); p.inputs['Roughness'].default_value = .9; tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], n.inputs['Vector']); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = -.75; L.new(lw.outputs['Facing'], a.inputs[0]); L.new(n.outputs['Fac'], a.inputs[2]); r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.elements[0].position = .02; cr.elements[0].color = (*[q * .10 for q in c1], 1); cr.elements[1].position = .52; cr.elements[1].color = (*c0, 1); q = cr.elements.new(.26); q.color = (*c1, 1); L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; L.new(n.outputs['Fac'], b.inputs['Height']); L.new(b.outputs['Normal'], p.inputs['Normal']); return m
PM = [fireclay('pf0', (1, .80, .38), (1, .38, .05), 3.6), fireclay('pf1', (1, .50, .10), (1, .15, .01), 2.6), fireclay('pf2', (1, .22, .02), (.35, .03, .005), 1.6), clay('smk', (.030, .026, .026), rough=1, sss=0, bump=.8, thumb=0, scale=.05)]; PUF = []
def puffs(n):
    r = random.Random(3); base = [sphere('pfb', 1, mat=PM[0], segs=56, rings=28) for _ in range(4)]
    for i, b in enumerate(base):
        bm = bmesh.new(); bm.from_mesh(b.data)
        for v in bm.verts: q = v.co.copy(); v.co *= 1 + .16 * sin(q.x * 4 + i) * cos(q.y * 5 + i * 2) + .10 * sin(q.z * 8 + i) * cos(q.x * 7)
        bm.to_mesh(b.data); bm.free(); smooth(b)
    for i in range(n):
        o = bpy.data.objects.new('pf', base[i % 4].data); bpy.context.collection.objects.link(o); o.material_slots[0].link = 'OBJECT'; o.hide_render = True; PUF.append((o, Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.25, .9))).normalized() * r.uniform(.3, 1), r.uniform(.5, 1.1), r.uniform(0, 6)))
    for b in base: b.hide_render = True; b.location.z = -9999
def burst(a, b, c, size, t, rise=.6, smoke=True):
    "puffs a..b around c; t seconds since it went off (negative: nothing)"
    for i in range(a, b):
        o, dv, rr_, ph = PUF[i]; tt = t - .04 * (i % 4)
        if tt < 0 or tt > 2.2 * rr_ or (not smoke and tt > .5 * rr_): o.hide_render = True; continue
        o.hide_render = False; g = 1 - math.exp(-tt * 5); m = 0 if tt < .13 * rr_ else 1 if tt < .30 * rr_ else 2 if tt < .50 * rr_ else 3; o.material_slots[0].material = PM[m]; o.location = Vector(c) + dv * size * g + Vector((0, 0, rise * size * tt * .8)); q = size * .42 * rr_ * (.35 + .8 * g) * max(.05, 1 - max(0, tt - .9 * rr_) / (1.3 * rr_)); o.scale = (q, q, q * .92); o.rotation_euler = (ph + tt, ph, tt * 2)
if 'puff' in NEED: puffs(CFG.get('puffs', 60)); BLAST = C.point_light('blast', (0, 0, 0), 0, 1, (1, .45, .14))
if 'drone' in NEED:
    DM = clay('drone', (.10, .11, .12), rough=.5, scale=.3); RL = emissive('rl', (1, .03, .02), 14); PD = clay('prop', (.20, .21, .22), rough=.6, scale=.3)
    pr = fuse('dbody', [E(0, 0, 0, .16, .22, .07), E(0, .14, .02, .09, .10, .06)] + [q for a in (45, 135, 225, 315) for q in capsule((0, 0, .02), (.36 * cos(rad(a)), .36 * sin(rad(a)), .05), .035, .028, 12)] + [E(.36 * cos(rad(a)), .36 * sin(rad(a)), .06, .045, .045, .05) for a in (45, 135, 225, 315)] + [q for s in (-1, 1) for q in capsule((s * .12, -.16, -.13), (s * .12, .16, -.13), .016, .016, 10)] + [q for s in (-1, 1) for k in (-.1, .1) for q in capsule((s * .12, k, -.13), (s * .07, k, 0), .014, .014, 6)], .014, DM, 2)
    me_ = pr.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy() if 0 else bpy.data.meshes.new_from_object(pr.evaluated_get(bpy.context.evaluated_depsgraph_get())); pr.hide_render = True; DR = []; r_ = random.Random(8); disc = cylinder('disc', .17, .008, (0, 0, -999), 24, PD); red = sphere('red', .035, (0, 0, -999), mat=RL, segs=12, rings=8)
    for i in range(100):
        e = C.empty('dr%d' % i); o = bpy.data.objects.new('db', me_); bpy.context.collection.objects.link(o); o.parent = e; W_ = []
        for a in (45, 135, 225, 315): p_ = bpy.data.objects.new('pp', disc.data); bpy.context.collection.objects.link(p_); p_.parent = e; p_.location = (.36 * cos(rad(a)), .36 * sin(rad(a)), .12); p_.scale = (1, .22, 1); W_.append(p_)
        q = bpy.data.objects.new('rd', red.data); bpy.context.collection.objects.link(q); q.parent = e; q.location = (0, -.22, .02); DR.append((e, W_, r_.uniform(-1, 1), r_.uniform(0, 1), r_.uniform(-1, 1), r_.uniform(0, 6)))
if 'launcher' in NEED:
    OL = clay('olive', (.085, .10, .05), rough=.7, scale=.1); TY = clay('tyre', (.02, .02, .022), rough=.9, scale=.1); LA = C.empty('LA')
    for o in [rounded_box('tr', (1.9, 5.2, .5), (0, 0, 1.0), .08, OL), rounded_box('cab', (1.9, 1.4, 1.3), (0, 2.1, 1.75), .18, OL), rounded_box('win', (1.6, .1, .5), (0, 2.82, 1.95), .04, BLACK)] + [cylinder('wh', .55, .42, (s * .95, y, .55), 32, TY, (0, rad(90), 0)) for s in (-1, 1) for y in (-1.9, -.6, 1.7)]: o.parent = LA
    RK = C.empty('RK', (0, -1.6, 1.3), LA); rk = [rounded_box('rail', (1.3, 4.6, .35), (0, 1.7, .2), .05, OL)] + [cylinder('tb', .30, 4.4, (s * .36, 1.8, .65), 32, OL, (rad(90), 0, 0)) for s in (-1, 1)] + [cylinder('tbi', .25, .1, (s * .36, 4.0, .65), 32, BLACK, (rad(90), 0, 0)) for s in (-1, 1)]
    for o in rk: o.parent = RK
    RK.rotation_euler = (rad(38), 0, 0)
if 'missile' in NEED:
    WM = clay('white', (.42, .41, .38), rough=.5, scale=.1); MI = C.empty('MI')
    for o in [cylinder('mb', .22, 2.6, (0, 0, 0), 32, WM, (rad(90), 0, 0)), sphere('mn', .22, (0, 1.3, 0), (1, 2.4, 1), WM), cylinder('mr', .225, .18, (0, .8, 0), 32, clay('redb', (.35, .03, .02), rough=.5), (rad(90), 0, 0))] + [rounded_box('fin', (.9 if k else .04, .5, .04 if k else .9), (0, -1.1, 0), .01, OL if 'launcher' in NEED else BLK) for k in (0, 1)]: o.parent = MI
if 'post' in NEED:
    PST = C.empty('PST'); LM = emissive('lamp', (1, .60, .22), 14); IRON = clay('iron', (.06, .05, .045), rough=.4, scale=.3); LN = C.empty('LN', (.0, 0, 0), PST)
    for o in [sphere('bulb', .030, (0, 0, .085), (1, 1, 1.5), LM), cylinder('lb', .062, .025, (0, 0, .012), 24, IRON), cylinder('lt', .055, .02, (0, 0, .172), 24, IRON), sphere('ltop', .04, (0, 0, .185), (1, 1, .7), IRON)] + [cylinder('lp', .004, .15, (.05 * cos(a), .05 * sin(a), .09), 8, IRON) for a in (0, pi / 2, pi, 3 * pi / 2)]: o.parent = LN
    TB = C.empty('TB', (0, 0, 0), PST)
    for o in [rounded_box('crate', (.62, .46, .05), (0, 0, .62), .01, WOOD), rounded_box('crate2', (.54, .38, .58), (0, 0, .30), .012, WOOD)]: o.parent = TB
    LAMP = C.point_light('lamp_l', (0, 0, 0), 0, .03, (1, .52, .20))
if 'radio' in NEED:
    RB = clay('radio', (.050, .058, .045), rough=.5, scale=.4); RD = C.empty('RD'); LED = emissive('led', (1, .05, .02), 0)
    for o in [rounded_box('rb', (.066, .040, .155), (0, 0, 0), .008, RB), cylinder('ant', .0055, .15, (.020, 0, .15), 12, BLACK), cylinder('kn', .009, .018, (-.014, 0, .085), 16, IRON), sphere('led', .0048, (.020, .021, .060), mat=LED, segs=12, rings=8), rounded_box('ptt', (.008, .020, .05), (-.035, 0, .02), .003, IRON)] + [rounded_box('gr', (.044, .003, .0045), (0, .0205, .035 - .011 * i), .001, BLACK) for i in range(5)]: o.parent = RD
if 'paper' in NEED:
    im = bpy.data.images.load(os.path.join(H, 'paper.png')); pm = bpy.data.materials.new('paper'); pm.use_nodes = True; N, L = pm.node_tree.nodes, pm.node_tree.links; t_ = N.new('ShaderNodeTexImage'); t_.image = im; L.new(t_.outputs[0], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value = .9
    nx, ny, PW, PH = 24, 32, .21, .28; PAP = mesh('paper', [(PW * (i / nx - .5), 0, PH * (j / ny - .5)) for j in range(ny + 1) for i in range(nx + 1)], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], pm, 1); uv = PAP.data.uv_layers.new(name='UVMap')
    for p in PAP.data.polygons:
        for li in p.loop_indices: v = PAP.data.vertices[PAP.data.loops[li].vertex_index].co; uv.data[li].uv = (v.x / PW + .5, v.z / PH + .5)
    for v in PAP.data.vertices: x_, z_ = v.co.x / PW, v.co.z / PH; v.co.y = -.008 * (4 * x_ * x_)
    PCO = [v.co.copy() for v in PAP.data.vertices]; ZF = PH * (.5 - 800 / 1400)
    def fold(a):
        for v, c in zip(PAP.data.vertices, PCO):
            q = c.copy()
            if c.z < ZF: l_ = ZF - c.z; q.z = ZF - l_ * cos(rad(a)); q.y = c.y + l_ * sin(rad(a)) + (.006 if a > 90 else 0)
            v.co = q
        PAP.data.update()
if 'beast' in NEED:
    BS = clay('beast', (.018, .014, .020), rough=.62, sss=0, bump=1, thumb=.9, scale=.25, coat=.05); BN = clay('bnail', (.16, .13, .10), rough=.35); DK = emissive('black', (0, 0, 0), 0); BHL = {}
    for tag in 'LR': BHL[tag] = hand('bh' + tag, tag, 'hook', BS, BN, thin=.80, long=1.45); BHL[tag].parent = GT
    o = mesh('void', [(-6, 4.6, -2), (6, 4.6, -2), (6, 4.6, 14), (-6, 4.6, 14)], [(0, 1, 2, 3)], DK); par(o, GT) if 0 else setattr(o, 'parent', GT); EYEB = C.empty('EYEB', (0, 4.0, 6.6), GT); ER = emissive('br', (1, .16, .01), 0); EW = stone('ebw', (.50, .40, .22), 1.7); EWL = C.point_light('eyel', (0, 0, 0), 0, 8, (1, .62, .30)); o = sphere('bw', 1, (0, 0, 0), (1.9, 1.9, 1.9), EW, 64, 32); o.parent = EYEB
    for nm, r_, y_, m_ in (('bi', (1.0, .40, 1.0), -1.66, ER), ('bi2', (.80, .40, .80), -1.74, emissive('br2', (1, .45, .05), 0)), ('bp', (.25, .42, .90), -1.90, DK)): o = sphere(nm, 1, (0, y_, 0), r_, m_); o.parent = EYEB
