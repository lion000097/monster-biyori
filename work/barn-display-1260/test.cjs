const {chromium}=require('/opt/codex/cua_node/lib/node_modules/playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const compact=process.argv.includes('--compact');
const hook='claimSave12556();\nconst didLoad=';
const bridge=`window.barnQa={
 ready(){return townMotionSpecies.has('wild_花びらアゲハ');},
 setup(count){
  state.starterGuide='done';state.speed=0;state.worldTreeLevel=state.villageLv=1;
  const parts=[{id:1234,kind:shirogaoKind,lv:2,shiny:true,name:'個体テスト',favorite138:true,equipment:{},iv:{hp:100,attack:77,defense:45},x:10,y:7,path:[]}];
  state.restingMonsters=Array.from({length:count},(_,i)=>({...makeMonster(5000+i,shirogaoKind,10,7),name:'預け済み'+i}));
  state.monsters=parts;state.party=[];
  save(true);openBarn();
  const button=document.querySelector('[data-barn-action=deposit]');
  return {max:monsterLimit(),enabled:!!button&&!button.disabled};
 },
 status(){return {version:GAME_APP_VERSION,count:state.restingMonsters.length,field:state.monsters.length,lv:state.worldTreeLevel,m:state.restingMonsters.find(o=>o.id===1234),valid:validBarnRoster(state)}},
 tryWithdraw(){
  state.monsters=Array.from({length:monsterLimit()},(_,i)=>makeMonster(9000+i,shirogaoKind,10,7));
  return transferBarn(null,1234).ok;
 },
 insects(){
  const names=['振り子グモ','花びらアゲハ','炭火ガ','しろガオ'];state.speed=1;state.hour=17;state.starterGuide='done';
  const original=ctx.strokeRect, originalText=ctx.fillText;
  const capture=document.createElement('canvas');capture.width=400;capture.height=150;const cg=capture.getContext('2d');cg.fillStyle='#c1d5cf';cg.fillRect(0,0,400,150);
  const result=names.map((n,i)=>{
    const kind=SPECIES.findIndex(m=>m.name===n);
    if(kind<0)throw Error(n);
    const o=makeMonster(17000+i,kind,10,7);o.lv=26;o.phase213='play';
    const asset=townMotionAsset(o);
    if(!asset)throw Error(n+' missing motion');
    const pose=townMotionPose(o);
    const pics=[];
    for(const shiny of [false,true]){
      o.shiny=shiny;
      for(let f=0;f<4;f++)for(let frame=0;frame<3;frame++){
        pose.facing=f;pose.frame=frame;
        const a=townMotionArt(o,asset),pixels=a.getContext('2d').getImageData(0,0,a.width,a.height).data;
        pics.push(Array.from(pixels).filter((v,j)=>j%4===3&&v!==0).length);
      }
    }
    o.shiny=false;pose.facing=0;pose.frame=0;selectedMonster=o.id;
    let boxes=0;const text=[];
    ctx.strokeRect=(...a)=>{boxes++;return original.call(ctx,...a)};
    ctx.fillText=(s,...a)=>{text.push(s);return originalText.call(ctx,s,...a)};
    try{
      ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,canvas.width,canvas.height);
      const p=projectGround(o.x+.5,o.y+.5);
      ctx.translate(65-p.x,125-p.y);
      drawMapActor(o,true,performance.now());
      cg.drawImage(canvas,25,57,80,76,i*100+10,20,80,76);
    }finally{ctx.restore();ctx.strokeRect=original;ctx.fillText=originalText}
    return {n,boxes,text,pics};
  });
  selectedMonster=null;state.speed=0;
  return {result,png:capture.toDataURL().split(',')[1]};
 }
};\n`;
(async()=>{const b=await chromium.launch({executablePath:path.resolve('mb-73-save/chromium'),args:['--no-sandbox']});try{
for(const width of [1200,390]){
 const p=await b.newPage({viewport:{width,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 if(compact)await p.addInitScript(([needle,code])=>{
  const old=Document.prototype.write;Document.prototype.write=function(...args){
   if(location.pathname==='/new'&&typeof args[0]==='string')args[0]=args[0].replace(needle,()=>code+needle);
   return old.apply(this,args);
  };
 },[hook,bridge]);
 await p.route('**/*',r=>{
   const u=new URL(r.request().url());
   const name=u.pathname.split('/').at(-1);
   if(compact&&['citizen-walk-1.25.98.js','town-motion-1.25.96.js','stage-art-1.25.90.js'].includes(name))
    return r.fulfill({contentType:'application/javascript',path:path.join(__dirname,'out/releases/1.26.0',name)});
   const f=u.pathname==='/old'?'mb-map-icons/live-game.html':u.pathname==='/new'?compact?'mb-barn-display/out/releases/1.26.0/launcher-game.html':'mb-barn-display/out/game.html':null;
   return f?r.fulfill({contentType:'text/html; charset=utf-8',body:fs.readFileSync(f,'utf8').replace(hook,()=>bridge+hook)}):r.abort();});
 const goto=async kind=>{await p.goto('http://localhost:9790/'+kind);await p.waitForFunction(()=>!!window.barnQa);};
 await goto('old');const before=await p.evaluate(()=>barnQa.insects());
 await goto('new');
 if(compact)await p.waitForFunction(()=>barnQa.ready(),null,{timeout:15000});
 const after=await p.evaluate(()=>barnQa.insects());
 for(let i=0;i<3;i++){
  const a=before.result[i],c=after.result[i];
  assert.equal(a.boxes,1);assert.equal(c.boxes,0);
  assert(!c.text.includes('✦✦')&&!c.text.includes('🎾'));assert(c.pics.every((x,j)=>x>0&&x<a.pics[j]&&x>=a.pics[j]*.50));
 }
 assert.deepEqual(after.result[3].pics,before.result[3].pics);assert.equal(after.result[3].boxes,1);
 if(width===1200)for(const [n,q] of [['before',before],['after',after]])fs.writeFileSync('mb-barn-display/'+n+'.png',Buffer.from(q.png,'base64'));
 const setup=await p.evaluate(()=>barnQa.setup(120));assert(setup.enabled);
 await p.locator('[data-barn-action=deposit]').first().click();
 const post=await p.evaluate(()=>barnQa.status());assert.equal(post.version,'1.26.0');assert.equal(post.count,121);assert.equal(post.field,0);assert(post.valid&&post.m.shiny&&post.m.favorite138);
 await p.locator('[data-barn-side=rest]').click();assert.match(await p.locator('[data-barn-side=rest]').innerText(),/121匹（上限なし）/);
 await p.reload();await p.waitForFunction(()=>!!window.barnQa);
 const restored=await p.evaluate(()=>barnQa.status());assert.equal(restored.count,121);assert.equal(restored.m.name,'個体テスト');assert.deepEqual(restored.m.iv,post.m.iv);
 assert.equal(await p.evaluate(()=>barnQa.tryWithdraw()),false);
 assert.deepEqual(errs,[]);console.log(width,'121 at Lv1; save/reload and active cap; 3 insects across all 24 frames');
 await p.close();
}
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
