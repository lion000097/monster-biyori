"""Adventure standby display, based on 1.26.88."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.89"
HERE=Path(__file__).resolve().parent
def edits(x,small=False):
 ss='Se' if small else 'state'
 ee=[]
 def sub(a,b):
  a=a.encode();b=b.encode()
  assert x.count(a)==1,(x.count(a),a[:115])
  i=x.index(a);ee.append((i,i+len(a),b))
 idle=(HERE/'idle.js').read_text().replace('STATE',ss).replace('ENEMY','_e' if small else 'ENEMIES')
 sub(' function draw(now){\n  if(!S)return;',idle+' function draw(now){\n  if(!S)return drawStandby89(now);')
 sub('S=null;shown=false;setView();return\n  }\n  ','S=null;shown=false;setView();return drawStandby89(now)\n  }\n  ')
 sub(' function close(){\n  if(!S)return;', ' function close(){\n  if(!S)return belowTown86.goToTown();')
 sub("const stat=scenePhase==='result'","const stat=S.standby?S.standby:scenePhase==='result'")
 sub("+'  ／  '+speedText(),x+4,yy+13", "+(S.standby?'':'  ／  '+speedText()),x+4,yy+13")
 sub("⚔️ オートバトル ・ ちびキャラ戦闘","⚔️ 冒険・オートバトル")
 # The panel may paint a repeat, but a repeat never requests focus.
 sub('root.hidden=!(ready&&S&&shown&&!S.loop&&!belowTown86.looping());','root.hidden=!(ready&&S&&shown);')
 sub('if(restore.hidden===canWatch()||root.hidden!==!(ready&&shown&&!S.loop&&!belowTown86.looping()))setView();','''if(!S.loop&&belowTown86.looping()){S.loop=true;S.follow=false;S.cut=-1;lastInput=''}
  if(restore.hidden===canWatch()||root.hidden!==!(ready&&shown))setView();''')
 sub('if(S.follow){S.follow=false;belowTown86.follow(S.b)}','if(S.follow){S.follow=false;if(!S.loop&&!belowTown86.looping())belowTown86.follow(S.b)}')
 sub('active:()=>ready&&!!S&&!root.hidden','active:()=>ready&&!!S&&!S.loop&&!root.hidden')
 sub('  setView();paintNow();\n }\n function canWatch()', '  setView();if(!loop||belowTown86.onScreen())paintNow();\n }\n function canWatch()')
 sub("let allowSkip=scenePhase==='cut'", "let allowSkip=!S.loop&&scenePhase==='cut'")
 sub("||scenePhase==='walk'&&(U.phase", "||!S.loop&&scenePhase==='walk'&&(U.phase")
 sub("if(unavailable||!allowed(b))return;\n  const area=Math.floor((b.stage-1)/5),loop=!!duck(b),entry=encounterArea(area+1);", """const raid=!!(b?.raid&&(b.repeatRaid||b.raidRun12551));
  if(unavailable||!raid&&!allowed(b))return;
  const area=raid?6:Math.floor((b.stage-1)/5),loop=raid||!!duck(b),entry=raid?{biome:'世界樹の聖域',boss:b.foes[0].index}:encounterArea(area+1);""")
 sub('area,place,stage:b.stage,boss:!!b.boss,loop,party:', 'area,place,stage:b.stage,raid,boss:!!b.boss,loop,party:')
 sub('if(!S||S.b!==b||b.raid)return;','if(!S||S.b!==b)return;')
 sub("beginBossJournal("+ss+".battle);belowTown86.follow("+ss+".battle);","if("+ss+".battle.repeatRaid)stageLens75?.begin("+ss+".battle,false);else{beginBossJournal("+ss+".battle);belowTown86.follow("+ss+".battle);}")
 sub("function finish(b,win){\n  if(S?.b!==b||S.win!==null)return;", """function finish(b,win,awards){
  if(S?.b!==b||S.win!==null)return;
  if(S.raid)S.loot=awards||[];""")
 mark="showBattleOutcome(t?'CLEAR':'LOSE',null);" if small else "showBattleOutcome(won?'CLEAR':'LOSE',null);"
 sub(mark,("if(s)stageLens75?.finish(e,t,i);" if small else "if(run)stageLens75?.finish(b,won,awards);")+mark)
 sub('let k=a-1;if(S.stage===75)k=14;', 'let k=S.raid?15:a-1;if(S.stage===75)k=14;')
 sub('bg(g,F,B,compact?.25+.52*pan:.05+.89*pan,1.085+.17*close);','bg(g,F,B,S.raid?(compact?.22:.27):compact?.25+.52*pan:.05+.89*pan,1.085+.17*close);')
 sub("(v.n?v.n+'ターン':v.tag)", "(v.n?(S.loop?v.tag+'　':'')+v.n+'ターン':v.tag)")
 sub("type(stageLabel(S.stage),sx+", "type(S.raid?'レイド':stageLabel(S.stage),sx+")
 sub("if(S)restore.textContent=stageLabel(S.stage)", "if(S&&!S.loop)restore.textContent=stageLabel(S.stage)")
 sub("ann.textContent=stageLabel(S.stage)+' '+S.place", "ann.textContent=(S.raid?'レイド周回':S.loop?'ボス周回 '+stageLabel(S.stage):stageLabel(S.stage))+' '+S.place")
 sub("S.loop?'ボス周回':scenePhase", "S.raid?'レイド周回':S.loop?'ボス周回':scenePhase")
 sub("tag:S.loop?'周回':S.boss?", "tag:S.raid?'レイド周回':S.loop?'ボス周回':S.boss?")
 sub("S.loop?'ボス周回':'冒険'", "S.raid?'レイド周回':S.loop?'ボス周回':'冒険'")
 sub("nameFit(stageLabel(S.stage)+'　'+(S.boss?", "nameFit((S.raid?'レイド':stageLabel(S.stage))+'　'+(S.boss?")
 sub("nameFit(S.win?((S.gold?", "nameFit(S.win&&S.raid?'ユグルを撃破！':S.win?((S.gold?")
 sub("const f=compact?15:22*scale,w=f*(labels[S.area].length", "const skill=S.raid?'古竜の強攻撃':labels[S.area],f=compact?15:22*scale,w=f*(skill.length")
 sub("type(labels[S.area],x,y,f,", "type(skill,x,y,f,")
 sub("heavy?labels[S.area]:'攻撃'", "heavy?(S.raid?'古竜の強攻撃':labels[S.area]):'攻撃'")
 for m in re.finditer(rb'1\.26\.88',x):ee.append((m.start(),m.end(),VERSION.encode()))
 return sorted(ee)
def interval(ops,a,b):
 out=[];i=0
 for op in ops:
  n=op[1]-op[0] if isinstance(op,list) else len(op)
  lo,hi=max(a-i,0),min(b-i,n)
  if lo<hi:out.append([op[0]+lo,op[0]+hi] if isinstance(op,list) else op[lo:hi])
  i+=n
  if i>=b:break
 return out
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
