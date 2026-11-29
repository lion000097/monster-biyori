// Lamp glass in the original four illustrations: down, left, up, right.
const streetLampGlass = {
  acornLamp: {size:64, boxes:[[16,29,13,8],[32,26,13,8],[31,26,12,7],[35,28,12,7]]},
  lamp211: {size:128, boxes:[[37,40,19,17],[42,32,12,15],[73,31,15,17],[71,41,18,17]]}
};
const streetLampFrames = new WeakMap();

function streetLampFrame(type, facing, original) {
  const spec = streetLampGlass[type];
  if (!spec) return null;
  let frame = streetLampFrames.get(original);
  if (frame) return frame;
  const [x, y, w, h] = spec.boxes[validFacing(facing)];
  const scale = original.width / spec.size;
  const left = Math.floor(x * scale), top = Math.floor(y * scale);
  const width = Math.ceil((x + w) * scale) - left, height = Math.ceil((y + h) * scale) - top;
  const art = pixelSprite(original.width, original.height, g => g.drawImage(original, 0, 0));
  const brush = art.getContext('2d'), patch = brush.getImageData(left, top, width, height);
  const day = patch.data, target = new Uint8ClampedArray(day.length);
  const star = type === 'lamp211';
  for (let i = 0; i < day.length; i += 4) {
    const [r, g, b, alpha] = day.subarray(i, i + 4);
    if (alpha < 240 || r < 144 || g < 80 || r < g + 2 || g < b + 18) continue;
    // The bevel and metalwork retain their dark outline around the glass.
    const bright = Math.min(1, Math.max(0, (g - 80) / 145));
    day[i] = 255;
    day[i + 1] = (star ? 203 : 178) + (star ? 51 : 72) * bright;
    day[i + 2] = (star ? 114 : 62) + (star ? 119 : 133) * bright;
    target.set(day.subarray(i, i + 4), i);
  }
  brush.putImageData(patch, left, top);
  frame = {art, glow:{x:left, y:top, w:width, h:height, day, target},
    cx:(x + w / 2) / spec.size, cy:(y + h / 2) / spec.size, star};
  streetLampFrames.set(original, frame);
  return frame;
}

// A small pixel-art falloff is coloured before the normal blue night wash.
const streetLampHalos = new Map();
function streetLampHalo(g, rect, frame) {
  let halo = streetLampHalos.get(frame.star);
  if (!halo) {
    halo = pixelSprite(48, 36, brush => {
      const patch = brush.createImageData(48, 36);
      for (let j = 0; j < 36; j++) for (let i = 0; i < 48; i++) {
        const radius = ((i + .5 - 24) / 24) ** 2 + ((j + .5 - 18) / 18) ** 2;
        if (radius >= 1) continue;
        const k = (j * 48 + i) * 4;
        patch.data[k] = 255; patch.data[k + 1] = frame.star ? 220 : 189;
        patch.data[k + 2] = frame.star ? 134 : 73;
        patch.data[k + 3] = 4 * Math.round(63 * (1 - radius) ** 2);
      }
      brush.putImageData(patch, 0, 0);
    });
    streetLampHalos.set(frame.star, halo);
  }
  const x = rect.x + frame.cx * rect.w, y = rect.y + frame.cy * rect.h;
  const level = .28 + .72 * nightOpacity125() / .39;
  const width = frame.star ? 49 : 43;
  const footY = rect.y + rect.h * (frame.star ? .86 : .81);
  g.save();
  g.globalAlpha *= level;
  const opacity = g.globalAlpha;
  g.globalAlpha = opacity * .65;
  g.drawImage(halo, x - width / 2, footY - 8, width, 17);
  g.globalAlpha = opacity * .90;
  g.drawImage(halo, x - width / 2, y - width * .42, width, width * .84);
  g.restore();
}
