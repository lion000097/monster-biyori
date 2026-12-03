import base64,json,re,subprocess
from pathlib import Path
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION='1.26.84'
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
 start=x.index(b'animate=function(now){\n if('+ (b'H' if minified else b'lostSaveOwner12556')+b'||catchTimer12651')
 tail=b'\n};'
 end=x.index(tail,start)+len(tail)
 old=x[start:end]
 assert old.count(b'requestAnimationFrame(animate)')==2 and old.count(b'guideFocusFrame82(now)')==1
 lead=b'animate=function(now){\n'
 new=old.replace(lead,b"""// Protect the foreground loop from a transient exception.
let ranchFrameRecoveryAt=-Infinity;
animate=function(now){
 requestAnimationFrame(animate);
 let stepName='simulation';
 try{
""",1)
 new=new.replace(b'requestAnimationFrame(animate);return;',b'return;',1)
 new=new.replace(b' guideFocusFrame82(now);',b" stepName='display';\n guideFocusFrame82(now);",1)
 ui=b' if(Oe>1){' if minified else b' if(uiAt>1){'
 assert new.count(ui)==1
 new=new.replace(ui,b" stepName='interface';\n"+ui,1)
 new=new.replace(b' requestAnimationFrame(animate);\n};',b""" }catch(error){
  // A partially painted frame can leave a saved transform or clipping region.
  if(stepName==='display'){
   const ranchCanvas=document.getElementById('game');
   const ranchContext=ranchCanvas.getContext('2d');
   if(typeof ranchContext?.reset==='function')ranchContext.reset();
   else ranchCanvas.width=ranchCanvas.width;
  }
  if(now-ranchFrameRecoveryAt>=5000){
   ranchFrameRecoveryAt=now;
   console.error('Ranch frame interrupted:',stepName,error);
  }
 }
};""",1)
 assert new.count(b'requestAnimationFrame(animate)')==1
 E=[(start,end,new)]
 for m in re.finditer(re.escape(OLD.encode()),x):
  E.append((m.start(),m.end(),VERSION.encode()))
 assert len(E)>1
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
