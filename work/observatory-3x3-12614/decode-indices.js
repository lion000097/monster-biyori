// The original four frames share one 8-bit palette. Restore those exact indices
// once and keep the existing synchronous frame renderer and its palette.
await Promise.all(Object.values(mf).map(async bank => {
  const [size, , data] = bank;
  const image = new Image();
  image.src = 'data:image/webp;base64,' + data;
  await image.decode();
  const cols = image.naturalWidth / size;
  if (![1, 2, 4].includes(cols) || cols * image.naturalHeight !== size * 4) {
    throw Error('Unexpected palette sheet dimensions');
  }
  const canvas = document.createElement('canvas');
  canvas.width = image.naturalWidth;
  canvas.height = image.naturalHeight;
  const context = canvas.getContext('2d');
  context.drawImage(image, 0, 0);
  const rgba = context.getImageData(0, 0, canvas.width, canvas.height).data;
  const pixels = new Uint8Array(4 * size * size);
  let offset = 0;
  for (let frame = 0; frame < 4; frame++) {
    const top = Math.floor(frame / cols) * size, left = (frame % cols) * size;
    for (let y = 0; y < size; y++) {
      let p = 4 * ((top + y) * canvas.width + left);
      for (let x = 0; x < size; x++, p += 4) pixels[offset++] = rgba[p];
    }
  }
  bank[2] = pixels;
  canvas.width = canvas.height = 0;
}));
