// Three.js morph-target adapter. Pass only names verified in the delivered GLB.
export function createKarmaExpressionControls(mesh, {
  blinkName = null, smileName = null, smoothing = 18,
} = {}) {
  if (!mesh?.morphTargetDictionary || !mesh?.morphTargetInfluences)
    throw new TypeError('Expected a mesh with morphTargetDictionary and morphTargetInfluences');
  const dict = mesh.morphTargetDictionary, values = mesh.morphTargetInfluences;
  const resolve = (name, label) => {
    if (name == null) return null;
    const i = dict[name];
    if (!Number.isInteger(i) || i < 0 || i >= values.length)
      throw new Error('Configured ' + label + ' morph not found: ' + name);
    return i;
  };
  const blink = resolve(blinkName, 'blink'), smile = resolve(smileName, 'smile');
  const target = { blink: 0, smile: 0 };
  const current = { blink: blink == null ? 0 : values[blink], smile: smile == null ? 0 : values[smile] };
  const clamp = n => Math.max(0, Math.min(1, Number.isFinite(n) ? n : 0));
  return {
    capabilities: Object.freeze({ blink: blink != null, smile: smile != null }),
    setBlink(v) { target.blink = clamp(v); },
    setSmile(v) { if (smile == null) throw new Error('Smile morph is not present in this model'); target.smile = clamp(v); },
    neutral() { target.blink = 0; target.smile = 0; },
    update(deltaSeconds) {
      const dt = Math.max(0, Math.min(0.1, Number(deltaSeconds) || 0));
      const a = 1 - Math.exp(-Math.max(0, smoothing) * dt);
      current.blink += (target.blink - current.blink) * a;
      current.smile += (target.smile - current.smile) * a;
      if (blink != null) values[blink] = current.blink;
      if (smile != null) values[smile] = current.smile;
    },
  };
}
