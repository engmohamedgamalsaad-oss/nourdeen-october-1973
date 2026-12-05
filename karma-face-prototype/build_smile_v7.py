"""Karma 3D — Smile morph v7: a SCRIPT, not a manual edit (room #831).

Why a script: the head is still moving (v10f -> v10i -> v10j -> v10m, the
closed face; transfer target is v10m when Insta 5 sends its path + commit).
Vertex count AND order will change in the next round, so ANY shape key
built on the current indices would break. This script takes a head GLB
path as input and produces the Smile morph from the geometry it finds
there, so it re-runs on any new version with one command and the work is
never redone:

    python build_smile_v7.py [--glb HEAD.glb] [--out OUT.glb] [--no-render]

What it does (all location-based, NO hard-coded vertex indices anywhere):
  1. Loads the GLB, finds the mesh named "Head".
  2. Cuts the stray-island FIRST (connected components; a component whose
     centroid sits far from the main shell — e.g. v10f's 380-vert island
     at x +/-13.4 m — is dropped from MEASUREMENT only; the mesh data is
     never modified). The bbox is then read from the mesh at RUNTIME
     (room #834: no fixed bbox numbers in any script — the approved
     v10f bbox numbers are reference only, in measurements.md, and this
     script never uses them).
  3. Measures the mouth from the mesh itself, in order:
       (A) a separate Lips mesh, if present (v6): its centroid is the
           mouth centre, its |x| extent the neutral half-width;
       (B) dark-rose lip-line vertex colours (COLOR_0) on the Head
           itself (the new head: mouth drawn as colour on a connected
           surface, #829): their centroid / extent;
       (C) eyes + agreed-frame ratios (eye line and IPD measured from
           Eyeball meshes, else painted-iris COLOR_0 centroids):
           mouth_y = eye_y - 0.809 * IPD, half-width = 0.3815 * IPD.
     Fails loudly if no detector fires — never silently builds a smile
     at a guessed position.
  4. Builds the displacement field from those MEASURED values. Every
     size in the field is a multiple of the measured neutral mouth
     half-width h (dimensionless ratios from the agreed landmark frame,
     measurement-points.md — NOT absolute positions, NOT indices):
     corners pull out to 1.270*h at +0.330*h up, upper lip +0.222*h,
     lower lip -0.148*h, mouth floor recesses -0.370*h, cheek lift at
     (+/-1.630*h, mouth_y + 1.593*h). On the v6 head (h = 0.0270 m) this
     reproduces the validated v7 field exactly (see measurements.md).
  5. Selects the lip vertices BY LOCATION — a generous face-region
     range around the measured mouth centre (|x| <= 4.0*h, |y - mouth_y|
     <= 1.5 * IPD, with IPD derived from the measured mouth) — and
     computes the displacement from the current shape. The range is
     deliberately generous: the cheek lift's flank reaches the eye
     line (smiling lifts the cheeks ~3 mm at the eyes — inherited v6
     behaviour), so a tight box would cut the field mid-flank; the
     build FAILS if the box truncates more than 0.2 mm anywhere. The
     field is front-masked (smoothstep from z = 0 to half the measured
     surface depth at the mouth), so the back of the head and the UV
     seam (which sits at the back) get EXACTLY zero displacement: the
     v6 field moved back-of-head verts up to 9.3 mm and UV-seam verts
     9.34 mm when smiling (see measurements.md v7) — that is the
     merge-breaking defect this version fixes.
  6. Writes the morph back into the GLB: replaces any existing "Smile"
     target on Head (POSITION, and a NORMAL target if one exists) with
     the new dense POSITION delta, targetNames exactly ["Smile"]; and
     RETIRES the v6 Smile-on-Lips (removes every morph target from the
     Lips mesh, if it has one). Nothing else in the file is touched:
     POSITION, indices, colours, materials and all other meshes are
     preserved (verified by a reload + POSITION comparison after save).
     The old (orphaned) delta accessors stay in the file unreferenced,
     as in build_head_v6.py's append pattern — valid glTF.

What it does NOT do (hard boundaries):
  - No nose change (#836): the script never modifies POSITION. The
    neutral nose stays byte-identical; the morph only displaces skin
    when smiling (at the nose-tip ray point the v7 field moves the
    surface up ~2.7 mm — the same in kind as v6's own smile, ~2.0 mm —
    smile skin movement, not a nose redesign).
  - No Blink (separate request, ownership unclear), no rig, no page
    work (Codex's task), no push, no room post.
  - The Lips mesh itself is KEPT as static geometry in the v7 head
    (v6 geometry preserved); only its morph is retired. In a viewer at
    Smile = 1 the head mouth opens behind the static pink ribbons, so
    the teeth show less than in the v6 renders — the v7 renders show
    the TRUE GLB behaviour (ribbons static), not a render-only fiction.
    On the transfer head (v10m) there is no Lips mesh at all, so this
    limitation disappears there.

Frame (unchanged): MediaPipe 478 landmarks, IPD = 0.0708 m
(measurement-points.md). No sculpting, no photo textures/projection.
Free tools only: numpy + scipy + trimesh + pygltflib + matplotlib.

Outputs (in the same folder as this script, unless --out is given):
  head.glb / head.gltf / head.glb.b64 -- via convert_to_text.py after
    (this script writes the GLB; run convert_to_text.py for the rest)
  renders/v7-*.png -- front / side / three-quarter, neutral + smile,
    + wireframes, + reference-vs-render comparisons (ortho, eye level,
    same camera/frame as the reference, as in v6)
"""
import argparse
import base64
import json
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER_DIR = os.path.join(HERE, "renders")

# ------------------------------------------------------------------ ratios
# Dimensionless ratios from the agreed landmark frame
# (measurement-points.md). These are RELATIONSHIPS, not positions: the
# script multiplies them by the mouth half-width / IPD it measures from
# the mesh it is given, so the smile scales to whatever head it runs on.
#   neutral mouth half-width 0.0270 m, smiled corners +/-0.0343 m
#   -> corner pull-out factor 0.0343 / 0.0270 = 1.270
#   corner lift 0.0559 - 0.0470 = 0.0089 m = 0.330 * 0.0270
#   eye line -> mouth centre 0.1128 - 0.0470 = 0.0658 m = 0.809 * IPD
#   neutral half-width / IPD = 0.0270 / 0.0708 = 0.3815
RATIO_SMILE_HALF = 0.0343 / 0.0270    # smiled / neutral mouth half-width
RATIO_CORNER_LIFT = 0.0089 / 0.0270   # corner lift, in mouth half-widths
RATIO_EYE_TO_MOUTH = 0.0658 / 0.0708  # eye line -> mouth, in IPDs
RATIO_HALF_PER_IPD = 0.0270 / 0.0708  # neutral half-width, in IPDs

# Lip-line paint colours (v6 Lips mesh COLOR_0, and the new head's painted
# mouth). Used ONLY to locate the mouth by colour; the values are paint
# identities, not positions.
C_LIPLINE = np.array([0.68, 0.38, 0.34])   # dark rose lip line
C_LIPS = np.array([0.85, 0.58, 0.52])      # soft pink lips
C_IRIS = np.array([0.25, 0.15, 0.08])      # dark brown iris (eye finder)


def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def gauss(d, s):
    return np.exp(-0.5 * (d / s) ** 2)


# ------------------------------------------------------------------ glTF io
def read_accessor(gltf, acc_idx):
    """Dense accessor -> float array. Sparse morph accessors are NOT read
    here (the script replaces them, never parses them); the POSITION /
    COLOR_0 accessors it needs are dense in every head so far."""
    import numpy as _np
    acc = gltf.accessors[acc_idx]
    if getattr(acc, "sparse", None) is not None:
        raise ValueError(f"accessor {acc_idx} is sparse; not readable here")
    bv = gltf.bufferViews[acc.bufferView]
    blob = gltf.binary_blob()
    if blob is None:  # .gltf with embedded buffer
        blob = base64.b64decode(gltf.buffers[0].uri.split(",", 1)[1])
    off = (bv.byteOffset or 0) + (acc.byteOffset or 0)
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc.type]
    dt = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "<u1"}[acc.componentType]
    return _np.frombuffer(blob, dtype=dt, count=acc.count * ncomp,
                          offset=off).reshape(acc.count, ncomp)


def mesh_index(gltf, name):
    for i, m in enumerate(gltf.meshes):
        if m.name == name:
            return i
    return None


# ------------------------------------------------------------------ island cut
def cut_stray_islands(positions, faces):
    """Connected components of the Head mesh (scipy graph, no networkx).
    Returns the indices of the verts to KEEP for measurement: the main
    shell plus any small components that sit ON it (e.g. v10f's unwelded
    mouth/nose patches). A component is cut only if its centroid is far
    from the main shell's centroid — farther than 3x the main shell's
    bounding-sphere radius, both read from the mesh at runtime. v10f's
    380-vert island at x +/-13.4 m is ~100 m away from a ~0.15 m shell,
    so the cut is unambiguous; a normal single-component head loses
    nothing. MEASUREMENT ONLY: the mesh data is never modified."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    ii = np.concatenate([faces[:, 0], faces[:, 1], faces[:, 2]])
    jj = np.concatenate([faces[:, 1], faces[:, 2], faces[:, 0]])
    adj = csr_matrix((np.ones(len(ii)), (ii, jj)),
                     shape=(len(positions), len(positions)))
    ncomp, labels = connected_components(adj, directed=False)
    if ncomp == 1:
        return np.arange(len(positions)), []
    counts = np.bincount(labels)
    main = int(np.argmax(counts))
    main_idx = np.where(labels == main)[0]
    centre = positions[main_idx].mean(axis=0)
    radius = float(np.linalg.norm(positions[main_idx] - centre, axis=1).max())
    cut = []
    for c in range(ncomp):
        if c == main:
            continue
        sel = np.where(labels == c)[0]
        dist = float(np.linalg.norm(positions[sel].mean(axis=0) - centre))
        if dist > 3.0 * radius:
            cut.extend(sel.tolist())
    keep = np.setdiff1d(np.arange(len(positions)), np.array(cut, dtype=int))
    return keep, cut


# ------------------------------------------------------------------ measuring
def measure_mouth_from_lips(lips_pos):
    """Detector (A): separate Lips mesh. Centroid = mouth centre,
    max |x| = neutral half-width. (v6: centroid (0, 0.0475, 0.0826),
    half-width 0.0270.) The centroid (mean), not the median: on the
    painted head the lip-line verts are denser on the upper line, and
    the median lands 2.6 mm high there, while the mean sits between
    the two lip lines."""
    if lips_pos is None or len(lips_pos) < 20:
        return None
    return {"source": "Lips mesh",
            "mouth_y": float(np.mean(lips_pos[:, 1])),
            "mouth_x": float(np.mean(lips_pos[:, 0])),
            "half": float(np.abs(lips_pos[:, 0]).max())}


def measure_mouth_from_paint(head_pos, head_col, keep):
    """Detector (B): dark-rose lip-line paint (COLOR_0) on the Head
    itself. (v10f: 532 verts, centroid y 0.0477, |x| extent 0.0209 —
    the painted mouth is narrower than the landmark mouth, so the
    smile scales to the painted mouth; logged.)"""
    if head_col is None:
        return None
    col = head_col[keep][:, :3]
    sel = np.where(np.abs(col - C_LIPLINE).max(axis=1) < 0.12)[0]
    if len(sel) < 20:
        return None
    pts = head_pos[keep][sel]
    return {"source": "Head COLOR_0 lip-line paint",
            "mouth_y": float(np.mean(pts[:, 1])),
            "mouth_x": float(np.mean(pts[:, 0])),
            "half": float(np.abs(pts[:, 0]).max()),
            "n_paint_verts": int(len(sel))}


def measure_mouth_from_eyes(eye_y, ipd):
    """Detector (C): eyes + agreed-frame ratios. Last resort."""
    if eye_y is None or ipd is None:
        return None
    return {"source": "eyes + frame ratios",
            "mouth_y": float(eye_y - RATIO_EYE_TO_MOUTH * ipd),
            "mouth_x": 0.0,
            "half": float(RATIO_HALF_PER_IPD * ipd)}


def measure_eyes_impl(scene, gltf, head_idx, keep, head_pos):
    """Eye line + IPD from the mesh at runtime: Eyeball mesh centroids
    first, else painted-iris COLOR_0 centroids on the Head."""
    centres = []
    for name in ("EyeballL", "EyeballR"):
        if name in scene.geometry:
            v = np.asarray(scene.geometry[name].vertices)
            centres.append(v.mean(axis=0))
    if len(centres) == 2:
        c = np.array(centres)
        return float(c[:, 1].mean()), float(abs(c[1, 0] - c[0, 0])), "Eyeball meshes"
    prim = gltf.meshes[head_idx].primitives[0]
    if prim.attributes.COLOR_0 is None:
        return None, None, None
    col = read_accessor(gltf, prim.attributes.COLOR_0).astype(float)[keep][:, :3]
    pos = head_pos[keep]
    sel = np.where(np.abs(col - C_IRIS).max(axis=1) < 0.06)[0]
    if len(sel) < 4:
        return None, None, None
    pts = pos[sel]
    left = pts[pts[:, 0] < 0]
    right = pts[pts[:, 0] > 0]
    if len(left) < 2 or len(right) < 2:
        return None, None, None
    eye_y = float((left[:, 1].mean() + right[:, 1].mean()) / 2.0)
    ipd = float(abs(right[:, 0].mean() - left[:, 0].mean()))
    return eye_y, ipd, "Head COLOR_0 painted iris"


def measure_head(gltf, scene, head_idx):
    """All runtime measurements. Returns a dict; raises on failure."""
    prim = gltf.meshes[head_idx].primitives[0]
    pos = read_accessor(gltf, prim.attributes.POSITION).astype(float)
    faces = np.asarray(scene.geometry["Head"].faces)
    keep, cut = cut_stray_islands(pos, faces)
    head_bbox = (pos[keep].min(axis=0), pos[keep].max(axis=0))
    # whole-file bbox after the island cut (Head cut only; other meshes
    # are island-free in every head so far — their bounds are read raw)
    all_min = np.full(3, np.inf)
    all_max = np.full(3, -np.inf)
    for name, geom in scene.geometry.items():
        v = np.asarray(geom.vertices)
        if name == "Head":
            v = v[keep]
        all_min = np.minimum(all_min, v.min(axis=0))
        all_max = np.maximum(all_max, v.max(axis=0))
    col = None
    if prim.attributes.COLOR_0 is not None:
        col = read_accessor(gltf, prim.attributes.COLOR_0).astype(float)
    eye_y, ipd, eye_src = measure_eyes_impl(scene, gltf, head_idx, keep, pos)
    lips_pos = None
    if "Lips" in scene.geometry:
        lips_pos = np.asarray(scene.geometry["Lips"].vertices)
    mouth = (measure_mouth_from_lips(lips_pos)
             or measure_mouth_from_paint(pos, col, keep)
             or measure_mouth_from_eyes(eye_y, ipd))
    if mouth is None:
        raise RuntimeError(
            "no mouth detector fired (no Lips mesh, no lip-line paint, "
            "no measurable eyes) — refusing to guess the mouth position")
    h = mouth["half"]
    # IPD for the selection box: from the measured mouth (frame ratio)
    # when the mouth was measured directly, else from the eyes.
    ipd_box = (h / RATIO_HALF_PER_IPD if mouth["source"] != "eyes + frame ratios"
               else ipd)
    # surface depth at the mouth centre (front-mask scale): median z of
    # front verts in a small window around the measured mouth centre.
    win = (np.abs(pos[keep, 1] - mouth["mouth_y"]) < 0.15 * h) \
        & (np.abs(pos[keep, 0] - mouth["mouth_x"]) < 0.5 * h) \
        & (pos[keep, 2] > 0)
    z_mouth = float(np.median(pos[keep][win][:, 2])) if win.sum() >= 3 else \
        float(pos[keep][:, 2].max())
    return {"pos": pos, "faces": faces, "keep": keep, "cut": cut,
            "head_bbox_min": head_bbox[0], "head_bbox_max": head_bbox[1],
            "file_bbox_min": all_min, "file_bbox_max": all_max,
            "mouth": mouth, "half": h, "ipd_box": float(ipd_box),
            "eye_y": eye_y, "ipd": ipd, "eye_src": eye_src,
            "z_mouth": z_mouth, "col": col}


# ------------------------------------------------------------------ the field
def smile_field(pts, mouth_y, mouth_x, h, z_mouth, apply_box=True):
    """v7 Smile displacement, in units of the measured neutral mouth
    half-width h. Symmetric by construction (even in x about mouth_x;
    matched +/-s pairs). Front-masked so the back of the head and the
    UV seam get exactly zero. Returns (delta, in_selection_mask).

    Validated on v6 (h = 0.0270 m): seam max 0.000 mm (v6: 9.34 mm),
    back max 0.000 mm (v6: 14.02 mm), front max edge stretch 71.5%
    (v6: 91.8%), 0 flipped real faces (worst dot +0.678), watertight
    preserved. The FIRST v7 field (recess corner-exclusion ramp
    0.815h-1.037h) flipped one real mouth-corner face (6842, dot
    -0.009) — the ramp was too steep where it crossed the corner
    triangles. Widening the ramp to 0.700h-1.150h fixed it with the
    recess amplitude unchanged. The wider-sigma variant was also
    REJECTED: it flipped the same face (see measurements.md v7)."""
    sx = pts[:, 0] - mouth_x
    sy = pts[:, 1]
    sz = pts[:, 2]
    mx = np.zeros_like(sx)
    my = np.zeros_like(sx)
    mz = np.zeros_like(sx)
    smile_half = RATIO_SMILE_HALF * h
    # mouth corners: up + out + slightly forward
    for s in (-1, 1):
        g = gauss(sx - s * h, 0.593 * h) * gauss(sy - mouth_y, 0.481 * h)
        mx += s * (smile_half - h) * g
        my += RATIO_CORNER_LIFT * h * g
        mz += 0.074 * h * g
        # cheek lift
        g = gauss(sx - s * 1.630 * h, 0.889 * h) \
            * gauss(sy - (mouth_y + 1.593 * h), 0.815 * h)
        mx += s * 0.074 * h * g
        my += 0.222 * h * g
        mz += 0.074 * h * g
    # upper lip rises, lower lip drops
    g = gauss(sx, 0.741 * h) * gauss(sy - (mouth_y - 0.037 * h), 0.444 * h)
    my += 0.222 * h * g
    mz += 0.037 * h * g
    g = gauss(sx, 0.667 * h) * gauss(sy - (mouth_y - 0.593 * h), 0.481 * h)
    my += -0.148 * h * g
    mz += 0.037 * h * g
    # mouth OPENS: the floor recesses so the teeth behind the neutral
    # groove floor become visible. Lip bands are excluded so the lips
    # themselves stay proud.
    rec = (0.370 * h * gauss(sy - mouth_y, 0.481 * h)
           * (1 - smoothstep(np.abs(sx), 0.700 * h, 1.150 * h))
           * (1 - 0.6 * gauss(sy - (mouth_y - 0.037 * h), 0.148 * h))
           * (1 - 0.6 * gauss(sy - (mouth_y - 0.593 * h), 0.148 * h)))
    mz -= rec
    delta = np.stack([mx, my, mz], axis=1)
    # front mask: 0 at/below the face plane, 1 on the face. The UV seam
    # sits at the back, so it gets exactly zero — the morph cannot tear
    # the seam, and a lips->head merge keeps every head index intact.
    delta = delta * smoothstep(sz, 0.0, 0.5 * z_mouth)[:, None]
    # selection BY LOCATION: a range around the measured mouth centre.
    # Verts outside it get exactly zero (their field value there is
    # <0.2 mm by construction — checked by the caller).
    sel = (np.abs(sx) <= 4.0 * h) \
        & (np.abs(sy - mouth_y) <= 1.5 * (h / RATIO_HALF_PER_IPD))
    # (the ranges are 4.0 mouth half-widths across and 1.5 IPD tall,
    # with IPD = h / 0.3815 — the IPD at this head's scale, derived
    # from the measured mouth, not assumed. Generous on purpose: the
    # cheek lift's flank reaches the eye line, so a tight box would
    # cut the field mid-flank. The back is excluded by the front mask,
    # not by this box.)
    if apply_box:
        delta = np.where(sel[:, None], delta, 0.0)
    return delta, sel

# ------------------------------------------------------------------ injection
def inject_smile(gltf, head_idx, delta):
    """Replace any existing "Smile" target on Head with the new dense
    POSITION delta; retire every morph target on the Lips mesh.
    Returns (retired_lips_targets, replaced_head_targets).
    Nothing else in the file is touched. Old delta accessors stay in
    the file unreferenced (valid glTF; same append pattern as
    build_head_v6.py)."""
    from pygltflib import Accessor, BufferView
    head = gltf.meshes[head_idx]
    prim = head.primitives[0]
    replaced = 0
    if prim.targets:
        names = (head.extras or {}).get("targetNames", [])
        keep_t, keep_n = [], []
        for i, t in enumerate(prim.targets):
            n = names[i] if i < len(names) else None
            if n == "Smile":
                replaced += 1
            else:
                keep_t.append(t)
                keep_n.append(n)
        prim.targets = keep_t or None
        kept_names = [n for n in keep_n if n is not None]
        head.extras = {"targetNames": kept_names} if kept_names else None
    # retire the Smile-on-Lips (v6): every target on the Lips mesh goes.
    retired = 0
    li = mesh_index(gltf, "Lips")
    if li is not None:
        lprim = gltf.meshes[li].primitives[0]
        if lprim.targets:
            retired = len(lprim.targets)
            lprim.targets = None
            gltf.meshes[li].extras = None
    blob = gltf.binary_blob()
    new_off = len(blob)
    pad = (4 - (new_off % 4)) % 4
    blob = blob + b"\x00" * pad
    new_off += pad
    delta_bytes = np.asarray(delta, dtype="<f4").tobytes()
    gltf.bufferViews.append(BufferView(buffer=0, byteOffset=new_off,
                                       byteLength=len(delta_bytes)))
    gltf.accessors.append(Accessor(
        bufferView=len(gltf.bufferViews) - 1, componentType=5126,
        count=len(delta), type="VEC3",
        min=np.asarray(delta).min(axis=0).tolist(),
        max=np.asarray(delta).max(axis=0).tolist()))
    prim.targets = [{"POSITION": len(gltf.accessors) - 1}]
    head.extras = {"targetNames": ["Smile"]}
    gltf.set_binary_blob(blob + delta_bytes)
    return retired, replaced


# ------------------------------------------------------------------ renders
# v6 camera matching (Insta 5 #730): orthographic, eye level, front azim
# 90 / left profile azim 180, the SAME face-region frame as the reference
# crops on both sides, same px-per-unit, head tilt matched (+7.62 deg).
# The renders are built from the OUTPUT GLB reloaded from disk (never
# from in-memory parts), so they show what the shipped file actually
# does at Smile = 0 and Smile = 1 — including the static Lips ribbons.
LIGHT = np.array([0.4, 0.75, 0.6])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def shade_color(base, normal):
    d = np.clip(np.dot(normal, LIGHT), 0.0, 1.0)
    f = 0.62 + 0.38 * d
    return tuple(min(1.0, c * f) for c in base)


def _clip_poly(poly, axis, val, keep_above):
    out = []
    n = len(poly)
    for i in range(n):
        cur, prv = poly[i], poly[i - 1]
        dc, dp = cur[axis] - val, prv[axis] - val
        cin = dc >= 0 if keep_above else dc <= 0
        pin = dp >= 0 if keep_above else dp <= 0
        if cin:
            if not pin:
                t = dp / (dp - dc) if dp != dc else 0.0
                out.append(prv + t * (cur - prv))
            out.append(cur)
        elif pin:
            t = dp / (dp - dc) if dp != dc else 0.0
            out.append(prv + t * (cur - prv))
    return np.array(out) if out else np.zeros((0, 3))


def _clip_tris(tris, cols, planes):
    out_t, out_c = [], []
    for tri, col in zip(tris, cols):
        polys = [tri]
        for ax, lo, hi in planes:
            nxt = []
            for p in polys:
                p = _clip_poly(p, ax, lo, True)
                if len(p):
                    p = _clip_poly(p, ax, hi, False)
                if len(p):
                    nxt.append(p)
            polys = nxt
            if not polys:
                break
        for p in polys:
            for k in range(1, len(p) - 1):
                out_t.append([p[0], p[k], p[k + 1]])
                out_c.append(col)
    if not out_t:
        return np.zeros((0, 3, 3)), []
    return np.array(out_t), out_c


def render(meshes, path, elev, azim, wire=False,
           xlim=(-0.13, 0.13), ylim=(-0.13, 0.13), zlim=(-0.02, 0.26),
           clip=None):
    """meshes: [(trimesh mesh, base RGB, per-vertex RGB or None)]."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    all_v, all_f, all_c = [], [], []
    offset = 0
    for mesh, base, vcol in meshes:
        v = np.asarray(mesh.vertices)
        f_local = np.asarray(mesh.faces)
        all_v.append(v)
        all_f.append(f_local + offset)
        offset += len(v)
        if not wire:
            fn = np.asarray(mesh.face_normals)[:, [0, 2, 1]]
            if vcol is not None:
                fc = np.asarray(vcol)[f_local].mean(axis=1)
                all_c.append(np.array([shade_color(tuple(c), n)
                                       for c, n in zip(fc, fn)]))
            else:
                all_c.append(np.array([shade_color(base, n) for n in fn]))
    V = np.vstack(all_v)
    F = np.vstack(all_f)
    tris = V[F][:, :, [0, 2, 1]]
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(111, projection="3d")
    ax.set_proj_type("ortho")
    if wire:
        pc = Poly3DCollection(tris, facecolor="none", edgecolor=(0.2, 0.2, 0.2),
                              linewidths=0.25)
    else:
        cols = [tuple(c) for c in np.vstack(all_c)]
        if clip is not None:
            tris, cols = _clip_tris(tris, cols, clip)
        pc = Poly3DCollection(tris, facecolor=cols, edgecolor="none")
    ax.add_collection3d(pc)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_zlim(*zlim)
    ax.set_box_aspect((xlim[1] - xlim[0], ylim[1] - ylim[0], zlim[1] - zlim[0]))
    ax.view_init(elev=elev, azim=azim)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(path, dpi=140)
    plt.close(fig)
    print("rendered", path)


def load_render_meshes(glb_path, smile):
    """(meshes, head_delta): every mesh of the GLB with its base colour
    and per-vertex colours, Head displaced by its stored Smile morph
    when smile=True. Read from the file on disk."""
    from pygltflib import GLTF2
    gltf = GLTF2().load(glb_path)
    scene = trimesh.load(glb_path, force="scene")
    head_delta = None
    hi = mesh_index(gltf, "Head")
    if hi is not None and gltf.meshes[hi].primitives[0].targets:
        head_delta = read_accessor(
            gltf, gltf.meshes[hi].primitives[0].targets[0]["POSITION"]).astype(float)
    out = []
    for mi, m in enumerate(gltf.meshes):
        prim = m.primitives[0]
        geom = scene.geometry[m.name]
        verts = np.asarray(geom.vertices)
        if m.name == "Head" and smile and head_delta is not None:
            verts = verts + head_delta
        mesh = trimesh.Trimesh(vertices=verts, faces=np.asarray(geom.faces),
                               process=False)
        mesh.vertex_normals  # compute smooth normals
        base = (1.0, 1.0, 1.0)
        if prim.material is not None:
            mat = gltf.materials[prim.material]
            if mat.pbrMetallicRoughness is not None \
                    and mat.pbrMetallicRoughness.baseColorFactor is not None:
                base = tuple(mat.pbrMetallicRoughness.baseColorFactor[:3])
        vcol = None
        if prim.attributes.COLOR_0 is not None:
            c = read_accessor(gltf, prim.attributes.COLOR_0).astype(float)
            vcol = c[:, :3]  # VEC4 RGBA or VEC3 RGB -> RGB
        out.append((m.name, mesh, base, vcol))
    return out, head_delta


def make_renders(glb_path):
    """Full v7 render set from the reloaded GLB. Comparisons need the
    reference photos in the prototype dir; if they are missing the
    comparisons are skipped with a warning (the GLB is the deliverable,
    the renders are supporting)."""
    from PIL import Image, ImageDraw
    os.makedirs(RENDER_DIR, exist_ok=True)
    frame = json.load(open(os.path.join(HERE, "landmark_frame_v3.json")))
    _SCALE = frame["scale"]
    _FACE_HALF_W = 110 * _SCALE
    _FACE_Y0 = 0.008 - 2 * _SCALE
    _FACE_Y1 = 0.193 + 18 * _SCALE
    views = {"front": (0, 90), "side": (0, 0), "side-left": (0, 180),
             "three-quarter": (12, 45)}
    parts = {}
    for expr, sm in (("neutral", False), ("smile", True)):
        meshes, _ = load_render_meshes(glb_path, smile=sm)
        parts[expr] = [(m, c, vc) for _, m, c, vc in meshes]
        for vname, (el, az) in views.items():
            render(parts[expr], os.path.join(RENDER_DIR, f"v7-{expr}-{vname}.png"),
                   el, az)
        ff = [(m, c, vc) for n, m, c, vc in meshes if n != "Neck"]
        render(ff, os.path.join(RENDER_DIR, f"v7-{expr}-front-faceframe.png"),
               0, 90, xlim=(-_FACE_HALF_W, _FACE_HALF_W),
               zlim=(_FACE_Y0, _FACE_Y1),
               clip=[(0, -_FACE_HALF_W, _FACE_HALF_W), (2, _FACE_Y0, _FACE_Y1)])
        render(ff, os.path.join(RENDER_DIR, f"v7-{expr}-side-left-faceframe.png"),
               0, 180, ylim=(0.1033 - (660 - 368) * 0.000974,
                             0.1033 + (368 - 340) * 0.000974),
               zlim=(_FACE_Y0, _FACE_Y1),
               clip=[(1, 0.1033 - (660 - 368) * 0.000974,
                      0.1033 + (368 - 340) * 0.000974), (2, _FACE_Y0, _FACE_Y1)])
    # wireframes: neutral front + three-quarter, smiled front (the smile
    # deformation visible in the topology)
    meshes_n, _ = load_render_meshes(glb_path, smile=False)
    hm = next(m for n, m, _, _ in meshes_n if n == "Head")
    render([(hm, (0.96, 0.78, 0.66), None)],
           os.path.join(RENDER_DIR, "v7-wireframe-front.png"), 0, 90, wire=True)
    render([(hm, (0.96, 0.78, 0.66), None)],
           os.path.join(RENDER_DIR, "v7-wireframe-three-quarter.png"), 12, 45,
           wire=True)
    meshes_s, _ = load_render_meshes(glb_path, smile=True)
    hm_s = next(m for n, m, _, _ in meshes_s if n == "Head")
    render([(hm_s, (0.96, 0.78, 0.66), None)],
           os.path.join(RENDER_DIR, "v7-wireframe-smile-front.png"), 0, 90,
           wire=True)
    # comparisons (reference crop vs render, same frame — v6 method)
    REF = "/home/hatch/workspace/user/files/grok_image_1793818452434_0_0_lbwr.jpg"
    SIDE_REF = os.path.join(
        HERE, "reference-views/media-generation-karma-side-view-0-2087e30f-"
        "31f4-4b7b-afdd-cce92fe26ca1.webp")
    if not (os.path.exists(REF) and os.path.exists(SIDE_REF)):
        print("WARNING: reference photos missing — comparisons skipped")
        return

    def tight_crop(path, pad_frac=0.06):
        im = Image.open(path).convert("RGB")
        arr = np.asarray(im).astype(int)
        mask = (arr.sum(axis=2) < 720)
        ys, xs = np.where(mask)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        pad = int(pad_frac * max(y1 - y0, x1 - x0))
        return im.crop((max(0, x0 - pad), max(0, y0 - pad),
                        min(im.width, x1 + pad), min(im.height, y1 + pad)))

    def panel_from_frame(im, height_units, frame_width_units, size=420,
                         x_offset_units=None):
        px_per_unit = size / frame_width_units
        target_h = height_units * px_per_unit
        s = target_h / im.size[1]
        im2 = im.resize((max(1, round(im.size[0] * s)), max(1, round(target_h))),
                        Image.LANCZOS)
        panel = Image.new("RGB", (size, size), "white")
        x0 = (size - im2.width) // 2 if x_offset_units is None \
            else round(x_offset_units * px_per_unit)
        panel.paste(im2, (x0, (size - im2.height) // 2))
        return panel

    ref_im = Image.open(REF).convert("RGB")
    W, H = ref_im.size
    _CX = frame["cx"]
    _HAIR_Y = frame["hair_y"]
    _CHIN_Y = _HAIR_Y + frame["face_h"]
    ref_crop = ref_im.crop((int((_CX - 110) / 1000 * W), int((_HAIR_Y - 18) / 1000 * H),
                            int((_CX + 110) / 1000 * W), int((_CHIN_Y + 2) / 1000 * H)))
    TILT_ROT = -frame["tilt_deg"]
    _FRONT_W_U = 220.0
    _FRONT_H_U = (_CHIN_Y + 2) - (_HAIR_Y - 18)
    _RENDER_FRONT_H_U = (_FACE_Y1 - _FACE_Y0) / _SCALE

    def make_comparison(render_path, out_path, label_right):
        left = panel_from_frame(ref_crop, _FRONT_H_U, _FRONT_W_U)
        rc = tight_crop(render_path, 0)
        h0 = rc.size[1]
        rc = rc.rotate(TILT_ROT, resample=Image.BICUBIC, expand=True,
                       fillcolor="white")
        right = panel_from_frame(rc, _RENDER_FRONT_H_U * rc.size[1] / h0,
                                 _FRONT_W_U)
        canvas = Image.new("RGB", (840, 470), "white")
        canvas.paste(left, (0, 40))
        canvas.paste(right, (420, 40))
        d = ImageDraw.Draw(canvas)
        d.text((10, 10), "Reference (face crop, same frame)", fill="black")
        d.text((430, 10), label_right, fill="black")
        d.line([(420, 40), (420, 460)], fill=(200, 200, 200), width=2)
        canvas.save(out_path)
        print("comparison written", out_path)

    make_comparison(os.path.join(RENDER_DIR, "v7-smile-front-faceframe.png"),
                    os.path.join(RENDER_DIR, "v7-smile-comparison-smile-front.png"),
                    "v7 — smile render (front, same camera)")
    make_comparison(os.path.join(RENDER_DIR, "v7-neutral-front-faceframe.png"),
                    os.path.join(RENDER_DIR, "v7-smile-comparison-neutral-front.png"),
                    "v7 — neutral render (front, same camera)")
    side_im = Image.open(SIDE_REF).convert("RGB")
    SW, SH = side_im.size
    side_crop = side_im.crop((int(340 / 1000 * SW), int((115 - 18) / 1000 * SH),
                              int(660 / 1000 * SW), int((305 + 2) / 1000 * SH)))
    _SIDE_W_U = 320.0
    _SIDE_H_U = 210.0
    _RENDER_SIDE_H_U = (_FACE_Y1 - _FACE_Y0) / 0.000974
    left = panel_from_frame(side_crop, _SIDE_H_U, _SIDE_W_U)
    right = panel_from_frame(
        tight_crop(os.path.join(RENDER_DIR, "v7-neutral-side-left-faceframe.png"), 0),
        _RENDER_SIDE_H_U, _SIDE_W_U, x_offset_units=28)
    canvas = Image.new("RGB", (840, 470), "white")
    canvas.paste(left, (0, 40))
    canvas.paste(right, (420, 40))
    d = ImageDraw.Draw(canvas)
    d.text((10, 10), "Reference (side profile, same frame)", fill="black")
    d.text((430, 10), "v7 — neutral render (left profile, same camera)", fill="black")
    d.line([(420, 40), (420, 460)], fill=(200, 200, 200), width=2)
    canvas.save(os.path.join(RENDER_DIR, "v7-smile-comparison-side.png"))
    print("comparison written",
          os.path.join(RENDER_DIR, "v7-smile-comparison-side.png"))


# ------------------------------------------------------------------ main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the v7 Smile morph "
                                 "(Head only) on a head GLB, by location.")
    ap.add_argument("--glb", default=os.path.join(HERE, "head.glb"),
                    help="input head GLB (default: head.glb next to this script)")
    ap.add_argument("--out", default=None,
                    help="output GLB (default: overwrite --glb)")
    ap.add_argument("--no-render", action="store_true",
                    help="skip the v7 renders")
    args = ap.parse_args(argv)
    from pygltflib import GLTF2
    src = os.path.abspath(args.glb)
    out = os.path.abspath(args.out) if args.out else src
    print("build_smile_v7: input", src)
    gltf = GLTF2().load(src)
    scene = trimesh.load(src, force="scene")
    hi = mesh_index(gltf, "Head")
    if hi is None:
        print("FAIL: no mesh named 'Head' in", src)
        return 1
    m = measure_head(gltf, scene, hi)
    pos, faces = m["pos"], m["faces"]
    mouth, h = m["mouth"], m["half"]
    print(f"Head bbox (runtime, island cut: {len(m['cut'])} verts cut): "
          f"min {np.round(m['head_bbox_min'], 4)} "
          f"max {np.round(m['head_bbox_max'], 4)} m")
    print(f"File bbox (runtime): min {np.round(m['file_bbox_min'], 4)} "
          f"max {np.round(m['file_bbox_max'], 4)} m")
    if m["eye_y"] is not None:
        print(f"Eyes ({m['eye_src']}): eye line y {m['eye_y']:.4f} m, "
              f"IPD {m['ipd']:.4f} m")
    print(f"Mouth ({mouth['source']}): centre y {mouth['mouth_y']:.4f} m, "
          f"x {mouth['mouth_x']:.4f} m, neutral half-width h {h:.4f} m"
          + (f", paint verts {mouth.get('n_paint_verts')}" if "n_paint_verts" in mouth else ""))
    print(f"Surface depth at mouth z_mouth {m['z_mouth']:.4f} m "
          f"(front-mask edge {0.5 * m['z_mouth']:.4f} m)")
    # positions before: the script must never change POSITION.
    pos_before = pos.copy()
    delta, sel = smile_field(pos, mouth["mouth_y"], mouth["mouth_x"], h,
                             m["z_mouth"])
    # truncation check: what the field WOULD have been outside the
    # location box (computed with the box off) must be negligible, or
    # the box is too tight and the smile would show a step at its edge.
    full, _ = smile_field(pos, mouth["mouth_y"], mouth["mouth_x"], h,
                          m["z_mouth"], apply_box=False)
    trunc = float(np.linalg.norm(full[~sel], axis=1).max()) if (~sel).any() else 0.0
    nz = np.linalg.norm(delta, axis=1)
    print(f"Smile delta: {int(sel.sum())}/{len(pos)} verts in the location "
          f"range; max |delta| {float(nz.max()) * 1000:.2f} mm; "
          f"max field cut off by the box edge {trunc * 1000:.3f} mm "
          f"(must be < 0.2 mm)")
    if trunc >= 0.0002:
        print("FAIL: location box truncates the field — widen the range")
        return 1
    # nose-ray check (boundary #836): the morph displaces skin when
    # smiling; the neutral nose is untouched (POSITION is preserved).
    for name, y in (("nose tip", 0.073), ("dip above tip", 0.087),
                    ("forehead", 0.105)):
        front = pos[(pos[:, 2] > 0.02) & (np.abs(pos[:, 0]) < 0.004)
                    & (np.abs(pos[:, 1] - y) < 0.004)]
        z = float(front[:, 2].max()) if len(front) else float("nan")
        dd = smile_field(np.array([[0.0, y, z]]), mouth["mouth_y"],
                         mouth["mouth_x"], h, m["z_mouth"])[0][0]
        print(f"  field at {name} (y {y}, z {z:.4f}): "
              f"{np.round(dd * 1000, 2)} mm (smile skin movement only)")
    retired, replaced = inject_smile(gltf, hi, delta)
    print(f"morph 'Smile' injected on Head ({len(delta)} verts, "
          f"max |delta| {float(np.abs(delta).max()):.4f} m); "
          f"replaced {replaced} existing Smile target(s) on Head; "
          f"retired {retired} morph target(s) on Lips")
    gltf.save(out)
    print("saved", out)
    # self-check on the RELOADED file: POSITION byte-identical, morph present.
    g2 = GLTF2().load(out)
    h2 = mesh_index(g2, "Head")
    p2 = g2.meshes[h2].primitives[0]
    pos2 = read_accessor(g2, p2.attributes.POSITION).astype(float)
    assert np.array_equal(pos_before, pos2), \
        "POSITION changed by the injection — refusing to continue"
    assert p2.targets and g2.meshes[h2].extras.get("targetNames") == ["Smile"], \
        "Smile morph missing on reload"
    d2 = read_accessor(g2, p2.targets[0]["POSITION"]).astype(float)
    assert np.allclose(d2, delta, atol=1e-7), "stored delta != computed delta"
    li = mesh_index(g2, "Lips")
    if li is not None:
        assert not g2.meshes[li].primitives[0].targets, \
            "Lips still carries a morph target"
    print("reload self-check: POSITION identical, Smile on Head only — PASS")
    total_tris = sum(len(np.asarray(g.faces)) for g in scene.geometry.values())
    print(f"total tris (unchanged geometry): {total_tris}")
    if not args.no_render:
        make_renders(out)
    print("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
