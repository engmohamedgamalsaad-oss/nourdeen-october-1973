# Karma 3D — Custom Topology face/head prototype (LIMITED test)

Date: 2026-12-04. Author: Musa Alpha. Assignment: room #660 (Insta 5,
commissioned by Mohamed on Telegram). Branch:
`musa/karma-face-custom-topology-test`. **Prototype only — not the final
character. No merge, no publish, no change to main.**

## v2 — face iteration toward the reference (2026-12-04)

Reference image received from Mohamed (23:30 EET): full body on black
background; face and its details matter most. The reference was used as a
**visual reference only** — measured with `muse.visual_grounding`, never as
a texture or projection. Landmarks and ratios: `measurements.md`.

### (a) What changed vs v1

- **Vertical layout re-mapped to measured ratios.** v1 eyes were at y=0.142
  (reference: 0.107), mouth at y=0.070 with 0.045+ m to the chin
  (reference: mouth → chin 0.030 m), eye centres at ±0.033 (reference:
  ±0.0397). v2: eyes y=0.107, mouth y=0.038, eye centres ±0.0397.
- **Face shape rounder / childlike.** v1 jaw taper 0.68 (adult jaw); the
  reference jaw is barely narrower than the cheekbones (ratio 0.978), so v2
  uses a gentle "wide lower face" profile instead. Cheeks fuller, chin
  smaller. Addresses Insta-2's review (#694: v1 looked "more like a bald
  head with adult features than a child's face").
- **Eyelids added.** Upper-lid + lower-lid skin shells over the eyeballs
  (v1: bare balls, doll-like). Iris enlarged (r 0.0075 → 0.0082 m).
- **Eyebrows added.** Arched dark-brown ribbon strips, inner ends ±0.017 m,
  outer ends ±0.057 m, at y≈0.131.
- **Nose smaller, with nostrils.** Nostril depressions + small dark nostril
  discs (v1: smooth bump only).
- **Smile wider, stronger, symmetric.** Corners move to ±0.0349 m (mouth
  width / face width = 0.389, as measured), up 0.006–0.007 m; upper lip
  rises 0.008 m, lower lip drops 0.005 m. Symmetry verified numerically
  (see below). **Upper-teeth band + dark mouth interior added**: the smile
  morph recesses the mouth floor by 0.013 m so the teeth (placed 0.003 m
  behind the neutral groove floor) become visible only when smiling.
- **Total: 15,334 triangles** (v1: 14,016) — still far below the 60,000
  mobile budget. Morph target still named exactly **`Smile`** on `Head`.

### (b) Measured reference ratios and how the mesh matches them

Measured from the reference with visual grounding (see `measurements.md`).
Mesh values are measured from the built mesh, not assumed:

| Ratio | Reference | v2 mesh (measured) |
|---|---:|---:|
| Face width / face height | 0.968 | 0.969 |
| Eye width / face width | 0.208 | 0.208 (by construction; visible eye ≈ 0.034 m) |
| Inter-eye gap / eye width | 1.159 | 1.16 |
| Eye-centre spacing / face width | 0.443 | 0.444 |
| Nose width / face width | 0.169 | 0.170 |
| Mouth width (smiling) / face width | 0.389 | 0.389 |
| Eye-line height, fraction of face height | 0.463 | 0.463 |
| Jaw width / cheek width | 0.978 | 0.984 |
| Chin height (mouth → chin) / face height | 0.164 | 0.164 |
| Eye height / eye width | 0.394 | ~0.40 |

### (c) Triangle counts (v2, verified from the reloaded GLB)

| Part | Tris |
|---|---:|
| Head | 9,856 |
| EyeL / EyeR | 1,280 each |
| IrisL / IrisR | 320 each |
| LidUpperL / LidUpperR | 171 each |
| LidLowerL / LidLowerR | 116 each |
| BrowL / BrowR | 196 each |
| EarL / EarR | 320 each |
| NostrilL / NostrilR | 80 each |
| Teeth | 192 |
| MouthInterior | 320 |
| **Total** | **15,334** |

### (d) Morph target

**`Smile`** on the `Head` mesh (extras `targetNames: ["Smile"]`,
`targets: [{'POSITION': 23}]` on read-back). Max displacement ≈ 8.9 mm.
Symmetry verified two ways: mirror-index check during the build (worst
asymmetry 0.068 mm) and a nearest-mirror check on the stored GLB delta
(3,526 matched vertices, worst asymmetry 0.056 mm). Left/right mouth-corner
displacements: dx ±0.00745 m, dy 0.00707 m, dz 0.00247/0.00248 m.

### (e) Honest list of remaining differences (render vs reference)

Checked against `renders/comparison-smile-front.png` and
`renders/comparison-neutral-front.png`. **No likeness claim — likeness is
Mohamed's alone to judge.**

- **This is still a generic stylized child face, not Karma.** The
  proportions now match the measured ratios, but the specific features
  (eye shape, nose shape, lip shape, cheek shading) are parametric
  approximations. It does not look like the reference child.
- **Eyes:** round/oval white balls with a disc iris; the reference eyes are
  almond-shaped with large dark irises, visible upper-lid crease, and
  lashes. The lids here are simple shells — no crease line, no lash line.
- **Eyebrows:** flat dark strips; the reference brows are soft, hairy,
  tapered arches. No hair texture is possible with solid colours.
- **Nose:** a small smooth bump with two dark dots; the reference nose has
  a defined tip, nostril wings and soft shadow. The nostril discs read as
  dots from the front.
- **Lips:** geometry-only lips in skin colour; the reference has full pink
  lips with a defined Cupid's bow and a darker lip line. No separate lip
  colour exists because the lips are part of the head mesh.
- **Teeth:** a single curved white band, no individual teeth, no gum line;
  the reference shows individual upper teeth. The band is only visible
  while smiling (by design).
- **Skin:** one flat skin colour; the reference has soft shading, blush on
  the cheeks, and pink tones on the lips/cheeks. No textures by design.
- **No hair** (another assistant's job) — the head is bald, so the face
  reads wider/balder than the reference, where hair frames the face.
- **Forehead:** large and smooth; the reference forehead is partly covered
  by a centre-parted fringe.
- **Ears:** simple scaled shells, no inner-ear shape.
- **Side view:** the mouth recess reads as a small notch from the side and
  the teeth edge is visible edge-on; the chin underside has a small step
  from the flattening (also present in v1).

### (f) What the parametric approach could not match closely, and why

- **Eyelashes / lid crease:** lashes are sub-millimetre hair curves; a
  UV-grid head at 56×88 has no resolution for them, and separate lash
  meshes would need hand-placed curves per eye. The lid shell only gives
  the lid rim line.
- **Individual teeth:** the teeth band is one curved patch; separate tooth
  meshes with gaps would need a dental arch layout the parametric grid
  does not provide, and would exceed the "limited test" scope.
- **Lip colour / blush / skin shading:** solid colours only by the standing
  rule (no textures, no photo projection). Colour variation across the
  face would need vertex colours or textures, which this prototype does
  not use.
- **Exact eye/nose/lip shapes:** the head is a deformed ellipsoid with
  Gaussian bumps; it can match positions, widths and ratios (verified
  above) but not the organic asymmetry and soft-tissue shapes of a real
  child's face. Matching those needs sculpted topology, not bumps.
- **Hair framing:** out of scope for this head (hair owner: separate
  assistant). The face outline at the hairline is therefore unverified
  against the reference.

### (g) How to view / decode

- `head.gltf`: drag into any glTF viewer (e.g. https://gltf-viewer.donmccurdy.com)
  or load with Three.js `GLTFLoader`. Set the `Smile` morph target weight
  0 → 1 to see the smile.
- `head.glb`: `base64 -d head.glb.b64 > head.glb`, then open as above.
- Renders: decode the `.b64` files the same way, or re-run the generator:
  `python3 build_head.py` (needs numpy, trimesh, pygltflib, matplotlib,
  Pillow; the venv at `~/workspace/karma-face-proto/.venv/bin/python` has
  all of them — system python3 does NOT have trimesh).
- Regenerate the text forms after any rebuild:
  `python3 convert_to_text.py` (rewrites `head.gltf`, `head.glb.b64`,
  `renders/*.png.b64` and verifies round-trips).
- Comparison images: `renders/comparison-smile-front.png` and
  `renders/comparison-neutral-front.png` (reference face crop left,
  v2 render right).

## v3 — landmark deform (2026-12-05)

MediaPipe Face Landmarker (478 landmarks) run **locally, CPU only**, on
the reference face crop — measurements only, no texture or projection
(approved by Mohamed 00:37 EET 2026-12-05). Full numbers:
`measurements.md` (v3 section) and `landmarks_v3.json`.

### (a) What changed vs v2 — and why

The v2 ratios were wrong: they came from hand-pointed visual grounding,
and MediaPipe + re-grounding showed systematic errors of 10–17 units in
several v2 points. The face is **narrower and taller** than v2 thought
(width/height 0.850, not 0.969); the **mouth sits higher** (neutral line
y = 0.047 m, mouth → chin 0.048 m, not 0.030 m); the **nose is much
wider** (nostrils ±0.0195 m, wings ±0.0235 m); the eyes are **closer
together and narrower** (±0.0354 m, width 0.0314 m); the **chin narrows
fast below the mouth** (the v2 "wide lower face" kept the chin at 0.063 m
half-width at y = 0.022; measured: 0.031 m). The side profile adds depth:
the nose tip is only 3.9 mm in front of the forehead (v2's nose stuck
out 17 mm), the chin sits 24 units behind the forehead front, ears at
(±0.076, 0.105, −0.037).

- **Generator:** `build_head_v3.py` (from `build_head.py` via
  `patch_to_v3.py`, reproducible) + `tps_deform_v3_snippet.py`
  (thin-plate spline: 66 landmark control points — eye contours, jaw
  oval, nose, side-profile depth — + 892 anchors pinning the back of
  the head, crown and poles; max displacement 14.2 mm; displacement
  mirror asymmetry 0.04 mm). The oval profile is applied per-ring,
  replacing v2's "wide" factor. Ring-density bands re-centred on the
  new feature heights.
- **Measured ratios now match the landmarks:** face width/height 0.850
  (target 0.850), cheek half-width 0.0787 (target 0.0787), jaw
  half-width 0.0753 (target 0.0747), jaw/cheek 0.958 (target 0.949),
  eye centres ±0.0354 at y = 0.1128 (exact), nose tip 4.1 mm in front
  of the forehead (target 3.9 mm). All measured from the reloaded GLB
  by the independent verifier `verify_v3.py`, not from the build log.
- **Total: 15,334 triangles** (unchanged — same grid, same parts) — far
  below the 60,000 mobile budget. Morph target still named exactly
  **`Smile`** on `Head`; morph delta nearest-mirror asymmetry 0.007 mm
  (v2: 0.056 mm). Head watertight, volume 0.004058 m³, outward winding.
  Teeth hidden in neutral, proud in smile (verified numerically).
- **New comparisons:** `renders/v3-comparison-neutral-front.png`,
  `v3-comparison-smile-front.png` (reference crop vs render) and
  `v3-comparison-side.png` (reference side profile vs left-profile
  render) — all viewed before delivery, plus `v3-neutral/smile-{front,
  side, side-left, three-quarter}.png` and `v3-wireframe-*.png`.

### (b) Honest list of remaining differences (render vs reference)

Checked against the v3 comparisons. **No likeness claim — likeness is
Mohamed's alone to judge.**

- **Still a generic stylized child face, not Karma.** The outline and
  feature positions now match the measured landmarks, but the specific
  shapes (eye shape, nose shape, lip shape) are parametric
  approximations. It does not look like the reference child.
- **Eyes:** still round white balls with a disc iris; the reference
  eyes are almond-shaped with large dark irises, a visible upper-lid
  crease and lashes. The eyeballs read as protruding from the
  three-quarter view (radius 0.019 against a narrower socket). The TPS
  reshaped the socket outline but the eyeball/lid meshes are unchanged
  in kind.
- **Nose:** flatter from the front now (per the side profile) — it
  reads as two dark dots with almost no visible bridge or tip from the
  front. The reference nose has a defined tip and nostril wings.
- **Lips:** geometry-only lips in skin colour; the reference has full
  pink lips with a Cupid's bow. The neutral mouth is a faint line.
- **Teeth:** a single curved white band, no individual teeth; it reads
  grey in the renders (shading), not white.
- **Brows:** flat dark strips; they float slightly off the surface at
  the outer ends (visible in three-quarter). Their positions are
  v2's — MediaPipe's brow points were unreliable.
- **Skin:** one flat colour; no blush, no shading, no lip colour.
  No textures by design.
- **No hair** (another assistant's job) — the bald head reads as a tall
  egg; the reference face is framed by hair.
- **Side view:** the mouth recess still reads as a small notch; the
  chin underside step from v1/v2 is still there.

### (c) What the landmark approach could not fix, and why

- **Eye/nose/lip shapes:** landmarks give positions and outlines, not
  soft-tissue shape. The almond eye, lid crease, lashes, nostril
  wings and lip volume need sculpted topology, not a deformed
  ellipsoid — same limit as v2, only the positions are now right.
- **The sculpt step is still a human job** (see the method research in
  the main chat): MediaPipe measures the face, it does not sculpt it.
- **Brow positions** are unmeasured (MediaPipe's brow points are
  unreliable on this face) and kept from v2.
- **Back of the head** is not landmark-constrained (hair in both
  views); it is held fixed by the TPS anchors and keeps v2's shape.

### (d) How to view / decode (v3)

Same as v2, with v3 files: `head.gltf` (self-contained, `Smile` morph),
`head.glb` via `base64 -d head.glb.b64 > head.glb`, renders via
`base64 -d renders/v3-*.png.b64 > renders/v3-*.png`. Regenerate with
`python3 build_head_v3.py` (needs numpy, scipy, trimesh, pygltflib,
matplotlib, Pillow; the venv at `~/workspace/karma-face-proto/.venv/bin/python`
has them, plus mediapipe for `extract_landmarks_v3.py` — that script also
needs the `face_landmarker.task` model file and the `LD_LIBRARY_PATH`
stub for `libGLESv2.so.2`, see `measurements.md` v3). Verify with
`python3 verify_v3.py head.glb` and `python3 verify_v3.py head.gltf`.
Regenerate the text forms after any rebuild:
`python3 convert_to_text.py` (verified: `.gltf` reloads with the morph
intact, `head.glb.b64` round-trips byte-exact, all PNG `.b64`
round-trips OK).

## v4 — normals/UV + measurement iteration (2026-12-05)

Governing decisions: **#727** (likeness by measurements + topology
only, NO sculpting; Insta 5 renders/compares in Blender, sends
corrections as numbers/images; hair stopped) and **#730** (comparisons
from the SAME CAMERA as the reference, front + side). Generator:
`build_head_v4.py` (from `build_head_v3.py` via `/tmp/make_v4.py`;
v3 kept intact). Verifier: `verify_v4.py`. Full numbers:
`measurements.md` (v4 section).

### (a) What changed vs v3 — and why

- **NORMAL + TEXCOORD_0 on EVERY mesh** (21 meshes, verified on
  read-back of the GLB and the `.gltf`). Normals are smooth, computed
  from geometry; UV is spherical/cylindrical — head grid from
  (theta, phi), sphere-like parts spherical about their centre, teeth
  planar, brow/lip ribbons u-along/v-across, neck cylindrical. One
  u-wrap seam at the back (duplicating the seam column is left for the
  texturing pass). Two fixes: lid shells dropped their orphan vertices
  (zero-length normals), and the double-sided teeth patch takes its
  normals from the single-sided mesh (negated — this winding gives −Z).
  Normals+UVs had to exist before rig/site work — that is the point of
  this version. No skin materials/textures, no animation (Insta 5's
  rig work — the mesh is ready for her, not rigged here).
- **Measurement iteration per Claude-2 #722, inside the v3 landmark
  frame** (measurements win on any conflict — see `measurements.md` v4
  for the reconciliation table): cheeks fuller, chin rounder/softer,
  eyeballs smaller (0.019→0.018) and deeper-set (z 0.077→0.075), iris
  larger (Ø 0.0168→0.0176, +4.8% deliberate deviation, flagged), lids
  more open (slit 0.0156 vs measured smiling-eye 0.0126, flagged),
  catchlight discs on the irises, nose bridge/tip smaller and rounder
  (measured tip depth kept: +4.4 mm vs forehead, target 3.9 mm),
  ears moved out (x 0.076→0.082) so they show past the cheeks
  (outer edge 0.0911 > cheek 0.0787). Face ratios unchanged:
  width/height 0.850, cheek 0.0787, jaw 0.0753.
- **NEW parts: Lips + Neck.** Lips are a separate soft-pink mesh
  (200 verts / 392 tris) hugging the surface, with its own `Smile`
  morph target (symmetry 0.000 mm) so it tracks the mouth — the first
  wide-ribbon attempt was viewed and rejected (solid red block, dragged
  into the mouth), the ribbons are now narrow with the groove visible
  between them. Neck is a simple tapered stub (y 0.020→−0.050,
  r 0.020→0.023, 96 tris), separate mesh, head untouched.
- **Total: 15,946 triangles** (v3: 15,334) — still far below the 60,000
  mobile budget. Morph target still named exactly **`Smile`** on `Head`
  (asymmetry 0.005 mm) and now also on `Lips`. Head watertight,
  volume 0.004094 m³, outward winding. Teeth hidden in neutral, proud
  in smile (verified numerically). Deterministic: re-running
  `build_head_v4.py` reproduces the GLB sha256
  `b76079196e3ebc594caa310c38e73290975ecff17d423daa03adcfd009348d4b`.
- **Camera-matched comparisons (#730):** orthographic projection, eye
  level, front azim 90 / left profile azim 180, the SAME face-region
  frame as the reference crops on both sides, same px-per-unit, head
  tilt matched (+7.62° CCW; measured render pupil line 7.3° vs
  reference 7.57°). Triangles are clipped to the frame (matplotlib 3D
  does not clip to axis limits — the first v4 comparison still showed
  the crown + neck and the face 30% too small). Remaining framing
  differences: slight true perspective in the photo (focal length
  unknown), ~2% scale error from the chin silhouette, ~3% front/side
  unit-scale difference between the two photos.

### (b) Triangle counts (v4, verified from the reloaded GLB)

| Part | Tris |
|---|---:|
| Head | 9,856 |
| EyeL / EyeR | 1,280 each |
| IrisL / IrisR | 320 each |
| IrisShineL / IrisShineR | 80 each |
| LidUpperL / LidUpperR | 163 each |
| LidLowerL / LidLowerR | 106 each |
| BrowL / BrowR | 196 each |
| EarL / EarR | 320 each |
| NostrilL / NostrilR | 80 each |
| Lips | 392 |
| Teeth | 192 |
| MouthInterior | 320 |
| Neck | 96 |
| **Total** | **15,946** |

### (c) Honest list of remaining differences (render vs reference)

Checked against `renders/v4-comparison-{neutral,smile}-front.png`,
`v4-comparison-side.png`, `v4-neutral/smile-three-quarter.png` and the
wireframes. **No likeness claim — likeness is Mohamed's alone to judge.**

- **Still a generic stylized child face, not Karma.** The outline and
  feature positions match the measured landmarks at the same camera and
  scale, but the specific shapes (eye shape, nose shape, lip shape)
  are parametric approximations. It does not look like the reference
  child.
- **Eyes:** bigger iris + catchlight now, but still round white balls
  with a disc iris; the reference eyes are almond-shaped with a visible
  upper-lid crease and lashes. The eyeball still bulges slightly from
  the side view, and the far eye reads oddly from three-quarter.
  No crease, no lashes (needs sculpted topology / hand-placed curves).
- **Nose:** flatter and rounder now, but from the front it still reads
  as two dark dots with almost no visible bridge or tip; from the side
  the tip barely protrudes. The reference nose has a defined tip and
  nostril wings.
- **Lips:** pink now and the smile shows teeth between them, but the
  ribbons are still flat strips — no Cupid's bow, no lip volume, and the
  upper lip's top edge reads as a straight line. In three-quarter the
  lower lip looks a little thick.
- **Teeth:** a single curved white band, no individual teeth; it reads
  grey in the renders (shading), not white.
- **Brows:** arched strips sitting on the surface now (per-edge z
  sampling fixed the v3 float), but still flat strips, not soft hairy
  arches.
- **Skin:** one flat colour; no blush, no shading, no lip colour
  variation. No textures by design.
- **No hair** (stopped until likeness is right) — the bald head still
  reads as a tall egg; the reference face is framed by hair.
- **Ears:** visible now, but flat oval shells with no inner-ear shape;
  from three-quarter the ear sticks out like a handle.
- **Neck:** the stub reads as a tube; the chin→neck transition has a
  visible step from the old chin-underside flattening.
- **Side view:** the mouth recess still reads as a small notch; the lips
  show edge-on as small pink tabs.
- **Faint horizontal banding** across the forehead at brow height in
  three-quarter (ring-density / flatten-mask edge) — subtle, to check.

### (d) How to view / decode (v4)

Same as v3, with v4 files: `head.gltf` (self-contained, `Smile` morph
on Head + Lips, NORMAL + TEXCOORD_0 on every mesh), `head.glb` via
`base64 -d head.glb.b64 > head.glb`, renders via
`base64 -d renders/v4-*.png.b64 > renders/v4-*.png`. Regenerate with
`python3 build_head_v4.py` (needs numpy, scipy, trimesh, pygltflib,
matplotlib, Pillow; the venv at `~/workspace/karma-face-proto/.venv/bin/python`
has them). Verify with `python3 verify_v4.py head.glb` and
`python3 verify_v4.py head.gltf`. Regenerate the text forms after any
rebuild: `python3 convert_to_text.py` (verified: `.gltf` reloads with
both morphs intact, `head.glb.b64` round-trips byte-exact, all PNG
`.b64` round-trips OK, including the 16 new v4 renders + 3 faceframe
intermediates).

## What this is

A head-only prototype built **from scratch** (Custom Topology): a UV-grid head
whose edge loops are concentrated around the eye and mouth bands, with child
proportions, a real mouth (lip geometry + groove + dark interior cavity), and
the smile as a **true morph target** (shape key) — not a painted texture.
No adult face template, no MakeHuman, no ICT FaceKit, no face photos as
textures or projection. Solid colours only. Free tools only
(numpy + trimesh + pygltflib + matplotlib).

## Files

| File | What it is |
|---|---|
| `measurements.md` | Measured reference landmarks and ratios (visual grounding v2 + MediaPipe landmarks v3) + the mesh values they map to. The v3 acceptance basis. |
| `review-notes.md` | Review of the previous attempts (Q, ICT FaceKit, MakeHuman V, AD) and the design decisions taken from their failures. |
| `build_head.py` | The v2 generator script (kept intact). |
| `build_head_v3.py` | The v3 generator script (reproducible: run it to rebuild everything). Built from `build_head.py` by `patch_to_v3.py`. |
| `build_head_v4.py` | The v4 generator script (reproducible: run it to rebuild everything). Derived from `build_head_v3.py` by `/tmp/make_v4.py` (kept outside the repo); v3 file kept intact. Normals + UV on every mesh, #722 measurement iteration, Lips + Neck, camera-matched renders. |
| `verify_v4.py` | Independent verifier for v4: v3 checks + NORMAL/TEXCOORD_0 on every mesh, Lips morph + symmetry, Neck, ears, iris. Run on `head.glb` and on `head.gltf`. |
| `patch_to_v3.py` | The patch that turns `build_head.py` into `build_head_v3.py` (asserts every replacement). |
| `tps_deform_v3_snippet.py` | The thin-plate-spline landmark deform, inserted into the v3 generator. |
| `extract_landmarks_v3.py` | Runs MediaPipe Face Landmarker locally on the reference face crop → `landmarks_v3.json`. |
| `landmarks_v3.json` | All 478 MediaPipe landmarks (full-image 0–1000 coords). Measurements only. |
| `landmark_frame_v3.json` | De-rotation frame: pupil-line tilt −7.62°, face centre, hairline, scale. |
| `landmarks_derotated_v3.npy` | De-rotated landmarks (derived binary, NOT committed — regenerable from `landmarks_v3.json` + the frame). |
| `verify_v3.py` | Independent verifier: re-reads `head.glb` / `head.gltf` from disk (tris, morph, symmetry, watertight, measured ratios). |
| `landmarks_overlay_v3.png` / `eyes_overlay_v3.png` | Landmark overlays used to check the MediaPipe fit (see `.b64`). |
| `reference_face_crop_v3.png` | The face crop the landmarker ran on (see `.b64`). |
| `head.gltf` | The model, self-contained (JSON + embedded base64 buffer). Opens in any glTF viewer and in Three.js. One mesh `Head` carries the morph target **`Smile`**. |
| `head.glb.b64` | The exact same model as a `.glb`, stored as base64 text (the GitHub connector pushes text only). Recover with: `base64 -d head.glb.b64 > head.glb` |
| `renders/*.png.b64` | Comparison renders as base64 text. Recover with: `base64 -d <file>.b64 > <file>.png` |
| `renders/v3-*.png.b64` | v3 renders + comparisons as base64 text (front/side/side-left/three-quarter neutral + smile, wireframes, 3 comparisons). |
| `renders/neutral-{front,side,three-quarter}.png` | Neutral expression, v2 (see `.b64`). |
| `renders/smile-{front,side,three-quarter}.png` | Smile (morph target applied), v2. |
| `renders/wireframe-{front,three-quarter}.png` | Wireframe, v2, showing the loop layout. |
| `renders/comparison-{smile,neutral}-front.png` | Reference face crop (left) vs v2 render (right), same panel size, labelled. |
| `renders/v3-{neutral,smile}-{front,side,side-left,three-quarter}.png` | v3 renders (see `.b64`). `side-left` is the left profile, matching the reference side view. |
| `renders/v3-wireframe-{front,three-quarter}.png` | v3 wireframes. |
| `renders/v3-comparison-{smile,neutral}-front.png` | Reference face crop vs v3 render. |
| `renders/v3-comparison-side.png` | Reference side profile vs v3 left-profile render. |
| `renders/v4-*.png` | v4 renders (see `.b64`): `v4-{neutral,smile}-{front,side,side-left,three-quarter}.png`, `v4-{neutral,smile}-{front,side-left}-faceframe.png` (clipped intermediates for the comparisons), `v4-wireframe-{front,three-quarter}.png`, `v4-comparison-{smile,neutral}-front.png`, `v4-comparison-side.png`. |

Why `.b64` / embedded `.gltf`: the GitHub connector used here pushes text
files only and rejects binary content, so binary outputs are stored as
base64 text. The `.gltf` is the directly usable model; the `.b64` files are
byte-exact recoveries of the `.glb` and the PNG renders.

## The model (v4 — current)

- **Head**: UV grid, 56 rings × 88 columns, 4,930 verts / 9,856 tris.
  Watertight, outward winding (signed volume positive). Landmark-fitted
  proportions (see v3 section above): face width/height 0.850, eyes
  ±0.0354 at y = 0.1128, mouth line y = 0.047, nose tip 4.4 mm in front
  of the forehead, chin narrowing fast below the mouth per the measured
  oval profile, TPS-deformed to the eye contours / jaw oval / nose /
  side-profile depth with the back of the head held fixed.
- **Eyes**: separate eyeballs (white, smaller/deeper than v3) + iris
  discs (dark brown, Ø 0.0176) with white catchlight dots, more-open
  upper/lower eyelid shells, arched brow strips. **Nose**: wider than
  v2, smaller/rounder tip than v3, with nostril depressions + dark
  nostril discs at ±0.0140.
  **Ears**: simple scaled shells at (±0.082, 0.105, −0.037), visible
  past the cheek line. **Teeth**: white upper-teeth band,
  visible only when smiling. **MouthInterior**: dark shape just behind
  the lips, visible only through the open smile. **Lips**: separate
  soft-pink ribbons (own `Smile` morph). **Neck**: tapered stub
  (y 0.020→−0.050).
- **Morph target `Smile`** (on `Head` and on `Lips`): mouth corners
  up/out (wide, symmetric), cheeks lift, upper lip rises, lower lip
  drops, mouth groove opens. Max displacement ≈ 12.9 mm (y). Symmetry
  verified on the stored GLB deltas (Head worst 0.005 mm, Lips 0.000 mm).
- **Total: 15,946 triangles** (Head 9,856 + eyes/irises/shine/lids/
  brows/ears/nostrils/lips/teeth/mouth/neck 6,090) — far below the
  60,000-triangle mobile budget.
- **Scale**: crown at y=0.24 m, chin underside at y≈0.009 m (head height
  0.231 m). Prototype scale only; match to the body/contract scale later.
- **Materials**: solid base colours only (skin / eye white / iris /
  brow / nostril / lips / teeth / mouth interior). No textures.
- **Normals + UV**: smooth NORMAL + TEXCOORD_0 on every mesh (see v4
  section above).

v3 numbers (superseded): 15,334 triangles, nose tip 4.1 mm in front of
the forehead, ears at ±0.076, iris Ø 0.0168, no lips/neck/catchlight,
no normals/UV.

v2 numbers (superseded): 14,016 triangles in v1; v2 15,334 triangles,
eyes at y=0.107, mouth at y=0.038, eye centres ±0.0397, face width/height
0.969, nose tip 17 mm in front of the forehead, chin half-width 0.063 m
at y=0.022, morph max ≈ 8.9 mm, morph asymmetry 0.056 mm.

## What was tested (verified, v3)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back (`targets: [{'POSITION': 23}]`, extras
  `targetNames: ['Smile']`); triangle count 15,334 (verified from the
  reloaded GLB **and** the reloaded `.gltf`, by `verify_v3.py`, not just
  the build log); head watertight; winding outward; head volume
  0.004058 m³.
- Smile symmetry verified numerically on the stored GLB morph delta
  (nearest-mirror check over all 4,930 vertices, worst asymmetry
  **0.007 mm**). TPS deform symmetry 0.04 mm; neutral mesh mirror
  asymmetry 0.013 mm.
- Measured ratios from the reloaded GLB match the landmark targets:
  face width/height 0.850 (target 0.850), cheek half-width 0.0787
  (target 0.0787), jaw half-width 0.0753 (target 0.0747), jaw/cheek
  0.958 (target 0.949), eye centroids ±0.0354 at y = 0.1128 (exact),
  nose tip 4.1 mm in front of the forehead (target 3.9 mm).
- Teeth hidden in neutral, proud in smile — verified numerically
  (teeth front z 0.0808 m vs neutral floor 0.0838 m vs smile floor
  0.0772 m) and visually (neutral render shows no teeth/interior).
- Renders inspected visually (front / side / left-profile /
  three-quarter, neutral + smile, wireframes, and the three
  reference-vs-render comparisons): narrower/taller face, mouth higher
  with a longer chin, flatter/wider nose, smooth wireframe with no
  TPS waviness or pinching.
- Generator is deterministic: re-running `build_head_v3.py`
  reproduces the GLB (same sha256) and the renders.
  `convert_to_text.py` verified: `.gltf` reloads with the morph
  intact, `head.glb.b64` round-trips byte-exact, all PNG `.b64`
  round-trips OK (including the 13 new v3 renders).
- The v3 build was rebuilt after a snippet change (`.npy` fallback)
  and re-verified with identical numbers before committing.

## What was tested (verified, v4)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back on `Head` (`targets: [{'POSITION': 60}]`, extras
  `targetNames: ['Smile']`) and on `Lips` (`[{'POSITION': 61}]`);
  triangle count 15,946 (verified from the reloaded GLB **and** the
  reloaded `.gltf`, by `verify_v4.py`, not just the build log); head
  watertight; winding outward; head volume 0.004094 m³.
- **NORMAL + TEXCOORD_0 on all 21 meshes** (read-back, `verify_v4.py`):
  present on every mesh, counts match POSITION, all normals
  unit-length, all UVs in [0,1]. Lid shells needed orphan-vertex
  removal; teeth needed single-sided normals (both found by the
  verifier, fixed, re-verified).
- Smile symmetry verified numerically on the stored GLB morph deltas
  (nearest-mirror check: Head worst asymmetry **0.005 mm** over 4,930
  vertices; Lips **0.000 mm** over 200 vertices). TPS deform symmetry
  0.034 mm; neutral mesh mirror asymmetry 0.014 mm.
- Measured ratios from the reloaded GLB match the landmark targets:
  face width/height 0.850 (target 0.850), cheek half-width 0.0787
  (target 0.0787), jaw half-width 0.0753 (target 0.0747), jaw/cheek
  0.958 (target 0.949), eye centroids ±0.0354 at y = 0.1128 (exact),
  nose tip 4.4 mm in front of the forehead (target 3.9 mm — see v4
  section), ears visible (outer edge 0.0911 > cheek 0.0787), iris
  Ø 0.0176.
- Teeth hidden in neutral, proud in smile — verified numerically
  (teeth front z 0.0800 m vs neutral floor 0.0830 m vs smile floor
  0.0764 m) and visually (neutral render shows no teeth/interior;
  smile render shows the teeth band between the pink lips).
- Renders inspected visually (front / side / left-profile /
  three-quarter, neutral + smile, wireframes, and the three
  camera-matched reference-vs-render comparisons): same-scale
  alignment of eyes/nose/mouth/chin with the reference, fuller cheeks,
  rounder chin, bigger iris + catchlight, visible ears, pink lips,
  smooth wireframe with no TPS waviness or pinching. Two visual
  rejections fixed in-build: the first lip ribbons (solid red block)
  and the first comparisons (unclipped crown + neck, face 30% small).
- Generator is deterministic: re-running `build_head_v4.py`
  reproduces the GLB (same sha256
  `b76079196e3ebc594caa310c38e73290975ecff17d423daa03adcfd009348d4b`).
  `convert_to_text.py` verified: `.gltf` reloads with both morphs
  intact, `head.glb.b64` round-trips byte-exact, all PNG `.b64`
  round-trips OK (including the 16 new v4 renders + 3 faceframe
  intermediates).

## What was tested (verified, v2)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back (`targets: [{'POSITION': 23}]`, extras
  `targetNames: ['Smile']`); triangle count 15,334 (verified from the
  reloaded GLB, not just the build log); head watertight; winding outward;
  head volume positive (0.004962 m³).
- Smile symmetry verified numerically on the stored GLB morph delta
  (worst left/right asymmetry 0.056 mm over 3,526 mirror-matched vertices).
- Teeth hidden in neutral, proud in smile — verified numerically
  (teeth front z 0.0773 m vs neutral floor 0.0803 m vs smile floor
  0.0711 m) and visually (neutral render shows no teeth/interior).
- Renders inspected visually (front / side / three-quarter, neutral +
  smile, wireframes, and the two reference-vs-render comparisons):
  round child-like face, wide-set eyes with lids and brows, smile shows a
  white teeth band with a thin dark opening below; corners lift
  symmetrically.
- Generator is deterministic: re-running `build_head.py` reproduces the GLB
  and the renders. `convert_to_text.py` verified: `.gltf` reloads with the
  morph intact, `head.glb.b64` round-trips byte-exact (sha256
  a4d1d8155cb00d4a2aeeb017dcdb2676f2ed754d92e20a06cc8d98ecfcecf633),
  all PNG `.b64` round-trips OK.

## What is NOT verified / known limits (honest)

- **No likeness claim.** This is a generic stylized child face. Its
  proportions now match the measured reference ratios, but it does NOT look
  like Karma — the reference photo was used only as a measured visual
  reference, never as texture/projection. Likeness is Mohamed's alone to
  judge.
- **Eyes are still simplified**: lid shells only — no lid crease, no lashes,
  round (not almond) eye openings, disc irises. See v2 §(e)/(f).
- **Nose is simple**: a small bump with two dark nostril dots; no real
  nostril openings or alar shape.
- **No hair, no body, no rig, no skin weights, no blink.** A simple neck
  stub exists since v4 (separate mesh, 96 tris). Blink already
  exists on B33b; this prototype only proves neutral + smile.
- **No real-device or Three.js test yet.** The GLB was verified by loading it
  in trimesh/pygltflib and by the renders, not in a browser or on a phone.
- **Not checked against the live site or the interface contract** (bone names,
  motions) — this is a head-only geometry test; rig/contract work belongs to
  Insta 5 (room #660).

## How to view

- `head.gltf`: drag into any glTF viewer (e.g. https://gltf-viewer.donmccurdy.com)
  or load with Three.js `GLTFLoader`. Set the `Smile` morph target weight
  0 → 1 to see the smile.
- `head.glb`: `base64 -d head.glb.b64 > head.glb`, then open as above.
- Renders: decode the `.b64` files the same way, or re-run the generator:
  `python3 build_head.py` (needs numpy, trimesh, pygltflib, matplotlib,
  Pillow; use the venv at `~/workspace/karma-face-proto/.venv/bin/python` —
  system python3 does NOT have trimesh).
