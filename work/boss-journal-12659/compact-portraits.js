// The small launcher normally substitutes 32px fallback art for these encounters.
// Keep the photographed entry and its opponent on the adjacent battle frames in agreement.
const journalBossMasters = __BOSS_MASTERS__;
const journalMasterCanvases = new Map();
function journalFightSprite(battle, index) {
  const original = enemy17(index);
  const master = journalBossMasters[index];
  if (!master || original.width >= master[0] || !battle?.boss || journalLoop(battle)) return original;
  if (journalMasterCanvases.has(index)) return journalMasterCanvases.get(index);
  const [width, height, compressed] = master;
  const rgba = inflateCharacter12523(Uint8Array.from(atob(compressed), ch => ch.charCodeAt(0)));
  const image = journalCanvas(width, height);
  const g = image.getContext('2d');
  const data = g.createImageData(width, height);
  data.data.set(rgba);
  g.putImageData(data, 0, 0);
  journalMasterCanvases.set(index, image);
  return image;
}
