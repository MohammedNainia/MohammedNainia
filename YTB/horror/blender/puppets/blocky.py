"""Roblox-STYLE blocky puppets (our own look; no Roblox assets): R6-style avatar (box head, torso, arms, legs on
pivots), painted-on decal faces swapped by scale, smooth plastic materials, flat textured floors.
Built at rest facing -Y (front), root at the feet. Units: 1 stud = S metres. Poses are pivot rotations.
Decal textures: library/textures/blocky (made by YTB/horror/licked_hand/decals.py)."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

S = 0.2                                                                 # metres per stud
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library', 'textures', 'blocky')
HIDE = 1e-4


def lin(c): return tuple(v ** 2.2 for v in c)                          # sRGB-ish colours to linear


# ------------------------------------------------------------------ materials
def plastic(name, rgb, rough=0.42, spec=0.35, emit=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(rgb), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(rgb), 1); b.inputs['Emission Strength'].default_value = emit
    return m


def image(name):
    p = os.path.join(TEX, name + '.png')
    im = bpy.data.images.get(name + '.png') or bpy.data.images.load(p, check_existing=True)
    return im


def decal_mat(name, emit=0.0, rough=0.5):
    """an image with alpha painted onto a surface; emit > 0 makes it glow (screens, the thing's eyes)"""
    key = 'decal_' + name + ('_e' if emit else '')
    m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = image(name); t.interpolation = 'Closest' if False else 'Linear'
    L.new(t.outputs['Color'], b.inputs['Base Color']); L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough
    if emit:
        L.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m


def planks(name, a, b, scale=4.0, rough=0.55, bricks=False):
    """flat Roblox-like 'WoodPlanks' / 'Tiles': a brick pattern in world space, no bump"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = rough; bs.inputs['Specular IOR Level'].default_value = 0.3
    geo = N.new('ShaderNodeNewGeometry'); br = N.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = (*lin(a), 1); br.inputs['Color2'].default_value = (*lin(b), 1)
    br.inputs['Mortar'].default_value = (*lin(tuple(v * 0.55 for v in a)), 1)
    br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = 0.012
    if bricks: br.inputs['Brick Width'].default_value = 0.5; br.inputs['Row Height'].default_value = 0.5
    else: br.inputs['Brick Width'].default_value = 1.6; br.inputs['Row Height'].default_value = 0.22
    br.offset = 0.5
    L.new(geo.outputs['Position'], br.inputs['Vector']); L.new(br.outputs['Color'], bs.inputs['Base Color'])
    return m


# ------------------------------------------------------------------ geometry
def _link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.05, parent=None, studs=True, rot=(0, 0, 0)):
    """a crisp plastic block: size and loc in studs (studs=True) or metres; bevel in studs"""
    k = S if studs else 1.0
    bm = bmesh.new(); bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((size[0] * k, size[1] * k, size[2] * k, 1.0)), calc_uvs=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    ob.location = Vector(loc) * k; ob.rotation_euler = rot
    if bevel:
        b = ob.modifiers.new('bevel', 'BEVEL'); b.width = bevel * S; b.segments = 3; b.limit_method = 'ANGLE'
        b.harden_normals = True
    for p in me.polygons: p.use_smooth = True
    if mat: me.materials.append(mat)
    if parent: setp(ob, parent)
    return ob


def setp(ob, par):
    ob.parent = par; ob.matrix_parent_inverse = Matrix.Identity(4); return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = _link(bpy.data.objects.new(name, None)); e.location = loc; e.empty_display_size = 0.05
    if parent: setp(e, parent)
    return e


def quad(name, center, normal, w, h, mat, parent=None, up=(0, 0, 1)):
    """a decal plane facing `normal` (towards the viewer), UV u = screen right, v = up; metres"""
    n = Vector(normal).normalized(); u = Vector(up)
    if abs(n.dot(u)) > 0.99: u = Vector((0, 1, 0)) if abs(n.z) > 0.99 else Vector((0, 0, 1))
    r = (-n).cross(u).normalized(); u = n.cross(r).normalized()
    c = Vector(center)
    vs = [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, (a, b) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = (a, b)
    me.materials.append(mat)
    ob = _link(bpy.data.objects.new(name, me))
    if parent: setp(ob, parent)
    return ob


def rot_to(dir_world, front_hint=(0, -1, 0)):
    """rotation matrix whose local -Z points along dir_world and local -Y leans towards front_hint"""
    z = -Vector(dir_world).normalized(); f = Vector(front_hint)
    y = -(f - z * f.dot(z));
    if y.length < 1e-6: y = Vector((0, 1, 0)) - z * z.y
    y.normalize(); x = y.cross(z)
    return Matrix((x, y, z)).transposed()


# ------------------------------------------------------------------ avatar
class Avatar:
    """R6-style: pivots root > (neck, armL, armR, legL, legR). Her right is -X (she faces -Y)."""
    def __init__(self, name, skin, shirt, pants, shoes=(0.95, 0.95, 0.95), sleeve=None):
        self.name = name
        m_skin = plastic(name + '_skin', skin); m_shirt = plastic(name + '_shirt', shirt)
        m_sleeve = plastic(name + '_sleeve', sleeve or shirt); m_pants = plastic(name + '_pants', pants, rough=0.55)
        m_shoes = plastic(name + '_shoes', shoes)
        self.root = empty(name)
        self.torso = box(name + '_torso', (2, 1, 2), (0, 0, 3), m_shirt, 0.06, self.root)
        self.p = {}
        self.p['neck'] = empty(name + '_neck', Vector((0, 0, 4)) * S, self.root)
        self.head = box(name + '_head', (1.25, 1.2, 1.2), (0, 0, 0.62), m_skin, 0.26, self.p['neck'])
        for side, sx in (('R', -1), ('L', 1)):
            a = self.p['arm' + side] = empty(name + '_arm' + side, Vector((sx * 1.5, 0, 3.8)) * S, self.root)
            box(name + '_sleeve' + side, (1, 1, 1.55), (0, 0, -0.575), m_sleeve, 0.06, a)
            box(name + '_hand' + side, (0.96, 0.96, 0.47), (0, 0, -1.565), m_skin, 0.08, a)
            g = self.p['leg' + side] = empty(name + '_leg' + side, Vector((sx * 0.5, 0, 2.0)) * S, self.root)
            box(name + '_pants' + side, (1, 1, 1.6), (0, 0, -0.8), m_pants, 0.05, g)
            box(name + '_shoe' + side, (1.02, 1.12, 0.42), (0, -0.05, -1.79), m_shoes, 0.08, g)
        self.faces = {}
        self.state = dict(loc=Vector((0, 0, 0)), rot=Euler((0, 0, 0)))
        self.rest()

    def add_faces(self, names, prefix):
        for n in names:
            q = quad(self.name + '_face_' + n, Vector((0, -0.6 * S - 0.0012, 0.6 * S)), (0, -1, 0), 1.2 * S, 1.2 * S,
                     decal_mat(prefix + n), self.p['neck'])
            self.faces[n] = q
        self.face(names[0])

    # ---- posing
    def rest(self):
        self.j = {k: Euler((0, 0, 0)) for k in self.p}
        self.cur_face = next(iter(self.faces), None)

    def place(self, loc, rz=0.0, rx=0.0, ry=0.0):
        self.state['loc'] = Vector(loc); self.state['rot'] = Euler((rx, ry, rz))

    def joint(self, k, rx=0.0, ry=0.0, rz=0.0, deg=True):
        f = math.radians if deg else (lambda v: v)
        self.j[k] = Euler((f(rx), f(ry), f(rz)))

    def aim(self, k, dir_world, front_hint=(0, -1, 0)):
        """point a limb (its -Z) along a world direction, whatever the root's rotation"""
        R = self.state['rot'].to_matrix()
        self.j[k] = (R.inverted() @ rot_to(dir_world, front_hint)).to_euler()

    def joint_world(self, k):
        R = self.state['rot'].to_matrix(); return self.state['loc'] + R @ Vector(self.p[k].location)

    def hand_world(self, side='R'):
        R = self.state['rot'].to_matrix(); J = self.j['arm' + side].to_matrix()
        return self.joint_world('arm' + side) + R @ J @ Vector((0, 0, -1.6 * S))

    def face(self, n):
        if n in self.faces: self.cur_face = n

    def walk(self, ph, amp=32.0, arms=True):
        s = math.sin(ph)
        self.joint('legL', amp * s); self.joint('legR', -amp * s)
        if arms: self.joint('armL', -amp * 0.8 * s); self.joint('armR', amp * 0.8 * s)

    def key(self, f):
        r = self.root; r.location = self.state['loc']; r.rotation_euler = self.state['rot']
        r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
        for k, e in self.p.items():
            e.rotation_euler = self.j[k]; e.keyframe_insert('rotation_euler', frame=f)
        for n, q in self.faces.items():
            q.scale = (1, 1, 1) if n == self.cur_face else (HIDE, HIDE, HIDE); q.keyframe_insert('scale', frame=f)


def haru(name='Haru'):
    """Haru in blocks: black hair (cap, fringe, sides, long back), mustard hoodie with hood and pocket, jeans"""
    a = Avatar(name, skin=(0.97, 0.83, 0.70), shirt=(0.93, 0.66, 0.20), pants=(0.22, 0.30, 0.50),
               shoes=(0.93, 0.93, 0.95))
    hair = plastic(name + '_hair', (0.09, 0.08, 0.10), rough=0.38, spec=0.5)
    dark = plastic(name + '_hood', (0.80, 0.53, 0.14)); white = plastic(name + '_string', (0.95, 0.95, 0.92))
    nk = a.p['neck']
    box(name + '_hair_cap', (1.38, 1.32, 0.42), (0, 0.04, 1.18), hair, 0.16, nk)
    box(name + '_hair_fringe', (1.36, 0.22, 0.34), (0, -0.56, 1.02), hair, 0.08, nk)
    for sx in (-1, 1):
        box(name + '_hair_side%d' % sx, (0.2, 1.1, 1.05), (sx * 0.68, 0.06, 0.72), hair, 0.08, nk)
    box(name + '_hair_back', (1.38, 0.34, 1.75), (0, 0.62, 0.42), hair, 0.12, nk)
    box(name + '_hood', (1.7, 0.55, 0.62), (0, 0.66, 3.82), dark, 0.12, a.root)
    box(name + '_pocket', (1.3, 0.08, 0.55), (0, -0.52, 2.45), dark, 0.03, a.root)
    for sx in (-1, 1): box(name + '_string%d' % sx, (0.08, 0.06, 0.6), (sx * 0.28, -0.53, 3.45), white, 0.0, a.root)
    a.add_faces(['calm', 'neutral', 'uneasy', 'scared', 'terrified', 'closed', 'squeeze', 'cry'], 'haru_')
    return a


# ------------------------------------------------------------------ Mochi, a blocky little dog
class Dog:
    def __init__(self, name='Mochi'):
        cream = plastic(name + '_cream', (0.97, 0.89, 0.74)); brown = plastic(name + '_brown', (0.62, 0.40, 0.22))
        self.name = name; self.root = empty(name)
        self.body = box(name + '_body', (1.1, 1.8, 0.95), (0, 0, 1.12), cream, 0.12, self.root)
        box(name + '_patch', (1.12, 0.7, 0.5), (0, 0.35, 1.45), brown, 0.1, self.root)
        self.p = {}
        for k, (x, y) in dict(FL=(-0.33, -0.65), FR=(0.33, -0.65), BL=(-0.33, 0.65), BR=(0.33, 0.65)).items():
            g = self.p['leg' + k] = empty(name + '_leg' + k, Vector((x, y, 0.75)) * S, self.root)
            box(name + '_leg' + k + 'm', (0.36, 0.36, 0.75), (0, 0, -0.375), cream, 0.06, g)
        h = self.p['head'] = empty(name + '_neck', Vector((0, -0.8, 1.45)) * S, self.root)
        box(name + '_head', (1.05, 0.95, 0.95), (0, -0.35, 0.3), cream, 0.16, h)
        box(name + '_snout', (0.58, 0.45, 0.42), (0, -0.95, 0.08), cream, 0.1, h)
        for sx in (-1, 1): box(name + '_ear%d' % sx, (0.32, 0.16, 0.42), (sx * 0.36, -0.22, 0.88), brown, 0.06, h, rot=(0, sx * 0.25, 0))
        t = self.p['tail'] = empty(name + '_tailp', Vector((0, 0.85, 1.45)) * S, self.root)
        box(name + '_tail', (0.26, 0.26, 0.6), (0, 0.08, 0.28), brown, 0.08, t, rot=(-0.5, 0, 0))
        self.eyes, self.snouts = {}, {}
        for n in ('eyes', 'eyes_scared', 'eyes_shut'):
            self.eyes[n] = quad(name + '_' + n, Vector((0, -0.83 * S - 0.0012, 0.38 * S)), (0, -1, 0), 0.95 * S, 0.95 * S, decal_mat('mochi_' + n), h)
        for n in ('snout_happy', 'snout_sad'):
            self.snouts[n] = quad(name + '_' + n, Vector((0, -1.175 * S - 0.0012, 0.08 * S)), (0, -1, 0), 0.5 * S, 0.5 * S, decal_mat('mochi_' + n), h)
        self.state = dict(loc=Vector((0, 0, 0)), rot=Euler((0, 0, 0))); self.rest()

    def rest(self):
        self.j = {k: Euler((0, 0, 0)) for k in self.p}; self.e = 'eyes'; self.s = 'snout_happy'

    def place(self, loc, rz=0.0, rx=0.0, ry=0.0):
        self.state['loc'] = Vector(loc); self.state['rot'] = Euler((rx, ry, rz))

    def joint(self, k, rx=0.0, ry=0.0, rz=0.0):
        self.j[k] = Euler((math.radians(rx), math.radians(ry), math.radians(rz)))

    def mood(self, eyes='eyes', snout='snout_happy'): self.e, self.s = eyes, snout

    def trot(self, ph, amp=30):
        s = math.sin(ph)
        for k, sg in (('legFL', 1), ('legBR', 1), ('legFR', -1), ('legBL', -1)): self.joint(k, amp * s * sg)

    def wag(self, t, amp=35): self.joint('tail', 0, 0, amp * math.sin(t * 14))

    def key(self, f):
        r = self.root; r.location = self.state['loc']; r.rotation_euler = self.state['rot']
        r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
        for k, e in self.p.items(): e.rotation_euler = self.j[k]; e.keyframe_insert('rotation_euler', frame=f)
        for n, q in self.eyes.items(): q.scale = (1, 1, 1) if n == self.e else (HIDE,) * 3; q.keyframe_insert('scale', frame=f)
        for n, q in self.snouts.items(): q.scale = (1, 1, 1) if n == self.s else (HIDE,) * 3; q.keyframe_insert('scale', frame=f)
