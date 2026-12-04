"""Main-only functional QA candidate based on 1.26.87."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.88"
HERE=Path(__file__).resolve().parent
def edits(x,small=False):
 ss='Se' if small else 'state'
 ee=[]
 def sub(a,b):
  a=a.encode();b=b.encode()
  assert x.count(a)==1,(x.count(a),a[:115])
  i=x.index(a);ee.append((i,i+len(a),b))
 ident='e' if small else 's'
 species='J' if small else 'SPECIES'
 original=ident+'.monsters.every(m=>Number.isFinite(m.id)&&Number.isFinite(m.kind))' if not small else 'e.monsters.every(e=>Number.isFinite(e.id)&&Number.isFinite(e.kind))'
 sub(original,'validImportRows87('+ident+')')
 marker='function validBackup213('+ident+'){'
 sub(marker,'''function validImportRows87(data){
 // IDs are local to each list in legacy saves. Check imports before replacing the live ranch.
 function unique(rows,valid){
  const ids=new Set();
  for(const row of rows){
   if(!row||!Number.isSafeInteger(row.id)||ids.has(row.id)||!valid(row))return false;
   ids.add(row.id);
  }
  return true;
 }
 const hasSpecies=m=>Number.isInteger(m.kind)&&!!'''+species+'''[m.kind];
 return unique(data.monsters,hasSpecies)&&unique(data.staff,()=>true)&&
   unique(data.buildings,b=>typeof b.type==='string'&&Number.isFinite(b.x)&&Number.isFinite(b.y))&&
   (data.eggs==null||(Array.isArray(data.eggs)&&data.eggs.every(e=>e&&hasSpecies(e)&&Number.isFinite(e.time)&&e.time>=0&&Number.isFinite(e.need)&&e.need>0)));
}
'''+marker)
 prev='h' if small else 'previous'
 anchor='if(l&&Ie===l.id)Ie=d?.id??null;' if small else 'if (outgoing && selectedMonster === outgoing.id) selectedMonster = incoming?.id ?? null;'
 sub(anchor,('''if(STATE.battle&&STATE.battle!==PREV.battle){
    // Commit only after save succeeds. Journey, cutscene and repeat state use the original object as their key.
    Object.assign(PREV.battle,{ourHp:STATE.battle.ourHp,ourMax:STATE.battle.ourMax});
    STATE.battle=PREV.battle;
    stageLens75?.refreshRoster87(STATE.battle);
  }
  '''.replace('STATE',ss).replace('PREV',prev))+anchor)
 sub('return {begin,openTurn,hit,reply,finish,prize,rare,tick,book,draw,drawMini,skipNow,active:', '''function refreshRoster87(b){
  if(S?.b!==b)return;
  S.party=crewParty().map(who);S.event=null;lastMiniKey='';lastPaint=-100;
 }
 return {begin,openTurn,hit,reply,finish,prize,rare,tick,book,draw,drawMini,skipNow,refreshRoster87,active:''')
 sub("jump.onclick=watch;town.onclick=goToTown;", """jump.onclick=watch;town.onclick=goToTown;
 panel.querySelector('[data-action="showAdventure"]').addEventListener('click',()=>{
  if(mobile.matches)return;
  ++ticket;
  requestAnimationFrame(()=>{
   const menu=$('mobileMenu12521'),r=menu.getBoundingClientRect();
   if(!mobile.matches&&(r.top<0||r.top>innerHeight-150))menu.scrollIntoView({block:'start',behavior:'instant'});
  });
 });""")
 for m in re.finditer(rb'1\.26\.87',x):ee.append((m.start(),m.end(),VERSION.encode()))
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
