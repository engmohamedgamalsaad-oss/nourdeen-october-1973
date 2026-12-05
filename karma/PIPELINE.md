# Karma 3D pipeline contract

Rules the next person must keep. Owner decisions are marked.

## Locked rule: animation clips carry no face morph channels

Every exported animation clip must ship without blink or smile morph
channels. The expression controller
(`karma/expressions/karma_expression_controls.mjs`) owns those two morph
indices and writes them **after** `mixer.update()` each frame. If a clip
also animates them, the mixer and the controller fight over the same
`morphTargetInfluences` entries and the last writer wins, so the face
flickers or freezes depending on call order.

## Consumer guard

`setBlink` and `setSmile` throw when the matching morph was not configured.
Check the capability once at setup and only call the setter inside that
branch; never call it per frame without the check.

```js
if (expressions.capabilities.blink) {
  expressions.setBlink(1);
}
```

One controller drives one Mesh (one glTF primitive). A mesh with several
primitives becomes several Mesh objects, each with its own dictionary and
influences, so create one controller per Mesh. Do not build for
multi-primitive until a real mesh needs it.

## Owner decisions

- Full body, not a bust. Legs and arms, generic well-proportioned stylized
  anatomy. The likeness budget goes to the face.
- Hair is skinned to the head bone, not a separate rigid object, so it
  deforms and turns with the skull.
- Origin at the feet, A-pose, stable object and material names, and the
  `.blend` saved next to the GLB.

## Mesh build order

1. Build the mesh in Blender: body plus head, one connected surface at the
   neck seam.
2. Add the shape keys (Smile now, Blink when the real morph name is known)
   on that same mesh.
3. Rig (Rigify or Mixamo auto-rig). Auto weights need a clean, watertight
   surface at the neck and shoulders; keep the mesh manifold there.
4. Skinning and the hair: skin the hair to the head bone.
5. Export the rigged GLB with the clips.

Never `join` meshes after rigging; it merges vertex groups. Join before.

## Export contract for the rigged GLB

- One skinned mesh plus one armature, Y-up after glTF conversion, meters,
  origin at the feet, facing -Z in three.js terms.
- Named animation clips, several per file.
- Morph targets kept on the skinned mesh (`export_morph=True`).
- No face morph channels in any clip (see the locked rule above).
- The Blender glTF exporter flag names differ between 3.x and 4.x, so check
  them against the Blender version in use before trusting a command line.

## The reference image

The owner's reference image, and any crop, composite or `*vs_reference*`
render made from it, must never enter this repository, a commit, a PR or a
public page. `.gitignore` already blocks the render names; that guard does
not replace checking.

## Site side

There is no live 3D on the site today; Karma appears as a 2D avatar under
`assets/students/`. The real-time scene (three.js, GLTFLoader,
AnimationMixer, clip switching) is a new build, not yet started.
