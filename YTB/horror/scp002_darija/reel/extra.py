# pieces only some shots need
def fireclay(nm, c0, c1, e):
    m = bpy.data.materials.new(nm); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*[q * .5 for q in c1], 1); p.inputs['Roughness'].default_value = .9; tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], n.inputs['Vector']); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = -.75; L.new(lw.outputs['Facing'], a.inputs[0]); L.new(n.outputs['Fac'], a.inputs[2]); r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.elements[0].position = .02; cr.elements[0].color = (*[q * .10 for q in c1], 1); cr.elements[1].position = .52; cr.elements[1].color = (*c0, 1); q = cr.elements.new(.26); q.color = (*c1, 1); L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; L.new(n.outputs['Fac'], b.inputs['Height']); L.new(b.outputs['Normal'], p.inputs['Normal']); return m
if 'puff' in NEED:
    PM = [fireclay('pf0', (1, .80, .38), (1, .38, .05), 3.6), fireclay('pf1', (1, .50, .10), (1, .15, .01), 2.6), fireclay('pf2', (1, .22, .02), (.35, .03, .005), 1.6), clay('smk', (.030, .026, .026), rough=1, sss=0, bump=.8, thumb=0, scale=.05)]; PUF = []; r = random.Random(3); base_ = [sphere('pfb', 1, mat=PM[0], segs=56, rings=28) for _ in range(4)]
    for i, b in enumerate(base_):
        bm = bmesh.new(); bm.from_mesh(b.data)
        for v in bm.verts: q = v.co.copy(); v.co *= 1 + .16 * sin(q.x * 4 + i) * cos(q.y * 5 + i * 2) + .10 * sin(q.z * 8 + i) * cos(q.x * 7)
        bm.to_mesh(b.data); bm.free(); smooth(b)
    for i in range(170): o = bpy.data.objects.new('pf', base_[i % 4].data); bpy.context.collection.objects.link(o); o.material_slots[0].link = 'OBJECT'; o.hide_render = True; PUF.append((o, Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.25, .9))).normalized() * r.uniform(.3, 1), r.uniform(.5, 1.1), r.uniform(0, 6)))
    for b in base_: b.hide_render = True; b.location.z = -9999
    BLAST = C.point_light('blast', (0, 0, 0), 0, 1, (1, .45, .14))
def burst(a, b, c, size, t, rise=.6):
    for i in range(a, b):
        o, dv, rr_, ph = PUF[i]; tt = t - .04 * (i % 4)
        if tt < 0 or tt > 2.2 * rr_: o.hide_render = True; continue
        o.hide_render = False; g = 1 - math.exp(-tt * 5); m = 0 if tt < .13 * rr_ else 1 if tt < .30 * rr_ else 2 if tt < .50 * rr_ else 3; o.material_slots[0].material = PM[m]; o.location = Vector(c) + dv * size * g + Vector((0, 0, rise * size * tt * .8)); q = size * .42 * rr_ * (.35 + .8 * g) * max(.05, 1 - max(0, tt - .9 * rr_) / (1.3 * rr_)); o.scale = (q, q, q * .92); o.rotation_euler = (ph + tt, ph, tt * 2)
if 'hills' in NEED:
    GR = clay('grass', (.050, .085, .035), rough=.95, sss=0, bump=.5, thumb=.3, scale=.03, bumpdist=6); GR2 = clay('grass2', (.030, .052, .034), rough=.95, sss=0, bump=.5, thumb=.3, scale=.02, bumpdist=6); hz_ = lambda x, y: .5 * sin(x * .16 + 1.0) * cos(y * .13) + .25 * sin(x * .37 + y * .21); n_ = 180
    def land(nm, x0, x1, y0, y1, fn, mat, n=n_): return mesh(nm, [(lerp(x0, x1, i / n), lerp(y0, y1, j / n), fn(lerp(x0, x1, i / n), lerp(y0, y1, j / n))) for j in range(n + 1) for i in range(n + 1)], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat)
    cr_ = lambda x, y: -1.5 * math.exp(-((x - 3.4) ** 2 + (y - 22) ** 2) / 11) + .9 * math.exp(-((math.hypot(x - 3.4, y - 22) - 4.6) / 1.1) ** 2) if SHOT == 'crater' else 0
    land('g1', -40, 40, -4, 60, lambda x, y: hz_(x, y) + cr_(x, y), GR); land('g2', -90, 90, 48, 110, lambda x, y: 3.5 + 4.5 * sin(x * .07 + 1) * sin((y - 48) * .05) + 2 * sin(x * .17), GR2)
    HWL = clay('hwall', (.50, .46, .38), rough=.9, scale=.05); HRF = clay('hroof', (.33, .09, .045), rough=.9, scale=.06, bump=.8); HWI = emissive('hwin', (1, .55, .18), 5); TRK = clay('trunk', (.08, .045, .025), rough=.95, scale=.1); LEF = clay('leaf', (.035, .075, .028), rough=.95, bump=.9, thumb=.8, scale=.06)
    def house(x, y, s, rz):
        e = C.empty('HOUSE', (x, y, hz_(x, y) - .1)); P = [rounded_box('hw', (3.4, 2.8, 2.5), (0, 0, 1.2), .12, HWL), rounded_box('hd', (.7, .1, 1.3), (.7, -1.42, .75), .04, TRK), rounded_box('hi', (.65, .08, .65), (-.75, -1.42, 1.45), .05, HWI), rounded_box('ch', (.45, .45, 1.1), (.9, .4, 3.5), .05, HWL)] + [rounded_box('hr', (4.0, 2.15, .28), (0, sy * .80, 2.95), .08, HRF, (rad(-sy * 40), 0, 0)) for sy in (-1, 1)] + [mesh('gab', [(sx * 1.68, -1.3, 2.3), (sx * 1.68, 1.3, 2.3), (sx * 1.68, 0, 3.4)], [(0, 1, 2)], HWL) for sx in (-1, 1)]
        for o in P: o.parent = e
        e.scale = (s,) * 3; e.rotation_euler = (0, 0, rad(rz)); l = C.point_light('hl', (x - .8 * s, y - 2.2 * s, 1.6), 60, .3, (1, .55, .2)); return e
    def tree(x, y, s, k): e = C.empty('TREE', (x, y, hz_(x, y))); cylinder('tk', .16, 1.6, (0, 0, .7), 16, TRK).parent = e; r__ = random.Random(k); [setattr(o, 'parent', e) for o in [fuse('lf', [E(r__.uniform(-.7, .7), r__.uniform(-.6, .6), 2.0 + r__.uniform(-.4, .9), *([r__.uniform(.45, .75)] * 3)) for _ in range(9)], .08, LEF, 2)]]; e.scale = (s,) * 3
    if SHOT == 'fall': house(-4.2, 20, 1, 20); house(7.5, 25, 1, -18); house(-9.5, 30, 1.1, 8); [tree(*a) for a in ((-7.3, 17, 1.0, 1), (-1.2, 26, 1.1, 2), (6.0, 15, 1.1, 3), (11, 22, 1.2, 4), (-3.3, 33, 1.2, 5))]
    else: house(-2.6, 19.5, 1, 24); [tree(*a) for a in ((-6.6, 21, 1.1, 1), (9.3, 27, 1.3, 4), (-.3, 30, 1.2, 5))]
    ROCKM = clay('rock', (.06, .05, .05), rough=.95, sss=0, bump=1, thumb=1, scale=.02, bumpdist=40); ROCK = C.empty('ROCK'); o = sphere('rk', 2.3, segs=64, rings=40, mat=ROCKM); C.add_lumps(o, 1.1, size=1.2); o.parent = ROCK
    if SHOT == 'crater':
        show(ROCK, False); BF = flesh('ballf', (.40, .11, .09), (.17, .012, .03), .5, vs=.9); nu, nv = 120, 80; V = np.array([(cos(2 * pi * i / nu) * cos(pi * (j / nv - .5)), sin(2 * pi * i / nu) * cos(pi * (j / nv - .5)), sin(pi * (j / nv - .5))) for j in range(nv + 1) for i in range(nu + 1)]); BL2 = Skin('ball2', np.array((3.4, 22, 1.15)) + V * np.array((2.55, 2.4, 2.25)), V, nu, nv, BF, V[:, 0], seed=2); r__ = random.Random(6)
        for i in range(16): a = 2 * pi * i / 16 + r__.uniform(-.15, .15); rr = r__.uniform(2.5, 3.5); o = sphere('sh', r__.uniform(.35, .85), (3.4 + rr * cos(a), 22 + rr * sin(a), .25 + r__.uniform(-.2, .5)), (1, .8, .55), ROCKM, 14, 8); o.rotation_euler = (r__.uniform(-.8, .8), r__.uniform(-.8, .8), a)
        MAN = C.empty('MAN', (-.35, 16.8, hz_(-.35, 16.8))); q = globals()['figure'](clay('jel', (.16, .11, .07), rough=.9, scale=.3), HAIR, 1.0); q.parent = MAN; sphere('ln', .10, (.42, .12, .60), mat=HWI, segs=16, rings=10).parent = MAN; C.point_light('lnl', (.05, 16.9, .8), 25, .1, (1, .6, .25)); MAN.rotation_euler = (0, 0, rad(-35))
    bg.inputs[0].default_value = (.012, .020, .050, 1); bg.inputs[1].default_value = 1.0; STAR = emissive('star', (.7, .82, 1), 6); r__ = random.Random(9); [sphere('st', r__.uniform(.10, .28), (r__.uniform(-170, 170), 300, r__.uniform(18, 190)), mat=STAR, segs=8, rings=6) for _ in range(150)]; MN = C.area_light('moonh', (-30, -20, 45), (0, 25, 0), 42000, 7, (.42, .58, 1))
def hills(f, cr=False, t=0):
    if cr: vein(BF, 1); BL2.breathe(t, .14, .06, 3.2); MAN.rotation_euler = (rad(-6), 0, rad(-35))
if 'fig' in NEED:
    cs_ = [COAT_H, COAT_S, clay('c3', (.38, .32, .22), rough=.5), clay('c4', (.10, .12, .22), rough=.5), COAT_H, clay('c6', (.20, .25, .10), rough=.5), clay('c7', (.30, .06, .04), rough=.5)]; hs_ = [HAIR, clay('hb', (.10, .045, .02), rough=.7, bump=.6), HAIR, clay('hg', (.20, .19, .18), rough=.7, bump=.6), HAIR, HAIR, HAIR]; FH = [1, .96, 1.05, .93, 1.02, .98, 1.04]; FIGS = [figure(cs_[i], hs_[i], FH[i]) for i in range(7)]
if SHOT == 'karim':
    KH = hand('khand', 'R', 'grip', bar=.024 - 0.0); mid, d_, r_ = RINGP['khand']; n, k = 48, 10; rr = r_ * 1.10; w_ = r_ * .30
    e = C.empty('KR', mid, KH); e.rotation_euler = Vector(d_).to_track_quat('Z', 'X').to_euler(); o = mesh('rg', [((rr + w_ * .55 * cos(b)) * cos(a), (rr + w_ * .55 * cos(b)) * sin(a), w_ * 1.25 * sin(b)) for a in [2 * pi * i / n for i in range(n)] for b in [2 * pi * j / k for j in range(k)]], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], SILVER); o.parent = e
    upv = Vector((0, .35, 1)); upv = (upv - d_ * upv.dot(d_)).normalized(); sphere_ = lambda nm, r, m, sc_, h_: (lambda o: (setattr(o, 'parent', KH), setattr(o, 'location', mid + upv * h_)))(sphere(nm, r, (0, 0, 0), sc_, m, 24, 12)); sphere_('kb', rr * .74, SILVER, (1, 1, .42), rr * 1.16); sphere_('kg', rr * .62, GEM, (1, 1, .60), rr * 1.34)
    m_ = None
    for q_ in [KH] + list(KH.children_recursive):
        if q_.type == 'MESH' and len(q_.data.vertices) > 3000: m_ = q_.modifiers.new('sm', 'SMOOTH'); m_.factor = .5; m_.iterations = 50; d_s = q_.modifiers.new('fat', 'DISPLACE'); d_s.strength = .0035; d_s.mid_level = 0
    KCO = clay('kcoat', (.40, .33, .22), rough=.5, bump=.25, scale=.35, coat=.2); KA = C.empty('KA'); o = rings('kslv', [(lambda a, z=z, r=r: (r * (1 + .05 * cos(5 * a + z * 9)) * sin(a), r * (1 + .05 * cos(5 * a + z * 9)) * cos(a), z)) for z, r in ((0, .030), (.08, .046), (.085, .092), (.12, .100), (.3, .105), (.6, .115), (1, .13))], 48, KCO, 1, thick=.006); o.parent = KA; FARM_K = KA
if 'ham' in NEED and SHOT != 'karim':
    WAT = bpy.data.materials.new('sweat'); WAT.use_nodes = True; p = WAT.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (1, .93, .88, 1); p.inputs['Transmission Weight'].default_value = 1; p.inputs['IOR'].default_value = 1.33; p.inputs['Roughness'].default_value = .03; p.inputs['Coat Weight'].default_value = 1; SWT = []
    for p0 in ((.098, .117, .135), (-.085, .130, .140), (.030, .158, .130), (-.118, .075, .085)): o = sphere('sw', .0052, (0, 0, 0), (1, .6, 1.6), WAT, 16, 10); o.hide_render = True; SWT.append((o, p0))
    RDL = HA.RD.location.copy()
if 'room' in NEED: RINGE = RINGS_[0]
if SHOT == 'rug2':
    LK = None
    def hairlock(tip, up, on):
        "the strands he lifts out of the rug"
        global LK
        if LK: bpy.data.objects.remove(LK, do_unlink=True)
        r = random.Random(4); Q_ = []
        for i in range(90):
            b = Vector((.13 + r.uniform(-.10, .10), 1.55 + r.uniform(-.07, .07), .035)); e = Vector(tip) + Vector((r.uniform(-.008, .008), r.uniform(-.008, .008), .0)); fl = b + Vector((r.uniform(-.09, .09), r.uniform(-.08, .08), .012)); e = fl.lerp(e, min(1, up * 1.02)) if on else fl; m_ = b.lerp(e, .5) + Vector((r.uniform(-.02, .02), r.uniform(-.02, .02), -.015 * up + .008)); Q_.append([b * (1 - u) ** 2 + m_ * 2 * u * (1 - u) + e * u * u for u in [k / 11 for k in range(12)]])
        LK = hairs('lock', Q_, HM[0], .0016)
