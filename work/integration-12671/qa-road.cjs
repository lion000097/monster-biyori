const {chromium,devices}=require('playwright'), A=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const dir=path.resolve(process.argv[2]||'growth-view');
async function setup(context,compact){
 const st=compact?'Se':'state';
 const catalog=compact?'Q':'B', face=compact?'Nc':'placementFacing', grid=compact?'gu':'townGrid';
 const zones=compact?'ve':'ZONES';
 const hook=`
 const roadsFixture12669={zones:[...${st}.zones],buildings:[...${st}.buildings],staff:${st}.staff,monsters:${st}.monsters,guests:${st}.guests};
 const xy=(x,y)=>x+','+y;
 function roadFixture12669(){
  const clean=[];for(let x=-22;x<44;x++)for(let y=-20;y<30;y++)clean.push(x+','+y);
  Object.assign(${st},{villageLv:30,worldTreeLevel:30,coins:9000000,speed:0,buildings:[],
   staff:[],monsters:[],guests:[],zones:${zones}.map((z,i)=>i),paths:[],stoneTiles:{},ponds:[],bridges:[],
   clearedScenery:clean,clearedPonds:clean,removedDefaultPaths:clean,starterGuide:'done'});
 }
 function paveFor12669(type,x,y,angle){
   const {w,h}=buildingMeta(type,angle),key=xy(x,y);
   ${st}.paths=[key];${st}.stoneTiles={[key]:'lightWood'};
   if(playDecor[type]?.waterSide)${st}.ponds=bankEdge({type,x,y,facing:angle},angle).map(p=>xy(...p.w));
   else if(type==='acorn250')${st}.paths.push(xy(x,y+1));
   else if(!frontRoadOptional131(type)){
    const n=angle%2?h:w;
    for(let i=0;i<n;i++) ${st}.paths.push(xy(...frontPoint(type,x,y,angle,(i+.5)/n,.5,{w,h}).map(Math.floor)));
   }
 }
 window.roadTest={
  matrix:()=>{roadFixture12669();const failed=[],all=Object.keys(${catalog}).filter(t=>t!=='pondFloatLeaf');let cases=0;
    for(const type of all){for(let angle=0;angle<4;angle++){
      const x=20,y=19; ${st}.ponds=[]; ${face}=angle; paveFor12669(type,x,y,angle);
      if(!acceptsPavedGround12625(type)||!canBuild(x,y,null,false,type,angle)||
         placementIssues12647({x,y,type,facing:angle}).length)
        failed.push({type,angle,reason:placementIssues12647({x,y,type,facing:angle})});
      cases++;
    }}
    return {cases,failed};},
  detailed:()=>{roadFixture12669();const x=20,y=19,type='shop';paveFor12669(type,x,y,0);
   ${face}=0;const was=isPath(x,y),front=frontRoads(type,x,y,0);
   place(type,x,y);
   const b=${st}.buildings.find(v=>v.type===type);
   if(!b)return {was,b:false,gold:${st}.coins};
   const saved=JSON.parse(localStorage.getItem('monster_biyori_guarded_save_v1'));
   const {h:depth}=buildingOf(b);
   for(let j=0;j<=depth;j++)${st}.paths.push(xy(x-1,y+j));
   for(let i=0;i<buildingOf(b).w;i++)${st}.paths.push(xy(x+i,y+depth));
   const route=guestRoadRoute12664(x-1,y,x,y+depth);
   const routeOK=route.length>=depth && route.every(([u,v])=>!areaContains(b,u,v)) &&
       route.at(-1)?.[0]===x && route.at(-1)?.[1]===y+depth;
   const covered={routeOK,path:isPath(x,y),walk:isWalkable(x,y),inCache:${grid}.run(()=>[isPath(x,y),isWalkable(x,y)],[]),front:entranceRoads(b),
     saved:saved?.paths?.includes(xy(x,y))&&saved?.stoneTiles?.[xy(x,y)]==='lightWood',value:${st}.stoneTiles[xy(x,y)]};
   const {w,h}=buildingOf(b),dest={x:x+w+4,y};
   for(let i=0;i<w;i++)${st}.paths.push(xy(dest.x+i,y+h));
   ${st}.paths.push(xy(dest.x,dest.y));
   startMoving(b.id); moveBuilding(dest.x,dest.y);
   const uncovered={x:b.x,y:b.y,path:isPath(x,y),walk:isWalkable(x,y),value:${st}.stoneTiles[xy(x,y)]};
   return {was,front,covered,uncovered,dest};},
  safeguards:()=>{roadFixture12669(); const x=20,y=19;
   const leafDry=!canBuild(x,y,null,false,'pondFloatLeaf',0);
   ${st}.ponds=[xy(x,y)];
   const leafWet=canBuild(x,y,null,false,'pondFloatLeaf',0), wallWet=!canBuild(x,y,null,false,'woodFence',0);
   ${st}.ponds=[xy(21,19)]; ${st}.paths=[xy(20,19),xy(22,19)];
   const bridge={type:'plankBridge',id:61000,x:21,y:19,axis:'x'};${st}.bridges=[bridge];
   const bridgeEdgeProtected=bridgeConnected(bridge)&&!canBuild(x,y,null,false,'woodFence',0)&&isWalkable(21,19);
   ${st}.bridges=[]; ${st}.ponds=[]; ${st}.paths=[];
   const lot={type:'home',id:65000,x:24,y:18,facing:0,level:1};
   ${st}.buildings=[lot]; const h=buildingOf(lot).h;
   ${st}.paths=[xy(24,18+h)];
   const preventsCut=entranceRoads(lot).length===1&&!canBuild(24,18+h,null,false,'woodFence',0);
   ${st}.buildings=[]; ${st}.paths=[xy(20,19),xy(21,19)];
   const strip=borderRowPlan({tile:{x,y},borderType:'woodFence'},{x:x+1,y});placeBorderRow(strip);
   const strips=!strip.error&&strip.length===2&&${st}.buildings.length===2&&isPath(x,y)&&!isWalkable(x,y);
   ${st}.buildings=[];paveFor12669('worldtree',x,y,0);ensureWorldTree193(${st});
   const tree=${st}.buildings.find(b=>b.type==='worldtree');if(!tree)return {tree:false};
   ${st}.buildings=[tree];tree.x=10;tree.y=12;${face}=0;
   const movedAllowed=canBuild(x,y,tree.id,true,'worldtree',0);
   startMoving(tree.id);moveBuilding(x,y);
   const treeFloor=movedAllowed&&tree.x===x&&tree.y===y&&isPath(x,y)&&!isWalkable(x,y)&&${st}.stoneTiles[xy(x,y)]==='lightWood';
   const reload=JSON.parse(localStorage.getItem('monster_biyori_guarded_save_v1'));
   const savedTree=reload?.paths?.includes(xy(x,y))&&reload.stoneTiles[xy(x,y)]==='lightWood';
   return {leafDry,leafWet,wallWet,bridgeEdgeProtected,preventsCut,strips,treeFloor,savedTree};
  },
  loaded:()=>({path:isPath(20,19),walk:isWalkable(20,19),value:${st}.stoneTiles['20,19']})
 };`;
 if(compact){
  await context.addInitScript(({hook})=>{
   const write=Document.prototype.write;
   Document.prototype.write=function(...args){
    if(typeof args[0]==='string' && args[0].includes('function blocksPlacementRoad12669')){
     const at=args[0].lastIndexOf('})();</script>');
     if(at>0)args[0]=args[0].slice(0,at)+';'+hook+args[0].slice(at);
    }
    return write.apply(this,args);
   };
  },{hook});
  return pathToFileURL(path.join(dir,'game.html')).href;
 }
 const html=fs.readFileSync(path.join(dir,'web.html'),'utf8'), i=html.lastIndexOf('})();\n</script>');
 A(i>0);const fname=path.join(dir,'qa-road-web.html');fs.writeFileSync(fname,html.slice(0,i)+';'+hook+html.slice(i));
 return pathToFileURL(fname).href;
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME||'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox']});
 try{
 for(const compact of [false,true]){
  const context=await b.newContext(compact?devices['iPhone 12 Pro']:{viewport:{width:1470,height:1000}});
  const file=await setup(context,compact);
  const p=await context.newPage(),errors=[];
  p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)});
  await p.route(/^https?:/,r=>r.abort());await p.goto(file,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.roadTest);
  await p.locator('#ranchGuideDialog [data-guide-stop]').click();
  await p.evaluate(()=>{document.querySelector('[data-speed="0"]')?.click();});
  const matrix=await p.evaluate(()=>roadTest.matrix());
  A(matrix.cases>=600);A.deepEqual(matrix.failed,[]);
  const test=await p.evaluate(()=>roadTest.detailed());
  A(test.was&&test.covered?.path&&!test.covered.walk&&test.covered.routeOK,JSON.stringify(test));
  A.deepEqual(test.covered.inCache,[true,false]);A(test.covered.saved);
  A.deepEqual(test.covered.front,test.front);
  A(test.uncovered.path&&test.uncovered.walk);A.equal(test.uncovered.value,'lightWood');
  A.equal(test.uncovered.x,test.dest.x);A.equal(test.uncovered.y,test.dest.y);
  const safeguards=await p.evaluate(()=>roadTest.safeguards());
  A(Object.values(safeguards).every(Boolean),JSON.stringify(safeguards));
  await p.reload({waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.roadTest);
  A.deepEqual(await p.evaluate(()=>roadTest.loaded()),{path:true,walk:false,value:'lightWood'});
  A.deepEqual(errors,[]);
  console.log(JSON.stringify({view:compact?'offline-launcher-mobile':'web-desktop',cases:matrix.cases,covered:test.covered,uncovered:test.uncovered,safeguards,errors}));
  await context.close();
 }
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
