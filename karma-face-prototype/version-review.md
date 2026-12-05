# Karma face — version review (v1–v6) against the measurement points

**Assignment:** Insta 5, room **#777** (reply to the owner's #774) — review
EVERY face version against the measurement points (nose, mouth, brows,
jaw) and state the difference in numbers. Review coordinator: Musa Alpha.
Date: 2026-12-05. Branch: `musa/karma-face-custom-topology-test`.

**No likeness claim anywhere in this file.** Likeness judgment is Mohamed's
alone. This is numbers only, plus a plain visual read.

## How every number was recomputed (not copied)

- The DELIVERED GLB of each version was fetched from the branch at its
  model commit and measured from the mesh geometry with
  `measure_versions.py` / `measure_versions2.py` (trimesh + pygltflib):
  v1 `4c466199`, v2 `5f7d7bb6`, v3 `8a22a3d3`, v4 `6f387719`, v5 `45164fce`,
  v6 `b5dd6dea`. SHA-256 of the fetched files matches the documented
  deterministic build hashes for v4 (`b7607919…`), v5 (`a60ceed2…`) and
  v6 (`3c52117d…`) — the measured files ARE the delivered models.
- Frame: MediaPipe 478 landmarks, **IPD = 0.0708 m** (inter-eye centre
  distance); 1 IPD = 56 mm. All differences below are measured − target.
- Method per quantity:
  - **Nose length:** 0.1079 m (landmark bridge height, fixed by the frame)
    minus the measured tip height = y of the front-most vertex
    (|x| < 0.01, 0.05 < y < 0.09). The ridge-peak variant (bridge = max-z
    vertex in |x| < 0.005, 0.10 < y < 0.12, minus tip y) is given in the
    notes — it also captures ridge flatness, and disagrees where the
    bridge was flattened (v4/v5) or raised (v2).
  - **Nose width at wings:** 2 × max |x| over Head verts with
    0.070 < y < 0.080 and z > forehead_z − 0.006 m. The wing bump's edge
    is soft: a looser z cut (z > 0.088) reaches ±0.0337 in v5, so the
    headline number is threshold-dependent by ~2–3 mm per side; the
    direction (v3–v6 wider than target, v2 narrower) does not change.
  - **Mouth width, neutral:** Lips mesh max |x| × 2 (v4+ only).
    **Smiled:** Lips morph at weight 1, max |x| × 2 (v4+ only).
    v1–v3 have no Lips mesh: not measurable from the mesh (see notes).
  - **Brow above eye line:** mean y of BrowL+BrowR verts minus the eye
    line (eyeball-centroid y, v1–v5; painted-iris mean y, v6).
  - **Jaw / chin-side width:** 2 × max |x| of Head verts at y = 0.068 /
    0.052. Tolerance ±0.001 m (v3–v6); v1/v2 need ±0.004 m (their grid
    rings miss the ±0.001 window entirely) — the tolerance change moves
    the reading by ~0.6 mm at most (v5: 0.0747 at ±0.001 vs 0.0753 at
    ±0.004).
  - **Skull width:** 2 × max |x| over the whole Head mesh; also at
    y = 0.13 / 0.15 / 0.17 / 0.19.

## Targets (measurement-points.md, MediaPipe frame)

| Quantity | Target | |
|---|---:|---|
| Nose length (bridge→tip) | **0.546 IPD** | 30.6 mm |
| Nose width at wings | **0.666 IPD** | 37.3 mm |
| Mouth width, neutral | **0.763 IPD** | 42.7 mm (mesh design value — NOT landmark-measurable; the photo smiles) |
| Mouth width, smiling | **0.969 IPD** | 54.3 mm |
| Brow above eye line | **0.257 IPD** | 14.4 mm (hand-set design value — NOT a landmark measurement) |
| Jaw width | **2.110 IPD** | 118.2 mm |
| Chin-side width | **1.972 IPD** | 110.4 mm |
| (context) Cheek width / face w/h | **2.223 IPD / 0.850** | 124.5 mm |

## Main table — measured (IPD) and difference (mm)

Positive difference = wider / longer / higher than target.

| Version | Nose length (target 0.546) | Nose width at wings (0.666) | Mouth width neutral / smiled (0.763 / 0.969) | Brow above eye line (0.257) | Jaw width (2.110) | Chin-side width (1.972) |
|---|---|---|---|---|---|---|
| **v1** | 0.287 (−14.5 mm) | not measurable — nose flat, tip 4.2 mm BEHIND the forehead | n/m — no Lips mesh | n/m — no brow mesh (eye line itself 0.1420, far too high) | 2.202 (+5.2 mm) | 1.877 (−5.3 mm) |
| **v2** | 0.585 (+2.2 mm) | 0.510 (−8.7 mm) | n/m — no Lips mesh | 0.362 (+5.9 mm) | 2.426 (+17.6 mm) | 2.511 (+30.2 mm) |
| **v3** | 0.500 (−2.6 mm) | 0.761 (+5.3 mm) | n/m — no Lips mesh | 0.280 (+1.3 mm) | 2.112 (+0.1 mm) | 1.983 (+0.6 mm) |
| **v4** | 0.404 (−8.0 mm) | 0.837 (+9.6 mm) | 0.763 (exact) / 0.894 (−4.2 mm) | 0.280 (+1.3 mm) | 2.112 (+0.1 mm) | 1.983 (+0.6 mm) |
| **v5** | 0.451 (−5.3 mm) | 0.768 (+5.7 mm) | 0.763 (exact) / 0.920 (−2.8 mm) | 0.280 (+1.3 mm) | 2.112 (+0.1 mm) | 1.983 (+0.6 mm) |
| **v6** | 0.497 (−2.7 mm) | 0.767 (+5.7 mm) | 0.763 (exact) / 0.906 (−3.5 mm) | 0.295 (+2.1 mm) | 2.112 (+0.1 mm) | 1.983 (+0.6 mm) |

n/m = not measurable from the delivered mesh with the stated method (see notes).

## One-line read per version

- **v1 — wrong frame, wrong proportions.** Face far too wide (w/h 1.009
  vs 0.850), eyes far too high (y 0.1420 vs 0.1128), nose flat and behind
  the forehead, no brows at all. Only the cheek line is near.
- **v2 — same wrong frame, wider still.** Jaw +17.6 mm and chin-side
  +30.2 mm too wide; nose a tall narrow cone (tip +12.9 mm proud of the
  forehead, wings −8.7 mm narrow); eyes too low (0.1070).
- **v3 — the MediaPipe correction.** Face, cheek, jaw and chin-side all
  land within ~1 mm of target; nose length −2.6 mm and wings +5.3 mm
  remain. First version on the right frame.
- **v4 — same frame numbers as v3, nose regressed.** The flattened
  bridge shortens the nose (−8.0 mm by tip height) and widens the wings
  (+9.6 mm); the 10.3 mm lip gap is the visible defect.
- **v5 — closest after v3 except the nose tip.** Nose length recovers to
  −5.3 mm, wings +5.7 mm, lip gap closed to 1.0 mm, ears on the tragus;
  the nose tip sits high (TPS overshoot, see notes).
- **v6 — same frame numbers as v5, eye fixed in kind.** Jaw/chin-side
  exact, mouth exact, nose −2.7 mm / wings +5.7 mm; the shader eye
  removes the balls, but the paint is too dark, too small and
  sub-resolution — see Insta-2's points below.

## Context numbers (cheek, face ratio, skull)

| Version | Cheek width | Face w/h (target 0.850) | Skull width | Skull / face |
|---|---:|---:|---:|---:|
| v1 | 2.636 IPD (147.6 mm) | 1.009 | 2.683 IPD (150.2 mm) | 1.018 |
| v2 | 2.621 IPD (146.8 mm) | 1.003 | 2.653 IPD (148.6 mm) | 1.012 |
| v3 | 2.222 IPD (124.5 mm) | 0.850 | 2.244 IPD (125.7 mm) | 1.010 |
| v4 | 2.222 IPD (124.5 mm) | 0.850 | 2.243 IPD (125.6 mm) | 1.009 |
| v5 | 2.222 IPD (124.5 mm) | 0.850 | 2.244 IPD (125.7 mm) | 1.010 |
| v6 | 2.222 IPD (124.5 mm) | 0.850 | 2.244 IPD (125.6 mm) | 1.010 |

Nose tip vs forehead (target +3.9 mm): v1 −4.2 mm, v2 +12.9 mm,
v3 +4.1 mm, v4 +4.8 mm (max-z; +3.9 pinned), v5 +5.5 mm (max-z; +3.9
pinned), v6 +4.6 mm (max-z; +3.9 pinned). Lip gap: v4 10.3 mm,
v5 1.0 mm, v6 1.0 mm.

## Insta-2's v6 review (room #780) — point by point

**(1) "The painted eye reads as a dark blotch, no lid/lash line/clear
pupil" — CONFIRMED by the numbers.**
Painted-vertex counts on the v6 Head (COLOR_0, tolerance 0.06):
sclera 12, iris 18, pupil 8, lash 8 — dark verts (iris+pupil+lash = 34)
outnumber white (12) almost 3:1. Per eye: iris spans only 12.6 mm wide
(design Ø 17.6 mm) and 11.2 mm tall; pupil 4.9 × 3.9 mm on 4 verts —
barely resolved. The whole painted almond is 25.9 × 11.2 mm vs the
landmark eye 31.4 × 14.4 mm (5.5 mm narrower, 3.2 mm shorter). The lash
line sits at y 0.1107–0.1146 (mean 0.1126) — at the eye's vertical
centre, NOT along the upper lid edge (almond top ≈ 0.118). The claimed
+1.2 mm lid-edge ridge is unresolvable on this grid: the eye-centre
z-profile varies ±2–3 mm between adjacent vertex rows, and no local
bump is visible — the ridge exists in the build code but is below the
~4 mm grid resolution. The front render (`v6-neutral-front.png`,
viewed) agrees: both eyes read as dark smudges with a grey-white halo,
no distinct pupil, no lash line, no lid edge.

**(2) "The mouth has a dark slit visible from the front, so it doesn't
read closed" — CONFIRMED.**
The lip gap measures 1.0 mm (verify), and the neutral mouth width is
exactly on target (0.763 IPD) — so this is a visibility problem, not a
width problem. The 1.0 mm gap shows the dark mouth interior behind it,
and in the front render the mouth reads as two separate pink bands with
a dark line between them — slightly open, not closed.

**(3) "The brow is drawn on top with no relief" — CONFIRMED.**
Brow-vertex z offset vs the nearest Head-surface vertex: median
**0.00 mm**, mean 0.86 mm (max 3.00 mm only at the outer tip, where the
head curves away). The ribbon sits on the surface for most of its
length — drawn on, no relief.

**(4) "The skull is much wider than the face, so the 0.850 ratio looks
narrower than reality" — NOT SUPPORTED by the numbers.**
Measured skull width (v6): 0.1588 m = 125.6 mm vs face (cheek) width
0.1574 m = 124.5 mm — the skull is **1.1 mm (0.9%) wider**;
skull/face = 1.010. Same in every version (1.009–1.018). The cranium
above the face is NARROWER than the face (half-width 0.0785 at y 0.13,
falling to 0.0655 at y 0.19). The 0.850 ratio is the face's own
width/height, not an artifact of skull width.

## Notes and caveats (read before quoting a number)

- **v1/v2 were built to a different frame.** Their design targets were
  the visual-grounding ratios (face w/h 0.968, eye centres ±0.0397,
  mouth y 0.038), which MediaPipe proved wrong by 10–17 landmark units.
  The large v1/v2 differences in this table are measured against the
  MediaPipe frame — they are the reason v3 exists, not "errors" against
  v1/v2's own design targets.
- **Nose length, two methods.** Headline = 0.1079 − measured tip height
  (direct analogue of the landmark definition). Ridge-peak variant:
  v1 0.342, v2 0.747, v3 0.501, v4 0.341, v5 0.387, v6 0.498 IPD. The two
  disagree where the bridge was flattened (v4/v5: ridge peak sits low)
  or raised (v2: tall proud nose). In v4/v5 the front-most nose vertex
  sits 3–10 mm above the landmark tip height (TPS overshoot — global
  max-z at y 0.0724–0.076, while the TPS pin at y 0.0693 holds exactly
  +3.9 mm), so the headline length understates the pinned tip.
- **Neutral mouth width "exact" is by construction.** The Lips ribbon
  is built to ±0.0270 m; the 0.763 IPD target is itself that design
  value, not a landmark measurement (the photo smiles — no neutral
  mouth landmark exists).
- **Brow "above eye line" is a design value too.** The 0.257 IPD target
  is the hand-set brow (y 0.131) minus the eye line (0.1128). The
  +1.3 mm in v3–v5 is the brow arch (mean y 0.1326 vs design 0.131),
  not a position error; v6's +2.1 mm is the taller tapered arch
  (mean 0.1332).
- **Smiled mouth width (v4–v6) is the Lips ribbon, not the head-mesh
  corners.** The ribbon's ends reach 0.894–0.920 IPD vs the landmark
  corners at 0.969 — the smiled mouth reads 2.8–4.2 mm narrower than
  the landmark corners in every version with a Lips mesh. The head-mesh
  smile corners could not be isolated with a band filter (tried:
  y 0.050–0.062, z > 0.085 at morph 1 — returns 0–10 vertices in
  v3–v6), so no head-mesh smiled width is reported.
- **v1–v3 mouth widths are not measurable from the mesh.** No Lips
  mesh; the MouthInterior cavity is a fixed 0.038 m in v2–v6 (0.040 m
  in v1) and does not track the mouth. Design corner values from the
  build scripts (v2 ±0.0349, v3 ±0.0343 m) are NOT measurements and are
  not in the table.
- **Wing-width window.** Headline uses z > forehead_z − 0.006 m; a
  looser z > 0.088 cut reaches ±0.0337 in v5. The bump edge is soft,
  but the direction is stable: v3–v6 wide (+5.3 to +9.6 mm), v2 narrow
  (−8.7 mm), v1 flat (not measurable).
