// Exercise the actual launcher in a VM with the verified distribution bank.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const [shell,bank,expected,exportPrevious]=process.argv.slice(2);
const html=fs.readFileSync(shell,'utf8'), script=fs.readFileSync(bank,'utf8');
const ctx={TextDecoder,TextEncoder,atob,crypto:crypto.webcrypto,location:{protocol:'file:'}};
let launch,game,opened=false;
ctx.window=ctx;
ctx.addEventListener=(event,f)=>{if(event==='DOMContentLoaded')launch=f};
ctx.document={body:{},createElement(){return {remove(){}}},head:{append(el){
 assert.equal(el.src,'town-unlocks-1.26.94.js');
 ctx.biyoriTownArt35=JSON.parse(script.slice(script.indexOf('=')+1,-2));
 el.onload();
}},open(){opened=true},write(s){game=s},close(){}};
vm.createContext(ctx);
const scripts=s=>Array.from(s.matchAll(/<script(?:\s[^>]+)?>([\s\S]*?)<\/script>/gi),m=>m[1]);
for(const js of scripts(html))vm.runInContext(js,ctx);
(async()=>{
 await launch();
 assert(opened&&game,ctx.document.body.textContent);
 assert.equal(crypto.createHash('sha256').update(game).digest('hex'),expected);
 for(const js of scripts(game))if(js.trim())new vm.Script(js);
 assert(game.includes("SAVE_KEY='monster_biyori_guarded_save_v1'")&&game.includes('function playGuardian(m)'));
 assert(game.includes("GAME_APP_VERSION='1.26.102'"));
 for(const part of ['seasonalMusic101.refresh()', 'monster_biyori_bgm_v1', '芽吹きのワルツ', '木陰のラムネ', '木の実のマルシェ', '雪あかりの窓'])assert(game.includes(part),part);
 console.log('Verified the game and four built-in tracks',expected);
})().catch(e=>{console.error(e);process.exitCode=1});
