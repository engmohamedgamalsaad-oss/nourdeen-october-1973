"""Karma 3D — Custom Topology face/head prototype, v2 (face iteration toward
the reference). LIMITED test, not final.

v2 changes vs v1 (driven by measured reference ratios in measurements.md):
  - vertical layout re-mapped to the reference: eyes at y=0.107 (v1: 0.142),
    mouth at y=0.038 with only 0.030 m to the chin (v1: 0.070 / 0.045+),
    eye centres at +/-0.0397 (v1: +/-0.033), jaw barely narrower than the
    cheekbones (ratio 0.978, v1 taper 0.68)
  - rounder, fuller cheeks + wide jowl (child face, not adult taper)
  - eyelids: upper-lid + lower-lid shell meshes over the eyeballs (v1: none)
  - eyebrows: arched brow strips (dark brown)
  - nose: smaller, with nostril depressions + dark nostril discs
  - lips fuller; smile WIDER/STRONGER/SYMMETRIC (corners +/-0.0349 m, up
    0.012 m) with a real mouth opening: the smile morph recesses the mouth
    floor so the upper-teeth band + dark interior behind it become visible
  - morph target still named exactly "Smile" on the Head mesh

Builds from scratch (no adult template, no MakeHuman, no ICT FaceKit, no
photo textures/projection). Solid colours only. Free tools only:
numpy + trimesh + pygltflib + matplotlib (+ PIL for the comparison images).

Outputs (in the same folder as this script):
  head.glb            — head + eyes + lids + brows + ears + nostrils + teeth
                        + mouth interior, Smile morph target
  renders/*.png       — front / side / three-quarter, neutral + smile,
                        + wireframes, + reference-vs-render comparisons
"""
import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_GLB = os.path.join(HERE, "head.glb")
RENDER_DIR = os.path.join(HERE, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

# ---------------------------------------------------------------- parameters
# All positions from measurements.md (reference ratios, face height 0.185 m,
# chin y=0.008, hairline y=0.193, 1 reference unit = 0.000979 m).
HEAD_H = 0.24          # head height (m), chin y=0 -> crown y=0.24
YC = HEAD_H / 2        # sphere centre height
RX, RY, RZ = 0.089, 0.12, 0.105   # base ellipsoid semi-axes (RX from cheek width)
N_PHI, N_THETA = 56, 88           # grid resolution (rings x columns)

EYE_X, EYE_Y = 0.0397, 0.107      # eye centres (spacing/face-width = 0.444)
EYE_R, IRIS_R = 0.019, 0.0082     # eyeball / iris radii (eye width 0.0373 m)
BROW_Y = 0.131                    # brow line
NOSE_TIP_Y, NOSE_BASE_Y = 0.067, 0.055
NOSTRIL_X, NOSTRIL_Y = 0.010, 0.052
MOUTH_Y = 0.038                   # neutral mouth line
MOUTH_HALF = 0.0275               # neutral mouth half-width
SMILE_HALF, SMILE_CORNER_Y = 0.0349, 0.044  # smile corners (width ratio 0.389)


def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def gauss(d, s):
    return np.exp(-0.5 * (d / s) ** 2)


def density_warp(n, bumps):
    """n sample positions in [0,1], concentrated around `bumps` = [(c, w, amp)]."""
    xs = np.linspace(0.0, 1.0, 20001)
    d = np.ones_like(xs)
    for c, w, amp in bumps:
        d = d + amp * np.exp(-0.5 * ((xs - c) / w) ** 2)
    cdf = np.cumsum(d)
    cdf /= cdf[-1]
    u = (np.arange(n) + 0.5) / n
    return np.interp(u, cdf, xs)


# ---------------------------------------------------------------- head grid
# phi: 0 = crown, pi = chin. Concentrate rings at brow / eye / nose / mouth /
# chin bands (s = phi/pi for each feature height).
s_phi = density_warp(N_PHI, [(0.534, 0.09, 2.2),
                             (0.646, 0.06, 1.0), (0.740, 0.07, 1.8),
                             (0.805, 0.05, 0.8)])
phi = s_phi * np.pi
# theta: -pi..pi, 0 = front (+Z). Concentrate columns at the face and ears.
s_th = density_warp(N_THETA, [(0.5, 0.10, 2.0), (0.25, 0.08, 0.8),
                              (0.75, 0.08, 0.8)])
theta = (s_th - 0.5) * 2 * np.pi   # -pi..pi, 0 = front

verts = []
# top pole (crown)
verts.append([0.0, YC + RY, 0.0])
ring_start = []
for j, ph in enumerate(phi):
    ring_start.append(len(verts))
    for th in theta:
        d = np.array([np.sin(ph) * np.sin(th), np.cos(ph), np.sin(ph) * np.cos(th)])
        verts.append([d[0] * RX, YC + d[1] * RY, d[2] * RZ])
# bottom pole (chin underside, tucked slightly in)
verts.append([0.0, 0.006, -0.008])
verts = np.array(verts, dtype=float)
n_ring = len(phi)
top_pole = 0
bot_pole = len(verts) - 1

faces = []
# top fan
for i in range(N_THETA):
    a = ring_start[0] + i
    b = ring_start[0] + (i + 1) % N_THETA
    faces.append([top_pole, b, a])
# quads between rings
for j in range(n_ring - 1):
    r0, r1 = ring_start[j], ring_start[j + 1]
    for i in range(N_THETA):
        i2 = (i + 1) % N_THETA
        faces.append([r0 + i, r0 + i2, r1 + i2])
        faces.append([r0 + i, r1 + i2, r1 + i])
# bottom fan
for i in range(N_THETA):
    a = ring_start[-1] + i
    b = ring_start[-1] + (i + 1) % N_THETA
    faces.append([bot_pole, a, b])
faces = np.array(faces, dtype=np.int64)

# ---------------------------------------------------------------- base shaping
p = verts.copy()
x, y, z = p[:, 0], p[:, 1], p[:, 2]
# jaw taper: GENTLE — reference jaw/cheek width = 0.978, so the lower face
# stays almost as wide as the cheekbones (v1 tapered to 0.68: adult jaw).
taper = np.where(y < 0.11, 0.96 + 0.04 * smoothstep(y, 0.02, 0.11), 1.0)
taper = np.where(y < 0.02, taper * (0.85 + 0.15 * smoothstep(y, 0.0, 0.02)), taper)
p[:, 0] = x * taper
p[:, 2] = z * np.where(y < 0.11, 0.94 + 0.06 * smoothstep(y, 0.0, 0.11), 1.0)
# wide lower face: the reference jaw is almost as wide as the cheekbones
# (ratio 0.978), while the base ellipsoid narrows fast toward the chin.
# Scale x up in the lower face, fading out above the cheekbones. (A lateral
# dx * front mask cannot do this: front = 0 at the silhouette, z ~ 0.)
wide = (0.05 + 0.36 * (1 - smoothstep(y, 0.030, 0.075))
        * (1 - smoothstep(y, 0.10, 0.17)))
p[:, 0] = p[:, 0] * (1 + wide)
# flatten the mid-face plane a little (forehead / cheek plane)
front = smoothstep(z, 0.0, 0.04)
face_mask = (smoothstep(y, 0.05, 0.08) * (1 - smoothstep(y, 0.14, 0.17))
             * (1 - smoothstep(np.abs(x), 0.05, 0.075)))
p[:, 2] = p[:, 2] - 0.008 * face_mask * front
# flatten the very bottom (chin underside)
p[:, 1] = np.where(y < 0.025, 0.025 + (y - 0.025) * 0.5, y)

# ---------------------------------------------------------------- features
x, y, z = p[:, 0], p[:, 1], p[:, 2]
front = smoothstep(z, 0.0, 0.04)
dz = np.zeros_like(x)
dx = np.zeros_like(x)

# nose (small, per reference): bridge + tip + base; alar groove at the sides
dz += 0.008 * gauss(x, 0.010) * gauss(y - 0.105, 0.035) * front
dz += 0.018 * gauss(x, 0.009) * gauss(y - NOSE_TIP_Y, 0.010) * front
dz += 0.005 * gauss(np.abs(x) - 0.013, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dx += 0.002 * np.sign(x) * gauss(np.abs(x) - 0.013, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dz -= 0.002 * gauss(np.abs(x) - 0.016, 0.004) * gauss(y - 0.058, 0.009) * front
# nostril depressions (dark discs sit in these, see helper meshes)
for s in (-1, 1):
    dz -= 0.004 * gauss(x - s * NOSTRIL_X, 0.004) * gauss(y - NOSTRIL_Y, 0.004) * front
# brow ridge (kept low so it never pokes through the brow strip)
dz += 0.0025 * gauss(x, 0.045) * gauss(y - BROW_Y, 0.010) * front
# eye sockets (indent) — wide-set, low (reference eye line)
for s in (-1, 1):
    dz -= 0.007 * gauss(x - s * EYE_X, 0.021) * gauss(y - EYE_Y, 0.016) * front
# cheeks (full, round — child). Lateral dx uses a side mask, NOT the front
# mask: the silhouette (z ~ 0) is where width is decided.
side = smoothstep(z, -0.03, 0.01)
for s in (-1, 1):
    g = gauss(x - s * 0.052, 0.030) * gauss(y - 0.085, 0.028)
    dz += 0.007 * g * front
    dx += 0.003 * s * g * side
# philtrum ridge
dz += 0.002 * gauss(x, 0.004) * gauss(y - 0.049, 0.007) * front
# upper / lower lip (fuller than v1)
dz += 0.005 * gauss(x, 0.020) * gauss(y - 0.046, 0.006) * front
dz += 0.006 * gauss(x, 0.018) * gauss(y - 0.031, 0.007) * front
# mouth groove (thin horizontal slit)
groove = gauss(y - MOUTH_Y, 0.003) * (1 - smoothstep(np.abs(x), MOUTH_HALF - 0.003, MOUTH_HALF + 0.003))
dz -= 0.003 * groove * front
# chin (small)
dz += 0.003 * gauss(x, 0.016) * gauss(y - 0.020, 0.010) * front

neutral = p.copy()
neutral[:, 0] += dx
neutral[:, 2] += dz

# fix winding: signed volume must be positive (outward normals)
def signed_volume(v, f):
    v0, v1, v2 = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2))) / 6.0


if signed_volume(neutral, faces) < 0:
    faces = faces[:, ::-1]
    print("winding flipped (signed volume was negative)")
print("signed volume:", signed_volume(neutral, faces))

# ---------------------------------------------------------------- smile morph
# Symmetric BY CONSTRUCTION: every term is an even function of x (gaussians
# in |x| or matched +/-s pairs with identical magnitudes). Verified
# numerically below via the mirror-index check.
sx, sy, sz = neutral[:, 0], neutral[:, 1], neutral[:, 2]
mx = np.zeros_like(sx)
my = np.zeros_like(sx)
mz = np.zeros_like(sx)
for s in (-1, 1):
    # mouth corners: up + out + slightly forward (wide smile, ratio 0.389)
    g = gauss(sx - s * MOUTH_HALF, 0.014) * gauss(sy - MOUTH_Y, 0.011)
    mx += s * (SMILE_HALF - MOUTH_HALF) * g
    my += (SMILE_CORNER_Y - MOUTH_Y) * g
    mz += 0.002 * g
    # cheek lift
    g = gauss(sx - s * 0.050, 0.024) * gauss(sy - 0.088, 0.022)
    mx += s * 0.002 * g
    my += 0.006 * g
    mz += 0.002 * g
# upper lip rises (clear of the teeth band), lower lip drops (lips part)
g = gauss(sx, 0.020) * gauss(sy - 0.046, 0.007)
my += 0.008 * g
mz += 0.001 * g
g = gauss(sx, 0.018) * gauss(sy - 0.031, 0.008)
my += -0.005 * g
mz += 0.001 * g
# mouth OPENS: the mouth floor recesses so the teeth + dark interior placed
# just behind the neutral groove floor become visible. Lip bands are
# excluded so the lips themselves stay proud.
recess = (0.013 * gauss(sy - MOUTH_Y, 0.008)
          * (1 - smoothstep(np.abs(sx), 0.022, 0.028))  # keep corners proud
          * (1 - 0.6 * gauss(sy - 0.046, 0.004))
          * (1 - 0.6 * gauss(sy - 0.031, 0.004)))
mz -= recess
smile = neutral.copy()
smile[:, 0] += mx
smile[:, 1] += my
smile[:, 2] += mz
morph_delta = smile - neutral

# --- symmetry verification (mirror index: ring vertex (j, i) mirrors to
# (j, N_THETA-1-i) because the theta warp is symmetric about 0.5) ---
def mirror_asymmetry(delta):
    worst = 0.0
    for j in range(n_ring):
        r = ring_start[j]
        d = delta[r:r + N_THETA]
        dm = d[::-1].copy()          # mirror partner of vertex i is N-1-i
        dm[:, 0] *= -1               # x-component flips under mirroring
        worst = max(worst, np.abs(d - dm).max())
    # poles: x = 0, so dx must be ~0
    worst = max(worst, abs(delta[top_pole, 0]), abs(delta[bot_pole, 0]))
    return worst


# (neutral mesh symmetry uses positions, not deltas: mirror x of positions)
pos_asym = 0.0
for j in range(n_ring):
    r = ring_start[j]
    v = neutral[r:r + N_THETA]
    vm = v[::-1].copy()
    vm[:, 0] *= -1
    pos_asym = max(pos_asym, np.abs(v - vm).max())
print("neutral mesh mirror asymmetry (max abs, m):", pos_asym)
print("smile morph mirror asymmetry (max abs, m):", mirror_asymmetry(morph_delta))
# corner displacement check: left vs right mouth-corner vertices
for s in (-1, 1):
    i = np.argmin((sx - s * MOUTH_HALF) ** 2 + (sy - MOUTH_Y) ** 2
                  + (sz - 0.075) ** 2)
    print(f"  smile corner displacement s={s:+d}:",
          np.round(morph_delta[i], 5), "at", np.round(neutral[i], 4))

# ---------------------------------------------------------------- helper meshes
def sphere_mesh(center, radii, subdiv=3):
    m = trimesh.creation.icosphere(subdivisions=subdiv, radius=1.0)
    m.vertices = m.vertices * np.array(radii) + np.array(center)
    return m


def pbr(rgb):
    return trimesh.visual.material.PBRMaterial(
        baseColorFactor=[rgb[0], rgb[1], rgb[2], 1.0])


SKIN = (0.96, 0.78, 0.66)
EYE_WHITE = (0.96, 0.96, 0.94)
IRIS = (0.25, 0.15, 0.08)          # dark brown
BROW = (0.20, 0.12, 0.07)          # dark brown
NOSTRIL = (0.15, 0.06, 0.05)
TEETH = (0.95, 0.95, 0.93)
MOUTH_IN = (0.35, 0.08, 0.10)

# --- surface z lookups on the neutral mesh (for placing teeth/nostrils/brows)
# FRONT vertices only: a plain (x, y) nearest search can return a BACK vertex
# (same x, y, negative z) and sink a part inside the head.
def surface_z_at(tx, ty):
    front = neutral[:, 2] > 0.02
    idx = np.where(front)[0]
    d2 = (neutral[idx, 0] - tx) ** 2 + (neutral[idx, 1] - ty) ** 2
    return neutral[idx[np.argmin(d2)], 2]


# teeth sit just behind the neutral mouth-groove floor; the smile recess
# (0.013 m) exposes them. Interior sits just behind the teeth. Both are
# kept >= ~2 mm behind the neutral surface so the painter's-algorithm
# render cannot leak them into the neutral view.
FLOOR_Z = surface_z_at(0.0, MOUTH_Y)
TEETH_Z = FLOOR_Z - 0.0030
print("mouth groove floor z (neutral):", round(FLOOR_Z, 4),
      "| teeth front z:", round(TEETH_Z, 4))


def lid_shell(eye_center, radius, upper=True):
    """Partial-sphere shell over the eyeball: upper lid (rim just above the
    iris top) or lower lid (thin crescent). Open shell, skin coloured."""
    ball = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    v = ball.vertices * radius + np.array(eye_center)
    d = ball.vertices  # unit directions from the eye centre
    if upper:
        keep = (d[:, 1] > 0.30) & (d[:, 2] > 0.0)
    else:
        keep = (d[:, 1] < -0.40) & (d[:, 2] > 0.15)
    f = ball.faces
    ok = keep[f].all(axis=1)
    return trimesh.Trimesh(vertices=v, faces=f[ok], process=False)


def brow_strip(s):
    """Arched brow: thin solid ribbon following the brow line, sitting on
    the face surface. Inner end +/-0.017 m, outer end +/-0.057 m, peak arch
    +0.0035 m. Dark brown."""
    n = 25
    t = np.linspace(0.0, 1.0, n)
    cx = s * (0.017 + (0.057 - 0.017) * t)
    cy = BROW_Y + 0.0015 + (0.1285 - 0.1325) * t + 0.0035 * np.sin(np.pi * t)
    cz = np.array([surface_z_at(x, y) + 0.0020 for x, y in zip(cx, cy)])
    w = 0.0045 * (1 - 0.5 * t) * (0.7 + 0.3 * np.sin(np.pi * t))
    th = 0.003
    # 4 verts per station: top-front, bottom-front, top-back, bottom-back
    verts = []
    for i in range(n):
        verts.append([cx[i], cy[i] + w[i] / 2, cz[i] + th / 2])
        verts.append([cx[i], cy[i] - w[i] / 2, cz[i] + th / 2])
        verts.append([cx[i], cy[i] + w[i] / 2, cz[i] - th / 2])
        verts.append([cx[i], cy[i] - w[i] / 2, cz[i] - th / 2])
    verts = np.array(verts, dtype=float)
    quads = []
    for i in range(n - 1):
        a, b = 4 * i, 4 * (i + 1)
        # front (0,1), back (2,3), top (0,2), bottom (1,3)
        quads += [(a + 0, a + 1, b + 1), (a + 0, b + 1, b + 0)]
        quads += [(a + 2, b + 2, b + 3), (a + 2, b + 3, a + 3)]
        quads += [(a + 0, b + 0, b + 2), (a + 0, b + 2, a + 2)]
        quads += [(a + 1, a + 3, b + 3), (a + 1, b + 3, b + 1)]
    # end caps
    quads += [(0, 2, 3), (0, 3, 1)]
    e = 4 * (n - 1)
    quads += [(e + 0, e + 1, e + 3), (e + 0, e + 3, e + 2)]
    return trimesh.Trimesh(vertices=verts, faces=np.array(quads), process=False)


def teeth_patch():
    """Upper-teeth band: curved patch, top edge under the upper lip, bottom
    edge following the smile curve. Double-sided (faces duplicated reversed)
    so it reads from the front in the GLB."""
    nx, ny = 17, 4
    xs = np.linspace(-0.024, 0.024, nx)
    verts, faces = [], []
    for j in range(ny):
        v = j / (ny - 1)
        for x in xs:
            u = x / 0.024
            y_top = 0.0445 - 0.0020 * u * u
            y_bot = 0.0365 + 0.0040 * u * u
            y = y_bot + (y_top - y_bot) * v
            z = TEETH_Z - 0.0035 * u * u
            verts.append([x, y, z])
    verts = np.array(verts, dtype=float)
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b = j * nx + i, j * nx + i + 1
            c, d = (j + 1) * nx + i, (j + 1) * nx + i + 1
            faces.append([a, b, d])
            faces.append([a, d, c])
    faces = np.array(faces, dtype=np.int64)
    faces = np.vstack([faces, faces[:, ::-1]])  # double-sided
    return trimesh.Trimesh(vertices=verts, faces=faces, process=False)


def build_parts(head_verts):
    """All meshes for one expression (head_verts = neutral or smile).
    Used identically for the GLB export and the renders."""
    head = trimesh.Trimesh(vertices=head_verts, faces=faces, process=False)
    head.visual.material = pbr(SKIN)
    parts = [("Head", head, SKIN)]
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        c = (s * EYE_X, EYE_Y, 0.077)
        eye = sphere_mesh(c, (EYE_R, EYE_R, EYE_R), 3)
        eye.visual.material = pbr(EYE_WHITE)
        parts.append((f"Eye{side}", eye, EYE_WHITE))
        iris = sphere_mesh((s * EYE_X, EYE_Y, 0.0950), (IRIS_R, IRIS_R, 0.0022), 2)
        iris.visual.material = pbr(IRIS)
        parts.append((f"Iris{side}", iris, IRIS))
        lid_u = lid_shell(c, 0.020, upper=True)
        lid_u.visual.material = pbr(SKIN)
        parts.append((f"LidUpper{side}", lid_u, SKIN))
        lid_l = lid_shell(c, 0.020, upper=False)
        lid_l.visual.material = pbr(SKIN)
        parts.append((f"LidLower{side}", lid_l, SKIN))
        brow = brow_strip(s)
        brow.visual.material = pbr(BROW)
        parts.append((f"Brow{side}", brow, BROW))
        ear = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
        ev = ear.vertices.copy()
        ev[:, 0] *= 0.008
        ev[:, 1] *= 0.022
        ev[:, 2] *= 0.012
        ev[:, 0] += np.where(ev[:, 1] > 0, -0.002 * (ev[:, 1] / 0.022), 0)
        ear.vertices = ev + np.array([s * 0.090, 0.115, -0.002])
        ear.visual.material = pbr(SKIN)
        parts.append((f"Ear{side}", ear, SKIN))
        nz = surface_z_at(s * NOSTRIL_X, NOSTRIL_Y) - 0.0008
        nos = sphere_mesh((s * NOSTRIL_X, NOSTRIL_Y, nz),
                          (0.0035, 0.0028, 0.0018), 1)
        nos.visual.material = pbr(NOSTRIL)
        parts.append((f"Nostril{side}", nos, NOSTRIL))
    teeth = teeth_patch()
    teeth.visual.material = pbr(TEETH)
    parts.append(("Teeth", teeth, TEETH))
    mouth = sphere_mesh((0.0, 0.0355, TEETH_Z - 0.008),
                        (0.019, 0.0045, 0.005), 2)
    mouth.visual.material = pbr(MOUTH_IN)
    parts.append(("MouthInterior", mouth, MOUTH_IN))
    return parts


parts = build_parts(neutral)

# ---------------------------------------------------------------- export GLB
scene = trimesh.Scene()
for name, mesh, _ in parts:
    mesh.metadata["name"] = name
    scene.add_geometry(mesh, geom_name=name)
scene.export(OUT_GLB, file_type="glb")
print("exported", OUT_GLB)

# inject the Smile morph target into the Head primitive with pygltflib
from pygltflib import GLTF2, Accessor, BufferView

gltf = GLTF2().load(OUT_GLB)
head_idx = next(i for i, m in enumerate(gltf.meshes) if m.name == "Head")
prim = gltf.meshes[head_idx].primitives[0]
blob = gltf.binary_blob()
new_off = len(blob)
pad = (4 - (new_off % 4)) % 4
blob = blob + b"\x00" * pad
new_off += pad
delta_bytes = morph_delta.astype("<f4").tobytes()
gltf.bufferViews.append(BufferView(buffer=0, byteOffset=new_off,
                                   byteLength=len(delta_bytes)))
gltf.accessors.append(Accessor(
    bufferView=len(gltf.bufferViews) - 1, componentType=5126,
    count=len(morph_delta), type="VEC3",
    min=morph_delta.min(axis=0).tolist(),
    max=morph_delta.max(axis=0).tolist()))
prim.targets = [{"POSITION": len(gltf.accessors) - 1}]
gltf.meshes[head_idx].extras = {"targetNames": ["Smile"]}
gltf.set_binary_blob(blob + delta_bytes)
gltf.save(OUT_GLB)
print("morph target 'Smile' injected")

# ---------------------------------------------------------------- validation
g2 = GLTF2().load(OUT_GLB)
p2 = g2.meshes[head_idx].primitives[0]
print("morph targets on read-back:", p2.targets)
total_tris = 0
for name, mesh, _ in parts:
    mesh.vertex_normals  # compute smooth normals
    total_tris += len(mesh.faces)
    print(f"  {name}: {len(mesh.vertices)} verts, {len(mesh.faces)} tris")
print("TOTAL tris:", total_tris, "(budget 60000)")
print("head bounds min:", neutral.min(axis=0), "max:", neutral.max(axis=0))
print("morph delta max abs:", np.abs(morph_delta).max(axis=0))
print("head watertight:", parts[0][1].is_watertight, "| winding ok:",
      bool(np.all(parts[0][1].volume > 0)) if parts[0][1].is_watertight else "n/a")


def half_width_at(verts_, y_target, tol=0.004):
    sel = verts_[np.abs(verts_[:, 1] - y_target) < tol]
    return sel[:, 0].max() if len(sel) else float("nan")


print("measured cheek half-width at y=0.082 (target 0.0896):",
      round(half_width_at(neutral, 0.082), 4))
print("measured jaw half-width at y=0.038 (target 0.0876):",
      round(half_width_at(neutral, 0.038), 4))
print("measured face width/height:",
      round(2 * half_width_at(neutral, 0.082) / 0.185, 3), "(target 0.968)")
print("measured jaw/cheek:",
      round(half_width_at(neutral, 0.038) / half_width_at(neutral, 0.082), 3),
      "(target 0.978)")
# teeth visibility: neutral must hide them, smile must show them
smile_floor = surface_z_at(0.0, MOUTH_Y)  # neutral floor (smile floor is lower)
# smile floor at mouth centre: recompute from the smile mesh (front only)
_f = smile[:, 2] > 0.02
_fi = np.where(_f)[0]
d2 = (smile[_fi, 0]) ** 2 + (smile[_fi, 1] - MOUTH_Y) ** 2
smile_floor_z = smile[_fi[np.argmin(d2)], 2]
print("teeth front z:", round(TEETH_Z, 4),
      "| neutral floor z:", round(FLOOR_Z, 4),
      "| smile floor z:", round(smile_floor_z, 4),
      "| teeth hidden in neutral:", bool(TEETH_Z < FLOOR_Z),
      "| teeth proud in smile:", bool(TEETH_Z > smile_floor_z))

# ---------------------------------------------------------------- renders
LIGHT = np.array([0.4, 0.75, 0.6])  # in matplotlib coords (x, y=head-Z, z=head-Y)
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def shade_color(base, normal):
    d = np.clip(np.dot(normal, LIGHT), 0.0, 1.0)
    f = 0.62 + 0.38 * d
    return tuple(min(1.0, c * f) for c in base)


def render(meshes, path, elev, azim, wire=False):
    # Merge all parts into ONE mesh so matplotlib's per-triangle depth sort
    # works across parts (separate collections hide the eyes behind the head).
    all_v, all_f, all_c = [], [], []
    offset = 0
    for mesh, base in meshes:
        v = mesh.vertices
        f = mesh.faces + offset
        offset += len(v)
        all_v.append(v)
        all_f.append(f)
        if not wire:
            fn = mesh.face_normals[:, [0, 2, 1]]  # to matplotlib coords
            all_c.append(np.array([shade_color(base, n) for n in fn]))
    V = np.vstack(all_v)
    F = np.vstack(all_f)
    tris = V[F][:, :, [0, 2, 1]]  # matplotlib 3D uses Z as up; head uses Y
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(111, projection="3d")
    if wire:
        pc = Poly3DCollection(tris, facecolor="none", edgecolor=(0.2, 0.2, 0.2),
                              linewidths=0.25)
    else:
        cols = [tuple(c) for c in np.vstack(all_c)]
        pc = Poly3DCollection(tris, facecolor=cols, edgecolor="none")
    ax.add_collection3d(pc)
    ax.set_xlim(-0.13, 0.13)
    ax.set_ylim(-0.13, 0.13)
    ax.set_zlim(-0.02, 0.26)
    ax.set_box_aspect((1, 1, 1.15))
    ax.view_init(elev=elev, azim=azim)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(path, dpi=140)
    plt.close(fig)
    print("rendered", path)


def head_mesh_with(verts_):
    m = trimesh.Trimesh(vertices=verts_, faces=faces, process=False)
    m.vertex_normals
    return m


views = {"front": (5, 90), "side": (5, 0), "three-quarter": (12, 45)}
# matplotlib: after the Y/Z swap, head-front (+Z) is matplotlib +Y, so the
# front view needs the camera on +Y (azim 90); side view from +X (azim 0).
for expr, hv in (("neutral", neutral), ("smile", smile)):
    pm = build_parts(hv)
    meshes = [(m, c) for _, m, c in pm]
    for vname, (el, az) in views.items():
        render(meshes, os.path.join(RENDER_DIR, f"{expr}-{vname}.png"), el, az)

# wireframe (topology) views, neutral head only
hm = head_mesh_with(neutral)
for vname, (el, az) in (("front", views["front"]),
                        ("three-quarter", views["three-quarter"])):
    render([(hm, SKIN)], os.path.join(RENDER_DIR, f"wireframe-{vname}.png"),
           el, az, wire=True)

# ---------------------------------------------------------------- comparisons
# Reference face crop (left) vs front render, tight-cropped to the face
# (right), same panel size, labelled. Built with PIL.
from PIL import Image, ImageDraw

REF = "/home/hatch/workspace/user/files/grok_image_1793818452434_0_0_lbwr.jpg"
ref_im = Image.open(REF).convert("RGB")
W, H = ref_im.size  # 1236 x 1272; grounding coords are 0-1000
# face crop in 0-1000 coords: x 395..620, y 85..300 (hairline -> chin)
ref_crop = ref_im.crop((int(395 / 1000 * W), int(85 / 1000 * H),
                        int(620 / 1000 * W), int(300 / 1000 * H)))


def tight_crop(path):
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(int)
    mask = (arr.sum(axis=2) < 720)  # non-white pixels = the head
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    pad = int(0.06 * max(y1 - y0, x1 - x0))
    return im.crop((max(0, x0 - pad), max(0, y0 - pad),
                    min(im.width, x1 + pad), min(im.height, y1 + pad)))


def fit_panel(im, size=420):
    """Resize preserving aspect, centre on a white square panel."""
    im2 = im.copy()
    im2.thumbnail((size, size), Image.LANCZOS)
    panel = Image.new("RGB", (size, size), "white")
    panel.paste(im2, ((size - im2.width) // 2, (size - im2.height) // 2))
    return panel


def make_comparison(render_path, out_path, label_right):
    left = fit_panel(ref_crop)
    right = fit_panel(tight_crop(render_path))
    canvas = Image.new("RGB", (840, 470), "white")
    canvas.paste(left, (0, 40))
    canvas.paste(right, (420, 40))
    d = ImageDraw.Draw(canvas)
    d.text((10, 10), "Reference (face crop)", fill="black")
    d.text((430, 10), label_right, fill="black")
    d.line([(420, 40), (420, 460)], fill=(200, 200, 200), width=2)
    canvas.save(out_path)
    print("comparison written", out_path)


make_comparison(os.path.join(RENDER_DIR, "smile-front.png"),
                os.path.join(RENDER_DIR, "comparison-smile-front.png"),
                "v2 — smile render (front)")
make_comparison(os.path.join(RENDER_DIR, "neutral-front.png"),
                os.path.join(RENDER_DIR, "comparison-neutral-front.png"),
                "v2 — neutral render (front)")

print("DONE")
