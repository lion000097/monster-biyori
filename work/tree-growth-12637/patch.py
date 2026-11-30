"""Preserve facility completion across optional building additions for the current stage."""
import re

OLD, NEW = '1.26.36', '1.26.37'
HISTORY_OLD = '1.26.35'
PREVIOUS_LOADER_GUARD = [
 ("if(!unlocked(s,l))return false;const d=getBuildingAt(s,l);if(d&&d.id!==n.id)return false}return true}const Vo=startMoving;",
  "if(!unlocked(s,l)||sceneryAt(s,l))return false;const d=getBuildingAt(s,l);if(d&&d.id!==n.id)return false}return true}const Vo=startMoving;"),
 ('🌳 世界樹の移動：6×6の範囲を選択。移設先の池・道・木・岩は整地されるよ。','🌳 6×6の移設先を選んでね。木や石は先に整地してね。移設先の池・道は取り除かれるよ。'),
 ('移動できないよ。解放済みの6×6マスで、他の施設と重ならない位置を選んでね','移動できないよ。正面が道につながる6×6マスを選んでね。木や石があれば先に整地してね'),
 ("GAME_APP_VERSION='1.26.35'","GAME_APP_VERSION='1.26.36'"),
 ('Ver.1.26.35 |','Ver.1.26.36 |'),
 ('Ver.1.26.35 — 世界樹の成長としろガオのお届け・街の重なり修正</footer>','Ver.1.26.36 — 世界樹の移設チェック修正</footer>'),
]

JS = """
function treeFacilityNeed12637(goal, req, placed) {
 const lock=state.treeFacilityCompletion;
 const recorded=lock?.goal===goal&&Object.hasOwn(lock.counts||{},req.type)?lock.counts[req.type]:null;
 return Number.isSafeInteger(recorded)&&recorded>=req.count?recorded:Math.max(req.count,placed);
}
function rememberTreeFacilities12637() {
 const goal=state.villageLv+1, lock=state.treeFacilityCompletion;
 if(lock?.goal===goal&&lock.counts&&typeof lock.counts==='object'&&!Array.isArray(lock.counts))return;
 if(lock!==undefined)delete state.treeFacilityCompletion;
 if(goal>PUBLIC_TREE_MAX)return;
 const rows=treeRequirementStatus193(goal);
 if(rows.length&&rows.every(r=>r.ok))
  state.treeFacilityCompletion={goal,counts:Object.fromEntries(rows.map(r=>[r.type,r.need]))};
}
const saveBeforeTreeFacilities12637=save;
save=function(...args){
 if(!state)return saveBeforeTreeFacilities12637(...args);
 const rollback=checkpointGrowthEdit12622(state,['treeFacilityCompletion']);
 rememberTreeFacilities12637();
 let ok;
 try {ok=saveBeforeTreeFacilities12637(...args);return ok}
 finally {if(!ok)rollback()}
};
const placeBeforeTreeFacilities12637=place;
place=function(...args){
 if(state)rememberTreeFacilities12637();
 return placeBeforeTreeFacilities12637(...args);
};
"""

def replace(s,pairs):
 for a,b in pairs:
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b,1)
 return s

def update(s, compact=False):
 before,after=(
  ('const n=t.get(e.type)||[],o=Math.max(e.count,n.length);','const n=t.get(e.type)||[],o=treeFacilityNeed12637(goal12637,e,n.length);')
  if compact else
  ('const placed=levels.get(r.type)||[],need=Math.max(r.count,placed.length);','const placed=levels.get(r.type)||[],need=treeFacilityNeed12637(level,r,placed.length);')
 )
 s=replace(s,[(before,after)])
 if compact:
  s=replace(s,[
   ('function treeRequirementStatus193(e){const t=new Map;', 'function treeRequirementStatus193(e){const goal12637=e,t=new Map;'),
   ('upgradesMissing:Math.max(0,(i.get(e.type)||0)-e.value)', 'upgradesMissing:Math.max(0,Math.min(e.need,i.get(e.type)||0)-e.value)'),
   ('const o=new Map,i=[];let s=0,l=0;for(const e of Se.buildings){const d=n.get(e.type);if(!d)continue;o.set(e.type,(o.get(e.type)||0)+1);if(e.type===',
    'const o=new Map,i=[],quota12637=new Map(e.map(r=>[r.type,Math.max(0,r.need-r.value)]));let s=0,l=0;for(const e of (Se.treeFacilityCompletion?.goal===Se.villageLv+1?[...Se.buildings].sort((a,b)=>b.level-a.level):Se.buildings)){const d=n.get(e.type);if(!d)continue;o.set(e.type,(o.get(e.type)||0)+1);if(e.type==='),
   ('if(!Number.isSafeInteger(f)||f<1||f>=u)continue;let h=0;const m=[];',
    'if(!Number.isSafeInteger(f)||f<1||f>=u||!quota12637.get(e.type))continue;quota12637.set(e.type,quota12637.get(e.type)-1);let h=0;const m=[];'),
   ('claimSave12556();const Tu=load();',re.sub(r'\b(state|PUBLIC_TREE_MAX)\b',lambda m:{'state':'Se','PUBLIC_TREE_MAX':'R'}[m[0]],JS)+'claimSave12556();const Tu=load();'),
  ])
 else:
  s=replace(s,[
   ('upgradesMissing:Math.max(0,(counts.get(r.type)||0)-r.value)','upgradesMissing:Math.max(0,Math.min(r.need,counts.get(r.type)||0)-r.value)'),
   ('  const placed=new Map(),targets=[];\n  let total=0,steps=0;\n  for(const building of state.buildings){',
    '  const placed=new Map(),targets=[],quota12637=new Map(requirements.map(r=>[r.type,Math.max(0,r.need-r.value)]));\n  let total=0,steps=0;\n  for(const building of (state.treeFacilityCompletion?.goal===state.villageLv+1?[...state.buildings].sort((a,b)=>b.level-a.level):state.buildings)){'),
   ('if(!Number.isSafeInteger(start)||start<1||start>=end)continue;\n    let amount=0;const prices=[];',
    'if(!Number.isSafeInteger(start)||start<1||start>=end||!quota12637.get(building.type))continue;\n    quota12637.set(building.type,quota12637.get(building.type)-1);\n    let amount=0;const prices=[];'),
   ('claimSave12556();\nconst didLoad=load();',JS+'claimSave12556();\nconst didLoad=load();'),
  ])
 return replace(s,[
  ("'treeDay75','worldTreeLevel','achievements','savedAt','log'","'treeDay75','worldTreeLevel','achievements','savedAt','log','treeFacilityCompletion'"),
  (f"GAME_APP_VERSION='{OLD}'", f"GAME_APP_VERSION='{NEW}'"),
  (f'Ver.{OLD} |',f'Ver.{NEW} |'),
  (f'Ver.{OLD} — 世界樹の移設チェック修正</footer>',f'Ver.{NEW} — 世界樹の施設条件を保持</footer>'),
 ])
