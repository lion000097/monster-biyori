// Private art study for the front (down) view in the main game's world-tree plot.
// All positions below are in native art pixels, prior to the normal map projection.
// Low ground, reflected light on stones and reflected light on the outer roots.
// One column per camera-facing pair. The normal map lighting still runs afterward.
const starGarden = (() => {
  const width = 384, height = 200, top = 176;
  function load(src) {
    const image = new Image();
    image.src = src;
    return image;
  }
  const floor = load('__worldTree/mature-ground__');
  const stones = load('__worldTree/ground-light__');
  const roots = load('__worldTree/root-light__');
  function readFrame(g, image, direction) {
    const col = direction % 2, row = Math.floor(direction / 2);
    g.drawImage(image, col * width, row * height, width, height, 0, top, width, height);
  }
  function light(g, image, direction, phase) {
    if (!phase) return;
    g.save();
    g.globalAlpha *= phase / 12;
    readFrame(g, image, direction);
    g.restore();
  }
  return {
    ready: () => [floor,stones,roots].every(image => image.complete && image.naturalWidth > 0),
    phase: () => Math.round(clamp(nightOpacity125() / .39, 0, 1) * 12),
    ground(g, direction, phase) {
      readFrame(g, floor, direction);
      light(g, stones, direction, phase);
    },
    rootLight(g, direction, phase) {
      light(g, roots, direction, phase);
    }
  };
})();

const starTreeFront = (() => {
  const side = 384, left = 37, top = 31;
  const daylight = new Image(), afterDark = new Image();
  daylight.src = '__worldTree/front-day__';
  afterDark.src = '__worldTree/front-night__';
  const cached = new Map();
  let court;
  const available = () => daylight.complete && daylight.naturalWidth > 0 && afterDark.complete && afterDark.naturalWidth > 0 && facilitySheetReady;
  function courtyard() {
    if (court) return court;
    const original = villageSprite(worldTreeFrames[2], 0, facilitySheet, 0);
    const native = original.getContext('2d').getImageData(0, 0, side, side).data;
    court = pixelSprite(side, side, g => {
      const plane = g.createImageData(side, side), pixels = plane.data;
      for (let y = 160; y < 373; y++) for (let x = 0; x < side; x++) {
        const i = 4 * (y * side + x), dx = x + .5 - 192, dy = y + .5 - 276;
        const radius = Math.abs(dx) + 2 * Math.abs(dy), back = 180 + Math.abs(dx) / 2;
        let source = i;
        // Where the former tree hid the rear kerb, borrow an exposed run of the same stonework.
        if (x > 78 && x < 305 && y < back + 28) {
          const sx = x < 192 ? 42 + (x - 42) % 28 : 313 + (x - 313 + 280) % 28;
          const sy = y + (Math.abs(sx + .5 - 192) - Math.abs(dx)) / 2;
          source = 4 * (Math.round(sy) * side + sx);
        }
        const r = native[source], green = native[source + 1], b = native[source + 2];
        // Keep the mature plot's exact exterior stones and its existing front-left stair opening.
        const stair = x > 61 && x < 137 && y > 281 && dy > 14 && radius > 123;
        const rim = y >= back - 13 && radius >= 137;
        const masonry = Math.abs(r - green) < 26 && b <= green + 5 && green - b < 52;
        if ((stair || (rim && masonry)) && native[source + 3] === 255) {
          for (let k = 0; k < 4; k++) pixels[i + k] = native[source + k];
          continue;
        }
        if (radius > 191) continue;
        const u = Math.floor((dx / 2 + dy) / 2), v = Math.floor((dy - dx / 2) / 2);
        const joint = (u & 7) === 0 || ((v + ((u >> 3) & 1) * 5) & 15) === 0;
        const salt = ((x * 73856093 ^ y * 19349663) >>> 0) % 43;
        let col = joint ? [176,188,169] : salt < 2 ? [196,204,184] : [191,201,182];
        const bed = ((dx + 5) / 101) ** 2 + ((dy + 6) / 25) ** 2;
        const verge = 1 + .11 * Math.sin(x * .11 + y * .09) + .055 * Math.sin(x * .21 - y * .28);
        if (bed < verge) {
          const turf = Math.sin((x+y)*.19) + Math.cos((y-x*.39)*.49);
          col = bed > verge-.055 ? [151,158,132] : turf > .8 ? [141,153,108] : turf < -.7 ? [119,133,93] : [132,144,101];
          if (salt < 5) col = [col[0]+7,col[1]+6,col[2]+4];
        }
        for (let k = 0; k < 3; k++) pixels[i+k] = col[k];
        pixels[i+3] = 255;
      }
      g.putImageData(plane, 0, 0);
    });
    return court;
  }
  function art(level, facing) {
    if (level < 30 || validFacing(facing) !== 0 || !available() || !starGarden.ready()) return null;
    const phase = Math.round(clamp(nightOpacity125() / .39, 0, 1) * 12);
    if (!cached.has(phase)) cached.set(phase, pixelSprite(side, side, g => {
      starGarden.ground(g, 0, phase);
      if (phase < 12) g.drawImage(daylight, left, top);
      if (phase) { g.globalAlpha = phase / 12; g.drawImage(afterDark, left, top); }
      g.globalAlpha = 1;
      starGarden.rootLight(g, 0, phase);
    }));
    return cached.get(phase);
  }
  // Each local point lies inside one of the original, transparent gaps between branches.
  const stars = [
    [119,117,2,0.2], [130,107,1,2.4], [140,119,4,1.3], [153,115,1,3.8],
    [154,126,2,2.7], [130,127,1,4.6], [124,110,1,5.1], [143,129,1,1.7],
    [141,110,1,4.2], [115,122,1,1.1], [135,118,1,2.2], [148,121,1,3.3],
    [185,112,2,4.5], [180,147,1,2.1], [186,148,2,.9], [69,133,1,4.1], [82,94,1,2.8]
  ];
  function draw(x, y, width, height, time) {
    const night = clamp(nightOpacity125() / .39, 0, 1);
    if (night <= 0 || !available()) return;
    ctx.save();ctx.translate(x, y);ctx.scale(width/side, height/side);ctx.translate(left, top);
    for (const [sx,sy,span,offset] of stars) {
      const pulse = .5 + .5*Math.sin(time/(560+offset*117)+offset);
      ctx.globalAlpha = night * (.28 + pulse*.72);
      if (span > 1) {
        const ray = Math.max(1, Math.round(span*(.42 + .58*pulse)));
        if (span > 2) {ctx.fillStyle='#658fc2';ctx.fillRect(sx-2,sy-1,5,3);ctx.fillRect(sx-1,sy-2,3,5);}
        ctx.fillStyle = '#85c9ff';ctx.fillRect(sx-ray,sy,2*ray+1,1);ctx.fillRect(sx,sy-ray,1,2*ray+1);
        ctx.fillStyle = '#c6efff';ctx.fillRect(sx-1,sy,3,1);ctx.fillRect(sx,sy-1,1,3);
      }
      ctx.fillStyle = '#f4fdff';ctx.fillRect(sx,sy,1,1);
    }
    // Exactly one petal has a flight window in each cycle, with a long quiet interval.
    const t = ((time % 14300) - 3800) / 3100;
    if (t >= 0 && t < 1) {
      const px = Math.round(150 - 10*t + 5*Math.sin(2.8*Math.PI*t));
      const py = Math.round(63 + 67*t + 2*Math.sin(2*Math.PI*t));
      ctx.globalAlpha = night * Math.min(1,t*10,(1-t)*5);
      ctx.fillStyle='#80aed6';ctx.fillRect(px-2,py,4,2);
      ctx.fillStyle='#fdf8dc';ctx.fillRect(px,py-1,2,2);
      ctx.fillStyle='#d0eff8';ctx.fillRect(px-1,py+1,2,1);
    }
    ctx.restore();
  }
  return {art, draw, available,courtyard};
})();

// Drawing only: the footprint, gate and itinerary remain the building's own.
const growingGarden = (() => {
  const stages = [1, 5, 8, 10, 15, 20, 25];
  const width = 384, height = 200, y = 176;
  const floors = new Image(), details = new Image();
  floors.src = '__worldTree/growing-ground__';
  details.src = '__worldTree/garden-flowers__';
  const water = [[338, 267], [314, 252], [70, 254], [48, 263]];
  // Each cut falls in empty space between flower beds. The roadside buds
  // open first, followed by the more shaded beds beneath the outer roots.
  const flowerBeds = [
    [[0,111,2],[111,196,0],[196,384,4]],
    [[0,200,0],[200,384,4]],
    [[0,114,4],[114,184,2],[184,384,0]],
    [[0,180,4],[180,240,2],[240,384,0]]
  ];
  const cache = new Map();
  const ready = () => floors.naturalWidth > 0 && details.naturalWidth > 0;
  function phase(tier) {
    if (tier === 20) return starGarden.phase();
    if (tier === 15) return ({16:1, 17:6, 18:12, 19:8, 20:3, 21:1})[state.hour] || 0;
    return 0;
  }
  function drawStrip(g, sheet, row, facing, alpha=1, left=0, right=width) {
    if (alpha <= 0) return;
    g.globalAlpha = alpha;
    const span = right-left;
    g.drawImage(sheet, facing*width+left, row*height, span,height, left,y, span,height);
    g.globalAlpha = 1;
  }
  function frame(tier, facing, tree) {
    if (!ready()) return null;
    const row = stages.indexOf(tier), key = row*4+facing;
    const light = phase(tier), previous = cache.get(key);
    if (previous && previous.light === light) return previous.image;
    const image = pixelSprite(width, width, g => {
      drawStrip(g, floors, row, facing);
      if (tier === 15) drawStrip(g, details, 0, facing, light/12);
      if (tier === 20 && (light === 0 || light === 12)) {
        drawStrip(g, details, light === 0 ? 1 : 2, facing);
      } else if (tier === 20) {
        for (const [left,right,delay] of flowerBeds[facing]) {
          const open = clamp((light-delay)/8, 0, 1);
          drawStrip(g, details, 1, facing, 1-open, left, right);
          drawStrip(g, details, 2, facing, open, left, right);
        }
      }
      g.drawImage(tree, Math.round((width-tree.width)/2), 294-tree.height);
    });
    // Only the current lighting is needed for each stage and facing.
    cache.set(key, {light,image});
    return image;
  }
  return {frame, ready, water};
})();

const growthArt=(()=>{
 const rows={"1-0":{"src":"__worldTree/tree-1-0__","marks":[],"stars":[[12,14],[14,14],[15,14],[12,15],[13,15],[14,15],[32,25],[33,25],[34,25],[32,26],[18,13]]},"1-1":{"src":"__worldTree/tree-1-1__","marks":[],"stars":[]},"1-2":{"src":"__worldTree/tree-1-2__","marks":[],"stars":[[29,14],[29,15]]},"1-3":{"src":"__worldTree/tree-1-3__","marks":[],"stars":[[10,25],[11,25],[12,25],[10,26],[18,13]]},"5-0":{"src":"__worldTree/tree-5-0__","marks":[[28,31],[30,32],[26,33],[28,34],[96,49]],"stars":[[60,40],[68,40],[64,41],[61,42],[60,43],[62,44],[23,45],[20,46],[21,46],[23,46],[24,46],[22,47],[30,46]]},"5-1":{"src":"__worldTree/tree-5-1__","marks":[],"stars":[[51,38],[50,39],[51,39],[49,40]]},"5-2":{"src":"__worldTree/tree-5-2__","marks":[[18,48],[16,49],[20,49],[18,51]],"stars":[[46,46],[49,46],[46,47],[44,48],[47,48],[44,49],[43,42],[42,43],[43,43],[42,44],[43,44],[42,45]]},"5-3":{"src":"__worldTree/tree-5-3__","marks":[[74,20],[21,52]],"stars":[]},"8-0":{"src":"__worldTree/tree-8-0__","marks":[],"stars":[[77,60],[82,62],[74,64],[91,65],[83,67],[87,69],[103,82],[103,83],[108,83],[106,84],[104,85],[103,86],[72,46],[76,46],[73,47],[71,48],[75,48],[71,49]]},"8-1":{"src":"__worldTree/tree-8-1__","marks":[],"stars":[[72,54],[70,55],[76,55],[73,56],[71,57],[70,58],[104,47],[105,47],[106,47],[104,48],[96,51],[97,51],[98,51],[96,52]]},"8-2":{"src":"__worldTree/tree-8-2__","marks":[],"stars":[[74,56],[80,60],[75,63],[69,65],[67,67],[73,69],[57,80],[56,81],[53,82],[57,82],[55,83],[59,83],[93,44],[92,45],[95,45],[97,45],[96,46],[96,47]]},"8-3":{"src":"__worldTree/tree-8-3__","marks":[],"stars":[[48,55],[60,55],[54,56],[51,57],[48,58],[48,59],[61,39],[64,39],[62,40],[62,41],[65,41],[64,42],[98,66],[98,67],[101,67],[97,68],[100,68],[103,68]]},"10-0":{"src":"__worldTree/tree-10-0__","marks":[[81,19],[84,20],[47,30],[52,30],[54,31],[96,38],[99,38],[29,46],[27,48],[27,51],[25,53],[32,54],[108,72],[34,75],[162,79],[98,120],[90,125]],"stars":[[119,57],[120,60],[93,63],[105,65],[88,68],[85,71],[100,83],[104,84],[107,85],[109,86],[101,88],[103,90],[119,95],[111,96],[120,96],[113,97],[120,97],[118,98]]},"10-1":{"src":"__worldTree/tree-10-1__","marks":[[59,26],[56,88]],"stars":[[56,61],[42,63],[47,64],[54,65],[42,67],[52,69],[50,85],[46,87],[41,89],[42,90],[41,91],[41,92],[122,84],[123,84],[120,85],[121,85],[122,85],[120,86]]},"10-2":{"src":"__worldTree/tree-10-2__","marks":[[136,47],[132,48],[142,50],[140,51],[142,71],[146,72],[66,72]],"stars":[[57,60],[51,63],[60,65],[51,67],[55,69],[84,71],[66,84],[73,85],[67,87],[76,88],[74,90],[70,93],[133,84],[131,85],[135,85],[131,86],[135,86],[131,87]]},"10-3":{"src":"__worldTree/tree-10-3__","marks":[[46,48],[52,48],[50,50],[100,68],[45,72],[47,74],[54,76]],"stars":[[88,58],[84,60],[97,61],[84,63],[79,65],[86,67],[98,80],[95,82],[93,84],[97,87],[112,92],[107,95],[93,22],[95,24],[100,25],[105,26],[100,28],[102,29]]},"15-0":{"src":"__worldTree/tree-15-0__","marks":[[78,56],[119,59],[81,59],[95,62],[66,66],[82,76],[144,82],[122,83],[156,85],[137,86],[146,88],[136,88],[132,94],[86,95],[124,97],[126,99],[89,101],[113,102],[164,102],[94,103],[48,104],[166,104],[116,113],[124,113],[31,114],[93,116],[118,118],[133,118],[185,120],[121,120],[137,125]],"stars":[[95,78],[114,82],[112,85],[98,88],[115,90],[114,93]]},"15-1":{"src":"__worldTree/tree-15-1__","marks":[[156,75],[103,79],[76,88],[142,89],[86,91],[132,92],[27,93],[125,93],[145,102],[102,102],[93,103],[53,107],[98,108],[108,109],[115,110],[122,110],[123,119],[113,121],[170,124],[119,124]],"stars":[[81,81],[84,81],[81,82],[84,82],[82,83],[85,83],[122,88],[120,89],[121,89],[122,89],[120,90],[121,90]]},"15-2":{"src":"__worldTree/tree-15-2__","marks":[[126,63],[106,64],[152,65],[132,66],[107,67],[154,68],[135,69],[133,84],[96,87],[131,88],[71,90],[66,93],[58,93],[72,93],[74,95],[148,95],[156,96],[120,98],[134,98],[80,98],[84,98],[87,100],[162,107],[154,107],[52,109],[100,113],[106,114],[88,115],[180,118],[84,118],[30,121],[85,123]],"stars":[[119,78],[127,82],[118,86],[117,89],[106,92],[95,96]]},"15-3":{"src":"__worldTree/tree-15-3__","marks":[[60,64],[60,67],[105,76],[114,77],[128,77],[117,78],[105,83],[107,88],[98,91],[68,92],[76,92],[80,92],[145,94],[70,95],[101,96],[89,99],[97,99],[81,101],[50,105],[164,106],[86,106],[76,110],[79,110],[92,110],[91,112],[87,114],[127,115],[26,118],[28,121]],"stars":[[86,79],[87,80],[99,80],[97,81],[95,82],[94,83]]},"20-0":{"src":"__worldTree/tree-20-0__","marks":[[53,40],[57,40],[50,42],[73,45],[78,47],[69,48],[141,49],[136,50],[145,51],[62,52],[132,53],[150,55],[154,57],[50,62],[54,64],[46,64],[40,70],[28,88],[215,99],[158,102],[56,103],[20,106],[23,107],[17,110],[15,112],[204,114],[200,115],[114,145],[104,156]],"stars":[[128,87],[128,89],[124,91],[118,93],[118,95],[116,98],[141,109],[146,110],[149,111],[150,112],[142,114],[146,115],[63,106],[68,106],[66,107],[64,108],[69,108],[66,109]]},"20-1":{"src":"__worldTree/tree-20-1__","marks":[[55,39],[58,40],[51,41],[49,43],[46,45],[101,56],[97,58],[122,62],[118,62],[124,64],[103,73],[100,74],[24,81],[28,82],[20,84],[18,86],[188,115],[184,116],[190,117],[192,119],[94,136],[84,140]],"stars":[[129,112],[133,112],[130,113],[134,113],[130,114],[134,114],[90,87],[89,88],[85,89],[89,89],[85,90],[89,90],[56,108],[53,109],[56,109],[52,110],[55,110],[58,110]]},"20-2":{"src":"__worldTree/tree-20-2__","marks":[[60,51],[56,53],[54,55],[184,67],[188,68],[33,77],[51,98],[54,100],[196,101],[192,102],[198,103],[22,105],[26,106],[202,106],[19,108],[16,110],[104,114]],"stars":[[89,86],[82,88],[98,89],[115,90],[101,92],[105,94],[152,97],[154,98],[151,99],[160,99],[157,100],[155,101],[140,64],[138,65],[145,65],[143,66],[141,67],[141,68]]},"20-3":{"src":"__worldTree/tree-20-3__","marks":[[158,36],[154,38],[161,38],[152,39],[165,41],[168,43],[100,56],[103,56],[96,57],[168,58],[81,60],[174,60],[85,61],[78,63],[76,65],[160,82],[185,87],[181,88],[192,91],[197,94],[201,96],[82,97],[202,98],[36,109],[33,110],[16,114],[21,116],[14,117],[12,120]],"stars":[[101,71],[100,72],[91,73],[104,73],[97,74],[93,75],[126,89],[124,90],[122,91],[122,92],[124,93],[127,94],[102,98],[108,98],[106,99],[112,99],[110,100],[111,101]]},"25-0":{"src":"__worldTree/tree-25-0__","marks":[[136,32],[134,35],[130,36],[136,36],[135,38],[80,42],[77,43],[82,43],[88,44],[73,46],[78,46],[81,46],[75,46],[85,46],[90,46],[72,48],[86,50],[86,67],[139,68],[84,68],[89,68],[136,68],[140,69],[135,70],[88,71],[130,71],[78,72],[85,72],[140,72],[158,72],[162,72],[137,73],[76,73],[128,73],[80,74],[143,74],[92,75],[160,75],[76,76],[79,76]],"stars":[[118,92],[113,99],[140,104],[120,109],[146,113],[108,120],[172,133],[172,134],[169,135],[179,135],[176,136],[176,137],[48,134],[49,135],[50,136],[50,137],[50,138],[48,139]]},"25-1":{"src":"__worldTree/tree-25-1__","marks":[[63,16],[75,25],[71,26],[84,28],[82,29],[87,29],[84,32],[91,32],[80,32],[99,33],[88,33],[96,35],[109,36],[97,37],[100,37],[106,37],[110,37],[111,40],[107,41],[28,60],[30,61],[26,63],[27,65],[31,66],[123,66],[23,68],[22,71],[113,76],[105,82],[34,104],[31,105],[180,109],[85,110],[177,111],[178,114],[182,114],[174,115],[190,118],[188,121],[95,138]],"stars":[[101,91],[90,94],[111,95],[99,97],[92,99],[88,102],[129,125],[131,126],[131,127],[131,128],[131,129],[126,131],[52,101],[51,102],[56,102],[56,103],[55,104],[56,105]]},"25-2":{"src":"__worldTree/tree-25-2__","marks":[[190,50],[188,51],[192,53],[189,54],[186,54],[161,56],[184,56],[158,58],[164,58],[176,59],[159,60],[167,60],[173,60],[170,61],[178,62],[164,62],[174,63],[142,64],[166,64],[134,66],[65,68],[140,68],[70,69],[74,69],[64,70],[68,71],[65,72],[95,72],[92,74],[89,76],[94,76],[90,77],[96,78],[87,79],[86,103],[57,112],[51,114],[56,115],[53,116],[62,116]],"stars":[[147,91],[125,98],[142,103],[111,108],[119,112],[137,117],[187,125],[189,127],[181,129],[183,130],[180,131],[180,132],[66,128],[68,129],[68,130],[69,131],[69,132],[68,133]]},"25-3":{"src":"__worldTree/tree-25-3__","marks":[[112,34],[109,36],[114,36],[113,39],[104,40],[119,40],[121,41],[102,42],[116,42],[106,44],[118,44],[104,44],[79,69],[181,70],[76,70],[184,71],[178,72],[78,72],[174,72],[70,73],[74,73],[171,74],[182,74],[72,74],[180,74],[175,75],[188,75],[166,76],[171,76],[190,76],[173,78],[186,78],[164,80],[47,90],[182,106],[190,108],[41,116],[44,117],[38,118],[46,119]],"stars":[[135,90],[107,94],[108,97],[105,100],[103,103],[112,106],[75,125],[77,126],[79,127],[79,128],[80,129],[81,130],[162,95],[163,96],[163,98],[165,99],[166,100],[166,101]]},"30-0":{"src":"__worldTree/tree-30-0__","marks":[[118,30],[122,32],[113,33],[116,33],[120,34],[115,35],[65,44],[62,47],[69,47],[73,48],[65,49],[76,50],[70,51],[74,52],[151,60],[149,62],[153,62],[152,64],[36,70],[33,72],[39,73],[35,75],[29,78],[32,80],[44,80],[28,80],[39,81],[30,81],[42,82],[54,109],[57,110],[52,112],[57,113],[54,114],[62,114],[64,116],[59,117],[62,118],[251,119],[255,119]],"stars":[[142,107],[160,111],[138,115],[163,118],[138,122],[160,126],[176,142],[176,144],[174,146],[191,147],[190,149],[191,151],[181,108],[188,109],[176,111],[179,112],[185,113],[180,115]]},"30-1":{"src":"__worldTree/tree-30-1__","marks":[[102,10],[92,13],[98,16],[94,18],[58,25],[67,28],[60,29],[103,33],[107,33],[98,36],[109,36],[103,37],[106,38],[94,38],[44,40],[100,40],[97,41],[78,47],[50,48],[65,49],[54,50],[49,52],[55,52],[65,52],[52,54],[47,55],[71,55],[58,56],[75,56],[172,60],[175,60],[170,63],[177,63],[174,65],[36,72],[35,80],[37,81],[32,82],[34,85],[156,87]],"stars":[[97,101],[106,102],[99,104],[105,105],[110,106],[109,108],[59,109],[62,110],[63,111],[63,112],[64,113],[56,115],[126,124],[128,125],[130,126],[133,127],[136,128],[132,130]]},"30-2":{"src":"__worldTree/tree-30-2__","marks":[[168,10],[164,10],[168,26],[164,28],[170,29],[173,30],[166,30],[172,32],[174,32],[219,35],[164,44],[202,44],[205,44],[152,45],[160,46],[199,47],[206,48],[200,50],[204,50],[222,68],[225,69],[226,70],[220,71],[230,72],[222,73],[226,73],[232,75],[226,76],[231,78],[229,78],[171,113],[168,115],[166,116],[37,118],[34,120],[41,120],[158,120],[162,120],[35,124],[39,124]],"stars":[[159,97],[132,102],[153,105],[139,109],[140,113],[123,119],[93,111],[92,112],[92,113],[92,114],[94,115],[88,117],[80,147],[87,148],[81,150],[85,151],[80,153],[88,154]]},"30-3":{"src":"__worldTree/tree-30-3__","marks":[[142,8],[146,9],[139,10],[130,16],[126,19],[114,21],[124,21],[110,23],[161,23],[105,24],[164,24],[119,26],[159,26],[108,27],[116,27],[168,27],[106,28],[120,28],[164,28],[160,29],[170,30],[114,30],[101,31],[166,32],[169,32],[143,35],[180,36],[140,38],[145,38],[148,39],[177,39],[142,40],[152,40],[146,42],[150,43],[164,46],[178,47],[76,55],[213,62],[216,63]],"stars":[[121,94],[118,97],[118,100],[121,103],[122,106],[119,110],[185,92],[186,93],[186,94],[186,95],[186,96],[173,98],[51,223],[52,224],[44,226],[45,227],[46,228],[46,229]]}}, levels=[1,5,8,10,15,20,25,30],cache=new Map();
 for(const row of Object.values(rows)){row.img=new Image();row.img.src=row.src;}
 const stage=lv=>levels.findLast(k=>k<=lv)||1;
 function frame(lv,d) {
  const tier=stage(lv);
  if(tier===30 && d===0) return starTreeFront.art(lv,d);
  const row=rows[tier+'-'+d];
  if(!row.img.naturalWidth || !facilitySheetReady) return null;
  if(tier<30) return growingGarden.frame(tier,d,row.img);
  if(!starGarden.ready()) return null;
  const phase=starGarden.phase(),key=tier+'-'+d+'-'+phase;
  if(!cache.has(key)) cache.set(key,pixelSprite(384,384,g=>{
    starGarden.ground(g,d,phase);
    g.drawImage(row.img,Math.round((384-row.img.width)/2),294-row.img.height);
    starGarden.rootLight(g,d,phase);
  }));
  return cache.get(key);
 }
 function effects(rect,lv,d,time){
  const tier=stage(lv),row=rows[tier+'-'+d],night=nightOpacity125()/.39;
  if(!row.img.naturalWidth||![15,20,30].includes(tier))return;
  const light=tier===15?Math.max(night,state.hour>=17&&state.hour<=19?.8:0):night;
  if(!light)return;ctx.save();ctx.translate(rect.x+Math.round((384-row.img.width)/2),rect.y+294-row.img.height);
  if(tier===30){
   for(const [i,[x,y]] of row.stars.entries()){ctx.globalAlpha=light*(.5+.45*Math.sin(time/680+i));ctx.fillStyle='#bdeaff';ctx.fillRect(x-1,y,3,1);ctx.fillRect(x,y-1,1,3);}
   const petal=(time%14300-3800)/3100;if(row.marks.length&&petal>0&&petal<1){const [x,y]=row.marks[0];ctx.globalAlpha=light*Math.sin(Math.PI*petal);ctx.fillStyle='#fff5df';ctx.fillRect(x+Math.round(4*Math.sin(petal*8)),y+Math.round(petal*59),3,2);}
   const x=row.img.width*.54,y=row.img.height*.65;const glow=ctx.createRadialGradient(x,y,0,x,y,8);glow.addColorStop(0,'#d8edff');glow.addColorStop(1,'#8ed7ff00');ctx.fillStyle=glow;ctx.globalAlpha=light*.55;ctx.fillRect(x-8,y-8,16,16);
  }else for(const [i,[x,y]] of row.marks.entries()){
   ctx.globalAlpha=light*(tier===15?.55:.85);if(tier===15){const a=ctx.createRadialGradient(x,y,0,x,y,6);a.addColorStop(0,'#fff5ac');a.addColorStop(1,'#ffc35a00');ctx.fillStyle=a;ctx.fillRect(x-6,y-6,12,12);}else if(i%2===0){ctx.fillStyle='#fff9eb';ctx.fillRect(x-2,y,5,2);ctx.fillRect(x,y-2,2,5);ctx.fillStyle='#e8c575';ctx.fillRect(x,y,1,1);}
  }ctx.restore();
 }
 return {frame,effects,ready:()=>Object.values(rows).every(r=>r.img.naturalWidth)};
})();

