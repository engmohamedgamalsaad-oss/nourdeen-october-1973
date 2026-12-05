# Karma reference — measured landmarks and ratios (v2 acceptance basis)

Date: 2026-12-04. Source image: `~/workspace/user/files/grok_image_1793818452434_0_0_lbwr.jpg`
(1236 × 1272 px, full body on black background). Visual reference ONLY —
never used as a texture or projection.

Method: `muse.visual_grounding` (point format) on the reference image, four
calls (eyes / nose+mouth / outline+brows / jaw+eye-height). Coordinates below
are in the grounding tool's normalized 0–1000 space (x right, y down).
Ratios computed in Python from those points (scale-independent).

## Landmarks (x, y in 0–1000 space)

| Landmark | x | y |
|---|---:|---:|
| Eye outer corner — subject's left (image right) | 563 | 182 |
| Eye inner corner — subject's left | 525 | 186 |
| Eye centre (pupil) — subject's left | 544 | 184 |
| Eye outer corner — subject's right (image left) | 443 | 189 |
| Eye inner corner — subject's right | 481 | 190 |
| Eye centre (pupil) — subject's right | 463 | 189 |
| Eye upper edge (lid) | 463 | 186 |
| Eye lower edge (lid) | 463 | 201 |
| Nose tip | 509 | 228 |
| Nose base, left (nostril outer) | 493 | 240 |
| Nose base, right (nostril outer) | 524 | 240 |
| Mouth corner, left | 478 | 254 |
| Mouth corner, right | 549 | 249 |
| Mouth centre (lip line) | 514 | 257 |
| Chin bottom | 508 | 288 |
| Face edge at cheekbone, left | 414 | 213 |
| Face edge at cheekbone, right | 597 | 211 |
| Face edge at jaw (mouth height), left | 415 | 261 |
| Face edge at jaw (mouth height), right | 594 | 261 |
| Hairline, top centre | 511 | 99 |
| Brow inner end | 490 / 525 | 162 / 158 |
| Brow outer end | 438 / 577 | 167 / 162 |

Caveats:
- The grounding tool labelled the two brows by viewer side, not subject side
  (its "left brow" points sit on the image-left half); only the averaged
  positions are used, so this does not affect any ratio.
- Brow outer ends are the least certain points (hair/pigtail edge nearby);
  the mesh uses brow span inner ±0.017 → outer ±0.058 m and the inner ends
  (±0.017 m, matching the measured inner ends) are the trusted anchors.
- Eye upper edge (y=186) sits almost on the pupil line — the upper lid in
  the reference rides low over the iris, which the v2 lid geometry copies
  (lid rim just above the iris top).

## Measured ratios (scale-independent)

Face height (hairline → chin) = 189 units. Face width (cheekbone) = 183 units.

| Ratio | Measured | Mesh target (v2) |
|---|---:|---:|
| Face width / face height | 0.968 | 0.968 (cheek half-width 0.0896 m, face height 0.185 m) |
| Eye width / face width | 0.208 | 0.208 (eye width 0.0373 m) |
| Inter-eye gap (inner corners) / eye width | 1.159 | 1.16 (gap 0.0421 m) |
| Eye-centre spacing / face width | 0.443 | 0.444 (centres ±0.0397 m) |
| Nose width / face width | 0.169 | 0.170 (nostril outer ±0.0152 m) |
| Mouth width (smiling) / face width | 0.389 | 0.389 (smile corners ±0.0349 m) |
| Eye-line height, fraction of face height from hairline | 0.463 | 0.463 (eyes y = 0.107 m) |
| Jaw width (mouth level) / cheek width | 0.978 | 0.978 (jaw half-width 0.0876 m — barely narrower than cheeks) |
| Chin height (mouth → chin) / face height | 0.164 | 0.164 (0.0304 m) |
| Eye height / eye width | 0.394 | ~0.40 (lid opening ≈ 0.015–0.017 m tall) |
| Brow width (avg) | 52.2 units | 0.051 m span |
| Brow height, fraction of face height from hairline | 0.335 | 0.335 (brows y = 0.131 m) |
| Nose tip → chin | 60 units | 0.0587 m (nose tip y = 0.067 m) |

## Mesh vertical layout derived from the ratios

Head height 0.24 m, chin y ≈ 0.008, hairline y ≈ 0.193
(face height 0.185 m; 1 unit = 0.000979 m):

| Feature | Mesh y (m) |
|---|---:|
| Crown | 0.240 |
| Hairline | 0.193 |
| Brows | 0.131 |
| Eye centres | 0.107 |
| Nose tip | 0.067 |
| Nose base / nostrils | 0.055 / 0.052 |
| Mouth line (neutral) | 0.038 |
| Smile corners | 0.044 |
| Chin | 0.008–0.022 |

What the numbers say about v1's errors (for the record): v1 eyes were at
y = 0.142 (reference says 0.107 — far too high), v1 mouth at y = 0.070 with
chin 0.045–0.064 m below it (reference: mouth → chin is only 0.030 m), v1
eye centres at ±0.033 (reference: ±0.0397 — too close together), v1 jaw
taper 0.68 (reference jaw/cheek = 0.978 — the lower face is almost as wide
as the cheekbones). All four are corrected in v2.

---

# v3 — MediaPipe landmark deform (2026-12-05)

Method: MediaPipe Face Landmarker (`face_landmarker.task`, float16) run
**locally, CPU only**, on the face crop of the same reference photo
(x 395..620, y 85..300 in 0-1000 coords). 478 landmarks returned
(468 face + 10 iris). Landmark coordinates only — **measurements only, no
pixel copy, no texture, no projection** (approved by Mohamed 00:37 EET
2026-12-05: "the photo is with you, do whatever you want with it").
Saved: `landmarks_v3.json` (all 478, full-image 0-1000 coords),
`landmark_frame_v3.json` (tilt, centre, scale), `landmarks_derotated_v3.npy`
(derived; regenerable from the JSON — not committed).

Environment note: the venv needed two system libraries before MediaPipe
would load — `libEGL.so.1` (installed via apt) and `libGLESv2.so.2`
(missing; a local stub library with the 118 GL/EGL symbols was built at
`/tmp/mp_libs/libGLESv2.so.2` and used via `LD_LIBRARY_PATH` — CPU
inference never calls them). See `extract_landmarks_v3.py`.

## What the landmarks proved: v2's grounding ratios were wrong

The v2 ratios came from visual grounding (hand-pointed). MediaPipe's
dense fit, cross-checked by re-grounding the same points on the crop,
showed systematic errors of 10–17 units in v2's points (outer eye corner
L, nostrils, mouth corners, right cheek edge, chin). MediaPipe agrees
with the re-grounding to ~5 units on eyes, mouth, nose, chin and cheek
edges; v2's grounding does not. Corrected frame (after de-rotating the
-7.62° pupil-line tilt, face centre x = 493.5, hairline y = 102.6 from
grounding — MediaPipe idx 10 sits mid-forehead at y = 131, NOT the
hairline — chin y = 297.9/299.0, face height 196.4 units, face width
167.0 units, 1 unit = 0.000942 m):

| Ratio | v2 (grounding) | v3 (landmarks) | v3 mesh (measured) |
|---|---:|---:|---:|
| Face width / face height | 0.968 | **0.850** | **0.850** |
| Eye width / face width | 0.208 | 0.200 | 0.200 (by construction) |
| Inter-eye gap / eye width | 1.159 | 1.235 | 1.235 |
| Eye-centre spacing / face width | 0.443 | 0.450 | 0.450 |
| Nose width / face width | 0.169 | **0.248** | 0.248 |
| Mouth width (smiling) / face width | 0.389 | **0.436** | 0.436 |
| Eye-line height, fraction of face height | 0.463 | 0.434 | 0.434 |
| Jaw width (mouth level) / cheek width | 0.978 | 0.949 | 0.958 |
| Chin height (mouth → chin) / face height | 0.164 | **0.257** | 0.257 |
| Eye height / eye width | 0.394 | ~0.40 | ~0.40 |

Biggest corrections: the face is **narrower and taller** than v2 (w/h
0.850, not 0.968); the **mouth sits higher** (neutral line y = 0.047 m,
not 0.038 — mouth → chin is 0.048 m, not 0.030 m); the **nose is much
wider** (nostrils ±0.0195 m, wings ±0.0235 m, not ±0.0152 m); the eyes
are **closer together and narrower** (±0.0354 m, width 0.0314 m, not
±0.0397 / 0.0373 m); the **chin narrows fast below the mouth** (the v2
"wide lower face" kept the chin at 0.063 m half-width at y = 0.022;
measured: 0.031 m).

## v3 mesh layout from the landmarks (metres)

| Feature | v3 mesh value | v2 mesh value |
|---|---:|---:|
| Eye centres | ±0.0354, y = 0.1128 | ±0.0397, y = 0.107 |
| Eye width | 0.0314 | 0.0373 |
| Iris diameter (measured from iris landmarks 468–477) | 0.0168 (IRIS_R 0.0082 kept) | 0.0082 |
| Brows | y = 0.131, inner ±0.017, outer ±0.057 (unchanged — MP brow points unreliable: inner R lands at −0.051, outer L in the hair) | same |
| Nose tip / base | y = 0.0693 / 0.0653 | 0.067 / 0.055 |
| Nostrils (openings) / wings | ±0.0195 / ±0.0235, y ≈ 0.070 / 0.076 | ±0.0152 |
| Mouth line (neutral) / half-width | y = 0.0470 / 0.0270 | 0.038 / 0.0275 |
| Smile corners | ±0.0343, y = 0.0559 | ±0.0349, y = 0.044 |
| Cheek half-width (y = 0.098) | 0.0787 | 0.0896 |
| Jaw half-width (y = 0.068) | 0.0747 (mesh 0.0753) | 0.0876 |
| Chin-side half-width (y = 0.052) | 0.0698 (mesh 0.0711) | — |
| Ears | (±0.076, 0.105, −0.037) | (±0.090, 0.115, −0.002) |

Oval profile (jaw outline, de-rotated landmarks, half-width vs height):
y = 0.112 → 0.0793; 0.098 → 0.0787; 0.068 → 0.0747; 0.052 → 0.0698;
0.040 → 0.0617; 0.031 → 0.0518; 0.024 → 0.0398; 0.019 → 0.0308;
0.014 → 0.0221; 0.009 → 0.0123; chin 0.008 → 0.

## Side profile (from the generated side view, visual grounding)

Side image faces left (her left profile). Face height 190 units
(hairline y = 115 → chin y = 305), 1 unit = 0.000974 m. Depths
relative to the forehead front (x = 372): nose tip x = 368 (4 units =
0.0039 m in front of the forehead — a child's nose barely protrudes);
upper lip 384 (12 behind forehead); lower lip 389 (17 behind); chin
396 (24 behind). Ear centre (512, 205): 0.474 of face height below the
hairline → mesh y = 0.105; 140 units behind the forehead front.
Caveat: the back-of-head point (x = 644) is hair, not skull — the skull
depth is taken from the forehead-to-ear geometry instead (head depth
≈ 0.20 m, matches the mesh 0.205 m). The side view is a second
AI-generated image, not the same photo — its proportions are used only
for depth, and its face height (190) agrees with the front (196) to 3%.

## Current-vs-target deltas (v2 mesh → v3 targets)

| Quantity | v2 mesh | v3 target | v3 mesh (measured from GLB) |
|---|---:|---:|---:|
| Face width / height | 0.969 | 0.850 | 0.850 |
| Cheek half-width | 0.0896 | 0.0787 | 0.0787 |
| Jaw half-width (mouth level) | 0.0876 | 0.0747 | 0.0753 |
| Eye centres x / y | ±0.0397 / 0.107 | ±0.0354 / 0.1128 | ±0.0354 / 0.1128 |
| Nose width (nostrils) | 0.0304 | 0.0391 | 0.0391 |
| Mouth line y (neutral) | 0.038 | 0.0470 | 0.0470 |
| Mouth → chin | 0.030 | 0.0476 | 0.0476 |
| Smile corner x / y | ±0.0349 / 0.044 | ±0.0343 / 0.0559 | ±0.0343 / 0.0559 |
| Nose tip z (vs forehead z) | 0.1137 vs 0.0965 (+17 mm) | +3.9 mm | 0.1033 vs 0.0992 (+4.1 mm) |

## TPS deform (build_head_v3.py + tps_deform_v3_snippet.py)

- Coarse moves are the v3 constants above (mouth up, face narrower,
  nose wider, oval profile per-ring scaling replacing the v2 "wide"
  factor, ring-density bands re-centred).
- Thin-plate spline (scipy `RBFInterpolator`, exact) on the head mesh:
  66 landmark control points (eye contours — rings paired
  outer↔outer/inner↔inner via `R[(8-i) % 16]`; jaw oval; nose wings/
  nostrils/bridge; side-profile z: forehead pinned, nose tip +3.9 mm,
  lips/chin behind it) + 892 anchors (back of head z < −0.05, crown,
  poles). Max displacement 14.2 mm (chin +13.4 mm forward, nose tip
  −10.8 mm back); all other points ≤ 8 mm.
- Two first-run mistakes, found by the numbers and fixed (recorded so
  they are not repeated): (1) anchoring the profile on the nose tip
  dragged the forehead +13 mm and the chin +20 mm forward — the mesh
  forehead already matched the side view, so the profile is anchored on
  the forehead and the nose comes back instead. (2) The first deform
  was 4.5 mm lopsided because nearest-vertex lookups picked
  non-mirror partners — the control set is now explicitly symmetrized
  (every point + its mirror), leaving 0.04 mm displacement asymmetry.
- MediaPipe reliability notes: brow landmarks unreliable (see above);
  idx 10 is not the hairline; one right lower-lid point is an outlier
  (y = 0.050, dropped by the y-band filter); iris landmarks give a
  0.0168 m visible iris (matches v2's IRIS_R); the lip contour was NOT
  used for the neutral mesh (the photo smiles — open mouth); the jaw
  oval above the cheek (temples) is not landmark-constrained (hair).

---

# v4 — normals/UV + measurement iteration (2026-12-05)

Governing decisions: **#727** (owner via Insta 5, 2026-12-05 06:01Z) —
likeness by MEASUREMENTS and TOPOLOGY ONLY, no manual sculpting; bar is
100% match to the reference photo; Insta 5 renders/compares in Blender
and sends corrections as numbers/images; hair STOPPED until likeness is
right. **#722** (Claude-2's ordered list, written on the OLD Nov 25
model) applied to v3's measured landmarks — do NOT revert to the old
model. **#730** (Insta 5, 06:05Z) — comparisons must use the SAME CAMERA
as the reference photo, front and side. Generator: `build_head_v4.py`
(derived from `build_head_v3.py` by `/tmp/make_v4.py`; v3 file kept
intact). Verifier: `verify_v4.py` (v3 checks + NORMAL/TEXCOORD_0 on
every mesh, Lips morph, neck, ears, iris).

## Reconciliation rule (measurements win)

Where a #722 item contradicts a measured number, the measurement wins
and the item is applied only in the aspect that does not contradict it
(shape/softness, not position/width). Every deviation is recorded below
and flagged for Insta 5 to correct with numbers.

## #722 items — current vs target

| #722 item | Landmark fact | v4 change | v4 measured |
|---|---|---|---|
| Face SHORTER + WIDER (cheeks, soft jaw, round chin) | Face w/h **0.850** (measured) — wider/shorter would contradict it | Ratio NOT changed. Applied as shape: cheek dz 0.007→0.009, dx 0.003→0.004 (fuller); chin-underside flatten 0.5→0.65 (softer); chin bump 0.003→0.004, sigma 0.010→0.012 (rounder) | w/h **0.850** (target 0.850); cheek 0.0787 (0.0787); jaw 0.0753 (0.0747); chin-side 0.0711 (0.0698, +1.3 mm — the rounder chin kept it slightly wide; same as v3) |
| Eyes BIGGER + MORE OPEN (dark brown iris + shine) | Eye width 0.0314, centres ±0.0354, eye height/width ~0.40 (smiling photo) | Centres/width unchanged. Eyeball 0.019→0.018, centre z 0.077→0.075 (less proud in 3/4 view). Iris Ø 0.0168→**0.0176 (+4.8% — deliberate deviation, flagged)**. Lid rims 0.30/−0.40→0.34/−0.44 (more open). Catchlight discs added (r 0.0022, upper-inner, white) | Iris Ø **0.0176**; lid slit 0.0156 m (shell rims) vs measured smiling-eye 0.0126 — the neutral eye is more open than the smiling photo; flagged |
| Nose SMALLER, SHORTER, round tip | Tip only 3.9 mm in front of forehead; nostrils ±0.0195, wings ±0.0235 | Bridge 0.008→0.005, tip 0.018→0.016, tip sigma 0.010→0.012 (rounder). Nostrils/wings unchanged (measured). TPS pin keeps the measured tip depth | Tip z 0.1028 vs forehead 0.0984 = **+4.4 mm** (target 3.9 mm; v3 was 4.1 mm — 0.3 mm regression from the rounder tip, noted) |
| VISIBLE ears | Ear centre depth z −0.037 (side profile); cheek half-width 0.0787 | x 0.076→0.082, size (0.008, 0.022, 0.012)→(0.009, 0.024, 0.013); z unchanged (measured) | Outer edge **0.0911** > cheek 0.0787 — visible from the front ✓ |

## Normals + UV (the point of v4)

- **NORMAL**: smooth, computed from geometry (trimesh vertex normals,
  area-weighted). Every mesh carries it on read-back; all unit-length.
  Two fixes needed: lid shells had orphan vertices with zero normals
  (partial icosphere) — unused vertices are now dropped at build time;
  the double-sided teeth patch cancels averaged normals to ~0 — its
  normals are taken from the single-sided mesh first (negated: this
  winding gives −Z, the front is +Z) and assigned.
- **TEXCOORD_0**: head grid — cylindrical/spherical from the grid
  parameters (u = theta 0..1 around, v = phi 0 crown..1 chin); sphere-like
  parts — spherical about their own centre; teeth — planar from x/y
  extents; brow/lip ribbons — u along, v across; neck — cylindrical
  (u around, v along). All in [0,1] on read-back.
- **Known seam**: every spherical/cylindrical map has one u-wrap seam
  (a column of quads interpolating u 1→0) — at the back of the head for
  the head grid, and equivalent seams on the helper meshes. Duplicating
  the seam column is left for the texturing pass; the maps are ready for
  rig/skin work, not finished unwraps.
- Verified by `verify_v4.py` on the reloaded GLB **and** `.gltf`:
  NORMAL + TEXCOORD_0 present on all 21 meshes, counts match POSITION.

## Neck (new)

Simple tapered stub, separate mesh, skin material — the head mesh is
untouched. y 0.020 (r 0.020, inside the chin outline) → −0.050
(r 0.023), 96 tris. Gives the rig something to join to. Visible seam
where it exits the chin underside (the head bottom is closed; the stub
passes through it) — cosmetic, noted.

## Lips (new, separate mesh)

Pink lip ribbons (upper + lower) hugging the surface, separate mesh
`Lips` (200 verts / 392 tris), soft-pink material (0.85, 0.58, 0.52) —
cleanly separable from the skin. Upper ribbon MOUTH_Y+0.009, half-width
0.0032; lower MOUTH_Y−0.008, half-width 0.0035; the groove line stays
visible between them in neutral. Carries its own `Smile` morph target
(sampled from the same smile field, symmetry 0.000 mm) so it tracks the
mouth when smiled. First attempt (wide ribbons, full field incl. the
mouth-floor recess) was viewed and rejected: solid red block hiding the
groove, dragged into the mouth in smile — the recess term is now
excluded from the lips' delta (`smile_delta_fn(recess=False)`).

## Camera matching (#730) — how the v4 comparisons were made

- **Projection**: orthographic (`ax.set_proj_type('ortho')`). The
  reference is a full-body photo from a few metres away — near-ortho
  with only mild perspective. Matplotlib's default perspective
  (focal_length 1.0) exaggerates the nose. Remaining difference: the
  photo keeps a small amount of true perspective (nose slightly larger);
  the focal length of the original shot is unknown.
- **Angle/level**: eye level (elev 0; v3 used elev 5), front azim 90
  dead-on, left profile azim 180 (nose points left, as in the reference
  side view). Box aspect set from the axis-limit ranges so 1 m = the
  same pixels on every axis (v3's fixed (1,1,1.15) stretched the head
  ~7% vertically).
- **Framing**: the SAME face-region frame on both sides, in the same
  units — front x = face centre ±110 landmark units, y = hairline−18u
  .. chin+2u; side x = nose-tip−28u .. hair-back+16u (ref crop
  340..660), y = hairline−18u .. chin+2u. Both panels scaled to the
  same px-per-unit (`panel_from_frame`), not normalised per side by
  bounding box (v3's `fit_panel` did that, and its front crop was
  asymmetric — 15u margin left, 43u right — while its side crop
  y 20..320 included ~95u of hair the bald render cannot fill).
- **Head tilt**: the reference front head is tilted (pupil line −7.62°,
  `landmark_frame_v3.json`). The mesh is built upright (de-rotated
  frame); the front comparison rotates the render panel +7.62° CCW so
  the pupil lines coincide. Measured after the fact: render pupil line
  7.3° vs reference 7.57° (MediaPipe iris centroids) — tilt matches.
- **Clipping**: matplotlib 3D does NOT clip to the axis limits — the
  first v4 comparison still showed the crown + neck and the face 30%
  too small. The faceframe renders now clip triangles to the frame
  (Sutherland–Hodgman in `render()`, `clip=` planes) and exclude the
  neck (below the frame by definition).
- **Remaining framing differences**: (1) true perspective in the photo
  (above); (2) the chin silhouette bottom sits ~4 mm above the frame
  bottom, so the render face is ~2% larger than the frame assumes —
  visible alignment of eyes/mouth/chin was checked and is good;
  (3) front and side photos use slightly different unit scales
  (0.000942 vs 0.000974 m/u, ~3% — the two photos' face heights differ
  by that much); (4) the side render is anchored by the nose tip
  (28u in from the frame edge) so the profile does not drift.

## v4 measured summary (from the reloaded GLB, verify_v4.py)

Total **15,946 tris** (v3: 15,334; +612: Lips 392, Neck 96,
IrisShine 2×80, lids −36 from the tighter rims). Head watertight,
volume 0.004094 m³, outward winding. Smile morph on Head (asymmetry
0.005 mm) and on Lips (0.000 mm). Deterministic: re-running
`build_head_v4.py` reproduces the GLB sha256
b76079196e3ebc594caa310c38e73290975ecff17d423daa03adcfd009348d4b.
Teeth hidden in neutral (0.0800 vs floor 0.0830), proud in smile
(vs floor 0.0764). Ratios unchanged from v3 (see table above).
