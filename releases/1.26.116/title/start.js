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
 document.title=tr('もんすたー日和','Monster Biyori')+' Ver.1.26.116';
 for(const [id,ja,en] of [['resume','つづきから','Continue'],['fresh','はじめから','New Game'],['options','設定','Settings']])$(id).querySelector('span').textContent=tr(ja,en);
 $('confirmTitle').textContent=tr('新しい牧場を始める？','Start a new ranch?');
 $('back').textContent=tr('やめる','Cancel');$('replace').textContent=tr('入れ替えて始める','Replace and start');
 $('musicTitle101').textContent=tr('設定','Settings');$('done101').textContent=tr('閉じる','Close');
 settings.querySelector('label').textContent=tr('BGM音量','Music volume');
 $('battleSe103').previousElementSibling.textContent=tr('戦闘の効果音','Battle sounds');
 settings.querySelector('.help').firstChild.data=tr('戦闘の音楽：','Battle music by ');
 settings.querySelector('.help a').textContent=tr('ユーフルカ','YouFulca');
 settings.querySelectorAll('.limits101 span').forEach((s,i)=>s.textContent=tr(['小','大'][i],['Min','Max'][i]));
 settings.querySelectorAll('[data-game-lang]').forEach(b=>b.setAttribute('aria-pressed',String(lang===b.dataset.gameLang)));
 soundUI();
}
const audio=new Audio(),tracks=window.titleTracks;
let selected=-1,vol=40,previous=40,se=get(seKey)!=='off';
const mix=parse(get(volumeKey)),valid=n=>Number.isInteger(n)&&n>=0&&n<=100;
if(valid(mix?.level))vol=mix.level;
if(valid(mix?.previous)&&mix.previous)previous=mix.previous;
const pick=$('pick101');
function soundUI(){
 $('volume101').value=vol;$('percent101').textContent=vol+'%';audio.volume=vol/100;
 $('mute101').textContent=vol?tr('消音','Mute'):tr('音を戻す','Unmute');
 $('battleSe103').setAttribute('aria-pressed',String(se));$('battleSe103').textContent=se?'ON':'OFF';
 $('status101').textContent=!vol?tr('消音中','Muted'):selected<0?tr('停止中','Stopped'):tr('試聴中','Preview');
 $('tune101').textContent=selected<0?'':tracks[selected][lang];
 $('hint101').textContent=tr('季節を選ぶと試聴できるよ','Choose a season to preview its music.');
 pick.setAttribute('aria-label',tr('季節の曲を試聴','Preview seasonal music'));
 [...pick.children].forEach((b,i)=>{b.textContent=tr(['春','夏','秋','冬'][i],['Spring','Summer','Fall','Winter'][i]);b.setAttribute('aria-pressed',String(i===selected))});
}
function set(v){if(vol)previous=vol;vol=v;pref(volumeKey,JSON.stringify({level:vol,previous}));soundUI()}
function silent(){audio.pause();audio.removeAttribute('src');selected=-1}
for(let i=0;i<4;i++){
 const b=document.createElement('button');b.className='button';pick.append(b);
 on(b,'click',()=>{
  if(i===selected)silent();
  else{selected=i;audio.src=["releases/1.26.115/web-core/9e7b780b887e8f54b55df8e1.mp3", "releases/1.26.115/web-core/b394109550018da60f4dad72.mp3", "releases/1.26.115/web-core/15c9f0c14a9bd593d375cc21.mp3", "releases/1.26.115/web-core/a057f8c7f6d6c580fda6afe4.mp3"][i];audio.loop=true;audio.play().catch(()=>{if(selected===i)$('status101').textContent=tr('再生できません','Audio unavailable')})}
  soundUI()
 })
}
on($('volume101'),'input',e=>set(+e.target.value));
on($('mute101'),'click',()=>set(vol?0:previous));
on($('battleSe103'),'click',()=>{se=!se;pref(seKey,se?'on':'off');soundUI()});
for(const b of settings.querySelectorAll('[data-game-lang]'))on(b,'click',()=>{lang=b.dataset.gameLang;pref(langKey,lang);write()});
on($('options'),'click',()=>{soundUI();settings.showModal()});
on($('done101'),'click',()=>settings.close());
on(settings,'close',()=>{silent();soundUI()});
on(document,'visibilitychange',()=>{if(document.hidden)silent();else if(!opening){sync();soundUI()}});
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
 opening=true;el.setAttribute('aria-busy','true');el.querySelector('nav').inert=true;
 $('status').textContent=tr('街をひらいています…','Opening your town…');
 const expected=snapshot,locale='./releases/1.26.115/web-core/86ffbc659d62d297d40e61aa.js',game='releases/1.26.116/town.js';
 const fail=e=>{
  console.error('Opening cancelled',e);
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
   const r=await fetch('releases/1.26.116/'+path);
   if(!r.ok)throw Error('Town unavailable');
   return r.json();
  }));
  if(fresh&&expected!==raw()||!fresh&&raw()===null)throw Error('Save changed');
  listeners.abort();silent();settings.remove();
  document.head.insertAdjacentHTML('beforeend',styles);
  document.body.insertAdjacentHTML('afterbegin',markup);
  window.start116={fresh,expected,fail,assets:art.flat(),ready(){
   stop();el.remove();document.documentElement.classList.remove('start');
   $('openingStyles').remove();$('openingCSS').remove();
   delete window.start116;delete window.titleTracks;
  }};
  await loadJS(locale);
  if(!window.BiyoriLocale)throw Error('Locale unavailable');
  await loadJS(game);
 }catch(e){fail(e)}
}
sync();write();const stop=titleWalk(()=>el.dataset.lit==='true');
})();
