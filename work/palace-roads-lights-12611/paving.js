// The entrance and the road share the palace painter's native 64 × 32 grid.
function palaceLocalAxes(x, y, face) {
  switch (face) {
    case 1: return [y, 6 - x];
    case 2: return [6 - x, 6 - y];
    case 3: return [6 - y, x];
    default: return [x, y];
  }
}

function palaceStoneNoise(x, y) {
  let h = (Math.imul(x + 143, 73856093) ^ Math.imul(y + 397, 19349663)) >>> 0;
  h = Math.imul(h ^ (h >>> 16), 0x45d9f3b);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

function palaceWhiteStone(x, y, u, v, shadow = 0) {
  const row = Math.floor(v * 3.1);
  const seam = u * 1.66 + (row % 2 === 0 ? .14 : .52);
  const column = Math.floor(seam);
  const along = (seam - column) / 1.66;
  const across = (v * 3.1 - row) / 3.1;
  let depth = (palaceStoneNoise(column, row) - .46) * 9
    + (palaceStoneNoise(Math.floor(x / 3), Math.floor(y / 2)) - .5) * 1.8
    + (palaceStoneNoise(x, y) - .5) * 1.4;
  if (across < .031 || along < .019) depth -= 16;
  else if (across < .062 || along < .040) depth += 6.2;
  const channel = (base, grain, shade) => {
    const c = base + depth * grain;
    return 3 * Math.round((c + (shade - c) * shadow) / 3);
  };
  return (255 << 24) | (channel(178, .82, 65) << 16) |
    (channel(209, .94, 67) << 8) | channel(225, 1, 77);
}

const palaceRoadCache = new Map();
function palaceRoadTile(x, y, palaces = []) {
  // Continue the pattern straight out of the closest gate, including on rotated lots.
  let originX = 0, originY = 0, face = 0, best = Infinity;
  for (const b of palaces) {
    const facing = validFacing(b.facing);
    const [u, v] = palaceLocalAxes(x + .5 - b.x, y + .5 - b.y, facing);
    const distance = (u - 3) ** 2 + (v - 6) ** 2;
    if (distance >= best) continue;
    best = distance; originX = b.x; originY = b.y; face = facing;
  }
  const localX = x - originX, localY = y - originY;
  const key = localX + '/' + localY + '/' + face;
  if (palaceRoadCache.has(key)) return palaceRoadCache.get(key);
  const canvas = document.createElement('canvas');
  canvas.width = 64; canvas.height = 32;
  const brush = canvas.getContext('2d'), data = brush.createImageData(64, 32);
  const pixels = new Uint32Array(data.data.buffer);
  for (let j = 0; j < 32; j++) {
    const edge = Math.abs(2 * j + 1 - 32);
    for (let i = edge; i < 64 - edge; i++) {
      const px = 192 + (localX - localY) * 32 - 32 + i;
      const py = 180 + (localX + localY) * 16 + j;
      const [u, v] = palaceLocalAxes((py + .5 - 180) / 32 + (px + .5 - 192) / 64,
        (py + .5 - 180) / 32 - (px + .5 - 192) / 64, face);
      pixels[j * 64 + i] = palaceWhiteStone(px, py, u, v);
    }
  }
  brush.putImageData(data, 0, 0);
  const tile = {key, canvas, pixels};
  if (palaceRoadCache.size >= 512) palaceRoadCache.delete(palaceRoadCache.keys().next().value);
  palaceRoadCache.set(key, tile);
  return tile;
}
