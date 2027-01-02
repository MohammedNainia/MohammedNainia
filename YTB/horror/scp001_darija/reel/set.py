"""SCP-001 Darija reel: the clay set, puppets and helpers. Used by reel.py (exec). No keyframes: every frame is posed by Python, then rendered."""
import bpy, bmesh, sys, os, math, random
import numpy as np
from math import sin, cos, pi, atan, radians as rad
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(H, '..', '..', '..', '..', '.claude', 'skills', 'blender-claymation', 'scripts'))
import claylib as C
from claylib import clay, emissive, glossy_black, sphere, cylinder, rounded_box, ease, ease_out_back, seg, lerp, smooth, assign
C.reset(); sc = C.setup_render(res=RES, samples=SPP, frames=60); random.seed(4)
def key(ob, f, loc=None, rot=None, scale=None):
    if loc is not None: ob.location = loc
    if rot is not None: ob.rotation_euler = rot
    if scale is not None: ob.scale = scale

# ------------------------------------------------ helpers
def mesh(name, v, f, mat=None, sub=0, thick=0):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); smooth(ob)
    if thick: m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = 1
    if sub: m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = sub
    if mat: assign(ob, mat)
    return ob
def rings(name, R, n=48, mat=None, sub=1, cap=False, thick=0):
    "R: list of functions/points: each ring is a function of angle a -> (x,y,z). Adds a 'u' attribute (angle) for stripes"
    v = [r(2 * pi * i / n) for r in R for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(R) - 1) for i in range(n)]
    if cap: f += [tuple(range(n))[::-1], tuple(range((len(R) - 1) * n, len(R) * n))]
    ob = mesh(name, v, f, mat, 0, thick); a = ob.data.attributes.new('u', 'FLOAT', 'POINT')
    for i in range(len(v)): a.data[i].value = abs(((i % n) / n) * 2 - 1)
    if sub: m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = sub
    return ob
def fuse(name, parts, voxel, mat, smoothit=8):
    "join spheres and melt them into one skin"
    for o in bpy.context.view_layer.objects.selected: o.select_set(False)
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in parts:
        me = o.evaluated_get(dg).to_mesh(); me.transform(o.matrix_world); bm.from_mesh(me); o.evaluated_get(dg).to_mesh_clear()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    for o in parts: bpy.data.objects.remove(o, do_unlink=True)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True
    m = ob.modifiers.new('sm', 'SMOOTH'); m.iterations = smoothit; m.factor = .5
    assign(ob, mat); return ob
def empty(name, loc=(0, 0, 0), parent=None):
    "empty at a WORLD position, parented without moving (nothing is rotated while building)"
    bpy.context.view_layer.update(); w0 = parent.matrix_world.translation if parent else Vector((0, 0, 0)); e = C.empty(name, Vector(loc) - w0, parent); bpy.context.view_layer.update(); return e
def E(x, y, z, sx, sy, sz, rot=None):
    o = sphere('p', 1, (x, y, z), (sx, sy, sz), segs=32, rings=16)
    if rot: o.rotation_euler = rot
    bpy.context.view_layer.update(); return o
def capsule(p, q, r1, r2, n=14):
    p, q = Vector(p), Vector(q); return [E(*p.lerp(q, i / (n - 1)), *([lerp(r1, r2, i / (n - 1))] * 3)) for i in range(n)]
def par(o, p): bpy.context.view_layer.update(); return C.parent(o, p)
def striped(name, c1, c2, n, rough=.85):
    m = clay(name, c1, rough=rough, sss=.02, bump=.25, thumb=.12, scale=.35); nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'u'; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = n; fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .72
    L.new(a.outputs['Fac'], mu.inputs[0]); L.new(mu.outputs[0], fr.inputs[0]); L.new(fr.outputs[0], gt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*c1, 1); mx.inputs['B'].default_value = (*c2, 1); L.new(gt.outputs[0], mx.inputs['Factor']); L.new(mx.outputs['Result'], p.inputs['Base Color']); return m
def wind(ob, empty_, strength, size):
    t = bpy.data.textures.new(ob.name + 'w', 'CLOUDS'); t.noise_scale = size; m = ob.modifiers.new('wind', 'DISPLACE'); m.texture = t; m.texture_coords = 'OBJECT'; m.texture_coords_object = empty_; m.strength = strength; m.mid_level = .5; return m

# ------------------------------------------------ materials
SKIN = clay('skin', (.42, .215, .12), rough=.55, sss=.14, bump=.22, thumb=.14, scale=.33); SKIND = clay('skin_d', (.33, .15, .085), rough=.6, scale=.33)
HAIR = clay('hair', (.018, .012, .010), rough=.7, bump=.6, thumb=.6, scale=.5); LIP = clay('lip', (.30, .11, .085), rough=.45, scale=.4)
SCI = 'sci' in NEED; DJ = clay('coat', (.20, .235, .215), rough=.85, sss=.02, bump=.3, thumb=.15, scale=.35) if SCI else striped('djellaba', (.33, .235, .15), (.085, .045, .03), 15); HOOD = striped('hood', (.36, .26, .165), (.09, .048, .03), 9); IN = clay('inner', (.06, .035, .025), rough=.9)
BRASS = clay('brass', (.55, .33, .09), rough=.28, sss=0, bump=.12, thumb=.1, scale=.5); BRASS.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .85
WOOD = clay('wood', (.10, .05, .025), rough=.7, scale=.5); WHITE = clay('eyew', (.80, .76, .68), rough=.22, sss=.05, bump=.02, coat=.5); IRIS = clay('iris', (.075, .028, .008), rough=.2, bump=.02, coat=.7); BLACK = glossy_black(); GLINT = emissive('glint', (1, .85, .6), 6); DARK = emissive('dark', (.012, .003, .003), 1); TEETH = clay('teeth', (.75, .68, .55), rough=.35, bump=.05)
SAND = clay('sand', (.21, .125, .066), rough=.95, sss=0, bump=.35, thumb=.05, scale=.04); STONE = clay('stone', (.115, .105, .12), rough=.88, sss=0, bump=1.0, thumb=.9, scale=.008, bumpdist=220); BAB = clay('bab', (.17, .115, .085), rough=.9, sss=0, bump=.9, thumb=.6, scale=.006, bumpdist=180)
SLIT = emissive('slit', (1, .42, .08), 0.0); CRACK = emissive('crack', (1, .36, .08), 2.5)

# ------------------------------------------------ hands: palm, 4 fingers of 3 bones with real lengths, opposed thumb, nails.
# local axes: +Y fingers, +Z back of the hand, palm looks at -Z. Thumb side: right hand -X, left hand +X
NAIL = clay('nail', (.52, .30, .20), rough=.35, bump=.05); FK = [(.032, .084, (.036, .023, .018)), (.0108, .089, (.040, .026, .019)), (-.0108, .086, (.037, .024, .018)), (-.032, .077, (.029, .018, .016))]
def hand(nm, side, pose, mat=None, nail=None, bar=.03, thin=1.0, long=1.0, claw=False):
    t = 1 if side == 'L' else -1; rf = .0098 * thin; P = []; NL = []
    for i in range(5):                                                                     # palm: a soft slab, thicker at the heel and under the thumb
        for j in range(4): P.append(E(t * (.031 - .0207 * j) * (.86 + .035 * i), .012 + .016 * i, -.001 - .002 * (i < 2), .0145 * (.7 + .3 * thin), .014, .0135 * (.75 + .25 * thin)))
    P += [E(t * .027, .026, -.008, .016, .024, .014), E(-t * .024, .026, -.006, .013, .026, .012)] + capsule((0, -.034, 0), (0, .012, 0), .0225 * (.6 + .4 * thin), .025 * (.6 + .4 * thin), 12)
    for k, (x, y, ln) in enumerate(FK):
        ln = [q * long for q in ln]; x *= t; p = Vector((x, y, 0)); yaw = {'open': 15, 'fear': 19, 'rest': 4}.get(pose, 0) * (1.5 - k) / 1.5 * t
        if pose in ('grip',): R_ = bar + rf; B = [atan(.030 / R_) + atan(ln[0] / 2 / R_), atan(ln[0] / 2 / R_) + atan(ln[1] / 2 / R_), atan(ln[1] / 2 / R_) + atan(ln[2] / 2 / R_)]
        else: B = [rad(v) for v in {'open': (4, 10, 8), 'fear': (-8, 26, 22), 'rest': (22 + 5 * k, 26, 16), 'fist': (78, 88, 55), 'pinch': (48 + 4 * k, 42, 24), 'hook': (26, 46, 40), 'hold': (-3, 2, 3)}[pose]]
        a = 0; r = rf * (1.0 if k < 3 else .88)
        for j in range(3):
            a += B[j]; d = Vector((sin(rad(yaw)) * cos(a), cos(rad(yaw)) * cos(a), -sin(a))); q = p + d * ln[j]; r2 = r * (.93 if j < 2 else (.25 if claw else .86)); P += capsule(p, q, r * 1.04, r2, 9); P.append(E(*p, r * 1.10, r * 1.10, r * 1.10))
            if j == 2 and not claw: up = d.cross(Vector((1, 0, 0))); up = up if up.length > .1 else Vector((0, 0, 1)); up.normalize(); up = -up if up.dot(Vector((0, sin(a), cos(a)))) < 0 else up; NL.append((q - d * r * .1 + up * r * .62, d, up, r))
            p, r = q, r2
    b = Vector((t * .032, .020, -.006)); r = rf * 1.18
    if pose in ('grip', 'fist'):
        rr_ = (bar if pose == 'grip' else .012) + r; c = Vector((0, .070, -.013 - rr_ + r)); T = [b] + [Vector((t * lerp(.036, .018, u), c.y - rr_ * 1.12 * cos(lerp(-.25, 1.25 * long, u)), c.z - rr_ * 1.12 * sin(lerp(-.25, 1.25 * long, u)))) for u in (.25, .62, 1)]
    else:
        v = {'open': ((.72, .62, -.25), (.62, .76, -.10), (.50, .86, -.02)), 'fear': ((.80, .52, -.25), (.80, .60, .0), (.66, .72, .12)), 'rest': ((.42, .78, -.46), (.22, .88, -.40), (.05, .92, -.36)), 'pinch': ((.30, .72, -.62), (.05, .86, -.50), (-.10, .90, -.40)), 'hold': ((.30, .50, -1.05), (.02, 1, -.04), (-.10, 1, .12)), 'hook': ((.6, .6, -.5), (.35, .75, -.55), (.1, .8, -.6))}[pose]; T = [b]
        for (vx, vy, vz), l_ in zip(v, (.036, .030, .022)): T.append(T[-1] + Vector((vx * t, vy, vz)).normalized() * l_ * (long * .5 + .5))
    for j in range(3): r2 = r * (.95 if j < 2 else (.3 if claw else .88)); P += capsule(T[j], T[j + 1], r, r2, 9); P.append(E(*T[j], r * 1.06, r * 1.06, r * 1.06)); r = r2
    if not claw: d = (T[3] - T[2]).normalized(); up = Vector((t * .55, -.1, .8)); up = (up - d * up.dot(d)).normalized(); NL.append((T[3] - d * r * .1 + up * r * .62, d, up, r))
    root = C.empty(nm); h = fuse(nm + 'm', P, .0024, mat or SKIN, 3); h.parent = root
    for q, d, up, r in NL:
        o = sphere('nail', 1, q, (r * .66, r * .80, r * .34), nail or NAIL, 16, 8); x = d.cross(up).normalized(); o.rotation_euler = Matrix((x, d, up)).transposed().to_euler(); o.parent = root
    return root
def orient(y, z): y = Vector(y).normalized(); z = Vector(z); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); return Matrix((x, y, z)).transposed()
def place(o, loc, y, z, s=1.0): o.location = loc; o.rotation_euler = orient(y, z).to_euler(); o.scale = (s,) * 3
def show(o, v=True):
    for q in [o] + list(o.children_recursive): q.hide_render = not v

if 'yas' in NEED:
    # ------------------------------------------------ Yassine. He faces +Y. Root at the feet.
    ROOT = empty('ROOT'); BODY = empty('BODY', (0, 0, .95), ROOT); WIND = empty('WIND')
    def rob(z, rx, ry, k, dy=0):
        return lambda a: ((rx * (1 + k * cos(9 * a + z * 2))) * sin(a), dy + (ry * (1 + k * cos(9 * a + z * 2))) * -cos(a), z)
    torso = rings('torso', [rob(.02, .40, .38, .09), rob(.3, .36, .33, .085), rob(.6, .32, .28, .065), rob(.85, .285, .24, .04), rob(1.05, .27, .22, .025), rob(1.2, .275, .205, .012), rob(1.31, .25, .185, .0), rob(1.385, .17, .15, 0), rob(1.43, .11, .115, 0)], 72, DJ, 1)
    wind(torso, WIND, .035, .22); par(torso, BODY)
    cowl = rings('cowl', [(lambda a, r=r, z=z, d=d: (r * 1.12 * sin(a), d - r * cos(a), z - .035 * cos(a))) for r, z, d in ((.225, 1.25, .0), (.235, 1.295, .0), (.205, 1.345, .0), (.155, 1.365, .0), (.125, 1.34, .0))], 48, HOOD, 1, thick=.012); par(cowl, BODY)
    placket = [sphere(f'bt{i}', .0095, (0, .222 - i * .0035 + .008 * (i > 2), 1.27 - i * .042), mat=HAIR, segs=16, rings=8) for i in range(6)]
    for b in placket: par(b, BODY)

    NECK = empty('NECK', (0, -.01, 1.42), BODY); HEAD = empty('HEAD', (0, 0, 1.62), NECK)
    Z = 1.62
    def hE(x, y, z, sx, sy, sz, rot=None): return E(x, y, Z + z, sx, sy, sz, rot)
    skin = fuse('face', [hE(0, -.01, .045, .145, .155, .155), hE(0, .035, -.075, .108, .112, .105), hE(0, .075, -.135, .058, .058, .042), hE(0, .143, .030, .021, .030, .052, (rad(-20), 0, 0)), hE(0, .164, .002, .022, .030, .040, (rad(-24), 0, 0)), hE(0, .118, .078, .036, .026, .022), hE(0, .196, -.028, .031, .034, .029), hE(.026, .172, -.034, .021, .024, .019), hE(-.026, .172, -.034, .021, .024, .019),
        hE(.074, .086, -.044, .044, .042, .042), hE(-.074, .086, -.044, .044, .042, .042), hE(.056, .108, .092, .050, .034, .022, (0, rad(-6), rad(-22))), hE(-.056, .108, .092, .050, .034, .022, (0, rad(6), rad(22))), *capsule((0, 0, 1.40), (0, 0, 1.54), .068, .07, 4)], .005, SKIN, 14); par(skin, HEAD)
    EY = {}
    for s in (-1, 1):
        e = empty(f'EYE{s}', (s * .060, .122, Z + .036), HEAD); bpy.context.view_layer.update(); ex, ey, ez = s * .060, .122, Z + .036
        par(sphere('ball', .041, (ex, ey, ez), (1, .92, 1.06), WHITE), HEAD)
        g = empty(f'GAZE{s}', (ex, ey, ez), HEAD); par(sphere('iris', .0195, (ex, ey + .0255, ez), (1, .72, 1), IRIS, 32, 16), g); pu = sphere('pupil', .0115, (ex, ey + .0345, ez), (1, .62, 1), BLACK, 24, 12); par(pu, g); par(sphere('gl', .0027, (ex - .009, ey + .0385, ez + .011), mat=GLINT, segs=12, rings=6), g)
        L = {}
        for nm, sg in (('up', 1), ('lo', -1)):                         # lids: half shells that roll over the ball
            o = sphere('lid', .0445, (0, 0, 0), (1.03, .97, 1.06), SKIN if sg > 0 else SKIND, 32, 24); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, sg), clear_inner=True); bm.to_mesh(o.data); bm.free()
            m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0045; p = empty(f'LID{nm}{s}', (ex, ey, ez), HEAD); o.parent = p; L[nm] = p
        br = fuse(f'brow{s}', [E(ex + s * (-.030 + .0125 * i), .158 - .0035 * i * i * .55, Z + .098 + .0048 * i - .0016 * i * i, .0125, .0085, .0098 - .0007 * i) for i in range(6)], .0035, HAIR, 2); bp = empty(f'BROW{s}', (ex, .15, Z + .10), HEAD); par(br, bp)
        EY[s] = dict(gaze=g, up=L['up'], lo=L['lo'], brow=bp, pupil=pu)
    beard = fuse('beard', [hE(.097 * sin(a) * (1 - .12 * abs(cos(a))), .018 + .098 * cos(a), -.105 - .032 * max(0, cos(a)) + .030 * abs(sin(a)) ** 3, .029, .026, .036) for a in [rad(x) for x in range(-105, 106, 14)]] + [hE(0, .118, -.158, .034, .028, .030)], .006, HAIR, 3)
    C.add_lumps(beard, .012, 3, .012); par(beard, HEAD)
    stache = fuse('stache', [hE(s * (.008 + .0115 * i), .170 - .0042 * i - .0012 * i * i, -.066 - .0012 * i * i, .0115, .0105, .0095 - .0008 * i) for s in (-1, 1) for i in range(5)], .0035, HAIR, 2); par(stache, HEAD)
    MOUTH = empty('MOUTH', (0, .142, Z - .092), HEAD); mo = sphere('mo', .03, (0, .142, Z - .092), (.95, .42, .6), DARK, 32, 16); par(mo, MOUTH)
    lp = mesh('lips', *(lambda n, k: ([((.030 + .0062 * cos(b)) * cos(a), .0045 + .0068 * sin(b) * 1.1 - .010 * abs(cos(a)) ** 3, (.0185 + .0058 * cos(b)) * sin(a)) for a in [2 * pi * i / n for i in range(n)] for b in [2 * pi * j / k for j in range(k)]], [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]))(40, 10), LIP, 1)
    lp.location = (0, .148, Z - .092); par(lp, MOUTH); tt = sphere('teeth', .02, (0, .147, Z - .082), (.95, .32, .28), TEETH, 24, 12); par(tt, MOUTH)
    HOODP = empty('HOODP', (0, -.05, Z - .12), HEAD)
    def hr(y, cz, rx, rz, sag=0): return lambda a: (rx * sin(a), y + sag * (1 - cos(a)) * .5, Z + cz - rz * cos(a) * (1.0 if cos(a) < 0 else 1.06))
    hood = rings('hoodm', [hr(.092, .005, .150, .215, -.035), hr(.120, .006, .168, .236, -.045), hr(.085, .008, .184, .245, -.03), hr(.02, .01, .192, .245), hr(-.06, .018, .186, .235), hr(-.13, .04, .155, .205), hr(-.195, .085, .108, .150), hr(-.245, .135, .060, .090), hr(-.285, .18, .024, .040), hr(-.30, .20, .006, .01)], 56, HOOD, 2, thick=.010)
    wind(hood, WIND, .022, .12); par(hood, HOODP)
    lin = rings('lining', [hr(.088, .005, .149, .212, -.035), hr(.0, .01, .176, .23), hr(-.10, .03, .150, .20), hr(-.17, .06, .08, .1)], 48, IN, 1); par(lin, HOODP)

    # telescope on a tripod, right eye at the eyepiece
    TEL = empty('TEL', (.060, .62, 1.50), ROOT); d = Vector((.0, 1, .13)).normalized(); rx = math.atan2(d.y, d.z); eyep = Vector((.060, .205, 1.655))
    def tube(r, a, b, mat):
        p = eyep + d * ((a + b) / 2); o = cylinder('tube', r, b - a, p, 40, mat, (-rx, 0, 0)); m = o.modifiers.new('b', 'BEVEL'); m.width = .004; m.segments = 2; smooth(o); m.limit_method = 'ANGLE'; par(o, TEL); return o
    tube(.024, 0, .05, BLACK); tube(.017, .05, .16, BRASS); tube(.027, .15, .18, BRASS); tube(.032, .18, .62, WOOD); tube(.037, .60, .635, BRASS); tube(.041, .635, 1.02, BRASS); tube(.048, 1.0, 1.05, BRASS)
    LEGS = empty('LEGS', (0, 0, 0), ROOT)
    for a in (20, 140, 260):
        b = Vector((.060 + .42 * sin(rad(a)), .66 + .42 * cos(rad(a)), 0)); t = Vector((.060, .66, 1.63)); o = cylinder('leg', .014, (t - b).length, (b + t) / 2, 20, WOOD); o.rotation_euler = (t - b).to_track_quat('Z', 'Y').to_euler(); par(o, LEGS)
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
        bpy.context.view_layer.update(); h = yhand(tag, pose, **k); show(h); W = Vector(W); S = BODY.matrix_world @ (SH[tag] - Vector((0, 0, .95))); place(h, W, fy, bz, 1.18); a, b = .29, .30; d = W - S; D = min(d.length, a + b - .004); u = d.normalized(); pl = Vector(pole); pl = (pl - u * pl.dot(u)).normalized(); x = (a * a - b * b + D * D) / (2 * D); El = S + u * x + pl * math.sqrt(max(0, a * a - x * x))
        p0 = W - Vector(fy).normalized() * .034; v_ = El - p0; fa = FARM[tag]; fa.location = p0; fa.rotation_euler = v_.to_track_quat('Z', 'Y').to_euler(); fa.scale = (1, 1, v_.length); fa.hide_render = False
        Wc = W - Vector(fy).normalized() * .045; pts = []; rs = []
        for i in range(NS):
            t = i / (NS - 1); q = S.lerp(El, min(1, t * 2)) if t < .5 else El.lerp(Wc, t * 2 - 1); k_ = math.exp(-((t - .5) / .14) ** 2) * .32; q = q.lerp((S.lerp(El, .72) + El.lerp(Wc, .28)) / 2, k_); pts.append(q); rs.append(lerp(.088, .070, ease(t * 1.6)) + .022 * ease((t - .55) / .45))
        pts[0] = S.lerp(Vector((BODY.matrix_world.translation.x, BODY.matrix_world.translation.y, S.z)), .28); me = SLV[tag].data; inv = SLV[tag].matrix_world.inverted(); co = []; xa = None
        for i in range(NS):
            tg = (pts[min(i + 1, NS - 1)] - pts[max(i - 1, 0)]).normalized(); xa = (Vector((1, 0, 0)) if abs(tg.x) < .9 else Vector((0, 1, 0))) if xa is None else xa; xa = (xa - tg * xa.dot(tg)).normalized(); ya = tg.cross(xa); droop = .030 * ease((i / (NS - 1) - .6) / .4)
            for j in range(NA):
                an = 2 * pi * j / NA; r = rs[i] * (1 + .045 * cos(5 * an + i * .5) + .02 * sin(3 * an + i + wob)); v = pts[i] + xa * r * sin(an) + ya * r * cos(an); dn = (v - pts[i]).normalized().z; v.z -= droop * max(0, -dn); co += list(inv @ v)
        me.vertices.foreach_set('co', co); me.update()
    for q in 'RL': sleeve(q)


# ------------------------------------------------ the desert
def dune(x, y):
    h = .55 * sin(x * .16 + 1.2 * sin(y * .05)) * cos(y * .11 + .6) + .28 * abs(sin(x * .11 - y * .16 + 1)) ** .7 - .25; r = math.hypot(x, y); k = min(1, max(0, (r - 1.6) / 7)); return h * k * (1 + r * .018) + .012 * sin(y * 9 + 1.5 * sin(x * 1.3)) * min(1, 14 / (r + 1))
def grid(x0, x1, y0, y1, nx, ny, nm):
    xs = [lerp(x0, x1, i / nx) for i in range(nx + 1)]; ys = [lerp(y0, y1, (j / ny) ** 1.0) for j in range(ny + 1)]; w = nx + 1
    return mesh(nm, [(x, y, dune(x, y)) for y in ys for x in xs], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)], SAND)
grid(-9, 9, -9, 9, 260, 260, 'near'); far = grid(-90, 90, -60, 150, 300, 300, 'far'); far.location.z = -.04
if 'giant' in NEED or 'vast' in NEED:
    vz = lambda x, y: -9 + 5 * sin(x * .011 + 1.1 * sin(y * .006)) * cos(y * .008 + .5) + 3.5 * abs(sin(x * .021 - y * .017)) ** .8; n_ = 260; mesh('vast', [(x, y, vz(x, y)) for y in [lerp(60, 2600, (i / n_) ** 1.6) for i in range(n_ + 1)] for x in [lerp(-1500, 1500, k / n_) for k in range(n_ + 1)]], [(j * (n_ + 1) + i, j * (n_ + 1) + i + 1, (j + 1) * (n_ + 1) + i + 1, (j + 1) * (n_ + 1) + i) for j in range(n_) for i in range(n_)], SAND)

# ------------------------------------------------ the giant: about 10 units tall, GS metres per unit = a 300 m thing. Faces -Y
GS = 30.0; GP = Vector(CFG.get('gp', (0, 235, -12)))
def stone(name, c, sc_=1.0, crack=True):
    "stone with fine detail (small detail = huge thing) and fire in its cracks; the crack light is the Value node 'heat'"
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .9; p.inputs['Specular IOR Level'].default_value = .2; tc = N.new('ShaderNodeTexCoord')
    def nz(s, d, r=.55): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s * sc_; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; L.new(tc.outputs['Object'], n.inputs['Vector']); return n
    big, fine = nz(.9, 4), nz(3.0, 12, .68); wr = N.new('ShaderNodeVectorMath'); wr.operation = 'MULTIPLY_ADD'; wr.inputs[1].default_value = (.5, .5, .5); L.new(big.outputs['Color'], wr.inputs[0]); L.new(tc.outputs['Object'], wr.inputs[2]); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.5 * sc_; L.new(wr.outputs[0], vo.inputs['Vector'])
    ck = N.new('ShaderNodeMapRange'); ck.inputs[1].default_value = 0; ck.inputs[2].default_value = .035; L.new(vo.outputs['Distance'], ck.inputs[0]); ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .55; L.new(ck.outputs[0], ma.inputs[0]); L.new(fine.outputs['Fac'], ma.inputs[2]); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = .09 * GS * .5; L.new(ma.outputs[0], b.inputs['Height']); L.new(b.outputs['Normal'], p.inputs['Normal'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*[q * .45 for q in c], 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].color = (*[q * 1.35 for q in c], 1); r.color_ramp.elements[1].position = .72; L.new(fine.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color'])
    if crack:
        h = N.new('ShaderNodeValue'); h.name = 'heat'; h.outputs[0].default_value = 0; c2 = N.new('ShaderNodeMapRange'); c2.inputs[1].default_value = 0; c2.inputs[2].default_value = .022; c2.inputs[3].default_value = 1; c2.inputs[4].default_value = 0; L.new(vo.outputs['Distance'], c2.inputs[0]); mk = N.new('ShaderNodeMapRange'); mk.inputs[1].default_value = .46; mk.inputs[2].default_value = .58; L.new(big.outputs['Fac'], mk.inputs[0]); m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(c2.outputs[0], m1.inputs[0]); L.new(mk.outputs[0], m1.inputs[1]); m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(m1.outputs[0], m2.inputs[0]); L.new(h.outputs[0], m2.inputs[1]); p.inputs['Emission Color'].default_value = (1, .20, .02, 1); L.new(m2.outputs[0], p.inputs['Emission Strength'])
    return m
def heat(v):
    for m in (GST, GHD): m.node_tree.nodes['heat'].outputs[0].default_value = v
def glow(m, v): m.node_tree.nodes['Emission'].inputs[1].default_value = v
BLK = clay('hilt', (.05, .04, .04), rough=.5, sss=0, scale=.02); BABS = stone('babs', (.16, .11, .085), .8, False)
def cut(ob, cutters):
    for c in cutters: m = ob.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'; c.hide_render = True; c.hide_viewport = False; c.display_type = 'WIRE'; c.parent = ob
if 'giant' in NEED:
    GST = stone('gst', (.085, .080, .092)); GHD = stone('ghd', (.135, .12, .125), 1.9); SLIT = emissive('slit', (1, .30, .04), 0.0); MAW = emissive('maw', (1, .22, .02), 0.0)
    G = empty('GIANT'); GB = empty('GB', (0, 0, 0), G)
    def rr(z, rx, ry, k, dy=0, m=11): return lambda a: (rx * (1 + k * abs(cos(m * a / 2 + .6 * sin(z))) ** 1.5 - k / 2) * sin(a), dy + ry * (1 + k * abs(cos(m * a / 2 + .6 * sin(z))) ** 1.5 - k / 2) * -cos(a), z)
    robe = rings('robe', [rr(-.6, 2.9, 2.3, .34), rr(.5, 2.45, 1.9, .34), rr(1.8, 2.05, 1.6, .32), rr(3.2, 1.72, 1.35, .28), rr(4.6, 1.5, 1.15, .22), rr(5.8, 1.5, 1.05, .15), rr(6.8, 2.1, 1.1, .08), rr(7.5, 2.0, 1.0, .04), rr(7.95, 1.0, .7, 0), rr(8.05, .5, .4, 0)], 220, GST, 2); par(robe, GB)
    gp = []
    for s in (-1, 1):
        gp += capsule((s * 2.05, .10, 7.45), (s * 2.65, -.35, 5.55), .80, .50, 16) + capsule((s * 2.65, -.35, 5.55), (s * .55, -1.72, 4.92), .50, .25, 22) + [E(s * 1.95, .2, 7.75, 1.10, .90, .75)]
        for i in range(8): a = i / 7; gp += capsule((s * (.7 + 2.1 * a), .5, 8.0 - .3 * a), (s * (.9 + 3.1 * a), 1.0 + .2 * (i % 2), 9.5 - 1.2 * a + .75 * (i % 2)), .30, .03, 18)      # broken slabs standing on the back
    arms = fuse('garms', gp + [E(0, .35, 7.8, 1.9, 1.0, .75)], .035, GST, 2); par(arms, GB); t = bpy.data.textures.new('rock', 'VORONOI'); t.noise_scale = .42
    for o, st in ((arms, .20), (robe, .12)): m = o.modifiers.new('rock', 'DISPLACE'); m.texture = t; m.strength = st; m.mid_level = .35; m.texture_coords = 'LOCAL'
    # the head: a long stone skull, real sockets, a jaw that can open
    GN = empty('GNECK', (0, -.30, 7.85), GB); hz = 8.55
    gh = capsule((0, .1, 7.6), (0, -.25, 8.2), .42, .34, 8) + [E(0, -.32, hz + .38, .44, .55, .50), E(0, -.58, hz + .02, .27, .30, .44), E(0, -.50, hz + .15, .38, .34, .24)] + [E(s * .20, -.82, hz + .335, .20, .11, .060, (0, rad(s * -20), rad(s * 14))) for s in (-1, 1)] + [E(s * .255, -.68, hz - .05, .085, .20, .055, (0, rad(s * 22), rad(s * 20))) for s in (-1, 1)] + [E(0, -.87, hz + .13, .040, .06, .13), E(0, -.80, hz - .24, .19, .15, .075)]
    for i in range(10): a = rad(-112 + 25 * i); p0 = Vector((.42 * sin(a), -.30 - .28 * cos(a), hz + .62)); gh += capsule(p0, p0 + Vector((.20 * sin(a), .16, .30 + [.75, .30, 1.0, .18, .62, 1.15, .35, .9, .25, .7][i])), .115, .014, 24)
    gm = fuse('ghead', gh, .016, GHD, 3); par(gm, GN); par(sphere('inhead', .30, (0, -.42, hz + .12), (1.0, .8, 1.0), DARK), GN)
    cs = [sphere('cs', 1, (s * .185, -.88, hz + .16), (.120, .30, .125), segs=24, rings=12) for s in (-1, 1)] + [sphere('cn', 1, (s * .038, -.93, hz - .045), (.032, .16, .075), segs=16, rings=10) for s in (-1, 1)]; bpy.context.view_layer.update(); cut(gm, cs)
    JAW = empty('JAW', (0, -.42, hz - .18), GN); jw = fuse('jaw', [E(0, -.76, hz - .66, .12, .11, .12), E(0, -.74, hz - .50, .17, .14, .06)] + [q for s in (-1, 1) for q in capsule((s * .28, -.42, hz - .18), (s * .11, -.76, hz - .60), .060, .085, 14)], .016, GHD, 3); par(jw, JAW); par(sphere('maw', 1, (0, -.60, hz - .34), (.13, .13, .17), MAW), JAW)
    for s in (-1, 1):
        for i in range(4): p0 = Vector((s * (.025 + .046 * i), -.93 + .030 * i * i * .4, hz - .33)); q = fuse('tooth', capsule(p0, p0 + Vector((0, .01, -.15 - .05 * (i % 2))), .024, .005, 8), .008, GHD, 1); par(q, GN); p1 = Vector((s * (.025 + .040 * i), -.87 + .028 * i * i * .4, hz - .50)); q = fuse('tooth', capsule(p1, p1 + Vector((0, 0, .14)), .022, .005, 8), .008, GHD, 1); par(q, JAW)
        par(sphere('slit', .040, (s * .175, -.72, hz + .155), (1.1, .7, 1.0), SLIT, 24, 12), GN)
    # sword in real hands: right below, left above, thumbs up, fingers closed round the grip
    BL = emissive('blade', (1, .42, .08), 5); bw = .24
    bl = mesh('blade', [(-bw, -2, 4.05), (bw, -2, 4.05), (bw * .8, -2, .3), (0, -2, -.6), (-bw * .8, -2, .3), (0, -2.09, 4.05), (0, -2.09, .2), (0, -1.91, 4.05), (0, -1.91, .2)], [(0, 5, 6, 4), (5, 1, 2, 6), (4, 6, 3), (6, 2, 3), (1, 7, 8, 2), (7, 0, 4, 8), (2, 8, 3), (8, 4, 3)], BL); par(bl, GB)
    gd = fuse('guard', capsule((-1.05, -2, 4.28), (0, -2, 4.12), .07, .16, 16) + capsule((1.05, -2, 4.28), (0, -2, 4.12), .07, .16, 16), .03, BLK, 2); par(gd, GB); par(cylinder('grip', .135, 1.75, (0, -2, 4.95), 24, BLK), GB); par(sphere('pom', .22, (0, -2, 5.92), mat=BLK), GB)
    GNL = clay('gnail', (.05, .045, .05), rough=.6); ks = 7.2
    for tag, z in (('R', 4.68), ('L', 5.38)):
        s = -1 if tag == 'R' else 1; h = hand('ghand' + tag, tag, 'grip', GST, GNL, bar=.135 / ks, thin=.95, long=1.12); bar_c = Vector((0, .070, -.0135 - .135 / ks)); M = orient((-s * .25, -1, 0), (s, -.25, 0)); place(h, Vector((0, -2, z)) - M @ (bar_c * ks), (-s * .25, -1, 0), (s, -.25, 0), ks); h.parent = GB
    def flame_mat(nm, c0, c1, e):
        m = bpy.data.materials.new(nm); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1); r.color_ramp.elements[1].position = .85; L.new(sp.outputs['Z'], r.inputs[0])
        em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = e; L.new(r.outputs[0], em.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; L.new(lw.outputs['Facing'], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
    FM = [flame_mat('fl0', (1, .50, .08), (1, .12, .01), 3.0), flame_mat('fl1', (1, .25, .03), (.7, .03, .005), 2.2)]; FL = []; GW = empty('GW')
    for i in range(46):
        z0 = -.3 + 4.3 * (i / 46); k = random.random(); o = rings(f'fl{i}', [(lambda a, t=t: ((sin(pi * t ** .62) * .5) * sin(a), (sin(pi * t ** .62) * .5) * cos(a), t)) for t in (.0, .08, .2, .35, .5, .65, .8, .92, 1)], 16, FM[i % 2], 1)
        w = .15 + .16 * k + .10 * (1 - z0 / 4); o.location = (random.uniform(-.17, .17), -2.02 + random.uniform(-.1, .1), z0); tw = bpy.data.textures.new('ft%d' % i, 'CLOUDS'); tw.noise_scale = .5; o.parent = GB; FL.append((o, w, .6 + 1.0 * random.random() * (.5 + z0 / 6), random.uniform(0, 9))); m = o.modifiers.new('lick', 'DISPLACE'); m.texture = tw; m.texture_coords = 'OBJECT'; m.texture_coords_object = GW; m.direction = 'X'; m.strength = .5; m.mid_level = .5
    G.location = GP; G.scale = (GS,) * 3
    SWL = C.point_light('sword_l', GP + Vector((0, -3.4 * GS, 2.6 * GS)), 1, .5 * GS, (1, .40, .12)); FACE = C.point_light('face_l', GP + Vector((-.6 * GS, -4.2 * GS, 5.2 * GS)), 1, .5 * GS, (1, .40, .12)); BACK = C.point_light('gate_l', GP + Vector((0, 2.3 * GS, 8.5 * GS)), 1, 1.5 * GS, (.20, .48, .80)); RIM = C.area_light('grim', GP + Vector((-9 * GS, 3 * GS, 15 * GS)), GP + Vector((0, 0, 6 * GS)), 1, 4 * GS, (.35, .55, 1))
    EMB = []; EM = emissive('ember', (1, .38, .07), 12)
    for i in range(110): EMB.append((sphere('em', random.uniform(.006, .020) * GS, (0, 0, 0), mat=EM, segs=8, rings=6), random.uniform(-3.5, 3.5), random.uniform(-5.5, -1.5), random.uniform(0, 10), random.uniform(.06, .16), random.uniform(0, 6)))
    def giant(f, h=0.0, lit=0.0, jaw=0.0, turn=0.0, seed=0, fire=1.0):
        "h head 0 bowed .. 1 up, lit eyes, jaw 0..1, turn radians"
        R_ = random.Random(f * 7 + seed); j = lambda a: R_.uniform(-a, a); GN.rotation_euler = (rad(lerp(46, 4, h)), rad(2.5 * sin(h * 3)), rad(4 * h)); GB.location = (0, 0, .06 * h); GB.rotation_euler = (rad(lerp(4, -2, h)), 0, turn); JAW.rotation_euler = (rad(24 * jaw), 0, 0); glow(SLIT, 16 * lit * (1 + j(.2))); glow(MAW, 7 * jaw * lit * (1 + j(.25))); heat(lit * 5 * (1 + j(.2)) + .0)
        k = GS * GS * fire * (1 + j(.13)); SWL.data.energy = 1150 * k * (1 + .5 * lit); FACE.data.energy = 800 * k * (1 + 1.0 * lit); BACK.data.energy = 2600 * GS * GS; RIM.data.energy = 15000 * GS * GS
        GW.location = (f * .05, 0, -f * .16)
        for o, wd, ht, ph in FL: c = (f * .16 + ph) % 1; hh = ht * (.55 + .8 * c) * (1 + .4 * lit); ww = wd * (1.15 - .55 * c); o.scale = (ww, ww, hh); o.rotation_euler = (rad(4 * sin(f + ph)), rad(9 * sin(f * .9 + ph * 3)), ph)
        for o, x, y, z0, vz, ph in EMB: z = (z0 + f * vz) % 10; o.location = GP + GS * Vector((x + .35 * sin(z * .9 + ph), y, z)); o.scale = (max(.05, 1 - z / 10),) * 3

# ------------------------------------------------ the gate: a horseshoe arch (bab)
if 'gate' in NEED:
    def arch(w, h, r, cz, n=40): return [(-w, 0)] + [(r * sin(a), cz + r * cos(a)) for a in [lerp(rad(-122), rad(122), i / n) for i in range(n + 1)]] + [(w, 0)]
    def slab(nm, outer, inner, y0, y1, mat):
        bm = bmesh.new(); es = []
        for lp_ in (outer, inner):
            vs = [bm.verts.new((x, y0, z)) for x, z in lp_]; es += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm, edges=es, use_beauty=True, use_dissolve=False); ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); m = o.modifiers.new('b', 'BEVEL'); m.width = .05; m.limit_method = 'ANGLE'; assign(o, mat); return o
    GT = empty('GATE'); AR = [(x, max(z, -.3)) for x, z in arch(3.0, 0, 3.75, 7.3)]
    q = [slab('bab1', [(-7.2, -.4), (-7.2, 13.2), (7.2, 13.2), (7.2, -.4)], AR, 0, 2.2, BABS), slab('bab2', [(-5.4, -.35), (-5.4, 12.2), (5.4, 12.2), (5.4, -.35)], [(x * 1.13, 7.3 + (z - 7.3) * 1.10 if z > 1 else -.32) for x, z in AR], -.45, .1, BABS)]
    for i in range(-7, 8): q.append(rounded_box('mer', (.62, 1.6, 1.0 if i % 2 else .7), (i * 1.0, 1.1, 13.5), .05, BABS))
    for s in (-1, 1): q.append(rounded_box('tower', (2.3, 3.2, 15.5), (s * 8.2, 1.2, 7.4), .1, BABS))
    DOOR = {}
    for s in (-1, 1): DOOR[s] = empty(f'DOOR{s}', (s * 3.78, 1.5, 0), GT); par(rounded_box('door', (3.74, .35, 12), (s * 1.89, 1.5, 5.6), .04, BABS), DOOR[s])
    for s in (-1, 1):
        for j in range(7):
            for i in range(4): par(sphere('stud', .10, (s * (.55 + i * .85), 1.28, 1.1 + j * 1.4), mat=BLK, segs=12, rings=6), DOOR[s])
    q.append(mesh('crack', [(-.035, 1.72, -.2), (.035, 1.72, -.2), (.05, 1.72, 10.9), (-.03, 1.72, 10.9)], [(0, 1, 2, 3)], CRACK))
    for o in q: par(o, GT)
    GT.location = GP + Vector((0, 2.6 * GS, 0)); GT.scale = (GS * .95,) * 3

# ------------------------------------------------ sky and lights
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.elements[0].position = .0; cr.elements[0].color = (.030, .040, .070, 1); cr.elements[1].position = .75; cr.elements[1].color = (.002, .004, .014, 1); e = cr.elements.new(.22); e.color = (.012, .022, .055, 1); L.new(sp.outputs['Z'], r.inputs[0])
v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 95; L.new(tc.outputs['Generated'], v.inputs['Vector']); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .0; mr.inputs[2].default_value = .055; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(v.outputs['Distance'], mr.inputs[0]); wn = N.new('ShaderNodeMath'); wn.operation = 'POWER'; wn.inputs[1].default_value = 5; sc2 = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sc2.inputs[0]); L.new(sc2.outputs[0], wn.inputs[0]); mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(mr.outputs[0], mm.inputs[0]); L.new(wn.outputs[0], mm.inputs[1])
ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 1; L.new(r.outputs[0], ad.inputs['A']); L.new(mm.outputs[0], ad.inputs['B']); L.new(ad.outputs['Result'], bg.inputs[0]); bg.inputs[1].default_value = 1.0
FIRE = C.area_light('fire', (1.6, 3.4, 2.3), (0, 0, 1.55), 0, .9, (1, .55, .26)); MOON = C.area_light('moon', (-1.6, -2.2, 3.2), (0, 0, 1.5), 0, .8, (.42, .58, 1)); FILL = C.area_light('fill', (-2.4, 1.2, 1.3), (0, 0, 1.55), 0, 1.6, (.45, .55, 1)); LANT = C.point_light('moon2', (-10, -9, 16), 9000, 1.2, (.42, .58, 1))
CAM = C.camera((0, -4, 1), (0, 0, 1), 35, 4, 4); CAM.data.sensor_fit = 'VERTICAL'; CAM.data.clip_end = 6000; CAM.data.clip_start = .01
def cam(loc, tgt, lens, fs=8, foc=None, shake=0, roll=0, f=0):
    r = random.Random(f * 13 + 5); loc, tgt = Vector(loc), Vector(tgt); d = (tgt - loc).length; tgt = tgt + Vector([r.uniform(-1, 1) * shake * d for _ in range(3)]); CAM.location = loc; C.look_at(CAM, tgt); CAM.rotation_euler.rotate_axis('Z', rad(roll)); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fs; CAM.data.dof.focus_distance = foc or d
# cotton clouds
if 'cloud' in NEED:
    COT = clay('cotton', (.055, .072, .11), rough=1, sss=.3, bump=.5, thumb=.0, scale=.002); CLD = []
    def cloud(x, y, z, w, n, sd):
        r = random.Random(sd); P = [E(r.uniform(-1, 1) * w * .5, r.uniform(-.2, .2) * w * .4, r.uniform(-.06, .07) * w, *(lambda q: (q * 1.25, q, q * .80))(w * r.uniform(.05, .105) * (1.45 - abs(r.uniform(-.5, .5))))) for i in range(n * 5)]; o = fuse('cloud', P, w * .012, COT, 3); t = bpy.data.textures.new('ct', 'CLOUDS'); t.noise_scale = w * .05; t.noise_depth = 4; m = o.modifiers.new('d', 'DISPLACE'); m.texture = t; m.strength = w * .018; o.location = GP + GS * Vector((x, y, z)); o.scale = (GS,) * 3; CLD.append((o, r.uniform(.4, 1.2))); return o
