// Three.js morph-target adapter.
// Only modifies explicitly configured blink and smile morph targets.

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

  if (
    !Number.isInteger(values.length) ||
    values.length < 0
  ) {
    throw new TypeError('Invalid morphTargetInfluences length');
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

  const clamp = n =>
    Math.max(0, Math.min(1, Number.isFinite(n) ? n : 0));

  const target = { blink: 0, smile: 0 };
  const current = {
    blink: blink === null ? 0 : clamp(values[blink]),
    smile: smile === null ? 0 : clamp(values[smile]),
  };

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
      target.blink = clamp(value);
    },

    setSmile(value) {
      if (smile === null) {
        throw new Error('Smile morph is not present in this model');
      }
      target.smile = clamp(value);
    },

    neutral() {
      target.blink = 0;
      target.smile = 0;
    },

    update(deltaSeconds) {
      const dt = Number.isFinite(deltaSeconds)
        ? Math.max(0, Math.min(0.1, deltaSeconds))
        : 0;

      const alpha = 1 - Math.exp(-smoothing * dt);

      current.blink +=
        (target.blink - current.blink) * alpha;

      current.smile +=
        (target.smile - current.smile) * alpha;

      // Do not modify any morph other than the explicitly configured ones.
      if (blink !== null) {
        values[blink] = current.blink;
      }

      if (smile !== null) {
        values[smile] = current.smile;
      }
    },
  };
}
