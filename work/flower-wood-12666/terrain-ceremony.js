// Terrain uses a separate inventory from buildings, but shares the tree's card queue.
const terrainUnlocks91 = new Map();
function registerTerrain91(mode, name, unlock, desc, length=1) {
  terrainUnlocks91.set('terrain:'+mode,{mode,name,unlock,desc,w:length,h:1});
}
registerTerrain91('road','普通の道',1,'街のみんなが歩く道。「施設」の「地形」からドラッグして敷けるよ。');
registerTerrain91('pond','池',1,'水面をつなげて池を作れるよ。「施設」の「地形」から選んでね。');
for (const [mode,spec] of Object.entries(pavingCatalog)) {
  const wood=spec.layer>=7;
  const description=wood?'細い板の木目がつながる木床。ほかの色の木床と組み合わせて敷けるよ。':'並べて敷くと、街に石やレンガの道を作れるよ。';
  registerTerrain91(mode,spec.name,spec.unlock,description+'　施設 → 地形・1マス '+spec.price+'G');
}
for (const [mode,spec] of Object.entries(bridgeSpecs)) {
  registerTerrain91(mode,spec.name,spec.unlock||1,'池に架けて、両岸の道をつなぐ橋。「施設」の「地形」から選んでね。',spec.length);
}
const existingTerrain91=new Set(['road','pond','stone','brick','white','archBridge','plankBridge']);
const newTerrainKeys91=[...terrainUnlocks91].filter(([,spec])=>!existingTerrain91.has(spec.mode)).map(([key])=>key);
function ceremonySpec91(type) {
  return terrainUnlocks91.get(type)||B[type];
}
const terrainCardImages91=new Map();
function ceremonyTerrainArt91(spec) {
  if (terrainCardImages91.has(spec.mode)) return terrainCardImages91.get(spec.mode);
  let art;
  if (pavingCatalog[spec.mode]?.layer>=7) {
    // Display four adjoining planks at map resolution so the color and staggered joints are visible.
    art=pixelSprite(128,64,g=>{
      for(let y=0;y<2;y++)for(let x=0;x<2;x++) {
        const tile=meadowTerrain?meadowTerrain.tile(8+x,7+y,'春',spec.mode,[],255):groundArt(8+x,7+y,'春',spec.mode);
        g.drawImage(tile,(1+x-y)*32,(x+y)*16);
      }
    });
  } else art=terrainPreview91(spec.mode).canvas;
  terrainCardImages91.set(spec.mode,art);
  return art;
}

