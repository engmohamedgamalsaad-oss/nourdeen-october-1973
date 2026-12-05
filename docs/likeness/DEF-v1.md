# DEF-v1 — Karma likeness measurement definitions

Status: adopted 2026-12-05. Official number stays on the 14 front metrics (iter2 = 89.65, iter3 = 89.94, same definitions, same camera, same measure.py). The expanded set below runs in parallel as DEF-v2 and stays unofficial until both iter2 and iter3 are measured on it with the same camera and measure.py.

Master rule: two numbers are comparable only under the same definitions version, camera, reference and equation.

## Conventions

- Origin: midpoint between the two pupils. Eye line is the horizontal axis.
- Unit: IPD, the pupil-to-pupil distance = 1.000.
- x positive to the image right, y positive downward, z positive forward (profile).
- `_L` / `_R` refer to the image side, each side recorded separately.
- Error = model − ref. For a point, the error is the distance between the two positions.
- Camera: ortho, half_height = 0.30 model units, 1000x1000 render, same head pose.
- Expression and key weights identical across rounds.

## The 14 official front metrics (baseline, unchanged)

| # | metric | definition | tolerance |
|---|--------|------------|-----------|
| 1 | hairline_above_eyes | −below(hairline) | 0.146 (est.) |
| 2 | eye_width | mean of straight |outer−inner| per eye ÷ IPD | 0.061 (est.) |
| 3 | eye_height | mean lid opening ÷ IPD | 0.050 (est.) |
| 4 | nose_width | along(alare_R) − along(alare_L) | 0.083 (est.) |
| 5 | nose_tip_below_eyes | below(nose_tip) | 0.080 (est.) |
| 6 | mouth_width | |mouth_R − mouth_L| ÷ IPD | 0.111 (est.) |
| 7 | mouth_below_eyes | below(midpoint of mouth corners) | 0.080 (est.) |
| 8 | lip_height | (lip_bottom − lip_top)·n ÷ IPD | 0.060 (est.) |
| 9 | chin_below_eyes | below(chin) | 0.118 (est.) |
| 10 | jaw_width_mouth_lvl | along(jaw_R) − along(jaw_L) | 0.200 (est.) |
| 11 | cheek_width | along(cheek_R) − along(cheek_L) | 0.207 (est.) |
| 12 | ear_top_below_eyes | below(ear_top) | 0.151 (est.) |
| 13 | ear_bottom_below_eyes | below(ear_bottom) | 0.147 (est.) |
| 14 | face_w_over_h | cheek_width ÷ (hairline_above_eyes + chin_below_eyes) | n/a |

Tolerances marked (est.) are inverted from the published integer scores (t = |err| ÷ (3 × (1 − score/100))) and are approximate. Weights: mouth_width, cheek_width, face_w_over_h = 1.5; hairline, ear_top, ear_bottom = 0.5; the rest = 1.0.

## Additional front points (DEF-v2, unofficial)

| name | edge / point | direction | tolerance | reason |
|------|--------------|-----------|-----------|--------|
| brow_inner | inner end of brow, mid thickness | x right, y down | 0.060 | feathered edge |
| brow_peak | top of upper edge | x right, y down | 0.060 | broad peak |
| brow_outer | outer end, mid thickness | x right, y down | 0.070 | faint, may be covered by hair |
| brow_thickness | lower edge − upper edge at pupil x | thicker is + | 0.035 | small measure, near noise (0.031) |
| brow_height | pupil to lower edge | higher is + | 0.050 | same scale as eye_height |
| lid_upper | lower edge of upper lid at pupil x | lower is + | 0.035 | small but visible |
| lid_lower | upper edge of lower lid at pupil x | lower is + | 0.035 | small but visible |
| canthus_inner | lid junction, nose side | x, y | 0.040 | sharp corner |
| canthus_outer | lid junction, outer side | x, y | 0.050 | lashes and shadow |
| mouth_corner | last meeting of the lips | x right, y down | 0.060 | shadow extends the corner |
| nostril_center | centre of the dark area | x right, y down | 0.050 | weak boundaries |
| nostril_width | farthest two edges horizontally | wider is + | 0.035 | small measure |

## Profile measures (90 degrees, DEF-v2, unofficial)

Origin z = 0 at the front edge of the near iris, z positive forward. 90 degrees, not 3/4: depth without overlap; 3/4 is for eye inspection only.

| # | name | definition | tolerance | reason |
|---|------|------------|-----------|--------|
| 1 | forehead_z | most forward point above brow | 0.120 | broad surface |
| 2 | nose_root_z | deepest point between forehead and nose | 0.080 | broad curve |
| 3 | nose_tip_z | most forward point of nose | 0.060 | clear, high impact |
| 4 | subnasale_z | nose meets upper lip | 0.060 | sharp angle |
| 5 | upper_lip_z | most forward point of upper lip | 0.050 | small but visible |
| 6 | lower_lip_z | most forward point of lower lip | 0.050 | small but visible |
| 7 | chin_z | most forward point of chin | 0.100 | broad curve |
| 8 | eye_depth | brow_front.z − eye_front.z | 0.040 | eye protrusion was a v3 defect |

## Annotation rules

1. Every point is annotated twice, independently, on both reference and model.
2. The second pass does not see the first. The annotator never sees scores or earlier-round numbers.
3. A difference above 2 px triggers a third annotation; the median is taken (proposed threshold).
4. Repeated disagreement on the same point means the definition is ambiguous and is fixed before any number is produced.
5. The reference is annotated once (doubled) per definitions version, then locked and reused for all rounds.
6. Carrying a point from one render to another is forbidden.

## Locked before any number is quoted

- definitions version and date
- tolerances, weights, point list, equation
- name and SHA-256 of every render and of its points file
- camera settings identical across rounds
- the difference between the two annotations, computed and recorded

## A definition fix must not look like an improvement

1. Any change to a definition, even one row, creates DEF-v2.
2. Every compared round is recomputed on v2.
3. Publish a three-number bridge: A = old render under v1 (the old number); B = same render under v2, so B − A is the definition effect; C = new render under v2, so C − B is the model effect plus annotation noise.
4. Never plot v1 and v2 on one line; the version label sits beside every score.
5. "Improvement" is claimed only when C − B exceeds the measured annotation jitter, naming the rows that moved.
6. A change made after seeing the result states its reason and is applied to all rounds even if it lowers the number.

## Worked example of the definition effect

The lip definition moved from the teeth line to the outer lip edge (matching the reference). On the same model that moved the score from 86.4 to 89.8 — a definition effect, not a model change. Under this policy it is reported as B − A, separate from C − B.

## قيود الأصل — Structural limits of the source model

These limits are in the model itself, not in the annotation. They matter because a number here measures painted texture, not shape, and no annotation or tolerance fixes that.

| measurement | what is actually behind it | consequence |
|-------------|----------------------------|-------------|
| eye_height, lid_upper, lid_lower, canthus_inner, canthus_outer | eyes are painted on the face texture; there is no eye or lid geometry | measures paint, not form; lid values can only change by repainting or by adding geometry |
| eye_depth | no eye geometry; the eye is a painted region on a surface | eye protrusion cannot be fixed by annotation |
| lip_height, mouth_corner, upper_lip_z, lower_lip_z | lips are painted on a continuous surface, no lip geometry | a definition change here moves the score (86.4 to 89.8 came from this row alone) |
| nostril_center, nostril_width | nostrils are a dark painted area, no geometry | boundaries are weak; values are near the noise floor |
| hairline_above_eyes | covered by bangs in the render | estimate, weight 0.5, low confidence |
| ear_top_below_eyes, ear_bottom_below_eyes | ear geometry (prims 4/5) sitting outside the face edge | ear_top is the worst row at 0.254 IPD, about 10x annotation noise |
| cheek_width | pixel rule fails, the scan passes through the ear | carried over by eye, not re-derived |
| face_w_over_h | derived from cheek_width, hairline and chin | adds no independent information, carries the highest weight |

Rule that follows: when a point sits on painted texture, a gap against the reference is evidence that geometry is missing, not evidence that the annotation was sloppy. The 34-point comparison is read with that split in mind: geometry-backed rows versus texture-only rows.
