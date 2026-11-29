from pathlib import Path
import sys

XP = (5900,6400,6800,7200,7600,8000,8400,8800,9300,9800)

def once(source, anchor, replacement):
    if source.count(anchor) != 1:
        raise ValueError(f"expected one anchor: {anchor}")
    return source.replace(anchor, replacement, 1)

def patch(s):
    a='function monsterLevelNeed135(level) {'
    s=once(s,a,'''// Standard 4x campaign target: about 60 real gameplay hours, not a timer.
const beforeTreePace60h=villageThreshold;
const lateTreeXp60h=XP_VALUES;
villageThreshold=function(level){
  const lv=Math.floor(Number(level));
  return lateTreeXp60h[lv-20] ?? beforeTreePace60h(level);
};
function migrateTreePace60h(record){
  if(record.worldTreePace60h===true)return;
  const lv=record.villageLv,xp=Number(record.villageXp);
  if(Number.isInteger(lv)&&lv>=20&&lv<30&&Number.isFinite(xp)&&xp>=0){
    const old=beforeTreePace60h(lv),next=villageThreshold(lv);
    // Keep the current bar percentage and all XP earned beyond 100%.
    record.villageXp=xp>=old?next+(xp-old):xp/old*next;
  }
  record.worldTreePace60h=true;
}
'''.replace('XP_VALUES','['+','.join(map(str,XP))+']')+a)
    s=once(s,'migrateTreePace1255(state); loadBarn(state);','migrateTreePace1255(state); migrateTreePace60h(state); loadBarn(state);')
    return once(s,'worldTreePace1255:true,guildPricesUpdated:true,','worldTreePace1255:true,worldTreePace60h:true,guildPricesUpdated:true,')

if __name__=='__main__':
    Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
