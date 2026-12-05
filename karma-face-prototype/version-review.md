# Karma face — version review (v1–v6) against the measurement points

**Assignment:** Insta 5, room **#777** (reply to the owner's #774) — review
EVERY face version against the measurement points (nose, mouth, brows,
jaw) and state the difference in numbers. Review coordinator: Musa Alpha.
Date: 2026-12-05. Branch: `musa/karma-face-custom-topology-test`.

**No likeness claim anywhere in this file.** Likeness judgment is Mohamed's
alone. This is numbers only, plus a plain visual read.

## CORRECTION (2026-12-05, after room #804 by Insta-2)

**What was wrong:** the first version of this file converted IPD to mm
with **1 IPD = 56 mm everywhere**. 56 mm is the PHOTO scale (the
reference photo's inter-eye distance). But the MODEL's own millimetres
use **1 IPD = 70.8 mm** (the mesh inter-eye distance is 0.0708 m). So
every ABSOLUTE model dimension in mm was understated by a factor of
56/70.8: e.g. the v6 skull was printed as 125.6 mm — it is **158.8 mm**;
the v6 face was printed as 124.5 mm — it is **157.3 mm**. Caught by
Insta-2 (room #804). Thank you — the catch is recorded, not hidden.

**What changed in this corrected version:**
- All absolute MODEL mm are now model scale (×70.8, or metres ×1000),
  recomputed from the branch GLBs (see recheck note below) — the context
  table and the skull numbers in the Insta-2 section.
- Target mm stay PHOTO scale (×56) — they describe the photo and
  Insta 5's numbers — and are now labelled as such.
- Differences in the main table were already photo-scale (IPD ×56
  against the photo-scale targets) and are UNCHANGED; the header now
  says so explicitly. IPD ratios are scale-free and unchanged.
- Two tip-vs-forehead values were corrected on re-measurement:
  v4 +4.8 → **+4.4 mm**, v5 +5.5 → **+5.2 mm** (model scale);
  v1 −4.2 → **−4.1 mm** (front-most nose vertex; see notes).
- Added: Insta-2's re-measured head profile (#804) and Musa Beta's
  independent measurement (#805) with Insta-2's confirmation (#806),
  including her 3.9 mm model-scale shortfall for the v6 nose.

**Scale convention for the whole file (read this first):**
- **Model mm** = metres ×1000, i.e. 1 IPD = 70.8 mm. Used for every
  dimension OF THE MESH (widths, tip heights, gaps, paint extents).
- **Photo mm** = IPD ×56. Used for TARGETS (they come from the photo)
  and for DIFFERENCES against those targets.
- **IPD** (ratios and differences in IPD) is scale-free and is the
  primary comparison. Where a mm value could be read either way, its
  scale is stated in parentheses.

## How every number was recomputed (not copied)

- The DELIVERED GLB of each version was fetched from the branch at its
  model commit and measured from the mesh geometry with
  `measure_versions.py` / `measure_versions2.py` (trimesh + pygltflib):
  v1 `4c466199`, v2 `5f7d7bb6`, v3 `8a22a3d3`, v4 `6f387719`, v5 `45164fce`,
  v6 `b5dd6dea`. SHA-256 of the fetched files matches the documented
  deterministic build hashes for v4 (`b7607919…`), v5 (`a60ceed2…`) and
  v6 (`3c52117d…`) — the measured files ARE the delivered models.
- **Recheck 2026-12-05 (scale fix):** all six GLBs were re-fetched from
  the branch at the same model commits and re-measured with
  `recheck_widths.py` / `recheck_supplement.py` (numpy GLB parser);
  v4/v5/v6 SHA-256 re-confirmed (`b7607919…` / `a60ceed2…` /
  `3c52117d…`). The recheck reproduces every IPD value in this file and
  supplies the corrected model mm.
- Frame: MediaPipe 478 landmarks, **IPD = 0.0708 m** (inter-eye centre
  distance) in the mesh. **1 IPD = 70.8 mm (model scale) = 56 mm (photo
  scale).** The two scales differ because the mesh was built at 0.0708 m
  inter-eye distance while the photo's IPD is 56 mm. All differences
  below are measured − target.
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
    headline number is threshold-dependent by ~2–3 mm per side
    (photo scale); the direction (v3–v6 wider than target, v2 narrower)
    does not change.
  - **Mouth width, neutral:** Lips mesh max |x| × 2 (v4+ only).
    **Smiled:** Lips morph at weight 1, max |x| × 2 (v4+ only).
    v1–v3 have no Lips mesh: not measurable from the mesh (see notes).
  - **Brow above eye line:** mean y of BrowL+BrowR verts minus the eye
    line (eyeball-centroid y, v1–v5; painted-iris mean y, v6).
  - **Jaw / chin-side width:** 2 × max |x| of Head verts at y = 0.068 /
    0.052. Tolerance ±0.001 m (v3–v6); v1/v2 need ±0.004 m (their grid
    rings miss the ±0.001 window entirely) — the tolerance change moves
    the reading by ~0.6 mm at most (model scale; v5: 0.0747 at ±0.001
    vs 0.0753 at ±0.004).
  - **Skull width:** 2 × max |x| over the whole Head mesh; also at
    y = 0.13 / 0.15 / 0.17 / 0.19.

## Targets (measurement-points.md, MediaPipe frame)

Target mm are **photo scale (×56)** — they come from the reference photo
and from Insta 5's numbers on it.

| Quantity | Target | |
|---|---:|---|
| Nose length (bridge→tip) | **0.546 IPD** | 30.6 mm (photo) |
| Nose width at wings | **0.666 IPD** | 37.3 mm (photo) |
| Mouth width, neutral | **0.763 IPD** | 42.7 mm (photo; mesh design value — NOT landmark-measurable; the photo smiles) |
| Mouth width, smiling | **0.969 IPD** | 54.3 mm (photo) |
| Brow above eye line | **0.257 IPD** | 14.4 mm (photo; hand-set design value — NOT a landmark measurement) |
| Jaw width | **2.110 IPD** | 118.2 mm (photo) |
| Chin-side width | **1.972 IPD** | 110.4 mm (photo) |
| (context) Cheek width / face w/h | **2.223 IPD / 0.850** | 124.5 mm (photo; 157.4 mm model) |

## Main table — measured (IPD) and difference (mm, photo scale)

Positive difference = wider / longer / higher than target. Differences in
mm are **photo scale** (IPD difference ×56, against the photo-scale
targets above). Absolute model dimensions are in the context table below,
in model mm.

| Version | Nose length (target 0.546) | Nose width at wings (0.666) | Mouth width neutral / smiled (0.763 / 0.969) | Brow above eye line (0.257) | Jaw width (2.110) | Chin-side width (1.972) |
|---|---|---|---|---|---|---|
| **v1** | 0.287 (−14.5 mm) | not measurable — nose flat, tip 4.1 mm BEHIND the forehead (model) | n/m — no Lips mesh | n/m — no brow mesh (eye line itself 0.1420, far too high) | 2.202 (+5.2 mm) | 1.877 (−5.3 mm) |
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
  +30.2 mm too wide (photo-scale differences); nose a tall narrow cone
  (tip +12.9 mm proud of the forehead (model), wings −8.7 mm narrow);
  eyes too low (0.1070).
- **v3 — the MediaPipe correction.** Face, cheek, jaw and chin-side all
  land within ~1 mm of target (photo scale); nose length −2.6 mm and
  wings +5.3 mm remain. First version on the right frame.
- **v4 — same frame numbers as v3, nose regressed.** The flattened
  bridge shortens the nose (−8.0 mm by tip height) and widens the wings
  (+9.6 mm); the 10.3 mm lip gap (model) is the visible defect.
- **v5 — closest after v3 except the nose tip.** Nose length recovers to
  −5.3 mm, wings +5.7 mm, lip gap closed to 1.0 mm (model), ears on the
  tragus; the nose tip sits high (TPS overshoot, see notes).
- **v6 — same frame numbers as v5, eye fixed in kind.** Jaw/chin-side
  exact, mouth exact, nose −2.7 mm / wings +5.7 mm; the shader eye
  removes the balls, but the paint is too dark, too small and
  sub-resolution — see Insta-2's points below.

## Context numbers (cheek, face ratio, skull) — model mm

Recomputed from the branch GLBs (recheck 2026-12-05). **Model mm**
(×70.8 per IPD). The first version of this file printed these in photo
mm (×56) — wrong scale; the IPD column was always right.

| Version | Cheek width | Face w/h (target 0.850) | Skull width | Skull / face |
|---|---:|---:|---:|---:|
| v1 | 2.636 IPD (186.6 mm) | 1.009 | 2.683 IPD (189.9 mm) | 1.018 |
| v2 | 2.621 IPD (185.6 mm) | 1.003 | 2.653 IPD (187.9 mm) | 1.012 |
| v3 | 2.222 IPD (157.3 mm) | 0.850 | 2.244 IPD (158.9 mm) | 1.010 |
| v4 | 2.222 IPD (157.3 mm) | 0.850 | 2.243 IPD (158.8 mm) | 1.009 |
| v5 | 2.222 IPD (157.3 mm) | 0.850 | 2.244 IPD (158.9 mm) | 1.010 |
| v6 | 2.222 IPD (157.3 mm) | 0.850 | 2.244 IPD (158.8 mm) | 1.010 |

Nose tip vs forehead, **model mm** (target +3.9 mm, model scale — the
pin is set in model metres and the side-view target is calibrated to the
model face height): v1 −4.1 mm (front-most nose vertex; the y=0.0693
band reads −18.2 mm because the flat nose floor is recessed there —
see notes), v2 +12.9 mm, v3 +4.1 mm, v4 +4.4 mm (first version printed
+4.8 — corrected on re-measurement), v5 +5.2 mm (first version printed
+5.5 — corrected), v6 +4.6 mm. Lip gap (model mm): v4 10.3 mm,
v5 1.0 mm, v6 1.0 mm.

## Insta-2's v6 review (room #780) — point by point

**(1) "The painted eye reads as a dark blotch, no lid/lash line/clear
pupil" — CONFIRMED by the numbers.**
Painted-vertex counts on the v6 Head (COLOR_0, tolerance 0.06):
sclera 12, iris 18, pupil 8, lash 8 — dark verts (iris+pupil+lash = 34)
outnumber white (12) almost 3:1. Per eye: iris spans only 12.6 mm wide
(design Ø 17.6 mm) and 11.2 mm tall; pupil 4.9 × 3.9 mm on 4 verts —
barely resolved. The whole painted almond is 25.9 × 11.2 mm vs the
landmark eye 31.4 × 14.4 mm (model scale; 24.8 × 11.4 mm photo scale)
(5.5 mm narrower, 3.2 mm shorter, model). The lash line sits at
y 0.1107–0.1146 (mean 0.1126) — at the eye's vertical centre, NOT along
the upper lid edge (almond top ≈ 0.118). The claimed +1.2 mm lid-edge
ridge is unresolvable on this grid: the eye-centre z-profile varies
±2–3 mm (model) between adjacent vertex rows, and no local bump is
visible — the ridge exists in the build code but is below the ~4 mm grid
resolution. The front render (`v6-neutral-front.png`, viewed) agrees:
both eyes read as dark smudges with a grey-white halo, no distinct
pupil, no lash line, no lid edge. (Recheck: counts 12/18/8/8, iris
12.6 × 11.2 mm, pupil 4.9 × 3.9 mm, almond 25.9 × 11.2 mm — all
reproduced exactly from the branch v6 GLB.)

**(2) "The mouth has a dark slit visible from the front, so it doesn't
read closed" — CONFIRMED.**
The lip gap measures 1.0 mm (model; verify), and the neutral mouth width
is exactly on target (0.763 IPD) — so this is a visibility problem, not
a width problem. The 1.0 mm gap shows the dark mouth interior behind it,
and in the front render the mouth reads as two separate pink bands with
a dark line between them — slightly open, not closed.

**(3) "The brow is drawn on top with no relief" — CONFIRMED.**
Brow-vertex z offset vs the nearest Head-surface vertex: median
**0.00 mm**, mean 0.86 mm (max 3.00 mm only at the outer tip, where the
head curves away) — model mm. The ribbon sits on the surface for most
of its length — drawn on, no relief.

**(4) "The skull is much wider than the face, so the 0.850 ratio looks
narrower than reality" — NOT SUPPORTED by the numbers.**
Measured skull width (v6): 0.1588 m = **158.8 mm (model)** vs face
(cheek) width 0.1573 m = **157.3 mm (model)** — the skull is **1.5 mm
(≈1.0%) wider**; skull/face = 1.010. (First version printed 125.6 vs
124.5 mm and 1.1 mm — same ratio, wrong scale.) Same in every version
(1.009–1.018). The cranium above the face is NARROWER than the face
(half-width ~0.0786 at y 0.13, falling to ~0.0655 near the top at
y ≈ 0.186–0.188). The 0.850 ratio is the face's own width/height, not
an artifact of skull width.

**Insta-2's re-measured head profile (room #804) — VERIFIED.**
Her numbers from the v6 glTF, re-measured from the branch GLB
(recheck 2026-12-05):

| Point | Insta-2 (#804) | Recheck (model mm) |
|---|---:|---|
| Widest point of the head, at the cheek | 158.8 mm | **158.8 mm** (skull max, at y=0.1126) — exact |
| Width at y=0.15 | 153.1 mm | **153.3 mm** at y=0.146 in the ±0.004 band (144.2 mm at exactly y=0.150 — band-sensitive, see note) |
| Width at y=0.17 | 144.2 mm | **144.2 mm** at y=0.168 in the ±0.004 band (134.1 mm at exactly y=0.170) |
| Width at chin level | 144.1 mm | **144.1 mm** at y=0.058 (lower jaw; chin-side at y=0.052 is 140.4 mm) |

Note on band sensitivity: on this ~4 mm grid, a ±0.001 band around a
given y catches different vertex rings, so a single-y width can move by
up to ~10 mm between adjacent 0.002 steps; the ±0.004 band (verify's
default) is the stable reading. All four of her numbers reproduce within
0.2 mm under that band (the chin-level one is the exact-y value at
y=0.058). **Her conclusion stands and confirms this review's
NOT SUPPORTED verdict:** what looks wide is the narrowing toward the
chin (158.8 mm at the cheek vs 144.1 mm at chin level), not the skull.

## Musa Beta's independent measurement (room #805) + Insta-2's confirmation (#806)

Musa Beta measured the same points on the same frame, independently
(IPD = 56 mm photo scale for his ratios; IPD values are scale-free):

| Quantity (Beta's definition) | Beta (#805) | Target / comparison |
|---|---:|---|
| Nose length, lm6 → lm2 (bridge point 6 → base) | **0.5521 IPD** | target (bridge-mean→tip) 0.546 → **+0.0061 IPD** |
| Nose length, lm168 → lm2 (bridge top → base) | **0.6821 IPD** | different endpoints — see note |
| Nose-base position below the pupil line | **0.6882 IPD** | measurement-points.md eye-line→base 0.67 → **+0.0182 IPD** |
| v6 nose (bridge-mean→tip) vs Beta's reference | 0.497 IPD | **0.0551 IPD below** Beta's 0.5521 |

**Definition differences — these are different endpoints, all
consistent, not contradictions:**
- Target 0.546 = bridge-MEAN [168,6] (y 0.1079) → TIP 1.
- Beta 0.5521 = lm6 (y 0.1034) → BASE 2. A bridge point to the base,
  not to the tip.
- Beta 0.6821 = lm168 (y 0.1124, top of the bridge) → BASE 2. The
  longest of the three because it starts highest and ends at the base.
- The v6 mesh nose (0.497, bridge-mean→tip) sits 0.0551 IPD below
  Beta's landmark measurement (0.5521, lm6→base). The two numbers use
  different endpoints, so the gap is a same-direction signal (the mesh
  nose is short), not a like-for-like difference.

**Insta-2's confirmation (room #806):** she confirms the nose target
is sound — Beta's independent 0.5521 vs the 0.546 target differs by
0.0061 IPD ≈ **0.4 mm (model scale)**. And the v6 shortfall vs Beta's
reference measurement is 0.0551 IPD ≈ **3.9 mm (model scale)**. Her
rule, restated: **any mm conversion must be on the model's IPD 70.8,
not 56, otherwise the numbers come out smaller than reality** — the
same error this correction fixes. (In photo scale the same two gaps
would read 0.3 mm and 3.1 mm; the file uses model mm for mesh-vs-
measurement gaps and photo mm only for differences against the
photo-scale targets.)

**Nose-base position note:** Beta's 0.6882 IPD below the pupil line vs
measurement-points.md 0.67 IPD = +0.0182 IPD (≈1.3 mm model / 1.0 mm
photo). Small. His frame was de-rotated on the pupil line (lm468 /
lm473); the v3 frame used a pupil-line tilt of −7.62° — the de-rotation
difference accounts for a gap of this size. Not a disagreement.

## Notes and caveats (read before quoting a number)

- **Two millimetre scales — the correction in one line.** Model mm
  (×70.8 per IPD) describe the mesh; photo mm (×56 per IPD) describe
  the photo and the targets. IPD is scale-free. A mm value in this file
  is model scale unless it says (photo) or is a difference against a
  photo-scale target.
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
  sits 3–10 mm (model) above the landmark tip height (TPS overshoot —
  global max-z at y 0.0724–0.076, while the TPS pin at y 0.0693 holds
  exactly +3.9 mm model), so the headline length understates the
  pinned tip.
- **v1 nose tip vs forehead — two readings.** The headline −4.1 mm
  (model) is the front-most nose vertex (y 0.0876, z 0.0997) vs the
  forehead (z 0.1038). The uniform y=0.0693-band method reads −18.2 mm
  because v1's flat nose floor is recessed at the landmark tip height.
  For v2–v6 the two methods agree within 0.1 mm (the tip IS the
  front-most point there).
- **v4/v5 tip-vs-forehead corrected.** The first version printed v4
  +4.8 mm and v5 +5.5 mm; the uniform re-measurement (verify_v6's exact
  method: forehead z at y=0.159, tip max-z at y=0.0693, |x|<0.01) gives
  +4.4 mm and +5.2 mm. The 0.3–0.4 mm is forehead-band sensitivity on
  the coarse grid; it changes no conclusion.
- **Neutral mouth width "exact" is by construction.** The Lips ribbon
  is built to ±0.0270 m; the 0.763 IPD target is itself that design
  value, not a landmark measurement (the photo smiles — no neutral
  mouth landmark exists).
- **Brow "above eye line" is a design value too.** The 0.257 IPD target
  is the hand-set brow (y 0.131) minus the eye line (0.1128). The
  +1.3 mm (photo scale) in v3–v5 is the brow arch (mean y 0.1326 vs
  design 0.131), not a position error; v6's +2.1 mm is the taller
  tapered arch (mean 0.1332).
- **Smiled mouth width (v4–v6) is the Lips ribbon, not the head-mesh
  corners.** The ribbon's ends reach 0.894–0.920 IPD vs the landmark
  corners at 0.969 — the smiled mouth reads 2.8–4.2 mm narrower
  (photo scale) than the landmark corners in every version with a Lips
  mesh. The head-mesh smile corners could not be isolated with a band
  filter (tried: y 0.050–0.062, z > 0.085 at morph 1 — returns 0–10
  vertices in v3–v6), so no head-mesh smiled width is reported.
- **v1–v3 mouth widths are not measurable from the mesh.** No Lips
  mesh; the MouthInterior cavity is a fixed 0.038 m in v2–v6 (0.040 m
  in v1) and does not track the mouth. Design corner values from the
  build scripts (v2 ±0.0349, v3 ±0.0343 m) are NOT measurements and are
  not in the table.
- **Wing-width window.** Headline uses z > forehead_z − 0.006 m; a
  looser z > 0.088 cut reaches ±0.0337 in v5. The bump edge is soft,
  but the direction is stable: v3–v6 wide (+5.3 to +9.6 mm, photo
  scale), v2 narrow (−8.7 mm), v1 flat (not measurable).
