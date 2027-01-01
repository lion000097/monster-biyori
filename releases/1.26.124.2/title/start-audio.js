(()=>{
'use strict';
const $=id=>document.getElementById(id),el=$('opening'),dialog=$('replace2911'),settings=$('music101');
const prefix='', saveKey='monster_biyori_guarded_save_v1',oldKey='monster_biyori_save_v1';
const langKey='monster_biyori_display_language_v1',volumeKey='monster_biyori_bgm_v1',seKey='monster_biyori_battle_se_v1';
const listeners=new AbortController(),on=(node,event,fn)=>node.addEventListener(event,fn,{signal:listeners.signal});
const get=key=>{try{return localStorage.getItem(prefix+key)}catch{return null}};
const pref=(key,value)=>{try{localStorage.setItem(prefix+key,value)}catch{}};
const parse=text=>{try{return JSON.parse(text)}catch{return null}};
const raw=()=>get(saveKey)??get(oldKey);
let lang=get(langKey)==='en'?'en':'ja',snapshot,save,opening=false,consent;
const tr=(ja,en)=>lang==='ja'?ja:en;
function sync(){
 snapshot=raw();save=parse(snapshot);
 const exists=snapshot!==null;
 const resumable=save?.version===1 && Number.isSafeInteger(save.day) && save.day>0 && Number.isInteger(save.hour) && save.hour>=0 && save.hour<24 &&
 ['buildings','monsters','staff'].every(n=>Array.isArray(save[n]))&&['ticks','coins','food','stock','magic','fame','speed'].every(n=>Number.isFinite(save[n])&&save[n]>=0);
 $('resume').disabled=!resumable;
 $('fresh').disabled=exists&&!resumable;
 $('resume').classList.toggle('primary',resumable);
 $('fresh').classList.toggle('primary',!exists);
 el.dataset.lit=String(resumable&&save.worldTreeLevel>=30&&save.adventure?.stage>75&&save.edoPass?.seen===true);
 if(!opening)$('status').textContent='';
 if(exists&&!resumable)$('status').textContent=tr('保存データを読めません。上書きを停止しました。','Cannot read this save. Overwriting is disabled.');
}
function write(){
 document.documentElement.lang=lang;
 $('opening').querySelector('h1 img').alt=tr('もんすたー日和','Monster Biyori');
 if($('edoMusicCredits'))$('edoMusicCredits').href='edo/music-credits.html?lang='+lang;
 document.title=tr('もんすたー日和','Monster Biyori')+' Ver.1.26.124.2';
 for(const [id,ja,en] of [['resume','つづきから','Continue'],['fresh','はじめから','New Game'],['options','設定','Settings']])$(id).querySelector('span').textContent=tr(ja,en);
 $('confirmTitle').textContent=tr('新しい牧場を始める？','Start a new ranch?');
 $('back').textContent=tr('やめる','Cancel');$('replace').textContent=tr('入れ替えて始める','Replace and start');
 $('musicTitle101').textContent=tr('設定','Settings');$('done101').textContent=tr('閉じる','Close');
 settings.querySelector('label').textContent=tr('BGM音量','Music volume');
 $('battleSe103').previousElementSibling.textContent=tr('戦闘の効果音','Battle sounds');
 $('musicEdit').textContent=tr('ループ版・音量調整・MP3変換','Loop, level adjusted, MP3 conversion');
 $('titleCredit').textContent=tr('タイトル曲','Title music');
 $('battleCredit').textContent=tr('戦闘の音楽','Battle music');
 $('battleCredit').nextElementSibling.textContent=tr('ユーフルカ','YouFulca');
 settings.querySelectorAll('.limits101 span').forEach((s,i)=>s.textContent=tr(['小','大'][i],['Min','Max'][i]));
 settings.querySelectorAll('[data-game-lang]').forEach(b=>b.setAttribute('aria-pressed',String(lang===b.dataset.gameLang)));
 soundUI();
}
let vol=40,previous=40,se=get(seKey)!=='off';
const mix=parse(get(volumeKey)),valid=n=>Number.isInteger(n)&&n>=0&&n<=100;
if(valid(mix?.level))vol=mix.level;
if(valid(mix?.previous)&&mix.previous)previous=mix.previous;
// PeriTune — Petite_Walk. Only fetch the loop when the device can play it.
const titleMute=$('titleMute'),titleMuteKey='monster_biyori_title_muted_v1';
let titleMuted=get(titleMuteKey)==='on';
const titleMusic=(()=>{
 const url=new URL('../../1.26.117/title/petite-walk.js',document.currentScript.src).href;
 let ctx,bus,track,pending=false,leaving=false,away=false;
 const active=()=>!away&&!document.hidden&&!leaving&&!titleMuted&&vol>0;
 function gain(seconds){
  if(!bus)return;
  const t=ctx.currentTime,p=bus.gain;
  if(p.cancelAndHoldAtTime)p.cancelAndHoldAtTime(t);
  else{const value=p.value;p.cancelScheduledValues(t);p.setValueAtTime(value,t)}
  // Match the average level of the existing spring BGM.
  p.linearRampToValueAtTime(active()?vol*.0034:0,t+seconds);
 }
 async function begin(){
  if(track||pending||!active()||ctx?.state!=='running')return;
  pending=true;
  const tag=document.createElement('script');
  try{
   const bytes=b=>Uint8Array.from(atob(b),c=>c.charCodeAt(0));
   const payload=await new Promise((ok,fail)=>{
    tag.async=true;tag.src=url;
    tag.onload=()=>tag.score?ok(tag.score):fail(Error('Missing title track'));
    tag.onerror=()=>fail(Error('Music unavailable'));
    document.head.append(tag);
   });
   if(leaving)return;
   const key=await crypto.subtle.importKey('raw',bytes('F94SnXTQxe6H0fJepOGxvSw8JLAXz2Ct2ayqZVk6qsY='),{name:'AES-GCM'},false,['decrypt']);
   const encoded=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes('kIi+oOQAFv77kbkq')},key,bytes(payload));
   if(leaving)return;
   const clip=await ctx.decodeAudioData(encoded);
   if(leaving)return;
   track=ctx.createBufferSource();track.buffer=clip;track.loop=true;
   // 106.560 s, excluding any MP3 decoder padding.
   track.loopStart=clip.duration>106.58?1105/32000:0;
   track.loopEnd=Math.min(clip.duration,track.loopStart+106.56);
   track.connect(bus);track.start(0,track.loopStart);
   gain(.38);
  }catch(e){if(!leaving)console.warn('Title BGM unavailable',e)}
  finally{tag.remove();delete tag.score;pending=false}
 }
 function ensure(){
  if(!ctx){
   const Audio=window.AudioContext||window.webkitAudioContext;
   if(!Audio)return;
   ctx=new Audio();bus=ctx.createGain();bus.gain.value=0;bus.connect(ctx.destination);
   on(ctx,'statechange',begin);
  }
  if(ctx.state!=='running')ctx.resume().catch(()=>{});
 }
 function play(){
  if(!active())return;
  try{ensure();begin()}catch{}
 }
 function hide(){
  if(leaving||!ctx)return;
  gain(0);ctx.suspend().catch(()=>{});
 }
 function show(){if(!leaving){gain(.16);play()}}
 on(document,'visibilitychange',()=>document.hidden?hide():show());
 on(window,'pagehide',()=>{away=true;hide()});
 on(window,'pageshow',()=>{away=false;show()});
 for(const event of ['pointerup','click','keydown'])on(document,event,e=>{
  if(e.isTrusted&&!e.target.closest?.('#resume,#fresh,#replace,#titleMute'))play()
 });
 requestAnimationFrame(play);
 return {
  mix(){gain(.045);play()},
  leave(){
   leaving=true;
   // Unlock on the menu gesture even when the town takes a few seconds to load.
   try{
    ensure();
    if(track){
     if(titleMuted||!vol)gain(0);
     else bus.gain.setTargetAtTime(vol*.0021,ctx.currentTime,.7);
    }
   }catch{}
   return ()=>{
    let readyAt=0;
    if(track){
     // Let the title play during loading. The town can draw straight away.
     const old=track;
     old.onended=()=>{old.disconnect();bus.disconnect()};
     gain(.26);
     readyAt=ctx.currentTime+.27;
     old.stop(readyAt);
     track=null;
    }else bus?.disconnect();
    return {context:ctx,readyAt};
   };
  },
  cancel(){if(bus)bus.disconnect()}
 };
})();

function soundUI(){
 const muted=titleMuted||!vol;
 titleMute.setAttribute('aria-pressed',String(muted));

 titleMute.title=!vol?tr('設定でBGM音量を変更','Adjust music volume in Settings'):
  muted?tr('タイトル曲の消音を解除','Unmute title music'):tr('タイトル曲を消音','Mute title music');
 titleMute.setAttribute('aria-label',titleMute.title);
 $('volume101').value=vol;$('percent101').textContent=vol+'%';
 $('mute101').textContent=vol?tr('消音','Mute'):tr('音を戻す','Unmute');
 $('battleSe103').setAttribute('aria-pressed',String(se));$('battleSe103').textContent=se?'ON':'OFF';
}
function set(v){if(vol)previous=vol;vol=v;pref(volumeKey,JSON.stringify({level:vol,previous}));soundUI();titleMusic.mix()}
on(titleMute,'click',()=>{
 if(opening)return;
 if(!vol){settings.showModal();$('volume101').focus();return}
 titleMuted=!titleMuted;
 pref(titleMuteKey,titleMuted?'on':'off');
 soundUI();titleMusic.mix();
});
on($('volume101'),'input',e=>set(+e.target.value));
on($('mute101'),'click',()=>set(vol?0:previous));
on($('battleSe103'),'click',()=>{se=!se;pref(seKey,se?'on':'off');soundUI()});
for(const b of settings.querySelectorAll('[data-game-lang]'))on(b,'click',()=>{lang=b.dataset.gameLang;pref(langKey,lang);write()});
on($('options'),'click',()=>{soundUI();settings.showModal()});
on($('done101'),'click',()=>settings.close());
on(document,'visibilitychange',()=>{if(!document.hidden&&!opening){sync();soundUI()}});
on(window,'storage',e=>{if(!opening&&(!e.key||[prefix+saveKey,prefix+oldKey].includes(e.key)))sync()});
on(window,'pageshow',()=>{if(!opening)sync()});
on($('back'),'click',()=>dialog.close());
on($('fresh'),'click',()=>{
 if(opening)return;
 sync();if($('fresh').disabled)return;
 if(snapshot===null)return launch(true);
 consent=snapshot;
 const day=save.day;
 dialog.querySelector('p').textContent=save.edoPass?.seen?tr(day+'日目の牧場と妖怪宿場町を「復元前」に退避し、新しい牧場に入れ替えます。今の「復元前」のデータは更新されます。','This replaces your day '+day+' ranch and Yokai Town. Both will be saved in the recovery slot, replacing its previous contents.'):tr(day+'日目の牧場を「復元前」に退避し、新しい牧場に入れ替えます。今の「復元前」のデータは更新されます。','Your day '+day+' ranch will replace the current recovery backup. Start a new ranch?');
 dialog.showModal();
});
on($('replace'),'click',()=>{dialog.close();if(consent!==raw()){sync();return}launch(true)});
on($('resume'),'click',()=>{sync();if(!$('resume').disabled)launch(false)});
function loadJS(src){
 return new Promise((ok,fail)=>{
  const s=document.createElement('script');
  s.async=false;s.src=src;s.onload=ok;s.onerror=fail;document.head.append(s)
 })
}
async function launch(fresh){
 if(opening)return;
 opening=true;const takeAudio=titleMusic.leave();el.setAttribute('aria-busy','true');el.querySelector('nav').inert=true;
 $('status').textContent=tr('街をひらいています…','Opening your town…');
 const expected=snapshot,locale='./releases/1.26.124.2/locale.js',game='releases/1.26.124.2/town.js';
 const fail=e=>{
  titleMusic.cancel();console.error('Opening cancelled',e);
  if(!el.isConnected)return;
  el.removeAttribute('aria-busy');
  const status=$('status');
  status.textContent=tr('開始できませんでした。ここを押して再読み込みしてください。','Could not start. Press here to reload.');
  status.onclick=()=>location.reload();
  status.tabIndex=0;status.setAttribute('role','button');
  status.onkeydown=e=>{if(e.key==='Enter'||e.key===' ')location.reload()};
 };
 try{
  for(const src of [locale,game]){
   const l=document.createElement('link');l.rel='preload';l.as='script';l.href=src;document.head.append(l);
  }
  const [[styles,markup],...art]=await Promise.all(["town.json", "art-39dacb6b53564d7d.json", "art-48af2e74c7629435.json", "art-2bb5e3ae580ad337.json", "art-91172c7c7bb00e97.json", "art-10d0ebc47a5ebc63.json", "art-1eeecd62d7d6a8fb.json"].map(async path=>{
   const r=await fetch((path==='town.json'?'releases/1.26.117/':'releases/1.26.116/')+path);
   if(!r.ok)throw Error('Town unavailable');
   return r.json();
  }));
  if(fresh&&expected!==raw()||!fresh&&raw()===null)throw Error('Save changed');
  listeners.abort();settings.remove();
  document.head.insertAdjacentHTML('beforeend',styles);
  document.body.insertAdjacentHTML('afterbegin',markup.replace('Ver.1.26.117</footer>','Ver.1.26.124.2</footer>'));
  window.start116={fresh,expected,fail,takeAudio,assets:art.flat(),ready(){
   stop();el.remove();document.documentElement.classList.remove('start');
   $('openingStyles').remove();$('openingCSS').remove();
   delete window.start116;
  }};
  await loadJS(locale);
  if(!window.BiyoriLocale)throw Error('Locale unavailable');
  await loadJS(game);
 }catch(e){fail(e)}
}
sync();write();const stop=titleWalk(()=>el.dataset.lit==='true');
})();
