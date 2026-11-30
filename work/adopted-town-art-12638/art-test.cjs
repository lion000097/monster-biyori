const {chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const marker=/(\}\)\(\);\s*<\/script>\s*<\/body>)/;
const probe=';window.__qa=(code,arg)=>eval("("+code+")")(arg);';
(async()=>{
 const root=path.resolve(process.argv[2]);
 const bin=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{for(const compact of [false,true]){
 const ctx=await bin.newContext({offline:true}),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 let f=path.join(root,compact?'offline/game.html':'art-qa-web.html');
 if(compact)await page.addInitScript(({src,probe})=>{const write=Document.prototype.write;Document.prototype.write=function(s){if(s.includes("GAME_APP_VERSION='1.26.38'"))s=s.replace(new RegExp(src),probe+'$1');return write.call(this,s)}},{src:marker.source,probe});
 else fs.writeFileSync(f,fs.readFileSync(path.join(root,'game.html'),'utf8').replace(marker,probe+'$1'));
 await page.goto(pathToFileURL(f).href,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>!!window.__qa);
 const run=(fn,arg)=>page.evaluate(([code,arg])=>window.__qa(code,arg),[compact?fn.toString().replace(/\b(state|placementFacing|ZONES|MIN_X|MIN_Y|W|H|pavingPrices)\b/g,k=>({state:'Se',placementFacing:'Nc',ZONES:'ve',MIN_X:'B',MIN_Y:'j',W:'T',H:'I',pavingPrices:'k'})[k]):fn.toString(),arg]);
 const result=await run(()=>{
   state.speed=0;state.starterGuide='done';state.zones=ZONES.map((_,i)=>i);state.coins=1000000000;
   const stamp=c=>{if(!c?.width)throw Error('blank sprite');const data=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let sum=0,pixels=0;for(let i=0;i<data.length;i+=4){if(!data[i+3])continue;pixels++;sum=Math.imul(sum+data[i]+4*data[i+1]+17*data[i+2]+i,31)}if(pixels<500)throw Error('empty sprite: '+pixels);return [c.width,sum]};
   const ids=['greenhouse212','fountain211','monsterPlayPlaza','openGallery','bookBind','forestArchive'];
   const art=ids.map(type=>Array.from({length:4},(_,i)=>stamp(spriteBuildingV161(type,1,i))));
   const galleries=[0,3].map(i=>[0,2].map(p=>stamp(townMapArt({id:350+2*i+p,type:'openGallery',level:1,picture75:p},i,false,0))));
   const day=Array.from({length:4},(_,i)=>{const a=courtyardArt.drawing('nightHide',i,{});
     const light=courtyardArt.localizedLight('nightHide',i,1,a);return light?[light.w,light.h,Array.from(light.target).filter((v,j)=>j%4===3&&v>0).length]:null;});
   const old=state.gardenImprovements;
   state.gardenImprovements=7;const lawn=Array.from({length:4},(_,i)=>stamp(gardenFrame('monsterGarden',i,'base')));
   state.gardenImprovements=old;
   const tree=state.buildings.find(b=>b.type==='worldtree');state.buildings=[tree];placementFacing=0;
   let obstacleCheck=false;
   outer:for(let x=MIN_X+1;x<W-7;x++)for(let y=MIN_Y+1;y<H-7;y++){
      if(getBuildingAt(x,y+6)||sceneryAt(x,y+6)||isPond(x,y+6))continue;
      const points=Array.from({length:6},(_,i)=>Array.from({length:6},(_,j)=>[x+i,y+j])).flat();
      const blocked=points.filter(([u,v])=>sceneryAt(u,v));if(!blocked.length)continue;
      if(!isPath(x,y+6))state.paths.push(x+','+(y+6));
      const before=canMoveWorldTree195(x,y), old=state.clearedScenery;
      state.clearedScenery=[...old,...blocked.map(([u,v])=>u+','+v)];
      const after=canMoveWorldTree195(x,y);state.clearedScenery=old;
      if(!before&&after){obstacleCheck=true;break outer;}
   }
   let theatre;
   outer:for(let x=MIN_X+1;x<W-7;x++)for(let y=MIN_Y+1;y<H-7;y++){
    if(Array.from({length:6},(_,i)=>Array.from({length:6},(_,j)=>!unlocked(x+i,y+j)||isPath(x+i,y+j)||isPond(x+i,y+j)||sceneryAt(x+i,y+j)||getBuildingAt(x+i,y+j))).flat().some(Boolean))continue;
    theatre={id:state.nextId++,type:'theater',level:1,facing:0,x,y};break outer;
   }
   if(!theatre)throw Error('no theater test area');
   const tiles=[];
   for(let face=0;face<4;face++){
    theatre.facing=face;state.buildings=[tree,theatre];
    const old=stamp(townMapArt(theatre,face,false,0));
    const {x,y}=theatre,{w,h}=buildingMeta('theater',face);const a={x,y};
    const modes=['road',...Object.keys(pavingPrices),'roadErase'];
    const results=modes.map(mode=>{for(let i=0;i<h;i++){const plan=terrainRowPlan12527({x,y:y+i},{x:x+w-1,y:y+i},mode);if(plan.error)throw Error(mode+' rejected: '+plan.error);
     if(!placeTerrainRow12527(plan))throw Error(mode+' did not take');}return [isPath(a.x,a.y),stamp(townMapArt(theatre,face,false,0))]});
    tiles.push({old,results,modes});
   }
   return {art,galleries,day,lawn,tiles,obstacleCheck};
 });
 for(const set of result.art)assert.equal(new Set(set.map(x=>x[1])).size,4);
 for(const states of result.galleries)assert.notDeepEqual(states[0],states[1]);
 assert.deepEqual(result.day.map(x=>!!x),[true,false,false,true]);for(const d of result.day.filter(Boolean))assert(d[0]*d[1]<=30&&d[2]>0);
 assert.equal(new Set(result.lawn.map(x=>x[1])).size,4);
 for(const {old,results} of result.tiles){for(const [p,art] of results.slice(0,-1)){assert(p);assert.notDeepEqual(art,old);}assert.deepEqual(results.at(-1),[false,old]);}
 assert(result.obstacleCheck);assert.deepEqual(errors,[]);
 console.log(JSON.stringify({compact,changedSprites:result.art.length,day:result.day,terrain:result.tiles[0].modes}));
 await ctx.close();
 }}finally{await bin.close()}
})().catch(e=>{console.error(e);process.exit(1)});
