// Each mask covers only the twelve town frames, in native atlas order.
// Correct the decoded indices once so both palettes retain the same silhouette.
const townCutoutMasks = __TOWN_CUTOUTS__;
function clearTownMatte(id, indices, bytesPerIndex, firstPixel) {
  const packed = townCutoutMasks[id];
  if (!packed) return;
  const bits = inflateCharacter12523(Uint8Array.from(atob(packed), c => c.charCodeAt(0)));
  for (let pixel = 0; pixel < bits.length * 8; pixel++) {
    if (!(bits[pixel >> 3] & (1 << (pixel & 7)))) continue;
    const at = (firstPixel + pixel) * bytesPerIndex;
    indices.fill(0, at, at + bytesPerIndex);
  }
}
