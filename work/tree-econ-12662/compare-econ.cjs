const fs=require('node:fs'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const key='if(document.hidden)backgroundVisibility12651();';
const hookFor=source=>{
 const compact=source.includes('const s_$43=ma,'),s=compact?'Se':'state',m=compact?'Ai':'MATERIALS211';
 return `window.econQA=(level,seed)=>{
  const save=structuredClone(${s}),s=${s};
  document.querySelectorAll('dialog[open]').forEach(d=>d.close());
  s.villageLv=level;s.coins=600;s.fame=125;s.food=300;s.stock=0;s.ticks=50;
  s.materialStock211=${m}.map((_,i)=>i===0?500:0);
  s.shopStats211={sales:0,customers:11,units:0};
  s.economy.income=0;s.economy.ordersDone=0;s.log=[];s.visitorNoted=0;
  const shop={id:900,type:'shop',level:3,w:2,h:2,x:3,y:4,facing:0};
  const cafe={id:901,type:'cafe',level:3,w:2,h:2,x:6,y:4,facing:0};
  s.buildings=level>=4?[shop,cafe]:[shop];s.guests=[];
  const standard={
   construction:constructionCost('home'),upgrade:costUpgrade(shop),
   grant:ranchGrantStatus1256(),order:currentMarketOrder(),legacyMultiplier:shopPriceMultiplier(3),
   cafeCap:guestCountMax()
  };
  let random=seed>>>0;
  const rng=Math.random;Math.random=()=>{random=(1664525*random+1013904223)>>>0;return random/4294967296};
  const actual=[0,0,0];let shopReceipts=0,walkReceipts=0,cafeReceipts=0;
  try{
   for(let day=0;day<7;day++){
    s.day=1+day;s.hour=12;
    for(let i=0;i<6;i++){
     const g={name:'検証旅人',x:4,y:4,life:20,rare211:i===4};
     const start=s.coins;checkoutGuest211(g,shop);shopReceipts+=s.coins-start;
     actual[0]+=Number(g.checkedOut211);actual[1]+=s.shopStats211.units;
    }
    for(let i=0;i<2;i++){
     const power=townServicePower('cafe'),start=s.coins;
     const add=typeof cafeVisitorBase12662==='function'?cafeVisitorBase12662(power):power*8;
     const spend=Math.round((7+add)*seasonInfo().guest*weatherInfo().guest*researchMultiplier('guest'));
     arriveTourist211({name:'観光客',x:3,y:3,spent:spend,life:20});
     walkReceipts+=spend;cafeReceipts+=s.coins-start-spend;actual[2]++;
    }
   }
   return {standard,actual,shopReceipts,walkReceipts,cafeReceipts,income:s.economy.income,food:s.food,stock:s.stock,units:s.shopStats211.units,fame:s.fame};
  }finally{Math.random=rng;${s}=save;}
 };`;
};
const args=process.argv.slice(2);
(async()=>{
 const inputs=args.map(f=>{const s=fs.readFileSync(f,'utf8');assert.equal(s.split(key).length,2);return s.replaceAll('requestAnimationFrame(animate)','0').replace(key,hookFor(s)+key)});
 const server=http.createServer((q,r)=>{r.setHeader('Content-Type','text/html; charset=utf-8');r.end(inputs[Number(q.url.slice(1))])});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const br=await chromium.launch({executablePath:'/tmp/mb-chrome/chrome-headless-shell-linux64/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
 const results=[];
 for(let i=0;i<inputs.length;i++){
  const p=await br.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('http://127.0.0.1:'+server.address().port+'/'+i,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.econQA);
  const data=await p.evaluate(()=>[1,2,3,4,6,10,20,30].map(l=>[17,123,2026].map(seed=>econQA(l,seed))));results.push(data);
  assert.deepEqual(errs,[]);await p.close();
 }
 for(let pair=0;pair<results.length;pair+=2){
  for(const [i,lv] of [1,2,3,4,6,10,20,30].entries()){
   const rows=results[pair][i],newRows=results[pair+1][i];
   for(let j=0;j<rows.length;j++){
     const a=rows[j],b=newRows[j];
     assert.deepEqual(b.standard,a.standard);assert.deepEqual(b.actual,a.actual);
     for(const k of ['food','stock','units','fame'])assert.equal(b[k],a[k]);
     if(lv<=3)assert.deepEqual(b,a);
     else{
       assert.ok(a.shopReceipts>0&&b.shopReceipts>0&&b.shopReceipts/a.shopReceipts>=.88&&b.shopReceipts/a.shopReceipts<=.92,JSON.stringify({a,b}));
       assert.ok(b.income<a.income&&b.cafeReceipts<a.cafeReceipts&&b.walkReceipts<a.walkReceipts,JSON.stringify({a,b}));
     }
   }
   const a=rows[0],b=newRows[0];console.log(args[pair+1],`Lv${lv}`,a.income+'G -> '+b.income+'G',a.shopReceipts+'G -> '+b.shopReceipts+'G at shop',`(${b.units} units, same fees, aid, and fame)`);
  }
 }
 }finally{await br.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
