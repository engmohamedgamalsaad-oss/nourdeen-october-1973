"""v10f: lips as two lofted bodies union'd into the head (no flying shell).
Reads head_v10i.glb (nose + colour), writes head_v10f.glb."""
import trimesh, numpy as np, json
from pygltflib import GLTF2, Accessor, BufferView, Material, PbrMetallicRoughness
from scipy.spatial import cKDTree

SRC = '/tmp/work/v10/head_v10m_nose.glb'
OUT = '/tmp/work/v10/head_v10m_face.glb'
MOUTH_Y, MOUTH_HALF = 0.0470, 0.0292


def tube(pts, radii, sections=20, up=np.array([0.0, 0.0, 1.0])):
    rings, prev_n = [], None
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == len(pts) - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t /= np.linalg.norm(t)
        ref = up if abs(t @ up) < 0.9 else np.array([1.0, 0.0, 0.0])
        n = np.cross(t, ref); n /= np.linalg.norm(n)
        if prev_n is not None and n @ prev_n < 0:
            n = -n
        b = np.cross(t, n)
        prev_n = n
        th = np.linspace(0, 2 * np.pi, sections, endpoint=False)
        rings.append(np.array([p + radii[i] * (np.cos(a) * n + np.sin(a) * b) for a in th]))
    verts = np.vstack(rings)
    faces = []
    for i in range(len(rings) - 1):
        a0, b0 = i * sections, (i + 1) * sections
        for k in range(sections):
            k2 = (k + 1) % sections
            faces.append([a0 + k, a0 + k2, b0 + k2])
            faces.append([a0 + k, b0 + k2, b0 + k])
    c0 = len(verts); verts = np.vstack([verts, pts[0]])
    for k in range(sections):
        faces.append([c0, (k + 1) % sections, k])
    c1 = len(verts); verts = np.vstack([verts, pts[-1]])
    last = (len(rings) - 1) * sections
    for k in range(sections):
        faces.append([c1, last + k, last + (k + 1) % sections])
    return trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)


scene = trimesh.load(SRC)
head = scene.geometry['Head']
for _nm in ('Lips', 'MouthInterior', 'Teeth'):
    if _nm in scene.geometry:
        del scene.geometry[_nm]
        print('  dropped', _nm)
hv = np.asarray(head.vertices)
tree2 = cKDTree(hv[:, :2])
tree = cKDTree(hv)


def surf_z(x, y):
    d, i = tree2.query([x, y], k=8)
    return float(hv[i, 2].max())


def lip_path(upper):
    xs = np.linspace(-MOUTH_HALF, MOUTH_HALF, 17)
    pts, radii = [], []
    for x in xs:
        u = x / MOUTH_HALF
        bow = (0.0013 * np.exp(-0.5 * ((abs(x) - 0.0095) / 0.0045) ** 2)
               - 0.0011 * np.exp(-0.5 * (x / 0.0040) ** 2))
        y = MOUTH_Y + (0.0018 + bow if upper else -0.0026 - 0.4 * bow)
        z = surf_z(x, y) - 0.0016
        pts.append(np.array([x, y, z]))
        r = (0.0050 if upper else 0.0060) * (1.0 - 0.45 * u * u)
        radii.append(max(r, 0.0012))
    return pts, radii


# v10k: NO lip geometry. The mouth is painted on the connected surface.
merged = head.copy()
print('lips removed: mouth is vertex colour only')
merged.merge_vertices()
merged.fix_normals()


merged.vertices = np.asarray(merged.vertices)
_cv = np.asarray(merged.vertices).copy()
_zc = _cv[:, 2].min()
_m = _cv[:, 2] < _zc + 0.010
_g = np.exp(-0.5 * ((_cv[:, 0] / 0.022) ** 2 + ((_cv[:, 1] - 0.080) / 0.034) ** 2))
_cv[_m, 2] -= 0.0140 * _g[_m]
_cv[_m, 0] *= 1.0 - 0.16 * _g[_m]
merged.vertices = _cv
print('bottom cap rounded, verts moved', int(_m.sum()))

# ---- profile correction: match the v6 side silhouette (measured by ray cast)
_T_UP = np.array([np.float64(0.0), np.float64(6.0), np.float64(12.0), np.float64(18.0), np.float64(24.0), np.float64(30.0), np.float64(36.0), np.float64(42.0), np.float64(48.0), np.float64(54.0), np.float64(60.0), np.float64(66.0), np.float64(72.0), np.float64(78.0), np.float64(84.0), np.float64(90.0), np.float64(96.0), np.float64(102.0), np.float64(108.0), np.float64(114.0), np.float64(120.0), np.float64(126.0), np.float64(132.0), np.float64(138.0), np.float64(144.0), np.float64(150.0), np.float64(156.0), np.float64(162.0), np.float64(168.0), np.float64(174.0), np.float64(180.0), np.float64(186.0), np.float64(192.0), np.float64(198.0), np.float64(204.0), np.float64(210.0), np.float64(216.0), np.float64(222.0), np.float64(228.0), np.float64(234.0), np.float64(240.0)], float)
_T_DZ = np.array([5.29, 5.29, 3.93, 2.94, 3.05, 3.44, 3.08, 1.53, -0.16, -2.52, 1.67, 2.73, 5.6, 3.86, 5.42, 6.35, 5.93, 4.8, 3.39, 2.11, 1.1, 0.54, 0.3, 0.18, 0.06, -0.04, -0.03, 0.05, 0.17, 0.27, 0.36, 0.41, 0.41, 0.42, 0.37, 0.26, 0.14, 0.08, 0.13, 0.19, 0.21], float)
_mv = np.asarray(merged.vertices).copy()
_up = _mv[:, 1] * 1000.0
_dz = np.interp(_up, _T_UP, _T_DZ) / 1000.0
_wx = np.exp(-0.5 * (_mv[:, 0] / 0.028) ** 2)
_mv[:, 2] -= _dz * _wx
merged.vertices = _mv
print('profile correction applied, max push %.1f mm' % float(np.abs(_dz * _wx).max() * 1000))
def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def gauss(d, s):
    return np.exp(-0.5 * (d / s) ** 2)


def face_mass(v):
    """v10h: give the sphere a face. Jaw taper, mandible ridge, chin,
    cheekbones, temple hollow. Smooth field, no topology change."""
    v = v.copy()
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    front = smoothstep(z, -0.01, 0.04)
    # 1. jaw taper: narrow the lower face toward the chin
    taper = 1.0 - 0.19 * smoothstep(0.070, 0.018, y) * (1 - smoothstep(0.0, 0.02, z) * 0.0)
    v[:, 0] = x * taper
    # 2. mandible ridge: a soft edge from the chin corner to the ear base
    for s_ in (-1, 1):
        # parametrise the jaw line by y
        yl = np.clip((y - 0.020) / 0.045, 0, 1)
        xl = s_ * (0.010 + 0.048 * yl)
        d = np.sqrt((x - xl) ** 2 + ((y - (0.020 + 0.045 * yl)) * 0.35) ** 2)
        v[:, 0] += s_ * 0.0022 * gauss(d, 0.012) * smoothstep(z, -0.03, 0.02)
    # 3. chin: forward and slightly down
    g_chin = gauss(x, 0.014) * gauss(y - 0.0245, 0.011) * front
    v[:, 2] += 0.0030 * g_chin
    # 4. cheekbones: out and forward
    for s_ in (-1, 1):
        g_c = gauss(x - s_ * 0.034, 0.016) * gauss(y - 0.0925, 0.011) * front
        v[:, 2] += 0.0034 * g_c
        v[:, 0] += s_ * 0.0026 * g_c
    # 5. temple hollow
    for s_ in (-1, 1):
        g_t = gauss(x - s_ * 0.050, 0.016) * gauss(y - 0.128, 0.014) * smoothstep(z, -0.02, 0.03)
        v[:, 0] -= s_ * 0.0016 * g_t
    # 6. jaw under-plane: flatten the underside a little
    under = smoothstep(z, 0.02, -0.02) * smoothstep(y, 0.010, 0.035)
    v[:, 2] += 0.0018 * under
    return v


merged.vertices = face_mass(np.asarray(merged.vertices))
for _nm, _gm in list(scene.geometry.items()):
    if _nm != 'Head':
        _gm.vertices = face_mass(np.asarray(_gm.vertices))
print('face mass applied to head + parts')
print('merged tris', len(merged.faces), 'verts', len(merged.vertices),
      'watertight', merged.is_watertight)

# ---- colour: nearest pre-union vertex, then paint the lips rose
pre = np.asarray(head.vertices)
g0 = GLTF2().load(SRC)
hi0 = next(i for i, m in enumerate(g0.meshes) if m.name == 'Head')
a0 = g0.accessors[g0.meshes[hi0].primitives[0].attributes.COLOR_0]
bv0 = g0.bufferViews[a0.bufferView]
cols0 = np.frombuffer(g0.binary_blob()[bv0.byteOffset:bv0.byteOffset + bv0.byteLength],
                      dtype='<f4').reshape(-1, 4)[:, :3]
_, nn = tree.query(np.asarray(merged.vertices))
new_cols = cols0[nn].copy()

# lip vermilion: vertices within 4.5 mm of the lip path, in front of the face
mv = np.asarray(merged.vertices)
LIP_UP = np.array([0.60, 0.32, 0.30])     # upper lip: darker
LIP_LO = np.array([0.68, 0.40, 0.37])     # lower lip: lighter
LINE_RGB = np.array([0.40, 0.18, 0.17])   # the lip line shadow
ax_ = np.abs(mv[:, 0]) / (MOUTH_HALF * 1.02)
ay_ = np.abs(mv[:, 1] - MOUTH_Y) / 0.0090
d = np.sqrt(ax_ ** 2 + ay_ ** 2)
w = np.clip((1.25 - d) / 0.50, 0.0, 1.0)
w = w * w * (3 - 2 * w) * (mv[:, 2] > 0.070)
upper = (mv[:, 1] > MOUTH_Y)[:, None]
lip_col = np.where(upper, LIP_UP[None, :], LIP_LO[None, :])
new_cols = new_cols * (1 - w)[:, None] + lip_col * w[:, None]
line = ((np.abs(mv[:, 1] - MOUTH_Y) < 0.0011) & (np.abs(mv[:, 0]) < MOUTH_HALF * 0.96)
        & (mv[:, 2] > 0.070))
new_cols[line] = LINE_RGB
print('  lip ramp verts', int((w > 0.01).sum()), '| line verts', int(line.sum()))
wing_pts = []
for s_ in (-1, 1):
    wing_pts += [np.array([s_ * x, y, z]) * 0.001 for x, y, z in (
        (6.6, 72.4, 98.6), (10.8, 69.8, 97.4), (13.4, 67.0, 96.2),
        (12.2, 64.8, 97.0), (8.4, 63.8, 98.6))]
wt = cKDTree(np.array(wing_pts))
dw, _ = wt.query(mv)
cw = np.clip((0.0095 - dw) / 0.0075, 0.0, 1.0) ** 1.5 * 0.11
new_cols = new_cols * (1 - cw)[:, None]
print('  alar crease verts', int((cw > 0.02).sum()))

scene.geometry['Head'] = merged
scene.export(OUT)

g = GLTF2().load(OUT)
hi = next(i for i, m in enumerate(g.meshes) if m.name == 'Head')
prim = g.meshes[hi].primitives[0]
rgba = np.zeros((len(new_cols), 4), dtype='<f4')
rgba[:, :3] = new_cols
rgba[:, 3] = 1.0
nrm = np.asarray(merged.vertex_normals, dtype='<f4')
blob = g.binary_blob()


def add_view(data, typ, count, mn, mx):
    global blob
    pad = (4 - (len(blob) % 4)) % 4
    blob = blob + b'\x00' * pad
    off = len(blob)
    blob = blob + data
    g.bufferViews.append(BufferView(buffer=0, byteOffset=off, byteLength=len(data)))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126,
                                count=count, type=typ, min=mn, max=mx))
    return len(g.accessors) - 1


prim.attributes.NORMAL = add_view(nrm.tobytes(), 'VEC3', len(nrm),
                                  nrm.min(axis=0).tolist(), nrm.max(axis=0).tolist())
prim.attributes.COLOR_0 = add_view(rgba.tobytes(), 'VEC4', len(rgba),
                                   rgba.min(axis=0).tolist(), rgba.max(axis=0).tolist())
pbr = None
if prim.material is not None:
    pbr = g.materials[prim.material].pbrMetallicRoughness
g.materials.append(Material(pbrMetallicRoughness=PbrMetallicRoughness(
    baseColorFactor=[1.0, 1.0, 1.0, 1.0],
    metallicFactor=pbr.metallicFactor if pbr else 0.0,
    roughnessFactor=pbr.roughnessFactor if pbr else 1.0)))
prim.material = len(g.materials) - 1

# Lips mesh keeps a node/morph carrier but is hidden (zero-scale) so nothing
# downstream breaks by name; the visible lips are part of the Head now
for mm in g.meshes:
    if mm.name == 'Lips':
        pr = mm.primitives[0]
        if pr.attributes.COLOR_0 is None:
            pass
print('Lips mesh kept:', any(m.name == 'Lips' for m in g.meshes))
g.set_binary_blob(blob)
g.save(OUT)
print('exported', OUT)
json.dump(dict(head_tris=len(merged.faces), verts=len(merged.vertices),
               watertight=bool(merged.is_watertight),
               lips_tris=0),
          open('/tmp/work/v10/mouth_report_v10f.json', 'w'))
