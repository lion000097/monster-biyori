import base64,json,re,subprocess
from pathlib import Path
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION='1.26.85'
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
 patch=Path('small-battle.patch').read_bytes()
 blocks=re.split(rb'^@@ [^\n]+\n',patch,flags=re.M)[1:]
 swaps={b'state':b'Se',b'journey12554':b'Ud',b'mapJourney12554':b'of',
        b'mapJourneyCanvas12554':b'sf',b'mapJourneyCtx12554':b'lf',
        b'mobileMedia12521':b'Md',b'mobilePane12521':b'wd',b'lastJourney12554':b'Vd',b'adventureGoal':b'Qd'}
 def rename(s):
  if not minified:return s
  return re.sub(rb'\b(?:'+b'|'.join(swaps)+rb')\b',lambda m:swaps[m[0]],s)
 E=[]
 for i,block in enumerate(blocks):
  lines=block.splitlines(keepends=True)
  old=rename(b''.join(l[1:] for l in lines if l.startswith(b'-')))
  new=rename(b''.join(l[1:] for l in lines if l.startswith(b'+')))
  if not old:
   if i==0: anchor=b"const of=$('journeyMap12554');" if minified else b'const mapJourneyCanvas12554='
   else: anchor=b' function draw(now){\n  if(!S)return;'
   assert x.count(anchor)==1,anchor
   start=x.index(anchor)
  else:
   if minified and i==1:old=old.strip();new=new.strip()
   assert x.count(old)==1,(i,old[:170],x.count(old))
   start=x.index(old)
  E.append((start,start+len(old),new))
 for m in re.finditer(re.escape(OLD.encode()),x):
  E.append((m.start(),m.end(),VERSION.encode()))
 assert len(E)>len(blocks)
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

