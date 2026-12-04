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
| `measurements.md` | Measured reference landmarks and ratios (visual grounding) + the mesh values they map to. The v2 acceptance basis. |
| `review-notes.md` | Review of the previous attempts (Q, ICT FaceKit, MakeHuman V, AD) and the design decisions taken from their failures. |
| `build_head.py` | The generator script (reproducible: run it to rebuild everything). |
| `head.gltf` | The model, self-contained (JSON + embedded base64 buffer). Opens in any glTF viewer and in Three.js. One mesh `Head` carries the morph target **`Smile`**. |
| `head.glb.b64` | The exact same model as a `.glb`, stored as base64 text (the GitHub connector pushes text only). Recover with: `base64 -d head.glb.b64 > head.glb` |
| `renders/*.png.b64` | Comparison renders as base64 text. Recover with: `base64 -d <file>.b64 > <file>.png` |
| `renders/neutral-{front,side,three-quarter}.png` | Neutral expression (see `.b64`). |
| `renders/smile-{front,side,three-quarter}.png` | Smile (morph target applied). |
| `renders/wireframe-{front,three-quarter}.png` | Wireframe, showing the loop layout. |
| `renders/comparison-{smile,neutral}-front.png` | Reference face crop (left) vs v2 render (right), same panel size, labelled. |

Why `.b64` / embedded `.gltf`: the GitHub connector used here pushes text
files only and rejects binary content, so binary outputs are stored as
base64 text. The `.gltf` is the directly usable model; the `.b64` files are
byte-exact recoveries of the `.glb` and the PNG renders.

## The model (v2 — current)

- **Head**: UV grid, 56 rings × 88 columns, 4,930 verts / 9,856 tris.
  Watertight, outward winding (signed volume positive). Child proportions
  from the measured reference ratios (see v2 section above): large low-set
  eyes, small nose, full round cheeks, wide jaw, small chin, short face.
- **Eyes**: separate eyeballs (white) + iris discs (dark brown), set deep in
  the sockets, with upper/lower eyelid shells and arched brow strips.
  **Nose**: small, with nostril depressions + dark nostril discs.
  **Ears**: simple scaled shells. **Teeth**: white upper-teeth band,
  visible only when smiling. **MouthInterior**: dark shape just behind the
  lips, visible only through the open smile.
- **Morph target `Smile`** (on `Head`): mouth corners up/out (wide,
  symmetric), cheeks lift, upper lip rises, lower lip drops, mouth groove
  opens. Max displacement ≈ 8.9 mm.
- **Total: 15,334 triangles** (Head 9,856 + eyes/irises/lids/brows/ears/
  nostrils/teeth/mouth 5,478) — far below the 60,000-triangle mobile budget.
- **Scale**: crown at y=0.24 m, chin underside at y≈0.013 m (head height
  0.227 m). Prototype scale only; match to the body/contract scale later.
- **Materials**: solid base colours only (skin / eye white / iris / brow /
  nostril / teeth / mouth interior). No textures.

v1 numbers (superseded): 14,016 triangles, no lids/brows/nostrils/teeth,
eyes at y=0.142, mouth at y=0.070, jaw taper 0.68, morph max ≈ 10.5 mm.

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
- **No hair, no neck/body, no rig, no skin weights, no blink.** Blink already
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
