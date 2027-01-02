"""SCP-003 Darija reel: the clay set, puppets and helpers. Used by reel.py (exec). No keyframes: every frame is posed by Python, then rendered."""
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
def _unit(n=32, r=16):
    V = [(0, 0, 1)] + [(sin(pi * j / r) * cos(2 * pi * i / n), sin(pi * j / r) * sin(2 * pi * i / n), cos(pi * j / r)) for j in range(1, r) for i in range(n)] + [(0, 0, -1)]; F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    F += [t for j in range(r - 2) for i in range(n) for q in (1 + j * n,) for t in ((q + i, q + n + i, q + n + (i + 1) % n), (q + i, q + n + (i + 1) % n, q + (i + 1) % n))]; e = len(V) - 1; q = 1 + (r - 2) * n; return np.array(V), np.array(F + [(e, q + (i + 1) % n, q + i) for i in range(n)])
UV_, UF_ = _unit()
def fuse(name, parts, voxel, mat, smoothit=8):
    "join spheres (plain matrices, no objects: fast) and melt them into one skin"
    M = np.array([np.array(p) for p in parts]); co = (np.einsum('nij,kj->nki', M[:, :3, :3], UV_) + M[:, None, :3, 3]).reshape(-1, 3).astype(np.float32); F = (UF_[None] + np.arange(len(M))[:, None, None] * len(UV_)).reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 3, np.int32)); me.update(calc_edges=True); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True
    m = ob.modifiers.new('sm', 'SMOOTH'); m.iterations = smoothit; m.factor = .5
    assign(ob, mat); return ob
def empty(name, loc=(0, 0, 0), parent=None):
    "empty at a WORLD position, parented without moving (nothing is rotated while building)"
    bpy.context.view_layer.update(); w0 = parent.matrix_world.translation if parent else Vector((0, 0, 0)); e = C.empty(name, Vector(loc) - w0, parent); bpy.context.view_layer.update(); return e
def E(x, y, z, sx, sy, sz, rot=None): return Matrix.LocRotScale(Vector((x, y, z)), (bpy.types and __import__('mathutils').Euler(rot)) if rot else None, Vector((sx, sy, sz)))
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
IN = clay('inner', (.06, .035, .025), rough=.9)
BRASS = clay('brass', (.55, .33, .09), rough=.28, sss=0, bump=.12, thumb=.1, scale=.5); BRASS.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .85
WOOD = clay('wood', (.10, .05, .025), rough=.7, scale=.5); WHITE = clay('eyew', (.80, .76, .68), rough=.22, sss=.05, bump=.02, coat=.5); IRIS = clay('iris', (.075, .028, .008), rough=.2, bump=.02, coat=.7); BLACK = glossy_black(); GLINT = emissive('glint', (1, .85, .6), 6); DARK = emissive('dark', (.012, .003, .003), 1); TEETH = clay('teeth', (.75, .68, .55), rough=.35, bump=.05)
# ------------------------------------------------ hands: palm, 4 fingers of 3 bones with real lengths, opposed thumb, nails.
# local axes: +Y fingers, +Z back of the hand, palm looks at -Z. Thumb side: right hand -X, left hand +X
NAIL = clay('nail', (.52, .30, .20), rough=.35, bump=.05); FK = [(.032, .084, (.036, .023, .018)), (.0108, .089, (.040, .026, .019)), (-.0108, .086, (.037, .024, .018)), (-.032, .077, (.029, .018, .016))]
RINGP = {}
def hand(nm, side, pose, mat=None, nail=None, bar=.03, thin=1.0, long=1.0, claw=False):
    t = 1 if side == 'L' else -1; rf = .0098 * thin; P = []; NL = []
    for i in range(5):                                                                     # palm: a soft slab, thicker at the heel and under the thumb
        for j in range(4): P.append(E(t * (.031 - .0207 * j) * (.86 + .035 * i), .012 + .016 * i, -.001 - .002 * (i < 2), .0145 * (.7 + .3 * thin), .014, .0135 * (.75 + .25 * thin)))
    P += [E(t * .027, .026, -.008, .016, .024, .014), E(-t * .024, .026, -.006, .013, .026, .012)] + capsule((0, -.034, 0), (0, .012, 0), .0225 * (.6 + .4 * thin), .025 * (.6 + .4 * thin), 12)
    for k, (x, y, ln) in enumerate(FK):
        ln = [q * long for q in ln]; x *= t; p = Vector((x, y, 0)); yaw = {'open': 15, 'fear': 19, 'rest': 4, 'touch': 8, 'press': 17}.get(pose, 0) * (1.5 - k) / 1.5 * t
        if pose in ('grip',): R_ = bar + rf; B = [atan(.030 / R_) + atan(ln[0] / 2 / R_), atan(ln[0] / 2 / R_) + atan(ln[1] / 2 / R_), atan(ln[1] / 2 / R_) + atan(ln[2] / 2 / R_)]
        else: B = [rad(v) for v in {'open': (4, 10, 8), 'fear': (-8, 26, 22), 'rest': (22 + 5 * k, 26, 16), 'fist': (78, 88, 55), 'pinch': (48 + 4 * k, 42, 24), 'hook': (26, 46, 40), 'hold': (-3, 2, 3), 'clasp': (24, 58, 34), 'squeeze': (34, 72, 46), 'touch': (10 + 3 * k, 16, 10), 'press': (-4, 3, 2)}[pose]]
        a = 0; r = rf * (1.0 if k < 3 else .88)
        for j in range(3):
            a += B[j]; d = Vector((sin(rad(yaw)) * cos(a), cos(rad(yaw)) * cos(a), -sin(a))); q = p + d * ln[j]; r2 = r * (.93 if j < 2 else (.25 if claw else .86)); P += capsule(p, q, r * 1.04, r2, 9); P.append(E(*p, r * 1.10, r * 1.10, r * 1.10))
            if k == 2 and j == 0: RINGP[nm] = ((p + q) / 2, d.copy(), r)
            if j == 2 and not claw: up = d.cross(Vector((1, 0, 0))); up = up if up.length > .1 else Vector((0, 0, 1)); up.normalize(); up = -up if up.dot(Vector((0, sin(a), cos(a)))) < 0 else up; NL.append((q - d * r * .1 + up * r * .62, d, up, r))
            p, r = q, r2
    b = Vector((t * .032, .020, -.006)); r = rf * 1.18
    if pose in ('grip', 'fist'):
        rr_ = (bar if pose == 'grip' else .012) + r; c = Vector((0, .070, -.013 - rr_ + r)); T = [b] + [Vector((t * lerp(.036, .018, u), c.y - rr_ * 1.12 * cos(lerp(-.25, 1.25 * long, u)), c.z - rr_ * 1.12 * sin(lerp(-.25, 1.25 * long, u)))) for u in (.25, .62, 1)]
    else:
        v = {'open': ((.72, .62, -.25), (.62, .76, -.10), (.50, .86, -.02)), 'fear': ((.80, .52, -.25), (.80, .60, .0), (.66, .72, .12)), 'rest': ((.42, .78, -.46), (.22, .88, -.40), (.05, .92, -.36)), 'pinch': ((.30, .72, -.62), (.05, .86, -.50), (-.10, .90, -.40)), 'hold': ((.30, .50, -1.05), (.02, 1, -.04), (-.10, 1, .12)), 'clasp': ((.55, .72, -.55), (.20, .75, -.75), (-.25, .70, -.70)), 'squeeze': ((.50, .72, -.60), (.10, .72, -.80), (-.40, .60, -.70)), 'touch': ((.62, .68, -.25), (.45, .85, -.22), (.30, .92, -.2)), 'press': ((.85, .50, -.10), (.72, .70, .02), (.55, .84, .05)), 'hook': ((.6, .6, -.5), (.35, .75, -.55), (.1, .8, -.6))}[pose]; T = [b]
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
    for q in [o] + list(o.children_recursive): q.hide_render = (not v) or bool(q.get('cut'))
