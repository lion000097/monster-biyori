"""Preserve the 1.26.86 inline battle layout; hide watch controls during farming."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.87"
HERE=Path(__file__).resolve().parent
def edits(x,small=False):
 ss='Se' if small else 'state'
 ee=[]
 def sub(a,b):
  a=a.encode();b=b.encode()
  assert x.count(a)==1,(x.count(a),a[:115])
  i=x.index(a);ee.append((i,i+len(a),b))
 sub('<style id="battle-layout86">','<style id="battle-layout86">\n#battleWatch87[hidden]{display:none!important}')
 sub("jump.type='button';jump.className='small-button secondary';", "jump.id='battleWatch87';jump.type='button';jump.className='small-button secondary';")
 sub(" function watch(){\n  ++ticket;", " function looping(){\n  const b="+ss+".battle;\n  return !!("+ss+".adventure.bossLoop||hideLoopJourney12554(b)||b?.bossRun12552||b?.raidRun12551);\n }\n function syncWatch(){const hidden=looping();if(jump.hidden!==hidden)jump.hidden=hidden}\n function watch(){\n  if(looping())return;\n  ++ticket;")
 sub('return {panel,layout,watch,follow,goToTown,onScreen,mobile};', 'return {panel,layout,watch,follow,goToTown,onScreen,mobile,looping,syncWatch};')
 sub('scene.follow=!loop&&!autoHide&&!document.hidden&&!backgroundStepping12651&&\n    (manual||!document.querySelector(\'dialog[open]\'));',
     'scene.follow=manual&&!loop&&!autoHide&&!document.hidden&&!backgroundStepping12651;')
 sub(" function setView(){\n  root.hidden=!(ready&&S&&shown);\n  restore.hidden=!(S&&!S.loop&&S.win===null);",
     " function canWatch(){return !!(S&&!S.loop&&S.win===null&&!belowTown86.looping())}\n function setView(){\n  root.hidden=!(ready&&S&&shown&&!S.loop&&!belowTown86.looping());\n  restore.hidden=!canWatch();\n  belowTown86.syncWatch();")
 sub('restore.onclick=()=>{if(S){autoHide=false;belowTown86.watch();paintNow()}};', 'restore.onclick=()=>{if(canWatch()){autoHide=false;belowTown86.watch();paintNow()}};')
 sub("  if(!shown||document.hidden||!belowTown86.onScreen())return;\n  if(now-lastPaint",
     "  if(restore.hidden===canWatch()||root.hidden!==!(ready&&shown&&!S.loop&&!belowTown86.looping()))setView();\n  if(root.hidden||document.hidden||!belowTown86.onScreen())return;\n  if(now-lastPaint")
 sub('drawBattle=function(now){\n stageLens75.draw(now);','drawBattle=function(now){\n belowTown86.syncWatch();\n stageLens75.draw(now);')
 sub("if(!ready||!S||!shown||document.hidden)return;", "if(!ready||!S||root.hidden||document.hidden)return;")
 sub("active:()=>ready&&!!S&&shown&&belowTown86.onScreen(),","active:()=>ready&&!!S&&!root.hidden&&belowTown86.onScreen(),")
 for m in re.finditer(rb'1\.26\.86',x):ee.append((m.start(),m.end(),VERSION.encode()))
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

