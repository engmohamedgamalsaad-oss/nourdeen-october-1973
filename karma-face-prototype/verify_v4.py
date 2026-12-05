"""Karma face v4 — INDEPENDENT verification (re-reads the built files from
disk; does not trust the build log). Run after build_head_v4.py and after
convert_to_text.py. Usage: python verify_v4.py [path-to-glb-or-gltf]

v4 additions vs verify_v3.py: NORMAL + TEXCOORD_0 present on EVERY mesh
(read-back, counts match POSITION, normals unit-length, UVs in [0,1]);
Smile morph target also on the Lips mesh (+ its symmetry); Neck mesh
present; ear visibility (outer edge past the cheek line); iris diameter.
"""
import sys

import numpy as np
import trimesh
from pygltflib import GLTF2

PATH = sys.argv[1] if len(sys.argv) > 1 else "head.glb"
print("verifying:", PATH)

# --- trimesh load: triangle counts, watertight, volume ---
scene = trimesh.load(PATH, force="scene")
total = 0
head = None
for name, geom in scene.geometry.items():
    total += len(geom.faces)
    print(f"  {name}: {len(geom.vertices)} verts, {len(geom.faces)} tris")
    if name == "Head":
        head = geom
print("TOTAL tris:", total, "(budget 60000) ->", "PASS" if total < 60000 else "FAIL")
print("head watertight:", head.is_watertight,
      "| volume:", round(float(head.volume), 6), "m^3 (positive = outward) ->",
      "PASS" if head.is_watertight and head.volume > 0 else "FAIL")

# --- pygltflib: morph target name + delta symmetry (nearest-mirror) ---
g = GLTF2().load(PATH)
hi = next(i for i, m in enumerate(g.meshes) if m.name == "Head")
prim = g.meshes[hi].primitives[0]
print("morph targets on read-back:", prim.targets)
print("targetNames extra:", g.meshes[hi].extras)
assert prim.targets and g.meshes[hi].extras.get("targetNames") == ["Smile"], \
    "morph target must be exactly ['Smile'] on Head"
print("morph name 'Smile' on Head: PASS")


def _accessor_array(gltf, acc_idx):
    import base64 as _b64
    acc = gltf.accessors[acc_idx]
    bv = gltf.bufferViews[acc.bufferView]
    blob = gltf.binary_blob()
    if blob is None:  # .gltf with embedded buffer
        uri = gltf.buffers[0].uri
        blob = _b64.b64decode(uri.split(",", 1)[1])
    off = (bv.byteOffset or 0) + (acc.byteOffset or 0)
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[acc.type]
    dt = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[acc.componentType]
    return np.frombuffer(blob, dtype=dt, count=acc.count * ncomp,
                         offset=off).reshape(acc.count, ncomp)


pos = _accessor_array(g, prim.attributes.POSITION).astype(float)
delta = _accessor_array(g, prim.targets[0]["POSITION"]).astype(float)
print("morph delta: count", len(delta), "max abs per axis:",
      np.round(np.abs(delta).max(axis=0), 5))
# nearest-mirror symmetry of the stored delta: for each vertex, the mirror
# partner is the vertex nearest to (-x, y, z); compare delta vs mirrored delta
from scipy.spatial import cKDTree
tree = cKDTree(pos)
mir = pos * np.array([-1.0, 1.0, 1.0])
_, idx = tree.query(mir, k=1)
partner_delta = delta[idx] * np.array([-1.0, 1.0, 1.0])
asym = np.abs(delta - partner_delta).max()
print(f"morph delta nearest-mirror asymmetry: worst {asym*1000:.3f} mm "
      f"over {len(delta)} vertices ->", "PASS" if asym < 0.0005 else "FAIL")

# --- v4: NORMAL + TEXCOORD_0 on EVERY mesh (read-back) ---
print("--- v4: NORMAL + TEXCOORD_0 ---")
all_ok = True
for mi, m in enumerate(g.meshes):
    prim = m.primitives[0]
    n_ok = prim.attributes.NORMAL is not None
    t_ok = prim.attributes.TEXCOORD_0 is not None
    pos_n = g.accessors[prim.attributes.POSITION].count
    detail = ""
    if n_ok:
        narr = _accessor_array(g, prim.attributes.NORMAL).astype(float)
        lens = np.linalg.norm(narr, axis=1)
        n_ok = (len(narr) == pos_n and abs(lens.min() - 1) < 1e-3
                and abs(lens.max() - 1) < 1e-3)
        detail += f" normal|.| [{lens.min():.3f},{lens.max():.3f}]"
    if t_ok:
        uvarr = _accessor_array(g, prim.attributes.TEXCOORD_0).astype(float)
        t_ok = (len(uvarr) == pos_n and uvarr.min() >= -0.01
                and uvarr.max() <= 1.01)
        detail += (f" uv range u[{uvarr[:, 0].min():.2f},{uvarr[:, 0].max():.2f}]"
                   f" v[{uvarr[:, 1].min():.2f},{uvarr[:, 1].max():.2f}]")
    ok = n_ok and t_ok
    all_ok = all_ok and ok
    print(f"  {m.name}: NORMAL {'OK' if n_ok else 'MISSING/BAD'} | "
          f"TEXCOORD_0 {'OK' if t_ok else 'MISSING/BAD'} |{detail}")
print("NORMAL + TEXCOORD_0 on every mesh ->", "PASS" if all_ok else "FAIL")
assert all_ok, "every mesh must carry NORMAL + TEXCOORD_0"

# --- v4: Smile morph also on the Lips mesh (+ symmetry) ---
li = next(i for i, m in enumerate(g.meshes) if m.name == "Lips")
lprim = g.meshes[li].primitives[0]
print("Lips morph targets on read-back:", lprim.targets)
print("Lips targetNames extra:", g.meshes[li].extras)
assert lprim.targets and g.meshes[li].extras.get("targetNames") == ["Smile"], \
    "morph target must be exactly ['Smile'] on Lips"
print("morph name 'Smile' on Lips: PASS")
lpos = _accessor_array(g, lprim.attributes.POSITION).astype(float)
ldelta = _accessor_array(g, lprim.targets[0]["POSITION"]).astype(float)
from scipy.spatial import cKDTree as _KD2
_tree2 = _KD2(lpos)
_mir2 = lpos * np.array([-1.0, 1.0, 1.0])
_, _idx2 = _tree2.query(_mir2, k=1)
_lasym = np.abs(ldelta - ldelta[_idx2] * np.array([-1.0, 1.0, 1.0])).max()
print(f"Lips morph delta nearest-mirror asymmetry: worst {_lasym*1000:.3f} mm "
      f"->", "PASS" if _lasym < 0.0005 else "FAIL")

# --- v4: Neck present; ears visible; iris diameter ---
print("Neck mesh present:", "Neck" in scene.geometry,
      "| tris:", len(scene.geometry["Neck"].faces) if "Neck" in scene.geometry else 0)
ear_out = max(abs(np.asarray(scene.geometry[s].vertices)[:, 0]).max()
              for s in ("EarL", "EarR"))
print(f"ear outer edge |x|: {ear_out:.4f} (cheek half-width 0.0787) ->",
      "PASS (visible from front)" if ear_out > 0.0787 else "FAIL")
iris_d = (np.asarray(scene.geometry["IrisL"].vertices)[:, 0].max()
          - np.asarray(scene.geometry["IrisL"].vertices)[:, 0].min())
print(f"iris diameter: {iris_d:.4f} (measured 0.0168, v4 target 0.0176)")

# --- measured ratios from the reloaded GLB head mesh ---
V = np.asarray(head.vertices)


def half_width_at(y_target, tol=0.004):
    sel = V[np.abs(V[:, 1] - y_target) < tol]
    return sel[:, 0].max() if len(sel) else float("nan")


cheek = half_width_at(0.098)
jaw = half_width_at(0.068)
chin_side = half_width_at(0.052)
print(f"cheek half-width @y=0.098: {cheek:.4f} (target 0.0787)")
print(f"jaw half-width @y=0.068: {jaw:.4f} (target 0.0747)")
print(f"face width/height: {2*cheek/0.185:.3f} (target 0.850)")
print(f"jaw/cheek: {jaw/cheek:.3f} (target 0.949)")
print(f"chin-side half-width @y=0.052: {chin_side:.4f} (target 0.0698)")
# eye positions from the EyeL/EyeR mesh centroids
for side in ("EyeL", "EyeR"):
    c = np.asarray(scene.geometry[side].vertices).mean(axis=0)
    print(f"{side} centroid: x={c[0]:+.4f} y={c[1]:.4f} z={c[2]:.4f} "
          f"(target |x| 0.0354, y 0.1128)")
# nose tip vs forehead (profile): front-most vertex near x=0 at those heights
for name, y in (("nose tip", 0.0693), ("forehead", 0.159)):
    front = V[V[:, 2] > 0.02]
    sel = front[np.abs(front[:, 1] - y) < 0.004]
    sel = sel[np.abs(sel[:, 0]) < 0.01]
    print(f"{name} z @y={y}: {sel[:, 2].max():.4f}"
          f" (target: tip 0.0039 in front of forehead)")
print("VERIFY DONE")
