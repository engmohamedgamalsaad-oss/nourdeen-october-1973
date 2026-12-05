// Three.js morph-target adapter.
// Only modifies explicitly configured blink and smile morph targets.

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
      const seconds = Number(deltaSeconds);
      const dt = Number.isFinite(seconds)
        ? Math.min(MAX_DELTA_SECONDS, Math.max(0, seconds))
        : 0;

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
        values[blink] = current.blink;
      }

      if (smile !== null) {
        values[smile] = current.smile;
      }
    },
  };
}
