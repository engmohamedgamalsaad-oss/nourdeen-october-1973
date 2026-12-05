// Three.js morph-target adapter.
// Only modifies explicitly configured blink and smile morph targets.
// One controller drives one mesh (one glTF primitive). A glTF mesh split into
// several primitives becomes several Mesh objects; create one controller per
// Mesh, since each has its own morphTargetDictionary and influences array.

const MAX_DELTA_SECONDS = 0.1;

export function createKarmaExpressionControls(mesh, {
  blinkName = null,
  smileName = null,
  smoothing = 18,
} = {}) {

  if (
    !mesh ||
    typeof mesh.morphTargetDictionary !== 'object' ||
    mesh.morphTargetDictionary === null ||
    !mesh.morphTargetInfluences ||
    typeof mesh.morphTargetInfluences.length !== 'number'
  ) {
    throw new TypeError(
      'Expected a mesh with morphTargetDictionary and morphTargetInfluences'
    );
  }

  if (!Number.isFinite(smoothing) || smoothing < 0) {
    throw new RangeError('smoothing must be a finite non-negative number');
  }

  const dict = mesh.morphTargetDictionary;
  const values = mesh.morphTargetInfluences;

  if (!Number.isInteger(values.length)) {
    throw new TypeError('Invalid morphTargetInfluences length');
  }

  // When the geometry is present, the morph attributes must line up with the
  // influence array: one target per influence, and every target as long as the
  // base position attribute.
  const geometry = mesh.geometry;
  if (geometry && geometry.morphAttributes &&
      Array.isArray(geometry.morphAttributes.position)) {
    const targets = geometry.morphAttributes.position;
    if (targets.length !== values.length) {
      throw new Error(
        'morphAttributes.position has ' + targets.length +
        ' targets but morphTargetInfluences has ' + values.length
      );
    }
    const base = geometry.attributes && geometry.attributes.position;
    if (base && typeof base.count === 'number') {
      for (let i = 0; i < targets.length; i += 1) {
        if (!targets[i] || targets[i].count !== base.count) {
          throw new Error(
            'morph target ' + i + ' has ' +
            (targets[i] ? targets[i].count : 'no') + ' vertices, expected ' +
            base.count
          );
        }
      }
    }
  }

  const resolve = (name, label) => {
    if (name == null) return null;

    if (typeof name !== 'string' || name.length === 0) {
      throw new TypeError(label + ' morph name must be a non-empty string');
    }

    if (!Object.prototype.hasOwnProperty.call(dict, name)) {
      throw new Error('Configured ' + label + ' morph not found: ' + name);
    }

    const i = dict[name];

    if (!Number.isInteger(i) || i < 0 || i >= values.length)
      throw new Error('Invalid index for ' + label + ' morph: ' + name);

    return i;
  };

  const blink = resolve(blinkName, 'blink');
  const smile = resolve(smileName, 'smile');

  if (blink !== null && blink === smile) {
    throw new Error('Blink and smile must use different morph targets');
  }

  // Read side: any unusable stored influence reads as 0.
  const readValue = n => (Number.isFinite(n) ? Math.min(1, Math.max(0, n)) : 0);

  // Command side: finite numbers clamp to 0..1, infinities saturate,
  // and anything else (NaN, non-numbers) leaves the target unchanged.
  const command = (value, previous) => {
    if (typeof value !== 'number' || Number.isNaN(value)) return previous;
    if (value === Infinity) return 1;
    if (value === -Infinity) return 0;
    return Math.min(1, Math.max(0, value));
  };

  // Start where the mesh already is, so the first update does not snap a
  // non-zero preset to zero.
  const current = {
    blink: blink === null ? 0 : readValue(values[blink]),
    smile: smile === null ? 0 : readValue(values[smile]),
  };
  const target = { blink: current.blink, smile: current.smile };

  const capabilities = Object.freeze({
    blink: blink !== null,
    smile: smile !== null,
  });

  return {
    capabilities,

    setBlink(value) {
      if (blink === null) {
        throw new Error('Blink morph is not present in this model');
      }
      target.blink = command(value, target.blink);
    },

    setSmile(value) {
      if (smile === null) {
        throw new Error('Smile morph is not present in this model');
      }
      target.smile = command(value, target.smile);
    },

    neutral() {
      target.blink = 0;
      target.smile = 0;
    },

    update(deltaSeconds) {
      // Read the influence array every frame: three.js may replace it.
      const influences = mesh.morphTargetInfluences;
      if (!influences) return;

      // Delta rule: numbers and numeric strings are used, NaN and other
      // non-numbers mean no time passed, and an infinite delta means one
      // full capped step.
      const seconds = Number(deltaSeconds);
      const dt = Number.isNaN(seconds)
        ? 0
        : (seconds === Infinity
          ? MAX_DELTA_SECONDS
          : (Number.isFinite(seconds)
            ? Math.min(MAX_DELTA_SECONDS, Math.max(0, seconds))
            : 0));

      // smoothing 0 means instant; a zero-length frame still changes nothing.
      const alpha = dt === 0
        ? 0
        : (smoothing === 0 ? 1 : 1 - Math.exp(-smoothing * dt));

      current.blink +=
        (target.blink - current.blink) * alpha;

      current.smile +=
        (target.smile - current.smile) * alpha;

      // Do not modify any morph other than the explicitly configured ones.
      if (blink !== null) {
        influences[blink] = current.blink;
      }

      if (smile !== null) {
        influences[smile] = current.smile;
      }
    },
  };
}
