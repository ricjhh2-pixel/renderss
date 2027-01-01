"""01 - Pompa Air dari Sepeda Bekas (BICYCLE-POWERED PUMP)
Membangun seluruh set dari kode: halaman rumah + garasi, kebun bedengan (sehat/layu),
sumur batu, sepeda bekas di dudukan besi + pompa + sabuk + selang + klep + klem,
menara kayu 3 m + tandon 200 L, pohon besar, pagar, bukit langit, awan, burung,
karakter orisinal (Pak Dani & Budi) ber-rig lengkap, zoom bubble klep & klem,
pipa bening (water level), partikel (droplet/dust/smoke/bubble), flow arrows,
label istilah 3D, brand di prop. Tanpa aset unduhan.

Node value yang dianimasi shots.py:
  pipa 'Level' (0..1 air di pipa bening)   spray 'T'/'On' (droplet)   flow (bevel_factor)
  housewin 'Lit'   tandon 'Fill' (0..1)    klep 'Flap' (sudut klep)   leak 'On'
"""
import bpy, math, random, os
from mathutils import Vector, Matrix
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sb_common import (D, R, mat, noisy, add_rim, value_node, alpha_node, math_node,
                       cyl, limb, box, sphere, empty, mesh_obj, text, curve, sag,
                       leaf_mesh, ring_pts, Boxes, scatter_tufts)

random.seed(7)
BRAND = '@KebunPakDani'

# ---------------- layout (Z up, kamera memandang ke +Y) ----------------
RIG = Vector((0.0, 3.2, 0.0))          # sepeda + dudukan + pompa (panggung tengah)
RIG_RZ = -0.28
WELL = Vector((3.3, 7.7, 0.0))         # sumur batu
TOWER = Vector((0.6, 9.8, 0.0))        # menara tandon 3 m
GAR = Vector((-5.6, 9.6, 0.0))         # garasi (pintu menghadap -Y)
HOUSE = Vector((6.6, 12.3, 0.0))       # rumah kecil di belakang
TREE = Vector((-6.8, 3.6, 0.0))        # pohon besar (framing kiri)
BENCH = Vector((-4.9, 1.5, 0.0))       # bangku taman
BEDS = [(4.6, 0.6), (4.6, 2.2), (4.6, 3.8), (4.6, 5.4)]   # 4 bedengan
TOWER_H = 3.0

_rot = Matrix.Rotation(RIG_RZ, 4, 'Z')
def wpt(v):
    """titik lokal sepeda -> koordinat dunia"""
    return RIG + (_rot @ Vector(v))


# ---------------- materials ----------------
M = {}
def build_materials():
    M['soil'] = noisy(mat('soil', (0.34, 0.22, 0.12), 0.95), (0.26, 0.17, 0.09), 3.0)
    M['soil_dry'] = noisy(mat('soil_dry', (0.52, 0.40, 0.24), 0.98, bump=0.35, bump_scale=14.0), (0.42, 0.31, 0.17), 4.0)
    M['bed'] = noisy(mat('bed', (0.30, 0.19, 0.10), 0.95), (0.22, 0.14, 0.07), 5.0)
    M['grass'] = noisy(mat('grass', (0.24, 0.46, 0.12), 0.9), (0.32, 0.55, 0.15), 2.2)
    M['grass_y'] = noisy(mat('grass_y', (0.42, 0.44, 0.16), 0.95), (0.50, 0.46, 0.20), 3.0)
    M['path'] = noisy(mat('path', (0.62, 0.58, 0.50), 0.9, bump=0.25, bump_scale=30.0), (0.52, 0.48, 0.40), 12.0)
    M['leaf'] = mat('leaf', (0.16, 0.48, 0.10), 0.65, sss=0.25, bump=0.2, bump_scale=40.0)
    M['leaf2'] = mat('leaf2', (0.26, 0.58, 0.14), 0.65, sss=0.25)
    M['leaf_far'] = mat('leaf_far', (0.30, 0.46, 0.26), 0.9)
    M['wilt'] = mat('wilt', (0.42, 0.42, 0.14), 0.85)
    M['wilt2'] = mat('wilt2', (0.50, 0.44, 0.18), 0.85)
    M['trunk'] = noisy(mat('trunk', (0.40, 0.31, 0.20), 0.9), (0.30, 0.22, 0.14), 7.0)
    M['wood'] = noisy(mat('wood', (0.46, 0.33, 0.19), 0.85), (0.36, 0.25, 0.14), 11.0)
    M['wood2'] = noisy(mat('wood2', (0.55, 0.42, 0.26), 0.85), (0.45, 0.33, 0.19), 13.0)
    M['moss'] = mat('moss', (0.14, 0.30, 0.10), 0.9)
    M['stone'] = noisy(mat('stone', (0.58, 0.57, 0.53), 0.9, bump=0.4, bump_scale=18.0), (0.45, 0.44, 0.41), 9.0)
    M['brick'] = noisy(mat('brick', (0.58, 0.28, 0.16), 0.8), (0.46, 0.20, 0.10), 16.0)
    M['wall'] = noisy(mat('wall', (0.90, 0.83, 0.64), 0.9), (0.84, 0.76, 0.56), 20.0)
    M['roof'] = mat('roof', (0.62, 0.14, 0.09), 0.45, 0.3)
    M['roof_g'] = mat('roof_g', (0.24, 0.34, 0.30), 0.55)
    M['door'] = noisy(mat('door', (0.42, 0.24, 0.11), 0.7), (0.33, 0.18, 0.08), 15.0)
    M['housewin'] = house_window_material()
    M['fence'] = noisy(mat('fence', (0.48, 0.28, 0.15), 0.8), (0.38, 0.20, 0.10), 12.0)
    M['concrete'] = noisy(mat('concrete', (0.64, 0.63, 0.60), 0.95), (0.54, 0.53, 0.50), 14.0)
    M['steel'] = mat('steel', (0.20, 0.22, 0.24), 0.42, 0.7)
    M['galv'] = mat('galv', (0.76, 0.79, 0.81), 0.32, 1.0, spec=0.8)
    M['rust'] = noisy(mat('rust', (0.42, 0.22, 0.10), 0.85), (0.30, 0.14, 0.06), 18.0)
    M['iron'] = noisy(mat('iron', (0.32, 0.34, 0.36), 0.5, metal=0.8), (0.20, 0.20, 0.22), 10.0)
    M['cable'] = mat('cable', (0.04, 0.04, 0.045), 0.6)
    M['belt'] = mat('belt', (0.10, 0.09, 0.08), 0.75)
    M['tyre'] = mat('tyre', (0.06, 0.06, 0.065), 0.85)
    M['frame'] = mat('frame', (0.55, 0.08, 0.07), 0.35, spec=0.8, coat=0.4)
    M['saddle'] = mat('saddle', (0.10, 0.08, 0.07), 0.5)
    M['chrome'] = mat('chrome', (0.85, 0.87, 0.88), 0.15, 1.0, spec=0.9)
    M['pump'] = mat('pump', (0.10, 0.24, 0.45), 0.4, 0.3, coat=0.3)
    M['hose'] = noisy(mat('hose', (0.08, 0.22, 0.50), 0.55), (0.06, 0.16, 0.38), 20.0)
    M['hose_s'] = noisy(mat('hose_s', (0.90, 0.88, 0.82), 0.55), (0.80, 0.77, 0.70), 20.0)
    M['glass'] = mat('glass', (0.75, 0.86, 0.90), 0.05, alpha=0.18, blended=True, spec=0.9)
    M['water'] = mat('water', (0.08, 0.30, 0.42), 0.08, alpha=0.85, blended=True, spec=0.9,
                     emit=(0.10, 0.40, 0.50), emit_k=0.15)
    M['wellwater'] = mat('wellwater', (0.10, 0.26, 0.20), 0.15, alpha=0.9, blended=True, spec=0.8)
    M['bubble'] = mat('bubble', (0.75, 0.92, 1.0), 0.1, alpha=0.55, emit=(0.7, 0.9, 1.0), emit_k=0.8, blended=True)
    M['flow'] = mat('flow', (0.35, 0.85, 1.0), 0.4, alpha=0.85, emit=(0.30, 0.80, 1.0), emit_k=2.2, blended=True)
    M['flow_g'] = mat('flow_g', (0.45, 0.95, 0.55), 0.4, alpha=0.85, emit=(0.40, 0.90, 0.45), emit_k=2.0, blended=True)
    M['warn'] = mat('warn', (1.0, 0.35, 0.10), 0.4, alpha=0.8, emit=(1.0, 0.30, 0.05), emit_k=1.8, blended=True)
    M['label'] = mat('label', (1.0, 0.80, 0.10), 0.4, emit=(1.0, 0.72, 0.05), emit_k=2.2, blended=True)
    M['digits'] = mat('digits', (0.3, 1.0, 0.45), 0.4, emit=(0.3, 1.0, 0.45), emit_k=2.5)
    M['red'] = mat('red', (0.78, 0.09, 0.06), 0.45)
    M['yellow'] = mat('yellow', (1.0, 0.76, 0.06), 0.45, bump=0.15, bump_scale=30.0)
    M['blue'] = mat('blue', (0.07, 0.28, 0.65), 0.45)
    M['white'] = mat('white', (0.94, 0.94, 0.94), 0.5)
    M['sign'] = mat('sign', (0.97, 0.95, 0.88), 0.6)
    M['brand'] = mat('brand', (0.08, 0.10, 0.12), 0.5)
    M['hill'] = mat('hill', (0.42, 0.56, 0.46), 1.0)
    M['hill2'] = mat('hill2', (0.56, 0.66, 0.62), 1.0)
    M['cloud'] = mat('cloud', (0.95, 0.96, 0.98), 1.0)
    M['bird'] = mat('bird', (0.12, 0.12, 0.13), 0.6)
    M['flower'] = mat('flower', (0.98, 0.55, 0.10), 0.4)
    M['flower2'] = mat('flower2', (0.95, 0.80, 0.20), 0.4)
    M['flower3'] = mat('flower3', (0.85, 0.30, 0.45), 0.4)
    M['moon'] = mat('moon', (1, 1, 1), 0.5, emit=(0.85, 0.90, 1.0), emit_k=6.0)
    M['smoke'] = mat('smoke', (0.75, 0.75, 0.76), 0.9, alpha=0.4, dithered=True)
    M['dust'] = mat('dust', (0.62, 0.52, 0.36), 0.95, alpha=0.5, dithered=True)
    M['spray'] = spray_material()
    M['skin'] = mat('skin', (0.82, 0.58, 0.40), 0.55, sss=0.30, spec=0.5)
    M['skin2'] = mat('skin2', (0.70, 0.47, 0.32), 0.55, sss=0.30, spec=0.5)
    M['shirt'] = mat('shirt', (0.16, 0.40, 0.20), 0.8, sss=0.1)
    M['shirt2'] = mat('shirt2', (0.85, 0.62, 0.10), 0.8, sss=0.1)
    M['pants'] = mat('pants', (0.28, 0.24, 0.22), 0.85)
    M['pants2'] = mat('pants2', (0.20, 0.26, 0.36), 0.85)
    M['cap'] = mat('cap', (0.60, 0.10, 0.08), 0.7)
    M['hair'] = mat('hair', (0.06, 0.05, 0.04), 0.7)
    M['eye'] = mat('eye', (0.02, 0.02, 0.02), 0.15)
    M['boot'] = noisy(mat('boot', (0.24, 0.16, 0.10), 0.8), (0.16, 0.10, 0.06), 20.0)
    M['plastic_w'] = mat('plastic_w', (0.90, 0.90, 0.88), 0.45)
    M['tape'] = mat('tape', (0.92, 0.90, 0.85), 0.4)

def house_window_material():
    m = mat('housewin', (0.10, 0.16, 0.20), 0.15, emit=(1.0, 0.78, 0.40), emit_k=0.0)
    lit = value_node(m, 'Lit', 0.0)
    k = math_node(m.node_tree, 'MULTIPLY', lit.outputs[0], None, vb=6.0)
    m.node_tree.links.new(k, _bsdf_of(m).inputs['Emission Strength'])
    return m

def spray_material():
    """Droplet: terlihat saat fract(phase*2 - T) < 0.45 dikali On."""
    m = mat('spray', (0.80, 0.92, 1.0), 0.15, emit=(0.75, 0.90, 1.0), emit_k=1.4, dithered=True)
    nt = m.node_tree; b = _bsdf_of(m)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'phase'
    T = value_node(m, 'T', 0.0)
    ph = math_node(nt, 'FRACT', math_node(nt, 'SUBTRACT', math_node(nt, 'MULTIPLY', at.outputs['Fac'], None, vb=2.0), T.outputs[0]))
    th = math_node(nt, 'MULTIPLY_ADD', ph, None, vb=0.55); th.node.inputs[2].default_value = 0.0
    lt = math_node(nt, 'LESS_THAN', ph, None, vb=0.45)
    on = value_node(m, 'On', 0.0)
    vis = math_node(nt, 'MULTIPLY', lt, on.outputs[0])
    nt.links.new(vis, b.inputs['Alpha'])
    return m

def _bsdf_of(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


# ---------------- helpers kecil ----------------
def show(o, on=True, frame=None):
    stack = [o]
    while stack:
        ob = stack.pop()
        ob.hide_render = not on; ob.hide_viewport = not on
        if frame is not None:
            ob.keyframe_insert('hide_render', frame=frame); ob.keyframe_insert('hide_viewport', frame=frame)
        stack.extend(ob.children)

def hinged(parent, loc, child, child_loc):
    """pivot empty + objek anak (untuk flap, lid, pintu)."""
    piv = empty(parent.name + '_piv', loc, parent=parent)
    child.parent = piv
    child.location = Vector(child_loc)
    return piv

def ground_plane():
    g = box('Ground', (26, 40, 0.2), (0, 4, -0.10), M['grass'])
    # jalur beton dari gerbang ke garasi & sumur
    box('Path1', (1.1, 12.0, 0.04), (0.1, 2.5, 0.02), M['path'])
    box('Path2', (5.0, 1.0, 0.04), (-2.8, 7.2, 0.02), M['path'])
    box('YardDirt', (2.6, 1.8, 0.045), (RIG.x, RIG.y - 0.2, 0.022), M['soil_dry'])
    for (x, y) in ((1.8, 5.6), (-2.2, 8.6), (2.4, 10.2), (-1.2, 12.4)):
        box(f'Crack_{x}_{y}', (0.5, 0.03, 0.002), (x, y, 0.045), M['soil_dry'])
    return g

def scatter():
    rnd = random.Random(11)
    _well2, _tower2, _gar2, _house2, _tree2 = (Vector(WELL[:2]), Vector(TOWER[:2]), Vector(GAR[:2]),
                                               Vector(HOUSE[:2]), Vector(TREE[:2]))
    spots = []
    for i in range(420):
        x = rnd.uniform(-11, 11); y = rnd.uniform(-6, 14)
        if abs(x - RIG.x) < 1.6 and abs(y - RIG.y) < 1.2: continue
        if 3.4 < x < 6.0 and -0.2 < y < 6.4: continue          # kebun
        if (Vector((x, y)) - _well2).length < 1.1: continue
        if (Vector((x, y)) - _tower2).length < 1.0: continue
        if (Vector((x, y)) - _gar2).length < 2.8: continue
        if (Vector((x, y)) - _house2).length < 2.2: continue
        if (Vector((x, y)) - _tree2).length < 1.2: continue
        spots.append((x, y, 0.0))
    tufts = scatter_tufts('Tufts', spots, [M['grass_y'], M['leaf2'], M['grass']], seed=11)
    tufts.location = (0, 0, 0)
    # bunga kecil (micro-vegetation)
    bx = Boxes()
    for i in range(90):
        x = rnd.uniform(-11, 11); y = rnd.uniform(-5, 13)
        if (Vector((x, y)) - _well2).length < 1.2 or (Vector((x, y)) - _tower2).length < 1.1: continue
        if 3.4 < x < 6.0 and -0.2 < y < 6.4: continue
        bx.dot((x, y, 0.035), 0.028, mi=rnd.randint(0, 2), squash=0.7)
        bx.add((x, y, 0.015), (0.012, 0.012, 0.03), mi=1)
    bx.build('Flowers', [M['flower'], M['leaf2'], M['flower2'], M['flower3']])
    # lumut dekat pohon, sumur, batu
    for i, (x, y, r) in enumerate(((-6.3, 3.0, 0.5), (-7.3, 4.4, 0.4), (2.9, 7.0, 0.35), (3.8, 8.3, 0.3))):
        c = cyl(f'Moss_{i}', r, 0.012, (x, y, 0.006), M['moss'], verts=16)
        c.scale = (1, rnd.uniform(0.7, 1.1), 1)
    # batu


    for i in range(9):
        x = rnd.uniform(-9, 9); y = rnd.uniform(-4, 12)
        if 3.4 < x < 6.0 and -0.2 < y < 6.4: continue
        s = sphere(f'Rock_{i}', rnd.uniform(0.05, 0.12), (x, y, 0.02), M['stone'], seg=8, scale=(1, rnd.uniform(0.7, 1.2), 0.55))
    return tufts

# ---------------- garasi & rumah ----------------
def build_garage():
    g = empty('Garage', tuple(GAR), rot=(0, 0, 0))
    box('GarBody', (4.6, 3.4, 2.4), (0, 0, 1.2), M['wall'], parent=g)
    box('GarRoof', (4.9, 3.7, 0.12), (0, 0.05, 2.46), M['roof_g'], rot=(0.06, 0, 0), parent=g)
    # pintu besar menghadap -Y, terbuka
    box('GarDoorHole', (2.6, 0.1, 1.9), (0.3, -1.71, 0.95), M['brand'], parent=g)
    for i, (dx, rz) in enumerate(((-0.62, -0.9), (1.25, 0.75))):
        p = box(f'GarDoor_{i}', (1.25, 0.06, 1.85), (0, 0, 0.95), M['door'], parent=g)
        piv = hinged(g, (0.3 + dx, -1.66, 0.95), p, (0.62 * (1 if i else -1) * 0 - 0.0, 0, 0))
        p.location = (dx * 0.55, -0.02, 0)
        piv.rotation_euler = (0, 0, rz)
    # dalam garasi: meja kerja, ban tumpuk, papan alat
    box('GarBench', (1.5, 0.5, 0.08), (-1.2, 0.9, 0.85), M['wood'], parent=g)
    for lx in (-1.85, -0.55):
        box(f'GarBenchLeg_{lx}', (0.06, 0.4, 0.85), (lx, 0.9, 0.425), M['wood2'], parent=g)
    for i in range(3):
        cyl(f'GarTyre_{i}', 0.32, 0.16, (1.5, 0.8, 0.09 + 0.17 * i), M['tyre'], verts=22, parent=g)
    box('GarToolBoard', (1.2, 0.04, 0.7), (0.9, 1.55, 1.5), M['wood2'], parent=g)
    tb = Boxes()
    for i in range(7):
        tb.add((-0.5 + 0.17 * i, 0, 0.1 + 0.12 * (i % 3)), (0.025, 0.02, 0.22), rz=0.15 * (i % 3 - 1), mi=0)
    tb.build('GarTools', [M['chrome']], parent=g)
    # sepeda cadangan bersandar
    spare = empty('SpareBike', (1.9, -1.3, 0), rot=(0, 0.28, 0.5), parent=g)
    cyl('SpareWheel', 0.30, 0.03, (0, 0, 0.30), M['tyre'], verts=24, rot=(math.pi / 2, 0, 0.4), parent=spare)
    cyl('SpareWheel2', 0.30, 0.03, (0.75, 0.05, 0.30), M['tyre'], verts=24, rot=(math.pi / 2, 0, -0.2), parent=spare)
    b = Boxes()
    b.between((0, 0, 0.30), (0.75, 0.05, 0.55), 0.03, 0.03)
    b.build('SpareFrame', [M['rust']], parent=spare)
    # papan nama brand
    pl = box('GarSignPlate', (1.5, 0.05, 0.32), (0.3, -1.78, 2.1), M['sign'], parent=g)
    text('GarSign', 'BENGKEL KEBUN', (0.3, -1.82, 2.1), 0.17, M['brand'], rot=(math.pi / 2, 0, 0), parent=g)
    text('GarBrand', BRAND, (-1.9, -1.73, 1.35), 0.13, M['brand'], rot=(math.pi / 2, 0, 0), parent=g)
    return g

def build_house():
    h = empty('House', tuple(HOUSE), rot=(0, 0, 0))
    box('HouBody', (3.2, 2.8, 2.2), (0, 0, 1.1), M['wall'], parent=h)
    roof = mesh_obj('HouRoof', [(-1.8, -1.6, 2.2), (1.8, -1.6, 2.2), (1.8, 1.6, 2.2), (-1.8, 1.6, 2.2), (0, 0, 3.3)],
                    [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], M['roof'], parent=h)
    cyl('HouChimney', 0.11, 0.7, (-1.0, 0.7, 2.9), M['brick'], verts=12, parent=h)
    for i, (dx, dy) in enumerate(((-0.8, -1.42), (0.8, -1.42))):
        box(f'HouWin_{i}', (0.5, 0.06, 0.55), (dx, dy, 1.25), M['housewin'], parent=h)
        box(f'HouWinF_{i}', (0.58, 0.04, 0.63), (dx, dy - 0.02, 1.25), M['wood'], parent=h)
    box('HouDoor', (0.6, 0.06, 1.5), (0, -1.42, 0.75), M['door'], parent=h)
    # asap dapur (background life)
    smoke_m = M['smoke']
    puffs = []
    for k in range(5):
        s = sphere(f'ChimSmoke_{k}', 0.06, (-1.0, 0.7, 3.35), smoke_m, parent=h, seg=8)
        vis_none(s); puffs.append(s)
    return h, puffs

def vis_none(o):
    o.hide_render = True; o.hide_viewport = True

# ---------------- pagar, langit, awan, burung ----------------
def build_fence_sky():
    # pagar belakang + sisi
    for (x0, y0, x1, y1) in ((-9.5, 13.6, 9.5, 13.6), (-9.5, 13.6, -9.5, -6.0), (9.5, 13.6, 9.5, -6.0)):
        p1, p2 = Vector((x0, y0)), Vector((x1, y1))
        n = max(2, int((p1 - p2).length / 2.2))
        for i in range(n + 1):
            q = p1.lerp(p2, i / n)
            box(f'FenPost_{x0}_{i}', (0.09, 0.09, 1.0), (q.x, q.y, 0.5), M['fence'])
        d = p2 - p1; rz = math.atan2(-d.x, d.y); L = d.length
        for k, zz in ((0, 0.45), (1, 0.85)):
            r = box(f'FenRail_{x0}_{k}', (0.05, L, 0.09), ((p1.x + p2.x) / 2, (p1.y + p2.y) / 2, zz), M['fence'])
            r.rotation_euler = (0, 0, rz)
    # gerbang
    for dx in (-0.55, 0.55):
        box(f'GatePost_{dx}', (0.12, 0.12, 1.25), (dx, 13.6, 0.62), M['wood'])
    box('GateTop', (1.35, 0.08, 0.1), (0, 13.6, 1.28), M['wood2'])
    # bukit + rumah jauh (layered skyline)
    for i, (x, y, r, m) in enumerate(((-14, 30, 9, M['hill']), (4, 34, 12, M['hill2']), (20, 31, 8, M['hill']))):
        s = sphere(f'Hill_{i}', r, (x, y, -r + 1.2), m, seg=18, scale=(1.4, 0.5, 0.5))
    for i in range(7):
        x = -12 + i * 4 + random.uniform(-1, 1)
        box(f'FarHouse_{i}', (1.4, 1.0, 1.1), (x, 26 + random.uniform(-2, 2), 0.55), M['wall'])
        r = mesh_obj(f'FarRoof_{i}', [(-0.8, -0.6, 1.1), (0.8, -0.6, 1.1), (0.8, 0.6, 1.1), (-0.8, 0.6, 1.1), (0, 0, 1.8)],
                     [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], M['roof_g'])
        r.location = (x, 26, 0); r.rotation_euler = (0, 0, random.uniform(0, 3))
    # awan (drift di shots)
    clouds = []
    for i, (x, y, z, s) in enumerate(((-8, 18, 10.5, 1.6), (5, 21, 12.5, 2.2), (12, 16, 9.5, 1.3), (-2, 24, 14, 2.8))):
        c = empty(f'Cloud_{i}', (x, y, z))
        for k in range(4):
            sphere(f'Cloud_{i}_{k}', s * random.uniform(0.5, 0.9),
                   (random.uniform(-1, 1) * s, random.uniform(-0.4, 0.4) * s, random.uniform(-0.2, 0.2) * s),
                   M['cloud'], parent=c, seg=10, scale=(1, 1, 0.5))
        clouds.append(c)
    # burung
    birds = []
    for i in range(3):
        b = empty(f'Bird_{i}', (-14, 14 + 3 * i, 7.5 + i))
        box(f'BirdBody_{i}', (0.14, 0.05, 0.04), (0, 0, 0), M['bird'], parent=b)
        for sgn in (-1, 1):
            w = box(f'BirdWing_{i}_{sgn}', (0.05, 0.30, 0.015), (0, sgn * 0.16, 0), M['bird'], parent=b)
            w.rotation_euler = (sgn * 0.5, 0, 0)
        birds.append(b)
    return clouds, birds

def build_butterfly():
    bf = empty('Butterfly', (4.6, 2.0, 0.9))
    for sgn in (-1, 1):
        w = box(f'BFlyWing_{sgn}', (0.10, 0.07, 0.008), (0, sgn * 0.05, 0), M['flower3'], parent=bf)
        w.rotation_euler = (sgn * 0.7, 0, 0)
    box('BFlyBody', (0.09, 0.015, 0.015), (0, 0, 0), M['brand'], parent=bf)
    return bf

# ---------------- pohon & bangku ----------------
def build_tree():
    t = empty('Tree', tuple(TREE))
    limb('Trunk', 0.17, 2.7, M['trunk'], parent=t).location = (0, 0, 2.7)
    limb('Trunk2', 0.10, 1.2, M['trunk'], parent=t).location = (0.25, 0.1, 3.6)
    t.rotation_euler = (0.03, 0.02, 0.4)
    clusters = []
    for i, (x, y, z, r) in enumerate(((-0.2, 0.3, 3.3, 0.95), (0.5, -0.2, 3.9, 0.8), (-0.9, -0.4, 2.9, 0.7),
                                      (0.1, 0.6, 4.3, 0.75), (-0.5, -0.6, 3.6, 0.85))):
        c = empty(f'LeafCl_{i}', (x, y, z), parent=t)
        for k in range(3):
            sphere(f'LeafCl_{i}_{k}', r * random.uniform(0.55, 0.8),
                   (random.uniform(-0.3, 0.3) * r, random.uniform(-0.3, 0.3) * r, random.uniform(-0.2, 0.2) * r),
                   [M['leaf'], M['leaf2']][k % 2], parent=c, seg=12, scale=(1, 1, 0.65))
        clusters.append(c)
    # akar + lumut
    for i in range(5):
        a = math.tau * i / 5
        limb(f'Root_{i}', 0.05, 0.5, M['trunk'], parent=t).location = (0.5 * math.cos(a), 0.5 * math.sin(a), 0.12)
    # buah kecil
    bx = Boxes()
    for i in range(14):
        bx.dot((random.uniform(-0.9, 0.9), random.uniform(-0.7, 0.7), random.uniform(2.7, 4.2)), 0.045, mi=0)
    bx.build('TreeFruit', [M['flower']], parent=t)
    return t, clusters

def build_bench():
    b = empty('Bench', (BENCH.x, BENCH.y, 0), rot=(0, 0, 1.1))
    box('BenchSeat', (1.3, 0.42, 0.06), (0, 0, 0.42), M['wood2'], parent=b)
    box('BenchBack', (1.3, 0.06, 0.4), (0, -0.20, 0.68), M['wood2'], rot=(-0.15, 0, 0), parent=b)
    for dx in (-0.55, 0.55):
        box(f'BenchLeg_{dx}', (0.07, 0.4, 0.42), (dx, 0, 0.21), M['wood'], parent=b)
    return b

# ---------------- kebun: bedengan sehat/layu ----------------
def build_beds():
    out = []
    rnd = random.Random(5)
    for i, (bx_, by_) in enumerate(BEDS):
        root = empty(f'Bed_{i}', (bx_, by_, 0))
        box(f'BedMound_{i}', (2.1, 0.62, 0.20), (0, 0, 0.10), M['bed'], parent=root)
        healthy = Boxes(); wilt = Boxes()
        for r in range(3):
            for k in range(9):
                x = -0.9 + k * 0.22 + rnd.uniform(-0.02, 0.02)
                y = -0.18 + r * 0.18
                h = rnd.uniform(0.14, 0.24)
                # sehat: daun tegak lebar
                healthy.add((x, y, 0.20 + h / 2), (rnd.uniform(0.03, 0.05), rnd.uniform(0.02, 0.04), h),
                            rx=rnd.uniform(-0.15, 0.15), ry=rnd.uniform(-0.15, 0.15), rz=rnd.uniform(0, 3),
                            mi=rnd.randint(0, 1))
                # layu: merunduk lemas (tidak rebah total), kusam, daun ramping
                wilt.add((x, y, 0.20 + h * 0.34), (rnd.uniform(0.02, 0.032), rnd.uniform(0.015, 0.025), h * 0.8),
                         rx=rnd.uniform(0.55, 0.95) * (1 if rnd.random() < 0.5 else -1),
                         ry=rnd.uniform(-0.2, 0.2), rz=rnd.uniform(0, 3),
                         mi=2 + rnd.randint(0, 1))
        hs = healthy.build(f'BedSehat_{i}', [M['leaf'], M['leaf2'], M['wilt'], M['wilt2']], parent=root)
        wl = wilt.build(f'BedLayu_{i}', [M['leaf'], M['leaf2'], M['wilt'], M['wilt2']], parent=root)
        hs.hide_render = False; hs.hide_viewport = False
        wl.hide_render = True; wl.hide_viewport = True
        out.append((root, hs, wl))
    return out

# ---------------- sumur ----------------
def build_well():
    w = empty('Well', tuple(WELL))
    ring = cyl('WellWall', 0.62, 0.62, (0, 0, 0.31), M['stone'], verts=26, parent=w)
    inner = cyl('WellHole', 0.48, 0.60, (0, 0, 0.30), M['brand'], verts=24, parent=w)
    wat = cyl('WellWater', 0.47, 0.10, (0, 0, 0.16), M['wellwater'], verts=24, parent=w)
    # bibir + mortar
    cyl('WellLip', 0.68, 0.07, (0, 0, 0.655), M['concrete'], verts=26, parent=w)
    # rangka kayu + atap
    for sgn in (-1, 1):
        limb(f'WellPost_{sgn}', 0.05, 1.9, M['wood'], parent=w).location = (sgn * 0.62, 0, 1.9)
    box('WellCross', (1.5, 0.07, 0.09), (0, 0, 1.86), M['wood2'], parent=w)
    axel = cyl('WellAxel', 0.035, 1.5, (0, 0, 1.72), M['wood'], verts=10, rot=(0, math.pi / 2, 0), parent=w)
    roof = mesh_obj('WellRoof', [(-0.8, -0.62, 1.95), (0.8, -0.62, 1.95), (0.8, 0.62, 1.95), (-0.8, 0.62, 1.95), (0, 0, 2.55)],
                    [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], M['roof_g'], parent=w)
    # tali + ember
    rope = curve('WellRope', [(0, 0, 1.72), (0.03, 0.02, 1.2), (0.02, 0.0, 0.75)], 0.008, M['tape'], parent=w)
    bucket = empty('WellBucket', (0.02, 0, 0.62), parent=w)
    cyl('BucketBody', 0.13, 0.2, (0, 0, -0.1), M['galv'], verts=16, parent=bucket)
    cyl('BucketIn', 0.11, 0.18, (0, 0, -0.1), M['water'], verts=14, parent=bucket)
    # ember di tanah + gayung
    b2 = empty('BucketGround', (WELL.x - 0.95, WELL.y - 0.7, 0), rot=(0, 0, 0.6))
    cyl('BucketG2', 0.14, 0.22, (0, 0, 0.11), M['galv'], verts=16, parent=b2)
    cyl('BucketG2In', 0.12, 0.19, (0, 0, 0.11), M['water'], verts=14, parent=b2)
    return w, bucket

# ---------------- menara tandon ----------------
def build_tower():
    t = empty('Tower', tuple(TOWER))
    for sx in (-1, 1):
        for sy in (-1, 1):
            limb(f'TowLeg_{sx}_{sy}', 0.055, TOWER_H, M['wood2'], parent=t).location = (sx * 0.38, sy * 0.38, TOWER_H)
    for zz in (0.9, 1.9):
        for sy in (-1, 1):
            b = Boxes()
            b.between((-0.38, sy * 0.38, zz), (0.38, sy * 0.38, zz), 0.04, 0.04)
            b.build(f'TowBrace_{zz}_{sy}', [M['wood']], parent=t)
    box('TowPlatform', (1.0, 1.0, 0.07), (0, 0, TOWER_H + 0.035), M['wood'], parent=t)
    # tandon + air
    tank = empty('Tandon', (0, 0, TOWER_H + 0.07), parent=t)
    cyl('TankBody', 0.44, 0.85, (0, 0, 0.425), M['blue'], verts=26, parent=tank)
    cyl('TankLid', 0.45, 0.05, (0, 0, 0.875), M['plastic_w'], verts=26, parent=tank)
    wtr = cyl('TankWater', 0.41, 0.82, (0, 0, 0.0), M['water'], verts=24, parent=tank, base=True)
    wtr.scale = (1, 1, 0.02)
    # keran + selang kecil ke bedengan
    cyl('TankTap', 0.025, 0.14, (0, -0.46, 0.12), M['chrome'], verts=10, rot=(math.pi / 2, 0, 0), parent=tank)
    text('TankLabel', '200 L', (0, -0.452, 0.45), 0.13, M['white'], rot=(math.pi / 2, 0, 0), parent=tank)
    text('TankBrand', BRAND, (0.452, 0, -0.05), 0.10, M['white'], rot=(math.pi / 2, 0, math.pi / 2), parent=tank)
    # tangga
    for dx in (-0.22, 0.22):
        limb(f'LadRail_{dx}', 0.025, TOWER_H + 0.3, M['wood'], parent=t).location = (dx, -0.62, TOWER_H + 0.3)
    for k in range(8):
        b = Boxes()
        b.between((-0.22, -0.62, 0.3 + k * 0.36), (0.22, -0.62, 0.3 + k * 0.36), 0.4, 0.03)
        b.build(f'LadStep_{k}', [M['wood']], parent=t)
    # penanda meter (1 m, 2 m, 3 m)
    for k, zz in ((1, 1.0), (2, 2.0), (3, 3.0)):
        box(f'TowMark_{k}', (0.30, 0.02, 0.03), (-0.45, -0.40, zz), M['yellow'], parent=t)
        text(f'TowMtxt_{k}', f'{k} m', (-0.68, -0.40, zz), 0.09, M['yellow'], rot=(math.pi / 2, 0, 0.35), parent=t)
    # selang kecil dari keran turun ke 4 bedengan
    feeds = []
    for i, (bx_, by_) in enumerate(BEDS):
        pts = sag((TOWER.x + 0.1, TOWER.y - 0.5, TOWER_H + 0.1), (TOWER.x + 0.2, TOWER.y - 1.2, 0.35), 8, 0.15)
        pts += sag((TOWER.x + 0.2, TOWER.y - 1.2, 0.35), (bx_, by_ + 0.4, 0.10), 14, 0.05)
        cu = curve(f'FeedHose_{i}', pts, 0.014, M['hose_s'])
        fe = empty(f'FeedEnd_{i}', (bx_, by_ + 0.4, 0.12))
        d = cyl(f'FeedDrip_{i}', 0.02, 0.06, (0, 0, 0), M['chrome'], verts=8)
        d.parent = fe
        feeds.append((cu, fe))
    return t, tank, wtr, feeds

# ---------------- sepeda + dudukan + pompa ----------------
def build_wheel(name, r, parent, loc):
    we = empty(name, loc, parent=parent)
    rim = curve(name + '_rim', ring_pts(0, 0, 0, r - 0.035, 26, 'XZ', ry=1.0), 0.012, M['chrome'])
    tyre = curve(name + '_tyre', ring_pts(0, 0, 0, r, 26, 'XZ', ry=1.0), 0.028, M['tyre'])
    rim.parent = we; tyre.parent = we
    hub = cyl(name + '_hub', 0.03, 0.09, (0, 0, 0), M['steel'], verts=10, rot=(0, math.pi / 2, 0))
    hub.parent = we
    bx = Boxes()
    for k in range(8):
        a = math.tau * k / 8
        bx.between((0, 0, 0), ((r - 0.04) * math.cos(a), 0, (r - 0.04) * math.sin(a)), 0.008, 0.008)
    bx.build(name + '_spokes', [M['chrome']], parent=we)
    return we

def build_bike():
    bike = empty('Sepeda', tuple(RIG), rot=(0, 0, RIG_RZ))
    wr = build_wheel('WheelR', 0.34, bike, (-0.55, 0, 0.34))
    wf = build_wheel('WheelF', 0.34, bike, (0.55, 0, 0.34))
    fr = Boxes()
    P = [(-0.55, 0.05, 0.34), (0.0, 0.05, 0.30), (-0.14, 0.02, 0.82), (0.44, 0.02, 0.88), (0.50, 0, 0.97)]
    seg = [((-0.55, 0.04, 0.34), (0.0, 0.04, 0.30)), ((0.0, 0.04, 0.30), (-0.14, 0.02, 0.82)),
           ((-0.14, 0.02, 0.82), (0.44, 0.02, 0.88)), ((0.44, 0.02, 0.88), (0.55, 0.03, 0.34)),
           ((-0.14, 0.02, 0.82), (-0.55, 0.04, 0.34)), ((0.0, 0.04, 0.30), (0.55, 0.03, 0.34))]
    for (a, b) in seg:
        fr.between(a, b, 0.028, 0.028)
        fr.between((a[0], -a[1], a[2]), (b[0], -b[1], b[2]), 0.028, 0.028)
    fr.build('BikeFrame', [M['frame']], parent=bike)
    # setang + sadel + rantai guard
    hb = Boxes()
    hb.between((0.50, -0.17, 0.97), (0.50, 0.17, 0.97), 0.026, 0.026)
    hb.build('BikeBar', [M['steel']], parent=bike)
    for sgn in (-1, 1):
        cyl(f'Grip_{sgn}', 0.018, 0.07, (0.50, sgn * 0.135, 0.97), M['tyre'], verts=10, rot=(0, math.pi / 2, 0), parent=bike)
    sphere('BikeBell', 0.028, (0.44, 0.10, 1.00), M['chrome'], parent=bike, seg=10)
    cyl('SeatPost', 0.02, 0.10, (-0.14, 0.01, 0.86), M['steel'], verts=8, parent=bike)
    box('BikeSaddle', (0.22, 0.11, 0.05), (-0.16, 0.01, 0.90), M['saddle'], parent=bike)
    box('ChainGuard', (0.44, 0.015, 0.10), (-0.28, 0.065, 0.325), M['frame'], parent=bike)
    box('Rack', (0.34, 0.17, 0.02), (-0.56, 0, 0.74), M['steel'], parent=bike)
    for (dx, dy) in ((-0.70, 0.06), (-0.42, 0.06)):
        b = Boxes(); b.between((-0.56 + dx * 0 + 0.0, 0, 0.74), (-0.55 + (dx + 0.56) * 0.3, 0, 0.34), 0.015, 0.015)
        b.build('RackStrut', [M['steel']], parent=bike)
    # crank + pedal
    crank = empty('Crank', (0.0, 0.0, 0.30), parent=bike)
    for sgn in (-1, 1):
        arm = box(f'CrankArm_{sgn}', (0.025, 0.03, 0.13), (sgn * 0.065, sgn * 0.075, 0), M['steel'], parent=crank)
        arm.location = (0, sgn * 0.075, sgn * 0.065)
        cyl(f'Pedal_{sgn}', 0.02, 0.09, (0, sgn * 0.13, sgn * 0.13), M['tyre'], verts=8, rot=(0, math.pi / 2, 0), parent=crank)
    # pelindung rantai (dipasang di cta)
    guard = empty('ChainCover', (-0.28, 0.065, 0.325), parent=bike)
    gc = box('ChainCoverP', (0.5, 0.02, 0.14), (0, 0.03, 0), M['yellow'], parent=guard)
    vis_none(guard)
    return bike, wr, wf, crank, guard

def build_stand():
    st = empty('Dudukan', tuple(wpt((0, 0, 0))), rot=(0, 0, RIG_RZ))
    bx = Boxes()
    for wx in (-0.55, 0.55):
        for sgn in (-1, 1):
            bx.between((wx, sgn * 0.28, 0.02), (wx, sgn * 0.08, 0.34), 0.035, 0.035)
        bx.between((wx, -0.28, 0.06), (wx, 0.28, 0.06), 0.05, 0.05)
        bx.add((wx, 0, 0.375), (0.06, 0.20, 0.05), mi=1)          # cradle kuning
    bx.add((0, 0, 0.02), (1.3, 0.62, 0.04), mi=2)                 # base plate
    b = bx.build('DudukanMesh', [M['iron'], M['yellow'], M['rust']], parent=st)
    text('StandBrand', BRAND, (0, -0.32, 0.06), 0.07, M['white'], rot=(math.pi / 2, 0, 0), parent=st)
    # klem pengunci roda belakang (cta)
    clamp = box('AxleClamp', (0.10, 0.14, 0.10), (-0.55, 0, 0.34), M['yellow'], parent=st)
    vis_none(clamp)
    return st, clamp

def build_pump():
    p = empty('Pompa', tuple(wpt((-1.05, 0, 0.30))), rot=(0, 0, RIG_RZ))
    box('PumpBase', (0.26, 0.22, 0.03), (0, 0, -0.15), M['iron'], parent=p)
    cyl('PumpBody', 0.055, 0.36, (0, 0, 0.10), M['pump'], verts=16, parent=p)
    cyl('PumpCap', 0.07, 0.05, (0, 0, 0.30), M['galv'], verts=16, parent=p)
    cyl('PumpSpout', 0.028, 0.12, (0.08, 0, 0.335), M['galv'], verts=10, rot=(0, math.pi / 2, 0), parent=p)
    cyl('PumpInlet', 0.028, 0.10, (0, 0.0, -0.20), M['galv'], verts=10, parent=p)
    # tuas pompa (naik-turun saat dikayuh)
    lever = empty('PumpLever', (0, 0.10, 0.31), parent=p)
    limb('LeverArm', 0.014, 0.26, M['steel'], parent=lever).location = (0, 0, -0.13)
    sphere('LeverGrip', 0.025, (0, 0, -0.27), M['tyre'], parent=lever, seg=8)
    # pulley + sabuk
    pul = cyl('Pulley', 0.11, 0.035, (0, -0.09, 0.10), M['steel'], verts=20, rot=(0, math.pi / 2, 0), parent=p)
    return p, lever

def build_belt_and_hoses():
    # sabuk: roda belakang (r 0.34 di x=-0.55) -> pulley (r 0.11 di x lokal -1.05+0=-1.05? posisi dunia)
    p_top = wpt((-1.05, -0.09, 0.30 + 0.11))
    p_bot = wpt((-1.05, -0.09, 0.30 - 0.11))
    w_top = wpt((-0.55 + 0.02, -0.05, 0.34 + 0.335))
    w_bot = wpt((-0.55 + 0.02, -0.05, 0.34 - 0.335))
    belt = Boxes()
    belt.between(w_top, p_top, 0.022, 0.035, mi=0)
    belt.between(w_bot, p_bot, 0.022, 0.035, mi=0)
    b = belt.build('Belt', [M['belt']])
    # ikut sepeda saat diangkat ke dudukan (parent + inverse agar posisi dunia tetap)
    bike = D.objects.get('Sepeda')
    if bike:
        b.parent = bike
        b.matrix_parent_inverse = (Matrix.Translation(RIG) @ Matrix.Rotation(RIG_RZ, 4, 'Z')).inverted()
    # selang hisap: inlet pompa -> tanah -> sumur (ke bawah air)
    pin = wpt((-1.05, 0, 0.02))
    pts = sag(pin, (1.2, 5.6, 0.05), 16, 0.02)
    pts += sag((1.2, 5.6, 0.05), (WELL.x + 0.15, WELL.y - 0.15, 0.40), 14, 0.04)
    hose_in = curve('HoseIn', pts, 0.030, M['hose'])
    # sambungan bocor (klem bubble location)
    joint = Vector((1.2, 5.6, 0.05))
    # selang keluar: spout pompa -> naik ke tandon
    ps = wpt((-0.97, 0, 0.64))
    top = (TOWER.x + 0.02, TOWER.y, TOWER_H + 1.05)
    pts2 = sag(ps, (0.4, 6.4, 1.5), 10, 0.06)
    pts2 += sag((0.4, 6.4, 1.5), top, 12, 0.10)
    hose_out = curve('HoseOut', pts2, 0.026, M['hose'])
    return b, hose_in, hose_out, joint

def build_standpipe():
    """pipa bening + air: visual SUCTION LIFT (air naik-turun)."""
    sp = empty('PipaBening', tuple(wpt((-0.72, 0.30, 0))), rot=(0, 0, RIG_RZ))
    box('PipaPost', (0.05, 0.05, 0.9), (0, 0, 0.45), M['wood'], parent=sp)
    tube = cyl('PipaTube', 0.05, 0.85, (0, 0.10, 0.48), M['glass'], verts=18, parent=sp, base=True)
    wtr = cyl('PipaWater', 0.038, 0.83, (0, 0.10, 0.07), M['water'], verts=14, parent=sp, base=True)
    wtr.scale = (1, 1, 0.06)
    cyl('PipaCap', 0.06, 0.03, (0, 0.10, 0.90), M['galv'], verts=14, parent=sp)
    return sp, wtr

# ---------------- karakter ----------------
def karakter(nama, loc, rz, shirt, pants, skin, cap=True, shirt_m=None):
    root = empty(nama, loc, rot=(0, 0, rz))
    m_sh = shirt_m or mat(nama + '_shirt', shirt, 0.8, sss=0.1)
    m_pa = mat(nama + '_pants', pants, 0.85)
    m_sk = mat(nama + '_skin', skin, 0.55, sss=0.30, spec=0.5)
    add_rim(m_sh, (1.0, 0.95, 0.8), 0.18)
    hips = empty(nama + '_Hips', (0, 0, 0.74), parent=root)
    box(nama + '_Pelvis', (0.30, 0.20, 0.16), (0, 0, -0.05), m_pa, parent=hips)
    box(nama + '_Torso', (0.33, 0.21, 0.40), (0, 0, 0.22), m_sh, parent=hips)
    head = empty(nama + '_Head', (0, 0, 0.50), parent=hips)
    hd = sphere(nama + '_Skull', 0.115, (0, 0.015, 0.10), m_sk, parent=head, seg=16, scale=(1, 1.05, 1))
    sphere(nama + '_Nose', 0.02, (0, 0.11, 0.08), m_sk, parent=head, seg=6)
    for sgn in (-1, 1):
        sphere(f'{nama}_Eye_{sgn}', 0.016, (sgn * 0.045, 0.10, 0.12), M['eye'], parent=head, seg=6)
    if cap:
        cyl(nama + '_Cap', 0.115, 0.05, (0, 0.0, 0.17), M['cap'], verts=14, parent=head)
        box(nama + '_CapBrim', (0.16, 0.10, 0.015), (0, 0.10, 0.155), M['cap'], parent=head)
    else:
        sphere(nama + '_Hair', 0.118, (0, -0.005, 0.125), M['hair'], parent=head, seg=12, scale=(1, 1, 0.6))
    parts = {}
    for sgn, tag in ((-1, 'L'), (1, 'R')):
        sh = empty(f'{nama}_Sh{tag}', (sgn * 0.20, 0, 0.38), parent=hips)
        limb(f'{nama}_UpArm{tag}', 0.034, 0.27, m_sh, parent=sh)
        el = empty(f'{nama}_El{tag}', (0, 0, -0.27), parent=sh)
        limb(f'{nama}_ForeArm{tag}', 0.030, 0.24, m_sk, parent=el)
        hand = sphere(f'{nama}_Hand{tag}', 0.045, (0, 0, -0.26), m_sk, parent=el, seg=8)
        hip = empty(f'{nama}_Hip{tag}', (sgn * 0.09, 0, -0.12), parent=hips)
        limb(f'{nama}_Thigh{tag}', 0.048, 0.32, m_pa, parent=hip)
        knee = empty(f'{nama}_Knee{tag}', (0, 0, -0.32), parent=hip)
        limb(f'{nama}_Shin{tag}', 0.042, 0.30, m_pa, parent=knee)
        foot = box(f'{nama}_Foot{tag}', (0.09, 0.17, 0.06), (0, 0.045, -0.32), M['boot'], parent=knee)
        parts.update({f'sh{tag}': sh, f'el{tag}': el, f'hip{tag}': hip, f'knee{tag}': knee})
    parts.update({'root': root, 'hips': hips, 'head': head})
    # pose diam default: lengan sedikit ke depan
    for tag in ('L', 'R'):
        parts[f'sh{tag}'].rotation_euler = (-0.5, 0, 0)
        parts[f'el{tag}'].rotation_euler = (-0.35, 0, 0)
    return parts

def build_props_hand():
    # cangkul (hoe) untuk Pak Dani
    hoe = empty('Cangkul', (0, 0, -0.26))
    limb('HoeStick', 0.016, 1.05, M['wood'], parent=hoe)
    blade = box('HoeBlade', (0.16, 0.025, 0.10), (0, 0.02, -1.05), M['steel'], rot=(0.5, 0, 0), parent=hoe)
    vis_none(hoe)
    # gayung (watering can) untuk Budi
    can = empty('Gayung', (0, 0, -0.26))
    cyl('CanBody', 0.085, 0.15, (0, 0, -0.07), M['plastic_w'], verts=14, parent=can)
    curve('CanSpout', [(0.06, 0, -0.10), (0.16, 0.03, 0.02)], 0.012, M['plastic_w'], parent=can)
    curve('CanHandle', sag((-0.08, 0, 0.0), (0.08, 0, 0.0), 8, 0.10), 0.010, M['plastic_w'], parent=can)
    vis_none(can)
    # kunci pas untuk Dani (f3)
    wr = empty('KunciPas', (0, 0, -0.26))
    box('WrenchBar', (0.03, 0.015, 0.22), (0, 0, -0.11), M['chrome'], parent=wr)
    box('WrenchHead', (0.07, 0.015, 0.05), (0.02, 0, -0.22), M['chrome'], parent=wr)
    vis_none(wr)
    return hoe, can, wr

# ---------------- overlay: zoom bubble klep & klem ----------------
def build_zoom_klep():
    """Zoom bubble di sumur: pipa + kolom air + klep membuka/menutup."""
    g = empty('ZoomKlep', (WELL.x - 0.35, WELL.y - 1.35, 1.35), rot=(0.15, 0, 0.12))
    m_back = mat('zkback', (0.05, 0.06, 0.07), 0.6, alpha=0.45, blended=True)
    back = cyl('ZKBack', 0.78, 0.02, (0, 0.06, 0), m_back, verts=30, rot=(math.pi / 2, 0, 0), parent=g)
    ring = curve('ZKRing', ring_pts(0, 0, 0, 0.78, 40, 'XY'), 0.030, M['yellow'], parent=g)
    glass = cyl('ZKGlass', 0.76, 0.01, (0, 0.03, 0), M['glass'], verts=30, rot=(math.pi / 2, 0, 0), parent=g)
    # pipa vertikal besar
    cyl('ZKPipe', 0.16, 1.05, (0, -0.05, -0.05), M['hose'], verts=20, parent=g)
    cyl('ZKPipeIn', 0.13, 1.03, (0, -0.05, -0.05), M['brand'], verts=18, parent=g)
    col = cyl('ZKCol', 0.105, 0.95, (0, -0.05, -0.50), M['water'], verts=16, parent=g, base=True)
    col.scale = (1, 1, 0.5)
    # klep: engsel di bawah kolom
    piv = empty('ZKFlapPiv', (0, -0.05, -0.56), parent=g)
    flap = box('ZKFlap', (0.15, 0.03, 0.16), (0, 0, 0.08), M['yellow'], parent=piv)
    # panah hisap
    ar = Boxes()
    for k in range(3):
        zz = -0.30 + k * 0.28
        ar.add((-0.32, -0.05, zz), (0.10, 0.02, 0.03), mi=0)
        ar.add((-0.38, -0.05, zz + 0.05), (0.03, 0.02, 0.05), mi=0)
        ar.dot((0.32, -0.05, -zz), 0.05, mi=1, squash=0.8)
    ar.build('ZKArrows', [M['flow'], M['flow_g']], parent=g)
    vis_none(g)
    S = {'root': g, 'flap': piv, 'col': col, 'arrows': None}
    return S

def build_zoom_klem(joint):
    """Zoom bubble di sambungan selang: bocor (p3) -> klem dipasang (f3)."""
    g = empty('ZoomKlem', (joint.x - 0.1, joint.y - 0.9, 0.75), rot=(0.30, 0, 0))
    m_back2 = mat('zmback', (0.05, 0.06, 0.07), 0.6, alpha=0.45, blended=True)
    cyl('ZMBack', 0.72, 0.02, (0, 0.05, 0), m_back2, verts=30, rot=(math.pi / 2, 0, 0), parent=g)
    curve('ZMRing', ring_pts(0, 0, 0, 0.72, 36, 'XY'), 0.028, M['yellow'], parent=g)
    cyl('ZMGlass', 0.70, 0.01, (0, 0.025, 0), M['glass'], verts=30, rot=(math.pi / 2, 0, 0), parent=g)
    # dua pipa dengan celah
    cyl('ZMPipeL', 0.11, 0.52, (-0.30, 0, 0), M['hose'], verts=16, rot=(0, math.pi / 2, 0), parent=g)
    cyl('ZMPipeR', 0.11, 0.52, (0.30, 0, 0), M['hose'], verts=16, rot=(0, math.pi / 2, 0), parent=g)
    # tetes bocor
    drops = []
    for k in range(4):
        s = sphere(f'ZMDrop_{k}', 0.035, (-0.02 + 0.015 * k, 0, -0.12), M['bubble'], parent=g, seg=8)
        drops.append(s)
    # klem: cincin + baut
    klem = empty('ZMKlem', (0.55, 0, 0), parent=g)
    cyl('ZMKlemRing', 0.135, 0.09, (0, 0, 0), M['galv'], verts=18, rot=(0, math.pi / 2, 0), parent=klem)
    box('ZMKlemBolt', (0.03, 0.05, 0.05), (0, -0.13, 0.10), M['steel'], parent=klem)
    vis_none(klem)
    vis_none(g)
    return {'root': g, 'klem': klem, 'drops': drops}

# ---------------- partikel ----------------
def build_droplets(name, loc, n, spread, fall, parent=None, rz=0.0):
    """Droplet air (Box dots + attr phase) + material spray (T, On)."""
    bx = Boxes()
    rnd = random.Random(hash(name) & 0xffff)
    for i in range(n):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(0, spread)
        ph = rnd.random()
        bx.dot((rr * math.cos(a), rr * math.sin(a), rnd.uniform(-0.05, 0.05) + rnd.uniform(0, fall) * 0.2),
               rnd.uniform(0.02, 0.045), mi=0, attrs={'phase': ph}, squash=0.85)
    m = M['spray'].copy(); m.name = 'spray_' + name
    o = bx.build(name, [m], parent=parent)
    if o:
        o.location = Vector(loc); o.rotation_euler = (0, 0, rz)
        o.hide_render = True; o.hide_viewport = True
    Tn = next(n for n in D.materials[m.name].node_tree.nodes if n.name == 'T')
    Onn = next(n for n in D.materials[m.name].node_tree.nodes if n.name == 'On')
    return o, Tn.outputs[0], Onn.outputs[0]

def build_dust(name, loc, n=3, parent=None):
    puffs = []
    for k in range(n):
        s = sphere(f'{name}_{k}', 0.07, (loc[0] + random.uniform(-0.1, 0.1), loc[1] + random.uniform(-0.1, 0.1), loc[2]),
                   M['dust'], parent=parent, seg=8)
        vis_none(s)
        puffs.append(s)
    return puffs

def build_bubbles(joint):
    """Gelembung udara di dalam selang hisap dekat sambungan bocor (p3)."""
    g = empty('LeakBubbles', (joint.x, joint.y, 0.10))
    out = []
    for k in range(5):
        s = sphere(f'LB_{k}', 0.025, (random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), 0.03), M['bubble'], parent=g, seg=8)
        out.append(s)
    return g, out

# ---------------- flow arrows & label istilah ----------------
def build_flows(hose_in, hose_out):
    f_in = curve('FlowIn', [tuple(p.co[:3]) for p in hose_in.data.splines[0].points], 0.016, M['flow'])
    f_out = curve('FlowOut', [tuple(p.co[:3]) for p in hose_out.data.splines[0].points], 0.014, M['flow'])
    for c in (f_in, f_out):
        c.hide_render = True; c.hide_viewport = True
    return f_in, f_out

def build_labels():
    """Label istilah 3D yang pop di t1/t2/t3/t4."""
    L = {}
    items = [('BICYCLE-POWERED', 'PUMP', RIG + Vector((0, -1.15, 1.55)), 0.0),
             ('CHECK', 'VALVE', (WELL.x - 0.4, WELL.y - 1.4, 2.45), 0.0),
             ('SUCTION', 'LIFT', wpt((-0.9, -0.6, 1.5)), 0.0),
             ('GRAVITY', 'FEED', (TOWER.x, TOWER.y - 1.1, 4.55), 0.0)]
    for i, (a, b, loc, rz) in enumerate(items):
        g = empty(f'Label{i}', loc, rot=(0.12, 0, rz))
        text(f'Label{i}a', a, (0, 0, 0.10), 0.20, M['label'], rot=(math.pi / 2, 0, 0), parent=g)
        text(f'Label{i}b', b, (0, 0, -0.16), 0.24, M['label'], rot=(math.pi / 2, 0, 0), parent=g)
        vis_none(g)
        L[i] = g
    return L

# ---------------- build_all ----------------
def build_all():
    build_materials()
    S = {}
    S['ground'] = ground_plane()
    S['tufts'] = scatter()
    S['garage'] = build_garage()
    S['house'], S['smoke'] = build_house()
    S['clouds'], S['birds'] = build_fence_sky()
    S['bfly'] = build_butterfly()
    S['tree'], S['leaf_clusters'] = build_tree()
    S['bench'] = build_bench()
    S['beds'] = build_beds()
    S['well'], S['bucket'] = build_well()
    S['tower'], S['tank'], S['tankwater'], S['feeds'] = build_tower()
    S['bike'], S['wheelR'], S['wheelF'], S['crank'], S['chaincover'] = build_bike()
    S['stand'], S['axleclamp'] = build_stand()
    S['pump'], S['lever'] = build_pump()
    S['belt'], S['hose_in'], S['hose_out'], joint = build_belt_and_hoses()
    S['standpipe'], S['pipewater'] = build_standpipe()
    dani = karakter('Dani', tuple(RIG + Vector((-1.55, -0.75, 0))), 0.62, (0.16, 0.40, 0.20), (0.28, 0.24, 0.22), (0.82, 0.58, 0.40), cap=True)
    budi = karakter('Budi', tuple(RIG + Vector((1.35, -0.55, 0))), -0.85, (0.85, 0.62, 0.10), (0.20, 0.26, 0.36), (0.70, 0.47, 0.32), cap=False)
    S['dani'], S['budi'] = dani, budi
    S['hoe'], S['can'], S['wrench'] = build_props_hand()
    S['hoe'].parent = dani['handL' if 'handL' in dani else 'shL'] if False else dani['elL']
    S['hoe'].location = (0, 0, -0.26)
    S['can'].parent = budi['elL']; S['can'].location = (0, 0, -0.26)
    S['wrench'].parent = dani['elR']; S['wrench'].location = (0, 0, -0.26)
    S['zk'] = build_zoom_klep()
    S['zm'] = build_zoom_klem(joint)
    S['joint'] = joint
    S['drop_tank'], S['drop_tank_T'], S['drop_tank_On'] = build_droplets(
        'DropTank', (TOWER.x + 0.02, TOWER.y, TOWER_H + 1.02), 34, 0.10, 0.5)
    S['drop_pipe'], S['drop_pipe_T'], S['drop_pipe_On'] = build_droplets(
        'DropPipe', tuple(wpt((-0.72, 0.30, 0.92))), 22, 0.06, 0.35, rz=RIG_RZ)
    S['dust_lift'] = build_dust('DustLift', tuple(RIG + Vector((0, -0.3, 0.1))), 3)
    S['dust_clamp'] = build_dust('DustClamp', tuple(RIG + Vector((-0.5, 0, 0.4))), 2)
    S['leak_root'], S['leak_bubbles'] = build_bubbles(joint)
    S['flow_in'], S['flow_out'] = build_flows(S['hose_in'], S['hose_out'])
    S['labels'] = build_labels()
    # dunia: langit + matahari + bulan
    sc = bpy.context.scene
    w = D.worlds.new('World'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.36, 0.62, 0.98, 1); bg.inputs['Strength'].default_value = 0.75
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
    sun = bpy.context.object; sun.name = 'Sun'
    sun.rotation_euler = (R(48), R(12), R(-38))
    sun.data.energy = 4.2; sun.data.color = (1.0, 0.93, 0.80); sun.data.angle = R(3)
    moon = sphere('Moon', 1.6, (-26, 55, 30), M['moon'], seg=20)
    moon.visible_shadow = False; vis_none(moon)
    S['bg'], S['sun'], S['moon'] = bg, sun, moon
    return S
