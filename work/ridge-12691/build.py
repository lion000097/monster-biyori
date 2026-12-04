"""Locked map preview. No DLC game data."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.91"
HERE=Path(__file__).resolve().parent
def edits(x,small=False):
 art=(HERE/'silhouette.txt').read_bytes()
 start=x.index(b"plane.src='data:image/webp;base64,",x.index(b"function drawLockedTown90("))+len(b"plane.src='")
 end=x.index(b"'",start)
 assert sha(x[start:end])=='07d8fc54fd9fcb916166141335318f992ce9f019288f12113e828dab058a5fd1'
 assert sha(art)=='395d16bac8f1df8198459491d60fa158e42299b5b444c457262ddf53ab4be5ec'
 ee=[(start,end,art)]
 for m in re.finditer(re.escape(OLD.encode()),x):ee.append((m.start(),m.end(),VERSION.encode()))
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
