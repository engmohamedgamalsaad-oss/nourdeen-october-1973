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

---

# v5 — measurement/topology iteration on v4 (2026-12-05)

Governing reviews: **#740** (Insta-2, read-only review of v4, commit
a9b94924 — lips two flat strips with a gap, eyes protruding balls, side
profile weakest: back of head too big/round, nose barely visible, jaw/chin
off, ear position far) and **#742 point 3** (Insta 5's measurement note —
reference eyes higher + wider, mouth smaller + closer to the chin, jaw
smaller; model opposite in all three). Generator: `build_head_v5.py`
(copied from `build_head_v4.py`; v4 kept intact). Verifier: `verify_v5.py`
(v4 checks + lip gap, eye protrusion, nose by both methods, back depth,
jaw/chin-side at tight tolerance). NO sculpting, NO hair, NO skin/texture,
NO rig — measurements + topology only, head only.

## #722 "face shorter + wider" — recorded again

NOT applied as a ratio. The measured face width/height is **0.850** and
v5 keeps it (cheek 0.0787, face height 0.185 m). Same decision as v4.

## #742 cross-check (Insta 5's note vs landmarks_v3.json vs the mesh)

Computed directly from the 478 MediaPipe landmarks (de-rotated frame),
not from the v3 summary table. Each point: her claim, the landmark
number, the v4 mesh number, verdict. NOTHING was silently overridden:
where the numbers disagree with her note, both numbers are below and the
discrepancy is flagged for Insta 5.

| #742 point | Her claim (model) | Landmark (reference) | v4 mesh | Verdict |
|---|---|---|---|---|
| 1. Eyes HIGHER in the face | model eyes too low | iris centres y = 0.1128; eye-line fraction (0.193−0.1128)/0.185 = **0.434**; eye contour rings: centres y 0.1113–0.1114 | eye centres y = **0.1128**, fraction **0.434** | **DISAGREE** — mesh already matches the landmarks exactly on eye height |
| 1b. Eyes WIDER | model eyes too narrow / close | eye width 0.0316 / 0.0313 (rings); iris spacing ±0.0354 → spacing/face width **0.450** | eye width 0.0314; centres ±0.0354; spacing/face width **0.450** | **DISAGREE** — mesh already matches on width and spacing |
| 2. Mouth SMALLER | model mouth too wide | smiling corners ±0.0343 (lm 61/291: −0.0342/+0.0345) @ y 0.0559 | smile corners ±0.0343 @ y 0.0559 | **DISAGREE** — mesh already matches the smiling mouth width |
| 2b. Mouth CLOSER to the chin | model mouth too far from chin | mouth centre (lm 0) y 0.0556, chin (lm 152) y 0.0080 → mouth→chin **0.0476**; neutral lip line (lm 13 y 0.0508 / lm 14 y 0.0435) ≈ 0.047 | neutral line 0.0470; mouth→chin **0.0476** | **DISAGREE** — mesh already matches |
| 3. Jaw SMALLER | model jaw too wide | jaw oval lm 58/288: ±0.0690/0.0706 @ y 0.052 (avg 0.0698); profile 0.0747 @ y 0.068 | jaw 0.0753, chin-side 0.0711 (tol 0.004); jaw 0.0748, chin-side 0.0702 (tol 0.001) | **AGREE in direction, small** — mesh 0.4–0.6 mm wide at tight tolerance; v5 tightened it (see below) |

Why her visual read may differ from the numbers (flagged for Insta 5,
not assumed): (a) the neutral eye is more open than the smiling photo —
lid slit v4 0.0156 m vs landmark smiling-eye contour height 0.0111 m —
so the eye can read bigger/lower than its measured centre; (b) the
neutral mouth width (mesh half-width 0.0270) is NOT measurable from the
photo at all — the photo smiles, so there is no neutral mouth landmark;
a "smaller mouth" claim cannot be checked against this photo, only
against a neutral reference; (c) the v4 mouth READ wide because of the
two pink strips + 10 mm gap, not because of its measured width. If Insta 5
measured the reference from a different frame (e.g. hairline including
the fringe, or the full-body photo instead of the face crop), her numbers
may differ from the de-rotated landmark frame — she is asked to send her
measured numbers so the frames can be compared. No eye/mouth/jaw
POSITION was moved in v5 on the basis of #742 alone; the jaw/chin-side
tightening below follows the landmark oval itself.

## Ears (#740: "ear position far/off") — numbers support a correction

- Front-photo tragus landmarks (lm 234/454): x −0.0795/+0.0778
  (avg ±0.0787), y 0.0978/0.0985 (avg 0.098).
- Side view (second generated image): ear centre y 0.105, z −0.038
  (140u behind the forehead front).
- v4 ear centre (±0.082, 0.105, −0.037): **3 mm too far out and 7 mm
  too high** vs the front-photo tragus; its y matched the side view,
  but the side view is a generated image while the tragus is from the
  actual reference photo — the front photo wins, both sources recorded.
- v5 ear centre **(±0.079, 0.100, −0.037)**: within 1 mm of tragus x,
  2 mm of tragus y (the pinna centre sits slightly above the tragus
  nub); z unchanged (−0.037 vs side-view −0.038). Outer edge 0.088 >
  cheek 0.0787 — still visible from the front.

## Lips — closed, volume, Cupid's bow (v4 gap 10.3 mm → v5 gap 1.0 mm)

- v4 ribbons: upper centre MOUTH_Y+0.009, half-width 0.0032 (bottom edge
  0.0528); lower centre MOUTH_Y−0.008, half-width 0.0035 (top edge
  0.0425) — a **10.3 mm gap** reading as two flat strips.
- v5 ribbons: upper centre MOUTH_Y+0.007, top half-width 0.0065 (bowed),
  bottom 0.0065 → spans **0.0475..0.0617**; lower centre MOUTH_Y−0.006,
  top 0.0055, bottom 0.0060 → spans **0.0349..0.0465**. Gap **1.0 mm** —
  a closed neutral mouth with a hairline groove line (verified on the
  reloaded GLB by `verify_v5.py`: PASS).
- Cupid's bow: upper ribbon top edge peaks at |x| ≈ 0.009 and dips at
  the centre (width factor 1 + 0.25·gauss(|x|−0.009) − 0.35·gauss(x));
  the head-mesh upper-lip bump carries the same bow modulation.
- Volume: ribbon thickness 0.002 → 0.0032, surface offset 0.0012 →
  0.0020 (lips front z max 0.0956); head lip bumps 0.005/0.006 →
  0.0065/0.0075.
- **Smile regression found in-build and fixed:** the first v5 smile
  showed NO teeth — the head smile field's upper-lip-rise term peaks
  exactly where the wide lower ribbon's top edge sits (0.0465), so the
  lower ribbon ROSE instead of dropping, stretched into a tall pink
  slab and covered the teeth (v4's narrow ribbons had shown teeth).
  Fix: new `lips_smile_delta_fn` splits cleanly at the mouth line
  (above it +0.008 rise, below it −0.005 drop, same corner up/out as
  the head field). Teeth visible again in the v5 smile renders.

## Eyes — smaller, deeper-set (protrusion 8.9 mm → 4.4 mm)

- Eyeball r 0.018 → **0.0165**, centre z 0.075 → **0.072** (front
  0.0930 → 0.0885); iris z 0.0920 → 0.0880, catchlight 0.0946 →
  0.0906 (iris front 0.0902); lid shells r 0.020 → 0.0185, slit
  0.0156 → **0.0144** (measured smiling-eye 0.0126 — neutral eye still
  more open, flagged as in v4); socket indent 0.007 → 0.0085,
  narrower (σx 0.017 → 0.016, σy 0.014 → 0.013).
- Head surface at the eye centre is 0.0841, so the ball stands
  **4.4 mm** proud of the socket (v4: 0.0930 vs ≈0.0841 → ≈8.9 mm).
  Iris Ø kept 0.0176 (+4.8% vs measured 0.0168, deliberate #722
  deviation, flagged as in v4).

## Side profile — back reduced, nose tip now the front-most point

- Back of head: z × (1 − 0.10·smoothstep(−z, 0.03, 0.09)) before the
  TPS (anchors hold the reduced shape). Back z −0.0943; head depth
  (max−min, incl. nose) **0.1971 m** (v4: 0.205).
- Nose bridge/tip: the FIRST v5 bridge (0.007 + ridge 0.0025) put the
  bridge (z 0.1073) IN FRONT of the tip (0.1028) — the profile had a
  bump high up and no distinct tip. Reduced to bridge 0.002 + ridge
  trace 0.0005, narrower (σx 0.014 → 0.011); tip 0.016 → 0.015,
  σ 0.012 → 0.010 (more defined, less TPS overshoot); wings
  0.005 → 0.006. The tip is now the front-most point (global max-z
  vertex at y 0.0724–0.076, z 0.1028).
- Upper lip in profile: the lip-bump peak sat at z 0.0969, **11 mm
  proud** of the side-view line (upper lip 12u behind the forehead →
  target 0.0856), because only the y 0.0508 point was TPS-pinned.
  Added a TPS pin at the bump peak (y 0.055, −12u) → silhouette
  **0.0901** (+4.4 mm residual). Shoulder pins (x ±0.010 at y 0.055)
  and a second pin row (y 0.058) were TRIED and REVERTED: they moved
  the lip silhouette only 0.4 mm (0.0901 → 0.0897) while pushing the
  nose-tip max-z up 0.7 mm (0.1025 → 0.1032) — the TPS field fights
  back. The +4.4 mm residual stands, recorded here.
- Lower lip 0.0811 vs target 0.0807 (+0.4 mm ✓); chin 0.0758 vs
  target 0.0739 (+1.9 mm).

## Nose reconciliation — BOTH numbers (they conflict by 1.3 mm)

The landmark target is +3.9 mm (nose tip in front of the forehead).

- Pinned-vertex method (the TPS control vertex nearest (0, 0.0693)):
  0.1012 vs forehead 0.0973 = **+3.9 mm — exact target** (the TPS pin
  holds it).
- Max-z method (front-most vertex with |x| < 0.01, y = 0.0693 ± 0.004):
  0.1025 vs forehead 0.0973 = **+5.2 mm** (v4 was +4.4 mm by this
  method; v3 +4.1 mm).
- The 1.3 mm gap is TPS interpolation overshoot at the tip bump's
  shoulders (global max-z 0.1028 sits at y 0.076, just above the tip
  centreline). Neither number was faked: the pin is exact, the
  max-z overshoot is what the mesh actually measures, and the visual
  definition in profile comes from the tip being the front-most point,
  not from pushing the nose further out.

## Jaw / chin-side — the v4 "wide" reading was partly a window artifact

- v4 numbers at the verifier's ±0.004 tolerance: jaw 0.0753 (target
  0.0747, +0.6 mm), chin-side 0.0711 (target 0.0698, +1.3 mm).
- At ±0.001 tolerance the SAME v4 mesh measures jaw 0.0748,
  chin-side 0.0702 — the ±0.004 window picks up the next ring up,
  where the measured oval profile is wider (0.0710 at y 0.056).
- v5 change: cheek lateral push 0.004 → 0.0035, cheek y-σ 0.028 →
  0.022 (less push low down). v5 measured (tol 0.001): jaw **0.0747
  (exact)**, chin-side **0.0702 (+0.4 mm)**; at tol 0.004 the old
  readings persist (0.0753 / 0.0711) — window artifact, recorded so
  nobody "fixes" a phantom 1.3 mm.

## v5 measured summary (from the reloaded GLB, verify_v5.py)

Total **15,946 tris** (unchanged — same grids/parts; only parameters
moved). Head watertight, volume **0.003879 m³** (v4: 0.004094 — the
back-of-head reduction), outward winding. Smile morph on Head
(asymmetry 0.006 mm) and on Lips (0.000 mm), both named exactly
"Smile". Deterministic: re-running `build_head_v5.py` reproduces the
GLB sha256 a60ceed2d66c53108c88740bb62fc639b1c16e3272bcd0286189b78b18abaf95.
Teeth hidden in neutral (0.0797 vs floor 0.0827), proud in smile
(vs floor 0.0747). Face w/h 0.850; cheek 0.0787; jaw 0.0747 (tol 0.001);
eye centroids ±0.0354 @ y 0.1128 (exact); iris Ø 0.0176; ear outer
edge 0.0881; lip gap 1.0 mm; eyeball protrusion 4.4 mm; nose tip
+3.9 mm pinned / +5.2 mm max-z; head depth 0.1971 m. NORMAL +
TEXCOORD_0 on all 21 meshes on read-back of the GLB and the .gltf
(all unit-length, all UVs in [0,1]).

## Honest read of the v5 renders (viewed before delivery)

Checked against `renders/v5-comparison-{neutral,smile}-front.png`,
`v5-comparison-side.png`, `v5-smile-front.png`,
`v5-neutral/smile-three-quarter.png`, `v5-wireframe-front.png`.
**No likeness claim — likeness is Mohamed's alone to judge.**

- **Still a generic stylized child face, not Karma.** Positions now
  match the landmarks (see #742 table), but the specific shapes are
  parametric approximations. It does not look like the reference child.
- **Lips (fixed in kind, not in full):** the neutral mouth is now a
  closed pink mouth with a visible line — no longer two strips. But
  the lips read as a flat pink band with hard rectangular edges; the
  Cupid's bow is only just visible (slight dip at the centre of the
  upper edge); the mouth looks a little wide and straight. The smile
  shows teeth again and reads as a smile, but the opening is tall and
  the lower lip is a broad pink band — grinny rather than the
  reference's closed-lip smile.
- **Eyes (better, still balls):** less protruding from the side and
  three-quarter (4.4 mm vs 8.9 mm), but from the front they still read
  as round white balls with big dark disc irises; the lids do not read
  as lids from the front, there is no crease and no lashes, and the
  iris sits toward the nose so the eyes can look slightly cross-eyed
  in the flat render. No crease/lashes (needs sculpted topology).
- **Nose:** the tip is now the front-most point and reads as a small
  protrusion in profile; from the front it still reads as two dark
  dots with almost no visible bridge or tip. The bridge definition
  added in profile does not carry to the front view.
- **Side profile (better, still weakest):** back of head smaller but
  still a big round dome — it reads as a bald egg because there is no
  hair; the chin looks slightly weak/recessed; the jaw line is smooth
  with no chin/jaw definition. Upper lip still +4.4 mm proud of the
  profile line (recorded above).
- **Ears:** repositioned to the tragus and visible from the front, but
  still flat oval shells with no inner-ear shape; from three-quarter
  the near ear sticks out like a handle.
- **Brows:** thin dark diagonal strips; the outer ends angle down
  steeply, which can read as a slight frown. Still flat strips, not
  soft hairy arches.
- **Teeth:** single curved white band, no individual teeth; reads
  slightly grey/checkered in the renders (shading), not white.
- **Skin:** one flat colour; no blush, no shading. No textures by design.
- **No hair** — the bald head still reads as a tall egg; the reference
  face is framed by hair.
- **Faint horizontal banding** across the forehead at brow height in
  three-quarter (ring-density / flatten-mask edge, as in v4) — subtle,
  still there.

## v6 — shader-eye round (2026-12-05)

Driven by Musa's own viewing + Insta-2's #750 review + Insta 5's #745
finding (her real eye opening + eyeball FAILED: the skin around the
eye protrudes ~17 mm, so she removed the eyeball and draws the eye on
a closed surface with a shader). v6 adopts the same approach.
Generator: `build_head_v6.py` (from `build_head_v5.py`; v5 kept
intact). Verifier: `verify_v6.py`. Frame/numbers UNCHANGED
(MediaPipe 478, IPD 0.0708 m — `measurement-points.md`).

### What changed vs v5

- **Shader eye (the point of the round).** The 10 separate eye
  meshes are GONE (EyeL/R, IrisL/R, IrisShineL/R, LidUpperL/R,
  LidLowerL/R). The eye region is closed on the head surface: socket
  indent 0.0085 → 0.0025 (shallow dish, no hole, no bulge — the
  closed surface at the eye centre is z 0.0899, 7.6 mm behind the
  forehead; v5's ball front was 0.0885). The eye is PAINTED with
  VERTEX COLOURS (`COLOR_0` on the Head mesh, VEC4 float): almond
  opening 0.0314 × 0.0144 m (landmark contour; neutral slit, not the
  smiling 0.0111), white sclera, dark-brown iris Ø 0.0176, pupil,
  white catchlight, dark upper lash line, subtle lower lid line.
  A slightly raised upper-lid edge RIDGE (+0.0012, just above the
  almond top curve) replaces the lid shells in the geometry. The
  Head material's base colour is white in the GLB (cloned in
  post-processing — trimesh dedupes identical materials, so changing
  it in place would have turned the ears/neck white too). Subtle
  painted shading, all procedural: nose-bridge highlight, alar-groove
  shadow, nose-base shadow, under-lip shadow, soft cheek blush.
  Two paint bugs found by viewing + a vertex diagnostic and fixed in
  the same round: (1) the first lip line painted the back rows too
  (100/200 lip verts dark) and the whole mouth read maroon — now
  front edge rows only (50 verts), lighter rose; (2) the first
  catchlight used a fixed dx for both eyes, so it landed nose-side
  on the right eye and temple-side on the left, and on the right eye
  it hit the central vertex and made one pupil half-white — now
  mirrored per eye (nose-side, up, clear of the centre); and the
  first blush (centre y 0.088, wide) lightened the pupils by 10% —
  now centred low on the cheek (y 0.082, tight).
- **Mouth.** Cupid's bow strengthened in the head lip bump
  (0.35/−0.30 → 0.50/−0.45) and on the ribbon top edge (first cut
  0.45/−0.50 read as a bat-wing — settled at 0.30/−0.35); lip LINE
  painted dark rose on the Lips mesh edge rows (`COLOR_0` on Lips);
  ribbon corners softened (taper 0.35 → 0.12 at the ends). Smile
  less grinny: recess 0.013 → 0.010, upper-lip rise 0.008 → 0.006,
  lower-lip drop 0.005 → 0.004 (corners stay at the landmark
  ±0.0343 @ y 0.0559); teeth colour near-white (0.98) so the band
  reads clean white, not grey.
- **Nose.** Bridge 0.002 → 0.003, ridge trace 0.0005 → 0.0008, tip
  0.015 → 0.016 with σ 0.010 → 0.009, wings 0.006 → 0.007, alar
  groove 0.002 → 0.003 — definition in the geometry, tip depth
  still +3.9 mm by the TPS pin (max-z improved: +4.6 mm, was +5.2).
- **Side profile.** Chin bump 0.004 → 0.006 (stronger chin); chin
  underside flatten made smooth (factor blends 0.75 → 1.0 at
  y = 0.025 instead of a hard where() — the hard slope change left
  a visible shelf/notch at the chin underside in side view).
  Upper-lip bump cut twice (0.0065 → 0.0050 → 0.0035) for the
  +4.4 mm profile residual — it barely moved: −7.1 → −7.5 mm vs the
  −11.7 mm target (residual +4.2 mm). The silhouette is set by the
  base ellipsoid + TPS field, not the lip-bump amplitude; further
  cuts would only flatten the lips. Recorded, not chased further.
  Chin front −21.6 mm vs the −23.4 mm target (residual +1.8 mm,
  was +1.9) — same story: the pinned vertex holds, the shoulders
  don't move.
- **Brows.** Tapered, graduated shape: width 0.0052 inner/middle →
  0.0010 at the outer tip (was a flat 0.0045 strip), arch
  0.0035 → 0.0045. POSITION STAYS y 0.131, 14.4 mm above the eye
  line — a hand-set mesh value, NOT a landmark measurement.
- **Total: 12,048 triangles** (v5: 15,946 — the 10 eye meshes are
  gone; nothing else added except the painted colours). 11 meshes.
  Head watertight, volume 0.003905 m³. Smile morph on Head
  (asymmetry 0.005 mm) and on Lips (0.000 mm), both named exactly
  "Smile". Deterministic: re-running `build_head_v6.py` reproduces
  the GLB sha256
  3c52117d01277019e5bc4bae6877ac9e42daed4268fe7c3fe94a40c03d59f7cc.
  Teeth hidden in neutral (0.0798 vs floor 0.0828), proud in smile
  (vs floor 0.0765). Face w/h 0.850; cheek 0.0787; jaw 0.0747
  (tol 0.001, exact); chin-side 0.0702 (+0.4 mm); ear outer edge
  0.0881; lip gap 1.0 mm; nose tip +3.9 mm pinned / +4.6 mm max-z;
  head depth 0.1967 m. NORMAL + TEXCOORD_0 on all 11 meshes on
  read-back of the GLB and the .gltf, plus COLOR_0 on Head (sclera
  12, iris 18, pupil 8, lash 8 verts) and on Lips (lip line 50).

## Honest read of the v6 renders (viewed before delivery)

Checked against `renders/v6-comparison-{neutral,smile}-front.png`,
`v6-comparison-side.png`, `v6-smile-front.png`,
`v6-neutral-three-quarter.png`, `v6-wireframe-front.png`.
**No likeness claim — likeness is Mohamed's alone to judge.**

- **Still a generic stylized child face, not Karma.** Positions
  match the landmarks, but the specific shapes are parametric
  approximations. It does not look like the reference child.
- **Eyes (the fix landed, in kind).** No more white balls, no
  cross-eyed read: the eyes are almond openings with dark irises,
  white corners and a catchlight, and the lids read as a lash line
  with a raised edge. But the grid is coarse at the eye (~4 mm per
  vertex): the iris/pupil/sclera boundaries are soft and slightly
  blotchy, the pupil is only just resolved (8 verts), and the iris
  reads a little large and staring — the visible iris sits slightly
  low in the opening because the almond is flatter on top
  (0.0064) than below (0.0080), so more of it hides behind the
  upper lid. No lashes (needs hand-placed curves) and no lid crease
  line, only the ridge.
- **Lips (better, still wide/dark).** The neutral mouth is a closed
  pink mouth with a visible lip line and a subtler Cupid's bow, and
  the smile shows a clean white teeth strip, less grinny than v5.
  But the mouth still reads wider and darker red than the
  reference's — the ribbon spans the landmark ±0.0270 and the
  per-face shading darkens the pink; the upper lip keeps a faint
  "bat-wing" from the bow.
- **Nose (still weakest from the front).** The tip is the
  front-most point and reads in profile, and the bridge highlight
  + alar shadow help a little, but from the front it still reads
  mostly as two dark nostril dots with a faint bridge — the painted
  shading is too subtle at this grid resolution to carry the nose.
- **Side profile (best yet).** Nose tip leads, lips don't jut
  visually (the +4.2 mm number residual is against the generated
  side photo's line), chin is present and the underside step is
  softer — but the back of the head is still a big round bald dome,
  the jaw line is smooth with no definition, and the ear is a flat
  oval shell.
- **Brows:** tapered arches now, much softer than v5's diagonal
  strips — but still solid ribbons, not soft hairy arches.
- **Teeth:** single curved white band, no individual teeth; reads
  white now (not grey), but still one band.
- **Skin:** flat colour + subtle painted blush/shading; no real
  skin variation. No textures by design.
- **No hair** — the bald head still reads as a tall egg; the
  reference face is framed by hair.
- **Faint horizontal banding** across the forehead at brow height
  in three-quarter (as in v4/v5) — subtle, still there.

## v7 — Smile on Head only (2026-12-05)

v7 is NOT a new head: it is the v6 geometry with a rebuilt Smile
morph on the Head mesh alone. The v6 Smile-on-Lips is retired
(removed). The nose/mouth rebuild is STOPPED (Insta 5 owns it on
her track, #826) — nothing in v7 rebuilds the nose or the mouth,
and `build_head_v6.py` is untouched. The builder is the new script
`build_smile_v7.py`; the verifier is `verify_smile_v7.py`. Both run
on the reloaded GLB. **No likeness claim — likeness is Mohamed's
alone to judge.**

### Why the v6 Head Smile had to be rebuilt

The v6 Head Smile delta is a pure function of head-vertex
positions (no Lips dependence — merge-safe in kind), but it has
three defects, all measured on the v6 neutral head:

- **No front mask:** it moves back-of-head verts up to **14.02 mm**
  and UV-seam verts (u < 0.02 or > 0.98, all at the back) up to
  **9.34 mm** when smiling. A smile must not move the back of the
  head, and must not touch the seam.
- **Front edge stretch up to 91.8%** (3.36 → 6.44 mm) across
  adjacent rings at y 0.038 → 0.0409 (lower-lip drop / upper-lip
  rise gaussian flanks); 384 front edges > 50% stretch.
- **Design corner overshoot:** the field at the exact design point
  (±0.027, 0.047) gives delta ≈ (+7.3, +11.3, +2.0) mm — dy
  overshoots the landmark corner lift (8.9 mm) because the
  upper-lip rise term adds ~2.4 mm there. Same in v6; kept as-is
  (a shape question, not a merge-safety one).

No face-area shrink > 90%, no normal flips, watertight preserved,
no new degenerate faces (14 pre-existing near-zero-area
pole/centreline faces, areas ~1e-17–1e-10, unchanged by smiling).

### The v7 field (all in units of the measured neutral mouth half-width h)

`build_smile_v7.py` selects lip vertices BY LOCATION (a range
around the mouth centre), never by index, and computes the
displacement from the current shape (#831). It takes a head GLB
path as input and produces the Smile morph from the geometry it
finds there. No fixed bbox numbers anywhere in the script (#834):
the bbox, the mouth, the eyes and the surface depth are all read
from the mesh at runtime. The island cut comes first (scipy
connected components; drop components whose centroid is > 3x the
main shell's bounding-sphere radius from the main centroid).

Mouth detectors, in order: (A) Lips mesh if present (centroid =
centre, max |x| = half-width); (B) dark-rose lip-line COLOR_0
verts on Head (tolerance 0.12, >= 20 verts); (C) eyes + frame
ratios (eye_y - 0.809 x IPD, half = 0.3815 x IPD). Fails loudly
if none fires. Mouth centre uses the MEAN (centroid), not the
median — on v10f paint the median lands 2.6 mm high (0.0503 vs
centroid 0.0477; band middle 0.0470) because lip-line verts are
denser on the upper line.

Field, in units of h (at h = 0.0270 m this reproduces the
validated field exactly):

- Mouth corners: gaussian sigma_x 0.593h / sigma_y 0.481h;
  dx 0.270h, dy 0.330h, dz 0.074h (out, up, slightly forward).
- Cheek lift: centre (±1.630h, mouth_y + 1.593h), sigma_x 0.889h /
  sigma_y 0.815h; dx 0.074h, dy 0.222h, dz 0.074h.
- Upper-lip rise: sigma_x 0.741h, centre mouth_y - 0.037h,
  sigma_y 0.444h; dy 0.222h, dz 0.037h.
- Lower-lip drop: sigma_x 0.667h, centre mouth_y - 0.593h,
  sigma_y 0.481h; dy -0.148h, dz 0.037h.
- Mouth recess (opens the groove so the teeth behind the neutral
  floor become visible): amp 0.370h, sigma_y 0.481h, corner
  exclusion smoothstep(|x|, 0.700h, 1.150h), lip-line exclusions
  sigma 0.148h x 0.6.
- Front mask: smoothstep(z, 0, 0.5 x z_mouth), z_mouth measured at
  runtime (median z of front verts near the mouth centre).
- Selection box (generous face region): |x| <= 4.0h,
  |y - mouth_y| <= 1.5 x IPD (IPD = h / 0.3815). The first version
  used 3.0h x 0.85 IPD and FAILED its own truncation check (4.75 mm
  cut off — the cheek lift's flank reaches the eye line, ~3 mm
  lift at the eyes is inherited v6 behaviour). The widened box
  passes: truncation 0.073 mm (< 0.2 mm threshold, the build fails
  otherwise).

Design point: the field at (±0.027, 0.047) is (+7.48, +11.38,
+1.74) mm.

### The first v7 field flipped a face — fixed, not hidden

The FIRST v7 field (recess corner-exclusion ramp 0.815h–1.037h)
flipped one real mouth-corner face (6842, neutral area 6.66 mm^2,
dot -0.009; centroid (-0.0236, 0.0516, 0.0805)). Its three verts
have dz -2.73, -4.14, +0.98 mm — a 5.1 mm spread across a 2.5 mm
triangle: the ramp was too steep where it crossed the corner
triangles. The verifier caught it (the in-memory test had shown
min dot +0.009 — a zero margin — and the stored float32 delta
flipped the sign). Variants tested on the v6 neutral head:

| variant | face 6842 dot | min dot | max stretch | recess at centre |
|---|---|---|---|---|
| first field (0.370, ramp .815–1.037) | -0.010 | -0.010 | 81.9% | -1.64 mm |
| A amp 0.25, ramp same | +0.427 | +0.427 | 68.9% | -0.29 mm |
| **B amp 0.370, ramp 0.70–1.15 — LOCKED** | **+0.687** | **+0.678** | **71.5%** | **-1.64 mm** |
| C amp 0.30, ramp 0.70–1.15 | +0.808 | +0.808 | 65.6% | -0.85 mm |
| D amp 0.185, ramp same | +0.701 | +0.701 | 63.5% | +0.45 mm |
| E amp 0.30, ramp 0.75–1.10 | +0.677 | +0.677 | 66.5% | -0.85 mm |
| F amp 0.25, ramp 0.70–1.15 | +0.876 | +0.876 | 63.3% | -0.29 mm |

B was chosen: it keeps the FULL mouth opening (recess -1.64 mm at
the centre) with a real margin (min dot +0.678 — the failure
threshold is 0). D was rejected on shape, not safety: its recess
at the centre is +0.45 mm, i.e. the mouth floor bulges FORWARD
when smiling. The wider-sigma variant from the earlier round was
also rejected: it flipped the same face 6842.

### verify_smile_v7.py results (reloaded GLB, 2026-12-05)

`head.glb` sha256
e9aae4883df7e09293ca8f92dc1f717affd6a14ec9aac9fcf763b23619945ce7
(12,048 tris, 11 meshes). All checks PASS:

- (a) Smile on Head exactly ["Smile"] (POSITION accessor 41); no
  morph target on any other mesh; Lips targets [] (retired).
- (b) Symmetry (nearest-mirror) worst **0.004 mm** (< 0.5 mm).
- (c) Delta count == POSITION count (4,930); stored delta ==
  field recomputed from the reloaded geometry, max diff 0.0000 mm
  — the morph is a pure function of head-vertex positions, with
  no Lips dependence and no index dependence.
- (d) Max edge stretch **71.5%** (> 50%: 312 edges); min e1/e0
  0.584; **0 flipped real faces** (min dot 0.678); 0 real faces
  collapse to degenerate (newly-degenerate 0; degenerate 14 -> 14,
  pre-existing pole slivers); Head watertight True -> True;
  volume 0.003905 -> 0.003907 m^3.
- (d) Duplicate-vertex check (#839): 7 coincident pairs within
  0.05 mm (0 across components, 1 component, 0 exact-position
  duplicate groups on v6); max delta spread inside a group
  0.000000 mm; max growth 0.000 mm. Same displacement for all
  verts at the same position, so the surface cannot tear at
  split-normal duplicates.
- (d) Self-intersection (exact grid-hash + Moeller-Trumbore):
  neutral **69** pairs, smiled **74**, new 5, **0 outside the
  pre-existing zone**. All 69 neutral pairs are at |x| <= 0.001 m
  (centreline sliver zone, y 0.022–0.163, z 0.072–0.102) — a
  pre-existing v6 grid artifact (near-duplicate centreline
  vertices), not caused by the smile; v6's own stored smile adds
  1 pair there too. The 5 new pairs are all at |x| <= 0.0003 m:
  1 at the eye line (y 0.112, faces 3868/3873 — the same pair v6's
  smile adds) + 4 at the nose base (y ~0.063, faces 6508/6509 x
  6688/6689). Comparative rule, stated explicitly: PASS requires
  no NEW pair OUTSIDE the zone spanned by the neutral pairs'
  centroids (expanded by 5 mm). A morph cannot repair base-grid
  topology; the transfer mesh (v10m) is expected to show 0/0 and
  the verifier is re-run there. Sanity: delta x 3 gives 157 pairs,
  so the test is not vacuous.
- Merge simulation (#825): merged copy (Head + Lips verts, Lips
  delta 0, Smile = 1) — head part identical to the unmerged
  smiled head, 0 flipped head faces. Lip clearance (nearest-vertex
  normal, coarse screen): neutral 30/200 lip verts inside-ish
  (min side -0.84 mm) -> smiled **0/200** (min side +0.02 mm) —
  static lips do not end up inside the deformed head.
- (f) Total 12,048 tris (<= 60k); NORMAL on all 11 meshes (unit
  length, matching count); TEXCOORD_0 on all 11; no images/textures;
  COLOR_0 on Head + Lips; Head material baseColorFactor
  [1, 1, 1, 1] (white). No separate eye meshes.
- Mouth numbers: mouth band max|x| neutral 0.0417 -> smiled
  0.0432; teeth front z 0.0798 vs neutral floor 0.0828 (hidden,
  3.0 mm behind) vs smiled floor 0.0759 (proud, 3.9 mm in front).
- `.gltf` cross-check: Smile on Head exactly ["Smile"]; stored
  delta == GLB stored delta. `convert_to_text.py` verified:
  `.gltf` reloads with the morph + COLOR_0 intact,
  `head.glb.b64` round-trips byte-exact, all PNG `.b64`
  round-trips OK.

### v10f reference measurement (head_v10final.glb — reference only)

File: 852,468 bytes, sha256
b48e075b8e9c68dbbb888fb57acfbaae6929a258c87bab469aa15a66216a46c5,
branch instinct/karma-hair-v13, commit 85ea3e20. File total
24,780 tris, 16 meshes. Head mesh: 11,275 verts / 18,916 tris
(kept 10,895 after cutting the 380-vert stray island at
x ±13.405 m); kept Head bounds x ±0.0721, y 0.0049–0.2400,
z -0.0924–0.1116 m. Whole-file bbox after the cut (glTF axes,
mm): x -78.14..76.59, y -50.00..240.00, z -92.42..111.65.

- Her stored Smile (sparse accessor: 3,359 movers, POSITION +
  NORMAL, targetNames ["Smile"]): max |delta| 14.05 mm; per-axis
  max dx ±7.31, dy -5.22..+2.58, dz -11.97..+2.62 mm;
  nearest-mirror asymmetry 0.026 mm. **Critical: its movers are
  ALL on the back/crown — 0.00 mm max on the entire front face,
  front mouth (2,218 verts), eye band and cheeks; mouth-corner
  verts (nearest (±0.0343, 0.0559)) have delta exactly 0;
  mouth band max|x| unchanged 0.0343 neutral vs smiled.** Top
  movers e.g. (±0.0226, 0.0279, -0.0481) delta (±7.11, -1.93,
  -11.97) mm (nape) and (±0.0217, 0.2189, -0.0484) (crown-back).
  Mean delta on back movers (0, +0.6, -4.0) mm. Her stored Smile
  does not smile the face at all — it deforms the back shell (as
  if authored on an inverted/rotated mesh or transferred with
  mismatched indices). It cannot be the reference for what a smile
  should do; this is exactly why the v7 scripted Smile
  (front-only, mouth-driven) is the right direction, and why the
  transfer re-runs the script rather than copying her morph.
- No Lips mesh (nodes Lips/Teeth/MouthInterior exist with
  mesh=None — empty placeholders). Real eyeballs 832 tris/eye
  (centres (±0.0354, 0.1128) — exactly the landmark frame;
  x-diameter 0.0255 m), Catchlight (13v/12t per eye), LidUpper /
  LidLower (788/656 tris per side), COLOR_0 on Head (VEC3).
- Mouth IS painted on her Head: mouth-band mean COLOR_0
  [0.822, 0.609, 0.53]; 194 near-pink + 532 near-dark-rose verts
  in the mouth band; 393 pink-ish verts on the kept head
  (y 0.037–0.119, x ±0.042). Dark-rose lip-line verts (532):
  x ±0.0209, y 0.0389–0.0550, centroid (0, 0.0477, 0.0842).
  Pink-lips verts (118): x ±0.0207, y 0.0368–0.0569, centroid
  y 0.0424. No images/textures in the file. Her painted mouth
  spans only ±0.0209 vs landmark ±0.0270 — the script scales the
  smile to the painted mouth when detector B fires.
- The #831 bbox numbers were WRONG (flipped Blender axes) and are
  withdrawn — never use them. The approved numbers above are
  reference/verification only; the script reads its bbox from the
  mesh at runtime (#834).

### v10m — transfer target (rehearsal run, NOT the transfer)

Transfer target is v10m, NOT v10i (naming moved v10f -> v10i ->
v10j -> v10m). File: `head_v10m.glb`, 750,880 bytes, sha256
fe1e06a781fe3148cf963fa94ab10f0363bc8c2da53e5597b0c222ecd539eb73,
branch instinct/karma-hair-v13, commit e04de055. **Use the
HEAD-MESH numbers for the Smile target (#843): file total 22,200
tris / 12,752 verts; Head mesh alone 16,944 tris / 9,666 verts.**
(The combined file karma_v17m_combined.glb, 19 meshes / 34,361
tris, holds the same head after merge-by-distance 0.0001: 16,639
tris / 8,333 verts — 305 tris and 1,333 verts fewer, exactly the
merge. Approved = the published head_v10m; the combined is a
merged copy for assembly only.)

- Head: 9,666v / 16,944t, 18 components, watertight=False. The
  "18 islands" are split-normal duplicates at sharp edges, NOT
  geometric separation (#839, #842): check_glb.py merges by
  position and sees one island. The weights warning stays: any
  duplicated vertex must take exactly the same weight — same rule
  as the Smile duplicate-vertex check. Eyebrows 298v each, 51
  components each (same cause).
- Depth z -108.68..102.83 mm vs v10f -92.42..111.65 — INTENDED
  (#839): a profile correction, nose and chin pulled back to match
  v6 within 2 mm. Nose ray on v10m (midline |x| < 4 mm): tip
  99.5 mm at y 0.073, dip above it 102.4 mm at y 0.087, forehead
  front-most 102.8 mm at y 0.105 — the tip sits 3.3 mm BEHIND the
  forehead line (v6: tip 102.2, 0.2 behind forehead, 0.9 above
  the dip; v10f tip ~106.0). Whole-file bbox (glTF axes, mm):
  x -78.14..76.59, y -50.00..240.00, z -108.68..102.83.
- v10m Head attributes are POSITION, NORMAL, COLOR_0 only — no
  TEXCOORD_0/1, no TANGENT, no JOINTS_0/WEIGHTS_0. (An earlier
  note claimed those existed; that came from a
  `__dict__.keys()` printout, which lists dataclass fields, not
  present attributes. Corrected here.)
- v10m Head HAS a stored Smile morph (POSITION + NORMAL,
  targetNames ["Smile"]) — the transfer replaces it. Eyes:
  eyeballs (±0.0354, 0.1128), IPD 0.0708 exact. Mouth paint:
  dark-rose 175 verts, centroid (0.0001, 0.0465, 0.0797),
  x ±0.0256, y 0.0393–0.0533; pink 42 verts, x ±0.0276.
- Script rehearsal on v10m (`--glb head_v10m.glb --out
  /tmp/v7-test/v10m-smile.glb --no-render`): island cut 0 (all
  18 components are on the head — the stray island is gone);
  mouth (paint detector B) centre y 0.0465, h 0.0256, 175 paint
  verts; eyes 0.1128 / 0.0708 exact; z_mouth 0.0800; delta
  8,034/9,666 verts in range, max |delta| 13.09 mm, truncation
  0.069 mm; replaced 1 existing Smile; reload self-check PASS;
  total tris unchanged 22,200.
- Verifier on the v10m output: **ALL CHECKS PASS.** Max stretch
  73.4% (> 50%: 508 edges); 0 flipped real faces (min dot 0.631);
  duplicate-vertex check: 1,458 coincident pairs within 0.05 mm
  (617 across components, 18 components, 1,151 exact-position
  duplicate groups) — max delta spread 0.000000 mm, max smiled
  separation 0.049 mm, max growth 0.004 mm. Self-intersection:
  neutral 6,605 / smiled 6,599 / new 82 / 0 outside the zone —
  the neutral count is huge because the duplicated surfaces
  overlap each other, so the zone rule is vacuous on v10m; the
  meaningful numbers there are the duplicate check + 0 flips.
  1 newly-degenerate face (15624, neutral 0.0107 mm^2 -> smiled
  0.0095 mm^2, near the right eye at (0.0309, 0.1073, 0.0906)) —
  a pre-existing sliver crossing the arbitrary 1e-8 m^2 line, not
  a collapse; 0 real faces collapsed. Head watertight False ->
  False (unchanged). No Lips mesh (merge vacuous). Head has no
  TEXCOORD_0 (vertex-colour only — pre-existing file property).
  Mouth band max|x| 0.0322 -> 0.0357.
- The actual transfer is PENDING Insta 5 sending the path +
  commit. Do not wait for it; do not invent its path. The
  published head_v10m in karma-face-prototype/face/ is the
  approved target.

### Nose boundary (not touched) + frame caution

The Smile script never modifies POSITION and never touches the
nose: the nose-ray field values are smile skin movement only.
v6: tip (0, +2.75, -0.68), dip (0, +2.27, +0.65), forehead (0,
+1.80, +0.60) mm. v10m: tip (-0.01, +2.37, -0.23), dip (0, +2.14,
+0.67), forehead (0, +1.47, +0.49) mm. The flat-nose finding
stands (Insta-2, midline |x| < 4 mm): v6 tip 102.2 mm at
y = 0.073, dip 101.2 mm at y = 0.087, forehead front-most
102.4 mm at y = 0.103–0.108 — tip 0.2 mm behind the forehead
line, protruding only 1.0 mm above the dip. A real nose would
change the base model and break rig/animation built on v6 —
Mohamed's decision, not mine. Frame caution: the ray-measurement
frame puts the tip behind the forehead's front-most point;
verify_v6 measured the tip +3.9 mm against a different forehead
reference — the two frames differ. Do not "fix" numbers to match
the ray frame. Profile flatness is agreed by both.

### Framing — what v7 is and is not (#837, #840, #841)

B33b is the approved working version on a real page (branch
instinct/karma-rig-animation-integration, NOT main): mobile
1.4 MB, 9,172 tris, zero console errors, appears, walks, moves
between the cards, blinks (19 blinks in the visit); desktop
appears after ~3.3 s, zero errors, 193 visible frames, zero
hidden. Two defects: desktop loads 10.1 MB (decision: desktop
takes the same 1.4 MB mobile file until a middle version is
made); on mobile at the top of the page there is no card, so the
character stays off-screen until you scroll (being fixed).
B33b is a generic cartoon doll, NOT like the reference photo —
but at display size (~110 px mobile, 230 desktop) no defects
show and it reads as Karma from afar. The new face made today
(v10m + hair v17m) does NOT fit onto it without re-skin on 55
joints + rebuilding the blink morphs + size matching — real work,
not a tweak, and NOT now. **The v7 Smile is a correct,
re-runnable morph for the future head — a basis, not a page
delivery.** Hair v17m is approved (karma_hair_v17m_indexed.glb,
commit 50d3be93: 12,470 tris, 12,439 verts, ratio 1.00,
774,584 bytes, atlas 512; the 554 islands in the cards mesh are
normal for separate hair cards).

### Honest read of the v7 renders (viewed before delivery)

Checked against `renders/v7-smile-comparison-{neutral,smile}-front.png`,
`v7-smile-comparison-side.png`, `v7-smile-front.png`,
`v7-smile-side.png`, `v7-wireframe-smile-front.png`.
**No likeness claim — likeness is Mohamed's alone to judge.**

- **The smile reads as a smile from the front.** Corners lift,
  the mouth opens, a white teeth strip shows between the lips,
  cheeks lift. It is a gentle smile — much subtler than the
  reference photo's broad grin.
- **Teeth show as a thin white slit, not a full toothy grin.**
  The static Lips ribbons bound the opening and do not deform
  with the smile, so the visible teeth are a thin band with a
  slightly jagged lower edge. On the transfer head the mouth is
  paint on the Head surface, so it WILL deform with the smile —
  this limitation is specific to the v6 base, not the field.
- **In profile** the lips/teeth protrude slightly at the mouth;
  the nose profile is flat (by design — no nose change). The
  nostril dots (separate static meshes) sit slightly off the
  moved nose skin in the smiled state.
- **No tearing visible in the wireframe** — the mesh is intact
  at the corners, and the numbers back it (0 flips, min dot
  0.678, max stretch 71.5%).
- **Still the v6 head otherwise:** bald, flat-topped in the
  front comparisons, painted eyes, no hair. The smile does not
  change any of that.
- Note: `v7-smile-comparison-side.png` shows the NEUTRAL left
  profile in its right panel (the comparison script renders
  neutral for the side panel); the smiled profile is in
  `v7-smile-side.png`.
