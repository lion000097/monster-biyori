"""Apply the same battle layout to web, decoded launcher, and pre-theatre private builds."""
from pathlib import Path
import re,sys,json,hashlib,subprocess,base64
from unpack import OLD,PREFIX,sha,unpack,emit
VERSION="1.26.86"
HERE=Path(__file__).resolve().parent
def edits(x,small=False,old=False,private=False):
 ss='Se' if small else 'state'
 ee=[]
 def sub(a,b):
  a=a.encode();b=b.encode()
  assert x.count(a)==1,(x.count(a),a[:115])
  i=x.index(a);ee.append((i,i+len(a),b))
 def section(a,z,b):
  i=x.index(a.encode());j=x.index(z.encode(),i)
  assert 0<j-i<2000,(a,z,j-i)
  ee.append((i,j,b.encode()))
 css=(HERE/'below.css').read_text()
 helper=(HERE/'below.js').read_text().replace('state.battle',ss+'.battle')
 sub('</head>','<style id="battle-layout86">\n'+css+'</style></head>')
 sub('地図の小窓で、出会いや自動戦闘のようすを見られるよ。','地図の下で、出会いや自動戦闘のようすを見られるよ。')
 # Disable the original overlay at the source. The hidden canvas can still be referenced by old draw paths.
 section('function renderMapJourney12554(){','const renderBefore12554=' if not small else 'if(!of.hidden)fillJourneyPanel12554(', 'function renderMapJourney12554(){mapJourney12554.hidden=true;}\n' if not small else "function renderMapJourney12554(){of.hidden=true;")
 if small:
  t=x.index(b'if(!of.hidden)fillJourneyPanel12554(');ee.append((t,x.index(b'}',t),b''))
 section("if(mobileMedia12521?.matches&&mobilePane12521!=='news'&&" if not small else "if(Md?.matches&&wd!=='news'&&","return battleVisibleBase12646(now);","if(belowTown86.mobile.matches&&!belowTown86.onScreen())return;\n  ")
 # Keep the existing boss introduction and skip controls inside the panel, without trapping focus.
 sub("root.setAttribute('aria-modal', 'true');\n  const spread", "root.setAttribute('aria-modal', 'false');\n  const spread")
 sub("document.body.append(root);\n  skip.addEventListener('click', endBossJournal);","belowTown86.panel.append(root);\n  skip.addEventListener('click', endBossJournal);")
 sub("view.root.showModal();\n  view.skip.focus({preventScroll: true});","view.root.open = true;")
 sub("} else if (e.key === 'Tab') {\n      e.preventDefault();\n      skip.focus({preventScroll: true});\n    }","}")
 sub('beginBossJournal('+ss+'.battle);','beginBossJournal('+ss+'.battle);belowTown86.follow('+ss+'.battle);')
 if old:
  sub('claimSave12556();',helper+'\nclaimSave12556();')
  sub(' return out;\n};\nfunction stepJourney12554(b,seconds){',' if(!before&&b&&!b.raid)belowTown86.follow(b);\n return out;\n};\nfunction stepJourney12554(b,seconds){')
 else:
  sub('stageLens75=(()=>{',helper+'\nstageLens75=(()=>{')
  sub('body:has(#adventure-theatre75:not([hidden])){overflow:hidden!important}','')
  sub("document.body.append(root,restore);","belowTown86.panel.append(root);$('tabBody').before(restore);")
  section('  shown=!!((!autoHide',' function skipNow(){',"""  shown=true;
  scene.follow=!loop&&!autoHide&&!document.hidden&&!backgroundStepping12651&&
    (manual||!document.querySelector('dialog[open]'));
  setView();paintNow();
 }
 function setView(){
  root.hidden=!(ready&&S&&shown);
  restore.hidden=!(S&&!S.loop&&S.win===null);
  if(S)restore.textContent=stageLabel(S.stage)+'　戦闘を見る';
  if(!root.hidden){
   lastPaint=-100;resize();
   if(S.follow){S.follow=false;belowTown86.follow(S.b)}
  }
 }
 function close(){
  if(!S)return;
  autoHide=true;S.cut=-1;
  belowTown86.goToTown();
 }
 back.onclick=close;restore.onclick=()=>{if(S){autoHide=false;belowTown86.watch();paintNow()}};
""")
  section(" document.addEventListener('keydown',e=>{if(!shown||!S||"," function book(b){",""" root.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&shown&&S){e.preventDefault();close()}
 });
""")
  sub('const ww=window.visualViewport?.width||innerWidth,hh=window.visualViewport?.height||innerHeight;',"""const ww=root.clientWidth;
  if(!ww)return;
  const narrow=belowTown86.mobile.matches;
  const avail=narrow?belowTown86.layout.clientHeight:innerHeight;
  const head=belowTown86.panel.querySelector('.battle-caption').offsetHeight;
  const room=Math.max(182,avail-head-(narrow?38:60));
  const hh=Math.min(room,Math.round(ww*(ww<510?1.68:9/16)));""")
  sub("nameFit('まもなく街に戻ります'","nameFit('まもなく結果表示を閉じます'")
  sub("if(stageLens75.active())return;\n mapJourneyHasNewPaint=stageLens75.drawMini(now);","if(!document.getElementById('adventure-theatre75').hidden)return;")
  sub("active:()=>ready&&!!S&&shown,","active:()=>ready&&!!S&&shown&&belowTown86.onScreen(),")
  sub("S.win=win;S.cut=-1;S.stamp=performance.now();","S.win=win;restore.hidden=true;S.cut=-1;S.stamp=performance.now();")
  sub("if(!shown||document.hidden)return;\n  if(now-lastPaint", "if(!shown||document.hidden||!belowTown86.onScreen())return;\n  if(now-lastPaint")
 for m in re.finditer(rb'1\.26\.85',x):ee.append((m.start(),m.end(),VERSION.encode()))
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

