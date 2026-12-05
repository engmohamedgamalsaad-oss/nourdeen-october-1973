import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

// Load the ES module without requiring a repository-wide package.json.
const source = await readFile(
  new URL('../karma/expressions/karma_expression_controls.mjs', import.meta.url),
  'utf8'
);

const moduleUrl =
  'data:text/javascript;base64,' +
  Buffer.from(source).toString('base64');

const { createKarmaExpressionControls } = await import(moduleUrl);

function createMesh() {
  return {
    morphTargetDictionary: {
      Blink: 0,
      Smile: 1,
      Other: 2,
    },
    morphTargetInfluences: [0, 0, 0.35],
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

test('handles NaN and infinite input values safely', () => {
  const mesh = createMesh();

  const controls = createKarmaExpressionControls(mesh, {
    blinkName: 'Blink',
    smoothing: 100,
  });

  controls.setBlink(NaN);
  controls.update(0.1);
  assert.equal(mesh.morphTargetInfluences[0], 0);

  controls.setBlink(Infinity);
  controls.update(0.1);
  assert.equal(mesh.morphTargetInfluences[0], 0);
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

  controls.update(Infinity);
  assert.equal(mesh.morphTargetInfluences[0], 0);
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
