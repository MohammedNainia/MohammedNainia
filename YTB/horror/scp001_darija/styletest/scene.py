"""5 s acting test, 12 fps, 60 frames, 9:16. Shot 1 (1-27): Yassine at the telescope hears the voice. Shot 2 (28-60): the giant raises its head.
blender -b -P scene.py -- --stills 3,17,25,30,46,56 --res 540 960 --samples 24 --out test      (PNG)
blender -b -P scene.py -- --exr --res 1080 1920 --samples 64 --out exr                          (multilayer EXR: colour, depth, normal)"""
import bpy, bmesh, sys, os, math, random
from math import sin, cos, pi, radians as rad
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', '..', '..', '.claude', 'skills', 'blender-claymation', 'scripts'))
EXR = '--exr' in sys.argv
if EXR: sys.argv.remove('--exr')
import claylib as C
from claylib import clay, emissive, glossy_black, sphere, cylinder, rounded_box, ease, ease_out_back, seg, lerp, key, smooth, assign
O = C.cli('styletest'); C.reset(); sc = C.setup_render(res=O['res'], samples=O['samples'], frames=60)
S2 = 28                                           # first frame of shot 2
random.seed(4)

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
DJ = striped('djellaba', (.33, .235, .15), (.085, .045, .03), 15); HOOD = striped('hood', (.36, .26, .165), (.09, .048, .03), 9); IN = clay('inner', (.06, .035, .025), rough=.9)
BRASS = clay('brass', (.55, .33, .09), rough=.28, sss=0, bump=.12, thumb=.1, scale=.5); BRASS.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .85
WOOD = clay('wood', (.10, .05, .025), rough=.7, scale=.5); WHITE = clay('eyew', (.80, .76, .68), rough=.22, sss=.05, bump=.02, coat=.5); IRIS = clay('iris', (.075, .028, .008), rough=.2, bump=.02, coat=.7); BLACK = glossy_black(); GLINT = emissive('glint', (1, .85, .6), 6); DARK = emissive('dark', (.012, .003, .003), 1); TEETH = clay('teeth', (.75, .68, .55), rough=.35, bump=.05)
SAND = clay('sand', (.30, .175, .085), rough=.95, sss=0, bump=.35, thumb=.05, scale=.04); STONE = clay('stone', (.115, .105, .12), rough=.88, sss=0, bump=1.0, thumb=.9, scale=.008, bumpdist=220); BAB = clay('bab', (.17, .115, .085), rough=.9, sss=0, bump=.9, thumb=.6, scale=.006, bumpdist=180)
SLIT = emissive('slit', (1, .42, .08), 0.0); CRACK = emissive('crack', (1, .36, .08), 2.5)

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
for a in (20, 140, 260):
    b = Vector((.060 + .42 * sin(rad(a)), .66 + .42 * cos(rad(a)), 0)); t = Vector((.060, .66, 1.63)); o = cylinder('leg', .014, (t - b).length, (b + t) / 2, 20, WOOD); o.rotation_euler = (t - b).to_track_quat('Z', 'Y').to_euler(); par(o, ROOT)

# arms: sleeve + hand, pivot at the shoulder
ARM = {}
def arm(s, sh, el, ha, tag):
    p = empty('ARM' + tag, sh, BODY); sh, el, ha = Vector(sh), Vector(el), Vector(ha); R = []
    pts = [(sh + Vector((-s * .05, 0, .0)), .078), (sh.lerp(el, .35), .085), (el, .078), (el.lerp(ha, .5), .084), (el.lerp(ha, .86), .098), (el.lerp(ha, .88), .088)]
    for i, (c, r) in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); q = t.to_track_quat('Z', 'Y'); R.append(lambda a, c=c, r=r, q=q: tuple(c + q @ Vector((r * (1 + .05 * cos(5 * a)) * sin(a), -r * cos(a), 0))))
    sl = rings('sleeve' + tag, R, 40, DJ, 1); wind(sl, WIND, .02, .15); par(sl, p)
    f = (ha - el).normalized(); side = f.cross(Vector((0, 0, 1))).normalized(); up = side.cross(f)
    P = capsule(el.lerp(ha, .7), ha, .030, .032, 8) + [E(*(ha + f * .035), .036, .040, .030)]
    for i in range(4): a = ha + f * .055 + side * (-.027 + .018 * i) + up * .012; P += capsule(a, a + f * .035 - up * .010, .0115, .011, 6) + capsule(a + f * .035 - up * .010, a + f * .045 - up * .048, .011, .0095, 6)
    a = ha + f * .02 - s * side * .035; P += capsule(a, a + f * .035 - up * .03, .013, .0105, 4)
    h = fuse('hand' + tag, P, .0045, SKIN, 4); par(h, p); ARM[tag] = p
arm(1, (.235, -.005, 1.285), (.345, .17, 1.10), (.125, .44, 1.655), 'R'); arm(-1, (-.235, -.005, 1.285), (-.35, .10, 1.05), (-.02, .42, 1.36), 'L')

# ------------------------------------------------ the desert
import numpy as np
def dune(x, y):
    h = .55 * sin(x * .16 + 1.2 * sin(y * .05)) * cos(y * .11 + .6) + .28 * abs(sin(x * .11 - y * .16 + 1)) ** .7 - .25; r = math.hypot(x, y); k = min(1, max(0, (r - 1.6) / 7)); return h * k * (1 + r * .018) + .012 * sin(y * 9 + 1.5 * sin(x * 1.3)) * min(1, 14 / (r + 1))
def grid(x0, x1, y0, y1, nx, ny, nm):
    xs = [lerp(x0, x1, i / nx) for i in range(nx + 1)]; ys = [lerp(y0, y1, (j / ny) ** 1.0) for j in range(ny + 1)]; w = nx + 1
    return mesh(nm, [(x, y, dune(x, y)) for y in ys for x in xs], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)], SAND)
grid(-9, 9, -9, 9, 260, 260, 'near'); far = grid(-90, 90, -60, 150, 300, 300, 'far'); far.location.z = -.04

# ------------------------------------------------ the giant (built about 10 units tall, scaled up), facing -Y
G = empty('GIANT'); GB = empty('GB', (0, 0, 0), G)
def rr(z, rx, ry, k, dy=0, m=7): return lambda a: (rx * (1 + k * abs(cos(m * a / 2 + z)) - k / 2) * sin(a), dy + ry * (1 + k * abs(cos(m * a / 2 + z)) - k / 2) * -cos(a), z)
robe = rings('robe', [rr(-.3, 2.7, 2.0, .30), rr(.8, 2.35, 1.75, .28), rr(2.2, 1.95, 1.45, .24), rr(3.8, 1.6, 1.2, .18), rr(5.2, 1.45, 1.05, .12), rr(6.3, 1.7, 1.05, .07), rr(7.1, 1.95, 1.0, .04), rr(7.65, 1.65, .85, .02), rr(7.95, .8, .6, 0)], 96, STONE, 1); par(robe, GB)
gp = []
for s in (-1, 1):
    gp += capsule((s * 1.75, -.05, 7.25), (s * 2.05, -.55, 5.55), .62, .42, 8) + capsule((s * 2.05, -.55, 5.55), (s * .32, -1.75, 4.75), .42, .30, 8) + [E(s * .24, -1.85, 4.72 + .18 * s, .34, .30, .24)] + [E(s * 1.95, 0, 7.45, .72, .62, .48)]
    for i in range(5): gp += capsule((s * (1.5 + .22 * i), .1, 7.6), (s * (1.75 + .34 * i), .35, 8.25 - .12 * i), .18, .06, 12)   # broken shoulder shards
arms = fuse('garms', gp + [E(0, .1, 7.5, 1.5, .8, .55)], .05, STONE, 3); par(arms, GB)
t = bpy.data.textures.new('rock', 'VORONOI'); t.noise_scale = .55
for o in (arms, robe): m = o.modifiers.new('rock', 'DISPLACE'); m.texture = t; m.strength = .22; m.mid_level = .35; m.texture_coords = 'LOCAL'
GN = empty('GNECK', (0, -.15, 7.75), GB); hz = 8.75
gh = capsule((0, -.1, 7.5), (0, -.2, 8.3), .46, .42, 4) + [E(0, -.25, hz + .15, .56, .62, .80), E(0, -.50, hz - .35, .36, .34, .46), E(0, -.60, hz + .34, .46, .24, .13), E(0, -.82, hz + .02, .10, .12, .30)] + [E(s * .30, -.60, hz - .12, .16, .18, .30) for s in (-1, 1)]
for i in range(9): a = rad(-80 + 20 * i); gp2 = (.46 * sin(a), -.1, hz + .75 + .12 * cos(a)); gh += capsule(gp2, (gp2[0] * 2.0, .05, gp2[2] + (.75 + .30 * cos(a * 2)) * (1 if i % 2 == 0 else .6)), .15, .05, 16)
gm = fuse('ghead', gh, .032, STONE, 5); GN.scale = (1.42,) * 3; m = gm.modifiers.new('rock', 'DISPLACE'); t2 = bpy.data.textures.new('rock2', 'VORONOI'); t2.noise_scale = .28; m.texture = t2; m.strength = .07; m.mid_level = .35; par(gm, GN); BIG = []
for s in (-1, 1): o = sphere('sock', .135, (s * .215, -.775, hz + .14), (1.15, .5, .62), DARK, 24, 12); par(o, GN); o = sphere('slit', .085, (s * .215, -.835, hz + .14), (1.25, .35, .32), SLIT, 24, 12); par(o, GN)
# sword, point in the sand
BL = emissive('blade', (1, .50, .12), 6); BLK = clay('hilt', (.05, .04, .04), rough=.5, sss=0, scale=.02)
bl = mesh('blade', [(-.20, -2, 4.2), (.20, -2, 4.2), (.15, -2, .2), (0, -2, -.5), (-.15, -2, .2), (0, -2.07, 4.2), (0, -2.07, .1), (0, -1.93, 4.2), (0, -1.93, .1)], [(0, 5, 6, 4), (5, 1, 2, 6), (4, 6, 3), (6, 2, 3), (1, 7, 8, 2), (7, 0, 4, 8), (2, 8, 3), (8, 4, 3)], BL); par(bl, GB)
par(rounded_box('guard', (1.5, .22, .22), (0, -2, 4.28), .06, BLK), GB); par(cylinder('grip', .11, 1.3, (0, -2, 4.95), 20, BLK), GB); par(sphere('pom', .2, (0, -2, 5.65), mat=BLK), GB)
# flames: teardrop tongues, each re-shaped every frame
def flame_mat(nm, c0, c1, e):
    m = bpy.data.materials.new(nm); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1); r.color_ramp.elements[1].position = .85; L.new(sp.outputs['Z'], r.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = e; L.new(r.outputs[0], em.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; L.new(lw.outputs['Facing'], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
FM = [flame_mat('fl0', (1, .50, .08), (1, .12, .01), 3.0), flame_mat('fl1', (1, .25, .03), (.7, .03, .005), 2.2)]
FL = []
for i in range(34):
    z0 = -.2 + 4.3 * (i / 34); k = random.random(); o = rings(f'fl{i}', [(lambda a, t=t: ((math.sin(pi * t ** .62) * .5 + .0) * sin(a), (math.sin(pi * t ** .62) * .5) * cos(a), t)) for t in (.0, .08, .2, .35, .5, .65, .8, .92, 1)], 16, FM[i % 2], 1)
    w = .16 + .16 * k + .10 * (1 - z0 / 4); o.location = (random.uniform(-.14, .14), -2.02 + random.uniform(-.1, .1), z0); tw = bpy.data.textures.new('ft%d' % i, 'CLOUDS'); tw.noise_scale = .5; o.parent = GB; FL.append((o, w, .7 + 1.1 * random.random() * (.5 + z0 / 6), random.uniform(0, 9)))
    m = o.modifiers.new('lick', 'DISPLACE'); m.texture = tw; m.texture_coords = 'OBJECT'; m.texture_coords_object = WIND; m.direction = 'X'; m.strength = .5; m.mid_level = .5
GP, GS = Vector((9.5, 100, -1.0)), 5.2; G.location = GP; G.scale = (GS,) * 3; G.rotation_euler = (0, 0, rad(-6))
SWL = C.point_light('sword_l', GP + Vector((0, -3.4 * GS, 2.3 * GS)), 8.5e4, 2.5, (1, .42, .13)); FACE = C.point_light('face_l', GP + Vector((-2 * GS, -7 * GS, 6.2 * GS)), 2.4e4, 3, (1, .45, .15)); BACK = C.point_light('gate_l', GP + Vector((0, 2.5 * GS, 7 * GS)), 4.2e4, 8, (.20, .48, .80))

# ------------------------------------------------ the gate: a horseshoe arch (bab)
def arch(w, h, r, cz, n=40): return [(-w, 0)] + [(r * sin(a), cz + r * cos(a)) for a in [lerp(rad(-122), rad(122), i / n) for i in range(n + 1)]] + [(w, 0)]
def slab(nm, outer, inner, y0, y1, mat):
    bm = bmesh.new(); es = []
    for lp_ in (outer, inner):
        vs = [bm.verts.new((x, y0, z)) for x, z in lp_]; es += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, edges=es, use_beauty=True, use_dissolve=False); ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); m = o.modifiers.new('b', 'BEVEL'); m.width = .05; m.limit_method = 'ANGLE'; assign(o, mat); return o
GT = empty('GATE'); A = [(x, max(z, -.3)) for x, z in arch(3.0, 0, 3.75, 7.3)]
q = [slab('bab1', [(-7.2, -.4), (-7.2, 13.2), (7.2, 13.2), (7.2, -.4)], A, 0, 2.2, BAB), slab('bab2', [(-5.4, -.35), (-5.4, 12.2), (5.4, 12.2), (5.4, -.35)], [(x * 1.13, 7.3 + (z - 7.3) * 1.10 if z > 1 else -.32) for x, z in A], -.45, .1, BAB)]
for i in range(-7, 8): q.append(rounded_box('mer', (.62, 1.6, 1.0 if i % 2 else .7), (i * 1.0, 1.1, 13.5), .05, BAB))
for s in (-1, 1): q.append(rounded_box('tower', (2.3, 3.2, 15.5), (s * 8.2, 1.2, 7.4), .1, BAB)); q.append(rounded_box('door', (3.72, .35, 12), (s * 1.90, 1.5, 5.6), .04, BAB))
for s in (-1, 1):
    for j in range(7):
        for i in range(4): q.append(sphere('stud', .10, (s * (.55 + i * .85), 1.28, 1.1 + j * 1.4), mat=BLK, segs=12, rings=6))
q.append(mesh('crack', [(-.035, 1.45, -.2), (.035, 1.45, -.2), (.05, 1.45, 10.9), (-.03, 1.45, 10.9)], [(0, 1, 2, 3)], CRACK))
for o in q: par(o, GT)
GT.location = GP + Vector((.5, 16, 0)); GT.scale = (4.9,) * 3

# embers and falling grit
EMB = []; EM = emissive('ember', (1, .38, .07), 14)
for i in range(70): o = sphere('em', random.uniform(.05, .17), (0, 0, 0), mat=EM, segs=8, rings=6); EMB.append((o, random.uniform(-4, 4), random.uniform(-4, 3), random.uniform(0, 26), random.uniform(.35, .95), random.uniform(0, 6)))
EMN = [(sphere('en', random.uniform(.0010, .0022), (0, 0, 0), mat=EM, segs=8, rings=6), random.uniform(-.7, .5), random.uniform(-1.2, .0), random.uniform(1.2, 2.0), random.uniform(0, 6)) for i in range(22)]
GR = [(sphere('gr', random.uniform(.10, .32), (0, 0, 0), mat=STONE, segs=8, rings=6), random.uniform(-6, 6), random.uniform(-4, 0), random.randint(32, 46), random.uniform(38, 46)) for i in range(40)]

# ------------------------------------------------ sky and lights
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.elements[0].position = .0; cr.elements[0].color = (.030, .040, .070, 1); cr.elements[1].position = .75; cr.elements[1].color = (.002, .004, .014, 1); e = cr.elements.new(.22); e.color = (.012, .022, .055, 1); L.new(sp.outputs['Z'], r.inputs[0])
v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 95; L.new(tc.outputs['Generated'], v.inputs['Vector']); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .0; mr.inputs[2].default_value = .055; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(v.outputs['Distance'], mr.inputs[0]); wn = N.new('ShaderNodeMath'); wn.operation = 'POWER'; wn.inputs[1].default_value = 5; sc2 = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sc2.inputs[0]); L.new(sc2.outputs[0], wn.inputs[0]); mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(mr.outputs[0], mm.inputs[0]); L.new(wn.outputs[0], mm.inputs[1])
ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 1; L.new(r.outputs[0], ad.inputs['A']); L.new(mm.outputs[0], ad.inputs['B']); L.new(ad.outputs['Result'], bg.inputs[0]); bg.inputs[1].default_value = 1.0
FIRE = C.area_light('fire', (1.6, 3.4, 2.3), (0, 0, 1.55), 95, .9, (1, .55, .26)); MOON = C.area_light('moon', (-1.6, -2.2, 3.2), (0, 0, 1.5), 105, .8, (.42, .58, 1)); FILL = C.area_light('fill', (-2.4, 1.2, 1.3), (0, 0, 1.55), 7, 1.6, (.45, .55, 1))
LANT = C.point_light('moon2', (-10, -9, 16), 9000, 1.2, (.42, .58, 1))

# ------------------------------------------------ cameras
def cam(loc, tgt, lens, fs, foc):
    c = C.camera(loc, tgt, lens, fs, foc); c.data.sensor_fit = 'VERTICAL'; c.data.clip_end = 400; return c
c1 = cam((-.80, 1.16, 1.56), (.045, .12, 1.575), 45, 3.2, 1.18); c2 = cam((.35, -3.35, .80), (4.2, 100, 21.5), 30, 9, 4.2)
for f, c in ((1, c1), (S2, c2)): m = sc.timeline_markers.new('c', frame=f); m.camera = c
B1, B2, HB, GBoil = C.Boil(1, .0005, .004) if hasattr(C, 'Boil') else None, None, None, None

# ------------------------------------------------ acting
R = random.Random(9); jit = lambda a: R.uniform(-a, a)
def pulse(f, a, b, c, d): return ease(seg(f, a, b)) * (1 - ease(seg(f, c, d)))
for f in range(1, 61):
    br = sin(f / 12 * 2 * pi * .45); g2 = ease(seg(f, 48, 51)) * (1 - .45 * ease(seg(f, 53, 60)))             # gust from the giant in shot 2
    key(WIND, f, (f * .035 + 1.2 * ease(seg(f, 47, 60)), -f * .05 - 2.2 * ease(seg(f, 47, 60)), f * .06))
    if f < S2:
        hear, anti, pull = ease(seg(f, 5, 7)), pulse(f, 11, 12, 13, 15), ease_out_back(seg(f, 13, 18), 1.5); look = ease(seg(f, 18, 22)); shake = (f > 18) * .004
        key(ROOT, f, (0, 0, 0), (0, 0, 0)); key(BODY, f, (0, -.045 * pull + .012 * anti, .95 + .004 * br + .012 * pull), (rad(3 * pull - 1.5 * anti), 0, rad(3 * pull)))
        lag = ease_out_back(seg(f, 14, 20), 1.5)
        key(NECK, f, (0, -.01, 1.42 - .95 + 0), (rad(2 + 7 * pull + 8 * look - 5 * anti) + jit(shake), rad(5 * (1 - pull) - 3 * look), rad(-2 * (1 - pull) + 10 * pull + 6 * look) + jit(shake)))
        key(HOODP, f, None, (rad(-3 * br * .4 + 11 * (pull - lag) * 1.6), 0, rad(-9 * (pull - lag))))
        opn = {1: lerp(lerp(.34, .62, hear), 1.18, pull), -1: lerp(lerp(.10, .98, ease(seg(f, 5, 8))), 1.18, pull)}
        if f in (24,): opn = {1: .05, -1: .05}
        if f in (25,): opn = {1: .75, -1: .75}
        dart = [(0, 0), (-16, 2), (14, 3), (2, 10), (-3, 13)][0 if f < 7 else 1 if f < 10 else 2 if f < 13 else 3 if f < 21 else 4]
        for s in (-1, 1):
            e = EY[s]; key(e['gaze'], f, None, (rad(dart[1]), 0, rad(-dart[0]))); key(e['up'], f, None, (rad(lerp(-74, 50, opn[s] / 1.18)), 0, 0)); key(e['lo'], f, None, (rad(lerp(16, -46, opn[s] / 1.18)), 0, 0))
            up = pull * .017 + .005 * hear; key(e['brow'], f, Vector((s * .06, .15, Z + .104 + 1.5 * up - .009 * (1 - hear) * (1 if s < 0 else .4) - .006 * anti)) - Vector((0, 0, Z)), (0, rad(s * (-9 + 20 * pull)), 0)); p = lerp(1.15, .88, pull); key(e['pupil'], f, None, None, (p, .62 * p, p))
        mw, mh = lerp(.92, .95, pull), lerp(.10, 1.45, ease(seg(f, 15, 20))) * (1 - .28 * pulse(f, 22, 23, 24, 26)); key(MOUTH, f, None, None, (mw, 1, max(.08, mh)))
        key(ARM['R'], f, None, (rad(-4 * pull), 0, rad(2 * pull))); key(ARM['L'], f, None, (rad(-16 * ease_out_back(seg(f, 14, 20)) + 1.5 * br), rad(6 * pull), rad(8 * pull)))
        key(TEL, f, None, (rad(.5 * sin(f * .5) * (1 - pull) + 2.2 * sin(f * 1.4) * math.exp(-max(0, f - 14) / 4) * (f >= 14)), 0, 0))
    else:
        st = ease_out_back(seg(f, 48, 54), 1.2); up = ease(seg(f, 31, 44))
        key(ROOT, f, (-.24 - .02 * st, .95 - .40 * st, .035 * sin(pi * seg(f, 48, 54)) * 1), (0, 0, rad(-9)))
        key(BODY, f, (0, 0, .95 + .004 * br), (rad(-3 + 15 * st - 4 * ease(seg(f, 54, 60))) + jit(.002), rad(1.5 * st), 0)); key(NECK, f, (0, -.01, .47), (rad(4 + 13 * up + 5 * st) + jit(.003), 0, rad(-6)))
        key(HOODP, f, None, (rad(-10 * g2 + 6 * sin(f * 1.9) * g2), 0, rad(5 * g2 * sin(f * 1.3))))
        for s in (-1, 1):
            e = EY[s]; key(e['gaze'], f, None, (0, 0, 0)); key(e['up'], f, None, (rad(20), 0, 0)); key(e['lo'], f, None, (rad(-20), 0, 0))
        key(ARM['R'], f, None, (rad(10 + 30 * st), 0, rad(-6 - 22 * st))); key(ARM['L'], f, None, (rad(6 + 38 * st), 0, rad(8 + 26 * st))); key(TEL, f, None, (0, 0, 0))
    # the giant: three heavy pushes, each with a stop
    h = .30 * ease(seg(f, 31, 35)) + .32 * ease(seg(f, 37, 41)) + .38 * ease(seg(f, 43, 47)); k = (f in (35, 41)) * .012
    key(GN, f, None, (rad(lerp(80, 13, h)) + (jit(k) if k else 0), rad(3 * sin(h * 3)), rad(lerp(4, 7, h)))); key(GB, f, (0, 0, .05 * h), (rad(lerp(3.5, -1.5, h)), 0, 0))
    lit = seg(f, 46, 48); S = SLIT.node_tree.nodes['Emission'].inputs[1]; S.default_value = 34 * lit * (1 + .15 * jit(1)); S.keyframe_insert('default_value', frame=f)
    fl = 1 + jit(.14); sw = 1 + .9 * lit - .5 * ease(seg(f, 49, 60)) * lit
    SWL.data.energy = 8.5e4 * fl * sw; SWL.data.keyframe_insert('energy', frame=f); FIRE.data.energy = (105 if f < S2 else 22) * (1 + jit(.16)) * (1 + .75 * ease(seg(f, 16, 21)) * (f < S2) + .8 * lit); FIRE.data.keyframe_insert('energy', frame=f)
    MOON.data.energy = 105 if f < S2 else 60; MOON.data.keyframe_insert('energy', frame=f); FILL.data.energy = 16 if f < S2 else 1; FILL.data.keyframe_insert('energy', frame=f)
    for o, wd, ht, ph in FL:
        c = (f * .19 + ph) % 1; hh = ht * (.55 + .8 * c) * (1 + .5 * lit); ww = wd * (1.15 - .55 * c); o.scale = (ww, ww, hh); o.keyframe_insert('scale', frame=f); o.rotation_euler = (rad(4 * sin(f + ph)), rad(9 * sin(f * .9 + ph * 3)), ph); o.keyframe_insert('rotation_euler', frame=f)
    for o, x, y, z0, vz, ph in EMB: z = (z0 + f * vz) % 34; key(o, f, GP + Vector((x + 1.4 * sin(z * .3 + ph), y - 11, z)), None, (max(.05, 1 - z / 34),) * 3)
    for o, x, y, z0, ph in EMN: key(o, f, (x + .02 * f - .5 + .03 * sin(f * .4 + ph), y - .012 * f, z0 + .01 * sin(f * .3 + ph) - .2 + .004 * f))
    for o, x, y, t0, z0 in GR: t_ = (f - t0) / 12; key(o, f, GP + Vector((x, y - 2, z0 - 20 * max(0, t_) ** 2 if t_ > 0 else -50)))
    k = .10 * math.exp(-max(0, f - 47) / 4) * (f >= 47); p = ease(seg(f, S2, 60)); key(c2, f, (.35 + jit(k) * .4, -3.35 + .35 * p, .80 + jit(k) * .4)); key(c1, f, (-.80 + .05 * ease(seg(f, 13, 19)) + jit(.0006), 1.16 - .10 * ease(f / 27) - .085 * ease(seg(f, 14, 21)), 1.56 + jit(.0006)))
C.constant_interp()
for m in bpy.data.materials:
    a = m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action
    if a:
        for fc in C.all_fcurves(a):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.render.use_motion_blur = False
if EXR:
    vl = sc.view_layers[0]; vl.use_pass_z = vl.use_pass_normal = vl.use_pass_emit = True; s = sc.render.image_settings
    if hasattr(s, 'media_type'): s.media_type = 'MULTI_LAYER_IMAGE'
    s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '16'
C.run(sc, O)
