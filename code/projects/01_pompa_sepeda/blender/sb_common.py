"""Helper bersama: material PBR (SSS, bump, rim/fresnel, specular), primitif, Boxes, daun, scatter, anim node."""
import bpy, math, random
from mathutils import Vector, Matrix

D = bpy.data
R = math.radians


# ---------------- materials ----------------
def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def _set(b, name, val):
    try:
        if name in b.inputs:
            b.inputs[name].default_value = val
            return True
    except Exception:
        pass
    return False


def mat(name, color, rough=0.6, metal=0.0, alpha=1.0, emit=None, emit_k=0.0, blended=False, dithered=False,
        sss=0.0, spec=None, coat=0.0, bump=0.0, bump_scale=25.0):
    """Principled PBR material. sss = subsurface weight (daun/kulit), bump = bump strength (noise), spec = Specular IOR Level."""
    if name in D.materials:
        return D.materials[name]
    m = D.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = _bsdf(m)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    if blended or dithered or alpha < 1:
        try:
            m.surface_render_method = 'BLENDED' if blended else 'DITHERED'
        except Exception:
            pass
    if emit is not None:
        _set(b, 'Emission Color', (*emit, 1))
        _set(b, 'Emission Strength', emit_k)
    if sss > 0:
        _set(b, 'Subsurface Weight', sss)
        _set(b, 'Subsurface Radius', (0.12, 0.08, 0.04))
        try:
            _set(b, 'Subsurface Scale', 0.08)
        except Exception:
            pass
    if spec is not None:
        _set(b, 'Specular IOR Level', spec)
    if coat > 0:
        _set(b, 'Coat Weight', coat)
        _set(b, 'Coat Roughness', 0.05)
    if bump > 0:
        nt = m.node_tree
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bump_scale
        nz.inputs['Detail'].default_value = 5.0
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.02
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    m.diffuse_color = (*color, 1)
    return m


def noisy(m, c2, scale=8.0, detail=4.0, coord='Object'):
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = detail
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = b.inputs['Base Color'].default_value[:]
    ramp.color_ramp.elements[1].color = (*c2, 1)
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(tc.outputs[coord], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def add_rim(m, color=(1.0, 0.92, 0.75), strength=0.35):
    """Fresnel / rim light: Layer Weight (Facing: 0 di tengah, 1 di tepi) -> Emission Strength."""
    nt = m.node_tree
    b = _bsdf(m)
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.25
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = strength
    nt.links.new(lw.outputs['Facing'], mul.inputs[0])
    _set(b, 'Emission Color', (*color, 1))
    if 'Emission Strength' in b.inputs:
        for l in list(b.inputs['Emission Strength'].links):
            nt.links.remove(l)
        nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    return m


def value_node(m, name, v):
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeValue')
    n.name = name
    n.label = name
    n.outputs[0].default_value = v
    return n


def alpha_node(m, name='Fade', v=1.0):
    """Alpha dikendalikan node Value bernama `name` (untuk fade in/out partikel, splash, gelembung)."""
    nt = m.node_tree
    b = _bsdf(m)
    n = value_node(m, name, v)
    for l in list(b.inputs['Alpha'].links):
        nt.links.remove(l)
    nt.links.new(n.outputs[0], b.inputs['Alpha'])
    return n


def math_node(nt, op, a=None, b=None, va=None, vb=None):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    if a is not None:
        nt.links.new(a, n.inputs[0])
    elif va is not None:
        n.inputs[0].default_value = va
    if b is not None:
        nt.links.new(b, n.inputs[1])
    elif vb is not None:
        n.inputs[1].default_value = vb
    return n.outputs[0]


# ---------------- primitives ----------------
def link(o, parent=None):
    if parent:
        o.parent = parent
    return o


def _smooth(o, angle=0.6):
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=angle)
    except Exception:
        pass


def cyl(name, r, h, loc, m, verts=32, rot=(0, 0, 0), r2=None, parent=None, base=False, smooth=True):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(0, 0, 0))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    if base:
        o.data.transform(Matrix.Translation((0, 0, h / 2)))
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    if smooth:
        _smooth(o)
    return link(o, parent)


def limb(name, r, length, m, parent=None, r2=None):
    """Silinder/kerucut dari pangkal (0,0,0) memanjang ke -Z (untuk anggota badan / tiang)."""
    o = cyl(name, r, length, (0, 0, 0), m, verts=14, r2=r2, base=False, smooth=True)
    o.data.transform(Matrix.Translation((0, 0, -length / 2)))
    return link(o, parent)


def box(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.data.transform(Matrix.Diagonal((*size, 1)))
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    return link(o, parent)


def sphere(name, r, loc, m, parent=None, seg=20, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    _smooth(o, 3.1)
    return link(o, parent)


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = D.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.empty_display_size = 0.2
    return link(o, parent)


def mesh_obj(name, verts, faces, m, smooth=False, parent=None):
    me = D.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = D.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if isinstance(m, (list, tuple)):
        for mm in m:
            me.materials.append(mm)
    else:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return link(o, parent)


def text(name, body, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.012, parent=None, align='CENTER'):
    cu = D.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = 'CENTER'
    o = D.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    cu.materials.append(m)
    return link(o, parent)


def curve(name, pts, r, m, parent=None, cyclic=False, res=3):
    cu = D.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for j, p in enumerate(pts):
        sp.points[j].co = (*p, 1)
    sp.use_cyclic_u = cyclic
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    o = D.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    return link(o, parent)


def sag(a, b, n=18, drop=0.3):
    a, b = Vector(a), Vector(b)
    return [tuple(a.lerp(b, i / n) - Vector((0, 0, drop * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]


def leaf_mesh(name, length, width, droop, m, seg=8, fold=0.08, parent=None):
    V, F = [], []
    for i in range(seg + 1):
        t = i / seg
        x = t * length
        w = width * math.sin(math.pi * min(1, t * 1.05)) * (1 - 0.25 * t)
        z = -droop * t * t
        V += [(x, -w / 2, z - fold * w), (x, 0, z), (x, w / 2, z - fold * w)]
    for i in range(seg):
        a = i * 3
        F += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    return mesh_obj(name, V, F, m, smooth=True, parent=parent)


def ring_pts(cx, cy, cz, r, n=32, axis_plane='XZ', ry=1.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        if axis_plane == 'XZ':
            pts.append((cx + r * math.cos(a), cy, cz + r * ry * math.sin(a)))
        elif axis_plane == 'XY':
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), cz))
        else:
            pts.append((cx, cy + r * math.cos(a), cz + r * ry * math.sin(a)))
    return pts


# ---------------- Boxes: gabung banyak kotak/titik jadi satu mesh ----------------
class Boxes:
    def __init__(self):
        self.V, self.F, self.MI, self.A = [], [], [], {}

    def _attr(self, n, attrs):
        for k, v in (attrs or {}).items():
            self.A.setdefault(k, []).extend([v] * n)

    def add(self, center, size, rx=0.0, rz=0.0, ry=0.0, mi=0, attrs=None):
        Mx = Matrix.Translation(center) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
        b = len(self.V)
        for dx in (-1, 1):
            for dy in (-1, 1):
                for dz in (-1, 1):
                    self.V.append(tuple(Mx @ Vector((dx * size[0] / 2, dy * size[1] / 2, dz * size[2] / 2))))
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self.F.append(tuple(b + i for i in f))
            self.MI.append(mi)
        self._attr(8, attrs)

    def between(self, p1, p2, w, h, mi=0):
        p1, p2 = Vector(p1), Vector(p2)
        d = p2 - p1
        hzp = math.hypot(d.x, d.y)
        L = d.length
        if L < 1e-4:
            return
        rx = math.atan2(d.z, hzp)
        rz = math.atan2(-d.x, d.y) if hzp > 1e-6 else 0.0
        self.add((p1 + p2) / 2, (w, L, h), rx=rx, rz=rz, mi=mi)

    def cyl(self, center, r, h, n=8, rx=0.0, rz=0.0, ry=0.0, mi=0):
        Mx = Matrix.Translation(center) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
        b = len(self.V)
        for zz in (-h / 2, h / 2):
            for i in range(n):
                a = 2 * math.pi * i / n
                self.V.append(tuple(Mx @ Vector((r * math.cos(a), r * math.sin(a), zz))))
        self.F.append(tuple(b + i for i in reversed(range(n))))
        self.MI.append(mi)
        self.F.append(tuple(b + n + i for i in range(n)))
        self.MI.append(mi)
        for i in range(n):
            j = (i + 1) % n
            self.F.append((b + i, b + j, b + n + j, b + n + i))
            self.MI.append(mi)

    def dot(self, center, r, mi=0, attrs=None, squash=1.0):
        c = Vector(center)
        b = len(self.V)
        for v in ((r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r * squash), (0, 0, -r * squash)):
            self.V.append(tuple(c + Vector(v)))
        for f in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
            self.F.append(tuple(b + i for i in f))
            self.MI.append(mi)
        self._attr(6, attrs)

    def build(self, name, mats, parent=None, smooth=False):
        if not self.V:
            return None
        o = mesh_obj(name, self.V, self.F, mats, parent=parent, smooth=smooth)
        for p, mi in zip(o.data.polygons, self.MI):
            p.material_index = mi
        for k, vals in self.A.items():
            at = o.data.attributes.new(k, 'FLOAT', 'POINT')
            at.data.foreach_set('value', vals)
        return o


def scatter_tufts(name, spots, mats, seed=1, parent=None):
    """Instanced scattering: banyak rumpun rumput/bunga kecil digabung jadi 1 mesh (Boxes)."""
    rnd = random.Random(seed)
    bx = Boxes()
    for (x, y, z) in spots:
        for k in range(rnd.randint(3, 5)):
            a = rnd.uniform(0, math.tau)
            h = rnd.uniform(0.08, 0.24)
            bx.add((x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.05, 0.05), z + h / 2),
                   (rnd.uniform(0.015, 0.03), rnd.uniform(0.015, 0.03), h), rx=rnd.uniform(-0.4, 0.4), ry=rnd.uniform(-0.4, 0.4),
                   rz=a, mi=rnd.randint(0, len(mats) - 1))
    return bx.build(name, mats, parent=parent)
