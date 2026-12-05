# Karma B33b face texture, round 3 (test builds, 2026-12-05)

Test-only builds for the site hookup. Nothing here is wired into `main`.

| File | Bytes | Triangles | Role |
| --- | --- | --- | --- |
| `iter3_tex.glb` | 1,596,732 | 9,172 | **iter3 is the measured build** (round-3 texture pass). The stage loader points here. |
| `iter3b_tex.glb` | 1,599,244 | 9,172 | iter3b is a **hair-colour variant**: same geometry and same rig, brown hair tone instead of the dark black of iter3. Alternative only, not measured, not wired. |

Both builds are geometry-identical to the round-2 build (`../muse_B33b_face_iter2_2026-12-05/iter2_tex.glb`):
per-primitive POSITION hashes match across all six primitives, and both keep the same 57 nodes, one skin,
two morph targets per primitive (`eyeBlink_L`, `eyeBlink_R`) and the named clips `Walking` / `Idle`.
Only texture images differ.

No photographs are stored in this folder.
