"""Patch build_head.py -> build_head_v3.py (Karma face v3, landmark deform).

Applies the v3 constant changes (from the MediaPipe landmark mapping, see
measurements.md v3 section) and inserts the TPS deform block + v3 render
naming + side-profile comparison. Every replacement is asserted to occur
exactly once; the script fails loudly otherwise.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "build_head.py")
DST = os.path.join(HERE, "build_head_v3.py")
TPS = os.path.join(HERE, "tps_deform_v3_snippet.py")

src = open(SRC).read()


def rep(old, new):
    global src
    assert src.count(old) == 1, f"NOT UNIQUE/FOUND: {old[:70]!r} (count {src.count(old)})"
    src = src.replace(old, new)


# --- header docstring ---
rep('"""Karma 3D — Custom Topology face/head prototype, v2 (face iteration toward\nthe reference). LIMITED test, not final.',
    '"""Karma 3D — Custom Topology face/head prototype, v3 (landmark deform).\nLIMITED test, not final.')
rep('''v2 changes vs v1 (driven by measured reference ratios in measurements.md):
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
  - morph target still named exactly "Smile" on the Head mesh''',
    '''v3 changes vs v2 (driven by MediaPipe Face Landmarker landmarks, 478 pts,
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
  - morph target still named exactly "Smile" on the Head mesh''')

# --- parameters ---
rep('''# All positions from measurements.md (reference ratios, face height 0.185 m,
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
SMILE_HALF, SMILE_CORNER_Y = 0.0349, 0.044  # smile corners (width ratio 0.389)''',
    '''# All positions from measurements.md v3 section (MediaPipe landmarks,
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
SMILE_HALF, SMILE_CORNER_Y = 0.0343, 0.0559  # smile corners (v2: 0.0349, 0.044)''')

# --- remove the v2 "wide lower face" factor (v3 uses the landmark oval
# profile instead — see the insertion after the bottom flatten) ---
rep('''# wide lower face: the reference jaw is almost as wide as the cheekbones
# (ratio 0.978), while the base ellipsoid narrows fast toward the chin.
# Scale x up in the lower face, fading out above the cheekbones. (A lateral
# dx * front mask cannot do this: front = 0 at the silhouette, z ~ 0.)
wide = (0.05 + 0.36 * (1 - smoothstep(y, 0.030, 0.075))
        * (1 - smoothstep(y, 0.10, 0.17)))
p[:, 0] = p[:, 0] * (1 + wide)''',
    '''# v3: NO wide factor — the lower-face outline comes from the landmark
# oval profile (inserted after the bottom flatten, below).''')

# --- insert the landmark oval profile scaling after the bottom flatten ---
rep('''# flatten the very bottom (chin underside)
p[:, 1] = np.where(y < 0.025, 0.025 + (y - 0.025) * 0.5, y)''',
    '''# flatten the very bottom (chin underside)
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
            p[_r:_r + N_THETA, 0] *= _tgt / _cur''')

# --- ring density bands re-centred on v3 feature heights ---
rep('''s_phi = density_warp(N_PHI, [(0.534, 0.09, 2.2),
                             (0.646, 0.06, 1.0), (0.740, 0.07, 1.8),
                             (0.805, 0.05, 0.8)])''',
    '''s_phi = density_warp(N_PHI, [(0.519, 0.09, 2.2),
                             (0.639, 0.06, 1.0), (0.709, 0.07, 1.8),
                             (0.795, 0.05, 0.8)])''')

# --- nose bumps wider ---
rep('''dz += 0.008 * gauss(x, 0.010) * gauss(y - 0.105, 0.035) * front
dz += 0.018 * gauss(x, 0.009) * gauss(y - NOSE_TIP_Y, 0.010) * front
dz += 0.005 * gauss(np.abs(x) - 0.013, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dx += 0.002 * np.sign(x) * gauss(np.abs(x) - 0.013, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dz -= 0.002 * gauss(np.abs(x) - 0.016, 0.004) * gauss(y - 0.058, 0.009) * front''',
    '''dz += 0.008 * gauss(x, 0.014) * gauss(y - 0.105, 0.035) * front
dz += 0.018 * gauss(x, 0.013) * gauss(y - NOSE_TIP_Y, 0.010) * front
dz += 0.005 * gauss(np.abs(x) - NOSE_WING_X, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dx += 0.002 * np.sign(x) * gauss(np.abs(x) - NOSE_WING_X, 0.007) * gauss(y - NOSE_BASE_Y, 0.007) * front
dz -= 0.002 * gauss(np.abs(x) - 0.022, 0.004) * gauss(y - 0.058, 0.009) * front''')

# --- eye sockets narrower ---
rep('''    dz -= 0.007 * gauss(x - s * EYE_X, 0.021) * gauss(y - EYE_Y, 0.016) * front''',
    '''    dz -= 0.007 * gauss(x - s * EYE_X, 0.017) * gauss(y - EYE_Y, 0.014) * front''')

# --- cheeks narrower / lower ---
rep('''    g = gauss(x - s * 0.052, 0.030) * gauss(y - 0.085, 0.028)''',
    '''    g = gauss(x - s * 0.046, 0.027) * gauss(y - 0.088, 0.028)''')

# --- philtrum / lips follow the new mouth line ---
rep('''# philtrum ridge
dz += 0.002 * gauss(x, 0.004) * gauss(y - 0.049, 0.007) * front
# upper / lower lip (fuller than v1)
dz += 0.005 * gauss(x, 0.020) * gauss(y - 0.046, 0.006) * front
dz += 0.006 * gauss(x, 0.018) * gauss(y - 0.031, 0.007) * front''',
    '''# philtrum ridge
dz += 0.002 * gauss(x, 0.004) * gauss(y - (MOUTH_Y + 0.011), 0.007) * front
# upper / lower lip (fuller than v1)
dz += 0.005 * gauss(x, 0.020) * gauss(y - (MOUTH_Y + 0.008), 0.006) * front
dz += 0.006 * gauss(x, 0.018) * gauss(y - (MOUTH_Y - 0.007), 0.007) * front''')

# --- chin bump ---
rep('''# chin (small)
dz += 0.003 * gauss(x, 0.016) * gauss(y - 0.020, 0.010) * front''',
    '''# chin (small)
dz += 0.003 * gauss(x, 0.016) * gauss(y - 0.024, 0.010) * front''')

# --- insert TPS deform after neutral is built, before the winding check ---
tps = open(TPS).read()
rep('''# fix winding: signed volume must be positive (outward normals)''',
    tps + '''
# fix winding: signed volume must be positive (outward normals)''')

# --- smile morph: cheek lift follows narrower face ---
rep('''    # cheek lift
    g = gauss(sx - s * 0.050, 0.024) * gauss(sy - 0.088, 0.022)''',
    '''    # cheek lift
    g = gauss(sx - s * 0.044, 0.024) * gauss(sy - 0.090, 0.022)''')

# --- teeth patch follows the new mouth line ---
rep('''            u = x / 0.024
            y_top = 0.0445 - 0.0020 * u * u
            y_bot = 0.0365 + 0.0040 * u * u''',
    '''            u = x / 0.024
            y_top = (MOUTH_Y + 0.0065) - 0.0020 * u * u
            y_bot = (MOUTH_Y - 0.0015) + 0.0040 * u * u''')

# --- mouth interior follows the new mouth line ---
rep('''    mouth = sphere_mesh((0.0, 0.0355, TEETH_Z - 0.008),
                        (0.019, 0.0045, 0.005), 2)''',
    '''    mouth = sphere_mesh((0.0, MOUTH_Y - 0.0025, TEETH_Z - 0.008),
                        (0.019, 0.0045, 0.005), 2)''')

# --- ears repositioned from the side profile (y=0.105, z=-0.037) ---
rep('''        ear.vertices = ev + np.array([s * 0.090, 0.115, -0.002])''',
    '''        ear.vertices = ev + np.array([s * 0.076, 0.105, -0.037])''')

# --- validation prints: v3 targets ---
rep('''print("measured cheek half-width at y=0.082 (target 0.0896):",
      round(half_width_at(neutral, 0.082), 4))
print("measured jaw half-width at y=0.038 (target 0.0876):",
      round(half_width_at(neutral, 0.038), 4))
print("measured face width/height:",
      round(2 * half_width_at(neutral, 0.082) / 0.185, 3), "(target 0.968)")
print("measured jaw/cheek:",
      round(half_width_at(neutral, 0.038) / half_width_at(neutral, 0.082), 3),
      "(target 0.978)")''',
    '''print("measured cheek half-width at y=0.098 (target 0.0787):",
      round(half_width_at(neutral, 0.098), 4))
print("measured jaw half-width at y=0.068 (target 0.0747):",
      round(half_width_at(neutral, 0.068), 4))
print("measured face width/height:",
      round(2 * half_width_at(neutral, 0.098) / 0.185, 3), "(target 0.850)")
print("measured jaw/cheek:",
      round(half_width_at(neutral, 0.068) / half_width_at(neutral, 0.098), 3),
      "(target 0.949)")
print("measured chin-side half-width at y=0.052 (target 0.0698):",
      round(half_width_at(neutral, 0.052), 4))''')

# --- v3 render file names (v2 renders stay untouched) ---
rep('''    for vname, (el, az) in views.items():
        render(meshes, os.path.join(RENDER_DIR, f"{expr}-{vname}.png"), el, az)''',
    '''    for vname, (el, az) in views.items():
        render(meshes, os.path.join(RENDER_DIR, f"v3-{expr}-{vname}.png"), el, az)
# left profile (matches the reference side view, which shows her left side)
for expr, hv in (("neutral", neutral), ("smile", smile)):
    pm = build_parts(hv)
    meshes = [(m, c) for _, m, c in pm]
    render(meshes, os.path.join(RENDER_DIR, f"v3-{expr}-side-left.png"), 5, 180)''')
rep('''for vname, (el, az) in (("front", views["front"]),
                        ("three-quarter", views["three-quarter"])):
    render([(hm, SKIN)], os.path.join(RENDER_DIR, f"wireframe-{vname}.png"),
           el, az, wire=True)''',
    '''for vname, (el, az) in (("front", views["front"]),
                        ("three-quarter", views["three-quarter"])):
    render([(hm, SKIN)], os.path.join(RENDER_DIR, f"v3-wireframe-{vname}.png"),
           el, az, wire=True)''')

# --- comparisons: v3 names + side-profile comparison ---
rep('''make_comparison(os.path.join(RENDER_DIR, "smile-front.png"),
                os.path.join(RENDER_DIR, "comparison-smile-front.png"),
                "v2 — smile render (front)")
make_comparison(os.path.join(RENDER_DIR, "neutral-front.png"),
                os.path.join(RENDER_DIR, "comparison-neutral-front.png"),
                "v2 — neutral render (front)")''',
    '''make_comparison(os.path.join(RENDER_DIR, "v3-smile-front.png"),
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
                     "v3 — neutral render (left profile)")''')

open(DST, "w").write(src)
print("wrote", DST)
