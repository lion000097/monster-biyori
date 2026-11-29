from pathlib import Path
import re,sys
def once(s,a,b):
 if s.count(a)!=1:raise ValueError((s.count(a),a[:100]))
 return s.replace(a,b,1)

def patch(s):
 launcher='const Tu=load();' in s
 if launcher:
  state,buildings,maxlv='Se','Q','R'
  start=s.index('function upgrade(e){let t=Se.buildings.find')
  end=s.index('function buyEgg()',start)
  a=s.index('function growWorldTree193(){')
  z=s.index('}',s.index('celebrateFacilities91(Se.villageLv)',a))+1
 else:
  state,buildings,maxlv='state','B','PUBLIC_TREE_MAX'
  start=s.index('function upgrade(id){let b=state.buildings.find')
  end=s.index('function buyEgg()',start)
  a=s.index('function growWorldTree193(){')
  z=s.index('\n}',a)+2
 upgrade="""function checkpointGrowthEdit12622(obj, keys){
 const prior=keys.map(key=>[key,Object.hasOwn(obj,key),obj[key]]);
 return ()=>{for(const [key,had,value] of prior){if(had)obj[key]=value;else delete obj[key];}};
}
function upgrade(id){
 const b=state.buildings.find(entry=>entry.id===id);
 if(!b)return;
 const cost=costUpgrade(b);
 if(state.coins<cost)return toast('アップグレードのお金が足りないよ','error');
 ensureEconomy();
 const restore=checkpointGrowthEdit12622(state,['coins','fame','villageXp','savedAt','log']);
 const expense=checkpointGrowthEdit12622(state.economy,['expense']);
 const lot=checkpointGrowthEdit12622(b,['level','upgradeSavings']);
 state.log=state.log.slice();
 applyFacilityUpgradeStep1255(b,cost);
 const notice='✨ '+B[b.type].name+'が Lv.'+b.level+' に！';
 message(notice);
 if(!save(true)){
  restore();expense();lot();
  toast('セーブできなかったため、施設の強化を取り消したよ','error');renderUI(true);return false;
 }
 toast(notice,'success');renderUI(true);
}
"""
 growth=s[a:z]
 if launcher:
  # The launcher has the same growth gates; replace only the transaction after them.
  anchor='Se.coins-=t.coins;'
  head=growth[:growth.index(anchor)]+'\n const lv=e,cost=t;\n'
 else:
  anchor='  state.coins-=cost.coins;'
  head=growth[:growth.index(anchor)]
 body="""  ensureEconomy();
  const restore=checkpointGrowthEdit12622(state,['coins','magic','villageXp','villageLv','treeDay75','worldTreeLevel','achievements','savedAt','log']);
  const expense=checkpointGrowthEdit12622(state.economy,['expense']);
  const tree=state.buildings.find(b=>b.type==='worldtree');
  const lot=checkpointGrowthEdit12622(tree,['level']);
  const previousAchievements=new Set(state.achievements||[]);
  state.log=state.log.slice();
  state.achievements=[...previousAchievements];
  state.coins-=cost.coins;bookExpense(cost.coins);state.magic-=cost.magic;
  state.villageXp-=villageThreshold(lv);state.villageLv=lv+1;
  if(state.villageLv===30)state.treeDay75=state.day;
  state.worldTreeLevel=state.villageLv;tree.level=state.villageLv;
  const names=Object.values(B).filter(b=>b.unlock===state.villageLv&&!b.worldTree).map(b=>b.name).join('、');
  const notice='🌳 世界樹がLv.'+state.villageLv+'に成長！'+(names?' '+names+'解放！':'');
  message(notice);
  checkAchievements193(true);
  const earned=ACHIEVEMENTS193.filter(item=>!previousAchievements.has(item.id)&&state.achievements.includes(item.id)).map(item=>'🏆 実績獲得！ '+item.name);
  for(const title of earned)message(title);
  if(!save(true)){
   restore();expense();lot();
   toast('セーブできなかったため、世界樹の成長を取り消したよ','error');renderUI(true);return false;
  }
  startTreeGrowth255(tree,tree.level);
  toast(notice,'success');for(const title of earned)toast(title,'success');
  renderUI(true);celebrateFacilities91(state.villageLv);
}"""
 def translate(text):
  return re.sub(r'\b(state|B|PUBLIC_TREE_MAX|ACHIEVEMENTS193)\b',lambda m:{'state':state,'B':buildings,'PUBLIC_TREE_MAX':maxlv,'ACHIEVEMENTS193':'To' if launcher else 'ACHIEVEMENTS193'}[m[0]],text)
 s=s[:a]+head+translate(body)+s[z:]
 s=s[:start]+translate(upgrade)+s[end:]
 if launcher:
  # Strip the old unconditional second save after the upgraded entry point.
  m=re.search(r'const (\w+)=upgrade;upgrade=function\((\w+)\)\{\1\(\2\);if\(!Se\)return;villageAdd\(0\);save\(true\)\};',s)
  if not m:raise ValueError('legacy launcher upgrade wrapper')
  return s[:m.start()]+s[m.end():]
 return once(s,'const _upgrade171=upgrade;upgrade=function(id){_upgrade171(id);if(!state)return;villageAdd(0);save(true)};','')

if __name__=='__main__':Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
