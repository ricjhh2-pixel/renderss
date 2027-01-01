"""01 - Pompa Air dari Sepeda Bekas: bangun set, kunci semua aksi ke waktu kata, setup render.
blender -b -y --python shots.py -- <project_dir> [--preview] [--stills t1,t2,...] [--save]
"""
import bpy, sys, os, math, json, re, random
sys.path.insert(0, os.path.dirname(__file__))
import importlib, set_build as SB; importlib.reload(SB)
from mathutils import Vector
V = Vector

argv = sys.argv[sys.argv.index('--') + 1:]
PROJ = os.path.abspath(argv[0])
PREVIEW = '--preview' in argv
os.makedirs(os.path.join(PROJ, 'out'), exist_ok=True)
STILLS = [float(x) for x in argv[argv.index('--stills') + 1].split(',')] if '--stills' in argv else None
FPS = 30
WORDS = json.load(open(os.path.join(PROJ, 'audio', 'vo_words.json'), encoding='utf-8'))
DUR = WORDS[-1]['e'] + 0.5
LAST = int(round(DUR * FPS))
random.seed(5)

def F(t): return int(round(t * FPS)) + 1
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())
def W(shot, word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['shot'] == shot and norm(w['w']) == norm(word):
            k += 1
            if k == nth: return w['e'] if end else w['s']
    raise KeyError((shot, word, nth))
def start(tag): return next(w['s'] for w in WORDS if w['shot'] == tag)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
S = SB.build_all()
O = bpy.data.objects; MAT = bpy.data.materials

# ---------------- render settings ----------------
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = (360, 640) if PREVIEW else (720, 1280)
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, LAST
sc.eevee.taa_render_samples = 8 if PREVIEW else 20
for k, v in (('use_shadows', True), ('use_raytracing', True), ('ray_tracing_method', 'SCREEN')):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print('eevee', k, e)
sc.view_settings.view_transform = 'Standard'
try: sc.view_settings.look = 'Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = -0.15
sc.render.image_settings.file_format = 'PNG'
sc.render.use_overwrite = False; sc.render.use_placeholder = True
FRAMES_DIR = os.path.join(PROJ, 'out', 'frames_preview' if PREVIEW else 'frames', '')
sc.render.filepath = FRAMES_DIR

# ---------------- keyframe helpers ----------------
PREF = bpy.context.preferences.edit

def _k(owner, path, fr, v, index=-1):
    cur = getattr(owner, path)
    if hasattr(cur, '__len__') and not isinstance(v, (int, float, bool)):
        setattr(owner, path, v); owner.keyframe_insert(path, frame=fr)
    elif hasattr(cur, '__len__'):
        cur[index] = v; owner.keyframe_insert(path, frame=fr, index=index)
    else:
        setattr(owner, path, v); owner.keyframe_insert(path, frame=fr)

def track(owner, path, events, index=-1):
    cur = None
    for t, v, kind in events:
        fr = F(t)
        if cur is not None and kind == 'cut' and fr > 1:
            _k(owner, path, fr - 1, cur, index)
        _k(owner, path, fr, v, index)
        cur = v

def sock(mname, node):
    return MAT[mname].node_tree.nodes[node].outputs[0]

def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        pass
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out

def vis(o, pts, recursive=True):
    stack = [o]
    while stack:
        ob = stack.pop()
        for t, on in pts:
            fr = F(t)
            ob.hide_render = not on; ob.hide_viewport = not on
            ob.keyframe_insert('hide_render', frame=fr); ob.keyframe_insert('hide_viewport', frame=fr)
        if recursive: stack.extend(ob.children)

def onoff(intervals, initial=False):
    pts = [(0.0, initial)]
    for a, b in intervals:
        pts += [(a, True), (b, False)]
    return pts

def shake(owner, amp, t0, t1, scale=12):
    """Camera shake / guncangan via noise modifier pada location."""
    for fc in fcurves_of(owner):
        if fc.data_path != 'location': continue
        m = fc.modifiers.new('NOISE'); m.scale = scale; m.strength = amp
        m.phase = random.uniform(0, 50)
        m.use_restricted_range = True; m.frame_start = F(t0); m.frame_end = F(t1)
        m.blend_in = 3; m.blend_out = 3

# ---------------- waktu penting ----------------
TAGS = ('hook', 'p1', 'f1', 't1', 'p2', 'f2', 't2', 'p3', 'f3', 't3', 'p4', 'f4', 't4', 'payoff', 'cta', 'outro')
T = {tag: start(tag) for tag in TAGS}
END = DUR
# hook
t_sepeda = W('hook', 'sepeda', 1); t_dibuang = W('hook', 'dibuang'); t_menyiram = W('hook', 'menyiram')
# p1
t_lihat = W('p1', 'lihat'); t_kering = W('p1', 'kering'); t_layu = W('p1', 'layu')
t_sumur = W('p1', 'sumur'); t_menimba = W('p1', 'menimba'); t_capek = W('p1', 'capek')
# f1
t_angkat = W('f1', 'angkat'); t_dudukan = W('f1', 'dudukan'); t_sambung = W('f1', 'sambungkan')
t_pompa = W('f1', 'pompa', 1); t_sabuk = W('f1', 'sabuk'); t_selang1 = W('f1', 'selang')
t_turun1 = W('f1', 'turun'); t_naik1 = W('f1', 'naik', 1); t_tandon1 = W('f1', 'tandon')
# p2
t_kayuh1 = W('p2', 'dikayuh'); t_naik2 = W('p2', 'naik'); t_turun2 = W('p2', 'turun'); t_balik = W('p2', 'balik')
# f2
t_pasang = W('f2', 'pasang'); t_klep = W('f2', 'klep'); t_membuka = W('f2', 'membuka')
t_menutup = W('f2', 'menutup')
# p3
t_sampai = W('p3', 'sampai'); t_bocor = W('p3', 'bocor'); t_udara = W('p3', 'udara')
# f3
t_kencang = W('f3', 'kencangkan'); t_klem = W('f3', 'klem'); t_lilit = W('f3', 'lilitkan')
t_turun3 = W('f3', 'turunkan'); t_sedotan = W('f3', 'sedotan'); t_kuat = W('f3', 'kuat')
# p4
t_berhenti1 = W('p4', 'berhenti', 1); t_berhenti2 = W('p4', 'berhenti', 2); t_kering2 = W('p4', 'kering')
# f4
t_pompadulu = W('f4', 'pompa', 1); t_menara = W('f4', 'menara'); t_tigameter = W('f4', 'tiga')
t_mengalir = W('f4', 'mengalir'); t_bedengan = W('f4', 'bedengan')
# payoff
t_terisi = W('payoff', 'terisi'); t_sepuluh = W('payoff', 'sepuluh'); t_terus = W('payoff', 'terus')
t_duduk = W('payoff', 'duduk')
# cta
t_mau = W('cta', 'mau'); t_rantai = W('cta', 'rantai'); t_pelindung = W('cta', 'pelindung')
t_terkunci = W('cta', 'terkunci'); t_bahaya = W('cta', 'berbahaya')
# outro
t_begitulah = W('outro', 'begitulah'); t_jadi = W('outro', 'jadi')

RIG = SB.RIG; WELL = SB.WELL; TOWER = SB.TOWER; GAR = SB.GAR; TREE = SB.TREE
BEDS = SB.BEDS; TOWER_H = SB.TOWER_H; BENCH = SB.BENCH
RIGRZ = SB.RIG_RZ

# ---------------- kamera ----------------
tgt = bpy.data.objects.new('CamTarget', None); sc.collection.objects.link(tgt)
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam)
sc.camera = cam
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cam_d.dof.use_dof = not PREVIEW; cam_d.dof.focus_object = tgt; cam_d.dof.aperture_fstop = 5.6
cam_d.clip_start = 0.02

SHOTS = []
def shot(t0, t1, c0, c1, g0, g1, lens=30, fstop=5.6):
    SHOTS.append((t0, t1, [(t0, V(c0), V(g0)), (None, V(c1), V(g1))], lens, fstop))
def shotw(t0, t1, way, lens=30, fstop=5.6):
    SHOTS.append((t0, t1, [(t, V(cl), V(gl)) for t, cl, gl in way], lens, fstop))

WIDE0 = ((7.6, -14.5, 6.6), (0.4, 2.6, 0.4))
WIDE1 = ((5.8, -11.8, 5.2), (0.6, 3.4, 0.6))
# hook: garasi -> sepeda ditarik keluar -> imajinasi menyiram
shot(0.0, t_sepeda, (-3.4, -8.6, 3.2), (-2.6, -6.4, 2.6), (GAR.x, GAR.y - 1.0, 1.1), (GAR.x, GAR.y - 1.2, 1.0), 30)
shot(t_sepeda, t_menyiram, (RIG.x - 2.4, RIG.y - 3.4, 1.7), (RIG.x - 1.6, RIG.y - 2.6, 1.45), (RIG.x, RIG.y, 0.7), (RIG.x + 0.2, RIG.y, 0.75), 34, 4.0)
shot(t_menyiram, T['p1'], (BEDS[0][0] + 1.6, BEDS[0][1] - 2.6, 1.5), (BEDS[0][0] + 1.2, BEDS[0][1] - 1.7, 1.35), (BEDS[0][0], BEDS[0][1], 0.35), (BEDS[0][0], BEDS[0][1] + 0.2, 0.35), 36, 3.5)
# p1: kebun layu -> sumur dalam -> menimba capek
shot(T['p1'], t_layu, (BEDS[1][0] + 1.9, BEDS[1][1] - 2.0, 1.15), (BEDS[1][0] + 1.5, BEDS[1][1] - 1.3, 1.0), (BEDS[1][0], BEDS[1][1], 0.30), (BEDS[1][0] - 0.1, BEDS[1][1], 0.28), 38, 3.2)
shot(t_layu, t_sumur, (3.0, 4.6, 1.6), (2.7, 5.5, 1.5), (BEDS[2][0], BEDS[2][1], 0.3), (BEDS[2][0], BEDS[2][1], 0.3), 32)
shot(t_sumur, T['f1'], (WELL.x - 1.9, WELL.y - 2.6, 2.1), (WELL.x - 1.4, WELL.y - 1.9, 1.75), (WELL.x, WELL.y, 0.8), (WELL.x, WELL.y, 0.75), 36, 3.5)
# f1: angkat sepeda -> pasang sabuk -> selang turun/naik (wide BICYCLE-POWERED PUMP)
shot(T['f1'], t_sambung, (RIG.x - 2.6, RIG.y - 3.2, 1.35), (RIG.x - 2.0, RIG.y - 2.4, 1.25), (RIG.x, RIG.y, 0.55), (RIG.x, RIG.y, 0.6), 34, 4.0)
shot(t_sambung, t_tandon1, (RIG.x - 2.5, RIG.y - 3.1, 1.30), (RIG.x - 2.1, RIG.y - 2.5, 1.15), (RIG.x - 0.4, RIG.y, 0.50), (RIG.x - 0.5, RIG.y, 0.55), 36, 3.2)
shot(t_tandon1, T['t1'], (RIG.x + 3.6, RIG.y - 6.8, 2.9), (RIG.x + 2.6, RIG.y - 5.2, 2.4), (RIG.x, RIG.y + 0.6, 0.9), (RIG.x - 0.2, RIG.y + 0.8, 1.0), 30)
shot(T['t1'], T['p2'], (RIG.x - 3.4, RIG.y - 5.6, 2.2), (RIG.x - 2.8, RIG.y - 4.6, 1.9), (RIG.x, RIG.y, 0.9), (RIG.x, RIG.y + 0.4, 0.9), 32)
# p2: kayuh, air naik dikit lalu turun
shot(T['p2'], t_turun2, (RIG.x - 2.9, RIG.y - 3.6, 1.60), (RIG.x - 2.3, RIG.y - 2.7, 1.40), (RIG.x - 0.7, RIG.y, 0.70), (RIG.x - 0.75, RIG.y, 0.65), 34, 3.5)
shot(t_turun2, T['f2'], (1.6, 3.4, 1.0), (1.5, 4.1, 0.9), (RIG.x - 0.7, RIG.y, 0.5), (RIG.x - 0.7, RIG.y, 0.5), 34, 3.5)
# f2: zoom bubble klep (bubble r=0.78 di WELL+(-0.35,-1.35,1.35); kamera WAJIB di depan bubble, jarak >= 2.2)
shot(T['f2'], t_menutup, (WELL.x - 0.35, WELL.y - 3.9, 1.45), (WELL.x - 0.35, WELL.y - 3.6, 1.40), (WELL.x - 0.35, WELL.y - 1.35, 1.35), (WELL.x - 0.35, WELL.y - 1.35, 1.30), 36, 3.2)
shot(t_menutup, T['t2'], (WELL.x - 1.7, WELL.y - 3.3, 1.75), (WELL.x - 1.4, WELL.y - 2.9, 1.60), (WELL.x - 0.35, WELL.y - 1.40, 1.35), (WELL.x - 0.35, WELL.y - 1.40, 1.35), 34, 3.5)
shot(T['t2'], T['p3'], (WELL.x + 1.5, WELL.y - 3.4, 1.7), (WELL.x + 1.1, WELL.y - 2.7, 1.5), (WELL.x, WELL.y, 0.7), (WELL.x - 0.1, WELL.y, 0.7), 30)
# p3: bocor halus (zoom bubble klem r=0.72 di joint+(-0.1,-0.9,0.75); kamera di depan bubble)
shot(T['p3'], t_kencang, (1.1, 3.0, 0.95), (1.15, 3.5, 0.85), (1.1, 4.7, 0.75), (1.1, 4.7, 0.75), 36, 3.2)
# f3: klem + seal tape + pompa diturunkan
shot(t_kencang, t_turun3, (RIG.x - 2.4, RIG.y - 2.8, 1.25), (RIG.x - 2.0, RIG.y - 2.3, 1.10), (RIG.x - 0.85, RIG.y, 0.50), (RIG.x - 0.9, RIG.y, 0.48), 36, 3.0)
shot(t_turun3, T['t3'], (RIG.x - 2.3, RIG.y - 2.8, 1.25), (RIG.x - 1.9, RIG.y - 2.2, 1.1), (RIG.x - 0.8, RIG.y, 0.5), (RIG.x - 0.85, RIG.y, 0.5), 34, 3.5)
shot(T['t3'], T['p4'], (RIG.x - 3.2, RIG.y - 5.2, 2.1), (RIG.x - 2.6, RIG.y - 4.2, 1.8), (RIG.x - 0.4, RIG.y, 0.8), (RIG.x - 0.4, RIG.y + 0.3, 0.8), 32)
# p4: berhenti kayuh -> air berhenti
shot(T['p4'], T['f4'], (RIG.x - 2.8, RIG.y - 3.4, 1.45), (RIG.x - 2.2, RIG.y - 2.6, 1.30), (RIG.x - 0.7, RIG.y, 0.65), (RIG.x - 0.7, RIG.y, 0.60), 34, 3.5)
# f4: tandon naik menara -> gravity feed ke bedengan
shot(T['f4'], t_tigameter, (TOWER.x + 2.6, TOWER.y - 4.6, 1.6), (TOWER.x + 2.2, TOWER.y - 3.6, 2.1), (TOWER.x, TOWER.y, 1.2), (TOWER.x, TOWER.y, 1.6), 34, 4.0)
shot(t_tigameter, t_mengalir, (TOWER.x + 2.3, TOWER.y - 3.4, 4.6), (TOWER.x + 1.9, TOWER.y - 2.8, 4.2), (TOWER.x, TOWER.y, TOWER_H + 0.5), (TOWER.x, TOWER.y, TOWER_H + 0.4), 36, 3.5)
shot(t_mengalir, T['t4'], (TOWER.x + 1.8, TOWER.y - 2.6, 3.6), (TOWER.x + 1.2, TOWER.y - 1.8, 2.4), (BEDS[0][0] - 0.5, BEDS[0][1], 0.3), (BEDS[0][0], BEDS[0][1], 0.3), 30)
shot(T['t4'], T['payoff'], (BEDS[0][0] + 2.2, BEDS[0][1] - 2.8, 1.35), (BEDS[0][0] + 1.7, BEDS[0][1] - 2.0, 1.2), (BEDS[0][0], BEDS[0][1], 0.3), (BEDS[0][0], BEDS[0][1], 0.3), 34, 3.5)
# payoff: tandon terisi, duduk santai
shot(T['payoff'], t_terus, (TOWER.x + 2.4, TOWER.y - 3.6, TOWER_H + 1.55), (TOWER.x + 2.0, TOWER.y - 3.0, TOWER_H + 1.35), (TOWER.x, TOWER.y, TOWER_H + 0.40), (TOWER.x, TOWER.y, TOWER_H + 0.40), 36, 3.0)
shotw(t_terus, T['cta'], [(t_terus, (BENCH[0] + 2.0, BENCH[1] - 2.6, 1.3), (BENCH[0], BENCH[1], 0.55)),
                          (None, (BENCH[0] + 1.5, BENCH[1] - 1.9, 1.15), (BENCH[0], BENCH[1], 0.6))], 34, 3.5)
# cta: rantai + pelindung + dudukan terkunci
shot(T['cta'], t_terkunci, (RIG.x - 2.1, RIG.y - 2.5, 1.05), (RIG.x - 1.8, RIG.y - 2.1, 0.95), (RIG.x - 0.28, RIG.y + 0.065, 0.40), (RIG.x - 0.3, RIG.y, 0.40), 38, 3.0)
shot(t_terkunci, T['outro'], (RIG.x - 1.9, RIG.y - 2.3, 1.10), (RIG.x - 1.6, RIG.y - 1.9, 1.00), (RIG.x - 0.55, RIG.y, 0.40), (RIG.x - 0.55, RIG.y, 0.40), 36, 3.2)
# outro: wide akhir, kembali ke WIDE0 (loop)
shot(T['outro'], END, WIDE1[0], WIDE0[0], WIDE1[1], WIDE0[1], 26)

PREF.keyframe_new_interpolation_type = 'BEZIER'
for (t0, t1, way, lens, fs) in SHOTS:
    f0, f1 = F(t0), max(F(t0), F(t1) - 1)
    for (t, cl, gl) in way:
        fr = f1 if t is None else max(f0, min(f1, F(t)))
        cam.location = cl; cam.keyframe_insert('location', frame=fr)
        tgt.location = gl; tgt.keyframe_insert('location', frame=fr)
    for fr in (f0, f1):
        cam_d.lens = lens; cam_d.keyframe_insert('lens', frame=fr)
        cam_d.dof.aperture_fstop = fs; cam_d.dof.keyframe_insert('aperture_fstop', frame=fr)
for ob in (cam, tgt, cam_d):
    for fc in fcurves_of(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
# handheld halus di hook (gaya vlog) + guncangan saat angkat sepeda
shake(cam, 0.012, 0.0, T['p1'], scale=16)
shake(cam, 0.02, t_angkat, t_dudukan + 0.4, scale=8)

# cahaya ikut kamera (fill lembut)
bpy.ops.object.light_add(type='AREA', location=(0, 0, 0))
fill = bpy.context.object; fill.name = 'CamFill'; fill.parent = cam; fill.location = (0.4, 0.35, 0.0)
fill.data.size = 1.6; fill.data.color = (0.85, 0.9, 1.0); fill.data.energy = 30.0

# ---------------- langit / waktu ----------------
bg = S['bg']; sun = S['sun']
R = math.radians
LOOK = {
    'morning': (4.0, (1.0, 0.95, 0.85), (R(38), R(10), R(-30)), (0.40, 0.66, 0.98), 0.75),
    'noon':    (4.6, (1.0, 0.97, 0.90), (R(18), R(8), R(-35)), (0.36, 0.62, 0.98), 0.8),
    'golden':  (3.2, (1.0, 0.80, 0.55), (R(58), R(6), R(-60)), (0.66, 0.60, 0.62), 0.65),
    'evening': (1.6, (1.0, 0.62, 0.40), (R(70), R(4), R(-75)), (0.42, 0.36, 0.50), 0.6),
}
SKY = [(0.0, 'morning'), (T['p1'], 'noon'), (T['p2'], 'noon'), (T['p3'], 'noon'),
       (T['p4'], 'golden'), (T['f4'], 'morning'), (T['payoff'], 'golden'), (T['cta'], 'morning'), (T['outro'], 'golden')]
for i, (path, owner) in enumerate((('energy', sun.data), ('color', sun.data), ('rotation_euler', sun))):
    track(owner, path, [(t, LOOK[k][i], 'cut') for t, k in SKY])
track(bg.inputs['Color'], 'default_value', [(t, (*LOOK[k][3], 1.0), 'cut') for t, k in SKY])
track(bg.inputs['Strength'], 'default_value', [(t, LOOK[k][4], 'cut') for t, k in SKY])
# bulan tak pernah tampil; jendela rumah menyala saat sore
track(sock('housewin', 'Lit'), 'default_value',
      [(0, 0.0, 'cut'), (T['p4'], 1.0, 'cut'), (T['f4'], 0.0, 'cut'), (T['outro'], 1.0, 'cut')])
# awan drift
for i, cl in enumerate(S['clouds']):
    x0 = cl.location.x
    track(cl, 'location', [(0, (x0, cl.location.y, cl.location.z), 'lin'), (END, (x0 + 1.6 + i * 0.5, cl.location.y, cl.location.z), 'lin')])
# burung terbang melintas 2x (background life)
for i, b in enumerate(S['birds']):
    y0 = b.location.y
    track(b, 'location', [(0, (-14, y0, b.location.z), 'cut'), (t_layu, (-14, y0, b.location.z), 'lin'),
                          (t_sumur, (16, y0 + 2, b.location.z + 1.5), 'lin'), (t_sumur, (-14, y0 - 3, b.location.z + 2), 'cut'),
                          (T['f4'], (14, y0 + 1, b.location.z + 3.5), 'lin')])
    # kepakkan sayap
    for sgn in (-1, 1):
        w = O.get(f'BirdWing_{i}_{sgn}')
        if not w: continue
        pts = []
        n_flap = 26
        for k in range(n_flap):
            t_k = 1.0 + k * (END - 2.0) / n_flap
            pts.append((t_k, (sgn * (0.55 + 0.5 * math.sin(k * 2.4)), 0, 0), 'lin'))
        track(w, 'rotation_euler', pts, index=0)
# kupu-kupu melayang di kebun
bf = S['bfly']
track(bf, 'location', [(0, (BEDS[1][0] - 0.4, BEDS[1][1], 0.9), 'lin'), (t_layu, (BEDS[2][0] + 0.3, BEDS[2][1] - 0.3, 0.7), 'lin'),
                       (t_layu, (BEDS[0][0] - 0.5, BEDS[0][1] + 0.2, 1.1), 'cut'), (t_mengalir, (BEDS[1][0] + 0.4, BEDS[1][1], 0.85), 'lin'),
                       (T['payoff'], (BEDS[0][0] + 0.8, BEDS[0][1] - 0.4, 0.95), 'lin')])
for sgn in (-1, 1):
    w = O.get(f'BFlyWing_{sgn}')
    if w:
        pts = [(0.5 + k * (END - 1.0) / 40, (sgn * (0.7 + 0.6 * math.sin(k * 2.9)), 0, 0), 'lin') for k in range(40)]
        track(w, 'rotation_euler', pts, index=0)
# asap dapur naik (background life)
for k, s in enumerate(S['smoke']):
    ph = k * 0.35
    track(s, 'location', [(1 + ph, (-1.0, 0.7, 3.35), 'lin'), (1 + ph + 7, (-1.0 + 0.5 * (k % 2), 0.75, 3.35 + 1.6), 'lin')])
    track(s, 'scale', [(1 + ph, (0.4, 0.4, 0.4), 'lin'), (1 + ph + 7, (1.6, 1.6, 1.6), 'lin')])
    vis(s, onoff([(1.0 + ph, 8.0 + ph)]))
# rumput bergoyang (wind sway): rotasi kecil berulang
tufts = S['tufts']
if tufts:
    tufts.rotation_mode = 'XYZ'; tufts.keyframe_insert('rotation_euler', frame=1, index=1)
    for fc in fcurves_of(tufts):
        if fc.data_path == 'rotation_euler':
            m = fc.modifiers.new('NOISE'); m.scale = 26; m.strength = 0.02; m.phase = random.uniform(0, 50)

# ---------------- kebun: layu -> sehat ----------------
for i, (root, hs, wl) in enumerate(S['beds']):
    # p4 kering: layu lagi; f4 setelah gravity feed: sehat
    vis(wl, [(0.0, False), (T['p1'], True), (t_menyiram - 0.05, False), (t_menyiram + 0.05, True),
             (T['f1'], False), (t_berhenti2 - 0.05, False), (t_berhenti2 + 0.05, True), (t_mengalir, False)])
    vis(hs, [(0.0, True), (T['p1'], False), (t_menyiram + 0.05, False), (T['f1'], True),
             (t_berhenti2 + 0.05, False), (t_mengalir, True)])

# ---------------- karakter: Pak Dani ----------------
dani = S['dani']
def pose(events, index=0):
    """events: [(t, (rx, ry, rz), kind)] pada rotasi bagian tubuh."""
    track(events[2], 'rotation_euler', [(t, v, k) for t, v, k in events[0]], index)
DANI_H = dani
# hook: berjalan keluar garasi menarik sepeda (kaki melangkah)
def walk(ph, who, t0, t1, steps=4):
    for tag in ('hipL', 'hipR'):
        pts = []
        for k in range(steps * 2):
            t_k = t0 + k * (t1 - t0) / (steps * 2)
            sgn = 1 if tag == 'hipL' else -1
            pts.append((t_k, (sgn * 0.5 * math.sin(k * math.pi), 0, 0), 'lin'))
        track(who[tag], 'rotation_euler', pts)
    for tag in ('kneeL', 'kneeR'):
        pts = []
        for k in range(steps * 2):
            t_k = t0 + k * (t1 - t0) / (steps * 2)
            sgn = 1 if tag == 'kneeL' else -1
            pts.append((t_k, (max(0, -sgn * 0.7 * math.sin(k * math.pi)), 0, 0), 'lin'))
        track(who[tag], 'rotation_euler', pts)
    track(who['hips'], 'location', [(t0, (0, 0, 0.74 + 0.03 * math.sin(0)), 'lin'),
                                    (t1, (0, 0, 0.74), 'lin')], index=2)
walk(0, dani, 0.3, t_sepeda)
# hook: berdiri di sepeda, sikap bangga
track(dani['shL'], 'rotation_euler', [(t_sepeda, (-0.9, 0, 0.5), 'lin'), (t_menyiram, (-0.9, 0, 0.5), 'lin')], index=0)
track(dani['shR'], 'rotation_euler', [(t_sepeda, (-0.9, 0, -0.5), 'lin'), (t_menyiram, (-0.9, 0, -0.5), 'lin')], index=0)
# p1: berlutut memeriksa tanah kering
track(dani['root'], 'location', [(T['p1'], tuple(RIG + V((-1.55, -0.75, 0))), 'cut'),
                                 (t_layu, tuple(V((BEDS[1][0] + 1.0, BEDS[1][1] - 0.7, 0))), 'lin'),
                                 (t_sumur, tuple(RIG + V((-1.55, -0.75, 0))), 'cut')])
track(dani['root'], 'rotation_euler', [(T['p1'], (0, 0, 0.62), 'cut'), (t_layu, (0, 0, -0.4), 'lin')])
track(dani['hipL'], 'rotation_euler', [(t_layu, (1.3, 0, 0), 'lin')])
track(dani['kneeL'], 'rotation_euler', [(t_layu, (-1.9, 0, 0), 'lin')])
track(dani['shL'], 'rotation_euler', [(t_layu, (-1.1, 0, 0.3), 'lin'), (t_capek, (-1.1, 0, 0.3), 'lin'), (T['f1'], (-0.5, 0, 0), 'lin')], index=0)
# p1: gaya capek menyandar (kedua lengan turun, kepala turun)
track(dani['shR'], 'rotation_euler', [(t_menimba, (-0.2, 0, -0.2), 'lin'), (t_capek, (-0.15, 0, -0.25), 'lin'), (T['f1'], (-0.5, 0, 0), 'lin')], index=0)
track(dani['head'], 'rotation_euler', [(t_capek, (0.35, 0, 0), 'lin'), (T['f1'], (0, 0, 0), 'lin')], index=0)
# f1: mengangkat sepeda ke dudukan (anticipation -> lift -> follow-through)
bike = S['bike']
track(bike, 'location', [(0, tuple(RIG), 'cut'), (t_angkat - 0.35, tuple(RIG + V((0, 0, 0.0))), 'lin'),
                         (t_angkat - 0.15, tuple(RIG + V((0, -0.06, -0.05))), 'lin'),
                         (t_dudukan, tuple(RIG + V((0, 0, 0.12))), 'lin'), (t_dudukan + 0.25, tuple(RIG + V((0, 0, -0.02))), 'lin'),
                         (t_dudukan + 0.45, tuple(RIG), 'lin')])
track(bike, 'rotation_euler', [(0, (0, 0, RIGRZ), 'cut'), (t_angkat - 0.15, (0.06, 0, RIGRZ), 'lin'),
                               (t_dudukan + 0.25, (-0.05, 0, RIGRZ), 'lin'), (t_dudukan + 0.45, (0, 0, RIGRZ), 'lin')])
track(dani['root'], 'location', [(t_angkat - 0.4, tuple(RIG + V((-1.7, -1.0, 0))), 'cut'),
                                 (t_angkat - 0.15, tuple(RIG + V((-1.5, -0.95, -0.12))), 'lin'),
                                 (t_dudukan, tuple(RIG + V((-1.35, -0.85, 0.08))), 'lin'),
                                 (t_dudukan + 0.5, tuple(RIG + V((-1.45, -0.9, 0))), 'lin')])
track(dani['shL'], 'rotation_euler', [(t_angkat - 0.4, (-0.5, 0, 0), 'cut'), (t_angkat - 0.15, (-1.4, 0, 0.6), 'lin'),
                                      (t_dudukan, (-1.9, 0, 0.35), 'lin'), (t_dudukan + 0.5, (-1.5, 0, 0.4), 'lin')], index=0)
track(dani['shR'], 'rotation_euler', [(t_angkat - 0.4, (-0.5, 0, 0), 'cut'), (t_angkat - 0.15, (-1.4, 0, -0.6), 'lin'),
                                      (t_dudukan, (-1.9, 0, -0.35), 'lin'), (t_dudukan + 0.5, (-1.5, 0, -0.4), 'lin')], index=0)
# f1: memasang sabuk (tangan ke pulley)
track(dani['shL'], 'rotation_euler', [(t_sambung, (-1.5, 0, 0.4), 'cut'), (t_sabuk + 0.2, (-1.75, 0, 0.15), 'lin'),
                                      (t_selang1, (-1.5, 0, 0.4), 'lin')], index=0)
track(dani['shR'], 'rotation_euler', [(t_sambung, (-1.5, 0, -0.4), 'cut'), (t_sabuk + 0.2, (-1.75, 0, -0.15), 'lin'),
                                      (t_selang1, (-1.5, 0, -0.4), 'lin')], index=0)
# sabuk berkedip saat dipasang (visual klik)
belt = S['belt']
if belt:
    vis(belt, onoff([(t_sabuk - 0.1, END)]))
    track(belt, 'scale', [(0, (1, 1, 1), 'cut'), (t_sabuk - 0.1, (0.01, 0.01, 0.01), 'cut'),
                          (t_sabuk + 0.25, (1, 1, 1), 'lin')])
# p2 + p4 + payoff: Budi mengayuh terus
budi = S['budi']
track(budi['root'], 'location', [(0, tuple(RIG + V((1.35, -0.55, 0))), 'cut'),
                                 (T['p2'], tuple(RIG + V((0.85, -0.35, 0))), 'lin'),
                                 (T['p4'], tuple(RIG + V((0.85, -0.35, 0))), 'lin'),
                                 (t_duduk, tuple(V((BENCH[0] - 0.05, BENCH[1], 0))), 'cut')])
track(budi['root'], 'rotation_euler', [(0, (0, 0, -0.85), 'cut'), (T['p2'], (0, 0, 0.35), 'lin'),
                                       (t_duduk, (0, 0, 2.6), 'cut')])
CRANK_RATE = -7.0
def integrate(owner, path, rate, index=0, step=2, t0=0.0, t_on=None):
    acc = 0.0; dt = 1.0 / FPS
    on = t_on or 0.0
    for fr in range(1, LAST + 2):
        t = (fr - 1) * dt
        if (fr - 1) % step == 0 or fr == LAST + 1:
            _k(owner, path, fr, acc, index)
        r = rate if t >= on else 0.0
        acc += r * dt
crank = S['crank']
# kayuh: p2..p4, stop di p4, hidup lagi f4, terus sampai cta
CR = [(t_kayuh1, CRANK_RATE, 0.8), (t_berhenti1, 0.0, 0.4), (T['f4'], CRANK_RATE, 0.8), (T['cta'] + 0.3, 0.0, 0.5)]
def rate_at(t):
    v = 0.0
    for te, ve, ramp in CR:
        if t >= te:
            if ve == 0.0 or v == 0.0: v = ve
            else: v = v + (ve - v) * min(1.0, (t - te) / ramp)
    return v
def integrate_f(owner, path, index=0, step=2):
    acc = 0.0; dt = 1.0 / FPS
    for fr in range(1, LAST + 2):
        t = (fr - 1) * dt
        if (fr - 1) % step == 0 or fr == LAST + 1:
            _k(owner, path, fr, acc, index)
        acc += rate_at(t) * dt
integrate_f(crank, 'rotation_euler', index=1)
wR = S['wheelR']; wF = S['wheelF']
# roda hanya berputar saat dikayuh (sepeda di dudukan)
WHEEL_RATE = CRANK_RATE * 1.9
def rate_wheel(t): return rate_at(t) * 1.9
def integrate_wheel(owner, path, index=0, step=2):
    acc = 0.0; dt = 1.0 / FPS
    for fr in range(1, LAST + 2):
        t = (fr - 1) * dt
        if (fr - 1) % step == 0 or fr == LAST + 1:
            _k(owner, path, fr, acc, index)
        acc += rate_wheel(t) * dt
integrate_wheel(wR, 'rotation_euler', index=1)
# kaki Budi mengayuh
for tag, ph in (('hipL', 0.0), ('hipR', math.pi)):
    pts = []
    for k in range(48):
        t_k = 1.0 + k * (END - 2.0) / 48
        pts.append((t_k, (-0.9 + 0.55 * math.sin(k * 1.15 + ph), 0, 0), 'lin'))
    track(budi[tag], 'rotation_euler', pts)
for tag, ph in (('kneeL', 0.0), ('kneeR', math.pi)):
    pts = []
    for k in range(48):
        t_k = 1.0 + k * (END - 2.0) / 48
        pts.append((t_k, (0.6 + 0.5 * math.sin(k * 1.15 + ph + 1.2), 0, 0), 'lin'))
    track(budi[tag], 'rotation_euler', pts)
# tangan Budi di setang, badan sedikit menekan
track(budi['shL'], 'rotation_euler', [(0, (-0.5, 0, 0), 'cut'), (T['p2'], (-1.5, 0, 0.25), 'lin')], index=0)
track(budi['shR'], 'rotation_euler', [(0, (-0.5, 0, 0), 'cut'), (T['p2'], (-1.5, 0, -0.25), 'lin')], index=0)
track(budi['hips'], 'location', [(T['p2'], (0, 0, 0.74), 'cut'), (t_duduk, (0, 0, 0.50), 'lin')], index=2)
track(budi['hipL'], 'rotation_euler', [(t_duduk, (1.5, 0, 0), 'lin')], index=0)
track(budi['kneeL'], 'rotation_euler', [(t_duduk, (-1.5, 0, 0), 'lin')], index=0)
# tuas pompa naik-turun saat kayuh (secondary motion)
lever = S['lever']
def rate_lever(t): return rate_at(t)
def integrate_lever(owner, path, index=0, step=2):
    acc = 0.0; dt = 1.0 / FPS
    for fr in range(1, LAST + 2):
        t = (fr - 1) * dt
        if (fr - 1) % step == 0 or fr == LAST + 1:
            _k(owner, path, fr, acc, index)
        acc += rate_lever(t) * 2.6 * dt
integrate_lever(lever, 'rotation_euler', index=0)
# squash-stretch ringan pada sabuk saat pompa ditarik
if belt:
    belt.rotation_mode = 'XYZ'; belt.keyframe_insert('scale', frame=1)
    for fc in fcurves_of(belt):
        if fc.data_path == 'scale':
            m = fc.modifiers.new('NOISE'); m.scale = 30; m.strength = 0.06; m.phase = random.uniform(0, 50)
            m.use_restricted_range = True; m.frame_start = F(t_sabuk); m.frame_end = F(T['p4']); m.blend_in = 4; m.blend_out = 4

# ---------------- f2: zoom bubble klep ----------------
zk = S['zk']
vis(zk['root'], onoff([(T['f2'], T['t2'] - 0.1)]))
track(zk['root'], 'scale', [(0, (0.01, 0.01, 0.01), 'cut'), (T['f2'], (0.01, 0.01, 0.01), 'cut'),
                            (T['f2'] + 0.35, (1, 1, 1), 'lin'), (T['t2'] - 0.1, (1, 1, 1), 'lin')])
flap = zk['flap']
track(flap, 'rotation_euler', [(T['f2'], (0, 0, 0), 'cut'), (t_membuka + 0.2, (-0.75, 0, 0), 'lin'),
                               (t_menutup - 0.15, (-0.75, 0, 0), 'lin'), (t_menutup + 0.15, (0, 0, 0), 'lin'),
                               (t_menutup + 0.3, (-0.12, 0, 0), 'lin'), (t_menutup + 0.45, (0, 0, 0), 'lin')], index=0)
# kolom air naik saat hisap
col = zk['col']
track(col, 'scale', [(0, (1, 1, 0.5), 'cut'), (t_membuka, (1, 1, 0.5), 'lin'), (t_membuka + 0.8, (1, 1, 1.0), 'lin'),
                     (t_menutup, (1, 1, 1.0), 'lin'), (t_menutup + 0.5, (1, 1, 0.55), 'lin')], index=2)
# label CHECK VALVE pop
for i, (t_on, t_off) in enumerate(((T['t1'], T['p2'] - 0.2), (T['t2'], T['p3'] - 0.2), (T['t3'], T['p4'] - 0.2), (T['t4'], T['payoff'] - 0.2))):
    lab = S['labels'][i]
    vis(lab, onoff([(t_on, t_off)]))
    track(lab, 'scale', [(0, (0.01, 0.01, 0.01), 'cut'), (t_on, (0.01, 0.01, 0.01), 'cut'),
                         (t_on + 0.3, (1.08, 1.08, 1.08), 'lin'), (t_on + 0.5, (1, 1, 1), 'lin')])

# ---------------- p3/f3: bocor -> klem dipasang ----------------
zm = S['zm']
joint = S['joint']
vis(zm['root'], onoff([(T['p3'] + 0.4, T['f3'] - 0.1)]))
track(zm['root'], 'scale', [(0, (0.01, 0.01, 0.01), 'cut'), (T['p3'] + 0.4, (0.01, 0.01, 0.01), 'cut'),
                            (T['p3'] + 0.75, (1, 1, 1), 'lin'), (T['f3'] - 0.1, (1, 1, 1), 'lin')])
# tetes bocor
for k, s in enumerate(zm['drops']):
    ph = k * 0.4
    track(s, 'location', [(T['p3'] + 0.8 + ph, (0, 0, -0.12), 'lin'), (T['p3'] + 1.5 + ph, (0.02, 0, -0.42), 'lin'),
                          (T['p3'] + 1.5 + ph, (0, 0, -0.05), 'cut'), (T['f3'] - 0.15, (0.02, 0, -0.42), 'lin')])
    vis(s, onoff([(T['p3'] + 0.8 + ph, T['f3'] - 0.2)]))
# klem muncul dipasang saat 'kencangkan'
klem = zm['klem']
track(klem, 'scale', [(0, (0.01, 0.01, 0.01), 'cut'), (t_kencang - 0.1, (0.01, 0.01, 0.01), 'cut'),
                      (t_kencang + 0.3, (1.15, 1.15, 1.15), 'lin'), (t_kencang + 0.5, (1, 1, 1), 'lin')])
vis(klem, onoff([(t_kencang - 0.1, END)]))
# gelembung udara di selang saat bocor (hisap udara)
lb_root = S['leak_root']; lb = S['leak_bubbles']
vis(lb_root, onoff([(t_bocor - 0.2, T['f3'] + 0.5)]))
for k, s in enumerate(lb):
    ph = k * 0.55
    track(s, 'location', [(t_bocor + ph, (0, 0, 0.03), 'lin'), (t_bocor + 1.3 + ph, (0.05, 0.04, 0.30), 'lin'),
                          (t_bocor + 1.3 + ph, (0, 0, 0.03), 'cut'), (T['f3'] + 0.4, (0.05, 0.04, 0.30), 'lin')])
    vis(s, onoff([(t_bocor + ph, T['f3'] + 0.5)]))
# Dani memakai kunci pas (wrench) saat kencangkan
wr = S['wrench']
vis(wr, onoff([(t_kencang - 0.4, t_lilit + 0.5)]))
track(dani['shR'], 'rotation_euler', [(t_kencang, (-1.5, 0, -0.4), 'cut'), (t_kencang + 0.4, (-1.9, 0, -0.15), 'lin'),
                                      (t_kencang + 0.7, (-1.5, 0, -0.4), 'lin'), (t_kencang + 1.0, (-1.9, 0, -0.15), 'lin'),
                                      (t_lilit, (-1.5, 0, -0.4), 'lin')], index=0)
# Dani berlutut dekat selang
track(dani['root'], 'location', [(t_kencang - 0.4, tuple(RIG + V((-1.45, -0.9, 0))), 'cut'),
                                 (t_kencang, tuple(V((0.7, 4.9, 0))), 'cut'),
                                 (t_turun3, tuple(RIG + V((-1.45, -0.9, 0))), 'cut')])
track(dani['root'], 'rotation_euler', [(t_kencang, (0, 0, 1.2), 'cut'), (t_turun3, (0, 0, 0.62), 'cut')])
# dust saat klem dikencangkan
for s in S['dust_clamp']:
    vis(s, onoff([(t_kencang + 0.1, t_kencang + 0.9)]))
    track(s, 'location', [(t_kencang + 0.1, (RIG.x - 0.5, RIG.y, 0.4), 'lin'), (t_kencang + 0.9, (RIG.x - 0.6, RIG.y - 0.15, 0.62), 'lin')])
    track(s, 'scale', [(t_kencang + 0.1, (0.5, 0.5, 0.5), 'lin'), (t_kencang + 0.9, (1.4, 1.4, 1.4), 'lin')])

# ---------------- pipa bening: SUCTION LIFT ----------------
pipe_w = S['pipewater']
# p2: naik dikit lalu turun; f2 setelah klep: naik penuh; p3: drop; f3 setelah pompa diturunkan: naik penuh
track(pipe_w, 'scale', [(0, (1, 1, 0.06), 'cut'),
                        (t_kayuh1, (1, 1, 0.06), 'lin'), (t_naik2 + 0.4, (1, 1, 0.30), 'lin'),
                        (t_turun2, (1, 1, 0.30), 'lin'), (t_balik + 0.6, (1, 1, 0.07), 'lin'),
                        (T['f2'], (1, 1, 0.07), 'lin'), (t_menutup + 0.5, (1, 1, 0.88), 'lin'),
                        (T['p3'], (1, 1, 0.88), 'cut'), (t_bocor + 0.6, (1, 1, 0.45), 'lin'),
                        (t_udara + 0.4, (1, 1, 0.35), 'lin'),
                        (T['f3'], (1, 1, 0.35), 'lin'), (t_turun3 + 0.4, (1, 1, 0.55), 'lin'),
                        (t_sedotan + 0.6, (1, 1, 0.95), 'lin'), (t_kuat + 0.3, (1, 1, 1.0), 'lin'),
                        (t_berhenti2 + 0.6, (1, 1, 0.12), 'lin')], index=2)
# label SUCTION LIFT di dekat pipa: sudah di build_labels index 2

# ---------------- droplets ----------------
d_tank, dT_tank, dOn_tank = S['drop_tank_T'], None, None
d_tank_obj = S['drop_tank']
dT_tank = S['drop_tank_T']; dOn_tank = S['drop_tank_On']
track(dT_tank, 'default_value', [(0, 0.0, 'lin'), (END, END * 1.4, 'lin')])
track(dOn_tank, 'default_value', [(0, 0.0, 'cut'), (t_mengalir - 0.1, 0.0, 'lin'), (t_mengalir + 0.4, 1.0, 'lin'), (T['cta'] + 0.2, 1.0, 'lin'), (T['cta'] + 0.8, 0.0, 'lin')])
vis(d_tank_obj, onoff([(t_mengalir - 0.1, T['cta'] + 1.0)]))
d_pipe_obj = S['drop_pipe']; dT_pipe = S['drop_pipe_T']; dOn_pipe = S['drop_pipe_On']
track(dT_pipe, 'default_value', [(0, 0.0, 'lin'), (END, END * 1.6, 'lin')])
track(dOn_pipe, 'default_value', [(0, 0.0, 'cut'), (t_sedotan, 0.0, 'lin'), (t_sedotan + 0.4, 1.0, 'lin'),
                                  (T['t3'], 1.0, 'lin'), (T['t3'] + 0.5, 0.0, 'lin')])
vis(d_pipe_obj, onoff([(t_sedotan, T['t3'] + 0.6)]))

# ---------------- flow arrows di selang ----------------
f_in, f_out = S['flow_in'], S['flow_out']
# arah hisap (naik): aktif saat kayuh efektif (f2+); arah keluar (ke tandon): saat f4
for c, iv, speed_k in ((f_in, [(T['f2'], t_berhenti1), (T['f4'], T['cta'])], 0.5),
                       (f_out, [(T['f4'], T['cta'] + 0.5)], 0.4)):
    for a, b in iv:
        vis(c, onoff([(a, b)]))
        track(c.data, 'bevel_factor_end', [(0, 0.0, 'cut'), (a, 0.0, 'lin'), (a + (b - a) * 0.9, 1.0, 'lin')])
        track(c.data, 'bevel_factor_start', [(0, 0.0, 'cut'), (a, 0.0, 'lin'), (a + (b - a) * 0.9, 1.0, 'lin')])

# ---------------- tandon: level air ----------------
tank_water = S['tankwater']
track(tank_water, 'scale', [(0, (1, 1, 0.02), 'cut'), (t_naik1 + 0.5, (1, 1, 0.02), 'lin'),
                            (T['f2'], (1, 1, 0.02), 'lin'), (t_menutup + 0.8, (1, 1, 0.18), 'lin'),
                            (T['p3'], (1, 1, 0.18), 'lin'), (t_kuat + 0.5, (1, 1, 0.42), 'lin'),
                            (t_berhenti2 + 0.6, (1, 1, 0.42), 'lin'), (T['f4'], (1, 1, 0.42), 'lin'),
                            (t_terisi, (1, 1, 0.92), 'lin'), (T['cta'], (1, 1, 0.96), 'lin')], index=2)

# ---------------- cta: pelindung rantai + dudukan terkunci ----------------
cc = S['chaincover']; clamp = S['axleclamp']
vis(cc, onoff([(t_pelindung - 0.2, END)]))
track(cc, 'scale', [(0, (0.01, 0.01, 0.01), 'cut'), (t_pelindung - 0.2, (0.01, 0.01, 0.01), 'cut'),
                    (t_pelindung + 0.25, (1.12, 1.12, 1.12), 'lin'), (t_pelindung + 0.45, (1, 1, 1), 'lin')])
vis(clamp, onoff([(t_terkunci - 0.2, END)]))
track(clamp, 'scale', [(0, (0.01, 0.01, 0.01), 'cut'), (t_terkunci - 0.2, (0.01, 0.01, 0.01), 'cut'),
                       (t_terkunci + 0.25, (1.1, 1.1, 1.1), 'lin'), (t_terkunci + 0.45, (1, 1, 1), 'lin')])
# cahaya peringatan kecil di pelindung (Emission Strength = INPUT node Principled, bukan node)
warn = MAT['warn']
try:
    _wb = next(n for n in warn.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if 'Emission Strength' in _wb.inputs:
        track(_wb.inputs['Emission Strength'], 'default_value',
              [(0, 0.0, 'cut'), (t_bahaya, 2.2, 'lin'), (T['outro'], 1.2, 'lin')])
except Exception as e:
    print('warn emit', e)

# ---------------- Gayung Budi (menyiram di hook & payoff) ----------------
can = S['can']
vis(can, onoff([(t_menyiram - 0.5, t_menyiram + 1.2), (T['payoff'] + 1.0, T['cta'] - 0.2)]))
track(can, 'rotation_euler', [(t_menyiram - 0.5, (0, 0, 0), 'cut'), (t_menyiram + 0.3, (-0.9, 0, 0), 'lin'),
                              (t_menyiram + 1.0, (0, 0, 0), 'lin')])
track(budi['shL'], 'rotation_euler', [(t_menyiram - 0.5, (-1.6, 0, 0.2), 'lin'), (t_menyiram + 0.3, (-2.0, 0, 0.35), 'lin'),
                                      (t_menyiram + 1.0, (-1.6, 0, 0.2), 'lin'), (T['p1'], (-0.5, 0, 0), 'lin')], index=0)
track(budi['root'], 'location', [(0, tuple(RIG + V((1.35, -0.55, 0))), 'cut'),
                                 (t_menyiram - 0.5, tuple(V((BEDS[0][0] - 0.7, BEDS[0][1] - 0.9, 0))), 'cut'),
                                 (t_menyiram + 1.2, tuple(RIG + V((1.35, -0.55, 0))), 'cut')])
track(budi['root'], 'rotation_euler', [(0, (0, 0, -0.85), 'cut'), (t_menyiram - 0.5, (0, 0, 0.9), 'cut'),
                                       (t_menyiram + 1.2, (0, 0, -0.85), 'cut')])
# droplet kecil saat menyiram (pakai drop_pipe style baru)
d_water_obj, dT_w, dOn_w = SB.build_droplets('DropWater', (BEDS[0][0] - 0.55, BEDS[0][1] + 0.25, 0.75), 26, 0.16, 0.5)
track(dT_w, 'default_value', [(0, 0.0, 'lin'), (END, END * 1.5, 'lin')])
track(dOn_w, 'default_value', [(0, 0.0, 'cut'), (t_menyiram - 0.2, 0.0, 'lin'), (t_menyiram + 0.2, 1.0, 'lin'),
                               (t_menyiram + 1.3, 1.0, 'lin'), (t_menyiram + 1.7, 0.0, 'lin'),
                               (T['payoff'] + 1.2, 0.0, 'lin'), (T['payoff'] + 1.6, 1.0, 'lin'),
                               (T['cta'] - 0.3, 1.0, 'lin'), (T['cta'] + 0.2, 0.0, 'lin')])
vis(d_water_obj, onoff([(t_menyiram - 0.2, t_menyiram + 1.8), (T['payoff'] + 1.2, T['cta'] + 0.3)]))

# ---------------- kamera rack focus (DOF) untuk highlight zoom bubble ----------------
# (fstop & focus sudah per-shot; tambahan: sedikit fokus tarik saat bubble muncul)
track(cam_d.dof, 'aperture_fstop', [(T['f2'] - 0.1, 3.5, 'cut'), (T['f2'] + 0.35, 3.0, 'lin'), (T['t2'] - 0.2, 3.5, 'lin'),
                                    (T['p3'] + 0.4, 3.0, 'cut'), (T['p3'] + 0.8, 2.8, 'lin'), (T['f3'] - 0.1, 3.5, 'lin')])

# ---------------- akhir: interpolasi, save, stills ----------------
CAMS = {cam.name, tgt.name}
def anim_ids():
    for coll in (bpy.data.objects, bpy.data.lights, bpy.data.curves, bpy.data.materials):
        for idb in coll: yield idb
    for m in bpy.data.materials:
        if m.node_tree: yield m.node_tree
    for w in bpy.data.worlds:
        if w.node_tree: yield w.node_tree
for idb in anim_ids():
    if getattr(idb, 'name', '') in CAMS and isinstance(idb, bpy.types.Object): continue
    for fc in fcurves_of(idb):
        if fc.data_path.startswith('hide_'):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        else:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def save_blend():
    name = 'scene_preview.blend' if PREVIEW else 'scene.blend'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJ, 'out', name))
    print('SAVED', name, 'frames', LAST)

json.dump({'fps': FPS, 'frames': LAST, 'duration': DUR, 'T': T}, open(os.path.join(PROJ, 'out', 'timeline.json'), 'w'), indent=1)
if STILLS:
    od = os.path.join(PROJ, 'out', 'stills_preview' if PREVIEW else 'stills')
    os.makedirs(od, exist_ok=True)
    for t in STILLS:
        sc.frame_set(F(t))
        sc.render.filepath = os.path.join(od, f't{t:06.2f}.png')
        _t0 = __import__('time').time()
        bpy.ops.render.render(write_still=True)
        print('STILL', t, 'render_s', round(__import__('time').time() - _t0, 2), flush=True)
    sc.render.filepath = FRAMES_DIR
if '--save' in argv:
    save_blend()
