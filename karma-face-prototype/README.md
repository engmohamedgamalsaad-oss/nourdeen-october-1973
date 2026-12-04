# Karma 3D — Custom Topology face/head prototype (LIMITED test)

Date: 2026-12-04. Author: Musa Alpha. Assignment: room #660 (Insta 5,
commissioned by Mohamed on Telegram). Branch:
`musa/karma-face-custom-topology-test`. **Prototype only — not the final
character. No merge, no publish, no change to main.**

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
| `review-notes.md` | Review of the previous attempts (Q, ICT FaceKit, MakeHuman V, AD) and the design decisions taken from their failures. |
| `build_head.py` | The generator script (reproducible: run it to rebuild everything). |
| `head.gltf` | The model, self-contained (JSON + embedded base64 buffer). Opens in any glTF viewer and in Three.js. One mesh `Head` carries the morph target **`Smile`**. |
| `head.glb.b64` | The exact same model as a `.glb`, stored as base64 text (the GitHub connector pushes text only). Recover with: `base64 -d head.glb.b64 > head.glb` |
| `renders/*.png.b64` | Comparison renders as base64 text. Recover with: `base64 -d <file>.b64 > <file>.png` |
| `renders/neutral-{front,side,three-quarter}.png` | Neutral expression (see `.b64`). |
| `renders/smile-{front,side,three-quarter}.png` | Smile (morph target applied). |
| `renders/wireframe-{front,three-quarter}.png` | Wireframe, showing the loop layout. |

Why `.b64` / embedded `.gltf`: the GitHub connector used here pushes text
files only and rejects binary content, so binary outputs are stored as
base64 text. The `.gltf` is the directly usable model; the `.b64` files are
byte-exact recoveries of the `.glb` and the PNG renders.

## The model

- **Head**: UV grid, 56 rings × 88 columns, 4,930 verts / 9,856 tris.
  Watertight, outward winding (signed volume positive). Child proportions:
  large low-set eyes, small nose, full round cheeks, small chin, short face.
- **Eyes**: separate eyeballs (white) + iris discs (dark brown), set deep in
  the sockets. **Ears**: simple scaled shells. **MouthInterior**: dark shape
  just behind the lips, visible only through the mouth groove.
- **Morph target `Smile`** (on `Head`): mouth corners up/out, cheeks lift,
  lower lip drops slightly, mouth groove opens. Max displacement ≈ 10.5 mm.
- **Total: 14,016 triangles** (Head 9,856 + eyes/irises/ears/mouth 4,160) —
  far below the 60,000-triangle mobile budget.
- **Scale**: head height 0.24 m, chin at y=0. Prototype scale only; match to
  the body/contract scale later.
- **Materials**: solid base colours only (skin / eye white / iris /
  mouth interior). No textures.

## What was tested (verified)

- GLB loads in trimesh and pygltflib; morph target `Smile` present on
  read-back (`targets: [{'POSITION': 11}]`); triangle count 14,016;
  head watertight; winding outward.
- Renders inspected visually (front / side / three-quarter, neutral + smile):
  the smile visibly lifts the mouth corners; the eyes, nose, mouth and ears
  read as a stylized child head.
- Generator is deterministic: re-running `build_head.py` reproduces the GLB
  and the renders.

## What is NOT verified / known limits (honest)

- **No likeness claim.** This is a generic stylized child face. It does NOT
  look like Karma (the reference photos are with Mohamed only and were not
  used). Likeness is Mohamed's alone to judge.
- **Eyes are doll-like**: full eyeballs with no eyelid geometry, so they read
  as round "googly" eyes. Eyelids / lashes are not in this prototype.
- **Nose is simple**: a smooth bump with a tip; no nostril openings.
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
  `python3 build_head.py` (needs numpy, trimesh, pygltflib, matplotlib, scipy).
