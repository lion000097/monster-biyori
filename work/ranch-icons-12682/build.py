import base64,json,re,subprocess
from pathlib import Path
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION='1.26.82'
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
 def pic(key,alt=None):
  desc='aria-hidden="true"' if alt is None else 'role="img" aria-label="'+alt+'"'
  return '<span class="by82 by82-'+key+'" '+desc+'></span>'
 css=Path('menu.css').read_text().replace('@atlas@','data:image/webp;base64,'+base64.b64encode(Path('hud.webp').read_bytes()).decode())
 tag='<style id="world-tree-ui-12681">'
 sub(tag,'<style id="ranch-icons-12682">\n'+css+'</style>\n'+tag)
 sub('木枠の飾りの縦横比と右メニューの区切りを修正</footer>','資源とメニューのアイコンを牧場のドット絵に変更</footer>')
 # Replace only the displayed glyphs, with the original buttons, labels and handlers in place.
 for key,word in [('management','📊 経営'),('build','🏠 施設'),('monster','🐾 仲間'),('staff','🧑‍🌾 市民'),('research','✨ 研究'),('adventure','⚔️ 冒険'),('raid','🌿 レイド'),('bestiary','📚 図鑑'),('map','🌿 牧場'),('achievements','🏆 実績')]:
  count=(1,) if key in ('map','achievements') else (2,3)
  sub('>'+word+'</button>','>'+pic(key)+' '+word.split(' ')[1]+'</button>',count if key!='staff' else (3,4))
 for key,word in [('treasure','🎁 お宝'),('achievements','🏆 実績')]:
  sub(".textContent='"+word+"'",".innerHTML='"+pic(key)+' '+word.split(' ')[1]+"'")
 # Resource labels remain text; the common icon slot carries the sprite via its ri-* class.
 m=re.search(rb'(<span class="resource-icon [^>]+>)(\$\{\w+\})(</span>)',x);assert m
 E.append((m.start(2),m.end(2),b''))
 for key,alt,emoji in [('coins','おかね','🪙'),('magic','キラキラ','✨')]:
  sub('<span aria-label="'+alt+'">'+emoji+'</span>',pic(key,alt))
 for key,word in [('map','🧺 牧場のようす'),('fame','🌟 牧場ランク'),('monster','🐾 モンスター'),('staff','🧑‍🌾 市民</span>'),('staff','🧑‍🌾 市民のお仕事'),('staff','🧑‍🌾 新しく雇う'),('management','📊 経営ダッシュボード'),('food','🍎 ごはん'),('coins','💰 収支と履歴'),('coins','💰 毎日の人件費'),('stock','📦 納品できる素材'),('stock','📦 素材'),('stock','📦 納品する'),('monster','🐾 味方 HP'),('bestiary','📚 こもれび図鑑'),('treasure','🎁 お宝図鑑'),('achievements','🏆 実績・トロフィー')]:
  sub('>'+word,'>'+pic(key)+' '+word.split(' ',1)[1],(1,2,3,4,5))
 sub('>🌟+' , '>'+pic('fame','ひょうばん')+'+')
 sub('G + 🍎18','G + '+pic('food','ごはん')+'18')
 sub('G ＋ 🍎','G ＋ '+pic('food','ごはん'))
 sub('G ＋ ✨','G ＋ '+pic('magic','キラキラ'))
 sub('} ✨</strong>','} '+pic('magic','キラキラ')+'</strong>')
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
