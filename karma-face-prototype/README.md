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

## v5 — measurement/topology iteration on v4 (2026-12-05)

Reviews driving it: **#740** (Insta-2's read-only review of v4 — lips two
flat strips with a gap, eyes protruding balls, side profile weakest: back
of head too big/round, nose barely visible, jaw/chin off, ear position
far) and **#742 point 3** (Insta 5's measurement note — reference eyes
higher + wider, mouth smaller + closer to the chin, jaw smaller; model
opposite in all three). Generator: `build_head_v5.py` (from
`build_head_v4.py`; v4 kept intact). Verifier: `verify_v5.py`. Full
numbers: `measurements.md` (v5 section). NO sculpting, NO hair, NO
skin/textures, NO rig — measurements + topology only.

### (a) What changed vs v4 — and why

- **Lips closed + volume + Cupid's bow.** v4's ribbons left a 10.3 mm gap
  between them (upper bottom edge 0.0528, lower top edge 0.0425) — two flat
  pink strips. v5 ribbons meet at the mouth line with a 1 mm groove
  (upper 0.0475..0.0617, lower 0.0349..0.0465); the upper top edge carries
  a Cupid's bow (peaks at |x| ≈ 0.009, dip at the centre); thickness
  0.002 → 0.0032, head lip bumps fuller (0.0065/0.0075). The neutral mouth
  is now a closed pink mouth with a line, not two strips.
- **Smile field fixed for the wide lips.** The first v5 smile showed NO
  teeth: the head smile field's upper-lip-rise term peaks exactly where
  the wide lower ribbon's top edge sits, so the lower ribbon rose instead
  of dropping and covered the teeth. New `lips_smile_delta_fn` splits
  cleanly at the mouth line (above it +0.008, below it −0.005, same
  corners as the head field). Teeth visible again in the v5 smile.
- **Eyes smaller and deeper-set.** Eyeball r 0.018 → 0.0165, centre z
  0.075 → 0.072; iris/shine follow (0.0880/0.0906); lid shells r 0.020 →
  0.0185 (slit 0.0156 → 0.0144); socket deeper (0.007 → 0.0085).
  Protrusion 8.9 mm → 4.4 mm (ball front 0.0885 vs socket surface 0.0841).
  Iris Ø kept 0.0176 (+4.8% deliberate deviation, flagged as in v4).
- **Back of head reduced.** z × (1 − 0.10) at the back pole, before the
  TPS so the anchors hold it. Back z −0.0943; head depth 0.1971 m (v4:
  0.205).
- **Nose bridge/tip definition — without faking the depth.** The first
  v5 bridge put the bridge (z 0.1073) in front of the tip (0.1028); it
  was cut back (bridge 0.002, ridge trace 0.0005) so the tip is now the
  front-most point and reads in profile. Measured tip depth by TWO
  methods (both recorded, they differ by 1.3 mm): pinned landmark vertex
  **+3.9 mm (exact target)** vs max-z near the tip **+5.2 mm** (TPS
  overshoot at the tip bump's shoulders). Upper lip in profile: the
  bump peak was 11 mm proud of the side-view line; a new TPS pin at the
  peak (y 0.055) brings the silhouette to 0.0901 (+4.4 mm residual —
  shoulder pins were tried and reverted, they moved the lip 0.4 mm
  while pushing the nose tip +0.7 mm).
- **Ears repositioned to the front-photo tragus landmarks** (lm 234/454:
  ±0.0787 @ y 0.098): centre (±0.082, 0.105) → **(±0.079, 0.100, −0.037)**;
  the side view's y 0.105 is recorded but the front photo wins (the side
  view is a generated image). Outer edge 0.088 — still visible.
- **#742 cross-check (recorded, not silently overridden):** Insta 5's
  three points were each checked against landmarks_v3.json. Eyes and
  mouth: **DISAGREE** — the mesh already matches the landmarks exactly
  (eye centres ±0.0354 @ y 0.1128, fraction 0.434; smile corners ±0.0343
  @ y 0.0559; mouth→chin 0.0476), so no eye/mouth position was moved on
  her note alone; possible causes of her visual read (more-open neutral
  eye, unmeasurable neutral mouth width, v4's strip lips) are flagged
  for her with a request for her measured numbers. Jaw: **AGREE in
  direction, small** — mesh 0.4–0.6 mm wide at tight tolerance; v5
  tightened the cheek push (0.004 → 0.0035, y-σ 0.028 → 0.022): jaw
  0.0747 (exact at tol 0.001), chin-side 0.0702 (+0.4 mm). The v4
  "chin-side +1.3 mm" reading was partly a ±0.004 measurement-window
  artifact (it picks up the next ring up).
- **#722 ratio recorded again:** face width/height stays **0.850** —
  "shorter + wider" NOT applied as a ratio.
- **Total: 15,946 triangles** (unchanged) — still far below the 60,000
  mobile budget. Morph target still named exactly **`Smile`** on `Head`
  (asymmetry 0.006 mm) and on `Lips` (0.000 mm). Head watertight,
  volume 0.003879 m³ (v4: 0.004094 — the back-of-head reduction).
  Teeth hidden in neutral, proud in smile (verified numerically).
  Deterministic: re-running `build_head_v5.py` reproduces the GLB sha256
  `a60ceed2d66c53108c88740bb62fc639b1c16e3272bcd0286189b78b18abaf95`.
- **New comparisons:** `renders/v5-comparison-neutral-front.png`,
  `v5-comparison-smile-front.png` (reference crop vs render) and
  `v5-comparison-side.png` (reference side profile vs left-profile
  render) — all viewed before delivery, plus `v5-neutral/smile-{front,
  side, side-left, three-quarter}.png` and `v5-wireframe-*.png`.

### (b) Triangle counts (v5, verified from the reloaded GLB)

Unchanged from v4 (same grids/parts): Head 9,856; EyeL/R 1,280 each;
IrisL/R 320 each; IrisShineL/R 80 each; LidUpperL/R 163 each;
LidLowerL/R 106 each; BrowL/R 196 each; EarL/R 320 each; NostrilL/R 80
each; Lips 392; Teeth 192; MouthInterior 320; Neck 96. **Total 15,946.**

### (c) Honest list of remaining differences (render vs reference)

Checked against `renders/v5-comparison-{neutral,smile}-front.png`,
`v5-comparison-side.png`, `v5-smile-front.png`,
`v5-neutral/smile-three-quarter.png` and the wireframes. **No likeness
claim — likeness is Mohamed's alone to judge.**

- **Still a generic stylized child face, not Karma.** Positions match
  the landmarks, but the specific shapes are parametric approximations.
  It does not look like the reference child.
- **Lips:** the neutral mouth is closed now, but the lips read as a flat
  pink band with hard rectangular edges; the Cupid's bow is only just
  visible; the mouth looks a little wide and straight. The smile shows
  teeth again, but the opening is tall and the lower lip is a broad pink
  band — grinny rather than the reference's closed-lip smile.
- **Eyes:** less protruding (4.4 mm vs 8.9 mm), but still round white
  balls with big dark disc irises from the front; the lids do not read
  as lids, no crease, no lashes, and the iris sits toward the nose so
  the eyes can look slightly cross-eyed in the flat render.
- **Nose:** tip now the front-most point and visible in profile, but
  from the front it still reads as two dark dots with almost no visible
  bridge or tip.
- **Side view:** back of head smaller but still a big round dome (bald
  egg, no hair); chin slightly weak/recessed; jaw line smooth; upper
  lip still +4.4 mm proud of the profile line (recorded).
- **Ears:** repositioned and visible, but flat oval shells with no
  inner-ear shape; from three-quarter the near ear sticks out like a
  handle.
- **Brows:** thin dark diagonal strips; the outer ends angle down
  steeply, which can read as a slight frown.
- **Teeth:** a single curved white band, no individual teeth; reads
  slightly grey in the renders (shading), not white.
- **Skin:** one flat colour; no blush, no shading. No textures by design.
- **No hair** (stopped until likeness is right) — the bald head still
  reads as a tall egg; the reference face is framed by hair.
- **Faint horizontal banding** across the forehead at brow height in
  three-quarter (as in v4) — subtle, still there.

### (d) How to view / decode (v5)

Same as v4, with v5 files: `head.gltf` (self-contained, `Smile` morph
on Head + Lips, NORMAL + TEXCOORD_0 on every mesh), `head.glb` via
`base64 -d head.glb.b64 > head.glb`, renders via
`base64 -d renders/v5-*.png.b64 > renders/v5-*.png`. Regenerate with
`python3 build_head_v5.py` (needs numpy, scipy, trimesh, pygltflib,
matplotlib, Pillow; the venv at `~/workspace/karma-face-proto/.venv/bin/python`
has them). Verify with `python3 verify_v5.py head.glb` and
`python3 verify_v5.py head.gltf`. Regenerate the text forms after any
rebuild: `python3 convert_to_text.py` (verified: `.gltf` reloads with
both morphs intact, `head.glb.b64` round-trips byte-exact, all PNG
`.b64` round-trips OK, including the 16 new v5 renders + 3 faceframe
intermediates).

- **No real-device or Three.js test yet.** The GLB was verified by loading it
  in trimesh/pygltflib and by the renders, not in a browser or on a phone.
- **Not checked against the live site or the interface contract** (bone names,
  motions) — this is a head-only geometry test; rig/contract work belongs to
  Insta 5 (room #660).


## v6 — shader-eye round (2026-12-05)

Driven by Musa's own viewing + Insta-2's #750 review + Insta 5's #745
finding (her real eye opening + eyeball FAILED: the skin around the
eye protrudes ~17 mm, so she removed the eyeball and draws the eye on
a closed surface with a shader). Generator: `build_head_v6.py` (from
`build_head_v5.py`; v5 kept intact). Verifier: `verify_v6.py`. Full
numbers: `measurements.md` (v6 section). NO sculpting, NO hair, NO
skin/textures, NO rig — measurements + topology + procedural vertex
colour only. Frame/numbers UNCHANGED (MediaPipe 478, IPD 0.0708 m).

### (a) What changed vs v5 — and why

- **Shader eye.** The 10 separate eye meshes are GONE (EyeL/R,
  IrisL/R, IrisShineL/R, LidUpperL/R, LidLowerL/R). The eye region
  is closed on the head surface (socket 0.0085 → 0.0025, no bulge)
  and the eye is PAINTED with VERTEX COLOURS (`COLOR_0` on Head):
  almond opening 0.0314 × 0.0144 m, white sclera, dark-brown iris
  Ø 0.0176, pupil, white catchlight, dark upper lash line, subtle
  lower lid line; a raised upper-lid edge ridge (+0.0012) replaces
  the lid shells in the geometry. Head material base colour is white
  in the GLB (cloned in post-processing — trimesh dedupes identical
  materials, so changing it in place would have turned the ears/neck
  white too). Subtle painted shading: nose-bridge highlight,
  alar-groove shadow, nose-base shadow, under-lip shadow, soft cheek
  blush. Two paint bugs found by viewing + a vertex diagnostic and
  fixed in the same round: the first lip line painted the back rows
  too (whole mouth read maroon) and the first catchlight was
  unmirrored (one pupil half-white) while the first blush lightened
  the pupils by 10%.
- **Mouth.** Cupid's bow strengthened (head bump 0.50/−0.45; ribbon
  edge settled at 0.30/−0.35 after 0.45/−0.50 read as a bat-wing);
  lip LINE painted dark rose on the Lips mesh edge rows (`COLOR_0`
  on Lips); ribbon corners softened (taper to 0.12). Smile less
  grinny: recess 0.013 → 0.010, upper-lip rise 0.008 → 0.006,
  lower-lip drop 0.005 → 0.004 (corners stay at the landmark
  ±0.0343 @ y 0.0559); teeth near-white (0.98).
- **Nose.** Bridge 0.002 → 0.003, tip 0.015 → 0.016 (σ 0.010 →
  0.009), wings 0.006 → 0.007, alar groove 0.002 → 0.003; tip depth
  still +3.9 mm pinned, max-z improved +5.2 → +4.6 mm.
- **Side profile.** Chin bump 0.004 → 0.006; chin underside flatten
  made smooth (no more shelf/notch); upper-lip bump cut twice
  (0.0065 → 0.0050 → 0.0035) for the +4.4 mm profile residual — it
  barely moved (−7.1 → −7.5 mm vs the −11.7 mm target, residual
  +4.2 mm): the silhouette is set by the base ellipsoid + TPS field,
  not the lip-bump amplitude; recorded, not chased further. Chin
  front −21.6 mm vs −23.4 mm (residual +1.8 mm, was +1.9).
- **Brows.** Tapered, graduated (0.0052 → 0.0010 at the outer tip),
  arch 0.0035 → 0.0045; POSITION STAYS y 0.131, 14.4 mm above the eye
  line — hand-set, NOT a landmark measurement.
- **Total: 12,048 triangles** (v5: 15,946), 11 meshes — still far
  below the 60,000 mobile budget. Morph target still named exactly
  **`Smile`** on `Head` (asymmetry 0.005 mm) and on `Lips`
  (0.000 mm). Head watertight, volume 0.003905 m³. Teeth hidden in
  neutral, proud in smile (verified numerically). Deterministic:
  re-running `build_head_v6.py` reproduces the GLB sha256
  `3c52117d01277019e5bc4bae6877ac9e42daed4268fe7c3fe94a40c03d59f7cc`.
- **New comparisons:** `renders/v6-comparison-neutral-front.png`,
  `v6-comparison-smile-front.png` (reference crop vs render) and
  `v6-comparison-side.png` (reference side profile vs left-profile
  render) — all viewed before delivery, plus `v6-neutral/smile-{front,
  side, side-left, three-quarter}.png` and `v6-wireframe-*.png`.

### (b) Triangle counts (v6, verified from the reloaded GLB)

Head 9,856; BrowL/R 196 each; EarL/R 320 each; NostrilL/R 80 each;
Lips 392; Teeth 192; MouthInterior 320; Neck 96. **Total 12,048.**
(EyeL/R 1,280 each, IrisL/R 320 each, IrisShineL/R 80 each,
LidUpperL/R 163 each, LidLowerL/R 106 each — 3,898 tris — removed.)

### (c) Honest list of remaining differences (render vs reference)

Checked against `renders/v6-comparison-{neutral,smile}-front.png`,
`v6-comparison-side.png`, `v6-smile-front.png`,
`v6-neutral-three-quarter.png` and the wireframes. **No likeness
claim — likeness is Mohamed's alone to judge.**

- **Still a generic stylized child face, not Karma.** Positions match
  the landmarks, but the specific shapes are parametric approximations.
  It does not look like the reference child.
- **Eyes:** no more balls and no cross-eyed read — almond openings
  with dark irises, white corners and a catchlight. But the grid is
  coarse at the eye (~4 mm/vertex): the iris/pupil/sclera boundaries
  are soft and slightly blotchy, the pupil is only just resolved
  (8 verts), and the iris reads a little large and staring. No
  lashes, no lid crease line (only the ridge).
- **Lips:** closed pink mouth with a visible lip line and a subtler
  Cupid's bow; the smile shows a clean white teeth strip, less
  grinny than v5. But the mouth still reads wider and darker red
  than the reference's, and the upper lip keeps a faint bat-wing
  from the bow.
- **Nose:** tip leads in profile, but from the front it still reads
  mostly as two dark nostril dots with a faint bridge — the painted
  shading is too subtle at this grid resolution to carry the nose.
- **Side view:** best yet — nose tip leads, lips don't jut visually,
  chin present with a softer underside — but the back of the head is
  still a big round bald dome, the jaw line is smooth, and the ear
  is a flat oval shell.
- **Brows:** tapered arches now, much softer than v5's diagonal
  strips — but still solid ribbons, not soft hairy arches.
- **Teeth:** a single curved white band, no individual teeth; reads
  white now (not grey).
- **Skin:** one flat colour + subtle painted blush/shading. No
  textures by design.
- **No hair** (stopped until likeness is right) — the bald head still
  reads as a tall egg; the reference face is framed by hair.
- **Faint horizontal banding** across the forehead at brow height in
  three-quarter (as in v4/v5) — subtle, still there.

### (d) How to view / decode (v6)

Same as v5, with v6 files: `head.gltf` (self-contained, `Smile` morph
on Head + Lips, NORMAL + TEXCOORD_0 on every mesh, COLOR_0 on Head +
Lips), `head.glb` via `base64 -d head.glb.b64 > head.glb`, renders via
`base64 -d renders/v6-*.png.b64 > renders/v6-*.png`. Regenerate with
`python3 build_head_v6.py` (needs numpy, scipy, trimesh, pygltflib,
matplotlib, Pillow; the venv at `~/workspace/karma-face-proto/.venv/bin/python`
has them). Verify with `python3 verify_v6.py head.glb` and
`python3 verify_v6.py head.gltf`. Regenerate the text forms after any
rebuild: `python3 convert_to_text.py` (verified: `.gltf` reloads with
both morphs + COLOR_0 intact, `head.glb.b64` round-trips byte-exact,
all PNG `.b64` round-trips OK, including the 17 new v6 renders).

- **No real-device or Three.js test yet.** The GLB was verified by loading it
  in trimesh/pygltflib and by the renders, not in a browser or on a phone.
- **Not checked against the live site or the interface contract** (bone names,
  motions) — this is a head-only geometry test; rig/contract work belongs to
  Insta 5 (room #660).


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
| `build_head_v5.py` | The v5 generator script (reproducible: run it to rebuild everything). Copied from `build_head_v4.py`; v4 kept intact. Lips closed + volume + Cupid's bow, eyes smaller/deeper, back of head reduced, nose bridge/tip definition with the measured tip depth kept by the TPS pin, ears to the tragus landmarks, jaw/chin-side tightened, lip-specific smile field. |
| `verify_v5.py` | Independent verifier for v5: v4 checks + lip gap, eye protrusion, nose tip by both methods (pinned vertex vs max-z), back-of-head depth, jaw/chin-side at tight tolerance. Run on `head.glb` and on `head.gltf`. |
| `build_head_v6.py` | The v6 generator script (reproducible: run it to rebuild everything). Copied from `build_head_v5.py`; v5 kept intact. Shader eye (painted, no separate eye meshes), lip line, Cupid's bow, nose definition, stronger chin, tapered brows. |
| `verify_v6.py` | Independent verifier for v6: v5 checks + NO separate eye meshes (11 meshes total), COLOR_0 on Head + Lips with painted-eye / lip-line vertex counts, Head material white, closed eye-surface z, lip silhouette + chin front in profile. Run on `head.glb` and on `head.gltf`. |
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
| `renders/v6-*.png` | v6 renders (see `.b64`): `v6-{neutral,smile}-{front,side,side-left,three-quarter}.png`, `v6-{neutral,smile}-{front,side-left}-faceframe.png` (clipped intermediates for the comparisons), `v6-wireframe-{front,three-quarter}.png`, `v6-comparison-{smile,neutral}-front.png`, `v6-comparison-side.png`. |

Why `.b64` / embedded `.gltf`: the GitHub connector used here pushes text
files only and rejects binary content, so binary outputs are stored as
base64 text. The `.gltf` is the directly usable model; the `.b64` files are
byte-exact recoveries of the `.glb` and the PNG renders.

## The model (v7 — current)

- **Head**: UV grid, 56 rings × 88 columns, 4,930 verts / 9,856 tris.
  Watertight, outward winding (signed volume positive). Landmark-fitted
  proportions (see v3 section above): face width/height 0.850, eyes
  ±0.0354 at y = 0.1128, mouth line y = 0.047, nose tip +3.9 mm in front
  of the forehead at the pinned landmark vertex (+4.6 mm by max-z),
  chin narrowing fast below the mouth per the measured oval profile,
  TPS-deformed to the eye contours / jaw oval / nose / side-profile
  depth with the back of the head reduced ~10% (depth 0.1967 m).
- **Eyes (v6 — painted, no meshes)**: the eye is PAINTED on the closed
  head surface with vertex colours (`COLOR_0` on Head): almond opening
  0.0314 × 0.0144 m, white sclera, dark-brown iris Ø 0.0176, pupil,
  white catchlight, dark upper lash line, subtle lower lid line; a
  raised upper-lid edge ridge (+0.0012) in the geometry. Closed
  surface at the eye centre z 0.0899 (7.6 mm behind the forehead) —
  no eyeball, no bulge. **Nose**: bridge/tip definition with the
  measured tip depth kept by the TPS pin, nostril depressions + dark
  nostril discs at ±0.0140, painted bridge highlight + alar-groove
  shadow. **Brows**: tapered graduated strips at y 0.131 (14.4 mm
  above the eye line, hand-set — NOT a landmark measurement).
  **Ears**: simple scaled shells at (±0.079, 0.100, −0.037), visible
  past the cheek line (outer edge 0.0881). **Teeth**: white
  upper-teeth band, visible only when smiling. **MouthInterior**:
  dark shape just behind the lips, visible only through the open
  smile. **Lips**: separate soft-pink ribbons meeting at the mouth
  line with a 1 mm groove, Cupid's bow on the upper lip, painted
  dark-rose lip line (`COLOR_0` on Lips). The v6 `Smile` morph on
  Lips is RETIRED in v7 (removed) — the Smile lives on Head alone.
  **Neck**: tapered stub (y 0.020→−0.050).
- **Morph target `Smile`** (on `Head` ONLY, v7 — see
  `build_smile_v7.py`): the v6 Head Smile field rebuilt with a
  front mask (back of head and UV seam get exactly zero), wider
  recess corner-exclusion ramp (0.700h–1.150h) so no mouth-corner
  face flips, corners up/out (wide, symmetric), cheeks lift, upper
  lip rises, lower lip drops, mouth groove opens. Max displacement
  13.76 mm. Symmetry verified on the stored GLB deltas (worst
  0.004 mm). The field is defined purely from the measured mouth
  (location-based selection, no vertex indices, no fixed bbox —
  it re-runs on any head GLB, including the v10m transfer target).
  The nose/mouth rebuild is STOPPED (Insta 5 owns it on her track);
  v7 changes no geometry, only the morph.
- **Total: 12,048 triangles** (Head 9,856 + brows/ears/nostrils/lips/
  teeth/mouth/neck 2,192) — far below the 60,000-triangle mobile
  budget. (v5 was 15,946; the 10 eye meshes — 3,898 tris — are gone.)
- **Scale**: crown at y=0.24 m, chin underside at y≈0.009 m (head height
  0.231 m). Prototype scale only; match to the body/contract scale later.
- **Materials**: solid base colours only (skin / brow / nostril / lips /
  teeth / mouth interior) + vertex colours (`COLOR_0`) on Head and
  Lips. No textures.
- **Normals + UV**: smooth NORMAL + TEXCOORD_0 on every mesh (see v4
  section above); COLOR_0 on Head (4,930 verts) and Lips (200 verts),
  Head material base colour white.

v5 numbers (superseded): 15,946 triangles, eyeballs r 0.0165 / front
0.0885 (4.4 mm proud of the socket), iris Ø 0.0176 as separate discs,
nose tip +3.9 mm pinned / +5.2 mm max-z, lip gap 1.0 mm, head depth
0.1971 m, volume 0.003879 m³.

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

## What was tested (verified, v5)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back on `Head` (`targets: [{'POSITION': 60}]`, extras
  `targetNames: ['Smile']`) and on `Lips` (`[{'POSITION': 61}]`);
  triangle count 15,946 (verified from the reloaded GLB **and** the
  reloaded `.gltf`, by `verify_v5.py`, not just the build log); head
  watertight; winding outward; head volume 0.003879 m³.
- **NORMAL + TEXCOORD_0 on all 21 meshes** (read-back, `verify_v5.py`):
  present on every mesh, counts match POSITION, all normals
  unit-length, all UVs in [0,1].
- Smile symmetry verified numerically on the stored GLB morph deltas
  (nearest-mirror check: Head worst asymmetry **0.006 mm** over 4,930
  vertices; Lips **0.000 mm** over 200 vertices). Neutral mesh mirror
  asymmetry 0.016 mm.
- Measured ratios from the reloaded GLB match the landmark targets:
  face width/height 0.850 (target 0.850), cheek half-width 0.0787
  (target 0.0787), jaw half-width 0.0747 at tol 0.001 (target 0.0747),
  chin-side 0.0702 (target 0.0698, +0.4 mm), eye centroids ±0.0354 at
  y = 0.1128 (exact), ears at the tragus (±0.079, 0.100, outer edge
  0.0881 > cheek 0.0787), iris Ø 0.0176, lip gap 1.0 mm (v4: 10.3 mm),
  eyeball protrusion 4.4 mm (v4: ~8.9 mm), nose tip +3.9 mm pinned /
  +5.2 mm max-z (target 3.9 mm — both numbers recorded), head depth
  0.1971 m (v4: 0.205).
- Teeth hidden in neutral, proud in smile — verified numerically
  (teeth front z 0.0797 m vs neutral floor 0.0827 m vs smile floor
  0.0747 m) and visually (neutral render shows no teeth/interior;
  smile render shows the teeth band between the pink lips).
- Renders inspected visually (front / side / left-profile /
  three-quarter, neutral + smile, wireframes, and the three
  camera-matched reference-vs-render comparisons): closed neutral
  mouth with a line, teeth in the smile, smaller/deeper eyes, tip as
  the front-most point in profile, smaller back of head, ears at the
  tragus. Two visual rejections fixed in-build: the first v5 smile
  (lower lip ribbon stretched over the teeth — lip-specific smile
  field) and the first v5 bridge (bridge in front of the tip — cut
  back so the tip leads).
- Generator is deterministic: re-running `build_head_v5.py`
  reproduces the GLB (same sha256
  `a60ceed2d66c53108c88740bb62fc639b1c16e3272bcd0286189b78b18abaf95`).
  `convert_to_text.py` verified: `.gltf` reloads with both morphs
  intact, `head.glb.b64` round-trips byte-exact, all PNG `.b64`
  round-trips OK (including the 16 new v5 renders + 3 faceframe
  intermediates).

## What was tested (verified, v6)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back on `Head` (`targets: [{'POSITION': 36}]`, extras
  `targetNames: ['Smile']`) and on `Lips` (`[{'POSITION': 37}]`);
  triangle count 12,048 (verified from the reloaded GLB **and** the
  reloaded `.gltf`, by `verify_v6.py`, not just the build log); head
  watertight; winding outward; head volume 0.003905 m³.
- **11 meshes, no separate eye meshes** (read-back, `verify_v6.py`):
  Eye/Iris/IrisShine/Lid* are absent; Head, BrowL/R, EarL/R,
  NostrilL/R, Lips, Teeth, MouthInterior, Neck only.
- **NORMAL + TEXCOORD_0 on all 11 meshes** (read-back,
  `verify_v6.py`): present on every mesh, counts match POSITION, all
  normals unit-length, all UVs in [0,1]. **COLOR_0 on Head + Lips**:
  present, count == POSITION, values in [0,1]; painted-eye vertex
  counts Head — sclera 12, iris 18, pupil 8, lash 8; lip-line verts
  Lips — 50; Head material baseColorFactor [1, 1, 1, 1] (white, so
  COLOR_0 shows true).
- Smile symmetry verified numerically on the stored GLB morph deltas
  (nearest-mirror check: Head worst asymmetry **0.005 mm** over 4,930
  vertices; Lips **0.000 mm** over 200 vertices). Neutral mesh mirror
  asymmetry 0.012 mm.
- Measured ratios from the reloaded GLB match the landmark targets:
  face width/height 0.850 (target 0.850), cheek half-width 0.0787
  (target 0.0787), jaw half-width 0.0747 at tol 0.001 (target 0.0747),
  chin-side 0.0702 (target 0.0698, +0.4 mm), ears visible (outer edge
  0.0881 > cheek 0.0787), lip gap 1.0 mm, nose tip +3.9 mm pinned /
  +4.6 mm max-z (v5: +5.2), head depth 0.1967 m, closed eye surface
  z 0.0899 at the eye centre (7.6 mm behind the forehead — no
  eyeball, no bulge), lip silhouette −7.5 mm vs the −11.7 mm target
  (residual +4.2 mm, v5: +4.4 — the two lip-bump cuts barely moved
  it; recorded in measurements.md), chin front −21.6 mm vs the
  −23.4 mm target (residual +1.8 mm, v5: +1.9).
- Teeth hidden in neutral, proud in smile — verified numerically
  (teeth front z 0.0798 m vs neutral floor 0.0828 m vs smile floor
  0.0765 m) and visually (neutral render shows no teeth/interior;
  smile render shows a clean white teeth strip between the pink lips).
- Renders inspected visually (front / side / left-profile /
  three-quarter, neutral + smile, wireframes, and the three
  camera-matched reference-vs-render comparisons): almond painted
  eyes with dark irises and catchlights (no more balls, no
  cross-eyed read), tapered brows, closed pink mouth with a lip line,
  less-grinny smile, nose tip leading in profile, softer chin
  underside. Two visual rejections fixed in-build: the first lip
  line (whole mouth read maroon) and the first catchlight/blush
  (one pupil half-white, pupils lightened 10%).
- Generator is deterministic: re-running `build_head_v6.py`
  reproduces the GLB (same sha256
  `3c52117d01277019e5bc4bae6877ac9e42daed4268fe7c3fe94a40c03d59f7cc`).
  `convert_to_text.py` verified: `.gltf` reloads with both morphs +
  COLOR_0 intact, `head.glb.b64` round-trips byte-exact, all PNG
  `.b64` round-trips OK (including the 17 new v6 renders).

## What was tested (verified, v7)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back on `Head` ONLY (`targets: [{'POSITION': 41}]`, extras
  `targetNames: ['Smile']`); Lips has no targets (the v6 Smile-on-Lips
  is retired); no morph target on any other mesh. Triangle count
  12,048, geometry unchanged from v6 (verified from the reloaded GLB
  **and** the reloaded `.gltf`, by `verify_smile_v7.py`, not just the
  build log); head watertight; head volume 0.003905 -> 0.003907 m³.
- **The v6 Head Smile was rebuilt, not just re-injected** (see
  measurements.md v7): the v6 field moved the back of the head up to
  14.02 mm and UV-seam verts up to 9.34 mm, and stretched front edges
  up to 91.8%. The v7 field is front-masked (seam and back get exactly
  zero), defined in units of the measured neutral mouth half-width h,
  and selected by location, never by index — it re-runs on any head
  GLB with one command (`python build_smile_v7.py --glb HEAD.glb
  --out OUT.glb`).
- **The first v7 field flipped a face and was fixed, not hidden:**
  the first field (recess corner-exclusion ramp 0.815h–1.037h) flipped
  real mouth-corner face 6842 (dot -0.009). Widening the ramp to
  0.700h–1.150h fixed it with the recess amplitude unchanged. Final
  field: 0 flipped real faces (min dot 0.678), max edge stretch 71.5%
  (312 edges > 50%), min e1/e0 0.584, 0 real faces collapse to
  degenerate (14 pre-existing slivers, unchanged), max |delta|
  13.76 mm.
- Smile symmetry verified numerically on the stored GLB morph deltas
  (nearest-mirror check: worst asymmetry **0.004 mm** over 4,930
  vertices). Stored delta == field recomputed from the reloaded
  neutral geometry (max diff 0.0000 mm) — the morph is a pure function
  of head-vertex positions, with no Lips dependence and no index
  dependence.
- Exact self-intersection test (grid-hash + Moeller-Trumbore):
  neutral 69 pairs, smiled 74, new 5, **0 outside the pre-existing
  zone** (all neutral pairs are centreline slivers, a v6 grid
  artifact). Duplicate-vertex check (#839): 7 coincident pairs, max
  delta spread 0.000000 mm, max growth 0.000 mm — all verts at one
  position get the same displacement, so the surface cannot tear at
  split-normal duplicates.
- Merge simulation (#825): merged copy (Head + Lips verts, Lips delta
  0, Smile = 1) — head part identical, 0 flipped head faces; lip
  clearance neutral 30/200 inside-ish -> smiled 0/200.
- **NORMAL on all 11 meshes; TEXCOORD_0 on all 11; COLOR_0 on Head +
  Lips; no images/textures; Head material white; total 12,048 tris.**
- Teeth hidden in neutral, proud in smile — verified numerically
  (teeth front z 0.0798 m vs neutral floor 0.0828 m vs smile floor
  0.0759 m) and visually (smile render shows a thin white teeth
  strip between the pink lips; the static Lips ribbons bound the
  opening, so the teeth show as a slit, not a full grin).
- **Transfer rehearsal on v10m** (`head_v10m.glb`, 750,880 bytes,
  commit e04de055 — reference only, never copied into this branch):
  script runs clean (paint detector: mouth y 0.0465, h 0.0256; island
  cut 0; max |delta| 13.09 mm; reload self-check PASS) and
  `verify_smile_v7.py` on its output passes ALL checks, including
  the duplicate-vertex check on the fragmented head (1,458 coincident
  pairs, 1,151 exact-position duplicate groups, max delta spread
  0.000000 mm, max growth 0.004 mm) and 0 flipped real faces
  (min dot 0.631). The actual transfer is pending Insta 5 sending
  the path + commit. Head-mesh numbers for the target: 16,944 tris /
  9,666 verts (file total 22,200 / 12,752).
- Renders inspected visually (front / side / left-profile /
  three-quarter, neutral + smile, wireframes, and the three
  camera-matched reference-vs-render comparisons): the smile reads
  as a smile from the front (corners up, mouth opens, teeth strip
  shows, cheeks lift) — a gentle smile, much subtler than the
  reference's broad grin. No tearing visible in the wireframe.
- **Framing (#837, #840, #841): the v7 Smile is a correct,
  re-runnable morph for the future head — a basis, not a page
  delivery.** The approved working version on the real page is B33b
  (mobile 1.4 MB, 9,172 tris, walks, blinks); the new face
  (v10m + hair v17m) does not fit onto it without re-skin on 55
  joints + rebuilding the blink morphs + size matching — real work,
  NOT now.
- Builder is deterministic in the same sense as v6: re-running
  `build_smile_v7.py` on the v6 head reproduces the GLB (sha256
  `e9aae4883df7e09293ca8f92dc1f717affd6a14ec9aac9fcf763b23619945ce7`).
  `convert_to_text.py` verified: `.gltf` reloads with the morph +
  COLOR_0 intact, `head.glb.b64` round-trips byte-exact, all PNG
  `.b64` round-trips OK (including the 18 new v7 renders).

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
## How to view

- `head.gltf`: drag into any glTF viewer (e.g. https://gltf-viewer.donmccurdy.com)
  or load with Three.js `GLTFLoader`. Set the `Smile` morph target weight
  0 → 1 to see the smile.
- `head.glb`: `base64 -d head.glb.b64 > head.glb`, then open as above.
- Renders: decode the `.b64` files the same way, or re-run the generator:
  `python3 build_head.py` (needs numpy, trimesh, pygltflib, matplotlib,
  Pillow; use the venv at `~/workspace/karma-face-proto/.venv/bin/python` —
  system python3 does NOT have trimesh).
