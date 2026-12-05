# Karma head v6 + real eyes — experimental build v2 (Blender 4.2 headless)
# Reads the repo's v6 head.gltf read-only; writes only to /tmp/karma/out.
import bpy, bmesh, math, os, json
from mathutils import Vector

SRC = '/tmp/work/v10/head_v10l_face.glb'
OUT = '/tmp/karma/out'
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- parameters
EYE_X, EYE_Z = 0.0354, 0.1128
A_HALF = 0.0125                    # opening half-width  -> 25.0 mm
B_UP, B_LO = 0.0024, 0.0060        # opening 8.4 mm tall (upper lid covers ~29% of the iris)
EXP = 1.8
BALL_R = 0.01220                   # 25.5 mm (covers the 25 mm opening corners)
IRIS_R = 0.0061                    # 12.2 mm
PUPIL_R = 0.00235                  # 4.7 mm
BALL_DEPTH = 0.01225               # centre behind the skin plane (apex 0.5 mm proud)
LID_W = 0.0045
LID_T = 0.0013

SKIN = (0.96, 0.78, 0.66)
BROW = (0.20, 0.12, 0.07)
NOSTRIL = (0.15, 0.06, 0.05)
TEETH = (0.98, 0.98, 0.96)
MOUTH_IN = (0.35, 0.08, 0.10)
DARK = (0.10, 0.07, 0.055)
LASH = (0.05, 0.033, 0.022)
LASH_LO = (0.34, 0.21, 0.16)
CREASE = (0.74, 0.56, 0.47)
SCLERA = (0.87, 0.86, 0.84)
SCLERA_SH = (0.55, 0.53, 0.51)
IRIS_C = (0.22, 0.12, 0.065)
LIMBUS = (0.07, 0.045, 0.03)
PUPIL_C = (0.015, 0.012, 0.010)

rep = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
head = bpy.data.objects['Head']
me = head.data
rep['src_verts'], rep['src_tris'] = len(me.vertices), sum(len(p.vertices) - 2 for p in me.polygons)

basis = [v.co.copy() for v in me.vertices]

# v10: the bmesh cut/subdivide drops the COLOR_0 layer, so capture the
# per-vertex colours now and re-apply them at the end by nearest vertex
_col_attr = None
for _a in me.color_attributes:
    _col_attr = _a
    break
if _col_attr is not None:
    _n = len(me.vertices)
    _acc = [[0.0, 0.0, 0.0, 0.0] for _ in range(_n)]
    _cnt = [0] * _n
    for _loop in me.loops:
        _d = _col_attr.data[_loop.index].color
        _v = _loop.vertex_index
        _acc[_v][0] += _d[0]; _acc[_v][1] += _d[1]
        _acc[_v][2] += _d[2]; _acc[_v][3] += _d[3]
        _cnt[_v] += 1
    SRC_COLS = [tuple(c / max(k, 1) for c in row) for row, k in zip(_acc, _cnt)]
    SRC_COL_NAME = _col_attr.name
    SRC_POS = [v.co.copy() for v in me.vertices]
    print('[colours] captured', len(SRC_COLS), 'per-vertex colours from', _col_attr.name)
else:
    SRC_COLS, SRC_POS = None, None
    print('[colours] WARNING: no colour attribute on import')

rep['smile_max_delta_mm'] = None

# reference copy of the intact head, used for every surface raycast
head_ref = head.copy()
head_ref.data = me.copy()
head_ref.name = 'HeadRef'
bpy.context.collection.objects.link(head_ref)
head_ref.hide_render = True

def surf_y(x, z):
    """true skin surface at (x, z): ray from far in front toward +Y"""
    hit, loc, nor, idx = head_ref.ray_cast(Vector((x, -0.35, z)), Vector((0, 1, 0)))
    return loc.y if hit else None

# painted iris centre depth, measured on the intact head
eyes = {}
for side, nm in ((-1, 'L'), (1, 'R')):
    cx = side * EYE_X
    eyes[nm] = dict(side=side, x=cx, y=surf_y(cx, EYE_Z), z=EYE_Z)
    print(f"[eye {nm}] painted centre x={cx:+.4f} y={eyes[nm]['y']:+.5f} z={EYE_Z:.4f} (surface depth)")

# ---------------------------------------------------------------- cutter
def almond_loop(n=96):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        cx_, sy_ = math.cos(t), math.sin(t)
        b = B_UP if sy_ >= 0 else B_LO
        out.append((A_HALF * math.copysign(abs(cx_) ** (2.0 / EXP), cx_),
                    b * math.copysign(abs(sy_) ** (2.0 / EXP), sy_)))
    return out

def make_cutter(eye):
    profile = [(-0.0120, 1.000), (0.0004, 1.000), (0.0012, 0.990),
               (0.0030, 0.968), (0.0060, 0.905)]
    loop = almond_loop()
    bm = bmesh.new()
    rings = [[bm.verts.new(Vector((eye['x'] + x * sc, eye['y'] + d, eye['z'] + y * sc)))
              for (x, y) in loop] for d, sc in profile]
    n = len(loop)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new('cutter')
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new('cutter', m)
    bpy.context.collection.objects.link(ob)
    return ob

# ---------------------------------------------------------------- cut the head
if me.shape_keys:
    for k in list(me.shape_keys.key_blocks):
        head.shape_key_remove(k)

bm = bmesh.new()
bm.from_mesh(me)
for eye in eyes.values():
    sel = [e for e in bm.edges
           if all((v.co.x - eye['x']) ** 2 + (v.co.z - eye['z']) ** 2 < 0.0108 ** 2 for v in e.verts)]
    if sel:
        bmesh.ops.subdivide_edges(bm, edges=sel, cuts=1, use_grid_fill=True)
bm.to_mesh(me)
bm.free()
rep['head_verts_subdivided'] = len(me.vertices)

for eye in eyes.values():
    cut = make_cutter(eye)
    mod = head.modifiers.new('cut', 'BOOLEAN')
    mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', cut
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut, do_unlink=True)

bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()

rep['head_verts'], rep['head_tris'] = len(me.vertices), sum(len(p.vertices) - 2 for p in me.polygons)
bm = bmesh.new()
bm.from_mesh(me)
rep['head_non_manifold_edges'] = sum(1 for e in bm.edges if not e.is_manifold)
rep['head_boundary_edges'] = sum(1 for e in bm.edges if e.is_boundary)
bm.free()
print('[head] verts', rep['head_verts'], 'tris', rep['head_tris'],
      'non-manifold', rep['head_non_manifold_edges'], 'boundary', rep['head_boundary_edges'])

# ---------------------------------------------------------------- socket colour
# The boolean does not carry BYTE_COLOR corner data reliably, so the head's
# vertex colours are recomputed from the same paint function as build_head_v6
# (skin + blush + shadows). The painted eye is gone — that region is cut out.
import numpy as np
attr = me.color_attributes.get('Color') or me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')

def gauss(d, s):
    return np.exp(-0.5 * (d / s) ** 2)

def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)

def skin_colors(P):
    """P: (N,3) blender coords -> (N,3) rgb, same formula as build_head_v6."""
    x = P[:, 0]
    yh = P[:, 2]              # head height
    zh = -P[:, 1]             # head depth (front = +)
    front = (zh > 0.02).astype(float)
    cols = np.tile(np.array(SKIN), (len(P), 1))
    def blend(c, color, w):
        w = np.clip(w, 0, 1)[:, None]
        return c * (1 - w) + np.array(color) * w
    w = gauss(x, 0.006) * gauss(yh - 0.090, 0.016) * front
    cols = blend(cols, (1.0, 0.88, 0.78), w * 0.30)
    for s_ in (-1, 1):
        w = gauss(np.abs(x) - 0.022, 0.004) * gauss(yh - 0.058, 0.009) * front
        cols = cols * (1.0 - 0.06 * w[:, None])
    w = gauss(x, 0.009) * gauss(yh - 0.062, 0.004) * front
    cols = cols * (1.0 - 0.07 * w[:, None])
    w = gauss(x, 0.010) * gauss(yh - 0.038, 0.004) * front
    cols = cols * (1.0 - 0.05 * w[:, None])
    for s_ in (-1, 1):
        w = gauss(x - s_ * 0.048, 0.016) * gauss(yh - 0.082, 0.013) * front
        cols = blend(cols, (0.96, 0.68, 0.58), w * 0.30)
    return cols

def prism_scale(depth):
    prof = [(-0.0120, 1.000), (0.0004, 1.000), (0.0012, 0.990), (0.0030, 0.968), (0.0060, 0.905)]
    if depth <= prof[0][0]:
        return prof[0][1]
    for (d0, s0), (d1, s1) in zip(prof[:-1], prof[1:]):
        if d0 <= depth <= d1:
            t = (depth - d0) / (d1 - d0)
            return s0 + (s1 - s0) * t
    return prof[-1][1]

# socket faces (exact prism test)
socket = np.zeros(len(me.polygons), dtype=bool)
for i, poly in enumerate(me.polygons):
    c = poly.center
    e = min(eyes.values(), key=lambda q: abs(q['x'] - c.x))
    depth = c.y - e['y']
    if depth < 0.0003:
        continue
    sc = prism_scale(min(depth, 0.006))
    dx, dz = (c.x - e['x']) / sc, (c.z - e['z']) / sc
    bb = B_UP if dz >= 0 else B_LO
    socket[i] = (abs(dx) / A_HALF) ** EXP + (abs(dz) / bb) ** EXP <= 1.02

loop_v = np.array([me.vertices[l.vertex_index].co[:] for l in me.loops])
loop_cols = skin_colors(loop_v)
loop_socket = np.zeros(len(me.loops), dtype=bool)
for i, poly in enumerate(me.polygons):
    if socket[i]:
        for li in poly.loop_indices:
            loop_socket[li] = True
loop_cols[loop_socket] = np.array(DARK)
for li, c in enumerate(loop_cols):
    attr.data[li].color = (float(c[0]), float(c[1]), float(c[2]), 1.0)
rep['socket_faces'] = int(socket.sum())
rep['socket_loops'] = int(loop_socket.sum())

# ---------------------------------------------------------------- Smile shape key
# v10: the merged head carries no morph to transfer; the smile field is a
# pure function of position, so it is evaluated on the final mesh directly.
import sys
sys.path.insert(0, '/tmp/karma')
from smile_fn import smile_delta_fn
import numpy as _np
head.shape_key_add(name='Basis', from_mix=False)
sk_new = head.shape_key_add(name='Smile', from_mix=False)
_pos = _np.array([[v.co.x, v.co.y, v.co.z] for v in me.vertices])
_scale = 1.0
if _np.abs(_pos[:, 2]).max() > 1.0:      # mesh came in as millimetres
    _scale = 1000.0
    _pos = _pos * 0.001
_dlt = smile_delta_fn(_pos) * _scale
maxd = 0.0
for i, v in enumerate(me.vertices):
    sk_new.data[i].co = v.co + Vector((float(_dlt[i, 0]), float(_dlt[i, 1]), float(_dlt[i, 2])))
    maxd = max(maxd, float(_np.linalg.norm(_dlt[i])))
rep['smile_rebuilt_max_delta_mm'] = round(maxd * 1000, 3)

# ---------------------------------------------------------------- mesh helper
def new_mesh(name, verts, faces, colors):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for v in verts], [], faces)
    m.update()
    a = m.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    for poly in m.polygons:
        for li in poly.loop_indices:
            c = colors[m.loops[li].vertex_index]
            a.data[li].color = (c[0], c[1], c[2], 1.0)
    ob = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(ob)
    return ob

def sphere_dir(theta, phi):
    return Vector((math.sin(theta) * math.cos(phi), -math.cos(theta), math.sin(theta) * math.sin(phi)))

# ---------------------------------------------------------------- eyeballs
SEG, RING = 32, 12
for nm, eye in eyes.items():
    C = Vector((eye['x'], eye['y'] + BALL_DEPTH, eye['z']))
    verts, cols = [C + Vector((0, -BALL_R, 0))], [SCLERA]
    for r in range(1, RING):
        th = math.pi * r / RING
        for s in range(SEG):
            ph = 2 * math.pi * s / SEG
            verts.append(C + sphere_dir(th, ph) * BALL_R)
            rho = BALL_R * math.sin(th)
            if rho <= PUPIL_R:
                cols.append(PUPIL_C)
            elif rho <= IRIS_R - 0.0005:
                ang = math.atan2(math.sin(th) * math.sin(ph), math.sin(th) * math.cos(ph))
                streak = 0.84 + 0.16 * (0.5 + 0.5 * math.sin(19.0 * ang + 1.1)) * (0.55 + 0.45 * math.sin(8.0 * ang + 2.3))
                t = rho / IRIS_R
                base = [IRIS_C[i] * (0.55 + 0.65 * t) * streak for i in range(3)]
                cols.append(tuple(min(1.0, c) for c in base))
            elif rho <= IRIS_R + 0.0002:
                cols.append(LIMBUS)
            else:
                # sclera, shaded toward the lid (top) and the floor (bottom)
                up = math.sin(th) * math.sin(ph)      # +1 at the top of the ball
                k = max(0.0, up) ** 1.5 * 0.55 + max(0.0, -up) ** 2 * 0.25
                cols.append(tuple(SCLERA[i] * (1 - k) + SCLERA_SH[i] * k for i in range(3)))
    verts.append(C + Vector((0, BALL_R, 0)))
    cols.append(SCLERA_SH)
    back = len(verts) - 1
    faces = [(0, 1 + s, 1 + (s + 1) % SEG) for s in range(SEG)]
    for r in range(RING - 2):
        a0, b0 = 1 + r * SEG, 1 + (r + 1) * SEG
        for s in range(SEG):
            s2 = (s + 1) % SEG
            faces.append((a0 + s, b0 + s, b0 + s2, a0 + s2))
    a0 = 1 + (RING - 2) * SEG
    faces += [(a0 + s, back, a0 + (s + 1) % SEG) for s in range(SEG)]
    new_mesh(f'Eyeball{nm}', verts, faces, cols)

    # catchlight
    th, ph = math.radians(10.0), math.radians(160.0 if nm == 'R' else 20.0)
    axis = sphere_dir(th, ph)
    t1 = axis.cross(Vector((0, 0, 1))).normalized()
    t2 = axis.cross(t1).normalized()
    cc = C + axis * (BALL_R + 0.00035)
    cv = [cc] + [cc + (t1 * math.cos(2 * math.pi * i / 12) + t2 * math.sin(2 * math.pi * i / 12)) * 0.00065
                 for i in range(12)]
    cf = [(0, 1 + i, 1 + (i + 1) % 12) for i in range(12)]
    new_mesh(f'Catchlight{nm}', cv, cf, [(1.0, 1.0, 1.0)] * len(cv))

# ---------------------------------------------------------------- lids
def lid(nm, eye, upper=True, N=28):
    """Lid body: rows that follow the real skin surface. Thick at the margin,
    a crease valley above the upper lid, feathered into the skin outside."""
    if upper:
        offs = [0.0000, 0.0009, 0.0019, 0.0028, 0.0038, 0.0052]
        proud = [0.00110, 0.00090, 0.00050, 0.00010, 0.00070, 0.00010]
        thick = [0.00220, 0.00180, 0.00120, 0.00070, 0.00110, 0.00012]
        rowc = [LASH, LASH, SKIN, CREASE, SKIN, SKIN]
    else:
        offs = [-0.0002, 0.0008, 0.0018, 0.0030, 0.0045]
        proud = [0.00090, 0.00070, 0.00040, 0.00012, 0.00008]
        thick = [0.00180, 0.00140, 0.00090, 0.00040, 0.00012]
        rowc = [LASH_LO, LASH_LO, SKIN, SKIN, SKIN]
    sgn = 1 if upper else -1
    K = len(offs)
    verts, cols, faces, rows = [], [], [], []
    for i in range(N + 1):
        t = math.pi * i / N
        x = A_HALF * math.copysign(abs(math.cos(t)) ** (2.0 / EXP), math.cos(t))
        yv = (B_UP if upper else B_LO) * abs(math.sin(t)) ** (2.0 / EXP) * sgn
        p = Vector((eye['x'] + x, 0.0, eye['z'] + yv))
        rad = Vector((x, 0.0, yv)).normalized()
        row = []
        wsc = max(0.05, math.sin(t) ** 0.6)
        for k in range(K):
            q = p + rad * (offs[k] * wsc)
            sy = surf_y(q.x, q.z)
            sy = eye['y'] if sy is None else sy
            vi = len(verts)
            verts += [Vector((q.x, sy - proud[k], q.z)), Vector((q.x, sy + thick[k], q.z))]
            cols += [rowc[k], SKIN]
            row.append(vi)
        rows.append(row)
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(K - 1):
            faces.append((a[k], a[k + 1], b[k + 1], b[k]))
            faces.append((a[k] + 1, b[k] + 1, b[k + 1] + 1, a[k + 1] + 1))
        faces.append((a[0], b[0], b[0] + 1, a[0] + 1))
        faces.append((a[K - 1], a[K - 1] + 1, b[K - 1] + 1, b[K - 1]))
    for row in (rows[0], rows[-1]):
        for k in range(K - 1):
            faces.append((row[k], row[k] + 1, row[k + 1] + 1, row[k + 1]))
    return new_mesh(f'Lid{"Upper" if upper else "Lower"}{nm}', verts, faces, cols)

for nm, eye in eyes.items():
    lid(nm, eye, True)
    lid(nm, eye, False)

# ---------------------------------------------------------------- materials
SOLID = {'BrowL': BROW, 'BrowR': BROW, 'NostrilL': NOSTRIL, 'NostrilR': NOSTRIL,
         'Teeth': TEETH, 'MouthInterior': MOUTH_IN, 'EarL': SKIN, 'EarR': SKIN,
         'Neck': SKIN}

def mat_vcol(name, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Color'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.25
    return m

def mat_solid(name, rgb, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.25
    return m

m_v = mat_vcol('VCol', 0.85)
m_eye = mat_vcol('Eye', 0.18)
m_solids = {k: mat_solid('S_' + k, v) for k, v in SOLID.items()}

for ob in list(bpy.context.scene.objects):
    if ob.type != 'MESH' or ob is head_ref:
        continue
    ob.data.materials.clear()
    if ob.name.startswith(('Eyeball', 'Catchlight')):
        ob.data.materials.append(m_eye)
    elif ob.name in m_solids:
        ob.data.materials.append(m_solids[ob.name])
    else:
        ob.data.materials.append(m_v)
    for p in ob.data.polygons:
        p.use_smooth = True

# crisp rim: sharp edges above 35 degrees
bpy.context.view_layer.objects.active = head
head.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))

# ---------------------------------------------------------------- island cleanup
# keep only the largest connected shell of the Head; boolean debris goes
import bmesh as _bm
_me = head.data
_bmv = _bm.new()
_bmv.from_mesh(_me)
_bmv.verts.ensure_lookup_table()
_bmv.faces.ensure_lookup_table()
_parent = list(range(len(_bmv.verts)))
def _find(a):
    while _parent[a] != a:
        _parent[a] = _parent[_parent[a]]
        a = _parent[a]
    return a
for _f in _bmv.faces:
    _v0 = _f.verts[0].index
    for _v in _f.verts[1:]:
        _ra, _rb = _find(_v0), _find(_v.index)
        if _ra != _rb:
            _parent[_rb] = _ra
_counts = {}
for _f in _bmv.faces:
    _r = _find(_f.verts[0].index)
    _counts[_r] = _counts.get(_r, 0) + 1
_big = max(_counts, key=_counts.get)
_kill = [_f for _f in _bmv.faces if _find(_f.verts[0].index) != _big]
print('[islands] before', len(_counts), 'biggest', _counts[_big], 'faces removed', len(_kill))
_bm.ops.delete(_bmv, geom=_kill, context='FACES')
_bmv.to_mesh(_me)
_bmv.free()
_me.update()
rep['head_islands_before'] = len(_counts)
rep['head_islands_removed_faces'] = len(_kill)

# ---------------------------------------------------------------- save + export
bpy.data.objects.remove(head_ref, do_unlink=True)
# ---- restore the vertex colours by nearest source vertex
if SRC_COLS is not None:
    import mathutils as _mu
    _kd = _mu.kdtree.KDTree(len(SRC_POS))
    for _i, _co in enumerate(SRC_POS):
        _kd.insert(_co, _i)
    _kd.balance()
    for _a in list(me.color_attributes):
        if _a.name == SRC_COL_NAME:
            me.color_attributes.remove(_a)
            print('[colours] removed the stale attribute')
    _attr = me.color_attributes.new(name=SRC_COL_NAME, type='FLOAT_COLOR', domain='POINT')
    me.color_attributes.active_color = _attr
    _mev = me.vertices
    for _i, _v in enumerate(_mev):
        _hit = _kd.find(_v.co)
        _c = SRC_COLS[_hit[1]]
        _attr.data[_i].color = _c
    print('[colours] restored on', len(_mev), 'verts')

# ---- make sure the head material actually reads the vertex colours
if SRC_COLS is not None and me.materials:
    _mat = me.materials[0]
    _mat.use_nodes = True
    _nt = _mat.node_tree
    _nt.nodes.clear()
    _out = _nt.nodes.new('ShaderNodeOutputMaterial')
    _bsdf = _nt.nodes.new('ShaderNodeBsdfPrincipled')
    _vc = _nt.nodes.new('ShaderNodeAttribute')
    _vc.attribute_type = 'GEOMETRY'
    _vc.attribute_name = SRC_COL_NAME
    _nt.links.new(_vc.outputs['Color'], _bsdf.inputs['Base Color'])
    _nt.links.new(_bsdf.outputs['BSDF'], _out.inputs['Surface'])
    print('[colours] head material rewired to vertex colours:', SRC_COL_NAME)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'karma_head_eye_v10.blend'))
glb = os.path.join(OUT, 'karma_head_eye_v10.glb')
kw = dict(filepath=glb, export_format='GLB', export_morph=True, export_apply=False, export_yup=True)
try:
    bpy.ops.export_scene.gltf(**kw, export_vertex_color='MATERIAL')
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
print('[export]', glb, os.path.getsize(glb))

# ---------------------------------------------------------------- measurements
rep['parts'] = {}
for ob in sorted(bpy.context.scene.objects, key=lambda o: o.name):
    if ob.type != 'MESH':
        continue
    co = [v.co for v in ob.data.vertices]
    bb = [round((max(c[i] for c in co) - min(c[i] for c in co)) * 1000, 2) for i in range(3)]
    rep['parts'][ob.name] = dict(verts=len(ob.data.vertices),
                                 tris=sum(len(p.vertices) - 2 for p in ob.data.polygons),
                                 bbox_mm=bb)
rep['eyes'] = {k: dict(x=round(v['x'], 5), y=round(v['y'], 5), z=round(v['z'], 5)) for k, v in eyes.items()}
rep['opening_mm'] = dict(width=round(A_HALF * 2000, 2), height=round((B_UP + B_LO) * 1000, 2))
json.dump(rep, open(os.path.join(OUT, 'build_report.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in rep.items() if k != 'parts'}, indent=1))
