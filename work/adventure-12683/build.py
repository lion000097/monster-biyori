import base64,json,re,subprocess
from pathlib import Path
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION='1.26.83'
def interval(ops,a,b):
 out=[];i=0
 for op in ops:
  n=op[1]-op[0] if isinstance(op,list) else len(op)
  lo,hi=max(a-i,0),min(b-i,n)
  if lo<hi:out.append([op[0]+lo,op[0]+hi] if isinstance(op,list) else op[lo:hi])
  i+=n
  if i>=b:break
 return out
def edits(x,minified):
 E=[]
 def sub(old,new,counts=(1,)):
  a=old.encode();b=new.encode();matches=list(re.finditer(re.escape(a),x))
  assert len(matches) in counts,(old,len(matches),minified)
  for m in matches:E.append((m.start(),m.end(),b))
 sub('資源とメニューのアイコンを牧場のドット絵に変更</footer>','冒険の道中と全15ボスの登場・オート戦闘をリニューアル</footer>')
 sub('</head>','<style id="adventure-12683">'+Path('battle.css').read_text()+'</style></head>')
 js=Path('battle.js').read_text()
 if minified:
  names={'state':'Se','SPECIES':'J','KIND_ELEMENTS':'oe','ENEMIES':'_e','battleElapsed199':'di','journey12554':'Ud','TREASURE_ITEMS':'da','townWaterBubble':'xu','adventureChest':'Kd','adventureGoal':'Qd','loopBossBattles12524':'x'}
  for k,v in names.items():
   js=re.sub(r'\b'+k+r'\b',v,js)
 for file in sorted(Path('art').glob('*.webp')):
  key='art/'+file.stem+('.webp' if file.stem=='01' else '.png')
  assert js.count(key)==1,key
  js=js.replace(key,'data:image/webp;base64,'+base64.b64encode(file.read_bytes()).decode())
 assert 'art/sea.png' not in js and 'trial75' not in js and 'QA_HOOK' not in js
 sub("const GAME_APP_VERSION=", "let stageLens75=null;const GAME_APP_VERSION=")
 sub('function blocked() { return document.hidden ||','function blocked() { return stageLens75?.active() || document.hidden ||')
 if minified:
  sub("updateBattleStats()}return t};function stepJourney12554","updateBattleStats()}if(!e&&n&&!n.raid)stageLens75?.begin(n,manual);return t};function stepJourney12554")
  sub("Wa.at=-Infinity;if(e.boss)beginBossJournal(e);","Wa.at=-Infinity;if(e.boss&&!stageLens75?.book(e))beginBossJournal(e);")
  sub("function runFastBattle199(e){if(!Se||","function runFastBattle199(e){if(stageLens75?.tick(e))return;if(!Se||")
  sub("if(o&&o.phase!=='fight')return;t.round++;let i=0,s=[],l=false;", "if(o&&o.phase!=='fight')return;t.round++;stageLens75?.openTurn(t,n);let i=0,s=[],l=false;")
  sub("Math.round(h*m*g));n.hp=Math.max(0,n.hp-y);","Math.round(h*m*g));stageLens75?.hit(t,o,n,y,g,i);n.hp=Math.max(0,n.hp-y);")
  sub("t.ourHp-d+i));t.skills=s;","t.ourHp-d+i));stageLens75?.reply(t,d,i);t.skills=s;")
  sub("if(t.raid){finishYuguru(t,false);return}showBattleOutcome('LOSE',t.stage);","if(t.raid){finishYuguru(t,false);return}stageLens75?.finish(t,false);showBattleOutcome('LOSE',t.stage);")
  sub("const _=i&&rollBossEquipmentBlueprint12513(o,n);if(e.bossRun12552)","const _=i&&rollBossEquipmentBlueprint12513(o,n);stageLens75?.prize(e,u,l,g,Se.talentFruit>y,v,M,_);if(e.bossRun12552)")
  sub("const i=finishBossRun12552(e,n,o);","stageLens75?.rare(e,o);const i=finishBossRun12552(e,n,o);")
  sub('if(!$f||$f.state', 'if(stageLens75?.active()||!$f||$f.state')
  sub("claimSave12556();const Tu=load();",js+"\nclaimSave12556();const Tu=load();")
 else:
  sub(' return out;\n};\nfunction stepJourney12554',' if(!before&&b&&!b.raid)stageLens75?.begin(b,manual);\n return out;\n};\nfunction stepJourney12554')
  sub('if(b.boss)beginBossJournal(b);','if(b.boss&&!stageLens75?.book(b))beginBossJournal(b);')
  sub('function runFastBattle199(dt){','function runFastBattle199(dt){if(stageLens75?.tick(dt))return;')
  sub("if(route&&route.phase!=='fight')return;b.round++;","if(route&&route.phase!=='fight')return;b.round++;stageLens75?.openTurn(b,party);")
  sub('Math.round(base*variance*crit));target.hp=', 'Math.round(base*variance*crit));stageLens75?.hit(b,m,target,dmg,crit,heal);target.hp=')
  sub('equipmentMoonGuard12513(b,party,foe);b.ourHp=Math.min(b.ourMax,Math.max(0,b.ourHp-foe+heal));b.skills=skill;', 'equipmentMoonGuard12513(b,party,foe);b.ourHp=Math.min(b.ourMax,Math.max(0,b.ourHp-foe+heal));stageLens75?.reply(b,foe,heal);b.skills=skill;')
  sub("if(b.raid){finishYuguru(b,false);return;}showBattleOutcome('LOSE',b.stage);","if(b.raid){finishYuguru(b,false);return;}stageLens75?.finish(b,false);showBattleOutcome('LOSE',b.stage);")
  sub('const blueprint=boss&&rollBossEquipmentBlueprint12513(stage,silent);','const blueprint=boss&&rollBossEquipmentBlueprint12513(stage,silent);stageLens75?.prize(b,earned,xp,treasureId,state.talentFruit>fruitBefore,egg,charm,blueprint);')
  sub('const tracked=finishBossRun12552(fight,won,relics);','stageLens75?.rare(fight,relics);const tracked=finishBossRun12552(fight,won,relics);')
  sub("if(!audioTown75||audioTown75.state","if(stageLens75?.active()||!audioTown75||audioTown75.state")
  sub('claimSave12556();\nconst didLoad=load();',js+'\nclaimSave12556();\nconst didLoad=load();')
 for m in re.finditer(re.escape(OLD.encode()),x):E.append((m.start(),m.end(),VERSION.encode()))
 return sorted(E)
def splice(ops,ee,size):
 p=0;new=[]
 for lo,hi,v in ee:
  assert p<=lo
  new.extend(interval(ops,p,lo));new.append(v);p=hi
 return new+interval(ops,p,size)
if __name__=='__main__':
 web,wrapper,packed,base,ops,inner,check=unpack()
 out=Path('out');out.mkdir(exist_ok=True)
 W=emit(web,splice([[0,len(web)]],edits(web,False),len(web)))
 (out/'web.html').write_bytes(W)
 ee=edits(inner,True);updated=emit(inner,splice([[0,len(inner)]],ee,len(inner)))
 newops=splice(ops,ee,len(inner));assert emit(base,newops)==updated
 (out/'compact-dev.html').write_bytes(updated)
 wire=json.dumps([x if isinstance(x,list) else base64.b64encode(x).decode() for x in newops],separators=(',',':')).encode()
 encoded=base64.b64encode(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=wire))
 wrapper=wrapper.replace(OLD.encode(),VERSION.encode())
 for a,b in [(sha(packed.encode()),sha(encoded)),(sha(inner),sha(updated))]:
  assert wrapper.count(a.encode())==1;wrapper=wrapper.replace(a.encode(),b.encode())
 assert len(wrapper)<=4194304
 bank=PREFIX+json.dumps(encoded.decode()).encode()+b';\n'
 (out/'game.html').write_bytes(wrapper);(out/f'town-unlocks-{VERSION}.js').write_bytes(bank)
 report=dict(base=OLD,version=VERSION,web_sha256=sha(W),launcher_sha256=sha(wrapper),bank_sha256=sha(bank),launcher_expected_game_sha256=sha(updated),launcher_bytes=len(wrapper))
 (out/'tested.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report)
