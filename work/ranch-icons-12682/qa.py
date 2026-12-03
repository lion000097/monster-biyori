"""Check a clean old save, layout and live menus in both actual editions."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,os,hashlib
here=Path(__file__).resolve().parent
os.chdir(here)
key='monster_biyori_guarded_save_v1'
def tap(p,s):
 p.wait_for_selector(s,state='attached');p.evaluate('(s)=>document.querySelector(s).click()',s)
def val(p):
 return p.evaluate('k=>JSON.parse(localStorage.getItem(k))',key)
def snap(p):
 return p.evaluate('''() => {const log=document.querySelector('#log');const lines=Array.from(log.childNodes);log.textContent='同一の牧場だより';const data=Object.fromEntries([...document.querySelectorAll('.panel,.tree-summary,.tabs,#battlePanel,.map-nav,.tab-body,#treeGrow,#world,.world-header,.tab,#mobileDock12521 button,#helpBtn,#saveBtn,#renameRanch,.map-surface,#buildFilters80,.tree-heading,.camera-toolbar,#battleCanvas,#resources button,.tree-cost,.progress-section')].map((e,i)=>{let r=e.getBoundingClientRect();return [i+' '+(e.id||e.className),[r.x+scrollX,r.y+scrollY,r.width,r.height,getComputedStyle(e).fontSize]]}));log.replaceChildren(...lines);return data}''')
def shot(p,file):
 p.screenshot(path='proof/'+file+'.jpg',quality=88)
def ready(p):
 p.wait_for_function("document.querySelector('#tabBody')?.childElementCount>0",timeout=70000)
 if p.locator('#ranchGuideDialog').is_visible():tap(p,'[data-guide-stop]')
 tap(p,'[data-speed="0"]');p.wait_for_timeout(130)
 p.evaluate('window.scrollTo(0,0)')
def one(pw,engine,width):
 mobile=width<780
 label=engine+str(width)
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME','./browser/chrome'),args=['--no-sandbox','--disable-dev-shm-usage']) if engine=='chromium' else pw.webkit.launch(executable_path=os.environ.get('WEBKIT','./browser/webkit/pw_run.sh'))
 ctx=b.new_context(viewport={'width':width,'height':844 if mobile else 930},is_mobile=mobile,has_touch=mobile)
 p=ctx.new_page();p.set_default_timeout(9500);errors=[]
 p.on('pageerror',lambda error:errors.append(str(error)))
 p.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
 p.goto(Path('web.html').resolve().as_uri(),wait_until='domcontentloaded',timeout=90000);ready(p)
 tap(p,'#saveBtn');old=val(p);assert old and old['version']==1
 baseline=snap(p)
 print(label,'old ready',old.get('ranchName'),old['coins'],old['villageLv'],flush=True)
 for file in ['out/web.html','out/game.html']:
  suffix=label+('-web' if file.endswith('web.html') else '-launcher')
  p.goto(Path(file).resolve().as_uri(),wait_until='domcontentloaded',timeout=90000)
  ready(p)
  assert '1.26.82' in p.title() and p.locator('#world-tree-ui-12681').count()==1,(p.title(),errors)
  assert not p.evaluate("document.querySelector('style#world-tree-ui-12681').textContent.includes('@tree@')")
  assert p.locator('.panel').first.evaluate("e=>getComputedStyle(e).borderImageSource.startsWith('url(')")
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  cur=snap(p)
  diffs={k:(v,cur.get(k)) for k,v in baseline.items() if cur.get(k)!=v}
  print(suffix,'geometry deltas',list(diffs.items())[:4],flush=True)
  shot(p,suffix+'-home')
  assert not diffs,diffs
  assert p.locator('.tabs .tab .by82').count()==10
  assert p.locator('#mobileDock12521 .by82').count()==4
  assert p.locator('#mobileMore12521 .by82').count()==7
  assert p.locator('.tree-cost .by82').count()==2
  assert p.locator('.resource-icon').count()==5
  assert p.evaluate('''async()=>{const a=document.querySelectorAll('.tabs .by82,.resource-icon,#mobileDock12521 .by82-map');
    const styles=Array.from(a,e=>getComputedStyle(e,'::before'));const pos=new Set(styles.map(s=>s.backgroundPosition));
    const pic=new Image();pic.src=styles[0].backgroundImage.slice(5,-2);await pic.decode();
    return pic.naturalWidth===384 && pic.naturalHeight===384 && pos.size===16 && styles.every(s=>s.backgroundSize==='400% 400%'&&s.width===s.height&&s.backgroundImage===styles[0].backgroundImage)
  }''')
  if not mobile:
   p.locator('#resources button').first.focus()
   p.wait_for_selector('#resource-help-coins:not([hidden])',state='attached')
   p.locator('#helpBtn').focus()
  else:
   p.locator('#mobileMoreToggle12521').click()
   p.locator('[data-mobile-open12521=monster]').click()
   assert p.locator('.tab.on').first.get_attribute('data-tab')=='monster'
   tap(p,'#mobileMenu12521 [data-mobile-close12521]')
  tap(p,'#saveBtn');now=val(p)
  for k in ['version','villageLv','coins','ranchName','food','materials','gems']:assert old.get(k)==now.get(k),(k,old.get(k),now.get(k))
  for k in ['monsters','buildings','staff']:
   assert [(m.get('id'),m.get('kind'),m.get('type'),m.get('name')) for m in now.get(k,[])]==[(m.get('id'),m.get('kind'),m.get('type'),m.get('name')) for m in old.get(k,[])],k
  assert now['savedAt']>=old['savedAt']
  if mobile:
   p.locator('[data-mobile-dock12521=build]').click()
   p.wait_for_timeout(150)
   assert p.locator('#mobileMenu12521').is_visible()
  tabs=p.locator('.tabs .tab').evaluate_all('es=>es.map(e=>e.dataset.tab)')
  assert len(tabs)==10,tabs
  for t in tabs:
   p.locator('.tab[data-tab='+t+']').click()
   assert p.locator('#tabBody').inner_text().strip(),t
   assert p.locator('.tab.on').first.get_attribute('data-tab')==t
   if t in ('monster','adventure','bestiary','build') and file.endswith('web.html') and engine=='chromium':
    shot(p,suffix+'-'+t)
   if t=='monster':
    p.locator('#barnOpen').first.click();p.locator('#modalContent').wait_for(state='visible')
    assert '牧舎' in p.locator('#modalContent').inner_text()
    tap(p,'#modalClose')
   if t=='build':
    tap(p,'#buildReset80')
   if t=='bestiary':
    tap(p,'[data-action=atlas][data-id=friend]')
    assert 'UC' in p.locator('[data-v137-atlas-filter]').first.inner_text()
  tap(p,'.tab[data-tab=build]')
  if mobile:
   tap(p,'#mobileMenu12521 [data-mobile-close12521]')
   tap(p,'#mobileMoreToggle12521');tap(p,'[data-mobile-open12521=news]')
   p.wait_for_timeout(120)
  else:p.locator('#battlePanel').scroll_into_view_if_needed()
  assert p.locator('#battleCanvas').is_visible()
  shot(p,suffix+'-battle')
  if mobile:
   tap(p,'#mobileNews12521 [data-mobile-close12521]')
   tap(p,'#mobileMoreToggle12521');tap(p,'[data-mobile-open12521=stats]')
   assert p.locator('.tree-summary').is_visible()
  tap(p,'#treeFacilityDetails12669 summary')
  tap(p,'#treeHelpLink')
  assert p.locator('#modalContent').is_visible() and 'あそびかた' in p.locator('#modalContent').inner_text()
  shot(p,suffix+'-help');tap(p,'#modalClose')
  if mobile:tap(p,'#mobileStats12521 [data-mobile-close12521]')
  tap(p,'#saveBtn');assert not errors,errors
  print(suffix,'OK',tabs,flush=True)
 b.close()
if __name__=='__main__':
 Path('proof').mkdir(exist_ok=True)
 with sync_playwright() as pw:
  one(pw,sys.argv[1],int(sys.argv[2]))
