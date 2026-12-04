# Review notes — previous Karma face attempts (read-only)

Date: 2026-12-04. Reviewer: Musa Alpha (preparation for the Custom Topology prototype).
Sources: repo search (GitHub connector, read-only), the team record
(`~/memory/groups/karma-3d-team.md`), the full prompt
(`karma-3d-full-prompt.txt`), and the room record (#660 distribution).

## What was checked in the repo

- Code search in `engmohamedgamalsaad-oss/nourdeen-october-1973` (main) for
  `MakeHuman`, `FaceKit`, `B33b`, `INTERFACE_CONTRACT`, `attempt`: **no matches**.
- `INTERFACE_CONTRACT.md` is not at the repo root on main and is not found by
  code search; the instinct branch root listing matches main.
- Conclusion: the previous face attempts (Q, ICT FaceKit, MakeHuman V, AD) and
  the B-series GLBs were **not committed to the repo** — they were delivered via
  Mohamed / Drive. So this review is based on the team's written record, not on
  re-opening the attempt files. Gemini + DeepSeek are doing the formal review in
  parallel (room #660); this note is Musa's preparation so the prototype does
  not repeat the known failures.

## What each attempt did, and why it failed

### A, B, C — reference-photo projection
- Used reference-photo projection for colours.
- Failure: projection is not the standard for solid/plain materials. The team
  moved away from any photo-as-texture/projection approach.

### D, E, Q, AD — no likeness
- None achieved the required likeness.
- Team decision: stop repeating small tweaks on Q. Q is closed as a line of work.

### ICT FaceKit
- Trial was visually negative.
- Path stopped. No further work on it.

### MakeHuman V (MPFB child base)
- MPFB 2.0.18 in Blender works as a child base with rig; landmark-based morph
  was weak; smile / blink / jaw / brow expression keys were built, smile
  visible but **unverified**.
- Failure, **especially the smile**: the smile did not read as a real smile.
- Root cause (from the record): an **adult face template** adjusted toward a
  child. Adult proportions (longer face, smaller eyes relative to face, defined
  jaw) survive the morph, and the expression keys move vertices that were never
  laid out for a child's smile. Landmark morphing from a photo is weak.

### B-series (Hyper3D, current best B33b = B29 + ears)
- Best version so far, verified numerically by Musa (9,172 tris, blink morphs
  only, 19 bones resolve, height 1.8378 m).
- Face limits that matter for this prototype:
  - **No mouth interior.** The mouth is smiling and closed, teeth painted on
    the texture (~88 faces, jaw fixed in both motions). A real mouth cavity is
    not possible on that mesh — removing the teeth left a jagged opening with
    hair showing through. A real mouth needs a rebuild of the lips.
  - **No smile morph.** Only eyeBlink morphs. The smile is painted, not a
    deformation.
  - Ear is faceted triangles with no ear shape; 55 bones, not the 19 in the
    contract; low-resolution face texture.

### Musa's own Nov 25 procedural trial
- 45 named meshes, 28,438 triangles, static, no skin/joints.
- Mohamed rejected its look as very ugly.
- Lesson: a procedural blockout without real facial landmarks/topology reads
  as wrong. The face must be rebuilt as a prototype before returning to the
  body.

## Design decisions for the Custom Topology prototype (from the failures)

1. **Child proportions built from scratch, not an adult template.**
   Large eyes set low, small nose, full round cheeks, small chin, short face,
   large cranium relative to the face. This is the direct answer to the
   MakeHuman failure.
2. **A real mouth, not paint.** Lips are geometry with a mouth groove and a
   simple interior cavity (dark), so the smile is a geometric deformation.
   This is the direct answer to the B-series painted-mouth limit.
3. **The smile is a true morph target (shape key).** Mouth corners move
   up/out, cheeks lift, lower lip drops slightly. This is the direct answer to
   the MakeHuman smile failure and the missing mouthSmile morphs.
4. **Edge loops around eyes and mouth.** The head is a UV grid whose latitude
   loops are concentrated around the eye and mouth bands, so expressions
   deform along designed loops instead of across random triangles.
5. **No face photos anywhere.** Solid colours only (skin / eye white / iris /
   mouth interior). No textures, no projection.
6. **Far below the 60,000-triangle budget.** Target ~8–15k triangles for the
   head.
7. **Head only, prototype only.** No body, no hair, no rig in this test. The
   rig/motions/site linking belong to Insta 5 (room #660). Likeness is judged
   by Mohamed alone; this note makes no likeness claim.
