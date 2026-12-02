const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),assert=require('node:assert/strict');
const files=['web-old.html','web-new.html','compact-old.html','compact-new.html'];
const hook=`;window.shopQA={
 case({tree,lv,fame,research,stock,rare,service}){
  const prior=STATE,rand=Math.random;
  try{
    STATE=initial(); ensureAdvanced(); ensureMaterials211();
    STATE.villageLv=tree; STATE.coins=5000000;STATE.fame=fame;
    STATE.research.market=research; STATE.reserveRareMaterials=false;
    STATE.materialStock211.fill(0);
    STATE.materialStock211[rare?11:0]=stock; STATE.stock=stock;
    STATE.shopStats211={sales:0,customers:0,units:0};
    STATE.vipOrder211={test:true};
    const beforeAid=ranchGrantStatus1256();
    const shop={id:1111,type:'shop',level:lv,staffUntil211:999,staffBonus211:service};
    const guest={name:'検証の旅人',x:4,y:6,rare211:rare};
    Math.random=()=>.41;
    const oldIncome=STATE.economy.income, oldXp=STATE.villageXp;
    checkoutGuest211(guest,shop);
    const after=STATE.coins;
    checkoutGuest211(guest,shop);
    if(after!==STATE.coins)throw Error('double checkout');
    const earned=after-5000000;
    if(earned!==STATE.economy.income-oldIncome||earned!==STATE.shopStats211.sales||earned!==(shop.sales211||0))throw Error('sale did not reconcile');
    return {earned,stock:STATE.stock,inventory:STATE.materialStock211,customers:STATE.shopStats211.customers,units:STATE.shopStats211.units,
      fame:STATE.fame,xp:STATE.villageXp-oldXp,aid:beforeAid,act:guest.act,saleScale:visitorSalesScale12662()};
  }finally{STATE=prior;Math.random=rand;}
 },
 seed(){
  STATE.speed=0;STATE.coins=5000000;STATE.villageLv=13;
  STATE.worldTreeLevel=13;STATE.buildings.find(b=>b.type==="worldtree").level=13;STATE.day=240; return save(true);
 },
 store(){return {cash:STATE.coins,tree:STATE.villageLv,day:STATE.day}}
};`;
const profile=(tree)=>[
 {label:'no stock',tree,lv:4,fame:450,research:2,stock:0,rare:false,service:0},
 {label:'low sale',tree,lv:4,fame:450,research:2,stock:2,rare:false,service:0},
 {label:'normal sale',tree,lv:Math.min(15,tree+2),fame:1500,research:4,stock:80,rare:false,service:.28},
 {label:'unusually high',tree,lv:tree+2,fame:3300,research:7,stock:80,rare:true,service:.55},
];
const samples=[1,3,4,6,9,10,11,12,13,14,15,20,29,30].flatMap(profile);
const shares=[100,82,68,55,45,42,40];
function price(g,tree){const share=shares[Math.min(6,Math.max(0,tree-9))];return tree<10||g<=180?g:180+Math.round((g-180)*share/100);}
(async()=>{
 const server=http.createServer((req,res)=>{const f=req.url.slice(1);if(!files.includes(f)){res.statusCode=404;return res.end()};let h=fs.readFileSync(f,'utf8');const i=h.lastIndexOf('})();');h=h.slice(0,i)+hook.replaceAll('STATE',f.startsWith('compact')?'Se':'state')+h.slice(i);res.setHeader('Content-Type','text/html; charset=utf-8');res.end(h)}).listen(0,'127.0.0.1');
 const browser=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 const errors=[], all={};
 try{
  for(const ed of ['web','compact']){
    const ctx=await browser.newContext(ed==='web'?{viewport:{width:390,height:844},isMobile:true,hasTouch:true}:{viewport:{width:1366,height:900}});
    const page=await ctx.newPage();page.on('pageerror',err=>{errors.push(err.message);console.error(err.message)});
    for(const role of ['old','new']){
      const name=ed+'-'+role;
      await page.goto('http://127.0.0.1:'+server.address().port+'/'+name+'.html',{waitUntil:'domcontentloaded'});
      await page.waitForFunction(()=>!!window.shopQA);
      if(role==='old')assert.equal(await page.evaluate(()=>shopQA.seed()),true);
      else assert.deepEqual(await page.evaluate(()=>shopQA.store()),{cash:5000000,tree:13,day:240});
      all[name]=await page.evaluate(a=>a.map(x=>shopQA.case(x)),samples);
    }
    for(let i=0;i<samples.length;i++){
     const {earned:old,...a}=all[ed+'-old'][i],{earned:next,...b}=all[ed+'-new'][i];
     assert.equal(next,price(old,samples[i].tree),JSON.stringify(samples[i]));
     assert.deepEqual(a,b);
    }
    await ctx.close();
  }
  assert.deepEqual(errors,[]);
  assert.deepEqual(all['web-new'],all['compact-new']);
  const report=samples.map((x,i)=>({...x,old:all['web-old'][i].earned,new:all['web-new'][i].earned,aid:all['web-new'][i].aid}));
  fs.writeFileSync('checked-results.json',JSON.stringify(report,null,2)+'\n');
  console.log(report.filter(x=>[9,10,13,15].includes(x.tree)).map(x=>[x.tree,x.label,x.old,x.new]));
  console.log('PASS',samples.length,'checkouts per edition before/after; exact balance/statistics, inventory, progression, grants, duplicate protection, existing 5M save.');
 } finally{await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
