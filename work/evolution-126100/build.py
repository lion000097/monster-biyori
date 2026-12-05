"""Update the two guardians' explicit evolution and replay actions in the 1.26.99 game."""
from hashlib import sha256
from pathlib import Path
import sys
base=Path(sys.argv[1]).read_bytes()
assert sha256(base).hexdigest()=='0dbdba4549b841fb5ded0fa367d4a7e118eba4f7a82082bdd9d53d970d97e026'
s=base.decode()
def edit(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:80],s.count(a))
 s=s.replace(a,b)
edit('1.26.99','1.26.100',3)
edit('#rareDiscoveryCard[data-kind=evolution]{',"""#guardianEvolution100{
  position:fixed;inset:0;display:grid;place-content:center;justify-items:center;
  grid-template-columns:100%;gap:12px;z-index:10;background:rgba(12,22,35,.72);
  touch-action:manipulation;
}
#guardianEvolution100 #rareDiscoveryStage[data-kind=evolution]{
  position:relative;left:auto;top:auto;transform:none;z-index:1;
  width:min(548px,calc(100% - 20px),106vh);
  width:min(548px,calc(100% - 20px),106dvh,calc(165dvh - 188px));
}
#guardianEvolution100 button{
  min-height:42px;min-width:108px;padding:7px 18px;border-radius:9px;border:1px solid #edcf8b;
  background:#142638;color:#fff2ce;font:700 15px/1.25 inherit;cursor:pointer;
}
#guardianEvolution100 button:focus-visible{outline:3px solid #fff;outline-offset:3px}
#rareDiscoveryCard[data-kind=evolution]{""".replace('font:700 15px/1.25 inherit','font-family:inherit;font-size:15px;font-weight:700;line-height:1.25'))
for k,adult in [('crown','樹冠の守護獣・シルヴァ'),('regal','蒼冠の宮殿守・レガル')]:
 start=s.index(' if(m.kind==='+k+"Kind)return '<section class=\"talent-card\"><strong>"+adult)
 edit(s[start:s.index('\n',start)]," if(m.kind==="+k+"Kind)return guardianAdultPanel100(m,'"+adult+"');")
 edit(" rareDiscovery.refresh();\n toast(m.name+'が"+adult+"に進化したよ！','success');"," rareDiscovery.playGuardian(m);")
edit('function crownEvolutionPanel(m){',"""function guardianAdultPanel100(m,title){
 return '<section class="talent-card"><strong>'+title+'　UR</strong><p>幼体から進化</p>'+
  '<button type="button" class="small-button secondary" data-guardian-replay="'+m.id+'">進化演出を見る</button></section>';
}
document.addEventListener('click',event=>{
 const button=event.target.closest('[data-guardian-replay]');
 if(!button||button.disabled)return;
 const m=[...state.monsters,...state.restingMonsters].find(m=>m.id===Number(button.dataset.guardianReplay));
 if(m)rareDiscovery.playGuardian(m);
});
function crownEvolutionPanel(m){""")
edit("  function blocked() { return stageLens75?.active() || document.hidden || !!document.querySelector('dialog[open]'); }","""  function blocked(detail=scene?.detail) {
    return document.hidden || !!document.querySelector('dialog[open]') ||
      (detail ? !$('modal').classList.contains('show') : stageLens75?.active());
  }""")
edit("    scene?.explanation?.remove();\n    scene = null;", """    scene?.explanation?.remove();
    if(scene?.overlay){
      const {home,overlay,detail}=scene;
      stage.hidden=true;
      home.append(stage);
      overlay.remove();
      $('modalContent').inert=false;
      const back=$('modalContent').querySelector('[data-guardian-replay="'+detail.actor+'"]');
      if($('modal').classList.contains('show'))(back||$('modalClose'))?.focus({preventScroll:true});
    }
    scene = null;""")
edit("    card.addEventListener('click', play);","    card.addEventListener('click', ()=>play());")
edit("""  function play() {
    bindRanch();
    const first=pending()[0];
    if(!first||scene||blocked())return;""","""  // A manual play uses only this adult's form. Never pop a different pending reward.
  function playGuardian(m) {
    const id=m.kind===crownKind?'crown':m.kind===regalKind?'regal':null;
    if(!id)return;
    bindRanch();
    if(scene?.detail||blocked(true)){update();return;}
    if(scene)stop();
    if(!card)mount();
    const debut=owner[id+'Debut'],shiny=!!m.shiny;
    const match=debut?.[0]?.id===id && debut[0].shiny===shiny;
    play({actor:m.id,queue:match?debut:[{kind:'evolution',id,shiny}],replay:!match});
  }
  function showGuardian(s,finish){
    s.home=stage.parentElement;
    const box=s.overlay=document.createElement('div'),btn=document.createElement('button');
    box.id='guardianEvolution100';
    btn.type='button';btn.textContent='スキップ';
    btn.addEventListener('click',finish);
    box.addEventListener('keydown',event=>{
      if(event.key==='Tab'){event.preventDefault();event.stopPropagation();btn.focus();}
      if(event.key==='Escape'){event.preventDefault();event.stopPropagation();finish();}
    });
    box.append(stage,btn);
    $('modal').append(box);
    $('modalContent').inert=true;
    btn.focus({preventScroll:true});
  }
  function play(detail=null) {
    bindRanch();
    const queue=detail?.queue||pending(), first=queue[0];
    if(!first||scene||blocked(detail))return;""")
edit('const s={kind,id,item,ur,owner,first,queue:pending(),frame:0','const s={kind,id,item,ur,owner,first,queue,detail,frame:0')
edit("""    stage.hidden=false;update();
    if(!material && !s.reduced){
      s.inflow=createInflow();""","""    if(detail){
      showGuardian(s,()=>{if(scene===s)step(s.start+s.duration);});
      if(s.reduced)s.duration=3200;
    }
    stage.hidden=false;update();
    if(!material && !s.reduced){
      s.inflow=createInflow();
      if(detail)s.overlay.append(s.inflow.layer);""")
edit("      if(state!==s.owner||document.hidden){stop();update();return;}","      if(state!==s.owner||document.hidden||(detail&&blocked())){stop();update();return;}")
edit("        if(!blocked() && pending()[0]===s.first){","        if(!detail?.replay && !blocked() && pending()[0]===s.first){")
edit("""      if(now-s.last>=1000/30 && (!s.reduced || s.last===-Infinity)){
        const time=s.reduced?s.duration-180:t;""","""      const secondPose=detail && s.reduced && t>=1200 && name.hidden;
      if(now-s.last>=1000/30 && (!s.reduced || s.last===-Infinity || secondPose)){
        const time=!s.reduced?t:detail?(t<1200?1100:6120):s.duration-180;""")
edit("covered,eggshell,showDebut,refresh:update","covered,eggshell,showDebut,playGuardian,refresh:update")
data=s.encode()
Path(sys.argv[2]).write_bytes(data)
print(sha256(data).hexdigest(),len(data))
