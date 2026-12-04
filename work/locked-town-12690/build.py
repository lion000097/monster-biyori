"""Locked map preview. No DLC game data."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.90"
HERE=Path(__file__).resolve().parent
def edits(x,small=False):
 ss='Se' if small else 'state'
 ee=[]
 def sub(a,b):
  a=a.encode();b=b.encode()
  assert x.count(a)==1,(x.count(a),a[:115])
  i=x.index(a);ee.append((i,i+len(a),b))
 src=(HERE/'teaser.js').read_text().replace('FLAT_ART',(HERE/'silhouette.txt').read_text())
 k='function drawWorld(now){'
 sub(k,src+k)
 scale='z.scale(Be,Be);' if small else 'ctx.scale(zoom,zoom);'
 k=scale+'\n  if('+('Be' if small else 'zoom')+'<.6){'
 sub(k,k.replace(';',';drawLockedTown90('+('z,Be' if small else 'ctx,zoom')+',left,top,right,bottom);'))
 # Only the viewport extends into the locked area.
 if small:
  sub('Ce=clamp(e.y,j+.5,I-.5)-V/(2*Be)}','Ce=clamp(e.y,j+.5-clamp((e.x+2)*3.6,0,54),I-.5)-V/(2*Be)}')
 else:
  sub('cameraY=clamp(c.y,MIN_Y+.5,H-.5)-VH/(2*zoom);','cameraY=clamp(c.y,MIN_Y+.5-clamp((c.x+2)*3.6,0,54),H-.5)-VH/(2*zoom);')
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
