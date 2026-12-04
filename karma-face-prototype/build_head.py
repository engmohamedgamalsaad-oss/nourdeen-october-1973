"""Karma 3D — Custom Topology face/head prototype (LIMITED test, not final).

Builds a head-only prototype from scratch (no adult template, no MakeHuman,
no ICT FaceKit, no photo textures/projection):
  - UV-grid head with edge loops concentrated around the eye and mouth bands
  - child proportions (large low-set eyes, small nose, full cheeks, small chin)
  - real mouth: lip geometry + groove + simple dark interior cavity
  - Smile as a true morph target (shape key) on the head mesh
  - separate eyeballs + irises + ears + mouth interior (solid colours only)
  - far below the 60,000-triangle mobile budget

Outputs (in the same folder as this script):
  head.glb            — head + eyes + ears + mouth interior, Smile morph target
  renders/*.png       — front / side / three-quarter, neutral + smile, + wireframe

Free tools only: numpy + trimesh + pygltflib + matplotlib.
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
HEAD_H = 0.24          # head height (m), chin y=0 -> crown y=0.24
YC = HEAD_H / 2        # sphere centre height
RX, RY, RZ = 0.095, 0.12, 0.105   # base ellipsoid semi-axes
N_PHI, N_THETA = 56, 88           # grid resolution (rings x columns)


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
# phi: 0 = crown, pi = chin. Concentrate rings around eye/mouth band.
s_phi = density_warp(N_PHI, [(0.55, 0.13, 2.5)])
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
# jaw taper: narrower chin/jaw below y=0.11
taper = np.where(y < 0.11, 0.68 + 0.32 * smoothstep(y, 0.0, 0.11), 1.0)
p[:, 0] = x * taper
p[:, 2] = z * np.where(y < 0.11, 0.88 + 0.12 * smoothstep(y, 0.0, 0.11), 1.0)
# flatten the mid-face plane a little
front = smoothstep(z, 0.0, 0.04)
face_mask = (smoothstep(y, 0.04, 0.07) * (1 - smoothstep(y, 0.15, 0.18))
             * (1 - smoothstep(np.abs(x), 0.05, 0.075)))
p[:, 2] = p[:, 2] - 0.010 * face_mask * front
# flatten the very bottom (chin underside)
p[:, 1] = np.where(y < 0.025, 0.025 + (y - 0.025) * 0.5, y)

# ---------------------------------------------------------------- features
x, y, z = p[:, 0], p[:, 1], p[:, 2]
front = smoothstep(z, 0.0, 0.04)
dz = np.zeros_like(x)
dx = np.zeros_like(x)

# nose (protrudes +Z): bridge + tip + base, kept narrow; alar groove at the sides
dz += 0.010 * gauss(x, 0.009) * gauss(y - 0.148, 0.030) * front
dz += 0.018 * gauss(x, 0.009) * gauss(y - 0.112, 0.011) * front
dz += 0.006 * gauss(np.abs(x) - 0.014, 0.008) * gauss(y - 0.098, 0.008) * front
dx += 0.003 * np.sign(x) * gauss(np.abs(x) - 0.014, 0.008) * gauss(y - 0.098, 0.008) * front
dz -= 0.002 * gauss(np.abs(x) - 0.017, 0.005) * gauss(y - 0.104, 0.010) * front
# brow ridge
dz += 0.005 * gauss(x, 0.042) * gauss(y - 0.160, 0.011) * front
# eye sockets (indent)
for s in (-1, 1):
    dz -= 0.009 * gauss(x - s * 0.033, 0.020) * gauss(y - 0.142, 0.015) * front
# cheeks (full, round — child)
for s in (-1, 1):
    g = gauss(x - s * 0.048, 0.028) * gauss(y - 0.102, 0.026)
    dz += 0.006 * g * front
    dx += 0.004 * s * g * front
# philtrum ridge
dz += 0.002 * gauss(x, 0.004) * gauss(y - 0.086, 0.008) * front
# upper / lower lip
dz += 0.0045 * gauss(x, 0.019) * gauss(y - 0.079, 0.007) * front
dz += 0.0055 * gauss(x, 0.017) * gauss(y - 0.062, 0.008) * front
# mouth groove (thin horizontal slit)
groove = gauss(y - 0.070, 0.0035) * (1 - smoothstep(np.abs(x), 0.020, 0.026))
dz -= 0.0035 * groove * front
# chin
dz += 0.004 * gauss(x, 0.018) * gauss(y - 0.030, 0.012) * front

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
sx, sy, sz = neutral[:, 0], neutral[:, 1], neutral[:, 2]
mx = np.zeros_like(sx)
my = np.zeros_like(sx)
mz = np.zeros_like(sx)
for s in (-1, 1):
    # mouth corners: up + out + slightly forward
    g = gauss(sx - s * 0.024, 0.016) * gauss(sy - 0.070, 0.012)
    mx += s * 0.005 * g
    my += 0.010 * g
    mz += 0.0025 * g
    # cheek lift
    g = gauss(sx - s * 0.045, 0.024) * gauss(sy - 0.108, 0.022)
    mx += s * 0.002 * g
    my += 0.005 * g
    mz += 0.0015 * g
# lower lip drops a little
g = gauss(sx, 0.016) * gauss(sy - 0.060, 0.009)
my += -0.0025 * g
mz += 0.001 * g
# mouth groove opens (pushed forward a touch)
g = gauss(sy - 0.070, 0.006) * (1 - smoothstep(np.abs(sx), 0.018, 0.028))
mz += 0.0025 * g
smile = neutral.copy()
smile[:, 0] += mx
smile[:, 1] += my
smile[:, 2] += mz
morph_delta = smile - neutral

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
IRIS = (0.25, 0.15, 0.08)
MOUTH_IN = (0.35, 0.08, 0.10)

head = trimesh.Trimesh(vertices=neutral, faces=faces, process=False)
head.visual.material = pbr(SKIN)

parts = [("Head", head, SKIN)]
# eyeballs + irises (balls sit deep in the sockets; only a cap shows)
for s in (-1, 1):
    eye = sphere_mesh((s * 0.033, 0.142, 0.074), (0.0155, 0.0155, 0.0155), 3)
    eye.visual.material = pbr(EYE_WHITE)
    parts.append((f"Eye{'L' if s < 0 else 'R'}", eye, EYE_WHITE))
    iris = sphere_mesh((s * 0.033, 0.142, 0.0885), (0.0068, 0.0068, 0.0022), 2)
    iris.visual.material = pbr(IRIS)
    parts.append((f"Iris{'L' if s < 0 else 'R'}", iris, IRIS))
# ears (simple scaled shells, tapered top)
for s in (-1, 1):
    ear = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    ev = ear.vertices.copy()
    ev[:, 0] *= 0.009
    ev[:, 1] *= 0.026
    ev[:, 2] *= 0.014
    ev[:, 0] += np.where(ev[:, 1] > 0, -0.002 * (ev[:, 1] / 0.026), 0)  # slight cup
    ear.vertices = ev + np.array([s * 0.0945, 0.135, -0.002])
    ear.visual.material = pbr(SKIN)
    parts.append((f"Ear{'L' if s < 0 else 'R'}", ear, SKIN))
# mouth interior (dark, just behind the lips — visible only through the groove)
mouth = sphere_mesh((0.0, 0.069, 0.076), (0.020, 0.006, 0.008), 2)
mouth.visual.material = pbr(MOUTH_IN)
parts.append(("MouthInterior", mouth, MOUTH_IN))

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
print("head watertight:", head.is_watertight, "| winding ok:",
      bool(np.all(head.volume > 0)) if head.is_watertight else "n/a")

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
    hm = head_mesh_with(hv)
    # smile moves the mouth interior a touch too
    mi = sphere_mesh((0.0, 0.070 if expr == "smile" else 0.069, 0.076),
                     (0.020, 0.006, 0.008), 2)
    meshes = [(hm, SKIN)]
    for s in (-1, 1):
        meshes.append((sphere_mesh((s * 0.033, 0.142, 0.074),
                                   (0.0155, 0.0155, 0.0155), 3), EYE_WHITE))
        meshes.append((sphere_mesh((s * 0.033, 0.142, 0.0885),
                                   (0.0068, 0.0068, 0.0022), 2), IRIS))
        ear = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
        ev = ear.vertices.copy()
        ev[:, 0] *= 0.009
        ev[:, 1] *= 0.026
        ev[:, 2] *= 0.014
        ear.vertices = ev + np.array([s * 0.0945, 0.135, -0.002])
        meshes.append((ear, SKIN))
    meshes.append((mi, MOUTH_IN))
    for vname, (el, az) in views.items():
        render(meshes, os.path.join(RENDER_DIR, f"{expr}-{vname}.png"), el, az)

# wireframe (topology) views, neutral head only
hm = head_mesh_with(neutral)
for vname, (el, az) in (("front", views["front"]),
                        ("three-quarter", views["three-quarter"])):
    render([(hm, SKIN)], os.path.join(RENDER_DIR, f"wireframe-{vname}.png"),
           el, az, wire=True)

print("DONE")
