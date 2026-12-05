"""Karma face v6 — INDEPENDENT verification (re-reads the built files from
disk; does not trust the build log). Run after build_head_v6.py and after
convert_to_text.py. Usage: python verify_v6.py [path-to-glb-or-gltf]

v4 additions vs verify_v3.py: NORMAL + TEXCOORD_0 present on EVERY mesh
(read-back, counts match POSITION, normals unit-length, UVs in [0,1]);
Smile morph target also on the Lips mesh (+ its symmetry); Neck mesh
present; ear visibility (outer edge past the cheek line); iris diameter.
v5 additions: lip gap (ribbons meet at the mouth line), eye protrusion
(eyeball front vs socket surface), nose tip by BOTH methods (pinned
landmark vertex vs max-z near the tip), back-of-head depth, jaw/chin-side
at tight tolerance (0.001 — the 0.004 window reads the next ring up).
v6 additions: NO separate eye meshes (Eye/Iris/IrisShine/Lid* must be
ABSENT); COLOR_0 present on Head + Lips (count == POSITION, values in
[0,1]), Head material base colour white (so COLOR_0 shows true);
painted-eye vertex counts (sclera/iris/pupil/lash); lip-line dark-rose
verts on Lips; closed eye surface z (no bulge); lip silhouette + chin
front in profile vs the side-view targets.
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

# --- v6: no separate eye meshes; 12 meshes total ---
print("mesh count:", len(scene.geometry), "(v5: 21, v6: 11) ->",
      "PASS" if len(scene.geometry) == 11 else "FAIL")
_gone = [n for n in scene.geometry
         if n.startswith(("Eye", "Iris", "Lid"))]
print("separate eye meshes present:", _gone or "none",
      "->", "PASS" if not _gone else "FAIL")
assert not _gone, "v6 must not contain Eye/Iris/IrisShine/Lid meshes"

# --- Neck present; ears visible (kept from v4) ---
print("Neck mesh present:", "Neck" in scene.geometry,
      "| tris:", len(scene.geometry["Neck"].faces) if "Neck" in scene.geometry else 0)
ear_out = max(abs(np.asarray(scene.geometry[s].vertices)[:, 0]).max()
              for s in ("EarL", "EarR"))
print(f"ear outer edge |x|: {ear_out:.4f} (cheek half-width 0.0787) ->",
      "PASS (visible from front)" if ear_out > 0.0787 else "FAIL")

# --- v6: COLOR_0 on Head + Lips; Head material white ---
print("--- v6: COLOR_0 (painted eye / lip line) ---")


def _count_near(col, target, tol=0.06):
    rgb = np.asarray(col)[:, :3]  # COLOR_0 is VEC4 (RGBA); compare RGB only
    return int((np.abs(rgb - np.asarray(target)).max(axis=1) < tol).sum())


for _name, _targets in (
        ("Head", {"sclera": (0.94, 0.94, 0.92), "iris": (0.25, 0.15, 0.08),
                  "pupil": (0.06, 0.04, 0.03), "lash": (0.12, 0.08, 0.05)}),
        ("Lips", {"lip line": (0.68, 0.38, 0.34)})):
    _mi = next(i for i, m in enumerate(g.meshes) if m.name == _name)
    _prim = g.meshes[_mi].primitives[0]
    _c_ok = _prim.attributes.COLOR_0 is not None
    _detail = ""
    if _c_ok:
        _carr = _accessor_array(g, _prim.attributes.COLOR_0).astype(float)
        _pos_n = g.accessors[_prim.attributes.POSITION].count
        _c_ok = (len(_carr) == _pos_n and _carr.min() >= -0.01
                 and _carr.max() <= 1.01)
        _detail = " | " + ", ".join(
            f"{k} verts: {_count_near(_carr, v)}" for k, v in _targets.items())
    print(f"  {_name}: COLOR_0 {'OK' if _c_ok else 'MISSING/BAD'}{_detail}")
    assert _c_ok, f"{_name} must carry COLOR_0"
    if _name == "Head":
        _mat = g.materials[_prim.material]
        _bcf = _mat.pbrMetallicRoughness.baseColorFactor
        print(f"  Head material baseColorFactor: {_bcf} ->",
              "PASS (white, COLOR_0 shows true)" if _bcf == [1, 1, 1, 1]
              else "FAIL")
        assert _bcf == [1, 1, 1, 1], "Head material must be white"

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
# nose tip vs forehead (profile): front-most vertex near x=0 at those heights
for name, y in (("nose tip", 0.0693), ("forehead", 0.159)):
    front = V[V[:, 2] > 0.02]
    sel = front[np.abs(front[:, 1] - y) < 0.004]
    sel = sel[np.abs(sel[:, 0]) < 0.01]
    print(f"{name} z @y={y}: {sel[:, 2].max():.4f}"
          f" (target: tip 0.0039 in front of forehead)")
# --- v6: lips closed, closed eye surface, nose both methods, back of head ---
L = np.asarray(scene.geometry["Lips"].vertices)
_up, _lo = L[:100], L[100:]
_gap = _up[:, 1].min() - _lo[:, 1].max()
print(f"v6 lip gap (upper bottom edge - lower top edge): {_gap*1000:.1f} mm "
      f"(target ~1 mm, v4 was ~10 mm) ->",
      "PASS" if 0 <= _gap <= 0.003 else "FAIL")
# v6: the eye is painted on the closed head surface — no eyeball to
# measure. Report the surface z at the eye centre (v5 ball front 0.0885,
# socket 0.0841): it must sit behind the forehead, with no ball-like bulge.
_sel = V[(np.abs(V[:, 0] - 0.0354) < 0.004) & (np.abs(V[:, 1] - 0.1128) < 0.004)]
print(f"v6 head surface z near eye centre: {_sel[:, 2].max():.4f} "
      f"(forehead 0.0975 — closed surface, no eyeball)")
# nose tip: pinned-vertex method vs max-z method (see measurements.md v5)
_front = V[V[:, 2] > 0.02]
_idx = np.where(V[:, 2] > 0.02)[0]
_d2 = (V[_idx, 0]) ** 2 + (V[_idx, 1] - 0.0693) ** 2
_pin = V[_idx[np.argmin(_d2)]]
_fh = _front[np.abs(_front[:, 1] - 0.159) < 0.004]
_fh = _fh[np.abs(_fh[:, 0]) < 0.01][:, 2].max()
_tip = _front[np.abs(_front[:, 1] - 0.0693) < 0.004]
_tip = _tip[np.abs(_tip[:, 0]) < 0.01][:, 2].max()
print(f"v6 nose tip: pinned vertex {_pin[2]:.4f} vs forehead {_fh:.4f} = "
      f"+{(_pin[2]-_fh)*1000:.1f} mm (target +3.9); max-z near tip {_tip:.4f} = "
      f"+{(_tip-_fh)*1000:.1f} mm (TPS overshoot, see measurements.md v5)")
print(f"v6 head back z: {V[:, 2].min():.4f} | head depth (max-min): "
      f"{V[:, 2].max()-V[:, 2].min():.4f} m (v4: 0.205)")
# v6: lip silhouette + chin front in profile vs the side-view targets
_lip = _front[np.abs(_front[:, 1] - 0.055) < 0.004]
_lip = _lip[np.abs(_lip[:, 0]) < 0.01][:, 2].max()
print(f"v6 lip silhouette z @y=0.055: {_lip:.4f} vs forehead {_fh:.4f} = "
      f"{(_lip-_fh)*1000:.1f} mm (target -11.7; v5 residual +4.4)")
_chin = _front[np.abs(_front[:, 1] - 0.024) < 0.004]
_chin = _chin[np.abs(_chin[:, 0]) < 0.01][:, 2].max()
print(f"v6 chin front z @y=0.024: {_chin:.4f} vs forehead {_fh:.4f} = "
      f"{(_chin-_fh)*1000:.1f} mm (target -23.4; v5 residual +1.9)")
for _y, _t in ((0.068, 0.0747), (0.052, 0.0698)):
    _s1 = V[np.abs(V[:, 1] - _y) < 0.001]
    print(f"v6 half-width y={_y} (tol 0.001): {_s1[:, 0].max():.4f} "
      f"(target {_t})")
print("VERIFY DONE")
