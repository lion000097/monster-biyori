const {chromium}=require('/opt/codex/cua_node/lib/node_modules/playwright'),fs=require('fs'),assert=require('node:assert/strict'),path=require('path');
const hook='claimSave12556();\nconst didLoad=';
const probe=`window.qaIcons=()=>{
 const m=makeMonster(12001,shirogaoKind,10,7); m.shiny=true;m.lv=10;m.path=[[11,7]];
 const c=makeStaff(12002,'keeper',11,7);c.path=[[12,7]];
 const original=ctx.fillText;let rows=[];
 ctx.fillText=(s,...rest)=>{rows.push(s);return original.call(ctx,s,...rest)};
 try{
  const draw=(o,monster)=>{rows=[];drawMapActor(o,monster,performance.now());return rows.slice()};
  const moving=draw(m,true),role=draw(c,false);
  m.path=[];const stopped=draw(m,true);
  c.jobTask212={id:-5,job:'keeper',remaining:1,duration:2};
  const working=draw(c,false);
  const a=spriteMonsterHD(shirogaoKind,false).toDataURL(),b=spriteMonsterHD(shirogaoKind,true).toDataURL();
  return {version:GAME_APP_VERSION,moving,stopped,role,working,job:JOBS.keeper.icon,shinyDistinct:a!==b,shinyArt:b};
 } finally{ctx.fillText=original}
};\n`;
(async()=>{const b=await chromium.launch({executablePath:path.resolve('mb-73-save/chromium'),args:['--no-sandbox']});try{
for(const width of [1200,390]){
 const p=await b.newPage({viewport:{width,height:900}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',r=>{
  const u=new URL(r.request().url()), f=u.pathname==='/old'?'base':u.pathname==='/new'?'candidate':null;
  return f?r.fulfill({contentType:'text/html; charset=utf-8',body:fs.readFileSync(path.join(__dirname,f,'game.html'),'utf8').replace(hook,()=>probe+hook)}):r.abort();
 });
 const get=async which=>{await p.goto('http://localhost:9027/'+which);await p.waitForFunction(()=>!!window.qaIcons);return p.evaluate(()=>window.qaIcons());};
 const old=await get('old'),cur=await get('new');
 for(const k of ['moving','stopped']){
  assert(old[k].includes('★ RARE'));assert(!cur[k].includes('★ RARE'));assert(cur[k].includes('✦'));
 }
 assert(old.role.includes(old.job));assert(!cur.role.includes(cur.job));assert(cur.working.includes(cur.job));
 assert(cur.shinyDistinct&&old.shinyArt===cur.shinyArt);
 assert.equal(cur.version,'1.25.99');assert.deepEqual(errors,[]);
 console.log(width,'rare tag & corner job gone; shiny art, level star and active work bubble unchanged');
 await p.close();
}
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
