// Usage: node build-review.cjs path/to/game.html path/to/preview-game.html
// Produces a separate HTML file. The input and the saved game's schema are untouched.
const fs=require('node:fs');
const path=require('node:path');
const [input,output]=process.argv.slice(2);
if (!input||!output||path.resolve(input)===path.resolve(output)) throw Error('Supply separate input and output HTML paths.');
let html=fs.readFileSync(input,'utf8');
function replaceOnce(before,after) {
  if(html.split(before).length!==2)throw Error('Expected one rendering hook: '+before.slice(0,100));
  html=html.replace(before,()=>after);
}
const local=name=>path.join(__dirname,name);
const source=fs.readFileSync(local('terrain.js'),'utf8')
  .replace('__MEADOW_MATERIALS__',()=>fs.readFileSync(local('materials.png')).toString('base64'))
  .replace('__MEADOW_SCENERY__',()=>fs.readFileSync(local('scenery.png')).toString('base64'));
const start='const groundCache=new Map(),sceneryCache=new Map(),hitMasks=new WeakMap();';
replaceOnce(start,source+'\n'+start);
replaceOnce('g.drawImage(groundArt(x,y,season,kind),p.x-T,p.y);',
  'g.drawImage(meadowTerrain ? meadowTerrain.tile(x,y,season,kind) : groundArt(x,y,season,kind),p.x-T,p.y);');
const border="g.strokeStyle=kind==='stone'?'#768985':'#c6ae84';";
replaceOnce(border,'if (!meadowTerrain) {\n      '+border);
replaceOnce('}g.stroke();\n      if(wet&&rainPuddleAt', '}g.stroke();\n      }\n      if(wet&&rainPuddleAt');
const scenery='function drawSceneryAt(kind,x,y){';
replaceOnce(scenery,scenery+'\n  if(meadowTerrain){meadowTerrain.drawObstacle(ctx,kind,x,y);return;}');
fs.writeFileSync(output,html);
