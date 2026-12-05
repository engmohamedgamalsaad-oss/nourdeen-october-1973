"""v10c: nose solid with lofted alar wings, union'd into the head, with
COLOR_0 transferred back from the pre-union head (nearest vertex)."""
import trimesh, numpy as np, json
from scipy.spatial import cKDTree

HEAD = '/tmp/work/v10/head.glb'          # clean v10 head, COLOR_0 intact
OUT = '/tmp/work/v10/head_v10m_nose.glb'

def ell(c, r, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1.0)
    m.vertices = m.vertices * np.array(r, float) + np.array(c, float)
    return m

def tube(pts, radii, sections=18):
    pts = [np.asarray(p, float) for p in pts]
    rings, frames = [], []
    up = np.array([0.0, 1.0, 0.0])
    prev_n = None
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
        rings.append(np.array([p + radii[i] * (np.cos(a) * n + np.sin(a) * b)
                               for a in th]))
    verts, faces = [], []
    for r in rings:
        verts.extend(r)
    for i in range(len(rings) - 1):
        a0 = i * sections
        b0 = (i + 1) * sections
        for k in range(sections):
            k2 = (k + 1) % sections
            faces.append([a0 + k, a0 + k2, b0 + k2])
            faces.append([a0 + k, b0 + k2, b0 + k])
    # caps
    c0 = len(verts); verts.append(pts[0])
    for k in range(sections):
        faces.append([c0, (k + 1) % sections, k])
    c1 = len(verts); verts.append(pts[-1])
    last = (len(rings) - 1) * sections
    for k in range(sections):
        faces.append([c1, last + k, last + (k + 1) % sections])
    return trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=False)

def cyl(p0, axis, r0, r1, length, sections=28):
    ax = np.asarray(axis, float); ax /= np.linalg.norm(ax)
    m = trimesh.creation.cylinder(radius=1.0, height=1.0, sections=sections)
    v = m.vertices.copy()
    t = v[:, 2] + 0.5
    rad = r0 + (r1 - r0) * t
    v[:, 0] *= rad; v[:, 1] *= rad; v[:, 2] = t * length
    z = np.array([0, 0, 1.0])
    c = np.cross(z, ax); s = np.linalg.norm(c)
    if s < 1e-9:
        R = np.eye(3) if ax[2] > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        c /= s
        K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
        ang = np.arccos(np.clip(z @ ax, -1, 1))
        R = np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * (K @ K)
    m.vertices = v @ R.T + np.asarray(p0, float)
    return m

M = 0.001
BRIDGE_Y, TIP_Y, BASE_Y = 0.1083, 0.0695, 0.06408

parts = [
    ell((0.0, 0.0905, 0.0995), (0.0072, 0.0235, 0.0082)),          # dorsum
    ell((0.0, TIP_Y + 0.0010, 0.0938), (0.0094, 0.0082, 0.0098)),  # tip
    ell((0.0, BASE_Y + 0.0015, 0.0975), (0.0034, 0.0062, 0.0062)), # columella
    ell((0.0, 0.1040, 0.0968), (0.0060, 0.0140, 0.0068)),          # up the face
]
nose = trimesh.boolean.union(parts, engine='manifold')
holes = []
for s in (-1, 1):
    p0 = np.array([s * 0.0112, BASE_Y - 0.0002, 0.0952])
    ax = np.array([s * 0.10, 0.52, -0.85]); ax /= np.linalg.norm(ax)
    holes.append(cyl(p0, ax, 0.0020, 0.0011, 0.0075))
nose = trimesh.boolean.difference([nose] + holes, engine='manifold')
print('nose tris', len(nose.faces), 'watertight', nose.is_watertight)

scene = trimesh.load(HEAD)
head = scene.geometry['Head']
tree = cKDTree(np.asarray(head.vertices))
merged = trimesh.boolean.union([head, nose], engine='manifold')
merged.merge_vertices()
merged.fix_normals()
# ---- alar wings: smooth field on the head surface itself (no primitives)
mv0 = np.asarray(merged.vertices).copy()
for s_ in (-1, 1):
    cx, cy, cz = s_ * 0.0112, 0.0655, 0.0962
    ex = (mv0[:, 0] - cx) / 0.0120
    ey = (mv0[:, 1] - cy) / 0.0130
    ez = (mv0[:, 2] - cz) / 0.0110
    w = np.exp(-0.5 * (ex ** 2 + ey ** 2 + ez ** 2))
    mv0[:, 0] += s_ * 0.0065 * w
    mv0[:, 1] += 0.0050 * w
    mv0[:, 2] -= 0.0010 * w
merged.vertices = mv0
merged.fix_normals()
print('alar field applied')
print('merged tris', len(merged.faces), 'verts', len(merged.vertices),
      'watertight', merged.is_watertight)

# ---- COLOR_0 transfer: nearest pre-union vertex colour
from pygltflib import GLTF2
g = GLTF2().load(HEAD)
hi = next(i for i, m in enumerate(g.meshes) if m.name == 'Head')
prim = g.meshes[hi].primitives[0]
acc = g.accessors[prim.attributes.COLOR_0]
bv = g.bufferViews[acc.bufferView]
blob = g.binary_blob()
raw = blob[bv.byteOffset + (acc.byteOffset or 0):][:acc.count * 16]
cols = np.frombuffer(raw, dtype='<f4').reshape(-1, 4)[:, :3]
print('pre-union colours', cols.shape, 'vs verts', len(head.vertices))
_, nn = tree.query(np.asarray(merged.vertices))
new_cols = cols[nn].copy()

# ---- darken the nostril cavity walls
for s in (-1, 1):
    p0 = np.array([s * 0.0112, BASE_Y - 0.0002, 0.0952])
    ax = np.array([s * 0.10, 0.52, -0.85]); ax /= np.linalg.norm(ax)
    d = merged.vertices - p0
    t = d @ ax
    radial = np.linalg.norm(d - np.outer(t, ax), axis=1)
    inside = (t > 0.0003) & (t < 0.0060) & (radial < 0.0022)
    new_cols[inside] = np.array([0.10, 0.035, 0.030])
    print(f'  cavity s={s:+d}: {int(inside.sum())} verts darkened')

scene.geometry['Head'] = merged
scene.export(OUT)

# ---- inject NORMAL + COLOR_0 + white material
from pygltflib import Accessor, BufferView, Material, PbrMetallicRoughness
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
# ---- Lips: its COLOR_0 is lost by the trimesh re-export; copy it back
# from the pre-union file (same mesh, same vertex order)
src = GLTF2().load(HEAD)
si = next(i for i, m in enumerate(src.meshes) if m.name == 'Lips')
sa = src.accessors[src.meshes[si].primitives[0].attributes.COLOR_0]
sbv = src.bufferViews[sa.bufferView]
sraw = src.binary_blob()[sbv.byteOffset:sbv.byteOffset + sbv.byteLength]
lips_rgba = np.frombuffer(sraw, dtype='<f4').reshape(-1, 4)
li = next(i for i, m in enumerate(g.meshes) if m.name == 'Lips')
lp = g.meshes[li].primitives[0]
lp.attributes.COLOR_0 = add_view(lips_rgba.tobytes(), 'VEC4', len(lips_rgba),
                                 lips_rgba.min(axis=0).tolist(),
                                 lips_rgba.max(axis=0).tolist())
print('  Lips COLOR_0 restored', len(lips_rgba), 'verts, mean rgb',
      np.round(lips_rgba[:, :3].mean(0), 3).tolist())

for mm_ in g.meshes:
    if mm_.name == 'MouthInterior':
        pr = mm_.primitives[0]
        if pr.material is not None:
            g.materials[pr.material].pbrMetallicRoughness.baseColorFactor = [
                0.58, 0.30, 0.30, 1.0]
            print('  MouthInterior material set')
g.set_binary_blob(blob)
g.save(OUT)
print('exported', OUT, '| NORMAL + COLOR_0 injected on Head')
json.dump(dict(merged_tris=len(merged.faces), watertight=bool(merged.is_watertight),
               nose_tris=len(nose.faces)), open('/tmp/work/v10/nose_report_v10c.json', 'w'))
