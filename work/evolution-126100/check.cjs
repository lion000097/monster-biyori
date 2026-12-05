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
 if(exportPrevious){assert(game.includes("GAME_APP_VERSION='1.26.99'"));fs.writeFileSync(exportPrevious,game);return;}
 for(const js of scripts(game))if(js.trim())new vm.Script(js);
 assert.equal(game.split('rareDiscovery.playGuardian(m);').length,4);
 for(const part of ['function playGuardian(m)','guardianEvolution100','進化演出を見る','data-guardian-replay','if(!detail?.replay','function prepareCrown(s)','function preparePalace(s)','if(debut)state.yuguruDebut='])assert(game.includes(part),part);
 const sylva=game.slice(game.indexOf("function startCrown("),game.indexOf("function finishCrown("));
 assert(sylva.includes("if(!repeat)belowTown86.follow(b);")&&!sylva.includes("mobileMenu12521"));
 for(const x of ["GAME_APP_VERSION='1.26.100'",'const inlineRaid=live&&journalLoop(b);',"q('.crown-live').hidden=!inlineRaid;",'function startRaidScene98(b,progress)','if(!journalLoop(b))beginBossJournal(b);','const raid=!!b?.raid;', "S.b.raid==='yuguru'?'ユグル　戦闘を見る'",'m.index===yuguruEnemy?enemy17(m.index)','function eggBadge97','function eggSprite97','function eggKey97','eggSprite97(item.shells','eggshell(s.id)','guardian-egg97','const shellsByKind97','incubator97' ,"SAVE_KEY='monster_biyori_guarded_save_v1'",'loopClear?null:',"name:'レガルの蒼角'","name:'宮殿の星冠'","name:'樹冠の守護獣・シルヴァ'",'restoreGuardianDrops96();','paintRaidRelics96(panel);','function canEvolveRegal','function rollCrownDrops','function rollYuguruDrops'])assert(game.includes(x),x);
 for(const x of ['window.pages100','biyori.evolution100','openDetails','window.pages99','biyori.sylva99','copyCrownView(g.canvas)','window.pages98','biyori.raid98','pointer98','!repeat&&!p.seenIntro','!repeat&&!p.clears&&!p.seenIntro','biyori.eggs97','exampleTown','window.pages97','data-game=','window.qa96','exampleTown','biyori.loot96','確認用セーブ','開発用牧場'])assert(!game.includes(x),x);
 console.log('PASS: launcher and browser load approved gameplay',expected);
})().catch(e=>{console.error(e);process.exitCode=1});
