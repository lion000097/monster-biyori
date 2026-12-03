from pathlib import Path
import os,sys,json
from playwright.sync_api import sync_playwright
key='monster_biyori_guarded_save_v1'
def ready(p,path):
 p.goto(Path(path).resolve().as_uri(),wait_until='domcontentloaded',timeout=90000)
 p.wait_for_function("document.querySelector('#tabBody')?.childElementCount>0",timeout=50000)
def click(p,q):
 p.wait_for_selector(q,state='attached')
 p.eval_on_selector(q,'e=>e.click()')
def save(p):
 click(p,'#saveBtn')
 return p.evaluate('k=>JSON.parse(localStorage.getItem(k))',key)
def sig(v):return [v['ranchName'],v['coins'],v['magic'],v['villageLv'],v['adventure']['stage'],v['party'],[(m['id'],m['kind'],m['lv']) for m in v['monsters']],[(m['id'],m['type']) for m in v['buildings']]]
def main(engine,width):
 mobile=width<700
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox','--disable-dev-shm-usage']) if engine=='chromium' else pw.webkit.launch(executable_path=os.environ['WEBKIT'])
  p=b.new_page(viewport=dict(width=width,height=844 if mobile else 720),is_mobile=mobile,has_touch=mobile)
  p.set_default_timeout(25000)
  errors=[]
  p.on('pageerror',lambda e:(errors.append(e.message),print('error',str(e.stack)[:300],flush=True)))
  p.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
  p.add_init_script("""window.notes75=0; if(window.AudioContext){const start=AudioContext.prototype.createOscillator; AudioContext.prototype.createOscillator=function(...a){ notes75++;return start.apply(this,a) }}""")
  ready(p,'web.html')
  if p.locator('#ranchGuideDialog').is_visible():click(p,'[data-guide-stop]')
  click(p,'[data-speed="0"]')
  v=save(p);assert v['version']==1
  print('old OK',sig(v),flush=True)
  for name in ['web','game']:
   tag=engine+str(width)+name
   v['adventure'].update(stage=75 if mobile else 5,auto=False,bossLoop=None,cooldown=0)
   v['speed']=0
   p.goto(Path('proof/empty.html').resolve().as_uri())
   p.evaluate('([k,v])=>localStorage.setItem(k,JSON.stringify(v))',[key,v])
   ready(p,'out/'+name+'.html')
   assert '1.26.83' in p.title()
   click(p,'[data-speed="0"]')
   cur=save(p);assert sig(cur)==sig(v),(sig(cur),sig(v))
   print(tag,'save OK',flush=True)
   p.wait_for_timeout(600)
   if mobile:click(p,'[data-mobile-dock12521=adventure]')
   click(p,'.tab[data-tab=adventure]');click(p,'[data-speed="4"]');click(p,'[data-action=adventureStart]')
   root='#adventure-theatre75'
   p.wait_for_selector(root+':visible',timeout=6000)
   def wait(t):p.wait_for_function("t=>document.querySelector('.sr75')?.textContent.includes(t)",arg=t,timeout=35000)
   wait('道中')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   p.locator('[data-hide75]').click(timeout=4000)
   p.locator('#watch75').click(timeout=4000)
   wait('暁冠の翼獅子' if mobile else '森の大ヌシ');p.wait_for_timeout(1800)
   p.screenshot(path='proof/'+tag+'-intro.jpg',quality=83)
   p.locator('[data-skip75]').click(timeout=3900)
   wait('自動戦闘');p.wait_for_timeout(2200)
   p.screenshot(path='proof/'+tag+'-battle.jpg',quality=86)
   assert p.evaluate('notes75')==0 and not errors,errors
   print(tag,'battle OK',p.locator('.sr75').text_content(),flush=True)
   if mobile:
    wait('敗北')
    p.wait_for_selector(root,state='hidden',timeout=8000)
    print(tag,'returned',flush=True)
   click(p,'[data-speed="0"]')
   p.goto('about:blank')
   assert not errors,errors
  b.close()
if __name__=='__main__':
 Path('proof').mkdir(exist_ok=True);Path('proof/empty.html').write_text('<!doctype html><title>Test</title>')
 main(sys.argv[1],int(sys.argv[2]))
