"""Karma 3D — Custom Topology face/head prototype, v3 (landmark deform).
LIMITED test, not final.

v3 changes vs v2 (driven by MediaPipe Face Landmarker landmarks, 478 pts,
measured LOCALLY from the reference photo — measurements only, no texture
or projection; see measurements.md v3 section and landmarks_v3.json):
  - CORRECTED face frame: the v2 visual-grounding ratios were ~10% off.
    True face width/height = 0.850 (v2: 0.969), eyes +/-0.0354 at y=0.1128
    (v2: +/-0.0397 at 0.107), mouth line up to y=0.047 (v2: 0.038 — the
    mouth->chin distance is 0.048 m, not 0.030 m), nose much wider
    (nostrils +/-0.0195, wings +/-0.0235; v2: +/-0.0152), eye width 0.0314
    (v2: 0.0373), smile corners +/-0.0343 at y=0.0559 (v2: +/-0.0349 at
    0.044), jaw/cheek = 0.949 (v2: 0.978)
  - head narrower (RX 0.089 -> 0.0805), ring-density bands re-centred on the
    new feature heights, eye sockets narrower, nose bumps wider, ears
    repositioned from the side profile (y=0.105, z=-0.037)
  - TPS (thin-plate spline, scipy) deform of the head mesh to the dense
    landmark sets: eye contours (almond outline), jaw oval, nose wings,
    plus side-profile depth (forehead / lips / chin relative to nose tip).
    Back of head, crown and poles are zero-displacement anchors.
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
# All positions from measurements.md v3 section (MediaPipe landmarks,
# de-rotated -7.62 deg, face height 0.185 m, chin y=0.008, hairline y=0.193,
# 1 landmark unit = 0.000942 m). v2 values in comments for comparison.
HEAD_H = 0.24          # head height (m), chin y=0 -> crown y=0.24
YC = HEAD_H / 2        # sphere centre height
RX, RY, RZ = 0.0805, 0.12, 0.105  # base ellipsoid semi-axes (v2 RX 0.089)
N_PHI, N_THETA = 56, 88           # grid resolution (rings x columns)

EYE_X, EYE_Y = 0.0354, 0.1128     # eye centres (v2: 0.0397, 0.107)
EYE_R, IRIS_R = 0.019, 0.0082     # eyeball / iris radii (unchanged: iris
                                  # diameter measured 0.0168 m, matches 0.0082)
BROW_Y = 0.131                    # brow line (unchanged; MP brow pts unreliable)
NOSE_TIP_Y, NOSE_BASE_Y = 0.0693, 0.0653   # (v2: 0.067, 0.055)
NOSTRIL_X, NOSTRIL_Y = 0.0140, 0.0697      # nostril openings (v2: 0.010, 0.052)
NOSE_WING_X = 0.0235              # alar wings (v2 nose width was +/-0.0152)
MOUTH_Y = 0.0470                  # neutral mouth line (v2: 0.038)
MOUTH_HALF = 0.0270               # neutral mouth half-width (v2: 0.0275)
SMILE_HALF, SMILE_CORNER_Y = 0.0343, 0.0559  # smile corners (v2: 0.0349, 0.044)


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
s_phi = density_warp(N_PHI, [(0.519, 0.09, 2.2),
                             (0.639, 0.06, 1.0), (0.709, 0.07, 1.8),
                             (0.795, 0.05, 0.8)])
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
# v3: NO wide factor — the lower-face outline comes from the landmark
# oval profile (inserted after the bottom flatten, below).
# flatten the mid-face plane a little (forehead / cheek plane)
front = smoothstep(z, 0.0, 0.04)
face_mask = (smoothstep(y, 0.05, 0.08) * (1 - smoothstep(y, 0.14, 0.17))
             * (1 - smoothstep(np.abs(x), 0.05, 0.075)))
p[:, 2] = p[:, 2] - 0.008 * face_mask * front
# flatten the very bottom (chin underside)
p[:, 1] = np.where(y < 0.025, 0.025 + (y - 0.025) * 0.5, y)

# v3: lower-face outline from the landmark oval profile (measurements.md
# v3). The v2 "wide lower face" factor kept the chin far too wide (half
# width 0.063 m at y=0.022 vs 0.031 m measured); the measured chin outline
# narrows fast below the mouth (0.0698 at y=0.052 -> 0.0308 at y=0.019).
# Scale each ring's x so its half-width matches the measured profile; no
# change above the temples (y > 0.112) or below the chin.
_PROF_Y = np.array([0.0094, 0.0135, 0.0187, 0.0241, 0.0314, 0.0397,
                    0.0519, 0.0678, 0.0982, 0.1122])
_PROF_HW = np.array([0.0123, 0.0221, 0.0308, 0.0398, 0.0518, 0.0617,
                     0.0698, 0.0747, 0.0787, 0.0793])
for _j in range(n_ring):
    _r = ring_start[_j]
    _yj = p[_r, 1]
    if 0.009 <= _yj <= 0.1122:
        _cur = np.abs(p[_r:_r + N_THETA, 0]).max()
        _tgt = float(np.interp(_yj, _PROF_Y, _PROF_HW))
        if _cur > 1e-6:
            p[_r:_r + N_THETA, 0] *= _tgt / _cur

# ---------------------------------------------------------------- features
x, y, z = p[:, 0], p[:, 1], p[:, 2]
front = smoothstep(z, 0.0, 0.04)
dz = np.zeros_like(x)
dx = np.zeros_like(x)

# nose (small, per reference): bridge + tip + base; alar groove at the sides
dz += 0.008 * gauss(x, 0.014) * gauss(y - 0.105, 0.035) * front
dz += 0.018 * gauss(x, 0.013) * gauss(y - NOSE_TIP_Y, 0.010) * front
dz += 0.005 * gauss(np.abs(x) - NOSE_WING_X, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dx += 0.002 * np.sign(x) * gauss(np.abs(x) - NOSE_WING_X, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dz -= 0.002 * gauss(np.abs(x) - 0.022, 0.004) * gauss(y - 0.058, 0.009) * front
# nostril depressions (dark discs sit in these, see helper meshes)
for s in (-1, 1):
    dz -= 0.004 * gauss(x - s * NOSTRIL_X, 0.004) * gauss(y - NOSTRIL_Y, 0.004) * front
# brow ridge (kept low so it never pokes through the brow strip)
dz += 0.0025 * gauss(x, 0.045) * gauss(y - BROW_Y, 0.010) * front
# eye sockets (indent) — wide-set, low (reference eye line)
for s in (-1, 1):
    dz -= 0.007 * gauss(x - s * EYE_X, 0.017) * gauss(y - EYE_Y, 0.014) * front
# cheeks (full, round — child). Lateral dx uses a side mask, NOT the front
# mask: the silhouette (z ~ 0) is where width is decided.
side = smoothstep(z, -0.03, 0.01)
for s in (-1, 1):
    g = gauss(x - s * 0.046, 0.027) * gauss(y - 0.088, 0.028)
    dz += 0.007 * g * front
    dx += 0.003 * s * g * side
# philtrum ridge
dz += 0.002 * gauss(x, 0.004) * gauss(y - (MOUTH_Y + 0.011), 0.007) * front
# upper / lower lip (fuller than v1)
dz += 0.005 * gauss(x, 0.020) * gauss(y - (MOUTH_Y + 0.008), 0.006) * front
dz += 0.006 * gauss(x, 0.018) * gauss(y - (MOUTH_Y - 0.007), 0.007) * front
# mouth groove (thin horizontal slit)
groove = gauss(y - MOUTH_Y, 0.003) * (1 - smoothstep(np.abs(x), MOUTH_HALF - 0.003, MOUTH_HALF + 0.003))
dz -= 0.003 * groove * front
# chin (small)
dz += 0.003 * gauss(x, 0.016) * gauss(y - 0.024, 0.010) * front

neutral = p.copy()
neutral[:, 0] += dx
neutral[:, 2] += dz

# ---------------------------------------------------------------- v3 TPS deform
# Landmark deform (thin-plate spline): move the v2 head mesh to match the
# MediaPipe landmarks (landmarks_v3.json, de-rotated -7.62 deg so the pupil
# line is horizontal; see measurements.md v3 section). Measurements only —
# no texture, no projection. Coarse moves (mouth up, face narrower, nose
# wider) are already in the v3 constants above; the TPS adds the fine shape:
# eye almond outline, jaw oval, nose wings, and side-profile depth.
# Control points are SYMMETRIZED (left/right averaged) so the deform keeps
# the mesh mirror-symmetric. Back of head / crown / poles are anchors (0).
import json as _json
from scipy.interpolate import RBFInterpolator as _RBF

_frame = _json.load(open(os.path.join(HERE, "landmark_frame_v3.json")))
try:
    _lm2 = np.load(os.path.join(HERE, "landmarks_derotated_v3.npy"))  # 478x2, 0-1000
except FileNotFoundError:
    # regenerate the de-rotated landmarks from landmarks_v3.json (the .npy
    # is a derived binary and is not committed; the JSON is the source)
    _raw = _json.load(open(os.path.join(HERE, "landmarks_v3.json")))
    _pts = np.array([[p["x1000"], p["y1000"]] for p in _raw["landmarks"]])
    _ang = np.radians(_frame["tilt_deg"])
    _cen = np.array(_frame["centre"])
    _ca, _sa = np.cos(-_ang), np.sin(-_ang)
    _R = np.array([[_ca, -_sa], [_sa, _ca]])
    _lm2 = (_pts - _cen) @ _R.T + _cen
_CX = _frame["cx"]            # face centre x (de-rotated), 0-1000 units
_HAIR_Y = _frame["hair_y"]    # hairline y (visual grounding), 0-1000 units
_SCALE = _frame["scale"]      # metres per landmark unit (0.185 / face_h)


def _lm_to_mesh(i):
    x, y = _lm2[i]
    return np.array([(x - _CX) * _SCALE, 0.193 - (y - _HAIR_Y) * _SCALE])


def _nearest_front(mx, my):
    front = neutral[:, 2] > 0.02
    idx = np.where(front)[0]
    d2 = (neutral[idx, 0] - mx) ** 2 + (neutral[idx, 1] - my) ** 2
    return int(idx[np.argmin(d2)])


def _silhouette(mx, my):
    # vertex on the face outline at height my, on the side of mx:
    # max |x| at that height (the ellipsoid silhouette is at z ~ 0)
    for tol in (0.004, 0.008, 0.015):
        sel = np.where((np.abs(neutral[:, 1] - my) < tol)
                       & (neutral[:, 0] * mx > 0))[0]
        if len(sel):
            return int(sel[np.argmax(np.abs(neutral[sel, 0]))])
    return None


def _surf_z(mx, my):
    return neutral[_nearest_front(mx, my), 2]


# --- collect (source vertex, target position) pairs ---
_ctrl = {}  # vertex index -> target (averaged if hit twice)


def _add_pair(src, tgt):
    if src is None:
        return
    tgt = np.asarray(tgt, dtype=float)
    if src in _ctrl:
        _ctrl[src] = (_ctrl[src] + tgt) / 2.0
    else:
        _ctrl[src] = tgt


def _add_sym_pair(i_left, i_right, kind, y_lo=None, y_hi=None):
    """Symmetrized landmark pair -> two control points (one per side)."""
    pl, pr = _lm_to_mesh(i_left), _lm_to_mesh(i_right)
    tx = (abs(pl[0]) + abs(pr[0])) / 2.0
    ty = (pl[1] + pr[1]) / 2.0
    if y_lo is not None and not (y_lo <= ty <= y_hi):
        return
    for s, t in ((-1, (-tx, ty)), (1, (tx, ty))):
        if kind == "front":
            src = _nearest_front(t[0], t[1])
            _add_pair(src, [t[0], t[1], neutral[src, 2]])
        elif kind == "oval":
            src = _silhouette(t[0], t[1])
            if src is not None:
                _add_pair(src, [t[0], t[1], neutral[src, 2]])


# eye contours: the two rings are traversed in OPPOSITE directions
# (R ring: 33 outer -> 133 inner; L ring: 362 inner -> 263 outer), so the
# mirror partner of L[i] is R[(8-i) % 16] (outer mirrors to outer, inner
# to inner). Pairing ring[i] with ring[i] would average outer and inner
# corners together and wreck the eye shape.
_EYE_R = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
_EYE_L = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
for _i in range(16):
    _add_sym_pair(_EYE_L[_i], _EYE_R[(8 - _i) % 16], "front",
                  y_lo=0.095, y_hi=0.125)
# jaw oval (lower face outline), pairs by mirror index
_OVAL = [(127, 356), (234, 454), (132, 361), (58, 288), (172, 397),
         (136, 365), (150, 379), (149, 378), (176, 400), (148, 377)]
for _il, _ir in _OVAL:
    _add_sym_pair(_il, _ir, "oval", y_lo=0.005, y_hi=0.13)
# nose: wings + nostrils (front points, z kept)
for _il, _ir in [(358, 129), (327, 98)]:
    _add_sym_pair(_il, _ir, "front", y_lo=0.06, y_hi=0.12)
# nose bridge (centreline, z kept)
for _i in (168, 6):
    _p = _lm_to_mesh(_i)
    _s = _nearest_front(_p[0], _p[1])
    _add_pair(_s, [_p[0], _p[1], neutral[_s, 2]])

# --- side-profile depth (centreline z targets, relative to the FOREHEAD) ---
# Side view (grounding, 0-1000): nose tip x=368; forehead front 372 (+4u);
# upper lip 384 (+12u behind forehead); lower lip 389 (+17u); chin 396
# (+24u); face height 190u -> 1u = 0.000974 m.
# The mesh forehead ALREADY matches the side view (forehead z 0.0965 vs
# back-of-head + 0.2007 m depth), so the forehead anchors the profile and
# the nose tip / lips / chin move relative to it. (Anchoring on the nose
# tip instead dragged the whole face 13-20 mm forward — wrong.)
_FH_Z = _surf_z(0.0, 0.159)
_U = 0.000974  # metres per side-view unit
print(f"profile anchor: forehead z = {_FH_Z:.4f} m "
      f"(nose tip was {_surf_z(0.0, NOSE_TIP_Y):.4f})")
for _y, _dz in ((0.159, 0.0),                 # forehead front: pin
                (NOSE_TIP_Y, +4 * _U),        # nose tip: 4u in front of forehead
                (MOUTH_Y + 0.0038, -12 * _U),  # upper lip (y 0.0508)
                (MOUTH_Y - 0.0035, -17 * _U),  # lower lip (y 0.0435)
                (0.024, -24 * _U)):            # chin front
    _s = _nearest_front(0.0, _y)
    _add_pair(_s, [0.0, _y, _FH_Z + _dz])

# --- anchors: back of head (whole rings -> mirror-symmetric), poles ---
_anchor_idx = [top_pole, bot_pole]
for _j in range(n_ring):
    if _j % 2 == 0:
        _r = ring_start[_j]
        for _i in range(N_THETA):
            if neutral[_r + _i, 2] < -0.05:
                _anchor_idx.append(_r + _i)
    # crown cap
    if neutral[ring_start[_j], 1] > 0.21:
        for _i in range(N_THETA):
            _anchor_idx.append(ring_start[_j] + _i)
_anchor_idx = sorted(set(_anchor_idx))
for _a in _anchor_idx:
    _add_pair(_a, neutral[_a])

# --- symmetrize the control set (exact mirror symmetry of the deform) ---
# Nearest-vertex lookups and averaging can pick non-mirror partners, which
# left a 4.5 mm lopsided deform in the first v3 run. Force symmetry: for
# every control point also add its mirror partner with the mirrored target.
def _mirror_idx(v):
    if v == top_pole or v == bot_pole:
        return v
    _j = (v - 1) // N_THETA
    _r = ring_start[_j]
    return _r + (N_THETA - 1 - (v - _r))


_sym = {}
for _v, _t in _ctrl.items():
    _mv = _mirror_idx(_v)
    _mt = np.array([-_t[0], _t[1], _t[2]])
    for _k, _val in ((_v, _t), (_mv, _mt)):
        _sym[_k] = (_sym[_k] + _val) / 2.0 if _k in _sym else _val
_ctrl = _sym

_src_idx = np.array(sorted(_ctrl.keys()))
_src_xyz = neutral[_src_idx]
_tgt_xyz = np.array([_ctrl[i] for i in _src_idx])
# diagnostic: largest per-point displacements (where is the deform working?)
_dmag = np.linalg.norm(_tgt_xyz - _src_xyz, axis=1)
_top = np.argsort(_dmag)[-8:][::-1]
for _k in _top:
    _v = _src_idx[_k]
    print(f"  ctrl disp {float(_dmag[_k])*1000:5.1f} mm at vertex {_v} "
          f"src {np.round(_src_xyz[_k], 4)} -> tgt {np.round(_tgt_xyz[_k], 4)}")
print(f"TPS: {_src_idx.size} control points "
      f"({len(_ctrl) - len(_anchor_idx)} landmark, {len(_anchor_idx)} anchors)")

_rbf = _RBF(_src_xyz, _tgt_xyz - _src_xyz, kernel="thin_plate_spline",
            smoothing=0.0)
_disp = _rbf(neutral)
print("TPS max displacement (m):", np.round(np.abs(_disp).max(axis=0), 4),
      "| total max:", round(float(np.linalg.norm(_disp, axis=1).max()), 4))
# mirror symmetry of the displacement field (must stay ~0)
_worst = 0.0
for _j in range(n_ring):
    _r = ring_start[_j]
    _d = _disp[_r:_r + N_THETA]
    _dm = _d[::-1].copy()
    _dm[:, 0] *= -1
    _worst = max(_worst, float(np.abs(_d - _dm).max()))
_worst = max(_worst, abs(_disp[top_pole, 0]), abs(_disp[bot_pole, 0]))
print("TPS displacement mirror asymmetry (max abs, m):", round(_worst, 6))
neutral = neutral + _disp
print("TPS deform applied; nose tip z now:",
      round(float(_surf_z(0.0, NOSE_TIP_Y)), 4),
      "| forehead z:", round(float(_surf_z(0.0, 0.159)), 4))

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
    g = gauss(sx - s * 0.044, 0.024) * gauss(sy - 0.090, 0.022)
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
            y_top = (MOUTH_Y + 0.0065) - 0.0020 * u * u
            y_bot = (MOUTH_Y - 0.0015) + 0.0040 * u * u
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
        ear.vertices = ev + np.array([s * 0.076, 0.105, -0.037])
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
    mouth = sphere_mesh((0.0, MOUTH_Y - 0.0025, TEETH_Z - 0.008),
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


print("measured cheek half-width at y=0.098 (target 0.0787):",
      round(half_width_at(neutral, 0.098), 4))
print("measured jaw half-width at y=0.068 (target 0.0747):",
      round(half_width_at(neutral, 0.068), 4))
print("measured face width/height:",
      round(2 * half_width_at(neutral, 0.098) / 0.185, 3), "(target 0.850)")
print("measured jaw/cheek:",
      round(half_width_at(neutral, 0.068) / half_width_at(neutral, 0.098), 3),
      "(target 0.949)")
print("measured chin-side half-width at y=0.052 (target 0.0698):",
      round(half_width_at(neutral, 0.052), 4))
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
        render(meshes, os.path.join(RENDER_DIR, f"v3-{expr}-{vname}.png"), el, az)
# left profile (matches the reference side view, which shows her left side)
for expr, hv in (("neutral", neutral), ("smile", smile)):
    pm = build_parts(hv)
    meshes = [(m, c) for _, m, c in pm]
    render(meshes, os.path.join(RENDER_DIR, f"v3-{expr}-side-left.png"), 5, 180)

# wireframe (topology) views, neutral head only
hm = head_mesh_with(neutral)
for vname, (el, az) in (("front", views["front"]),
                        ("three-quarter", views["three-quarter"])):
    render([(hm, SKIN)], os.path.join(RENDER_DIR, f"v3-wireframe-{vname}.png"),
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


make_comparison(os.path.join(RENDER_DIR, "v3-smile-front.png"),
                os.path.join(RENDER_DIR, "v3-comparison-smile-front.png"),
                "v3 — smile render (front)")
make_comparison(os.path.join(RENDER_DIR, "v3-neutral-front.png"),
                os.path.join(RENDER_DIR, "v3-comparison-neutral-front.png"),
                "v3 — neutral render (front)")

# side-profile comparison: reference side view (head crop) vs v3 side render
SIDE_REF = ("/home/hatch/workspace/karma-face-proto/karma-face-prototype/"
            "reference-views/media-generation-karma-side-view-0-2087e30f-"
            "31f4-4b7b-afdd-cce92fe26ca1.webp")
side_im = Image.open(SIDE_REF).convert("RGB")
SW, SH = side_im.size  # 1584 x 1616; grounding coords are 0-1000
# head crop in 0-1000 coords: x 340..660, y 20..320 (nose tip -> hair/back)
side_crop = side_im.crop((int(340 / 1000 * SW), int(20 / 1000 * SH),
                          int(660 / 1000 * SW), int(320 / 1000 * SH)))


def make_comparison_side(render_path, out_path, label_right):
    left = fit_panel(side_crop)
    right = fit_panel(tight_crop(render_path))
    canvas = Image.new("RGB", (840, 470), "white")
    canvas.paste(left, (0, 40))
    canvas.paste(right, (420, 40))
    d = ImageDraw.Draw(canvas)
    d.text((10, 10), "Reference (side profile)", fill="black")
    d.text((430, 10), label_right, fill="black")
    d.line([(420, 40), (420, 460)], fill=(200, 200, 200), width=2)
    canvas.save(out_path)
    print("comparison written", out_path)


make_comparison_side(os.path.join(RENDER_DIR, "v3-neutral-side-left.png"),
                     os.path.join(RENDER_DIR, "v3-comparison-side.png"),
                     "v3 — neutral render (left profile)")

print("DONE")
