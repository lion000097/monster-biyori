// Native map pixels. The two inputs are embedded by the HTML build.
const meadowTerrain = await (async function loadMeadowTerrain() {
  const load = async src => {
    const image = new Image();
    image.src = src;
    await image.decode();
    return image;
  };
  let materials, scenery;
  try {
    [materials, scenery] = await Promise.all([
      load('data:image/png;base64,__MEADOW_MATERIALS__'),
      load('data:image/png;base64,__MEADOW_SCENERY__')
    ]);
  } catch {
    return null;
  }

  const width = materials.width, height = materials.height / 5, area = width * height;
  const sheet = document.createElement('canvas');
  sheet.width = width; sheet.height = materials.height;
  const context = sheet.getContext('2d');
  context.drawImage(materials, 0, 0);
  const rgba = context.getImageData(0, 0, width, materials.height).data;
  const material = new Uint32Array(rgba.buffer);
  sheet.width = sheet.height = 1;

  const clamp01 = value => Math.min(1, Math.max(0, value));
  const wrap = (value, period) => (value % period + period) % period;
  const pack = (r, g, b) => (0xff000000 | (Math.round(b) << 16) | (Math.round(g) << 8) | Math.round(r)) >>> 0;
  function mix(a, b, t) {
    return pack((a & 255) + ((b & 255) - (a & 255)) * t,
      (a >> 8 & 255) + ((b >> 8 & 255) - (a >> 8 & 255)) * t,
      (a >> 16 & 255) + ((b >> 16 & 255) - (a >> 16 & 255)) * t);
  }
  function shift(color, value) {
    return pack((color & 255) + value, (color >> 8 & 255) + value,
      (color >> 16 & 255) + value);
  }
  const pixels = [];
  for (let j = 0; j < T; j++) {
    const edge = Math.abs(2 * j + 1 - T);
    for (let i = edge; i < T * 2 - edge; i++) {
      const world = unprojectGround(i + .5 - T, j + .5);
      pixels.push({i, j, at:j * 2 * T + i, u:world.x, v:world.y});
    }
  }

  const offsets = [[0,-1],[1,0],[0,1],[-1,0],[-1,-1],[1,-1],[1,1],[-1,1]];
  function neighbours(x, y, pond) {
    let mask = 0;
    for (let i = 0; i < offsets.length; i++) {
      const tx = x + offsets[i][0], ty = y + offsets[i][1];
      if (tx < MIN_X || ty < MIN_Y || tx >= W || ty >= H) continue;
      const path = isPath(tx, ty);
      if (pond ? !path && isPond(tx, ty) : path || hasLevelLot(getBuildingAt(tx, ty)?.type)) mask |= 1 << i;
    }
    return mask;
  }
  // A corner open on both sides is rounded within its cell. An absent
  // diagonal alone indents the inside of an L without cutting either arm.
  function clearance(u, v, mask, radius) {
    const sides = [v, 1-u, 1-v, u];
    let d = 1;
    for (let i = 0; i < 4; i++) {
      const next = (i+3) % 4, a = sides[next], b = sides[i];
      const openA = !(mask & (1 << next)), openB = !(mask & (1 << i));
      if (openB) d = Math.min(d, b);
      if (openA && openB && a < radius && b < radius) {
        d = Math.min(d, radius - Math.hypot(radius-a, radius-b));
      } else if (!(mask & (1 << (i+4)))) {
        d = Math.min(d, Math.hypot(a, b));
      }
    }
    return d;
  }
  const outlines = new Map();
  function outline(mask, pond) {
    const key = mask + (pond ? 256 : 0);
    if (outlines.has(key)) return outlines.get(key);
    const distance = new Float32Array(2*T*T), rear = new Float32Array(2*T*T);
    const radius = pond ? .36 : .29;
    for (const p of pixels) {
      const d = clearance(p.u, p.v, mask, radius);
      distance[p.at] = d * T * .894427;
      const down = clearance(p.u+.003, p.v+.003, mask, radius);
      rear[p.at] = Math.max(-1, Math.min(1, (down-d)/.003));
    }
    const result = {distance, rear};
    outlines.set(key, result);
    return result;
  }

  const water = [[163,207,170],[133,202,179],[104,191,181],[80,177,179],
    [65,164,176],[52,150,171],[46,139,164],[45,130,157],[44,126,154]].map(c=>pack(...c));
  const poolStone = pack(161,182,152), reflectedSky = pack(186,230,218);
  const moss = pack(133,157,91), soil = pack(153,134,91), earth = pack(173,151,109);
  const bankStone = pack(186,174,139), shadedBank = pack(112,133,100);
  function pondColor(grass, distance, rear, bank, bottom, marks, reflection) {
    const d = distance - (1.5 + (bank-.5)*8.6 + (bottom-.5)*1.25);
    if (d < -.9) return grass;
    if (d < .2) return mix(grass, moss, .40 + bank * .25);
    if (d < 1.1) {
      const dark = mix(soil, shadedBank, .24 + .27 * rear);
      return marks > 194 ? mix(dark, bankStone, marks === 230 ? .86 : .24) : mix(grass, dark, .72);
    }
    const bankWidth = 1.45 + .84 * rear + (bank-.5)*2.20;
    if (d < bankWidth + .75) {
      const tint = mix(earth, shadedBank, .26 + .22 * rear);
      return shift(marks === 230 ? bankStone : tint, (bottom-.5)*16);
    }
    const depth = Math.max(0, d - bankWidth - .65);
    const level = depth < 11 ? depth / 2.05 : 5.3659 + (depth-11) / 6.35;
    const value = Math.max(0, Math.min(water.length-1, level + (bottom-.5)*2.15));
    const i = Math.floor(value);
    let color = mix(water[i], water[Math.min(i+1,water.length-1)], Math.round((value-i)*4)/4);
    color = shift(color, Math.round((bottom-.5)*14/2)*2);
    const wave=reflection-99;
    if(wave<0)color=shift(color,Math.max(-12,Math.round(wave*.60)));
    else color=mix(color,reflectedSky,Math.min(.68,wave/82)*(.42+.54*clamp01(depth/7)));
    if (marks > 194 && depth < 9) {
      color = mix(color, marks === 230 ? poolStone : shadedBank, (.36 - .028*depth));
    } else if (marks && marks < 190) {
      color = mix(color, reflectedSky, (marks/255) * (depth < 1 ? .22 : .60));
    }
    return color;
  }
  function roadColor(grass, surface, d, bank, detail, stone) {
    const inset = (stone ? 1.0 : .95) + (bank-.5)*(stone ? 3.2 : 8.9);
    const distance = d - inset;
    if (distance < -.75) return grass;
    if (distance < .45) return mix(grass, surface, .22 + .16 * bank);
    if (distance < 1.55) return mix(grass, surface, .65);
    if (distance < 2.8) return mix(surface, detail === 230 ? bankStone : earth, stone ? .34 : .46);
    if (!stone && distance < 5 && detail > 190) return mix(surface, detail === 230 ? bankStone : soil,.46);
    return surface;
  }

  const snow = pack(215,228,205);
  function grassColor(base, season, x, y, p, grain) {
    const south = clamp01((y+p.v-18.5)/3.0), east = clamp01((x+p.u-20.5)/3.0)*(1-south);
    let r = (base & 255) + 7*south - 3*east, g = (base >> 8 & 255) - 7*south + 2*east;
    let b = (base >> 16 & 255) - 7*south + 9*east;
    if (season === '夏') {r-=3; g+=3; b+=1}
    if (season === '秋') {r+=7; g-=2; b-=3}
    let color = pack(r,g,b);
    if (season === '冬') {
      const coverage = .12 + .54 * clamp01((grain-.47)*4.8);
      color = mix(color, snow, Math.round(coverage*12)/12);
    }
    return color;
  }

  // Material sampling follows projected world pixels. Road joins and the
  // shore therefore use precisely the same texture phase on either side.
  // These small, flat marks belong to the material. Their positions are tied
  // to exposed cell edges so opening a connection also removes its bank art.
  function marginDetails(g, kind, x, y, mask) {
    const pond = kind === 'pond', stone = kind === 'stone';
    if (stone || mask === 255) return;
    const dot = (dx,dy,w,h,c) => {g.fillStyle=c;g.fillRect(dx,dy,w,h)};
    const ledge = ['#807f64','#a59b7c','#c5b797','#d5cba9'];
    const gravel = ['#ac966e','#c2ad86','#dcc8a4','#e6d4af'];
    const colors = pond ? ledge : gravel;
    function chip(px,py,w,h,nearWater) {
      if(nearWater)dot(px+1,py+h-1,w,1,'#78afa2');
      dot(px,py+h-2,w,1,colors[0]);
      dot(px,py-1,w-1,h-1,colors[1]);
      if(w>=4)dot(px+1,py-2,w-3,1,colors[1]);
      dot(px+1,py-1,Math.max(1,w-2),1,colors[2]);
      if(w>3)dot(px+1,py-2,Math.max(1,w-3),1,colors[3]);
    }
    g.save();
    g.globalCompositeOperation='source-atop';
    for (let side=0;side<4;side++) {
      if(mask & (1<<side))continue;
      const seed=(a)=>hash(x*11+side*7+a*3+52,y*9+a*11+side*17+19);
      if(seed(1)>(pond ? .71 : .39))continue;
      const t=.30+.40*seed(2),inset=pond ? .146 : .105;
      const points=[[t,inset],[1-inset,t],[t,1-inset],[inset,t]];
      const [u,v]=points[side],px=Math.round(T+(u-v)*T),py=Math.round((u+v)*T/2);
      const forward=(side===0||side===2)?1:-1;
      if(pond&&seed(3)<.43) {
        // Three to five tapered sedge blades, rooted in the damp soil.
        dot(px-3,py,7,1,'#829b70');dot(px-1,py+1,5,1,'#87aa81');
        dot(px-2,py-3,1,3,'#738c53');dot(px-3,py-4,1,2,'#91a861');
        dot(px,py-4,1,5,'#758c4e');dot(px+1,py-6,1,3,'#92a65e');
        dot(px+2,py-2,1,3,'#8ba15e');dot(px+3,py-3,1,2,'#aabd77');
        if(seed(4)>.47){dot(px+4,py,2,1,'#b1b18c');dot(px-1,py-6,1,2,'#adb773')}
      } else {
        const w=pond ? 3+Math.floor(seed(4)*4) : 2+Math.floor(seed(4)*3);
        chip(px-Math.floor(w/2),py,w,pond&&w>=5?4:3,pond);
        if(seed(5)<.76)chip(px+forward*(3+Math.floor(seed(6)*3)),py+1,2+Math.floor(seed(7)*2),2,pond);
        if(pond&&seed(6)<.40)dot(px-forward*4,py+1,2,1,'#adc3a4');
      }
    }
    g.restore();
  }

  // Some facility paintings leave a few transparent pixels between their
  // sill and the lot edge. Continue the adjoining surface under that sill.
  function threshold(x,y) {
    const b=getBuildingAt(x,y);
    if(!b||!hasLevelLot(b.type))return null;
    const side=[2,3,0,1][validFacing(b.facing)];
    const tx=x+offsets[side][0],ty=y+offsets[side][1];
    if(areaContains(b,tx,ty)||!isPath(tx,ty))return null;
    return {side,layer:state.stoneTiles?.[keyXY(tx,ty)]?2:1,
      minus:isPath(tx+(side%2?0:-1),ty+(side%2?-1:0)),
      plus:isPath(tx+(side%2?0:1),ty+(side%2?1:0))};
  }

  function oppositeSurface(x,y,pond) {
    let sides=0;
    for(let i=0;i<4;i++){
      const tx=x+offsets[i][0],ty=y+offsets[i][1];
      const crosses=pond ? isPath(tx,ty) : !isPath(tx,ty)&&isPond(tx,ty);
      if(crosses)sides|=1<<i;
    }
    return sides;
  }
  function bankApproach(p, sides) {
    let d=1;
    if(sides&1)d=Math.min(d,p.v);
    if(sides&2)d=Math.min(d,1-p.u);
    if(sides&4)d=Math.min(d,1-p.v);
    if(sides&8)d=Math.min(d,p.u);
    return clamp01((.19-d)/.14);
  }

  const tiles = new Map(), tileLimit = 512;
  function tile(x, y, season, kind) {
    const pond = kind === 'pond', open = kind === 'grass', stone = kind === 'stone';
    const mask = open ? 0 : neighbours(x,y,pond);
    const waterfront = open ? 0 : oppositeSurface(x,y,pond);
    const left = (x-y)*T-T, top = (x+y)*T/2;
    const sx = wrap(left,width), sy = wrap(top,height);
    // Grass outside the two biome transitions can reuse material-phase tiles.
    const sill = open ? threshold(x,y) : null;
    const uniform = open && !sill && x <= 19 && y <= 17;
    const key = [kind,season,mask,waterfront,uniform ? sx : x,uniform ? sy : y,uniform,sill?.side,sill?.layer,sill?.minus,sill?.plus].join('/');
    if (tiles.has(key)) return tiles.get(key);
    const shape = open ? null : outline(mask,pond);
    const out = document.createElement('canvas');
    out.width = 2*T; out.height = T;
    const g = out.getContext('2d'), data = g.createImageData(out.width,out.height);
    const rgba32 = new Uint32Array(data.data.buffer);
    for (const p of pixels) {
      const pos = ((sy + p.j) % height)*width + (sx + p.i) % width;
      const sample = material[3*area+pos];
      const bank = (sample & 255)/255, grain = (sample >> 8 & 255)/255, marks = sample >> 16 & 255;
      const grass = grassColor(material[pos],season,x,y,p,grain);
      let color = grass;
      let verge = grass;
      if(waterfront){
        const weight=bankApproach(p,waterfront);
        if(weight>0)verge=mix(grass,mix(material[area+pos],earth,.38),weight);
      }
      if (pond) color = pondColor(verge,shape.distance[p.at],shape.rear[p.at],bank,grain,marks,material[4*area+pos]&255);
      else if (!open) color = roadColor(verge,material[(stone ? 2 : 1)*area+pos],shape.distance[p.at],bank,marks,stone);
      if(sill){
        const along=sill.side%2?p.v:p.u;
        const edge=[p.v,1-p.u,1-p.v,p.u][sill.side];
        if(edge<.205&&(sill.minus||along>.13)&&(sill.plus||along<.87))color=material[sill.layer*area+pos];
      }
      rgba32[p.at] = color;
    }
    g.putImageData(data,0,0);
    if(!open)marginDetails(g,kind,x,y,mask);
    if(tiles.size >= tileLimit) tiles.delete(tiles.keys().next().value);
    tiles.set(key,out);
    return out;
  }

  const shadows = new Map();
  function contactShadow(w, h) {
    const key = w + '/' + h;
    if (!shadows.has(key)) shadows.set(key,pixelSprite(w,h,g=>{
      for(let y=0;y<h;y++)for(let x=0;x<w;x++){
        const d=((x+.5-w/2)/(w/2))**2+((y+.5-h/2)/(h/2))**2;
        if(d >= 1)continue;
        g.fillStyle=d<.48?'#4c614a62':d<.78?'#58704d45':'#5b714c29';
        g.fillRect(x,y,1,1);
      }
    }));
    return shadows.get(key);
  }
  function drawObstacle(g,kind,x,y) {
    const p=projectGround(x+.5,y+.5), tree=kind==='tree';
    const variant=Math.min(2,Math.floor(hash(x+75,y+61)*3));
    const shadow=contactShadow(tree ? 27 : 24,tree ? 8 : 7);
    g.drawImage(shadow,p.x-Math.floor(shadow.width/2)+2,p.y-Math.floor(shadow.height/2)+2);
    g.drawImage(scenery,variant*56,tree ? 0 : 54,56,54,p.x-28,p.y-49,56,54);
  }
  return {tile,drawObstacle};
})();
