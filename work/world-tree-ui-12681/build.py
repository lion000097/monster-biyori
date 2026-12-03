import base64,json,re,subprocess
from pathlib import Path
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION='1.26.81'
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
 def sub(old,new):
  b=old.encode();p=x.find(b);assert p>=0 and x.find(b,p+1)==-1,(old,p)
  E.append((p,p+len(b),new.encode()))
 css=Path('wood.css').read_text()
 def embed(m):
  key=m[1];return 'data:image/webp;base64,'+base64.b64encode(Path('art',key+'.webp').read_bytes()).decode()
 css=re.sub(r'@([a-zA-Z]+)@',embed,css)
 assert '@leaf' not in css and ' stretch' not in css
 old=b'<style id="world-tree-ui-12680">'
 start=x.index(old);end=x.index(b'</style>',start)+8
 assert x.count(old)==1
 E.append((start,end,('<style id="world-tree-ui-12681">\n'+css+'</style>').encode()))
 sub('世界樹の木枠と木漏れ日の画面に更新</footer>','木枠の飾りの縦横比と右メニューの区切りを修正</footer>')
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
