"""Karma 3D — Custom Topology face/head prototype, v6 (shader-eye round).
LIMITED test, not final.

v6 changes vs v5 (driven by Musa's own viewing + Insta-2's #750 review +
Insta 5's #745 finding — the separate eyeball hit its limit on both
tracks: her real eye opening + eyeball FAILED because the skin around
the eye protrudes ~17 mm, so she removed the eyeball and draws the eye
on a closed surface with a shader):
  - SHADER EYE: the separate eyeball / iris / catchlight / lid-shell
    meshes are GONE (10 meshes removed). The eye region is closed on
    the head surface (socket flattened 0.0085 -> 0.0025, no bulge) and
    the eye is PAINTED with VERTEX COLOURS (COLOR_0 on the Head mesh):
    almond opening (24.8 x 11.4 mm, landmark eye contour), white
    sclera, dark-brown iris (O 0.0176), pupil, white catchlight, dark
    upper lash line, subtle lower lid line; plus a slightly raised
    upper-lid edge RIDGE in the geometry just above the almond top.
    Head material base colour is white in the GLB so COLOR_0 shows
    true colours (material cloned in post-processing — the other skin
    meshes share the skin material and must stay skin-coloured).
    Subtle painted shading: nose-base shadow, under-lip shadow, soft
    cheek blush — all procedural vertex colours, no textures.
  - MOUTH: Cupid's bow strengthened (upper-lip bump bow factors and
    ribbon top-edge bow), lip LINE painted dark rose on the Lips mesh
    edge rows (COLOR_0 on Lips), ribbon corners softened (taper to
    0.12 at the ends). Smile less grinny: recess 0.013 -> 0.010,
    upper-lip rise 0.008 -> 0.006, lower-lip drop 0.005 -> 0.004
    (corners stay at the landmark +/-0.0343 @ y 0.0559); teeth colour
    near-white (0.98) so the band reads clean white, not grey.
  - NOSE: bridge 0.002 -> 0.003, tip sigma 0.010 -> 0.009, tip
    0.015 -> 0.016 (more defined), wings 0.006 -> 0.007, alar groove
    0.002 -> 0.003 — definition in the geometry, tip depth still
    +3.9 mm by the TPS pin (max-z overshoot recorded, not faked).
  - SIDE PROFILE: chin bump 0.004 -> 0.006 (stronger chin), chin
    underside flatten 0.65 -> 0.75 (rounder, less step); upper-lip
    bump 0.0065 -> 0.0050 and lower 0.0075 -> 0.0065 (less proud in
    profile — the v5 +4.4 mm residual).
  - BROWS: tapered, graduated shape (width 0.0052 inner -> 0.0010
    outer tip, arch 0.0035 -> 0.0045); POSITION STAYS y 0.131, 14.4 mm
    above the eye line — a hand-set mesh value, NOT a landmark
    measurement (see measurement-points.md).
  - Frame/numbers UNCHANGED: MediaPipe 478 landmarks, IPD 0.0708 m
    (measurement-points.md). No sculpting, no hair, no textures.

v5 changes (see measurements.md v5 section + README v5 section):
  - lips closed + volume + Cupid's bow; eyes smaller/deeper-set;
    back of head reduced; nose bridge/tip definition (measured tip
    depth kept by the TPS pin); ears repositioned to the front-photo
    tragus landmarks; jaw/chin-side tightened to the landmark oval.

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
  - v4 changes (see measurements.md v4 section + README v4 section):
    * v5 changes (see measurements.md v5 section + README v5 section):
      lips closed + volume + Cupid's bow; eyes smaller/deeper-set;
      back of head reduced; nose bridge/tip definition (measured tip
      depth kept by the TPS pin); ears repositioned to the front-photo
      tragus landmarks; jaw/chin-side tightened to the landmark oval.
    * NORMAL (smooth, from geometry) + TEXCOORD_0 (spherical/cylindrical
      UV) on EVERY mesh — head grid UV from (theta, phi); sphere-like
      parts spherical about their centre; teeth planar; ribbons
      (brows/lips) u-along/v-across; neck cylindrical. One u-wrap seam
      at the back, documented in README.
    * measurement iteration per Claude-2 #722 WITHIN the v3 landmark
      frame (measurements win on any conflict): fuller cheeks, rounder
      chin, smaller/deeper-set eyeballs, bigger iris (+4.8% vs measured,
      flagged), lids more open, smaller/shorter/rounder nose tip
      (measured tip depth kept by the TPS pin), ears moved out so they
      show past the cheeks.
    * NEW parts: Lips (separate pink mesh, own Smile morph sampled from
      the same field) and Neck (simple tapered stub, head mesh untouched).
    * NEW renders: orthographic projection, eye level, same camera +
      same face-region frame as the reference (front + side) so Insta 5
      can compare both versions like-for-like (#730).

Builds from scratch (no adult template, no MakeHuman, no ICT FaceKit, no
photo textures/projection). Solid colours only. Free tools only:
numpy + trimesh + pygltflib + matplotlib (+ PIL for the comparison images).

Outputs (in the same folder as this script):
  head.glb            — head + eyes + lids + brows + ears + nostrils + teeth
                        + mouth interior + lips + neck, Smile morph target
                        (Head + Lips), NORMAL + TEXCOORD_0 on every mesh
  renders/v6-*.png    — front / side / three-quarter, neutral + smile,
                        + wireframes, + reference-vs-render comparisons
                        (ortho, eye level, same camera/frame as reference)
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
# v6: no separate eyeball any more — the eye is painted (COLOR_0) on the
# closed head surface. IRIS_R is the PAINTED iris radius (O 0.0176,
# measured 0.0168, +4.8% deliberate #722 deviation, flagged as in v4/v5);
# EYE_A/EYE_B_* are the painted almond half-width/heights (landmark eye
# contour: width 0.0314, smiling-eye height 0.0111, neutral slit 0.0144).
IRIS_R = 0.0088
EYE_A = 0.0157                    # almond half-width (0.0314 / 2)
EYE_B_UP, EYE_B_LO = 0.0064, 0.0080  # almond half-height above/below centre (neutral slit 0.0144 — the v5 lid slit; the smiling-eye 0.0111 is the closed/squinting height, not the neutral one)
BROW_Y = 0.131                    # brow line (unchanged; MP brow pts unreliable)
NOSE_TIP_Y, NOSE_BASE_Y = 0.0693, 0.0653   # (v2: 0.067, 0.055)
NOSTRIL_X, NOSTRIL_Y = 0.0140, 0.0697      # nostril openings (v2: 0.010, 0.052)
NOSE_WING_X = 0.0235              # alar wings (v2 nose width was +/-0.0152)
MOUTH_Y = 0.0470                  # neutral mouth line (v2: 0.038)
MOUTH_HALF = 0.0270               # neutral mouth half-width (v2: 0.0275)
SMILE_HALF, SMILE_CORNER_Y = 0.0343, 0.0559  # smile corners (v2: 0.0349, 0.044)
EAR_X, EAR_Y, EAR_Z = 0.079, 0.100, -0.037  # v5: x 0.082->0.079, y 0.105->0.100
                                  # (front-photo tragus lm 234/454: x +/-0.0787,
                                  # y 0.098; v4 sat 3 mm out / 7 mm high);
                                  # v4: x 0.076->0.082 so the ears
                                  # show past the cheek line (0.0787)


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
# flatten the very bottom (chin underside) — v6: smooth factor blend
# (0.75 below, 1.0 at y=0.025) instead of a hard where() — the hard slope
# change left a visible shelf/notch at the chin underside in side view
p[:, 1] = 0.025 + (y - 0.025) * np.where(
    y < 0.025, 0.75 + 0.25 * smoothstep(y, 0.0, 0.025), 1.0)

# v5: back of head too big/round (Insta-2 #740) — reduce the back depth
# ~10% at the back pole (head depth ~0.205 -> ~0.194 m), blended in from
# z = -0.03. Applied BEFORE the TPS so the back-of-head anchors hold the
# reduced shape (they pin the post-reduction neutral). Front untouched.
p[:, 2] = p[:, 2] * (1 - 0.10 * smoothstep(-p[:, 2], 0.03, 0.09))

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
# v6: bridge/tip/wings strengthened so the nose reads from the FRONT, not
# just in profile (v5: two dark dots). Tip depth still +3.9 mm by the TPS
# pin — definition comes from the slope/tip kink and the alar groove, not
# from pushing the nose out.
dz += 0.003 * gauss(x, 0.011) * gauss(y - 0.105, 0.030) * front  # v6: bridge 0.002->0.003 (v5 cut it back because the bridge sat in front of the tip; the tip is now more defined, so a slightly stronger bridge reads without leading the profile)
dz += 0.0008 * gauss(x, 0.005) * gauss(y - 0.095, 0.028) * front  # v6: ridge trace 0.0005->0.0008
dz += 0.016 * gauss(x, 0.011) * gauss(y - NOSE_TIP_Y, 0.009) * front  # v6: tip 0.015->0.016, sigma 0.010->0.009 (more defined; max-z overshoot watched in verify_v6)
dz += 0.007 * gauss(np.abs(x) - NOSE_WING_X, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front  # v6: wings 0.006->0.007
dx += 0.002 * np.sign(x) * gauss(np.abs(x) - NOSE_WING_X, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dz -= 0.003 * gauss(np.abs(x) - 0.022, 0.004) * gauss(y - 0.058, 0.009) * front  # v6: alar groove 0.002->0.003 (wing/cheek separation from the front)
# nostril depressions (dark discs sit in these, see helper meshes)
for s in (-1, 1):
    dz -= 0.004 * gauss(x - s * NOSTRIL_X, 0.004) * gauss(y - NOSTRIL_Y, 0.004) * front
# brow ridge (kept low so it never pokes through the brow strip)
dz += 0.0025 * gauss(x, 0.045) * gauss(y - BROW_Y, 0.010) * front
# eye sockets — v6: SHALLOW dish only (0.0025, was 0.0085 in v5). The
# separate eyeball is gone; the eye is painted on the closed surface, so
# the socket must NOT be a hole — just a slight flattening where the
# almond sits, with no bulge (v5 eyeball stood 4.4 mm proud).
for s in (-1, 1):
    dz -= 0.0025 * gauss(x - s * EYE_X, 0.018) * gauss(y - EYE_Y, 0.014) * front
# v6: upper-lid edge ridge — a slight raised fold just above the almond
# top edge (replaces the lid shells; Insta 5's shader-eye approach).
# Ridge line follows the almond top curve + 2.2 mm, fading at the corners.
for s in (-1, 1):
    _dxl = x - s * EYE_X
    _yt = EYE_Y + EYE_B_UP * np.sqrt(np.clip(1 - (_dxl / EYE_A) ** 2, 0, None))
    dz += 0.0012 * gauss(y - (_yt + 0.0022), 0.0022) * (1 - smoothstep(np.abs(_dxl), 0.011, 0.015)) * front
# cheeks (full, round — child). Lateral dx uses a side mask, NOT the front
# mask: the silhouette (z ~ 0) is where width is decided.
side = smoothstep(z, -0.03, 0.01)
for s in (-1, 1):
    g = gauss(x - s * 0.046, 0.027) * gauss(y - 0.088, 0.022)  # v5: 0.028->0.022
    dz += 0.009 * g * front  # v4: cheeks fuller (0.007->0.009)
    dx += 0.0035 * s * g * side  # v5: 0.004->0.0035, y-sigma 0.028->0.022 (below)
# philtrum ridge
dz += 0.002 * gauss(x, 0.004) * gauss(y - (MOUTH_Y + 0.011), 0.007) * front
# upper / lower lip (fuller than v1)
# v6: LESS proud in profile (upper 0.0065->0.0050, lower 0.0075->0.0065 —
# the v5 +4.4 mm lip silhouette residual) but a STRONGER Cupid's bow on
# the upper lip: peaks at |x| ~ 0.009, dip at the centre (topology only,
# no sculpting)
_bow = 1 + 0.50 * gauss(np.abs(x) - 0.009, 0.005) - 0.45 * gauss(x, 0.004)
dz += 0.0035 * _bow * gauss(x, 0.019) * gauss(y - (MOUTH_Y + 0.008), 0.006) * front  # v6: upper lip bump 0.0065->0.0035 (second cut — the first cut to 0.0050 did not move the profile silhouette at all; the silhouette is set by the bump shoulders, so the amplitude is the lever)
dz += 0.0065 * gauss(x, 0.018) * gauss(y - (MOUTH_Y - 0.007), 0.007) * front
# mouth groove (thin horizontal slit)
groove = gauss(y - MOUTH_Y, 0.003) * (1 - smoothstep(np.abs(x), MOUTH_HALF - 0.003, MOUTH_HALF + 0.003))
dz -= 0.003 * groove * front
# chin (small)
dz += 0.006 * gauss(x, 0.016) * gauss(y - 0.024, 0.014) * front  # v6: chin stronger (0.004->0.006, sigma 0.012->0.014 — v5 chin read weak/recessed in profile)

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
                (MOUTH_Y + 0.008, -12 * _U),   # v5: upper-lip bump PEAK (y 0.055) — the bump sat 11 mm proud of this line (z 0.0969 vs target 0.0856) because only the 0.0508 point was pinned; the peak must sit on the same profile line or the lips jut out in side view
                (MOUTH_Y - 0.0035, -17 * _U),  # lower lip (y 0.0435)
                (0.024, -24 * _U)):            # chin front
    _s = _nearest_front(0.0, _y)
    _add_pair(_s, [0.0, _y, _FH_Z + _dz])
# v5 NOTE: shoulder pins (x +/-0.010 at y 0.055 and a second row at
# y 0.058) were tried and REVERTED — they moved the lip silhouette only
# 0.4 mm (0.0901 -> 0.0897) while pushing the nose-tip max-z up 0.7 mm
# (0.1025 -> 0.1032): the TPS field fights back. Residual recorded in
# measurements.md: lip silhouette 0.0901 vs target 0.0857 (+4.4 mm).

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
# v4: factored into smile_delta_fn(pts) so the separate Lips mesh can carry
# the SAME morph (its own "Smile" target, sampled delta) and track the
# mouth in smiled renders; the Head morph is unchanged in kind.
def smile_delta_fn(pts, recess=True):
    sx, sy, sz = pts[:, 0], pts[:, 1], pts[:, 2]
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
    # v6: less grinny than v5 — rise 0.008->0.006, drop 0.005->0.004, recess
    # 0.013->0.010 (corners stay at the landmark +/-0.0343 @ y 0.0559)
    g = gauss(sx, 0.020) * gauss(sy - 0.046, 0.007)
    my += 0.006 * g
    mz += 0.001 * g
    g = gauss(sx, 0.018) * gauss(sy - 0.031, 0.008)
    my += -0.004 * g
    mz += 0.001 * g
    # mouth OPENS: the mouth floor recesses so the teeth + dark interior placed
    # just behind the neutral groove floor become visible. Lip bands are
    # excluded so the lips themselves stay proud.
    if recess:
        # the mouth FLOOR opens; the lips themselves stay on the surface
        rec = (0.010 * gauss(sy - MOUTH_Y, 0.008)
               * (1 - smoothstep(np.abs(sx), 0.022, 0.028))  # keep corners proud
               * (1 - 0.6 * gauss(sy - 0.046, 0.004))
               * (1 - 0.6 * gauss(sy - 0.031, 0.004)))
        mz -= rec
    return np.stack([mx, my, mz], axis=1)


def lips_smile_delta_fn(pts):
    """Smile delta for the SEPARATE Lips mesh (v5). The head field
    (smile_delta_fn) cannot be reused for the wide v5 ribbons: its
    upper-lip-rise term peaks at y = MOUTH_Y - 0.001, exactly where the
    lower ribbon's top edge sits (0.0465), so in smile the lower ribbon
    ROSE instead of dropping, stretched into a tall pink slab and covered
    the teeth (v5 first build: no teeth visible in smile, unlike v4).
    This field splits cleanly at the mouth line: verts above it rise
    (+0.008, upper lip), verts below it drop (-0.005, lower lip), with
    the same corner up/out terms as the head field. Symmetric by
    construction (even in x)."""
    sx, sy, sz = pts[:, 0], pts[:, 1], pts[:, 2]
    mx = np.zeros_like(sx)
    my = np.zeros_like(sx)
    mz = np.zeros_like(sx)
    for s in (-1, 1):
        g = gauss(sx - s * MOUTH_HALF, 0.014) * gauss(sy - MOUTH_Y, 0.011)
        mx += s * (SMILE_HALF - MOUTH_HALF) * g
        my += (SMILE_CORNER_Y - MOUTH_Y) * g
        mz += 0.002 * g
    up = smoothstep(sy, MOUTH_Y - 0.001, MOUTH_Y + 0.001)
    my += up * 0.006 * gauss(sx, 0.020) + (1 - up) * (-0.004) * gauss(sx, 0.018)  # v6: rise 0.008->0.006, drop 0.005->0.004 (matches the head field)
    mz += 0.001 * gauss(sx, 0.020)
    return np.stack([mx, my, mz], axis=1)


morph_delta = smile_delta_fn(neutral)
smile = neutral + morph_delta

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
_nx, _ny, _nz = neutral[:, 0], neutral[:, 1], neutral[:, 2]
for s in (-1, 1):
    i = np.argmin((_nx - s * MOUTH_HALF) ** 2 + (_ny - MOUTH_Y) ** 2
                  + (_nz - 0.075) ** 2)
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
TEETH = (0.98, 0.98, 0.96)          # v6: near-white so the band reads clean white, not grey (was 0.95)
MOUTH_IN = (0.35, 0.08, 0.10)
LIPS = (0.85, 0.58, 0.52)          # v4: separate soft-pink lip colour
SHINE = (1.0, 1.0, 1.0)            # v4: iris catchlight (white)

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


# ---------------------------------------------------------------- v4: UV + normals helpers
def head_uv_grid():
    """UV for the head grid: cylindrical/spherical map from the grid
    parameters — u = theta (0..1 around, seam at the back, theta = +/-pi),
    v = phi (0 crown .. 1 chin). Poles pinned to u = 0.5. The u-wrap seam
    (one column of quads at the back interpolating u 1 -> 0) is inherent
    to a spherical map of a closed mesh; duplicating the seam column is
    left for the texturing pass."""
    uv = np.zeros((len(verts), 2))
    uv[top_pole] = [0.5, 0.0]
    for j in range(n_ring):
        r = ring_start[j]
        uv[r:r + N_THETA, 0] = s_th
        uv[r:r + N_THETA, 1] = s_phi[j]
    uv[bot_pole] = [0.5, 1.0]
    return uv


def sph_uv(verts_, centre):
    """Spherical UV about `centre` (direction -> u/v). Used for the
    sphere-like helper meshes (eyes, irises, ears, nostrils, lids,
    mouth interior, catchlights). Same wrap-seam caveat as the head."""
    d = np.asarray(verts_, dtype=float) - np.asarray(centre, dtype=float)
    n = np.linalg.norm(d, axis=1, keepdims=True)
    n[n == 0] = 1.0
    dn = d / n
    u = 0.5 + np.arctan2(dn[:, 0], dn[:, 2]) / (2 * np.pi)
    v = 0.5 - np.arcsin(np.clip(dn[:, 1], -1.0, 1.0)) / np.pi
    return np.stack([u, v], axis=1)


def planar_uv(verts_):
    """Planar UV from the mesh's own x/y extents (teeth patch)."""
    x, y = verts_[:, 0], verts_[:, 1]
    return np.stack([(x - x.min()) / max(x.max() - x.min(), 1e-9),
                     (y - y.min()) / max(y.max() - y.min(), 1e-9)], axis=1)


def strip_uv(verts_):
    """UV for ribbon meshes (brow strip, lip ribbons): 4 verts per station,
    u along the ribbon, v across it (top 1 / bottom 0, front and back)."""
    n = len(verts_) // 4
    u = np.repeat(np.linspace(0.0, 1.0, n), 4)
    v = np.tile([1.0, 0.0, 1.0, 0.0], n)
    return np.stack([u, v], axis=1)


def finish(mesh, uv, rgb):
    """Attach smooth normals + UV + PBR material (v4: every mesh carries
    NORMAL + TEXCOORD_0 in the exported GLB)."""
    mesh.vertex_normals  # compute + cache smooth normals
    mesh.visual = trimesh.visual.TextureVisuals(uv=np.asarray(uv, dtype=float))
    mesh.visual.material = pbr(rgb)
    return mesh


def lip_ribbon(y_centre, half_w_top, half_w_bot, bow=False):
    """One pink lip ribbon hugging the head surface (upper or lower lip).
    Same 4-verts-per-station construction as brow_strip; z sampled PER
    EDGE from the neutral surface + 0.0020 so it follows the lip bumps
    instead of floating over them. Width tapers toward the corners.
    v5: separate top/bottom half-widths so the two ribbons MEET at the
    mouth line (v4 left a ~10 mm gap reading as two flat strips); the
    upper ribbon's top edge carries a Cupid's bow (peaks at |x| ~ 0.009,
    dip at the centre); thickness 0.002 -> 0.0032 + extra front lift for
    lip volume. The 1 mm groove between the ribbons keeps the closed
    neutral mouth readable as a line, not a block."""
    n = 25
    x_half = 0.027
    t = np.linspace(0.0, 1.0, n)
    cx = -x_half + 2 * x_half * t
    bend = 0.004 * (np.abs(cx) / x_half) ** 2
    cy = y_centre + bend if y_centre > MOUTH_Y else y_centre - bend
    taper = 0.12 + 0.88 * np.sin(np.pi * t) ** 1.5  # v6: corners taper to 0.12 (was 0.35) — softer, pointed ends, no hard rectangles
    w_top = half_w_top * taper
    w_bot = half_w_bot * taper
    if bow:
        # Cupid's bow on the TOP edge only: peaks at |x| ~ 0.009, dip centre
        # v6: 0.30/-0.35 (the first pass 0.45/-0.50 read as a bat-wing)
        w_top = w_top * (1 + 0.30 * gauss(np.abs(cx) - 0.009, 0.005)
                         - 0.35 * gauss(cx, 0.004))
    th = 0.0032
    verts = []
    for i in range(n):
        zt = surface_z_at(cx[i], cy[i] + w_top[i]) + 0.0020
        zb = surface_z_at(cx[i], cy[i] - w_bot[i]) + 0.0020
        verts.append([cx[i], cy[i] + w_top[i], zt + th / 2])
        verts.append([cx[i], cy[i] - w_bot[i], zb + th / 2])
        verts.append([cx[i], cy[i] + w_top[i], zt - th / 2])
        verts.append([cx[i], cy[i] - w_bot[i], zb - th / 2])
    verts = np.array(verts, dtype=float)
    quads = []
    for i in range(n - 1):
        a, b = 4 * i, 4 * (i + 1)
        quads += [(a + 0, a + 1, b + 1), (a + 0, b + 1, b + 0)]
        quads += [(a + 2, b + 2, b + 3), (a + 2, b + 3, a + 3)]
        quads += [(a + 0, b + 0, b + 2), (a + 0, b + 2, a + 2)]
        quads += [(a + 1, a + 3, b + 3), (a + 1, b + 3, b + 1)]
    quads += [(0, 2, 3), (0, 3, 1)]
    e = 4 * (n - 1)
    quads += [(e + 0, e + 1, e + 3), (e + 0, e + 3, e + 2)]
    return verts, np.array(quads)


def lip_patch():
    """Pink lips: upper + lower ribbons merged into one mesh ("Lips",
    separate material, cleanly separable from the skin). Carries its own
    Smile morph target (sampled from smile_delta_fn) so it tracks the
    mouth when smiled."""
    # v5: upper spans MOUTH_Y+0.0005 .. +0.0135 (bowed top edge), lower
    # spans MOUTH_Y-0.0005 .. -0.012 — the ribbons meet at the mouth line
    # with a 1 mm groove between them (v4: 0.0528 vs 0.0425, ~10 mm gap).
    vu, fu = lip_ribbon(MOUTH_Y + 0.007, 0.0065, 0.0065, bow=True)
    vl, fl = lip_ribbon(MOUTH_Y - 0.006, 0.0055, 0.0060)
    verts = np.vstack([vu, vl])
    faces = np.vstack([fu, fl + len(vu)])
    return trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)


def neck_stub():
    """Simple neck stub (v4): tapered open cylinder from inside the head
    (y = 0.020, r = 0.020 — inside the chin outline) down to y = -0.050.
    Separate mesh, skin material. Head-only scope kept: the head mesh is
    untouched; the stub only gives the rig something to join to.
    Cylindrical UV (u around, v along); one u-wrap seam at the back."""
    n = 24
    rings = [(0.020, 0.020), (-0.015, 0.0215), (-0.050, 0.0230)]
    th = np.linspace(0.0, 2 * np.pi, n, endpoint=False)
    verts, uvs = [], []
    for ri, (y, r) in enumerate(rings):
        for k in range(n):
            verts.append([r * np.sin(th[k]), y, r * np.cos(th[k])])
            uvs.append([k / n, ri / (len(rings) - 1)])
    faces = []
    for ri in range(len(rings) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            a, b = ri * n + k, ri * n + k2
            c, d = (ri + 1) * n + k, (ri + 1) * n + k2
            faces.append([a, c, d])
            faces.append([a, d, b])
    mesh = trimesh.Trimesh(vertices=np.array(verts),
                           faces=np.array(faces), process=False)
    return mesh, np.array(uvs)


def lid_shell(eye_center, radius, upper=True):
    """Partial-sphere shell over the eyeball: upper lid (rim just above the
    iris top) or lower lid (thin crescent). Open shell, skin coloured."""
    ball = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    v = ball.vertices * radius + np.array(eye_center)
    d = ball.vertices  # unit directions from the eye centre
    if upper:
        keep = (d[:, 1] > 0.34) & (d[:, 2] > 0.0)  # v4: 0.30->0.34, lid more open
    else:
        keep = (d[:, 1] < -0.44) & (d[:, 2] > 0.15)  # v4: -0.40->-0.44, lid more open
    f = ball.faces
    ok = keep[f].all(axis=1)
    f2 = f[ok]
    used = np.unique(f2)
    remap = np.full(len(v), -1, dtype=int)
    remap[used] = np.arange(len(used))
    return trimesh.Trimesh(vertices=v[used], faces=remap[f2], process=False)


def brow_strip(s):
    """Arched brow: thin solid ribbon following the brow line, sitting on
    the face surface. Inner end +/-0.017 m, outer end +/-0.057 m, peak arch
    +0.0035 m. Dark brown."""
    n = 25
    t = np.linspace(0.0, 1.0, n)
    cx = s * (0.017 + (0.057 - 0.017) * t)
    cy = BROW_Y + 0.0015 + (0.1285 - 0.1325) * t + 0.0045 * np.sin(np.pi * t)  # v6: arch 0.0035->0.0045
    # v4: z sampled per EDGE (top/bottom) from the surface, not per
    # station: the surface curves across the ribbon width, and the
    # station-centre value floated the outer ends off the face in v3.
    # v6: TAPERED, graduated width — 0.0034 inner/middle, tapering to a
    # 0.0010 point at the outer tip (v5: flat 0.0045 strip, diagonal,
    # read as a frown). POSITION STAYS: y 0.131, hand-set, NOT a
    # landmark measurement.
    w = 0.0052 * (1 - 0.70 * t) * (0.65 + 0.35 * np.sin(np.pi * t))
    th = 0.003
    # 4 verts per station: top-front, bottom-front, top-back, bottom-back
    verts = []
    for i in range(n):
        zt = surface_z_at(cx[i], cy[i] + w[i] / 2) + 0.0015
        zb = surface_z_at(cx[i], cy[i] - w[i] / 2) + 0.0015
        verts.append([cx[i], cy[i] + w[i] / 2, zt + th / 2])
        verts.append([cx[i], cy[i] - w[i] / 2, zb + th / 2])
        verts.append([cx[i], cy[i] + w[i] / 2, zt - th / 2])
        verts.append([cx[i], cy[i] - w[i] / 2, zb - th / 2])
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
    so it reads from the front in the GLB.
    v4: the doubled faces cancel trimesh's averaged vertex normals to ~0,
    so the normals are taken from the single-sided mesh first (and
    negated: this winding gives -Z, the front is +Z) and assigned."""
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
    single = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
    front_normals = -np.array(single.vertex_normals)
    faces = np.vstack([faces, faces[:, ::-1]])  # double-sided
    m = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
    m.vertex_normals = front_normals
    return m


# ---------------------------------------------------------------- v6: vertex-colour painting (shader eye)
# The eye is painted on the closed head surface (COLOR_0 in the GLB) —
# all procedural, no textures, no photo projection. Colours are per
# vertex index, so they follow the vertices into the Smile morph.
# The head grid is ~4 mm per vertex near the eye, so every boundary is
# anti-aliased with a smoothstep band (~1 vertex) instead of a hard edge.
EYE_PUPIL_R = 0.0045
EYE_SHINE_R = 0.0028
EYE_SHINE_OFF = 0.0040  # catchlight offset from the eye centre: toward the
# nose (dx = -s*OFF) and up (dy = +OFF). The first pass used a fixed
# dx = -0.0028 for BOTH eyes, so the shine landed nose-side on the right
# eye and temple-side on the left — and on the right eye it hit the
# central vertex, making one pupil half-white (asymmetric). It also sat
# too close to the centre; OFF 0.0040 puts it in the upper-inner iris.
C_SCLERA = (0.94, 0.94, 0.92)
C_IRIS = (0.25, 0.15, 0.08)       # dark brown
C_PUPIL = (0.06, 0.04, 0.03)
C_LASH = (0.12, 0.08, 0.05)
C_LIPLINE = (0.68, 0.38, 0.34)    # dark rose lip line (lighter than the first pass — the 0.55 line made the whole mouth read maroon)


def _blend(cols, color, w):
    """cols (N,3) blended toward `color` by weight w (N,) in [0,1]."""
    w = np.clip(np.asarray(w, dtype=float), 0.0, 1.0)[:, None]
    return cols * (1.0 - w) + np.asarray(color, dtype=float) * w


def paint_head_colors(pos):
    """Per-vertex RGB for the Head mesh (neutral positions, post-TPS)."""
    cols = np.tile(np.asarray(SKIN, dtype=float), (len(pos), 1))
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    front = (z > 0.02).astype(float)
    for s in (-1, 1):
        dx = x - s * EYE_X
        dy = y - EYE_Y
        b = np.where(dy >= 0, EYE_B_UP, EYE_B_LO)
        # almond outline: superellipse exponent 1.8 (pointed corners),
        # flatter on top (upper lid), rounder below
        e = (np.abs(dx) / EYE_A) ** 1.8 + (np.abs(dy) / b) ** 1.8
        e = e ** (1.0 / 1.8)
        r = np.sqrt(dx * dx + dy * dy)
        # sclera inside the almond (sharper edge than the first pass —
        # the wide 0.92 band muddied the whole eye into a brown smudge)
        cols = _blend(cols, C_SCLERA,
                      (1 - smoothstep(e, 0.96, 1.0)) * front)
        # iris disc, clipped by the almond (its top/bottom hide behind lids)
        cols = _blend(cols, C_IRIS,
                      (1 - smoothstep(r, IRIS_R - 0.0006, IRIS_R + 0.0006))
                      * (1 - smoothstep(e, 0.94, 1.0)) * front)
        # pupil
        cols = _blend(cols, C_PUPIL,
                      (1 - smoothstep(r, EYE_PUPIL_R - 0.0012,
                                     EYE_PUPIL_R + 0.0012)) * front)
        # catchlight (replaces the IrisShine mesh) — mirrored per eye,
        # nose-side and up, clear of the central (pupil) vertex
        r2 = np.sqrt((dx + s * EYE_SHINE_OFF) ** 2
                     + (dy - EYE_SHINE_OFF) ** 2)
        cols = _blend(cols, (1.0, 1.0, 1.0),
                      (1 - smoothstep(r2, EYE_SHINE_R - 0.0008,
                                     EYE_SHINE_R + 0.0008)) * front)
        # upper lash line: dark band along the upper almond edge
        cols = _blend(cols, C_LASH,
                      smoothstep(e, 0.90, 0.97)
                      * (1 - smoothstep(e, 1.00, 1.05))
                      * smoothstep(dy, 0.0005, 0.002) * front)
        # lower lid line: very subtle
        cols = _blend(cols, (0.82, 0.62, 0.52),
                      smoothstep(e, 0.90, 0.97)
                      * (1 - smoothstep(e, 0.99, 1.03))
                      * smoothstep(-dy, 0.0005, 0.002) * front * 0.7)
    # subtle painted shading (procedural, no texture):
    # nose bridge highlight + alar-groove shadow (helps the nose read
    # from the front; the v5 nose was two dots)
    w = gauss(x, 0.006) * gauss(y - 0.090, 0.016) * front
    cols = _blend(cols, (1.0, 0.88, 0.78), w * 0.30)
    for s in (-1, 1):
        w = (gauss(np.abs(x) - 0.022, 0.004) * gauss(y - 0.058, 0.009)
             * front)
        cols = cols * (1.0 - 0.06 * w[:, None])
    # shadow under the nose base
    w = gauss(x, 0.009) * gauss(y - 0.062, 0.004) * front
    cols = cols * (1.0 - 0.07 * w[:, None])
    # shadow under the lower lip
    w = gauss(x, 0.010) * gauss(y - 0.038, 0.004) * front
    cols = cols * (1.0 - 0.05 * w[:, None])
    # soft cheek blush — centred LOW on the cheek (0.082) and tight, so it
    # never reaches the eye: the first pass (centre 0.088, wide) lightened
    # the pupils by 10% (diagnostic: central vertex 0.15, not 0.06)
    for s in (-1, 1):
        w = (gauss(x - s * 0.048, 0.016) * gauss(y - 0.082, 0.013)
             * front)
        cols = _blend(cols, (0.96, 0.68, 0.58), w * 0.30)
    return cols


def paint_lips_colors(lips_verts):
    """Per-vertex RGB for the Lips mesh: pink, with the lip LINE painted
    dark rose on the two edge rows that meet at the mouth groove (upper
    ribbon bottom edge + lower ribbon top edge). Ribbon layout: 4 verts
    per station [top-front, bottom-front, top-back, bottom-back]; upper
    ribbon is verts 0..99, lower is 100..199."""
    cols = np.tile(np.asarray(LIPS, dtype=float), (len(lips_verts), 1))
    n = len(lips_verts)
    upper = np.arange(n) < 100
    idx_in_ribbon = np.arange(n) % 4
    # lip line on the FRONT-face edge rows only (upper ribbon bottom-front
    # idx 1, lower ribbon top-front idx 0). The first pass painted the
    # back rows too (100/200 verts dark) and the whole mouth read maroon.
    is_line = ((upper & (idx_in_ribbon == 1))
               | ((~upper) & (idx_in_ribbon == 0)))
    cols[is_line] = np.asarray(C_LIPLINE, dtype=float)
    return cols


def build_parts(head_verts, smile=False):
    """All meshes for one expression (head_verts = neutral or smile).
    Used identically for the GLB export and the renders.
    v6: NO separate eye meshes — the eye is painted (COLOR_0) on the
    closed head surface, with a raised upper-lid ridge in the geometry.
    Head and Lips carry per-vertex colours (4th return element);
    every other mesh is a solid colour (None). If smile=True the Lips
    mesh is displaced by the same smile field as the Head morph."""
    parts4 = [("Head", trimesh.Trimesh(vertices=head_verts, faces=faces,
                                        process=False),
               SKIN, head_uv_grid(),
               paint_head_colors(neutral))]
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        brow = brow_strip(s)
        parts4.append((f"Brow{side}", brow, BROW, strip_uv(brow.vertices), None))
        ear_c = (s * EAR_X, EAR_Y, EAR_Z)
        ear = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
        ev = ear.vertices.copy()
        ev[:, 0] *= 0.009
        ev[:, 1] *= 0.024
        ev[:, 2] *= 0.013
        ev[:, 0] += np.where(ev[:, 1] > 0, -0.002 * (ev[:, 1] / 0.024), 0)
        ear.vertices = ev + np.array(ear_c)
        parts4.append((f"Ear{side}", ear, SKIN, sph_uv(ear.vertices, ear_c), None))
        nz = surface_z_at(s * NOSTRIL_X, NOSTRIL_Y) - 0.0008
        nos_c = (s * NOSTRIL_X, NOSTRIL_Y, nz)
        nos = sphere_mesh(nos_c, (0.0035, 0.0028, 0.0018), 1)
        parts4.append((f"Nostril{side}", nos, NOSTRIL, sph_uv(nos.vertices, nos_c), None))
    lips = lip_patch()
    if smile:
        # lips follow the lip rise/drop + corners, NOT the floor recess
        # (v5: lips_smile_delta_fn — the head field stretched the wide
        # ribbons over the teeth; see its docstring)
        lips.vertices = (np.asarray(lips.vertices)
                         + lips_smile_delta_fn(np.asarray(lips.vertices)))
    parts4.append(("Lips", lips, LIPS, strip_uv(lips.vertices),
                   paint_lips_colors(np.asarray(lips.vertices))))
    teeth = teeth_patch()
    parts4.append(("Teeth", teeth, TEETH, planar_uv(teeth.vertices), None))
    mouth_c = (0.0, MOUTH_Y - 0.0025, TEETH_Z - 0.008)
    mouth = sphere_mesh(mouth_c, (0.019, 0.0045, 0.005), 2)
    parts4.append(("MouthInterior", mouth, MOUTH_IN,
                   sph_uv(mouth.vertices, mouth_c), None))
    neck, neck_uv = neck_stub()
    parts4.append(("Neck", neck, SKIN, neck_uv, None))
    return [(name, finish(mesh, uv, rgb), rgb, vcol)
            for name, mesh, rgb, uv, vcol in parts4]


parts = build_parts(neutral)

# ---------------------------------------------------------------- export GLB
scene = trimesh.Scene()
for name, mesh, _, _ in parts:
    mesh.metadata["name"] = name
    scene.add_geometry(mesh, geom_name=name)
scene.export(OUT_GLB, file_type="glb")
print("exported", OUT_GLB)

# inject the Smile morph targets with pygltflib: Head (full delta) and
# Lips (same field sampled at the lip vertices, so the separate lip mesh
# tracks the mouth). v4: two targets, same name "Smile".
from pygltflib import GLTF2, Accessor, BufferView

gltf = GLTF2().load(OUT_GLB)
head_idx = next(i for i, m in enumerate(gltf.meshes) if m.name == "Head")


def _append_morph(mesh_name, delta):
    idx = next(i for i, m in enumerate(gltf.meshes) if m.name == mesh_name)
    prim = gltf.meshes[idx].primitives[0]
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
    gltf.meshes[idx].extras = {"targetNames": ["Smile"]}
    gltf.set_binary_blob(blob + delta_bytes)
    print(f"morph target 'Smile' injected on {mesh_name} "
          f"({len(delta)} verts, max |delta| "
          f"{float(np.abs(delta).max()):.4f} m)")


lips_mesh = next(m for n, m, _, _ in parts if n == "Lips")
lips_delta = lips_smile_delta_fn(np.asarray(lips_mesh.vertices))


def _append_color0(mesh_name, colors):
    """Attach per-vertex RGBA colours (COLOR_0) to a mesh in the exported
    GLB, and clone its material to white so the colours show true.
    trimesh dedupes identical materials on export, so the Head shares
    its skin material with the ears/neck — changing it in place would
    turn them white too. The clone is Head-only (same for Lips, whose
    pink is otherwise unique)."""
    from pygltflib import Material, PbrMetallicRoughness
    idx = next(i for i, m in enumerate(gltf.meshes) if m.name == mesh_name)
    prim = gltf.meshes[idx].primitives[0]
    rgba = np.zeros((len(colors), 4), dtype="<f4")
    rgba[:, :3] = np.asarray(colors, dtype=float)
    rgba[:, 3] = 1.0
    blob = gltf.binary_blob()
    new_off = len(blob)
    pad = (4 - (new_off % 4)) % 4
    blob = blob + b"\x00" * pad
    new_off += pad
    color_bytes = rgba.tobytes()
    gltf.bufferViews.append(BufferView(buffer=0, byteOffset=new_off,
                                       byteLength=len(color_bytes)))
    gltf.accessors.append(Accessor(
        bufferView=len(gltf.bufferViews) - 1, componentType=5126,
        count=len(colors), type="VEC4",
        min=rgba.min(axis=0).tolist(), max=rgba.max(axis=0).tolist()))
    prim.attributes.COLOR_0 = len(gltf.accessors) - 1
    orig = gltf.materials[prim.material]
    pbr = orig.pbrMetallicRoughness
    gltf.materials.append(Material(pbrMetallicRoughness=PbrMetallicRoughness(
        baseColorFactor=[1.0, 1.0, 1.0, 1.0],
        metallicFactor=pbr.metallicFactor if pbr is not None else 0.0,
        roughnessFactor=pbr.roughnessFactor if pbr is not None else 1.0)))
    prim.material = len(gltf.materials) - 1
    gltf.set_binary_blob(blob + color_bytes)
    print(f"COLOR_0 injected on {mesh_name} ({len(colors)} verts, "
          f"material cloned to white)")


head_colors = next(vc for n, _, _, vc in parts if n == "Head")
lips_colors = next(vc for n, _, _, vc in parts if n == "Lips")
_append_morph("Head", morph_delta)
_append_morph("Lips", lips_delta)
_append_color0("Head", head_colors)
_append_color0("Lips", lips_colors)
gltf.save(OUT_GLB)
print("morph targets 'Smile' injected (Head + Lips)")
print("COLOR_0 injected (Head + Lips)")

# ---------------------------------------------------------------- validation
g2 = GLTF2().load(OUT_GLB)
p2 = g2.meshes[head_idx].primitives[0]
print("morph targets on read-back:", p2.targets)
total_tris = 0
for name, mesh, _, _ in parts:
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
print("v6 ear outer edge x:", round(EAR_X + 0.009, 4),
      "| cheek half-width 0.0787 -> ears visible from front:",
      bool(EAR_X + 0.009 > 0.0787))
print("v6 painted iris diameter:", round(2 * IRIS_R, 4),
      "(painted, measured 0.0168; +4.8% deliberate, see measurements.md v4)")
print("v6 painted eye opening: almond", round(2 * EYE_A, 4), "x",
      round(EYE_B_UP + EYE_B_LO, 4),
      "m (landmark contour 0.0314 x 0.0111; neutral slit 0.0144)")
# v6: no eyeball any more — the eye surface is the closed head surface.
_sel = neutral[(np.abs(neutral[:, 0] - 0.0354) < 0.004)
               & (np.abs(neutral[:, 1] - 0.1128) < 0.004)]
print("v6 eye surface z near eye centre:", round(float(_sel[:, 2].max()), 4),
      "(v5 eyeball front was 0.0885 — closed surface, no bulge)")
print("v6 head depth (forehead z to back z):",
      round(float(neutral[:, 2].max() - neutral[:, 2].min()), 4))
print("v6 lips: upper ribbon y span",
      round(float(lips_mesh.vertices[:, 1].min()), 4), "..",
      round(float(lips_mesh.vertices[:, 1].max()), 4))
print("v6 lips mesh: separate pink mesh, own Smile morph, closed at the line, Cupid bow, lip line,",
      len(lips_mesh.vertices), "verts /", len(lips_mesh.faces), "tris")
print("v6 neck stub: y 0.020 -> -0.050, r 0.020 -> 0.023 (unchanged)")
# v6: painted-eye vertex counts (COLOR_0) + lip/chin profile
_hc = next(vc for n, _, _, vc in parts if n == "Head")
_lc = next(vc for n, _, _, vc in parts if n == "Lips")


def _count_near(col, target, tol=0.06):
    return int((np.abs(col - np.asarray(target)).max(axis=1) < tol).sum())


print("v6 painted eye (Head COLOR_0): sclera verts:",
      _count_near(_hc, C_SCLERA), "| iris verts:", _count_near(_hc, C_IRIS),
      "| pupil verts:", _count_near(_hc, C_PUPIL), "| lash verts:",
      _count_near(_hc, C_LASH))
print("v6 lip line (Lips COLOR_0): dark-rose verts:",
      _count_near(_lc, C_LIPLINE))
_fh = neutral[(neutral[:, 2] > 0.02) & (np.abs(neutral[:, 1] - 0.159) < 0.004)
              & (np.abs(neutral[:, 0]) < 0.01)][:, 2].max()
_lip = neutral[(neutral[:, 2] > 0.02) & (np.abs(neutral[:, 1] - 0.055) < 0.004)
               & (np.abs(neutral[:, 0]) < 0.01)][:, 2].max()
print("v6 lip silhouette z @y=0.055:", round(float(_lip), 4),
      "vs forehead", round(float(_fh), 4), "->",
      round(float((_lip - _fh) * 1000), 1),
      "mm (target -11.7 mm = 12u behind forehead; v5 residual +4.4 mm)")
_chin = neutral[(neutral[:, 2] > 0.02) & (np.abs(neutral[:, 1] - 0.024) < 0.004)
                & (np.abs(neutral[:, 0]) < 0.01)][:, 2].max()
print("v6 chin front z @y=0.024:", round(float(_chin), 4), "->",
      round(float((_chin - _fh) * 1000), 1),
      "mm vs forehead (target -23.4 mm = 24u behind; v5 +1.9 mm residual)")

# ---------------------------------------------------------------- renders
# v4 camera matching (Insta 5 #730): comparisons use the SAME CAMERA as the
# reference photo, front and side, so both versions can be compared
# like-for-like:
#   - Orthographic projection (ax.set_proj_type('ortho')): the reference
#     is a full-body photo taken from a few metres away, i.e. near-ortho
#     with only mild perspective. Matplotlib's default perspective
#     (focal_length 1.0) exaggerates the nose; ortho is the closest
#     honest match available here. Remaining difference: the photo keeps
#     a small amount of true perspective (nose slightly larger); the
#     focal length of the original shot is unknown.
#   - Eye level: elev 0 (v3 used elev 5, looking slightly down).
#   - Front: azim 90 (dead-on). Left profile (matching the reference
#     side view): azim 180.
#   - Framing: the comparison renders use the SAME face-region frame as
#     the reference crops, in the same units: front x = face centre
#     +/-110 landmark units, y = hairline-18u .. chin+2u; side x =
#     nose-tip-28u .. hair-back+16u (ref crop 340..660), y =
#     hairline-18u .. chin+2u. Both panels are scaled to the same
#     px-per-unit (panel_from_frame), so the face lands at the same
#     scale in both — v3's fit_panel normalised each side by its own
#     bounding box instead, and its front crop was asymmetric (15u
#     margin left, 43u right) while its side crop (y 20..320) included
#     ~95u of hair above the hairline that the bald render cannot fill.
#   - Head tilt: the reference front head is tilted (pupil line -7.62 deg,
#     landmark_frame_v3.json). The mesh is built upright (de-rotated
#     frame); the front comparison ROTATES the render panel by the same
#     tilt so the pupil lines coincide (PIL rotate +7.62 deg CCW —
#     verified visually against the reference panel).
#   - Box aspect is set from the axis-limit ranges so 1 m = the same
#     number of pixels on every axis (v3 used a fixed (1,1,1.15), which
#     stretched the head ~7% vertically).
LIGHT = np.array([0.4, 0.75, 0.6])  # in matplotlib coords (x, y=head-Z, z=head-Y)
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def shade_color(base, normal):
    d = np.clip(np.dot(normal, LIGHT), 0.0, 1.0)
    f = 0.62 + 0.38 * d
    return tuple(min(1.0, c * f) for c in base)


def _clip_poly(poly, axis, val, keep_above):
    # Sutherland-Hodgman clip of one polygon against a single plane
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
    # Clip triangles (T,3,3) + per-face colours against (axis, lo, hi)
    # planes in the same coords as tris. Clipped triangles stay in the
    # original plane, so their colour (from the face normal) is unchanged.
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
    # Merge all parts into ONE mesh so matplotlib's per-triangle depth sort
    # works across parts (separate collections hide the eyes behind the head).
    all_v, all_f, all_c = [], [], []
    offset = 0
    for mesh, base, vcol in meshes:
        v = mesh.vertices
        f_local = mesh.faces
        f = f_local + offset
        offset += len(v)
        all_v.append(v)
        all_f.append(f)
        if not wire:
            fn = mesh.face_normals[:, [0, 2, 1]]  # to matplotlib coords
            if vcol is not None:
                # v6: per-face colour = mean of the face's vertex colours
                # (painted eye / lip line), then shaded like the rest
                fc = np.asarray(vcol)[f_local].mean(axis=1)
                all_c.append(np.array([shade_color(tuple(c), n)
                                       for c, n in zip(fc, fn)]))
            else:
                all_c.append(np.array([shade_color(base, n) for n in fn]))
    V = np.vstack(all_v)
    F = np.vstack(all_f)
    tris = V[F][:, :, [0, 2, 1]]  # matplotlib 3D uses Z as up; head uses Y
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


def head_mesh_with(verts_):
    m = trimesh.Trimesh(vertices=verts_, faces=faces, process=False)
    m.vertex_normals
    return m


# face-region frame (landmark units -> metres, _SCALE = 0.00094214 m/u):
# front: x = cx +/- 110u, y = hairline-18u .. chin+2u
_FACE_HALF_W = 110 * _SCALE          # 0.1036 m
_FACE_Y0 = 0.008 - 2 * _SCALE        # 0.0061 m (chin - 2u)
_FACE_Y1 = 0.193 + 18 * _SCALE       # 0.2100 m (hairline + 18u)
# side: z from nose tip (0.1033 m) back/forward in side-image units
# (0.000974 m/u): x 340..660 of the side crop
_SIDE_Z0 = 0.1033 - (660 - 368) * 0.000974   # -0.1811 m (back)
_SIDE_Z1 = 0.1033 + (368 - 340) * 0.000974  # 0.1306 m (front of nose)

views = {"front": (0, 90), "side": (0, 0), "side-left": (0, 180),
         "three-quarter": (12, 45)}
# matplotlib: after the Y/Z swap, head-front (+Z) is matplotlib +Y, so the
# front view needs the camera on +Y (azim 90); side view from +X (azim 0).
for expr, hv, sm in (("neutral", neutral, False), ("smile", smile, True)):
    pm = build_parts(hv, smile=sm)
    meshes = [(m, c, vc) for _, m, c, vc in pm]
    for vname, (el, az) in views.items():
        render(meshes, os.path.join(RENDER_DIR, f"v6-{expr}-{vname}.png"), el, az)
    # face-framed renders for the comparisons (same camera, face region).
    # Triangles are CLIPPED to the frame (matplotlib 3D does not clip to
    # the axis limits, so limits alone would leave the crown + neck in
    # the image and break the shared-frame scale). The neck is excluded:
    # it lies below the frame by definition.
    ff = [(m, c, vc) for n, m, c, vc in pm if n != "Neck"]
    render(ff, os.path.join(RENDER_DIR, f"v6-{expr}-front-faceframe.png"),
           0, 90, xlim=(-_FACE_HALF_W, _FACE_HALF_W), zlim=(_FACE_Y0, _FACE_Y1),
           clip=[(0, -_FACE_HALF_W, _FACE_HALF_W), (2, _FACE_Y0, _FACE_Y1)])
    render(ff, os.path.join(RENDER_DIR, f"v6-{expr}-side-left-faceframe.png"),
           0, 180, ylim=(_SIDE_Z0, _SIDE_Z1), zlim=(_FACE_Y0, _FACE_Y1),
           clip=[(1, _SIDE_Z0, _SIDE_Z1), (2, _FACE_Y0, _FACE_Y1)])

# wireframe (topology) views, neutral head only
hm = head_mesh_with(neutral)
for vname, (el, az) in (("front", views["front"]),
                        ("three-quarter", views["three-quarter"])):
    render([(hm, SKIN, None)], os.path.join(RENDER_DIR, f"v6-wireframe-{vname}.png"),
           el, az, wire=True)

# ---------------------------------------------------------------- comparisons
# Reference face crop (left) vs front render, SAME face-region frame on
# both sides (see header comment). Built with PIL.
from PIL import Image, ImageDraw

REF = "/home/hatch/workspace/user/files/grok_image_1793818452434_0_0_lbwr.jpg"
ref_im = Image.open(REF).convert("RGB")
W, H = ref_im.size  # 1236 x 1272; grounding coords are 0-1000
_CX = _frame["cx"]
_HAIR_Y = _frame["hair_y"]
_CHIN_Y = _HAIR_Y + _frame["face_h"]   # 298.96
ref_crop = ref_im.crop((int((_CX - 110) / 1000 * W), int((_HAIR_Y - 18) / 1000 * H),
                        int((_CX + 110) / 1000 * W), int((_CHIN_Y + 2) / 1000 * H)))
# head tilt in the photo (deg, landmark frame): rotate the render panel by
# the same amount so the pupil lines coincide. PIL rotates CCW for
# positive angles; the photo's pupil line rises to the right (CCW tilt).
TILT_ROT = -_frame["tilt_deg"]   # +7.62


def tight_crop(path, pad_frac=0.06):
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(int)
    mask = (arr.sum(axis=2) < 720)  # non-white pixels = the head
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    # comparisons pass pad_frac=0: any padding breaks the shared-frame
    # scale (panel_from_frame treats the image height as the frame height)
    pad = int(pad_frac * max(y1 - y0, x1 - x0))
    return im.crop((max(0, x0 - pad), max(0, y0 - pad),
                    min(im.width, x1 + pad), min(im.height, y1 + pad)))


def panel_from_frame(im, height_units, frame_width_units, size=420,
                     x_offset_units=None):
    """Scale `im` so 1 frame unit = size/frame_width_units px, then centre
    it on a white square panel. `height_units` is the image's own span in
    the shared frame units (its full height here: hairline-18u..chin+2u).
    Both sides of a comparison use the SAME frame, so the face lands at
    the same scale in both panels — unlike fit-to-content, which rescales
    each side by its own bounding box."""
    px_per_unit = size / frame_width_units
    target_h = height_units * px_per_unit
    s = target_h / im.size[1]
    im2 = im.resize((max(1, round(im.size[0] * s)), max(1, round(target_h))),
                    Image.LANCZOS)
    panel = Image.new("RGB", (size, size), "white")
    if x_offset_units is None:
        x0 = (size - im2.width) // 2
    else:
        # place so the image's left edge sits x_offset_units from the
        # frame's left edge (side render: nose tip 28u in; centring would
        # shift the profile right)
        x0 = round(x_offset_units * px_per_unit)
    panel.paste(im2, (x0, (size - im2.height) // 2))
    return panel


# frame sizes in landmark units: front 220 wide x 216.4 tall; the render
# content spans the same frame height (216.6u = 0.204 m / _SCALE)
_FRONT_W_U = 220.0
_FRONT_H_U = (_CHIN_Y + 2) - (_HAIR_Y - 18)          # 216.36
_RENDER_FRONT_H_U = (_FACE_Y1 - _FACE_Y0) / _SCALE   # 216.55


def make_comparison(render_path, out_path, label_right):
    left = panel_from_frame(ref_crop, _FRONT_H_U, _FRONT_W_U)
    # rotate BEFORE framing (expand=True): rotation is rigid, so the
    # px-per-unit scale is unchanged; the rotated height in frame units
    # is scaled by the height ratio. Rotating the finished panel instead
    # would clip the face corners.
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


make_comparison(os.path.join(RENDER_DIR, "v6-smile-front-faceframe.png"),
                os.path.join(RENDER_DIR, "v6-comparison-smile-front.png"),
                "v6 — smile render (front, same camera)")
make_comparison(os.path.join(RENDER_DIR, "v6-neutral-front-faceframe.png"),
                os.path.join(RENDER_DIR, "v6-comparison-neutral-front.png"),
                "v6 — neutral render (front, same camera)")

# side-profile comparison: reference side view (head crop) vs v5 side render,
# SAME frame: x = ref crop 340..660 (320u), y = hairline-18u .. chin+2u
# (97..307; v3 used y 20..320, which included ~95u of hair above the
# hairline that the bald render cannot fill). Side units: 0.000974 m/u.
SIDE_REF = ("/home/hatch/workspace/karma-face-proto/karma-face-prototype/"
            "reference-views/media-generation-karma-side-view-0-2087e30f-"
            "31f4-4b7b-afdd-cce92fe26ca1.webp")
side_im = Image.open(SIDE_REF).convert("RGB")
SW, SH = side_im.size  # 1584 x 1616; grounding coords are 0-1000
side_crop = side_im.crop((int(340 / 1000 * SW), int((115 - 18) / 1000 * SH),
                          int(660 / 1000 * SW), int((305 + 2) / 1000 * SH)))
_SIDE_W_U = 320.0
_SIDE_H_U = 210.0
_RENDER_SIDE_H_U = (_FACE_Y1 - _FACE_Y0) / 0.000974   # 209.4 side-units


def make_comparison_side(render_path, out_path, label_right):
    left = panel_from_frame(side_crop, _SIDE_H_U, _SIDE_W_U)
    right = panel_from_frame(tight_crop(render_path, 0), _RENDER_SIDE_H_U,
                             _SIDE_W_U, x_offset_units=28)
    canvas = Image.new("RGB", (840, 470), "white")
    canvas.paste(left, (0, 40))
    canvas.paste(right, (420, 40))
    d = ImageDraw.Draw(canvas)
    d.text((10, 10), "Reference (side profile, same frame)", fill="black")
    d.text((430, 10), label_right, fill="black")
    d.line([(420, 40), (420, 460)], fill=(200, 200, 200), width=2)
    canvas.save(out_path)
    print("comparison written", out_path)


make_comparison_side(os.path.join(RENDER_DIR, "v6-neutral-side-left-faceframe.png"),
                     os.path.join(RENDER_DIR, "v6-comparison-side.png"),
                     "v6 — neutral render (left profile, same camera)")

print("DONE")
