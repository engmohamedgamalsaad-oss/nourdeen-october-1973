# Karma B33b, round 3 + card hair (test build, 2026-12-05)

Test-only build for the site hookup. Not merged, not deployed.

`iter3_hair_cards.glb` — 1,783,184 bytes, md5 `c22be5baaa8c276788c853ffda2f7128`, 12,348 triangles, 7 primitives:

| mesh | primitives | triangles | material |
| --- | --- | --- | --- |
| `model` (body) | 5 | 6,432 | karma_tex, karma_face_b7proj, karma_lid_skin, karma_ear_skin, karma_ear_inner |
| `KarmaHairCap` | 1 | 1,056 | KarmaHairCapMat (vertex colour) |
| `KarmaHairCards` | 1 | 4,860 | KarmaHairCardMat (vertex colour + 512px strands texture, alpha cutout) |

Body: the five primitives keep the same POSITION data as `../muse_B33b_face_iter3_2026-12-05/iter3_tex.glb`,
but the body's triangle count drops from 9,172 to 6,432 because the old hair-strand triangles are no longer
indexed there; the hair is now the cap and card meshes above. Morph targets (`eyeBlink_L`, `eyeBlink_R`) and the
named clips `Walking` / `Idle` are unchanged. 60 nodes (3 more than iter3), one skin.

No photographs are stored in this folder.
