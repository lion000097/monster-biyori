from qa import *
import re
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='./browser/chrome',args=['--no-sandbox'])
 for name in ['web','compact-dev']:
  s=Path('out/'+name+'.html').read_text()
  at=s.rindex('claimSave12556();')
  code="""window.sampleLot = function(type){const m={x:8,y:8,type,level:1,id:376328,facing:0};renderBuildingMenu({building:m, direction:0});const box=document.getElementById('buildingMenu');box.hidden=false;return [box.dataset.grove,document.querySelector('#buildingMenuName').textContent,getComputedStyle(box).backgroundImage.slice(0,44),getComputedStyle(document.querySelector('#buildingMenuName')).color];};"""
  file=Path('out/qa-'+name+'.html');file.write_text(s[:at]+code+s[at:])
  p=b.new_page(viewport={'width':1366,'height':900})
  err=[];p.on('pageerror',lambda e:err.append(str(e)))
  p.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
  p.goto(file.resolve().as_uri(),wait_until='domcontentloaded',timeout=75000)
  ready(p)
  for t in ['worldtree','palace','home','palace','worldtree']:
   a=p.evaluate('t=>window.sampleLot(t)',t);print(name,t,a,flush=True)
   assert a[0]==t and (a[3]=='rgb(255, 228, 161)')==(t=='palace')
  assert not err,err
  p.close();file.unlink()
 b.close()
