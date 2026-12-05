# Karma Expression Controls

Three.js morph-target adapter for explicitly configured facial expressions.

## Scope

- Controls only configured blink and smile morph targets.
- Does not modify bones, skin weights, materials, or unrelated morph targets.
- Does not assume default morph names.
- Does not claim an expression capability unless its morph exists.

## Integration

1. Load the character GLB.
2. Find the SkinnedMesh that owns the facial morph targets.
3. Inspect its `morphTargetDictionary`.
4. Confirm the actual morph names before configuring the controller.
5. Create one controller for that mesh.
6. Call `update(deltaSeconds)` from the render loop.

Example:

```js
import {
  createKarmaExpressionControls,
} from './karma_expression_controls.mjs';

const mesh = loadedCharacterMesh;

console.log(mesh.morphTargetDictionary);

const expressions = createKarmaExpressionControls(mesh, {
  blinkName: 'ACTUAL_BLINK_MORPH_NAME',
  smoothing: 18,
});

if (expressions.capabilities.blink) {
  expressions.setBlink(1);
}

function animate(deltaSeconds) {
  expressions.update(deltaSeconds);
  renderer.render(scene, camera);
}
```

Replace `ACTUAL_BLINK_MORPH_NAME` only after verifying the actual GLB
dictionary. The example is not a claim that this name exists in B33b.

## API

### createKarmaExpressionControls(mesh, options)

Options:

- `blinkName`: exact blink morph dictionary key; optional.
- `smileName`: exact smile morph dictionary key; optional.
- `smoothing`: finite, non-negative interpolation coefficient.
  Defaults to `18`.

Returned interface:

- `capabilities.blink`: whether blink is configured.
- `capabilities.smile`: whether smile is configured.
- `setBlink(value)`: sets blink target in the range 0..1. Throws when
  `blinkName` was not configured.
- `setSmile(value)`: sets smile target in the range 0..1. Throws when
  `smileName` was not configured.
- `neutral()`: sets configured expression targets to zero.
- `update(deltaSeconds)`: interpolates current values toward targets.

Value rules:

- A finite number clamps to 0..1, so `-1` reads as 0 and `2` as 1.
- `+Infinity` saturates to 1 and `-Infinity` to 0, so an overflowing
  computation still means fully on or fully off.
- `NaN` and non-numbers (`undefined`, `null`, `'0.5'`, `true`) are
  ignored: the target keeps its previous value instead of snapping to 0.
- `smoothing: 0` means instant, and a zero-length frame still changes
  nothing.
- `deltaSeconds` accepts a number or a numeric string and is capped at
  0.1 seconds per call. A negative delta means no time passed, `NaN` and
  other non-numbers also mean no time passed, and an infinite delta counts
  as one full capped step of 0.1 seconds.
- The influence array is read from the mesh on every `update`, so replacing
  `mesh.morphTargetInfluences` does not leave the controller writing to a
  stale array.
- When `mesh.geometry` is present, the morph attributes must line up: one
  entry in `morphAttributes.position` per influence, and every target as
  long as the base `position` attribute. A mismatch throws.
- The controller starts from the mesh's current influence values, so a
  non-zero preset is not pulled to zero by the first `update`. Stored
  influences that are not finite read as 0.

One controller drives one mesh. A glTF mesh with more than one primitive is
split into several `Mesh` objects, each with its own morph dictionary and
influences array, so create one controller per `Mesh`.

Invalid morph names and indices produce explicit errors.
Blink and smile cannot share the same morph index.
Calling `setBlink` or `setSmile` without the matching morph throws rather
than silently storing a value the model cannot show.

## Tests

Run:

```bash
node --test tests/karma-expression-controls.test.mjs
```

The isolated tests cover:

1. Invalid mesh inputs.
2. Invalid smoothing configuration.
3. Capability flags.
4. Missing morph names.
5. Inherited dictionary properties.
6. Invalid morph indices.
7. Duplicate morph indices.
8. Input clamping.
9. Infinity saturation and ignored `NaN`/non-numbers.
10. Smooth interpolation.
11. Zero delta leaves influences alone.
12. Negative, `NaN` and infinite delta.
13. Neutral transition.
14. Isolation of unrelated morph targets.
15. Unsupported expression errors.
16. Typed influence arrays.
17. Invalid initial influence values.
18. `smoothing: 0` as instant.
19. Numeric strings as `deltaSeconds`.
20. The 0.1 second delta cap.
21. A non-zero initial influence kept until commanded.
22. Blink and smile updated independently in one frame.
23. An empty influence array rejected through the index check.
24. An infinite delta as one capped step.
25. The influence array re-read from the mesh every update.
26. Morph attributes that do not match the influences.
27. An out-of-range initial influence clamped through `update(0)`.
28. `NaN` and `Infinity` arriving at a full target of 1.
29. The default smoothing of 18.

## B33b acceptance criteria

The automated mock-mesh tests are not a substitute for testing the
actual delivered character.

Before marking B33b integration complete:

1. Identify the exact GLB asset and facial SkinnedMesh.
2. Record the actual morphTargetDictionary.
3. Confirm the blink morph visually.
4. Test blink activation and return to neutral.
5. Confirm unrelated facial morphs remain unchanged.
6. Confirm the animation loop updates the controller.
7. Record the actual asset name, mesh name, morph name and test result.
8. Capture neutral and blink screenshots.
9. Only enable smile if an independent smile morph exists and has
   passed its own visual test.

Do not report B33b visual acceptance until these checks have actually
been performed.
