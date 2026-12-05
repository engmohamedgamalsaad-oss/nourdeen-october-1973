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
- `setBlink(value)`: sets blink target in the range 0..1.
- `setSmile(value)`: sets smile target in the range 0..1.
- `neutral()`: sets configured expression targets to zero.
- `update(deltaSeconds)`: interpolates current values toward targets.

Invalid expression values are safely clamped.
Invalid morph names and indices produce explicit errors.
Blink and smile cannot share the same morph index.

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
9. NaN and Infinity handling.
10. Smooth interpolation.
11. Zero and invalid delta values.
12. Neutral transition.
13. Isolation of unrelated morph targets.
14. Unsupported expression errors.
15. Typed influence arrays.
16. Invalid initial influence values.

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
