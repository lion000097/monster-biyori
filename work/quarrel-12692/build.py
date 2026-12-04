"""Apply the approved street scene to both 1.26.91 game sources."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.92"
HERE=Path(__file__).resolve().parent
def edits(x,small=False):
 ee=[]
 def patch(a,b):
  a=a.encode();b=b.encode()
  assert x.count(a)==1,(a,x.count(a))
  i=x.index(a);ee.append((i,i+len(a),b))
 def code(name):
  s=(HERE/name).read_text()
  if small:
   mapping=dict(morningPoses='Fs',leafStop='pl',townSceneActors='Bf',welcomeByActor125='Ji',state='Se',greetings='bl',SPECIES='J',T='P',buildMode='Re',moveMode='Ae',terrainMode='ua',clearMode='Ee',ctx='z')
   s=re.sub(r'\b('+'|'.join(mapping)+r')\b',lambda m:mapping[m[0]],s)
   if name=='angry19.js':s=s.replace('g.restore()', 'g_$43.restore()')
  return s
 def before(a,b):patch(a,b+a)
 before('    if(laugh){\n      cheeks(15);',code('angry19.js'))
 before('function paintKnightThanks(',code('spat-shared.js')+'\n')
 suff='_$43' if small else ''
 gre='bl' if small else 'greetings'
 k='function updateGreetings(dt'+suff+'){'
 patch(k,code('main19.js')+'\n'+k+'\n  updateRoadSpat19();')
 k=f'    const g{suff}={gre}.get(m{suff});\n    if(!g{suff})continue;'
 patch(k,k.replace(')continue;',f'||g{suff}.spat19)continue;'))
 k=f'  const greeting={gre}.get(o{suff});'
 patch(k,f'  const spat19=monster&&streetPose19(o{suff});\n'+k.replace('greeting=','greeting=spat19?null:'))
 patch('  const townPose=ranchWork?', '  const townPose=spat19?spat19:ranchWork?')
 k=f'  drawActorSpeech(o{suff},x{suff}+dx,top,height,art,speechIcon);'
 patch(k,f'  if(spat19)spatSpeech19(x{suff}+dx,top,spat19);else '+k.lstrip())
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
