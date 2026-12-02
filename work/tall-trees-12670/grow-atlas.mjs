// Rebuild the six four-view, indexed-color tree frames on their original ground contact.
import fs from 'node:fs';
import { deflateSync, inflateSync } from 'node:zlib';

const [source, destination] = process.argv.slice(2);
const html = fs.readFileSync(source, 'utf8');
const match = /^const woodlandTreeArt = (\{[^\n]+\});/m.exec(html);
if (!match) throw new Error('The original woodland tree atlas is missing.');
const atlas = JSON.parse(match[1]);
const profiles = {
  // Target height, crown spread, source and target shoulder of the crown.
  mossySapling:      [65, 1.93, 0.63, 0.61],
  twinBirches:       [86, 1.86, 0.65, 0.63],
  roundBerryTree:    [75, 1.71, 0.65, 0.63],
  woodlandBellTree:  [78, 1.55, 0.59, 0.61],
  windsweptPine:     [65, 1.61, 0.72, 0.69],
  fireflyHollowTree: [81, 1.69, 0.39, 0.40]
};
const frame = 96;
const offsetX = 16;
const offsetY = 40;
const rootDepth = 5;
const clamp = (n, min, max) => Math.min(max, Math.max(min, n));

// Smooth stair-steps with the adjacent palette index. This preserves solid leaf
// highlights, the transparent gaps between branches and fully opaque pixel edges.
function edgeGrid(pixels, side, palette) {
  const out = Buffer.alloc(side * side * 4);
  const wide = side * 2;
  function similar(a,b) {
    if (a === b) return true;
    if (!a || !b) return false;
    const p = a * 3, q = b * 3;
    return Math.abs(palette[p] - palette[q]) < 23 &&
      Math.abs(palette[p+1] - palette[q+1]) < 20 &&
      Math.abs(palette[p+2] - palette[q+2]) < 24;
  }
  const at = (x,y) => pixels[clamp(y,0,side-1)*side + clamp(x,0,side-1)];
  for (let y=0; y<side; y++) {
    for (let x=0; x<side; x++) {
      const v=at(x,y), n=at(x,y-1), e=at(x+1,y), s=at(x,y+1), w=at(x-1,y);
      const corner = !similar(n,s) && !similar(w,e);
      const i = (2*y)*wide + 2*x;
      out[i] = corner && similar(w,n) ? w : v;
      out[i+1] = corner && similar(n,e) ? e : v;
      out[i+wide] = corner && similar(w,s) ? w : v;
      out[i+wide+1] = corner && similar(s,e) ? e : v;
    }
  }
  return out;
}

function growFace(original, side, colors, profile) {
  let left=side, top=side, right=0, bottom=0;
  for (let y=0; y<side; y++) for (let x=0; x<side; x++) {
    if (!original[y*side+x]) continue;
    left=Math.min(left,x); right=Math.max(right,x+1);
    top=Math.min(top,y); bottom=Math.max(bottom,y+1);
  }
  const [height, spread, sourceShoulder, targetShoulder] = profile;
  const oldWidth=right-left, oldHeight=bottom-top;
  const fullWidth=Math.min(64, Math.round(oldWidth*spread));
  const expandedLeft=clamp(Math.round(32+(left-32)*fullWidth/oldWidth),0,64-fullWidth);
  const sourceCrown=Math.round(oldHeight*sourceShoulder);
  const targetCrown=Math.round(height*targetShoulder);
  const sourceTrunk=oldHeight-sourceCrown-rootDepth;
  const targetTrunk=height-targetCrown-rootDepth;
  const grid=edgeGrid(original,side,colors);
  const output=Buffer.alloc(frame*frame);
  for (let dy=0; dy<height-rootDepth; dy++) {
    const sy=dy<targetCrown
      ? top+(dy+0.5)*sourceCrown/targetCrown
      : top+sourceCrown+(dy-targetCrown+0.5)*sourceTrunk/targetTrunk;
    const u=clamp((bottom-rootDepth-sy)/6,0,1);
    const blend=u*u*(3-2*u);
    const width=Math.round(oldWidth+(fullWidth-oldWidth)*blend);
    const x0=Math.round(left+(expandedLeft-left)*blend);
    const row=(bottom+offsetY-height+dy)*frame + offsetX+x0;
    for (let dx=0; dx<width; dx++) {
      const sx=left+(dx+0.5)*oldWidth/width;
      output[row+dx]=grid[Math.floor(sy*2)*side*2+Math.floor(sx*2)];
    }
  }
  for (let y=bottom-rootDepth; y<bottom; y++) {
    original.copy(output,(y+offsetY)*frame+offsetX,y*side,(y+1)*side);
  }
  return output;
}

const result={};
for (const [type,profile] of Object.entries(profiles)) {
  const [side,hex,data]=atlas[type];
  if (side!==64) throw new Error('Expected the original 64-pixel tree art: '+type);
  const pixels=inflateSync(Buffer.from(data,'base64'));
  if (pixels.length!==4*side*side) throw new Error('Incomplete views: '+type);
  const colors=Buffer.from(hex,'hex');
  const faces=Array.from({length:4},(_,f)=>growFace(
    pixels.subarray(f*side*side,(f+1)*side*side),side,colors,profile));
  result[type]=[frame,hex,deflateSync(Buffer.concat(faces),{level:9}).toString('base64')];
}
fs.writeFileSync(destination,JSON.stringify(result));
