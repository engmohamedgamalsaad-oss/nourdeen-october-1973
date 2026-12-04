# Karma reference — measured landmarks and ratios (v2 acceptance basis)

Date: 2026-12-04. Source image: `~/workspace/user/files/grok_image_1793818452434_0_0_lbwr.jpg`
(1236 × 1272 px, full body on black background). Visual reference ONLY —
never used as a texture or projection.

Method: `muse.visual_grounding` (point format) on the reference image, four
calls (eyes / nose+mouth / outline+brows / jaw+eye-height). Coordinates below
are in the grounding tool's normalized 0–1000 space (x right, y down).
Ratios computed in Python from those points (scale-independent).

## Landmarks (x, y in 0–1000 space)

| Landmark | x | y |
|---|---:|---:|
| Eye outer corner — subject's left (image right) | 563 | 182 |
| Eye inner corner — subject's left | 525 | 186 |
| Eye centre (pupil) — subject's left | 544 | 184 |
| Eye outer corner — subject's right (image left) | 443 | 189 |
| Eye inner corner — subject's right | 481 | 190 |
| Eye centre (pupil) — subject's right | 463 | 189 |
| Eye upper edge (lid) | 463 | 186 |
| Eye lower edge (lid) | 463 | 201 |
| Nose tip | 509 | 228 |
| Nose base, left (nostril outer) | 493 | 240 |
| Nose base, right (nostril outer) | 524 | 240 |
| Mouth corner, left | 478 | 254 |
| Mouth corner, right | 549 | 249 |
| Mouth centre (lip line) | 514 | 257 |
| Chin bottom | 508 | 288 |
| Face edge at cheekbone, left | 414 | 213 |
| Face edge at cheekbone, right | 597 | 211 |
| Face edge at jaw (mouth height), left | 415 | 261 |
| Face edge at jaw (mouth height), right | 594 | 261 |
| Hairline, top centre | 511 | 99 |
| Brow inner end | 490 / 525 | 162 / 158 |
| Brow outer end | 438 / 577 | 167 / 162 |

Caveats:
- The grounding tool labelled the two brows by viewer side, not subject side
  (its "left brow" points sit on the image-left half); only the averaged
  positions are used, so this does not affect any ratio.
- Brow outer ends are the least certain points (hair/pigtail edge nearby);
  the mesh uses brow span inner ±0.017 → outer ±0.058 m and the inner ends
  (±0.017 m, matching the measured inner ends) are the trusted anchors.
- Eye upper edge (y=186) sits almost on the pupil line — the upper lid in
  the reference rides low over the iris, which the v2 lid geometry copies
  (lid rim just above the iris top).

## Measured ratios (scale-independent)

Face height (hairline → chin) = 189 units. Face width (cheekbone) = 183 units.

| Ratio | Measured | Mesh target (v2) |
|---|---:|---:|
| Face width / face height | 0.968 | 0.968 (cheek half-width 0.0896 m, face height 0.185 m) |
| Eye width / face width | 0.208 | 0.208 (eye width 0.0373 m) |
| Inter-eye gap (inner corners) / eye width | 1.159 | 1.16 (gap 0.0421 m) |
| Eye-centre spacing / face width | 0.443 | 0.444 (centres ±0.0397 m) |
| Nose width / face width | 0.169 | 0.170 (nostril outer ±0.0152 m) |
| Mouth width (smiling) / face width | 0.389 | 0.389 (smile corners ±0.0349 m) |
| Eye-line height, fraction of face height from hairline | 0.463 | 0.463 (eyes y = 0.107 m) |
| Jaw width (mouth level) / cheek width | 0.978 | 0.978 (jaw half-width 0.0876 m — barely narrower than cheeks) |
| Chin height (mouth → chin) / face height | 0.164 | 0.164 (0.0304 m) |
| Eye height / eye width | 0.394 | ~0.40 (lid opening ≈ 0.015–0.017 m tall) |
| Brow width (avg) | 52.2 units | 0.051 m span |
| Brow height, fraction of face height from hairline | 0.335 | 0.335 (brows y = 0.131 m) |
| Nose tip → chin | 60 units | 0.0587 m (nose tip y = 0.067 m) |

## Mesh vertical layout derived from the ratios

Head height 0.24 m, chin y ≈ 0.008, hairline y ≈ 0.193
(face height 0.185 m; 1 unit = 0.000979 m):

| Feature | Mesh y (m) |
|---|---:|
| Crown | 0.240 |
| Hairline | 0.193 |
| Brows | 0.131 |
| Eye centres | 0.107 |
| Nose tip | 0.067 |
| Nose base / nostrils | 0.055 / 0.052 |
| Mouth line (neutral) | 0.038 |
| Smile corners | 0.044 |
| Chin | 0.008–0.022 |

What the numbers say about v1's errors (for the record): v1 eyes were at
y = 0.142 (reference says 0.107 — far too high), v1 mouth at y = 0.070 with
chin 0.045–0.064 m below it (reference: mouth → chin is only 0.030 m), v1
eye centres at ±0.033 (reference: ±0.0397 — too close together), v1 jaw
taper 0.68 (reference jaw/cheek = 0.978 — the lower face is almost as wide
as the cheekbones). All four are corrected in v2.
