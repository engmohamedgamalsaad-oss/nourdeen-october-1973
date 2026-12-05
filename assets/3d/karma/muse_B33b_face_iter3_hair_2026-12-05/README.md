# Karma B33b, round 3 + card hair (test build, 2026-12-05)

Test-only build for the site hookup. Not merged, not deployed.

Four builds, same body:

| file | bytes | md5 | triangles |
| --- | --- | --- | --- |
| `iter3_hair_cards.glb` | 1,783,184 | `c22be5baaa8c276788c853ffda2f7128` | 12,348 |
| `iter3_hair_cards_bodyfix.glb` (current, loader points here) | 1,781,780 | `d78161b780e15669b8f6f49856ac38b2` | 12,114 |
| `iter3_hair_round2.glb` | 1,847,480 | `82b803845a28c96c315529be7376d39b` | 13,344 |
| `iter3_hair_round3.glb` (current, loader points here) | 1,847,520 | `b637e1d1125dae5bd54a85799b679d47` | 13,344 |

round3 lowers the front parting to the brow line, darkens the cap so the forehead gap closes, and gives the side and
back strands four length levels. round2 raises the front parting above the eyebrows so the eyes are clear, replaces the 81 wide hair cards
with 192 narrower ones, and shortens the side strands (hair 7,200 = cap 1,056 + cards 6,144). The bodyfix build drops the old hair-strand triangles that were still indexed in the body (2,907 instead of 3,141
on the body's first primitive, 234 triangles fewer overall) and re-maps UVs on 49 body islands. The hair is unchanged
(cap 1,056 + cards 4,860). Breakdown below is the same for both:

| mesh | primitives | triangles | material |
| --- | --- | --- | --- |
| `model` (body) | 5 | 6,198 (bodyfix) / 6,432 | karma_tex, karma_face_b7proj, karma_lid_skin, karma_ear_skin, karma_ear_inner |
| `KarmaHairCap` | 1 | 1,056 | KarmaHairCapMat (vertex colour) |
| `KarmaHairCards` | 1 | 4,860 | KarmaHairCardMat (vertex colour + 512px strands texture, alpha cutout) |

Body: the five primitives keep the same POSITION data as `../muse_B33b_face_iter3_2026-12-05/iter3_tex.glb`,
but the body's triangle count drops from 9,172 to 6,432 because the old hair-strand triangles are no longer
indexed there; the hair is now the cap and card meshes above. Morph targets (`eyeBlink_L`, `eyeBlink_R`) and the
named clips `Walking` / `Idle` are unchanged. 60 nodes (3 more than iter3), one skin.

No photographs are stored in this folder.
