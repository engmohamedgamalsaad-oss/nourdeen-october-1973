import test from 'node:test';
import assert from 'node:assert/strict';

import { createKarmaExpressionControls } from '../karma/expressions/karma_expression_controls.mjs';

function createMesh() {
  return {
    morphTargetDictionary: {
      Blink: 0,
      Smile: 1,
      Other: 2,
    },
    morphTargetInfluences: [0, 0, 0.35],
    geometry: {
      attributes: {
        position: { count: 128 },
      },
      morphAttributes: {
        position: [
          { count: 128 },
          { count: 128 },
          { count: 128 },
        ],
      },
    },
  };
}

test('rejects invalid mesh input', () => {
  assert.throws(
    () => createKarmaExpressionControls(null),
    TypeError
  );

  assert.throws(
    () => createKarmaExpressionControls({}),
    TypeError
  );

  assert.throws(
    () => createKarmaExpressionControls({
      morphTargetDictionary: {},
      morphTargetInfluences: null,
    }),
    TypeError
  );
});

test('rejects invalid smoothing configuration', () => {
  const mesh = createMesh();

  for (const smoothing of [-1, NaN, Infinity, -Infinity]) {
    assert.throws(
      () => createKarmaExpressionControls(mesh, { smoothing }),
      RangeError
    );
  }
});

test('reports available capabilities', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
  });

  assert.deepEqual(
    controls.capabilities,
    { blink: true, smile: false }
  );

  assert.equal(Object.isFrozen(controls.capabilities), true);
});

test('rejects missing morph names', () => {
  const mesh = createMesh();

  assert.throws(
    () => createKarmaExpressionControls(mesh, {
      blinkName: 'Missing',
    }),
    /not found/
  );
});

test('rejects inherited morph dictionary properties', () => {
  const mesh = createMesh();

  mesh.morphTargetDictionary = Object.create({
    Blink: 0,
  });

  assert.throws(
    () => createKarmaExpressionControls(mesh, {
      blinkName: 'Blink',
    }),
    /not found/
  );
});

test('rejects invalid morph indices', () => {
  const mesh = createMesh();

  mesh.morphTargetDictionary.Blink = 99;

  assert.throws(
    () => createKarmaExpressionControls(mesh, {
      blinkName: 'Blink',
    }),
    /Invalid index/
  );
});

test('rejects duplicate blink and smile indices', () => {
  const mesh = createMesh();
  mesh.morphTargetDictionary.Smile = 0;

  assert.throws(
    () => createKarmaExpressionControls(mesh, {
      blinkName: 'Blink',
      smileName: 'Smile',
    }),
    /different morph targets/
  );
});

test('clamps blink and smile values', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smileName: 'Smile',
    smoothing: 100,
  });

  controls.setBlink(-1);
  controls.setSmile(2);
  controls.update(0.1);

  assert.equal(mesh.morphTargetInfluences[0], 0);
  assert.ok(mesh.morphTargetInfluences[1] > 0.99);
});

test('saturates infinities and ignores unusable command values', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 100,
  });

  controls.setBlink(1);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  // NaN and non-numbers must not command a change.
  controls.setBlink(NaN);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  controls.setBlink('0');
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  controls.setBlink(undefined);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  // +Infinity means fully on, -Infinity fully off.
  controls.setBlink(Infinity);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  controls.setBlink(-Infinity);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] < 0.01);
});

test('interpolates toward the target instead of jumping immediately', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 10,
  });

  controls.setBlink(1);
  controls.update(0.01);

  assert.ok(mesh.morphTargetInfluences[0] > 0);
  assert.ok(mesh.morphTargetInfluences[0] < 1);
});

test('handles zero delta without changing influences', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
  });

  controls.setBlink(1);
  controls.update(0);

  assert.equal(mesh.morphTargetInfluences[0], 0);
});

test('handles negative and non-finite delta safely', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
  });

  controls.setBlink(1);

  controls.update(-1);
  assert.equal(mesh.morphTargetInfluences[0], 0);

  controls.update(NaN);
  assert.equal(mesh.morphTargetInfluences[0], 0);

  // An infinite delta is one full capped step, not a freeze.
  controls.update(Infinity);
  assert.ok(mesh.morphTargetInfluences[0] > 0);
});

test('neutral returns configured expressions to zero', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smileName: 'Smile',
    smoothing: 100,
  });

  controls.setBlink(1);
  controls.setSmile(1);
  controls.update(0.1);

  controls.neutral();
  controls.update(0.1);

  assert.ok(mesh.morphTargetInfluences[0] < 0.01);
  assert.ok(mesh.morphTargetInfluences[1] < 0.01);
});

test('does not modify unrelated morph targets', () => {
  const mesh = createMesh();
  const originalOther = mesh.morphTargetInfluences[2];

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smileName: 'Smile',
  });

  controls.setBlink(1);
  controls.setSmile(0.5);
  controls.update(0.1);

  assert.equal(
    mesh.morphTargetInfluences[2],
    originalOther
  );
});

test('rejects attempts to control unavailable expressions', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh);

  assert.throws(
    () => controls.setBlink(1),
    /not present/
  );

  assert.throws(
    () => controls.setSmile(1),
    /not present/
  );
});

test('supports typed morph influence arrays', () => {
  const mesh = {
    morphTargetDictionary: {
      Blink: 0,
    },
    morphTargetInfluences: new Float32Array([0]),
  };

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 100,
  });

  controls.setBlink(1);
  controls.update(0.1);

  assert.ok(mesh.morphTargetInfluences[0] > 0.99);
});

test('normalizes invalid initial influence values', () => {
  const mesh = {
    morphTargetDictionary: {
      Blink: 0,
    },
    morphTargetInfluences: [NaN],
  };

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
  });

  controls.update(0.1);

  assert.equal(mesh.morphTargetInfluences[0], 0);
});

test('smoothing zero applies the target immediately', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 0,
  });

  // A zero-length frame still changes nothing.
  controls.setBlink(1);
  controls.update(0);
  assert.equal(mesh.morphTargetInfluences[0], 0);

  controls.update(0.016);
  assert.equal(mesh.morphTargetInfluences[0], 1);

  controls.setBlink(0);
  controls.update(0.016);
  assert.equal(mesh.morphTargetInfluences[0], 0);
});

test('accepts numeric strings as deltaSeconds', () => {
  const fromString = createMesh();
  const a = createKarmaExpressionControls(fromString, {
    blinkName: 'Blink',
    smoothing: 10,
  });
  a.setBlink(1);
  a.update('0.05');
  const value = fromString.morphTargetInfluences[0];
  assert.ok(value > 0 && value < 1);

  const fromNumber = createMesh();
  const b = createKarmaExpressionControls(fromNumber, {
    blinkName: 'Blink',
    smoothing: 10,
  });
  b.setBlink(1);
  b.update(0.05);

  assert.equal(value, fromNumber.morphTargetInfluences[0]);
});

test('caps deltaSeconds at 0.1 seconds', () => {
  const huge = createMesh();
  const a = createKarmaExpressionControls(huge, {
    blinkName: 'Blink',
    smoothing: 10,
  });
  a.setBlink(1);
  a.update(5);

  const capped = createMesh();
  const b = createKarmaExpressionControls(capped, {
    blinkName: 'Blink',
    smoothing: 10,
  });
  b.setBlink(1);
  b.update(0.1);

  assert.equal(huge.morphTargetInfluences[0], capped.morphTargetInfluences[0]);
});

test('keeps a non-zero initial influence until commanded', () => {
  const mesh = {
    morphTargetDictionary: {
      Blink: 0,
    },
    morphTargetInfluences: [0.6],
  };

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 100,
  });

  controls.update(0.1);
  assert.ok(Math.abs(mesh.morphTargetInfluences[0] - 0.6) < 1e-6);

  controls.setBlink(0);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] < 0.01);
});

test('updates blink and smile independently in one update', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smileName: 'Smile',
    smoothing: 100,
  });

  controls.setBlink(1);
  controls.setSmile(0);
  controls.update(0.1);

  assert.ok(mesh.morphTargetInfluences[0] > 0.99);
  assert.equal(mesh.morphTargetInfluences[1], 0);

  controls.setBlink(0);
  controls.setSmile(0.5);
  controls.update(0.1);

  assert.ok(mesh.morphTargetInfluences[0] < 0.01);
  assert.ok(mesh.morphTargetInfluences[1] > 0.49);
  assert.ok(mesh.morphTargetInfluences[1] < 0.51);
});

test('rejects morph indices outside an empty influence array', () => {
  const mesh = {
    morphTargetDictionary: {
      Blink: 0,
    },
    morphTargetInfluences: [],
  };

  assert.throws(
    () => createKarmaExpressionControls(mesh, { blinkName: 'Blink' }),
    /Invalid index/
  );
});

test('treats an infinite delta as one capped step', () => {
  const infinite = createMesh();
  const a = createKarmaExpressionControls(infinite, {
    blinkName: 'Blink',
    smoothing: 10,
  });
  a.setBlink(1);
  a.update(Infinity);

  const capped = createMesh();
  const b = createKarmaExpressionControls(capped, {
    blinkName: 'Blink',
    smoothing: 10,
  });
  b.setBlink(1);
  b.update(0.1);

  assert.equal(
    infinite.morphTargetInfluences[0],
    capped.morphTargetInfluences[0]
  );
});

test('reads the influence array from the mesh on every update', () => {
  const mesh = createMesh();
  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 100,
  });

  const stale = mesh.morphTargetInfluences;
  const fresh = [0, 0, 0.35];
  mesh.morphTargetInfluences = fresh;

  controls.setBlink(1);
  controls.update(0.1);

  assert.ok(fresh[0] > 0.99);
  assert.equal(stale[0], 0);
});

test('rejects morph attributes that do not match the influences', () => {
  const extraTarget = {
    morphTargetDictionary: { Blink: 0 },
    morphTargetInfluences: [0],
    geometry: {
      attributes: { position: { count: 100 } },
      morphAttributes: { position: [{ count: 100 }, { count: 100 }] },
    },
  };
  assert.throws(
    () => createKarmaExpressionControls(extraTarget, { blinkName: 'Blink' }),
    /targets/
  );

  const shortTarget = {
    morphTargetDictionary: { Blink: 0 },
    morphTargetInfluences: [0],
    geometry: {
      attributes: { position: { count: 100 } },
      morphAttributes: { position: [{ count: 7 }] },
    },
  };
  assert.throws(
    () => createKarmaExpressionControls(shortTarget, { blinkName: 'Blink' }),
    /expected 100/
  );

  const matching = {
    morphTargetDictionary: { Blink: 0 },
    morphTargetInfluences: [0],
    geometry: {
      attributes: { position: { count: 100 } },
      morphAttributes: { position: [{ count: 100 }] },
    },
  };
  const controls = createKarmaExpressionControls(matching, {
    blinkName: 'Blink',
  });
  assert.equal(controls.capabilities.blink, true);
});

test('clamps an out-of-range initial influence through update(0)', () => {
  const mesh = {
    morphTargetDictionary: { Blink: 0 },
    morphTargetInfluences: [5],
  };

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
  });

  controls.update(0);

  assert.equal(mesh.morphTargetInfluences[0], 1);
});

test('keeps a full target when NaN or Infinity arrives at 1', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 100,
  });

  controls.setBlink(1);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  controls.setBlink(NaN);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);

  controls.setBlink(Infinity);
  controls.update(0.1);
  assert.ok(mesh.morphTargetInfluences[0] > 0.99);
});

test('uses a default smoothing of 18', () => {
  const byDefault = createMesh();
  const a = createKarmaExpressionControls(byDefault, { blinkName: 'Blink' });
  a.setBlink(1);
  a.update(0.1);

  const explicit = createMesh();
  const b = createKarmaExpressionControls(explicit, {
    blinkName: 'Blink',
    smoothing: 18,
  });
  b.setBlink(1);
  b.update(0.1);

  assert.equal(
    byDefault.morphTargetInfluences[0],
    explicit.morphTargetInfluences[0]
  );
  assert.ok(byDefault.morphTargetInfluences[0] > 0.8);
  assert.ok(byDefault.morphTargetInfluences[0] < 0.85);
});
