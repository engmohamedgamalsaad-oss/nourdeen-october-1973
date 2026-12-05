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
