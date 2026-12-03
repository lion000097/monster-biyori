"""Browser and actual packed launcher smoke test; no hooks in the build."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from hashlib import sha256
import json, os
old=Path('../developer-save12514/monster_biyori_dev_max_1.25.14.json')
save=json.loads(old.read_text())
save['speed']=0; save['villageLv']=30; save['worldTreeLevel']=30
save['monsters']=save['monsters'][:52]
save['staff']=save['staff'][:52]
bank=Path('out/town-unlocks-1.26.84.js').resolve()
assert sha256(Path('out/game.html').read_bytes()).hexdigest()==json.loads(Path('out/tested.json').read_text())['launcher_sha256']
KEY='monster_biyori_guarded_save_v1'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(Path('chromium-bin/headless').resolve()),args=['--no-sandbox','--no-proxy-server'])
 for edition in ['web','game']:
  c=b.new_context(viewport={'width':1366,'height':768})
  c.route('https://lion000097.github.io/**/town-unlocks-1.26.84.js',lambda r:r.fulfill(path=bank,content_type='text/javascript',headers={'access-control-allow-origin':'*'}))
  c.add_init_script("if(!localStorage.getItem("+json.dumps(KEY)+"))localStorage.setItem("+json.dumps(KEY)+","+json.dumps(json.dumps(save))+");")
  page=c.new_page()
  errors=[]; logs=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('console',lambda e:logs.append(e.text) if e.type=='error' else None)
  page.goto('http://127.0.0.1:8779/out/'+edition+'.html',wait_until='domcontentloaded',timeout=60000)
  page.wait_for_function("document.querySelector('#game') && document.querySelectorAll('[data-speed]').length===4 && document.querySelector('footer').textContent.includes('1.26.84')",timeout=55000)
  page.wait_for_function("(k)=>Array.isArray(JSON.parse(localStorage.getItem(k)).buildingUpdateDelivery?.known)",arg=KEY,timeout=7500)
  page.add_init_script("(()=>{const k="+json.dumps(KEY)+";let s=JSON.parse(localStorage.getItem(k));if(s?.buildingUpdateDelivery){s.buildingUpdateDelivery.pending=[];localStorage.setItem(k,JSON.stringify(s));}})();")
  page.reload(wait_until='domcontentloaded')
  page.wait_for_function("document.querySelector('#game') && document.querySelector('footer').textContent.includes('1.26.84')",timeout=55000)
  page.evaluate("""document.querySelectorAll('dialog[open]').forEach(d=>d.close())""")
  data=page.evaluate("(k)=>JSON.parse(localStorage.getItem(k))",KEY)
  assert data['villageLv']==30 and len(data['buildings'])>=60,(data['villageLv'],len(data['buildings']))
  old_clock=page.locator('#clock').inner_text()
  page.locator('[data-speed="4"]').click()
  # Throw once from an actual town-canvas draw without modifying the game file.
  page.evaluate("""()=>{const g=document.getElementById('game').getContext('2d'),old=g.fillRect;g.fillRect=function(...a){g.fillRect=old;throw Error('controlled smoke-test draw error');};}""")
  page.wait_for_function("(clock)=>document.querySelector('#clock').textContent!==clock",arg=old_clock,timeout=45000)
  page.locator('[data-speed="0"]').click(timeout=8000)
  persisted=page.evaluate("(k)=>JSON.parse(localStorage.getItem(k))",KEY)
  assert len(persisted['monsters'])==len(data['monsters'])
  assert [m['id'] for m in data['buildings']]==[m['id'] for m in persisted['buildings']]
  assert any('Ranch frame interrupted: display' in x for x in logs),logs
  assert not errors,errors
  page.reload(wait_until='domcontentloaded')
  page.wait_for_function("document.querySelector('#game') && document.querySelector('footer').textContent.includes('1.26.84')",timeout=55000)
  assert page.locator('[data-speed="0"]').count()==1
  print(edition,'PASS: error recovery, 4x clock, pause, and save/load',flush=True)
  c.close()
 b.close()
