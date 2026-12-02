"""Apply the approved progression changes to web and compact game sources."""
import re

replacements = []
def edit(old, new):
    replacements.append((old, new))

edit('const daily=Math.max(level<=3?100:level<=6?60:0,Math.ceil(budget/8/10)*10);', """// Phase in the lower grant over the middle Tree levels.
 const lateShare=.18;
 const grantShare=1-(1-lateShare)*Math.max(0,Math.min(1,(level-4)/8));
 const daily=Math.max(level<=3?100:level<=6?60:0,Math.ceil(budget*grantShare/8/10)*10);""")
edit("clearedScenery:[],coins:910,", "clearedScenery:[],decorationGrantLevel:1,coins:910+treeDecorationFunds(1),")
edit("function growWorldTree193(){", """function treeDecorationFunds(level){
  return 300+200*level;
}
function grantTreeDecorationFunds(){
  const level=state.villageLv;
  if(state.decorationGrantLevel>=level)return 0;
  const amount=treeDecorationFunds(level);
  gainCoins(amount);
  state.decorationGrantLevel=level;
  return amount;
}
function growWorldTree193(){""")
edit("'log','treeFacilityCompletion']);\n  const expense=checkpointGrowthEdit12622(state.economy,['expense']);",
     "'log','treeFacilityCompletion','decorationGrantLevel']);\n  const ledger=checkpointGrowthEdit12622(state.economy,['expense','income']);\n  const metrics=checkpointGrowthEdit12622(state.metrics,['coins']);")
edit("restore();expense();lot();\n   toast('セーブできなかったため、世界樹",
     "restore();ledger();metrics();lot();\n   toast('セーブできなかったため、世界樹")
edit("state.worldTreeLevel=state.villageLv;tree.level=state.villageLv;\n  const names=",
     "state.worldTreeLevel=state.villageLv;tree.level=state.villageLv;\n  const decorationFunds=grantTreeDecorationFunds();\n  const names=")
edit("const notice='🌳 世界樹がLv.'+state.villageLv+'に成長！'+(names?","const notice='🌳 世界樹がLv.'+state.villageLv+'に成長！ 街の飾り付け資金 ＋'+num(decorationFunds)+'G。'+(names?")
edit("const old=beforeTreePace60h(lv),next=villageThreshold(lv);",
     "const old=beforeTreePace60h(lv),next=lateTreeXp60h[lv-20];")
edit("function monsterLevelNeed135(level) {", """// Keep each existing save's XP balance when the requirement falls.
const previousTreeThreshold40h=villageThreshold;
const treeXpFromLevel10=[1830,2090,2360,2630,2930,3200,3480,3750,4020,4300,4600,4880,5160,5480,5780,6100,6450,6800,7150,7500];
villageThreshold=function(level){
  const lv=Math.floor(Number(level));
  return treeXpFromLevel10[lv-10] ?? previousTreeThreshold40h(level);
};
function monsterLevelNeed135(level) {""")
edit("restoreYuguruEggDiscovery();}\n  return ok;", """restoreYuguruEggDiscovery();
    const funds=grantTreeDecorationFunds();
    if(funds)message('🌷 世界樹Lv.'+state.villageLv+'の飾り付け資金 ＋'+num(funds)+'G');
  }
  return ok;""")
edit("花壇・ベンチ・街灯・噴水・お宝展示台は自由に飾れるよ。毎日0時", "世界樹が育つたびに、街の飾り付け資金が所持金に加わるよ。毎日0時")
edit("const lines=['放牧枠　'+now+' → '+after+'匹','市民枠　'+now+' → '+after+'人'];",
     "const lines=['街の飾り付け資金　＋'+num(treeDecorationFunds(next))+' G','放牧枠　'+now+' → '+after+'匹','市民枠　'+now+' → '+after+'人'];")
edit("message('💡 お店と素材牧場の1軒目は無料！", "message('🌷 開園時の所持金には、飾り付け資金 '+num(treeDecorationFunds(1))+'G が入っているよ。');message('💡 お店と素材牧場の1軒目は無料！")

def compact_pair(old, new):
    old = old.replace('state.', 'Se.')
    new = new.replace('state.', 'Se.')
    if old.startswith('const daily='):
        aliases = {'daily':'s', 'level':'e', 'budget':'i'}
        def local(text):
            return re.sub(r'\b(daily|level|budget)\b', lambda m:aliases[m[0]], text)
        return local(old), local(new)
    if old.startswith('function monsterLevelNeed135'):
        anchor = 'function monsterLevelNeed135(e){'
        return anchor, new.replace(old, anchor)
    if old.startswith('restoreYuguruEggDiscovery()'):
        return 'restoreYuguruEggDiscovery()}return e', new.replace('return ok;', 'return e')
    if old.startswith('const lines='):
        aliases = {'lines':'i', 'next':'t', 'now':'n', 'after':'o'}
        def local(text):
            return re.sub(r'\b(lines|next|now|after)\b', lambda m:aliases[m[0]], text)
        return local(old), local(new)
    return old,new

def edits(original):
    compact = b'function ranchAid(e){' in original
    spans = []
    for old, new in replacements:
        if compact:
            old,new = compact_pair(old,new)
        old = old.encode()
        if original.count(old) != 1:
            raise ValueError("Expected one occurrence of " + repr(old[:92]))
        start = original.index(old)
        spans.append((start, start + len(old), new.encode()))
    return sorted(spans)
