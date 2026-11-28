"""Blocky (Roblox-STYLE, our own) vehicles, sets and extra cast for the blocky reels. Built on blocky.py.
Metres throughout. Vehicles face +Y with their origin on the ground at the centre; UK cars: the driver sits on the
right (+X). Things that move are keyed by the scene each frame."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler
import blocky as B
from blocky import S, box, quad, plastic, decal_mat, empty, setp, lin


def mbox(name, size, loc, mat, bevel=0.02, parent=None, rot=(0, 0, 0)):
    return box(name, size, loc, mat, bevel / S, parent, studs=False, rot=rot)


def cyl(name, r, depth, loc, mat, parent=None, rot=(0, 0, 0), verts=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=depth)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    b = ob.modifiers.new('bevel', 'BEVEL'); b.width = 0.01; b.segments = 2; b.limit_method = 'ANGLE'; b.harden_normals = True
    if parent: setp(ob, parent)
    return ob


def spot(name, loc, energy, size_deg=50, blend=0.4, color=(1, 1, 1), parent=None, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = energy; ld.spot_size = math.radians(size_deg); ld.spot_blend = blend
    ld.color = color; ld.shadow_soft_size = 0.05
    ob = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot
    if parent: setp(ob, parent)
    return ob


def area(name, loc, energy, size, color=(1, 1, 1), parent=None, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    ob = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot
    if parent: setp(ob, parent)
    return ob


class Mover:
    """an object root moved along the ground (location + yaw), keyed each frame"""
    def place(self, loc, rz=0.0): self.loc = Vector(loc); self.rz = rz

    def world(self, p):
        return self.loc + Matrix.Rotation(self.rz, 3, 'Z') @ Vector(p)

    def wdir(self, d):
        return Matrix.Rotation(self.rz, 3, 'Z') @ Vector(d)

    def key(self, f):
        self.root.location = self.loc; self.root.rotation_euler = (0, 0, self.rz)
        self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)


# ------------------------------------------------------------------ Mum's car
class Car(Mover):
    SEAT_Z = 0.45                                                       # top of the seat cushions
    DRIVER = Vector((0.38, 0.0, 0.0)); REAR_R = Vector((0.38, -0.85, 0.0)); REAR_L = Vector((-0.38, -0.85, 0.0))
    MIRROR = Vector((0.04, 0.66, 1.24))

    def __init__(self, name='car', color=(0.22, 0.58, 0.62)):
        self.root = empty(name); r = self.root
        body = plastic(name + '_body', color, rough=0.3, spec=0.6); dark = plastic(name + '_trim', (0.08, 0.08, 0.09), rough=0.5)
        seat = plastic(name + '_seat', (0.28, 0.26, 0.30), rough=0.8); dash = plastic(name + '_dash', (0.12, 0.12, 0.14), rough=0.6)
        tyre = plastic('tyre', (0.05, 0.05, 0.05), rough=0.8); hub = plastic('hub', (0.7, 0.7, 0.72), rough=0.3, spec=0.6)
        mbox(name + '_floor', (1.5, 3.4, 0.06), (0, 0, 0.24), dark, 0.01, r)
        mbox(name + '_front', (1.62, 1.0, 0.52), (0, 1.25, 0.46), body, 0.06, r)          # bonnet block
        mbox(name + '_rear', (1.62, 0.62, 0.52), (0, -1.45, 0.46), body, 0.06, r)         # boot block
        for sx in (-1, 1):
            mbox(name + '_door_f%d' % sx, (0.08, 0.96, 0.52), (sx * 0.77, 0.27, 0.46), body, 0.02, r)
            mbox(name + '_sill%d' % sx, (0.1, 2.0, 0.1), (sx * 0.77, -0.25, 0.22), dark, 0.02, r)
            for y, nm in ((0.76, 'A'), (-0.2, 'B'), (-1.14, 'C')):
                mbox(name + '_pillar%s%d' % (nm, sx), (0.07, 0.08, 0.68), (sx * 0.74, y, 1.06), body, 0.015, r)
            for y in (1.1, -1.1):
                cyl(name + '_tyre%d_%g' % (sx, y), 0.24, 0.2, (sx * 0.74, y, 0.24), tyre, r, rot=(0, math.pi / 2, 0))
                cyl(name + '_hub%d_%g' % (sx, y), 0.12, 0.21, (sx * 0.74, y, 0.24), hub, r, rot=(0, math.pi / 2, 0))
        mbox(name + '_door_rR', (0.08, 0.9, 0.52), (0.77, -0.68, 0.46), body, 0.02, r)
        self.door = empty(name + '_door_hinge', (-0.77, -0.23, 0.0), r)                  # rear-left door, hinged at the front
        mbox(name + '_door_rL', (0.08, 0.9, 0.52), (0, -0.45, 0.46), body, 0.02, self.door)
        mbox(name + '_roof', (1.52, 1.98, 0.07), (0, -0.19, 1.43), body, 0.03, r)
        mbox(name + '_dashboard', (1.5, 0.32, 0.24), (0, 0.72, 0.82), dash, 0.03, r)
        quad(name + '_speedo', Vector((0.38, 0.555, 0.86)), (0, -1, 0), 0.17, 0.17, decal_mat('speedo', emit=1.2), r)
        self.needle = empty(name + '_needle', (0.38, 0.552, 0.86), r)
        mbox(name + '_needle_m', (0.008, 0.004, 0.07), (0, 0, 0.03), plastic('needle', (1.0, 0.35, 0.2), emit=2.0), 0.0, self.needle)
        self.wheel = empty(name + '_wheel', (0.38, 0.5, 0.9), r); self.wheel.rotation_euler = (math.radians(-25), 0, 0)
        for k in range(12):                                             # a ring of blocks, so the gauges show through
            ang = k * math.pi / 6
            mbox(name + '_rim%d' % k, (0.09, 0.03, 0.03), (0.16 * math.cos(ang), 0, 0.16 * math.sin(ang)), dark, 0.008, self.wheel, rot=(0, -ang + math.pi / 2, 0))
        mbox(name + '_spoke', (0.3, 0.02, 0.03), (0, 0, 0), dark, 0.008, self.wheel)
        for sx, x in (('R', 0.38), ('L', -0.38)):
            mbox(name + '_seat_%s' % sx, (0.5, 0.5, 0.12), (x, 0.0, Car.SEAT_Z - 0.06), seat, 0.03, r)
            mbox(name + '_back_%s' % sx, (0.5, 0.12, 0.66), (x, -0.27, Car.SEAT_Z + 0.33), seat, 0.03, r)
            mbox(name + '_rest_%s' % sx, (0.3, 0.1, 0.14), (x, -0.28, Car.SEAT_Z + 0.76), seat, 0.03, r)
        mbox(name + '_bench', (1.36, 0.5, 0.12), (0, -0.85, Car.SEAT_Z - 0.06), seat, 0.03, r)
        mbox(name + '_bench_back', (1.36, 0.12, 0.6), (0, -1.1, Car.SEAT_Z + 0.3), seat, 0.03, r)
        # the rear-view mirror: a pivot so the scene can angle it for a shot (its glass faces local -Y)
        self.mirror = empty(name + '_mirror', tuple(Car.MIRROR), r)
        mbox(name + '_mirror_case', (0.26, 0.04, 0.09), (0, 0.022, 0), dark, 0.012, self.mirror)
        glass = bpy.data.materials.get('mirror_glass') or bpy.data.materials.new('mirror_glass'); glass.use_nodes = True
        gb = glass.node_tree.nodes['Principled BSDF']; gb.inputs['Metallic'].default_value = 1.0; gb.inputs['Roughness'].default_value = 0.02
        quad(name + '_mirror_glass', Vector((0, -0.0005, 0)), (0, -1, 0), 0.24, 0.075, glass, self.mirror)
        # the fogged back window with a handprint (shown only at the end)
        self.fog = quad(name + '_fog', Vector((0, -1.13, 1.02)), (0, 1, 0), 1.36, 0.6, decal_mat('fog_hand', rough=0.2), r)
        # lights
        hl = plastic('headlamp', (1.0, 0.97, 0.88), emit=6.0); tl = plastic('taillamp', (1.0, 0.08, 0.06), emit=3.0)
        for sx in (-1, 1):
            mbox(name + '_hl%d' % sx, (0.34, 0.04, 0.12), (sx * 0.55, 1.755, 0.58), hl, 0.02, r)
            mbox(name + '_tl%d' % sx, (0.3, 0.04, 0.1), (sx * 0.58, -1.765, 0.6), tl, 0.02, r)
            self.beam = spot(name + '_beam%d' % sx, (sx * 0.55, 1.8, 0.6), 260, 55, 0.35, (1.0, 0.95, 0.85), r, rot=(math.radians(84), 0, 0))
        self.dash_glow = area(name + '_dash_glow', (0.3, 0.55, 0.95), 2.0, 0.3, (0.4, 0.65, 1.0), r, rot=(math.radians(-100), 0, 0))
        self.place((0, 0, 0)); self.door_open = 0.0; self.speed = 0.0; self.fog_on = 0.0

    def key(self, f):
        super().key(f)
        self.door.rotation_euler = (0, 0, -math.radians(75) * self.door_open); self.door.keyframe_insert('rotation_euler', frame=f)
        self.needle.rotation_euler = (0, math.radians(-135 + 270 * min(1, self.speed / 100)), 0)
        self.needle.keyframe_insert('rotation_euler', frame=f)
        self.fog.scale = (1, 1, 1) if self.fog_on > 0 else (B.HIDE,) * 3; self.fog.keyframe_insert('scale', frame=f)
        self.mirror.keyframe_insert('rotation_euler', frame=f)

    def aim_mirror(self, cam_local, eye_local):
        """angle the mirror so a camera at cam_local sees eye_local in it (car-local points)"""
        m = Car.MIRROR; n = ((Vector(cam_local) - m).normalized() + (Vector(eye_local) - m).normalized()).normalized()
        self.mirror.rotation_euler = (-n).to_track_quat('Y', 'Z').to_euler()


# ------------------------------------------------------------------ the truck
class Truck(Mover):
    def __init__(self, name='truck'):
        self.root = empty(name); r = self.root
        cab = plastic(name + '_cab', (0.72, 0.14, 0.12), rough=0.35, spec=0.6); chrome = plastic('chrome', (0.8, 0.8, 0.82), rough=0.2, spec=0.8)
        dark = plastic(name + '_dark', (0.06, 0.06, 0.07), rough=0.4); box_m = plastic(name + '_trailer', (0.78, 0.78, 0.80), rough=0.6)
        tyre = plastic('tyre', (0.05, 0.05, 0.05), rough=0.8)
        mbox(name + '_cabin', (2.3, 2.0, 1.75), (0, 0, 1.5), cab, 0.08, r)
        mbox(name + '_hood', (2.2, 1.1, 1.0), (0, 1.5, 1.05), cab, 0.08, r)
        mbox(name + '_grille', (1.4, 0.06, 0.8), (0, 2.06, 1.05), chrome, 0.02, r)
        mbox(name + '_bumper', (2.4, 0.2, 0.25), (0, 2.12, 0.55), chrome, 0.04, r)
        quad(name + '_windscreen', Vector((0, 1.005, 1.95)), (0, 1, 0), 2.0, 0.65, dark, r)
        for sx in (-1, 1):
            quad(name + '_sidewin%d' % sx, Vector((sx * 1.152, 0.2, 1.95)), (sx, 0, 0), 1.2, 0.6, dark, r)
            mbox(name + '_stack%d' % sx, (0.12, 0.12, 1.4), (sx * 1.2, -0.95, 2.6), chrome, 0.03, r)
            for y in (1.4, -0.6, -4.5, -6.0):
                cyl(name + '_tyre%d_%g' % (sx, y), 0.5, 0.35, (sx * 1.05, y, 0.5), tyre, r, rot=(0, math.pi / 2, 0))
        mbox(name + '_trailer', (2.5, 7.0, 2.7), (0, -4.7, 2.05), box_m, 0.05, r)
        hl = plastic('truck_lamp', (1.0, 0.97, 0.9), emit=8.0)
        self.lamps = []
        for sx in (-1, 1):
            mbox(name + '_lamp%d' % sx, (0.4, 0.06, 0.25), (sx * 0.85, 2.09, 0.95), hl, 0.03, r)
            self.lamps.append(spot(name + '_beam%d' % sx, (sx * 0.85, 2.15, 0.95), 600, 40, 0.3, (1.0, 0.97, 0.9), r, rot=(math.radians(86), 0, 0)))
        self.cab_door = (1.16, 0.3, 0.0)                                  # where the trucker climbs down (driver side, UK right)
        self.place((0, -100, 0)); self.flash = 0.0

    def key(self, f):
        super().key(f)
        for l in self.lamps: l.data.energy = 600 * (1 + 7 * self.flash); l.data.keyframe_insert('energy', frame=f)


# ------------------------------------------------------------------ extra cast
def trucker(name='Trucker'):
    a = B.Avatar(name, skin=(0.90, 0.72, 0.58), shirt=(0.70, 0.16, 0.14), pants=(0.25, 0.27, 0.33), shoes=(0.28, 0.20, 0.14))
    nk = a.p['neck']; beard = plastic(name + '_beard', (0.35, 0.22, 0.14), rough=0.8); cap = plastic(name + '_cap', (0.15, 0.25, 0.5))
    box(name + '_beard', (1.3, 0.3, 0.6), (0, -0.5, 0.2), beard, 0.1, nk)
    box(name + '_cap', (1.36, 1.3, 0.4), (0, 0.02, 1.25), cap, 0.12, nk)
    box(name + '_brim', (1.2, 0.6, 0.1), (0, -0.82, 1.1), cap, 0.05, nk)
    for x in (-0.5, 0.5): box(name + '_plaid%g' % x, (0.12, 1.02, 2.02), (x, 0, 3), plastic(name + '_plaid', (0.15, 0.12, 0.12)), 0.0, a.root)
    a.add_faces(['calm', 'shout', 'worried'], 'trucker_')
    return a


def hooded(name='Hood'):
    """the man in the back seat: a dark hoodie, the hood up, pale hands, a dark face with two pale eyes"""
    a = B.Avatar(name, skin=(0.80, 0.81, 0.83), shirt=(0.20, 0.20, 0.23), pants=(0.12, 0.12, 0.14), shoes=(0.05, 0.05, 0.05),
                 sleeve=(0.20, 0.20, 0.23))
    nk = a.p['neck']; hood = plastic(name + '_hood', (0.18, 0.18, 0.21), rough=0.85)
    box(name + '_hood_top', (1.5, 1.4, 0.3), (0, 0.05, 1.32), hood, 0.12, nk)
    box(name + '_hood_back', (1.5, 0.3, 1.4), (0, 0.62, 0.6), hood, 0.12, nk)
    for sx in (-1, 1): box(name + '_hood_side%d' % sx, (0.18, 1.35, 1.35), (sx * 0.72, -0.02, 0.62), hood, 0.08, nk)
    a.add_faces(['face'], 'hood_')
    return a


# ------------------------------------------------------------------ sets
_TREE = None


def tree_collection():
    """one blocky pine, instanced many times (cheap)"""
    global _TREE
    if _TREE: return _TREE
    c = bpy.data.collections.new('TreeProto'); bpy.context.scene.collection.children.link(c)
    trunk = plastic('trunk', (0.36, 0.24, 0.15), rough=0.8); leaf = plastic('leaves', (0.12, 0.30, 0.16), rough=0.7)
    obs = [mbox('t_trunk', (0.35, 0.35, 1.6), (0, 0, 0.8), trunk, 0.03), mbox('t_l1', (2.4, 2.4, 1.2), (0, 0, 2.0), leaf, 0.06),
           mbox('t_l2', (1.8, 1.8, 1.1), (0, 0, 3.0), leaf, 0.06), mbox('t_l3', (1.1, 1.1, 1.0), (0, 0, 3.9), leaf, 0.05)]
    for o in obs:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        c.objects.link(o)
    bpy.context.view_layer.layer_collection.children[c.name].exclude = True
    _TREE = c; return c


def tree(loc, scale=1.0, rz=0.0):
    e = bpy.data.objects.new('tree', None); e.instance_type = 'COLLECTION'; e.instance_collection = tree_collection()
    bpy.context.scene.collection.objects.link(e); e.location = loc; e.scale = (scale,) * 3; e.rotation_euler = (0, 0, rz)
    return e


def road(y0, y1, x=0.0, width=7.0):
    asphalt = plastic('asphalt', (0.16, 0.16, 0.18), rough=0.85); grass = plastic('verge', (0.12, 0.22, 0.12), rough=0.9)
    line = plastic('road_line', (0.92, 0.92, 0.86), rough=0.6)
    L = y1 - y0; cy = (y0 + y1) / 2
    mbox('road', (width, L, 0.1), (x, cy, -0.05), asphalt, 0)
    mbox('verge', (80, L, 0.1), (x, cy, -0.07), grass, 0)
    proto = mbox('dash_proto', (0.15, 3.0, 0.02), (x, y0 + 2, 0.005), line, 0)
    y = y0 + 9.0
    while y < y1:                                                       # dashed centre line: linked copies
        d = proto.copy(); bpy.context.scene.collection.objects.link(d); d.location.y = y; y += 9.0
