"""Build the 1.26.98 raid presentation changes from the public 1.26.97 game."""
from pathlib import Path
import sys,hashlib
base=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(base).hexdigest()=='e3b9c0e8b7c6173293c0d5cd8e762d636b13b2c5c088af364d39dbdf0cc9974b'
s=base.decode().split('\n')
def sub(a,b,n=1):
 count=0
 for i,line in enumerate(s):
  if len(line)<65000 and a in line:
   count+=line.count(a)
   s[i]=line.replace(a,b)
 assert count==n,(a,count)
sub('1.26.97','1.26.98',3)
sub('function startRegal(repeat=false,target=\'any\',run=null){',"""// The battle instance owns the intro. Save history never suppresses a new single challenge.
function startRaidScene98(b,progress){
  if(!journalLoop(b))beginBossJournal(b);
  if(bossJournalScene?.battle===b){
    if(progress)progress.seenIntro=true;
  }else{
    stageLens75?.begin(b,false);
  }
}
function startRegal(repeat=false,target='any',run=null){""")
sub('  if(!repeat&&!p.seenIntro){beginBossJournal(b);if(bossJournalScene?.battle===b)p.seenIntro=true}','  startRaidScene98(b,p);')
sub('  if(!repeat&&!p.clears&&!p.seenIntro){beginBossJournal(b);if(bossJournalScene?.battle===b){p.seenIntro=true;save(true)}}','  startRaidScene98(b,p);')
sub('  if(bossJournalScene?.battle!==b)stageLens75?.begin(b,false);','',2)
sub('  if(state.battle.repeatRaid)stageLens75?.begin(state.battle,false);else{beginBossJournal(state.battle);belowTown86.follow(state.battle);}battleElapsed199=0;',"""  startRaidScene98(state.battle);
  if(!repeat)belowTown86.follow(state.battle);
  battleElapsed199=0;""")
sub("  if(['regal','crown'].includes(scene.battle.raid)&&scene.battle===state.battle)stageLens75?.begin(scene.battle,false);","  if(scene.battle.raid&&scene.battle===state.battle)stageLens75?.begin(scene.battle,false);")
sub("  const raid=!!(b?.raid&&(b.raid==='crown'||b.raid==='regal'||b.repeatRaid||b.raidRun12551));","  const raid=!!b?.raid;")
sub("  if(run)stageLens75?.finish(b,won,awards);showBattleOutcome(won?'CLEAR':'LOSE',null);","  stageLens75?.finish(b,won,awards);showBattleOutcome(won?'CLEAR':'LOSE',null);")
sub("'レガル　戦闘を見る':stageLabel(S.stage)","'レガル　戦闘を見る':S.b.raid==='yuguru'?'ユグル　戦闘を見る':stageLabel(S.stage)")
# The raid's allyId points to its hatchling. Enemy artwork must use the adult.
sub("m.index===regalEnemy?regalFrame('battle'):asset?townMotionArt", "m.index===regalEnemy?regalFrame('battle'):m.index===yuguruEnemy?enemy17(m.index):asset?townMotionArt")
# On mobile, the portrait canvas is taller than the introductory drawing.
# Keep it in view only if the player stayed at the position we followed.
sub("   watch();","""   watch();
   if(mobile.matches&&b.raid&&bossJournalScene?.battle===b)bossJournalScene.followY98=layout.scrollTop;""")
sub('  if (root.open) root.close();',"""  const {mobile,layout,panel}=belowTown86;
  const stayed=mobile.matches&&document.body.dataset.mob12521==='map'&&scene.followY98===layout.scrollTop;
  if (root.open) root.close();""")
sub("  if(scene.battle.raid&&scene.battle===state.battle)stageLens75?.begin(scene.battle,false);","""  if(scene.battle.raid&&scene.battle===state.battle){
    stageLens75?.begin(scene.battle,false);
    if(stayed&&!document.hidden&&!backgroundStepping12651&&!journalLoop(scene.battle)){
      panel.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});
    }
  }""")
out='\n'.join(s).encode()
Path(sys.argv[2]).write_bytes(out)
print('1.26.98',hashlib.sha256(out).hexdigest(),len(out))
