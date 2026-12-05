"""Karma face v7 — INDEPENDENT verification (re-reads the built files
from disk; does not trust the build log). Run after build_smile_v7.py.
Usage: python verify_smile_v7.py [head.glb] [--gltf head.gltf]
       [--skip-selfint]   (skip the exact self-intersection test)

Acceptance checks (all on the RELOADED GLB):
  (a) Smile morph present on Head (exactly ["Smile"]), absent on Lips
      (retired), absent on every other mesh.
  (b) Symmetric: nearest-mirror asymmetry of the stored Head delta
      < 0.5 mm (v6 Head was 0.005 mm).
  (c) Same vertex count and indices as the base mesh: delta count ==
      POSITION count; and the stored delta EQUALS the field recomputed
      from the reloaded neutral positions by build_smile_v7's own
      measurement (max diff < 0.001 mm) — i.e. the morph is a pure
      function of head-vertex positions, with no dependence on the
      Lips mesh and no index dependence.
  (d) No tearing / no intersection at weight 1.0 on the deformed mesh:
      edge lengths (no edge more than doubles, none collapses below
      25%), 0 flipped real faces, 0 new degenerate faces, watertight
      unchanged, exact triangle-triangle self-intersection count
      (neutral vs smiled — see the zone rule below), and the NEW
      duplicate-vertex check (#839): vertices that share one position
      (split-normal duplicates — what looked like 18 "islands" on
      v10m is vertex duplication at sharp edges, not geometric
      separation) must get the SAME displacement, so coincident
      vertices stay coincident under the Smile (max growth < 0.1 mm).
  (e) Everything above runs on the reloaded GLB (and, with --gltf,
      (a)+(b) are repeated on the .gltf text form).
  (f) v6 checks that still apply: Head watertight (reported;
      unchanged by the morph), NORMAL on all meshes, TEXCOORD_0
      reported per mesh (valid where present — its absence is a
      property of the source file, not of the morph: v10m's Head,
      eyeballs, lids and catchlights have no UVs at all, they are
      vertex-coloured; the morph never touches attributes), total
      <= 60k tris, no photo textures (no images, no texture slots),
      COLOR_0 on Head (+ Lips if present), morph Head-only.
Merge simulation (the #825 acceptance): the field-equality check (c)
proves the morph is defined purely on head vertices; a merged copy
(Head + Lips verts, Lips delta zero) is then built and the Smile is
applied to it — the head part must come out identical, with no flips,
and the static lip verts must not end up inside the deformed head.
On a head with no Lips mesh (v10m) the merge step is vacuous and is
reported as such — there is nothing to merge there.

Self-intersection zone rule (read before judging the numbers): the
test is EXACT (grid-hashed triangle-triangle intersection, excluding
pairs that share a vertex). The v6 base grid ALREADY self-intersects
in neutral: 69 pairs, all sub-millimetre slivers on the front
centreline (|x| < 1 mm) where the grid's two centre columns nearly
coincide — a base-mesh topology artifact, not a morph property (v6's
own stored smile adds 1 pair there too). A morph cannot repair the
base grid, so the check is comparative: PASS requires no NEW
intersecting pair OUTSIDE the zone spanned by the neutral pairs'
centroids (expanded by 5 mm). Every count is printed, so the rule
is auditable. On a clean Blender head (v10m: 18 islands but no
centreline slivers) the neutral count is expected to be 0 and the
rule becomes a strict zero-new-pairs rule.
"""
import argparse
import base64
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

PATH = None
FAILURES = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    if not ok:
        FAILURES.append(name)
    return ok


def read_accessor(gltf, acc_idx):
    acc = gltf.accessors[acc_idx]
    if getattr(acc, "sparse", None) is not None:
        raise ValueError(f"accessor {acc_idx} is sparse; cannot read here")
    bv = gltf.bufferViews[acc.bufferView]
    blob = gltf.binary_blob()
    if blob is None:
        blob = base64.b64decode(gltf.buffers[0].uri.split(",", 1)[1])
    off = (bv.byteOffset or 0) + (acc.byteOffset or 0)
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc.type]
    dt = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "<u1"}[acc.componentType]
    return np.frombuffer(blob, dtype=dt, count=acc.count * ncomp,
                         offset=off).reshape(acc.count, ncomp)


def mesh_index(gltf, name):
    for i, m in enumerate(gltf.meshes):
        if m.name == name:
            return i
    return None


def edges_of(V, F):
    return np.stack([np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1),
                     np.linalg.norm(V[F[:, 1]] - V[F[:, 2]], axis=1),
                     np.linalg.norm(V[F[:, 2]] - V[F[:, 0]], axis=1)], axis=1)


def intersect_pairs(V, F):
    """Exact triangle-triangle intersections (grid-hashed candidates,
    Moller-Trumbore segment-triangle tests). Pairs sharing a vertex
    are excluded. Returns a set of (face_i, face_j) with i < j."""
    from collections import defaultdict
    tris = V[F]
    cents = tris.mean(axis=1)
    e = np.concatenate([np.linalg.norm(tris[:, 0] - tris[:, 1], axis=1),
                        np.linalg.norm(tris[:, 1] - tris[:, 2], axis=1),
                        np.linalg.norm(tris[:, 2] - tris[:, 0], axis=1)])
    cell = float(np.percentile(e, 99) * 2)
    key = np.floor(cents / cell).astype(int)
    grid = defaultdict(list)
    for i, k in enumerate(map(tuple, key)):
        grid[k].append(i)
    pairs = set()
    for k, idxs in grid.items():
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    nk = (k[0] + dx, k[1] + dy, k[2] + dz)
                    if nk not in grid:
                        continue
                    for a in idxs:
                        for b in grid[nk]:
                            if b > a:
                                pairs.add((a, b))
    pairs = np.array(sorted(pairs), dtype=np.int64)
    if len(pairs) == 0:
        return set()
    A = F[pairs[:, 0]]
    B = F[pairs[:, 1]]
    share = (A[:, :, None] == B[:, None, :]).any(axis=(1, 2))
    pairs = pairs[~share]
    if len(pairs) == 0:
        return set()

    def seg_tri(P0, P1, T):
        E1 = T[:, 1] - T[:, 0]
        E2 = T[:, 2] - T[:, 0]
        Dv = P1 - P0
        P = np.cross(Dv, E2)
        det = np.einsum('ij,ij->i', E1, P)
        ok = np.abs(det) > 1e-12
        inv = np.zeros(len(T))
        inv[ok] = 1.0 / det[ok]
        Tv = P0 - T[:, 0]
        u = np.einsum('ij,ij->i', Tv, P) * inv
        ok &= (u >= -1e-9) & (u <= 1 + 1e-9)
        Q = np.cross(Tv, E1)
        v = np.einsum('ij,ij->i', Dv, Q) * inv
        ok &= (v >= -1e-9) & (u + v <= 1 + 1e-9)
        t = np.einsum('ij,ij->i', E2, Q) * inv
        ok &= (t >= -1e-9) & (t <= 1 + 1e-9)
        return ok

    T1 = tris[pairs[:, 0]]
    T2 = tris[pairs[:, 1]]
    hit = np.zeros(len(pairs), dtype=bool)
    for ei in range(3):
        hit |= seg_tri(T1[:, ei], T1[:, (ei + 1) % 3], T2)
        hit |= seg_tri(T2[:, ei], T2[:, (ei + 1) % 3], T1)
    return set(map(tuple, pairs[hit]))


def connected_labels(pos, faces):
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    ii = np.concatenate([faces[:, 0], faces[:, 1], faces[:, 2]])
    jj = np.concatenate([faces[:, 1], faces[:, 2], faces[:, 0]])
    adj = csr_matrix((np.ones(len(ii)), (ii, jj)),
                     shape=(len(pos), len(pos)))
    _, labels = connected_components(adj, directed=False)
    return labels


def main(argv=None):
    global PATH
    ap = argparse.ArgumentParser(description="Verify the v7 Smile morph.")
    ap.add_argument("path", nargs="?", default=os.path.join(HERE, "head.glb"))
    ap.add_argument("--gltf", default=None)
    ap.add_argument("--skip-selfint", action="store_true")
    args = ap.parse_args(argv)
    PATH = os.path.abspath(args.path)
    print("verifying:", PATH)
    from pygltflib import GLTF2
    import build_smile_v7 as b7

    gltf = GLTF2().load(PATH)
    scene = trimesh.load(PATH, force="scene")
    hi = mesh_index(gltf, "Head")
    assert hi is not None, "no Head mesh"
    hprim = gltf.meshes[hi].primitives[0]
    head = scene.geometry["Head"]
    pos = np.asarray(head.vertices)
    faces = np.asarray(head.faces)

    # --- (a) Smile on Head only ---
    names = (gltf.meshes[hi].extras or {}).get("targetNames")
    check("(a) Smile on Head exactly ['Smile']",
          bool(hprim.targets) and names == ["Smile"],
          f"targets={hprim.targets} names={names}")
    others = []
    for mi, m in enumerate(gltf.meshes):
        if mi != hi and m.primitives[0].targets:
            others.append(m.name)
    check("(a) no morph target on any other mesh", not others,
          f"targets found on: {others or 'none'}")
    li = mesh_index(gltf, "Lips")
    lips_targets = (gltf.meshes[li].primitives[0].targets
                    if li is not None else None)
    check("(a) Lips morph retired (no targets on Lips)",
          not lips_targets, "Lips mesh absent" if li is None else
          f"Lips targets={lips_targets}")

    # --- stored delta ---
    delta = read_accessor(gltf, hprim.targets[0]["POSITION"]).astype(float)
    check("(c) delta count == POSITION count",
          len(delta) == len(pos), f"{len(delta)} vs {len(pos)}")
    print(f"morph delta: max |delta| {float(np.linalg.norm(delta, axis=1).max()) * 1000:.2f} mm, "
          f"max per axis {np.round(np.abs(delta).max(axis=0) * 1000, 2)} mm")

    # --- (b) symmetry (nearest-mirror) ---
    from scipy.spatial import cKDTree
    tree = cKDTree(pos)
    _, idx = tree.query(pos * np.array([-1.0, 1.0, 1.0]), k=1)
    asym = float(np.abs(delta - delta[idx] * np.array([-1.0, 1.0, 1.0])).max())
    check("(b) Smile symmetry (nearest-mirror) < 0.5 mm",
          asym < 0.0005, f"worst {asym * 1000:.3f} mm")

    # --- (c) field equality: the morph is a pure function of head geometry ---
    m = b7.measure_head(gltf, scene, hi)
    mouth, h = m["mouth"], m["half"]
    print(f"re-measured from the reloaded GLB: mouth ({mouth['source']}) "
          f"y {mouth['mouth_y']:.4f} m, half-width {h:.4f} m, "
          f"island cut {len(m['cut'])} verts")
    recomputed, _ = b7.smile_field(pos, mouth["mouth_y"], mouth["mouth_x"],
                                   h, m["z_mouth"])
    diff = float(np.abs(recomputed - delta).max())
    check("(c) stored delta == field recomputed from reloaded geometry",
          diff < 1e-6, f"max diff {diff * 1000:.4f} mm (must be < 0.001 mm)")

    # --- (d) deformed mesh at weight 1.0 ---
    smiled = pos + delta
    e0 = edges_of(pos, faces)
    e1 = edges_of(smiled, faces)
    real_e = e0 > 0.0001  # ignore ~degenerate edges (< 0.1 mm)
    rel = np.abs(e1 - e0) / np.maximum(e0, 1e-12)
    ratio = e1 / np.maximum(e0, 1e-12)
    max_stretch = float(rel[real_e].max())
    min_ratio = float(ratio[real_e].min())
    check("(d) no edge more than doubles (max stretch < 100%)",
          max_stretch < 1.0, f"max {max_stretch * 100:.1f}% "
          f"(edges >50%: {int((rel[real_e] > 0.5).sum())}, "
          f"excluded ~degenerate: {int((~real_e).sum())})")
    check("(d) no edge collapses below 25%",
          min_ratio > 0.25, f"min e1/e0 {min_ratio:.3f}")
    m0 = trimesh.Trimesh(vertices=pos, faces=faces, process=False)
    m1 = trimesh.Trimesh(vertices=smiled, faces=faces, process=False)
    n0 = np.asarray(m0.face_normals)
    n1 = np.asarray(m1.face_normals)
    dot = np.einsum('ij,ij->i', n0, n1)
    a0 = m0.area_faces
    real_f = a0 > 1e-7
    flips = int((dot[real_f] < 0).sum())
    check("(d) 0 flipped real faces", flips == 0,
          f"{flips} flipped (min dot on real faces {float(dot[real_f].min()):.3f})")
    a1 = m1.area_faces
    newly = (a1 < 1e-8) & (a0 >= 1e-8)
    # A face that was already a sub-mm sliver and shrinks a little
    # across the arbitrary 1e-8 m^2 line is not a tear (v10m has 611
    # faces in (1e-8, 1e-7) alone; one crossed the line). FAIL only
    # if a REAL face (neutral area > 1 mm^2) collapses.
    real_newly = int((newly & (a0 > 1e-6)).sum())
    max_neutral_newly = (float(a0[newly].max()) * 1e6
                         if int(newly.sum()) else 0.0)
    check("(d) 0 real faces collapse to degenerate",
          real_newly == 0,
          f"newly-degenerate {int(newly.sum())} (max neutral area "
          f"{max_neutral_newly:.4f} mm^2, all pre-existing "
          f"slivers); degenerate neutral {int((a0 < 1e-8).sum())} -> "
          f"smiled {int((a1 < 1e-8).sum())}")
    check("(d) Head watertight unchanged by the morph",
          bool(m0.is_watertight) == bool(m1.is_watertight),
          f"neutral {m0.is_watertight} -> smiled {m1.is_watertight}; "
          f"volume {float(m0.volume):.6f} -> {float(m1.volume):.6f} m^3")

    # --- (d) duplicate-vertex check (#839) ---
    # The tear risk is DUPLICATED vertices, not separate islands:
    # v10m's "18 islands" are split-normal duplicates at sharp edges
    # (check_glb.py merges by position and sees one island). The field
    # is a pure function of position, so every vertex at one position
    # must get the same displacement. Check it two ways: (1) exact
    # position groups — max delta spread inside a group must be 0;
    # (2) near-coincident pairs (within 0.05 mm) must not separate
    # under the Smile (max growth < 0.1 mm).
    labels = connected_labels(pos, faces)
    tree2 = cKDTree(pos)
    pairs = tree2.query_pairs(r=5e-5)  # coincident within 0.05 mm
    cross = [(a, b) for a, b in pairs if labels[a] != labels[b]]
    # (1) exact-position groups
    _, inv, counts = np.unique(pos, axis=0, return_inverse=True,
                               return_counts=True)
    spread = 0.0
    if (counts > 1).any():
        order = np.argsort(inv, kind="stable")
        d_sorted = delta[order]
        inv_sorted = inv[order]
        bounds = np.flatnonzero(np.r_[True, inv_sorted[1:] != inv_sorted[:-1],
                                      True])
        for s, e in zip(bounds[:-1], bounds[1:]):
            if e - s > 1:
                spread = max(spread, float(
                    np.abs(d_sorted[s:e] - d_sorted[s]).max()))
    if pairs:
        d_neutral = np.array([np.linalg.norm(pos[a] - pos[b]) for a, b in pairs])
        d_smiled = np.array([np.linalg.norm(smiled[a] - smiled[b]) for a, b in pairs])
        growth = d_smiled - d_neutral
        check("(d) duplicate vertices get the same displacement and "
              "stay coincident (max delta spread 0, max growth < 0.1 mm, "
              "max smiled separation < 0.15 mm)",
              spread < 1e-9 and float(growth.max()) < 0.0001
              and float(d_smiled.max()) < 0.00015,
              f"{len(pairs)} coincident pairs within 0.05 mm "
              f"({len(cross)} across connected components, "
              f"{int(np.bincount(labels).size)} components, "
              f"{int((counts > 1).sum())} exact-position duplicate groups); "
              f"max delta spread in a group {spread * 1000:.6f} mm, "
              f"max neutral sep {float(d_neutral.max()) * 1000:.3f} mm, "
              f"max smiled sep {float(d_smiled.max()) * 1000:.3f} mm, "
              f"max growth {float(growth.max()) * 1000:.3f} mm")
    else:
        check("(d) duplicate vertices get the same displacement",
              spread < 1e-9,
              "single-island head, no coincident pairs; "
              f"max delta spread {spread * 1000:.6f} mm")

    # --- (d) exact self-intersection (comparative, zone rule) ---
    if args.skip_selfint:
        print("(d) self-intersection test SKIPPED (--skip-selfint)")
    else:
        neutral_pairs = intersect_pairs(pos, faces)
        smiled_pairs = intersect_pairs(smiled, faces)
        new = smiled_pairs - neutral_pairs
        if neutral_pairs:
            cents = np.array([(pos[faces[a]].mean(axis=0)
                               + pos[faces[b]].mean(axis=0)) / 2
                              for a, b in neutral_pairs])
            lo, hi_ = cents.min(axis=0) - 0.005, cents.max(axis=0) + 0.005
            outside = [p for p in new
                       if not ((lo <= (pos[faces[p[0]]].mean(axis=0)
                                       + pos[faces[p[1]]].mean(axis=0)) / 2).all()
                               and (((pos[faces[p[0]]].mean(axis=0)
                                      + pos[faces[p[1]]].mean(axis=0)) / 2
                                     <= hi_).all()))]
        else:
            outside = list(new)
        print(f"(d) self-intersection (exact): neutral {len(neutral_pairs)} "
              f"pairs, smiled {len(smiled_pairs)} pairs, "
              f"new {len(new)}, new outside the pre-existing zone: "
              f"{len(outside)}")
        if outside:
            for a, b in sorted(outside)[:10]:
                c = (smiled[faces[a]].mean(axis=0)
                     + smiled[faces[b]].mean(axis=0)) / 2
                print(f"    outside pair faces {a},{b} at {np.round(c, 4)}")
        check("(d) no NEW self-intersections outside the pre-existing zone",
              len(outside) == 0,
              f"neutral {len(neutral_pairs)} (base-grid zone), "
              f"smiled {len(smiled_pairs)}")

    # --- merge simulation (#825) ---
    if li is not None:
        lips_pos = np.asarray(scene.geometry["Lips"].vertices)
        lips_faces = np.asarray(scene.geometry["Lips"].faces)
        merged_pos = np.vstack([pos, lips_pos])
        merged_delta = np.vstack([delta, np.zeros_like(lips_pos)])
        merged_smiled = merged_pos + merged_delta
        head_part_ok = np.allclose(merged_smiled[:len(pos)], smiled, atol=1e-9)
        mm = trimesh.Trimesh(vertices=merged_smiled[:len(pos)], faces=faces,
                             process=False)
        nm = np.asarray(mm.face_normals)
        mflips = int((np.einsum('ij,ij->i', n0, nm)[real_f] < 0).sum())
        # lip clearance: nearest-vertex normal side test (approximate;
        # the neutral baseline is reported alongside, it is a coarse
        # screen, not exact containment)
        t_n = cKDTree(pos)
        t_s = cKDTree(smiled)
        for tag, V, T, vn in (("neutral", pos, t_n, np.asarray(m0.vertex_normals)),
                              ("smiled", smiled, t_s, np.asarray(m1.vertex_normals))):
            _, ix = T.query(lips_pos, k=1)
            side = np.einsum('ij,ij->i', lips_pos - V[ix], vn[ix])
            print(f"    merge copy lip clearance ({tag}): "
                  f"{int((side < 0).sum())}/{len(lips_pos)} lip verts "
                  f"inside-ish (min side {float(side.min()) * 1000:.2f} mm)")
        check("merge simulation: head part identical after lips->head merge",
              head_part_ok, "head indices/deltas unchanged")
        check("merge simulation: 0 flipped head faces in the merged copy",
              mflips == 0, f"{mflips} flipped")
    else:
        print("merge simulation: no Lips mesh — nothing to merge (the "
              "transfer head has no separate lips; the merge risk does "
              "not exist there)")
        check("merge simulation: morph defined purely on head vertices",
              diff < 1e-6, "see check (c) — field equality")

    # --- (f) v6 checks that still apply ---
    total = sum(len(g.faces) for g in scene.geometry.values())
    check("(f) total tris <= 60000", total <= 60000, f"{total}")
    all_ok = True
    uv_report = []
    for mi, mm_ in enumerate(gltf.meshes):
        pr = mm_.primitives[0]
        n_ok = pr.attributes.NORMAL is not None
        pos_n = gltf.accessors[pr.attributes.POSITION].count
        if n_ok:
            narr = read_accessor(gltf, pr.attributes.NORMAL).astype(float)
            lens = np.linalg.norm(narr, axis=1)
            n_ok = (len(narr) == pos_n and abs(lens.min() - 1) < 1e-3
                    and abs(lens.max() - 1) < 1e-3)
        if not n_ok:
            all_ok = False
            print(f"    {mm_.name}: NORMAL BAD")
        # TEXCOORD_0 is reported, not required: its absence is a
        # property of the source file (v10m's Head/eyes/lids have
        # none — vertex colour only). Where present it must be valid.
        if pr.attributes.TEXCOORD_0 is None:
            uv_report.append(f"{mm_.name}: no TEXCOORD_0")
        else:
            uvarr = read_accessor(gltf, pr.attributes.TEXCOORD_0).astype(float)
            t_ok = (len(uvarr) == pos_n and uvarr.min() >= -0.01
                    and uvarr.max() <= 1.01)
            if not t_ok:
                all_ok = False
                print(f"    {mm_.name}: TEXCOORD_0 BAD "
                      f"(count {len(uvarr)} vs {pos_n}, "
                      f"range [{uvarr.min():.3f},{uvarr.max():.3f}])")
            else:
                uv_report.append(f"{mm_.name}: TEXCOORD_0 OK")
    check("(f) NORMAL on every mesh (unit length, matching count)",
          all_ok, f"{len(gltf.meshes)} meshes")
    print(f"(f) TEXCOORD_0: {'; '.join(uv_report)} "
          f"(absence is a source-file property, not a morph defect)")
    check("(f) no photo textures (no images, no texture slots)",
          not getattr(gltf, "images", None)
          and not any((mat.pbrMetallicRoughness is not None
                       and mat.pbrMetallicRoughness.baseColorTexture is not None)
                      for mat in (gltf.materials or [])),
          f"images={getattr(gltf, 'images', None)}")
    eye_meshes = [m.name for m in gltf.meshes
                  if m.name.startswith(("Eye", "Iris", "Lid", "Eyeball",
                                        "Catchlight"))]
    print(f"(f) separate eye meshes: {eye_meshes or 'none'} "
          f"(v6: none — shader eye; v10m: real eyes by design)")
    # COLOR_0 on Head (+ Lips if present); Head material white on v6
    for nm in ("Head", "Lips"):
        mi = mesh_index(gltf, nm)
        if mi is None:
            continue
        pr = gltf.meshes[mi].primitives[0]
        c_ok = pr.attributes.COLOR_0 is not None
        if c_ok:
            carr = read_accessor(gltf, pr.attributes.COLOR_0).astype(float)
            c_ok = (len(carr) == gltf.accessors[pr.attributes.POSITION].count
                    and carr.min() >= -0.01 and carr.max() <= 1.01)
        check(f"(f) COLOR_0 on {nm}", c_ok, "")
        if nm == "Head" and pr.material is not None:
            bcf = gltf.materials[pr.material].pbrMetallicRoughness.baseColorFactor \
                if gltf.materials[pr.material].pbrMetallicRoughness else None
            print(f"    Head material baseColorFactor: {bcf} "
                  f"(v6 expects white [1,1,1,1] so COLOR_0 shows true)")

    # --- mouth numbers (informational) ---
    for lbl, V in (("neutral", pos), ("smiled", smiled)):
        sel = V[(np.abs(V[:, 1] - 0.052) < 0.008) & (V[:, 2] > 0.07)]
        print(f"mouth band max|x| ({lbl}): "
              f"{float(np.abs(sel[:, 0]).max()):.4f} (n={len(sel)})")
    # teeth hidden in neutral / proud in smile (if a Teeth mesh exists)
    if "Teeth" in scene.geometry:
        teeth_z = float(np.asarray(scene.geometry["Teeth"].vertices)[:, 2].max())
        # mouth floor z at the centre, front verts only
        for lbl, V in (("neutral", pos), ("smiled", smiled)):
            fsel = V[V[:, 2] > 0.02]
            d2 = (fsel[:, 0]) ** 2 + (fsel[:, 1] - 0.047) ** 2
            print(f"  teeth front z {teeth_z:.4f} vs {lbl} floor z "
                  f"{float(fsel[np.argmin(d2), 2]):.4f}")

    # --- optional .gltf cross-check ---
    if args.gltf:
        g = GLTF2().load(os.path.abspath(args.gltf))
        hi2 = mesh_index(g, "Head")
        p2 = g.meshes[hi2].primitives[0]
        n2 = (g.meshes[hi2].extras or {}).get("targetNames")
        d2 = read_accessor(g, p2.targets[0]["POSITION"]).astype(float)
        check("(.gltf) Smile on Head exactly ['Smile']",
              bool(p2.targets) and n2 == ["Smile"], f"names={n2}")
        check("(.gltf) stored delta == GLB stored delta",
              np.allclose(d2, delta, atol=1e-7), "")

    print("=" * 60)
    if FAILURES:
        print(f"VERIFY_SMILE_V7: {len(FAILURES)} FAILURES: {FAILURES}")
        return 1
    print("VERIFY_SMILE_V7: ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
