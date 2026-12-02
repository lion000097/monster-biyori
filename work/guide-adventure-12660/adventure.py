from pathlib import Path
import sys
def patch(s):
 def one(old,new):
  nonlocal s
  assert s.count(old)==1,old
  s=s.replace(old,new)
 one("if(j){lastJourney12554={ranch:state,stage:b.stage,loop:hideLoopJourney12554(b),progress:j.progress,phase:'lose',text:'途中で敗北。道中のお宝は持ち帰れなかったよ。'};}","""if(j){
  const result=lastJourney12554={ranch:state,stage:b.stage,loop:hideLoopJourney12554(b),progress:j.progress,phase:'lose',
   mapUntil:performance.now()+3000,text:'途中で敗北。道中のお宝は持ち帰れなかったよ。'};
  setTimeout(()=>{
   if(lastJourney12554!==result||state!==result.ranch||state.battle)return;
   lastJourney12554=null;
   renderJourney12554();renderMapJourney12554();
  },3000);
 }""")
 one("if(!silent&&tab==='adventure')renderUI(true);return}}","if(j){renderJourney12554();renderMapJourney12554();}if(!silent&&tab==='adventure')renderUI(true);return}}")
 one("let card=$('journeyCard12554');\n if(!j&&!last)","let card=$('journeyCard12554');\n if(!j&&(!last||(last.phase==='lose'&&performance.now()>=last.mapUntil)))")
 one("(last?.phase==='clear'&&performance.now()>=last.mapUntil)","(last?.mapUntil!=null&&performance.now()>=last.mapUntil)")
 one("action==='adventureStart')startAdventure();","action==='adventureStart')startAdventure({manual:true});")
 one("selectedBattleStage=stage;\n    startAdventure();\n    return;","selectedBattleStage=stage;\n    startAdventure({manual:true});\n    return;")
 one("selectedBattleStage=stage;\n    startAdventure();\n  }else if(b.dataset.v192==='fire')","selectedBattleStage=stage;\n    startAdventure({manual:true});\n  }else if(b.dataset.v192==='fire')")
 one("const startBefore12554=startAdventure;\nstartAdventure=function(){","const startBefore12554=startAdventure;\nstartAdventure=function({manual=false}={}){")
 one("if(b.boss&&state.adventure.auto)journalAutoDepartures.add(b)","if(b.boss&&!manual&&state.adventure.auto)journalAutoDepartures.add(b)")
 one("if(!state.adventure.auto&&!hideLoopJourney12554(b)","if((manual||!state.adventure.auto)&&!hideLoopJourney12554(b)")
 one("state.adventure.bossLoop === battle.stage || state.adventure.auto);","state.adventure.bossLoop === battle.stage);")
 return s
if __name__=='__main__':
 p=Path(sys.argv[1]);Path(sys.argv[2]).write_text(patch(p.read_text()))
