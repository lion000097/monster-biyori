// The first cell is the catalogue portrait. The next twelve follow the native
// direction and frame order. Cell zero in the palette denotes transparency.
const reviewedShinyAtlas = __SHINY_BANK__;
const reviewedShinyCache = new Map();
function reviewedShinyFrame(id, tile) {
  const entry = reviewedShinyAtlas[id];
  let art = reviewedShinyCache.get(id);
  if (!art) {
    const unpack = value => inflateCharacter12523(Uint8Array.from(atob(value), ch => ch.charCodeAt(0)));
    art = {palette:unpack(entry[2]), indices:unpack(entry[3]), frames:[]};
    reviewedShinyCache.set(id, art);
  }
  if (art.frames[tile]) return art.frames[tile];
  const side = entry[0], indexSize = entry[1], area = side * side;
  const start = tile * area * indexSize;
  let bytes;
  const canvas = pixelSprite(side, side, g => {
    const image = g.createImageData(side, side);
    bytes = image.data;
    for (let i = 0; i < area; i++) {
      const offset = start + i * indexSize;
      let index = art.indices[offset];
      if (indexSize === 2) index += art.indices[offset + 1] * 256;
      if (!index) continue;
      const p = index * 3, q = i * 4;
      bytes[q] = art.palette[p];
      bytes[q + 1] = art.palette[p + 1];
      bytes[q + 2] = art.palette[p + 2];
      bytes[q + 3] = 255;
    }
    g.putImageData(image, 0, 0);
  });
  characterPixels12523.set(canvas, bytes);
  art.frames[tile] = canvas;
  return canvas;
}
