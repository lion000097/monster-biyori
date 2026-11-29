const {chromium}=require('/opt/codex/cua_node/lib/node_modules/playwright'),fs=require('fs'),assert=require('node:assert/strict');
(async()=>{
const br=await chromium.launch({executablePath:'/tmp/mb-ref14/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});
try {
 const page=await br.newPage(),errors=[]; page.on('pageerror',e=>errors.push(e.message));
 const l=process.argv.includes('--launcher');
 const base=fs.readFileSync(l?'next-lsrc.html':'served-web.html','utf8'),next=fs.readFileSync(l?'next20-lsrc.html':'next20-web.html','utf8');
 const marker=l?'claimSave12556();const Tu=load();':'claimSave12556();\nconst didLoad=load();';
 assert(base.includes(marker)&&next.includes(marker));
 let probe=`window.followQA=(lv,counts,exists)=>{
  const types=['cafe','shop','clinic','gallery212'];
  if(!exists){
   state.villageLv=state.worldTreeLevel=lv;state.speed=0;state.coins=10000000;state.fame=100;state.hour=11;
   state.buildings=state.buildings.filter(b=>!types.includes(b.type));
   for(let t=0;t<types.length;t++)for(let i=0;i<counts[t];i++)state.buildings.push({id:state.nextId++,type:types[t],x:3+i*4,y:17+t*4,facing:0,level:6});
  }
  const find=t=>state.buildings.filter(b=>b.type===t);
  const cafe=typeof townServicePower==='function'?townServicePower('cafe'):buildingLevel('cafe');
  const clinic=typeof townServicePower==='function'?townServicePower('clinic'):buildingLevel('clinic');
  const gallery=typeof townServicePower==='function'?townServicePower('gallery212'):buildingLevel('gallery212');
  const prices=types.map(type=>costUpgrade({type,level:6}));
  const data={
   ids:types.map(t=>find(t).map(b=>b.id)),
   cap:types.map(t=>facilityCountCap193(t,state.villageLv)),prices,
   performance:[guestCountMax(),cafe,cafe*4,clinic*.32,clinic*.35,clinic*.08,gallery*.010],
   allowed:Array.from({length:29},(_,i)=>i+2).every(l=>treeRequirements193(l).every(r=>!types.includes(r.type)||r.count<=facilityCountCap193(r.type,l-1))),
   initial:{units:0}
  };
  if(find('shop').length){
   let shop=find('shop')[0];state.materialStock211=MATERIALS211.map((_,i)=>i===0?500:0);state.shopStats211={sales:0,customers:20,units:0};
   const oldRandom=Math.random;Math.random=()=>.42;
   try{checkoutGuest211({name:'確認',x:0,y:0},shop);}finally{Math.random=oldRandom;}
   data.sale=[state.shopStats211.units,state.shopStats211.sales];
   const shops=find('shop');
   if(shops.length===5&&typeof destinationShop==='function'&&lv>=20){state.guests=[{shopId200:shop.id,phase212:'queue'}];data.avoidsBusy=destinationShop(shops).id!==shop.id;}
  }
  state.guests=[];save(true);
  return data;
 };`;
 if(l){const terms={state:'Se',MATERIALS211:'Ai'};probe=probe.replace(/\b(state|MATERIALS211)\b/g,k=>terms[k]);}
 let source=base;
 await page.route('**/*',r=>r.request().url()==='https://ranch.test/game.html'?r.fulfill({contentType:'text/html',body:source.replace(marker,probe+marker)}):r.abort());
 const open=async(first=false)=>{if(first)await page.goto('https://ranch.test/game.html');else await page.reload();await page.waitForFunction(()=>typeof followQA==='function');const s=page.locator('#ranchGuideDialog[open] [data-guide-stop]');if(await s.isVisible())await s.click();};
 await open(true);
 const baseline=await page.evaluate(()=>followQA(30,[9,10,7,3]));
 const earlyBase=await page.evaluate(()=>followQA(5,[1,1,0,0]));
 const inherited=await page.evaluate(()=>followQA(30,[9,10,7,3]));
 source=next;await open();
 const legacy=await page.evaluate(()=>followQA(30,[],true));assert.deepEqual(legacy.ids,inherited.ids);
 assert.deepEqual(legacy.performance,baseline.performance);
 assert.deepEqual(legacy.prices,baseline.prices);
 const compact=await page.evaluate(()=>followQA(30,[3,5,2,2]));
 assert.deepEqual(compact.cap,[3,5,2,2]);assert(compact.allowed);
 assert.deepEqual(compact.performance,baseline.performance);assert.deepEqual(compact.sale,baseline.sale);assert(compact.avoidsBusy);
 assert.deepEqual(compact.prices,baseline.prices.map((v,i)=>Math.round(v*[3,2,3.5,1.5][i])));
 const early=await page.evaluate(()=>followQA(5,[1,1,0,0]));
 assert.deepEqual(early.performance,earlyBase.performance);assert.deepEqual(early.sale,earlyBase.sale);assert.deepEqual(early.prices,earlyBase.prices);
 assert.deepEqual(errors,[]);
 console.log({old:baseline.cap,new:compact.cap,performance:compact.performance,sale:compact.sale,before:baseline.prices,after:compact.prices});
 console.log('PASS');
}finally{await br.close()}
})().catch(e=>{console.error(e);process.exit(1)});
